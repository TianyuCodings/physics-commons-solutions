import Mathlib

/-!
# PC-000271: The PPT-squared conjecture for channels and entanglement swapping

Formalization of the finite-dimensional PPT-squared conjecture in both its quantum-channel
composition formulation and its conditional entanglement-swapping formulation, together with the
target theorems establishing that both universal statements fail in finite dimensions.
-/

noncomputable section

open scoped BigOperators Kronecker MatrixOrder ComplexOrder
open Matrix

/-- Square complex matrices indexed by `d`, representing linear operators on `ℂ^d`. -/
abbrev Mat (d : Type*) := Matrix d d ℂ

/-- A matrix `ρ` is a quantum state (density operator) if it is positive semidefinite and has unit
trace. -/
def IsDensityMatrix {d : Type*} [Fintype d] [DecidableEq d] (ρ : Mat d) : Prop :=
  ρ.PosSemidef ∧ ρ.trace = 1

/-- A bipartite density operator `ρ` on `ℂ^{d₁} ⊗ ℂ^{d₂}` is separable if it can be written as a
finite convex mixture of tensor products of local density operators on `ℂ^{d₁}` and `ℂ^{d₂}`. -/
def IsSeparableState {d₁ d₂ : ℕ} (ρ : Mat (Fin d₁ × Fin d₂)) : Prop :=
  IsDensityMatrix ρ ∧
    ∃ (k : ℕ) (p : Fin k → ℝ) (σ : Fin k → Mat (Fin d₁)) (τ : Fin k → Mat (Fin d₂)),
      (∀ i, 0 ≤ p i) ∧ (∑ i, p i = 1) ∧
      (∀ i, IsDensityMatrix (σ i)) ∧ (∀ i, IsDensityMatrix (τ i)) ∧
      ρ = ∑ i, (p i : ℂ) • (σ i ⊗ₖ τ i)

/-- Partial transposition `(id_{d₁} ⊗ T_{d₂})` on the second tensor factor of `ℂ^{d₁} ⊗ ℂ^{d₂}`,
satisfying `partialTranspose₂ (A ⊗ₖ B) = A ⊗ₖ Bᵀ`. -/
def partialTranspose₂ {d₁ d₂ : ℕ} (X : Mat (Fin d₁ × Fin d₂)) : Mat (Fin d₁ × Fin d₂) :=
  Matrix.of fun i j => X (i.1, j.2) (j.1, i.2)

/-- A bipartite state `ρ` on `ℂ^{d₁} ⊗ ℂ^{d₂}` has positive partial transpose (is PPT) if it is a
density operator whose partial transpose on the second factor is positive semidefinite. -/
def IsPPTState {d₁ d₂ : ℕ} (ρ : Mat (Fin d₁ × Fin d₂)) : Prop :=
  IsDensityMatrix ρ ∧ (partialTranspose₂ ρ).PosSemidef

