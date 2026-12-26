import Mathlib

open MeasureTheory TopologicalSpace
open scoped BigOperators

namespace NoisyBrickwork

noncomputable section

abbrev Bit := Fin 2
abbrev GateMatrix := Matrix (Bit × Bit) (Bit × Bit) ℂ
abbrev Gate := ↥(Matrix.unitaryGroup (Bit × Bit) ℂ)

instance gateTopologicalGroup : IsTopologicalGroup Gate where
  continuous_mul := continuous_induced_rng.2
    ((continuous_subtype_val.comp continuous_fst).mul
      (continuous_subtype_val.comp continuous_snd))
  continuous_inv := continuous_induced_rng.2 continuous_subtype_val.star

instance gateSecondCountableTopology : SecondCountableTopology Gate := by
  let : SecondCountableTopology GateMatrix :=
    inferInstanceAs (SecondCountableTopology ((Bit × Bit) → (Bit × Bit) → ℂ))
  exact Subtype.secondCountableTopology (Matrix.unitaryGroup (Bit × Bit) ℂ : Set GateMatrix)

instance gateCompactSpace : CompactSpace Gate := by
  apply isCompact_iff_compactSpace.mp
  refine (isCompact_closedBall (0 : ℂ) 1).matrix.of_isClosed_subset ?_ ?_
  · have h : IsClosed {A : GateMatrix | A * star A = 1} :=
      isClosed_eq (continuous_id.mul continuous_id.star) continuous_const
    have hSet : (↑(Matrix.unitaryGroup (Bit × Bit) ℂ) : Set GateMatrix) =
        {A | A * star A = 1} := Set.ext fun _ => Matrix.mem_unitaryGroup_iff
    rwa [hSet]
  · intro A h i j
    simpa using entry_norm_bound_of_unitary h i j

/-- Haar measure on the full compact unitary group, scaled to total mass one. -/
def gateLaw : ProbabilityMeasure Gate :=
  ⟨Measure.haarMeasure (⊤ : PositiveCompacts Gate),
    ⟨by simpa only [PositiveCompacts.coe_top] using
      (Measure.haarMeasure_self (K₀ := (⊤ : PositiveCompacts Gate)))⟩⟩

/-- The register has `p + 1` cells of two sites each. -/
abbrev siteCount (p : ℕ) : ℕ := (p + 1) * 2

abbrev Site (p : ℕ) := Fin (siteCount p)
abbrev Basis (p : ℕ) := Site p → Bit
abbrev RegisterMatrix (p : ℕ) := Matrix (Basis p) (Basis p) ℂ
abbrev Circuit (p depth : ℕ) := (Fin depth × Fin (p + 1)) → Gate

def circuitLaw (p depth : ℕ) : ProbabilityMeasure (Circuit p depth) :=
  ProbabilityMeasure.pi (fun _ : Fin depth × Fin (p + 1) => gateLaw)

/-- Pair legs visit sites `2*j, 2*j+1` on even layers and shift by one on odd layers. -/
def layerSite (p t : ℕ) : (Fin (p + 1) × Bit) ≃ Site p :=
  if t % 2 = 0 then finProdFinEquiv
  else finProdFinEquiv.trans (Equiv.addRight (1 : Site p))

/-- Matrix entries of the tensor product of the gates on the layer's disjoint pairs. -/
def layerOperator {p : ℕ} (t : ℕ) (gates : Fin (p + 1) → Gate) : RegisterMatrix p :=
  fun x y => ∏ j, (gates j).val
    (x (layerSite p t (j, 0)), x (layerSite p t (j, 1)))
    (y (layerSite p t (j, 0)), y (layerSite p t (j, 1)))

/-- The `(x,y)` entry of the one-site channel applied to the matrix unit `|u⟩⟨v|`. -/
def depolarizingEntry (γ : ℝ) (x y u v : Bit) : ℂ :=
  (if x = u ∧ y = v then 1 - (γ : ℂ) else 0) +
    (if u = v ∧ x = y then (γ : ℂ) / 2 else 0)

/-- Tensor product of the one-site channels applied to a register matrix. -/
def depolarize {p : ℕ} (γ : ℝ) (ρ : RegisterMatrix p) : RegisterMatrix p :=
  fun x y => ∑ u, ∑ v, (∏ s : Site p, depolarizingEntry γ (x s) (y s) (u s) (v s)) * ρ u v

def initialState (p : ℕ) : RegisterMatrix p :=
  fun x y => if x = (fun _ => 0) ∧ y = (fun _ => 0) then 1 else 0

