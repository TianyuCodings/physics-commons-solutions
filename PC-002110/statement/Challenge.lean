import Mathlib

set_option autoImplicit false

namespace PC002110

noncomputable section

open scoped BigOperators Matrix ComplexOrder

abbrev Bits (n : ℕ) := Fin n → Bool
abbrev Square (A : Type) := Matrix A A ℂ

/-- A positive-dimensional complex system with an arbitrary finite basis size. -/
abbrev Basis (d : ℕ) := Fin (d + 1)

def IsState {A : Type} [Fintype A] (ρ : Square A) : Prop :=
  ρ.PosSemidef ∧ ρ.trace = 1

/-- A finite Kraus representation of a completely positive trace-preserving map. -/
structure Channel (A B : Type) [DecidableEq A] [Fintype B] where
  count : ℕ
  kraus : Fin count → Matrix B A ℂ
  tracePreserving : (∑ i, (kraus i)ᴴ * kraus i) = 1

def Channel.apply {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (X : Square A) : Square B :=
  ∑ i, Φ.kraus i * X * (Φ.kraus i)ᴴ

/-- The tensor product of two channels, acting on a possibly entangled input. -/
def Channel.applyPair {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (left : Channel A C) (right : Channel B D) (X : Square (A × B)) : Square (C × D) :=
  ∑ i, ∑ j,
    let K := Matrix.kronecker (left.kraus i) (right.kraus j)
    K * X * Kᴴ

def traceNorm {A : Type} [Fintype A] [DecidableEq A] (X : Square A) : ℝ :=
  ∑ i, Real.sqrt ((Matrix.isHermitian_conjTranspose_mul_self X).eigenvalues i)

/-- Apply a linear map on the first register and the identity on the reference. -/
def amplify {A B Ref : Type} (T : Square A → Square B)
    (X : Square (A × Ref)) : Square (B × Ref) :=
  fun i j => T (fun a b => X (a, i.2) (b, j.2)) i.1 j.1

/-- The diamond-distance bound, in induced trace-norm form at all reference dimensions. -/
def DiamondAtMost {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    (F G : Square A → Square B) (ε : ℝ) : Prop :=
  ∀ (k : ℕ) (X : Square (A × Basis k)),
    traceNorm (amplify F X - amplify G X) ≤ ε * traceNorm X

def swapMiddle {A B C D : Type} (i : (A × B) × (C × D)) : (A × C) × (B × D) :=
  ((i.1.1, i.2.1), (i.1.2, i.2.2))

/-- Each party applies a local channel, swaps its outgoing message with the other party,
and applies a local output channel. The classical inputs can be included in the messages. -/
structure Protocol (n : ℕ) (A B AOut BOut L R : Type)
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype AOut] [Fintype BOut] where
  keepAlice : ℕ
  sendAlice : ℕ
  keepBob : ℕ
  sendBob : ℕ
  firstAlice : Bits n → Channel (A × L) (Basis keepAlice × Basis sendAlice)
  firstBob : Bits n → Channel (B × R) (Basis sendBob × Basis keepBob)
  lastAlice : Bits n → Bits n → Channel (Basis keepAlice × Basis sendBob) AOut
  lastBob : Bits n → Bits n → Channel (Basis sendAlice × Basis keepBob) BOut

def Protocol.apply {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : Protocol n A B AOut BOut L R) (ρ : Square (L × R))
    (x y : Bits n) (X : Square (A × B)) : Square (AOut × BOut) :=
  let localInputs := (Matrix.kronecker X ρ).submatrix swapMiddle swapMiddle
  let beforeExchange := (p.firstAlice x).applyPair (p.firstBob y) localInputs
  let afterExchange := beforeExchange.submatrix swapMiddle swapMiddle
  (p.lastAlice x y).applyPair (p.lastBob x y) afterExchange

def traceOutRight {A B : Type} [Fintype B] (X : Square (A × B)) : Square A :=
  fun a a' => ∑ b, X (a, b) (a', b)

def traceOutLeft {A B : Type} [Fintype A] (X : Square (A × B)) : Square B :=
  fun b b' => ∑ a, X (a, b) (a, b')

def Routes {n : ℕ} {L R : Type}
    [DecidableEq L] [DecidableEq R] [Fintype L] [Fintype R]
    (f : Bits n → Bits n → Bool) (ρ : Square (L × R)) (ε : ℝ) : Prop :=
  ∃ p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R,
    ∀ x y, DiamondAtMost
      (fun X =>
        let Y := p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if f x y then traceOutLeft Y else traceOutRight Y)
      id ε

/-- Tensor independent copies of a bipartite resource with an extra bipartite state,
grouping the copies and the extra register party by party. -/
def resourceWithCopies {L R : Type} {aExtra bExtra : ℕ}
    (ρ : Square (L × R)) (copies : ℕ) (η : Square (Bits aExtra × Bits bExtra)) :
    Square (((Fin copies → L) × Bits aExtra) × ((Fin copies → R) × Bits bExtra)) :=
  fun i j =>
    (∏ t : Fin copies, ρ (i.1.1 t, i.2.1 t) (j.1.1 t, j.2.1 t)) *
      η (i.1.2, i.2.2) (j.1.2, j.2.2)

end

end PC002110

open PC002110 in
/-- The positive answer to the constant-overhead resource-state reduction question. -/
theorem allClassicallyControlledChannelsReduce
    (a b aOut bOut : ℕ)
    (target : Bool → Channel (Basis a × Basis b) (Basis aOut × Basis bOut))
    (δ : ℝ) (hδ : 0 < δ) :
    ∃ (ε : ℝ) (copies extraBudget : ℕ), 0 < ε ∧
      ∀ (n : ℕ) (f : Bits n → Bits n → Bool) (l r : ℕ)
        (ρ : Square (Basis l × Basis r)),
        IsState ρ → Routes f ρ ε →
        ∃ (aExtra bExtra : ℕ), aExtra + bExtra ≤ extraBudget ∧
          ∃ η : Square (Bits aExtra × Bits bExtra), IsState η ∧
            ∃ p : Protocol n (Basis a) (Basis b) (Basis aOut) (Basis bOut)
                ((Fin copies → Basis l) × Bits aExtra)
                ((Fin copies → Basis r) × Bits bExtra),
              ∀ x y, DiamondAtMost
                (p.apply (resourceWithCopies ρ copies η) x y)
                (target (f x y)).apply δ := by sorry
