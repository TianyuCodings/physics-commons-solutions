import Mathlib

open scoped BigOperators ComplexOrder Kronecker Matrix

namespace PC002924

noncomputable section

abbrev Qubit := Fin 2
abbrev Qubits (n : ℕ) := Fin n → Qubit
abbrev Register {n : ℕ} (dims : Fin n → ℕ+) := (i : Fin n) → Fin (dims i : ℕ)
abbrev Square (ι : Type) := Matrix ι ι ℂ

structure Density (ι : Type) [Fintype ι] where
  matrix : Square ι
  positive : matrix.PosSemidef
  normalized : matrix.trace = 1

structure POVM (ι outcomes : Type) [DecidableEq ι] [Fintype outcomes] where
  effect : outcomes → Square ι
  positive : ∀ a, (effect a).PosSemidef
  complete : ∑ a, effect a = 1

/-- A finite-dimensional CPTP map in Kraus form. -/
structure Channel (ι κ : Type) [DecidableEq ι] [Fintype κ] where
  count : ℕ
  kraus : Fin count → Matrix κ ι ℂ
  complete : ∑ k, (kraus k)ᴴ * kraus k = 1

def tensorMatrices {n : ℕ} {ι κ : Fin n → Type}
    (m : (i : Fin n) → Matrix (κ i) (ι i) ℂ) :
    Matrix ((i : Fin n) → κ i) ((i : Fin n) → ι i) ℂ :=
  Matrix.of fun row col => ∏ i, m i (row i) (col i)

def productKraus {n : ℕ} {ι κ : Fin n → Type}
    [∀ i, DecidableEq (ι i)] [∀ i, Fintype (κ i)]
    (maps : (i : Fin n) → Channel (ι i) (κ i))
    (k : (i : Fin n) → Fin (maps i).count) :
    Matrix ((i : Fin n) → κ i) ((i : Fin n) → ι i) ℂ :=
  tensorMatrices fun i => (maps i).kraus (k i)

def applyKraus {ι κ keys : Type} [Fintype ι] [Fintype keys]
    (ks : keys → Matrix κ ι ℂ) (x : Square ι) : Square κ :=
  ∑ k, ks k * x * (ks k)ᴴ

def applyRight {ref ι κ keys : Type} [Fintype ref] [DecidableEq ref] [Fintype ι]
    [Fintype keys] (ks : keys → Matrix κ ι ℂ) (x : Square (ref × ι)) :
    Square (ref × κ) :=
  applyKraus (fun k => (1 : Square ref) ⊗ₖ ks k) x

def applyLeft {ι κ other keys : Type} [Fintype other] [DecidableEq other] [Fintype ι]
    [Fintype keys] (ks : keys → Matrix κ ι ℂ) (x : Square (ι × other)) :
    Square (κ × other) :=
  applyKraus (fun k => ks k ⊗ₖ (1 : Square other)) x

def bellVector (ι : Type) [Fintype ι] [DecidableEq ι] : ι × ι → ℂ :=
  fun ab => if ab.1 = ab.2 then Complex.ofReal (Real.sqrt (Fintype.card ι : ℝ))⁻¹ else 0

def bellState (ι : Type) [Fintype ι] [DecidableEq ι] : Square (ι × ι) :=
  Matrix.vecMulVec (bellVector ι) (star ∘ bellVector ι)