/-- Amplification `(id_r ⊗ Φ)` of a linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` acting on the second
part of a bipartite operator `X` on `ℂ^r ⊗ ℂ^{d₁}`. -/
def amplify {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) {r : ℕ}
    (X : Mat (Fin r × Fin d₁)) : Mat (Fin r × Fin d₂) :=
  Matrix.of fun a b => Φ (Matrix.of fun i j => X (a.1, i) (b.1, j)) a.2 b.2

/-- A complex-linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` is completely positive (CP) if `(id_r ⊗ Φ)`
preserves positive semidefiniteness for every finite ancilla dimension `r`. -/
def IsCompletelyPositive {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  ∀ (r : ℕ) (X : Mat (Fin r × Fin d₁)), X.PosSemidef → (amplify Φ X).PosSemidef

/-- A complex-linear map `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` is trace-preserving if `Tr(Φ(X)) = Tr(X)` for
every `X ∈ M_{d₁}(ℂ)`. -/
def IsTracePreserving {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  ∀ X : Mat (Fin d₁), (Φ X).trace = X.trace

/-- A quantum channel is a completely positive trace-preserving (CPTP) linear map. -/
def IsQuantumChannel {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsCompletelyPositive Φ ∧ IsTracePreserving Φ

/-- Matrix transposition `X ↦ Xᵀ` in the standard basis as a complex-linear map on `M_d(ℂ)`. -/
def transposeLinearMap (d : ℕ) : Mat (Fin d) →ₗ[ℂ] Mat (Fin d) where
  toFun := Matrix.transpose
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

/-- A quantum channel `Φ` is PPT (completely copositive as well as CP and trace-preserving) if
composing `Φ` with transposition on its output yields a completely positive map. -/
def IsPPTChannel {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsQuantumChannel Φ ∧ IsCompletelyPositive ((transposeLinearMap d₂).comp Φ)

/-- A quantum channel `Φ` is entanglement breaking if acting on the second subsystem of any
bipartite input state always produces a separable output state. -/
def IsEntanglementBreaking {d₁ d₂ : ℕ} (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) : Prop :=
  IsQuantumChannel Φ ∧
    ∀ (r : ℕ), 1 ≤ r → ∀ (ρ : Mat (Fin r × Fin d₁)),
      IsDensityMatrix ρ → IsSeparableState (amplify Φ ρ)

/-- The PPT-squared conjecture for finite-dimensional quantum channels: composing any two
compatible PPT quantum channels `Φ : M_{d₁}(ℂ) → M_{d₂}(ℂ)` and `Ψ : M_{d₂}(ℂ) → M_{d₃}(ℂ)`
with `d₁, d₂, d₃ ≥ 2` always yields an entanglement-breaking channel `Ψ ∘ Φ`. -/
def PPTSquaredChannelConjecture : Prop :=
  ∀ (d₁ d₂ d₃ : ℕ), 2 ≤ d₁ → 2 ≤ d₂ → 2 ≤ d₃ →
    ∀ (Φ : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂)) (Ψ : Mat (Fin d₂) →ₗ[ℂ] Mat (Fin d₃)),
      IsPPTChannel Φ → IsPPTChannel Ψ → IsEntanglementBreaking (Ψ.comp Φ)

/-- A yes/no measurement effect (two-outcome POVM element) `M` on `ℂ^{d_B} ⊗ ℂ^{d_C}` satisfies
`0 ⪯ M ⪯ I`. -/
def IsMeasurementEffect {dB dC : ℕ} (M : Mat (Fin dB × Fin dC)) : Prop :=
  M.PosSemidef ∧ (1 - M).PosSemidef

/-- Embedding `I_A ⊗ M_{BC} ⊗ I_D` of a middle-system operator `M_{BC}` into the four-party space
`(A ⊗ B) ⊗ (C ⊗ D)`. -/
def liftBC {dA dB dC dD : ℕ} (M : Mat (Fin dB × Fin dC)) :
    Mat ((Fin dA × Fin dB) × (Fin dC × Fin dD)) :=
  Matrix.of fun x y =>
    if x.1.1 = y.1.1 ∧ x.2.2 = y.2.2 then M (x.1.2, x.2.1) (y.1.2, y.2.1) else 0

/-- Partial trace `Tr_{BC}` tracing out the middle systems `B` and `C` from a four-party operator
on `(A ⊗ B) ⊗ (C ⊗ D)`, leaving an operator on the outer systems `A ⊗ D`. -/
def partialTraceBC {dA dB dC dD : ℕ}
    (W : Mat ((Fin dA × Fin dB) × (Fin dC × Fin dD))) : Mat (Fin dA × Fin dD) :=
  Matrix.of fun a b => ∑ j : Fin dB, ∑ k : Fin dC, W ((a.1, j), (k, a.2)) ((b.1, j), (k, b.2))

/-- Unnormalized outer-system operator `Tr_{BC}[(I_A ⊗ M_{BC} ⊗ I_D)(ρ_{AB} ⊗ ρ_{CD})]` produced
by entanglement swapping across two independently prepared bipartite states `ρ_{AB}` and `ρ_{CD}`. -/
def swappedUnnormalized {dA dB dC dD : ℕ}
    (ρAB : Mat (Fin dA × Fin dB)) (ρCD : Mat (Fin dC × Fin dD))
    (M_BC : Mat (Fin dB × Fin dC)) : Mat (Fin dA × Fin dD) :=
  partialTraceBC (liftBC M_BC * (ρAB ⊗ₖ ρCD))

/-- The entanglement-swapping formulation of the PPT-squared conjecture (Christandl 2012, IQOQI
Problem 38): for any independently prepared PPT states `ρ_{AB}` and `ρ_{CD}` on finite-dimensional
systems with `d_A, d_B, d_C, d_D ≥ 2` and any joint measurement effect `0 ⪯ M_{BC} ⪯ I_{BC}` on
the middle systems with positive outcome probability `p = Re Tr(W) > 0`, the conditional state
`p⁻¹ W` on `A ⊗ D` is separable. -/
def PPTSwappingConjecture : Prop :=
  ∀ (dA dB dC dD : ℕ), 2 ≤ dA → 2 ≤ dB → 2 ≤ dC → 2 ≤ dD →
    ∀ (ρAB : Mat (Fin dA × Fin dB)) (ρCD : Mat (Fin dC × Fin dD))
      (M_BC : Mat (Fin dB × Fin dC)),
      IsPPTState ρAB → IsPPTState ρCD → IsMeasurementEffect M_BC →
      let W := swappedUnnormalized ρAB ρCD M_BC
      0 < W.trace.re →
      IsSeparableState ((W.trace)⁻¹ • W)

namespace PPTSquaredDisproof

/-! ### Section 1: Combinatorial parameters and exact inequalities -/

irreducible_def p : ℕ := 257
def k : ℕ := 4 * p
def K : ℕ := k ^ 3
def b : ℕ := (k - 1).choose (2 * p - 1)
def a0 : ℕ := ∑ j ∈ Finset.range p, k.choose j
def Q : ℕ := b ^ 3
def kappa : ℕ := 3 * a0 * b ^ 2

lemma p_eq : p = 257 := p_def

lemma p_prime : Nat.Prime p := by
  rw [p_eq]
  norm_num

instance : Fact (Nat.Prime p) := ⟨p_prime⟩

instance : NeZero k := ⟨by unfold k; rw [p_eq]; norm_num⟩

lemma two_mul_choose_half {n : ℕ} (hn : 1 ≤ n) :
    2 * (2 * n - 1).choose (n - 1) = (2 * n).choose n := by
  cases n with
  | zero => omega
  | succ m =>
    have h1 : (2 * (m + 1)).choose (m + 1) =
        (2 * m + 1).choose m + (2 * m + 1).choose (m + 1) := by
      have := Nat.choose_succ_succ (2 * m + 1) m
      simpa [show 2 * (m + 1) = 2 * m + 1 + 1 by omega] using this
    have h2 : (2 * m + 1).choose (m + 1) = (2 * m + 1).choose m := by
      rw [Nat.choose_symm_of_eq_add (by omega : 2 * m + 1 = (m + 1) + m)]
    have h3 : 2 * (m + 1) - 1 = 2 * m + 1 := by omega
    rw [h3, Nat.add_sub_cancel, h1, h2]
    ring

lemma two_mul_b : 2 * b = k.choose (2 * p) := by
  have hk : k = 2 * (2 * p) := by unfold k; ring
  have hp : 1 ≤ 2 * p := by rw [p_eq]; norm_num
  unfold b
  rw [hk]
  exact two_mul_choose_half hp

lemma sixteen_pow_le_aux (q : ℕ) :
    16 ^ q ≤ (4 * q + 1) * (4 * q).choose (2 * q) := by
  have h1 : 16 ^ q = 2 ^ (4 * q) := by
    rw [show (16 : ℕ) = 2 ^ 4 by norm_num, ← pow_mul]
  rw [h1, ← Nat.sum_range_choose (4 * q)]
  calc
    ∑ m ∈ Finset.range (4 * q + 1), (4 * q).choose m
        ≤ ∑ _m ∈ Finset.range (4 * q + 1), (4 * q).choose (2 * q) := by
          refine Finset.sum_le_sum fun m _ => ?_
          have hmid : (4 * q) / 2 = 2 * q := by omega
          rw [← hmid]
          exact Nat.choose_le_middle m (4 * q)
    _ = (4 * q + 1) * (4 * q).choose (2 * q) := by simp

lemma sixteen_pow_le : 16 ^ p ≤ (4 * p + 1) * (2 * b) := by
  rw [two_mul_b]
  unfold k
  exact sixteen_pow_le_aux p

lemma choose_le_of_le_of_le_half {n r j : ℕ} (hr : r ≤ n / 2) (hj : j ≤ r) :
    n.choose j ≤ n.choose r := by
  induction hj with
  | refl => exact le_rfl
  | @step m hm ih =>
    exact le_trans (ih (by omega)) (Nat.choose_le_succ_of_lt_half_left (by omega))

lemma a0_le : a0 ≤ p * k.choose p := by
  unfold a0 k
  calc
    ∑ j ∈ Finset.range p, (4 * p).choose j
        ≤ ∑ _j ∈ Finset.range p, (4 * p).choose p := by
          refine Finset.sum_le_sum fun j hj => choose_le_of_le_of_le_half (by omega) ?_
          exact le_of_lt (Finset.mem_range.mp hj)
    _ = p * (4 * p).choose p := by simp

lemma choose_mul_27_pow_le_aux (q : ℕ) : (4 * q).choose q * 27 ^ q ≤ 256 ^ q := by
  have hterm : 1 ^ q * 3 ^ (4 * q - q) * (4 * q).choose q ≤ (1 + 3) ^ (4 * q) := by
    rw [add_pow]
    exact Finset.single_le_sum (f := fun m => 1 ^ m * 3 ^ (4 * q - m) * (4 * q).choose m)
      (fun _ _ => Nat.zero_le _) (Finset.mem_range.mpr (by omega))
  have h27 : 3 ^ (4 * q - q) = 27 ^ q := by
    rw [show 4 * q - q = 3 * q by omega, pow_mul]
    norm_num
  have h256 : (1 + 3) ^ (4 * q) = 256 ^ q := by
    rw [show (1 + 3 : ℕ) = 4 by norm_num, pow_mul]
    norm_num
  rw [one_pow, one_mul, h27, h256, mul_comm] at hterm
  exact hterm

lemma choose_mul_27_pow_le : k.choose p * 27 ^ p ≤ 256 ^ p := by
  unfold k
  exact choose_mul_27_pow_le_aux p

lemma three_mul_a0_mul_K_lt_b : 3 * a0 * K < b := by
  have h1 : a0 * 27 ^ p ≤ p * 256 ^ p := by
    calc
      a0 * 27 ^ p ≤ (p * k.choose p) * 27 ^ p := Nat.mul_le_mul_right _ a0_le
      _ = p * (k.choose p * 27 ^ p) := by ring
      _ ≤ p * 256 ^ p := Nat.mul_le_mul_left _ choose_mul_27_pow_le
  have h2 : a0 * 27 ^ p * 16 ^ p ≤ (2 * p * (4 * p + 1)) * (256 ^ p * b) := by
    calc
      a0 * 27 ^ p * 16 ^ p
          ≤ (p * 256 ^ p) * ((4 * p + 1) * (2 * b)) := Nat.mul_le_mul h1 sixteen_pow_le
      _ = (2 * p * (4 * p + 1)) * (256 ^ p * b) := by ring
  have h256 : 256 ^ p = 16 ^ p * 16 ^ p := by
    rw [← mul_pow]; norm_num
  have h3 : a0 * 27 ^ p ≤ (2 * p * (4 * p + 1)) * 16 ^ p * b := by
    have h16pos : 0 < 16 ^ p := by positivity
    rw [h256] at h2
    have h2' : a0 * 27 ^ p * 16 ^ p ≤ ((2 * p * (4 * p + 1)) * 16 ^ p * b) * 16 ^ p := by
      linarith
    exact Nat.le_of_mul_le_mul_right h2' h16pos
  have h4 : (3 * a0 * K) * 27 ^ p ≤ (6 * K * p * (4 * p + 1)) * 16 ^ p * b := by
    calc
      (3 * a0 * K) * 27 ^ p = (3 * K) * (a0 * 27 ^ p) := by ring
      _ ≤ (3 * K) * ((2 * p * (4 * p + 1)) * 16 ^ p * b) := Nat.mul_le_mul_left _ h3
      _ = (6 * K * p * (4 * p + 1)) * 16 ^ p * b := by ring
  have hconst : 6 * K * p * (4 * p + 1) < 2 ^ 55 := by
    unfold K k
    rw [p_eq]
    norm_num
  have hpow : 2 ^ 55 * 16 ^ p < 27 ^ p := by
    rw [p_eq]
    have hstep : 2 * 16 ^ 2 < 27 ^ 2 := by norm_num
    have h128 : (2 * 16 ^ 2) ^ 128 ≤ (27 ^ 2) ^ 128 := Nat.pow_le_pow_left (le_of_lt hstep) 128
    have h128' : 2 ^ 128 * 16 ^ 256 ≤ 27 ^ 256 := by
      have h1 : (2 * 16 ^ 2) ^ 128 = 2 ^ 128 * 16 ^ 256 := by
        rw [mul_pow, ← pow_mul]
      have h2 : (27 ^ 2) ^ 128 = 27 ^ 256 := by
        rw [← pow_mul]
      rw [h1, h2] at h128
      exact h128
    have h55 : 2 ^ 55 ≤ 2 ^ 128 := Nat.pow_le_pow_right (by norm_num) (by norm_num)
    calc
      2 ^ 55 * 16 ^ 257 = (2 ^ 55 * 16 ^ 256) * 16 := by
        rw [show 16 ^ 257 = 16 ^ 256 * 16 from pow_succ 16 256, mul_assoc]
      _ ≤ (2 ^ 128 * 16 ^ 256) * 16 := Nat.mul_le_mul_right 16 (Nat.mul_le_mul_right _ h55)
      _ ≤ 27 ^ 256 * 16 := Nat.mul_le_mul_right 16 h128'
      _ < 27 ^ 256 * 27 := Nat.mul_lt_mul_of_pos_left (by norm_num) (by positivity)
      _ = 27 ^ 257 := (pow_succ 27 256).symm
  have hbpos : 0 < b := by
    have hpos : 0 < (4 * p + 1) * (2 * b) := lt_of_lt_of_le (by positivity) sixteen_pow_le
    exact Nat.pos_of_ne_zero fun h => by simp [h] at hpos
  have h5 : (3 * a0 * K) * 27 ^ p < b * 27 ^ p := by
    calc
      (3 * a0 * K) * 27 ^ p
          ≤ (6 * K * p * (4 * p + 1)) * 16 ^ p * b := h4
      _ ≤ 2 ^ 55 * 16 ^ p * b :=
          Nat.mul_le_mul_right b (Nat.mul_le_mul_right _ (le_of_lt hconst))
      _ < 27 ^ p * b := Nat.mul_lt_mul_of_pos_right hpow hbpos
      _ = b * 27 ^ p := Nat.mul_comm _ _
  exact Nat.lt_of_mul_lt_mul_right h5

lemma a0_pos : 0 < a0 := by
  unfold a0
  have h0 : 0 ∈ Finset.range p := Finset.mem_range.mpr (by rw [p_eq]; norm_num)
  have hle := Finset.single_le_sum (f := fun j => k.choose j) (fun _ _ => Nat.zero_le _) h0
  rw [Nat.choose_zero_right] at hle
  omega

lemma K_pos : 0 < K := by unfold K k; rw [p_eq]; norm_num

lemma eight_le_b : 8 ≤ b := by
  have h := three_mul_a0_mul_K_lt_b
  have ha : 1 ≤ a0 := a0_pos
  have hK : 8 ≤ K := by unfold K k; rw [p_eq]; norm_num
  have : 3 * 1 * 8 ≤ 3 * a0 * K := by
    exact Nat.mul_le_mul (Nat.mul_le_mul_left 3 ha) hK
  omega

lemma b_pos : 0 < b := by linarith [eight_le_b]
lemma Q_pos : 0 < Q := by unfold Q; exact pow_pos b_pos 3
lemma eight_le_Q : 8 ≤ Q := by
  unfold Q
  have h1 : 8 ≤ b := eight_le_b
  have h2 : 8 ^ 3 ≤ b ^ 3 := Nat.pow_le_pow_left h1 3
  omega

lemma K_mul_kappa_lt_Q : K * kappa < Q := by
  unfold kappa Q
  have h : 3 * a0 * K * b ^ 2 < b * b ^ 2 :=
    Nat.mul_lt_mul_of_pos_right three_mul_a0_mul_K_lt_b (pow_pos b_pos 2)
  linarith [show K * (3 * a0 * b ^ 2) = 3 * a0 * K * b ^ 2 by ring,
            show b ^ 3 = b * b ^ 2 by ring]

/-! ### Section 2: Restricted intersections and fiber amplification -/

abbrev UType : Type := {A : Finset (Fin k) // A.card = 2 * p ∧ (0 : Fin k) ∈ A}

lemma card_UType : Fintype.card UType = b := by
  let e : UType ≃ {S : Finset (Fin k) // S ∈ (Finset.univ.erase (0 : Fin k)).powersetCard (2 * p - 1)} :=
    { toFun := fun A => ⟨A.1.erase 0, by
        rw [Finset.mem_powersetCard]
        refine ⟨fun x hx => ?_, ?_⟩
        · exact Finset.mem_erase.mpr ⟨(Finset.mem_erase.mp hx).1, Finset.mem_univ x⟩
        · rw [Finset.card_erase_of_mem A.2.2, A.2.1]⟩
      invFun := fun S => ⟨insert 0 S.1, by
        have hS := Finset.mem_powersetCard.mp S.2
        have h0 : (0 : Fin k) ∉ S.1 := fun h => (Finset.mem_erase.mp (hS.1 h)).1 rfl
        refine ⟨?_, Finset.mem_insert_self 0 S.1⟩
        rw [Finset.card_insert_of_notMem h0, hS.2]
        have hp1 : 1 ≤ 2 * p := by rw [p_eq]; norm_num
        omega⟩
      left_inv := fun A => by
        ext1
        exact Finset.insert_erase A.2.2
      right_inv := fun S => by
        ext1
        have hS := Finset.mem_powersetCard.mp S.2
        have h0 : (0 : Fin k) ∉ S.1 := fun h => (Finset.mem_erase.mp (hS.1 h)).1 rfl
        exact Finset.erase_insert h0 }
  rw [Fintype.card_congr e, Fintype.card_coe, Finset.card_powersetCard,
      Finset.card_erase_of_mem (Finset.mem_univ _), Finset.card_univ, Fintype.card_fin]
  rfl

def baseOrth (A B : UType) : Prop := (A.1 ∩ B.1).card = p

instance : DecidableRel baseOrth := fun A B => inferInstanceAs (Decidable ((A.1 ∩ B.1).card = p))

lemma baseOrth_symm {A B : UType} (h : baseOrth A B) : baseOrth B A := by
  unfold baseOrth at *; rwa [Finset.inter_comm]

theorem restricted_intersections (F : Finset UType)
    (hF : ∀ A ∈ F, ∀ B ∈ F, A ≠ B → ¬ baseOrth A B) : F.card ≤ a0 := by
  let Small : Finset (Finset (Fin k)) :=
    (Finset.univ : Finset (Fin k)).powerset.filter (fun S => S.card < p)
  have hSmall_card : Small.card = a0 := by
    have hdisj : Small = (Finset.range p).biUnion (fun j => (Finset.univ : Finset (Fin k)).powersetCard j) := by
      ext S
      simp [Small, Finset.mem_biUnion, Finset.mem_powersetCard]
    rw [hdisj, Finset.card_biUnion]
    · unfold a0
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Finset.card_powersetCard, Finset.card_univ, Fintype.card_fin]
    · intro i _ j _ hij
      change Disjoint _ _
      rw [Finset.disjoint_left]
      intro S hi hj
      exact hij ((Finset.mem_powersetCard.mp hi).2.symm.trans (Finset.mem_powersetCard.mp hj).2)
  let evalMap : (Small → ZMod p) →ₗ[ZMod p] (F → ZMod p) :=
    { toFun := fun c B => ∑ S : Small, c S * (if S.1 ⊆ B.1.1 then 1 else 0)
      map_add' := fun c₁ c₂ => by
        ext B
        simp only [Pi.add_apply, add_mul, Finset.sum_add_distrib]
      map_smul' := fun r c => by
        ext B
        simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, mul_assoc, Finset.mul_sum] }
  have hsingle : ∀ A : F, Pi.single A (1 : ZMod p) ∈ LinearMap.range evalMap := by
    intro A
    -- Express `fun B => 1 - (∑ h ∈ A.1.1, if h ∈ B.1.1 then 1 else 0) ^ (p - 1)` in range of evalMap
    have hpow_in_range :
        (fun B : F => (∑ h ∈ A.1.1, (if h ∈ B.1.1 then (1 : ZMod p) else 0)) ^ (p - 1)) ∈
          LinearMap.range evalMap := by
      have h_eq :
          (fun B : F => (∑ h ∈ A.1.1, (if h ∈ B.1.1 then (1 : ZMod p) else 0)) ^ (p - 1)) =
          ∑ f : Fin (p - 1) → A.1.1,
            evalMap (Pi.single ⟨Finset.univ.image (fun i => (f i).1), by
              simp only [Small, Finset.mem_filter, Finset.mem_powerset, Finset.subset_univ, true_and]
              calc
                (Finset.univ.image (fun i : Fin (p - 1) => (f i).1)).card
                    ≤ (Finset.univ : Finset (Fin (p - 1))).card := Finset.card_image_le
                _ = p - 1 := by simp
                _ < p := by rw [p_eq]; norm_num⟩ 1) := by
        ext B
        rw [Finset.sum_apply, ← Finset.sum_attach A.1.1, ← Finset.univ_eq_attach]
        have hsp : (∑ h : A.1.1, (if h.1 ∈ B.1.1 then (1 : ZMod p) else 0)) ^ (p - 1) =
            ∑ f : Fin (p - 1) → A.1.1, ∏ i : Fin (p - 1), (if (f i).1 ∈ B.1.1 then (1 : ZMod p) else 0) := by
          simpa using Fintype.sum_pow (fun h : A.1.1 => if h.1 ∈ B.1.1 then (1 : ZMod p) else 0) (p - 1)
        rw [hsp]
        refine Finset.sum_congr rfl fun f _ => ?_
        simp only [evalMap, LinearMap.coe_mk, AddHom.coe_mk, Pi.single_apply, ite_mul, one_mul,
          zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
        by_cases hsub : Finset.univ.image (fun i : Fin (p - 1) => (f i).1) ⊆ B.1.1
        · rw [if_pos hsub]
          refine Finset.prod_eq_one fun i _ => ?_
          rw [if_pos (hsub (Finset.mem_image_of_mem _ (Finset.mem_univ i)))]
        · rw [if_neg hsub]
          rw [Finset.subset_iff] at hsub
          push_neg at hsub
          obtain ⟨x, hximg, hxB⟩ := hsub
          obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hximg
          exact Finset.prod_eq_zero (Finset.mem_univ i) (if_neg hxB)
      rw [h_eq]
      exact Submodule.sum_mem _ fun f _ => LinearMap.mem_range_self evalMap _
    have hone_in_range : (fun _ : F => (1 : ZMod p)) ∈ LinearMap.range evalMap := by
      refine ⟨Pi.single ⟨∅, by simp [Small, p_eq]⟩ 1, ?_⟩
      ext B
      simp only [evalMap, LinearMap.coe_mk, AddHom.coe_mk, Pi.single_apply, ite_mul, one_mul,
        zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, Finset.empty_subset]
    have hdiff : (fun B : F => (1 : ZMod p) -
        (∑ h ∈ A.1.1, (if h ∈ B.1.1 then (1 : ZMod p) else 0)) ^ (p - 1)) =
        Pi.single A (1 : ZMod p) := by
      ext B
      have hsum : (∑ h ∈ A.1.1, (if h ∈ B.1.1 then (1 : ZMod p) else 0)) =
          ((A.1.1 ∩ B.1.1).card : ZMod p) := by
        rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_one]
        congr 1
      rw [hsum]
      by_cases hAB : B = A
      · subst hAB
        rw [Finset.inter_self, B.1.2.1, Pi.single_eq_same]
        have h2p : ((2 * p : ℕ) : ZMod p) = 0 := by simp
        have hp1 : p - 1 ≠ 0 := by rw [p_eq]; norm_num
        rw [h2p, zero_pow hp1, sub_zero]
      · rw [Pi.single_eq_of_ne hAB]
        have hne_val : A.1 ≠ B.1 := fun h => hAB (Subtype.ext h.symm)
        have hne_orth : (A.1.1 ∩ B.1.1).card ≠ p := hF A.1 A.2 B.1 B.2 hne_val
        have hpos : 0 < (A.1.1 ∩ B.1.1).card :=
          Finset.card_pos.mpr ⟨0, Finset.mem_inter.mpr ⟨A.1.2.2, B.1.2.2⟩⟩
        have hlt : (A.1.1 ∩ B.1.1).card < 2 * p := by
          have hle : (A.1.1 ∩ B.1.1).card ≤ A.1.1.card := Finset.card_le_card Finset.inter_subset_left
          rw [A.1.2.1] at hle
          rcases eq_or_lt_of_le hle with heq | hlt
          · exfalso
            have hsub1 : A.1.1 ∩ B.1.1 = A.1.1 :=
              Finset.eq_of_subset_of_card_le Finset.inter_subset_left (by rw [heq, A.1.2.1])
            have hsub2 : A.1.1 ⊆ B.1.1 := hsub1 ▸ Finset.inter_subset_right
            have heqAB : A.1.1 = B.1.1 :=
              Finset.eq_of_subset_of_card_le hsub2 (by rw [A.1.2.1, B.1.2.1])
            exact hne_val (Subtype.ext heqAB)
          · exact hlt
        have hnz : ((A.1.1 ∩ B.1.1).card : ZMod p) ≠ 0 := by
          rw [Ne, ZMod.natCast_eq_zero_iff]
          intro hdvd
          obtain ⟨m, hm⟩ := hdvd
          have hppos : 0 < p := by rw [p_eq]; norm_num
          have hm_ge : 1 ≤ m := by
            rcases m with _ | m
            · rw [mul_zero] at hm; omega
            · omega
          have hm_lt : m < 2 := by nlinarith
          have hm1 : m = 1 := by omega
          subst hm1
          exact hne_orth (by simpa using hm)
        rw [ZMod.pow_card_sub_one_eq_one hnz, sub_self]
    rw [← hdiff]
    exact Submodule.sub_mem _ hone_in_range hpow_in_range
  have hsurj : Function.Surjective evalMap := by
    intro v
    have hv : v = ∑ A : F, v A • Pi.single A (1 : ZMod p) := by
      ext B
      simp [Finset.sum_apply, Pi.single_apply]
    rw [← LinearMap.mem_range, hv]
    exact Submodule.sum_mem _ fun A _ => Submodule.smul_mem _ _ (hsingle A)
  have hrank := LinearMap.finrank_le_finrank_of_surjective hsurj
  simpa [Module.finrank_pi, Fintype.card_coe, hSmall_card] using hrank

def sVec (A : UType) : Fin k → ℝ :=
  fun h => (if h ∈ A.1 then (1 : ℝ) else -1) / Real.sqrt (k : ℝ)

lemma sVec_dot (A B : UType) :
    ∑ h : Fin k, sVec A h * sVec B h = ((A.1 ∩ B.1).card : ℝ) / (p : ℝ) - 1 := by
  unfold sVec
  have hkpos : (0 : ℝ) < (k : ℝ) := by unfold k; rw [p_eq]; norm_num
  have hsq : Real.sqrt (k : ℝ) * Real.sqrt (k : ℝ) = (k : ℝ) := Real.mul_self_sqrt (le_of_lt hkpos)
  have hrew : ∀ h : Fin k,
      ((if h ∈ A.1 then (1 : ℝ) else -1) / Real.sqrt (k : ℝ)) *
        ((if h ∈ B.1 then (1 : ℝ) else -1) / Real.sqrt (k : ℝ)) =
      (4 * (if h ∈ A.1 ∩ B.1 then (1 : ℝ) else 0) -
        2 * (if h ∈ A.1 then (1 : ℝ) else 0) -
        2 * (if h ∈ B.1 then (1 : ℝ) else 0) + 1) / (k : ℝ) := by
    intro h
    rw [div_mul_div_comm, hsq]
    congr 1
    by_cases hA : h ∈ A.1 <;> by_cases hB : h ∈ B.1 <;> simp [hA, hB] <;> norm_num
  simp_rw [hrew, ← Finset.sum_div, Finset.sum_add_distrib, Finset.sum_sub_distrib,
    ← Finset.mul_sum]
  have hsum_ind : ∀ S : Finset (Fin k),
      (∑ h : Fin k, if h ∈ S then (1 : ℝ) else 0) = (S.card : ℝ) := by
    intro S
    simp
  rw [hsum_ind (A.1 ∩ B.1), hsum_ind A.1, hsum_ind B.1, A.2.1, B.2.1]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one]
  have hpne : (p : ℝ) ≠ 0 := by rw [p_eq]; norm_num
  have hkeq : (k : ℝ) = 4 * (p : ℝ) := by unfold k; push_cast; ring
  rw [hkeq]
  push_cast
  field_simp [hpne]
  ring

lemma sVec_dot_self (A : UType) : ∑ h : Fin k, sVec A h * sVec A h = 1 := by
  rw [sVec_dot, Finset.inter_self, A.2.1]
  have hpne : (p : ℝ) ≠ 0 := by rw [p_eq]; norm_num
  push_cast
  field_simp [hpne]
  ring

lemma sVec_dot_eq_zero_iff (A B : UType) :
    (∑ h : Fin k, sVec A h * sVec B h = 0) ↔ baseOrth A B := by
  rw [sVec_dot, sub_eq_zero]
  unfold baseOrth
  have hpne : (p : ℝ) ≠ 0 := by rw [p_eq]; norm_num
  rw [div_eq_one_iff_eq hpne]
  exact_mod_cast Iff.rfl

def tupleOrth {t : ℕ} (x y : Fin t → UType) : Prop := ∃ i : Fin t, baseOrth (x i) (y i)

theorem fiber_amplification :
    ∀ (t : ℕ), 1 ≤ t →
      ∀ (R : Finset (Fin t → UType)),
        (¬ ∃ S ⊆ R, S.card = 2 ^ t ∧ ∀ x ∈ S, ∀ y ∈ S, x ≠ y → tupleOrth x y) →
        R.card ≤ t * a0 * b ^ (t - 1) := by
  classical
  intro t ht
  induction t with
  | zero => omega
  | succ t ih =>
    cases t with
    | zero =>
      intro R hR
      let F : Finset UType := R.image (fun f => f 0)
      have hcard : F.card = R.card := by
        refine Finset.card_image_of_injective R ?_
        intro f g hfg
        funext i
        rw [Fin.eq_zero i]
        exact hfg
      have hF : ∀ A ∈ F, ∀ B ∈ F, A ≠ B → ¬ baseOrth A B := by
        intro A hA B hB hne horth
        obtain ⟨f, hfR, rfl⟩ := Finset.mem_image.mp hA
        obtain ⟨g, hgR, rfl⟩ := Finset.mem_image.mp hB
        apply hR
        refine ⟨{f, g}, ?_, ?_, ?_⟩
        · intro x hx
          simp only [Finset.mem_insert, Finset.mem_singleton] at hx
          rcases hx with rfl | rfl <;> assumption
        · exact Finset.card_pair (fun h => hne (congrArg (fun u => u 0) h))
        · intro x hx y hy hxy
          simp only [Finset.mem_insert, Finset.mem_singleton] at hx hy
          rcases hx with rfl | rfl <;> rcases hy with rfl | rfl
          · exact absurd rfl hxy
          · exact ⟨0, horth⟩
          · exact ⟨0, baseOrth_symm horth⟩
          · exact absurd rfl hxy
      simpa [hcard] using restricted_intersections F hF
    | succ t =>
      intro R hR
      let n := t + 1
      have hn : 1 ≤ n := Nat.succ_le_succ (Nat.zero_le t)
      let fiber : UType → Finset (Fin n → UType) := fun a =>
        Finset.univ.filter (fun g => Fin.cons a g ∈ R)
      let G : Finset UType := Finset.univ.filter fun a =>
        ∃ S ⊆ fiber a, S.card = 2 ^ n ∧ ∀ x ∈ S, ∀ y ∈ S, x ≠ y → tupleOrth x y
      have hG_no_orth : ∀ A ∈ G, ∀ B ∈ G, A ≠ B → ¬ baseOrth A B := by
        intro A hA B hB hAB horth
        obtain ⟨S₁, hS₁sub, hS₁card, hS₁orth⟩ := (Finset.mem_filter.mp hA).2
        obtain ⟨S₂, hS₂sub, hS₂card, hS₂orth⟩ := (Finset.mem_filter.mp hB).2
        let T₁ := S₁.image (Fin.cons (α := fun _ : Fin (n + 1) => UType) A)
        let T₂ := S₂.image (Fin.cons (α := fun _ : Fin (n + 1) => UType) B)
        have hinj : ∀ a : UType,
            Function.Injective (Fin.cons (α := fun _ : Fin (n + 1) => UType) a) := by
          intro a g₁ g₂ h
          funext i
          have := congrFun h i.succ
          simpa using this
        have hdisj : Disjoint T₁ T₂ := by
          rw [Finset.disjoint_left]
          intro x hx₁ hx₂
          obtain ⟨g₁, _, rfl⟩ := Finset.mem_image.mp hx₁
          obtain ⟨g₂, _, heq⟩ := Finset.mem_image.mp hx₂
          have h0 := congrFun heq 0
          simp at h0
          exact hAB h0.symm
        apply hR
        refine ⟨T₁ ∪ T₂, ?_, ?_, ?_⟩
        · intro x hx
          rcases Finset.mem_union.mp hx with hx₁ | hx₂
          · obtain ⟨g, hg, rfl⟩ := Finset.mem_image.mp hx₁
            exact (Finset.mem_filter.mp (hS₁sub hg)).2
          · obtain ⟨g, hg, rfl⟩ := Finset.mem_image.mp hx₂
            exact (Finset.mem_filter.mp (hS₂sub hg)).2
        · rw [Finset.card_union_of_disjoint hdisj,
              Finset.card_image_of_injective _ (hinj A),
              Finset.card_image_of_injective _ (hinj B), hS₁card, hS₂card]
          ring
        · intro x hx y hy hxy
          rcases Finset.mem_union.mp hx with hx₁ | hx₂ <;>
          rcases Finset.mem_union.mp hy with hy₁ | hy₂
          · obtain ⟨g₁, hg₁, rfl⟩ := Finset.mem_image.mp hx₁
            obtain ⟨g₂, hg₂, rfl⟩ := Finset.mem_image.mp hy₁
            have hne : g₁ ≠ g₂ := fun h => hxy (congrArg _ h)
            obtain ⟨i, hi⟩ := hS₁orth g₁ hg₁ g₂ hg₂ hne
            exact ⟨i.succ, by simpa using hi⟩
          · obtain ⟨g₁, _, rfl⟩ := Finset.mem_image.mp hx₁
            obtain ⟨g₂, _, rfl⟩ := Finset.mem_image.mp hy₂
            exact ⟨0, by simpa using horth⟩
          · obtain ⟨g₁, _, rfl⟩ := Finset.mem_image.mp hx₂
            obtain ⟨g₂, _, rfl⟩ := Finset.mem_image.mp hy₁
            exact ⟨0, by simpa using baseOrth_symm horth⟩
          · obtain ⟨g₁, hg₁, rfl⟩ := Finset.mem_image.mp hx₂
            obtain ⟨g₂, hg₂, rfl⟩ := Finset.mem_image.mp hy₂
            have hne : g₁ ≠ g₂ := fun h => hxy (congrArg _ h)
            obtain ⟨i, hi⟩ := hS₂orth g₁ hg₁ g₂ hg₂ hne
            exact ⟨i.succ, by simpa using hi⟩
      have hG_card : G.card ≤ a0 := restricted_intersections G hG_no_orth
      have hR_sum : R.card = ∑ a : UType, (fiber a).card := by
        have heq : R = (Finset.univ : Finset UType).biUnion (fun a => (fiber a).image (Fin.cons a)) := by
          ext f
          simp only [Finset.mem_biUnion, Finset.mem_univ, true_and, Finset.mem_image, fiber,
            Finset.mem_filter]
          constructor
          · intro hf
            refine ⟨f 0, fun i => f i.succ, ?_, ?_⟩
            · have hcons : Fin.cons (f 0) (fun i => f i.succ) = f := Fin.cons_self_tail f
              rw [hcons]; exact hf
            · exact Fin.cons_self_tail f
          · rintro ⟨a, g, hg, rfl⟩
            exact hg
        rw [heq, Finset.card_biUnion]
        · refine Finset.sum_congr rfl fun a _ => Finset.card_image_of_injective _ ?_
          intro g₁ g₂ h
          funext i
          simpa using congrFun h i.succ
        · intro a₁ _ a₂ _ hne
          change Disjoint _ _
          rw [Finset.disjoint_left]
          intro x hx₁ hx₂
          obtain ⟨g₁, _, rfl⟩ := Finset.mem_image.mp hx₁
          obtain ⟨g₂, _, h⟩ := Finset.mem_image.mp hx₂
          have h0 := congrFun h 0
          simp at h0
          exact hne h0.symm
      have hsplit : ∑ a : UType, (fiber a).card =
          ∑ a ∈ G, (fiber a).card + ∑ a ∈ Finset.univ \ G, (fiber a).card := by
        rw [← Finset.sum_union Finset.disjoint_sdiff]
        congr 1
        ext a
        simp
      have hsumG : ∑ a ∈ G, (fiber a).card ≤ a0 * b ^ n := by
        calc
          ∑ a ∈ G, (fiber a).card
              ≤ ∑ _a ∈ G, b ^ n := by
                refine Finset.sum_le_sum fun a _ => ?_
                calc
                  (fiber a).card ≤ Fintype.card (Fin n → UType) := Finset.card_le_univ _
                  _ = b ^ n := by simp [card_UType]
          _ = G.card * b ^ n := by simp
          _ ≤ a0 * b ^ n := Nat.mul_le_mul_right _ hG_card
      have hsumNotG : ∑ a ∈ Finset.univ \ G, (fiber a).card ≤ b * (n * a0 * b ^ (n - 1)) := by
        calc
          ∑ a ∈ Finset.univ \ G, (fiber a).card
              ≤ ∑ _a ∈ Finset.univ \ G, n * a0 * b ^ (n - 1) := by
                refine Finset.sum_le_sum fun a ha => ?_
                have hnotG : a ∉ G := (Finset.mem_sdiff.mp ha).2
                have hno : ¬ ∃ S ⊆ fiber a, S.card = 2 ^ n ∧
                    ∀ x ∈ S, ∀ y ∈ S, x ≠ y → tupleOrth x y := by
                  simpa [G] using hnotG
                exact ih hn (fiber a) hno
          _ = (Finset.univ \ G).card * (n * a0 * b ^ (n - 1)) := by simp
          _ ≤ b * (n * a0 * b ^ (n - 1)) := by
                refine Nat.mul_le_mul_right _ ?_
                calc
                  (Finset.univ \ G).card ≤ (Finset.univ : Finset UType).card :=
                    Finset.card_le_card Finset.sdiff_subset
                  _ = b := by rw [Finset.card_univ, card_UType]
      have hbn : b * b ^ (n - 1) = b ^ n := by
        change b * b ^ (t + 1 - 1) = b ^ (t + 1)
        simp [pow_succ']
      calc
        R.card = ∑ a ∈ G, (fiber a).card + ∑ a ∈ Finset.univ \ G, (fiber a).card := by
          rw [hR_sum, hsplit]
        _ ≤ a0 * b ^ n + b * (n * a0 * b ^ (n - 1)) := Nat.add_le_add hsumG hsumNotG
        _ = a0 * b ^ n + n * a0 * (b * b ^ (n - 1)) := by ring
        _ = (n + 1) * a0 * b ^ n := by rw [hbn]; ring

abbrev QIdx : Type := Fin 3 → UType
abbrev KIdx : Type := Fin 3 → Fin k

lemma card_QIdx : Fintype.card QIdx = Q := by
  simp [QIdx, Q, card_UType]

lemma card_KIdx : Fintype.card KIdx = K := by
  simp [KIdx, K]

def uVec (q : QIdx) (x : KIdx) : ℝ := ∏ i : Fin 3, sVec (q i) (x i)

def cGram (q r : QIdx) : ℝ := ∑ x : KIdx, uVec q x * uVec r x

lemma cGram_eq_prod (q r : QIdx) :
    cGram q r = ∏ i : Fin 3, ∑ h : Fin k, sVec (q i) h * sVec (r i) h := by
  unfold cGram uVec
  simp_rw [← Finset.prod_mul_distrib]
  exact (Fintype.prod_sum fun i h => sVec (q i) h * sVec (r i) h).symm

lemma cGram_self (q : QIdx) : cGram q q = 1 := by
  rw [cGram_eq_prod]
  simp [sVec_dot_self]

lemma cGram_symm (q r : QIdx) : cGram q r = cGram r q := by
  unfold cGram
  refine Finset.sum_congr rfl fun x _ => mul_comm _ _

lemma cGram_eq_zero_iff (q r : QIdx) : cGram q r = 0 ↔ tupleOrth q r := by
  rw [cGram_eq_prod, Finset.prod_eq_zero_iff]
  simp [sVec_dot_eq_zero_iff, tupleOrth]

lemma sum_cGram_sq_ge :
    (Q : ℝ) ^ 2 ≤ (K : ℝ) * ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 := by
  let M : KIdx → KIdx → ℝ := fun x y => ∑ q : QIdx, uVec q x * uVec q y
  have hsumMsq : ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 = ∑ x : KIdx, ∑ y : KIdx, (M x y) ^ 2 := by
    have hL : ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 =
        ∑ p : QIdx × QIdx, ∑ z : KIdx × KIdx,
          (uVec p.1 z.1 * uVec p.1 z.2) * (uVec p.2 z.1 * uVec p.2 z.2) := by
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun r _ => ?_
      rw [sq, cGram, Finset.sum_mul_sum, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => by ring
    have hR : ∑ x : KIdx, ∑ y : KIdx, (M x y) ^ 2 =
        ∑ z : KIdx × KIdx, ∑ p : QIdx × QIdx,
          (uVec p.1 z.1 * uVec p.1 z.2) * (uVec p.2 z.1 * uVec p.2 z.2) := by
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
      rw [sq, Fintype.sum_prod_type]
      simp only [M, Finset.sum_mul_sum]
    rw [hL, hR, Finset.sum_comm]
  have hdiag_le : ∑ x : KIdx, (M x x) ^ 2 ≤ ∑ x : KIdx, ∑ y : KIdx, (M x y) ^ 2 := by
    refine Finset.sum_le_sum fun x _ => ?_
    exact Finset.single_le_sum (f := fun y => (M x y) ^ 2) (fun y _ => sq_nonneg _) (Finset.mem_univ x)
  have htr : ∑ x : KIdx, M x x = (Q : ℝ) := by
    simp only [M]
    rw [Finset.sum_comm]
    have h1 : ∀ q : QIdx, ∑ x : KIdx, uVec q x * uVec q x = 1 := cGram_self
    simp_rw [h1]
    simp [Q, card_UType]
  have hcs : (∑ x : KIdx, M x x) ^ 2 ≤ (Fintype.card KIdx : ℝ) * ∑ x : KIdx, (M x x) ^ 2 := by
    simpa [Finset.card_univ] using sq_sum_le_card_mul_sum_sq (s := (Finset.univ : Finset KIdx)) (f := fun x => M x x)
  rw [htr, card_KIdx] at hcs
  rw [hsumMsq]
  exact hcs.trans (mul_le_mul_of_nonneg_left hdiag_le (Nat.cast_nonneg K))

/-! ### Section 3: Mermin–Peres parity obstruction -/

abbrev Mat4R := Matrix (Fin 2 × Fin 2) (Fin 2 × Fin 2) ℝ

def I2R : Matrix (Fin 2) (Fin 2) ℝ := 1
def XR : Matrix (Fin 2) (Fin 2) ℝ := !![0, 1; 1, 0]
def ZR : Matrix (Fin 2) (Fin 2) ℝ := !![1, 0; 0, -1]
def JR : Matrix (Fin 2) (Fin 2) ℝ := !![0, -1; 1, 0]

def mpArr : Fin 3 → Fin 3 → Mat4R
  | 0, 0 => XR ⊗ₖ I2R
  | 0, 1 => I2R ⊗ₖ XR
  | 0, 2 => XR ⊗ₖ XR
  | 1, 0 => I2R ⊗ₖ ZR
  | 1, 1 => ZR ⊗ₖ I2R
  | 1, 2 => ZR ⊗ₖ ZR
  | 2, 0 => XR ⊗ₖ ZR
  | 2, 1 => ZR ⊗ₖ XR
  | 2, 2 => -(JR ⊗ₖ JR)

def mpCtx (t : Fin 6) (i : Fin 3) : Mat4R :=
  if h : t.val < 3 then mpArr ⟨t.val, h⟩ i
  else mpArr i ⟨t.val - 3, by omega⟩

def mpSign (t : Fin 6) : ℝ := if t.val = 5 then -1 else 1

lemma XR_symm : XRᵀ = XR := by ext i j; fin_cases i <;> fin_cases j <;> simp [XR]
lemma ZR_symm : ZRᵀ = ZR := by ext i j; fin_cases i <;> fin_cases j <;> simp [ZR]
lemma JR_symm : JRᵀ = -JR := by ext i j; fin_cases i <;> fin_cases j <;> simp [JR]
lemma I2R_symm : I2Rᵀ = I2R := by ext i j; fin_cases i <;> fin_cases j <;> simp [I2R]

lemma XR_sq : XR * XR = I2R := by ext i j; fin_cases i <;> fin_cases j <;> simp [XR, I2R, Matrix.mul_apply]
lemma ZR_sq : ZR * ZR = I2R := by ext i j; fin_cases i <;> fin_cases j <;> simp [ZR, I2R, Matrix.mul_apply]
lemma JR_sq : JR * JR = -I2R := by ext i j; fin_cases i <;> fin_cases j <;> simp [JR, I2R, Matrix.mul_apply]
lemma XR_ZR : XR * ZR = JR := by ext i j; fin_cases i <;> fin_cases j <;> simp [XR, ZR, JR, Matrix.mul_apply]
lemma ZR_XR : ZR * XR = -JR := by ext i j; fin_cases i <;> fin_cases j <;> simp [XR, ZR, JR, Matrix.mul_apply]

lemma neg_kronecker {α β R : Type*} [Ring R] (A : Matrix α α R) (B : Matrix β β R) :
    (-A) ⊗ₖ B = -(A ⊗ₖ B) := by ext i j; simp

lemma kronecker_neg {α β R : Type*} [Ring R] (A : Matrix α α R) (B : Matrix β β R) :
    A ⊗ₖ (-B) = -(A ⊗ₖ B) := by ext i j; simp

lemma mpArr_symm (r c : Fin 3) : (mpArr r c)ᵀ = mpArr r c := by
  fin_cases r <;> fin_cases c <;>
    simp [mpArr, ← Matrix.kroneckerMap_transpose, XR_symm, ZR_symm, JR_symm, I2R_symm,
      neg_kronecker, kronecker_neg]

lemma mpArr_sq (r c : Fin 3) : mpArr r c * mpArr r c = 1 := by
  fin_cases r <;> fin_cases c <;>
    simp [mpArr, ← Matrix.mul_kronecker_mul, XR_sq, ZR_sq, JR_sq, I2R,
      neg_kronecker, kronecker_neg]

lemma mpCtx_symm (t : Fin 6) (i : Fin 3) : (mpCtx t i)ᵀ = mpCtx t i := by
  unfold mpCtx
  split_ifs <;> exact mpArr_symm _ _

lemma mpCtx_sq (t : Fin 6) (i : Fin 3) : mpCtx t i * mpCtx t i = 1 := by
  unfold mpCtx
  split_ifs <;> exact mpArr_sq _ _

lemma mpCtx_comm (t : Fin 6) : mpCtx t 0 * mpCtx t 1 = mpCtx t 1 * mpCtx t 0 := by
  fin_cases t <;>
    simp [mpCtx, mpArr, ← Matrix.mul_kronecker_mul, I2R, XR_ZR, ZR_XR,
      neg_kronecker, kronecker_neg]

lemma mpCtx_prod (t : Fin 6) : mpCtx t 2 = mpSign t • (mpCtx t 0 * mpCtx t 1) := by
  fin_cases t <;>
    simp [mpCtx, mpArr, mpSign, ← Matrix.mul_kronecker_mul, I2R, XR_ZR, ZR_XR,
      neg_kronecker, kronecker_neg]

def signBool (b : Bool) : ℝ := if b then 1 else -1

lemma signBool_sq (b : Bool) : signBool b * signBool b = 1 := by
  cases b <;> norm_num [signBool]

def mpProj (t : Fin 6) (ab : Bool × Bool) : Mat4R :=
  (1 / 4 : ℝ) • ((1 + signBool ab.1 • mpCtx t 0) * (1 + signBool ab.2 • mpCtx t 1))

lemma mpProj_symm (t : Fin 6) (ab : Bool × Bool) : (mpProj t ab)ᵀ = mpProj t ab := by
  unfold mpProj
  rw [Matrix.transpose_smul, Matrix.transpose_mul, Matrix.transpose_add, Matrix.transpose_add,
      Matrix.transpose_one, Matrix.transpose_smul, Matrix.transpose_smul,
      mpCtx_symm, mpCtx_symm]
  congr 1
  simp only [add_mul, mul_add, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
    mpCtx_comm]
  rw [mul_comm (signBool ab.1) (signBool ab.2)]
  abel

lemma mpProj_mul_mpProj (t : Fin 6) (ab₁ ab₂ : Bool × Bool) :
    mpProj t ab₁ * mpProj t ab₂ = if ab₁ = ab₂ then mpProj t ab₁ else 0 := by
  have hfactor : ∀ (i : Fin 3) (b₁ b₂ : Bool),
      (1 + signBool b₁ • mpCtx t i) * (1 + signBool b₂ • mpCtx t i) =
      if b₁ = b₂ then (2 : ℝ) • (1 + signBool b₁ • mpCtx t i) else 0 := by
    intro i b₁ b₂
    have hsq := mpCtx_sq t i
    cases b₁ <;> cases b₂ <;> simp [signBool, add_mul, mul_add, hsq] <;> module
  have hcomm : (1 + signBool ab₁.2 • mpCtx t 1) * (1 + signBool ab₂.1 • mpCtx t 0) =
      (1 + signBool ab₂.1 • mpCtx t 0) * (1 + signBool ab₁.2 • mpCtx t 1) := by
    simp only [add_mul, mul_add, one_mul, mul_one, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
      mpCtx_comm]
    rw [mul_comm (signBool ab₁.2) (signBool ab₂.1)]
    abel
  unfold mpProj
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul]
  have h16 : (1 / 4 : ℝ) * (1 / 4 : ℝ) = 1 / 16 := by norm_num
  rw [h16]
  have hreassoc :
      (1 + signBool ab₁.1 • mpCtx t 0) * (1 + signBool ab₁.2 • mpCtx t 1) *
          ((1 + signBool ab₂.1 • mpCtx t 0) * (1 + signBool ab₂.2 • mpCtx t 1)) =
      ((1 + signBool ab₁.1 • mpCtx t 0) * (1 + signBool ab₂.1 • mpCtx t 0)) *
          ((1 + signBool ab₁.2 • mpCtx t 1) * (1 + signBool ab₂.2 • mpCtx t 1)) := by
    calc
      (1 + signBool ab₁.1 • mpCtx t 0) * (1 + signBool ab₁.2 • mpCtx t 1) *
          ((1 + signBool ab₂.1 • mpCtx t 0) * (1 + signBool ab₂.2 • mpCtx t 1))
          = (1 + signBool ab₁.1 • mpCtx t 0) *
            ((1 + signBool ab₁.2 • mpCtx t 1) * (1 + signBool ab₂.1 • mpCtx t 0)) *
            (1 + signBool ab₂.2 • mpCtx t 1) := by simp [Matrix.mul_assoc]
      _ = (1 + signBool ab₁.1 • mpCtx t 0) *
            ((1 + signBool ab₂.1 • mpCtx t 0) * (1 + signBool ab₁.2 • mpCtx t 1)) *
            (1 + signBool ab₂.2 • mpCtx t 1) := by rw [hcomm]
      _ = ((1 + signBool ab₁.1 • mpCtx t 0) * (1 + signBool ab₂.1 • mpCtx t 0)) *
            ((1 + signBool ab₁.2 • mpCtx t 1) * (1 + signBool ab₂.2 • mpCtx t 1)) := by
            simp [Matrix.mul_assoc]
  rw [hreassoc, hfactor 0 ab₁.1 ab₂.1, hfactor 1 ab₁.2 ab₂.2]
  rcases ab₁ with ⟨a₁, b₁⟩
  rcases ab₂ with ⟨a₂, b₂⟩
  by_cases ha : a₁ = a₂ <;> by_cases hb : b₁ = b₂
  · subst ha; subst hb
    simp only [↓reduceIte, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
    norm_num
  · simp [ha, hb]
  · simp [ha, hb]
  · simp [ha, hb]

lemma mpProj_idem (t : Fin 6) (ab : Bool × Bool) : mpProj t ab * mpProj t ab = mpProj t ab := by
  simpa using mpProj_mul_mpProj t ab ab

lemma mpProj_orth (t : Fin 6) {ab₁ ab₂ : Bool × Bool} (hne : ab₁ ≠ ab₂) :
    mpProj t ab₁ * mpProj t ab₂ = 0 := by
  simpa [hne] using mpProj_mul_mpProj t ab₁ ab₂

lemma mpProj_sum (t : Fin 6) : ∑ ab : Bool × Bool, mpProj t ab = 1 := by
  unfold mpProj
  rw [← Finset.smul_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, signBool, ↓reduceIte, Bool.false_eq_true]
  have : ((1 + (1 : ℝ) • mpCtx t 0) * (1 + (1 : ℝ) • mpCtx t 1) +
      (1 + (1 : ℝ) • mpCtx t 0) * (1 + (-1 : ℝ) • mpCtx t 1)) +
      ((1 + (-1 : ℝ) • mpCtx t 0) * (1 + (1 : ℝ) • mpCtx t 1) +
      (1 + (-1 : ℝ) • mpCtx t 0) * (1 + (-1 : ℝ) • mpCtx t 1)) = (4 : ℝ) • (1 : Mat4R) := by
    simp only [add_mul, mul_add, one_mul, mul_one, one_smul, neg_smul, Matrix.mul_neg,
      Matrix.neg_mul]
    module
  rw [this, smul_smul]
  norm_num

def mpEigenVal (t : Fin 6) (ab : Bool × Bool) : Fin 3 → ℝ
  | 0 => signBool ab.1
  | 1 => signBool ab.2
  | 2 => mpSign t * signBool ab.1 * signBool ab.2

lemma mpProj_eigen (t : Fin 6) (ab : Bool × Bool) (i : Fin 3) :
    mpCtx t i * mpProj t ab = mpEigenVal t ab i • mpProj t ab := by
  have h0 : mpCtx t 0 * (1 + signBool ab.1 • mpCtx t 0) =
      signBool ab.1 • (1 + signBool ab.1 • mpCtx t 0) := by
    rw [mul_add, mul_one, Matrix.mul_smul, mpCtx_sq, smul_add, smul_smul, signBool_sq, one_smul,
        add_comm]
  have h1 : mpCtx t 1 * (1 + signBool ab.2 • mpCtx t 1) =
      signBool ab.2 • (1 + signBool ab.2 • mpCtx t 1) := by
    rw [mul_add, mul_one, Matrix.mul_smul, mpCtx_sq, smul_add, smul_smul, signBool_sq, one_smul,
        add_comm]
  have h10 : mpCtx t 1 * (1 + signBool ab.1 • mpCtx t 0) =
      (1 + signBool ab.1 • mpCtx t 0) * mpCtx t 1 := by
    rw [mul_add, add_mul, mul_one, one_mul, Matrix.mul_smul, Matrix.smul_mul, mpCtx_comm]
  fin_cases i
  · change mpCtx t 0 * mpProj t ab = signBool ab.1 • mpProj t ab
    unfold mpProj
    rw [Matrix.mul_smul, ← Matrix.mul_assoc, h0, Matrix.smul_mul, smul_comm]
  · change mpCtx t 1 * mpProj t ab = signBool ab.2 • mpProj t ab
    unfold mpProj
    rw [Matrix.mul_smul, ← Matrix.mul_assoc, h10, Matrix.mul_assoc, h1, Matrix.mul_smul, smul_comm]
  · change mpCtx t 2 * mpProj t ab = (mpSign t * signBool ab.1 * signBool ab.2) • mpProj t ab
    rw [mpCtx_prod, Matrix.smul_mul, Matrix.mul_assoc]
    have h1' : mpCtx t 1 * mpProj t ab = signBool ab.2 • mpProj t ab := by
      unfold mpProj
      rw [Matrix.mul_smul, ← Matrix.mul_assoc, h10, Matrix.mul_assoc, h1, Matrix.mul_smul, smul_comm]
    have h0' : mpCtx t 0 * mpProj t ab = signBool ab.1 • mpProj t ab := by
      unfold mpProj
      rw [Matrix.mul_smul, ← Matrix.mul_assoc, h0, Matrix.smul_mul, smul_comm]
    rw [h1', Matrix.mul_smul, h0', smul_smul, smul_smul]
    congr 1
    ring

theorem parity_obstruction (f : Fin 6 → Bool × Bool) :
    ¬ (∀ t₁ t₂ : Fin 6, t₁ ≠ t₂ → 0 < (mpProj t₁ (f t₁) * mpProj t₂ (f t₂)).trace) := by
  intro hpos
  have hmatch : ∀ r c : Fin 3,
      mpEigenVal ⟨r.val, by omega⟩ (f ⟨r.val, by omega⟩) c =
      mpEigenVal ⟨c.val + 3, by omega⟩ (f ⟨c.val + 3, by omega⟩) r := by
    intro r c
    let tr : Fin 6 := ⟨r.val, by omega⟩
    let tc : Fin 6 := ⟨c.val + 3, by omega⟩
    have hne : tr ≠ tc := by
      intro heq
      have := congrArg Fin.val heq
      simp [tr, tc] at this
      omega
    have hEF_ne : mpProj tr (f tr) * mpProj tc (f tc) ≠ 0 := by
      intro h0
      have hlt := hpos tr tc hne
      rw [h0, Matrix.trace_zero] at hlt
      exact lt_irrefl 0 hlt
    have hObs : mpCtx tr c = mpCtx tc r := by
      simp [mpCtx, tr, tc]
    have hL : mpProj tr (f tr) * mpCtx tr c = mpEigenVal tr (f tr) c • mpProj tr (f tr) := by
      have h := congrArg Matrix.transpose (mpProj_eigen tr (f tr) c)
      rw [Matrix.transpose_mul, mpProj_symm, mpCtx_symm, Matrix.transpose_smul, mpProj_symm] at h
      exact h
    have hR : mpCtx tc r * mpProj tc (f tc) = mpEigenVal tc (f tc) r • mpProj tc (f tc) :=
      mpProj_eigen tc (f tc) r
    have heq : mpEigenVal tr (f tr) c • (mpProj tr (f tr) * mpProj tc (f tc)) =
        mpEigenVal tc (f tc) r • (mpProj tr (f tr) * mpProj tc (f tc)) := by
      calc
        mpEigenVal tr (f tr) c • (mpProj tr (f tr) * mpProj tc (f tc))
            = (mpEigenVal tr (f tr) c • mpProj tr (f tr)) * mpProj tc (f tc) := by
              rw [Matrix.smul_mul]
        _ = (mpProj tr (f tr) * mpCtx tr c) * mpProj tc (f tc) := by rw [← hL]
        _ = mpProj tr (f tr) * (mpCtx tc r * mpProj tc (f tc)) := by rw [hObs, Matrix.mul_assoc]
        _ = mpProj tr (f tr) * (mpEigenVal tc (f tc) r • mpProj tc (f tc)) := by rw [hR]
        _ = mpEigenVal tc (f tc) r • (mpProj tr (f tr) * mpProj tc (f tc)) := by
              rw [Matrix.mul_smul]
    exact smul_left_injective ℝ hEF_ne heq
  let g : Fin 3 → Fin 3 → ℝ := fun r c => mpEigenVal ⟨r.val, by omega⟩ (f ⟨r.val, by omega⟩) c
  have hprod_t : ∀ t : Fin 6, ∏ i : Fin 3, mpEigenVal t (f t) i = mpSign t := by
    intro t
    rw [Fin.prod_univ_three]
    simp only [mpEigenVal]
    have h1 := signBool_sq (f t).1
    have h2 := signBool_sq (f t).2
    calc
      signBool (f t).1 * signBool (f t).2 * (mpSign t * signBool (f t).1 * signBool (f t).2)
          = mpSign t * (signBool (f t).1 * signBool (f t).1) * (signBool (f t).2 * signBool (f t).2) := by ring
      _ = mpSign t := by rw [h1, h2]; ring
  have hrow : ∏ r : Fin 3, ∏ c : Fin 3, g r c = 1 := by
    have hr : ∀ r : Fin 3, ∏ c : Fin 3, g r c = 1 := fun r => by
      have := hprod_t ⟨r.val, by omega⟩
      have hs : mpSign ⟨r.val, by omega⟩ = 1 := by simp [mpSign]; omega
      simpa [g, hs] using this
    simp [hr]
  have hcol : ∏ c : Fin 3, ∏ r : Fin 3, g r c = -1 := by
    have hc : ∀ c : Fin 3, ∏ r : Fin 3, g r c = mpSign ⟨c.val + 3, by omega⟩ := fun c => by
      calc
        ∏ r : Fin 3, g r c = ∏ r : Fin 3, mpEigenVal ⟨c.val + 3, by omega⟩ (f ⟨c.val + 3, by omega⟩) r :=
          Finset.prod_congr rfl fun r _ => hmatch r c
        _ = mpSign ⟨c.val + 3, by omega⟩ := hprod_t ⟨c.val + 3, by omega⟩
    simp_rw [hc]
    rw [Fin.prod_univ_three]
    norm_num [mpSign]
  rw [Finset.prod_comm] at hrow
  linarith

/-! ### Section 4: Tensor assembly and global projections -/

abbrev SIdx : Type := {S : Finset QIdx // S.card = 8}

instance : DecidableEq SIdx := inferInstance
instance : Fintype SIdx := inferInstance

lemma nonempty_SIdx : Nonempty SIdx := by
  have hcard : 8 ≤ (Finset.univ : Finset QIdx).card := by
    rw [Finset.card_univ, card_QIdx]
    exact eight_le_Q
  obtain ⟨S, -, hScard⟩ := Finset.exists_subset_card_eq hcard
  exact ⟨⟨S, hScard⟩⟩

def IsOrthEight (S : SIdx) : Prop :=
  ∀ q ∈ S.1, ∀ r ∈ S.1, q ≠ r → tupleOrth q r

def equivEight (S : SIdx) : S.1 ≃ Fin 8 := S.1.equivFinOfCardEq S.2

def trivProj (ab : Bool × Bool) : Mat4R :=
  if ab = (true, true) then 1 else 0

lemma trivProj_symm (ab : Bool × Bool) : (trivProj ab)ᵀ = trivProj ab := by
  unfold trivProj
  split_ifs <;> simp

lemma trivProj_idem (ab : Bool × Bool) : trivProj ab * trivProj ab = trivProj ab := by
  unfold trivProj
  split_ifs <;> simp

lemma trivProj_orth {ab₁ ab₂ : Bool × Bool} (hne : ab₁ ≠ ab₂) :
    trivProj ab₁ * trivProj ab₂ = 0 := by
  unfold trivProj
  split_ifs with h1 h2
  · exact absurd (h1.trans h2.symm) hne
  · simp
  · simp
  · simp

lemma trivProj_sum : ∑ ab : Bool × Bool, trivProj ab = 1 := by
  unfold trivProj
  simp [Fintype.sum_prod_type, Fintype.sum_bool]

def localProj (S : SIdx) (q : QIdx) (ab : Bool × Bool) : Mat4R :=
  letI := Classical.dec (IsOrthEight S)
  if _hO : IsOrthEight S then
    if hq : q ∈ S.1 then
      if hlt : (equivEight S ⟨q, hq⟩).val < 6 then
        mpProj ⟨(equivEight S ⟨q, hq⟩).val, hlt⟩ ab
      else
        trivProj ab
    else
      trivProj ab
  else
    trivProj ab

lemma localProj_symm (S : SIdx) (q : QIdx) (ab : Bool × Bool) :
    (localProj S q ab)ᵀ = localProj S q ab := by
  unfold localProj
  split_ifs
  · exact mpProj_symm _ _
  · exact trivProj_symm _
  · exact trivProj_symm _
  · exact trivProj_symm _

lemma localProj_idem (S : SIdx) (q : QIdx) (ab : Bool × Bool) :
    localProj S q ab * localProj S q ab = localProj S q ab := by
  unfold localProj
  split_ifs
  · exact mpProj_idem _ _
  · exact trivProj_idem _
  · exact trivProj_idem _
  · exact trivProj_idem _

lemma localProj_orth (S : SIdx) (q : QIdx) {ab₁ ab₂ : Bool × Bool} (hne : ab₁ ≠ ab₂) :
    localProj S q ab₁ * localProj S q ab₂ = 0 := by
  unfold localProj
  split_ifs
  · exact mpProj_orth _ hne
  · exact trivProj_orth hne
  · exact trivProj_orth hne
  · exact trivProj_orth hne

lemma localProj_sum (S : SIdx) (q : QIdx) :
    ∑ ab : Bool × Bool, localProj S q ab = 1 := by
  unfold localProj
  split_ifs
  · exact mpProj_sum _
  · exact trivProj_sum
  · exact trivProj_sum
  · exact trivProj_sum

lemma localProj_comm_of_not_orth (S : SIdx) {q r : QIdx} (hqne : q ≠ r) (hnot : ¬ tupleOrth q r)
    (a b : Bool × Bool) :
    localProj S q a * localProj S r b = localProj S r b * localProj S q a := by
  have htriv_comm : ∀ (M : Mat4R) (ab : Bool × Bool), trivProj ab * M = M * trivProj ab := by
    intro M ab
    unfold trivProj
    split_ifs <;> simp
  unfold localProj
  split_ifs with hO hq hlt1 hr hlt2
  · exfalso
    exact hnot (hO q hq r hr hqne)
  all_goals
    first
    | exact (htriv_comm _ _).symm
    | exact htriv_comm _ _

abbrev DIdx : Type := SIdx → (Fin 2 × Fin 2)
abbrev IIdx : Type := QIdx × (SIdx → (Bool × Bool))

instance : DecidableEq DIdx := inferInstance
instance : Fintype DIdx := inferInstance
instance : DecidableEq IIdx := inferInstance
instance : Fintype IIdx := inferInstance

def bigKron (A : SIdx → Mat4R) : Matrix DIdx DIdx ℝ :=
  Matrix.of fun f g => ∏ S : SIdx, A S (f S) (g S)

lemma bigKron_mul (A B : SIdx → Mat4R) :
    bigKron A * bigKron B = bigKron (fun S => A S * B S) := by
  ext f g
  simp only [bigKron, Matrix.mul_apply, Matrix.of_apply]
  have h1 : (∑ h : DIdx, (∏ S : SIdx, A S (f S) (h S)) * (∏ S : SIdx, B S (h S) (g S))) =
      ∑ h : DIdx, ∏ S : SIdx, A S (f S) (h S) * B S (h S) (g S) := by
    refine Finset.sum_congr rfl fun h _ => (Finset.prod_mul_distrib).symm
  rw [h1]
  exact (Fintype.prod_sum fun S x => A S (f S) x * B S x (g S)).symm

lemma bigKron_transpose (A : SIdx → Mat4R) :
    (bigKron A)ᵀ = bigKron (fun S => (A S)ᵀ) := by
  ext f g
  simp [bigKron]

lemma bigKron_one : bigKron (fun _ => (1 : Mat4R)) = 1 := by
  ext f g
  simp only [bigKron, Matrix.of_apply, Matrix.one_apply]
  by_cases hfg : f = g
  · subst hfg
    simp
  · rw [if_neg hfg]
    have hex : ∃ S : SIdx, f S ≠ g S := by
      by_contra hall
      push Not at hall
      exact hfg (funext hall)
    obtain ⟨S, hS⟩ := hex
    exact Finset.prod_eq_zero (Finset.mem_univ S) (if_neg hS)

lemma bigKron_zero_of_exists (A : SIdx → Mat4R) {S : SIdx} (hS : A S = 0) :
    bigKron A = 0 := by
  ext f g
  simp only [bigKron, Matrix.of_apply, Matrix.zero_apply]
  exact Finset.prod_eq_zero (Finset.mem_univ S) (by simp [hS])

lemma bigKron_trace (A : SIdx → Mat4R) :
    (bigKron A).trace = ∏ S : SIdx, (A S).trace := by
  simp only [Matrix.trace, Matrix.diag, bigKron, Matrix.of_apply]
  exact (Fintype.prod_sum fun S x => A S x x).symm

lemma bigKron_sum_pi (F : SIdx → (Bool × Bool) → Mat4R) :
    ∑ lam : SIdx → (Bool × Bool), bigKron (fun S => F S (lam S)) =
      bigKron (fun S => ∑ ab : Bool × Bool, F S ab) := by
  ext f g
  simp only [Matrix.sum_apply, bigKron, Matrix.of_apply]
  exact (Fintype.prod_sum fun S ab => F S ab (f S) (g S)).symm

def PMat (i : IIdx) : Matrix DIdx DIdx ℝ :=
  bigKron (fun S => localProj S i.1 (i.2 S))

lemma PMat_symm (i : IIdx) : (PMat i)ᵀ = PMat i := by
  unfold PMat
  rw [bigKron_transpose]
  congr 1
  funext S
  exact localProj_symm S i.1 (i.2 S)

lemma PMat_idem (i : IIdx) : PMat i * PMat i = PMat i := by
  unfold PMat
  rw [bigKron_mul]
  congr 1
  funext S
  exact localProj_idem S i.1 (i.2 S)

lemma PMat_orth_same_q {i j : IIdx} (hq : i.1 = j.1) (hne : i.2 ≠ j.2) :
    PMat i * PMat j = 0 := by
  have hex : ∃ S : SIdx, i.2 S ≠ j.2 S := by
    by_contra hall
    push Not at hall
    exact hne (funext hall)
  obtain ⟨S, hS⟩ := hex
  unfold PMat
  rw [bigKron_mul]
  refine bigKron_zero_of_exists _ (S := S) ?_
  rw [hq]
  exact localProj_orth S j.1 hS

lemma PMat_sum_q (q : QIdx) :
    ∑ lam : SIdx → (Bool × Bool), PMat (q, lam) = 1 := by
  unfold PMat
  dsimp only
  rw [bigKron_sum_pi]
  have h1 : (fun S : SIdx => ∑ ab : Bool × Bool, localProj S q ab) = fun _ => 1 := by
    funext S
    exact localProj_sum S q
  rw [h1, bigKron_one]

lemma PMat_sum_all :
    ∑ i : IIdx, PMat i = (Q : ℝ) • (1 : Matrix DIdx DIdx ℝ) := by
  rw [Fintype.sum_prod_type]
  simp_rw [PMat_sum_q]
  rw [Finset.sum_const, Finset.card_univ, card_QIdx, ← Nat.cast_smul_eq_nsmul ℝ]

lemma PMat_comm_of_cGram_ne_zero {i j : IIdx} (hc : cGram i.1 j.1 ≠ 0) :
    PMat i * PMat j = PMat j * PMat i := by
  by_cases hq : i.1 = j.1
  · by_cases hl : i.2 = j.2
    · have hij : i = j := Prod.ext hq hl
      rw [hij]
    · rw [PMat_orth_same_q hq hl, PMat_orth_same_q hq.symm (Ne.symm hl)]
  · have hnot : ¬ tupleOrth i.1 j.1 := by
      rwa [← cGram_eq_zero_iff]
    unfold PMat
    rw [bigKron_mul, bigKron_mul]
    congr 1
    funext S
    exact localProj_comm_of_not_orth S hq hnot (i.2 S) (j.2 S)

lemma trace_mul_nonneg_of_symm_idem {n : Type*} [Fintype n]
    (E F : Matrix n n ℝ) (hEs : Eᵀ = E) (hEi : E * E = E)
    (hFs : Fᵀ = F) (hFi : F * F = F) :
    0 ≤ (E * F).trace := by
  have h1 : (E * F).trace = ((E * F)ᵀ * (E * F)).trace := by
    calc
      (E * F).trace = (E * (F * F)).trace := by rw [hFi]
      _ = ((E * F) * F).trace := by rw [Matrix.mul_assoc]
      _ = (F * (E * F)).trace := Matrix.trace_mul_comm _ _
      _ = (F * ((E * E) * F)).trace := by rw [hEi]
      _ = ((F * E) * (E * F)).trace := by simp [Matrix.mul_assoc]
      _ = ((E * F)ᵀ * (E * F)).trace := by rw [Matrix.transpose_mul, hEs, hFs]
  rw [h1]
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply]
  refine Finset.sum_nonneg fun a _ => Finset.sum_nonneg fun b _ => mul_self_nonneg _

theorem support_bound (J : Finset IIdx)
    (hJ : ∀ i ∈ J, ∀ j ∈ J, i ≠ j → 0 < (PMat i * PMat j).trace) :
    J.card ≤ kappa := by
  have hinj : Set.InjOn Prod.fst (J : Set IIdx) := by
    intro i hi j hj hq
    by_contra hne
    have hl : i.2 ≠ j.2 := fun hl => hne (Prod.ext hq hl)
    have hlt := hJ i hi j hj hne
    rw [PMat_orth_same_q hq hl, Matrix.trace_zero] at hlt
    exact lt_irrefl 0 hlt
  let R : Finset QIdx := J.image Prod.fst
  have hRcard : R.card = J.card := Finset.card_image_of_injOn hinj
  rw [← hRcard]
  have hno8 : ¬ ∃ S ⊆ R, S.card = 2 ^ 3 ∧ ∀ x ∈ S, ∀ y ∈ S, x ≠ y → tupleOrth x y := by
    rintro ⟨S, hSsub, hScard, hSorth⟩
    let S' : SIdx := ⟨S, by simpa using hScard⟩
    have hO : IsOrthEight S' := hSorth
    have hex : ∀ t : Fin 6, ∃ i ∈ J, i.1 = ((equivEight S').symm ⟨t.val, by omega⟩).1 := by
      intro t
      have hmem : ((equivEight S').symm ⟨t.val, by omega⟩).1 ∈ R :=
        hSsub ((equivEight S').symm ⟨t.val, by omega⟩).2
      obtain ⟨i, hiJ, hiq⟩ := Finset.mem_image.mp hmem
      exact ⟨i, hiJ, hiq⟩
    choose idx hidxJ hidxq using hex
    let f : Fin 6 → Bool × Bool := fun t => (idx t).2 S'
    apply parity_obstruction f
    intro t₁ t₂ hne
    have hqne : (idx t₁).1 ≠ (idx t₂).1 := by
      rw [hidxq t₁, hidxq t₂]
      intro heq
      have hsub : (equivEight S').symm ⟨t₁.val, by omega⟩ =
          (equivEight S').symm ⟨t₂.val, by omega⟩ := Subtype.ext heq
      have hfin := (equivEight S').symm.injective hsub
      exact hne (Fin.ext (congrArg (Fin.val : Fin 8 → ℕ) hfin))
    have hine : idx t₁ ≠ idx t₂ := fun h => hqne (congrArg Prod.fst h)
    have hprod_pos : 0 < (PMat (idx t₁) * PMat (idx t₂)).trace :=
      hJ (idx t₁) (hidxJ t₁) (idx t₂) (hidxJ t₂) hine
    unfold PMat at hprod_pos
    rw [bigKron_mul, bigKron_trace] at hprod_pos
    have hnonneg : ∀ S'' : SIdx,
        0 ≤ (localProj S'' (idx t₁).1 ((idx t₁).2 S'') *
          localProj S'' (idx t₂).1 ((idx t₂).2 S'')).trace := fun S'' =>
      trace_mul_nonneg_of_symm_idem _ _
        (localProj_symm _ _ _) (localProj_idem _ _ _)
        (localProj_symm _ _ _) (localProj_idem _ _ _)
    have hfac_pos :
        0 < (localProj S' (idx t₁).1 ((idx t₁).2 S') *
          localProj S' (idx t₂).1 ((idx t₂).2 S')).trace := by
      by_contra hle
      push Not at hle
      have h0 : (localProj S' (idx t₁).1 ((idx t₁).2 S') *
          localProj S' (idx t₂).1 ((idx t₂).2 S')).trace = 0 :=
        le_antisymm hle (hnonneg S')
      have hprod0 : (∏ S'' : SIdx, (localProj S'' (idx t₁).1 ((idx t₁).2 S'') *
          localProj S'' (idx t₂).1 ((idx t₂).2 S'')).trace) = 0 :=
        Finset.prod_eq_zero (Finset.mem_univ S') h0
      linarith
    have hloc : ∀ t : Fin 6, localProj S' (idx t).1 ((idx t).2 S') = mpProj t (f t) := by
      intro t
      have hqmem : (idx t).1 ∈ S'.1 := by
        rw [hidxq t]
        exact ((equivEight S').symm ⟨t.val, by omega⟩).2
      have heq_sub : (⟨(idx t).1, hqmem⟩ : S'.1) = (equivEight S').symm ⟨t.val, by omega⟩ :=
        Subtype.ext (hidxq t)
      have hev : equivEight S' ⟨(idx t).1, hqmem⟩ = ⟨t.val, by omega⟩ := by
        rw [heq_sub, Equiv.apply_symm_apply]
      unfold localProj
      rw [dif_pos hO, dif_pos hqmem]
      have hlt : (equivEight S' ⟨(idx t).1, hqmem⟩).val < 6 := by rw [hev]; exact t.isLt
      rw [dif_pos hlt]
      have hfin : (⟨(equivEight S' ⟨(idx t).1, hqmem⟩).val, hlt⟩ : Fin 6) = t := by
        apply Fin.ext
        simp [hev]
      rw [hfin]
    rw [hloc t₁, hloc t₂] at hfac_pos
    exact hfac_pos
  have hbound := fiber_amplification 3 (by norm_num) R hno8
  simpa [kappa] using hbound

/-! ### Section 5: Operator family H, matrix C, and nonseparability -/

def HMatR (i j : IIdx) : Matrix DIdx DIdx ℝ :=
  cGram i.1 j.1 • (PMat i * PMat j)

def HMat (i j : IIdx) : Mat DIdx :=
  (HMatR i j).map Complex.ofReal

lemma HMatR_symm_idx (i j : IIdx) : HMatR i j = HMatR j i := by
  unfold HMatR
  by_cases hc : cGram i.1 j.1 = 0
  · have hc' : cGram j.1 i.1 = 0 := by rw [cGram_symm]; exact hc
    simp [hc, hc']
  · rw [cGram_symm i.1 j.1, PMat_comm_of_cGram_ne_zero hc]

lemma HMatR_transpose (i j : IIdx) : (HMatR i j)ᵀ = HMatR i j := by
  have h1 : (HMatR i j)ᵀ = HMatR j i := by
    unfold HMatR
    rw [Matrix.transpose_smul, Matrix.transpose_mul, PMat_symm, PMat_symm, cGram_symm i.1 j.1]
  rw [h1]
  exact HMatR_symm_idx j i

lemma HMatR_diag (i : IIdx) : HMatR i i = PMat i := by
  unfold HMatR
  rw [cGram_self, one_smul, PMat_idem]

lemma HMatR_sq (i j : IIdx) :
    HMatR i j * HMatR i j = (cGram i.1 j.1) ^ 2 • (PMat i * PMat j) := by
  unfold HMatR
  by_cases hc : cGram i.1 j.1 = 0
  · simp [hc]
  · rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← sq]
    congr 1
    calc
      (PMat i * PMat j) * (PMat i * PMat j)
          = PMat i * ((PMat j * PMat i) * PMat j) := by simp [Matrix.mul_assoc]
      _ = PMat i * ((PMat i * PMat j) * PMat j) := by rw [← PMat_comm_of_cGram_ne_zero hc]
      _ = (PMat i * PMat i) * (PMat j * PMat j) := by simp [Matrix.mul_assoc]
      _ = PMat i * PMat j := by rw [PMat_idem, PMat_idem]

lemma HMat_symm_idx (i j : IIdx) : HMat i j = HMat j i := by
  unfold HMat; rw [HMatR_symm_idx]

lemma HMat_transpose (i j : IIdx) : (HMat i j)ᵀ = HMat i j := by
  ext a b
  simp only [HMat, Matrix.transpose_apply, Matrix.map_apply]
  congr 1
  exact congrFun (congrFun (HMatR_transpose i j) a) b

lemma HMat_conjTranspose (i j : IIdx) : (HMat i j)ᴴ = HMat i j := by
  ext a b
  simp only [HMat, Matrix.conjTranspose_apply, Matrix.map_apply, Complex.star_def,
    Complex.conj_ofReal]
  congr 1
  exact congrFun (congrFun (HMatR_transpose i j) a) b

lemma HMat_mul_eq_map (i j a b : IIdx) :
    HMat i j * HMat a b = (HMatR i j * HMatR a b).map Complex.ofReal := by
  ext x y
  simp [HMat, Matrix.mul_apply]

lemma HMat_trace_mul (i j a b : IIdx) :
    (HMat i j * HMat a b).trace = ((HMatR i j * HMatR a b).trace : ℂ) := by
  rw [HMat_mul_eq_map]
  simp [Matrix.trace, Matrix.diag]

def CMat : Mat (IIdx × IIdx) :=
  Matrix.of fun a b => (HMat a.1 b.1 * HMat a.2 b.2).trace

lemma CMat_diag_entry (i j : IIdx) :
    CMat (i, j) (i, j) = ((PMat i * PMat j).trace : ℂ) := by
  simp [CMat, HMat_trace_mul, HMatR_diag]

lemma CMat_block_entry (i j : IIdx) :
    CMat (i, i) (j, j) = (((cGram i.1 j.1) ^ 2 * (PMat i * PMat j).trace : ℝ) : ℂ) := by
  simp [CMat, HMat_trace_mul, HMatR_sq, Matrix.trace_smul]

lemma card_DIdx_pos : 0 < Fintype.card DIdx := by
  haveI : Nonempty SIdx := nonempty_SIdx
  haveI : Nonempty DIdx := ⟨fun _ => (0, 0)⟩
  exact Fintype.card_pos

lemma two_le_card_DIdx : 2 ≤ Fintype.card DIdx := by
  haveI : Nonempty SIdx := nonempty_SIdx
  have h1 : 1 ≤ Fintype.card SIdx := Fintype.card_pos
  have hcard : Fintype.card DIdx = 4 ^ Fintype.card SIdx := by
    simp [DIdx, Fintype.card_fun]
  rw [hcard]
  calc
    2 ≤ 4 ^ 1 := by norm_num
    _ ≤ 4 ^ Fintype.card SIdx := Nat.pow_le_pow_right (by norm_num) h1

lemma card_IIdx_eq : Fintype.card IIdx = Q * Fintype.card DIdx := by
  have h1 : Fintype.card (SIdx → Bool × Bool) = 4 ^ Fintype.card SIdx := by
    simp
  have h2 : Fintype.card DIdx = 4 ^ Fintype.card SIdx := by
    simp [DIdx]
  rw [Fintype.card_prod, card_QIdx, h1, h2]

lemma two_le_card_IIdx : 2 ≤ Fintype.card IIdx := by
  rw [card_IIdx_eq]
  have hQ : 1 ≤ Q := Q_pos
  have hD : 2 ≤ Fintype.card DIdx := two_le_card_DIdx
  nlinarith

lemma sum_PMat_trace_pair (q r : QIdx) :
    ∑ lam : SIdx → (Bool × Bool), ∑ mu : SIdx → (Bool × Bool),
      (PMat (q, lam) * PMat (r, mu)).trace = (Fintype.card DIdx : ℝ) := by
  calc
    ∑ lam : SIdx → (Bool × Bool), ∑ mu : SIdx → (Bool × Bool),
        (PMat (q, lam) * PMat (r, mu)).trace
        = ((∑ lam : SIdx → (Bool × Bool), PMat (q, lam)) *
            (∑ mu : SIdx → (Bool × Bool), PMat (r, mu))).trace := by
          rw [Finset.sum_mul]
          simp_rw [Finset.mul_sum, Matrix.trace_sum]
    _ = ((1 : Matrix DIdx DIdx ℝ) * 1).trace := by rw [PMat_sum_q, PMat_sum_q]
    _ = (Fintype.card DIdx : ℝ) := by rw [mul_one, Matrix.trace_one]

lemma sum_CMat_diag_diag :
    ∑ i : IIdx, (CMat (i, i) (i, i)).re = (Q : ℝ) * (Fintype.card DIdx : ℝ) := by
  have hentry : ∀ i : IIdx, (CMat (i, i) (i, i)).re = (PMat i).trace := fun i => by
    rw [CMat_diag_entry, PMat_idem, Complex.ofReal_re]
  simp_rw [hentry]
  rw [← Matrix.trace_sum, PMat_sum_all, Matrix.trace_smul, Matrix.trace_one, smul_eq_mul]

lemma sum_CMat_block_re_ge :
    (Fintype.card DIdx : ℝ) * (Q : ℝ) ^ 2 ≤
      (K : ℝ) * ∑ i : IIdx, ∑ j : IIdx, (CMat (i, i) (j, j)).re := by
  have hsum : ∑ i : IIdx, ∑ j : IIdx, (CMat (i, i) (j, j)).re =
      (Fintype.card DIdx : ℝ) * ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 := by
    have hentry : ∀ i j : IIdx,
        (CMat (i, i) (j, j)).re = (cGram i.1 j.1) ^ 2 * (PMat i * PMat j).trace := fun i j => by
      rw [CMat_block_entry, Complex.ofReal_re]
    simp_rw [hentry]
    rw [Fintype.sum_prod_type]
    simp_rw [Fintype.sum_prod_type]
    calc
      ∑ q : QIdx, ∑ lam : SIdx → (Bool × Bool),
          ∑ r : QIdx, ∑ mu : SIdx → (Bool × Bool),
            (cGram q r) ^ 2 * (PMat (q, lam) * PMat (r, mu)).trace
          = ∑ q : QIdx, ∑ r : QIdx,
              (cGram q r) ^ 2 * ∑ lam : SIdx → (Bool × Bool), ∑ mu : SIdx → (Bool × Bool),
                (PMat (q, lam) * PMat (r, mu)).trace := by
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r _ => ?_
            simp_rw [← Finset.mul_sum]
      _ = ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 * (Fintype.card DIdx : ℝ) := by
            refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun r _ => ?_
            rw [sum_PMat_trace_pair]
      _ = (Fintype.card DIdx : ℝ) * ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2 := by
            simp_rw [mul_comm _ (Fintype.card DIdx : ℝ), ← Finset.mul_sum]
  rw [hsum]
  have hD : (0 : ℝ) ≤ (Fintype.card DIdx : ℝ) := Nat.cast_nonneg _
  calc
    (Fintype.card DIdx : ℝ) * (Q : ℝ) ^ 2
        ≤ (Fintype.card DIdx : ℝ) * ((K : ℝ) * ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2) :=
          mul_le_mul_of_nonneg_left sum_cGram_sq_ge hD
    _ = (K : ℝ) * ((Fintype.card DIdx : ℝ) * ∑ q : QIdx, ∑ r : QIdx, (cGram q r) ^ 2) := by ring

lemma CMat_trace :
    CMat.trace = (((Q : ℝ) ^ 2 * (Fintype.card DIdx : ℝ) : ℝ) : ℂ) := by
  simp only [Matrix.trace, Matrix.diag, Fintype.sum_prod_type]
  simp_rw [CMat_diag_entry, ← Complex.ofReal_sum]
  congr 1
  calc
    ∑ q : QIdx, ∑ lam : SIdx → (Bool × Bool),
        ∑ r : QIdx, ∑ mu : SIdx → (Bool × Bool), (PMat (q, lam) * PMat (r, mu)).trace
        = ∑ q : QIdx, ∑ r : QIdx,
            ∑ lam : SIdx → (Bool × Bool), ∑ mu : SIdx → (Bool × Bool),
              (PMat (q, lam) * PMat (r, mu)).trace := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_comm
    _ = ∑ q : QIdx, ∑ r : QIdx, (Fintype.card DIdx : ℝ) := by
          refine Finset.sum_congr rfl fun q _ => Finset.sum_congr rfl fun r _ =>
            sum_PMat_trace_pair q r
    _ = (Q : ℝ) ^ 2 * (Fintype.card DIdx : ℝ) := by
          simp [Q, card_UType, sq, mul_assoc]

lemma posSemidef_exists_conjTranspose_mul_self {n : Type*} [Fintype n] [DecidableEq n]
    {M : Mat n} (hM : M.PosSemidef) : ∃ A : Mat n, M = Aᴴ * A := by
  obtain ⟨A, hA⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp hM.nonneg
  exact ⟨A, by simpa [Matrix.star_eq_conjTranspose] using hA⟩

theorem CMat_not_separable_cone {α : ℝ} (hα : 0 < α)
    {r : ℕ} (p_wt : Fin r → ℝ) (σ τ : Fin r → Mat IIdx)
    (hp : ∀ l, 0 ≤ p_wt l)
    (hσ : ∀ l, (σ l).PosSemidef) (hτ : ∀ l, (τ l).PosSemidef)
    (heq : (α : ℂ) • CMat = ∑ l : Fin r, (p_wt l : ℂ) • (σ l ⊗ₖ τ l)) : False := by
  classical
  have hσfac : ∀ l : Fin r, ∃ A : Mat IIdx, σ l = Aᴴ * A := fun l =>
    posSemidef_exists_conjTranspose_mul_self (hσ l)
  have hτfac : ∀ l : Fin r, ∃ B : Mat IIdx, τ l = Bᴴ * B := fun l =>
    posSemidef_exists_conjTranspose_mul_self (hτ l)
  choose A hA using hσfac
  choose B hB using hτfac
  let L := Fin r × IIdx × IIdx
  let x : L → IIdx → ℂ := fun t i => (Real.sqrt (p_wt t.1 / α) : ℂ) * star (A t.1 t.2.1 i)
  let y : L → IIdx → ℂ := fun t a => star (B t.1 t.2.2 a)
  have hCentry : ∀ i a j b : IIdx,
      CMat (i, a) (j, b) = ∑ t : L, (x t i * y t a) * star (x t j * y t b) := by
    intro i a j b
    have hαc : (α : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt hα)
    have h1 := congrFun (congrFun heq (i, a)) (j, b)
    simp only [Matrix.smul_apply, Matrix.sum_apply, Matrix.kronecker_apply, smul_eq_mul] at h1
    have h2 : CMat (i, a) (j, b) =
        ∑ l : Fin r, ((p_wt l / α : ℝ) : ℂ) * (σ l i j * τ l a b) := by
      have h1' : CMat (i, a) (j, b) = (α : ℂ)⁻¹ * ∑ l : Fin r, (p_wt l : ℂ) * (σ l i j * τ l a b) := by
        rw [← h1, inv_mul_cancel_left₀ hαc]
      rw [h1', Finset.mul_sum]
      refine Finset.sum_congr rfl fun l _ => ?_
      push_cast
      ring
    rw [h2]
    change ∑ l : Fin r, ((p_wt l / α : ℝ) : ℂ) * (σ l i j * τ l a b) =
      ∑ t : Fin r × (IIdx × IIdx), (x t i * y t a) * star (x t j * y t b)
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [Fintype.sum_prod_type]
    have hsqrt : (Real.sqrt (p_wt l / α) : ℂ) * (Real.sqrt (p_wt l / α) : ℂ) =
        ((p_wt l / α : ℝ) : ℂ) := by
      rw [← Complex.ofReal_mul, Real.mul_self_sqrt (div_nonneg (hp l) (le_of_lt hα))]
    rw [hA l, hB l]
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, x, y, star_mul,
      Complex.star_def, Complex.conj_ofReal]
    rw [Finset.sum_mul_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun u _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun v _ => ?_
    calc
      ((p_wt l / α : ℝ) : ℂ) * ((starRingEnd ℂ) (A l u i) * A l u j * ((starRingEnd ℂ) (B l v a) * B l v b))
          = ((Real.sqrt (p_wt l / α) : ℂ) * (Real.sqrt (p_wt l / α) : ℂ)) *
              ((starRingEnd ℂ) (A l u i) * A l u j * ((starRingEnd ℂ) (B l v a) * B l v b)) := by rw [hsqrt]
      _ = (Real.sqrt (p_wt l / α) : ℂ) * (starRingEnd ℂ) (A l u i) * (starRingEnd ℂ) (B l v a) *
            ((starRingEnd ℂ) ((starRingEnd ℂ) (B l v b)) *
              ((starRingEnd ℂ) ((starRingEnd ℂ) (A l u j)) * (Real.sqrt (p_wt l / α) : ℂ))) := by
            simp only [Complex.conj_conj]; ring
  have hmul_star_re : ∀ w : ℂ, (w * star w).re = ‖w‖ ^ 2 := fun w => by
    rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
  -- Support bound for each t : L
  let z : L → IIdx → ℂ := fun t i => x t i * y t i
  have hsupp_card : ∀ t : L, (Finset.univ.filter (fun i : IIdx => z t i ≠ 0)).card ≤ kappa := by
    intro t
    refine support_bound _ ?_
    intro i hi j hj hij
    have hzi : x t i * y t i ≠ 0 := (Finset.mem_filter.mp hi).2
    have hzj : x t j * y t j ≠ 0 := (Finset.mem_filter.mp hj).2
    have hxi : x t i ≠ 0 := left_ne_zero_of_mul hzi
    have hyj : y t j ≠ 0 := right_ne_zero_of_mul hzj
    have hxy : x t i * y t j ≠ 0 := mul_ne_zero hxi hyj
    have htr : (PMat i * PMat j).trace = ∑ s : L, ‖x s i * y s j‖ ^ 2 := by
      have h := congrArg Complex.re (CMat_diag_entry i j)
      rw [hCentry i j i j, Complex.ofReal_re, Complex.re_sum] at h
      simp_rw [hmul_star_re] at h
      exact h.symm
    rw [htr]
    exact lt_of_lt_of_le (sq_pos_of_pos (norm_pos_iff.mpr hxy))
      (Finset.single_le_sum (f := fun s => ‖x s i * y s j‖ ^ 2)
        (fun _ _ => sq_nonneg _) (Finset.mem_univ t))
  -- Upper bound on ∑ i j, (CMat (i, i) (j, j)).re
  have hupper : ∑ i : IIdx, ∑ j : IIdx, (CMat (i, i) (j, j)).re ≤
      (kappa : ℝ) * ∑ i : IIdx, (CMat (i, i) (i, i)).re := by
    have hLHS : ∑ i : IIdx, ∑ j : IIdx, (CMat (i, i) (j, j)).re =
        ∑ t : L, ‖∑ i : IIdx, z t i‖ ^ 2 := by
      have h1 : ∑ i : IIdx, ∑ j : IIdx, CMat (i, i) (j, j) =
          ∑ t : L, (∑ i : IIdx, z t i) * star (∑ j : IIdx, z t j) := by
        calc
          ∑ i : IIdx, ∑ j : IIdx, CMat (i, i) (j, j)
              = ∑ i : IIdx, ∑ j : IIdx, ∑ t : L, z t i * star (z t j) := by
                refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ =>
                  hCentry i i j j
          _ = ∑ i : IIdx, ∑ t : L, ∑ j : IIdx, z t i * star (z t j) :=
                Finset.sum_congr rfl fun i _ => Finset.sum_comm
          _ = ∑ t : L, ∑ i : IIdx, ∑ j : IIdx, z t i * star (z t j) :=
                Finset.sum_comm
          _ = ∑ t : L, (∑ i : IIdx, z t i) * star (∑ j : IIdx, z t j) := by
                refine Finset.sum_congr rfl fun t _ => ?_
                rw [star_sum, Finset.sum_mul_sum]
      have hre := congrArg Complex.re h1
      simp only [Complex.re_sum, hmul_star_re] at hre
      exact hre
    have hRHS : ∑ i : IIdx, (CMat (i, i) (i, i)).re = ∑ t : L, ∑ i : IIdx, ‖z t i‖ ^ 2 := by
      have h1 : ∀ i : IIdx, (CMat (i, i) (i, i)).re = ∑ t : L, ‖z t i‖ ^ 2 := fun i => by
        rw [hCentry i i i i, Complex.re_sum]
        simp_rw [hmul_star_re]
        rfl
      simp_rw [h1]
      exact Finset.sum_comm
    rw [hLHS, hRHS, Finset.mul_sum]
    refine Finset.sum_le_sum fun t _ => ?_
    let J := Finset.univ.filter (fun i : IIdx => z t i ≠ 0)
    have hsumJ : ∑ i : IIdx, z t i = ∑ i ∈ J, z t i := by
      symm
      refine Finset.sum_subset (Finset.subset_univ _) fun i _ hi => ?_
      simpa [J] using hi
    have hnorm_le : ‖∑ i ∈ J, z t i‖ ≤ ∑ i ∈ J, ‖z t i‖ := norm_sum_le _ _
    have hsq_le : ‖∑ i : IIdx, z t i‖ ^ 2 ≤ (∑ i ∈ J, ‖z t i‖) ^ 2 := by
      rw [hsumJ]
      exact pow_le_pow_left₀ (norm_nonneg _) hnorm_le 2
    have hcs : (∑ i ∈ J, ‖z t i‖) ^ 2 ≤ (J.card : ℝ) * ∑ i ∈ J, ‖z t i‖ ^ 2 :=
      sq_sum_le_card_mul_sum_sq
    have hsub_sq : ∑ i ∈ J, ‖z t i‖ ^ 2 ≤ ∑ i : IIdx, ‖z t i‖ ^ 2 :=
      Finset.sum_le_univ_sum_of_nonneg fun i => sq_nonneg _
    have hcard_le : (J.card : ℝ) ≤ (kappa : ℝ) := by exact_mod_cast hsupp_card t
    calc
      ‖∑ i : IIdx, z t i‖ ^ 2 ≤ (∑ i ∈ J, ‖z t i‖) ^ 2 := hsq_le
      _ ≤ (J.card : ℝ) * ∑ i ∈ J, ‖z t i‖ ^ 2 := hcs
      _ ≤ (kappa : ℝ) * ∑ i : IIdx, ‖z t i‖ ^ 2 :=
          mul_le_mul hcard_le hsub_sq (Finset.sum_nonneg fun _ _ => sq_nonneg _) (Nat.cast_nonneg _)
  -- Combine lower and upper bounds to contradict K * kappa < Q
  rw [sum_CMat_diag_diag] at hupper
  have hcomb : (Fintype.card DIdx : ℝ) * (Q : ℝ) ^ 2 ≤
      (K : ℝ) * ((kappa : ℝ) * ((Q : ℝ) * (Fintype.card DIdx : ℝ))) :=
    sum_CMat_block_re_ge.trans (mul_le_mul_of_nonneg_left hupper (Nat.cast_nonneg K))
  have hDQpos : (0 : ℝ) < (Fintype.card DIdx : ℝ) * (Q : ℝ) :=
    mul_pos (Nat.cast_pos.mpr card_DIdx_pos) (Nat.cast_pos.mpr Q_pos)
  have hQle : (Q : ℝ) ≤ (K : ℝ) * (kappa : ℝ) := by
    have h1 : (Q : ℝ) * ((Fintype.card DIdx : ℝ) * (Q : ℝ)) ≤
        ((K : ℝ) * (kappa : ℝ)) * ((Fintype.card DIdx : ℝ) * (Q : ℝ)) := by linarith
    exact le_of_mul_le_mul_right h1 hDQpos
  have hQlt : (K : ℝ) * (kappa : ℝ) < (Q : ℝ) := by
    exact_mod_cast K_mul_kappa_lt_Q
  linarith

/-! ### Section 6: Disproof of PPTSwappingConjecture -/

def swapDimI : ℕ := Fintype.card IIdx
def swapDimD : ℕ := Fintype.card DIdx

def equivI : Fin swapDimI ≃ IIdx := (Fintype.equivFin IIdx).symm
def equivD : Fin swapDimD ≃ DIdx := (Fintype.equivFin DIdx).symm

def swapRhoAB : Mat (Fin swapDimI × Fin swapDimD) :=
  Matrix.of fun x y =>
    (((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℂ) * HMat (equivI x.1) (equivI y.1) (equivD x.2) (equivD y.2)

def swapRhoCD : Mat (Fin swapDimD × Fin swapDimI) :=
  Matrix.of fun x y =>
    (((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℂ) * HMat (equivI x.2) (equivI y.2) (equivD x.1) (equivD y.1)

def swapMBC : Mat (Fin swapDimD × Fin swapDimD) :=
  Matrix.of fun x y => if x.1 = x.2 ∧ y.1 = y.2 then ((swapDimD : ℝ)⁻¹ : ℂ) else 0

lemma swapDimD_pos : 0 < swapDimD := card_DIdx_pos
lemma two_le_swapDimD : 2 ≤ swapDimD := two_le_card_DIdx
lemma two_le_swapDimI : 2 ≤ swapDimI := two_le_card_IIdx

lemma swapRhoAB_posSemidef : swapRhoAB.PosSemidef := by
  let V : Matrix (KIdx × DIdx) (Fin swapDimI × Fin swapDimD) ℂ :=
    Matrix.of fun ks x => ((uVec (equivI x.1).1 ks.1 * PMat (equivI x.1) (equivD x.2) ks.2 : ℝ) : ℂ)
  have heq : swapRhoAB = (((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℝ) • (Vᴴ * V) := by
    ext x y
    simp only [swapRhoAB, Matrix.of_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Complex.real_smul, V, Complex.star_def, Complex.conj_ofReal]
    have hsc : (((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℂ) = ((((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hsc]
    congr 1
    rw [Fintype.sum_prod_type]
    have hmul : ∀ (kx : KIdx) (s : DIdx),
        ((uVec (equivI x.1).1 kx * PMat (equivI x.1) (equivD x.2) s : ℝ) : ℂ) *
          ((uVec (equivI y.1).1 kx * PMat (equivI y.1) (equivD y.2) s : ℝ) : ℂ) =
        (((uVec (equivI x.1).1 kx * uVec (equivI y.1).1 kx) *
          (PMat (equivI x.1) (equivD x.2) s * PMat (equivI y.1) s (equivD y.2)) : ℝ) : ℂ) := by
      intro kx s
      have hsym : PMat (equivI y.1) (equivD y.2) s = PMat (equivI y.1) s (equivD y.2) :=
        congrFun (congrFun (PMat_symm (equivI y.1)).symm (equivD y.2)) s
      rw [hsym]
      push_cast
      ring
    simp_rw [hmul, ← Complex.ofReal_sum]
    simp only [HMat, HMatR, Matrix.map_apply, Matrix.smul_apply, Matrix.mul_apply, smul_eq_mul,
      cGram]
    congr 1
    rw [Finset.sum_mul_sum]
  rw [heq]
  have hnonneg : (0 : ℝ) ≤ ((swapDimD : ℝ) * (Q : ℝ))⁻¹ :=
    inv_nonneg.mpr (mul_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _))
  exact (Matrix.posSemidef_conjTranspose_mul_self V).smul hnonneg

lemma swapRhoAB_trace : swapRhoAB.trace = 1 := by
  simp only [Matrix.trace, Matrix.diag, swapRhoAB, Matrix.of_apply, Fintype.sum_prod_type]
  simp_rw [← Finset.mul_sum]
  have hsum : ∑ a : Fin swapDimI, ∑ b : Fin swapDimD,
      HMat (equivI a) (equivI a) (equivD b) (equivD b) =
      (((Q : ℝ) * (swapDimD : ℝ) : ℝ) : ℂ) := by
    calc
      ∑ a : Fin swapDimI, ∑ b : Fin swapDimD,
          HMat (equivI a) (equivI a) (equivD b) (equivD b)
          = ∑ i : IIdx, ∑ x : DIdx, HMat i i x x := by
            rw [Equiv.sum_comp equivI (fun i => ∑ b : Fin swapDimD, HMat i i (equivD b) (equivD b))]
            refine Finset.sum_congr rfl fun i _ => Equiv.sum_comp equivD (fun x => HMat i i x x)
      _ = ∑ i : IIdx, ((PMat i).trace : ℂ) := by
            refine Finset.sum_congr rfl fun i _ => ?_
            simp [HMat, HMatR_diag, Matrix.trace, Matrix.diag]
      _ = (((Q : ℝ) * (swapDimD : ℝ) : ℝ) : ℂ) := by
            rw [← Complex.ofReal_sum, ← Matrix.trace_sum, PMat_sum_all, Matrix.trace_smul,
                Matrix.trace_one, smul_eq_mul]
            rfl
  rw [hsum]
  have hDne : (swapDimD : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimD_pos)
  have hQne : (Q : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt Q_pos)
  push_cast
  field_simp [hDne, hQne]

lemma swapRhoAB_isPPT : IsPPTState swapRhoAB := by
  refine ⟨⟨swapRhoAB_posSemidef, swapRhoAB_trace⟩, ?_⟩
  have hpt : partialTranspose₂ swapRhoAB = swapRhoAB := by
    ext x y
    simp only [partialTranspose₂, swapRhoAB, Matrix.of_apply]
    congr 1
    exact congrFun (congrFun (HMat_transpose (equivI x.1) (equivI y.1)) (equivD x.2)) (equivD y.2)
  rw [hpt]
  exact swapRhoAB_posSemidef

lemma swapRhoCD_posSemidef : swapRhoCD.PosSemidef := by
  have heq : swapRhoCD = swapRhoAB.submatrix Prod.swap Prod.swap := by
    ext x y
    simp [swapRhoCD, swapRhoAB]
  rw [heq]
  exact swapRhoAB_posSemidef.submatrix Prod.swap

lemma swapRhoCD_trace : swapRhoCD.trace = 1 := by
  have heq : swapRhoCD.trace = swapRhoAB.trace := by
    simp only [Matrix.trace, Matrix.diag, swapRhoCD, swapRhoAB, Matrix.of_apply,
      Fintype.sum_prod_type]
    exact Finset.sum_comm
  rw [heq, swapRhoAB_trace]

lemma swapRhoCD_isPPT : IsPPTState swapRhoCD := by
  refine ⟨⟨swapRhoCD_posSemidef, swapRhoCD_trace⟩, ?_⟩
  have hpt : partialTranspose₂ swapRhoCD = swapRhoCD := by
    ext x y
    simp only [partialTranspose₂, swapRhoCD, Matrix.of_apply]
    congr 1
    rw [HMat_symm_idx (equivI y.2) (equivI x.2)]
  rw [hpt]
  exact swapRhoCD_posSemidef

lemma swapMBC_isEffect : IsMeasurementEffect swapMBC := by
  have hH : swapMBCᴴ = swapMBC := by
    ext x y
    simp only [Matrix.conjTranspose_apply, swapMBC, Matrix.of_apply]
    by_cases h : x.1 = x.2 ∧ y.1 = y.2
    · have h' : y.1 = y.2 ∧ x.1 = x.2 := ⟨h.2, h.1⟩
      simp [h, h']
    · have h' : ¬ (y.1 = y.2 ∧ x.1 = x.2) := fun h2 => h ⟨h2.2, h2.1⟩
      simp [h, h']
  have hsq : swapMBC * swapMBC = swapMBC := by
    ext x y
    simp only [Matrix.mul_apply, swapMBC, Matrix.of_apply, Fintype.sum_prod_type]
    by_cases hx : x.1 = x.2
    · by_cases hy : y.1 = y.2
      · simp only [hx, hy, true_and, and_self, ↓reduceIte]
        have hsum : ∑ a : Fin swapDimD, ∑ b : Fin swapDimD,
            (if a = b then ((swapDimD : ℝ)⁻¹ : ℂ) else 0) *
              (if a = b then ((swapDimD : ℝ)⁻¹ : ℂ) else 0) =
            ((swapDimD : ℝ)⁻¹ : ℂ) := by
          have hinner : ∀ a : Fin swapDimD,
              ∑ b : Fin swapDimD,
                (if a = b then ((swapDimD : ℝ)⁻¹ : ℂ) else 0) *
                  (if a = b then ((swapDimD : ℝ)⁻¹ : ℂ) else 0) =
              ((swapDimD : ℝ)⁻¹ : ℂ) * ((swapDimD : ℝ)⁻¹ : ℂ) := fun a => by
            simp
          simp_rw [hinner]
          simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
          have hDne : (swapDimD : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimD_pos)
          push_cast
          field_simp [hDne]
        simpa using hsum
      · simp [hy]
    · simp [hx]
  refine ⟨?_, ?_⟩
  · have h : swapMBC = swapMBCᴴ * swapMBC := by rw [hH, hsq]
    rw [h]
    exact Matrix.posSemidef_conjTranspose_mul_self swapMBC
  · have h1sq : (1 - swapMBC)ᴴ * (1 - swapMBC) = 1 - swapMBC := by
      rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_one, hH, sub_mul, mul_sub, mul_sub,
          one_mul, one_mul, mul_one, hsq]
      abel
    rw [← h1sq]
    exact Matrix.posSemidef_conjTranspose_mul_self (1 - swapMBC)

lemma swapped_eq_CMat (a b : Fin swapDimI × Fin swapDimI) :
    swappedUnnormalized swapRhoAB swapRhoCD swapMBC a b =
      (((swapDimD : ℝ) ^ 3 * (Q : ℝ) ^ 2)⁻¹ : ℂ) *
        CMat (equivI a.1, equivI a.2) (equivI b.1, equivI b.2) := by
  simp only [swappedUnnormalized, partialTraceBC, liftBC, Matrix.of_apply, Matrix.mul_apply]
  have hinner : ∀ (j k : Fin swapDimD),
      (∑ x : (Fin swapDimI × Fin swapDimD) × (Fin swapDimD × Fin swapDimI),
        (if a.1 = x.1.1 ∧ a.2 = x.2.2 then swapMBC (j, k) (x.1.2, x.2.1) else 0) *
          (swapRhoAB ⊗ₖ swapRhoCD) x ((b.1, j), (k, b.2))) =
      if j = k then
        ∑ yB : Fin swapDimD,
          ((swapDimD : ℝ)⁻¹ : ℂ) * (swapRhoAB (a.1, yB) (b.1, j) * swapRhoCD (yB, a.2) (j, b.2))
      else 0 := by
    intro j k
    rw [Fintype.sum_prod_type]
    simp_rw [Fintype.sum_prod_type, Matrix.kronecker_apply, ite_mul, zero_mul]
    have hkill :
        (∑ yA : Fin swapDimI, ∑ yB : Fin swapDimD, ∑ yC : Fin swapDimD, ∑ yD : Fin swapDimI,
          if a.1 = yA ∧ a.2 = yD then
            swapMBC (j, k) (yB, yC) * (swapRhoAB (yA, yB) (b.1, j) * swapRhoCD (yC, yD) (k, b.2))
          else 0) =
        ∑ yB : Fin swapDimD, ∑ yC : Fin swapDimD,
          swapMBC (j, k) (yB, yC) * (swapRhoAB (a.1, yB) (b.1, j) * swapRhoCD (yC, a.2) (k, b.2)) := by
      have h1 : ∀ yA : Fin swapDimI,
          (∑ yB : Fin swapDimD, ∑ yC : Fin swapDimD, ∑ yD : Fin swapDimI,
            if a.1 = yA ∧ a.2 = yD then
              swapMBC (j, k) (yB, yC) * (swapRhoAB (yA, yB) (b.1, j) * swapRhoCD (yC, yD) (k, b.2))
            else 0) =
          if a.1 = yA then
            ∑ yB : Fin swapDimD, ∑ yC : Fin swapDimD,
              swapMBC (j, k) (yB, yC) * (swapRhoAB (yA, yB) (b.1, j) * swapRhoCD (yC, a.2) (k, b.2))
          else 0 := fun yA => by
        by_cases hA : a.1 = yA
        · simp [hA]
        · simp [hA]
      simp_rw [h1]
      simp
    rw [hkill]
    by_cases hjk : j = k
    · subst hjk
      simp only [↓reduceIte, swapMBC, Matrix.of_apply, true_and]
      refine Finset.sum_congr rfl fun yB _ => by simp
    · simp only [hjk, ↓reduceIte, swapMBC, Matrix.of_apply, false_and, zero_mul,
        Finset.sum_const_zero]
  simp_rw [hinner]
  simp only [Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
  simp only [swapRhoAB, swapRhoCD, Matrix.of_apply]
  have hfactor : ∀ (j yB : Fin swapDimD),
      ((swapDimD : ℝ)⁻¹ : ℂ) *
        ((((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℂ) * HMat (equivI a.1) (equivI b.1) (equivD yB) (equivD j) *
          ((((swapDimD : ℝ) * (Q : ℝ))⁻¹ : ℂ) * HMat (equivI a.2) (equivI b.2) (equivD yB) (equivD j))) =
      (((swapDimD : ℝ) ^ 3 * (Q : ℝ) ^ 2)⁻¹ : ℂ) *
        (HMat (equivI a.1) (equivI b.1) (equivD j) (equivD yB) *
          HMat (equivI a.2) (equivI b.2) (equivD yB) (equivD j)) := by
    intro j yB
    have hsym := congrFun (congrFun (HMat_transpose (equivI a.1) (equivI b.1)) (equivD yB)) (equivD j)
    simp only [Matrix.transpose_apply] at hsym
    rw [hsym]
    have hDne : (swapDimD : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimD_pos)
    have hQne : (Q : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt Q_pos)
    push_cast
    field_simp [hDne, hQne]
  simp_rw [hfactor, ← Finset.mul_sum]
  congr 1
  simp only [CMat, Matrix.of_apply, Matrix.trace, Matrix.diag, Matrix.mul_apply]
  rw [Equiv.sum_comp equivD (fun x => ∑ yB : Fin swapDimD,
      HMat (equivI a.1) (equivI b.1) x (equivD yB) * HMat (equivI a.2) (equivI b.2) (equivD yB) x)]
  refine Finset.sum_congr rfl fun x _ =>
    Equiv.sum_comp equivD (fun y => HMat (equivI a.1) (equivI b.1) x y * HMat (equivI a.2) (equivI b.2) y x)

lemma swapped_trace :
    (swappedUnnormalized swapRhoAB swapRhoCD swapMBC).trace =
      (((swapDimD : ℝ) ^ 2)⁻¹ : ℂ) := by
  simp only [Matrix.trace, Matrix.diag]
  simp_rw [swapped_eq_CMat, ← Finset.mul_sum]
  have hsum : ∑ a : Fin swapDimI × Fin swapDimI,
      CMat (equivI a.1, equivI a.2) (equivI a.1, equivI a.2) = CMat.trace := by
    simp only [Matrix.trace, Matrix.diag]
    exact Equiv.sum_comp (Equiv.prodCongr equivI equivI) (fun x : IIdx × IIdx => CMat x x)
  rw [hsum, CMat_trace]
  have hDne : (swapDimD : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimD_pos)
  have hQne : (Q : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt Q_pos)
  change (((swapDimD : ℝ) ^ 3 * (Q : ℝ) ^ 2)⁻¹ : ℂ) * (((Q : ℝ) ^ 2 * (swapDimD : ℝ) : ℝ) : ℂ) = _
  push_cast
  field_simp [hDne, hQne]

theorem not_ppt_swapping : ¬ PPTSwappingConjecture := by
  intro hconj
  let W := swappedUnnormalized swapRhoAB swapRhoCD swapMBC
  have htr : W.trace = (((swapDimD : ℝ) ^ 2)⁻¹ : ℂ) := swapped_trace
  have htr_re : 0 < W.trace.re := by
    rw [htr]
    have hDpos : (0 : ℝ) < (swapDimD : ℝ) := Nat.cast_pos.mpr swapDimD_pos
    have : (((swapDimD : ℝ) ^ 2)⁻¹ : ℂ).re = ((swapDimD : ℝ) ^ 2)⁻¹ := by
      rw [show (((swapDimD : ℝ) ^ 2)⁻¹ : ℂ) = ((((swapDimD : ℝ) ^ 2)⁻¹ : ℝ) : ℂ) by push_cast; rfl]
      exact Complex.ofReal_re _
    rw [this]
    positivity
  have hsep := hconj swapDimI swapDimD swapDimD swapDimI
    two_le_swapDimI two_le_swapDimD two_le_swapDimD two_le_swapDimI
    swapRhoAB swapRhoCD swapMBC swapRhoAB_isPPT swapRhoCD_isPPT swapMBC_isEffect htr_re
  obtain ⟨-, r, p_wt, σ, τ, hp, -, hσ, hτ, hdeq⟩ := hsep
  let α : ℝ := ((swapDimD : ℝ) * (Q : ℝ) ^ 2)⁻¹
  have hα : 0 < α := by
    unfold α
    have hDpos : (0 : ℝ) < (swapDimD : ℝ) := Nat.cast_pos.mpr swapDimD_pos
    have hQpos : (0 : ℝ) < (Q : ℝ) := Nat.cast_pos.mpr Q_pos
    positivity
  apply CMat_not_separable_cone hα p_wt
    (fun l => (σ l).submatrix equivI.symm equivI.symm)
    (fun l => (τ l).submatrix equivI.symm equivI.symm)
    hp
    (fun l => (hσ l).1.submatrix equivI.symm)
    (fun l => (hτ l).1.submatrix equivI.symm)
  ext x y
  rcases x with ⟨x₁, x₂⟩
  rcases y with ⟨y₁, y₂⟩
  have h1 := congrFun (congrFun hdeq (equivI.symm x₁, equivI.symm x₂))
    (equivI.symm y₁, equivI.symm y₂)
  simp only [Matrix.smul_apply, Matrix.sum_apply, Matrix.kronecker_apply, Matrix.submatrix_apply,
    smul_eq_mul] at h1 ⊢
  rw [← h1]
  change (α : ℂ) * CMat (x₁, x₂) (y₁, y₂) =
    (W.trace)⁻¹ * W (equivI.symm x₁, equivI.symm x₂) (equivI.symm y₁, equivI.symm y₂)
  rw [htr]
  dsimp only [W]
  rw [swapped_eq_CMat]
  simp only [Equiv.apply_symm_apply, α]
  have hDne : (swapDimD : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimD_pos)
  have hQne : (Q : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt Q_pos)
  push_cast
  field_simp [hDne, hQne]

/-! ### Section 7: Disproof of PPTSquaredChannelConjecture -/

def krausMap {d₁ d₂ : ℕ} {ι : Type*} [Fintype ι]
    (K : ι → Matrix (Fin d₂) (Fin d₁) ℂ) : Mat (Fin d₁) →ₗ[ℂ] Mat (Fin d₂) where
  toFun X := ∑ t : ι, K t * X * (K t)ᴴ
  map_add' X Y := by
    simp only [Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by
    rw [RingHom.id_apply, Finset.smul_sum]
    refine Finset.sum_congr rfl fun t _ => by rw [Matrix.mul_smul, Matrix.smul_mul]

lemma posSemidef_sum {n ι : Type*} [Fintype n] (s : Finset ι)
    (f : ι → Mat n) (hf : ∀ i ∈ s, (f i).PosSemidef) :
    (∑ i ∈ s, f i).PosSemidef := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Matrix.PosSemidef.zero]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add
      (ih fun i hi => hf i (Finset.mem_insert_of_mem hi))

lemma krausMap_isCP {d₁ d₂ : ℕ} {ι : Type*} [Fintype ι]
    (K : ι → Matrix (Fin d₂) (Fin d₁) ℂ) :
    IsCompletelyPositive (krausMap K) := by
  intro r X hX
  have hamp : amplify (krausMap K) X =
      ∑ t : ι, ((1 : Mat (Fin r)) ⊗ₖ K t) * X * ((1 : Mat (Fin r)) ⊗ₖ K t)ᴴ := by
    ext a b
    simp only [amplify, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Matrix.of_apply,
      Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply]
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [Fintype.sum_prod_type]
    have hinner : ∀ y₁ : Fin r, ∀ y₂ : Fin d₁,
        (∑ x : Fin r × Fin d₁,
          ((1 : Mat (Fin r)) ⊗ₖ K t) a x * X x (y₁, y₂)) *
            star (((1 : Mat (Fin r)) ⊗ₖ K t) b (y₁, y₂)) =
        if b.1 = y₁ then
          (∑ x₂ : Fin d₁, K t a.2 x₂ * X (a.1, x₂) (b.1, y₂)) * star (K t b.2 y₂)
        else 0 := by
      intro y₁ y₂
      rw [Matrix.kronecker_apply, Matrix.one_apply]
      by_cases hby : b.1 = y₁
      · subst hby
        simp only [↓reduceIte, one_mul]
        congr 1
        rw [Fintype.sum_prod_type]
        have hx : ∀ x₁ : Fin r,
            (∑ x₂ : Fin d₁, ((1 : Mat (Fin r)) ⊗ₖ K t) a (x₁, x₂) * X (x₁, x₂) (b.1, y₂)) =
            if a.1 = x₁ then ∑ x₂ : Fin d₁, K t a.2 x₂ * X (a.1, x₂) (b.1, y₂) else 0 := by
          intro x₁
          by_cases hax : a.1 = x₁
          · subst hax
            simp [Matrix.kronecker_apply, Matrix.one_apply]
          · simp [Matrix.kronecker_apply, Matrix.one_apply, hax]
        simp_rw [hx]
        simp
      · simp [hby]
    simp_rw [hinner]
    simp
  rw [hamp]
  exact posSemidef_sum Finset.univ _ fun t _ =>
    hX.mul_mul_conjTranspose_same ((1 : Mat (Fin r)) ⊗ₖ K t)

def equivD1 : Fin (swapDimD + 1) ≃ Option DIdx :=
  (Fintype.equivFinOfCardEq (by simp [swapDimD])).symm

def equivI1 : Fin (swapDimI + 1) ≃ Option IIdx :=
  (Fintype.equivFinOfCardEq (by simp [swapDimI])).symm

def KOp (ks : KIdx × DIdx) : Matrix DIdx IIdx ℂ :=
  Matrix.of fun a i => ((uVec i.1 ks.1 * PMat i a ks.2 : ℝ) : ℂ)

lemma sum_KOp_mul_conjTranspose_entry (i j : IIdx) (a b : DIdx) :
    ∑ ks : KIdx × DIdx, KOp ks a i * star (KOp ks b j) = HMat i j a b := by
  rw [Fintype.sum_prod_type]
  have hterm : ∀ (kx : KIdx) (s : DIdx),
      KOp (kx, s) a i * star (KOp (kx, s) b j) =
      (((uVec i.1 kx * uVec j.1 kx) * (PMat i a s * PMat j s b) : ℝ) : ℂ) := by
    intro kx s
    simp only [KOp, Matrix.of_apply, Complex.star_def, Complex.conj_ofReal]
    have hsym : PMat j b s = PMat j s b := congrFun (congrFun (PMat_symm j).symm b) s
    rw [hsym]
    push_cast
    ring
  simp_rw [hterm, ← Complex.ofReal_sum]
  simp only [HMat, HMatR, Matrix.map_apply, Matrix.smul_apply, Matrix.mul_apply, smul_eq_mul, cGram]
  congr 1
  rw [Finset.sum_mul_sum]

lemma sum_KOp_star_mul_entry (i j : IIdx) (a b : DIdx) :
    ∑ ks : KIdx × DIdx, star (KOp ks a i) * KOp ks b j = HMat i j a b := by
  have heq : ∀ ks : KIdx × DIdx, star (KOp ks a i) * KOp ks b j = KOp ks a i * star (KOp ks b j) := by
    intro ks
    simp [KOp, Complex.star_def]
  simp_rw [heq]
  exact sum_KOp_mul_conjTranspose_entry i j a b

def AOp : Mat IIdx := ∑ ks : KIdx × DIdx, (KOp ks)ᴴ * KOp ks

lemma AOp_entry (i j : IIdx) : AOp i j = (HMat i j).trace := by
  simp only [AOp, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.trace,
    Matrix.diag]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => sum_KOp_star_mul_entry i j a a

lemma AOp_posSemidef : AOp.PosSemidef :=
  posSemidef_sum Finset.univ _ fun ks _ => Matrix.posSemidef_conjTranspose_mul_self (KOp ks)

lemma AOp_trace : AOp.trace = (((Q : ℝ) * (swapDimD : ℝ) : ℝ) : ℂ) := by
  simp only [Matrix.trace, Matrix.diag]
  simp_rw [AOp_entry]
  have hdiag : ∀ i : IIdx, (HMat i i).trace = ((PMat i).trace : ℂ) := fun i => by
    simp [HMat, HMatR_diag, Matrix.trace, Matrix.diag]
  simp_rw [hdiag, ← Complex.ofReal_sum, ← Matrix.trace_sum, PMat_sum_all, Matrix.trace_smul,
    Matrix.trace_one, smul_eq_mul]
  rfl

def cSc : ℝ := (1 + (Q : ℝ) * (swapDimD : ℝ))⁻¹

lemma cSc_pos : 0 < cSc := by
  unfold cSc
  have hQ : (0 : ℝ) < (Q : ℝ) := Nat.cast_pos.mpr Q_pos
  have hD : (0 : ℝ) < (swapDimD : ℝ) := Nat.cast_pos.mpr swapDimD_pos
  positivity

lemma cSc_mul_QD_le_one : cSc * ((Q : ℝ) * (swapDimD : ℝ)) ≤ 1 := by
  unfold cSc
  have hQD : (0 : ℝ) ≤ (Q : ℝ) * (swapDimD : ℝ) :=
    mul_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)
  have hden : (0 : ℝ) < 1 + (Q : ℝ) * (swapDimD : ℝ) := by linarith
  rw [inv_mul_le_iff₀ hden]
  linarith

def FOp : Mat IIdx := 1 - (cSc : ℂ) • AOp

lemma FOp_posSemidef : FOp.PosSemidef := by
  refine Matrix.PosSemidef.of_dotProduct_mulVec_nonneg ?_ ?_
  · unfold FOp
    have hA : AOp.IsHermitian := AOp_posSemidef.isHermitian
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
      Matrix.conjTranspose_smul, hA.eq, Complex.star_def, Complex.conj_ofReal]
  · intro v
    have hnorm_v : star v ⬝ᵥ v = ((∑ i : IIdx, ‖v i‖ ^ 2 : ℝ) : ℂ) := by
      simp only [dotProduct, Pi.star_apply, Complex.ofReal_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hAv : star v ⬝ᵥ (AOp *ᵥ v) =
        ((∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2 : ℝ) : ℂ) := by
      simp only [AOp, Matrix.sum_mulVec, dotProduct_sum, Complex.ofReal_sum]
      refine Finset.sum_congr rfl fun ks _ => ?_
      have h1 : star v ⬝ᵥ (((KOp ks)ᴴ * KOp ks) *ᵥ v) =
          ∑ a : DIdx, star ((KOp ks *ᵥ v) a) * (KOp ks *ᵥ v) a := by
        rw [← Matrix.mulVec_mulVec, dotProduct_mulVec, ← Matrix.star_mulVec]
        rfl
      rw [h1]
      refine Finset.sum_congr rfl fun a _ => ?_
      simp only [Matrix.mulVec, dotProduct, Complex.star_def, mul_comm, Complex.mul_conj,
        Complex.normSq_eq_norm_sq]
    have hcs_bound :
        ∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2 ≤
        ((Q : ℝ) * (swapDimD : ℝ)) * ∑ i : IIdx, ‖v i‖ ^ 2 := by
      have hterm : ∀ (ks : KIdx × DIdx) (a : DIdx),
          ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2 ≤
          (∑ i : IIdx, ‖KOp ks a i‖ ^ 2) * (∑ i : IIdx, ‖v i‖ ^ 2) := by
        intro ks a
        calc
          ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2
              ≤ (∑ i : IIdx, ‖KOp ks a i * v i‖) ^ 2 :=
                pow_le_pow_left₀ (norm_nonneg _) (norm_sum_le _ _) 2
          _ = (∑ i : IIdx, ‖KOp ks a i‖ * ‖v i‖) ^ 2 := by
                simp_rw [norm_mul]
          _ ≤ (∑ i : IIdx, ‖KOp ks a i‖ ^ 2) * (∑ i : IIdx, ‖v i‖ ^ 2) :=
                Finset.sum_mul_sq_le_sq_mul_sq _ _ _
      have hsum_norm : ∑ ks : KIdx × DIdx, ∑ a : DIdx, ∑ i : IIdx, ‖KOp ks a i‖ ^ 2 =
          (Q : ℝ) * (swapDimD : ℝ) := by
        have htr := congrArg Complex.re AOp_trace
        rw [Complex.ofReal_re] at htr
        rw [← htr]
        simp only [AOp, Matrix.trace, Matrix.diag, Matrix.sum_apply, Matrix.mul_apply,
          Matrix.conjTranspose_apply, Complex.re_sum]
        have hre : ∀ (i : IIdx) (ks : KIdx × DIdx) (a : DIdx),
            (star (KOp ks a i) * KOp ks a i).re = ‖KOp ks a i‖ ^ 2 := fun i ks a => by
          rw [Complex.star_def, mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq,
            Complex.ofReal_re]
        simp_rw [hre]
        calc
          ∑ ks : KIdx × DIdx, ∑ a : DIdx, ∑ i : IIdx, ‖KOp ks a i‖ ^ 2
              = ∑ ks : KIdx × DIdx, ∑ i : IIdx, ∑ a : DIdx, ‖KOp ks a i‖ ^ 2 :=
                Finset.sum_congr rfl fun _ _ => Finset.sum_comm
          _ = ∑ i : IIdx, ∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖KOp ks a i‖ ^ 2 :=
                Finset.sum_comm
      calc
        ∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2
            ≤ ∑ ks : KIdx × DIdx, ∑ a : DIdx,
                (∑ i : IIdx, ‖KOp ks a i‖ ^ 2) * (∑ i : IIdx, ‖v i‖ ^ 2) :=
              Finset.sum_le_sum fun ks _ => Finset.sum_le_sum fun a _ => hterm ks a
        _ = (∑ ks : KIdx × DIdx, ∑ a : DIdx, ∑ i : IIdx, ‖KOp ks a i‖ ^ 2) *
              (∑ i : IIdx, ‖v i‖ ^ 2) := by
              simp_rw [← Finset.sum_mul]
        _ = ((Q : ℝ) * (swapDimD : ℝ)) * ∑ i : IIdx, ‖v i‖ ^ 2 := by rw [hsum_norm]
    have heq_val : star v ⬝ᵥ (FOp *ᵥ v) =
        (((∑ i : IIdx, ‖v i‖ ^ 2) -
          cSc * (∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2) : ℝ) : ℂ) := by
      unfold FOp
      rw [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec, dotProduct_sub,
        dotProduct_smul, smul_eq_mul, hnorm_v, hAv]
      push_cast
      rfl
    rw [heq_val]
    have hnonneg : (0 : ℝ) ≤ (∑ i : IIdx, ‖v i‖ ^ 2) -
        cSc * (∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2) := by
      have hv_nn : (0 : ℝ) ≤ ∑ i : IIdx, ‖v i‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
      have h1 : cSc * (∑ ks : KIdx × DIdx, ∑ a : DIdx, ‖∑ i : IIdx, KOp ks a i * v i‖ ^ 2) ≤
          cSc * (((Q : ℝ) * (swapDimD : ℝ)) * ∑ i : IIdx, ‖v i‖ ^ 2) :=
        mul_le_mul_of_nonneg_left hcs_bound (le_of_lt cSc_pos)
      have h2 : cSc * (((Q : ℝ) * (swapDimD : ℝ)) * ∑ i : IIdx, ‖v i‖ ^ 2) ≤
          1 * ∑ i : IIdx, ‖v i‖ ^ 2 := by
        rw [← mul_assoc]
        exact mul_le_mul_of_nonneg_right cSc_mul_QD_le_one hv_nn
      linarith
    exact_mod_cast hnonneg

def BF : Mat IIdx := Classical.choose (posSemidef_exists_conjTranspose_mul_self FOp_posSemidef)

lemma BF_spec : FOp = BFᴴ * BF :=
  Classical.choose_spec (posSemidef_exists_conjTranspose_mul_self FOp_posSemidef)

def KPhi : (KIdx × DIdx) ⊕ IIdx → Matrix (Fin (swapDimD + 1)) (Fin swapDimI) ℂ
  | Sum.inl ks => Matrix.of fun x y =>
      match equivD1 x with
      | some a => (Real.sqrt cSc : ℂ) * KOp ks a (equivI y)
      | none => 0
  | Sum.inr u => Matrix.of fun x y =>
      match equivD1 x with
      | some _ => 0
      | none => BF u (equivI y)

def chPhi : Mat (Fin swapDimI) →ₗ[ℂ] Mat (Fin (swapDimD + 1)) := krausMap KPhi

lemma chPhi_entry_some_some (X : Mat (Fin swapDimI)) (a b : DIdx) :
    chPhi X (equivD1.symm (some a)) (equivD1.symm (some b)) =
      (cSc : ℂ) * ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * HMat (equivI i) (equivI j) a b := by
  simp only [chPhi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_sum_type,
    Matrix.add_apply, Matrix.sum_apply]
  have hright : ∑ u : IIdx, (KPhi (Sum.inr u) * X * (KPhi (Sum.inr u))ᴴ)
      (equivD1.symm (some a)) (equivD1.symm (some b)) = 0 := by
    refine Finset.sum_eq_zero fun u _ => ?_
    simp [Matrix.mul_apply, KPhi, Equiv.apply_symm_apply]
  rw [hright, add_zero]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Matrix.of_apply,
    Equiv.apply_symm_apply]
  have hsqrt : (Real.sqrt cSc : ℂ) * (Real.sqrt cSc : ℂ) = (cSc : ℂ) := by
    rw [← Complex.ofReal_mul, Real.mul_self_sqrt (le_of_lt cSc_pos)]
  calc
    ∑ ks : KIdx × DIdx, ∑ j : Fin swapDimI,
        (∑ i : Fin swapDimI, (Real.sqrt cSc : ℂ) * KOp ks a (equivI i) * X i j) *
          star ((Real.sqrt cSc : ℂ) * KOp ks b (equivI j))
        = ∑ ks : KIdx × DIdx, ∑ j : Fin swapDimI, ∑ i : Fin swapDimI,
            (cSc : ℂ) * (X i j * (KOp ks a (equivI i) * star (KOp ks b (equivI j)))) := by
          refine Finset.sum_congr rfl fun ks _ => Finset.sum_congr rfl fun j _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun i _ => ?_
          simp only [star_mul, Complex.star_def, Complex.conj_ofReal]
          calc
            (Real.sqrt cSc : ℂ) * KOp ks a (equivI i) * X i j *
                ((starRingEnd ℂ) (KOp ks b (equivI j)) * (Real.sqrt cSc : ℂ))
                = ((Real.sqrt cSc : ℂ) * (Real.sqrt cSc : ℂ)) *
                    (X i j * (KOp ks a (equivI i) * (starRingEnd ℂ) (KOp ks b (equivI j)))) := by ring
            _ = (cSc : ℂ) *
                    (X i j * (KOp ks a (equivI i) * (starRingEnd ℂ) (KOp ks b (equivI j)))) := by
                  rw [hsqrt]
    _ = ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          (cSc : ℂ) * (X i j * ∑ ks : KIdx × DIdx, KOp ks a (equivI i) * star (KOp ks b (equivI j))) := by
          rw [Finset.sum_comm]
          trans ∑ j : Fin swapDimI, ∑ i : Fin swapDimI, ∑ ks : KIdx × DIdx,
              (cSc : ℂ) * (X i j * (KOp ks a (equivI i) * star (KOp ks b (equivI j))))
          · refine Finset.sum_congr rfl fun j _ => Finset.sum_comm
          · rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
            simp_rw [← Finset.mul_sum]
    _ = (cSc : ℂ) * ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          X i j * HMat (equivI i) (equivI j) a b := by
          simp_rw [sum_KOp_mul_conjTranspose_entry, ← Finset.mul_sum]

lemma chPhi_entry_none_none (X : Mat (Fin swapDimI)) :
    chPhi X (equivD1.symm none) (equivD1.symm none) =
      ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, X i j * FOp (equivI j) (equivI i) := by
  simp only [chPhi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_sum_type,
    Matrix.add_apply, Matrix.sum_apply]
  have hleft : ∑ ks : KIdx × DIdx, (KPhi (Sum.inl ks) * X * (KPhi (Sum.inl ks))ᴴ)
      (equivD1.symm none) (equivD1.symm none) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, KPhi, Equiv.apply_symm_apply]
  rw [hleft, zero_add]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Matrix.of_apply,
    Equiv.apply_symm_apply]
  calc
    ∑ u : IIdx, ∑ j : Fin swapDimI,
        (∑ i : Fin swapDimI, BF u (equivI i) * X i j) * star (BF u (equivI j))
        = ∑ u : IIdx, ∑ j : Fin swapDimI, ∑ i : Fin swapDimI,
            X i j * (star (BF u (equivI j)) * BF u (equivI i)) := by
          refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun j _ => ?_
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun i _ => by ring
    _ = ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          X i j * ∑ u : IIdx, star (BF u (equivI j)) * BF u (equivI i) := by
          rw [Finset.sum_comm]
          trans ∑ j : Fin swapDimI, ∑ i : Fin swapDimI, ∑ u : IIdx,
              X i j * (star (BF u (equivI j)) * BF u (equivI i))
          · refine Finset.sum_congr rfl fun j _ => Finset.sum_comm
          · rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
            simp_rw [← Finset.mul_sum]
    _ = ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, X i j * FOp (equivI j) (equivI i) := by
          refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
          congr 1
          rw [BF_spec]
          simp [Matrix.mul_apply, Matrix.conjTranspose_apply]

lemma chPhi_entry_some_none (X : Mat (Fin swapDimI)) (a : DIdx) :
    chPhi X (equivD1.symm (some a)) (equivD1.symm none) = 0 := by
  simp only [chPhi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_sum_type,
    Matrix.add_apply, Matrix.sum_apply]
  have h1 : ∑ ks : KIdx × DIdx, (KPhi (Sum.inl ks) * X * (KPhi (Sum.inl ks))ᴴ)
      (equivD1.symm (some a)) (equivD1.symm none) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Equiv.apply_symm_apply]
  have h2 : ∑ u : IIdx, (KPhi (Sum.inr u) * X * (KPhi (Sum.inr u))ᴴ)
      (equivD1.symm (some a)) (equivD1.symm none) = 0 := by
    refine Finset.sum_eq_zero fun u _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Equiv.apply_symm_apply]
  rw [h1, h2, add_zero]

lemma chPhi_entry_none_some (X : Mat (Fin swapDimI)) (b : DIdx) :
    chPhi X (equivD1.symm none) (equivD1.symm (some b)) = 0 := by
  simp only [chPhi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_sum_type,
    Matrix.add_apply, Matrix.sum_apply]
  have h1 : ∑ ks : KIdx × DIdx, (KPhi (Sum.inl ks) * X * (KPhi (Sum.inl ks))ᴴ)
      (equivD1.symm none) (equivD1.symm (some b)) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Equiv.apply_symm_apply]
  have h2 : ∑ u : IIdx, (KPhi (Sum.inr u) * X * (KPhi (Sum.inr u))ᴴ)
      (equivD1.symm none) (equivD1.symm (some b)) = 0 := by
    refine Finset.sum_eq_zero fun u _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPhi, Equiv.apply_symm_apply]
  rw [h1, h2, add_zero]

lemma chPhi_isTP : IsTracePreserving chPhi := by
  intro X
  simp only [Matrix.trace, Matrix.diag]
  rw [← Equiv.sum_comp equivD1.symm (fun x => chPhi X x x)]
  rw [Fintype.sum_option]
  simp_rw [chPhi_entry_some_some, chPhi_entry_none_none]
  have hsum_some :
      (∑ a : DIdx, (cSc : ℂ) * ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * HMat (equivI i) (equivI j) a a) =
      ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * ((cSc : ℂ) * AOp (equivI j) (equivI i)) := by
    rw [← Finset.mul_sum]
    have hswap : (∑ a : DIdx, ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * HMat (equivI i) (equivI j) a a) =
        ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          X i j * (HMat (equivI i) (equivI j)).trace := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← Finset.mul_sum]
      rfl
    rw [hswap, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [AOp_entry, HMat_symm_idx (equivI j) (equivI i)]
    ring
  rw [hsum_some, ← Finset.sum_add_distrib]
  trans ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, if i = j then X i j else 0
  · refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    have hF : FOp (equivI j) (equivI i) + (cSc : ℂ) * AOp (equivI j) (equivI i) =
        if i = j then 1 else 0 := by
      unfold FOp
      simp only [Matrix.sub_apply, Matrix.one_apply, Matrix.smul_apply, smul_eq_mul,
        sub_add_cancel]
      by_cases hij : i = j
      · subst hij; simp
      · have hne : equivI j ≠ equivI i := fun h => hij (equivI.injective h).symm
        simp [hij, hne]
    calc
      X i j * FOp (equivI j) (equivI i) + X i j * ((cSc : ℂ) * AOp (equivI j) (equivI i))
          = X i j * (FOp (equivI j) (equivI i) + (cSc : ℂ) * AOp (equivI j) (equivI i)) := by ring
      _ = X i j * (if i = j then 1 else 0) := by rw [hF]
      _ = if i = j then X i j else 0 := by split_ifs <;> simp
  · simp

lemma chPhi_transpose_comp : (transposeLinearMap (swapDimD + 1)).comp chPhi = chPhi := by
  refine LinearMap.ext fun X => Matrix.ext fun x₁ x₂ => ?_
  change (chPhi X) x₂ x₁ = (chPhi X) x₁ x₂
  have hx1 : x₁ = equivD1.symm (equivD1 x₁) := (Equiv.symm_apply_apply equivD1 x₁).symm
  have hx2 : x₂ = equivD1.symm (equivD1 x₂) := (Equiv.symm_apply_apply equivD1 x₂).symm
  rw [hx1, hx2]
  cases equivD1 x₁ with
  | none =>
    cases equivD1 x₂ with
    | none => rfl
    | some b => rw [chPhi_entry_some_none, chPhi_entry_none_some]
  | some a =>
    cases equivD1 x₂ with
    | none => rw [chPhi_entry_none_some, chPhi_entry_some_none]
    | some b =>
      rw [chPhi_entry_some_some, chPhi_entry_some_some]
      congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      congr 1
      exact congrFun (congrFun (HMat_transpose (equivI i) (equivI j)) a) b

lemma chPhi_isPPT : IsPPTChannel chPhi := by
  refine ⟨⟨krausMap_isCP KPhi, chPhi_isTP⟩, ?_⟩
  rw [chPhi_transpose_comp]
  exact krausMap_isCP KPhi

def KPsi : Option (KIdx × DIdx) → Matrix (Fin (swapDimI + 1)) (Fin (swapDimD + 1)) ℂ
  | some ks => Matrix.of fun x y =>
      match equivI1 x, equivD1 y with
      | some i, some a => ((Real.sqrt (Q : ℝ))⁻¹ : ℂ) * star (KOp ks a i)
      | _, _ => 0
  | none => Matrix.of fun x y =>
      match equivI1 x, equivD1 y with
      | none, none => 1
      | _, _ => 0

def chPsi : Mat (Fin (swapDimD + 1)) →ₗ[ℂ] Mat (Fin (swapDimI + 1)) := krausMap KPsi

lemma chPsi_entry_some_some (Y : Mat (Fin (swapDimD + 1))) (i j : IIdx) :
    chPsi Y (equivI1.symm (some i)) (equivI1.symm (some j)) =
      ((Q : ℝ)⁻¹ : ℂ) * ∑ a : DIdx, ∑ b : DIdx,
        HMat i j a b * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
  simp only [chPsi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_option,
    Matrix.add_apply, Matrix.sum_apply]
  have hnone : (KPsi none * Y * (KPsi none)ᴴ)
      (equivI1.symm (some i)) (equivI1.symm (some j)) = 0 := by
    simp [Matrix.mul_apply, KPsi, Equiv.apply_symm_apply]
  rw [hnone, zero_add]
  have hsqrt : ((Real.sqrt (Q : ℝ))⁻¹ : ℂ) * ((Real.sqrt (Q : ℝ))⁻¹ : ℂ) = ((Q : ℝ)⁻¹ : ℂ) := by
    rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt (Nat.cast_nonneg Q)]
  have hks : ∀ ks : KIdx × DIdx,
      (KPsi (some ks) * Y * (KPsi (some ks))ᴴ) (equivI1.symm (some i)) (equivI1.symm (some j)) =
      ((Q : ℝ)⁻¹ : ℂ) * ∑ a : DIdx, ∑ b : DIdx,
        (star (KOp ks a i) * KOp ks b j) * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
    intro ks
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply]
    rw [← Equiv.sum_comp equivD1.symm
      (fun y₂ => (∑ y₁ : Fin (swapDimD + 1), KPsi (some ks) (equivI1.symm (some i)) y₁ *
          Y y₁ y₂) * star (KPsi (some ks) (equivI1.symm (some j)) y₂))]
    rw [Fintype.sum_option]
    have h0 : (∑ y₁ : Fin (swapDimD + 1), KPsi (some ks) (equivI1.symm (some i)) y₁ *
        Y y₁ (equivD1.symm none)) *
        star (KPsi (some ks) (equivI1.symm (some j)) (equivD1.symm none)) = 0 := by
      simp [KPsi, Equiv.apply_symm_apply]
    rw [h0, zero_add]
    have hb : ∀ b : DIdx,
        (∑ y₁ : Fin (swapDimD + 1), KPsi (some ks) (equivI1.symm (some i)) y₁ *
            Y y₁ (equivD1.symm (some b))) *
          star (KPsi (some ks) (equivI1.symm (some j)) (equivD1.symm (some b))) =
        ((Q : ℝ)⁻¹ : ℂ) * ∑ a : DIdx,
          (star (KOp ks a i) * KOp ks b j) * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
      intro b
      rw [← Equiv.sum_comp equivD1.symm
        (fun y₁ => KPsi (some ks) (equivI1.symm (some i)) y₁ *
            Y y₁ (equivD1.symm (some b)))]
      rw [Fintype.sum_option]
      simp only [KPsi, Matrix.of_apply, Equiv.apply_symm_apply, zero_mul, zero_add,
        star_mul, Complex.star_def, map_inv₀, Complex.conj_ofReal, Complex.conj_conj]
      rw [Finset.sum_mul, Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      calc
        ((Real.sqrt (Q : ℝ))⁻¹ : ℂ) * (starRingEnd ℂ) (KOp ks a i) *
            Y (equivD1.symm (some a)) (equivD1.symm (some b)) *
            (KOp ks b j * ((Real.sqrt (Q : ℝ))⁻¹ : ℂ))
            = (((Real.sqrt (Q : ℝ))⁻¹ : ℂ) * ((Real.sqrt (Q : ℝ))⁻¹ : ℂ)) *
                ((starRingEnd ℂ) (KOp ks a i) * KOp ks b j *
                  Y (equivD1.symm (some a)) (equivD1.symm (some b))) := by ring
        _ = ((Q : ℝ)⁻¹ : ℂ) * ((starRingEnd ℂ) (KOp ks a i) * KOp ks b j *
                  Y (equivD1.symm (some a)) (equivD1.symm (some b))) := by rw [hsqrt]
    simp_rw [hb, ← Finset.mul_sum]
    congr 1
    exact Finset.sum_comm
  simp_rw [hks, ← Finset.mul_sum]
  congr 1
  calc
    ∑ ks : KIdx × DIdx, ∑ a : DIdx, ∑ b : DIdx,
        (star (KOp ks a i) * KOp ks b j) * Y (equivD1.symm (some a)) (equivD1.symm (some b))
        = ∑ a : DIdx, ∑ b : DIdx, ∑ ks : KIdx × DIdx,
            (star (KOp ks a i) * KOp ks b j) * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
          rw [Finset.sum_comm]
          exact Finset.sum_congr rfl fun a _ => Finset.sum_comm
    _ = ∑ a : DIdx, ∑ b : DIdx,
          HMat i j a b * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
          rw [← Finset.sum_mul, sum_KOp_star_mul_entry]

lemma chPsi_entry_none_none (Y : Mat (Fin (swapDimD + 1))) :
    chPsi Y (equivI1.symm none) (equivI1.symm none) =
      Y (equivD1.symm none) (equivD1.symm none) := by
  simp only [chPsi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_option,
    Matrix.add_apply, Matrix.sum_apply]
  have hsome : ∑ ks : KIdx × DIdx, (KPsi (some ks) * Y * (KPsi (some ks))ᴴ)
      (equivI1.symm none) (equivI1.symm none) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, KPsi, Equiv.apply_symm_apply]
  rw [hsome, add_zero]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply]
  rw [← Equiv.sum_comp equivD1.symm
    (fun y₂ => (∑ y₁ : Fin (swapDimD + 1), KPsi none (equivI1.symm none) y₁ *
        Y y₁ y₂) * star (KPsi none (equivI1.symm none) y₂))]
  rw [Fintype.sum_option]
  have hrest : ∑ b : DIdx, (∑ y₁ : Fin (swapDimD + 1), KPsi none (equivI1.symm none) y₁ *
      Y y₁ (equivD1.symm (some b))) *
      star (KPsi none (equivI1.symm none) (equivD1.symm (some b))) = 0 := by
    refine Finset.sum_eq_zero fun b _ => ?_
    simp [KPsi, Equiv.apply_symm_apply]
  rw [hrest, add_zero]
  rw [← Equiv.sum_comp equivD1.symm
    (fun y₁ => KPsi none (equivI1.symm none) y₁ *
        Y y₁ (equivD1.symm none))]
  rw [Fintype.sum_option]
  simp [KPsi, Equiv.apply_symm_apply]

lemma chPsi_entry_some_none (Y : Mat (Fin (swapDimD + 1))) (i : IIdx) :
    chPsi Y (equivI1.symm (some i)) (equivI1.symm none) = 0 := by
  simp only [chPsi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_option,
    Matrix.add_apply, Matrix.sum_apply]
  have h1 : (KPsi none * Y * (KPsi none)ᴴ) (equivI1.symm (some i)) (equivI1.symm none) = 0 := by
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPsi, Equiv.apply_symm_apply]
  have h2 : ∑ ks : KIdx × DIdx, (KPsi (some ks) * Y * (KPsi (some ks))ᴴ)
      (equivI1.symm (some i)) (equivI1.symm none) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPsi, Equiv.apply_symm_apply]
  rw [h1, h2, add_zero]

lemma chPsi_entry_none_some (Y : Mat (Fin (swapDimD + 1))) (j : IIdx) :
    chPsi Y (equivI1.symm none) (equivI1.symm (some j)) = 0 := by
  simp only [chPsi, krausMap, LinearMap.coe_mk, AddHom.coe_mk, Fintype.sum_option,
    Matrix.add_apply, Matrix.sum_apply]
  have h1 : (KPsi none * Y * (KPsi none)ᴴ) (equivI1.symm none) (equivI1.symm (some j)) = 0 := by
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPsi, Equiv.apply_symm_apply]
  have h2 : ∑ ks : KIdx × DIdx, (KPsi (some ks) * Y * (KPsi (some ks))ᴴ)
      (equivI1.symm none) (equivI1.symm (some j)) = 0 := by
    refine Finset.sum_eq_zero fun ks _ => ?_
    simp [Matrix.mul_apply, Matrix.conjTranspose_apply, KPsi, Equiv.apply_symm_apply]
  rw [h1, h2, add_zero]

lemma chPsi_isTP : IsTracePreserving chPsi := by
  intro Y
  simp only [Matrix.trace, Matrix.diag]
  rw [← Equiv.sum_comp equivI1.symm (fun x => chPsi Y x x)]
  rw [Fintype.sum_option, chPsi_entry_none_none]
  simp_rw [chPsi_entry_some_some]
  rw [← Equiv.sum_comp equivD1.symm (fun x => Y x x)]
  rw [Fintype.sum_option]
  congr 1
  rw [← Finset.mul_sum]
  have hsum : (∑ i : IIdx, ∑ a : DIdx, ∑ b : DIdx,
      HMat i i a b * Y (equivD1.symm (some a)) (equivD1.symm (some b))) =
      (Q : ℂ) * ∑ a : DIdx, Y (equivD1.symm (some a)) (equivD1.symm (some a)) := by
    calc
      ∑ i : IIdx, ∑ a : DIdx, ∑ b : DIdx,
          HMat i i a b * Y (equivD1.symm (some a)) (equivD1.symm (some b))
          = ∑ a : DIdx, ∑ b : DIdx,
              (∑ i : IIdx, HMat i i a b) * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun a _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun b _ => (Finset.sum_mul _ _ _).symm
      _ = ∑ a : DIdx, ∑ b : DIdx,
            (if a = b then (Q : ℂ) else 0) * Y (equivD1.symm (some a)) (equivD1.symm (some b)) := by
            refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
            congr 1
            have hP : ∑ i : IIdx, HMat i i a b = (((∑ i : IIdx, PMat i) a b : ℝ) : ℂ) := by
              simp [HMat, HMatR_diag, Matrix.sum_apply]
            rw [hP, PMat_sum_all]
            simp only [Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
            split_ifs <;> simp
      _ = (Q : ℂ) * ∑ a : DIdx, Y (equivD1.symm (some a)) (equivD1.symm (some a)) := by
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun a _ => by simp
  rw [hsum]
  have hQne : (Q : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt Q_pos)
  push_cast
  field_simp [hQne]

lemma chPsi_transpose_comp : (transposeLinearMap (swapDimI + 1)).comp chPsi = chPsi := by
  refine LinearMap.ext fun Y => Matrix.ext fun x₁ x₂ => ?_
  change (chPsi Y) x₂ x₁ = (chPsi Y) x₁ x₂
  have hx1 : x₁ = equivI1.symm (equivI1 x₁) := (Equiv.symm_apply_apply equivI1 x₁).symm
  have hx2 : x₂ = equivI1.symm (equivI1 x₂) := (Equiv.symm_apply_apply equivI1 x₂).symm
  rw [hx1, hx2]
  cases equivI1 x₁ with
  | none =>
    cases equivI1 x₂ with
    | none => rfl
    | some j => rw [chPsi_entry_some_none, chPsi_entry_none_some]
  | some i =>
    cases equivI1 x₂ with
    | none => rw [chPsi_entry_none_some, chPsi_entry_some_none]
    | some j =>
      rw [chPsi_entry_some_some, chPsi_entry_some_some]
      congr 1
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
      rw [HMat_symm_idx j i]

lemma chPsi_isPPT : IsPPTChannel chPsi := by
  refine ⟨⟨krausMap_isCP KPsi, chPsi_isTP⟩, ?_⟩
  rw [chPsi_transpose_comp]
  exact krausMap_isCP KPsi

lemma chPsi_chPhi_corner (X : Mat (Fin swapDimI)) (a b : IIdx) :
    (chPsi.comp chPhi) X (equivI1.symm (some a)) (equivI1.symm (some b)) =
      (((cSc / (Q : ℝ)) : ℝ) : ℂ) * ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * CMat (equivI i, a) (equivI j, b) := by
  simp only [LinearMap.comp_apply, chPsi_entry_some_some, chPhi_entry_some_some]
  have h1 :
      ((Q : ℝ)⁻¹ : ℂ) * ∑ x : DIdx, ∑ y : DIdx,
        HMat a b x y * ((cSc : ℂ) * ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          X i j * HMat (equivI i) (equivI j) x y) =
      (((cSc / (Q : ℝ)) : ℝ) : ℂ) * ∑ x : DIdx, ∑ y : DIdx,
        ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
          X i j * (HMat (equivI i) (equivI j) x y * HMat a b y x) := by
    have hsc : (((cSc / (Q : ℝ)) : ℝ) : ℂ) = ((Q : ℝ)⁻¹ : ℂ) * (cSc : ℂ) := by
      push_cast; ring
    rw [hsc, mul_assoc]
    congr 1
    simp_rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ =>
      Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    have hsym := congrFun (congrFun (HMat_transpose a b) x) y
    simp only [Matrix.transpose_apply] at hsym
    rw [← hsym]
    ring
  rw [h1]
  congr 1
  calc
    ∑ x : DIdx, ∑ y : DIdx, ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
        X i j * (HMat (equivI i) (equivI j) x y * HMat a b y x)
        = ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, ∑ x : DIdx, ∑ y : DIdx,
            X i j * (HMat (equivI i) (equivI j) x y * HMat a b y x) := by
          have hswap1 : ∀ x : DIdx,
              (∑ y : DIdx, ∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
                X i j * (HMat (equivI i) (equivI j) x y * HMat a b y x)) =
              ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, ∑ y : DIdx,
                X i j * (HMat (equivI i) (equivI j) x y * HMat a b y x) := fun x => by
            rw [Finset.sum_comm]
            exact Finset.sum_congr rfl fun i _ => Finset.sum_comm
          simp_rw [hswap1]
          rw [Finset.sum_comm]
          exact Finset.sum_congr rfl fun i _ => Finset.sum_comm
    _ = ∑ i : Fin swapDimI, ∑ j : Fin swapDimI, X i j * CMat (equivI i, a) (equivI j, b) := by
          refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
          simp_rw [← Finset.mul_sum]
          rfl

def rhoME : Mat (Fin swapDimI × Fin swapDimI) :=
  Matrix.of fun x y => if x.1 = x.2 ∧ y.1 = y.2 then ((swapDimI : ℝ)⁻¹ : ℂ) else 0

lemma swapDimI_pos : 0 < swapDimI := by linarith [two_le_swapDimI]

lemma rhoME_isDensity : IsDensityMatrix rhoME := by
  have hH : rhoMEᴴ = rhoME := by
    ext x y
    simp only [Matrix.conjTranspose_apply, rhoME, Matrix.of_apply]
    by_cases h : x.1 = x.2 ∧ y.1 = y.2
    · have h' : y.1 = y.2 ∧ x.1 = x.2 := ⟨h.2, h.1⟩
      simp [h, h']
    · have h' : ¬ (y.1 = y.2 ∧ x.1 = x.2) := fun h2 => h ⟨h2.2, h2.1⟩
      simp [h, h']
  have hsq : rhoME * rhoME = rhoME := by
    ext x y
    simp only [Matrix.mul_apply, rhoME, Matrix.of_apply, Fintype.sum_prod_type]
    by_cases hx : x.1 = x.2
    · by_cases hy : y.1 = y.2
      · simp only [hx, hy, true_and, and_self, ↓reduceIte]
        have hsum : ∑ a : Fin swapDimI, ∑ b : Fin swapDimI,
            (if a = b then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) *
              (if a = b then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) =
            ((swapDimI : ℝ)⁻¹ : ℂ) := by
          have hinner : ∀ a : Fin swapDimI,
              ∑ b : Fin swapDimI,
                (if a = b then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) *
                  (if a = b then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) =
              ((swapDimI : ℝ)⁻¹ : ℂ) * ((swapDimI : ℝ)⁻¹ : ℂ) := fun a => by simp
          simp_rw [hinner]
          simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
          have hIne : (swapDimI : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimI_pos)
          push_cast
          field_simp [hIne]
        simpa using hsum
      · simp [hy]
    · simp [hx]
  refine ⟨?_, ?_⟩
  · have h : rhoME = rhoMEᴴ * rhoME := by rw [hH, hsq]
    rw [h]
    exact Matrix.posSemidef_conjTranspose_mul_self rhoME
  · simp only [Matrix.trace, Matrix.diag, rhoME, Matrix.of_apply, Fintype.sum_prod_type, and_self]
    have hinner : ∀ a : Fin swapDimI,
        ∑ b : Fin swapDimI, (if a = b then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) =
          ((swapDimI : ℝ)⁻¹ : ℂ) := fun a => by simp
    simp_rw [hinner]
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    have hIne : (swapDimI : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt swapDimI_pos)
    push_cast
    field_simp [hIne]

theorem not_ppt_squared_channels : ¬ PPTSquaredChannelConjecture := by
  intro hconj
  have hEB := hconj swapDimI (swapDimD + 1) (swapDimI + 1)
    two_le_swapDimI (by linarith [two_le_swapDimD]) (by linarith [two_le_swapDimI])
    chPhi chPsi chPhi_isPPT chPsi_isPPT
  have hsep := hEB.2 swapDimI (by linarith [two_le_swapDimI]) rhoME rhoME_isDensity
  obtain ⟨-, r, p_wt, σ, τ, hp, -, hσ, hτ, hdeq⟩ := hsep
  let α : ℝ := cSc / ((swapDimI : ℝ) * (Q : ℝ))
  have hα : 0 < α := by
    unfold α
    have hI : (0 : ℝ) < (swapDimI : ℝ) := Nat.cast_pos.mpr swapDimI_pos
    have hQ : (0 : ℝ) < (Q : ℝ) := Nat.cast_pos.mpr Q_pos
    have hc := cSc_pos
    positivity
  let emb : IIdx → Fin (swapDimI + 1) := fun a => equivI1.symm (some a)
  apply CMat_not_separable_cone hα p_wt
    (fun l => (σ l).submatrix equivI.symm equivI.symm)
    (fun l => (τ l).submatrix emb emb)
    hp
    (fun l => (hσ l).1.submatrix equivI.symm)
    (fun l => (hτ l).1.submatrix emb)
  ext x y
  rcases x with ⟨x₁, x₂⟩
  rcases y with ⟨y₁, y₂⟩
  have h1 := congrFun (congrFun hdeq (equivI.symm x₁, emb x₂)) (equivI.symm y₁, emb y₂)
  simp only [Matrix.smul_apply, Matrix.sum_apply, Matrix.kronecker_apply, Matrix.submatrix_apply,
    smul_eq_mul] at h1 ⊢
  rw [← h1]
  simp only [amplify, Matrix.of_apply, emb, chPsi_chPhi_corner]
  have hslice : (∑ i : Fin swapDimI, ∑ j : Fin swapDimI,
      rhoME (equivI.symm x₁, i) (equivI.symm y₁, j) * CMat (equivI i, x₂) (equivI j, y₂)) =
      ((swapDimI : ℝ)⁻¹ : ℂ) * CMat (x₁, x₂) (y₁, y₂) := by
    simp only [rhoME, Matrix.of_apply]
    have hinner : ∀ i : Fin swapDimI,
        (∑ j : Fin swapDimI,
          (if equivI.symm x₁ = i ∧ equivI.symm y₁ = j then ((swapDimI : ℝ)⁻¹ : ℂ) else 0) *
            CMat (equivI i, x₂) (equivI j, y₂)) =
        if equivI.symm x₁ = i then
          ((swapDimI : ℝ)⁻¹ : ℂ) * CMat (equivI i, x₂) (y₁, y₂)
        else 0 := fun i => by
      by_cases hi : equivI.symm x₁ = i
      · simp [hi, Equiv.apply_symm_apply]
      · simp [hi]
    simp_rw [hinner]
    simp [Equiv.apply_symm_apply]
  rw [hslice]
  unfold α
  push_cast
  ring

end PPTSquaredDisproof

/-- Disproof of the PPT-squared conjecture for finite-dimensional quantum channels: composing two
PPT quantum channels does not always yield an entanglement-breaking channel. -/
theorem ppt_squared_channels_disproved : ¬ PPTSquaredChannelConjecture :=
  PPTSquaredDisproof.not_ppt_squared_channels

/-- Disproof of the entanglement-swapping PPT-squared conjecture: a joint measurement of positive
probability on the middle systems of two independently prepared PPT states does not always leave a
separable conditional state on the outer systems. -/
theorem ppt_swapping_disproved : ¬ PPTSwappingConjecture := PPTSquaredDisproof.not_ppt_swapping

end
