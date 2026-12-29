import Mathlib

open MeasureTheory ProbabilityTheory
open scoped Sym2

namespace PC004484

variable {V : Type*}

/-- A drawing by simple arcs in the plane. Accumulation points are allowed. -/
structure PlanarDrawing (G : SimpleGraph V) where
  vertex : V ↪ ℝ × ℝ
  edgeCurve : G.edgeSet → C(unitInterval, ℝ × ℝ)
  edgeInjective : ∀ e, Function.Injective (edgeCurve e)
  edgeEndpoints : ∀ e, s(edgeCurve e 0, edgeCurve e 1) = e.val.map vertex
  vertexOnEdge : ∀ e v, vertex v ∈ Set.range (edgeCurve e) → v ∈ e.val
  edgesMeetAtCommonVertex : ∀ {e f}, e ≠ f →
    Set.range (edgeCurve e) ∩ Set.range (edgeCurve f) ⊆
      vertex '' {v | v ∈ e.val ∧ v ∈ f.val}

/-- Planarity is the existence of a noncrossing drawing. -/
def IsPlanar (G : SimpleGraph V) : Prop := Nonempty (PlanarDrawing G)

/-- The vertices reachable from `u` by a walk entirely in the open set `ω`. -/
def openCluster (G : SimpleGraph V) (ω : Set V) (u : V) : Set V :=
  {v | ∃ w : G.Walk u v, ∀ x ∈ w.support, x ∈ ω}

theorem mem_openCluster_iff_reachable (G : SimpleGraph V) {ω : Set V} (u v : ω) :
    (v : V) ∈ openCluster G ω u ↔ (G.induce ω).Reachable u v := by
  constructor
  · rintro ⟨w, hw⟩
    exact ⟨w.induce ω hw⟩
  · rintro ⟨w⟩
    refine ⟨w.map (SimpleGraph.Embedding.induce ω).toHom, ?_⟩
    intro x hx
    have hx' : x ∈ (w.map (SimpleGraph.Embedding.induce ω).toHom).support := hx
    rw [SimpleGraph.Walk.support_map] at hx'
    obtain ⟨y, _, hy⟩ := List.mem_map.mp hx'
    change (y : V) = x at hy
    exact hy ▸ y.property

/-- The open induced graph has an infinite component. -/
def infiniteClusterEvent (G : SimpleGraph V) : Set (Set V) :=
  {ω | ∃ u : V, (openCluster G ω u).Infinite}

theorem measurable_openCluster [Countable V] (G : SimpleGraph V) (u : V) :
    Measurable fun ω : Set V ↦ openCluster G ω u := by
  apply Measurable.of_mem
  intro v
  let : Countable (G.Walk u v) := SimpleGraph.Walk.support_injective.countable
  exact Measurable.exists fun w ↦ Measurable.forall fun x ↦
    (measurable_const : Measurable fun _ : Set V ↦ x ∈ w.support).imp (measurable_set_mem x)

theorem measurableSet_infiniteClusterEvent [Countable V] (G : SimpleGraph V) :
    MeasurableSet (infiniteClusterEvent G) := by
  refine measurableSet_setOfPred.mpr <| Measurable.exists fun u ↦ ?_
  simpa only [Function.comp_apply, Set.encard_eq_top_iff] using
    (measurable_encard.comp (measurable_openCluster G u)).eq_const ⊤

/-- Open-site probabilities at which an infinite open cluster exists almost surely. -/
def percolatingParameters (G : SimpleGraph V) : Set ℝ :=
  Subtype.val '' {p : unitInterval | setBernoulli (Set.univ : Set V) p (infiniteClusterEvent G) = 1}

/-- The critical probability for Bernoulli site percolation. -/
noncomputable def sitePercolationThreshold (G : SimpleGraph V) : ℝ :=
  sInf (percolatingParameters G)

/-- The parameter set defining the infimum contains `1` for infinite connected graphs. -/
theorem one_mem_percolatingParameters [Infinite V] [Countable V] (G : SimpleGraph V)
    (hConnected : G.Connected) : (1 : ℝ) ∈ percolatingParameters G := by
  refine ⟨1, ?_, rfl⟩
  change setBernoulli (Set.univ : Set V) 1 (infiniteClusterEvent G) = 1
  obtain ⟨u⟩ := hConnected.nonempty
  have hAllOpen : (Set.univ : Set V) ∈ infiniteClusterEvent G := by
    have hCluster : openCluster G Set.univ u = Set.univ := by
      refine Set.eq_univ_of_forall fun v ↦ ?_
      obtain ⟨w⟩ := hConnected.preconnected u v
      exact ⟨w, fun _ _ ↦ Set.mem_univ _⟩
    exact ⟨u, hCluster.symm ▸ Set.infinite_univ⟩
  rw [setBernoulli_one, Measure.dirac_apply_of_mem hAllOpen]

end PC004484


section PC4484Port
open Finset
open scoped ENNReal
set_option maxHeartbeats 1500000
set_option maxRecDepth 6000
set_option linter.unusedVariables false
set_option linter.unusedSectionVars false
set_option linter.unusedSimpArgs false
set_option linter.unusedTactic false
set_option linter.flexible false
set_option linter.style.longLine false
set_option linter.style.setOption false
set_option autoImplicit false
namespace PC4484Check
noncomputable section
variable {V : Type*}
open scoped Classical


abbrev row (N : V → Finset V) (x y : V) := y ∈ N x
def cnt (A : Finset V) : ℝ := A.card
def arc (L : V → V → Prop) (A B : Finset V) : ℝ :=
  ∑ x ∈ A, ∑ y ∈ B, if L x y then 1 else 0
def ed (G : SimpleGraph V) (D : Finset V) := arc G.Adj D D / 2
def Euler (G : SimpleGraph V) : Prop :=
  ∀ A : Finset V, 3 ≤ A.card → ed G A ≤ 3 * cnt A - 6
structure Seven (G : SimpleGraph V) (N : V → Finset V) : Prop where
  neigh : ∀ x, ∀ y ∈ N x, G.Adj x y
  seven : ∀ x, (N x).card = 7
  sparse : Euler G

variable {G : SimpleGraph V} {N : V → Finset V}
lemma cnt_nonneg (A : Finset V) : 0 ≤ cnt A := by unfold cnt; positivity
lemma cnt_le {A B : Finset V} (sub : A ⊆ B) : cnt A ≤ cnt B := by
  unfold cnt; exact_mod_cast card_le_card sub
@[simp] lemma cnt_empty : cnt (∅ : Finset V) = 0 := by simp [cnt]
lemma cnt_insert {A : Finset V} {x : V} (h : x ∉ A) :
    cnt (insert x A) = 1 + cnt A := by simp [cnt,card_insert_of_notMem h,add_comm]
lemma cnt_union {A B : Finset V} (hd : Disjoint A B) :
    cnt (A ∪ B) = cnt A + cnt B := by simp [cnt,card_union_of_disjoint hd]
lemma cnt_part (A B : Finset V) :
    cnt (A \ B) + cnt (A ∩ B) = cnt A := by
  unfold cnt; exact_mod_cast card_sdiff_add_card_inter A B

lemma arc_nonneg (L : V → V → Prop) (A B : Finset V) : 0 ≤ arc L A B := by
  exact sum_nonneg fun x _ => sum_nonneg fun y _ => by split <;> simp
lemma arc_le {L K : V → V → Prop} {A B : Finset V}
    (h : ∀ x ∈ A, ∀ y ∈ B, L x y → K x y) :
    arc L A B ≤ arc K A B := by
  refine sum_le_sum fun x hx => sum_le_sum fun y hy => ?_
  by_cases hh : L x y
  · simp [hh,h x hx y hy hh]
  · simp [hh]; split <;> simp
lemma arc_rows_le {A C : Finset V} {L : V → V → Prop} (B : Finset V) (hs : A ⊆ C) :
    arc L A B ≤ arc L C B := by
  refine sum_le_sum_of_subset_of_nonneg hs fun i hi hia => ?_
  exact sum_nonneg fun j _ => by split <;> simp
lemma arc_symm (G : SimpleGraph V) (A B : Finset V) :
    arc G.Adj A B = arc G.Adj B A := by
  unfold arc
  rw [sum_comm]
  apply sum_congr rfl
  intro i hi
  apply sum_congr rfl
  intro j hj
  simp only [show G.Adj j i ↔ G.Adj i j from ⟨fun h => h.symm,fun h => h.symm⟩]
lemma rows_add (L : V → V → Prop) {A B : Finset V} (C : Finset V) (hd : Disjoint A B) :
    arc L (A ∪ B) C = arc L A C + arc L B C := by simp [arc,sum_union hd]
lemma cols_add (L : V → V → Prop) {A B : Finset V} (C : Finset V) (hd : Disjoint A B) :
    arc L C (A ∪ B) = arc L C A + arc L C B := by simp [arc,sum_union hd,sum_add_distrib]
lemma arc_split (L : V → V → Prop) {A B : Finset V} (hd : Disjoint A B) :
    arc L (A ∪ B) (A ∪ B) = arc L A A + arc L A B + (arc L B A + arc L B B) := by
  rw [rows_add _ _ hd,cols_add _ _ hd,cols_add _ _ hd]
lemma ed_add (G : SimpleGraph V) {A B : Finset V} (hd : Disjoint A B) :
    ed G (A ∪ B) = ed G A + ed G B + arc G.Adj A B := by
  unfold ed
  rw [arc_split _ hd,arc_symm G B A]; ring
@[simp] lemma ed_one (G : SimpleGraph V) (x : V) : ed G {x} = 0 := by simp [ed,arc,G.irrefl]
@[simp] lemma ed_empty (G : SimpleGraph V) : ed G ∅ = 0 := by simp [ed,arc]
lemma ed_nonneg (G : SimpleGraph V) (A : Finset V) : 0 ≤ ed G A :=
  div_nonneg (arc_nonneg ..) (by norm_num)
lemma ed_naive (G : SimpleGraph V) (A : Finset V) : 2*ed G A ≤ cnt A * cnt A := by
  have h : arc G.Adj A A ≤ ∑ _x ∈ A, ∑ _y ∈ A, (1 : ℝ) := by
    refine sum_le_sum fun x hx => sum_le_sum fun y hy => ?_
    split <;> simp
  simp [cnt] at h
  unfold ed cnt; linarith
lemma ed_bound (h : Euler G) (A : Finset V) : ed G A ≤ 3*cnt A := by
  by_cases ha : 3 ≤ A.card
  · linarith [h A ha]
  · have hv : cnt A ≤ 2 := by unfold cnt; exact_mod_cast show A.card ≤ 2 by omega
    nlinarith [ed_naive G A,cnt_nonneg A]
lemma one_arc (L : V → V → Prop) (x : V) (B : Finset V) :
    arc L {x} B = cnt (B.filter (L x)) := by
  simp [arc, cnt, sum_boole]
lemma arc_from_row (N : V → Finset V) (x : V) (B : Finset V) :
    arc (row N) {x} B = cnt (N x ∩ B) := by
  rw [one_arc]
  congr 1
  ext y
  simp [row,and_comm]
lemma arc_vs_ed (h : Seven G N) (A B : Finset V) : arc (row N) A B ≤ arc G.Adj A B :=
  arc_le fun x _ y _ => h.neigh x y
lemma arc_all (h : Seven G N) (A B : Finset V) : arc (row N) A B ≤ 7 * cnt A := by
  have hh : arc (row N) A B ≤ ∑ _x ∈ A, (7:ℝ) := by
    refine sum_le_sum fun x hx => ?_
    have he : arc (row N) {x} B ≤ 7 := by
      rw [arc_from_row]
      have hc : cnt (N x) = 7 := by simp [cnt,h.seven]
      exact (cnt_le inter_subset_left).trans_eq hc
    simpa [arc] using he
  simpa [cnt,mul_comm] using hh

lemma cone (h : Seven G N) {v : V} {U : Finset V} (hu : U ⊆ N v) :
    10 * ed G U ≤ 16 * cnt U := by
  by_cases hl : 2 ≤ U.card
  · have hn : v ∉ U := fun hv => G.irrefl (h.neigh _ _ (hu hv))
    have hc : cnt U ≤ 7 := by
      have h' := cnt_le hu
      simpa [cnt, h.seven] using h'
    have gg := h.sparse (insert v U) (by rw [card_insert_of_notMem hn]; omega)
    have hv : arc G.Adj {v} U = cnt U := by
      rw [one_arc, filter_true_of_mem fun x hx => h.neigh v x (hu hx)]
    have he : ed G (insert v U) = ed G U + cnt U := by
      rw [← singleton_union,ed_add G (disjoint_singleton_left.mpr hn),ed_one,hv,zero_add]
    rw [cnt_insert hn,he] at gg
    linarith
  · have hv : cnt U ≤ 1 := by unfold cnt; exact_mod_cast show U.card ≤ 1 by omega
    nlinarith [ed_naive G U,cnt_nonneg U]


lemma induced_degree (G : SimpleGraph V) (A : Finset V) (x : A) :
    (G.induce (A : Set V)).degree x = (A.filter (G.Adj x.val)).card := by
  rw [← SimpleGraph.card_neighborFinset_eq_degree]
  apply card_bij (fun z _ => z.val)
  · intro z hz
    exact mem_filter.mpr ⟨z.property,SimpleGraph.induce_adj.mp ((SimpleGraph.mem_neighborFinset _ _ _).mp hz)⟩
  · intro z hz y hy he
    exact Subtype.ext he
  · intro y hy
    have a := mem_filter.mp hy
    exact ⟨⟨y,a.1⟩,(SimpleGraph.mem_neighborFinset _ _ _).mpr (SimpleGraph.induce_adj.mpr a.2),rfl⟩

lemma real_edges (G : SimpleGraph V) (A : Finset V) :
    ed G A = ↑(G.induce (A : Set V)).edgeFinset.card := by
  have dd := (G.induce (A : Set V)).sum_degrees_eq_twice_card_edges
  have gg : ∑ x : A, (G.induce (A : Set V)).degree x =
      ∑ x ∈ A, (A.filter (G.Adj x)).card := by
    simp_rw [induced_degree]
    exact sum_attach A (fun x => (A.filter (G.Adj x)).card)
  have dd2 := gg.symm.trans dd
  have hh : ∑ x ∈ A, ((A.filter (G.Adj x)).card:ℝ) =
             2 * ((G.induce (A : Set V)).edgeFinset.card : ℝ) := by exact_mod_cast dd2
  unfold ed arc
  simp only [sum_boole]; linarith only [hh]

lemma finite_euler (G : SimpleGraph V)
    (h : ∀ A : Finset V, 3 ≤ A.card →
        (G.induce (A : Set V)).edgeFinset.card ≤ 3*A.card - 6) : Euler G := by
  intro A ha
  have b := h A ha
  rw [real_edges]
  have e : (G.induce (A : Set V)).edgeFinset.card + 6 ≤ 3*A.card := by omega
  have en : ((G.induce (A : Set V)).edgeFinset.card:ℝ) + 6 ≤ 3*(A.card:ℝ) := by
    exact_mod_cast e
  unfold cnt; linarith

set_option maxHeartbeats 15000000
set_option maxRecDepth 16000
def tab (a b : ℕ) : ℤ :=
  match a with
  | 0 => match b with | 0 => 0 | 1 => 0 | 2 => 0 | 3 => 0 | 4 => 0 | 5 => 0 | 6 => 0 | _ => 0
  | 1 => match b with | 0 => 0 | 1 => 189 | 2 => 337 | 3 => 417 | 4 => 462 | 5 => 488 | 6 => 488 | _ => 0
  | 2 => match b with | 0 => 0 | 1 => 378 | 2 => 629 | 3 => 789 | 4 => 894 | 5 => 940 | 6 => 1388 | _ => 0
  | 3 => match b with | 0 => 0 | 1 => 568 | 2 => 942 | 3 => 1187 | 4 => 1325 | 5 => 1803 | 6 => 2250 | _ => 0
  | 4 => match b with | 0 => 0 | 1 => 771 | 2 => 1276 | 3 => 1584 | 4 => 2119 | 5 => 2597 | 6 => 3045 | _ => 0
  | 5 => match b with | 0 => 0 | 1 => 988 | 2 => 1610 | 3 => 2252 | 4 => 2787 | 5 => 3266 | 6 => 3713 | _ => 0
  | 6 => match b with | 0 => 0 | 1 => 1205 | 2 => 2044 | 3 => 2686 | 4 => 3222 | 5 => 3700 | 6 => 4147 | _ => 0
  | _ => 0
def valZ (a b : ℕ) := tab (min a 6) (min b 6)
def freq (r : ℕ) : ℤ := max 0 (20 * (r:ℤ)-70)
def rate (s : ℕ) : ℤ := max 50 (20*(s:ℤ))
def shift (a k : ℕ) := valZ (a+1) k - valZ a (k+1)
def locZ (d k s q : ℕ) : ℤ :=
  461*(411 - 3*rate s + 3*freq q -
       (942*(d:ℤ) + 471*s - 531*k - 531*(7-(q:ℤ))))

theorem certificate :
    ∀ (a k s : Fin 7) (q : Fin 8),
    locZ (max (a.val+k.val+1) (7-s.val-q.val)) k.val s.val q.val ≤
      539*valZ (a.val+1) k.val - 1000*valZ a.val (k.val+1) := by decide +kernel

theorem val_inc :
    ∀ (a i j : Fin 7), i.val ≤ j.val → tab a.val i.val ≤ tab a.val j.val := by decide +kernel
theorem val_zeros : ∀ (a : Fin 7), tab a.val 0 = 0 ∧ tab 0 a.val = 0 := by decide +kernel
theorem shifting : ∀ (a k : Fin 7), -1205 ≤ shift a.val k.val ∧ shift a.val k.val ≤ 900 := by decide +kernel

lemma min_succ (x : ℕ) : min (min x 6 + 1) 6 = min (x+1) 6 := by omega

lemma local_z (a k d s q : ℕ) (d0 : a+k+1 ≤ d) (d1 : 7 ≤ d+s+q) (ls : s ≤ 6) (lq : q ≤ 7) :
    locZ d k s q ≤ 539*valZ (a+1) k - 1000*valZ a (k+1) := by
  have c := certificate ⟨min a 6,by omega⟩ ⟨min k 6,by omega⟩ ⟨s,by omega⟩ ⟨q,by omega⟩
  have x : locZ d k s q ≤ locZ (max (min a 6+min k 6+1) (7-s-q)) (min k 6) s q := by
    unfold locZ
    omega
  apply le_trans x
  simpa only [valZ,min_succ,min_self,min_assoc] using c

def val (a b : ℕ) : ℝ := valZ a b
def fee (q : ℕ) : ℝ := 3 * (freq q : ℝ)
def bump (s : ℕ) : ℝ := 3 * (rate s : ℝ)
lemma local_pay (a k d s q : ℕ) (d0 : a+k+1 ≤ d) (d1 : 7 ≤ d+s+q) (ls : s ≤ 6) (lq : q ≤ 7) :
    411 - bump s - (539/461)*(val (a+1) k - val a (k+1)) ≤
    942*(d:ℝ) + 471*s - 531*k - 531*(7-(q:ℝ)) - fee q - val a (k+1) := by
  have h := local_z a k d s q d0 d1 ls lq
  unfold locZ at h
  have hh := Int.cast_le (R := ℝ) |>.mpr h
  push_cast at hh
  unfold bump fee val
  linarith only [hh]

lemma diff_val (a k : ℕ) : -1205 ≤ val (a+1) k - val a (k+1) ∧
    val (a+1) k - val a (k+1) ≤ 900 := by
  have h := shifting ⟨min a 6,by omega⟩ ⟨min k 6,by omega⟩
  have he : -1205 ≤ valZ (a+1) k - valZ a (k+1) ∧ valZ (a+1) k - valZ a (k+1) ≤ 900 := by
    simpa only [shift, valZ, min_succ,min_self,min_assoc] using h
  unfold val
  exact_mod_cast he
@[simp] lemma val_zero (a : ℕ) : val a 0 = 0 := by
  have hh := (val_zeros ⟨min a 6,by omega⟩).1
  simp [val,valZ,hh]
@[simp] lemma zero_val (b : ℕ) : val 0 b = 0 := by
  have hh := (val_zeros ⟨min b 6,by omega⟩).2
  simp [val,valZ,hh]
lemma val_le (a : ℕ) {b b' : ℕ} (hb : b ≤ b') : val a b ≤ val a b' := by
  unfold val valZ
  exact Int.cast_le.mpr (val_inc ⟨min a 6, by omega⟩ ⟨min b 6, by omega⟩ ⟨min b' 6, by omega⟩ (by dsimp; omega))
lemma val_nn (a k : ℕ) : 0 ≤ val a k := by
  simpa using (val_le a (Nat.zero_le k))
lemma fee_nn (a : ℕ) : 0 ≤ fee a := by unfold fee freq; positivity
lemma fee_le {a b : ℕ} (h : a ≤ b) : fee a ≤ fee b := by
  have h' : freq a ≤ freq b := by unfold freq; omega
  unfold fee; exact mul_le_mul_of_nonneg_left (Int.cast_le.mpr h') (by norm_num)
lemma fee_max {a : ℕ} (ha : a ≤ 7) : fee a ≤ 210 := by
  apply le_trans (fee_le ha)
  norm_num [fee,freq]
set_option maxHeartbeats 3000000


def degOn (G : SimpleGraph V) (A : Finset V) (x : V) : ℕ := (A.filter (G.Adj x)).card
def incoming (N : V → Finset V) (A : Finset V) (x : V) : ℕ :=
  (A.filter (fun t => x ∈ N t)).card
def fresh (N : V → Finset V) (D : Finset V) (v : V) := N v \ D
def room (N : V → Finset V) (D : Finset V) (v : V) := (fresh N D v).card
lemma deg_sum (G : SimpleGraph V) (A B : Finset V) :
   (∑ v ∈ B, (degOn G A v : ℝ)) = arc G.Adj B A := by
  simp [arc,degOn,sum_boole]
lemma inc_sum (N : V → Finset V) (A B : Finset V) :
    (∑ v ∈ B, (incoming N A v : ℝ)) = arc (row N) A B := by
  unfold arc
  rw [sum_comm]
  apply sum_congr rfl
  intro v hv
  have hh := sum_boole (R := ℝ) (fun x => row N x v) A
  apply Eq.trans hh.symm
  apply sum_congr rfl
  intro i hi
  by_cases e : row N i v <;> simp [e]
lemma deg_one (G : SimpleGraph V) (A : Finset V) (x : V) :
    (degOn G A x : ℝ) = arc G.Adj {x} A := by simpa using deg_sum G A {x}
lemma inc_one (N : V → Finset V) (A : Finset V) (x : V) :
    (incoming N A x : ℝ) = arc (row N) A {x} := by simpa using inc_sum N A {x}
lemma deg_add (G : SimpleGraph V) {A B : Finset V} (hd : Disjoint A B) (x : V) :
    degOn G (A ∪ B) x = degOn G A x + degOn G B x := by
  have h := cols_add G.Adj {x} hd
  rw [← deg_one,← deg_one,← deg_one] at h
  exact_mod_cast h
lemma inc_add (N : V → Finset V) {A B : Finset V} (hd : Disjoint A B) (x : V) :
    incoming N (A ∪ B) x = incoming N A x + incoming N B x := by
  have h := rows_add (row N) {x} hd
  rw [← inc_one,← inc_one,← inc_one] at h
  exact_mod_cast h
lemma inc_ins {T : Finset V} {v : V} (ht : v ∉ T) (x : V) :
    incoming N (insert v T) x = incoming N T x + if x ∈ N v then 1 else 0 := by
  rw [← singleton_union, inc_add N (disjoint_singleton_left.mpr ht),add_comm]
  congr 1
  have e : (incoming N {v} x : ℝ) = if x ∈ N v then 1 else 0 := by
    rw [inc_one]
    by_cases hb : x ∈ N v <;> simp [arc,row,hb]
  exact_mod_cast e
lemma inc_mono (N : V → Finset V) {T D : Finset V} (h : T ⊆ D) (x : V) :
    incoming N T x ≤ incoming N D x := card_le_card (filter_subset_filter _ h)
lemma inc_vs_deg (h : Seven G N) (D : Finset V) (x : V) :
    incoming N D x ≤ degOn G D x := by
  apply card_le_card
  intro i hi
  exact mem_filter.mpr ⟨(mem_filter.mp hi).1,(h.neigh i x (mem_filter.mp hi).2).symm⟩
lemma deg_strict (G : SimpleGraph V) {A : Finset V} {x : V} (hx : x ∈ A) :
    degOn G A x + 1 ≤ A.card := by
  refine card_lt_card ⟨filter_subset _ _,?_⟩
  intro rev
  exact G.irrefl (mem_filter.mp (rev hx)).2
lemma room_size (h : Seven G N) (D : Finset V) (x : V) : room N D x ≤ 7 := by
  rw [← h.seven x]
  exact card_le_card sdiff_subset
lemma room_eq (h : Seven G N) (D : Finset V) (x : V) :
    7 - (room N D x : ℝ) = arc (row N) {x} D := by
  have tt := cnt_part (N x) D
  rw [arc_from_row]
  change 7 - cnt (N x \ D) = _
  have e : cnt (N x) = 7 := by simp [cnt,h.seven]
  linarith only [tt,e]
lemma room_deg (h : Seven G N) (D : Finset V) (x : V) :
    7 ≤ degOn G D x + room N D x := by
  have p := arc_vs_ed h {x} D
  rw [← room_eq h, ← deg_one] at p
  have hh : (7:ℝ) ≤ degOn G D x + (room N D x:ℝ) := by linarith
  exact_mod_cast hh

lemma cone2 (h : Seven G N) {v : V} {U : Finset V} (hu : U ⊆ N v) (hu2 : 2 ≤ U.card) :
    ed G U ≤ 2 * cnt U - 3 := by
  have hn : v ∉ U := fun hv => G.irrefl (h.neigh _ _ (hu hv))
  have gg := h.sparse (insert v U) (by rw [card_insert_of_notMem hn]; omega)
  have hv : arc G.Adj {v} U = cnt U := by
    rw [one_arc, filter_true_of_mem fun x hx => h.neigh v x (hu hx)]
  have he : ed G (insert v U) = ed G U + cnt U := by
    rw [← singleton_union,ed_add G (disjoint_singleton_left.mpr hn),ed_one,hv,zero_add]
  rw [cnt_insert hn,he] at gg
  linarith

lemma bump_sum (h : Seven G N) {v : V} {R : Finset V} (hr : R ⊆ N v) :
    (∑ x ∈ R, bump (degOn G R x)) ≤ 150*cnt R + 2 * fee R.card := by
  let B := R.filter fun x => 3 ≤ degOn G R x
  have sub : B ⊆ R := filter_subset _ _
  let A := R \ B
  have eq : A ∪ B = R := sdiff_union_of_subset sub
  have ds : Disjoint A B := disjoint_sdiff.symm
  have nc : cnt R = cnt A + cnt B := by rw [← cnt_union ds,eq]
  have small (x : V) (hx : x ∈ A) : degOn G R x ≤ 2 := by
    by_contra hn
    exact (mem_sdiff.mp hx).2 (mem_filter.mpr ⟨(mem_sdiff.mp hx).1,by omega⟩)
  have ta : (∑ x ∈ A, bump (degOn G R x)) = 150 * cnt A := by
    trans ∑ _x ∈ A, (150:ℝ)
    · refine sum_congr rfl fun x hx => ?_
      have ho : rate (degOn G R x) = 50 := by have := small x hx; unfold rate;omega
      norm_num [bump,ho]
    · simp [cnt,mul_comm]
  have tb : (∑ x ∈ B, bump (degOn G R x)) = 60 * arc G.Adj B R := by
    rw [← deg_sum,mul_sum]
    refine sum_congr rfl fun x hx => ?_
    have hu : 3 ≤ degOn G R x := (mem_filter.mp hx).2
    have ho : rate (degOn G R x) = 20*(degOn G R x:ℤ) := by unfold rate;omega
    simp only [bump,ho];push_cast;ring
  have mid : (∑ x ∈ R, bump (degOn G R x)) = 150 * cnt A + 60 * arc G.Adj B R := by
    rw [← ta,← tb,← sum_union ds,eq]
  have fa : 0 ≤ fee R.card := fee_nn _
  have fb : 60 * cnt R - 210 ≤ fee R.card := by
    have hf : 20 * (R.card:ℤ) - 70 ≤ freq R.card := le_max_right _ _
    have hh := Int.cast_le (R := ℝ) |>.mpr hf
    push_cast at hh
    unfold fee cnt; linarith only [hh]
  by_cases hb0 : B.card = 0
  · have aa : arc G.Adj B R = 0 := by rw [card_eq_zero.mp hb0]; simp [arc]
    linarith only [fa,mid,nc,aa,cnt_nonneg B]
  by_cases hb1 : B.card = 1
  · obtain ⟨x,hx⟩ := card_eq_one.mp hb1
    have hv : x ∈ R := sub (hx.symm ▸ mem_singleton_self _)
    have c1 : cnt B = 1 := by simp [cnt,hb1]
    have ca : arc G.Adj B R + 1 ≤ cnt R := by
      rw [hx,← deg_one]; unfold cnt; exact_mod_cast deg_strict G hv
    linarith only [mid,nc,fb,fa,c1,ca]
  have eb := cone2 h (sub.trans hr) (by omega)
  have cntb : 2 ≤ cnt B := by unfold cnt;exact_mod_cast show 2 ≤ B.card by omega
  have aa : arc G.Adj A R ≤ 2 * cnt A := by
    rw [← deg_sum]
    trans ∑ _x ∈ A, (2 : ℝ)
    · exact sum_le_sum fun x hx => by exact_mod_cast small x hx
    · simp [cnt,mul_comm]
  have ca := cols_add G.Adj A ds
  have cb := cols_add G.Adj B ds
  rw [eq] at ca
  rw [eq,arc_symm G B A] at cb
  unfold ed at eb
  linarith only [eb,mid,aa,nc,cntb,ca,cb,fb,arc_nonneg G.Adj A A]


def frontierCost (N : V → Finset V) (T D : Finset V) :=
  ∑ w ∈ D \ T, fee (room N D w)
def rim (N : V → Finset V) (D : Finset V) : Finset V := (D.biUnion N) \ D
def credit (N : V → Finset V) (T D : Finset V) (w : V) :=
  val (incoming N T w) (incoming N (D \ T) w)
def fund (N : V → Finset V) (T D : Finset V) := ∑ w ∈ rim N D, credit N T D w
def Bval (N : V → Finset V) (T W : Finset V) (x : V) :=
  val (incoming N T x) (incoming N W x + 1)
def Uval (N : V → Finset V) (T W : Finset V) (x : V) :=
  val (incoming N T x + 1) (incoming N W x)
def delta (N : V → Finset V) (T W R : Finset V) :=
  ∑ x ∈ R, (Uval N T W x - Bval N T W x)

lemma fr_split {T D : Finset V} {v : V} (hd : v ∈ D) (ht : v ∉ T) :
    D \ T = insert v (D \ insert v T) := by
  ext x
  by_cases hx : x = v <;> simp [hx,ht,hd]
lemma fr_next {T D R : Finset V} (hs : T ⊆ D) (ds : Disjoint D R) :
    (D ∪ R) \ T = (D \ T) ∪ R := by
  ext x
  by_cases hr : x ∈ R
  · have hn : x ∉ T := fun h => disjoint_left.mp ds (hs h) hr
    simp [hr,hn]
  · simp [hr]

lemma fee_step (N : V → Finset V) {T D : Finset V} {v : V}
    (hs : T ⊆ D) (hd : v ∈ D) (ht : v ∉ T) :
    let R := fresh N D v
    let c := frontierCost N T D - fee R.card
    frontierCost N (insert v T) D = c ∧
    frontierCost N (insert v T) (D ∪ R) ≤ c + ∑ w ∈ R, fee (room N (D ∪ R) w) := by
  intro R c
  have no : v ∉ D \ insert v T := by simp
  have first : frontierCost N T D = fee R.card + frontierCost N (insert v T) D := by
    unfold frontierCost
    rw [fr_split hd ht,sum_insert no]
    rfl
  have one : frontierCost N (insert v T) D = c := by unfold c; linarith only [first]
  refine ⟨one,?_⟩
  have ds : Disjoint D R := disjoint_sdiff
  rw [← one]
  unfold frontierCost
  rw [fr_next (insert_subset hd hs) ds, sum_union (ds.mono_left sdiff_subset)]
  apply add_le_add_left
  apply sum_le_sum
  intro w hw
  exact fee_le (card_le_card (sdiff_subset_sdiff_right _ subset_union_left))

lemma delta_bounds (h : Seven G N) {R : Finset V} {v : V} (hn : R ⊆ N v)
    (T W : Finset V) : -8435 ≤ delta N T W R ∧ delta N T W R ≤ 6300 := by
  have hc : (R.card:ℝ) ≤ 7 := by exact_mod_cast (card_le_card hn).trans_eq (h.seven _)
  have hh (x : V) : -1205 ≤ Uval N T W x - Bval N T W x ∧
                       Uval N T W x - Bval N T W x ≤ 900 := diff_val _ _
  have lo : (∑ _x ∈ R, (-1205:ℝ)) ≤ delta N T W R := sum_le_sum fun x _ => (hh x).1
  have hi : delta N T W R ≤ ∑ _x ∈ R, (900:ℝ) := sum_le_sum fun x _ => (hh x).2
  simp only [sum_const,nsmul_eq_mul] at lo hi
  constructor <;> linarith only [hc,lo,hi]

lemma fund_step (N : V → Finset V) {T D : Finset V} {v : V}
    (hs : T ⊆ D) (hd : v ∈ D) (ht : v ∉ T) :
    let R := fresh N D v
    let W := D \ insert v T
    fund N (insert v T) D = fund N T D + delta N T W R ∧
    fund N T D - (∑ w ∈ R, Bval N T W w) ≤ fund N (insert v T) (D ∪ R) := by
  intro R W
  let J := rim N D \ R
  have sd : R ⊆ rim N D := by
    intro w hw
    have t := mem_sdiff.mp hw
    exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨v,hd,t.1⟩,t.2⟩
  have next : J ⊆ rim N (D ∪ R) := by
    intro w hw
    obtain ⟨old,nr⟩ := mem_sdiff.mp hw
    obtain ⟨m,hn⟩ := mem_sdiff.mp old
    obtain ⟨i,hi,hy⟩ := mem_biUnion.mp m
    exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨i,mem_union_left R hi,hy⟩,by simp [nr,hn]⟩
  have jno (w : V) (hw : w ∈ J) : w ∉ N v := by
    obtain ⟨old,nr⟩ := mem_sdiff.mp hw
    exact fun hn => nr (mem_sdiff.mpr ⟨hn,(mem_sdiff.mp old).2⟩)
  have nv : v ∉ W := by simp [W]
  have old : (∑ w ∈ R, credit N T D w) = ∑ w ∈ R, Bval N T W w := by
    apply sum_congr rfl
    intro w hw
    have hn : w ∈ N v := (mem_sdiff.mp hw).1
    unfold credit Bval
    rw [fr_split hd ht, inc_ins nv]
    simp [hn]
  have cl : (∑ w ∈ R, credit N (insert v T) D w) = ∑ w ∈ R, Uval N T W w := by
    apply sum_congr rfl
    intro w hw
    have hn : w ∈ N v := (mem_sdiff.mp hw).1
    unfold credit Uval
    rw [inc_ins ht]
    simp [hn,W]
  have stay (w : V) (hw : w ∈ J) : credit N T D w = credit N (insert v T) D w := by
    unfold credit
    rw [fr_split hd ht, inc_ins nv, inc_ins ht]
    simp [jno w hw,W]
  have equal : (∑ w ∈ J, credit N T D w) = ∑ w ∈ J, credit N (insert v T) D w :=
    sum_congr rfl stay
  have less : (∑ w ∈ J, credit N (insert v T) D w) ≤ fund N (insert v T) (D ∪ R) := by
    trans ∑ w ∈ J, credit N (insert v T) (D ∪ R) w
    · apply sum_le_sum
      intro w hw
      exact val_le _ (inc_mono N (sdiff_subset_sdiff_left _ subset_union_left) w)
    · exact sum_le_sum_of_subset_of_nonneg next (fun _ _ _ => val_nn _ _)
  have oo : fund N T D = (∑ w ∈ J, credit N T D w) + (∑ w ∈ R, credit N T D w) :=
    (sum_sdiff sd).symm
  have ff : fund N (insert v T) D = (∑ w ∈ J, credit N (insert v T) D w) +
      (∑ w ∈ R, credit N (insert v T) D w) := (sum_sdiff sd).symm
  unfold delta
  rw [sum_sub_distrib]
  rw [equal,old] at oo
  rw [cl] at ff
  constructor <;> linarith only [ff,oo,less]


lemma batch (h : Seven G N) {D T : Finset V} {v : V}
    (hs : T ⊆ D) (hd : v ∈ D) (ht : v ∉ T) :
    let R := fresh N D v
    let W := D \ insert v T
    261 * cnt R - 2 * fee R.card - (539/461)*delta N T W R ≤
    942 * (ed G (D ∪ R) - ed G D) - 531 * (arc (row N) W R + arc (row N) R (D ∪ R)) -
    (∑ x ∈ R, fee (room N (D ∪ R) x)) - (∑ x ∈ R, Bval N T W x) := by
  intro R W
  have sr : R ⊆ N v := sdiff_subset
  have dr : Disjoint D R := disjoint_sdiff
  have eq : W ∪ insert v T = D := sdiff_union_of_subset (insert_subset hd hs)
  have dw : Disjoint W (insert v T) := disjoint_sdiff.symm
  have pay (x : V) (hx : x ∈ R) :
      411 - bump (degOn G R x) - (539/461)*(Uval N T W x - Bval N T W x) ≤
        942*(degOn G D x:ℝ) + 471*degOn G R x - 531*incoming N W x -
        531*arc (row N) {x} (D ∪ R) - fee (room N (D ∪ R) x) - Bval N T W x := by
    have hh := inc_vs_deg h D x
    have i := inc_add N dw x
    rw [eq,inc_ins ht] at i
    simp only [sr hx, ite_true] at i
    have d0 : incoming N T x + incoming N W x + 1 ≤ degOn G D x := by omega
    have hh' := room_deg h (D ∪ R) x
    rw [deg_add G dr] at hh'
    have sn : degOn G R x ≤ 6 := by
      have le := (card_le_card sr).trans_eq (h.seven v)
      have de := deg_strict G hx; omega
    rw [← room_eq h]
    exact local_pay _ _ _ _ _ d0 hh' sn (room_size h _ _)
  have sm := sum_le_sum pay
  simp only [sum_sub_distrib,sum_add_distrib,← mul_sum,sum_const,nsmul_eq_mul] at sm
  have ar : (∑ x ∈ R, arc (row N) {x} (D ∪ R)) = arc (row N) R (D ∪ R) := by
    simp [arc]
  rw [ar, deg_sum, deg_sum, inc_sum, arc_symm G R D] at sm
  have dg : arc G.Adj R R = 2 * ed G R := by unfold ed; ring
  have ee := ed_add G dr
  have b := bump_sum h sr
  unfold delta
  rw [sum_sub_distrib]
  unfold cnt at *
  linarith only [sm, ee, dg, b]


def score (G : SimpleGraph V) (N : V → Finset V) (T D : Finset V) : ℝ :=
  942 * ed G D - 531 * arc (row N) (D \ T) D -
    frontierCost N T D + fund N T D + (891 - 1/10) * cnt D - (3717 - 1/10) * cnt T

lemma init_score (h : Seven G N) (D : Finset V) : 300 * cnt D ≤ score G N ∅ D := by
  have e := ed_bound h.sparse D
  have le : arc (row N) D D ≤ 2 * ed G D := by
    unfold ed; linarith only [arc_vs_ed h D D]
  have nn : 0 ≤ fund N ∅ D := sum_nonneg fun _ _ => val_nn _ _
  have fee_up : frontierCost N ∅ D ≤ 210 * cnt D := by
    unfold frontierCost
    rw [sdiff_empty]
    trans ∑ _x ∈ D, (210:ℝ)
    · exact sum_le_sum fun x _ => fee_max (room_size h _ _)
    · simp [cnt,mul_comm]
  unfold score
  rw [sdiff_empty,cnt_empty]
  linarith only [e,le,nn,fee_up,cnt_nonneg D]

lemma end_score (h : Seven G N) (D : Finset V) : score G N D D ≤ 0 := by
  have e := ed_bound h.sparse D
  have f : fund N D D = 0 := by simp [fund,credit,incoming]
  have u : frontierCost N D D = 0 := by simp [frontierCost]
  unfold score
  rw [u,f]
  linarith only [e,arc_nonneg (row N) (D \ D) D]

lemma score_step (h : Seven G N) {T D : Finset V} {v : V}
    (hs : T ⊆ D) (hd : v ∈ D) (ht : v ∉ T) :
    ∃ a : ℝ, -13000 ≤ a ∧ a ≤ 13000 ∧
      score G N T D + 1/10 - a ≤ score G N (insert v T) D ∧
      score G N T D + 1/10 + (539/461)*a ≤ score G N (insert v T) (D ∪ (N v \ D)) := by
  let R := fresh N D v
  let W := D \ insert v T
  let z := delta N T W R
  let a := 531 * cnt R - fee R.card - z
  have ss : R ⊆ N v := sdiff_subset
  have ds : Disjoint D R := disjoint_sdiff
  have sz : R.card ≤ 7 := room_size h D v
  have c0 := cnt_nonneg R
  have c1 : cnt R ≤ 7 := by unfold cnt;exact_mod_cast sz
  have bn := fee_nn R.card
  have bm := fee_max sz
  have bd : -8435 ≤ z ∧ z ≤ 6300 := delta_bounds h ss T W
  have lo : -13000 ≤ a := by unfold a;linarith only [c0, bm,bd.2]
  have hi : a ≤ 13000 := by unfold a;linarith only [c1, bn,bd.1]
  have count0 : arc (row N) (D \ T) D = 7 - cnt R + arc (row N) W D := by
    rw [fr_split hd ht,← singleton_union,rows_add _ _ (disjoint_singleton_left.mpr
      (show v ∉ D \ insert v T by simp)),← room_eq h]
    rfl
  have count1 : arc (row N) ((D ∪ R) \ insert v T) (D ∪ R) =
      arc (row N) W D + arc (row N) W R + arc (row N) R (D ∪ R) := by
    rw [fr_next (insert_subset hd hs) ds,rows_add _ _ (ds.mono_left sdiff_subset),
      cols_add (row N) _ ds]
  have fs := fund_step N hs hd ht
  have gs := fee_step N hs hd ht
  have ps := batch h hs hd ht
  change fund N (insert v T) D = fund N T D + z ∧
      fund N T D - (∑ w ∈ R, Bval N T W w) ≤ fund N (insert v T) (D ∪ R) at fs
  change frontierCost N (insert v T) D = frontierCost N T D - fee R.card ∧
    frontierCost N (insert v T) (D ∪ R) ≤ frontierCost N T D - fee R.card +
      ∑ w ∈ R, fee (room N (D ∪ R) w) at gs
  change 261 * cnt R - 2 * fee R.card - (539/461)*z ≤
    942 * (ed G (D ∪ R) - ed G D) - 531 * (arc (row N) W R + arc (row N) R (D ∪ R)) -
    (∑ w ∈ R, fee (room N (D ∪ R) w)) - (∑ w ∈ R, Bval N T W w) at ps
  refine ⟨a,lo,hi,?_,?_⟩
  · unfold a score
    rw [count0,fs.1,gs.1,cnt_insert ht]
    change _ ≤ 942 * ed G D - 531 * arc (row N) W D - _ + _ + _ - _
    linarith only
  · change _ ≤ score G N (insert v T) (D ∪ R)
    unfold a score
    rw [count0,count1,cnt_insert ht,cnt_union ds]
    linarith only [c0,bn,ps,fs.2,gs.2]

def cushion : ℝ := 3000000000
def barrier (x : ℝ) : ℝ := if x ≤ 0 then 1 else cushion / (cushion + x)

lemma barrier_nn (x : ℝ) : 0 ≤ barrier x := by
  unfold barrier cushion
  split_ifs with h
  · norm_num
  · have : 0 < x := lt_of_not_ge h
    positivity

lemma barrier_ut (x y : ℝ) (hxy : y ≤ x) (hy : 0 < cushion + y) :
    barrier x ≤ cushion / (cushion + y) := by
  have hc : 0 < cushion := by unfold cushion; norm_num
  unfold barrier
  split_ifs with h
  · rw [le_div_iff₀ hy]; linarith
  · exact div_le_div_of_nonneg_left hc.le hy (by linarith)

lemma barrier_rule (x xo xc a : ℝ)
    (hx : 0 < x) (ha : -13000 ≤ a) (hb : a ≤ 13000)
    (hc : x+1/10-a ≤ xc) (ho : x+1/10+(539/461)*a ≤ xo) :
    (461/1000)*barrier xo + (539/1000)*barrier xc ≤ barrier x := by
  let y := cushion + x
  have hy : 3000000000 < y := by unfold y cushion; linarith
  have yp : 0 < y := by linarith only [hy]
  have h1 : 0 < y+1/10-a := by linarith only [hy,hb]
  have h2 : 0 < y+1/10+(539/461)*a := by linarith only [hy,ha]
  have z1 : barrier xc ≤ cushion / (y+1/10-a) := by
    have he : cushion + (x+1/10-a) = y+1/10-a := by unfold y;ring
    rw [← he]
    apply barrier_ut _ _ hc
    rwa [he]
  have z2 : barrier xo ≤ cushion / (y+1/10+(539/461)*a) := by
    have he : cushion + (x+1/10+(539/461)*a) = y+1/10+(539/461)*a := by unfold y;ring
    rw [← he]
    apply barrier_ut _ _ ho
    rwa [he]
  have ok : (461/1000)*(cushion / (y+1/10+(539/461)*a)) + (539/1000)*(cushion / (y+1/10-a)) ≤
      cushion / y := by
    have hh : 0 ≤ (1/10)*y + (1/10-a)*(1/10+(539/461)*a) := by
      nlinarith only [hy,ha,hb,mul_nonneg (sub_nonneg.mpr hb) (sub_nonneg.mpr ha)]
    have h0 := mul_nonneg (show 0 ≤ cushion by unfold cushion; norm_num) hh
    have frac (u v : ℝ) (hu : 0 < u) (hv : 0 < v)
        (e : 0 ≤ cushion * (u*v - y*((461/1000)*v+(539/1000)*u))) :
        (461/1000)*(cushion / u) + (539/1000)*(cushion / v) ≤ cushion / y := by
      field_simp
      linarith only [e]
    apply frac _ _ h2 h1
    linarith only [h0]
  have he : barrier x = cushion / y := by simp [barrier,not_le.mpr hx,y]
  rw [he]
  linarith only [z1,z2,ok]


def verts (ω : V → Bool) : Set V := {v | ω v = true}
def component (G : SimpleGraph V) (ω : V → Bool) (x : ↥(verts ω)) :
    Set ↥(verts ω) := {z | (G.induce (verts ω)).Reachable x z}
def percolates (G : SimpleGraph V) (ω : V → Bool) : Prop :=
  ∃ x : ↥(verts ω), (component G ω x).Infinite

def coverSites (G : SimpleGraph V) (N : V → Finset V) (S : Finset V) (ω : V → Bool) :
    Set V := (S : Set V) ∪
      ⋃ x ∈ {u : ↥(verts ω) | u.val ∈ S}, ⋃ z ∈ component G ω x, (N z.val : Set V)

lemma cover_start (G : SimpleGraph V) (N : V → Finset V) (S : Finset V) (ω : V → Bool) :
    (S : Set V) ⊆ coverSites G N S ω := Set.subset_union_left

lemma cover_finite (G : SimpleGraph V) (N : V → Finset V) (S : Finset V) (ω : V → Bool)
    (h : ¬ percolates G ω) : (coverSites G N S ω).Finite := by
  have h' : ∀ x : ↥(verts ω), (component G ω x).Finite := by
    intro x
    by_contra hn
    exact h ⟨x,hn⟩
  have hs : {u : ↥(verts ω) | u.val ∈ S}.Finite :=
    S.finite_toSet.preimage (f := Subtype.val) Subtype.val_injective.injOn
  exact S.finite_toSet.union (hs.biUnion fun x _ => (h' x).biUnion fun z _ =>
    (N z.val).finite_toSet)

lemma cover_expand (h : Seven G N) (S : Finset V) (ω : V → Bool) (v : V)
    (hv : v ∈ coverSites G N S ω) (ho : ω v = true) :
    (N v : Set V) ⊆ coverSites G N S ω := by
  let b : ↥(verts ω) := ⟨v,ho⟩
  have hv' : ∃ a : ↥(verts ω), a.val ∈ S ∧ (G.induce (verts ω)).Reachable a b := by
    rcases hv with hv|hv
    · exact ⟨b,hv,SimpleGraph.Reachable.refl _⟩
    · obtain ⟨a,ha,hh⟩ := Set.mem_iUnion₂.mp hv
      obtain ⟨z,hz,hzv⟩ := Set.mem_iUnion₂.mp hh
      have he : (G.induce (verts ω)).Adj z b := SimpleGraph.induce_adj.mpr (h.neigh _ _ hzv)
      exact ⟨a,ha, SimpleGraph.Reachable.trans hz he.reachable⟩
  obtain ⟨a,ha,hb⟩ := hv'
  intro w hw
  exact Or.inr (Set.mem_iUnion₂.mpr ⟨a,ha,Set.mem_iUnion₂.mpr ⟨b,hb,hw⟩⟩)

def smallSites (G : SimpleGraph V) (N : V → Finset V) (S : Finset V) (n : ℕ) :
    Set (V → Bool) := {ω | (coverSites G N S ω).Finite ∧ (coverSites G N S ω).ncard ≤ n}

def density : unitInterval := ⟨461/1000, by constructor <;> norm_num⟩
abbrev siteLaw (V : Type*) (p : unitInterval) : Measure (V → Bool) :=
  Measure.infinitePi fun _ : V => bernoulliMeasure true false p
abbrev prob (V : Type*) := siteLaw V density
def cylinder (T : Finset V) (σ : V → Bool) : Set (V → Bool) :=
  {ω | ∀ x ∈ T, ω x = σ x}

lemma cyl_prob (T : Finset V) (σ : V → Bool) :
    (prob V).real (cylinder T σ) =
    ∏ x ∈ T, (bernoulliMeasure true false density).real {σ x} := by
  have h : cylinder T σ = Set.pi (T : Set V) (fun i => {σ i}) := by
    ext ω; simp [cylinder,Set.mem_pi]
  rw [h,measureReal_def,Measure.infinitePi_pi _ (fun i _ => MeasurableSet.singleton _)]
  simp only [measureReal_def, ENNReal.toReal_prod]

lemma cyl_sub (T : Finset V) (σ : V → Bool) {v : V} (ht : v ∉ T) (o : Bool) (ω : V → Bool) :
    ω ∈ cylinder (insert v T) (Function.update σ v o) ↔
    ω ∈ cylinder T σ ∧ ω v = o := by
  constructor
  · intro hw
    constructor
    · intro i hi
      have hn : i ≠ v := fun e => ht (e ▸ hi)
      simpa [Function.update_of_ne hn] using hw i (mem_insert_of_mem hi)
    · simpa using hw v (mem_insert_self ..)
  · rintro ⟨hw,ho⟩ i hi
    rcases mem_insert.mp hi with rfl|hi
    · simpa using ho
    · have hn : i ≠ v := fun e => ht (e ▸ hi)
      rw [Function.update_of_ne hn]; exact hw i hi

lemma cyl_child (T : Finset V) (σ : V → Bool) {v : V} (ht : v ∉ T) (o : Bool) :
    (prob V).real (cylinder (insert v T) (Function.update σ v o)) =
    (if o then 461/1000 else 539/1000) * (prob V).real (cylinder T σ) := by
  rw [cyl_prob,cyl_prob,prod_insert ht,Function.update_self]
  congr 1
  · cases o
    · rw [bernoulliMeasure_real_apply_of_notMem_of_mem density (MeasurableSet.singleton _)
          (by simp) (by simp)]
      norm_num [density]
    · rw [bernoulliMeasure_real_apply_of_mem_of_notMem density (MeasurableSet.singleton _)
          (by simp) (by simp)]
      norm_num [density]
  · apply prod_congr rfl
    intro i hi
    have hn : i ≠ v := fun e => ht (e ▸ hi)
    rw [Function.update_of_ne hn]


lemma no_mass_bound (h : Seven G N) (S : Finset V) (n : ℕ) :
    ∀ (fuel : ℕ) (T D : Finset V) (σ : V → Bool),
    T ⊆ D → n < T.card + fuel →
    (∀ ω ∈ cylinder T σ, (D : Set V) ⊆ coverSites G N S ω) →
    (prob V).real (cylinder T σ ∩ smallSites G N S n)
       ≤ (prob V).real (cylinder T σ) * barrier (score G N T D) := by
  intro fuel
  induction fuel with
  | zero =>
    intro T D σ sub room hh
    have he : cylinder T σ ∩ smallSites G N S n = ∅ := by
      apply Set.eq_empty_of_forall_notMem
      intro ω hw
      obtain ⟨hc,hf,hs⟩ := hw
      have le : (T : Set V).ncard ≤ n := (Set.ncard_le_ncard
        ((coe_subset.mpr sub).trans (hh ω hc)) hf).trans hs
      rw [Set.ncard_coe_finset] at le; omega
    rw [he,measureReal_empty]
    exact mul_nonneg measureReal_nonneg (barrier_nn _)
  | succ fuel ih =>
    intro T D σ sub room hh
    by_cases hx : score G N T D ≤ 0
    · have he : barrier (score G N T D) = 1 := by simp [barrier,hx]
      rw [he,mul_one]
      exact measureReal_mono Set.inter_subset_left
    have ne : ¬D ⊆ T := by
      intro hd
      have e := subset_antisymm sub hd
      exact hx (by rw [e];exact end_score h D)
    obtain ⟨v,vd,vt⟩ := not_subset.mp ne
    let T' := insert v T
    let D' := D ∪ (N v \ D)
    let so := Function.update σ v true
    let sc := Function.update σ v false
    have sub' : T' ⊆ D := insert_subset vd sub
    have more : n < T'.card + fuel := by
      unfold T'
      rw [card_insert_of_notMem vt]; omega
    have hoc : ∀ ω ∈ cylinder T' so, (D' : Set V) ⊆ coverSites G N S ω := by
      intro ω hω
      obtain ⟨ho,op⟩ := (cyl_sub T σ vt true ω).mp hω
      intro w hw
      rcases mem_union.mp hw with hw'|hw'
      · exact hh ω ho hw'
      · exact cover_expand h S ω v (hh ω ho vd) op (mem_sdiff.mp hw').1
    have hcc : ∀ ω ∈ cylinder T' sc, (D : Set V) ⊆ coverSites G N S ω :=
      fun ω hω => hh ω ((cyl_sub T σ vt false ω).mp hω).1
    have io := ih T' D' so (sub'.trans subset_union_left) more hoc
    have ic := ih T' D sc sub' more hcc
    have hm : (prob V).real (cylinder T σ ∩ smallSites G N S n) ≤
        (prob V).real (cylinder T' so ∩ smallSites G N S n) +
        (prob V).real (cylinder T' sc ∩ smallSites G N S n) := by
      apply le_trans _ (measureReal_union_le _ _)
      refine measureReal_mono ?_ (measure_ne_top _ _)
      rintro ω ⟨hw,he⟩
      cases hwv : ω v with
      | true => exact Or.inl ⟨(cyl_sub T σ vt true ω).mpr ⟨hw,hwv⟩,he⟩
      | false => exact Or.inr ⟨(cyl_sub T σ vt false ω).mpr ⟨hw,hwv⟩,he⟩
    obtain ⟨a,hlo,hup,hc,ho⟩ := score_step h sub vd vt
    have hz : (461/1000)*barrier (score G N T' D') + (539/1000)*barrier (score G N T' D)
      ≤ barrier (score G N T D) := barrier_rule _ _ _ a (lt_of_not_ge hx) hlo hup hc ho
    have po : (prob V).real (cylinder T' so) = (461/1000) * (prob V).real (cylinder T σ) :=
      cyl_child T σ vt true
    have pc : (prob V).real (cylinder T' sc) = (539/1000) * (prob V).real (cylinder T σ) :=
      cyl_child T σ vt false
    rw [po] at io
    rw [pc] at ic
    have nn : 0 ≤ (prob V).real (cylinder T σ) := measureReal_nonneg
    linarith only [hm,io,ic,mul_le_mul_of_nonneg_left hz nn]

lemma small_bound (h : Seven G N) (S : Finset V) (n : ℕ) :
    (prob V).real (smallSites G N S n) ≤ cushion / (cushion + 300*cnt S) := by
  have hr := no_mass_bound h S n (n+1) ∅ S (fun _ => false)
    (empty_subset _) (by simp) (fun ω _ => cover_start G N S ω)
  have he : cylinder ∅ (fun _ : V => false) = Set.univ := by ext; simp [cylinder]
  rw [he,Set.univ_inter,probReal_univ,one_mul] at hr
  have hp : 0 < cushion + 300*cnt S := by unfold cushion;linarith [cnt_nonneg S]
  exact hr.trans (barrier_ut _ _ (init_score h S) hp)

lemma all_finite_bound (h : Seven G N) (S : Finset V) :
    (prob V).real {ω | ¬percolates G ω} ≤ cushion / (cushion + 300*cnt S) := by
  let b := cushion / (cushion + 300*cnt S)
  have hb : 0 ≤ b := by
    have hc := cnt_nonneg S
    unfold b cushion; positivity
  have mon : Monotone (smallSites G N S) := by
    intro m n hmn ω hw
    exact ⟨hw.1, hw.2.trans hmn⟩
  have incl : {ω | ¬percolates G ω} ⊆ ⋃ n, smallSites G N S n := by
    intro ω hn
    exact Set.mem_iUnion.mpr ⟨(coverSites G N S ω).ncard,
      cover_finite G N S ω hn, le_rfl⟩
  have bound : prob V (⋃ n, smallSites G N S n) ≤ ENNReal.ofReal b := by
    rw [mon.measure_iUnion]
    apply iSup_le
    intro n
    have sn := ENNReal.ofReal_le_ofReal (small_bound h S n)
    rw [measureReal_def, ENNReal.ofReal_toReal (measure_ne_top _ _)] at sn
    exact sn
  have rb := ENNReal.toReal_mono (ENNReal.ofReal_ne_top) ((measure_mono incl).trans bound)
  rw [ENNReal.toReal_ofReal hb] at rb
  exact rb

theorem infinite_open [Infinite V] (h : Seven G N) :
    ∀ᵐ ω ∂(prob V), percolates G ω := by
  rw [ae_iff,← measureReal_eq_zero_iff]
  let b := (prob V).real {ω | ¬percolates G ω}
  have bn : 0 ≤ b := measureReal_nonneg
  by_contra hne
  have bp : 0 < b := lt_of_le_of_ne bn (Ne.symm hne)
  obtain ⟨n,hn⟩ := exists_nat_gt (cushion / b)
  obtain ⟨s,hs⟩ := Infinite.exists_subset_card_eq V n
  have hb : b ≤ cushion / (cushion + 300*cnt s) := all_finite_bound h s
  have hc : cnt s = n := by simp [cnt,hs]
  rw [hc] at hb
  rw [div_lt_iff₀ bp] at hn
  have pos : 0 < cushion := by unfold cushion; norm_num
  rw [le_div_iff₀ (by positivity)] at hb
  nlinarith only [hb,hn,pos,mul_pos pos bp]

def critical (G : SimpleGraph V) : ℝ := sInf {q : ℝ |
    ∃ p : unitInterval, (p : ℝ) = q ∧ siteLaw V p {ω | percolates G ω} = 1}

theorem pc_from_sparse [Infinite V] [G.LocallyFinite] (h : Euler G)
    (hmin : ∀ v, 7 ≤ G.degree v) :
    critical G ≤ 461 / 1000 ∧ critical G < 1 / 2 := by
  have hn (v : V) : ∃ A ⊆ G.neighborFinset v, A.card = 7 :=
    exists_subset_card_eq (by rw [G.card_neighborFinset_eq_degree];exact hmin v)
  choose N sub cards using hn
  have seven : Seven G N :=
    ⟨fun x y hy => (G.mem_neighborFinset x y).mp (sub x hy), cards, h⟩
  have a := infinite_open seven
  have yes : prob V {ω | percolates G ω} = 1 := by
    rw [ae_iff] at a
    have z : {ω | percolates G ω} ∪ {ω | ¬percolates G ω} = Set.univ := by
      ext ω; simp [Classical.em]
    have w := measure_union_le (μ := prob V) {ω | percolates G ω} {ω | ¬percolates G ω}
    rw [z,measure_univ,a,add_zero] at w
    exact one_le_prob_iff.mp w
  have le : critical G ≤ 461/1000 := by
    apply csInf_le
    · refine ⟨0,?_⟩
      rintro q ⟨p,rfl,hp⟩
      exact p.2.1
    · exact ⟨density,rfl,yes⟩
  exact ⟨le, le.trans_lt (by norm_num)⟩


theorem pc4484 [Infinite V] [G.LocallyFinite]
    (h : ∀ A : Finset V, 3 ≤ A.card →
        (G.induce (A : Set V)).edgeFinset.card ≤ 3*A.card - 6)
    (hmin : ∀ v, 7 ≤ G.degree v) :
    critical G ≤ 461 / 1000 ∧ critical G < 1 / 2 :=
  pc_from_sparse (finite_euler G h) hmin
end
end PC4484Check

end PC4484Port


namespace PC004484Poly

open scoped Sym2

/-- A straight-line polygonal drawing of a finite simple graph `H`. -/
structure PolyDrawing {W : Type*} (H : SimpleGraph W) where
  vertex : W ↪ ℝ × ℝ
  edgePath : H.edgeSet → List (ℝ × ℝ)
  path_len : ∀ e, 2 ≤ (edgePath e).length
  path_endpoints : ∀ e,
    s((edgePath e)[0]'(by have := path_len e; omega),
      (edgePath e)[(edgePath e).length - 1]'(by have := path_len e; omega)) =
    e.val.map vertex
  path_nodup : ∀ e, (edgePath e).Nodup
  path_simple : ∀ (e : H.edgeSet) (i j : ℕ)
      (hi : i + 1 < (edgePath e).length) (hj : j + 1 < (edgePath e).length),
      i < j →
      segment ℝ (edgePath e)[i] (edgePath e)[i + 1] ∩
        segment ℝ (edgePath e)[j] (edgePath e)[j + 1] =
      if j = i + 1 then {(edgePath e)[j]} else ∅
  vertex_not_on_other_edge : ∀ (e : H.edgeSet) (w : W) (i : ℕ)
      (hi : i + 1 < (edgePath e).length),
      vertex w ∈ segment ℝ (edgePath e)[i] (edgePath e)[i + 1] → w ∈ e.val
  edges_disjoint : ∀ {e f : H.edgeSet}, e ≠ f →
      ∀ (i j : ℕ) (hi : i + 1 < (edgePath e).length) (hj : j + 1 < (edgePath f).length),
      segment ℝ (edgePath e)[i] (edgePath e)[i + 1] ∩
        segment ℝ (edgePath f)[j] (edgePath f)[j + 1] ⊆
      vertex '' {w | w ∈ e.val ∧ w ∈ f.val}

end PC004484Poly

namespace PC004484Poly

open scoped Sym2

/-! ### Section 1: Polygonal chain shortcutting -/

def chainUnion (q : List (ℝ × ℝ)) : Set (ℝ × ℝ) :=
  ⋃ (i : ℕ) (hi : i + 1 < q.length), segment ℝ q[i] q[i + 1]

structure SimpleChain (q0 qend : ℝ × ℝ) (U : Set (ℝ × ℝ)) where
  pts : List (ℝ × ℝ)
  len : 2 ≤ pts.length
  head_eq : pts[0]'(by omega) = q0
  last_eq : pts[pts.length - 1]'(by omega) = qend
  nodup : pts.Nodup
  simple : ∀ (i j : ℕ) (hi : i + 1 < pts.length) (hj : j + 1 < pts.length),
    i < j →
    segment ℝ pts[i] pts[i + 1] ∩ segment ℝ pts[j] pts[j + 1] =
      if j = i + 1 then {pts[j]} else ∅
  subset_union : chainUnion pts ⊆ U

private lemma lineMap_lineMap_right (a b : ℝ × ℝ) (t s : ℝ) :
    AffineMap.lineMap (AffineMap.lineMap a b t) b s =
    AffineMap.lineMap a b (t + s * (1 - t)) := by
  ext <;> simp [AffineMap.lineMap_apply] <;> ring

private lemma isCompact_segment_prod (a b : ℝ × ℝ) : IsCompact (segment ℝ a b) := by
  rw [segment_eq_image_lineMap]
  exact isCompact_Icc.image AffineMap.lineMap_continuous

private lemma mem_chainUnion_of_mem_pts {q : List (ℝ × ℝ)} (hq : 2 ≤ q.length)
    {x : ℝ × ℝ} (hx : x ∈ q) : x ∈ chainUnion q := by
  rw [List.mem_iff_getElem] at hx
  obtain ⟨k, hk, rfl⟩ := hx
  by_cases h1 : k + 1 < q.length
  · exact Set.mem_iUnion₂.mpr ⟨k, h1, left_mem_segment ℝ _ _⟩
  · have hk0 : 0 < k := by omega
    have h2 : (k - 1) + 1 < q.length := by omega
    have heq : q[(k - 1) + 1]'h2 = q[k]'hk := by congr 1; omega
    refine Set.mem_iUnion₂.mpr ⟨k - 1, h2, ?_⟩
    rw [heq]
    exact right_mem_segment ℝ _ _

private lemma exists_simpleChain_aux : ∀ (n : ℕ) (q : List (ℝ × ℝ)),
    q.length = n → (hq : 2 ≤ q.length) →
    q[0]'(by omega) ≠ q[q.length - 1]'(by omega) →
    Nonempty (SimpleChain (q[0]'(by omega)) (q[q.length - 1]'(by omega)) (chainUnion q)) := by
  intro n
  induction n using Nat.strong_induction_on with
  | h n ih =>
    intro q hlen hq hne
    by_cases hlen2 : q.length = 2
    · refine ⟨{
        pts := q
        len := hq
        head_eq := rfl
        last_eq := rfl
        nodup := by
          rw [List.nodup_iff_injective_getElem]
          intro ⟨a, ha⟩ ⟨b, hb⟩ hab
          apply Fin.ext
          dsimp only
          by_contra hne_ab
          have hcases : (a = 0 ∧ b = 1) ∨ (a = 1 ∧ b = 0) := by omega
          rcases hcases with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
          · exact hne (by simpa [hlen2] using hab)
          · exact hne (by simpa [hlen2] using hab.symm)
        simple := fun i j hi hj hij => by omega
        subset_union := Set.Subset.rfl
      }⟩
    have hlen3 : 3 ≤ q.length := by omega
    by_cases h01 : q[0]'(by omega) = q[1]'(by omega)
    · let q' := q.tail
      have hq'_len : q'.length = q.length - 1 := List.length_tail
      have hq'_2 : 2 ≤ q'.length := by omega
      have hq'_0 : q'[0]'(by omega) = q[0]'(by omega) := by
        rw [List.getElem_tail]; exact h01.symm
      have hq'_last : q'[q'.length - 1]'(by omega) = q[q.length - 1]'(by omega) := by
        rw [List.getElem_tail]; congr 1; omega
      have hq'_sub : chainUnion q' ⊆ chainUnion q := by
        intro x hx
        obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp hx
        have hk' : (k + 1) + 1 < q.length := by omega
        refine Set.mem_iUnion₂.mpr ⟨k + 1, hk', ?_⟩
        simpa [q', List.getElem_tail] using hxk
      have hne' : q'[0]'(by omega) ≠ q'[q'.length - 1]'(by omega) := by
        rw [hq'_0, hq'_last]; exact hne
      obtain ⟨sc⟩ := ih q'.length (by omega) q' rfl hq'_2 hne'
      exact ⟨{
        pts := sc.pts
        len := sc.len
        head_eq := sc.head_eq.trans hq'_0
        last_eq := sc.last_eq.trans hq'_last
        nodup := sc.nodup
        simple := sc.simple
        subset_union := sc.subset_union.trans hq'_sub
      }⟩
    · classical
      let S0 : Set (ℝ × ℝ) := segment ℝ (q[0]'(by omega)) (q[1]'(by omega))
      let M : ℕ := q.length - 1
      have hM : 2 ≤ M := by omega
      let Iset : Finset ℕ := (Finset.Ico 1 M).filter fun j =>
        ∃ hj : j + 1 < q.length, (S0 ∩ segment ℝ (q[j]'(by omega)) (q[j + 1]'hj)).Nonempty
      have h1_mem : 1 ∈ Iset := by
        rw [Finset.mem_filter, Finset.mem_Ico]
        refine ⟨⟨le_rfl, by omega⟩, by omega, ⟨q[1]'(by omega), right_mem_segment ℝ _ _,
          left_mem_segment ℝ _ _⟩⟩
      let i : ℕ := Iset.max' ⟨1, h1_mem⟩
      have hi_mem : i ∈ Iset := Finset.max'_mem Iset ⟨1, h1_mem⟩
      have hi_bounds : 1 ≤ i ∧ i < M := Finset.mem_Ico.mp (Finset.mem_filter.mp hi_mem).1
      have hi1 : i + 1 < q.length := by omega
      have hi_nonempty : (S0 ∩ segment ℝ (q[i]'(by omega)) (q[i + 1]'hi1)).Nonempty :=
        (Finset.mem_filter.mp hi_mem).2.choose_spec
      have hi_max : ∀ j, i < j → (hj : j + 1 < q.length) →
          S0 ∩ segment ℝ (q[j]'(by omega)) (q[j + 1]'hj) = ∅ := by
        intro j hij hj
        by_contra hne_int
        have hj_mem : j ∈ Iset := by
          rw [Finset.mem_filter, Finset.mem_Ico]
          exact ⟨⟨by omega, by omega⟩, hj, Set.nonempty_iff_ne_empty.mpr hne_int⟩
        have := Finset.le_max' Iset j hj_mem
        omega
      let A : Set ℝ := {t ∈ Set.Icc (0 : ℝ) 1 |
        AffineMap.lineMap (q[i]'(by omega)) (q[i + 1]'hi1) t ∈ S0}
      have hA_nonempty : A.Nonempty := by
        obtain ⟨x, hx0, hxi⟩ := hi_nonempty
        rw [segment_eq_image_lineMap] at hxi
        obtain ⟨t, ht, rfl⟩ := hxi
        exact ⟨t, ht, hx0⟩
      have hS0_closed : IsClosed S0 := (isCompact_segment_prod _ _).isClosed
      have hA_closed : IsClosed A :=
        isClosed_Icc.inter (hS0_closed.preimage AffineMap.lineMap_continuous)
      have hA_compact : IsCompact A := isCompact_Icc.of_isClosed_subset hA_closed (fun _ ht => ht.1)
      let tStar : ℝ := sSup A
      have htStar_mem : tStar ∈ A := hA_compact.sSup_mem hA_nonempty
      have htStar_le : ∀ t ∈ A, t ≤ tStar := fun t ht => le_csSup hA_compact.bddAbove ht
      let p : ℝ × ℝ := AffineMap.lineMap (q[i]'(by omega)) (q[i + 1]'hi1) tStar
      have hp_S0 : p ∈ S0 := htStar_mem.2
      have hp_segi : p ∈ segment ℝ (q[i]'(by omega)) (q[i + 1]'hi1) := by
        rw [segment_eq_image_lineMap]
        exact ⟨tStar, htStar_mem.1, rfl⟩
      by_cases hp_last : p = q[M]'(by omega)
      · refine ⟨{
          pts := [q[0]'(by omega), q[M]'(by omega)]
          len := by simp
          head_eq := rfl
          last_eq := rfl
          nodup := by simp only [List.nodup_cons, List.mem_singleton, List.not_mem_nil,
            not_false_eq_true, List.nodup_nil, and_self, and_true]; exact hne
          simple := fun a b ha hb hab => by simp at ha hb; omega
          subset_union := by
            intro x hx
            obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp hx
            have hk0 : k = 0 := by simp at hk; omega
            subst hk0
            have hsub : segment ℝ (q[0]'(by omega)) (q[M]'(by omega)) ⊆ S0 :=
              (convex_segment _ _).segment_subset (left_mem_segment ℝ _ _) (hp_last ▸ hp_S0)
            exact Set.mem_iUnion₂.mpr ⟨0, by omega, hsub hxk⟩
        }⟩
      · have htStar_lt : tStar < 1 := by
          apply lt_of_le_of_ne htStar_mem.1.2
          intro ht1
          have hp_eq : p = q[i + 1]'hi1 := by simp [p, ht1]
          by_cases hiM : i + 1 = M
          · apply hp_last
            rw [hp_eq]
            congr 1
          · have hi2 : (i + 1) + 1 < q.length := by omega
            have hbad := hi_max (i + 1) (by omega) hi2
            have hmem : p ∈ S0 ∩ segment ℝ (q[i + 1]'hi1) (q[(i + 1) + 1]'hi2) :=
              ⟨hp_S0, hp_eq ▸ left_mem_segment ℝ _ _⟩
            rw [hbad] at hmem
            exact hmem
        let qTail : List (ℝ × ℝ) := p :: q.drop (i + 1)
        have hqTail_len : qTail.length = q.length - i := by
          simp [qTail, List.length_drop]; omega
        have hqTail_lt : qTail.length < n := by omega
        have hqTail_2 : 2 ≤ qTail.length := by omega
        have hqTail_0 : qTail[0]'(by omega) = p := rfl
        have hqTail_get : ∀ (k : ℕ) (hk : k + 1 < qTail.length),
            qTail[k + 1]'hk = q[i + 1 + k]'(by omega) := by
          intro k hk
          simp [qTail, List.getElem_drop]
        have hqTail_last : qTail[qTail.length - 1]'(by omega) = q[M]'(by omega) := by
          have h1 : qTail[qTail.length - 1]'(by omega) =
              qTail[(qTail.length - 2) + 1]'(by omega) := by congr 1; omega
          rw [h1, hqTail_get (qTail.length - 2) (by omega)]
          congr 1; omega
        have hqTail_sub : chainUnion qTail ⊆ chainUnion q := by
          intro x hx
          obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp hx
          rcases k with _ | k
          · have h1 : qTail[0]'(by omega) = p := rfl
            have h2 : qTail[1]'hk = q[i + 1]'hi1 := by simpa using hqTail_get 0 hk
            rw [h1, h2] at hxk
            have hsub : segment ℝ p (q[i + 1]'hi1) ⊆ segment ℝ (q[i]'(by omega)) (q[i + 1]'hi1) :=
              (convex_segment _ _).segment_subset hp_segi (right_mem_segment ℝ _ _)
            exact Set.mem_iUnion₂.mpr ⟨i, hi1, hsub hxk⟩
          · have hk1 : qTail[k + 1]'(by omega) = q[i + 1 + k]'(by omega) := hqTail_get k (by omega)
            have hk2 : qTail[k + 1 + 1]'hk = q[i + 1 + k + 1]'(by omega) := by
              simpa [Nat.add_assoc] using hqTail_get (k + 1) hk
            rw [hk1, hk2] at hxk
            exact Set.mem_iUnion₂.mpr ⟨i + 1 + k, by omega, hxk⟩
        have hS0_tail : S0 ∩ chainUnion qTail ⊆ {p} := by
          intro x ⟨hxS0, hxt⟩
          obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp hxt
          rcases k with _ | k
          · have h1 : qTail[0]'(by omega) = p := rfl
            have h2 : qTail[1]'hk = q[i + 1]'hi1 := by simpa using hqTail_get 0 hk
            rw [h1, h2, segment_eq_image_lineMap] at hxk
            obtain ⟨s, hs, rfl⟩ := hxk
            rw [lineMap_lineMap_right] at hxS0 ⊢
            have ht_mem : tStar + s * (1 - tStar) ∈ A := by
              refine ⟨⟨?_, ?_⟩, hxS0⟩
              · have := htStar_mem.1.1; have := hs.1; nlinarith
              · have := hs.2; nlinarith
            have hle : tStar + s * (1 - tStar) ≤ tStar := htStar_le _ ht_mem
            have hs0 : s = 0 := by nlinarith [hs.1]
            simp [hs0, p]
          · have hk1 : qTail[k + 1]'(by omega) = q[i + 1 + k]'(by omega) := hqTail_get k (by omega)
            have hk2 : qTail[k + 1 + 1]'hk = q[i + 1 + k + 1]'(by omega) := by
              simpa [Nat.add_assoc] using hqTail_get (k + 1) hk
            rw [hk1, hk2] at hxk
            have hemp := hi_max (i + 1 + k) (by omega) (by omega)
            have hmem : x ∈ S0 ∩ segment ℝ (q[i + 1 + k]'(by omega)) (q[i + 1 + k + 1]'(by omega)) :=
              ⟨hxS0, hxk⟩
            rw [hemp] at hmem
            exact hmem.elim
        have hne_tail : qTail[0]'(by omega) ≠ qTail[qTail.length - 1]'(by omega) := by
          rw [hqTail_0, hqTail_last]; exact hp_last
        obtain ⟨sc'⟩ := ih qTail.length hqTail_lt qTail rfl hqTail_2 hne_tail
        have hsc'_head : sc'.pts[0]'(by have := sc'.len; omega) = p := sc'.head_eq.trans hqTail_0
        have hsc'_last : sc'.pts[sc'.pts.length - 1]'(by have := sc'.len; omega) = q[M]'(by omega) :=
          sc'.last_eq.trans hqTail_last
        by_cases hp0 : p = q[0]'(by omega)
        · exact ⟨{
            pts := sc'.pts
            len := sc'.len
            head_eq := hsc'_head.trans hp0
            last_eq := hsc'_last
            nodup := sc'.nodup
            simple := sc'.simple
            subset_union := sc'.subset_union.trans hqTail_sub
          }⟩
        · let pts := (q[0]'(by omega)) :: sc'.pts
          have hpts_len : 3 ≤ pts.length := by simp [pts]; have := sc'.len; omega
          have hq0_notMem : q[0]'(by omega) ∉ sc'.pts := by
            intro hmem
            have hcu : q[0]'(by omega) ∈ chainUnion qTail :=
              sc'.subset_union (mem_chainUnion_of_mem_pts sc'.len hmem)
            have hpp : q[0]'(by omega) ∈ ({p} : Set (ℝ × ℝ)) :=
              hS0_tail ⟨left_mem_segment ℝ _ _, hcu⟩
            exact hp0 hpp.symm
          have hseg0_sub : segment ℝ (q[0]'(by omega)) p ⊆ S0 :=
            (convex_segment _ _).segment_subset (left_mem_segment ℝ _ _) hp_S0
          refine ⟨{
            pts := pts
            len := by omega
            head_eq := rfl
            last_eq := by
              have hlen_sc : 2 ≤ sc'.pts.length := sc'.len
              have hlast : pts[pts.length - 1]'(by omega) =
                  pts[(sc'.pts.length - 1) + 1]'(by simp [pts]; omega) := by
                congr 1; simp [pts]; omega
              rw [hlast]
              exact hsc'_last
            nodup := List.nodup_cons.mpr ⟨hq0_notMem, sc'.nodup⟩
            simple := by
              intro a b ha hb hab
              rcases a with _ | a
              · rcases b with _ | b
                · omega
                · have hb' : b + 1 < sc'.pts.length := by simp [pts] at hb; omega
                  have hpts0 : pts[0]'(by omega) = q[0]'(by omega) := rfl
                  have hpts1 : pts[1]'(by omega) = p := hsc'_head
                  have hsegb_sub : segment ℝ (sc'.pts[b]'(by omega)) (sc'.pts[b + 1]'hb') ⊆
                      chainUnion qTail :=
                    (Set.subset_iUnion₂_of_subset b hb' Set.Subset.rfl).trans sc'.subset_union
                  have hint_sub : segment ℝ (pts[0]'(by omega)) (pts[1]'(by omega)) ∩
                      segment ℝ (pts[b + 1]'(by omega)) (pts[b + 1 + 1]'hb) ⊆ {p} := by
                    change segment ℝ (q[0]'(by omega)) (sc'.pts[0]'(by have := sc'.len; omega)) ∩
                      segment ℝ (sc'.pts[b]'(by omega)) (sc'.pts[b + 1]'hb') ⊆ {p}
                    rw [hsc'_head]
                    exact (Set.inter_subset_inter hseg0_sub hsegb_sub).trans hS0_tail
                  by_cases hb0 : b = 0
                  · subst hb0
                    simp only [ite_true]
                    apply Set.Subset.antisymm
                    · simpa [pts, hsc'_head] using hint_sub
                    · intro x hx
                      rw [Set.mem_singleton_iff.mp hx]
                      exact ⟨right_mem_segment ℝ _ _, left_mem_segment ℝ _ _⟩
                  · have hne_b : ¬ (b + 1 = 0 + 1) := by omega
                    simp only [hne_b, ite_false]
                    apply Set.eq_empty_of_forall_notMem
                    intro x hx
                    have hxp : x = p := hint_sub hx
                    subst hxp
                    have hp_in_b : p ∈ segment ℝ (sc'.pts[b]'(by omega)) (sc'.pts[b + 1]'hb') :=
                      hx.2
                    have hp_in_0 : p ∈ segment ℝ (sc'.pts[0]'(by have := sc'.len; omega))
                        (sc'.pts[1]'(by have := sc'.len; omega)) := by
                      rw [hsc'_head]; exact left_mem_segment ℝ _ _
                    have hsimp := sc'.simple 0 b (by have := sc'.len; omega) hb' (by omega)
                    have hboth : p ∈ segment ℝ (sc'.pts[0]'(by have := sc'.len; omega))
                        (sc'.pts[1]'(by have := sc'.len; omega)) ∩
                        segment ℝ (sc'.pts[b]'(by omega)) (sc'.pts[b + 1]'hb') :=
                      ⟨hp_in_0, hp_in_b⟩
                    rw [hsimp] at hboth
                    split_ifs at hboth with h2
                    · have hpeq : sc'.pts[0]'(by have := sc'.len; omega) = sc'.pts[b]'(by omega) :=
                        hsc'_head.trans (Set.mem_singleton_iff.mp hboth)
                      have hfin := (List.nodup_iff_injective_getElem.mp sc'.nodup)
                        (a₁ := ⟨0, by have := sc'.len; omega⟩) (a₂ := ⟨b, by omega⟩) hpeq
                      have : (0 : ℕ) = b := congrArg Fin.val hfin
                      omega
                    · exact hboth
              · rcases b with _ | b
                · omega
                · have ha' : a + 1 < sc'.pts.length := by simp [pts] at ha; omega
                  have hb' : b + 1 < sc'.pts.length := by simp [pts] at hb; omega
                  have hsimp := sc'.simple a b ha' hb' (by omega)
                  simpa [pts, Nat.add_right_cancel_iff] using hsimp
            subset_union := by
              intro x hx
              obtain ⟨k, hk, hxk⟩ := Set.mem_iUnion₂.mp hx
              rcases k with _ | k
              · have h0 : pts[0]'(by omega) = q[0]'(by omega) := rfl
                have h1 : pts[1]'hk = p := hsc'_head
                rw [h0, h1] at hxk
                exact Set.mem_iUnion₂.mpr ⟨0, by omega, hseg0_sub hxk⟩
              · have hk' : k + 1 < sc'.pts.length := by simp [pts] at hk; omega
                exact hqTail_sub (sc'.subset_union (Set.mem_iUnion₂.mpr ⟨k, hk', hxk⟩))
          }⟩

theorem exists_simpleChain (q : List (ℝ × ℝ)) (hq : 2 ≤ q.length)
    (hne : q[0]'(by omega) ≠ q[q.length - 1]'(by omega)) :
    Nonempty (SimpleChain (q[0]'(by omega)) (q[q.length - 1]'(by omega)) (chainUnion q)) :=
  exists_simpleChain_aux q.length q rfl hq hne

/-! ### Section 2: Metric & radial segment helpers -/

private lemma exists_pos_lt_fintype {α : Type*} [Fintype α] (f : α → ℝ)
    (hf : ∀ a, 0 < f a) : ∃ ε : ℝ, 0 < ε ∧ ∀ a, ε < f a := by
  by_cases h : (Finset.univ : Finset α).Nonempty
  · refine ⟨(Finset.univ.inf' h f) / 2, ?_, ?_⟩
    · have hpos : 0 < Finset.univ.inf' h f :=
        (Finset.lt_inf'_iff h).mpr fun a _ => hf a
      linarith
    · intro a
      have hle : Finset.univ.inf' h f ≤ f a := Finset.inf'_le f (Finset.mem_univ a)
      have hpos : 0 < Finset.univ.inf' h f :=
        (Finset.lt_inf'_iff h).mpr fun b _ => hf b
      linarith
  · refine ⟨1, zero_lt_one, fun a => False.elim (h ⟨a, Finset.mem_univ a⟩)⟩

private lemma exists_dist_pos_of_compact_disjoint {K L : Set (ℝ × ℝ)}
    (hK : IsCompact K) (hL : IsCompact L) (hdisj : Disjoint K L) :
    ∃ c : ℝ, 0 < c ∧ ∀ x ∈ K, ∀ y ∈ L, c < dist x y := by
  by_cases hKL : (K ×ˢ L).Nonempty
  · have hcomp : IsCompact (K ×ˢ L) := hK.prod hL
    have hcont : ContinuousOn (fun p : (ℝ × ℝ) × (ℝ × ℝ) => dist p.1 p.2) (K ×ˢ L) :=
      (continuous_fst.dist continuous_snd).continuousOn
    obtain ⟨p, hp, hmin⟩ := hcomp.exists_isMinOn hKL hcont
    have hpos : 0 < dist p.1 p.2 := by
      rw [dist_pos]
      intro heq
      exact Set.disjoint_left.mp hdisj hp.1 (heq ▸ hp.2)
    refine ⟨dist p.1 p.2 / 2, by linarith, fun x hx y hy => ?_⟩
    have hle : dist p.1 p.2 ≤ dist x y := hmin (show (x, y) ∈ K ×ˢ L from ⟨hx, hy⟩)
    linarith
  · refine ⟨1, zero_lt_one, fun x hx y hy => False.elim (hKL ⟨(x, y), hx, hy⟩)⟩

private lemma dist_segment_left_le {a b x : ℝ × ℝ} (hx : x ∈ segment ℝ a b) :
    dist x a ≤ dist a b := by
  rw [segment_eq_image_lineMap] at hx
  obtain ⟨t, ht, rfl⟩ := hx
  have h1 : AffineMap.lineMap a b t - a = t • (b - a) := by
    ext <;> simp [AffineMap.lineMap_apply] <;> ring
  rw [dist_eq_norm, h1, norm_smul, Real.norm_of_nonneg ht.1, dist_comm, dist_eq_norm]
  nlinarith [norm_nonneg (b - a), ht.2]

private lemma radial_dist_le {c p x : ℝ × ℝ} {r : ℝ} (hpr : dist p c = r)
    (hx : x ∈ segment ℝ c p) : dist x c ≤ r := by
  rw [dist_comm] at hpr
  exact (dist_segment_left_le hx).trans_eq hpr

private lemma radial_dist_lt_of_ne {c p x : ℝ × ℝ} {r : ℝ} (hr : 0 < r)
    (hpr : dist p c = r) (hx : x ∈ segment ℝ c p) (hne : x ≠ p) : dist x c < r := by
  rw [segment_eq_image_lineMap] at hx
  obtain ⟨t, ht, rfl⟩ := hx
  have ht_lt : t < 1 := lt_of_le_of_ne ht.2 fun ht1 => hne (by simp [ht1])
  have h1 : AffineMap.lineMap c p t - c = t • (p - c) := by
    ext <;> simp [AffineMap.lineMap_apply] <;> ring
  rw [dist_eq_norm, h1, norm_smul, Real.norm_of_nonneg ht.1]
  rw [dist_eq_norm] at hpr
  rw [hpr]
  nlinarith

private lemma radial_inter_eq_singleton {c p q : ℝ × ℝ} {r : ℝ} (hr : 0 < r)
    (hpr : dist p c = r) (hqr : dist q c = r) (hpq : p ≠ q) :
    segment ℝ c p ∩ segment ℝ c q ⊆ {c} := by
  rintro x ⟨hxp, hxq⟩
  rw [segment_eq_image_lineMap] at hxp hxq
  obtain ⟨t, ht, rfl⟩ := hxp
  obtain ⟨s, hs, hts⟩ := hxq
  have h1 : t • (p - c) = s • (q - c) := by
    have hdiff : AffineMap.lineMap c p t - c = AffineMap.lineMap c q s - c := by
      rw [hts]
    have hl : AffineMap.lineMap c p t - c = t • (p - c) := by
      ext <;> simp [AffineMap.lineMap_apply] <;> ring
    have hr' : AffineMap.lineMap c q s - c = s • (q - c) := by
      ext <;> simp [AffineMap.lineMap_apply] <;> ring
    rw [← hl, ← hr']
    exact hdiff
  have hnorm : ‖t • (p - c)‖ = ‖s • (q - c)‖ := congrArg norm h1
  rw [norm_smul, norm_smul, Real.norm_of_nonneg ht.1, Real.norm_of_nonneg hs.1,
    ← dist_eq_norm, ← dist_eq_norm, hpr, hqr] at hnorm
  have hts_eq : t = s := mul_right_cancel₀ hr.ne' hnorm
  by_cases ht0 : t = 0
  · simp [ht0]
  · exfalso
    rw [hts_eq] at h1
    have hsub : p - c = q - c := smul_right_injective (ℝ × ℝ) (hts_eq ▸ ht0) h1
    exact hpq (sub_left_inj.mp hsub)

/-! ### Section 3: Truncating and sampling a `PlanarDrawing` -/

private lemma planarDrawing_edge_orient {W : Type*} (H : SimpleGraph W)
    (d : PC004484.PlanarDrawing H) (e : H.edgeSet) :
    ∃ u v : W, e.val = s(u, v) ∧ u ≠ v ∧
      d.edgeCurve e 0 = d.vertex u ∧ d.edgeCurve e 1 = d.vertex v := by
  obtain ⟨a, b, hab⟩ : ∃ a b : W, e.val = s(a, b) :=
    Sym2.ind (fun a b => ⟨a, b, rfl⟩) e.val
  have hadj : H.Adj a b := by
    have hmem : s(a, b) ∈ H.edgeSet := hab ▸ e.property
    exact hmem
  have hne : a ≠ b := H.ne_of_adj hadj
  have hend := d.edgeEndpoints e
  rw [hab] at hend
  change s(d.edgeCurve e 0, d.edgeCurve e 1) = s(d.vertex a, d.vertex b) at hend
  rcases Sym2.eq_iff.mp hend with ⟨h0, h1⟩ | ⟨h0, h1⟩
  · exact ⟨a, b, hab, hne, h0, h1⟩
  · exact ⟨b, a, hab.trans Sym2.eq_swap, hne.symm, h0, h1⟩

theorem planarDrawing_to_polyDrawing {W : Type*} [Fintype W] [DecidableEq W]
    (H : SimpleGraph W) (d : PC004484.PlanarDrawing H) :
    Nonempty (PolyDrawing H) := by
  classical
  -- Orient every edge so γ_e(0) = vertex (u_e), γ_e(1) = vertex (v_e)
  have horient := planarDrawing_edge_orient H d
  choose u_e v_e he_val he_ne he_0 he_1 using horient

  -- Step 1: Choose ball radius r > 0
  have hr_pair : ∀ p : {p : W × W // p.1 ≠ p.2},
      0 < dist (d.vertex p.1.1) (d.vertex p.1.2) / 3 := by
    intro ⟨⟨a, b⟩, hab⟩
    have hpos : 0 < dist (d.vertex a) (d.vertex b) :=
      dist_pos.mpr fun heq => hab (d.vertex.injective heq)
    linarith
  obtain ⟨r1, hr1_pos, hr1_lt⟩ := exists_pos_lt_fintype _ hr_pair

  have hr_ew : ∀ p : {p : H.edgeSet × W // p.2 ∉ p.1.val},
      ∃ c : ℝ, 0 < c ∧ ∀ t : unitInterval, c < dist (d.vertex p.1.2) (d.edgeCurve p.1.1 t) := by
    intro ⟨⟨e, w⟩, hw⟩
    have hcomp : IsCompact (Set.univ : Set unitInterval) := isCompact_univ
    have hcont : ContinuousOn (fun t : unitInterval => dist (d.vertex w) (d.edgeCurve e t)) Set.univ :=
      (continuous_const.dist (d.edgeCurve e).continuous).continuousOn
    obtain ⟨t0, _, ht0_min⟩ := hcomp.exists_isMinOn ⟨0, trivial⟩ hcont
    have hpos : 0 < dist (d.vertex w) (d.edgeCurve e t0) := by
      rw [dist_pos]
      intro heq
      exact hw (d.vertexOnEdge e w ⟨t0, heq.symm⟩)
    refine ⟨dist (d.vertex w) (d.edgeCurve e t0) / 2, by linarith, fun t => ?_⟩
    have hle : dist (d.vertex w) (d.edgeCurve e t0) ≤ dist (d.vertex w) (d.edgeCurve e t) :=
      ht0_min trivial
    linarith
  choose c_ew hc_ew_pos hc_ew_lt using hr_ew
  obtain ⟨r2, hr2_pos, hr2_lt⟩ := exists_pos_lt_fintype c_ew hc_ew_pos

  let r : ℝ := min r1 r2
  have hr_pos : 0 < r := lt_min hr1_pos hr2_pos
  have hr_vv : ∀ a b : W, a ≠ b → 3 * r < dist (d.vertex a) (d.vertex b) := by
    intro a b hab
    have h1 : r ≤ r1 := min_le_left _ _
    have h2 : r1 < dist (d.vertex a) (d.vertex b) / 3 := hr1_lt ⟨(a, b), hab⟩
    linarith
  have hr_vw : ∀ (e : H.edgeSet) (w : W), w ∉ e.val →
      ∀ t : unitInterval, r < dist (d.vertex w) (d.edgeCurve e t) := by
    intro e w hw t
    have h1 : r ≤ r2 := min_le_right _ _
    have h2 : r2 < c_ew ⟨(e, w), hw⟩ := hr2_lt ⟨(e, w), hw⟩
    have h3 : c_ew ⟨(e, w), hw⟩ < dist (d.vertex w) (d.edgeCurve e t) := hc_ew_lt ⟨(e, w), hw⟩ t
    linarith

  -- Lift edge curves to continuous functions ℝ → ℝ × ℝ via projIcc
  let γR : H.edgeSet → ℝ → ℝ × ℝ := fun e t =>
    d.edgeCurve e (Set.projIcc (0 : ℝ) 1 zero_le_one t)
  have hγR_cont : ∀ e, Continuous (γR e) := fun e =>
    (d.edgeCurve e).continuous.comp continuous_projIcc
  have hγR_mem_range : ∀ e t, γR e t ∈ Set.range (d.edgeCurve e) := fun e t =>
    ⟨Set.projIcc 0 1 zero_le_one t, rfl⟩
  have hγR_0 : ∀ e, γR e 0 = d.vertex (u_e e) := by
    intro e
    have h0 : Set.projIcc (0 : ℝ) 1 zero_le_one 0 = (0 : unitInterval) := by
      ext; simp [Set.projIcc_left]
    simp [γR, h0, he_0 e]
  have hγR_1 : ∀ e, γR e 1 = d.vertex (v_e e) := by
    intro e
    have h1 : Set.projIcc (0 : ℝ) 1 zero_le_one 1 = (1 : unitInterval) := by
      ext; simp [Set.projIcc_right]
    simp [γR, h1, he_1 e]

  -- Step 2: Truncation times t_v and t_u for each edge
  let Bv : H.edgeSet → Set ℝ := fun e =>
    {t ∈ Set.Icc (0 : ℝ) 1 | dist (γR e t) (d.vertex (v_e e)) ≤ r}
  have hBv_compact : ∀ e, IsCompact (Bv e) := fun e =>
    isCompact_Icc.of_isClosed_subset
      (isClosed_Icc.inter (isClosed_le ((hγR_cont e).dist continuous_const) continuous_const))
      (fun _ ht => ht.1)
  have hBv_nonempty : ∀ e, (Bv e).Nonempty := fun e =>
    ⟨1, ⟨zero_le_one, le_rfl⟩, by rw [hγR_1 e, dist_self]; exact hr_pos.le⟩
  let tv : H.edgeSet → ℝ := fun e => sInf (Bv e)
  have htv_mem : ∀ e, tv e ∈ Bv e := fun e => (hBv_compact e).sInf_mem (hBv_nonempty e)
  have htv_le : ∀ e t, t ∈ Bv e → tv e ≤ t := fun e t ht => csInf_le (hBv_compact e).bddBelow ht
  have htv_pos : ∀ e, 0 < tv e := by
    intro e
    apply lt_of_le_of_ne (htv_mem e).1.1
    intro h0
    have hle := (htv_mem e).2
    rw [← h0, hγR_0 e] at hle
    have hgt := hr_vv (u_e e) (v_e e) (he_ne e)
    linarith
  have htv_dist : ∀ e, dist (γR e (tv e)) (d.vertex (v_e e)) = r := by
    intro e
    apply le_antisymm (htv_mem e).2
    by_contra hlt
    push_neg at hlt
    have hcont : ContinuousAt (fun t => dist (γR e t) (d.vertex (v_e e))) (tv e) :=
      ((hγR_cont e).dist continuous_const).continuousAt
    have hopen : {t | dist (γR e t) (d.vertex (v_e e)) < r} ∈ nhds (tv e) :=
      (isOpen_lt ((hγR_cont e).dist continuous_const) continuous_const).mem_nhds hlt
    obtain ⟨ε, hε_pos, hε_ball⟩ := Metric.mem_nhds_iff.mp hopen
    let t' : ℝ := tv e - min (tv e / 2) (ε / 2)
    have ht'_lt : t' < tv e := by
      have : 0 < min (tv e / 2) (ε / 2) := lt_min (by linarith [htv_pos e]) (by linarith)
      linarith
    have ht'_Icc : t' ∈ Set.Icc (0 : ℝ) 1 := by
      have hm1 : min (tv e / 2) (ε / 2) ≤ tv e / 2 := min_le_left _ _
      constructor
      · linarith [htv_pos e]
      · linarith [(htv_mem e).1.2]
    have ht'_in : t' ∈ Metric.ball (tv e) ε := by
      rw [Metric.mem_ball, Real.dist_eq]
      have hm2 : min (tv e / 2) (ε / 2) ≤ ε / 2 := min_le_right _ _
      have hm0 : 0 < min (tv e / 2) (ε / 2) := lt_min (by linarith [htv_pos e]) (by linarith)
      rw [abs_of_neg (by linarith)]
      linarith
    have ht'_Bv : t' ∈ Bv e := ⟨ht'_Icc, le_of_lt (hε_ball ht'_in)⟩
    linarith [htv_le e t' ht'_Bv]

  let Bu : H.edgeSet → Set ℝ := fun e =>
    {t ∈ Set.Icc (0 : ℝ) (tv e) | dist (γR e t) (d.vertex (u_e e)) ≤ r}
  have hBu_compact : ∀ e, IsCompact (Bu e) := fun e =>
    isCompact_Icc.of_isClosed_subset
      (isClosed_Icc.inter (isClosed_le ((hγR_cont e).dist continuous_const) continuous_const))
      (fun _ ht => ht.1)
  have hBu_nonempty : ∀ e, (Bu e).Nonempty := fun e =>
    ⟨0, ⟨le_rfl, (htv_pos e).le⟩, by rw [hγR_0 e, dist_self]; exact hr_pos.le⟩
  let tu : H.edgeSet → ℝ := fun e => sSup (Bu e)
  have htu_mem : ∀ e, tu e ∈ Bu e := fun e => (hBu_compact e).sSup_mem (hBu_nonempty e)
  have htu_ge : ∀ e t, t ∈ Bu e → t ≤ tu e := fun e t ht => le_csSup (hBu_compact e).bddAbove ht
  have htu_lt_tv : ∀ e, tu e < tv e := by
    intro e
    apply lt_of_le_of_ne (htu_mem e).1.2
    intro heq
    have h1 : dist (γR e (tv e)) (d.vertex (u_e e)) ≤ r := heq ▸ (htu_mem e).2
    have h2 : dist (γR e (tv e)) (d.vertex (v_e e)) ≤ r := (htv_mem e).2
    have h3 : dist (d.vertex (u_e e)) (d.vertex (v_e e)) ≤
        dist (d.vertex (u_e e)) (γR e (tv e)) + dist (γR e (tv e)) (d.vertex (v_e e)) :=
      dist_triangle _ _ _
    rw [dist_comm (d.vertex (u_e e)) (γR e (tv e))] at h3
    linarith [hr_vv (u_e e) (v_e e) (he_ne e)]
  have htu_dist : ∀ e, dist (γR e (tu e)) (d.vertex (u_e e)) = r := by
    intro e
    apply le_antisymm (htu_mem e).2
    by_contra hlt
    push_neg at hlt
    have hopen : {t | dist (γR e t) (d.vertex (u_e e)) < r} ∈ nhds (tu e) :=
      (isOpen_lt ((hγR_cont e).dist continuous_const) continuous_const).mem_nhds hlt
    obtain ⟨ε, hε_pos, hε_ball⟩ := Metric.mem_nhds_iff.mp hopen
    let dlt : ℝ := min ((tv e - tu e) / 2) (ε / 2)
    have hdlt_pos : 0 < dlt := lt_min (by linarith [htu_lt_tv e]) (by linarith)
    let t' : ℝ := tu e + dlt
    have ht'_Icc : t' ∈ Set.Icc (0 : ℝ) (tv e) := by
      have hm1 : dlt ≤ (tv e - tu e) / 2 := min_le_left _ _
      exact ⟨by linarith [(htu_mem e).1.1], by linarith⟩
    have ht'_in : t' ∈ Metric.ball (tu e) ε := by
      rw [Metric.mem_ball, Real.dist_eq]
      have hm2 : dlt ≤ ε / 2 := min_le_right _ _
      rw [abs_of_pos (by linarith)]
      linarith
    have ht'_Bu : t' ∈ Bu e := ⟨ht'_Icc, le_of_lt (hε_ball ht'_in)⟩
    linarith [htu_ge e t' ht'_Bu]

  -- Truncated arcs K e and radial segments Ru e, Rv e
  let K : H.edgeSet → Set (ℝ × ℝ) := fun e => γR e '' Set.Icc (tu e) (tv e)
  let Ru : H.edgeSet → Set (ℝ × ℝ) := fun e => segment ℝ (d.vertex (u_e e)) (γR e (tu e))
  let Rv : H.edgeSet → Set (ℝ × ℝ) := fun e => segment ℝ (d.vertex (v_e e)) (γR e (tv e))

  have hK_compact : ∀ e, IsCompact (K e) := fun e => isCompact_Icc.image (hγR_cont e)
  have hRu_compact : ∀ e, IsCompact (Ru e) := fun e => isCompact_segment_prod _ _
  have hRv_compact : ∀ e, IsCompact (Rv e) := fun e => isCompact_segment_prod _ _

  have hK_dist : ∀ e, ∀ x ∈ K e, ∀ w : W, r ≤ dist x (d.vertex w) := by
    intro e x hx w
    obtain ⟨t, ht, rfl⟩ := hx
    have ht01 : t ∈ Set.Icc (0 : ℝ) 1 :=
      ⟨(htu_mem e).1.1.trans ht.1, ht.2.trans (htv_mem e).1.2⟩
    by_cases hwv : w = v_e e
    · subst hwv
      by_cases hteq : t = tv e
      · rw [hteq, htv_dist e]
      · have ht_lt : t < tv e := lt_of_le_of_ne ht.2 hteq
        by_contra hlt
        push_neg at hlt
        have hmem : t ∈ Bv e := ⟨ht01, hlt.le⟩
        linarith [htv_le e t hmem]
    · by_cases hwu : w = u_e e
      · subst hwu
        by_cases hteq : t = tu e
        · rw [hteq, htu_dist e]
        · have ht_gt : tu e < t := lt_of_le_of_ne ht.1 (Ne.symm hteq)
          by_contra hlt
          push_neg at hlt
          have hmem : t ∈ Bu e := ⟨⟨ht01.1, ht.2⟩, hlt.le⟩
          linarith [htu_ge e t hmem]
      · have hw_not : w ∉ e.val := by
          rw [he_val e, Sym2.mem_iff]
          rintro (rfl | rfl) <;> contradiction
        have hlt := hr_vw e w hw_not (Set.projIcc 0 1 zero_le_one t)
        rw [dist_comm] at hlt
        exact hlt.le

  have hK_sub_range : ∀ e, K e ⊆ Set.range (d.edgeCurve e) := by
    rintro e _ ⟨t, _, rfl⟩
    exact hγR_mem_range e t

  have hK_disj : ∀ {e f : H.edgeSet}, e ≠ f → Disjoint (K e) (K f) := by
    intro e f hef
    rw [Set.disjoint_left]
    intro x hxe hxf
    have hint : x ∈ Set.range (d.edgeCurve e) ∩ Set.range (d.edgeCurve f) :=
      ⟨hK_sub_range e hxe, hK_sub_range f hxf⟩
    obtain ⟨w, _, rfl⟩ := d.edgesMeetAtCommonVertex hef hint
    have hge := hK_dist e (d.vertex w) hxe w
    rw [dist_self] at hge
    linarith

  have hK_disj_Ru : ∀ {e f : H.edgeSet}, e ≠ f → Disjoint (K e) (Ru f) := by
    intro e f hef
    rw [Set.disjoint_left]
    intro x hxe hxf
    by_cases hxend : x = γR f (tu f)
    · have hxKf : x ∈ K f := ⟨tu f, ⟨le_rfl, (htu_lt_tv f).le⟩, hxend.symm⟩
      exact Set.disjoint_left.mp (hK_disj hef) hxe hxKf
    · have hlt : dist x (d.vertex (u_e f)) < r :=
        radial_dist_lt_of_ne hr_pos (htu_dist f) hxf hxend
      have hge := hK_dist e x hxe (u_e f)
      linarith

  have hK_disj_Rv : ∀ {e f : H.edgeSet}, e ≠ f → Disjoint (K e) (Rv f) := by
    intro e f hef
    rw [Set.disjoint_left]
    intro x hxe hxf
    by_cases hxend : x = γR f (tv f)
    · have hxKf : x ∈ K f := ⟨tv f, ⟨(htu_lt_tv f).le, le_rfl⟩, hxend.symm⟩
      exact Set.disjoint_left.mp (hK_disj hef) hxe hxKf
    · have hlt : dist x (d.vertex (v_e f)) < r :=
        radial_dist_lt_of_ne hr_pos (htv_dist f) hxf hxend
      have hge := hK_dist e x hxe (v_e f)
      linarith

  -- Radial segment intersections between distinct edges
  have hrad_inter : ∀ {e f : H.edgeSet}, e ≠ f →
      (Ru e ∪ Rv e) ∩ (Ru f ∪ Rv f) ⊆ d.vertex '' {w | w ∈ e.val ∧ w ∈ f.val} := by
    intro e f hef x ⟨hxe, hxf⟩
    have haux : ∀ (a b : W) (pa pb : ℝ × ℝ),
        a ∈ e.val → b ∈ f.val →
        dist pa (d.vertex a) = r → dist pb (d.vertex b) = r →
        pa ∈ K e → pb ∈ K f →
        x ∈ segment ℝ (d.vertex a) pa → x ∈ segment ℝ (d.vertex b) pb →
        x ∈ d.vertex '' {w | w ∈ e.val ∧ w ∈ f.val} := by
      intro a b pa pb ha hb hpa hpb hpaK hpbK hxa hxb
      by_cases hab : a = b
      · subst hab
        have hpne : pa ≠ pb := fun heq => Set.disjoint_left.mp (hK_disj hef) hpaK (heq ▸ hpbK)
        have hxeq : x = d.vertex a :=
          Set.mem_singleton_iff.mp (radial_inter_eq_singleton hr_pos hpa hpb hpne ⟨hxa, hxb⟩)
        exact ⟨a, ⟨ha, hb⟩, hxeq.symm⟩
      · exfalso
        have h1 : dist x (d.vertex a) ≤ r := radial_dist_le hpa hxa
        have h2 : dist x (d.vertex b) ≤ r := radial_dist_le hpb hxb
        have h3 := dist_triangle (d.vertex a) x (d.vertex b)
        rw [dist_comm (d.vertex a) x] at h3
        linarith [hr_vv a b hab]
    have hue : u_e e ∈ e.val := by rw [he_val e]; exact Sym2.mem_mk_left _ _
    have hve : v_e e ∈ e.val := by rw [he_val e]; exact Sym2.mem_mk_right _ _
    have huf : u_e f ∈ f.val := by rw [he_val f]; exact Sym2.mem_mk_left _ _
    have hvf : v_e f ∈ f.val := by rw [he_val f]; exact Sym2.mem_mk_right _ _
    have hpu_e : γR e (tu e) ∈ K e := ⟨tu e, ⟨le_rfl, (htu_lt_tv e).le⟩, rfl⟩
    have hpv_e : γR e (tv e) ∈ K e := ⟨tv e, ⟨(htu_lt_tv e).le, le_rfl⟩, rfl⟩
    have hpu_f : γR f (tu f) ∈ K f := ⟨tu f, ⟨le_rfl, (htu_lt_tv f).le⟩, rfl⟩
    have hpv_f : γR f (tv f) ∈ K f := ⟨tv f, ⟨(htu_lt_tv f).le, le_rfl⟩, rfl⟩
    rcases hxe with hxe | hxe <;> rcases hxf with hxf | hxf
    · exact haux _ _ _ _ hue huf (htu_dist e) (htu_dist f) hpu_e hpu_f hxe hxf
    · exact haux _ _ _ _ hue hvf (htu_dist e) (htv_dist f) hpu_e hpv_f hxe hxf
    · exact haux _ _ _ _ hve huf (htv_dist e) (htu_dist f) hpv_e hpu_f hxe hxf
    · exact haux _ _ _ _ hve hvf (htv_dist e) (htv_dist f) hpv_e hpv_f hxe hxf

  -- Step 3: Choose sampling tolerance δ > 0
  have hsep : ∀ p : {p : H.edgeSet × H.edgeSet // p.1 ≠ p.2},
      ∃ c : ℝ, 0 < c ∧
        (∀ x ∈ K p.1.1, ∀ y ∈ K p.1.2 ∪ Ru p.1.2 ∪ Rv p.1.2, c < dist x y) := by
    intro ⟨⟨e, f⟩, hef⟩
    have hcompL : IsCompact (K f ∪ Ru f ∪ Rv f) :=
      ((hK_compact f).union (hRu_compact f)).union (hRv_compact f)
    have hdisj : Disjoint (K e) (K f ∪ Ru f ∪ Rv f) :=
      ((hK_disj hef).union_right (hK_disj_Ru hef)).union_right (hK_disj_Rv hef)
    exact exists_dist_pos_of_compact_disjoint (hK_compact e) hcompL hdisj
  choose c_ef hc_ef_pos hc_ef_lt using hsep
  obtain ⟨d1, hd1_pos, hd1_lt⟩ := exists_pos_lt_fintype c_ef hc_ef_pos
  let δ : ℝ := min (r / 4) (d1 / 3)
  have hδ_pos : 0 < δ := lt_min (by linarith) (by linarith)
  have hδ_r : 2 * δ < r := by
    have : δ ≤ r / 4 := min_le_left _ _
    linarith
  have hδ_sep : ∀ {e f : H.edgeSet}, e ≠ f →
      ∀ x ∈ K e, ∀ y ∈ K f ∪ Ru f ∪ Rv f, 3 * δ < dist x y := by
    intro e f hef x hx y hy
    have h1 : δ ≤ d1 / 3 := min_le_right _ _
    have h2 : d1 < c_ef ⟨(e, f), hef⟩ := hd1_lt ⟨(e, f), hef⟩
    have h3 : c_ef ⟨(e, f), hef⟩ < dist x y := hc_ef_lt ⟨(e, f), hef⟩ x hx y hy
    linarith

  -- Step 4: Uniformly sample each truncated arc γR e on [tu e, tv e]
  have hsample : ∀ e : H.edgeSet, ∃ q : List (ℝ × ℝ), ∃ hq : 2 ≤ q.length,
      q[0]'(by omega) = d.vertex (u_e e) ∧
      q[q.length - 1]'(by omega) = d.vertex (v_e e) ∧
      chainUnion q ⊆ Ru e ∪ Rv e ∪ {x | ∃ y ∈ K e, dist x y < δ} := by
    intro e
    have huc : UniformContinuousOn (γR e) (Set.Icc (0 : ℝ) 1) :=
      isCompact_Icc.uniformContinuousOn_of_continuous (hγR_cont e).continuousOn
    rw [Metric.uniformContinuousOn_iff] at huc
    obtain ⟨η, hη_pos, hη⟩ := huc δ hδ_pos
    obtain ⟨N, hN_pos, hN_lt⟩ : ∃ N : ℕ, 1 ≤ N ∧ (1 : ℝ) / N < η := by
      obtain ⟨N, hN⟩ := exists_nat_one_div_lt hη_pos
      exact ⟨N + 1, by omega, by simpa using hN⟩
    let s : ℕ → ℝ := fun k => tu e + (k : ℝ) / (N : ℝ) * (tv e - tu e)
    have hs_Icc : ∀ k ≤ N, s k ∈ Set.Icc (tu e) (tv e) := by
      intro k hk
      have hN0 : (0 : ℝ) < N := by exact_mod_cast (show 0 < N by omega)
      have hk0 : (0 : ℝ) ≤ k := Nat.cast_nonneg k
      have hkN : (k : ℝ) / (N : ℝ) ≤ 1 := (div_le_one hN0).mpr (by exact_mod_cast hk)
      have hdiv0 : 0 ≤ (k : ℝ) / (N : ℝ) := div_nonneg hk0 hN0.le
      have hdiff : 0 ≤ tv e - tu e := by linarith [htu_lt_tv e]
      constructor
      · simp only [s]; nlinarith
      · simp only [s]; nlinarith
    have hs_01 : ∀ k ≤ N, s k ∈ Set.Icc (0 : ℝ) 1 := fun k hk =>
      ⟨(htu_mem e).1.1.trans (hs_Icc k hk).1, (hs_Icc k hk).2.trans (htv_mem e).1.2⟩
    have hs_0 : s 0 = tu e := by simp [s]
    have hs_N : s N = tv e := by
      have hN0 : (N : ℝ) ≠ 0 := by exact_mod_cast (show N ≠ 0 by omega)
      simp [s, div_self hN0]
    let mid : List (ℝ × ℝ) := List.ofFn fun k : Fin (N + 1) => γR e (s k.1)
    let q : List (ℝ × ℝ) := d.vertex (u_e e) :: (mid ++ [d.vertex (v_e e)])
    have hmid_len : mid.length = N + 1 := by simp [mid]
    have hq_len : q.length = N + 3 := by simp [q, hmid_len]
    have hq_2 : 2 ≤ q.length := by omega
    refine ⟨q, hq_2, rfl, ?_, ?_⟩
    · have hidx : q.length - 1 = (N + 1) + 1 := by omega
      have hget : q[q.length - 1]'(by omega) = q[(N + 1) + 1]'(by omega) := by congr 1
      rw [hget]
      change (mid ++ [d.vertex (v_e e)])[N + 1]'(by simp [hmid_len]) = d.vertex (v_e e)
      rw [List.getElem_append_right (by omega)]
      simp [hmid_len]
    · intro x hx
      obtain ⟨j, hj, hxj⟩ := Set.mem_iUnion₂.mp hx
      have hj_lt : j < N + 2 := by omega
      by_cases hj0 : j = 0
      · subst hj0
        have h0 : q[0]'(by omega) = d.vertex (u_e e) := rfl
        have h1 : q[1]'hj = γR e (tu e) := by
          change (mid ++ [d.vertex (v_e e)])[0]'(by simp [hmid_len]) = γR e (tu e)
          rw [List.getElem_append_left (by omega)]
          simp [mid, hs_0]
        rw [h0, h1] at hxj
        exact Or.inl (Or.inl hxj)
      · by_cases hj_last : j = N + 1
        · subst hj_last
          have h1 : q[N + 1]'(by omega) = γR e (tv e) := by
            change (mid ++ [d.vertex (v_e e)])[N]'(by simp [hmid_len]) = γR e (tv e)
            rw [List.getElem_append_left (by omega)]
            simp only [mid, List.getElem_ofFn, hs_N]
          have h2 : q[N + 2]'hj = d.vertex (v_e e) := by
            change (mid ++ [d.vertex (v_e e)])[N + 1]'(by simp [hmid_len]) = d.vertex (v_e e)
            rw [List.getElem_append_right (by omega)]
            simp [hmid_len]
          rw [h1, h2, segment_symm] at hxj
          exact Or.inl (Or.inr hxj)
        · -- Middle segment j ∈ [1, N], corresponding to k = j - 1 ∈ [0, N - 1]
          let k : ℕ := j - 1
          have hk_lt : k < N := by omega
          have hq1 : q[j]'(by omega) = γR e (s k) := by
            have hj_eq : j = k + 1 := by omega
            have hget : q[j]'(by omega) = q[k + 1]'(by omega) := by congr 1
            rw [hget]
            change (mid ++ [d.vertex (v_e e)])[k]'(by simp [hmid_len]; omega) = γR e (s k)
            rw [List.getElem_append_left (by omega)]
            simp only [mid, List.getElem_ofFn]
          have hq2 : q[j + 1]'hj = γR e (s (k + 1)) := by
            have hj_eq : j + 1 = (k + 1) + 1 := by omega
            have hget : q[j + 1]'hj = q[(k + 1) + 1]'(by omega) := by congr 1
            rw [hget]
            change (mid ++ [d.vertex (v_e e)])[k + 1]'(by simp [hmid_len]; omega) = γR e (s (k + 1))
            rw [List.getElem_append_left (by omega)]
            simp only [mid, List.getElem_ofFn]
          rw [hq1, hq2] at hxj
          have hdist_step : dist (s k) (s (k + 1)) < η := by
            rw [Real.dist_eq]
            have hN0 : (0 : ℝ) < N := by exact_mod_cast (show 0 < N by omega)
            have hdiff_s : s k - s (k + 1) = -((tv e - tu e) / N) := by
              simp only [s, Nat.cast_add, Nat.cast_one]
              field_simp
              ring
            rw [hdiff_s, abs_neg, abs_of_pos (div_pos (by linarith [htu_lt_tv e]) hN0)]
            have hspan : tv e - tu e ≤ 1 := by
              linarith [(htu_mem e).1.1, (htv_mem e).1.2]
            calc (tv e - tu e) / N ≤ 1 / N := div_le_div_of_nonneg_right hspan hN0.le
              _ < η := hN_lt
          have hdist_γ : dist (γR e (s k)) (γR e (s (k + 1))) < δ :=
            hη (s k) (hs_01 k (by omega)) (s (k + 1)) (hs_01 (k + 1) (by omega)) hdist_step
          have hdist_x : dist x (γR e (s k)) < δ :=
            (dist_segment_left_le hxj).trans_lt hdist_γ
          exact Or.inr ⟨γR e (s k), ⟨s k, hs_Icc k (by omega), rfl⟩, hdist_x⟩

  choose q_e hq_len hq_0 hq_last hq_sub using hsample

  -- Check non-crossing properties of chainUnion (q_e e)
  have hC_no_vertex : ∀ (e : H.edgeSet) (w : W), w ∉ e.val → d.vertex w ∉ chainUnion (q_e e) := by
    intro e w hw hmem
    have h1 := hq_sub e hmem
    rcases h1 with (hru | hrv) | ⟨y, hyK, hxy⟩
    · have hle : dist (d.vertex w) (d.vertex (u_e e)) ≤ r := radial_dist_le (htu_dist e) hru
      have hne : w ≠ u_e e := fun heq => hw (by rw [he_val e, heq]; exact Sym2.mem_mk_left _ _)
      linarith [hr_vv w (u_e e) hne]
    · have hle : dist (d.vertex w) (d.vertex (v_e e)) ≤ r := radial_dist_le (htv_dist e) hrv
      have hne : w ≠ v_e e := fun heq => hw (by rw [he_val e, heq]; exact Sym2.mem_mk_right _ _)
      linarith [hr_vv w (v_e e) hne]
    · have hge : r ≤ dist y (d.vertex w) := hK_dist e y hyK w
      rw [dist_comm] at hxy
      linarith

  have hC_inter : ∀ {e f : H.edgeSet}, e ≠ f →
      chainUnion (q_e e) ∩ chainUnion (q_e f) ⊆ d.vertex '' {w | w ∈ e.val ∧ w ∈ f.val} := by
    intro e f hef x ⟨hxe, hxf⟩
    have h1 := hq_sub e hxe
    have h2 := hq_sub f hxf
    rcases h1 with hre | ⟨ye, hyeK, hxe_ye⟩
    · rcases h2 with hrf | ⟨yf, hyfK, hxf_yf⟩
      · exact hrad_inter hef ⟨hre, hrf⟩
      · exfalso
        have hsep_lt : 3 * δ < dist yf x :=
          hδ_sep hef.symm yf hyfK x (by rcases hre with h | h; exact Or.inl (Or.inr h); exact Or.inr h)
        rw [dist_comm] at hxf_yf
        linarith
    · rcases h2 with hrf | ⟨yf, hyfK, hxf_yf⟩
      · exfalso
        have hsep_lt : 3 * δ < dist ye x :=
          hδ_sep hef ye hyeK x (by rcases hrf with h | h; exact Or.inl (Or.inr h); exact Or.inr h)
        rw [dist_comm] at hxe_ye
        linarith
      · exfalso
        have hsep_lt : 3 * δ < dist ye yf :=
          hδ_sep hef ye hyeK yf (Or.inl (Or.inl hyfK))
        have htri := dist_triangle ye x yf
        rw [dist_comm ye x] at htri
        linarith

  -- Step 5: Shortcut each polygonal chain q_e e into a simple chain!
  have hsc : ∀ e : H.edgeSet,
      Nonempty (SimpleChain (d.vertex (u_e e)) (d.vertex (v_e e)) (chainUnion (q_e e))) := by
    intro e
    have hne_end : (q_e e)[0]'(by have := hq_len e; omega) ≠
        (q_e e)[(q_e e).length - 1]'(by have := hq_len e; omega) := by
      rw [hq_0 e, hq_last e]
      exact fun heq => he_ne e (d.vertex.injective heq)
    obtain ⟨sc⟩ := exists_simpleChain (q_e e) (hq_len e) hne_end
    exact ⟨{
      pts := sc.pts
      len := sc.len
      head_eq := sc.head_eq.trans (hq_0 e)
      last_eq := sc.last_eq.trans (hq_last e)
      nodup := sc.nodup
      simple := sc.simple
      subset_union := sc.subset_union
    }⟩
  let sc := fun e => Classical.choice (hsc e)

  -- Step 6: Assemble PolyDrawing H!
  refine ⟨{
    vertex := d.vertex
    edgePath := fun e => (sc e).pts
    path_len := fun e => (sc e).len
    path_endpoints := fun e => by
      rw [(sc e).head_eq, (sc e).last_eq, he_val e]
      rfl
    path_nodup := fun e => (sc e).nodup
    path_simple := fun e => (sc e).simple
    vertex_not_on_other_edge := fun e w i hi hw => by
      by_contra hnot
      have hmem : d.vertex w ∈ chainUnion (q_e e) :=
        (sc e).subset_union (Set.mem_iUnion₂.mpr ⟨i, hi, hw⟩)
      exact hC_no_vertex e w hnot hmem
    edges_disjoint := fun {e f} hef i j hi hj x ⟨hxe, hxf⟩ => by
      have h1 : x ∈ chainUnion (q_e e) := (sc e).subset_union (Set.mem_iUnion₂.mpr ⟨i, hi, hxe⟩)
      have h2 : x ∈ chainUnion (q_e f) := (sc f).subset_union (Set.mem_iUnion₂.mpr ⟨j, hj, hxf⟩)
      exact hC_inter hef ⟨h1, h2⟩
  }⟩

end PC004484Poly

namespace PC004484Sweep

open PC004484Poly
open scoped Sym2

/-! ### Section 1: Open-set connectedness under removing points and simple polygonal paths -/

private lemma isPreconnected_openRect (a b c d : ℝ) :
    IsPreconnected (Set.Ioo a b ×ˢ Set.Ioo c d) :=
  (convex_Ioo a b |>.prod (convex_Ioo c d)).isPreconnected

private lemma isPreconnected_diff_singleton {U : Set (ℝ × ℝ)} (hU_open : IsOpen U)
    (hU_conn : IsPreconnected U) (p : ℝ × ℝ) : IsPreconnected (U \ {p}) := by
  by_cases hp : p ∈ U
  · obtain ⟨r, hr_pos, hr_sub⟩ := Metric.isOpen_iff.mp hU_open p hp
    -- Open square (p.1 - r, p.1 + r) × (p.2 - r, p.2 + r) ⊆ Metric.ball p r ⊆ U
    have hsq_sub : Set.Ioo (p.1 - r) (p.1 + r) ×ˢ Set.Ioo (p.2 - r) (p.2 + r) ⊆ U := by
      intro q hq
      apply hr_sub
      rw [Metric.mem_ball, Prod.dist_eq, Real.dist_eq, Real.dist_eq]
      exact max_lt (abs_sub_lt_iff.mpr ⟨by linarith [hq.1.2], by linarith [hq.1.1]⟩)
        (abs_sub_lt_iff.mpr ⟨by linarith [hq.2.2], by linarith [hq.2.1]⟩)
    let Q := Set.Ioo (p.1 - r) (p.1 + r) ×ˢ Set.Ioo (p.2 - r) (p.2 + r)
    let B1 := Set.Ioo p.1 (p.1 + r) ×ˢ Set.Ioo (p.2 - r) (p.2 + r)
    let B2 := Set.Ioo (p.1 - r) (p.1 + r) ×ˢ Set.Ioo p.2 (p.2 + r)
    let B3 := Set.Ioo (p.1 - r) p.1 ×ˢ Set.Ioo (p.2 - r) (p.2 + r)
    let B4 := Set.Ioo (p.1 - r) (p.1 + r) ×ˢ Set.Ioo (p.2 - r) p.2
    have h12 : IsPreconnected (B1 ∪ B2) :=
      (isPreconnected_openRect _ _ _ _).union' ⟨(p.1 + r / 2, p.2 + r / 2),
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩⟩
        (isPreconnected_openRect _ _ _ _)
    have h123 : IsPreconnected ((B1 ∪ B2) ∪ B3) :=
      h12.union' ⟨(p.1 - r / 2, p.2 + r / 2),
        Or.inr ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩⟩
        (isPreconnected_openRect _ _ _ _)
    have h1234 : IsPreconnected (((B1 ∪ B2) ∪ B3) ∪ B4) :=
      h123.union' ⟨(p.1 - r / 2, p.2 - r / 2),
        Or.inr ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩⟩
        (isPreconnected_openRect _ _ _ _)
    have hQ_eq : (((B1 ∪ B2) ∪ B3) ∪ B4) = Q \ {p} := by
      ext ⟨x, y⟩
      simp only [Set.mem_union, Set.mem_diff, Set.mem_singleton_iff, Set.mem_prod, Set.mem_Ioo,
        B1, B2, B3, B4, Q, Prod.ext_iff]
      constructor
      · rintro (((⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ | ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩) | ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩) |
          ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩)
        · exact ⟨⟨⟨by linarith, h2⟩, ⟨h3, h4⟩⟩, fun h => by linarith [h.1]⟩
        · exact ⟨⟨⟨h1, h2⟩, ⟨by linarith, h4⟩⟩, fun h => by linarith [h.2]⟩
        · exact ⟨⟨⟨h1, by linarith⟩, ⟨h3, h4⟩⟩, fun h => by linarith [h.1]⟩
        · exact ⟨⟨⟨h1, h2⟩, ⟨h3, by linarith⟩⟩, fun h => by linarith [h.2]⟩
      · rintro ⟨⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩, hne⟩
        by_cases hx : x = p.1
        · have hy : y ≠ p.2 := fun hy => hne ⟨hx, hy⟩
          rcases lt_or_gt_of_ne hy with hlt | hgt
          · exact Or.inr ⟨⟨h1, h2⟩, ⟨h3, hlt⟩⟩
          · exact Or.inl (Or.inl (Or.inr ⟨⟨h1, h2⟩, ⟨hgt, h4⟩⟩))
        · rcases lt_or_gt_of_ne hx with hlt | hgt
          · exact Or.inl (Or.inr ⟨⟨h1, hlt⟩, ⟨h3, h4⟩⟩)
          · exact Or.inl (Or.inl (Or.inl ⟨⟨hgt, h2⟩, ⟨h3, h4⟩⟩))
    have hQ_conn : IsPreconnected (Q \ {p}) := hQ_eq ▸ h1234
    -- Now prove IsPreconnected (U \ {p})
    intro A B hA hB hcov hneA hneB
    by_contra hemp
    rw [Set.not_nonempty_iff_eq_empty] at hemp
    have hdisj : ∀ x ∈ U \ {p}, ¬(x ∈ A ∧ x ∈ B) := by
      intro x hx hab
      have : x ∈ (U \ {p}) ∩ (A ∩ B) := ⟨hx, hab⟩
      rw [hemp] at this
      exact this
    have hQ_sub : Q \ {p} ⊆ U \ {p} := Set.diff_subset_diff_left hsq_sub
    have hQ_sub_AB : Q \ {p} ⊆ A ∪ B := hQ_sub.trans hcov
    have hQ_disj : ¬((Q \ {p} ∩ A).Nonempty ∧ (Q \ {p} ∩ B).Nonempty) := by
      rintro ⟨hQA, hQB⟩
      obtain ⟨x, hxQ, hxAB⟩ := hQ_conn A B hA hB hQ_sub_AB hQA hQB
      exact hdisj x (hQ_sub hxQ) hxAB
    -- Either Q \ {p} ⊆ A or Q \ {p} ⊆ B
    have hQ_in : (Q \ {p} ⊆ A) ∨ (Q \ {p} ⊆ B) := by
      by_cases hQA : (Q \ {p} ∩ A).Nonempty
      · left
        have hQB : ¬(Q \ {p} ∩ B).Nonempty := fun h => hQ_disj ⟨hQA, h⟩
        intro x hx
        rcases hQ_sub_AB hx with hxA | hxB
        · exact hxA
        · exact False.elim (hQB ⟨x, hx, hxB⟩)
      · right
        intro x hx
        rcases hQ_sub_AB hx with hxA | hxB
        · exact False.elim (hQA ⟨x, hx, hxA⟩)
        · exact hxB
    have hQ_open : IsOpen Q := isOpen_Ioo.prod isOpen_Ioo
    have hpQ : p ∈ Q := ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    have hcompl_open : IsOpen ({p}ᶜ : Set (ℝ × ℝ)) := isClosed_singleton.isOpen_compl
    rcases hQ_in with hsubA | hsubB
    · have hA'_open : IsOpen (A ∪ Q) := hA.union hQ_open
      have hB'_open : IsOpen (B ∩ {p}ᶜ) := hB.inter hcompl_open
      have hcov' : U ⊆ (A ∪ Q) ∪ (B ∩ {p}ᶜ) := by
        intro x hx
        by_cases hxp : x = p
        · exact Or.inl (Or.inr (hxp ▸ hpQ))
        · rcases hcov ⟨hx, hxp⟩ with hxA | hxB
          · exact Or.inl (Or.inl hxA)
          · exact Or.inr ⟨hxB, hxp⟩
      obtain ⟨a, ha⟩ := hneA
      obtain ⟨b, hb⟩ := hneB
      obtain ⟨x, hxU, hxAQ, hxB, hxp⟩ :=
        hU_conn (A ∪ Q) (B ∩ {p}ᶜ) hA'_open hB'_open hcov'
          ⟨a, ha.1.1, Or.inl ha.2⟩ ⟨b, hb.1.1, hb.2, hb.1.2⟩
      have hxA : x ∈ A := by
        rcases hxAQ with hxA | hxQ
        · exact hxA
        · exact hsubA ⟨hxQ, hxp⟩
      exact hdisj x ⟨hxU, hxp⟩ ⟨hxA, hxB⟩
    · have hB'_open : IsOpen (B ∪ Q) := hB.union hQ_open
      have hA'_open : IsOpen (A ∩ {p}ᶜ) := hA.inter hcompl_open
      have hcov' : U ⊆ (A ∩ {p}ᶜ) ∪ (B ∪ Q) := by
        intro x hx
        by_cases hxp : x = p
        · exact Or.inr (Or.inr (hxp ▸ hpQ))
        · rcases hcov ⟨hx, hxp⟩ with hxA | hxB
          · exact Or.inl ⟨hxA, hxp⟩
          · exact Or.inr (Or.inl hxB)
      obtain ⟨a, ha⟩ := hneA
      obtain ⟨b, hb⟩ := hneB
      obtain ⟨x, hxU, ⟨hxA, hxp⟩, hxBQ⟩ :=
        hU_conn (A ∩ {p}ᶜ) (B ∪ Q) hA'_open hB'_open hcov'
          ⟨a, ha.1.1, ha.2, ha.1.2⟩ ⟨b, hb.1.1, Or.inl hb.2⟩
      have hxB : x ∈ B := by
        rcases hxBQ with hxB | hxQ
        · exact hxB
        · exact hsubB ⟨hxQ, hxp⟩
      exact hdisj x ⟨hxU, hxp⟩ ⟨hxA, hxB⟩
  · simpa [Set.diff_singleton_eq_self hp] using hU_conn

private lemma isPreconnected_diff_unitHalfOpen {U : Set (ℝ × ℝ)} (hU_open : IsOpen U)
    (hU_conn : IsPreconnected U)
    (hL_sub : (Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)}) ⊆ U)
    (h1_not : ((1 : ℝ), (0 : ℝ)) ∉ U) :
    IsPreconnected (U \ (Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)})) := by
  let L0 : Set (ℝ × ℝ) := Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)}
  let Lc : Set (ℝ × ℝ) := Set.Icc (0 : ℝ) 1 ×ˢ {(0 : ℝ)}
  have hUL_eq : U \ L0 = U \ Lc := by
    ext ⟨x, y⟩
    simp only [Set.mem_diff, Set.mem_prod, Set.mem_Ico, Set.mem_Icc, Set.mem_singleton_iff, L0, Lc]
    constructor
    · rintro ⟨hxU, hnot⟩
      refine ⟨hxU, fun ⟨⟨hx0, hx1⟩, hy0⟩ => ?_⟩
      by_cases hx_eq : x = 1
      · exact h1_not (hx_eq ▸ hy0 ▸ hxU)
      · exact hnot ⟨⟨hx0, lt_of_le_of_ne hx1 hx_eq⟩, hy0⟩
    · rintro ⟨hxU, hnot⟩
      exact ⟨hxU, fun ⟨⟨hx0, hx1⟩, hy0⟩ => hnot ⟨⟨hx0, hx1.le⟩, hy0⟩⟩
  have hUL_open : IsOpen (U \ L0) := by
    rw [hUL_eq]
    exact hU_open.sdiff (isClosed_Icc.prod isClosed_singleton)
  intro A B hA hB hcov hneA hneB
  by_contra hemp
  rw [Set.not_nonempty_iff_eq_empty] at hemp
  let A0 := A ∩ (U \ L0)
  let B0 := B ∩ (U \ L0)
  have hA0_open : IsOpen A0 := hA.inter hUL_open
  have hB0_open : IsOpen B0 := hB.inter hUL_open
  have hdisj : Disjoint A0 B0 := by
    rw [Set.disjoint_left]
    intro x hxA hxB
    have : x ∈ (U \ L0) ∩ (A ∩ B) := ⟨hxA.2, hxA.1, hxB.1⟩
    rw [hemp] at this
    exact this
  have hAB_cov : U \ L0 = A0 ∪ B0 := by
    ext x
    simp only [Set.mem_union, Set.mem_inter_iff, A0, B0]
    constructor
    · intro hx
      rcases hcov hx with hxA | hxB
      · exact Or.inl ⟨hxA, hx⟩
      · exact Or.inr ⟨hxB, hx⟩
    · rintro (⟨_, hx⟩ | ⟨_, hx⟩) <;> exact hx
  -- For each t ∈ [0, 1), pick δ(t) > 0 with δ(t) < 1 - t and open square around (t, 0) in U
  have hδ_exists : ∀ t ∈ Set.Ico (0 : ℝ) 1, ∃ δ : ℝ, 0 < δ ∧ δ < 1 - t ∧
      Set.Ioo (t - δ) (t + δ) ×ˢ Set.Ioo (-δ) δ ⊆ U := by
    intro t ht
    obtain ⟨r, hr_pos, hr_ball⟩ := Metric.isOpen_iff.mp hU_open (t, 0) (hL_sub ⟨ht, rfl⟩)
    let δ := min r ((1 - t) / 2)
    have hδ_pos : 0 < δ := lt_min hr_pos (by linarith [ht.2])
    refine ⟨δ, hδ_pos, by have := min_le_right r ((1 - t) / 2); linarith [ht.2], ?_⟩
    intro q hq
    apply hr_ball
    rw [Metric.mem_ball, Prod.dist_eq, Real.dist_eq, Real.dist_eq]
    have hδ_le : δ ≤ r := min_le_left _ _
    exact max_lt (abs_sub_lt_iff.mpr ⟨by linarith [hq.1.2], by linarith [hq.1.1]⟩)
      (abs_sub_lt_iff.mpr ⟨by linarith [hq.2.2], by linarith [hq.2.1]⟩)
  -- Helper: any preconnected subset of U \ L0 lies wholly in A0 or wholly in B0
  have hconn_side : ∀ S : Set (ℝ × ℝ), IsPreconnected S → S ⊆ U \ L0 → S ⊆ A0 ∨ S ⊆ B0 := by
    intro S hSc hSsub
    by_cases hSA : (S ∩ A0).Nonempty
    · left
      intro x hx
      rcases (hAB_cov ▸ hSsub hx : x ∈ A0 ∪ B0) with hxA | hxB
      · exact hxA
      · exfalso
        obtain ⟨y, _, hyA, hyB⟩ := hSc A0 B0 hA0_open hB0_open (hAB_cov ▸ hSsub) hSA ⟨x, hx, hxB⟩
        exact Set.disjoint_left.mp hdisj hyA hyB
    · right
      intro x hx
      rcases (hAB_cov ▸ hSsub hx : x ∈ A0 ∪ B0) with hxA | hxB
      · exact False.elim (hSA ⟨x, hx, hxA⟩)
      · exact hxB
  -- Choose δ for each t ∈ [0, 1)
  classical
  let δ : ℝ → ℝ := fun t => if ht : t ∈ Set.Ico (0 : ℝ) 1 then (hδ_exists t ht).choose else 1
  have hδ_pos : ∀ t ∈ Set.Ico (0 : ℝ) 1, 0 < δ t := fun t ht => by
    simp only [δ, dif_pos ht]; exact (hδ_exists t ht).choose_spec.1
  have hδ_lt : ∀ t ∈ Set.Ico (0 : ℝ) 1, δ t < 1 - t := fun t ht => by
    simp only [δ, dif_pos ht]; exact (hδ_exists t ht).choose_spec.2.1
  have hδ_sq : ∀ t ∈ Set.Ico (0 : ℝ) 1,
      Set.Ioo (t - δ t) (t + δ t) ×ˢ Set.Ioo (-δ t) (δ t) ⊆ U := fun t ht => by
    simp only [δ, dif_pos ht]; exact (hδ_exists t ht).choose_spec.2.2
  let Qp : ℝ → Set (ℝ × ℝ) := fun t => Set.Ioo (t - δ t) (t + δ t) ×ˢ Set.Ioo 0 (δ t)
  let Qm : ℝ → Set (ℝ × ℝ) := fun t => Set.Ioo (t - δ t) (t + δ t) ×ˢ Set.Ioo (-δ t) 0
  let QL0 : Set (ℝ × ℝ) := Set.Ioo (-δ 0) 0 ×ˢ Set.Ioo (-δ 0) (δ 0)
  have hQp_sub : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ U \ L0 := by
    intro t ht q hq
    refine ⟨hδ_sq t ht ⟨hq.1, by linarith [hδ_pos t ht, hq.2.1], hq.2.2⟩, ?_⟩
    intro hqL
    have : q.2 = 0 := hqL.2
    linarith [hq.2.1]
  have hQm_sub : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qm t ⊆ U \ L0 := by
    intro t ht q hq
    refine ⟨hδ_sq t ht ⟨hq.1, hq.2.1, by linarith [hδ_pos t ht, hq.2.2]⟩, ?_⟩
    intro hqL
    have : q.2 = 0 := hqL.2
    linarith [hq.2.2]
  have h0_mem : (0 : ℝ) ∈ Set.Ico (0 : ℝ) 1 := ⟨le_rfl, zero_lt_one⟩
  have hQL0_sub : QL0 ⊆ U \ L0 := by
    intro q hq
    refine ⟨hδ_sq 0 h0_mem ⟨⟨by linarith [hq.1.1], by linarith [hδ_pos 0 h0_mem, hq.1.2]⟩, hq.2⟩, ?_⟩
    intro hqL
    linarith [hq.1.2, hqL.1.1]
  -- At t = 0, Qp 0 ∪ QL0 ∪ Qm 0 is connected, so all three lie in A0 or all three in B0
  have h0_conn : IsPreconnected ((Qp 0 ∪ QL0) ∪ Qm 0) := by
    have hd0 := hδ_pos 0 h0_mem
    have h1 : IsPreconnected (Qp 0 ∪ QL0) :=
      (isPreconnected_openRect _ _ _ _).union' ⟨(-δ 0 / 2, δ 0 / 2),
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
        ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩⟩
        (isPreconnected_openRect _ _ _ _)
    exact h1.union' ⟨(-δ 0 / 2, -δ 0 / 2),
      Or.inr ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩,
      ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩⟩
      (isPreconnected_openRect _ _ _ _)
  have h0_sub : ((Qp 0 ∪ QL0) ∪ Qm 0) ⊆ U \ L0 :=
    Set.union_subset (Set.union_subset (hQp_sub 0 h0_mem) hQL0_sub) (hQm_sub 0 h0_mem)
  -- Helper: if Qp 0 ⊆ C and Qm 0 ⊆ C and QL0 ⊆ C (for C = A0 or B0), get contradiction!
  have hcontra_of_side : ∀ (C D : Set (ℝ × ℝ)), IsOpen C → IsOpen D →
      Disjoint C D → U \ L0 = C ∪ D → D.Nonempty →
      Qp 0 ⊆ C → Qm 0 ⊆ C → QL0 ⊆ C → False := by
    intro C D hCo hDo hCD hUCD hDne hQp0 hQm0 hQL0
    -- Show Qp t ⊆ C for all t ∈ [0, 1)
    have hall_p : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ C := by
      let S1 := {t : ℝ | ∃ ht : t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ C}
      let S2 := {t : ℝ | ∃ ht : t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ D}
      have hopen_nbhd : ∀ (S : Set (ℝ × ℝ)), (∀ t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ S ∨ Qp t ⊆ D) →
          IsOpen (⋃ t ∈ {t ∈ Set.Ico (0 : ℝ) 1 | Qp t ⊆ C}, Set.Ioo (t - δ t) (t + δ t)) :=
        fun _ _ => isOpen_biUnion fun _ _ => isOpen_Ioo
      let O1 : Set ℝ := ⋃ t ∈ {t ∈ Set.Ico (0 : ℝ) 1 | Qp t ⊆ C}, Set.Ioo (t - δ t) (t + δ t)
      let O2 : Set ℝ := ⋃ t ∈ {t ∈ Set.Ico (0 : ℝ) 1 | Qp t ⊆ D}, Set.Ioo (t - δ t) (t + δ t)
      have hO1_open : IsOpen O1 := isOpen_biUnion fun _ _ => isOpen_Ioo
      have hO2_open : IsOpen O2 := isOpen_biUnion fun _ _ => isOpen_Ioo
      have hQp_side : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qp t ⊆ C ∨ Qp t ⊆ D := by
        intro t ht
        have hsub : Qp t ⊆ C ∪ D := hUCD ▸ hQp_sub t ht
        by_cases hC : (Qp t ∩ C).Nonempty
        · left
          intro x hx
          rcases hsub hx with hxC | hxD
          · exact hxC
          · exfalso
            obtain ⟨y, _, hyC, hyD⟩ := (isPreconnected_openRect _ _ _ _) C D hCo hDo hsub hC ⟨x, hx, hxD⟩
            exact Set.disjoint_left.mp hCD hyC hyD
        · right
          intro x hx
          rcases hsub hx with hxC | hxD
          · exact False.elim (hC ⟨x, hx, hxC⟩)
          · exact hxD
      have hIco_cov : Set.Ico (0 : ℝ) 1 ⊆ O1 ∪ O2 := by
        intro t ht
        have hdt := hδ_pos t ht
        rcases hQp_side t ht with hC | hD
        · exact Or.inl (Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hC⟩, by linarith, by linarith⟩)
        · exact Or.inr (Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hD⟩, by linarith, by linarith⟩)
      have hO12_disj : Set.Ico (0 : ℝ) 1 ∩ (O1 ∩ O2) = ∅ := by
        apply Set.eq_empty_of_forall_notMem
        intro s ⟨hs, hs1, hs2⟩
        obtain ⟨t1, ⟨ht1, hC1⟩, hs_t1⟩ := Set.mem_iUnion₂.mp hs1
        obtain ⟨t2, ⟨ht2, hD2⟩, hs_t2⟩ := Set.mem_iUnion₂.mp hs2
        let y := min (δ t1) (δ t2) / 2
        have hmin_pos : 0 < min (δ t1) (δ t2) := lt_min (hδ_pos t1 ht1) (hδ_pos t2 ht2)
        have hy_pos : 0 < y := by dsimp only [y]; linarith
        have h1 : (s, y) ∈ Qp t1 := ⟨hs_t1, hy_pos, by have := min_le_left (δ t1) (δ t2); dsimp only [y]; linarith⟩
        have h2 : (s, y) ∈ Qp t2 := ⟨hs_t2, hy_pos, by have := min_le_right (δ t1) (δ t2); dsimp only [y]; linarith⟩
        exact Set.disjoint_left.mp hCD (hC1 h1) (hD2 h2)
      intro t ht
      rcases hQp_side t ht with hC | hD
      · exact hC
      · exfalso
        have h1 : (Set.Ico (0 : ℝ) 1 ∩ O1).Nonempty :=
          ⟨0, h0_mem, Set.mem_iUnion₂.mpr ⟨0, ⟨h0_mem, hQp0⟩,
            by linarith [hδ_pos 0 h0_mem], by linarith [hδ_pos 0 h0_mem]⟩⟩
        have h2 : (Set.Ico (0 : ℝ) 1 ∩ O2).Nonempty :=
          ⟨t, ht, Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hD⟩,
            by linarith [hδ_pos t ht], by linarith [hδ_pos t ht]⟩⟩
        obtain ⟨s, hs⟩ := isPreconnected_Ico O1 O2 hO1_open hO2_open hIco_cov h1 h2
        rw [hO12_disj] at hs
        exact hs
    -- Show Qm t ⊆ C for all t ∈ [0, 1)
    have hall_m : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qm t ⊆ C := by
      let O1 : Set ℝ := ⋃ t ∈ {t ∈ Set.Ico (0 : ℝ) 1 | Qm t ⊆ C}, Set.Ioo (t - δ t) (t + δ t)
      let O2 : Set ℝ := ⋃ t ∈ {t ∈ Set.Ico (0 : ℝ) 1 | Qm t ⊆ D}, Set.Ioo (t - δ t) (t + δ t)
      have hO1_open : IsOpen O1 := isOpen_biUnion fun _ _ => isOpen_Ioo
      have hO2_open : IsOpen O2 := isOpen_biUnion fun _ _ => isOpen_Ioo
      have hQm_side : ∀ t ∈ Set.Ico (0 : ℝ) 1, Qm t ⊆ C ∨ Qm t ⊆ D := by
        intro t ht
        have hsub : Qm t ⊆ C ∪ D := hUCD ▸ hQm_sub t ht
        by_cases hC : (Qm t ∩ C).Nonempty
        · left
          intro x hx
          rcases hsub hx with hxC | hxD
          · exact hxC
          · exfalso
            obtain ⟨y, _, hyC, hyD⟩ := (isPreconnected_openRect _ _ _ _) C D hCo hDo hsub hC ⟨x, hx, hxD⟩
            exact Set.disjoint_left.mp hCD hyC hyD
        · right
          intro x hx
          rcases hsub hx with hxC | hxD
          · exact False.elim (hC ⟨x, hx, hxC⟩)
          · exact hxD
      have hIco_cov : Set.Ico (0 : ℝ) 1 ⊆ O1 ∪ O2 := by
        intro t ht
        have hdt := hδ_pos t ht
        rcases hQm_side t ht with hC | hD
        · exact Or.inl (Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hC⟩, by linarith, by linarith⟩)
        · exact Or.inr (Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hD⟩, by linarith, by linarith⟩)
      have hO12_disj : Set.Ico (0 : ℝ) 1 ∩ (O1 ∩ O2) = ∅ := by
        apply Set.eq_empty_of_forall_notMem
        intro s ⟨hs, hs1, hs2⟩
        obtain ⟨t1, ⟨ht1, hC1⟩, hs_t1⟩ := Set.mem_iUnion₂.mp hs1
        obtain ⟨t2, ⟨ht2, hD2⟩, hs_t2⟩ := Set.mem_iUnion₂.mp hs2
        let y := -(min (δ t1) (δ t2) / 2)
        have hmin_pos : 0 < min (δ t1) (δ t2) := lt_min (hδ_pos t1 ht1) (hδ_pos t2 ht2)
        have hy_neg : y < 0 := by dsimp only [y]; linarith
        have h1 : (s, y) ∈ Qm t1 := ⟨hs_t1, by have := min_le_left (δ t1) (δ t2); dsimp only [y]; linarith, hy_neg⟩
        have h2 : (s, y) ∈ Qm t2 := ⟨hs_t2, by have := min_le_right (δ t1) (δ t2); dsimp only [y]; linarith, hy_neg⟩
        exact Set.disjoint_left.mp hCD (hC1 h1) (hD2 h2)
      intro t ht
      rcases hQm_side t ht with hC | hD
      · exact hC
      · exfalso
        have h1 : (Set.Ico (0 : ℝ) 1 ∩ O1).Nonempty :=
          ⟨0, h0_mem, Set.mem_iUnion₂.mpr ⟨0, ⟨h0_mem, hQm0⟩,
            by linarith [hδ_pos 0 h0_mem], by linarith [hδ_pos 0 h0_mem]⟩⟩
        have h2 : (Set.Ico (0 : ℝ) 1 ∩ O2).Nonempty :=
          ⟨t, ht, Set.mem_iUnion₂.mpr ⟨t, ⟨ht, hD⟩,
            by linarith [hδ_pos t ht], by linarith [hδ_pos t ht]⟩⟩
        obtain ⟨s, hs⟩ := isPreconnected_Ico O1 O2 hO1_open hO2_open hIco_cov h1 h2
        rw [hO12_disj] at hs
        exact hs
    -- Now C ∪ L0 is open!
    have hCL0_open : IsOpen (C ∪ L0) := by
      rw [isOpen_iff_forall_mem_open]
      intro z hz
      rcases hz with hzC | hzL
      · exact ⟨C, Set.subset_union_left, hCo, hzC⟩
      · obtain ⟨ht, hy0⟩ := hzL
        have hdt := hδ_pos z.1 ht
        have hdt1 := hδ_lt z.1 ht
        by_cases ht0 : z.1 = 0
        · refine ⟨Set.Ioo (-δ 0) (δ 0) ×ˢ Set.Ioo (-δ 0) (δ 0), ?_, isOpen_Ioo.prod isOpen_Ioo, ?_⟩
          · intro q hq
            rcases lt_trichotomy q.2 0 with hy_lt | hy_eq | hy_gt
            · exact Or.inl (hall_m 0 h0_mem ⟨by simpa using hq.1, hq.2.1, hy_lt⟩)
            · by_cases hqx : q.1 < 0
              · exact Or.inl (hQL0 ⟨⟨hq.1.1, hqx⟩, hq.2⟩)
              · push_neg at hqx
                exact Or.inr ⟨⟨hqx, by linarith [hq.1.2, hδ_lt 0 h0_mem]⟩, hy_eq⟩
            · exact Or.inl (hall_p 0 h0_mem ⟨by simpa using hq.1, hy_gt, hq.2.2⟩)
          · have hz_eq : z = (0, 0) := Prod.ext ht0 hy0
            rw [hz_eq]
            have := hδ_pos 0 h0_mem
            exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
        · have ht_pos : 0 < z.1 := lt_of_le_of_ne ht.1 (Ne.symm ht0)
          let d' := min (δ z.1) z.1
          have hd'_pos : 0 < d' := lt_min hdt ht_pos
          refine ⟨Set.Ioo (z.1 - d') (z.1 + d') ×ˢ Set.Ioo (-d') d', ?_,
            isOpen_Ioo.prod isOpen_Ioo, ?_⟩
          · intro q hq
            have hd'_le1 : d' ≤ δ z.1 := min_le_left _ _
            have hd'_le2 : d' ≤ z.1 := min_le_right _ _
            rcases lt_trichotomy q.2 0 with hy_lt | hy_eq | hy_gt
            · exact Or.inl (hall_m z.1 ht ⟨⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩,
                by linarith [hq.2.1], hy_lt⟩)
            · exact Or.inr ⟨⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩, hy_eq⟩
            · exact Or.inl (hall_p z.1 ht ⟨⟨by linarith [hq.1.1], by linarith [hq.1.2]⟩,
                hy_gt, by linarith [hq.2.2]⟩)
          · have hz_eq : z = (z.1, 0) := Prod.ext rfl hy0
            rw [hz_eq]
            exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    -- Separate U into (C ∪ L0) and D!
    have hU_cov : U ⊆ (C ∪ L0) ∪ D := by
      intro x hx
      by_cases hxL : x ∈ L0
      · exact Or.inl (Or.inr hxL)
      · rcases (hUCD ▸ (⟨hx, hxL⟩ : x ∈ U \ L0) : x ∈ C ∪ D) with hxC | hxD
        · exact Or.inl (Or.inl hxC)
        · exact Or.inr hxD
    have hD_sub : D ⊆ U \ L0 := fun x hx => hUCD.symm ▸ Or.inr hx
    obtain ⟨d0, hd0⟩ := hDne
    obtain ⟨x, _, hxCL, hxD⟩ := hU_conn (C ∪ L0) D hCL0_open hDo hU_cov
      ⟨(0, 0), hL_sub ⟨h0_mem, rfl⟩, Or.inr ⟨h0_mem, rfl⟩⟩ ⟨d0, (hD_sub hd0).1, hd0⟩
    rcases hxCL with hxC | hxL
    · exact Set.disjoint_left.mp hCD hxC hxD
    · exact (hD_sub hxD).2 hxL

  rcases hconn_side _ h0_conn h0_sub with h0A | h0B
  · exact hcontra_of_side A0 B0 hA0_open hB0_open hdisj hAB_cov
      (by obtain ⟨b, hb⟩ := hneB; exact ⟨b, hb.2, hb.1⟩)
      (fun x hx => h0A (Or.inl (Or.inl hx)))
      (fun x hx => h0A (Or.inr hx))
      (fun x hx => h0A (Or.inl (Or.inr hx)))
  · exact hcontra_of_side B0 A0 hB0_open hA0_open hdisj.symm (by rw [hAB_cov, Set.union_comm])
      (by obtain ⟨a, ha⟩ := hneA; exact ⟨a, ha.2, ha.1⟩)
      (fun x hx => h0B (Or.inl (Or.inl hx)))
      (fun x hx => h0B (Or.inr hx))
      (fun x hx => h0B (Or.inl (Or.inr hx)))

def halfOpenSeg (u v : ℝ × ℝ) : Set (ℝ × ℝ) :=
  AffineMap.lineMap u v '' Set.Ico (0 : ℝ) 1

private lemma isPreconnected_diff_halfOpenSegment {U : Set (ℝ × ℝ)} (hU_open : IsOpen U)
    (hU_conn : IsPreconnected U) {u v : ℝ × ℝ} (huv : u ≠ v)
    (hL_sub : halfOpenSeg u v ⊆ U) (hv_not : v ∉ U) :
    IsPreconnected (U \ halfOpenSeg u v) := by
  let dx := v.1 - u.1
  let dy := v.2 - u.2
  have hdet : 0 < dx ^ 2 + dy ^ 2 := by
    by_contra hle
    push Not at hle
    have hx : dx = 0 := by nlinarith
    have hy : dy = 0 := by nlinarith
    exact huv (Prod.ext (by linarith) (by linarith))
  -- Homeomorphism Φ(t, h) = (u.1 + t*dx - h*dy, u.2 + t*dy + h*dx)
  let Φ : (ℝ × ℝ) ≃ₜ (ℝ × ℝ) := {
    toFun := fun p => (u.1 + p.1 * dx - p.2 * dy, u.2 + p.1 * dy + p.2 * dx)
    invFun := fun q =>
      (((q.1 - u.1) * dx + (q.2 - u.2) * dy) / (dx ^ 2 + dy ^ 2),
       (-(q.1 - u.1) * dy + (q.2 - u.2) * dx) / (dx ^ 2 + dy ^ 2))
    left_inv := fun ⟨t, h⟩ => by
      have hd : dx ^ 2 + dy ^ 2 ≠ 0 := hdet.ne'
      apply Prod.ext <;> dsimp only <;> field_simp [hd] <;> ring
    right_inv := fun ⟨x, y⟩ => by
      have hd : dx ^ 2 + dy ^ 2 ≠ 0 := hdet.ne'
      apply Prod.ext <;> dsimp only <;> field_simp [hd] <;> ring
    continuous_toFun := by fun_prop
    continuous_invFun := by fun_prop
  }
  have hΦ_line : ∀ t : ℝ, Φ (t, 0) = AffineMap.lineMap u v t := by
    intro t
    ext <;> simp [Φ, dx, dy, AffineMap.lineMap_apply] <;> ring
  have hΦ_L : Φ '' (Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)}) = halfOpenSeg u v := by
    ext q
    simp only [Set.mem_image, Set.mem_prod, Set.mem_Ico, Set.mem_singleton_iff, halfOpenSeg]
    constructor
    · rintro ⟨⟨t, h⟩, ⟨ht, rfl⟩, rfl⟩
      exact ⟨t, ht, (hΦ_line t).symm⟩
    · rintro ⟨t, ht, rfl⟩
      exact ⟨(t, 0), ⟨ht, rfl⟩, hΦ_line t⟩
  have hΦ_1 : Φ (1, 0) = v := by
    rw [hΦ_line 1]; simp
  let U' := Φ ⁻¹' U
  have hU'_open : IsOpen U' := hU_open.preimage Φ.continuous
  have hU'_conn : IsPreconnected U' := by
    have : U' = Φ.symm '' U := by
      ext x
      simp only [U', Set.mem_preimage, Set.mem_image]
      exact ⟨fun hx => ⟨Φ x, hx, Φ.symm_apply_apply x⟩, fun ⟨y, hy, hxy⟩ => hxy ▸ by simpa using hy⟩
    rw [this]
    exact hU_conn.image Φ.symm Φ.symm.continuous.continuousOn
  have hL'_sub : Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)} ⊆ U' := by
    intro p hp
    exact hL_sub (hΦ_L ▸ ⟨p, hp, rfl⟩)
  have h1'_not : ((1 : ℝ), (0 : ℝ)) ∉ U' := by
    intro hmem
    exact hv_not (hΦ_1 ▸ hmem)
  have hconn' := isPreconnected_diff_unitHalfOpen hU'_open hU'_conn hL'_sub h1'_not
  have himg : Φ '' (U' \ (Set.Ico (0 : ℝ) 1 ×ˢ {(0 : ℝ)})) = U \ halfOpenSeg u v := by
    rw [Set.image_diff Φ.injective, hΦ_L, Set.image_preimage_eq U Φ.surjective]
  rw [← himg]
  exact hconn'.image Φ Φ.continuous.continuousOn

private lemma halfOpenSeg_eq_diff_right (u v : ℝ × ℝ) (huv : u ≠ v) :
    halfOpenSeg u v = segment ℝ u v \ {v} := by
  ext x
  simp only [halfOpenSeg, segment_eq_image_lineMap, Set.mem_diff, Set.mem_image,
    Set.mem_Ico, Set.mem_Icc, Set.mem_singleton_iff]
  constructor
  · rintro ⟨t, ⟨ht0, ht1⟩, rfl⟩
    refine ⟨⟨t, ⟨ht0, ht1.le⟩, rfl⟩, ?_⟩
    intro heq
    have hdiff : (1 - t) • (u - v) = 0 := by
      have : AffineMap.lineMap u v t - v = (1 - t) • (u - v) := by
        ext <;> simp [AffineMap.lineMap_apply] <;> ring
      rw [← this, heq, sub_self]
    rcases smul_eq_zero.mp hdiff with h1 | h2
    · linarith
    · exact huv (sub_eq_zero.mp h2)
  · rintro ⟨⟨t, ⟨ht0, ht1⟩, rfl⟩, hne⟩
    refine ⟨t, ⟨ht0, lt_of_le_of_ne ht1 fun ht_eq => hne (by simp [ht_eq])⟩, rfl⟩

/-- Removing a simple polygonal path strictly inside an open connected set leaves it open and connected! -/
lemma isPreconnected_diff_simplePath {U : Set (ℝ × ℝ)} (hU_open : IsOpen U)
    (hU_conn : IsPreconnected U) (pts : List (ℝ × ℝ))
    (hlen : 2 ≤ pts.length) (hnodup : pts.Nodup)
    (hsimple : ∀ (i j : ℕ) (hi : i + 1 < pts.length) (hj : j + 1 < pts.length),
      i < j → segment ℝ pts[i] pts[i + 1] ∩ segment ℝ pts[j] pts[j + 1] =
        if j = i + 1 then {pts[j]} else ∅)
    (hsub : ∀ (i : ℕ) (hi : i + 1 < pts.length),
      segment ℝ pts[i] pts[i + 1] \ {pts[pts.length - 1]'(by omega)} ⊆ U) :
    IsOpen (U \ ⋃ (i : ℕ) (hi : i + 1 < pts.length), segment ℝ pts[i] pts[i + 1]) ∧
    IsPreconnected (U \ ⋃ (i : ℕ) (hi : i + 1 < pts.length), segment ℝ pts[i] pts[i + 1]) := by
  -- Prove by peeling from the right: for each k ≤ pts.length - 1, let
  -- tail(k) = {pts[pts.length - 1]} ∪ ⋃_{j ≥ k, j+1 < len} segment ℝ pts[j] pts[j + 1]
  have hseg_closed : ∀ a b : ℝ × ℝ, IsClosed (segment ℝ a b) := fun a b => by
    rw [segment_eq_image_lineMap]
    exact (isCompact_Icc.image AffineMap.lineMap_continuous).isClosed
  let tail : ℕ → Set (ℝ × ℝ) := fun k =>
    {pts[pts.length - 1]'(by omega)} ∪
      ⋃ (j : ℕ) (_ : k ≤ j) (hj : j + 1 < pts.length), segment ℝ pts[j] pts[j + 1]
  have htail_closed : ∀ k, IsClosed (tail k) := by
    intro k
    apply isClosed_singleton.union
    have hfin : (⋃ (j : ℕ) (_ : k ≤ j) (hj : j + 1 < pts.length), segment ℝ pts[j] pts[j + 1]) =
        ⋃ j : Fin (pts.length - 1), if k ≤ j.1 then segment ℝ (pts[j.1]'(by omega))
          (pts[j.1 + 1]'(by omega)) else ∅ := by
      ext x
      simp only [Set.mem_iUnion]
      constructor
      · rintro ⟨j, hkj, hj, hxj⟩
        exact ⟨⟨j, by omega⟩, by simp [hkj, hxj]⟩
      · rintro ⟨⟨j, hj⟩, hxj⟩
        by_cases hkj : k ≤ j
        · simp only [hkj, ite_true] at hxj
          exact ⟨j, hkj, by omega, hxj⟩
        · simp only [hkj, ite_false] at hxj
          exact hxj.elim
    rw [hfin]
    exact isClosed_iUnion_of_finite fun j => by split_ifs; exact hseg_closed _ _; exact isClosed_empty
  have hstep : ∀ m : ℕ, m ≤ pts.length - 1 →
      IsOpen (U \ tail (pts.length - 1 - m)) ∧ IsPreconnected (U \ tail (pts.length - 1 - m)) := by
    intro m
    induction m with
    | zero =>
      intro _
      have hteq : tail (pts.length - 1 - 0) = {pts[pts.length - 1]'(by omega)} := by
        ext x
        simp only [Nat.sub_zero, tail, Set.mem_union, Set.mem_iUnion, or_iff_left_iff_imp]
        rintro ⟨j, hj1, hj2, _⟩; omega
      rw [hteq]
      exact ⟨hU_open.sdiff isClosed_singleton, isPreconnected_diff_singleton hU_open hU_conn _⟩
    | succ m ih =>
      intro hm
      obtain ⟨hUo, hUc⟩ := ih (by omega)
      let k := pts.length - 1 - (m + 1)
      have hk1 : k + 1 = pts.length - 1 - m := by omega
      have hk_lt : k + 1 < pts.length := by omega
      have hne_uv : pts[k]'(by omega) ≠ pts[k + 1]'hk_lt := by
        intro heq
        have hfin := (List.nodup_iff_injective_getElem.mp hnodup)
          (a₁ := ⟨k, by omega⟩) (a₂ := ⟨k + 1, hk_lt⟩) heq
        have : k = k + 1 := congrArg Fin.val hfin
        omega
      have hv_in_tail : pts[k + 1]'hk_lt ∈ tail (k + 1) := by
        by_cases hlast : k + 1 = pts.length - 1
        · left; congr 1
        · right
          exact Set.mem_iUnion.mpr ⟨k + 1, Set.mem_iUnion.mpr ⟨le_rfl,
            Set.mem_iUnion.mpr ⟨by omega, left_mem_segment ℝ _ _⟩⟩⟩
      have hv_not : pts[k + 1]'hk_lt ∉ U \ tail (k + 1) := fun h => h.2 hv_in_tail
      have hL_sub : halfOpenSeg (pts[k]'(by omega)) (pts[k + 1]'hk_lt) ⊆ U \ tail (k + 1) := by
        intro x hx
        rw [halfOpenSeg_eq_diff_right _ _ hne_uv] at hx
        have hx_not_tail : x ∉ tail (k + 1) := by
          intro hxT
          rcases hxT with hxLast | hxU_j
          · rw [Set.mem_singleton_iff] at hxLast
            by_cases hlast : k + 1 = pts.length - 1
            · exact hx.2 (hxLast.trans (by congr 1; exact hlast.symm))
            · have hlast_lt : (pts.length - 2) + 1 < pts.length := by omega
              have hsimp := hsimple k (pts.length - 2) hk_lt hlast_lt (by omega)
              have hmem : x ∈ segment ℝ (pts[k]'(by omega)) (pts[k + 1]'hk_lt) ∩
                  segment ℝ (pts[pts.length - 2]'(by omega)) (pts[(pts.length - 2) + 1]'hlast_lt) := by
                refine ⟨hx.1, ?_⟩
                rw [hxLast]
                have : pts[pts.length - 1]'(by omega) = pts[(pts.length - 2) + 1]'hlast_lt := by
                  congr 1; omega
                rw [this]
                exact right_mem_segment ℝ _ _
              rw [hsimp] at hmem
              split_ifs at hmem with heq
              · have : x = pts[k + 1]'hk_lt := by
                  rw [Set.mem_singleton_iff.mp hmem]; congr 1
                exact hx.2 this
              · exact hmem
          · obtain ⟨j, hj⟩ := Set.mem_iUnion.mp hxU_j
            obtain ⟨hkj, hj'⟩ := Set.mem_iUnion.mp hj
            obtain ⟨hj2, hxj⟩ := Set.mem_iUnion.mp hj'
            have hsimp := hsimple k j hk_lt hj2 (by omega)
            have hmem : x ∈ segment ℝ (pts[k]'(by omega)) (pts[k + 1]'hk_lt) ∩
                segment ℝ (pts[j]'(by omega)) (pts[j + 1]'hj2) := ⟨hx.1, hxj⟩
            rw [hsimp] at hmem
            split_ifs at hmem with heq
            · have : x = pts[k + 1]'hk_lt := by
                rw [Set.mem_singleton_iff.mp hmem]; congr 1
              exact hx.2 this
            · exact hmem
        have hx_ne_last : x ≠ pts[pts.length - 1]'(by omega) := fun heq =>
          hx_not_tail (Or.inl (Set.mem_singleton_iff.mpr heq))
        exact ⟨hsub k hk_lt ⟨hx.1, hx_ne_last⟩, hx_not_tail⟩
      have hdiff_eq : U \ tail k = (U \ tail (k + 1)) \ halfOpenSeg (pts[k]'(by omega)) (pts[k + 1]'hk_lt) := by
        rw [halfOpenSeg_eq_diff_right _ _ hne_uv]
        ext x
        simp only [Set.mem_diff, Set.mem_singleton_iff]
        constructor
        · rintro ⟨hxU, hxTk⟩
          have hxTk1 : x ∉ tail (k + 1) := by
            intro h
            apply hxTk
            rcases h with h | h
            · exact Or.inl h
            · obtain ⟨j, hj⟩ := Set.mem_iUnion.mp h
              obtain ⟨hkj, hj'⟩ := Set.mem_iUnion.mp hj
              obtain ⟨hj2, hxj⟩ := Set.mem_iUnion.mp hj'
              exact Or.inr (Set.mem_iUnion.mpr ⟨j, Set.mem_iUnion.mpr ⟨by omega,
                Set.mem_iUnion.mpr ⟨hj2, hxj⟩⟩⟩)
          refine ⟨⟨hxU, hxTk1⟩, fun ⟨hxseg, _⟩ => hxTk ?_⟩
          exact Or.inr (Set.mem_iUnion.mpr ⟨k, Set.mem_iUnion.mpr ⟨le_rfl,
            Set.mem_iUnion.mpr ⟨hk_lt, hxseg⟩⟩⟩)
        · rintro ⟨⟨hxU, hxTk1⟩, hnotseg⟩
          refine ⟨hxU, fun hxTk => ?_⟩
          rcases hxTk with h | h
          · exact hxTk1 (Or.inl h)
          · obtain ⟨j, hj⟩ := Set.mem_iUnion.mp h
            obtain ⟨hkj, hj'⟩ := Set.mem_iUnion.mp hj
            obtain ⟨hj2, hxj⟩ := Set.mem_iUnion.mp hj'
            by_cases hjk : j = k
            · subst hjk
              have hne : x ≠ pts[k + 1]'hk_lt := fun heq => hxTk1 (heq ▸ hv_in_tail)
              exact hnotseg ⟨hxj, hne⟩
            · exact hxTk1 (Or.inr (Set.mem_iUnion.mpr ⟨j, Set.mem_iUnion.mpr ⟨by omega,
                Set.mem_iUnion.mpr ⟨hj2, hxj⟩⟩⟩))
      change IsOpen (U \ tail k) ∧ IsPreconnected (U \ tail k)
      rw [hdiff_eq]
      exact ⟨hdiff_eq ▸ hU_open.sdiff (htail_closed k),
        isPreconnected_diff_halfOpenSegment (hk1 ▸ hUo) (hk1 ▸ hUc) hne_uv hL_sub hv_not⟩
  have hfinal := hstep (pts.length - 1) le_rfl
  have hsub0 : pts.length - 1 - (pts.length - 1) = 0 := Nat.sub_self _
  rw [hsub0] at hfinal
  have htail0 : tail 0 = ⋃ (i : ℕ) (hi : i + 1 < pts.length), segment ℝ pts[i] pts[i + 1] := by
    ext x
    simp only [tail, Set.mem_union, Set.mem_singleton_iff, Set.mem_iUnion]
    constructor
    · rintro (rfl | ⟨j, _, hj, hxj⟩)
      · refine ⟨pts.length - 2, by omega, ?_⟩
        have : pts[pts.length - 1]'(by omega) = pts[(pts.length - 2) + 1]'(by omega) := by
          congr 1; omega
        rw [this]
        exact right_mem_segment ℝ _ _
      · exact ⟨j, hj, hxj⟩
    · rintro ⟨j, hj, hxj⟩
      exact Or.inr ⟨j, Nat.zero_le j, hj, hxj⟩
  rwa [htail0] at hfinal

end PC004484Sweep


/-! ### Section 2: Horizontal shear to distinct x-coordinates & Multigraph Euler inequality -/

namespace PC004484Sweep

open PC004484Poly
open scoped Sym2 Classical

noncomputable def allPts {W : Type*} [Fintype W] (H : SimpleGraph W) (d : PolyDrawing H) :
    Finset (ℝ × ℝ) :=
  (Finset.univ.image d.vertex) ∪
    (Finset.univ : Finset H.edgeSet).biUnion fun e => (d.edgePath e).toFinset

noncomputable def shearEquiv (c : ℝ) : (ℝ × ℝ) ≃ₗ[ℝ] (ℝ × ℝ) where
  toFun p := (p.1 + c * p.2, p.2)
  invFun p := (p.1 - c * p.2, p.2)
  map_add' p q := by apply Prod.ext <;> simp <;> ring
  map_smul' r p := by apply Prod.ext <;> dsimp only [Prod.smul_fst, Prod.smul_snd, smul_eq_mul, RingHom.id_apply] <;> ring
  left_inv p := by apply Prod.ext <;> dsimp only <;> ring
  right_inv p := by apply Prod.ext <;> dsimp only <;> ring

lemma shearEquiv_image_segment (c : ℝ) (a b : ℝ × ℝ) :
    shearEquiv c '' segment ℝ a b = segment ℝ (shearEquiv c a) (shearEquiv c b) := by
  ext y
  simp only [Set.mem_image, segment_eq_image_lineMap]
  constructor
  · rintro ⟨_, ⟨t, ht, rfl⟩, rfl⟩
    refine ⟨t, ht, ?_⟩
    apply Prod.ext <;> simp [shearEquiv, AffineMap.lineMap_apply_module] <;> ring
  · rintro ⟨t, ht, rfl⟩
    refine ⟨AffineMap.lineMap a b t, ⟨t, ht, rfl⟩, ?_⟩
    apply Prod.ext <;> simp [shearEquiv, AffineMap.lineMap_apply_module] <;> ring

lemma exists_good_shear (P : Finset (ℝ × ℝ)) :
    ∃ c : ℝ, ∀ p ∈ P, ∀ q ∈ P, (shearEquiv c p).1 = (shearEquiv c q).1 → p = q := by
  let bad : Finset ℝ := (P ×ˢ P).image fun pq => (pq.2.1 - pq.1.1) / (pq.1.2 - pq.2.2)
  obtain ⟨c, hc⟩ := Infinite.exists_notMem_finset bad
  refine ⟨c, fun p hp q hq heq => ?_⟩
  change p.1 + c * p.2 = q.1 + c * q.2 at heq
  by_cases hy : p.2 = q.2
  · exact Prod.ext (by rw [hy] at heq; linarith) hy
  · exfalso
    have hsub : p.2 - q.2 ≠ 0 := sub_ne_zero.mpr hy
    have hc_eq : c = (q.1 - p.1) / (p.2 - q.2) := by
      rw [eq_div_iff hsub]
      linarith
    apply hc
    rw [hc_eq]
    exact Finset.mem_image.mpr ⟨(p, q), Finset.mem_product.mpr ⟨hp, hq⟩, rfl⟩

lemma polyDrawing_exists_distinctX {W : Type*} [Fintype W] [DecidableEq W]
    (H : SimpleGraph W) (d : PolyDrawing H) :
    ∃ d' : PolyDrawing H, ∀ p ∈ allPts H d', ∀ q ∈ allPts H d', p.1 = q.1 → p = q := by
  obtain ⟨c, hc⟩ := exists_good_shear (allPts H d)
  let φ := shearEquiv c
  have hφ_seg : ∀ a b : ℝ × ℝ, φ '' segment ℝ a b = segment ℝ (φ a) (φ b) :=
    shearEquiv_image_segment c
  let d' : PolyDrawing H := {
    vertex := d.vertex.trans φ.toEquiv.toEmbedding
    edgePath := fun e => (d.edgePath e).map φ
    path_len := fun e => by simp [d.path_len e]
    path_endpoints := fun e => by
      have hlen := d.path_len e
      have h0 : ((d.edgePath e).map φ)[0]'(by simp; omega) = φ ((d.edgePath e)[0]'(by omega)) := by
        simp
      have hl : ((d.edgePath e).map φ)[((d.edgePath e).map φ).length - 1]'(by simp; omega) =
          φ ((d.edgePath e)[(d.edgePath e).length - 1]'(by omega)) := by
        simp
      rw [h0, hl]
      have hend := d.path_endpoints e
      have hmap := congrArg (Sym2.map φ) hend
      rw [Sym2.map_map] at hmap
      exact hmap
    path_nodup := fun e => (d.path_nodup e).map φ.injective
    path_simple := fun e i j hi hj hij => by
      have hi' : i + 1 < (d.edgePath e).length := by simpa using hi
      have hj' : j + 1 < (d.edgePath e).length := by simpa using hj
      have hsimp := d.path_simple e i j hi' hj' hij
      simp only [List.getElem_map]
      rw [← hφ_seg, ← hφ_seg, ← Set.image_inter φ.injective, hsimp]
      split_ifs <;> simp
    vertex_not_on_other_edge := fun e w i hi hw => by
      have hi' : i + 1 < (d.edgePath e).length := by simpa using hi
      simp only [List.getElem_map, Function.Embedding.trans_apply, Equiv.coe_toEmbedding] at hw
      rw [← hφ_seg] at hw
      obtain ⟨x, hx, hxe⟩ := hw
      have hxw : x = d.vertex w := φ.injective hxe
      exact d.vertex_not_on_other_edge e w i hi' (hxw ▸ hx)
    edges_disjoint := fun {e f} hef i j hi hj x ⟨hxe, hxf⟩ => by
      have hi' : i + 1 < (d.edgePath e).length := by simpa using hi
      have hj' : j + 1 < (d.edgePath f).length := by simpa using hj
      simp only [List.getElem_map] at hxe hxf
      rw [← hφ_seg] at hxe hxf
      obtain ⟨y, hy1, rfl⟩ := hxe
      obtain ⟨z, hz2, hzy⟩ := hxf
      have hyz : z = y := φ.injective hzy
      obtain ⟨w, hw, hwy⟩ := d.edges_disjoint hef i j hi' hj' ⟨hy1, hyz ▸ hz2⟩
      exact ⟨w, hw, by simp [hwy]⟩
  }
  refine ⟨d', fun p hp q hq heq => ?_⟩
  have hmem : ∀ z ∈ allPts H d', ∃ z0 ∈ allPts H d, φ z0 = z := by
    intro z hz
    simp only [allPts, Finset.mem_union, Finset.mem_image, Finset.mem_univ, true_and,
      Finset.mem_biUnion, List.mem_toFinset, d', List.mem_map] at hz
    rcases hz with ⟨w, rfl⟩ | ⟨e, z0, hz0, rfl⟩
    · exact ⟨d.vertex w, Finset.mem_union_left _ (Finset.mem_image.mpr ⟨w, Finset.mem_univ _, rfl⟩), rfl⟩
    · exact ⟨z0, Finset.mem_union_right _ (Finset.mem_biUnion.mpr ⟨e, Finset.mem_univ _,
        List.mem_toFinset.mpr hz0⟩), rfl⟩
  obtain ⟨p0, hp0, rfl⟩ := hmem p hp
  obtain ⟨q0, hq0, rfl⟩ := hmem q hq
  exact congrArg φ (hc p0 hp0 q0 hq0 heq)

/-! #### Multigraph component Euler inequality -/

section MultiGraph

variable {T A : Type*} [Fintype T] [Fintype A] [DecidableEq T] [DecidableEq A]

def mgStep (src dst : A → T) (S : Finset A) (u v : T) : Prop :=
  ∃ a ∈ S, (src a = u ∧ dst a = v) ∨ (src a = v ∧ dst a = u)

def mgReach (src dst : A → T) (S : Finset A) : T → T → Prop :=
  Relation.ReflTransGen (mgStep src dst S)

lemma mgStep_symm (src dst : A → T) (S : Finset A) {u v : T}
    (h : mgStep src dst S u v) : mgStep src dst S v u := by
  obtain ⟨a, ha, h1 | h2⟩ := h
  · exact ⟨a, ha, Or.inr h1⟩
  · exact ⟨a, ha, Or.inl h2⟩

lemma mgReach_symm (src dst : A → T) (S : Finset A) {u v : T}
    (h : mgReach src dst S u v) : mgReach src dst S v u := by
  induction h with
  | refl => exact Relation.ReflTransGen.refl
  | tail _ hstep ih =>
    exact Relation.ReflTransGen.head (mgStep_symm src dst S hstep) ih

lemma mgReach_equiv (src dst : A → T) (S : Finset A) : Equivalence (mgReach src dst S) :=
  ⟨fun _ => Relation.ReflTransGen.refl,
   fun h => mgReach_symm src dst S h,
   fun h1 h2 => Relation.ReflTransGen.trans h1 h2⟩

def mgSetoid (src dst : A → T) (S : Finset A) : Setoid T :=
  ⟨mgReach src dst S, mgReach_equiv src dst S⟩

abbrev mgComp (src dst : A → T) (S : Finset A) := Quotient (mgSetoid src dst S)

lemma mgReach_mono (src dst : A → T) {S1 S2 : Finset A} (hsub : S1 ⊆ S2) {u v : T}
    (h : mgReach src dst S1 u v) : mgReach src dst S2 u v := by
  induction h with
  | refl => exact Relation.ReflTransGen.refl
  | tail _ hstep ih =>
    obtain ⟨a, ha, h1⟩ := hstep
    exact Relation.ReflTransGen.tail ih ⟨a, hsub ha, h1⟩

private lemma mgReach_insert_dichotomy (src dst : A → T) (S : Finset A) (a : A) {u v : T}
    (h : mgReach src dst (insert a S) u v) :
    mgReach src dst S u v ∨
      ((mgReach src dst S u (src a) ∨ mgReach src dst S u (dst a)) ∧
       (mgReach src dst S v (src a) ∨ mgReach src dst S v (dst a))) := by
  induction h with
  | refl => exact Or.inl Relation.ReflTransGen.refl
  | @tail w z _ hstep ih =>
    obtain ⟨b, hb, hbwz⟩ := hstep
    rcases Finset.mem_insert.mp hb with rfl | hbS
    · have hw_sd : mgReach src dst S w (src b) ∨ mgReach src dst S w (dst b) := by
        rcases hbwz with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact Or.inl Relation.ReflTransGen.refl
        · exact Or.inr Relation.ReflTransGen.refl
      have hz_sd : mgReach src dst S z (src b) ∨ mgReach src dst S z (dst b) := by
        rcases hbwz with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact Or.inr Relation.ReflTransGen.refl
        · exact Or.inl Relation.ReflTransGen.refl
      rcases ih with huw | ⟨hu_sd, _⟩
      · right
        exact ⟨hw_sd.imp (Relation.ReflTransGen.trans huw) (Relation.ReflTransGen.trans huw), hz_sd⟩
      · exact Or.inr ⟨hu_sd, hz_sd⟩
    · have hwz : mgStep src dst S w z := ⟨b, hbS, hbwz⟩
      rcases ih with huw | ⟨hu_sd, hw_sd⟩
      · exact Or.inl (Relation.ReflTransGen.tail huw hwz)
      · right
        have hzw := mgStep_symm src dst S hwz
        exact ⟨hu_sd, hw_sd.imp (Relation.ReflTransGen.head hzw) (Relation.ReflTransGen.head hzw)⟩

theorem mg_card_le_comp_add_edges (src dst : A → T) (S : Finset A) :
    Fintype.card T ≤ Fintype.card (mgComp src dst S) + S.card := by
  induction S using Finset.induction_on with
  | empty =>
    simp only [Finset.card_empty, add_zero]
    have hbij : Function.Bijective (Quotient.mk (mgSetoid src dst ∅)) := by
      refine ⟨fun u v h => ?_, Quotient.mk_surjective⟩
      have hr : mgReach src dst ∅ u v := Quotient.exact h
      cases hr with
      | refl => rfl
      | tail _ hstep =>
        obtain ⟨a, ha, _⟩ := hstep
        exact False.elim (Finset.notMem_empty a ha)
    exact (Fintype.card_of_bijective hbij).le
  | @insert a S ha ih =>
    rw [Finset.card_insert_of_notMem ha]
    -- Show Fintype.card (mgComp S) ≤ Fintype.card (mgComp (insert a S)) + 1
    let π : mgComp src dst S → mgComp src dst (insert a S) :=
      Quotient.lift (Quotient.mk (mgSetoid src dst (insert a S)))
        (fun u v h => Quotient.sound (mgReach_mono src dst (Finset.subset_insert a S) h))
    let qDst : mgComp src dst S := Quotient.mk (mgSetoid src dst S) (dst a)
    let qSrc : mgComp src dst S := Quotient.mk (mgSetoid src dst S) (src a)
    have hinj : Set.InjOn π (Finset.univ.erase qDst : Set (mgComp src dst S)) := by
      intro x hx y hy hxy
      obtain ⟨u, rfl⟩ := Quotient.exists_rep x
      obtain ⟨v, rfl⟩ := Quotient.exists_rep y
      have hxu : Quotient.mk (mgSetoid src dst S) u ≠ qDst := (Finset.mem_erase.mp hx).1
      have hyv : Quotient.mk (mgSetoid src dst S) v ≠ qDst := (Finset.mem_erase.mp hy).1
      have hr : mgReach src dst (insert a S) u v := Quotient.exact hxy
      rcases mgReach_insert_dichotomy src dst S a hr with huv | ⟨hu_sd, hv_sd⟩
      · exact Quotient.sound huv
      · have hu_src : mgReach src dst S u (src a) := by
          rcases hu_sd with h | h
          · exact h
          · exact False.elim (hxu (Quotient.sound h))
        have hv_src : mgReach src dst S v (src a) := by
          rcases hv_sd with h | h
          · exact h
          · exact False.elim (hyv (Quotient.sound h))
        exact Quotient.sound (Relation.ReflTransGen.trans hu_src (mgReach_symm src dst S hv_src))
    have hcard_le : (Finset.univ.erase qDst).card ≤ Fintype.card (mgComp src dst (insert a S)) := by
      calc (Finset.univ.erase qDst).card
          = ((Finset.univ.erase qDst).image π).card := (Finset.card_image_of_injOn hinj).symm
        _ ≤ Finset.univ.card := Finset.card_le_card (Finset.subset_univ _)
        _ = Fintype.card (mgComp src dst (insert a S)) := rfl
    have herase : (Finset.univ.erase qDst).card + 1 = Fintype.card (mgComp src dst S) := by
      rw [Finset.card_erase_add_one (Finset.mem_univ _)]; rfl
    omega

theorem mg_card_add_one_le_of_redundant (src dst : A → T) (S : Finset A) {e0 : A} (he0 : e0 ∈ S)
    (hred : mgReach src dst (S.erase e0) (src e0) (dst e0)) :
    Fintype.card T + 1 ≤ Fintype.card (mgComp src dst S) + S.card := by
  have hbase := mg_card_le_comp_add_edges src dst (S.erase e0)
  have hcard_er : (S.erase e0).card + 1 = S.card := Finset.card_erase_add_one he0
  have heq_reach : ∀ u v : T, mgReach src dst S u v ↔ mgReach src dst (S.erase e0) u v := by
    intro u v
    constructor
    · intro h
      have hS : S = insert e0 (S.erase e0) := (Finset.insert_erase he0).symm
      rw [hS] at h
      induction h with
      | refl => exact Relation.ReflTransGen.refl
      | tail _ hstep ih =>
        obtain ⟨b, hb, hbwz⟩ := hstep
        rcases Finset.mem_insert.mp hb with rfl | hb'
        · rcases hbwz with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
          · exact Relation.ReflTransGen.trans ih hred
          · exact Relation.ReflTransGen.trans ih (mgReach_symm src dst _ hred)
        · exact Relation.ReflTransGen.tail ih ⟨b, hb', hbwz⟩
    · exact mgReach_mono src dst (Finset.erase_subset e0 S)
  let eqv : mgComp src dst S ≃ mgComp src dst (S.erase e0) := {
    toFun := Quotient.lift (Quotient.mk (mgSetoid src dst (S.erase e0)))
      (fun u v h => Quotient.sound ((heq_reach u v).mp h))
    invFun := Quotient.lift (Quotient.mk (mgSetoid src dst S))
      (fun u v h => Quotient.sound ((heq_reach u v).mpr h))
    left_inv := fun x => by obtain ⟨u, rfl⟩ := Quotient.exists_rep x; rfl
    right_inv := fun x => by obtain ⟨u, rfl⟩ := Quotient.exists_rep x; rfl
  }
  have hcomp_eq : Fintype.card (mgComp src dst S) = Fintype.card (mgComp src dst (S.erase e0)) :=
    Fintype.card_congr eqv
  omega

end MultiGraph

/-! ### Section 3: Sweep-Line Trapezoidal Decomposition and Euler Inequality -/

structure SweepData {W : Type*} [Fintype W] [DecidableEq W] (H : SimpleGraph W) where
  d : PolyDrawing H
  hW : 3 ≤ Fintype.card W
  hE : 3 ≤ Fintype.card H.edgeSet
  hdistX : ∀ p ∈ allPts H d, ∀ q ∈ allPts H d, p.1 = q.1 → p = q

namespace SweepData

variable {W : Type*} [Fintype W] [DecidableEq W] {H : SimpleGraph W} (sd : SweepData H)

noncomputable def P : Finset (ℝ × ℝ) := allPts H sd.d

noncomputable def n : ℕ := sd.P.card

noncomputable def Seg : Type _ := Σ e : H.edgeSet, Fin ((sd.d.edgePath e).length - 1)

noncomputable instance : Fintype sd.Seg := inferInstanceAs (Fintype (Σ e : H.edgeSet, Fin _))

lemma vertex_mem_P (w : W) : sd.d.vertex w ∈ sd.P :=
  Finset.mem_union_left _ (Finset.mem_image.mpr ⟨w, Finset.mem_univ _, rfl⟩)

lemma path_pt_mem_P (e : H.edgeSet) (i : ℕ) (hi : i < (sd.d.edgePath e).length) :
    (sd.d.edgePath e)[i]'hi ∈ sd.P :=
  Finset.mem_union_right _ (Finset.mem_biUnion.mpr
    ⟨e, Finset.mem_univ _, List.mem_toFinset.mpr (List.getElem_mem hi)⟩)

lemma three_le_n : 3 ≤ sd.n := by
  have hsub : Finset.univ.image sd.d.vertex ⊆ sd.P := Finset.subset_union_left
  have hcard : (Finset.univ.image sd.d.vertex).card = Fintype.card W := by
    rw [Finset.card_image_of_injective _ sd.d.vertex.injective, Finset.card_univ]
  have := Finset.card_le_card hsub
  have := sd.hW
  unfold n
  omega

lemma n_pos : 0 < sd.n := by have := sd.three_le_n; omega

lemma P_nonempty : sd.P.Nonempty := Finset.card_pos.mp sd.n_pos

lemma endpoint_mem_orig (e : H.edgeSet) :
    (sd.d.edgePath e)[0]'(by have := sd.d.path_len e; omega) ∈ Finset.univ.image sd.d.vertex ∧
    (sd.d.edgePath e)[(sd.d.edgePath e).length - 1]'(by have := sd.d.path_len e; omega) ∈
      Finset.univ.image sd.d.vertex := by
  have hend := sd.d.path_endpoints e
  obtain ⟨a, b, hab⟩ : ∃ a b : W, e.val = s(a, b) := Sym2.ind (fun a b => ⟨a, b, rfl⟩) e.val
  rw [hab] at hend
  change s((sd.d.edgePath e)[0]'(by have := sd.d.path_len e; omega),
    (sd.d.edgePath e)[(sd.d.edgePath e).length - 1]'(by have := sd.d.path_len e; omega)) =
    s(sd.d.vertex a, sd.d.vertex b) at hend
  rcases Sym2.eq_iff.mp hend with ⟨h0, h1⟩ | ⟨h0, h1⟩
  · exact ⟨Finset.mem_image.mpr ⟨a, Finset.mem_univ _, h0.symm⟩,
      Finset.mem_image.mpr ⟨b, Finset.mem_univ _, h1.symm⟩⟩
  · exact ⟨Finset.mem_image.mpr ⟨b, Finset.mem_univ _, h0.symm⟩,
      Finset.mem_image.mpr ⟨a, Finset.mem_univ _, h1.symm⟩⟩

lemma internal_not_mem_orig (e : H.edgeSet) (j : ℕ) (hj0 : 0 < j)
    (hj1 : j + 1 < (sd.d.edgePath e).length) :
    (sd.d.edgePath e)[j]'(by omega) ∉ Finset.univ.image sd.d.vertex := by
  intro hmem
  obtain ⟨w, _, hw⟩ := Finset.mem_image.mp hmem
  have hw_on : sd.d.vertex w ∈ segment ℝ ((sd.d.edgePath e)[j]'(by omega))
      ((sd.d.edgePath e)[j + 1]'hj1) := hw ▸ left_mem_segment ℝ _ _
  have hw_e : w ∈ e.val := sd.d.vertex_not_on_other_edge e w j hj1 hw_on
  have hend := sd.d.path_endpoints e
  have hmem_s : sd.d.vertex w ∈ e.val.map sd.d.vertex := Sym2.mem_map.mpr ⟨w, hw_e, rfl⟩
  rw [← hend, Sym2.mem_iff] at hmem_s
  rcases hmem_s with h0 | h1
  · have hfin := (List.nodup_iff_injective_getElem.mp (sd.d.path_nodup e))
      (a₁ := ⟨j, by omega⟩) (a₂ := ⟨0, by have := sd.d.path_len e; omega⟩) (hw.symm.trans h0)
    have : j = 0 := congrArg Fin.val hfin
    omega
  · have hfin := (List.nodup_iff_injective_getElem.mp (sd.d.path_nodup e))
      (a₁ := ⟨j, by omega⟩) (a₂ := ⟨(sd.d.edgePath e).length - 1, by have := sd.d.path_len e; omega⟩)
      (hw.symm.trans h1)
    have : j = (sd.d.edgePath e).length - 1 := congrArg Fin.val hfin
    omega

lemma card_seg_add_W :
    Fintype.card sd.Seg + Fintype.card W = sd.n + Fintype.card H.edgeSet := by
  -- Decompose P = V_orig ⊔ ⋃_e IntPts(e)
  let Vorig : Finset (ℝ × ℝ) := Finset.univ.image sd.d.vertex
  let intList : H.edgeSet → List (ℝ × ℝ) := fun e => (sd.d.edgePath e).tail.dropLast
  let IntPts : H.edgeSet → Finset (ℝ × ℝ) := fun e => (intList e).toFinset
  have hint_nodup : ∀ e, (intList e).Nodup := fun e =>
    ((sd.d.path_nodup e).sublist (List.tail_sublist _)).sublist (List.dropLast_sublist _)
  have hint_len : ∀ e, (intList e).length = (sd.d.edgePath e).length - 2 := by
    intro e
    simp only [intList, List.length_dropLast, List.length_tail]
    have := sd.d.path_len e; omega
  have hint_card : ∀ e, (IntPts e).card = (sd.d.edgePath e).length - 2 := fun e => by
    rw [List.toFinset_card_of_nodup (hint_nodup e), hint_len e]
  have hint_mem_iff : ∀ e p, p ∈ IntPts e ↔
      ∃ j : ℕ, 0 < j ∧ ∃ hj : j + 1 < (sd.d.edgePath e).length, (sd.d.edgePath e)[j]'(by omega) = p := by
    intro e p
    rw [List.mem_toFinset, List.mem_iff_getElem]
    constructor
    · rintro ⟨k, hk, rfl⟩
      have hlen := hint_len e
      have hk1 : (k + 1) + 1 < (sd.d.edgePath e).length := by omega
      refine ⟨k + 1, by omega, hk1, ?_⟩
      simp [intList, List.getElem_dropLast, List.getElem_tail]
    · rintro ⟨j, hj0, hj1, rfl⟩
      have hlen := hint_len e
      refine ⟨j - 1, by omega, ?_⟩
      simp only [intList, List.getElem_dropLast, List.getElem_tail]
      congr 1; omega
  have hP_eq : sd.P = Vorig ∪ (Finset.univ : Finset H.edgeSet).biUnion IntPts := by
    ext p
    simp only [P, allPts, Finset.mem_union, Finset.mem_biUnion, Finset.mem_univ, true_and,
      List.mem_toFinset, Vorig]
    constructor
    · rintro (h | ⟨e, he⟩)
      · exact Or.inl h
      · rw [List.mem_iff_getElem] at he
        obtain ⟨j, hj, rfl⟩ := he
        by_cases hj0 : j = 0
        · subst hj0; exact Or.inl (sd.endpoint_mem_orig e).1
        · by_cases hj1 : j + 1 < (sd.d.edgePath e).length
          · exact Or.inr ⟨e, (hint_mem_iff e _).mpr ⟨j, by omega, hj1, rfl⟩⟩
          · have hlast : j = (sd.d.edgePath e).length - 1 := by omega
            subst hlast
            exact Or.inl (sd.endpoint_mem_orig e).2
    · rintro (h | ⟨e, he⟩)
      · exact Or.inl h
      · obtain ⟨j, _, hj1, rfl⟩ := (hint_mem_iff e p).mp he
        exact Or.inr ⟨e, List.getElem_mem (by omega)⟩
  have hdisj_orig : Disjoint Vorig ((Finset.univ : Finset H.edgeSet).biUnion IntPts) := by
    rw [Finset.disjoint_right]
    intro p hp
    obtain ⟨e, _, hpe⟩ := Finset.mem_biUnion.mp hp
    obtain ⟨j, hj0, hj1, rfl⟩ := (hint_mem_iff e p).mp hpe
    exact sd.internal_not_mem_orig e j hj0 hj1
  have hdisj_int : Set.PairwiseDisjoint (Finset.univ : Finset H.edgeSet) IntPts := by
    intro e _ f _ hef
    change Disjoint (IntPts e) (IntPts f)
    rw [Finset.disjoint_left]
    intro p hpe hpf
    obtain ⟨i, hi0, hi1, rfl⟩ := (hint_mem_iff e p).mp hpe
    obtain ⟨j, hj0, hj1, hjeq⟩ := (hint_mem_iff f _).mp hpf
    have hmem_int : (sd.d.edgePath e)[i]'(by omega) ∈
        segment ℝ ((sd.d.edgePath e)[i]'(by omega)) ((sd.d.edgePath e)[i + 1]'hi1) ∩
        segment ℝ ((sd.d.edgePath f)[j]'(by omega)) ((sd.d.edgePath f)[j + 1]'hj1) :=
      ⟨left_mem_segment ℝ _ _, hjeq ▸ left_mem_segment ℝ _ _⟩
    obtain ⟨w, _, hw⟩ := sd.d.edges_disjoint hef i j hi1 hj1 hmem_int
    exact sd.internal_not_mem_orig e i hi0 hi1 (Finset.mem_image.mpr ⟨w, Finset.mem_univ _, hw⟩)
  have hP_card : sd.n = Fintype.card W + ∑ e : H.edgeSet, ((sd.d.edgePath e).length - 2) := by
    unfold n
    rw [hP_eq, Finset.card_union_of_disjoint hdisj_orig, Finset.card_biUnion hdisj_int]
    have hVc : Vorig.card = Fintype.card W := by
      rw [Finset.card_image_of_injective _ sd.d.vertex.injective, Finset.card_univ]
    rw [hVc]
    congr 1
    exact Finset.sum_congr rfl fun e _ => hint_card e
  have hSeg_card : Fintype.card sd.Seg = ∑ e : H.edgeSet, ((sd.d.edgePath e).length - 1) := by
    change Fintype.card (Σ e : H.edgeSet, Fin ((sd.d.edgePath e).length - 1)) = _
    rw [Fintype.card_sigma]
    simp only [Fintype.card_fin]
  have hsum_diff : ∑ e : H.edgeSet, ((sd.d.edgePath e).length - 1) =
      (∑ e : H.edgeSet, ((sd.d.edgePath e).length - 2)) + Fintype.card H.edgeSet := by
    have h1 : ∀ e : H.edgeSet, (sd.d.edgePath e).length - 1 = ((sd.d.edgePath e).length - 2) + 1 := by
      intro e; have := sd.d.path_len e; omega
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, smul_eq_mul, mul_one]
  omega

-- Sorted x-coordinates and vertex indexing
noncomputable def Xs : Finset ℝ := sd.P.image Prod.fst

lemma card_Xs : sd.Xs.card = sd.n := by
  unfold Xs n
  exact Finset.card_image_of_injOn fun p hp q hq heq => sd.hdistX p hp q hq heq

noncomputable def xCoord : Fin sd.n ↪o ℝ := sd.Xs.orderEmbOfFin sd.card_Xs

lemma xCoord_strictMono : StrictMono sd.xCoord := sd.xCoord.strictMono

lemma xCoord_mem_Xs (k : Fin sd.n) : sd.xCoord k ∈ sd.Xs :=
  Finset.orderEmbOfFin_mem sd.Xs sd.card_Xs k

noncomputable def vPt (k : Fin sd.n) : ℝ × ℝ :=
  (Finset.mem_image.mp (sd.xCoord_mem_Xs k)).choose

lemma vPt_mem_P (k : Fin sd.n) : sd.vPt k ∈ sd.P :=
  (Finset.mem_image.mp (sd.xCoord_mem_Xs k)).choose_spec.1

lemma vPt_fst (k : Fin sd.n) : (sd.vPt k).1 = sd.xCoord k :=
  (Finset.mem_image.mp (sd.xCoord_mem_Xs k)).choose_spec.2

noncomputable def yCoord (k : Fin sd.n) : ℝ := (sd.vPt k).2

lemma vPt_injective : Function.Injective sd.vPt := by
  intro k1 k2 h
  apply sd.xCoord.injective
  rw [← sd.vPt_fst k1, ← sd.vPt_fst k2, h]

lemma exists_idxOf (p : ℝ × ℝ) (hp : p ∈ sd.P) : ∃ k : Fin sd.n, sd.vPt k = p := by
  have hx : p.1 ∈ sd.Xs := Finset.mem_image.mpr ⟨p, hp, rfl⟩
  have hmem : p.1 ∈ Set.range sd.xCoord := by
    unfold xCoord
    rw [Finset.range_orderEmbOfFin]; exact hx
  obtain ⟨k, hk⟩ := hmem
  exact ⟨k, sd.hdistX (sd.vPt k) (sd.vPt_mem_P k) p hp ((sd.vPt_fst k).trans hk)⟩

noncomputable def idxOf (p : ℝ × ℝ) (hp : p ∈ sd.P) : Fin sd.n :=
  (sd.exists_idxOf p hp).choose

lemma vPt_idxOf (p : ℝ × ℝ) (hp : p ∈ sd.P) : sd.vPt (sd.idxOf p hp) = p :=
  (sd.exists_idxOf p hp).choose_spec

lemma idxOf_vPt (k : Fin sd.n) : sd.idxOf (sd.vPt k) (sd.vPt_mem_P k) = k :=
  sd.vPt_injective (sd.vPt_idxOf _ _)

-- Extended x-grid X : Fin (n + 2) → ℝ and yMin / yMax
noncomputable def X (j : Fin (sd.n + 2)) : ℝ :=
  if h0 : j.1 = 0 then sd.xCoord ⟨0, sd.n_pos⟩ - 1
  else if h1 : j.1 ≤ sd.n then sd.xCoord ⟨j.1 - 1, by omega⟩
  else sd.xCoord ⟨sd.n - 1, by have := sd.n_pos; omega⟩ + 1

lemma X_zero : sd.X 0 = sd.xCoord ⟨0, sd.n_pos⟩ - 1 := by simp [X]

lemma X_vertex (k : Fin sd.n) : sd.X ⟨k.1 + 1, by omega⟩ = sd.xCoord k := by
  simp only [X, Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte,
    show k.1 + 1 ≤ sd.n by omega, Nat.add_sub_cancel, Fin.eta]

lemma X_last : sd.X (Fin.last (sd.n + 1)) = sd.xCoord ⟨sd.n - 1, by have := sd.n_pos; omega⟩ + 1 := by
  have h1 : (Fin.last (sd.n + 1)).1 = sd.n + 1 := rfl
  simp only [X, h1, Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte,
    show ¬ (sd.n + 1 ≤ sd.n) by omega]

lemma X_strictMono : StrictMono sd.X := by
  intro a b hab
  have hlt : a.1 < b.1 := hab
  by_cases ha0 : a.1 = 0
  · rw [show a = 0 from Fin.ext ha0, sd.X_zero]
    by_cases hb : b.1 ≤ sd.n
    · have hb_eq : sd.X b = sd.xCoord ⟨b.1 - 1, by omega⟩ := by
        simp only [X, show b.1 ≠ 0 by omega, ↓reduceDIte, hb]
      rw [hb_eq]
      have hle : sd.xCoord ⟨0, sd.n_pos⟩ ≤ sd.xCoord ⟨b.1 - 1, by omega⟩ :=
        sd.xCoord.monotone (Fin.mk_le_mk.mpr (Nat.zero_le _))
      linarith
    · have hb_eq : b = Fin.last (sd.n + 1) := Fin.ext (by simp only [Fin.val_last]; have := b.2; omega)
      rw [show sd.X b = sd.X (Fin.last (sd.n + 1)) from congrArg sd.X hb_eq, sd.X_last]
      have hle : sd.xCoord ⟨0, sd.n_pos⟩ ≤ sd.xCoord ⟨sd.n - 1, by have := sd.n_pos; omega⟩ :=
        sd.xCoord.monotone (Fin.mk_le_mk.mpr (Nat.zero_le _))
      linarith
  · by_cases hb : b.1 ≤ sd.n
    · have ha : a.1 ≤ sd.n := by omega
      have ha_eq : sd.X a = sd.xCoord ⟨a.1 - 1, by omega⟩ := by simp only [X, ha0, ↓reduceDIte, ha]
      have hb_eq : sd.X b = sd.xCoord ⟨b.1 - 1, by omega⟩ := by
        simp only [X, show b.1 ≠ 0 by omega, ↓reduceDIte, hb]
      rw [ha_eq, hb_eq]
      exact sd.xCoord_strictMono (Fin.mk_lt_mk.mpr (by omega))
    · have ha : a.1 ≤ sd.n := by have := b.2; omega
      have ha_eq : sd.X a = sd.xCoord ⟨a.1 - 1, by omega⟩ := by simp only [X, ha0, ↓reduceDIte, ha]
      have hb_eq : b = Fin.last (sd.n + 1) := Fin.ext (by simp only [Fin.val_last]; have := b.2; omega)
      rw [ha_eq, show sd.X b = sd.X (Fin.last (sd.n + 1)) from congrArg sd.X hb_eq, sd.X_last]
      have hle : sd.xCoord ⟨a.1 - 1, by omega⟩ ≤ sd.xCoord ⟨sd.n - 1, by have := sd.n_pos; omega⟩ :=
        sd.xCoord.monotone (Fin.mk_le_mk.mpr (by omega))
      linarith

noncomputable def yMin : ℝ := (sd.P.image Prod.snd).min' (sd.P_nonempty.image _) - 1
noncomputable def yMax : ℝ := (sd.P.image Prod.snd).max' (sd.P_nonempty.image _) + 1

lemma yCoord_bounds (k : Fin sd.n) : sd.yMin < sd.yCoord k ∧ sd.yCoord k < sd.yMax := by
  have hmem : (sd.vPt k).2 ∈ sd.P.image Prod.snd :=
    Finset.mem_image.mpr ⟨sd.vPt k, sd.vPt_mem_P k, rfl⟩
  have h1 : (sd.P.image Prod.snd).min' (sd.P_nonempty.image _) ≤ (sd.vPt k).2 :=
    Finset.min'_le _ _ hmem
  have h2 : (sd.vPt k).2 ≤ (sd.P.image Prod.snd).max' (sd.P_nonempty.image _) :=
    Finset.le_max' _ _ hmem
  exact ⟨by unfold yMin yCoord; linarith, by unfold yMax yCoord; linarith⟩

lemma yMin_lt_yMax : sd.yMin < sd.yMax := by
  have := sd.yCoord_bounds ⟨0, sd.n_pos⟩
  linarith

noncomputable def R_open : Set (ℝ × ℝ) :=
  Set.Ioo (sd.X 0) (sd.X (Fin.last (sd.n + 1))) ×ˢ Set.Ioo sd.yMin sd.yMax

lemma isOpen_R_open : IsOpen sd.R_open := isOpen_Ioo.prod isOpen_Ioo
lemma isPreconnected_R_open : IsPreconnected sd.R_open := isPreconnected_openRect _ _ _ _

-- Segment endpoints, evaluation, and non-crossing
noncomputable def segP1 (s : sd.Seg) : ℝ × ℝ :=
  (sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega)
noncomputable def segP2 (s : sd.Seg) : ℝ × ℝ :=
  (sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)

lemma segP1_mem_P (s : sd.Seg) : sd.segP1 s ∈ sd.P := sd.path_pt_mem_P s.1 s.2.1 _
lemma segP2_mem_P (s : sd.Seg) : sd.segP2 s ∈ sd.P := sd.path_pt_mem_P s.1 (s.2.1 + 1) _

lemma segP1_ne_segP2 (s : sd.Seg) : sd.segP1 s ≠ sd.segP2 s := by
  intro heq
  have hfin := (List.nodup_iff_injective_getElem.mp (sd.d.path_nodup s.1))
    (a₁ := ⟨s.2.1, by have := s.2.2; omega⟩)
    (a₂ := ⟨s.2.1 + 1, by have := s.2.2; omega⟩) heq
  have : s.2.1 = s.2.1 + 1 := congrArg Fin.val hfin
  omega

noncomputable def sLeft (s : sd.Seg) : Fin sd.n :=
  min (sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s)) (sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s))

noncomputable def sRight (s : sd.Seg) : Fin sd.n :=
  max (sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s)) (sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s))

lemma sLeft_lt_sRight (s : sd.Seg) : sd.sLeft s < sd.sRight s := by
  have hne : sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s) ≠
      sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s) := by
    intro heq
    apply sd.segP1_ne_segP2 s
    rw [← sd.vPt_idxOf (sd.segP1 s) (sd.segP1_mem_P s),
      ← sd.vPt_idxOf (sd.segP2 s) (sd.segP2_mem_P s), heq]
  unfold sLeft sRight
  rcases lt_or_gt_of_ne hne with h | h
  · rw [min_eq_left h.le, max_eq_right h.le]; exact h
  · rw [min_eq_right h.le, max_eq_left h.le]; exact h

noncomputable def segSet (s : sd.Seg) : Set (ℝ × ℝ) :=
  segment ℝ (sd.vPt (sd.sLeft s)) (sd.vPt (sd.sRight s))

lemma segSet_eq_path_seg (s : sd.Seg) :
    sd.segSet s = segment ℝ (sd.segP1 s) (sd.segP2 s) := by
  unfold segSet sLeft sRight
  set i1 := sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s)
  set i2 := sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s)
  rcases le_total i1 i2 with h | h
  · rw [min_eq_left h, max_eq_right h, sd.vPt_idxOf, sd.vPt_idxOf]
  · rw [min_eq_right h, max_eq_left h, sd.vPt_idxOf, sd.vPt_idxOf, segment_symm]

lemma segSet_subset_R_open (s : sd.Seg) : sd.segSet s ⊆ sd.R_open := by
  intro z hz
  have hL : sd.vPt (sd.sLeft s) ∈ sd.R_open := by
    refine ⟨⟨?_, ?_⟩, sd.yCoord_bounds (sd.sLeft s)⟩
    · rw [sd.vPt_fst, ← sd.X_vertex]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp))
    · rw [sd.vPt_fst, ← sd.X_vertex]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp only [Fin.val_last]; have := (sd.sLeft s).2; omega))
  have hR : sd.vPt (sd.sRight s) ∈ sd.R_open := by
    refine ⟨⟨?_, ?_⟩, sd.yCoord_bounds (sd.sRight s)⟩
    · rw [sd.vPt_fst, ← sd.X_vertex]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp))
    · rw [sd.vPt_fst, ← sd.X_vertex]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp only [Fin.val_last]; have := (sd.sRight s).2; omega))
  exact ((convex_Ioo _ _).prod (convex_Ioo _ _)).segment_subset hL hR hz

noncomputable def evalSeg (s : sd.Seg) (t : ℝ) : ℝ :=
  sd.yCoord (sd.sLeft s) +
    (t - sd.xCoord (sd.sLeft s)) / (sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s)) *
    (sd.yCoord (sd.sRight s) - sd.yCoord (sd.sLeft s))

lemma evalSeg_continuous (s : sd.Seg) : Continuous (sd.evalSeg s) := by
  unfold evalSeg; fun_prop

lemma evalSeg_left (s : sd.Seg) : sd.evalSeg s (sd.xCoord (sd.sLeft s)) = sd.yCoord (sd.sLeft s) := by
  simp [evalSeg]

lemma evalSeg_right (s : sd.Seg) : sd.evalSeg s (sd.xCoord (sd.sRight s)) = sd.yCoord (sd.sRight s) := by
  have hpos : 0 < sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s) :=
    sub_pos.mpr (sd.xCoord_strictMono (sd.sLeft_lt_sRight s))
  unfold evalSeg
  rw [div_self hpos.ne', one_mul]
  ring

lemma mem_segSet_iff (s : sd.Seg) (z : ℝ × ℝ) :
    z ∈ sd.segSet s ↔
      sd.xCoord (sd.sLeft s) ≤ z.1 ∧ z.1 ≤ sd.xCoord (sd.sRight s) ∧ z.2 = sd.evalSeg s z.1 := by
  have hpos : 0 < sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s) :=
    sub_pos.mpr (sd.xCoord_strictMono (sd.sLeft_lt_sRight s))
  unfold segSet
  rw [segment_eq_image_lineMap]
  constructor
  · rintro ⟨t, ⟨ht0, ht1⟩, rfl⟩
    have hx : (AffineMap.lineMap (sd.vPt (sd.sLeft s)) (sd.vPt (sd.sRight s)) t).1 =
        sd.xCoord (sd.sLeft s) + t * (sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s)) := by
      simp only [AffineMap.lineMap_apply_module, Prod.fst_add, Prod.smul_fst, smul_eq_mul,
        sd.vPt_fst]
      ring
    have hy : (AffineMap.lineMap (sd.vPt (sd.sLeft s)) (sd.vPt (sd.sRight s)) t).2 =
        sd.yCoord (sd.sLeft s) + t * (sd.yCoord (sd.sRight s) - sd.yCoord (sd.sLeft s)) := by
      simp only [AffineMap.lineMap_apply_module, Prod.snd_add, Prod.smul_snd, smul_eq_mul,
        yCoord]
      ring
    refine ⟨by rw [hx]; nlinarith, by rw [hx]; nlinarith, ?_⟩
    rw [hx, hy]
    unfold evalSeg
    have hdiv : (sd.xCoord (sd.sLeft s) + t * (sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s)) -
        sd.xCoord (sd.sLeft s)) / (sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s)) = t := by
      field_simp [hpos.ne']; ring
    rw [hdiv]
  · rintro ⟨h1, h2, h3⟩
    let t := (z.1 - sd.xCoord (sd.sLeft s)) / (sd.xCoord (sd.sRight s) - sd.xCoord (sd.sLeft s))
    refine ⟨t, ⟨div_nonneg (by linarith) hpos.le, (div_le_one hpos).mpr (by linarith)⟩, ?_⟩
    apply Prod.ext
    · simp only [AffineMap.lineMap_apply_module, Prod.fst_add, Prod.smul_fst, smul_eq_mul,
        sd.vPt_fst, t]
      field_simp [hpos.ne']; ring
    · rw [h3]
      simp only [AffineMap.lineMap_apply_module, Prod.snd_add, Prod.smul_snd, smul_eq_mul,
        yCoord, evalSeg, t]
      ring

lemma evalSeg_bounds (s : sd.Seg) {t : ℝ}
    (ht1 : sd.xCoord (sd.sLeft s) ≤ t) (ht2 : t ≤ sd.xCoord (sd.sRight s)) :
    sd.yMin < sd.evalSeg s t ∧ sd.evalSeg s t < sd.yMax := by
  have hmem : (t, sd.evalSeg s t) ∈ sd.segSet s := (sd.mem_segSet_iff s _).mpr ⟨ht1, ht2, rfl⟩
  exact (sd.segSet_subset_R_open s hmem).2

-- Non-crossing: no vertex in strict interior of a segment, and distinct segments never meet in strict interior
lemma vertex_not_in_open_seg (s : sd.Seg) (k : Fin sd.n)
    (hk1 : sd.sLeft s < k) (hk2 : k < sd.sRight s) :
    sd.evalSeg s (sd.xCoord k) ≠ sd.yCoord k := by
  intro heq
  have hmem : sd.vPt k ∈ sd.segSet s := by
    rw [sd.mem_segSet_iff, sd.vPt_fst]
    exact ⟨(sd.xCoord_strictMono hk1).le, (sd.xCoord_strictMono hk2).le, heq.symm⟩
  rw [sd.segSet_eq_path_seg] at hmem
  have hne1 : sd.vPt k ≠ sd.segP1 s := by
    intro h
    have hk_eq : k = sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s) := by
      rw [← sd.idxOf_vPt k]; congr 1
    have hle : sd.sLeft s ≤ k ∧ k ≤ sd.sRight s := ⟨hk1.le, hk2.le⟩
    have : k = sd.sLeft s ∨ k = sd.sRight s := by
      unfold sLeft sRight
      rcases le_total (sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s))
          (sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s)) with hle' | hle'
      · left; rw [min_eq_left hle']; exact hk_eq
      · right; rw [max_eq_left hle']; exact hk_eq
    rcases this with h' | h' <;> [exact hk1.ne' h'; exact hk2.ne h']
  have hne2 : sd.vPt k ≠ sd.segP2 s := by
    intro h
    have hk_eq : k = sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s) := by
      rw [← sd.idxOf_vPt k]; congr 1
    have : k = sd.sLeft s ∨ k = sd.sRight s := by
      unfold sLeft sRight
      rcases le_total (sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s))
          (sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s)) with hle' | hle'
      · right; rw [max_eq_right hle']; exact hk_eq
      · left; rw [min_eq_right hle']; exact hk_eq
    rcases this with h' | h' <;> [exact hk1.ne' h'; exact hk2.ne h']
  have hvkP : sd.vPt k ∈ sd.P := sd.vPt_mem_P k
  rcases Finset.mem_union.mp hvkP with horig | hpath
  · obtain ⟨w, _, hw⟩ := Finset.mem_image.mp horig
    have hwe : w ∈ s.1.val := sd.d.vertex_not_on_other_edge s.1 w s.2.1 (by have := s.2.2; omega) (hw ▸ hmem)
    have hend := sd.d.path_endpoints s.1
    have hmem_s : sd.d.vertex w ∈ s.1.val.map sd.d.vertex := Sym2.mem_map.mpr ⟨w, hwe, rfl⟩
    rw [← hend, Sym2.mem_iff] at hmem_s
    -- vPt k = path[0] or path[len - 1]
    rcases hmem_s with h0 | hl
    · have hp0 : sd.vPt k = (sd.d.edgePath s.1)[0]'(by have := sd.d.path_len s.1; omega) :=
        hw.symm.trans h0
      have hi0 : 0 < s.2.1 := by
        by_contra h0'
        have : s.2.1 = 0 := by omega
        apply hne1
        rw [hp0]; unfold segP1; congr 1; exact this.symm
      have hsimp := sd.d.path_simple s.1 0 s.2.1 (by have := sd.d.path_len s.1; omega)
        (by have := s.2.2; omega) hi0
      have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[0]'(by have := sd.d.path_len s.1; omega))
          ((sd.d.edgePath s.1)[1]'(by have := sd.d.path_len s.1; omega)) ∩
          segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
            ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) :=
        ⟨hp0 ▸ left_mem_segment ℝ _ _, hmem⟩
      rw [hsimp] at hboth
      split_ifs at hboth with h1
      · exact hne1 (Set.mem_singleton_iff.mp hboth)
      · exact hboth
    · have hpl : sd.vPt k = (sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 1]'(by
          have := sd.d.path_len s.1; omega) := hw.symm.trans hl
      have hil : s.2.1 < (sd.d.edgePath s.1).length - 2 := by
        by_contra hl'
        have : s.2.1 + 1 = (sd.d.edgePath s.1).length - 1 := by have := s.2.2; omega
        apply hne2
        rw [hpl]; unfold segP2; congr 1; exact this.symm
      have hsimp := sd.d.path_simple s.1 s.2.1 ((sd.d.edgePath s.1).length - 2)
        (by have := s.2.2; omega) (by have := sd.d.path_len s.1; omega) hil
      have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
            ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) ∩
          segment ℝ ((sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 2]'(by
            have := sd.d.path_len s.1; omega))
          ((sd.d.edgePath s.1)[((sd.d.edgePath s.1).length - 2) + 1]'(by
            have := sd.d.path_len s.1; omega)) := by
        refine ⟨hmem, ?_⟩
        have hlast_eq : (sd.d.edgePath s.1)[((sd.d.edgePath s.1).length - 2) + 1]'(by
            have := sd.d.path_len s.1; omega) = sd.vPt k := by
          rw [hpl]; congr 1; have := sd.d.path_len s.1; omega
        rw [hlast_eq]
        exact right_mem_segment ℝ _ _
      rw [hsimp] at hboth
      split_ifs at hboth with h1
      · have h2 : (sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 2]'(by
            have := sd.d.path_len s.1; omega) = sd.segP2 s := by
          unfold segP2; congr 1
        exact hne2 ((Set.mem_singleton_iff.mp hboth).trans h2)
      · exact hboth
  · obtain ⟨f, _, hpf⟩ := Finset.mem_biUnion.mp hpath
    rw [List.mem_toFinset, List.mem_iff_getElem] at hpf
    obtain ⟨j, hj, hjeq⟩ := hpf
    -- Pick a segment of f containing vPt k
    have hj_seg : ∃ j' : ℕ, ∃ hj' : j' + 1 < (sd.d.edgePath f).length,
        sd.vPt k ∈ segment ℝ ((sd.d.edgePath f)[j']'(by omega)) ((sd.d.edgePath f)[j' + 1]'hj') := by
      by_cases h1 : j + 1 < (sd.d.edgePath f).length
      · exact ⟨j, h1, hjeq ▸ left_mem_segment ℝ _ _⟩
      · have hjpos : 0 < j := by have := sd.d.path_len f; omega
        refine ⟨j - 1, by omega, ?_⟩
        have heq' : (sd.d.edgePath f)[(j - 1) + 1]'(by omega) = sd.vPt k := by
          rw [← hjeq]; congr 1; omega
        rw [heq']; exact right_mem_segment ℝ _ _
    by_cases hfe : f = s.1
    · subst hfe
      -- j ≠ s.2.1 and j ≠ s.2.1 + 1 (since vPt k ≠ segP1 s, segP2 s)
      have hj_ne1 : j ≠ s.2.1 := fun h => hne1 (by rw [← hjeq]; unfold segP1; congr 1)
      have hj_ne2 : j ≠ s.2.1 + 1 := fun h => hne2 (by rw [← hjeq]; unfold segP2; congr 1)
      by_cases hlt : j < s.2.1
      · have hsimp := sd.d.path_simple s.1 j s.2.1 (by omega) (by have := s.2.2; omega) hlt
        have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[j]'(by omega))
            ((sd.d.edgePath s.1)[j + 1]'(by omega)) ∩
            segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
              ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) :=
          ⟨hjeq ▸ left_mem_segment ℝ _ _, hmem⟩
        rw [hsimp] at hboth
        split_ifs at hboth with h1
        · exact hne1 (Set.mem_singleton_iff.mp hboth)
        · exact hboth
      · have hgt : s.2.1 + 1 < j := by omega
        have hsimp := sd.d.path_simple s.1 s.2.1 (j - 1) (by have := s.2.2; omega) (by omega) (by omega)
        have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
              ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) ∩
            segment ℝ ((sd.d.edgePath s.1)[j - 1]'(by omega)) ((sd.d.edgePath s.1)[(j - 1) + 1]'(by omega)) := by
          refine ⟨hmem, ?_⟩
          have heq' : (sd.d.edgePath s.1)[(j - 1) + 1]'(by omega) = sd.vPt k := by
            rw [← hjeq]; congr 1; omega
          rw [heq']; exact right_mem_segment ℝ _ _
        rw [hsimp] at hboth
        split_ifs at hboth with h1
        · have h2 : (sd.d.edgePath s.1)[j - 1]'(by omega) = sd.segP2 s := by
            unfold segP2; congr 1
          exact hne2 ((Set.mem_singleton_iff.mp hboth).trans h2)
        · exact hboth
    · -- f ≠ s.1: then vPt k ∈ seg(s.1) ∩ seg(f) ⊆ orig vertices, already ruled out above!
      obtain ⟨j', hj', hmemf⟩ := hj_seg
      obtain ⟨w, _, hw⟩ := sd.d.edges_disjoint (Ne.symm hfe) s.2.1 j' (by have := s.2.2; omega) hj' ⟨hmem, hmemf⟩
      have hwe : w ∈ s.1.val := sd.d.vertex_not_on_other_edge s.1 w s.2.1 (by have := s.2.2; omega) (hw ▸ hmem)
      have hend := sd.d.path_endpoints s.1
      have hmem_s : sd.d.vertex w ∈ s.1.val.map sd.d.vertex := Sym2.mem_map.mpr ⟨w, hwe, rfl⟩
      rw [← hend, Sym2.mem_iff] at hmem_s
      rcases hmem_s with h0 | hl
      · have hp0 : sd.vPt k = (sd.d.edgePath s.1)[0]'(by have := sd.d.path_len s.1; omega) :=
          hw.symm.trans h0
        have hi0 : 0 < s.2.1 := by
          by_contra h0'
          have : s.2.1 = 0 := by omega
          apply hne1; rw [hp0]; unfold segP1; congr 1; exact this.symm
        have hsimp := sd.d.path_simple s.1 0 s.2.1 (by have := sd.d.path_len s.1; omega)
          (by have := s.2.2; omega) hi0
        have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[0]'(by have := sd.d.path_len s.1; omega))
            ((sd.d.edgePath s.1)[1]'(by have := sd.d.path_len s.1; omega)) ∩
            segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
              ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) :=
          ⟨hp0 ▸ left_mem_segment ℝ _ _, hmem⟩
        rw [hsimp] at hboth
        split_ifs at hboth with h1
        · exact hne1 (Set.mem_singleton_iff.mp hboth)
        · exact hboth
      · have hpl : sd.vPt k = (sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 1]'(by
            have := sd.d.path_len s.1; omega) := hw.symm.trans hl
        have hil : s.2.1 < (sd.d.edgePath s.1).length - 2 := by
          by_contra hl'
          have : s.2.1 + 1 = (sd.d.edgePath s.1).length - 1 := by have := s.2.2; omega
          apply hne2; rw [hpl]; unfold segP2; congr 1; exact this.symm
        have hsimp := sd.d.path_simple s.1 s.2.1 ((sd.d.edgePath s.1).length - 2)
          (by have := s.2.2; omega) (by have := sd.d.path_len s.1; omega) hil
        have hboth : sd.vPt k ∈ segment ℝ ((sd.d.edgePath s.1)[s.2.1]'(by have := s.2.2; omega))
              ((sd.d.edgePath s.1)[s.2.1 + 1]'(by have := s.2.2; omega)) ∩
            segment ℝ ((sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 2]'(by
              have := sd.d.path_len s.1; omega))
            ((sd.d.edgePath s.1)[((sd.d.edgePath s.1).length - 2) + 1]'(by
              have := sd.d.path_len s.1; omega)) := by
          refine ⟨hmem, ?_⟩
          have hlast_eq : (sd.d.edgePath s.1)[((sd.d.edgePath s.1).length - 2) + 1]'(by
              have := sd.d.path_len s.1; omega) = sd.vPt k := by
            rw [hpl]; congr 1; have := sd.d.path_len s.1; omega
          rw [hlast_eq]; exact right_mem_segment ℝ _ _
        rw [hsimp] at hboth
        split_ifs at hboth with h1
        · have h2 : (sd.d.edgePath s.1)[(sd.d.edgePath s.1).length - 2]'(by
              have := sd.d.path_len s.1; omega) = sd.segP2 s := by
            unfold segP2; congr 1
          exact hne2 ((Set.mem_singleton_iff.mp hboth).trans h2)
        · exact hboth

lemma seg_inter_ne_of_strict_interior {s1 s2 : sd.Seg} (hne : s1 ≠ s2) {t : ℝ}
    (h1L : sd.xCoord (sd.sLeft s1) < t) (h1R : t < sd.xCoord (sd.sRight s1))
    (h2L : sd.xCoord (sd.sLeft s2) < t) (h2R : t < sd.xCoord (sd.sRight s2)) :
    sd.evalSeg s1 t ≠ sd.evalSeg s2 t := by
  intro heq
  let z : ℝ × ℝ := (t, sd.evalSeg s1 t)
  have hz1 : z ∈ segment ℝ (sd.segP1 s1) (sd.segP2 s1) := by
    rw [← sd.segSet_eq_path_seg, sd.mem_segSet_iff]
    exact ⟨h1L.le, h1R.le, rfl⟩
  have hz2 : z ∈ segment ℝ (sd.segP1 s2) (sd.segP2 s2) := by
    rw [← sd.segSet_eq_path_seg, sd.mem_segSet_iff]
    exact ⟨h2L.le, h2R.le, heq⟩
  have hz_not_P : z ∉ sd.P := by
    intro hzP
    obtain ⟨k, hk⟩ := sd.exists_idxOf z hzP
    have hxt : sd.xCoord k = t := by rw [← sd.vPt_fst k, hk]
    have hk1 : sd.sLeft s1 < k := sd.xCoord_strictMono.lt_iff_lt.mp (hxt.symm ▸ h1L)
    have hk2 : k < sd.sRight s1 := sd.xCoord_strictMono.lt_iff_lt.mp (hxt.symm ▸ h1R)
    have hy : sd.evalSeg s1 (sd.xCoord k) = sd.yCoord k := by
      rw [hxt]; unfold yCoord; rw [hk]
    exact sd.vertex_not_in_open_seg s1 k hk1 hk2 hy
  by_cases he : s1.1 = s2.1
  · rcases s1 with ⟨e1, i1⟩
    rcases s2 with ⟨e2, i2⟩
    dsimp only at he
    subst he
    have hi_ne : i1.1 ≠ i2.1 := fun h => hne (by congr 1; exact Fin.ext h)
    rcases lt_or_gt_of_ne hi_ne with hlt | hgt
    · have hsimp := sd.d.path_simple e1 i1.1 i2.1 (by have := i1.2; omega) (by have := i2.2; omega) hlt
      have hboth : z ∈ segment ℝ ((sd.d.edgePath e1)[i1.1]'(by have := i1.2; omega))
            ((sd.d.edgePath e1)[i1.1 + 1]'(by have := i1.2; omega)) ∩
          segment ℝ ((sd.d.edgePath e1)[i2.1]'(by have := i2.2; omega))
            ((sd.d.edgePath e1)[i2.1 + 1]'(by have := i2.2; omega)) := ⟨hz1, hz2⟩
      rw [hsimp] at hboth
      split_ifs at hboth with h1
      · exact hz_not_P ((Set.mem_singleton_iff.mp hboth) ▸ sd.path_pt_mem_P e1 i2.1 (by have := i2.2; omega))
      · exact hboth
    · have hsimp := sd.d.path_simple e1 i2.1 i1.1 (by have := i2.2; omega) (by have := i1.2; omega) hgt
      have hboth : z ∈ segment ℝ ((sd.d.edgePath e1)[i2.1]'(by have := i2.2; omega))
            ((sd.d.edgePath e1)[i2.1 + 1]'(by have := i2.2; omega)) ∩
          segment ℝ ((sd.d.edgePath e1)[i1.1]'(by have := i1.2; omega))
            ((sd.d.edgePath e1)[i1.1 + 1]'(by have := i1.2; omega)) := ⟨hz2, hz1⟩
      rw [hsimp] at hboth
      split_ifs at hboth with h1
      · exact hz_not_P ((Set.mem_singleton_iff.mp hboth) ▸ sd.path_pt_mem_P e1 i1.1 (by have := i1.2; omega))
      · exact hboth
  · obtain ⟨w, _, hw⟩ := sd.d.edges_disjoint he s1.2.1 s2.2.1
      (by have := s1.2.2; omega) (by have := s2.2.2; omega) ⟨hz1, hz2⟩
    exact hz_not_P (hw ▸ sd.vertex_mem_P w)

/-! #### Strips, Cross, Pass, LeftSeg, RightSeg, Trapezoids, and Gluing Graph -/

noncomputable def Cross (i : Fin (sd.n + 1)) : Finset sd.Seg :=
  Finset.univ.filter fun s => (sd.sLeft s).1 < i.1 ∧ i.1 ≤ (sd.sRight s).1

noncomputable def Pass (k : Fin sd.n) : Finset sd.Seg :=
  Finset.univ.filter fun s => (sd.sLeft s).1 < k.1 ∧ k.1 < (sd.sRight s).1

noncomputable def LeftSeg (k : Fin sd.n) : Finset sd.Seg :=
  Finset.univ.filter fun s => sd.sRight s = k

noncomputable def RightSeg (k : Fin sd.n) : Finset sd.Seg :=
  Finset.univ.filter fun s => sd.sLeft s = k

lemma Cross_zero : sd.Cross 0 = ∅ := by
  ext s; simp [Cross]

lemma Cross_last : sd.Cross (Fin.last sd.n) = ∅ := by
  ext s
  simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false,
    Fin.val_last]
  have := (sd.sRight s).2
  omega

lemma Cross_castSucc_eq (k : Fin sd.n) : sd.Cross k.castSucc = sd.Pass k ∪ sd.LeftSeg k := by
  ext s
  simp only [Cross, Pass, LeftSeg, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and,
    Fin.val_castSucc]
  have hlr := sd.sLeft_lt_sRight s
  constructor
  · rintro ⟨h1, h2⟩
    by_cases h : k.1 < (sd.sRight s).1
    · exact Or.inl ⟨h1, h⟩
    · exact Or.inr (Fin.ext (by omega))
  · rintro (⟨h1, h2⟩ | h)
    · exact ⟨h1, h2.le⟩
    · subst h; exact ⟨hlr, le_rfl⟩

lemma disjoint_Pass_LeftSeg (k : Fin sd.n) : Disjoint (sd.Pass k) (sd.LeftSeg k) := by
  rw [Finset.disjoint_left]
  intro s hsP hsL
  simp only [Pass, LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsP hsL
  rw [hsL] at hsP; omega

lemma Cross_succ_eq (k : Fin sd.n) : sd.Cross k.succ = sd.Pass k ∪ sd.RightSeg k := by
  ext s
  simp only [Cross, Pass, RightSeg, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and,
    Fin.val_succ]
  have hlr := sd.sLeft_lt_sRight s
  constructor
  · rintro ⟨h1, h2⟩
    by_cases h : (sd.sLeft s).1 < k.1
    · exact Or.inl ⟨h, by omega⟩
    · exact Or.inr (Fin.ext (by omega))
  · rintro (⟨h1, h2⟩ | h)
    · exact ⟨by omega, by omega⟩
    · subst h; exact ⟨by omega, by exact Nat.succ_le_of_lt hlr⟩

lemma disjoint_Pass_RightSeg (k : Fin sd.n) : Disjoint (sd.Pass k) (sd.RightSeg k) := by
  rw [Finset.disjoint_left]
  intro s hsP hsR
  simp only [Pass, RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsP hsR
  rw [hsR] at hsP; omega

lemma sum_card_RightSeg : ∑ k : Fin sd.n, (sd.RightSeg k).card = Fintype.card sd.Seg := by
  have hpart : (Finset.univ : Finset sd.Seg) = (Finset.univ : Finset (Fin sd.n)).biUnion sd.RightSeg := by
    ext s
    simp only [Finset.mem_univ, Finset.mem_biUnion, RightSeg, Finset.mem_filter, true_and, true_iff]
    exact ⟨sd.sLeft s, rfl⟩
  have hdisj : Set.PairwiseDisjoint (Finset.univ : Finset (Fin sd.n)) sd.RightSeg := by
    intro k1 _ k2 _ hne
    change Disjoint (sd.RightSeg k1) (sd.RightSeg k2)
    rw [Finset.disjoint_left]
    intro s h1 h2
    simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at h1 h2
    exact hne (h1.symm.trans h2)
  rw [← Finset.card_univ, hpart, Finset.card_biUnion hdisj]

lemma cross_x_bounds {i : Fin (sd.n + 1)} {s : sd.Seg} (hs : s ∈ sd.Cross i) :
    sd.xCoord (sd.sLeft s) ≤ sd.X i.castSucc ∧ sd.X i.succ ≤ sd.xCoord (sd.sRight s) := by
  simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and] at hs
  have hi_pos : 0 < i.1 := by omega
  have hi_lt : i.1 < sd.n := by have := (sd.sRight s).2; omega
  have h1 : sd.X i.castSucc = sd.xCoord ⟨i.1 - 1, by omega⟩ := by
    have := sd.X_vertex ⟨i.1 - 1, by omega⟩
    rw [← this]; congr 1; apply Fin.ext; simp; omega
  have h2 : sd.X i.succ = sd.xCoord ⟨i.1, by omega⟩ := by
    have := sd.X_vertex ⟨i.1, by omega⟩
    rw [← this]; congr 1
  rw [h1, h2]
  exact ⟨sd.xCoord.monotone (Fin.le_def.mpr (by dsimp only; have := hs.1; omega)),
         sd.xCoord.monotone (Fin.le_def.mpr hs.2)⟩

noncomputable def stripMid (i : Fin (sd.n + 1)) : ℝ :=
  (sd.X i.castSucc + sd.X i.succ) / 2

lemma stripMid_mem_Ioo (i : Fin (sd.n + 1)) :
    sd.X i.castSucc < sd.stripMid i ∧ sd.stripMid i < sd.X i.succ := by
  have hlt : sd.X i.castSucc < sd.X i.succ := sd.X_strictMono Fin.castSucc_lt_succ
  unfold stripMid
  exact ⟨by linarith, by linarith⟩

lemma evalSeg_lt_iff_stripMid {i : Fin (sd.n + 1)} {s1 s2 : sd.Seg}
    (hs1 : s1 ∈ sd.Cross i) (hs2 : s2 ∈ sd.Cross i) {t : ℝ}
    (ht1 : sd.X i.castSucc < t) (ht2 : t < sd.X i.succ) :
    sd.evalSeg s1 t < sd.evalSeg s2 t ↔
      sd.evalSeg s1 (sd.stripMid i) < sd.evalSeg s2 (sd.stripMid i) := by
  by_cases heq : s1 = s2
  · subst heq; simp
  have hne : ∀ u ∈ Set.Ioo (sd.X i.castSucc) (sd.X i.succ), sd.evalSeg s1 u ≠ sd.evalSeg s2 u := by
    intro u ⟨hu1, hu2⟩
    have hb1 := sd.cross_x_bounds hs1
    have hb2 := sd.cross_x_bounds hs2
    exact sd.seg_inter_ne_of_strict_interior heq
      (hb1.1.trans_lt hu1) (hu2.trans_le hb1.2)
      (hb2.1.trans_lt hu1) (hu2.trans_le hb2.2)
  have hcont : Continuous (fun u => sd.evalSeg s2 u - sd.evalSeg s1 u) :=
    (sd.evalSeg_continuous s2).sub (sd.evalSeg_continuous s1)
  have hmid := sd.stripMid_mem_Ioo i
  -- By IVT on [min t m, max t m] ⊆ (X i, X (i+1)), sign cannot flip!
  have hno_flip : ∀ a b : ℝ, a ∈ Set.Ioo (sd.X i.castSucc) (sd.X i.succ) →
      b ∈ Set.Ioo (sd.X i.castSucc) (sd.X i.succ) →
      sd.evalSeg s1 a < sd.evalSeg s2 a → sd.evalSeg s1 b < sd.evalSeg s2 b := by
    intro a b ha hb hlt_a
    by_contra hge_b
    push Not at hge_b
    have hgt_b : sd.evalSeg s2 b < sd.evalSeg s1 b :=
      lt_of_le_of_ne hge_b (hne b hb).symm
    rcases le_total a b with hab | hba
    · have h0 : (0 : ℝ) ∈ Set.Icc (sd.evalSeg s2 b - sd.evalSeg s1 b)
          (sd.evalSeg s2 a - sd.evalSeg s1 a) := ⟨by linarith, by linarith⟩
      obtain ⟨c, hc, hc0⟩ := intermediate_value_Icc' hab hcont.continuousOn h0
      exact hne c ⟨ha.1.trans_le hc.1, hc.2.trans_lt hb.2⟩ (by linarith)
    · have h0 : (0 : ℝ) ∈ Set.Icc (sd.evalSeg s2 b - sd.evalSeg s1 b)
          (sd.evalSeg s2 a - sd.evalSeg s1 a) := ⟨by linarith, by linarith⟩
      obtain ⟨c, hc, hc0⟩ := intermediate_value_Icc hba hcont.continuousOn h0
      exact hne c ⟨hb.1.trans_le hc.1, hc.2.trans_lt ha.2⟩ (by linarith)
  exact ⟨hno_flip t (sd.stripMid i) ⟨ht1, ht2⟩ hmid,
         hno_flip (sd.stripMid i) t hmid ⟨ht1, ht2⟩⟩

lemma evalSeg_le_on_Icc_of_stripMid {i : Fin (sd.n + 1)} {s1 s2 : sd.Seg}
    (hs1 : s1 ∈ sd.Cross i) (hs2 : s2 ∈ sd.Cross i)
    (hmid : sd.evalSeg s1 (sd.stripMid i) < sd.evalSeg s2 (sd.stripMid i))
    {t : ℝ} (ht1 : sd.X i.castSucc ≤ t) (ht2 : t ≤ sd.X i.succ) :
    sd.evalSeg s1 t ≤ sd.evalSeg s2 t := by
  by_contra hgt
  push Not at hgt
  have hcont : Continuous (fun u => sd.evalSeg s2 u - sd.evalSeg s1 u) :=
    (sd.evalSeg_continuous s2).sub (sd.evalSeg_continuous s1)
  have hm := sd.stripMid_mem_Ioo i
  have hopen : {u | sd.evalSeg s2 u - sd.evalSeg s1 u < 0} ∈ nhds t :=
    (isOpen_lt hcont continuous_const).mem_nhds (show sd.evalSeg s2 t - sd.evalSeg s1 t < 0 by linarith)
  obtain ⟨ε, hε_pos, hε_ball⟩ := Metric.mem_nhds_iff.mp hopen
  have hlen_pos : 0 < sd.X i.succ - sd.X i.castSucc :=
    sub_pos.mpr (sd.X_strictMono Fin.castSucc_lt_succ)
  let δ := min (ε / 2) ((sd.X i.succ - sd.X i.castSucc) / 4)
  have hδ_pos : 0 < δ := lt_min (by linarith) (by linarith)
  have hδ1 : δ ≤ ε / 2 := min_le_left _ _
  have hδ2 : δ ≤ (sd.X i.succ - sd.X i.castSucc) / 4 := min_le_right _ _
  -- Pick u ∈ (X i, X (i+1)) within δ of t
  let u := if t ≤ sd.stripMid i then t + δ else t - δ
  have hu_Ioo : sd.X i.castSucc < u ∧ u < sd.X i.succ := by
    unfold u stripMid at *
    split_ifs with hle
    · exact ⟨by linarith, by linarith⟩
    · exact ⟨by linarith, by linarith⟩
  have hu_ball : u ∈ Metric.ball t ε := by
    rw [Metric.mem_ball, Real.dist_eq]
    unfold u; split_ifs
    · rw [show t + δ - t = δ by ring, abs_of_pos hδ_pos]; linarith
    · rw [show t - δ - t = -δ by ring, abs_neg, abs_of_pos hδ_pos]; linarith
  have hu_neg : sd.evalSeg s2 u - sd.evalSeg s1 u < 0 := hε_ball hu_ball
  have hu_pos := (sd.evalSeg_lt_iff_stripMid hs1 hs2 hu_Ioo.1 hu_Ioo.2).mpr hmid
  linarith

-- General gap-point & filter-rank helpers on finite sets of reals
lemma exists_gap_point (A : Finset ℝ) {a b : ℝ} (hab : a < b)
    (hA : ∀ q ∈ A, a < q ∧ q < b) (r : Fin (A.card + 1)) :
    ∃ y : ℝ, a < y ∧ y < b ∧ (∀ q ∈ A, q ≠ y) ∧ (A.filter (· < y)).card = r.1 := by
  by_cases h0 : A.card = 0
  · have hA_emp : A = ∅ := Finset.card_eq_zero.mp h0
    have hr0 : r.1 = 0 := by omega
    refine ⟨(a + b) / 2, by linarith, by linarith, by simp [hA_emp], by simp [hA_emp, hr0]⟩
  let e : Fin A.card ↪o ℝ := A.orderEmbOfFin rfl
  have he_mem : ∀ j : Fin A.card, e j ∈ A := fun j => Finset.orderEmbOfFin_mem A rfl j
  have hrange : ∀ q ∈ A, ∃ j : Fin A.card, e j = q := by
    intro q hq
    have : q ∈ Set.range e := by rw [Finset.range_orderEmbOfFin]; exact hq
    exact this
  let lo : ℝ := if h : r.1 = 0 then a else e ⟨r.1 - 1, by omega⟩
  let hi : ℝ := if h : r.1 = A.card then b else e ⟨r.1, by omega⟩
  have hlo_lt_hi : lo < hi := by
    unfold lo hi
    split_ifs with h1 h2
    · exact hab
    · exact (hA _ (he_mem _)).1
    · exact (hA _ (he_mem _)).2
    · exact e.strictMono (Fin.mk_lt_mk.mpr (by omega))
  have ha_le_lo : a ≤ lo := by
    unfold lo; split_ifs; exact le_rfl; exact (hA _ (he_mem _)).1.le
  have hi_le_b : hi ≤ b := by
    unfold hi; split_ifs; exact le_rfl; exact (hA _ (he_mem _)).2.le
  let y := (lo + hi) / 2
  have hlo_y : lo < y := by unfold y; linarith
  have hy_hi : y < hi := by unfold y; linarith
  have hlt_iff : ∀ j : Fin A.card, e j < y ↔ j.1 < r.1 := by
    intro j
    constructor
    · intro hlt
      by_contra hge
      have hge' : r.1 ≤ j.1 := by omega
      have hne_last : r.1 ≠ A.card := by omega
      have hhi_eq : hi = e ⟨r.1, by omega⟩ := dif_neg hne_last
      have hle : hi ≤ e j := hhi_eq ▸ e.monotone (Fin.mk_le_mk.mpr hge')
      linarith
    · intro hlt
      have hr_ne0 : r.1 ≠ 0 := by omega
      have hlo_eq : lo = e ⟨r.1 - 1, by omega⟩ := dif_neg hr_ne0
      have hle : e j ≤ lo := hlo_eq ▸ e.monotone (Fin.mk_le_mk.mpr (by omega))
      linarith
  refine ⟨y, by linarith, by linarith, ?_, ?_⟩
  · intro q hq hqy
    obtain ⟨j, rfl⟩ := hrange q hq
    by_cases hlt : j.1 < r.1
    · linarith [(hlt_iff j).mpr hlt]
    · have hne_last : r.1 ≠ A.card := by omega
      have hhi_eq : hi = e ⟨r.1, by omega⟩ := dif_neg hne_last
      have hle : hi ≤ e j := hhi_eq ▸ e.monotone (Fin.mk_le_mk.mpr (by omega))
      linarith
  · have hfilt_eq : A.filter (· < y) =
        (Finset.univ.filter fun j : Fin A.card => j.1 < r.1).image e := by
      ext q
      simp only [Finset.mem_filter, Finset.mem_image, Finset.mem_univ, true_and]
      constructor
      · rintro ⟨hqA, hqy⟩
        obtain ⟨j, rfl⟩ := hrange q hqA
        exact ⟨j, (hlt_iff j).mp hqy, rfl⟩
      · rintro ⟨j, hj, rfl⟩
        exact ⟨he_mem j, (hlt_iff j).mpr hj⟩
    rw [hfilt_eq, Finset.card_image_of_injective _ e.injective]
    have hcard_fin : (Finset.univ.filter fun j : Fin A.card => j.1 < r.1).card = r.1 := by
      let emb : Fin r.1 → Fin A.card := fun j => ⟨j.1, by omega⟩
      have hbij : (Finset.univ.filter fun j : Fin A.card => j.1 < r.1) =
          (Finset.univ : Finset (Fin r.1)).image emb := by
        ext ⟨j, hj⟩
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image, emb]
        constructor
        · intro hlt; exact ⟨⟨j, hlt⟩, rfl⟩
        · rintro ⟨⟨m, hm⟩, hm_eq⟩
          have : m = j := congrArg Fin.val hm_eq
          omega
      have hemb_inj : Function.Injective emb :=
        fun a b h => Fin.ext (congrArg (Fin.val (n := A.card)) h)
      rw [hbij, Finset.card_image_of_injective Finset.univ hemb_inj]
      simp
    exact hcard_fin

lemma filter_lt_eq_of_card_eq {A : Finset ℝ} {y1 y2 : ℝ}
    (h1 : ∀ q ∈ A, q ≠ y1) (h2 : ∀ q ∈ A, q ≠ y2)
    (hcard : (A.filter (· < y1)).card = (A.filter (· < y2)).card) :
    ∀ q ∈ A, q < y1 ↔ q < y2 := by
  have hsub : ∀ {u v : ℝ}, u ≤ v → (A.filter (· < u)).card = (A.filter (· < v)).card →
      A.filter (· < u) = A.filter (· < v) := by
    intro u v huv hc
    exact Finset.eq_of_subset_of_card_le
      (fun q hq => Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hq).1,
        (Finset.mem_filter.mp hq).2.trans_le huv⟩) hc.ge
  have heq : A.filter (· < y1) = A.filter (· < y2) := by
    rcases le_total y1 y2 with h | h
    · exact hsub h hcard
    · exact (hsub h hcard.symm).symm
  intro q hq
  have := Finset.ext_iff.mp heq q
  simpa [hq] using this

-- Vertical-line obstacle set Q k
noncomputable def Q (k : Fin sd.n) : Finset ℝ :=
  insert (sd.yCoord k) ((sd.Pass k).image fun s => sd.evalSeg s (sd.xCoord k))

lemma card_Q (k : Fin sd.n) : (sd.Q k).card = (sd.Pass k).card + 1 := by
  unfold Q
  have hnot : sd.yCoord k ∉ (sd.Pass k).image (fun s => sd.evalSeg s (sd.xCoord k)) := by
    intro hmem
    obtain ⟨s, hs, heq⟩ := Finset.mem_image.mp hmem
    simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs
    exact sd.vertex_not_in_open_seg s k (Fin.mk_lt_mk.mpr hs.1) (Fin.mk_lt_mk.mpr hs.2) heq
  have hinj : Set.InjOn (fun s => sd.evalSeg s (sd.xCoord k)) (sd.Pass k) := by
    intro s1 hs1 s2 hs2 heq
    by_contra hne
    simp only [Finset.mem_coe, Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs1 hs2
    exact sd.seg_inter_ne_of_strict_interior hne
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs1.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs1.2))
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs2.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs2.2))
      heq
  rw [Finset.card_insert_of_notMem hnot, Finset.card_image_of_injOn hinj]

lemma Q_bounds (k : Fin sd.n) : ∀ q ∈ sd.Q k, sd.yMin < q ∧ q < sd.yMax := by
  intro q hq
  rcases Finset.mem_insert.mp hq with rfl | hmem
  · exact sd.yCoord_bounds k
  · obtain ⟨s, hs, rfl⟩ := Finset.mem_image.mp hmem
    simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs
    exact sd.evalSeg_bounds s
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.1)).le
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.2)).le

-- Trapezoid and Gluing indices
noncomputable abbrev TrapIdx := Σ i : Fin (sd.n + 1), Fin ((sd.Cross i).card + 1)
noncomputable abbrev GlueIdx := Σ k : Fin sd.n, Fin ((sd.Pass k).card + 2)

noncomputable instance : Fintype sd.TrapIdx := inferInstance
noncomputable instance : Fintype sd.GlueIdx := inferInstance

noncomputable def glueY (g : sd.GlueIdx) : ℝ :=
  (exists_gap_point (sd.Q g.1) sd.yMin_lt_yMax (sd.Q_bounds g.1)
    ⟨g.2.1, by rw [sd.card_Q]; exact g.2.2⟩).choose

lemma glueY_spec (g : sd.GlueIdx) :
    sd.yMin < sd.glueY g ∧ sd.glueY g < sd.yMax ∧
    (∀ q ∈ sd.Q g.1, q ≠ sd.glueY g) ∧
    ((sd.Q g.1).filter (· < sd.glueY g)).card = g.2.1 :=
  (exists_gap_point (sd.Q g.1) sd.yMin_lt_yMax (sd.Q_bounds g.1)
    ⟨g.2.1, by rw [sd.card_Q]; exact g.2.2⟩).choose_spec

noncomputable def leftTrap (g : sd.GlueIdx) : sd.TrapIdx :=
  ⟨g.1.castSucc,
   ⟨((sd.Cross g.1.castSucc).filter fun s => sd.evalSeg s (sd.xCoord g.1) < sd.glueY g).card,
    Nat.lt_succ_of_le (Finset.card_filter_le _ _)⟩⟩

noncomputable def rightTrap (g : sd.GlueIdx) : sd.TrapIdx :=
  ⟨g.1.succ,
   ⟨((sd.Cross g.1.succ).filter fun s => sd.evalSeg s (sd.xCoord g.1) < sd.glueY g).card,
    Nat.lt_succ_of_le (Finset.card_filter_le _ _)⟩⟩

noncomputable abbrev Face := mgComp sd.leftTrap sd.rightTrap Finset.univ

noncomputable def compOf (τ : sd.TrapIdx) : sd.Face :=
  Quotient.mk (mgSetoid sd.leftTrap sd.rightTrap Finset.univ) τ

-- Top and bottom gluing endpoints
lemma leftTrap_bot (k : Fin sd.n) :
    sd.leftTrap ⟨k, ⟨0, by omega⟩⟩ = ⟨k.castSucc, ⟨0, by omega⟩⟩ := by
  have hspec := sd.glueY_spec ⟨k, ⟨0, by omega⟩⟩
  have hQ0 : ∀ q ∈ sd.Q k, ¬ (q < sd.glueY ⟨k, ⟨0, by omega⟩⟩) := by
    intro q hq hlt
    have hmem : q ∈ (sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩) :=
      Finset.mem_filter.mpr ⟨hq, hlt⟩
    have hpos : 0 < ((sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩)).card :=
      Finset.card_pos.mpr ⟨q, hmem⟩
    have hcard0 : ((sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩)).card = 0 := hspec.2.2.2
    omega
  refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
  simp only [leftTrap, Finset.card_eq_zero, Finset.filter_eq_empty_iff]
  intro s hs
  have hmemQ : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k := by
    rw [sd.Cross_castSucc_eq] at hs
    rcases Finset.mem_union.mp hs with hsP | hsL
    · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hsP, rfl⟩)
    · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsL
      rw [← hsL, sd.evalSeg_right, hsL]
      exact Finset.mem_insert_self _ _
  exact hQ0 _ hmemQ

lemma rightTrap_bot (k : Fin sd.n) :
    sd.rightTrap ⟨k, ⟨0, by omega⟩⟩ = ⟨k.succ, ⟨0, by omega⟩⟩ := by
  have hspec := sd.glueY_spec ⟨k, ⟨0, by omega⟩⟩
  have hQ0 : ∀ q ∈ sd.Q k, ¬ (q < sd.glueY ⟨k, ⟨0, by omega⟩⟩) := by
    intro q hq hlt
    have hmem : q ∈ (sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩) :=
      Finset.mem_filter.mpr ⟨hq, hlt⟩
    have hpos : 0 < ((sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩)).card :=
      Finset.card_pos.mpr ⟨q, hmem⟩
    have hcard0 : ((sd.Q k).filter (· < sd.glueY ⟨k, ⟨0, by omega⟩⟩)).card = 0 := hspec.2.2.2
    omega
  refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
  simp only [rightTrap, Finset.card_eq_zero, Finset.filter_eq_empty_iff]
  intro s hs
  have hmemQ : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k := by
    rw [sd.Cross_succ_eq] at hs
    rcases Finset.mem_union.mp hs with hsP | hsR
    · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hsP, rfl⟩)
    · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsR
      rw [← hsR, sd.evalSeg_left, hsR]
      exact Finset.mem_insert_self _ _
  exact hQ0 _ hmemQ

lemma leftTrap_top (k : Fin sd.n) :
    sd.leftTrap ⟨k, Fin.last _⟩ = ⟨k.castSucc, Fin.last _⟩ := by
  have hspec := sd.glueY_spec ⟨k, Fin.last _⟩
  have hQall : (sd.Q k).filter (· < sd.glueY ⟨k, Fin.last _⟩) = sd.Q k := by
    apply Finset.eq_of_subset_of_card_le (Finset.filter_subset _ _)
    rw [hspec.2.2.2, sd.card_Q]; rfl
  have hQlt : ∀ q ∈ sd.Q k, q < sd.glueY ⟨k, Fin.last _⟩ := by
    intro q hq
    rw [← hQall] at hq
    exact (Finset.mem_filter.mp hq).2
  refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
  simp only [leftTrap, Fin.val_last]
  have hfilt : (sd.Cross k.castSucc).filter
      (fun s => sd.evalSeg s (sd.xCoord k) < sd.glueY ⟨k, Fin.last _⟩) = sd.Cross k.castSucc := by
    rw [Finset.filter_eq_self]
    intro s hs
    have hmemQ : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k := by
      rw [sd.Cross_castSucc_eq] at hs
      rcases Finset.mem_union.mp hs with hsP | hsL
      · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hsP, rfl⟩)
      · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsL
        rw [← hsL, sd.evalSeg_right, hsL]
        exact Finset.mem_insert_self _ _
    exact hQlt _ hmemQ
  rw [hfilt]

lemma rightTrap_top (k : Fin sd.n) :
    sd.rightTrap ⟨k, Fin.last _⟩ = ⟨k.succ, Fin.last _⟩ := by
  have hspec := sd.glueY_spec ⟨k, Fin.last _⟩
  have hQall : (sd.Q k).filter (· < sd.glueY ⟨k, Fin.last _⟩) = sd.Q k := by
    apply Finset.eq_of_subset_of_card_le (Finset.filter_subset _ _)
    rw [hspec.2.2.2, sd.card_Q]; rfl
  have hQlt : ∀ q ∈ sd.Q k, q < sd.glueY ⟨k, Fin.last _⟩ := by
    intro q hq
    rw [← hQall] at hq
    exact (Finset.mem_filter.mp hq).2
  refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
  simp only [rightTrap, Fin.val_last]
  have hfilt : (sd.Cross k.succ).filter
      (fun s => sd.evalSeg s (sd.xCoord k) < sd.glueY ⟨k, Fin.last _⟩) = sd.Cross k.succ := by
    rw [Finset.filter_eq_self]
    intro s hs
    have hmemQ : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k := by
      rw [sd.Cross_succ_eq] at hs
      rcases Finset.mem_union.mp hs with hsP | hsR
      · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hsP, rfl⟩)
      · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsR
        rw [← hsR, sd.evalSeg_left, hsR]
        exact Finset.mem_insert_self _ _
    exact hQlt _ hmemQ
  rw [hfilt]

/-- The Sweep-Line Euler Inequality: `2 + |E| ≤ |Face| + |W|`! -/
theorem euler_inequality :
    2 + Fintype.card H.edgeSet ≤ Fintype.card sd.Face + Fintype.card W := by
  let g0 : sd.GlueIdx := ⟨⟨0, sd.n_pos⟩, ⟨0, by omega⟩⟩
  let S : Finset sd.GlueIdx := Finset.univ.erase g0
  -- Top path from strip 0 to strip n using top edges (none equal to g0 since Fin.last ≠ 0!)
  have htop_reach : ∀ m : ℕ, (hm : m ≤ sd.n) →
      mgReach sd.leftTrap sd.rightTrap S
        ⟨0, Fin.last _⟩ ⟨⟨m, by omega⟩, Fin.last _⟩ := by
    intro m
    induction m with
    | zero => intro _; exact Relation.ReflTransGen.refl
    | succ m ih =>
      intro hm
      let k : Fin sd.n := ⟨m, by omega⟩
      let gk : sd.GlueIdx := ⟨k, Fin.last _⟩
      have hgk_ne : gk ≠ g0 := by
        intro h
        have h2 : (Fin.last ((sd.Pass k).card + 1)).1 = 0 := by
          have := congrArg (fun x : sd.GlueIdx => x.2.1) h
          exact this
        simp at h2
      have hstep : mgStep sd.leftTrap sd.rightTrap S
          ⟨k.castSucc, Fin.last _⟩ ⟨k.succ, Fin.last _⟩ := by
        refine ⟨gk, Finset.mem_erase.mpr ⟨hgk_ne, Finset.mem_univ _⟩, Or.inl ?_⟩
        exact ⟨sd.leftTrap_top k, sd.rightTrap_top k⟩
      exact Relation.ReflTransGen.tail (ih (by omega)) hstep
  -- Bottom path from strip 1 to strip n using bottom edges at k ≥ 1 (none equal to g0 since k ≠ 0!)
  have hbot_reach : ∀ m : ℕ, (hm1 : 1 ≤ m) → (hm : m ≤ sd.n) →
      mgReach sd.leftTrap sd.rightTrap S
        ⟨⟨1, by have := sd.n_pos; omega⟩, ⟨0, by omega⟩⟩ ⟨⟨m, by omega⟩, ⟨0, by omega⟩⟩ := by
    intro m
    induction m with
    | zero => intro h; omega
    | succ m ih =>
      intro hm1 hm
      by_cases hm0 : m = 0
      · subst hm0; exact Relation.ReflTransGen.refl
      · let k : Fin sd.n := ⟨m, by omega⟩
        let gk : sd.GlueIdx := ⟨k, ⟨0, by omega⟩⟩
        have hgk_ne : gk ≠ g0 := by
          intro h
          have : k.1 = 0 := congrArg (fun x : sd.GlueIdx => x.1.1) h
          exact hm0 this
        have hstep : mgStep sd.leftTrap sd.rightTrap S
            ⟨k.castSucc, ⟨0, by omega⟩⟩ ⟨k.succ, ⟨0, by omega⟩⟩ := by
          refine ⟨gk, Finset.mem_erase.mpr ⟨hgk_ne, Finset.mem_univ _⟩, Or.inl ?_⟩
          exact ⟨sd.leftTrap_bot k, sd.rightTrap_bot k⟩
        exact Relation.ReflTransGen.tail (ih (by omega) (by omega)) hstep
  have h0_eq : (⟨(0 : Fin (sd.n + 1)), ⟨0, by omega⟩⟩ : sd.TrapIdx) =
      ⟨0, Fin.last _⟩ :=
    Sigma.ext rfl (heq_of_eq (Fin.ext (by simp [sd.Cross_zero])))
  have hn_eq : (⟨Fin.last sd.n, ⟨0, by omega⟩⟩ : sd.TrapIdx) =
      ⟨Fin.last sd.n, Fin.last _⟩ :=
    Sigma.ext rfl (heq_of_eq (Fin.ext (by simp [sd.Cross_last])))
  have hred : mgReach sd.leftTrap sd.rightTrap S (sd.leftTrap g0) (sd.rightTrap g0) := by
    rw [sd.leftTrap_bot, sd.rightTrap_bot]
    have hL : (⟨(⟨0, sd.n_pos⟩ : Fin sd.n).castSucc, ⟨0, by omega⟩⟩ : sd.TrapIdx) =
        ⟨0, Fin.last _⟩ := h0_eq
    have hR : (⟨(⟨0, sd.n_pos⟩ : Fin sd.n).succ, ⟨0, by omega⟩⟩ : sd.TrapIdx) =
        ⟨⟨1, by have := sd.n_pos; omega⟩, ⟨0, by omega⟩⟩ := rfl
    rw [hL, hR]
    have h1 := htop_reach sd.n le_rfl
    have h2 := mgReach_symm sd.leftTrap sd.rightTrap S (hbot_reach sd.n (by have := sd.n_pos; omega) le_rfl)
    have hmid : (⟨⟨sd.n, by omega⟩, Fin.last _⟩ : sd.TrapIdx) =
        ⟨⟨sd.n, by omega⟩, ⟨0, by omega⟩⟩ := hn_eq.symm
    exact Relation.ReflTransGen.trans h1 (hmid ▸ h2)
  have hmg := mg_card_add_one_le_of_redundant sd.leftTrap sd.rightTrap Finset.univ
    (Finset.mem_univ g0) hred
  -- Compute Fintype.card TrapIdx and Fintype.card GlueIdx
  have hcard_T : Fintype.card sd.TrapIdx =
      1 + ∑ k : Fin sd.n, ((sd.Pass k).card + (sd.RightSeg k).card + 1) := by
    simp only [TrapIdx, Fintype.card_sigma, Fintype.card_fin]
    rw [Fin.sum_univ_succ]
    simp only [sd.Cross_zero, Finset.card_empty, zero_add]
    congr 1
    apply Finset.sum_congr rfl
    intro k _
    rw [sd.Cross_succ_eq, Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k)]
  have hcard_G : Fintype.card sd.GlueIdx =
      ∑ k : Fin sd.n, ((sd.Pass k).card + 2) := by
    simp only [GlueIdx, Fintype.card_sigma, Fintype.card_fin]
  have hsum_T : ∑ k : Fin sd.n, ((sd.Pass k).card + (sd.RightSeg k).card + 1) =
      (∑ k : Fin sd.n, (sd.Pass k).card) + Fintype.card sd.Seg + sd.n := by
    simp_rw [Finset.sum_add_distrib, sd.sum_card_RightSeg, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, smul_eq_mul, mul_one]
  have hsum_G : ∑ k : Fin sd.n, ((sd.Pass k).card + 2) =
      (∑ k : Fin sd.n, (sd.Pass k).card) + 2 * sd.n := by
    simp_rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, smul_eq_mul]
    ring
  have hsegW := sd.card_seg_add_W
  have huniv_card : (Finset.univ : Finset sd.GlueIdx).card = Fintype.card sd.GlueIdx := Finset.card_univ
  change 2 + Fintype.card H.edgeSet ≤ Fintype.card (mgComp sd.leftTrap sd.rightTrap Finset.univ) + Fintype.card W
  omega

end SweepData

end PC004484Sweep

namespace PC004484Sweep

open PC004484Poly
open scoped Sym2 Classical

namespace SweepData

variable {W : Type*} [Fintype W] [DecidableEq W] {H : SimpleGraph W} (sd : SweepData H)

/-! ### Section 4a: Filter helpers, Above/Below Trapezoids, and Face Constancy -/

private lemma filter_lt_eq_of_mem_card {A : Finset ℝ} {q0 y : ℝ}
    (hq0 : q0 ∈ A) (hy : ∀ q ∈ A, q ≠ y)
    (hcard : (A.filter (· < y)).card = (A.filter (· < q0)).card) :
    ∀ q ∈ A, q < y ↔ q < q0 := by
  have hy_le : y ≤ q0 := by
    by_contra hgt
    push Not at hgt
    have hsub : insert q0 (A.filter (· < q0)) ⊆ A.filter (· < y) := by
      intro q hq
      rcases Finset.mem_insert.mp hq with rfl | hq'
      · exact Finset.mem_filter.mpr ⟨hq0, hgt⟩
      · exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hq').1,
          (Finset.mem_filter.mp hq').2.trans hgt⟩
    have hnot : q0 ∉ A.filter (· < q0) := by simp
    have hle := Finset.card_le_card hsub
    rw [Finset.card_insert_of_notMem hnot] at hle
    omega
  have heq : A.filter (· < y) = A.filter (· < q0) :=
    Finset.eq_of_subset_of_card_le
      (fun q hq => Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hq).1,
        (Finset.mem_filter.mp hq).2.trans_le hy_le⟩) hcard.ge
  intro q hq
  have := Finset.ext_iff.mp heq q
  simpa [hq] using this

private lemma filter_lt_eq_succ_of_mem_card {A : Finset ℝ} {q0 y : ℝ}
    (hq0 : q0 ∈ A) (hy : ∀ q ∈ A, q ≠ y)
    (hcard : (A.filter (· < y)).card = (A.filter (· < q0)).card + 1) :
    ∀ q ∈ A, q < y ↔ q ≤ q0 := by
  have hle_set : A.filter (· ≤ q0) = insert q0 (A.filter (· < q0)) := by
    ext q
    simp only [Finset.mem_filter, Finset.mem_insert]
    constructor
    · rintro ⟨hqA, hle⟩
      rcases eq_or_lt_of_le hle with rfl | hlt
      · exact Or.inl rfl
      · exact Or.inr ⟨hqA, hlt⟩
    · rintro (rfl | ⟨hqA, hlt⟩)
      · exact ⟨hq0, le_rfl⟩
      · exact ⟨hqA, hlt.le⟩
  have hle_card : (A.filter (· ≤ q0)).card = (A.filter (· < q0)).card + 1 := by
    rw [hle_set, Finset.card_insert_of_notMem (by simp)]
  have hq0_lt : q0 < y := by
    by_contra hle
    push Not at hle
    have hlt : y < q0 := lt_of_le_of_ne hle (hy q0 hq0).symm
    have hsub : A.filter (· < y) ⊆ A.filter (· < q0) := fun q hq =>
      Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hq).1, (Finset.mem_filter.mp hq).2.trans hlt⟩
    have := Finset.card_le_card hsub
    omega
  have heq : A.filter (· ≤ q0) = A.filter (· < y) :=
    Finset.eq_of_subset_of_card_le
      (fun q hq => Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hq).1,
        (Finset.mem_filter.mp hq).2.trans_lt hq0_lt⟩) (by omega)
  intro q hq
  have := Finset.ext_iff.mp heq q
  simpa [hq] using this.symm

lemma compOf_leftTrap_eq_rightTrap (g : sd.GlueIdx) :
    sd.compOf (sd.leftTrap g) = sd.compOf (sd.rightTrap g) :=
  Quotient.sound (Relation.ReflTransGen.single ⟨g, Finset.mem_univ _, Or.inl ⟨rfl, rfl⟩⟩)

noncomputable def segRank (i : Fin (sd.n + 1)) (s : sd.Seg) : ℕ :=
  ((sd.Cross i).filter fun t => sd.evalSeg t (sd.stripMid i) < sd.evalSeg s (sd.stripMid i)).card

lemma segRank_lt {i : Fin (sd.n + 1)} {s : sd.Seg} (hs : s ∈ sd.Cross i) :
    sd.segRank i s < (sd.Cross i).card := by
  have hsub : (sd.Cross i).filter
      (fun t => sd.evalSeg t (sd.stripMid i) < sd.evalSeg s (sd.stripMid i)) ⊆
      (sd.Cross i).erase s := by
    intro t ht
    obtain ⟨htC, hlt⟩ := Finset.mem_filter.mp ht
    exact Finset.mem_erase.mpr ⟨fun heq => by subst heq; exact lt_irrefl _ hlt, htC⟩
  have hle := Finset.card_le_card hsub
  have her := Finset.card_erase_add_one hs
  unfold segRank
  omega

noncomputable def belowTrap (i : Fin (sd.n + 1)) (s : sd.Seg) (hs : s ∈ sd.Cross i) : sd.TrapIdx :=
  ⟨i, ⟨sd.segRank i s, by have := sd.segRank_lt hs; omega⟩⟩

noncomputable def aboveTrap (i : Fin (sd.n + 1)) (s : sd.Seg) (hs : s ∈ sd.Cross i) : sd.TrapIdx :=
  ⟨i, ⟨sd.segRank i s + 1, by have := sd.segRank_lt hs; omega⟩⟩

lemma evalSeg_ne_at_pass {k : Fin sd.n} {s t : sd.Seg} (hs : s ∈ sd.Pass k)
    (ht : t ∈ sd.Cross k.castSucc ∨ t ∈ sd.Cross k.succ) (hne : t ≠ s) :
    sd.evalSeg t (sd.xCoord k) ≠ sd.evalSeg s (sd.xCoord k) := by
  simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs
  rcases ht with htL | htR
  · rw [sd.Cross_castSucc_eq] at htL
    rcases Finset.mem_union.mp htL with htP | htEnd
    · simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP
      exact sd.seg_inter_ne_of_strict_interior hne
        (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr htP.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr htP.2))
        (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.2))
    · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htEnd
      rw [← htEnd, sd.evalSeg_right, htEnd]
      exact (sd.vertex_not_in_open_seg s k (Fin.mk_lt_mk.mpr hs.1) (Fin.mk_lt_mk.mpr hs.2)).symm
  · rw [sd.Cross_succ_eq] at htR
    rcases Finset.mem_union.mp htR with htP | htEnd
    · simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP
      exact sd.seg_inter_ne_of_strict_interior hne
        (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr htP.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr htP.2))
        (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs.2))
    · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htEnd
      rw [← htEnd, sd.evalSeg_left, htEnd]
      exact (sd.vertex_not_in_open_seg s k (Fin.mk_lt_mk.mpr hs.1) (Fin.mk_lt_mk.mpr hs.2)).symm

lemma evalSeg_lt_at_pass_iff_left {k : Fin sd.n} {s t : sd.Seg}
    (hs : s ∈ sd.Pass k) (ht : t ∈ sd.Cross k.castSucc) :
    sd.evalSeg t (sd.xCoord k) < sd.evalSeg s (sd.xCoord k) ↔
      sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s (sd.stripMid k.castSucc) := by
  have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hs
  by_cases hts : t = s
  · subst hts; simp
  have hne_k := sd.evalSeg_ne_at_pass hs (Or.inl ht) hts
  have hx_eq : sd.X k.castSucc.succ = sd.xCoord k := sd.X_vertex k
  have hle_X : sd.X k.castSucc.castSucc ≤ sd.xCoord k := by
    rw [← hx_eq]; exact (sd.X_strictMono Fin.castSucc_lt_succ).le
  constructor
  · intro hlt
    by_contra hge
    push Not at hge
    have hgt : sd.evalSeg s (sd.stripMid k.castSucc) < sd.evalSeg t (sd.stripMid k.castSucc) := by
      have hm := sd.stripMid_mem_Ioo k.castSucc
      have hb1 := sd.cross_x_bounds hsC
      have hb2 := sd.cross_x_bounds ht
      exact lt_of_le_of_ne hge (sd.seg_inter_ne_of_strict_interior (Ne.symm hts)
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2))
    have hle' := sd.evalSeg_le_on_Icc_of_stripMid hsC ht hgt hle_X hx_eq.ge
    linarith
  · intro hlt
    have hle' := sd.evalSeg_le_on_Icc_of_stripMid ht hsC hlt hle_X hx_eq.ge
    exact lt_of_le_of_ne hle' hne_k

lemma evalSeg_lt_at_pass_iff_right {k : Fin sd.n} {s t : sd.Seg}
    (hs : s ∈ sd.Pass k) (ht : t ∈ sd.Cross k.succ) :
    sd.evalSeg t (sd.xCoord k) < sd.evalSeg s (sd.xCoord k) ↔
      sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s (sd.stripMid k.succ) := by
  have hsC : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hs
  by_cases hts : t = s
  · subst hts; simp
  have hne_k := sd.evalSeg_ne_at_pass hs (Or.inr ht) hts
  have hx_eq : sd.X k.succ.castSucc = sd.xCoord k := sd.X_vertex k
  have hle_X : sd.xCoord k ≤ sd.X k.succ.succ := by
    rw [← hx_eq]; exact (sd.X_strictMono Fin.castSucc_lt_succ).le
  constructor
  · intro hlt
    by_contra hge
    push Not at hge
    have hgt : sd.evalSeg s (sd.stripMid k.succ) < sd.evalSeg t (sd.stripMid k.succ) := by
      have hm := sd.stripMid_mem_Ioo k.succ
      have hb1 := sd.cross_x_bounds hsC
      have hb2 := sd.cross_x_bounds ht
      exact lt_of_le_of_ne hge (sd.seg_inter_ne_of_strict_interior (Ne.symm hts)
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2))
    have hle' := sd.evalSeg_le_on_Icc_of_stripMid hsC ht hgt hx_eq.le hle_X
    linarith
  · intro hlt
    have hle' := sd.evalSeg_le_on_Icc_of_stripMid ht hsC hlt hx_eq.le hle_X
    exact lt_of_le_of_ne hle' hne_k

lemma evalSeg_mem_Q_of_cross_left {k : Fin sd.n} {t : sd.Seg} (ht : t ∈ sd.Cross k.castSucc) :
    sd.evalSeg t (sd.xCoord k) ∈ sd.Q k := by
  rw [sd.Cross_castSucc_eq] at ht
  rcases Finset.mem_union.mp ht with htP | htL
  · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨t, htP, rfl⟩)
  · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htL
    rw [← htL, sd.evalSeg_right, htL]; exact Finset.mem_insert_self _ _

lemma evalSeg_mem_Q_of_cross_right {k : Fin sd.n} {t : sd.Seg} (ht : t ∈ sd.Cross k.succ) :
    sd.evalSeg t (sd.xCoord k) ∈ sd.Q k := by
  rw [sd.Cross_succ_eq] at ht
  rcases Finset.mem_union.mp ht with htP | htR
  · exact Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨t, htP, rfl⟩)
  · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htR
    rw [← htR, sd.evalSeg_left, htR]; exact Finset.mem_insert_self _ _

-- Gluing indices just below and just above a passing segment s ∈ Pass k
lemma pass_glue_below_above {k : Fin sd.n} {s : sd.Seg} (hs : s ∈ sd.Pass k) :
    let hsL : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hs
    let hsR : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hs
    let r := ((sd.Q k).filter (· < sd.evalSeg s (sd.xCoord k))).card
    have hr : r < (sd.Pass k).card + 1 := by
      have hmem : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k :=
        Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hs, rfl⟩)
      have hsub : (sd.Q k).filter (· < sd.evalSeg s (sd.xCoord k)) ⊆ (sd.Q k).erase (sd.evalSeg s (sd.xCoord k)) := by
        intro q hq
        exact Finset.mem_erase.mpr ⟨(Finset.mem_filter.mp hq).2.ne, (Finset.mem_filter.mp hq).1⟩
      have hle := Finset.card_le_card hsub
      have her := Finset.card_erase_add_one hmem
      have hQ := sd.card_Q k
      omega
    sd.leftTrap ⟨k, ⟨r, by omega⟩⟩ = sd.belowTrap k.castSucc s hsL ∧
    sd.rightTrap ⟨k, ⟨r, by omega⟩⟩ = sd.belowTrap k.succ s hsR ∧
    sd.leftTrap ⟨k, ⟨r + 1, by omega⟩⟩ = sd.aboveTrap k.castSucc s hsL ∧
    sd.rightTrap ⟨k, ⟨r + 1, by omega⟩⟩ = sd.aboveTrap k.succ s hsR := by
  intro hsL hsR r hr
  have hq0 : sd.evalSeg s (sd.xCoord k) ∈ sd.Q k :=
    Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hs, rfl⟩)
  let gB : sd.GlueIdx := ⟨k, ⟨r, by omega⟩⟩
  let gA : sd.GlueIdx := ⟨k, ⟨r + 1, by omega⟩⟩
  have hspecB := sd.glueY_spec gB
  have hspecA := sd.glueY_spec gA
  have hiffB := filter_lt_eq_of_mem_card hq0 hspecB.2.2.1 hspecB.2.2.2
  have hiffA := filter_lt_eq_succ_of_mem_card hq0 hspecA.2.2.1 hspecA.2.2.2
  refine ⟨?_, ?_, ?_, ?_⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [leftTrap, belowTrap, segRank]
    congr 1
    ext t
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨ht, hlt⟩
      exact ⟨ht, (sd.evalSeg_lt_at_pass_iff_left hs ht).mp ((hiffB _ (sd.evalSeg_mem_Q_of_cross_left ht)).mp hlt)⟩
    · rintro ⟨ht, hlt⟩
      exact ⟨ht, (hiffB _ (sd.evalSeg_mem_Q_of_cross_left ht)).mpr ((sd.evalSeg_lt_at_pass_iff_left hs ht).mpr hlt)⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [rightTrap, belowTrap, segRank]
    congr 1
    ext t
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨ht, hlt⟩
      exact ⟨ht, (sd.evalSeg_lt_at_pass_iff_right hs ht).mp ((hiffB _ (sd.evalSeg_mem_Q_of_cross_right ht)).mp hlt)⟩
    · rintro ⟨ht, hlt⟩
      exact ⟨ht, (hiffB _ (sd.evalSeg_mem_Q_of_cross_right ht)).mpr ((sd.evalSeg_lt_at_pass_iff_right hs ht).mpr hlt)⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [leftTrap, aboveTrap, segRank]
    have hfilt : (sd.Cross k.castSucc).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY gA) =
        insert s ((sd.Cross k.castSucc).filter fun t =>
          sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s (sd.stripMid k.castSucc)) := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_insert]
      constructor
      · rintro ⟨ht, hlt⟩
        have hle := (hiffA _ (sd.evalSeg_mem_Q_of_cross_left ht)).mp hlt
        by_cases hts : t = s
        · exact Or.inl hts
        · exact Or.inr ⟨ht, (sd.evalSeg_lt_at_pass_iff_left hs ht).mp
            (lt_of_le_of_ne hle (sd.evalSeg_ne_at_pass hs (Or.inl ht) hts))⟩
      · rintro (rfl | ⟨ht, hlt⟩)
        · exact ⟨hsL, (hiffA _ hq0).mpr le_rfl⟩
        · exact ⟨ht, (hiffA _ (sd.evalSeg_mem_Q_of_cross_left ht)).mpr
            ((sd.evalSeg_lt_at_pass_iff_left hs ht).mpr hlt).le⟩
    rw [hfilt, Finset.card_insert_of_notMem (by simp)]
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [rightTrap, aboveTrap, segRank]
    have hfilt : (sd.Cross k.succ).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY gA) =
        insert s ((sd.Cross k.succ).filter fun t =>
          sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s (sd.stripMid k.succ)) := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_insert]
      constructor
      · rintro ⟨ht, hlt⟩
        have hle := (hiffA _ (sd.evalSeg_mem_Q_of_cross_right ht)).mp hlt
        by_cases hts : t = s
        · exact Or.inl hts
        · exact Or.inr ⟨ht, (sd.evalSeg_lt_at_pass_iff_right hs ht).mp
            (lt_of_le_of_ne hle (sd.evalSeg_ne_at_pass hs (Or.inr ht) hts))⟩
      · rintro (rfl | ⟨ht, hlt⟩)
        · exact ⟨hsR, (hiffA _ hq0).mpr le_rfl⟩
        · exact ⟨ht, (hiffA _ (sd.evalSeg_mem_Q_of_cross_right ht)).mpr
            ((sd.evalSeg_lt_at_pass_iff_right hs ht).mpr hlt).le⟩
    rw [hfilt, Finset.card_insert_of_notMem (by simp)]

lemma mem_Cross_succ_sLeft (s : sd.Seg) : s ∈ sd.Cross (sd.sLeft s).succ := by
  simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and, Fin.val_succ]
  have := sd.sLeft_lt_sRight s
  exact ⟨Nat.lt_succ_self _, Nat.succ_le_of_lt this⟩

noncomputable def faceBelow (s : sd.Seg) : sd.Face :=
  sd.compOf (sd.belowTrap (sd.sLeft s).succ s (sd.mem_Cross_succ_sLeft s))

noncomputable def faceAbove (s : sd.Seg) : sd.Face :=
  sd.compOf (sd.aboveTrap (sd.sLeft s).succ s (sd.mem_Cross_succ_sLeft s))

lemma belowTrap_congr {i1 i2 : Fin (sd.n + 1)} (hi : i1 = i2) {s : sd.Seg}
    (h1 : s ∈ sd.Cross i1) (h2 : s ∈ sd.Cross i2) :
    sd.belowTrap i1 s h1 = sd.belowTrap i2 s h2 := by subst hi; rfl

lemma aboveTrap_congr {i1 i2 : Fin (sd.n + 1)} (hi : i1 = i2) {s : sd.Seg}
    (h1 : s ∈ sd.Cross i1) (h2 : s ∈ sd.Cross i2) :
    sd.aboveTrap i1 s h1 = sd.aboveTrap i2 s h2 := by subst hi; rfl

lemma compOf_belowTrap_eq {i : Fin (sd.n + 1)} {s : sd.Seg} (hs : s ∈ sd.Cross i) :
    sd.compOf (sd.belowTrap i s hs) = sd.faceBelow s := by
  have hs' := hs
  simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and] at hs'
  have hstep : ∀ d : ℕ, (hd : (sd.sLeft s).1 + 1 + d ≤ (sd.sRight s).1) →
      sd.compOf (sd.belowTrap ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩ s
        (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, hd⟩)) =
      sd.faceBelow s := by
    intro d
    induction d with
    | zero =>
      intro _
      unfold faceBelow
      exact congrArg sd.compOf (sd.belowTrap_congr (Fin.ext (by simp)) _ _)
    | succ d ih =>
      intro hd
      let k : Fin sd.n := ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩
      have hsP : s ∈ sd.Pass k := by
        simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and, k]
        exact ⟨by omega, by omega⟩
      have hsL : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP
      have hsR : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hsP
      have hgl := sd.pass_glue_below_above hsP
      have heq_step : sd.compOf (sd.belowTrap k.castSucc s hsL) = sd.compOf (sd.belowTrap k.succ s hsR) := by
        rw [← hgl.1, ← hgl.2.1]
        exact sd.compOf_leftTrap_eq_rightTrap _
      have h1 := ih (by omega)
      have hc1 : sd.belowTrap ⟨(sd.sLeft s).1 + 1 + (d + 1), by have := (sd.sRight s).2; omega⟩ s
          (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, hd⟩) =
          sd.belowTrap k.succ s hsR := sd.belowTrap_congr (Fin.ext (by simp [k]; omega)) _ _
      have hc2 : sd.belowTrap k.castSucc s hsL =
          sd.belowTrap ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩ s
            (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, by omega⟩) :=
        sd.belowTrap_congr (Fin.ext (by simp [k])) _ _
      rw [hc1, ← heq_step, hc2, h1]
  have hfin : (⟨(sd.sLeft s).1 + 1 + (i.1 - ((sd.sLeft s).1 + 1)), by have := (sd.sRight s).2; omega⟩ :
      Fin (sd.n + 1)) = i := Fin.ext (by dsimp only; omega)
  have hmem : s ∈ sd.Cross ⟨(sd.sLeft s).1 + 1 + (i.1 - ((sd.sLeft s).1 + 1)),
      by have := (sd.sRight s).2; omega⟩ := by
    simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; omega
  rw [sd.belowTrap_congr hfin.symm hs hmem]
  exact hstep (i.1 - ((sd.sLeft s).1 + 1)) (by omega)

lemma compOf_aboveTrap_eq {i : Fin (sd.n + 1)} {s : sd.Seg} (hs : s ∈ sd.Cross i) :
    sd.compOf (sd.aboveTrap i s hs) = sd.faceAbove s := by
  have hs' := hs
  simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and] at hs'
  have hstep : ∀ d : ℕ, (hd : (sd.sLeft s).1 + 1 + d ≤ (sd.sRight s).1) →
      sd.compOf (sd.aboveTrap ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩ s
        (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, hd⟩)) =
      sd.faceAbove s := by
    intro d
    induction d with
    | zero =>
      intro _
      unfold faceAbove
      exact congrArg sd.compOf (sd.aboveTrap_congr (Fin.ext (by simp)) _ _)
    | succ d ih =>
      intro hd
      let k : Fin sd.n := ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩
      have hsP : s ∈ sd.Pass k := by
        simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and, k]
        exact ⟨by omega, by omega⟩
      have hsL : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP
      have hsR : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hsP
      have hgl := sd.pass_glue_below_above hsP
      have heq_step : sd.compOf (sd.aboveTrap k.castSucc s hsL) = sd.compOf (sd.aboveTrap k.succ s hsR) := by
        rw [← hgl.2.2.1, ← hgl.2.2.2]
        exact sd.compOf_leftTrap_eq_rightTrap _
      have h1 := ih (by omega)
      have hc1 : sd.aboveTrap ⟨(sd.sLeft s).1 + 1 + (d + 1), by have := (sd.sRight s).2; omega⟩ s
          (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, hd⟩) =
          sd.aboveTrap k.succ s hsR := sd.aboveTrap_congr (Fin.ext (by simp [k]; omega)) _ _
      have hc2 : sd.aboveTrap k.castSucc s hsL =
          sd.aboveTrap ⟨(sd.sLeft s).1 + 1 + d, by have := (sd.sRight s).2; omega⟩ s
            (by simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; exact ⟨by omega, by omega⟩) :=
        sd.aboveTrap_congr (Fin.ext (by simp [k])) _ _
      rw [hc1, ← heq_step, hc2, h1]
  have hfin : (⟨(sd.sLeft s).1 + 1 + (i.1 - ((sd.sLeft s).1 + 1)), by have := (sd.sRight s).2; omega⟩ :
      Fin (sd.n + 1)) = i := Fin.ext (by dsimp only; omega)
  have hmem : s ∈ sd.Cross ⟨(sd.sLeft s).1 + 1 + (i.1 - ((sd.sLeft s).1 + 1)),
      by have := (sd.sRight s).2; omega⟩ := by
    simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]; omega
  rw [sd.aboveTrap_congr hfin.symm hs hmem]
  exact hstep (i.1 - ((sd.sLeft s).1 + 1)) (by omega)

/-! ### Section 4b: Vertex gluing, degree-2 face-side invariance, and vertex-sector faces -/

noncomputable def pBelow (k : Fin sd.n) : ℕ :=
  ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k).card

lemma pBelow_le_pass (k : Fin sd.n) : sd.pBelow k ≤ (sd.Pass k).card :=
  Finset.card_filter_le _ _

lemma card_Q_filter_lt_yCoord (k : Fin sd.n) :
    ((sd.Q k).filter (· < sd.yCoord k)).card = sd.pBelow k := by
  have hinj : Set.InjOn (fun t => sd.evalSeg t (sd.xCoord k))
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k) := by
    intro s1 hs1 s2 hs2 heq
    by_contra hne
    have h1 := (Finset.mem_filter.mp hs1).1
    have h2 := (Finset.mem_filter.mp hs2).1
    simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at h1 h2
    exact sd.seg_inter_ne_of_strict_interior hne
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr h1.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr h1.2))
      (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr h2.1)) (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr h2.2))
      heq
  have heq : (sd.Q k).filter (· < sd.yCoord k) =
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k).image
        (fun t => sd.evalSeg t (sd.xCoord k)) := by
    ext q
    simp only [Q, Finset.mem_filter, Finset.mem_insert, Finset.mem_image]
    constructor
    · rintro ⟨rfl | ⟨t, htP, rfl⟩, hlt⟩
      · exact (lt_irrefl _ hlt).elim
      · exact ⟨t, ⟨htP, hlt⟩, rfl⟩
    · rintro ⟨t, ⟨htP, hlt⟩, rfl⟩
      exact ⟨Or.inr ⟨t, htP, rfl⟩, hlt⟩
  rw [heq, Finset.card_image_of_injOn hinj]
  rfl

noncomputable def gBotV (k : Fin sd.n) : sd.GlueIdx :=
  ⟨k, ⟨sd.pBelow k, by have := sd.pBelow_le_pass k; omega⟩⟩

noncomputable def gTopV (k : Fin sd.n) : sd.GlueIdx :=
  ⟨k, ⟨sd.pBelow k + 1, by have := sd.pBelow_le_pass k; omega⟩⟩

lemma vertex_glue_traps (k : Fin sd.n) :
    sd.leftTrap (sd.gBotV k) = ⟨k.castSucc, ⟨sd.pBelow k, by
      have h1 := sd.pBelow_le_pass k
      have h2 := congrArg Finset.card (sd.Cross_castSucc_eq k)
      have h3 := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k)
      omega⟩⟩ ∧
    sd.rightTrap (sd.gBotV k) = ⟨k.succ, ⟨sd.pBelow k, by
      have h1 := sd.pBelow_le_pass k
      have h2 := congrArg Finset.card (sd.Cross_succ_eq k)
      have h3 := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k)
      omega⟩⟩ ∧
    sd.leftTrap (sd.gTopV k) = ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, by
      have h1 := sd.pBelow_le_pass k
      have h2 := congrArg Finset.card (sd.Cross_castSucc_eq k)
      have h3 := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k)
      omega⟩⟩ ∧
    sd.rightTrap (sd.gTopV k) = ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, by
      have h1 := sd.pBelow_le_pass k
      have h2 := congrArg Finset.card (sd.Cross_succ_eq k)
      have h3 := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k)
      omega⟩⟩ := by
  have hyQ : sd.yCoord k ∈ sd.Q k := Finset.mem_insert_self _ _
  have hspecB := sd.glueY_spec (sd.gBotV k)
  have hspecT := sd.glueY_spec (sd.gTopV k)
  have hcardB : ((sd.Q k).filter (· < sd.glueY (sd.gBotV k))).card =
      ((sd.Q k).filter (· < sd.yCoord k)).card := by
    rw [sd.card_Q_filter_lt_yCoord]; exact hspecB.2.2.2
  have hcardT : ((sd.Q k).filter (· < sd.glueY (sd.gTopV k))).card =
      ((sd.Q k).filter (· < sd.yCoord k)).card + 1 := by
    rw [sd.card_Q_filter_lt_yCoord]; exact hspecT.2.2.2
  have hiffB := filter_lt_eq_of_mem_card hyQ hspecB.2.2.1 hcardB
  have hiffT := filter_lt_eq_succ_of_mem_card hyQ hspecT.2.2.1 hcardT
  refine ⟨?_, ?_, ?_, ?_⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [leftTrap, gBotV, pBelow]
    congr 1
    ext t
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨htC, hlt⟩
      have hlt_y := (hiffB _ (sd.evalSeg_mem_Q_of_cross_left htC)).mp hlt
      rw [sd.Cross_castSucc_eq] at htC
      rcases Finset.mem_union.mp htC with htP | htL
      · exact ⟨htP, hlt_y⟩
      · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htL
        rw [← htL, sd.evalSeg_right, htL] at hlt_y
        exact (lt_irrefl _ hlt_y).elim
    · rintro ⟨htP, hlt_y⟩
      have htC : t ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ htP
      exact ⟨htC, (hiffB _ (sd.evalSeg_mem_Q_of_cross_left htC)).mpr hlt_y⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    dsimp only [rightTrap, gBotV, pBelow]
    congr 1
    ext t
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨htC, hlt⟩
      have hlt_y := (hiffB _ (sd.evalSeg_mem_Q_of_cross_right htC)).mp hlt
      rw [sd.Cross_succ_eq] at htC
      rcases Finset.mem_union.mp htC with htP | htR
      · exact ⟨htP, hlt_y⟩
      · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htR
        rw [← htR, sd.evalSeg_left, htR] at hlt_y
        exact (lt_irrefl _ hlt_y).elim
    · rintro ⟨htP, hlt_y⟩
      have htC : t ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ htP
      exact ⟨htC, (hiffB _ (sd.evalSeg_mem_Q_of_cross_right htC)).mpr hlt_y⟩
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    change ((sd.Cross k.castSucc).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY (sd.gTopV k))).card =
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k).card + (sd.LeftSeg k).card
    have hfilt : (sd.Cross k.castSucc).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY (sd.gTopV k)) =
        ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k) ∪ sd.LeftSeg k := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_union]
      constructor
      · rintro ⟨htC, hlt⟩
        have hle_y := (hiffT _ (sd.evalSeg_mem_Q_of_cross_left htC)).mp hlt
        rw [sd.Cross_castSucc_eq] at htC
        rcases Finset.mem_union.mp htC with htP | htL
        · have htP' := htP
          simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP'
          have hne := sd.vertex_not_in_open_seg t k (Fin.mk_lt_mk.mpr htP'.1) (Fin.mk_lt_mk.mpr htP'.2)
          exact Or.inl ⟨htP, lt_of_le_of_ne hle_y hne⟩
        · exact Or.inr htL
      · rintro (⟨htP, hlt_y⟩ | htL)
        · have htC : t ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ htP
          exact ⟨htC, (hiffT _ (sd.evalSeg_mem_Q_of_cross_left htC)).mpr hlt_y.le⟩
        · have htC : t ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ htL
          simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htL
          refine ⟨htC, (hiffT _ (sd.evalSeg_mem_Q_of_cross_left htC)).mpr ?_⟩
          rw [← htL, sd.evalSeg_right, htL]
    rw [hfilt, Finset.card_union_of_disjoint ((sd.disjoint_Pass_LeftSeg k).mono_left (Finset.filter_subset _ _))]
  · refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    change ((sd.Cross k.succ).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY (sd.gTopV k))).card =
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k).card + (sd.RightSeg k).card
    have hfilt : (sd.Cross k.succ).filter (fun t => sd.evalSeg t (sd.xCoord k) < sd.glueY (sd.gTopV k)) =
        ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k) ∪ sd.RightSeg k := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_union]
      constructor
      · rintro ⟨htC, hlt⟩
        have hle_y := (hiffT _ (sd.evalSeg_mem_Q_of_cross_right htC)).mp hlt
        rw [sd.Cross_succ_eq] at htC
        rcases Finset.mem_union.mp htC with htP | htR
        · have htP' := htP
          simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP'
          have hne := sd.vertex_not_in_open_seg t k (Fin.mk_lt_mk.mpr htP'.1) (Fin.mk_lt_mk.mpr htP'.2)
          exact Or.inl ⟨htP, lt_of_le_of_ne hle_y hne⟩
        · exact Or.inr htR
      · rintro (⟨htP, hlt_y⟩ | htR)
        · have htC : t ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ htP
          exact ⟨htC, (hiffT _ (sd.evalSeg_mem_Q_of_cross_right htC)).mpr hlt_y.le⟩
        · have htC : t ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ htR
          simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at htR
          refine ⟨htC, (hiffT _ (sd.evalSeg_mem_Q_of_cross_right htC)).mpr ?_⟩
          rw [← htR, sd.evalSeg_left, htR]
    rw [hfilt, Finset.card_union_of_disjoint ((sd.disjoint_Pass_RightSeg k).mono_left (Finset.filter_subset _ _))]

lemma segRank_left_eq {k : Fin sd.n} {s : sd.Seg} (hs : s ∈ sd.LeftSeg k) :
    sd.segRank k.castSucc s = sd.pBelow k +
      ((sd.LeftSeg k).filter fun t => sd.evalSeg t (sd.stripMid k.castSucc) <
        sd.evalSeg s (sd.stripMid k.castSucc)).card := by
  have hsR : sd.sRight s = k := (Finset.mem_filter.mp hs).2
  have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hs
  have hs_val : sd.evalSeg s (sd.xCoord k) = sd.yCoord k := by
    rw [← hsR, sd.evalSeg_right, hsR]
  have hsplit : (sd.Cross k.castSucc).filter
      (fun t => sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s (sd.stripMid k.castSucc)) =
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k) ∪
      ((sd.LeftSeg k).filter fun t => sd.evalSeg t (sd.stripMid k.castSucc) <
        sd.evalSeg s (sd.stripMid k.castSucc)) := by
    ext t
    simp only [Finset.mem_filter, Finset.mem_union]
    constructor
    · rintro ⟨htC, hlt⟩
      rw [sd.Cross_castSucc_eq] at htC
      rcases Finset.mem_union.mp htC with htP | htL
      · left
        refine ⟨htP, ?_⟩
        have hlt_k := (sd.evalSeg_lt_at_pass_iff_left htP hsC).mpr
        -- wait: evalSeg t < evalSeg s at stripMid -> evalSeg s > evalSeg t at stripMid -> at xCoord k
        have hne : sd.evalSeg t (sd.xCoord k) ≠ sd.yCoord k := by
          simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP
          exact sd.vertex_not_in_open_seg t k (Fin.mk_lt_mk.mpr htP.1) (Fin.mk_lt_mk.mpr htP.2)
        have hle := sd.evalSeg_le_on_Icc_of_stripMid
          (sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ htP) hsC hlt
          (by rw [← sd.X_vertex k]; exact (sd.X_strictMono Fin.castSucc_lt_succ).le)
          (sd.X_vertex k).ge
        rw [hs_val] at hle
        exact lt_of_le_of_ne hle hne
      · exact Or.inr ⟨htL, hlt⟩
    · rintro (⟨htP, hlt_k⟩ | ⟨htL, hlt⟩)
      · have htC : t ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ htP
        refine ⟨htC, ?_⟩
        by_contra hge
        push Not at hge
        have hts : t ≠ s := fun heq => Finset.disjoint_left.mp (sd.disjoint_Pass_LeftSeg k) htP (heq ▸ hs)
        have hm := sd.stripMid_mem_Ioo k.castSucc
        have hb1 := sd.cross_x_bounds hsC
        have hb2 := sd.cross_x_bounds htC
        have hgt : sd.evalSeg s (sd.stripMid k.castSucc) < sd.evalSeg t (sd.stripMid k.castSucc) :=
          lt_of_le_of_ne hge (sd.seg_inter_ne_of_strict_interior (Ne.symm hts)
            (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
            (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2))
        have hle := sd.evalSeg_le_on_Icc_of_stripMid hsC htC hgt
          (by rw [← sd.X_vertex k]; exact (sd.X_strictMono Fin.castSucc_lt_succ).le)
          (sd.X_vertex k).ge
        rw [hs_val] at hle
        linarith
      · exact ⟨sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ htL, hlt⟩
  unfold segRank pBelow
  rw [hsplit, Finset.card_union_of_disjoint ((sd.disjoint_Pass_LeftSeg k).mono (Finset.filter_subset _ _) (Finset.filter_subset _ _))]

lemma segRank_right_eq {k : Fin sd.n} {s : sd.Seg} (hs : s ∈ sd.RightSeg k) :
    sd.segRank k.succ s = sd.pBelow k +
      ((sd.RightSeg k).filter fun t => sd.evalSeg t (sd.stripMid k.succ) <
        sd.evalSeg s (sd.stripMid k.succ)).card := by
  have hsL : sd.sLeft s = k := (Finset.mem_filter.mp hs).2
  have hsC : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hs
  have hs_val : sd.evalSeg s (sd.xCoord k) = sd.yCoord k := by
    rw [← hsL, sd.evalSeg_left, hsL]
  have hsplit : (sd.Cross k.succ).filter
      (fun t => sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s (sd.stripMid k.succ)) =
      ((sd.Pass k).filter fun t => sd.evalSeg t (sd.xCoord k) < sd.yCoord k) ∪
      ((sd.RightSeg k).filter fun t => sd.evalSeg t (sd.stripMid k.succ) <
        sd.evalSeg s (sd.stripMid k.succ)) := by
    ext t
    simp only [Finset.mem_filter, Finset.mem_union]
    constructor
    · rintro ⟨htC, hlt⟩
      rw [sd.Cross_succ_eq] at htC
      rcases Finset.mem_union.mp htC with htP | htR
      · left
        refine ⟨htP, ?_⟩
        have hne : sd.evalSeg t (sd.xCoord k) ≠ sd.yCoord k := by
          simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at htP
          exact sd.vertex_not_in_open_seg t k (Fin.mk_lt_mk.mpr htP.1) (Fin.mk_lt_mk.mpr htP.2)
        have hle := sd.evalSeg_le_on_Icc_of_stripMid
          (sd.Cross_succ_eq k ▸ Finset.mem_union_left _ htP) hsC hlt
          (sd.X_vertex k).le
          (by rw [← sd.X_vertex k]; exact (sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))).le)
        rw [hs_val] at hle
        exact lt_of_le_of_ne hle hne
      · exact Or.inr ⟨htR, hlt⟩
    · rintro (⟨htP, hlt_k⟩ | ⟨htR, hlt⟩)
      · have htC : t ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ htP
        refine ⟨htC, ?_⟩
        by_contra hge
        push Not at hge
        have hts : t ≠ s := fun heq => Finset.disjoint_left.mp (sd.disjoint_Pass_RightSeg k) htP (heq ▸ hs)
        have hm := sd.stripMid_mem_Ioo k.succ
        have hb1 := sd.cross_x_bounds hsC
        have hb2 := sd.cross_x_bounds htC
        have hgt : sd.evalSeg s (sd.stripMid k.succ) < sd.evalSeg t (sd.stripMid k.succ) :=
          lt_of_le_of_ne hge (sd.seg_inter_ne_of_strict_interior (Ne.symm hts)
            (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
            (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2))
        have hle := sd.evalSeg_le_on_Icc_of_stripMid hsC htC hgt
          (sd.X_vertex k).le
          (by rw [← sd.X_vertex k]; exact (sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))).le)
        rw [hs_val] at hle
        linarith
      · exact ⟨sd.Cross_succ_eq k ▸ Finset.mem_union_right _ htR, hlt⟩
  unfold segRank pBelow
  rw [hsplit, Finset.card_union_of_disjoint ((sd.disjoint_Pass_RightSeg k).mono (Finset.filter_subset _ _) (Finset.filter_subset _ _))]

-- Incident segments of an internal subdivision vertex (edgePath e)[j + 1] are EXACTLY {⟨e, j⟩, ⟨e, j + 1⟩}
lemma incident_subdiv_vertex (e : H.edgeSet) (j : ℕ) (hj : j + 2 < (sd.d.edgePath e).length) :
    let p := (sd.d.edgePath e)[j + 1]'(by omega)
    let k := sd.idxOf p (sd.path_pt_mem_P e (j + 1) (by omega))
    let s1 : sd.Seg := ⟨e, ⟨j, by omega⟩⟩
    let s2 : sd.Seg := ⟨e, ⟨j + 1, by omega⟩⟩
    sd.LeftSeg k ∪ sd.RightSeg k = {s1, s2} := by
  intro p k s1 s2
  have hp_not_orig : p ∉ Finset.univ.image sd.d.vertex :=
    sd.internal_not_mem_orig e (j + 1) (by omega) (by omega)
  have hvPt_k : sd.vPt k = p := sd.vPt_idxOf p _
  have hmem_iff : ∀ s : sd.Seg, s ∈ sd.LeftSeg k ∪ sd.RightSeg k ↔ sd.segP1 s = p ∨ sd.segP2 s = p := by
    intro s
    simp only [LeftSeg, RightSeg, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
    unfold sLeft sRight
    set i1 := sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s)
    set i2 := sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s)
    have h1 : i1 = k ↔ sd.segP1 s = p :=
      ⟨fun h => by rw [← sd.vPt_idxOf (sd.segP1 s) (sd.segP1_mem_P s)]; change sd.vPt i1 = p; rw [h, hvPt_k],
       fun h => sd.vPt_injective (by change sd.vPt (sd.idxOf (sd.segP1 s) (sd.segP1_mem_P s)) = sd.vPt k; rw [sd.vPt_idxOf, hvPt_k, h])⟩
    have h2 : i2 = k ↔ sd.segP2 s = p :=
      ⟨fun h => by rw [← sd.vPt_idxOf (sd.segP2 s) (sd.segP2_mem_P s)]; change sd.vPt i2 = p; rw [h, hvPt_k],
       fun h => sd.vPt_injective (by change sd.vPt (sd.idxOf (sd.segP2 s) (sd.segP2_mem_P s)) = sd.vPt k; rw [sd.vPt_idxOf, hvPt_k, h])⟩
    rcases le_total i1 i2 with hle | hle
    · rw [max_eq_right hle, min_eq_left hle, h1, h2, or_comm]
    · rw [max_eq_left hle, min_eq_right hle, h1, h2]
  ext s
  rw [hmem_iff]
  simp only [Finset.mem_insert, Finset.mem_singleton]
  constructor
  · intro h
    have hp_on_s : p ∈ segment ℝ (sd.segP1 s) (sd.segP2 s) := by
      rcases h with h1 | h2
      · rw [← h1]; exact left_mem_segment ℝ _ _
      · rw [← h2]; exact right_mem_segment ℝ _ _
    have hs_edge : s.1 = e := by
      by_contra hne
      have hp_on_e : p ∈ segment ℝ ((sd.d.edgePath e)[j]'(by omega)) ((sd.d.edgePath e)[j + 1]'(by omega)) :=
        right_mem_segment ℝ _ _
      obtain ⟨w, _, hw⟩ := sd.d.edges_disjoint hne s.2.1 j (by have := s.2.2; omega) (by omega) ⟨hp_on_s, hp_on_e⟩
      exact hp_not_orig (Finset.mem_image.mpr ⟨w, Finset.mem_univ _, hw⟩)
    rcases s with ⟨e', i'⟩
    dsimp only at hs_edge
    subst hs_edge
    rcases h with h1 | h2
    · have hfin := (List.nodup_iff_injective_getElem.mp (sd.d.path_nodup e'))
        (a₁ := ⟨i'.1, by have := i'.2; omega⟩) (a₂ := ⟨j + 1, by omega⟩) h1
      have hi : i'.1 = j + 1 := congrArg Fin.val hfin
      exact Or.inr (Sigma.ext rfl (heq_of_eq (Fin.ext hi)))
    · have hfin := (List.nodup_iff_injective_getElem.mp (sd.d.path_nodup e'))
        (a₁ := ⟨i'.1 + 1, by have := i'.2; omega⟩) (a₂ := ⟨j + 1, by omega⟩) h2
      have hi : i'.1 + 1 = j + 1 := congrArg Fin.val hfin
      have hi' : i'.1 = j := by omega
      exact Or.inl (Sigma.ext rfl (heq_of_eq (Fin.ext hi')))
  · rintro (rfl | rfl)
    · exact Or.inr rfl
    · exact Or.inl rfl

lemma sides_eq_of_deg2 (k : Fin sd.n) {s1 s2 : sd.Seg} (hne : s1 ≠ s2)
    (hinc : sd.LeftSeg k ∪ sd.RightSeg k = {s1, s2}) :
    s(sd.faceAbove s1, sd.faceBelow s1) = s(sd.faceAbove s2, sd.faceBelow s2) := by
  have hpbL : sd.pBelow k < (sd.Cross k.castSucc).card + 1 := by
    have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_castSucc_eq k)
    have := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k); omega
  have hpbR : sd.pBelow k < (sd.Cross k.succ).card + 1 := by
    have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_succ_eq k)
    have := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k); omega
  have hptL : sd.pBelow k + (sd.LeftSeg k).card < (sd.Cross k.castSucc).card + 1 := by
    have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_castSucc_eq k)
    have := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k); omega
  have hptR : sd.pBelow k + (sd.RightSeg k).card < (sd.Cross k.succ).card + 1 := by
    have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_succ_eq k)
    have := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k); omega
  have hvg := sd.vertex_glue_traps k
  have hcompB := sd.compOf_leftTrap_eq_rightTrap (sd.gBotV k)
  have hcompT := sd.compOf_leftTrap_eq_rightTrap (sd.gTopV k)
  rw [hvg.1, hvg.2.1] at hcompB
  rw [hvg.2.2.1, hvg.2.2.2] at hcompT
  have hdisjLR : Disjoint (sd.LeftSeg k) (sd.RightSeg k) := by
    rw [Finset.disjoint_left]
    intro s hsL hsR
    simp only [LeftSeg, RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsL hsR
    exact (sd.sLeft_lt_sRight s).ne (hsR.trans hsL.symm)
  have hs1_mem : s1 ∈ sd.LeftSeg k ∪ sd.RightSeg k := by rw [hinc]; simp
  have hs2_mem : s2 ∈ sd.LeftSeg k ∪ sd.RightSeg k := by rw [hinc]; simp
  -- Case split on whether s1, s2 are in LeftSeg k or RightSeg k
  rcases Finset.mem_union.mp hs1_mem with h1L | h1R <;>
  rcases Finset.mem_union.mp hs2_mem with h2L | h2R
  · -- Both in LeftSeg k, RightSeg k = ∅
    have hL_eq : sd.LeftSeg k = {s1, s2} := by
      apply Finset.Subset.antisymm
      · exact Finset.subset_union_left.trans hinc.subset
      · intro s hs; rcases Finset.mem_insert.mp hs with rfl | hs
        · exact h1L
        · rw [Finset.mem_singleton.mp hs]; exact h2L
    have hR_eq : sd.RightSeg k = ∅ := by
      rw [Finset.eq_empty_iff_forall_notMem]
      intro s hsR
      have : s ∈ sd.LeftSeg k := hL_eq ▸ (hinc ▸ Finset.mem_union_right _ hsR)
      exact Finset.disjoint_left.mp hdisjLR this hsR
    have h1C : s1 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ h1L
    have h2C : s2 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ h2L
    have hm := sd.stripMid_mem_Ioo k.castSucc
    have hb1 := sd.cross_x_bounds h1C
    have hb2 := sd.cross_x_bounds h2C
    have hne_mid : sd.evalSeg s1 (sd.stripMid k.castSucc) ≠ sd.evalSeg s2 (sd.stripMid k.castSucc) :=
      sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2)
    have hcardL : (sd.LeftSeg k).card = 2 := by rw [hL_eq, Finset.card_pair hne]
    have hcardR : (sd.RightSeg k).card = 0 := by rw [hR_eq, Finset.card_empty]
    rcases lt_or_gt_of_ne hne_mid with hlt | hgt
    · have hr1 : sd.segRank k.castSucc s1 = sd.pBelow k := by
        rw [sd.segRank_left_eq h1L, hL_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s1 (sd.stripMid k.castSucc)) = ∅ := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton,
            Finset.notMem_empty, iff_false, not_and]
          rintro (rfl | rfl); exact lt_irrefl _; linarith
        rw [hf, Finset.card_empty, add_zero]
      have hr2 : sd.segRank k.castSucc s2 = sd.pBelow k + 1 := by
        rw [sd.segRank_left_eq h2L, hL_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s2 (sd.stripMid k.castSucc)) = {s1} := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
          constructor
          · rintro ⟨rfl | rfl, ht⟩; rfl; exact (lt_irrefl _ ht).elim
          · rintro rfl; exact ⟨Or.inl rfl, hlt⟩
        rw [hf, Finset.card_singleton]
      have hmid_eq : sd.faceAbove s1 = sd.faceBelow s2 := by
        rw [← sd.compOf_aboveTrap_eq h1C, ← sd.compOf_belowTrap_eq h2C]
        congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
        dsimp only [aboveTrap, belowTrap]; omega
      have hout_eq : sd.faceBelow s1 = sd.faceAbove s2 := by
        rw [← sd.compOf_belowTrap_eq h1C, ← sd.compOf_aboveTrap_eq h2C]
        have h1 : sd.belowTrap k.castSucc s1 h1C = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext hr1))
        have h2 : sd.aboveTrap k.castSucc s2 h2C = ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; rw [hr2, hcardL])))
        have hR : (⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ : sd.TrapIdx) =
            ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only; rw [hcardR, add_zero])))
        rw [h1, h2, hcompB, hR, ← hcompT]
      rw [hmid_eq, hout_eq, Sym2.eq_swap]
    · have hr2 : sd.segRank k.castSucc s2 = sd.pBelow k := by
        rw [sd.segRank_left_eq h2L, hL_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s2 (sd.stripMid k.castSucc)) = ∅ := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton,
            Finset.notMem_empty, iff_false, not_and]
          rintro (rfl | rfl); linarith; exact lt_irrefl _
        rw [hf, Finset.card_empty, add_zero]
      have hr1 : sd.segRank k.castSucc s1 = sd.pBelow k + 1 := by
        rw [sd.segRank_left_eq h1L, hL_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s1 (sd.stripMid k.castSucc)) = {s2} := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
          constructor
          · rintro ⟨rfl | rfl, ht⟩; exact (lt_irrefl _ ht).elim; rfl
          · rintro rfl; exact ⟨Or.inr rfl, hgt⟩
        rw [hf, Finset.card_singleton]
      have hmid_eq : sd.faceAbove s2 = sd.faceBelow s1 := by
        rw [← sd.compOf_aboveTrap_eq h2C, ← sd.compOf_belowTrap_eq h1C]
        congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
        dsimp only [aboveTrap, belowTrap]; omega
      have hout_eq : sd.faceBelow s2 = sd.faceAbove s1 := by
        rw [← sd.compOf_belowTrap_eq h2C, ← sd.compOf_aboveTrap_eq h1C]
        have h2 : sd.belowTrap k.castSucc s2 h2C = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext hr2))
        have h1 : sd.aboveTrap k.castSucc s1 h1C = ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; rw [hr1, hcardL])))
        have hR : (⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ : sd.TrapIdx) =
            ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only; rw [hcardR, add_zero])))
        rw [h2, h1, hcompB, hR, ← hcompT]
      rw [← hout_eq, ← hmid_eq, Sym2.eq_swap]
  · -- s1 ∈ LeftSeg k, s2 ∈ RightSeg k
    have hL_eq : sd.LeftSeg k = {s1} := by
      ext s; simp only [Finset.mem_singleton]
      constructor
      · intro hsL
        have : s = s1 ∨ s = s2 := by
          have := hinc ▸ Finset.mem_union_left _ hsL; simpa using this
        rcases this with rfl | rfl
        · rfl
        · exact (Finset.disjoint_left.mp hdisjLR hsL h2R).elim
      · rintro rfl; exact h1L
    have hR_eq : sd.RightSeg k = {s2} := by
      ext s; simp only [Finset.mem_singleton]
      constructor
      · intro hsR
        have : s = s1 ∨ s = s2 := by
          have := hinc ▸ Finset.mem_union_right _ hsR; simpa using this
        rcases this with rfl | rfl
        · exact (Finset.disjoint_left.mp hdisjLR h1L hsR).elim
        · rfl
      · rintro rfl; exact h2R
    have h1C : s1 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ h1L
    have h2C : s2 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ h2R
    have hr1 : sd.segRank k.castSucc s1 = sd.pBelow k := by
      rw [sd.segRank_left_eq h1L, hL_eq]; simp
    have hr2 : sd.segRank k.succ s2 = sd.pBelow k := by
      rw [sd.segRank_right_eq h2R, hR_eq]; simp
    have hcardL : (sd.LeftSeg k).card = 1 := by rw [hL_eq, Finset.card_singleton]
    have hcardR : (sd.RightSeg k).card = 1 := by rw [hR_eq, Finset.card_singleton]
    have hB : sd.faceBelow s1 = sd.faceBelow s2 := by
      rw [← sd.compOf_belowTrap_eq h1C, ← sd.compOf_belowTrap_eq h2C]
      have h1 : sd.belowTrap k.castSucc s1 h1C = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext hr1))
      have h2 : sd.belowTrap k.succ s2 h2C = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext hr2))
      rw [h1, h2, hcompB]
    have hA : sd.faceAbove s1 = sd.faceAbove s2 := by
      rw [← sd.compOf_aboveTrap_eq h1C, ← sd.compOf_aboveTrap_eq h2C]
      have h1 : sd.aboveTrap k.castSucc s1 h1C = ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; omega)))
      have h2 : sd.aboveTrap k.succ s2 h2C = ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; omega)))
      rw [h1, h2, hcompT]
    rw [hA, hB]
  · -- s1 ∈ RightSeg k, s2 ∈ LeftSeg k (symmetric)
    have hL_eq : sd.LeftSeg k = {s2} := by
      ext s; simp only [Finset.mem_singleton]
      constructor
      · intro hsL
        have : s = s1 ∨ s = s2 := by
          have := hinc ▸ Finset.mem_union_left _ hsL; simpa using this
        rcases this with rfl | rfl
        · exact (Finset.disjoint_left.mp hdisjLR hsL h1R).elim
        · rfl
      · rintro rfl; exact h2L
    have hR_eq : sd.RightSeg k = {s1} := by
      ext s; simp only [Finset.mem_singleton]
      constructor
      · intro hsR
        have : s = s1 ∨ s = s2 := by
          have := hinc ▸ Finset.mem_union_right _ hsR; simpa using this
        rcases this with rfl | rfl
        · rfl
        · exact (Finset.disjoint_left.mp hdisjLR h2L hsR).elim
      · rintro rfl; exact h1R
    have h1C : s1 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ h1R
    have h2C : s2 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ h2L
    have hr1 : sd.segRank k.succ s1 = sd.pBelow k := by
      rw [sd.segRank_right_eq h1R, hR_eq]; simp
    have hr2 : sd.segRank k.castSucc s2 = sd.pBelow k := by
      rw [sd.segRank_left_eq h2L, hL_eq]; simp
    have hcardL : (sd.LeftSeg k).card = 1 := by rw [hL_eq, Finset.card_singleton]
    have hcardR : (sd.RightSeg k).card = 1 := by rw [hR_eq, Finset.card_singleton]
    have hB : sd.faceBelow s2 = sd.faceBelow s1 := by
      rw [← sd.compOf_belowTrap_eq h2C, ← sd.compOf_belowTrap_eq h1C]
      have h2 : sd.belowTrap k.castSucc s2 h2C = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext hr2))
      have h1 : sd.belowTrap k.succ s1 h1C = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext hr1))
      rw [h2, h1, hcompB]
    have hA : sd.faceAbove s2 = sd.faceAbove s1 := by
      rw [← sd.compOf_aboveTrap_eq h2C, ← sd.compOf_aboveTrap_eq h1C]
      have h2 : sd.aboveTrap k.castSucc s2 h2C = ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; omega)))
      have h1 : sd.aboveTrap k.succ s1 h1C = ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
        Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; omega)))
      rw [h2, h1, hcompT]
    rw [hA, hB]
  · -- Both in RightSeg k, LeftSeg k = ∅
    have hR_eq : sd.RightSeg k = {s1, s2} := by
      apply Finset.Subset.antisymm
      · exact Finset.subset_union_right.trans hinc.subset
      · intro s hs; rcases Finset.mem_insert.mp hs with rfl | hs
        · exact h1R
        · rw [Finset.mem_singleton.mp hs]; exact h2R
    have hL_eq : sd.LeftSeg k = ∅ := by
      rw [Finset.eq_empty_iff_forall_notMem]
      intro s hsL
      have : s ∈ sd.RightSeg k := hR_eq ▸ (hinc ▸ Finset.mem_union_left _ hsL)
      exact Finset.disjoint_left.mp hdisjLR hsL this
    have h1C : s1 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ h1R
    have h2C : s2 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ h2R
    have hm := sd.stripMid_mem_Ioo k.succ
    have hb1 := sd.cross_x_bounds h1C
    have hb2 := sd.cross_x_bounds h2C
    have hne_mid : sd.evalSeg s1 (sd.stripMid k.succ) ≠ sd.evalSeg s2 (sd.stripMid k.succ) :=
      sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2)
    have hcardR : (sd.RightSeg k).card = 2 := by rw [hR_eq, Finset.card_pair hne]
    have hcardL : (sd.LeftSeg k).card = 0 := by rw [hL_eq, Finset.card_empty]
    rcases lt_or_gt_of_ne hne_mid with hlt | hgt
    · have hr1 : sd.segRank k.succ s1 = sd.pBelow k := by
        rw [sd.segRank_right_eq h1R, hR_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s1 (sd.stripMid k.succ)) = ∅ := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton,
            Finset.notMem_empty, iff_false, not_and]
          rintro (rfl | rfl); exact lt_irrefl _; linarith
        rw [hf, Finset.card_empty, add_zero]
      have hr2 : sd.segRank k.succ s2 = sd.pBelow k + 1 := by
        rw [sd.segRank_right_eq h2R, hR_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s2 (sd.stripMid k.succ)) = {s1} := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
          constructor
          · rintro ⟨rfl | rfl, ht⟩; rfl; exact (lt_irrefl _ ht).elim
          · rintro rfl; exact ⟨Or.inl rfl, hlt⟩
        rw [hf, Finset.card_singleton]
      have hmid_eq : sd.faceAbove s1 = sd.faceBelow s2 := by
        rw [← sd.compOf_aboveTrap_eq h1C, ← sd.compOf_belowTrap_eq h2C]
        congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
        dsimp only [aboveTrap, belowTrap]; omega
      have hout_eq : sd.faceBelow s1 = sd.faceAbove s2 := by
        rw [← sd.compOf_belowTrap_eq h1C, ← sd.compOf_aboveTrap_eq h2C]
        have h1 : sd.belowTrap k.succ s1 h1C = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext hr1))
        have h2 : sd.aboveTrap k.succ s2 h2C = ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; rw [hr2, hcardR])))
        have hL : (⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ : sd.TrapIdx) =
            ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only; rw [hcardL, add_zero])))
        rw [h1, h2, ← hcompB, hL, hcompT]
      rw [hmid_eq, hout_eq, Sym2.eq_swap]
    · have hr2 : sd.segRank k.succ s2 = sd.pBelow k := by
        rw [sd.segRank_right_eq h2R, hR_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s2 (sd.stripMid k.succ)) = ∅ := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton,
            Finset.notMem_empty, iff_false, not_and]
          rintro (rfl | rfl); linarith; exact lt_irrefl _
        rw [hf, Finset.card_empty, add_zero]
      have hr1 : sd.segRank k.succ s1 = sd.pBelow k + 1 := by
        rw [sd.segRank_right_eq h1R, hR_eq]
        have hf : ({s1, s2} : Finset sd.Seg).filter
            (fun t => sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s1 (sd.stripMid k.succ)) = {s2} := by
          ext t; simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
          constructor
          · rintro ⟨rfl | rfl, ht⟩; exact (lt_irrefl _ ht).elim; rfl
          · rintro rfl; exact ⟨Or.inr rfl, hgt⟩
        rw [hf, Finset.card_singleton]
      have hmid_eq : sd.faceAbove s2 = sd.faceBelow s1 := by
        rw [← sd.compOf_aboveTrap_eq h2C, ← sd.compOf_belowTrap_eq h1C]
        congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
        dsimp only [aboveTrap, belowTrap]; omega
      have hout_eq : sd.faceBelow s2 = sd.faceAbove s1 := by
        rw [← sd.compOf_belowTrap_eq h2C, ← sd.compOf_aboveTrap_eq h1C]
        have h2 : sd.belowTrap k.succ s2 h2C = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext hr2))
        have h1 : sd.aboveTrap k.succ s1 h1C = ⟨k.succ, ⟨sd.pBelow k + (sd.RightSeg k).card, hptR⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only [aboveTrap]; rw [hr1, hcardR])))
        have hL : (⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ : sd.TrapIdx) =
            ⟨k.castSucc, ⟨sd.pBelow k + (sd.LeftSeg k).card, hptL⟩⟩ :=
          Sigma.ext rfl (heq_of_eq (Fin.ext (by dsimp only; rw [hcardL, add_zero])))
        rw [h2, h1, ← hcompB, hL, hcompT]
      rw [← hout_eq, ← hmid_eq, Sym2.eq_swap]

noncomputable def edgeRep (e : H.edgeSet) : sd.Seg :=
  ⟨e, ⟨0, by have := sd.d.path_len e; omega⟩⟩

lemma seg_sides_eq_edgeRep (s : sd.Seg) :
    s(sd.faceAbove s, sd.faceBelow s) = s(sd.faceAbove (sd.edgeRep s.1), sd.faceBelow (sd.edgeRep s.1)) := by
  rcases s with ⟨e, ⟨i, hi⟩⟩
  induction i with
  | zero => rfl
  | succ i ih =>
    have hinc := sd.incident_subdiv_vertex e i (by omega)
    have hne : (⟨e, ⟨i, by omega⟩⟩ : sd.Seg) ≠ ⟨e, ⟨i + 1, hi⟩⟩ := by
      intro h
      have : i = i + 1 := congrArg (fun x : sd.Seg => x.2.1) h
      omega
    have hstep := sd.sides_eq_of_deg2 _ hne hinc
    exact hstep.symm.trans (ih (by omega))

-- Vertex-sector faces for any non-isolated vertex k
private lemma finset_exists_rank {α : Type*} [DecidableEq α] (S : Finset α) (val : α → ℝ)
    (hinj : Set.InjOn val S) (r : ℕ) (hr : r < S.card) :
    ∃ s ∈ S, (S.filter fun t => val t < val s).card = r := by
  let Y : Finset ℝ := S.image val
  have hYcard : Y.card = S.card := Finset.card_image_of_injOn hinj
  let e : Fin S.card ↪o ℝ := Y.orderEmbOfFin hYcard
  have hmem : e ⟨r, hr⟩ ∈ Y := Finset.orderEmbOfFin_mem Y hYcard ⟨r, hr⟩
  obtain ⟨s, hsS, hse⟩ := Finset.mem_image.mp hmem
  refine ⟨s, hsS, ?_⟩
  have hfilt : S.filter (fun t => val t < val s) =
      (S.filter fun t => val t < e ⟨r, hr⟩) := by simp [hse]
  have himg : (S.filter fun t => val t < e ⟨r, hr⟩).image val =
      (Finset.univ.filter fun j : Fin S.card => j.1 < r).image e := by
    ext y
    simp only [Finset.mem_image, Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · rintro ⟨t, ⟨htS, hlt⟩, rfl⟩
      have hyY : val t ∈ Y := Finset.mem_image.mpr ⟨t, htS, rfl⟩
      have : val t ∈ Set.range e := by unfold e; rw [Finset.range_orderEmbOfFin]; exact hyY
      obtain ⟨j, hj⟩ := this
      refine ⟨j, ?_, hj⟩
      rw [← hj] at hlt
      exact (e.strictMono.lt_iff_lt.mp hlt)
    · rintro ⟨j, hj, rfl⟩
      have hjY : e j ∈ Y := Finset.orderEmbOfFin_mem Y hYcard j
      obtain ⟨t, htS, hte⟩ := Finset.mem_image.mp hjY
      exact ⟨t, ⟨htS, hte.symm ▸ e.strictMono (Fin.mk_lt_mk.mpr hj)⟩, hte⟩
  have hcard1 : (S.filter fun t => val t < e ⟨r, hr⟩).card =
      ((S.filter fun t => val t < e ⟨r, hr⟩).image val).card :=
    (Finset.card_image_of_injOn (hinj.mono (Finset.filter_subset _ _))).symm
  rw [hfilt, hcard1, himg, Finset.card_image_of_injective _ e.injective]
  let emb : Fin r → Fin S.card := fun j => ⟨j.1, by omega⟩
  have hbij : (Finset.univ.filter fun j : Fin S.card => j.1 < r) = Finset.univ.image emb := by
    ext ⟨j, hj⟩
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image, emb]
    constructor
    · intro hlt; exact ⟨⟨j, hlt⟩, rfl⟩
    · rintro ⟨⟨m, hm⟩, hme⟩; have : m = j := congrArg Fin.val hme; omega
  have hemb_inj : Function.Injective emb :=
    fun a b h => Fin.ext (congrArg (Fin.val (n := S.card)) h)
  rw [hbij, Finset.card_image_of_injective Finset.univ hemb_inj]
  simp

lemma vertex_sector_faces_left (k : Fin sd.n) (hnoniso : (sd.LeftSeg k ∪ sd.RightSeg k).Nonempty)
    (j : Fin ((sd.Cross k.castSucc).card + 1))
    (hj1 : sd.pBelow k ≤ j.1) (hj2 : j.1 ≤ sd.pBelow k + (sd.LeftSeg k).card) :
    ∃ s ∈ sd.LeftSeg k ∪ sd.RightSeg k,
      sd.compOf ⟨k.castSucc, j⟩ = sd.faceAbove s ∨ sd.compOf ⟨k.castSucc, j⟩ = sd.faceBelow s := by
  by_cases hL : (sd.LeftSeg k).Nonempty
  · have hinj : Set.InjOn (fun t => sd.evalSeg t (sd.stripMid k.castSucc)) (sd.LeftSeg k) := by
      intro s1 hs1 s2 hs2 heq
      by_contra hne
      have h1C : s1 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hs1
      have h2C : s2 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hs2
      have hm := sd.stripMid_mem_Ioo k.castSucc
      have hb1 := sd.cross_x_bounds h1C
      have hb2 := sd.cross_x_bounds h2C
      exact sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2) heq
    by_cases hlt : j.1 < sd.pBelow k + (sd.LeftSeg k).card
    · obtain ⟨s, hsL, hrank⟩ := finset_exists_rank (sd.LeftSeg k)
        (fun t => sd.evalSeg t (sd.stripMid k.castSucc)) hinj (j.1 - sd.pBelow k) (by omega)
      have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hsL
      refine ⟨s, Finset.mem_union_left _ hsL, Or.inr ?_⟩
      rw [← sd.compOf_belowTrap_eq hsC]
      congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [belowTrap]; rw [sd.segRank_left_eq hsL, hrank]; omega
    · have hpos : 0 < (sd.LeftSeg k).card := Finset.card_pos.mpr hL
      obtain ⟨s, hsL, hrank⟩ := finset_exists_rank (sd.LeftSeg k)
        (fun t => sd.evalSeg t (sd.stripMid k.castSucc)) hinj ((sd.LeftSeg k).card - 1) (by omega)
      have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hsL
      refine ⟨s, Finset.mem_union_left _ hsL, Or.inl ?_⟩
      rw [← sd.compOf_aboveTrap_eq hsC]
      congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [aboveTrap]; rw [sd.segRank_left_eq hsL, hrank]; omega
  · have hL0 : sd.LeftSeg k = ∅ := Finset.not_nonempty_iff_eq_empty.mp hL
    have hR : (sd.RightSeg k).Nonempty := by
      rcases hnoniso with ⟨s, hs⟩
      rw [hL0, Finset.empty_union] at hs
      exact ⟨s, hs⟩
    have hj_eq : j.1 = sd.pBelow k := by rw [hL0, Finset.card_empty] at hj2; omega
    have hinjR : Set.InjOn (fun t => sd.evalSeg t (sd.stripMid k.succ)) (sd.RightSeg k) := by
      intro s1 hs1 s2 hs2 heq
      by_contra hne
      have h1C : s1 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hs1
      have h2C : s2 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hs2
      have hm := sd.stripMid_mem_Ioo k.succ
      have hb1 := sd.cross_x_bounds h1C
      have hb2 := sd.cross_x_bounds h2C
      exact sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2) heq
    obtain ⟨s, hsR, hrank⟩ := finset_exists_rank (sd.RightSeg k)
      (fun t => sd.evalSeg t (sd.stripMid k.succ)) hinjR 0 (Finset.card_pos.mpr hR)
    have hsC : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hsR
    refine ⟨s, Finset.mem_union_right _ hsR, Or.inr ?_⟩
    have hpbL : sd.pBelow k < (sd.Cross k.castSucc).card + 1 := by
      have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_castSucc_eq k)
      have := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k); omega
    have hpbR : sd.pBelow k < (sd.Cross k.succ).card + 1 := by
      have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_succ_eq k)
      have := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k); omega
    have hvg := sd.vertex_glue_traps k
    have hcompB := sd.compOf_leftTrap_eq_rightTrap (sd.gBotV k)
    rw [hvg.1, hvg.2.1] at hcompB
    have heqL : (⟨k.castSucc, j⟩ : sd.TrapIdx) = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ :=
      Sigma.ext rfl (heq_of_eq (Fin.ext hj_eq))
    have heqR : sd.belowTrap k.succ s hsC = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ := by
      refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [belowTrap]; rw [sd.segRank_right_eq hsR, hrank, add_zero]
    rw [heqL, hcompB, ← heqR, sd.compOf_belowTrap_eq hsC]

lemma vertex_sector_faces_right (k : Fin sd.n) (hnoniso : (sd.LeftSeg k ∪ sd.RightSeg k).Nonempty)
    (j : Fin ((sd.Cross k.succ).card + 1))
    (hj1 : sd.pBelow k ≤ j.1) (hj2 : j.1 ≤ sd.pBelow k + (sd.RightSeg k).card) :
    ∃ s ∈ sd.LeftSeg k ∪ sd.RightSeg k,
      sd.compOf ⟨k.succ, j⟩ = sd.faceAbove s ∨ sd.compOf ⟨k.succ, j⟩ = sd.faceBelow s := by
  by_cases hR : (sd.RightSeg k).Nonempty
  · have hinj : Set.InjOn (fun t => sd.evalSeg t (sd.stripMid k.succ)) (sd.RightSeg k) := by
      intro s1 hs1 s2 hs2 heq
      by_contra hne
      have h1C : s1 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hs1
      have h2C : s2 ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hs2
      have hm := sd.stripMid_mem_Ioo k.succ
      have hb1 := sd.cross_x_bounds h1C
      have hb2 := sd.cross_x_bounds h2C
      exact sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2) heq
    by_cases hlt : j.1 < sd.pBelow k + (sd.RightSeg k).card
    · obtain ⟨s, hsR, hrank⟩ := finset_exists_rank (sd.RightSeg k)
        (fun t => sd.evalSeg t (sd.stripMid k.succ)) hinj (j.1 - sd.pBelow k) (by omega)
      have hsC : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hsR
      refine ⟨s, Finset.mem_union_right _ hsR, Or.inr ?_⟩
      rw [← sd.compOf_belowTrap_eq hsC]
      congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [belowTrap]; rw [sd.segRank_right_eq hsR, hrank]; omega
    · have hpos : 0 < (sd.RightSeg k).card := Finset.card_pos.mpr hR
      obtain ⟨s, hsR, hrank⟩ := finset_exists_rank (sd.RightSeg k)
        (fun t => sd.evalSeg t (sd.stripMid k.succ)) hinj ((sd.RightSeg k).card - 1) (by omega)
      have hsC : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_right _ hsR
      refine ⟨s, Finset.mem_union_right _ hsR, Or.inl ?_⟩
      rw [← sd.compOf_aboveTrap_eq hsC]
      congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [aboveTrap]; rw [sd.segRank_right_eq hsR, hrank]; omega
  · have hR0 : sd.RightSeg k = ∅ := Finset.not_nonempty_iff_eq_empty.mp hR
    have hL : (sd.LeftSeg k).Nonempty := by
      rcases hnoniso with ⟨s, hs⟩
      rw [hR0, Finset.union_empty] at hs
      exact ⟨s, hs⟩
    have hj_eq : j.1 = sd.pBelow k := by rw [hR0, Finset.card_empty] at hj2; omega
    have hinjL : Set.InjOn (fun t => sd.evalSeg t (sd.stripMid k.castSucc)) (sd.LeftSeg k) := by
      intro s1 hs1 s2 hs2 heq
      by_contra hne
      have h1C : s1 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hs1
      have h2C : s2 ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hs2
      have hm := sd.stripMid_mem_Ioo k.castSucc
      have hb1 := sd.cross_x_bounds h1C
      have hb2 := sd.cross_x_bounds h2C
      exact sd.seg_inter_ne_of_strict_interior hne
        (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
        (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2) heq
    obtain ⟨s, hsL, hrank⟩ := finset_exists_rank (sd.LeftSeg k)
      (fun t => sd.evalSeg t (sd.stripMid k.castSucc)) hinjL 0 (Finset.card_pos.mpr hL)
    have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_right _ hsL
    refine ⟨s, Finset.mem_union_left _ hsL, Or.inr ?_⟩
    have hpbL : sd.pBelow k < (sd.Cross k.castSucc).card + 1 := by
      have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_castSucc_eq k)
      have := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k); omega
    have hpbR : sd.pBelow k < (sd.Cross k.succ).card + 1 := by
      have := sd.pBelow_le_pass k; have := congrArg Finset.card (sd.Cross_succ_eq k)
      have := Finset.card_union_of_disjoint (sd.disjoint_Pass_RightSeg k); omega
    have hvg := sd.vertex_glue_traps k
    have hcompB := sd.compOf_leftTrap_eq_rightTrap (sd.gBotV k)
    rw [hvg.1, hvg.2.1] at hcompB
    have heqR : (⟨k.succ, j⟩ : sd.TrapIdx) = ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ :=
      Sigma.ext rfl (heq_of_eq (Fin.ext hj_eq))
    have heqL : sd.belowTrap k.castSucc s hsC = ⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩ := by
      refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
      dsimp only [belowTrap]; rw [sd.segRank_left_eq hsL, hrank, add_zero]
    rw [heqR, ← hcompB, ← heqL, sd.compOf_belowTrap_eq hsC]

/-! ### Section 4c: Open regions `TrapSet`, `GlueSet`, `U`, `W_reg`, and Clopenness -/

private lemma mem_ite_side_lt {P : Prop} [Decidable P] {a b : ℝ}
    (h : if P then a < b else b < a) : a < b ↔ P := by
  split_ifs at h with hP
  · exact ⟨fun _ => hP, fun _ => h⟩
  · exact ⟨fun hab => (lt_asymm hab h).elim, fun hP' => (hP hP').elim⟩

private lemma mem_ite_side_ne {P : Prop} [Decidable P] {a b : ℝ}
    (h : if P then a < b else b < a) : a ≠ b := by
  split_ifs at h
  · exact h.ne
  · exact h.ne'

private lemma isOpen_ite_side_seg (P : Prop) [Decidable P] (s : sd.Seg) :
    IsOpen {p : ℝ × ℝ | if P then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1} := by
  by_cases hP : P
  · simp only [hP, ite_true]
    exact isOpen_lt ((sd.evalSeg_continuous s).comp continuous_fst) continuous_snd
  · simp only [hP, ite_false]
    exact isOpen_lt continuous_snd ((sd.evalSeg_continuous s).comp continuous_fst)

private lemma isOpen_ite_side_const (P : Prop) [Decidable P] (c : ℝ) :
    IsOpen {p : ℝ × ℝ | if P then c < p.2 else p.2 < c} := by
  by_cases hP : P
  · simp only [hP, ite_true]; exact isOpen_lt continuous_const continuous_snd
  · simp only [hP, ite_false]; exact isOpen_lt continuous_snd continuous_const

lemma X_not_in_strip (i : Fin (sd.n + 1)) (k : Fin sd.n) (x : ℝ)
    (hx1 : sd.X i.castSucc < x) (hx2 : x < sd.X i.succ) (heq : x = sd.xCoord k) : False := by
  have hx : x = sd.X ⟨k.1 + 1, by omega⟩ := heq.trans (sd.X_vertex k).symm
  rcases le_or_gt (k.1 + 1) i.1 with hle | hgt
  · have hle' : sd.X ⟨k.1 + 1, by omega⟩ ≤ sd.X i.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr hle)
    linarith
  · have hle' : sd.X i.succ ≤ sd.X ⟨k.1 + 1, by omega⟩ :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ]; omega))
    linarith

lemma strip_eq_of_mem_strip {i1 i2 : Fin (sd.n + 1)} {x : ℝ}
    (h1a : sd.X i1.castSucc < x) (h1b : x < sd.X i1.succ)
    (h2a : sd.X i2.castSucc < x) (h2b : x < sd.X i2.succ) : i1 = i2 := by
  by_contra hne
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · have hlt' : i1.1 < i2.1 := hlt
    have hle : sd.X i1.succ ≤ sd.X i2.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ, Fin.val_castSucc]; omega))
    linarith
  · have hgt' : i2.1 < i1.1 := hgt
    have hle : sd.X i2.succ ≤ sd.X i1.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ, Fin.val_castSucc]; omega))
    linarith

lemma strip_eq_of_mem_vertex_box {k : Fin sd.n} {i : Fin (sd.n + 1)} {x : ℝ}
    (h1 : sd.X i.castSucc < x) (h2 : x < sd.X i.succ)
    (hb1 : sd.X k.castSucc.castSucc < x) (hb2 : x < sd.X k.succ.succ) :
    i = k.castSucc ∨ i = k.succ := by
  by_contra hnot; push Not at hnot
  rcases lt_or_gt_of_ne hnot.1 with hlt1 | hgt1
  · have hlt1' : i.1 < k.1 := hlt1
    have hle : sd.X i.succ ≤ sd.X k.castSucc.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ, Fin.val_castSucc]; omega))
    linarith
  · have hgt1' : k.1 < i.1 := hgt1
    have hne2' : i.1 ≠ k.1 + 1 := fun h => hnot.2 (Fin.ext h)
    have hle : sd.X k.succ.succ ≤ sd.X i.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ, Fin.val_castSucc]; omega))
    linarith

lemma vertex_eq_of_mem_vertex_box {k k' : Fin sd.n} {x : ℝ}
    (hx : x = sd.xCoord k')
    (hb1 : sd.X k.castSucc.castSucc < x) (hb2 : x < sd.X k.succ.succ) : k' = k := by
  by_contra hne
  have hx' : x = sd.X ⟨k'.1 + 1, by omega⟩ := hx.trans (sd.X_vertex k').symm
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · have hlt' : k'.1 < k.1 := hlt
    have hle : sd.X ⟨k'.1 + 1, by omega⟩ ≤ sd.X k.castSucc.castSucc :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_castSucc]; omega))
    linarith
  · have hgt' : k.1 < k'.1 := hgt
    have hle : sd.X k.succ.succ ≤ sd.X ⟨k'.1 + 1, by omega⟩ :=
      sd.X_strictMono.monotone (Fin.le_def.mpr (by dsimp only [Fin.val_succ]; omega))
    linarith

def TrapSet (τ : sd.TrapIdx) : Set (ℝ × ℝ) :=
  {z | sd.X τ.1.castSucc < z.1 ∧ z.1 < sd.X τ.1.succ ∧
       sd.yMin < z.2 ∧ z.2 < sd.yMax ∧
       (∀ s ∈ sd.Cross τ.1, sd.evalSeg s z.1 ≠ z.2) ∧
       ((sd.Cross τ.1).filter fun s => sd.evalSeg s z.1 < z.2).card = τ.2.1}

def GlueSet (g : sd.GlueIdx) : Set (ℝ × ℝ) :=
  {z | z.1 = sd.xCoord g.1 ∧ sd.yMin < z.2 ∧ z.2 < sd.yMax ∧
       (∀ q ∈ sd.Q g.1, q ≠ z.2) ∧
       ((sd.Q g.1).filter (· < z.2)).card = g.2.1}

lemma TrapSet_nonempty (τ : sd.TrapIdx) : (sd.TrapSet τ).Nonempty := by
  let m := sd.stripMid τ.1
  have hm := sd.stripMid_mem_Ioo τ.1
  have hinj : Set.InjOn (fun s => sd.evalSeg s m) (sd.Cross τ.1) := by
    intro s1 hs1 s2 hs2 heq
    by_contra hne
    have hb1 := sd.cross_x_bounds hs1
    have hb2 := sd.cross_x_bounds hs2
    exact sd.seg_inter_ne_of_strict_interior hne
      (hb1.1.trans_lt hm.1) (hm.2.trans_le hb1.2)
      (hb2.1.trans_lt hm.1) (hm.2.trans_le hb2.2) heq
  let A : Finset ℝ := (sd.Cross τ.1).image fun s => sd.evalSeg s m
  have hAcard : A.card = (sd.Cross τ.1).card := Finset.card_image_of_injOn hinj
  have hAbnd : ∀ q ∈ A, sd.yMin < q ∧ q < sd.yMax := by
    intro q hq
    obtain ⟨s, hs, rfl⟩ := Finset.mem_image.mp hq
    have hb := sd.cross_x_bounds hs
    exact sd.evalSeg_bounds s (hb.1.trans hm.1.le) (hm.2.le.trans hb.2)
  obtain ⟨y, hy1, hy2, hy_ne, hy_card⟩ := exists_gap_point A sd.yMin_lt_yMax hAbnd ⟨τ.2.1, by omega⟩
  refine ⟨(m, y), hm.1, hm.2, hy1, hy2, ?_, ?_⟩
  · intro s hs; exact hy_ne _ (Finset.mem_image.mpr ⟨s, hs, rfl⟩)
  · have himg : ((sd.Cross τ.1).filter fun s => sd.evalSeg s m < y).image (fun s => sd.evalSeg s m) =
        A.filter (· < y) := by
      ext q
      simp only [Finset.mem_image, Finset.mem_filter, A]
      constructor
      · rintro ⟨s, ⟨hs, hlt⟩, rfl⟩; exact ⟨⟨s, hs, rfl⟩, hlt⟩
      · rintro ⟨⟨s, hs, rfl⟩, hlt⟩; exact ⟨s, ⟨hs, hlt⟩, rfl⟩
    rw [← Finset.card_image_of_injOn (hinj.mono (Finset.filter_subset _ _)), himg, hy_card]

lemma TrapSet_open (τ : sd.TrapIdx) : IsOpen (sd.TrapSet τ) := by
  rw [isOpen_iff_forall_mem_open]
  intro z hz
  let V : Set (ℝ × ℝ) :=
    (Set.Ioo (sd.X τ.1.castSucc) (sd.X τ.1.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
    ⋂ s ∈ sd.Cross τ.1,
      {p : ℝ × ℝ | if sd.evalSeg s z.1 < z.2 then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1}
  have hV_open : IsOpen V :=
    (isOpen_Ioo.prod isOpen_Ioo).inter (isOpen_biInter_finset fun s _ => sd.isOpen_ite_side_seg _ s)
  have hzV : z ∈ V := by
    refine ⟨⟨⟨hz.1, hz.2.1⟩, ⟨hz.2.2.1, hz.2.2.2.1⟩⟩, Set.mem_iInter₂.mpr fun s hs => ?_⟩
    have hne := hz.2.2.2.2.1 s hs
    split_ifs with hlt
    · exact hlt
    · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
  refine ⟨V, ?_, hV_open, hzV⟩
  intro p hp
  have hp_box := hp.1
  have hp_seg := Set.mem_iInter₂.mp hp.2
  refine ⟨hp_box.1.1, hp_box.1.2, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
  · intro s hs; exact mem_ite_side_ne (hp_seg s hs)
  · have hfilt : (sd.Cross τ.1).filter (fun s => sd.evalSeg s p.1 < p.2) =
        (sd.Cross τ.1).filter (fun s => sd.evalSeg s z.1 < z.2) := by
      ext s; simp only [Finset.mem_filter]
      exact ⟨fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_seg s hs)).mp h⟩,
             fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_seg s hs)).mpr h⟩⟩
    rw [hfilt, hz.2.2.2.2.2]

lemma TrapSet_disjoint {τ1 τ2 : sd.TrapIdx} (hne : τ1 ≠ τ2) :
    Disjoint (sd.TrapSet τ1) (sd.TrapSet τ2) := by
  rw [Set.disjoint_left]
  intro z h1 h2
  apply hne
  have hi : τ1.1 = τ2.1 := sd.strip_eq_of_mem_strip h1.1 h1.2.1 h2.1 h2.2.1
  refine Sigma.ext hi ?_
  rcases τ1 with ⟨i1, j1⟩
  rcases τ2 with ⟨i2, j2⟩
  dsimp only at hi
  subst hi
  exact heq_of_eq (Fin.ext (h1.2.2.2.2.2.symm.trans h2.2.2.2.2.2))

lemma GlueSet_disjoint {g1 g2 : sd.GlueIdx} (hne : g1 ≠ g2) :
    Disjoint (sd.GlueSet g1) (sd.GlueSet g2) := by
  rw [Set.disjoint_left]
  intro z h1 h2
  apply hne
  have hk : g1.1 = g2.1 := sd.xCoord.injective (h1.1.symm.trans h2.1)
  refine Sigma.ext hk ?_
  rcases g1 with ⟨k1, r1⟩
  rcases g2 with ⟨k2, r2⟩
  dsimp only at hk
  subst hk
  exact heq_of_eq (Fin.ext (h1.2.2.2.2.symm.trans h2.2.2.2.2))

lemma TrapSet_disjoint_GlueSet (τ : sd.TrapIdx) (g : sd.GlueIdx) :
    Disjoint (sd.TrapSet τ) (sd.GlueSet g) := by
  rw [Set.disjoint_left]
  intro z hT hG
  exact sd.X_not_in_strip τ.1 g.1 z.1 hT.1 hT.2.1 hG.1

def U_reg (f : sd.Face) : Set (ℝ × ℝ) :=
  (⋃ τ : sd.TrapIdx, if sd.compOf τ = f then sd.TrapSet τ else ∅) ∪
  (⋃ g : sd.GlueIdx, if sd.compOf (sd.leftTrap g) = f then sd.GlueSet g else ∅)

def isIso (k : Fin sd.n) : Prop := sd.LeftSeg k = ∅ ∧ sd.RightSeg k = ∅

noncomputable def isoFace (k : Fin sd.n) : sd.Face :=
  sd.compOf ⟨k.castSucc, ⟨sd.pBelow k, by
    have h1 := sd.pBelow_le_pass k
    have h2 := congrArg Finset.card (sd.Cross_castSucc_eq k)
    have h3 := Finset.card_union_of_disjoint (sd.disjoint_Pass_LeftSeg k)
    omega⟩⟩

def W_reg (f : sd.Face) : Set (ℝ × ℝ) :=
  sd.U_reg f ∪ {z | ∃ k : Fin sd.n, sd.isIso k ∧ sd.isoFace k = f ∧ z = sd.vPt k}

lemma W_reg_nonempty (f : sd.Face) : (sd.W_reg f).Nonempty := by
  obtain ⟨τ, rfl⟩ := Quotient.exists_rep f
  obtain ⟨z, hz⟩ := sd.TrapSet_nonempty τ
  exact ⟨z, Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨τ, by simp [compOf, hz]⟩))⟩

lemma W_reg_disjoint {f1 f2 : sd.Face} (hne : f1 ≠ f2) :
    Disjoint (sd.W_reg f1) (sd.W_reg f2) := by
  rw [Set.disjoint_left]
  intro z h1 h2
  have hnot_vPt_Trap : ∀ (τ : sd.TrapIdx) (k : Fin sd.n), sd.vPt k ∉ sd.TrapSet τ :=
    fun τ k hT => sd.X_not_in_strip τ.1 k (sd.vPt k).1 hT.1 hT.2.1 (sd.vPt_fst k)
  have hnot_vPt_Glue : ∀ (g : sd.GlueIdx) (k : Fin sd.n), sd.vPt k ∉ sd.GlueSet g := by
    intro g k hG
    have hk : k = g.1 := sd.xCoord.injective ((sd.vPt_fst k).symm.trans hG.1)
    subst hk
    exact hG.2.2.2.1 (sd.yCoord g.1) (Finset.mem_insert_self _ _) rfl
  rcases h1 with (h1T | h1G) | ⟨k1, _, hf1, rfl⟩
  · obtain ⟨τ1, hτ1⟩ := Set.mem_iUnion.mp h1T
    split_ifs at hτ1 with hc1
    swap; exact hτ1.elim
    rcases h2 with (h2T | h2G) | ⟨k2, _, _, hk2⟩
    · obtain ⟨τ2, hτ2⟩ := Set.mem_iUnion.mp h2T
      split_ifs at hτ2 with hc2
      swap; exact hτ2.elim
      have hτeq : τ1 = τ2 := by
        by_contra hne'; exact Set.disjoint_left.mp (sd.TrapSet_disjoint hne') hτ1 hτ2
      exact hne (hc1.symm.trans (hτeq ▸ hc2))
    · obtain ⟨g2, hg2⟩ := Set.mem_iUnion.mp h2G
      split_ifs at hg2
      swap; exact hg2.elim
      exact Set.disjoint_left.mp (sd.TrapSet_disjoint_GlueSet τ1 g2) hτ1 hg2
    · exact hnot_vPt_Trap τ1 k2 (hk2 ▸ hτ1)
  · obtain ⟨g1, hg1⟩ := Set.mem_iUnion.mp h1G
    split_ifs at hg1 with hc1
    swap; exact hg1.elim
    rcases h2 with (h2T | h2G) | ⟨k2, _, _, hk2⟩
    · obtain ⟨τ2, hτ2⟩ := Set.mem_iUnion.mp h2T
      split_ifs at hτ2
      swap; exact hτ2.elim
      exact Set.disjoint_left.mp (sd.TrapSet_disjoint_GlueSet τ2 g1) hτ2 hg1
    · obtain ⟨g2, hg2⟩ := Set.mem_iUnion.mp h2G
      split_ifs at hg2 with hc2
      swap; exact hg2.elim
      have hgeq : g1 = g2 := by
        by_contra hne'; exact Set.disjoint_left.mp (sd.GlueSet_disjoint hne') hg1 hg2
      exact hne (hc1.symm.trans (hgeq ▸ hc2))
    · exact hnot_vPt_Glue g1 k2 (hk2 ▸ hg1)
  · rcases h2 with (h2T | h2G) | ⟨k2, _, hf2, hk2⟩
    · obtain ⟨τ2, hτ2⟩ := Set.mem_iUnion.mp h2T
      split_ifs at hτ2
      · exact hnot_vPt_Trap τ2 k1 hτ2
      · exact hτ2.elim
    · obtain ⟨g2, hg2⟩ := Set.mem_iUnion.mp h2G
      split_ifs at hg2
      · exact hnot_vPt_Glue g2 k1 hg2
      · exact hg2.elim
    · have hk : k1 = k2 := sd.vPt_injective hk2
      exact hne (hf1.symm.trans (hk ▸ hf2))

lemma GlueSet_open_nbhd (g : sd.GlueIdx) {z : ℝ × ℝ} (hz : z ∈ sd.GlueSet g) :
    ∃ V : Set (ℝ × ℝ), IsOpen V ∧ z ∈ V ∧
      V ⊆ sd.TrapSet (sd.leftTrap g) ∪ sd.GlueSet g ∪ sd.TrapSet (sd.rightTrap g) := by
  let k := g.1
  have hspec := sd.glueY_spec g
  have hiffQ : ∀ q ∈ sd.Q k, q < z.2 ↔ q < sd.glueY g :=
    filter_lt_eq_of_card_eq hz.2.2.2.1 hspec.2.2.1 (hz.2.2.2.2.trans hspec.2.2.2.symm)
  let V : Set (ℝ × ℝ) :=
    (Set.Ioo (sd.X k.castSucc.castSucc) (sd.X k.succ.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
    (⋂ s ∈ sd.Cross k.castSucc,
      {p : ℝ × ℝ | if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1}) ∩
    (⋂ s ∈ sd.Cross k.succ,
      {p : ℝ × ℝ | if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1}) ∩
    {p : ℝ × ℝ | if sd.yCoord k < z.2 then sd.yCoord k < p.2 else p.2 < sd.yCoord k}
  have hV_open : IsOpen V :=
    (((isOpen_Ioo.prod isOpen_Ioo).inter
      (isOpen_biInter_finset fun s _ => sd.isOpen_ite_side_seg _ s)).inter
      (isOpen_biInter_finset fun s _ => sd.isOpen_ite_side_seg _ s)).inter
      (isOpen_ite_side_const _ _)
  have hxk_L : sd.X k.castSucc.castSucc < sd.xCoord k := by
    rw [← sd.X_vertex k]; exact sd.X_strictMono Fin.castSucc_lt_succ
  have hxk_R : sd.xCoord k < sd.X k.succ.succ := by
    rw [← sd.X_vertex k]; exact sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))
  have hzV : z ∈ V := by
    refine ⟨⟨⟨⟨⟨hz.1.symm ▸ hxk_L, hz.1.symm ▸ hxk_R⟩, ⟨hz.2.1, hz.2.2.1⟩⟩, ?_⟩, ?_⟩, ?_⟩
    · refine Set.mem_iInter₂.mpr fun s hs => ?_
      have hne := hz.2.2.2.1 _ (sd.evalSeg_mem_Q_of_cross_left hs)
      show if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s z.1 < z.2 else z.2 < sd.evalSeg s z.1
      rw [hz.1]
      split_ifs with hlt
      · exact hlt
      · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
    · refine Set.mem_iInter₂.mpr fun s hs => ?_
      have hne := hz.2.2.2.1 _ (sd.evalSeg_mem_Q_of_cross_right hs)
      show if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s z.1 < z.2 else z.2 < sd.evalSeg s z.1
      rw [hz.1]
      split_ifs with hlt
      · exact hlt
      · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
    · have hne := hz.2.2.2.1 (sd.yCoord k) (Finset.mem_insert_self _ _)
      show if sd.yCoord k < z.2 then sd.yCoord k < z.2 else z.2 < sd.yCoord k
      split_ifs with hlt
      · exact hlt
      · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
  refine ⟨V, hV_open, hzV, fun p hp => ?_⟩
  have hp_box := hp.1.1.1
  have hp_L := Set.mem_iInter₂.mp hp.1.1.2
  have hp_R := Set.mem_iInter₂.mp hp.1.2
  have hp_y : if sd.yCoord k < z.2 then sd.yCoord k < p.2 else p.2 < sd.yCoord k := hp.2
  rcases lt_trichotomy p.1 (sd.xCoord k) with hlt | heq | hgt
  · left; left
    refine ⟨hp_box.1.1, by dsimp only [leftTrap]; change p.1 < sd.X ⟨k.1 + 1, _⟩; rwa [sd.X_vertex k],
      hp_box.2.1, hp_box.2.2, ?_, ?_⟩
    · intro s hs; exact mem_ite_side_ne (hp_L s hs)
    · dsimp only [leftTrap]
      congr 1; ext s; simp only [Finset.mem_filter]
      exact ⟨fun ⟨hs, h⟩ => ⟨hs, (hiffQ _ (sd.evalSeg_mem_Q_of_cross_left hs)).mp ((mem_ite_side_lt (hp_L s hs)).mp h)⟩,
             fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_L s hs)).mpr ((hiffQ _ (sd.evalSeg_mem_Q_of_cross_left hs)).mpr h)⟩⟩
  · left; right
    refine ⟨heq, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
    · intro q hq
      rcases Finset.mem_insert.mp hq with rfl | hqP
      · exact mem_ite_side_ne hp_y
      · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
        have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP
        have hps : if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
          hp_L s hsC
        rw [heq] at hps
        exact mem_ite_side_ne hps
    · rw [← hz.2.2.2.2]
      congr 1; ext q; simp only [Finset.mem_filter]
      have hiff : q ∈ sd.Q k → (q < p.2 ↔ q < z.2) := by
        intro hq
        rcases Finset.mem_insert.mp hq with rfl | hqP
        · exact mem_ite_side_lt hp_y
        · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
          have hsC : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP
          have hps : if sd.evalSeg s (sd.xCoord k) < z.2 then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
            hp_L s hsC
          rw [heq] at hps
          exact mem_ite_side_lt hps
      exact ⟨fun ⟨hq, h⟩ => ⟨hq, (hiff hq).mp h⟩, fun ⟨hq, h⟩ => ⟨hq, (hiff hq).mpr h⟩⟩
  · right
    refine ⟨by dsimp only [rightTrap]; change sd.X ⟨k.1 + 1, _⟩ < p.1; rwa [sd.X_vertex k],
      hp_box.1.2, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
    · intro s hs; exact mem_ite_side_ne (hp_R s hs)
    · dsimp only [rightTrap]
      congr 1; ext s; simp only [Finset.mem_filter]
      exact ⟨fun ⟨hs, h⟩ => ⟨hs, (hiffQ _ (sd.evalSeg_mem_Q_of_cross_right hs)).mp ((mem_ite_side_lt (hp_R s hs)).mp h)⟩,
             fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_R s hs)).mpr ((hiffQ _ (sd.evalSeg_mem_Q_of_cross_right hs)).mpr h)⟩⟩

lemma iso_open_nbhd (k : Fin sd.n) (hiso : sd.isIso k) :
    ∃ V : Set (ℝ × ℝ), IsOpen V ∧ sd.vPt k ∈ V ∧ V ⊆ sd.W_reg (sd.isoFace k) := by
  let V : Set (ℝ × ℝ) :=
    (Set.Ioo (sd.X k.castSucc.castSucc) (sd.X k.succ.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
    (⋂ s ∈ sd.Pass k,
      {p : ℝ × ℝ | if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1})
  have hV_open : IsOpen V :=
    (isOpen_Ioo.prod isOpen_Ioo).inter (isOpen_biInter_finset fun s _ => sd.isOpen_ite_side_seg _ s)
  have hxk_L : sd.X k.castSucc.castSucc < sd.xCoord k := by
    rw [← sd.X_vertex k]; exact sd.X_strictMono Fin.castSucc_lt_succ
  have hxk_R : sd.xCoord k < sd.X k.succ.succ := by
    rw [← sd.X_vertex k]; exact sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))
  have hvV : sd.vPt k ∈ V := by
    refine ⟨⟨⟨(sd.vPt_fst k).symm ▸ hxk_L, (sd.vPt_fst k).symm ▸ hxk_R⟩, sd.yCoord_bounds k⟩,
      Set.mem_iInter₂.mpr fun s hs => ?_⟩
    have hs' := hs; simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs'
    have hne := sd.vertex_not_in_open_seg s k (Fin.mk_lt_mk.mpr hs'.1) (Fin.mk_lt_mk.mpr hs'.2)
    show if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s (sd.vPt k).1 < (sd.vPt k).2
         else (sd.vPt k).2 < sd.evalSeg s (sd.vPt k).1
    rw [sd.vPt_fst k]; change if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then
      sd.evalSeg s (sd.xCoord k) < sd.yCoord k else sd.yCoord k < sd.evalSeg s (sd.xCoord k)
    split_ifs with hlt
    · exact hlt
    · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
  have hCL : sd.Cross k.castSucc = sd.Pass k := by rw [sd.Cross_castSucc_eq, hiso.1, Finset.union_empty]
  have hCR : sd.Cross k.succ = sd.Pass k := by rw [sd.Cross_succ_eq, hiso.2, Finset.union_empty]
  have hpbL : sd.pBelow k < (sd.Cross k.castSucc).card + 1 := by
    have := sd.pBelow_le_pass k; rw [hCL]; omega
  have hpbR : sd.pBelow k < (sd.Cross k.succ).card + 1 := by
    have := sd.pBelow_le_pass k; rw [hCR]; omega
  have hvg := sd.vertex_glue_traps k
  have hcompB := sd.compOf_leftTrap_eq_rightTrap (sd.gBotV k)
  rw [hvg.1, hvg.2.1] at hcompB
  have hcompT : sd.compOf (sd.leftTrap (sd.gTopV k)) = sd.isoFace k := by
    rw [hvg.2.2.1]
    unfold isoFace
    congr 1; refine Sigma.ext rfl (heq_of_eq (Fin.ext ?_))
    simp [hiso.1]
  refine ⟨V, hV_open, hvV, fun p hp => ?_⟩
  have hp_box := hp.1
  have hp_P := Set.mem_iInter₂.mp hp.2
  rcases lt_trichotomy p.1 (sd.xCoord k) with hlt | heq | hgt
  · left; left
    refine Set.mem_iUnion.mpr ⟨⟨k.castSucc, ⟨sd.pBelow k, hpbL⟩⟩, ?_⟩
    simp only [isoFace, ite_true]
    refine ⟨hp_box.1.1, by change p.1 < sd.X ⟨k.1 + 1, _⟩; rwa [sd.X_vertex k], hp_box.2.1, hp_box.2.2, ?_, ?_⟩
    · intro s hs; rw [hCL] at hs; exact mem_ite_side_ne (hp_P s hs)
    · dsimp only; rw [hCL]; unfold pBelow; congr 1; ext s; simp only [Finset.mem_filter]
      exact ⟨fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_P s hs)).mp h⟩,
             fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_P s hs)).mpr h⟩⟩
  · rcases lt_trichotomy p.2 (sd.yCoord k) with hylt | hyeq | hygt
    · left; right
      refine Set.mem_iUnion.mpr ⟨sd.gBotV k, ?_⟩
      have hc : sd.compOf (sd.leftTrap (sd.gBotV k)) = sd.isoFace k := by rw [hvg.1]; rfl
      simp only [hc, ite_true]
      refine ⟨heq, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
      · intro q hq
        dsimp only [gBotV] at hq
        rcases Finset.mem_insert.mp hq with rfl | hqP
        · exact hylt.ne'
        · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
          have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
            hp_P s hsP
          rw [heq] at hps; exact mem_ite_side_ne hps
      · dsimp only [gBotV]
        rw [← sd.card_Q_filter_lt_yCoord k]
        congr 1; ext q; simp only [Finset.mem_filter]
        constructor
        · rintro ⟨hq, hqp⟩
          rcases Finset.mem_insert.mp hq with rfl | hqP
          · linarith
          · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
            have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
              hp_P s hsP
            rw [heq] at hps; exact ⟨hq, (mem_ite_side_lt hps).mp hqp⟩
        · rintro ⟨hq, hqy⟩
          rcases Finset.mem_insert.mp hq with rfl | hqP
          · exact (lt_irrefl _ hqy).elim
          · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
            have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
              hp_P s hsP
            rw [heq] at hps; exact ⟨hq, (mem_ite_side_lt hps).mpr hqy⟩
    · right
      exact ⟨k, hiso, rfl, Prod.ext (heq.trans (sd.vPt_fst k).symm) hyeq⟩
    · left; right
      refine Set.mem_iUnion.mpr ⟨sd.gTopV k, ?_⟩
      simp only [hcompT, ite_true]
      refine ⟨heq, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
      · intro q hq
        dsimp only [gTopV] at hq
        rcases Finset.mem_insert.mp hq with rfl | hqP
        · exact hygt.ne
        · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
          have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
            hp_P s hsP
          rw [heq] at hps; exact mem_ite_side_ne hps
      · dsimp only [gTopV]
        have hfilt : (sd.Q k).filter (· < p.2) = insert (sd.yCoord k) ((sd.Q k).filter (· < sd.yCoord k)) := by
          ext q; simp only [Finset.mem_filter, Finset.mem_insert]
          constructor
          · rintro ⟨hq, hqp⟩
            rcases Finset.mem_insert.mp hq with rfl | hqP
            · exact Or.inl rfl
            · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
              have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                hp_P s hsP
              rw [heq] at hps; exact Or.inr ⟨hq, (mem_ite_side_lt hps).mp hqp⟩
          · rintro (rfl | ⟨hq, hqy⟩)
            · exact ⟨Finset.mem_insert_self _ _, hygt⟩
            · rcases Finset.mem_insert.mp hq with rfl | hqP
              · exact (lt_irrefl _ hqy).elim
              · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
                have hps : if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                  hp_P s hsP
                rw [heq] at hps; exact ⟨hq, (mem_ite_side_lt hps).mpr hqy⟩
        rw [hfilt, Finset.card_insert_of_notMem (by simp), sd.card_Q_filter_lt_yCoord]
  · left; left
    refine Set.mem_iUnion.mpr ⟨⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩, ?_⟩
    have hc : sd.compOf ⟨k.succ, ⟨sd.pBelow k, hpbR⟩⟩ = sd.isoFace k := hcompB.symm
    simp only [hc, ite_true]
    refine ⟨by change sd.X ⟨k.1 + 1, _⟩ < p.1; rwa [sd.X_vertex k], hp_box.1.2, hp_box.2.1, hp_box.2.2, ?_, ?_⟩
    · intro s hs; rw [hCR] at hs; exact mem_ite_side_ne (hp_P s hs)
    · dsimp only; rw [hCR]; unfold pBelow; congr 1; ext s; simp only [Finset.mem_filter]
      exact ⟨fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_P s hs)).mp h⟩,
             fun ⟨hs, h⟩ => ⟨hs, (mem_ite_side_lt (hp_P s hs)).mpr h⟩⟩

lemma isOpen_W_reg (f : sd.Face) : IsOpen (sd.W_reg f) := by
  rw [isOpen_iff_forall_mem_open]
  intro z hz
  rcases hz with (hT | hG) | ⟨k, hiso, hf, rfl⟩
  · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
    split_ifs at hτ with hc
    · exact ⟨sd.TrapSet τ, fun p hp => Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨τ, by simp [hc, hp]⟩)),
        sd.TrapSet_open τ, hτ⟩
    · exact hτ.elim
  · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
    split_ifs at hg with hc
    swap; exact hg.elim
    obtain ⟨V, hVo, hzV, hVsub⟩ := sd.GlueSet_open_nbhd g hg
    refine ⟨V, fun p hp => ?_, hVo, hzV⟩
    rcases hVsub hp with (hpL | hpG) | hpR
    · exact Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨sd.leftTrap g, by simp [hc, hpL]⟩))
    · exact Or.inl (Or.inr (Set.mem_iUnion.mpr ⟨g, by simp [hc, hpG]⟩))
    · have hcR : sd.compOf (sd.rightTrap g) = f := (sd.compOf_leftTrap_eq_rightTrap g).symm.trans hc
      exact Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨sd.rightTrap g, by simp [hcR, hpR]⟩))
  · obtain ⟨V, hVo, hvV, hVsub⟩ := sd.iso_open_nbhd k hiso
    exact ⟨V, hf ▸ hVsub, hVo, hvV⟩

-- Define B_f, Ω_f, and show W_reg f ⊆ Ω_f and IsOpen (Ω_f \ W_reg f)!
noncomputable def B_face (f : sd.Face) : Finset H.edgeSet :=
  Finset.univ.filter fun e =>
    sd.faceAbove (sd.edgeRep e) = f ∨ sd.faceBelow (sd.edgeRep e) = f

def edgeUnion (e : H.edgeSet) : Set (ℝ × ℝ) :=
  ⋃ (i : ℕ) (hi : i + 1 < (sd.d.edgePath e).length),
    segment ℝ ((sd.d.edgePath e)[i]'(by omega)) ((sd.d.edgePath e)[i + 1]'hi)

def Omega_face (f : sd.Face) : Set (ℝ × ℝ) :=
  sd.R_open \ ⋃ e ∈ sd.B_face f, sd.edgeUnion e

lemma mem_edgeUnion_iff (e : H.edgeSet) (z : ℝ × ℝ) :
    z ∈ sd.edgeUnion e ↔ ∃ i : Fin ((sd.d.edgePath e).length - 1), z ∈ sd.segSet ⟨e, i⟩ := by
  simp only [edgeUnion, Set.mem_iUnion]
  constructor
  · rintro ⟨i, hi, hzi⟩
    exact ⟨⟨i, by omega⟩, (sd.segSet_eq_path_seg ⟨e, ⟨i, by omega⟩⟩).symm ▸ hzi⟩
  · rintro ⟨⟨i, hi⟩, hzi⟩
    have hlt : i + 1 < (sd.d.edgePath e).length := by omega
    exact ⟨i, hlt, (sd.segSet_eq_path_seg ⟨e, ⟨i, hi⟩⟩) ▸ hzi⟩

lemma W_reg_subset_R_open (f : sd.Face) : sd.W_reg f ⊆ sd.R_open := by
  intro z hz
  rcases hz with (hT | hG) | ⟨k, _, _, rfl⟩
  · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
    split_ifs at hτ
    swap; exact hτ.elim
    have h0 : sd.X 0 ≤ sd.X τ.1.castSucc := sd.X_strictMono.monotone (Fin.zero_le _)
    have h1 : sd.X τ.1.succ ≤ sd.X (Fin.last (sd.n + 1)) :=
      sd.X_strictMono.monotone (Fin.le_last _)
    exact ⟨⟨h0.trans_lt hτ.1, hτ.2.1.trans_le h1⟩, ⟨hτ.2.2.1, hτ.2.2.2.1⟩⟩
  · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
    split_ifs at hg
    swap; exact hg.elim
    have h0 : sd.X 0 < sd.xCoord g.1 := by
      rw [← sd.X_vertex g.1]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp))
    have h1 : sd.xCoord g.1 < sd.X (Fin.last (sd.n + 1)) := by
      rw [← sd.X_vertex g.1]
      exact sd.X_strictMono (Fin.lt_def.mpr (by simp only [Fin.val_last]; have := g.1.2; omega))
    exact ⟨⟨hg.1.symm ▸ h0, hg.1.symm ▸ h1⟩, ⟨hg.2.1, hg.2.2.1⟩⟩
  · have h0 : sd.X 0 < sd.xCoord k := by
      rw [← sd.X_vertex k]; exact sd.X_strictMono (Fin.lt_def.mpr (by simp))
    have h1 : sd.xCoord k < sd.X (Fin.last (sd.n + 1)) := by
      rw [← sd.X_vertex k]
      exact sd.X_strictMono (Fin.lt_def.mpr (by simp only [Fin.val_last]; have := k.2; omega))
    exact ⟨⟨(sd.vPt_fst k).symm ▸ h0, (sd.vPt_fst k).symm ▸ h1⟩, sd.yCoord_bounds k⟩

lemma W_reg_disjoint_segSet (f : sd.Face) (s : sd.Seg) : Disjoint (sd.W_reg f) (sd.segSet s) := by
  rw [Set.disjoint_left]
  intro z hzW hzs
  rw [sd.mem_segSet_iff] at hzs
  rcases hzW with (hT | hG) | ⟨k, hiso, _, rfl⟩
  · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
    split_ifs at hτ
    swap; exact hτ.elim
    have hsC : s ∈ sd.Cross τ.1 := by
      simp only [Cross, Finset.mem_filter, Finset.mem_univ, true_and]
      have h1 : (sd.sLeft s).1 < τ.1.1 := by
        by_contra hge
        have hle : sd.X τ.1.succ ≤ sd.xCoord (sd.sLeft s) := by
          rw [← sd.X_vertex (sd.sLeft s)]
          exact sd.X_strictMono.monotone (Fin.le_def.mpr (by simp; omega))
        linarith [hτ.2.1, hzs.1]
      have h2 : τ.1.1 ≤ (sd.sRight s).1 := by
        by_contra hgt
        have hle : sd.xCoord (sd.sRight s) ≤ sd.X τ.1.castSucc := by
          rw [← sd.X_vertex (sd.sRight s)]
          exact sd.X_strictMono.monotone (Fin.le_def.mpr (by simp; omega))
        linarith [hτ.1, hzs.2.1]
      exact ⟨h1, h2⟩
    exact hτ.2.2.2.2.1 s hsC hzs.2.2.symm
  · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
    split_ifs at hg
    swap; exact hg.elim
    rw [hg.1] at hzs
    have hL : sd.sLeft s ≤ g.1 := sd.xCoord.le_iff_le.mp hzs.1
    have hR : g.1 ≤ sd.sRight s := sd.xCoord.le_iff_le.mp hzs.2.1
    by_cases h1 : sd.sLeft s = g.1
    · rw [← h1, sd.evalSeg_left, h1] at hzs
      exact hg.2.2.2.1 (sd.yCoord g.1) (Finset.mem_insert_self _ _) hzs.2.2.symm
    · by_cases h2 : sd.sRight s = g.1
      · rw [← h2, sd.evalSeg_right, h2] at hzs
        exact hg.2.2.2.1 (sd.yCoord g.1) (Finset.mem_insert_self _ _) hzs.2.2.symm
      · have hsP : s ∈ sd.Pass g.1 := by
          simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and]
          exact ⟨Fin.lt_def.mp (lt_of_le_of_ne hL h1), Fin.lt_def.mp (lt_of_le_of_ne hR (Ne.symm h2))⟩
        exact hg.2.2.2.1 _ (Finset.mem_insert_of_mem (Finset.mem_image.mpr ⟨s, hsP, rfl⟩)) hzs.2.2.symm
  · rw [sd.vPt_fst k] at hzs
    have hL : sd.sLeft s ≤ k := sd.xCoord.le_iff_le.mp hzs.1
    have hR : k ≤ sd.sRight s := sd.xCoord.le_iff_le.mp hzs.2.1
    by_cases h1 : sd.sLeft s = k
    · have : s ∈ sd.RightSeg k := by simp [RightSeg, h1]
      rw [hiso.2] at this; exact Finset.notMem_empty s this
    · by_cases h2 : sd.sRight s = k
      · have : s ∈ sd.LeftSeg k := by simp [LeftSeg, h2]
        rw [hiso.1] at this; exact Finset.notMem_empty s this
      · exact sd.vertex_not_in_open_seg s k (lt_of_le_of_ne hL h1) (lt_of_le_of_ne hR (Ne.symm h2)) hzs.2.2.symm

lemma W_reg_subset_Omega (f : sd.Face) : sd.W_reg f ⊆ sd.Omega_face f := by
  intro z hz
  refine ⟨sd.W_reg_subset_R_open f hz, fun hmem => ?_⟩
  obtain ⟨e, _, hze⟩ := Set.mem_iUnion₂.mp hmem
  obtain ⟨i, hzi⟩ := (sd.mem_edgeUnion_iff e z).mp hze
  exact Set.disjoint_left.mp (sd.W_reg_disjoint_segSet f ⟨e, i⟩) hz hzi

lemma mem_B_face_of_seg_face {f : sd.Face} {s : sd.Seg}
    (h : sd.faceAbove s = f ∨ sd.faceBelow s = f) : s.1 ∈ sd.B_face f := by
  simp only [B_face, Finset.mem_filter, Finset.mem_univ, true_and]
  have hsym := sd.seg_sides_eq_edgeRep s
  have hmem : f ∈ s(sd.faceAbove s, sd.faceBelow s) := by
    rw [Sym2.mem_iff]; exact h.imp Eq.symm Eq.symm
  rw [hsym, Sym2.mem_iff] at hmem
  exact hmem.imp Eq.symm Eq.symm

-- Key clopenness lemma: Ω_f \ W_reg f is open in ℝ × ℝ!
lemma isOpen_Omega_sdiff_W_reg (f : sd.Face) : IsOpen (sd.Omega_face f \ sd.W_reg f) := by
  -- Suffices to show: for every z ∈ Ω_f \ W_reg f, there is open V ∋ z with V ⊆ R_open and Disjoint V (W_reg f)
  -- Wait: if V is open, z ∈ V, V ∩ W_reg f = ∅, then V ∩ Ω_f isn't necessarily open if Ω_f isn't open?
  -- WAIT: Ω_f IS OPEN because ⋃_{e ∈ B_f} edgeUnion e is a FINITE union of closed segments!
  have hOmega_open : IsOpen (sd.Omega_face f) := by
    refine sd.isOpen_R_open.sdiff ?_
    refine isClosed_biUnion_finset fun e _ => ?_
    have heq : sd.edgeUnion e = ⋃ i : Fin ((sd.d.edgePath e).length - 1), sd.segSet ⟨e, i⟩ := by
      ext z; rw [sd.mem_edgeUnion_iff, Set.mem_iUnion]
    rw [heq]
    refine isClosed_iUnion_of_finite fun i => ?_
    unfold segSet
    rw [segment_eq_image_lineMap]
    exact (isCompact_Icc.image AffineMap.lineMap_continuous).isClosed
  rw [isOpen_iff_forall_mem_open]
  intro z ⟨hzO, hzNotW⟩
  suffices hV : ∃ V : Set (ℝ × ℝ), IsOpen V ∧ z ∈ V ∧ Disjoint V (sd.W_reg f) by
    obtain ⟨V, hVo, hzV, hVdisj⟩ := hV
    exact ⟨V ∩ sd.Omega_face f, fun p ⟨hpV, hpO⟩ => ⟨hpO, Set.disjoint_left.mp hVdisj hpV⟩,
      hVo.inter hOmega_open, ⟨hzV, hzO⟩⟩
  -- Locate z inside R_open: either on a vertical line xCoord k, or in an open strip i!
  by_cases hx_vert : ∃ k : Fin sd.n, z.1 = sd.xCoord k
  · obtain ⟨k, hxk⟩ := hx_vert
    by_cases hy_vert : z.2 = sd.yCoord k
    · -- z = vPt k!
      have hz_eq : z = sd.vPt k := Prod.ext (hxk.trans (sd.vPt_fst k).symm) hy_vert
      by_cases hiso : sd.isIso k
      · -- Isolated vertex with isoFace k ≠ f
        have hfne : sd.isoFace k ≠ f := fun heq => hzNotW (Or.inr ⟨k, hiso, heq, hz_eq⟩)
        obtain ⟨V, hVo, hvV, hVsub⟩ := sd.iso_open_nbhd k hiso
        exact ⟨V, hVo, hz_eq ▸ hvV, (sd.W_reg_disjoint hfne).mono_left hVsub⟩
      · -- Non-isolated vertex: all incident segments have parent ∉ B_face f!
        have hnoniso : (sd.LeftSeg k ∪ sd.RightSeg k).Nonempty := by
          by_contra hemp
          rw [Finset.not_nonempty_iff_eq_empty, Finset.union_eq_empty] at hemp
          exact hiso hemp
        have hinc_ne : ∀ s ∈ sd.LeftSeg k ∪ sd.RightSeg k,
            sd.faceAbove s ≠ f ∧ sd.faceBelow s ≠ f := by
          intro s hs
          have hzs : z ∈ sd.segSet s := by
            rw [sd.mem_segSet_iff, hxk, hy_vert]
            rcases Finset.mem_union.mp hs with hsL | hsR
            · simp only [LeftSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsL
              exact ⟨(sd.xCoord_strictMono (hsL ▸ sd.sLeft_lt_sRight s)).le,
                hsL ▸ le_rfl, (hsL ▸ sd.evalSeg_right s).symm⟩
            · simp only [RightSeg, Finset.mem_filter, Finset.mem_univ, true_and] at hsR
              exact ⟨hsR ▸ le_rfl, (sd.xCoord_strictMono (hsR ▸ sd.sLeft_lt_sRight s)).le,
                (hsR ▸ sd.evalSeg_left s).symm⟩
          have hs_notB : s.1 ∉ sd.B_face f := fun hsB =>
            hzO.2 (Set.mem_iUnion₂.mpr ⟨s.1, hsB, (sd.mem_edgeUnion_iff s.1 z).mpr ⟨s.2, hzs⟩⟩)
          exact ⟨fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inl h)),
                 fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inr h))⟩
        let V : Set (ℝ × ℝ) :=
          (Set.Ioo (sd.X k.castSucc.castSucc) (sd.X k.succ.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
          (⋂ s ∈ sd.Pass k,
            {p : ℝ × ℝ | if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1})
        have hV_open : IsOpen V :=
          (isOpen_Ioo.prod isOpen_Ioo).inter (isOpen_biInter_finset fun s _ => sd.isOpen_ite_side_seg _ s)
        have hxk_L : sd.X k.castSucc.castSucc < sd.xCoord k := by
          rw [← sd.X_vertex k]; exact sd.X_strictMono Fin.castSucc_lt_succ
        have hxk_R : sd.xCoord k < sd.X k.succ.succ := by
          rw [← sd.X_vertex k]; exact sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))
        have hzV : z ∈ V := by
          refine ⟨⟨⟨hxk.symm ▸ hxk_L, hxk.symm ▸ hxk_R⟩, hy_vert.symm ▸ sd.yCoord_bounds k⟩,
            Set.mem_iInter₂.mpr fun s hs => ?_⟩
          have hs' := hs; simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs'
          have hne := sd.vertex_not_in_open_seg s k (Fin.mk_lt_mk.mpr hs'.1) (Fin.mk_lt_mk.mpr hs'.2)
          show if sd.evalSeg s (sd.xCoord k) < sd.yCoord k then sd.evalSeg s z.1 < z.2 else z.2 < sd.evalSeg s z.1
          rw [hxk, hy_vert]
          split_ifs with hlt
          · exact hlt
          · exact lt_of_le_of_ne (le_of_not_gt hlt) hne.symm
        refine ⟨V, hV_open, hzV, Set.disjoint_left.mpr fun p hpV hpW => ?_⟩
        have hp_box := hpV.1
        have hp_P := Set.mem_iInter₂.mp hpV.2
        rcases hpW with (hT | hG) | ⟨k', hk'iso, _, hpk'⟩
        · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
          split_ifs at hτ with hcf
          swap; exact hτ.elim
          have hτ1 : τ.1 = k.castSucc ∨ τ.1 = k.succ :=
            sd.strip_eq_of_mem_vertex_box hτ.1 hτ.2.1 hp_box.1.1 hp_box.1.2
          rcases hτ1 with hτL | hτR
          · rcases τ with ⟨i, j⟩; dsimp only at hτL; subst hτL
            have hsub1 : ((sd.Pass k).filter fun s => sd.evalSeg s (sd.xCoord k) < sd.yCoord k) ⊆
                ((sd.Cross k.castSucc).filter fun s => sd.evalSeg s p.1 < p.2) := by
              intro s hs; obtain ⟨hsP, hlt⟩ := Finset.mem_filter.mp hs
              exact Finset.mem_filter.mpr ⟨sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP,
                (mem_ite_side_lt (hp_P s hsP)).mpr hlt⟩
            have hsub2 : ((sd.Cross k.castSucc).filter fun s => sd.evalSeg s p.1 < p.2) ⊆
                ((sd.Pass k).filter fun s => sd.evalSeg s (sd.xCoord k) < sd.yCoord k) ∪ sd.LeftSeg k := by
              intro s hs; obtain ⟨hsC, hlt⟩ := Finset.mem_filter.mp hs
              rw [sd.Cross_castSucc_eq] at hsC
              rcases Finset.mem_union.mp hsC with hsP | hsL
              · exact Finset.mem_union_left _ (Finset.mem_filter.mpr ⟨hsP, (mem_ite_side_lt (hp_P s hsP)).mp hlt⟩)
              · exact Finset.mem_union_right _ hsL
            have hj1 : sd.pBelow k ≤ j.1 := by
              have := Finset.card_le_card hsub1; rw [hτ.2.2.2.2.2] at this; exact this
            have hj2 : j.1 ≤ sd.pBelow k + (sd.LeftSeg k).card := by
              have := Finset.card_le_card hsub2
              rw [hτ.2.2.2.2.2, Finset.card_union_of_disjoint ((sd.disjoint_Pass_LeftSeg k).mono_left (Finset.filter_subset _ _))] at this
              exact this
            obtain ⟨s, hs_inc, hs_face⟩ := sd.vertex_sector_faces_left k hnoniso j hj1 hj2
            rw [hcf] at hs_face
            rcases hs_face with h | h
            · exact (hinc_ne s hs_inc).1 h.symm
            · exact (hinc_ne s hs_inc).2 h.symm
          · rcases τ with ⟨i, j⟩; dsimp only at hτR; subst hτR
            have hsub1 : ((sd.Pass k).filter fun s => sd.evalSeg s (sd.xCoord k) < sd.yCoord k) ⊆
                ((sd.Cross k.succ).filter fun s => sd.evalSeg s p.1 < p.2) := by
              intro s hs; obtain ⟨hsP, hlt⟩ := Finset.mem_filter.mp hs
              exact Finset.mem_filter.mpr ⟨sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hsP,
                (mem_ite_side_lt (hp_P s hsP)).mpr hlt⟩
            have hsub2 : ((sd.Cross k.succ).filter fun s => sd.evalSeg s p.1 < p.2) ⊆
                ((sd.Pass k).filter fun s => sd.evalSeg s (sd.xCoord k) < sd.yCoord k) ∪ sd.RightSeg k := by
              intro s hs; obtain ⟨hsC, hlt⟩ := Finset.mem_filter.mp hs
              rw [sd.Cross_succ_eq] at hsC
              rcases Finset.mem_union.mp hsC with hsP | hsR
              · exact Finset.mem_union_left _ (Finset.mem_filter.mpr ⟨hsP, (mem_ite_side_lt (hp_P s hsP)).mp hlt⟩)
              · exact Finset.mem_union_right _ hsR
            have hj1 : sd.pBelow k ≤ j.1 := by
              have := Finset.card_le_card hsub1; rw [hτ.2.2.2.2.2] at this; exact this
            have hj2 : j.1 ≤ sd.pBelow k + (sd.RightSeg k).card := by
              have := Finset.card_le_card hsub2
              rw [hτ.2.2.2.2.2, Finset.card_union_of_disjoint ((sd.disjoint_Pass_RightSeg k).mono_left (Finset.filter_subset _ _))] at this
              exact this
            obtain ⟨s, hs_inc, hs_face⟩ := sd.vertex_sector_faces_right k hnoniso j hj1 hj2
            rw [hcf] at hs_face
            rcases hs_face with h | h
            · exact (hinc_ne s hs_inc).1 h.symm
            · exact (hinc_ne s hs_inc).2 h.symm
        · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
          split_ifs at hg with hcf
          swap; exact hg.elim
          have hgk : g.1 = k := sd.vertex_eq_of_mem_vertex_box hg.1 hp_box.1.1 hp_box.1.2
          rcases g with ⟨kg, r⟩; dsimp only at hgk; subst hgk
          have hr_cases : r.1 = sd.pBelow kg ∨ r.1 = sd.pBelow kg + 1 := by
            have hne_y := hg.2.2.2.1 (sd.yCoord kg) (Finset.mem_insert_self _ _)
            rcases lt_or_gt_of_ne hne_y with hy_lt | hy_gt
            · right
              have hfilt : (sd.Q kg).filter (· < p.2) =
                  insert (sd.yCoord kg) ((sd.Q kg).filter (· < sd.yCoord kg)) := by
                ext q; simp only [Finset.mem_filter, Finset.mem_insert]
                constructor
                · rintro ⟨hq, hqp⟩
                  rcases Finset.mem_insert.mp hq with rfl | hqP
                  · exact Or.inl rfl
                  · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
                    have hps : if sd.evalSeg s (sd.xCoord kg) < sd.yCoord kg then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                      hp_P s hsP
                    rw [hg.1] at hps; exact Or.inr ⟨hq, (mem_ite_side_lt hps).mp hqp⟩
                · rintro (rfl | ⟨hq, hqy⟩)
                  · exact ⟨Finset.mem_insert_self _ _, hy_lt⟩
                  · rcases Finset.mem_insert.mp hq with rfl | hqP
                    · exact (lt_irrefl _ hqy).elim
                    · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
                      have hps : if sd.evalSeg s (sd.xCoord kg) < sd.yCoord kg then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                        hp_P s hsP
                      rw [hg.1] at hps; exact ⟨hq, (mem_ite_side_lt hps).mpr hqy⟩
              have hc := hg.2.2.2.2
              rw [hfilt, Finset.card_insert_of_notMem (by simp), sd.card_Q_filter_lt_yCoord] at hc
              exact hc.symm
            · left
              have hfilt : (sd.Q kg).filter (· < p.2) = (sd.Q kg).filter (· < sd.yCoord kg) := by
                ext q; simp only [Finset.mem_filter]
                constructor
                · rintro ⟨hq, hqp⟩
                  rcases Finset.mem_insert.mp hq with rfl | hqP
                  · linarith
                  · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
                    have hps : if sd.evalSeg s (sd.xCoord kg) < sd.yCoord kg then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                      hp_P s hsP
                    rw [hg.1] at hps; exact ⟨hq, (mem_ite_side_lt hps).mp hqp⟩
                · rintro ⟨hq, hqy⟩
                  rcases Finset.mem_insert.mp hq with rfl | hqP
                  · exact (lt_irrefl _ hqy).elim
                  · obtain ⟨s, hsP, rfl⟩ := Finset.mem_image.mp hqP
                    have hps : if sd.evalSeg s (sd.xCoord kg) < sd.yCoord kg then sd.evalSeg s p.1 < p.2 else p.2 < sd.evalSeg s p.1 :=
                      hp_P s hsP
                    rw [hg.1] at hps; exact ⟨hq, (mem_ite_side_lt hps).mpr hqy⟩
              have hc := hg.2.2.2.2
              rw [hfilt, sd.card_Q_filter_lt_yCoord] at hc
              exact hc.symm
          have hvg := sd.vertex_glue_traps kg
          rcases hr_cases with hr0 | hr1
          · have hgeq : (⟨kg, r⟩ : sd.GlueIdx) = sd.gBotV kg := Sigma.ext rfl (heq_of_eq (Fin.ext hr0))
            rw [hgeq, hvg.1] at hcf
            obtain ⟨s, hs_inc, hs_face⟩ := sd.vertex_sector_faces_left kg hnoniso ⟨sd.pBelow kg, _⟩ le_rfl (Nat.le_add_right _ _)
            rw [hcf] at hs_face
            rcases hs_face with h | h; exact (hinc_ne s hs_inc).1 h.symm; exact (hinc_ne s hs_inc).2 h.symm
          · have hgeq : (⟨kg, r⟩ : sd.GlueIdx) = sd.gTopV kg := Sigma.ext rfl (heq_of_eq (Fin.ext hr1))
            rw [hgeq, hvg.2.2.1] at hcf
            obtain ⟨s, hs_inc, hs_face⟩ := sd.vertex_sector_faces_left kg hnoniso
              ⟨sd.pBelow kg + (sd.LeftSeg kg).card, _⟩ (Nat.le_add_right _ _) le_rfl
            rw [hcf] at hs_face
            rcases hs_face with h | h; exact (hinc_ne s hs_inc).1 h.symm; exact (hinc_ne s hs_inc).2 h.symm
        · have hk' : k' = k := sd.vertex_eq_of_mem_vertex_box (by rw [hpk', sd.vPt_fst]) hp_box.1.1 hp_box.1.2
          subst hk'; exact hiso hk'iso
    · -- z.1 = xCoord k, z.2 ≠ yCoord k: either z ∈ GlueSet g, or z lies on some passing segment s ∈ Pass k!
      by_cases hzQ : z.2 ∈ sd.Q k
      · -- z.2 = evalSeg s (xCoord k) for a unique s ∈ Pass k
        rcases Finset.mem_insert.mp hzQ with hyeq | hqP
        · exact (hy_vert hyeq).elim
        obtain ⟨s, hsP, hsz⟩ := Finset.mem_image.mp hqP
        have hzs : z ∈ sd.segSet s := by
          rw [sd.mem_segSet_iff, hxk]
          have hs' := hsP; simp only [Pass, Finset.mem_filter, Finset.mem_univ, true_and] at hs'
          exact ⟨(sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs'.1)).le,
                 (sd.xCoord_strictMono (Fin.mk_lt_mk.mpr hs'.2)).le, hsz.symm⟩
        have hs_notB : s.1 ∉ sd.B_face f := fun hsB =>
          hzO.2 (Set.mem_iUnion₂.mpr ⟨s.1, hsB, (sd.mem_edgeUnion_iff s.1 z).mpr ⟨s.2, hzs⟩⟩)
        have hfa_ne : sd.faceAbove s ≠ f := fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inl h))
        have hfb_ne : sd.faceBelow s ≠ f := fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inr h))
        let V : Set (ℝ × ℝ) :=
          (Set.Ioo (sd.X k.castSucc.castSucc) (sd.X k.succ.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
          (⋂ t ∈ (sd.Cross k.castSucc).erase s,
            {p : ℝ × ℝ | if sd.evalSeg t (sd.xCoord k) < z.2 then sd.evalSeg t p.1 < p.2 else p.2 < sd.evalSeg t p.1}) ∩
          (⋂ t ∈ (sd.Cross k.succ).erase s,
            {p : ℝ × ℝ | if sd.evalSeg t (sd.xCoord k) < z.2 then sd.evalSeg t p.1 < p.2 else p.2 < sd.evalSeg t p.1}) ∩
          {p : ℝ × ℝ | if sd.yCoord k < z.2 then sd.yCoord k < p.2 else p.2 < sd.yCoord k}
        have hV_open : IsOpen V :=
          (((isOpen_Ioo.prod isOpen_Ioo).inter
            (isOpen_biInter_finset fun t _ => sd.isOpen_ite_side_seg _ t)).inter
            (isOpen_biInter_finset fun t _ => sd.isOpen_ite_side_seg _ t)).inter
            (isOpen_ite_side_const _ _)
        have hxk_L : sd.X k.castSucc.castSucc < sd.xCoord k := by
          rw [← sd.X_vertex k]; exact sd.X_strictMono Fin.castSucc_lt_succ
        have hxk_R : sd.xCoord k < sd.X k.succ.succ := by
          rw [← sd.X_vertex k]; exact sd.X_strictMono (Fin.castSucc_lt_succ (i := k.succ))
        have hzV : z ∈ V := by
          refine ⟨⟨⟨⟨⟨hxk.symm ▸ hxk_L, hxk.symm ▸ hxk_R⟩, hzO.1.2⟩, ?_⟩, ?_⟩, ?_⟩
          · refine Set.mem_iInter₂.mpr fun t ht => ?_
            obtain ⟨hts, htC⟩ := Finset.mem_erase.mp ht
            have hne := sd.evalSeg_ne_at_pass hsP (Or.inl htC) hts
            show if sd.evalSeg t (sd.xCoord k) < z.2 then sd.evalSeg t z.1 < z.2 else z.2 < sd.evalSeg t z.1
            rw [hxk]
            split_ifs with hlt
            · exact hlt
            · exact lt_of_le_of_ne (le_of_not_gt hlt) (hsz ▸ hne).symm
          · refine Set.mem_iInter₂.mpr fun t ht => ?_
            obtain ⟨hts, htC⟩ := Finset.mem_erase.mp ht
            have hne := sd.evalSeg_ne_at_pass hsP (Or.inr htC) hts
            show if sd.evalSeg t (sd.xCoord k) < z.2 then sd.evalSeg t z.1 < z.2 else z.2 < sd.evalSeg t z.1
            rw [hxk]
            split_ifs with hlt
            · exact hlt
            · exact lt_of_le_of_ne (le_of_not_gt hlt) (hsz ▸ hne).symm
          · show if sd.yCoord k < z.2 then sd.yCoord k < z.2 else z.2 < sd.yCoord k
            split_ifs with hlt
            · exact hlt
            · exact lt_of_le_of_ne (le_of_not_gt hlt) hy_vert
        refine ⟨V, hV_open, hzV, Set.disjoint_left.mpr fun p hpV hpW => ?_⟩
        have hp_box := hpV.1.1.1
        have hp_L := Set.mem_iInter₂.mp hpV.1.1.2
        have hp_R := Set.mem_iInter₂.mp hpV.1.2
        have hp_y : if sd.yCoord k < z.2 then sd.yCoord k < p.2 else p.2 < sd.yCoord k := hpV.2
        have hsCL : s ∈ sd.Cross k.castSucc := sd.Cross_castSucc_eq k ▸ Finset.mem_union_left _ hsP
        have hsCR : s ∈ sd.Cross k.succ := sd.Cross_succ_eq k ▸ Finset.mem_union_left _ hsP
        rcases hpW with (hT | hG) | ⟨k', _, _, hpk'⟩
        · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
          split_ifs at hτ with hcf
          swap; exact hτ.elim
          have hτ1 : τ.1 = k.castSucc ∨ τ.1 = k.succ :=
            sd.strip_eq_of_mem_vertex_box hτ.1 hτ.2.1 hp_box.1.1 hp_box.1.2
          rcases hτ1 with hτL | hτR
          · rcases τ with ⟨i, j⟩; dsimp only at hτL; subst hτL
            have hbase : ((sd.Cross k.castSucc).filter fun t => sd.evalSeg t p.1 < p.2) =
                (if sd.evalSeg s p.1 < p.2 then insert s else id)
                ((sd.Cross k.castSucc).filter fun t =>
                  sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s (sd.stripMid k.castSucc)) := by
              ext t
              by_cases hts : t = s
              · subst hts; split_ifs with hlt <;> simp [hsCL, hlt]
              · have ht_iff : t ∈ sd.Cross k.castSucc →
                    (sd.evalSeg t p.1 < p.2 ↔ sd.evalSeg t (sd.stripMid k.castSucc) < sd.evalSeg s (sd.stripMid k.castSucc)) := by
                  intro htC
                  rw [← sd.evalSeg_lt_at_pass_iff_left hsP htC, hsz]
                  exact mem_ite_side_lt (hp_L t (Finset.mem_erase.mpr ⟨hts, htC⟩))
                split_ifs <;> simp only [Finset.mem_insert, hts, false_or, id_eq, Finset.mem_filter] <;>
                  exact ⟨fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mp h2⟩, fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mpr h2⟩⟩
            have hcard := hτ.2.2.2.2.2
            rw [hbase] at hcard
            split_ifs at hcard with hlt
            · rw [Finset.card_insert_of_notMem (by simp)] at hcard
              have heq : (⟨k.castSucc, j⟩ : sd.TrapIdx) = sd.aboveTrap k.castSucc s hsCL :=
                Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
              rw [heq, sd.compOf_aboveTrap_eq hsCL] at hcf; exact hfa_ne hcf
            · have heq : (⟨k.castSucc, j⟩ : sd.TrapIdx) = sd.belowTrap k.castSucc s hsCL :=
                Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
              rw [heq, sd.compOf_belowTrap_eq hsCL] at hcf; exact hfb_ne hcf
          · rcases τ with ⟨i, j⟩; dsimp only at hτR; subst hτR
            have hbase : ((sd.Cross k.succ).filter fun t => sd.evalSeg t p.1 < p.2) =
                (if sd.evalSeg s p.1 < p.2 then insert s else id)
                ((sd.Cross k.succ).filter fun t =>
                  sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s (sd.stripMid k.succ)) := by
              ext t
              by_cases hts : t = s
              · subst hts; split_ifs with hlt <;> simp [hsCR, hlt]
              · have ht_iff : t ∈ sd.Cross k.succ →
                    (sd.evalSeg t p.1 < p.2 ↔ sd.evalSeg t (sd.stripMid k.succ) < sd.evalSeg s (sd.stripMid k.succ)) := by
                  intro htC
                  rw [← sd.evalSeg_lt_at_pass_iff_right hsP htC, hsz]
                  exact mem_ite_side_lt (hp_R t (Finset.mem_erase.mpr ⟨hts, htC⟩))
                split_ifs <;> simp only [Finset.mem_insert, hts, false_or, id_eq, Finset.mem_filter] <;>
                  exact ⟨fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mp h2⟩, fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mpr h2⟩⟩
            have hcard := hτ.2.2.2.2.2
            rw [hbase] at hcard
            split_ifs at hcard with hlt
            · rw [Finset.card_insert_of_notMem (by simp)] at hcard
              have heq : (⟨k.succ, j⟩ : sd.TrapIdx) = sd.aboveTrap k.succ s hsCR :=
                Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
              rw [heq, sd.compOf_aboveTrap_eq hsCR] at hcf; exact hfa_ne hcf
            · have heq : (⟨k.succ, j⟩ : sd.TrapIdx) = sd.belowTrap k.succ s hsCR :=
                Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
              rw [heq, sd.compOf_belowTrap_eq hsCR] at hcf; exact hfb_ne hcf
        · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
          split_ifs at hg with hcf
          swap; exact hg.elim
          have hgk : g.1 = k := sd.vertex_eq_of_mem_vertex_box hg.1 hp_box.1.1 hp_box.1.2
          rcases g with ⟨kg, r⟩; dsimp only at hgk; subst hgk
          have hgl := sd.pass_glue_below_above hsP
          have hq_eq : ((sd.Q kg).filter (· < p.2)) =
              (if z.2 < p.2 then insert z.2 else id) ((sd.Q kg).filter (· < z.2)) := by
            ext q
            by_cases hqz : q = z.2
            · subst hqz; split_ifs with hlt <;> simp [hzQ, hlt]
            · have hq_iff : q ∈ sd.Q kg → (q < p.2 ↔ q < z.2) := by
                intro hq
                rcases Finset.mem_insert.mp hq with rfl | hqP'
                · exact mem_ite_side_lt hp_y
                · obtain ⟨t, htP, rfl⟩ := Finset.mem_image.mp hqP'
                  have hts : t ≠ s := fun heq => hqz (by rw [heq, hsz])
                  have htC : t ∈ sd.Cross kg.castSucc := sd.Cross_castSucc_eq kg ▸ Finset.mem_union_left _ htP
                  have hpt : if sd.evalSeg t (sd.xCoord kg) < z.2 then sd.evalSeg t p.1 < p.2 else p.2 < sd.evalSeg t p.1 :=
                    hp_L t (Finset.mem_erase.mpr ⟨hts, htC⟩)
                  rw [hg.1] at hpt
                  exact mem_ite_side_lt hpt
              split_ifs <;> simp only [Finset.mem_insert, hqz, false_or, id_eq, Finset.mem_filter] <;>
                exact ⟨fun ⟨h1, h2⟩ => ⟨h1, (hq_iff h1).mp h2⟩, fun ⟨h1, h2⟩ => ⟨h1, (hq_iff h1).mpr h2⟩⟩
          have hc := hg.2.2.2.2
          rw [hq_eq] at hc
          split_ifs at hc with hlt
          · rw [Finset.card_insert_of_notMem (by simp), ← hsz] at hc
            have hgeq : (⟨kg, r⟩ : sd.GlueIdx) =
                ⟨kg, ⟨((sd.Q kg).filter (· < sd.evalSeg s (sd.xCoord kg))).card + 1, by rw [hc]; exact r.2⟩⟩ :=
              Sigma.ext rfl (heq_of_eq (Fin.ext hc.symm))
            rw [hgeq, hgl.2.2.1, sd.compOf_aboveTrap_eq hsCL] at hcf; exact hfa_ne hcf
          · rw [← hsz] at hc
            dsimp only [id_eq] at hc
            have hgeq : (⟨kg, r⟩ : sd.GlueIdx) =
                ⟨kg, ⟨((sd.Q kg).filter (· < sd.evalSeg s (sd.xCoord kg))).card, by rw [hc]; exact r.2⟩⟩ :=
              Sigma.ext rfl (heq_of_eq (Fin.ext hc.symm))
            rw [hgeq, hgl.1, sd.compOf_belowTrap_eq hsCL] at hcf; exact hfb_ne hcf
        · have hk' : k' = k := sd.vertex_eq_of_mem_vertex_box (by rw [hpk', sd.vPt_fst]) hp_box.1.1 hp_box.1.2
          subst hk'
          have hpy : p.2 = sd.yCoord k' := by rw [hpk']; rfl
          exact mem_ite_side_ne hp_y hpy.symm
      · -- z ∉ Q k: z ∈ GlueSet g with compOf (leftTrap g) ≠ f!
        let r : Fin ((sd.Pass k).card + 2) :=
          ⟨((sd.Q k).filter (· < z.2)).card, by
            have := Finset.card_filter_le (sd.Q k) (· < z.2); rw [sd.card_Q] at this; omega⟩
        let g : sd.GlueIdx := ⟨k, r⟩
        have hzG : z ∈ sd.GlueSet g :=
          ⟨hxk, hzO.1.2.1, hzO.1.2.2, fun q hq hqz => hzQ (hqz ▸ hq), rfl⟩
        have hfne : sd.compOf (sd.leftTrap g) ≠ f := fun heq =>
          hzNotW (Or.inl (Or.inr (Set.mem_iUnion.mpr ⟨g, by simp [heq, hzG]⟩)))
        obtain ⟨V, hVo, hzV, hVsub⟩ := sd.GlueSet_open_nbhd g hzG
        have hVsubW : V ⊆ sd.W_reg (sd.compOf (sd.leftTrap g)) := by
          intro p hp
          rcases hVsub hp with (hpL | hpG) | hpR
          · exact Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨sd.leftTrap g, by simp [hpL]⟩))
          · exact Or.inl (Or.inr (Set.mem_iUnion.mpr ⟨g, by simp [hpG]⟩))
          · exact Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨sd.rightTrap g,
              by simp [(sd.compOf_leftTrap_eq_rightTrap g).symm, hpR]⟩))
        exact ⟨V, hVo, hzV, (sd.W_reg_disjoint hfne).mono_left hVsubW⟩
  · -- z.1 is NOT any xCoord k: so z.1 lies strictly in some open strip i!
    have hex_i : ∃ i : Fin (sd.n + 1), sd.X i.castSucc < z.1 ∧ z.1 < sd.X i.succ := by
      let Sx := Finset.univ.filter fun j : Fin (sd.n + 2) => sd.X j < z.1
      have h0_mem : (0 : Fin (sd.n + 2)) ∈ Sx := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hzO.1.1.1⟩
      let j := Sx.max' ⟨0, h0_mem⟩
      have hj_mem : j ∈ Sx := Finset.max'_mem Sx ⟨0, h0_mem⟩
      have hj_lt : sd.X j < z.1 := (Finset.mem_filter.mp hj_mem).2
      have hj_ne_last : j.1 < sd.n + 1 := by
        by_contra hge
        have hjl : j = Fin.last (sd.n + 1) := Fin.ext (by simp only [Fin.val_last]; have := j.2; omega)
        rw [hjl] at hj_lt; linarith [hzO.1.1.2]
      let i : Fin (sd.n + 1) := ⟨j.1, hj_ne_last⟩
      have hle_next : z.1 ≤ sd.X i.succ := by
        by_contra hgt; push Not at hgt
        have hmem : i.succ ∈ Sx := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hgt⟩
        have := Finset.le_max' Sx i.succ hmem
        have : i.succ.1 ≤ j.1 := this
        simp [i] at this
      have hne_next : z.1 ≠ sd.X i.succ := by
        intro heq
        by_cases hi_last : i.1 = sd.n
        · have : i.succ = Fin.last (sd.n + 1) := Fin.ext (by simp [Fin.val_last, hi_last])
          rw [this] at heq; linarith [hzO.1.1.2]
        · have hk : i.1 < sd.n := by omega
          have hxv : sd.X i.succ = sd.xCoord ⟨i.1, hk⟩ := sd.X_vertex ⟨i.1, hk⟩
          exact hx_vert ⟨⟨i.1, hk⟩, heq.trans hxv⟩
      exact ⟨i, hj_lt, lt_of_le_of_ne hle_next hne_next⟩
    obtain ⟨i, hi1, hi2⟩ := hex_i
    by_cases hzs_ex : ∃ s ∈ sd.Cross i, sd.evalSeg s z.1 = z.2
    · -- z lies on interior of segment s ∈ Cross i!
      obtain ⟨s, hsC, hsz⟩ := hzs_ex
      have hb := sd.cross_x_bounds hsC
      have hzs : z ∈ sd.segSet s :=
        (sd.mem_segSet_iff s z).mpr ⟨hb.1.trans hi1.le, hi2.le.trans hb.2, hsz.symm⟩
      have hs_notB : s.1 ∉ sd.B_face f := fun hsB =>
        hzO.2 (Set.mem_iUnion₂.mpr ⟨s.1, hsB, (sd.mem_edgeUnion_iff s.1 z).mpr ⟨s.2, hzs⟩⟩)
      have hfa_ne : sd.faceAbove s ≠ f := fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inl h))
      have hfb_ne : sd.faceBelow s ≠ f := fun h => hs_notB (sd.mem_B_face_of_seg_face (Or.inr h))
      let V : Set (ℝ × ℝ) :=
        (Set.Ioo (sd.X i.castSucc) (sd.X i.succ) ×ˢ Set.Ioo sd.yMin sd.yMax) ∩
        (⋂ t ∈ (sd.Cross i).erase s,
          {p : ℝ × ℝ | if sd.evalSeg t z.1 < z.2 then sd.evalSeg t p.1 < p.2 else p.2 < sd.evalSeg t p.1})
      have hV_open : IsOpen V :=
        (isOpen_Ioo.prod isOpen_Ioo).inter (isOpen_biInter_finset fun t _ => sd.isOpen_ite_side_seg _ t)
      have hzV : z ∈ V := by
        refine ⟨⟨⟨hi1, hi2⟩, hzO.1.2⟩, Set.mem_iInter₂.mpr fun t ht => ?_⟩
        obtain ⟨hts, htC⟩ := Finset.mem_erase.mp ht
        have hbt := sd.cross_x_bounds htC
        have hne := sd.seg_inter_ne_of_strict_interior hts
          (hbt.1.trans_lt hi1) (hi2.trans_le hbt.2)
          (hb.1.trans_lt hi1) (hi2.trans_le hb.2)
        show if sd.evalSeg t z.1 < z.2 then sd.evalSeg t z.1 < z.2 else z.2 < sd.evalSeg t z.1
        split_ifs with hlt
        · exact hlt
        · exact lt_of_le_of_ne (le_of_not_gt hlt) (hsz ▸ hne).symm
      refine ⟨V, hV_open, hzV, Set.disjoint_left.mpr fun p hpV hpW => ?_⟩
      have hp_box := hpV.1
      have hp_seg := Set.mem_iInter₂.mp hpV.2
      rcases hpW with (hT | hG) | ⟨k', _, _, hpk'⟩
      · obtain ⟨τ, hτ⟩ := Set.mem_iUnion.mp hT
        split_ifs at hτ with hcf
        swap; exact hτ.elim
        have hτ1 : τ.1 = i := sd.strip_eq_of_mem_strip hτ.1 hτ.2.1 hp_box.1.1 hp_box.1.2
        rcases τ with ⟨i', j⟩; dsimp only at hτ1; subst hτ1
        have hbase : ((sd.Cross i').filter fun t => sd.evalSeg t p.1 < p.2) =
            (if sd.evalSeg s p.1 < p.2 then insert s else id)
            ((sd.Cross i').filter fun t =>
              sd.evalSeg t (sd.stripMid i') < sd.evalSeg s (sd.stripMid i')) := by
          ext t
          by_cases hts : t = s
          · subst hts; split_ifs with hlt <;> simp [hsC, hlt]
          · have ht_iff : t ∈ sd.Cross i' →
                (sd.evalSeg t p.1 < p.2 ↔ sd.evalSeg t (sd.stripMid i') < sd.evalSeg s (sd.stripMid i')) := by
              intro htC
              rw [← sd.evalSeg_lt_iff_stripMid htC hsC hi1 hi2, hsz]
              exact mem_ite_side_lt (hp_seg t (Finset.mem_erase.mpr ⟨hts, htC⟩))
            split_ifs <;> simp only [Finset.mem_insert, hts, false_or, id_eq, Finset.mem_filter] <;>
              exact ⟨fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mp h2⟩, fun ⟨h1, h2⟩ => ⟨h1, (ht_iff h1).mpr h2⟩⟩
        have hcard := hτ.2.2.2.2.2
        rw [hbase] at hcard
        split_ifs at hcard with hlt
        · rw [Finset.card_insert_of_notMem (by simp)] at hcard
          have heq : (⟨i', j⟩ : sd.TrapIdx) = sd.aboveTrap i' s hsC :=
            Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
          rw [heq, sd.compOf_aboveTrap_eq hsC] at hcf; exact hfa_ne hcf
        · have heq : (⟨i', j⟩ : sd.TrapIdx) = sd.belowTrap i' s hsC :=
            Sigma.ext rfl (heq_of_eq (Fin.ext hcard.symm))
          rw [heq, sd.compOf_belowTrap_eq hsC] at hcf; exact hfb_ne hcf
      · obtain ⟨g, hg⟩ := Set.mem_iUnion.mp hG
        split_ifs at hg
        · exact sd.X_not_in_strip i g.1 p.1 hp_box.1.1 hp_box.1.2 hg.1
        · exact hg.elim
      · exact sd.X_not_in_strip i k' p.1 hp_box.1.1 hp_box.1.2 (by rw [hpk', sd.vPt_fst])
    · -- z ∈ TrapSet τ with compOf τ ≠ f!
      push Not at hzs_ex
      let j : Fin ((sd.Cross i).card + 1) :=
        ⟨((sd.Cross i).filter fun s => sd.evalSeg s z.1 < z.2).card,
          Nat.lt_succ_of_le (Finset.card_filter_le _ _)⟩
      let τ : sd.TrapIdx := ⟨i, j⟩
      have hzT : z ∈ sd.TrapSet τ := ⟨hi1, hi2, hzO.1.2.1, hzO.1.2.2, hzs_ex, rfl⟩
      have hfne : sd.compOf τ ≠ f := fun heq =>
        hzNotW (Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨τ, by simp [heq, hzT]⟩)))
      have hsubW : sd.TrapSet τ ⊆ sd.W_reg (sd.compOf τ) :=
        fun p hp => Or.inl (Or.inl (Set.mem_iUnion.mpr ⟨τ, by simp [hp]⟩))
      exact ⟨sd.TrapSet τ, sd.TrapSet_open τ, hzT, (sd.W_reg_disjoint hfne).mono_left hsubW⟩

/-! ### Section 4d: Path-reversal, 2-edge removal connectedness, `3 ≤ faceDeg f`, and Final Bound! -/

private lemma simplePath_reverse (pts : List (ℝ × ℝ))
    (hlen : 2 ≤ pts.length) (hnodup : pts.Nodup)
    (hsimple : ∀ (i j : ℕ) (hi : i + 1 < pts.length) (hj : j + 1 < pts.length),
      i < j → segment ℝ pts[i] pts[i + 1] ∩ segment ℝ pts[j] pts[j + 1] =
        if j = i + 1 then {pts[j]} else ∅) :
    2 ≤ pts.reverse.length ∧ pts.reverse.Nodup ∧
    (∀ (i j : ℕ) (hi : i + 1 < pts.reverse.length) (hj : j + 1 < pts.reverse.length),
      i < j → segment ℝ pts.reverse[i] pts.reverse[i + 1] ∩
        segment ℝ pts.reverse[j] pts.reverse[j + 1] =
        if j = i + 1 then {pts.reverse[j]} else ∅) ∧
    (⋃ (i : ℕ) (hi : i + 1 < pts.reverse.length),
      segment ℝ pts.reverse[i] pts.reverse[i + 1]) =
    (⋃ (i : ℕ) (hi : i + 1 < pts.length), segment ℝ pts[i] pts[i + 1]) := by
  refine ⟨by simpa using hlen, List.nodup_reverse.mpr hnodup, ?_, ?_⟩
  · intro i j hi hj hij
    rw [List.length_reverse] at hi hj
    simp only [List.getElem_reverse]
    let j' := pts.length - 2 - j
    let i' := pts.length - 2 - i
    have hj'_lt : j' < i' := by omega
    have hi'1 : i' + 1 < pts.length := by omega
    have hj'1 : j' + 1 < pts.length := by omega
    have he1 : pts.length - 1 - i = i' + 1 := by omega
    have he2 : pts.length - 1 - (i + 1) = i' := by omega
    have he3 : pts.length - 1 - j = j' + 1 := by omega
    have he4 : pts.length - 1 - (j + 1) = j' := by omega
    have hs1 : segment ℝ (pts[pts.length - 1 - i]'(by omega)) (pts[pts.length - 1 - (i + 1)]'(by omega)) =
        segment ℝ (pts[i']'(by omega)) (pts[i' + 1]'hi'1) := by
      rw [segment_symm]; congr 1 <;> congr 1
    have hs2 : segment ℝ (pts[pts.length - 1 - j]'(by omega)) (pts[pts.length - 1 - (j + 1)]'(by omega)) =
        segment ℝ (pts[j']'(by omega)) (pts[j' + 1]'hj'1) := by
      rw [segment_symm]; congr 1 <;> congr 1
    rw [hs1, hs2, Set.inter_comm, hsimple j' i' hj'1 hi'1 hj'_lt]
    have hiff : i' = j' + 1 ↔ j = i + 1 := by omega
    by_cases h : j = i + 1
    · rw [if_pos (hiff.mpr h), if_pos h]
      congr 1; congr 1; omega
    · rw [if_neg (fun h' => h (hiff.mp h')), if_neg h]
  · ext x
    simp only [Set.mem_iUnion]
    constructor
    · rintro ⟨i, hi, hxi⟩
      rw [List.length_reverse] at hi
      simp only [List.getElem_reverse] at hxi
      let i' := pts.length - 2 - i
      have hi'1 : i' + 1 < pts.length := by omega
      refine ⟨i', hi'1, ?_⟩
      rw [segment_symm] at hxi
      have he1 : pts[pts.length - 1 - (i + 1)]'(by omega) = pts[i']'(by omega) := by congr 1; omega
      have he2 : pts[pts.length - 1 - i]'(by omega) = pts[i' + 1]'hi'1 := by congr 1; omega
      rwa [he1, he2] at hxi
    · rintro ⟨i', hi', hxi⟩
      let i := pts.length - 2 - i'
      have hi : i + 1 < pts.reverse.length := by rw [List.length_reverse]; omega
      refine ⟨i, hi, ?_⟩
      simp only [List.getElem_reverse]
      rw [segment_symm]
      have he1 : pts[pts.length - 1 - (i + 1)]'(by omega) = pts[i']'(by omega) := by congr 1; omega
      have he2 : pts[pts.length - 1 - i]'(by omega) = pts[i' + 1]'hi' := by congr 1; omega
      rwa [he1, he2]

lemma isPreconnected_diff_two_edges (B : Finset H.edgeSet) (hB : B.card ≤ 2) :
    IsPreconnected (sd.R_open \ ⋃ e ∈ B, sd.edgeUnion e) := by
  have hedge_sub_R : ∀ (e : H.edgeSet) (i : ℕ) (hi : i + 1 < (sd.d.edgePath e).length),
      segment ℝ ((sd.d.edgePath e)[i]'(by omega)) ((sd.d.edgePath e)[i + 1]'hi) ⊆ sd.R_open := by
    intro e i hi
    have heq := sd.segSet_eq_path_seg ⟨e, ⟨i, by omega⟩⟩
    exact heq ▸ sd.segSet_subset_R_open ⟨e, ⟨i, by omega⟩⟩
  by_cases hB0 : B.card = 0
  · have hBe : B = ∅ := Finset.card_eq_zero.mp hB0
    simpa [hBe] using sd.isPreconnected_R_open
  by_cases hB1 : B.card = 1
  · obtain ⟨e1, rfl⟩ := Finset.card_eq_one.mp hB1
    have hUeq : (⋃ e ∈ ({e1} : Finset H.edgeSet), sd.edgeUnion e) = sd.edgeUnion e1 := by simp
    rw [hUeq]
    exact (isPreconnected_diff_simplePath sd.isOpen_R_open sd.isPreconnected_R_open
      (sd.d.edgePath e1) (sd.d.path_len e1) (sd.d.path_nodup e1) (sd.d.path_simple e1)
      (fun i hi => Set.diff_subset.trans (hedge_sub_R e1 i hi))).2
  · have hB2 : B.card = 2 := by omega
    obtain ⟨e1, e2, hne, rfl⟩ := Finset.card_eq_two.mp hB2
    have hUeq : sd.R_open \ (⋃ e ∈ ({e1, e2} : Finset H.edgeSet), sd.edgeUnion e) =
        (sd.R_open \ sd.edgeUnion e1) \ sd.edgeUnion e2 := by
      ext z; simp [Set.mem_diff]; tauto
    rw [hUeq]
    obtain ⟨hU1_open, hU1_conn⟩ := isPreconnected_diff_simplePath sd.isOpen_R_open
      sd.isPreconnected_R_open (sd.d.edgePath e1) (sd.d.path_len e1) (sd.d.path_nodup e1)
      (sd.d.path_simple e1) (fun i hi => Set.diff_subset.trans (hedge_sub_R e1 i hi))
    -- How can edgeUnion e1 and edgeUnion e2 intersect? At most ONE common vertex w0!
    have hinter_sub : sd.edgeUnion e1 ∩ sd.edgeUnion e2 ⊆
        sd.d.vertex '' {w | w ∈ e1.val ∧ w ∈ e2.val} := by
      rintro z ⟨hz1, hz2⟩
      obtain ⟨i, hi, hzi⟩ := Set.mem_iUnion₂.mp hz1
      obtain ⟨j, hj, hzj⟩ := Set.mem_iUnion₂.mp hz2
      exact sd.d.edges_disjoint hne i j hi hj ⟨hzi, hzj⟩
    have hatmost1 : ∀ w1 w2 : W, w1 ∈ e1.val → w1 ∈ e2.val → w2 ∈ e1.val → w2 ∈ e2.val → w1 = w2 := by
      intro w1 w2 h11 h12 h21 h22
      by_contra hwne
      have he1 : e1.val = s(w1, w2) := by
        obtain ⟨a, b, hab⟩ : ∃ a b : W, e1.val = s(a, b) := Sym2.ind (fun a b => ⟨a, b, rfl⟩) e1.val
        rw [hab, Sym2.mem_iff] at h11 h21
        rcases h11 with rfl | rfl <;> rcases h21 with rfl | rfl
        · exact (hwne rfl).elim
        · exact hab
        · exact hab.trans Sym2.eq_swap
        · exact (hwne rfl).elim
      have he2 : e2.val = s(w1, w2) := by
        obtain ⟨a, b, hab⟩ : ∃ a b : W, e2.val = s(a, b) := Sym2.ind (fun a b => ⟨a, b, rfl⟩) e2.val
        rw [hab, Sym2.mem_iff] at h12 h22
        rcases h12 with rfl | rfl <;> rcases h22 with rfl | rfl
        · exact (hwne rfl).elim
        · exact hab
        · exact hab.trans Sym2.eq_swap
        · exact (hwne rfl).elim
      exact hne (Subtype.ext (he1.trans he2.symm))
    by_cases hcommon : ∃ w0 : W, w0 ∈ e1.val ∧ w0 ∈ e2.val
    · obtain ⟨w0, hw0_1, hw0_2⟩ := hcommon
      have hinter_sing : sd.edgeUnion e1 ∩ sd.edgeUnion e2 ⊆ {sd.d.vertex w0} := by
        intro z hz
        obtain ⟨w, ⟨hw1, hw2⟩, rfl⟩ := hinter_sub hz
        rw [Set.mem_singleton_iff, hatmost1 w w0 hw1 hw2 hw0_1 hw0_2]
      -- w0 is an endpoint of e2, so vertex w0 is either path[0] or path[len - 1]
      have hw0_end : sd.d.vertex w0 = (sd.d.edgePath e2)[0]'(by have := sd.d.path_len e2; omega) ∨
          sd.d.vertex w0 = (sd.d.edgePath e2)[(sd.d.edgePath e2).length - 1]'(by have := sd.d.path_len e2; omega) := by
        have hmem : sd.d.vertex w0 ∈ e2.val.map sd.d.vertex := Sym2.mem_map.mpr ⟨w0, hw0_2, rfl⟩
        rw [← sd.d.path_endpoints e2, Sym2.mem_iff] at hmem
        exact hmem
      rcases hw0_end with h0 | hlast
      · -- Reverse edgePath e2 so vertex w0 is at the last index!
        obtain ⟨hr_len, hr_nodup, hr_simp, hr_union⟩ :=
          simplePath_reverse (sd.d.edgePath e2) (sd.d.path_len e2) (sd.d.path_nodup e2) (sd.d.path_simple e2)
        have hlast_rev : (sd.d.edgePath e2).reverse[(sd.d.edgePath e2).reverse.length - 1]'(by omega) =
            sd.d.vertex w0 := by
          simp only [List.length_reverse, List.getElem_reverse]
          have : (sd.d.edgePath e2).length - 1 - ((sd.d.edgePath e2).length - 1) = 0 := Nat.sub_self _
          convert h0.symm using 1; congr 1
        unfold edgeUnion
        rw [← hr_union]
        refine (isPreconnected_diff_simplePath hU1_open hU1_conn (sd.d.edgePath e2).reverse
          hr_len hr_nodup hr_simp ?_).2
        intro i hi x ⟨hxi, hxne⟩
        have hxe2 : x ∈ sd.edgeUnion e2 := by
          unfold edgeUnion; rw [← hr_union]; exact Set.mem_iUnion₂.mpr ⟨i, hi, hxi⟩
        have hxR : x ∈ sd.R_open := by
          obtain ⟨j, hj, hxj⟩ := Set.mem_iUnion₂.mp hxe2
          exact hedge_sub_R e2 j hj hxj
        refine ⟨hxR, fun hxe1 => hxne ?_⟩
        rw [hlast_rev]
        exact Set.mem_singleton_iff.mp (hinter_sing ⟨hxe1, hxe2⟩)
      · refine (isPreconnected_diff_simplePath hU1_open hU1_conn (sd.d.edgePath e2)
          (sd.d.path_len e2) (sd.d.path_nodup e2) (sd.d.path_simple e2) ?_).2
        intro i hi x ⟨hxi, hxne⟩
        have hxe2 : x ∈ sd.edgeUnion e2 := Set.mem_iUnion₂.mpr ⟨i, hi, hxi⟩
        refine ⟨hedge_sub_R e2 i hi hxi, fun hxe1 => hxne ?_⟩
        rw [← hlast]
        exact Set.mem_singleton_iff.mp (hinter_sing ⟨hxe1, hxe2⟩)
    · -- Disjoint edges!
      refine (isPreconnected_diff_simplePath hU1_open hU1_conn (sd.d.edgePath e2)
        (sd.d.path_len e2) (sd.d.path_nodup e2) (sd.d.path_simple e2) ?_).2
      intro i hi x ⟨hxi, _⟩
      refine ⟨hedge_sub_R e2 i hi hxi, fun hxe1 => ?_⟩
      have hxe2 : x ∈ sd.edgeUnion e2 := Set.mem_iUnion₂.mpr ⟨i, hi, hxi⟩
      obtain ⟨w, hw, _⟩ := hinter_sub ⟨hxe1, hxe2⟩
      exact hcommon ⟨w, hw⟩

-- Face degree & final inequality!
noncomputable def faceDeg (f : sd.Face) : ℕ :=
  ∑ e : H.edgeSet, ((if sd.faceAbove (sd.edgeRep e) = f then 1 else 0) +
    (if sd.faceBelow (sd.edgeRep e) = f then 1 else 0))

lemma sum_faceDeg : ∑ f : sd.Face, sd.faceDeg f = 2 * Fintype.card H.edgeSet := by
  unfold faceDeg
  rw [Finset.sum_comm]
  calc ∑ e : H.edgeSet, ∑ f : sd.Face,
        ((if sd.faceAbove (sd.edgeRep e) = f then 1 else 0) +
         (if sd.faceBelow (sd.edgeRep e) = f then 1 else 0))
      = ∑ _e : H.edgeSet, 2 := by
        apply Finset.sum_congr rfl
        intro e _
        rw [Finset.sum_add_distrib]
        simp [Finset.sum_ite_eq]
    _ = 2 * Fintype.card H.edgeSet := by
        rw [Finset.sum_const, Finset.card_univ, smul_eq_mul, mul_comm]

lemma card_B_face_le_faceDeg (f : sd.Face) : (sd.B_face f).card ≤ sd.faceDeg f := by
  unfold B_face faceDeg
  rw [Finset.card_filter]
  apply Finset.sum_le_sum
  intro e _
  by_cases h1 : sd.faceAbove (sd.edgeRep e) = f <;>
    by_cases h2 : sd.faceBelow (sd.edgeRep e) = f <;> simp [h1, h2]

lemma three_le_faceDeg (f : sd.Face) : 3 ≤ sd.faceDeg f := by
  by_contra hlt
  have hle2 : (sd.B_face f).card ≤ 2 := by
    have := sd.card_B_face_le_faceDeg f; omega
  have hconn := sd.isPreconnected_diff_two_edges (sd.B_face f) hle2
  have hopen1 : IsOpen (sd.W_reg f) := sd.isOpen_W_reg f
  have hopen2 : IsOpen (sd.Omega_face f \ sd.W_reg f) := sd.isOpen_Omega_sdiff_W_reg f
  have hne1 : (sd.Omega_face f ∩ sd.W_reg f).Nonempty := by
    obtain ⟨z, hz⟩ := sd.W_reg_nonempty f
    exact ⟨z, sd.W_reg_subset_Omega f hz, hz⟩
  -- Pick an original edge e' ∉ B_face f (since B_face.card ≤ 2 < 3 ≤ card H.edgeSet)!
  have hex_e : ∃ e' : H.edgeSet, e' ∉ sd.B_face f := by
    by_contra hall
    push Not at hall
    have heq : sd.B_face f = Finset.univ := Finset.eq_univ_iff_forall.mpr hall
    have := congrArg Finset.card heq
    rw [Finset.card_univ] at this
    have := sd.hE
    omega
  obtain ⟨e', he'⟩ := hex_e
  -- Take midpoint of segment s = edgeRep e'
  let s : sd.Seg := sd.edgeRep e'
  let xm : ℝ := (sd.xCoord (sd.sLeft s) + sd.xCoord (sd.sRight s)) / 2
  have hLR : sd.xCoord (sd.sLeft s) < sd.xCoord (sd.sRight s) :=
    sd.xCoord_strictMono (sd.sLeft_lt_sRight s)
  have hxm1 : sd.xCoord (sd.sLeft s) < xm := by unfold xm; linarith
  have hxm2 : xm < sd.xCoord (sd.sRight s) := by unfold xm; linarith
  let z : ℝ × ℝ := (xm, sd.evalSeg s xm)
  have hzs : z ∈ sd.segSet s := (sd.mem_segSet_iff s z).mpr ⟨hxm1.le, hxm2.le, rfl⟩
  have hz_not_W : z ∉ sd.W_reg f := fun h =>
    Set.disjoint_left.mp (sd.W_reg_disjoint_segSet f s) h hzs
  have hz_in_O : z ∈ sd.Omega_face f := by
    refine ⟨sd.segSet_subset_R_open s hzs, fun hmem => ?_⟩
    obtain ⟨e0, he0B, hze0⟩ := Set.mem_iUnion₂.mp hmem
    obtain ⟨i0, hzi0⟩ := (sd.mem_edgeUnion_iff e0 z).mp hze0
    have hne_e : e' ≠ e0 := fun h => he' (h ▸ he0B)
    have hz1 : z ∈ segment ℝ (sd.segP1 s) (sd.segP2 s) := (sd.segSet_eq_path_seg s) ▸ hzs
    have hz2 : z ∈ segment ℝ (sd.segP1 ⟨e0, i0⟩) (sd.segP2 ⟨e0, i0⟩) :=
      (sd.segSet_eq_path_seg ⟨e0, i0⟩) ▸ hzi0
    obtain ⟨w, _, hw⟩ := sd.d.edges_disjoint hne_e s.2.1 i0.1
      (by have := sd.d.path_len e'; dsimp only [s, edgeRep]; omega) (by have := i0.2; omega) ⟨hz1, hz2⟩
    -- So z = sd.d.vertex w ∈ sd.P, contradicting vertex_not_in_open_seg!
    let k := sd.idxOf z (hw ▸ sd.vertex_mem_P w)
    have hvk : sd.vPt k = z := sd.vPt_idxOf z _
    have hxk : sd.xCoord k = xm := by rw [← sd.vPt_fst k, hvk]
    have hk1 : sd.sLeft s < k := sd.xCoord_strictMono.lt_iff_lt.mp (hxk.symm ▸ hxm1)
    have hk2 : k < sd.sRight s := sd.xCoord_strictMono.lt_iff_lt.mp (hxk.symm ▸ hxm2)
    exact sd.vertex_not_in_open_seg s k hk1 hk2 (by rw [hxk]; unfold yCoord; rw [hvk])
  have hne2 : (sd.Omega_face f ∩ (sd.Omega_face f \ sd.W_reg f)).Nonempty :=
    ⟨z, hz_in_O, hz_in_O, hz_not_W⟩
  have hcov : sd.Omega_face f ⊆ sd.W_reg f ∪ (sd.Omega_face f \ sd.W_reg f) := fun p hp =>
    by by_cases h : p ∈ sd.W_reg f; exact Or.inl h; exact Or.inr ⟨hp, h⟩
  obtain ⟨p, _, hpW, _, hpNotW⟩ := hconn _ _ hopen1 hopen2 hcov hne1 hne2
  exact hpNotW hpW

theorem edge_bound (sd : SweepData H) : Fintype.card H.edgeSet ≤ 3 * Fintype.card W - 6 := by
  have heuler := sd.euler_inequality
  have hdeg : 3 * Fintype.card sd.Face ≤ 2 * Fintype.card H.edgeSet := by
    rw [← sd.sum_faceDeg]
    calc 3 * Fintype.card sd.Face
        = ∑ _f : sd.Face, 3 := by rw [Finset.sum_const, Finset.card_univ, smul_eq_mul, mul_comm]
      _ ≤ ∑ f : sd.Face, sd.faceDeg f := Finset.sum_le_sum fun f _ => sd.three_le_faceDeg f
  have hW := sd.hW
  omega

end SweepData

/-- Main Sweep-Line Theorem: Any finite simple graph with a polygonal planar drawing
    on `≥ 3` vertices has at most `3 * |W| - 6` edges! -/
theorem polyDrawing_edge_bound {W : Type*} [Fintype W] [DecidableEq W]
    (H : SimpleGraph W) [DecidableRel H.Adj] (hW : 3 ≤ Fintype.card W)
    (d : PolyDrawing H) : H.edgeFinset.card ≤ 3 * Fintype.card W - 6 := by
  have hcard_eq : H.edgeFinset.card = Fintype.card H.edgeSet := by
    simp [SimpleGraph.edgeFinset]
  rw [hcard_eq]
  by_cases hE : 3 ≤ Fintype.card H.edgeSet
  · obtain ⟨d', hdistX⟩ := polyDrawing_exists_distinctX H d
    have hres : @Fintype.card H.edgeSet
        (@SimpleGraph.fintypeEdgeSet W H _ (fun a b => Classical.propDecidable (H.Adj a b))) ≤
        3 * Fintype.card W - 6 :=
      SweepData.edge_bound ⟨d', hW, by convert hE, hdistX⟩
    convert hres
  · omega

end PC004484Sweep

namespace PC004484Aux

open MeasureTheory ProbabilityTheory PC004484
open scoped Classical

private lemma verts_measurable (V : Type*) :
    Measurable (PC4484Check.verts (V := V)) := by
  have h1 : Measurable (fun (ω : V → Bool) (i : V) => (ω i = true)) :=
    measurable_pi_iff.mpr fun i =>
      (measurable_of_countable (fun b : Bool => (b = true))).comp (measurable_pi_apply i)
  exact MeasurableEquiv.setOfPred.measurable.comp h1

private lemma setBernoulli_univ_eq_map_siteLaw (V : Type*) (p : unitInterval) :
    setBernoulli (Set.univ : Set V) p = Measure.map PC4484Check.verts (PC4484Check.siteLaw V p) := by
  rw [setBernoulli_eq_map]
  have h1 : (fun i : V => bernoulliMeasure (i ∈ (Set.univ : Set V)) False p) =
      (fun _ : V => (bernoulliMeasure true false p).map (fun b : Bool => (b = true))) := by
    funext i
    rw [map_bernoulliMeasure' true false (measurable_of_countable _) p]
    simp
  rw [h1]
  have h2 : Measure.infinitePi
        (fun _ : V => (bernoulliMeasure true false p).map (fun b : Bool => (b = true))) =
      (PC4484Check.siteLaw V p).map (fun (ω : V → Bool) (i : V) => (ω i = true)) := by
    symm
    exact Measure.infinitePi_map_pi (X := fun _ : V => Bool)
      (f := fun (_ : V) (b : Bool) => (b = true))
      (fun _ : V => bernoulliMeasure true false p)
      (fun _ => measurable_of_countable _)
  have hm1 : Measurable (fun (ω : V → Bool) (i : V) => (ω i = true)) :=
    measurable_pi_iff.mpr fun i =>
      (measurable_of_countable (fun b : Bool => (b = true))).comp (measurable_pi_apply i)
  have hm2 : Measurable (fun q : V → Prop => {i | q i}) :=
    MeasurableEquiv.setOfPred.measurable
  rw [h2, Measure.map_map hm2 hm1]
  rfl

private lemma percolates_iff_mem_infiniteClusterEvent {V : Type*} (G : SimpleGraph V)
    (ω : V → Bool) :
    PC4484Check.percolates G ω ↔ PC4484Check.verts ω ∈ infiniteClusterEvent G := by
  constructor
  · rintro ⟨x, hx⟩
    refine ⟨x.1, ?_⟩
    have hsub : Subtype.val '' PC4484Check.component G ω x ⊆ openCluster G (PC4484Check.verts ω) x.1 := by
      rintro _ ⟨z, hz, rfl⟩
      exact (mem_openCluster_iff_reachable G x z).mpr hz
    exact (hx.image Subtype.val_injective.injOn).mono hsub
  · rintro ⟨u, hu⟩
    have hu_mem : u ∈ PC4484Check.verts ω := by
      obtain ⟨v, w, hw⟩ := hu.nonempty
      exact hw u (SimpleGraph.Walk.start_mem_support w)
    refine ⟨⟨u, hu_mem⟩, ?_⟩
    have hsub : openCluster G (PC4484Check.verts ω) u ⊆
        Subtype.val '' PC4484Check.component G ω ⟨u, hu_mem⟩ := by
      intro v hv
      obtain ⟨w, hw⟩ := hv
      have hv_mem : v ∈ PC4484Check.verts ω := hw v (SimpleGraph.Walk.end_mem_support w)
      exact ⟨⟨v, hv_mem⟩, (mem_openCluster_iff_reachable G ⟨u, hu_mem⟩ ⟨v, hv_mem⟩).mp ⟨w, hw⟩, rfl⟩
    exact (hu.mono hsub).of_image

private lemma sitePercolationThreshold_eq_critical {V : Type*} [Countable V] (G : SimpleGraph V) :
    sitePercolationThreshold G = PC4484Check.critical G := by
  unfold sitePercolationThreshold percolatingParameters PC4484Check.critical
  congr 1
  ext q
  simp only [Set.mem_image, Set.mem_setOf_eq]
  constructor
  · rintro ⟨p, hp, rfl⟩
    refine ⟨p, rfl, ?_⟩
    rw [setBernoulli_univ_eq_map_siteLaw,
      Measure.map_apply (verts_measurable V) (measurableSet_infiniteClusterEvent G)] at hp
    have hpre : PC4484Check.verts ⁻¹' infiniteClusterEvent G = {ω | PC4484Check.percolates G ω} := by
      ext ω; exact (percolates_iff_mem_infiniteClusterEvent G ω).symm
    rwa [hpre] at hp
  · rintro ⟨p, rfl, hp⟩
    refine ⟨p, ?_, rfl⟩
    rw [setBernoulli_univ_eq_map_siteLaw,
      Measure.map_apply (verts_measurable V) (measurableSet_infiniteClusterEvent G)]
    have hpre : PC4484Check.verts ⁻¹' infiniteClusterEvent G = {ω | PC4484Check.percolates G ω} := by
      ext ω; exact (percolates_iff_mem_infiniteClusterEvent G ω).symm
    rwa [hpre]


private noncomputable def planarDrawing_induce {V : Type*} (G : SimpleGraph V)
    (d : PlanarDrawing G) (A : Finset V) : PlanarDrawing (G.induce (A : Set V)) :=
  let H := G.induce (A : Set V)
  let emb : (A : Set V) ↪ V := ⟨Subtype.val, Subtype.val_injective⟩
  let mapEdge : H.edgeSet → G.edgeSet := fun e =>
    ⟨e.val.map Subtype.val, by
      rcases e with ⟨e_val, he⟩
      refine Sym2.ind (fun u v => ?_) e_val he
      intro huv
      exact huv⟩
  have mapEdge_inj : Function.Injective mapEdge := by
    intro e1 e2 h
    apply Subtype.ext
    have hval : e1.val.map Subtype.val = e2.val.map Subtype.val := congrArg Subtype.val h
    exact Sym2.map.injective Subtype.val_injective hval
  { vertex := emb.trans d.vertex
    edgeCurve := fun e => d.edgeCurve (mapEdge e)
    edgeInjective := fun e => d.edgeInjective (mapEdge e)
    edgeEndpoints := fun e => by
      have h := d.edgeEndpoints (mapEdge e)
      rw [h]
      change (e.val.map Subtype.val).map d.vertex = e.val.map (emb.trans d.vertex)
      rw [Sym2.map_map]
      rfl
    vertexOnEdge := fun e w hw => by
      have hmem := d.vertexOnEdge (mapEdge e) w.1 hw
      obtain ⟨w', hw', heq⟩ := Sym2.mem_map.mp hmem
      have : w' = w := Subtype.ext heq
      rwa [← this]
    edgesMeetAtCommonVertex := fun {e f} hef x hx => by
      have hne : mapEdge e ≠ mapEdge f := fun h => hef (mapEdge_inj h)
      obtain ⟨v, ⟨hve, hvf⟩, rfl⟩ := d.edgesMeetAtCommonVertex hne hx
      obtain ⟨w1, hw1, rfl⟩ := Sym2.mem_map.mp hve
      obtain ⟨w2, hw2, heq⟩ := Sym2.mem_map.mp hvf
      have h12 : w1 = w2 := Subtype.ext heq.symm
      exact ⟨w1, ⟨hw1, h12 ▸ hw2⟩, rfl⟩ }

private theorem planar_edge_bound {V : Type*} (G : SimpleGraph V) (hPlanar : IsPlanar G) :
    ∀ A : Finset V, 3 ≤ A.card → (G.induce (A : Set V)).edgeFinset.card ≤ 3 * A.card - 6 := by
  obtain ⟨d⟩ := hPlanar
  intro A hA
  have hW : 3 ≤ Fintype.card (A : Set V) := by simpa using hA
  have hdA : PlanarDrawing (G.induce (A : Set V)) := planarDrawing_induce G d A
  obtain ⟨pd⟩ := PC004484Poly.planarDrawing_to_polyDrawing (G.induce (A : Set V)) hdA
  have hbound := PC004484Sweep.polyDrawing_edge_bound (G.induce (A : Set V)) hW pd
  simpa using hbound

end PC004484Aux

open PC004484 in
/-- The threshold part of Benjamini and Schramm's Conjecture 7. -/
theorem sitePercolationThreshold_lt_half {V : Type*} [Infinite V] [Countable V]
    (G : SimpleGraph V) [G.LocallyFinite] (hConnected : G.Connected) (hPlanar : IsPlanar G)
    (hMinDegree : ∀ v : V, 7 ≤ G.degree v) : sitePercolationThreshold G < (1 : ℝ) / 2 := by
  rw [PC004484Aux.sitePercolationThreshold_eq_critical G]
  exact (PC4484Check.pc4484 (PC004484Aux.planar_edge_bound G hPlanar) hMinDegree).2
