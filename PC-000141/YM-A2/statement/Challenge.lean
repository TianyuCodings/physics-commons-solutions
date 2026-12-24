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

/-- **YM-A2, part 1.** The Wilson loop of a closed path is gauge invariant. -/
theorem wilsonLoop_gauge_invariant (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (src tgt : E → V)
    (γ : List (E × Bool)) (hγ : IsLoop src tgt γ) (h : V → G) (U : E → G) :
    wilsonLoop ρ γ (gauge src tgt h U) = wilsonLoop ρ γ U := by
  sorry

/-- `T` is a spanning tree rooted at `r`: every vertex is joined to `r` by a path using only edges
of `T`, and `T` has `|V| - 1` edges. -/
def IsSpanningTree [Fintype V] (src tgt : E → V) (T : Finset E) (r : V) : Prop :=
  (∀ v, ∃ l : List (E × Bool), IsPath src tgt l r v ∧ ∀ s ∈ l, s.1 ∈ T) ∧
    T.card + 1 = Fintype.card V

/-- **YM-A2, part 2.** Tree gauge: all tree edges can be gauged to `1`, uniquely once the gauge
`g₀` at the root is fixed. -/
theorem tree_gauge_existsUnique [Fintype V] (src tgt : E → V) (T : Finset E) (r : V)
    (hT : IsSpanningTree src tgt T r) (U : E → G) (g₀ : G) :
    ∃! h : V → G, h r = g₀ ∧ ∀ e ∈ T, gauge src tgt h U e = 1 := by
  sorry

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
  sorry

end YMA2
