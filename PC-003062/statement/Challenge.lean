import Mathlib

open scoped BigOperators Classical Matrix.Norms.L2Operator

noncomputable section

namespace PXP

abbrev Site (L : ℕ) := Fin L
abbrev Configuration (L : ℕ) := Site L → Bool

def next {L : ℕ} (j : Site L) : Site L :=
  ⟨(j.val + 1) % L, Nat.mod_lt _ (Nat.zero_lt_of_lt j.isLt)⟩

def previous {L : ℕ} (j : Site L) : Site L :=
  ⟨(j.val + L - 1) % L, Nat.mod_lt _ (Nat.zero_lt_of_lt j.isLt)⟩

def Blockaded {L : ℕ} (x : Configuration L) : Prop :=
  ∀ j, ¬ (x j = true ∧ x (next j) = true)

abbrev BlockadedConfiguration (L : ℕ) := {x : Configuration L // Blockaded x}
abbrev BlockadedMatrix (L : ℕ) := Matrix (BlockadedConfiguration L) (BlockadedConfiguration L) ℂ

/-- Rows index the output configuration and columns the input configuration. -/
def hPXP (L : ℕ) : BlockadedMatrix L := fun x y =>
  ∑ j : Site L,
    if y.val (previous j) = false ∧ y.val (next j) = false ∧ x.val j ≠ y.val j ∧
        (∀ k, k ≠ j → x.val k = y.val k) then 1 else 0

abbrev LocalConfiguration {L : ℕ} (B : Finset (Site L)) := (↥B) → Bool

abbrev Interaction (L : ℕ) :=
  (B : Finset (Site L)) → Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ

def ringDistance {L : ℕ} (i j : Site L) : ℕ :=
  min (Nat.dist i.val j.val) (L - Nat.dist i.val j.val)

def HasDiameterAtMost {L : ℕ} (B : Finset (Site L)) (r : ℕ) : Prop :=
  ∀ i ∈ B, ∀ j ∈ B, ringDistance i j ≤ r

/-- Extend a local term by the identity on all other sites. -/
def onChain {L : ℕ} {B : Finset (Site L)}
    (term : Matrix (LocalConfiguration B) (LocalConfiguration B) ℂ) :
    Matrix (Configuration L) (Configuration L) ℂ := fun x y =>
  if ∀ j, j ∉ B → x j = y j then term (fun i => x i) (fun i => y i) else 0

def deformation {L : ℕ} (terms : Interaction L) : Matrix (Configuration L) (Configuration L) ℂ :=
  ∑ B : Finset (Site L), onChain (terms B)

def PreservesBlockade {L : ℕ} (A : Matrix (Configuration L) (Configuration L) ℂ) : Prop :=
  ∀ (x : Configuration L) (y : BlockadedConfiguration L), ¬ Blockaded x → A x y.val = 0

def IsAdmissible {L : ℕ} (r : ℕ) (terms : Interaction L) : Prop :=
  (∀ B, (terms B).IsHermitian) ∧
  (∀ B, (B = ∅ ∨ ¬ HasDiameterAtMost B r) → terms B = 0) ∧
  PreservesBlockade (deformation terms)

def parent {L : ℕ} (terms : Interaction L) : BlockadedMatrix L :=
  hPXP L + (deformation terms).submatrix
    (fun x : BlockadedConfiguration L => x.val) (fun y : BlockadedConfiguration L => y.val)

/-- The norm on each support is the operator norm induced by the Euclidean vector norm. -/
def interactionNorm {L : ℕ} (terms : Interaction L) : ℝ :=
  ⨆ j : Site L, ∑ B ∈ (Finset.univ : Finset (Finset (Site L))).filter (fun B => j ∈ B), ‖terms B‖

def neel (L : ℕ) (parity : Fin 2) : BlockadedConfiguration L → ℂ := fun x =>
  if ∀ j : Site L, x.val j = decide (j.val % 2 = parity.val) then 1 else 0

def cyclicSubspace {L : ℕ} (H : BlockadedMatrix L) (v : BlockadedConfiguration L → ℂ) :
    Submodule ℂ (BlockadedConfiguration L → ℂ) :=
  Submodule.span ℂ (Set.range fun k : ℕ => (H ^ k).mulVec v)

def HasExactNeelTower {L : ℕ} (H : BlockadedMatrix L) (minGap : ℝ) : Prop :=
  ∃ (baseEnergy gap : ℝ) (states : Fin (L + 1) → BlockadedConfiguration L → ℂ),
    0 < gap ∧ minGap ≤ gap ∧
    (∀ k, states k ≠ 0 ∧
      H.mulVec (states k) = Complex.ofReal (baseEnergy + (k.val : ℝ) * gap) • states k) ∧
    Submodule.span ℂ (Set.range states) = cyclicSubspace H (neel L 0) ∧
    neel L 1 ∈ cyclicSubspace H (neel L 0)

end PXP

open PXP in
theorem pxpFixedRangeNormObstruction (r : ℕ) (minGap : ℝ) (gap_pos : 0 < minGap) :
    ∃ (c : ℝ) (L₀ : ℕ), 0 < c ∧
      ∀ (L : ℕ), 2 ≤ L → L₀ ≤ L → Even L →
        ∀ (terms : Interaction L), IsAdmissible r terms →
          HasExactNeelTower (parent terms) minGap → c ≤ interactionNorm terms := by sorry