def qubitPair : Density (Qubit × Qubit) where
  matrix := bellState Qubit
  positive := Matrix.posSemidef_vecMulVec_self_star _
  normalized := by
    simp [bellState, Matrix.trace_vecMulVec, dotProduct, Fintype.sum_prod_type, bellVector, Qubit]
    have h : (2 : ℝ) * ((Real.sqrt 2)⁻¹ * (Real.sqrt 2)⁻¹) = 1 := by
      rw [← mul_inv_rev, Real.mul_self_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
      norm_num
    simpa only [Complex.ofReal_mul, Complex.ofReal_inv, Complex.ofReal_ofNat, Complex.ofReal_one]
      using congrArg Complex.ofReal h

/-- Ports A and Q share one source per site, as do ports R and B. -/
structure Dimensions (n : ℕ) where
  a : Fin n → ℕ+
  q : Fin n → ℕ+
  r : Fin n → ℕ+
  b : Fin n → ℕ+

def idealDimensions (n : ℕ) : Dimensions n :=
  ⟨fun _ => 2, fun _ => 2, fun _ => 2, fun _ => 2⟩

structure Sources {n : ℕ} (d : Dimensions n) where
  input : (i : Fin n) → Density (Fin (d.a i : ℕ) × Fin (d.q i : ℕ))
  auxiliary : (i : Fin n) → Density (Fin (d.r i : ℕ) × Fin (d.b i : ℕ))

def idealSources (n : ℕ) : Sources (idealDimensions n) :=
  ⟨fun _ => qubitPair, fun _ => qubitPair⟩

def inputState {n : ℕ} {d : Dimensions n} (src : Sources d) :
    Square (Register d.a × Register d.q) :=
  Matrix.of fun x y => ∏ i, (src.input i).matrix (x.1 i, x.2 i) (y.1 i, y.2 i)

def auxiliaryState {n : ℕ} {d : Dimensions n} (src : Sources d) :
    Square (Register d.r × Register d.b) :=
  Matrix.of fun x y => ∏ i, (src.auxiliary i).matrix (x.1 i, x.2 i) (y.1 i, y.2 i)

structure TestSize where
  referenceSettings : ℕ+
  repeaterSettings : ℕ+
  receiverSettings : ℕ+
  referenceOutcomes : ℕ+
  repeaterOutcomes : ℕ+
  receiverOutcomes : ℕ+

abbrev Settings (n : ℕ) (s : TestSize) :=
  (Fin n → Fin (s.referenceSettings : ℕ)) ×
    (Fin n → Fin (s.repeaterSettings : ℕ)) × Fin (s.receiverSettings : ℕ)

abbrev Outcomes (n : ℕ) (s : TestSize) :=
  (Fin n → Fin (s.referenceOutcomes : ℕ)) ×
    (Fin n → Fin (s.repeaterOutcomes : ℕ)) × Fin (s.receiverOutcomes : ℕ)

structure Measurements {n : ℕ} (d : Dimensions n) (s : TestSize) where
  reference : (i : Fin n) → Fin (s.referenceSettings : ℕ) →
    POVM (Fin (d.a i : ℕ)) (Fin (s.referenceOutcomes : ℕ))
  repeater : (i : Fin n) → Fin (s.repeaterSettings : ℕ) →
    POVM (Fin (d.q i : ℕ) × Fin (d.r i : ℕ)) (Fin (s.repeaterOutcomes : ℕ))
  receiver : Fin (s.receiverSettings : ℕ) →
    POVM (Register d.b) (Fin (s.receiverOutcomes : ℕ))

def jointEffect {n : ℕ} {d : Dimensions n} {s : TestSize}
    (m : Measurements d s) (x : Settings n s) (o : Outcomes n s) :
    Square ((Register d.a × Register d.q) × (Register d.r × Register d.b)) :=
  Matrix.of fun ((a, q), (r, b)) ((a', q'), (r', b')) =>
    (∏ i, ((m.reference i (x.1 i)).effect (o.1 i)) (a i) (a' i)) *
    (∏ i, ((m.repeater i (x.2.1 i)).effect (o.2.1 i)) (q i, r i) (q' i, r' i)) *
    ((m.receiver x.2.2).effect o.2.2) b b'

def correlations {n : ℕ} {d : Dimensions n} {s : TestSize}
    (src : Sources d) (m : Measurements d s)
    (routed : Square (Register d.a × Register d.q)) :
    Settings n s → Outcomes n s → ℝ :=
  fun x o => ((jointEffect m x o * (routed ⊗ₖ auxiliaryState src)).trace).re

def unitaryOutput {n : ℕ} (u : Square (Qubits n)) :
    Square (Qubits n × Qubits n) :=
  applyRight (fun _ : Unit => u) (inputState (idealSources n))

def IsUnitary {ι : Type} [Fintype ι] [DecidableEq ι] (u : Square ι) : Prop :=
  uᴴ * u = 1

/-- With fixed ideal apparatus, the gate route distinguishes all relative phases. -/
def ResolvesPhases {n : ℕ} {s : TestSize} (m : Measurements (idealDimensions n) s)
    (u : Square (Qubits n)) : Prop :=
  ∀ v : Square (Qubits n), IsUnitary v →
    correlations (idealSources n) m (unitaryOutput v) =
      correlations (idealSources n) m (unitaryOutput u) →
    ∃ phase : ℂ, ‖phase‖ = 1 ∧ v = phase • u

def maxTV {n : ℕ} {s : TestSize} (p q : Settings n s → Outcomes n s → ℝ) : ℝ :=
  Finset.univ.sup'
    ⟨(fun _ => ⟨0, s.referenceSettings.pos⟩,
      fun _ => ⟨0, s.repeaterSettings.pos⟩, ⟨0, s.receiverSettings.pos⟩),
     Finset.mem_univ _⟩
    (fun x => (∑ o, |p x o - q x o|) / 2)

structure Interfaces {n : ℕ} (d : Dimensions n) where
  reference : (i : Fin n) → Channel (Fin (d.a i : ℕ)) Qubit
  encode : (i : Fin n) → Channel Qubit (Fin (d.q i : ℕ))
  decode : (i : Fin n) → Channel (Fin (d.q i : ℕ)) Qubit

def encodedChoi {n : ℕ} {d : Dimensions n} (maps : Interfaces d) :
    Square (Qubits n × Register d.q) :=
  applyRight (productKraus maps.encode) (bellState (Qubits n))

def effectiveChoi {n : ℕ} {d : Dimensions n} {keys : Type} [Fintype keys]
    (maps : Interfaces d) (ks : keys → Square (Register d.q)) :
    Square (Qubits n × Qubits n) :=
  applyRight (productKraus maps.decode) (applyRight ks (encodedChoi maps))

def choiVector {n : ℕ} (u : Square (Qubits n)) : Qubits n × Qubits n → ℂ :=
  fun ab => u ab.2 ab.1 * Complex.ofReal (Real.sqrt (Fintype.card (Qubits n) : ℝ))⁻¹

/-- Root fidelity to the pure normalized Choi state of the target unitary. -/
def choiFidelity {n : ℕ} (state : Square (Qubits n × Qubits n)) (u : Square (Qubits n)) : ℝ :=
  let v := choiVector u
  Real.sqrt ((∑ i, star (v i) * (state *ᵥ v) i).re)

/-- The variational bound for trace distance between two density matrices. -/
def TraceDistanceAtMost {ι : Type} [Fintype ι] [DecidableEq ι]
    (p q : Square ι) (bound : ℝ) : Prop :=
  ∀ effect : Square ι, effect.PosSemidef → (1 - effect).PosSemidef →
    |(effect * (p - q)).trace.re| ≤ bound

def dyadic (k : ℕ) : ℝ := (1 / 2 : ℝ) ^ k

end

end PC002924

open PC002924 in
/-- A computable uniform error modulus in a finite-dimensional independent-source network. -/
theorem robust_unitary_network :
    ∃ threshold : ℕ → ℕ → ℕ, Computable₂ threshold ∧
      ∀ n, 2 ≤ n → ∀ u : Square (Qubits n), IsUnitary u →
      ∃ (s : TestSize) (ideal : Measurements (idealDimensions n) s),
        ResolvesPhases ideal u ∧
        ∀ (d : Dimensions n) (src : Sources d) (observed : Measurements d s),
          let referenceError := maxTV
            (correlations src observed (inputState src))
            (correlations (idealSources n) ideal (inputState (idealSources n)))
          ∃ maps : Interfaces d,
            (∀ k, referenceError ≤ dyadic (threshold n k + k) →
              TraceDistanceAtMost (encodedChoi maps)
                (applyLeft (productKraus maps.reference) (inputState src)) (dyadic k) ∧
              1 - dyadic k ≤ choiFidelity
                (effectiveChoi maps (fun _ : Unit => 1)) (1 : Square (Qubits n))) ∧
            ∀ gate : Channel (Register d.q) (Register d.q),
              let gateError := maxTV
                (correlations src observed (applyRight gate.kraus (inputState src)))
                (correlations (idealSources n) ideal (unitaryOutput u))
              ∀ k, max referenceError gateError ≤ dyadic (threshold n k + k) →
                1 - dyadic k ≤ max
                  (choiFidelity (effectiveChoi maps gate.kraus) u)
                  (choiFidelity (effectiveChoi maps gate.kraus) (u.map star)) := by sorry
