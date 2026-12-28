import Mathlib

noncomputable section

namespace PC001975

/-- A pair consisting of squared mass in external mass units and integer spin. -/
abbrev Pole := ℝ × ℕ

def symmetricPoint : ℝ := 4 / 3

def normalizationTransfer : ℝ := 21 / 10

/-- `P_J(1 + 2 t / (z - 4))`, written as the finite Legendre expansion at 1. -/
def legendreResidue (pole : Pole) (t : ℝ) : ℝ :=
  ∑ k ∈ Finset.range (pole.2 + 1),
    (pole.2.choose k : ℝ) * ((pole.2 + k).choose k : ℝ) * (t / (pole.1 - 4)) ^ k

/-- Twice-subtracted fixed-transfer kernel, with `s + t + u = 4`. -/
def dispersionKernel (z s t : ℝ) : ℝ :=
  1 / (z - s) + 1 / (z - (4 - s - t)) -
    1 / (z - symmetricPoint) - 1 / (z - (4 - t - symmetricPoint))

/-- The fixed-transfer reconstruction's defect under `t ↔ u`. -/
def crossingKernel (pole : Pole) (s t : ℝ) : ℝ :=
  let u := 4 - s - t
  legendreResidue pole t * dispersionKernel pole.1 s t -
    legendreResidue pole u * dispersionKernel pole.1 s u +
    legendreResidue pole symmetricPoint *
      (dispersionKernel pole.1 t symmetricPoint - dispersionKernel pole.1 u symmetricPoint)

/-- The contribution per unit squared coupling to the coefficient of `(s-u)^2/4`. -/
def normalizationKernel (pole : Pole) : ℝ :=
  let t := normalizationTransfer
  2 * legendreResidue pole t / (pole.1 - 2 + t / 2) ^ 3

/-- A real neighborhood of the symmetric point in all three channels. -/
def inCrossingPatch (s t : ℝ) : Prop :=
  s ∈ Set.Ioo 1 (5 / 3) ∧ t ∈ Set.Ioo 1 (5 / 3) ∧ 4 - s - t ∈ Set.Ioo 1 (5 / 3)

/-- Below `gap`, the tensor entries and the spin-four entry are the only positive-spin masses. -/
def permittedPole (tensor excitedTensor spinFour gap : ℝ) (pole : Pole) : Prop :=
  0 < pole.2 ∧ Even pole.2 ∧
    ((pole.2 = 2 ∧ (pole.1 = tensor ∨ pole.1 = excitedTensor ∨ pole.1 = spinFour)) ∨
      pole = (spinFour, 4) ∨ gap ≤ pole.1)

/-- Discrete positive-spin spectral weights obeying the dispersive crossing identities. -/
structure GlueballPoleData (tensor excitedTensor spinFour gap : ℝ) where
  weight : Pole → ℝ
  weight_nonneg : ∀ pole, 0 ≤ weight pole
  support_condition : ∀ pole, weight pole ≠ 0 → permittedPole tensor excitedTensor spinFour gap pole
  finite_below : ∀ upper : ℝ, {pole : Pole | weight pole ≠ 0 ∧ pole.1 ≤ upper}.Finite
  normalization : HasSum (fun pole => weight pole * normalizationKernel pole) 1
  crossing : ∀ s t, inCrossingPatch s t → HasSum (fun pole => weight pole * crossingKernel pole s t) 0

end PC001975

open PC001975

/-- For fixed low masses, the spin-four fraction falls at least as the inverse squared-mass gap. -/
theorem glueballSpinFourGapBound (tensor excitedTensor spinFour : ℝ)
    (hTransfer : normalizationTransfer < tensor) (hBoundState : tensor < 4)
    (hResonance : 4 < excitedTensor) (hOrder : excitedTensor < spinFour) :
    ∃ constant : ℕ, 0 < constant ∧
      ∀ gap : ℝ, spinFour < gap →
        ∀ spectrum : GlueballPoleData tensor excitedTensor spinFour gap,
          gap * (spectrum.weight (spinFour, 4) * normalizationKernel (spinFour, 4)) ≤
            (constant : ℝ) := by sorry
