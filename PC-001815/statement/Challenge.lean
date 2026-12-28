import Mathlib

open MeasureTheory
open scoped BigOperators ENNReal NNReal

namespace PhysicsCommons.PC001815

universe u

/-- Each measurement setting assigns a probability vector to every tuple of preparations. -/
structure OperationalTable (settings : ℕ) where
  copies : Fin settings → ℕ
  outcomes : Fin settings → ℕ
  copies_pos : ∀ s, 0 < copies s
  probability : (s : Fin settings) → (Fin (copies s) → Bool) → Fin (outcomes s) → ℝ≥0
  normalized : ∀ s x, ∑ o, probability s x o = 1

variable {settings : ℕ}

/-- Some direct single-copy setting gives different probabilities for the two preparations. -/
def OperationalTable.SingleCopyDistinct (p : OperationalTable settings) : Prop :=
  ∃ s : Fin settings, p.copies s = 1 ∧
    ∃ o : Fin (p.outcomes s), p.probability s (fun _ => false) o ≠
      p.probability s (fun _ => true) o

/-- Even with the other inputs of any joint test fixed, the two possible outcome laws overlap. -/
def OperationalTable.NoPerfectSingleUse (p : OperationalTable settings) : Prop :=
  ∀ (s : Fin settings) (x : Fin (p.copies s) → Bool) (i : Fin (p.copies s)),
    ∃ o : Fin (p.outcomes s),
      0 < p.probability s (Function.update x i false) o ∧
      0 < p.probability s (Function.update x i true) o

/-- A setting has conclusive exclusion if every outcome is ruled out by some input tuple. -/
def OperationalTable.HasConclusiveExclusion (p : OperationalTable settings) : Prop :=
  ∃ s : Fin settings, ∀ o : Fin (p.outcomes s),
    ∃ x : Fin (p.copies s) → Bool, p.probability s x o = 0

/-- Preparation independence is imposed by the product law in `OntologicalModel.predicted`. -/
structure OntologicalModel (p : OperationalTable settings) (Λ : Type u) [MeasurableSpace Λ] where
  preparation : Bool → ProbabilityMeasure Λ
  response : (s : Fin settings) → Fin (p.outcomes s) → (Fin (p.copies s) → Λ) → ℝ≥0∞
  measurable_response : ∀ s o, Measurable (response s o)
  response_normalized : ∀ s latent, ∑ o, response s o latent = 1

variable {p : OperationalTable settings} {Λ : Type u} [MeasurableSpace Λ]

/-- Probabilities predicted by the setting's response on independently sampled ontic states. -/
noncomputable def OntologicalModel.predicted (model : OntologicalModel p Λ) (s : Fin settings)
    (x : Fin (p.copies s) → Bool) (o : Fin (p.outcomes s)) : ℝ≥0∞ :=
  ∫⁻ latent, model.response s o latent ∂(Measure.pi fun i => (model.preparation (x i) : Measure Λ))

/-- Uniform absolute error per conditional probability, including excluded outcomes. -/
def OntologicalModel.Fits (model : OntologicalModel p Λ) (ε : ℝ≥0) : Prop :=
  ∀ s x o, model.predicted s x o ≤ (p.probability s x o : ℝ≥0∞) + ε ∧
    (p.probability s x o : ℝ≥0∞) ≤ model.predicted s x o + ε

/-- Mass of the greatest common submeasure of the two single-copy preparation laws. -/
noncomputable def OntologicalModel.overlap (model : OntologicalModel p Λ) : ℝ≥0∞ :=
  ((model.preparation false : Measure Λ) ⊓ (model.preparation true : Measure Λ)) Set.univ

/-- Probability of a common label (`none`) or a preparation-specific label (`some b`). -/
def labelWeight (q : ℝ≥0) (b : Bool) : Option Bool → ℝ≥0
  | none => q
  | some c => if c = b then 1 - q else 0

/-- Finite feasibility constraints for a fixed proposed overlap and cellwise error. -/
def OperationalTable.OverlapFeasible (p : OperationalTable settings) (q ε : ℝ≥0) : Prop :=
  ∃ response :
      (s : Fin settings) → (Fin (p.copies s) → Option Bool) → Fin (p.outcomes s) → ℝ≥0,
    (∀ s z, ∑ o, response s z o = 1) ∧
    ∀ s x o,
      let prediction := ∑ z, (∏ i, labelWeight q (x i) (z i)) * response s z o
      prediction ≤ p.probability s x o + ε ∧ p.probability s x o ≤ prediction + ε

/-- The maximizing model class may have arbitrary measurable ontic spaces. -/
theorem finite_overlap_feasibility (p : OperationalTable settings) (q ε : ℝ≥0) (hq : q ≤ 1) :
    p.OverlapFeasible q ε ↔
      ∃ (Ω : Type u) (measurable : MeasurableSpace Ω)
        (model : @OntologicalModel settings p Ω measurable),
        model.Fits ε ∧ (q : ℝ≥0∞) ≤ model.overlap := by
  exact (sorry)

/-- An outcome can be paired with any input tuple that minimizes its listed probability. -/
theorem finite_precision_overlap_bound (model : OntologicalModel p Λ) (ε : ℝ≥0)
    (hFit : model.Fits ε) (s : Fin settings) :
    model.overlap ^ p.copies s ≤
      (∑ o : Fin (p.outcomes s),
        ⨅ x : Fin (p.copies s) → Bool, (p.probability s x o : ℝ≥0∞)) +
        (p.outcomes s : ℝ≥0∞) * ε := by
  exact (sorry)

/-- The criterion has a certifying instance and is complete for the specified finite menus. -/
theorem exact_ontic_distinctness_test :
    (∃ (k : ℕ) (p : OperationalTable k),
      p.SingleCopyDistinct ∧ p.NoPerfectSingleUse ∧ p.HasConclusiveExclusion) ∧
    ∀ (k : ℕ) (p : OperationalTable k),
      p.SingleCopyDistinct → p.NoPerfectSingleUse →
        (∃ model : @OntologicalModel k p Bool ⊤, model.Fits 0) ∧
        (p.HasConclusiveExclusion ↔
          ∀ (Ω : Type u) (measurable : MeasurableSpace Ω)
            (model : @OntologicalModel k p Ω measurable),
            model.Fits 0 →
              (model.preparation false : Measure Ω) ⟂ₘ (model.preparation true : Measure Ω)) := by
  exact (sorry)

end PhysicsCommons.PC001815