def layerStep {p depth : ℕ} (γ : ℝ) (U : Circuit p depth)
    (ρ : RegisterMatrix p) (t : Fin depth) : RegisterMatrix p :=
  let W := layerOperator (p := p) t.val (fun j => U (t, j))
  depolarize γ (W * ρ * W.conjTranspose)

def outputState {p depth : ℕ} (γ : ℝ) (U : Circuit p depth) : RegisterMatrix p :=
  (List.finRange depth).foldl (layerStep γ U) (initialState p)

def outputProbability {p depth : ℕ} (γ : ℝ) (U : Circuit p depth) (x : Basis p) : ℝ :=
  (outputState γ U x x).re

def collisionExcess {p depth : ℕ} (γ : ℝ) (U : Circuit p depth) : ℝ :=
  (2 : ℝ) ^ siteCount p * (∑ x : Basis p, outputProbability γ U x ^ 2) - 1

theorem continuous_collisionExcess {p depth : ℕ} (γ : ℝ) :
    Continuous (collisionExcess (p := p) (depth := depth) γ) := by
  have hLayer (t : Fin depth) :
      Continuous (fun U : Circuit p depth => layerOperator (p := p) t.val (fun j => U (t, j))) := by
    apply continuous_matrix
    intro x y
    unfold layerOperator
    exact continuous_finsetProd _ (fun j _ =>
      (continuous_subtype_val.comp (continuous_apply (t, j))).matrix_elem _ _)
  have hNoise : Continuous (depolarize (p := p) γ) := by
    apply continuous_matrix
    intro x y
    unfold depolarize
    exact continuous_finsetSum _ (fun u _ =>
      continuous_finsetSum _ (fun v _ => continuous_const.mul (continuous_id.matrix_elem u v)))
  have hFold (ts : List (Fin depth)) (f : Circuit p depth → RegisterMatrix p) (hf : Continuous f) :
      Continuous (fun U => ts.foldl (layerStep γ U) (f U)) := by
    induction ts generalizing f with
    | nil => exact hf
    | cons t ts ih =>
      apply ih
      exact hNoise.comp (((hLayer t).mul hf).mul (hLayer t).matrix_conjTranspose)
  have hOutput : Continuous (outputState (p := p) (depth := depth) γ) :=
    hFold _ _ continuous_const
  unfold collisionExcess outputProbability
  exact (continuous_const.mul (continuous_finsetSum _ (fun x _ =>
    (Complex.continuous_re.comp (hOutput.matrix_elem x x)).pow 2))).sub continuous_const

theorem integrable_collisionExcess {p depth : ℕ} (γ : ℝ) :
    Integrable (collisionExcess γ) (circuitLaw p depth : Measure (Circuit p depth)) :=
  (continuous_collisionExcess γ).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)

theorem measurable_relativeDeviation {p depth : ℕ} (γ m δ : ℝ) :
    MeasurableSet {U : Circuit p depth | |collisionExcess γ U - m| > δ * m} :=
  (isOpen_lt continuous_const ((continuous_collisionExcess γ).sub continuous_const).abs).measurableSet

def meanExcess (p depth : ℕ) (γ : ℝ) : ℝ :=
  ∫ U, collisionExcess γ U ∂(circuitLaw p depth : Measure (Circuit p depth))

def layerCount (p : ℕ) (c : ℝ) : ℕ := ⌈c * (siteCount p : ℝ)⌉₊

end

end NoisyBrickwork

open NoisyBrickwork in
/-- Uniform exponential concentration over any fixed weak-noise band. -/
theorem exponential_concentration_weak_noise :
    ∀ a b : ℝ, 0 < a → a ≤ b →
      ∃ c₀ : ℝ, 0 < c₀ ∧ ∀ c : ℝ, c₀ ≤ c →
        ∀ δ : ℝ, 0 < δ → δ < 1 → ∃ β : ℝ, 0 < β ∧ ∃ N : ℕ,
          ∀ p : ℕ, N ≤ siteCount p → ∀ γ : ℝ, 0 ≤ γ → γ < 1 →
            let ℓ := layerCount p c
            a ≤ γ * siteCount p * ℓ → γ * siteCount p * ℓ ≤ b →
              let m := meanExcess p ℓ γ
              0 < m ∧
                (circuitLaw p ℓ : Measure (Circuit p ℓ))
                  {U | |collisionExcess γ U - m| > δ * m} ≤
                  ENNReal.ofReal (Real.exp (-β * siteCount p)) := by sorry
