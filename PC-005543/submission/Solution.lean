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

section SharedProofDefs
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix
namespace NoisyBrickwork
noncomputable section

/-! ### Shared Proof Definitions -/

/-- General unitary group Haar probability measure on a finite type `α`. -/
abbrev UnitaryGroup (α : Type*) [Fintype α] [DecidableEq α] := ↥(Matrix.unitaryGroup α ℂ)

instance unitaryTopologicalGroup (α : Type*) [Fintype α] [DecidableEq α] :
    IsTopologicalGroup (UnitaryGroup α) where
  continuous_mul := continuous_induced_rng.2
    ((continuous_subtype_val.comp continuous_fst).mul
      (continuous_subtype_val.comp continuous_snd))
  continuous_inv := continuous_induced_rng.2 continuous_subtype_val.star

instance unitarySecondCountable (α : Type*) [Fintype α] [DecidableEq α] :
    SecondCountableTopology (UnitaryGroup α) := by
  let : SecondCountableTopology (Matrix α α ℂ) :=
    inferInstanceAs (SecondCountableTopology (α → α → ℂ))
  exact Subtype.secondCountableTopology (Matrix.unitaryGroup α ℂ : Set (Matrix α α ℂ))

instance unitaryCompactSpace (α : Type*) [Fintype α] [DecidableEq α] :
    CompactSpace (UnitaryGroup α) := by
  apply isCompact_iff_compactSpace.mp
  refine (isCompact_closedBall (0 : ℂ) 1).matrix.of_isClosed_subset ?_ ?_
  · have h : IsClosed {A : Matrix α α ℂ | A * star A = 1} :=
      isClosed_eq (continuous_id.mul continuous_id.star) continuous_const
    have hSet : (↑(Matrix.unitaryGroup α ℂ) : Set (Matrix α α ℂ)) =
        {A | A * star A = 1} := Set.ext fun _ => Matrix.mem_unitaryGroup_iff
    rwa [hSet]
  · intro A h i j
    simpa using entry_norm_bound_of_unitary h i j

def haarUnitary (α : Type*) [Fintype α] [DecidableEq α] : ProbabilityMeasure (UnitaryGroup α) :=
  ⟨Measure.haarMeasure (⊤ : PositiveCompacts (UnitaryGroup α)),
    ⟨by simpa only [PositiveCompacts.coe_top] using
      (Measure.haarMeasure_self (K₀ := (⊤ : PositiveCompacts (UnitaryGroup α))))⟩⟩

/-- `t`-fold tensor power of a matrix `A` acting on `Fin t → α`. -/
def tensorPow {α : Type*} (t : ℕ) (A : Matrix α α ℂ) :
    Matrix (Fin t → α) (Fin t → α) ℂ :=
  fun x y => ∏ k : Fin t, A (x k) (y k)

/-- Permutation operator `P_π` on `Fin t → α`. -/
def permOp (α : Type*) [DecidableEq α] {t : ℕ} (π : Equiv.Perm (Fin t)) :
    Matrix (Fin t → α) (Fin t → α) ℂ :=
  fun x y => if (fun k => x (π k)) = y then 1 else 0

/-- Hilbert-Schmidt inner product on matrices `⟨A, B⟩ = Tr(Aᴴ B)`. -/
def hsInner {I : Type*} [Fintype I] (A B : Matrix I I ℂ) : ℂ :=
  Matrix.trace (Aᴴ * B)

/-- `t`-copy Haar twirl on `U(α)`: `X ↦ ∫ U, (U^⊗t)ᴴ X U^⊗t dU`. -/
def twirl (t : ℕ) (α : Type*) [Fintype α] [DecidableEq α]
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) : Matrix (Fin t → α) (Fin t → α) ℂ :=
  fun x y => ∫ U : UnitaryGroup α,
    ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) x y
      ∂(haarUnitary α : Measure (UnitaryGroup α))

/-- Single-qubit Pauli matrices indexed by `Fin 4`: `0 = I, 1 = X, 2 = Y, 3 = Z`. -/
def pauliMat : Fin 4 → Matrix Bit Bit ℂ
  | 0 => !![1, 0; 0, 1]
  | 1 => !![0, 1; 1, 0]
  | 2 => !![0, -Complex.I; Complex.I, 0]
  | 3 => !![1, 0; 0, -1]

/-- Tensor product of single-qubit Paulis on the register. -/
def pauliString {p : ℕ} (P : Site p → Fin 4) : RegisterMatrix p :=
  fun x y => ∏ s : Site p, pauliMat (P s) (x s) (y s)

/-- Embed a 2-qubit gate `g` on distinct sites `s₀ ≠ s₁` of the register. -/
def embedGate {p : ℕ} (s₀ s₁ : Site p) (g : GateMatrix) : RegisterMatrix p :=
  fun x y =>
    if ∀ s : Site p, s ≠ s₀ → s ≠ s₁ → x s = y s then
      g (x s₀, x s₁) (y s₀, y s₁)
    else 0

/-- Local `t`-copy Haar twirl on sites `s₀, s₁` using `gateLaw`. -/
def localTwirl (t : ℕ) {p : ℕ} (s₀ s₁ : Site p)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ :=
  fun x y => ∫ g : Gate,
    ((tensorPow t (embedGate s₀ s₁ g.val))ᴴ * X * tensorPow t (embedGate s₀ s₁ g.val)) x y
      ∂(gateLaw : Measure Gate)

/-- Layer `t`-copy Haar twirl for brickwork parity `par : ℕ` (`0` = even, `1` = odd). -/
def layerTwirl (t : ℕ) {p : ℕ} (par : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ :=
  fun x y => ∫ gates : Fin (p + 1) → Gate,
    ((tensorPow t (layerOperator (p := p) par gates))ᴴ * X *
      tensorPow t (layerOperator (p := p) par gates)) x y
      ∂((ProbabilityMeasure.pi (fun _ : Fin (p + 1) => gateLaw) :
          ProbabilityMeasure (Fin (p + 1) → Gate)) : Measure (Fin (p + 1) → Gate))

end

end NoisyBrickwork

end SharedProofDefs

section Mod_Sec1_Knabe
open scoped BigOperators Matrix

namespace NoisyBrickwork

/-! ### Section 1: S_4 Weingarten & Knabe Weighted-L1 Certificate + Abstract Spectral Gap -/

section S4Finite

def mul24 (a b : ℕ) : ℕ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 0 else (if b < 2 then 1 else 2)) else (if b < 4 then 3 else (if b < 5 then 4 else 5))) else (if b < 9 then (if b < 7 then 6 else (if b < 8 then 7 else 8)) else (if b < 10 then 9 else (if b < 11 then 10 else 11)))) else (if b < 18 then (if b < 15 then (if b < 13 then 12 else (if b < 14 then 13 else 14)) else (if b < 16 then 15 else (if b < 17 then 16 else 17))) else (if b < 21 then (if b < 19 then 18 else (if b < 20 then 19 else 20)) else (if b < 22 then 21 else (if b < 23 then 22 else 23))))) else (if a < 2 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 1 else (if b < 2 then 0 else 4)) else (if b < 4 then 5 else (if b < 5 then 2 else 3))) else (if b < 9 then (if b < 7 then 7 else (if b < 8 then 6 else 10)) else (if b < 10 then 11 else (if b < 11 then 8 else 9)))) else (if b < 18 then (if b < 15 then (if b < 13 then 18 else (if b < 14 then 19 else 20)) else (if b < 16 then 21 else (if b < 17 then 22 else 23))) else (if b < 21 then (if b < 19 then 12 else (if b < 20 then 13 else 14)) else (if b < 22 then 15 else (if b < 23 then 16 else 17))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 2 else (if b < 2 then 3 else 0)) else (if b < 4 then 1 else (if b < 5 then 5 else 4))) else (if b < 9 then (if b < 7 then 12 else (if b < 8 then 13 else 14)) else (if b < 10 then 15 else (if b < 11 then 16 else 17)))) else (if b < 18 then (if b < 15 then (if b < 13 then 6 else (if b < 14 then 7 else 8)) else (if b < 16 then 9 else (if b < 17 then 10 else 11))) else (if b < 21 then (if b < 19 then 19 else (if b < 20 then 18 else 22)) else (if b < 22 then 23 else (if b < 23 then 20 else 21))))))) else (if a < 4 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 3 else (if b < 2 then 2 else 5)) else (if b < 4 then 4 else (if b < 5 then 0 else 1))) else (if b < 9 then (if b < 7 then 13 else (if b < 8 then 12 else 16)) else (if b < 10 then 17 else (if b < 11 then 14 else 15)))) else (if b < 18 then (if b < 15 then (if b < 13 then 19 else (if b < 14 then 18 else 22)) else (if b < 16 then 23 else (if b < 17 then 20 else 21))) else (if b < 21 then (if b < 19 then 6 else (if b < 20 then 7 else 8)) else (if b < 22 then 9 else (if b < 23 then 10 else 11))))) else (if a < 5 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 4 else (if b < 2 then 5 else 1)) else (if b < 4 then 0 else (if b < 5 then 3 else 2))) else (if b < 9 then (if b < 7 then 18 else (if b < 8 then 19 else 20)) else (if b < 10 then 21 else (if b < 11 then 22 else 23)))) else (if b < 18 then (if b < 15 then (if b < 13 then 7 else (if b < 14 then 6 else 10)) else (if b < 16 then 11 else (if b < 17 then 8 else 9))) else (if b < 21 then (if b < 19 then 13 else (if b < 20 then 12 else 16)) else (if b < 22 then 17 else (if b < 23 then 14 else 15))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 5 else (if b < 2 then 4 else 3)) else (if b < 4 then 2 else (if b < 5 then 1 else 0))) else (if b < 9 then (if b < 7 then 19 else (if b < 8 then 18 else 22)) else (if b < 10 then 23 else (if b < 11 then 20 else 21)))) else (if b < 18 then (if b < 15 then (if b < 13 then 13 else (if b < 14 then 12 else 16)) else (if b < 16 then 17 else (if b < 17 then 14 else 15))) else (if b < 21 then (if b < 19 then 7 else (if b < 20 then 6 else 10)) else (if b < 22 then 11 else (if b < 23 then 8 else 9)))))))) else (if a < 9 then (if a < 7 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 6 else (if b < 2 then 7 else 8)) else (if b < 4 then 9 else (if b < 5 then 10 else 11))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 1 else 2)) else (if b < 10 then 3 else (if b < 11 then 4 else 5)))) else (if b < 18 then (if b < 15 then (if b < 13 then 14 else (if b < 14 then 15 else 12)) else (if b < 16 then 13 else (if b < 17 then 17 else 16))) else (if b < 21 then (if b < 19 then 20 else (if b < 20 then 21 else 18)) else (if b < 22 then 19 else (if b < 23 then 23 else 22))))) else (if a < 8 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 7 else (if b < 2 then 6 else 10)) else (if b < 4 then 11 else (if b < 5 then 8 else 9))) else (if b < 9 then (if b < 7 then 1 else (if b < 8 then 0 else 4)) else (if b < 10 then 5 else (if b < 11 then 2 else 3)))) else (if b < 18 then (if b < 15 then (if b < 13 then 20 else (if b < 14 then 21 else 18)) else (if b < 16 then 19 else (if b < 17 then 23 else 22))) else (if b < 21 then (if b < 19 then 14 else (if b < 20 then 15 else 12)) else (if b < 22 then 13 else (if b < 23 then 17 else 16))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 8 else (if b < 2 then 9 else 6)) else (if b < 4 then 7 else (if b < 5 then 11 else 10))) else (if b < 9 then (if b < 7 then 14 else (if b < 8 then 15 else 12)) else (if b < 10 then 13 else (if b < 11 then 17 else 16)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 1 else 2)) else (if b < 16 then 3 else (if b < 17 then 4 else 5))) else (if b < 21 then (if b < 19 then 21 else (if b < 20 then 20 else 23)) else (if b < 22 then 22 else (if b < 23 then 18 else 19))))))) else (if a < 10 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 9 else (if b < 2 then 8 else 11)) else (if b < 4 then 10 else (if b < 5 then 6 else 7))) else (if b < 9 then (if b < 7 then 15 else (if b < 8 then 14 else 17)) else (if b < 10 then 16 else (if b < 11 then 12 else 13)))) else (if b < 18 then (if b < 15 then (if b < 13 then 21 else (if b < 14 then 20 else 23)) else (if b < 16 then 22 else (if b < 17 then 18 else 19))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 1 else 2)) else (if b < 22 then 3 else (if b < 23 then 4 else 5))))) else (if a < 11 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 10 else (if b < 2 then 11 else 7)) else (if b < 4 then 6 else (if b < 5 then 9 else 8))) else (if b < 9 then (if b < 7 then 20 else (if b < 8 then 21 else 18)) else (if b < 10 then 19 else (if b < 11 then 23 else 22)))) else (if b < 18 then (if b < 15 then (if b < 13 then 1 else (if b < 14 then 0 else 4)) else (if b < 16 then 5 else (if b < 17 then 2 else 3))) else (if b < 21 then (if b < 19 then 15 else (if b < 20 then 14 else 17)) else (if b < 22 then 16 else (if b < 23 then 12 else 13))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 11 else (if b < 2 then 10 else 9)) else (if b < 4 then 8 else (if b < 5 then 7 else 6))) else (if b < 9 then (if b < 7 then 21 else (if b < 8 then 20 else 23)) else (if b < 10 then 22 else (if b < 11 then 18 else 19)))) else (if b < 18 then (if b < 15 then (if b < 13 then 15 else (if b < 14 then 14 else 17)) else (if b < 16 then 16 else (if b < 17 then 12 else 13))) else (if b < 21 then (if b < 19 then 1 else (if b < 20 then 0 else 4)) else (if b < 22 then 5 else (if b < 23 then 2 else 3))))))))) else (if a < 18 then (if a < 15 then (if a < 13 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 12 else (if b < 2 then 13 else 14)) else (if b < 4 then 15 else (if b < 5 then 16 else 17))) else (if b < 9 then (if b < 7 then 2 else (if b < 8 then 3 else 0)) else (if b < 10 then 1 else (if b < 11 then 5 else 4)))) else (if b < 18 then (if b < 15 then (if b < 13 then 8 else (if b < 14 then 9 else 6)) else (if b < 16 then 7 else (if b < 17 then 11 else 10))) else (if b < 21 then (if b < 19 then 22 else (if b < 20 then 23 else 19)) else (if b < 22 then 18 else (if b < 23 then 21 else 20))))) else (if a < 14 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 13 else (if b < 2 then 12 else 16)) else (if b < 4 then 17 else (if b < 5 then 14 else 15))) else (if b < 9 then (if b < 7 then 3 else (if b < 8 then 2 else 5)) else (if b < 10 then 4 else (if b < 11 then 0 else 1)))) else (if b < 18 then (if b < 15 then (if b < 13 then 22 else (if b < 14 then 23 else 19)) else (if b < 16 then 18 else (if b < 17 then 21 else 20))) else (if b < 21 then (if b < 19 then 8 else (if b < 20 then 9 else 6)) else (if b < 22 then 7 else (if b < 23 then 11 else 10))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 14 else (if b < 2 then 15 else 12)) else (if b < 4 then 13 else (if b < 5 then 17 else 16))) else (if b < 9 then (if b < 7 then 8 else (if b < 8 then 9 else 6)) else (if b < 10 then 7 else (if b < 11 then 11 else 10)))) else (if b < 18 then (if b < 15 then (if b < 13 then 2 else (if b < 14 then 3 else 0)) else (if b < 16 then 1 else (if b < 17 then 5 else 4))) else (if b < 21 then (if b < 19 then 23 else (if b < 20 then 22 else 21)) else (if b < 22 then 20 else (if b < 23 then 19 else 18))))))) else (if a < 16 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 15 else (if b < 2 then 14 else 17)) else (if b < 4 then 16 else (if b < 5 then 12 else 13))) else (if b < 9 then (if b < 7 then 9 else (if b < 8 then 8 else 11)) else (if b < 10 then 10 else (if b < 11 then 6 else 7)))) else (if b < 18 then (if b < 15 then (if b < 13 then 23 else (if b < 14 then 22 else 21)) else (if b < 16 then 20 else (if b < 17 then 19 else 18))) else (if b < 21 then (if b < 19 then 2 else (if b < 20 then 3 else 0)) else (if b < 22 then 1 else (if b < 23 then 5 else 4))))) else (if a < 17 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 16 else (if b < 2 then 17 else 13)) else (if b < 4 then 12 else (if b < 5 then 15 else 14))) else (if b < 9 then (if b < 7 then 22 else (if b < 8 then 23 else 19)) else (if b < 10 then 18 else (if b < 11 then 21 else 20)))) else (if b < 18 then (if b < 15 then (if b < 13 then 3 else (if b < 14 then 2 else 5)) else (if b < 16 then 4 else (if b < 17 then 0 else 1))) else (if b < 21 then (if b < 19 then 9 else (if b < 20 then 8 else 11)) else (if b < 22 then 10 else (if b < 23 then 6 else 7))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 17 else (if b < 2 then 16 else 15)) else (if b < 4 then 14 else (if b < 5 then 13 else 12))) else (if b < 9 then (if b < 7 then 23 else (if b < 8 then 22 else 21)) else (if b < 10 then 20 else (if b < 11 then 19 else 18)))) else (if b < 18 then (if b < 15 then (if b < 13 then 9 else (if b < 14 then 8 else 11)) else (if b < 16 then 10 else (if b < 17 then 6 else 7))) else (if b < 21 then (if b < 19 then 3 else (if b < 20 then 2 else 5)) else (if b < 22 then 4 else (if b < 23 then 0 else 1)))))))) else (if a < 21 then (if a < 19 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 18 else (if b < 2 then 19 else 20)) else (if b < 4 then 21 else (if b < 5 then 22 else 23))) else (if b < 9 then (if b < 7 then 4 else (if b < 8 then 5 else 1)) else (if b < 10 then 0 else (if b < 11 then 3 else 2)))) else (if b < 18 then (if b < 15 then (if b < 13 then 10 else (if b < 14 then 11 else 7)) else (if b < 16 then 6 else (if b < 17 then 9 else 8))) else (if b < 21 then (if b < 19 then 16 else (if b < 20 then 17 else 13)) else (if b < 22 then 12 else (if b < 23 then 15 else 14))))) else (if a < 20 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 19 else (if b < 2 then 18 else 22)) else (if b < 4 then 23 else (if b < 5 then 20 else 21))) else (if b < 9 then (if b < 7 then 5 else (if b < 8 then 4 else 3)) else (if b < 10 then 2 else (if b < 11 then 1 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 16 else (if b < 14 then 17 else 13)) else (if b < 16 then 12 else (if b < 17 then 15 else 14))) else (if b < 21 then (if b < 19 then 10 else (if b < 20 then 11 else 7)) else (if b < 22 then 6 else (if b < 23 then 9 else 8))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 20 else (if b < 2 then 21 else 18)) else (if b < 4 then 19 else (if b < 5 then 23 else 22))) else (if b < 9 then (if b < 7 then 10 else (if b < 8 then 11 else 7)) else (if b < 10 then 6 else (if b < 11 then 9 else 8)))) else (if b < 18 then (if b < 15 then (if b < 13 then 4 else (if b < 14 then 5 else 1)) else (if b < 16 then 0 else (if b < 17 then 3 else 2))) else (if b < 21 then (if b < 19 then 17 else (if b < 20 then 16 else 15)) else (if b < 22 then 14 else (if b < 23 then 13 else 12))))))) else (if a < 22 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 21 else (if b < 2 then 20 else 23)) else (if b < 4 then 22 else (if b < 5 then 18 else 19))) else (if b < 9 then (if b < 7 then 11 else (if b < 8 then 10 else 9)) else (if b < 10 then 8 else (if b < 11 then 7 else 6)))) else (if b < 18 then (if b < 15 then (if b < 13 then 17 else (if b < 14 then 16 else 15)) else (if b < 16 then 14 else (if b < 17 then 13 else 12))) else (if b < 21 then (if b < 19 then 4 else (if b < 20 then 5 else 1)) else (if b < 22 then 0 else (if b < 23 then 3 else 2))))) else (if a < 23 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 22 else (if b < 2 then 23 else 19)) else (if b < 4 then 18 else (if b < 5 then 21 else 20))) else (if b < 9 then (if b < 7 then 16 else (if b < 8 then 17 else 13)) else (if b < 10 then 12 else (if b < 11 then 15 else 14)))) else (if b < 18 then (if b < 15 then (if b < 13 then 5 else (if b < 14 then 4 else 3)) else (if b < 16 then 2 else (if b < 17 then 1 else 0))) else (if b < 21 then (if b < 19 then 11 else (if b < 20 then 10 else 9)) else (if b < 22 then 8 else (if b < 23 then 7 else 6))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 23 else (if b < 2 then 22 else 21)) else (if b < 4 then 20 else (if b < 5 then 19 else 18))) else (if b < 9 then (if b < 7 then 17 else (if b < 8 then 16 else 15)) else (if b < 10 then 14 else (if b < 11 then 13 else 12)))) else (if b < 18 then (if b < 15 then (if b < 13 then 11 else (if b < 14 then 10 else 9)) else (if b < 16 then 8 else (if b < 17 then 7 else 6))) else (if b < 21 then (if b < 19 then 5 else (if b < 20 then 4 else 3)) else (if b < 22 then 2 else (if b < 23 then 1 else 0))))))))))

def inv24 (a : ℕ) : ℕ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then 0 else (if a < 2 then 1 else 2)) else (if a < 4 then 4 else (if a < 5 then 3 else 5))) else (if a < 9 then (if a < 7 then 6 else (if a < 8 then 7 else 12)) else (if a < 10 then 18 else (if a < 11 then 13 else 19)))) else (if a < 18 then (if a < 15 then (if a < 13 then 8 else (if a < 14 then 10 else 14)) else (if a < 16 then 20 else (if a < 17 then 16 else 22))) else (if a < 21 then (if a < 19 then 9 else (if a < 20 then 11 else 15)) else (if a < 22 then 21 else (if a < 23 then 17 else 23)))))

def cyc24 (a : ℕ) : ℕ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then 4 else (if a < 2 then 3 else 3)) else (if a < 4 then 2 else (if a < 5 then 2 else 3))) else (if a < 9 then (if a < 7 then 3 else (if a < 8 then 2 else 2)) else (if a < 10 then 1 else (if a < 11 then 1 else 2)))) else (if a < 18 then (if a < 15 then (if a < 13 then 2 else (if a < 14 then 1 else 3)) else (if a < 16 then 2 else (if a < 17 then 2 else 1))) else (if a < 21 then (if a < 19 then 1 else (if a < 20 then 2 else 2)) else (if a < 22 then 3 else (if a < 23 then 1 else 2)))))

def wg24 (a : ℕ) : ℤ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then 134 else (if a < 2 then -48 else -48)) else (if a < 4 then 29 else (if a < 5 then 29 else -48))) else (if a < 9 then (if a < 7 then -48 else (if a < 8 then 22 else 29)) else (if a < 10 then -20 else (if a < 11 then -20 else 29)))) else (if a < 18 then (if a < 15 then (if a < 13 then 29 else (if a < 14 then -20 else -48)) else (if a < 16 then 29 else (if a < 17 then 22 else -20))) else (if a < 21 then (if a < 19 then -20 else (if a < 20 then 29 else 29)) else (if a < 22 then -48 else (if a < 23 then -20 else 22)))))

def wt24 (a : ℕ) : ℤ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then 0 else (if a < 2 then 1 else 1)) else (if a < 4 then 2 else (if a < 5 then 2 else 1))) else (if a < 9 then (if a < 7 then 1 else (if a < 8 then 20 else 2)) else (if a < 10 then 12 else (if a < 11 then 12 else 2)))) else (if a < 18 then (if a < 15 then (if a < 13 then 2 else (if a < 14 then 12 else 1)) else (if a < 16 then 2 else (if a < 17 then 20 else 12))) else (if a < 21 then (if a < 19 then 12 else (if a < 20 then 2 else 2)) else (if a < 22 then 1 else (if a < 23 then 12 else 20)))))

def T0int (a b : ℕ) : ℤ := (if a < 12 then (if a < 6 then (if a < 3 then (if a < 1 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 280 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if a < 2 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 112 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 0 else 112)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))))) else (if a < 4 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 56 else 56)) else (if b < 4 then 28 else (if b < 5 then -28 else 56))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if a < 5 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 56 else 56)) else (if b < 4 then -28 else (if b < 5 then 28 else 56))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 112))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0)))))))) else (if a < 9 then (if a < 7 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 112 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if a < 8 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 52 else (if b < 2 then 38 else -11)) else (if b < 4 then 10 else (if b < 5 then 10 else -11))) else (if b < 9 then (if b < 7 then 38 else (if b < 8 then 52 else 10)) else (if b < 10 then -11 else (if b < 11 then -11 else 10)))) else (if b < 18 then (if b < 15 then (if b < 13 then 10 else (if b < 14 then -11 else -11)) else (if b < 16 then 10 else (if b < 17 then 24 else -18))) else (if b < 21 then (if b < 19 then -11 else (if b < 20 then 10 else 10)) else (if b < 22 then -11 else (if b < 23 then -18 else 24))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 0 else 56)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 56 else (if b < 8 then 0 else 28)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then -28 else (if b < 14 then 0 else 56)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))))) else (if a < 10 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 19 else 19)) else (if b < 4 then 19 else (if b < 5 then -9 else 26))) else (if b < 9 then (if b < 7 then 19 else (if b < 8 then 26 else 19)) else (if b < 10 then -2 else (if b < 11 then -9 else 19)))) else (if b < 18 then (if b < 15 then (if b < 13 then -9 else (if b < 14 then -9 else 26)) else (if b < 16 then 19 else (if b < 17 then -2 else -9))) else (if b < 21 then (if b < 19 then -2 else (if b < 20 then -9 else -9)) else (if b < 22 then 19 else (if b < 23 then -9 else 26))))) else (if a < 11 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 19 else 26)) else (if b < 4 then -9 else (if b < 5 then 19 else 19))) else (if b < 9 then (if b < 7 then 19 else (if b < 8 then 26 else 19)) else (if b < 10 then -9 else (if b < 11 then -2 else 19)))) else (if b < 18 then (if b < 15 then (if b < 13 then -9 else (if b < 14 then -2 else 19)) else (if b < 16 then -9 else (if b < 17 then 26 else -9))) else (if b < 21 then (if b < 19 then -9 else (if b < 20 then -9 else 19)) else (if b < 22 then 26 else (if b < 23 then -9 else -2))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 56))) else (if b < 9 then (if b < 7 then 56 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 28)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then -28 else 0)) else (if b < 22 then 56 else (if b < 23 then 0 else 0))))))))) else (if a < 18 then (if a < 15 then (if a < 13 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 0 else 56)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 56 else (if b < 8 then 0 else -28)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 28 else (if b < 14 then 0 else 56)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))) else (if a < 14 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 19 else 26)) else (if b < 4 then 19 else (if b < 5 then -9 else 19))) else (if b < 9 then (if b < 7 then 19 else (if b < 8 then 26 else -9)) else (if b < 10 then -9 else (if b < 11 then -2 else -9)))) else (if b < 18 then (if b < 15 then (if b < 13 then 19 else (if b < 14 then -2 else 19)) else (if b < 16 then 19 else (if b < 17 then 26 else -9))) else (if b < 21 then (if b < 19 then -9 else (if b < 20 then 19 else -9)) else (if b < 22 then 26 else (if b < 23 then -9 else -2))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 112)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 0 else (if b < 23 then 0 else 0))))))) else (if a < 16 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 56 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 56)) else (if b < 16 then 28 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else -28)) else (if b < 22 then 56 else (if b < 23 then 0 else 0))))) else (if a < 17 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 52 else (if b < 2 then -11 else -11)) else (if b < 4 then 10 else (if b < 5 then 10 else 38))) else (if b < 9 then (if b < 7 then -11 else (if b < 8 then 24 else 10)) else (if b < 10 then -18 else (if b < 11 then -11 else 10)))) else (if b < 18 then (if b < 15 then (if b < 13 then 10 else (if b < 14 then -11 else 38)) else (if b < 16 then 10 else (if b < 17 then 52 else -11))) else (if b < 21 then (if b < 19 then -18 else (if b < 20 then 10 else 10)) else (if b < 22 then -11 else (if b < 23 then -11 else 24))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 26 else 19)) else (if b < 4 then -9 else (if b < 5 then 19 else 19))) else (if b < 9 then (if b < 7 then 26 else (if b < 8 then -2 else -9)) else (if b < 10 then -9 else (if b < 11 then -9 else 19)))) else (if b < 18 then (if b < 15 then (if b < 13 then 19 else (if b < 14 then -9 else 19)) else (if b < 16 then 19 else (if b < 17 then 26 else -2))) else (if b < 21 then (if b < 19 then -9 else (if b < 20 then -9 else -9)) else (if b < 22 then 19 else (if b < 23 then -2 else 26)))))))) else (if a < 21 then (if a < 19 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 19 else 19)) else (if b < 4 then -9 else (if b < 5 then 19 else 26))) else (if b < 9 then (if b < 7 then 19 else (if b < 8 then 26 else -9)) else (if b < 10 then -2 else (if b < 11 then -9 else -9)))) else (if b < 18 then (if b < 15 then (if b < 13 then 19 else (if b < 14 then -9 else 26)) else (if b < 16 then -9 else (if b < 17 then -2 else -9))) else (if b < 21 then (if b < 19 then -2 else (if b < 20 then 19 else 19)) else (if b < 22 then 19 else (if b < 23 then -9 else 26))))) else (if a < 20 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 56))) else (if b < 9 then (if b < 7 then 56 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else -28)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 28 else 0)) else (if b < 22 then 56 else (if b < 23 then 0 else 0))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 28 else (if b < 2 then 56 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 56)) else (if b < 16 then -28 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 28)) else (if b < 22 then 56 else (if b < 23 then 0 else 0))))))) else (if a < 22 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 112 else (if b < 2 then 0 else 0)) else (if b < 4 then 0 else (if b < 5 then 0 else 0))) else (if b < 9 then (if b < 7 then 0 else (if b < 8 then 0 else 0)) else (if b < 10 then 0 else (if b < 11 then 0 else 0)))) else (if b < 18 then (if b < 15 then (if b < 13 then 0 else (if b < 14 then 0 else 0)) else (if b < 16 then 0 else (if b < 17 then 0 else 0))) else (if b < 21 then (if b < 19 then 0 else (if b < 20 then 0 else 0)) else (if b < 22 then 112 else (if b < 23 then 0 else 0))))) else (if a < 23 then (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then -2 else (if b < 2 then 26 else 19)) else (if b < 4 then 19 else (if b < 5 then -9 else 19))) else (if b < 9 then (if b < 7 then 26 else (if b < 8 then -2 else 19)) else (if b < 10 then -9 else (if b < 11 then -9 else -9)))) else (if b < 18 then (if b < 15 then (if b < 13 then -9 else (if b < 14 then -9 else 19)) else (if b < 16 then -9 else (if b < 17 then 26 else -2))) else (if b < 21 then (if b < 19 then -9 else (if b < 20 then 19 else 19)) else (if b < 22 then 19 else (if b < 23 then -2 else 26))))) else (if b < 12 then (if b < 6 then (if b < 3 then (if b < 1 then 52 else (if b < 2 then -11 else 38)) else (if b < 4 then 10 else (if b < 5 then 10 else -11))) else (if b < 9 then (if b < 7 then -11 else (if b < 8 then 24 else 10)) else (if b < 10 then -11 else (if b < 11 then -18 else 10)))) else (if b < 18 then (if b < 15 then (if b < 13 then 10 else (if b < 14 then -18 else -11)) else (if b < 16 then 10 else (if b < 17 then 24 else -11))) else (if b < 21 then (if b < 19 then -11 else (if b < 20 then 10 else 10)) else (if b < 22 then 38 else (if b < 23 then -11 else 52))))))))))

def sum24 (f : ℕ → ℤ) : ℤ :=
  f 0 + f 1 + f 2 + f 3 + f 4 + f 5 + f 6 + f 7 +
  f 8 + f 9 + f 10 + f 11 + f 12 + f 13 + f 14 + f 15 +
  f 16 + f 17 + f 18 + f 19 + f 20 + f 21 + f 22 + f 23

def all24 (f : ℕ → Bool) : Bool :=
  f 0 && f 1 && f 2 && f 3 && f 4 && f 5 && f 6 && f 7 &&
  f 8 && f 9 && f 10 && f 11 && f 12 && f 13 && f 14 && f 15 &&
  f 16 && f 17 && f 18 && f 19 && f 20 && f 21 && f 22 && f 23

/-- Lehmer code encoding `Equiv.Perm (Fin 4) → Fin 24`. -/
def s4ToNat (π : Equiv.Perm (Fin 4)) : ℕ :=
  6 * (π 0).val +
  2 * ((if (π 2).val < (π 1).val then 1 else 0) + (if (π 3).val < (π 1).val then 1 else 0)) +
  (if (π 3).val < (π 2).val then 1 else 0)

def natToFun4 : ℕ → Fin 4 → Fin 4
  | 0 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 1 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 2 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 3 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 4 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 5 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨0, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 6 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 7 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 8 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 9 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | 10 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 11 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨1, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | 12 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 13 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 14 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨3, by decide⟩)
  | 15 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨3, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | 16 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 17 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨2, by decide⟩ | ⟨1, _⟩ => ⟨3, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | 18 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 19 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨0, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 20 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨2, by decide⟩)
  | 21 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨1, by decide⟩ | ⟨2, _⟩ => ⟨2, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | 22 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨0, by decide⟩ | ⟨3, _⟩ => ⟨1, by decide⟩)
  | 23 => (fun k : Fin 4 => match k with | ⟨0, _⟩ => ⟨3, by decide⟩ | ⟨1, _⟩ => ⟨2, by decide⟩ | ⟨2, _⟩ => ⟨1, by decide⟩ | ⟨3, _⟩ => ⟨0, by decide⟩)
  | _ => id

lemma natToFun4_inv (a : Fin 24) (k : Fin 4) :
    natToFun4 a.val (natToFun4 (inv24 a.val) k) = k := by
  revert a k; decide +kernel

lemma natToFun4_inv' (a : Fin 24) (k : Fin 4) :
    natToFun4 (inv24 a.val) (natToFun4 a.val k) = k := by
  revert a k; decide +kernel

def natToS4 (a : Fin 24) : Equiv.Perm (Fin 4) where
  toFun := natToFun4 a.val
  invFun := natToFun4 (inv24 a.val)
  left_inv := natToFun4_inv' a
  right_inv := natToFun4_inv a

lemma s4ToNat_lt (π : Equiv.Perm (Fin 4)) : s4ToNat π < 24 := by
  revert π; decide +kernel

def s4Equiv : Equiv.Perm (Fin 4) ≃ Fin 24 where
  toFun π := ⟨s4ToNat π, s4ToNat_lt π⟩
  invFun := natToS4
  left_inv := by intro π; revert π; decide +kernel
  right_inv := by intro a; revert a; decide +kernel

lemma s4Equiv_one : (s4Equiv 1).val = 0 := by decide +kernel

lemma s4Equiv_mul (a b : Equiv.Perm (Fin 4)) :
    (s4Equiv (a * b)).val = mul24 (s4Equiv a).val (s4Equiv b).val := by
  revert a b; decide +kernel

lemma s4Equiv_inv (a : Equiv.Perm (Fin 4)) :
    (s4Equiv a⁻¹).val = inv24 (s4Equiv a).val := by
  revert a; decide +kernel

def fixCount4 (π : Equiv.Perm (Fin 4)) : ℕ :=
  (if π 0 = 0 then 1 else 0) + (if π 1 = 1 then 1 else 0) +
  (if π 2 = 2 then 1 else 0) + (if π 3 = 3 then 1 else 0)

def cycleCount4 (π : Equiv.Perm (Fin 4)) : ℕ :=
  match fixCount4 π, fixCount4 (π * π) with
  | 4, 4 => 4
  | 2, 4 => 3
  | 1, 1 => 2
  | 0, 4 => 2
  | _, _ => 1

def cycleWeight4 (π : Equiv.Perm (Fin 4)) : ℚ :=
  match fixCount4 π, fixCount4 (π * π) with
  | 4, 4 => 0
  | 2, 4 => 1
  | 1, 1 => 2
  | 0, 4 => 20
  | _, _ => 12

def wg4 (π σ : Equiv.Perm (Fin 4)) : ℚ :=
  let τ := π⁻¹ * σ
  match fixCount4 τ, fixCount4 (τ * τ) with
  | 4, 4 => 67 / 10080
  | 2, 4 => -1 / 420
  | 1, 1 => 29 / 20160
  | 0, 4 => 11 / 10080
  | _, _ => -1 / 1008

def T4 (a b s : Equiv.Perm (Fin 4)) : ℚ :=
  ∑ τ : Equiv.Perm (Fin 4), wg4 s τ * (2 : ℚ) ^ (cycleCount4 (τ⁻¹ * a) + cycleCount4 (τ⁻¹ * b))

lemma cycleCount4_eq_cyc24 (π : Equiv.Perm (Fin 4)) :
    cycleCount4 π = cyc24 (s4Equiv π).val := by
  revert π; decide +kernel

lemma cycleCount4_inv (π : Equiv.Perm (Fin 4)) : cycleCount4 π⁻¹ = cycleCount4 π := by
  revert π; decide +kernel

lemma cycleCount4_one : cycleCount4 1 = 4 := by decide +kernel

lemma cycleCount4_le_three_of_ne_one {π : Equiv.Perm (Fin 4)} (h : π ≠ 1) :
    cycleCount4 π ≤ 3 := by
  revert π h; decide +kernel

lemma cycleWeight4_eq_wt24 (π : Equiv.Perm (Fin 4)) :
    cycleWeight4 π = (wt24 (s4Equiv π).val : ℚ) := by
  revert π; decide +kernel

lemma cycleWeight4_pos {π : Equiv.Perm (Fin 4)} (h : π ≠ 1) :
    0 < cycleWeight4 π := by
  revert π h; decide +kernel

lemma wg4_eq_wg24 (π σ : Equiv.Perm (Fin 4)) :
    wg4 π σ = (wg24 (s4Equiv (π⁻¹ * σ)).val : ℚ) / 20160 := by
  revert π σ; decide +kernel

lemma sum_s4_eq_sum24 (f : ℕ → ℤ) :
    (∑ π : Equiv.Perm (Fin 4), f (s4Equiv π).val) = sum24 f := by
  rw [← Equiv.sum_comp s4Equiv.symm]
  simp only [Equiv.apply_symm_apply]
  rw [Fin.sum_univ_def]
  simp only [List.finRange, List.ofFn_succ, List.ofFn_zero, List.map_cons, List.map_nil,
    List.sum_cons, List.sum_nil, add_zero, Fin.val_zero, Fin.val_succ, sum24]
  ring

lemma all24_iff {f : ℕ → Bool} : all24 f = true ↔ ∀ i : Fin 24, f i.val = true := by
  constructor
  · intro h i
    simp only [all24, Bool.and_eq_true] at h
    rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩,
      h11⟩, h12⟩, h13⟩, h14⟩, h15⟩, h16⟩, h17⟩, h18⟩, h19⟩, h20⟩, h21⟩, h22⟩, h23⟩
    fin_cases i <;> assumption
  · intro h
    simp only [all24, Bool.and_eq_true]
    exact ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h 0, h 1⟩, h 2⟩, h 3⟩, h 4⟩, h 5⟩, h 6⟩, h 7⟩, h 8⟩, h 9⟩, h 10⟩,
      h 11⟩, h 12⟩, h 13⟩, h 14⟩, h 15⟩, h 16⟩, h 17⟩, h 18⟩, h 19⟩, h 20⟩, h 21⟩, h 22⟩, h 23⟩

def checkWgG4 : Bool :=
  all24 fun a => all24 fun b =>
    sum24 (fun t => wg24 (mul24 (inv24 a) t) * ((4 : ℤ) ^ cyc24 (mul24 (inv24 t) b)))
      == (if a == b then 20160 else 0)

def checkT0 : Bool :=
  all24 fun u => all24 fun v =>
    72 * T0int u v ==
      sum24 (fun t => wg24 (mul24 (inv24 v) t) * ((2 : ℤ) ^ (cyc24 t + cyc24 (mul24 (inv24 t) u))))

def checkKnabeOne (j : ℕ) : Bool :=
  let lhs := sum24 fun ap => sum24 fun bp =>
    if ap == bp then 0 else
      let q := sum24 fun s =>
        let si := inv24 s
        T0int j s * T0int s ap * T0int (mul24 si j) (mul24 si bp)
      wt24 (mul24 (inv24 ap) bp) * (Int.natAbs q : ℤ)
  64 * lhs <= 25 * (280 * 280 * 280) * wt24 j

lemma h_checkWgG4 : checkWgG4 = true := by decide +kernel
lemma h_checkT0 : checkT0 = true := by decide +kernel
lemma h_checkK1 : checkKnabeOne 1 = true := by decide +kernel
lemma h_checkK3 : checkKnabeOne 3 = true := by decide +kernel
lemma h_checkK7 : checkKnabeOne 7 = true := by decide +kernel
lemma h_checkK9 : checkKnabeOne 9 = true := by decide +kernel

lemma wg4_mul_G4 (π σ : Equiv.Perm (Fin 4)) :
    ∑ τ : Equiv.Perm (Fin 4), wg4 π τ * (4 : ℚ) ^ cycleCount4 (τ⁻¹ * σ) =
      if π = σ then 1 else 0 := by
  have h1 := (all24_iff.mp (all24_iff.mp h_checkWgG4 (s4Equiv π)) (s4Equiv σ))
  simp only [beq_iff_eq] at h1
  have h2 : ∑ τ : Equiv.Perm (Fin 4),
      (wg24 (mul24 (inv24 (s4Equiv π).val) (s4Equiv τ).val) *
        (4 : ℤ) ^ cyc24 (mul24 (inv24 (s4Equiv τ).val) (s4Equiv σ).val)) =
      if (s4Equiv π).val = (s4Equiv σ).val then (20160 : ℤ) else 0 := by
    rw [sum_s4_eq_sum24 (fun t => wg24 (mul24 (inv24 (s4Equiv π).val) t) *
        (4 : ℤ) ^ cyc24 (mul24 (inv24 t) (s4Equiv σ).val))]
    exact h1
  have hcast : ((∑ τ : Equiv.Perm (Fin 4),
      (wg24 (mul24 (inv24 (s4Equiv π).val) (s4Equiv τ).val) *
        (4 : ℤ) ^ cyc24 (mul24 (inv24 (s4Equiv τ).val) (s4Equiv σ).val)) : ℤ) : ℚ) =
      if π = σ then 20160 else 0 := by
    rw [h2]
    split_ifs with hA hB hB
    · rfl
    · exfalso; exact hB (s4Equiv.injective (Fin.ext hA))
    · exfalso; exact hA (congrArg Fin.val (congrArg s4Equiv hB))
    · rfl
  have hsum : (∑ τ : Equiv.Perm (Fin 4), wg4 π τ * (4 : ℚ) ^ cycleCount4 (τ⁻¹ * σ)) =
      ((∑ τ : Equiv.Perm (Fin 4),
        (wg24 (mul24 (inv24 (s4Equiv π).val) (s4Equiv τ).val) *
          (4 : ℤ) ^ cyc24 (mul24 (inv24 (s4Equiv τ).val) (s4Equiv σ).val)) : ℤ) : ℚ) / 20160 := by
    push_cast
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun τ _ => ?_
    rw [wg4_eq_wg24, cycleCount4_eq_cyc24, s4Equiv_mul, s4Equiv_inv, s4Equiv_mul, s4Equiv_inv]
    ring
  rw [hsum, hcast]
  split_ifs <;> norm_num

lemma T4_eq_T0int (a b s : Equiv.Perm (Fin 4)) :
    T4 a b s = (T0int (s4Equiv (a⁻¹ * b)).val (s4Equiv (a⁻¹ * s)).val : ℚ) / 280 := by
  unfold T4
  rw [← Equiv.sum_comp (Equiv.mulLeft a)]
  have h1 := (all24_iff.mp (all24_iff.mp h_checkT0 (s4Equiv (a⁻¹ * b))) (s4Equiv (a⁻¹ * s)))
  simp only [beq_iff_eq] at h1
  have h2 : 72 * T0int (s4Equiv (a⁻¹ * b)).val (s4Equiv (a⁻¹ * s)).val =
      ∑ τ : Equiv.Perm (Fin 4),
        wg24 (mul24 (inv24 (s4Equiv (a⁻¹ * s)).val) (s4Equiv τ).val) *
          (2 : ℤ) ^ (cyc24 (s4Equiv τ).val + cyc24 (mul24 (inv24 (s4Equiv τ).val) (s4Equiv (a⁻¹ * b)).val)) := by
    rw [sum_s4_eq_sum24 (fun t => wg24 (mul24 (inv24 (s4Equiv (a⁻¹ * s)).val) t) *
        (2 : ℤ) ^ (cyc24 t + cyc24 (mul24 (inv24 t) (s4Equiv (a⁻¹ * b)).val)))]
    exact h1
  have hcast : ((72 * T0int (s4Equiv (a⁻¹ * b)).val (s4Equiv (a⁻¹ * s)).val : ℤ) : ℚ) / 20160 =
      (T0int (s4Equiv (a⁻¹ * b)).val (s4Equiv (a⁻¹ * s)).val : ℚ) / 280 := by
    push_cast; ring
  rw [← hcast, h2]
  push_cast
  rw [Finset.sum_div]
  refine Finset.sum_congr rfl fun τ _ => ?_
  simp only [Equiv.coe_mulLeft]
  have hinv1 : (a * τ)⁻¹ * a = τ⁻¹ := by group
  have hinv2 : (a * τ)⁻¹ * b = τ⁻¹ * (a⁻¹ * b) := by group
  have hinv3 : s⁻¹ * (a * τ) = (a⁻¹ * s)⁻¹ * τ := by group
  rw [wg4_eq_wg24, hinv1, hinv2, hinv3, cycleCount4_inv, cycleCount4_eq_cyc24, cycleCount4_eq_cyc24]
  simp only [s4Equiv_mul, s4Equiv_inv]
  ring

lemma T4_diag (a s : Equiv.Perm (Fin 4)) : T4 a a s = if s = a then 1 else 0 := by
  rw [T4_eq_T0int]
  have h1 : a⁻¹ * a = 1 := inv_mul_cancel a
  rw [h1, s4Equiv_one]
  have h0 : ∀ v : Fin 24, T0int 0 v.val = if v.val = 0 then 280 else 0 := by decide +kernel
  rw [h0 (s4Equiv (a⁻¹ * s))]
  split_ifs with hA hB hB
  · norm_num
  · exfalso; apply hB
    have : a⁻¹ * s = 1 := s4Equiv.injective (Fin.ext (by rw [hA, s4Equiv_one]))
    exact (inv_mul_eq_one.mp this).symm
  · exfalso; apply hA
    rw [hB, inv_mul_cancel, s4Equiv_one]
  · norm_num

lemma T4_left_inv (g a b s : Equiv.Perm (Fin 4)) :
    T4 (g * a) (g * b) (g * s) = T4 a b s := by
  rw [T4_eq_T0int, T4_eq_T0int]
  have h1 : (g * a)⁻¹ * (g * b) = a⁻¹ * b := by group
  have h2 : (g * a)⁻¹ * (g * s) = a⁻¹ * s := by group
  rw [h1, h2]

lemma fixCount4_conj (g π : Equiv.Perm (Fin 4)) :
    fixCount4 (g * π * g⁻¹) = fixCount4 π := by
  have hcard : ∀ σ : Equiv.Perm (Fin 4),
      fixCount4 σ = (Finset.univ.filter fun k : Fin 4 => σ k = k).card := by
    intro σ
    have h4 : (Finset.univ : Finset (Fin 4)) = {0, 1, 2, 3} := by decide
    rw [h4]
    simp only [Finset.filter_insert, Finset.filter_singleton, fixCount4]
    split_ifs <;> simp
  rw [hcard, hcard]
  refine Finset.card_bij (fun k _ => g⁻¹ k) ?_ ?_ ?_
  · intro k hk
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hk ⊢
    calc π (g⁻¹ k) = g⁻¹ ((g * π * g⁻¹) k) := by simp [Equiv.Perm.mul_apply]
      _ = g⁻¹ k := by rw [hk]
  · intro k₁ _ k₂ _ h; exact g⁻¹.injective h
  · intro k hk
    refine ⟨g k, ?_, by simp⟩
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hk ⊢
    simp [Equiv.Perm.mul_apply, hk]

lemma cycleCount4_conj (g π : Equiv.Perm (Fin 4)) :
    cycleCount4 (g * π * g⁻¹) = cycleCount4 π := by
  unfold cycleCount4
  have h2 : (g * π * g⁻¹) * (g * π * g⁻¹) = g * (π * π) * g⁻¹ := by group
  rw [h2, fixCount4_conj, fixCount4_conj]

lemma cycleWeight4_conj (g π : Equiv.Perm (Fin 4)) :
    cycleWeight4 (g * π * g⁻¹) = cycleWeight4 π := by
  unfold cycleWeight4
  have h2 : (g * π * g⁻¹) * (g * π * g⁻¹) = g * (π * π) * g⁻¹ := by group
  rw [h2, fixCount4_conj, fixCount4_conj]

lemma wg4_conj (g π σ : Equiv.Perm (Fin 4)) :
    wg4 (g * π * g⁻¹) (g * σ * g⁻¹) = wg4 π σ := by
  unfold wg4
  dsimp only
  have h1 : (g * π * g⁻¹)⁻¹ * (g * σ * g⁻¹) = g * (π⁻¹ * σ) * g⁻¹ := by group
  have h2 : (g * (π⁻¹ * σ) * g⁻¹) * (g * (π⁻¹ * σ) * g⁻¹) = g * ((π⁻¹ * σ) * (π⁻¹ * σ)) * g⁻¹ := by group
  rw [h1, h2, fixCount4_conj, fixCount4_conj]

lemma T4_conj_inv (g a b s : Equiv.Perm (Fin 4)) :
    T4 (g * a * g⁻¹) (g * b * g⁻¹) (g * s * g⁻¹) = T4 a b s := by
  unfold T4
  rw [← Equiv.sum_comp (Equiv.permCongr g)]
  refine Finset.sum_congr rfl fun τ _ => ?_
  have hc : Equiv.permCongr g τ = g * τ * g⁻¹ := by ext k; simp
  rw [hc, wg4_conj]
  have h1 : (g * τ * g⁻¹)⁻¹ * (g * a * g⁻¹) = g * (τ⁻¹ * a) * g⁻¹ := by group
  have h2 : (g * τ * g⁻¹)⁻¹ * (g * b * g⁻¹) = g * (τ⁻¹ * b) * g⁻¹ := by group
  rw [h1, h2, cycleCount4_conj, cycleCount4_conj]

lemma knabe_weighted_l1_of_check {j : Equiv.Perm (Fin 4)}
    (hj : checkKnabeOne (s4Equiv j).val = true) :
    ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
      (if a' = b' then (0 : ℚ) else
        cycleWeight4 (a'⁻¹ * b') *
          |∑ s : Equiv.Perm (Fin 4), T4 1 j s * T4 1 s a' * T4 s j b'|) ≤
      (25 / 64 : ℚ) * cycleWeight4 j := by
  let S : ℤ := sum24 fun ap => sum24 fun bp =>
    if ap == bp then 0 else
      let q := sum24 fun s =>
        let si := inv24 s
        T0int (s4Equiv j).val s * T0int s ap * T0int (mul24 si (s4Equiv j).val) (mul24 si bp)
      wt24 (mul24 (inv24 ap) bp) * (Int.natAbs q : ℤ)
  have hdec : 64 * S ≤ 25 * (280 * 280 * 280) * wt24 (s4Equiv j).val := by
    simpa [checkKnabeOne, S, decide_eq_true_eq] using hj
  have hcast : ((64 * S : ℤ) : ℚ) ≤ ((25 * (280 * 280 * 280) * wt24 (s4Equiv j).val : ℤ) : ℚ) := by
    exact_mod_cast hdec
  have hsum : (∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
      (if a' = b' then (0 : ℚ) else
        cycleWeight4 (a'⁻¹ * b') *
          |∑ s : Equiv.Perm (Fin 4), T4 1 j s * T4 1 s a' * T4 s j b'|)) =
      (S : ℚ) / (280 * 280 * 280) := by
    have hS : S = ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
        if (s4Equiv a').val == (s4Equiv b').val then (0 : ℤ) else
          wt24 (mul24 (inv24 (s4Equiv a').val) (s4Equiv b').val) *
            (Int.natAbs (∑ s : Equiv.Perm (Fin 4),
              T0int (s4Equiv j).val (s4Equiv s).val *
              T0int (s4Equiv s).val (s4Equiv a').val *
              T0int (mul24 (inv24 (s4Equiv s).val) (s4Equiv j).val)
                (mul24 (inv24 (s4Equiv s).val) (s4Equiv b').val)) : ℤ) := by
      dsimp only [S]
      rw [← sum_s4_eq_sum24]
      refine Finset.sum_congr rfl fun a' _ => ?_
      rw [← sum_s4_eq_sum24]
      refine Finset.sum_congr rfl fun b' _ => ?_
      split_ifs
      · rfl
      · congr 2
        rw [← sum_s4_eq_sum24 (fun s => T0int (s4Equiv j).val s * T0int s (s4Equiv a').val *
          T0int (mul24 (inv24 s) (s4Equiv j).val) (mul24 (inv24 s) (s4Equiv b').val))]
    rw [hS]
    push_cast
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun a' _ => ?_
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun b' _ => ?_
    split_ifs with h1 h2 h2
    · norm_num
    · exfalso; exact h2 (beq_iff_eq.mpr (congrArg Fin.val (congrArg s4Equiv h1)))
    · exfalso; exact h1 (s4Equiv.injective (Fin.ext (beq_iff_eq.mp h2)))
    · rw [cycleWeight4_eq_wt24, s4Equiv_mul, s4Equiv_inv]
      let qInt : ℤ := ∑ s : Equiv.Perm (Fin 4),
        T0int (s4Equiv j).val (s4Equiv s).val *
        T0int (s4Equiv s).val (s4Equiv a').val *
        T0int (mul24 (inv24 (s4Equiv s).val) (s4Equiv j).val)
          (mul24 (inv24 (s4Equiv s).val) (s4Equiv b').val)
      have hq : (∑ s : Equiv.Perm (Fin 4), T4 1 j s * T4 1 s a' * T4 s j b') =
          (qInt : ℚ) / (280 * 280 * 280) := by
        dsimp only [qInt]
        push_cast
        rw [Finset.sum_div]
        refine Finset.sum_congr rfl fun s _ => ?_
        rw [T4_eq_T0int, T4_eq_T0int, T4_eq_T0int]
        simp only [inv_one, one_mul, s4Equiv_mul, s4Equiv_inv]
        ring
      rw [hq, abs_div, abs_of_pos (by norm_num : (0 : ℚ) < 280 * 280 * 280)]
      dsimp only [qInt]
      push_cast
      ring
  rw [hsum, cycleWeight4_eq_wt24]
  push_cast at hcast
  linarith

lemma exists_conj_rep {u : Equiv.Perm (Fin 4)} (hu : u ≠ 1) :
    ∃ g : Equiv.Perm (Fin 4),
      (s4Equiv (g * u * g⁻¹)).val = 1 ∨
      (s4Equiv (g * u * g⁻¹)).val = 3 ∨
      (s4Equiv (g * u * g⁻¹)).val = 7 ∨
      (s4Equiv (g * u * g⁻¹)).val = 9 := by
  revert u hu; decide +kernel

/-- Exact weighted-L1 Knabe certificate on all non-diagonal pairs `(a, b)` of `S_4`. -/
theorem knabe_weighted_l1_cert (a b : Equiv.Perm (Fin 4)) (hab : a ≠ b) :
    ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
      (if a' = b' then (0 : ℚ) else
        cycleWeight4 (a'⁻¹ * b') *
          |∑ s : Equiv.Perm (Fin 4), T4 a b s * T4 a s a' * T4 s b b'|) ≤
      (25 / 64 : ℚ) * cycleWeight4 (a⁻¹ * b) := by
  have hu : a⁻¹ * b ≠ 1 := by
    intro h; exact hab (inv_mul_eq_one.mp h)
  obtain ⟨g, hg⟩ := exists_conj_rep hu
  set j := g * (a⁻¹ * b) * g⁻¹
  have hj_check : checkKnabeOne (s4Equiv j).val = true := by
    rcases hg with h | h | h | h <;> rw [h]
    · exact h_checkK1
    · exact h_checkK3
    · exact h_checkK7
    · exact h_checkK9
  have hbase := knabe_weighted_l1_of_check hj_check
  have hwt : cycleWeight4 j = cycleWeight4 (a⁻¹ * b) := cycleWeight4_conj g (a⁻¹ * b)
  rw [hwt] at hbase
  refine le_trans (le_of_eq ?_) hbase
  let φ : Equiv.Perm (Fin 4) ≃ Equiv.Perm (Fin 4) :=
    (Equiv.mulLeft a⁻¹).trans (Equiv.permCongr g)
  rw [← Equiv.sum_comp φ.symm]
  refine Finset.sum_congr rfl fun a' _ => ?_
  rw [← Equiv.sum_comp φ.symm]
  refine Finset.sum_congr rfl fun b' _ => ?_
  have hφ : ∀ x, φ x = g * (a⁻¹ * x) * g⁻¹ := fun x => by
    ext k; simp [φ]
  have hφ_symm_eq : ∀ x, φ.symm x = a * (g⁻¹ * x * g) := fun x => by
    apply φ.injective
    rw [Equiv.apply_symm_apply, hφ]
    group
  split_ifs with h1 h2 h2
  · rfl
  · exfalso; exact h2 (φ.symm.injective h1)
  · exfalso; exact h1 (congrArg φ.symm h2)
  · have hw : cycleWeight4 ((φ.symm a')⁻¹ * φ.symm b') = cycleWeight4 (a'⁻¹ * b') := by
      rw [hφ_symm_eq, hφ_symm_eq]
      have : (a * (g⁻¹ * a' * g))⁻¹ * (a * (g⁻¹ * b' * g)) = g⁻¹ * (a'⁻¹ * b') * g := by group
      rw [this]
      simpa using cycleWeight4_conj g⁻¹ (a'⁻¹ * b')
    have hs : (∑ s : Equiv.Perm (Fin 4), T4 a b s * T4 a s (φ.symm a') * T4 s b (φ.symm b')) =
        ∑ s : Equiv.Perm (Fin 4), T4 1 j s * T4 1 s a' * T4 s j b' := by
      rw [← Equiv.sum_comp φ.symm]
      refine Finset.sum_congr rfl fun s _ => ?_
      have hT1 : T4 a b (φ.symm s) = T4 1 j s := by
        rw [hφ_symm_eq, ← T4_left_inv a⁻¹, ← T4_conj_inv g]
        have e1 : g * (a⁻¹ * a) * g⁻¹ = 1 := by group
        have e2 : g * (a⁻¹ * b) * g⁻¹ = j := rfl
        have e3 : g * (a⁻¹ * (a * (g⁻¹ * s * g))) * g⁻¹ = s := by group
        rw [e1, e2, e3]
      have hT2 : T4 a (φ.symm s) (φ.symm a') = T4 1 s a' := by
        rw [hφ_symm_eq, hφ_symm_eq, ← T4_left_inv a⁻¹, ← T4_conj_inv g]
        have e1 : g * (a⁻¹ * a) * g⁻¹ = 1 := by group
        have e2 : g * (a⁻¹ * (a * (g⁻¹ * s * g))) * g⁻¹ = s := by group
        have e3 : g * (a⁻¹ * (a * (g⁻¹ * a' * g))) * g⁻¹ = a' := by group
        rw [e1, e2, e3]
      have hT3 : T4 (φ.symm s) b (φ.symm b') = T4 s j b' := by
        rw [hφ_symm_eq, hφ_symm_eq, ← T4_left_inv a⁻¹, ← T4_conj_inv g]
        have e1 : g * (a⁻¹ * (a * (g⁻¹ * s * g))) * g⁻¹ = s := by group
        have e2 : g * (a⁻¹ * b) * g⁻¹ = j := rfl
        have e3 : g * (a⁻¹ * (a * (g⁻¹ * b' * g))) * g⁻¹ = b' := by group
        rw [e1, e2, e3]
      rw [hT1, hT2, hT3]
    rw [hw, hs]

end S4Finite

end NoisyBrickwork
end Mod_Sec1_Knabe

section Mod_Sec1b_Abstract
open scoped BigOperators Matrix

namespace NoisyBrickwork

section AbstractGap

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]

/-- An orthogonal projection on a complex inner product space: symmetric and idempotent. -/
structure IsOrthoProj (P : E →ₗ[ℂ] E) : Prop where
  symm : P.IsSymmetric
  idem : P ∘ₗ P = P

lemma IsOrthoProj.apply_apply {P : E →ₗ[ℂ] E} (hP : IsOrthoProj P) (x : E) :
    P (P x) = P x :=
  LinearMap.congr_fun hP.idem x

lemma IsOrthoProj.one : IsOrthoProj (1 : E →ₗ[ℂ] E) where
  symm _ _ := rfl
  idem := rfl

lemma IsOrthoProj.sub_one {P : E →ₗ[ℂ] E} (hP : IsOrthoProj P) :
    IsOrthoProj ((1 : E →ₗ[ℂ] E) - P) where
  symm x y := by
    simp only [LinearMap.sub_apply, Module.End.one_apply, inner_sub_left, inner_sub_right]
    rw [hP.symm x y]
  idem := by
    ext x
    simp [hP.apply_apply]

lemma IsOrthoProj.inner_self_eq_norm_sq {P : E →ₗ[ℂ] E} (hP : IsOrthoProj P) (x : E) :
    (inner ℂ x (P x)).re = ‖P x‖ ^ 2 := by
  have h1 : inner ℂ x (P x) = inner ℂ (P x) (P x) := by
    calc inner ℂ x (P x) = inner ℂ x (P (P x)) := by rw [hP.apply_apply]
      _ = inner ℂ (P x) (P x) := (hP.symm x (P x)).symm
  rw [h1, inner_self_eq_norm_sq_to_K]
  norm_cast

lemma IsOrthoProj.norm_le {P : E →ₗ[ℂ] E} (hP : IsOrthoProj P) (x : E) :
    ‖P x‖ ≤ ‖x‖ := by
  have hQ := hP.sub_one
  have hsum : ‖P x‖ ^ 2 + ‖((1 : E →ₗ[ℂ] E) - P) x‖ ^ 2 = ‖x‖ ^ 2 := by
    rw [← hP.inner_self_eq_norm_sq, ← hQ.inner_self_eq_norm_sq]
    simp only [LinearMap.sub_apply, Module.End.one_apply, inner_sub_right, Complex.sub_re]
    have hx : (inner ℂ x x).re = ‖x‖ ^ 2 := by rw [inner_self_eq_norm_sq_to_K]; norm_cast
    linarith
  nlinarith [sq_nonneg ‖((1 : E →ₗ[ℂ] E) - P) x‖, norm_nonneg (P x), norm_nonneg x]

lemma IsOrthoProj.comp_of_comm {P Q : E →ₗ[ℂ] E} (hP : IsOrthoProj P) (hQ : IsOrthoProj Q)
    (hcomm : P ∘ₗ Q = Q ∘ₗ P) : IsOrthoProj (P ∘ₗ Q) where
  symm x y := by
    calc inner ℂ ((P ∘ₗ Q) x) y = inner ℂ (P (Q x)) y := rfl
      _ = inner ℂ (Q x) (P y) := hP.symm (Q x) y
      _ = inner ℂ x (Q (P y)) := hQ.symm x (P y)
      _ = inner ℂ x ((Q ∘ₗ P) y) := rfl
      _ = inner ℂ x ((P ∘ₗ Q) y) := by rw [hcomm]
  idem := by
    ext x
    simp only [LinearMap.comp_apply]
    have hc : ∀ z, P (Q z) = Q (P z) := LinearMap.congr_fun hcomm
    rw [hc (P (Q x)), hP.apply_apply, ← hc (Q x), hQ.apply_apply]

lemma IsOrthoProj.mem_ker_sub_iff {P : E →ₗ[ℂ] E} (x : E) :
    x ∈ LinearMap.ker ((1 : E →ₗ[ℂ] E) - P) ↔ P x = x := by
  simp only [LinearMap.mem_ker, LinearMap.sub_apply, Module.End.one_apply]
  rw [sub_eq_zero, eq_comm]

lemma IsOrthoProj.mapsTo_orthogonal {P : E →ₗ[ℂ] E} (hP : IsOrthoProj P)
    {K : Submodule ℂ E} (hK : ∀ y ∈ K, P y = y) {x : E} (hx : x ∈ Kᗮ) :
    P x ∈ Kᗮ := by
  rw [Submodule.mem_orthogonal] at hx ⊢
  intro y hy
  calc inner ℂ y (P x) = inner ℂ (P y) x := (hP.symm y x).symm
    _ = inner ℂ y x := by rw [hK y hy]
    _ = 0 := hx y hy

/-- 4-line Two-Projection Spectral Gap Lemma. -/
theorem two_proj_gap {A B : E →ₗ[ℂ] E} (hA : IsOrthoProj A) (hB : IsOrthoProj B)
    {μ : ℝ} (hμ0 : 0 ≤ μ) (_hμ1 : μ ≤ 1)
    (hABA : ∀ x ∈ (LinearMap.ker ((1 : E →ₗ[ℂ] E) - A) ⊓ LinearMap.ker ((1 : E →ₗ[ℂ] E) - B))ᗮ,
      (inner ℂ x (A (B (A x)))).re ≤ μ ^ 2 * ‖x‖ ^ 2) :
    ∀ x ∈ (LinearMap.ker ((1 : E →ₗ[ℂ] E) - A) ⊓ LinearMap.ker ((1 : E →ₗ[ℂ] E) - B))ᗮ,
      (1 - μ) * ‖x‖ ^ 2 ≤ (inner ℂ x ((((1 : E →ₗ[ℂ] E) - A) + ((1 : E →ₗ[ℂ] E) - B)) x)).re := by
  set K := LinearMap.ker ((1 : E →ₗ[ℂ] E) - A) ⊓ LinearMap.ker ((1 : E →ₗ[ℂ] E) - B)
  intro x hx
  have hAxK : A x ∈ Kᗮ :=
    hA.mapsTo_orthogonal (fun y hy => (IsOrthoProj.mem_ker_sub_iff y).mp (Submodule.mem_inf.mp hy).1) hx
  have hBA_sq : ‖B (A x)‖ ^ 2 ≤ μ ^ 2 * ‖A x‖ ^ 2 := by
    have h1 : ‖B (A x)‖ ^ 2 = (inner ℂ (A x) (A (B (A (A x))))).re := by
      rw [hA.apply_apply, ← hB.inner_self_eq_norm_sq (A x)]
      congr 1
      calc inner ℂ (A x) (B (A x)) = inner ℂ (A (A x)) (B (A x)) := by rw [hA.apply_apply]
        _ = inner ℂ (A x) (A (B (A x))) := hA.symm (A x) (B (A x))
    rw [h1]
    exact hABA (A x) hAxK
  have hBA : ‖B (A x)‖ ≤ μ * ‖A x‖ := by
    have : ‖B (A x)‖ ^ 2 ≤ (μ * ‖A x‖) ^ 2 := by rw [mul_pow]; exact hBA_sq
    nlinarith [norm_nonneg (B (A x)), mul_nonneg hμ0 (norm_nonneg (A x))]
  have hcross : (inner ℂ (A x) (B x)).re ≤ μ * ‖A x‖ * ‖B x‖ := by
    have h1 : inner ℂ (A x) (B x) = inner ℂ (B (A x)) (B x) := by
      calc inner ℂ (A x) (B x) = inner ℂ (A x) (B (B x)) := by rw [hB.apply_apply]
        _ = inner ℂ (B (A x)) (B x) := (hB.symm (A x) (B x)).symm
    calc (inner ℂ (A x) (B x)).re = (inner ℂ (B (A x)) (B x)).re := by rw [h1]
      _ ≤ ‖inner ℂ (B (A x)) (B x)‖ := Complex.re_le_norm _
      _ ≤ ‖B (A x)‖ * ‖B x‖ := norm_inner_le_norm _ _
      _ ≤ (μ * ‖A x‖) * ‖B x‖ := mul_le_mul_of_nonneg_right hBA (norm_nonneg (B x))
  have hsum_sq : ‖A x + B x‖ ^ 2 ≤ (1 + μ) * (‖A x‖ ^ 2 + ‖B x‖ ^ 2) := by
    have hns : ‖A x + B x‖ ^ 2 = ‖A x‖ ^ 2 + 2 * (inner ℂ (A x) (B x)).re + ‖B x‖ ^ 2 := by
      have h := norm_add_sq (𝕜 := ℂ) (A x) (B x)
      simpa [RCLike.re_to_complex] using h
    nlinarith [sq_nonneg (‖A x‖ - ‖B x‖)]
  have hAB_re : (inner ℂ x ((A + B) x)).re = ‖A x‖ ^ 2 + ‖B x‖ ^ 2 := by
    simp only [LinearMap.add_apply, inner_add_right, Complex.add_re]
    rw [hA.inner_self_eq_norm_sq, hB.inner_self_eq_norm_sq]
  have hcs : ‖A x‖ ^ 2 + ‖B x‖ ^ 2 ≤ ‖x‖ * ‖A x + B x‖ := by
    rw [← hAB_re]
    calc (inner ℂ x ((A + B) x)).re ≤ ‖inner ℂ x (A x + B x)‖ := Complex.re_le_norm _
      _ ≤ ‖x‖ * ‖A x + B x‖ := norm_inner_le_norm _ _
  have hle : ‖A x‖ ^ 2 + ‖B x‖ ^ 2 ≤ (1 + μ) * ‖x‖ ^ 2 := by
    have hsq : (‖A x‖ ^ 2 + ‖B x‖ ^ 2) ^ 2 ≤ (‖x‖ * ‖A x + B x‖) ^ 2 := by
      have h0 : 0 ≤ ‖A x‖ ^ 2 + ‖B x‖ ^ 2 := by positivity
      exact pow_le_pow_left₀ h0 hcs 2
    have hsq2 : (‖x‖ * ‖A x + B x‖) ^ 2 ≤ (1 + μ) * ‖x‖ ^ 2 * (‖A x‖ ^ 2 + ‖B x‖ ^ 2) := by
      rw [mul_pow]
      have := mul_le_mul_of_nonneg_left hsum_sq (sq_nonneg ‖x‖)
      linarith
    have hprod : (‖A x‖ ^ 2 + ‖B x‖ ^ 2) ^ 2 ≤ (1 + μ) * ‖x‖ ^ 2 * (‖A x‖ ^ 2 + ‖B x‖ ^ 2) :=
      le_trans hsq hsq2
    by_cases h0 : ‖A x‖ ^ 2 + ‖B x‖ ^ 2 = 0
    · rw [h0]; positivity
    · have hpos : 0 < ‖A x‖ ^ 2 + ‖B x‖ ^ 2 := lt_of_le_of_ne (by positivity) (Ne.symm h0)
      nlinarith
  have hgoal : (inner ℂ x ((((1 : E →ₗ[ℂ] E) - A) + ((1 : E →ₗ[ℂ] E) - B)) x)).re =
      2 * ‖x‖ ^ 2 - (‖A x‖ ^ 2 + ‖B x‖ ^ 2) := by
    simp only [LinearMap.add_apply, LinearMap.sub_apply, Module.End.one_apply,
      inner_add_right, inner_sub_right, Complex.add_re, Complex.sub_re]
    have hx : (inner ℂ x x).re = ‖x‖ ^ 2 := by rw [inner_self_eq_norm_sq_to_K]; norm_cast
    rw [hA.inner_self_eq_norm_sq, hB.inner_self_eq_norm_sq, hx]
    ring
  linarith

/-- Helper: inner product of two sums in an orthonormal basis. -/
lemma inner_sum_orthonormal {ι : Type*} [Fintype ι] [DecidableEq ι]
    (b : OrthonormalBasis ι ℂ E) (f g : ι → ℂ) :
    inner ℂ (∑ i : ι, f i • b i) (∑ j : ι, g j • b j) = ∑ i : ι, star (f i) * g i := by
  rw [sum_inner]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [inner_sum]
  have hite : ∀ j : ι, inner ℂ (f i • b i) (g j • b j) = if i = j then star (f i) * g j else 0 := by
    intro j
    rw [inner_smul_left, inner_smul_right, orthonormal_iff_ite.mp b.orthonormal i j]
    split_ifs <;> simp
  simp_rw [hite]
  simp

/-- Symmetric operator lower bound from eigenvalue bound on a finite-dimensional inner product space. -/
lemma symmetric_lower_bound_of_eigenvalues [FiniteDimensional ℂ E]
    {T : E →ₗ[ℂ] E} (hT : T.IsSymmetric) {c : ℝ}
    (hev : ∀ (μ : ℝ) (v : E), v ≠ 0 → T v = (μ : ℂ) • v → c ≤ μ) :
    ∀ x : E, c * ‖x‖ ^ 2 ≤ (inner ℂ x (T x)).re := by
  let n := Module.finrank ℂ E
  let b := hT.eigenvectorBasis (rfl : Module.finrank ℂ E = n)
  let ev := hT.eigenvalues (rfl : Module.finrank ℂ E = n)
  intro x
  have hx : x = ∑ i : Fin n, inner ℂ (b i) x • b i := (b.sum_repr' x).symm
  have hTx : T x = ∑ i : Fin n, ((ev i : ℂ) * inner ℂ (b i) x) • b i := by
    conv_lhs => rw [hx]
    rw [map_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [LinearMap.map_smul]
    have hbi : T (b i) = (ev i : ℂ) • b i := hT.apply_eigenvectorBasis rfl i
    rw [hbi, smul_smul, mul_comm]
  have hinner : (inner ℂ x (T x)).re = ∑ i : Fin n, ev i * ‖inner ℂ (b i) x‖ ^ 2 := by
    have h1 : inner ℂ x (T x) = ∑ i : Fin n, star (inner ℂ (b i) x) * ((ev i : ℂ) * inner ℂ (b i) x) := by
      calc inner ℂ x (T x)
          = inner ℂ (∑ i : Fin n, inner ℂ (b i) x • b i)
              (∑ i : Fin n, ((ev i : ℂ) * inner ℂ (b i) x) • b i) := by rw [← hx, ← hTx]
        _ = _ := inner_sum_orthonormal b (fun i => inner ℂ (b i) x) (fun i => (ev i : ℂ) * inner ℂ (b i) x)
    rw [h1, Complex.re_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hcc : star (inner ℂ (b i) x) * inner ℂ (b i) x = ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hmul2 : star (inner ℂ (b i) x) * ((ev i : ℂ) * inner ℂ (b i) x) =
        ((ev i * ‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      calc star (inner ℂ (b i) x) * ((ev i : ℂ) * inner ℂ (b i) x)
          = (ev i : ℂ) * (star (inner ℂ (b i) x) * inner ℂ (b i) x) := by ring
        _ = (ev i : ℂ) * ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by rw [hcc]
        _ = ((ev i * ‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by push_cast; ring
    rw [hmul2, Complex.ofReal_re]
  have hnorm : ‖x‖ ^ 2 = ∑ i : Fin n, ‖inner ℂ (b i) x‖ ^ 2 := by
    have := b.sum_sq_norm_inner_right x
    linarith
  rw [hinner, hnorm, Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  have hci : c ≤ ev i := hev (ev i) (b i) (b.orthonormal.ne_zero i) (hT.apply_eigenvectorBasis rfl i)
  exact mul_le_mul_of_nonneg_right hci (sq_nonneg _)

/-- Symmetric operator upper bound from eigenvalue bound. -/
lemma symmetric_upper_bound_of_eigenvalues [FiniteDimensional ℂ E]
    {T : E →ₗ[ℂ] E} (hT : T.IsSymmetric) {c : ℝ}
    (hev : ∀ (μ : ℝ) (v : E), v ≠ 0 → T v = (μ : ℂ) • v → μ ≤ c) :
    ∀ x : E, (inner ℂ x (T x)).re ≤ c * ‖x‖ ^ 2 := by
  have hneg : (-T).IsSymmetric := fun x y => by simp [hT x y]
  have hlb := symmetric_lower_bound_of_eigenvalues hneg (c := -c) (fun μ v hv hTv => by
    have h1 : T v = ((-μ : ℝ) : ℂ) • v := by
      simp only [LinearMap.neg_apply] at hTv
      have := congrArg Neg.neg hTv
      simp only [neg_neg, ← neg_smul] at this
      simpa using this
    linarith [hev (-μ) v hv h1])
  intro x
  have := hlb x
  simp only [LinearMap.neg_apply, inner_neg_right, Complex.neg_re] at this
  linarith

/-- Symmetric PSD operator lower bound on `(ker T)ᗮ` from `T^2 ≥ γ T`. -/
lemma gap_of_sq_ge [FiniteDimensional ℂ E] {T : E →ₗ[ℂ] E} (hT : T.IsSymmetric)
    (hpsd : ∀ x : E, 0 ≤ (inner ℂ x (T x)).re)
    {γ : ℝ} (hsq : ∀ x : E, γ * (inner ℂ x (T x)).re ≤ (inner ℂ x (T (T x))).re) :
    ∀ x ∈ (LinearMap.ker T)ᗮ, γ * ‖x‖ ^ 2 ≤ (inner ℂ x (T x)).re := by
  have hinv : ∀ x ∈ (LinearMap.ker T)ᗮ, T x ∈ (LinearMap.ker T)ᗮ := by
    intro x hx
    rw [Submodule.mem_orthogonal] at hx ⊢
    intro y hy
    rw [← hT y x, LinearMap.mem_ker.mp hy, inner_zero_left]
  let Tr : ↥(LinearMap.ker T)ᗮ →ₗ[ℂ] ↥(LinearMap.ker T)ᗮ := T.restrict hinv
  have hTr : Tr.IsSymmetric := fun x y => hT x.1 y.1
  have hlb := symmetric_lower_bound_of_eigenvalues hTr (c := γ) (fun μ v hv hTv => by
    have hv' : (v : E) ≠ 0 := fun h => hv (Subtype.ext h)
    have hTv' : T (v : E) = (μ : ℂ) • (v : E) := congrArg Subtype.val hTv
    have hμ0 : μ ≠ 0 := by
      intro h0
      rw [h0, Complex.ofReal_zero, zero_smul] at hTv'
      have hker : (v : E) ∈ LinearMap.ker T := hTv'
      have horth := (Submodule.mem_orthogonal (LinearMap.ker T) (v : E)).mp v.2 (v : E) hker
      exact hv' (inner_self_eq_zero.mp horth)
    have h1 : (inner ℂ (v : E) (T (v : E))).re = μ * ‖(v : E)‖ ^ 2 := by
      rw [hTv', inner_smul_right, inner_self_eq_norm_sq_to_K]
      simp [sq]
    have h2 : (inner ℂ (v : E) (T (T (v : E)))).re = μ ^ 2 * ‖(v : E)‖ ^ 2 := by
      rw [hTv', LinearMap.map_smul, hTv', smul_smul, inner_smul_right, inner_self_eq_norm_sq_to_K]
      simp [sq]
    have hpos : 0 < ‖(v : E)‖ ^ 2 := sq_pos_of_pos (norm_pos_iff.mpr hv')
    have hμnonneg : 0 ≤ μ := by
      have hp := hpsd (v : E)
      rw [h1] at hp
      nlinarith
    have hμpos : 0 < μ := lt_of_le_of_ne hμnonneg (Ne.symm hμ0)
    have h3 := hsq (v : E)
    rw [h1, h2] at h3
    have hmp : 0 < μ * ‖(v : E)‖ ^ 2 := mul_pos hμpos hpos
    nlinarith)
  intro x hx
  exact hlb ⟨x, hx⟩

/-- Converse: if `T` is symmetric PSD and `T ≥ γ I` on `(ker T)ᗮ`, then `T^2 ≥ γ T` on all of `E`. -/
lemma sq_ge_of_gap_psd [FiniteDimensional ℂ E] {T : E →ₗ[ℂ] E} (hT : T.IsSymmetric)
    (hpsd : ∀ x : E, 0 ≤ (inner ℂ x (T x)).re)
    {γ : ℝ} (hgap : ∀ x ∈ (LinearMap.ker T)ᗮ, γ * ‖x‖ ^ 2 ≤ (inner ℂ x (T x)).re) :
    ∀ x : E, γ * (inner ℂ x (T x)).re ≤ (inner ℂ x (T (T x))).re := by
  let n := Module.finrank ℂ E
  let b := hT.eigenvectorBasis (rfl : Module.finrank ℂ E = n)
  let ev := hT.eigenvalues (rfl : Module.finrank ℂ E = n)
  have hev_sq : ∀ i : Fin n, γ * ev i ≤ ev i ^ 2 := by
    intro i
    have hnorm1 : ‖b i‖ = 1 := b.orthonormal.1 i
    have hbi_eq : T (b i) = (ev i : ℂ) • b i := hT.apply_eigenvectorBasis rfl i
    have hnn : 0 ≤ ev i := by
      have hp := hpsd (b i)
      rw [hbi_eq, inner_smul_right, inner_self_eq_norm_sq_to_K, hnorm1] at hp
      simpa using hp
    by_cases h0 : ev i = 0
    · rw [h0]; simp
    · have hbi : b i ∈ (LinearMap.ker T)ᗮ := by
        rw [Submodule.mem_orthogonal]
        intro y hy
        have h1 : (ev i : ℂ) * inner ℂ y (b i) = 0 := by
          calc (ev i : ℂ) * inner ℂ y (b i) = inner ℂ y ((ev i : ℂ) • b i) := by rw [inner_smul_right]
            _ = inner ℂ y (T (b i)) := by rw [hbi_eq]
            _ = inner ℂ (T y) (b i) := (hT y (b i)).symm
            _ = 0 := by rw [LinearMap.mem_ker.mp hy, inner_zero_left]
        exact (mul_eq_zero.mp h1).resolve_left (Complex.ofReal_ne_zero.mpr h0)
      have hgi := hgap (b i) hbi
      rw [hbi_eq, inner_smul_right, inner_self_eq_norm_sq_to_K, hnorm1] at hgi
      simp at hgi
      nlinarith
  intro x
  have hx : x = ∑ i : Fin n, inner ℂ (b i) x • b i := (b.sum_repr' x).symm
  have hTx : T x = ∑ i : Fin n, ((ev i : ℂ) * inner ℂ (b i) x) • b i := by
    conv_lhs => rw [hx]
    rw [map_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hbi_eq : T (b i) = (ev i : ℂ) • b i := hT.apply_eigenvectorBasis rfl i
    rw [LinearMap.map_smul, hbi_eq, smul_smul, mul_comm]
  have hTTx : T (T x) = ∑ i : Fin n, ((ev i : ℂ) ^ 2 * inner ℂ (b i) x) • b i := by
    rw [hTx, map_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hbi_eq : T (b i) = (ev i : ℂ) • b i := hT.apply_eigenvectorBasis rfl i
    rw [LinearMap.map_smul, hbi_eq, smul_smul]; congr 1; ring
  have h1 : (inner ℂ x (T x)).re = ∑ i : Fin n, ev i * ‖inner ℂ (b i) x‖ ^ 2 := by
    have h1' : inner ℂ x (T x) = ∑ i : Fin n, star (inner ℂ (b i) x) * ((ev i : ℂ) * inner ℂ (b i) x) := by
      calc inner ℂ x (T x)
          = inner ℂ (∑ i : Fin n, inner ℂ (b i) x • b i)
              (∑ i : Fin n, ((ev i : ℂ) * inner ℂ (b i) x) • b i) := by rw [← hx, ← hTx]
        _ = _ := inner_sum_orthonormal b (fun i => inner ℂ (b i) x) (fun i => (ev i : ℂ) * inner ℂ (b i) x)
    rw [h1', Complex.re_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hcc : star (inner ℂ (b i) x) * inner ℂ (b i) x = ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hmul : star (inner ℂ (b i) x) * ((ev i : ℂ) * inner ℂ (b i) x) =
        ((ev i * ‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      calc _ = (ev i : ℂ) * (star (inner ℂ (b i) x) * inner ℂ (b i) x) := by ring
        _ = (ev i : ℂ) * ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by rw [hcc]
        _ = _ := by push_cast; ring
    rw [hmul, Complex.ofReal_re]
  have h2 : (inner ℂ x (T (T x))).re = ∑ i : Fin n, ev i ^ 2 * ‖inner ℂ (b i) x‖ ^ 2 := by
    have h2' : inner ℂ x (T (T x)) = ∑ i : Fin n, star (inner ℂ (b i) x) * ((ev i : ℂ) ^ 2 * inner ℂ (b i) x) := by
      calc inner ℂ x (T (T x))
          = inner ℂ (∑ i : Fin n, inner ℂ (b i) x • b i)
              (∑ i : Fin n, ((ev i : ℂ) ^ 2 * inner ℂ (b i) x) • b i) := by rw [← hx, ← hTTx]
        _ = _ := inner_sum_orthonormal b (fun i => inner ℂ (b i) x) (fun i => (ev i : ℂ) ^ 2 * inner ℂ (b i) x)
    rw [h2', Complex.re_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    have hcc : star (inner ℂ (b i) x) * inner ℂ (b i) x = ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hmul : star (inner ℂ (b i) x) * ((ev i : ℂ) ^ 2 * inner ℂ (b i) x) =
        ((ev i ^ 2 * ‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by
      calc _ = (ev i : ℂ) ^ 2 * (star (inner ℂ (b i) x) * inner ℂ (b i) x) := by ring
        _ = (ev i : ℂ) ^ 2 * ((‖inner ℂ (b i) x‖ ^ 2 : ℝ) : ℂ) := by rw [hcc]
        _ = _ := by push_cast; ring
    rw [hmul, Complex.ofReal_re]
  rw [h1, h2, Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  have := mul_le_mul_of_nonneg_right (hev_sq i) (sq_nonneg ‖inner ℂ (b i) x‖)
  linarith

/-- Eigenvector Weighted-L1 Bound on a finite-dimensional inner product space. -/
theorem eigenvalue_le_of_weighted_l1 [FiniteDimensional ℂ E]
    {ι : Type*} [Fintype ι] [DecidableEq ι]
    (e : Module.Basis (ι × ι) ℂ E)
    (w : ι → ι → ℝ) (hw_pos : ∀ a b, a ≠ b → 0 < w a b)
    (Q : ι → ι → ι → ι → ℝ) {ρ : ℝ} (_hρ : 0 ≤ ρ)
    (hcert : ∀ a b, a ≠ b →
      ∑ a' : ι, ∑ b' : ι, (if a' = b' then (0 : ℝ) else w a' b' * |Q a b a' b'|) ≤ ρ * w a b)
    (M : E →ₗ[ℂ] E) (hMsymm : M.IsSymmetric)
    (hMdiag : ∀ a, M (e (a, a)) = e (a, a))
    (hMoff : ∀ a b, a ≠ b → M (e (a, b)) = ∑ a' : ι, ∑ b' : ι, (Q a b a' b' : ℂ) • e (a', b')) :
    ∀ x ∈ (Submodule.span ℂ (Set.range (fun a : ι => e (a, a))))ᗮ,
      (inner ℂ x (M x)).re ≤ ρ * ‖x‖ ^ 2 := by
  set K := Submodule.span ℂ (Set.range (fun a : ι => e (a, a)))
  have hKinv : ∀ y ∈ K, M y = y := by
    intro y hy
    refine Submodule.span_induction ?_ ?_ ?_ ?_ hy
    · rintro _ ⟨a, rfl⟩; exact hMdiag a
    · simp
    · intro u v _ _ hu hv; simp [hu, hv]
    · intro c u _ hu; simp [hu]
  have hKorth_inv : ∀ x ∈ Kᗮ, M x ∈ Kᗮ := by
    intro x hx
    rw [Submodule.mem_orthogonal] at hx ⊢
    intro y hy
    calc inner ℂ y (M x) = inner ℂ (M y) x := (hMsymm y x).symm
      _ = inner ℂ y x := by rw [hKinv y hy]
      _ = 0 := hx y hy
  let Mr : ↥Kᗮ →ₗ[ℂ] ↥Kᗮ := M.restrict hKorth_inv
  have hMr : Mr.IsSymmetric := fun x y => hMsymm x.1 y.1
  have hub := symmetric_upper_bound_of_eigenvalues hMr (c := ρ) (fun μ v hv hMv => by
    have hv' : (v : E) ≠ 0 := fun h => hv (Subtype.ext h)
    have hMv' : M (v : E) = (μ : ℂ) • (v : E) := congrArg Subtype.val hMv
    let c : ι × ι → ℂ := fun p => e.repr (v : E) p
    have hrepr : (v : E) = ∑ p : ι × ι, c p • e p := (e.sum_repr (v : E)).symm
    have hoff_ne : ∃ a b : ι, a ≠ b ∧ c (a, b) ≠ 0 := by
      by_contra hall
      push Not at hall
      have hvK : (v : E) ∈ K := by
        rw [hrepr]
        refine Submodule.sum_mem K fun p _ => ?_
        rcases p with ⟨a, b⟩
        by_cases hab : a = b
        · subst hab
          exact Submodule.smul_mem K _ (Submodule.subset_span ⟨a, rfl⟩)
        · rw [hall a b hab, zero_smul]; exact K.zero_mem
      have horth := (Submodule.mem_orthogonal K (v : E)).mp v.2 (v : E) hvK
      exact hv' (inner_self_eq_zero.mp horth)
    let W : ℝ := ∑ a : ι, ∑ b : ι, if a = b then 0 else w a b * ‖c (a, b)‖
    have hterm_nn : ∀ a b : ι, 0 ≤ (if a = b then (0 : ℝ) else w a b * ‖c (a, b)‖) := fun a b => by
      by_cases h : a = b
      · simp [h]
      · simp only [h, ↓reduceIte]; exact mul_nonneg (le_of_lt (hw_pos a b h)) (norm_nonneg _)
    have hW_pos : 0 < W := by
      obtain ⟨a₀, b₀, hab₀, hc₀⟩ := hoff_ne
      have hterm : 0 < (if a₀ = b₀ then (0 : ℝ) else w a₀ b₀ * ‖c (a₀, b₀)‖) := by
        simp only [hab₀, ↓reduceIte]
        exact mul_pos (hw_pos a₀ b₀ hab₀) (norm_pos_iff.mpr hc₀)
      have hle1 : (if a₀ = b₀ then (0 : ℝ) else w a₀ b₀ * ‖c (a₀, b₀)‖) ≤
          ∑ b : ι, (if a₀ = b then (0 : ℝ) else w a₀ b * ‖c (a₀, b)‖) :=
        Finset.single_le_sum (f := fun b => if a₀ = b then (0 : ℝ) else w a₀ b * ‖c (a₀, b)‖)
          (fun b _ => hterm_nn a₀ b) (Finset.mem_univ b₀)
      have hle2 : (∑ b : ι, (if a₀ = b then (0 : ℝ) else w a₀ b * ‖c (a₀, b)‖)) ≤ W :=
        Finset.single_le_sum (f := fun a => ∑ b : ι, if a = b then (0 : ℝ) else w a b * ‖c (a, b)‖)
          (fun a _ => Finset.sum_nonneg fun b _ => hterm_nn a b) (Finset.mem_univ a₀)
      linarith
    have hcoord : ∀ a' b' : ι, a' ≠ b' →
        (μ : ℂ) * c (a', b') = ∑ a : ι, ∑ b : ι, if a = b then 0 else c (a, b) * (Q a b a' b' : ℂ) := by
      intro a' b' hab'
      have h1 : e.repr (M (v : E)) (a', b') = (μ : ℂ) * c (a', b') := by
        rw [hMv', map_smul]; rfl
      rw [← h1]
      conv_lhs => rw [hrepr]
      rw [map_sum, map_sum, Finsupp.finsetSum_apply, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun a _ => ?_
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [LinearMap.map_smul, map_smul, Finsupp.smul_apply, smul_eq_mul]
      by_cases hab : a = b
      · subst hab
        simp only [↓reduceIte, hMdiag a, e.repr_self]
        rw [Finsupp.single_eq_of_ne]
        · ring
        · intro heq; exact hab' (by cases heq; rfl)
      · simp only [hab, ↓reduceIte, hMoff a b hab, map_sum, Finsupp.finsetSum_apply]
        have hsumQ : (∑ x : ι, ∑ y : ι, (e.repr ((Q a b x y : ℂ) • e (x, y))) (a', b')) =
            (Q a b a' b' : ℂ) := by
          have hinner : ∀ x : ι, (∑ y : ι, (e.repr ((Q a b x y : ℂ) • e (x, y))) (a', b')) =
              if x = a' then (Q a b a' b' : ℂ) else 0 := by
            intro x
            have : ∀ y : ι, (e.repr ((Q a b x y : ℂ) • e (x, y))) (a', b') =
                if x = a' ∧ y = b' then (Q a b x y : ℂ) else 0 := by
              intro y
              rw [map_smul, Finsupp.smul_apply, e.repr_self, smul_eq_mul, Finsupp.single_apply]
              by_cases hxy : (x, y) = (a', b')
              · obtain ⟨rfl, rfl⟩ := Prod.mk.inj hxy
                simp
              · simp only [hxy, ↓reduceIte, mul_zero]
                simp [Prod.mk.injEq] at hxy
                by_cases hx : x = a'
                · subst hx; simp [hxy rfl]
                · simp [hx]
            simp_rw [this]
            by_cases hxa : x = a'
            · subst hxa; simp
            · simp [hxa]
          simp_rw [hinner]
          simp
        rw [hsumQ]
    have hineq : |μ| * W ≤ ρ * W := by
      let g : ι × ι → ι × ι → ℝ := fun p q =>
        (if p.1 = p.2 then 0 else ‖c p‖) * (if q.1 = q.2 then 0 else w q.1 q.2 * |Q p.1 p.2 q.1 q.2|)
      have hswap : (∑ q : ι × ι, ∑ p : ι × ι, g p q) = ∑ p : ι × ι, ∑ q : ι × ι, g p q :=
        Finset.sum_comm
      have hlhs_eq : (∑ a' : ι, ∑ b' : ι, if a' = b' then 0 else
            w a' b' * ∑ a : ι, ∑ b : ι, if a = b then 0 else ‖c (a, b)‖ * |Q a b a' b'|) =
          ∑ q : ι × ι, ∑ p : ι × ι, g p q := by
        rw [Fintype.sum_prod_type]
        refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ => ?_
        rw [Fintype.sum_prod_type]
        by_cases hab' : a' = b'
        · simp [hab', g]
        · simp only [hab', ↓reduceIte, g, Finset.mul_sum]
          refine Finset.sum_congr rfl fun a _ => ?_
          refine Finset.sum_congr rfl fun b _ => ?_
          split_ifs <;> ring
      have hrhs_eq : (∑ p : ι × ι, ∑ q : ι × ι, g p q) =
          ∑ a : ι, ∑ b : ι, if a = b then 0 else
            ‖c (a, b)‖ * ∑ a' : ι, ∑ b' : ι, if a' = b' then 0 else w a' b' * |Q a b a' b'| := by
        rw [Fintype.sum_prod_type]
        refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
        rw [Fintype.sum_prod_type]
        by_cases hab : a = b
        · simp [hab, g]
        · simp only [hab, ↓reduceIte, g, Finset.mul_sum]
      calc |μ| * W
          = ∑ a' : ι, ∑ b' : ι, if a' = b' then 0 else w a' b' * (|μ| * ‖c (a', b')‖) := by
            dsimp only [W]; rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun a' _ => ?_
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun b' _ => ?_
            split_ifs <;> ring
        _ ≤ ∑ a' : ι, ∑ b' : ι, if a' = b' then 0 else
              w a' b' * ∑ a : ι, ∑ b : ι, if a = b then 0 else ‖c (a, b)‖ * |Q a b a' b'| := by
            refine Finset.sum_le_sum fun a' _ => Finset.sum_le_sum fun b' _ => ?_
            split_ifs with hab'
            · rfl
            · refine mul_le_mul_of_nonneg_left ?_ (le_of_lt (hw_pos a' b' hab'))
              have hn : |μ| * ‖c (a', b')‖ = ‖(μ : ℂ) * c (a', b')‖ := by
                rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
              rw [hn, hcoord a' b' hab']
              refine le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun a _ => ?_)
              refine le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun b _ => ?_)
              split_ifs
              · simp
              · rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
        _ = ∑ a : ι, ∑ b : ι, if a = b then 0 else
              ‖c (a, b)‖ * ∑ a' : ι, ∑ b' : ι, if a' = b' then 0 else w a' b' * |Q a b a' b'| := by
            rw [hlhs_eq, hswap, hrhs_eq]
        _ ≤ ∑ a : ι, ∑ b : ι, if a = b then 0 else ‖c (a, b)‖ * (ρ * w a b) := by
            refine Finset.sum_le_sum fun a _ => Finset.sum_le_sum fun b _ => ?_
            split_ifs with hab
            · rfl
            · exact mul_le_mul_of_nonneg_left (hcert a b hab) (norm_nonneg _)
        _ = ρ * W := by
            dsimp only [W]; rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun a _ => ?_
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun b _ => ?_
            split_ifs <;> ring
    have habs_le : |μ| ≤ ρ := by nlinarith
    exact le_trans (le_abs_self μ) habs_le)
  intro x hx
  exact hub ⟨x, hx⟩

/-- 8-line Periodic Knabe Spectral Gap Lemma (for `n ≥ 6`). -/
theorem knabe_periodic_gap [FiniteDimensional ℂ E] {n : ℕ} [NeZero n] (hn : 6 ≤ n)
    (P : Fin n → (E →ₗ[ℂ] E)) (hP : ∀ i, IsOrthoProj (P i))
    (hcomm : ∀ i j : Fin n, i ≠ j → i + 1 ≠ j → j + 1 ≠ i → P i ∘ₗ P j = P j ∘ₗ P i)
    (hloc : ∀ (i : Fin n) (x : E),
      let Q := fun k => (1 : E →ₗ[ℂ] E) - P k
      let h := Q i + Q (i + 1) + Q (i + 2)
      (3 / 8 : ℝ) * (inner ℂ x (h x)).re ≤ (inner ℂ x (h (h x))).re) :
    let Q := fun k => (1 : E →ₗ[ℂ] E) - P k
    let H := ∑ k : Fin n, Q k
    ∀ x ∈ (⨅ k : Fin n, LinearMap.ker (Q k))ᗮ,
      (1 / 16 : ℝ) * ‖x‖ ^ 2 ≤ (inner ℂ x (H x)).re := by
  intro Q H
  have hQ : ∀ i, IsOrthoProj (Q i) := fun i => (hP i).sub_one
  have hQcomm : ∀ i j : Fin n, i ≠ j → i + 1 ≠ j → j + 1 ≠ i → Q i ∘ₗ Q j = Q j ∘ₗ Q i := by
    intro i j h0 h1 h2
    have hc := hcomm i j h0 h1 h2
    ext x
    simp only [Q, LinearMap.comp_apply, LinearMap.sub_apply, Module.End.one_apply, map_sub]
    have hcx : P i (P j x) = P j (P i x) := LinearMap.congr_fun hc x
    rw [hcx]; abel
  have hHsymm : H.IsSymmetric := by
    intro x y
    simp only [H, LinearMap.sum_apply, sum_inner, inner_sum]
    refine Finset.sum_congr rfl fun i _ => (hQ i).symm x y
  have hHpsd : ∀ x : E, 0 ≤ (inner ℂ x (H x)).re := by
    intro x
    simp only [H, LinearMap.sum_apply, inner_sum, Complex.re_sum]
    exact Finset.sum_nonneg fun i _ => by rw [(hQ i).inner_self_eq_norm_sq]; positivity
  have hkerH : LinearMap.ker H = ⨅ k : Fin n, LinearMap.ker (Q k) := by
    ext x
    simp only [LinearMap.mem_ker, Submodule.mem_iInf]
    constructor
    · intro hHx k
      have hsum0 : (∑ i : Fin n, ‖Q i x‖ ^ 2) = 0 := by
        have := congrArg (fun v => (inner ℂ x v).re) hHx
        simp only [inner_zero_right, Complex.zero_re, H, LinearMap.sum_apply, inner_sum,
          Complex.re_sum] at this
        simp_rw [(hQ _).inner_self_eq_norm_sq] at this
        exact this
      have hk0 : ‖Q k x‖ ^ 2 = 0 :=
        (Finset.sum_eq_zero_iff_of_nonneg fun i _ => sq_nonneg _).mp hsum0 k (Finset.mem_univ k)
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hk0)
    · intro hkx
      simp only [H, LinearMap.sum_apply]
      exact Finset.sum_eq_zero fun k _ => hkx k
  have h1val : (1 : Fin n).val = 1 := by
    change (1 % n) = 1
    exact Nat.mod_eq_of_lt (by omega)
  have h2val : (2 : Fin n).val = 2 := by
    change (2 % n) = 2
    exact Nat.mod_eq_of_lt (by omega)
  have h12_eq : ∀ i : Fin n, i + 1 + 1 = i + 2 := fun i => by
    apply Fin.ext
    simp only [Fin.val_add, h1val, h2val]
    rw [Nat.mod_add_mod]
  have hsq : ∀ x : E, (1 / 16 : ℝ) * (inner ℂ x (H x)).re ≤ (inner ℂ x (H (H x))).re := by
    intro x
    let f : Fin n → Fin n → ℝ := fun i j => (inner ℂ x (Q i (Q j x))).re
    have hdiag : ∀ i, f i i = (inner ℂ x (Q i x)).re := fun i => by
      dsimp only [f]; rw [(hQ i).apply_apply]
    have hnonneg_far : ∀ i j : Fin n, i ≠ j → i + 1 ≠ j → j + 1 ≠ i → 0 ≤ f i j := by
      intro i j h0 h1 h2
      have hPQ : IsOrthoProj (Q i ∘ₗ Q j) := (hQ i).comp_of_comm (hQ j) (hQcomm i j h0 h1 h2)
      have := hPQ.inner_self_eq_norm_sq x
      change (inner ℂ x (Q i (Q j x))).re = ‖(Q i ∘ₗ Q j) x‖ ^ 2 at this
      dsimp only [f]; rw [this]; positivity
    have hH2 : (inner ℂ x (H (H x))).re = ∑ i : Fin n, ∑ j : Fin n, f i j := by
      simp only [H, LinearMap.sum_apply, map_sum, inner_sum, Complex.re_sum, f]
      exact Finset.sum_comm
    have hH1 : (inner ℂ x (H x)).re = ∑ i : Fin n, f i i := by
      simp only [H, LinearMap.sum_apply, inner_sum, Complex.re_sum]
      refine Finset.sum_congr rfl fun i _ => (hdiag i).symm
    have hsum_h2 : (∑ i : Fin n, (inner ℂ x ((Q i + Q (i + 1) + Q (i + 2))
          ((Q i + Q (i + 1) + Q (i + 2)) x))).re) =
        3 * (∑ i : Fin n, f i i) +
        2 * (∑ i : Fin n, f i (i + 1)) +
        2 * (∑ i : Fin n, f (i + 1) i) +
        (∑ i : Fin n, f i (i + 2)) +
        (∑ i : Fin n, f (i + 2) i) := by
      have hexp : ∀ i : Fin n,
          (inner ℂ x ((Q i + Q (i + 1) + Q (i + 2)) ((Q i + Q (i + 1) + Q (i + 2)) x))).re =
          f i i + f (i + 1) (i + 1) + f (i + 2) (i + 2) +
          f i (i + 1) + f (i + 1) (i + 2) +
          f (i + 1) i + f (i + 2) (i + 1) +
          f i (i + 2) + f (i + 2) i := by
        intro i
        simp only [LinearMap.add_apply, map_add, inner_add_right, Complex.add_re, f]
        ring
      simp_rw [hexp, Finset.sum_add_distrib]
      have s_ii1 : (∑ i : Fin n, f (i + 1) (i + 1)) = ∑ i : Fin n, f i i :=
        Equiv.sum_comp (Equiv.addRight (1 : Fin n)) (fun i => f i i)
      have s_ii2 : (∑ i : Fin n, f (i + 2) (i + 2)) = ∑ i : Fin n, f i i :=
        Equiv.sum_comp (Equiv.addRight (2 : Fin n)) (fun i => f i i)
      have s_12 : (∑ i : Fin n, f (i + 1) (i + 2)) = ∑ i : Fin n, f i (i + 1) := by
        have h := Equiv.sum_comp (Equiv.addRight (1 : Fin n)) (fun i => f i (i + 1))
        simpa [h12_eq] using h
      have s_21 : (∑ i : Fin n, f (i + 2) (i + 1)) = ∑ i : Fin n, f (i + 1) i := by
        have h := Equiv.sum_comp (Equiv.addRight (1 : Fin n)) (fun i => f (i + 1) i)
        simpa [h12_eq] using h
      linarith
    -- Small nonzero offsets in `Fin n` (for `n ≥ 6`)
    have hshift_ne : ∀ (a : Fin n) (k : ℕ) (hk : k < n), 1 ≤ k → a + ⟨k, hk⟩ ≠ a := by
      intro a k hk hk1 h
      have hv := congrArg Fin.val h
      rw [Fin.val_add] at hv
      dsimp at hv
      have ha := a.isLt
      by_cases hlt : a.val + k < n
      · rw [Nat.mod_eq_of_lt hlt] at hv; omega
      · have hmod : (a.val + k) % n = a.val + k - n := by
          rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]
        rw [hmod] at hv; omega
    have hne_add : ∀ (i : Fin n) (k : ℕ) (hk : k < n), 1 ≤ k → i ≠ i + ⟨k, hk⟩ :=
      fun i k hk hk1 h => hshift_ne i k hk hk1 h.symm
    have hfin1 : (⟨1, by omega⟩ : Fin n) = 1 := Fin.ext h1val.symm
    have hfin2 : (⟨2, by omega⟩ : Fin n) = 2 := Fin.ext h2val.symm
    have h3val : (3 : Fin n).val = 3 := by change (3 % n) = 3; exact Nat.mod_eq_of_lt (by omega)
    have h4val : (4 : Fin n).val = 4 := by change (4 % n) = 4; exact Nat.mod_eq_of_lt (by omega)
    have hfin3 : (⟨3, by omega⟩ : Fin n) = 3 := Fin.ext h3val.symm
    have hfin4 : (⟨4, by omega⟩ : Fin n) = 4 := Fin.ext h4val.symm
    have hdist_ne : ∀ i : Fin n,
        i ≠ i + 1 ∧ i ≠ i + 2 ∧ i ≠ i - 1 ∧ i ≠ i - 2 ∧
        i + 1 ≠ i + 2 ∧ i + 1 ≠ i - 1 ∧ i + 1 ≠ i - 2 ∧
        i + 2 ≠ i - 1 ∧ i + 2 ≠ i - 2 ∧ i - 1 ≠ i - 2 := by
      intro i
      refine ⟨by rw [← hfin1]; exact hne_add i 1 (by omega) (by omega),
        by rw [← hfin2]; exact hne_add i 2 (by omega) (by omega),
        ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
      · intro h; exact hne_add (i - 1) 1 (by omega) (by omega) (by rw [hfin1, sub_add_cancel]; exact h.symm)
      · intro h; exact hne_add (i - 2) 2 (by omega) (by omega) (by rw [hfin2, sub_add_cancel]; exact h.symm)
      · intro h; exact hne_add (i + 1) 1 (by omega) (by omega) (by rw [hfin1, h12_eq]; exact h)
      · intro h; exact hne_add (i - 1) 2 (by omega) (by omega) (by
          have : i - 1 + 2 = i + 1 := by
            rw [← h12_eq (i - 1), sub_add_cancel]
          rw [hfin2, this]; exact h.symm)
      · intro h; exact hne_add (i - 2) 3 (by omega) (by omega) (by
          have h23 : (i - 2) + (3 : Fin n) = i + 1 := by
            have h3 : (3 : Fin n) = (2 : Fin n) + 1 := by
              apply Fin.ext; simp only [Fin.val_add, h1val, h2val, h3val]; exact (Nat.mod_eq_of_lt (by omega)).symm
            rw [h3, ← add_assoc, sub_add_cancel]
          rw [hfin3, h23]; exact h.symm)
      · intro h; exact hne_add (i - 1) 3 (by omega) (by omega) (by
          have h13 : (i - 1) + (3 : Fin n) = i + 2 := by
            have h3 : (3 : Fin n) = (1 : Fin n) + 2 := by
              apply Fin.ext; simp only [Fin.val_add, h1val, h2val, h3val]; exact (Nat.mod_eq_of_lt (by omega)).symm
            rw [h3, ← add_assoc, sub_add_cancel]
          rw [hfin3, h13]; exact h.symm)
      · intro h; exact hne_add (i - 2) 4 (by omega) (by omega) (by
          have h24 : (i - 2) + (4 : Fin n) = i + 2 := by
            have h4 : (4 : Fin n) = (2 : Fin n) + 2 := by
              apply Fin.ext; simp only [Fin.val_add, h2val, h4val]; exact (Nat.mod_eq_of_lt (by omega)).symm
            rw [h4, ← add_assoc, sub_add_cancel]
          rw [hfin4, h24]; exact h.symm)
      · intro h; exact hne_add (i - 2) 1 (by omega) (by omega) (by
          have h21 : (i - 2) + 1 = i - 1 := by
            rw [eq_sub_iff_add_eq, h12_eq, sub_add_cancel]
          rw [hfin1, h21]; exact h.symm)
    have hdiff_nonneg : 0 ≤ 2 * (∑ i : Fin n, ∑ j : Fin n, f i j) + (∑ i : Fin n, f i i) -
        (3 * (∑ i : Fin n, f i i) + 2 * (∑ i : Fin n, f i (i + 1)) +
         2 * (∑ i : Fin n, f (i + 1) i) + (∑ i : Fin n, f i (i + 2)) +
         (∑ i : Fin n, f (i + 2) i)) := by
      have hrow : ∀ i : Fin n,
          f i i + f i (i + 1) + f i (i - 1) + f i (i + 2) + f i (i - 2) ≤ ∑ j : Fin n, f i j := by
        intro i
        let S : Finset (Fin n) := {i, i + 1, i - 1, i + 2, i - 2}
        have hSsub : S ⊆ Finset.univ := Finset.subset_univ _
        have hsum_compl : 0 ≤ ∑ j ∈ Finset.univ \ S, f i j := by
          refine Finset.sum_nonneg fun j hj => ?_
          simp only [Finset.mem_sdiff, Finset.mem_univ, true_and, S, Finset.mem_insert,
            Finset.mem_singleton, not_or] at hj
          obtain ⟨h0, h1, hm1, _, _⟩ := hj
          refine hnonneg_far i j (Ne.symm h0) (Ne.symm h1) ?_
          intro h; exact hm1 (eq_sub_of_add_eq h)
        have hsplit := Finset.sum_sdiff hSsub (f := fun j => f i j)
        have hSval : ∑ j ∈ S, f i j = f i i + f i (i + 1) + f i (i - 1) + f i (i + 2) + f i (i - 2) := by
          obtain ⟨h01, h02, h0m1, h0m2, h12, h1m1, h1m2, h2m1, h2m2, hm1m2⟩ := hdist_ne i
          simp only [S, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton,
            Finset.sum_singleton, not_or, h01, h02, h0m1, h0m2, h12, h1m1, h1m2, h2m2,
            hm1m2, h2m1.symm, not_false_eq_true, and_self]
          ring
        linarith
      have hsum_rows : (∑ i : Fin n, (f i i + f i (i + 1) + f i (i - 1) + f i (i + 2) + f i (i - 2))) ≤
          ∑ i : Fin n, ∑ j : Fin n, f i j :=
        Finset.sum_le_sum fun i _ => hrow i
      simp_rw [Finset.sum_add_distrib] at hsum_rows
      have hm1 : (∑ i : Fin n, f i (i - 1)) = ∑ i : Fin n, f (i + 1) i := by
        rw [← Equiv.sum_comp (Equiv.addRight (1 : Fin n))]
        refine Finset.sum_congr rfl fun i _ => by simp
      have hm2 : (∑ i : Fin n, f i (i - 2)) = ∑ i : Fin n, f (i + 2) i := by
        rw [← Equiv.sum_comp (Equiv.addRight (2 : Fin n))]
        refine Finset.sum_congr rfl fun i _ => by simp
      have hnonneg2a : 0 ≤ ∑ i : Fin n, f i (i + 2) := Finset.sum_nonneg fun i _ => by
        obtain ⟨_, h02, _, _, h12, _, _, h2m1, _, _⟩ := hdist_ne i
        refine hnonneg_far i (i + 2) h02 h12 ?_
        intro h; exact h2m1 (eq_sub_of_add_eq h)
      have hnonneg2b : 0 ≤ ∑ i : Fin n, f (i + 2) i := Finset.sum_nonneg fun i _ => by
        obtain ⟨_, h02, _, _, h12, _, _, h2m1, _, _⟩ := hdist_ne i
        refine hnonneg_far (i + 2) i h02.symm ?_ h12
        intro h; exact h2m1 (eq_sub_of_add_eq h)
      rw [hm1, hm2] at hsum_rows
      linarith
    have hloc_sum : (3 / 8 : ℝ) * (3 * (inner ℂ x (H x)).re) ≤
        ∑ i : Fin n, (inner ℂ x ((Q i + Q (i + 1) + Q (i + 2))
          ((Q i + Q (i + 1) + Q (i + 2)) x))).re := by
      have h3H : 3 * (inner ℂ x (H x)).re =
          ∑ i : Fin n, (inner ℂ x ((Q i + Q (i + 1) + Q (i + 2)) x)).re := by
        have hterm : ∀ i : Fin n, (inner ℂ x ((Q i + Q (i + 1) + Q (i + 2)) x)).re =
            f i i + f (i + 1) (i + 1) + f (i + 2) (i + 2) := fun i => by
          simp only [LinearMap.add_apply, inner_add_right, Complex.add_re, ← hdiag]
        simp_rw [hterm, Finset.sum_add_distrib]
        have sh1 : (∑ i : Fin n, f (i + 1) (i + 1)) = ∑ i : Fin n, f i i :=
          Equiv.sum_comp (Equiv.addRight (1 : Fin n)) (fun i => f i i)
        have sh2 : (∑ i : Fin n, f (i + 2) (i + 2)) = ∑ i : Fin n, f i i :=
          Equiv.sum_comp (Equiv.addRight (2 : Fin n)) (fun i => f i i)
        rw [hH1]; linarith
      rw [h3H, Finset.mul_sum]
      exact Finset.sum_le_sum fun i _ => hloc i x
    rw [hH2, hH1]
    rw [hH1] at hloc_sum
    linarith
  rw [← hkerH]
  exact gap_of_sq_ge hHsymm hHpsd hsq

/-- Product of a finset of pairwise commuting orthogonal projections is an orthogonal projection. -/
lemma isOrthoProj_finset_prod {ι : Type*} [DecidableEq ι] (s : Finset ι)
    (P : ι → Module.End ℂ E) (hP : ∀ i ∈ s, IsOrthoProj (P i))
    (hcomm : (s : Set ι).Pairwise (Function.onFun Commute P)) :
    IsOrthoProj (s.noncommProd P hcomm) := by
  induction s using Finset.induction_on with
  | empty =>
    rw [Finset.noncommProd_empty]
    exact IsOrthoProj.one
  | insert a s ha ih =>
    have hcs : (s : Set ι).Pairwise (Function.onFun Commute P) :=
      hcomm.mono (by simp)
    rw [Finset.noncommProd_insert_of_notMem s a P hcomm ha]
    have hPa : IsOrthoProj (P a) := hP a (Finset.mem_insert_self a s)
    have hPs : IsOrthoProj (s.noncommProd P hcs) :=
      ih (fun i hi => hP i (Finset.mem_insert_of_mem hi)) hcs
    have hc : Commute (P a) (s.noncommProd P hcs) :=
      Finset.noncommProd_commute s P hcs (P a) (fun j hj =>
        hcomm (Finset.mem_insert_self a s) (Finset.mem_insert_of_mem hj) (fun h => ha (h ▸ hj)))
    exact hPa.comp_of_comm hPs hc

/-- Sum of pairwise orthogonal projections dominated by `R` is bounded by `R`. -/
lemma sum_ortho_proj_le {ι : Type*} (s : Finset ι)
    (F : ι → (E →ₗ[ℂ] E)) (R : E →ₗ[ℂ] E)
    (hF : ∀ i ∈ s, IsOrthoProj (F i)) (hR : IsOrthoProj R)
    (horth : ∀ i ∈ s, ∀ j ∈ s, i ≠ j → F i ∘ₗ F j = 0)
    (hdom : ∀ i ∈ s, F i ∘ₗ R = F i) (x : E) :
    ∑ i ∈ s, (inner ℂ x (F i x)).re ≤ (inner ℂ x (R x)).re := by
  let S : E →ₗ[ℂ] E := ∑ i ∈ s, F i
  have hS : IsOrthoProj S := by
    refine ⟨?_, ?_⟩
    · intro u v
      simp only [S, LinearMap.sum_apply, sum_inner, inner_sum]
      exact Finset.sum_congr rfl fun i hi => (hF i hi).symm u v
    · ext u
      simp only [LinearMap.comp_apply, S, LinearMap.sum_apply, map_sum]
      refine Finset.sum_congr rfl fun i hi => ?_
      rw [Finset.sum_eq_single i]
      · exact (hF i hi).apply_apply u
      · intro j hj hji
        have := LinearMap.congr_fun (horth j hj i hi hji) u
        simpa using this
      · intro hi'; exact absurd hi hi'
  have hSR : ∀ u, S (R u) = S u := fun u => by
    simp only [S, LinearMap.sum_apply]
    refine Finset.sum_congr rfl fun i hi => LinearMap.congr_fun (hdom i hi) u
  have hRS : ∀ u, R (S u) = S u := fun u => by
    have hdiff : ∀ v, inner ℂ v (R (S u)) = inner ℂ v (S u) := fun v => by
      calc inner ℂ v (R (S u)) = inner ℂ (R v) (S u) := (hR.symm v (S u)).symm
        _ = inner ℂ (S (R v)) u := (hS.symm (R v) u).symm
        _ = inner ℂ (S v) u := by rw [hSR v]
        _ = inner ℂ v (S u) := hS.symm v u
    have h0 := hdiff (R (S u) - S u)
    have h0' : inner ℂ (R (S u) - S u) (R (S u) - S u) = 0 := by
      rw [inner_sub_right, h0, sub_self]
    exact sub_eq_zero.mp (inner_self_eq_zero.mp h0')
  have hsub : IsOrthoProj (R - S) := by
    refine ⟨fun u v => ?_, ?_⟩
    · simp only [LinearMap.sub_apply, inner_sub_left, inner_sub_right]
      rw [hR.symm u v, hS.symm u v]
    · ext u
      simp only [LinearMap.comp_apply, LinearMap.sub_apply, map_sub]
      rw [hR.apply_apply, hS.apply_apply, hSR u, hRS u]
      abel
  have hnn : 0 ≤ (inner ℂ x ((R - S) x)).re := by
    rw [hsub.inner_self_eq_norm_sq]; positivity
  simp only [LinearMap.sub_apply, inner_sub_right, Complex.sub_re, S, LinearMap.sum_apply,
    inner_sum, Complex.re_sum] at hnn
  linarith

/-- 6-line Detectability Lemma on a periodic ring of `2*(p+1) ≥ 6` bonds (`p ≥ 2`). -/
theorem detectability_lemma {p : ℕ} (hp : 2 ≤ p)
    (Pe Po : Fin (p + 1) → Module.End ℂ E)
    (hPe : ∀ j, IsOrthoProj (Pe j)) (hPo : ∀ j, IsOrthoProj (Po j))
    (hcomm_e : ∀ j k, Commute (Pe j) (Pe k))
    (hcomm_o : ∀ j k, Commute (Po j) (Po k))
    (hcomm_eo : ∀ j k : Fin (p + 1), k ≠ j → k ≠ j - 1 → Commute (Pe j) (Po k))
    {γ : ℝ} (hγ : 0 < γ)
    (hgap : ∀ x ∈ ((⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Pe j)) ⊓
        (⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Po j)))ᗮ,
      γ * ‖x‖ ^ 2 ≤
        (inner ℂ x ((∑ j : Fin (p + 1), ((1 : Module.End ℂ E) - Pe j)) x)).re +
        (inner ℂ x ((∑ j : Fin (p + 1), ((1 : Module.End ℂ E) - Po j)) x)).re) :
    let P_even := Finset.univ.noncommProd Pe (fun i _ j _ _ => hcomm_e i j)
    let P_odd := Finset.univ.noncommProd Po (fun i _ j _ _ => hcomm_o i j)
    ∀ x ∈ ((⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Pe j)) ⊓
        (⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Po j)))ᗮ,
      ‖P_odd (P_even x)‖ ^ 2 ≤ (3 / (3 + γ)) * ‖x‖ ^ 2 := by
  intro P_even P_odd x hx
  set K := (⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Pe j)) ⊓
    (⨅ j : Fin (p + 1), LinearMap.ker ((1 : Module.End ℂ E) - Po j))
  have hce : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pe) :=
    fun _ i _ j _ _ => hcomm_e i j
  have hco : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Po) :=
    fun _ i _ j _ _ => hcomm_o i j
  have hPe_all : IsOrthoProj P_even :=
    isOrthoProj_finset_prod Finset.univ Pe (fun i _ => hPe i) (hce Finset.univ)
  have hPo_all : IsOrthoProj P_odd :=
    isOrthoProj_finset_prod Finset.univ Po (fun i _ => hPo i) (hco Finset.univ)
  have hprod_absorb : ∀ (S : Finset (Fin (p + 1))) (a : Fin (p + 1)), a ∈ S →
      Po a * S.noncommProd Po (hco S) = S.noncommProd Po (hco S) := by
    intro S a ha
    have h1 : S.noncommProd Po (hco S) =
        Po a * (S.erase a).noncommProd Po (hco (S.erase a)) := by
      conv_lhs => rw [← Finset.insert_erase ha]
      exact Finset.noncommProd_insert_of_notMem (S.erase a) a Po _ (Finset.notMem_erase a S)
    rw [h1, ← mul_assoc]
    have hsq : Po a * Po a = Po a := (hPo a).idem
    rw [hsq]
  have hprod_absorb_e : ∀ (S : Finset (Fin (p + 1))) (a : Fin (p + 1)), a ∈ S →
      Pe a * S.noncommProd Pe (hce S) = S.noncommProd Pe (hce S) := by
    intro S a ha
    have h1 : S.noncommProd Pe (hce S) =
        Pe a * (S.erase a).noncommProd Pe (hce (S.erase a)) := by
      conv_lhs => rw [← Finset.insert_erase ha]
      exact Finset.noncommProd_insert_of_notMem (S.erase a) a Pe _ (Finset.notMem_erase a S)
    rw [h1, ← mul_assoc]
    have hsq : Pe a * Pe a = Pe a := (hPe a).idem
    rw [hsq]
  have hprod_union : ∀ (S T : Finset (Fin (p + 1))),
      S.noncommProd Po (hco S) * T.noncommProd Po (hco T) = (S ∪ T).noncommProd Po (hco (S ∪ T)) := by
    intro S T
    induction S using Finset.induction_on with
    | empty => simp
    | insert a S ha ih =>
      rw [Finset.noncommProd_insert_of_notMem S a Po (hco (insert a S)) ha, mul_assoc, ih]
      by_cases haT : a ∈ T
      · have haST : a ∈ S ∪ T := Finset.mem_union_right S haT
        have hun : insert a S ∪ T = S ∪ T := by rw [Finset.insert_union, Finset.insert_eq_of_mem haST]
        rw [hprod_absorb (S ∪ T) a haST]
        congr 1; exact hun.symm
      · have haST : a ∉ S ∪ T := by simp [ha, haT]
        have hun : insert a S ∪ T = insert a (S ∪ T) := Finset.insert_union a S T
        rw [← Finset.noncommProd_insert_of_notMem (S ∪ T) a Po (hco (insert a (S ∪ T))) haST]
        congr 1; exact hun.symm
  have hK_even : ∀ y ∈ K, P_even y = y := by
    intro y hy
    have h1 : ∀ S : Finset (Fin (p + 1)), (S.noncommProd Pe (hce S)) y = y := by
      intro S
      induction S using Finset.induction_on with
      | empty => simp
      | insert a S ha ih =>
        rw [Finset.noncommProd_insert_of_notMem S a Pe (hce (insert a S)) ha]
        simp only [Module.End.mul_apply, ih]
        exact (IsOrthoProj.mem_ker_sub_iff y).mp ((Submodule.mem_iInf _).mp (Submodule.mem_inf.mp hy).1 a)
    exact h1 Finset.univ
  have hK_odd : ∀ y ∈ K, P_odd y = y := by
    intro y hy
    have h1 : ∀ S : Finset (Fin (p + 1)), (S.noncommProd Po (hco S)) y = y := by
      intro S
      induction S using Finset.induction_on with
      | empty => simp
      | insert a S ha ih =>
        rw [Finset.noncommProd_insert_of_notMem S a Po (hco (insert a S)) ha]
        simp only [Module.End.mul_apply, ih]
        exact (IsOrthoProj.mem_ker_sub_iff y).mp ((Submodule.mem_iInf _).mp (Submodule.mem_inf.mp hy).2 a)
    exact h1 Finset.univ
  set y := P_even x
  set z := P_odd y
  have hyK : y ∈ Kᗮ := hPe_all.mapsTo_orthogonal hK_even hx
  have hzK : z ∈ Kᗮ := hPo_all.mapsTo_orthogonal hK_odd hyK
  have hQo_z : ∀ j : Fin (p + 1), ((1 : Module.End ℂ E) - Po j) z = 0 := fun j => by
    simp only [LinearMap.sub_apply, Module.End.one_apply, z]
    rw [sub_eq_zero, eq_comm]
    exact LinearMap.congr_fun (hprod_absorb Finset.univ j (Finset.mem_univ j)) y
  have hQe_y : ∀ j : Fin (p + 1), ((1 : Module.End ℂ E) - Pe j) y = 0 := fun j => by
    simp only [LinearMap.sub_apply, Module.End.one_apply, y]
    rw [sub_eq_zero, eq_comm]
    exact LinearMap.congr_fun (hprod_absorb_e Finset.univ j (Finset.mem_univ j)) x
  let S_j : Fin (p + 1) → Finset (Fin (p + 1)) := fun j => Finset.univ \ {j, j - 1}
  let P_oj : Fin (p + 1) → Module.End ℂ E := fun j => (S_j j).noncommProd Po (hco (S_j j))
  let Ej : Fin (p + 1) → Module.End ℂ E := fun j => P_oj j - P_odd
  have hPoj_proj : ∀ j, IsOrthoProj (P_oj j) := fun j =>
    isOrthoProj_finset_prod (S_j j) Po (fun i _ => hPo i) (hco (S_j j))
  have hPoj_mul_Podd : ∀ j u, P_oj j (P_odd u) = P_odd u := fun j u =>
    LinearMap.congr_fun (by
      change P_oj j * P_odd = P_odd
      dsimp only [P_oj, P_odd]
      rw [hprod_union]
      congr 1; exact Finset.union_eq_right.mpr (Finset.subset_univ _)) u
  have hPodd_mul_Poj : ∀ j u, P_odd (P_oj j u) = P_odd u := fun j u =>
    LinearMap.congr_fun (by
      change P_odd * P_oj j = P_odd
      dsimp only [P_oj, P_odd]
      rw [hprod_union]
      congr 1; exact Finset.union_eq_left.mpr (Finset.subset_univ _)) u
  have hEj_proj : ∀ j, IsOrthoProj (Ej j) := fun j => by
    refine ⟨fun u v => ?_, ?_⟩
    · simp only [Ej, LinearMap.sub_apply, inner_sub_left, inner_sub_right]
      rw [(hPoj_proj j).symm u v, hPo_all.symm u v]
    · ext u
      simp only [LinearMap.comp_apply, Ej, LinearMap.sub_apply, map_sub]
      rw [(hPoj_proj j).apply_apply, hPo_all.apply_apply, hPoj_mul_Podd j u, hPodd_mul_Poj j u]
      abel
  have hEj_dom : ∀ j, Ej j ∘ₗ ((1 : Module.End ℂ E) - P_odd) = Ej j := fun j => by
    ext u
    simp only [LinearMap.comp_apply, Ej, LinearMap.sub_apply, Module.End.one_apply, map_sub]
    rw [hPoj_mul_Podd j u, hPo_all.apply_apply]
    abel
  have hEj_comm_Qe : ∀ j u, ((1 : Module.End ℂ E) - Pe j) (P_oj j u) = P_oj j (((1 : Module.End ℂ E) - Pe j) u) := by
    intro j u
    have hc : Commute (Pe j) (P_oj j) :=
      Finset.noncommProd_commute (S_j j) Po (hco (S_j j)) (Pe j) (fun k hk => by
        simp only [S_j, Finset.mem_sdiff, Finset.mem_univ, true_and, Finset.mem_insert,
          Finset.mem_singleton, not_or] at hk
        exact hcomm_eo j k hk.1 hk.2)
    have hc' : Pe j (P_oj j u) = P_oj j (Pe j u) := LinearMap.congr_fun hc u
    simp only [LinearMap.sub_apply, Module.End.one_apply, map_sub]
    rw [hc']
  have hQe_z_le : ∀ j, ‖((1 : Module.End ℂ E) - Pe j) z‖ ^ 2 ≤ (inner ℂ y (Ej j y)).re := by
    intro j
    have h1 : ((1 : Module.End ℂ E) - Pe j) z = -(((1 : Module.End ℂ E) - Pe j) (Ej j y)) := by
      have hz_eq : z = P_oj j y - Ej j y := by
        simp only [Ej, LinearMap.sub_apply, z]; abel
      have h0 : ((1 : Module.End ℂ E) - Pe j) (P_oj j y) = 0 := by
        rw [hEj_comm_Qe j y, hQe_y j, map_zero]
      rw [hz_eq, map_sub, h0, zero_sub]
    rw [h1, norm_neg, (hEj_proj j).inner_self_eq_norm_sq]
    have hnorm := ((hPe j).sub_one).norm_le (Ej j y)
    exact pow_le_pow_left₀ (norm_nonneg _) hnorm 2
  have hEj_orth : ∀ j k : Fin (p + 1), k ≠ j → k ≠ j - 1 → k ≠ j + 1 → Ej j ∘ₗ Ej k = 0 := by
    intro j k h0 hm1 hp1
    have hunion : S_j j ∪ S_j k = Finset.univ := by
      ext m
      simp only [Finset.mem_union, S_j, Finset.mem_sdiff, Finset.mem_univ, true_and,
        Finset.mem_insert, Finset.mem_singleton, not_or, iff_true]
      by_cases hmj : m = j
      · subst hmj
        refine Or.inr ⟨h0.symm, fun h => hp1 (eq_add_of_sub_eq h.symm)⟩
      · by_cases hmjm : m = j - 1
        · subst hmjm
          refine Or.inr ⟨hm1.symm, fun h => h0 (sub_left_inj.mp h.symm)⟩
        · exact Or.inl ⟨hmj, hmjm⟩
    have hmul : ∀ u, P_oj j (P_oj k u) = P_odd u := fun u =>
      LinearMap.congr_fun (by
        change P_oj j * P_oj k = P_odd
        dsimp only [P_oj, P_odd]
        rw [hprod_union]; congr 1) u
    ext u
    simp only [LinearMap.comp_apply, Ej, LinearMap.sub_apply, map_sub, LinearMap.zero_apply]
    rw [hmul u, hPoj_mul_Podd j u, hPodd_mul_Poj k u, hPo_all.apply_apply]
    abel
  let C0 : Finset (Fin (p + 1)) := Finset.univ.filter fun j => j.val < p ∧ j.val % 2 = 0
  let C1 : Finset (Fin (p + 1)) := Finset.univ.filter fun j => j.val < p ∧ j.val % 2 = 1
  let C2 : Finset (Fin (p + 1)) := {⟨p, Nat.lt_succ_self p⟩}
  have hpart : ∀ g : Fin (p + 1) → ℝ,
      (∑ j : Fin (p + 1), g j) = (∑ j ∈ C0, g j) + (∑ j ∈ C1, g j) + (∑ j ∈ C2, g j) := by
    intro g
    have hd01 : Disjoint C0 C1 := Finset.disjoint_filter.mpr fun j _ h1 h2 => by omega
    have hd012 : Disjoint (C0 ∪ C1) C2 := Finset.disjoint_right.mpr fun j hj => by
      simp only [C2, Finset.mem_singleton] at hj
      subst hj
      simp [C0, C1]
    have hu : (C0 ∪ C1) ∪ C2 = Finset.univ := by
      ext j
      simp only [Finset.mem_union, C0, C1, C2, Finset.mem_filter, Finset.mem_univ, true_and,
        Finset.mem_singleton, iff_true]
      have hlt := j.isLt
      by_cases hjp : j.val < p
      · rcases Nat.mod_two_eq_zero_or_one j.val with he | ho
        · exact Or.inl (Or.inl ⟨hjp, he⟩)
        · exact Or.inl (Or.inr ⟨hjp, ho⟩)
      · exact Or.inr (Fin.ext (by dsimp; omega))
    rw [← hu, Finset.sum_union hd012, Finset.sum_union hd01]
  have hC_nonadj : ∀ (C : Finset (Fin (p + 1))),
      (∀ j ∈ C, ∀ k ∈ C, j ≠ k → k ≠ j - 1 ∧ k ≠ j + 1) →
      ∑ j ∈ C, (inner ℂ y (Ej j y)).re ≤ (inner ℂ y (((1 : Module.End ℂ E) - P_odd) y)).re := by
    intro C hC
    exact sum_ortho_proj_le C Ej ((1 : Module.End ℂ E) - P_odd)
      (fun j _ => hEj_proj j) hPo_all.sub_one
      (fun j hj k hk hjk => hEj_orth j k hjk.symm (hC j hj k hk hjk).1 (hC j hj k hk hjk).2)
      (fun j _ => hEj_dom j) y
  have hnonadj_mod : ∀ (r : ℕ) (j k : Fin (p + 1)),
      j.val < p → k.val < p → j.val % 2 = r → k.val % 2 = r → j ≠ k →
      k ≠ j - 1 ∧ k ≠ j + 1 := by
    intro r j k hj hk hjm hkm hjk
    have hjkv : j.val ≠ k.val := fun h => hjk (Fin.ext h)
    have h1 : (1 : Fin (p + 1)).val = 1 := by
      change (1 % (p + 1)) = 1
      exact Nat.mod_eq_of_lt (by omega)
    constructor
    · intro h
      have hkj : k + 1 = j := add_eq_of_eq_sub h
      have hv := congrArg Fin.val hkj
      rw [Fin.val_add, h1, Nat.mod_eq_of_lt (by omega)] at hv
      omega
    · intro h
      have hv := congrArg Fin.val h
      rw [Fin.val_add, h1, Nat.mod_eq_of_lt (by omega)] at hv
      omega
  have hsum_Ej : ∑ j : Fin (p + 1), (inner ℂ y (Ej j y)).re ≤ 3 * (‖y‖ ^ 2 - ‖z‖ ^ 2) := by
    have hsub_val : (inner ℂ y (((1 : Module.End ℂ E) - P_odd) y)).re = ‖y‖ ^ 2 - ‖z‖ ^ 2 := by
      simp only [LinearMap.sub_apply, Module.End.one_apply, inner_sub_right, Complex.sub_re]
      have hy : (inner ℂ y y).re = ‖y‖ ^ 2 := by rw [inner_self_eq_norm_sq_to_K]; norm_cast
      rw [hy, hPo_all.inner_self_eq_norm_sq]
    rw [hpart]
    have h0 := hC_nonadj C0 (fun j hj k hk hjk => by
      simp only [C0, Finset.mem_filter, Finset.mem_univ, true_and] at hj hk
      exact hnonadj_mod 0 j k hj.1 hk.1 hj.2 hk.2 hjk)
    have h1 := hC_nonadj C1 (fun j hj k hk hjk => by
      simp only [C1, Finset.mem_filter, Finset.mem_univ, true_and] at hj hk
      exact hnonadj_mod 1 j k hj.1 hk.1 hj.2 hk.2 hjk)
    have h2 := hC_nonadj C2 (fun j hj k hk hjk => by
      simp only [C2, Finset.mem_singleton] at hj hk
      exact absurd (hj.trans hk.symm) hjk)
    linarith
  have hz_gap := hgap z hzK
  have hodd_zero : (inner ℂ z ((∑ j : Fin (p + 1), ((1 : Module.End ℂ E) - Po j)) z)).re = 0 := by
    simp only [LinearMap.sum_apply, hQo_z, Finset.sum_const_zero, inner_zero_right, Complex.zero_re]
  have heven_eq : (inner ℂ z ((∑ j : Fin (p + 1), ((1 : Module.End ℂ E) - Pe j)) z)).re =
      ∑ j : Fin (p + 1), ‖((1 : Module.End ℂ E) - Pe j) z‖ ^ 2 := by
    simp only [LinearMap.sum_apply, inner_sum, Complex.re_sum]
    refine Finset.sum_congr rfl fun j _ => ((hPe j).sub_one).inner_self_eq_norm_sq z
  rw [hodd_zero, add_zero, heven_eq] at hz_gap
  have hz_le_Ej : γ * ‖z‖ ^ 2 ≤ 3 * (‖y‖ ^ 2 - ‖z‖ ^ 2) :=
    le_trans hz_gap (le_trans (Finset.sum_le_sum fun j _ => hQe_z_le j) hsum_Ej)
  have hy_le_x : ‖y‖ ^ 2 ≤ ‖x‖ ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) (hPe_all.norm_le x) 2
  have hcomb : (3 + γ) * ‖z‖ ^ 2 ≤ 3 * ‖x‖ ^ 2 := by nlinarith
  have hpos : 0 < 3 + γ := by linarith
  rw [div_mul_eq_mul_div, le_div_iff₀ hpos]
  linarith

/-- 3-line Diagonal Dominance for the `24 × 24` Gram matrix `G^{(n)}_{π, σ} = D^{c(π⁻¹ σ)}`. -/
theorem gram4_diag_dom {D : ℝ} (hD : 46 ≤ D)
    (c : Equiv.Perm (Fin 4) → ℕ)
    (hc1 : c 1 = 4) (hc_off : ∀ τ : Equiv.Perm (Fin 4), τ ≠ 1 → c τ ≤ 3)
    (α b : Equiv.Perm (Fin 4) → ℂ)
    (heq : ∀ π : Equiv.Perm (Fin 4), ∑ σ : Equiv.Perm (Fin 4), ((D : ℂ) ^ c (π⁻¹ * σ)) * α σ = b π) :
    ∀ π : Equiv.Perm (Fin 4),
      ‖α π‖ ≤ (2 / D ^ 4) * Finset.univ.sup' Finset.univ_nonempty (fun σ => ‖b σ‖) := by
  have hDpos : 0 < D := by linarith
  have hD1 : 1 ≤ D := by linarith
  let M : ℝ := Finset.univ.sup' Finset.univ_nonempty (fun σ => ‖α σ‖)
  let B : ℝ := Finset.univ.sup' Finset.univ_nonempty (fun σ => ‖b σ‖)
  obtain ⟨π₀, _, hπ₀⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty (fun σ => ‖α σ‖)
  have hM_eq : M = ‖α π₀‖ := hπ₀
  have hsplit : ((D : ℂ) ^ 4) * α π₀ =
      b π₀ - ∑ σ ∈ Finset.univ.erase π₀, ((D : ℂ) ^ c (π₀⁻¹ * σ)) * α σ := by
    have h1 := heq π₀
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ π₀), inv_mul_cancel, hc1] at h1
    exact eq_sub_of_add_eq h1
  have hnorm_lhs : D ^ 4 * M = ‖((D : ℂ) ^ 4) * α π₀‖ := by
    rw [norm_mul, norm_pow, Complex.norm_real, Real.norm_of_nonneg (le_of_lt hDpos), hM_eq]
  have hnorm_rhs : ‖b π₀ - ∑ σ ∈ Finset.univ.erase π₀, ((D : ℂ) ^ c (π₀⁻¹ * σ)) * α σ‖ ≤
      B + 23 * D ^ 3 * M := by
    refine le_trans (norm_sub_le _ _) ?_
    refine add_le_add (Finset.le_sup' (fun σ => ‖b σ‖) (Finset.mem_univ π₀)) ?_
    refine le_trans (norm_sum_le _ _) ?_
    have hterm : ∀ σ ∈ Finset.univ.erase π₀,
        ‖((D : ℂ) ^ c (π₀⁻¹ * σ)) * α σ‖ ≤ D ^ 3 * M := by
      intro σ hσ
      have hne : σ ≠ π₀ := (Finset.mem_erase.mp hσ).1
      have hne1 : π₀⁻¹ * σ ≠ 1 := fun h => hne (inv_mul_eq_one.mp h).symm
      rw [norm_mul, norm_pow, Complex.norm_real, Real.norm_of_nonneg (le_of_lt hDpos)]
      refine mul_le_mul ?_ (Finset.le_sup' (fun τ => ‖α τ‖) (Finset.mem_univ σ)) (norm_nonneg _) (by positivity)
      exact pow_le_pow_right₀ hD1 (hc_off _ hne1)
    have hcard : (Finset.univ.erase π₀ : Finset (Equiv.Perm (Fin 4))).card = 23 := by
      rw [Finset.card_erase_of_mem (Finset.mem_univ π₀)]
      have h24 : Fintype.card (Equiv.Perm (Fin 4)) = 24 := by decide
      rw [Finset.card_univ, h24]
    calc ∑ σ ∈ Finset.univ.erase π₀, ‖((D : ℂ) ^ c (π₀⁻¹ * σ)) * α σ‖
        ≤ ∑ _σ ∈ Finset.univ.erase π₀, (D ^ 3 * M) := Finset.sum_le_sum hterm
      _ = 23 * D ^ 3 * M := by rw [Finset.sum_const, hcard, nsmul_eq_mul]; ring
  have hbound : D ^ 4 * M ≤ B + 23 * D ^ 3 * M := by
    rw [hnorm_lhs, hsplit]; exact hnorm_rhs
  have hhalf : (D ^ 4 / 2) * M ≤ B := by
    have hD3 : 0 ≤ D ^ 3 := by positivity
    have hM0 : 0 ≤ M := by rw [hM_eq]; exact norm_nonneg _
    have : 23 * D ^ 3 ≤ D ^ 4 / 2 := by nlinarith
    nlinarith
  have hM_le : M ≤ (2 / D ^ 4) * B := by
    have hD4pos : 0 < D ^ 4 := by positivity
    rw [div_mul_eq_mul_div, le_div_iff₀ hD4pos]
    linarith
  intro π
  exact le_trans (Finset.le_sup' (fun σ => ‖α σ‖) (Finset.mem_univ π)) hM_le

end AbstractGap

end NoisyBrickwork
end Mod_Sec1b_Abstract

section Mod_Sec2_SchurWeyl
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 2A: Haar Measure Invariance on `UnitaryGroup α` -/

section HaarInvariance

variable {α : Type*} [Fintype α] [DecidableEq α]

instance haarUnitary_isMulLeftInvariant :
    (haarUnitary α : Measure (UnitaryGroup α)).IsMulLeftInvariant :=
  Measure.isMulLeftInvariant_haarMeasure (⊤ : PositiveCompacts (UnitaryGroup α))

instance haarUnitary_isProbabilityMeasure :
    IsProbabilityMeasure (haarUnitary α : Measure (UnitaryGroup α)) :=
  (haarUnitary α).prop

instance haarUnitary_isMulRightInvariant :
    (haarUnitary α : Measure (UnitaryGroup α)).IsMulRightInvariant := by
  refine ⟨fun g => ?_⟩
  let μ : Measure (UnitaryGroup α) := (haarUnitary α : Measure (UnitaryGroup α))
  let ν : Measure (UnitaryGroup α) := μ.map (· * g)
  have hmeas_r : Measurable (fun x : UnitaryGroup α => x * g) :=
    (continuous_mul_const g).measurable
  have hν_fin : IsFiniteMeasure ν := by
    refine ⟨?_⟩
    rw [Measure.map_apply hmeas_r MeasurableSet.univ, Set.preimage_univ]
    exact measure_lt_top μ Set.univ
  have hν_left : ν.IsMulLeftInvariant := by
    refine ⟨fun a => ?_⟩
    have hmeas_l : Measurable (fun x : UnitaryGroup α => a * x) :=
      (continuous_const_mul a).measurable
    dsimp only [ν]
    rw [Measure.map_map hmeas_l hmeas_r]
    have hcomp : ((fun x : UnitaryGroup α => a * x) ∘ (fun x => x * g)) =
        ((fun x => x * g) ∘ (fun x => a * x)) := by
      funext x; exact (mul_assoc a x g).symm
    rw [hcomp, ← Measure.map_map hmeas_r hmeas_l, map_mul_left_eq_self μ a]
  have huniq := Measure.haarMeasure_unique ν (⊤ : PositiveCompacts (UnitaryGroup α))
  have htop : ν (⊤ : PositiveCompacts (UnitaryGroup α)) = 1 := by
    change ν Set.univ = 1
    rw [Measure.map_apply hmeas_r MeasurableSet.univ, Set.preimage_univ, measure_univ]
  rw [htop, one_smul] at huniq
  exact huniq

instance haarUnitary_isInvInvariant :
    (haarUnitary α : Measure (UnitaryGroup α)).IsInvInvariant := by
  refine ⟨?_⟩
  let μ : Measure (UnitaryGroup α) := (haarUnitary α : Measure (UnitaryGroup α))
  let ν : Measure (UnitaryGroup α) := μ.map (·⁻¹)
  have hmeas_i : Measurable (fun x : UnitaryGroup α => x⁻¹) := continuous_inv.measurable
  have hν_fin : IsFiniteMeasure ν := by
    refine ⟨?_⟩
    rw [Measure.map_apply hmeas_i MeasurableSet.univ, Set.preimage_univ]
    exact measure_lt_top μ Set.univ
  have hν_left : ν.IsMulLeftInvariant := by
    refine ⟨fun a => ?_⟩
    have hmeas_l : Measurable (fun x : UnitaryGroup α => a * x) :=
      (continuous_const_mul a).measurable
    have hmeas_r : Measurable (fun x : UnitaryGroup α => x * a⁻¹) :=
      (continuous_mul_const a⁻¹).measurable
    dsimp only [ν]
    rw [Measure.map_map hmeas_l hmeas_i]
    have hcomp : ((fun x : UnitaryGroup α => a * x) ∘ (fun x => x⁻¹)) =
        ((fun x => x⁻¹) ∘ (fun x => x * a⁻¹)) := by
      funext x; simp
    rw [hcomp, ← Measure.map_map hmeas_i hmeas_r, map_mul_right_eq_self μ a⁻¹]
  have huniq := Measure.haarMeasure_unique ν (⊤ : PositiveCompacts (UnitaryGroup α))
  have htop : ν (⊤ : PositiveCompacts (UnitaryGroup α)) = 1 := by
    change ν Set.univ = 1
    rw [Measure.map_apply hmeas_i MeasurableSet.univ, Set.preimage_univ, measure_univ]
  rw [htop, one_smul] at huniq
  exact huniq

instance gateLaw_isMulLeftInvariant : (gateLaw : Measure Gate).IsMulLeftInvariant :=
  Measure.isMulLeftInvariant_haarMeasure (⊤ : PositiveCompacts Gate)

lemma haarUnitary_bitProd_eq_gateLaw :
    (haarUnitary (Bit × Bit) : Measure Gate) = (gateLaw : Measure Gate) := by
  have huniq := Measure.haarMeasure_unique (gateLaw : Measure Gate)
    (⊤ : PositiveCompacts (UnitaryGroup (Bit × Bit)))
  have htop : (gateLaw : Measure Gate) (⊤ : PositiveCompacts (UnitaryGroup (Bit × Bit))) = 1 := by
    change (gateLaw : Measure Gate) Set.univ = 1
    exact measure_univ
  rw [htop, one_smul] at huniq
  exact huniq.symm

instance gateLaw_isMulRightInvariant : (gateLaw : Measure Gate).IsMulRightInvariant := by
  rw [← haarUnitary_bitProd_eq_gateLaw]; infer_instance

instance gateLaw_isInvInvariant : (gateLaw : Measure Gate).IsInvInvariant := by
  rw [← haarUnitary_bitProd_eq_gateLaw]; infer_instance

omit [DecidableEq α] in
lemma reindex_mul_eq {β : Type*} [Fintype β] (e : α ≃ β) (A B : Matrix α α ℂ) :
    Matrix.reindex e e (A * B) = Matrix.reindex e e A * Matrix.reindex e e B := by
  ext i j
  simp only [Matrix.reindex_apply, Matrix.submatrix_apply, Matrix.mul_apply]
  exact (Equiv.sum_comp e.symm (fun k => A (e.symm i) k * B k (e.symm j))).symm

omit [Fintype α] [DecidableEq α] in
lemma reindex_conjTranspose_eq {β : Type*} (e : α ≃ β) (A : Matrix α α ℂ) :
    (Matrix.reindex e e A)ᴴ = Matrix.reindex e e Aᴴ := by
  ext i j; simp [Matrix.reindex_apply, Matrix.conjTranspose_apply]

/-- Reindexing unitary matrices by an equivalence `e : α ≃ β` preserves `haarUnitary`. -/
def unitaryEquiv {β : Type*} [Fintype β] [DecidableEq β] (e : α ≃ β) :
    UnitaryGroup α ≃* UnitaryGroup β where
  toFun U := ⟨Matrix.reindex e e U.val, by
    rw [Matrix.mem_unitaryGroup_iff]
    change Matrix.reindex e e U.val * (Matrix.reindex e e U.val)ᴴ = 1
    rw [reindex_conjTranspose_eq, ← reindex_mul_eq]
    have hU : U.val * U.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp U.prop
    rw [hU]
    ext i j; simp [Matrix.reindex_apply, Matrix.one_apply]⟩
  invFun V := ⟨Matrix.reindex e.symm e.symm V.val, by
    rw [Matrix.mem_unitaryGroup_iff]
    change Matrix.reindex e.symm e.symm V.val * (Matrix.reindex e.symm e.symm V.val)ᴴ = 1
    rw [reindex_conjTranspose_eq, ← reindex_mul_eq]
    have hV : V.val * V.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp V.prop
    rw [hV]
    ext i j; simp [Matrix.reindex_apply, Matrix.one_apply]⟩
  left_inv U := by ext i j; simp
  right_inv V := by ext i j; simp
  map_mul' U₁ U₂ := by
    apply Subtype.ext
    exact reindex_mul_eq e U₁.val U₂.val

lemma continuous_unitaryEquiv {β : Type*} [Fintype β] [DecidableEq β] (e : α ≃ β) :
    Continuous (unitaryEquiv e) := by
  refine continuous_induced_rng.2 ?_
  refine continuous_pi fun i => continuous_pi fun j => ?_
  exact ((continuous_apply (e.symm j)).comp ((continuous_apply (e.symm i)).comp continuous_subtype_val))

lemma map_haarUnitary_unitaryEquiv {β : Type*} [Fintype β] [DecidableEq β] (e : α ≃ β) :
    (haarUnitary α : Measure (UnitaryGroup α)).map (unitaryEquiv e) =
      (haarUnitary β : Measure (UnitaryGroup β)) := by
  let μ := (haarUnitary α : Measure (UnitaryGroup α))
  let ν := μ.map (unitaryEquiv e)
  have hmeas : Measurable (unitaryEquiv e) := (continuous_unitaryEquiv e).measurable
  have hν_fin : IsFiniteMeasure ν := by
    refine ⟨?_⟩
    rw [Measure.map_apply hmeas MeasurableSet.univ, Set.preimage_univ]
    exact measure_lt_top μ Set.univ
  have hν_left : ν.IsMulLeftInvariant := by
    refine ⟨fun b => ?_⟩
    let a := (unitaryEquiv e).symm b
    have hmeas_lb : Measurable (fun y : UnitaryGroup β => b * y) :=
      (continuous_const_mul b).measurable
    have hmeas_la : Measurable (fun x : UnitaryGroup α => a * x) :=
      (continuous_const_mul a).measurable
    dsimp only [ν]
    rw [Measure.map_map hmeas_lb hmeas]
    have hcomp : ((fun y => b * y) ∘ (unitaryEquiv e)) =
        ((unitaryEquiv e) ∘ (fun x => a * x)) := by
      funext x
      simp [a, map_mul]
    rw [hcomp, ← Measure.map_map hmeas hmeas_la, map_mul_left_eq_self μ a]
  have huniq := Measure.haarMeasure_unique ν (⊤ : PositiveCompacts (UnitaryGroup β))
  have htop : ν (⊤ : PositiveCompacts (UnitaryGroup β)) = 1 := by
    change ν Set.univ = 1
    rw [Measure.map_apply hmeas MeasurableSet.univ, Set.preimage_univ, measure_univ]
  rw [htop, one_smul] at huniq
  exact huniq

end HaarInvariance

/-! ### Section 2B: Hilbert-Schmidt Space, `tensorPow`, `permOp`, `twirl` -/

section TensorPermAlgebra

/-- Euclidean space isometric to `Matrix I I ℂ` with the Hilbert-Schmidt inner product. -/
abbrev MatEucl (I : Type*) [Fintype I] := EuclideanSpace ℂ (I × I)

def matToEucl {I : Type*} [Fintype I] : Matrix I I ℂ ≃ₗ[ℂ] MatEucl I where
  toFun A := WithLp.toLp 2 (fun p : I × I => A p.1 p.2)
  invFun v := fun i j => v (i, j)
  left_inv _ := rfl
  right_inv _ := rfl
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

lemma inner_matToEucl {I : Type*} [Fintype I] (A B : Matrix I I ℂ) :
    inner ℂ (matToEucl A) (matToEucl B) = hsInner A B := by
  rw [PiLp.inner_apply, hsInner, Matrix.trace]
  simp only [Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply, RCLike.inner_apply]
  rw [Fintype.sum_prod_type, Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
  change B i j * star (A i j) = star (A i j) * B i j
  ring

lemma norm_sq_matToEucl {I : Type*} [Fintype I] (A : Matrix I I ℂ) :
    ‖matToEucl A‖ ^ 2 = (hsInner A A).re := by
  have h := inner_matToEucl A A
  rw [inner_self_eq_norm_sq_to_K] at h
  have hre := congrArg Complex.re h
  simpa [sq] using hre

lemma hsInner_conj_symm {I : Type*} [Fintype I] (A B : Matrix I I ℂ) :
    star (hsInner A B) = hsInner B A := by
  rw [← inner_matToEucl, ← inner_matToEucl]
  exact inner_conj_symm (matToEucl B) (matToEucl A)

lemma hsInner_add_right {I : Type*} [Fintype I] (A B C : Matrix I I ℂ) :
    hsInner A (B + C) = hsInner A B + hsInner A C := by
  simp [hsInner, Matrix.mul_add, Matrix.trace_add]

lemma hsInner_smul_right {I : Type*} [Fintype I] (c : ℂ) (A B : Matrix I I ℂ) :
    hsInner A (c • B) = c * hsInner A B := by
  simp [hsInner, Matrix.mul_smul, Matrix.trace_smul]

lemma hsInner_sum_right {I ι : Type*} [Fintype I] (A : Matrix I I ℂ) (s : Finset ι)
    (f : ι → Matrix I I ℂ) :
    hsInner A (∑ i ∈ s, f i) = ∑ i ∈ s, hsInner A (f i) := by
  simp [hsInner, Matrix.mul_sum, Matrix.trace_sum]

lemma hsInner_mul_left_adj {I : Type*} [Fintype I] (M A B : Matrix I I ℂ) :
    hsInner (M * A) B = hsInner A (Mᴴ * B) := by
  simp only [hsInner, Matrix.conjTranspose_mul, Matrix.mul_assoc]

lemma hsInner_mul_right_adj {I : Type*} [Fintype I] (M A B : Matrix I I ℂ) :
    hsInner (A * M) B = hsInner A (B * Mᴴ) := by
  simp only [hsInner, Matrix.conjTranspose_mul, Matrix.mul_assoc]
  rw [Matrix.trace_mul_comm, Matrix.mul_assoc]

lemma tensorPow_one {α : Type*} [DecidableEq α] (t : ℕ) :
    tensorPow t (1 : Matrix α α ℂ) = 1 := by
  ext x y
  simp only [tensorPow, Matrix.one_apply]
  by_cases h : x = y
  · subst h; simp
  · simp only [h, ↓reduceIte]
    have hex : ∃ k : Fin t, x k ≠ y k := by
      by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨k, hk⟩
    exact Finset.prod_eq_zero (Finset.mem_univ k) (by simp [hk])

lemma tensorPow_mul {α : Type*} [Fintype α] (t : ℕ) (A B : Matrix α α ℂ) :
    tensorPow t (A * B) = tensorPow t A * tensorPow t B := by
  ext x y
  simp only [tensorPow, Matrix.mul_apply]
  rw [Fintype.prod_sum]
  refine Finset.sum_congr rfl fun z _ => ?_
  rw [Finset.prod_mul_distrib]

lemma tensorPow_conjTranspose {α : Type*} (t : ℕ) (A : Matrix α α ℂ) :
    (tensorPow t A)ᴴ = tensorPow t Aᴴ := by
  ext x y
  simp [tensorPow, Matrix.conjTranspose_apply]

lemma tensorPow_smul {α : Type*} (t : ℕ) (c : ℂ) (A : Matrix α α ℂ) :
    tensorPow t (c • A) = (c ^ t) • tensorPow t A := by
  ext x y
  simp [tensorPow, Finset.prod_mul_distrib]

lemma tensorPow_unitary {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (U : UnitaryGroup α) :
    tensorPow t U.val * (tensorPow t U.val)ᴴ = 1 ∧
      (tensorPow t U.val)ᴴ * tensorPow t U.val = 1 := by
  have h1 : U.val * U.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp U.prop
  have h2 : U.valᴴ * U.val = 1 := Matrix.mem_unitaryGroup_iff'.mp U.prop
  constructor
  · rw [tensorPow_conjTranspose, ← tensorPow_mul, h1, tensorPow_one]
  · rw [tensorPow_conjTranspose, ← tensorPow_mul, h2, tensorPow_one]

lemma tensorPow_continuous {α : Type*} (t : ℕ) :
    Continuous (fun A : Matrix α α ℂ => tensorPow t A) := by
  refine continuous_pi fun x => continuous_pi fun y => ?_
  refine continuous_finsetProd _ fun k _ => ?_
  exact (continuous_apply (y k)).comp (continuous_apply (x k))

lemma permOp_one (α : Type*) [DecidableEq α] {t : ℕ} :
    permOp α (1 : Equiv.Perm (Fin t)) = 1 := by
  ext x y; simp only [permOp, Equiv.Perm.coe_one, id_eq, Matrix.one_apply]; rfl

lemma permOp_mul (α : Type*) [Fintype α] [DecidableEq α] {t : ℕ}
    (π σ : Equiv.Perm (Fin t)) :
    permOp α π * permOp α σ = permOp α (π * σ) := by
  ext x y
  simp only [Matrix.mul_apply, permOp]
  rw [Finset.sum_eq_single (fun k => x (π k))]
  · simp [Equiv.Perm.mul_apply]; rfl
  · intro z _ hz
    simp [Ne.symm hz]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma permOp_conjTranspose (α : Type*) [DecidableEq α] {t : ℕ}
    (π : Equiv.Perm (Fin t)) :
    (permOp α π)ᴴ = permOp α π⁻¹ := by
  ext x y
  simp only [Matrix.conjTranspose_apply, permOp]
  have hiff : ((fun k => y (π k)) = x) ↔ ((fun k => x (π⁻¹ k)) = y) := by
    constructor
    · intro h; funext k; rw [← h]; simp
    · intro h; funext k; rw [← h]; simp
  by_cases h : (fun k => y (π k)) = x
  · simp only [h, ↓reduceIte, star_one]; exact (ite_eq_left_iff.mpr fun h' => absurd (hiff.mp h) h').symm
  · simp only [h, ↓reduceIte, star_zero]; exact (ite_eq_right_iff.mpr fun h' => absurd (hiff.mpr h') h).symm

lemma tensorPow_comm_permOp {α : Type*} [Fintype α] [DecidableEq α] {t : ℕ}
    (A : Matrix α α ℂ) (π : Equiv.Perm (Fin t)) :
    tensorPow t A * permOp α π = permOp α π * tensorPow t A := by
  ext x y
  simp only [Matrix.mul_apply, permOp, tensorPow]
  have hl : (∑ z : Fin t → α, (∏ k : Fin t, A (x k) (z k)) *
      (if (fun k => z (π k)) = y then (1 : ℂ) else 0)) =
      ∏ k : Fin t, A (x k) (y (π⁻¹ k)) := by
    rw [Finset.sum_eq_single (fun k => y (π⁻¹ k))]
    · simp
    · intro z _ hz
      have hne : (fun k => z (π k)) ≠ y := fun h => hz (by funext k; rw [← h]; simp)
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hr : (∑ z : Fin t → α, (if (fun k => x (π k)) = z then (1 : ℂ) else 0) *
      (∏ k : Fin t, A (z k) (y k))) =
      ∏ k : Fin t, A (x (π k)) (y k) := by
    rw [Finset.sum_eq_single (fun k => x (π k))]
    · simp
    · intro z _ hz; simp [Ne.symm hz]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hl, hr]
  exact (Equiv.prod_comp π (fun k => A (x k) (y (π⁻¹ k)))).symm.trans
    (Finset.prod_congr rfl fun k _ => by simp)

/-- Orbit-minimum representative in `Fin 4` for fast cycle-count proofs. -/
def rep4 (π : Equiv.Perm (Fin 4)) (k : Fin 4) : Fin 4 :=
  min k (min (π k) (min (π (π k)) (π (π (π k)))))

lemma rep4_apply (π : Equiv.Perm (Fin 4)) (k : Fin 4) : rep4 π (π k) = rep4 π k := by
  revert π k; decide +kernel

lemma rep4_idem (π : Equiv.Perm (Fin 4)) (k : Fin 4) : rep4 π (rep4 π k) = rep4 π k := by
  revert π k; decide +kernel

lemma rep4_card (π : Equiv.Perm (Fin 4)) :
    (Finset.univ.filter (fun k : Fin 4 => rep4 π k = k)).card = cycleCount4 π := by
  revert π; decide +kernel

lemma permOp_trace_four (α : Type*) [Fintype α] [DecidableEq α] (π : Equiv.Perm (Fin 4)) :
    Matrix.trace (permOp α π) = (Fintype.card α : ℂ) ^ cycleCount4 π := by
  rw [Matrix.trace]
  simp only [Matrix.diag, permOp]
  have hsum : (∑ x : Fin 4 → α, if (fun k => x (π k)) = x then (1 : ℂ) else 0) =
      ((Finset.univ.filter (fun x : Fin 4 → α => ∀ k, x (π k) = x k)).card : ℂ) := by
    rw [Finset.card_filter, Nat.cast_sum]
    refine Finset.sum_congr rfl fun x _ => ?_
    simp [funext_iff]
  rw [hsum]
  let S := Finset.univ.filter (fun k : Fin 4 => rep4 π k = k)
  let mkS : Fin 4 → S := fun k =>
    ⟨rep4 π k, by simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]; exact rep4_idem π k⟩
  let e : {x : Fin 4 → α // ∀ k, x (π k) = x k} ≃ (S → α) :=
    { toFun := fun x k => x.1 k.1
      invFun := fun f => ⟨fun k => f (mkS k), fun k => congrArg f (Subtype.ext (rep4_apply π k))⟩
      left_inv := fun x => by
        ext k
        have hstep : ∀ m : Fin 4, x.1 (π m) = x.1 m := x.2
        have h1 : x.1 (π k) = x.1 k := hstep k
        have h2 : x.1 (π (π k)) = x.1 k := (hstep (π k)).trans h1
        have h3 : x.1 (π (π (π k))) = x.1 k := (hstep (π (π k))).trans h2
        dsimp only [mkS, rep4]
        rcases min_choice k (min (π k) (min (π (π k)) (π (π (π k))))) with hm | hm
        · rw [hm]
        · rw [hm]
          rcases min_choice (π k) (min (π (π k)) (π (π (π k)))) with hm2 | hm2
          · rw [hm2, h1]
          · rw [hm2]
            rcases min_choice (π (π k)) (π (π (π k))) with hm3 | hm3
            · rw [hm3, h2]
            · rw [hm3, h3]
      right_inv := fun f => by
        ext ⟨k, hk⟩
        have hk' : rep4 π k = k := (Finset.mem_filter.mp hk).2
        have hmk : mkS k = ⟨k, hk⟩ := Subtype.ext hk'
        change f (mkS k) = f ⟨k, hk⟩
        rw [hmk] }
  have hcard : (Finset.univ.filter (fun x : Fin 4 → α => ∀ k, x (π k) = x k)).card =
      Fintype.card α ^ cycleCount4 π := by
    rw [← Fintype.card_subtype, Fintype.card_congr e, Fintype.card_fun, Fintype.card_coe, rep4_card]
  rw [hcard, Nat.cast_pow]

lemma hsInner_permOp_four (α : Type*) [Fintype α] [DecidableEq α]
    (π σ : Equiv.Perm (Fin 4)) :
    hsInner (permOp α π) (permOp α σ) = (Fintype.card α : ℂ) ^ cycleCount4 (π⁻¹ * σ) := by
  rw [hsInner, permOp_conjTranspose, permOp_mul, permOp_trace_four]

lemma permOp_trace_two_one (α : Type*) [Fintype α] [DecidableEq α] :
    Matrix.trace (permOp α (1 : Equiv.Perm (Fin 2))) = (Fintype.card α : ℂ) ^ 2 := by
  rw [permOp_one, Matrix.trace_one, Fintype.card_fun, Fintype.card_fin, Nat.cast_pow]

lemma permOp_trace_two_swap (α : Type*) [Fintype α] [DecidableEq α] :
    Matrix.trace (permOp α (Equiv.swap (0 : Fin 2) 1)) = (Fintype.card α : ℂ) := by
  rw [Matrix.trace]
  simp only [Matrix.diag, permOp]
  have hsum : (∑ x : Fin 2 → α, if (fun k => x (Equiv.swap (0 : Fin 2) 1 k)) = x then (1 : ℂ) else 0) =
      ((Finset.univ.filter (fun x : Fin 2 → α => x 1 = x 0)).card : ℂ) := by
    rw [Finset.card_filter, Nat.cast_sum]
    refine Finset.sum_congr rfl fun x _ => ?_
    have hiff : ((fun k => x (Equiv.swap (0 : Fin 2) 1 k)) = x) ↔ (x 1 = x 0) := by
      constructor
      · intro h; simpa using congrFun h 0
      · intro h; funext k; fin_cases k
        · simpa using h
        · simpa using h.symm
    by_cases h : x 1 = x 0
    · simp [h, hiff.mpr h]
    · simp [h, show (fun k => x (Equiv.swap (0 : Fin 2) 1 k)) ≠ x from fun h' => h (hiff.mp h')]
  rw [hsum]
  let e : {x : Fin 2 → α // x 1 = x 0} ≃ α :=
    { toFun := fun x => x.1 0
      invFun := fun a => ⟨fun _ => a, rfl⟩
      left_inv := fun x => by ext k; fin_cases k; rfl; exact x.2.symm
      right_inv := fun _ => rfl }
  have hcard : (Finset.univ.filter (fun x : Fin 2 → α => x 1 = x 0)).card = Fintype.card α := by
    rw [← Fintype.card_subtype, Fintype.card_congr e]
  rw [hcard]

/-- Basic properties of `twirl t α`. -/
lemma continuous_conj_tensorPow {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) (x y : Fin t → α) :
    Continuous (fun U : UnitaryGroup α =>
      ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) x y) := by
  have hT : Continuous (fun U : UnitaryGroup α => tensorPow t U.val) :=
    (tensorPow_continuous t).comp continuous_subtype_val
  have hM : Continuous (fun U : UnitaryGroup α =>
      (tensorPow t U.val)ᴴ * X * tensorPow t U.val) :=
    ((hT.star.mul continuous_const).mul hT)
  exact (continuous_apply y).comp ((continuous_apply x).comp hM)

lemma integrable_conj_tensorPow {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) (x y : Fin t → α) :
    Integrable (fun U : UnitaryGroup α =>
      ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) x y)
      (haarUnitary α : Measure (UnitaryGroup α)) :=
  (continuous_conj_tensorPow t X x y).integrable_of_hasCompactSupport
    (HasCompactSupport.of_compactSpace _)

lemma twirl_add {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X Y : Matrix (Fin t → α) (Fin t → α) ℂ) :
    twirl t α (X + Y) = twirl t α X + twirl t α Y := by
  ext x y
  simp only [twirl, Matrix.add_apply, Matrix.mul_add, Matrix.add_mul]
  exact integral_add (integrable_conj_tensorPow t X x y) (integrable_conj_tensorPow t Y x y)

lemma twirl_smul {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ) (c : ℂ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    twirl t α (c • X) = c • twirl t α X := by
  ext x y
  simp only [twirl, Matrix.smul_apply, Matrix.mul_smul, Matrix.smul_mul, smul_eq_mul]
  exact integral_const_mul c _

lemma twirl_sum {α ι : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (s : Finset ι) (f : ι → Matrix (Fin t → α) (Fin t → α) ℂ) :
    twirl t α (∑ i ∈ s, f i) = ∑ i ∈ s, twirl t α (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty =>
    ext x y; simp [twirl]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, twirl_add, ih, Finset.sum_insert ha]

lemma mul_twirl_mul_entry {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (A B X : Matrix (Fin t → α) (Fin t → α) ℂ) (x y : Fin t → α) :
    (A * twirl t α X * B) x y =
      ∫ U : UnitaryGroup α, (A * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) * B) x y
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
  have h1 : ∀ w, (A * twirl t α X) x w =
      ∫ U : UnitaryGroup α, (A * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val)) x w
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
    intro w
    change (∑ z, A x z * ∫ U, ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) z w
        ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      ∫ U, (∑ z, A x z * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) z w)
        ∂(haarUnitary α : Measure (UnitaryGroup α))
    simp_rw [← integral_const_mul]
    rw [← integral_finsetSum _ fun z _ => (integrable_conj_tensorPow t X z w).const_mul _]
  change (∑ w, (A * twirl t α X) x w * B w y) =
    ∫ U, (∑ w, (A * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val)) x w * B w y)
      ∂(haarUnitary α : Measure (UnitaryGroup α))
  simp_rw [h1, ← integral_mul_const]
  rw [← integral_finsetSum _ fun w _ => by
    refine Integrable.mul_const ?_ _
    exact integrable_finsetSum _ fun z _ => (integrable_conj_tensorPow t X z w).const_mul _]

lemma twirl_comm_tensorPow {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) (V : UnitaryGroup α) :
    twirl t α X * tensorPow t V.val = tensorPow t V.val * twirl t α X := by
  have h1 : (tensorPow t V.val)ᴴ * twirl t α X * tensorPow t V.val = twirl t α X := by
    ext x y
    rw [mul_twirl_mul_entry]
    have hEq : ∀ U : UnitaryGroup α,
        ((tensorPow t V.val)ᴴ * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) * tensorPow t V.val) x y =
        ((tensorPow t (U * V).val)ᴴ * X * tensorPow t (U * V).val) x y := by
      intro U
      have hmul : tensorPow t (U * V).val = tensorPow t U.val * tensorPow t V.val := by
        change tensorPow t (U.val * V.val) = _; exact tensorPow_mul t U.val V.val
      rw [hmul, Matrix.conjTranspose_mul]
      simp [Matrix.mul_assoc]
    simp_rw [hEq]
    exact integral_mul_right_eq_self (fun U : UnitaryGroup α =>
      ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) x y) V
  calc twirl t α X * tensorPow t V.val
      = (tensorPow t V.val * (tensorPow t V.val)ᴴ) * twirl t α X * tensorPow t V.val := by
        rw [(tensorPow_unitary t V).1, Matrix.one_mul]
    _ = tensorPow t V.val * ((tensorPow t V.val)ᴴ * twirl t α X * tensorPow t V.val) := by
        simp [Matrix.mul_assoc]
    _ = tensorPow t V.val * twirl t α X := by rw [h1]

lemma twirl_permOp {α : Type*} [Fintype α] [DecidableEq α] {t : ℕ}
    (π : Equiv.Perm (Fin t)) :
    twirl t α (permOp α π) = permOp α π := by
  ext x y
  simp only [twirl]
  have hconst : ∀ U : UnitaryGroup α,
      ((tensorPow t U.val)ᴴ * permOp α π * tensorPow t U.val) x y = permOp α π x y := by
    intro U
    rw [Matrix.mul_assoc, ← tensorPow_comm_permOp U.val π, ← Matrix.mul_assoc,
      (tensorPow_unitary t U).2, Matrix.one_mul]
  simp_rw [hconst]
  simp

lemma hsInner_eq_integral_twirl {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (A X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner A (twirl t α X) =
      ∫ U : UnitaryGroup α, hsInner A ((tensorPow t U.val)ᴴ * X * tensorPow t U.val)
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
  have h1 : ∀ x, (Aᴴ * twirl t α X) x x =
      ∫ U : UnitaryGroup α, (Aᴴ * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val)) x x
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
    intro x
    have h := mul_twirl_mul_entry t Aᴴ 1 X x x
    simpa [Matrix.mul_one] using h
  change (∑ x, (Aᴴ * twirl t α X) x x) =
    ∫ U, (∑ x, (Aᴴ * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val)) x x)
      ∂(haarUnitary α : Measure (UnitaryGroup α))
  simp_rw [h1]
  rw [← integral_finsetSum _ fun x _ => by
    change Integrable (fun U : UnitaryGroup α =>
      ∑ z, Aᴴ x z * ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) z x) _
    exact integrable_finsetSum _ fun z _ => (integrable_conj_tensorPow t X z x).const_mul _]

lemma hsInner_twirl_self_adjoint {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X Y : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner (twirl t α X) Y = hsInner X (twirl t α Y) := by
  rw [← hsInner_conj_symm Y (twirl t α X), hsInner_eq_integral_twirl, hsInner_eq_integral_twirl]
  rw [Complex.star_def, ← integral_conj]
  rw [← integral_inv_eq_self (fun U : UnitaryGroup α =>
    hsInner X ((tensorPow t U.val)ᴴ * Y * tensorPow t U.val))
    (haarUnitary α : Measure (UnitaryGroup α))]
  refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
  dsimp only
  rw [← Complex.star_def, hsInner_conj_symm]
  have hUinv : (U⁻¹).val = U.valᴴ := rfl
  rw [hUinv, ← tensorPow_conjTranspose, Matrix.conjTranspose_conjTranspose]
  rw [hsInner_mul_right_adj, Matrix.mul_assoc, hsInner_mul_left_adj,
    Matrix.conjTranspose_conjTranspose]

lemma hsInner_permOp_twirl {α : Type*} [Fintype α] [DecidableEq α] {t : ℕ}
    (π : Equiv.Perm (Fin t)) (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner (permOp α π) (twirl t α X) = hsInner (permOp α π) X := by
  rw [← hsInner_twirl_self_adjoint, twirl_permOp]

lemma twirl_idem {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    twirl t α (twirl t α X) = twirl t α X := by
  ext x y
  change (∫ U : UnitaryGroup α,
      ((tensorPow t U.val)ᴴ * twirl t α X * tensorPow t U.val) x y
        ∂(haarUnitary α : Measure (UnitaryGroup α))) = twirl t α X x y
  have hconst : ∀ U : UnitaryGroup α,
      ((tensorPow t U.val)ᴴ * twirl t α X * tensorPow t U.val) x y = twirl t α X x y := by
    intro U
    have hmat : (tensorPow t U.val)ᴴ * twirl t α X * tensorPow t U.val = twirl t α X := by
      rw [Matrix.mul_assoc, twirl_comm_tensorPow t X U, ← Matrix.mul_assoc,
        (tensorPow_unitary t U).2, Matrix.one_mul]
    rw [hmat]
  simp_rw [hconst]
  simp

end TensorPermAlgebra

/-! ### Section 2C: Double Commutant Theorem & Algebraic Schur-Weyl Duality -/

section SchurWeyl

/-- Finite-dimensional von Neumann Double Commutant Theorem for `*`-subalgebras of `Matrix I I ℂ`. -/
theorem double_commutant_matrix {I : Type*} [Fintype I] [DecidableEq I]
    (𝒜 : Subalgebra ℂ (Matrix I I ℂ)) (hstar : ∀ A ∈ 𝒜, Aᴴ ∈ 𝒜)
    (X : Matrix I I ℂ)
    (hX : ∀ B : Matrix I I ℂ, (∀ A ∈ 𝒜, B * A = A * B) → X * B = B * X) :
    X ∈ 𝒜 := by
  let W : Submodule ℂ (MatEucl I) := 𝒜.toSubmodule.map matToEucl.toLinearMap
  have : W.HasOrthogonalProjection := Submodule.HasOrthogonalProjection.ofCompleteSpace W
  let PW : Matrix I I ℂ →ₗ[ℂ] Matrix I I ℂ :=
    matToEucl.symm.toLinearMap.comp (W.starProjection.toLinearMap.comp matToEucl.toLinearMap)
  have hPW_apply : ∀ Y, PW Y = matToEucl.symm (W.starProjection (matToEucl Y)) := fun _ => rfl
  have hPW_mem : ∀ Y, PW Y ∈ 𝒜 := by
    intro Y
    have hmem : W.starProjection (matToEucl Y) ∈ W := Submodule.starProjection_apply_mem W _
    rcases hmem with ⟨A, hA, hAe⟩
    have : PW Y = A := by
      rw [hPW_apply]
      have hAe' : matToEucl A = W.starProjection (matToEucl Y) := hAe
      rw [← hAe', matToEucl.symm_apply_apply]
    rw [this]; exact hA
  have hPW_fix : ∀ A ∈ 𝒜, PW A = A := by
    intro A hA
    have hmem : matToEucl A ∈ W := ⟨A, hA, rfl⟩
    rw [hPW_apply, Submodule.starProjection_eq_self_iff.mpr hmem, matToEucl.symm_apply_apply]
  have hPW_orth : ∀ Y, matToEucl (Y - PW Y) ∈ Wᗮ := by
    intro Y
    have hsub := Submodule.sub_starProjection_mem_orthogonal (K := W) (matToEucl Y)
    have heq : matToEucl (Y - PW Y) = matToEucl Y - W.starProjection (matToEucl Y) := by
      rw [map_sub, hPW_apply, matToEucl.apply_symm_apply]
    rw [heq]; exact hsub
  -- Block decomposition `B k l` of the linear map `PW`: `(PW Y) i k = ∑ l, ∑ j, B k l i j * Y j l`
  let B : I → I → Matrix I I ℂ := fun k l i j => (PW (Matrix.single j l (1 : ℂ))) i k
  have hPW_expand : ∀ Y i k, (PW Y) i k = ∑ l : I, ∑ j : I, B k l i j * Y j l := by
    intro Y i k
    have hY : Y = ∑ j : I, ∑ l : I, Y j l • Matrix.single j l (1 : ℂ) := by
      ext a b
      simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      rw [Finset.sum_eq_single a]
      · rw [Finset.sum_eq_single b]
        · simp
        · intro c _ hc; simp [hc]
        · intro h; exact absurd (Finset.mem_univ b) h
      · intro r _ hr
        refine Finset.sum_eq_zero fun c _ => ?_
        simp [hr]
      · intro h; exact absurd (Finset.mem_univ a) h
    conv_lhs => rw [hY]
    rw [map_sum]
    simp_rw [map_sum, LinearMap.map_smul]
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, B]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun j _ => mul_comm _ _
  have hcomm_iff : ∀ M : Matrix I I ℂ,
      (∀ Y, PW (M * Y) = M * PW Y) ↔ (∀ k l, B k l * M = M * B k l) := by
    intro M
    constructor
    · intro hM k l
      ext i r
      have h1 := congrFun (congrFun (hM (Matrix.single r l (1 : ℂ))) i) k
      rw [hPW_expand, Matrix.mul_apply] at h1
      have hLHS : (∑ l' : I, ∑ j : I, B k l' i j * (M * Matrix.single r l (1 : ℂ)) j l') =
          (B k l * M) i r := by
        rw [Finset.sum_eq_single l]
        · rw [Matrix.mul_apply]
          refine Finset.sum_congr rfl fun j _ => ?_
          have hMsingle : (M * Matrix.single r l (1 : ℂ)) j l = M j r := by
            rw [Matrix.mul_apply, Finset.sum_eq_single r]
            · simp
            · intro s _ hs; simp [Ne.symm hs]
            · intro h; exact absurd (Finset.mem_univ r) h
          rw [hMsingle]
        · intro l' _ hl'
          refine Finset.sum_eq_zero fun j _ => ?_
          have h0 : (M * Matrix.single r l (1 : ℂ)) j l' = 0 := by
            rw [Matrix.mul_apply]
            refine Finset.sum_eq_zero fun s _ => ?_
            simp [Ne.symm hl']
          rw [h0, mul_zero]
        · intro h; exact absurd (Finset.mem_univ l) h
      have hRHS : (∑ j : I, M i j * (PW (Matrix.single r l (1 : ℂ))) j k) = (M * B k l) i r := rfl
      rw [hLHS, hRHS] at h1
      exact h1
    · intro hB Y
      ext i k
      rw [hPW_expand, Matrix.mul_apply]
      have hLHS : (∑ l : I, ∑ j : I, B k l i j * (M * Y) j l) =
          ∑ l : I, ∑ r : I, (B k l * M) i r * Y r l := by
        refine Finset.sum_congr rfl fun l _ => ?_
        simp_rw [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun j _ => by ring
      have hRHS : (∑ j : I, M i j * (PW Y) j k) =
          ∑ l : I, ∑ r : I, (M * B k l) i r * Y r l := by
        simp_rw [hPW_expand, Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun l _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun r _ => ?_
        rw [Matrix.mul_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun j _ => by ring
      rw [hLHS, hRHS]
      refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun r _ => ?_
      rw [hB k l]
  -- `PW` commutes with left multiplication by every `A ∈ 𝒜`
  have hPW_comm_A : ∀ A ∈ 𝒜, ∀ Y, PW (A * Y) = A * PW Y := by
    intro A hA Y
    have hsplit : A * Y = A * PW Y + A * (Y - PW Y) := by
      rw [Matrix.mul_sub]; abel
    have h1 : A * PW Y ∈ 𝒜 := 𝒜.mul_mem hA (hPW_mem Y)
    have h2 : matToEucl (A * (Y - PW Y)) ∈ Wᗮ := by
      rw [Submodule.mem_orthogonal]
      intro u hu
      rcases hu with ⟨C, hC, rfl⟩
      change inner ℂ (matToEucl C) (matToEucl (A * (Y - PW Y))) = 0
      rw [inner_matToEucl]
      have hAC : hsInner C (A * (Y - PW Y)) = hsInner (Aᴴ * C) (Y - PW Y) := by
        rw [hsInner_mul_left_adj, Matrix.conjTranspose_conjTranspose]
      rw [hAC, ← inner_matToEucl]
      exact (Submodule.mem_orthogonal W _).mp (hPW_orth Y) (matToEucl (Aᴴ * C))
        ⟨Aᴴ * C, 𝒜.mul_mem (hstar A hA) hC, rfl⟩
    have hPW_zero : PW (A * (Y - PW Y)) = 0 := by
      have horth_proj : Wᗮ.starProjection (matToEucl (A * (Y - PW Y))) =
          matToEucl (A * (Y - PW Y)) := Submodule.starProjection_eq_self_iff.mpr h2
      have hsub := Submodule.starProjection_orthogonal_val (K := W) (matToEucl (A * (Y - PW Y)))
      have hz : W.starProjection (matToEucl (A * (Y - PW Y))) = 0 := by
        rw [horth_proj] at hsub
        exact sub_eq_self.mp hsub.symm
      rw [hPW_apply, hz, map_zero]
    rw [hsplit, map_add, hPW_fix _ h1, hPW_zero, add_zero]
  have hB_comm : ∀ k l, ∀ A ∈ 𝒜, B k l * A = A * B k l := fun k l A hA =>
    (hcomm_iff A).mp (hPW_comm_A A hA) k l
  have hX_comm_B : ∀ k l, B k l * X = X * B k l := fun k l =>
    (hX (B k l) (hB_comm k l)).symm
  have hPW_X := (hcomm_iff X).mpr hX_comm_B 1
  rw [Matrix.mul_one, hPW_fix 1 𝒜.one_mem, Matrix.mul_one] at hPW_X
  rw [← hPW_X]
  exact hPW_mem X

/-- Polarization identity: every symmetrized tensor product lies in `span { tensorPow t Z }`. -/
lemma symm_tensor_mem_span_tensorPow {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (A : Fin t → Matrix α α ℂ) :
    (fun u v : Fin t → α => ∑ π : Equiv.Perm (Fin t), ∏ j : Fin t, A (π j) (u j) (v j) :
      Matrix (Fin t → α) (Fin t → α) ℂ) ∈
      Submodule.span ℂ
        (Set.range (tensorPow t : Matrix α α ℂ → Matrix (Fin t → α) (Fin t → α) ℂ)) := by
  have hpol :
      (∑ S : Finset (Fin t), ((-1 : ℂ) ^ (t - S.card)) • tensorPow t (∑ k ∈ S, A k) :
        Matrix (Fin t → α) (Fin t → α) ℂ) =
      (fun u v : Fin t → α => ∑ π : Equiv.Perm (Fin t), ∏ j : Fin t, A (π j) (u j) (v j) :
        Matrix (Fin t → α) (Fin t → α) ℂ) := by
    ext u v
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, tensorPow]
    have hexp : ∀ S : Finset (Fin t),
        (∏ j : Fin t, ∑ k ∈ S, A k (u j) (v j)) =
        ∑ f : Fin t → Fin t, if (∀ j, f j ∈ S) then ∏ j : Fin t, A (f j) (u j) (v j) else 0 := by
      intro S
      have h1 : ∀ j : Fin t, (∑ k ∈ S, A k (u j) (v j)) =
          ∑ k : Fin t, if k ∈ S then A k (u j) (v j) else 0 := by
        intro j; rw [Finset.sum_ite_mem, Finset.univ_inter]
      simp_rw [h1]
      rw [Fintype.prod_sum]
      refine Finset.sum_congr rfl fun f _ => ?_
      by_cases hf : ∀ j, f j ∈ S
      · simp only [hf, implies_true, ↓reduceIte]
      · simp only [hf, ↓reduceIte]
        push Not at hf
        rcases hf with ⟨j, hj⟩
        exact Finset.prod_eq_zero (Finset.mem_univ j) (by simp [hj])
    simp_rw [hexp, Finset.mul_sum]
    rw [Finset.sum_comm]
    have hcoeff : ∀ f : Fin t → Fin t,
        (∑ S : Finset (Fin t), (-1 : ℂ) ^ (t - S.card) *
          if (∀ j, f j ∈ S) then ∏ j : Fin t, A (f j) (u j) (v j) else 0) =
        if Function.Bijective f then ∏ j : Fin t, A (f j) (u j) (v j) else 0 := by
      intro f
      let R : Finset (Fin t) := Finset.univ.image f
      have hiff : ∀ S : Finset (Fin t), (∀ j, f j ∈ S) ↔ R ⊆ S := by
        intro S; simp [R, Finset.subset_iff]
      have hpull : (∑ S : Finset (Fin t), (-1 : ℂ) ^ (t - S.card) *
            if (∀ j, f j ∈ S) then ∏ j : Fin t, A (f j) (u j) (v j) else 0) =
          (∑ S ∈ Finset.univ.filter (fun S : Finset (Fin t) => R ⊆ S),
            (-1 : ℂ) ^ (t - S.card)) * ∏ j : Fin t, A (f j) (u j) (v j) := by
        rw [Finset.sum_mul, Finset.sum_filter]
        refine Finset.sum_congr rfl fun S _ => ?_
        by_cases hS : ∀ j, f j ∈ S
        · simp [hS, (hiff S).mp hS]
        · simp [hS, show ¬ R ⊆ S from fun h => hS ((hiff S).mpr h)]
      rw [hpull]
      by_cases hbij : Function.Bijective f
      · simp only [hbij, ↓reduceIte]
        have hRuniv : R = Finset.univ := by
          ext k; simp only [R, Finset.mem_image, Finset.mem_univ, true_and, iff_true]
          exact hbij.2 k
        have hfilt : Finset.univ.filter (fun S : Finset (Fin t) => R ⊆ S) = {Finset.univ} := by
          ext S
          simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton, hRuniv]
          exact ⟨fun h => Finset.eq_univ_iff_forall.mpr fun x => h (Finset.mem_univ x),
            fun h => by rw [h]⟩
        rw [hfilt, Finset.sum_singleton, Finset.card_univ, Fintype.card_fin, Nat.sub_self, pow_zero,
          one_mul]
      · simp only [hbij, ↓reduceIte]
        have hnot_surj : ¬ Function.Surjective f := fun hs =>
          hbij ⟨Finite.injective_iff_surjective.mpr hs, hs⟩
        have hne_univ : R ≠ Finset.univ := by
          intro hR
          apply hnot_surj; intro k
          have hk : k ∈ R := by rw [hR]; exact Finset.mem_univ k
          rcases Finset.mem_image.mp hk with ⟨j, _, hj⟩
          exact ⟨j, hj⟩
        have hcompl_ne : Rᶜ.Nonempty := by
          rw [Finset.nonempty_iff_ne_empty]
          intro h; exact hne_univ (by simpa using congrArg Compl.compl h)
        have hsum0 : (∑ S ∈ Finset.univ.filter (fun S : Finset (Fin t) => R ⊆ S),
            (-1 : ℂ) ^ (t - S.card)) = 0 := by
          have hbijS : (∑ S ∈ Finset.univ.filter (fun S : Finset (Fin t) => R ⊆ S),
              (-1 : ℂ) ^ (t - S.card)) =
              ∑ T ∈ Rᶜ.powerset, (-1 : ℂ) ^ (t - (R ∪ T).card) := by
            refine (Finset.sum_bij (fun T _ => R ∪ T) ?_ ?_ ?_ ?_).symm
            · intro T _
              simp only [Finset.mem_filter, Finset.mem_univ, true_and]
              exact Finset.subset_union_left
            · intro T₁ hT₁ T₂ hT₂ heq
              have hd1 : Disjoint R T₁ :=
                Disjoint.mono_right (Finset.mem_powerset.mp hT₁) disjoint_compl_right
              have hd2 : Disjoint R T₂ :=
                Disjoint.mono_right (Finset.mem_powerset.mp hT₂) disjoint_compl_right
              have hs1 : (R ∪ T₁) \ R = T₁ := Finset.union_sdiff_cancel_left hd1
              have hs2 : (R ∪ T₂) \ R = T₂ := Finset.union_sdiff_cancel_left hd2
              rw [← hs1, ← hs2, heq]
            · intro S hS
              simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hS
              refine ⟨S \ R, Finset.mem_powerset.mpr (fun x hx => ?_), Finset.union_sdiff_of_subset hS⟩
              simp only [Finset.mem_sdiff] at hx
              exact Finset.mem_compl.mpr hx.2
            · intro T _; rfl
          rw [hbijS]
          have hpow : ∀ T ∈ Rᶜ.powerset, (-1 : ℂ) ^ (t - (R ∪ T).card) =
              (-1 : ℂ) ^ (Rᶜ.card) * (-1 : ℂ) ^ T.card := by
            intro T hT
            have hTsub : T ⊆ Rᶜ := Finset.mem_powerset.mp hT
            have hdisj : Disjoint R T :=
              Disjoint.mono_right hTsub disjoint_compl_right
            have hcard1 : (R ∪ T).card = R.card + T.card := Finset.card_union_of_disjoint hdisj
            have hcard2 : R.card + Rᶜ.card = t := by simp [Fintype.card_fin]
            have hle : T.card ≤ Rᶜ.card := Finset.card_le_card hTsub
            have hsub : t - (R ∪ T).card = Rᶜ.card - T.card := by omega
            rw [hsub]
            have hneg1 : (-1 : ℂ) ^ (Rᶜ.card - T.card) * (-1 : ℂ) ^ T.card = (-1 : ℂ) ^ Rᶜ.card := by
              rw [← pow_add, Nat.sub_add_cancel hle]
            have hsq1 : ((-1 : ℂ) ^ T.card) * ((-1 : ℂ) ^ T.card) = 1 := by
              rw [← mul_pow]; norm_num
            calc (-1 : ℂ) ^ (Rᶜ.card - T.card)
                = (-1 : ℂ) ^ (Rᶜ.card - T.card) * (((-1 : ℂ) ^ T.card) * ((-1 : ℂ) ^ T.card)) := by
                  rw [hsq1, mul_one]
              _ = ((-1 : ℂ) ^ (Rᶜ.card - T.card) * (-1 : ℂ) ^ T.card) * (-1 : ℂ) ^ T.card := by ring
              _ = (-1 : ℂ) ^ Rᶜ.card * (-1 : ℂ) ^ T.card := by rw [hneg1]
          rw [Finset.sum_congr rfl hpow, ← Finset.mul_sum]
          have hzero : (∑ T ∈ Rᶜ.powerset, (-1 : ℂ) ^ T.card) = 0 := by
            have hpowsum : (∑ T ∈ Rᶜ.powerset, (-1 : ℂ) ^ T.card) = (-1 + 1 : ℂ) ^ Rᶜ.card := by
              have hpa := Finset.prod_add (fun _ : Fin t => (-1 : ℂ)) (fun _ => (1 : ℂ)) Rᶜ
              simpa [Finset.prod_const] using hpa.symm
            rw [hpowsum]
            have hpos : Rᶜ.card ≠ 0 := Finset.card_ne_zero.mpr hcompl_ne
            simp [zero_pow hpos]
          rw [hzero, mul_zero]
        rw [hsum0, zero_mul]
    simp_rw [hcoeff]
    rw [← Finset.sum_filter]
    symm
    refine Finset.sum_bij (fun (π : Equiv.Perm (Fin t)) _ => (π : Fin t → Fin t)) ?_ ?_ ?_ ?_
    · intro π _
      simp only [Finset.mem_filter, Finset.mem_univ, true_and]
      exact π.bijective
    · intro π₁ _ π₂ _ h; exact Equiv.ext (congrFun h)
    · intro f hf
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hf
      exact ⟨Equiv.ofBijective f hf, Finset.mem_univ _, rfl⟩
    · intro π _; rfl
  rw [← hpol]
  refine Submodule.sum_mem (Submodule.span ℂ
    (Set.range (tensorPow t : Matrix α α ℂ → Matrix (Fin t → α) (Fin t → α) ℂ))) fun S _ =>
    Submodule.smul_mem _ _ (Submodule.subset_span ⟨∑ k ∈ S, A k, rfl⟩)

/-- Every matrix commuting with all `permOp α π` lies in `span { tensorPow t Z }`. -/
lemma mem_span_tensorPow_of_comm_permOp {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (B : Matrix (Fin t → α) (Fin t → α) ℂ)
    (hB : ∀ π : Equiv.Perm (Fin t), B * permOp α π = permOp α π * B) :
    B ∈ Submodule.span ℂ
      (Set.range (tensorPow t : Matrix α α ℂ → Matrix (Fin t → α) (Fin t → α) ℂ)) := by
  have hinv : ∀ (π : Equiv.Perm (Fin t)) (x y : Fin t → α),
      B (fun k => x (π k)) (fun k => y (π k)) = B x y := by
    intro π x y
    have h1 := congrFun (congrFun (hB π) x) (fun k => y (π k))
    simp only [Matrix.mul_apply, permOp] at h1
    have hL : (∑ z, B x z * if (fun k => z (π k)) = (fun k => y (π k)) then (1 : ℂ) else 0) =
        B x y := by
      rw [Finset.sum_eq_single y]
      · simp
      · intro z _ hz
        have hne : (fun k => z (π k)) ≠ (fun k => y (π k)) := fun h => hz (by
          funext k; simpa using congrFun h (π⁻¹ k))
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ y) h
    have hR : (∑ z, (if (fun k => x (π k)) = z then (1 : ℂ) else 0) * B z (fun k => y (π k))) =
        B (fun k => x (π k)) (fun k => y (π k)) := by
      rw [Finset.sum_eq_single (fun k => x (π k))]
      · simp
      · intro z _ hz; simp [Ne.symm hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hL, hR] at h1
    exact h1.symm
  let symM : (Fin t → α) → (Fin t → α) → Matrix (Fin t → α) (Fin t → α) ℂ :=
    fun x y u v => ∑ π : Equiv.Perm (Fin t),
      ∏ j : Fin t, Matrix.single (x (π j)) (y (π j)) (1 : ℂ) (u j) (v j)
  have hB_eq : B = (((Nat.factorial t : ℂ))⁻¹) •
      ∑ x : Fin t → α, ∑ y : Fin t → α, B x y • symM x y := by
    ext u v
    simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul]
    dsimp only [symM]
    have hterm : ∀ x y : Fin t → α,
        B x y * (∑ π : Equiv.Perm (Fin t),
            ∏ j : Fin t, Matrix.single (x (π j)) (y (π j)) (1 : ℂ) (u j) (v j)) =
        ∑ π : Equiv.Perm (Fin t),
          if (fun j => x (π j)) = u ∧ (fun j => y (π j)) = v then B x y else 0 := by
      intro x y
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun π _ => ?_
      by_cases h : (fun j => x (π j)) = u ∧ (fun j => y (π j)) = v
      · simp only [h, and_self, ↓reduceIte]
        have hp : (∏ j : Fin t, Matrix.single (x (π j)) (y (π j)) (1 : ℂ) (u j) (v j)) = 1 :=
          Finset.prod_eq_one fun j _ => by
            rw [← congrFun h.1 j, ← congrFun h.2 j, Matrix.single_apply_same]
        rw [hp, mul_one]
      · simp only [h, ↓reduceIte]
        have hex : ∃ j, ¬ (x (π j) = u j ∧ y (π j) = v j) := by
          by_contra hall; push Not at hall
          exact h ⟨funext fun j => (hall j).1, funext fun j => (hall j).2⟩
        rcases hex with ⟨j, hj⟩
        have hp : (∏ j : Fin t, Matrix.single (x (π j)) (y (π j)) (1 : ℂ) (u j) (v j)) = 0 :=
          Finset.prod_eq_zero (Finset.mem_univ j) (by simp [hj])
        rw [hp, mul_zero]
    let g : (Fin t → α) → (Fin t → α) → Equiv.Perm (Fin t) → ℂ :=
      fun x y π => if (fun j => x (π j)) = u ∧ (fun j => y (π j)) = v then B x y else 0
    have hrewrite : (∑ x : Fin t → α, ∑ y : Fin t → α, B x y *
        ∑ π : Equiv.Perm (Fin t),
          ∏ j : Fin t, Matrix.single (x (π j)) (y (π j)) (1 : ℂ) (u j) (v j)) =
        ∑ x : Fin t → α, ∑ y : Fin t → α, ∑ π : Equiv.Perm (Fin t), g x y π :=
      Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => hterm x y
    rw [hrewrite]
    have hswap : (∑ x : Fin t → α, ∑ y : Fin t → α, ∑ π : Equiv.Perm (Fin t), g x y π) =
        ∑ π : Equiv.Perm (Fin t), B u v := by
      have h1 : (∑ x : Fin t → α, ∑ y : Fin t → α, ∑ π : Equiv.Perm (Fin t), g x y π) =
          ∑ x : Fin t → α, ∑ π : Equiv.Perm (Fin t), ∑ y : Fin t → α, g x y π :=
        Finset.sum_congr rfl fun x _ => Finset.sum_comm
      have h2 : (∑ x : Fin t → α, ∑ π : Equiv.Perm (Fin t), ∑ y : Fin t → α, g x y π) =
          ∑ π : Equiv.Perm (Fin t), ∑ x : Fin t → α, ∑ y : Fin t → α, g x y π :=
        Finset.sum_comm
      rw [h1, h2]
      refine Finset.sum_congr rfl fun π _ => ?_
      rw [Finset.sum_eq_single (fun k => u (π⁻¹ k))]
      · rw [Finset.sum_eq_single (fun k => v (π⁻¹ k))]
        · dsimp only [g]
          have hu : (fun j => u (π⁻¹ (π j))) = u := by funext j; simp
          have hv : (fun j => v (π⁻¹ (π j))) = v := by funext j; simp
          simp only [hu, hv, and_self, ↓reduceIte]
          have := hinv π (fun k => u (π⁻¹ k)) (fun k => v (π⁻¹ k))
          simpa [hu, hv] using this.symm
        · intro y _ hy
          dsimp only [g]
          have hne : (fun j => y (π j)) ≠ v := fun h => hy (by funext k; rw [← h]; simp)
          simp [hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro x _ hx
        refine Finset.sum_eq_zero fun y _ => ?_
        dsimp only [g]
        have hne : (fun j => x (π j)) ≠ u := fun h => hx (by funext k; rw [← h]; simp)
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hswap, Finset.sum_const, Finset.card_univ, Fintype.card_perm, Fintype.card_fin, nsmul_eq_mul]
    have hfac : (Nat.factorial t : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero t)
    field_simp [hfac]
  rw [hB_eq]
  refine Submodule.smul_mem _ _ (Submodule.sum_mem _ fun x _ => Submodule.sum_mem _ fun y _ =>
    Submodule.smul_mem _ _ ?_)
  exact symm_tensor_mem_span_tensorPow t (fun k => Matrix.single (x k) (y k) (1 : ℂ))

/-- Cayley transform algebraic extension: commuting with `tensorPow t U` for all `U ∈ U(α)`
implies commuting with `tensorPow t Z` for ALL `Z : Matrix α α ℂ`! -/
lemma comm_tensorPow_of_comm_unitary {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ)
    (hX : ∀ U : UnitaryGroup α, X * tensorPow t U.val = tensorPow t U.val * X) :
    ∀ Z : Matrix α α ℂ, X * tensorPow t Z = tensorPow t Z * X := by
  let f : Matrix α α ℂ → Matrix (Fin t → α) (Fin t → α) ℂ :=
    fun M => X * tensorPow t M - tensorPow t M * X
  have hf_smul : ∀ (c : ℂ) (M : Matrix α α ℂ), f (c • M) = (c ^ t) • f M := by
    intro c M
    simp only [f, tensorPow_smul, Matrix.mul_smul, Matrix.smul_mul, smul_sub]
  have hf_poly : ∀ (A B : Matrix α α ℂ) (P : Matrix α α (Polynomial ℂ)),
      (∀ z : ℂ, (Polynomial.evalRingHom z).mapMatrix P =
        (1 + (A + z • B)) * (1 - (A + z • B)).adjugate) →
      (∀ r : ℝ, f ((1 + (A + (r : ℂ) • B)) * (1 - (A + (r : ℂ) • B)).adjugate) = 0) →
      f ((1 + (A + Complex.I • B)) * (1 - (A + Complex.I • B)).adjugate) = 0 := by
    intro A B P hP hreal
    let XP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) :=
      (Polynomial.C : ℂ →+* Polynomial ℂ).mapMatrix X
    let TP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) :=
      fun x y => ∏ k : Fin t, P (x k) (y k)
    let FP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) := XP * TP - TP * XP
    have heval : ∀ (z : ℂ) (x y : Fin t → α),
        (FP x y).eval z = f ((1 + (A + z • B)) * (1 - (A + z • B)).adjugate) x y := by
      intro z x y
      have h1 : (Polynomial.evalRingHom z).mapMatrix FP =
          f ((1 + (A + z • B)) * (1 - (A + z • B)).adjugate) := by
        have hXP : (Polynomial.evalRingHom z).mapMatrix XP = X := by
          ext u v; simp [XP]
        have hTP : (Polynomial.evalRingHom z).mapMatrix TP =
            tensorPow t ((1 + (A + z • B)) * (1 - (A + z • B)).adjugate) := by
          ext u v
          rw [← hP z]
          change (Polynomial.evalRingHom z) (∏ k : Fin t, P (u k) (v k)) =
            ∏ k : Fin t, (Polynomial.evalRingHom z) (P (u k) (v k))
          exact map_prod (Polynomial.evalRingHom z) _ _
        dsimp only [FP, f]
        rw [map_sub, map_mul, map_mul, hXP, hTP]
      exact congrFun (congrFun h1 x) y
    ext x y
    rw [← heval Complex.I x y]
    have hzero : FP x y = 0 := by
      refine Polynomial.eq_zero_of_infinite_isRoot (FP x y) ?_
      refine Set.Infinite.mono (s := Set.range ((↑) : ℝ → ℂ)) ?_
        (Set.infinite_range_of_injective Complex.ofReal_injective)
      rintro z ⟨r, rfl⟩
      simp only [Set.mem_ofPred_eq, Polynomial.IsRoot, heval (r : ℂ) x y, hreal r]
      rfl
    rw [hzero, Polynomial.eval_zero]; rfl
  -- Step 1: For every skew-Hermitian `K` (`Kᴴ = -K`), `f ((1 + K) * adjugate (1 - K)) = 0`
  have hskew : ∀ K : Matrix α α ℂ, Kᴴ = -K → f ((1 + K) * (1 - K).adjugate) = 0 := by
    intro K hK
    have hdet_ne : (1 - K).det ≠ 0 := by
      intro hdet0
      obtain ⟨v, hv0, hKv⟩ := Matrix.exists_mulVec_eq_zero_iff.mpr hdet0
      have hvec : K.mulVec v = v := by
        have : v - K.mulVec v = 0 := by
          simpa [Matrix.sub_mulVec, Matrix.one_mulVec] using hKv
        exact (sub_eq_zero.mp this).symm
      have hKentry : ∀ i j, K i j = -star (K j i) := by
        intro i j
        have h := congrFun (congrFun hK j) i
        simp only [Matrix.conjTranspose_apply, Matrix.neg_apply] at h
        have hs := congrArg star h
        simpa using hs
      have h1 : (∑ i : α, star (v i) * v i) = ∑ i : α, ∑ j : α, star (v i) * K i j * v j := by
        refine Finset.sum_congr rfl fun i _ => ?_
        calc star (v i) * v i = star (v i) * K.mulVec v i := by rw [hvec]
          _ = ∑ j : α, star (v i) * K i j * v j := by
            simp [Matrix.mulVec, dotProduct, Finset.mul_sum, mul_assoc]
      have h3 : (∑ i : α, ∑ j : α, star (v i) * K i j * v j) =
          -(∑ j : α, star (v j) * v j) := by
        calc (∑ i, ∑ j, star (v i) * K i j * v j)
            = ∑ j, ∑ i, star (v i) * (-star (K j i)) * v j := by
              rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
              rw [hKentry i j]
          _ = -(∑ j, ∑ i, star (K j i * v i) * v j) := by
              rw [← Finset.sum_neg_distrib]
              refine Finset.sum_congr rfl fun j _ => ?_
              rw [← Finset.sum_neg_distrib]
              refine Finset.sum_congr rfl fun i _ => ?_
              simp [star_mul]
          _ = -(∑ j, star (K.mulVec v j) * v j) := by
              congr 1; refine Finset.sum_congr rfl fun j _ => ?_
              simp [Matrix.mulVec, dotProduct, Finset.sum_mul]
          _ = -(∑ j, star (v j) * v j) := by simp_rw [hvec]
      have hsum : (∑ i : α, star (v i) * v i) = -(∑ i : α, star (v i) * v i) := h1.trans h3
      have hnorm0 : (∑ i : α, ‖v i‖ ^ 2) = 0 := by
        have hsum0 : (∑ i : α, star (v i) * v i) = 0 := by
          have : (2 : ℂ) * (∑ i : α, star (v i) * v i) = 0 := by linear_combination hsum
          exact (mul_eq_zero.mp this).resolve_left (by norm_num)
        have hre := congrArg Complex.re hsum0
        rw [Complex.re_sum, Complex.zero_re] at hre
        have hterm : ∀ i : α, (star (v i) * v i).re = ‖v i‖ ^ 2 := fun i => by
          rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq,
            Complex.ofReal_re]
        rw [← hre]
        exact Finset.sum_congr rfl fun i _ => (hterm i).symm
      apply hv0
      funext i
      have hi : ‖v i‖ ^ 2 = 0 :=
        (Finset.sum_eq_zero_iff_of_nonneg fun j _ => sq_nonneg _).mp hnorm0 i (Finset.mem_univ i)
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hi)
    have hunit : IsUnit (1 - K).det := isUnit_iff_ne_zero.mpr hdet_ne
    have hinvL : (1 - K)⁻¹ * (1 - K) = 1 := Matrix.nonsing_inv_mul _ hunit
    have hinvR : (1 - K) * (1 - K)⁻¹ = 1 := Matrix.mul_nonsing_inv _ hunit
    have hcomm : (1 + K) * (1 - K)⁻¹ = (1 - K)⁻¹ * (1 + K) := by
      have hc0 : (1 - K) * (1 + K) = (1 + K) * (1 - K) := by noncomm_ring
      calc (1 + K) * (1 - K)⁻¹
          = (1 - K)⁻¹ * ((1 - K) * (1 + K)) * (1 - K)⁻¹ := by
            rw [← Matrix.mul_assoc, hinvL, Matrix.one_mul]
        _ = (1 - K)⁻¹ * ((1 + K) * (1 - K)) * (1 - K)⁻¹ := by rw [hc0]
        _ = (1 - K)⁻¹ * (1 + K) * ((1 - K) * (1 - K)⁻¹) := by simp [Matrix.mul_assoc]
        _ = (1 - K)⁻¹ * (1 + K) := by rw [hinvR, Matrix.mul_one]
    let U : UnitaryGroup α := ⟨(1 + K) * (1 - K)⁻¹, by
      rw [Matrix.mem_unitaryGroup_iff]
      change ((1 + K) * (1 - K)⁻¹) * ((1 + K) * (1 - K)⁻¹)ᴴ = 1
      rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_add, Matrix.conjTranspose_one, hK,
        ← sub_eq_add_neg]
      calc (1 + K) * (1 - K)⁻¹ * (((1 - K)⁻¹)ᴴ * (1 - K))
          = (1 - K)⁻¹ * (1 + K) * (((1 - K)⁻¹)ᴴ * (1 - K)) := by rw [hcomm]
        _ = (1 - K)⁻¹ * ((1 + K) * ((1 - K)⁻¹)ᴴ) * (1 - K) := by simp [Matrix.mul_assoc]
        _ = (1 - K)⁻¹ * 1 * (1 - K) := by
            have hinvH' : (1 + K) * ((1 - K)⁻¹)ᴴ = 1 := by
              have := congrArg Matrix.conjTranspose hinvL
              simp only [Matrix.conjTranspose_mul, Matrix.conjTranspose_sub,
                Matrix.conjTranspose_one, hK, sub_neg_eq_add] at this
              exact this
            rw [hinvH']
        _ = 1 := by rw [Matrix.mul_one, hinvL]⟩
    have hfU : f U.val = 0 := sub_eq_zero.mpr (hX U)
    have hUeq : (1 + K) * (1 - K).adjugate = (1 - K).det • U.val := by
      change (1 + K) * (1 - K).adjugate = (1 - K).det • ((1 + K) * (1 - K)⁻¹)
      rw [Matrix.inv_def, Ring.inverse_eq_inv', Matrix.mul_smul, smul_smul,
        mul_inv_cancel₀ hdet_ne, one_smul]
    rw [hUeq, hf_smul, hfU, smul_zero]
  -- Step 2: For EVERY matrix `W : Matrix α α ℂ`, `f ((1 + W) * adjugate (1 - W)) = 0`
  have hallW : ∀ W : Matrix α α ℂ, f ((1 + W) * (1 - W).adjugate) = 0 := by
    intro W
    let K₁ : Matrix α α ℂ := (2⁻¹ : ℂ) • (W - Wᴴ)
    let K₂ : Matrix α α ℂ := (-(Complex.I * 2⁻¹)) • (W + Wᴴ)
    have hK1 : K₁ᴴ = -K₁ := by
      ext i j; simp [K₁, Matrix.conjTranspose_apply]; ring
    have hK2 : K₂ᴴ = -K₂ := by
      ext i j; simp [K₂, Matrix.conjTranspose_apply]
    have hW : W = K₁ + Complex.I • K₂ := by
      ext i j
      simp only [K₁, K₂, Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
      have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
      linear_combination (W i j / 2 + Wᴴ i j / 2) * hI2
    let KP : Matrix α α (Polynomial ℂ) :=
      (Polynomial.C : ℂ →+* Polynomial ℂ).mapMatrix K₁ +
        (Polynomial.X : Polynomial ℂ) • (Polynomial.C : ℂ →+* Polynomial ℂ).mapMatrix K₂
    let P : Matrix α α (Polynomial ℂ) := (1 + KP) * (1 - KP).adjugate
    have hP : ∀ z : ℂ, (Polynomial.evalRingHom z).mapMatrix P =
        (1 + (K₁ + z • K₂)) * (1 - (K₁ + z • K₂)).adjugate := by
      intro z
      have hKP : (Polynomial.evalRingHom z).mapMatrix KP = K₁ + z • K₂ := by
        ext i j; simp [KP]; ring
      dsimp only [P]
      rw [map_mul, map_add, map_one, RingHom.map_adjugate, map_sub, map_one, hKP]
    have hreal : ∀ r : ℝ,
        f ((1 + (K₁ + (r : ℂ) • K₂)) * (1 - (K₁ + (r : ℂ) • K₂)).adjugate) = 0 := by
      intro r
      refine hskew (K₁ + (r : ℂ) • K₂) ?_
      rw [Matrix.conjTranspose_add, hK1, Matrix.conjTranspose_smul, Complex.star_def,
        Complex.conj_ofReal, hK2, smul_neg, neg_add]
    rw [hW]
    exact hf_poly K₁ K₂ P hP hreal
  -- Step 3: For every `Z` with `(Z + 1).det ≠ 0`, `f Z = 0`
  have hreg : ∀ Z : Matrix α α ℂ, (Z + 1).det ≠ 0 → f Z = 0 := by
    intro Z hdet
    have hu : IsUnit (Z + 1).det := isUnit_iff_ne_zero.mpr hdet
    have hR : (Z + 1) * (Z + 1)⁻¹ = 1 := Matrix.mul_nonsing_inv _ hu
    let W : Matrix α α ℂ := (Z - 1) * (Z + 1)⁻¹
    have h1pW : 1 + W = (2 : ℂ) • (Z * (Z + 1)⁻¹) := by
      calc 1 + (Z - 1) * (Z + 1)⁻¹
          = (Z + 1) * (Z + 1)⁻¹ + (Z - 1) * (Z + 1)⁻¹ := by rw [hR]
        _ = ((Z + 1) + (Z - 1)) * (Z + 1)⁻¹ := by rw [← Matrix.add_mul]
        _ = ((2 : ℂ) • Z) * (Z + 1)⁻¹ := by congr 1; ext i j; simp; ring
        _ = (2 : ℂ) • (Z * (Z + 1)⁻¹) := Matrix.smul_mul _ _ _
    have h1mW : 1 - W = (2 : ℂ) • (Z + 1)⁻¹ := by
      calc 1 - (Z - 1) * (Z + 1)⁻¹
          = (Z + 1) * (Z + 1)⁻¹ - (Z - 1) * (Z + 1)⁻¹ := by rw [hR]
        _ = ((Z + 1) - (Z - 1)) * (Z + 1)⁻¹ := by rw [← Matrix.sub_mul]
        _ = ((2 : ℂ) • (1 : Matrix α α ℂ)) * (Z + 1)⁻¹ := by congr 1; ext i j; simp; ring
        _ = (2 : ℂ) • (Z + 1)⁻¹ := by rw [Matrix.smul_mul, Matrix.one_mul]
    have hdet1mW : (1 - W).det ≠ 0 := by
      rw [h1mW, Matrix.det_smul, Matrix.det_nonsing_inv, Ring.inverse_eq_inv']
      exact mul_ne_zero (pow_ne_zero _ (by norm_num)) (inv_ne_zero hdet)
    have hmul_adj : (1 + W) * (1 - W).adjugate = (1 - W).det • Z := by
      have h1mW_inv : (1 - W) * ((2⁻¹ : ℂ) • (Z + 1)) = 1 := by
        rw [h1mW, Matrix.smul_mul, Matrix.mul_smul, smul_smul, mul_inv_cancel₀ (by norm_num),
          one_smul, Matrix.nonsing_inv_mul _ hu]
      have hadj : (1 - W).adjugate = (1 - W).det • ((2⁻¹ : ℂ) • (Z + 1)) := by
        have h := congrArg (fun M => M * ((2⁻¹ : ℂ) • (Z + 1))) (Matrix.adjugate_mul (1 - W))
        simp only [Matrix.mul_assoc, h1mW_inv, Matrix.mul_one, Matrix.smul_mul, Matrix.one_mul] at h
        exact h
      rw [h1pW, hadj, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul, smul_smul]
      rw [show (1 - W).det * (2 : ℂ) * 2⁻¹ = (1 - W).det by ring,
        Matrix.mul_assoc, Matrix.nonsing_inv_mul _ hu, Matrix.mul_one]
    have h0 := hallW W
    rw [hmul_adj, hf_smul] at h0
    have hpow : (1 - W).det ^ t ≠ 0 := pow_ne_zero t hdet1mW
    ext x y
    have hxy := congrFun (congrFun h0 x) y
    simp only [Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at hxy
    exact (mul_eq_zero.mp hxy).resolve_left hpow
  -- Step 4: Every `Z : Matrix α α ℂ` is a polynomial specialization of `Z + z • 1`
  intro Z
  let ZP : Matrix α α (Polynomial ℂ) :=
    (Polynomial.C : ℂ →+* Polynomial ℂ).mapMatrix Z +
      (Polynomial.X : Polynomial ℂ) • (1 : Matrix α α (Polynomial ℂ))
  let detP : Polynomial ℂ := (ZP + 1).det
  have hdetP_ne : detP ≠ 0 := by
    intro h0
    have hchar : detP = (-(Z + 1)).charpoly := by
      dsimp only [detP, Matrix.charpoly, Matrix.charmatrix]
      congr 1
      apply Matrix.ext
      intro i j
      simp only [ZP, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul, RingHom.mapMatrix_apply,
        Matrix.map_apply, Matrix.sub_apply, Matrix.scalar_apply, Matrix.diagonal_apply,
        Matrix.one_apply, Matrix.neg_apply, map_neg, map_add]
      split_ifs <;> simp; ring
    rw [hchar] at h0
    exact (Matrix.charpoly_monic (-(Z + 1))).ne_zero h0
  let XP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) :=
    (Polynomial.C : ℂ →+* Polynomial ℂ).mapMatrix X
  let TP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) :=
    fun x y => ∏ k : Fin t, ZP (x k) (y k)
  let FP : Matrix (Fin t → α) (Fin t → α) (Polynomial ℂ) := XP * TP - TP * XP
  have heval_FP : ∀ (z : ℂ) (x y : Fin t → α), (FP x y).eval z = f (Z + z • 1) x y := by
    intro z x y
    have h1 : (Polynomial.evalRingHom z).mapMatrix FP = f (Z + z • 1) := by
      have hXP : (Polynomial.evalRingHom z).mapMatrix XP = X := by ext u v; simp [XP]
      have hZP : (Polynomial.evalRingHom z).mapMatrix ZP = Z + z • 1 := by
        ext u v; simp [ZP, Matrix.one_apply]; split_ifs <;> simp
      have hTP : (Polynomial.evalRingHom z).mapMatrix TP = tensorPow t (Z + z • 1) := by
        ext u v
        rw [← hZP]
        change (Polynomial.evalRingHom z) (∏ k : Fin t, ZP (u k) (v k)) =
          ∏ k : Fin t, (Polynomial.evalRingHom z) (ZP (u k) (v k))
        exact map_prod (Polynomial.evalRingHom z) _ _
      dsimp only [FP, f]
      rw [map_sub, map_mul, map_mul, hXP, hTP]
    exact congrFun (congrFun h1 x) y
  have heval_det : ∀ z : ℂ, detP.eval z = (Z + z • 1 + 1).det := by
    intro z
    have hZP : (Polynomial.evalRingHom z).mapMatrix (ZP + 1) = Z + z • 1 + 1 := by
      ext u v; simp [ZP, Matrix.one_apply]; split_ifs <;> simp
    rw [← hZP, ← RingHom.map_det (Polynomial.evalRingHom z)]
    rfl
  have hfZ : f Z = 0 := by
    ext x y
    have h0 : (FP x y).eval 0 = f Z x y := by simpa using heval_FP 0 x y
    rw [← h0]
    have hFP0 : FP x y = 0 := by
      refine Polynomial.eq_zero_of_infinite_isRoot (FP x y) ?_
      have hfin : {z : ℂ | detP.IsRoot z}.Finite := detP.roots.toFinset.finite_toSet.subset (by
        intro z hz; simp [Polynomial.mem_roots hdetP_ne]; exact hz)
      have hinf : ({z : ℂ | ¬ detP.IsRoot z}).Infinite := by
        have hcomp : ({z : ℂ | ¬ detP.IsRoot z}) = ({z : ℂ | detP.IsRoot z})ᶜ := rfl
        rw [hcomp]
        exact hfin.infinite_compl
      refine hinf.mono fun z hz => ?_
      simp only [Set.mem_ofPred_eq, Polynomial.IsRoot] at hz ⊢
      rw [heval_FP z x y]
      have hdetz : (Z + z • 1 + 1).det ≠ 0 := by rwa [← heval_det z]
      rw [hreg (Z + z • 1) hdetz]; rfl
    rw [hFP0, Polynomial.eval_zero]; rfl
  exact sub_eq_zero.mp hfZ

/-- **Schur-Weyl Duality** for arbitrary finite `α` and `t : ℕ`:
every matrix commuting with all `tensorPow t U` (`U ∈ U(α)`) is a `ℂ`-linear combination
of permutation operators `permOp α π`. -/
theorem schur_weyl {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ)
    (hX : ∀ U : UnitaryGroup α, X * tensorPow t U.val = tensorPow t U.val * X) :
    X ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)) := by
  let S : Submodule ℂ (Matrix (Fin t → α) (Fin t → α) ℂ) :=
    Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _))
  let 𝒜 : Subalgebra ℂ (Matrix (Fin t → α) (Fin t → α) ℂ) :=
    { carrier := S
      add_mem' := fun ha hb => S.add_mem ha hb
      zero_mem' := S.zero_mem
      one_mem' := Submodule.subset_span ⟨1, permOp_one α⟩
      mul_mem' := fun {a b} ha hb => by
        refine Submodule.span_induction (p := fun u _ => u * b ∈ S) ?_ ?_ ?_ ?_ ha
        · rintro _ ⟨π, rfl⟩
          refine Submodule.span_induction (p := fun v _ => permOp α π * v ∈ S) ?_ ?_ ?_ ?_ hb
          · rintro _ ⟨σ, rfl⟩
            rw [permOp_mul]
            exact Submodule.subset_span ⟨π * σ, rfl⟩
          · rw [Matrix.mul_zero]; exact S.zero_mem
          · intro u v _ _ hu hv; rw [Matrix.mul_add]; exact S.add_mem hu hv
          · intro c u _ hu; rw [Matrix.mul_smul]; exact S.smul_mem c hu
        · rw [Matrix.zero_mul]; exact S.zero_mem
        · intro u v _ _ hu hv; rw [Matrix.add_mul]; exact S.add_mem hu hv
        · intro c u _ hu; rw [Matrix.smul_mul]; exact S.smul_mem c hu
      algebraMap_mem' := fun c => by
        rw [Algebra.algebraMap_eq_smul_one]
        exact S.smul_mem c (Submodule.subset_span ⟨1, permOp_one α⟩) }
  have hstar : ∀ A ∈ 𝒜, Aᴴ ∈ 𝒜 := by
    intro A hA
    refine Submodule.span_induction (p := fun u _ => uᴴ ∈ 𝒜) ?_ ?_ ?_ ?_ hA
    · rintro _ ⟨π, rfl⟩
      rw [permOp_conjTranspose]
      exact Submodule.subset_span ⟨π⁻¹, rfl⟩
    · simp [Matrix.conjTranspose_zero]
    · intro u v _ _ hu hv; rw [Matrix.conjTranspose_add]; exact 𝒜.add_mem hu hv
    · intro c u _ hu; rw [Matrix.conjTranspose_smul]; exact 𝒜.smul_mem hu (star c)
  have hXZ : ∀ Z : Matrix α α ℂ, X * tensorPow t Z = tensorPow t Z * X :=
    comm_tensorPow_of_comm_unitary t X hX
  refine double_commutant_matrix 𝒜 hstar X fun B hB => ?_
  have hBperm : ∀ π : Equiv.Perm (Fin t), B * permOp α π = permOp α π * B :=
    fun π => hB (permOp α π) (Submodule.subset_span ⟨π, rfl⟩)
  have hBspan := mem_span_tensorPow_of_comm_permOp t B hBperm
  refine Submodule.span_induction (p := fun M _ => X * M = M * X) ?_ ?_ ?_ ?_ hBspan
  · rintro _ ⟨Z, rfl⟩; exact hXZ Z
  · simp
  · intro u v _ _ hu hv; rw [Matrix.mul_add, Matrix.add_mul, hu, hv]
  · intro c u _ hu; rw [Matrix.mul_smul, Matrix.smul_mul, hu]

theorem twirl_mem_span_permOp {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    twirl t α X ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)) :=
  schur_weyl t (twirl t α X) (twirl_comm_tensorPow t X)

end SchurWeyl

end

end NoisyBrickwork
end Mod_Sec2_SchurWeyl

section Mod_Sec2d_Weingarten
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 2D: Exact 2-Copy & 4-Copy Weingarten + Global `U(α)` Pure-State Formulas -/

section WeingartenAndHaar

lemma ofReal_integral {X : Type*} [MeasurableSpace X] {μ : Measure X} (f : X → ℝ) :
    ((∫ x, f x ∂μ : ℝ) : ℂ) = ∫ x, (f x : ℂ) ∂μ :=
  (integral_ofReal (𝕜 := ℂ) (f := f)).symm

/-- Equality of two elements in `span {permOp α π}` from equal HS inner products with all `permOp α π`. -/
lemma eq_of_mem_span_permOp_of_hsInner_eq {α : Type*} [Fintype α] [DecidableEq α] {t : ℕ}
    {A B : Matrix (Fin t → α) (Fin t → α) ℂ}
    (hA : A ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)))
    (hB : B ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)))
    (h : ∀ π : Equiv.Perm (Fin t), hsInner (permOp α π) A = hsInner (permOp α π) B) :
    A = B := by
  have hsub : A - B ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)) :=
    Submodule.sub_mem _ hA hB
  have horth : ∀ M ∈ Submodule.span ℂ (Set.range (permOp α : Equiv.Perm (Fin t) → _)),
      hsInner M (A - B) = 0 := by
    intro M hM
    refine Submodule.span_induction (p := fun u _ => hsInner u (A - B) = 0) ?_ ?_ ?_ ?_ hM
    · rintro _ ⟨π, rfl⟩
      simp only [hsInner, Matrix.mul_sub, Matrix.trace_sub, sub_eq_zero]
      exact h π
    · simp [hsInner]
    · intro u v _ _ hu hv
      simp only [hsInner, Matrix.conjTranspose_add, Matrix.add_mul, Matrix.trace_add] at hu hv ⊢
      rw [hu, hv, add_zero]
    · intro c u _ hu
      simp only [hsInner, Matrix.conjTranspose_smul, Matrix.smul_mul, Matrix.trace_smul] at hu ⊢
      rw [hu, smul_zero]
  have h0 : hsInner (A - B) (A - B) = 0 := horth (A - B) hsub
  have hnorm : ‖matToEucl (A - B)‖ ^ 2 = 0 := by
    rw [norm_sq_matToEucl, h0, Complex.zero_re]
  have hvec : matToEucl (A - B) = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp hnorm)
  have hmat : A - B = 0 := by
    have := congrArg matToEucl.symm hvec
    simpa using this
  exact sub_eq_zero.mp hmat

/-- Exact 4-copy `U(4)` Weingarten formula on `Bit × Bit`. -/
theorem twirl4_eq_weingarten (X : Matrix (Fin 4 → Bit × Bit) (Fin 4 → Bit × Bit) ℂ) :
    twirl 4 (Bit × Bit) X =
      ∑ σ : Equiv.Perm (Fin 4),
        (∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * hsInner (permOp (Bit × Bit) π) X) •
          permOp (Bit × Bit) σ := by
  obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℂ).mp (twirl_mem_span_permOp 4 X)
  rw [← hc]
  refine Finset.sum_congr rfl fun σ _ => ?_
  congr 1
  symm
  have h1 : ∀ π : Equiv.Perm (Fin 4), hsInner (permOp (Bit × Bit) π) X =
      ∑ τ : Equiv.Perm (Fin 4), c τ * (4 : ℂ) ^ cycleCount4 (π⁻¹ * τ) := by
    intro π
    rw [← hsInner_permOp_twirl π X, ← hc, hsInner_sum_right]
    refine Finset.sum_congr rfl fun τ _ => ?_
    rw [hsInner_smul_right, hsInner_permOp_four]
    have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
    rw [hcard]
  simp_rw [h1, Finset.mul_sum]
  rw [Finset.sum_comm]
  rw [Finset.sum_eq_single σ]
  · have hwg : (∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * σ)) = 1 := by
      have hq := wg4_mul_G4 σ σ
      simp only [↓reduceIte] at hq
      have hcast := congrArg ((↑) : ℚ → ℂ) hq
      push_cast at hcast
      exact hcast
    calc (∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (c σ * (4 : ℂ) ^ cycleCount4 (π⁻¹ * σ)))
        = c σ * ∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * σ) := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun π _ => by ring
      _ = c σ := by rw [hwg, mul_one]
  · intro τ _ hτσ
    have hwg : (∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * τ)) = 0 := by
      have hq := wg4_mul_G4 σ τ
      have hne : σ ≠ τ := hτσ.symm
      simp only [hne, ↓reduceIte] at hq
      have hcast := congrArg ((↑) : ℚ → ℂ) hq
      push_cast at hcast
      exact hcast
    calc (∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (c τ * (4 : ℂ) ^ cycleCount4 (π⁻¹ * τ)))
        = c τ * ∑ π : Equiv.Perm (Fin 4), (wg4 σ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * τ) := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun π _ => by ring
      _ = 0 := by rw [hwg, mul_zero]
  · intro h; exact absurd (Finset.mem_univ σ) h

/-- Product of single-qubit permutation operators `P_a ⊗ P_b` on `Bit × Bit`. -/
def siteSplitOp {t : ℕ} (a b : Equiv.Perm (Fin t)) :
    Matrix (Fin t → Bit × Bit) (Fin t → Bit × Bit) ℂ :=
  fun x y =>
    permOp Bit a (fun k => (x k).1) (fun k => (y k).1) *
      permOp Bit b (fun k => (x k).2) (fun k => (y k).2)

lemma permOp_bitProd_eq_siteSplitOp {t : ℕ} (π : Equiv.Perm (Fin t)) :
    permOp (Bit × Bit) π = siteSplitOp π π := by
  ext x y
  simp only [permOp, siteSplitOp]
  have hiff : ((fun k => x (π k)) = y) ↔
      ((fun k => (x (π k)).1) = (fun k => (y k).1) ∧ (fun k => (x (π k)).2) = (fun k => (y k).2)) := by
    constructor
    · intro h; exact ⟨funext fun k => congrArg Prod.fst (congrFun h k),
        funext fun k => congrArg Prod.snd (congrFun h k)⟩
    · rintro ⟨h1, h2⟩; funext k
      exact Prod.ext (congrFun h1 k) (congrFun h2 k)
  by_cases h : (fun k => x (π k)) = y
  · have ⟨h1, h2⟩ := hiff.mp h
    simp [h, h1, h2]
  · simp only [h, ↓reduceIte]
    by_cases h1 : (fun k => (x (π k)).1) = (fun k => (y k).1)
    · have h2 : (fun k => (x (π k)).2) ≠ (fun k => (y k).2) := fun h2 => h (hiff.mpr ⟨h1, h2⟩)
      simp [h1, h2]
    · simp [h1]

lemma siteSplitOp_conjTranspose {t : ℕ} (a b : Equiv.Perm (Fin t)) :
    (siteSplitOp a b)ᴴ = siteSplitOp a⁻¹ b⁻¹ := by
  ext x y
  rw [Matrix.conjTranspose_apply]
  dsimp only [siteSplitOp]
  rw [star_mul']
  have h1 : star (permOp Bit a (fun k => (y k).1) (fun k => (x k).1)) =
      permOp Bit a⁻¹ (fun k => (x k).1) (fun k => (y k).1) :=
    congrFun (congrFun (permOp_conjTranspose Bit a) (fun k => (x k).1)) (fun k => (y k).1)
  have h2 : star (permOp Bit b (fun k => (y k).2) (fun k => (x k).2)) =
      permOp Bit b⁻¹ (fun k => (x k).2) (fun k => (y k).2) :=
    congrFun (congrFun (permOp_conjTranspose Bit b) (fun k => (x k).2)) (fun k => (y k).2)
  rw [h1, h2, mul_comm]

lemma siteSplitOp_mul {t : ℕ} (a₁ b₁ a₂ b₂ : Equiv.Perm (Fin t)) :
    siteSplitOp a₁ b₁ * siteSplitOp a₂ b₂ = siteSplitOp (a₁ * a₂) (b₁ * b₂) := by
  ext x y
  rw [Matrix.mul_apply]
  dsimp only [siteSplitOp]
  let e : (Fin t → Bit × Bit) ≃ (Fin t → Bit) × (Fin t → Bit) := Equiv.arrowProdEquivProdArrow _ _ _
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  have hfactor : ∀ (z₁ z₂ : Fin t → Bit),
      (permOp Bit a₁ (fun k => (x k).1) (fun k => (e.symm (z₁, z₂) k).1) *
        permOp Bit b₁ (fun k => (x k).2) (fun k => (e.symm (z₁, z₂) k).2)) *
      (permOp Bit a₂ (fun k => (e.symm (z₁, z₂) k).1) (fun k => (y k).1) *
        permOp Bit b₂ (fun k => (e.symm (z₁, z₂) k).2) (fun k => (y k).2)) =
      (permOp Bit a₁ (fun k => (x k).1) z₁ * permOp Bit a₂ z₁ (fun k => (y k).1)) *
      (permOp Bit b₁ (fun k => (x k).2) z₂ * permOp Bit b₂ z₂ (fun k => (y k).2)) := by
    intro z₁ z₂
    have he1 : (fun k => (e.symm (z₁, z₂) k).1) = z₁ := rfl
    have he2 : (fun k => (e.symm (z₁, z₂) k).2) = z₂ := rfl
    rw [he1, he2]; ring
  simp_rw [hfactor, ← Finset.mul_sum, ← Finset.sum_mul]
  have hm1 := congrFun (congrFun (permOp_mul Bit a₁ a₂) (fun k => (x k).1)) (fun k => (y k).1)
  have hm2 := congrFun (congrFun (permOp_mul Bit b₁ b₂) (fun k => (x k).2)) (fun k => (y k).2)
  rw [← hm1, ← hm2]; rfl

lemma siteSplitOp_trace {t : ℕ} (a b : Equiv.Perm (Fin t)) :
    Matrix.trace (siteSplitOp a b) = Matrix.trace (permOp Bit a) * Matrix.trace (permOp Bit b) := by
  simp only [Matrix.trace, Matrix.diag, siteSplitOp]
  let e : (Fin t → Bit × Bit) ≃ (Fin t → Bit) × (Fin t → Bit) := Equiv.arrowProdEquivProdArrow _ _ _
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  have h1 : ∀ z₁ z₂ : Fin t → Bit,
      permOp Bit a (fun k => (e.symm (z₁, z₂) k).1) (fun k => (e.symm (z₁, z₂) k).1) *
        permOp Bit b (fun k => (e.symm (z₁, z₂) k).2) (fun k => (e.symm (z₁, z₂) k).2) =
      permOp Bit a z₁ z₁ * permOp Bit b z₂ z₂ := fun _ _ => rfl
  simp_rw [h1, ← Finset.mul_sum, ← Finset.sum_mul]

lemma hsInner_permOp_siteSplitOp_four (π a b : Equiv.Perm (Fin 4)) :
    hsInner (permOp (Bit × Bit) π) (siteSplitOp a b) =
      (2 : ℂ) ^ cycleCount4 (π⁻¹ * a) * (2 : ℂ) ^ cycleCount4 (π⁻¹ * b) := by
  rw [hsInner, permOp_bitProd_eq_siteSplitOp, siteSplitOp_conjTranspose, siteSplitOp_mul,
    siteSplitOp_trace, permOp_trace_four, permOp_trace_four]
  have hcard : (Fintype.card Bit : ℂ) = 2 := by norm_num
  rw [hcard]

/-- Exact 4-copy `U(4)` twirl of a site-split permutation operator `P_a ⊗ P_b`. -/
theorem twirl4_siteSplitOp (a b : Equiv.Perm (Fin 4)) :
    twirl 4 (Bit × Bit) (siteSplitOp a b) =
      ∑ s : Equiv.Perm (Fin 4), (T4 a b s : ℂ) • permOp (Bit × Bit) s := by
  rw [twirl4_eq_weingarten]
  refine Finset.sum_congr rfl fun s _ => ?_
  congr 1
  simp_rw [hsInner_permOp_siteSplitOp_four]
  unfold T4
  push_cast
  refine Finset.sum_congr rfl fun x _ => ?_
  rw [pow_add]

/-- The nontrivial swap permutation in `S_2`. -/
def swap2 : Equiv.Perm (Fin 2) := Equiv.swap (0 : Fin 2) 1

lemma swap2_ne_one : swap2 ≠ (1 : Equiv.Perm (Fin 2)) := by decide

lemma swap2_sq : swap2 * swap2 = 1 := by decide

lemma swap2_inv : swap2⁻¹ = swap2 := by decide

lemma perm_fin2_univ : (Finset.univ : Finset (Equiv.Perm (Fin 2))) = {1, swap2} := by decide

/-- Exact 2-copy `U(α)` Weingarten formula for any finite `α` with `2 ≤ card α`. -/
theorem twirl2_eq_weingarten {α : Type*} [Fintype α] [DecidableEq α]
    (hD : 2 ≤ Fintype.card α) (X : Matrix (Fin 2 → α) (Fin 2 → α) ℂ) :
    let D : ℂ := (Fintype.card α : ℂ)
    twirl 2 α X =
      ((D * hsInner (permOp α (1 : Equiv.Perm (Fin 2))) X - hsInner (permOp α swap2) X) /
        (D * (D ^ 2 - 1))) • permOp α (1 : Equiv.Perm (Fin 2)) +
      ((D * hsInner (permOp α swap2) X - hsInner (permOp α (1 : Equiv.Perm (Fin 2))) X) /
        (D * (D ^ 2 - 1))) • permOp α swap2 := by
  intro D
  have hD_ne : D ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  have hD2_ne : D ^ 2 - 1 ≠ 0 := by
    have hge : (4 : ℝ) ≤ (Fintype.card α : ℝ) ^ 2 := by
      have h2 : (2 : ℝ) ≤ (Fintype.card α : ℝ) := by exact_mod_cast hD
      nlinarith
    intro h0
    have hre := congrArg Complex.re h0
    simp only [D, Complex.sub_re, Complex.one_re, Complex.zero_re] at hre
    have hsq : ((Fintype.card α : ℂ) ^ 2).re = (Fintype.card α : ℝ) ^ 2 := by
      rw [sq, ← Nat.cast_mul]; norm_cast; rw [sq]
    rw [hsq] at hre
    linarith
  have h11 : hsInner (permOp α (1 : Equiv.Perm (Fin 2))) (permOp α (1 : Equiv.Perm (Fin 2))) = D ^ 2 := by
    rw [hsInner, permOp_conjTranspose, inv_one, permOp_mul, one_mul, permOp_trace_two_one]
  have h1s : hsInner (permOp α (1 : Equiv.Perm (Fin 2))) (permOp α swap2) = D := by
    rw [hsInner, permOp_conjTranspose, inv_one, permOp_mul, one_mul, swap2, permOp_trace_two_swap]
  have hs1 : hsInner (permOp α swap2) (permOp α (1 : Equiv.Perm (Fin 2))) = D := by
    rw [hsInner, permOp_conjTranspose, swap2_inv, permOp_mul, mul_one, swap2, permOp_trace_two_swap]
  have hss : hsInner (permOp α swap2) (permOp α swap2) = D ^ 2 := by
    rw [hsInner, permOp_conjTranspose, swap2_inv, permOp_mul, swap2_sq, permOp_trace_two_one]
  refine eq_of_mem_span_permOp_of_hsInner_eq (twirl_mem_span_permOp 2 X) ?_ ?_
  · exact Submodule.add_mem _ (Submodule.smul_mem _ _ (Submodule.subset_span ⟨1, rfl⟩))
      (Submodule.smul_mem _ _ (Submodule.subset_span ⟨swap2, rfl⟩))
  · intro π
    have hπ : π = 1 ∨ π = swap2 := by
      have : π ∈ ({1, swap2} : Finset (Equiv.Perm (Fin 2))) := by
        rw [← perm_fin2_univ]; exact Finset.mem_univ π
      simpa using this
    rw [hsInner_permOp_twirl, hsInner_add_right, hsInner_smul_right, hsInner_smul_right]
    rcases hπ with rfl | rfl
    · rw [h11, h1s]; field_simp [hD_ne, hD2_ne]; ring
    · rw [hs1, hss]; field_simp [hD_ne, hD2_ne]; ring

lemma twirl2_bitProd_IS :
    twirl 2 (Bit × Bit) (siteSplitOp (1 : Equiv.Perm (Fin 2)) swap2) =
      (2 / 5 : ℂ) • permOp (Bit × Bit) 1 + (2 / 5 : ℂ) • permOp (Bit × Bit) swap2 := by
  have hD : 2 ≤ Fintype.card (Bit × Bit) := by decide
  rw [twirl2_eq_weingarten hD]
  have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
  have h1 : hsInner (permOp (Bit × Bit) 1) (siteSplitOp (1 : Equiv.Perm (Fin 2)) swap2) = 8 := by
    rw [hsInner, permOp_bitProd_eq_siteSplitOp, siteSplitOp_conjTranspose, inv_one, siteSplitOp_mul,
      one_mul, one_mul, siteSplitOp_trace, permOp_trace_two_one, swap2, permOp_trace_two_swap]
    norm_num
  have h2 : hsInner (permOp (Bit × Bit) swap2) (siteSplitOp (1 : Equiv.Perm (Fin 2)) swap2) = 8 := by
    rw [hsInner, permOp_bitProd_eq_siteSplitOp, siteSplitOp_conjTranspose, swap2_inv, siteSplitOp_mul,
      mul_one, swap2_sq, siteSplitOp_trace, swap2, permOp_trace_two_swap, permOp_trace_two_one]
    norm_num
  rw [hcard, h1, h2]
  congr 1 <;> congr 1 <;> norm_num

lemma twirl2_bitProd_SI :
    twirl 2 (Bit × Bit) (siteSplitOp swap2 (1 : Equiv.Perm (Fin 2))) =
      (2 / 5 : ℂ) • permOp (Bit × Bit) 1 + (2 / 5 : ℂ) • permOp (Bit × Bit) swap2 := by
  have hD : 2 ≤ Fintype.card (Bit × Bit) := by decide
  rw [twirl2_eq_weingarten hD]
  have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
  have h1 : hsInner (permOp (Bit × Bit) 1) (siteSplitOp swap2 (1 : Equiv.Perm (Fin 2))) = 8 := by
    rw [hsInner, permOp_bitProd_eq_siteSplitOp, siteSplitOp_conjTranspose, inv_one, siteSplitOp_mul,
      one_mul, one_mul, siteSplitOp_trace, swap2, permOp_trace_two_swap, permOp_trace_two_one]
    norm_num
  have h2 : hsInner (permOp (Bit × Bit) swap2) (siteSplitOp swap2 (1 : Equiv.Perm (Fin 2))) = 8 := by
    rw [hsInner, permOp_bitProd_eq_siteSplitOp, siteSplitOp_conjTranspose, swap2_inv, siteSplitOp_mul,
      swap2_sq, mul_one, siteSplitOp_trace, permOp_trace_two_one, swap2, permOp_trace_two_swap]
    norm_num
  rw [hcard, h1, h2]
  congr 1 <;> congr 1 <;> norm_num

/-- Exact 2-copy Haar twirl of `Q ⊗ Q` for any traceless Hermitian unitary `Q` (`Tr Q = 0, Q² = 1`). -/
theorem twirl2_traceless_herm_unitary {α : Type*} [Fintype α] [DecidableEq α]
    (hD : 2 ≤ Fintype.card α) (Q : Matrix α α ℂ)
    (htr : Matrix.trace Q = 0) (hsq : Q * Q = 1) :
    let D : ℂ := (Fintype.card α : ℂ)
    twirl 2 α (tensorPow 2 Q) =
      (-1 / (D ^ 2 - 1)) • permOp α 1 + (D / (D ^ 2 - 1)) • permOp α swap2 := by
  intro D
  have hD_ne : D ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  have hD2_ne : D ^ 2 - 1 ≠ 0 := by
    intro h0
    have hre := congrArg Complex.re h0
    have hsq' : ((Fintype.card α : ℂ) ^ 2).re = (Fintype.card α : ℝ) ^ 2 := by
      rw [sq, ← Nat.cast_mul]; norm_cast; rw [sq]
    simp only [D, Complex.sub_re, Complex.one_re, Complex.zero_re, hsq'] at hre
    have h2 : (2 : ℝ) ≤ (Fintype.card α : ℝ) := by exact_mod_cast hD
    nlinarith
  rw [twirl2_eq_weingarten hD]
  have h1 : hsInner (permOp α (1 : Equiv.Perm (Fin 2))) (tensorPow 2 Q) = 0 := by
    rw [hsInner, permOp_conjTranspose, inv_one, permOp_one, Matrix.one_mul, Matrix.trace]
    simp only [Matrix.diag, tensorPow]
    let e : (Fin 2 → α) ≃ α × α :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by ext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hprod : ∀ a b : α, (∏ k : Fin 2, Q (e.symm (a, b) k) (e.symm (a, b) k)) = Q a a * Q b b := by
      intro a b; rw [Fin.prod_univ_two]; rfl
    simp_rw [hprod, ← Finset.mul_sum, ← Finset.sum_mul]
    have htr' : (∑ a : α, Q a a) = 0 := htr
    rw [htr', mul_zero]
  have h2 : hsInner (permOp α swap2) (tensorPow 2 Q) = D := by
    rw [hsInner, permOp_conjTranspose, swap2_inv, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [permOp, tensorPow]
    have hterm : ∀ x : Fin 2 → α,
        (∑ z : Fin 2 → α, (if (fun k => x (swap2 k)) = z then (1 : ℂ) else 0) *
          ∏ k : Fin 2, Q (z k) (x k)) = Q (x 1) (x 0) * Q (x 0) (x 1) := by
      intro x
      rw [Finset.sum_eq_single (fun k => x (swap2 k))]
      · simp [Fin.prod_univ_two, swap2]
      · intro z _ hz; simp [Ne.symm hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hterm]
    let e : (Fin 2 → α) ≃ α × α :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by ext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hsum : (∑ a : α, ∑ b : α, Q (e.symm (a, b) 1) (e.symm (a, b) 0) *
        Q (e.symm (a, b) 0) (e.symm (a, b) 1)) = Matrix.trace (Q * Q) := by
      rw [Matrix.trace]
      simp only [Matrix.diag, Matrix.mul_apply]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun a _ => rfl
    rw [hsum, hsq, Matrix.trace_one]
  rw [h1, h2]
  dsimp only [D] at hD_ne hD2_ne ⊢
  congr 1
  · congr 1; field_simp [hD_ne, hD2_ne]; ring
  · congr 1; field_simp [hD_ne, hD2_ne]; ring

/-- Sum of `D^(cycleCount4 τ)` over `S_4` equals `D (D + 1) (D + 2) (D + 3)`. -/
lemma sum_cycleCount4_pow (D : ℂ) :
    (∑ τ : Equiv.Perm (Fin 4), D ^ cycleCount4 τ) = D * (D + 1) * (D + 2) * (D + 3) := by
  have h1 : (Finset.univ.filter fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = 1).card = 6 := by
    decide +kernel
  have h2 : (Finset.univ.filter fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = 2).card = 11 := by
    decide +kernel
  have h3 : (Finset.univ.filter fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = 3).card = 6 := by
    decide +kernel
  have h4 : (Finset.univ.filter fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = 4).card = 1 := by
    decide +kernel
  have hrange : ∀ τ : Equiv.Perm (Fin 4),
      cycleCount4 τ = 1 ∨ cycleCount4 τ = 2 ∨ cycleCount4 τ = 3 ∨ cycleCount4 τ = 4 := by
    decide +kernel
  have hsplit : (∑ τ : Equiv.Perm (Fin 4), D ^ cycleCount4 τ) =
      ∑ k ∈ ({1, 2, 3, 4} : Finset ℕ),
        ∑ τ ∈ Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k), D ^ k := by
    have hdisj : (({1, 2, 3, 4} : Finset ℕ) : Set ℕ).PairwiseDisjoint
        (fun k => Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k)) := by
      intro a _ b _ hab
      exact Finset.disjoint_filter.mpr fun τ _ ha hb => hab (ha.symm.trans hb)
    have hunion : ({1, 2, 3, 4} : Finset ℕ).biUnion
        (fun k => Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k)) = Finset.univ := by
      ext τ
      simp only [Finset.mem_biUnion, Finset.mem_filter, Finset.mem_univ, true_and, iff_true,
        Finset.mem_insert, Finset.mem_singleton]
      rcases hrange τ with h | h | h | h
      · exact ⟨1, Or.inl rfl, h⟩
      · exact ⟨2, Or.inr (Or.inl rfl), h⟩
      · exact ⟨3, Or.inr (Or.inr (Or.inl rfl)), h⟩
      · exact ⟨4, Or.inr (Or.inr (Or.inr rfl)), h⟩
    calc (∑ τ : Equiv.Perm (Fin 4), D ^ cycleCount4 τ)
        = ∑ τ ∈ ({1, 2, 3, 4} : Finset ℕ).biUnion
            (fun k => Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k)),
            D ^ cycleCount4 τ := by rw [hunion]
      _ = ∑ k ∈ ({1, 2, 3, 4} : Finset ℕ),
            ∑ τ ∈ Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k),
            D ^ cycleCount4 τ := Finset.sum_biUnion hdisj
      _ = _ := Finset.sum_congr rfl fun k _ =>
            Finset.sum_congr rfl fun τ hτ => by rw [(Finset.mem_filter.mp hτ).2]
  rw [hsplit]
  simp only [Finset.sum_const, nsmul_eq_mul]
  have hfin : ∑ k ∈ ({1, 2, 3, 4} : Finset ℕ),
      ((Finset.univ.filter (fun τ : Equiv.Perm (Fin 4) => cycleCount4 τ = k)).card : ℂ) * D ^ k =
      6 * D ^ 1 + 11 * D ^ 2 + 6 * D ^ 3 + 1 * D ^ 4 := by
    simp [h1, h2, h3, h4]
    ring
  rw [hfin]
  ring

/-- Rank-1 computational basis projector `|v₀⟩⟨v₀|`. -/
def pureProj {α : Type*} [DecidableEq α] (v₀ : α) : Matrix α α ℂ :=
  Matrix.single v₀ v₀ (1 : ℂ)

lemma hsInner_permOp_tensorPow_pureProj {α : Type*} [Fintype α] [DecidableEq α] {t : ℕ}
    (π : Equiv.Perm (Fin t)) (v₀ : α) :
    hsInner (permOp α π) (tensorPow t (pureProj v₀)) = 1 := by
  rw [hsInner, permOp_conjTranspose, Matrix.trace]
  simp only [Matrix.diag, Matrix.mul_apply]
  dsimp only [permOp, tensorPow, pureProj]
  have hterm : ∀ x : Fin t → α,
      (∑ z : Fin t → α, (if (fun k => x (π⁻¹ k)) = z then (1 : ℂ) else 0) *
        ∏ k : Fin t, Matrix.single v₀ v₀ (1 : ℂ) (z k) (x k)) =
      if x = (fun _ => v₀) then 1 else 0 := by
    intro x
    rw [Finset.sum_eq_single (fun k => x (π⁻¹ k))]
    · simp only [↓reduceIte, one_mul]
      by_cases hx : x = fun _ => v₀
      · subst hx; simp
      · simp only [hx, ↓reduceIte]
        have hex : ∃ k : Fin t, x k ≠ v₀ := by
          by_contra hall; push Not at hall; exact hx (funext hall)
        rcases hex with ⟨k, hk⟩
        exact Finset.prod_eq_zero (Finset.mem_univ k) (by simp [Ne.symm hk])
    · intro z _ hz
      have hne : (fun k => x (π⁻¹ k)) ≠ z := hz.symm
      rw [ite_eq_right_iff.mpr fun h => absurd h hne, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [hterm]
  simp

/-- Exact 2-copy global Haar twirl of `|v₀⟩⟨v₀|^{⊗2}`. -/
theorem twirl2_pure {α : Type*} [Fintype α] [DecidableEq α] (v₀ : α) :
    let D : ℂ := (Fintype.card α : ℂ)
    twirl 2 α (tensorPow 2 (pureProj v₀)) =
      (1 / (D * (D + 1))) • (permOp α 1 + permOp α swap2) := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < Fintype.card α := Fintype.card_pos
  have hD_ne : D ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  have hD1_ne : D + 1 ≠ 0 := by
    have : D + 1 = ((Fintype.card α + 1 : ℕ) : ℂ) := by push_cast; rfl
    rw [this]; exact Nat.cast_ne_zero.mpr (by omega)
  refine eq_of_mem_span_permOp_of_hsInner_eq (twirl_mem_span_permOp 2 _) ?_ ?_
  · exact Submodule.smul_mem _ _ (Submodule.add_mem _ (Submodule.subset_span ⟨1, rfl⟩)
      (Submodule.subset_span ⟨swap2, rfl⟩))
  · intro π
    rw [hsInner_permOp_twirl, hsInner_permOp_tensorPow_pureProj, hsInner_smul_right, hsInner_add_right]
    have hπ : π = 1 ∨ π = swap2 := by
      have : π ∈ ({1, swap2} : Finset (Equiv.Perm (Fin 2))) := by
        rw [← perm_fin2_univ]; exact Finset.mem_univ π
      simpa using this
    rcases hπ with rfl | rfl
    · rw [hsInner, hsInner, permOp_conjTranspose, inv_one, permOp_mul, permOp_mul, one_mul, one_mul,
        permOp_trace_two_one, swap2, permOp_trace_two_swap]
      field_simp [hD_ne, hD1_ne]; ring
    · rw [hsInner, hsInner, permOp_conjTranspose, swap2_inv, permOp_mul, permOp_mul, mul_one,
        swap2_sq, permOp_trace_two_one, swap2, permOp_trace_two_swap]
      field_simp [hD_ne, hD1_ne]; ring

/-- Exact 4-copy global Haar twirl of `|v₀⟩⟨v₀|^{⊗4}`. -/
theorem twirl4_pure {α : Type*} [Fintype α] [DecidableEq α] (v₀ : α) :
    let D : ℂ := (Fintype.card α : ℂ)
    twirl 4 α (tensorPow 4 (pureProj v₀)) =
      (1 / (D * (D + 1) * (D + 2) * (D + 3))) • ∑ σ : Equiv.Perm (Fin 4), permOp α σ := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < Fintype.card α := Fintype.card_pos
  have hden : D * (D + 1) * (D + 2) * (D + 3) ≠ 0 := by
    have h0 : D ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have h1 : D + 1 ≠ 0 := by
      rw [show D + 1 = ((Fintype.card α + 1 : ℕ) : ℂ) by push_cast; rfl]
      exact Nat.cast_ne_zero.mpr (by omega)
    have h2 : D + 2 ≠ 0 := by
      rw [show D + 2 = ((Fintype.card α + 2 : ℕ) : ℂ) by push_cast; rfl]
      exact Nat.cast_ne_zero.mpr (by omega)
    have h3 : D + 3 ≠ 0 := by
      rw [show D + 3 = ((Fintype.card α + 3 : ℕ) : ℂ) by push_cast; rfl]
      exact Nat.cast_ne_zero.mpr (by omega)
    exact mul_ne_zero (mul_ne_zero (mul_ne_zero h0 h1) h2) h3
  refine eq_of_mem_span_permOp_of_hsInner_eq (twirl_mem_span_permOp 4 _) ?_ ?_
  · exact Submodule.smul_mem _ _ (Submodule.sum_mem _ fun σ _ => Submodule.subset_span ⟨σ, rfl⟩)
  · intro π
    rw [hsInner_permOp_twirl, hsInner_permOp_tensorPow_pureProj, hsInner_smul_right, hsInner_sum_right]
    simp_rw [hsInner_permOp_four]
    have hsum : (∑ x : Equiv.Perm (Fin 4), D ^ cycleCount4 (π⁻¹ * x)) =
        D * (D + 1) * (D + 2) * (D + 3) := by
      change (∑ x : Equiv.Perm (Fin 4), D ^ cycleCount4 ((Equiv.mulLeft π⁻¹) x)) = _
      rw [Equiv.sum_comp (Equiv.mulLeft π⁻¹) (fun τ : Equiv.Perm (Fin 4) => D ^ cycleCount4 τ),
        sum_cycleCount4_pow]
    change 1 = (1 / (D * (D + 1) * (D + 2) * (D + 3))) *
      ∑ x : Equiv.Perm (Fin 4), D ^ cycleCount4 (π⁻¹ * x)
    rw [hsum, one_div, inv_mul_cancel₀ hden]

/-- Global Haar 2-copy overlap bound: for unit vectors `η₁, η₂` and traceless Hermitian unitary `Q`. -/
theorem haar_overlap_bound_global {α : Type*} [Fintype α] [DecidableEq α]
    (hD : 2 ≤ Fintype.card α) (Q : Matrix α α ℂ) (hQh : Qᴴ = Q)
    (htr : Matrix.trace Q = 0) (hsq : Q * Q = 1)
    (η₁ η₂ : α → ℂ) (hη₁ : ∑ x, ‖η₁ x‖ ^ 2 = 1) (hη₂ : ∑ x, ‖η₂ x‖ ^ 2 = 1) :
    (∫ U : UnitaryGroup α,
        ‖dotProduct (star η₁) ((U.valᴴ * Q * U.val).mulVec η₂)‖ ^ 2
        ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
      2 / (Fintype.card α : ℝ) := by
  let M : Matrix (Fin 2 → α) (Fin 2 → α) ℂ :=
    fun x y => η₁ (x 0) * star (η₁ (y 1)) * η₂ (x 1) * star (η₂ (y 0))
  have hpt : ∀ U : UnitaryGroup α,
      ((‖dotProduct (star η₁) ((U.valᴴ * Q * U.val).mulVec η₂)‖ ^ 2 : ℝ) : ℂ) =
        hsInner Mᴴ ((tensorPow 2 U.val)ᴴ * tensorPow 2 Q * tensorPow 2 U.val) := by
    intro U
    let A : Matrix α α ℂ := U.valᴴ * Q * U.val
    have hAh : Aᴴ = A := by
      dsimp only [A]
      rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, hQh,
        Matrix.mul_assoc]
    have hT : (tensorPow 2 U.val)ᴴ * tensorPow 2 Q * tensorPow 2 U.val = tensorPow 2 A := by
      rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
    rw [hT, hsInner, Matrix.conjTranspose_conjTranspose, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [M, tensorPow]
    let e : (Fin 2 → α) ≃ α × α :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by ext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm]
    simp_rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hterm : ∀ a b c d : α,
        η₁ (e.symm (a, b) 0) * star (η₁ (e.symm (c, d) 1)) *
          η₂ (e.symm (a, b) 1) * star (η₂ (e.symm (c, d) 0)) *
          (∏ k : Fin 2, A (e.symm (c, d) k) (e.symm (a, b) k)) =
        (star (η₂ c) * A c a * η₁ a) * (star (η₁ d) * A d b * η₂ b) := by
      intro a b c d
      rw [Fin.prod_univ_two]
      change η₁ a * star (η₁ d) * η₂ b * star (η₂ c) * (A c a * A d b) = _
      ring
    simp_rw [hterm]
    have hsum_fac : (∑ a : α, ∑ b : α, ∑ c : α, ∑ d : α,
          (star (η₂ c) * A c a * η₁ a) * (star (η₁ d) * A d b * η₂ b)) =
        (∑ c : α, ∑ a : α, star (η₂ c) * A c a * η₁ a) *
        (∑ d : α, ∑ b : α, star (η₁ d) * A d b * η₂ b) := by
      calc (∑ a, ∑ b, ∑ c, ∑ d, (star (η₂ c) * A c a * η₁ a) * (star (η₁ d) * A d b * η₂ b))
          = ∑ a, ∑ b, ∑ c, (star (η₂ c) * A c a * η₁ a) * ∑ d, star (η₁ d) * A d b * η₂ b := by
            refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
              Finset.sum_congr rfl fun c _ => (Finset.mul_sum _ _ _).symm
        _ = ∑ a, ∑ b, (∑ c, star (η₂ c) * A c a * η₁ a) * (∑ d, star (η₁ d) * A d b * η₂ b) := by
            refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
              (Finset.sum_mul _ _ _).symm
        _ = ∑ a, (∑ c, star (η₂ c) * A c a * η₁ a) * (∑ b, ∑ d, star (η₁ d) * A d b * η₂ b) := by
            refine Finset.sum_congr rfl fun a _ => (Finset.mul_sum _ _ _).symm
        _ = (∑ a, ∑ c, star (η₂ c) * A c a * η₁ a) * (∑ b, ∑ d, star (η₁ d) * A d b * η₂ b) :=
            (Finset.sum_mul _ _ _).symm
        _ = (∑ c, ∑ a, star (η₂ c) * A c a * η₁ a) * (∑ d, ∑ b, star (η₁ d) * A d b * η₂ b) := by
            congr 1 <;> exact Finset.sum_comm
    rw [hsum_fac]
    have hright : (∑ d : α, ∑ b : α, star (η₁ d) * A d b * η₂ b) =
        dotProduct (star η₁) (A.mulVec η₂) := by
      simp [dotProduct, Matrix.mulVec, Finset.mul_sum, mul_assoc]
    have hleft : (∑ c : α, ∑ a : α, star (η₂ c) * A c a * η₁ a) =
        star (dotProduct (star η₁) (A.mulVec η₂)) := by
      rw [← hright, Finset.sum_comm, Complex.star_def, map_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [map_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      simp only [← Complex.star_def, star_mul', star_star]
      have hAc : star (A a c) = A c a := congrFun (congrFun hAh c) a
      rw [hAc]; ring
    rw [hleft, hright, Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  have hint_eq : ((∫ U : UnitaryGroup α,
        ‖dotProduct (star η₁) ((U.valᴴ * Q * U.val).mulVec η₂)‖ ^ 2
        ∂(haarUnitary α : Measure (UnitaryGroup α)) : ℝ) : ℂ) =
      hsInner Mᴴ (twirl 2 α (tensorPow 2 Q)) := by
    rw [ofReal_integral]
    simp_rw [hpt]
    exact (hsInner_eq_integral_twirl 2 Mᴴ (tensorPow 2 Q)).symm
  rw [twirl2_traceless_herm_unitary hD Q htr hsq, hsInner_add_right, hsInner_smul_right,
    hsInner_smul_right] at hint_eq
  have hM1 : (hsInner Mᴴ (permOp α 1)).re = ‖dotProduct (star η₁) η₂‖ ^ 2 := by
    rw [hsInner, Matrix.conjTranspose_conjTranspose, permOp_one, Matrix.mul_one, Matrix.trace]
    simp only [Matrix.diag]
    dsimp only [M]
    let e : (Fin 2 → α) ≃ α × α :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by ext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hfac : (∑ a : α, ∑ b : α,
          η₁ (e.symm (a, b) 0) * star (η₁ (e.symm (a, b) 1)) *
            η₂ (e.symm (a, b) 1) * star (η₂ (e.symm (a, b) 0))) =
        star (dotProduct (star η₁) η₂) * dotProduct (star η₁) η₂ := by
      have h1 : ∀ a b : α,
          η₁ (e.symm (a, b) 0) * star (η₁ (e.symm (a, b) 1)) *
            η₂ (e.symm (a, b) 1) * star (η₂ (e.symm (a, b) 0)) =
          (η₁ a * star (η₂ a)) * (star (η₁ b) * η₂ b) := fun a b => by
        change η₁ a * star (η₁ b) * η₂ b * star (η₂ a) = _; ring
      simp_rw [h1, ← Finset.mul_sum, ← Finset.sum_mul]
      congr 1
      simp [dotProduct, star_mul', mul_comm]
    rw [hfac, Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq,
      Complex.ofReal_re]
  have hMs : hsInner Mᴴ (permOp α swap2) = 1 := by
    rw [hsInner, Matrix.conjTranspose_conjTranspose, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [M, permOp]
    have hterm : ∀ x : Fin 2 → α,
        (∑ z : Fin 2 → α, η₁ (x 0) * star (η₁ (z 1)) * η₂ (x 1) * star (η₂ (z 0)) *
          if (fun k => z (swap2 k)) = x then (1 : ℂ) else 0) =
        (η₁ (x 0) * star (η₁ (x 0))) * (η₂ (x 1) * star (η₂ (x 1))) := by
      intro x
      rw [Finset.sum_eq_single (fun k => x (swap2 k))]
      · have hsw : (fun k => x (swap2 (swap2 k))) = x := by funext k; simp [swap2]
        simp only [hsw, ↓reduceIte, mul_one]
        change η₁ (x 0) * star (η₁ (x 0)) * η₂ (x 1) * star (η₂ (x 1)) = _
        ring
      · intro z _ hz
        have hne : (fun k => z (swap2 k)) ≠ x := fun h => hz (by funext k; rw [← h]; simp [swap2])
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hterm]
    let e : (Fin 2 → α) ≃ α × α :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by ext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have h1 : ∀ a b : α,
        (η₁ (e.symm (a, b) 0) * star (η₁ (e.symm (a, b) 0))) *
          (η₂ (e.symm (a, b) 1) * star (η₂ (e.symm (a, b) 1))) =
        ((‖η₁ a‖ ^ 2 : ℝ) : ℂ) * ((‖η₂ b‖ ^ 2 : ℝ) : ℂ) := by
      intro a b
      change (η₁ a * star (η₁ a)) * (η₂ b * star (η₂ b)) = _
      rw [Complex.star_def, Complex.mul_conj, Complex.mul_conj, Complex.normSq_eq_norm_sq,
        Complex.normSq_eq_norm_sq]
    simp_rw [h1, ← Finset.mul_sum, ← Finset.sum_mul]
    have hs1 : (∑ a : α, ((‖η₁ a‖ ^ 2 : ℝ) : ℂ)) = 1 := by
      rw [← Complex.ofReal_sum, hη₁, Complex.ofReal_one]
    have hs2 : (∑ b : α, ((‖η₂ b‖ ^ 2 : ℝ) : ℂ)) = 1 := by
      rw [← Complex.ofReal_sum, hη₂, Complex.ofReal_one]
    rw [hs1, hs2, mul_one]
  have hre := congrArg Complex.re hint_eq
  rw [Complex.ofReal_re, Complex.add_re, hMs, mul_one] at hre
  let Dr : ℝ := (Fintype.card α : ℝ)
  have hDr2 : (2 : ℝ) ≤ Dr := Nat.ofNat_le_cast.mpr hD
  have hre1 : ((-1 / ((Fintype.card α : ℂ) ^ 2 - 1)) * hsInner Mᴴ (permOp α 1)).re =
      (-1 / (Dr ^ 2 - 1)) * ‖dotProduct (star η₁) η₂‖ ^ 2 := by
    have hcast : (-1 / ((Fintype.card α : ℂ) ^ 2 - 1)) = ((-1 / (Dr ^ 2 - 1) : ℝ) : ℂ) := by
      push_cast [Dr]; rfl
    rw [hcast, Complex.re_ofReal_mul, hM1]
  have hre2 : ((Fintype.card α : ℂ) / ((Fintype.card α : ℂ) ^ 2 - 1)).re = Dr / (Dr ^ 2 - 1) := by
    have hcast : (Fintype.card α : ℂ) / ((Fintype.card α : ℂ) ^ 2 - 1) =
        ((Dr / (Dr ^ 2 - 1) : ℝ) : ℂ) := by
      push_cast [Dr]; rfl
    rw [hcast, Complex.ofReal_re]
  rw [hre1, hre2] at hre
  rw [hre]
  have hden_pos : 0 < Dr ^ 2 - 1 := by nlinarith
  have hterm1 : (-1 / (Dr ^ 2 - 1)) * ‖dotProduct (star η₁) η₂‖ ^ 2 ≤ 0 := by
    have hneg : -1 / (Dr ^ 2 - 1) ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by norm_num) hden_pos.le
    exact mul_nonpos_of_nonpos_of_nonneg hneg (sq_nonneg _)
  have hterm2 : Dr / (Dr ^ 2 - 1) ≤ 2 / Dr := by
    rw [div_le_div_iff₀ hden_pos (by linarith)]
    nlinarith
  linarith

/-- Forward conjugation version of `twirl`: by `U ↦ U⁻¹` invariance of Haar measure,
`∫ U, U^⊗t X (U^⊗t)ᴴ dU = twirl t α X`. -/
lemma twirl_eq_integral_forward {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) (x y : Fin t → α) :
    twirl t α X x y =
      ∫ U : UnitaryGroup α, (tensorPow t U.val * X * (tensorPow t U.val)ᴴ) x y
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
  dsimp only [twirl]
  rw [← integral_inv_eq_self (fun U : UnitaryGroup α =>
    ((tensorPow t U.val)ᴴ * X * tensorPow t U.val) x y)
    (haarUnitary α : Measure (UnitaryGroup α))]
  refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
  dsimp only
  have hUinv : (U⁻¹).val = U.valᴴ := rfl
  have hmat : (tensorPow t (U⁻¹).val)ᴴ * X * tensorPow t (U⁻¹).val =
      tensorPow t U.val * X * (tensorPow t U.val)ᴴ := by
    rw [hUinv, ← tensorPow_conjTranspose, Matrix.conjTranspose_conjTranspose]
  rw [hmat]

lemma hsInner_twirl_forward {α : Type*} [Fintype α] [DecidableEq α] (t : ℕ)
    (A X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner A (twirl t α X) =
      ∫ U : UnitaryGroup α, hsInner A (tensorPow t U.val * X * (tensorPow t U.val)ᴴ)
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
  rw [hsInner_eq_integral_twirl]
  rw [← integral_inv_eq_self (fun U : UnitaryGroup α =>
    hsInner A ((tensorPow t U.val)ᴴ * X * tensorPow t U.val))
    (haarUnitary α : Measure (UnitaryGroup α))]
  refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
  dsimp only
  have hUinv : (U⁻¹).val = U.valᴴ := rfl
  rw [hUinv, ← tensorPow_conjTranspose, Matrix.conjTranspose_conjTranspose]

lemma forward_pureProj_entry {α : Type*} [Fintype α] [DecidableEq α]
    (U : Matrix α α ℂ) (v₀ x y : α) :
    (U * pureProj v₀ * Uᴴ) x y = U x v₀ * star (U y v₀) := by
  simp only [Matrix.mul_apply]
  rw [Finset.sum_eq_single v₀]
  · rw [Finset.sum_eq_single v₀]
    · simp [pureProj, Matrix.conjTranspose_apply]
    · intro z _ hz
      have h0 : pureProj v₀ z v₀ = 0 := by simp [pureProj, Ne.symm hz]
      rw [h0, mul_zero]
    · intro h; exact absurd (Finset.mem_univ v₀) h
  · intro z _ hz
    have hsum0 : (∑ w : α, U x w * pureProj v₀ w z) = 0 :=
      Finset.sum_eq_zero fun w _ => by
        have h0 : pureProj v₀ w z = 0 := by simp [pureProj, Ne.symm hz]
        rw [h0, mul_zero]
    rw [hsum0, zero_mul]
  · intro h; exact absurd (Finset.mem_univ v₀) h

lemma continuous_norm_entry_pow {α : Type*} [Fintype α] [DecidableEq α]
    (A : Matrix α α ℂ) (x v₀ : α) (k : ℕ) :
    Continuous (fun U : UnitaryGroup α => ‖(A * U.val) x v₀‖ ^ k) := by
  have hM : Continuous (fun U : UnitaryGroup α => A * U.val) :=
    continuous_const.mul continuous_subtype_val
  exact (((continuous_apply v₀).comp ((continuous_apply x).comp hM)).norm).pow k

lemma continuous_unitary_norm_entry_pow {α : Type*} [Fintype α] [DecidableEq α]
    (x v₀ : α) (k : ℕ) :
    Continuous (fun U : UnitaryGroup α => ‖U.val x v₀‖ ^ k) :=
  (((continuous_apply v₀).comp
    ((continuous_apply x).comp
      (continuous_subtype_val : Continuous (fun U : UnitaryGroup α => U.val)))).norm).pow k

/-- Global Haar diagonal collision excess mean `E[Y_{0,0}] = (D - 1) / (D + 1)`. -/
theorem haar_diag_mean {α : Type*} [Fintype α] [DecidableEq α] (v₀ : α) :
    let D : ℝ := (Fintype.card α : ℝ)
    (∫ U : UnitaryGroup α, (D * ∑ x : α, ‖U.val x v₀‖ ^ 4 - 1)
      ∂(haarUnitary α : Measure (UnitaryGroup α))) = (D - 1) / (D + 1) := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < D := Nat.cast_pos.mpr Fintype.card_pos
  have hpt : ∀ x : α,
      (∫ U : UnitaryGroup α, (‖U.val x v₀‖ ^ 4 : ℝ)
        ∂(haarUnitary α : Measure (UnitaryGroup α))) = 2 / (D * (D + 1)) := by
    intro x
    let fx : Fin 2 → α := fun _ => x
    have hval : ∀ U : UnitaryGroup α,
        ((‖U.val x v₀‖ ^ 4 : ℝ) : ℂ) =
          (tensorPow 2 U.val * tensorPow 2 (pureProj v₀) * (tensorPow 2 U.val)ᴴ) fx fx := by
      intro U
      have h1 : tensorPow 2 U.val * tensorPow 2 (pureProj v₀) * (tensorPow 2 U.val)ᴴ =
          tensorPow 2 (U.val * pureProj v₀ * U.valᴴ) := by
        rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
      rw [h1]
      simp only [tensorPow, Fin.prod_univ_two, fx, forward_pureProj_entry]
      have hnorm : U.val x v₀ * star (U.val x v₀) = ((‖U.val x v₀‖ ^ 2 : ℝ) : ℂ) := by
        rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      rw [hnorm]
      push_cast; ring
    have hc : ((∫ U : UnitaryGroup α, (‖U.val x v₀‖ ^ 4 : ℝ)
          ∂(haarUnitary α : Measure (UnitaryGroup α)) : ℝ) : ℂ) =
        twirl 2 α (tensorPow 2 (pureProj v₀)) fx fx := by
      rw [ofReal_integral]
      simp_rw [hval]
      exact (twirl_eq_integral_forward 2 (tensorPow 2 (pureProj v₀)) fx fx).symm
    rw [twirl2_pure v₀] at hc
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, permOp, fx, ↓reduceIte] at hc
    have hre := congrArg Complex.re hc
    have hcast : ((1 / ((Fintype.card α : ℂ) * ((Fintype.card α : ℂ) + 1))) * (1 + 1)) =
        ((2 / (D * (D + 1)) : ℝ) : ℂ) := by
      push_cast [D]; ring
    rw [hcast, Complex.ofReal_re, Complex.ofReal_re] at hre
    exact hre
  have hint_sum : ∀ x : α, Integrable (fun U : UnitaryGroup α => ‖U.val x v₀‖ ^ 4)
      (haarUnitary α : Measure (UnitaryGroup α)) := fun x =>
    (continuous_unitary_norm_entry_pow x v₀ 4).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  have hint_all : Integrable (fun U : UnitaryGroup α => D * ∑ x : α, ‖U.val x v₀‖ ^ 4)
      (haarUnitary α : Measure (UnitaryGroup α)) :=
    (integrable_finsetSum _ fun x _ => hint_sum x).const_mul D
  rw [integral_sub hint_all (integrable_const 1),
    integral_const_mul, integral_finsetSum _ fun x _ => hint_sum x]
  simp_rw [hpt]
  simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, integral_const, probReal_univ,
    one_smul]
  have hDne : D ≠ 0 := hDpos.ne'
  have hD1ne : D + 1 ≠ 0 := by linarith
  field_simp [hDne, hD1ne]
  ring

/-- Global Haar diagonal collision excess variance bound `Var(Y_{0,0}) ≤ 4 / D`. -/
theorem haar_diag_second_moment {α : Type*} [Fintype α] [DecidableEq α] (v₀ : α) :
    let D : ℝ := (Fintype.card α : ℝ)
    (∫ U : UnitaryGroup α, ((D * ∑ x : α, ‖U.val x v₀‖ ^ 4 - 1) - (D - 1) / (D + 1)) ^ 2
      ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤ 4 / D := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < D := Nat.cast_pos.mpr Fintype.card_pos
  have hD1pos : 0 < D + 1 := by linarith
  have hD2pos : 0 < D + 2 := by linarith
  have hD3pos : 0 < D + 3 := by linarith
  let Z : UnitaryGroup α → ℝ := fun U => D * ∑ x : α, ‖U.val x v₀‖ ^ 4
  have hZcont : Continuous Z :=
    continuous_const.mul (continuous_finsetSum _ fun x _ => continuous_unitary_norm_entry_pow x v₀ 4)
  have hZint : Integrable Z (haarUnitary α : Measure (UnitaryGroup α)) :=
    hZcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hZ2int : Integrable (fun U => Z U ^ 2) (haarUnitary α : Measure (UnitaryGroup α)) :=
    (hZcont.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hEZ : (∫ U, Z U ∂(haarUnitary α : Measure (UnitaryGroup α))) = 2 * D / (D + 1) := by
    have hm : (∫ U : UnitaryGroup α, (Z U - 1) ∂(haarUnitary α : Measure (UnitaryGroup α))) =
        (D - 1) / (D + 1) := haar_diag_mean v₀
    rw [integral_sub hZint (integrable_const 1), integral_const, probReal_univ, one_smul] at hm
    have hD1ne : D + 1 ≠ 0 := hD1pos.ne'
    have h1 : (∫ U, Z U ∂(haarUnitary α : Measure (UnitaryGroup α))) = (D - 1) / (D + 1) + 1 := by
      linarith
    rw [h1]; field_simp [hD1ne]; ring
  have hcard4 : (Finset.univ.filter fun σ : Equiv.Perm (Fin 4) =>
      (σ 0 = 0 ∨ σ 0 = 1) ∧ (σ 1 = 0 ∨ σ 1 = 1) ∧ (σ 2 = 2 ∨ σ 2 = 3) ∧ (σ 3 = 2 ∨ σ 3 = 3)).card = 4 := by
    decide +kernel
  have hpair : ∀ x y : α,
      (∫ U : UnitaryGroup α, (‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4 : ℝ)
        ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      (if x = y then 24 else 4) / (D * (D + 1) * (D + 2) * (D + 3)) := by
    intro x y
    let fxy : Fin 4 → α := fun k => if k.val < 2 then x else y
    have hval : ∀ U : UnitaryGroup α,
        ((‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4 : ℝ) : ℂ) =
          (tensorPow 4 U.val * tensorPow 4 (pureProj v₀) * (tensorPow 4 U.val)ᴴ) fxy fxy := by
      intro U
      have h1 : tensorPow 4 U.val * tensorPow 4 (pureProj v₀) * (tensorPow 4 U.val)ᴴ =
          tensorPow 4 (U.val * pureProj v₀ * U.valᴴ) := by
        rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
      rw [h1]
      simp only [tensorPow, Fin.prod_univ_four, fxy, forward_pureProj_entry]
      have hnx : U.val x v₀ * star (U.val x v₀) = ((‖U.val x v₀‖ ^ 2 : ℝ) : ℂ) := by
        rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      have hny : U.val y v₀ * star (U.val y v₀) = ((‖U.val y v₀‖ ^ 2 : ℝ) : ℂ) := by
        rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
      simp only [Fin.isValue, Fin.val_zero, Fin.val_one, Fin.val_two, show (3 : Fin 4).val = 3 from rfl,
        show (0 : ℕ) < 2 by omega, show (1 : ℕ) < 2 by omega, show ¬(2 : ℕ) < 2 by omega,
        show ¬(3 : ℕ) < 2 by omega, ↓reduceIte, hnx, hny]
      push_cast; ring
    have hc : ((∫ U : UnitaryGroup α, (‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4 : ℝ)
          ∂(haarUnitary α : Measure (UnitaryGroup α)) : ℝ) : ℂ) =
        twirl 4 α (tensorPow 4 (pureProj v₀)) fxy fxy := by
      rw [ofReal_integral]
      simp_rw [hval]
      exact (twirl_eq_integral_forward 4 (tensorPow 4 (pureProj v₀)) fxy fxy).symm
    rw [twirl4_pure v₀] at hc
    simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, permOp] at hc
    have hsum_perm : (∑ σ : Equiv.Perm (Fin 4), if (fun k => fxy (σ k)) = fxy then (1 : ℂ) else 0) =
        if x = y then 24 else 4 := by
      by_cases hxy : x = y
      · subst hxy
        simp only [↓reduceIte]
        have hall : ∀ σ : Equiv.Perm (Fin 4), (fun k => fxy (σ k)) = fxy := fun σ => by
          funext k; simp [fxy]
        simp_rw [hall]
        simp [Fintype.card_perm]
        norm_num
      · simp only [hxy, ↓reduceIte]
        have hlt_iff : ∀ a : Fin 4, a.val < 2 ↔ (a = 0 ∨ a = 1) := by decide
        have hge_iff : ∀ a : Fin 4, ¬ a.val < 2 ↔ (a = 2 ∨ a = 3) := by decide
        have hiff : ∀ σ : Equiv.Perm (Fin 4),
            ((fun k => fxy (σ k)) = fxy) ↔
            ((σ 0 = 0 ∨ σ 0 = 1) ∧ (σ 1 = 0 ∨ σ 1 = 1) ∧
              (σ 2 = 2 ∨ σ 2 = 3) ∧ (σ 3 = 2 ∨ σ 3 = 3)) := by
          intro σ
          constructor
          · intro h
            have h0 := congrFun h 0
            have h1 := congrFun h 1
            have h2 := congrFun h 2
            have h3 := congrFun h 3
            simp only [fxy, Fin.isValue, Fin.val_zero, Fin.val_one, Fin.val_two,
              show (3 : Fin 4).val = 3 from rfl, show (0 : ℕ) < 2 by omega,
              show (1 : ℕ) < 2 by omega, show ¬(2 : ℕ) < 2 by omega,
              show ¬(3 : ℕ) < 2 by omega, ↓reduceIte] at h0 h1 h2 h3
            refine ⟨(hlt_iff (σ 0)).mp (by by_contra hn; simp [hn] at h0; exact hxy h0.symm),
              (hlt_iff (σ 1)).mp (by by_contra hn; simp [hn] at h1; exact hxy h1.symm),
              (hge_iff (σ 2)).mp (by intro hn; simp [hn] at h2; exact hxy h2),
              (hge_iff (σ 3)).mp (by intro hn; simp [hn] at h3; exact hxy h3)⟩
          · rintro ⟨h0, h1, h2, h3⟩
            funext k; fin_cases k
            · rcases h0 with h | h <;> simp [fxy, h]
            · rcases h1 with h | h <;> simp [fxy, h]
            · rcases h2 with h | h <;> simp [fxy, h]
            · rcases h3 with h | h <;> simp [fxy, h]
        have hsum_filt : (∑ σ : Equiv.Perm (Fin 4),
              if (fun k => fxy (σ k)) = fxy then (1 : ℂ) else 0) =
            ((Finset.univ.filter fun σ : Equiv.Perm (Fin 4) =>
              (σ 0 = 0 ∨ σ 0 = 1) ∧ (σ 1 = 0 ∨ σ 1 = 1) ∧
              (σ 2 = 2 ∨ σ 2 = 3) ∧ (σ 3 = 2 ∨ σ 3 = 3)).card : ℂ) := by
          rw [Finset.card_filter, Nat.cast_sum]
          refine Finset.sum_congr rfl fun σ _ => ?_
          by_cases hs : (fun k => fxy (σ k)) = fxy
          · simp [hs, (hiff σ).mp hs]
          · simp [hs, show ¬ ((σ 0 = 0 ∨ σ 0 = 1) ∧ (σ 1 = 0 ∨ σ 1 = 1) ∧
              (σ 2 = 2 ∨ σ 2 = 3) ∧ (σ 3 = 2 ∨ σ 3 = 3)) from fun h => hs ((hiff σ).mpr h)]
        rw [hsum_filt, hcard4]
        norm_num
    rw [hsum_perm] at hc
    have hre := congrArg Complex.re hc
    have hcast : (1 / ((Fintype.card α : ℂ) * ((Fintype.card α : ℂ) + 1) *
          ((Fintype.card α : ℂ) + 2) * ((Fintype.card α : ℂ) + 3))) *
        (if x = y then (24 : ℂ) else 4) =
        (((if x = y then (24 : ℝ) else 4) / (D * (D + 1) * (D + 2) * (D + 3)) : ℝ) : ℂ) := by
      split_ifs <;> push_cast [D] <;> ring
    rw [hcast, Complex.ofReal_re, Complex.ofReal_re] at hre
    exact hre
  have hEZ2 : (∫ U, Z U ^ 2 ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      4 * D ^ 2 * (D + 5) / ((D + 1) * (D + 2) * (D + 3)) := by
    have hexp : ∀ U : UnitaryGroup α, Z U ^ 2 =
        D ^ 2 * ∑ x : α, ∑ y : α, ‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4 := by
      intro U
      dsimp only [Z]
      rw [mul_pow]
      congr 1
      rw [sq, Finset.sum_mul]
      refine Finset.sum_congr rfl fun x _ => Finset.mul_sum _ _ _
    simp_rw [hexp]
    have hint_xy : ∀ x y : α, Integrable (fun U : UnitaryGroup α => ‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4)
        (haarUnitary α : Measure (UnitaryGroup α)) := fun x y =>
      ((continuous_unitary_norm_entry_pow x v₀ 4).mul
        (continuous_unitary_norm_entry_pow y v₀ 4)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
    rw [integral_const_mul, integral_finsetSum _ fun x _ => integrable_finsetSum _ fun y _ => hint_xy x y]
    have hinner : ∀ x : α, (∫ U, ∑ y : α, ‖U.val x v₀‖ ^ 4 * ‖U.val y v₀‖ ^ 4
        ∂(haarUnitary α : Measure (UnitaryGroup α))) =
        (4 * D + 20) / (D * (D + 1) * (D + 2) * (D + 3)) := by
      intro x
      rw [integral_finsetSum _ fun y _ => hint_xy x y]
      simp_rw [hpair]
      rw [← Finset.sum_div]
      congr 1
      have hsplit : (∑ y : α, if x = y then (24 : ℝ) else 4) =
          (∑ y : α, (4 : ℝ)) + (∑ y : α, if x = y then (20 : ℝ) else 0) := by
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun y _ => by split_ifs <;> ring
      rw [hsplit, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, Finset.sum_ite_eq,
        ite_eq_left_iff.mpr fun h => absurd (Finset.mem_univ x) h]
      dsimp only [D]; ring
    simp_rw [hinner]
    rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    have hDne : D ≠ 0 := hDpos.ne'
    have hD1ne : D + 1 ≠ 0 := hD1pos.ne'
    have hD2ne : D + 2 ≠ 0 := hD2pos.ne'
    have hD3ne : D + 3 ≠ 0 := hD3pos.ne'
    change D ^ 2 * (D * ((4 * D + 20) / (D * (D + 1) * (D + 2) * (D + 3)))) = _
    field_simp [hDne, hD1ne, hD2ne, hD3ne]
    ring
  have hrewrite : ∀ U : UnitaryGroup α,
      ((D * ∑ x : α, ‖U.val x v₀‖ ^ 4 - 1) - (D - 1) / (D + 1)) ^ 2 =
      Z U ^ 2 - (4 * D / (D + 1)) * Z U + (2 * D / (D + 1)) ^ 2 := by
    intro U
    have hD1ne : D + 1 ≠ 0 := hD1pos.ne'
    have hsub : (Z U - 1) - (D - 1) / (D + 1) = Z U - 2 * D / (D + 1) := by
      field_simp [hD1ne]; ring
    change ((Z U - 1) - (D - 1) / (D + 1)) ^ 2 = _
    rw [hsub]; ring
  simp_rw [hrewrite]
  have hsub_int : Integrable (fun U : UnitaryGroup α => Z U ^ 2 - (4 * D / (D + 1)) * Z U)
      (haarUnitary α : Measure (UnitaryGroup α)) :=
    hZ2int.sub (hZint.const_mul _)
  rw [integral_add hsub_int (integrable_const _),
    integral_sub hZ2int (hZint.const_mul _), integral_const_mul, integral_const, probReal_univ,
    one_smul, hEZ2, hEZ]
  have hden : 0 < (D + 1) ^ 2 * (D + 2) * (D + 3) := by positivity
  have hdiff : 4 * D ^ 2 * (D + 5) / ((D + 1) * (D + 2) * (D + 3)) -
      4 * D / (D + 1) * (2 * D / (D + 1)) + (2 * D / (D + 1)) ^ 2 =
      4 * D ^ 2 * (D - 1) / ((D + 1) ^ 2 * (D + 2) * (D + 3)) := by
    have hD1ne : D + 1 ≠ 0 := hD1pos.ne'
    have hD2ne : D + 2 ≠ 0 := hD2pos.ne'
    have hD3ne : D + 3 ≠ 0 := hD3pos.ne'
    field_simp [hD1ne, hD2ne, hD3ne]; ring
  rw [hdiff, div_le_div_iff₀ hden hDpos]
  nlinarith

/-- Helper: exact first moment `E_U[D ∑_x |(A U)_{x,v₀}|^2 |U_{x,v₀}|^2] = (D + s) / (D + 1)`. -/
private lemma haar_offdiag_mean {α : Type*} [Fintype α] [DecidableEq α]
    (v₀ : α) (A : UnitaryGroup α) :
    let D : ℝ := (Fintype.card α : ℝ)
    (∫ U : UnitaryGroup α, (D * ∑ x : α, ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2)
      ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      (D + ∑ x : α, ‖A.val x x‖ ^ 2) / (D + 1) := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < D := Nat.cast_pos.mpr Fintype.card_pos
  have hA_unit1 : A.val * A.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp A.prop
  have hArow : ∀ x : α, ∑ j : α, ‖A.val x j‖ ^ 2 = 1 := by
    intro x
    have hAA : (A.val * A.valᴴ) x x = 1 := by rw [hA_unit1]; simp
    have hre := congrArg Complex.re hAA
    rw [Matrix.mul_apply, Complex.re_sum, Complex.one_re] at hre
    rw [← hre]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.conjTranspose_apply]
    rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
  have hterm_x : ∀ x : α,
      (∫ U : UnitaryGroup α, (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 : ℝ)
        ∂(haarUnitary α : Measure (UnitaryGroup α))) = (1 + ‖A.val x x‖ ^ 2) / (D * (D + 1)) := by
    intro x
    let w0 : α → ℂ := fun i => star (A.val x i)
    let w1 : α → ℂ := fun i => if i = x then 1 else 0
    let Mx : Matrix (Fin 2 → α) (Fin 2 → α) ℂ :=
      fun u v => (w0 (u 0) * star (w0 (v 0))) * (w1 (u 1) * star (w1 (v 1)))
    have hMxH : Mxᴴ = Mx := by
      ext u v
      rw [Matrix.conjTranspose_apply]
      dsimp only [Mx]
      simp only [star_mul', star_star]
      ring
    have hpt : ∀ U : UnitaryGroup α,
        ((‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 : ℝ) : ℂ) =
          hsInner Mx (tensorPow 2 U.val * tensorPow 2 (pureProj v₀) * (tensorPow 2 U.val)ᴴ) := by
      intro U
      have hT : tensorPow 2 U.val * tensorPow 2 (pureProj v₀) * (tensorPow 2 U.val)ᴴ =
          tensorPow 2 (U.val * pureProj v₀ * U.valᴴ) := by
        rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
      rw [hT, hsInner, hMxH, Matrix.trace]
      simp only [Matrix.diag, Matrix.mul_apply]
      dsimp only [Mx, tensorPow]
      let e : (Fin 2 → α) ≃ α × α :=
        { toFun := fun f => (f 0, f 1)
          invFun := fun p k => if k = 0 then p.1 else p.2
          left_inv := fun f => by ext k; fin_cases k <;> rfl
          right_inv := fun _ => rfl }
      rw [← Equiv.sum_comp e.symm]
      simp_rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
      have hf : ∀ a b c d : α,
          w0 (e.symm (a, b) 0) * star (w0 (e.symm (c, d) 0)) *
            (w1 (e.symm (a, b) 1) * star (w1 (e.symm (c, d) 1))) *
            (∏ k : Fin 2, (U.val * pureProj v₀ * U.valᴴ) (e.symm (c, d) k) (e.symm (a, b) k)) =
          (star (w0 c) * U.val c v₀) * (w0 a * star (U.val a v₀)) *
            ((star (w1 d) * U.val d v₀) * (w1 b * star (U.val b v₀))) := by
        intro a b c d
        rw [Fin.prod_univ_two]
        change w0 a * star (w0 c) * (w1 b * star (w1 d)) *
          ((U.val * pureProj v₀ * U.valᴴ) c a * (U.val * pureProj v₀ * U.valᴴ) d b) = _
        rw [forward_pureProj_entry, forward_pureProj_entry]; ring
      simp_rw [hf]
      have hfac4 : (∑ a : α, ∑ b : α, ∑ c : α, ∑ d : α,
            (star (w0 c) * U.val c v₀) * (w0 a * star (U.val a v₀)) *
              ((star (w1 d) * U.val d v₀) * (w1 b * star (U.val b v₀)))) =
          ((∑ c : α, star (w0 c) * U.val c v₀) * (∑ a : α, w0 a * star (U.val a v₀))) *
          ((∑ d : α, star (w1 d) * U.val d v₀) * (∑ b : α, w1 b * star (U.val b v₀))) := by
        let f : α → ℂ := fun c => star (w0 c) * U.val c v₀
        let g : α → ℂ := fun a => w0 a * star (U.val a v₀)
        let h : α → ℂ := fun d => star (w1 d) * U.val d v₀
        let k : α → ℂ := fun b => w1 b * star (U.val b v₀)
        change (∑ a, ∑ b, ∑ c, ∑ d, (f c * g a) * (h d * k b)) =
          ((∑ c, f c) * (∑ a, g a)) * ((∑ d, h d) * (∑ b, k b))
        calc (∑ a, ∑ b, ∑ c, ∑ d, (f c * g a) * (h d * k b))
            = ∑ a, ∑ b, ∑ c, (f c * g a) * ((∑ d, h d) * k b) := by
              refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
                Finset.sum_congr rfl fun c _ => ?_
              rw [← Finset.mul_sum, ← Finset.sum_mul]
          _ = ∑ a, ∑ b, ((∑ c, f c) * g a) * ((∑ d, h d) * k b) := by
              refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
              rw [← Finset.sum_mul, ← Finset.sum_mul]
          _ = ∑ a, ((∑ c, f c) * g a) * ((∑ d, h d) * ∑ b, k b) := by
              refine Finset.sum_congr rfl fun a _ => ?_
              rw [← Finset.mul_sum, ← Finset.mul_sum]
          _ = ((∑ c, f c) * ∑ a, g a) * ((∑ d, h d) * ∑ b, k b) := by
              rw [← Finset.sum_mul, ← Finset.mul_sum]
      rw [hfac4]
      have hsum0 : (∑ c : α, star (w0 c) * U.val c v₀) = (A.val * U.val) x v₀ := by
        simp [w0, Matrix.mul_apply]
      have hsum0' : (∑ a : α, w0 a * star (U.val a v₀)) = star ((A.val * U.val) x v₀) := by
        simp [w0, Matrix.mul_apply, star_mul']
      have hsum1 : (∑ d : α, star (w1 d) * U.val d v₀) = U.val x v₀ := by
        simp [w1]
      have hsum1' : (∑ b : α, w1 b * star (U.val b v₀)) = star (U.val x v₀) := by
        simp [w1]
      rw [hsum0, hsum0', hsum1, hsum1', Complex.star_def, Complex.mul_conj, Complex.mul_conj,
        Complex.normSq_eq_norm_sq, Complex.normSq_eq_norm_sq]
      push_cast; rfl
    have hc : ((∫ U : UnitaryGroup α, (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 : ℝ)
          ∂(haarUnitary α : Measure (UnitaryGroup α)) : ℝ) : ℂ) =
        hsInner Mx (twirl 2 α (tensorPow 2 (pureProj v₀))) := by
      rw [ofReal_integral]
      simp_rw [hpt]
      exact (hsInner_twirl_forward 2 Mx (tensorPow 2 (pureProj v₀))).symm
    rw [twirl2_pure v₀, hsInner_smul_right, hsInner_add_right] at hc
    have hM1 : hsInner Mx (permOp α 1) = 1 := by
      rw [hsInner, hMxH, permOp_one, Matrix.mul_one, Matrix.trace]
      simp only [Matrix.diag]
      dsimp only [Mx]
      let e : (Fin 2 → α) ≃ α × α :=
        { toFun := fun f => (f 0, f 1)
          invFun := fun p k => if k = 0 then p.1 else p.2
          left_inv := fun f => by ext k; fin_cases k <;> rfl
          right_inv := fun _ => rfl }
      rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
      have h1 : ∀ a b : α,
          w0 (e.symm (a, b) 0) * star (w0 (e.symm (a, b) 0)) *
            (w1 (e.symm (a, b) 1) * star (w1 (e.symm (a, b) 1))) =
          ((‖A.val x a‖ ^ 2 : ℝ) : ℂ) * (if b = x then 1 else 0) := by
        intro a b
        have hw0 : w0 (e.symm (a, b) 0) * star (w0 (e.symm (a, b) 0)) = ((‖A.val x a‖ ^ 2 : ℝ) : ℂ) := by
          change star (A.val x a) * star (star (A.val x a)) = _
          rw [star_star, Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
        have hw1 : w1 (e.symm (a, b) 1) * star (w1 (e.symm (a, b) 1)) = if b = x then 1 else 0 := by
          change w1 b * star (w1 b) = _
          by_cases hb : b = x <;> simp [w1, hb]
        rw [hw0, hw1]
      simp_rw [h1, ← Finset.mul_sum, ← Finset.sum_mul]
      simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, mul_one]
      rw [← Complex.ofReal_sum, hArow x, Complex.ofReal_one]
    have hMs : hsInner Mx (permOp α swap2) = ((‖A.val x x‖ ^ 2 : ℝ) : ℂ) := by
      rw [hsInner, hMxH, Matrix.trace]
      simp only [Matrix.diag, Matrix.mul_apply]
      dsimp only [Mx, permOp]
      have ht : ∀ u : Fin 2 → α,
          (∑ z : Fin 2 → α, w0 (u 0) * star (w0 (z 0)) * (w1 (u 1) * star (w1 (z 1))) *
            if (fun k => z (swap2 k)) = u then (1 : ℂ) else 0) =
          (w0 (u 0) * star (w1 (u 0))) * (w1 (u 1) * star (w0 (u 1))) := by
        intro u
        rw [Finset.sum_eq_single (fun k => u (swap2 k))]
        · have hsw : (fun k => u (swap2 (swap2 k))) = u := by funext k; simp [swap2]
          simp only [hsw, ↓reduceIte, mul_one]
          change w0 (u 0) * star (w0 (u 1)) * (w1 (u 1) * star (w1 (u 0))) = _
          ring
        · intro z _ hz
          have hne : (fun k => z (swap2 k)) ≠ u := fun h => hz (by funext k; rw [← h]; simp [swap2])
          simp [hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [ht]
      let e : (Fin 2 → α) ≃ α × α :=
        { toFun := fun f => (f 0, f 1)
          invFun := fun p k => if k = 0 then p.1 else p.2
          left_inv := fun f => by ext k; fin_cases k <;> rfl
          right_inv := fun _ => rfl }
      rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
      have h1 : ∀ a b : α,
          (w0 (e.symm (a, b) 0) * star (w1 (e.symm (a, b) 0))) *
            (w1 (e.symm (a, b) 1) * star (w0 (e.symm (a, b) 1))) =
          (w0 a * star (w1 a)) * (w1 b * star (w0 b)) := fun _ _ => rfl
      simp_rw [h1, ← Finset.mul_sum, ← Finset.sum_mul]
      have hs1 : (∑ a : α, w0 a * star (w1 a)) = star (A.val x x) := by simp [w0, w1]
      have hs2 : (∑ b : α, w1 b * star (w0 b)) = A.val x x := by simp [w0, w1]
      rw [hs1, hs2, Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [hM1, hMs] at hc
    have hre := congrArg Complex.re hc
    have hcast : (1 / ((Fintype.card α : ℂ) * ((Fintype.card α : ℂ) + 1))) *
          (1 + ((‖A.val x x‖ ^ 2 : ℝ) : ℂ)) =
        (((1 + ‖A.val x x‖ ^ 2) / (D * (D + 1)) : ℝ) : ℂ) := by
      push_cast [D]; ring
    rw [hcast, Complex.ofReal_re, Complex.ofReal_re] at hre
    exact hre
  have hint_x : ∀ x : α, Integrable (fun U : UnitaryGroup α => ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2)
      (haarUnitary α : Measure (UnitaryGroup α)) := fun x =>
    ((continuous_norm_entry_pow A.val x v₀ 2).mul
      (continuous_unitary_norm_entry_pow x v₀ 2)).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
  rw [integral_const_mul, integral_finsetSum _ fun x _ => hint_x x]
  simp_rw [hterm_x]
  rw [← Finset.sum_div, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
    mul_one]
  have hDne : D ≠ 0 := hDpos.ne'
  have hD1ne : D + 1 ≠ 0 := by linarith
  change D * ((D + ∑ x : α, ‖A.val x x‖ ^ 2) / (D * (D + 1))) =
    (D + ∑ x : α, ‖A.val x x‖ ^ 2) / (D + 1)
  field_simp [hDne, hD1ne]

/-- Helper: upper bound on `E_U[Z(U)^2]` for `Z(U) = D ∑_x |(A U)_{x,v₀}|^2 |U_{x,v₀}|^2`. -/
private lemma haar_offdiag_EZ2_le {α : Type*} [Fintype α] [DecidableEq α]
    (v₀ : α) (A : UnitaryGroup α) :
    let D : ℝ := (Fintype.card α : ℝ)
    let s : ℝ := ∑ x : α, ‖A.val x x‖ ^ 2
    (∫ U : UnitaryGroup α, (D * ∑ x : α, ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) ^ 2
      ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
      1 + 3 * (s / D) + 20 / D := by
  intro D s
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < D := Nat.cast_pos.mpr Fintype.card_pos
  have hA_unit1 : A.val * A.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp A.prop
  have hArow : ∀ x : α, ∑ j : α, ‖A.val x j‖ ^ 2 = 1 := by
    intro x
    have hAA : (A.val * A.valᴴ) x x = 1 := by rw [hA_unit1]; simp
    have hre := congrArg Complex.re hAA
    rw [Matrix.mul_apply, Complex.re_sum, Complex.one_re] at hre
    rw [← hre]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.conjTranspose_apply]
    rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
  have hs_nonneg : 0 ≤ s := Finset.sum_nonneg fun x _ => sq_nonneg _
  have hs_le : s ≤ D := by
    have h1 : ∀ x : α, ‖A.val x x‖ ^ 2 ≤ 1 := fun x => by
      rw [← hArow x]
      exact Finset.single_le_sum (f := fun j => ‖A.val x j‖ ^ 2) (fun j _ => sq_nonneg _)
        (Finset.mem_univ x)
    calc s ≤ ∑ _x : α, (1 : ℝ) := Finset.sum_le_sum fun x _ => h1 x
      _ = D := by simp [D]
  let Z : UnitaryGroup α → ℝ := fun U => D * ∑ x : α, ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2
  change (∫ U : UnitaryGroup α, Z U ^ 2 ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
    1 + 3 * (s / D) + 20 / D
  let wvec : α → α → Fin 4 → α → ℂ := fun x y k i =>
    match k with
    | 0 => star (A.val x i)
    | 1 => if i = x then 1 else 0
    | 2 => star (A.val y i)
    | 3 => if i = y then 1 else 0
  have hw_norm : ∀ (x y : α) (k : Fin 4), ∑ i : α, ‖wvec x y k i‖ ^ 2 = 1 := by
    intro x y k
    fin_cases k
    · simpa [wvec] using hArow x
    · dsimp only [wvec]; rw [Finset.sum_eq_single x] <;> simp
    · simpa [wvec] using hArow y
    · dsimp only [wvec]; rw [Finset.sum_eq_single y] <;> simp
  have hdot_le_one : ∀ (x y : α) (k l : Fin 4),
      ‖dotProduct (star (wvec x y k)) (wvec x y l)‖ ≤ 1 := by
    intro x y k l
    have hcs : ‖∑ i : α, star (wvec x y k i) * wvec x y l i‖ ≤
        Real.sqrt (∑ i : α, ‖wvec x y k i‖ ^ 2) * Real.sqrt (∑ i : α, ‖wvec x y l i‖ ^ 2) := by
      calc ‖∑ i : α, star (wvec x y k i) * wvec x y l i‖
          ≤ ∑ i : α, ‖star (wvec x y k i) * wvec x y l i‖ := norm_sum_le _ _
        _ = ∑ i : α, ‖wvec x y k i‖ * ‖wvec x y l i‖ := by
            refine Finset.sum_congr rfl fun i _ => by rw [norm_mul, norm_star]
        _ ≤ Real.sqrt (∑ i : α, ‖wvec x y k i‖ ^ 2) * Real.sqrt (∑ i : α, ‖wvec x y l i‖ ^ 2) :=
            Real.sum_mul_le_sqrt_mul_sqrt _ _ _
    rw [hw_norm x y k, hw_norm x y l, Real.sqrt_one, mul_one] at hcs
    exact hcs
  have hdot_cross_sq : ∀ (a b : Fin 4), (a = 0 ∨ a = 1) → (b = 2 ∨ b = 3) →
      (∑ x : α, ∑ y : α, ‖dotProduct (star (wvec x y a)) (wvec x y b)‖ ^ 2) = D ∧
      (∑ x : α, ∑ y : α, ‖dotProduct (star (wvec x y b)) (wvec x y a)‖ ^ 2) = D := by
    intro a b ha hb
    have hsymm : ∀ x y : α, ‖dotProduct (star (wvec x y b)) (wvec x y a)‖ =
        ‖dotProduct (star (wvec x y a)) (wvec x y b)‖ := by
      intro x y
      have hst : star (dotProduct (star (wvec x y a)) (wvec x y b)) =
          dotProduct (star (wvec x y b)) (wvec x y a) := by
        simp [dotProduct, star_mul', mul_comm]
      rw [← hst, norm_star]
    suffices hmain : (∑ x : α, ∑ y : α, ‖dotProduct (star (wvec x y a)) (wvec x y b)‖ ^ 2) = D by
      exact ⟨hmain, by simp_rw [hsymm]; exact hmain⟩
    rcases ha with rfl | rfl <;> rcases hb with rfl | rfl
    · have hval : ∀ x y : α, dotProduct (star (wvec x y 0)) (wvec x y 2) = if x = y then 1 else 0 := by
        intro x y
        have h1 : dotProduct (star (wvec x y 0)) (wvec x y 2) = (A.val * A.valᴴ) x y := by
          simp [wvec, dotProduct, Matrix.mul_apply, Matrix.conjTranspose_apply]
        rw [h1, hA_unit1, Matrix.one_apply]
      simp_rw [hval]
      have hsq : ∀ x y : α, ‖(if x = y then (1 : ℂ) else 0)‖ ^ 2 = if x = y then 1 else 0 := by
        intro x y; split_ifs <;> simp
      simp_rw [hsq]; simp [D]
    · have hval : ∀ x y : α, dotProduct (star (wvec x y 0)) (wvec x y 3) = A.val x y := by
        intro x y; simp [wvec, dotProduct]
      simp_rw [hval, hArow]; simp [D]
    · have hval : ∀ x y : α, dotProduct (star (wvec x y 1)) (wvec x y 2) = star (A.val y x) := by
        intro x y; simp [wvec, dotProduct]
      simp_rw [hval, norm_star]
      rw [Finset.sum_comm]
      simp_rw [hArow]; simp [D]
    · have hval : ∀ x y : α, dotProduct (star (wvec x y 1)) (wvec x y 3) = if x = y then 1 else 0 := by
        intro x y; by_cases hxy : x = y <;> simp [wvec, dotProduct, hxy, eq_comm]
      simp_rw [hval]
      have hsq : ∀ x y : α, ‖(if x = y then (1 : ℂ) else 0)‖ ^ 2 = if x = y then 1 else 0 := by
        intro x y; split_ifs <;> simp
      simp_rw [hsq]; simp [D]
  let O : α → α → Matrix (Fin 4 → α) (Fin 4 → α) ℂ :=
    fun x y u v => ∏ k : Fin 4, wvec x y k (u k) * star (wvec x y k (v k))
  have hOH : ∀ x y, (O x y)ᴴ = O x y := by
    intro x y; ext u v
    rw [Matrix.conjTranspose_apply]
    dsimp only [O]
    rw [Complex.star_def, map_prod]
    refine Finset.prod_congr rfl fun k _ => by
      rw [← Complex.star_def, star_mul', star_star, mul_comm]
  have hO_perm : ∀ (x y : α) (σ : Equiv.Perm (Fin 4)),
      hsInner (O x y) (permOp α σ) =
        ∏ k : Fin 4, dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k)) := by
    intro x y σ
    rw [hsInner, hOH, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [O, permOp]
    have ht : ∀ u : Fin 4 → α,
        (∑ z : Fin 4 → α, (∏ k : Fin 4, wvec x y k (u k) * star (wvec x y k (z k))) *
          if (fun k => z (σ k)) = u then (1 : ℂ) else 0) =
        ∏ k : Fin 4, star (wvec x y k (u (σ⁻¹ k))) * wvec x y (σ⁻¹ k) (u (σ⁻¹ k)) := by
      intro u
      rw [Finset.sum_eq_single (fun k => u (σ⁻¹ k))]
      · have hinv : (fun k => u (σ⁻¹ (σ k))) = u := by funext k; simp
        simp only [hinv, ↓reduceIte, mul_one]
        rw [Finset.prod_mul_distrib, Finset.prod_mul_distrib, mul_comm]
        congr 1
        exact (Equiv.prod_comp σ⁻¹ (fun k => wvec x y k (u k))).symm
      · intro z _ hz
        have hne : (fun k => z (σ k)) ≠ u := fun h => hz (by funext k; rw [← h]; simp)
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [ht]
    let eσ : (Fin 4 → α) ≃ (Fin 4 → α) := Equiv.arrowCongr σ⁻¹ (Equiv.refl α)
    have hre : (∑ u : Fin 4 → α,
          ∏ k : Fin 4, star (wvec x y k (u (σ⁻¹ k))) * wvec x y (σ⁻¹ k) (u (σ⁻¹ k))) =
        ∑ u : Fin 4 → α,
          ∏ k : Fin 4, star (wvec x y k (u k)) * wvec x y (σ⁻¹ k) (u k) := by
      rw [← Equiv.sum_comp eσ]
      refine Finset.sum_congr rfl fun u _ => Finset.prod_congr rfl fun k _ => ?_
      have heu : eσ u (σ⁻¹ k) = u k := by
        change u (σ (σ.symm k)) = u k
        rw [Equiv.apply_symm_apply]
      rw [heu]
    rw [hre]
    exact (Fintype.prod_sum (fun k a => star (wvec x y k a) * wvec x y (σ⁻¹ k) a)).symm
  have hpt4 : ∀ (x y : α) (U : UnitaryGroup α),
      ((‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 *
        (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2) : ℝ) : ℂ) =
        hsInner (O x y) (tensorPow 4 U.val * tensorPow 4 (pureProj v₀) * (tensorPow 4 U.val)ᴴ) := by
    intro x y U
    have hT : tensorPow 4 U.val * tensorPow 4 (pureProj v₀) * (tensorPow 4 U.val)ᴴ =
        tensorPow 4 (U.val * pureProj v₀ * U.valᴴ) := by
      rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
    rw [hT, hsInner, hOH, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [O, tensorPow]
    have hprod_entry : ∀ u z : Fin 4 → α,
        (∏ k : Fin 4, wvec x y k (u k) * star (wvec x y k (z k))) *
          (∏ k : Fin 4, (U.val * pureProj v₀ * U.valᴴ) (z k) (u k)) =
        (∏ k : Fin 4, wvec x y k (u k) * star (U.val (u k) v₀)) *
          (∏ k : Fin 4, star (wvec x y k (z k)) * U.val (z k) v₀) := by
      intro u z
      rw [← Finset.prod_mul_distrib, ← Finset.prod_mul_distrib]
      refine Finset.prod_congr rfl fun k _ => ?_
      rw [forward_pureProj_entry]; ring
    have hsum_rew : (∑ u : Fin 4 → α, ∑ z : Fin 4 → α,
          (∏ k : Fin 4, wvec x y k (u k) * star (wvec x y k (z k))) *
            (∏ k : Fin 4, (U.val * pureProj v₀ * U.valᴴ) (z k) (u k))) =
        (∑ u : Fin 4 → α, ∏ k : Fin 4, wvec x y k (u k) * star (U.val (u k) v₀)) *
          (∑ z : Fin 4 → α, ∏ k : Fin 4, star (wvec x y k (z k)) * U.val (z k) v₀) := by
      simp_rw [hprod_entry, ← Finset.mul_sum, ← Finset.sum_mul]
    have hprod1 : (∑ u : Fin 4 → α, ∏ k : Fin 4, wvec x y k (u k) * star (U.val (u k) v₀)) =
        ∏ k : Fin 4, ∑ a : α, wvec x y k a * star (U.val a v₀) :=
      (Fintype.prod_sum (fun k a => wvec x y k a * star (U.val a v₀))).symm
    have hprod2 : (∑ z : Fin 4 → α, ∏ k : Fin 4, star (wvec x y k (z k)) * U.val (z k) v₀) =
        ∏ k : Fin 4, ∑ a : α, star (wvec x y k a) * U.val a v₀ :=
      (Fintype.prod_sum (fun k a => star (wvec x y k a) * U.val a v₀)).symm
    rw [hsum_rew, hprod1, hprod2, Fin.prod_univ_four, Fin.prod_univ_four]
    have h0a : (∑ a : α, wvec x y 0 a * star (U.val a v₀)) = star ((A.val * U.val) x v₀) := by
      simp [wvec, Matrix.mul_apply, star_mul']
    have h0b : (∑ a : α, star (wvec x y 0 a) * U.val a v₀) = (A.val * U.val) x v₀ := by
      simp [wvec, Matrix.mul_apply]
    have h1a : (∑ a : α, wvec x y 1 a * star (U.val a v₀)) = star (U.val x v₀) := by simp [wvec]
    have h1b : (∑ a : α, star (wvec x y 1 a) * U.val a v₀) = U.val x v₀ := by simp [wvec]
    have h2a : (∑ a : α, wvec x y 2 a * star (U.val a v₀)) = star ((A.val * U.val) y v₀) := by
      simp [wvec, Matrix.mul_apply, star_mul']
    have h2b : (∑ a : α, star (wvec x y 2 a) * U.val a v₀) = (A.val * U.val) y v₀ := by
      simp [wvec, Matrix.mul_apply]
    have h3a : (∑ a : α, wvec x y 3 a * star (U.val a v₀)) = star (U.val y v₀) := by simp [wvec]
    have h3b : (∑ a : α, star (wvec x y 3 a) * U.val a v₀) = U.val y v₀ := by simp [wvec]
    rw [h0a, h0b, h1a, h1b, h2a, h2b, h3a, h3b]
    have hsq : ∀ c : ℂ, c * star c = ((‖c‖ ^ 2 : ℝ) : ℂ) := fun c => by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    calc ((‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 *
            (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2) : ℝ) : ℂ)
        = ((A.val * U.val) x v₀ * star ((A.val * U.val) x v₀)) *
          (U.val x v₀ * star (U.val x v₀)) *
          (((A.val * U.val) y v₀ * star ((A.val * U.val) y v₀)) *
          (U.val y v₀ * star (U.val y v₀))) := by simp only [hsq]; push_cast; rfl
      _ = (star ((A.val * U.val) x v₀) * star (U.val x v₀) *
            star ((A.val * U.val) y v₀) * star (U.val y v₀)) *
          ((A.val * U.val) x v₀ * U.val x v₀ * (A.val * U.val) y v₀ * U.val y v₀) := by ring
  let S4noncross : Finset (Equiv.Perm (Fin 4)) :=
    {1, Equiv.swap 0 1, Equiv.swap 2 3, Equiv.swap 0 1 * Equiv.swap 2 3}
  have hcross_exists : ∀ σ : Equiv.Perm (Fin 4), σ ∉ S4noncross →
      ∃ (i j : Fin 4), (i = 0 ∨ i = 1) ∧ (σ⁻¹ i = 2 ∨ σ⁻¹ i = 3) ∧
        (j = 2 ∨ j = 3) ∧ (σ⁻¹ j = 0 ∨ σ⁻¹ j = 1) := by
    decide +kernel
  have hcross_card : (Finset.univ \ S4noncross).card = 20 := by decide +kernel
  have hperm_bound : ∀ σ : Equiv.Perm (Fin 4), σ ∉ S4noncross →
      (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re) ≤ D := by
    intro σ hσ
    obtain ⟨i, j, hi, hσi, hj, hσj⟩ := hcross_exists σ hσ
    have hij : i ≠ j := by rcases hi with rfl | rfl <;> rcases hj with rfl | rfl <;> decide
    have hprod_le_one : ∀ (S : Finset (Fin 4)) (g : Fin 4 → ℝ),
        (∀ k ∈ S, 0 ≤ g k) → (∀ k ∈ S, g k ≤ 1) → ∏ k ∈ S, g k ≤ 1 := by
      intro S g h0 h1
      induction S using Finset.induction_on with
      | empty => simp
      | insert a s ha ih =>
        rw [Finset.prod_insert ha]
        have ha0 : 0 ≤ g a := h0 a (Finset.mem_insert_self a s)
        have ha1 : g a ≤ 1 := h1 a (Finset.mem_insert_self a s)
        have hs0 : 0 ≤ ∏ k ∈ s, g k := Finset.prod_nonneg fun k hk => h0 k (Finset.mem_insert_of_mem hk)
        have hs1 : ∏ k ∈ s, g k ≤ 1 := ih (fun k hk => h0 k (Finset.mem_insert_of_mem hk))
          (fun k hk => h1 k (Finset.mem_insert_of_mem hk))
        nlinarith
    have hterm_le : ∀ x y : α, (hsInner (O x y) (permOp α σ)).re ≤
        (‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ ^ 2 +
          ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ ^ 2) / 2 := by
      intro x y
      rw [hO_perm x y σ]
      calc (∏ k : Fin 4, dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k))).re
          ≤ ‖∏ k : Fin 4, dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k))‖ :=
            Complex.re_le_norm _
        _ = ∏ k : Fin 4, ‖dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k))‖ :=
            norm_prod _ _
        _ ≤ ‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ *
            ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ := by
            have hsub : ({i, j} : Finset (Fin 4)) ⊆ Finset.univ := Finset.subset_univ _
            rw [← Finset.prod_sdiff hsub]
            have hrest : (∏ k ∈ Finset.univ \ {i, j},
                ‖dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k))‖) ≤ 1 :=
              hprod_le_one _ _ (fun k _ => norm_nonneg _) (fun k _ => hdot_le_one x y k (σ⁻¹ k))
            have hpair_prod : (∏ k ∈ ({i, j} : Finset (Fin 4)),
                ‖dotProduct (star (wvec x y k)) (wvec x y (σ⁻¹ k))‖) =
                ‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ *
                ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ := by
              rw [Finset.prod_pair hij]
            rw [hpair_prod]
            exact mul_le_of_le_one_left (mul_nonneg (norm_nonneg _) (norm_nonneg _)) hrest
        _ ≤ (‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ ^ 2 +
              ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ ^ 2) / 2 := by
            nlinarith [sq_nonneg (‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ -
              ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖)]
    calc (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re)
        ≤ ∑ x : α, ∑ y : α,
            (‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ ^ 2 +
              ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ ^ 2) / 2 :=
          Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun y _ => hterm_le x y
      _ = ((∑ x : α, ∑ y : α, ‖dotProduct (star (wvec x y i)) (wvec x y (σ⁻¹ i))‖ ^ 2) +
            (∑ x : α, ∑ y : α, ‖dotProduct (star (wvec x y j)) (wvec x y (σ⁻¹ j))‖ ^ 2)) / 2 := by
          simp_rw [← Finset.sum_div, Finset.sum_add_distrib]
      _ = (D + D) / 2 := by
          rw [(hdot_cross_sq i (σ⁻¹ i) hi hσi).1, (hdot_cross_sq (σ⁻¹ j) j hσj hj).2]
      _ = D := by ring
  have hdot_same : ∀ (x y : α) (k : Fin 4), dotProduct (star (wvec x y k)) (wvec x y k) = 1 := by
    intro x y k
    have h1 : dotProduct (star (wvec x y k)) (wvec x y k) = ((∑ i : α, ‖wvec x y k i‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.ofReal_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      change star (wvec x y k i) * wvec x y k i = ((‖wvec x y k i‖ ^ 2 : ℝ) : ℂ)
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [h1, hw_norm x y k, Complex.ofReal_one]
  have hdot01 : ∀ x y : α, dotProduct (star (wvec x y 0)) (wvec x y 1) *
      dotProduct (star (wvec x y 1)) (wvec x y 0) = ((‖A.val x x‖ ^ 2 : ℝ) : ℂ) := by
    intro x y
    have h1 : dotProduct (star (wvec x y 0)) (wvec x y 1) = A.val x x := by simp [wvec, dotProduct]
    have h2 : dotProduct (star (wvec x y 1)) (wvec x y 0) = star (A.val x x) := by simp [wvec, dotProduct]
    rw [h1, h2, Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  have hdot23 : ∀ x y : α, dotProduct (star (wvec x y 2)) (wvec x y 3) *
      dotProduct (star (wvec x y 3)) (wvec x y 2) = ((‖A.val y y‖ ^ 2 : ℝ) : ℂ) := by
    intro x y
    have h1 : dotProduct (star (wvec x y 2)) (wvec x y 3) = A.val y y := by simp [wvec, dotProduct]
    have h2 : dotProduct (star (wvec x y 3)) (wvec x y 2) = star (A.val y y) := by simp [wvec, dotProduct]
    rw [h1, h2, Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  have hnc_1 : (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α 1)).re) = D ^ 2 := by
    have ht : ∀ x y : α, (hsInner (O x y) (permOp α 1)).re = 1 := fun x y => by
      rw [hO_perm]; simp [hdot_same]
    simp_rw [ht]; simp [D, sq]
  have hnc_01 : (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α (Equiv.swap 0 1))).re) = D * s := by
    have ht : ∀ x y : α, (hsInner (O x y) (permOp α (Equiv.swap 0 1))).re = ‖A.val x x‖ ^ 2 := fun x y => by
      rw [hO_perm, Fin.prod_univ_four]
      have h0 : (Equiv.swap (0 : Fin 4) 1)⁻¹ 0 = 1 := by decide
      have h1 : (Equiv.swap (0 : Fin 4) 1)⁻¹ 1 = 0 := by decide
      have h2 : (Equiv.swap (0 : Fin 4) 1)⁻¹ 2 = 2 := by decide
      have h3 : (Equiv.swap (0 : Fin 4) 1)⁻¹ 3 = 3 := by decide
      rw [h0, h1, h2, h3, hdot_same x y 2, hdot_same x y 3, mul_one, mul_one, hdot01 x y,
        Complex.ofReal_re]
    simp_rw [ht]
    simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    rw [← Finset.mul_sum]
  have hnc_23 : (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α (Equiv.swap 2 3))).re) = D * s := by
    have ht : ∀ x y : α, (hsInner (O x y) (permOp α (Equiv.swap 2 3))).re = ‖A.val y y‖ ^ 2 := fun x y => by
      rw [hO_perm, Fin.prod_univ_four]
      have h0 : (Equiv.swap (2 : Fin 4) 3)⁻¹ 0 = 0 := by decide
      have h1 : (Equiv.swap (2 : Fin 4) 3)⁻¹ 1 = 1 := by decide
      have h2 : (Equiv.swap (2 : Fin 4) 3)⁻¹ 2 = 3 := by decide
      have h3 : (Equiv.swap (2 : Fin 4) 3)⁻¹ 3 = 2 := by decide
      rw [h0, h1, h2, h3, hdot_same x y 0, hdot_same x y 1, one_mul, one_mul, hdot23 x y,
        Complex.ofReal_re]
    simp_rw [ht]
    simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    rfl
  have hnc_both : (∑ x : α, ∑ y : α,
      (hsInner (O x y) (permOp α (Equiv.swap 0 1 * Equiv.swap 2 3))).re) = s ^ 2 := by
    let τ : Equiv.Perm (Fin 4) := Equiv.swap 0 1 * Equiv.swap 2 3
    have ht : ∀ x y : α,
        (hsInner (O x y) (permOp α τ)).re = ‖A.val x x‖ ^ 2 * ‖A.val y y‖ ^ 2 := fun x y => by
      rw [hO_perm, Fin.prod_univ_four]
      have h0 : τ⁻¹ 0 = 1 := by decide
      have h1 : τ⁻¹ 1 = 0 := by decide
      have h2 : τ⁻¹ 2 = 3 := by decide
      have h3 : τ⁻¹ 3 = 2 := by decide
      rw [h0, h1, h2, h3, mul_assoc, hdot01 x y, hdot23 x y]
      rw [← Complex.ofReal_mul, Complex.ofReal_re]
    change (∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α τ)).re) = s ^ 2
    simp_rw [ht, ← Finset.mul_sum, ← Finset.sum_mul]
    rw [sq]
  have hsum_all :
      (∑ σ : Equiv.Perm (Fin 4), ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re) ≤
        D ^ 2 + 3 * D * s + 20 * D := by
    rw [← Finset.sum_sdiff (Finset.subset_univ S4noncross)]
    have h1 : (∑ σ ∈ S4noncross, ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re) =
        D ^ 2 + 2 * D * s + s ^ 2 := by
      have hne1 : (1 : Equiv.Perm (Fin 4)) ≠ Equiv.swap 0 1 := by decide
      have hne2 : (1 : Equiv.Perm (Fin 4)) ≠ Equiv.swap 2 3 := by decide
      have hne3 : (1 : Equiv.Perm (Fin 4)) ≠ Equiv.swap 0 1 * Equiv.swap 2 3 := by decide
      have hne4 : Equiv.swap (0 : Fin 4) 1 ≠ Equiv.swap 2 3 := by decide
      have hne5 : Equiv.swap (0 : Fin 4) 1 ≠ Equiv.swap 0 1 * Equiv.swap 2 3 := by decide
      have hne6 : Equiv.swap (2 : Fin 4) 3 ≠ Equiv.swap 0 1 * Equiv.swap 2 3 := by decide
      simp only [S4noncross, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton,
        Finset.sum_singleton, hne1, hne2, hne3, hne4, hne5, hne6, or_self, not_false_eq_true]
      rw [hnc_1, hnc_01, hnc_23, hnc_both]; ring
    have h2 : (∑ σ ∈ Finset.univ \ S4noncross, ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re) ≤
        20 * D := by
      calc _ ≤ ∑ _σ ∈ Finset.univ \ S4noncross, D :=
            Finset.sum_le_sum fun σ hσ => hperm_bound σ (Finset.mem_sdiff.mp hσ).2
        _ = 20 * D := by rw [Finset.sum_const, hcross_card, nsmul_eq_mul]; norm_num
    have hs2 : s ^ 2 ≤ D * s := by nlinarith
    linarith
  have hEZ2_eq : (∫ U, Z U ^ 2 ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      (D / ((D + 1) * (D + 2) * (D + 3))) *
        ∑ σ : Equiv.Perm (Fin 4), ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re := by
    have hexp : ∀ U : UnitaryGroup α, Z U ^ 2 =
        D ^ 2 * ∑ x : α, ∑ y : α,
          (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) *
          (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2) := by
      intro U; dsimp only [Z]; rw [mul_pow]; congr 1
      rw [sq, Finset.sum_mul]
      refine Finset.sum_congr rfl fun x _ => Finset.mul_sum _ _ _
    simp_rw [hexp]
    have hint_xy : ∀ x y : α, Integrable (fun U : UnitaryGroup α =>
          (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) *
          (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2))
        (haarUnitary α : Measure (UnitaryGroup α)) := fun x y =>
      (((continuous_norm_entry_pow A.val x v₀ 2).mul (continuous_unitary_norm_entry_pow x v₀ 2)).mul
        ((continuous_norm_entry_pow A.val y v₀ 2).mul (continuous_unitary_norm_entry_pow y v₀ 2))).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
    rw [integral_const_mul,
      integral_finsetSum _ fun x _ => integrable_finsetSum _ fun y _ => hint_xy x y]
    have hterm_xy : ∀ x y : α,
        (∫ U : UnitaryGroup α,
          (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) *
          (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2)
          ∂(haarUnitary α : Measure (UnitaryGroup α))) =
        (1 / (D * (D + 1) * (D + 2) * (D + 3))) *
          ∑ σ : Equiv.Perm (Fin 4), (hsInner (O x y) (permOp α σ)).re := by
      intro x y
      have hc : ((∫ U : UnitaryGroup α,
            (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) *
            (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2)
            ∂(haarUnitary α : Measure (UnitaryGroup α)) : ℝ) : ℂ) =
          hsInner (O x y) (twirl 4 α (tensorPow 4 (pureProj v₀))) := by
        rw [ofReal_integral]
        simp_rw [hpt4 x y]
        exact (hsInner_twirl_forward 4 (O x y) (tensorPow 4 (pureProj v₀))).symm
      rw [twirl4_pure v₀, hsInner_smul_right, hsInner_sum_right] at hc
      have hre := congrArg Complex.re hc
      have hcast : (1 / ((Fintype.card α : ℂ) * ((Fintype.card α : ℂ) + 1) *
            ((Fintype.card α : ℂ) + 2) * ((Fintype.card α : ℂ) + 3))) =
          ((1 / (D * (D + 1) * (D + 2) * (D + 3)) : ℝ) : ℂ) := by
        push_cast [D]; rfl
      rw [hcast, Complex.ofReal_re, Complex.re_ofReal_mul, Complex.re_sum] at hre
      exact hre
    have hinner : ∀ x : α, (∫ U, ∑ y : α,
        (‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2) *
        (‖(A.val * U.val) y v₀‖ ^ 2 * ‖U.val y v₀‖ ^ 2)
        ∂(haarUnitary α : Measure (UnitaryGroup α))) =
        (1 / (D * (D + 1) * (D + 2) * (D + 3))) *
          ∑ y : α, ∑ σ : Equiv.Perm (Fin 4), (hsInner (O x y) (permOp α σ)).re := by
      intro x
      rw [integral_finsetSum _ fun y _ => hint_xy x y]
      simp_rw [hterm_xy, ← Finset.mul_sum]
    simp_rw [hinner, ← Finset.mul_sum]
    have hswap : (∑ x : α, ∑ y : α, ∑ σ : Equiv.Perm (Fin 4), (hsInner (O x y) (permOp α σ)).re) =
        ∑ σ : Equiv.Perm (Fin 4), ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re := by
      calc _ = ∑ x : α, ∑ σ : Equiv.Perm (Fin 4), ∑ y : α, (hsInner (O x y) (permOp α σ)).re :=
            Finset.sum_congr rfl fun x _ => Finset.sum_comm
        _ = _ := Finset.sum_comm
    rw [hswap]
    have hDne : D ≠ 0 := hDpos.ne'
    have hD1ne : D + 1 ≠ 0 := by linarith
    have hD2ne : D + 2 ≠ 0 := by linarith
    have hD3ne : D + 3 ≠ 0 := by linarith
    field_simp [hDne, hD1ne, hD2ne, hD3ne]
  rw [hEZ2_eq]
  have hcoeff_pos : 0 ≤ D / ((D + 1) * (D + 2) * (D + 3)) := by positivity
  have hstep1 : (D / ((D + 1) * (D + 2) * (D + 3))) *
      (∑ σ : Equiv.Perm (Fin 4), ∑ x : α, ∑ y : α, (hsInner (O x y) (permOp α σ)).re) ≤
      (D / ((D + 1) * (D + 2) * (D + 3))) * (D ^ 2 + 3 * D * s + 20 * D) :=
    mul_le_mul_of_nonneg_left hsum_all hcoeff_pos
  have hstep2 : (D / ((D + 1) * (D + 2) * (D + 3))) * (D ^ 2 + 3 * D * s + 20 * D) ≤
      1 + 3 * (s / D) + 20 / D := by
    have hnum_nonneg : 0 ≤ D ^ 2 + 3 * D * s + 20 * D := by positivity
    have hdiv_le : D / ((D + 1) * (D + 2) * (D + 3)) ≤ 1 / D ^ 2 := by
      rw [div_le_div_iff₀ (by positivity) (by positivity)]
      nlinarith
    calc (D / ((D + 1) * (D + 2) * (D + 3))) * (D ^ 2 + 3 * D * s + 20 * D)
        ≤ (1 / D ^ 2) * (D ^ 2 + 3 * D * s + 20 * D) :=
          mul_le_mul_of_nonneg_right hdiv_le hnum_nonneg
      _ = 1 + 3 * (s / D) + 20 / D := by
          have hDne : D ≠ 0 := hDpos.ne'
          field_simp [hDne]
  exact le_trans hstep1 hstep2

/-- Global Haar off-diagonal second moment bound:
for any unitaries `V₁, V₂ ∈ U(α)`, letting `Z(U) = D ∑_x |(V₁ U)_{x,v₀}|² |(V₂ U)_{x,v₀}|²`,
`E_U[(Z(U) - 1)²] ≤ 3 * ((1/D) ∑_x |(V₁ V₂ᴴ)_{xx}|²) + 22 / D`. -/
theorem haar_offdiag_second_moment {α : Type*} [Fintype α] [DecidableEq α]
    (v₀ : α) (V₁ V₂ : UnitaryGroup α) :
    let D : ℝ := (Fintype.card α : ℝ)
    (∫ U : UnitaryGroup α,
      (D * ∑ x : α, ‖(V₁.val * U.val) x v₀‖ ^ 2 * ‖(V₂.val * U.val) x v₀‖ ^ 2 - 1) ^ 2
      ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
      3 * ((1 / D) * ∑ x : α, ‖(V₁.val * V₂.valᴴ) x x‖ ^ 2) + 22 / D := by
  intro D
  have : Nonempty α := ⟨v₀⟩
  have hDpos : 0 < D := Nat.cast_pos.mpr Fintype.card_pos
  have hD1 : (1 : ℝ) ≤ D := by
    dsimp only [D]; exact_mod_cast (Nat.succ_le_of_lt (Fintype.card_pos (α := α)))
  let A : UnitaryGroup α := V₁ * V₂⁻¹
  have hAval : A.val = V₁.val * V₂.valᴴ := rfl
  have hshift :
      (∫ U : UnitaryGroup α,
        (D * ∑ x : α, ‖(V₁.val * U.val) x v₀‖ ^ 2 * ‖(V₂.val * U.val) x v₀‖ ^ 2 - 1) ^ 2
        ∂(haarUnitary α : Measure (UnitaryGroup α))) =
      ∫ U : UnitaryGroup α,
        (D * ∑ x : α, ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2 - 1) ^ 2
        ∂(haarUnitary α : Measure (UnitaryGroup α)) := by
    rw [← integral_mul_left_eq_self (fun U : UnitaryGroup α =>
      (D * ∑ x : α, ‖(V₁.val * U.val) x v₀‖ ^ 2 * ‖(V₂.val * U.val) x v₀‖ ^ 2 - 1) ^ 2) V₂⁻¹]
    refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
    dsimp only
    have hV2 : V₂.val * V₂.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp V₂.prop
    have h1 : V₁.val * (V₂⁻¹ * U).val = A.val * U.val := by
      change V₁.val * (V₂.valᴴ * U.val) = (V₁.val * V₂.valᴴ) * U.val
      rw [Matrix.mul_assoc]
    have h2 : V₂.val * (V₂⁻¹ * U).val = U.val := by
      change V₂.val * (V₂.valᴴ * U.val) = U.val
      rw [← Matrix.mul_assoc, hV2, Matrix.one_mul]
    rw [h1, h2]
  rw [hshift, ← hAval]
  let Z : UnitaryGroup α → ℝ := fun U => D * ∑ x : α, ‖(A.val * U.val) x v₀‖ ^ 2 * ‖U.val x v₀‖ ^ 2
  have hZcont : Continuous Z :=
    continuous_const.mul (continuous_finsetSum _ fun x _ =>
      (continuous_norm_entry_pow A.val x v₀ 2).mul (continuous_unitary_norm_entry_pow x v₀ 2))
  have hZint : Integrable Z (haarUnitary α : Measure (UnitaryGroup α)) :=
    hZcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hZ2int : Integrable (fun U => Z U ^ 2) (haarUnitary α : Measure (UnitaryGroup α)) :=
    (hZcont.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  let s : ℝ := ∑ x : α, ‖A.val x x‖ ^ 2
  have hs_nonneg : 0 ≤ s := Finset.sum_nonneg fun x _ => sq_nonneg _
  have hEZ : (∫ U, Z U ∂(haarUnitary α : Measure (UnitaryGroup α))) = (D + s) / (D + 1) :=
    haar_offdiag_mean v₀ A
  have hEZ2_le : (∫ U, Z U ^ 2 ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
      1 + 3 * (s / D) + 20 / D :=
    haar_offdiag_EZ2_le v₀ A
  have hsq : ∀ U : UnitaryGroup α, (Z U - 1) ^ 2 = Z U ^ 2 - 2 * Z U + 1 := fun U => by ring
  change (∫ U : UnitaryGroup α, (Z U - 1) ^ 2 ∂(haarUnitary α : Measure (UnitaryGroup α))) ≤
    3 * ((1 / D) * s) + 22 / D
  simp_rw [hsq]
  have hsub_int : Integrable (fun U : UnitaryGroup α => Z U ^ 2 - 2 * Z U)
      (haarUnitary α : Measure (UnitaryGroup α)) :=
    hZ2int.sub (hZint.const_mul 2)
  rw [integral_add hsub_int (integrable_const 1),
    integral_sub hZ2int (hZint.const_mul 2), integral_const_mul, integral_const, probReal_univ,
    one_smul, hEZ]
  have hEZ_lb : 2 - 2 / D ≤ 2 * ((D + s) / (D + 1)) := by
    have hD1pos : 0 < D + 1 := by linarith
    have h1 : 2 - 2 / D ≤ 2 * D / (D + 1) := by
      rw [sub_le_iff_le_add]
      have hadd : 2 * D / (D + 1) + 2 / D = (2 * D ^ 2 + 2 * D + 2) / (D * (D + 1)) := by
        field_simp [hDpos.ne', hD1pos.ne']; ring
      rw [hadd, le_div_iff₀ (mul_pos hDpos hD1pos)]
      nlinarith
    have h2 : 2 * D / (D + 1) ≤ 2 * ((D + s) / (D + 1)) := by
      have hds : 2 * D ≤ 2 * (D + s) := by linarith
      rw [show 2 * ((D + s) / (D + 1)) = 2 * (D + s) / (D + 1) by ring]
      exact div_le_div_of_nonneg_right hds hD1pos.le
    exact le_trans h1 h2
  have hmul_eq : 3 * (s / D) = 3 * ((1 / D) * s) := by ring
  have hadd22 : 20 / D + 2 / D = 22 / D := by ring
  linarith [hEZ2_le, hEZ_lb, hmul_eq, hadd22]

end WeingartenAndHaar

end

end NoisyBrickwork
end Mod_Sec2d_Weingarten

section Mod_Sec3_BrickworkGap
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 3A: Product-Measure Fubini & Embedded Local Twirls -/

section ProductFubini

/-- General `Measure.pi` splitting along a decidable predicate `P : ι → Prop`. -/
lemma integral_pi_subtypeProd {ι : Type*} [Fintype ι] [DecidableEq ι]
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] [CompleteSpace E]
    (P : ι → Prop) [DecidablePred P]
    (μ : ι → ProbabilityMeasure Gate)
    (f : (ι → Gate) → E) (hf : Continuous f) :
    (∫ g : ι → Gate, f g ∂(Measure.pi fun i => (μ i : Measure Gate))) =
      ∫ g₁ : {i // P i} → Gate,
        ∫ g₂ : {i // ¬ P i} → Gate,
          f (fun i => if h : P i then g₁ ⟨i, h⟩ else g₂ ⟨i, h⟩)
          ∂(Measure.pi fun i : {i // ¬ P i} => (μ i.1 : Measure Gate))
          ∂(Measure.pi fun i : {i // P i} => (μ i.1 : Measure Gate)) := by
  let e := MeasurableEquiv.piEquivPiSubtypeProd (fun _ : ι => Gate) P
  have hmp : MeasurePreserving e
      (Measure.pi fun i => (μ i : Measure Gate))
      ((Measure.pi fun i : {i // P i} => (μ i.1 : Measure Gate)).prod
        (Measure.pi fun i : {i // ¬ P i} => (μ i.1 : Measure Gate))) :=
    measurePreserving_piEquivPiSubtypeProd (fun i => (μ i : Measure Gate)) P
  let F : ({i // P i} → Gate) × ({i // ¬ P i} → Gate) → E :=
    fun p => f (e.symm p)
  have hFeq : ∀ g : ι → Gate, f g = F (e g) := fun g => by
    dsimp only [F]; congr 1; exact (e.symm_apply_apply g).symm
  have hcont_esymm : Continuous (e.symm : ({i // P i} → Gate) × ({i // ¬ P i} → Gate) → ι → Gate) := by
    refine continuous_pi fun i => ?_
    change Continuous (fun p : ({i // P i} → Gate) × ({i // ¬ P i} → Gate) =>
      if h : P i then p.1 ⟨i, h⟩ else p.2 ⟨i, h⟩)
    by_cases h : P i
    · simp only [h, ↓reduceDIte]
      exact (continuous_apply (⟨i, h⟩ : {i // P i})).comp continuous_fst
    · simp only [h, ↓reduceDIte]
      exact (continuous_apply (⟨i, h⟩ : {i // ¬ P i})).comp continuous_snd
  have hFint : Integrable F
      ((Measure.pi fun i : {i // P i} => (μ i.1 : Measure Gate)).prod
        (Measure.pi fun i : {i // ¬ P i} => (μ i.1 : Measure Gate))) :=
    (hf.comp hcont_esymm).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have h1 : (∫ g : ι → Gate, f g ∂(Measure.pi fun i => (μ i : Measure Gate))) =
      ∫ p, F p ∂((Measure.pi fun i : {i // P i} => (μ i.1 : Measure Gate)).prod
        (Measure.pi fun i : {i // ¬ P i} => (μ i.1 : Measure Gate))) := by
    simp_rw [hFeq]
    exact hmp.integral_comp' F
  rw [h1, integral_prod F hFint]
  rfl

/-- Splitting a single coordinate `a : ι` out of `Measure.pi (fun _ => gateLaw)`. -/
lemma integral_pi_split_one {ι : Type*} [Fintype ι] [DecidableEq ι]
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] [CompleteSpace E]
    (a : ι) (f : (ι → Gate) → E) (hf : Continuous f) :
    (∫ g : ι → Gate, f g ∂(Measure.pi fun _ : ι => (gateLaw : Measure Gate))) =
      ∫ g_rest : {i // i ≠ a} → Gate,
        ∫ g_a : Gate,
          f (fun i => if h : i = a then g_a else g_rest ⟨i, h⟩)
          ∂(gateLaw : Measure Gate)
          ∂(Measure.pi fun _ : {i // i ≠ a} => (gateLaw : Measure Gate)) := by
  rw [integral_pi_subtypeProd (P := fun i => i ≠ a) (fun _ => gateLaw) f hf]
  refine integral_congr_ae (Filter.Eventually.of_forall fun g_rest => ?_)
  -- Identify `{i // ¬ i ≠ a} → Gate` with `Gate`
  let e1 : ({i // ¬ i ≠ a} → Gate) ≃ᵐ Gate :=
    { toFun := fun h => h ⟨a, not_not.mpr rfl⟩
      invFun := fun x ⟨i, hi⟩ => x
      left_inv := fun h => by
        funext ⟨i, hi⟩
        have hia : i = a := not_not.mp hi
        subst hia; rfl
      right_inv := fun _ => rfl
      measurable_toFun := measurable_pi_apply _
      measurable_invFun := measurable_pi_iff.mpr fun _ => measurable_id }
  have hmp1 : MeasurePreserving e1
      (Measure.pi fun _ : {i // ¬ i ≠ a} => (gateLaw : Measure Gate))
      (gateLaw : Measure Gate) := by
    refine ⟨e1.measurable, ?_⟩
    symm
    refine Measure.ext fun s hs => ?_
    rw [Measure.map_apply e1.measurable hs]
    have hpre : e1 ⁻¹' s = Set.univ.pi (fun _ : {i // ¬ i ≠ a} => s) := by
      ext h
      simp only [Set.mem_preimage, Set.mem_univ_pi, e1, MeasurableEquiv.coe_mk, Equiv.coe_fn_mk]
      constructor
      · intro ha ⟨i, hi⟩
        have hia : i = a := not_not.mp hi
        subst hia; exact ha
      · intro hall; exact hall ⟨a, not_not.mpr rfl⟩
    rw [hpre, Measure.pi_pi]
    have hcard : (Finset.univ : Finset {i : ι // ¬ i ≠ a}).card = 1 := by
      rw [Finset.card_eq_one]
      refine ⟨⟨a, not_not.mpr rfl⟩, ?_⟩
      ext ⟨i, hi⟩
      simp only [Finset.mem_univ, Finset.mem_singleton, Subtype.mk.injEq, true_iff]
      exact not_not.mp hi
    rw [Finset.prod_const, hcard, pow_one]
  let F : Gate → E := fun g_a => f (fun i => if h : i = a then g_a else g_rest ⟨i, h⟩)
  have hFeq : ∀ h : {i // ¬ i ≠ a} → Gate,
      f (fun i => if h' : i ≠ a then g_rest ⟨i, h'⟩ else h ⟨i, h'⟩) = F (e1 h) := by
    intro h
    dsimp only [F, e1, MeasurableEquiv.coe_mk, Equiv.coe_fn_mk]
    congr 1; funext i
    by_cases hia : i = a
    · subst hia; simp
    · simp [hia]
  simp_rw [hFeq]
  exact hmp1.integral_comp' F

end ProductFubini

/-! ### Section 3B: Tensor Lifting & Local/Layer Twirl Algebra -/

section TensorLift

/-- Lift an operator on `β₁` to `α` across an equivalence `e : α ≃ β₁ × β₂` (identity on `β₂`). -/
def liftMat {α β₁ β₂ : Type*} [DecidableEq β₂] (e : α ≃ β₁ × β₂)
    (g : Matrix β₁ β₁ ℂ) : Matrix α α ℂ :=
  fun x y => if (e x).2 = (e y).2 then g (e x).1 (e y).1 else 0

lemma liftMat_one {α β₁ β₂ : Type*} [DecidableEq α] [DecidableEq β₁] [DecidableEq β₂]
    (e : α ≃ β₁ × β₂) : liftMat e (1 : Matrix β₁ β₁ ℂ) = 1 := by
  ext x y
  simp only [liftMat, Matrix.one_apply]
  by_cases h : x = y
  · subst h; simp
  · simp only [h, ↓reduceIte]
    by_cases h2 : (e x).2 = (e y).2
    · have h1 : (e x).1 ≠ (e y).1 := fun h1 => h (e.injective (Prod.ext h1 h2))
      simp [h2, h1]
    · simp [h2]

lemma liftMat_mul {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [Fintype β₂] [DecidableEq β₂]
    (e : α ≃ β₁ × β₂) (g₁ g₂ : Matrix β₁ β₁ ℂ) :
    liftMat e (g₁ * g₂) = liftMat e g₁ * liftMat e g₂ := by
  ext x y
  simp only [liftMat, Matrix.mul_apply]
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  by_cases h2 : (e x).2 = (e y).2
  · simp only [h2, ↓reduceIte]
    have hinner : ∀ a : β₁,
        (∑ b : β₂, (if (e y).2 = (e (e.symm (a, b))).2 then g₁ (e x).1 (e (e.symm (a, b))).1 else 0) *
          (if (e (e.symm (a, b))).2 = (e y).2 then g₂ (e (e.symm (a, b))).1 (e y).1 else 0)) =
        g₁ (e x).1 a * g₂ a (e y).1 := by
      intro a
      rw [Finset.sum_eq_single (e y).2]
      · simp only [Equiv.apply_symm_apply, ↓reduceIte]
      · intro b _ hb; simp only [Equiv.apply_symm_apply, hb, ↓reduceIte, mul_zero]
      · intro h; exact absurd (Finset.mem_univ _) h
    exact Finset.sum_congr rfl fun a _ => (hinner a).symm
  · simp only [h2, ↓reduceIte]
    refine (Finset.sum_eq_zero fun a _ => Finset.sum_eq_zero fun b _ => ?_).symm
    simp only [Equiv.apply_symm_apply]
    by_cases hxb : (e x).2 = b
    · subst hxb; simp [h2]
    · simp [hxb]

lemma liftMat_conjTranspose {α β₁ β₂ : Type*} [DecidableEq β₂]
    (e : α ≃ β₁ × β₂) (g : Matrix β₁ β₁ ℂ) :
    (liftMat e g)ᴴ = liftMat e gᴴ := by
  ext x y
  simp only [Matrix.conjTranspose_apply, liftMat]
  by_cases h : (e x).2 = (e y).2
  · simp only [h, ↓reduceIte]
  · have h' : (e y).2 ≠ (e x).2 := Ne.symm h
    simp only [h, h', ↓reduceIte, star_zero]

lemma liftMat_unitary {α β₁ β₂ : Type*} [Fintype α] [DecidableEq α]
    [Fintype β₁] [DecidableEq β₁] [Fintype β₂] [DecidableEq β₂]
    (e : α ≃ β₁ × β₂) (U : UnitaryGroup β₁) :
    liftMat e U.val * (liftMat e U.val)ᴴ = 1 ∧ (liftMat e U.val)ᴴ * liftMat e U.val = 1 := by
  have h1 : U.val * U.valᴴ = 1 := Matrix.mem_unitaryGroup_iff.mp U.prop
  have h2 : U.valᴴ * U.val = 1 := Matrix.mem_unitaryGroup_iff'.mp U.prop
  constructor
  · rw [liftMat_conjTranspose, ← liftMat_mul, h1, liftMat_one]
  · rw [liftMat_conjTranspose, ← liftMat_mul, h2, liftMat_one]

/-- Slice a `t`-copy matrix on `α` at fixed `(r₁, r₂ : Fin t → β₂)` across `e : α ≃ β₁ × β₂`. -/
def sliceMat {α β₁ β₂ : Type*} {t : ℕ} (e : α ≃ β₁ × β₂)
    (r₁ r₂ : Fin t → β₂) (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    Matrix (Fin t → β₁) (Fin t → β₁) ℂ :=
  fun u v => X (fun k => e.symm (u k, r₁ k)) (fun k => e.symm (v k, r₂ k))

lemma sliceMat_conj_liftMat {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [Fintype β₂] [DecidableEq β₂]
    {t : ℕ} (e : α ≃ β₁ × β₂) (r₁ r₂ : Fin t → β₂)
    (g : Matrix β₁ β₁ ℂ) (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    sliceMat e r₁ r₂ ((tensorPow t (liftMat e g))ᴴ * X * tensorPow t (liftMat e g)) =
      (tensorPow t g)ᴴ * sliceMat e r₁ r₂ X * tensorPow t g := by
  ext u v
  simp only [sliceMat, Matrix.mul_apply, tensorPow_conjTranspose, liftMat_conjTranspose]
  let et : (Fin t → α) ≃ (Fin t → β₁) × (Fin t → β₂) :=
    (Equiv.arrowCongr (Equiv.refl (Fin t)) e).trans (Equiv.arrowProdEquivProdArrow _ _ _)
  have het_symm : ∀ (a : Fin t → β₁) (b : Fin t → β₂) (k : Fin t),
      et.symm (a, b) k = e.symm (a k, b k) := fun _ _ _ => rfl
  rw [← Equiv.sum_comp et.symm, Fintype.sum_prod_type]
  have houter : ∀ a : Fin t → β₁,
      (∑ b : Fin t → β₂,
        (∑ z : Fin t → α,
          tensorPow t (liftMat e gᴴ) (fun k => e.symm (u k, r₁ k)) z * X z (et.symm (a, b))) *
        tensorPow t (liftMat e g) (et.symm (a, b)) (fun k => e.symm (v k, r₂ k))) =
      (∑ z : Fin t → α,
        tensorPow t (liftMat e gᴴ) (fun k => e.symm (u k, r₁ k)) z * X z (fun k => e.symm (a k, r₂ k))) *
      tensorPow t g a v := by
    intro a
    rw [Finset.sum_eq_single r₂]
    · congr 1
      dsimp only [tensorPow, liftMat]
      refine Finset.prod_congr rfl fun k _ => ?_
      rw [het_symm]; simp
    · intro b _ hb
      have hex : ∃ k : Fin t, b k ≠ r₂ k := by
        by_contra hall; push Not at hall; exact hb (funext hall)
      rcases hex with ⟨k, hk⟩
      have h0 : tensorPow t (liftMat e g) (et.symm (a, b)) (fun k => e.symm (v k, r₂ k)) = 0 := by
        dsimp only [tensorPow, liftMat]
        exact Finset.prod_eq_zero (Finset.mem_univ k) (by rw [het_symm]; simp [hk])
      rw [h0, mul_zero]
    · intro h; exact absurd (Finset.mem_univ r₂) h
  simp_rw [houter]
  refine Finset.sum_congr rfl fun a _ => ?_
  congr 1
  rw [← Equiv.sum_comp et.symm, Fintype.sum_prod_type]
  have hinner : ∀ c : Fin t → β₁,
      (∑ d : Fin t → β₂,
        tensorPow t (liftMat e gᴴ) (fun k => e.symm (u k, r₁ k)) (et.symm (c, d)) *
        X (et.symm (c, d)) (fun k => e.symm (a k, r₂ k))) =
      tensorPow t gᴴ u c * X (fun k => e.symm (c k, r₁ k)) (fun k => e.symm (a k, r₂ k)) := by
    intro c
    rw [Finset.sum_eq_single r₁]
    · congr 1
      dsimp only [tensorPow, liftMat]
      refine Finset.prod_congr rfl fun k _ => ?_
      rw [het_symm]; simp
    · intro d _ hd
      have hex : ∃ k : Fin t, r₁ k ≠ d k := by
        by_contra hall; push Not at hall; exact hd (funext fun k => (hall k).symm)
      rcases hex with ⟨k, hk⟩
      have h0 : tensorPow t (liftMat e gᴴ) (fun k => e.symm (u k, r₁ k)) (et.symm (c, d)) = 0 := by
        dsimp only [tensorPow, liftMat]
        exact Finset.prod_eq_zero (Finset.mem_univ k) (by rw [het_symm]; simp [hk])
      rw [h0, zero_mul]
    · intro h; exact absurd (Finset.mem_univ r₁) h
  simp_rw [hinner]

lemma hsInner_eq_sum_sliceMat {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [Fintype β₂]
    {t : ℕ} (e : α ≃ β₁ × β₂) (X Y : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner X Y = ∑ r₁ : Fin t → β₂, ∑ r₂ : Fin t → β₂,
      hsInner (sliceMat e r₁ r₂ X) (sliceMat e r₁ r₂ Y) := by
  let et : (Fin t → α) ≃ (Fin t → β₁) × (Fin t → β₂) :=
    (Equiv.arrowCongr (Equiv.refl (Fin t)) e).trans (Equiv.arrowProdEquivProdArrow _ _ _)
  simp only [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply, sliceMat]
  rw [← Equiv.sum_comp et.symm, Fintype.sum_prod_type]
  simp_rw [← Equiv.sum_comp et.symm, Fintype.sum_prod_type]
  -- Swap sums from `(u₂, r₂), (u₁, r₁)` to `r₁, r₂, u₂, u₁`
  calc (∑ u₂ : Fin t → β₁, ∑ r₂ : Fin t → β₂, ∑ u₁ : Fin t → β₁, ∑ r₁ : Fin t → β₂,
        star (X (et.symm (u₁, r₁)) (et.symm (u₂, r₂))) * Y (et.symm (u₁, r₁)) (et.symm (u₂, r₂)))
      = ∑ r₂ : Fin t → β₂, ∑ u₂ : Fin t → β₁, ∑ r₁ : Fin t → β₂, ∑ u₁ : Fin t → β₁,
        star (X (et.symm (u₁, r₁)) (et.symm (u₂, r₂))) * Y (et.symm (u₁, r₁)) (et.symm (u₂, r₂)) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun r₂ _ => Finset.sum_congr rfl fun u₂ _ => Finset.sum_comm
    _ = ∑ r₂ : Fin t → β₂, ∑ r₁ : Fin t → β₂, ∑ u₂ : Fin t → β₁, ∑ u₁ : Fin t → β₁,
        star (X (et.symm (u₁, r₁)) (et.symm (u₂, r₂))) * Y (et.symm (u₁, r₁)) (et.symm (u₂, r₂)) := by
          refine Finset.sum_congr rfl fun r₂ _ => Finset.sum_comm
    _ = ∑ r₁ : Fin t → β₂, ∑ r₂ : Fin t → β₂, ∑ u₂ : Fin t → β₁, ∑ u₁ : Fin t → β₁,
        star (X (et.symm (u₁, r₁)) (et.symm (u₂, r₂))) * Y (et.symm (u₁, r₁)) (et.symm (u₂, r₂)) :=
          Finset.sum_comm

/-- Lift a `t`-copy Haar twirl from `U(β₁)` to `α` across `e : α ≃ β₁ × β₂`. -/
def liftTwirl (t : ℕ) {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁] [DecidableEq β₂]
    (e : α ≃ β₁ × β₂) (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    Matrix (Fin t → α) (Fin t → α) ℂ :=
  fun x y => ∫ U : UnitaryGroup β₁,
    ((tensorPow t (liftMat e U.val))ᴴ * X * tensorPow t (liftMat e U.val)) x y
      ∂(haarUnitary β₁ : Measure (UnitaryGroup β₁))

lemma sliceMat_liftTwirl {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁]
    [Fintype β₂] [DecidableEq β₂] {t : ℕ} (e : α ≃ β₁ × β₂) (r₁ r₂ : Fin t → β₂)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    sliceMat e r₁ r₂ (liftTwirl t e X) = twirl t β₁ (sliceMat e r₁ r₂ X) := by
  ext u v
  dsimp only [sliceMat, liftTwirl, twirl]
  refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
  exact congrFun (congrFun (sliceMat_conj_liftMat e r₁ r₂ U.val X) u) v

lemma liftTwirl_add {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁]
    [Fintype β₂] [DecidableEq β₂] (t : ℕ) (e : α ≃ β₁ × β₂)
    (X Y : Matrix (Fin t → α) (Fin t → α) ℂ) :
    liftTwirl t e (X + Y) = liftTwirl t e X + liftTwirl t e Y := by
  ext x y
  have hx : x = fun k => e.symm ((e (x k)).1, (e (x k)).2) := by funext k; simp
  have hy : y = fun k => e.symm ((e (y k)).1, (e (y k)).2) := by funext k; simp
  let u : Fin t → β₁ := fun k => (e (x k)).1
  let r₁ : Fin t → β₂ := fun k => (e (x k)).2
  let v : Fin t → β₁ := fun k => (e (y k)).1
  let r₂ : Fin t → β₂ := fun k => (e (y k)).2
  have h1 : liftTwirl t e (X + Y) x y = sliceMat e r₁ r₂ (liftTwirl t e (X + Y)) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  have h2 : liftTwirl t e X x y = sliceMat e r₁ r₂ (liftTwirl t e X) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  have h3 : liftTwirl t e Y x y = sliceMat e r₁ r₂ (liftTwirl t e Y) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  rw [h1, Matrix.add_apply, h2, h3, sliceMat_liftTwirl, sliceMat_liftTwirl, sliceMat_liftTwirl]
  have hadd : sliceMat e r₁ r₂ (X + Y) = sliceMat e r₁ r₂ X + sliceMat e r₁ r₂ Y := rfl
  rw [hadd, twirl_add]; rfl

lemma liftTwirl_smul {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁]
    [Fintype β₂] [DecidableEq β₂] (t : ℕ) (e : α ≃ β₁ × β₂) (c : ℂ)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    liftTwirl t e (c • X) = c • liftTwirl t e X := by
  ext x y
  let u : Fin t → β₁ := fun k => (e (x k)).1
  let r₁ : Fin t → β₂ := fun k => (e (x k)).2
  let v : Fin t → β₁ := fun k => (e (y k)).1
  let r₂ : Fin t → β₂ := fun k => (e (y k)).2
  have h1 : liftTwirl t e (c • X) x y = sliceMat e r₁ r₂ (liftTwirl t e (c • X)) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  have h2 : liftTwirl t e X x y = sliceMat e r₁ r₂ (liftTwirl t e X) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  rw [h1, Matrix.smul_apply, h2, sliceMat_liftTwirl, sliceMat_liftTwirl]
  have hsmul : sliceMat e r₁ r₂ (c • X) = c • sliceMat e r₁ r₂ X := rfl
  rw [hsmul, twirl_smul]; rfl

lemma hsInner_liftTwirl_self_adjoint {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁]
    [Fintype β₂] [DecidableEq β₂] (t : ℕ) (e : α ≃ β₁ × β₂)
    (X Y : Matrix (Fin t → α) (Fin t → α) ℂ) :
    hsInner (liftTwirl t e X) Y = hsInner X (liftTwirl t e Y) := by
  rw [hsInner_eq_sum_sliceMat e, hsInner_eq_sum_sliceMat e]
  refine Finset.sum_congr rfl fun r₁ _ => Finset.sum_congr rfl fun r₂ _ => ?_
  rw [sliceMat_liftTwirl, sliceMat_liftTwirl, hsInner_twirl_self_adjoint]

lemma liftTwirl_idem {α β₁ β₂ : Type*} [Fintype α] [Fintype β₁] [DecidableEq β₁]
    [Fintype β₂] [DecidableEq β₂] (t : ℕ) (e : α ≃ β₁ × β₂)
    (X : Matrix (Fin t → α) (Fin t → α) ℂ) :
    liftTwirl t e (liftTwirl t e X) = liftTwirl t e X := by
  ext x y
  let u : Fin t → β₁ := fun k => (e (x k)).1
  let r₁ : Fin t → β₂ := fun k => (e (x k)).2
  let v : Fin t → β₁ := fun k => (e (y k)).1
  let r₂ : Fin t → β₂ := fun k => (e (y k)).2
  have h1 : liftTwirl t e (liftTwirl t e X) x y =
      sliceMat e r₁ r₂ (liftTwirl t e (liftTwirl t e X)) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  have h2 : liftTwirl t e X x y = sliceMat e r₁ r₂ (liftTwirl t e X) u v := by
    simp [sliceMat, u, r₁, v, r₂]
  rw [h1, h2, sliceMat_liftTwirl, sliceMat_liftTwirl, twirl_idem]

/-- Convert a linear map on `Matrix I I ℂ` into an endomorphism of `MatEucl I`. -/
def toEuclOp {I : Type*} [Fintype I] (T : Matrix I I ℂ →ₗ[ℂ] Matrix I I ℂ) :
    Module.End ℂ (MatEucl I) :=
  matToEucl.toLinearMap.comp (T.comp matToEucl.symm.toLinearMap)

lemma toEuclOp_apply {I : Type*} [Fintype I] (T : Matrix I I ℂ →ₗ[ℂ] Matrix I I ℂ)
    (X : Matrix I I ℂ) :
    toEuclOp T (matToEucl X) = matToEucl (T X) := by
  simp [toEuclOp]

lemma isOrthoProj_toEuclOp {I : Type*} [Fintype I] (T : Matrix I I ℂ →ₗ[ℂ] Matrix I I ℂ)
    (hsymm : ∀ X Y, hsInner (T X) Y = hsInner X (T Y))
    (hidem : ∀ X, T (T X) = T X) :
    IsOrthoProj (toEuclOp T) := by
  refine ⟨fun u v => ?_, ?_⟩
  · have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
    have hv : v = matToEucl (matToEucl.symm v) := (matToEucl.apply_symm_apply v).symm
    conv_lhs => rw [hu, hv]
    conv_rhs => rw [hu, hv]
    rw [toEuclOp_apply, toEuclOp_apply, inner_matToEucl, inner_matToEucl, hsymm]
  · apply LinearMap.ext
    intro u
    have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
    rw [LinearMap.comp_apply, hu, toEuclOp_apply, toEuclOp_apply, hidem]

/-- Splitting a register `Basis p` into two distinct sites `(s₀, s₁)` and the complement. -/
def splitTwoSites {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) :
    Basis p ≃ (Bit × Bit) × ({s : Site p // s ≠ s₀ ∧ s ≠ s₁} → Bit) where
  toFun x := ((x s₀, x s₁), fun s => x s.1)
  invFun p s :=
    if h0 : s = s₀ then p.1.1
    else if h1 : s = s₁ then p.1.2
    else p.2 ⟨s, h0, h1⟩
  left_inv x := by
    funext s
    by_cases h0 : s = s₀
    · subst h0; simp
    · by_cases h1 : s = s₁
      · subst h1; simp [h0]
      · simp [h0, h1]
  right_inv p := by
    apply Prod.ext
    · apply Prod.ext
      · simp
      · simp [hne.symm]
    · funext ⟨s, h0, h1⟩
      simp [h0, h1]

lemma embedGate_eq_liftMat {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) (g : GateMatrix) :
    embedGate s₀ s₁ g = liftMat (splitTwoSites s₀ s₁ hne) g := by
  ext x y
  dsimp only [embedGate, liftMat]
  have hiff : (∀ s : Site p, s ≠ s₀ → s ≠ s₁ → x s = y s) ↔
      ((splitTwoSites s₀ s₁ hne x).2 = (splitTwoSites s₀ s₁ hne y).2) := by
    constructor
    · intro h; funext ⟨s, h0, h1⟩; exact h s h0 h1
    · intro h s h0 h1; exact congrFun h ⟨s, h0, h1⟩
  by_cases h1 : ∀ s : Site p, s ≠ s₀ → s ≠ s₁ → x s = y s
  · rw [ite_eq_left_iff.mpr fun hn => absurd h1 hn,
      ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h1) hn]
    rfl
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h1,
      ite_eq_right_iff.mpr fun hp => absurd (hiff.mpr hp) h1]

lemma localTwirl_eq_liftTwirl (t : ℕ) {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    localTwirl t s₀ s₁ X = liftTwirl t (splitTwoSites s₀ s₁ hne) X := by
  ext x y
  simp only [localTwirl, liftTwirl, ← haarUnitary_bitProd_eq_gateLaw, embedGate_eq_liftMat s₀ s₁ hne]

def localTwirlLin (t : ℕ) {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) :
    Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ →ₗ[ℂ]
      Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ where
  toFun := localTwirl t s₀ s₁
  map_add' X Y := by simp only [localTwirl_eq_liftTwirl t s₀ s₁ hne, liftTwirl_add]
  map_smul' c X := by simp only [localTwirl_eq_liftTwirl t s₀ s₁ hne, liftTwirl_smul, RingHom.id_apply]

def localTwirlOp (t : ℕ) {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) :
    Module.End ℂ (MatEucl (Fin t → Basis p)) :=
  toEuclOp (localTwirlLin t s₀ s₁ hne)

lemma localTwirlOp_isOrthoProj (t : ℕ) {p : ℕ} (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) :
    IsOrthoProj (localTwirlOp t s₀ s₁ hne) :=
  isOrthoProj_toEuclOp (localTwirlLin t s₀ s₁ hne)
    (fun X Y => by
      change hsInner (localTwirl t s₀ s₁ X) Y = hsInner X (localTwirl t s₀ s₁ Y)
      simp only [localTwirl_eq_liftTwirl t s₀ s₁ hne, hsInner_liftTwirl_self_adjoint])
    (fun X => by
      change localTwirl t s₀ s₁ (localTwirl t s₀ s₁ X) = localTwirl t s₀ s₁ X
      simp only [localTwirl_eq_liftTwirl t s₀ s₁ hne, liftTwirl_idem])

lemma embedGate_comm_of_disjoint {p : ℕ} {s₀ s₁ s₂ s₃ : Site p}
    (h01 : s₀ ≠ s₁) (h23 : s₂ ≠ s₃)
    (h02 : s₀ ≠ s₂) (h03 : s₀ ≠ s₃) (h12 : s₁ ≠ s₂) (h13 : s₁ ≠ s₃)
    (g₁ g₂ : GateMatrix) :
    embedGate s₀ s₁ g₁ * embedGate s₂ s₃ g₂ = embedGate s₂ s₃ g₂ * embedGate s₀ s₁ g₁ := by
  ext x y
  simp only [Matrix.mul_apply, embedGate]
  -- Left sum collapses to `z` agreeing with `y` on `{s₀, s₁}` and `x` elsewhere
  let zL : Basis p := fun s => if s = s₀ then y s₀ else if s = s₁ then y s₁ else x s
  let zR : Basis p := fun s => if s = s₂ then y s₂ else if s = s₃ then y s₃ else x s
  by_cases hrest : ∀ s : Site p, s ≠ s₀ → s ≠ s₁ → s ≠ s₂ → s ≠ s₃ → x s = y s
  · have hL : (∑ z : Basis p,
        (if ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s then g₁ (x s₀, x s₁) (z s₀, z s₁) else 0) *
        (if ∀ s, s ≠ s₂ → s ≠ s₃ → z s = y s then g₂ (z s₂, z s₃) (y s₂, y s₃) else 0)) =
        g₁ (x s₀, x s₁) (y s₀, y s₁) * g₂ (x s₂, x s₃) (y s₂, y s₃) := by
      rw [Finset.sum_eq_single zL]
      · have hL1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = zL s := fun s hs0 hs1 => by simp [zL, hs0, hs1]
        have hL2 : ∀ s, s ≠ s₂ → s ≠ s₃ → zL s = y s := fun s hs2 hs3 => by
          by_cases hs0 : s = s₀
          · subst hs0; simp [zL]
          · by_cases hs1 : s = s₁
            · subst hs1; simp [zL, hs0]
            · simp [zL, hs0, hs1, hrest s hs0 hs1 hs2 hs3]
        rw [ite_eq_left_iff.mpr fun hn => absurd hL1 hn,
          ite_eq_left_iff.mpr fun hn => absurd hL2 hn]
        have hz0 : zL s₀ = y s₀ := by simp [zL]
        have hz1 : zL s₁ = y s₁ := by simp [zL, h01.symm]
        have hz2 : zL s₂ = x s₂ := by simp [zL, h02.symm, h12.symm]
        have hz3 : zL s₃ = x s₃ := by simp [zL, h03.symm, h13.symm]
        rw [hz0, hz1, hz2, hz3]
      · intro z _ hz
        by_cases h1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s
        · by_cases h2 : ∀ s, s ≠ s₂ → s ≠ s₃ → z s = y s
          · exfalso; apply hz; funext s
            by_cases hs0 : s = s₀
            · subst hs0; simp [zL, h2 s h02 h03]
            · by_cases hs1 : s = s₁
              · subst hs1; simp [zL, hs0, h2 s h12 h13]
              · simp [zL, hs0, hs1, (h1 s hs0 hs1).symm]
          · simp [h2]
        · simp [h1]
      · intro h; exact absurd (Finset.mem_univ zL) h
    have hR : (∑ z : Basis p,
        (if ∀ s, s ≠ s₂ → s ≠ s₃ → x s = z s then g₂ (x s₂, x s₃) (z s₂, z s₃) else 0) *
        (if ∀ s, s ≠ s₀ → s ≠ s₁ → z s = y s then g₁ (z s₀, z s₁) (y s₀, y s₁) else 0)) =
        g₂ (x s₂, x s₃) (y s₂, y s₃) * g₁ (x s₀, x s₁) (y s₀, y s₁) := by
      rw [Finset.sum_eq_single zR]
      · have hR1 : ∀ s, s ≠ s₂ → s ≠ s₃ → x s = zR s := fun s hs2 hs3 => by simp [zR, hs2, hs3]
        have hR2 : ∀ s, s ≠ s₀ → s ≠ s₁ → zR s = y s := fun s hs0 hs1 => by
          by_cases hs2 : s = s₂
          · subst hs2; simp [zR]
          · by_cases hs3 : s = s₃
            · subst hs3; simp [zR, hs2]
            · simp [zR, hs2, hs3, hrest s hs0 hs1 hs2 hs3]
        rw [ite_eq_left_iff.mpr fun hn => absurd hR1 hn,
          ite_eq_left_iff.mpr fun hn => absurd hR2 hn]
        have hz0 : zR s₀ = x s₀ := by simp [zR, h02, h03]
        have hz1 : zR s₁ = x s₁ := by simp [zR, h12, h13]
        have hz2 : zR s₂ = y s₂ := by simp [zR]
        have hz3 : zR s₃ = y s₃ := by simp [zR, h23.symm]
        rw [hz0, hz1, hz2, hz3]
      · intro z _ hz
        by_cases h1 : ∀ s, s ≠ s₂ → s ≠ s₃ → x s = z s
        · by_cases h2 : ∀ s, s ≠ s₀ → s ≠ s₁ → z s = y s
          · exfalso; apply hz; funext s
            by_cases hs2 : s = s₂
            · subst hs2; simp [zR, h2 s h02.symm h12.symm]
            · by_cases hs3 : s = s₃
              · subst hs3; simp [zR, hs2, h2 s h03.symm h13.symm]
              · simp [zR, hs2, hs3, (h1 s hs2 hs3).symm]
          · simp [h2]
        · simp [h1]
      · intro h; exact absurd (Finset.mem_univ zR) h
    rw [hL, hR, mul_comm]
  · push Not at hrest
    rcases hrest with ⟨s, hs0, hs1, hs2, hs3, hxy⟩
    have hL0 : (∑ z : Basis p,
        (if ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s then g₁ (x s₀, x s₁) (z s₀, z s₁) else 0) *
        (if ∀ s, s ≠ s₂ → s ≠ s₃ → z s = y s then g₂ (z s₂, z s₃) (y s₂, y s₃) else 0)) = 0 := by
      refine Finset.sum_eq_zero fun z _ => ?_
      by_cases h1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s
      · have h2 : ¬ ∀ s, s ≠ s₂ → s ≠ s₃ → z s = y s := fun h2 =>
          hxy ((h1 s hs0 hs1).trans (h2 s hs2 hs3))
        simp [h2]
      · simp [h1]
    have hR0 : (∑ z : Basis p,
        (if ∀ s, s ≠ s₂ → s ≠ s₃ → x s = z s then g₂ (x s₂, x s₃) (z s₂, z s₃) else 0) *
        (if ∀ s, s ≠ s₀ → s ≠ s₁ → z s = y s then g₁ (z s₀, z s₁) (y s₀, y s₁) else 0)) = 0 := by
      refine Finset.sum_eq_zero fun z _ => ?_
      by_cases h1 : ∀ s, s ≠ s₂ → s ≠ s₃ → x s = z s
      · have h2 : ¬ ∀ s, s ≠ s₀ → s ≠ s₁ → z s = y s := fun h2 =>
          hxy ((h1 s hs2 hs3).trans (h2 s hs0 hs1))
        simp [h2]
      · simp [h1]
    rw [hL0, hR0]

lemma localTwirl_comm_of_disjoint (t : ℕ) {p : ℕ} {s₀ s₁ s₂ s₃ : Site p}
    (h01 : s₀ ≠ s₁) (h23 : s₂ ≠ s₃)
    (h02 : s₀ ≠ s₂) (h03 : s₀ ≠ s₃) (h12 : s₁ ≠ s₂) (h13 : s₁ ≠ s₃)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    localTwirl t s₀ s₁ (localTwirl t s₂ s₃ X) = localTwirl t s₂ s₃ (localTwirl t s₀ s₁ X) := by
  have hcont_embed : ∀ (a b : Site p), Continuous (fun g : Gate => embedGate a b g.val) := by
    intro a b
    refine continuous_pi fun x => continuous_pi fun y => ?_
    dsimp only [embedGate]
    by_cases h : ∀ s, s ≠ a → s ≠ b → x s = y s
    · have heq : (fun g : Gate => if ∀ s, s ≠ a → s ≠ b → x s = y s then
          g.val (x a, x b) (y a, y b) else 0) = (fun g : Gate => g.val (x a, x b) (y a, y b)) :=
        funext fun g => ite_eq_left_iff.mpr fun hn => absurd h hn
      rw [heq]
      exact (continuous_apply (y a, y b)).comp
        ((continuous_apply (x a, x b)).comp
          (continuous_subtype_val : Continuous (fun g : Gate => g.val)))
    · have heq : (fun g : Gate => if ∀ s, s ≠ a → s ≠ b → x s = y s then
          g.val (x a, x b) (y a, y b) else 0) = fun _ => 0 :=
        funext fun g => ite_eq_right_iff.mpr fun hp => absurd hp h
      rw [heq]; exact continuous_const
  have hpull : ∀ (a b c d : Site p) (Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ)
      (x y : Fin t → Basis p),
      localTwirl t a b (localTwirl t c d Y) x y =
        ∫ g₁ : Gate, ∫ g₂ : Gate,
          ((tensorPow t (embedGate a b g₁.val))ᴴ *
            ((tensorPow t (embedGate c d g₂.val))ᴴ * Y * tensorPow t (embedGate c d g₂.val)) *
            tensorPow t (embedGate a b g₁.val)) x y
          ∂(gateLaw : Measure Gate) ∂(gateLaw : Measure Gate) := by
    intro a b c d Y x y
    dsimp only [localTwirl]
    refine integral_congr_ae (Filter.Eventually.of_forall fun g₁ => ?_)
    have hcont2 : ∀ z w, Continuous (fun g₂ : Gate =>
        ((tensorPow t (embedGate c d g₂.val))ᴴ * Y * tensorPow t (embedGate c d g₂.val)) z w) := by
      intro z w
      have hT : Continuous (fun g₂ : Gate => tensorPow t (embedGate c d g₂.val)) :=
        (tensorPow_continuous t).comp (hcont_embed c d)
      exact (continuous_apply w).comp ((continuous_apply z).comp ((hT.star.mul continuous_const).mul hT))
    have hint2 : ∀ z w, Integrable (fun g₂ : Gate =>
        ((tensorPow t (embedGate c d g₂.val))ᴴ * Y * tensorPow t (embedGate c d g₂.val)) z w)
        (gateLaw : Measure Gate) := fun z w =>
      (hcont2 z w).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    let A := (tensorPow t (embedGate a b g₁.val))ᴴ
    let B := tensorPow t (embedGate a b g₁.val)
    have h1 : ∀ w, (A * localTwirl t c d Y) x w =
        ∫ g₂ : Gate, (A * ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
          tensorPow t (embedGate c d g₂.val))) x w ∂(gateLaw : Measure Gate) := by
      intro w
      change (∑ z, A x z * ∫ g₂, ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
          tensorPow t (embedGate c d g₂.val)) z w ∂(gateLaw : Measure Gate)) =
        ∫ g₂, (∑ z, A x z * ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
          tensorPow t (embedGate c d g₂.val)) z w) ∂(gateLaw : Measure Gate)
      simp_rw [← integral_const_mul]
      rw [← integral_finsetSum _ fun z _ => (hint2 z w).const_mul _]
    have hint_w : ∀ w, Integrable (fun g₂ : Gate =>
        (A * ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
          tensorPow t (embedGate c d g₂.val))) x w * B w y) (gateLaw : Measure Gate) := fun w =>
      (integrable_finsetSum _ fun z _ => (hint2 z w).const_mul _).mul_const _
    have h2 : (∑ w, (A * localTwirl t c d Y) x w * B w y) =
        ∑ w, ∫ g₂ : Gate, (A * ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
          tensorPow t (embedGate c d g₂.val))) x w * B w y ∂(gateLaw : Measure Gate) :=
      Finset.sum_congr rfl fun w _ => by rw [h1 w, ← integral_mul_const]
    change (∑ w, (A * localTwirl t c d Y) x w * B w y) =
      ∫ g₂, (∑ w, (A * ((tensorPow t (embedGate c d g₂.val))ᴴ * Y *
        tensorPow t (embedGate c d g₂.val))) x w * B w y) ∂(gateLaw : Measure Gate)
    rw [h2, ← integral_finsetSum _ fun w _ => hint_w w]
  ext x y
  rw [hpull s₀ s₁ s₂ s₃ X x y, hpull s₂ s₃ s₀ s₁ X x y]
  have hcont_pair : Continuous (fun p : Gate × Gate =>
      ((tensorPow t (embedGate s₀ s₁ p.1.val))ᴴ *
        ((tensorPow t (embedGate s₂ s₃ p.2.val))ᴴ * X * tensorPow t (embedGate s₂ s₃ p.2.val)) *
        tensorPow t (embedGate s₀ s₁ p.1.val)) x y) := by
    have hT1 : Continuous (fun p : Gate × Gate => tensorPow t (embedGate s₀ s₁ p.1.val)) :=
      (tensorPow_continuous t).comp ((hcont_embed s₀ s₁).comp continuous_fst)
    have hT2 : Continuous (fun p : Gate × Gate => tensorPow t (embedGate s₂ s₃ p.2.val)) :=
      (tensorPow_continuous t).comp ((hcont_embed s₂ s₃).comp continuous_snd)
    exact (continuous_apply y).comp ((continuous_apply x).comp
      ((hT1.star.mul ((hT2.star.mul continuous_const).mul hT2)).mul hT1))
  have hint_pair : Integrable (Function.uncurry fun g₁ g₂ : Gate =>
      ((tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ *
        ((tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ * X * tensorPow t (embedGate s₂ s₃ g₂.val)) *
        tensorPow t (embedGate s₀ s₁ g₁.val)) x y)
      ((gateLaw : Measure Gate).prod (gateLaw : Measure Gate)) :=
    hcont_pair.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  rw [integral_integral_swap hint_pair]
  refine integral_congr_ae (Filter.Eventually.of_forall fun g₂ =>
    integral_congr_ae (Filter.Eventually.of_forall fun g₁ => ?_))
  have hcomm := embedGate_comm_of_disjoint h01 h23 h02 h03 h12 h13 g₁.val g₂.val
  have hcommH : (embedGate s₀ s₁ g₁.val)ᴴ * (embedGate s₂ s₃ g₂.val)ᴴ =
      (embedGate s₂ s₃ g₂.val)ᴴ * (embedGate s₀ s₁ g₁.val)ᴴ := by
    rw [← Matrix.conjTranspose_mul, ← hcomm, Matrix.conjTranspose_mul]
  have hTcomm : tensorPow t (embedGate s₀ s₁ g₁.val) * tensorPow t (embedGate s₂ s₃ g₂.val) =
      tensorPow t (embedGate s₂ s₃ g₂.val) * tensorPow t (embedGate s₀ s₁ g₁.val) := by
    rw [← tensorPow_mul, hcomm, tensorPow_mul]
  have hTcommH : (tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ * (tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ =
      (tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ * (tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ := by
    rw [tensorPow_conjTranspose, tensorPow_conjTranspose, ← tensorPow_mul, hcommH, tensorPow_mul]
  have hmat : (tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ *
      ((tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ * X * tensorPow t (embedGate s₂ s₃ g₂.val)) *
      tensorPow t (embedGate s₀ s₁ g₁.val) =
      (tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ *
      ((tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ * X * tensorPow t (embedGate s₀ s₁ g₁.val)) *
      tensorPow t (embedGate s₂ s₃ g₂.val) := by
    calc _ = ((tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ * (tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ) *
              X * (tensorPow t (embedGate s₂ s₃ g₂.val) * tensorPow t (embedGate s₀ s₁ g₁.val)) := by
            simp [Matrix.mul_assoc]
      _ = ((tensorPow t (embedGate s₂ s₃ g₂.val))ᴴ * (tensorPow t (embedGate s₀ s₁ g₁.val))ᴴ) *
              X * (tensorPow t (embedGate s₀ s₁ g₁.val) * tensorPow t (embedGate s₂ s₃ g₂.val)) := by
            rw [hTcommH, ← hTcomm]
      _ = _ := by simp [Matrix.mul_assoc]
  dsimp only
  rw [hmat]

end TensorLift

end

end NoisyBrickwork
end Mod_Sec3_BrickworkGap

section Mod_Sec3c_FourQubit
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 3C: Layer Twirl Factorization & 4-Qubit Local Knabe Gap -/

section LayerTwirlFactorization

lemma layerSite_mod_two (p par : ℕ) :
    layerSite p par = layerSite p (par % 2) := by
  unfold layerSite
  simp

lemma layerSite_pair_ne (p par : ℕ) (j : Fin (p + 1)) :
    layerSite p par (j, 0) ≠ layerSite p par (j, 1) := by
  intro h
  have := (layerSite p par).injective h
  simp at this

lemma layerSite_pair_disjoint (p par : ℕ) {j k : Fin (p + 1)} (hjk : j ≠ k) :
    layerSite p par (j, 0) ≠ layerSite p par (k, 0) ∧
    layerSite p par (j, 0) ≠ layerSite p par (k, 1) ∧
    layerSite p par (j, 1) ≠ layerSite p par (k, 0) ∧
    layerSite p par (j, 1) ≠ layerSite p par (k, 1) := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro h <;> exact hjk (congrArg Prod.fst ((layerSite p par).injective h))

/-- Partial layer operator applying gates only on cells `j ∈ S`. -/
def layerSubOp {p : ℕ} (par : ℕ) (S : Finset (Fin (p + 1))) (gates : Fin (p + 1) → Gate) :
    RegisterMatrix p :=
  fun x y =>
    if ∀ j : Fin (p + 1), j ∉ S →
        x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
        x (layerSite p par (j, 1)) = y (layerSite p par (j, 1)) then
      ∏ j ∈ S, (gates j).val
        (x (layerSite p par (j, 0)), x (layerSite p par (j, 1)))
        (y (layerSite p par (j, 0)), y (layerSite p par (j, 1)))
    else 0

lemma layerSubOp_empty {p : ℕ} (par : ℕ) (gates : Fin (p + 1) → Gate) :
    layerSubOp par ∅ gates = 1 := by
  ext x y
  simp only [layerSubOp, Finset.notMem_empty, not_false_eq_true, forall_true_left, Finset.prod_empty,
    Matrix.one_apply]
  have hiff : (∀ j : Fin (p + 1), x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
      x (layerSite p par (j, 1)) = y (layerSite p par (j, 1))) ↔ x = y := by
    constructor
    · intro h; funext s
      let jb := (layerSite p par).symm s
      have hs : layerSite p par jb = s := (layerSite p par).apply_symm_apply s
      rw [← hs]
      rcases jb with ⟨j, b⟩
      fin_cases b
      · exact (h j).1
      · exact (h j).2
    · intro h j; rw [h]; exact ⟨rfl, rfl⟩
  by_cases h : x = y
  · rw [ite_eq_left_iff.mpr fun hn => absurd (hiff.mpr h) hn,
      ite_eq_left_iff.mpr fun hn => absurd h hn]
  · rw [ite_eq_right_iff.mpr fun hp => absurd (hiff.mp hp) h,
      ite_eq_right_iff.mpr fun hp => absurd hp h]

lemma layerSubOp_univ {p : ℕ} (par : ℕ) (gates : Fin (p + 1) → Gate) :
    layerSubOp par Finset.univ gates = layerOperator par gates := by
  ext x y
  simp [layerSubOp, layerOperator]

lemma layerSubOp_insert {p : ℕ} (par : ℕ) (a : Fin (p + 1)) (S : Finset (Fin (p + 1)))
    (ha : a ∉ S) (gates : Fin (p + 1) → Gate) :
    layerSubOp par (insert a S) gates =
      embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) (gates a).val *
        layerSubOp par S gates := by
  ext x y
  rw [Matrix.mul_apply]
  dsimp only [layerSubOp, embedGate]
  let s₀ := layerSite p par (a, 0)
  let s₁ := layerSite p par (a, 1)
  have h01 : s₀ ≠ s₁ := layerSite_pair_ne p par a
  let z₀ : Basis p := fun s => if s = s₀ then y s₀ else if s = s₁ then y s₁ else x s
  by_cases hout : ∀ j : Fin (p + 1), j ∉ insert a S →
      x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
      x (layerSite p par (j, 1)) = y (layerSite p par (j, 1))
  · rw [ite_eq_left_iff.mpr fun hn => absurd hout hn, Finset.prod_insert ha]
    symm
    rw [Finset.sum_eq_single z₀]
    · have h1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z₀ s := fun s hs0 hs1 => by simp [z₀, hs0, hs1]
      have h2 : ∀ j : Fin (p + 1), j ∉ S →
          z₀ (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
          z₀ (layerSite p par (j, 1)) = y (layerSite p par (j, 1)) := by
        intro j hj
        by_cases hja : j = a
        · subst hja; exact ⟨by simp [z₀, s₀], by simp [z₀, s₀, s₁, h01.symm]⟩
        · have hd := layerSite_pair_disjoint p par hja
          have hjout := hout j (by simp [hja, hj])
          exact ⟨by simp [z₀, s₀, s₁, hd.1, hd.2.1, hjout.1],
            by simp [z₀, s₀, s₁, hd.2.2.1, hd.2.2.2, hjout.2]⟩
      rw [ite_eq_left_iff.mpr fun hn => absurd h1 hn,
        ite_eq_left_iff.mpr fun hn => absurd h2 hn]
      have hz0 : z₀ s₀ = y s₀ := by simp [z₀]
      have hz1 : z₀ s₁ = y s₁ := by simp [z₀, h01.symm]
      rw [hz0, hz1]
      congr 1
      refine Finset.prod_congr rfl fun j hj => ?_
      have hja : j ≠ a := fun h => ha (h ▸ hj)
      have hd := layerSite_pair_disjoint p par hja
      have hzj0 : z₀ (layerSite p par (j, 0)) = x (layerSite p par (j, 0)) := by
        simp [z₀, s₀, s₁, hd.1, hd.2.1]
      have hzj1 : z₀ (layerSite p par (j, 1)) = x (layerSite p par (j, 1)) := by
        simp [z₀, s₀, s₁, hd.2.2.1, hd.2.2.2]
      rw [hzj0, hzj1]
    · intro z _ hz
      by_cases h1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s
      · by_cases h2 : ∀ j : Fin (p + 1), j ∉ S →
            z (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
            z (layerSite p par (j, 1)) = y (layerSite p par (j, 1))
        · exfalso; apply hz; funext s
          by_cases hs0 : s = s₀
          · subst hs0; simp only [z₀, ↓reduceIte]; exact (h2 a ha).1
          · by_cases hs1 : s = s₁
            · subst hs1; simp only [z₀, hs0, ↓reduceIte]; exact (h2 a ha).2
            · simp [z₀, hs0, hs1, (h1 s hs0 hs1).symm]
        · rw [ite_eq_right_iff.mpr fun hp => absurd hp h2, mul_zero]
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h1, zero_mul]
    · intro h; exact absurd (Finset.mem_univ z₀) h
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp hout]
    symm
    refine Finset.sum_eq_zero fun z _ => ?_
    by_cases h1 : ∀ s, s ≠ s₀ → s ≠ s₁ → x s = z s
    · have h2 : ¬ ∀ j : Fin (p + 1), j ∉ S →
          z (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
          z (layerSite p par (j, 1)) = y (layerSite p par (j, 1)) := by
        intro h2; apply hout; intro j hj
        have hja : j ≠ a := fun h => hj (by simp [h])
        have hjS : j ∉ S := fun h => hj (by simp [h])
        have hd := layerSite_pair_disjoint p par hja
        exact ⟨(h1 _ hd.1 hd.2.1).trans (h2 j hjS).1,
          (h1 _ hd.2.2.1 hd.2.2.2).trans (h2 j hjS).2⟩
      rw [ite_eq_right_iff.mpr fun hp => absurd hp h2, mul_zero]
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp h1, zero_mul]

lemma layerSubOp_depends_only_on_S {p : ℕ} (par : ℕ) (S : Finset (Fin (p + 1)))
    (g₁ g₂ : Fin (p + 1) → Gate) (h : ∀ j ∈ S, g₁ j = g₂ j) :
    layerSubOp par S g₁ = layerSubOp par S g₂ := by
  ext x y
  dsimp only [layerSubOp]
  split_ifs
  · refine Finset.prod_congr rfl fun j hj => by rw [h j hj]
  · rfl

lemma continuous_layerSubOp {p : ℕ} (par : ℕ) (S : Finset (Fin (p + 1))) :
    Continuous (fun gates : Fin (p + 1) → Gate => layerSubOp par S gates) := by
  refine continuous_pi fun x => continuous_pi fun y => ?_
  dsimp only [layerSubOp]
  by_cases h : ∀ j : Fin (p + 1), j ∉ S →
      x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
      x (layerSite p par (j, 1)) = y (layerSite p par (j, 1))
  · have heq : (fun gates : Fin (p + 1) → Gate =>
        if ∀ j, j ∉ S → x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
          x (layerSite p par (j, 1)) = y (layerSite p par (j, 1)) then
          ∏ j ∈ S, (gates j).val (x (layerSite p par (j, 0)), x (layerSite p par (j, 1)))
            (y (layerSite p par (j, 0)), y (layerSite p par (j, 1))) else 0) =
        fun gates => ∏ j ∈ S, (gates j).val (x (layerSite p par (j, 0)), x (layerSite p par (j, 1)))
          (y (layerSite p par (j, 0)), y (layerSite p par (j, 1))) :=
      funext fun _ => ite_eq_left_iff.mpr fun hn => absurd h hn
    rw [heq]
    refine continuous_finsetProd S fun j _ => ?_
    exact (continuous_apply _).comp ((continuous_apply _).comp
      ((continuous_subtype_val : Continuous (fun g : Gate => g.val)).comp (continuous_apply j)))
  · have heq : (fun gates : Fin (p + 1) → Gate =>
        if ∀ j, j ∉ S → x (layerSite p par (j, 0)) = y (layerSite p par (j, 0)) ∧
          x (layerSite p par (j, 1)) = y (layerSite p par (j, 1)) then
          ∏ j ∈ S, (gates j).val (x (layerSite p par (j, 0)), x (layerSite p par (j, 1)))
            (y (layerSite p par (j, 0)), y (layerSite p par (j, 1))) else 0) = fun _ => 0 :=
      funext fun _ => ite_eq_right_iff.mpr fun hp => absurd hp h
    rw [heq]; exact continuous_const

/-- Commutativity of local twirl operators across distinct cells in the same brickwork layer. -/
lemma layerLocalTwirl_pairwise_comm (t : ℕ) {p : ℕ} (par : ℕ) :
    ((Finset.univ : Finset (Fin (p + 1))) : Set (Fin (p + 1))).Pairwise
      (Function.onFun Commute fun j : Fin (p + 1) =>
        localTwirlOp t (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j)) := by
  intro j _ k _ hjk
  apply LinearMap.ext; intro u
  have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
  rw [Module.End.mul_apply, Module.End.mul_apply, hu]
  dsimp only [localTwirlOp]
  rw [toEuclOp_apply, toEuclOp_apply, toEuclOp_apply, toEuclOp_apply]
  refine congrArg matToEucl ?_
  have hd := layerSite_pair_disjoint p par hjk
  exact localTwirl_comm_of_disjoint t (layerSite_pair_ne p par j) (layerSite_pair_ne p par k)
    hd.1 hd.2.1 hd.2.2.1 hd.2.2.2 (matToEucl.symm u)

def layerSubTwirl (t : ℕ) {p : ℕ} (par : ℕ) (S : Finset (Fin (p + 1)))
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ :=
  fun x y => ∫ gates : Fin (p + 1) → Gate,
    ((tensorPow t (layerSubOp par S gates))ᴴ * X * tensorPow t (layerSubOp par S gates)) x y
      ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate))

/-- Layer `t`-copy twirl equals the commuting product of all cell `localTwirlOp`s in that layer! -/
theorem layerTwirl_eq_noncommProd (t : ℕ) {p : ℕ} (par : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    matToEucl (layerTwirl t par X) =
      (Finset.univ.noncommProd
        (fun j : Fin (p + 1) =>
          localTwirlOp t (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j))
        (layerLocalTwirl_pairwise_comm t par)) (matToEucl X) := by
  let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin t → Basis p)) := fun j =>
    localTwirlOp t (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j)
  have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
    fun S => (layerLocalTwirl_pairwise_comm t par).mono (Finset.subset_univ S)
  have hsub : ∀ (S : Finset (Fin (p + 1))) (Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ),
      matToEucl (layerSubTwirl t par S Y) =
      (S.noncommProd Pj (hcomm S)) (matToEucl Y) := by
    intro S
    induction S using Finset.induction_on with
    | empty =>
      intro Y
      rw [Finset.noncommProd_empty, Module.End.one_apply]
      refine congrArg matToEucl ?_
      ext x y
      dsimp only [layerSubTwirl]
      have hpt : ∀ gates : Fin (p + 1) → Gate,
          ((tensorPow t (layerSubOp par ∅ gates))ᴴ * Y * tensorPow t (layerSubOp par ∅ gates)) x y = Y x y := by
        intro gates
        have hm : (tensorPow t (layerSubOp par ∅ gates))ᴴ * Y * tensorPow t (layerSubOp par ∅ gates) = Y := by
          rw [layerSubOp_empty, tensorPow_one, Matrix.conjTranspose_one, Matrix.one_mul, Matrix.mul_one]
        exact congrFun (congrFun hm x) y
      rw [integral_congr_ae (Filter.Eventually.of_forall hpt), integral_const]
      simp
    | insert a S ha ih =>
      intro Y
      rw [Finset.noncommProd_insert_of_notMem S a Pj (hcomm (insert a S)) ha, Module.End.mul_apply,
        ← ih Y]
      dsimp only [Pj, localTwirlOp]
      rw [toEuclOp_apply]
      refine congrArg matToEucl ?_
      ext x y
      dsimp only [layerSubTwirl, localTwirlLin, LinearMap.coe_mk, AddHom.coe_mk, localTwirl]
      have hcont_all : Continuous (fun gates : Fin (p + 1) → Gate =>
          ((tensorPow t (layerSubOp par (insert a S) gates))ᴴ * Y *
            tensorPow t (layerSubOp par (insert a S) gates)) x y) := by
        have hT : Continuous (fun gates : Fin (p + 1) → Gate =>
            tensorPow t (layerSubOp par (insert a S) gates)) :=
          (tensorPow_continuous t).comp (continuous_layerSubOp par (insert a S))
        exact (continuous_apply y).comp ((continuous_apply x).comp
          ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => Y)).matrix_mul hT))
      rw [integral_pi_split_one a _ hcont_all]
      -- Pull the `g_a` integral outside using Fubini `integral_integral_swap`
      let μ_rest : Measure ({i : Fin (p + 1) // i ≠ a} → Gate) :=
        Measure.pi fun _ => (gateLaw : Measure Gate)
      let upd : ({i : Fin (p + 1) // i ≠ a} → Gate) → Gate → (Fin (p + 1) → Gate) :=
        fun g_rest g_a i => if h : i = a then g_a else g_rest ⟨i, h⟩
      have hcont_upd : Continuous (fun p : ({i : Fin (p + 1) // i ≠ a} → Gate) × Gate =>
          upd p.1 p.2) := by
        refine continuous_pi fun i => ?_
        dsimp only [upd]
        by_cases hia : i = a
        · simp only [hia, ↓reduceDIte]; exact continuous_snd
        · simp only [hia, ↓reduceDIte]
          exact (continuous_apply (⟨i, hia⟩ : {i // i ≠ a})).comp continuous_fst
      have hint_pair : Integrable (Function.uncurry fun g_rest g_a =>
          ((tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a))) x y)
          (μ_rest.prod (gateLaw : Measure Gate)) :=
        (hcont_all.comp hcont_upd).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      rw [integral_integral_swap hint_pair]
      refine integral_congr_ae (Filter.Eventually.of_forall fun g_a => ?_)
      -- Now simplify the inner integral over `g_rest` vs the full `Measure.pi` integral for `S`
      let A := (tensorPow t (embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) g_a.val))ᴴ
      let B := tensorPow t (embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) g_a.val)
      have hfactor : ∀ g_rest : {i : Fin (p + 1) // i ≠ a} → Gate,
          ((tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a))) x y =
          (A * ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par S (upd g_rest g_a))) * B) x y := by
        intro g_rest
        have hga : upd g_rest g_a a = g_a := by simp [upd]
        have hins := layerSubOp_insert par a S ha (upd g_rest g_a)
        rw [hga] at hins
        have hT : tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)) =
            B * tensorPow t (layerSubOp par S (upd g_rest g_a)) := by
          rw [hins, tensorPow_mul]
        -- Note: `embedGate` and `layerSubOp par S` commute, so `B * T_S = T_S * B`!
        have hcomm_sub : embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) g_a.val *
            layerSubOp par S (upd g_rest g_a) =
            layerSubOp par S (upd g_rest g_a) *
              embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) g_a.val := by
          -- Induction on S using `layerSubOp_insert` and `embedGate_comm_of_disjoint`
          clear ih hins hT hcont_all hint_pair
          induction S using Finset.induction_on with
          | empty => simp [layerSubOp_empty]
          | insert b T hb ihT =>
            have hba : b ≠ a := fun h => ha (h ▸ Finset.mem_insert_self b T)
            have haT : a ∉ T := fun h => ha (Finset.mem_insert_of_mem h)
            have hd := layerSite_pair_disjoint p par hba.symm
            rw [layerSubOp_insert par b T hb, ← Matrix.mul_assoc,
              embedGate_comm_of_disjoint (layerSite_pair_ne p par a) (layerSite_pair_ne p par b)
                hd.1 hd.2.1 hd.2.2.1 hd.2.2.2,
              Matrix.mul_assoc, ihT haT, ← Matrix.mul_assoc]
        have hT' : tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)) =
            tensorPow t (layerSubOp par S (upd g_rest g_a)) * B := by
          rw [hins, hcomm_sub, tensorPow_mul]
        have hm : (tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par (insert a S) (upd g_rest g_a)) =
          A * ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par S (upd g_rest g_a))) * B := by
          rw [hT', Matrix.conjTranspose_mul]
          dsimp only [A, B]
          simp only [Matrix.mul_assoc]
        exact congrFun (congrFun hm x) y
      simp_rw [hfactor]
      -- Pull `A * · * B` outside the `μ_rest` integral, then recognize the `μ_rest` integral as full `Measure.pi`
      have hconst_in_a : ∀ (z w : Fin t → Basis p),
          (∫ g_rest : {i : Fin (p + 1) // i ≠ a} → Gate,
            ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
              tensorPow t (layerSubOp par S (upd g_rest g_a))) z w ∂μ_rest) =
          ∫ gates : Fin (p + 1) → Gate,
            ((tensorPow t (layerSubOp par S gates))ᴴ * Y *
              tensorPow t (layerSubOp par S gates)) z w
            ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate)) := by
        intro z w
        have hcontS : Continuous (fun gates : Fin (p + 1) → Gate =>
            ((tensorPow t (layerSubOp par S gates))ᴴ * Y *
              tensorPow t (layerSubOp par S gates)) z w) := by
          have hT : Continuous (fun gates : Fin (p + 1) → Gate => tensorPow t (layerSubOp par S gates)) :=
            (tensorPow_continuous t).comp (continuous_layerSubOp par S)
          exact (continuous_apply w).comp ((continuous_apply z).comp
            ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => Y)).matrix_mul hT))
        rw [integral_pi_split_one a _ hcontS]
        refine integral_congr_ae (Filter.Eventually.of_forall fun g_rest => ?_)
        have hindep : ∀ g_a' : Gate,
            ((tensorPow t (layerSubOp par S (upd g_rest g_a')))ᴴ * Y *
              tensorPow t (layerSubOp par S (upd g_rest g_a'))) z w =
            ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
              tensorPow t (layerSubOp par S (upd g_rest g_a))) z w := fun g_a' => by
          have heq : layerSubOp par S (upd g_rest g_a') = layerSubOp par S (upd g_rest g_a) :=
            layerSubOp_depends_only_on_S par S _ _ fun j hj => by
              have hja : j ≠ a := fun h => ha (h ▸ hj)
              simp [upd, hja]
          have hm : (tensorPow t (layerSubOp par S (upd g_rest g_a')))ᴴ * Y *
              tensorPow t (layerSubOp par S (upd g_rest g_a')) =
            (tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
              tensorPow t (layerSubOp par S (upd g_rest g_a)) := by rw [heq]
          exact congrFun (congrFun hm z) w
        change ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par S (upd g_rest g_a))) z w =
          ∫ g_a' : Gate, ((tensorPow t (layerSubOp par S (upd g_rest g_a')))ᴴ * Y *
            tensorPow t (layerSubOp par S (upd g_rest g_a'))) z w ∂(gateLaw : Measure Gate)
        rw [integral_congr_ae (Filter.Eventually.of_forall hindep), integral_const]
        simp
      have hintS_rest : ∀ z w, Integrable (fun g_rest : {i : Fin (p + 1) // i ≠ a} → Gate =>
          ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
            tensorPow t (layerSubOp par S (upd g_rest g_a))) z w) μ_rest := by
        intro z w
        have hT : Continuous (fun g_rest : {i : Fin (p + 1) // i ≠ a} → Gate =>
            tensorPow t (layerSubOp par S (upd g_rest g_a))) :=
          (tensorPow_continuous t).comp ((continuous_layerSubOp par S).comp
            (hcont_upd.comp (continuous_id.prodMk continuous_const)))
        exact ((continuous_apply w).comp ((continuous_apply z).comp
          ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => Y)).matrix_mul hT))).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
      -- Expand `(A * (∫ ...) * B) x y` and pull sums inside `∫`
      change (∫ g_rest, (∑ w, (∑ z, A x z * ((tensorPow t (layerSubOp par S (upd g_rest g_a)))ᴴ * Y *
          tensorPow t (layerSubOp par S (upd g_rest g_a))) z w) * B w y) ∂μ_rest) =
        ∑ w, (∑ z, A x z * (∫ gates, ((tensorPow t (layerSubOp par S gates))ᴴ * Y *
          tensorPow t (layerSubOp par S gates)) z w
          ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate)))) * B w y
      rw [integral_finsetSum _ fun w _ =>
        (integrable_finsetSum _ fun z _ => (hintS_rest z w).const_mul _).mul_const _]
      refine Finset.sum_congr rfl fun w _ => ?_
      rw [integral_mul_const, integral_finsetSum _ fun z _ => (hintS_rest z w).const_mul _]
      congr 1
      refine Finset.sum_congr rfl fun z _ => ?_
      rw [integral_const_mul, hconst_in_a z w]
  have hU := hsub Finset.univ X
  have heq_univ : layerSubTwirl t par Finset.univ X = layerTwirl t par X := by
    ext x y
    dsimp only [layerSubTwirl, layerTwirl]
    refine integral_congr_ae (Filter.Eventually.of_forall fun gates => ?_)
    have hm : (tensorPow t (layerSubOp par Finset.univ gates))ᴴ * X *
        tensorPow t (layerSubOp par Finset.univ gates) =
      (tensorPow t (layerOperator (p := p) par gates))ᴴ * X *
        tensorPow t (layerOperator (p := p) par gates) := by
      rw [layerSubOp_univ]
    exact congrFun (congrFun hm x) y
  rw [heq_univ] at hU
  exact hU

def layerTwirlLin (t : ℕ) {p : ℕ} (par : ℕ) :
    Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ →ₗ[ℂ]
      Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ where
  toFun := layerTwirl t par
  map_add' X Y := by
    apply matToEucl.injective
    rw [map_add, layerTwirl_eq_noncommProd, layerTwirl_eq_noncommProd, layerTwirl_eq_noncommProd,
      map_add, map_add]
  map_smul' c X := by
    apply matToEucl.injective
    rw [RingHom.id_apply, map_smul, layerTwirl_eq_noncommProd, layerTwirl_eq_noncommProd,
      map_smul, map_smul]

def layerTwirlOp (t : ℕ) {p : ℕ} (par : ℕ) :
    Module.End ℂ (MatEucl (Fin t → Basis p)) :=
  toEuclOp (layerTwirlLin t par)

lemma layerTwirlOp_eq_noncommProd (t : ℕ) {p : ℕ} (par : ℕ) :
    layerTwirlOp t par =
      Finset.univ.noncommProd
        (fun j : Fin (p + 1) =>
          localTwirlOp t (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j))
        (layerLocalTwirl_pairwise_comm t par) := by
  apply LinearMap.ext; intro u
  have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
  rw [hu, layerTwirlOp, toEuclOp_apply]
  exact layerTwirl_eq_noncommProd t par (matToEucl.symm u)

lemma layerTwirlOp_isOrthoProj (t : ℕ) {p : ℕ} (par : ℕ) :
    IsOrthoProj (layerTwirlOp t (p := p) par) := by
  rw [layerTwirlOp_eq_noncommProd]
  exact isOrthoProj_finset_prod Finset.univ _
    (fun j _ => localTwirlOp_isOrthoProj t _ _ (layerSite_pair_ne p par j))
    (layerLocalTwirl_pairwise_comm t par)

lemma layerTwirl_mod_two (t : ℕ) {p : ℕ} (par : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    layerTwirl t par X = layerTwirl t (par % 2) X := by
  ext x y
  dsimp only [layerTwirl]
  refine integral_congr_ae (Filter.Eventually.of_forall fun gates => ?_)
  have hop : layerOperator (p := p) par gates = layerOperator (p := p) (par % 2) gates := by
    ext u v
    simp only [layerOperator, layerSite_mod_two p par]
  have hm : (tensorPow t (layerOperator (p := p) par gates))ᴴ * X *
      tensorPow t (layerOperator (p := p) par gates) =
    (tensorPow t (layerOperator (p := p) (par % 2) gates))ᴴ * X *
      tensorPow t (layerOperator (p := p) (par % 2) gates) := by rw [hop]
  exact congrFun (congrFun hm x) y

lemma layerTwirl_eq_forward (t : ℕ) {p : ℕ} (par : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) (x y : Fin t → Basis p) :
    layerTwirl t par X x y =
      ∫ gates : Fin (p + 1) → Gate,
        (tensorPow t (layerOperator (p := p) par gates) * X *
          (tensorPow t (layerOperator (p := p) par gates))ᴴ) x y
        ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate)) := by
  let invMap : (Fin (p + 1) → Gate) → (Fin (p + 1) → Gate) := fun gates j => (gates j)⁻¹
  have hmp : MeasurePreserving invMap
      (Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate))
      (Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate)) := by
    have hmeas : Measurable invMap := measurable_pi_iff.mpr fun j => continuous_inv.measurable.comp (measurable_pi_apply j)
    refine ⟨hmeas, ?_⟩
    symm
    refine Measure.pi_eq fun s hs => ?_
    rw [Measure.map_apply hmeas (MeasurableSet.univ_pi hs)]
    have hpre : invMap ⁻¹' Set.univ.pi s = Set.univ.pi (fun j => (·⁻¹) ⁻¹' s j) := by
      ext gates; simp [invMap]
    rw [hpre, Measure.pi_pi]
    refine Finset.prod_congr rfl fun j _ => ?_
    rw [← Measure.map_apply continuous_inv.measurable (hs j), Measure.map_inv_eq_self]
  have hlayer_inv : ∀ gates : Fin (p + 1) → Gate,
      layerOperator (p := p) par (invMap gates) = (layerOperator (p := p) par gates)ᴴ := by
    intro gates; ext u v
    simp only [layerOperator, Matrix.conjTranspose_apply, invMap, Complex.star_def, map_prod]
    refine Finset.prod_congr rfl fun j _ => ?_
    exact rfl
  have hpt : ∀ gates : Fin (p + 1) → Gate,
      ((tensorPow t (layerOperator (p := p) par (invMap gates)))ᴴ * X *
        tensorPow t (layerOperator (p := p) par (invMap gates))) x y =
      (tensorPow t (layerOperator (p := p) par gates) * X *
        (tensorPow t (layerOperator (p := p) par gates))ᴴ) x y := by
    intro gates
    rw [hlayer_inv, ← tensorPow_conjTranspose, Matrix.conjTranspose_conjTranspose]
  have hcont : Continuous (fun gates : Fin (p + 1) → Gate =>
      ((tensorPow t (layerOperator (p := p) par gates))ᴴ * X *
        tensorPow t (layerOperator (p := p) par gates)) x y) := by
    have hL : Continuous (fun gates : Fin (p + 1) → Gate =>
        layerOperator (p := p) par gates) := by
      have : (fun gates : Fin (p + 1) → Gate => layerOperator (p := p) par gates) =
          layerSubOp par Finset.univ := funext fun g => (layerSubOp_univ par g).symm
      rw [this]; exact continuous_layerSubOp par Finset.univ
    have hT := (tensorPow_continuous t).comp hL
    have hM := ((hT.matrix_conjTranspose.matrix_mul
        (continuous_const : Continuous fun _ : Fin (p + 1) → Gate => X)).matrix_mul hT)
    exact (continuous_apply y).comp ((continuous_apply x).comp hM)
  change (∫ gates, ((tensorPow t (layerOperator (p := p) par gates))ᴴ * X *
      tensorPow t (layerOperator (p := p) par gates)) x y
      ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate))) = _
  conv_lhs => rw [← hmp.map_eq, integral_map hmp.measurable.aemeasurable hcont.aestronglyMeasurable]
  exact integral_congr_ae (Filter.Eventually.of_forall hpt)

end LayerTwirlFactorization

/-! ### Section 3D: 4-Qubit Local Knabe Gap (`γ₄ ≥ 3/8`) and Kernel Identification -/

section FourQubitKnabe

abbrev Q4 := Fin 4 → Bit

def q4SplitPair (a b : Fin 4) (hne : a ≠ b) :
    Q4 ≃ (Bit × Bit) × ({k : Fin 4 // k ≠ a ∧ k ≠ b} → Bit) where
  toFun x := ((x a, x b), fun k => x k.1)
  invFun p k :=
    if h0 : k = a then p.1.1
    else if h1 : k = b then p.1.2
    else p.2 ⟨k, h0, h1⟩
  left_inv x := by
    funext k
    by_cases h0 : k = a
    · subst h0; simp
    · by_cases h1 : k = b
      · subst h1; simp [h0]
      · simp [h0, h1]
  right_inv p := by
    apply Prod.ext
    · apply Prod.ext <;> simp [hne.symm]
    · funext ⟨k, h0, h1⟩; simp [h0, h1]

def q4TwirlLin (a b : Fin 4) (hne : a ≠ b) :
    Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ →ₗ[ℂ] Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ where
  toFun := liftTwirl 4 (q4SplitPair a b hne)
  map_add' := liftTwirl_add 4 (q4SplitPair a b hne)
  map_smul' c X := by rw [liftTwirl_smul, RingHom.id_apply]

def q4P01 : Module.End ℂ (MatEucl (Fin 4 → Q4)) :=
  toEuclOp (q4TwirlLin 0 1 (by decide))

def q4P12 : Module.End ℂ (MatEucl (Fin 4 → Q4)) :=
  toEuclOp (q4TwirlLin 1 2 (by decide))

def q4P23 : Module.End ℂ (MatEucl (Fin 4 → Q4)) :=
  toEuclOp (q4TwirlLin 2 3 (by decide))

lemma q4P01_isOrthoProj : IsOrthoProj q4P01 :=
  isOrthoProj_toEuclOp _ (hsInner_liftTwirl_self_adjoint 4 _) (liftTwirl_idem 4 _)

lemma q4P12_isOrthoProj : IsOrthoProj q4P12 :=
  isOrthoProj_toEuclOp _ (hsInner_liftTwirl_self_adjoint 4 _) (liftTwirl_idem 4 _)

lemma q4P23_isOrthoProj : IsOrthoProj q4P23 :=
  isOrthoProj_toEuclOp _ (hsInner_liftTwirl_self_adjoint 4 _) (liftTwirl_idem 4 _)

/-- 4-qubit factorized permutation operator `P_a^{(0)} ⊗ P_b^{(1)} ⊗ P_c^{(2)} ⊗ P_d^{(3)}`. -/
def q4SiteOp (a b c d : Equiv.Perm (Fin 4)) : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ :=
  fun u v =>
    permOp Bit a (fun k => u k 0) (fun k => v k 0) *
    permOp Bit b (fun k => u k 1) (fun k => v k 1) *
    permOp Bit c (fun k => u k 2) (fun k => v k 2) *
    permOp Bit d (fun k => u k 3) (fun k => v k 3)

lemma q4SiteOp_diag (a : Equiv.Perm (Fin 4)) : q4SiteOp a a a a = permOp Q4 a := by
  ext u v
  simp only [q4SiteOp, permOp]
  have hiff : ((fun k => u (a k)) = v) ↔
      ((fun k => u (a k) 0) = (fun k => v k 0) ∧
       (fun k => u (a k) 1) = (fun k => v k 1) ∧
       (fun k => u (a k) 2) = (fun k => v k 2) ∧
       (fun k => u (a k) 3) = (fun k => v k 3)) := by
    constructor
    · intro h; refine ⟨?_, ?_, ?_, ?_⟩ <;> (funext k; exact congrFun (congrFun h k) _)
    · rintro ⟨h0, h1, h2, h3⟩; funext k j; fin_cases j
      · exact congrFun h0 k
      · exact congrFun h1 k
      · exact congrFun h2 k
      · exact congrFun h3 k
  by_cases h : (fun k => u (a k)) = v
  · rcases hiff.mp h with ⟨h0, h1, h2, h3⟩
    simp [h, h0, h1, h2, h3]
  · simp only [h, ↓reduceIte]
    by_cases h0 : (fun k => u (a k) 0) = (fun k => v k 0)
    · by_cases h1 : (fun k => u (a k) 1) = (fun k => v k 1)
      · by_cases h2 : (fun k => u (a k) 2) = (fun k => v k 2)
        · have h3 : (fun k => u (a k) 3) ≠ (fun k => v k 3) := fun h3 => h (hiff.mpr ⟨h0, h1, h2, h3⟩)
          simp [h0, h1, h2, h3]
        · simp [h0, h1, h2]
      · simp [h0, h1]
    · simp [h0]

lemma q4SiteOp_twirl01 (a b c d : Equiv.Perm (Fin 4)) :
    liftTwirl 4 (q4SplitPair 0 1 (by decide)) (q4SiteOp a b c d) =
      ∑ s : Equiv.Perm (Fin 4), (T4 a b s : ℂ) • q4SiteOp s s c d := by
  ext u v
  let e := q4SplitPair 0 1 (by decide)
  let r₁ : Fin 4 → {k : Fin 4 // k ≠ 0 ∧ k ≠ 1} → Bit := fun k => (e (u k)).2
  let r₂ : Fin 4 → {k : Fin 4 // k ≠ 0 ∧ k ≠ 1} → Bit := fun k => (e (v k)).2
  let u01 : Fin 4 → Bit × Bit := fun k => (e (u k)).1
  let v01 : Fin 4 → Bit × Bit := fun k => (e (v k)).1
  have hlhs : liftTwirl 4 e (q4SiteOp a b c d) u v =
      twirl 4 (Bit × Bit) (sliceMat e r₁ r₂ (q4SiteOp a b c d)) u01 v01 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]
    simp [sliceMat, u01, r₁, v01, r₂]
  let c23 : ℂ := permOp Bit c (fun k => u k 2) (fun k => v k 2) *
      permOp Bit d (fun k => u k 3) (fun k => v k 3)
  have hslice : sliceMat e r₁ r₂ (q4SiteOp a b c d) = c23 • siteSplitOp a b := by
    ext x y
    simp only [sliceMat, q4SiteOp, Matrix.smul_apply, smul_eq_mul, siteSplitOp, c23]
    have h0x : (fun k => e.symm (x k, r₁ k) 0) = fun k => (x k).1 := by funext k; simp [e, q4SplitPair]
    have h1x : (fun k => e.symm (x k, r₁ k) 1) = fun k => (x k).2 := by funext k; simp [e, q4SplitPair]
    have h2x : (fun k => e.symm (x k, r₁ k) 2) = fun k => u k 2 := by funext k; simp [e, q4SplitPair, r₁]
    have h3x : (fun k => e.symm (x k, r₁ k) 3) = fun k => u k 3 := by funext k; simp [e, q4SplitPair, r₁]
    have h0y : (fun k => e.symm (y k, r₂ k) 0) = fun k => (y k).1 := by funext k; simp [e, q4SplitPair]
    have h1y : (fun k => e.symm (y k, r₂ k) 1) = fun k => (y k).2 := by funext k; simp [e, q4SplitPair]
    have h2y : (fun k => e.symm (y k, r₂ k) 2) = fun k => v k 2 := by funext k; simp [e, q4SplitPair, r₂]
    have h3y : (fun k => e.symm (y k, r₂ k) 3) = fun k => v k 3 := by funext k; simp [e, q4SplitPair, r₂]
    rw [h0x, h1x, h2x, h3x, h0y, h1y, h2y, h3y]; ring
  rw [hlhs, hslice, twirl_smul, twirl4_siteSplitOp]
  simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [permOp_bitProd_eq_siteSplitOp]
  dsimp only [siteSplitOp, q4SiteOp, u01, v01, e, q4SplitPair, c23, Equiv.coe_fn_mk]
  ring

lemma q4SiteOp_twirl12 (a b c d : Equiv.Perm (Fin 4)) :
    liftTwirl 4 (q4SplitPair 1 2 (by decide)) (q4SiteOp a b c d) =
      ∑ s : Equiv.Perm (Fin 4), (T4 b c s : ℂ) • q4SiteOp a s s d := by
  ext u v
  let e := q4SplitPair 1 2 (by decide)
  let r₁ : Fin 4 → {k : Fin 4 // k ≠ 1 ∧ k ≠ 2} → Bit := fun k => (e (u k)).2
  let r₂ : Fin 4 → {k : Fin 4 // k ≠ 1 ∧ k ≠ 2} → Bit := fun k => (e (v k)).2
  let u12 : Fin 4 → Bit × Bit := fun k => (e (u k)).1
  let v12 : Fin 4 → Bit × Bit := fun k => (e (v k)).1
  have hlhs : liftTwirl 4 e (q4SiteOp a b c d) u v =
      twirl 4 (Bit × Bit) (sliceMat e r₁ r₂ (q4SiteOp a b c d)) u12 v12 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]
    simp [sliceMat, u12, r₁, v12, r₂]
  let c03 : ℂ := permOp Bit a (fun k => u k 0) (fun k => v k 0) *
      permOp Bit d (fun k => u k 3) (fun k => v k 3)
  have hslice : sliceMat e r₁ r₂ (q4SiteOp a b c d) = c03 • siteSplitOp b c := by
    ext x y
    simp only [sliceMat, q4SiteOp, Matrix.smul_apply, smul_eq_mul, siteSplitOp, c03]
    have h0x : (fun k => e.symm (x k, r₁ k) 0) = fun k => u k 0 := by funext k; simp [e, q4SplitPair, r₁]
    have h1x : (fun k => e.symm (x k, r₁ k) 1) = fun k => (x k).1 := by funext k; simp [e, q4SplitPair]
    have h2x : (fun k => e.symm (x k, r₁ k) 2) = fun k => (x k).2 := by funext k; simp [e, q4SplitPair]
    have h3x : (fun k => e.symm (x k, r₁ k) 3) = fun k => u k 3 := by funext k; simp [e, q4SplitPair, r₁]
    have h0y : (fun k => e.symm (y k, r₂ k) 0) = fun k => v k 0 := by funext k; simp [e, q4SplitPair, r₂]
    have h1y : (fun k => e.symm (y k, r₂ k) 1) = fun k => (y k).1 := by funext k; simp [e, q4SplitPair]
    have h2y : (fun k => e.symm (y k, r₂ k) 2) = fun k => (y k).2 := by funext k; simp [e, q4SplitPair]
    have h3y : (fun k => e.symm (y k, r₂ k) 3) = fun k => v k 3 := by funext k; simp [e, q4SplitPair, r₂]
    rw [h0x, h1x, h2x, h3x, h0y, h1y, h2y, h3y]; ring
  rw [hlhs, hslice, twirl_smul, twirl4_siteSplitOp]
  simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [permOp_bitProd_eq_siteSplitOp]
  dsimp only [siteSplitOp, q4SiteOp, u12, v12, e, q4SplitPair, c03, Equiv.coe_fn_mk]
  ring

lemma q4SiteOp_twirl23 (a b c d : Equiv.Perm (Fin 4)) :
    liftTwirl 4 (q4SplitPair 2 3 (by decide)) (q4SiteOp a b c d) =
      ∑ s : Equiv.Perm (Fin 4), (T4 c d s : ℂ) • q4SiteOp a b s s := by
  ext u v
  let e := q4SplitPair 2 3 (by decide)
  let r₁ : Fin 4 → {k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit := fun k => (e (u k)).2
  let r₂ : Fin 4 → {k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit := fun k => (e (v k)).2
  let u23 : Fin 4 → Bit × Bit := fun k => (e (u k)).1
  let v23 : Fin 4 → Bit × Bit := fun k => (e (v k)).1
  have hlhs : liftTwirl 4 e (q4SiteOp a b c d) u v =
      twirl 4 (Bit × Bit) (sliceMat e r₁ r₂ (q4SiteOp a b c d)) u23 v23 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]
    simp [sliceMat, u23, r₁, v23, r₂]
  let c01 : ℂ := permOp Bit a (fun k => u k 0) (fun k => v k 0) *
      permOp Bit b (fun k => u k 1) (fun k => v k 1)
  have hslice : sliceMat e r₁ r₂ (q4SiteOp a b c d) = c01 • siteSplitOp c d := by
    ext x y
    simp only [sliceMat, q4SiteOp, Matrix.smul_apply, smul_eq_mul, siteSplitOp, c01]
    have h0x : (fun k => e.symm (x k, r₁ k) 0) = fun k => u k 0 := by funext k; simp [e, q4SplitPair, r₁]
    have h1x : (fun k => e.symm (x k, r₁ k) 1) = fun k => u k 1 := by funext k; simp [e, q4SplitPair, r₁]
    have h2x : (fun k => e.symm (x k, r₁ k) 2) = fun k => (x k).1 := by funext k; simp [e, q4SplitPair]
    have h3x : (fun k => e.symm (x k, r₁ k) 3) = fun k => (x k).2 := by funext k; simp [e, q4SplitPair]
    have h0y : (fun k => e.symm (y k, r₂ k) 0) = fun k => v k 0 := by funext k; simp [e, q4SplitPair, r₂]
    have h1y : (fun k => e.symm (y k, r₂ k) 1) = fun k => v k 1 := by funext k; simp [e, q4SplitPair, r₂]
    have h2y : (fun k => e.symm (y k, r₂ k) 2) = fun k => (y k).1 := by funext k; simp [e, q4SplitPair]
    have h3y : (fun k => e.symm (y k, r₂ k) 3) = fun k => (y k).2 := by funext k; simp [e, q4SplitPair]
    rw [h0x, h1x, h2x, h3x, h0y, h1y, h2y, h3y]; ring
  rw [hlhs, hslice, twirl_smul, twirl4_siteSplitOp]
  simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [permOp_bitProd_eq_siteSplitOp]
  dsimp only [siteSplitOp, q4SiteOp, u23, v23, e, q4SplitPair, c01, Equiv.coe_fn_mk]
  ring

lemma q4P01_comm_q4P23 : q4P01 ∘ₗ q4P23 = q4P23 ∘ₗ q4P01 := by
  have h01 : ∀ X : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ,
      liftTwirl 4 (q4SplitPair 0 1 (by decide)) X = localTwirl 4 (p := 1) 0 1 X := by
    intro X; rw [localTwirl_eq_liftTwirl 4 (p := 1) 0 1 (by decide)]; rfl
  have h23 : ∀ X : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ,
      liftTwirl 4 (q4SplitPair 2 3 (by decide)) X = localTwirl 4 (p := 1) 2 3 X := by
    intro X; rw [localTwirl_eq_liftTwirl 4 (p := 1) 2 3 (by decide)]; rfl
  apply LinearMap.ext; intro u
  have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
  rw [LinearMap.comp_apply, LinearMap.comp_apply, hu]
  dsimp only [q4P01, q4P23]
  rw [toEuclOp_apply, toEuclOp_apply, toEuclOp_apply, toEuclOp_apply]
  refine congrArg matToEucl ?_
  change liftTwirl 4 (q4SplitPair 0 1 (by decide)) (liftTwirl 4 (q4SplitPair 2 3 (by decide)) _) =
    liftTwirl 4 (q4SplitPair 2 3 (by decide)) (liftTwirl 4 (q4SplitPair 0 1 (by decide)) _)
  rw [h01, h23, h23, h01]
  exact localTwirl_comm_of_disjoint 4 (p := 1) (by decide) (by decide) (by decide) (by decide)
    (by decide) (by decide) _

lemma q4_pair_hsInner (a₁ b₁ a₂ b₂ : Equiv.Perm (Fin 4)) :
    hsInner (q4SiteOp a₁ a₁ b₁ b₁) (q4SiteOp a₂ a₂ b₂ b₂) =
      (4 : ℂ) ^ cycleCount4 (a₁⁻¹ * a₂) * (4 : ℂ) ^ cycleCount4 (b₁⁻¹ * b₂) := by
  let e0123 : Q4 ≃ (Bit × Bit) × (Bit × Bit) :=
    { toFun := fun x => ((x 0, x 1), (x 2, x 3))
      invFun := fun p k => match k with | 0 => p.1.1 | 1 => p.1.2 | 2 => p.2.1 | 3 => p.2.2
      left_inv := fun x => by funext k; fin_cases k <;> rfl
      right_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl }
  rw [hsInner_eq_sum_sliceMat e0123]
  have hslice : ∀ (a b : Equiv.Perm (Fin 4)) (r₁ r₂ : Fin 4 → Bit × Bit),
      sliceMat e0123 r₁ r₂ (q4SiteOp a a b b) =
        permOp (Bit × Bit) b r₁ r₂ • permOp (Bit × Bit) a := by
    intro a b r₁ r₂; ext u v
    rw [permOp_bitProd_eq_siteSplitOp, permOp_bitProd_eq_siteSplitOp]
    simp only [sliceMat, q4SiteOp, Matrix.smul_apply, smul_eq_mul, siteSplitOp]
    change (permOp Bit a (fun k => (u k).1) (fun k => (v k).1) *
        permOp Bit a (fun k => (u k).2) (fun k => (v k).2) *
        permOp Bit b (fun k => (r₁ k).1) (fun k => (r₂ k).1) *
        permOp Bit b (fun k => (r₁ k).2) (fun k => (r₂ k).2)) = _
    ring
  simp_rw [hslice]
  have hterm : ∀ r₁ r₂ : Fin 4 → Bit × Bit,
      hsInner (permOp (Bit × Bit) b₁ r₁ r₂ • permOp (Bit × Bit) a₁)
        (permOp (Bit × Bit) b₂ r₁ r₂ • permOp (Bit × Bit) a₂) =
      (star (permOp (Bit × Bit) b₁ r₁ r₂) * permOp (Bit × Bit) b₂ r₁ r₂) *
        (4 : ℂ) ^ cycleCount4 (a₁⁻¹ * a₂) := by
    intro r₁ r₂
    simp only [hsInner, Matrix.conjTranspose_smul, Matrix.smul_mul, Matrix.mul_smul,
      Matrix.trace_smul, smul_eq_mul]
    rw [← hsInner, hsInner_permOp_four]
    have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
    rw [hcard]; ring
  simp_rw [hterm, ← Finset.sum_mul]
  have hsumB : (∑ r₁ : Fin 4 → Bit × Bit, ∑ r₂ : Fin 4 → Bit × Bit,
        star (permOp (Bit × Bit) b₁ r₁ r₂) * permOp (Bit × Bit) b₂ r₁ r₂) =
      (4 : ℂ) ^ cycleCount4 (b₁⁻¹ * b₂) := by
    have h1 : hsInner (permOp (Bit × Bit) b₁) (permOp (Bit × Bit) b₂) =
        ∑ r₁ : Fin 4 → Bit × Bit, ∑ r₂ : Fin 4 → Bit × Bit,
          star (permOp (Bit × Bit) b₁ r₁ r₂) * permOp (Bit × Bit) b₂ r₁ r₂ := by
      simp only [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
      rw [Finset.sum_comm]
    rw [← h1, hsInner_permOp_four]
    have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
    rw [hcard]
  rw [hsumB, mul_comm]

/-- Abstract restriction of `A ∘ B ∘ A` to `range A` with weighted-L1 spectral bound,
keeping `E` polymorphic so `Submodule` typeclass synthesis never unfolds `MatEucl`. -/
lemma restrict_aba_bound {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [FiniteDimensional ℂ E] {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B : E →ₗ[ℂ] E) (hA : IsOrthoProj A) (hB : IsOrthoProj B)
    (v : ι × ι → E) (hv_fix : ∀ p, A (v p) = v p)
    (hv_li : LinearIndependent ℂ v)
    (hv_span : ∀ x : E, A x ∈ Submodule.span ℂ (Set.range v))
    (w : ι → ι → ℝ) (hw_pos : ∀ a b, a ≠ b → 0 < w a b)
    (Q : ι → ι → ι → ι → ℝ) {ρ : ℝ} (hρ : 0 ≤ ρ)
    (hcert : ∀ a b, a ≠ b →
      ∑ a' : ι, ∑ b' : ι, (if a' = b' then (0 : ℝ) else w a' b' * |Q a b a' b'|) ≤ ρ * w a b)
    (hABA_diag : ∀ a, A (B (A (v (a, a)))) = v (a, a))
    (hABA_off : ∀ a b, a ≠ b →
      A (B (A (v (a, b)))) = ∑ a' : ι, ∑ b' : ι, (Q a b a' b' : ℂ) • v (a', b')) :
    ∀ x ∈ (Submodule.span ℂ (Set.range fun a : ι => v (a, a)))ᗮ,
      ‖B (A x)‖ ^ 2 ≤ ρ * ‖x‖ ^ 2 := by
  let EA : Submodule ℂ E := LinearMap.range A
  let vEA : ι × ι → ↥EA := fun p => ⟨v p, ⟨v p, hv_fix p⟩⟩
  have hvEA_li : LinearIndependent ℂ vEA := by
    rw [Fintype.linearIndependent_iff] at hv_li ⊢
    intro f hf
    have hf' : (∑ p : ι × ι, f p • v p) = 0 := by
      have := congrArg Subtype.val hf
      simpa [vEA] using this
    exact hv_li f hf'
  have hvEA_span : ⊤ ≤ Submodule.span ℂ (Set.range vEA) := by
    intro ⟨u, hu⟩ _
    rcases hu with ⟨y, rfl⟩
    obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℂ).mp (hv_span y)
    have heq : (⟨A y, ⟨y, rfl⟩⟩ : ↥EA) = ∑ p, c p • vEA p := by
      apply Subtype.ext; simpa [vEA] using hc.symm
    rw [heq]
    exact Submodule.sum_mem _ fun p _ => Submodule.smul_mem _ _ (Submodule.subset_span ⟨p, rfl⟩)
  let eEA : Module.Basis (ι × ι) ℂ ↥EA := Module.Basis.mk hvEA_li hvEA_span
  have heEA : ∀ p, (eEA p : E) = v p := fun p => by simp [eEA, vEA]
  have hM_inv : ∀ u ∈ EA, (A ∘ₗ B ∘ₗ A) u ∈ EA := fun u _ => ⟨B (A u), rfl⟩
  let M : ↥EA →ₗ[ℂ] ↥EA := (A ∘ₗ B ∘ₗ A).restrict hM_inv
  have hMsymm : M.IsSymmetric := fun u v => by
    change inner ℂ (A (B (A u.1))) v.1 = inner ℂ u.1 (A (B (A v.1)))
    rw [hA.symm, hB.symm, hA.symm]
  have hMdiag : ∀ a, M (eEA (a, a)) = eEA (a, a) := fun a => by
    apply Subtype.ext
    change A (B (A (eEA (a, a) : E))) = (eEA (a, a) : E)
    rw [heEA]; exact hABA_diag a
  have hMoff : ∀ a b, a ≠ b → M (eEA (a, b)) = ∑ a', ∑ b', (Q a b a' b' : ℂ) • eEA (a', b') := by
    intro a b hab
    apply Subtype.ext
    change A (B (A (eEA (a, b) : E))) = _
    simp only [Submodule.coe_sum, Submodule.coe_smul, heEA]
    exact hABA_off a b hab
  have hM_bound := eigenvalue_le_of_weighted_l1 eEA w hw_pos Q hρ hcert M hMsymm hMdiag hMoff
  intro x hx
  let ax : ↥EA := ⟨A x, ⟨x, rfl⟩⟩
  have hax_orth : ax ∈ (Submodule.span ℂ (Set.range fun a : ι => eEA (a, a)))ᗮ := by
    rw [Submodule.mem_orthogonal]
    intro u hu
    refine Submodule.span_induction (p := fun z _ => inner ℂ z ax = 0) ?_ ?_ ?_ ?_ hu
    · rintro _ ⟨a, rfl⟩
      change inner ℂ (eEA (a, a) : E) (A x) = 0
      rw [heEA, ← hA.symm, hv_fix (a, a)]
      exact (Submodule.mem_orthogonal _ x).mp hx _ (Submodule.subset_span ⟨a, rfl⟩)
    · simp
    · intro z₁ z₂ _ _ h1 h2; rw [inner_add_left, h1, h2, add_zero]
    · intro c z _ hz; rw [inner_smul_left, hz, mul_zero]
  have hbound := hM_bound ax hax_orth
  have hlhs : (inner ℂ ax (M ax)).re = ‖B (A x)‖ ^ 2 := by
    change (inner ℂ (A x) (A (B (A (A x))))).re = ‖B (A x)‖ ^ 2
    rw [hA.apply_apply, ← hA.symm, hA.apply_apply, hB.inner_self_eq_norm_sq]
  have hrhs : ‖ax‖ ^ 2 ≤ ‖x‖ ^ 2 := pow_le_pow_left₀ (norm_nonneg _) (hA.norm_le x) 2
  rw [hlhs] at hbound
  nlinarith

/-- Explicit Weingarten expansion of `liftTwirl 4 (0,1) ∘ liftTwirl 4 (2,3)` on 4 qubits. -/
lemma q4_twirl01_twirl23_eq (X : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ) :
    liftTwirl 4 (q4SplitPair 0 1 (by decide))
      (liftTwirl 4 (q4SplitPair 2 3 (by decide)) X) =
    ∑ a : Equiv.Perm (Fin 4), ∑ b : Equiv.Perm (Fin 4),
      (∑ π₁ : Equiv.Perm (Fin 4), ∑ π₂ : Equiv.Perm (Fin 4),
        (wg4 a π₁ : ℂ) * (wg4 b π₂ : ℂ) * hsInner (q4SiteOp π₁ π₁ π₂ π₂) X) •
        q4SiteOp a a b b := by
  ext u v
  let e01 := q4SplitPair 0 1 (by decide)
  let e23 := q4SplitPair 2 3 (by decide)
  let X23 := liftTwirl 4 e23 X
  let r₁ : Fin 4 → {k : Fin 4 // k ≠ 0 ∧ k ≠ 1} → Bit := fun k => (e01 (u k)).2
  let r₂ : Fin 4 → {k : Fin 4 // k ≠ 0 ∧ k ≠ 1} → Bit := fun k => (e01 (v k)).2
  let u01 : Fin 4 → Bit × Bit := fun k => (e01 (u k)).1
  let v01 : Fin 4 → Bit × Bit := fun k => (e01 (v k)).1
  have h1 : liftTwirl 4 e01 X23 u v = twirl 4 (Bit × Bit) (sliceMat e01 r₁ r₂ X23) u01 v01 := by
    rw [← sliceMat_liftTwirl e01 r₁ r₂]
    simp only [sliceMat, u01, v01, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
  change liftTwirl 4 e01 X23 u v = _
  rw [h1, twirl4_eq_weingarten]
  let u23 : Fin 4 → Bit × Bit := fun k => (u k 2, u k 3)
  let v23 : Fin 4 → Bit × Bit := fun k => (v k 2, v k 3)
  have h2 : ∀ π₁ : Equiv.Perm (Fin 4),
      hsInner (permOp (Bit × Bit) π₁) (sliceMat e01 r₁ r₂ X23) =
      ∑ b : Equiv.Perm (Fin 4),
        (∑ π₂ : Equiv.Perm (Fin 4), (wg4 b π₂ : ℂ) * hsInner (q4SiteOp π₁ π₁ π₂ π₂) X) *
          permOp (Bit × Bit) b u23 v23 := by
    intro π₁
    have hslice23 : ∀ (x y : Fin 4 → Bit × Bit),
        sliceMat e01 r₁ r₂ X23 x y =
          twirl 4 (Bit × Bit) (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
            (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X) u23 v23 := by
      intro x y
      let rx : Fin 4 → {k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit :=
        fun k j => if j.1 = 0 then (x k).1 else (x k).2
      let ry : Fin 4 → {k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit :=
        fun k j => if j.1 = 0 then (y k).1 else (y k).2
      rw [← sliceMat_liftTwirl e23 rx ry]
      dsimp only [sliceMat, X23]
      congr 1
      · funext k j; fin_cases j <;> simp [e01, e23, q4SplitPair, rx, r₁, u23]
      · funext k j; fin_cases j <;> simp [e01, e23, q4SplitPair, ry, r₂, v23]
    conv_lhs => simp only [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
    simp_rw [hslice23, twirl4_eq_weingarten]
    conv_lhs => simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
    have hswap1 : ∀ y : Fin 4 → Bit × Bit,
        (∑ x : Fin 4 → Bit × Bit, ∑ b : Equiv.Perm (Fin 4),
          star (permOp (Bit × Bit) π₁ x y) *
            ((∑ π₂ : Equiv.Perm (Fin 4), (wg4 b π₂ : ℂ) *
              hsInner (permOp (Bit × Bit) π₂)
                (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                  (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X)) *
              permOp (Bit × Bit) b u23 v23)) =
        ∑ b : Equiv.Perm (Fin 4),
          (∑ x : Fin 4 → Bit × Bit, ∑ π₂ : Equiv.Perm (Fin 4),
            (wg4 b π₂ : ℂ) * (star (permOp (Bit × Bit) π₁ x y) *
              hsInner (permOp (Bit × Bit) π₂)
                (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                  (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X))) *
            permOp (Bit × Bit) b u23 v23 := by
      intro y
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [Finset.sum_mul, Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun π₂ _ => by ring
    rw [Finset.sum_congr rfl fun y _ => hswap1 y]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [← Finset.sum_mul]
    congr 1
    have hswap2 : (∑ y : Fin 4 → Bit × Bit, ∑ x : Fin 4 → Bit × Bit, ∑ π₂ : Equiv.Perm (Fin 4),
          (wg4 b π₂ : ℂ) * (star (permOp (Bit × Bit) π₁ x y) *
            hsInner (permOp (Bit × Bit) π₂)
              (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X))) =
        ∑ π₂ : Equiv.Perm (Fin 4), (wg4 b π₂ : ℂ) *
          ∑ x : Fin 4 → Bit × Bit, ∑ y : Fin 4 → Bit × Bit,
            star (permOp (Bit × Bit) π₁ x y) *
              hsInner (permOp (Bit × Bit) π₂)
                (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                  (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X) := by
      calc _ = ∑ y, ∑ π₂, ∑ x, (wg4 b π₂ : ℂ) * (star (permOp (Bit × Bit) π₁ x y) *
                hsInner (permOp (Bit × Bit) π₂)
                  (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                    (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X)) :=
            Finset.sum_congr rfl fun y _ => Finset.sum_comm
        _ = ∑ π₂, ∑ y, ∑ x, (wg4 b π₂ : ℂ) * (star (permOp (Bit × Bit) π₁ x y) *
                hsInner (permOp (Bit × Bit) π₂)
                  (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                    (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X)) := Finset.sum_comm
        _ = ∑ π₂, (wg4 b π₂ : ℂ) * ∑ x, ∑ y, star (permOp (Bit × Bit) π₁ x y) *
                hsInner (permOp (Bit × Bit) π₂)
                  (sliceMat e23 (fun k j => if j.1 = 0 then (x k).1 else (x k).2)
                    (fun k j => if j.1 = 0 then (y k).1 else (y k).2) X) := by
            refine Finset.sum_congr rfl fun π₂ _ => ?_
            rw [Finset.sum_comm, Finset.mul_sum]
            refine Finset.sum_congr rfl fun x _ => (Finset.mul_sum _ _ _).symm
    rw [hswap2]
    refine Finset.sum_congr rfl fun π₂ _ => ?_
    congr 1
    let e01_sub : ({k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit) ≃ (Bit × Bit) :=
      { toFun := fun f => (f ⟨0, by decide⟩, f ⟨1, by decide⟩)
        invFun := fun p j => if j.1 = 0 then p.1 else p.2
        left_inv := fun f => by
          funext ⟨k, h2, h3⟩; fin_cases k
          · rfl
          · rfl
          · exact absurd rfl h2
          · exact absurd rfl h3
        right_inv := fun ⟨_, _⟩ => rfl }
    let e01_4 : (Fin 4 → {k : Fin 4 // k ≠ 2 ∧ k ≠ 3} → Bit) ≃ (Fin 4 → Bit × Bit) :=
      Equiv.arrowCongr (Equiv.refl (Fin 4)) e01_sub
    rw [hsInner_eq_sum_sliceMat e23]
    rw [← Equiv.sum_comp e01_4.symm]
    simp_rw [← Equiv.sum_comp e01_4.symm]
    refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
    have hslice_op : sliceMat e23 (e01_4.symm x) (e01_4.symm y) (q4SiteOp π₁ π₁ π₂ π₂) =
        permOp (Bit × Bit) π₁ x y • permOp (Bit × Bit) π₂ := by
      ext p q
      rw [permOp_bitProd_eq_siteSplitOp, permOp_bitProd_eq_siteSplitOp]
      simp only [sliceMat, q4SiteOp, Matrix.smul_apply, smul_eq_mul, siteSplitOp]
      have h0p : (fun k => e23.symm (p k, e01_4.symm x k) 0) = fun k => (x k).1 := by
        funext k; simp [e23, q4SplitPair, e01_4, e01_sub]
      have h1p : (fun k => e23.symm (p k, e01_4.symm x k) 1) = fun k => (x k).2 := by
        funext k; simp [e23, q4SplitPair, e01_4, e01_sub]
      have h2p : (fun k => e23.symm (p k, e01_4.symm x k) 2) = fun k => (p k).1 := by
        funext k; simp [e23, q4SplitPair]
      have h3p : (fun k => e23.symm (p k, e01_4.symm x k) 3) = fun k => (p k).2 := by
        funext k; simp [e23, q4SplitPair]
      have h0q : (fun k => e23.symm (q k, e01_4.symm y k) 0) = fun k => (y k).1 := by
        funext k; simp [e23, q4SplitPair, e01_4, e01_sub]
      have h1q : (fun k => e23.symm (q k, e01_4.symm y k) 1) = fun k => (y k).2 := by
        funext k; simp [e23, q4SplitPair, e01_4, e01_sub]
      have h2q : (fun k => e23.symm (q k, e01_4.symm y k) 2) = fun k => (q k).1 := by
        funext k; simp [e23, q4SplitPair]
      have h3q : (fun k => e23.symm (q k, e01_4.symm y k) 3) = fun k => (q k).2 := by
        funext k; simp [e23, q4SplitPair]
      rw [h0p, h1p, h2p, h3p, h0q, h1q, h2q, h3q]; ring
    rw [hslice_op]
    simp only [hsInner, Matrix.conjTranspose_smul, Matrix.smul_mul, Matrix.trace_smul,
      smul_eq_mul]
    rfl
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
  refine Finset.sum_congr rfl fun a _ => ?_
  simp_rw [h2, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b _ => ?_
  refine Finset.sum_congr rfl fun π₁ _ => ?_
  rw [Finset.mul_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun π₂ _ => ?_
  have hprod : q4SiteOp a a b b u v = permOp (Bit × Bit) a u01 v01 * permOp (Bit × Bit) b u23 v23 := by
    rw [permOp_bitProd_eq_siteSplitOp, permOp_bitProd_eq_siteSplitOp]
    dsimp only [q4SiteOp, siteSplitOp, u01, v01, u23, v23, e01, q4SplitPair, Equiv.coe_fn_mk]
    ring
  rw [hprod]; ring

/-- Key 4-qubit Knabe theorem:
1. `ker (1 - q4P01) ⊓ ker (1 - q4P12) ⊓ ker (1 - q4P23) = span {matToEucl (permOp Q4 a)}`.
2. `h4 := (1 - q4P01) + (1 - q4P12) + (1 - q4P23)` satisfies `(3 / 8) ⟨x, h4 x⟩ ≤ ⟨x, h4 (h4 x)⟩`. -/
theorem q4_knabe_gap_and_kernel :
    let K4 : Submodule ℂ (MatEucl (Fin 4 → Q4)) :=
      Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => matToEucl (permOp Q4 a))
    let h4 : Module.End ℂ (MatEucl (Fin 4 → Q4)) :=
      ((1 : Module.End ℂ _) - q4P01) + ((1 : Module.End ℂ _) - q4P12) + ((1 : Module.End ℂ _) - q4P23)
    (LinearMap.ker ((1 : Module.End ℂ _) - q4P01) ⊓
      LinearMap.ker ((1 : Module.End ℂ _) - q4P12) ⊓
      LinearMap.ker ((1 : Module.End ℂ _) - q4P23) = K4) ∧
    (∀ x : MatEucl (Fin 4 → Q4),
      (3 / 8 : ℝ) * (inner ℂ x (h4 x)).re ≤ (inner ℂ x (h4 (h4 x))).re) := by
  intro K4 h4
  let A : Module.End ℂ (MatEucl (Fin 4 → Q4)) := q4P01 ∘ₗ q4P23
  let B : Module.End ℂ (MatEucl (Fin 4 → Q4)) := q4P12
  have hAproj : IsOrthoProj A := q4P01_isOrthoProj.comp_of_comm q4P23_isOrthoProj q4P01_comm_q4P23
  have hBproj : IsOrthoProj B := q4P12_isOrthoProj
  -- Action of `A` on `q4SiteOp a a b b`
  have hA_fix_basis : ∀ a b : Equiv.Perm (Fin 4),
      A (matToEucl (q4SiteOp a a b b)) = matToEucl (q4SiteOp a a b b) := by
    intro a b
    dsimp only [A, q4P01, q4P23]
    rw [LinearMap.comp_apply, toEuclOp_apply, toEuclOp_apply]
    refine congrArg matToEucl ?_
    change liftTwirl 4 (q4SplitPair 0 1 (by decide))
      (liftTwirl 4 (q4SplitPair 2 3 (by decide)) (q4SiteOp a a b b)) = q4SiteOp a a b b
    rw [q4SiteOp_twirl23]
    have h23 : (∑ s : Equiv.Perm (Fin 4), (T4 b b s : ℂ) • q4SiteOp a a s s) = q4SiteOp a a b b := by
      rw [Finset.sum_eq_single b]
      · rw [T4_diag]; simp
      · intro s _ hs; rw [T4_diag]; simp [hs]
      · intro h; exact absurd (Finset.mem_univ b) h
    rw [h23, q4SiteOp_twirl01]
    rw [Finset.sum_eq_single a]
    · rw [T4_diag]; simp
    · intro s _ hs; rw [T4_diag]; simp [hs]
    · intro h; exact absurd (Finset.mem_univ a) h
  -- `range A = span {matToEucl (q4SiteOp a a b b)}`
  have hA_mem_span : ∀ X : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ,
      A (matToEucl X) ∈ Submodule.span ℂ
        (Set.range fun p : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4) =>
          matToEucl (q4SiteOp p.1 p.1 p.2 p.2)) := by
    intro X
    have hAY : A (matToEucl X) =
        matToEucl (liftTwirl 4 (q4SplitPair 0 1 (by decide))
          (liftTwirl 4 (q4SplitPair 2 3 (by decide)) X)) := by
      dsimp only [A, q4P01, q4P23]
      rw [LinearMap.comp_apply, toEuclOp_apply, toEuclOp_apply]; rfl
    rw [hAY, q4_twirl01_twirl23_eq, map_sum]
    refine Submodule.sum_mem _ fun a _ => ?_
    rw [map_sum]
    refine Submodule.sum_mem _ fun b _ => ?_
    rw [map_smul]
    exact Submodule.smul_mem _ _ (Submodule.subset_span ⟨(a, b), rfl⟩)
  -- Build the `v`-family on `MatEucl (Fin 4 → Q4)` and invoke `restrict_aba_bound`!
  let v : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4) → MatEucl (Fin 4 → Q4) :=
    fun p => matToEucl (q4SiteOp p.1 p.1 p.2 p.2)
  have hv_li : LinearIndependent ℂ v := by
    rw [Fintype.linearIndependent_iff]
    intro f hf p
    have h0 : (∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4), f q • q4SiteOp q.1 q.1 q.2 q.2) = 0 := by
      have hmap : matToEucl (∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4),
          f q • q4SiteOp q.1 q.1 q.2 q.2) = 0 := by
        simpa [v, map_sum, map_smul] using hf
      exact matToEucl.injective (hmap.trans (map_zero matToEucl).symm)
    have hproj : ∀ π₁ π₂ : Equiv.Perm (Fin 4),
        (∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4),
          f q * ((4 : ℂ) ^ cycleCount4 (π₁⁻¹ * q.1) * (4 : ℂ) ^ cycleCount4 (π₂⁻¹ * q.2))) = 0 := by
      intro π₁ π₂
      have h1 := congrArg (hsInner (q4SiteOp π₁ π₁ π₂ π₂)) h0
      have hz0 : hsInner (q4SiteOp π₁ π₁ π₂ π₂) 0 = 0 := by simp [hsInner]
      rw [hsInner_sum_right, hz0] at h1
      simp_rw [hsInner_smul_right, q4_pair_hsInner] at h1
      exact h1
    have hsum0 : (∑ π₁ : Equiv.Perm (Fin 4), ∑ π₂ : Equiv.Perm (Fin 4),
        (wg4 p.1 π₁ : ℂ) * (wg4 p.2 π₂ : ℂ) *
          ∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4),
            f q * ((4 : ℂ) ^ cycleCount4 (π₁⁻¹ * q.1) * (4 : ℂ) ^ cycleCount4 (π₂⁻¹ * q.2))) = 0 := by
      simp_rw [hproj, mul_zero, Finset.sum_const_zero]
    have hwg_eval : ∀ x y : Equiv.Perm (Fin 4),
        (∑ π : Equiv.Perm (Fin 4), (wg4 x π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * y)) =
          if x = y then 1 else 0 := by
      intro x y
      have hcast := congrArg ((↑) : ℚ → ℂ) (wg4_mul_G4 x y)
      push_cast at hcast
      by_cases h : x = y
      · simpa [h] using hcast
      · simpa [h] using hcast
    have hcalc : (∑ π₁ : Equiv.Perm (Fin 4), ∑ π₂ : Equiv.Perm (Fin 4),
        (wg4 p.1 π₁ : ℂ) * (wg4 p.2 π₂ : ℂ) *
          ∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4),
            f q * ((4 : ℂ) ^ cycleCount4 (π₁⁻¹ * q.1) * (4 : ℂ) ^ cycleCount4 (π₂⁻¹ * q.2))) = f p := by
      simp_rw [Finset.mul_sum]
      calc _ = ∑ π₁, ∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4), ∑ π₂,
                (wg4 p.1 π₁ : ℂ) * (wg4 p.2 π₂ : ℂ) *
                  (f q * ((4 : ℂ) ^ cycleCount4 (π₁⁻¹ * q.1) * (4 : ℂ) ^ cycleCount4 (π₂⁻¹ * q.2))) :=
            Finset.sum_congr rfl fun π₁ _ => Finset.sum_comm
        _ = ∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4), ∑ π₁, ∑ π₂,
              (wg4 p.1 π₁ : ℂ) * (wg4 p.2 π₂ : ℂ) *
                (f q * ((4 : ℂ) ^ cycleCount4 (π₁⁻¹ * q.1) * (4 : ℂ) ^ cycleCount4 (π₂⁻¹ * q.2))) :=
            Finset.sum_comm
        _ = ∑ q : Equiv.Perm (Fin 4) × Equiv.Perm (Fin 4),
              f q * ((if p.1 = q.1 then (1 : ℂ) else 0) * (if p.2 = q.2 then (1 : ℂ) else 0)) := by
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [← hwg_eval p.1 q.1, ← hwg_eval p.2 q.2, Finset.sum_mul, Finset.mul_sum]
            refine Finset.sum_congr rfl fun π₁ _ => ?_
            rw [Finset.mul_sum, Finset.mul_sum]
            refine Finset.sum_congr rfl fun π₂ _ => by ring
        _ = f p := by
            rw [Finset.sum_eq_single p]
            · simp
            · intro q _ hqp
              by_cases h1 : p.1 = q.1
              · have h2 : p.2 ≠ q.2 := fun h2 => hqp (Prod.ext h1.symm h2.symm)
                simp [h1, h2]
              · simp [h1]
            · intro h; exact absurd (Finset.mem_univ p) h
    rw [hcalc] at hsum0
    exact hsum0
  -- Exact action of `A ∘ B ∘ A` on `q4SiteOp a a b b`
  let Qmat : Equiv.Perm (Fin 4) → Equiv.Perm (Fin 4) → Equiv.Perm (Fin 4) → Equiv.Perm (Fin 4) → ℝ :=
    fun a b a' b' => ((∑ s : Equiv.Perm (Fin 4), T4 a b s * T4 a s a' * T4 s b b' : ℚ) : ℝ)
  have hABA_action : ∀ a b : Equiv.Perm (Fin 4),
      A (B (A (v (a, b)))) = ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
        (Qmat a b a' b' : ℂ) • v (a', b') := by
    intro a b
    dsimp only [v]
    rw [hA_fix_basis a b]
    dsimp only [A, B, q4P01, q4P12, q4P23]
    rw [LinearMap.comp_apply, toEuclOp_apply, toEuclOp_apply, toEuclOp_apply]
    change matToEucl (liftTwirl 4 (q4SplitPair 0 1 (by decide))
      (liftTwirl 4 (q4SplitPair 2 3 (by decide))
        (liftTwirl 4 (q4SplitPair 1 2 (by decide)) (q4SiteOp a a b b)))) = _
    rw [q4SiteOp_twirl12]
    have hstep : liftTwirl 4 (q4SplitPair 0 1 (by decide))
        (liftTwirl 4 (q4SplitPair 2 3 (by decide))
          (∑ s : Equiv.Perm (Fin 4), (T4 a b s : ℂ) • q4SiteOp a s s b)) =
        ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
          (Qmat a b a' b' : ℂ) • q4SiteOp a' a' b' b' := by
      have hlin23 : ∀ (s : Finset (Equiv.Perm (Fin 4))) (f : Equiv.Perm (Fin 4) → Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ),
          liftTwirl 4 (q4SplitPair 2 3 (by decide)) (∑ x ∈ s, f x) =
            ∑ x ∈ s, liftTwirl 4 (q4SplitPair 2 3 (by decide)) (f x) :=
        fun s f => map_sum (q4TwirlLin 2 3 (by decide)) f s
      have hlin01 : ∀ (s : Finset (Equiv.Perm (Fin 4))) (f : Equiv.Perm (Fin 4) → Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ),
          liftTwirl 4 (q4SplitPair 0 1 (by decide)) (∑ x ∈ s, f x) =
            ∑ x ∈ s, liftTwirl 4 (q4SplitPair 0 1 (by decide)) (f x) :=
        fun s f => map_sum (q4TwirlLin 0 1 (by decide)) f s
      rw [hlin23, hlin01]
      have hterm : ∀ s : Equiv.Perm (Fin 4),
          liftTwirl 4 (q4SplitPair 0 1 (by decide))
            (liftTwirl 4 (q4SplitPair 2 3 (by decide)) ((T4 a b s : ℂ) • q4SiteOp a s s b)) =
          ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
            ((T4 a b s : ℂ) * (T4 a s a' : ℂ) * (T4 s b b' : ℂ)) • q4SiteOp a' a' b' b' := by
        intro s
        rw [liftTwirl_smul, q4SiteOp_twirl23, liftTwirl_smul, hlin01]
        simp_rw [liftTwirl_smul, q4SiteOp_twirl01, Finset.smul_sum, smul_smul]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ => by
          congr 1; ring
      simp_rw [hterm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun a' _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun b' _ => ?_
      rw [← Finset.sum_smul]
      congr 1
      dsimp only [Qmat]; push_cast; rfl
    rw [hstep, map_sum]
    refine Finset.sum_congr rfl fun a' _ => by
      rw [map_sum]; refine Finset.sum_congr rfl fun b' _ => by rw [map_smul]
  have hABA_diag : ∀ a : Equiv.Perm (Fin 4), A (B (A (v (a, a)))) = v (a, a) := by
    intro a
    rw [hABA_action a a]
    rw [Finset.sum_eq_single a]
    · rw [Finset.sum_eq_single a]
      · have hq : Qmat a a a a = 1 := by
          dsimp only [Qmat]
          have h1 : (∑ s : Equiv.Perm (Fin 4), T4 a a s * T4 a s a * T4 s a a) = 1 := by
            rw [Finset.sum_eq_single a]
            · simp [T4_diag]
            · intro s _ hs; simp [T4_diag, hs]
            · intro h; exact absurd (Finset.mem_univ a) h
          rw [h1]; norm_num
        rw [hq]; simp
      · intro b' _ hb'
        have hq : Qmat a a a b' = 0 := by
          dsimp only [Qmat]
          have h1 : (∑ s : Equiv.Perm (Fin 4), T4 a a s * T4 a s a * T4 s a b') = 0 := by
            refine Finset.sum_eq_zero fun s _ => ?_
            by_cases hsa : s = a
            · subst hsa; simp [T4_diag, hb']
            · simp [T4_diag, hsa]
          rw [h1]; norm_num
        rw [hq]; simp
      · intro h; exact absurd (Finset.mem_univ a) h
    · intro a' _ ha'
      refine Finset.sum_eq_zero fun b' _ => ?_
      have hq : Qmat a a a' b' = 0 := by
        dsimp only [Qmat]
        have h1 : (∑ s : Equiv.Perm (Fin 4), T4 a a s * T4 a s a' * T4 s a b') = 0 := by
          refine Finset.sum_eq_zero fun s _ => ?_
          by_cases hsa : s = a
          · subst hsa; simp [T4_diag, ha']
          · simp [T4_diag, hsa]
        rw [h1]; norm_num
      rw [hq]; simp
    · intro h; exact absurd (Finset.mem_univ a) h
  let w : Equiv.Perm (Fin 4) → Equiv.Perm (Fin 4) → ℝ := fun a b => (cycleWeight4 (a⁻¹ * b) : ℝ)
  have hw_pos : ∀ a b, a ≠ b → 0 < w a b := fun a b hab => by
    dsimp only [w]
    have hne : a⁻¹ * b ≠ 1 := fun h => hab (inv_mul_eq_one.mp h)
    exact_mod_cast cycleWeight4_pos hne
  have hcert : ∀ a b, a ≠ b →
      ∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
        (if a' = b' then (0 : ℝ) else w a' b' * |Qmat a b a' b'|) ≤ (25 / 64 : ℝ) * w a b := by
    intro a b hab
    have hq := knabe_weighted_l1_cert a b hab
    have hcast : (((∑ a' : Equiv.Perm (Fin 4), ∑ b' : Equiv.Perm (Fin 4),
        if a' = b' then (0 : ℚ) else
          cycleWeight4 (a'⁻¹ * b') *
            |∑ s : Equiv.Perm (Fin 4), T4 a b s * T4 a s a' * T4 s b b'|) : ℚ) : ℝ) ≤
        (((25 / 64 : ℚ) * cycleWeight4 (a⁻¹ * b) : ℚ) : ℝ) := by exact_mod_cast hq
    push_cast at hcast
    refine le_trans ?_ hcast
    refine le_of_eq ?_
    refine Finset.sum_congr rfl fun a' _ => Finset.sum_congr rfl fun b' _ => ?_
    split_ifs <;> simp [w, Qmat]
  have hBA_bound : ∀ x ∈ K4ᗮ, ‖B (A x)‖ ^ 2 ≤ (25 / 64 : ℝ) * ‖x‖ ^ 2 := by
    have hK4_eq : K4 = Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => v (a, a)) := by
      dsimp only [K4, v]; simp_rw [q4SiteOp_diag]
    rw [hK4_eq]
    exact restrict_aba_bound A B hAproj hBproj v (fun p => hA_fix_basis p.1 p.2) hv_li
      (fun x => by
        have hx : x = matToEucl (matToEucl.symm x) := (matToEucl.apply_symm_apply x).symm
        rw [hx]; exact hA_mem_span (matToEucl.symm x))
      w hw_pos Qmat (by norm_num) hcert hABA_diag (fun a b _ => hABA_action a b)
  -- Step 1: Kernel identification `ker(1 - q4P01) ⊓ ker(1 - q4P12) ⊓ ker(1 - q4P23) = K4`
  have hker_eq : LinearMap.ker ((1 : Module.End ℂ _) - q4P01) ⊓
      LinearMap.ker ((1 : Module.End ℂ _) - q4P12) ⊓
      LinearMap.ker ((1 : Module.End ℂ _) - q4P23) = K4 := by
    apply le_antisymm
    · intro x hx
      have hx01 : q4P01 x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.1.1
      have hx12 : q4P12 x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.1.2
      have hx23 : q4P23 x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.2
      have hAx : A x = x := by dsimp only [A]; rw [LinearMap.comp_apply, hx23, hx01]
      have hBx : B x = x := hx12
      -- Decompose `x = u + v` with `u ∈ K4, v ∈ K4ᗮ`
      have : K4.HasOrthogonalProjection := Submodule.HasOrthogonalProjection.ofCompleteSpace K4
      let u := K4.starProjection x
      let v := x - u
      have huK : u ∈ K4 := Submodule.starProjection_apply_mem K4 x
      have hvK : v ∈ K4ᗮ := Submodule.sub_starProjection_mem_orthogonal (K := K4) x
      -- Every element of `K4` is fixed by `A` and `B`
      have hK_fix : ∀ y ∈ K4, A y = y ∧ B y = y := by
        intro y hy
        refine Submodule.span_induction (p := fun z _ => A z = z ∧ B z = z) ?_ ?_ ?_ ?_ hy
        · rintro _ ⟨a, rfl⟩
          dsimp only
          rw [← q4SiteOp_diag a]
          refine ⟨hA_fix_basis a a, ?_⟩
          dsimp only [B, q4P12]
          rw [toEuclOp_apply]; congr 1
          change liftTwirl 4 (q4SplitPair 1 2 (by decide)) (q4SiteOp a a a a) = q4SiteOp a a a a
          rw [q4SiteOp_twirl12, Finset.sum_eq_single a]
          · simp [T4_diag]
          · intro s _ hs; simp [T4_diag, hs]
          · intro h; exact absurd (Finset.mem_univ a) h
        · simp
        · intro z₁ z₂ _ _ h1 h2; exact ⟨by rw [map_add, h1.1, h2.1], by rw [map_add, h1.2, h2.2]⟩
        · intro c z _ hz; exact ⟨by rw [map_smul, hz.1], by rw [map_smul, hz.2]⟩
      have hBAv : B (A v) = v := by
        dsimp only [v]
        rw [map_sub, map_sub, hAx, hBx, (hK_fix u huK).1, (hK_fix u huK).2]
      have hvb := hBA_bound v hvK
      rw [hBAv] at hvb
      have hv0 : v = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp (by nlinarith [sq_nonneg ‖v‖]))
      have hxu : x = u := sub_eq_zero.mp hv0
      rw [hxu]; exact huK
    · intro x hx
      refine Submodule.span_induction (p := fun z _ => z ∈ LinearMap.ker ((1 : Module.End ℂ _) - q4P01) ⊓
          LinearMap.ker ((1 : Module.End ℂ _) - q4P12) ⊓ LinearMap.ker ((1 : Module.End ℂ _) - q4P23))
          ?_ ?_ ?_ ?_ hx
      · rintro _ ⟨a, rfl⟩
        dsimp only
        rw [← q4SiteOp_diag a]
        have hf01 : q4P01 (matToEucl (q4SiteOp a a a a)) = matToEucl (q4SiteOp a a a a) := by
          dsimp only [q4P01]; rw [toEuclOp_apply]; congr 1
          change liftTwirl 4 (q4SplitPair 0 1 (by decide)) (q4SiteOp a a a a) = q4SiteOp a a a a
          rw [q4SiteOp_twirl01, Finset.sum_eq_single a]
          · simp [T4_diag]
          · intro s _ hs; simp [T4_diag, hs]
          · intro h; exact absurd (Finset.mem_univ a) h
        have hf12 : q4P12 (matToEucl (q4SiteOp a a a a)) = matToEucl (q4SiteOp a a a a) := by
          dsimp only [q4P12]; rw [toEuclOp_apply]; congr 1
          change liftTwirl 4 (q4SplitPair 1 2 (by decide)) (q4SiteOp a a a a) = q4SiteOp a a a a
          rw [q4SiteOp_twirl12, Finset.sum_eq_single a]
          · simp [T4_diag]
          · intro s _ hs; simp [T4_diag, hs]
          · intro h; exact absurd (Finset.mem_univ a) h
        have hf23 : q4P23 (matToEucl (q4SiteOp a a a a)) = matToEucl (q4SiteOp a a a a) := by
          dsimp only [q4P23]; rw [toEuclOp_apply]; congr 1
          change liftTwirl 4 (q4SplitPair 2 3 (by decide)) (q4SiteOp a a a a) = q4SiteOp a a a a
          rw [q4SiteOp_twirl23, Finset.sum_eq_single a]
          · simp [T4_diag]
          · intro s _ hs; simp [T4_diag, hs]
          · intro h; exact absurd (Finset.mem_univ a) h
        exact ⟨⟨(IsOrthoProj.mem_ker_sub_iff _).mpr hf01, (IsOrthoProj.mem_ker_sub_iff _).mpr hf12⟩,
          (IsOrthoProj.mem_ker_sub_iff _).mpr hf23⟩
      · exact Submodule.zero_mem _
      · intro z₁ z₂ _ _ h1 h2; exact Submodule.add_mem _ h1 h2
      · intro c z _ hz; exact Submodule.smul_mem _ c hz
  -- Step 2: `ker(1 - A) ⊓ ker(1 - B) = K4`, apply `two_proj_gap`, compare `(1 - A) + (1 - B) ≤ h4`, apply `sq_ge_of_gap_psd`
  have hkerAB : LinearMap.ker ((1 : Module.End ℂ _) - A) ⊓ LinearMap.ker ((1 : Module.End ℂ _) - B) = K4 := by
    rw [← hker_eq]
    apply le_antisymm
    · intro x hx
      have hAx : A x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.1
      have hBx : B x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.2
      have h01 : q4P01 x = x := by
        calc q4P01 x = q4P01 (A x) := by rw [hAx]
          _ = (q4P01 ∘ₗ q4P01) (q4P23 x) := rfl
          _ = q4P01 (q4P23 x) := by rw [q4P01_isOrthoProj.idem]
          _ = x := hAx
      have h23 : q4P23 x = x := by
        have hA2 : q4P23 (A x) = A x := by
          calc q4P23 (A x) = (q4P23 ∘ₗ q4P01) (q4P23 x) := rfl
            _ = (q4P01 ∘ₗ q4P23) (q4P23 x) := by rw [q4P01_comm_q4P23]
            _ = q4P01 (q4P23 x) := by rw [LinearMap.comp_apply, q4P23_isOrthoProj.apply_apply]
        simpa [hAx] using hA2
      exact ⟨⟨(IsOrthoProj.mem_ker_sub_iff x).mpr h01, hx.2⟩, (IsOrthoProj.mem_ker_sub_iff x).mpr h23⟩
    · intro x hx
      have h01 : q4P01 x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.1.1
      have h23 : q4P23 x = x := (IsOrthoProj.mem_ker_sub_iff x).mp hx.2
      exact ⟨(IsOrthoProj.mem_ker_sub_iff x).mpr (by dsimp only [A]; rw [LinearMap.comp_apply, h23, h01]),
        hx.1.2⟩
  have htwo := two_proj_gap hAproj hBproj (μ := 5 / 8) (by norm_num) (by norm_num) (by
    intro x hx
    rw [hkerAB] at hx
    have hinner : (inner ℂ x (A (B (A x)))).re = ‖B (A x)‖ ^ 2 := by
      rw [← hAproj.symm, hBproj.inner_self_eq_norm_sq]
    rw [hinner]
    have hb := hBA_bound x hx
    have hsq : (5 / 8 : ℝ) ^ 2 = 25 / 64 := by norm_num
    rw [hsq]; exact hb)
  have hh4_symm : h4.IsSymmetric := fun u v => by
    simp only [h4, LinearMap.add_apply, inner_add_left, inner_add_right]
    rw [q4P01_isOrthoProj.sub_one.symm, q4P12_isOrthoProj.sub_one.symm, q4P23_isOrthoProj.sub_one.symm]
  have hh4_psd : ∀ x, 0 ≤ (inner ℂ x (h4 x)).re := fun x => by
    simp only [h4, LinearMap.add_apply, inner_add_right, Complex.add_re,
      q4P01_isOrthoProj.sub_one.inner_self_eq_norm_sq,
      q4P12_isOrthoProj.sub_one.inner_self_eq_norm_sq,
      q4P23_isOrthoProj.sub_one.inner_self_eq_norm_sq]
    positivity
  let I4 : Module.End ℂ (MatEucl (Fin 4 → Q4)) := 1
  have hh4_ker : LinearMap.ker h4 = K4 := by
    rw [← hker_eq]
    ext x
    simp only [LinearMap.mem_ker, Submodule.mem_inf]
    constructor
    · intro hx
      have hre := congrArg (fun v => (inner ℂ x v).re) hx
      simp only [inner_zero_right, Complex.zero_re, h4, LinearMap.add_apply, inner_add_right,
        Complex.add_re, q4P01_isOrthoProj.sub_one.inner_self_eq_norm_sq,
        q4P12_isOrthoProj.sub_one.inner_self_eq_norm_sq,
        q4P23_isOrthoProj.sub_one.inner_self_eq_norm_sq] at hre
      have h1 : ‖(I4 - q4P01) x‖ ^ 2 = 0 := by nlinarith [sq_nonneg ‖(I4 - q4P01) x‖, sq_nonneg ‖(I4 - q4P12) x‖, sq_nonneg ‖(I4 - q4P23) x‖]
      have h2 : ‖(I4 - q4P12) x‖ ^ 2 = 0 := by nlinarith [sq_nonneg ‖(I4 - q4P01) x‖, sq_nonneg ‖(I4 - q4P12) x‖, sq_nonneg ‖(I4 - q4P23) x‖]
      have h3 : ‖(I4 - q4P23) x‖ ^ 2 = 0 := by nlinarith [sq_nonneg ‖(I4 - q4P01) x‖, sq_nonneg ‖(I4 - q4P12) x‖, sq_nonneg ‖(I4 - q4P23) x‖]
      exact ⟨⟨norm_eq_zero.mp (sq_eq_zero_iff.mp h1), norm_eq_zero.mp (sq_eq_zero_iff.mp h2)⟩,
        norm_eq_zero.mp (sq_eq_zero_iff.mp h3)⟩
    · rintro ⟨⟨h1, h2⟩, h3⟩
      simp [h4, h1, h2, h3]
  have hh4_ge_AB : ∀ x : MatEucl (Fin 4 → Q4),
      (inner ℂ x ((I4 - A) x)).re + (inner ℂ x ((I4 - B) x)).re ≤
        (inner ℂ x (h4 x)).re := by
    intro x
    have hsplitA : (I4 - A) x = (I4 - q4P01) x + q4P01 ((I4 - q4P23) x) := by
      simp only [I4, A, LinearMap.sub_apply, Module.End.one_apply, LinearMap.comp_apply, map_sub]
      abel
    have hleA : (inner ℂ x ((I4 - A) x)).re ≤
        (inner ℂ x ((I4 - q4P01) x)).re + (inner ℂ x ((I4 - q4P23) x)).re := by
      rw [hsplitA, inner_add_right, Complex.add_re]
      have hproj : IsOrthoProj (q4P01 ∘ₗ (I4 - q4P23)) :=
        q4P01_isOrthoProj.comp_of_comm q4P23_isOrthoProj.sub_one (by
          ext u
          simp only [LinearMap.comp_apply, I4, LinearMap.sub_apply, Module.End.one_apply, map_sub]
          have hc := LinearMap.congr_fun q4P01_comm_q4P23 u
          simp only [LinearMap.comp_apply] at hc
          rw [hc])
      have hterm : (inner ℂ x (q4P01 ((I4 - q4P23) x))).re ≤
          (inner ℂ x ((I4 - q4P23) x)).re := by
        have h1 : (inner ℂ x (q4P01 ((I4 - q4P23) x))).re =
            ‖q4P01 ((I4 - q4P23) x)‖ ^ 2 :=
          hproj.inner_self_eq_norm_sq x
        rw [h1, q4P23_isOrthoProj.sub_one.inner_self_eq_norm_sq]
        exact pow_le_pow_left₀ (norm_nonneg _) (q4P01_isOrthoProj.norm_le _) 2
      linarith
    have hh4_eq : (inner ℂ x (h4 x)).re =
        (inner ℂ x ((I4 - q4P01) x)).re +
        (inner ℂ x ((I4 - q4P12) x)).re +
        (inner ℂ x ((I4 - q4P23) x)).re := by
      simp only [h4, I4, LinearMap.add_apply, inner_add_right, Complex.add_re]
    rw [hh4_eq]
    dsimp only [B]
    linarith
  have hh4_gap : ∀ x ∈ (LinearMap.ker h4)ᗮ, (3 / 8 : ℝ) * ‖x‖ ^ 2 ≤ (inner ℂ x (h4 x)).re := by
    intro x hx
    rw [hh4_ker, ← hkerAB] at hx
    have ht := htwo x hx
    simp only [LinearMap.add_apply, inner_add_right, Complex.add_re] at ht
    have hg := hh4_ge_AB x
    linarith
  exact ⟨hker_eq, sq_ge_of_gap_psd hh4_symm hh4_psd hh4_gap⟩

end FourQubitKnabe

end

end NoisyBrickwork
end Mod_Sec3c_FourQubit

section Mod_Sec3d_RingGap
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 3E: Periodic Ring Knabe Gap, Global Kernel, and 4-Copy Brickwork Contraction -/

section RingSpectralGap

lemma site_val_one {p : ℕ} : (1 : Site p).val = 1 := by
  change (1 : ℕ) % siteCount p = 1
  exact Nat.mod_eq_of_lt (by unfold siteCount; omega)

lemma site_val_two {p : ℕ} (hp : 2 ≤ p) : (2 : Site p).val = 2 := by
  change (2 : ℕ) % siteCount p = 2
  exact Nat.mod_eq_of_lt (by unfold siteCount; omega)

lemma site_val_three {p : ℕ} (hp : 2 ≤ p) : (3 : Site p).val = 3 := by
  change (3 : ℕ) % siteCount p = 3
  exact Nat.mod_eq_of_lt (by unfold siteCount; omega)

lemma site_succ_ne {p : ℕ} (i : Site p) : i ≠ i + 1 := by
  intro h
  have hv := congrArg Fin.val h
  rw [Fin.val_add, site_val_one] at hv
  have hi := i.isLt
  by_cases hlt : i.val + 1 < siteCount p
  · rw [Nat.mod_eq_of_lt hlt] at hv; omega
  · have hmod : (i.val + 1) % siteCount p = 0 := by
      have heq : i.val + 1 = siteCount p := by omega
      rw [heq, Nat.mod_self]
    rw [hmod] at hv; unfold siteCount at *; omega

lemma site_add_ne_of_lt {p : ℕ} (i : Site p) (k : ℕ) (hk1 : 1 ≤ k) (hklt : k < siteCount p) :
    i ≠ i + ⟨k, hklt⟩ := by
  intro h
  have hv := congrArg Fin.val h
  rw [Fin.val_add] at hv
  dsimp at hv
  have hi := i.isLt
  by_cases hlt : i.val + k < siteCount p
  · rw [Nat.mod_eq_of_lt hlt] at hv; omega
  · have hmod : (i.val + k) % siteCount p = i.val + k - siteCount p := by
      rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]
    rw [hmod] at hv; omega

lemma site_add_one_add_one {p : ℕ} (hp : 2 ≤ p) (i : Site p) :
    i + 1 + 1 = i + 2 := by
  apply Fin.ext
  simp only [Fin.val_add, site_val_one, site_val_two hp]
  rw [Nat.mod_add_mod]

lemma site_add_two_add_one {p : ℕ} (hp : 2 ≤ p) (i : Site p) :
    i + 2 + 1 = i + 3 := by
  apply Fin.ext
  simp only [Fin.val_add, site_val_one, site_val_two hp, site_val_three hp]
  rw [Nat.mod_add_mod]

/-- Orthogonal projection for the 4-copy two-qubit Haar twirl on bond `(i, i + 1)`. -/
def ringProj {p : ℕ} (i : Site p) : Module.End ℂ (MatEucl (Fin 4 → Basis p)) :=
  localTwirlOp 4 i (i + 1) (site_succ_ne i)

lemma ringProj_isOrthoProj {p : ℕ} (i : Site p) : IsOrthoProj (ringProj i) :=
  localTwirlOp_isOrthoProj 4 i (i + 1) (site_succ_ne i)

lemma ringProj_comm {p : ℕ} (i j : Site p) (h0 : i ≠ j) (h1 : i + 1 ≠ j) (h2 : j + 1 ≠ i) :
    ringProj i ∘ₗ ringProj j = ringProj j ∘ₗ ringProj i := by
  apply LinearMap.ext; intro u
  have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
  rw [LinearMap.comp_apply, LinearMap.comp_apply, hu]
  dsimp only [ringProj, localTwirlOp]
  rw [toEuclOp_apply, toEuclOp_apply, toEuclOp_apply, toEuclOp_apply]
  refine congrArg matToEucl ?_
  have h11 : i + 1 ≠ j + 1 := fun h => h0 (add_right_cancel h)
  exact localTwirl_comm_of_disjoint 4 (site_succ_ne i) (site_succ_ne j)
    h0 h2.symm h1 h11 (matToEucl.symm u)

/-- Split `Basis p` into 4 distinct sites `s 0, s 1, s 2, s 3` and the complement. -/
def splitFour {p : ℕ} (s : Fin 4 → Site p) (hinj : Function.Injective s) :
    Basis p ≃ Q4 × ({j : Site p // ∀ k : Fin 4, j ≠ s k} → Bit) where
  toFun x := (fun k => x (s k), fun j => x j.1)
  invFun q j :=
    if h0 : j = s 0 then q.1 0
    else if h1 : j = s 1 then q.1 1
    else if h2 : j = s 2 then q.1 2
    else if h3 : j = s 3 then q.1 3
    else q.2 ⟨j, fun k => by fin_cases k <;> assumption⟩
  left_inv x := by
    funext j
    by_cases h0 : j = s 0
    · subst h0; simp
    · by_cases h1 : j = s 1
      · subst h1; simp [h0]
      · by_cases h2 : j = s 2
        · subst h2; simp [h0, h1]
        · by_cases h3 : j = s 3
          · subst h3; simp [h0, h1, h2]
          · simp [h0, h1, h2, h3]
  right_inv q := by
    have h01 : s 1 ≠ s 0 := fun h => by have := hinj h; contradiction
    have h02 : s 2 ≠ s 0 := fun h => by have := hinj h; contradiction
    have h12 : s 2 ≠ s 1 := fun h => by have := hinj h; contradiction
    have h03 : s 3 ≠ s 0 := fun h => by have := hinj h; contradiction
    have h13 : s 3 ≠ s 1 := fun h => by have := hinj h; contradiction
    have h23 : s 3 ≠ s 2 := fun h => by have := hinj h; contradiction
    apply Prod.ext
    · funext k; fin_cases k
      · simp
      · simp [h01]
      · simp [h02, h12]
      · simp [h03, h13, h23]
    · funext ⟨j, hj⟩
      simp [hj 0, hj 1, hj 2, hj 3]

lemma embedGate_eq_liftMat_splitFour {p : ℕ} (s : Fin 4 → Site p) (hinj : Function.Injective s)
    (a b : Fin 4) (hne : a ≠ b) (g : GateMatrix) :
    embedGate (s a) (s b) g = liftMat (splitFour s hinj) (liftMat (q4SplitPair a b hne) g) := by
  ext x y
  dsimp only [embedGate, liftMat]
  have hiff : (∀ j : Site p, j ≠ s a → j ≠ s b → x j = y j) ↔
      ((splitFour s hinj x).2 = (splitFour s hinj y).2 ∧
       (q4SplitPair a b hne (splitFour s hinj x).1).2 =
         (q4SplitPair a b hne (splitFour s hinj y).1).2) := by
    constructor
    · intro h
      refine ⟨?_, ?_⟩
      · funext ⟨j, hj⟩; exact h j (hj a) (hj b)
      · funext ⟨k, hka, hkb⟩
        exact h (s k) (fun heq => hka (hinj heq)) (fun heq => hkb (hinj heq))
    · rintro ⟨hcomp, h4⟩ j hja hjb
      by_cases hex : ∃ k : Fin 4, j = s k
      · rcases hex with ⟨k, rfl⟩
        have hka : k ≠ a := fun h => hja (congrArg s h)
        have hkb : k ≠ b := fun h => hjb (congrArg s h)
        exact congrFun h4 ⟨k, hka, hkb⟩
      · push Not at hex
        exact congrFun hcomp ⟨j, hex⟩
  by_cases h : ∀ j : Site p, j ≠ s a → j ≠ s b → x j = y j
  · rcases hiff.mp h with ⟨hc, h4⟩
    rw [ite_eq_left_iff.mpr fun hn => absurd h hn,
      ite_eq_left_iff.mpr fun hn => absurd hc hn,
      ite_eq_left_iff.mpr fun hn => absurd h4 hn]
    rfl
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    by_cases hc : (splitFour s hinj x).2 = (splitFour s hinj y).2
    · have h4 : (q4SplitPair a b hne (splitFour s hinj x).1).2 ≠
          (q4SplitPair a b hne (splitFour s hinj y).1).2 :=
        fun h4 => h (hiff.mpr ⟨hc, h4⟩)
      rw [ite_eq_left_iff.mpr fun hn => absurd hc hn,
        ite_eq_right_iff.mpr fun hp => absurd hp h4]
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp hc]

lemma sliceMat_localTwirl_splitFour {p : ℕ} (s : Fin 4 → Site p) (hinj : Function.Injective s)
    (a b : Fin 4) (hne : a ≠ b)
    (r₁ r₂ : Fin 4 → {j : Site p // ∀ k : Fin 4, j ≠ s k} → Bit)
    (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    sliceMat (splitFour s hinj) r₁ r₂ (localTwirl 4 (s a) (s b) X) =
      liftTwirl 4 (q4SplitPair a b hne) (sliceMat (splitFour s hinj) r₁ r₂ X) := by
  ext u v
  dsimp only [sliceMat, localTwirl, liftTwirl]
  rw [← haarUnitary_bitProd_eq_gateLaw]
  refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
  have hmat := sliceMat_conj_liftMat (splitFour s hinj) r₁ r₂
    (liftMat (q4SplitPair a b hne) U.val) X
  rw [← embedGate_eq_liftMat_splitFour s hinj a b hne U.val] at hmat
  exact congrFun (congrFun hmat u) v

/-- Four consecutive sites `(i, i+1, i+2, i+3)` on the periodic ring. -/
def ringWindow {p : ℕ} (i : Site p) : Fin 4 → Site p
  | 0 => i
  | 1 => i + 1
  | 2 => i + 2
  | 3 => i + 3

lemma ringWindow_injective {p : ℕ} (hp : 2 ≤ p) (i : Site p) :
    Function.Injective (ringWindow i) := by
  have hsc : 6 ≤ siteCount p := by unfold siteCount; omega
  have h1 : (1 : Site p) = ⟨1, by omega⟩ := Fin.ext site_val_one
  have h2 : (2 : Site p) = ⟨2, by omega⟩ := Fin.ext (site_val_two hp)
  have h3 : (3 : Site p) = ⟨3, by omega⟩ := Fin.ext (site_val_three hp)
  have h01 : i ≠ i + 1 := site_succ_ne i
  have h02 : i ≠ i + 2 := by rw [h2]; exact site_add_ne_of_lt i 2 (by omega) (by omega)
  have h03 : i ≠ i + 3 := by rw [h3]; exact site_add_ne_of_lt i 3 (by omega) (by omega)
  have h12 : i + 1 ≠ i + 2 := by
    rw [← site_add_one_add_one hp i]; exact site_succ_ne (i + 1)
  have h13 : i + 1 ≠ i + 3 := by
    have heq : i + 3 = i + 1 + 2 := by
      rw [← site_add_two_add_one hp i, ← site_add_one_add_one hp i, site_add_one_add_one hp (i + 1)]
    rw [heq, h2]; exact site_add_ne_of_lt (i + 1) 2 (by omega) (by omega)
  have h23 : i + 2 ≠ i + 3 := by
    rw [← site_add_two_add_one hp i]; exact site_succ_ne (i + 2)
  intro a b hab
  fin_cases a <;> fin_cases b <;>
    simp only [ringWindow] at hab <;> first
    | rfl
    | exact absurd hab h01
    | exact absurd hab h02
    | exact absurd hab h03
    | exact absurd hab.symm h01
    | exact absurd hab h12
    | exact absurd hab h13
    | exact absurd hab.symm h02
    | exact absurd hab.symm h12
    | exact absurd hab h23
    | exact absurd hab.symm h03
    | exact absurd hab.symm h13
    | exact absurd hab.symm h23

/-- Local 3-bond Knabe inequality lifted from 4 qubits to any 4 consecutive sites on the ring. -/
lemma ring_local_knabe_gap {p : ℕ} (hp : 2 ≤ p) (i : Site p)
    (x : MatEucl (Fin 4 → Basis p)) :
    let Q := fun k : Site p => (1 : Module.End ℂ (MatEucl (Fin 4 → Basis p))) - ringProj k
    let h := Q i + Q (i + 1) + Q (i + 2)
    (3 / 8 : ℝ) * (inner ℂ x (h x)).re ≤ (inner ℂ x (h (h x))).re := by
  intro Q h
  let X := matToEucl.symm x
  have hx : x = matToEucl X := (matToEucl.apply_symm_apply x).symm
  let e := splitFour (ringWindow i) (ringWindow_injective hp i)
  let hMat : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ →
      Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ := fun Z =>
    (Z - localTwirl 4 i (i + 1) Z) +
    (Z - localTwirl 4 (i + 1) (i + 1 + 1) Z) +
    (Z - localTwirl 4 (i + 2) (i + 2 + 1) Z)
  let h4Mat : Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ → Matrix (Fin 4 → Q4) (Fin 4 → Q4) ℂ := fun Y =>
    (Y - liftTwirl 4 (q4SplitPair 0 1 (by decide)) Y) +
    (Y - liftTwirl 4 (q4SplitPair 1 2 (by decide)) Y) +
    (Y - liftTwirl 4 (q4SplitPair 2 3 (by decide)) Y)
  have hh_apply : ∀ Z, h (matToEucl Z) = matToEucl (hMat Z) := by
    intro Z
    dsimp only [h, Q, ringProj, localTwirlOp, hMat]
    simp only [LinearMap.add_apply, LinearMap.sub_apply, Module.End.one_apply, toEuclOp_apply,
      ← map_sub, ← map_add]
    rfl
  let h4 : Module.End ℂ (MatEucl (Fin 4 → Q4)) :=
    ((1 : Module.End ℂ _) - q4P01) + ((1 : Module.End ℂ _) - q4P12) + ((1 : Module.End ℂ _) - q4P23)
  have hh4_apply : ∀ Y, h4 (matToEucl Y) = matToEucl (h4Mat Y) := by
    intro Y
    dsimp only [h4, q4P01, q4P12, q4P23, h4Mat]
    simp only [LinearMap.add_apply, LinearMap.sub_apply, Module.End.one_apply, toEuclOp_apply,
      ← map_sub, ← map_add]
    rfl
  have hslice_h : ∀ r₁ r₂ Z, sliceMat e r₁ r₂ (hMat Z) = h4Mat (sliceMat e r₁ r₂ Z) := by
    intro r₁ r₂ Z
    have hs01 : sliceMat e r₁ r₂ (localTwirl 4 i (i + 1) Z) =
        liftTwirl 4 (q4SplitPair 0 1 (by decide)) (sliceMat e r₁ r₂ Z) :=
      sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 0 1 (by decide) r₁ r₂ Z
    have hs12 : sliceMat e r₁ r₂ (localTwirl 4 (i + 1) (i + 1 + 1) Z) =
        liftTwirl 4 (q4SplitPair 1 2 (by decide)) (sliceMat e r₁ r₂ Z) := by
      rw [site_add_one_add_one hp i]
      exact sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 1 2 (by decide) r₁ r₂ Z
    have hs23 : sliceMat e r₁ r₂ (localTwirl 4 (i + 2) (i + 2 + 1) Z) =
        liftTwirl 4 (q4SplitPair 2 3 (by decide)) (sliceMat e r₁ r₂ Z) := by
      rw [site_add_two_add_one hp i]
      exact sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 2 3 (by decide) r₁ r₂ Z
    dsimp only [hMat, h4Mat]
    have hadd : ∀ A B, sliceMat e r₁ r₂ (A + B) = sliceMat e r₁ r₂ A + sliceMat e r₁ r₂ B := fun _ _ => rfl
    have hsub : ∀ A B, sliceMat e r₁ r₂ (A - B) = sliceMat e r₁ r₂ A - sliceMat e r₁ r₂ B := fun _ _ => rfl
    rw [hadd, hadd, hsub, hsub, hsub, hs01, hs12, hs23]
  rw [hx, hh_apply, hh_apply, inner_matToEucl, inner_matToEucl,
    hsInner_eq_sum_sliceMat e, hsInner_eq_sum_sliceMat e]
  simp only [Complex.re_sum, Finset.mul_sum]
  refine Finset.sum_le_sum fun r₁ _ => Finset.sum_le_sum fun r₂ _ => ?_
  rw [hslice_h, hslice_h, hslice_h]
  have hq4 : (3 / 8 : ℝ) * (inner ℂ (matToEucl (sliceMat e r₁ r₂ X)) (h4 (matToEucl (sliceMat e r₁ r₂ X)))).re ≤
      (inner ℂ (matToEucl (sliceMat e r₁ r₂ X)) (h4 (h4 (matToEucl (sliceMat e r₁ r₂ X))))).re :=
    q4_knabe_gap_and_kernel.2 (matToEucl (sliceMat e r₁ r₂ X))
  rw [hh4_apply, hh4_apply, inner_matToEucl, inner_matToEucl] at hq4
  exact hq4

/-- Linear independence of `permOp (Fin 3 → Bit)` over `ℂ` (from `wg4_mul_G4` on the first 2 qubits). -/
lemma permOp_fin3_linearIndependent :
    LinearIndependent ℂ (fun a : Equiv.Perm (Fin 4) => permOp (Fin 3 → Bit) a) := by
  rw [Fintype.linearIndependent_iff]
  intro c hc a₀
  -- Restrict to `Fin 4 → Bit × Bit` by setting qubit 2 to `0`
  have h2 : (∑ a : Equiv.Perm (Fin 4), c a • permOp (Bit × Bit) a) = 0 := by
    ext u v
    let u3 : Fin 4 → Fin 3 → Bit := fun k j => match j with | 0 => (u k).1 | 1 => (u k).2 | 2 => 0
    let v3 : Fin 4 → Fin 3 → Bit := fun k j => match j with | 0 => (v k).1 | 1 => (v k).2 | 2 => 0
    have hpt := congrFun (congrFun hc u3) v3
    simp only [Matrix.sum_apply, Matrix.smul_apply, Matrix.zero_apply, smul_eq_mul] at hpt ⊢
    rw [← hpt]
    refine Finset.sum_congr rfl fun a _ => ?_
    congr 1
    dsimp only [permOp]
    have hiff : ((fun k => u (a k)) = v) ↔ ((fun k => u3 (a k)) = v3) := by
      constructor
      · intro h; funext k j; fin_cases j
        · exact congrArg Prod.fst (congrFun h k)
        · exact congrArg Prod.snd (congrFun h k)
        · rfl
      · intro h; funext k; apply Prod.ext
        · exact congrFun (congrFun h k) 0
        · exact congrFun (congrFun h k) 1
    by_cases h : (fun k => u (a k)) = v
    · rw [ite_eq_left_iff.mpr fun hn => absurd h hn,
        ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h) hn]
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp h,
        ite_eq_right_iff.mpr fun hp => absurd (hiff.mpr hp) h]
  have hproj : ∀ π : Equiv.Perm (Fin 4),
      (∑ a : Equiv.Perm (Fin 4), c a * (4 : ℂ) ^ cycleCount4 (π⁻¹ * a)) = 0 := by
    intro π
    have h1 := congrArg (hsInner (permOp (Bit × Bit) π)) h2
    have hz : hsInner (permOp (Bit × Bit) π) 0 = 0 := by simp [hsInner]
    rw [hsInner_sum_right, hz] at h1
    simp_rw [hsInner_smul_right, hsInner_permOp_four] at h1
    have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
    simpa [hcard] using h1
  have hsum0 : (∑ π : Equiv.Perm (Fin 4), (wg4 a₀ π : ℂ) *
      ∑ a : Equiv.Perm (Fin 4), c a * (4 : ℂ) ^ cycleCount4 (π⁻¹ * a)) = 0 := by
    simp_rw [hproj, mul_zero, Finset.sum_const_zero]
  have hwg_eval : ∀ a : Equiv.Perm (Fin 4),
      (∑ π : Equiv.Perm (Fin 4), (wg4 a₀ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * a)) =
        if a₀ = a then 1 else 0 := by
    intro a
    have hcast := congrArg ((↑) : ℚ → ℂ) (wg4_mul_G4 a₀ a)
    push_cast at hcast
    by_cases h : a₀ = a <;> simpa [h] using hcast
  have hcalc : (∑ π : Equiv.Perm (Fin 4), (wg4 a₀ π : ℂ) *
      ∑ a : Equiv.Perm (Fin 4), c a * (4 : ℂ) ^ cycleCount4 (π⁻¹ * a)) = c a₀ := by
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    calc _ = ∑ a : Equiv.Perm (Fin 4), c a *
              ∑ π : Equiv.Perm (Fin 4), (wg4 a₀ π : ℂ) * (4 : ℂ) ^ cycleCount4 (π⁻¹ * a) := by
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun π _ => by ring
      _ = ∑ a : Equiv.Perm (Fin 4), c a * (if a₀ = a then 1 else 0) := by
            refine Finset.sum_congr rfl fun a _ => by rw [hwg_eval a]
      _ = c a₀ := by
            rw [Finset.sum_eq_single a₀]
            · simp
            · intro a _ ha; simp [ha.symm]
            · intro h; exact absurd (Finset.mem_univ a₀) h
  rw [hcalc] at hsum0
  exact hsum0

lemma permOp_eq_prod_sites {p : ℕ} (a : Equiv.Perm (Fin 4)) (u v : Fin 4 → Basis p) :
    permOp (Basis p) a u v =
      ∏ j : Site p, permOp Bit a (fun k => u k j) (fun k => v k j) := by
  dsimp only [permOp]
  have hiff : ((fun k => u (a k)) = v) ↔ (∀ j : Site p, (fun k => u (a k) j) = (fun k => v k j)) := by
    constructor
    · intro h j; funext k; exact congrFun (congrFun h k) j
    · intro h; funext k j; exact congrFun (h j) k
  by_cases h : (fun k => u (a k)) = v
  · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
    symm
    refine Finset.prod_eq_one fun j _ => ?_
    exact ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h j) hn
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    symm
    have hex : ∃ j : Site p, (fun k => u (a k) j) ≠ (fun k => v k j) := by
      by_contra hall; push Not at hall; exact h (hiff.mpr hall)
    rcases hex with ⟨j₀, hj₀⟩
    refine Finset.prod_eq_zero (Finset.mem_univ j₀) ?_
    exact ite_eq_right_iff.mpr fun hp => absurd hp hj₀

lemma permOp_Q4_eq_prod (a : Equiv.Perm (Fin 4)) (u v : Fin 4 → Q4) :
    permOp Q4 a u v =
      ∏ k : Fin 4, permOp Bit a (fun r => u r k) (fun r => v r k) := by
  rw [← q4SiteOp_diag a, q4SiteOp]
  rw [Fin.prod_univ_four]

/-- Global kernel identification on the periodic ring (`p ≥ 2`, `n ≥ 6`):
the joint fixed-point subspace of all nearest-neighbor 4-copy twirls is exactly `span {permOp a}`. -/
theorem ring_kernel_eq_span_permOp {p : ℕ} (hp : 2 ≤ p) :
    (⨅ i : Site p, LinearMap.ker ((1 : Module.End ℂ _) - ringProj i)) =
      Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => matToEucl (permOp (Basis p) a)) := by
  have hsc : 6 ≤ siteCount p := by unfold siteCount; omega
  apply le_antisymm
  · intro x hx
    rw [Submodule.mem_iInf] at hx
    let X := matToEucl.symm x
    have hxX : x = matToEucl X := (matToEucl.apply_symm_apply x).symm
    have hfix : ∀ i : Site p, localTwirl 4 i (i + 1) X = X := by
      intro i
      have hki := (IsOrthoProj.mem_ker_sub_iff x).mp (hx i)
      rw [hxX] at hki
      dsimp only [ringProj, localTwirlOp] at hki
      rw [toEuclOp_apply] at hki
      exact matToEucl.injective hki
    -- Helper: on any 4-site window `ringWindow i`, every slice lies in `span {permOp Q4 a}`
    have hwin_span : ∀ i : Site p,
        ∃ S : Equiv.Perm (Fin 4) →
            (Fin 4 → ({j : Site p // ∀ k : Fin 4, j ≠ ringWindow i k} → Bit)) →
            (Fin 4 → ({j : Site p // ∀ k : Fin 4, j ≠ ringWindow i k} → Bit)) → ℂ,
          ∀ u v : Fin 4 → Basis p,
            X u v = ∑ a : Equiv.Perm (Fin 4),
              (∏ k : Fin 4, permOp Bit a (fun r => u r (ringWindow i k)) (fun r => v r (ringWindow i k))) *
                S a (fun r j => u r j.1) (fun r j => v r j.1) := by
      intro i
      let e := splitFour (ringWindow i) (ringWindow_injective hp i)
      have hslice_mem : ∀ r₁ r₂,
          matToEucl (sliceMat e r₁ r₂ X) ∈
            Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => matToEucl (permOp Q4 a)) := by
        intro r₁ r₂
        rw [← q4_knabe_gap_and_kernel.1]
        have hf01 : q4P01 (matToEucl (sliceMat e r₁ r₂ X)) = matToEucl (sliceMat e r₁ r₂ X) := by
          dsimp only [q4P01]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
          change liftTwirl 4 (q4SplitPair 0 1 (by decide)) (sliceMat e r₁ r₂ X) = sliceMat e r₁ r₂ X
          rw [← sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 0 1 (by decide)]
          exact congrArg (sliceMat e r₁ r₂) (hfix i)
        have hf12 : q4P12 (matToEucl (sliceMat e r₁ r₂ X)) = matToEucl (sliceMat e r₁ r₂ X) := by
          dsimp only [q4P12]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
          change liftTwirl 4 (q4SplitPair 1 2 (by decide)) (sliceMat e r₁ r₂ X) = sliceMat e r₁ r₂ X
          rw [← sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 1 2 (by decide)]
          change sliceMat e r₁ r₂ (localTwirl 4 (i + 1) (i + 2) X) = sliceMat e r₁ r₂ X
          rw [← site_add_one_add_one hp i]
          exact congrArg (sliceMat e r₁ r₂) (hfix (i + 1))
        have hf23 : q4P23 (matToEucl (sliceMat e r₁ r₂ X)) = matToEucl (sliceMat e r₁ r₂ X) := by
          dsimp only [q4P23]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
          change liftTwirl 4 (q4SplitPair 2 3 (by decide)) (sliceMat e r₁ r₂ X) = sliceMat e r₁ r₂ X
          rw [← sliceMat_localTwirl_splitFour (ringWindow i) (ringWindow_injective hp i) 2 3 (by decide)]
          change sliceMat e r₁ r₂ (localTwirl 4 (i + 2) (i + 3) X) = sliceMat e r₁ r₂ X
          rw [← site_add_two_add_one hp i]
          exact congrArg (sliceMat e r₁ r₂) (hfix (i + 2))
        exact ⟨⟨(IsOrthoProj.mem_ker_sub_iff _).mpr hf01, (IsOrthoProj.mem_ker_sub_iff _).mpr hf12⟩,
          (IsOrthoProj.mem_ker_sub_iff _).mpr hf23⟩
      have hex : ∀ r₁ r₂, ∃ c : Equiv.Perm (Fin 4) → ℂ,
          sliceMat e r₁ r₂ X = ∑ a : Equiv.Perm (Fin 4), c a • permOp Q4 a := by
        intro r₁ r₂
        obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℂ).mp (hslice_mem r₁ r₂)
        refine ⟨c, matToEucl.injective ?_⟩
        rw [map_sum]; simp_rw [map_smul]; exact hc.symm
      choose S hS using hex
      refine ⟨fun a r₁ r₂ => S r₁ r₂ a, fun u v => ?_⟩
      let r₁ : Fin 4 → {j : Site p // ∀ k : Fin 4, j ≠ ringWindow i k} → Bit := fun r j => u r j.1
      let r₂ : Fin 4 → {j : Site p // ∀ k : Fin 4, j ≠ ringWindow i k} → Bit := fun r j => v r j.1
      let u4 : Fin 4 → Q4 := fun r k => u r (ringWindow i k)
      let v4 : Fin 4 → Q4 := fun r k => v r (ringWindow i k)
      have hXuv : X u v = sliceMat e r₁ r₂ X u4 v4 := by
        dsimp only [sliceMat, e, splitFour, r₁, r₂, u4, v4]
        congr 1 <;> (funext r; exact ((splitFour (ringWindow i) (ringWindow_injective hp i)).left_inv _).symm)
      rw [hXuv, hS r₁ r₂]
      simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [permOp_Q4_eq_prod, mul_comm]
    -- Induction on `m` from `4` to `siteCount p`
    have hind : ∀ m : ℕ, 4 ≤ m → m ≤ siteCount p →
        ∃ R : Equiv.Perm (Fin 4) →
            (Fin 4 → ({j : Site p // m ≤ j.val} → Bit)) →
            (Fin 4 → ({j : Site p // m ≤ j.val} → Bit)) → ℂ,
          ∀ u v : Fin 4 → Basis p,
            X u v = ∑ a : Equiv.Perm (Fin 4),
              (∏ j : {j : Site p // j.val < m}, permOp Bit a (fun r => u r j.1) (fun r => v r j.1)) *
                R a (fun r j => u r j.1) (fun r j => v r j.1) := by
      intro m hm4
      induction m with
      | zero => omega
      | succ m ih =>
        intro hmlt
        by_cases hm3 : m = 3
        · -- Base case `m + 1 = 4`: directly from `hwin_span 0`!
          subst hm3
          obtain ⟨S, hS⟩ := hwin_span (0 : Site p)
          have hw0 : ∀ k : Fin 4, (ringWindow (0 : Site p) k).val = k.val := by
            intro k; fin_cases k
            · rfl
            · change (0 + (1 : Site p)).val = 1; rw [zero_add, site_val_one]
            · change (0 + (2 : Site p)).val = 2; rw [zero_add, site_val_two hp]
            · change (0 + (3 : Site p)).val = 3; rw [zero_add, site_val_three hp]
          let ege : {j : Site p // 4 ≤ j.val} ≃ {j : Site p // ∀ k : Fin 4, j ≠ ringWindow 0 k} :=
            { toFun := fun j => ⟨j.1, fun k heq => by
                have hv := congrArg Fin.val heq; rw [hw0 k] at hv; have := j.2; have := k.isLt; omega⟩
              invFun := fun j => ⟨j.1, by
                by_contra hlt; push Not at hlt
                have := j.2 ⟨j.1.val, hlt⟩
                apply this; apply Fin.ext; rw [hw0]⟩
              left_inv := fun ⟨_, _⟩ => rfl
              right_inv := fun ⟨_, _⟩ => rfl }
          let elt : Fin 4 ≃ {j : Site p // j.val < 4} :=
            { toFun := fun k => ⟨ringWindow 0 k, by rw [hw0]; exact k.isLt⟩
              invFun := fun j => ⟨j.1.val, j.2⟩
              left_inv := fun k => Fin.ext (hw0 k)
              right_inv := fun j => Subtype.ext (Fin.ext (hw0 ⟨j.1.val, j.2⟩)) }
          refine ⟨fun a r₁ r₂ => S a (fun r j => r₁ r (ege.symm j)) (fun r j => r₂ r (ege.symm j)),
            fun u v => ?_⟩
          rw [hS u v]
          refine Finset.sum_congr rfl fun a _ => ?_
          congr 1
          rw [← Equiv.prod_comp elt]
          rfl
        · -- Inductive step `4 ≤ m < siteCount p` → `m + 1`
          have hm4' : 4 ≤ m := by omega
          obtain ⟨R, hR⟩ := ih hm4' (by omega)
          let i₀ : Site p := ⟨m - 3, by omega⟩
          obtain ⟨S, hS⟩ := hwin_span i₀
          have hwi : ∀ k : Fin 4, (ringWindow i₀ k).val = m - 3 + k.val := by
            intro k
            have hk_lt : m - 3 + k.val < siteCount p := by have := k.isLt; omega
            fin_cases k
            · simp [ringWindow, i₀]
            · change (i₀ + 1).val = m - 3 + 1
              rw [Fin.val_add, site_val_one]; dsimp only [i₀]; exact Nat.mod_eq_of_lt hk_lt
            · change (i₀ + 2).val = m - 3 + 2
              rw [Fin.val_add, site_val_two hp]; dsimp only [i₀]; exact Nat.mod_eq_of_lt hk_lt
            · change (i₀ + 3).val = m - 3 + 3
              rw [Fin.val_add, site_val_three hp]; dsimp only [i₀]; exact Nat.mod_eq_of_lt hk_lt
          -- Define `R'` by evaluating `S` at `0` on `< m - 3` and `r₁, r₂` on `≥ m + 1`
          let pad : (Fin 4 → ({j : Site p // m + 1 ≤ j.val} → Bit)) →
              (Fin 4 → ({j : Site p // ∀ k : Fin 4, j ≠ ringWindow i₀ k} → Bit)) :=
            fun r k j => if h : m + 1 ≤ j.1.val then r k ⟨j.1, h⟩ else 0
          let R' : Equiv.Perm (Fin 4) →
              (Fin 4 → ({j : Site p // m + 1 ≤ j.val} → Bit)) →
              (Fin 4 → ({j : Site p // m + 1 ≤ j.val} → Bit)) → ℂ :=
            fun a r₁ r₂ => S a (pad r₁) (pad r₂)
          -- Prove `R a (m_bit ⊕ r₁) (m_bit ⊕ r₂) = permOp Bit a u_m v_m * R' a r₁ r₂`!
          have hR_factor : ∀ (r₁ r₂ : Fin 4 → ({j : Site p // m ≤ j.val} → Bit)) (a : Equiv.Perm (Fin 4)),
              R a r₁ r₂ =
                permOp Bit a (fun k => r₁ k ⟨⟨m, by omega⟩, le_rfl⟩)
                  (fun k => r₂ k ⟨⟨m, by omega⟩, le_rfl⟩) *
                R' a (fun k j => r₁ k ⟨j.1, by have := j.2; omega⟩)
                  (fun k j => r₂ k ⟨j.1, by have := j.2; omega⟩) := by
            intro r₁ r₂
            let r₁' : Fin 4 → ({j : Site p // m + 1 ≤ j.val} → Bit) :=
              fun k j => r₁ k ⟨j.1, by have := j.2; omega⟩
            let r₂' : Fin 4 → ({j : Site p // m + 1 ≤ j.val} → Bit) :=
              fun k j => r₂ k ⟨j.1, by have := j.2; omega⟩
            let um : Fin 4 → Bit := fun k => r₁ k ⟨⟨m, by omega⟩, le_rfl⟩
            let vm : Fin 4 → Bit := fun k => r₂ k ⟨⟨m, by omega⟩, le_rfl⟩
            have hlin : (∑ a : Equiv.Perm (Fin 4),
                (R a r₁ r₂ - permOp Bit a um vm * R' a r₁' r₂') • permOp (Fin 3 → Bit) a) = 0 := by
              ext w₁ w₂
              -- Construct full `u, v : Fin 4 → Basis p` matching `0` on `< m-3`, `w` on `{m-3, m-2, m-1}`, `r` on `≥ m`
              let u : Fin 4 → Basis p := fun k j =>
                if hge : m ≤ j.val then r₁ k ⟨j, hge⟩
                else if hlt : j.val < m - 3 then 0
                else w₁ k ⟨j.val - (m - 3), by omega⟩
              let v : Fin 4 → Basis p := fun k j =>
                if hge : m ≤ j.val then r₂ k ⟨j, hge⟩
                else if hlt : j.val < m - 3 then 0
                else w₂ k ⟨j.val - (m - 3), by omega⟩
              have heq := (hR u v).symm.trans (hS u v)
              -- Evaluate `hR u v` side
              have hL : (∑ a : Equiv.Perm (Fin 4),
                  (∏ j : {j : Site p // j.val < m}, permOp Bit a (fun k => u k j.1) (fun k => v k j.1)) *
                    R a (fun k j => u k j.1) (fun k j => v k j.1)) =
                  ∑ a : Equiv.Perm (Fin 4), R a r₁ r₂ * permOp (Fin 3 → Bit) a w₁ w₂ := by
                refine Finset.sum_congr rfl fun a _ => ?_
                have hr1 : (fun k (j : {j : Site p // m ≤ j.val}) => u k j.1) = r₁ := by
                  funext k ⟨j, hj⟩; simp [u, hj]
                have hr2 : (fun k (j : {j : Site p // m ≤ j.val}) => v k j.1) = r₂ := by
                  funext k ⟨j, hj⟩; simp [v, hj]
                rw [hr1, hr2, mul_comm]
                congr 1
                -- Split product over `j < m` into `j < m - 3` (all `= 1`) and `m - 3 ≤ j < m` (gives `permOp (Fin 3 → Bit)`)
                have hprod_eq : (∏ j : {j : Site p // j.val < m},
                    permOp Bit a (fun k => u k j.1) (fun k => v k j.1)) =
                    ∏ t : Fin 3, permOp Bit a (fun k => w₁ k t) (fun k => w₂ k t) := by
                  let S3 : Finset {j : Site p // j.val < m} :=
                    Finset.univ.filter (fun j => m - 3 ≤ j.1.val)
                  have hcompl : ∀ j ∈ Finset.univ, j ∉ S3 →
                      permOp Bit a (fun k => u k j.1) (fun k => v k j.1) = 1 := by
                    intro ⟨j, hj⟩ _ hjnot
                    have hlt : j.val < m - 3 := by simp [S3] at hjnot; omega
                    have hnge : ¬ m ≤ j.val := by omega
                    have hu0 : (fun k => u k j) = fun _ => 0 := by funext k; simp [u, hnge, hlt]
                    have hv0 : (fun k => v k j) = fun _ => 0 := by funext k; simp [v, hnge, hlt]
                    rw [hu0, hv0]; simp [permOp]
                  rw [← Finset.prod_subset (Finset.subset_univ S3) hcompl]
                  refine Finset.prod_bij (fun (j : {j : Site p // j.val < m}) (hj : j ∈ S3) =>
                      (⟨j.1.val - (m - 3), by simp [S3] at hj; have := j.2; omega⟩ : Fin 3))
                    (fun _ _ => Finset.mem_univ _)
                    (fun j₁ hj₁ j₂ hj₂ heq => by
                      simp [S3] at hj₁ hj₂
                      have := congrArg Fin.val heq; dsimp at this
                      exact Subtype.ext (Fin.ext (by omega)))
                    (fun t _ => ⟨⟨⟨m - 3 + t.val, by have := t.isLt; omega⟩, by have := t.isLt; dsimp; omega⟩,
                      by simp only [S3, Finset.mem_filter, Finset.mem_univ, true_and]; omega,
                      Fin.ext (by dsimp; omega)⟩)
                    (fun ⟨j, hj⟩ hjS => by
                      simp [S3] at hjS
                      have hnge : ¬ m ≤ j.val := by omega
                      have hnlt : ¬ j.val < m - 3 := by omega
                      have huw : (fun k => u k j) = fun k => w₁ k ⟨j.val - (m - 3), by omega⟩ := by
                        funext k; simp [u, hnge, hnlt]
                      have hvw : (fun k => v k j) = fun k => w₂ k ⟨j.val - (m - 3), by omega⟩ := by
                        funext k; simp [v, hnge, hnlt]
                      rw [huw, hvw])
                rw [hprod_eq]
                -- `∏ t : Fin 3, permOp Bit a (w₁ · t) (w₂ · t) = permOp (Fin 3 → Bit) a w₁ w₂`
                dsimp only [permOp]
                have hiff : ((fun k => w₁ (a k)) = w₂) ↔
                    (∀ t : Fin 3, (fun k => w₁ (a k) t) = (fun k => w₂ k t)) := by
                  constructor
                  · intro h t; funext k; exact congrFun (congrFun h k) t
                  · intro h; funext k t; exact congrFun (h t) k
                by_cases h : (fun k => w₁ (a k)) = w₂
                · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
                  exact Finset.prod_eq_one fun t _ => ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h t) hn
                · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
                  have hex : ∃ t : Fin 3, (fun k => w₁ (a k) t) ≠ (fun k => w₂ k t) := by
                    by_contra hall; push Not at hall; exact h (hiff.mpr hall)
                  rcases hex with ⟨t₀, ht₀⟩
                  exact Finset.prod_eq_zero (Finset.mem_univ t₀)
                    (ite_eq_right_iff.mpr fun hp => absurd hp ht₀)
              -- Evaluate `hS u v` side
              have hRside : (∑ a : Equiv.Perm (Fin 4),
                  (∏ k : Fin 4, permOp Bit a (fun r => u r (ringWindow i₀ k))
                    (fun r => v r (ringWindow i₀ k))) *
                  S a (fun r j => u r j.1) (fun r j => v r j.1)) =
                  ∑ a : Equiv.Perm (Fin 4),
                    (permOp Bit a um vm * R' a r₁' r₂') * permOp (Fin 3 → Bit) a w₁ w₂ := by
                refine Finset.sum_congr rfl fun a _ => ?_
                have hpad1 : (fun r (j : {j : Site p // ∀ k : Fin 4, j ≠ ringWindow i₀ k}) => u r j.1) =
                    pad r₁' := by
                  funext r ⟨j, hj⟩
                  dsimp only [u, pad, r₁']
                  by_cases hge1 : m + 1 ≤ j.val
                  · have hge : m ≤ j.val := by omega
                    simp [hge1, hge]
                  · have hlt : j.val < m - 3 := by
                      by_contra hge3; push Not at hge3
                      have hne := hj ⟨j.val - (m - 3), by omega⟩
                      apply hne; apply Fin.ext; rw [hwi]; dsimp; omega
                    have hnge : ¬ m ≤ j.val := by omega
                    simp [hge1, hnge, hlt]
                have hpad2 : (fun r (j : {j : Site p // ∀ k : Fin 4, j ≠ ringWindow i₀ k}) => v r j.1) =
                    pad r₂' := by
                  funext r ⟨j, hj⟩
                  dsimp only [v, pad, r₂']
                  by_cases hge1 : m + 1 ≤ j.val
                  · have hge : m ≤ j.val := by omega
                    simp [hge1, hge]
                  · have hlt : j.val < m - 3 := by
                      by_contra hge3; push Not at hge3
                      have hne := hj ⟨j.val - (m - 3), by omega⟩
                      apply hne; apply Fin.ext; rw [hwi]; dsimp; omega
                    have hnge : ¬ m ≤ j.val := by omega
                    simp [hge1, hnge, hlt]
                rw [hpad1, hpad2]
                have hw3_eq : ringWindow i₀ 3 = ⟨m, by omega⟩ := Fin.ext (by rw [hwi 3]; dsimp; omega)
                have hu3 : (fun r => u r (ringWindow i₀ 3)) = um := by
                  funext r; rw [hw3_eq]; simp [u, um]
                have hv3 : (fun r => v r (ringWindow i₀ 3)) = vm := by
                  funext r; rw [hw3_eq]; simp [v, vm]
                have hwk : ∀ t : Fin 3,
                    (fun r => u r (ringWindow i₀ ⟨t.val, by omega⟩)) = (fun r => w₁ r t) ∧
                    (fun r => v r (ringWindow i₀ ⟨t.val, by omega⟩)) = (fun r => w₂ r t) := by
                  intro t
                  have hval : (ringWindow i₀ ⟨t.val, by omega⟩).val = m - 3 + t.val := hwi ⟨t.val, by omega⟩
                  have hnge : ¬ m ≤ (ringWindow i₀ ⟨t.val, by omega⟩).val := by have := t.isLt; omega
                  have hnlt : ¬ (ringWindow i₀ ⟨t.val, by omega⟩).val < m - 3 := by omega
                  have hsub : (⟨(ringWindow i₀ ⟨t.val, by omega⟩).val - (m - 3), by omega⟩ : Fin 3) = t :=
                    Fin.ext (by dsimp; omega)
                  exact ⟨by funext r; simp only [u, hnge, hnlt, ↓reduceDIte, hsub],
                    by funext r; simp only [v, hnge, hnlt, ↓reduceDIte, hsub]⟩
                have hprod4 : (∏ k : Fin 4, permOp Bit a (fun r => u r (ringWindow i₀ k))
                      (fun r => v r (ringWindow i₀ k))) =
                    permOp Bit a um vm * permOp (Fin 3 → Bit) a w₁ w₂ := by
                  have hu0 : (fun r => u r (ringWindow i₀ 0)) = fun r => w₁ r 0 := (hwk 0).1
                  have hv0 : (fun r => v r (ringWindow i₀ 0)) = fun r => w₂ r 0 := (hwk 0).2
                  have hu1 : (fun r => u r (ringWindow i₀ 1)) = fun r => w₁ r 1 := (hwk 1).1
                  have hv1 : (fun r => v r (ringWindow i₀ 1)) = fun r => w₂ r 1 := (hwk 1).2
                  have hu2 : (fun r => u r (ringWindow i₀ 2)) = fun r => w₁ r 2 := (hwk 2).1
                  have hv2 : (fun r => v r (ringWindow i₀ 2)) = fun r => w₂ r 2 := (hwk 2).2
                  rw [Fin.prod_univ_four, hu0, hv0, hu1, hv1, hu2, hv2, hu3, hv3]
                  have h3 : permOp Bit a (fun r => w₁ r 0) (fun r => w₂ r 0) *
                      permOp Bit a (fun r => w₁ r 1) (fun r => w₂ r 1) *
                      permOp Bit a (fun r => w₁ r 2) (fun r => w₂ r 2) =
                      permOp (Fin 3 → Bit) a w₁ w₂ := by
                    dsimp only [permOp]
                    have hiff : ((fun k => w₁ (a k)) = w₂) ↔
                        ((fun r => w₁ (a r) 0) = (fun r => w₂ r 0) ∧
                         (fun r => w₁ (a r) 1) = (fun r => w₂ r 1) ∧
                         (fun r => w₁ (a r) 2) = (fun r => w₂ r 2)) := by
                      constructor
                      · intro h; exact ⟨by funext r; exact congrFun (congrFun h r) 0,
                          by funext r; exact congrFun (congrFun h r) 1,
                          by funext r; exact congrFun (congrFun h r) 2⟩
                      · rintro ⟨h0, h1, h2⟩; funext r t; fin_cases t
                        · exact congrFun h0 r
                        · exact congrFun h1 r
                        · exact congrFun h2 r
                    by_cases h : (fun k => w₁ (a k)) = w₂
                    · rcases hiff.mp h with ⟨h0, h1, h2⟩; simp [h, h0, h1, h2]
                    · simp only [h, ↓reduceIte]
                      by_cases h0 : (fun r => w₁ (a r) 0) = (fun r => w₂ r 0)
                      · by_cases h1 : (fun r => w₁ (a r) 1) = (fun r => w₂ r 1)
                        · have h2 : (fun r => w₁ (a r) 2) ≠ (fun r => w₂ r 2) :=
                            fun h2 => h (hiff.mpr ⟨h0, h1, h2⟩)
                          simp [h0, h1, h2]
                        · simp [h0, h1]
                      · simp [h0]
                  rw [h3]; ring
                rw [hprod4]; dsimp only [R']; ring
              rw [hL, hRside] at heq
              simp only [Matrix.sum_apply, Matrix.smul_apply, Matrix.zero_apply, smul_eq_mul, sub_mul,
                Finset.sum_sub_distrib]
              exact sub_eq_zero.mpr heq
            intro a
            exact sub_eq_zero.mp ((Fintype.linearIndependent_iff.mp permOp_fin3_linearIndependent) _ hlin a)
          refine ⟨R', fun u v => ?_⟩
          rw [hR u v]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [hR_factor (fun r j => u r j.1) (fun r j => v r j.1) a, ← mul_assoc]
          congr 1
          -- Merge `j < m` product with `j = m` factor into `j < m + 1` product
          let jm : {j : Site p // j.val < m + 1} := ⟨⟨m, by omega⟩, by dsimp; omega⟩
          have hsplit : (∏ j : {j : Site p // j.val < m + 1},
              permOp Bit a (fun r => u r j.1) (fun r => v r j.1)) =
              permOp Bit a (fun r => u r jm.1) (fun r => v r jm.1) *
              ∏ j ∈ (Finset.univ : Finset {j : Site p // j.val < m + 1}).erase jm,
                permOp Bit a (fun r => u r j.1) (fun r => v r j.1) :=
            (Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ jm)).symm
          rw [hsplit, mul_comm]
          congr 1
          refine Finset.prod_bij (fun (j : {j : Site p // j.val < m}) _ => ⟨j.1, by have := j.2; omega⟩)
            (fun j _ => Finset.mem_erase.mpr ⟨fun h => by
              have := congrArg (fun x : {j : Site p // j.val < m + 1} => x.1.val) h
              dsimp [jm] at this; have := j.2; omega, Finset.mem_univ _⟩)
            (fun j₁ _ j₂ _ h => Subtype.ext (congrArg (fun x : {j : Site p // j.val < m + 1} => x.1) h))
            (fun j hj => by
              have hne : j ≠ jm := (Finset.mem_erase.mp hj).1
              have hlt : j.1.val < m := by
                have := j.2
                have hne' : j.1.val ≠ m := fun h => hne (Subtype.ext (Fin.ext h))
                omega
              exact ⟨⟨j.1, hlt⟩, Finset.mem_univ _, Subtype.ext rfl⟩)
            (fun _ _ => rfl)
    obtain ⟨R, hR⟩ := hind (siteCount p) (by omega) le_rfl
    let emptyR : Fin 4 → ({j : Site p // siteCount p ≤ j.val} → Bit) :=
      fun _ j => absurd j.2 (not_le.mpr j.1.isLt)
    have hX_eq : X = ∑ a : Equiv.Perm (Fin 4), R a emptyR emptyR • permOp (Basis p) a := by
      ext u v
      rw [hR u v]
      simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
      refine Finset.sum_congr rfl fun a _ => ?_
      have he1 : (fun r (j : {j : Site p // siteCount p ≤ j.val}) => u r j.1) = emptyR := by
        funext r j; exact absurd j.2 (not_le.mpr j.1.isLt)
      have he2 : (fun r (j : {j : Site p // siteCount p ≤ j.val}) => v r j.1) = emptyR := by
        funext r j; exact absurd j.2 (not_le.mpr j.1.isLt)
      rw [he1, he2, mul_comm, permOp_eq_prod_sites]
      congr 1
      let eall : Site p ≃ {j : Site p // j.val < siteCount p} :=
        { toFun := fun j => ⟨j, j.isLt⟩
          invFun := Subtype.val
          left_inv := fun _ => rfl
          right_inv := fun _ => rfl }
      rw [← Equiv.prod_comp eall]
      rfl
    rw [hxX, hX_eq, map_sum]
    refine Submodule.sum_mem _ fun a _ => ?_
    rw [map_smul]
    exact Submodule.smul_mem _ _ (Submodule.subset_span ⟨a, rfl⟩)
  · intro x hx
    refine Submodule.span_induction (p := fun z _ =>
        z ∈ ⨅ i : Site p, LinearMap.ker ((1 : Module.End ℂ _) - ringProj i)) ?_ ?_ ?_ ?_ hx
    · rintro _ ⟨a, rfl⟩
      rw [Submodule.mem_iInf]
      intro i
      rw [IsOrthoProj.mem_ker_sub_iff]
      dsimp only [ringProj, localTwirlOp]
      rw [toEuclOp_apply]
      refine congrArg matToEucl ?_
      change localTwirl 4 i (i + 1) (permOp (Basis p) a) = permOp (Basis p) a
      rw [localTwirl_eq_liftTwirl 4 i (i + 1) (site_succ_ne i)]
      ext u v
      dsimp only [liftTwirl]
      have hconst : ∀ U : UnitaryGroup (Bit × Bit),
          ((tensorPow 4 (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val))ᴴ *
            permOp (Basis p) a *
            tensorPow 4 (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val)) u v =
          permOp (Basis p) a u v := by
        intro U
        have hunit : liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val ∈
            Matrix.unitaryGroup (Basis p) ℂ := by
          rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, liftMat_conjTranspose,
            ← liftMat_mul]
          have hU : U.valᴴ * U.val = 1 := by
            simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp U.2
          rw [hU, liftMat_one]
        have hcomm := tensorPow_comm_permOp (t := 4) (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val) a
        have hm : (tensorPow 4 (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val))ᴴ *
            permOp (Basis p) a *
            tensorPow 4 (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val) =
            permOp (Basis p) a := by
          have hunit' : (liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val)ᴴ *
              liftMat (splitTwoSites i (i + 1) (site_succ_ne i)) U.val = 1 := by
            simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hunit
          rw [Matrix.mul_assoc, ← hcomm, ← Matrix.mul_assoc, tensorPow_conjTranspose,
            ← tensorPow_mul, hunit', tensorPow_one, Matrix.one_mul]
        exact congrFun (congrFun hm u) v
      rw [integral_congr_ae (Filter.Eventually.of_forall hconst), integral_const]
      simp
    · exact Submodule.zero_mem _
    · intro u v _ _ hu hv; exact Submodule.add_mem _ hu hv
    · intro c u _ hu; exact Submodule.smul_mem _ c hu

/-! ### 4-Copy Brickwork Spectral Gap & Contraction -/

lemma layerSite_zero_pair {p : ℕ} (j : Fin (p + 1)) :
    layerSite p 0 (j, 1) = layerSite p 0 (j, 0) + 1 := by
  apply Fin.ext
  simp only [layerSite, Nat.zero_mod, ↓reduceIte, Fin.val_add, site_val_one]
  have h0 : (finProdFinEquiv (j, (0 : Bit))).val = 2 * j.val := by
    simp [finProdFinEquiv]
  have h1' : (finProdFinEquiv (j, (1 : Bit))).val = 2 * j.val + 1 := by
    simp [finProdFinEquiv]; omega
  rw [h0, h1']
  have hj := j.isLt
  exact (Nat.mod_eq_of_lt (by unfold siteCount; omega)).symm

lemma layerSite_one_pair {p : ℕ} (j : Fin (p + 1)) :
    layerSite p 1 (j, 1) = layerSite p 1 (j, 0) + 1 := by
  apply Fin.ext
  simp only [layerSite, Nat.one_mod, one_ne_zero, ↓reduceIte, Equiv.trans_apply,
    Equiv.coe_addRight, Fin.val_add, site_val_one]
  have h0 : (finProdFinEquiv (j, (0 : Bit))).val = 2 * j.val := by
    simp [finProdFinEquiv]
  have h1' : (finProdFinEquiv (j, (1 : Bit))).val = 2 * j.val + 1 := by
    simp [finProdFinEquiv]; omega
  rw [h0, h1', Nat.mod_add_mod]

/-- 2-layer brickwork spectral gap: both `P_odd ∘ P_even` and `P_even ∘ P_odd` contract
by `≤ √(48/49)` on `(span {permOp a})ᗮ` for every `p ≥ 2` (`n ≥ 6`). -/
theorem brickwork_two_layer_contraction {p : ℕ} (hp : 2 ≤ p) :
    let K := Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => matToEucl (permOp (Basis p) a))
    (∀ x ∈ Kᗮ, ‖layerTwirlOp 4 1 (layerTwirlOp 4 0 x)‖ ^ 2 ≤ (48 / 49 : ℝ) * ‖x‖ ^ 2) ∧
    (∀ x ∈ Kᗮ, ‖layerTwirlOp 4 0 (layerTwirlOp 4 1 x)‖ ^ 2 ≤ (48 / 49 : ℝ) * ‖x‖ ^ 2) := by
  intro K
  have hsc : 6 ≤ siteCount p := by unfold siteCount; omega
  let Pe : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 4 → Basis p)) :=
    fun j => localTwirlOp 4 (layerSite p 0 (j, 0)) (layerSite p 0 (j, 1)) (layerSite_pair_ne p 0 j)
  let Po : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 4 → Basis p)) :=
    fun j => localTwirlOp 4 (layerSite p 1 (j, 0)) (layerSite p 1 (j, 1)) (layerSite_pair_ne p 1 j)
  have hPe_eq : ∀ j : Fin (p + 1), Pe j = ringProj (layerSite p 0 (j, 0)) := by
    intro j; apply LinearMap.ext; intro u
    have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
    rw [hu]; dsimp only [Pe, ringProj, localTwirlOp]
    rw [toEuclOp_apply, toEuclOp_apply]
    refine congrArg matToEucl ?_
    change localTwirl 4 (layerSite p 0 (j, 0)) (layerSite p 0 (j, 1)) _ =
      localTwirl 4 (layerSite p 0 (j, 0)) (layerSite p 0 (j, 0) + 1) _
    rw [layerSite_zero_pair j]
  have hPo_eq : ∀ j : Fin (p + 1), Po j = ringProj (layerSite p 1 (j, 0)) := by
    intro j; apply LinearMap.ext; intro u
    have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
    rw [hu]; dsimp only [Po, ringProj, localTwirlOp]
    rw [toEuclOp_apply, toEuclOp_apply]
    refine congrArg matToEucl ?_
    change localTwirl 4 (layerSite p 1 (j, 0)) (layerSite p 1 (j, 1)) _ =
      localTwirl 4 (layerSite p 1 (j, 0)) (layerSite p 1 (j, 0) + 1) _
    rw [layerSite_one_pair j]
  have h1_val : ∀ j : Fin (p + 1), layerSite p 1 (j, 0) = finProdFinEquiv (j, 1) := by
    intro j; apply Fin.ext
    simp only [layerSite, Nat.one_mod, one_ne_zero, ↓reduceIte, Equiv.trans_apply,
      Equiv.coe_addRight, Fin.val_add, site_val_one]
    have h0 : (finProdFinEquiv (j, (0 : Bit))).val = 2 * j.val := by simp [finProdFinEquiv]
    have h1' : (finProdFinEquiv (j, (1 : Bit))).val = 2 * j.val + 1 := by simp [finProdFinEquiv]; omega
    rw [h0, h1']; have := j.isLt; exact Nat.mod_eq_of_lt (by unfold siteCount; omega)
  -- Bijection `Fin (p + 1) ⊕ Fin (p + 1) ≃ Site p` via even/odd cell starts
  let eSite : Fin (p + 1) ⊕ Fin (p + 1) ≃ Site p :=
    { toFun := Sum.elim (fun j => layerSite p 0 (j, 0)) (fun j => layerSite p 1 (j, 0))
      invFun := fun s =>
        match finProdFinEquiv.symm s with
        | (j, 0) => Sum.inl j
        | (j, 1) => Sum.inr j
      left_inv := by
        intro x; rcases x with j | j
        · simp [layerSite]
        · simp [h1_val j]
      right_inv := by
        intro s
        obtain ⟨⟨j, b⟩, hjb⟩ := finProdFinEquiv.surjective s
        subst hjb
        simp only [Equiv.symm_apply_apply]
        fin_cases b
        · simp [layerSite]
        · exact h1_val j }
  let Ip : Module.End ℂ (MatEucl (Fin 4 → Basis p)) := 1
  have hker_eq : (⨅ j : Fin (p + 1), LinearMap.ker (Ip - Pe j)) ⊓
      (⨅ j : Fin (p + 1), LinearMap.ker (Ip - Po j)) = K := by
    dsimp only [K]
    rw [← ring_kernel_eq_span_permOp hp]
    ext u
    simp only [Submodule.mem_inf, Submodule.mem_iInf, hPe_eq, hPo_eq, Ip]
    constructor
    · rintro ⟨he, ho⟩ s
      have hs := eSite.apply_symm_apply s
      rw [← hs]
      cases h : eSite.symm s with
      | inl j => exact he j
      | inr j => exact ho j
    · intro hall
      exact ⟨fun j => hall _, fun j => hall _⟩
  -- Periodic Knabe gap `≥ 1/16`
  have hknabe := knabe_periodic_gap hsc ringProj ringProj_isOrthoProj
    (fun i j h0 h1 h2 => ringProj_comm i j h0 h1 h2)
    (fun i x => ring_local_knabe_gap hp i x)
  have hgap_eo : ∀ x ∈ ((⨅ j : Fin (p + 1), LinearMap.ker (Ip - Pe j)) ⊓
      (⨅ j : Fin (p + 1), LinearMap.ker (Ip - Po j)))ᗮ,
      (1 / 16 : ℝ) * ‖x‖ ^ 2 ≤
        (inner ℂ x ((∑ j : Fin (p + 1), (Ip - Pe j)) x)).re +
        (inner ℂ x ((∑ j : Fin (p + 1), (Ip - Po j)) x)).re := by
    intro x hx
    rw [hker_eq] at hx
    dsimp only [K] at hx
    rw [← ring_kernel_eq_span_permOp hp] at hx
    have hk := hknabe x hx
    have hsum : (∑ s : Site p, (Ip - ringProj s)) =
        (∑ j : Fin (p + 1), (Ip - Pe j)) +
        (∑ j : Fin (p + 1), (Ip - Po j)) := by
      rw [← Equiv.sum_comp eSite, Fintype.sum_sum_type]
      simp only [eSite, Equiv.coe_fn_mk, Sum.elim_inl, Sum.elim_inr, hPe_eq, hPo_eq]
    change (1 / 16 : ℝ) * ‖x‖ ^ 2 ≤ (inner ℂ x ((∑ s : Site p, (Ip - ringProj s)) x)).re at hk
    rw [hsum, LinearMap.add_apply, inner_add_right, Complex.add_re] at hk
    exact hk
  -- Commutativity hypotheses for `detectability_lemma`
  have hcomm_e : ∀ j k : Fin (p + 1), Commute (Pe j) (Pe k) := fun j k => by
    by_cases hjk : j = k
    · subst hjk; exact Commute.refl _
    · exact layerLocalTwirl_pairwise_comm 4 0 (Finset.mem_univ j) (Finset.mem_univ k) hjk
  have hcomm_o : ∀ j k : Fin (p + 1), Commute (Po j) (Po k) := fun j k => by
    by_cases hjk : j = k
    · subst hjk; exact Commute.refl _
    · exact layerLocalTwirl_pairwise_comm 4 1 (Finset.mem_univ j) (Finset.mem_univ k) hjk
  have hcomm_eo : ∀ j k : Fin (p + 1), k ≠ j → k ≠ j - 1 → Commute (Pe j) (Po k) := by
    intro j k hkj hkjm1
    rw [hPe_eq j, hPo_eq k]
    have hjv0 : (layerSite p 0 (j, 0)).val = 2 * j.val := by simp [layerSite, finProdFinEquiv]
    have hkv0 : (layerSite p 1 (k, 0)).val = 2 * k.val + 1 := by
      rw [h1_val k]; simp [finProdFinEquiv]; omega
    have h0 : layerSite p 0 (j, 0) ≠ layerSite p 1 (k, 0) := by
      intro h; have hv := congrArg Fin.val h; omega
    have h1 : layerSite p 0 (j, 0) + 1 ≠ layerSite p 1 (k, 0) := by
      intro h; have hv := congrArg Fin.val h
      have hjv1 : (layerSite p 0 (j, 0) + 1).val = 2 * j.val + 1 := by
        rw [← layerSite_zero_pair j]; simp [layerSite, finProdFinEquiv]; omega
      exact hkj (Fin.ext (by omega))
    have h2 : layerSite p 1 (k, 0) + 1 ≠ layerSite p 0 (j, 0) := by
      intro h; have hv := congrArg Fin.val h
      have hkv1 : (layerSite p 1 (k, 0) + 1).val = (2 * k.val + 2) % siteCount p := by
        rw [Fin.val_add, hkv0, site_val_one]
      rw [hjv0, hkv1] at hv
      have hkj1 : k + 1 = j := by
        apply Fin.ext
        have ho : (1 : Fin (p + 1)).val = 1 := by
          change (1 : ℕ) % (p + 1) = 1; exact Nat.mod_eq_of_lt (by omega)
        rw [Fin.val_add, ho]
        have hklt := k.isLt; have hjlt := j.isLt
        by_cases hlt : k.val + 1 < p + 1
        · rw [Nat.mod_eq_of_lt hlt]
          have h2lt : 2 * k.val + 2 < siteCount p := by unfold siteCount; omega
          rw [Nat.mod_eq_of_lt h2lt] at hv; omega
        · have hkmax : k.val = p := by omega
          have hmod1 : (k.val + 1) % (p + 1) = 0 := by rw [hkmax, Nat.mod_self]
          have hmod2 : (2 * k.val + 2) % siteCount p = 0 := by
            have : 2 * k.val + 2 = siteCount p := by unfold siteCount; omega
            rw [this, Nat.mod_self]
          rw [hmod1]; rw [hmod2] at hv; omega
      exact hkjm1 (eq_sub_of_add_eq hkj1)
    exact ringProj_comm _ _ h0 h1 h2
  have hdet := detectability_lemma hp Pe Po
    (fun j => localTwirlOp_isOrthoProj 4 _ _ (layerSite_pair_ne p 0 j))
    (fun j => localTwirlOp_isOrthoProj 4 _ _ (layerSite_pair_ne p 1 j))
    hcomm_e hcomm_o hcomm_eo (γ := 1 / 16) (by norm_num) hgap_eo
  have hnum : (3 : ℝ) / (3 + 1 / 16) = 48 / 49 := by norm_num
  have hodd_even : ∀ x ∈ Kᗮ, ‖layerTwirlOp 4 1 (layerTwirlOp 4 0 x)‖ ^ 2 ≤ (48 / 49 : ℝ) * ‖x‖ ^ 2 := by
    intro x hx
    rw [← hker_eq] at hx
    have hd := hdet x hx
    rw [hnum, ← layerTwirlOp_eq_noncommProd 4 0, ← layerTwirlOp_eq_noncommProd 4 1] at hd
    exact hd
  refine ⟨hodd_even, ?_⟩
  -- Symmetry `P_even (P_odd x)` via 5-line adjoint trick!
  intro x hx
  set z := layerTwirlOp 4 0 (layerTwirlOp 4 1 x)
  have hPe_proj : IsOrthoProj (layerTwirlOp 4 (p := p) 0) := layerTwirlOp_isOrthoProj 4 0
  have hPo_proj : IsOrthoProj (layerTwirlOp 4 (p := p) 1) := layerTwirlOp_isOrthoProj 4 1
  -- Both `layerTwirlOp 4 0` and `layerTwirlOp 4 1` fix `K` (hence preserve `Kᗮ`)
  have hfixK : ∀ (par : ℕ) (y : MatEucl (Fin 4 → Basis p)), y ∈ K → layerTwirlOp 4 par y = y := by
    intro par y hy
    rw [layerTwirlOp_eq_noncommProd]
    dsimp only [K] at hy
    rw [← ring_kernel_eq_span_permOp hp] at hy
    rw [Submodule.mem_iInf] at hy
    have hfix_j : ∀ j : Fin (p + 1),
        localTwirlOp 4 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j) y = y := by
      intro j
      have hmod : layerSite p par (j, 0) = layerSite p (par % 2) (j, 0) ∧
          layerSite p par (j, 1) = layerSite p (par % 2) (j, 1) := by
        rw [layerSite_mod_two p par]; exact ⟨rfl, rfl⟩
      have hpair : layerSite p par (j, 1) = layerSite p par (j, 0) + 1 := by
        rw [hmod.1, hmod.2]
        rcases Nat.mod_two_eq_zero_or_one par with h0 | h1
        · rw [h0]; exact layerSite_zero_pair j
        · rw [h1]; exact layerSite_one_pair j
      have heq_op : localTwirlOp 4 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j) =
          ringProj (layerSite p par (j, 0)) := by
        apply LinearMap.ext; intro u
        have hu : u = matToEucl (matToEucl.symm u) := (matToEucl.apply_symm_apply u).symm
        rw [hu]; dsimp only [ringProj, localTwirlOp]
        rw [toEuclOp_apply, toEuclOp_apply]
        refine congrArg matToEucl ?_
        change localTwirl 4 (layerSite p par (j, 0)) (layerSite p par (j, 1)) _ =
          localTwirl 4 (layerSite p par (j, 0)) (layerSite p par (j, 0) + 1) _
        rw [hpair]
      rw [heq_op]
      exact (IsOrthoProj.mem_ker_sub_iff y).mp (hy _)
    have hprod_fix : ∀ S : Finset (Fin (p + 1)),
        (S.noncommProd (fun j => localTwirlOp 4 (layerSite p par (j, 0)) (layerSite p par (j, 1))
          (layerSite_pair_ne p par j)) ((layerLocalTwirl_pairwise_comm 4 par).mono (Finset.subset_univ S))) y = y := by
      intro S
      induction S using Finset.induction_on with
      | empty => simp
      | insert a S ha ih =>
        rw [Finset.noncommProd_insert_of_notMem S a _ _ ha, Module.End.mul_apply, ih, hfix_j a]
    exact hprod_fix Finset.univ
  have hzK : z ∈ Kᗮ := by
    rw [Submodule.mem_orthogonal]
    intro y hy
    calc inner ℂ y (layerTwirlOp 4 0 (layerTwirlOp 4 1 x))
        = inner ℂ (layerTwirlOp 4 0 y) (layerTwirlOp 4 1 x) := (hPe_proj.symm y _).symm
      _ = inner ℂ y (layerTwirlOp 4 1 x) := by rw [hfixK 0 y hy]
      _ = inner ℂ (layerTwirlOp 4 1 y) x := (hPo_proj.symm y x).symm
      _ = inner ℂ y x := by rw [hfixK 1 y hy]
      _ = 0 := (Submodule.mem_orthogonal K x).mp hx y hy
  have hz_norm : ‖z‖ ^ 2 ≤ ‖layerTwirlOp 4 1 (layerTwirlOp 4 0 z)‖ * ‖x‖ := by
    have hinner : (inner ℂ z z).re = (inner ℂ (layerTwirlOp 4 1 (layerTwirlOp 4 0 z)) x).re := by
      congr 1
      calc inner ℂ z z = inner ℂ z (layerTwirlOp 4 0 (layerTwirlOp 4 1 x)) := rfl
        _ = inner ℂ (layerTwirlOp 4 0 z) (layerTwirlOp 4 1 x) := (hPe_proj.symm z _).symm
        _ = inner ℂ (layerTwirlOp 4 1 (layerTwirlOp 4 0 z)) x := (hPo_proj.symm _ x).symm
    have hsq : (inner ℂ z z).re = ‖z‖ ^ 2 := by
      rw [inner_self_eq_norm_sq_to_K]; simp [sq]
    rw [← hsq, hinner]
    exact le_trans (Complex.re_le_norm _) (norm_inner_le_norm _ _)
  have hbz := hodd_even z hzK
  by_cases hz0 : ‖z‖ = 0
  · rw [hz0]; simp
  · have hzpos : 0 < ‖z‖ := lt_of_le_of_ne (norm_nonneg z) (Ne.symm hz0)
    have hsq2 : ‖z‖ ^ 4 ≤ ‖layerTwirlOp 4 1 (layerTwirlOp 4 0 z)‖ ^ 2 * ‖x‖ ^ 2 := by
      have h1 := pow_le_pow_left₀ (sq_nonneg ‖z‖) hz_norm 2
      have h2 : (‖z‖ ^ 2) ^ 2 = ‖z‖ ^ 4 := by ring
      have h3 : (‖layerTwirlOp 4 1 (layerTwirlOp 4 0 z)‖ * ‖x‖) ^ 2 =
          ‖layerTwirlOp 4 1 (layerTwirlOp 4 0 z)‖ ^ 2 * ‖x‖ ^ 2 := by ring
      linarith
    have h4 : ‖z‖ ^ 2 * ‖z‖ ^ 2 ≤ ‖z‖ ^ 2 * ((48 / 49 : ℝ) * ‖x‖ ^ 2) := by
      have hmul := mul_le_mul_of_nonneg_right hbz (sq_nonneg ‖x‖)
      nlinarith
    nlinarith [sq_pos_of_pos hzpos]

/-- Iterated `d`-layer brickwork `t`-copy twirl starting at parity `par0`:
`layerTwirl (par0 + d - 1) ∘ ⋯ ∘ layerTwirl (par0 + 1) ∘ layerTwirl par0`. -/
def brickworkTwirl (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ℕ → Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ →
      Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ
  | 0, X => X
  | d + 1, X => layerTwirl t (par0 + d) (brickworkTwirl t par0 d X)

lemma layerTwirl_sub (t : ℕ) {p : ℕ} (par : ℕ)
    (X Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    layerTwirl t par (X - Y) = layerTwirl t par X - layerTwirl t par Y :=
  map_sub (layerTwirlLin t par) X Y

lemma layerTwirl_add (t : ℕ) {p : ℕ} (par : ℕ)
    (X Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    layerTwirl t par (X + Y) = layerTwirl t par X + layerTwirl t par Y :=
  map_add (layerTwirlLin t par) X Y

lemma layerTwirl_smul (t : ℕ) {p : ℕ} (par : ℕ) (c : ℂ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    layerTwirl t par (c • X) = c • layerTwirl t par X :=
  map_smul (layerTwirlLin t par) c X

lemma layerOperator_mem_unitaryGroup {p : ℕ} (par : ℕ) (gates : Fin (p + 1) → Gate) :
    layerOperator (p := p) par gates ∈ Matrix.unitaryGroup (Basis p) ℂ := by
  -- Use `layerSubOp_univ` and `layerSubOp_insert`!
  have hsub : ∀ S : Finset (Fin (p + 1)), layerSubOp par S gates ∈ Matrix.unitaryGroup (Basis p) ℂ := by
    intro S
    induction S using Finset.induction_on with
    | empty => rw [layerSubOp_empty]; exact one_mem _
    | insert a S ha ih =>
      rw [layerSubOp_insert par a S ha]
      have hgate : embedGate (layerSite p par (a, 0)) (layerSite p par (a, 1)) (gates a).val ∈
          Matrix.unitaryGroup (Basis p) ℂ := by
        rw [embedGate_eq_liftMat _ _ (layerSite_pair_ne p par a), Matrix.mem_unitaryGroup_iff',
          Matrix.star_eq_conjTranspose, liftMat_conjTranspose, ← liftMat_mul]
        have hg : (gates a).valᴴ * (gates a).val = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp (gates a).2
        rw [hg, liftMat_one]
      exact mul_mem hgate ih
  rw [← layerSubOp_univ]
  exact hsub Finset.univ

lemma layerTwirl_twirl (t : ℕ) {p : ℕ} (par : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    layerTwirl t par (twirl t (Basis p) X) = twirl t (Basis p) X := by
  ext x y
  dsimp only [layerTwirl]
  have hconst : ∀ gates : Fin (p + 1) → Gate,
      ((tensorPow t (layerOperator (p := p) par gates))ᴴ * twirl t (Basis p) X *
        tensorPow t (layerOperator (p := p) par gates)) x y = twirl t (Basis p) X x y := by
    intro gates
    let V : UnitaryGroup (Basis p) := ⟨layerOperator (p := p) par gates, layerOperator_mem_unitaryGroup par gates⟩
    have hcomm := twirl_comm_tensorPow t X V
    have hV : V.valᴴ * V.val = 1 := by
      simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp V.2
    have hm : (tensorPow t V.val)ᴴ * twirl t (Basis p) X * tensorPow t V.val = twirl t (Basis p) X := by
      rw [Matrix.mul_assoc, hcomm, ← Matrix.mul_assoc, tensorPow_conjTranspose,
        ← tensorPow_mul, hV, tensorPow_one, Matrix.one_mul]
    exact congrFun (congrFun hm x) y
  rw [integral_congr_ae (Filter.Eventually.of_forall hconst), integral_const]
  simp

lemma brickworkTwirl_twirl (t : ℕ) {p : ℕ} (par0 d : ℕ)
    (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    brickworkTwirl t par0 d (twirl t (Basis p) X) = twirl t (Basis p) X := by
  induction d with
  | zero => rfl
  | succ d ih => simp only [brickworkTwirl, ih, layerTwirl_twirl]

lemma brickworkTwirl_sub (t : ℕ) {p : ℕ} (par0 d : ℕ)
    (X Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    brickworkTwirl t par0 d (X - Y) = brickworkTwirl t par0 d X - brickworkTwirl t par0 d Y := by
  induction d with
  | zero => rfl
  | succ d ih => simp only [brickworkTwirl, ih, layerTwirl_sub]

lemma hsInner_sub_right {I : Type*} [Fintype I] (A B C : Matrix I I ℂ) :
    hsInner A (B - C) = hsInner A B - hsInner A C := by
  simp [hsInner, Matrix.mul_sub, Matrix.trace_sub]

/-- **Main 4-Copy Brickwork Contraction Theorem**:
For `p ≥ 2` (`n ≥ 6`), any starting parity `par0`, any depth `d`, and any 4-copy operator `X`,
`‖brickworkTwirl 4 par0 d X - twirl 4 (Basis p) X‖_HS ≤ (√(48/49))^(d/2) ‖X - twirl 4 (Basis p) X‖_HS`. -/
theorem brickwork_contraction_four {p : ℕ} (hp : 2 ≤ p) (par0 d : ℕ)
    (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    ‖matToEucl (brickworkTwirl 4 par0 d X - twirl 4 (Basis p) X)‖ ≤
      (Real.sqrt (48 / 49 : ℝ)) ^ (d / 2) * ‖matToEucl (X - twirl 4 (Basis p) X)‖ := by
  let K := Submodule.span ℂ (Set.range fun a : Equiv.Perm (Fin 4) => matToEucl (permOp (Basis p) a))
  have htwo := brickwork_two_layer_contraction hp
  have h_orth : matToEucl (X - twirl 4 (Basis p) X) ∈ Kᗮ := by
    rw [Submodule.mem_orthogonal]
    intro y hy
    refine Submodule.span_induction (p := fun z _ => inner ℂ z (matToEucl (X - twirl 4 (Basis p) X)) = 0)
      ?_ ?_ ?_ ?_ hy
    · rintro _ ⟨a, rfl⟩
      rw [inner_matToEucl, hsInner_sub_right, ← hsInner_twirl_self_adjoint, twirl_permOp, sub_self]
    · simp
    · intro u v _ _ h1 h2; rw [inner_add_left, h1, h2, add_zero]
    · intro c u _ hu; rw [inner_smul_left, hu, mul_zero]
  -- Layer twirls preserve `Kᗮ`
  have hlayer_pres : ∀ (par : ℕ) (Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      matToEucl Z ∈ Kᗮ → matToEucl (layerTwirl 4 par Z) ∈ Kᗮ := by
    intro par Z hZ
    have hproj : IsOrthoProj (layerTwirlOp 4 (p := p) par) := layerTwirlOp_isOrthoProj 4 par
    have hfix : ∀ a : Equiv.Perm (Fin 4), layerTwirl 4 par (permOp (Basis p) a) = permOp (Basis p) a := by
      intro a
      have h1 := layerTwirl_twirl 4 par (permOp (Basis p) a)
      rwa [twirl_permOp] at h1
    rw [Submodule.mem_orthogonal]
    intro y hy
    refine Submodule.span_induction (p := fun z _ => inner ℂ z (matToEucl (layerTwirl 4 par Z)) = 0)
      ?_ ?_ ?_ ?_ hy
    · rintro _ ⟨a, rfl⟩
      change inner ℂ (matToEucl (permOp (Basis p) a)) (layerTwirlOp 4 par (matToEucl Z)) = 0
      rw [← hproj.symm]
      change inner ℂ (matToEucl (layerTwirl 4 par (permOp (Basis p) a))) (matToEucl Z) = 0
      rw [hfix a]
      exact (Submodule.mem_orthogonal K _).mp hZ _ (Submodule.subset_span ⟨a, rfl⟩)
    · simp
    · intro u v _ _ h1 h2; rw [inner_add_left, h1, h2, add_zero]
    · intro c u _ hu; rw [inner_smul_left, hu, mul_zero]
  have hbw_pres : ∀ (k : ℕ) (Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      matToEucl Z ∈ Kᗮ → matToEucl (brickworkTwirl 4 par0 k Z) ∈ Kᗮ := by
    intro k Z hZ
    induction k with
    | zero => exact hZ
    | succ k ih => exact hlayer_pres (par0 + k) _ ih
  -- Step-2 contraction for any `Z ∈ Kᗮ` and any parity `par`
  have hstep2 : ∀ (par : ℕ) (Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      matToEucl Z ∈ Kᗮ →
      ‖matToEucl (layerTwirl 4 (par + 1) (layerTwirl 4 par Z))‖ ≤
        Real.sqrt (48 / 49 : ℝ) * ‖matToEucl Z‖ := by
    intro par Z hZ
    have hsq : ‖matToEucl (layerTwirl 4 (par + 1) (layerTwirl 4 par Z))‖ ^ 2 ≤
        (48 / 49 : ℝ) * ‖matToEucl Z‖ ^ 2 := by
      rw [layerTwirl_mod_two 4 (par + 1), layerTwirl_mod_two 4 par]
      rcases Nat.mod_two_eq_zero_or_one par with h0 | h1
      · have h1' : (par + 1) % 2 = 1 := by omega
        rw [h0, h1']
        exact htwo.1 (matToEucl Z) hZ
      · have h0' : (par + 1) % 2 = 0 := by omega
        rw [h1, h0']
        exact htwo.2 (matToEucl Z) hZ
    have hsq' : ‖matToEucl (layerTwirl 4 (par + 1) (layerTwirl 4 par Z))‖ ^ 2 ≤
        (Real.sqrt (48 / 49 : ℝ) * ‖matToEucl Z‖) ^ 2 := by
      rw [mul_pow, Real.sq_sqrt (by norm_num)]; exact hsq
    rw [← Real.sqrt_sq (norm_nonneg _),
      ← Real.sqrt_sq (mul_nonneg (Real.sqrt_nonneg (48 / 49 : ℝ)) (norm_nonneg (matToEucl Z)))]
    exact Real.sqrt_le_sqrt hsq'
  -- Strong induction on `d` for `Y = X - twirl 4 (Basis p) X ∈ Kᗮ`
  have hmain : ∀ k : ℕ, ∀ Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
      matToEucl Y ∈ Kᗮ →
      ‖matToEucl (brickworkTwirl 4 par0 k Y)‖ ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ (k / 2) * ‖matToEucl Y‖ := by
    intro k
    induction k using Nat.strong_induction_on with
    | h k ih =>
      intro Y hY
      match k with
      | 0 => simp [brickworkTwirl]
      | 1 =>
        simp only [brickworkTwirl, Nat.reduceDiv, pow_zero, one_mul]
        exact (layerTwirlOp_isOrthoProj 4 (p := p) (par0 + 0)).norm_le (matToEucl Y)
      | k + 2 =>
        have hdiv : (k + 2) / 2 = k / 2 + 1 := by omega
        rw [hdiv, pow_succ', mul_assoc]
        dsimp only [brickworkTwirl]
        have hpar : par0 + (k + 1) = (par0 + k) + 1 := by omega
        rw [hpar]
        calc ‖matToEucl (layerTwirl 4 (par0 + k + 1) (layerTwirl 4 (par0 + k) (brickworkTwirl 4 par0 k Y)))‖
            ≤ Real.sqrt (48 / 49 : ℝ) * ‖matToEucl (brickworkTwirl 4 par0 k Y)‖ :=
              hstep2 (par0 + k) _ (hbw_pres k Y hY)
          _ ≤ Real.sqrt (48 / 49 : ℝ) * ((Real.sqrt (48 / 49 : ℝ)) ^ (k / 2) * ‖matToEucl Y‖) :=
              mul_le_mul_of_nonneg_left (ih k (by omega) Y hY) (Real.sqrt_nonneg _)
  have hdiff : brickworkTwirl 4 par0 d X - twirl 4 (Basis p) X =
      brickworkTwirl 4 par0 d (X - twirl 4 (Basis p) X) := by
    rw [brickworkTwirl_sub, brickworkTwirl_twirl]
  rw [hdiff]
  exact hmain d _ h_orth

end RingSpectralGap

end

end NoisyBrickwork
end Mod_Sec3d_RingGap

section Mod_Sec4a_PauliCircuit
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 4A: Pauli Algebra and Subcircuit Integral Formulas -/

section PauliAlgebra

lemma pauliMat_zero : pauliMat 0 = 1 := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [pauliMat]

lemma pauliMat_conjTranspose (a : Fin 4) : (pauliMat a)ᴴ = pauliMat a := by
  fin_cases a <;> (ext i j; fin_cases i <;> fin_cases j <;> simp [pauliMat, Matrix.conjTranspose_apply])

lemma pauliMat_mul_self (a : Fin 4) : pauliMat a * pauliMat a = 1 := by
  fin_cases a <;> (ext i j; fin_cases i <;> fin_cases j <;> simp [pauliMat, Matrix.mul_apply, Fin.sum_univ_two])

lemma pauliMat_mem_unitaryGroup (a : Fin 4) : pauliMat a ∈ Matrix.unitaryGroup Bit ℂ := by
  rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, pauliMat_conjTranspose, pauliMat_mul_self]

lemma pauliMat_trace (a : Fin 4) : Matrix.trace (pauliMat a) = if a = 0 then 2 else 0 := by
  fin_cases a <;> (simp [pauliMat, Matrix.trace, Matrix.diag, Fin.sum_univ_two]; try norm_num)

lemma pauliMat_hsInner (a b : Fin 4) : hsInner (pauliMat a) (pauliMat b) = if a = b then 2 else 0 := by
  fin_cases a <;> fin_cases b <;>
    simp [hsInner, pauliMat, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Fin.sum_univ_two] <;> norm_num

lemma pauliMat_completeness (x y u v : Bit) :
    (∑ a : Fin 4, pauliMat a x u * pauliMat a y v) = if x = v ∧ y = u then 2 else 0 := by
  fin_cases x <;> fin_cases y <;> fin_cases u <;> fin_cases v <;>
    simp [pauliMat, Fin.sum_univ_four] <;> norm_num

/-- Two-qubit Pauli matrix `pauliMat a ⊗ pauliMat b`. -/
def pauli2 (a b : Fin 4) : GateMatrix :=
  fun x y => pauliMat a x.1 y.1 * pauliMat b x.2 y.2

lemma pauli2_zero : pauli2 0 0 = 1 := by
  ext ⟨x₁, x₂⟩ ⟨y₁, y₂⟩
  simp only [pauli2, pauliMat_zero, Matrix.one_apply, Prod.mk.injEq]
  by_cases h1 : x₁ = y₁ <;> by_cases h2 : x₂ = y₂ <;> simp [h1, h2]

lemma pauli2_conjTranspose (a b : Fin 4) : (pauli2 a b)ᴴ = pauli2 a b := by
  ext x y
  simp only [Matrix.conjTranspose_apply, pauli2, star_mul']
  have h1 := congrFun (congrFun (pauliMat_conjTranspose a) x.1) y.1
  have h2 := congrFun (congrFun (pauliMat_conjTranspose b) x.2) y.2
  simp only [Matrix.conjTranspose_apply] at h1 h2
  rw [h1, h2]

lemma pauli2_mul_self (a b : Fin 4) : pauli2 a b * pauli2 a b = 1 := by
  ext ⟨x₁, x₂⟩ ⟨y₁, y₂⟩
  simp only [Matrix.mul_apply, Fintype.sum_prod_type, pauli2, Matrix.one_apply, Prod.mk.injEq]
  have hsep : (∑ z₁ : Bit, ∑ z₂ : Bit,
      pauliMat a x₁ z₁ * pauliMat b x₂ z₂ * (pauliMat a z₁ y₁ * pauliMat b z₂ y₂)) =
      (∑ z₁ : Bit, pauliMat a x₁ z₁ * pauliMat a z₁ y₁) *
      (∑ z₂ : Bit, pauliMat b x₂ z₂ * pauliMat b z₂ y₂) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun z₁ _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z₂ _ => by ring
  rw [hsep]
  have h1 := congrFun (congrFun (pauliMat_mul_self a) x₁) y₁
  have h2 := congrFun (congrFun (pauliMat_mul_self b) x₂) y₂
  simp only [Matrix.mul_apply, Matrix.one_apply] at h1 h2
  rw [h1, h2]
  by_cases hx1 : x₁ = y₁ <;> by_cases hx2 : x₂ = y₂ <;> simp [hx1, hx2]

lemma pauli2_trace (a b : Fin 4) :
    Matrix.trace (pauli2 a b) = if a = 0 ∧ b = 0 then 4 else 0 := by
  simp only [Matrix.trace, Matrix.diag, Fintype.sum_prod_type, pauli2]
  rw [← Finset.sum_mul_sum]
  have h1 : (∑ x : Bit, pauliMat a x x) = if a = 0 then 2 else 0 := pauliMat_trace a
  have h2 : (∑ x : Bit, pauliMat b x x) = if b = 0 then 2 else 0 := pauliMat_trace b
  rw [h1, h2]
  by_cases ha : a = 0 <;> by_cases hb : b = 0 <;> (simp [ha, hb]; try norm_num)

lemma pauli2_hsInner (a b a' b' : Fin 4) :
    hsInner (pauli2 a b) (pauli2 a' b') = if a = a' ∧ b = b' then 4 else 0 := by
  simp only [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
    Fintype.sum_prod_type, pauli2, star_mul']
  have hsep : (∑ y₁ : Bit, ∑ y₂ : Bit, ∑ x₁ : Bit, ∑ x₂ : Bit,
      star (pauliMat a x₁ y₁) * star (pauliMat b x₂ y₂) * (pauliMat a' x₁ y₁ * pauliMat b' x₂ y₂)) =
      (∑ y₁ : Bit, ∑ x₁ : Bit, star (pauliMat a x₁ y₁) * pauliMat a' x₁ y₁) *
      (∑ y₂ : Bit, ∑ x₂ : Bit, star (pauliMat b x₂ y₂) * pauliMat b' x₂ y₂) := by
    calc _ = ∑ y₁ : Bit, ∑ y₂ : Bit,
              (∑ x₁ : Bit, star (pauliMat a x₁ y₁) * pauliMat a' x₁ y₁) *
              (∑ x₂ : Bit, star (pauliMat b x₂ y₂) * pauliMat b' x₂ y₂) := by
            refine Finset.sum_congr rfl fun y₁ _ => Finset.sum_congr rfl fun y₂ _ => ?_
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun x₁ _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun x₂ _ => by ring
      _ = _ := (Finset.sum_mul_sum _ _ _ _).symm
  rw [hsep]
  have h1 : (∑ y₁ : Bit, ∑ x₁ : Bit, star (pauliMat a x₁ y₁) * pauliMat a' x₁ y₁) =
      if a = a' then 2 else 0 := pauliMat_hsInner a a'
  have h2 : (∑ y₂ : Bit, ∑ x₂ : Bit, star (pauliMat b x₂ y₂) * pauliMat b' x₂ y₂) =
      if b = b' then 2 else 0 := pauliMat_hsInner b b'
  rw [h1, h2]
  by_cases ha : a = a' <;> by_cases hb : b = b' <;> (simp [ha, hb]; try norm_num)

lemma pauli2_completeness :
    (∑ a : Fin 4, ∑ b : Fin 4, tensorPow 2 (pauli2 a b)) =
      (4 : ℂ) • permOp (Bit × Bit) swap2 := by
  ext x y
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, tensorPow, Fin.prod_univ_two, pauli2,
    permOp]
  have hsep : (∑ a : Fin 4, ∑ b : Fin 4,
      pauliMat a (x 0).1 (y 0).1 * pauliMat b (x 0).2 (y 0).2 *
      (pauliMat a (x 1).1 (y 1).1 * pauliMat b (x 1).2 (y 1).2)) =
      (∑ a : Fin 4, pauliMat a (x 0).1 (y 0).1 * pauliMat a (x 1).1 (y 1).1) *
      (∑ b : Fin 4, pauliMat b (x 0).2 (y 0).2 * pauliMat b (x 1).2 (y 1).2) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => by ring
  rw [hsep, pauliMat_completeness, pauliMat_completeness]
  have hiff : ((fun k : Fin 2 => x (swap2 k)) = y) ↔
      (((x 0).1 = (y 1).1 ∧ (x 1).1 = (y 0).1) ∧ ((x 0).2 = (y 1).2 ∧ (x 1).2 = (y 0).2)) := by
    constructor
    · intro h
      have h0 := congrFun h 0
      have h1 := congrFun h 1
      have hs0 : swap2 0 = 1 := by decide
      have hs1 : swap2 1 = 0 := by decide
      rw [hs0] at h0; rw [hs1] at h1
      exact ⟨⟨congrArg Prod.fst h1, congrArg Prod.fst h0⟩,
        ⟨congrArg Prod.snd h1, congrArg Prod.snd h0⟩⟩
    · rintro ⟨⟨h1a, h1b⟩, ⟨h2a, h2b⟩⟩
      funext k; fin_cases k
      · have hs0 : swap2 0 = 1 := by decide
        change x (swap2 0) = y 0; rw [hs0]; exact Prod.ext h1b h2b
      · have hs1 : swap2 1 = 0 := by decide
        change x (swap2 1) = y 1; rw [hs1]; exact Prod.ext h1a h2a
  by_cases h1 : (x 0).1 = (y 1).1 ∧ (x 1).1 = (y 0).1
  · by_cases h2 : (x 0).2 = (y 1).2 ∧ (x 1).2 = (y 0).2
    · rw [ite_eq_left_iff.mpr fun hn => absurd h1 hn,
        ite_eq_left_iff.mpr fun hn => absurd h2 hn,
        ite_eq_left_iff.mpr fun hn => absurd (hiff.mpr ⟨h1, h2⟩) hn]
      norm_num
    · rw [ite_eq_left_iff.mpr fun hn => absurd h1 hn,
        ite_eq_right_iff.mpr fun hp => absurd hp h2,
        ite_eq_right_iff.mpr fun hp => absurd (hiff.mp hp).2 h2]
      norm_num
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h1,
      ite_eq_right_iff.mpr fun hp => absurd (hiff.mp hp).1 h1]
    norm_num

/-- Two-copy `U(4)` twirl of a pair of distinct 2-qubit Paulis vanishes! -/
lemma twirl2_pauli2_ne {a b a' b' : Fin 4} (hne : (a, b) ≠ (a', b')) :
    twirl 2 (Bit × Bit) (fun x y => pauli2 a b (x 0) (y 0) * pauli2 a' b' (x 1) (y 1)) = 0 := by
  have hD : 2 ≤ Fintype.card (Bit × Bit) := by decide
  let X : Matrix (Fin 2 → Bit × Bit) (Fin 2 → Bit × Bit) ℂ :=
    fun x y => pauli2 a b (x 0) (y 0) * pauli2 a' b' (x 1) (y 1)
  change twirl 2 (Bit × Bit) X = 0
  rw [twirl2_eq_weingarten hD]
  have h1 : hsInner (permOp (Bit × Bit) (1 : Equiv.Perm (Fin 2))) X = 0 := by
    rw [hsInner, permOp_conjTranspose, inv_one, permOp_one, Matrix.one_mul, Matrix.trace]
    simp only [Matrix.diag, X]
    let e : (Fin 2 → Bit × Bit) ≃ (Bit × Bit) × (Bit × Bit) :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by funext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hprod : ∀ p q : Bit × Bit,
        pauli2 a b (e.symm (p, q) 0) (e.symm (p, q) 0) *
        pauli2 a' b' (e.symm (p, q) 1) (e.symm (p, q) 1) = pauli2 a b p p * pauli2 a' b' q q :=
      fun _ _ => rfl
    simp_rw [hprod, ← Finset.mul_sum, ← Finset.sum_mul]
    have ht1 : (∑ p : Bit × Bit, pauli2 a b p p) = if a = 0 ∧ b = 0 then 4 else 0 := pauli2_trace a b
    have ht2 : (∑ q : Bit × Bit, pauli2 a' b' q q) = if a' = 0 ∧ b' = 0 then 4 else 0 := pauli2_trace a' b'
    rw [ht1, ht2]
    by_cases h0 : a = 0 ∧ b = 0
    · have h0' : ¬ (a' = 0 ∧ b' = 0) := fun h => hne (Prod.ext (h0.1.trans h.1.symm) (h0.2.trans h.2.symm))
      simp [h0, h0']
    · simp [h0]
  have h2 : hsInner (permOp (Bit × Bit) swap2) X = 0 := by
    rw [hsInner, permOp_conjTranspose, swap2_inv, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply]
    dsimp only [permOp, X]
    let e : (Fin 2 → Bit × Bit) ≃ (Bit × Bit) × (Bit × Bit) :=
      { toFun := fun f => (f 0, f 1)
        invFun := fun p k => if k = 0 then p.1 else p.2
        left_inv := fun f => by funext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    have hinner : ∀ u : Fin 2 → Bit × Bit,
        (∑ v : Fin 2 → Bit × Bit,
          (if (fun k => u (swap2 k)) = v then (1 : ℂ) else 0) *
            (pauli2 a b (v 0) (u 0) * pauli2 a' b' (v 1) (u 1))) =
        pauli2 a b (u 1) (u 0) * pauli2 a' b' (u 0) (u 1) := by
      intro u
      rw [Finset.sum_eq_single (fun k => u (swap2 k))]
      · have hs0 : swap2 0 = 1 := by decide
        have hs1 : swap2 1 = 0 := by decide
        simp [hs0, hs1]
      · intro v _ hv; simp [hv.symm]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [Finset.sum_congr rfl fun u _ => hinner u]
    rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
    have hprod : ∀ p q : Bit × Bit,
        pauli2 a b (e.symm (p, q) 1) (e.symm (p, q) 0) *
        pauli2 a' b' (e.symm (p, q) 0) (e.symm (p, q) 1) = pauli2 a b q p * pauli2 a' b' p q :=
      fun _ _ => rfl
    simp_rw [hprod]
    have htr : (∑ p : Bit × Bit, ∑ q : Bit × Bit, pauli2 a b q p * pauli2 a' b' p q) =
        hsInner (pauli2 a b) (pauli2 a' b') := by
      rw [hsInner, pauli2_conjTranspose, Matrix.trace]
      simp only [Matrix.diag, Matrix.mul_apply]
      rw [Finset.sum_comm]
    rw [htr, pauli2_hsInner]
    have hne' : ¬ (a = a' ∧ b = b') := fun h => hne (Prod.ext h.1 h.2)
    simp [hne']
  change ((_ * hsInner (permOp (Bit × Bit) 1) X - hsInner (permOp (Bit × Bit) swap2) X) / _) • _ +
    ((_ * hsInner (permOp (Bit × Bit) swap2) X - hsInner (permOp (Bit × Bit) 1) X) / _) • _ = 0
  rw [h1, h2]; simp

/-- Exact 2-copy `U(4)` twirl of a non-identity 2-qubit Pauli `σ ⊗ σ` equals the uniform average
over all 15 non-identity 2-qubit Paulis `τ ⊗ τ`! -/
lemma twirl2_pauli2_eq_avg {a b : Fin 4} (hne : (a, b) ≠ (0, 0)) :
    twirl 2 (Bit × Bit) (tensorPow 2 (pauli2 a b)) =
      (1 / 15 : ℂ) • ∑ q : Fin 4 × Fin 4, if q = (0, 0) then 0 else tensorPow 2 (pauli2 q.1 q.2) := by
  have hD : 2 ≤ Fintype.card (Bit × Bit) := by decide
  have htr : Matrix.trace (pauli2 a b) = 0 := by
    rw [pauli2_trace]; have h : ¬ (a = 0 ∧ b = 0) := fun h => hne (Prod.ext h.1 h.2); simp [h]
  rw [twirl2_traceless_herm_unitary hD (pauli2 a b) htr (pauli2_mul_self a b)]
  have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
  rw [hcard]
  have hsum : (∑ q : Fin 4 × Fin 4, if q = (0, 0) then 0 else tensorPow 2 (pauli2 q.1 q.2)) =
      (4 : ℂ) • permOp (Bit × Bit) swap2 - permOp (Bit × Bit) 1 := by
    have hall : (∑ q : Fin 4 × Fin 4, tensorPow 2 (pauli2 q.1 q.2)) =
        (4 : ℂ) • permOp (Bit × Bit) swap2 := by
      rw [Fintype.sum_prod_type]; exact pauli2_completeness
    have hsplit := Finset.add_sum_erase Finset.univ
      (fun q : Fin 4 × Fin 4 => tensorPow 2 (pauli2 q.1 q.2)) (Finset.mem_univ ((0 : Fin 4), (0 : Fin 4)))
    have herase : (∑ q : Fin 4 × Fin 4, if q = (0, 0) then 0 else tensorPow 2 (pauli2 q.1 q.2)) =
        ∑ q ∈ Finset.univ.erase ((0 : Fin 4), (0 : Fin 4)), tensorPow 2 (pauli2 q.1 q.2) := by
      rw [← Finset.add_sum_erase Finset.univ
        (fun q : Fin 4 × Fin 4 => if q = (0, 0) then (0 : Matrix (Fin 2 → Bit × Bit) (Fin 2 → Bit × Bit) ℂ)
          else tensorPow 2 (pauli2 q.1 q.2)) (Finset.mem_univ ((0 : Fin 4), (0 : Fin 4)))]
      simp only [↓reduceIte, zero_add]
      refine Finset.sum_congr rfl fun q hq => by simp [(Finset.mem_erase.mp hq).1]
    rw [herase]
    have h00 : tensorPow 2 (pauli2 0 0) = permOp (Bit × Bit) 1 := by
      rw [pauli2_zero, tensorPow_one, permOp_one]
    rw [h00] at hsplit
    rw [← hall, ← hsplit]; abel
  rw [hsum, smul_sub, smul_smul]
  ext x y
  simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
  ring

/-! ### Register Pauli Strings -/

lemma pauliString_zero {p : ℕ} : pauliString (fun _ : Site p => (0 : Fin 4)) = 1 := by
  ext x y
  simp only [pauliString, pauliMat_zero, Matrix.one_apply]
  by_cases h : x = y
  · subst h
    rw [ite_eq_left_iff.mpr fun hn => absurd rfl hn]
    exact Finset.prod_eq_one fun s _ => by simp
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, x s ≠ y s := by
      by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀])

lemma pauliString_conjTranspose {p : ℕ} (P : Site p → Fin 4) : (pauliString P)ᴴ = pauliString P := by
  ext x y
  simp only [Matrix.conjTranspose_apply, pauliString, Complex.star_def, map_prod]
  refine Finset.prod_congr rfl fun s _ => ?_
  have h := congrFun (congrFun (pauliMat_conjTranspose (P s)) (x s)) (y s)
  simpa [Matrix.conjTranspose_apply, Complex.star_def] using h

lemma pauliString_mul_self {p : ℕ} (P : Site p → Fin 4) : pauliString P * pauliString P = 1 := by
  ext x y
  simp only [Matrix.mul_apply, pauliString, Matrix.one_apply]
  have hprod : (∑ z : Basis p, (∏ s : Site p, pauliMat (P s) (x s) (z s)) *
      (∏ s : Site p, pauliMat (P s) (z s) (y s))) =
      ∏ s : Site p, ∑ b : Bit, pauliMat (P s) (x s) b * pauliMat (P s) b (y s) := by
    simp_rw [← Finset.prod_mul_distrib]
    exact (Fintype.prod_sum (fun s b => pauliMat (P s) (x s) b * pauliMat (P s) b (y s))).symm
  rw [hprod]
  have hsite : ∀ s : Site p, (∑ b : Bit, pauliMat (P s) (x s) b * pauliMat (P s) b (y s)) =
      if x s = y s then 1 else 0 := by
    intro s
    have h := congrFun (congrFun (pauliMat_mul_self (P s)) (x s)) (y s)
    simpa [Matrix.mul_apply, Matrix.one_apply] using h
  simp_rw [hsite]
  by_cases h : x = y
  · subst h
    rw [ite_eq_left_iff.mpr fun hn => absurd rfl hn]
    exact Finset.prod_eq_one fun s _ => by simp
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, x s ≠ y s := by
      by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀])

lemma pauliString_mem_unitaryGroup {p : ℕ} (P : Site p → Fin 4) :
    pauliString P ∈ Matrix.unitaryGroup (Basis p) ℂ := by
  rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, pauliString_conjTranspose,
    pauliString_mul_self]

lemma pauliString_trace {p : ℕ} (P : Site p → Fin 4) :
    Matrix.trace (pauliString P) = if P = 0 then (2 : ℂ) ^ siteCount p else 0 := by
  simp only [Matrix.trace, Matrix.diag, pauliString]
  rw [← Fintype.prod_sum (fun s b => pauliMat (P s) b b)]
  have hsite : ∀ s : Site p, (∑ b : Bit, pauliMat (P s) b b) = if P s = 0 then 2 else 0 :=
    fun s => pauliMat_trace (P s)
  simp_rw [hsite]
  by_cases h : P = 0
  · subst h
    simp only [Pi.zero_apply, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, P s ≠ 0 := by
      by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀])

lemma pauliString_hsInner {p : ℕ} (P Q : Site p → Fin 4) :
    hsInner (pauliString P) (pauliString Q) = if P = Q then (2 : ℂ) ^ siteCount p else 0 := by
  simp only [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
    pauliString, Complex.star_def, map_prod]
  have hprod : (∑ y : Basis p, ∑ x : Basis p,
      (∏ s : Site p, starRingEnd ℂ (pauliMat (P s) (x s) (y s))) *
      (∏ s : Site p, pauliMat (Q s) (x s) (y s))) =
      ∏ s : Site p, ∑ b : Bit, ∑ a : Bit,
        star (pauliMat (P s) a b) * pauliMat (Q s) a b := by
    have h1 : ∀ y : Basis p, (∑ x : Basis p,
        (∏ s : Site p, starRingEnd ℂ (pauliMat (P s) (x s) (y s))) *
        (∏ s : Site p, pauliMat (Q s) (x s) (y s))) =
        ∏ s : Site p, ∑ a : Bit, star (pauliMat (P s) a (y s)) * pauliMat (Q s) a (y s) := by
      intro y
      simp_rw [← Finset.prod_mul_distrib, ← Complex.star_def]
      exact (Fintype.prod_sum (fun s a => star (pauliMat (P s) a (y s)) * pauliMat (Q s) a (y s))).symm
    simp_rw [h1]
    exact (Fintype.prod_sum (fun s b => ∑ a : Bit, star (pauliMat (P s) a b) * pauliMat (Q s) a b)).symm
  rw [hprod]
  have hsite : ∀ s : Site p, (∑ b : Bit, ∑ a : Bit, star (pauliMat (P s) a b) * pauliMat (Q s) a b) =
      if P s = Q s then 2 else 0 := fun s => pauliMat_hsInner (P s) (Q s)
  simp_rw [hsite]
  by_cases h : P = Q
  · subst h
    simp only [↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, P s ≠ Q s := by
      by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀])

/-- Exact Pauli basis expansion of any register matrix `B`. -/
lemma pauliString_expand {p : ℕ} (B : RegisterMatrix p) :
    B = ∑ P : Site p → Fin 4,
      (hsInner (pauliString P) B / (2 : ℂ) ^ siteCount p) • pauliString P := by
  ext x y
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, hsInner, Matrix.trace, Matrix.diag,
    Matrix.mul_apply, Matrix.conjTranspose_apply]
  have hpow_ne : ((2 : ℂ) ^ siteCount p) ≠ 0 := pow_ne_zero _ (by norm_num)
  have hnum : (∑ P : Site p → Fin 4,
      (∑ v : Basis p, ∑ u : Basis p, star (pauliString P u v) * B u v) * pauliString P x y) =
      (2 : ℂ) ^ siteCount p * B x y := by
    simp_rw [Finset.sum_mul]
    rw [Finset.sum_comm]
    have hinner : ∀ v : Basis p,
        (∑ P : Site p → Fin 4, ∑ u : Basis p, star (pauliString P u v) * B u v * pauliString P x y) =
        ∑ u : Basis p, B u v * ∑ P : Site p → Fin 4, pauliString P v u * pauliString P x y := by
      intro v
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun u _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun P _ => ?_
      have hh := congrFun (congrFun (pauliString_conjTranspose P) v) u
      simp only [Matrix.conjTranspose_apply] at hh
      rw [hh]; ring
    simp_rw [hinner]
    have hcomp : ∀ u v : Basis p, (∑ P : Site p → Fin 4, pauliString P v u * pauliString P x y) =
        if v = y ∧ x = u then (2 : ℂ) ^ siteCount p else 0 := by
      intro u v
      simp only [pauliString]
      simp_rw [← Finset.prod_mul_distrib]
      rw [← Fintype.prod_sum (fun s a => pauliMat a (v s) (u s) * pauliMat a (x s) (y s))]
      simp_rw [pauliMat_completeness]
      by_cases h : v = y ∧ x = u
      · rcases h with ⟨rfl, rfl⟩
        simp only [and_self, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
        have hex : ∃ s : Site p, ¬ (v s = y s ∧ x s = u s) := by
          by_contra hall; push Not at hall
          exact h ⟨funext fun s => (hall s).1, funext fun s => (hall s).2⟩
        rcases hex with ⟨s₀, hs₀⟩
        exact Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀])
    simp_rw [hcomp]
    rw [Finset.sum_eq_single y]
    · rw [Finset.sum_eq_single x]
      · simp [mul_comm]
      · intro u _ hu; simp [Ne.symm hu]
      · intro h; exact absurd (Finset.mem_univ x) h
    · intro v _ hv
      refine Finset.sum_eq_zero fun u _ => by simp [hv]
    · intro h; exact absurd (Finset.mem_univ y) h
  have hrew : (∑ P : Site p → Fin 4,
      (∑ v : Basis p, ∑ u : Basis p, star (pauliString P u v) * B u v) / (2 : ℂ) ^ siteCount p *
        pauliString P x y) =
      (∑ P : Site p → Fin 4,
        (∑ v : Basis p, ∑ u : Basis p, star (pauliString P u v) * B u v) * pauliString P x y) /
        (2 : ℂ) ^ siteCount p := by
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun P _ => by ring
  rw [hrew, hnum, mul_div_cancel_left₀ _ hpow_ne]

lemma pauliString_parseval {p : ℕ} (B : RegisterMatrix p) :
    (∑ P : Site p → Fin 4, ‖hsInner (pauliString P) B / (2 : ℂ) ^ siteCount p‖ ^ 2) =
      (hsInner B B).re / (2 : ℝ) ^ siteCount p := by
  have hexp := pauliString_expand B
  let c : (Site p → Fin 4) → ℂ := fun P => hsInner (pauliString P) B / (2 : ℂ) ^ siteCount p
  have hBB : hsInner B B = ∑ P : Site p → Fin 4, (star (c P) * c P) * (2 : ℂ) ^ siteCount p := by
    conv_lhs => rw [hexp]
    rw [hsInner_sum_right]
    refine Finset.sum_congr rfl fun P _ => ?_
    rw [hsInner_smul_right]
    have hleft : hsInner (∑ Q : Site p → Fin 4, c Q • pauliString Q) (pauliString P) =
        star (c P) * (2 : ℂ) ^ siteCount p := by
      rw [← hsInner_conj_symm, hsInner_sum_right]
      simp_rw [hsInner_smul_right, pauliString_hsInner]
      rw [Finset.sum_eq_single P]
      · simp [mul_comm]
      · intro Q _ hQ; simp [Ne.symm hQ]
      · intro h; exact absurd (Finset.mem_univ P) h
    rw [hleft]; ring
  have hre := congrArg Complex.re hBB
  rw [Complex.re_sum] at hre
  have hterm : ∀ P : Site p → Fin 4,
      ((star (c P) * c P) * (2 : ℂ) ^ siteCount p).re = ‖c P‖ ^ 2 * (2 : ℝ) ^ siteCount p := by
    intro P
    have hcc : star (c P) * c P = ((‖c P‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hpow : (2 : ℂ) ^ siteCount p = (((2 : ℝ) ^ siteCount p : ℝ) : ℂ) := by push_cast; rfl
    rw [hcc, hpow, ← Complex.ofReal_mul, Complex.ofReal_re]
  simp_rw [hterm, ← Finset.sum_mul] at hre
  have hpos : (0 : ℝ) < (2 : ℝ) ^ siteCount p := by positivity
  rw [hre, mul_div_cancel_right₀ _ (ne_of_gt hpos)]

/-! ### Subcircuit Operator & Brickwork Twirl Integral Formulas -/

/-- Unitary operator of a `d`-layer brickwork circuit starting at parity `par0`:
`L_{par0 + d - 1} ⋯ L_{par0 + 1} L_{par0}`. -/
def subCircuitOp {p : ℕ} (par0 : ℕ) : ∀ (d : ℕ), Circuit p d → RegisterMatrix p
  | 0, _ => 1
  | d + 1, U =>
      layerOperator (p := p) (par0 + d) (fun j => U (Fin.last d, j)) *
        subCircuitOp par0 d (fun ⟨t, j⟩ => U (t.castSucc, j))

lemma subCircuitOp_mem_unitaryGroup {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (U : Circuit p d), subCircuitOp par0 d U ∈ Matrix.unitaryGroup (Basis p) ℂ
  | 0, _ => one_mem _
  | d + 1, _ =>
      mul_mem (layerOperator_mem_unitaryGroup (par0 + d) _)
        (subCircuitOp_mem_unitaryGroup par0 d _)

lemma continuous_layerOperator {p : ℕ} (par : ℕ) :
    Continuous (fun gates : Fin (p + 1) → Gate => layerOperator (p := p) par gates) := by
  have h : (fun gates : Fin (p + 1) → Gate => layerOperator (p := p) par gates) =
      layerSubOp par Finset.univ := funext fun g => (layerSubOp_univ par g).symm
  rw [h]; exact continuous_layerSubOp par Finset.univ

lemma continuous_subCircuitOp {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ), Continuous (subCircuitOp (p := p) par0 d)
  | 0 => continuous_const
  | d + 1 => by
      have hlast : Continuous (fun U : Circuit p (d + 1) =>
          layerOperator (p := p) (par0 + d) (fun j => U (Fin.last d, j))) :=
        (continuous_layerOperator (par0 + d)).comp
          (continuous_pi fun j => continuous_apply (Fin.last d, j))
      have hinit : Continuous (fun U : Circuit p (d + 1) =>
          subCircuitOp par0 d (fun ⟨t, j⟩ => U (t.castSucc, j))) :=
        (continuous_subCircuitOp par0 d).comp
          (continuous_pi fun ⟨t, j⟩ => continuous_apply (t.castSucc, j))
      exact hlast.matrix_mul hinit

/-- Split `Circuit p (d + 1)` into `(last layer gates, first d layers circuit)` preserving `circuitLaw`. -/
def splitLastLayer {p d : ℕ} :
    Circuit p (d + 1) ≃ (Fin (p + 1) → Gate) × Circuit p d where
  toFun U := (fun j => U (Fin.last d, j), fun ⟨t, j⟩ => U (t.castSucc, j))
  invFun q tj :=
    if h : tj.1.val = d then q.1 tj.2
    else q.2 (⟨tj.1.val, by have := tj.1.isLt; omega⟩, tj.2)
  left_inv U := by
    funext ⟨t, j⟩
    by_cases h : t.val = d
    · have ht : t = Fin.last d := Fin.ext h
      simp [ht]
    · have hlt : t.val < d := by have := t.isLt; omega
      have ht : (⟨t.val, hlt⟩ : Fin d).castSucc = t := Fin.ext rfl
      simp [h, ht]
  right_inv q := by
    apply Prod.ext
    · funext j; simp
    · funext ⟨t, j⟩
      have hne : t.val ≠ d := ne_of_lt t.isLt
      simp [hne]

lemma continuous_splitLastLayer_symm {p d : ℕ} :
    Continuous (splitLastLayer (p := p) (d := d)).symm := by
  refine continuous_pi fun ⟨t, j⟩ => ?_
  change Continuous fun q : (Fin (p + 1) → Gate) × Circuit p d =>
    if h : t.val = d then q.1 j else q.2 (⟨t.val, by have := t.isLt; omega⟩, j)
  by_cases h : t.val = d
  · simp only [h, ↓reduceDIte]
    exact (continuous_apply j).comp continuous_fst
  · simp only [h, ↓reduceDIte]
    exact (continuous_apply ((⟨t.val, by have := t.isLt; omega⟩ : Fin d), j)).comp continuous_snd

lemma integral_circuitLaw_splitLast {p d : ℕ} {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (f : Circuit p (d + 1) → E) (hf : Continuous f) :
    (∫ U : Circuit p (d + 1), f U ∂(circuitLaw p (d + 1) : Measure (Circuit p (d + 1)))) =
      ∫ g : Fin (p + 1) → Gate,
        (∫ U₀ : Circuit p d, f (splitLastLayer.symm (g, U₀))
          ∂(circuitLaw p d : Measure (Circuit p d)))
        ∂(Measure.pi fun _ : Fin (p + 1) => (gateLaw : Measure Gate)) := by
  let μ_last : Measure (Fin (p + 1) → Gate) := Measure.pi fun _ => (gateLaw : Measure Gate)
  let μ_init : Measure (Circuit p d) := (circuitLaw p d : Measure (Circuit p d))
  have hmp : MeasurePreserving (splitLastLayer (p := p) (d := d)).symm
      (μ_last.prod μ_init) (circuitLaw p (d + 1) : Measure (Circuit p (d + 1))) := by
    have hmeas : Measurable (splitLastLayer (p := p) (d := d)).symm :=
      continuous_splitLastLayer_symm.measurable
    refine ⟨hmeas, ?_⟩
    symm
    refine Measure.pi_eq fun s hs => ?_
    rw [Measure.map_apply hmeas (MeasurableSet.univ_pi hs)]
    let s1 : Fin (p + 1) → Set Gate := fun j => s (Fin.last d, j)
    let s2 : (Fin d × Fin (p + 1)) → Set Gate := fun ⟨t, j⟩ => s (t.castSucc, j)
    have hpre : (splitLastLayer (p := p) (d := d)).symm ⁻¹' Set.univ.pi s =
        (Set.univ.pi s1) ×ˢ (Set.univ.pi s2) := by
      ext ⟨g, U₀⟩
      simp only [Set.mem_preimage, Set.mem_univ_pi, Set.mem_prod, s1, s2]
      constructor
      · intro h
        refine ⟨fun j => ?_, fun ⟨t, j⟩ => ?_⟩
        · have := h (Fin.last d, j); simpa [splitLastLayer] using this
        · have := h (t.castSucc, j)
          have hne : t.val ≠ d := ne_of_lt t.isLt
          simpa [splitLastLayer, hne] using this
      · rintro ⟨h1, h2⟩ ⟨t, j⟩
        dsimp only [splitLastLayer]
        by_cases ht : t.val = d
        · have hteq : t = Fin.last d := Fin.ext ht
          subst hteq; simpa using h1 j
        · have hlt : t.val < d := by have := t.isLt; omega
          have hteq : (⟨t.val, hlt⟩ : Fin d).castSucc = t := Fin.ext rfl
          have := h2 (⟨t.val, hlt⟩, j)
          simpa [ht, hteq] using this
    rw [hpre, Measure.prod_prod]
    have h1 : μ_last (Set.univ.pi s1) = ∏ j : Fin (p + 1), (gateLaw : Measure Gate) (s (Fin.last d, j)) :=
      Measure.pi_pi _ _
    have h2 : μ_init (Set.univ.pi s2) = ∏ tj : Fin d × Fin (p + 1), (gateLaw : Measure Gate) (s (tj.1.castSucc, tj.2)) :=
      Measure.pi_pi _ _
    rw [h1, h2]
    change (∏ j : Fin (p + 1), (gateLaw : Measure Gate) (s (Fin.last d, j))) *
        (∏ tj : Fin d × Fin (p + 1), (gateLaw : Measure Gate) (s (tj.1.castSucc, tj.2))) =
        ∏ tj : Fin (d + 1) × Fin (p + 1), (gateLaw : Measure Gate) (s tj)
    rw [Fintype.prod_prod_type, Fintype.prod_prod_type]
    conv_rhs => rw [Fin.prod_univ_castSucc]
    rw [mul_comm]
  have hmap : (circuitLaw p (d + 1) : Measure (Circuit p (d + 1))) =
      Measure.map (splitLastLayer (p := p) (d := d)).symm (μ_last.prod μ_init) := hmp.map_eq.symm
  rw [hmap, integral_map hmp.measurable.aemeasurable hf.aestronglyMeasurable]
  have hint : Integrable (fun q : (Fin (p + 1) → Gate) × Circuit p d => f (splitLastLayer.symm q))
      (μ_last.prod μ_init) :=
    (hf.comp continuous_splitLastLayer_symm).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  exact integral_prod _ hint

/-- Forward conjugation integral equals `brickworkTwirl`! -/
theorem brickworkTwirl_eq_integral_forward (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) (x y : Fin t → Basis p),
      brickworkTwirl t par0 d X x y =
        ∫ U : Circuit p d,
          (tensorPow t (subCircuitOp par0 d U) * X * (tensorPow t (subCircuitOp par0 d U))ᴴ) x y
          ∂(circuitLaw p d : Measure (Circuit p d))
  | 0, X, x, y => by
      simp [brickworkTwirl, subCircuitOp, tensorPow_one]
  | d + 1, X, x, y => by
      dsimp only [brickworkTwirl]
      rw [layerTwirl_eq_forward]
      have hcont_all : Continuous (fun U : Circuit p (d + 1) =>
          (tensorPow t (subCircuitOp par0 (d + 1) U) * X *
            (tensorPow t (subCircuitOp par0 (d + 1) U))ᴴ) x y) := by
        have hT := (tensorPow_continuous t).comp (continuous_subCircuitOp (p := p) par0 (d + 1))
        exact (continuous_apply y).comp ((continuous_apply x).comp
          ((hT.matrix_mul (continuous_const : Continuous fun _ => X)).matrix_mul hT.matrix_conjTranspose))
      rw [integral_circuitLaw_splitLast _ hcont_all]
      refine integral_congr_ae (Filter.Eventually.of_forall fun g => ?_)
      let A := tensorPow t (layerOperator (p := p) (par0 + d) g)
      have hfactor : ∀ U₀ : Circuit p d,
          (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))) * X *
            (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ) x y =
          (A * (tensorPow t (subCircuitOp par0 d U₀) * X * (tensorPow t (subCircuitOp par0 d U₀))ᴴ) * Aᴴ) x y := by
        intro U₀
        have hsub : subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀)) =
            layerOperator (p := p) (par0 + d) g * subCircuitOp par0 d U₀ := by
          dsimp only [subCircuitOp]
          congr 1
          · congr 1; funext j; simp [splitLastLayer]
          · congr 1; funext ⟨s, j⟩
            have hne : s.val ≠ d := ne_of_lt s.isLt
            simp [splitLastLayer, hne]
        have hm : tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))) * X *
            (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ =
          A * (tensorPow t (subCircuitOp par0 d U₀) * X * (tensorPow t (subCircuitOp par0 d U₀))ᴴ) * Aᴴ := by
          rw [hsub, tensorPow_mul, Matrix.conjTranspose_mul]
          dsimp only [A]; simp only [Matrix.mul_assoc]
        exact congrFun (congrFun hm x) y
      change (A * brickworkTwirl t par0 d X * Aᴴ) x y =
        ∫ U₀ : Circuit p d,
          (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))) * X *
            (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ) x y
          ∂(circuitLaw p d : Measure (Circuit p d))
      rw [integral_congr_ae (Filter.Eventually.of_forall hfactor)]
      have hint_inner : ∀ z w, Integrable (fun U₀ : Circuit p d =>
          (tensorPow t (subCircuitOp par0 d U₀) * X * (tensorPow t (subCircuitOp par0 d U₀))ᴴ) z w)
          (circuitLaw p d : Measure (Circuit p d)) := by
        intro z w
        have hT := (tensorPow_continuous t).comp (continuous_subCircuitOp (p := p) par0 d)
        exact ((continuous_apply w).comp ((continuous_apply z).comp
          ((hT.matrix_mul (continuous_const : Continuous fun _ => X)).matrix_mul hT.matrix_conjTranspose))).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
      change (∑ w, (∑ z, A x z * brickworkTwirl t par0 d X z w) * Aᴴ w y) =
        ∫ U₀, (∑ w, (∑ z, A x z * (tensorPow t (subCircuitOp par0 d U₀) * X *
          (tensorPow t (subCircuitOp par0 d U₀))ᴴ) z w) * Aᴴ w y)
          ∂(circuitLaw p d : Measure (Circuit p d))
      rw [integral_finsetSum _ fun w _ =>
        (integrable_finsetSum _ fun z _ => (hint_inner z w).const_mul _).mul_const _]
      refine Finset.sum_congr rfl fun w _ => ?_
      rw [integral_mul_const, integral_finsetSum _ fun z _ => (hint_inner z w).const_mul _]
      congr 1
      refine Finset.sum_congr rfl fun z _ => ?_
      rw [integral_const_mul, brickworkTwirl_eq_integral_forward t par0 d X z w]

/-- Reversed parity step relation: `brickworkTwirl t (par0 + d + 1) (d + 1) X` applies `par0 + d` first. -/
lemma brickworkTwirl_succ_right (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ),
      brickworkTwirl t par0 (d + 1) X =
        brickworkTwirl t (par0 + 1) d (layerTwirl t par0 X)
  | 0, X => by simp [brickworkTwirl]
  | d + 1, X => by
      change layerTwirl t (par0 + (d + 1)) (brickworkTwirl t par0 (d + 1) X) =
        layerTwirl t (par0 + 1 + d) (brickworkTwirl t (par0 + 1) d (layerTwirl t par0 X))
      rw [brickworkTwirl_succ_right t par0 d X]
      have hpar : par0 + (d + 1) = par0 + 1 + d := by omega
      rw [hpar]

lemma brickworkTwirl_mod_two (t : ℕ) {p : ℕ} (par₁ par₂ : ℕ) (hmod : par₁ % 2 = par₂ % 2) :
    ∀ (d : ℕ) (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ),
      brickworkTwirl t par₁ d X = brickworkTwirl t par₂ d X
  | 0, _ => rfl
  | d + 1, X => by
      dsimp only [brickworkTwirl]
      rw [brickworkTwirl_mod_two t par₁ par₂ hmod d X, layerTwirl_mod_two t (par₁ + d),
        layerTwirl_mod_two t (par₂ + d)]
      have h : (par₁ + d) % 2 = (par₂ + d) % 2 := by omega
      rw [h]

/-- Backward conjugation integral `∫ Uᴴ X U` equals `brickworkTwirl` starting at parity `par0 + d + 1`! -/
theorem brickworkTwirl_eq_integral_backward (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) (x y : Fin t → Basis p),
      brickworkTwirl t (par0 + d + 1) d X x y =
        ∫ U : Circuit p d,
          ((tensorPow t (subCircuitOp par0 d U))ᴴ * X * tensorPow t (subCircuitOp par0 d U)) x y
          ∂(circuitLaw p d : Measure (Circuit p d))
  | 0, X, x, y => by
      simp [brickworkTwirl, subCircuitOp, tensorPow_one]
  | d + 1, X, x, y => by
      have hcont_all : Continuous (fun U : Circuit p (d + 1) =>
          ((tensorPow t (subCircuitOp par0 (d + 1) U))ᴴ * X *
            tensorPow t (subCircuitOp par0 (d + 1) U)) x y) := by
        have hT := (tensorPow_continuous t).comp (continuous_subCircuitOp (p := p) par0 (d + 1))
        exact (continuous_apply y).comp ((continuous_apply x).comp
          ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => X)).matrix_mul hT))
      rw [integral_circuitLaw_splitLast _ hcont_all]
      -- Swap outer `g` and inner `U₀` integrals via Fubini so `g` acts inside first!
      let μ_last : Measure (Fin (p + 1) → Gate) := Measure.pi fun _ => (gateLaw : Measure Gate)
      let μ_init : Measure (Circuit p d) := (circuitLaw p d : Measure (Circuit p d))
      have hint_pair : Integrable (Function.uncurry fun g U₀ =>
          ((tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ * X *
            tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀)))) x y)
          (μ_last.prod μ_init) :=
        (hcont_all.comp continuous_splitLastLayer_symm).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      rw [integral_integral_swap hint_pair]
      have hinner : ∀ U₀ : Circuit p d,
          (∫ g : Fin (p + 1) → Gate,
            ((tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ * X *
              tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀)))) x y ∂μ_last) =
          ((tensorPow t (subCircuitOp par0 d U₀))ᴴ * layerTwirl t (par0 + d) X *
            tensorPow t (subCircuitOp par0 d U₀)) x y := by
        intro U₀
        let B := tensorPow t (subCircuitOp par0 d U₀)
        have hfactor : ∀ g : Fin (p + 1) → Gate,
            ((tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ * X *
              tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀)))) x y =
            (Bᴴ * ((tensorPow t (layerOperator (p := p) (par0 + d) g))ᴴ * X *
              tensorPow t (layerOperator (p := p) (par0 + d) g)) * B) x y := by
          intro g
          have hsub : subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀)) =
              layerOperator (p := p) (par0 + d) g * subCircuitOp par0 d U₀ := by
            dsimp only [subCircuitOp]
            congr 1
            · congr 1; funext j; simp [splitLastLayer]
            · congr 1; funext ⟨s, j⟩
              have hne : s.val ≠ d := ne_of_lt s.isLt
              simp [splitLastLayer, hne]
          have hm : (tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))))ᴴ * X *
              tensorPow t (subCircuitOp par0 (d + 1) (splitLastLayer.symm (g, U₀))) =
            Bᴴ * ((tensorPow t (layerOperator (p := p) (par0 + d) g))ᴴ * X *
              tensorPow t (layerOperator (p := p) (par0 + d) g)) * B := by
            rw [hsub, tensorPow_mul, Matrix.conjTranspose_mul]
            dsimp only [B]; simp only [Matrix.mul_assoc]
          exact congrFun (congrFun hm x) y
        rw [integral_congr_ae (Filter.Eventually.of_forall hfactor)]
        have hint_g : ∀ z w, Integrable (fun g : Fin (p + 1) → Gate =>
            ((tensorPow t (layerOperator (p := p) (par0 + d) g))ᴴ * X *
              tensorPow t (layerOperator (p := p) (par0 + d) g)) z w) μ_last := by
          intro z w
          have hT := (tensorPow_continuous t).comp (continuous_layerOperator (p := p) (par0 + d))
          exact ((continuous_apply w).comp ((continuous_apply z).comp
            ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => X)).matrix_mul hT))).integrable_of_hasCompactSupport
              (HasCompactSupport.of_compactSpace _)
        change (∫ g, (∑ w, (∑ z, Bᴴ x z * ((tensorPow t (layerOperator (p := p) (par0 + d) g))ᴴ * X *
            tensorPow t (layerOperator (p := p) (par0 + d) g)) z w) * B w y) ∂μ_last) =
          ∑ w, (∑ z, Bᴴ x z * layerTwirl t (par0 + d) X z w) * B w y
        rw [integral_finsetSum _ fun w _ =>
          (integrable_finsetSum _ fun z _ => (hint_g z w).const_mul _).mul_const _]
        refine Finset.sum_congr rfl fun w _ => ?_
        rw [integral_mul_const, integral_finsetSum _ fun z _ => (hint_g z w).const_mul _]
        congr 1
        refine Finset.sum_congr rfl fun z _ => ?_
        rw [integral_const_mul]; rfl
      rw [integral_congr_ae (Filter.Eventually.of_forall hinner),
        ← brickworkTwirl_eq_integral_backward t par0 d (layerTwirl t (par0 + d) X) x y]
      have hstep := brickworkTwirl_succ_right t (par0 + (d + 1) + 1) d X
      rw [hstep, layerTwirl_mod_two t (par0 + (d + 1) + 1), layerTwirl_mod_two t (par0 + d)]
      have hmod1 : (par0 + (d + 1) + 1) % 2 = (par0 + d) % 2 := by omega
      rw [hmod1]
      have hmod2 : (par0 + (d + 1) + 1 + 1) % 2 = (par0 + d + 1) % 2 := by omega
      rw [brickworkTwirl_mod_two t (par0 + (d + 1) + 1 + 1) (par0 + d + 1) hmod2 d]

end PauliAlgebra

end

end NoisyBrickwork
end Mod_Sec4a_PauliCircuit

section Mod_Sec4b_TwoCopyA
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 4B: 2-Copy Lemma A (Overlap Bound) and Lemma B2 (Trace-Pauli Bound) -/

section TwoCopyLemmaA

/-- 2-copy site-wise `{I, S}` operator: `swap2` on sites in `A` and `1` on sites outside `A`. -/
def siteOp2 {p : ℕ} (A : Finset (Site p)) : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ :=
  fun u v => ∏ s : Site p,
    if s ∈ A then permOp Bit swap2 (fun k => u k s) (fun k => v k s)
    else permOp Bit (1 : Equiv.Perm (Fin 2)) (fun k => u k s) (fun k => v k s)

lemma siteOp2_empty {p : ℕ} : siteOp2 (p := p) ∅ = permOp (Basis p) (1 : Equiv.Perm (Fin 2)) := by
  ext u v
  simp only [siteOp2, Finset.notMem_empty, ↓reduceIte, permOp]
  have hiff : ((fun k : Fin 2 => u ((1 : Equiv.Perm (Fin 2)) k)) = v) ↔
      (∀ s : Site p, (fun k : Fin 2 => u ((1 : Equiv.Perm (Fin 2)) k) s) = (fun k : Fin 2 => v k s)) := by
    constructor
    · intro h s; funext k; exact congrFun (congrFun h k) s
    · intro h; funext k s; exact congrFun (h s) k
  by_cases h : (fun k : Fin 2 => u ((1 : Equiv.Perm (Fin 2)) k)) = v
  · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
    exact Finset.prod_eq_one fun s _ => ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h s) hn
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, (fun k : Fin 2 => u ((1 : Equiv.Perm (Fin 2)) k) s) ≠ (fun k : Fin 2 => v k s) := by
      by_contra hall; push Not at hall; exact h (hiff.mpr hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (ite_eq_right_iff.mpr fun hp => absurd hp hs₀)

lemma siteOp2_univ {p : ℕ} : siteOp2 (p := p) Finset.univ = permOp (Basis p) swap2 := by
  ext u v
  simp only [siteOp2, Finset.mem_univ, ↓reduceIte, permOp]
  have hiff : ((fun k : Fin 2 => u (swap2 k)) = v) ↔
      (∀ s : Site p, (fun k : Fin 2 => u (swap2 k) s) = (fun k : Fin 2 => v k s)) := by
    constructor
    · intro h s; funext k; exact congrFun (congrFun h k) s
    · intro h; funext k s; exact congrFun (h s) k
  by_cases h : (fun k : Fin 2 => u (swap2 k)) = v
  · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
    exact Finset.prod_eq_one fun s _ => ite_eq_left_iff.mpr fun hn => absurd (hiff.mp h s) hn
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ s : Site p, (fun k : Fin 2 => u (swap2 k) s) ≠ (fun k : Fin 2 => v k s) := by
      by_contra hall; push Not at hall; exact h (hiff.mpr hall)
    rcases hex with ⟨s₀, hs₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ s₀) (ite_eq_right_iff.mpr fun hp => absurd hp hs₀)

lemma trace_siteOp2 {p : ℕ} (A : Finset (Site p)) :
    Matrix.trace (siteOp2 A) = ∏ s : Site p, if s ∈ A then (2 : ℂ) else 4 := by
  simp only [Matrix.trace, Matrix.diag, siteOp2]
  let e : (Fin 2 → Basis p) ≃ (Site p → Fin 2 → Bit) :=
    { toFun := fun u s k => u k s
      invFun := fun f k s => f s k
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e.symm]
  have hrew : (∑ f : Site p → Fin 2 → Bit, ∏ s : Site p,
      if s ∈ A then permOp Bit swap2 (f s) (f s) else permOp Bit 1 (f s) (f s)) =
      ∏ s : Site p, ∑ g : Fin 2 → Bit,
        if s ∈ A then permOp Bit swap2 g g else permOp Bit 1 g g :=
    (Fintype.prod_sum (fun s g => if s ∈ A then permOp Bit swap2 g g else permOp Bit 1 g g)).symm
  change (∑ f : Site p → Fin 2 → Bit, ∏ s : Site p,
      if s ∈ A then permOp Bit swap2 (f s) (f s) else permOp Bit 1 (f s) (f s)) = _
  rw [hrew]
  refine Finset.prod_congr rfl fun s _ => ?_
  by_cases hs : s ∈ A
  · simp only [hs, ↓reduceIte]
    have htr := permOp_trace_two_swap Bit
    have hcard : (Fintype.card Bit : ℂ) = 2 := by norm_num
    simpa [Matrix.trace, Matrix.diag, swap2, hcard] using htr
  · simp only [hs, ↓reduceIte]
    have htr := permOp_trace_two_one Bit
    have hcard : (Fintype.card Bit : ℂ) = 2 := by norm_num
    rw [hcard] at htr; norm_num at htr
    simpa [Matrix.trace, Matrix.diag] using htr

lemma trace_swap_mul_siteOp2 {p : ℕ} (A : Finset (Site p)) :
    Matrix.trace (permOp (Basis p) swap2 * siteOp2 A) =
      ∏ s : Site p, if s ∈ A then (4 : ℂ) else 2 := by
  have hmul : permOp (Basis p) swap2 * siteOp2 A = siteOp2 (Finset.univ \ A) := by
    ext u v
    rw [Matrix.mul_apply, Finset.sum_eq_single (fun k => u (swap2 k))]
    · have h1 : permOp (Basis p) swap2 u (fun k => u (swap2 k)) = 1 := by simp [permOp]
      rw [h1, one_mul]
      dsimp only [siteOp2]
      refine Finset.prod_congr rfl fun s _ => ?_
      have hs0 : (fun k => u (swap2 (swap2 k)) s) = fun k => u k s := by
        funext k; have : swap2 (swap2 k) = k := by fin_cases k <;> decide
        rw [this]
      by_cases hs : s ∈ A
      · have hnot : s ∉ Finset.univ \ A := by simp [hs]
        simp only [hs, hnot, ↓reduceIte, permOp, hs0]; rfl
      · have hmem : s ∈ Finset.univ \ A := by simp [hs]
        simp only [hs, hmem, ↓reduceIte, permOp]; rfl
    · intro z _ hz
      have h0 : permOp (Basis p) swap2 u z = 0 := by simp [permOp, hz.symm]
      rw [h0, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hmul, trace_siteOp2]
  refine Finset.prod_congr rfl fun s _ => by by_cases hs : s ∈ A <;> simp [hs]

/-- Exact action of `localTwirl 2 s₀ s₁` on `siteOp2 A`. -/
lemma localTwirl2_siteOp2 {p : ℕ} {s₀ s₁ : Site p} (hne : s₀ ≠ s₁) (A : Finset (Site p)) :
    localTwirl 2 s₀ s₁ (siteOp2 A) =
      if (s₀ ∈ A ↔ s₁ ∈ A) then siteOp2 A
      else (2 / 5 : ℂ) • siteOp2 ((A.erase s₀).erase s₁) +
           (2 / 5 : ℂ) • siteOp2 (insert s₀ (insert s₁ A)) := by
  rw [localTwirl_eq_liftTwirl 2 s₀ s₁ hne]
  let e := splitTwoSites s₀ s₁ hne
  ext u v
  let r₁ : Fin 2 → {s : Site p // s ≠ s₀ ∧ s ≠ s₁} → Bit := fun k => (e (u k)).2
  let r₂ : Fin 2 → {s : Site p // s ≠ s₀ ∧ s ≠ s₁} → Bit := fun k => (e (v k)).2
  let u01 : Fin 2 → Bit × Bit := fun k => (e (u k)).1
  let v01 : Fin 2 → Bit × Bit := fun k => (e (v k)).1
  have hlhs : liftTwirl 2 e (siteOp2 A) u v =
      twirl 2 (Bit × Bit) (sliceMat e r₁ r₂ (siteOp2 A)) u01 v01 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]
    simp only [sliceMat, u01, v01, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
  let cRest : ℂ := ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
    if s.1 ∈ A then permOp Bit swap2 (fun k => u k s.1) (fun k => v k s.1)
    else permOp Bit 1 (fun k => u k s.1) (fun k => v k s.1)
  have hsite_split : ∀ (B : Finset (Site p)) (w₁ w₂ : Fin 2 → Basis p),
      siteOp2 B w₁ w₂ =
        (if s₀ ∈ B then permOp Bit swap2 (fun k => w₁ k s₀) (fun k => w₂ k s₀)
         else permOp Bit 1 (fun k => w₁ k s₀) (fun k => w₂ k s₀)) *
        (if s₁ ∈ B then permOp Bit swap2 (fun k => w₁ k s₁) (fun k => w₂ k s₁)
         else permOp Bit 1 (fun k => w₁ k s₁) (fun k => w₂ k s₁)) *
        ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
          if s.1 ∈ B then permOp Bit swap2 (fun k => w₁ k s.1) (fun k => w₂ k s.1)
          else permOp Bit 1 (fun k => w₁ k s.1) (fun k => w₂ k s.1) := by
    intro B w₁ w₂
    let f : Site p → ℂ := fun s =>
      if s ∈ B then permOp Bit swap2 (fun k => w₁ k s) (fun k => w₂ k s)
      else permOp Bit 1 (fun k => w₁ k s) (fun k => w₂ k s)
    change (∏ s : Site p, f s) = f s₀ * f s₁ * ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, f s.1
    rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ s₀)]
    have hmem1 : s₁ ∈ (Finset.univ : Finset (Site p)).erase s₀ := Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_univ _⟩
    rw [← Finset.mul_prod_erase _ f hmem1, ← mul_assoc]
    congr 1
    refine Finset.prod_bij (fun (s : Site p) (hs : s ∈ ((Finset.univ : Finset (Site p)).erase s₀).erase s₁) =>
        (⟨s, by
          have h1 := (Finset.mem_erase.mp hs).1
          have h0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1
          exact ⟨h0, h1⟩⟩ : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}))
      (fun _ _ => Finset.mem_univ _)
      (fun _ _ _ _ h => congrArg Subtype.val h)
      (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
      (fun _ _ => rfl)
  let π₀ : Equiv.Perm (Fin 2) := if s₀ ∈ A then swap2 else 1
  let π₁ : Equiv.Perm (Fin 2) := if s₁ ∈ A then swap2 else 1
  have hslice : sliceMat e r₁ r₂ (siteOp2 A) = cRest • siteSplitOp π₀ π₁ := by
    ext x y
    simp only [sliceMat, Matrix.smul_apply, smul_eq_mul, siteSplitOp, cRest]
    rw [hsite_split A]
    have hx0 : (fun k => e.symm (x k, r₁ k) s₀) = fun k => (x k).1 := by funext k; simp [e, splitTwoSites]
    have hx1 : (fun k => e.symm (x k, r₁ k) s₁) = fun k => (x k).2 := by funext k; simp [e, splitTwoSites, hne.symm]
    have hy0 : (fun k => e.symm (y k, r₂ k) s₀) = fun k => (y k).1 := by funext k; simp [e, splitTwoSites]
    have hy1 : (fun k => e.symm (y k, r₂ k) s₁) = fun k => (y k).2 := by funext k; simp [e, splitTwoSites, hne.symm]
    have hrest : (∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
        if s.1 ∈ A then permOp Bit swap2 (fun k => e.symm (x k, r₁ k) s.1) (fun k => e.symm (y k, r₂ k) s.1)
        else permOp Bit 1 (fun k => e.symm (x k, r₁ k) s.1) (fun k => e.symm (y k, r₂ k) s.1)) = cRest := by
      dsimp only [cRest]
      refine Finset.prod_congr rfl fun ⟨s, h0, h1⟩ _ => ?_
      have hxs : (fun k => e.symm (x k, r₁ k) s) = fun k => u k s := by funext k; simp [e, splitTwoSites, h0, h1, r₁]
      have hys : (fun k => e.symm (y k, r₂ k) s) = fun k => v k s := by funext k; simp [e, splitTwoSites, h0, h1, r₂]
      rw [hxs, hys]
    rw [hx0, hx1, hy0, hy1, hrest]
    by_cases h0 : s₀ ∈ A <;> by_cases h1 : s₁ ∈ A <;> simp [π₀, π₁, h0, h1] <;> ring
  rw [hlhs, hslice, twirl_smul]
  have hrest_er : (∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
      if s.1 ∈ (A.erase s₀).erase s₁ then permOp Bit swap2 (fun k => u k s.1) (fun k => v k s.1)
      else permOp Bit 1 (fun k => u k s.1) (fun k => v k s.1)) = cRest := by
    refine Finset.prod_congr rfl fun ⟨s, h0, h1⟩ _ => by simp [h0, h1]
  have hrest_ins : (∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
      if s.1 ∈ insert s₀ (insert s₁ A) then permOp Bit swap2 (fun k => u k s.1) (fun k => v k s.1)
      else permOp Bit 1 (fun k => u k s.1) (fun k => v k s.1)) = cRest := by
    refine Finset.prod_congr rfl fun ⟨s, h0, h1⟩ _ => by simp [h0, h1]
  by_cases h0 : s₀ ∈ A <;> by_cases h1 : s₁ ∈ A
  · have hiff : (s₀ ∈ A ↔ s₁ ∈ A) := by simp [h0, h1]
    rw [ite_eq_left_iff.mpr fun hn => absurd hiff hn]
    simp only [π₀, π₁, h0, h1, ↓reduceIte]
    rw [← permOp_bitProd_eq_siteSplitOp, twirl_permOp, permOp_bitProd_eq_siteSplitOp, hsite_split A]
    simp only [h0, h1, ↓reduceIte, Matrix.smul_apply, smul_eq_mul, siteSplitOp, u01, v01, e,
      splitTwoSites, Equiv.coe_fn_mk, cRest]; ring
  · have hiff : ¬ (s₀ ∈ A ↔ s₁ ∈ A) := by simp [h0, h1]
    rw [ite_eq_right_iff.mpr fun hp => absurd hp hiff]
    simp only [π₀, π₁, h0, h1, ↓reduceIte]
    rw [twirl2_bitProd_SI]
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, permOp_bitProd_eq_siteSplitOp,
      siteSplitOp, u01, v01, e, splitTwoSites, Equiv.coe_fn_mk]
    rw [hsite_split ((A.erase s₀).erase s₁), hsite_split (insert s₀ (insert s₁ A)), hrest_er, hrest_ins]
    have hne0 : s₀ ∉ (A.erase s₀).erase s₁ := by simp
    have hne1 : s₁ ∉ (A.erase s₀).erase s₁ := by simp
    have hin0 : s₀ ∈ insert s₀ (insert s₁ A) := by simp
    have hin1 : s₁ ∈ insert s₀ (insert s₁ A) := by simp
    simp only [hne0, hne1, hin0, hin1, ↓reduceIte]
    ring
  · have hiff : ¬ (s₀ ∈ A ↔ s₁ ∈ A) := by simp [h0, h1]
    rw [ite_eq_right_iff.mpr fun hp => absurd hp hiff]
    simp only [π₀, π₁, h0, h1, ↓reduceIte]
    rw [twirl2_bitProd_IS]
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, permOp_bitProd_eq_siteSplitOp,
      siteSplitOp, u01, v01, e, splitTwoSites, Equiv.coe_fn_mk]
    rw [hsite_split ((A.erase s₀).erase s₁), hsite_split (insert s₀ (insert s₁ A)), hrest_er, hrest_ins]
    have hne0 : s₀ ∉ (A.erase s₀).erase s₁ := by simp
    have hne1 : s₁ ∉ (A.erase s₀).erase s₁ := by simp
    have hin0 : s₀ ∈ insert s₀ (insert s₁ A) := by simp
    have hin1 : s₁ ∈ insert s₀ (insert s₁ A) := by simp
    simp only [hne0, hne1, hin0, hin1, ↓reduceIte]
    ring
  · have hiff : (s₀ ∈ A ↔ s₁ ∈ A) := by simp [h0, h1]
    rw [ite_eq_left_iff.mpr fun hn => absurd hiff hn]
    simp only [π₀, π₁, h0, h1, ↓reduceIte]
    rw [← permOp_bitProd_eq_siteSplitOp, twirl_permOp, permOp_bitProd_eq_siteSplitOp, hsite_split A]
    simp only [h0, h1, ↓reduceIte, Matrix.smul_apply, smul_eq_mul, siteSplitOp, u01, v01, e,
      splitTwoSites, Equiv.coe_fn_mk, cRest]; ring

/-- Cell-aligned cyclic interval of `L` consecutive cells of parity `par` starting at `start`. -/
def intervalSet {p : ℕ} (par : ℕ) (start : Fin (p + 1)) (L : ℕ) : Finset (Site p) :=
  Finset.univ.filter fun s =>
    ((layerSite p par).symm s).1 ∈ (Finset.range L).image (fun m : ℕ => start + Fin.ofNat (p + 1) m)

lemma intervalSet_zero {p : ℕ} (par : ℕ) (start : Fin (p + 1)) :
    intervalSet par start 0 = ∅ := by
  ext s; simp [intervalSet]

lemma intervalSet_full {p : ℕ} (par : ℕ) (start : Fin (p + 1)) :
    intervalSet par start (p + 1) = Finset.univ := by
  ext s
  simp only [intervalSet, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image,
    Finset.mem_range, iff_true]
  let j := ((layerSite p par).symm s).1 - start
  refine ⟨j.val, j.isLt, ?_⟩
  have hcast : Fin.ofNat (p + 1) j.val = j := Fin.ext (Nat.mod_eq_of_lt j.isLt)
  rw [hcast, add_sub_cancel]

lemma mem_intervalSet_iff {p : ℕ} (par : ℕ) (start : Fin (p + 1)) (L : ℕ) (hL : L ≤ p + 1)
    (j : Fin (p + 1)) (b : Bit) :
    layerSite p par (j, b) ∈ intervalSet par start L ↔ (j - start).val < L := by
  simp only [intervalSet, Finset.mem_filter, Finset.mem_univ, true_and, Equiv.symm_apply_apply,
    Finset.mem_image, Finset.mem_range]
  constructor
  · rintro ⟨m, hm, heq⟩
    have hsub : j - start = Fin.ofNat (p + 1) m := by rw [← heq, add_sub_cancel_left]
    rw [hsub]
    have hm' : m < p + 1 := lt_of_lt_of_le hm hL
    have hval : (Fin.ofNat (p + 1) m).val = m := Nat.mod_eq_of_lt hm'
    rw [hval]; exact hm
  · intro hlt
    refine ⟨(j - start).val, hlt, ?_⟩
    have hcast : Fin.ofNat (p + 1) (j - start).val = j - start := Fin.ext (Nat.mod_eq_of_lt (j - start).isLt)
    rw [hcast, add_sub_cancel]

lemma layerSite_shift_next {p : ℕ} (par : ℕ) (j : Fin (p + 1)) :
    (par % 2 = 0 →
      layerSite p (par + 1) (j, 0) = layerSite p par (j, 1) ∧
      layerSite p (par + 1) (j, 1) = layerSite p par (j + 1, 0)) ∧
    (par % 2 = 1 →
      layerSite p (par + 1) (j, 0) = layerSite p par (j - 1, 1) ∧
      layerSite p (par + 1) (j, 1) = layerSite p par (j, 0)) := by
  have h01 : ∀ k : Fin (p + 1), layerSite p 1 (k, 0) = layerSite p 0 (k, 1) := by
    intro k; apply Fin.ext
    simp only [layerSite, Nat.one_mod, one_ne_zero, Nat.zero_mod, ↓reduceIte, Equiv.trans_apply,
      Equiv.coe_addRight, Fin.val_add, site_val_one]
    have h0 : (finProdFinEquiv (k, (0 : Bit))).val = 2 * k.val := by simp [finProdFinEquiv]
    have h1 : (finProdFinEquiv (k, (1 : Bit))).val = 2 * k.val + 1 := by simp [finProdFinEquiv]; omega
    rw [h0, h1]; have := k.isLt; exact Nat.mod_eq_of_lt (by unfold siteCount; omega)
  have h11 : ∀ k : Fin (p + 1), layerSite p 1 (k, 1) = layerSite p 0 (k + 1, 0) := by
    intro k; apply Fin.ext
    simp only [layerSite, Nat.one_mod, one_ne_zero, Nat.zero_mod, ↓reduceIte, Equiv.trans_apply,
      Equiv.coe_addRight, Fin.val_add, site_val_one]
    have h1 : (finProdFinEquiv (k, (1 : Bit))).val = 2 * k.val + 1 := by simp [finProdFinEquiv]; omega
    have h0' : (finProdFinEquiv (k + 1, (0 : Bit))).val = 2 * (k + 1).val := by simp [finProdFinEquiv]
    rw [h1, h0']
    have hk := k.isLt
    by_cases hlt : k.val + 1 < p + 1
    · have hk1 : (k + 1).val = k.val + 1 := by
        rw [Fin.val_add]
        have ho : (1 : Fin (p + 1)).val = 1 := by
          change (1 : ℕ) % (p + 1) = 1; exact Nat.mod_eq_of_lt (by omega)
        rw [ho]; exact Nat.mod_eq_of_lt hlt
      rw [hk1]; exact Nat.mod_eq_of_lt (by unfold siteCount; omega)
    · have hkm : k.val = p := by omega
      have hk1 : (k + 1).val = 0 := by
        rw [Fin.val_add]
        by_cases hp0 : p = 0
        · subst hp0; omega
        · have ho : (1 : Fin (p + 1)).val = 1 := by
            change (1 : ℕ) % (p + 1) = 1; exact Nat.mod_eq_of_lt (by omega)
          rw [ho, hkm, Nat.mod_self]
      rw [hk1, mul_zero]
      have hsc : 2 * k.val + 1 + 1 = siteCount p := by unfold siteCount; omega
      rw [hsc, Nat.mod_self]
  constructor
  · intro h0
    have h1 : (par + 1) % 2 = 1 := by omega
    rw [layerSite_mod_two p (par + 1), layerSite_mod_two p par, h0, h1]
    exact ⟨h01 j, h11 j⟩
  · intro h1
    have h0 : (par + 1) % 2 = 0 := by omega
    rw [layerSite_mod_two p (par + 1), layerSite_mod_two p par, h0, h1]
    exact ⟨by rw [h11 (j - 1), sub_add_cancel], (h01 j).symm⟩

/-- Exact 4-term action of `layerTwirl 2 (par + 1)` on a proper `par`-aligned cyclic interval! -/
lemma layerTwirl2_intervalSet {p : ℕ} (hp : 1 ≤ p) (par : ℕ) (start : Fin (p + 1))
    {L : ℕ} (hL1 : 1 ≤ L) (hLp : L ≤ p) :
    let kL : Fin (p + 1) := if par % 2 = 0 then start - 1 else start
    layerTwirl 2 (par + 1) (siteOp2 (intervalSet par start L)) =
      (4 / 25 : ℂ) • siteOp2 (intervalSet (par + 1) (kL + 1) (L - 1)) +
      (4 / 25 : ℂ) • siteOp2 (intervalSet (par + 1) (kL + 1) L) +
      (4 / 25 : ℂ) • siteOp2 (intervalSet (par + 1) kL L) +
      (4 / 25 : ℂ) • siteOp2 (intervalSet (par + 1) kL (L + 1)) := by
  intro kL
  let A := intervalSet par start L
  let kR : Fin (p + 1) := kL + ⟨L, by omega⟩
  have hLR : kL ≠ kR := by
    intro h
    have h0 : (⟨L, by omega⟩ : Fin (p + 1)) = 0 :=
      add_left_cancel (a := kL) (by simpa [kR] using h.symm)
    have hv := congrArg Fin.val h0; dsimp at hv; omega
  have h1val : (1 : Fin (p + 1)).val = 1 := by
    change (1 : ℕ) % (p + 1) = 1; exact Nat.mod_eq_of_lt (by omega)
  -- Membership of the two legs of cell `j` of layer `par + 1` in `A`:
  have hlegs : ∀ j : Fin (p + 1),
      (layerSite p (par + 1) (j, 0) ∈ A ↔ (j - kL).val ≥ 1 ∧ (j - kL).val ≤ L) ∧
      (layerSite p (par + 1) (j, 1) ∈ A ↔ (j - kL).val < L) := by
    intro j
    rcases Nat.mod_two_eq_zero_or_one par with h0 | h1
    · have hkL : kL = start - 1 := by simp [kL, h0]
      have hsh := (layerSite_shift_next par j).1 h0
      rw [hsh.1, hsh.2, mem_intervalSet_iff par start L (by omega),
        mem_intervalSet_iff par start L (by omega), hkL]
      have hdiff0 : j - (start - 1) = (j - start) + 1 := by abel
      have hdiff1 : j + 1 - start = j - (start - 1) := by abel
      rw [hdiff1]
      refine ⟨?_, Iff.rfl⟩
      rw [hdiff0]
      have hjs := (j - start).isLt
      by_cases hlast : (j - start).val = p
      · have hzero : (j - start + 1).val = 0 := by
          rw [Fin.val_add, h1val, hlast, Nat.mod_self]
        rw [hzero]; omega
      · have hinc : (j - start + 1).val = (j - start).val + 1 := by
          rw [Fin.val_add, h1val]; exact Nat.mod_eq_of_lt (by omega)
        rw [hinc]; omega
    · have hkL : kL = start := by simp [kL, h1]
      have hsh := (layerSite_shift_next par j).2 h1
      rw [hsh.1, hsh.2, mem_intervalSet_iff par start L (by omega),
        mem_intervalSet_iff par start L (by omega), hkL]
      refine ⟨?_, Iff.rfl⟩
      have hdiff : j - 1 - start = (j - start) - 1 := by abel
      rw [hdiff]
      have hjs := (j - start).isLt
      by_cases hzero : (j - start).val = 0
      · have hz : j - start = 0 := Fin.ext hzero
        have hm1 : ((0 : Fin (p + 1)) - 1).val = p := by
          have : (0 : Fin (p + 1)) - 1 = ⟨p, by omega⟩ := by
            symm; apply eq_sub_of_add_eq; apply Fin.ext; rw [Fin.val_add, h1val]; dsimp; exact Nat.mod_self _
          rw [this]
        rw [hz, hm1]; omega
      · have hdec : ((j - start) - 1).val = (j - start).val - 1 := by
          have hsub : (j - start) - 1 = ⟨(j - start).val - 1, by omega⟩ := by
            symm; apply eq_sub_of_add_eq; apply Fin.ext; rw [Fin.val_add, h1val]; dsimp
            rw [Nat.sub_add_cancel (by omega)]; exact Nat.mod_eq_of_lt hjs
          rw [hsub]
        rw [hdec]; omega
  -- Hence cell `j` has mismatched legs iff `j = kL` or `j = kR`!
  have hmatch : ∀ j : Fin (p + 1), j ≠ kL → j ≠ kR →
      (layerSite p (par + 1) (j, 0) ∈ A ↔ layerSite p (par + 1) (j, 1) ∈ A) := by
    intro j hjL hjR
    rw [(hlegs j).1, (hlegs j).2]
    have hne0 : (j - kL).val ≠ 0 := fun h => hjL (sub_eq_zero.mp (Fin.ext h))
    have hneL : (j - kL).val ≠ L := fun h => hjR (by
      have : j - kL = ⟨L, by omega⟩ := Fin.ext h
      simpa [kR] using (eq_add_of_sub_eq this).trans (add_comm _ _))
    omega
  -- Apply `layerTwirl_eq_noncommProd`: pull out `kL` and `kR`, all other cells act trivially!
  apply matToEucl.injective
  rw [layerTwirl_eq_noncommProd]
  let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 2 → Basis p)) := fun j =>
    localTwirlOp 2 (layerSite p (par + 1) (j, 0)) (layerSite p (par + 1) (j, 1))
      (layerSite_pair_ne p (par + 1) j)
  have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
    fun S => (layerLocalTwirl_pairwise_comm 2 (par + 1)).mono (Finset.subset_univ S)
  let Rest : Finset (Fin (p + 1)) := (Finset.univ.erase kL).erase kR
  have hsplit_univ : (Finset.univ : Finset (Fin (p + 1))) = insert kL (insert kR Rest) := by
    ext j; simp [Rest]; tauto
  have hkR_not : kR ∉ Rest := by simp [Rest]
  have hkL_not : kL ∉ insert kR Rest := by simp [Rest, hLR]
  have hprod_eq : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 (par + 1)) =
      Pj kL * (Pj kR * Rest.noncommProd Pj (hcomm Rest)) := by
    have h1 : (insert kL (insert kR Rest)).noncommProd Pj (hcomm _) =
        Pj kL * (insert kR Rest).noncommProd Pj (hcomm _) :=
      Finset.noncommProd_insert_of_notMem _ kL Pj _ hkL_not
    have h2 : (insert kR Rest).noncommProd Pj (hcomm _) =
        Pj kR * Rest.noncommProd Pj (hcomm Rest) :=
      Finset.noncommProd_insert_of_notMem _ kR Pj _ hkR_not
    have hcongr : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 (par + 1)) =
        (insert kL (insert kR Rest)).noncommProd Pj (hcomm _) := by
      congr 1
    rw [hcongr, h1, h2]
  change (Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 (par + 1))) (matToEucl (siteOp2 A)) = _
  rw [hprod_eq, Module.End.mul_apply, Module.End.mul_apply]
  have hRest_fix : (Rest.noncommProd Pj (hcomm Rest)) (matToEucl (siteOp2 A)) = matToEucl (siteOp2 A) := by
    have hsub : ∀ S : Finset (Fin (p + 1)), S ⊆ Rest →
        (S.noncommProd Pj (hcomm S)) (matToEucl (siteOp2 A)) = matToEucl (siteOp2 A) := by
      intro S
      induction S using Finset.induction_on with
      | empty => intro _; simp
      | insert a S ha ih =>
        intro hsub'
        rw [Finset.noncommProd_insert_of_notMem S a Pj _ ha, Module.End.mul_apply,
          ih (Finset.Subset.trans (Finset.subset_insert a S) hsub')]
        have haR : a ∈ Rest := hsub' (Finset.mem_insert_self a S)
        have haL : a ≠ kL := (Finset.mem_erase.mp (Finset.mem_erase.mp haR).2).1
        have haR' : a ≠ kR := (Finset.mem_erase.mp haR).1
        dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
        change localTwirl 2 _ _ (siteOp2 A) = siteOp2 A
        rw [localTwirl2_siteOp2 (layerSite_pair_ne p (par + 1) a) A,
          ite_eq_left_iff.mpr fun hn => absurd (hmatch a haL haR') hn]
    exact hsub Rest Finset.Subset.rfl
  rw [hRest_fix]
  -- Now apply `Pj kR` then `Pj kL`!
  dsimp only [Pj, localTwirlOp]
  rw [toEuclOp_apply, toEuclOp_apply]
  refine congrArg matToEucl ?_
  change localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1))
    (localTwirl 2 (layerSite p (par + 1) (kR, 0)) (layerSite p (par + 1) (kR, 1)) (siteOp2 A)) = _
  have hmR : ¬ (layerSite p (par + 1) (kR, 0) ∈ A ↔ layerSite p (par + 1) (kR, 1) ∈ A) := by
    rw [(hlegs kR).1, (hlegs kR).2]
    have hsub : (kR - kL).val = L := by simp [kR]
    omega
  rw [localTwirl2_siteOp2 (layerSite_pair_ne p (par + 1) kR) A,
    ite_eq_right_iff.mpr fun hp' => absurd hp' hmR]
  have hlin_add : ∀ X Y, localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1)) (X + Y) =
      localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1)) X +
      localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1)) Y :=
    fun X Y => map_add (localTwirlLin 2 _ _ (layerSite_pair_ne p (par + 1) kL)) X Y
  have hlin_smul : ∀ c X, localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1)) (c • X) =
      c • localTwirl 2 (layerSite p (par + 1) (kL, 0)) (layerSite p (par + 1) (kL, 1)) X :=
    fun c X => map_smul (localTwirlLin 2 _ _ (layerSite_pair_ne p (par + 1) kL)) c X
  rw [hlin_add, hlin_smul, hlin_smul]
  have hdisj := layerSite_pair_disjoint p (par + 1) hLR
  have hmL0 : layerSite p (par + 1) (kL, 0) ∉ A := by rw [(hlegs kL).1]; simp
  have hmL1 : layerSite p (par + 1) (kL, 1) ∈ A := by rw [(hlegs kL).2]; simp; omega
  have hmL_er : ¬ (layerSite p (par + 1) (kL, 0) ∈ (A.erase (layerSite p (par + 1) (kR, 0))).erase (layerSite p (par + 1) (kR, 1)) ↔
      layerSite p (par + 1) (kL, 1) ∈ (A.erase (layerSite p (par + 1) (kR, 0))).erase (layerSite p (par + 1) (kR, 1))) := by
    simp [hdisj.1, hdisj.2.1, hdisj.2.2.1, hdisj.2.2.2, hmL0, hmL1]
  have hmL_ins : ¬ (layerSite p (par + 1) (kL, 0) ∈ insert (layerSite p (par + 1) (kR, 0)) (insert (layerSite p (par + 1) (kR, 1)) A) ↔
      layerSite p (par + 1) (kL, 1) ∈ insert (layerSite p (par + 1) (kR, 0)) (insert (layerSite p (par + 1) (kR, 1)) A)) := by
    simp [hdisj.1, hdisj.2.1, hdisj.2.2.1, hdisj.2.2.2, hmL0, hmL1]
  rw [localTwirl2_siteOp2 (layerSite_pair_ne p (par + 1) kL) _,
    ite_eq_right_iff.mpr fun hp' => absurd hp' hmL_er,
    localTwirl2_siteOp2 (layerSite_pair_ne p (par + 1) kL) _,
    ite_eq_right_iff.mpr fun hp' => absurd hp' hmL_ins]
  -- Identify the 4 resulting sets with `intervalSet (par + 1)`!
  have hcell_mem : ∀ (j : Fin (p + 1)) (b : Bit) (s : Site p),
      (s = layerSite p (par + 1) (j, 0) ∨ s = layerSite p (par + 1) (j, 1)) ↔
      ((layerSite p (par + 1)).symm s).1 = j := by
    intro j _ s
    constructor
    · rintro (rfl | rfl) <;> simp
    · intro h
      have hs := (layerSite p (par + 1)).apply_symm_apply s
      rcases hx : (layerSite p (par + 1)).symm s with ⟨j', b'⟩
      rw [hx] at h hs; dsimp at h; subst h
      fin_cases b'
      · left; exact hs.symm
      · right; exact hs.symm
  have hset_eq : ∀ (fL fR : Bool) (st : Fin (p + 1)) (len : ℕ),
      (st = if fL then kL else kL + 1) →
      (len = (L - 1) + (if fL then 1 else 0) + (if fR then 1 else 0)) →
      ∀ s : Site p,
        (s ∈ intervalSet (par + 1) st len) ↔
        (if ((layerSite p (par + 1)).symm s).1 = kL then fL = true
         else if ((layerSite p (par + 1)).symm s).1 = kR then fR = true
         else s ∈ A) := by
    intro fL fR st len hst hlen s
    obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p (par + 1)).surjective s
    rw [mem_intervalSet_iff (par + 1) st len (by subst hlen; cases fL <;> cases fR <;> simp <;> omega)]
    simp only [Equiv.symm_apply_apply]
    have hAj : layerSite p (par + 1) (j, b) ∈ A ↔ (if j = kL then b = 1 else if j = kR then b = 0 else (j - kL).val < L) := by
      fin_cases b
      · change layerSite p (par + 1) (j, 0) ∈ A ↔ _
        rw [(hlegs j).1]
        by_cases hjL : j = kL
        · subst hjL; simp
        · by_cases hjR : j = kR
          · subst hjR; have hsub : (kR - kL).val = L := by simp [kR]
            simp [hLR.symm, hsub, hL1]
          · have hne0 : (j - kL).val ≠ 0 := fun h => hjL (sub_eq_zero.mp (Fin.ext h))
            have hneL : (j - kL).val ≠ L := fun h => hjR (by
              have : j - kL = ⟨L, by omega⟩ := Fin.ext h
              simpa [kR] using (eq_add_of_sub_eq this).trans (add_comm _ _))
            simp only [hjL, hjR, ↓reduceIte]; omega
      · change layerSite p (par + 1) (j, 1) ∈ A ↔ _
        rw [(hlegs j).2]
        by_cases hjL : j = kL
        · subst hjL; simp; omega
        · by_cases hjR : j = kR
          · subst hjR; have hsub : (kR - kL).val = L := by simp [kR]
            simp [hLR.symm, hsub]
          · simp [hjL, hjR]
    have hshift1 : (j - (kL + 1)).val = if j = kL then p else (j - kL).val - 1 := by
      have heq : j - (kL + 1) = (j - kL) - 1 := by abel
      rw [heq]
      by_cases hjL : j = kL
      · subst hjL
        have hm1 : ((0 : Fin (p + 1)) - 1).val = p := by
          have : (0 : Fin (p + 1)) - 1 = ⟨p, by omega⟩ := by
            symm; apply eq_sub_of_add_eq; apply Fin.ext; rw [Fin.val_add, h1val]; dsimp; exact Nat.mod_self _
          rw [this]
        rw [sub_self, hm1]; simp
      · have hne0 : (j - kL).val ≠ 0 := fun h => hjL (sub_eq_zero.mp (Fin.ext h))
        have hlt := (j - kL).isLt
        have hdec : ((j - kL) - 1).val = (j - kL).val - 1 := by
          have : (j - kL) - 1 = ⟨(j - kL).val - 1, by omega⟩ := by
            symm; apply eq_sub_of_add_eq; apply Fin.ext; rw [Fin.val_add, h1val]; dsimp
            rw [Nat.sub_add_cancel (by omega)]; exact Nat.mod_eq_of_lt hlt
          rw [this]
        simp [hjL, hdec]
    have hRval : (kR - kL).val = L := by simp [kR]
    subst hst; subst hlen
    by_cases hjL : j = kL
    · subst hjL; cases fL <;> cases fR <;> simp <;> omega
    · by_cases hjR : j = kR
      · subst hjR; cases fL <;> cases fR <;> simp [hLR.symm, hshift1, hRval] <;> omega
      · have hne0 : (j - kL).val ≠ 0 := fun h => hjL (sub_eq_zero.mp (Fin.ext h))
        have hneL : (j - kL).val ≠ L := fun h => hjR (by
          have : j - kL = ⟨L, by omega⟩ := Fin.ext h
          simpa [kR] using (eq_add_of_sub_eq this).trans (add_comm _ _))
        rw [hAj]
        cases fL <;> cases fR <;> simp [hjL, hjR, hshift1] <;> omega
  have hcell_ne : ∀ (j : Fin (p + 1)) (s : Site p),
      (s ≠ layerSite p (par + 1) (j, 1) ∧ s ≠ layerSite p (par + 1) (j, 0)) ↔
      ((layerSite p (par + 1)).symm s).1 ≠ j := by
    intro j s; rw [← not_or, or_comm, hcell_mem j 0 s]
  have hS1 : ((((A.erase (layerSite p (par + 1) (kR, 0))).erase (layerSite p (par + 1) (kR, 1))).erase
      (layerSite p (par + 1) (kL, 0))).erase (layerSite p (par + 1) (kL, 1))) =
      intervalSet (par + 1) (kL + 1) (L - 1) := by
    ext s; symm; rw [hset_eq false false _ _ (by simp) (by simp)]
    simp only [Finset.mem_erase, ← and_assoc, hcell_ne kL s, hcell_ne kR s]
    by_cases h1 : ((layerSite p (par + 1)).symm s).1 = kL <;>
      by_cases h2 : ((layerSite p (par + 1)).symm s).1 = kR <;> simp [h1, h2]
  have hS2 : (insert (layerSite p (par + 1) (kL, 0)) (insert (layerSite p (par + 1) (kL, 1))
      ((A.erase (layerSite p (par + 1) (kR, 0))).erase (layerSite p (par + 1) (kR, 1))))) =
      intervalSet (par + 1) kL L := by
    ext s; symm; rw [hset_eq true false _ _ (by simp) (by dsimp; omega)]
    simp only [Finset.mem_insert, Finset.mem_erase, ← or_assoc, ← and_assoc, hcell_mem kL 0 s, hcell_ne kR s]
    by_cases h1 : ((layerSite p (par + 1)).symm s).1 = kL <;>
      by_cases h2 : ((layerSite p (par + 1)).symm s).1 = kR <;> simp [h1, h2]
  have hS3 : (((insert (layerSite p (par + 1) (kR, 0)) (insert (layerSite p (par + 1) (kR, 1)) A)).erase
      (layerSite p (par + 1) (kL, 0))).erase (layerSite p (par + 1) (kL, 1))) =
      intervalSet (par + 1) (kL + 1) L := by
    ext s; symm; rw [hset_eq false true _ _ (by simp) (by dsimp; omega)]
    simp only [Finset.mem_erase, Finset.mem_insert, ← or_assoc, ← and_assoc, hcell_ne kL s, hcell_mem kR 0 s]
    by_cases h1 : ((layerSite p (par + 1)).symm s).1 = kL <;>
      by_cases h2 : ((layerSite p (par + 1)).symm s).1 = kR <;> simp [h1, h2]
  have hS4 : (insert (layerSite p (par + 1) (kL, 0)) (insert (layerSite p (par + 1) (kL, 1))
      (insert (layerSite p (par + 1) (kR, 0)) (insert (layerSite p (par + 1) (kR, 1)) A)))) =
      intervalSet (par + 1) kL (L + 1) := by
    ext s; symm; rw [hset_eq true true _ _ (by simp) (by dsimp; omega)]
    simp only [Finset.mem_insert, ← or_assoc, hcell_mem kL 0 s, hcell_mem kR 0 s]
    by_cases h1 : ((layerSite p (par + 1)).symm s).1 = kL <;>
      by_cases h2 : ((layerSite p (par + 1)).symm s).1 = kR <;> simp [h1, h2]
  rw [hS1, hS2, hS3, hS4, smul_add, smul_add, smul_smul, smul_smul, smul_smul, smul_smul]
  have h425 : (2 / 5 : ℂ) * (2 / 5 : ℂ) = 4 / 25 := by norm_num
  rw [h425]; abel

/-- Layer 1 action on a weight-1 Pauli string `Q`:
`layerTwirl 2 par (Q ⊗ Q) = (-1/15) siteOp2 ∅ + (4/15) siteOp2 (intervalSet par j₀ 1)`. -/
lemma layerTwirl2_weight1_pauli {p : ℕ} (par : ℕ) (s₀ : Site p) (q : Fin 4) (hq : q ≠ 0) :
    let P : Site p → Fin 4 := fun s => if s = s₀ then q else 0
    let j₀ : Fin (p + 1) := ((layerSite p par).symm s₀).1
    layerTwirl 2 par (tensorPow 2 (pauliString P)) =
      (-1 / 15 : ℂ) • siteOp2 ∅ + (4 / 15 : ℂ) • siteOp2 (intervalSet par j₀ 1) := by
  intro P j₀
  have hcell_eq : intervalSet par j₀ 1 = {layerSite p par (j₀, 0), layerSite p par (j₀, 1)} := by
    ext s
    obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p par).surjective s
    rw [mem_intervalSet_iff par j₀ 1 (by omega)]
    simp only [Finset.mem_insert, Finset.mem_singleton]
    constructor
    · intro hlt
      have h0 : j - j₀ = 0 := Fin.ext (by rw [Fin.val_zero]; omega)
      have hj : j = j₀ := sub_eq_zero.mp h0
      subst hj; fin_cases b <;> simp
    · rintro (h | h)
      · have hj : j = j₀ := congrArg Prod.fst ((layerSite p par).injective h)
        subst hj; simp
      · have hj : j = j₀ := congrArg Prod.fst ((layerSite p par).injective h)
        subst hj; simp
  -- Every cell `j ≠ j₀` fixes `tensorPow 2 (pauliString P)` since `P` acts as `I ⊗ I` on cell `j`!
  apply matToEucl.injective
  rw [layerTwirl_eq_noncommProd]
  let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 2 → Basis p)) := fun j =>
    localTwirlOp 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j)
  have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
    fun S => (layerLocalTwirl_pairwise_comm 2 par).mono (Finset.subset_univ S)
  let Rest := (Finset.univ : Finset (Fin (p + 1))).erase j₀
  have hprod_eq : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par) =
      Pj j₀ * Rest.noncommProd Pj (hcomm Rest) := by
    have h1 : (insert j₀ Rest).noncommProd Pj (hcomm _) = Pj j₀ * Rest.noncommProd Pj (hcomm Rest) :=
      Finset.noncommProd_insert_of_notMem Rest j₀ Pj _ (Finset.notMem_erase j₀ _)
    have hu : (Finset.univ : Finset (Fin (p + 1))) = insert j₀ Rest := (Finset.insert_erase (Finset.mem_univ j₀)).symm
    have hcongr : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par) =
        (insert j₀ Rest).noncommProd Pj (hcomm _) := by congr 1
    rw [hcongr, h1]
  change (Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par)) (matToEucl (tensorPow 2 (pauliString P))) = _
  rw [hprod_eq, Module.End.mul_apply]
  have hRest_fix : (Rest.noncommProd Pj (hcomm Rest)) (matToEucl (tensorPow 2 (pauliString P))) =
      matToEucl (tensorPow 2 (pauliString P)) := by
    have hsub : ∀ S : Finset (Fin (p + 1)), S ⊆ Rest →
        (S.noncommProd Pj (hcomm S)) (matToEucl (tensorPow 2 (pauliString P))) =
          matToEucl (tensorPow 2 (pauliString P)) := by
      intro S
      induction S using Finset.induction_on with
      | empty => intro _; simp
      | insert a S ha ih =>
        intro hsub'
        rw [Finset.noncommProd_insert_of_notMem S a Pj _ ha, Module.End.mul_apply,
          ih (Finset.Subset.trans (Finset.subset_insert a S) hsub')]
        have ha_ne : a ≠ j₀ := (Finset.mem_erase.mp (hsub' (Finset.mem_insert_self a S))).1
        dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
        change localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1)) (tensorPow 2 (pauliString P)) =
          tensorPow 2 (pauliString P)
        -- `embedGate` on cell `a` commutes with `pauliString P` since `s₀` is not in cell `a`!
        have hs0_ne0 : layerSite p par (a, 0) ≠ s₀ := fun h => ha_ne (by
          have := congrArg (fun x => ((layerSite p par).symm x).1) h; simpa [j₀] using this)
        have hs0_ne1 : layerSite p par (a, 1) ≠ s₀ := fun h => ha_ne (by
          have := congrArg (fun x => ((layerSite p par).symm x).1) h; simpa [j₀] using this)
        rw [localTwirl_eq_liftTwirl 2 _ _ (layerSite_pair_ne p par a)]
        let e := splitTwoSites (layerSite p par (a, 0)) (layerSite p par (a, 1)) (layerSite_pair_ne p par a)
        ext u v
        let r₁ := fun k => (e (u k)).2
        let r₂ := fun k => (e (v k)).2
        have h1 : liftTwirl 2 e (tensorPow 2 (pauliString P)) u v =
            twirl 2 (Bit × Bit) (sliceMat e r₁ r₂ (tensorPow 2 (pauliString P))) (fun k => (e (u k)).1) (fun k => (e (v k)).1) := by
          rw [← sliceMat_liftTwirl e r₁ r₂]; simp only [sliceMat, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
        have hslice : sliceMat e r₁ r₂ (tensorPow 2 (pauliString P)) =
            (∏ k : Fin 2, pauliMat q (u k s₀) (v k s₀) *
              ∏ s : {s : Site p // s ≠ layerSite p par (a, 0) ∧ s ≠ layerSite p par (a, 1)},
                if s.1 = s₀ then 1 else if u k s.1 = v k s.1 then 1 else 0) • permOp (Bit × Bit) 1 := by
          ext x y
          simp only [sliceMat, tensorPow, pauliString, Matrix.smul_apply, smul_eq_mul, permOp]
          have hP0 : P (layerSite p par (a, 0)) = 0 := by simp [P, hs0_ne0]
          have hP1 : P (layerSite p par (a, 1)) = 0 := by simp [P, hs0_ne1]
          have hprod_k : ∀ k : Fin 2,
              (∏ s : Site p, pauliMat (P s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)) =
              (if x k = y k then 1 else 0) *
                (pauliMat q (u k s₀) (v k s₀) *
                  ∏ s : {s : Site p // s ≠ layerSite p par (a, 0) ∧ s ≠ layerSite p par (a, 1)},
                    if s.1 = s₀ then 1 else if u k s.1 = v k s.1 then 1 else 0) := by
            intro k
            let f : Site p → ℂ := fun s => pauliMat (P s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)
            change (∏ s : Site p, f s) = _
            rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ (layerSite p par (a, 0)))]
            have hm1 : layerSite p par (a, 1) ∈ (Finset.univ : Finset (Site p)).erase (layerSite p par (a, 0)) :=
              Finset.mem_erase.mpr ⟨(layerSite_pair_ne p par a).symm, Finset.mem_univ _⟩
            rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]
            have hf01 : f (layerSite p par (a, 0)) * f (layerSite p par (a, 1)) = if x k = y k then 1 else 0 := by
              dsimp only [f]
              rw [hP0, hP1, pauliMat_zero]
              have hx0 : e.symm (x k, r₁ k) (layerSite p par (a, 0)) = (x k).1 := by simp [e, splitTwoSites]
              have hy0 : e.symm (y k, r₂ k) (layerSite p par (a, 0)) = (y k).1 := by simp [e, splitTwoSites]
              have hx1 : e.symm (x k, r₁ k) (layerSite p par (a, 1)) = (x k).2 := by
                simp [e, splitTwoSites, (layerSite_pair_ne p par a).symm]
              have hy1 : e.symm (y k, r₂ k) (layerSite p par (a, 1)) = (y k).2 := by
                simp [e, splitTwoSites, (layerSite_pair_ne p par a).symm]
              rw [hx0, hy0, hx1, hy1]
              rcases x k with ⟨x0, x1⟩; rcases y k with ⟨y0, y1⟩
              simp only [Matrix.one_apply, Prod.mk.injEq]
              by_cases h0 : x0 = y0 <;> by_cases h1 : x1 = y1 <;> simp [h0, h1]
            rw [hf01]; congr 1
            have hbij : (∏ s ∈ ((Finset.univ : Finset (Site p)).erase (layerSite p par (a, 0))).erase (layerSite p par (a, 1)), f s) =
                ∏ s : {s : Site p // s ≠ layerSite p par (a, 0) ∧ s ≠ layerSite p par (a, 1)}, f s.1 := by
              refine Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1,
                  (Finset.mem_erase.mp hs).1⟩)
                (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
                (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
                (fun _ _ => rfl)
            rw [hbij]
            let s₀' : {s : Site p // s ≠ layerSite p par (a, 0) ∧ s ≠ layerSite p par (a, 1)} :=
              ⟨s₀, hs0_ne0.symm, hs0_ne1.symm⟩
            rw [← Finset.mul_prod_erase Finset.univ (fun s => f s.1) (Finset.mem_univ s₀')]
            rw [← Finset.mul_prod_erase Finset.univ (fun s : {s : Site p // s ≠ layerSite p par (a, 0) ∧ s ≠ layerSite p par (a, 1)} =>
                if s.1 = s₀ then (1 : ℂ) else if u k s.1 = v k s.1 then 1 else 0) (Finset.mem_univ s₀')]
            have hs0_f : f s₀'.1 = pauliMat q (u k s₀) (v k s₀) := by
              dsimp only [f, s₀', P]; simp [e, splitTwoSites, hs0_ne0.symm, hs0_ne1.symm, r₁, r₂]
            rw [hs0_f, ite_eq_left_iff.mpr fun hn => absurd rfl hn, one_mul]; congr 1
            refine Finset.prod_congr rfl fun ⟨s, h0, h1⟩ hs => ?_
            have hne : s ≠ s₀ := fun h => (Finset.mem_erase.mp hs).1 (Subtype.ext h)
            dsimp only [f, P]
            simp only [hne, ↓reduceIte, pauliMat_zero, Matrix.one_apply]
            have hxs : e.symm (x k, r₁ k) s = u k s := by simp [e, splitTwoSites, h0, h1, r₁]
            have hys : e.symm (y k, r₂ k) s = v k s := by simp [e, splitTwoSites, h0, h1, r₂]
            rw [hxs, hys]
          simp_rw [hprod_k, Finset.prod_mul_distrib]
          rw [mul_comm]; congr 1
          by_cases hxy : (fun k : Fin 2 => x ((1 : Equiv.Perm (Fin 2)) k)) = y
          · rw [ite_eq_left_iff.mpr fun hn => absurd hxy hn]
            exact Finset.prod_eq_one fun k _ => ite_eq_left_iff.mpr fun hn =>
              absurd (by simpa [Equiv.Perm.one_apply] using congrFun hxy k) hn
          · rw [ite_eq_right_iff.mpr fun hp' => absurd hp' hxy]
            have hex : ∃ k : Fin 2, x k ≠ y k := by
              by_contra h; push Not at h; exact hxy (funext fun k => by simpa [Equiv.Perm.one_apply] using h k)
            rcases hex with ⟨k₀, hk₀⟩
            exact Finset.prod_eq_zero (Finset.mem_univ k₀) (by simp [hk₀])
        rw [h1, hslice, twirl_smul, twirl_permOp]
        have hback := congrFun (congrFun hslice (fun k => (e (u k)).1)) (fun k => (e (v k)).1)
        simp only [sliceMat, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply] at hback
        exact hback.symm
    exact hsub Rest Finset.Subset.rfl
  rw [hRest_fix]
  dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]; refine congrArg matToEucl ?_
  change localTwirl 2 (layerSite p par (j₀, 0)) (layerSite p par (j₀, 1)) (tensorPow 2 (pauliString P)) = _
  rw [localTwirl_eq_liftTwirl 2 _ _ (layerSite_pair_ne p par j₀)]
  let e := splitTwoSites (layerSite p par (j₀, 0)) (layerSite p par (j₀, 1)) (layerSite_pair_ne p par j₀)
  let b₀ : Bit := ((layerSite p par).symm s₀).2
  have hb₀_cases : b₀ = 0 ∨ b₀ = 1 := by
    have hlt := b₀.isLt
    by_cases h0 : b₀.val = 0
    · left; exact Fin.ext h0
    · right; exact Fin.ext (by omega)
  let a₀ : Fin 4 := if b₀ = 0 then q else 0
  let a₁ : Fin 4 := if b₀ = 1 then q else 0
  have ha_ne : (a₀, a₁) ≠ (0, 0) := by rcases hb₀_cases with hb | hb <;> simp [a₀, a₁, hb, hq]
  have hs0_eq : s₀ = layerSite p par (j₀, b₀) := ((layerSite p par).apply_symm_apply s₀).symm
  ext u v
  let r₁ := fun k => (e (u k)).2
  let r₂ := fun k => (e (v k)).2
  let u01 := fun k => (e (u k)).1
  let v01 := fun k => (e (v k)).1
  have hlhs : liftTwirl 2 e (tensorPow 2 (pauliString P)) u v =
      twirl 2 (Bit × Bit) (sliceMat e r₁ r₂ (tensorPow 2 (pauliString P))) u01 v01 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]; simp only [sliceMat, u01, v01, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
  let cRest : ℂ := ∏ s : {s : Site p // s ≠ layerSite p par (j₀, 0) ∧ s ≠ layerSite p par (j₀, 1)},
    permOp Bit (1 : Equiv.Perm (Fin 2)) (fun k => u k s.1) (fun k => v k s.1)
  have hslice : sliceMat e r₁ r₂ (tensorPow 2 (pauliString P)) = cRest • tensorPow 2 (pauli2 a₀ a₁) := by
    ext x y
    simp only [sliceMat, tensorPow, pauliString, Matrix.smul_apply, smul_eq_mul, pauli2]
    have hP_other : ∀ s : Site p, s ≠ layerSite p par (j₀, 0) → s ≠ layerSite p par (j₀, 1) → P s = 0 := by
      intro s h0 h1
      have hne : s ≠ s₀ := by
        rw [hs0_eq]; rcases hb₀_cases with hb | hb <;> rw [hb]
        · exact h0
        · exact h1
      simp [P, hne]
    have hP0 : P (layerSite p par (j₀, 0)) = a₀ := by
      dsimp only [P, a₀]; rw [hs0_eq]
      rcases hb₀_cases with hb | hb <;> rw [hb]
      · simp
      · simp [layerSite_pair_ne p par j₀]
    have hP1 : P (layerSite p par (j₀, 1)) = a₁ := by
      dsimp only [P, a₁]; rw [hs0_eq]
      rcases hb₀_cases with hb | hb <;> rw [hb]
      · simp [(layerSite_pair_ne p par j₀).symm]
      · simp
    have hprod_k : ∀ k : Fin 2,
        (∏ s : Site p, pauliMat (P s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)) =
        (pauliMat a₀ (x k).1 (y k).1 * pauliMat a₁ (x k).2 (y k).2) *
          ∏ s : {s : Site p // s ≠ layerSite p par (j₀, 0) ∧ s ≠ layerSite p par (j₀, 1)},
            if u k s.1 = v k s.1 then 1 else 0 := by
      intro k
      let f : Site p → ℂ := fun s => pauliMat (P s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)
      change (∏ s : Site p, f s) = _
      rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ (layerSite p par (j₀, 0)))]
      have hm1 : layerSite p par (j₀, 1) ∈ (Finset.univ : Finset (Site p)).erase (layerSite p par (j₀, 0)) :=
        Finset.mem_erase.mpr ⟨(layerSite_pair_ne p par j₀).symm, Finset.mem_univ _⟩
      rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]
      congr 1
      · dsimp only [f]; rw [hP0, hP1]
        have hx0 : e.symm (x k, r₁ k) (layerSite p par (j₀, 0)) = (x k).1 := by simp [e, splitTwoSites]
        have hy0 : e.symm (y k, r₂ k) (layerSite p par (j₀, 0)) = (y k).1 := by simp [e, splitTwoSites]
        have hx1 : e.symm (x k, r₁ k) (layerSite p par (j₀, 1)) = (x k).2 := by
          simp [e, splitTwoSites, (layerSite_pair_ne p par j₀).symm]
        have hy1 : e.symm (y k, r₂ k) (layerSite p par (j₀, 1)) = (y k).2 := by
          simp [e, splitTwoSites, (layerSite_pair_ne p par j₀).symm]
        rw [hx0, hy0, hx1, hy1]
      · refine Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1,
            (Finset.mem_erase.mp hs).1⟩)
          (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
          (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
          (fun s hs => by
            have h1 := (Finset.mem_erase.mp hs).1
            have h0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1
            dsimp only [f]; rw [hP_other s h0 h1, pauliMat_zero, Matrix.one_apply]
            have hxs : e.symm (x k, r₁ k) s = u k s := by simp [e, splitTwoSites, h0, h1, r₁]
            have hys : e.symm (y k, r₂ k) s = v k s := by simp [e, splitTwoSites, h0, h1, r₂]
            rw [hxs, hys])
    simp_rw [hprod_k, Finset.prod_mul_distrib]
    rw [mul_comm]; congr 1
    rw [Finset.prod_comm]
    dsimp only [cRest]
    refine Finset.prod_congr rfl fun ⟨s, h0, h1⟩ _ => ?_
    simp only [permOp, Fin.prod_univ_two]
    by_cases heq0 : u 0 s = v 0 s <;> by_cases heq1 : u 1 s = v 1 s
    · have hf : (fun k : Fin 2 => u k s) = fun k => v k s := by funext k; fin_cases k <;> assumption
      simp [heq0, heq1, hf]
    · have hf : (fun k : Fin 2 => u k s) ≠ fun k => v k s := fun h => heq1 (congrFun h 1)
      simp [heq0, heq1, hf]
    · have hf : (fun k : Fin 2 => u k s) ≠ fun k => v k s := fun h => heq0 (congrFun h 0)
      simp [heq0, heq1, hf]
    · have hf : (fun k : Fin 2 => u k s) ≠ fun k => v k s := fun h => heq0 (congrFun h 0)
      simp [heq0, heq1, hf]
  have htr : Matrix.trace (pauli2 a₀ a₁) = 0 := by
    rw [pauli2_trace]; have h : ¬ (a₀ = 0 ∧ a₁ = 0) := fun h => ha_ne (Prod.ext h.1 h.2); simp [h]
  have hD : 2 ≤ Fintype.card (Bit × Bit) := by decide
  rw [hlhs, hslice, twirl_smul, twirl2_traceless_herm_unitary hD (pauli2 a₀ a₁) htr (pauli2_mul_self a₀ a₁)]
  have hcard : (Fintype.card (Bit × Bit) : ℂ) = 4 := by norm_num
  rw [hcard, hcell_eq]
  -- Match `cRest * permOp (Bit × Bit) 1 u01 v01 = siteOp2 ∅ u v` and `cRest * permOp (Bit × Bit) swap2 u01 v01 = siteOp2 {s0, s1} u v`
  have hsite0 : siteOp2 ∅ u v = cRest * permOp (Bit × Bit) 1 u01 v01 := by
    rw [permOp_bitProd_eq_siteSplitOp]
    dsimp only [siteOp2, cRest, siteSplitOp, u01, v01, e, splitTwoSites, Equiv.coe_fn_mk]
    let f : Site p → ℂ := fun s => permOp Bit 1 (fun k => u k s) (fun k => v k s)
    have : (∏ s : Site p, if s ∈ (∅ : Finset (Site p)) then permOp Bit swap2 (fun k => u k s) (fun k => v k s)
        else f s) = ∏ s : Site p, f s := Finset.prod_congr rfl fun _ _ => by simp
    rw [this, ← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ (layerSite p par (j₀, 0)))]
    have hm1 : layerSite p par (j₀, 1) ∈ (Finset.univ : Finset (Site p)).erase (layerSite p par (j₀, 0)) :=
      Finset.mem_erase.mpr ⟨(layerSite_pair_ne p par j₀).symm, Finset.mem_univ _⟩
    rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]
    have hbij : (∏ s ∈ ((Finset.univ : Finset (Site p)).erase (layerSite p par (j₀, 0))).erase (layerSite p par (j₀, 1)), f s) =
        ∏ s : {s : Site p // s ≠ layerSite p par (j₀, 0) ∧ s ≠ layerSite p par (j₀, 1)}, f s.1 :=
      Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1, (Finset.mem_erase.mp hs).1⟩)
        (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
        (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
        (fun _ _ => rfl)
    rw [hbij]; dsimp only [f]; ring
  have hsite1 : siteOp2 {layerSite p par (j₀, 0), layerSite p par (j₀, 1)} u v =
      cRest * permOp (Bit × Bit) swap2 u01 v01 := by
    rw [permOp_bitProd_eq_siteSplitOp]
    dsimp only [siteOp2, cRest, siteSplitOp, u01, v01, e, splitTwoSites, Equiv.coe_fn_mk]
    let f : Site p → ℂ := fun s =>
      if s ∈ ({layerSite p par (j₀, 0), layerSite p par (j₀, 1)} : Finset (Site p)) then
        permOp Bit swap2 (fun k => u k s) (fun k => v k s)
      else permOp Bit 1 (fun k => u k s) (fun k => v k s)
    change (∏ s : Site p, f s) = _
    rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ (layerSite p par (j₀, 0)))]
    have hm1 : layerSite p par (j₀, 1) ∈ (Finset.univ : Finset (Site p)).erase (layerSite p par (j₀, 0)) :=
      Finset.mem_erase.mpr ⟨(layerSite_pair_ne p par j₀).symm, Finset.mem_univ _⟩
    rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]
    have hbij : (∏ s ∈ ((Finset.univ : Finset (Site p)).erase (layerSite p par (j₀, 0))).erase (layerSite p par (j₀, 1)), f s) =
        ∏ s : {s : Site p // s ≠ layerSite p par (j₀, 0) ∧ s ≠ layerSite p par (j₀, 1)},
          permOp Bit 1 (fun k => u k s.1) (fun k => v k s.1) :=
      Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1, (Finset.mem_erase.mp hs).1⟩)
        (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
        (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
        (fun s hs => by
          have h1 := (Finset.mem_erase.mp hs).1
          have h0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1
          simp [f, h0, h1])
    rw [hbij]; simp only [f, Finset.mem_insert, Finset.mem_singleton, true_or, or_true, ↓reduceIte]; ring
  simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul, hsite0, hsite1]
  ring

/-- Test functional `O(η₁, η₂)` such that `Tr(O * (M ⊗ M)) = |⟨η₁ | M | η₂⟩|²` for Hermitian `M`. -/
def overlapTestMat {p : ℕ} (η₁ η₂ : Basis p → ℂ) :
    Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ :=
  fun y x => η₂ (y 0) * star (η₂ (x 1)) * η₁ (y 1) * star (η₁ (x 0))

lemma trace_overlapTestMat_siteOp2 {p : ℕ} (η₁ η₂ : Basis p → ℂ)
    (h1 : ∑ x : Basis p, ‖η₁ x‖ ^ 2 = 1) (h2 : ∑ x : Basis p, ‖η₂ x‖ ^ 2 = 1)
    (A : Finset (Site p)) :
    0 ≤ (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 A)).re ∧
    (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 A)).re ≤ 1 := by
  let αA := {s : Site p // s ∈ A} → Bit
  let αB := {s : Site p // s ∉ A} → Bit
  let eA : Basis p ≃ αA × αB :=
    { toFun := fun x => (fun s => x s.1, fun s => x s.1)
      invFun := fun q s => if h : s ∈ A then q.1 ⟨s, h⟩ else q.2 ⟨s, h⟩
      left_inv := fun x => by funext s; by_cases h : s ∈ A <;> simp [h]
      right_inv := fun ⟨a, b⟩ => by
        apply Prod.ext
        · funext ⟨s, hs⟩; simp [hs]
        · funext ⟨s, hs⟩; simp [hs] }
  let M : αA → αA → ℂ := fun a b =>
    ∑ c : αB, star (η₁ (eA.symm (a, c))) * η₂ (eA.symm (b, c))
  have htr : Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 A) =
      ∑ a : αA, ∑ b : αA, (((‖M a b‖ ^ 2 : ℝ) : ℂ)) := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, overlapTestMat]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1)
        invFun := fun q k => if k = 0 then q.1 else q.2
        left_inv := fun u => by funext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    simp_rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    rw [← Equiv.sum_comp eA.symm, Fintype.sum_prod_type]
    simp_rw [← Equiv.sum_comp eA.symm, Fintype.sum_prod_type]
    -- Collapse `siteOp2 A` delta conditions on `(x₀, x₁)` vs `(y₀, y₁)`!
    have hdelta : ∀ (a₁ b₁ a₂ b₂ : αA) (c₁ d₁ c₂ d₂ : αB),
        siteOp2 A (e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)))
                  (e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂))) =
        if (a₁ = b₂ ∧ a₂ = b₁) ∧ (c₁ = d₁ ∧ c₂ = d₂) then 1 else 0 := by
      intro a₁ b₁ a₂ b₂ c₁ d₁ c₂ d₂
      dsimp only [siteOp2]
      have hiff : ((a₁ = b₂ ∧ a₂ = b₁) ∧ (c₁ = d₁ ∧ c₂ = d₂)) ↔
          (∀ s : Site p,
            if s ∈ A then
              (fun k : Fin 2 => e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) (swap2 k) s) =
              (fun k : Fin 2 => e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) k s)
            else
              (fun k : Fin 2 => e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) k s) =
              (fun k : Fin 2 => e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) k s)) := by
        have hs0 : swap2 0 = 1 := by decide
        have hs1 : swap2 1 = 0 := by decide
        constructor
        · rintro ⟨⟨rfl, rfl⟩, ⟨rfl, rfl⟩⟩ s
          by_cases hs : s ∈ A
          · simp only [hs, ↓reduceIte]; funext k; fin_cases k <;> simp [hs0, hs1, e2, eA, hs]
          · simp only [hs, ↓reduceIte]; funext k; fin_cases k <;> simp [e2, eA, hs]
        · intro hall
          refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
          · funext ⟨s, hs⟩
            have h := hall s; simp only [hs, ↓reduceIte] at h
            have h1 := congrFun h 1; simpa [hs1, e2, eA, hs] using h1
          · funext ⟨s, hs⟩
            have h := hall s; simp only [hs, ↓reduceIte] at h
            have h0 := congrFun h 0; simpa [hs0, e2, eA, hs] using h0
          · funext ⟨s, hs⟩
            have h := hall s; simp only [hs, ↓reduceIte] at h
            have h0 := congrFun h 0; simpa [e2, eA, hs] using h0
          · funext ⟨s, hs⟩
            have h := hall s; simp only [hs, ↓reduceIte] at h
            have h1 := congrFun h 1; simpa [e2, eA, hs] using h1
      by_cases h : (a₁ = b₂ ∧ a₂ = b₁) ∧ (c₁ = d₁ ∧ c₂ = d₂)
      · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
        refine Finset.prod_eq_one fun s _ => ?_
        have hs := hiff.mp h s
        by_cases hm : s ∈ A <;> simp only [hm, ↓reduceIte, permOp, Equiv.Perm.one_apply] at hs ⊢
        · exact ite_eq_left_iff.mpr fun hn => absurd hs hn
        · exact ite_eq_left_iff.mpr fun hn => absurd hs hn
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
        have hex : ∃ s : Site p, ¬ (if s ∈ A then
            (fun k : Fin 2 => e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) (swap2 k) s) =
            (fun k : Fin 2 => e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) k s)
          else
            (fun k : Fin 2 => e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) k s) =
            (fun k : Fin 2 => e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) k s)) := by
          by_contra hall; push Not at hall; exact h (hiff.mpr hall)
        rcases hex with ⟨s₀, hs₀⟩
        refine Finset.prod_eq_zero (Finset.mem_univ s₀) ?_
        by_cases hm : s₀ ∈ A <;> simp only [hm, ↓reduceIte, permOp, Equiv.Perm.one_apply] at hs₀ ⊢
        · exact ite_eq_right_iff.mpr fun hp => absurd hp hs₀
        · exact ite_eq_right_iff.mpr fun hp => absurd hp hs₀
    simp_rw [hdelta]
    -- Collapse `a₁ = b₂, a₂ = b₁, c₁ = d₁, c₂ = d₂` sums
    have hcoll : ∀ (b₁ : αA) (d₁ : αB) (b₂ : αA) (d₂ : αB),
        (∑ a₁ : αA, ∑ c₁ : αB, ∑ a₂ : αA, ∑ c₂ : αB,
          η₂ (e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) 0) *
          star (η₂ (e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) 1)) *
          η₁ (e2.symm (eA.symm (b₁, d₁), eA.symm (b₂, d₂)) 1) *
          star (η₁ (e2.symm (eA.symm (a₁, c₁), eA.symm (a₂, c₂)) 0)) *
          (if (a₁ = b₂ ∧ a₂ = b₁) ∧ (c₁ = d₁ ∧ c₂ = d₂) then 1 else 0)) =
        η₂ (eA.symm (b₁, d₁)) * star (η₂ (eA.symm (b₁, d₂))) *
          η₁ (eA.symm (b₂, d₂)) * star (η₁ (eA.symm (b₂, d₁))) := by
      intro b₁ d₁ b₂ d₂
      rw [Finset.sum_eq_single b₂]
      · rw [Finset.sum_eq_single d₁]
        · rw [Finset.sum_eq_single b₁]
          · rw [Finset.sum_eq_single d₂]
            · simp [e2]
            · intro c₂ _ hc2; simp [hc2]
            · intro h; exact absurd (Finset.mem_univ d₂) h
          · intro a₂ _ ha2; refine Finset.sum_eq_zero fun _ _ => by simp [ha2]
          · intro h; exact absurd (Finset.mem_univ b₁) h
        · intro c₁ _ hc1; refine Finset.sum_eq_zero fun _ _ => Finset.sum_eq_zero fun _ _ => by simp [hc1]
        · intro h; exact absurd (Finset.mem_univ d₁) h
      · intro a₁ _ ha1
        refine Finset.sum_eq_zero fun _ _ => Finset.sum_eq_zero fun _ _ => Finset.sum_eq_zero fun _ _ => by simp [ha1]
      · intro h; exact absurd (Finset.mem_univ b₂) h
    simp_rw [hcoll]
    -- Regroup sums over `(b₂, b₁)` and `(d₁, d₂)` into `∑ b₂, ∑ b₁, M b₂ b₁ * star (M b₂ b₁)`!
    have hreg : (∑ b₁ : αA, ∑ d₁ : αB, ∑ b₂ : αA, ∑ d₂ : αB,
          η₂ (eA.symm (b₁, d₁)) * star (η₂ (eA.symm (b₁, d₂))) *
            η₁ (eA.symm (b₂, d₂)) * star (η₁ (eA.symm (b₂, d₁)))) =
        ∑ b₂ : αA, ∑ b₁ : αA, M b₂ b₁ * star (M b₂ b₁) := by
      have hstep1 : ∀ (b₁ : αA) (d₁ : αB),
          (∑ b₂ : αA, ∑ d₂ : αB, η₂ (eA.symm (b₁, d₁)) * star (η₂ (eA.symm (b₁, d₂))) *
            η₁ (eA.symm (b₂, d₂)) * star (η₁ (eA.symm (b₂, d₁)))) =
          ∑ b₂ : αA, (star (η₁ (eA.symm (b₂, d₁))) * η₂ (eA.symm (b₁, d₁))) * star (M b₂ b₁) := by
        intro b₁ d₁
        refine Finset.sum_congr rfl fun b₂ _ => ?_
        dsimp only [M]; rw [Complex.star_def, map_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun d₂ _ => ?_
        simp only [map_mul, ← Complex.star_def, star_star]; ring
      simp_rw [hstep1]
      calc _ = ∑ b₁ : αA, ∑ b₂ : αA, ∑ d₁ : αB,
                (star (η₁ (eA.symm (b₂, d₁))) * η₂ (eA.symm (b₁, d₁))) * star (M b₂ b₁) :=
              Finset.sum_congr rfl fun b₁ _ => Finset.sum_comm
        _ = ∑ b₂ : αA, ∑ b₁ : αA, ∑ d₁ : αB,
              (star (η₁ (eA.symm (b₂, d₁))) * η₂ (eA.symm (b₁, d₁))) * star (M b₂ b₁) := Finset.sum_comm
        _ = ∑ b₂ : αA, ∑ b₁ : αA, M b₂ b₁ * star (M b₂ b₁) := by
              refine Finset.sum_congr rfl fun b₂ _ => Finset.sum_congr rfl fun b₁ _ => ?_
              rw [← Finset.sum_mul]
    rw [hreg]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  rw [htr, Complex.re_sum]
  have hre : (∑ a : αA, (∑ b : αA, (((‖M a b‖ ^ 2 : ℝ) : ℂ))).re) = ∑ a : αA, ∑ b : αA, ‖M a b‖ ^ 2 := by
    refine Finset.sum_congr rfl fun a _ => by rw [Complex.re_sum]; refine Finset.sum_congr rfl fun b _ => Complex.ofReal_re _
  rw [hre]
  refine ⟨Finset.sum_nonneg fun a _ => Finset.sum_nonneg fun b _ => sq_nonneg _, ?_⟩
  -- Cauchy-Schwarz for each `(a, b)`: `‖M a b‖^2 ≤ (∑ c, ‖η₁(a,c)‖^2) * (∑ c, ‖η₂(b,c)‖^2)`
  have hcs : ∀ a b : αA, ‖M a b‖ ^ 2 ≤
      (∑ c : αB, ‖η₁ (eA.symm (a, c))‖ ^ 2) * (∑ c : αB, ‖η₂ (eA.symm (b, c))‖ ^ 2) := by
    intro a b
    have h1' : ‖M a b‖ ≤ ∑ c : αB, ‖η₁ (eA.symm (a, c))‖ * ‖η₂ (eA.symm (b, c))‖ := by
      refine le_trans (norm_sum_le _ _) (Finset.sum_le_sum fun c _ => ?_)
      rw [norm_mul, norm_star]
    have h2' := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset αB)
      (fun c => ‖η₁ (eA.symm (a, c))‖) (fun c => ‖η₂ (eA.symm (b, c))‖)
    exact le_trans (pow_le_pow_left₀ (norm_nonneg _) h1' 2) h2'
  calc ∑ a : αA, ∑ b : αA, ‖M a b‖ ^ 2
      ≤ ∑ a : αA, ∑ b : αA, (∑ c : αB, ‖η₁ (eA.symm (a, c))‖ ^ 2) * (∑ c : αB, ‖η₂ (eA.symm (b, c))‖ ^ 2) :=
        Finset.sum_le_sum fun a _ => Finset.sum_le_sum fun b _ => hcs a b
    _ = (∑ a : αA, ∑ c : αB, ‖η₁ (eA.symm (a, c))‖ ^ 2) * (∑ b : αA, ∑ c : αB, ‖η₂ (eA.symm (b, c))‖ ^ 2) := by
        rw [Finset.sum_mul_sum]
    _ = (∑ x : Basis p, ‖η₁ x‖ ^ 2) * (∑ x : Basis p, ‖η₂ x‖ ^ 2) := by
        congr 1
        · symm; rw [← Equiv.sum_comp eA.symm, Fintype.sum_prod_type]
        · symm; rw [← Equiv.sum_comp eA.symm, Fintype.sum_prod_type]
    _ = 1 := by rw [h1, h2, mul_one]

/-- Trace conservation under `layerTwirl 2 par` and `brickworkTwirl 2 par0 d` (both `Tr(·)` and `Tr(S ·)`). -/
lemma trace_layerTwirl_two {p : ℕ} (par : ℕ) (π : Equiv.Perm (Fin 2))
    (X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ) :
    Matrix.trace (permOp (Basis p) π * layerTwirl 2 par X) =
      Matrix.trace (permOp (Basis p) π * X) := by
  have h1 : hsInner (permOp (Basis p) π⁻¹) (layerTwirl 2 par X) = hsInner (permOp (Basis p) π⁻¹) X := by
    have hproj : IsOrthoProj (layerTwirlOp 2 (p := p) par) := layerTwirlOp_isOrthoProj 2 par
    have hsymm := hproj.symm (matToEucl (permOp (Basis p) π⁻¹)) (matToEucl X)
    change inner ℂ (matToEucl (layerTwirl 2 par (permOp (Basis p) π⁻¹))) (matToEucl X) =
      inner ℂ (matToEucl (permOp (Basis p) π⁻¹)) (matToEucl (layerTwirl 2 par X)) at hsymm
    have hfix : layerTwirl 2 par (permOp (Basis p) π⁻¹) = permOp (Basis p) π⁻¹ := by
      have ht := layerTwirl_twirl 2 par (permOp (Basis p) π⁻¹)
      rwa [twirl_permOp] at ht
    rw [hfix, inner_matToEucl, inner_matToEucl] at hsymm
    exact hsymm.symm
  simpa [hsInner, permOp_conjTranspose] using h1

lemma trace_brickworkTwirl_two {p : ℕ} (par0 d : ℕ) (π : Equiv.Perm (Fin 2))
    (X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ) :
    Matrix.trace (permOp (Basis p) π * brickworkTwirl 2 par0 d X) =
      Matrix.trace (permOp (Basis p) π * X) := by
  induction d with
  | zero => rfl
  | succ d ih => rw [brickworkTwirl, trace_layerTwirl_two, ih]

/-- **2-Copy Lemma A (Core Operator Bound)**:
For `1 ≤ p`, `1 ≤ d`, any parity `par0`, any weight-1 Pauli string `Q`, and any unit vectors `η₁, η₂`:
`(Tr(overlapTestMat η₁ η₂ * brickworkTwirl 2 par0 d (Q ⊗ Q))).re ≤ (16 / 25)^d + 2 / 2^n`. -/
theorem two_copy_brickwork_overlap_bound {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    (s₀ : Site p) (q : Fin 4) (hq : q ≠ 0) (η₁ η₂ : Basis p → ℂ)
    (h1 : ∑ x : Basis p, ‖η₁ x‖ ^ 2 = 1) (h2 : ∑ x : Basis p, ‖η₂ x‖ ^ 2 = 1) :
    let P : Site p → Fin 4 := fun s => if s = s₀ then q else 0
    (Matrix.trace (overlapTestMat η₁ η₂ * brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P)))).re ≤
      (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  intro P
  -- Inductively expand `brickworkTwirl 2 par0 d (Q ⊗ Q)` into `α I + β S + ∑ c_I siteOp2 I`
  let Idx := Fin (p + 1) × Fin p
  have hexp : ∀ k : ℕ, 1 ≤ k →
      ∃ (α β : ℝ) (w : Idx → ℝ),
        (∀ x : Idx, 0 ≤ w x) ∧
        (∑ x : Idx, w x) ≤ (4 / 15 : ℝ) * (16 / 25 : ℝ) ^ (k - 1) ∧
        brickworkTwirl 2 par0 k (tensorPow 2 (pauliString P)) =
          (α : ℂ) • siteOp2 ∅ + (β : ℂ) • siteOp2 Finset.univ +
            ∑ x : Idx, (w x : ℂ) • siteOp2 (intervalSet (par0 + k - 1) x.1 (x.2.val + 1)) := by
    intro k hk
    induction k with
    | zero => omega
    | succ k ih =>
      by_cases hk0 : k = 0
      · subst hk0
        let j₀ : Fin (p + 1) := ((layerSite p par0).symm s₀).1
        let x₀ : Idx := (j₀, ⟨0, by omega⟩)
        refine ⟨-1 / 15, 0, fun x => if x = x₀ then 4 / 15 else 0,
          fun x => by dsimp; split_ifs <;> norm_num, ?_, ?_⟩
        · simp only [Nat.add_sub_cancel, pow_zero, mul_one, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
          exact le_rfl
        · simp only [brickworkTwirl, add_zero, Nat.add_sub_cancel]
          rw [layerTwirl2_weight1_pauli par0 s₀ q hq]
          rw [Finset.sum_eq_single x₀]
          · simp only [x₀, j₀, ↓reduceIte, Complex.ofReal_zero, zero_smul, add_zero]
            push_cast; rfl
          · intro x _ hx; simp [hx]
          · intro h; exact absurd (Finset.mem_univ x₀) h
      · have hk1 : 1 ≤ k := by omega
        obtain ⟨α, β, w, hw_nn, hw_sum, hM⟩ := ih hk1
        have hpar_eq : par0 + k = (par0 + k - 1) + 1 := by omega
        let kLof : Fin (p + 1) → Fin (p + 1) := fun st =>
          if (par0 + k - 1) % 2 = 0 then st - 1 else st
        let α' : ℝ := α + ∑ x : Idx, if x.2.val = 0 then (4 / 25 : ℝ) * w x else 0
        let β' : ℝ := β + ∑ x : Idx, if x.2.val + 1 = p then (4 / 25 : ℝ) * w x else 0
        let contrib : Idx → Idx → ℝ := fun x y =>
          (if h1 : 1 ≤ x.2.val then
              if y = (kLof x.1 + 1, ⟨x.2.val - 1, by have := x.2.isLt; omega⟩) then (4 / 25 : ℝ) * w x else 0
            else 0) +
          (if y = (kLof x.1 + 1, x.2) then (4 / 25 : ℝ) * w x else 0) +
          (if y = (kLof x.1, x.2) then (4 / 25 : ℝ) * w x else 0) +
          (if h4 : x.2.val + 1 < p then
              if y = (kLof x.1, ⟨x.2.val + 1, h4⟩) then (4 / 25 : ℝ) * w x else 0
            else 0)
        let w' : Idx → ℝ := fun y => ∑ x : Idx, contrib x y
        have hcontrib_nn : ∀ x y : Idx, 0 ≤ contrib x y := fun x y => by
          dsimp only [contrib]
          have hwx := hw_nn x
          refine add_nonneg (add_nonneg (add_nonneg ?_ ?_) ?_) ?_ <;>
            (split_ifs <;> linarith)
        have hcontrib_sum : ∀ x : Idx, (∑ y : Idx, contrib x y) ≤ (16 / 25 : ℝ) * w x := by
          intro x
          dsimp only [contrib]
          simp only [Finset.sum_add_distrib]
          have hwx := hw_nn x
          have hs1 : (∑ y : Idx, if h1 : 1 ≤ x.2.val then
              if y = (kLof x.1 + 1, ⟨x.2.val - 1, by have := x.2.isLt; omega⟩) then (4 / 25 : ℝ) * w x else 0
              else 0) ≤ (4 / 25 : ℝ) * w x := by
            by_cases h1 : 1 ≤ x.2.val
            · simp [h1]
            · simp [h1]; linarith
          have hs2 : (∑ y : Idx, if y = (kLof x.1 + 1, x.2) then (4 / 25 : ℝ) * w x else 0) = (4 / 25 : ℝ) * w x := by
            simp
          have hs3 : (∑ y : Idx, if y = (kLof x.1, x.2) then (4 / 25 : ℝ) * w x else 0) = (4 / 25 : ℝ) * w x := by
            simp
          have hs4 : (∑ y : Idx, if h4 : x.2.val + 1 < p then
              if y = (kLof x.1, ⟨x.2.val + 1, h4⟩) then (4 / 25 : ℝ) * w x else 0
              else 0) ≤ (4 / 25 : ℝ) * w x := by
            by_cases h4 : x.2.val + 1 < p
            · simp [h4]
            · simp [h4]; linarith
          linarith
        have hterm_eq : ∀ x : Idx,
            (w x : ℂ) • layerTwirl 2 (par0 + k) (siteOp2 (intervalSet (par0 + k - 1) x.1 (x.2.val + 1))) =
            ((if x.2.val = 0 then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 ∅ +
            ((if x.2.val + 1 = p then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 Finset.univ +
            ∑ y : Idx, (contrib x y : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
          intro x
          have hlt := layerTwirl2_intervalSet hp (par0 + k - 1) x.1 (L := x.2.val + 1) (by omega) (by have := x.2.isLt; omega)
          rw [← hpar_eq] at hlt
          rw [hlt]
          simp only [smul_add, smul_smul, Nat.add_sub_cancel]
          have ht1 : ((w x : ℂ) * (4 / 25 : ℂ)) • siteOp2 (intervalSet (par0 + k) (kLof x.1 + 1) x.2.val) =
              ((if x.2.val = 0 then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 ∅ +
              ∑ y : Idx, ((if h1 : 1 ≤ x.2.val then
                if y = (kLof x.1 + 1, ⟨x.2.val - 1, by have := x.2.isLt; omega⟩) then (4 / 25 : ℝ) * w x else 0
                else 0 : ℝ) : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
            by_cases h1 : x.2.val = 0
            · have hn1 : ¬ 1 ≤ x.2.val := by omega
              simp only [h1, hn1, ↓reduceIte, ↓reduceDIte, intervalSet_zero,
                Complex.ofReal_zero, zero_smul, Finset.sum_const_zero, add_zero]
              simp [mul_comm]
            · have h1' : 1 ≤ x.2.val := by omega
              simp only [h1, h1', ↓reduceIte, ↓reduceDIte, Complex.ofReal_zero, zero_smul, zero_add]
              rw [Finset.sum_eq_single (kLof x.1 + 1, ⟨x.2.val - 1, by have := x.2.isLt; omega⟩)]
              · simp only [↓reduceIte, Nat.sub_add_cancel h1']; push_cast; ring_nf
              · intro y _ hy; simp [hy]
              · intro h; exact absurd (Finset.mem_univ _) h
          have ht2 : ((w x : ℂ) * (4 / 25 : ℂ)) • siteOp2 (intervalSet (par0 + k) (kLof x.1 + 1) (x.2.val + 1)) =
              ∑ y : Idx, ((if y = (kLof x.1 + 1, x.2) then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) •
                siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
            rw [Finset.sum_eq_single (kLof x.1 + 1, x.2)]
            · simp; ring_nf
            · intro y _ hy; simp [hy]
            · intro h; exact absurd (Finset.mem_univ _) h
          have ht3 : ((w x : ℂ) * (4 / 25 : ℂ)) • siteOp2 (intervalSet (par0 + k) (kLof x.1) (x.2.val + 1)) =
              ∑ y : Idx, ((if y = (kLof x.1, x.2) then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) •
                siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
            rw [Finset.sum_eq_single (kLof x.1, x.2)]
            · simp; ring_nf
            · intro y _ hy; simp [hy]
            · intro h; exact absurd (Finset.mem_univ _) h
          have ht4 : ((w x : ℂ) * (4 / 25 : ℂ)) • siteOp2 (intervalSet (par0 + k) (kLof x.1) (x.2.val + 1 + 1)) =
              ((if x.2.val + 1 = p then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 Finset.univ +
              ∑ y : Idx, ((if h4 : x.2.val + 1 < p then
                if y = (kLof x.1, ⟨x.2.val + 1, h4⟩) then (4 / 25 : ℝ) * w x else 0
                else 0 : ℝ) : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
            by_cases hp' : x.2.val + 1 = p
            · have hn4 : ¬ x.2.val + 1 < p := by omega
              simp only [hp', hn4, ↓reduceIte, ↓reduceDIte, intervalSet_full,
                Complex.ofReal_zero, zero_smul, Finset.sum_const_zero, add_zero]
              simp [mul_comm]
            · have h4 : x.2.val + 1 < p := by have := x.2.isLt; omega
              simp only [hp', h4, ↓reduceIte, ↓reduceDIte, Complex.ofReal_zero, zero_smul, zero_add]
              rw [Finset.sum_eq_single (kLof x.1, ⟨x.2.val + 1, h4⟩)]
              · simp; ring_nf
              · intro y _ hy; simp [hy]
              · intro h; exact absurd (Finset.mem_univ _) h
          have hsum_c : (∑ y : Idx, (contrib x y : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1))) =
              (∑ y : Idx, ((if h1 : 1 ≤ x.2.val then
                if y = (kLof x.1 + 1, ⟨x.2.val - 1, by have := x.2.isLt; omega⟩) then (4 / 25 : ℝ) * w x else 0
                else 0 : ℝ) : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1))) +
              (∑ y : Idx, ((if y = (kLof x.1 + 1, x.2) then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) •
                siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1))) +
              (∑ y : Idx, ((if y = (kLof x.1, x.2) then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) •
                siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1))) +
              (∑ y : Idx, ((if h4 : x.2.val + 1 < p then
                if y = (kLof x.1, ⟨x.2.val + 1, h4⟩) then (4 / 25 : ℝ) * w x else 0
                else 0 : ℝ) : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1))) := by
            simp only [← Finset.sum_add_distrib]
            refine Finset.sum_congr rfl fun y _ => ?_
            dsimp only [contrib]; push_cast; simp only [add_smul]
          rw [ht1, ht2, ht3, ht4, hsum_c]; abel
        refine ⟨α', β', w', fun y => Finset.sum_nonneg fun x _ => hcontrib_nn x y, ?_, ?_⟩
        · calc ∑ y : Idx, w' y = ∑ x : Idx, ∑ y : Idx, contrib x y := Finset.sum_comm
            _ ≤ ∑ x : Idx, (16 / 25 : ℝ) * w x := Finset.sum_le_sum fun x _ => hcontrib_sum x
            _ = (16 / 25 : ℝ) * ∑ x : Idx, w x := (Finset.mul_sum _ _ _).symm
            _ ≤ (16 / 25 : ℝ) * ((4 / 15 : ℝ) * (16 / 25 : ℝ) ^ (k - 1)) :=
                mul_le_mul_of_nonneg_left hw_sum (by norm_num)
            _ = (4 / 15 : ℝ) * (16 / 25 : ℝ) ^ (k + 1 - 1) := by
                have hk_eq : k + 1 - 1 = (k - 1) + 1 := by omega
                rw [hk_eq, pow_succ]; ring
        · dsimp only [brickworkTwirl]
          rw [hM, layerTwirl_add, layerTwirl_add, layerTwirl_smul, layerTwirl_smul]
          have hlin_sum : layerTwirl 2 (par0 + k)
              (∑ x : Idx, (w x : ℂ) • siteOp2 (intervalSet (par0 + k - 1) x.1 (x.2.val + 1))) =
              ∑ x : Idx, (w x : ℂ) • layerTwirl 2 (par0 + k) (siteOp2 (intervalSet (par0 + k - 1) x.1 (x.2.val + 1))) := by
            have h1 := map_sum (layerTwirlLin 2 (par0 + k))
              (fun x : Idx => (w x : ℂ) • siteOp2 (intervalSet (par0 + k - 1) x.1 (x.2.val + 1))) Finset.univ
            change layerTwirl 2 (par0 + k) _ = _ at h1
            rw [h1]
            exact Finset.sum_congr rfl fun x _ => layerTwirl_smul 2 (par0 + k) _ _
          have hfix0 : layerTwirl 2 (par0 + k) (siteOp2 (p := p) ∅) = siteOp2 ∅ := by
            rw [siteOp2_empty]; have h := layerTwirl_twirl 2 (par0 + k) (permOp (Basis p) 1); rwa [twirl_permOp] at h
          have hfix1 : layerTwirl 2 (par0 + k) (siteOp2 (p := p) Finset.univ) = siteOp2 Finset.univ := by
            rw [siteOp2_univ]; have h := layerTwirl_twirl 2 (par0 + k) (permOp (Basis p) swap2); rwa [twirl_permOp] at h
          rw [hfix0, hfix1, hlin_sum]
          simp_rw [hterm_eq, Finset.sum_add_distrib]
          have hα : ((α' : ℂ)) • siteOp2 (p := p) ∅ =
              (α : ℂ) • siteOp2 ∅ + ∑ x : Idx, ((if x.2.val = 0 then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 ∅ := by
            dsimp only [α']; push_cast; rw [add_smul, Finset.sum_smul]
          have hβ : ((β' : ℂ)) • siteOp2 (p := p) Finset.univ =
              (β : ℂ) • siteOp2 Finset.univ + ∑ x : Idx, ((if x.2.val + 1 = p then (4 / 25 : ℝ) * w x else 0 : ℝ) : ℂ) • siteOp2 Finset.univ := by
            dsimp only [β']; push_cast; rw [add_smul, Finset.sum_smul]
          have hw' : (∑ y : Idx, (w' y : ℂ) • siteOp2 (intervalSet (par0 + (k + 1) - 1) y.1 (y.2.val + 1))) =
              ∑ x : Idx, ∑ y : Idx, (contrib x y : ℂ) • siteOp2 (intervalSet (par0 + k) y.1 (y.2.val + 1)) := by
            have hk_eq : par0 + (k + 1) - 1 = par0 + k := by omega
            rw [hk_eq, Finset.sum_comm]
            refine Finset.sum_congr rfl fun y _ => ?_
            dsimp only [w']; push_cast; rw [Finset.sum_smul]
          rw [hα, hβ, hw']; abel
  obtain ⟨α, β, w, hw_nn, hw_sum, hM⟩ := hexp d hd
  -- Exact trace conservation (`Tr(M_d) = 0` and `Tr(S M_d) = 2^n`) proves `α ≤ 0` and `β ≤ 2 / 2^n`!
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hD_ge4 : (4 : ℝ) ≤ D := by
    have hsc : 2 ≤ siteCount p := by unfold siteCount; omega
    calc (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
      _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) hsc
  have hQ_ne : P ≠ 0 := fun h => hq (by simpa [P] using congrFun h s₀)
  have htr1 : Matrix.trace (brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P))) = 0 := by
    have hc := trace_brickworkTwirl_two par0 d 1 (tensorPow 2 (pauliString P))
    rw [permOp_one, Matrix.one_mul, Matrix.one_mul] at hc
    rw [hc]
    simp only [Matrix.trace, Matrix.diag, tensorPow, Fin.prod_univ_two]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1), invFun := fun q k => if k = 0 then q.1 else q.2,
        left_inv := fun u => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    have hprod : ∀ a b : Basis p,
        pauliString P (e2.symm (a, b) 0) (e2.symm (a, b) 0) *
        pauliString P (e2.symm (a, b) 1) (e2.symm (a, b) 1) = pauliString P a a * pauliString P b b :=
      fun _ _ => rfl
    simp_rw [hprod, ← Finset.mul_sum, ← Finset.sum_mul]
    have ht : (∑ a : Basis p, pauliString P a a) = 0 := by
      have := pauliString_trace P; simp [hQ_ne] at this; exact this
    rw [ht, zero_mul]
  have htr2 : Matrix.trace (permOp (Basis p) swap2 * brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P))) = (D : ℂ) := by
    have hc := trace_brickworkTwirl_two par0 d swap2 (tensorPow 2 (pauliString P))
    rw [hc]
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, permOp, tensorPow, Fin.prod_univ_two]
    have hinner : ∀ u : Fin 2 → Basis p,
        (∑ v : Fin 2 → Basis p, (if (fun k => u (swap2 k)) = v then (1 : ℂ) else 0) *
          (pauliString P (v 0) (u 0) * pauliString P (v 1) (u 1))) =
        pauliString P (u 1) (u 0) * pauliString P (u 0) (u 1) := by
      intro u; rw [Finset.sum_eq_single (fun k => u (swap2 k))]
      · have hs0 : swap2 0 = 1 := by decide
        have hs1 : swap2 1 = 0 := by decide
        simp [hs0, hs1]
      · intro v _ hv; simp [hv.symm]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hinner]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1), invFun := fun q k => if k = 0 then q.1 else q.2,
        left_inv := fun u => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    have htr_sq : (∑ a : Basis p, ∑ b : Basis p, pauliString P b a * pauliString P a b) =
        Matrix.trace (pauliString P * pauliString P) := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]; rw [Finset.sum_comm]
    change (∑ a : Basis p, ∑ b : Basis p, pauliString P b a * pauliString P a b) = _
    rw [htr_sq, pauliString_mul_self, Matrix.trace_one, Fintype.card_pi, Finset.prod_const,
      Finset.card_univ, Fintype.card_fin, Fintype.card_fin]
    dsimp only [D]; push_cast; rfl
  -- Evaluate `htr1` and `htr2` on the `hM` expansion!
  let t1 : Finset (Site p) → ℝ := fun A => ∏ s : Site p, if s ∈ A then (2 : ℝ) else 4
  let t2 : Finset (Site p) → ℝ := fun A => ∏ s : Site p, if s ∈ A then (4 : ℝ) else 2
  have ht1_empty : t1 ∅ = D ^ 2 := by
    dsimp only [t1, D]
    simp only [Finset.notMem_empty, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
    rw [h4, ← pow_mul, mul_comm 2, pow_mul]
  have ht1_univ : t1 Finset.univ = D := by
    dsimp only [t1, D]
    simp only [Finset.mem_univ, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  have ht2_empty : t2 ∅ = D := by
    dsimp only [t2, D]
    simp only [Finset.notMem_empty, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  have ht2_univ : t2 Finset.univ = D ^ 2 := by
    dsimp only [t2, D]
    simp only [Finset.mem_univ, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
    rw [h4, ← pow_mul, mul_comm 2, pow_mul]
  have hprod_t1 : ∀ A : Finset (Site p), (Matrix.trace (siteOp2 A)).re = t1 A := by
    intro A; rw [trace_siteOp2]
    have hcast : (∏ s : Site p, if s ∈ A then (2 : ℂ) else 4) = ((t1 A : ℝ) : ℂ) := by
      dsimp only [t1]; push_cast; refine Finset.prod_congr rfl fun s _ => by split_ifs <;> norm_num
    rw [hcast, Complex.ofReal_re]
  have hprod_t2 : ∀ A : Finset (Site p), (Matrix.trace (permOp (Basis p) swap2 * siteOp2 A)).re = t2 A := by
    intro A; rw [trace_swap_mul_siteOp2]
    have hcast : (∏ s : Site p, if s ∈ A then (4 : ℂ) else 2) = ((t2 A : ℝ) : ℂ) := by
      dsimp only [t2]; push_cast; refine Finset.prod_congr rfl fun s _ => by split_ifs <;> norm_num
    rw [hcast, Complex.ofReal_re]
  have heq1 : D ^ 2 * α + D * β + ∑ x : Idx, w x * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) = 0 := by
    have hre := congrArg Complex.re htr1
    rw [hM, Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul,
      Matrix.trace_sum] at hre
    simp only [smul_eq_mul, Complex.add_re, Complex.re_sum, Complex.zero_re] at hre
    have hmul_re : ∀ (r : ℝ) (z : ℂ), ((r : ℂ) * z).re = r * z.re := fun r z => by simp
    simp only [hmul_re, Matrix.trace_smul, smul_eq_mul, hprod_t1, ht1_empty, ht1_univ] at hre
    linarith
  have heq2 : D * α + D ^ 2 * β + ∑ x : Idx, w x * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) = D := by
    have hre := congrArg Complex.re htr2
    rw [hM, Matrix.mul_add, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, Matrix.mul_sum,
      Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_sum] at hre
    simp only [smul_eq_mul, Complex.add_re, Complex.re_sum, Complex.ofReal_re] at hre
    have hmul_re : ∀ (r : ℝ) (z : ℂ), ((r : ℂ) * z).re = r * z.re := fun r z => by simp
    simp only [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, hmul_re, hprod_t2, ht2_empty, ht2_univ] at hre
    linarith
  have hprod_le : ∀ (f g : Site p → ℝ), (∀ s, 0 ≤ f s) → (∀ s, f s ≤ g s) →
      (∏ s : Site p, f s) ≤ ∏ s : Site p, g s := by
    intro f g hf hfg
    have hS : ∀ S : Finset (Site p), (∏ s ∈ S, f s) ≤ ∏ s ∈ S, g s := fun S => by
      induction S using Finset.induction_on with
      | empty => simp
      | @insert a S ha ih =>
        rw [Finset.prod_insert ha, Finset.prod_insert ha]
        exact mul_le_mul (hfg a) ih (Finset.prod_nonneg fun s _ => hf s) (le_trans (hf a) (hfg a))
    exact hS Finset.univ
  have ht_ineq1 : ∀ A : Finset (Site p), t1 A ≤ D * t2 A := by
    intro A
    have hDprod : D = ∏ _s : Site p, (2 : ℝ) := by
      dsimp only [D]; simp [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    rw [hDprod]; dsimp only [t1, t2]; rw [← Finset.prod_mul_distrib]
    exact hprod_le _ _ (fun s => by split_ifs <;> norm_num) (fun s => by split_ifs <;> norm_num)
  have ht_ineq2 : ∀ A : Finset (Site p), t2 A ≤ D * t1 A := by
    intro A
    have hDprod : D = ∏ _s : Site p, (2 : ℝ) := by
      dsimp only [D]; simp [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    rw [hDprod]; dsimp only [t1, t2]; rw [← Finset.prod_mul_distrib]
    exact hprod_le _ _ (fun s => by split_ifs <;> norm_num) (fun s => by split_ifs <;> norm_num)
  have hα_le : α ≤ 0 := by
    have hsum_nn : 0 ≤ ∑ x : Idx, w x * (D * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
        t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) :=
      Finset.sum_nonneg fun x _ => mul_nonneg (hw_nn x) (sub_nonneg.mpr (ht_ineq2 _))
    have hcomb : (D ^ 3 - D) * α + ∑ x : Idx, w x * (D * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
        t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) = -D := by
      have h1' : D * (D ^ 2 * α + D * β + ∑ x : Idx, w x * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) = 0 := by
        rw [heq1, mul_zero]
      have hdist : ∑ x : Idx, w x * (D * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
          t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) =
          D * (∑ x : Idx, w x * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) -
          ∑ x : Idx, w x * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) := by
        rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun x _ => by ring
      linarith
    have hpos : 0 < D ^ 3 - D := by nlinarith
    nlinarith
  have hβ_le : β ≤ 2 / D := by
    have hsum_nn : 0 ≤ ∑ x : Idx, w x * (D * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
        t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) :=
      Finset.sum_nonneg fun x _ => mul_nonneg (hw_nn x) (sub_nonneg.mpr (ht_ineq1 _))
    have hcomb : (D ^ 3 - D) * β + ∑ x : Idx, w x * (D * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
        t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) = D ^ 2 := by
      have h2' : D * (D * α + D ^ 2 * β + ∑ x : Idx, w x * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) = D ^ 2 := by
        rw [heq2]; ring
      have hdist : ∑ x : Idx, w x * (D * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) -
          t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) =
          D * (∑ x : Idx, w x * t2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))) -
          ∑ x : Idx, w x * t1 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)) := by
        rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun x _ => by ring
      linarith
    have hβ_bound : (D ^ 3 - D) * β ≤ D ^ 2 := by linarith
    have hDpos : 0 < D := by linarith
    have hD2 : D ^ 3 ≤ 2 * (D ^ 3 - D) := by nlinarith
    have hβ_nn : β * D ≤ 2 := by nlinarith
    exact (le_div_iff₀ hDpos).mpr hβ_nn
  -- Pair `hM` with `overlapTestMat η₁ η₂` and apply `trace_overlapTestMat_siteOp2`!
  rw [hM, Matrix.mul_add, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, Matrix.mul_sum,
    Matrix.trace_add, Matrix.trace_add, Matrix.trace_smul, Matrix.trace_smul, Matrix.trace_sum]
  simp only [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, Complex.add_re, Complex.re_sum]
  have hmul_re : ∀ (r : ℝ) (z : ℂ), ((r : ℂ) * z).re = r * z.re := fun r z => by simp
  simp only [hmul_re]
  have hO0 := trace_overlapTestMat_siteOp2 η₁ η₂ h1 h2 ∅
  have hO1 := trace_overlapTestMat_siteOp2 η₁ η₂ h1 h2 Finset.univ
  have hO_int : ∀ x : Idx,
      w x * (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)))).re ≤ w x := by
    intro x
    have hOx := trace_overlapTestMat_siteOp2 η₁ η₂ h1 h2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1))
    nlinarith [hw_nn x]
  have hterm0 : α * (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 ∅)).re ≤ 0 :=
    mul_nonpos_of_nonpos_of_nonneg hα_le hO0.1
  have hterm1 : β * (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 Finset.univ)).re ≤ 2 / D := by
    by_cases hβ0 : 0 ≤ β
    · calc β * (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 Finset.univ)).re
          ≤ β * 1 := mul_le_mul_of_nonneg_left hO1.2 hβ0
        _ ≤ 2 / D := by linarith
    · have hneg : β * (Matrix.trace (overlapTestMat η₁ η₂ * siteOp2 Finset.univ)).re ≤ 0 :=
        mul_nonpos_of_nonpos_of_nonneg (le_of_not_ge hβ0) hO1.1
      have hpos : 0 ≤ 2 / D := by positivity
      linarith
  have hterm2 : (∑ x : Idx, w x * (Matrix.trace (overlapTestMat η₁ η₂ *
      siteOp2 (intervalSet (par0 + d - 1) x.1 (x.2.val + 1)))).re) ≤ (16 / 25 : ℝ) ^ d := by
    calc _ ≤ ∑ x : Idx, w x := Finset.sum_le_sum fun x _ => hO_int x
      _ ≤ (4 / 15 : ℝ) * (16 / 25 : ℝ) ^ (d - 1) := hw_sum
      _ ≤ (16 / 25 : ℝ) ^ d := by
          have hd_eq : d = (d - 1) + 1 := by omega
          conv_rhs => rw [hd_eq, pow_succ]
          have hpow_nn : 0 ≤ (16 / 25 : ℝ) ^ (d - 1) := by positivity
          nlinarith
  linarith

/-- **2-Copy Lemma A (Backward Circuit Integral)**:
`E_{U}[|⟨η₁ | Uᴴ Q U | η₂⟩|²] ≤ (16 / 25)^d + 2 / 2^n`. -/
theorem two_copy_overlap_bound_backward {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    (s₀ : Site p) (q : Fin 4) (hq : q ≠ 0) (η₁ η₂ : Basis p → ℂ)
    (h1 : ∑ x : Basis p, ‖η₁ x‖ ^ 2 = 1) (h2 : ∑ x : Basis p, ‖η₂ x‖ ^ 2 = 1) :
    let P : Site p → Fin 4 := fun s => if s = s₀ then q else 0
    (∫ U : Circuit p d,
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (η₁ x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x y * η₂ y‖ ^ 2
      ∂(circuitLaw p d : Measure (Circuit p d))) ≤
      (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  intro P
  -- Express integrand as `(Tr(overlapTestMat η₁ η₂ * ((Uᴴ Q U) ⊗ (Uᴴ Q U)))).re`!
  have hpt : ∀ U : Circuit p d,
      ((‖∑ x : Basis p, ∑ y : Basis p,
          star (η₁ x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x y * η₂ y‖ ^ 2 : ℝ) : ℂ) =
      Matrix.trace (overlapTestMat η₁ η₂ *
        ((tensorPow 2 (subCircuitOp par0 d U))ᴴ * tensorPow 2 (pauliString P) *
          tensorPow 2 (subCircuitOp par0 d U))) := by
    intro U
    let M := (subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U
    have hM_herm : Mᴴ = M := by
      dsimp only [M]; rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
        Matrix.conjTranspose_conjTranspose, pauliString_conjTranspose, Matrix.mul_assoc]
    have hten : (tensorPow 2 (subCircuitOp par0 d U))ᴴ * tensorPow 2 (pauliString P) *
        tensorPow 2 (subCircuitOp par0 d U) = tensorPow 2 M := by
      rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
    rw [hten]
    set z : ℂ := ∑ x : Basis p, ∑ y : Basis p, star (η₁ x) * M x y * η₂ y
    have hconj : star z = ∑ x : Basis p, ∑ y : Basis p, star (η₂ x) * M x y * η₁ y := by
      dsimp only [z]
      rw [Complex.star_def, map_sum]
      calc _ = ∑ y : Basis p, ∑ x : Basis p, star (star (η₁ y) * M y x * η₂ x) := by
              refine Finset.sum_congr rfl fun y _ => by rw [map_sum]; rfl
        _ = ∑ x : Basis p, ∑ y : Basis p, star (star (η₁ y) * M y x * η₂ x) := Finset.sum_comm
        _ = _ := by
              refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
              have hMxy : star (M y x) = M x y := by
                have := congrFun (congrFun hM_herm x) y; simpa [Matrix.conjTranspose_apply] using this
              simp only [star_mul', star_star, hMxy, ← Complex.star_def]; ring
    have hnorm : ((‖z‖ ^ 2 : ℝ) : ℂ) = z * star z := by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [hnorm, hconj]
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, overlapTestMat, tensorPow, Fin.prod_univ_two]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1), invFun := fun q k => if k = 0 then q.1 else q.2,
        left_inv := fun u => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    simp_rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    dsimp only [z]
    rw [Finset.sum_mul]
    calc _ = ∑ x₀ : Basis p, ∑ y₀ : Basis p, ∑ x₁ : Basis p, ∑ y₁ : Basis p,
              (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) := by
            refine Finset.sum_congr rfl fun x₀ _ => ?_
            rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun y₀ _ => ?_
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun x₁ _ => Finset.mul_sum _ _ _
      _ = ∑ y₀ : Basis p, ∑ y₁ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p,
            η₂ y₀ * star (η₂ x₁) * η₁ y₁ * star (η₁ x₀) * (M x₀ y₀ * M x₁ y₁) := by
            calc _ = ∑ y₀ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p, ∑ y₁ : Basis p,
                      (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) := Finset.sum_comm
              _ = ∑ y₀ : Basis p, ∑ x₀ : Basis p, ∑ y₁ : Basis p, ∑ x₁ : Basis p,
                    (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) :=
                  Finset.sum_congr rfl fun y₀ _ => Finset.sum_congr rfl fun x₀ _ => Finset.sum_comm
              _ = ∑ y₀ : Basis p, ∑ y₁ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p,
                    (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) :=
                  Finset.sum_congr rfl fun y₀ _ => Finset.sum_comm
              _ = _ := Finset.sum_congr rfl fun y₀ _ => Finset.sum_congr rfl fun y₁ _ =>
                  Finset.sum_congr rfl fun x₀ _ => Finset.sum_congr rfl fun x₁ _ => by ring
  have hint : ∀ x y : Fin 2 → Basis p, Integrable (fun U : Circuit p d =>
      ((tensorPow 2 (subCircuitOp par0 d U))ᴴ * tensorPow 2 (pauliString P) *
        tensorPow 2 (subCircuitOp par0 d U)) x y) (circuitLaw p d : Measure (Circuit p d)) := by
    intro x y
    have hT := (tensorPow_continuous 2).comp (continuous_subCircuitOp (p := p) par0 d)
    exact ((continuous_apply y).comp ((continuous_apply x).comp
      ((hT.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => tensorPow 2 (pauliString P))).matrix_mul hT))).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
  have hint_real : Integrable (fun U : Circuit p d =>
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (η₁ x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x y * η₂ y‖ ^ 2)
      (circuitLaw p d : Measure (Circuit p d)) := by
    have hM : Continuous (fun U : Circuit p d =>
        (subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) :=
      ((continuous_subCircuitOp par0 d).matrix_conjTranspose.matrix_mul continuous_const).matrix_mul
        (continuous_subCircuitOp par0 d)
    have hC : Continuous (fun U : Circuit p d =>
        ‖∑ x : Basis p, ∑ y : Basis p, star (η₁ x) *
          ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x y * η₂ y‖ ^ 2) :=
      ((continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        (continuous_const.mul ((continuous_apply y).comp ((continuous_apply x).comp hM))).mul continuous_const).norm).pow 2
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hEq : ((∫ U : Circuit p d,
        ‖∑ x : Basis p, ∑ y : Basis p,
          star (η₁ x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x y * η₂ y‖ ^ 2
        ∂(circuitLaw p d : Measure (Circuit p d)) : ℝ) : ℂ) =
      Matrix.trace (overlapTestMat η₁ η₂ *
        brickworkTwirl 2 (par0 + d + 1) d (tensorPow 2 (pauliString P))) := by
    rw [ofReal_integral, integral_congr_ae (Filter.Eventually.of_forall hpt)]
    let M0 : (Fin 2 → Basis p) → (Fin 2 → Basis p) → ℂ := fun y x => overlapTestMat η₁ η₂ y x
    have htr_F : ∀ A : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
        Matrix.trace (overlapTestMat η₁ η₂ * A) = ∑ y : Fin 2 → Basis p, ∑ x : Fin 2 → Basis p,
          M0 y x * A x y := fun A => by
      simp [M0, Matrix.trace, Matrix.diag, Matrix.mul_apply]
    simp_rw [htr_F]
    rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [integral_finsetSum _ fun x _ => (hint x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [integral_const_mul, brickworkTwirl_eq_integral_backward 2 par0 d (tensorPow 2 (pauliString P)) x y]
  have hre := congrArg Complex.re hEq
  rw [Complex.ofReal_re] at hre
  rw [hre]
  exact two_copy_brickwork_overlap_bound hp (par0 + d + 1) d hd s₀ q hq η₁ η₂ h1 h2

/-- **2-Copy Lemma A (Forward Circuit Integral)**:
`E_{U}[|⟨η₁ | U Q Uᴴ | η₂⟩|²] ≤ (16 / 25)^d + 2 / 2^n`. -/
theorem two_copy_overlap_bound_forward {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    (s₀ : Site p) (q : Fin 4) (hq : q ≠ 0) (η₁ η₂ : Basis p → ℂ)
    (h1 : ∑ x : Basis p, ‖η₁ x‖ ^ 2 = 1) (h2 : ∑ x : Basis p, ‖η₂ x‖ ^ 2 = 1) :
    let P : Site p → Fin 4 := fun s => if s = s₀ then q else 0
    (∫ U : Circuit p d,
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (η₁ x) * (subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) x y * η₂ y‖ ^ 2
      ∂(circuitLaw p d : Measure (Circuit p d))) ≤
      (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  intro P
  have hpt : ∀ U : Circuit p d,
      ((‖∑ x : Basis p, ∑ y : Basis p,
          star (η₁ x) * (subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) x y * η₂ y‖ ^ 2 : ℝ) : ℂ) =
      Matrix.trace (overlapTestMat η₁ η₂ *
        (tensorPow 2 (subCircuitOp par0 d U) * tensorPow 2 (pauliString P) *
          (tensorPow 2 (subCircuitOp par0 d U))ᴴ)) := by
    intro U
    let M := subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ
    have hM_herm : Mᴴ = M := by
      dsimp only [M]; rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
        Matrix.conjTranspose_conjTranspose, pauliString_conjTranspose, Matrix.mul_assoc]
    have hten : tensorPow 2 (subCircuitOp par0 d U) * tensorPow 2 (pauliString P) *
        (tensorPow 2 (subCircuitOp par0 d U))ᴴ = tensorPow 2 M := by
      rw [tensorPow_conjTranspose, ← tensorPow_mul, ← tensorPow_mul]
    rw [hten]
    set z : ℂ := ∑ x : Basis p, ∑ y : Basis p, star (η₁ x) * M x y * η₂ y
    have hconj : star z = ∑ x : Basis p, ∑ y : Basis p, star (η₂ x) * M x y * η₁ y := by
      dsimp only [z]
      rw [Complex.star_def, map_sum]
      calc _ = ∑ y : Basis p, ∑ x : Basis p, star (star (η₁ y) * M y x * η₂ x) :=
              Finset.sum_congr rfl fun y _ => by rw [map_sum]; rfl
        _ = ∑ x : Basis p, ∑ y : Basis p, star (star (η₁ y) * M y x * η₂ x) := Finset.sum_comm
        _ = _ := Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => by
              have hMxy : star (M y x) = M x y := by
                have := congrFun (congrFun hM_herm x) y; simpa [Matrix.conjTranspose_apply] using this
              simp only [star_mul', star_star, hMxy, ← Complex.star_def]; ring
    have hnorm : ((‖z‖ ^ 2 : ℝ) : ℂ) = z * star z := by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [hnorm, hconj]
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, overlapTestMat, tensorPow, Fin.prod_univ_two]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1), invFun := fun q k => if k = 0 then q.1 else q.2,
        left_inv := fun u => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    simp_rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    dsimp only [z]
    rw [Finset.sum_mul]
    calc _ = ∑ x₀ : Basis p, ∑ y₀ : Basis p, ∑ x₁ : Basis p, ∑ y₁ : Basis p,
              (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) := by
            refine Finset.sum_congr rfl fun x₀ _ => ?_
            rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun y₀ _ => ?_
            rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun x₁ _ => Finset.mul_sum _ _ _
      _ = ∑ y₀ : Basis p, ∑ y₁ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p,
            η₂ y₀ * star (η₂ x₁) * η₁ y₁ * star (η₁ x₀) * (M x₀ y₀ * M x₁ y₁) := by
            calc _ = ∑ y₀ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p, ∑ y₁ : Basis p,
                      (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) := Finset.sum_comm
              _ = ∑ y₀ : Basis p, ∑ x₀ : Basis p, ∑ y₁ : Basis p, ∑ x₁ : Basis p,
                    (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) :=
                  Finset.sum_congr rfl fun y₀ _ => Finset.sum_congr rfl fun x₀ _ => Finset.sum_comm
              _ = ∑ y₀ : Basis p, ∑ y₁ : Basis p, ∑ x₀ : Basis p, ∑ x₁ : Basis p,
                    (star (η₁ x₀) * M x₀ y₀ * η₂ y₀) * (star (η₂ x₁) * M x₁ y₁ * η₁ y₁) :=
                  Finset.sum_congr rfl fun y₀ _ => Finset.sum_comm
              _ = _ := Finset.sum_congr rfl fun y₀ _ => Finset.sum_congr rfl fun y₁ _ =>
                  Finset.sum_congr rfl fun x₀ _ => Finset.sum_congr rfl fun x₁ _ => by ring
  have hint : ∀ x y : Fin 2 → Basis p, Integrable (fun U : Circuit p d =>
      (tensorPow 2 (subCircuitOp par0 d U) * tensorPow 2 (pauliString P) *
        (tensorPow 2 (subCircuitOp par0 d U))ᴴ) x y) (circuitLaw p d : Measure (Circuit p d)) := by
    intro x y
    have hT := (tensorPow_continuous 2).comp (continuous_subCircuitOp (p := p) par0 d)
    exact ((continuous_apply y).comp ((continuous_apply x).comp
      ((hT.matrix_mul (continuous_const : Continuous fun _ => tensorPow 2 (pauliString P))).matrix_mul hT.matrix_conjTranspose))).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
  have hint_real : Integrable (fun U : Circuit p d =>
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (η₁ x) * (subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) x y * η₂ y‖ ^ 2)
      (circuitLaw p d : Measure (Circuit p d)) := by
    have hM : Continuous (fun U : Circuit p d =>
        subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) :=
      ((continuous_subCircuitOp par0 d).matrix_mul continuous_const).matrix_mul
        (continuous_subCircuitOp par0 d).matrix_conjTranspose
    have hC : Continuous (fun U : Circuit p d =>
        ‖∑ x : Basis p, ∑ y : Basis p, star (η₁ x) *
          (subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) x y * η₂ y‖ ^ 2) :=
      ((continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        (continuous_const.mul ((continuous_apply y).comp ((continuous_apply x).comp hM))).mul continuous_const).norm).pow 2
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hEq : ((∫ U : Circuit p d,
        ‖∑ x : Basis p, ∑ y : Basis p,
          star (η₁ x) * (subCircuitOp par0 d U * pauliString P * (subCircuitOp par0 d U)ᴴ) x y * η₂ y‖ ^ 2
        ∂(circuitLaw p d : Measure (Circuit p d)) : ℝ) : ℂ) =
      Matrix.trace (overlapTestMat η₁ η₂ *
        brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P))) := by
    rw [ofReal_integral, integral_congr_ae (Filter.Eventually.of_forall hpt)]
    let M0 : (Fin 2 → Basis p) → (Fin 2 → Basis p) → ℂ := fun y x => overlapTestMat η₁ η₂ y x
    have htr_F : ∀ A : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
        Matrix.trace (overlapTestMat η₁ η₂ * A) = ∑ y : Fin 2 → Basis p, ∑ x : Fin 2 → Basis p,
          M0 y x * A x y := fun A => by
      simp [M0, Matrix.trace, Matrix.diag, Matrix.mul_apply]
    simp_rw [htr_F]
    rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [integral_finsetSum _ fun x _ => (hint x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [integral_const_mul, brickworkTwirl_eq_integral_forward 2 par0 d (tensorPow 2 (pauliString P)) x y]
  have hre := congrArg Complex.re hEq
  rw [Complex.ofReal_re] at hre
  rw [hre]
  exact two_copy_brickwork_overlap_bound hp par0 d hd s₀ q hq η₁ η₂ h1 h2

/-- **2-Copy Lemma B2 (Trace-Pauli Bound — 6-line Cauchy-Schwarz corollary of Lemma A)**:
For any unitary `B'`, depth `d ≥ 1`, and weight-1 Pauli `Q`:
`E_U[|(1/D) Tr(U B' Uᴴ Q)|²] ≤ (16 / 25)^d + 2 / 2^n`. -/
theorem two_copy_trace_pauli_bound {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    (s₀ : Site p) (q : Fin 4) (hq : q ≠ 0) (B' : UnitaryGroup (Basis p)) :
    let P : Site p → Fin 4 := fun s => if s = s₀ then q else 0
    (∫ U : Circuit p d,
      ‖Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) /
        (2 : ℂ) ^ siteCount p‖ ^ 2
      ∂(circuitLaw p d : Measure (Circuit p d))) ≤
      (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  intro P
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hDpos : 0 < D := by positivity
  have hcard : (Fintype.card (Basis p) : ℝ) = D := by
    rw [Fintype.card_pi, Finset.prod_const, Finset.card_univ, Fintype.card_fin, Fintype.card_fin]
    dsimp only [D]; push_cast; rfl
  -- Pointwise Cauchy-Schwarz: `|(1/D) Tr(U B' Uᴴ Q)|² ≤ (1/D) ∑ y, |⟨(B'ᴴ)_{·,y} | Uᴴ Q U | e_y⟩|²`
  let η₁ : Basis p → Basis p → ℂ := fun y x => star (B'.val y x)
  let η₂ : Basis p → Basis p → ℂ := fun y x => if x = y then 1 else 0
  have hη₁ : ∀ y : Basis p, ∑ x : Basis p, ‖η₁ y x‖ ^ 2 = 1 := by
    intro y
    have hunit : (B'.val * B'.valᴴ) y y = 1 := by
      have h := Matrix.mem_unitaryGroup_iff.mp B'.2
      simpa [Matrix.star_eq_conjTranspose, Matrix.one_apply] using congrFun (congrFun h y) y
    have hre := congrArg Complex.re hunit
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Complex.re_sum, Complex.one_re] at hre
    rw [← hre]
    refine Finset.sum_congr rfl fun x _ => ?_
    dsimp only [η₁]
    rw [norm_star, Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
  have hη₂ : ∀ y : Basis p, ∑ x : Basis p, ‖η₂ y x‖ ^ 2 = 1 := fun y => by
    dsimp only [η₂]
    rw [Finset.sum_eq_single y]
    · simp
    · intro x _ hx; simp [hx]
    · intro h; exact absurd (Finset.mem_univ y) h
  have hpt : ∀ U : Circuit p d,
      ‖Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) /
        (2 : ℂ) ^ siteCount p‖ ^ 2 ≤
      (1 / D) * ∑ y : Basis p,
        ‖∑ x : Basis p, ∑ z : Basis p,
          star (η₁ y x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x z * η₂ y z‖ ^ 2 := by
    intro U
    let M := (subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U
    have htr_cyc : Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) =
        ∑ y : Basis p, ∑ x : Basis p, ∑ z : Basis p, star (η₁ y x) * M x z * η₂ y z := by
      have h1 : Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) =
          Matrix.trace (B'.val * M) := by
        dsimp only [M]
        rw [Matrix.mul_assoc (subCircuitOp par0 d U) B'.val,
          Matrix.mul_assoc (subCircuitOp par0 d U),
          Matrix.trace_mul_comm,
          Matrix.mul_assoc, Matrix.mul_assoc, ← Matrix.mul_assoc (subCircuitOp par0 d U)ᴴ]
      rw [h1]
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
      refine Finset.sum_congr rfl fun y _ => Finset.sum_congr rfl fun x _ => ?_
      dsimp only [η₁, η₂]
      rw [Finset.sum_eq_single y]
      · simp
      · intro z _ hz; simp [hz]
      · intro h; exact absurd (Finset.mem_univ y) h
    rw [htr_cyc, norm_div, div_pow]
    have hpow_norm : ‖(2 : ℂ) ^ siteCount p‖ ^ 2 = D ^ 2 := by
      rw [norm_pow, Complex.norm_ofNat]
    rw [hpow_norm]
    let f : Basis p → ℂ := fun y => ∑ x : Basis p, ∑ z : Basis p, star (η₁ y x) * M x z * η₂ y z
    have hcs1 : ‖∑ y : Basis p, f y‖ ≤ ∑ y : Basis p, ‖f y‖ := norm_sum_le _ _
    have hcs2 := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Basis p)) (fun _ => (1 : ℝ)) (fun y => ‖f y‖)
    simp only [one_mul, one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one, hcard] at hcs2
    have hnum : ‖∑ y : Basis p, f y‖ ^ 2 ≤ D * ∑ y : Basis p, ‖f y‖ ^ 2 :=
      le_trans (pow_le_pow_left₀ (norm_nonneg _) hcs1 2) hcs2
    rw [div_le_iff₀ (sq_pos_of_pos hDpos)]
    calc ‖∑ y : Basis p, f y‖ ^ 2 ≤ D * ∑ y : Basis p, ‖f y‖ ^ 2 := hnum
      _ = (1 / D) * (∑ y : Basis p, ‖f y‖ ^ 2) * D ^ 2 := by field_simp [ne_of_gt hDpos]
  have hint_lhs : Integrable (fun U : Circuit p d =>
      ‖Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) /
        (2 : ℂ) ^ siteCount p‖ ^ 2) (circuitLaw p d : Measure (Circuit p d)) := by
    have hM : Continuous (fun U : Circuit p d =>
        subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) :=
      (((continuous_subCircuitOp par0 d).matrix_mul continuous_const).matrix_mul
        (continuous_subCircuitOp par0 d).matrix_conjTranspose).matrix_mul continuous_const
    have htr : Continuous (fun U : Circuit p d =>
        Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P)) :=
      continuous_finsetSum _ fun x _ => (continuous_apply x).comp ((continuous_apply x).comp hM)
    exact ((htr.div_const _).norm.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hint_y : ∀ y : Basis p, Integrable (fun U : Circuit p d =>
      ‖∑ x : Basis p, ∑ z : Basis p,
        star (η₁ y x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x z * η₂ y z‖ ^ 2)
      (circuitLaw p d : Measure (Circuit p d)) := by
    intro y
    have hM : Continuous (fun U : Circuit p d =>
        (subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) :=
      ((continuous_subCircuitOp par0 d).matrix_conjTranspose.matrix_mul continuous_const).matrix_mul
        (continuous_subCircuitOp par0 d)
    have hC : Continuous (fun U : Circuit p d =>
        ‖∑ x : Basis p, ∑ z : Basis p, star (η₁ y x) *
          ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x z * η₂ y z‖ ^ 2) :=
      ((continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun z _ =>
        (continuous_const.mul ((continuous_apply z).comp ((continuous_apply x).comp hM))).mul continuous_const).norm).pow 2
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  calc (∫ U : Circuit p d,
        ‖Matrix.trace (subCircuitOp par0 d U * B'.val * (subCircuitOp par0 d U)ᴴ * pauliString P) /
          (2 : ℂ) ^ siteCount p‖ ^ 2 ∂(circuitLaw p d : Measure (Circuit p d)))
      ≤ ∫ U : Circuit p d,
          (1 / D) * ∑ y : Basis p,
            ‖∑ x : Basis p, ∑ z : Basis p,
              star (η₁ y x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x z * η₂ y z‖ ^ 2
          ∂(circuitLaw p d : Measure (Circuit p d)) :=
        integral_mono hint_lhs ((integrable_finsetSum _ fun y _ => hint_y y).const_mul _) hpt
    _ = (1 / D) * ∑ y : Basis p,
          ∫ U : Circuit p d,
            ‖∑ x : Basis p, ∑ z : Basis p,
              star (η₁ y x) * ((subCircuitOp par0 d U)ᴴ * pauliString P * subCircuitOp par0 d U) x z * η₂ y z‖ ^ 2
            ∂(circuitLaw p d : Measure (Circuit p d)) := by
        rw [integral_const_mul, integral_finsetSum _ fun y _ => hint_y y]
    _ ≤ (1 / D) * ∑ _y : Basis p, ((16 / 25 : ℝ) ^ d + 2 / D) := by
        refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun y _ => ?_) (by positivity)
        exact two_copy_overlap_bound_backward hp par0 d hd s₀ q hq (η₁ y) (η₂ y) (hη₁ y) (hη₂ y)
    _ = (16 / 25 : ℝ) ^ d + 2 / D := by
        simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard]
        field_simp [ne_of_gt hDpos]

end TwoCopyLemmaA

end

end NoisyBrickwork
end Mod_Sec4b_TwoCopyA

section Mod_Sec4c_TwoCopyB1
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 4C: 2-Copy Lemma B1 (Monotone Support Bound for Diagonal Second Moment) -/

section TwoCopyLemmaB1

/-- 2-copy tensor product `pauliString P ⊗ pauliString Q`. -/
def pauliProd2 {p : ℕ} (P Q : Site p → Fin 4) : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ :=
  fun u v => pauliString P (u 0) (v 0) * pauliString Q (u 1) (v 1)

lemma pauliProd2_self {p : ℕ} (P : Site p → Fin 4) :
    pauliProd2 P P = tensorPow 2 (pauliString P) := by
  ext u v; simp [pauliProd2, tensorPow, Fin.prod_univ_two]

/-- Support of a Pauli string `P`. -/
def pauliSupp {p : ℕ} (P : Site p → Fin 4) : Finset (Site p) :=
  Finset.univ.filter fun s => P s ≠ 0

lemma localTwirl2_pauliProd2_ne {p : ℕ} {s₀ s₁ : Site p} (hne : s₀ ≠ s₁)
    {P Q : Site p → Fin 4} (hdiff : (P s₀, P s₁) ≠ (Q s₀, Q s₁)) :
    localTwirl 2 s₀ s₁ (pauliProd2 P Q) = 0 := by
  rw [localTwirl_eq_liftTwirl 2 s₀ s₁ hne]
  let e := splitTwoSites s₀ s₁ hne
  ext u v
  let r₁ := fun k => (e (u k)).2
  let r₂ := fun k => (e (v k)).2
  have h1 : liftTwirl 2 e (pauliProd2 P Q) u v =
      twirl 2 (Bit × Bit) (sliceMat e r₁ r₂ (pauliProd2 P Q)) (fun k => (e (u k)).1) (fun k => (e (v k)).1) := by
    rw [← sliceMat_liftTwirl e r₁ r₂]; simp only [sliceMat, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
  let cRest : ℂ :=
    (∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, pauliMat (P s.1) (u 0 s.1) (v 0 s.1)) *
    (∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, pauliMat (Q s.1) (u 1 s.1) (v 1 s.1))
  let M2 : Matrix (Fin 2 → Bit × Bit) (Fin 2 → Bit × Bit) ℂ :=
    fun x y => pauli2 (P s₀) (P s₁) (x 0) (y 0) * pauli2 (Q s₀) (Q s₁) (x 1) (y 1)
  have hslice : sliceMat e r₁ r₂ (pauliProd2 P Q) = cRest • M2 := by
    ext x y
    simp only [Matrix.smul_apply, smul_eq_mul]
    simp only [sliceMat, pauliProd2, pauliString, M2, pauli2, cRest]
    have hsplit : ∀ (R : Site p → Fin 4) (k : Fin 2),
        (∏ s : Site p, pauliMat (R s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)) =
        pauliMat (R s₀) (x k).1 (y k).1 * pauliMat (R s₁) (x k).2 (y k).2 *
          ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, pauliMat (R s.1) (u k s.1) (v k s.1) := by
      intro R k
      let f : Site p → ℂ := fun s => pauliMat (R s) (e.symm (x k, r₁ k) s) (e.symm (y k, r₂ k) s)
      change (∏ s : Site p, f s) = _
      rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ s₀)]
      have hm1 : s₁ ∈ (Finset.univ : Finset (Site p)).erase s₀ := Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_univ _⟩
      rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]
      congr 1
      · dsimp only [f]
        have hx0 : e.symm (x k, r₁ k) s₀ = (x k).1 := by simp [e, splitTwoSites]
        have hy0 : e.symm (y k, r₂ k) s₀ = (y k).1 := by simp [e, splitTwoSites]
        have hx1 : e.symm (x k, r₁ k) s₁ = (x k).2 := by simp [e, splitTwoSites, hne.symm]
        have hy1 : e.symm (y k, r₂ k) s₁ = (y k).2 := by simp [e, splitTwoSites, hne.symm]
        rw [hx0, hy0, hx1, hy1]
      · refine Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1,
            (Finset.mem_erase.mp hs).1⟩)
          (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
          (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
          (fun s hs => by
            have h1 := (Finset.mem_erase.mp hs).1
            have h0 := (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1
            dsimp only [f]
            have hxs : e.symm (x k, r₁ k) s = u k s := by simp [e, splitTwoSites, h0, h1, r₁]
            have hys : e.symm (y k, r₂ k) s = v k s := by simp [e, splitTwoSites, h0, h1, r₂]
            rw [hxs, hys])
    rw [hsplit P 0, hsplit Q 1]; ring
  rw [h1, hslice, twirl_smul, show twirl 2 (Bit × Bit) M2 = 0 from twirl2_pauli2_ne hdiff, smul_zero]; rfl

/-- Any brickwork layer kills `P ⊗ Q` whenever `P ≠ Q`! -/
lemma layerTwirl2_pauliProd2_ne {p : ℕ} (par : ℕ) {P Q : Site p → Fin 4} (hne : P ≠ Q) :
    layerTwirl 2 par (pauliProd2 P Q) = 0 := by
  have hex : ∃ s : Site p, P s ≠ Q s := by
    by_contra hall; push Not at hall; exact hne (funext hall)
  rcases hex with ⟨s₀, hs₀⟩
  let j₀ : Fin (p + 1) := ((layerSite p par).symm s₀).1
  let b₀ : Bit := ((layerSite p par).symm s₀).2
  have hs0_eq : s₀ = layerSite p par (j₀, b₀) := ((layerSite p par).apply_symm_apply s₀).symm
  have hb0_cases : b₀ = 0 ∨ b₀ = 1 := by
    have hlt := b₀.isLt
    rcases b₀ with ⟨v, hv⟩
    interval_cases v <;> simp
  have hdiff : (P (layerSite p par (j₀, 0)), P (layerSite p par (j₀, 1))) ≠
      (Q (layerSite p par (j₀, 0)), Q (layerSite p par (j₀, 1))) := by
    intro h; apply hs₀; rw [hs0_eq]
    rcases hb0_cases with hb | hb <;> rw [hb]
    · exact congrArg Prod.fst h
    · exact congrArg Prod.snd h
  apply matToEucl.injective
  rw [layerTwirl_eq_noncommProd, map_zero]
  let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 2 → Basis p)) := fun j =>
    localTwirlOp 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j)
  have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
    fun S => (layerLocalTwirl_pairwise_comm 2 par).mono (Finset.subset_univ S)
  let Rest := (Finset.univ : Finset (Fin (p + 1))).erase j₀
  have hcomm_j0 : Commute (Pj j₀) (Rest.noncommProd Pj (hcomm Rest)) :=
    Finset.noncommProd_commute Rest Pj (hcomm Rest) (Pj j₀) fun k hk =>
      layerLocalTwirl_pairwise_comm 2 par (Finset.mem_univ j₀) (Finset.mem_univ k)
        (Finset.mem_erase.mp hk).1.symm
  have hprod : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par) =
      Rest.noncommProd Pj (hcomm Rest) * Pj j₀ := by
    have h1 : (insert j₀ Rest).noncommProd Pj (hcomm _) = Pj j₀ * Rest.noncommProd Pj (hcomm Rest) :=
      Finset.noncommProd_insert_of_notMem Rest j₀ Pj _ (Finset.notMem_erase j₀ _)
    have hu : (Finset.univ : Finset (Fin (p + 1))) = insert j₀ Rest := (Finset.insert_erase (Finset.mem_univ j₀)).symm
    have hcongr : Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par) =
        (insert j₀ Rest).noncommProd Pj (hcomm _) := by congr 1
    rw [hcongr, h1, hcomm_j0.eq]
  change (Finset.univ.noncommProd Pj (layerLocalTwirl_pairwise_comm 2 par)) (matToEucl (pauliProd2 P Q)) = 0
  rw [hprod, Module.End.mul_apply]
  have hkill : Pj j₀ (matToEucl (pauliProd2 P Q)) = 0 := by
    dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]
    change matToEucl (localTwirl 2 (layerSite p par (j₀, 0)) (layerSite p par (j₀, 1)) (pauliProd2 P Q)) = 0
    rw [localTwirl2_pauliProd2_ne (layerSite_pair_ne p par j₀) hdiff, map_zero]
  rw [hkill, map_zero]

/-- Exact action of `localTwirl 2 s₀ s₁` on `pauliString P ⊗ pauliString P`. -/
lemma localTwirl2_pauliString_self {p : ℕ} {s₀ s₁ : Site p} (hne : s₀ ≠ s₁) (P : Site p → Fin 4) :
    localTwirl 2 s₀ s₁ (tensorPow 2 (pauliString P)) =
      if P s₀ = 0 ∧ P s₁ = 0 then tensorPow 2 (pauliString P)
      else (1 / 15 : ℂ) • ∑ q : Fin 4 × Fin 4,
        if q = (0, 0) then 0
        else tensorPow 2 (pauliString (Function.update (Function.update P s₀ q.1) s₁ q.2)) := by
  rw [localTwirl_eq_liftTwirl 2 s₀ s₁ hne]
  let e := splitTwoSites s₀ s₁ hne
  ext u v
  let r₁ := fun k => (e (u k)).2
  let r₂ := fun k => (e (v k)).2
  let u01 := fun k => (e (u k)).1
  let v01 := fun k => (e (v k)).1
  have hlhs : liftTwirl 2 e (tensorPow 2 (pauliString P)) u v =
      twirl 2 (Bit × Bit) (sliceMat e r₁ r₂ (tensorPow 2 (pauliString P))) u01 v01 := by
    rw [← sliceMat_liftTwirl e r₁ r₂]; simp only [sliceMat, u01, v01, r₁, r₂, Prod.mk.eta, Equiv.symm_apply_apply]
  let cRest : ℂ := ∏ k : Fin 2, ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, pauliMat (P s.1) (u k s.1) (v k s.1)
  have hsplit_any : ∀ (R : Site p → Fin 4) (w₁ w₂ : Fin 2 → Basis p),
      tensorPow 2 (pauliString R) w₁ w₂ =
      tensorPow 2 (pauli2 (R s₀) (R s₁)) (fun k => (e (w₁ k)).1) (fun k => (e (w₂ k)).1) *
        ∏ k : Fin 2, ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, pauliMat (R s.1) (w₁ k s.1) (w₂ k s.1) := by
    intro R w₁ w₂
    simp only [tensorPow, pauliString, pauli2, e, splitTwoSites, Equiv.coe_fn_mk, ← Finset.prod_mul_distrib]
    refine Finset.prod_congr rfl fun k _ => ?_
    let f : Site p → ℂ := fun s => pauliMat (R s) (w₁ k s) (w₂ k s)
    change (∏ s : Site p, f s) = f s₀ * f s₁ * ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁}, f s.1
    rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ s₀)]
    have hm1 : s₁ ∈ (Finset.univ : Finset (Site p)).erase s₀ := Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_univ _⟩
    rw [← Finset.mul_prod_erase _ f hm1, ← mul_assoc]; congr 1
    exact Finset.prod_bij (fun s hs => ⟨s, (Finset.mem_erase.mp (Finset.mem_erase.mp hs).2).1, (Finset.mem_erase.mp hs).1⟩)
      (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congrArg Subtype.val h)
      (fun ⟨s, h0, h1⟩ _ => ⟨s, Finset.mem_erase.mpr ⟨h1, Finset.mem_erase.mpr ⟨h0, Finset.mem_univ _⟩⟩, rfl⟩)
      (fun _ _ => rfl)
  have hslice : sliceMat e r₁ r₂ (tensorPow 2 (pauliString P)) = cRest • tensorPow 2 (pauli2 (P s₀) (P s₁)) := by
    ext x y
    simp only [sliceMat, Matrix.smul_apply, smul_eq_mul, cRest]
    rw [hsplit_any P, mul_comm]
    congr 1
    · refine Finset.prod_congr rfl fun k _ => Finset.prod_congr rfl fun ⟨s, h0, h1⟩ _ => ?_
      have hxs : e.symm (x k, r₁ k) s = u k s := by simp [e, splitTwoSites, h0, h1, r₁]
      have hys : e.symm (y k, r₂ k) s = v k s := by simp [e, splitTwoSites, h0, h1, r₂]
      rw [hxs, hys]
    · simp only [Equiv.apply_symm_apply]
  rw [hlhs, hslice, twirl_smul]
  by_cases h0 : P s₀ = 0 ∧ P s₁ = 0
  · rw [ite_eq_left_iff.mpr fun hn => absurd h0 hn]
    rw [h0.1, h0.2, pauli2_zero, tensorPow_one, ← permOp_one, twirl_permOp, permOp_one,
      ← tensorPow_one, ← pauli2_zero, hsplit_any P u v, h0.1, h0.2]
    simp only [Matrix.smul_apply, smul_eq_mul, cRest, u01, v01]; ring
  · have hne_q : (P s₀, P s₁) ≠ (0, 0) := fun h => h0 ⟨congrArg Prod.fst h, congrArg Prod.snd h⟩
    simp only [h0, ↓reduceIte, twirl2_pauli2_eq_avg hne_q]
    simp only [Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun q _ => ?_
    by_cases hq : q = (0, 0)
    · simp [hq]
    · simp only [hq, ↓reduceIte]
      rw [hsplit_any (Function.update (Function.update P s₀ q.1) s₁ q.2) u v]
      have hu0 : Function.update (Function.update P s₀ q.1) s₁ q.2 s₀ = q.1 := by
        rw [Function.update_of_ne hne, Function.update_self]
      have hu1 : Function.update (Function.update P s₀ q.1) s₁ q.2 s₁ = q.2 := by
        rw [Function.update_self]
      have hrest : (∏ k : Fin 2, ∏ s : {s : Site p // s ≠ s₀ ∧ s ≠ s₁},
          pauliMat (Function.update (Function.update P s₀ q.1) s₁ q.2 s.1) (u k s.1) (v k s.1)) = cRest := by
        refine Finset.prod_congr rfl fun k _ => Finset.prod_congr rfl fun ⟨s, hs0, hs1⟩ _ => ?_
        rw [Function.update_of_ne hs1, Function.update_of_ne hs0]
      rw [hu0, hu1, hrest]; ring

/-- Diagonal readout test matrix `∑_x |x,x⟩⟨x,x|`. -/
def diagTestMat {p : ℕ} : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ :=
  fun u v => if u = v ∧ u 0 = u 1 then 1 else 0

/-- Single-cell support Markov operator on real functions of subsets `A : Finset (Site p)`. -/
def cellSupportStep {p : ℕ} (s₀ s₁ : Site p) (F : Finset (Site p) → ℝ) (A : Finset (Site p)) : ℝ :=
  if s₀ ∉ A ∧ s₁ ∉ A then F A
  else (1 / 5 : ℝ) * F (insert s₀ ((A.erase s₀).erase s₁)) +
       (1 / 5 : ℝ) * F (insert s₁ ((A.erase s₀).erase s₁)) +
       (3 / 5 : ℝ) * F (insert s₀ (insert s₁ A))

lemma cellSupportStep_antitone {p : ℕ} (s₀ s₁ : Site p) {F : Finset (Site p) → ℝ}
    (hF : ∀ A B : Finset (Site p), A ⊆ B → F B ≤ F A) :
    ∀ A B : Finset (Site p), A ⊆ B → cellSupportStep s₀ s₁ F B ≤ cellSupportStep s₀ s₁ F A := by
  intro A B hAB
  dsimp only [cellSupportStep]
  by_cases hB : s₀ ∉ B ∧ s₁ ∉ B
  · have hA : s₀ ∉ A ∧ s₁ ∉ A := ⟨fun h => hB.1 (hAB h), fun h => hB.2 (hAB h)⟩
    rw [ite_eq_left_iff.mpr fun hn => absurd hB hn, ite_eq_left_iff.mpr fun hn => absurd hA hn]
    exact hF A B hAB
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp hB]
    have her : (A.erase s₀).erase s₁ ⊆ (B.erase s₀).erase s₁ :=
      Finset.erase_subset_erase s₁ (Finset.erase_subset_erase s₀ hAB)
    by_cases hA : s₀ ∉ A ∧ s₁ ∉ A
    · rw [ite_eq_left_iff.mpr fun hn => absurd hA hn]
      have hA_er : A = (A.erase s₀).erase s₁ := by
        rw [Finset.erase_eq_of_notMem hA.1, Finset.erase_eq_of_notMem hA.2]
      have h1 : A ⊆ insert s₀ ((B.erase s₀).erase s₁) := by
        rw [hA_er]; exact Finset.Subset.trans her (Finset.subset_insert _ _)
      have h2 : A ⊆ insert s₁ ((B.erase s₀).erase s₁) := by
        rw [hA_er]; exact Finset.Subset.trans her (Finset.subset_insert _ _)
      have h3 : A ⊆ insert s₀ (insert s₁ B) :=
        Finset.Subset.trans hAB (Finset.Subset.trans (Finset.subset_insert _ _) (Finset.subset_insert _ _))
      have hf1 := hF _ _ h1; have hf2 := hF _ _ h2; have hf3 := hF _ _ h3
      linarith
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp hA]
      have hf1 := hF _ _ (Finset.insert_subset_insert s₀ her)
      have hf2 := hF _ _ (Finset.insert_subset_insert s₁ her)
      have hf3 := hF _ _ (Finset.insert_subset_insert s₀ (Finset.insert_subset_insert s₁ hAB))
      linarith

/-- Full-layer support Markov operator built by folding `cellSupportStep` over a list of cells. -/
def layerSupportStepList {p : ℕ} (par : ℕ) :
    List (Fin (p + 1)) → (Finset (Site p) → ℝ) → (Finset (Site p) → ℝ)
  | [], F => F
  | j :: js, F => cellSupportStep (layerSite p par (j, 0)) (layerSite p par (j, 1))
      (layerSupportStepList par js F)

def layerSupportStep {p : ℕ} (par : ℕ) (F : Finset (Site p) → ℝ) : Finset (Site p) → ℝ :=
  layerSupportStepList par (List.finRange (p + 1)) F

lemma layerSupportStep_antitone {p : ℕ} (par : ℕ) {F : Finset (Site p) → ℝ}
    (hF : ∀ A B, A ⊆ B → F B ≤ F A) :
    ∀ A B, A ⊆ B → layerSupportStep par F B ≤ layerSupportStep par F A := by
  have hlist : ∀ (L : List (Fin (p + 1))) (G : Finset (Site p) → ℝ),
      (∀ A B, A ⊆ B → G B ≤ G A) →
      ∀ A B, A ⊆ B → layerSupportStepList par L G B ≤ layerSupportStepList par L G A := by
    intro L
    induction L with
    | nil => intro G hG; exact hG
    | cons j js ih =>
      intro G hG
      exact cellSupportStep_antitone _ _ (ih G hG)
  exact hlist (List.finRange (p + 1)) F hF

/-- Recursive support-chain value for diagonal Pauli weight after `d` brickwork layers. -/
def supportDiagVal {p : ℕ} (par0 : ℕ) : ℕ → Finset (Site p) → ℝ
  | 0, A => (1 / 3 : ℝ) ^ A.card
  | d + 1, A => layerSupportStep par0 (supportDiagVal (par0 + 1) d) A

lemma supportDiagVal_antitone {p : ℕ} :
    ∀ (d par0 : ℕ) (A B : Finset (Site p)), A ⊆ B → supportDiagVal par0 d B ≤ supportDiagVal par0 d A
  | 0, _, A, B, hAB =>
      pow_le_pow_of_le_one (by norm_num) (by norm_num) (Finset.card_le_card hAB)
  | d + 1, par0, A, B, hAB =>
      layerSupportStep_antitone par0 (supportDiagVal_antitone d (par0 + 1)) A B hAB

/-- Exact formula for `(1/D) Tr(diagTestMat * (pauliString P ⊗ pauliString P))`! -/
lemma trace_diagTestMat_pauliString {p : ℕ} (P : Site p → Fin 4) :
    (Matrix.trace (diagTestMat * tensorPow 2 (pauliString P))).re / (2 : ℝ) ^ siteCount p =
      if ∀ s : Site p, P s = 0 ∨ P s = 3 then 1 else 0 := by
  have htr : Matrix.trace (diagTestMat * tensorPow 2 (pauliString P)) =
      ∑ x : Basis p, (pauliString P x x) ^ 2 := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, diagTestMat, tensorPow, Fin.prod_univ_two]
    have hinner : ∀ u : Fin 2 → Basis p,
        (∑ v : Fin 2 → Basis p, (if u = v ∧ u 0 = u 1 then (1 : ℂ) else 0) *
          (pauliString P (v 0) (u 0) * pauliString P (v 1) (u 1))) =
        if u 0 = u 1 then (pauliString P (u 0) (u 0)) ^ 2 else 0 := by
      intro u
      rw [Finset.sum_eq_single u]
      · by_cases h : u 0 = u 1 <;> simp [h, sq]
      · intro v _ hv; simp [hv.symm]
      · intro h; exact absurd (Finset.mem_univ u) h
    simp_rw [hinner]
    let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
      { toFun := fun u => (u 0, u 1), invFun := fun q k => if k = 0 then q.1 else q.2,
        left_inv := fun u => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.sum_eq_single x]
    · simp [e2]
    · intro y _ hy; simp [e2, hy.symm]
    · intro h; exact absurd (Finset.mem_univ x) h
  rw [htr]
  have hprod : (∑ x : Basis p, (pauliString P x x) ^ 2) =
      ∏ s : Site p, if P s = 0 ∨ P s = 3 then (2 : ℂ) else 0 := by
    have hpow : ∀ x : Basis p, (pauliString P x x) ^ 2 = ∏ s : Site p, (pauliMat (P s) (x s) (x s)) ^ 2 :=
      fun x => by simp only [pauliString, Finset.prod_pow]
    simp_rw [hpow]
    rw [← Fintype.prod_sum (fun s b => (pauliMat (P s) b b) ^ 2)]
    refine Finset.prod_congr rfl fun s _ => ?_
    generalize P s = a
    fin_cases a <;> simp [pauliMat, Fin.sum_univ_two] <;> norm_num
  rw [hprod]
  by_cases hall : ∀ s : Site p, P s = 0 ∨ P s = 3
  · rw [ite_eq_left_iff.mpr fun hn => absurd hall hn]
    have hconst : (∏ s : Site p, if P s = 0 ∨ P s = 3 then (2 : ℂ) else 0) = (2 : ℂ) ^ siteCount p := by
      simp [hall]
    rw [hconst]
    have hre : ((2 : ℂ) ^ siteCount p).re = (2 : ℝ) ^ siteCount p := by
      have : (2 : ℂ) ^ siteCount p = (((2 : ℝ) ^ siteCount p : ℝ) : ℂ) := by push_cast; rfl
      rw [this, Complex.ofReal_re]
    rw [hre, div_self (by positivity)]
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp hall]
    have hex : ∃ s : Site p, ¬ (P s = 0 ∨ P s = 3) := by by_contra h; push Not at h; exact hall h
    rcases hex with ⟨s₀, hs₀⟩
    rw [Finset.prod_eq_zero (Finset.mem_univ s₀) (by simp [hs₀]), Complex.zero_re, zero_div]

/-- Exact 1-layer evaluation of `(1/D) Tr(diagTestMat * layerTwirl 2 par (pauliString P ⊗ pauliString P))`:
equals `layerSupportStep par (fun A => (1/3)^A.card) (pauliSupp P)`! -/
lemma diag_layerTwirl_pauliString {p : ℕ} (par : ℕ) (P : Site p → Fin 4) :
    (Matrix.trace (diagTestMat * layerTwirl 2 par (tensorPow 2 (pauliString P)))).re /
      (2 : ℝ) ^ siteCount p =
      layerSupportStep par (fun A : Finset (Site p) => (1 / 3 : ℝ) ^ A.card) (pauliSupp P) := by
  -- Helper: evaluate a single-cell `localTwirl 2` followed by ANY functional `Φ` on Pauli strings!
  have hcell_eval : ∀ (s₀ s₁ : Site p) (hne : s₀ ≠ s₁) (Φ : (Site p → Fin 4) → ℝ) (Q : Site p → Fin 4),
      (∑ x : Fin 4 × Fin 4, if x = (0, 0) then (0 : ℝ) else
        (1 / 15 : ℝ) * Φ (Function.update (Function.update Q s₀ x.1) s₁ x.2)) =
      (1 / 15 : ℝ) * ∑ x : Fin 4 × Fin 4, if x = (0, 0) then (0 : ℝ) else
        Φ (Function.update (Function.update Q s₀ x.1) s₁ x.2) := by
    intro s₀ s₁ _ Φ Q; rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun x _ => by split_ifs <;> ring
  -- Evaluate `Φ_list L Q` = `(1/D) Tr(diagTestMat * (prod_{j ∈ L} P_j)(Q ⊗ Q))` by induction on `L`!
  let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 2 → Basis p)) := fun j =>
    localTwirlOp 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (layerSite_pair_ne p par j)
  have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
    fun S => (layerLocalTwirl_pairwise_comm 2 par).mono (Finset.subset_univ S)
  let applyList : List (Fin (p + 1)) → Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ →
      Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ := fun L X =>
    L.foldr (fun j M => localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) M) X
  have hlin_applyList : ∀ (L : List (Fin (p + 1))) {ι : Type} (s : Finset ι)
      (f : ι → Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ),
      applyList L (∑ i ∈ s, f i) = ∑ i ∈ s, applyList L (f i) := by
    intro L
    induction L with
    | nil => intro _ _ _; rfl
    | cons j js ih =>
      intro ι s f
      change localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (applyList js (∑ i ∈ s, f i)) =
        ∑ i ∈ s, localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (applyList js (f i))
      rw [ih s f]
      exact map_sum (localTwirlLin 2 _ _ (layerSite_pair_ne p par j)) (fun i => applyList js (f i)) s
  have hsmul_applyList : ∀ (L : List (Fin (p + 1))) (c : ℂ) (X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ),
      applyList L (c • X) = c • applyList L X := by
    intro L
    induction L with
    | nil => intro _ _; rfl
    | cons j js ih =>
      intro c X
      change localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (applyList js (c • X)) =
        c • localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (applyList js X)
      rw [ih c X]
      exact map_smul (localTwirlLin 2 _ _ (layerSite_pair_ne p par j)) c (applyList js X)
  have hfull_eq : applyList (List.finRange (p + 1)) (tensorPow 2 (pauliString P)) =
      layerTwirl 2 par (tensorPow 2 (pauliString P)) := by
    apply matToEucl.injective
    rw [layerTwirl_eq_noncommProd]
    have hnodup : ∀ (L : List (Fin (p + 1))), L.Nodup →
        ∀ X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
          matToEucl (applyList L X) = (L.toFinset.noncommProd Pj (hcomm L.toFinset)) (matToEucl X) := by
      intro L
      induction L with
      | nil => intro _ X; simp [applyList]
      | cons j js ih =>
        intro hnd X
        rw [List.nodup_cons] at hnd
        have hjnot : j ∉ js.toFinset := by simpa using hnd.1
        dsimp only [applyList, List.foldr_cons]
        have h1 : matToEucl (localTwirl 2 (layerSite p par (j, 0)) (layerSite p par (j, 1)) (applyList js X)) =
            Pj j (matToEucl (applyList js X)) := by
          dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]; rfl
        rw [h1, ih hnd.2 X, ← Module.End.mul_apply]
        have htofin : (j :: js).toFinset = insert j js.toFinset := by simp
        have hins := Finset.noncommProd_insert_of_notMem js.toFinset j Pj (hcomm (insert j js.toFinset)) hjnot
        congr 1; rw [← hins]; congr 1; exact htofin.symm
    have hfin : (List.finRange (p + 1)).toFinset = Finset.univ := by ext j; simp
    have h := hnodup (List.finRange (p + 1)) (List.nodup_finRange (p + 1)) (tensorPow 2 (pauliString P))
    rw [h]
    congr 1; congr 1
  -- Exact evaluation of `(1/D) Tr(diagTestMat * applyList L (pauliString Q ⊗ pauliString Q))` for any `L`!
  -- On sites in `L`, each nonzero cell yields `1/5` and each zero cell yields `1`;
  -- on sites outside `L`, it multiplies by `∏_{j ∉ L} zDiag_cell j Q`!
  let cellWeight : Fin (p + 1) → (Site p → Fin 4) → ℝ := fun j Q =>
    if Q (layerSite p par (j, 0)) = 0 ∧ Q (layerSite p par (j, 1)) = 0 then 1 else 1 / 5
  let cellZ : Fin (p + 1) → (Site p → Fin 4) → ℝ := fun j Q =>
    if (Q (layerSite p par (j, 0)) = 0 ∨ Q (layerSite p par (j, 0)) = 3) ∧
       (Q (layerSite p par (j, 1)) = 0 ∨ Q (layerSite p par (j, 1)) = 3) then 1 else 0
  have hprod_Z : ∀ Q : Site p → Fin 4,
      (if ∀ s : Site p, Q s = 0 ∨ Q s = 3 then (1 : ℝ) else 0) = ∏ j : Fin (p + 1), cellZ j Q := by
    intro Q
    have hiff : (∀ s : Site p, Q s = 0 ∨ Q s = 3) ↔
        ∀ j : Fin (p + 1), (Q (layerSite p par (j, 0)) = 0 ∨ Q (layerSite p par (j, 0)) = 3) ∧
          (Q (layerSite p par (j, 1)) = 0 ∨ Q (layerSite p par (j, 1)) = 3) := by
      constructor
      · intro h j; exact ⟨h _, h _⟩
      · intro h s
        obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p par).surjective s
        fin_cases b
        · exact (h j).1
        · exact (h j).2
    by_cases h : ∀ s : Site p, Q s = 0 ∨ Q s = 3
    · rw [ite_eq_left_iff.mpr fun hn => absurd h hn]
      symm; exact Finset.prod_eq_one fun j _ => by simp [cellZ, hiff.mp h j]
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
      symm
      have hex : ∃ j : Fin (p + 1), ¬ ((Q (layerSite p par (j, 0)) = 0 ∨ Q (layerSite p par (j, 0)) = 3) ∧
          (Q (layerSite p par (j, 1)) = 0 ∨ Q (layerSite p par (j, 1)) = 3)) := by
        by_contra hall; push Not at hall; exact h (hiff.mpr hall)
      rcases hex with ⟨j₀, hj₀⟩
      exact Finset.prod_eq_zero (Finset.mem_univ j₀) (by simp [cellZ, hj₀])
  have hcomm_apply : ∀ (a : Fin (p + 1)) (L : List (Fin (p + 1))), a ∉ L →
      ∀ X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
        localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1)) (applyList L X) =
        applyList L (localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1)) X) := by
    intro a L
    induction L with
    | nil => intro _ _; rfl
    | cons b bs ihb =>
      intro hnot X
      have hba : a ≠ b := fun h => hnot (h ▸ List.mem_cons_self)
      have ha_bs : a ∉ bs := fun h => hnot (List.mem_cons_of_mem b h)
      have hd := layerSite_pair_disjoint p par hba
      change localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1))
          (localTwirl 2 (layerSite p par (b, 0)) (layerSite p par (b, 1)) (applyList bs X)) =
        localTwirl 2 (layerSite p par (b, 0)) (layerSite p par (b, 1))
          (applyList bs (localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1)) X))
      rw [localTwirl_comm_of_disjoint 2 (layerSite_pair_ne p par a) (layerSite_pair_ne p par b)
        hd.1 hd.2.1 hd.2.2.1 hd.2.2.2, ihb ha_bs X]
  have hind_L : ∀ (L : List (Fin (p + 1))), L.Nodup → ∀ Q : Site p → Fin 4,
      (Matrix.trace (diagTestMat * applyList L (tensorPow 2 (pauliString Q)))).re / (2 : ℝ) ^ siteCount p =
      (∏ j ∈ L.toFinset, cellWeight j Q) * ∏ j ∈ Finset.univ \ L.toFinset, cellZ j Q := by
    intro L
    induction L with
    | nil =>
      intro _ Q
      simp only [applyList, List.foldr_nil, List.toFinset_nil, Finset.prod_empty, one_mul,
        Finset.sdiff_empty, trace_diagTestMat_pauliString, hprod_Z]
    | cons a L ih =>
      intro hnd Q
      rw [List.nodup_cons] at hnd
      have hanot : a ∉ L.toFinset := by simpa using hnd.1
      change (Matrix.trace (diagTestMat * localTwirl 2 (layerSite p par (a, 0)) (layerSite p par (a, 1))
        (applyList L (tensorPow 2 (pauliString Q))))).re / (2 : ℝ) ^ siteCount p = _
      rw [hcomm_apply a L hnd.1, localTwirl2_pauliString_self (layerSite_pair_ne p par a) Q]
      have htofin : (a :: L).toFinset = insert a L.toFinset := by simp
      have ha_sdiff : a ∈ Finset.univ \ L.toFinset := by simp [hanot]
      have hsdiff_eq : (Finset.univ \ L.toFinset).erase a = Finset.univ \ (a :: L).toFinset := by
        ext j; simp [htofin]
      by_cases h0 : Q (layerSite p par (a, 0)) = 0 ∧ Q (layerSite p par (a, 1)) = 0
      · rw [ite_eq_left_iff.mpr fun hn => absurd h0 hn]
        rw [ih hnd.2 Q, htofin, Finset.prod_insert hanot]
        rw [← Finset.mul_prod_erase _ (fun j => cellZ j Q) ha_sdiff, hsdiff_eq]
        have hw : cellWeight a Q = 1 := by simp [cellWeight, h0]
        have hz : cellZ a Q = 1 := by simp [cellZ, h0]
        rw [hw, hz, ← htofin]; ring
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h0]
        rw [hsmul_applyList, hlin_applyList, Matrix.mul_smul, Matrix.mul_sum,
          Matrix.trace_smul, Matrix.trace_sum]
        simp only [smul_eq_mul]
        have hre_mul : (((1 / 15 : ℂ) * ∑ q : Fin 4 × Fin 4,
            Matrix.trace (diagTestMat * applyList L (if q = (0, 0) then 0 else
              tensorPow 2 (pauliString (Function.update (Function.update Q (layerSite p par (a, 0)) q.1)
                (layerSite p par (a, 1)) q.2)))))).re =
            (1 / 15 : ℝ) * ∑ q : Fin 4 × Fin 4,
              (Matrix.trace (diagTestMat * applyList L (if q = (0, 0) then 0 else
                tensorPow 2 (pauliString (Function.update (Function.update Q (layerSite p par (a, 0)) q.1)
                  (layerSite p par (a, 1)) q.2))))).re := by
          have h15 : (1 / 15 : ℂ) = ((1 / 15 : ℝ) : ℂ) := by norm_num
          rw [h15, Complex.re_ofReal_mul, Complex.re_sum]
        rw [hre_mul, mul_div_assoc, Finset.sum_div]
        have hterm : ∀ q : Fin 4 × Fin 4,
            (Matrix.trace (diagTestMat * applyList L (if q = (0, 0) then 0 else
              tensorPow 2 (pauliString (Function.update (Function.update Q (layerSite p par (a, 0)) q.1)
                (layerSite p par (a, 1)) q.2))))).re / (2 : ℝ) ^ siteCount p =
            (if q = (0, 0) then (0 : ℝ) else if (q.1 = 0 ∨ q.1 = 3) ∧ (q.2 = 0 ∨ q.2 = 3) then 1 else 0) *
              ((∏ j ∈ L.toFinset, cellWeight j Q) * ∏ j ∈ Finset.univ \ (a :: L).toFinset, cellZ j Q) := by
          intro q
          by_cases hq : q = (0, 0)
          · simp only [hq, ↓reduceIte, zero_mul]
            have hz0 : applyList L (0 : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ) = 0 := by
              have := hsmul_applyList L 0 0; simpa using this
            rw [hz0, Matrix.mul_zero, Matrix.trace_zero, Complex.zero_re, zero_div]
          · simp only [hq, ↓reduceIte]
            let Q' := Function.update (Function.update Q (layerSite p par (a, 0)) q.1) (layerSite p par (a, 1)) q.2
            rw [ih hnd.2 Q', ← Finset.mul_prod_erase _ (fun j => cellZ j Q') ha_sdiff, hsdiff_eq]
            have hQ'_other : ∀ j : Fin (p + 1), j ≠ a →
                Q' (layerSite p par (j, 0)) = Q (layerSite p par (j, 0)) ∧
                Q' (layerSite p par (j, 1)) = Q (layerSite p par (j, 1)) := by
              intro j hja
              have hd := layerSite_pair_disjoint p par hja
              dsimp only [Q']
              exact ⟨by rw [Function.update_of_ne hd.2.1, Function.update_of_ne hd.1],
                by rw [Function.update_of_ne hd.2.2.2, Function.update_of_ne hd.2.2.1]⟩
            have hW : (∏ j ∈ L.toFinset, cellWeight j Q') = ∏ j ∈ L.toFinset, cellWeight j Q := by
              refine Finset.prod_congr rfl fun j hj => ?_
              have hja : j ≠ a := fun h => hanot (h ▸ hj)
              simp only [cellWeight, (hQ'_other j hja).1, (hQ'_other j hja).2]
            have hZ : (∏ j ∈ Finset.univ \ (a :: L).toFinset, cellZ j Q') =
                ∏ j ∈ Finset.univ \ (a :: L).toFinset, cellZ j Q := by
              refine Finset.prod_congr rfl fun j hj => ?_
              have hja : j ≠ a := fun h => (Finset.mem_sdiff.mp hj).2 (by simp [htofin, h])
              simp only [cellZ, (hQ'_other j hja).1, (hQ'_other j hja).2]
            have hZa : cellZ a Q' = if (q.1 = 0 ∨ q.1 = 3) ∧ (q.2 = 0 ∨ q.2 = 3) then 1 else 0 := by
              dsimp only [cellZ, Q']
              rw [Function.update_of_ne (layerSite_pair_ne p par a), Function.update_self, Function.update_self]
            rw [hW, hZ, hZa]; ring
        simp_rw [hterm, ← Finset.sum_mul]
        have hcount : (∑ q : Fin 4 × Fin 4, if q = (0, 0) then (0 : ℝ)
            else if (q.1 = 0 ∨ q.1 = 3) ∧ (q.2 = 0 ∨ q.2 = 3) then 1 else 0) = 3 := by
          rw [Fintype.sum_prod_type]
          simp [Fin.sum_univ_four]; norm_num
        rw [hcount, htofin, Finset.prod_insert hanot]
        have hwa : cellWeight a Q = 1 / 5 := by simp [cellWeight, h0]
        rw [hwa, ← htofin]; ring
  rw [← hfull_eq, hind_L (List.finRange (p + 1)) (List.nodup_finRange (p + 1)) P]
  have hfin : (List.finRange (p + 1)).toFinset = Finset.univ := by ext j; simp
  rw [hfin, Finset.sdiff_self, Finset.prod_empty, mul_one]
  -- Now show `layerSupportStep par (fun A => (1/3)^A.card) (pauliSupp P) = ∏ j, cellWeight j P`!
  have hsup_eval : ∀ (L : List (Fin (p + 1))), L.Nodup → ∀ A : Finset (Site p),
      layerSupportStepList par L (fun B : Finset (Site p) => (1 / 3 : ℝ) ^ B.card) A =
      (∏ j ∈ L.toFinset, if layerSite p par (j, 0) ∉ A ∧ layerSite p par (j, 1) ∉ A then (1 : ℝ) else 1 / 5) *
      (1 / 3 : ℝ) ^ (A.filter fun s => ((layerSite p par).symm s).1 ∉ L.toFinset).card := by
    intro L
    induction L with
    | nil =>
      intro _ A; simp [layerSupportStepList]
    | cons a L ih =>
      intro hnd A
      rw [List.nodup_cons] at hnd
      have hanot : a ∉ L.toFinset := by simpa using hnd.1
      dsimp only [layerSupportStepList, cellSupportStep]
      have htofin : (a :: L).toFinset = insert a L.toFinset := by simp
      have hcard_split : ∀ (B : Finset (Site p)),
          (B.filter fun s => ((layerSite p par).symm s).1 ∉ L.toFinset).card =
          (B.filter fun s => ((layerSite p par).symm s).1 ∉ (a :: L).toFinset).card +
          (if layerSite p par (a, 0) ∈ B then 1 else 0) +
          (if layerSite p par (a, 1) ∈ B then 1 else 0) := by
        intro B
        let S1 := B.filter fun s => ((layerSite p par).symm s).1 ∉ L.toFinset
        let S2 := B.filter fun s => ((layerSite p par).symm s).1 ∉ (a :: L).toFinset
        let T := B.filter fun s => ((layerSite p par).symm s).1 = a
        have hdisj : Disjoint S2 T := by
          rw [Finset.disjoint_left]; intro s hs2 hsT
          simp only [S2, T, Finset.mem_filter, htofin, Finset.mem_insert, not_or] at hs2 hsT
          exact hs2.2.1 hsT.2
        have hunion : S1 = S2 ∪ T := by
          ext s; simp only [S1, S2, T, Finset.mem_union, Finset.mem_filter, htofin, Finset.mem_insert, not_or]
          by_cases h : ((layerSite p par).symm s).1 = a <;> simp [h, hanot]
        have hTcard : T.card = (if layerSite p par (a, 0) ∈ B then 1 else 0) +
            (if layerSite p par (a, 1) ∈ B then 1 else 0) := by
          have hTeq : T = (if layerSite p par (a, 0) ∈ B then {layerSite p par (a, 0)} else ∅) ∪
              (if layerSite p par (a, 1) ∈ B then {layerSite p par (a, 1)} else ∅) := by
            ext s; simp only [T, Finset.mem_filter, Finset.mem_union]
            obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p par).surjective s
            simp only [Equiv.symm_apply_apply]
            by_cases hj : j = a
            · subst j; fin_cases b
              · by_cases h0 : layerSite p par (a, 0) ∈ B <;>
                  by_cases h1 : layerSite p par (a, 1) ∈ B <;>
                  simp [h0, h1, layerSite_pair_ne p par a]
              · by_cases h0 : layerSite p par (a, 0) ∈ B <;>
                  by_cases h1 : layerSite p par (a, 1) ∈ B <;>
                  simp [h0, h1, (layerSite_pair_ne p par a).symm]
            · have hne0 : layerSite p par (j, b) ≠ layerSite p par (a, 0) := fun h =>
                hj (congrArg Prod.fst ((layerSite p par).injective h))
              have hne1 : layerSite p par (j, b) ≠ layerSite p par (a, 1) := fun h =>
                hj (congrArg Prod.fst ((layerSite p par).injective h))
              by_cases h0 : layerSite p par (a, 0) ∈ B <;>
                by_cases h1 : layerSite p par (a, 1) ∈ B <;>
                simp [hj, h0, h1, hne0, hne1]
          rw [hTeq, Finset.card_union_of_disjoint]
          · split_ifs <;> simp
          · rw [Finset.disjoint_left]; intro s h1 h2
            split_ifs at h1 h2 <;> simp_all [layerSite_pair_ne p par a]
        change S1.card = S2.card + _ + _
        rw [hunion, Finset.card_union_of_disjoint hdisj, hTcard]; omega
      by_cases h0 : layerSite p par (a, 0) ∉ A ∧ layerSite p par (a, 1) ∉ A
      · rw [ite_eq_left_iff.mpr fun hn => absurd h0 hn, ih hnd.2 A, htofin, Finset.prod_insert hanot]
        rw [ite_eq_left_iff.mpr fun hn => absurd h0 hn, one_mul, hcard_split A]
        simp [h0, htofin]
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h0, ih hnd.2, ih hnd.2, ih hnd.2, htofin,
          Finset.prod_insert hanot, ite_eq_right_iff.mpr fun hp => absurd hp h0]
        -- All three modified sets agree with `A` on all cells `j ≠ a`!
        have hsame : ∀ B : Finset (Site p),
            (∀ j : Fin (p + 1), j ≠ a →
              (layerSite p par (j, 0) ∈ B ↔ layerSite p par (j, 0) ∈ A) ∧
              (layerSite p par (j, 1) ∈ B ↔ layerSite p par (j, 1) ∈ A)) →
            (∏ j ∈ L.toFinset, if layerSite p par (j, 0) ∉ B ∧ layerSite p par (j, 1) ∉ B then (1 : ℝ) else 1 / 5) =
            (∏ j ∈ L.toFinset, if layerSite p par (j, 0) ∉ A ∧ layerSite p par (j, 1) ∉ A then (1 : ℝ) else 1 / 5) ∧
            (B.filter fun s => ((layerSite p par).symm s).1 ∉ (a :: L).toFinset) =
            (A.filter fun s => ((layerSite p par).symm s).1 ∉ (a :: L).toFinset) := by
          intro B hB
          refine ⟨Finset.prod_congr rfl fun j hj => ?_, ?_⟩
          · have hja : j ≠ a := fun h => hanot (h ▸ hj)
            simp only [(hB j hja).1, (hB j hja).2]
          · ext s; simp only [Finset.mem_filter, htofin, Finset.mem_insert, not_or]
            obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p par).surjective s
            simp only [Equiv.symm_apply_apply]
            constructor
            · rintro ⟨hmem, hja, hjL⟩
              refine ⟨?_, hja, hjL⟩
              fin_cases b
              · exact (hB j hja).1.mp hmem
              · exact (hB j hja).2.mp hmem
            · rintro ⟨hmem, hja, hjL⟩
              refine ⟨?_, hja, hjL⟩
              fin_cases b
              · exact (hB j hja).1.mpr hmem
              · exact (hB j hja).2.mpr hmem
        have hB1 := hsame (insert (layerSite p par (a, 0))
            ((A.erase (layerSite p par (a, 0))).erase (layerSite p par (a, 1)))) fun j hja => by
          have hd := layerSite_pair_disjoint p par hja
          simp [hd.1, hd.2.1, hd.2.2.1, hd.2.2.2]
        have hB2 := hsame (insert (layerSite p par (a, 1))
            ((A.erase (layerSite p par (a, 0))).erase (layerSite p par (a, 1)))) fun j hja => by
          have hd := layerSite_pair_disjoint p par hja
          simp [hd.1, hd.2.1, hd.2.2.1, hd.2.2.2]
        have hB3 := hsame (insert (layerSite p par (a, 0)) (insert (layerSite p par (a, 1)) A)) fun j hja => by
          have hd := layerSite_pair_disjoint p par hja
          simp [hd.1, hd.2.1, hd.2.2.1, hd.2.2.2]
        rw [hB1.1, hB2.1, hB3.1, hcard_split, hcard_split, hcard_split, hB1.2, hB2.2, hB3.2]
        have hne_a := layerSite_pair_ne p par a
        simp only [Finset.mem_insert, Finset.mem_erase, ne_eq, true_or, or_true, hne_a, hne_a.symm,
          not_true_eq_false, false_and, and_false, or_false, false_or, ↓reduceIte, htofin, add_zero, pow_add, pow_one]
        ring
  rw [layerSupportStep, hsup_eval (List.finRange (p + 1)) (List.nodup_finRange (p + 1)) (pauliSupp P), hfin]
  have hfilt0 : ((pauliSupp P).filter fun s => ((layerSite p par).symm s).1 ∉ (Finset.univ : Finset (Fin (p + 1)))) = ∅ := by
    ext s; simp
  rw [hfilt0, Finset.card_empty, pow_zero, mul_one]
  refine Finset.prod_congr rfl fun j _ => ?_
  simp only [cellWeight, pauliSupp, Finset.mem_filter, Finset.mem_univ, true_and, not_not]

lemma brickworkTwirl_add (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (X Y : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ),
      brickworkTwirl t par0 d (X + Y) = brickworkTwirl t par0 d X + brickworkTwirl t par0 d Y
  | 0, _, _ => rfl
  | d + 1, X, Y => by dsimp only [brickworkTwirl]; rw [brickworkTwirl_add t par0 d X Y, layerTwirl_add]

lemma brickworkTwirl_smul (t : ℕ) {p : ℕ} (par0 : ℕ) :
    ∀ (d : ℕ) (c : ℂ) (X : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ),
      brickworkTwirl t par0 d (c • X) = c • brickworkTwirl t par0 d X
  | 0, _, _ => rfl
  | d + 1, c, X => by dsimp only [brickworkTwirl]; rw [brickworkTwirl_smul t par0 d c X, layerTwirl_smul]

lemma brickworkTwirl_zero (t : ℕ) {p : ℕ} (par0 d : ℕ) :
    brickworkTwirl t par0 d (0 : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) = 0 := by
  have := brickworkTwirl_smul t (p := p) par0 d 0 (0 : Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ)
  simpa using this

lemma brickworkTwirl_sum (t : ℕ) {p : ℕ} (par0 d : ℕ) {ι : Type*} [DecidableEq ι] (s : Finset ι)
    (f : ι → Matrix (Fin t → Basis p) (Fin t → Basis p) ℂ) :
    brickworkTwirl t par0 d (∑ i ∈ s, f i) = ∑ i ∈ s, brickworkTwirl t par0 d (f i) := by
  induction s using Finset.induction_on with
  | empty => simpa using brickworkTwirl_zero t par0 d
  | insert a s ha ih => rw [Finset.sum_insert ha, brickworkTwirl_add, ih, Finset.sum_insert ha]

/-- Exact support-chain evaluation for any depth `d ≥ 1` and any Pauli string `P`! -/
lemma diag_brickworkTwirl_pauliString {p : ℕ} :
    ∀ (d : ℕ) (_hd : 1 ≤ d) (par0 : ℕ) (P : Site p → Fin 4),
      (Matrix.trace (diagTestMat * brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P)))).re /
        (2 : ℝ) ^ siteCount p =
      supportDiagVal par0 d (pauliSupp P) := by
  intro d
  induction d with
  | zero => intro hd; omega
  | succ d ih =>
    intro _ par0 P
    by_cases hd0 : d = 0
    · subst hd0
      simp only [brickworkTwirl, add_zero, supportDiagVal]
      exact diag_layerTwirl_pauliString par0 P
    · have hd1 : 1 ≤ d := by omega
      rw [brickworkTwirl_succ_right]
      let F : Finset (Site p) → ℝ := supportDiagVal (par0 + 1) d
      let applyList : List (Fin (p + 1)) → Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ →
          Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ := fun L X =>
        L.foldr (fun j M => localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) M) X
      have hlin_L : ∀ (L : List (Fin (p + 1))) {ι : Type} (s : Finset ι)
          (f : ι → Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ),
          applyList L (∑ i ∈ s, f i) = ∑ i ∈ s, applyList L (f i) := by
        intro L; induction L with
        | nil => intro _ _ _; rfl
        | cons j js ihL =>
          intro ι s f
          change localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (applyList js (∑ i ∈ s, f i)) =
            ∑ i ∈ s, localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (applyList js (f i))
          rw [ihL s f]
          exact map_sum (localTwirlLin 2 _ _ (layerSite_pair_ne p par0 j)) _ s
      have hsmul_L : ∀ (L : List (Fin (p + 1))) (c : ℂ) (X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ),
          applyList L (c • X) = c • applyList L X := by
        intro L; induction L with
        | nil => intro _ _; rfl
        | cons j js ihL =>
          intro c X
          change localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (applyList js (c • X)) =
            c • localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (applyList js X)
          rw [ihL c X]
          exact map_smul (localTwirlLin 2 _ _ (layerSite_pair_ne p par0 j)) c _
      have hcomm_apply : ∀ (a : Fin (p + 1)) (L : List (Fin (p + 1))), a ∉ L →
          ∀ X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
            localTwirl 2 (layerSite p par0 (a, 0)) (layerSite p par0 (a, 1)) (applyList L X) =
            applyList L (localTwirl 2 (layerSite p par0 (a, 0)) (layerSite p par0 (a, 1)) X) := by
        intro a L
        induction L with
        | nil => intro _ _; rfl
        | cons b bs ihb =>
          intro hnot X
          have hba : a ≠ b := fun h => hnot (h ▸ List.mem_cons_self)
          have ha_bs : a ∉ bs := fun h => hnot (List.mem_cons_of_mem b h)
          have hd := layerSite_pair_disjoint p par0 hba
          change localTwirl 2 (layerSite p par0 (a, 0)) (layerSite p par0 (a, 1))
              (localTwirl 2 (layerSite p par0 (b, 0)) (layerSite p par0 (b, 1)) (applyList bs X)) =
            localTwirl 2 (layerSite p par0 (b, 0)) (layerSite p par0 (b, 1))
              (applyList bs (localTwirl 2 (layerSite p par0 (a, 0)) (layerSite p par0 (a, 1)) X))
          rw [localTwirl_comm_of_disjoint 2 (layerSite_pair_ne p par0 a) (layerSite_pair_ne p par0 b)
            hd.1 hd.2.1 hd.2.2.1 hd.2.2.2, ihb ha_bs X]
      have hL_eval : ∀ (L : List (Fin (p + 1))), L.Nodup → ∀ Q : Site p → Fin 4,
          (Matrix.trace (diagTestMat * brickworkTwirl 2 (par0 + 1) d (applyList L (tensorPow 2 (pauliString Q))))).re /
            (2 : ℝ) ^ siteCount p =
          layerSupportStepList par0 L F (pauliSupp Q) := by
        intro L
        induction L with
        | nil =>
          intro _ Q; dsimp only [applyList, List.foldr_nil, layerSupportStepList, F]
          exact ih hd1 (par0 + 1) Q
        | cons a L ihL =>
          intro hnd Q
          rw [List.nodup_cons] at hnd
          dsimp only [layerSupportStepList, cellSupportStep]
          change (Matrix.trace (diagTestMat * brickworkTwirl 2 (par0 + 1) d
            (localTwirl 2 (layerSite p par0 (a, 0)) (layerSite p par0 (a, 1))
              (applyList L (tensorPow 2 (pauliString Q)))))).re / (2 : ℝ) ^ siteCount p = _
          rw [hcomm_apply a L hnd.1, localTwirl2_pauliString_self (layerSite_pair_ne p par0 a) Q]
          have hmem0 : layerSite p par0 (a, 0) ∉ pauliSupp Q ↔ Q (layerSite p par0 (a, 0)) = 0 := by
            simp [pauliSupp]
          have hmem1 : layerSite p par0 (a, 1) ∉ pauliSupp Q ↔ Q (layerSite p par0 (a, 1)) = 0 := by
            simp [pauliSupp]
          by_cases h0 : Q (layerSite p par0 (a, 0)) = 0 ∧ Q (layerSite p par0 (a, 1)) = 0
          · have h0' : layerSite p par0 (a, 0) ∉ pauliSupp Q ∧ layerSite p par0 (a, 1) ∉ pauliSupp Q :=
              ⟨hmem0.mpr h0.1, hmem1.mpr h0.2⟩
            rw [ite_eq_left_iff.mpr fun hn => absurd h0 hn, ite_eq_left_iff.mpr fun hn => absurd h0' hn]
            exact ihL hnd.2 Q
          · have h0' : ¬ (layerSite p par0 (a, 0) ∉ pauliSupp Q ∧ layerSite p par0 (a, 1) ∉ pauliSupp Q) :=
              fun h => h0 ⟨hmem0.mp h.1, hmem1.mp h.2⟩
            rw [ite_eq_right_iff.mpr fun hp => absurd hp h0, ite_eq_right_iff.mpr fun hp => absurd hp h0',
              hsmul_L, hlin_L, brickworkTwirl_smul, brickworkTwirl_sum,
              Matrix.mul_smul, Matrix.mul_sum, Matrix.trace_smul, Matrix.trace_sum]
            simp only [smul_eq_mul]
            have h15 : (1 / 15 : ℂ) = ((1 / 15 : ℝ) : ℂ) := by norm_num
            rw [h15, Complex.re_ofReal_mul, Complex.re_sum, mul_div_assoc, Finset.sum_div]
            have hq_val : ∀ q : Fin 4 × Fin 4,
                (Matrix.trace (diagTestMat * brickworkTwirl 2 (par0 + 1) d (applyList L (if q = (0, 0) then 0 else
                  tensorPow 2 (pauliString (Function.update (Function.update Q (layerSite p par0 (a, 0)) q.1)
                    (layerSite p par0 (a, 1)) q.2)))))).re / (2 : ℝ) ^ siteCount p =
                if q = (0, 0) then 0 else
                  layerSupportStepList par0 L F
                    (if q.1 ≠ 0 ∧ q.2 ≠ 0 then
                        insert (layerSite p par0 (a, 0)) (insert (layerSite p par0 (a, 1)) (pauliSupp Q))
                     else if q.1 ≠ 0 then
                        insert (layerSite p par0 (a, 0)) (((pauliSupp Q).erase (layerSite p par0 (a, 0))).erase (layerSite p par0 (a, 1)))
                     else
                        insert (layerSite p par0 (a, 1)) (((pauliSupp Q).erase (layerSite p par0 (a, 0))).erase (layerSite p par0 (a, 1)))) := by
              intro q
              by_cases hq : q = (0, 0)
              · simp only [hq, ↓reduceIte]
                have hz1 : applyList L (0 : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ) = 0 := by
                  have := hsmul_L L 0 0; simpa using this
                rw [hz1, brickworkTwirl_zero, Matrix.mul_zero, Matrix.trace_zero, Complex.zero_re, zero_div]
              · simp only [hq, ↓reduceIte, ihL hnd.2]
                congr 1
                ext s
                have hne_a := layerSite_pair_ne p par0 a
                by_cases hq1 : q.1 ≠ 0 <;> by_cases hq2 : q.2 ≠ 0
                · rw [ite_eq_left_iff.mpr fun hn => absurd ⟨hq1, hq2⟩ hn]
                  simp only [pauliSupp, Finset.mem_insert, Finset.mem_filter, Finset.mem_univ, true_and]
                  by_cases hs1 : s = layerSite p par0 (a, 1)
                  · subst hs1; simp [hq2]
                  · by_cases hs0 : s = layerSite p par0 (a, 0)
                    · subst hs0; simp [hs1, hq1]
                    · simp [hs0, hs1]
                · push Not at hq2
                  have hnot12 : ¬ (q.1 ≠ 0 ∧ q.2 ≠ 0) := fun h => h.2 hq2
                  rw [ite_eq_right_iff.mpr fun hp => absurd hp hnot12,
                    ite_eq_left_iff.mpr fun hn => absurd hq1 hn]
                  simp only [pauliSupp, Finset.mem_insert, Finset.mem_erase, Finset.mem_filter,
                    Finset.mem_univ, true_and]
                  by_cases hs1 : s = layerSite p par0 (a, 1)
                  · subst hs1; simp [hne_a.symm, hq2]
                  · by_cases hs0 : s = layerSite p par0 (a, 0)
                    · subst hs0; simp [hs1, hq1]
                    · simp [hs0, hs1]
                · push Not at hq1
                  have hnot12 : ¬ (q.1 ≠ 0 ∧ q.2 ≠ 0) := fun h => h.1 hq1
                  have hnot1 : ¬ (q.1 ≠ 0) := fun h => h hq1
                  rw [ite_eq_right_iff.mpr fun hp => absurd hp hnot12,
                    ite_eq_right_iff.mpr fun hp => absurd hp hnot1]
                  simp only [pauliSupp, Finset.mem_insert, Finset.mem_erase, Finset.mem_filter,
                    Finset.mem_univ, true_and]
                  by_cases hs1 : s = layerSite p par0 (a, 1)
                  · subst hs1; simp [hq2]
                  · by_cases hs0 : s = layerSite p par0 (a, 0)
                    · subst hs0; simp [hne_a, hq1]
                    · simp [hs0, hs1]
                · push Not at hq1 hq2
                  exact absurd (Prod.ext hq1 hq2) hq
            simp_rw [hq_val]
            rw [Fintype.sum_prod_type]
            simp only [Fin.sum_univ_four, Prod.mk.injEq, Fin.reduceEq, and_self, and_false, false_and,
              ne_eq, not_true_eq_false, not_false_eq_true, ↓reduceIte]
            ring
      -- Connect `applyList (List.finRange (p + 1))` to `layerTwirl 2 par0`!
      have hfull : applyList (List.finRange (p + 1)) (tensorPow 2 (pauliString P)) =
          layerTwirl 2 par0 (tensorPow 2 (pauliString P)) := by
        apply matToEucl.injective
        rw [layerTwirl_eq_noncommProd]
        let Pj : Fin (p + 1) → Module.End ℂ (MatEucl (Fin 2 → Basis p)) := fun j =>
          localTwirlOp 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (layerSite_pair_ne p par0 j)
        have hcomm : ∀ S : Finset (Fin (p + 1)), (S : Set (Fin (p + 1))).Pairwise (Function.onFun Commute Pj) :=
          fun S => (layerLocalTwirl_pairwise_comm 2 par0).mono (Finset.subset_univ S)
        have hnodup : ∀ (L : List (Fin (p + 1))), L.Nodup →
            ∀ X : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
              matToEucl (applyList L X) = (L.toFinset.noncommProd Pj (hcomm L.toFinset)) (matToEucl X) := by
          intro L; induction L with
          | nil => intro _ X; simp [applyList]
          | cons j js ihL =>
            intro hnd X; rw [List.nodup_cons] at hnd
            have hjnot : j ∉ js.toFinset := by simpa using hnd.1
            dsimp only [applyList, List.foldr_cons]
            have h1 : matToEucl (localTwirl 2 (layerSite p par0 (j, 0)) (layerSite p par0 (j, 1)) (applyList js X)) =
                Pj j (matToEucl (applyList js X)) := by
              dsimp only [Pj, localTwirlOp]; rw [toEuclOp_apply]; rfl
            rw [h1, ihL hnd.2 X, ← Module.End.mul_apply]
            have htofin : (j :: js).toFinset = insert j js.toFinset := by simp
            have hins := Finset.noncommProd_insert_of_notMem js.toFinset j Pj (hcomm (insert j js.toFinset)) hjnot
            congr 1; rw [← hins]; congr 1; exact htofin.symm
        have hfin : (List.finRange (p + 1)).toFinset = Finset.univ := by ext j; simp
        have h := hnodup (List.finRange (p + 1)) (List.nodup_finRange (p + 1)) (tensorPow 2 (pauliString P))
        rw [h]; congr 1; congr 1
      rw [← hfull]
      exact hL_eval (List.finRange (p + 1)) (List.nodup_finRange (p + 1)) P

private def prodConj2 {α : Type*} (B : Matrix α α ℂ) : Matrix (Fin 2 → α) (Fin 2 → α) ℂ :=
  fun u v => B (u 0) (v 0) * Bᴴ (u 1) (v 1)

private lemma tensorPow2_conj_prod {α : Type*} [Fintype α] [DecidableEq α]
    (A B : Matrix α α ℂ) :
    tensorPow 2 A * prodConj2 B * (tensorPow 2 A)ᴴ = prodConj2 (A * B * Aᴴ) := by
  ext u v
  simp only [prodConj2, Matrix.mul_apply, Matrix.conjTranspose_apply, tensorPow, Fin.prod_univ_two, star_mul']
  let e2 : (Fin 2 → α) ≃ α × α :=
    { toFun := fun w => (w 0, w 1), invFun := fun q k => if k = 0 then q.1 else q.2,
      left_inv := fun w => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
  have hinner : ∀ w₀ w₁ : α,
      (∑ z : Fin 2 → α,
        A (u 0) (z 0) * A (u 1) (z 1) * (B (z 0) (e2.symm (w₀, w₁) 0) * star (B (e2.symm (w₀, w₁) 1) (z 1)))) *
      (star (A (v 0) (e2.symm (w₀, w₁) 0)) * star (A (v 1) (e2.symm (w₀, w₁) 1))) =
      ((∑ z₀ : α, A (u 0) z₀ * B z₀ w₀) * star (A (v 0) w₀)) *
      ((∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) * star (A (v 1) w₁)) := by
    intro w₀ w₁
    rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
    have hsep : (∑ z₀ : α, ∑ z₁ : α, A (u 0) z₀ * A (u 1) z₁ * (B z₀ w₀ * star (B w₁ z₁))) =
        (∑ z₀ : α, A (u 0) z₀ * B z₀ w₀) * (∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) := by
      rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun z₀ _ => ?_
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun z₁ _ => by ring
    change (∑ z₀ : α, ∑ z₁ : α, A (u 0) z₀ * A (u 1) z₁ * (B z₀ w₀ * star (B w₁ z₁))) *
      (star (A (v 0) w₀) * star (A (v 1) w₁)) = _
    rw [hsep]; ring
  have hlhs : (∑ w₀ : α, ∑ w₁ : α,
      ((∑ z₀ : α, A (u 0) z₀ * B z₀ w₀) * star (A (v 0) w₀)) *
      ((∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) * star (A (v 1) w₁))) =
      (∑ w₀ : α, (∑ z₀ : α, A (u 0) z₀ * B z₀ w₀) * star (A (v 0) w₀)) *
      (∑ w₁ : α, (∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) * star (A (v 1) w₁)) :=
    (Finset.sum_mul_sum _ _ _ _).symm
  calc _ = ∑ w₀ : α, ∑ w₁ : α,
          ((∑ z₀ : α, A (u 0) z₀ * B z₀ w₀) * star (A (v 0) w₀)) *
          ((∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) * star (A (v 1) w₁)) :=
        Finset.sum_congr rfl fun w₀ _ => Finset.sum_congr rfl fun w₁ _ => hinner w₀ w₁
    _ = _ := by
        rw [hlhs]; congr 1
        have hstar : star ((A * B * Aᴴ) (v 1) (u 1)) =
            ∑ w₁ : α, (∑ z₁ : α, A (u 1) z₁ * star (B w₁ z₁)) * star (A (v 1) w₁) := by
          have h1 : (A * B * Aᴴ)ᴴ (u 1) (v 1) = star ((A * B * Aᴴ) (v 1) (u 1)) := rfl
          have h2 : (A * B * Aᴴ)ᴴ = (A * Bᴴ) * Aᴴ := by
            rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, Matrix.mul_assoc]
          rw [← h1, h2]
          simp only [Matrix.mul_apply, Matrix.conjTranspose_apply]
        exact hstar.symm

private lemma trace_diagTestMat_prod_conj {p : ℕ} (M : RegisterMatrix p) :
    Matrix.trace (diagTestMat * prodConj2 M) =
      ∑ x : Basis p, ((‖M x x‖ ^ 2 : ℝ) : ℂ) := by
  have htr : Matrix.trace (diagTestMat * prodConj2 M) =
      ∑ u : Fin 2 → Basis p, if u 0 = u 1 then ((‖M (u 0) (u 0)‖ ^ 2 : ℝ) : ℂ) else 0 := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun u _ => ?_
    dsimp only [diagTestMat, prodConj2]
    rw [Finset.sum_eq_single u]
    · by_cases h : u 0 = u 1
      · simp only [true_and, h, ↓reduceIte, one_mul, Matrix.conjTranspose_apply, Complex.star_def,
          Complex.mul_conj, Complex.normSq_eq_norm_sq]
      · simp [h]
    · intro v _ hv; simp [hv.symm]
    · intro h; exact absurd (Finset.mem_univ u) h
  rw [htr]
  let e2 : (Fin 2 → Basis p) ≃ Basis p × Basis p :=
    { toFun := fun w => (w 0, w 1), invFun := fun q k => if k = 0 then q.1 else q.2,
      left_inv := fun w => by funext k; fin_cases k <;> rfl, right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e2.symm, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun x _ => ?_
  rw [Finset.sum_eq_single x]
  · simp [e2]
  · intro y _ hy; simp [e2, hy.symm]
  · intro h; exact absurd (Finset.mem_univ x) h

/-- **2-Copy Lemma B1 (Diagonal Second Moment Bound)**:
For `1 ≤ p`, `1 ≤ d`, any starting parity `par0`, and ANY unitary `B : UnitaryGroup (Basis p)`:
`E_U[(1/D) ∑_x |(U B Uᴴ)_{xx}|²] ≤ |(1/D) Tr(B)|² + (16/25)^d + 2/2^n`! -/
theorem two_copy_diag_bound {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    (B : UnitaryGroup (Basis p)) :
    (∫ U : Circuit p d,
      ((1 / (2 : ℝ) ^ siteCount p) *
        ∑ x : Basis p, ‖(subCircuitOp par0 d U * B.val * (subCircuitOp par0 d U)ᴴ) x x‖ ^ 2)
      ∂(circuitLaw p d : Measure (Circuit p d))) ≤
      ‖Matrix.trace B.val / (2 : ℂ) ^ siteCount p‖ ^ 2 +
        (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hDpos : 0 < D := by positivity
  let c : (Site p → Fin 4) → ℂ := fun P => hsInner (pauliString P) B.val / (2 : ℂ) ^ siteCount p
  let X0 : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ := prodConj2 B.val
  have hX0_eq : X0 = ∑ P : Site p → Fin 4, ∑ Q : Site p → Fin 4, (c P * star (c Q)) • pauliProd2 P Q := by
    have hB := pauliString_expand B.val
    have hBh : B.valᴴ = ∑ Q : Site p → Fin 4, star (c Q) • pauliString Q := by
      conv_lhs => rw [hB]
      rw [Matrix.conjTranspose_sum]
      refine Finset.sum_congr rfl fun Q _ => by rw [Matrix.conjTranspose_smul, pauliString_conjTranspose]
    ext u v
    dsimp only [X0, prodConj2]
    have hB0 : B.val (u 0) (v 0) = (∑ P : Site p → Fin 4, c P • pauliString P) (u 0) (v 0) :=
      congrFun (congrFun hB (u 0)) (v 0)
    have hB1 : B.valᴴ (u 1) (v 1) = (∑ Q : Site p → Fin 4, star (c Q) • pauliString Q) (u 1) (v 1) :=
      congrFun (congrFun hBh (u 1)) (v 1)
    rw [hB0, hB1]
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, pauliProd2]
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun P _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun Q _ => by ring
  have hpt : ∀ U : Circuit p d,
      (((1 / D) * ∑ x : Basis p, ‖(subCircuitOp par0 d U * B.val * (subCircuitOp par0 d U)ᴴ) x x‖ ^ 2 : ℝ) : ℂ) =
      ((1 / (D : ℂ))) * Matrix.trace (diagTestMat *
        (tensorPow 2 (subCircuitOp par0 d U) * X0 * (tensorPow 2 (subCircuitOp par0 d U))ᴴ)) := by
    intro U
    rw [tensorPow2_conj_prod (subCircuitOp par0 d U) B.val,
      trace_diagTestMat_prod_conj (subCircuitOp par0 d U * B.val * (subCircuitOp par0 d U)ᴴ)]
    push_cast; rfl
  have hint_mat : ∀ x y : Fin 2 → Basis p, Integrable (fun U : Circuit p d =>
      (tensorPow 2 (subCircuitOp par0 d U) * X0 * (tensorPow 2 (subCircuitOp par0 d U))ᴴ) x y)
      (circuitLaw p d : Measure (Circuit p d)) := by
    intro x y
    have hT := (tensorPow_continuous 2).comp (continuous_subCircuitOp (p := p) par0 d)
    exact ((continuous_apply y).comp ((continuous_apply x).comp
      ((hT.matrix_mul (continuous_const : Continuous fun _ => X0)).matrix_mul hT.matrix_conjTranspose))).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
  have hint_eq : ((∫ U : Circuit p d,
        ((1 / D) * ∑ x : Basis p, ‖(subCircuitOp par0 d U * B.val * (subCircuitOp par0 d U)ᴴ) x x‖ ^ 2)
        ∂(circuitLaw p d : Measure (Circuit p d)) : ℝ) : ℂ) =
      (1 / (D : ℂ)) * Matrix.trace (diagTestMat * brickworkTwirl 2 par0 d X0) := by
    rw [ofReal_integral, integral_congr_ae (Filter.Eventually.of_forall hpt),
      integral_const_mul]
    congr 1
    let D0 : (Fin 2 → Basis p) → (Fin 2 → Basis p) → ℂ := fun y x => diagTestMat y x
    have htr_F : ∀ A : Matrix (Fin 2 → Basis p) (Fin 2 → Basis p) ℂ,
        Matrix.trace (diagTestMat * A) = ∑ y : Fin 2 → Basis p, ∑ x : Fin 2 → Basis p, D0 y x * A x y := fun A => by
      simp [D0, Matrix.trace, Matrix.diag, Matrix.mul_apply]
    simp_rw [htr_F]
    rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint_mat x y).const_mul (D0 y x)]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [integral_finsetSum _ fun x _ => (hint_mat x y).const_mul (D0 y x)]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [integral_const_mul, brickworkTwirl_eq_integral_forward 2 par0 d X0 x y]
  have hbw_kill : ∀ P Q : Site p → Fin 4, P ≠ Q → brickworkTwirl 2 par0 d (pauliProd2 P Q) = 0 := by
    intro P Q hne
    have hd_eq : d = (d - 1) + 1 := by omega
    rw [hd_eq, brickworkTwirl_succ_right, layerTwirl2_pauliProd2_ne par0 hne, brickworkTwirl_zero]
  have hbw_X0 : brickworkTwirl 2 par0 d X0 =
      ∑ P : Site p → Fin 4, (((‖c P‖ ^ 2 : ℝ) : ℂ)) • brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P)) := by
    rw [hX0_eq, brickworkTwirl_sum]
    refine Finset.sum_congr rfl fun P _ => ?_
    rw [brickworkTwirl_sum, Finset.sum_eq_single P]
    · rw [brickworkTwirl_smul, pauliProd2_self, Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    · intro Q _ hQP; rw [brickworkTwirl_smul, hbw_kill P Q hQP.symm, smul_zero]
    · intro h; exact absurd (Finset.mem_univ P) h
  have hre := congrArg Complex.re hint_eq
  rw [Complex.ofReal_re, hbw_X0, Matrix.mul_sum, Matrix.trace_sum] at hre
  have h1D : (1 / (D : ℂ)) = ((1 / D : ℝ) : ℂ) := by push_cast; rfl
  rw [h1D, Complex.re_ofReal_mul, Complex.re_sum, Finset.mul_sum] at hre
  have hre_term : ∀ P : Site p → Fin 4,
      (1 / D) * (Matrix.trace (diagTestMat * (((‖c P‖ ^ 2 : ℝ) : ℂ)) •
        brickworkTwirl 2 par0 d (tensorPow 2 (pauliString P)))).re =
      ‖c P‖ ^ 2 * supportDiagVal par0 d (pauliSupp P) := by
    intro P
    rw [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, Complex.re_ofReal_mul]
    rw [← diag_brickworkTwirl_pauliString d hd par0 P]
    dsimp only [D]; ring
  simp_rw [hre_term] at hre
  rw [hre]
  -- Split off `P = 0`: `supportDiagVal par0 d ∅ = 1`, and for `P ≠ 0`, `supportDiagVal ≤ (16/25)^d + 2/D`!
  have hval_empty : supportDiagVal (p := p) par0 d ∅ = 1 := by
    rw [← show pauliSupp (0 : Site p → Fin 4) = ∅ by ext s; simp [pauliSupp]]
    rw [← diag_brickworkTwirl_pauliString d hd par0 0]
    have h1 : tensorPow 2 (pauliString (0 : Site p → Fin 4)) = permOp (Basis p) 1 := by
      rw [show (0 : Site p → Fin 4) = fun _ => 0 from rfl, pauliString_zero, tensorPow_one, permOp_one]
    have hfix : brickworkTwirl 2 par0 d (permOp (Basis p) 1) = permOp (Basis p) 1 := by
      have := brickworkTwirl_twirl 2 par0 d (permOp (Basis p) 1); rwa [twirl_permOp] at this
    rw [h1, hfix, ← h1, trace_diagTestMat_pauliString]
    simp
  have hval_nonempty : ∀ P : Site p → Fin 4, P ≠ 0 →
      supportDiagVal par0 d (pauliSupp P) ≤ (16 / 25 : ℝ) ^ d + 2 / D := by
    intro P hP
    have hex : ∃ s₀ : Site p, P s₀ ≠ 0 := by by_contra hall; push Not at hall; exact hP (funext hall)
    rcases hex with ⟨s₀, hs₀⟩
    let Q₁ : Site p → Fin 4 := fun s => if s = s₀ then 3 else 0
    have hsub : pauliSupp Q₁ ⊆ pauliSupp P := by
      intro s hs; simp only [pauliSupp, Finset.mem_filter, Finset.mem_univ, true_and, Q₁] at hs ⊢
      split_ifs at hs with heq
      · subst heq; exact hs₀
      · exact absurd rfl hs
    have hmono := supportDiagVal_antitone d par0 (pauliSupp Q₁) (pauliSupp P) hsub
    refine le_trans hmono ?_
    -- Express `supportDiagVal par0 d (pauliSupp Q₁)` as average over `x` of `two_copy_overlap_bound_forward`!
    rw [← diag_brickworkTwirl_pauliString d hd par0 Q₁]
    let e_x : Basis p → Basis p → ℂ := fun x y => if y = x then 1 else 0
    have hex_norm : ∀ x : Basis p, ∑ y : Basis p, ‖e_x x y‖ ^ 2 = 1 := fun x => by
      dsimp only [e_x]; rw [Finset.sum_eq_single x] <;> simp
    have hdiag_sum : Matrix.trace (diagTestMat * brickworkTwirl 2 par0 d (tensorPow 2 (pauliString Q₁))) =
        ∑ x : Basis p, Matrix.trace (overlapTestMat (e_x x) (e_x x) *
          brickworkTwirl 2 par0 d (tensorPow 2 (pauliString Q₁))) := by
      rw [← Matrix.trace_sum, ← Matrix.sum_mul]
      congr 2; ext u v
      simp only [diagTestMat, Matrix.sum_apply, overlapTestMat, e_x]
      by_cases h : u = v ∧ u 0 = u 1
      · rcases h with ⟨rfl, h01⟩
        rw [ite_eq_left_iff.mpr fun hn => absurd ⟨rfl, h01⟩ hn]
        symm; rw [Finset.sum_eq_single (u 0)]
        · simp [h01]
        · intro x _ hx; simp [hx.symm]
        · intro h; exact absurd (Finset.mem_univ (u 0)) h
      · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
        symm; refine Finset.sum_eq_zero fun x _ => ?_
        by_cases h1 : u 0 = x ∧ v 1 = x ∧ u 1 = x ∧ v 0 = x
        · exfalso; apply h; refine ⟨?_, h1.1.trans h1.2.2.1.symm⟩
          funext k; fin_cases k
          · exact h1.1.trans h1.2.2.2.symm
          · exact h1.2.2.1.trans h1.2.1.symm
        · by_cases ha : u 0 = x
          · by_cases hb : v 1 = x
            · by_cases hc : u 1 = x
              · have hd' : v 0 ≠ x := fun hd' => h1 ⟨ha, hb, hc, hd'⟩
                simp [ha, hb, hc, hd']
              · simp [ha, hb, hc]
            · simp [ha, hb]
          · simp [ha]
    rw [hdiag_sum, Complex.re_sum, Finset.sum_div]
    have hcard : (Fintype.card (Basis p) : ℝ) = D := by
      rw [Fintype.card_pi, Finset.prod_const, Finset.card_univ, Fintype.card_fin, Fintype.card_fin]
      dsimp only [D]; push_cast; rfl
    calc ∑ x : Basis p, (Matrix.trace (overlapTestMat (e_x x) (e_x x) *
            brickworkTwirl 2 par0 d (tensorPow 2 (pauliString Q₁)))).re / D
        ≤ ∑ _x : Basis p, ((16 / 25 : ℝ) ^ d + 2 / D) / D := by
          refine Finset.sum_le_sum fun x _ => div_le_div_of_nonneg_right ?_ (le_of_lt hDpos)
          exact two_copy_brickwork_overlap_bound hp par0 d hd s₀ 3 (by decide) (e_x x) (e_x x) (hex_norm x) (hex_norm x)
      _ = (16 / 25 : ℝ) ^ d + 2 / D := by
          simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard]
          field_simp [ne_of_gt hDpos]
  -- Split `P = 0` from `P ≠ 0` and use Parseval (`∑_P ‖c P‖^2 = 1` for unitary `B`)!
  rw [← Finset.add_sum_erase Finset.univ (fun P => ‖c P‖ ^ 2 * supportDiagVal par0 d (pauliSupp P))
    (Finset.mem_univ (0 : Site p → Fin 4))]
  have hc0 : ‖c 0‖ ^ 2 * supportDiagVal par0 d (pauliSupp (0 : Site p → Fin 4)) =
      ‖Matrix.trace B.val / (2 : ℂ) ^ siteCount p‖ ^ 2 := by
    have hsupp0 : pauliSupp (0 : Site p → Fin 4) = ∅ := by ext s; simp [pauliSupp]
    rw [hsupp0, hval_empty, mul_one]
    dsimp only [c]
    have hI : pauliString (0 : Site p → Fin 4) = 1 := pauliString_zero
    rw [hI, hsInner, Matrix.conjTranspose_one, Matrix.one_mul]
  have hparseval : ∑ P : Site p → Fin 4, ‖c P‖ ^ 2 = 1 := by
    have hp := pauliString_parseval B.val
    have hBB : hsInner B.val B.val = (2 : ℂ) ^ siteCount p := by
      rw [hsInner]
      have hU : B.valᴴ * B.val = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp B.2
      rw [hU, Matrix.trace_one, Fintype.card_pi, Finset.prod_const, Finset.card_univ,
        Fintype.card_fin, Fintype.card_fin]
      push_cast; rfl
    have hre_BB : (hsInner B.val B.val).re = D := by
      rw [hBB]; have : (2 : ℂ) ^ siteCount p = ((D : ℝ) : ℂ) := by dsimp only [D]; push_cast; rfl
      rw [this, Complex.ofReal_re]
    rw [hre_BB, div_self (ne_of_gt hDpos)] at hp
    exact hp
  have hsum_ne_le : ∑ P ∈ (Finset.univ : Finset (Site p → Fin 4)).erase 0, ‖c P‖ ^ 2 ≤ 1 := by
    have hsplit := Finset.add_sum_erase Finset.univ (fun P => ‖c P‖ ^ 2) (Finset.mem_univ (0 : Site p → Fin 4))
    nlinarith [sq_nonneg ‖c 0‖]
  rw [hc0]
  have htail : (∑ P ∈ (Finset.univ : Finset (Site p → Fin 4)).erase 0,
        ‖c P‖ ^ 2 * supportDiagVal par0 d (pauliSupp P)) ≤ (16 / 25 : ℝ) ^ d + 2 / D := by
    calc _ ≤ ∑ P ∈ (Finset.univ : Finset (Site p → Fin 4)).erase 0, ‖c P‖ ^ 2 * ((16 / 25 : ℝ) ^ d + 2 / D) :=
          Finset.sum_le_sum fun P hP => mul_le_mul_of_nonneg_left
            (hval_nonempty P (Finset.mem_erase.mp hP).1) (sq_nonneg _)
      _ = (∑ P ∈ (Finset.univ : Finset (Site p → Fin 4)).erase 0, ‖c P‖ ^ 2) * ((16 / 25 : ℝ) ^ d + 2 / D) :=
          (Finset.sum_mul _ _ _).symm
      _ ≤ 1 * ((16 / 25 : ℝ) ^ d + 2 / D) :=
          mul_le_mul_of_nonneg_right hsum_ne_le (by positivity)
      _ = (16 / 25 : ℝ) ^ d + 2 / D := one_mul _
  linarith

end TwoCopyLemmaB1

end

end NoisyBrickwork
end Mod_Sec4c_TwoCopyB1

section Mod_Sec5a_ErrorDecomp
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 5A: Exact Pauli-Error Decomposition, Haar Left-Absorption, and Pointwise Bounds -/

section ErrorDecomposition

/-- Single-qubit depolarizing Kraus weights: `1 - 3γ/4` for `I` and `γ/4` for `X, Y, Z`. -/
def depolWeight (γ : ℝ) (a : Fin 4) : ℝ :=
  if a = 0 then 1 - 3 * γ / 4 else γ / 4

lemma depolWeight_nonneg {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) (a : Fin 4) :
    0 ≤ depolWeight γ a := by
  dsimp only [depolWeight]; split_ifs <;> linarith

lemma sum_depolWeight (γ : ℝ) : (∑ a : Fin 4, depolWeight γ a) = 1 := by
  simp [Fin.sum_univ_four, depolWeight]; ring

lemma sum_depolWeight_sq (γ : ℝ) :
    (∑ a : Fin 4, depolWeight γ a ^ 2) = (1 + 3 * (1 - γ) ^ 2) / 4 := by
  simp [Fin.sum_univ_four, depolWeight]; ring

lemma depolarizingEntry_eq_pauli (γ : ℝ) (x y u v : Bit) :
    depolarizingEntry γ x y u v =
      ∑ a : Fin 4, (depolWeight γ a : ℂ) * (pauliMat a x u * star (pauliMat a y v)) := by
  fin_cases x <;> fin_cases y <;> fin_cases u <;> fin_cases v <;>
    simp [depolarizingEntry, depolWeight, pauliMat, Fin.sum_univ_four] <;> ring

/-- Probability weight of a single-layer Pauli error `P : Site p → Fin 4`. -/
def pauliLayerProb {p : ℕ} (γ : ℝ) (P : Site p → Fin 4) : ℝ :=
  ∏ s : Site p, depolWeight γ (P s)

lemma pauliLayerProb_nonneg {p : ℕ} {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) (P : Site p → Fin 4) :
    0 ≤ pauliLayerProb γ P :=
  Finset.prod_nonneg fun s _ => depolWeight_nonneg hγ0 hγ1 (P s)

lemma sum_pauliLayerProb {p : ℕ} (γ : ℝ) :
    (∑ P : Site p → Fin 4, pauliLayerProb γ P) = 1 := by
  simp only [pauliLayerProb]
  rw [← Fintype.prod_sum (fun _ : Site p => depolWeight γ)]
  simp [sum_depolWeight]

lemma sum_pauliLayerProb_sq {p : ℕ} (γ : ℝ) :
    (∑ P : Site p → Fin 4, pauliLayerProb γ P ^ 2) =
      ((1 + 3 * (1 - γ) ^ 2) / 4) ^ siteCount p := by
  have hpow : ∀ P : Site p → Fin 4, pauliLayerProb γ P ^ 2 = ∏ s : Site p, depolWeight γ (P s) ^ 2 :=
    fun P => by simp only [pauliLayerProb, Finset.prod_pow]
  simp_rw [hpow]
  rw [← Fintype.prod_sum (fun (_ : Site p) (a : Fin 4) => depolWeight γ a ^ 2)]
  simp [sum_depolWeight_sq, div_pow]

lemma depolarize_eq_pauli_sum {p : ℕ} (γ : ℝ) (ρ : RegisterMatrix p) :
    depolarize γ ρ =
      ∑ P : Site p → Fin 4, (pauliLayerProb γ P : ℂ) • (pauliString P * ρ * (pauliString P)ᴴ) := by
  ext x y
  simp only [depolarize, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply,
    Matrix.conjTranspose_apply]
  have hkernel : ∀ u v : Basis p,
      (∏ s : Site p, depolarizingEntry γ (x s) (y s) (u s) (v s)) =
      ∑ P : Site p → Fin 4, (pauliLayerProb γ P : ℂ) *
        (pauliString P x u * star (pauliString P y v)) := by
    intro u v
    simp_rw [depolarizingEntry_eq_pauli]
    rw [Fintype.prod_sum]
    refine Finset.sum_congr rfl fun P _ => ?_
    simp only [pauliLayerProb, pauliString, Complex.ofReal_prod, Complex.star_def, map_prod,
      ← Finset.prod_mul_distrib]
  simp_rw [hkernel, Finset.sum_mul]
  have hswap : (∑ u : Basis p, ∑ v : Basis p, ∑ P : Site p → Fin 4,
        (pauliLayerProb γ P : ℂ) * (pauliString P x u * star (pauliString P y v)) * ρ u v) =
      ∑ u : Basis p, ∑ P : Site p → Fin 4, ∑ v : Basis p,
        (pauliLayerProb γ P : ℂ) * (pauliString P x u * star (pauliString P y v)) * ρ u v :=
    Finset.sum_congr rfl fun _ _ => Finset.sum_comm
  rw [hswap, Finset.sum_comm]
  refine Finset.sum_congr rfl fun P _ => ?_
  rw [Finset.mul_sum]
  calc ∑ u : Basis p, ∑ v : Basis p,
        (pauliLayerProb γ P : ℂ) * (pauliString P x u * star (pauliString P y v)) * ρ u v
      = ∑ v : Basis p, ∑ u : Basis p,
          (pauliLayerProb γ P : ℂ) * (pauliString P x u * star (pauliString P y v)) * ρ u v := Finset.sum_comm
    _ = ∑ v : Basis p, (pauliLayerProb γ P : ℂ) * ∑ u : Basis p,
          pauliString P x u * ρ u v * star (pauliString P y v) := by
          refine Finset.sum_congr rfl fun v _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun u _ => by ring

/-- Full depth-`ℓ` Pauli error path. -/
abbrev ErrPath (p ℓ : ℕ) := Fin ℓ → Site p → Fin 4

def pathProb {p ℓ : ℕ} (γ : ℝ) (E : ErrPath p ℓ) : ℝ :=
  ∏ t : Fin ℓ, pauliLayerProb γ (E t)

lemma pathProb_nonneg {p ℓ : ℕ} {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) (E : ErrPath p ℓ) :
    0 ≤ pathProb γ E :=
  Finset.prod_nonneg fun t _ => pauliLayerProb_nonneg hγ0 hγ1 (E t)

lemma sum_pathProb {p ℓ : ℕ} (γ : ℝ) : (∑ E : ErrPath p ℓ, pathProb γ E) = 1 := by
  simp only [pathProb]
  rw [← Fintype.prod_sum (fun _ : Fin ℓ => pauliLayerProb (p := p) γ)]
  simp [sum_pauliLayerProb]

lemma sum_pathProb_sq {p ℓ : ℕ} (γ : ℝ) :
    (∑ E : ErrPath p ℓ, pathProb γ E ^ 2) =
      ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ) := by
  have hpow : ∀ E : ErrPath p ℓ, pathProb γ E ^ 2 = ∏ t : Fin ℓ, pauliLayerProb γ (E t) ^ 2 :=
    fun E => by simp only [pathProb, Finset.prod_pow]
  simp_rw [hpow]
  rw [← Fintype.prod_sum (fun (_ : Fin ℓ) (P : Site p → Fin 4) => pauliLayerProb γ P ^ 2)]
  simp [sum_pauliLayerProb_sq, ← pow_mul]

/-- Unitary circuit with Pauli error path `E` inserted after every layer:
`(P_{ℓ-1} W_{ℓ-1}) ⋯ (P_0 W_0)`. -/
def pathUnitary {p : ℕ} : ∀ {ℓ : ℕ}, Circuit p ℓ → ErrPath p ℓ → RegisterMatrix p
  | 0, _, _ => 1
  | ℓ + 1, U, E =>
      pauliString (E (Fin.last ℓ)) *
        layerOperator (p := p) ℓ (fun j => U (Fin.last ℓ, j)) *
        pathUnitary (fun ⟨t, j⟩ => U (t.castSucc, j)) (fun t => E t.castSucc)

lemma pathUnitary_mem_unitaryGroup {p : ℕ} :
    ∀ {ℓ : ℕ} (U : Circuit p ℓ) (E : ErrPath p ℓ),
      pathUnitary U E ∈ Matrix.unitaryGroup (Basis p) ℂ
  | 0, _, _ => one_mem _
  | _ + 1, _, _ =>
      mul_mem (mul_mem (pauliString_mem_unitaryGroup _) (layerOperator_mem_unitaryGroup _ _))
        (pathUnitary_mem_unitaryGroup _ _)

lemma pathUnitary_zero_eq_subCircuitOp {p : ℕ} :
    ∀ {ℓ : ℕ} (U : Circuit p ℓ), pathUnitary U (0 : ErrPath p ℓ) = subCircuitOp 0 ℓ U
  | 0, _ => rfl
  | ℓ + 1, U => by
      dsimp only [pathUnitary, subCircuitOp]
      have h0 : pauliString ((0 : ErrPath p (ℓ + 1)) (Fin.last ℓ)) = 1 := pauliString_zero
      rw [h0, Matrix.one_mul, zero_add]
      congr 1
      exact pathUnitary_zero_eq_subCircuitOp (fun ⟨t, j⟩ => U (t.castSucc, j))

lemma continuous_pathUnitary {p : ℕ} :
    ∀ {ℓ : ℕ} (E : ErrPath p ℓ), Continuous (fun U : Circuit p ℓ => pathUnitary U E)
  | 0, _ => continuous_const
  | ℓ + 1, E => by
      have hL : Continuous (fun U : Circuit p (ℓ + 1) =>
          layerOperator (p := p) ℓ (fun j => U (Fin.last ℓ, j))) :=
        (continuous_layerOperator ℓ).comp (continuous_pi fun j => continuous_apply (Fin.last ℓ, j))
      have hprev : Continuous (fun U : Circuit p (ℓ + 1) =>
          pathUnitary (fun ⟨t, j⟩ => U (t.castSucc, j)) (fun t => E t.castSucc)) :=
        (continuous_pathUnitary (fun t => E t.castSucc)).comp
          (continuous_pi fun ⟨t, j⟩ => continuous_apply (t.castSucc, j))
      exact (continuous_const.matrix_mul hL).matrix_mul hprev

/-- Exact Pauli-path expansion of `outputState γ U`! -/
lemma outputState_eq_path_sum {p ℓ : ℕ} (γ : ℝ) (U : Circuit p ℓ) :
    outputState γ U =
      ∑ E : ErrPath p ℓ, (pathProb γ E : ℂ) •
        (pathUnitary U E * initialState p * (pathUnitary U E)ᴴ) := by
  -- Prove for general prefix `k ≤ ℓ` by induction on `ℓ`!
  induction ℓ with
  | zero =>
    simp only [outputState, List.finRange_zero, List.foldl_nil]
    have huniq : (Finset.univ : Finset (ErrPath p 0)) = {0} := by
      ext E; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
      funext t; exact Fin.elim0 t
    rw [huniq, Finset.sum_singleton]
    simp [pathProb, pathUnitary]
  | succ ℓ ih =>
    have hfold : outputState γ U =
        layerStep γ U (outputState γ (fun ⟨t, j⟩ => U (t.castSucc, j))) (Fin.last ℓ) := by
      dsimp only [outputState]
      rw [List.finRange_succ_last, List.foldl_append, List.foldl_cons, List.foldl_nil, List.foldl_map]
      rfl
    rw [hfold, ih (fun ⟨t, j⟩ => U (t.castSucc, j))]
    dsimp only [layerStep]
    rw [depolarize_eq_pauli_sum]
    let W := layerOperator (p := p) ℓ (fun j => U (Fin.last ℓ, j))
    let U₀ : Circuit p ℓ := fun ⟨t, j⟩ => U (t.castSucc, j)
    let ePath : ErrPath p (ℓ + 1) ≃ (Site p → Fin 4) × ErrPath p ℓ :=
      { toFun := fun E => (E (Fin.last ℓ), fun t => E t.castSucc)
        invFun := fun q t => if h : t.val = ℓ then q.1 else q.2 ⟨t.val, by have := t.isLt; omega⟩
        left_inv := fun E => by
          funext t; by_cases h : t.val = ℓ
          · have ht : t = Fin.last ℓ := Fin.ext h; simp [ht]
          · have hlt : t.val < ℓ := by have := t.isLt; omega
            have ht : (⟨t.val, hlt⟩ : Fin ℓ).castSucc = t := Fin.ext rfl
            simp [h, ht]
        right_inv := fun q => by
          apply Prod.ext
          · simp
          · funext t; have hne : t.val ≠ ℓ := ne_of_lt t.isLt; simp [hne] }
    rw [← Equiv.sum_comp ePath.symm, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun P _ => ?_
    rw [Matrix.mul_sum, Matrix.sum_mul, Matrix.mul_sum, Matrix.sum_mul, Finset.smul_sum]
    refine Finset.sum_congr rfl fun E₀ _ => ?_
    have hprob : pathProb γ (ePath.symm (P, E₀)) = pauliLayerProb γ P * pathProb γ E₀ := by
      dsimp only [pathProb]
      rw [Fin.prod_univ_castSucc, mul_comm]
      congr 1
      · simp [ePath]
      · refine Finset.prod_congr rfl fun t _ => ?_
        have hne : t.val ≠ ℓ := ne_of_lt t.isLt
        simp [ePath, hne]
    have hunit : pathUnitary U (ePath.symm (P, E₀)) = pauliString P * W * pathUnitary U₀ E₀ := by
      dsimp only [pathUnitary, W, U₀]
      congr 1
      · congr 1; simp [ePath]
      · congr 1; funext t; have hne : t.val ≠ ℓ := ne_of_lt t.isLt; simp [ePath, hne]
    rw [hprob, hunit, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_mul, smul_smul,
      Complex.ofReal_mul]
    congr 1
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul]
    simp only [Matrix.mul_assoc]
    rfl

/-- Amplitude `⟨x | V_E(U) | 0⟩` of error-path state `E`. -/
def pathKet {p ℓ : ℕ} (U : Circuit p ℓ) (E : ErrPath p ℓ) (x : Basis p) : ℂ :=
  pathUnitary U E x (fun _ => 0)

lemma pathKet_norm_sq_sum {p ℓ : ℕ} (U : Circuit p ℓ) (E : ErrPath p ℓ) :
    (∑ x : Basis p, ‖pathKet U E x‖ ^ 2) = 1 := by
  have hunit : ((pathUnitary U E)ᴴ * pathUnitary U E) (fun _ => 0) (fun _ => 0) = 1 := by
    have h := Matrix.mem_unitaryGroup_iff'.mp (pathUnitary_mem_unitaryGroup U E)
    simpa [Matrix.star_eq_conjTranspose, Matrix.one_apply] using congrFun (congrFun h (fun _ => 0)) (fun _ => 0)
  have hre := congrArg Complex.re hunit
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Complex.re_sum, Complex.one_re] at hre
  rw [← hre]
  refine Finset.sum_congr rfl fun x _ => ?_
  dsimp only [pathKet]
  rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]

lemma outputProbability_eq_path_sum {p ℓ : ℕ} (γ : ℝ) (U : Circuit p ℓ) (x : Basis p) :
    outputProbability γ U x = ∑ E : ErrPath p ℓ, pathProb γ E * ‖pathKet U E x‖ ^ 2 := by
  dsimp only [outputProbability]
  rw [outputState_eq_path_sum]
  simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Complex.re_sum]
  refine Finset.sum_congr rfl fun E _ => ?_
  have hdiag : (pathUnitary U E * initialState p * (pathUnitary U E)ᴴ) x x =
      ((‖pathKet U E x‖ ^ 2 : ℝ) : ℂ) := by
    simp only [Matrix.mul_apply, initialState, Matrix.conjTranspose_apply]
    rw [Finset.sum_eq_single (fun _ => 0)]
    · rw [Finset.sum_eq_single (fun _ => 0)]
      · simp only [and_self, ↓reduceIte, mul_one, pathKet, Complex.star_def, Complex.mul_conj,
          Complex.normSq_eq_norm_sq]
      · intro z _ hz; simp [hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro w _ hw
      refine mul_eq_zero_of_left (Finset.sum_eq_zero fun z _ => by simp [hw]) _
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hdiag, ← Complex.ofReal_mul, Complex.ofReal_re]

/-- Pairwise collision excess `Y_{E, E'}(U) = 2^n ∑_x |⟨x|ψ_E⟩|² |⟨x|ψ_{E'}⟩|² - 1`. -/
def pairExcess {p ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ) : ℝ :=
  (2 : ℝ) ^ siteCount p * (∑ x : Basis p, ‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2) - 1

lemma continuous_pairExcess {p ℓ : ℕ} (E E' : ErrPath p ℓ) :
    Continuous (pairExcess E E') := by
  have hket : ∀ F : ErrPath p ℓ, ∀ x : Basis p, Continuous (fun U : Circuit p ℓ => ‖pathKet U F x‖ ^ 2) :=
    fun F x => (((continuous_apply (fun _ => 0)).comp ((continuous_apply x).comp
      (continuous_pathUnitary F))).norm).pow 2
  exact (continuous_const.mul (continuous_finsetSum _ fun x _ => (hket E x).mul (hket E' x))).sub continuous_const

lemma collisionExcess_eq_path_sum {p ℓ : ℕ} (γ : ℝ) (U : Circuit p ℓ) :
    collisionExcess γ U =
      ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' * pairExcess E E' U := by
  dsimp only [collisionExcess, pairExcess]
  simp_rw [outputProbability_eq_path_sum]
  have hsq : ∀ x : Basis p, (∑ E : ErrPath p ℓ, pathProb γ E * ‖pathKet U E x‖ ^ 2) ^ 2 =
      ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2) := by
    intro x; rw [sq, Finset.sum_mul]
    refine Finset.sum_congr rfl fun E _ => ?_
    rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun E' _ => by ring
  simp_rw [hsq]
  have hswap : (∑ x : Basis p, ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2)) =
      ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * ∑ x : Basis p, ‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2 := by
    calc _ = ∑ E : ErrPath p ℓ, ∑ x : Basis p, ∑ E' : ErrPath p ℓ,
              pathProb γ E * pathProb γ E' * (‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2) := Finset.sum_comm
      _ = ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, ∑ x : Basis p,
            pathProb γ E * pathProb γ E' * (‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2) :=
          Finset.sum_congr rfl fun E _ => Finset.sum_comm
      _ = _ := Finset.sum_congr rfl fun E _ => Finset.sum_congr rfl fun E' _ => (Finset.mul_sum _ _ _).symm
  rw [hswap, Finset.mul_sum]
  have h1 : (1 : ℝ) = ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' := by
    rw [← Finset.sum_mul_sum, sum_pathProb, one_mul]
  conv_lhs => rw [h1]
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun E _ => ?_
  rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun E' _ => by ring

/-- Pointwise bounds on `pairExcess`. -/
lemma pairExcess_ge_neg_one {p ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ) :
    -1 ≤ pairExcess E E' U := by
  dsimp only [pairExcess]
  have hnn : 0 ≤ (2 : ℝ) ^ siteCount p * ∑ x : Basis p, ‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2 :=
    mul_nonneg (by positivity) (Finset.sum_nonneg fun x _ => mul_nonneg (sq_nonneg _) (sq_nonneg _))
  linarith

lemma pairExcess_diag_nonneg {p ℓ : ℕ} (E : ErrPath p ℓ) (U : Circuit p ℓ) :
    0 ≤ pairExcess E E U := by
  dsimp only [pairExcess]
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Basis p))
    (fun _ => (1 : ℝ)) (fun x => ‖pathKet U E x‖ ^ 2)
  have hcard : (Fintype.card (Basis p) : ℝ) = (2 : ℝ) ^ siteCount p := by
    rw [Fintype.card_pi, Finset.prod_const, Finset.card_univ, Fintype.card_fin, Fintype.card_fin]
    push_cast; rfl
  simp only [one_mul, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
    pathKet_norm_sq_sum, hcard] at hcs
  simp only [sq] at hcs ⊢
  linarith

lemma pairExcess_le_avg_diag {p ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ) :
    pairExcess E E' U ≤ (pairExcess E E U + pairExcess E' E' U) / 2 := by
  dsimp only [pairExcess]
  have hsum : ∑ x : Basis p, ‖pathKet U E x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2 ≤
      ∑ x : Basis p, (‖pathKet U E x‖ ^ 2 * ‖pathKet U E x‖ ^ 2 + ‖pathKet U E' x‖ ^ 2 * ‖pathKet U E' x‖ ^ 2) / 2 :=
    Finset.sum_le_sum fun x _ => by nlinarith [sq_nonneg (‖pathKet U E x‖ ^ 2 - ‖pathKet U E' x‖ ^ 2)]
  rw [← Finset.sum_div, Finset.sum_add_distrib] at hsum
  have hpos : (0 : ℝ) ≤ (2 : ℝ) ^ siteCount p := by positivity
  nlinarith

lemma abs_pairExcess_le {p ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ) :
    |pairExcess E E' U| ≤ 1 + (pairExcess E E U + pairExcess E' E' U) / 2 := by
  rw [abs_le]
  have h1 := pairExcess_ge_neg_one E E' U
  have h2 := pairExcess_le_avg_diag E E' U
  have hd1 := pairExcess_diag_nonneg E U
  have hd2 := pairExcess_diag_nonneg E' U
  constructor <;> linarith

/-! ### Pauli Group XOR & Exact Haar Left-Absorption -/

/-- Group operation on single-qubit Pauli labels `Fin 4` (bitwise XOR: `I=0, X=1, Y=2, Z=3`). -/
def pauliXor (a b : Fin 4) : Fin 4 :=
  ⟨a.val ^^^ b.val, by fin_cases a <;> fin_cases b <;> decide⟩

def pauliPhase (a b : Fin 4) : ℂ :=
  match a, b with
  | 1, 2 => Complex.I
  | 2, 1 => -Complex.I
  | 2, 3 => Complex.I
  | 3, 2 => -Complex.I
  | 3, 1 => Complex.I
  | 1, 3 => -Complex.I
  | _, _ => 1

lemma pauliXor_self (a : Fin 4) : pauliXor a a = 0 := by fin_cases a <;> decide

lemma pauliXor_eq_zero_iff (a b : Fin 4) : pauliXor a b = 0 ↔ a = b := by
  fin_cases a <;> fin_cases b <;> decide

lemma pauliMat_mul_pauliMat (a b : Fin 4) :
    pauliMat a * pauliMat b = pauliPhase a b • pauliMat (pauliXor a b) := by
  fin_cases a <;> fin_cases b <;>
    (ext i j; fin_cases i <;> fin_cases j <;>
      simp [pauliMat, pauliPhase, pauliXor, Matrix.mul_apply, Fin.sum_univ_two])

lemma norm_pauliPhase (a b : Fin 4) : ‖pauliPhase a b‖ = 1 := by
  fin_cases a <;> fin_cases b <;> simp [pauliPhase]

/-- Coordinatewise XOR of two error paths. -/
def pathXor {p ℓ : ℕ} (E' E : ErrPath p ℓ) : ErrPath p ℓ :=
  fun t s => pauliXor (E' t s) (E t s)

lemma pathXor_self {p ℓ : ℕ} (E : ErrPath p ℓ) : pathXor E E = 0 := by
  funext t s; exact pauliXor_self (E t s)

lemma pauliString_mul_pauliString {p : ℕ} (P Q : Site p → Fin 4) :
    pauliString P * pauliString Q =
      (∏ s : Site p, pauliPhase (P s) (Q s)) • pauliString (fun s => pauliXor (P s) (Q s)) := by
  ext x y
  simp only [Matrix.mul_apply, pauliString, Matrix.smul_apply, smul_eq_mul]
  have hprod : (∑ z : Basis p, (∏ s : Site p, pauliMat (P s) (x s) (z s)) *
      (∏ s : Site p, pauliMat (Q s) (z s) (y s))) =
      ∏ s : Site p, ∑ b : Bit, pauliMat (P s) (x s) b * pauliMat (Q s) b (y s) := by
    simp_rw [← Finset.prod_mul_distrib]
    exact (Fintype.prod_sum (fun s b => pauliMat (P s) (x s) b * pauliMat (Q s) b (y s))).symm
  rw [hprod, ← Finset.prod_mul_distrib]
  refine Finset.prod_congr rfl fun s _ => ?_
  have h := congrFun (congrFun (pauliMat_mul_pauliMat (P s) (Q s)) (x s)) (y s)
  simpa [Matrix.mul_apply, Matrix.smul_apply, smul_eq_mul] using h

/-- 2-qubit Pauli as an element of `Gate`. -/
def pauli2Gate (a b : Fin 4) : Gate :=
  ⟨pauli2 a b, by
    rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, pauli2_conjTranspose, pauli2_mul_self]⟩

/-- Left-multiplication of every gate in a circuit by the 2-qubit Paulis of error path `E`. -/
def shiftCircuit {p ℓ : ℕ} (E : ErrPath p ℓ) (U : Circuit p ℓ) : Circuit p ℓ :=
  fun ⟨t, j⟩ =>
    pauli2Gate (E t (layerSite p t.val (j, 0))) (E t (layerSite p t.val (j, 1))) * U (t, j)

lemma measurePreserving_shiftCircuit {p ℓ : ℕ} (E : ErrPath p ℓ) :
    MeasurePreserving (shiftCircuit E)
      (circuitLaw p ℓ : Measure (Circuit p ℓ))
      (circuitLaw p ℓ : Measure (Circuit p ℓ)) := by
  let g0 : (Fin ℓ × Fin (p + 1)) → Gate := fun ⟨t, j⟩ =>
    pauli2Gate (E t (layerSite p t.val (j, 0))) (E t (layerSite p t.val (j, 1)))
  have hmeas : Measurable (shiftCircuit E) :=
    measurable_pi_iff.mpr fun tj =>
      (continuous_const.mul continuous_id).measurable.comp (measurable_pi_apply tj)
  refine ⟨hmeas, ?_⟩
  symm
  refine Measure.pi_eq fun s hs => ?_
  rw [Measure.map_apply hmeas (MeasurableSet.univ_pi hs)]
  have hpre : shiftCircuit E ⁻¹' Set.univ.pi s = Set.univ.pi (fun tj => (g0 tj * ·) ⁻¹' s tj) := by
    ext U; simp [shiftCircuit, g0]
  rw [hpre]
  change (Measure.pi fun _ : Fin ℓ × Fin (p + 1) => (gateLaw : Measure Gate))
      (Set.univ.pi fun tj => (g0 tj * ·) ⁻¹' s tj) = _
  rw [Measure.pi_pi]
  refine Finset.prod_congr rfl fun tj _ => ?_
  have hml : Measurable (fun x : Gate => g0 tj * x) := (continuous_const.mul continuous_id).measurable
  rw [← Measure.map_apply hml (hs tj),
    map_mul_left_eq_self (gateLaw : Measure Gate) (g0 tj)]

lemma layerOperator_shift {p : ℕ} (par : ℕ) (P : Site p → Fin 4) (gates : Fin (p + 1) → Gate) :
    layerOperator (p := p) par
      (fun j => pauli2Gate (P (layerSite p par (j, 0))) (P (layerSite p par (j, 1))) * gates j) =
    pauliString P * layerOperator (p := p) par gates := by
  ext x y
  rw [Matrix.mul_apply]
  dsimp only [layerOperator, pauliString]
  have hrew : ∀ j : Fin (p + 1),
      ((pauli2Gate (P (layerSite p par (j, 0))) (P (layerSite p par (j, 1))) * gates j).val)
        (x (layerSite p par (j, 0)), x (layerSite p par (j, 1)))
        (y (layerSite p par (j, 0)), y (layerSite p par (j, 1))) =
      ∑ b : Bit × Bit,
        (pauliMat (P (layerSite p par (j, 0))) (x (layerSite p par (j, 0))) b.1 *
         pauliMat (P (layerSite p par (j, 1))) (x (layerSite p par (j, 1))) b.2) *
        (gates j).val b (y (layerSite p par (j, 0)), y (layerSite p par (j, 1))) := by
    intro j
    change (pauli2 _ _ * (gates j).val) _ _ = _
    rw [Matrix.mul_apply]; rfl
  simp_rw [hrew]
  rw [Fintype.prod_sum]
  let eB : Basis p ≃ (Fin (p + 1) → Bit × Bit) :=
    { toFun := fun z j => (z (layerSite p par (j, 0)), z (layerSite p par (j, 1)))
      invFun := fun f s =>
        let jb := (layerSite p par).symm s
        if jb.2 = 0 then (f jb.1).1 else (f jb.1).2
      left_inv := fun z => by
        funext s; obtain ⟨⟨j, b⟩, rfl⟩ := (layerSite p par).surjective s
        fin_cases b <;> simp
      right_inv := fun f => by
        funext j; apply Prod.ext <;> simp }
  rw [← Equiv.sum_comp eB]
  refine Finset.sum_congr rfl fun z _ => ?_
  rw [Finset.prod_mul_distrib]
  congr 1
  rw [← Equiv.prod_comp (layerSite p par), Fintype.prod_prod_type]
  refine Finset.prod_congr rfl fun j _ => by rw [Fin.prod_univ_two]; rfl

/-- Pointwise phase identity under `shiftCircuit E`: `pathUnitary (shiftCircuit E U) E'`
equals a unit-modulus scalar times `pathUnitary U (pathXor E' E)`! -/
lemma pathUnitary_shiftCircuit {p : ℕ} :
    ∀ {ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ),
      ∃ θ : ℂ, ‖θ‖ = 1 ∧ pathUnitary (shiftCircuit E U) E' = θ • pathUnitary U (pathXor E' E)
  | 0, _, _, _ => ⟨1, by simp, by simp [pathUnitary]⟩
  | ℓ + 1, E, E', U => by
      let E₀ : ErrPath p ℓ := fun t => E t.castSucc
      let E₀' : ErrPath p ℓ := fun t => E' t.castSucc
      let U₀ : Circuit p ℓ := fun ⟨t, j⟩ => U (t.castSucc, j)
      obtain ⟨θ₀, hθ₀, hprev⟩ := pathUnitary_shiftCircuit E₀ E₀' U₀
      let φ : ℂ := ∏ s : Site p, pauliPhase (E' (Fin.last ℓ) s) (E (Fin.last ℓ) s)
      have hφ : ‖φ‖ = 1 := by
        dsimp only [φ]; rw [norm_prod]
        exact Finset.prod_eq_one fun s _ => norm_pauliPhase _ _
      refine ⟨φ * θ₀, by rw [norm_mul, hφ, hθ₀, mul_one], ?_⟩
      dsimp only [pathUnitary]
      have hshift_init : (fun ⟨t, j⟩ => shiftCircuit E U (t.castSucc, j)) = shiftCircuit E₀ U₀ := rfl
      rw [hshift_init, hprev]
      have hlast : layerOperator (p := p) ℓ (fun j => shiftCircuit E U (Fin.last ℓ, j)) =
          pauliString (E (Fin.last ℓ)) * layerOperator (p := p) ℓ (fun j => U (Fin.last ℓ, j)) :=
        layerOperator_shift ℓ (E (Fin.last ℓ)) (fun j => U (Fin.last ℓ, j))
      rw [hlast, ← Matrix.mul_assoc (pauliString (E' (Fin.last ℓ))), pauliString_mul_pauliString]
      simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, φ]
      rw [mul_comm θ₀]; rfl

/-- **Exact Pointwise Haar Left-Absorption**:
`pairExcess E E' (shiftCircuit E U) = pairExcess 0 (pathXor E' E) U`! -/
lemma pairExcess_shiftCircuit {p ℓ : ℕ} (E E' : ErrPath p ℓ) (U : Circuit p ℓ) :
    pairExcess E E' (shiftCircuit E U) = pairExcess 0 (pathXor E' E) U := by
  obtain ⟨θ₁, hθ₁, h1⟩ := pathUnitary_shiftCircuit E E U
  obtain ⟨θ₂, hθ₂, h2⟩ := pathUnitary_shiftCircuit E E' U
  rw [pathXor_self] at h1
  dsimp only [pairExcess]
  congr 2
  refine Finset.sum_congr rfl fun x _ => ?_
  have hk1 : ‖pathKet (shiftCircuit E U) E x‖ = ‖pathKet U 0 x‖ := by
    dsimp only [pathKet]; rw [h1, Matrix.smul_apply, smul_eq_mul, norm_mul, hθ₁, one_mul]
  have hk2 : ‖pathKet (shiftCircuit E U) E' x‖ = ‖pathKet U (pathXor E' E) x‖ := by
    dsimp only [pathKet]; rw [h2, Matrix.smul_apply, smul_eq_mul, norm_mul, hθ₂, one_mul]
  rw [hk1, hk2]

/-- Integral invariance under Haar left-absorption:
for any continuous `φ : ℝ → ℝ`, `∫ φ(pairExcess E E' U) = ∫ φ(pairExcess 0 (pathXor E' E) U)`. -/
lemma integral_pairExcess_left_absorb {p ℓ : ℕ} (E E' : ErrPath p ℓ)
    (φ : ℝ → ℝ) (hφ : Continuous φ) :
    (∫ U : Circuit p ℓ, φ (pairExcess E E' U) ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) =
      ∫ U : Circuit p ℓ, φ (pairExcess 0 (pathXor E' E) U) ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) := by
  have hmp := measurePreserving_shiftCircuit (p := p) (ℓ := ℓ) E
  have hcont : Continuous (fun U : Circuit p ℓ => φ (pairExcess E E' U)) :=
    hφ.comp (continuous_pairExcess E E')
  conv_lhs => rw [← hmp.map_eq, integral_map hmp.measurable.aemeasurable hcont.aestronglyMeasurable]
  exact integral_congr_ae (Filter.Eventually.of_forall fun U => by dsimp only; rw [pairExcess_shiftCircuit])

end ErrorDecomposition

end

end NoisyBrickwork
end Mod_Sec5a_ErrorDecomp

section Mod_Sec5b1_DiagAndSplit
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 5B.1: Diagonal Second Moment, Circuit Block-Splitting, and 4-Copy Pure-State Bounds -/

section DiagAndSplit

/-- Diagonal 4-copy readout matrix `M_top(c)` whose trace against `ρ₁ ⊗ ρ₂ ⊗ ρ₁ ⊗ ρ₂` equals
`(D ∑_x ρ₁(x,x) ρ₂(x,x) - 1 - c)²`. -/
def M_top_c {p : ℕ} (c : ℝ) : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ :=
  fun u v => if u = v then
    ((((if u 0 = u 1 then (2 : ℝ) ^ siteCount p else 0) - (1 + c)) *
      ((if u 2 = u 3 then (2 : ℝ) ^ siteCount p else 0) - (1 + c)) : ℝ) : ℂ)
  else 0

lemma M_top_c_conjTranspose {p : ℕ} (c : ℝ) : (M_top_c (p := p) c)ᴴ = M_top_c c := by
  ext u v
  rw [Matrix.conjTranspose_apply]
  dsimp only [M_top_c]
  by_cases h : u = v
  · subst h; simp
  · have h' : v ≠ u := Ne.symm h
    simp [h, h']

lemma card_basis_eq_pow {p : ℕ} : (Fintype.card (Basis p) : ℝ) = (2 : ℝ) ^ siteCount p := by
  rw [Fintype.card_pi, Finset.prod_const, Finset.card_univ, Fintype.card_fin, Fintype.card_fin]
  push_cast; rfl

/-- Hilbert-Schmidt norm bound: for `1 ≤ p` and `0 ≤ c ≤ 1`, `‖M_top_c c‖_HS ≤ 2 * (2^n)³`. -/
lemma norm_matToEucl_M_top_c_le {p : ℕ} (_hp : 1 ≤ p) {c : ℝ} (hc0 : 0 ≤ c) (hc1 : c ≤ 1) :
    ‖matToEucl (M_top_c (p := p) c)‖ ≤ 2 * ((2 : ℝ) ^ siteCount p) ^ 3 := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hD_ge4 : 4 ≤ D := by
    have h4 : 2 ≤ siteCount p := by simp [siteCount]
    calc (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
      _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) h4
  have hDpos : 0 < D := by linarith
  have hnorm_sq : ‖matToEucl (M_top_c (p := p) c)‖ ^ 2 =
      (∑ x : Basis p, ∑ y : Basis p, ((if x = y then D else 0) - (1 + c)) ^ 2) ^ 2 := by
    rw [← inner_self_eq_norm_sq (𝕜 := ℂ), inner_matToEucl, hsInner, M_top_c_conjTranspose, Matrix.trace]
    change (∑ u : Fin 4 → Basis p, (M_top_c (p := p) c * M_top_c (p := p) c) u u).re = _
    simp only [Matrix.mul_apply]
    rw [Complex.re_sum]
    have hdiag : ∀ u : Fin 4 → Basis p,
        (∑ v : Fin 4 → Basis p, M_top_c c u v * M_top_c c v u).re =
        (((if u 0 = u 1 then D else 0) - (1 + c)) ^ 2) *
        (((if u 2 = u 3 then D else 0) - (1 + c)) ^ 2) := by
      intro u
      rw [Finset.sum_eq_single u]
      · dsimp only [M_top_c, D]
        simp only [↓reduceIte, ← Complex.ofReal_mul, Complex.ofReal_re]
        ring
      · intro v _ hv; simp [M_top_c, hv.symm]
      · intro h; exact absurd (Finset.mem_univ u) h
    have hsum_diag : (∑ u : Fin 4 → Basis p, (∑ v : Fin 4 → Basis p, M_top_c c u v * M_top_c c v u).re) =
        ∑ u : Fin 4 → Basis p, (((if u 0 = u 1 then D else 0) - (1 + c)) ^ 2) *
          (((if u 2 = u 3 then D else 0) - (1 + c)) ^ 2) :=
      Finset.sum_congr rfl fun u _ => hdiag u
    rw [hsum_diag]
    let e4 : (Fin 4 → Basis p) ≃ (Basis p × Basis p) × (Basis p × Basis p) :=
      { toFun := fun u => ((u 0, u 1), (u 2, u 3))
        invFun := fun q k => match k with
          | 0 => q.1.1 | 1 => q.1.2 | 2 => q.2.1 | 3 => q.2.2
        left_inv := fun u => by funext k; fin_cases k <;> rfl
        right_inv := fun _ => rfl }
    rw [← Equiv.sum_comp e4.symm, Fintype.sum_prod_type]
    simp_rw [Fintype.sum_prod_type]
    change (∑ x : Basis p, ∑ y : Basis p, ∑ z : Basis p, ∑ w : Basis p,
      ((if x = y then D else 0) - (1 + c)) ^ 2 * ((if z = w then D else 0) - (1 + c)) ^ 2) = _
    rw [sq, Finset.sum_mul]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => (Finset.mul_sum _ _ _).symm
  have hinner_le : (∑ x : Basis p, ∑ y : Basis p, ((if x = y then D else 0) - (1 + c)) ^ 2) ≤ 2 * D ^ 3 := by
    have hx : ∀ x : Basis p, (∑ y : Basis p, ((if x = y then D else 0) - (1 + c)) ^ 2) ≤ 2 * D ^ 2 := by
      intro x
      rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ x)]
      have hdiag : ((if x = x then D else 0) - (1 + c)) ^ 2 ≤ D ^ 2 := by
        simp only [↓reduceIte]; nlinarith
      have hoff : (∑ y ∈ (Finset.univ : Finset (Basis p)).erase x,
          ((if x = y then D else 0) - (1 + c)) ^ 2) ≤ 4 * D := by
        calc _ ≤ ∑ _y ∈ (Finset.univ : Finset (Basis p)).erase x, (4 : ℝ) := by
                refine Finset.sum_le_sum fun y hy => ?_
                have hne : x ≠ y := (Finset.mem_erase.mp hy).1.symm
                simp only [hne, ↓reduceIte]; nlinarith
          _ = (((Finset.univ : Finset (Basis p)).erase x).card : ℝ) * 4 := by
                rw [Finset.sum_const, nsmul_eq_mul]
          _ ≤ (Fintype.card (Basis p) : ℝ) * 4 := by
                have hle : ((Finset.univ : Finset (Basis p)).erase x).card ≤ Fintype.card (Basis p) :=
                  le_trans (Finset.card_le_card (Finset.erase_subset _ _)) (by simp)
                exact mul_le_mul_of_nonneg_right (by exact_mod_cast hle) (by norm_num)
          _ = 4 * D := by rw [card_basis_eq_pow]; dsimp only [D]; ring
      nlinarith
    calc _ ≤ ∑ _x : Basis p, (2 * D ^ 2) := Finset.sum_le_sum fun x _ => hx x
      _ = D * (2 * D ^ 2) := by rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, card_basis_eq_pow]
      _ = 2 * D ^ 3 := by ring
  have hinner_nn : 0 ≤ ∑ x : Basis p, ∑ y : Basis p, ((if x = y then D else 0) - (1 + c)) ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hsq_le : ‖matToEucl (M_top_c (p := p) c)‖ ^ 2 ≤ (2 * D ^ 3) ^ 2 := by
    rw [hnorm_sq]; exact pow_le_pow_left₀ hinner_nn hinner_le 2
  nlinarith [norm_nonneg (matToEucl (M_top_c (p := p) c)), pow_nonneg (le_of_lt hDpos) 3]

/-- Diagonal L1 norm bound: `∑ u, ‖M_top_c 0 u u‖ ≤ 4 * (2^n)⁴`. -/
lemma l1_M_top_zero_le {p : ℕ} :
    (∑ u : Fin 4 → Basis p, ‖M_top_c (p := p) 0 u u‖) ≤ 4 * ((2 : ℝ) ^ siteCount p) ^ 4 := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hD_ge1 : 1 ≤ D := one_le_pow₀ (by norm_num)
  have hterm : ∀ u : Fin 4 → Basis p,
      ‖M_top_c (p := p) 0 u u‖ =
      |(if u 0 = u 1 then D else 0) - 1| * |(if u 2 = u 3 then D else 0) - 1| := by
    intro u
    dsimp only [M_top_c, D]
    simp only [↓reduceIte, add_zero, Complex.norm_real, Real.norm_eq_abs, abs_mul]
  simp_rw [hterm]
  let e4 : (Fin 4 → Basis p) ≃ (Basis p × Basis p) × (Basis p × Basis p) :=
    { toFun := fun u => ((u 0, u 1), (u 2, u 3))
      invFun := fun q k => match k with
        | 0 => q.1.1 | 1 => q.1.2 | 2 => q.2.1 | 3 => q.2.2
      left_inv := fun u => by funext k; fin_cases k <;> rfl
      right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e4.symm, Fintype.sum_prod_type]
  simp_rw [Fintype.sum_prod_type]
  have hfac : (∑ x : Basis p, ∑ y : Basis p, ∑ z : Basis p, ∑ w : Basis p,
        |(if x = y then D else 0) - 1| * |(if z = w then D else 0) - 1|) =
      (∑ x : Basis p, ∑ y : Basis p, |(if x = y then D else 0) - 1|) ^ 2 := by
    rw [sq, Finset.sum_mul]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => (Finset.mul_sum _ _ _).symm
  change (∑ x : Basis p, ∑ y : Basis p, ∑ z : Basis p, ∑ w : Basis p,
      |(if x = y then D else 0) - 1| * |(if z = w then D else 0) - 1|) ≤ 4 * D ^ 4
  rw [hfac]
  have hinner : (∑ x : Basis p, ∑ y : Basis p, |(if x = y then D else 0) - 1|) ≤ 2 * D ^ 2 := by
    have hx : ∀ x : Basis p, (∑ y : Basis p, |(if x = y then D else 0) - 1|) ≤ 2 * D := by
      intro x
      rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ x)]
      have h1 : |(if x = x then D else 0) - 1| = D - 1 := by
        simp only [↓reduceIte]; exact abs_of_nonneg (by linarith)
      have h2 : (∑ y ∈ (Finset.univ : Finset (Basis p)).erase x, |(if x = y then D else 0) - 1|) ≤ D := by
        calc _ ≤ ∑ _y ∈ (Finset.univ : Finset (Basis p)).erase x, (1 : ℝ) := by
                refine Finset.sum_le_sum fun y hy => ?_
                have hne : x ≠ y := (Finset.mem_erase.mp hy).1.symm
                simp [hne]
          _ = (((Finset.univ : Finset (Basis p)).erase x).card : ℝ) := by simp
          _ ≤ (Fintype.card (Basis p) : ℝ) := by
                exact_mod_cast le_trans (Finset.card_le_card (Finset.erase_subset _ _)) (by simp)
          _ = D := card_basis_eq_pow
      linarith
    calc _ ≤ ∑ _x : Basis p, (2 * D) := Finset.sum_le_sum fun x _ => hx x
      _ = D * (2 * D) := by rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, card_basis_eq_pow]
      _ = 2 * D ^ 2 := by ring
  have hnn : 0 ≤ ∑ x : Basis p, ∑ y : Basis p, |(if x = y then D else 0) - 1| :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => abs_nonneg _
  calc (∑ x : Basis p, ∑ y : Basis p, |(if x = y then D else 0) - 1|) ^ 2
      ≤ (2 * D ^ 2) ^ 2 := pow_le_pow_left₀ hnn hinner 2
    _ = 4 * D ^ 4 := by ring

/-- 4-copy pure product state `|ψ₀⟩⟨ψ₀| ⊗ |ψ₁⟩⟨ψ₁| ⊗ |ψ₀⟩⟨ψ₀| ⊗ |ψ₁⟩⟨ψ₁|`. -/
def pureState4 {p : ℕ} (ψ₀ ψ₁ : Basis p → ℂ) : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ :=
  fun u v =>
    (ψ₀ (u 0) * star (ψ₀ (v 0))) * (ψ₁ (u 1) * star (ψ₁ (v 1))) *
    (ψ₀ (u 2) * star (ψ₀ (v 2))) * (ψ₁ (u 3) * star (ψ₁ (v 3)))

/-- Matrix-vector action on `Basis p → ℂ`. -/
def vecApply {p : ℕ} (A : RegisterMatrix p) (ψ : Basis p → ℂ) : Basis p → ℂ :=
  fun x => ∑ y : Basis p, A x y * ψ y

lemma vecApply_norm_sq {p : ℕ} {U : RegisterMatrix p} (hU : U ∈ Matrix.unitaryGroup (Basis p) ℂ)
    {ψ : Basis p → ℂ} (hψ : ∑ x : Basis p, ‖ψ x‖ ^ 2 = 1) :
    ∑ x : Basis p, ‖vecApply U ψ x‖ ^ 2 = 1 := by
  have hUU : Uᴴ * U = 1 := by simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hU
  have hc : ((∑ x : Basis p, ‖vecApply U ψ x‖ ^ 2 : ℝ) : ℂ) = 1 := by
    rw [Complex.ofReal_sum]
    have hterm : ∀ x : Basis p, ((‖vecApply U ψ x‖ ^ 2 : ℝ) : ℂ) =
        star (vecApply U ψ x) * vecApply U ψ x := fun x => by
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    simp_rw [hterm]
    dsimp only [vecApply]
    have hexp : ∀ x : Basis p,
        star (∑ y : Basis p, U x y * ψ y) * (∑ z : Basis p, U x z * ψ z) =
        ∑ y : Basis p, ∑ z : Basis p, star (ψ y) * (Uᴴ y x * U x z) * ψ z := by
      intro x
      rw [star_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun z _ => ?_
      simp only [star_mul', Matrix.conjTranspose_apply]; ring
    simp_rw [hexp]
    rw [Finset.sum_comm]
    have hswap : (∑ y : Basis p, ∑ x : Basis p, ∑ z : Basis p, star (ψ y) * (Uᴴ y x * U x z) * ψ z) =
        ∑ y : Basis p, ∑ z : Basis p, star (ψ y) * (Uᴴ * U) y z * ψ z := by
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun z _ => ?_
      rw [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
    rw [hswap, hUU]
    have hdiag : ∀ y : Basis p, (∑ z : Basis p, star (ψ y) * (1 : RegisterMatrix p) y z * ψ z) =
        ((‖ψ y‖ ^ 2 : ℝ) : ℂ) := by
      intro y
      rw [Finset.sum_eq_single y]
      · simp only [Matrix.one_apply_eq, one_mul, Complex.star_def, mul_comm (starRingEnd ℂ _),
          Complex.mul_conj, Complex.normSq_eq_norm_sq]
      · intro z _ hz; simp [Matrix.one_apply_ne (Ne.symm hz)]
      · intro h; exact absurd (Finset.mem_univ y) h
    simp_rw [hdiag, ← Complex.ofReal_sum, hψ, Complex.ofReal_one]
  exact_mod_cast hc

lemma tensorPow4_conj_pureState4 {p : ℕ} (U : RegisterMatrix p) (ψ₀ ψ₁ : Basis p → ℂ) :
    tensorPow 4 U * pureState4 ψ₀ ψ₁ * (tensorPow 4 U)ᴴ =
      pureState4 (vecApply U ψ₀) (vecApply U ψ₁) := by
  ext u v
  let φ : Fin 4 → Basis p → ℂ := fun k => if k.val % 2 = 0 then ψ₀ else ψ₁
  have hpure : ∀ a b : Fin 4 → Basis p,
      pureState4 ψ₀ ψ₁ a b = ∏ k : Fin 4, φ k (a k) * star (φ k (b k)) := fun a b => by
    simp only [pureState4, Fin.prod_univ_four, φ]; rfl
  have hrhs : pureState4 (vecApply U ψ₀) (vecApply U ψ₁) u v =
      ∏ k : Fin 4, (∑ a : Basis p, U (u k) a * φ k a) * star (∑ b : Basis p, U (v k) b * φ k b) := by
    simp only [pureState4, Fin.prod_univ_four, vecApply, φ]; rfl
  rw [hrhs]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, tensorPow]
  simp_rw [hpure]
  have hfactor : (∑ w : Fin 4 → Basis p,
        (∑ z : Fin 4 → Basis p, (∏ k : Fin 4, U (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k)))) *
        star (∏ k : Fin 4, U (v k) (w k))) =
      ∑ w : Fin 4 → Basis p, ∏ k : Fin 4,
        ((∑ a : Basis p, U (u k) a * φ k a) * (star (φ k (w k)) * star (U (v k) (w k)))) := by
    refine Finset.sum_congr rfl fun w _ => ?_
    have hinner : (∑ z : Fin 4 → Basis p,
        (∏ k : Fin 4, U (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k)))) =
        ∏ k : Fin 4, (∑ a : Basis p, U (u k) a * φ k a) * star (φ k (w k)) := by
      have h1 : ∀ z : Fin 4 → Basis p,
          (∏ k : Fin 4, U (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k))) =
          ∏ k : Fin 4, U (u k) (z k) * φ k (z k) * star (φ k (w k)) := fun z => by
        rw [← Finset.prod_mul_distrib]; refine Finset.prod_congr rfl fun k _ => by ring
      simp_rw [h1]
      rw [← Fintype.prod_sum (fun k a => U (u k) a * φ k a * star (φ k (w k)))]
      refine Finset.prod_congr rfl fun k _ => (Finset.sum_mul _ _ _).symm
    rw [hinner, Complex.star_def, map_prod, ← Finset.prod_mul_distrib]
    refine Finset.prod_congr rfl fun k _ => by rw [← Complex.star_def]; ring
  rw [hfactor, ← Fintype.prod_sum (fun k b => (∑ a : Basis p, U (u k) a * φ k a) * (star (φ k b) * star (U (v k) b)))]
  refine Finset.prod_congr rfl fun k _ => ?_
  rw [← Finset.mul_sum, Complex.star_def, map_sum]
  congr 1
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [← Complex.star_def, star_mul']; ring

lemma pureState4_initialState {p : ℕ} :
    pureState4 (fun x : Basis p => if x = fun _ => 0 then (1 : ℂ) else 0)
      (fun x : Basis p => if x = fun _ => 0 then (1 : ℂ) else 0) =
    tensorPow 4 (initialState p) := by
  ext u v
  simp only [pureState4, tensorPow, initialState, Fin.prod_univ_four]
  have h1 : ∀ a b : Basis p,
      ((if a = fun _ => 0 then (1 : ℂ) else 0) * star (if b = fun _ => 0 then (1 : ℂ) else 0)) =
      if a = (fun _ => 0) ∧ b = (fun _ => 0) then 1 else 0 := fun a b => by
    by_cases ha : a = fun _ => 0 <;> by_cases hb : b = fun _ => 0 <;> simp [ha, hb]
  simp_rw [h1]

/-- Exact trace pairing identity: for unit vectors `ψ₀, ψ₁` and any `c : ℝ`,
`((D ∑_x ‖ψ₀ x‖² ‖ψ₁ x‖² - 1 - c)² : ℂ) = Tr(M_top_c c * pureState4 ψ₀ ψ₁)`. -/
lemma trace_M_top_c_pureState4 {p : ℕ} (c : ℝ) {ψ₀ ψ₁ : Basis p → ℂ}
    (h0 : ∑ x : Basis p, ‖ψ₀ x‖ ^ 2 = 1) (h1 : ∑ x : Basis p, ‖ψ₁ x‖ ^ 2 = 1) :
    (((2 : ℝ) ^ siteCount p * (∑ x : Basis p, ‖ψ₀ x‖ ^ 2 * ‖ψ₁ x‖ ^ 2) - 1 - c) ^ 2 : ℂ) =
      Matrix.trace (M_top_c c * pureState4 ψ₀ ψ₁) := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have htr : Matrix.trace (M_top_c c * pureState4 ψ₀ ψ₁) =
      ∑ u : Fin 4 → Basis p, M_top_c c u u * pureState4 ψ₀ ψ₁ u u := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun u _ => ?_
    rw [Finset.sum_eq_single u]
    · intro v _ hv; simp [M_top_c, hv.symm]
    · intro h; exact absurd (Finset.mem_univ u) h
  rw [htr]
  have hdiag : ∀ u : Fin 4 → Basis p,
      M_top_c c u u * pureState4 ψ₀ ψ₁ u u =
      ((((if u 0 = u 1 then D else 0) - (1 + c)) * (‖ψ₀ (u 0)‖ ^ 2 * ‖ψ₁ (u 1)‖ ^ 2) : ℝ) : ℂ) *
      ((((if u 2 = u 3 then D else 0) - (1 + c)) * (‖ψ₀ (u 2)‖ ^ 2 * ‖ψ₁ (u 3)‖ ^ 2) : ℝ) : ℂ) := by
    intro u
    dsimp only [M_top_c, pureState4, D]
    simp only [↓reduceIte]
    have hn : ∀ (z : ℂ), z * star z = ((‖z‖ ^ 2 : ℝ) : ℂ) := fun z => by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [hn, hn, hn, hn]
    push_cast; ring
  simp_rw [hdiag]
  let e4 : (Fin 4 → Basis p) ≃ (Basis p × Basis p) × (Basis p × Basis p) :=
    { toFun := fun u => ((u 0, u 1), (u 2, u 3))
      invFun := fun q k => match k with
        | 0 => q.1.1 | 1 => q.1.2 | 2 => q.2.1 | 3 => q.2.2
      left_inv := fun u => by funext k; fin_cases k <;> rfl
      right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e4.symm, Fintype.sum_prod_type]
  simp_rw [Fintype.sum_prod_type]
  have hsq_sum : (∑ x : Basis p, ∑ y : Basis p, ∑ z : Basis p, ∑ w : Basis p,
        ((((if x = y then D else 0) - (1 + c)) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) : ℝ) : ℂ) *
        ((((if z = w then D else 0) - (1 + c)) * (‖ψ₀ z‖ ^ 2 * ‖ψ₁ w‖ ^ 2) : ℝ) : ℂ)) =
      (∑ x : Basis p, ∑ y : Basis p,
        ((((if x = y then D else 0) - (1 + c)) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) : ℝ) : ℂ)) ^ 2 := by
    rw [sq, Finset.sum_mul]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => (Finset.mul_sum _ _ _).symm
  change _ = ∑ x : Basis p, ∑ y : Basis p, ∑ z : Basis p, ∑ w : Basis p,
      ((((if x = y then D else 0) - (1 + c)) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) : ℝ) : ℂ) *
      ((((if z = w then D else 0) - (1 + c)) * (‖ψ₀ z‖ ^ 2 * ‖ψ₁ w‖ ^ 2) : ℝ) : ℂ)
  rw [hsq_sum]
  have h1val : (∑ x : Basis p, ∑ y : Basis p,
        (((if x = y then D else 0) - (1 + c)) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) : ℝ)) =
      D * (∑ x : Basis p, ‖ψ₀ x‖ ^ 2 * ‖ψ₁ x‖ ^ 2) - 1 - c := by
    have hsplit : ∀ x y : Basis p,
        ((if x = y then D else 0) - (1 + c)) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) =
        (if x = y then D * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) else 0) - (1 + c) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) := fun x y => by
      split_ifs <;> ring
    simp_rw [hsplit, Finset.sum_sub_distrib]
    have hA : (∑ x : Basis p, ∑ y : Basis p, if x = y then D * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2) else 0) =
        D * ∑ x : Basis p, ‖ψ₀ x‖ ^ 2 * ‖ψ₁ x‖ ^ 2 := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [Finset.sum_eq_single x]
      · simp
      · intro y _ hy; simp [Ne.symm hy]
      · intro h; exact absurd (Finset.mem_univ x) h
    have hB : (∑ x : Basis p, ∑ y : Basis p, (1 + c) * (‖ψ₀ x‖ ^ 2 * ‖ψ₁ y‖ ^ 2)) = 1 + c := by
      simp_rw [← Finset.mul_sum]
      simp_rw [h1, mul_one]
      rw [h0, mul_one]
    rw [hA, hB]; ring
  congr 1
  simp_rw [← Complex.ofReal_sum]
  rw [h1val]
  dsimp only [D]; push_cast; rfl

/-- **Diagonal Second Moment Bound (from 4-Copy Spectral Gap + Global Haar Variance)**:
For `2 ≤ p` and any depth `ℓ`, letting `D = 2^n` and `μ_diag = (D - 1)/(D + 1)`:
`E_U[(pairExcess 0 0 U - μ_diag)²] ≤ 4 / D + 2 * D³ * (√(48/49))^(ℓ/2)`. -/
theorem diag_second_moment_bound {p : ℕ} (hp : 2 ≤ p) (ℓ : ℕ) :
    let D : ℝ := (2 : ℝ) ^ siteCount p
    let μ_diag : ℝ := (D - 1) / (D + 1)
    (∫ U : Circuit p ℓ, (pairExcess 0 0 U - μ_diag) ^ 2
      ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤
      4 / D + 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) := by
  intro D μ_diag
  have hp1 : 1 ≤ p := by omega
  have hDpos : 0 < D := by positivity
  have hD_ge1 : 1 ≤ D := one_le_pow₀ (by norm_num)
  have hμ0 : 0 ≤ μ_diag := div_nonneg (by linarith) (by linarith)
  have hμ1 : μ_diag ≤ 1 := (div_le_one (by linarith)).mpr (by linarith)
  let X₀ : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ := tensorPow 4 (initialState p)
  let e0 : Basis p → ℂ := fun x => if x = fun _ => 0 then 1 else 0
  have he0_norm : ∑ x : Basis p, ‖e0 x‖ ^ 2 = 1 := by
    dsimp only [e0]; rw [Finset.sum_eq_single (fun _ => 0)] <;> simp
  have hvec_U : ∀ (A : RegisterMatrix p), vecApply A e0 = fun x => A x (fun _ => 0) := fun A => by
    funext x; dsimp only [vecApply, e0]
    rw [Finset.sum_eq_single (fun _ => 0)]
    · simp
    · intro b _ hb; simp [hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- Step 1: Express LHS as `(Tr(M_top_c μ_diag * brickworkTwirl 4 0 ℓ X₀)).re`
  have hpt_U : ∀ U : Circuit p ℓ,
      (((pairExcess 0 0 U - μ_diag) ^ 2 : ℝ) : ℂ) =
      Matrix.trace (M_top_c μ_diag *
        (tensorPow 4 (subCircuitOp 0 ℓ U) * X₀ * (tensorPow 4 (subCircuitOp 0 ℓ U))ᴴ)) := by
    intro U
    dsimp only [X₀]
    rw [← pureState4_initialState, tensorPow4_conj_pureState4, hvec_U]
    have hnorm := vecApply_norm_sq (subCircuitOp_mem_unitaryGroup 0 ℓ U) he0_norm
    rw [hvec_U] at hnorm
    rw [← trace_M_top_c_pureState4 μ_diag hnorm hnorm]
    dsimp only [pairExcess, pathKet]
    simp_rw [pathUnitary_zero_eq_subCircuitOp]
    push_cast; rfl
  have hint_mat : ∀ x y : Fin 4 → Basis p, Integrable (fun U : Circuit p ℓ =>
      (tensorPow 4 (subCircuitOp 0 ℓ U) * X₀ * (tensorPow 4 (subCircuitOp 0 ℓ U))ᴴ) x y)
      (circuitLaw p ℓ : Measure (Circuit p ℓ)) := by
    intro x y
    have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) 0 ℓ)
    exact ((continuous_apply y).comp ((continuous_apply x).comp
      ((hT.matrix_mul (continuous_const : Continuous fun _ => X₀)).matrix_mul hT.matrix_conjTranspose))).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
  have hLHS : ((∫ U : Circuit p ℓ, (pairExcess 0 0 U - μ_diag) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) : ℝ) : ℂ) =
      Matrix.trace (M_top_c μ_diag * brickworkTwirl 4 0 ℓ X₀) := by
    rw [ofReal_integral, integral_congr_ae (Filter.Eventually.of_forall hpt_U)]
    let M0 : (Fin 4 → Basis p) → (Fin 4 → Basis p) → ℂ := fun y x => M_top_c μ_diag y x
    have htr_F : ∀ A : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
        Matrix.trace (M_top_c μ_diag * A) = ∑ y, ∑ x, M0 y x * A x y := fun A => by
      simp [M0, Matrix.trace, Matrix.diag, Matrix.mul_apply]
    simp_rw [htr_F]
    rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint_mat x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [integral_finsetSum _ fun x _ => (hint_mat x y).const_mul (M0 y x)]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [integral_const_mul, brickworkTwirl_eq_integral_forward 4 0 ℓ X₀ x y]
  -- Step 2: Express Haar value `(Tr(M_top_c μ_diag * twirl 4 (Basis p) X₀)).re ≤ 4 / D`
  have hHaar_eq : ((∫ V : UnitaryGroup (Basis p),
        ((D * ∑ x : Basis p, ‖V.val x (fun _ => 0)‖ ^ 4 - 1) - μ_diag) ^ 2
        ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) : ℝ) : ℂ) =
      Matrix.trace (M_top_c μ_diag * twirl 4 (Basis p) X₀) := by
    rw [ofReal_integral]
    have hpt_V : ∀ V : UnitaryGroup (Basis p),
        ((((D * ∑ x : Basis p, ‖V.val x (fun _ => 0)‖ ^ 4 - 1) - μ_diag) ^ 2 : ℝ) : ℂ) =
        hsInner (M_top_c μ_diag) (tensorPow 4 V.val * X₀ * (tensorPow 4 V.val)ᴴ) := by
      intro V
      dsimp only [X₀]
      rw [hsInner, M_top_c_conjTranspose, ← pureState4_initialState, tensorPow4_conj_pureState4, hvec_U]
      have hnorm := vecApply_norm_sq V.2 he0_norm
      rw [hvec_U] at hnorm
      rw [← trace_M_top_c_pureState4 μ_diag hnorm hnorm]
      have h4 : ∀ x : Basis p, ‖V.val x (fun _ => 0)‖ ^ 4 = ‖V.val x (fun _ => 0)‖ ^ 2 * ‖V.val x (fun _ => 0)‖ ^ 2 :=
        fun x => by ring
      simp_rw [h4]; dsimp only [D]; push_cast; rfl
    rw [integral_congr_ae (Filter.Eventually.of_forall hpt_V), ← hsInner_twirl_forward, hsInner, M_top_c_conjTranspose]
  have hHaar_le : (Matrix.trace (M_top_c μ_diag * twirl 4 (Basis p) X₀)).re ≤ 4 / D := by
    have hre := congrArg Complex.re hHaar_eq
    rw [Complex.ofReal_re] at hre
    rw [← hre]
    have h := haar_diag_second_moment (α := Basis p) (fun _ => 0)
    simpa only [card_basis_eq_pow, D, μ_diag] using h
  -- Step 3: Bound difference by Cauchy-Schwarz + `brickwork_contraction_four`
  have hX0_norm : ‖matToEucl X₀‖ = 1 := by
    have hsq : ‖matToEucl X₀‖ ^ 2 = 1 := by
      rw [← inner_self_eq_norm_sq (𝕜 := ℂ), inner_matToEucl, hsInner]
      have hX0H : X₀ᴴ = X₀ := by
        dsimp only [X₀]; rw [tensorPow_conjTranspose]
        congr 1; ext x y; simp only [Matrix.conjTranspose_apply, initialState]
        by_cases hx : x = fun _ => 0 <;> by_cases hy : y = fun _ => 0 <;> simp [hx, hy]
      have hX0sq : X₀ * X₀ = X₀ := by
        dsimp only [X₀]; rw [← tensorPow_mul]; congr 1
        ext x y; simp only [Matrix.mul_apply, initialState]
        rw [Finset.sum_eq_single (fun _ => 0)]
        · by_cases hx : x = fun _ => 0 <;> by_cases hy : y = fun _ => 0 <;> simp [hx, hy]
        · intro z _ hz; simp [hz]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hX0H, hX0sq, Matrix.trace]
      change (∑ u : Fin 4 → Basis p, X₀ u u).re = 1
      simp only [X₀, tensorPow, initialState]
      rw [Complex.re_sum, Finset.sum_eq_single (fun _ _ => 0)]
      · simp
      · intro u _ hu
        have hex : ∃ k : Fin 4, u k ≠ fun _ => 0 := by
          by_contra hall; push Not at hall; exact hu (funext hall)
        rcases hex with ⟨k₀, hk₀⟩
        rw [Finset.prod_eq_zero (Finset.mem_univ k₀) (by simp [hk₀])]
        simp
      · intro h; exact absurd (Finset.mem_univ _) h
    nlinarith [norm_nonneg (matToEucl X₀)]
  have hsub_norm : ‖matToEucl (X₀ - twirl 4 (Basis p) X₀)‖ ≤ 1 := by
    have horth : inner ℂ (matToEucl (twirl 4 (Basis p) X₀)) (matToEucl (X₀ - twirl 4 (Basis p) X₀)) = 0 := by
      rw [inner_matToEucl, hsInner_sub_right, ← hsInner_twirl_self_adjoint, twirl_idem, sub_self]
    have hpyth : ‖matToEucl X₀‖ ^ 2 =
        ‖matToEucl (twirl 4 (Basis p) X₀)‖ ^ 2 + ‖matToEucl (X₀ - twirl 4 (Basis p) X₀)‖ ^ 2 := by
      have hdecomp : matToEucl X₀ = matToEucl (twirl 4 (Basis p) X₀) + matToEucl (X₀ - twirl 4 (Basis p) X₀) := by
        rw [← map_add, add_sub_cancel]
      rw [hdecomp, norm_add_sq (𝕜 := ℂ), horth, map_zero, mul_zero, add_zero]
    rw [hX0_norm] at hpyth
    nlinarith [norm_nonneg (matToEucl (X₀ - twirl 4 (Basis p) X₀)), sq_nonneg ‖matToEucl (twirl 4 (Basis p) X₀)‖]
  have hdiff_le : (Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀))).re ≤
      2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) := by
    have hre_le : (Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀))).re ≤
        ‖Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀))‖ :=
      Complex.re_le_norm _
    have hcs : ‖Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀))‖ ≤
        ‖matToEucl (M_top_c (p := p) μ_diag)‖ * ‖matToEucl (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)‖ := by
      have hEq : Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)) =
          inner ℂ (matToEucl (M_top_c μ_diag)) (matToEucl (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)) := by
        rw [inner_matToEucl, hsInner, M_top_c_conjTranspose]
      rw [hEq]
      exact norm_inner_le_norm _ _
    have hgap := brickwork_contraction_four hp 0 ℓ X₀
    have hM := norm_matToEucl_M_top_c_le hp1 hμ0 hμ1
    have hstep1 : ‖matToEucl (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)‖ ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) := by
      calc _ ≤ (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) * ‖matToEucl (X₀ - twirl 4 (Basis p) X₀)‖ := hgap
        _ ≤ (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) * 1 :=
            mul_le_mul_of_nonneg_left hsub_norm (pow_nonneg (Real.sqrt_nonneg _) _)
        _ = (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) := mul_one _
    calc (Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀))).re
        ≤ ‖matToEucl (M_top_c μ_diag)‖ * ‖matToEucl (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)‖ :=
          le_trans hre_le hcs
      _ ≤ (2 * D ^ 3) * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) :=
          mul_le_mul hM hstep1 (norm_nonneg _) (by positivity)
  have hLHS_re := congrArg Complex.re hLHS
  rw [Complex.ofReal_re] at hLHS_re
  rw [hLHS_re]
  have hsplit : Matrix.trace (M_top_c μ_diag * brickworkTwirl 4 0 ℓ X₀) =
      Matrix.trace (M_top_c μ_diag * twirl 4 (Basis p) X₀) +
      Matrix.trace (M_top_c μ_diag * (brickworkTwirl 4 0 ℓ X₀ - twirl 4 (Basis p) X₀)) := by
    rw [← Matrix.trace_add, ← Matrix.mul_add, add_sub_cancel]
  rw [hsplit, Complex.add_re]
  linarith

/-! ### Splitting a Depth `d₁ + d₂` Circuit Into Independent Blocks -/

/-- Equivalence splitting `Circuit p (d₁ + d₂)` into bottom `d₁` layers and top `d₂` layers. -/
def splitCircuitAdd {p d₁ d₂ : ℕ} : Circuit p (d₁ + d₂) ≃ Circuit p d₁ × Circuit p d₂ where
  toFun U := (fun ⟨t, j⟩ => U (Fin.castAdd d₂ t, j), fun ⟨t, j⟩ => U (Fin.natAdd d₁ t, j))
  invFun q := fun ⟨t, j⟩ =>
    if h : t.val < d₁ then q.1 (⟨t.val, h⟩, j)
    else q.2 (⟨t.val - d₁, by have := t.isLt; omega⟩, j)
  left_inv U := by
    funext ⟨t, j⟩; dsimp only
    by_cases h : t.val < d₁
    · simp only [h, ↓reduceDIte]; congr 1
    · simp only [h, ↓reduceDIte]; congr 1; apply Prod.ext
      · apply Fin.ext; dsimp; omega
      · rfl
  right_inv q := by
    apply Prod.ext
    · funext ⟨t, j⟩; simp [t.isLt]
    · funext ⟨t, j⟩
      have h : ¬ d₁ + t.val < d₁ := by omega
      simp only [Fin.val_natAdd, h, ↓reduceDIte]
      exact congrArg q.2 (Prod.ext (Fin.ext (by dsimp; omega)) rfl)

lemma continuous_splitCircuitAdd_symm {p d₁ d₂ : ℕ} :
    Continuous (splitCircuitAdd (p := p) (d₁ := d₁) (d₂ := d₂)).symm := by
  refine continuous_pi fun ⟨t, j⟩ => ?_
  dsimp only [splitCircuitAdd, Equiv.coe_fn_symm_mk]
  by_cases h : t.val < d₁
  · simp only [h, ↓reduceDIte]; exact (continuous_apply ((⟨t.val, h⟩ : Fin d₁), j)).comp continuous_fst
  · simp only [h, ↓reduceDIte]
    exact (continuous_apply ((⟨t.val - d₁, by have := t.isLt; omega⟩ : Fin d₂), j)).comp continuous_snd

lemma measurePreserving_splitCircuitAdd {p d₁ d₂ : ℕ} :
    MeasurePreserving (splitCircuitAdd (p := p) (d₁ := d₁) (d₂ := d₂))
      (circuitLaw p (d₁ + d₂) : Measure (Circuit p (d₁ + d₂)))
      ((circuitLaw p d₁ : Measure (Circuit p d₁)).prod (circuitLaw p d₂ : Measure (Circuit p d₂))) := by
  let eIdx : (Fin (d₁ + d₂) × Fin (p + 1)) ≃ (Fin d₁ × Fin (p + 1)) ⊕ (Fin d₂ × Fin (p + 1)) :=
    { toFun := fun ⟨t, j⟩ =>
        if h : t.val < d₁ then Sum.inl (⟨t.val, h⟩, j)
        else Sum.inr (⟨t.val - d₁, by have := t.isLt; omega⟩, j)
      invFun := fun x => match x with
        | Sum.inl ⟨t, j⟩ => (Fin.castAdd d₂ t, j)
        | Sum.inr ⟨t, j⟩ => (Fin.natAdd d₁ t, j)
      left_inv := fun ⟨t, j⟩ => by
        dsimp only; split_ifs with h
        · congr 1
        · apply Prod.ext; · apply Fin.ext; dsimp; omega
          · rfl
      right_inv := fun x => by
        rcases x with ⟨t, j⟩ | ⟨t, j⟩
        · simp [t.isLt]
        · have h : ¬ d₁ + t.val < d₁ := by omega
          simp only [Fin.val_natAdd, h, ↓reduceDIte]
          congr 1; apply Prod.ext; · apply Fin.ext; dsimp; omega
          · rfl }
  have h1 : MeasurePreserving (MeasurableEquiv.piCongrLeft (fun _ => Gate) eIdx)
      (Measure.pi fun _ : Fin (d₁ + d₂) × Fin (p + 1) => (gateLaw : Measure Gate))
      (Measure.pi fun _ : (Fin d₁ × Fin (p + 1)) ⊕ (Fin d₂ × Fin (p + 1)) => (gateLaw : Measure Gate)) :=
    MeasureTheory.measurePreserving_piCongrLeft (fun _ => (gateLaw : Measure Gate)) eIdx
  have h2 : MeasurePreserving (MeasurableEquiv.sumPiEquivProdPi (fun _ => Gate))
      (Measure.pi fun _ : (Fin d₁ × Fin (p + 1)) ⊕ (Fin d₂ × Fin (p + 1)) => (gateLaw : Measure Gate))
      ((Measure.pi fun _ : Fin d₁ × Fin (p + 1) => (gateLaw : Measure Gate)).prod
       (Measure.pi fun _ : Fin d₂ × Fin (p + 1) => (gateLaw : Measure Gate))) :=
    MeasureTheory.measurePreserving_sumPiEquivProdPi (fun _ => (gateLaw : Measure Gate))
  have hcomp : (⇑(MeasurableEquiv.sumPiEquivProdPi (fun _ => Gate))) ∘
      (⇑(MeasurableEquiv.piCongrLeft (fun _ => Gate) eIdx)) =
      splitCircuitAdd (p := p) (d₁ := d₁) (d₂ := d₂) := by
    funext U; apply Prod.ext
    · funext ⟨t, j⟩
      have he : eIdx (Fin.castAdd d₂ t, j) = Sum.inl (t, j) := by simp [eIdx, t.isLt]
      change Equiv.piCongrLeft (fun _ => Gate) eIdx U (Sum.inl (t, j)) = U (Fin.castAdd d₂ t, j)
      rw [← he, Equiv.piCongrLeft_apply_apply]
    · funext ⟨t, j⟩
      have he : eIdx (Fin.natAdd d₁ t, j) = Sum.inr (t, j) := by
        have h : ¬ d₁ + t.val < d₁ := by omega
        simp only [eIdx, Equiv.coe_fn_mk, Fin.val_natAdd, h, ↓reduceDIte]
        congr 2; apply Fin.ext; dsimp; omega
      change Equiv.piCongrLeft (fun _ => Gate) eIdx U (Sum.inr (t, j)) = U (Fin.natAdd d₁ t, j)
      rw [← he, Equiv.piCongrLeft_apply_apply]
  have hmp := h2.comp h1
  rw [hcomp] at hmp
  exact hmp

lemma integral_circuitLaw_splitAdd {p d₁ d₂ : ℕ} {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (f : Circuit p (d₁ + d₂) → E) (hf : Continuous f) :
    (∫ U : Circuit p (d₁ + d₂), f U ∂(circuitLaw p (d₁ + d₂) : Measure (Circuit p (d₁ + d₂)))) =
      ∫ U₁ : Circuit p d₁, ∫ U₂ : Circuit p d₂, f (splitCircuitAdd.symm (U₁, U₂))
        ∂(circuitLaw p d₂ : Measure (Circuit p d₂))
        ∂(circuitLaw p d₁ : Measure (Circuit p d₁)) := by
  have hmp := measurePreserving_splitCircuitAdd (p := p) (d₁ := d₁) (d₂ := d₂)
  have hcont : Continuous (fun q : Circuit p d₁ × Circuit p d₂ => f (splitCircuitAdd.symm q)) :=
    hf.comp continuous_splitCircuitAdd_symm
  have hint : Integrable (fun q : Circuit p d₁ × Circuit p d₂ => f (splitCircuitAdd.symm q))
      ((circuitLaw p d₁ : Measure (Circuit p d₁)).prod (circuitLaw p d₂ : Measure (Circuit p d₂))) :=
    hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  rw [← integral_prod _ hint, ← hmp.map_eq, integral_map hmp.measurable.aemeasurable hcont.aestronglyMeasurable]
  exact integral_congr_ae (Filter.Eventually.of_forall fun U => by simp)

lemma subCircuitOp_splitAdd {p par0 d₁ : ℕ} :
    ∀ (d₂ : ℕ) (U : Circuit p (d₁ + d₂)),
      subCircuitOp par0 (d₁ + d₂) U =
        subCircuitOp (par0 + d₁) d₂ (splitCircuitAdd U).2 *
        subCircuitOp par0 d₁ (splitCircuitAdd U).1
  | 0, U => by
      simp only [Nat.add_zero, subCircuitOp, Matrix.one_mul]
      congr 1
  | d₂ + 1, U => by
      have h1 : subCircuitOp par0 (d₁ + (d₂ + 1)) U =
          layerOperator (p := p) (par0 + (d₁ + d₂)) (fun j => U (Fin.last (d₁ + d₂), j)) *
          subCircuitOp par0 (d₁ + d₂) (fun ⟨t, j⟩ => U (t.castSucc, j)) := rfl
      rw [h1, subCircuitOp_splitAdd d₂ (fun ⟨t, j⟩ => U (t.castSucc, j)), ← Matrix.mul_assoc]
      refine congrArg₂ (· * ·) ?_ ?_
      · dsimp only [subCircuitOp, splitCircuitAdd, Equiv.coe_fn_mk]
        have hpar : par0 + (d₁ + d₂) = par0 + d₁ + d₂ := by omega
        rw [hpar]
        refine congrArg₂ (· * ·) ?_ ?_
        · congr 1
        · congr 1
      · congr 1

lemma pathUnitary_splitAdd_zero_top {p d₁ : ℕ} :
    ∀ (d₂ : ℕ) (U : Circuit p (d₁ + d₂)) (E : ErrPath p (d₁ + d₂)),
      (∀ t : Fin d₂, E (Fin.natAdd d₁ t) = 0) →
      pathUnitary U E =
        subCircuitOp d₁ d₂ (splitCircuitAdd U).2 *
        pathUnitary (splitCircuitAdd U).1 (fun t => E (Fin.castAdd d₂ t))
  | 0, U, E, _ => by
      simp only [Nat.add_zero, subCircuitOp, Matrix.one_mul]
      congr 1
  | d₂ + 1, U, E, hzero => by
      have hlast0 : E (Fin.last (d₁ + d₂)) = 0 := by
        have h := hzero (Fin.last d₂)
        have heq : Fin.natAdd d₁ (Fin.last d₂) = Fin.last (d₁ + d₂) := Fin.ext (by simp)
        rwa [heq] at h
      have h1 : pathUnitary U E =
          pauliString (E (Fin.last (d₁ + d₂))) *
          layerOperator (p := p) (d₁ + d₂) (fun j => U (Fin.last (d₁ + d₂), j)) *
          pathUnitary (fun ⟨t, j⟩ => U (t.castSucc, j)) (fun t => E t.castSucc) := rfl
      rw [h1, hlast0, show (0 : Site p → Fin 4) = fun _ => 0 from rfl, pauliString_zero, Matrix.one_mul]
      have hz' : ∀ t : Fin d₂, (fun s : Fin (d₁ + d₂) => E s.castSucc) (Fin.natAdd d₁ t) = 0 := by
        intro t; dsimp only
        have heq : (Fin.natAdd d₁ t).castSucc = Fin.natAdd d₁ t.castSucc := Fin.ext (by simp)
        rw [heq]; exact hzero t.castSucc
      rw [pathUnitary_splitAdd_zero_top d₂ _ _ hz', ← Matrix.mul_assoc]
      refine congrArg₂ (· * ·) ?_ ?_
      · dsimp only [subCircuitOp, splitCircuitAdd, Equiv.coe_fn_mk]
        refine congrArg₂ (· * ·) ?_ ?_
        · congr 1
        · congr 1
      · refine congrArg₂ pathUnitary ?_ ?_
        · funext ⟨t, j⟩; exact congrArg U (Prod.ext (Fin.ext (by simp)) rfl)
        · funext t; exact congrArg E (Fin.ext (by simp))

/-! ### Weight-1 Pauli Specification, 4-Copy Action `R_op`, and Overlap Bounds -/

/-- A weight-1 Pauli error specification: site `site` and nonzero label `label ≠ 0`. -/
structure SinglePauli (p : ℕ) where
  site : Site p
  label : Fin 4
  label_ne : label ≠ 0

def SinglePauli.toString {p : ℕ} (e : SinglePauli p) : Site p → Fin 4 :=
  fun s => if s = e.site then e.label else 0

/-- 4-copy operator `I ⊗ P ⊗ I ⊗ P`. -/
def pauliCopy13 {p : ℕ} (P : Site p → Fin 4) : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ :=
  fun u v =>
    (if u 0 = v 0 then 1 else 0) * pauliString P (u 1) (v 1) *
    (if u 2 = v 2 then 1 else 0) * pauliString P (u 3) (v 3)

lemma pauliCopy13_conjTranspose {p : ℕ} (P : Site p → Fin 4) :
    (pauliCopy13 P)ᴴ = pauliCopy13 P := by
  ext u v
  rw [Matrix.conjTranspose_apply]
  dsimp only [pauliCopy13]
  have hp : ∀ a b : Basis p, star (pauliString P b a) = pauliString P a b := fun a b => by
    have := congrFun (congrFun (pauliString_conjTranspose P) a) b
    simpa [Matrix.conjTranspose_apply] using this
  simp only [star_mul', hp]
  have h0 : star (if v 0 = u 0 then (1 : ℂ) else 0) = if u 0 = v 0 then 1 else 0 := by
    by_cases h : u 0 = v 0 <;> simp [h, eq_comm]
  have h2 : star (if v 2 = u 2 then (1 : ℂ) else 0) = if u 2 = v 2 then 1 else 0 := by
    by_cases h : u 2 = v 2 <;> simp [h, eq_comm]
  rw [h0, h2]

lemma pauliCopy13_mul_self {p : ℕ} (P : Site p → Fin 4) :
    pauliCopy13 P * pauliCopy13 P = 1 := by
  ext u v
  rw [Matrix.mul_apply, Matrix.one_apply]
  let Q : Fin 4 → RegisterMatrix p := fun k => if k.val % 2 = 0 then 1 else pauliString P
  have hfac : ∀ a b : Fin 4 → Basis p, pauliCopy13 P a b = ∏ k : Fin 4, Q k (a k) (b k) := fun a b => by
    simp only [pauliCopy13, Fin.prod_univ_four, Q]; rfl
  simp_rw [hfac, ← Finset.prod_mul_distrib]
  rw [← Fintype.prod_sum (fun k z => Q k (u k) z * Q k z (v k))]
  have hQ2 : ∀ k : Fin 4, (∑ z : Basis p, Q k (u k) z * Q k z (v k)) = if u k = v k then 1 else 0 := by
    intro k
    have hmul : (Q k * Q k) (u k) (v k) = ∑ z : Basis p, Q k (u k) z * Q k z (v k) := Matrix.mul_apply
    rw [← hmul]
    have h1 : Q k * Q k = 1 := by
      dsimp only [Q]; split_ifs
      · exact Matrix.one_mul 1
      · exact pauliString_mul_self P
    rw [h1, Matrix.one_apply]
  simp_rw [hQ2]
  by_cases h : u = v
  · subst h; simp
  · rw [ite_eq_right_iff.mpr fun hp => absurd hp h]
    have hex : ∃ k : Fin 4, u k ≠ v k := by by_contra hall; push Not at hall; exact h (funext hall)
    rcases hex with ⟨k₀, hk₀⟩
    exact Finset.prod_eq_zero (Finset.mem_univ k₀) (by simp [hk₀])

lemma pauliCopy13_mem_unitaryGroup {p : ℕ} (P : Site p → Fin 4) :
    pauliCopy13 P ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ := by
  rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, pauliCopy13_conjTranspose, pauliCopy13_mul_self]

/-- 4-copy conjugation superoperator `R_op P X = (I ⊗ P ⊗ I ⊗ P) X (I ⊗ P ⊗ I ⊗ P)`. -/
def R_op {p : ℕ} (P : Site p → Fin 4) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ :=
  pauliCopy13 P * X * pauliCopy13 P

lemma R_op_add {p : ℕ} (P : Site p → Fin 4) (X Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    R_op P (X + Y) = R_op P X + R_op P Y := by
  simp only [R_op, Matrix.mul_add, Matrix.add_mul]

lemma R_op_sub {p : ℕ} (P : Site p → Fin 4) (X Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    R_op P (X - Y) = R_op P X - R_op P Y := by
  simp only [R_op, Matrix.mul_sub, Matrix.sub_mul]

lemma R_op_smul {p : ℕ} (P : Site p → Fin 4) (c : ℂ) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    R_op P (c • X) = c • R_op P X := by
  simp only [R_op, Matrix.mul_smul, Matrix.smul_mul]

lemma R_op_self_adjoint {p : ℕ} (P : Site p → Fin 4)
    (A B : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    hsInner A (R_op P B) = hsInner (R_op P A) B := by
  simp only [hsInner, R_op, Matrix.conjTranspose_mul, pauliCopy13_conjTranspose]
  rw [← Matrix.mul_assoc Aᴴ (pauliCopy13 P * B) (pauliCopy13 P), Matrix.trace_mul_comm,
    ← Matrix.mul_assoc Aᴴ (pauliCopy13 P) B, ← Matrix.mul_assoc]

lemma norm_matToEucl_R_op {p : ℕ} (P : Site p → Fin 4)
    (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    ‖matToEucl (R_op P X)‖ = ‖matToEucl X‖ := by
  have hsq : ‖matToEucl (R_op P X)‖ ^ 2 = ‖matToEucl X‖ ^ 2 := by
    rw [← inner_self_eq_norm_sq (𝕜 := ℂ), ← inner_self_eq_norm_sq (𝕜 := ℂ),
      inner_matToEucl, inner_matToEucl, R_op_self_adjoint]
    have h2 : R_op P (R_op P X) = X := by
      simp only [R_op, ← Matrix.mul_assoc, pauliCopy13_mul_self, Matrix.one_mul]
      rw [Matrix.mul_assoc, pauliCopy13_mul_self, Matrix.mul_one]
    rw [h2]
  nlinarith [norm_nonneg (matToEucl (R_op P X)), norm_nonneg (matToEucl X)]

lemma R_op_pureState4 {p : ℕ} (P : Site p → Fin 4) (φ₀ φ₁ : Basis p → ℂ) :
    R_op P (pureState4 φ₀ φ₁) = pureState4 φ₀ (vecApply (pauliString P) φ₁) := by
  ext u v
  let Q : Fin 4 → RegisterMatrix p := fun k => if k.val % 2 = 0 then 1 else pauliString P
  let φ : Fin 4 → Basis p → ℂ := fun k => if k.val % 2 = 0 then φ₀ else φ₁
  have hQ_eq : ∀ a b : Fin 4 → Basis p, pauliCopy13 P a b = ∏ k : Fin 4, Q k (a k) (b k) := fun a b => by
    simp only [pauliCopy13, Fin.prod_univ_four, Q]; rfl
  have hpure : ∀ a b : Fin 4 → Basis p, pureState4 φ₀ φ₁ a b = ∏ k : Fin 4, φ k (a k) * star (φ k (b k)) := fun a b => by
    simp only [pureState4, Fin.prod_univ_four, φ]; rfl
  have hQ_herm : ∀ k : Fin 4, ∀ a b : Basis p, Q k a b = star (Q k b a) := fun k a b => by
    dsimp only [Q]; split_ifs
    · by_cases h : a = b <;> simp [h, Matrix.one_apply, eq_comm]
    · have := congrFun (congrFun (pauliString_conjTranspose P) a) b
      simpa [Matrix.conjTranspose_apply] using this.symm
  have hrhs : pureState4 φ₀ (vecApply (pauliString P) φ₁) u v =
      ∏ k : Fin 4, (∑ a : Basis p, Q k (u k) a * φ k a) * star (∑ b : Basis p, Q k (v k) b * φ k b) := by
    have h1 : ∀ x : Basis p, (∑ a : Basis p, (1 : RegisterMatrix p) x a * φ₀ a) = φ₀ x := fun x => by
      rw [Finset.sum_eq_single x]
      · simp
      · intro a _ ha; simp [Matrix.one_apply_ne (Ne.symm ha)]
      · intro h; exact absurd (Finset.mem_univ x) h
    have hQ0 : Q 0 = 1 := rfl
    have hQ1 : Q 1 = pauliString P := rfl
    have hQ2 : Q 2 = 1 := rfl
    have hQ3 : Q 3 = pauliString P := rfl
    have hφ0 : φ 0 = φ₀ := rfl
    have hφ1 : φ 1 = φ₁ := rfl
    have hφ2 : φ 2 = φ₀ := rfl
    have hφ3 : φ 3 = φ₁ := rfl
    rw [Fin.prod_univ_four, hQ0, hQ1, hQ2, hQ3, hφ0, hφ1, hφ2, hφ3, h1, h1, h1, h1]
    rfl
  rw [hrhs]
  simp only [R_op, Matrix.mul_apply, hQ_eq, hpure]
  have hfactor : (∑ w : Fin 4 → Basis p,
        (∑ z : Fin 4 → Basis p, (∏ k : Fin 4, Q k (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k)))) *
        (∏ k : Fin 4, Q k (w k) (v k))) =
      ∑ w : Fin 4 → Basis p, ∏ k : Fin 4,
        ((∑ a : Basis p, Q k (u k) a * φ k a) * (star (φ k (w k)) * star (Q k (v k) (w k)))) := by
    refine Finset.sum_congr rfl fun w _ => ?_
    have hinner : (∑ z : Fin 4 → Basis p,
        (∏ k : Fin 4, Q k (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k)))) =
        ∏ k : Fin 4, (∑ a : Basis p, Q k (u k) a * φ k a) * star (φ k (w k)) := by
      have h1 : ∀ z : Fin 4 → Basis p,
          (∏ k : Fin 4, Q k (u k) (z k)) * (∏ k : Fin 4, φ k (z k) * star (φ k (w k))) =
          ∏ k : Fin 4, Q k (u k) (z k) * φ k (z k) * star (φ k (w k)) := fun z => by
        rw [← Finset.prod_mul_distrib]; refine Finset.prod_congr rfl fun k _ => by ring
      simp_rw [h1]
      rw [← Fintype.prod_sum (fun k a => Q k (u k) a * φ k a * star (φ k (w k)))]
      refine Finset.prod_congr rfl fun k _ => (Finset.sum_mul _ _ _).symm
    rw [hinner, ← Finset.prod_mul_distrib]
    refine Finset.prod_congr rfl fun k _ => by rw [hQ_herm k (w k) (v k)]; ring
  rw [hfactor, ← Fintype.prod_sum (fun k b => (∑ a : Basis p, Q k (u k) a * φ k a) * (star (φ k b) * star (Q k (v k) b)))]
  refine Finset.prod_congr rfl fun k _ => ?_
  rw [← Finset.mul_sum, Complex.star_def, map_sum]
  congr 1
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [← Complex.star_def, star_mul']; ring

/-- Subgroup `H ⊂ S_4` of permutations preserving copy parity `{0, 2}` and `{1, 3}`. -/
def isEvenOddPerm (π : Equiv.Perm (Fin 4)) : Prop :=
  ∀ k : Fin 4, (π k).val % 2 = k.val % 2

lemma R_op_permOp_of_evenOdd {p : ℕ} (P : Site p → Fin 4) {π : Equiv.Perm (Fin 4)}
    (hπ : isEvenOddPerm π) :
    R_op P (permOp (Basis p) π) = permOp (Basis p) π := by
  have hcomm : pauliCopy13 P * permOp (Basis p) π = permOp (Basis p) π * pauliCopy13 P := by
    ext u v
    simp only [Matrix.mul_apply, permOp]
    rw [Finset.sum_eq_single (fun k => v (π⁻¹ k))]
    · rw [Finset.sum_eq_single (fun k => u (π k))]
      · have h1 : (fun k => (fun j => v (π⁻¹ j)) (π k)) = v := by funext k; simp
        simp only [h1, ↓reduceIte, mul_one, one_mul]
        let Q : Fin 4 → RegisterMatrix p := fun k => if k.val % 2 = 0 then 1 else pauliString P
        have hfac : ∀ a b : Fin 4 → Basis p, pauliCopy13 P a b = ∏ k : Fin 4, Q k (a k) (b k) := fun a b => by
          simp only [pauliCopy13, Fin.prod_univ_four, Q]; rfl
        rw [hfac, hfac, ← Equiv.prod_comp π]
        refine Finset.prod_congr rfl fun k _ => ?_
        have hQ : Q (π k) = Q k := by dsimp only [Q]; rw [hπ k]
        rw [hQ]; simp
      · intro z _ hz; simp [Ne.symm hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro z _ hz
      have hne : (fun k => z (π k)) ≠ v := fun h => hz (by funext k; rw [← h]; simp)
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [R_op, hcomm, Matrix.mul_assoc, pauliCopy13_mul_self, Matrix.mul_one]

/-- Key overlap bound: for any `π ∉ H` and unit vectors `φ₀, φ₁`,
`‖hsInner (permOp (Basis p) π) (pureState4 φ₀ φ₁)‖ ≤ ‖∑ x, star (φ₀ x) * φ₁ x‖²`. -/
lemma norm_hsInner_permOp_pureState4_le {p : ℕ} {π : Equiv.Perm (Fin 4)}
    (hnot : ¬ isEvenOddPerm π) {φ₀ φ₁ : Basis p → ℂ}
    (h0 : ∑ x : Basis p, ‖φ₀ x‖ ^ 2 = 1) (h1 : ∑ x : Basis p, ‖φ₁ x‖ ^ 2 = 1) :
    ‖hsInner (permOp (Basis p) π) (pureState4 φ₀ φ₁)‖ ≤
      ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ ^ 2 := by
  let φ : Fin 4 → Basis p → ℂ := fun k => if k.val % 2 = 0 then φ₀ else φ₁
  have hprod : hsInner (permOp (Basis p) π) (pureState4 φ₀ φ₁) =
      ∏ j : Fin 4, ∑ x : Basis p, star (φ j x) * φ (π j) x := by
    rw [hsInner, permOp_conjTranspose, Matrix.trace]
    simp only [Matrix.diag, Matrix.mul_apply, permOp]
    have hinner : ∀ u : Fin 4 → Basis p,
        (∑ v : Fin 4 → Basis p, (if (fun k => u (π⁻¹ k)) = v then (1 : ℂ) else 0) * pureState4 φ₀ φ₁ v u) =
        ∏ j : Fin 4, star (φ j (u j)) * φ (π j) (u j) := by
      intro u
      rw [Finset.sum_eq_single (fun k => u (π⁻¹ k))]
      · simp only [↓reduceIte, one_mul]
        have hp : pureState4 φ₀ φ₁ (fun k => u (π⁻¹ k)) u =
            (∏ k : Fin 4, φ k (u (π⁻¹ k))) * (∏ k : Fin 4, star (φ k (u k))) := by
          have hφ0 : φ 0 = φ₀ := rfl; have hφ1 : φ 1 = φ₁ := rfl
          have hφ2 : φ 2 = φ₀ := rfl; have hφ3 : φ 3 = φ₁ := rfl
          rw [Fin.prod_univ_four, Fin.prod_univ_four, hφ0, hφ1, hφ2, hφ3]
          dsimp only [pureState4]; ring
        rw [hp, ← Equiv.prod_comp π]
        have hinv : ∀ j : Fin 4, π⁻¹ (π j) = j := fun j => by
          change π.symm (π j) = j; exact π.symm_apply_apply j
        simp_rw [hinv]
        rw [← Finset.prod_mul_distrib]
        refine Finset.prod_congr rfl fun j _ => by ring
      · intro v _ hv
        have hne : (fun k => u (π⁻¹ k)) ≠ v := Ne.symm hv
        rw [ite_eq_right_iff.mpr fun h => absurd h hne, zero_mul]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hinner]
    exact (Fintype.prod_sum (fun j x => star (φ j x) * φ (π j) x)).symm
  rw [hprod, norm_prod]
  -- Every factor has norm ≤ 1 by Cauchy-Schwarz
  have hle1 : ∀ j : Fin 4, ‖∑ x : Basis p, star (φ j x) * φ (π j) x‖ ≤ 1 := by
    intro j
    have hcs1 : ‖∑ x : Basis p, star (φ j x) * φ (π j) x‖ ≤ ∑ x : Basis p, ‖φ j x‖ * ‖φ (π j) x‖ := by
      calc _ ≤ ∑ x : Basis p, ‖star (φ j x) * φ (π j) x‖ := norm_sum_le _ _
        _ = _ := Finset.sum_congr rfl fun x _ => by rw [norm_mul, norm_star]
    have hcs2 := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Basis p))
      (fun x => ‖φ j x‖) (fun x => ‖φ (π j) x‖)
    have hnorm_k : ∀ k : Fin 4, ∑ x : Basis p, ‖φ k x‖ ^ 2 = 1 := fun k => by
      dsimp only [φ]; split_ifs <;> assumption
    rw [hnorm_k j, hnorm_k (π j), mul_one] at hcs2
    have hsq : ‖∑ x : Basis p, star (φ j x) * φ (π j) x‖ ^ 2 ≤ 1 :=
      le_trans (pow_le_pow_left₀ (norm_nonneg _) hcs1 2) hcs2
    nlinarith [norm_nonneg (∑ x : Basis p, star (φ j x) * φ (π j) x)]
  -- Since `π ∉ H`, there exist `j₀` (even→odd) and `j₁` (odd→even) with `j₀ ≠ j₁`!
  have hex_pair : ∃ j₀ j₁ : Fin 4, j₀ ≠ j₁ ∧
      j₀.val % 2 = 0 ∧ (π j₀).val % 2 = 1 ∧ j₁.val % 2 = 1 ∧ (π j₁).val % 2 = 0 := by
    have hodd : ∀ k : Fin 4, k.val % 2 = 0 ∨ k.val % 2 = 1 := fun k => by omega
    have h02_not_closed : ¬ ((π 0).val % 2 = 0 ∧ (π 2).val % 2 = 0) := by
      rintro ⟨hp0, hp2⟩
      apply hnot; intro k
      have hp13 : (π 1).val % 2 = 1 ∧ (π 3).val % 2 = 1 := by
        have hne : ∀ a b : Fin 4, a ≠ b → π a ≠ π b := fun a b h => fun heq => h (π.injective heq)
        have hc : ∀ x : Fin 4, x.val % 2 = 0 → x = 0 ∨ x = 2 := fun x hx => by fin_cases x <;> simp_all
        have h0_c := hc (π 0) hp0; have h2_c := hc (π 2) hp2
        have hne02 : π 0 ≠ π 2 := hne 0 2 (by decide)
        have h1_ne : π 1 ≠ 0 ∧ π 1 ≠ 2 := by
          rcases h0_c with h0' | h0' <;> rcases h2_c with h2' | h2'
          · exact absurd (h0'.trans h2'.symm) hne02
          · exact ⟨h0' ▸ hne 1 0 (by decide), h2' ▸ hne 1 2 (by decide)⟩
          · exact ⟨h2' ▸ hne 1 2 (by decide), h0' ▸ hne 1 0 (by decide)⟩
          · exact absurd (h0'.trans h2'.symm) hne02
        have h3_ne : π 3 ≠ 0 ∧ π 3 ≠ 2 := by
          rcases h0_c with h0' | h0' <;> rcases h2_c with h2' | h2'
          · exact absurd (h0'.trans h2'.symm) hne02
          · exact ⟨h0' ▸ hne 3 0 (by decide), h2' ▸ hne 3 2 (by decide)⟩
          · exact ⟨h2' ▸ hne 3 2 (by decide), h0' ▸ hne 3 0 (by decide)⟩
          · exact absurd (h0'.trans h2'.symm) hne02
        constructor
        · generalize hx : π 1 = x at h1_ne; fin_cases x <;> simp_all
        · generalize hx : π 3 = x at h3_ne; fin_cases x <;> simp_all
      fin_cases k <;> simp [hp0, hp2, hp13.1, hp13.2]
    have hex0 : ∃ j₀ : Fin 4, j₀.val % 2 = 0 ∧ (π j₀).val % 2 = 1 := by
      by_cases h0' : (π 0).val % 2 = 0
      · refine ⟨2, by decide, ?_⟩
        rcases hodd (π 2) with h2' | h2'
        · exact absurd ⟨h0', h2'⟩ h02_not_closed
        · exact h2'
      · refine ⟨0, by decide, ?_⟩
        rcases hodd (π 0) with h0'' | h0''
        · exact absurd h0'' h0'
        · exact h0''
    have hex1 : ∃ j₁ : Fin 4, j₁.val % 2 = 1 ∧ (π j₁).val % 2 = 0 := by
      by_contra hall; push Not at hall
      have hp1 : (π 1).val % 2 = 1 := by
        rcases hodd (π 1) with h | h
        · exact absurd h (hall 1 (by decide))
        · exact h
      have hp3 : (π 3).val % 2 = 1 := by
        rcases hodd (π 3) with h | h
        · exact absurd h (hall 3 (by decide))
        · exact h
      have hne : ∀ a b : Fin 4, a ≠ b → π a ≠ π b := fun a b h => fun heq => h (π.injective heq)
      have hc : ∀ x : Fin 4, x.val % 2 = 1 → x = 1 ∨ x = 3 := fun x hx => by fin_cases x <;> simp_all
      have h1_c := hc (π 1) hp1; have h3_c := hc (π 3) hp3
      have hne13 : π 1 ≠ π 3 := hne 1 3 (by decide)
      have h0_ne : π 0 ≠ 1 ∧ π 0 ≠ 3 := by
        rcases h1_c with h1' | h1' <;> rcases h3_c with h3' | h3'
        · exact absurd (h1'.trans h3'.symm) hne13
        · exact ⟨h1' ▸ hne 0 1 (by decide), h3' ▸ hne 0 3 (by decide)⟩
        · exact ⟨h3' ▸ hne 0 3 (by decide), h1' ▸ hne 0 1 (by decide)⟩
        · exact absurd (h1'.trans h3'.symm) hne13
      have h2_ne : π 2 ≠ 1 ∧ π 2 ≠ 3 := by
        rcases h1_c with h1' | h1' <;> rcases h3_c with h3' | h3'
        · exact absurd (h1'.trans h3'.symm) hne13
        · exact ⟨h1' ▸ hne 2 1 (by decide), h3' ▸ hne 2 3 (by decide)⟩
        · exact ⟨h3' ▸ hne 2 3 (by decide), h1' ▸ hne 2 1 (by decide)⟩
        · exact absurd (h1'.trans h3'.symm) hne13
      have hp0 : (π 0).val % 2 = 0 := by generalize hx : π 0 = x at h0_ne; fin_cases x <;> simp_all
      have hp2 : (π 2).val % 2 = 0 := by generalize hx : π 2 = x at h2_ne; fin_cases x <;> simp_all
      exact h02_not_closed ⟨hp0, hp2⟩
    rcases hex0 with ⟨j₀, hj₀, hpj₀⟩
    rcases hex1 with ⟨j₁, hj₁, hpj₁⟩
    exact ⟨j₀, j₁, fun h => by rw [h] at hj₀; omega, hj₀, hpj₀, hj₁, hpj₁⟩
  rcases hex_pair with ⟨j₀, j₁, hne, hj₀, hpj₀, hj₁, hpj₁⟩
  let g : Fin 4 → ℝ := fun j => ‖∑ x : Basis p, star (φ j x) * φ (π j) x‖
  change (∏ j : Fin 4, g j) ≤ ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ ^ 2
  rw [← Finset.mul_prod_erase Finset.univ g (Finset.mem_univ j₀)]
  have hm1 : j₁ ∈ (Finset.univ : Finset (Fin 4)).erase j₀ := Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_univ _⟩
  rw [← Finset.mul_prod_erase _ g hm1, ← mul_assoc]
  have hrest : (∏ j ∈ ((Finset.univ : Finset (Fin 4)).erase j₀).erase j₁, g j) ≤ 1 := by
    have hprod1 : ∀ S : Finset (Fin 4), (∏ j ∈ S, g j) ≤ 1 := fun S => by
      induction S using Finset.induction_on with
      | empty => simp
      | @insert a S ha ih =>
        rw [Finset.prod_insert ha]
        calc g a * ∏ j ∈ S, g j ≤ 1 * 1 :=
              mul_le_mul (hle1 a) ih (Finset.prod_nonneg fun j _ => norm_nonneg _) (by norm_num)
          _ = 1 := one_mul 1
    exact hprod1 _
  have hg0 : g j₀ = ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ := by
    dsimp only [g, φ]; simp [hj₀, hpj₀]
  have hg1 : g j₁ = ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ := by
    dsimp only [g, φ]; simp only [hj₁, hpj₁, one_ne_zero, ↓reduceIte]
    have hstar : (∑ x : Basis p, star (φ₁ x) * φ₀ x) = star (∑ x : Basis p, star (φ₀ x) * φ₁ x) := by
      rw [star_sum]; refine Finset.sum_congr rfl fun x _ => by simp only [star_mul', star_star]; ring
    rw [hstar, norm_star]
  rw [hg0, hg1, ← sq]
  calc ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ ^ 2 *
        (∏ j ∈ ((Finset.univ : Finset (Fin 4)).erase j₀).erase j₁, g j)
      ≤ ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ ^ 2 * 1 :=
        mul_le_mul_of_nonneg_left hrest (sq_nonneg _)
    _ = ‖∑ x : Basis p, star (φ₀ x) * φ₁ x‖ ^ 2 := mul_one _

/-- **4-Copy Brickwork Overlap Bound (for `π ∉ H`)**:
For `1 ≤ p`, `1 ≤ d`, `¬ isEvenOddPerm π`, weight-1 Pauli `e`, and unit vectors `ψ₀, ψ₁`:
`‖hsInner (permOp (Basis p) π) (R_op e.toString (brickworkTwirl 4 par0 d (pureState4 ψ₀ ψ₁)))‖ ≤ (16/25)^d + 2/2^n`. -/
lemma norm_hsInner_permOp_R_op_brickwork_le {p : ℕ} (hp : 1 ≤ p) (par0 d : ℕ) (hd : 1 ≤ d)
    {π : Equiv.Perm (Fin 4)} (hnot : ¬ isEvenOddPerm π) (e : SinglePauli p)
    {ψ₀ ψ₁ : Basis p → ℂ} (h0 : ∑ x : Basis p, ‖ψ₀ x‖ ^ 2 = 1) (h1 : ∑ x : Basis p, ‖ψ₁ x‖ ^ 2 = 1) :
    ‖hsInner (permOp (Basis p) π) (R_op e.toString (brickworkTwirl 4 par0 d (pureState4 ψ₀ ψ₁)))‖ ≤
      (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p := by
  have hint_mat : ∀ x y : Fin 4 → Basis p, Integrable (fun U : Circuit p d =>
      (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
        (tensorPow 4 (subCircuitOp par0 d U))ᴴ) x y) (circuitLaw p d : Measure (Circuit p d)) := by
    intro x y
    have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par0 d)
    exact ((continuous_apply y).comp ((continuous_apply x).comp
      ((hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul
        hT.matrix_conjTranspose))).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hint_eq : hsInner (permOp (Basis p) π) (R_op e.toString (brickworkTwirl 4 par0 d (pureState4 ψ₀ ψ₁))) =
      ∫ U : Circuit p d,
        hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
            (tensorPow 4 (subCircuitOp par0 d U))ᴴ))
        ∂(circuitLaw p d : Measure (Circuit p d)) := by
    rw [R_op_self_adjoint]
    let A := R_op e.toString (permOp (Basis p) π)
    have htr : ∀ X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
        hsInner A X = ∑ y, ∑ x, Aᴴ y x * X x y := fun X => by
      simp [hsInner, Matrix.trace, Matrix.diag, Matrix.mul_apply]
    have h1' : hsInner A (brickworkTwirl 4 par0 d (pureState4 ψ₀ ψ₁)) =
        ∫ U : Circuit p d, hsInner A (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
          (tensorPow 4 (subCircuitOp par0 d U))ᴴ) ∂(circuitLaw p d : Measure (Circuit p d)) := by
      let A0 : (Fin 4 → Basis p) → (Fin 4 → Basis p) → ℂ := fun y x => Aᴴ y x
      have htr' : ∀ X, hsInner A X = ∑ y, ∑ x, A0 y x * X x y := fun X => htr X
      simp_rw [htr']
      rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint_mat x y).const_mul (A0 y x)]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [integral_finsetSum _ fun x _ => (hint_mat x y).const_mul (A0 y x)]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [integral_const_mul, brickworkTwirl_eq_integral_forward 4 par0 d (pureState4 ψ₀ ψ₁) x y]
    rw [h1']
    refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
    exact (R_op_self_adjoint e.toString (permOp (Basis p) π) _).symm
  rw [hint_eq]
  have hpt : ∀ U : Circuit p d,
      ‖hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
            (tensorPow 4 (subCircuitOp par0 d U))ᴴ))‖ ≤
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (ψ₀ x) * ((subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) x y * ψ₁ y‖ ^ 2 := by
    intro U
    rw [tensorPow4_conj_pureState4, R_op_pureState4]
    have hU := subCircuitOp_mem_unitaryGroup (p := p) par0 d U
    have hφ0 : ∑ x : Basis p, ‖vecApply (subCircuitOp par0 d U) ψ₀ x‖ ^ 2 = 1 := vecApply_norm_sq hU h0
    have hφ1 : ∑ x : Basis p, ‖vecApply (pauliString e.toString) (vecApply (subCircuitOp par0 d U) ψ₁) x‖ ^ 2 = 1 :=
      vecApply_norm_sq (pauliString_mem_unitaryGroup _) (vecApply_norm_sq hU h1)
    refine le_trans (norm_hsInner_permOp_pureState4_le hnot hφ0 hφ1) ?_
    have hinner : (∑ z : Basis p, star (vecApply (subCircuitOp par0 d U) ψ₀ z) *
          vecApply (pauliString e.toString) (vecApply (subCircuitOp par0 d U) ψ₁) z) =
        ∑ x : Basis p, ∑ y : Basis p,
          star (ψ₀ x) * ((subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) x y * ψ₁ y := by
      dsimp only [vecApply]
      simp_rw [star_sum, Finset.sum_mul, Finset.mul_sum]
      -- Swap sums cleanly: `z, x, w, y` -> `x, y, z, w`
      have hstep1 : (∑ z : Basis p, ∑ x : Basis p, ∑ w : Basis p, ∑ y : Basis p,
            star (subCircuitOp par0 d U z x * ψ₀ x) * (pauliString e.toString z w * (subCircuitOp par0 d U w y * ψ₁ y))) =
          ∑ x : Basis p, ∑ y : Basis p, ∑ w : Basis p, ∑ z : Basis p,
            star (ψ₀ x) * ((subCircuitOp par0 d U)ᴴ x z * pauliString e.toString z w * subCircuitOp par0 d U w y) * ψ₁ y := by
        calc _ = ∑ x : Basis p, ∑ z : Basis p, ∑ w : Basis p, ∑ y : Basis p,
                star (subCircuitOp par0 d U z x * ψ₀ x) * (pauliString e.toString z w * (subCircuitOp par0 d U w y * ψ₁ y)) :=
              Finset.sum_comm
          _ = ∑ x : Basis p, ∑ w : Basis p, ∑ z : Basis p, ∑ y : Basis p,
                star (subCircuitOp par0 d U z x * ψ₀ x) * (pauliString e.toString z w * (subCircuitOp par0 d U w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_comm
          _ = ∑ x : Basis p, ∑ w : Basis p, ∑ y : Basis p, ∑ z : Basis p,
                star (subCircuitOp par0 d U z x * ψ₀ x) * (pauliString e.toString z w * (subCircuitOp par0 d U w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun w _ => Finset.sum_comm
          _ = ∑ x : Basis p, ∑ y : Basis p, ∑ w : Basis p, ∑ z : Basis p,
                star (subCircuitOp par0 d U z x * ψ₀ x) * (pauliString e.toString z w * (subCircuitOp par0 d U w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_comm
          _ = _ := Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ =>
              Finset.sum_congr rfl fun w _ => Finset.sum_congr rfl fun z _ => by
                simp only [star_mul', Matrix.conjTranspose_apply]; ring
      rw [hstep1]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
      simp only [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
    rw [hinner]
  have hint_lhs : Integrable (fun U : Circuit p d =>
      ‖hsInner (permOp (Basis p) π) (R_op e.toString
        (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
          (tensorPow 4 (subCircuitOp par0 d U))ᴴ))‖) (circuitLaw p d : Measure (Circuit p d)) := by
    have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par0 d)
    have hM := ((hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul
      hT.matrix_conjTranspose)
    have hR : Continuous (fun U : Circuit p d => R_op e.toString
        (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ * (tensorPow 4 (subCircuitOp par0 d U))ᴴ)) :=
      (continuous_const.matrix_mul hM).matrix_mul continuous_const
    have hC : Continuous (fun U : Circuit p d =>
        ‖hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
            (tensorPow 4 (subCircuitOp par0 d U))ᴴ))‖) :=
      (continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        continuous_const.mul ((continuous_apply x).comp ((continuous_apply y).comp hR))).norm
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hint_rhs : Integrable (fun U : Circuit p d =>
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (ψ₀ x) * ((subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) x y * ψ₁ y‖ ^ 2)
      (circuitLaw p d : Measure (Circuit p d)) := by
    have hM : Continuous (fun U : Circuit p d =>
        (subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) :=
      ((continuous_subCircuitOp par0 d).matrix_conjTranspose.matrix_mul continuous_const).matrix_mul
        (continuous_subCircuitOp par0 d)
    have hC : Continuous (fun U : Circuit p d =>
        ‖∑ x : Basis p, ∑ y : Basis p, star (ψ₀ x) *
          ((subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) x y * ψ₁ y‖ ^ 2) :=
      ((continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        (continuous_const.mul ((continuous_apply y).comp ((continuous_apply x).comp hM))).mul continuous_const).norm).pow 2
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  calc ‖∫ U : Circuit p d,
          hsInner (permOp (Basis p) π) (R_op e.toString
            (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
              (tensorPow 4 (subCircuitOp par0 d U))ᴴ))
          ∂(circuitLaw p d : Measure (Circuit p d))‖
      ≤ ∫ U : Circuit p d,
          ‖hsInner (permOp (Basis p) π) (R_op e.toString
            (tensorPow 4 (subCircuitOp par0 d U) * pureState4 ψ₀ ψ₁ *
              (tensorPow 4 (subCircuitOp par0 d U))ᴴ))‖
          ∂(circuitLaw p d : Measure (Circuit p d)) := norm_integral_le_integral_norm _
    _ ≤ ∫ U : Circuit p d,
          ‖∑ x : Basis p, ∑ y : Basis p,
            star (ψ₀ x) * ((subCircuitOp par0 d U)ᴴ * pauliString e.toString * subCircuitOp par0 d U) x y * ψ₁ y‖ ^ 2
          ∂(circuitLaw p d : Measure (Circuit p d)) := integral_mono hint_lhs hint_rhs hpt
    _ ≤ (16 / 25 : ℝ) ^ d + 2 / (2 : ℝ) ^ siteCount p :=
        two_copy_overlap_bound_backward hp par0 d hd e.site e.label e.label_ne ψ₀ ψ₁ h0 h1

/-- **4-Copy Global Haar Overlap Bound (for `π ∉ H`)**:
For `1 ≤ p`, `¬ isEvenOddPerm π`, weight-1 Pauli `e`, and unit vectors `ψ₀, ψ₁`:
`‖hsInner (permOp (Basis p) π) (R_op e.toString (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁)))‖ ≤ 2 / 2^n`. -/
lemma norm_hsInner_permOp_R_op_twirl_le {p : ℕ} (_hp : 1 ≤ p)
    {π : Equiv.Perm (Fin 4)} (hnot : ¬ isEvenOddPerm π) (e : SinglePauli p)
    {ψ₀ ψ₁ : Basis p → ℂ} (h0 : ∑ x : Basis p, ‖ψ₀ x‖ ^ 2 = 1) (h1 : ∑ x : Basis p, ‖ψ₁ x‖ ^ 2 = 1) :
    ‖hsInner (permOp (Basis p) π) (R_op e.toString (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁)))‖ ≤
      2 / (2 : ℝ) ^ siteCount p := by
  have hint_eq : hsInner (permOp (Basis p) π) (R_op e.toString (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁))) =
      ∫ U : UnitaryGroup (Basis p),
        hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))
        ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    rw [R_op_self_adjoint, hsInner_twirl_forward]
    refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
    exact (R_op_self_adjoint e.toString (permOp (Basis p) π) _).symm
  rw [hint_eq]
  have hpt : ∀ U : UnitaryGroup (Basis p),
      ‖hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))‖ ≤
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y‖ ^ 2 := by
    intro U
    rw [tensorPow4_conj_pureState4, R_op_pureState4]
    have hφ0 := vecApply_norm_sq U.2 h0
    have hφ1 := vecApply_norm_sq (pauliString_mem_unitaryGroup e.toString) (vecApply_norm_sq U.2 h1)
    refine le_trans (norm_hsInner_permOp_pureState4_le hnot hφ0 hφ1) ?_
    have hinner : (∑ z : Basis p, star (vecApply U.val ψ₀ z) *
          vecApply (pauliString e.toString) (vecApply U.val ψ₁) z) =
        ∑ x : Basis p, ∑ y : Basis p,
          star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y := by
      dsimp only [vecApply]
      simp_rw [star_sum, Finset.sum_mul, Finset.mul_sum]
      have hstep1 : (∑ z : Basis p, ∑ x : Basis p, ∑ w : Basis p, ∑ y : Basis p,
            star (U.val z x * ψ₀ x) * (pauliString e.toString z w * (U.val w y * ψ₁ y))) =
          ∑ x : Basis p, ∑ y : Basis p, ∑ w : Basis p, ∑ z : Basis p,
            star (ψ₀ x) * (U.valᴴ x z * pauliString e.toString z w * U.val w y) * ψ₁ y := by
        calc _ = ∑ x : Basis p, ∑ z : Basis p, ∑ w : Basis p, ∑ y : Basis p,
                star (U.val z x * ψ₀ x) * (pauliString e.toString z w * (U.val w y * ψ₁ y)) := Finset.sum_comm
          _ = ∑ x : Basis p, ∑ w : Basis p, ∑ z : Basis p, ∑ y : Basis p,
                star (U.val z x * ψ₀ x) * (pauliString e.toString z w * (U.val w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_comm
          _ = ∑ x : Basis p, ∑ w : Basis p, ∑ y : Basis p, ∑ z : Basis p,
                star (U.val z x * ψ₀ x) * (pauliString e.toString z w * (U.val w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun w _ => Finset.sum_comm
          _ = ∑ x : Basis p, ∑ y : Basis p, ∑ w : Basis p, ∑ z : Basis p,
                star (U.val z x * ψ₀ x) * (pauliString e.toString z w * (U.val w y * ψ₁ y)) :=
              Finset.sum_congr rfl fun x _ => Finset.sum_comm
          _ = _ := Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ =>
              Finset.sum_congr rfl fun w _ => Finset.sum_congr rfl fun z _ => by
                simp only [star_mul', Matrix.conjTranspose_apply]; ring
      rw [hstep1]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
      simp only [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
    rw [hinner]
  have hint_lhs : Integrable (fun U : UnitaryGroup (Basis p) =>
      ‖hsInner (permOp (Basis p) π) (R_op e.toString
        (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))‖)
      (haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    have hT := (tensorPow_continuous 4).comp (continuous_subtype_val : Continuous fun U : UnitaryGroup (Basis p) => U.val)
    have hM := (hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul hT.matrix_conjTranspose
    have hR : Continuous (fun U : UnitaryGroup (Basis p) =>
        R_op e.toString (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ)) :=
      ((continuous_const : Continuous fun _ => pauliCopy13 e.toString).matrix_mul hM).matrix_mul continuous_const
    have hC : Continuous (fun U : UnitaryGroup (Basis p) =>
        ‖hsInner (permOp (Basis p) π) (R_op e.toString
          (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))‖) :=
      (continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        continuous_const.mul ((continuous_apply x).comp ((continuous_apply y).comp hR))).norm
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hint_rhs : Integrable (fun U : UnitaryGroup (Basis p) =>
      ‖∑ x : Basis p, ∑ y : Basis p,
        star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y‖ ^ 2)
      (haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    have hU : Continuous (fun U : UnitaryGroup (Basis p) => U.val) := continuous_subtype_val
    have hM : Continuous (fun U : UnitaryGroup (Basis p) => U.valᴴ * pauliString e.toString * U.val) :=
      (hU.matrix_conjTranspose.matrix_mul (continuous_const : Continuous fun _ => pauliString e.toString)).matrix_mul hU
    have hC : Continuous (fun U : UnitaryGroup (Basis p) =>
        ‖∑ x : Basis p, ∑ y : Basis p, star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y‖ ^ 2) :=
      ((continuous_finsetSum _ fun x _ => continuous_finsetSum _ fun y _ =>
        (continuous_const.mul ((continuous_apply y).comp ((continuous_apply x).comp hM))).mul continuous_const).norm).pow 2
    exact hC.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hglobal : (∫ U : UnitaryGroup (Basis p),
        ‖∑ x : Basis p, ∑ y : Basis p,
          star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y‖ ^ 2
        ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))) ≤ 2 / (2 : ℝ) ^ siteCount p := by
    have hcard : 2 ≤ Fintype.card (Basis p) := by
      have h1' : (Fintype.card (Basis p) : ℝ) = (2 : ℝ) ^ siteCount p := card_basis_eq_pow
      have h2' : (4 : ℝ) ≤ (2 : ℝ) ^ siteCount p := by
        have hs : 2 ≤ siteCount p := by simp [siteCount]
        calc (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
          _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) hs
      have : (4 : ℝ) ≤ (Fintype.card (Basis p) : ℝ) := by linarith
      exact_mod_cast (by linarith : (2 : ℝ) ≤ (Fintype.card (Basis p) : ℝ))
    have hne : e.toString ≠ 0 := fun h => e.label_ne (by simpa [SinglePauli.toString] using congrFun h e.site)
    have htr0 : Matrix.trace (pauliString e.toString) = 0 := by
      rw [pauliString_trace, ite_eq_right_iff.mpr fun h => absurd h hne]
    have h := haar_overlap_bound_global (α := Basis p) hcard
      (pauliString e.toString) (pauliString_conjTranspose e.toString)
      htr0 (pauliString_mul_self e.toString) ψ₀ ψ₁ h0 h1
    rw [card_basis_eq_pow] at h
    refine le_of_eq_of_le ?_ h
    refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
    dsimp only
    have hdot : (∑ x : Basis p, ∑ y : Basis p,
          star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y) =
        dotProduct (star ψ₀) ((U.valᴴ * pauliString e.toString * U.val).mulVec ψ₁) := by
      simp only [dotProduct, Matrix.mulVec, Finset.mul_sum, Pi.star_apply]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => by ring
    rw [hdot]
  calc ‖∫ U : UnitaryGroup (Basis p),
          hsInner (permOp (Basis p) π) (R_op e.toString
            (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))
          ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))‖
      ≤ ∫ U : UnitaryGroup (Basis p),
          ‖hsInner (permOp (Basis p) π) (R_op e.toString
            (tensorPow 4 U.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 U.val)ᴴ))‖
          ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := norm_integral_le_integral_norm _
    _ ≤ ∫ U : UnitaryGroup (Basis p),
          ‖∑ x : Basis p, ∑ y : Basis p,
            star (ψ₀ x) * (U.valᴴ * pauliString e.toString * U.val) x y * ψ₁ y‖ ^ 2
          ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := integral_mono hint_lhs hint_rhs hpt
    _ ≤ 2 / (2 : ℝ) ^ siteCount p := hglobal

/-- Every entry of a unitary matrix has norm at most `1`. -/
lemma entry_norm_le_one_of_unitary {α : Type*} [Fintype α] [DecidableEq α]
    {W : Matrix α α ℂ} (hW : W ∈ Matrix.unitaryGroup α ℂ) (u v : α) : ‖W u v‖ ≤ 1 := by
  have hunit : (W * Wᴴ) u u = 1 := by
    have h := Matrix.mem_unitaryGroup_iff.mp hW
    simpa [Matrix.star_eq_conjTranspose, Matrix.one_apply] using congrFun (congrFun h u) u
  have hre := congrArg Complex.re hunit
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Complex.re_sum, Complex.one_re] at hre
  have hsq : ‖W u v‖ ^ 2 ≤ 1 := by
    rw [← hre]
    have hterm : ∀ w : α, (W u w * star (W u w)).re = ‖W u w‖ ^ 2 := fun w => by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
    simp_rw [hterm]
    exact Finset.single_le_sum (f := fun w => ‖W u w‖ ^ 2) (fun w _ => sq_nonneg _) (Finset.mem_univ v)
  nlinarith [norm_nonneg (W u v)]

end DiagAndSplit

end

end NoisyBrickwork
end Mod_Sec5b1_DiagAndSplit

section Mod_Sec5b2_GoodOffdiag
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix

namespace NoisyBrickwork

noncomputable section

/-! ### Section 5B.2: Bottom-Up Telescoping and Good Off-Diagonal Second-Moment Bound -/

section GoodOffdiag

/-- Total circuit depth for initial block depth `d₀` followed by `(error, depth)` blocks (top block first). -/
def blocksDepth {p : ℕ} (d₀ : ℕ) : List (SinglePauli p × ℕ) → ℕ
  | [] => d₀
  | (_, d) :: rest => blocksDepth d₀ rest + d

lemma blocksDepth_eq_add {p : ℕ} (d₀ : ℕ) :
    ∀ blocks : List (SinglePauli p × ℕ), blocksDepth d₀ blocks = d₀ + blocksDepth 0 blocks
  | [] => by simp [blocksDepth]
  | (_, d) :: rest => by simp only [blocksDepth, blocksDepth_eq_add d₀ rest]; omega

lemma blocksDepth_append_singleton {p : ℕ} (d₀ : ℕ) (e₁ : SinglePauli p) (d₁ : ℕ) :
    ∀ rest : List (SinglePauli p × ℕ),
      blocksDepth d₀ (rest ++ [(e₁, d₁)]) = d₀ + blocksDepth d₁ rest
  | [] => by simp [blocksDepth]
  | (_, d) :: r => by simp only [List.cons_append, blocksDepth, blocksDepth_append_singleton d₀ e₁ d₁ r]; omega

/-- Canonical `ErrPath` associated to `(d₀, blocks)` (valid when `1 ≤ d₀` and every block has `1 ≤ d`). -/
def errPathOfBlocks {p : ℕ} (d₀ : ℕ) : (blocks : List (SinglePauli p × ℕ)) → ErrPath p (blocksDepth d₀ blocks)
  | [] => 0
  | (e, _d) :: rest => fun t =>
      if h : t.val < blocksDepth d₀ rest then
        if t.val + 1 = blocksDepth d₀ rest then e.toString
        else errPathOfBlocks d₀ rest ⟨t.val, h⟩
      else 0

lemma blocksDepth_pos {p : ℕ} {d₀ : ℕ} (hd₀ : 1 ≤ d₀) :
    ∀ blocks : List (SinglePauli p × ℕ), 1 ≤ blocksDepth d₀ blocks
  | [] => hd₀
  | (_, _) :: rest => by simp only [blocksDepth]; have := blocksDepth_pos hd₀ rest; omega

lemma errPathOfBlocks_last_zero {p : ℕ} {d₀ : ℕ} (hd₀ : 1 ≤ d₀) :
    ∀ (blocks : List (SinglePauli p × ℕ)), (∀ x ∈ blocks, 1 ≤ x.2) →
      errPathOfBlocks d₀ blocks ⟨blocksDepth d₀ blocks - 1, by have := blocksDepth_pos hd₀ blocks; omega⟩ = 0
  | [], _ => rfl
  | (e, d) :: rest, hall => by
      have hd1 : 1 ≤ d := hall (e, d) List.mem_cons_self
      have hnot : ¬ (blocksDepth d₀ ((e, d) :: rest) - 1) < blocksDepth d₀ rest := by
        simp only [blocksDepth]; omega
      simp only [errPathOfBlocks, hnot, ↓reduceDIte]

lemma pathUnitary_replace_last {p : ℕ} :
    ∀ {ℓ : ℕ} (hℓ : 1 ≤ ℓ) (U : Circuit p ℓ) (E E' : ErrPath p ℓ) (P : Site p → Fin 4),
      E ⟨ℓ - 1, by omega⟩ = 0 →
      E' ⟨ℓ - 1, by omega⟩ = P →
      (∀ t : Fin ℓ, t.val + 1 < ℓ → E' t = E t) →
      pathUnitary U E' = pauliString P * pathUnitary U E
  | 0, hℓ, _, _, _, _, _, _, _ => by omega
  | ℓ + 1, _, U, E, E', P, hE0, hE'P, hagree => by
      have hlast_eq : (⟨ℓ + 1 - 1, by omega⟩ : Fin (ℓ + 1)) = Fin.last ℓ := Fin.ext (by simp)
      rw [hlast_eq] at hE0 hE'P
      dsimp only [pathUnitary]
      rw [hE0, hE'P, show (0 : Site p → Fin 4) = fun _ => 0 from rfl, pauliString_zero, Matrix.one_mul]
      have hinit : (fun t : Fin ℓ => E' t.castSucc) = (fun t : Fin ℓ => E t.castSucc) := by
        funext t; exact hagree t.castSucc (by have := t.isLt; simp)
      rw [hinit, Matrix.mul_assoc]

lemma pathUnitary_errPathOfBlocks_cons {p : ℕ} {d₀ : ℕ} (hd₀ : 1 ≤ d₀)
    (e : SinglePauli p) (d : ℕ) (rest : List (SinglePauli p × ℕ)) (hrest : ∀ x ∈ rest, 1 ≤ x.2)
    (U : Circuit p (blocksDepth d₀ ((e, d) :: rest))) :
    pathUnitary U (errPathOfBlocks d₀ ((e, d) :: rest)) =
      subCircuitOp (blocksDepth d₀ rest) d (splitCircuitAdd U).2 *
      pauliString e.toString *
      pathUnitary (splitCircuitAdd U).1 (errPathOfBlocks d₀ rest) := by
  have hzero : ∀ t : Fin d, errPathOfBlocks d₀ ((e, d) :: rest) (Fin.natAdd (blocksDepth d₀ rest) t) = 0 := by
    intro t
    have hnot : ¬ (Fin.natAdd (blocksDepth d₀ rest) t).val < blocksDepth d₀ rest := by simp
    simp only [errPathOfBlocks, hnot, ↓reduceDIte]
  let U' : Circuit p (blocksDepth d₀ rest + d) := U
  let E' : ErrPath p (blocksDepth d₀ rest + d) := errPathOfBlocks d₀ ((e, d) :: rest)
  change pathUnitary U' E' = subCircuitOp (blocksDepth d₀ rest) d (splitCircuitAdd U').2 *
    pauliString e.toString * pathUnitary (splitCircuitAdd U').1 (errPathOfBlocks d₀ rest)
  rw [pathUnitary_splitAdd_zero_top d U' E' hzero]
  have hrep : pathUnitary (splitCircuitAdd U').1
      (fun t : Fin (blocksDepth d₀ rest) => E' (Fin.castAdd d t)) =
      pauliString e.toString * pathUnitary (splitCircuitAdd U').1 (errPathOfBlocks d₀ rest) := by
    refine pathUnitary_replace_last (blocksDepth_pos hd₀ rest) _ _ _ e.toString
      (errPathOfBlocks_last_zero hd₀ rest hrest) ?_ ?_
    · have hlt : (Fin.castAdd d (⟨blocksDepth d₀ rest - 1, by have := blocksDepth_pos hd₀ rest; omega⟩ :
          Fin (blocksDepth d₀ rest))).val < blocksDepth d₀ rest := by
        have := blocksDepth_pos hd₀ rest; simp; omega
      have heq : (Fin.castAdd d (⟨blocksDepth d₀ rest - 1, by have := blocksDepth_pos hd₀ rest; omega⟩ :
          Fin (blocksDepth d₀ rest))).val + 1 = blocksDepth d₀ rest := by
        have := blocksDepth_pos hd₀ rest; simp; omega
      dsimp only [E']; simp only [errPathOfBlocks, hlt, ↓reduceDIte, heq, ↓reduceIte]
    · intro t ht
      have hlt : (Fin.castAdd d t).val < blocksDepth d₀ rest := t.isLt
      have hne : (Fin.castAdd d t).val + 1 ≠ blocksDepth d₀ rest := by simp; omega
      dsimp only [E']; simp only [errPathOfBlocks, hlt, ↓reduceDIte, hne, ↓reduceIte]
      congr 1
  rw [hrep, Matrix.mul_assoc]

/-! ### 4-Copy Chain Superoperators and Bottom-Up Telescoping -/

def chainOp {p : ℕ} (par0 d₀ : ℕ) : List (SinglePauli p × ℕ) →
    Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ → Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ
  | [], X => brickworkTwirl 4 par0 d₀ X
  | (e, d) :: rest, X =>
      brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d (R_op e.toString (chainOp par0 d₀ rest X))

def deltaChainOp {p : ℕ} (par0 d₀ : ℕ) : List (SinglePauli p × ℕ) →
    Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ → Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ
  | [], X => brickworkTwirl 4 par0 d₀ X - twirl 4 (Basis p) X
  | (e, d) :: rest, X =>
      let Y := R_op e.toString (deltaChainOp par0 d₀ rest X)
      brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d Y - twirl 4 (Basis p) Y

def applyTop {p : ℕ} (par0 : ℕ) : List (SinglePauli p × ℕ) →
    Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ → Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ
  | [], X => X
  | (e, d) :: rest, X =>
      brickworkTwirl 4 (par0 + blocksDepth 0 rest) d (R_op e.toString (applyTop par0 rest X))

def midTerms {p : ℕ} (par0 d₀ : ℕ) : List (SinglePauli p × ℕ) →
    Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ → Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ
  | [], _ => 0
  | (e, d) :: rest, X =>
      brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d (R_op e.toString (midTerms par0 d₀ rest X)) +
      twirl 4 (Basis p) (R_op e.toString (deltaChainOp par0 d₀ rest X))

lemma applyTop_add {p : ℕ} (par0 : ℕ) :
    ∀ (top : List (SinglePauli p × ℕ)) (X Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      applyTop par0 top (X + Y) = applyTop par0 top X + applyTop par0 top Y
  | [], _, _ => rfl
  | (e, d) :: rest, X, Y => by
      dsimp only [applyTop]; rw [applyTop_add par0 rest X Y, R_op_add, brickworkTwirl_add]

lemma applyTop_smul {p : ℕ} (par0 : ℕ) :
    ∀ (top : List (SinglePauli p × ℕ)) (c : ℂ) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      applyTop par0 top (c • X) = c • applyTop par0 top X
  | [], _, _ => rfl
  | (e, d) :: rest, c, X => by
      dsimp only [applyTop]; rw [applyTop_smul par0 rest c X, R_op_smul, brickworkTwirl_smul]

lemma applyTop_zero {p : ℕ} (par0 : ℕ) (top : List (SinglePauli p × ℕ)) :
    applyTop par0 top (0 : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) = 0 := by
  have := applyTop_smul par0 top 0 (0 : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ)
  simpa using this

lemma applyTop_sum {p : ℕ} (par0 : ℕ) (top : List (SinglePauli p × ℕ)) {ι : Type*} [DecidableEq ι]
    (s : Finset ι) (f : ι → Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    applyTop par0 top (∑ i ∈ s, f i) = ∑ i ∈ s, applyTop par0 top (f i) := by
  induction s using Finset.induction_on with
  | empty => simpa using applyTop_zero par0 top
  | insert a s ha ih => rw [Finset.sum_insert ha, applyTop_add, ih, Finset.sum_insert ha]

lemma applyTop_append_singleton {p : ℕ} (par0 : ℕ) (e : SinglePauli p) (d : ℕ) :
    ∀ (top : List (SinglePauli p × ℕ)) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      applyTop par0 (top ++ [(e, d)]) X =
        applyTop (par0 + d) top (brickworkTwirl 4 par0 d (R_op e.toString X))
  | [], X => by simp [applyTop, blocksDepth]
  | (e', d') :: rest, X => by
      dsimp only [List.cons_append, applyTop]
      rw [applyTop_append_singleton par0 e d rest X, blocksDepth_append_singleton]
      have hpar : par0 + (0 + blocksDepth d rest) = par0 + d + blocksDepth 0 rest := by
        rw [blocksDepth_eq_add d rest]; omega
      rw [hpar]

/-- **Exact 3-Term Bottom-Up Telescoping Identity**:
`chainOp par0 d₀ blocks X = deltaChainOp par0 d₀ blocks X + applyTop (par0 + d₀) blocks (twirl 4 X) + midTerms par0 d₀ blocks X`. -/
theorem chainOp_telescope {p : ℕ} (par0 d₀ : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      chainOp par0 d₀ blocks X =
        deltaChainOp par0 d₀ blocks X +
        applyTop (par0 + d₀) blocks (twirl 4 (Basis p) X) +
        midTerms par0 d₀ blocks X
  | [], X => by
      simp only [chainOp, deltaChainOp, applyTop, midTerms, add_zero, sub_add_cancel]
  | (e, d) :: rest, X => by
      dsimp only [chainOp, deltaChainOp, applyTop, midTerms]
      rw [chainOp_telescope par0 d₀ rest X, R_op_add, R_op_add, brickworkTwirl_add, brickworkTwirl_add]
      have hpar : par0 + d₀ + blocksDepth 0 rest = par0 + blocksDepth d₀ rest := by
        rw [blocksDepth_eq_add d₀ rest]; omega
      rw [hpar]
      abel

/-! ### Term 0 Bound: Spectral-Gap Contraction of `deltaChainOp` -/

lemma norm_matToEucl_deltaChainOp_le {p : ℕ} (hp : 2 ≤ p) (par0 d₀ : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      ‖matToEucl (deltaChainOp par0 d₀ blocks X)‖ ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ ((blocksDepth d₀ blocks - (blocks.length + 1)) / 2) * ‖matToEucl X‖ := by
  have hsub_le : ∀ (Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      ‖matToEucl (Z - twirl 4 (Basis p) Z)‖ ≤ ‖matToEucl Z‖ := by
    intro Z
    have horth : inner ℂ (matToEucl (twirl 4 (Basis p) Z)) (matToEucl (Z - twirl 4 (Basis p) Z)) = 0 := by
      rw [inner_matToEucl, hsInner_sub_right, ← hsInner_twirl_self_adjoint, twirl_idem, sub_self]
    have hpyth : ‖matToEucl Z‖ ^ 2 =
        ‖matToEucl (twirl 4 (Basis p) Z)‖ ^ 2 + ‖matToEucl (Z - twirl 4 (Basis p) Z)‖ ^ 2 := by
      have hd : matToEucl Z = matToEucl (twirl 4 (Basis p) Z) + matToEucl (Z - twirl 4 (Basis p) Z) := by
        rw [← map_add, add_sub_cancel]
      rw [hd, norm_add_sq (𝕜 := ℂ), horth, map_zero, mul_zero, add_zero]
    nlinarith [norm_nonneg (matToEucl Z), norm_nonneg (matToEucl (Z - twirl 4 (Basis p) Z)),
      sq_nonneg ‖matToEucl (twirl 4 (Basis p) Z)‖]
  have hρ_le1 : Real.sqrt (48 / 49 : ℝ) ≤ 1 := by
    rw [Real.sqrt_le_one]; norm_num
  have hstep_sum : ∀ (blocks : List (SinglePauli p × ℕ)) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      ‖matToEucl (deltaChainOp par0 d₀ blocks X)‖ ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ (d₀ / 2 + (blocks.map fun x => x.2 / 2).sum) * ‖matToEucl X‖ := by
    intro blocks
    induction blocks with
    | nil =>
      intro X
      simp only [deltaChainOp, List.map_nil, List.sum_nil, add_zero]
      exact le_trans (brickwork_contraction_four hp par0 d₀ X)
        (mul_le_mul_of_nonneg_left (hsub_le X) (pow_nonneg (Real.sqrt_nonneg _) _))
    | cons ed rest ih =>
      rcases ed with ⟨e, d⟩
      intro X
      dsimp only [deltaChainOp]
      have h1 := brickwork_contraction_four hp (par0 + blocksDepth d₀ rest) d
        (R_op e.toString (deltaChainOp par0 d₀ rest X))
      have h2 := le_trans h1 (mul_le_mul_of_nonneg_left (hsub_le _) (pow_nonneg (Real.sqrt_nonneg _) _))
      rw [norm_matToEucl_R_op] at h2
      have h3 := le_trans h2 (mul_le_mul_of_nonneg_left (ih X) (pow_nonneg (Real.sqrt_nonneg _) _))
      rw [← mul_assoc, ← pow_add] at h3
      have hexp : d / 2 + (d₀ / 2 + (rest.map fun x => x.2 / 2).sum) =
          d₀ / 2 + (((e, d) :: rest).map fun x => x.2 / 2).sum := by
        simp only [List.map_cons, List.sum_cons]; omega
      rwa [hexp] at h3
  have hdiv_ge : ∀ blocks : List (SinglePauli p × ℕ),
      (blocksDepth d₀ blocks - (blocks.length + 1)) / 2 ≤ d₀ / 2 + (blocks.map fun x => x.2 / 2).sum := by
    intro blocks
    induction blocks with
    | nil => simp [blocksDepth]; omega
    | cons ed rest ih =>
      rcases ed with ⟨e, d⟩
      simp only [blocksDepth, List.length_cons, List.map_cons, List.sum_cons]
      omega
  intro blocks X
  refine le_trans (hstep_sum blocks X) ?_
  refine mul_le_mul_of_nonneg_right ?_ (norm_nonneg _)
  exact pow_le_pow_of_le_one (Real.sqrt_nonneg _) hρ_le1 (hdiv_ge blocks)

/-! ### Unitary Entry Bound Under `applyTop` -/

lemma applyTop_diag_norm_le_one {p : ℕ} :
    ∀ (par0 : ℕ) (top : List (SinglePauli p × ℕ)) (σ : Equiv.Perm (Fin 4)) (u : Fin 4 → Basis p),
      ‖applyTop par0 top (permOp (Basis p) σ) u u‖ ≤ 1 := by
  -- Stronger invariant: `∀ W ∈ unitaryGroup, ∀ u v, ‖(W * applyTop par0 top A * Wᴴ) u v‖ ≤ 1`!
  have hmain : ∀ (par0 : ℕ) (top : List (SinglePauli p × ℕ))
      (A : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      A ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ →
      ∀ (W : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
        W ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ →
        ∀ u v, ‖(W * applyTop par0 top A * Wᴴ) u v‖ ≤ 1 := by
    intro par0 top
    induction top with
    | nil =>
      intro A hA W hW u v
      dsimp only [applyTop]
      have hWh : Wᴴ ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ := by
        rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, Matrix.conjTranspose_conjTranspose]
        exact Matrix.mem_unitaryGroup_iff.mp hW
      exact entry_norm_le_one_of_unitary (mul_mem (mul_mem hW hA) hWh) u v
    | cons ed rest ih =>
      rcases ed with ⟨e, d⟩
      intro A hA W hW u v
      dsimp only [applyTop]
      let par := par0 + blocksDepth 0 rest
      let B := R_op e.toString (applyTop par0 rest A)
      have hconj_int : (W * brickworkTwirl 4 par d B * Wᴴ) u v =
          ∫ U : Circuit p d,
            (W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ) u v
            ∂(circuitLaw p d : Measure (Circuit p d)) := by
        have hint_mat : ∀ x y : Fin 4 → Basis p, Integrable (fun U : Circuit p d =>
            (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) x y)
            (circuitLaw p d : Measure (Circuit p d)) := by
          intro x y
          have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par d)
          exact ((continuous_apply y).comp ((continuous_apply x).comp
            ((hT.matrix_mul (continuous_const : Continuous fun _ => B)).matrix_mul hT.matrix_conjTranspose))).integrable_of_hasCompactSupport
              (HasCompactSupport.of_compactSpace _)
        have hexp : ∀ X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
            (W * X * Wᴴ) u v = ∑ y, ∑ x, (W u x * Wᴴ y v) * X x y := fun X => by
          simp only [Matrix.mul_apply, Finset.sum_mul]
          refine Finset.sum_congr rfl fun y _ => Finset.sum_congr rfl fun x _ => by ring
        rw [hexp]
        simp_rw [hexp]
        rw [integral_finsetSum _ fun y _ => integrable_finsetSum _ fun x _ => (hint_mat x y).const_mul _]
        refine Finset.sum_congr rfl fun y _ => ?_
        rw [integral_finsetSum _ fun x _ => (hint_mat x y).const_mul _]
        refine Finset.sum_congr rfl fun x _ => ?_
        rw [integral_const_mul, brickworkTwirl_eq_integral_forward 4 par d B x y]
      rw [hconj_int]
      have hpt : ∀ U : Circuit p d,
          ‖(W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ) u v‖ ≤ 1 := by
        intro U
        let W' := W * tensorPow 4 (subCircuitOp par d U) * pauliCopy13 e.toString
        have hten_mem : tensorPow 4 (subCircuitOp par d U) ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ := by
          rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, tensorPow_conjTranspose, ← tensorPow_mul]
          have hsub := Matrix.mem_unitaryGroup_iff'.mp (subCircuitOp_mem_unitaryGroup par d U)
          simpa [Matrix.star_eq_conjTranspose, tensorPow_one] using congrArg (tensorPow 4) hsub
        have hW' : W' ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ :=
          mul_mem (mul_mem hW hten_mem) (pauliCopy13_mem_unitaryGroup e.toString)
        have hEq : W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ =
            W' * applyTop par0 rest A * W'ᴴ := by
          dsimp only [W', B, R_op]
          rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, pauliCopy13_conjTranspose]
          simp only [Matrix.mul_assoc]
        rw [hEq]
        exact ih A hA W' hW' u v
      have hint_norm : Integrable (fun U : Circuit p d =>
          ‖(W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ) u v‖)
          (circuitLaw p d : Measure (Circuit p d)) := by
        have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par d)
        have hM := (hT.matrix_mul (continuous_const : Continuous fun _ => B)).matrix_mul hT.matrix_conjTranspose
        have hC := (((continuous_const : Continuous fun _ => W).matrix_mul hM).matrix_mul
          (continuous_const : Continuous fun _ => Wᴴ))
        exact (((continuous_apply v).comp ((continuous_apply u).comp hC)).norm).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      calc ‖∫ U : Circuit p d,
              (W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ) u v
              ∂(circuitLaw p d : Measure (Circuit p d))‖
          ≤ ∫ U : Circuit p d,
              ‖(W * (tensorPow 4 (subCircuitOp par d U) * B * (tensorPow 4 (subCircuitOp par d U))ᴴ) * Wᴴ) u v‖
              ∂(circuitLaw p d : Measure (Circuit p d)) := norm_integral_le_integral_norm _
        _ ≤ ∫ _U : Circuit p d, (1 : ℝ) ∂(circuitLaw p d : Measure (Circuit p d)) :=
            integral_mono hint_norm (integrable_const 1) hpt
        _ = 1 := by rw [integral_const, probReal_univ, one_smul]
  intro par0 top σ u
  have hperm_mem : permOp (Basis p) σ ∈ Matrix.unitaryGroup (Fin 4 → Basis p) ℂ := by
    rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, permOp_conjTranspose, permOp_mul,
      inv_mul_cancel, permOp_one]
  have h1 := hmain par0 top (permOp (Basis p) σ) hperm_mem 1 (one_mem _) u u
  simpa using h1

lemma trace_M_top_applyTop_permOp_le {p : ℕ} (par0 : ℕ) (top : List (SinglePauli p × ℕ))
    (σ : Equiv.Perm (Fin 4)) :
    ‖Matrix.trace (M_top_c (p := p) 0 * applyTop par0 top (permOp (Basis p) σ))‖ ≤
      4 * ((2 : ℝ) ^ siteCount p) ^ 4 := by
  have htr : Matrix.trace (M_top_c (p := p) 0 * applyTop par0 top (permOp (Basis p) σ)) =
      ∑ u : Fin 4 → Basis p, M_top_c 0 u u * applyTop par0 top (permOp (Basis p) σ) u u := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun u _ => ?_
    rw [Finset.sum_eq_single u]
    · intro v _ hv; simp [M_top_c, hv.symm]
    · intro h; exact absurd (Finset.mem_univ u) h
  rw [htr]
  calc ‖∑ u : Fin 4 → Basis p, M_top_c 0 u u * applyTop par0 top (permOp (Basis p) σ) u u‖
      ≤ ∑ u : Fin 4 → Basis p, ‖M_top_c 0 u u * applyTop par0 top (permOp (Basis p) σ) u u‖ :=
        norm_sum_le _ _
    _ ≤ ∑ u : Fin 4 → Basis p, ‖M_top_c (p := p) 0 u u‖ := by
        refine Finset.sum_le_sum fun u _ => ?_
        rw [norm_mul]
        calc ‖M_top_c (p := p) 0 u u‖ * ‖applyTop par0 top (permOp (Basis p) σ) u u‖
            ≤ ‖M_top_c (p := p) 0 u u‖ * 1 :=
              mul_le_mul_of_nonneg_left (applyTop_diag_norm_le_one par0 top σ u) (norm_nonneg _)
          _ = ‖M_top_c (p := p) 0 u u‖ := mul_one _
    _ ≤ 4 * ((2 : ℝ) ^ siteCount p) ^ 4 := l1_M_top_zero_le

/-! ### Intermediate Terms (`midTerms`) Bound via `gram4_diag_dom` + 2-Copy Lemma A -/

/-- Any `ℂ`-linear functional on finite matrices commutes with Bochner integration. -/
lemma matrix_lin_integral {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω)
    {I : Type*} [Fintype I] [DecidableEq I]
    (L : Matrix I I ℂ →ₗ[ℂ] ℂ)
    (F : Ω → Matrix I I ℂ) (hF : ∀ a b : I, Integrable (fun ω => F ω a b) μ) :
    L (Matrix.of fun a b => ∫ ω, F ω a b ∂μ) = ∫ ω, L (F ω) ∂μ := by
  have hdecomp : ∀ M : Matrix I I ℂ,
      L M = ∑ a : I, ∑ b : I, M a b * L (Matrix.single a b (1 : ℂ)) := by
    intro M
    have hM : M = ∑ a : I, ∑ b : I, M a b • Matrix.single a b (1 : ℂ) := by
      ext x y
      simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.single]
      rw [Finset.sum_eq_single x]
      · rw [Finset.sum_eq_single y]
        · simp
        · intro b _ hb; simp [hb]
        · intro h; exact absurd (Finset.mem_univ y) h
      · intro a _ ha; exact Finset.sum_eq_zero fun b _ => by simp [ha]
      · intro h; exact absurd (Finset.mem_univ x) h
    conv_lhs => rw [hM]
    rw [map_sum]; refine Finset.sum_congr rfl fun a _ => ?_
    rw [map_sum]; refine Finset.sum_congr rfl fun b _ => ?_
    rw [map_smul, smul_eq_mul]
  rw [hdecomp]
  rw [integral_congr_ae (Filter.Eventually.of_forall fun ω => hdecomp (F ω))]
  rw [integral_finsetSum _ fun a _ => integrable_finsetSum _ fun b _ => (hF a b).mul_const _]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [integral_finsetSum _ fun b _ => (hF a b).mul_const _]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [integral_mul_const]; rfl

lemma deltaChainOp_add {p : ℕ} (par0 d₀ : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (X Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      deltaChainOp par0 d₀ blocks (X + Y) = deltaChainOp par0 d₀ blocks X + deltaChainOp par0 d₀ blocks Y
  | [], X, Y => by simp only [deltaChainOp, brickworkTwirl_add, twirl_add]; abel
  | (e, d) :: rest, X, Y => by
      dsimp only [deltaChainOp]
      rw [deltaChainOp_add par0 d₀ rest X Y, R_op_add, brickworkTwirl_add, twirl_add]; abel

lemma deltaChainOp_smul {p : ℕ} (par0 d₀ : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (c : ℂ) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      deltaChainOp par0 d₀ blocks (c • X) = c • deltaChainOp par0 d₀ blocks X
  | [], c, X => by simp only [deltaChainOp, brickworkTwirl_smul, twirl_smul, smul_sub]
  | (e, d) :: rest, c, X => by
      dsimp only [deltaChainOp]
      rw [deltaChainOp_smul par0 d₀ rest c X, R_op_smul, brickworkTwirl_smul, twirl_smul, smul_sub]

lemma deltaChainOp_sub {p : ℕ} (par0 d₀ : ℕ) (blocks : List (SinglePauli p × ℕ))
    (X Y : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    deltaChainOp par0 d₀ blocks (X - Y) = deltaChainOp par0 d₀ blocks X - deltaChainOp par0 d₀ blocks Y := by
  have h1 : X - Y = X + (-1 : ℂ) • Y := by simp [sub_eq_add_neg]
  rw [h1, deltaChainOp_add, deltaChainOp_smul]; simp [sub_eq_add_neg]

lemma deltaChainOp_append_singleton {p : ℕ} (par0 d₀ : ℕ) (e₁ : SinglePauli p) (d₁ : ℕ) :
    ∀ (rest : List (SinglePauli p × ℕ)) (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      deltaChainOp par0 d₀ (rest ++ [(e₁, d₁)]) X =
        deltaChainOp (par0 + d₀) d₁ rest
          (R_op e₁.toString (brickworkTwirl 4 par0 d₀ X - twirl 4 (Basis p) X))
  | [], X => by simp [deltaChainOp, blocksDepth]
  | (e, d) :: r, X => by
      dsimp only [List.cons_append, deltaChainOp]
      rw [deltaChainOp_append_singleton par0 d₀ e₁ d₁ r X, blocksDepth_append_singleton]
      have hpar : par0 + (d₀ + blocksDepth d₁ r) = par0 + d₀ + blocksDepth d₁ r := by omega
      rw [hpar]

/-- For `π ∈ H`, `hsInner (permOp π) (R_op e.toString (deltaChainOp par0 d₀ rest X)) = 0`! -/
lemma hsInner_permOp_R_op_deltaChainOp_evenOdd {p : ℕ} (par0 d₀ : ℕ)
    (rest : List (SinglePauli p × ℕ)) (e : SinglePauli p)
    {π : Equiv.Perm (Fin 4)} (hπ : isEvenOddPerm π)
    (X : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ) :
    hsInner (permOp (Basis p) π) (R_op e.toString (deltaChainOp par0 d₀ rest X)) = 0 := by
  rw [R_op_self_adjoint, R_op_permOp_of_evenOdd _ hπ]
  have hzero : ∀ (par d : ℕ) (Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ),
      hsInner (permOp (Basis p) π) (brickworkTwirl 4 par d Z - twirl 4 (Basis p) Z) = 0 := by
    intro par d Z
    rw [hsInner_sub_right, ← hsInner_twirl_self_adjoint, twirl_permOp]
    have hbw_self : hsInner (permOp (Basis p) π) (brickworkTwirl 4 par d Z) =
        hsInner (permOp (Basis p) π) Z := by
      induction d with
      | zero => rfl
      | succ d ih =>
        dsimp only [brickworkTwirl]
        have hproj := layerTwirlOp_isOrthoProj 4 (p := p) (par + d)
        have hsymm := hproj.symm (matToEucl (permOp (Basis p) π)) (matToEucl (brickworkTwirl 4 par d Z))
        change inner ℂ (matToEucl (layerTwirl 4 (par + d) (permOp (Basis p) π))) _ =
          inner ℂ (matToEucl (permOp (Basis p) π)) (matToEucl (layerTwirl 4 (par + d) (brickworkTwirl 4 par d Z))) at hsymm
        have hfix : layerTwirl 4 (par + d) (permOp (Basis p) π) = permOp (Basis p) π := by
          have := layerTwirl_twirl 4 (par + d) (permOp (Basis p) π); rwa [twirl_permOp] at this
        rw [hfix, inner_matToEucl, inner_matToEucl] at hsymm
        rw [← hsymm, ih]
    rw [hbw_self, sub_self]
  cases rest with
  | nil => exact hzero par0 d₀ X
  | cons ed r => exact hzero (par0 + blocksDepth d₀ r) ed.2 _

/-- For `π ∉ H`, `‖hsInner (permOp π) (R_op e.toString (deltaChainOp par0 d₀ rest (pureState4 ψ₀ ψ₁)))‖
≤ 2 ^ rest.length * ((16/25)^d_sep + 4 / 2^n)`. -/
lemma norm_hsInner_permOp_R_op_deltaChainOp_le {p : ℕ} (hp : 1 ≤ p) {d_sep : ℕ} (hdsep : 1 ≤ d_sep)
    (e : SinglePauli p) {π : Equiv.Perm (Fin 4)} (hnot : ¬ isEvenOddPerm π) :
    ∀ (rest : List (SinglePauli p × ℕ)) (par0 d₀ : ℕ),
      d_sep ≤ d₀ → (∀ x ∈ rest, d_sep ≤ x.2) →
      ∀ (ψ₀ ψ₁ : Basis p → ℂ),
        (∑ x : Basis p, ‖ψ₀ x‖ ^ 2 = 1) → (∑ x : Basis p, ‖ψ₁ x‖ ^ 2 = 1) →
        ‖hsInner (permOp (Basis p) π) (R_op e.toString (deltaChainOp par0 d₀ rest (pureState4 ψ₀ ψ₁)))‖ ≤
          (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) := by
  intro rest
  induction rest using List.reverseRecOn with
  | nil =>
    intro par0 d₀ hd₀ _ ψ₀ ψ₁ h0 h1
    simp only [deltaChainOp, List.length_nil, pow_zero, one_mul, R_op_sub, hsInner_sub_right]
    have hbw := norm_hsInner_permOp_R_op_brickwork_le hp par0 d₀ (le_trans hdsep hd₀) hnot e h0 h1
    have htw := norm_hsInner_permOp_R_op_twirl_le hp hnot e h0 h1
    have hpow : (16 / 25 : ℝ) ^ d₀ ≤ (16 / 25 : ℝ) ^ d_sep :=
      pow_le_pow_of_le_one (by norm_num) (by norm_num) hd₀
    calc ‖hsInner (permOp (Basis p) π) (R_op e.toString (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁))) -
            hsInner (permOp (Basis p) π) (R_op e.toString (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁)))‖
        ≤ ‖hsInner (permOp (Basis p) π) (R_op e.toString (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁)))‖ +
          ‖hsInner (permOp (Basis p) π) (R_op e.toString (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁)))‖ :=
          norm_sub_le _ _
      _ ≤ ((16 / 25 : ℝ) ^ d₀ + 2 / (2 : ℝ) ^ siteCount p) + 2 / (2 : ℝ) ^ siteCount p :=
          add_le_add hbw htw
      _ ≤ (16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p := by
          have h24 : (2 : ℝ) / (2 : ℝ) ^ siteCount p + 2 / (2 : ℝ) ^ siteCount p = 4 / (2 : ℝ) ^ siteCount p := by ring
          linarith
  | append_singleton r ed₁ ih =>
    rcases ed₁ with ⟨e₁, d₁⟩
    intro par0 d₀ hd₀ hall ψ₀ ψ₁ h0 h1
    have hd₁ : d_sep ≤ d₁ := hall (e₁, d₁) (by simp)
    have hr : ∀ x ∈ r, d_sep ≤ x.2 := fun x hx => hall x (by simp [hx])
    rw [deltaChainOp_append_singleton, R_op_sub, deltaChainOp_sub, R_op_sub, hsInner_sub_right]
    -- Build the linear functional `Φ(Z) = hsInner (permOp π) (R_op e (deltaChainOp (par0 + d₀) d₁ r (R_op e₁ Z)))`
    let Φ : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ →ₗ[ℂ] ℂ :=
      { toFun := fun Z => hsInner (permOp (Basis p) π)
            (R_op e.toString (deltaChainOp (par0 + d₀) d₁ r (R_op e₁.toString Z)))
        map_add' := fun X Y => by simp only [R_op_add, deltaChainOp_add, hsInner_add_right]
        map_smul' := fun c X => by simp only [R_op_smul, deltaChainOp_smul, hsInner_smul_right, RingHom.id_apply, smul_eq_mul] }
    have hΦ_cont : Continuous Φ := by
      -- Every linear map on finite matrices is a finite sum of coordinate functionals!
      have hform : (Φ : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ → ℂ) =
          fun M => ∑ a : Fin 4 → Basis p, ∑ b : Fin 4 → Basis p, M a b * Φ (Matrix.single a b 1) := by
        funext M
        have hM : M = ∑ a, ∑ b, M a b • Matrix.single a b (1 : ℂ) := by
          ext x y; simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.single]
          rw [Finset.sum_eq_single x]
          · rw [Finset.sum_eq_single y]; · simp
            · intro b _ hb; simp [hb]
            · intro h; exact absurd (Finset.mem_univ y) h
          · intro a _ ha; exact Finset.sum_eq_zero fun b _ => by simp [ha]
          · intro h; exact absurd (Finset.mem_univ x) h
        conv_lhs => rw [hM]
        rw [map_sum]; refine Finset.sum_congr rfl fun a _ => ?_
        rw [map_sum]; refine Finset.sum_congr rfl fun b _ => ?_
        rw [map_smul, smul_eq_mul]
      rw [hform]
      exact continuous_finsetSum _ fun a _ => continuous_finsetSum _ fun b _ =>
        (((continuous_apply b).comp (continuous_apply a) :
          Continuous fun M : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ => M a b).mul continuous_const)
    let B : ℝ := (2 : ℝ) ^ r.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p)
    have hΦ_unit : ∀ (W : RegisterMatrix p), W ∈ Matrix.unitaryGroup (Basis p) ℂ →
        ‖Φ (tensorPow 4 W * pureState4 ψ₀ ψ₁ * (tensorPow 4 W)ᴴ)‖ ≤ B := by
      intro W hW
      dsimp only [Φ, LinearMap.coe_mk, AddHom.coe_mk]
      rw [tensorPow4_conj_pureState4, R_op_pureState4]
      exact ih (par0 + d₀) d₁ hd₁ hr (vecApply W ψ₀) (vecApply (pauliString e₁.toString) (vecApply W ψ₁))
        (vecApply_norm_sq hW h0) (vecApply_norm_sq (pauliString_mem_unitaryGroup e₁.toString) (vecApply_norm_sq hW h1))
    -- Term A: `brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁)`
    have hA : ‖Φ (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁))‖ ≤ B := by
      have heq_bw : brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁) =
          Matrix.of fun a b => ∫ U : Circuit p d₀,
            (tensorPow 4 (subCircuitOp par0 d₀ U) * pureState4 ψ₀ ψ₁ *
              (tensorPow 4 (subCircuitOp par0 d₀ U))ᴴ) a b
            ∂(circuitLaw p d₀ : Measure (Circuit p d₀)) := by
        ext a b; exact brickworkTwirl_eq_integral_forward 4 par0 d₀ (pureState4 ψ₀ ψ₁) a b
      have hint_F : ∀ a b : Fin 4 → Basis p, Integrable (fun U : Circuit p d₀ =>
          (tensorPow 4 (subCircuitOp par0 d₀ U) * pureState4 ψ₀ ψ₁ *
            (tensorPow 4 (subCircuitOp par0 d₀ U))ᴴ) a b)
          (circuitLaw p d₀ : Measure (Circuit p d₀)) := by
        intro a b
        have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par0 d₀)
        exact ((continuous_apply b).comp ((continuous_apply a).comp
          ((hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul
            hT.matrix_conjTranspose))).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      rw [heq_bw, matrix_lin_integral _ Φ _ hint_F]
      have hint_n : Integrable (fun U : Circuit p d₀ =>
          ‖Φ (tensorPow 4 (subCircuitOp par0 d₀ U) * pureState4 ψ₀ ψ₁ *
            (tensorPow 4 (subCircuitOp par0 d₀ U))ᴴ)‖)
          (circuitLaw p d₀ : Measure (Circuit p d₀)) := by
        have hT := (tensorPow_continuous 4).comp (continuous_subCircuitOp (p := p) par0 d₀)
        have hM := (hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul hT.matrix_conjTranspose
        exact (hΦ_cont.comp hM).norm.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      calc ‖∫ U : Circuit p d₀, Φ (tensorPow 4 (subCircuitOp par0 d₀ U) * pureState4 ψ₀ ψ₁ *
              (tensorPow 4 (subCircuitOp par0 d₀ U))ᴴ) ∂(circuitLaw p d₀ : Measure (Circuit p d₀))‖
          ≤ ∫ U : Circuit p d₀, ‖Φ (tensorPow 4 (subCircuitOp par0 d₀ U) * pureState4 ψ₀ ψ₁ *
              (tensorPow 4 (subCircuitOp par0 d₀ U))ᴴ)‖ ∂(circuitLaw p d₀ : Measure (Circuit p d₀)) :=
            norm_integral_le_integral_norm _
        _ ≤ ∫ _U : Circuit p d₀, B ∂(circuitLaw p d₀ : Measure (Circuit p d₀)) :=
            integral_mono hint_n (integrable_const B) fun U => hΦ_unit _ (subCircuitOp_mem_unitaryGroup par0 d₀ U)
        _ = B := by rw [integral_const, probReal_univ, one_smul]
    -- Term B: `twirl 4 (Basis p) (pureState4 ψ₀ ψ₁)`
    have hB : ‖Φ (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁))‖ ≤ B := by
      have heq_tw : twirl 4 (Basis p) (pureState4 ψ₀ ψ₁) =
          Matrix.of fun a b => ∫ V : UnitaryGroup (Basis p),
            (tensorPow 4 V.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 V.val)ᴴ) a b
            ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
        ext a b; exact twirl_eq_integral_forward 4 (pureState4 ψ₀ ψ₁) a b
      have hint_F : ∀ a b : Fin 4 → Basis p, Integrable (fun V : UnitaryGroup (Basis p) =>
          (tensorPow 4 V.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 V.val)ᴴ) a b)
          (haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
        intro a b
        have hT := (tensorPow_continuous 4).comp (continuous_subtype_val : Continuous fun V : UnitaryGroup (Basis p) => V.val)
        exact ((continuous_apply b).comp ((continuous_apply a).comp
          ((hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul
            hT.matrix_conjTranspose))).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      rw [heq_tw, matrix_lin_integral _ Φ _ hint_F]
      have hint_n : Integrable (fun V : UnitaryGroup (Basis p) =>
          ‖Φ (tensorPow 4 V.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 V.val)ᴴ)‖)
          (haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
        have hT := (tensorPow_continuous 4).comp (continuous_subtype_val : Continuous fun V : UnitaryGroup (Basis p) => V.val)
        have hM := (hT.matrix_mul (continuous_const : Continuous fun _ => pureState4 ψ₀ ψ₁)).matrix_mul hT.matrix_conjTranspose
        exact (hΦ_cont.comp hM).norm.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      calc ‖∫ V : UnitaryGroup (Basis p), Φ (tensorPow 4 V.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 V.val)ᴴ)
              ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))‖
          ≤ ∫ V : UnitaryGroup (Basis p), ‖Φ (tensorPow 4 V.val * pureState4 ψ₀ ψ₁ * (tensorPow 4 V.val)ᴴ)‖
              ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) :=
            norm_integral_le_integral_norm _
        _ ≤ ∫ _V : UnitaryGroup (Basis p), B ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) :=
            integral_mono hint_n (integrable_const B) fun V => hΦ_unit V.val V.2
        _ = B := by rw [integral_const, probReal_univ, one_smul]
    have hlen : (r ++ [(e₁, d₁)]).length = r.length + 1 := by simp
    rw [hlen, pow_succ', mul_assoc]
    change ‖Φ (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁)) - Φ (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁))‖ ≤ 2 * B
    calc ‖Φ (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁)) - Φ (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁))‖
        ≤ ‖Φ (brickworkTwirl 4 par0 d₀ (pureState4 ψ₀ ψ₁))‖ + ‖Φ (twirl 4 (Basis p) (pureState4 ψ₀ ψ₁))‖ :=
          norm_sub_le _ _
      _ ≤ B + B := add_le_add hA hB
      _ = 2 * B := by ring

/-- **Single Intermediate Term Bound (via `gram4_diag_dom`)**:
For `2 ≤ p` (`D ≥ 64 ≥ 46`), `1 ≤ d_sep`, any `top`, `rest`, `e`:
`‖Tr(M_top_c 0 * applyTop par_top top (twirl 4 (R_op e (deltaChainOp par0 d₀ rest X₀))))‖ ≤ 192 * 2^rest.length * ((16/25)^d_sep + 4/D)`. -/
lemma norm_trace_single_midTerm_le {p : ℕ} (hp : 2 ≤ p) {d_sep : ℕ} (hdsep : 1 ≤ d_sep)
    (par0 d₀ par_top : ℕ) (hd₀ : d_sep ≤ d₀)
    (top rest : List (SinglePauli p × ℕ)) (hrest : ∀ x ∈ rest, d_sep ≤ x.2) (e : SinglePauli p) :
    ‖Matrix.trace (M_top_c (p := p) 0 * applyTop par_top top
        (twirl 4 (Basis p) (R_op e.toString (deltaChainOp par0 d₀ rest (tensorPow 4 (initialState p))))))‖ ≤
      192 * (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hp1 : 1 ≤ p := by omega
  have hD_ge46 : 46 ≤ D := by
    have hs : 6 ≤ siteCount p := by simp [siteCount]; omega
    calc (46 : ℝ) ≤ (2 : ℝ) ^ 6 := by norm_num
      _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) hs
  have hDpos : 0 < D := by linarith
  let W := R_op e.toString (deltaChainOp par0 d₀ rest (tensorPow 4 (initialState p)))
  -- Express `twirl 4 (Basis p) W = ∑ σ, α σ • permOp (Basis p) σ` via Schur-Weyl!
  have hmem := twirl_mem_span_permOp (α := Basis p) 4 W
  rw [Submodule.mem_span_range_iff_exists_fun] at hmem
  obtain ⟨α, hα⟩ := hmem
  -- Form the `24 × 24` Gram system `∑ σ, D^{cycleCount4 (π⁻¹ * σ)} * α σ = b π`
  let b : Equiv.Perm (Fin 4) → ℂ := fun π => hsInner (permOp (Basis p) π) W
  have hgram : ∀ π : Equiv.Perm (Fin 4),
      ∑ σ : Equiv.Perm (Fin 4), ((D : ℂ) ^ cycleCount4 (π⁻¹ * σ)) * α σ = b π := by
    intro π
    dsimp only [b]
    rw [← hsInner_permOp_twirl π W, ← hα, hsInner_sum_right]
    refine Finset.sum_congr rfl fun σ _ => ?_
    rw [hsInner_smul_right, hsInner_permOp_four]
    have hcardC : (Fintype.card (Basis p) : ℂ) = (D : ℂ) := by
      rw [← Complex.ofReal_natCast, card_basis_eq_pow]
    rw [hcardC]; ring
  have hα_bound := gram4_diag_dom hD_ge46 cycleCount4 cycleCount4_one
    (fun τ hτ => cycleCount4_le_three_of_ne_one hτ) α b hgram
  -- Bound `sup_π ‖b π‖ ≤ 2 ^ rest.length * ((16/25)^d_sep + 4 / D)`
  let B : ℝ := (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / D)
  have hB_nn : 0 ≤ B := by positivity
  have hb_le : ∀ π : Equiv.Perm (Fin 4), ‖b π‖ ≤ B := by
    intro π
    by_cases hπ : isEvenOddPerm π
    · have hz : b π = 0 := hsInner_permOp_R_op_deltaChainOp_evenOdd par0 d₀ rest e hπ _
      rw [hz, norm_zero]; exact hB_nn
    · dsimp only [b, W]
      rw [← pureState4_initialState]
      let e0 : Basis p → ℂ := fun x => if x = fun _ => 0 then 1 else 0
      have he0 : ∑ x : Basis p, ‖e0 x‖ ^ 2 = 1 := by
        dsimp only [e0]; rw [Finset.sum_eq_single (fun _ => 0)] <;> simp
      exact norm_hsInner_permOp_R_op_deltaChainOp_le hp1 hdsep e hπ rest par0 d₀ hd₀ hrest e0 e0 he0 he0
  have hsup_le : Finset.univ.sup' Finset.univ_nonempty (fun σ => ‖b σ‖) ≤ B :=
    Finset.sup'_le _ _ fun σ _ => hb_le σ
  -- Expand `applyTop par_top top (twirl 4 (Basis p) W)` in the `permOp` basis and take trace with `M_top_c 0`!
  rw [show (192 : ℝ) * (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) = 192 * B by
    dsimp only [B, D]; ring]
  change ‖Matrix.trace (M_top_c (p := p) 0 * applyTop par_top top (twirl 4 (Basis p) W))‖ ≤ 192 * B
  rw [← hα, applyTop_sum, Matrix.mul_sum, Matrix.trace_sum]
  calc ‖∑ σ : Equiv.Perm (Fin 4), Matrix.trace (M_top_c (p := p) 0 * applyTop par_top top (α σ • permOp (Basis p) σ))‖
      ≤ ∑ σ : Equiv.Perm (Fin 4),
          ‖Matrix.trace (M_top_c (p := p) 0 * applyTop par_top top (α σ • permOp (Basis p) σ))‖ :=
        norm_sum_le _ _
    _ ≤ ∑ _σ : Equiv.Perm (Fin 4), (((2 / D ^ 4) * B) * (4 * D ^ 4)) := by
        refine Finset.sum_le_sum fun σ _ => ?_
        rw [applyTop_smul, Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, norm_mul]
        have hασ : ‖α σ‖ ≤ (2 / D ^ 4) * B :=
          le_trans (hα_bound σ) (mul_le_mul_of_nonneg_left hsup_le (by positivity))
        exact mul_le_mul hασ (trace_M_top_applyTop_permOp_le par_top top σ) (norm_nonneg _) (by positivity)
    _ = 192 * B := by
        have h24 : Fintype.card (Equiv.Perm (Fin 4)) = 24 := by decide
        rw [Finset.sum_const, Finset.card_univ, h24, nsmul_eq_mul]
        have hD4 : D ^ 4 ≠ 0 := pow_ne_zero 4 (ne_of_gt hDpos)
        field_simp [hD4]; ring

/-- **Full Intermediate Sum (`midTerms`) Bound** by structural induction on `blocks` (generalized over `top`)! -/
lemma norm_trace_midTerms_le {p : ℕ} (hp : 2 ≤ p) {d_sep : ℕ} (hdsep : 1 ≤ d_sep)
    (par0 d₀ : ℕ) (hd₀ : d_sep ≤ d₀) :
    ∀ (blocks : List (SinglePauli p × ℕ)), (∀ x ∈ blocks, d_sep ≤ x.2) →
      ∀ (top : List (SinglePauli p × ℕ)),
        ‖Matrix.trace (M_top_c (p := p) 0 *
            applyTop (par0 + blocksDepth d₀ blocks) top
              (midTerms par0 d₀ blocks (tensorPow 4 (initialState p))))‖ ≤
          192 * ((2 : ℝ) ^ blocks.length - 1) * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) := by
  intro blocks
  induction blocks with
  | nil =>
    intro _ top
    simp [midTerms, applyTop_zero]
  | cons ed rest ih =>
    rcases ed with ⟨e, d⟩
    intro hall top
    have hrest : ∀ x ∈ rest, d_sep ≤ x.2 := fun x hx => hall x (List.mem_cons_of_mem _ hx)
    dsimp only [midTerms]
    rw [applyTop_add, Matrix.mul_add, Matrix.trace_add]
    have hpar_eq : par0 + blocksDepth d₀ ((e, d) :: rest) = (par0 + blocksDepth d₀ rest) + d := by
      simp only [blocksDepth]; omega
    have h1_eq : applyTop (par0 + blocksDepth d₀ ((e, d) :: rest)) top
        (brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d
          (R_op e.toString (midTerms par0 d₀ rest (tensorPow 4 (initialState p))))) =
        applyTop (par0 + blocksDepth d₀ rest) (top ++ [(e, d)])
          (midTerms par0 d₀ rest (tensorPow 4 (initialState p))) := by
      rw [hpar_eq, applyTop_append_singleton]
    have h1 : ‖Matrix.trace (M_top_c (p := p) 0 * applyTop (par0 + blocksDepth d₀ ((e, d) :: rest)) top
        (brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d
          (R_op e.toString (midTerms par0 d₀ rest (tensorPow 4 (initialState p))))))‖ ≤
        192 * ((2 : ℝ) ^ rest.length - 1) * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) := by
      rw [h1_eq]; exact ih hrest (top ++ [(e, d)])
    have h2 : ‖Matrix.trace (M_top_c (p := p) 0 * applyTop (par0 + blocksDepth d₀ ((e, d) :: rest)) top
        (twirl 4 (Basis p) (R_op e.toString (deltaChainOp par0 d₀ rest (tensorPow 4 (initialState p))))))‖ ≤
        192 * (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) :=
      norm_trace_single_midTerm_le hp hdsep par0 d₀ (par0 + blocksDepth d₀ ((e, d) :: rest)) hd₀ top rest hrest e
    calc ‖Matrix.trace (M_top_c (p := p) 0 * applyTop (par0 + blocksDepth d₀ ((e, d) :: rest)) top
            (brickworkTwirl 4 (par0 + blocksDepth d₀ rest) d
              (R_op e.toString (midTerms par0 d₀ rest (tensorPow 4 (initialState p)))))) +
          Matrix.trace (M_top_c (p := p) 0 * applyTop (par0 + blocksDepth d₀ ((e, d) :: rest)) top
            (twirl 4 (Basis p) (R_op e.toString (deltaChainOp par0 d₀ rest (tensorPow 4 (initialState p))))))‖
        ≤ _ + _ := norm_add_le _ _
      _ ≤ 192 * ((2 : ℝ) ^ rest.length - 1) * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) +
          192 * (2 : ℝ) ^ rest.length * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) :=
          add_le_add h1 h2
      _ = 192 * ((2 : ℝ) ^ ((e, d) :: rest).length - 1) * ((16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) := by
          simp only [List.length_cons, pow_succ]; ring

/-! ### Term 1 Bound (`applyTop ... (twirl 4 X₀)`): Global Haar + 2-Copy Lemmas B1 & B2 -/

/-- Noiseless and noisy block-product unitaries for `blocks : List (SinglePauli p × ℕ)`. -/
def pairOp1 {p : ℕ} (par0 : ℕ) : (blocks : List (SinglePauli p × ℕ)) → Circuit p (blocksDepth 0 blocks) → RegisterMatrix p
  | [], _ => 1
  | (_, d) :: rest, U =>
      subCircuitOp (par0 + blocksDepth 0 rest) d (splitCircuitAdd U).2 *
      pairOp1 par0 rest (splitCircuitAdd U).1

def pairOp2 {p : ℕ} (par0 : ℕ) : (blocks : List (SinglePauli p × ℕ)) → Circuit p (blocksDepth 0 blocks) → RegisterMatrix p
  | [], _ => 1
  | (e, d) :: rest, U =>
      subCircuitOp (par0 + blocksDepth 0 rest) d (splitCircuitAdd U).2 *
      pauliString e.toString *
      pairOp2 par0 rest (splitCircuitAdd U).1

lemma pairOp1_mem_unitaryGroup {p : ℕ} (par0 : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (U : Circuit p (blocksDepth 0 blocks)),
      pairOp1 par0 blocks U ∈ Matrix.unitaryGroup (Basis p) ℂ
  | [], _ => one_mem _
  | (_, d) :: rest, _U =>
      mul_mem (subCircuitOp_mem_unitaryGroup _ d _) (pairOp1_mem_unitaryGroup par0 rest _)

lemma pairOp2_mem_unitaryGroup {p : ℕ} (par0 : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (U : Circuit p (blocksDepth 0 blocks)),
      pairOp2 par0 blocks U ∈ Matrix.unitaryGroup (Basis p) ℂ
  | [], _ => one_mem _
  | (e, d) :: rest, _U =>
      mul_mem (mul_mem (subCircuitOp_mem_unitaryGroup _ d _) (pauliString_mem_unitaryGroup e.toString))
        (pairOp2_mem_unitaryGroup par0 rest _)

lemma continuous_pairOp1 {p : ℕ} (par0 : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)), Continuous (pairOp1 (p := p) par0 blocks)
  | [] => continuous_const
  | (_, d) :: rest =>
      have hsplit : Continuous (splitCircuitAdd (p := p) (d₁ := blocksDepth 0 rest) (d₂ := d)) :=
        (continuous_pi fun ⟨t, j⟩ => continuous_apply (Fin.castAdd d t, j)).prodMk
          (continuous_pi fun ⟨t, j⟩ => continuous_apply (Fin.natAdd (blocksDepth 0 rest) t, j))
      ((continuous_subCircuitOp _ d).comp (continuous_snd.comp hsplit)).matrix_mul
        ((continuous_pairOp1 par0 rest).comp (continuous_fst.comp hsplit))

lemma continuous_pairOp2 {p : ℕ} (par0 : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)), Continuous (pairOp2 (p := p) par0 blocks)
  | [] => continuous_const
  | (_, d) :: rest =>
      have hsplit : Continuous (splitCircuitAdd (p := p) (d₁ := blocksDepth 0 rest) (d₂ := d)) :=
        (continuous_pi fun ⟨t, j⟩ => continuous_apply (Fin.castAdd d t, j)).prodMk
          (continuous_pi fun ⟨t, j⟩ => continuous_apply (Fin.natAdd (blocksDepth 0 rest) t, j))
      (((continuous_subCircuitOp _ d).comp (continuous_snd.comp hsplit)).matrix_mul continuous_const).matrix_mul
        ((continuous_pairOp2 par0 rest).comp (continuous_fst.comp hsplit))

/-- Exact integral representation of `applyTop par0 blocks (pureState4 ψ₀ ψ₁)` via `pairOp1` and `pairOp2`! -/
lemma applyTop_pureState4_eq_integral {p : ℕ} (par0 : ℕ) :
    ∀ (blocks : List (SinglePauli p × ℕ)) (ψ₀ ψ₁ : Basis p → ℂ) (x y : Fin 4 → Basis p),
      applyTop par0 blocks (pureState4 ψ₀ ψ₁) x y =
        ∫ U : Circuit p (blocksDepth 0 blocks),
          pureState4 (vecApply (pairOp1 par0 blocks U) ψ₀) (vecApply (pairOp2 par0 blocks U) ψ₁) x y
          ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))
  | [], ψ₀, ψ₁, x, y => by
      have h1 : ∀ ψ : Basis p → ℂ, vecApply (1 : RegisterMatrix p) ψ = ψ := fun ψ => by
        funext a; dsimp only [vecApply]
        rw [Finset.sum_eq_single a]
        · simp
        · intro b _ hb; simp [Matrix.one_apply_ne (Ne.symm hb)]
        · intro h; exact absurd (Finset.mem_univ a) h
      simp [applyTop, pairOp1, pairOp2, h1]
  | (e, d) :: rest, ψ₀, ψ₁, x, y => by
      dsimp only [applyTop]
      let par := par0 + blocksDepth 0 rest
      rw [brickworkTwirl_eq_integral_forward 4 par d]
      have hcont_all : Continuous (fun U : Circuit p (blocksDepth 0 rest + d) =>
          pureState4 (vecApply (pairOp1 par0 ((e, d) :: rest) U) ψ₀)
            (vecApply (pairOp2 par0 ((e, d) :: rest) U) ψ₁) x y) := by
        have hv1 : ∀ a : Basis p, Continuous (fun U : Circuit p (blocksDepth 0 rest + d) =>
            vecApply (pairOp1 par0 ((e, d) :: rest) U) ψ₀ a) := fun a =>
          continuous_finsetSum _ fun b _ =>
            ((continuous_apply b).comp ((continuous_apply a).comp (continuous_pairOp1 par0 ((e, d) :: rest)))).mul continuous_const
        have hv2 : ∀ a : Basis p, Continuous (fun U : Circuit p (blocksDepth 0 rest + d) =>
            vecApply (pairOp2 par0 ((e, d) :: rest) U) ψ₁ a) := fun a =>
          continuous_finsetSum _ fun b _ =>
            ((continuous_apply b).comp ((continuous_apply a).comp (continuous_pairOp2 par0 ((e, d) :: rest)))).mul continuous_const
        exact ((((hv1 (x 0)).mul (hv1 (y 0)).star).mul ((hv2 (x 1)).mul (hv2 (y 1)).star)).mul
          ((hv1 (x 2)).mul (hv1 (y 2)).star)).mul ((hv2 (x 3)).mul (hv2 (y 3)).star)
      change _ = ∫ U : Circuit p (blocksDepth 0 rest + d),
          pureState4 (vecApply (pairOp1 par0 ((e, d) :: rest) U) ψ₀)
            (vecApply (pairOp2 par0 ((e, d) :: rest) U) ψ₁) x y
          ∂(circuitLaw p (blocksDepth 0 rest + d) : Measure (Circuit p (blocksDepth 0 rest + d)))
      rw [integral_circuitLaw_splitAdd _ hcont_all]
      -- Swap `U₁` and `U₂` via Fubini so `U₂` (the top block) is outside!
      have hint_pair : Integrable (Function.uncurry fun U₁ U₂ =>
          pureState4 (vecApply (pairOp1 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂))) ψ₀)
            (vecApply (pairOp2 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂))) ψ₁) x y)
          ((circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))).prod
           (circuitLaw p d : Measure (Circuit p d))) :=
        (hcont_all.comp continuous_splitCircuitAdd_symm).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      rw [integral_integral_swap hint_pair]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U₂ => ?_)
      let W := tensorPow 4 (subCircuitOp par d U₂) * pauliCopy13 e.toString
      have hconj_eq : ∀ Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
          (tensorPow 4 (subCircuitOp par d U₂) * R_op e.toString Z * (tensorPow 4 (subCircuitOp par d U₂))ᴴ) x y =
          ∑ b : Fin 4 → Basis p, ∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) * Z a b := by
        intro Z
        have hmul : tensorPow 4 (subCircuitOp par d U₂) * R_op e.toString Z * (tensorPow 4 (subCircuitOp par d U₂))ᴴ =
            W * Z * Wᴴ := by
          dsimp only [W, R_op]; rw [Matrix.conjTranspose_mul, pauliCopy13_conjTranspose]; simp only [Matrix.mul_assoc]
        rw [hmul]
        simp only [Matrix.mul_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun a _ => by ring
      have hint_U1 : ∀ a b : Fin 4 → Basis p, Integrable (fun U₁ : Circuit p (blocksDepth 0 rest) =>
          pureState4 (vecApply (pairOp1 par0 rest U₁) ψ₀) (vecApply (pairOp2 par0 rest U₁) ψ₁) a b)
          (circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) := by
        intro a b
        have hv1 : ∀ c : Basis p, Continuous (fun U₁ => vecApply (pairOp1 par0 rest U₁) ψ₀ c) := fun c =>
          continuous_finsetSum _ fun k _ =>
            ((continuous_apply k).comp ((continuous_apply c).comp (continuous_pairOp1 par0 rest))).mul continuous_const
        have hv2 : ∀ c : Basis p, Continuous (fun U₁ => vecApply (pairOp2 par0 rest U₁) ψ₁ c) := fun c =>
          continuous_finsetSum _ fun k _ =>
            ((continuous_apply k).comp ((continuous_apply c).comp (continuous_pairOp2 par0 rest))).mul continuous_const
        exact (((((hv1 (a 0)).mul (hv1 (b 0)).star).mul ((hv2 (a 1)).mul (hv2 (b 1)).star)).mul
          ((hv1 (a 2)).mul (hv1 (b 2)).star)).mul ((hv2 (a 3)).mul (hv2 (b 3)).star)).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
      have hvec_mul : ∀ (A B : RegisterMatrix p) (ψ : Basis p → ℂ),
          vecApply (A * B) ψ = vecApply A (vecApply B ψ) := fun A B ψ => by
        funext a; simp only [vecApply, Matrix.mul_apply, Finset.sum_mul, Finset.mul_sum]
        rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun b _ => by ring
      have hpt_U1 : ∀ U₁ : Circuit p (blocksDepth 0 rest),
          pureState4 (vecApply (pairOp1 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂))) ψ₀)
            (vecApply (pairOp2 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂))) ψ₁) x y =
          (tensorPow 4 (subCircuitOp par d U₂) *
            R_op e.toString (pureState4 (vecApply (pairOp1 par0 rest U₁) ψ₀) (vecApply (pairOp2 par0 rest U₁) ψ₁)) *
            (tensorPow 4 (subCircuitOp par d U₂))ᴴ) x y := by
        intro U₁
        rw [R_op_pureState4, tensorPow4_conj_pureState4]
        have h1 : pairOp1 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂)) =
            subCircuitOp par d U₂ * pairOp1 par0 rest U₁ := by
          simp [pairOp1, par]
        have h2 : pairOp2 par0 ((e, d) :: rest) (splitCircuitAdd.symm (U₁, U₂)) =
            subCircuitOp par d U₂ * pauliString e.toString * pairOp2 par0 rest U₁ := by
          simp [pairOp2, par]
        rw [h1, h2, Matrix.mul_assoc, hvec_mul, hvec_mul, hvec_mul]
      dsimp only
      rw [hconj_eq]
      simp_rw [applyTop_pureState4_eq_integral par0 rest ψ₀ ψ₁]
      have hinner_int : ∀ b : Fin 4 → Basis p,
          (∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) *
            ∫ U₁ : Circuit p (blocksDepth 0 rest),
              pureState4 (vecApply (pairOp1 par0 rest U₁) ψ₀) (vecApply (pairOp2 par0 rest U₁) ψ₁) a b
              ∂(circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest)))) =
          ∫ U₁ : Circuit p (blocksDepth 0 rest),
            ∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) *
              pureState4 (vecApply (pairOp1 par0 rest U₁) ψ₀) (vecApply (pairOp2 par0 rest U₁) ψ₁) a b
            ∂(circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) := fun b => by
        simp_rw [← integral_const_mul]
        exact (integral_finsetSum _ fun a _ => (hint_U1 a b).const_mul _).symm
      simp_rw [hinner_int]
      rw [← integral_finsetSum _ fun b _ => integrable_finsetSum _ fun a _ => (hint_U1 a b).const_mul _]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U₁ => ?_)
      exact (hconj_eq _).symm.trans (hpt_U1 U₁).symm

/-- **Term 1 Bound**:
For `1 ≤ p`, `1 ≤ d_sep`, `blocks` nonempty with all block depths `≥ d_sep`:
`(Tr(M_top_c 0 * applyTop par0 blocks (twirl 4 (Basis p) X₀))).re ≤ 6 * (16/25)^d_sep + 34 / 2^n`. -/
lemma term1_bound {p : ℕ} (hp : 1 ≤ p) {d_sep : ℕ} (hdsep : 1 ≤ d_sep) (par0 : ℕ)
    (e_top : SinglePauli p) (d_top : ℕ) (rest : List (SinglePauli p × ℕ))
    (hd_top : d_sep ≤ d_top) (hrest : ∀ x ∈ rest, d_sep ≤ x.2) :
    (Matrix.trace (M_top_c (p := p) 0 *
        applyTop par0 ((e_top, d_top) :: rest) (twirl 4 (Basis p) (tensorPow 4 (initialState p))))).re ≤
      6 * (16 / 25 : ℝ) ^ d_sep + 34 / (2 : ℝ) ^ siteCount p := by
  let D : ℝ := (2 : ℝ) ^ siteCount p
  let blocks := (e_top, d_top) :: rest
  let e0 : Basis p → ℂ := fun x => if x = fun _ => 0 then 1 else 0
  have he0 : ∑ x : Basis p, ‖e0 x‖ ^ 2 = 1 := by
    dsimp only [e0]; rw [Finset.sum_eq_single (fun _ => 0)] <;> simp
  have hvec_e0 : ∀ A : RegisterMatrix p, vecApply A e0 = fun x => A x (fun _ => 0) := fun A => by
    funext x; dsimp only [vecApply, e0]
    rw [Finset.sum_eq_single (fun _ => 0)]
    · simp
    · intro b _ hb; simp [hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- Step 1: Express `Tr(M_top_c 0 * applyTop par0 blocks (twirl 4 X₀))` as double integral over `U, V`!
  let L : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ →ₗ[ℂ] ℂ :=
    { toFun := fun Z => Matrix.trace (M_top_c (p := p) 0 * applyTop par0 blocks Z)
      map_add' := fun X Y => by rw [applyTop_add, Matrix.mul_add, Matrix.trace_add]
      map_smul' := fun c X => by simp only [applyTop_smul, Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, RingHom.id_apply] }
  have htw_eq : twirl 4 (Basis p) (tensorPow 4 (initialState p)) =
      Matrix.of fun a b => ∫ V : UnitaryGroup (Basis p),
        (tensorPow 4 V.val * tensorPow 4 (initialState p) * (tensorPow 4 V.val)ᴴ) a b
        ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    ext a b; exact twirl_eq_integral_forward 4 (tensorPow 4 (initialState p)) a b
  have hint_V : ∀ a b : Fin 4 → Basis p, Integrable (fun V : UnitaryGroup (Basis p) =>
      (tensorPow 4 V.val * tensorPow 4 (initialState p) * (tensorPow 4 V.val)ᴴ) a b)
      (haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    intro a b
    have hT := (tensorPow_continuous 4).comp (continuous_subtype_val : Continuous fun V : UnitaryGroup (Basis p) => V.val)
    exact ((continuous_apply b).comp ((continuous_apply a).comp
      ((hT.matrix_mul (continuous_const : Continuous fun _ => tensorPow 4 (initialState p))).matrix_mul
        hT.matrix_conjTranspose))).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hL_V : Matrix.trace (M_top_c (p := p) 0 * applyTop par0 blocks (twirl 4 (Basis p) (tensorPow 4 (initialState p)))) =
      ∫ V : UnitaryGroup (Basis p),
        Matrix.trace (M_top_c (p := p) 0 * applyTop par0 blocks (pureState4 (vecApply V.val e0) (vecApply V.val e0)))
        ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))) := by
    change L (twirl 4 (Basis p) (tensorPow 4 (initialState p))) = _
    rw [htw_eq, matrix_lin_integral _ L _ hint_V]
    refine integral_congr_ae (Filter.Eventually.of_forall fun V => ?_)
    dsimp only [L, LinearMap.coe_mk, AddHom.coe_mk]
    rw [← pureState4_initialState, tensorPow4_conj_pureState4]
  have hvec_mul : ∀ (A B : RegisterMatrix p) (ψ : Basis p → ℂ),
      vecApply (A * B) ψ = vecApply A (vecApply B ψ) := fun A B ψ => by
    funext a; simp only [vecApply, Matrix.mul_apply, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]; refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun b _ => by ring
  let gUV : Circuit p (blocksDepth 0 blocks) → UnitaryGroup (Basis p) → ℝ := fun U V =>
    (D * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * V.val) x (fun _ => 0)‖ ^ 2 *
      ‖(pairOp2 par0 blocks U * V.val) x (fun _ => 0)‖ ^ 2 - 1) ^ 2
  have hgUV_cont : Continuous (Function.uncurry gUV) := by
    have h1 : Continuous (fun q : Circuit p (blocksDepth 0 blocks) × UnitaryGroup (Basis p) =>
        pairOp1 par0 blocks q.1 * q.2.val) :=
      ((continuous_pairOp1 par0 blocks).comp continuous_fst).matrix_mul
        (continuous_subtype_val.comp continuous_snd)
    have h2 : Continuous (fun q : Circuit p (blocksDepth 0 blocks) × UnitaryGroup (Basis p) =>
        pairOp2 par0 blocks q.1 * q.2.val) :=
      ((continuous_pairOp2 par0 blocks).comp continuous_fst).matrix_mul
        (continuous_subtype_val.comp continuous_snd)
    have hS : Continuous (fun q : Circuit p (blocksDepth 0 blocks) × UnitaryGroup (Basis p) =>
        ∑ x : Basis p, ‖(pairOp1 par0 blocks q.1 * q.2.val) x (fun _ => 0)‖ ^ 2 *
          ‖(pairOp2 par0 blocks q.1 * q.2.val) x (fun _ => 0)‖ ^ 2) :=
      continuous_finsetSum _ fun x _ =>
        ((((continuous_apply (fun _ => 0)).comp ((continuous_apply x).comp h1)).norm).pow 2).mul
        ((((continuous_apply (fun _ => 0)).comp ((continuous_apply x).comp h2)).norm).pow 2)
    exact ((continuous_const.mul hS).sub continuous_const).pow 2
  have hinner_V : ∀ V : UnitaryGroup (Basis p),
      Matrix.trace (M_top_c (p := p) 0 * applyTop par0 blocks (pureState4 (vecApply V.val e0) (vecApply V.val e0))) =
      ∫ U : Circuit p (blocksDepth 0 blocks), ((gUV U V : ℝ) : ℂ)
        ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) := by
    intro V
    have htr_diag : ∀ A : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
        Matrix.trace (M_top_c (p := p) 0 * A) = ∑ u : Fin 4 → Basis p, M_top_c 0 u u * A u u := fun A => by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply]
      refine Finset.sum_congr rfl fun u _ => ?_
      rw [Finset.sum_eq_single u]
      · intro v _ hv; simp [M_top_c, hv.symm]
      · intro h; exact absurd (Finset.mem_univ u) h
    rw [htr_diag]
    simp_rw [applyTop_pureState4_eq_integral par0 blocks (vecApply V.val e0) (vecApply V.val e0)]
    have hint_u : ∀ u : Fin 4 → Basis p, Integrable (fun U : Circuit p (blocksDepth 0 blocks) =>
        pureState4 (vecApply (pairOp1 par0 blocks U) (vecApply V.val e0))
          (vecApply (pairOp2 par0 blocks U) (vecApply V.val e0)) u u)
        (circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) := by
      intro u
      have hv1 : ∀ a : Basis p, Continuous (fun U => vecApply (pairOp1 par0 blocks U) (vecApply V.val e0) a) := fun a =>
        continuous_finsetSum _ fun b _ =>
          ((continuous_apply b).comp ((continuous_apply a).comp (continuous_pairOp1 par0 blocks))).mul continuous_const
      have hv2 : ∀ a : Basis p, Continuous (fun U => vecApply (pairOp2 par0 blocks U) (vecApply V.val e0) a) := fun a =>
        continuous_finsetSum _ fun b _ =>
          ((continuous_apply b).comp ((continuous_apply a).comp (continuous_pairOp2 par0 blocks))).mul continuous_const
      exact (((((hv1 (u 0)).mul (hv1 (u 0)).star).mul ((hv2 (u 1)).mul (hv2 (u 1)).star)).mul
        ((hv1 (u 2)).mul (hv1 (u 2)).star)).mul ((hv2 (u 3)).mul (hv2 (u 3)).star)).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
    let M0 : (Fin 4 → Basis p) → ℂ := fun u => M_top_c (p := p) 0 u u
    change (∑ u, M0 u * ∫ U, pureState4 _ _ u u ∂_) = _
    simp_rw [← integral_const_mul]
    rw [← integral_finsetSum _ fun u _ => (hint_u u).const_mul (M0 u)]
    refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
    dsimp only [M0]
    have hback := htr_diag (pureState4 (vecApply (pairOp1 par0 blocks U) (vecApply V.val e0))
      (vecApply (pairOp2 par0 blocks U) (vecApply V.val e0)))
    rw [← hback, ← hvec_mul, ← hvec_mul, hvec_e0, hvec_e0]
    have hn1 := vecApply_norm_sq (mul_mem (pairOp1_mem_unitaryGroup par0 blocks U) V.2) he0
    have hn2 := vecApply_norm_sq (mul_mem (pairOp2_mem_unitaryGroup par0 blocks U) V.2) he0
    rw [hvec_e0] at hn1 hn2
    rw [← trace_M_top_c_pureState4 0 hn1 hn2]
    dsimp only [gUV, D]; push_cast; ring
  have hre_double : (Matrix.trace (M_top_c (p := p) 0 *
        applyTop par0 blocks (twirl 4 (Basis p) (tensorPow 4 (initialState p))))).re =
      ∫ U : Circuit p (blocksDepth 0 blocks),
        ∫ V : UnitaryGroup (Basis p), gUV U V
          ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))
        ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) := by
    have hC : Matrix.trace (M_top_c (p := p) 0 *
          applyTop par0 blocks (twirl 4 (Basis p) (tensorPow 4 (initialState p)))) =
        ((∫ U : Circuit p (blocksDepth 0 blocks),
            ∫ V : UnitaryGroup (Basis p), gUV U V
              ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))
            ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) : ℝ) : ℂ) := by
      rw [hL_V]
      simp_rw [hinner_V]
      have hswap : (∫ V : UnitaryGroup (Basis p), ∫ U : Circuit p (blocksDepth 0 blocks), ((gUV U V : ℝ) : ℂ)
            ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))
            ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))) =
          ∫ U : Circuit p (blocksDepth 0 blocks), ∫ V : UnitaryGroup (Basis p), ((gUV U V : ℝ) : ℂ)
            ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))
            ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) := by
        have hint : Integrable (Function.uncurry fun V U => ((gUV U V : ℝ) : ℂ))
            ((haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))).prod
             (circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))) :=
          (Complex.continuous_ofReal.comp (hgUV_cont.comp continuous_swap)).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
        exact integral_integral_swap hint
      rw [hswap, ofReal_integral]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
      dsimp only; rw [ofReal_integral]
    rw [hC, Complex.ofReal_re]
  rw [hre_double]
  -- Step 2: Apply `haar_offdiag_second_moment` to the inner `V` integral!
  have hinner_bound : ∀ U : Circuit p (blocksDepth 0 blocks),
      (∫ V : UnitaryGroup (Basis p), gUV U V ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))) ≤
      3 * ((1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2) + 22 / D := by
    intro U
    have h := haar_offdiag_second_moment (α := Basis p) (fun _ => 0)
      ⟨pairOp1 par0 blocks U, pairOp1_mem_unitaryGroup par0 blocks U⟩
      ⟨pairOp2 par0 blocks U, pairOp2_mem_unitaryGroup par0 blocks U⟩
    simpa only [card_basis_eq_pow, D, gUV] using h
  have hint_gU : Integrable (fun U : Circuit p (blocksDepth 0 blocks) =>
      ∫ V : UnitaryGroup (Basis p), gUV U V ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p))))
      (circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) :=
    (hgUV_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)).integral_prod_left
  have hdiag_cont : Continuous (fun U : Circuit p (blocksDepth 0 blocks) =>
      (1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2) := by
    have hM := (continuous_pairOp1 par0 blocks).matrix_mul (continuous_pairOp2 par0 blocks).matrix_conjTranspose
    exact continuous_const.mul (continuous_finsetSum _ fun x _ =>
      (((continuous_apply x).comp ((continuous_apply x).comp hM)).norm).pow 2)
  have hint_diag : Integrable (fun U : Circuit p (blocksDepth 0 blocks) =>
      (1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2)
      (circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) :=
    hdiag_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hstep2 : (∫ U : Circuit p (blocksDepth 0 blocks),
        ∫ V : UnitaryGroup (Basis p), gUV U V
          ∂(haarUnitary (Basis p) : Measure (UnitaryGroup (Basis p)))
        ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))) ≤
      3 * (∫ U : Circuit p (blocksDepth 0 blocks),
        (1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2
        ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))) + 22 / D := by
    calc _ ≤ ∫ U, (3 * ((1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2) + 22 / D)
            ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks))) :=
          integral_mono hint_gU ((hint_diag.const_mul 3).add (integrable_const _)) hinner_bound
      _ = _ := by
          rw [integral_add (hint_diag.const_mul 3) (integrable_const _), integral_const_mul,
            integral_const, probReal_univ, one_smul]
  -- Step 3: Split off `U_top` (depth `d_top ≥ d_sep`) and apply `two_copy_diag_bound` (Lemma B1)!
  have hstep3 : (∫ U : Circuit p (blocksDepth 0 blocks),
        (1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2
        ∂(circuitLaw p (blocksDepth 0 blocks) : Measure (Circuit p (blocksDepth 0 blocks)))) ≤
      2 * (16 / 25 : ℝ) ^ d_sep + 4 / D := by
    change (∫ U : Circuit p (blocksDepth 0 rest + d_top),
        (1 / D) * ∑ x : Basis p, ‖(pairOp1 par0 blocks U * (pairOp2 par0 blocks U)ᴴ) x x‖ ^ 2
        ∂(circuitLaw p (blocksDepth 0 rest + d_top) : Measure (Circuit p (blocksDepth 0 rest + d_top)))) ≤ _
    rw [integral_circuitLaw_splitAdd _ hdiag_cont]
    have hinner_U : ∀ U₁ : Circuit p (blocksDepth 0 rest),
        (∫ U₂ : Circuit p d_top,
          (1 / D) * ∑ x : Basis p,
            ‖(pairOp1 par0 blocks (splitCircuitAdd.symm (U₁, U₂)) *
              (pairOp2 par0 blocks (splitCircuitAdd.symm (U₁, U₂)))ᴴ) x x‖ ^ 2
          ∂(circuitLaw p d_top : Measure (Circuit p d_top))) ≤
        ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
          (2 : ℂ) ^ siteCount p‖ ^ 2 + (16 / 25 : ℝ) ^ d_top + 2 / D := by
      intro U₁
      have h2h : (pairOp2 par0 rest U₁)ᴴ ∈ Matrix.unitaryGroup (Basis p) ℂ := by
        rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, Matrix.conjTranspose_conjTranspose]
        exact Matrix.mem_unitaryGroup_iff.mp (pairOp2_mem_unitaryGroup par0 rest U₁)
      let B : UnitaryGroup (Basis p) :=
        ⟨pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString,
          mul_mem (mul_mem (pairOp1_mem_unitaryGroup par0 rest U₁) h2h)
            (pauliString_mem_unitaryGroup e_top.toString)⟩
      have hconj : ∀ U₂ : Circuit p d_top,
          pairOp1 par0 blocks (splitCircuitAdd.symm (U₁, U₂)) *
            (pairOp2 par0 blocks (splitCircuitAdd.symm (U₁, U₂)))ᴴ =
          subCircuitOp (par0 + blocksDepth 0 rest) d_top U₂ * B.val *
            (subCircuitOp (par0 + blocksDepth 0 rest) d_top U₂)ᴴ := by
        intro U₂
        have h1 : pairOp1 par0 blocks (splitCircuitAdd.symm (U₁, U₂)) =
            subCircuitOp (par0 + blocksDepth 0 rest) d_top U₂ * pairOp1 par0 rest U₁ := by
          simp [blocks, pairOp1]
        have h2 : pairOp2 par0 blocks (splitCircuitAdd.symm (U₁, U₂)) =
            subCircuitOp (par0 + blocksDepth 0 rest) d_top U₂ * pauliString e_top.toString * pairOp2 par0 rest U₁ := by
          simp [blocks, pairOp2]
        rw [h1, h2, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, pauliString_conjTranspose]
        dsimp only [B]; simp only [Matrix.mul_assoc]
      simp_rw [hconj]
      exact two_copy_diag_bound hp (par0 + blocksDepth 0 rest) d_top (le_trans hdsep hd_top) B
    have hint_lhs : Integrable (fun U₁ : Circuit p (blocksDepth 0 rest) =>
        ∫ U₂ : Circuit p d_top,
          (1 / D) * ∑ x : Basis p,
            ‖(pairOp1 par0 blocks (splitCircuitAdd.symm (U₁, U₂)) *
              (pairOp2 par0 blocks (splitCircuitAdd.symm (U₁, U₂)))ᴴ) x x‖ ^ 2
          ∂(circuitLaw p d_top : Measure (Circuit p d_top)))
        (circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) :=
      ((hdiag_cont.comp continuous_splitCircuitAdd_symm).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)).integral_prod_left
    have htr_cont : Continuous (fun U₁ : Circuit p (blocksDepth 0 rest) =>
        ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
          (2 : ℂ) ^ siteCount p‖ ^ 2) := by
      have hM : Continuous (fun U₁ : Circuit p (blocksDepth 0 rest) =>
          pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) :=
        ((continuous_pairOp1 par0 rest).matrix_mul
          (continuous_pairOp2 par0 rest).matrix_conjTranspose).matrix_mul continuous_const
      have htr := continuous_finsetSum (Finset.univ : Finset (Basis p)) fun x _ => (continuous_apply x).comp ((continuous_apply x).comp hM)
      exact ((htr.div_const _).norm).pow 2
    have hint_tr : Integrable (fun U₁ : Circuit p (blocksDepth 0 rest) =>
        ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
          (2 : ℂ) ^ siteCount p‖ ^ 2)
        (circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) :=
      htr_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have htr_bound : (∫ U₁ : Circuit p (blocksDepth 0 rest),
          ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
            (2 : ℂ) ^ siteCount p‖ ^ 2
          ∂(circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest)))) ≤
        (16 / 25 : ℝ) ^ d_sep + 2 / D := by
      cases rest with
      | nil =>
        have hne : e_top.toString ≠ 0 := fun h => e_top.label_ne (by simpa [SinglePauli.toString] using congrFun h e_top.site)
        have h0 : ∀ U₁ : Circuit p (blocksDepth 0 ([] : List (SinglePauli p × ℕ))),
            ‖Matrix.trace (pairOp1 par0 [] U₁ * (pairOp2 par0 [] U₁)ᴴ * pauliString e_top.toString) /
              (2 : ℂ) ^ siteCount p‖ ^ 2 = 0 := fun U₁ => by
          simp only [pairOp1, pairOp2, Matrix.conjTranspose_one, Matrix.one_mul, pauliString_trace,
            ite_eq_right_iff.mpr fun h => absurd h hne, zero_div, norm_zero, sq, mul_zero]
        simp_rw [h0, integral_zero]
        positivity
      | cons ed₁ rest' =>
        rcases ed₁ with ⟨e₁, d₁⟩
        have hd₁ : d_sep ≤ d₁ := hrest (e₁, d₁) List.mem_cons_self
        change (∫ U : Circuit p (blocksDepth 0 rest' + d₁),
            ‖Matrix.trace (pairOp1 par0 ((e₁, d₁) :: rest') U * (pairOp2 par0 ((e₁, d₁) :: rest') U)ᴴ *
              pauliString e_top.toString) / (2 : ℂ) ^ siteCount p‖ ^ 2
            ∂(circuitLaw p (blocksDepth 0 rest' + d₁) : Measure (Circuit p (blocksDepth 0 rest' + d₁)))) ≤ _
        rw [integral_circuitLaw_splitAdd _ htr_cont]
        have hinner_d1 : ∀ U₁' : Circuit p (blocksDepth 0 rest'),
            (∫ U₂' : Circuit p d₁,
              ‖Matrix.trace (pairOp1 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')) *
                (pairOp2 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')))ᴴ *
                pauliString e_top.toString) / (2 : ℂ) ^ siteCount p‖ ^ 2
              ∂(circuitLaw p d₁ : Measure (Circuit p d₁))) ≤
            (16 / 25 : ℝ) ^ d₁ + 2 / D := by
          intro U₁'
          have h2h' : (pairOp2 par0 rest' U₁')ᴴ ∈ Matrix.unitaryGroup (Basis p) ℂ := by
            rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose, Matrix.conjTranspose_conjTranspose]
            exact Matrix.mem_unitaryGroup_iff.mp (pairOp2_mem_unitaryGroup par0 rest' U₁')
          let B' : UnitaryGroup (Basis p) :=
            ⟨pairOp1 par0 rest' U₁' * (pairOp2 par0 rest' U₁')ᴴ * pauliString e₁.toString,
              mul_mem (mul_mem (pairOp1_mem_unitaryGroup par0 rest' U₁') h2h')
                (pauliString_mem_unitaryGroup e₁.toString)⟩
          have hconj' : ∀ U₂' : Circuit p d₁,
              pairOp1 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')) *
                (pairOp2 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')))ᴴ =
              subCircuitOp (par0 + blocksDepth 0 rest') d₁ U₂' * B'.val *
                (subCircuitOp (par0 + blocksDepth 0 rest') d₁ U₂')ᴴ := by
            intro U₂'
            have h1 : pairOp1 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')) =
                subCircuitOp (par0 + blocksDepth 0 rest') d₁ U₂' * pairOp1 par0 rest' U₁' := by
              simp [pairOp1]
            have h2 : pairOp2 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')) =
                subCircuitOp (par0 + blocksDepth 0 rest') d₁ U₂' * pauliString e₁.toString * pairOp2 par0 rest' U₁' := by
              simp [pairOp2]
            rw [h1, h2, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, pauliString_conjTranspose]
            dsimp only [B']; simp only [Matrix.mul_assoc]
          simp_rw [hconj']
          exact two_copy_trace_pauli_bound hp (par0 + blocksDepth 0 rest') d₁ (le_trans hdsep hd₁)
            e_top.site e_top.label e_top.label_ne B'
        have hint_outer : Integrable (fun U₁' : Circuit p (blocksDepth 0 rest') =>
            ∫ U₂' : Circuit p d₁,
              ‖Matrix.trace (pairOp1 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')) *
                (pairOp2 par0 ((e₁, d₁) :: rest') (splitCircuitAdd.symm (U₁', U₂')))ᴴ *
                pauliString e_top.toString) / (2 : ℂ) ^ siteCount p‖ ^ 2
              ∂(circuitLaw p d₁ : Measure (Circuit p d₁)))
            (circuitLaw p (blocksDepth 0 rest') : Measure (Circuit p (blocksDepth 0 rest'))) :=
          ((htr_cont.comp continuous_splitCircuitAdd_symm).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)).integral_prod_left
        have hpow1 : (16 / 25 : ℝ) ^ d₁ ≤ (16 / 25 : ℝ) ^ d_sep :=
          pow_le_pow_of_le_one (by norm_num) (by norm_num) hd₁
        calc _ ≤ ∫ _U₁' : Circuit p (blocksDepth 0 rest'), ((16 / 25 : ℝ) ^ d₁ + 2 / D)
                ∂(circuitLaw p (blocksDepth 0 rest') : Measure (Circuit p (blocksDepth 0 rest'))) :=
              integral_mono hint_outer (integrable_const _) hinner_d1
          _ = (16 / 25 : ℝ) ^ d₁ + 2 / D := by rw [integral_const, probReal_univ, one_smul]
          _ ≤ (16 / 25 : ℝ) ^ d_sep + 2 / D := by linarith
    have hpow_top : (16 / 25 : ℝ) ^ d_top ≤ (16 / 25 : ℝ) ^ d_sep :=
      pow_le_pow_of_le_one (by norm_num) (by norm_num) hd_top
    calc _ ≤ ∫ U₁, (‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
              (2 : ℂ) ^ siteCount p‖ ^ 2 + (16 / 25 : ℝ) ^ d_top + 2 / D)
            ∂(circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) :=
          integral_mono hint_lhs ((hint_tr.add (integrable_const _)).add (integrable_const _)) hinner_U
      _ = (∫ U₁, ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
              (2 : ℂ) ^ siteCount p‖ ^ 2
            ∂(circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest)))) +
          (16 / 25 : ℝ) ^ d_top + 2 / D := by
          have hint1 : Integrable (fun U₁ : Circuit p (blocksDepth 0 rest) =>
              ‖Matrix.trace (pairOp1 par0 rest U₁ * (pairOp2 par0 rest U₁)ᴴ * pauliString e_top.toString) /
                (2 : ℂ) ^ siteCount p‖ ^ 2 + (16 / 25 : ℝ) ^ d_top)
              (circuitLaw p (blocksDepth 0 rest) : Measure (Circuit p (blocksDepth 0 rest))) :=
            hint_tr.add (integrable_const _)
          rw [integral_add hint1 (integrable_const (2 / D)),
            integral_add hint_tr (integrable_const ((16 / 25 : ℝ) ^ d_top)),
            integral_const, integral_const, probReal_univ, one_smul, one_smul]
      _ ≤ ((16 / 25 : ℝ) ^ d_sep + 2 / D) + (16 / 25 : ℝ) ^ d_sep + 2 / D := by linarith
      _ = 2 * (16 / 25 : ℝ) ^ d_sep + 4 / D := by ring
  dsimp only [D] at hstep2 hstep3
  have h34 : 3 * (2 * (16 / 25 : ℝ) ^ d_sep + 4 / (2 : ℝ) ^ siteCount p) + 22 / (2 : ℝ) ^ siteCount p =
      6 * (16 / 25 : ℝ) ^ d_sep + 34 / (2 : ℝ) ^ siteCount p := by ring
  linarith

/-! ### Connecting `pairExcess 0 (errPathOfBlocks d₀ blocks)` to `chainOp 0 d₀ blocks X₀` -/

lemma chainOp_initialState_eq_integral {p : ℕ} {d₀ : ℕ} (hd₀ : 1 ≤ d₀) :
    ∀ (blocks : List (SinglePauli p × ℕ)), (∀ x ∈ blocks, 1 ≤ x.2) →
      ∀ (x y : Fin 4 → Basis p),
        chainOp 0 d₀ blocks (tensorPow 4 (initialState p)) x y =
          ∫ U : Circuit p (blocksDepth d₀ blocks),
            pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ blocks)) x y
            ∂(circuitLaw p (blocksDepth d₀ blocks) : Measure (Circuit p (blocksDepth d₀ blocks)))
  | [], _, x, y => by
      dsimp only [chainOp, blocksDepth, errPathOfBlocks]
      rw [brickworkTwirl_eq_integral_forward 4 0 d₀]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
      dsimp only
      rw [← pureState4_initialState, tensorPow4_conj_pureState4]
      have hvec : vecApply (subCircuitOp 0 d₀ U) (fun a : Basis p => if a = fun _ => 0 then 1 else 0) = pathKet U 0 := by
        funext a; dsimp only [vecApply, pathKet]
        rw [pathUnitary_zero_eq_subCircuitOp, Finset.sum_eq_single (fun _ => 0)]
        · simp
        · intro b _ hb; simp [hb]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hvec]; rfl
  | (e, d) :: rest, hall, x, y => by
      have hrest : ∀ z ∈ rest, 1 ≤ z.2 := fun z hz => hall z (List.mem_cons_of_mem _ hz)
      dsimp only [chainOp]
      rw [zero_add, brickworkTwirl_eq_integral_forward 4 (blocksDepth d₀ rest) d]
      have hcont_all : Continuous (fun U : Circuit p (blocksDepth d₀ rest + d) =>
          pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ ((e, d) :: rest))) x y) := by
        have hk : ∀ (E : ErrPath p (blocksDepth d₀ rest + d)) (a : Basis p),
            Continuous (fun U : Circuit p (blocksDepth d₀ rest + d) => pathKet U E a) := fun E a =>
          (continuous_apply (fun _ => 0)).comp ((continuous_apply a).comp (continuous_pathUnitary E))
        exact ((((hk 0 (x 0)).mul (hk 0 (y 0)).star).mul
          ((hk _ (x 1)).mul (hk _ (y 1)).star)).mul
          ((hk 0 (x 2)).mul (hk 0 (y 2)).star)).mul
          ((hk _ (x 3)).mul (hk _ (y 3)).star)
      change _ = ∫ U : Circuit p (blocksDepth d₀ rest + d),
          pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ ((e, d) :: rest))) x y
          ∂(circuitLaw p (blocksDepth d₀ rest + d) : Measure (Circuit p (blocksDepth d₀ rest + d)))
      rw [integral_circuitLaw_splitAdd _ hcont_all]
      have hint_pair : Integrable (Function.uncurry fun U₁ U₂ =>
          pureState4 (pathKet (splitCircuitAdd.symm (U₁, U₂)) 0)
            (pathKet (splitCircuitAdd.symm (U₁, U₂)) (errPathOfBlocks d₀ ((e, d) :: rest))) x y)
          ((circuitLaw p (blocksDepth d₀ rest) : Measure (Circuit p (blocksDepth d₀ rest))).prod
           (circuitLaw p d : Measure (Circuit p d))) :=
        (hcont_all.comp continuous_splitCircuitAdd_symm).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      rw [integral_integral_swap hint_pair]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U₂ => ?_)
      let W := tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂) * pauliCopy13 e.toString
      have hconj_eq : ∀ Z : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
          (tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂) * R_op e.toString Z *
            (tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂))ᴴ) x y =
          ∑ b : Fin 4 → Basis p, ∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) * Z a b := by
        intro Z
        have hmul : tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂) * R_op e.toString Z *
            (tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂))ᴴ = W * Z * Wᴴ := by
          dsimp only [W, R_op]; rw [Matrix.conjTranspose_mul, pauliCopy13_conjTranspose]; simp only [Matrix.mul_assoc]
        rw [hmul]; simp only [Matrix.mul_apply, Finset.sum_mul]
        refine Finset.sum_congr rfl fun b _ => Finset.sum_congr rfl fun a _ => by ring
      have hint_U1 : ∀ a b : Fin 4 → Basis p, Integrable (fun U₁ : Circuit p (blocksDepth d₀ rest) =>
          pureState4 (pathKet U₁ 0) (pathKet U₁ (errPathOfBlocks d₀ rest)) a b)
          (circuitLaw p (blocksDepth d₀ rest) : Measure (Circuit p (blocksDepth d₀ rest))) := by
        intro a b
        have hk : ∀ (E : ErrPath p (blocksDepth d₀ rest)) (c : Basis p),
            Continuous (fun U₁ : Circuit p (blocksDepth d₀ rest) => pathKet U₁ E c) := fun E c =>
          (continuous_apply (fun _ => 0)).comp ((continuous_apply c).comp (continuous_pathUnitary E))
        exact (((((hk 0 (a 0)).mul (hk 0 (b 0)).star).mul
          ((hk _ (a 1)).mul (hk _ (b 1)).star)).mul
          ((hk 0 (a 2)).mul (hk 0 (b 2)).star)).mul
          ((hk _ (a 3)).mul (hk _ (b 3)).star)).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
      have hvec_mul : ∀ (A B : RegisterMatrix p),
          vecApply A (fun a => B a (fun _ => 0)) = fun a => (A * B) a (fun _ => 0) := fun A B => by
        funext a; simp [vecApply, Matrix.mul_apply]
      have hpt_U1 : ∀ U₁ : Circuit p (blocksDepth d₀ rest),
          pureState4 (pathKet (splitCircuitAdd.symm (U₁, U₂)) 0)
            (pathKet (splitCircuitAdd.symm (U₁, U₂)) (errPathOfBlocks d₀ ((e, d) :: rest))) x y =
          (tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂) *
            R_op e.toString (pureState4 (pathKet U₁ 0) (pathKet U₁ (errPathOfBlocks d₀ rest))) *
            (tensorPow 4 (subCircuitOp (blocksDepth d₀ rest) d U₂))ᴴ) x y := by
        intro U₁
        rw [R_op_pureState4, tensorPow4_conj_pureState4]
        have h0 : pathKet (splitCircuitAdd.symm (U₁, U₂)) 0 =
            vecApply (subCircuitOp (blocksDepth d₀ rest) d U₂) (pathKet U₁ 0) := by
          funext a
          have hm := congrFun (hvec_mul (subCircuitOp (blocksDepth d₀ rest) d U₂) (pathUnitary U₁ 0)) a
          have hs := pathUnitary_splitAdd_zero_top d (splitCircuitAdd.symm (U₁, U₂)) 0 (fun _ => rfl)
          simp only [Equiv.apply_symm_apply] at hs
          change (pathUnitary (splitCircuitAdd.symm (U₁, U₂)) 0) a (fun _ => 0) =
            vecApply (subCircuitOp (blocksDepth d₀ rest) d U₂) (fun b => pathUnitary U₁ 0 b (fun _ => 0)) a
          rw [hm]
          exact congrFun (congrFun hs a) (fun _ => 0)
        have hQ : pathKet (splitCircuitAdd.symm (U₁, U₂)) (errPathOfBlocks d₀ ((e, d) :: rest)) =
            vecApply (subCircuitOp (blocksDepth d₀ rest) d U₂)
              (vecApply (pauliString e.toString) (pathKet U₁ (errPathOfBlocks d₀ rest))) := by
          funext a
          have hcomp : vecApply (pauliString e.toString) (pathKet U₁ (errPathOfBlocks d₀ rest)) =
              fun b => (pauliString e.toString * pathUnitary U₁ (errPathOfBlocks d₀ rest)) b (fun _ => 0) :=
            hvec_mul (pauliString e.toString) (pathUnitary U₁ (errPathOfBlocks d₀ rest))
          rw [hcomp]
          have hm2 := congrFun (hvec_mul (subCircuitOp (blocksDepth d₀ rest) d U₂)
            (pauliString e.toString * pathUnitary U₁ (errPathOfBlocks d₀ rest))) a
          rw [hm2]
          have hs := pathUnitary_errPathOfBlocks_cons hd₀ e d rest hrest (splitCircuitAdd.symm (U₁, U₂))
          simp only [Equiv.apply_symm_apply] at hs
          exact congrFun (congrFun (hs.trans (Matrix.mul_assoc _ _ _)) a) (fun _ => 0)
        rw [h0, hQ]
      dsimp only
      rw [hconj_eq]
      simp_rw [chainOp_initialState_eq_integral hd₀ rest hrest]
      have hinner_int : ∀ b : Fin 4 → Basis p,
          (∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) *
            ∫ U₁ : Circuit p (blocksDepth d₀ rest),
              pureState4 (pathKet U₁ 0) (pathKet U₁ (errPathOfBlocks d₀ rest)) a b
              ∂(circuitLaw p (blocksDepth d₀ rest) : Measure (Circuit p (blocksDepth d₀ rest)))) =
          ∫ U₁ : Circuit p (blocksDepth d₀ rest),
            ∑ a : Fin 4 → Basis p, (W x a * Wᴴ b y) *
              pureState4 (pathKet U₁ 0) (pathKet U₁ (errPathOfBlocks d₀ rest)) a b
            ∂(circuitLaw p (blocksDepth d₀ rest) : Measure (Circuit p (blocksDepth d₀ rest))) := fun b => by
        simp_rw [← integral_const_mul]
        exact (integral_finsetSum _ fun a _ => (hint_U1 a b).const_mul _).symm
      simp_rw [hinner_int]
      rw [← integral_finsetSum _ fun b _ => integrable_finsetSum _ fun a _ => (hint_U1 a b).const_mul _]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U₁ => ?_)
      exact (hconj_eq _).symm.trans (hpt_U1 U₁).symm

/-- **Main Good Off-Diagonal Second-Moment Bound (Theorem 5B)**:
For `2 ≤ p`, `1 ≤ d_sep`, `d_sep ≤ d₀`, and nonempty `blocks` (`blocks = (e_top, d_top) :: rest`) with all depths `≥ d_sep`:
`E_U[(pairExcess 0 (errPathOfBlocks d₀ blocks) U)²]
  ≤ 2 * D³ * (√(48/49))^((ℓ - (k + 1)) / 2)
  + (6 + 192 * 2^k) * (16/25)^d_sep
  + (34 + 768 * 2^k) / D`! -/
theorem good_offdiag_blocks_bound {p : ℕ} (hp : 2 ≤ p) {d_sep : ℕ} (hdsep : 1 ≤ d_sep)
    (d₀ : ℕ) (hd₀ : d_sep ≤ d₀)
    (e_top : SinglePauli p) (d_top : ℕ) (rest : List (SinglePauli p × ℕ))
    (hd_top : d_sep ≤ d_top) (hrest : ∀ x ∈ rest, d_sep ≤ x.2) :
    let blocks := (e_top, d_top) :: rest
    let ℓ := blocksDepth d₀ blocks
    let k := blocks.length
    let D : ℝ := (2 : ℝ) ^ siteCount p
    (∫ U : Circuit p ℓ, (pairExcess 0 (errPathOfBlocks d₀ blocks) U) ^ 2
      ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤
      2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (k + 1)) / 2) +
      (6 + 192 * (2 : ℝ) ^ k) * (16 / 25 : ℝ) ^ d_sep +
      (34 + 768 * (2 : ℝ) ^ k) / D := by
  intro blocks ℓ k D
  have hp1 : 1 ≤ p := by omega
  have hd₀1 : 1 ≤ d₀ := le_trans hdsep hd₀
  have hall : ∀ x ∈ blocks, d_sep ≤ x.2 := by
    intro x hx; rcases List.mem_cons.mp hx with rfl | hmem
    · exact hd_top
    · exact hrest x hmem
  have hall1 : ∀ x ∈ blocks, 1 ≤ x.2 := fun x hx => le_trans hdsep (hall x hx)
  let X₀ : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ := tensorPow 4 (initialState p)
  -- Step 1: Express LHS as `(Tr(M_top_c 0 * chainOp 0 d₀ blocks X₀)).re`
  have hLHS : (∫ U : Circuit p ℓ, (pairExcess 0 (errPathOfBlocks d₀ blocks) U) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) =
      (Matrix.trace (M_top_c (p := p) 0 * chainOp 0 d₀ blocks X₀)).re := by
    have hC : ((∫ U : Circuit p ℓ, (pairExcess 0 (errPathOfBlocks d₀ blocks) U) ^ 2
          ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) : ℝ) : ℂ) =
        Matrix.trace (M_top_c (p := p) 0 * chainOp 0 d₀ blocks X₀) := by
      rw [ofReal_integral]
      let M0 : (Fin 4 → Basis p) → ℂ := fun u => M_top_c (p := p) 0 u u
      have htr_diag : ∀ A : Matrix (Fin 4 → Basis p) (Fin 4 → Basis p) ℂ,
          Matrix.trace (M_top_c (p := p) 0 * A) = ∑ u : Fin 4 → Basis p, M0 u * A u u := fun A => by
        simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, M0]
        refine Finset.sum_congr rfl fun u _ => ?_
        rw [Finset.sum_eq_single u]
        · intro v _ hv; simp [M_top_c, hv.symm]
        · intro h; exact absurd (Finset.mem_univ u) h
      rw [htr_diag]
      have hch : ∀ u : Fin 4 → Basis p, chainOp 0 d₀ blocks X₀ u u =
          ∫ U : Circuit p ℓ, pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ blocks)) u u
            ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) := fun u =>
        chainOp_initialState_eq_integral hd₀1 blocks hall1 u u
      simp_rw [hch]
      have hint_u : ∀ u : Fin 4 → Basis p, Integrable (fun U : Circuit p ℓ =>
          pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ blocks)) u u)
          (circuitLaw p ℓ : Measure (Circuit p ℓ)) := by
        intro u
        have hk : ∀ (E : ErrPath p ℓ) (a : Basis p), Continuous (fun U : Circuit p ℓ => pathKet U E a) := fun E a =>
          (continuous_apply (fun _ => 0)).comp ((continuous_apply a).comp (continuous_pathUnitary E))
        exact (((((hk 0 (u 0)).mul (hk 0 (u 0)).star).mul
          ((hk _ (u 1)).mul (hk _ (u 1)).star)).mul
          ((hk 0 (u 2)).mul (hk 0 (u 2)).star)).mul
          ((hk _ (u 3)).mul (hk _ (u 3)).star)).integrable_of_hasCompactSupport
            (HasCompactSupport.of_compactSpace _)
      simp_rw [← integral_const_mul]
      rw [← integral_finsetSum _ fun u _ => (hint_u u).const_mul (M0 u)]
      refine integral_congr_ae (Filter.Eventually.of_forall fun U => ?_)
      dsimp only
      have hback := htr_diag (pureState4 (pathKet U 0) (pathKet U (errPathOfBlocks d₀ blocks)))
      rw [← hback, ← trace_M_top_c_pureState4 0 (pathKet_norm_sq_sum U 0)
        (pathKet_norm_sq_sum U (errPathOfBlocks d₀ blocks))]
      dsimp only [pairExcess]; push_cast; ring
    have hre := congrArg Complex.re hC
    rw [Complex.ofReal_re] at hre
    exact hre
  rw [hLHS, chainOp_telescope 0 d₀ blocks X₀, Matrix.mul_add, Matrix.mul_add,
    Matrix.trace_add, Matrix.trace_add, Complex.add_re, Complex.add_re]
  -- Bound Term 0 (`deltaChainOp`)
  have hX0_norm : ‖matToEucl X₀‖ = 1 := by
    have hsq : ‖matToEucl X₀‖ ^ 2 = 1 := by
      rw [← inner_self_eq_norm_sq (𝕜 := ℂ), inner_matToEucl, hsInner]
      have hX0H : X₀ᴴ = X₀ := by
        dsimp only [X₀]; rw [tensorPow_conjTranspose]
        congr 1; ext x y; simp only [Matrix.conjTranspose_apply, initialState]
        by_cases hx : x = fun _ => 0 <;> by_cases hy : y = fun _ => 0 <;> simp [hx, hy]
      have hX0sq : X₀ * X₀ = X₀ := by
        dsimp only [X₀]; rw [← tensorPow_mul]; congr 1
        ext x y; simp only [Matrix.mul_apply, initialState]
        rw [Finset.sum_eq_single (fun _ => 0)]
        · by_cases hx : x = fun _ => 0 <;> by_cases hy : y = fun _ => 0 <;> simp [hx, hy]
        · intro z _ hz; simp [hz]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hX0H, hX0sq, Matrix.trace]
      change (∑ u : Fin 4 → Basis p, X₀ u u).re = 1
      simp only [X₀, tensorPow, initialState]
      rw [Complex.re_sum, Finset.sum_eq_single (fun _ _ => 0)]
      · simp
      · intro u _ hu
        have hex : ∃ m : Fin 4, u m ≠ fun _ => 0 := by by_contra h; push Not at h; exact hu (funext h)
        rcases hex with ⟨m₀, hm₀⟩
        rw [Finset.prod_eq_zero (Finset.mem_univ m₀) (by simp [hm₀])]; simp
      · intro h; exact absurd (Finset.mem_univ _) h
    nlinarith [norm_nonneg (matToEucl X₀)]
  have hT0 : (Matrix.trace (M_top_c (p := p) 0 * deltaChainOp 0 d₀ blocks X₀)).re ≤
      2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (k + 1)) / 2) := by
    have h1 := Complex.re_le_norm (Matrix.trace (M_top_c (p := p) 0 * deltaChainOp 0 d₀ blocks X₀))
    have hEq : Matrix.trace (M_top_c (p := p) 0 * deltaChainOp 0 d₀ blocks X₀) =
        inner ℂ (matToEucl (M_top_c (p := p) 0)) (matToEucl (deltaChainOp 0 d₀ blocks X₀)) := by
      rw [inner_matToEucl, hsInner, M_top_c_conjTranspose]
    have hcs := norm_inner_le_norm (𝕜 := ℂ) (matToEucl (M_top_c (p := p) 0)) (matToEucl (deltaChainOp 0 d₀ blocks X₀))
    rw [← hEq] at hcs
    have hM := norm_matToEucl_M_top_c_le hp1 (c := 0) le_rfl (by norm_num)
    have hD0 := norm_matToEucl_deltaChainOp_le hp 0 d₀ blocks X₀
    rw [hX0_norm, mul_one] at hD0
    calc _ ≤ ‖matToEucl (M_top_c (p := p) 0)‖ * ‖matToEucl (deltaChainOp 0 d₀ blocks X₀)‖ := le_trans h1 hcs
      _ ≤ (2 * D ^ 3) * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (k + 1)) / 2) :=
          mul_le_mul hM hD0 (norm_nonneg _) (by positivity)
  -- Bound Term 1 (`applyTop ... (twirl 4 X₀)`)
  have hT1 : (Matrix.trace (M_top_c (p := p) 0 * applyTop (0 + d₀) blocks (twirl 4 (Basis p) X₀))).re ≤
      6 * (16 / 25 : ℝ) ^ d_sep + 34 / D :=
    term1_bound hp1 hdsep (0 + d₀) e_top d_top rest hd_top hrest
  -- Bound Term 2 (`midTerms`)
  have hT2 : (Matrix.trace (M_top_c (p := p) 0 * midTerms 0 d₀ blocks X₀)).re ≤
      192 * (2 : ℝ) ^ k * ((16 / 25 : ℝ) ^ d_sep + 4 / D) := by
    have hm := norm_trace_midTerms_le hp hdsep 0 d₀ hd₀ blocks hall []
    dsimp only [applyTop] at hm
    have hre := le_trans (Complex.re_le_norm _) hm
    have hnn : 0 ≤ (16 / 25 : ℝ) ^ d_sep + 4 / D := by positivity
    nlinarith
  have hring : (6 + 192 * (2 : ℝ) ^ k) * (16 / 25 : ℝ) ^ d_sep + (34 + 768 * (2 : ℝ) ^ k) / D =
      6 * (16 / 25 : ℝ) ^ d_sep + 34 / D + 192 * (2 : ℝ) ^ k * ((16 / 25 : ℝ) ^ d_sep + 4 / D) := by ring
  linarith

end GoodOffdiag

end

end NoisyBrickwork
end Mod_Sec5b2_GoodOffdiag

section Mod_Sec5c_FinalAssembly
open MeasureTheory TopologicalSpace
open scoped BigOperators Matrix Classical

namespace NoisyBrickwork

noncomputable section

/-! ### Section 5C: Good-Path Characterization, Bad-Pair Union Bounds, and Final Concentration Theorem -/

section FinalAssembly

/-! #### 1. Good Error Paths and Reduction to `good_offdiag_blocks_bound` -/

/-- Set of layers on which an error path `Q` is non-identity. -/
def activeLayers {p ℓ : ℕ} (Q : ErrPath p ℓ) : Finset (Fin ℓ) :=
  Finset.univ.filter (fun t => Q t ≠ 0)

/-- A nonzero difference path `Q` is `(d_sep, K)`-good if it has at most `K` active layers,
each of Pauli weight 1, all at distance `≥ d_sep` from both ends and pairwise separated by `≥ d_sep`. -/
def IsGoodPath {p ℓ : ℕ} (d_sep K : ℕ) (Q : ErrPath p ℓ) : Prop :=
  Q ≠ 0 ∧
  (activeLayers Q).card ≤ K ∧
  (∀ t ∈ activeLayers Q, (pauliSupp (Q t)).card = 1) ∧
  (∀ t ∈ activeLayers Q, d_sep ≤ t.val + 1 ∧ t.val + 1 + d_sep ≤ ℓ) ∧
  (∀ t₁ ∈ activeLayers Q, ∀ t₂ ∈ activeLayers Q, t₁.val < t₂.val → d_sep ≤ t₂.val - t₁.val)

lemma activeLayers_nonempty_of_ne_zero {p ℓ : ℕ} {Q : ErrPath p ℓ} (hQ : Q ≠ 0) :
    (activeLayers Q).Nonempty := by
  by_contra h
  rw [Finset.not_nonempty_iff_eq_empty] at h
  apply hQ
  funext t
  by_contra ht
  have hmem : t ∈ activeLayers Q := Finset.mem_filter.mpr ⟨Finset.mem_univ t, ht⟩
  rw [h] at hmem
  exact Finset.notMem_empty t hmem

/-- Convert any active-layer specification into `(d₀, (e_top, d_top) :: rest)` with `errPathOfBlocks`. -/
lemma exists_blocks_of_activeLayers {p : ℕ} {d_sep : ℕ} (hdsep : 1 ≤ d_sep) :
    ∀ (k : ℕ) {ℓ : ℕ} (Q : ErrPath p ℓ),
      (activeLayers Q).card = k + 1 →
      (∀ t ∈ activeLayers Q, (pauliSupp (Q t)).card = 1) →
      (∀ t ∈ activeLayers Q, d_sep ≤ t.val + 1 ∧ t.val + 1 + d_sep ≤ ℓ) →
      (∀ t₁ ∈ activeLayers Q, ∀ t₂ ∈ activeLayers Q, t₁.val < t₂.val → d_sep ≤ t₂.val - t₁.val) →
      ∃ (d₀ : ℕ) (e_top : SinglePauli p) (d_top : ℕ) (rest : List (SinglePauli p × ℕ)),
        d_sep ≤ d₀ ∧ d_sep ≤ d_top ∧ (∀ x ∈ rest, d_sep ≤ x.2) ∧
        rest.length = k ∧
        ∃ hlen : blocksDepth d₀ ((e_top, d_top) :: rest) = ℓ,
          ∀ t : Fin ℓ, Q t = errPathOfBlocks d₀ ((e_top, d_top) :: rest) (t.cast hlen.symm)
  | 0, ℓ, Q, hcard, hwt, hbd, _ => by
      obtain ⟨t_max, ht_eq⟩ := Finset.card_eq_one.mp hcard
      have ht_mem : t_max ∈ activeLayers Q := by rw [ht_eq]; exact Finset.mem_singleton_self t_max
      have hwt_m := hwt t_max ht_mem
      obtain ⟨s_max, hs_eq⟩ := Finset.card_eq_one.mp hwt_m
      have hs_mem : s_max ∈ pauliSupp (Q t_max) := by rw [hs_eq]; exact Finset.mem_singleton_self s_max
      have hs_ne : Q t_max s_max ≠ 0 := (Finset.mem_filter.mp hs_mem).2
      let e_max : SinglePauli p := ⟨s_max, Q t_max s_max, hs_ne⟩
      have he_eq : e_max.toString = Q t_max := by
        funext s; dsimp only [SinglePauli.toString, e_max]
        by_cases hs : s = s_max
        · subst hs; simp
        · simp only [hs, ↓reduceIte]
          by_contra hne
          have hmem : s ∈ pauliSupp (Q t_max) := Finset.mem_filter.mpr ⟨Finset.mem_univ s, Ne.symm hne⟩
          rw [hs_eq, Finset.mem_singleton] at hmem
          exact hs hmem
      have hbd_m := hbd t_max ht_mem
      let d₀ : ℕ := t_max.val + 1
      let d_top : ℕ := ℓ - (t_max.val + 1)
      have hlen : blocksDepth d₀ [(e_max, d_top)] = ℓ := by
        simp only [blocksDepth, d₀, d_top]; omega
      refine ⟨d₀, e_max, d_top, [], hbd_m.1, by omega, by simp, rfl, hlen, ?_⟩
      intro t
      change Q t = if t.val < d₀ then if t.val + 1 = d₀ then e_max.toString else 0 else 0
      by_cases h1 : t.val < d₀
      · simp only [h1, ↓reduceIte]
        by_cases h2 : t.val + 1 = d₀
        · simp only [h2, ↓reduceIte]
          have hteq : t = t_max := Fin.ext (by dsimp only [d₀] at h2; omega)
          rw [hteq, he_eq]
        · simp only [h2, ↓reduceIte]
          have hne : t ≠ t_max := fun h => h2 (by rw [h])
          by_contra hQt
          have hmem : t ∈ activeLayers Q := Finset.mem_filter.mpr ⟨Finset.mem_univ t, hQt⟩
          rw [ht_eq, Finset.mem_singleton] at hmem
          exact hne hmem
      · simp only [h1, ↓reduceIte]
        have hne : t ≠ t_max := fun h => h1 (by rw [h]; dsimp only [d₀]; omega)
        by_contra hQt
        have hmem : t ∈ activeLayers Q := Finset.mem_filter.mpr ⟨Finset.mem_univ t, hQt⟩
        rw [ht_eq, Finset.mem_singleton] at hmem
        exact hne hmem
  | k + 1, ℓ, Q, hcard, hwt, hbd, hsep => by
      have hne : (activeLayers Q).Nonempty := Finset.card_pos.mp (by omega)
      let t_max : Fin ℓ := (activeLayers Q).max' hne
      have ht_mem : t_max ∈ activeLayers Q := Finset.max'_mem _ hne
      have ht_le : ∀ t ∈ activeLayers Q, t ≤ t_max := fun t ht => Finset.le_max' _ t ht
      have hwt_m := hwt t_max ht_mem
      obtain ⟨s_max, hs_eq⟩ := Finset.card_eq_one.mp hwt_m
      have hs_mem : s_max ∈ pauliSupp (Q t_max) := by rw [hs_eq]; exact Finset.mem_singleton_self s_max
      have hs_ne : Q t_max s_max ≠ 0 := (Finset.mem_filter.mp hs_mem).2
      let e_max : SinglePauli p := ⟨s_max, Q t_max s_max, hs_ne⟩
      have he_eq : e_max.toString = Q t_max := by
        funext s; dsimp only [SinglePauli.toString, e_max]
        by_cases hs : s = s_max
        · subst hs; simp
        · simp only [hs, ↓reduceIte]
          by_contra hne'
          have hmem : s ∈ pauliSupp (Q t_max) := Finset.mem_filter.mpr ⟨Finset.mem_univ s, Ne.symm hne'⟩
          rw [hs_eq, Finset.mem_singleton] at hmem
          exact hs hmem
      have hbd_m := hbd t_max ht_mem
      let ℓ' : ℕ := t_max.val + 1
      have hℓ'_le : ℓ' ≤ ℓ := by omega
      let Q' : ErrPath p ℓ' := fun t =>
        if t.val + 1 = ℓ' then 0 else Q ⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩
      have hact' : ∀ t : Fin ℓ', t ∈ activeLayers Q' ↔
          t.val < t_max.val ∧ (⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩ : Fin ℓ) ∈ activeLayers Q := by
        intro t
        simp only [activeLayers, Finset.mem_filter, Finset.mem_univ, true_and, Q']
        constructor
        · intro hne'
          by_cases heq : t.val + 1 = ℓ'
          · simp [heq] at hne'
          · simp only [heq, ↓reduceIte] at hne'
            exact ⟨by have := t.isLt; dsimp only [ℓ'] at *; omega, hne'⟩
        · rintro ⟨hlt, hQne⟩
          have hne_end : t.val + 1 ≠ ℓ' := by dsimp only [ℓ']; omega
          simp [hne_end, hQne]
      have hcard' : (activeLayers Q').card = k + 1 := by
        have hbij : (activeLayers Q').card = ((activeLayers Q).erase t_max).card := by
          refine Finset.card_bij (fun (t : Fin ℓ') _ => (⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩ : Fin ℓ)) ?_ ?_ ?_
          · intro t ht
            obtain ⟨hlt, hmem⟩ := (hact' t).mp ht
            exact Finset.mem_erase.mpr ⟨fun h => by have := congrArg Fin.val h; dsimp at this; omega, hmem⟩
          · intro a _ b _ hab
            exact Fin.ext (Fin.mk.inj hab)
          · intro s hs
            obtain ⟨hs_ne, hs_mem⟩ := Finset.mem_erase.mp hs
            have hs_le : s.val ≤ t_max.val := ht_le s hs_mem
            have hs_lt : s.val < t_max.val := lt_of_le_of_ne hs_le (fun h => hs_ne (Fin.ext h))
            refine ⟨⟨s.val, by dsimp only [ℓ']; omega⟩, (hact' _).mpr ⟨hs_lt, hs_mem⟩, Fin.ext rfl⟩
        rw [hbij, Finset.card_erase_of_mem ht_mem, hcard]; omega
      have hwt' : ∀ t ∈ activeLayers Q', (pauliSupp (Q' t)).card = 1 := by
        intro t ht
        obtain ⟨hlt, hmem⟩ := (hact' t).mp ht
        have hne_end : t.val + 1 ≠ ℓ' := by dsimp only [ℓ']; omega
        simpa [Q', hne_end] using hwt ⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩ hmem
      have hbd' : ∀ t ∈ activeLayers Q', d_sep ≤ t.val + 1 ∧ t.val + 1 + d_sep ≤ ℓ' := by
        intro t ht
        obtain ⟨hlt, hmem⟩ := (hact' t).mp ht
        have hb1 : d_sep ≤ t.val + 1 := (hbd ⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩ hmem).1
        have hsp : d_sep ≤ t_max.val - t.val := hsep ⟨t.val, lt_of_lt_of_le t.isLt hℓ'_le⟩ hmem t_max ht_mem hlt
        exact ⟨hb1, by dsimp only [ℓ']; omega⟩
      have hsep' : ∀ t₁ ∈ activeLayers Q', ∀ t₂ ∈ activeLayers Q', t₁.val < t₂.val → d_sep ≤ t₂.val - t₁.val := by
        intro t₁ ht₁ t₂ ht₂ hlt
        exact hsep ⟨t₁.val, lt_of_lt_of_le t₁.isLt hℓ'_le⟩ ((hact' t₁).mp ht₁).2
          ⟨t₂.val, lt_of_lt_of_le t₂.isLt hℓ'_le⟩ ((hact' t₂).mp ht₂).2 hlt
      obtain ⟨d₀, e', d', rest', hd₀, hd', hrest', hlen_rest', hdepth', hQ'⟩ :=
        exists_blocks_of_activeLayers hdsep k Q' hcard' hwt' hbd' hsep'
      let rest : List (SinglePauli p × ℕ) := (e', d') :: rest'
      let d_top : ℕ := ℓ - ℓ'
      have hlen : blocksDepth d₀ ((e_max, d_top) :: rest) = ℓ := by
        change blocksDepth d₀ rest + d_top = ℓ
        rw [hdepth']; dsimp only [d_top, ℓ']; omega
      refine ⟨d₀, e_max, d_top, rest, hd₀, by dsimp only [d_top, ℓ']; omega, ?_, by simp [rest, hlen_rest'], hlen, ?_⟩
      · intro x hx
        rcases List.mem_cons.mp hx with rfl | hmem
        · exact hd'
        · exact hrest' x hmem
      · intro t
        dsimp only [errPathOfBlocks]
        by_cases h1 : t.val < blocksDepth d₀ rest
        · simp only [Fin.val_cast, h1, ↓reduceDIte]
          by_cases h2 : t.val + 1 = blocksDepth d₀ rest
          · simp only [h2, ↓reduceIte]
            have hteq : t = t_max := Fin.ext (by rw [hdepth'] at h2; dsimp only [ℓ'] at h2; omega)
            rw [hteq, he_eq]
          · simp only [h2, ↓reduceIte]
            have hdepth_rest : blocksDepth d₀ rest = ℓ' := hdepth'
            have ht_lt' : t.val < ℓ' := by rw [← hdepth_rest]; exact h1
            have hne_end : t.val + 1 ≠ ℓ' := by rw [← hdepth_rest]; exact h2
            have hcast : (⟨t.val, ht_lt'⟩ : Fin ℓ').cast hdepth'.symm = ⟨t.val, h1⟩ := Fin.ext rfl
            have hQ't := hQ' ⟨t.val, ht_lt'⟩
            rw [hcast] at hQ't
            simpa [Q', hne_end] using hQ't
        · simp only [Fin.val_cast, h1, ↓reduceDIte]
          have hgt : t_max.val < t.val := by rw [hdepth'] at h1; dsimp only [ℓ'] at h1; omega
          by_contra hQt
          have hmem : t ∈ activeLayers Q := Finset.mem_filter.mpr ⟨Finset.mem_univ t, hQt⟩
          have hle := ht_le t hmem
          have : t.val ≤ t_max.val := hle
          omega

/-- Uniform second-moment bound for every `(d_sep, K)`-good difference path `Q`. -/
lemma good_offdiag_second_moment_bound {p ℓ : ℕ} (hp : 2 ≤ p) {d_sep K : ℕ} (hdsep : 1 ≤ d_sep)
    {Q : ErrPath p ℓ} (hgood : IsGoodPath d_sep K Q) :
    let D : ℝ := (2 : ℝ) ^ siteCount p
    (∫ U : Circuit p ℓ, (pairExcess 0 Q U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤
      2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) +
      (6 + 192 * (2 : ℝ) ^ K) * (16 / 25 : ℝ) ^ d_sep +
      (34 + 768 * (2 : ℝ) ^ K) / D := by
  intro D
  obtain ⟨hQ0, hcardK, hwt, hbd, hsep⟩ := hgood
  have hpos : 0 < (activeLayers Q).card := Finset.card_pos.mpr (activeLayers_nonempty_of_ne_zero hQ0)
  obtain ⟨k, hk⟩ : ∃ k, (activeLayers Q).card = k + 1 := ⟨(activeLayers Q).card - 1, by omega⟩
  have hkK : k + 1 ≤ K := by omega
  obtain ⟨d₀, e_top, d_top, rest, hd₀, hd_top, hrest, hrest_len, hlen, hQeq⟩ :=
    exists_blocks_of_activeLayers hdsep k Q hk hwt hbd hsep
  subst hlen
  have hQ_id : Q = errPathOfBlocks d₀ ((e_top, d_top) :: rest) := by
    funext t; simpa using hQeq t
  rw [hQ_id]
  have hmain := good_offdiag_blocks_bound hp hdsep d₀ hd₀ e_top d_top rest hd_top hrest
  dsimp only at hmain
  have hblen : ((e_top, d_top) :: rest).length = k + 1 := by simp [hrest_len]
  rw [hblen] at hmain
  have hpow2 : (2 : ℝ) ^ (k + 1) ≤ (2 : ℝ) ^ K := pow_le_pow_right₀ (by norm_num) hkK
  have hexp_le : (blocksDepth d₀ ((e_top, d_top) :: rest) - (K + 1)) / 2 ≤
      (blocksDepth d₀ ((e_top, d_top) :: rest) - (k + 1 + 1)) / 2 := Nat.div_le_div_right (by omega)
  have hsqrt_le1 : Real.sqrt (48 / 49 : ℝ) ≤ 1 := by
    rw [Real.sqrt_le_one]; norm_num
  have hsqrt_pow : (Real.sqrt (48 / 49 : ℝ)) ^ ((blocksDepth d₀ ((e_top, d_top) :: rest) - (k + 1 + 1)) / 2) ≤
      (Real.sqrt (48 / 49 : ℝ)) ^ ((blocksDepth d₀ ((e_top, d_top) :: rest) - (K + 1)) / 2) :=
    pow_le_pow_of_le_one (Real.sqrt_nonneg _) hsqrt_le1 hexp_le
  have hDpos : 0 < D := by positivity
  have h1 : 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((blocksDepth d₀ ((e_top, d_top) :: rest) - (k + 1 + 1)) / 2) ≤
      2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((blocksDepth d₀ ((e_top, d_top) :: rest) - (K + 1)) / 2) :=
    mul_le_mul_of_nonneg_left hsqrt_pow (by positivity)
  have h2 : (6 + 192 * (2 : ℝ) ^ (k + 1)) * (16 / 25 : ℝ) ^ d_sep ≤
      (6 + 192 * (2 : ℝ) ^ K) * (16 / 25 : ℝ) ^ d_sep :=
    mul_le_mul_of_nonneg_right (by linarith) (by positivity)
  have h3 : (34 + 768 * (2 : ℝ) ^ (k + 1)) / D ≤ (34 + 768 * (2 : ℝ) ^ K) / D :=
    div_le_div_of_nonneg_right (by linarith) (le_of_lt hDpos)
  linarith

/-! #### 2. Factorization & Union/Chernoff Bounds on Bad-Pair Probability -/

/-- Single-site probability that two independent depolarizing Pauli draws differ: `(3/2)γ - (3/4)γ²`. -/
def pairDiffProb (γ : ℝ) : ℝ := (3 / 2) * γ - (3 / 4) * γ ^ 2

lemma pairDiffProb_nonneg {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) : 0 ≤ pairDiffProb γ := by
  dsimp only [pairDiffProb]; nlinarith

lemma pairDiffProb_le_one {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) : pairDiffProb γ ≤ 1 := by
  dsimp only [pairDiffProb]; nlinarith

lemma pairDiffProb_le_three_halves {γ : ℝ} : pairDiffProb γ ≤ (3 / 2) * γ := by
  dsimp only [pairDiffProb]; nlinarith [sq_nonneg γ]

lemma sum_depolWeight_pair_eq_zero (γ : ℝ) :
    (∑ a : Fin 4, ∑ b : Fin 4, if pauliXor b a = 0 then depolWeight γ a * depolWeight γ b else 0) =
      1 - pairDiffProb γ := by
  simp [Fin.sum_univ_four, depolWeight, pauliXor, pairDiffProb]; ring

lemma sum_depolWeight_pair_ne_zero (γ : ℝ) :
    (∑ a : Fin 4, ∑ b : Fin 4, if pauliXor b a ≠ 0 then depolWeight γ a * depolWeight γ b else 0) =
      pairDiffProb γ := by
  simp [Fin.sum_univ_four, depolWeight, pauliXor, pairDiffProb]; ring

lemma sum_depolWeight_pair_one (γ : ℝ) :
    (∑ a : Fin 4, ∑ b : Fin 4, depolWeight γ a * depolWeight γ b) = 1 := by
  rw [← Finset.sum_mul_sum, sum_depolWeight, mul_one]

/-- Exact site-level factorization of pairwise expectations over `(P, P')`. -/
lemma sum_pauliLayerProb_pair_prod_site {p : ℕ} (γ : ℝ) (g : Site p → Fin 4 → ℝ) :
    (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
      pauliLayerProb γ P * pauliLayerProb γ P' * ∏ s : Site p, g s (pauliXor (P' s) (P s))) =
    ∏ s : Site p, ∑ a : Fin 4, ∑ b : Fin 4,
      depolWeight γ a * depolWeight γ b * g s (pauliXor b a) := by
  let e : ((Site p → Fin 4) × (Site p → Fin 4)) ≃ (Site p → Fin 4 × Fin 4) :=
    { toFun := fun q s => (q.1 s, q.2 s)
      invFun := fun f => (fun s => (f s).1, fun s => (f s).2)
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  rw [← Fintype.sum_prod_type', ← Equiv.sum_comp e.symm]
  have hpt : ∀ f : Site p → Fin 4 × Fin 4,
      pauliLayerProb γ (e.symm f).1 * pauliLayerProb γ (e.symm f).2 *
        ∏ s : Site p, g s (pauliXor ((e.symm f).2 s) ((e.symm f).1 s)) =
      ∏ s : Site p, depolWeight γ (f s).1 * depolWeight γ (f s).2 * g s (pauliXor (f s).2 (f s).1) := by
    intro f
    simp only [pauliLayerProb, e, Equiv.coe_fn_symm_mk, ← Finset.prod_mul_distrib]
  simp_rw [hpt]
  rw [← Fintype.prod_sum (fun s (ab : Fin 4 × Fin 4) =>
    depolWeight γ ab.1 * depolWeight γ ab.2 * g s (pauliXor ab.2 ab.1))]
  refine Finset.prod_congr rfl fun s _ => Fintype.sum_prod_type _

/-- Exact layer-level factorization of pairwise expectations over `(E, E')`. -/
lemma sum_pathProb_pair_prod_layer {p ℓ : ℕ} (γ : ℝ) (f : Fin ℓ → (Site p → Fin 4) → ℝ) :
    (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
      pathProb γ E * pathProb γ E' * ∏ t : Fin ℓ, f t (pathXor E' E t)) =
    ∏ t : Fin ℓ, ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
      pauliLayerProb γ P * pauliLayerProb γ P' * f t (fun s => pauliXor (P' s) (P s)) := by
  let e : (ErrPath p ℓ × ErrPath p ℓ) ≃ (Fin ℓ → (Site p → Fin 4) × (Site p → Fin 4)) :=
    { toFun := fun q t => (q.1 t, q.2 t)
      invFun := fun f => (fun t => (f t).1, fun t => (f t).2)
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  rw [← Fintype.sum_prod_type', ← Equiv.sum_comp e.symm]
  have hpt : ∀ q : Fin ℓ → (Site p → Fin 4) × (Site p → Fin 4),
      pathProb γ (e.symm q).1 * pathProb γ (e.symm q).2 *
        ∏ t : Fin ℓ, f t (pathXor (e.symm q).2 (e.symm q).1 t) =
      ∏ t : Fin ℓ, pauliLayerProb γ (q t).1 * pauliLayerProb γ (q t).2 *
        f t (fun s => pauliXor ((q t).2 s) ((q t).1 s)) := by
    intro q
    simp only [pathProb, e, Equiv.coe_fn_symm_mk, ← Finset.prod_mul_distrib]
    rfl
  simp_rw [hpt]
  rw [← Fintype.prod_sum (fun t (PP : (Site p → Fin 4) × (Site p → Fin 4)) =>
    pauliLayerProb γ PP.1 * pauliLayerProb γ PP.2 * f t (fun s => pauliXor (PP.2 s) (PP.1 s)))]
  refine Finset.prod_congr rfl fun t _ => Fintype.sum_prod_type _

lemma sum_pauliLayerProb_pair_one {p : ℕ} (γ : ℝ) :
    (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4, pauliLayerProb γ P * pauliLayerProb γ P') = 1 := by
  rw [← Finset.sum_mul_sum, sum_pauliLayerProb, mul_one]

/-- Single-layer marginal probability that `Q t ≠ 0` is bounded by `n * pairDiffProb γ`. -/
lemma layer_diff_prob_le {p : ℕ} {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) :
    (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
      pauliLayerProb γ P * pauliLayerProb γ P' * (if (fun s => pauliXor (P' s) (P s)) ≠ 0 then (1 : ℝ) else 0)) ≤
    (siteCount p : ℝ) * pairDiffProb γ := by
  have hpt : ∀ P P' : Site p → Fin 4,
      (if (fun s => pauliXor (P' s) (P s)) ≠ 0 then (1 : ℝ) else 0) ≤
      ∑ s₀ : Site p, if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0 := by
    intro P P'
    by_cases h : (fun s => pauliXor (P' s) (P s)) = 0
    · simp only [h, ne_eq, not_true_eq_false, ↓reduceIte]
      exact Finset.sum_nonneg fun s _ => by split_ifs <;> norm_num
    · simp only [h, ne_eq, not_false_eq_true, ↓reduceIte]
      have hex : ∃ s₀ : Site p, pauliXor (P' s₀) (P s₀) ≠ 0 := by
        by_contra hall; push Not at hall; exact h (funext hall)
      rcases hex with ⟨s₀, hs₀⟩
      calc (1 : ℝ) = if pauliXor (P' s₀) (P s₀) ≠ 0 then 1 else 0 := by simp [hs₀]
        _ ≤ ∑ s : Site p, if pauliXor (P' s) (P s) ≠ 0 then (1 : ℝ) else 0 :=
            Finset.single_le_sum (f := fun s : Site p => if pauliXor (P' s) (P s) ≠ 0 then (1 : ℝ) else 0)
              (fun s _ => by split_ifs <;> norm_num) (Finset.mem_univ s₀)
  calc _ ≤ ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
        pauliLayerProb γ P * pauliLayerProb γ P' *
          ∑ s₀ : Site p, if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0 := by
        refine Finset.sum_le_sum fun P _ => Finset.sum_le_sum fun P' _ =>
          mul_le_mul_of_nonneg_left (hpt P P') (mul_nonneg (pauliLayerProb_nonneg hγ0 hγ1 P)
            (pauliLayerProb_nonneg hγ0 hγ1 P'))
    _ = ∑ s₀ : Site p, ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
          pauliLayerProb γ P * pauliLayerProb γ P' *
            (if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0) := by
        simp_rw [Finset.mul_sum]
        have hswap : ∀ P : Site p → Fin 4,
            (∑ P' : Site p → Fin 4, ∑ s₀ : Site p,
              pauliLayerProb γ P * pauliLayerProb γ P' * (if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0)) =
            ∑ s₀ : Site p, ∑ P' : Site p → Fin 4,
              pauliLayerProb γ P * pauliLayerProb γ P' * (if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0) :=
          fun _ => Finset.sum_comm
        simp_rw [hswap]; exact Finset.sum_comm
    _ = ∑ _s₀ : Site p, pairDiffProb γ := by
        refine Finset.sum_congr rfl fun s₀ _ => ?_
        have hprod : ∀ P P' : Site p → Fin 4,
            (if pauliXor (P' s₀) (P s₀) ≠ 0 then (1 : ℝ) else 0) =
            ∏ s : Site p, if s = s₀ then (if pauliXor (P' s) (P s) ≠ 0 then (1 : ℝ) else 0) else 1 := by
          intro P P'
          rw [Finset.prod_eq_single s₀]
          · simp
          · intro s _ hs; simp [hs]
          · intro h; exact absurd (Finset.mem_univ s₀) h
        simp_rw [hprod]
        rw [sum_pauliLayerProb_pair_prod_site γ (fun s a => if s = s₀ then (if a ≠ 0 then (1 : ℝ) else 0) else 1)]
        rw [Finset.prod_eq_single s₀]
        · simp only [↓reduceIte, mul_ite, mul_one, mul_zero]
          exact sum_depolWeight_pair_ne_zero γ
        · intro s _ hs
          simp only [hs, ↓reduceIte, mul_one]
          exact sum_depolWeight_pair_one γ
        · intro h; exact absurd (Finset.mem_univ s₀) h
    _ = (siteCount p : ℝ) * pairDiffProb γ := by
        simp [Finset.sum_const, nsmul_eq_mul]

/-- Single-layer weight-`≥ 2` probability is bounded by `n² * (pairDiffProb γ)²`. -/
lemma layer_weight_ge_two_prob_le {p : ℕ} {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) :
    (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
      pauliLayerProb γ P * pauliLayerProb γ P' *
        (if 2 ≤ (pauliSupp (fun s => pauliXor (P' s) (P s))).card then (1 : ℝ) else 0)) ≤
    ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
  have hpt : ∀ P P' : Site p → Fin 4,
      (if 2 ≤ (pauliSupp (fun s => pauliXor (P' s) (P s))).card then (1 : ℝ) else 0) ≤
      ∑ s₁ : Site p, ∑ s₂ ∈ Finset.univ.erase s₁,
        if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0 := by
    intro P P'
    by_cases h2 : 2 ≤ (pauliSupp (fun s => pauliXor (P' s) (P s))).card
    · simp only [h2, ↓reduceIte]
      obtain ⟨s₁, hs₁, s₂, hs₂, hne⟩ :=
        Finset.one_lt_card.mp (by omega : 1 < (pauliSupp (fun s => pauliXor (P' s) (P s))).card)
      have h1 : pauliXor (P' s₁) (P s₁) ≠ 0 := (Finset.mem_filter.mp hs₁).2
      have h2' : pauliXor (P' s₂) (P s₂) ≠ 0 := (Finset.mem_filter.mp hs₂).2
      have hs2_mem : s₂ ∈ Finset.univ.erase s₁ := Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_univ s₂⟩
      calc (1 : ℝ) = if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then 1 else 0 := by
            simp [h1, h2']
        _ ≤ ∑ s₂' ∈ Finset.univ.erase s₁,
              if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂') (P s₂') ≠ 0 then (1 : ℝ) else 0 :=
            Finset.single_le_sum
              (f := fun s₂' : Site p => if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂') (P s₂') ≠ 0 then (1 : ℝ) else 0)
              (fun _ _ => by split_ifs <;> norm_num) hs2_mem
        _ ≤ ∑ s₁' : Site p, ∑ s₂' ∈ Finset.univ.erase s₁',
              if pauliXor (P' s₁') (P s₁') ≠ 0 ∧ pauliXor (P' s₂') (P s₂') ≠ 0 then (1 : ℝ) else 0 :=
            Finset.single_le_sum
              (f := fun s₁' : Site p => ∑ s₂' ∈ Finset.univ.erase s₁',
                if pauliXor (P' s₁') (P s₁') ≠ 0 ∧ pauliXor (P' s₂') (P s₂') ≠ 0 then (1 : ℝ) else 0)
              (fun _ _ => Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num)
              (Finset.mem_univ s₁)
    · simp only [h2, ↓reduceIte]
      exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num
  have hpair : ∀ s₁ : Site p, ∀ s₂ ∈ Finset.univ.erase s₁,
      (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
        pauliLayerProb γ P * pauliLayerProb γ P' *
          (if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0)) =
      pairDiffProb γ ^ 2 := by
    intro s₁ s₂ hs₂
    have hne : s₂ ≠ s₁ := (Finset.mem_erase.mp hs₂).1
    have hprod : ∀ P P' : Site p → Fin 4,
        (if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0) =
        ∏ s : Site p, if s = s₁ ∨ s = s₂ then (if pauliXor (P' s) (P s) ≠ 0 then (1 : ℝ) else 0) else 1 := by
      intro P P'
      have hsub : ({s₁, s₂} : Finset (Site p)) ⊆ Finset.univ := Finset.subset_univ _
      rw [← Finset.prod_subset hsub]
      · rw [Finset.prod_pair hne.symm]
        by_cases h1 : pauliXor (P' s₁) (P s₁) ≠ 0 <;> by_cases h2 : pauliXor (P' s₂) (P s₂) ≠ 0 <;>
          simp [h1, h2]
      · intro s _ hs
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hs
        simp [hs.1, hs.2]
    simp_rw [hprod]
    rw [sum_pauliLayerProb_pair_prod_site γ
      (fun s a => if s = s₁ ∨ s = s₂ then (if a ≠ 0 then (1 : ℝ) else 0) else 1)]
    have hsub : ({s₁, s₂} : Finset (Site p)) ⊆ Finset.univ := Finset.subset_univ _
    rw [← Finset.prod_subset hsub]
    · rw [Finset.prod_pair hne.symm]
      simp only [true_or, or_true, ↓reduceIte, mul_ite, mul_one, mul_zero,
        sum_depolWeight_pair_ne_zero, sq]
    · intro s _ hs
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hs
      simp only [hs.1, hs.2, or_self, ↓reduceIte, mul_one]
      exact sum_depolWeight_pair_one γ
  calc _ ≤ ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
        pauliLayerProb γ P * pauliLayerProb γ P' *
          ∑ s₁ : Site p, ∑ s₂ ∈ Finset.univ.erase s₁,
            if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0 := by
        refine Finset.sum_le_sum fun P _ => Finset.sum_le_sum fun P' _ =>
          mul_le_mul_of_nonneg_left (hpt P P') (mul_nonneg (pauliLayerProb_nonneg hγ0 hγ1 P)
            (pauliLayerProb_nonneg hγ0 hγ1 P'))
    _ = ∑ s₁ : Site p, ∑ s₂ ∈ Finset.univ.erase s₁,
          ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
            pauliLayerProb γ P * pauliLayerProb γ P' *
              (if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0) := by
        have hswap1 : ∀ P : Site p → Fin 4,
            (∑ P' : Site p → Fin 4, pauliLayerProb γ P * pauliLayerProb γ P' *
              ∑ s₁ : Site p, ∑ s₂ ∈ Finset.univ.erase s₁,
                if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0) =
            ∑ s₁ : Site p, ∑ s₂ ∈ Finset.univ.erase s₁, ∑ P' : Site p → Fin 4,
              pauliLayerProb γ P * pauliLayerProb γ P' *
                (if pauliXor (P' s₁) (P s₁) ≠ 0 ∧ pauliXor (P' s₂) (P s₂) ≠ 0 then (1 : ℝ) else 0) := by
          intro P
          simp_rw [Finset.mul_sum]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun s₁ _ => Finset.sum_comm
        simp_rw [hswap1]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun s₁ _ => Finset.sum_comm
    _ = ∑ s₁ : Site p, ∑ _s₂ ∈ Finset.univ.erase s₁, pairDiffProb γ ^ 2 :=
        Finset.sum_congr rfl fun s₁ _ => Finset.sum_congr rfl fun s₂ hs₂ => hpair s₁ s₂ hs₂
    _ ≤ ∑ _s₁ : Site p, ∑ _s₂ : Site p, pairDiffProb γ ^ 2 := by
        refine Finset.sum_le_sum fun s₁ _ => Finset.sum_le_sum_of_subset_of_nonneg
          (Finset.erase_subset s₁ Finset.univ) (fun _ _ _ => sq_nonneg _)
    _ = ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
        simp [Finset.sum_const, nsmul_eq_mul]; ring

/-- Total bad-pair probability bound: for any `d_sep, K` and `0 ≤ γ ≤ 1`,
`p_bad ≤ exp(3γ n ℓ - (K + 1)) + (9/4)(γ n ℓ)² / ℓ + (3 (γ n ℓ) + (9/4)(γ n ℓ)²) * (d_sep / ℓ)` (for `ℓ ≥ 1`). -/
lemma bad_pair_prob_le {p ℓ : ℕ} (hℓ : 1 ≤ ℓ) {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1)
    (d_sep K : ℕ) :
    (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
      if E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E) then pathProb γ E * pathProb γ E' else 0) ≤
    Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ) - ((K : ℝ) + 1)) +
    (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 / (ℓ : ℝ) +
    (3 * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) + (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2) *
      ((d_sep : ℝ) / (ℓ : ℝ)) := by
  -- Decompose bad condition into 4 elementary events on `Q = pathXor E' E`:
  let ev1 : ErrPath p ℓ → Prop := fun Q => K < (activeLayers Q).card
  let ev2 : ErrPath p ℓ → Prop := fun Q => ∃ t : Fin ℓ, 2 ≤ (pauliSupp (Q t)).card
  let ev3 : ErrPath p ℓ → Prop := fun Q => ∃ t : Fin ℓ, Q t ≠ 0 ∧ (t.val + 1 < d_sep ∨ ℓ < t.val + 1 + d_sep)
  let ev4 : ErrPath p ℓ → Prop := fun Q =>
    ∃ t₁ : Fin ℓ, ∃ t₂ : Fin ℓ, t₁.val < t₂.val ∧ t₂.val - t₁.val < d_sep ∧ Q t₁ ≠ 0 ∧ Q t₂ ≠ 0
  have hcov : ∀ E E' : ErrPath p ℓ, E' ≠ E → ¬ IsGoodPath d_sep K (pathXor E' E) →
      ev1 (pathXor E' E) ∨ ev2 (pathXor E' E) ∨ ev3 (pathXor E' E) ∨ ev4 (pathXor E' E) := by
    intro E E' hne hng
    have hQ0 : pathXor E' E ≠ 0 := by
      intro h0; apply hne; funext t s
      have := congrFun (congrFun h0 t) s
      exact (pauliXor_eq_zero_iff (E' t s) (E t s)).mp this
    by_contra hnone
    dsimp only [ev1, ev2, ev3, ev4] at hnone
    push Not at hnone
    obtain ⟨hn1, hn2, hn3, hn4⟩ := hnone
    apply hng
    refine ⟨hQ0, hn1, ?_, ?_, ?_⟩
    · intro t ht
      have htne : pathXor E' E t ≠ 0 := (Finset.mem_filter.mp ht).2
      have hpos : 1 ≤ (pauliSupp (pathXor E' E t)).card := by
        apply Finset.card_pos.mpr
        by_contra hemp
        rw [Finset.not_nonempty_iff_eq_empty] at hemp
        apply htne; funext s; by_contra hs
        have : s ∈ pauliSupp (pathXor E' E t) := Finset.mem_filter.mpr ⟨Finset.mem_univ s, hs⟩
        rw [hemp] at this; exact Finset.notMem_empty s this
      have hlt2 : (pauliSupp (pathXor E' E t)).card < 2 := hn2 t
      omega
    · intro t ht
      have htne : pathXor E' E t ≠ 0 := (Finset.mem_filter.mp ht).2
      have h := hn3 t htne
      omega
    · intro t₁ ht₁ t₂ ht₂ hlt
      have ht1ne : pathXor E' E t₁ ≠ 0 := (Finset.mem_filter.mp ht₁).2
      have ht2ne : pathXor E' E t₂ ≠ 0 := (Finset.mem_filter.mp ht₂).2
      have h := hn4 t₁ t₂ hlt
      by_contra hlt_sep
      exact ht2ne (h (by omega) ht1ne)
  have hsplit : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        if E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E) then pathProb γ E * pathProb γ E' else 0) ≤
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' * (if ev1 (pathXor E' E) then 1 else 0)) +
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' * (if ev2 (pathXor E' E) then 1 else 0)) +
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' * (if ev3 (pathXor E' E) then 1 else 0)) +
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' * (if ev4 (pathXor E' E) then 1 else 0)) := by
    simp only [← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun E _ => Finset.sum_le_sum fun E' _ => ?_
    have hnn : 0 ≤ pathProb γ E * pathProb γ E' :=
      mul_nonneg (pathProb_nonneg hγ0 hγ1 E) (pathProb_nonneg hγ0 hγ1 E')
    have hnn1 : 0 ≤ pathProb γ E * pathProb γ E' * (if ev1 (pathXor E' E) then (1 : ℝ) else 0) :=
      mul_nonneg hnn (by split_ifs <;> norm_num)
    have hnn2 : 0 ≤ pathProb γ E * pathProb γ E' * (if ev2 (pathXor E' E) then (1 : ℝ) else 0) :=
      mul_nonneg hnn (by split_ifs <;> norm_num)
    have hnn3 : 0 ≤ pathProb γ E * pathProb γ E' * (if ev3 (pathXor E' E) then (1 : ℝ) else 0) :=
      mul_nonneg hnn (by split_ifs <;> norm_num)
    have hnn4 : 0 ≤ pathProb γ E * pathProb γ E' * (if ev4 (pathXor E' E) then (1 : ℝ) else 0) :=
      mul_nonneg hnn (by split_ifs <;> norm_num)
    by_cases hbad : E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E)
    · rw [ite_eq_left_iff.mpr fun hn => absurd hbad hn]
      rcases hcov E E' hbad.1 hbad.2 with h1 | h2 | h3 | h4
      · rw [ite_eq_left_iff.mpr fun hn => absurd h1 hn, mul_one]; linarith
      · rw [ite_eq_left_iff.mpr fun hn => absurd h2 hn, mul_one]; linarith
      · rw [ite_eq_left_iff.mpr fun hn => absurd h3 hn, mul_one]; linarith
      · rw [ite_eq_left_iff.mpr fun hn => absurd h4 hn, mul_one]; linarith
    · rw [ite_eq_right_iff.mpr fun hp => absurd hp hbad]
      linarith
  have hq_nn : 0 ≤ pairDiffProb γ := pairDiffProb_nonneg hγ0 hγ1
  have hq_le : pairDiffProb γ ≤ (3 / 2 : ℝ) * γ := pairDiffProb_le_three_halves
  have hℓpos : (0 : ℝ) < (ℓ : ℝ) := by exact_mod_cast (by omega : 0 < ℓ)
  -- Bound Event 1 via exponential Markov on total nonzero entries
  have hB1 : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if ev1 (pathXor E' E) then 1 else 0)) ≤
      Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ) - ((K : ℝ) + 1)) := by
    have hpt1 : ∀ Q : ErrPath p ℓ, (if ev1 Q then (1 : ℝ) else 0) ≤
        Real.exp (-((K : ℝ) + 1)) * ∏ t : Fin ℓ, ∏ s : Site p, if Q t s ≠ 0 then Real.exp 1 else 1 := by
      intro Q
      have hprod_eq : (∏ t : Fin ℓ, ∏ s : Site p, if Q t s ≠ 0 then Real.exp 1 else 1) =
          Real.exp (∑ t : Fin ℓ, ∑ s : Site p, if Q t s ≠ 0 then (1 : ℝ) else 0) := by
        rw [Real.exp_sum]
        refine Finset.prod_congr rfl fun t _ => ?_
        rw [Real.exp_sum]
        refine Finset.prod_congr rfl fun s _ => by split_ifs <;> simp
      rw [hprod_eq]
      by_cases h1 : ev1 Q
      · simp only [h1, ↓reduceIte]
        have hsum_ge : ((K : ℝ) + 1) ≤ ∑ t : Fin ℓ, ∑ s : Site p, if Q t s ≠ 0 then (1 : ℝ) else 0 := by
          have hK_le : ((K : ℝ) + 1) ≤ ((activeLayers Q).card : ℝ) := by
            have : K + 1 ≤ (activeLayers Q).card := h1
            exact_mod_cast this
          have hcard_le : ((activeLayers Q).card : ℝ) ≤
              ∑ t : Fin ℓ, ∑ s : Site p, if Q t s ≠ 0 then (1 : ℝ) else 0 := by
            have hcard_eq : ((activeLayers Q).card : ℝ) =
                ∑ t : Fin ℓ, if t ∈ activeLayers Q then (1 : ℝ) else 0 := by
              rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_one]
              congr 2; ext t; simp
            rw [hcard_eq]
            refine Finset.sum_le_sum fun t _ => ?_
            by_cases ht : t ∈ activeLayers Q
            · simp only [ht, ↓reduceIte]
              have htne : Q t ≠ 0 := (Finset.mem_filter.mp ht).2
              have hex : ∃ s₀ : Site p, Q t s₀ ≠ 0 := by
                by_contra hall; push Not at hall; exact htne (funext hall)
              rcases hex with ⟨s₀, hs₀⟩
              calc (1 : ℝ) = if Q t s₀ ≠ 0 then 1 else 0 := by simp [hs₀]
                _ ≤ ∑ s : Site p, if Q t s ≠ 0 then (1 : ℝ) else 0 :=
                    Finset.single_le_sum (f := fun s : Site p => if Q t s ≠ 0 then (1 : ℝ) else 0)
                      (fun _ _ => by split_ifs <;> norm_num) (Finset.mem_univ s₀)
            · simp only [ht, ↓reduceIte]
              exact Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num
          linarith
        rw [← Real.exp_add]
        have hge0 : 0 ≤ -((K : ℝ) + 1) + ∑ t : Fin ℓ, ∑ s : Site p, if Q t s ≠ 0 then (1 : ℝ) else 0 := by linarith
        simpa using Real.exp_le_exp.mpr hge0
      · simp only [h1, ↓reduceIte]; positivity
    have hmgf : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' *
            ∏ t : Fin ℓ, ∏ s : Site p, if pathXor E' E t s ≠ 0 then Real.exp 1 else 1) =
        (1 + pairDiffProb γ * (Real.exp 1 - 1)) ^ (siteCount p * ℓ) := by
      rw [sum_pathProb_pair_prod_layer γ (fun _ P => ∏ s : Site p, if P s ≠ 0 then Real.exp 1 else 1)]
      have hlayer : ∀ _t : Fin ℓ,
          (∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
            pauliLayerProb γ P * pauliLayerProb γ P' *
              ∏ s : Site p, if pauliXor (P' s) (P s) ≠ 0 then Real.exp 1 else 1) =
          (1 + pairDiffProb γ * (Real.exp 1 - 1)) ^ siteCount p := by
        intro _
        rw [sum_pauliLayerProb_pair_prod_site γ (fun _ a => if a ≠ 0 then Real.exp 1 else 1)]
        have hsite : ∀ _s : Site p,
            (∑ a : Fin 4, ∑ b : Fin 4,
              depolWeight γ a * depolWeight γ b * (if pauliXor b a ≠ 0 then Real.exp 1 else 1)) =
            1 + pairDiffProb γ * (Real.exp 1 - 1) := by
          intro _
          have hrew : ∀ a b : Fin 4,
              depolWeight γ a * depolWeight γ b * (if pauliXor b a ≠ 0 then Real.exp 1 else 1) =
              depolWeight γ a * depolWeight γ b +
                (if pauliXor b a ≠ 0 then depolWeight γ a * depolWeight γ b else 0) * (Real.exp 1 - 1) := by
            intro a b; by_cases h : pauliXor b a ≠ 0
            · simp [h]; ring
            · simp [h]
          simp_rw [hrew, Finset.sum_add_distrib, ← Finset.sum_mul,
            sum_depolWeight_pair_one, sum_depolWeight_pair_ne_zero]
        refine (Finset.prod_congr rfl fun s _ => hsite s).trans ?_
        rw [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
      refine (Finset.prod_congr rfl fun t _ => hlayer t).trans ?_
      rw [Finset.prod_const, Finset.card_univ, Fintype.card_fin, ← pow_mul]
    have hmgf_le : (1 + pairDiffProb γ * (Real.exp 1 - 1)) ^ (siteCount p * ℓ) ≤
        Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ)) := by
      have h1 : 1 + pairDiffProb γ * (Real.exp 1 - 1) ≤ Real.exp (pairDiffProb γ * (Real.exp 1 - 1)) := by
        linarith [Real.add_one_le_exp (pairDiffProb γ * (Real.exp 1 - 1))]
      have hnn1 : 0 ≤ 1 + pairDiffProb γ * (Real.exp 1 - 1) := by
        have : 1 ≤ Real.exp 1 := by linarith [Real.add_one_le_exp (1 : ℝ)]
        nlinarith
      have hpow := pow_le_pow_left₀ hnn1 h1 (siteCount p * ℓ)
      rw [← Real.exp_nat_mul] at hpow
      refine le_trans hpow (Real.exp_le_exp.mpr ?_)
      have he1 : Real.exp 1 - 1 ≤ 2 := by linarith [Real.exp_one_lt_d9]
      have he0 : 0 ≤ Real.exp 1 - 1 := by linarith [Real.add_one_le_exp (1 : ℝ)]
      have hprod_le : pairDiffProb γ * (Real.exp 1 - 1) ≤ 3 * γ := by nlinarith
      rw [Nat.cast_mul]
      have hmn : (0 : ℝ) ≤ (siteCount p : ℝ) * (ℓ : ℝ) := by positivity
      nlinarith
    calc _ ≤ ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' *
            (Real.exp (-((K : ℝ) + 1)) * ∏ t : Fin ℓ, ∏ s : Site p, if pathXor E' E t s ≠ 0 then Real.exp 1 else 1) :=
          Finset.sum_le_sum fun E _ => Finset.sum_le_sum fun E' _ =>
            mul_le_mul_of_nonneg_left (hpt1 (pathXor E' E))
              (mul_nonneg (pathProb_nonneg hγ0 hγ1 E) (pathProb_nonneg hγ0 hγ1 E'))
      _ = Real.exp (-((K : ℝ) + 1)) * (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
            pathProb γ E * pathProb γ E' *
              ∏ t : Fin ℓ, ∏ s : Site p, if pathXor E' E t s ≠ 0 then Real.exp 1 else 1) := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun E _ => ?_
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun E' _ => by ring
      _ ≤ Real.exp (-((K : ℝ) + 1)) * Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ)) := by
          rw [hmgf]; exact mul_le_mul_of_nonneg_left hmgf_le (le_of_lt (Real.exp_pos _))
      _ = Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ) - ((K : ℝ) + 1)) := by
          rw [← Real.exp_add]; congr 1; ring
  -- Bound Event 2 (some layer has weight ≥ 2)
  have hB2 : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if ev2 (pathXor E' E) then 1 else 0)) ≤
      (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 / (ℓ : ℝ) := by
    have hpt2 : ∀ Q : ErrPath p ℓ, (if ev2 Q then (1 : ℝ) else 0) ≤
        ∑ t : Fin ℓ, if 2 ≤ (pauliSupp (Q t)).card then (1 : ℝ) else 0 := by
      intro Q
      by_cases h : ev2 Q
      · simp only [h, ↓reduceIte]
        rcases h with ⟨t₀, ht₀⟩
        calc (1 : ℝ) = if 2 ≤ (pauliSupp (Q t₀)).card then 1 else 0 := by simp [ht₀]
          _ ≤ ∑ t : Fin ℓ, if 2 ≤ (pauliSupp (Q t)).card then (1 : ℝ) else 0 :=
              Finset.single_le_sum (f := fun t : Fin ℓ => if 2 ≤ (pauliSupp (Q t)).card then (1 : ℝ) else 0)
                (fun _ _ => by split_ifs <;> norm_num) (Finset.mem_univ t₀)
      · simp only [h, ↓reduceIte]
        exact Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num
    have hper_t : ∀ t₀ : Fin ℓ,
        (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' * (if 2 ≤ (pauliSupp (pathXor E' E t₀)).card then (1 : ℝ) else 0)) ≤
        ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
      intro t₀
      have hprod : ∀ Q : ErrPath p ℓ,
          (if 2 ≤ (pauliSupp (Q t₀)).card then (1 : ℝ) else 0) =
          ∏ t : Fin ℓ, if t = t₀ then (if 2 ≤ (pauliSupp (Q t)).card then (1 : ℝ) else 0) else 1 := by
        intro Q; rw [Finset.prod_eq_single t₀]
        · simp
        · intro t _ ht; simp [ht]
        · intro h; exact absurd (Finset.mem_univ t₀) h
      simp_rw [hprod]
      rw [sum_pathProb_pair_prod_layer γ
        (fun t P => if t = t₀ then (if 2 ≤ (pauliSupp P).card then (1 : ℝ) else 0) else 1)]
      rw [Finset.prod_eq_single t₀]
      · simp only [↓reduceIte]; exact layer_weight_ge_two_prob_le hγ0 hγ1
      · intro t _ ht; simp only [ht, ↓reduceIte, mul_one]; exact sum_pauliLayerProb_pair_one γ
      · intro h; exact absurd (Finset.mem_univ t₀) h
    calc _ ≤ ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' * ∑ t : Fin ℓ, if 2 ≤ (pauliSupp (pathXor E' E t)).card then (1 : ℝ) else 0 :=
          Finset.sum_le_sum fun E _ => Finset.sum_le_sum fun E' _ =>
            mul_le_mul_of_nonneg_left (hpt2 (pathXor E' E))
              (mul_nonneg (pathProb_nonneg hγ0 hγ1 E) (pathProb_nonneg hγ0 hγ1 E'))
      _ = ∑ t : Fin ℓ, ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
            pathProb γ E * pathProb γ E' * (if 2 ≤ (pauliSupp (pathXor E' E t)).card then (1 : ℝ) else 0) := by
          simp_rw [Finset.mul_sum]
          have hswap : ∀ E : ErrPath p ℓ,
              (∑ E' : ErrPath p ℓ, ∑ t : Fin ℓ,
                pathProb γ E * pathProb γ E' * (if 2 ≤ (pauliSupp (pathXor E' E t)).card then (1 : ℝ) else 0)) =
              ∑ t : Fin ℓ, ∑ E' : ErrPath p ℓ,
                pathProb γ E * pathProb γ E' * (if 2 ≤ (pauliSupp (pathXor E' E t)).card then (1 : ℝ) else 0) :=
            fun _ => Finset.sum_comm
          simp_rw [hswap]; exact Finset.sum_comm
      _ ≤ ∑ _t : Fin ℓ, ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := Finset.sum_le_sum fun t _ => hper_t t
      _ = (ℓ : ℝ) * ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by simp [Finset.sum_const, nsmul_eq_mul]
      _ ≤ (ℓ : ℝ) * ((siteCount p : ℝ) * ((3 / 2 : ℝ) * γ)) ^ 2 := by
          refine mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity)
            (mul_le_mul_of_nonneg_left hq_le (by positivity)) 2) (by positivity)
      _ = (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 / (ℓ : ℝ) := by
          field_simp [ne_of_gt hℓpos]; ring
  -- Helper: single-layer nonzero probability on full circuit
  have h1layer : ∀ t₀ : Fin ℓ,
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if pathXor E' E t₀ ≠ 0 then (1 : ℝ) else 0)) ≤
      (siteCount p : ℝ) * pairDiffProb γ := by
    intro t₀
    have hprod : ∀ Q : ErrPath p ℓ,
        (if Q t₀ ≠ 0 then (1 : ℝ) else 0) =
        ∏ t : Fin ℓ, if t = t₀ then (if Q t ≠ 0 then (1 : ℝ) else 0) else 1 := by
      intro Q; rw [Finset.prod_eq_single t₀]
      · simp
      · intro t _ ht; simp [ht]
      · intro h; exact absurd (Finset.mem_univ t₀) h
    simp_rw [hprod]
    rw [sum_pathProb_pair_prod_layer γ (fun t P => if t = t₀ then (if P ≠ 0 then (1 : ℝ) else 0) else 1)]
    rw [Finset.prod_eq_single t₀]
    · simp only [↓reduceIte]; exact layer_diff_prob_le hγ0 hγ1
    · intro t _ ht; simp only [ht, ↓reduceIte, mul_one]; exact sum_pauliLayerProb_pair_one γ
    · intro h; exact absurd (Finset.mem_univ t₀) h
  -- Helper: two-distinct-layers nonzero probability on full circuit
  have h2layers : ∀ t₁ t₂ : Fin ℓ, t₁ ≠ t₂ →
      (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if pathXor E' E t₁ ≠ 0 ∧ pathXor E' E t₂ ≠ 0 then (1 : ℝ) else 0)) ≤
      ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
    intro t₁ t₂ hne
    have hprod : ∀ Q : ErrPath p ℓ,
        (if Q t₁ ≠ 0 ∧ Q t₂ ≠ 0 then (1 : ℝ) else 0) =
        ∏ t : Fin ℓ, if t = t₁ ∨ t = t₂ then (if Q t ≠ 0 then (1 : ℝ) else 0) else 1 := by
      intro Q
      have hsub : ({t₁, t₂} : Finset (Fin ℓ)) ⊆ Finset.univ := Finset.subset_univ _
      rw [← Finset.prod_subset hsub]
      · rw [Finset.prod_pair hne]
        by_cases h1 : Q t₁ ≠ 0 <;> by_cases h2 : Q t₂ ≠ 0 <;> simp [h1, h2]
      · intro t _ ht
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at ht
        simp [ht.1, ht.2]
    simp_rw [hprod]
    rw [sum_pathProb_pair_prod_layer γ (fun t P => if t = t₁ ∨ t = t₂ then (if P ≠ 0 then (1 : ℝ) else 0) else 1)]
    have hsub : ({t₁, t₂} : Finset (Fin ℓ)) ⊆ Finset.univ := Finset.subset_univ _
    rw [← Finset.prod_subset hsub]
    · rw [Finset.prod_pair hne]
      simp only [true_or, or_true, ↓reduceIte]
      have h1 := layer_diff_prob_le (p := p) hγ0 hγ1
      have hnn : 0 ≤ ∑ P : Site p → Fin 4, ∑ P' : Site p → Fin 4,
          pauliLayerProb γ P * pauliLayerProb γ P' *
            (if (fun s => pauliXor (P' s) (P s)) ≠ 0 then (1 : ℝ) else 0) :=
        Finset.sum_nonneg fun P _ => Finset.sum_nonneg fun P' _ =>
          mul_nonneg (mul_nonneg (pauliLayerProb_nonneg hγ0 hγ1 P) (pauliLayerProb_nonneg hγ0 hγ1 P'))
            (by split_ifs <;> norm_num)
      rw [sq]; exact mul_le_mul h1 h1 hnn (by positivity)
    · intro t _ ht
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at ht
      simp only [ht.1, ht.2, or_self, ↓reduceIte, mul_one]
      exact sum_pauliLayerProb_pair_one γ
  -- Bound Event 3 (boundary layers)
  have hB3 : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if ev3 (pathXor E' E) then 1 else 0)) ≤
      3 * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) * ((d_sep : ℝ) / (ℓ : ℝ)) := by
    let S_bdry : Finset (Fin ℓ) := Finset.univ.filter (fun t => t.val + 1 < d_sep ∨ ℓ < t.val + 1 + d_sep)
    have hcard_bdry : S_bdry.card ≤ 2 * d_sep := by
      let S1 : Finset (Fin ℓ) := Finset.univ.filter (fun t => t.val + 1 < d_sep)
      let S2 : Finset (Fin ℓ) := Finset.univ.filter (fun t => ℓ < t.val + 1 + d_sep)
      have hsub : S_bdry ⊆ S1 ∪ S2 := by
        intro t ht
        rcases (Finset.mem_filter.mp ht).2 with h1 | h2
        · exact Finset.mem_union_left _ (Finset.mem_filter.mpr ⟨Finset.mem_univ t, h1⟩)
        · exact Finset.mem_union_right _ (Finset.mem_filter.mpr ⟨Finset.mem_univ t, h2⟩)
      have h1 : S1.card ≤ d_sep := by
        by_cases hd0 : d_sep = 0
        · have hemp : S1 = ∅ := Finset.eq_empty_iff_forall_notMem.mpr fun t ht => by
            have := (Finset.mem_filter.mp ht).2; omega
          simp [hemp, hd0]
        · have hcard_inj : S1.card ≤ (Finset.univ : Finset (Fin d_sep)).card := by
            refine Finset.card_le_card_of_injOn
              (fun t => if h : t.val < d_sep then ⟨t.val, h⟩ else ⟨0, by omega⟩)
              (fun _ _ => Finset.mem_univ _) ?_
            intro a ha b hb hab
            have ha' : a.val < d_sep := by have := (Finset.mem_filter.mp ha).2; omega
            have hb' : b.val < d_sep := by have := (Finset.mem_filter.mp hb).2; omega
            simp only [ha', hb', ↓reduceDIte] at hab
            exact Fin.ext (Fin.mk.inj hab)
          simpa using hcard_inj
      have h2 : S2.card ≤ d_sep := by
        by_cases hd0 : d_sep = 0
        · have hemp : S2 = ∅ := Finset.eq_empty_iff_forall_notMem.mpr fun t ht => by
            have := (Finset.mem_filter.mp ht).2; have := t.isLt; omega
          simp [hemp, hd0]
        · have hcard_inj : S2.card ≤ (Finset.univ : Finset (Fin d_sep)).card := by
            refine Finset.card_le_card_of_injOn
              (fun t => if h : ℓ - 1 - t.val < d_sep then ⟨ℓ - 1 - t.val, h⟩ else ⟨0, by omega⟩)
              (fun _ _ => Finset.mem_univ _) ?_
            intro a ha b hb hab
            have ha' : ℓ - 1 - a.val < d_sep := by have := (Finset.mem_filter.mp ha).2; have := a.isLt; omega
            have hb' : ℓ - 1 - b.val < d_sep := by have := (Finset.mem_filter.mp hb).2; have := b.isLt; omega
            simp only [ha', hb', ↓reduceDIte] at hab
            have hval := congrArg Fin.val hab
            dsimp at hval
            have := a.isLt; have := b.isLt
            exact Fin.ext (by omega)
          simpa using hcard_inj
      calc S_bdry.card ≤ (S1 ∪ S2).card := Finset.card_le_card hsub
        _ ≤ S1.card + S2.card := Finset.card_union_le S1 S2
        _ ≤ 2 * d_sep := by omega
    have hpt3 : ∀ Q : ErrPath p ℓ, (if ev3 Q then (1 : ℝ) else 0) ≤
        ∑ t ∈ S_bdry, if Q t ≠ 0 then (1 : ℝ) else 0 := by
      intro Q
      by_cases h : ev3 Q
      · simp only [h, ↓reduceIte]
        rcases h with ⟨t₀, ht₀, hbd⟩
        have hmem : t₀ ∈ S_bdry := Finset.mem_filter.mpr ⟨Finset.mem_univ t₀, hbd⟩
        calc (1 : ℝ) = if Q t₀ ≠ 0 then 1 else 0 := by simp [ht₀]
          _ ≤ ∑ t ∈ S_bdry, if Q t ≠ 0 then (1 : ℝ) else 0 :=
              Finset.single_le_sum (f := fun t : Fin ℓ => if Q t ≠ 0 then (1 : ℝ) else 0)
                (fun _ _ => by split_ifs <;> norm_num) hmem
      · simp only [h, ↓reduceIte]
        exact Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num
    calc _ ≤ ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' * ∑ t ∈ S_bdry, if pathXor E' E t ≠ 0 then (1 : ℝ) else 0 :=
          Finset.sum_le_sum fun E _ => Finset.sum_le_sum fun E' _ =>
            mul_le_mul_of_nonneg_left (hpt3 (pathXor E' E))
              (mul_nonneg (pathProb_nonneg hγ0 hγ1 E) (pathProb_nonneg hγ0 hγ1 E'))
      _ = ∑ t ∈ S_bdry, ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
            pathProb γ E * pathProb γ E' * (if pathXor E' E t ≠ 0 then (1 : ℝ) else 0) := by
          simp_rw [Finset.mul_sum]
          have hswap : ∀ E : ErrPath p ℓ,
              (∑ E' : ErrPath p ℓ, ∑ t ∈ S_bdry,
                pathProb γ E * pathProb γ E' * (if pathXor E' E t ≠ 0 then (1 : ℝ) else 0)) =
              ∑ t ∈ S_bdry, ∑ E' : ErrPath p ℓ,
                pathProb γ E * pathProb γ E' * (if pathXor E' E t ≠ 0 then (1 : ℝ) else 0) :=
            fun _ => Finset.sum_comm
          simp_rw [hswap]; exact Finset.sum_comm
      _ ≤ ∑ _t ∈ S_bdry, (siteCount p : ℝ) * pairDiffProb γ := Finset.sum_le_sum fun t _ => h1layer t
      _ = (S_bdry.card : ℝ) * ((siteCount p : ℝ) * pairDiffProb γ) := by simp [Finset.sum_const, nsmul_eq_mul]
      _ ≤ (2 * (d_sep : ℝ)) * ((siteCount p : ℝ) * ((3 / 2 : ℝ) * γ)) := by
          have hc : (S_bdry.card : ℝ) ≤ 2 * (d_sep : ℝ) := by exact_mod_cast hcard_bdry
          exact mul_le_mul hc (mul_le_mul_of_nonneg_left hq_le (by positivity)) (by positivity) (by positivity)
      _ = 3 * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) * ((d_sep : ℝ) / (ℓ : ℝ)) := by
          field_simp [ne_of_gt hℓpos]
  -- Bound Event 4 (close pairs of active layers)
  have hB4 : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
        pathProb γ E * pathProb γ E' * (if ev4 (pathXor E' E) then 1 else 0)) ≤
      (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 * ((d_sep : ℝ) / (ℓ : ℝ)) := by
    let closeSet : Fin ℓ → Finset (Fin ℓ) := fun t₁ =>
      Finset.univ.filter (fun t₂ => t₁.val < t₂.val ∧ t₂.val - t₁.val < d_sep)
    have hcard_close : ∀ t₁ : Fin ℓ, (closeSet t₁).card ≤ d_sep := by
      intro t₁
      by_cases hd0 : d_sep = 0
      · have hemp : closeSet t₁ = ∅ := Finset.eq_empty_iff_forall_notMem.mpr fun t₂ ht₂ => by
          have := (Finset.mem_filter.mp ht₂).2; omega
        simp [hemp, hd0]
      · have hcard_inj : (closeSet t₁).card ≤ (Finset.univ : Finset (Fin d_sep)).card := by
          refine Finset.card_le_card_of_injOn
            (fun t₂ => if h : t₂.val - t₁.val < d_sep then ⟨t₂.val - t₁.val, h⟩ else ⟨0, by omega⟩)
            (fun _ _ => Finset.mem_univ _) ?_
          intro a ha b hb hab
          have ha' := (Finset.mem_filter.mp ha).2
          have hb' := (Finset.mem_filter.mp hb).2
          simp only [ha'.2, hb'.2, ↓reduceDIte] at hab
          have hval := congrArg Fin.val hab; dsimp at hval
          exact Fin.ext (by omega)
        simpa using hcard_inj
    have hpt4 : ∀ Q : ErrPath p ℓ, (if ev4 Q then (1 : ℝ) else 0) ≤
        ∑ t₁ : Fin ℓ, ∑ t₂ ∈ closeSet t₁, if Q t₁ ≠ 0 ∧ Q t₂ ≠ 0 then (1 : ℝ) else 0 := by
      intro Q
      by_cases h : ev4 Q
      · simp only [h, ↓reduceIte]
        rcases h with ⟨t₁, t₂, hlt, hdiff, h1, h2⟩
        have hmem : t₂ ∈ closeSet t₁ := Finset.mem_filter.mpr ⟨Finset.mem_univ t₂, hlt, hdiff⟩
        calc (1 : ℝ) = if Q t₁ ≠ 0 ∧ Q t₂ ≠ 0 then 1 else 0 := by simp [h1, h2]
          _ ≤ ∑ t₂' ∈ closeSet t₁, if Q t₁ ≠ 0 ∧ Q t₂' ≠ 0 then (1 : ℝ) else 0 :=
              Finset.single_le_sum (f := fun t₂' : Fin ℓ => if Q t₁ ≠ 0 ∧ Q t₂' ≠ 0 then (1 : ℝ) else 0)
                (fun _ _ => by split_ifs <;> norm_num) hmem
          _ ≤ ∑ t₁' : Fin ℓ, ∑ t₂' ∈ closeSet t₁', if Q t₁' ≠ 0 ∧ Q t₂' ≠ 0 then (1 : ℝ) else 0 :=
              Finset.single_le_sum
                (f := fun t₁' : Fin ℓ => ∑ t₂' ∈ closeSet t₁', if Q t₁' ≠ 0 ∧ Q t₂' ≠ 0 then (1 : ℝ) else 0)
                (fun _ _ => Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num)
                (Finset.mem_univ t₁)
      · simp only [h, ↓reduceIte]
        exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => by split_ifs <;> norm_num
    calc _ ≤ ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
          pathProb γ E * pathProb γ E' *
            ∑ t₁ : Fin ℓ, ∑ t₂ ∈ closeSet t₁, if pathXor E' E t₁ ≠ 0 ∧ pathXor E' E t₂ ≠ 0 then (1 : ℝ) else 0 :=
          Finset.sum_le_sum fun E _ => Finset.sum_le_sum fun E' _ =>
            mul_le_mul_of_nonneg_left (hpt4 (pathXor E' E))
              (mul_nonneg (pathProb_nonneg hγ0 hγ1 E) (pathProb_nonneg hγ0 hγ1 E'))
      _ = ∑ t₁ : Fin ℓ, ∑ t₂ ∈ closeSet t₁,
            ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
              pathProb γ E * pathProb γ E' *
                (if pathXor E' E t₁ ≠ 0 ∧ pathXor E' E t₂ ≠ 0 then (1 : ℝ) else 0) := by
          have hswap1 : ∀ E : ErrPath p ℓ,
              (∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' *
                ∑ t₁ : Fin ℓ, ∑ t₂ ∈ closeSet t₁,
                  if pathXor E' E t₁ ≠ 0 ∧ pathXor E' E t₂ ≠ 0 then (1 : ℝ) else 0) =
              ∑ t₁ : Fin ℓ, ∑ t₂ ∈ closeSet t₁, ∑ E' : ErrPath p ℓ,
                pathProb γ E * pathProb γ E' *
                  (if pathXor E' E t₁ ≠ 0 ∧ pathXor E' E t₂ ≠ 0 then (1 : ℝ) else 0) := by
            intro E; simp_rw [Finset.mul_sum]; rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun t₁ _ => Finset.sum_comm
          simp_rw [hswap1]; rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun t₁ _ => Finset.sum_comm
      _ ≤ ∑ t₁ : Fin ℓ, ∑ _t₂ ∈ closeSet t₁, ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
          refine Finset.sum_le_sum fun t₁ _ => Finset.sum_le_sum fun t₂ ht₂ => ?_
          have hne : t₁ ≠ t₂ := fun h => by
            have := (Finset.mem_filter.mp ht₂).2.1; rw [h] at this; exact lt_irrefl _ this
          exact h2layers t₁ t₂ hne
      _ = ∑ t₁ : Fin ℓ, ((closeSet t₁).card : ℝ) * ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 := by
          simp [Finset.sum_const, nsmul_eq_mul]
      _ ≤ ∑ _t₁ : Fin ℓ, (d_sep : ℝ) * ((siteCount p : ℝ) * ((3 / 2 : ℝ) * γ)) ^ 2 := by
          refine Finset.sum_le_sum fun t₁ _ => ?_
          have hc : ((closeSet t₁).card : ℝ) ≤ (d_sep : ℝ) := by exact_mod_cast hcard_close t₁
          have hsq : ((siteCount p : ℝ) * pairDiffProb γ) ^ 2 ≤ ((siteCount p : ℝ) * ((3 / 2 : ℝ) * γ)) ^ 2 :=
            pow_le_pow_left₀ (by positivity) (mul_le_mul_of_nonneg_left hq_le (by positivity)) 2
          exact mul_le_mul hc hsq (by positivity) (by positivity)
      _ = (ℓ : ℝ) * ((d_sep : ℝ) * ((siteCount p : ℝ) * ((3 / 2 : ℝ) * γ)) ^ 2) := by
          simp [Finset.sum_const, nsmul_eq_mul]
      _ = (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 * ((d_sep : ℝ) / (ℓ : ℝ)) := by
          field_simp [ne_of_gt hℓpos]; ring
  linarith

/-! #### 3. Elementary Probability Helpers (Weighted Cauchy-Schwarz, `L¹ ≤ √L²`, Chebyshev) -/

/-- Weighted finite-sum `L²` inequality on `circuitLaw`. -/
lemma integral_weighted_sum_sq_le {p ℓ : ℕ} {ι : Type} (s : Finset ι)
    (a : ι → ℝ) (ha : ∀ i ∈ s, 0 ≤ a i)
    (f : ι → Circuit p ℓ → ℝ) (hf : ∀ i ∈ s, Continuous (f i))
    {B : ℝ} (hB : ∀ i ∈ s,
      (∫ U : Circuit p ℓ, (f i U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ B) :
    (∫ U : Circuit p ℓ, (∑ i ∈ s, a i * f i U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤
      (∑ i ∈ s, a i) ^ 2 * B := by
  have hpt : ∀ U : Circuit p ℓ,
      (∑ i ∈ s, a i * f i U) ^ 2 ≤ (∑ i ∈ s, a i) * ∑ i ∈ s, a i * (f i U) ^ 2 := by
    intro U
    have hcs := Finset.sum_mul_sq_le_sq_mul_sq s (fun i => Real.sqrt (a i)) (fun i => Real.sqrt (a i) * f i U)
    have h1 : (∑ i ∈ s, Real.sqrt (a i) * (Real.sqrt (a i) * f i U)) = ∑ i ∈ s, a i * f i U :=
      Finset.sum_congr rfl fun i hi => by
        rw [← mul_assoc, Real.mul_self_sqrt (ha i hi)]
    have h2 : (∑ i ∈ s, Real.sqrt (a i) ^ 2) = ∑ i ∈ s, a i :=
      Finset.sum_congr rfl fun i hi => Real.sq_sqrt (ha i hi)
    have h3 : (∑ i ∈ s, (Real.sqrt (a i) * f i U) ^ 2) = ∑ i ∈ s, a i * (f i U) ^ 2 :=
      Finset.sum_congr rfl fun i hi => by rw [mul_pow, Real.sq_sqrt (ha i hi)]
    rwa [h1, h2, h3] at hcs
  have hintL : Integrable (fun U : Circuit p ℓ => (∑ i ∈ s, a i * f i U) ^ 2)
      (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
    ((continuous_finsetSum s fun i hi => continuous_const.mul (hf i hi)).pow 2).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  have hint_term : ∀ i ∈ s, Integrable (fun U : Circuit p ℓ => a i * (f i U) ^ 2)
      (circuitLaw p ℓ : Measure (Circuit p ℓ)) := fun i hi =>
    (continuous_const.mul ((hf i hi).pow 2)).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  have hintR : Integrable (fun U : Circuit p ℓ => (∑ i ∈ s, a i) * ∑ i ∈ s, a i * (f i U) ^ 2)
      (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
    (integrable_finsetSum s hint_term).const_mul _
  calc _ ≤ ∫ U : Circuit p ℓ, (∑ i ∈ s, a i) * ∑ i ∈ s, a i * (f i U) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) := integral_mono hintL hintR hpt
    _ = (∑ i ∈ s, a i) * ∑ i ∈ s, a i *
          ∫ U : Circuit p ℓ, (f i U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) := by
        rw [integral_const_mul, integral_finsetSum s hint_term]
        congr 1; refine Finset.sum_congr rfl fun i _ => integral_const_mul (a i) _
    _ ≤ (∑ i ∈ s, a i) * ∑ i ∈ s, a i * B := by
        refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun i hi =>
          mul_le_mul_of_nonneg_left (hB i hi) (ha i hi)) (Finset.sum_nonneg ha)
    _ = (∑ i ∈ s, a i) ^ 2 * B := by rw [← Finset.sum_mul, sq, mul_assoc]

/-- Elementary `L¹ ≤ √(L²)` on the probability space `circuitLaw p ℓ`. -/
lemma integral_abs_le_sqrt_sq {p ℓ : ℕ} (g : Circuit p ℓ → ℝ) (hg : Continuous g)
    {B : ℝ}
    (hL2 : (∫ U : Circuit p ℓ, (g U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ B) :
    (∫ U : Circuit p ℓ, |g U| ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ Real.sqrt B := by
  let μ : Measure (Circuit p ℓ) := (circuitLaw p ℓ : Measure (Circuit p ℓ))
  let I : ℝ := ∫ U : Circuit p ℓ, |g U| ∂μ
  have hI_nn : 0 ≤ I := integral_nonneg fun U => abs_nonneg (g U)
  have hint_abs : Integrable (fun U => |g U|) μ :=
    hg.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hint_sq : Integrable (fun U => (g U) ^ 2) μ :=
    (hg.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hcs : 0 ≤ ∫ U : Circuit p ℓ, (|g U| - I) ^ 2 ∂μ := integral_nonneg fun U => sq_nonneg _
  have hexp : (fun U : Circuit p ℓ => (|g U| - I) ^ 2) =
      fun U => (g U) ^ 2 - 2 * I * |g U| + I ^ 2 := by
    funext U; rw [sub_sq, sq_abs]; ring
  have hint_sub : Integrable (fun U : Circuit p ℓ => (g U) ^ 2 - 2 * I * |g U|) μ :=
    hint_sq.sub (hint_abs.const_mul (2 * I))
  rw [hexp, integral_add hint_sub (integrable_const _),
    integral_sub hint_sq (hint_abs.const_mul (2 * I)), integral_const_mul, integral_const] at hcs
  have hprob : μ.real Set.univ = 1 := by simp [μ, Measure.real]
  rw [smul_eq_mul, hprob, one_mul] at hcs
  have hsq_le : I ^ 2 ≤ B := by
    have : I ^ 2 ≤ ∫ U : Circuit p ℓ, (g U) ^ 2 ∂μ := by nlinarith
    exact le_trans this hL2
  exact Real.le_sqrt_of_sq_le hsq_le

/-- Elementary Chebyshev/Markov bound on `circuitLaw p ℓ`. -/
lemma measure_abs_gt_le_L2 {p ℓ : ℕ} (g : Circuit p ℓ → ℝ) (hg : Continuous g)
    {t : ℝ} (ht : 0 < t) {B : ℝ}
    (hL2 : (∫ U : Circuit p ℓ, (g U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ B) :
    (circuitLaw p ℓ : Measure (Circuit p ℓ)) {U | t < |g U|} ≤ ENNReal.ofReal (B / t ^ 2) := by
  let μ : Measure (Circuit p ℓ) := (circuitLaw p ℓ : Measure (Circuit p ℓ))
  let S : Set (Circuit p ℓ) := {U | t < |g U|}
  have hS : MeasurableSet S := (isOpen_lt continuous_const hg.abs).measurableSet
  have hint1 : Integrable (S.indicator (fun _ => t ^ 2)) μ := (integrable_const (t ^ 2)).indicator hS
  have hint2 : Integrable (fun U => (g U) ^ 2) μ :=
    (hg.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hle : ∀ U : Circuit p ℓ, S.indicator (fun _ => t ^ 2) U ≤ (g U) ^ 2 := by
    intro U
    by_cases hU : U ∈ S
    · rw [Set.indicator_of_mem hU]
      have hgt : t < |g U| := hU
      have : t ^ 2 ≤ |g U| ^ 2 := pow_le_pow_left₀ (le_of_lt ht) (le_of_lt hgt) 2
      rwa [sq_abs] at this
    · rw [Set.indicator_of_notMem hU]; exact sq_nonneg _
  have hint_le := integral_mono hint1 hint2 hle
  rw [integral_indicator_const _ hS, smul_eq_mul] at hint_le
  have hreal : (μ S).toReal ≤ B / t ^ 2 := by
    rw [le_div_iff₀ (pow_pos ht 2)]
    exact le_trans hint_le hL2
  rw [← ENNReal.ofReal_toReal (measure_ne_top μ S)]
  exact ENNReal.ofReal_le_ofReal hreal

/-! #### 4. Lower Bound on `w` and Asymptotic Decay Lemmas -/

lemma pow_48_49_34_le_half : (48 / 49 : ℝ) ^ 34 ≤ 1 / 2 := by norm_num

lemma weight_sq_lower_bound {p ℓ : ℕ} {γ : ℝ} (hγ0 : 0 ≤ γ) (hγ6 : γ ≤ 1 / 6) :
    Real.exp (-2 * γ * (siteCount p : ℝ) * (ℓ : ℝ)) ≤
      ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ) := by
  have h1 : Real.exp (-2 * γ) ≤ (1 + 3 * (1 - γ) ^ 2) / 4 := by
    have hexp : 1 + 2 * γ ≤ Real.exp (2 * γ) := by linarith [Real.add_one_le_exp (2 * γ)]
    have hprod : 1 ≤ (1 + 2 * γ) * ((1 + 3 * (1 - γ) ^ 2) / 4) := by
      have hcube : 0 ≤ γ * γ ^ 2 := mul_nonneg hγ0 (sq_nonneg γ)
      nlinarith
    have hnn : 0 ≤ (1 + 3 * (1 - γ) ^ 2) / 4 := by nlinarith
    have hprod2 : 1 ≤ Real.exp (2 * γ) * ((1 + 3 * (1 - γ) ^ 2) / 4) :=
      le_trans hprod (mul_le_mul_of_nonneg_right hexp hnn)
    rw [show -2 * γ = -(2 * γ) by ring, Real.exp_neg]
    calc (Real.exp (2 * γ))⁻¹ = (Real.exp (2 * γ))⁻¹ * 1 := (mul_one _).symm
      _ ≤ (Real.exp (2 * γ))⁻¹ * (Real.exp (2 * γ) * ((1 + 3 * (1 - γ) ^ 2) / 4)) :=
          mul_le_mul_of_nonneg_left hprod2 (le_of_lt (inv_pos.mpr (Real.exp_pos _)))
      _ = (1 + 3 * (1 - γ) ^ 2) / 4 := by
          rw [← mul_assoc, inv_mul_cancel₀ (ne_of_gt (Real.exp_pos _)), one_mul]
  have hpow := pow_le_pow_left₀ (le_of_lt (Real.exp_pos _)) h1 (siteCount p * ℓ)
  rw [← Real.exp_nat_mul] at hpow
  convert hpow using 2
  push_cast; ring

/-! #### 5. Fixed-Circuit Concentration Core and Main Theorem -/

/-- Fixed-circuit concentration core: given `w ≥ 2 w₀`, `p_bad ≤ 4 ε`, and `2√v_diag + √v_good ≤ (δ/20) w₀`,
proves `0 < m` and the Chebyshev/Markov upper bound on `{|collisionExcess γ U - m| > δ m}`. -/
lemma concentration_fixed_circuit {p ℓ d_sep K : ℕ} (hp : 2 ≤ p) (hdsep : 1 ≤ d_sep)
    {γ δ w₀ ε : ℝ} (hγ0 : 0 ≤ γ) (hγ1 : γ ≤ 1) (hδ0 : 0 < δ) (hδ1 : δ < 1)
    (hw₀ : 0 < w₀) (hε_def : ε = δ * w₀ / 100)
    (hw_ge : 2 * w₀ ≤ ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ))
    (hpbad_le : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
      if E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E) then pathProb γ E * pathProb γ E' else 0) ≤ 4 * ε)
    {v_diag v_good : ℝ}
    (hvdiag_def : v_diag = 4 / (2 : ℝ) ^ siteCount p +
      2 * ((2 : ℝ) ^ siteCount p) ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2))
    (hvgood_def : v_good =
      2 * ((2 : ℝ) ^ siteCount p) ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) +
      (6 + 192 * (2 : ℝ) ^ K) * (16 / 25 : ℝ) ^ d_sep +
      (34 + 768 * (2 : ℝ) ^ K) / (2 : ℝ) ^ siteCount p)
    (hsqrt_small : 2 * Real.sqrt v_diag + Real.sqrt v_good ≤ (δ / 20) * w₀) :
    let m := meanExcess p ℓ γ
    let t₀ := (δ / 8) * w₀
    0 < m ∧
      (circuitLaw p ℓ : Measure (Circuit p ℓ))
        {U | |collisionExcess γ U - m| > δ * m} ≤
        ENNReal.ofReal (v_diag / t₀ ^ 2 + v_good / t₀ ^ 2 + v_diag) := by
  intro m t₀
  have ht₀ : 0 < t₀ := by dsimp only [t₀]; positivity
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hD_ge : 4 ≤ D := by
    have h2 : 2 ≤ siteCount p := by dsimp only [siteCount]; omega
    calc (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
      _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) h2
  have hD_pos : 0 < D := by linarith
  let μ_diag : ℝ := (D - 1) / (D + 1)
  have hμ_ge : 1 / 2 ≤ μ_diag := by dsimp only [μ_diag]; rw [le_div_iff₀ (by linarith)]; linarith
  have hμ_le : μ_diag ≤ 1 := by dsimp only [μ_diag]; rw [div_le_one (by linarith)]; linarith
  have hvdiag_nn : 0 ≤ v_diag := by rw [hvdiag_def]; positivity
  have hvgood_nn : 0 ≤ v_good := by rw [hvgood_def]; positivity
  let w : ℝ := ∑ E : ErrPath p ℓ, pathProb γ E ^ 2
  have hw_eq : w = ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ) := sum_pathProb_sq γ
  have hw_ge2 : 2 * w₀ ≤ w := by rwa [hw_eq]
  have hwμ_ge : w₀ ≤ w * μ_diag := by
    calc w₀ = (2 * w₀) * (1 / 2 : ℝ) := by ring
      _ ≤ w * μ_diag := mul_le_mul hw_ge2 hμ_ge (by norm_num) (by linarith)
  have hw_le1 : w ≤ 1 := by
    calc w = ∑ E : ErrPath p ℓ, pathProb γ E * pathProb γ E :=
          Finset.sum_congr rfl fun E _ => sq _
      _ ≤ ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ, pathProb γ E * pathProb γ E' :=
          Finset.sum_le_sum fun E _ =>
            Finset.single_le_sum (fun E' _ => mul_nonneg (pathProb_nonneg hγ0 hγ1 E)
              (pathProb_nonneg hγ0 hγ1 E')) (Finset.mem_univ E)
      _ = 1 := by rw [← Finset.sum_mul_sum, sum_pathProb, mul_one]
  let s_good : Finset (ErrPath p ℓ × ErrPath p ℓ) :=
    Finset.univ.filter (fun q => IsGoodPath d_sep K (pathXor q.2 q.1))
  let s_bad : Finset (ErrPath p ℓ × ErrPath p ℓ) :=
    Finset.univ.filter (fun q => q.2 ≠ q.1 ∧ ¬ IsGoodPath d_sep K (pathXor q.2 q.1))
  let S_diag : Circuit p ℓ → ℝ := fun U =>
    ∑ E : ErrPath p ℓ, pathProb γ E ^ 2 * pairExcess E E U
  let S_good : Circuit p ℓ → ℝ := fun U =>
    ∑ q ∈ s_good, (pathProb γ q.1 * pathProb γ q.2) * pairExcess q.1 q.2 U
  let S_bad : Circuit p ℓ → ℝ := fun U =>
    ∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * pairExcess q.1 q.2 U
  let R_bad : Circuit p ℓ → ℝ := fun U =>
    ∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * |pairExcess q.1 q.2 U|
  let p_good : ℝ := ∑ q ∈ s_good, pathProb γ q.1 * pathProb γ q.2
  let p_bad : ℝ := ∑ q ∈ s_bad, pathProb γ q.1 * pathProb γ q.2
  have hpbad_eq : p_bad = ∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
      if E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E) then pathProb γ E * pathProb γ E' else 0 := by
    dsimp only [p_bad, s_bad]; rw [Finset.sum_filter, Fintype.sum_prod_type]
  have hpbad_le' : p_bad ≤ 4 * ε := hpbad_eq.symm ▸ hpbad_le
  have hdecomp : ∀ U : Circuit p ℓ, collisionExcess γ U = S_diag U + S_good U + S_bad U := by
    intro U
    rw [collisionExcess_eq_path_sum, ← Fintype.sum_prod_type']
    let s_diag : Finset (ErrPath p ℓ × ErrPath p ℓ) := Finset.univ.filter (fun q => q.2 = q.1)
    have hdisj1 : Disjoint s_diag s_good := by
      rw [Finset.disjoint_left]; intro q h1 h2
      have heq : q.2 = q.1 := (Finset.mem_filter.mp h1).2
      have hg : IsGoodPath d_sep K (pathXor q.2 q.1) := (Finset.mem_filter.mp h2).2
      rw [heq, pathXor_self] at hg; exact hg.1 rfl
    have hdisj2 : Disjoint (s_diag ∪ s_good) s_bad := by
      rw [Finset.disjoint_left]; intro q h1 h2
      obtain ⟨hne, hng⟩ := (Finset.mem_filter.mp h2).2
      rcases Finset.mem_union.mp h1 with hd | hg
      · exact hne (Finset.mem_filter.mp hd).2
      · exact hng (Finset.mem_filter.mp hg).2
    have huniv : (Finset.univ : Finset (ErrPath p ℓ × ErrPath p ℓ)) = (s_diag ∪ s_good) ∪ s_bad := by
      ext q; simp only [Finset.mem_univ, Finset.mem_union, Finset.mem_filter, true_and, true_iff,
        s_diag, s_good, s_bad]
      by_cases h1 : q.2 = q.1
      · left; left; exact h1
      · by_cases h2 : IsGoodPath d_sep K (pathXor q.2 q.1)
        · left; right; exact h2
        · right; exact ⟨h1, h2⟩
    have hsum_all := Finset.sum_union hdisj2 (f := fun q : ErrPath p ℓ × ErrPath p ℓ =>
      pathProb γ q.1 * pathProb γ q.2 * pairExcess q.1 q.2 U)
    rw [← huniv, Finset.sum_union hdisj1] at hsum_all
    rw [hsum_all]; congr 2
    dsimp only [S_diag, s_diag]
    rw [Finset.sum_filter, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun E _ => ?_
    rw [Finset.sum_eq_single E]
    · simp [sq]
    · intro E' _ hne; simp [hne]
    · intro h; exact absurd (Finset.mem_univ E) h
  have hSbad_le : ∀ U : Circuit p ℓ, |S_bad U| ≤ R_bad U := by
    intro U
    calc |S_bad U| ≤ ∑ q ∈ s_bad, |(pathProb γ q.1 * pathProb γ q.2) * pairExcess q.1 q.2 U| :=
          Finset.abs_sum_le_sum_abs _ _
      _ = R_bad U := Finset.sum_congr rfl fun q _ => by
          rw [abs_mul, abs_of_nonneg (mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2))]
  have hpgood_le1 : p_good ≤ 1 := by
    calc p_good ≤ ∑ q : ErrPath p ℓ × ErrPath p ℓ, pathProb γ q.1 * pathProb γ q.2 :=
          Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) fun q _ _ =>
            mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2)
      _ = 1 := by rw [Fintype.sum_prod_type, ← Finset.sum_mul_sum, sum_pathProb, mul_one]
  have hpbad_nn : 0 ≤ p_bad := Finset.sum_nonneg fun q _ =>
    mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2)
  have hpbad_le1 : p_bad ≤ 1 := by
    calc p_bad ≤ ∑ q : ErrPath p ℓ × ErrPath p ℓ, pathProb γ q.1 * pathProb γ q.2 :=
          Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) fun q _ _ =>
            mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2)
      _ = 1 := by rw [Fintype.sum_prod_type, ← Finset.sum_mul_sum, sum_pathProb, mul_one]
  -- `L²` bounds
  have hdiag_E : ∀ E : ErrPath p ℓ,
      (∫ U : Circuit p ℓ, (pairExcess E E U - μ_diag) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ v_diag := by
    intro E
    rw [integral_pairExcess_left_absorb E E (fun x : ℝ => (x - μ_diag) ^ 2)
      ((continuous_id.sub continuous_const).pow 2), pathXor_self, hvdiag_def]
    exact diag_second_moment_bound hp ℓ
  have hL2_diag : (∫ U : Circuit p ℓ, (S_diag U - w * μ_diag) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ v_diag := by
    have hrew : ∀ U : Circuit p ℓ, S_diag U - w * μ_diag =
        ∑ E : ErrPath p ℓ, pathProb γ E ^ 2 * (pairExcess E E U - μ_diag) := by
      intro U; dsimp only [S_diag, w]
      rw [Finset.sum_mul, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun E _ => by ring
    simp_rw [hrew]
    have h1 := integral_weighted_sum_sq_le (Finset.univ : Finset (ErrPath p ℓ))
      (fun E => pathProb γ E ^ 2) (fun E _ => sq_nonneg _)
      (fun E U => pairExcess E E U - μ_diag)
      (fun E _ => (continuous_pairExcess E E).sub continuous_const)
      (fun E _ => hdiag_E E)
    have hwsq : w ^ 2 ≤ 1 := by
      have hw0 : 0 ≤ w := Finset.sum_nonneg fun E _ => sq_nonneg _
      nlinarith only [hw0, hw_le1]
    exact le_trans h1 (by nlinarith only [hwsq, hvdiag_nn])
  have hL2_good : (∫ U : Circuit p ℓ, (S_good U) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ v_good := by
    have h1 := integral_weighted_sum_sq_le s_good
      (fun q => pathProb γ q.1 * pathProb γ q.2)
      (fun q _ => mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2))
      (fun q U => pairExcess q.1 q.2 U)
      (fun q _ => continuous_pairExcess q.1 q.2)
      (B := v_good)
      (fun q hq => by
        rw [integral_pairExcess_left_absorb q.1 q.2 (fun x => x ^ 2) (continuous_id.pow 2), hvgood_def]
        exact good_offdiag_second_moment_bound hp hdsep (Finset.mem_filter.mp hq).2)
    have hpsq : p_good ^ 2 ≤ 1 := by
      have hpg0 : 0 ≤ p_good := Finset.sum_nonneg fun q _ =>
        mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2)
      nlinarith only [hpg0, hpgood_le1]
    exact le_trans h1 (by nlinarith only [hpsq, hvgood_nn])
  let badExcess : Circuit p ℓ → ℝ := fun U => max 0 (R_bad U - 4 * p_bad)
  have hcont_Sdiag : Continuous S_diag :=
    continuous_finsetSum _ fun E _ => continuous_const.mul (continuous_pairExcess E E)
  have hcont_Sgood : Continuous S_good :=
    continuous_finsetSum _ fun q _ => continuous_const.mul (continuous_pairExcess q.1 q.2)
  have hcont_Rbad : Continuous R_bad :=
    continuous_finsetSum _ fun q _ => continuous_const.mul (continuous_pairExcess q.1 q.2).abs
  have hcont_badEx : Continuous badExcess :=
    continuous_const.max (hcont_Rbad.sub continuous_const)
  have hL2_bad : (∫ U : Circuit p ℓ, (badExcess U) ^ 2
        ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ p_bad ^ 2 * v_diag := by
    let f_bad : (ErrPath p ℓ × ErrPath p ℓ) → Circuit p ℓ → ℝ := fun q U =>
      (max 0 (pairExcess q.1 q.1 U - 3) + max 0 (pairExcess q.2 q.2 U - 3)) / 2
    have hpt_bad : ∀ U : Circuit p ℓ,
        (badExcess U) ^ 2 ≤ (∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * f_bad q U) ^ 2 := by
      intro U
      have hle : badExcess U ≤ ∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * f_bad q U := by
        have hsum_nn : 0 ≤ ∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * f_bad q U :=
          Finset.sum_nonneg fun q _ => mul_nonneg
            (mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2))
            (div_nonneg (add_nonneg (le_max_left _ _) (le_max_left _ _)) (by norm_num))
        refine max_le hsum_nn ?_
        have hR_le : R_bad U ≤ 4 * p_bad + ∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * f_bad q U := by
          dsimp only [R_bad, p_bad]
          rw [Finset.mul_sum, ← Finset.sum_add_distrib]
          refine Finset.sum_le_sum fun q _ => ?_
          have hnn := mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2)
          have habs := abs_pairExcess_le q.1 q.2 U
          have hm1 : pairExcess q.1 q.1 U ≤ 3 + max 0 (pairExcess q.1 q.1 U - 3) := by
            linarith [le_max_right (0 : ℝ) (pairExcess q.1 q.1 U - 3)]
          have hm2 : pairExcess q.2 q.2 U ≤ 3 + max 0 (pairExcess q.2 q.2 U - 3) := by
            linarith [le_max_right (0 : ℝ) (pairExcess q.2 q.2 U - 3)]
          have hpt_q : |pairExcess q.1 q.2 U| ≤ 4 + f_bad q U := by
            dsimp only [f_bad]; linarith only [habs, hm1, hm2]
          nlinarith only [hnn, hpt_q]
        linarith only [hR_le]
      exact pow_le_pow_left₀ (le_max_left _ _) hle 2
    have hf_cont : ∀ q ∈ s_bad, Continuous (f_bad q) := fun q _ =>
      ((continuous_const.max ((continuous_pairExcess q.1 q.1).sub continuous_const)).add
        (continuous_const.max ((continuous_pairExcess q.2 q.2).sub continuous_const))).div_const 2
    have hf_L2 : ∀ q ∈ s_bad,
        (∫ U : Circuit p ℓ, (f_bad q U) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) ≤ v_diag := by
      intro q hq
      have hpt_q : ∀ U : Circuit p ℓ,
          (f_bad q U) ^ 2 ≤ ((pairExcess q.1 q.1 U - μ_diag) ^ 2 + (pairExcess q.2 q.2 U - μ_diag) ^ 2) / 2 := by
        intro U
        have hm_le : ∀ E : ErrPath p ℓ, (max 0 (pairExcess E E U - 3)) ^ 2 ≤ (pairExcess E E U - μ_diag) ^ 2 := by
          intro E
          by_cases h3 : pairExcess E E U ≤ 3
          · rw [max_eq_left (by linarith), zero_pow (by norm_num)]; exact sq_nonneg _
          · rw [max_eq_right (by linarith)]
            exact pow_le_pow_left₀ (by linarith) (by linarith only [hμ_le]) 2
        have h1 := hm_le q.1
        have h2 := hm_le q.2
        dsimp only [f_bad]
        nlinarith only [h1, h2, sq_nonneg (max 0 (pairExcess q.1 q.1 U - 3) - max 0 (pairExcess q.2 q.2 U - 3))]
      have hintL : Integrable (fun U => (f_bad q U) ^ 2) (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
        ((hf_cont q hq).pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
      have hint1 : Integrable (fun U => (pairExcess q.1 q.1 U - μ_diag) ^ 2)
          (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
        (((continuous_pairExcess q.1 q.1).sub continuous_const).pow 2).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      have hint2 : Integrable (fun U => (pairExcess q.2 q.2 U - μ_diag) ^ 2)
          (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
        (((continuous_pairExcess q.2 q.2).sub continuous_const).pow 2).integrable_of_hasCompactSupport
          (HasCompactSupport.of_compactSpace _)
      calc _ ≤ ∫ U : Circuit p ℓ, ((pairExcess q.1 q.1 U - μ_diag) ^ 2 + (pairExcess q.2 q.2 U - μ_diag) ^ 2) / 2
            ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
          integral_mono hintL ((hint1.add hint2).div_const 2) hpt_q
        _ = ((∫ U, (pairExcess q.1 q.1 U - μ_diag) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ))) +
             (∫ U, (pairExcess q.2 q.2 U - μ_diag) ^ 2 ∂(circuitLaw p ℓ : Measure (Circuit p ℓ)))) / 2 := by
          rw [integral_div, integral_add hint1 hint2]
        _ ≤ (v_diag + v_diag) / 2 := by linarith only [hdiag_E q.1, hdiag_E q.2]
        _ = v_diag := by ring
    have hint_badEx : Integrable (fun U => (badExcess U) ^ 2) (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
      (hcont_badEx.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hint_sum : Integrable (fun U => (∑ q ∈ s_bad, (pathProb γ q.1 * pathProb γ q.2) * f_bad q U) ^ 2)
        (circuitLaw p ℓ : Measure (Circuit p ℓ)) :=
      ((continuous_finsetSum s_bad fun q hq => continuous_const.mul (hf_cont q hq)).pow 2).integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _)
    exact le_trans (integral_mono hint_badEx hint_sum hpt_bad)
      (integral_weighted_sum_sq_le s_bad (fun q => pathProb γ q.1 * pathProb γ q.2)
        (fun q _ => mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2))
        f_bad hf_cont hf_L2)
  -- Mean deviation: `|m - w * μ_diag| ≤ (δ / 4) * w₀`
  let μ : Measure (Circuit p ℓ) := (circuitLaw p ℓ : Measure (Circuit p ℓ))
  have hmean_dev : |m - w * μ_diag| ≤ (δ / 4) * w₀ := by
    have hcont_C : Continuous (collisionExcess (p := p) (depth := ℓ) γ) := by
      have : collisionExcess (p := p) (depth := ℓ) γ = fun U => S_diag U + S_good U + S_bad U := funext hdecomp
      rw [this]
      exact (hcont_Sdiag.add hcont_Sgood).add
        (continuous_finsetSum _ fun q _ => continuous_const.mul (continuous_pairExcess q.1 q.2))
    have hint_C : Integrable (collisionExcess (p := p) (depth := ℓ) γ) μ :=
      hcont_C.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have h1 : m - w * μ_diag = ∫ U : Circuit p ℓ, (collisionExcess γ U - w * μ_diag) ∂μ := by
      dsimp only [m, meanExcess]
      rw [integral_sub hint_C (integrable_const _), integral_const, smul_eq_mul]
      have hprob : μ.real Set.univ = 1 := by simp [μ, Measure.real]
      rw [hprob, one_mul]
    have h2 : |m - w * μ_diag| ≤ ∫ U : Circuit p ℓ, |collisionExcess γ U - w * μ_diag| ∂μ := by
      rw [h1]; exact abs_integral_le_integral_abs
    have hpt_dev : ∀ U : Circuit p ℓ,
        |collisionExcess γ U - w * μ_diag| ≤
        |S_diag U - w * μ_diag| + |S_good U| + (4 * p_bad + |badExcess U|) := by
      intro U
      have hd := hdecomp U
      have hR : R_bad U ≤ 4 * p_bad + |badExcess U| := by
        have h1' : R_bad U - 4 * p_bad ≤ badExcess U := le_max_right _ _
        have h2' : badExcess U ≤ |badExcess U| := le_abs_self _
        linarith only [h1', h2']
      have h3' : |S_bad U| ≤ R_bad U := hSbad_le U
      have htri : |collisionExcess γ U - w * μ_diag| ≤
          |S_diag U - w * μ_diag| + |S_good U| + |S_bad U| := by
        have heq : collisionExcess γ U - w * μ_diag = (S_diag U - w * μ_diag) + S_good U + S_bad U := by
          rw [hd]; ring
        rw [heq]
        exact le_trans (abs_add_le _ _) (add_le_add (abs_add_le _ _) le_rfl)
      linarith only [htri, h3', hR]
    have hint_L : Integrable (fun U => |collisionExcess γ U - w * μ_diag|) μ :=
      (hcont_C.sub continuous_const).abs.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hint_1 : Integrable (fun U => |S_diag U - w * μ_diag|) μ :=
      (hcont_Sdiag.sub continuous_const).abs.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hint_2 : Integrable (fun U => |S_good U|) μ :=
      hcont_Sgood.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have hint_3 : Integrable (fun U => |badExcess U|) μ :=
      hcont_badEx.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    have h3 : (∫ U : Circuit p ℓ, |collisionExcess γ U - w * μ_diag| ∂μ) ≤
        (∫ U, |S_diag U - w * μ_diag| ∂μ) + (∫ U, |S_good U| ∂μ) +
        (4 * p_bad + ∫ U, |badExcess U| ∂μ) := by
      have hint_12 : Integrable (fun U => |S_diag U - w * μ_diag| + |S_good U|) μ := hint_1.add hint_2
      have hint_34 : Integrable (fun U => 4 * p_bad + |badExcess U|) μ := (integrable_const (4 * p_bad)).add hint_3
      have hmono := integral_mono hint_L (hint_12.add hint_34) hpt_dev
      change (∫ U : Circuit p ℓ, |collisionExcess γ U - w * μ_diag| ∂μ) ≤
        ∫ U : Circuit p ℓ, (|S_diag U - w * μ_diag| + |S_good U|) + (4 * p_bad + |badExcess U|) ∂μ at hmono
      rw [integral_add hint_12 hint_34, integral_add hint_1 hint_2,
        integral_add (integrable_const (4 * p_bad)) hint_3, integral_const, smul_eq_mul] at hmono
      have hprob : μ.real Set.univ = 1 := by simp [μ, Measure.real]
      rw [hprob, one_mul] at hmono
      exact hmono
    have hI1 : (∫ U, |S_diag U - w * μ_diag| ∂μ) ≤ Real.sqrt v_diag :=
      integral_abs_le_sqrt_sq (fun U => S_diag U - w * μ_diag) (hcont_Sdiag.sub continuous_const) hL2_diag
    have hI2 : (∫ U, |S_good U| ∂μ) ≤ Real.sqrt v_good :=
      integral_abs_le_sqrt_sq S_good hcont_Sgood hL2_good
    have hI3 : (∫ U, |badExcess U| ∂μ) ≤ Real.sqrt v_diag := by
      have hL2' : (∫ U, (badExcess U) ^ 2 ∂μ) ≤ v_diag := by
        have hpb2 : p_bad ^ 2 ≤ 1 := by nlinarith only [hpbad_nn, hpbad_le1]
        exact le_trans hL2_bad (by nlinarith only [hpb2, hvdiag_nn])
      exact integral_abs_le_sqrt_sq badExcess hcont_badEx hL2'
    have h4p : 4 * p_bad ≤ (16 / 100 : ℝ) * (δ * w₀) := by
      have h1 : 4 * ε = (4 / 100 : ℝ) * (δ * w₀) := by rw [hε_def]; ring
      linarith only [hpbad_le', h1]
    have hring1 : (δ / 20) * w₀ = (5 / 100 : ℝ) * (δ * w₀) := by ring
    have hring2 : (δ / 4) * w₀ = (25 / 100 : ℝ) * (δ * w₀) := by ring
    have hdw_nn : 0 ≤ δ * w₀ := by positivity
    linarith only [h2, h3, hI1, hI2, hI3, hsqrt_small, h4p, hring1, hring2, hdw_nn]
  have hm_ge : (3 / 4 : ℝ) * w₀ ≤ m := by
    have h := (abs_le.mp hmean_dev).1
    nlinarith only [h, hwμ_ge, hw₀, hδ1]
  have hm_pos : 0 < m := by linarith only [hm_ge, hw₀]
  refine ⟨hm_pos, ?_⟩
  let E₁ : Set (Circuit p ℓ) := {U | t₀ < |S_diag U - w * μ_diag|}
  let E₂ : Set (Circuit p ℓ) := {U | t₀ < |S_good U|}
  let E₃ : Set (Circuit p ℓ) := {U | 5 * p_bad < R_bad U}
  have hsub : {U : Circuit p ℓ | |collisionExcess γ U - m| > δ * m} ⊆ E₁ ∪ E₂ ∪ E₃ := by
    intro U hU
    by_contra hnot
    simp only [Set.mem_union, not_or, E₁, E₂, E₃, Set.mem_ofPred_eq, not_lt] at hnot
    obtain ⟨⟨h1, h2⟩, h3⟩ := hnot
    have hδm : (3 / 4 : ℝ) * δ * w₀ ≤ δ * m := by nlinarith only [hm_ge, hδ0]
    have h5p : 5 * p_bad ≤ (δ / 4) * w₀ := by
      have h1' : 4 * ε = (4 / 100 : ℝ) * (δ * w₀) := by rw [hε_def]; ring
      have h2' : (δ / 4) * w₀ = (25 / 100 : ℝ) * (δ * w₀) := by ring
      have hdw_nn : 0 ≤ δ * w₀ := by positivity
      linarith only [hpbad_le', h1', h2', hdw_nn]
    have htri : |collisionExcess γ U - m| ≤
        |S_diag U - w * μ_diag| + |S_good U| + R_bad U + |m - w * μ_diag| := by
      have heq : collisionExcess γ U - m =
          (S_diag U - w * μ_diag) + S_good U + S_bad U - (m - w * μ_diag) := by
        rw [hdecomp U]; ring
      rw [heq]
      have h1' := abs_sub ((S_diag U - w * μ_diag) + S_good U + S_bad U) (m - w * μ_diag)
      have h2' := abs_add_le ((S_diag U - w * μ_diag) + S_good U) (S_bad U)
      have h3' := abs_add_le (S_diag U - w * μ_diag) (S_good U)
      have h4' := hSbad_le U
      linarith only [h1', h2', h3', h4']
    have hgt : δ * m < |collisionExcess γ U - m| := hU
    dsimp only [t₀] at h1 h2
    have hring_t : (3 / 4 : ℝ) * δ * w₀ = (δ / 8) * w₀ + (δ / 8) * w₀ + (δ / 4) * w₀ + (δ / 4) * w₀ := by ring
    linarith only [hgt, hδm, htri, h1, h2, h3, h5p, hmean_dev, hring_t]
  have hμ1 : μ E₁ ≤ ENNReal.ofReal (v_diag / t₀ ^ 2) :=
    measure_abs_gt_le_L2 (fun U => S_diag U - w * μ_diag) (hcont_Sdiag.sub continuous_const) ht₀ hL2_diag
  have hμ2 : μ E₂ ≤ ENNReal.ofReal (v_good / t₀ ^ 2) :=
    measure_abs_gt_le_L2 S_good hcont_Sgood ht₀ hL2_good
  have hμ3 : μ E₃ ≤ ENNReal.ofReal v_diag := by
    by_cases hp0 : p_bad = 0
    · have hemp : E₃ = ∅ := by
        ext U; simp only [E₃, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false, not_lt, hp0, mul_zero]
        have hzero : ∀ q ∈ s_bad, pathProb γ q.1 * pathProb γ q.2 = 0 :=
          (Finset.sum_eq_zero_iff_of_nonneg (fun q _ =>
            mul_nonneg (pathProb_nonneg hγ0 hγ1 q.1) (pathProb_nonneg hγ0 hγ1 q.2))).mp hp0
        have hR0 : R_bad U = 0 := Finset.sum_eq_zero fun q hq => by rw [hzero q hq, zero_mul]
        linarith only [hR0]
      rw [hemp, measure_empty]; exact bot_le
    · have hp_pos : 0 < p_bad := lt_of_le_of_ne hpbad_nn (Ne.symm hp0)
      have hsub3 : E₃ ⊆ {U | p_bad < |badExcess U|} := by
        intro U hU
        have hgt : 5 * p_bad < R_bad U := hU
        have hb : p_bad < badExcess U := by
          dsimp only [badExcess]; exact lt_of_lt_of_le (by linarith only [hgt]) (le_max_right _ _)
        exact lt_of_lt_of_le hb (le_abs_self _)
      have hmark := measure_abs_gt_le_L2 badExcess hcont_badEx hp_pos hL2_bad
      have hsimp : p_bad ^ 2 * v_diag / p_bad ^ 2 = v_diag :=
        mul_div_cancel_left₀ v_diag (pow_ne_zero 2 (ne_of_gt hp_pos))
      rw [hsimp] at hmark
      exact le_trans (measure_mono hsub3) hmark
  calc μ {U | |collisionExcess γ U - m| > δ * m}
      ≤ μ (E₁ ∪ E₂ ∪ E₃) := measure_mono hsub
    _ ≤ μ (E₁ ∪ E₂) + μ E₃ := measure_union_le _ _
    _ ≤ μ E₁ + μ E₂ + μ E₃ := add_le_add (measure_union_le _ _) le_rfl
    _ ≤ ENNReal.ofReal (v_diag / t₀ ^ 2) + ENNReal.ofReal (v_good / t₀ ^ 2) + ENNReal.ofReal v_diag :=
        add_le_add (add_le_add hμ1 hμ2) hμ3
    _ = ENNReal.ofReal (v_diag / t₀ ^ 2 + v_good / t₀ ^ 2 + v_diag) := by
        rw [← ENNReal.ofReal_add (by positivity) (by positivity),
          ← ENNReal.ofReal_add (by positivity) hvdiag_nn]

/-- Main concentration theorem inside `NoisyBrickwork` (wrapped at top level below). -/
theorem exponential_concentration_weak_noise_aux :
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
                  ENNReal.ofReal (Real.exp (-β * siteCount p)) := by
  intro a b ha hab
  have hb : 0 < b := lt_of_lt_of_le ha hab
  refine ⟨1600, by norm_num, ?_⟩
  intro c hc δ hδ0 hδ1
  let w₀ : ℝ := (1 / 2 : ℝ) * Real.exp (-2 * b)
  have hw₀ : 0 < w₀ := by positivity
  let ε : ℝ := δ * w₀ / 100
  have hε : 0 < ε := by positivity
  let K : ℕ := Nat.ceil (3 * b + Real.log (1 / ε))
  let κ : ℝ := min (1 / 2 : ℝ) (ε * c / (6 * b * (b + 1)))
  have hκ : 0 < κ := lt_min (by norm_num) (by positivity)
  have hκ_le : κ ≤ ε * c / (6 * b * (b + 1)) := min_le_right _ _
  let β : ℝ := min (Real.log 2 / 2) ((κ / 4) * Real.log (25 / 16))
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hlog25 : 0 < Real.log (25 / 16 : ℝ) := Real.log_pos (by norm_num)
  have hβ : 0 < β := lt_min (by positivity) (by positivity)
  let t₀ : ℝ := (δ / 8) * w₀
  have ht₀ : 0 < t₀ := by positivity
  let C_const : ℝ := 42 + 960 * (2 : ℝ) ^ K
  have hC_const : 0 < C_const := by positivity
  let C_tot : ℝ := (1 + 2 / t₀ ^ 2) * C_const
  have hC_tot : 0 < C_tot := by positivity
  let M_mean : ℝ := max 1 (9 * C_const / ((δ / 20) * w₀) ^ 2)
  have hM_mean : 1 ≤ M_mean := le_max_left _ _
  let N : ℕ := max 6
    (max (Nat.ceil (6 * b))
      (max (Nat.ceil (2 / κ))
        (max (K + 1)
          (max (Nat.ceil ((9 / 4 : ℝ) * b ^ 2 / ε))
            (max (Nat.ceil (Real.log (max 1 C_tot) / β))
              (Nat.ceil (Real.log M_mean / (2 * β))))))))
  refine ⟨β, hβ, N, ?_⟩
  intro p hN γ hγ0 hγ1 ℓ _haℓ hbℓ m
  have hN1 : 6 ≤ siteCount p := le_trans (le_max_left _ _) hN
  have hN2 : Nat.ceil (6 * b) ≤ siteCount p :=
    le_trans (le_trans (le_max_left _ _) (le_max_right _ _)) hN
  have hN3 : Nat.ceil (2 / κ) ≤ siteCount p :=
    le_trans (le_trans (le_max_left _ _) (le_trans (le_max_right _ _) (le_max_right _ _))) hN
  have hN4 : K + 1 ≤ siteCount p :=
    le_trans (le_trans (le_max_left _ _) (le_trans (le_max_right _ _)
      (le_trans (le_max_right _ _) (le_max_right _ _)))) hN
  have hN5 : Nat.ceil ((9 / 4 : ℝ) * b ^ 2 / ε) ≤ siteCount p :=
    le_trans (le_trans (le_max_left _ _) (le_trans (le_max_right _ _)
      (le_trans (le_max_right _ _) (le_trans (le_max_right _ _) (le_max_right _ _))))) hN
  have hN6 : Nat.ceil (Real.log (max 1 C_tot) / β) ≤ siteCount p :=
    le_trans (le_trans (le_max_left _ _) (le_trans (le_max_right _ _)
      (le_trans (le_max_right _ _) (le_trans (le_max_right _ _)
        (le_trans (le_max_right _ _) (le_max_right _ _)))))) hN
  have hN7 : Nat.ceil (Real.log M_mean / (2 * β)) ≤ siteCount p :=
    le_trans (le_trans (le_max_right _ _) (le_trans (le_max_right _ _)
      (le_trans (le_max_right _ _) (le_trans (le_max_right _ _)
        (le_trans (le_max_right _ _) (le_max_right _ _)))))) hN
  have hp : 2 ≤ p := by dsimp only [siteCount] at hN1; omega
  have hγ1' : γ ≤ 1 := le_of_lt hγ1
  have hn_pos : (0 : ℝ) < (siteCount p : ℝ) := by exact_mod_cast (by omega : 0 < siteCount p)
  have hℓ_ge_cn : c * (siteCount p : ℝ) ≤ (ℓ : ℝ) := Nat.le_ceil _
  have hℓ_ge_1600n : 1600 * siteCount p ≤ ℓ := by
    have h1 : (1600 * (siteCount p : ℝ)) ≤ (ℓ : ℝ) := by nlinarith only [hc, hn_pos, hℓ_ge_cn]
    exact_mod_cast h1
  have hℓ_pos : 1 ≤ ℓ := by omega
  have hℓ_rpos : (0 : ℝ) < (ℓ : ℝ) := by exact_mod_cast (by omega : 0 < ℓ)
  have hγ6 : γ ≤ 1 / 6 := by
    have h6b : 6 * b ≤ (siteCount p : ℝ) := le_trans (Nat.le_ceil _) (by exact_mod_cast hN2)
    have h1 : (1 : ℝ) ≤ (ℓ : ℝ) := by exact_mod_cast hℓ_pos
    have h2 : 6 * b ≤ (siteCount p : ℝ) * (ℓ : ℝ) := by nlinarith only [h6b, h1, hb]
    have hbℓ' : γ * ((siteCount p : ℝ) * (ℓ : ℝ)) ≤ b := by
      have hassoc : γ * ((siteCount p : ℝ) * (ℓ : ℝ)) = γ * (siteCount p : ℝ) * (ℓ : ℝ) := by ring
      linarith only [hbℓ, hassoc]
    have hmul : γ * (6 * b) ≤ γ * ((siteCount p : ℝ) * (ℓ : ℝ)) := mul_le_mul_of_nonneg_left h2 hγ0
    nlinarith only [hmul, hbℓ', hb]
  have hw_ge : 2 * w₀ ≤ ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ) := by
    have h2w0 : 2 * w₀ = Real.exp (-2 * b) := by dsimp only [w₀]; ring
    rw [h2w0]
    calc Real.exp (-2 * b) ≤ Real.exp (-2 * γ * (siteCount p : ℝ) * (ℓ : ℝ)) :=
          Real.exp_le_exp.mpr (by linarith only [hbℓ])
      _ ≤ ((1 + 3 * (1 - γ) ^ 2) / 4) ^ (siteCount p * ℓ) := weight_sq_lower_bound hγ0 hγ6
  let d_sep : ℕ := Nat.floor (κ * (siteCount p : ℝ))
  have hκn_ge2 : 2 ≤ κ * (siteCount p : ℝ) := by
    have h : 2 / κ ≤ (siteCount p : ℝ) := le_trans (Nat.le_ceil _) (by exact_mod_cast hN3)
    rw [div_le_iff₀ hκ] at h; linarith only [h]
  have hdsep_ge_half : (κ / 2) * (siteCount p : ℝ) ≤ (d_sep : ℝ) := by
    have hlt := Nat.lt_floor_add_one (κ * (siteCount p : ℝ))
    dsimp only [d_sep]; linarith only [hlt, hκn_ge2]
  have hdsep_pos : 1 ≤ d_sep := by
    have : (1 : ℝ) ≤ (d_sep : ℝ) := by linarith only [hdsep_ge_half, hκn_ge2]
    exact_mod_cast this
  have hdsep_le : (d_sep : ℝ) ≤ κ * (siteCount p : ℝ) := Nat.floor_le (by positivity)
  have hpbad_le : (∑ E : ErrPath p ℓ, ∑ E' : ErrPath p ℓ,
      if E' ≠ E ∧ ¬ IsGoodPath d_sep K (pathXor E' E) then pathProb γ E * pathProb γ E' else 0) ≤ 4 * ε := by
    have hmain := bad_pair_prob_le (p := p) hℓ_pos hγ0 hγ1' d_sep K
    have ht1 : Real.exp (3 * γ * (siteCount p : ℝ) * (ℓ : ℝ) - ((K : ℝ) + 1)) ≤ ε := by
      have hK_ge : 3 * b + Real.log (1 / ε) ≤ (K : ℝ) := Nat.le_ceil _
      have hexp_le : 3 * γ * (siteCount p : ℝ) * (ℓ : ℝ) - ((K : ℝ) + 1) ≤ Real.log ε := by
        have hlog_inv : Real.log (1 / ε) = -Real.log ε := by rw [one_div, Real.log_inv]
        linarith only [hbℓ, hK_ge, hlog_inv]
      calc _ ≤ Real.exp (Real.log ε) := Real.exp_le_exp.mpr hexp_le
        _ = ε := Real.exp_log hε
    have ht2 : (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 / (ℓ : ℝ) ≤ ε := by
      have h1 : (9 / 4 : ℝ) * b ^ 2 / ε ≤ (siteCount p : ℝ) :=
        le_trans (Nat.le_ceil _) (by exact_mod_cast hN5)
      have h2 : (siteCount p : ℝ) ≤ (ℓ : ℝ) := by
        have : siteCount p ≤ ℓ := by omega
        exact_mod_cast this
      have h3 : (9 / 4 : ℝ) * b ^ 2 / ε ≤ (ℓ : ℝ) := le_trans h1 h2
      rw [div_le_iff₀ hε] at h3
      have hsq : (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 ≤ b ^ 2 :=
        pow_le_pow_left₀ (by positivity) hbℓ 2
      rw [div_le_iff₀ hℓ_rpos]
      have hmul94 : (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 ≤ (9 / 4 : ℝ) * b ^ 2 :=
        mul_le_mul_of_nonneg_left hsq (by norm_num)
      linarith only [hmul94, h3]
    have ht3 : (3 * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) + (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2) *
        ((d_sep : ℝ) / (ℓ : ℝ)) ≤ 2 * ε := by
      have hcoef : 3 * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) + (9 / 4 : ℝ) * (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 ≤
          3 * b * (b + 1) := by
        have hsq : (γ * (siteCount p : ℝ) * (ℓ : ℝ)) ^ 2 ≤ b ^ 2 :=
          pow_le_pow_left₀ (by positivity) hbℓ 2
        have hbb : 3 * b + (9 / 4 : ℝ) * b ^ 2 ≤ 3 * b * (b + 1) := by nlinarith only [sq_nonneg b]
        linarith only [hbℓ, hsq, hbb]
      have hrat : (d_sep : ℝ) / (ℓ : ℝ) ≤ κ / c := by
        rw [div_le_div_iff₀ hℓ_rpos (by linarith only [hc] : (0 : ℝ) < c)]
        calc (d_sep : ℝ) * c ≤ (κ * (siteCount p : ℝ)) * c :=
              mul_le_mul_of_nonneg_right hdsep_le (by linarith only [hc])
          _ = κ * (c * (siteCount p : ℝ)) := by ring
          _ ≤ κ * (ℓ : ℝ) := mul_le_mul_of_nonneg_left hℓ_ge_cn (le_of_lt hκ)
      have hκ_mul : 3 * b * (b + 1) * (κ / c) ≤ ε / 2 := by
        have h1 : κ / c ≤ ε / (6 * b * (b + 1)) := by
          rw [div_le_div_iff₀ (by linarith only [hc] : (0 : ℝ) < c) (by positivity)]
          have hκ' := (le_div_iff₀ (by positivity : (0 : ℝ) < 6 * b * (b + 1))).mp hκ_le
          linarith only [hκ']
        have h2 : 3 * b * (b + 1) * (κ / c) ≤ 3 * b * (b + 1) * (ε / (6 * b * (b + 1))) :=
          mul_le_mul_of_nonneg_left h1 (by positivity)
        have h3 : 3 * b * (b + 1) * (ε / (6 * b * (b + 1))) = ε / 2 := by
          field_simp [ne_of_gt hb, ne_of_gt (by positivity : (0 : ℝ) < b + 1)]; ring
        linarith only [h2, h3]
      have htot := mul_le_mul hcoef hrat (by positivity) (by positivity)
      linarith only [htot, hκ_mul, hε]
    linarith only [hmain, ht1, ht2, ht3]
  -- Exponential decay of `v_diag` and `v_good`
  let D : ℝ := (2 : ℝ) ^ siteCount p
  have hD_ge : 4 ≤ D := by
    have h2 : 2 ≤ siteCount p := by omega
    calc (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
      _ ≤ (2 : ℝ) ^ siteCount p := pow_le_pow_right₀ (by norm_num) h2
  have hD_pos : 0 < D := by linarith only [hD_ge]
  have h1_D_le : 1 / D ≤ Real.exp (-2 * β * (siteCount p : ℝ)) := by
    have hD_exp : D = Real.exp ((siteCount p : ℝ) * Real.log 2) := by
      dsimp only [D]; rw [Real.exp_nat_mul, Real.exp_log (by norm_num)]
    rw [hD_exp, one_div, ← Real.exp_neg]
    refine Real.exp_le_exp.mpr ?_
    have hβ1 : β ≤ Real.log 2 / 2 := min_le_left _ _
    nlinarith only [hβ1, hn_pos]
  have hsqrt_decay : 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) ≤ 2 / D := by
    have hsub_ge : 1360 * siteCount p ≤ ℓ - (K + 1) := by omega
    have hdiv : 2 * (340 * siteCount p) ≤ (ℓ - (K + 1)) / 2 :=
      (Nat.le_div_iff_mul_le (by norm_num)).mpr
        (by rw [show 2 * (340 * siteCount p) * 2 = 1360 * siteCount p by ring]; exact hsub_ge)
    have hle1 : Real.sqrt (48 / 49 : ℝ) ≤ 1 := by rw [Real.sqrt_le_one]; norm_num
    have hpow1 : (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ (2 * (340 * siteCount p)) :=
      pow_le_pow_of_le_one (Real.sqrt_nonneg _) hle1 hdiv
    have hpow2 : (Real.sqrt (48 / 49 : ℝ)) ^ (2 * (340 * siteCount p)) =
        ((48 / 49 : ℝ) ^ 34) ^ (10 * siteCount p) := by
      rw [pow_mul, Real.sq_sqrt (by norm_num), ← pow_mul]; congr 1; ring
    have hpow3 : ((48 / 49 : ℝ) ^ 34) ^ (10 * siteCount p) ≤ (1 / 2 : ℝ) ^ (10 * siteCount p) :=
      pow_le_pow_left₀ (by positivity) pow_48_49_34_le_half _
    have hpow4 : (1 / 2 : ℝ) ^ (10 * siteCount p) = 1 / D ^ 10 := by
      dsimp only [D]; rw [one_div, inv_pow, ← pow_mul, mul_comm 10]; simp [one_div]
    have hle_D10 : (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) ≤ 1 / D ^ 10 :=
      le_trans (le_trans hpow1 (hpow2 ▸ hpow3)) (le_of_eq hpow4)
    have hmul : 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) ≤ 2 * D ^ 3 * (1 / D ^ 10) :=
      mul_le_mul_of_nonneg_left hle_D10 (by positivity)
    have hD6 : 1 ≤ D ^ 6 := one_le_pow₀ (by linarith only [hD_ge] : (1 : ℝ) ≤ D)
    have hsimp : 2 * D ^ 3 * (1 / D ^ 10) ≤ 2 / D := by
      rw [mul_one_div, div_le_div_iff₀ (by positivity) hD_pos]
      have hD4 : (0 : ℝ) < D ^ 4 := by positivity
      have hpow10 : D ^ 10 = D ^ 4 * D ^ 6 := by ring
      nlinarith only [hD6, hD4, hpow10]
    exact le_trans hmul hsimp
  have h1625_le : (16 / 25 : ℝ) ^ d_sep ≤ Real.exp (-2 * β * (siteCount p : ℝ)) := by
    have h1 : (16 / 25 : ℝ) ^ d_sep = Real.exp (-((d_sep : ℝ) * Real.log (25 / 16))) := by
      have hinv : (16 / 25 : ℝ) = Real.exp (-Real.log (25 / 16)) := by
        rw [Real.exp_neg, Real.exp_log (by norm_num)]; norm_num
      rw [hinv, ← Real.exp_nat_mul]; congr 1; ring
    rw [h1]
    refine Real.exp_le_exp.mpr ?_
    have hβ2 : β ≤ (κ / 4) * Real.log (25 / 16) := min_le_right _ _
    nlinarith only [hβ2, hdsep_ge_half, hlog25, hn_pos]
  let v_diag : ℝ := 4 / D + 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2)
  let v_good : ℝ :=
    2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) +
    (6 + 192 * (2 : ℝ) ^ K) * (16 / 25 : ℝ) ^ d_sep +
    (34 + 768 * (2 : ℝ) ^ K) / D
  have hvdiag_le : v_diag ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) := by
    have hle1 : Real.sqrt (48 / 49 : ℝ) ≤ 1 := by rw [Real.sqrt_le_one]; norm_num
    have hmono : (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) ≤
        (Real.sqrt (48 / 49 : ℝ)) ^ ((ℓ - (K + 1)) / 2) :=
      pow_le_pow_of_le_one (Real.sqrt_nonneg _) hle1 (Nat.div_le_div_right (Nat.sub_le _ _))
    have h2D : 2 * D ^ 3 * (Real.sqrt (48 / 49 : ℝ)) ^ (ℓ / 2) ≤ 2 / D :=
      le_trans (mul_le_mul_of_nonneg_left hmono (by positivity)) hsqrt_decay
    have h1 : v_diag ≤ 6 / D := by
      have h64 : 6 / D = 4 / D + 2 / D := by ring
      dsimp only [v_diag]; linarith only [h2D, h64]
    have h6 : 6 / D ≤ 6 * Real.exp (-2 * β * (siteCount p : ℝ)) := by
      rw [div_eq_mul_one_div]; exact mul_le_mul_of_nonneg_left h1_D_le (by norm_num)
    have hC6 : 6 ≤ C_const := by
      dsimp only [C_const]; linarith only [show (0 : ℝ) ≤ (2 : ℝ) ^ K by positivity]
    calc v_diag ≤ 6 * Real.exp (-2 * β * (siteCount p : ℝ)) := le_trans h1 h6
      _ ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) :=
          mul_le_mul_of_nonneg_right hC6 (le_of_lt (Real.exp_pos _))
  have hvgood_le : v_good ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) := by
    have h1 : (34 + 768 * (2 : ℝ) ^ K) / D ≤ (34 + 768 * (2 : ℝ) ^ K) * Real.exp (-2 * β * (siteCount p : ℝ)) := by
      rw [div_eq_mul_one_div]; exact mul_le_mul_of_nonneg_left h1_D_le (by positivity)
    have h2 : (6 + 192 * (2 : ℝ) ^ K) * (16 / 25 : ℝ) ^ d_sep ≤
        (6 + 192 * (2 : ℝ) ^ K) * Real.exp (-2 * β * (siteCount p : ℝ)) :=
      mul_le_mul_of_nonneg_left h1625_le (by positivity)
    have h3 : 2 / D ≤ 2 * Real.exp (-2 * β * (siteCount p : ℝ)) := by
      rw [div_eq_mul_one_div]; exact mul_le_mul_of_nonneg_left h1_D_le (by norm_num)
    have hring : C_const * Real.exp (-2 * β * (siteCount p : ℝ)) =
        2 * Real.exp (-2 * β * (siteCount p : ℝ)) +
        (6 + 192 * (2 : ℝ) ^ K) * Real.exp (-2 * β * (siteCount p : ℝ)) +
        (34 + 768 * (2 : ℝ) ^ K) * Real.exp (-2 * β * (siteCount p : ℝ)) := by
      dsimp only [C_const]; ring
    dsimp only [v_good]; linarith only [hsqrt_decay, h1, h2, h3, hring]
  have hsqrt_small : 2 * Real.sqrt v_diag + Real.sqrt v_good ≤ (δ / 20) * w₀ := by
    have hle_exp : C_const * Real.exp (-2 * β * (siteCount p : ℝ)) ≤ ((δ / 20) * w₀) ^ 2 / 9 := by
      have hN_ge : Real.log M_mean / (2 * β) ≤ (siteCount p : ℝ) :=
        le_trans (Nat.le_ceil _) (by exact_mod_cast hN7)
      have hM_le_exp : M_mean ≤ Real.exp (2 * β * (siteCount p : ℝ)) := by
        have h1 : Real.log M_mean ≤ 2 * β * (siteCount p : ℝ) := by
          rw [div_le_iff₀ (by positivity)] at hN_ge; linarith only [hN_ge]
        calc M_mean = Real.exp (Real.log M_mean) := (Real.exp_log (by linarith only [hM_mean])).symm
          _ ≤ Real.exp (2 * β * (siteCount p : ℝ)) := Real.exp_le_exp.mpr h1
      have hratio_le : 9 * C_const / ((δ / 20) * w₀) ^ 2 ≤ Real.exp (2 * β * (siteCount p : ℝ)) :=
        le_trans (le_max_right _ _) hM_le_exp
      rw [div_le_iff₀ (by positivity)] at hratio_le
      have hneg : Real.exp (-2 * β * (siteCount p : ℝ)) = (Real.exp (2 * β * (siteCount p : ℝ)))⁻¹ := by
        rw [← Real.exp_neg]; congr 1; ring
      rw [hneg, le_div_iff₀ (by norm_num)]
      have hpos_e : 0 < Real.exp (2 * β * (siteCount p : ℝ)) := Real.exp_pos _
      calc C_const * (Real.exp (2 * β * (siteCount p : ℝ)))⁻¹ * 9
          = 9 * C_const / Real.exp (2 * β * (siteCount p : ℝ)) := by ring
        _ ≤ ((δ / 20) * w₀) ^ 2 := by rw [div_le_iff₀ hpos_e]; linarith only [hratio_le]
    have hs1 : Real.sqrt v_diag ≤ (δ / 20) * w₀ / 3 := by
      have hsq : v_diag ≤ ((δ / 20) * w₀ / 3) ^ 2 := by
        calc v_diag ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) := hvdiag_le
          _ ≤ ((δ / 20) * w₀) ^ 2 / 9 := hle_exp
          _ = ((δ / 20) * w₀ / 3) ^ 2 := by ring
      calc Real.sqrt v_diag ≤ Real.sqrt (((δ / 20) * w₀ / 3) ^ 2) := Real.sqrt_le_sqrt hsq
        _ = (δ / 20) * w₀ / 3 := Real.sqrt_sq (by positivity)
    have hs2 : Real.sqrt v_good ≤ (δ / 20) * w₀ / 3 := by
      have hsq : v_good ≤ ((δ / 20) * w₀ / 3) ^ 2 := by
        calc v_good ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) := hvgood_le
          _ ≤ ((δ / 20) * w₀) ^ 2 / 9 := hle_exp
          _ = ((δ / 20) * w₀ / 3) ^ 2 := by ring
      calc Real.sqrt v_good ≤ Real.sqrt (((δ / 20) * w₀ / 3) ^ 2) := Real.sqrt_le_sqrt hsq
        _ = (δ / 20) * w₀ / 3 := Real.sqrt_sq (by positivity)
    linarith only [hs1, hs2]
  obtain ⟨hm_pos, htail⟩ :=
    concentration_fixed_circuit hp hdsep_pos hγ0 hγ1' hδ0 hδ1 hw₀ rfl hw_ge hpbad_le rfl rfl hsqrt_small
  refine ⟨hm_pos, le_trans htail (ENNReal.ofReal_le_ofReal ?_)⟩
  have h1 : v_diag / t₀ ^ 2 + v_good / t₀ ^ 2 + v_diag ≤
      C_tot * Real.exp (-2 * β * (siteCount p : ℝ)) := by
    have hdiv1 : v_diag / t₀ ^ 2 ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) / t₀ ^ 2 :=
      div_le_div_of_nonneg_right hvdiag_le (by positivity)
    have hdiv2 : v_good / t₀ ^ 2 ≤ C_const * Real.exp (-2 * β * (siteCount p : ℝ)) / t₀ ^ 2 :=
      div_le_div_of_nonneg_right hvgood_le (by positivity)
    have hring : C_tot * Real.exp (-2 * β * (siteCount p : ℝ)) =
        C_const * Real.exp (-2 * β * (siteCount p : ℝ)) / t₀ ^ 2 +
        C_const * Real.exp (-2 * β * (siteCount p : ℝ)) / t₀ ^ 2 +
        C_const * Real.exp (-2 * β * (siteCount p : ℝ)) := by dsimp only [C_tot]; ring
    linarith only [hdiv1, hdiv2, hvdiag_le, hring]
  have h2 : C_tot ≤ Real.exp (β * (siteCount p : ℝ)) := by
    have hN_ge : Real.log (max 1 C_tot) / β ≤ (siteCount p : ℝ) :=
      le_trans (Nat.le_ceil _) (by exact_mod_cast hN6)
    have hlog : Real.log (max 1 C_tot) ≤ β * (siteCount p : ℝ) := by
      rw [div_le_iff₀ hβ] at hN_ge; linarith only [hN_ge]
    calc C_tot ≤ max 1 C_tot := le_max_right _ _
      _ = Real.exp (Real.log (max 1 C_tot)) :=
          (Real.exp_log (lt_of_lt_of_le zero_lt_one (le_max_left _ _))).symm
      _ ≤ Real.exp (β * (siteCount p : ℝ)) := Real.exp_le_exp.mpr hlog
  calc v_diag / t₀ ^ 2 + v_good / t₀ ^ 2 + v_diag
      ≤ C_tot * Real.exp (-2 * β * (siteCount p : ℝ)) := h1
    _ ≤ Real.exp (β * (siteCount p : ℝ)) * Real.exp (-2 * β * (siteCount p : ℝ)) :=
        mul_le_mul_of_nonneg_right h2 (le_of_lt (Real.exp_pos _))
    _ = Real.exp (-β * (siteCount p : ℝ)) := by rw [← Real.exp_add]; congr 1; ring

end FinalAssembly

end

end NoisyBrickwork
end Mod_Sec5c_FinalAssembly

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
                  ENNReal.ofReal (Real.exp (-β * siteCount p)) :=
  exponential_concentration_weak_noise_aux
