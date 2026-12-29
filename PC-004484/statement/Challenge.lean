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

open PC004484 in
/-- The threshold part of Benjamini and Schramm's Conjecture 7. -/
theorem sitePercolationThreshold_lt_half {V : Type*} [Infinite V] [Countable V]
    (G : SimpleGraph V) [G.LocallyFinite] (hConnected : G.Connected) (hPlanar : IsPlanar G)
    (hMinDegree : ∀ v : V, 7 ≤ G.degree v) : sitePercolationThreshold G < (1 : ℝ) / 2 := by
  sorry
