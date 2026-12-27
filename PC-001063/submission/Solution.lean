import Mathlib

open Filter
open scoped BigOperators ENNReal Topology

namespace QuantumMassProduction

noncomputable section

abbrev BitString (n : ℕ) := Fin n → Bool
abbrev QubitMatrix (n : ℕ) := Matrix (BitString n) (BitString n) ℂ

/-- The gates used on a system of `n` wires. The CNOT control and target are distinct. -/
inductive Gate (n : ℕ) where
  | single (wire : Fin n) (U : Matrix.unitaryGroup Bool ℂ)
  | cnot (control target : Fin n) (distinct : control ≠ target)

/-- Rows index output bit strings and columns index input bit strings. -/
def gateMatrix {n : ℕ} (gate : Gate n) : QubitMatrix n := by
  classical
  exact match gate with
  | .single wire U => fun output input =>
      if ∀ j : Fin n, j ≠ wire → output j = input j then
        (U : Matrix Bool Bool ℂ) (output wire) (input wire)
      else 0
  | .cnot control target _ => fun output input =>
      if ∀ j : Fin n, output j = (if j = target then Bool.xor (input j) (input control)
        else input j) then 1 else 0

/-- The head of the list acts first. -/
def circuitMatrix {n : ℕ} : List (Gate n) → QubitMatrix n
  | [] => 1
  | gate :: rest => circuitMatrix rest * gateMatrix gate

def cnotCount {n : ℕ} : List (Gate n) → ℕ
  | [] => 0
  | .single _ _ :: rest => cnotCount rest
  | .cnot _ _ _ :: rest => cnotCount rest + 1

/-- Entries of `U` tensored with itself `r` times in register order. -/
def parallelPower {n : ℕ} (U : QubitMatrix n) (r : ℕ) : QubitMatrix (r * n) :=
  fun output input => ∏ k : Fin r,
    U (fun j => output (finProdFinEquiv (k, j))) (fun j => input (finProdFinEquiv (k, j)))

/-- A single global phase works on all inputs, and every ancillary output is reset to zero. -/
def cleanImplements {n a : ℕ} (circuit : List (Gate (n + a))) (V : QubitMatrix n) : Prop := by
  classical
  exact ∃ phase : ℂ, ‖phase‖ = 1 ∧
    ∀ (input : BitString n) (output : BitString (n + a)),
      circuitMatrix circuit output (Fin.addCases input (fun _ => false)) =
        if ∀ j : Fin a, output (Fin.natAdd n j) = false then
          phase * V (fun j => output (Fin.castAdd a j)) input
        else 0

/-- The minimum gate count over all exact implementations with clean ancillary wires.
    The infimum of an empty set is infinity. -/
def cnotCost {n : ℕ} (V : QubitMatrix n) : ℝ≥0∞ :=
  sInf {cost | ∃ (a : ℕ) (circuit : List (Gate (n + a))),
    cleanImplements circuit V ∧ cost = (cnotCount circuit : ℝ≥0∞)}

end

end QuantumMassProduction

/-! ==========================================================================
    Module: PC1063.Defs
    ========================================================================== -/

section Bundle_Defs

open Filter
open scoped BigOperators ENNReal Topology Matrix.Norms.L2Operator

namespace QuantumMassProduction

noncomputable section

/-! ### Shared BitString & binary encoding helpers -/

/-- Split a `(a + b)`-bit string into its first `a` bits and last `b` bits. -/
def bitSplit {a b : ℕ} (x : BitString (a + b)) : BitString a × BitString b :=
  (fun i => x (Fin.castAdd b i), fun j => x (Fin.natAdd a j))

/-- Join an `a`-bit string and a `b`-bit string into an `(a + b)`-bit string. -/
def bitJoin {a b : ℕ} (x : BitString a) (y : BitString b) : BitString (a + b) :=
  Fin.addCases x y

@[simp]
lemma bitSplit_bitJoin {a b : ℕ} (x : BitString a) (y : BitString b) :
    bitSplit (bitJoin x y) = (x, y) := by
  ext i <;> simp [bitSplit, bitJoin]

@[simp]
lemma bitJoin_bitSplit {a b : ℕ} (z : BitString (a + b)) :
    bitJoin (bitSplit z).1 (bitSplit z).2 = z := by
  ext i
  refine Fin.addCases (fun j => ?_) (fun j => ?_) i <;> simp [bitSplit, bitJoin]

lemma bitJoin_injective {a b : ℕ} :
    Function.Injective (fun p : BitString a × BitString b => bitJoin p.1 p.2) := by
  intro p q h
  have := congrArg bitSplit h
  simpa using this

/-- Equivalence `BitString (a + b) ≃ BitString a × BitString b`. -/
def bitSplitEquiv (a b : ℕ) : BitString (a + b) ≃ BitString a × BitString b where
  toFun := bitSplit
  invFun p := bitJoin p.1 p.2
  left_inv := bitJoin_bitSplit
  right_inv p := bitSplit_bitJoin p.1 p.2

/-- Little-endian natural number value of an `n`-bit string. -/
def bitStringToNat {n : ℕ} (x : BitString n) : ℕ :=
  ∑ j : Fin n, if x j then 2 ^ (j : ℕ) else 0

/-- Little-endian `n`-bit encoding of a natural number `k`. -/
def natToBitString (n : ℕ) (k : ℕ) : BitString n :=
  fun j => k.testBit (j : ℕ)

lemma bitStringToNat_lt {n : ℕ} (x : BitString n) : bitStringToNat x < 2 ^ n := by
  induction n with
  | zero => simp [bitStringToNat]
  | succ n ih =>
    rw [bitStringToNat, Fin.sum_univ_castSucc]
    have hlo : (∑ i : Fin n, if x i.castSucc then 2 ^ (i : ℕ) else 0) < 2 ^ n :=
      ih (fun i => x i.castSucc)
    simp only [Fin.val_castSucc, Fin.val_last]
    cases x (Fin.last n) <;> simp <;> omega

lemma bitStringToNat_natToBitString {n : ℕ} {k : ℕ} (hk : k < 2 ^ n) :
    bitStringToNat (natToBitString n k) = k := by
  induction n generalizing k with
  | zero =>
    simp only [pow_zero, Nat.lt_one_iff] at hk
    simp [bitStringToNat, hk]
  | succ n ih =>
    rw [bitStringToNat, Fin.sum_univ_succ]
    simp only [natToBitString, Fin.val_zero, pow_zero, Fin.val_succ, Nat.testBit_succ]
    have hdiv : k / 2 < 2 ^ n := by omega
    have hih := ih hdiv
    have hsum : (∑ x : Fin n, if (k / 2).testBit (x : ℕ) then 2 ^ ((x : ℕ) + 1) else 0) =
        2 * bitStringToNat (natToBitString n (k / 2)) := by
      rw [bitStringToNat, Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      simp only [natToBitString]
      by_cases h : (k / 2).testBit (j : ℕ) <;> simp [h, pow_succ, mul_comm]
    rw [hsum, hih]
    have hmod : (if k.testBit 0 then 1 else 0) = k % 2 := by
      rw [Nat.testBit_zero]
      rcases Nat.mod_two_eq_zero_or_one k with h | h <;> simp [h]
    rw [hmod]
    omega

lemma natToBitString_bitStringToNat {n : ℕ} (x : BitString n) :
    natToBitString n (bitStringToNat x) = x := by
  induction n with
  | zero => ext j; exact Fin.elim0 j
  | succ n ih =>
    have hval : bitStringToNat x = (if x 0 then 1 else 0) + 2 * bitStringToNat (fun j : Fin n => x j.succ) := by
      rw [bitStringToNat, Fin.sum_univ_succ]
      simp only [Fin.val_zero, pow_zero, Fin.val_succ]
      congr 1
      rw [bitStringToNat, Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      cases x j.succ <;> simp [pow_succ, mul_comm]
    ext j
    refine Fin.cases ?_ (fun i => ?_) j
    · simp only [natToBitString, Fin.val_zero, Nat.testBit_zero, hval]
      cases x 0 <;> simp
    · simp only [natToBitString, Fin.val_succ, Nat.testBit_succ, hval]
      have hdiv : ((if x 0 then 1 else 0) + 2 * bitStringToNat (fun j : Fin n => x j.succ)) / 2 =
          bitStringToNat (fun j : Fin n => x j.succ) := by
        cases x 0
        · simp
        · simp; omega
      rw [hdiv]
      exact congrFun (ih (fun j => x j.succ)) i

/-- Equivalence between `BitString n` and `Fin (2 ^ n)` via little-endian binary encoding. -/
def bitStringEquivFin (n : ℕ) : BitString n ≃ Fin (2 ^ n) where
  toFun x := ⟨bitStringToNat x, bitStringToNat_lt x⟩
  invFun k := natToBitString n k.val
  left_inv := natToBitString_bitStringToNat
  right_inv k := Fin.ext (bitStringToNat_natToBitString k.isLt)

lemma natToBitString_inj {n d : ℕ} (hd : d ≤ 2 ^ n) :
    Function.Injective (fun i : Fin d => natToBitString n i.val) := by
  intro i j hij
  have hi : i.val < 2 ^ n := lt_of_lt_of_le i.isLt hd
  have hj : j.val < 2 ^ n := lt_of_lt_of_le j.isLt hd
  have := congrArg bitStringToNat hij
  rw [bitStringToNat_natToBitString hi, bitStringToNat_natToBitString hj] at this
  exact Fin.ext this

/-! ### Programmable Slots -/

/-- A slot table maps every control configuration (ignoring the target bit) to a `2 × 2` unitary. -/
abbrev SlotTable (w : ℕ) := BitString w → Matrix.unitaryGroup Bool ℂ

/-- A programmable slot on `w` wires: a target wire and its unitary table. -/
abbrev Slot (w : ℕ) := Fin w × SlotTable w

/-- A slot skeleton on `w` wires is just an ordered list of target wires. -/
abbrev SlotSkeleton (w : ℕ) := List (Fin w)

/-- A filling of a skeleton assigns a slot table to each position in the skeleton. -/
abbrev Filling {w : ℕ} (skel : SlotSkeleton w) := Fin skel.length → SlotTable w

/-- Instantiate a skeleton with a filling to obtain a concrete list of slots. -/
def fillSkeleton {w : ℕ} (skel : SlotSkeleton w) (F : Filling skel) : List (Slot w) :=
  List.ofFn fun i : Fin skel.length => (skel.get i, F i)

/-- Matrix of a single programmable slot. Reads `s.2` at `Function.update input s.1 false`,
    so the table value is automatically independent of the target bit. -/
def slotMatrix {w : ℕ} (s : Slot w) : QubitMatrix w := by
  classical
  exact fun output input =>
    if ∀ j : Fin w, j ≠ s.1 → output j = input j then
      (s.2 (Function.update input s.1 false) : Matrix Bool Bool ℂ) (output s.1) (input s.1)
    else 0

/-- Matrix of a list of programmable slots (head acts first, matching `circuitMatrix`). -/
def slotCircuitMatrix {w : ℕ} : List (Slot w) → QubitMatrix w
  | [] => 1
  | s :: rest => slotCircuitMatrix rest * slotMatrix s

/-- The skeleton (list of target wires) of a slot circuit. -/
def slotSkeleton {w : ℕ} (c : List (Slot w)) : SlotSkeleton w :=
  c.map Prod.fst

/-- Exact clean implementation of an `n`-qubit matrix `V` by a slot circuit on `n + a` wires
    with global phase `1`. -/
def cleanImplementsSlot {n a : ℕ} (c : List (Slot (n + a))) (V : QubitMatrix n) : Prop :=
  ∀ (input : BitString n) (output : BitString (n + a)),
    slotCircuitMatrix c output (bitJoin input (fun _ => false)) =
      if ∀ j : Fin a, output (Fin.natAdd n j) = false then
        V (fun j => output (Fin.castAdd a j)) input
      else 0

/-- Zero-workspace compression `J^* A J` of a matrix on `n + a` wires to `n` wires. -/
def zeroCompression {n a : ℕ} (A : QubitMatrix (n + a)) : QubitMatrix n :=
  fun out inp => A (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false))

/-- Isometry `ι : ℂ^(BitString t × Fin d) → ℂ^(BitString (t + n + w))` appending `w` zero qubits
    and encoding `i : Fin d` into the middle `n` qubits via `natToBitString n i.val`. -/
def embedTask {t n w d : ℕ} (_hd : d ≤ 2 ^ n) :
    Matrix (BitString (t + n + w)) (BitString t × Fin d) ℂ := by
  classical
  exact fun out p =>
    if out = bitJoin (bitJoin p.1 (natToBitString n p.2.val)) (fun _ => false) then 1 else 0

/-- Controlled block-diagonal matrix `∑ λ |λ⟩⟨λ| ⊗ U_λ` on `BitString t × Fin d`. -/
def controlledMatrix {t d : ℕ} (U : BitString t → Matrix (Fin d) (Fin d) ℂ) :
    Matrix (BitString t × Fin d) (BitString t × Fin d) ℂ := by
  classical
  exact fun p q => if p.1 = q.1 then U p.1 p.2 q.2 else 0

end

end QuantumMassProduction

end Bundle_Defs

/-! ==========================================================================
    Module: PC1063.SlotLib
    ========================================================================== -/

section Bundle_SlotLib

open Filter
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator

namespace QuantumMassProduction

noncomputable section

/-! ### Basic `slotMatrix` and `slotCircuitMatrix` algebra -/

@[simp]
lemma slotCircuitMatrix_nil {w : ℕ} : slotCircuitMatrix ([] : List (Slot w)) = 1 := rfl

@[simp]
lemma slotCircuitMatrix_cons {w : ℕ} (s : Slot w) (rest : List (Slot w)) :
    slotCircuitMatrix (s :: rest) = slotCircuitMatrix rest * slotMatrix s := rfl

lemma slotCircuitMatrix_append {w : ℕ} (c1 c2 : List (Slot w)) :
    slotCircuitMatrix (c1 ++ c2) = slotCircuitMatrix c2 * slotCircuitMatrix c1 := by
  induction c1 with
  | nil => simp
  | cons s rest ih => simp [ih, Matrix.mul_assoc]

@[simp]
lemma slotSkeleton_fillSkeleton {w : ℕ} (skel : SlotSkeleton w) (F : Filling skel) :
    slotSkeleton (fillSkeleton skel F) = skel := by
  unfold slotSkeleton fillSkeleton
  rw [List.map_ofFn]
  apply List.ext_getElem
  · simp
  · intro i h1 h2
    simp

@[simp]
lemma length_fillSkeleton {w : ℕ} (skel : SlotSkeleton w) (F : Filling skel) :
    (fillSkeleton skel F).length = skel.length := by
  simp [fillSkeleton]

/-- Extract the filling of a slot circuit relative to its own skeleton. -/
def fillingOfSlotCircuit {w : ℕ} (c : List (Slot w)) : Filling (slotSkeleton c) :=
  fun i => (c.get (i.cast (by simp [slotSkeleton]))).2

lemma fillSkeleton_fillingOfSlotCircuit {w : ℕ} (c : List (Slot w)) :
    fillSkeleton (slotSkeleton c) (fillingOfSlotCircuit c) = c := by
  apply List.ext_getElem
  · simp [fillSkeleton, slotSkeleton]
  · intro i h1 h2
    simp only [fillSkeleton, fillingOfSlotCircuit, slotSkeleton, List.getElem_ofFn,
      List.get_eq_getElem, List.getElem_map, Fin.val_cast]
    exact Prod.mk.eta

lemma slotMatrix_mul_apply {w : ℕ} (s : Slot w) (A : QubitMatrix w)
    (out inp : BitString w) :
    (slotMatrix s * A) out inp =
      ∑ b : Bool,
        (s.2 (Function.update out s.1 false) : Matrix Bool Bool ℂ) (out s.1) b *
        A (Function.update out s.1 b) inp := by
  classical
  rw [Matrix.mul_apply]
  have hsum : ∀ x : BitString w,
      slotMatrix s out x * A x inp =
        if x = Function.update out s.1 (x s.1) then
          (s.2 (Function.update out s.1 false) : Matrix Bool Bool ℂ) (out s.1) (x s.1) * A x inp
        else 0 := by
    intro x
    unfold slotMatrix
    by_cases h : ∀ j : Fin w, j ≠ s.1 → out j = x j
    · have hx : x = Function.update out s.1 (x s.1) := by
        ext j; by_cases hj : j = s.1
        · subst hj; simp
        · simp [Function.update, hj, h j hj]
      have hupd : Function.update x s.1 false = Function.update out s.1 false := by
        ext j; by_cases hj : j = s.1
        · subst hj; simp
        · simp [Function.update, hj, h j hj]
      rw [if_pos h, if_pos hx, hupd]
    · have hne : x ≠ Function.update out s.1 (x s.1) := by
        intro hx; apply h; intro j hj
        have := congrFun hx j; simp [Function.update, hj] at this; exact this.symm
      rw [if_neg h, if_neg hne, zero_mul]
  simp_rw [hsum]
  rw [← Finset.sum_subset (s₁ := {Function.update out s.1 false, Function.update out s.1 true})
    (Finset.subset_univ _)]
  · have hne : Function.update out s.1 false ≠ Function.update out s.1 true := by
      intro h; have := congrFun h s.1; simp at this
    rw [Finset.sum_pair hne, Fintype.sum_bool, add_comm]
    simp only [Function.update_self, Function.update_idem, ↓reduceIte]
  · intro x _ hx
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hx
    split_ifs with h
    · exfalso
      cases hb : x s.1
      · exact hx.1 (by simpa [hb] using h)
      · exact hx.2 (by simpa [hb] using h)
    · rfl

lemma mul_slotMatrix_apply {w : ℕ} (A : QubitMatrix w) (s : Slot w)
    (out inp : BitString w) :
    (A * slotMatrix s) out inp =
      ∑ b : Bool,
        A out (Function.update inp s.1 b) *
        (s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ) b (inp s.1) := by
  classical
  rw [Matrix.mul_apply]
  have hsum : ∀ x : BitString w,
      A out x * slotMatrix s x inp =
        if x = Function.update inp s.1 (x s.1) then
          A out x * (s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ) (x s.1) (inp s.1)
        else 0 := by
    intro x
    unfold slotMatrix
    by_cases h : ∀ j : Fin w, j ≠ s.1 → x j = inp j
    · have hx : x = Function.update inp s.1 (x s.1) := by
        ext j; by_cases hj : j = s.1
        · subst hj; simp
        · simp [Function.update, hj, h j hj]
      rw [if_pos h, if_pos hx]
    · have hne : x ≠ Function.update inp s.1 (x s.1) := by
        intro hx; apply h; intro j hj
        have := congrFun hx j; simp [Function.update, hj] at this; exact this
      rw [if_neg h, if_neg hne, mul_zero]
  simp_rw [hsum]
  rw [← Finset.sum_subset (s₁ := {Function.update inp s.1 false, Function.update inp s.1 true})
    (Finset.subset_univ _)]
  · have hne : Function.update inp s.1 false ≠ Function.update inp s.1 true := by
      intro h; have := congrFun h s.1; simp at this
    rw [Finset.sum_pair hne, Fintype.sum_bool, add_comm]
    simp only [Function.update_self, Function.update_idem, ↓reduceIte]
  · intro x _ hx
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hx
    split_ifs with h
    · exfalso
      cases hb : x s.1
      · exact hx.1 (by simpa [hb] using h)
      · exact hx.2 (by simpa [hb] using h)
    · rfl

/-- Adjoint of a single slot. -/
def adjointSlot {w : ℕ} (s : Slot w) : Slot w :=
  (s.1, fun x => star (s.2 x))

/-- Adjoint of a slot circuit. -/
def adjointSlotCircuit {w : ℕ} (c : List (Slot w)) : List (Slot w) :=
  (c.map adjointSlot).reverse

lemma bitJoin_eq_iff {a b : ℕ} {x1 x2 : BitString a} {y1 y2 : BitString b} :
    bitJoin x1 y1 = bitJoin x2 y2 ↔ x1 = x2 ∧ y1 = y2 := by
  constructor
  · intro h
    have := congrArg bitSplit h
    simpa only [bitSplit_bitJoin, Prod.mk.injEq] using this
  · rintro ⟨rfl, rfl⟩; rfl

lemma slotMatrix_adjoint {w : ℕ} (s : Slot w) :
    slotMatrix (adjointSlot s) = (slotMatrix s)ᴴ := by
  classical
  ext out inp
  dsimp only [slotMatrix, adjointSlot, Matrix.conjTranspose_apply, Matrix.star_apply,
    Unitary.coe_star]
  by_cases h : ∀ j : Fin w, j ≠ s.1 → out j = inp j
  · have h' : ∀ j : Fin w, j ≠ s.1 → inp j = out j := fun j hj => (h j hj).symm
    have hupd : Function.update inp s.1 false = Function.update out s.1 false := by
      ext j; by_cases hj : j = s.1
      · subst hj; simp
      · simp [Function.update, hj, h j hj]
    rw [if_pos h, if_pos h', hupd]
  · have h' : ¬ ∀ j : Fin w, j ≠ s.1 → inp j = out j := fun h' => h (fun j hj => (h' j hj).symm)
    rw [if_neg h, if_neg h', star_zero]

lemma slotCircuitMatrix_adjoint {w : ℕ} (c : List (Slot w)) :
    slotCircuitMatrix (adjointSlotCircuit c) = (slotCircuitMatrix c)ᴴ := by
  induction c with
  | nil => simp [adjointSlotCircuit]
  | cons s rest ih =>
    simp only [adjointSlotCircuit, List.map_cons, List.reverse_cons, slotCircuitMatrix_append,
      slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul, Matrix.conjTranspose_mul]
    rw [← ih, ← slotMatrix_adjoint]
    simp [adjointSlotCircuit]

lemma slotSkeleton_adjoint {w : ℕ} (c : List (Slot w)) :
    slotSkeleton (adjointSlotCircuit c) = (slotSkeleton c).reverse := by
  simp only [slotSkeleton, adjointSlotCircuit, List.map_reverse, List.map_map]
  congr 1

lemma slotMatrix_mem_unitaryGroup {w : ℕ} (s : Slot w) :
    slotMatrix s ∈ Matrix.unitaryGroup (BitString w) ℂ := by
  rw [Matrix.mem_unitaryGroup_iff]
  ext out inp
  rw [Matrix.star_eq_conjTranspose, ← slotMatrix_adjoint, mul_slotMatrix_apply]
  unfold slotMatrix adjointSlot
  by_cases h : ∀ j : Fin w, j ≠ s.1 → out j = inp j
  · have hterm : ∀ b : Bool,
        (if ∀ j : Fin w, j ≠ s.1 → out j = Function.update inp s.1 b j then
          (s.2 (Function.update (Function.update inp s.1 b) s.1 false) : Matrix Bool Bool ℂ) (out s.1) (Function.update inp s.1 b s.1)
        else 0) * ((star (s.2 (Function.update inp s.1 false)) : Matrix.unitaryGroup Bool ℂ) : Matrix Bool Bool ℂ) b (inp s.1) =
        ((s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ) (out s.1) b) *
        ((s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ)ᴴ b (inp s.1)) := by
      intro b
      have hb : ∀ j : Fin w, j ≠ s.1 → out j = Function.update inp s.1 b j := by
        intro j hj; simp [Function.update, hj, h j hj]
      rw [if_pos hb]
      simp [Function.update_idem, Function.update_self]
    simp_rw [hterm]
    have hmul : ∑ b : Bool, (s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ) (out s.1) b *
        (s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ)ᴴ b (inp s.1) =
        ((s.2 (Function.update inp s.1 false) : Matrix Bool Bool ℂ) *
          ((star (s.2 (Function.update inp s.1 false)) : Matrix.unitaryGroup Bool ℂ) : Matrix Bool Bool ℂ))
          (out s.1) (inp s.1) := rfl
    rw [hmul, Unitary.coe_mul_star_self]
    simp only [Matrix.one_apply]
    by_cases hEq : out s.1 = inp s.1
    · have : out = inp := by
        ext j; by_cases hj : j = s.1
        · subst hj; exact hEq
        · exact h j hj
      simp [hEq, this]
    · have : out ≠ inp := fun heq => hEq (congrFun heq s.1)
      simp [hEq, this]
  · have hne : out ≠ inp := fun heq => h (fun j _ => congrFun heq j)
    rw [Matrix.one_apply_ne hne]
    refine Finset.sum_eq_zero fun b _ => ?_
    have hb : ¬ ∀ j : Fin w, j ≠ s.1 → out j = Function.update inp s.1 b j := by
      intro hb; apply h; intro j hj
      simpa [Function.update, hj] using hb j hj
    rw [if_neg hb, zero_mul]

lemma slotCircuitMatrix_mem_unitaryGroup {w : ℕ} (c : List (Slot w)) :
    slotCircuitMatrix c ∈ Matrix.unitaryGroup (BitString w) ℂ := by
  induction c with
  | nil => exact Submonoid.one_mem _
  | cons s rest ih =>
    rw [slotCircuitMatrix_cons]
    exact Submonoid.mul_mem _ ih (slotMatrix_mem_unitaryGroup s)

/-! ### Standard slot constructors: diagonal, single-qubit, CNOT, SWAP -/

/-- Construct a `2 × 2` diagonal unitary matrix from two unit-modulus entries. -/
def diagUnitary2 (d0 d1 : ℂ) (h0 : ‖d0‖ = 1) (h1 : ‖d1‖ = 1) : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.diagonal (fun b => if b then d1 else d0), by
    rw [Matrix.mem_unitaryGroup_iff]
    have hmul : ∀ z : ℂ, ‖z‖ = 1 → z * star z = 1 := by
      intro z hz
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, hz]
      norm_num
    ext i j
    cases i <;> cases j <;>
      simp [Matrix.mul_apply, Fintype.sum_bool, Matrix.diagonal] <;>
      first | exact hmul d0 h0 | exact hmul d1 h1⟩

/-- Construct a `2 × 2` unitary matrix with prescribed first column `(a0, a1)`. -/
def colUnitary2 (a0 a1 : ℂ) (h : ‖a0‖ ^ 2 + ‖a1‖ ^ 2 = 1) : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of fun i j =>
    match i, j with
    | false, false => a0
    | false, true  => -(star a1)
    | true,  false => a1
    | true,  true  => star a0, by
    rw [Matrix.mem_unitaryGroup_iff]
    have hsq : ∀ z : ℂ, z * star z = ((‖z‖ ^ 2 : ℝ) : ℂ) := fun z => by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    have hsq' : ∀ z : ℂ, star z * z = ((‖z‖ ^ 2 : ℝ) : ℂ) := fun z => by
      rw [mul_comm, hsq]
    have hsum : a0 * star a0 + star a1 * a1 = 1 := by
      rw [hsq, hsq', ← Complex.ofReal_add, h, Complex.ofReal_one]
    have hsum2 : a1 * star a1 + star a0 * a0 = 1 := by
      rw [hsq, hsq', ← Complex.ofReal_add, add_comm, h, Complex.ofReal_one]
    ext i j
    cases i <;> cases j <;> simp [Matrix.mul_apply, Fintype.sum_bool] <;>
      first
      | (rw [add_comm]; exact hsum)
      | (rw [add_comm]; exact hsum2)
      | ring⟩

/-- Pauli X as a `2 × 2` unitary matrix. -/
def pauliX : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of fun i j => if i = !j then 1 else 0, by
    rw [Matrix.mem_unitaryGroup_iff]
    ext i j; cases i <;> cases j <;> simp [Matrix.mul_apply, Fintype.sum_bool]⟩

/-- Hadamard gate as a `2 × 2` unitary matrix. -/
def hadamard2 : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of fun i j =>
    (Real.sqrt 2 : ℂ)⁻¹ * (if i && j then -1 else 1), by
    rw [Matrix.mem_unitaryGroup_iff]
    have hsq : (Real.sqrt 2 : ℂ)⁻¹ ^ 2 = (2 : ℂ)⁻¹ := by
      rw [sq, ← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt (by positivity)]; norm_num
    ext i j
    cases i <;> cases j <;>
      simp [Matrix.mul_apply, Fintype.sum_bool, Complex.conj_ofReal] <;>
      ring_nf <;> simp [hsq]⟩

/-- Any diagonal unitary on `w ≥ 1` wires uses a single slot on wire `0`. -/
def diagSlot {w : ℕ} (hw : 0 < w) (d : BitString w → ℂ) (hd : ∀ x, ‖d x‖ = 1) : Slot w :=
  (⟨0, hw⟩, fun x =>
    diagUnitary2 (d (Function.update x ⟨0, hw⟩ false)) (d (Function.update x ⟨0, hw⟩ true))
      (hd _) (hd _))

lemma slotMatrix_diagSlot {w : ℕ} (hw : 0 < w) (d : BitString w → ℂ) (hd : ∀ x, ‖d x‖ = 1) :
    slotMatrix (diagSlot hw d hd) = Matrix.diagonal d := by
  classical
  ext out inp
  dsimp only [slotMatrix, diagSlot, diagUnitary2]
  by_cases heq : out = inp
  · subst heq
    have hall : ∀ j : Fin w, j ≠ ⟨0, hw⟩ → out j = out j := fun _ _ => rfl
    rw [if_pos hall, Matrix.diagonal_apply_eq, Matrix.diagonal_apply_eq]
    cases hb : out ⟨0, hw⟩
    · simp only [Bool.false_eq_true, ↓reduceIte, Function.update_idem]
      congr 1; ext j; by_cases hj : j = ⟨0, hw⟩
      · subst hj; simp [hb]
      · simp [hj]
    · simp only [↓reduceIte, Function.update_idem]
      congr 1; ext j; by_cases hj : j = ⟨0, hw⟩
      · subst hj; simp [hb]
      · simp [hj]
  · rw [Matrix.diagonal_apply_ne _ heq]
    split_ifs with hall
    · have h0 : out ⟨0, hw⟩ ≠ inp ⟨0, hw⟩ := by
        intro h0; apply heq; ext j; by_cases hj : j = ⟨0, hw⟩
        · subst hj; exact h0
        · exact hall j hj
      exact Matrix.diagonal_apply_ne _ h0
    · rfl

/-- Single-qubit gate as a slot. -/
def singleSlot {w : ℕ} (q : Fin w) (U : Matrix.unitaryGroup Bool ℂ) : Slot w :=
  (q, fun _ => U)

lemma slotMatrix_singleSlot {w : ℕ} (q : Fin w) (U : Matrix.unitaryGroup Bool ℂ) :
    slotMatrix (singleSlot q U) = gateMatrix (.single q U) := by
  classical
  ext out inp
  rfl

/-- CNOT gate as a slot. -/
def cnotSlot {w : ℕ} (c t : Fin w) (_h : c ≠ t) : Slot w :=
  (t, fun x => if x c then pauliX else 1)

lemma slotMatrix_cnotSlot {w : ℕ} (c t : Fin w) (h : c ≠ t) :
    slotMatrix (cnotSlot c t h) = gateMatrix (.cnot c t h) := by
  classical
  ext out inp
  dsimp only [slotMatrix, cnotSlot, gateMatrix]
  rw [Function.update_of_ne h]
  by_cases hall : ∀ j : Fin w, j ≠ t → out j = inp j
  · rw [if_pos hall]
    cases hc : inp c
    · simp only [Bool.false_eq_true, ↓reduceIte, OneMemClass.coe_one, Matrix.one_apply, Bool.xor_false]
      by_cases ht : out t = inp t
      · rw [if_pos ht, if_pos]
        intro j; by_cases hj : j = t
        · subst hj; simp [ht]
        · simp [hj, hall j hj]
      · rw [if_neg ht, if_neg]
        intro h'; exact ht (by simpa using h' t)
    · simp only [↓reduceIte, pauliX, Matrix.of_apply, Bool.xor_true]
      by_cases ht : out t = !(inp t)
      · rw [if_pos ht, if_pos]
        intro j; by_cases hj : j = t
        · subst hj; simp [ht]
        · simp [hj, hall j hj]
      · rw [if_neg ht, if_neg]
        intro h'; exact ht (by simpa using h' t)
  · rw [if_neg hall, if_neg]
    intro h'; apply hall; intro j hj
    simpa [hj] using h' j

/-- Three CNOT slots swapping wires `a` and `b`. -/
def swapSlots {w : ℕ} (a b : Fin w) (h : a ≠ b) : List (Slot w) :=
  [cnotSlot a b h, cnotSlot b a h.symm, cnotSlot a b h]

lemma slotCircuitMatrix_swapSlots {w : ℕ} (a b : Fin w) (h : a ≠ b) (out inp : BitString w) :
    slotCircuitMatrix (swapSlots a b h) out inp =
      if out = Function.update (Function.update inp a (inp b)) b (inp a) then 1 else 0 := by
  classical
  have hcnot : ∀ (c t : Fin w) (hct : c ≠ t) (o i : BitString w),
      slotMatrix (cnotSlot c t hct) o i =
        if o = Function.update i t (Bool.xor (i t) (i c)) then 1 else 0 := by
    intro c t hct o i
    rw [slotMatrix_cnotSlot]
    dsimp only [gateMatrix]
    by_cases heq : o = Function.update i t (Bool.xor (i t) (i c))
    · rw [if_pos heq, if_pos]
      intro j; rw [heq]; by_cases hj : j = t
      · subst hj; simp
      · simp [Function.update, hj]
    · rw [if_neg heq, if_neg]
      intro hall; apply heq; ext j; by_cases hj : j = t
      · subst hj; simpa using hall j
      · simpa [Function.update, hj] using hall j
  simp only [swapSlots, slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul,
    Matrix.mul_apply]
  simp_rw [hcnot]
  have h1 : ∀ (f : BitString w) (g : BitString w → ℂ),
      (∑ x : BitString w, g x * (if x = f then 1 else 0)) = g f := by
    intro f g
    rw [Finset.sum_eq_single f]
    · simp
    · intro x _ hx; simp [hx]
    · intro hf; exact absurd (Finset.mem_univ f) hf
  rw [h1]
  rw [h1]
  have hfn :
      Function.update
        (Function.update (Function.update inp b (Bool.xor (inp b) (inp a))) a
          (Bool.xor (Function.update inp b (Bool.xor (inp b) (inp a)) a)
            (Function.update inp b (Bool.xor (inp b) (inp a)) b))) b
        (Bool.xor
          (Function.update (Function.update inp b (Bool.xor (inp b) (inp a))) a
            (Bool.xor (Function.update inp b (Bool.xor (inp b) (inp a)) a)
              (Function.update inp b (Bool.xor (inp b) (inp a)) b)) b)
          (Function.update (Function.update inp b (Bool.xor (inp b) (inp a))) a
            (Bool.xor (Function.update inp b (Bool.xor (inp b) (inp a)) a)
              (Function.update inp b (Bool.xor (inp b) (inp a)) b)) a)) =
      Function.update (Function.update inp a (inp b)) b (inp a) := by
    ext j
    by_cases hja : j = a
    · subst hja; simp [Function.update, h]; cases inp j <;> cases inp b <;> rfl
    · by_cases hjb : j = b
      · subst hjb; simp [Function.update, h, h.symm]
      · simp [Function.update, hja, hjb]
  rw [hfn]

/-! ### Wire embedding & controlled lifting of slot circuits -/

/-- Embed a slot on `w` wires into `W` wires along an injection `e : Fin w ↪ Fin W`. -/
def embedSlot {w W : ℕ} (e : Fin w ↪ Fin W) (s : Slot w) : Slot W :=
  (e s.1, fun x => s.2 (x ∘ e))

/-- Embed a slot circuit on `w` wires into `W` wires along `e : Fin w ↪ Fin W`. -/
def embedSlotCircuit {w W : ℕ} (e : Fin w ↪ Fin W) (c : List (Slot w)) : List (Slot W) :=
  c.map (embedSlot e)

@[simp]
lemma slotSkeleton_embedSlotCircuit {w W : ℕ} (e : Fin w ↪ Fin W) (c : List (Slot w)) :
    slotSkeleton (embedSlotCircuit e c) = (slotSkeleton c).map e := by
  simp [slotSkeleton, embedSlotCircuit, embedSlot, List.map_map]

@[simp]
lemma length_embedSlotCircuit {w W : ℕ} (e : Fin w ↪ Fin W) (c : List (Slot w)) :
    (embedSlotCircuit e c).length = c.length := by
  simp [embedSlotCircuit]

lemma slotMatrix_embedSlot {w W : ℕ} (e : Fin w ↪ Fin W) (s : Slot w) (out inp : BitString W) :
    slotMatrix (embedSlot e s) out inp =
      if ∀ k : Fin W, k ∉ Set.range e → out k = inp k then
        slotMatrix s (out ∘ e) (inp ∘ e)
      else 0 := by
  classical
  dsimp only [slotMatrix, embedSlot]
  have hcomp : (Function.update inp (e s.1) false) ∘ e = Function.update (inp ∘ e) s.1 false := by
    ext j; by_cases hj : j = s.1
    · subst hj; simp
    · simp [Function.update, hj, e.injective.ne hj]
  by_cases hout : ∀ k : Fin W, k ∉ Set.range e → out k = inp k
  · rw [if_pos hout]
    by_cases hsub : ∀ j : Fin w, j ≠ s.1 → (out ∘ e) j = (inp ∘ e) j
    · have hall : ∀ k : Fin W, k ≠ e s.1 → out k = inp k := by
        intro k hk
        by_cases hr : k ∈ Set.range e
        · rcases hr with ⟨j, rfl⟩
          exact hsub j (fun h => hk (congrArg e h))
        · exact hout k hr
      rw [if_pos hall, if_pos hsub, hcomp]
      rfl
    · have nhall : ¬ ∀ k : Fin W, k ≠ e s.1 → out k = inp k := by
        intro hall; apply hsub; intro j hj
        exact hall (e j) (e.injective.ne hj)
      rw [if_neg nhall, if_neg hsub]
  · rw [if_neg hout, if_neg]
    intro hall; apply hout; intro k hk
    exact hall k (fun h => hk ⟨s.1, h.symm⟩)

lemma slotCircuitMatrix_embedSlotCircuit {w W : ℕ} (e : Fin w ↪ Fin W) (c : List (Slot w))
    (out inp : BitString W) :
    slotCircuitMatrix (embedSlotCircuit e c) out inp =
      if ∀ k : Fin W, k ∉ Set.range e → out k = inp k then
        slotCircuitMatrix c (out ∘ e) (inp ∘ e)
      else 0 := by
  classical
  induction c generalizing out inp with
  | nil =>
    simp only [embedSlotCircuit, List.map_nil, slotCircuitMatrix_nil, Matrix.one_apply]
    by_cases hout : ∀ k : Fin W, k ∉ Set.range e → out k = inp k
    · rw [if_pos hout]
      by_cases hcomp : out ∘ e = inp ∘ e
      · have : out = inp := by
          ext k
          by_cases hr : k ∈ Set.range e
          · rcases hr with ⟨j, rfl⟩; exact congrFun hcomp j
          · exact hout k hr
        simp [hcomp, this]
      · have : out ≠ inp := fun h => hcomp (by rw [h])
        simp [hcomp, this]
    · have : out ≠ inp := fun h => hout (fun k _ => congrFun h k)
      rw [if_neg hout, if_neg this]
  | cons s rest ih =>
    simp only [embedSlotCircuit, List.map_cons, slotCircuitMatrix_cons]
    rw [mul_slotMatrix_apply, mul_slotMatrix_apply]
    change ∑ b : Bool,
        slotCircuitMatrix (embedSlotCircuit e rest) out (Function.update inp (e s.1) b) *
        ((s.2 ((Function.update inp (e s.1) false) ∘ e) : Matrix Bool Bool ℂ) b (inp (e s.1))) = _
    have hcomp : (Function.update inp (e s.1) false) ∘ e = Function.update (inp ∘ e) s.1 false := by
      ext j; by_cases hj : j = s.1
      · subst hj; simp
      · simp [Function.update, hj, e.injective.ne hj]
    by_cases hout : ∀ k : Fin W, k ∉ Set.range e → out k = inp k
    · rw [if_pos hout]
      refine Finset.sum_congr rfl fun b _ => ?_
      have hout' : ∀ k : Fin W, k ∉ Set.range e → out k = Function.update inp (e s.1) b k := by
        intro k hk
        have hne : k ≠ e s.1 := fun h => hk ⟨s.1, h.symm⟩
        rw [Function.update_of_ne hne, hout k hk]
      have hupd_b : (Function.update inp (e s.1) b) ∘ e = Function.update (inp ∘ e) s.1 b := by
        ext j; by_cases hj : j = s.1
        · subst hj; simp
        · simp [Function.update, hj, e.injective.ne hj]
      rw [ih out (Function.update inp (e s.1) b), if_pos hout', hupd_b, hcomp]
      rfl
    · rw [if_neg hout]
      refine Finset.sum_eq_zero fun b _ => ?_
      have nhout' : ¬ ∀ k : Fin W, k ∉ Set.range e → out k = Function.update inp (e s.1) b k := by
        intro h'; apply hout; intro k hk
        have hne : k ≠ e s.1 := fun h => hk ⟨s.1, h.symm⟩
        simpa [Function.update_of_ne hne] using h' k hk
      rw [ih out (Function.update inp (e s.1) b), if_neg nhout', zero_mul]

/-- Controlled lift of a family of fillings of the SAME skeleton `skel : SlotSkeleton w`
    indexed by `t` label bits to a filling of `skel.map (Fin.natAdd t)` on `t + w` wires. -/
def ctrlFilling {t w : ℕ} {skel : SlotSkeleton w} (F : BitString t → Filling skel) :
    Filling (skel.map (Fin.natAdd t)) :=
  fun i x => F (bitSplit x).1 (i.cast (by simp)) (bitSplit x).2

/-- Controlled slot circuit on `t + w` wires from a family of fillings of a common skeleton `skel`. -/
def ctrlSlotCircuit {t w : ℕ} (skel : SlotSkeleton w) (F : BitString t → Filling skel) :
    List (Slot (t + w)) :=
  fillSkeleton (skel.map (Fin.natAdd t)) (ctrlFilling F)

@[simp]
lemma slotSkeleton_ctrlSlotCircuit {t w : ℕ} (skel : SlotSkeleton w)
    (F : BitString t → Filling skel) :
    slotSkeleton (ctrlSlotCircuit skel F) = skel.map (Fin.natAdd t) :=
  slotSkeleton_fillSkeleton _ _

@[simp]
lemma length_ctrlSlotCircuit {t w : ℕ} (skel : SlotSkeleton w)
    (F : BitString t → Filling skel) :
    (ctrlSlotCircuit skel F).length = skel.length := by
  simp [ctrlSlotCircuit]

lemma slotCircuitMatrix_ctrlSlotCircuit {t w : ℕ} (skel : SlotSkeleton w)
    (F : BitString t → Filling skel) (lam1 lam2 : BitString t) (y1 y2 : BitString w) :
    slotCircuitMatrix (ctrlSlotCircuit skel F) (bitJoin lam1 y1) (bitJoin lam2 y2) =
      if lam1 = lam2 then
        slotCircuitMatrix (fillSkeleton skel (F lam1)) y1 y2
      else 0 := by
  classical
  induction skel generalizing y1 y2 with
  | nil =>
    simp only [ctrlSlotCircuit, fillSkeleton, List.map_nil, List.length_nil, List.ofFn_zero,
      slotCircuitMatrix_nil, Matrix.one_apply]
    by_cases hl : lam1 = lam2
    · subst hl
      by_cases hy : y1 = y2
      · subst hy; simp
      · have hne : bitJoin lam1 y1 ≠ bitJoin lam1 y2 := fun h =>
          hy (bitJoin_eq_iff.mp h).2
        simp [hy, hne]
    · have hne : bitJoin lam1 y1 ≠ bitJoin lam2 y2 := fun h =>
        hl (bitJoin_eq_iff.mp h).1
      simp [hl, hne]
  | cons q rest ih =>
    have hcons_ctrl :
        ctrlSlotCircuit (q :: rest) F =
          (Fin.natAdd t q, fun x => F (bitSplit x).1 ⟨0, by simp⟩ (bitSplit x).2) ::
            ctrlSlotCircuit rest (fun lam i => F lam i.succ) := by
      apply List.ext_getElem
      · simp [ctrlSlotCircuit, fillSkeleton]
      · intro i h1 h2
        cases i with
        | zero =>
          simp only [ctrlSlotCircuit, fillSkeleton, ctrlFilling, List.getElem_ofFn,
            List.get_eq_getElem, List.getElem_cons_zero, List.map_cons, Fin.val_cast]
          rfl
        | succ i =>
          simp only [ctrlSlotCircuit, fillSkeleton, ctrlFilling, List.getElem_ofFn,
            List.get_eq_getElem, List.getElem_cons_succ, List.map_cons, Fin.val_cast]
          rfl
    have hcons_plain : ∀ lam,
        fillSkeleton (q :: rest) (F lam) =
          (q, F lam ⟨0, by simp⟩) :: fillSkeleton rest (fun i => F lam i.succ) := by
      intro lam
      apply List.ext_getElem
      · simp [fillSkeleton]
      · intro i h1 h2
        cases i with
        | zero => simp [fillSkeleton]
        | succ i => simp [fillSkeleton]
    rw [hcons_ctrl, hcons_plain lam1, slotCircuitMatrix_cons, slotCircuitMatrix_cons,
      mul_slotMatrix_apply, mul_slotMatrix_apply]
    have hupd : ∀ b : Bool,
        Function.update (bitJoin lam2 y2) (Fin.natAdd t q) b =
          bitJoin lam2 (Function.update y2 q b) := by
      intro b; ext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · have hne : Fin.castAdd w j ≠ Fin.natAdd t q := by
          intro h; have := congrArg Fin.val h; simp at this; omega
        simp [bitJoin, Function.update, hne]
      · by_cases hj : j = q
        · subst hj; simp [bitJoin, Function.update]
        · have hne : Fin.natAdd t j ≠ Fin.natAdd t q := fun h =>
            hj (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
          simp [bitJoin, Function.update, hj, hne]
    by_cases hl : lam1 = lam2
    · subst hl
      rw [if_pos rfl]
      refine Finset.sum_congr rfl fun b _ => ?_
      dsimp only
      rw [hupd b, hupd false, bitSplit_bitJoin, ih, if_pos rfl]
      simp [bitJoin]
    · rw [if_neg hl]
      refine Finset.sum_eq_zero fun b _ => ?_
      dsimp only
      rw [hupd b, ih, if_neg hl, zero_mul]

/-! ### Operator norm and isometry helper lemmas -/

lemma l2_opNorm_le_iff {α β : Type*} [Fintype α] [Fintype β] [DecidableEq β]
    {A : Matrix α β ℂ} {c : ℝ} (hc : 0 ≤ c) :
    ‖A‖ ≤ c ↔ ∀ x : β → ℂ, ∑ i : α, ‖(A *ᵥ x) i‖ ^ 2 ≤ c ^ 2 * ∑ j : β, ‖x j‖ ^ 2 := by
  rw [Matrix.l2_opNorm_def]
  constructor
  · intro hA x
    let ex : EuclideanSpace ℂ β := WithLp.toLp 2 x
    have hmul := Matrix.l2_opNorm_mulVec A ex
    have hle : ‖(EuclideanSpace.equiv α ℂ).symm (A *ᵥ x)‖ ≤ c * ‖ex‖ :=
      hmul.trans (mul_le_mul_of_nonneg_right (by rwa [Matrix.l2_opNorm_def]) (norm_nonneg _))
    have hsq := (sq_le_sq₀ (norm_nonneg _) (by positivity)).mpr hle
    rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq] at hsq
    simpa [ex] using hsq
  · intro h
    refine ContinuousLinearMap.opNorm_le_bound _ hc fun ex => ?_
    have hsq := h (WithLp.ofLp ex)
    refine (sq_le_sq₀ (norm_nonneg _) (by positivity)).mp ?_
    rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    simpa using hsq

lemma sum_norm_sq_eq_star_dotProduct {γ : Type*} [Fintype γ] (v : γ → ℂ) :
    ((∑ i : γ, ‖v i‖ ^ 2 : ℝ) : ℂ) = star v ⬝ᵥ v := by
  simp only [dotProduct, Pi.star_apply, Complex.star_def, Complex.conj_mul',
    Complex.ofReal_sum, Complex.ofReal_pow]

lemma l2_opNorm_isometry_mul_vec_sq {α β : Type*} [Fintype α] [Fintype β] [DecidableEq β]
    {E : Matrix α β ℂ} (hE : Eᴴ * E = 1) (x : β → ℂ) :
    ∑ i : α, ‖(E *ᵥ x) i‖ ^ 2 = ∑ j : β, ‖x j‖ ^ 2 := by
  apply Complex.ofReal_injective
  rw [sum_norm_sq_eq_star_dotProduct (E *ᵥ x), sum_norm_sq_eq_star_dotProduct x]
  calc star (E *ᵥ x) ⬝ᵥ (E *ᵥ x)
      = (star x ᵥ* Eᴴ) ⬝ᵥ (E *ᵥ x) := by rw [Matrix.star_mulVec]
    _ = star x ⬝ᵥ ((Eᴴ * E) *ᵥ x) := by
        rw [Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
    _ = star x ⬝ᵥ x := by rw [hE, Matrix.one_mulVec]

lemma l2_opNorm_isometry_le_one {α β : Type*} [Fintype α] [Fintype β] [DecidableEq β]
    {E : Matrix α β ℂ} (hE : Eᴴ * E = 1) : ‖E‖ ≤ 1 := by
  rw [l2_opNorm_le_iff zero_le_one]
  intro x
  rw [one_pow, one_mul, l2_opNorm_isometry_mul_vec_sq hE]

lemma l2_opNorm_isometry_mul_left {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ]
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    {E : Matrix α β ℂ} (hE : Eᴴ * E = 1) (A : Matrix β γ ℂ) :
    ‖E * A‖ = ‖A‖ := by
  apply le_antisymm
  · exact (Matrix.l2_opNorm_mul E A).trans (by
      simpa using mul_le_mul_of_nonneg_right (l2_opNorm_isometry_le_one hE) (norm_nonneg A))
  · have hEq : Eᴴ * (E * A) = A := by rw [← Matrix.mul_assoc, hE, Matrix.one_mul]
    calc ‖A‖ = ‖Eᴴ * (E * A)‖ := by rw [hEq]
      _ ≤ ‖Eᴴ‖ * ‖E * A‖ := Matrix.l2_opNorm_mul _ _
      _ ≤ 1 * ‖E * A‖ := by
          rw [Matrix.l2_opNorm_conjTranspose]
          exact mul_le_mul_of_nonneg_right (l2_opNorm_isometry_le_one hE) (norm_nonneg _)
      _ = ‖E * A‖ := one_mul _

lemma l2_opNorm_unitary_le_one {α : Type*} [Fintype α] [DecidableEq α]
    {U : Matrix α α ℂ} (hU : U ∈ Matrix.unitaryGroup α ℂ) : ‖U‖ ≤ 1 :=
  l2_opNorm_isometry_le_one (Matrix.mem_unitaryGroup_iff'.mp hU)

lemma l2_opNorm_mul_unitary_left {α β : Type*} [Fintype α] [Fintype β]
    [DecidableEq α] [DecidableEq β]
    {U : Matrix α α ℂ} (hU : U ∈ Matrix.unitaryGroup α ℂ) (A : Matrix α β ℂ) :
    ‖U * A‖ = ‖A‖ :=
  l2_opNorm_isometry_mul_left (Matrix.mem_unitaryGroup_iff'.mp hU) A

lemma l2_opNorm_mul_unitary_right {α β : Type*} [Fintype α] [Fintype β]
    [DecidableEq α] [DecidableEq β] (A : Matrix α β ℂ)
    {U : Matrix β β ℂ} (hU : U ∈ Matrix.unitaryGroup β ℂ) :
    ‖A * U‖ = ‖A‖ := by
  rw [← Matrix.l2_opNorm_conjTranspose, Matrix.conjTranspose_mul,
    ← Matrix.star_eq_conjTranspose, l2_opNorm_mul_unitary_left (Unitary.star_mem hU),
    Matrix.l2_opNorm_conjTranspose]

lemma l2_opNorm_blockDiag_le {ι α β : Type*} [Fintype ι] [Fintype α] [Fintype β]
    [DecidableEq ι] [DecidableEq β] {M : Matrix (ι × α) (ι × β) ℂ}
    (hdiag : ∀ i1 i2 a b, i1 ≠ i2 → M (i1, a) (i2, b) = 0)
    {c : ℝ} (hc : 0 ≤ c) :
    ‖M‖ ≤ c ↔ ∀ i : ι, ‖(Matrix.of fun a b => M (i, a) (i, b) : Matrix α β ℂ)‖ ≤ c := by
  rw [l2_opNorm_le_iff hc]
  constructor
  · intro h i
    rw [l2_opNorm_le_iff hc]
    intro x
    let X : ι × β → ℂ := fun p => if p.1 = i then x p.2 else 0
    have hX := h X
    have hsum_in : ∑ p : ι × β, ‖X p‖ ^ 2 = ∑ b : β, ‖x b‖ ^ 2 := by
      rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
      · simp [X]
      · intro j _ hji; simp [X, hji]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    have hmul : ∀ a : α, (M *ᵥ X) (i, a) = ((Matrix.of fun a b => M (i, a) (i, b)) *ᵥ x) a := by
      intro a
      simp only [Matrix.mulVec, dotProduct, Fintype.sum_prod_type, X]
      rw [Finset.sum_eq_single i]
      · simp
      · intro j _ hji; simp [hji]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    have hsum_out : ∑ a : α, ‖((Matrix.of fun a b => M (i, a) (i, b)) *ᵥ x) a‖ ^ 2 ≤
        ∑ p : ι × α, ‖(M *ᵥ X) p‖ ^ 2 := by
      rw [Fintype.sum_prod_type]
      have hle : ∑ a : α, ‖(M *ᵥ X) (i, a)‖ ^ 2 ≤
          ∑ j : ι, ∑ a : α, ‖(M *ᵥ X) (j, a)‖ ^ 2 :=
        Finset.single_le_sum (f := fun j => ∑ a : α, ‖(M *ᵥ X) (j, a)‖ ^ 2)
          (fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _) (Finset.mem_univ i)
      simpa [hmul] using hle
    exact hsum_out.trans (by simpa [hsum_in] using hX)
  · intro h X
    rw [Fintype.sum_prod_type, Fintype.sum_prod_type, Finset.mul_sum]
    refine Finset.sum_le_sum fun i _ => ?_
    have hmul : ∀ a : α, (M *ᵥ X) (i, a) =
        ((Matrix.of fun a b => M (i, a) (i, b)) *ᵥ (fun b => X (i, b))) a := by
      intro a
      simp only [Matrix.mulVec, dotProduct, Fintype.sum_prod_type]
      rw [Finset.sum_eq_single i]
      · rfl
      · intro j _ hji
        refine Finset.sum_eq_zero fun b _ => ?_
        rw [hdiag i j a b hji.symm, zero_mul]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    simp_rw [hmul]
    exact (l2_opNorm_le_iff hc).mp (h i) (fun b => X (i, b))

lemma embedTask_conjTranspose_mul_self {t n w d : ℕ} (hd : d ≤ 2 ^ n) :
    (embedTask (t := t) (w := w) hd)ᴴ * embedTask (t := t) (w := w) hd = 1 := by
  classical
  ext p q
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, embedTask, Matrix.one_apply]
  let zp : BitString (t + n + w) := bitJoin (bitJoin p.1 (natToBitString n p.2.val)) (fun _ => false)
  let zq : BitString (t + n + w) := bitJoin (bitJoin q.1 (natToBitString n q.2.val)) (fun _ => false)
  have hterm : ∀ x : BitString (t + n + w),
      star (if x = zp then (1 : ℂ) else 0) * (if x = zq then 1 else 0) =
      if x = zp then (if zp = zq then 1 else 0) else 0 := by
    intro x
    by_cases h1 : x = zp
    · subst h1; by_cases h2 : zp = zq <;> simp [h2]
    · simp [h1]
  change (∑ x : BitString (t + n + w), star (if x = zp then (1 : ℂ) else 0) * (if x = zq then 1 else 0)) = _
  simp_rw [hterm]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  have hiff : zp = zq ↔ p = q := by
    constructor
    · intro h
      have h1 := (bitJoin_eq_iff.mp h).1
      have h2 := bitJoin_eq_iff.mp h1
      exact Prod.ext h2.1 (natToBitString_inj hd h2.2)
    · intro h; subst h; rfl
  by_cases hpq : p = q
  · rw [if_pos (hiff.mpr hpq), if_pos hpq]
  · rw [if_neg (mt hiff.mp hpq), if_neg hpq]

/-! ### OpenAI Section 2: State Preparation, Permutations, and QFT in Programmable Slots -/

/-- Fixed skeleton for state preparation on `u` wires: `[0, 1, ..., u-1]`. -/
def statePrepSkeleton (u : ℕ) : SlotSkeleton u := List.finRange u

@[simp]
lemma length_statePrepSkeleton (u : ℕ) : (statePrepSkeleton u).length = u := by
  simp [statePrepSkeleton]

/-- Lemma 2.1 (OpenAI Section 2): For any `u ≥ 1` and any unit vector `a : BitString u → ℂ`,
    there is a filling of `statePrepSkeleton u` (`u` slots) mapping `|0^u⟩` to `|a⟩`. -/
theorem exists_statePrep_filling {u : ℕ} (hu : 1 ≤ u) (a : BitString u → ℂ)
    (ha : ∑ x : BitString u, ‖a x‖ ^ 2 = 1) :
    ∃ F : Filling (statePrepSkeleton u),
      ∀ x : BitString u,
        slotCircuitMatrix (fillSkeleton (statePrepSkeleton u) F) x (fun _ => false) = a x := by
  induction u with
  | zero => omega
  | succ u ih =>
    cases u with
    | zero =>
      let a0 := a (fun _ => false)
      let a1 := a (fun _ => true)
      have hsum : ‖a0‖ ^ 2 + ‖a1‖ ^ 2 = 1 := by
        have heq : (∑ x : BitString 1, ‖a x‖ ^ 2) = ‖a0‖ ^ 2 + ‖a1‖ ^ 2 := by
          let e : Bool ≃ BitString 1 :=
            { toFun := fun b _ => b
              invFun := fun x => x 0
              left_inv := fun _ => rfl
              right_inv := fun x => by ext j; rw [Fin.eq_zero j] }
          rw [← e.sum_comp, Fintype.sum_bool, add_comm]
          rfl
        linarith
      refine ⟨fun _ _ => colUnitary2 a0 a1 hsum, fun x => ?_⟩
      have hfill : fillSkeleton (statePrepSkeleton 1) (fun _ _ => colUnitary2 a0 a1 hsum) =
          [(0, fun _ => colUnitary2 a0 a1 hsum)] := by
        apply List.ext_getElem <;> simp [fillSkeleton, statePrepSkeleton]
      rw [hfill, slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul]
      dsimp only [slotMatrix, colUnitary2]
      rw [if_pos (fun j hj => absurd (Fin.eq_zero j) hj)]
      cases hb : x 0
      · have hx : x = fun _ => false := by ext j; rw [Fin.eq_zero j, hb]
        simp [hx, a0]
      · have hx : x = fun _ => true := by ext j; rw [Fin.eq_zero j, hb]
        simp [hx, a1]
    | succ u' =>
      let w := u' + 1
      have hw : 1 ≤ w := Nat.succ_le_succ (Nat.zero_le u')
      let headTail (x : BitString (w + 1)) : Bool × BitString w := (x 0, fun j => x j.succ)
      let consBit (b : Bool) (y : BitString w) : BitString (w + 1) := Fin.cases b y
      have hht : ∀ b y, headTail (consBit b y) = (b, y) := fun b y => by
        ext <;> simp [headTail, consBit]
      have hch : ∀ x, consBit (headTail x).1 (headTail x).2 = x := fun x => by
        ext j; refine Fin.cases ?_ (fun i => ?_) j <;> simp [headTail, consBit]
      let eHT : Bool × BitString w ≃ BitString (w + 1) :=
        { toFun := fun p => consBit p.1 p.2
          invFun := headTail
          left_inv := fun p => hht p.1 p.2
          right_inv := hch }
      let p0 : ℝ := ∑ y : BitString w, ‖a (consBit false y)‖ ^ 2
      let p1 : ℝ := ∑ y : BitString w, ‖a (consBit true y)‖ ^ 2
      have hp0 : 0 ≤ p0 := Finset.sum_nonneg fun _ _ => sq_nonneg _
      have hp1 : 0 ≤ p1 := Finset.sum_nonneg fun _ _ => sq_nonneg _
      have hp_sum : p0 + p1 = 1 := by
        have := eHT.sum_comp (fun x => ‖a x‖ ^ 2)
        rw [Fintype.sum_prod_type, Fintype.sum_bool, add_comm] at this
        simpa [eHT, p0, p1] using this.trans ha
      let c0 : ℂ := Real.sqrt p0
      let c1 : ℂ := Real.sqrt p1
      have hc_sum : ‖c0‖ ^ 2 + ‖c1‖ ^ 2 = 1 := by
        simp only [c0, c1, Complex.norm_real, Real.norm_eq_abs, sq_abs, Real.sq_sqrt hp0,
          Real.sq_sqrt hp1, hp_sum]
      let e0 : BitString w → ℂ := fun y => if y = fun _ => false then 1 else 0
      let v0 : BitString w → ℂ := if p0 = 0 then e0 else fun y => a (consBit false y) / c0
      let v1 : BitString w → ℂ := if p1 = 0 then e0 else fun y => a (consBit true y) / c1
      have he0_norm : ∑ y : BitString w, ‖e0 y‖ ^ 2 = 1 := by
        rw [Finset.sum_eq_single (fun _ => false)]
        · simp [e0]
        · intro y _ hy; simp [e0, hy]
        · intro h; exact absurd (Finset.mem_univ _) h
      have hv0 : ∑ y : BitString w, ‖v0 y‖ ^ 2 = 1 := by
        by_cases h0 : p0 = 0
        · simp only [v0, h0, ↓reduceIte]; exact he0_norm
        · simp only [v0, h0, ↓reduceIte, norm_div, div_pow, c0, Complex.norm_real, Real.norm_eq_abs,
            sq_abs, Real.sq_sqrt hp0]
          rw [← Finset.sum_div]
          exact div_self h0
      have hv1 : ∑ y : BitString w, ‖v1 y‖ ^ 2 = 1 := by
        by_cases h1 : p1 = 0
        · simp only [v1, h1, ↓reduceIte]; exact he0_norm
        · simp only [v1, h1, ↓reduceIte, norm_div, div_pow, c1, Complex.norm_real, Real.norm_eq_abs,
            sq_abs, Real.sq_sqrt hp1]
          rw [← Finset.sum_div]
          exact div_self h1
      obtain ⟨F0, hF0⟩ := ih hw v0 hv0
      obtain ⟨F1, hF1⟩ := ih hw v1 hv1
      let Ftail : BitString 1 → Filling (statePrepSkeleton w) :=
        fun b => if b 0 then F1 else F0
      let F_full : Filling (statePrepSkeleton (w + 1)) := fun i x =>
        if hi : i.val = 0 then
          colUnitary2 c0 c1 hc_sum
        else
          let j : Fin (statePrepSkeleton w).length := ⟨i.val - 1, by
            have := i.isLt; simp [statePrepSkeleton] at this ⊢; omega⟩
          Ftail (fun _ => x 0) j (fun k => x k.succ)
      refine ⟨F_full, fun x => ?_⟩
      let firstSlot : Slot (w + 1) := (0, fun _ => colUnitary2 c0 c1 hc_sum)
      have hdecomp : fillSkeleton (statePrepSkeleton (w + 1)) F_full =
          firstSlot :: (List.ofFn fun j : Fin w =>
            (j.succ, fun z => Ftail (fun _ => z 0) (j.cast (by simp)) (fun k => z k.succ))) := by
        apply List.ext_getElem
        · simp [fillSkeleton, statePrepSkeleton]
        · intro i h1 h2
          cases i with
          | zero =>
            simp [fillSkeleton, statePrepSkeleton, firstSlot, F_full]
          | succ i =>
            simp only [fillSkeleton, statePrepSkeleton, F_full, List.getElem_ofFn,
              List.get_eq_getElem, List.getElem_cons_succ, List.getElem_finRange, Fin.cast_mk]
            refine Prod.ext (Fin.ext (by simp)) ?_
            ext z : 1
            simp only [Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte,
              Nat.add_sub_cancel]
            rfl
      -- Relate tail to ctrlSlotCircuit via Fin (1 + w) ↪ Fin (w + 1)
      let e1Fun : Fin (1 + w) → Fin (w + 1) := fun k => ⟨k.val, by have := k.isLt; omega⟩
      have he1_inj : Function.Injective e1Fun := fun a b hab =>
        Fin.ext (by simpa [e1Fun] using congrArg Fin.val hab)
      let e1 : Fin (1 + w) ↪ Fin (w + 1) := ⟨e1Fun, he1_inj⟩
      have he1_cast : e1 (Fin.castAdd w 0) = 0 := Fin.ext (by simp [e1, e1Fun])
      have he1_nat : ∀ j : Fin w, e1 (Fin.natAdd 1 j) = j.succ := fun j =>
        Fin.ext (by simp [e1, e1Fun, add_comm])
      have hsurj : ∀ k : Fin (w + 1), k ∈ Set.range e1 := by
        intro k
        refine Fin.cases ⟨Fin.castAdd w 0, he1_cast⟩ (fun j => ⟨Fin.natAdd 1 j, he1_nat j⟩) k
      have htail_mat : ∀ (b1 b2 : Bool) (y1 y2 : BitString w),
          slotCircuitMatrix (List.ofFn fun j : Fin w =>
            (j.succ, fun z => Ftail (fun _ => z 0) (j.cast (by simp)) (fun k => z k.succ)))
            (consBit b1 y1) (consBit b2 y2) =
          if b1 = b2 then
            slotCircuitMatrix (fillSkeleton (statePrepSkeleton w) (Ftail (fun _ => b1))) y1 y2
          else 0 := by
        intro b1 b2 y1 y2
        have hlist :
            (List.ofFn fun j : Fin w =>
              (j.succ, fun z => Ftail (fun _ => z 0) (j.cast (by simp)) (fun k => z k.succ))) =
            embedSlotCircuit e1 (ctrlSlotCircuit (statePrepSkeleton w) Ftail) := by
          apply List.ext_getElem
          · simp [embedSlotCircuit, ctrlSlotCircuit, fillSkeleton, statePrepSkeleton]
          · intro i h1 h2
            have hi : i < w := by rw [List.length_ofFn] at h1; exact h1
            simp only [List.getElem_ofFn, embedSlotCircuit, List.getElem_map, ctrlSlotCircuit,
              fillSkeleton, ctrlFilling, embedSlot, statePrepSkeleton, List.getElem_finRange,
              List.get_eq_getElem]
            refine Prod.ext ?_ ?_
            · exact (he1_nat ⟨i, hi⟩).symm
            · ext z : 1
              change Ftail (fun _ => z 0) (Fin.cast _ ⟨i, hi⟩) (fun k => z k.succ) =
                Ftail (bitSplit (z ∘ e1)).1 _ (bitSplit (z ∘ e1)).2
              have h1' : (bitSplit (z ∘ e1)).1 = fun _ => z 0 := by
                ext k; rw [Fin.eq_zero k]; simp [bitSplit, he1_cast]
              have h2' : (bitSplit (z ∘ e1)).2 = fun k => z k.succ := by
                ext k; simp [bitSplit, he1_nat]
              rw [h1', h2']
              rfl
        rw [hlist, slotCircuitMatrix_embedSlotCircuit, if_pos (fun k hk => absurd (hsurj k) hk)]
        have hcomp1 : consBit b1 y1 ∘ e1 = bitJoin (fun _ => b1) y1 := by
          ext k; refine Fin.addCases (fun j => ?_) (fun j => ?_) k
          · rw [Fin.eq_zero j]; simp [he1_cast, consBit, bitJoin]
          · simp [he1_nat, consBit, bitJoin]
        have hcomp2 : consBit b2 y2 ∘ e1 = bitJoin (fun _ => b2) y2 := by
          ext k; refine Fin.addCases (fun j => ?_) (fun j => ?_) k
          · rw [Fin.eq_zero j]; simp [he1_cast, consBit, bitJoin]
          · simp [he1_nat, consBit, bitJoin]
        rw [hcomp1, hcomp2, slotCircuitMatrix_ctrlSlotCircuit]
        have hiff : ((fun _ : Fin 1 => b1) = fun _ => b2) ↔ b1 = b2 :=
          ⟨fun h => congrFun h 0, fun h => by rw [h]⟩
        by_cases hbb : b1 = b2
        · rw [if_pos (hiff.mpr hbb), if_pos hbb]
        · rw [if_neg (mt hiff.mp hbb), if_neg hbb]
      rw [hdecomp, slotCircuitMatrix_cons, mul_slotMatrix_apply]
      have hupd : ∀ b : Bool,
          Function.update (fun _ : Fin (w + 1) => false) 0 b = consBit b (fun _ => false) := by
        intro b; ext j; refine Fin.cases (by simp [consBit]) (fun i => by simp [consBit]) j
      conv_lhs => rw [← hch x]
      rw [Fintype.sum_bool]
      dsimp only [firstSlot]
      rw [hupd true, hupd false, htail_mat, htail_mat]
      cases hb : (headTail x).1
      · simp only [Bool.false_eq_true, ↓reduceIte, zero_mul, zero_add, Ftail, hF0]
        dsimp only [firstSlot, colUnitary2]
        simp only [Matrix.of_apply]
        by_cases h0 : p0 = 0
        · have hall0 : a (consBit false (headTail x).2) = 0 := by
            have hle : ‖a (consBit false (headTail x).2)‖ ^ 2 ≤ p0 :=
              Finset.single_le_sum (f := fun y => ‖a (consBit false y)‖ ^ 2)
                (fun _ _ => sq_nonneg _) (Finset.mem_univ _)
            have hsq0 : ‖a (consBit false (headTail x).2)‖ ^ 2 = 0 :=
              le_antisymm (by linarith) (sq_nonneg _)
            exact norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)
          have hx : consBit false (headTail x).2 = x := by rw [← hb, hch]
          rw [hx] at hall0
          simp [c0, h0, hall0]
        · have hc0ne : c0 ≠ 0 := by
            simp only [c0, ne_eq, Complex.ofReal_eq_zero, Real.sqrt_eq_zero hp0]; exact h0
          have hx : consBit false (headTail x).2 = x := by rw [← hb, hch]
          have hv0_eq : v0 (headTail x).2 = a (consBit false (headTail x).2) / c0 := by
            simp only [v0, h0, ↓reduceIte]
          rw [hF0, hv0_eq, div_mul_cancel₀ _ hc0ne, hx]
      · simp only [↓reduceIte, Bool.true_eq_false, zero_mul, add_zero, Ftail, hF1]
        dsimp only [firstSlot, colUnitary2]
        simp only [Matrix.of_apply]
        by_cases h1 : p1 = 0
        · have hall0 : a (consBit true (headTail x).2) = 0 := by
            have hle : ‖a (consBit true (headTail x).2)‖ ^ 2 ≤ p1 :=
              Finset.single_le_sum (f := fun y => ‖a (consBit true y)‖ ^ 2)
                (fun _ _ => sq_nonneg _) (Finset.mem_univ _)
            have hsq0 : ‖a (consBit true (headTail x).2)‖ ^ 2 = 0 :=
              le_antisymm (by linarith) (sq_nonneg _)
            exact norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)
          have hx : consBit true (headTail x).2 = x := by rw [← hb, hch]
          rw [hx] at hall0
          simp [c1, h1, hall0]
        · have hc1ne : c1 ≠ 0 := by
            simp only [c1, ne_eq, Complex.ofReal_eq_zero, Real.sqrt_eq_zero hp1]; exact h1
          have hx : consBit true (headTail x).2 = x := by rw [← hb, hch]
          have hv1_eq : v1 (headTail x).2 = a (consBit true (headTail x).2) / c1 := by
            simp only [v1, h1, ↓reduceIte]
          rw [hF1, hv1_eq, div_mul_cancel₀ _ hc1ne, hx]

/-- Helper: XOR a Boolean function `f : BitString u → BitString u` into the second register
    on `u + u` wires using `u` slots on targets `Fin.natAdd u j`. -/
def xorFunSlots {u : ℕ} (f : BitString u → BitString u) : List (Slot (u + u)) :=
  List.ofFn fun j : Fin u =>
    (Fin.natAdd u j, fun x => if f (bitSplit x).1 j then pauliX else 1)

lemma slotCircuitMatrix_xorFunSlots {u : ℕ} (f : BitString u → BitString u)
    (out inp : BitString (u + u)) :
    slotCircuitMatrix (xorFunSlots f) out inp =
      if out = bitJoin (bitSplit inp).1 (fun j => Bool.xor ((bitSplit inp).2 j) (f (bitSplit inp).1 j))
      then 1 else 0 := by
  classical
  have hprefix : ∀ (k : ℕ) (hk : k ≤ u) (o i : BitString (u + u)),
      slotCircuitMatrix (List.ofFn fun j : Fin k =>
        (Fin.natAdd u ⟨j.val, lt_of_lt_of_le j.isLt hk⟩,
          fun x => if f (bitSplit x).1 ⟨j.val, lt_of_lt_of_le j.isLt hk⟩ then pauliX else 1)) o i =
      if o = bitJoin (bitSplit i).1 (fun j : Fin u =>
        if j.val < k then Bool.xor ((bitSplit i).2 j) (f (bitSplit i).1 j) else (bitSplit i).2 j)
      then 1 else 0 := by
    intro k
    induction k with
    | zero =>
      intro _ o i
      simp only [List.ofFn_zero, slotCircuitMatrix_nil, Matrix.one_apply, Nat.not_lt_zero, ↓reduceIte]
      have : bitJoin (bitSplit i).1 (bitSplit i).2 = i := bitJoin_bitSplit i
      rw [this]
    | succ k ih =>
      intro hk o i
      have hk' : k ≤ u := Nat.le_of_succ_le hk
      let j_last : Fin u := ⟨k, hk⟩
      let lastSlot : Slot (u + u) :=
        (Fin.natAdd u j_last, fun x => if f (bitSplit x).1 j_last then pauliX else 1)
      have hsplit : (List.ofFn fun j : Fin (k + 1) =>
          (Fin.natAdd u ⟨j.val, lt_of_lt_of_le j.isLt hk⟩,
            fun x => if f (bitSplit x).1 ⟨j.val, lt_of_lt_of_le j.isLt hk⟩ then pauliX else 1)) =
          (List.ofFn fun j : Fin k =>
            (Fin.natAdd u ⟨j.val, lt_of_lt_of_le j.isLt hk'⟩,
              fun x => if f (bitSplit x).1 ⟨j.val, lt_of_lt_of_le j.isLt hk'⟩ then pauliX else 1)) ++
            [lastSlot] := by
        rw [List.ofFn_succ', List.concat_eq_append]
        rfl
      rw [hsplit, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
        Matrix.one_mul, Matrix.mul_apply]
      simp_rw [ih hk']
      let i' : BitString (u + u) := bitJoin (bitSplit i).1 (fun j : Fin u =>
        if j.val < k then Bool.xor ((bitSplit i).2 j) (f (bitSplit i).1 j) else (bitSplit i).2 j)
      have hsum : (∑ x : BitString (u + u), slotMatrix lastSlot o x * (if x = i' then 1 else 0)) =
          slotMatrix lastSlot o i' := by
        rw [Finset.sum_eq_single i']
        · simp
        · intro x _ hx; simp [hx]
        · intro h; exact absurd (Finset.mem_univ i') h
      rw [hsum]
      have hupd1 : (bitSplit (Function.update i' (Fin.natAdd u j_last) false)).1 = (bitSplit i).1 := by
        ext j
        have hne : Fin.castAdd u j ≠ Fin.natAdd u j_last := by
          intro h; have := congrArg Fin.val h; simp at this; omega
        simp only [bitSplit, Function.update_of_ne hne, i', bitJoin, Fin.addCases_left]
      have hi'_last : i' (Fin.natAdd u j_last) = (bitSplit i).2 j_last := by
        simp only [i', bitJoin, Fin.addCases_right, j_last, lt_self_iff_false, ↓reduceIte]
      dsimp only [slotMatrix, lastSlot]
      rw [hupd1]
      by_cases hall : ∀ t : Fin (u + u), t ≠ Fin.natAdd u j_last → o t = i' t
      · rw [if_pos hall]
        cases hf : f (bitSplit i).1 j_last
        · simp only [Bool.false_eq_true, ↓reduceIte, OneMemClass.coe_one, Matrix.one_apply, hi'_last]
          by_cases heq : o (Fin.natAdd u j_last) = (bitSplit i).2 j_last
          · rw [if_pos heq, if_pos]
            ext t; refine Fin.addCases (fun r => ?_) (fun r => ?_) t
            · have hne : Fin.castAdd u r ≠ Fin.natAdd u j_last := by
                intro h; have := congrArg Fin.val h; simp at this; omega
              have hhall := hall (Fin.castAdd u r) hne
              simp only [i', bitJoin, Fin.addCases_left] at hhall ⊢
              exact hhall
            · by_cases hr : r = j_last
              · subst hr
                simp only [bitJoin, Fin.addCases_right, j_last, lt_add_iff_pos_right, zero_lt_one,
                  ↓reduceIte, hf, Bool.xor_false]
                exact heq
              · have hne : Fin.natAdd u r ≠ Fin.natAdd u j_last := fun h =>
                  hr (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
                have hlt : (r.val < k + 1) ↔ (r.val < k) := by
                  have : r.val ≠ k := fun h => hr (Fin.ext h)
                  omega
                have hhall := hall (Fin.natAdd u r) hne
                simp only [i', bitJoin, Fin.addCases_right] at hhall ⊢
                simpa [hlt] using hhall
          · rw [if_neg heq, if_neg]
            intro ho
            have hco := congrFun ho (Fin.natAdd u j_last)
            simp only [bitJoin, Fin.addCases_right, j_last, lt_add_iff_pos_right, zero_lt_one,
              ↓reduceIte, hf, Bool.xor_false] at hco
            exact heq hco
        · simp only [↓reduceIte, pauliX, Matrix.of_apply, hi'_last]
          by_cases heq : o (Fin.natAdd u j_last) = !((bitSplit i).2 j_last)
          · rw [if_pos heq, if_pos]
            ext t; refine Fin.addCases (fun r => ?_) (fun r => ?_) t
            · have hne : Fin.castAdd u r ≠ Fin.natAdd u j_last := by
                intro h; have := congrArg Fin.val h; simp at this; omega
              have hhall := hall (Fin.castAdd u r) hne
              simp only [i', bitJoin, Fin.addCases_left] at hhall ⊢
              exact hhall
            · by_cases hr : r = j_last
              · subst hr
                simp only [bitJoin, Fin.addCases_right, j_last, lt_add_iff_pos_right, zero_lt_one,
                  ↓reduceIte, hf, Bool.xor_true]
                exact heq
              · have hne : Fin.natAdd u r ≠ Fin.natAdd u j_last := fun h =>
                  hr (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
                have hlt : (r.val < k + 1) ↔ (r.val < k) := by
                  have : r.val ≠ k := fun h => hr (Fin.ext h)
                  omega
                have hhall := hall (Fin.natAdd u r) hne
                simp only [i', bitJoin, Fin.addCases_right] at hhall ⊢
                simpa [hlt] using hhall
          · rw [if_neg heq, if_neg]
            intro ho
            have hco := congrFun ho (Fin.natAdd u j_last)
            simp only [bitJoin, Fin.addCases_right, j_last, lt_add_iff_pos_right, zero_lt_one,
              ↓reduceIte, hf, Bool.xor_true] at hco
            exact heq hco
      · rw [if_neg hall, if_neg]
        intro ho; apply hall; intro t
        refine Fin.addCases (fun r => ?_) (fun r => ?_) t
        · intro _; rw [ho]; simp only [i', bitJoin, Fin.addCases_left]
        · intro ht'
          have hr : r ≠ j_last := fun h => ht' (congrArg (Fin.natAdd u) h)
          have hlt : (r.val < k + 1) ↔ (r.val < k) := by
            have : r.val ≠ k := fun h => hr (Fin.ext h)
            omega
          rw [ho]; simp only [i', bitJoin, Fin.addCases_right, hlt]
  have hfull := hprefix u le_rfl out inp
  simpa [xorFunSlots] using hfull

/-- Fixed skeleton for implementing any basis permutation on `u` wires with `u` clean ancillas.
    Uses `5 * u` slots. -/
def permSkeleton (u : ℕ) : SlotSkeleton (u + u) :=
  (List.ofFn fun j : Fin u => Fin.natAdd u j) ++
  (List.ofFn fun j : Fin u => Fin.castAdd u j) ++
  ((List.finRange u).flatMap fun j => [Fin.natAdd u j, Fin.castAdd u j, Fin.natAdd u j])

lemma length_permSkeleton (u : ℕ) : (permSkeleton u).length = 5 * u := by
  simp [permSkeleton, List.length_flatMap]
  ring

/-- Lemma 2.2 (OpenAI Section 2): Any permutation `π` of `BitString u` is cleanly implemented on
    `u + u` wires by a filling of `permSkeleton u` (`5 * u` slots). -/
theorem exists_perm_filling {u : ℕ} (π : Equiv.Perm (BitString u)) :
    ∃ F : Filling (permSkeleton u),
      ∀ (x : BitString u) (out : BitString (u + u)),
        slotCircuitMatrix (fillSkeleton (permSkeleton u) F) out (bitJoin x (fun _ => false)) =
          if out = bitJoin (π x) (fun _ => false) then 1 else 0 := by
  classical
  let c1 : List (Slot (u + u)) := xorFunSlots π
  let swapRegFun : Fin (u + u) → Fin (u + u) := fun k =>
    if h : k.val < u then ⟨k.val + u, by omega⟩ else ⟨k.val - u, by have := k.isLt; omega⟩
  have hswap_inj : Function.Injective swapRegFun := by
    intro a b hab
    simp only [swapRegFun] at hab
    split_ifs at hab with ha hb hb
    · exact Fin.ext (by have := congrArg Fin.val hab; simp at this; omega)
    · have := congrArg Fin.val hab; simp at this; have := b.isLt; omega
    · have := congrArg Fin.val hab; simp at this; have := a.isLt; omega
    · exact Fin.ext (by have := congrArg Fin.val hab; simp at this; omega)
  let swapReg : Fin (u + u) ↪ Fin (u + u) := ⟨swapRegFun, hswap_inj⟩
  have hswap_cast : ∀ j : Fin u, swapReg (Fin.castAdd u j) = Fin.natAdd u j := fun j =>
    Fin.ext (by simp [swapReg, swapRegFun, j.isLt, add_comm])
  have hswap_nat : ∀ j : Fin u, swapReg (Fin.natAdd u j) = Fin.castAdd u j := fun j =>
    Fin.ext (by simp [swapReg, swapRegFun])
  let c2 : List (Slot (u + u)) := embedSlotCircuit swapReg (xorFunSlots π.symm)
  let c3 : List (Slot (u + u)) :=
    (List.finRange u).flatMap fun j =>
      swapSlots (Fin.castAdd u j) (Fin.natAdd u j) (by
        intro h; have := congrArg Fin.val h; simp at this; omega)
  let c : List (Slot (u + u)) := c1 ++ c2 ++ c3
  have hskel : slotSkeleton c = permSkeleton u := by
    simp only [c, c1, c2, c3, slotSkeleton, List.map_append, xorFunSlots, embedSlotCircuit,
      List.map_map, List.map_ofFn, List.map_flatMap, permSkeleton, swapSlots, cnotSlot]
    congr 2
    apply List.ext_getElem
    · simp
    · intro i h1 h2
      simp only [List.getElem_ofFn, Function.comp_apply, embedSlot]
      exact hswap_nat ⟨i, by rw [List.length_ofFn] at h1; exact h1⟩
  refine ⟨fun i => fillingOfSlotCircuit c (i.cast (by rw [hskel])), fun x out => ?_⟩
  have hfill : fillSkeleton (permSkeleton u)
      (fun i => fillingOfSlotCircuit c (i.cast (by rw [hskel]))) = c := by
    apply List.ext_getElem
    · simp [fillSkeleton, ← hskel, slotSkeleton]
    · intro i h1 h2
      have hi_perm : i < (permSkeleton u).length := by simpa [fillSkeleton] using h1
      have hi_skel : i < (slotSkeleton c).length := by simpa [slotSkeleton] using h2
      have hget : (permSkeleton u).get ⟨i, hi_perm⟩ = (c.get ⟨i, h2⟩).1 := by
        have hEq : (slotSkeleton c)[i]? = (permSkeleton u)[i]? := congrArg (fun l => l[i]?) hskel
        rw [List.getElem?_eq_getElem hi_skel, List.getElem?_eq_getElem hi_perm] at hEq
        have hEq' := Option.some.inj hEq
        simpa [slotSkeleton] using hEq'.symm
      simp only [fillSkeleton, fillingOfSlotCircuit, List.getElem_ofFn, List.get_eq_getElem,
        Fin.val_cast]
      exact Prod.ext (by simpa [List.get_eq_getElem] using hget) rfl
  rw [hfill]
  have hc1 : ∀ o, slotCircuitMatrix c1 o (bitJoin x (fun _ => false)) =
      if o = bitJoin x (π x) then 1 else 0 := by
    intro o; rw [slotCircuitMatrix_xorFunSlots]; simp
  have hc2 : ∀ o, slotCircuitMatrix c2 o (bitJoin x (π x)) =
      if o = bitJoin (fun _ => false) (π x) then 1 else 0 := by
    intro o
    have hsurj : ∀ k : Fin (u + u), k ∈ Set.range swapReg := by
      intro k; refine Fin.addCases (fun j => ⟨Fin.natAdd u j, hswap_nat j⟩)
        (fun j => ⟨Fin.castAdd u j, hswap_cast j⟩) k
    rw [slotCircuitMatrix_embedSlotCircuit, if_pos (fun k hk => absurd (hsurj k) hk),
      slotCircuitMatrix_xorFunSlots]
    have hcomp : ∀ (a b : BitString u), bitJoin a b ∘ swapReg = bitJoin b a := by
      intro a b; ext k; refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · simp only [Function.comp_apply, hswap_cast, bitJoin, Fin.addCases_left, Fin.addCases_right]
      · simp only [Function.comp_apply, hswap_nat, bitJoin, Fin.addCases_left, Fin.addCases_right]
    rw [hcomp x (π x)]
    have hiff : (o ∘ swapReg = bitJoin (π x) (fun _ => false)) ↔
        o = bitJoin (fun _ => false) (π x) := by
      constructor
      · intro h; ext k
        refine Fin.addCases (fun j => ?_) (fun j => ?_) k
        · have hj := congrFun h (Fin.natAdd u j)
          simp only [Function.comp_apply, hswap_nat, bitJoin, Fin.addCases_left,
            Fin.addCases_right] at hj ⊢
          exact hj
        · have hj := congrFun h (Fin.castAdd u j)
          simp only [Function.comp_apply, hswap_cast, bitJoin, Fin.addCases_left,
            Fin.addCases_right] at hj ⊢
          exact hj
      · intro h; rw [h, hcomp]
    have hxor : (fun j : Fin u => Bool.xor (x j) (π.symm (π x) j)) = fun _ => false := by
      ext j; simp
    rw [bitSplit_bitJoin]
    change (if o ∘ swapReg = bitJoin (π x) (fun j => Bool.xor (x j) (π.symm (π x) j)) then 1 else 0) = _
    rw [hxor]
    by_cases ho : o = bitJoin (fun _ => false) (π x)
    · rw [if_pos (hiff.mpr ho), if_pos ho]
    · rw [if_neg (mt hiff.mp ho), if_neg ho]
  have hc3 : ∀ o (a b : BitString u),
      slotCircuitMatrix c3 o (bitJoin a b) = if o = bitJoin b a then 1 else 0 := by
    intro o a b
    have hpref : ∀ (k : ℕ) (hk : k ≤ u) (o' : BitString (u + u)),
        slotCircuitMatrix ((List.ofFn fun j : Fin k => (⟨j.val, lt_of_lt_of_le j.isLt hk⟩ : Fin u)).flatMap
          fun j => swapSlots (Fin.castAdd u j) (Fin.natAdd u j) (by
            intro h; have := congrArg Fin.val h; simp at this; omega)) o' (bitJoin a b) =
        if o' = bitJoin (fun j : Fin u => if j.val < k then b j else a j)
                        (fun j : Fin u => if j.val < k then a j else b j) then 1 else 0 := by
      intro k
      induction k with
      | zero =>
        intro _ o'; simp [Matrix.one_apply]
      | succ k ih =>
        intro hk o'
        have hk' : k ≤ u := Nat.le_of_succ_le hk
        let j_last : Fin u := ⟨k, hk⟩
        have hne : Fin.castAdd u j_last ≠ Fin.natAdd u j_last := by
          intro h; have := congrArg Fin.val h; simp at this; omega
        have hsp : (List.ofFn fun j : Fin (k + 1) => (⟨j.val, lt_of_lt_of_le j.isLt hk⟩ : Fin u)) =
            (List.ofFn fun j : Fin k => (⟨j.val, lt_of_lt_of_le j.isLt hk'⟩ : Fin u)) ++ [j_last] := by
          rw [List.ofFn_succ', List.concat_eq_append]; rfl
        rw [hsp, List.flatMap_append, List.flatMap_singleton, slotCircuitMatrix_append,
          Matrix.mul_apply]
        simp_rw [ih hk']
        let mid : BitString (u + u) :=
          bitJoin (fun j : Fin u => if j.val < k then b j else a j)
                  (fun j : Fin u => if j.val < k then a j else b j)
        have hsum : (∑ y : BitString (u + u),
            slotCircuitMatrix (swapSlots (Fin.castAdd u j_last) (Fin.natAdd u j_last) hne) o' y *
            (if y = mid then 1 else 0)) =
            slotCircuitMatrix (swapSlots (Fin.castAdd u j_last) (Fin.natAdd u j_last) hne) o' mid := by
          rw [Finset.sum_eq_single mid]
          · simp
          · intro y _ hy; simp [hy]
          · intro h; exact absurd (Finset.mem_univ mid) h
        rw [hsum, slotCircuitMatrix_swapSlots]
        have hfn :
            Function.update (Function.update mid (Fin.castAdd u j_last) (mid (Fin.natAdd u j_last)))
              (Fin.natAdd u j_last) (mid (Fin.castAdd u j_last)) =
            bitJoin (fun j : Fin u => if j.val < k + 1 then b j else a j)
                    (fun j : Fin u => if j.val < k + 1 then a j else b j) := by
          ext t; refine Fin.addCases (fun r => ?_) (fun r => ?_) t
          · by_cases hr : r = j_last
            · subst hr
              simp only [Function.update_of_ne hne, Function.update_self, mid, bitJoin,
                Fin.addCases_left, Fin.addCases_right, j_last, lt_self_iff_false,
                lt_add_iff_pos_right, zero_lt_one, ↓reduceIte]
            · have h1 : Fin.castAdd u r ≠ Fin.natAdd u j_last := by
                intro h; have := congrArg Fin.val h; simp at this; omega
              have h2 : Fin.castAdd u r ≠ Fin.castAdd u j_last := fun h =>
                hr (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
              have hlt : (r.val < k + 1) ↔ (r.val < k) := by
                have : r.val ≠ k := fun h => hr (Fin.ext h); omega
              simp only [Function.update_of_ne h1, Function.update_of_ne h2, mid, bitJoin,
                Fin.addCases_left, hlt]
          · by_cases hr : r = j_last
            · subst hr
              simp only [Function.update_self, mid, bitJoin, Fin.addCases_left, Fin.addCases_right,
                j_last, lt_self_iff_false, lt_add_iff_pos_right, zero_lt_one, ↓reduceIte]
            · have h1 : Fin.natAdd u r ≠ Fin.natAdd u j_last := fun h =>
                hr (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
              have h2 : Fin.natAdd u r ≠ Fin.castAdd u j_last := by
                intro h; have := congrArg Fin.val h; simp at this; omega
              have hlt : (r.val < k + 1) ↔ (r.val < k) := by
                have : r.val ≠ k := fun h => hr (Fin.ext h); omega
              simp only [Function.update_of_ne h1, Function.update_of_ne h2, mid, bitJoin,
                Fin.addCases_right, hlt]
        rw [hfn]
    have hfr : List.finRange u = List.ofFn (fun j : Fin u => (⟨j.val, j.isLt⟩ : Fin u)) := by
      apply List.ext_getElem <;> simp
    have hfull := hpref u le_rfl o
    rw [show c3 = _ from by unfold c3; rw [hfr], hfull]
    have hfn : bitJoin (fun j : Fin u => if j.val < u then b j else a j)
                       (fun j : Fin u => if j.val < u then a j else b j) = bitJoin b a := by
      ext t; refine Fin.addCases (fun r => ?_) (fun r => ?_) t <;> simp [bitJoin, r.isLt]
    rw [hfn]
  have hsum_ite : ∀ (f : BitString (u + u) → ℂ) (y0 : BitString (u + u)),
      (∑ y : BitString (u + u), f y * (if y = y0 then 1 else 0)) = f y0 := by
    intro f y0
    rw [Finset.sum_eq_single y0]
    · simp
    · intro y _ hy; simp [hy]
    · intro h; exact absurd (Finset.mem_univ y0) h
  dsimp only [c]
  rw [slotCircuitMatrix_append, Matrix.mul_apply]
  have hc12 : ∀ o, slotCircuitMatrix (c1 ++ c2) o (bitJoin x (fun _ => false)) =
      if o = bitJoin (fun _ => false) (π x) then 1 else 0 := by
    intro o
    rw [slotCircuitMatrix_append, Matrix.mul_apply]
    simp_rw [hc1]
    rw [hsum_ite]
    exact hc2 o
  simp_rw [hc12]
  rw [hsum_ite]
  exact hc3 out (fun _ => false) (π x)

/-! ### Lemma 2.3 (OpenAI Section 2): Quantum Fourier Transform in `O(b)` slots -/

/-- Exact positive-phase QFT matrix on `b` qubits:
    `qftMatrix b z x = 2^(-b/2) * exp(2πi * x * z / 2^b)`. -/
def qftMatrix (b : ℕ) : QubitMatrix b :=
  fun z x =>
    ((Real.sqrt 2 : ℂ)⁻¹) ^ b *
      Complex.exp (2 * Real.pi * Complex.I * ((bitStringToNat x * bitStringToNat z : ℕ) : ℂ) /
        ((2 ^ b : ℕ) : ℂ))

/-- Bit-reversal permutation of `Fin b`: maps `j` to `b - 1 - j`. -/
def bitRevPerm (b : ℕ) : Equiv.Perm (Fin b) where
  toFun j := ⟨b - 1 - j.val, by omega⟩
  invFun j := ⟨b - 1 - j.val, by omega⟩
  left_inv j := Fin.ext (by dsimp only; omega)
  right_inv j := Fin.ext (by dsimp only; omega)

/-- Bit-reversed QFT circuit on `b` qubits using `b` slots.
    Output bit `j` holds Fourier bit `b - 1 - j`. -/
def qftBitRevCircuit : ∀ (b : ℕ), List (Slot b)
  | 0 => []
  | b + 1 =>
    let msbSlot : Slot (b + 1) :=
      (Fin.last b, fun x =>
        let xlo : ℕ := bitStringToNat (fun j : Fin b => x j.castSucc)
        let ph : ℂ := Complex.exp (2 * Real.pi * Complex.I * (xlo : ℂ) / ((2 ^ (b + 1) : ℕ) : ℂ))
        have hph : ‖ph‖ = 1 := by
          have heq : 2 * Real.pi * Complex.I * (xlo : ℂ) / ((2 ^ (b + 1) : ℕ) : ℂ) =
              ((2 * Real.pi * (xlo : ℝ) / ((2 ^ (b + 1) : ℕ) : ℝ) : ℝ) : ℂ) * Complex.I := by
            push_cast; ring
          change ‖Complex.exp _‖ = 1
          rw [heq, Complex.norm_exp_ofReal_mul_I]
        diagUnitary2 1 ph (by simp) hph * hadamard2)
    msbSlot :: embedSlotCircuit ⟨Fin.castSucc, Fin.castSucc_injective b⟩ (qftBitRevCircuit b)

lemma length_qftBitRevCircuit (b : ℕ) : (qftBitRevCircuit b).length = b := by
  induction b with
  | zero => rfl
  | succ b ih => simp [qftBitRevCircuit, ih]

lemma slotCircuitMatrix_qftBitRevCircuit (b : ℕ) (z x : BitString b) :
    slotCircuitMatrix (qftBitRevCircuit b) z x =
      qftMatrix b (z ∘ bitRevPerm b) x := by
  induction b with
  | zero =>
    have hzx : z = x := by ext j; exact Fin.elim0 j
    subst hzx
    simp [qftBitRevCircuit, qftMatrix, bitStringToNat]
  | succ b ih =>
    simp only [qftBitRevCircuit, slotCircuitMatrix_cons]
    rw [mul_slotMatrix_apply]
    let e : Fin b ↪ Fin (b + 1) := ⟨Fin.castSucc, Fin.castSucc_injective b⟩
    have hnotmem : ∀ k : Fin (b + 1), k ∉ Set.range e ↔ k = Fin.last b := by
      intro k
      refine Fin.lastCases ?_ (fun j => ?_) k
      · simp [e, Fin.castSucc_ne_last]
      · simp [e, Fin.castSucc_ne_last]
    have hterm : ∀ b0 : Bool,
        slotCircuitMatrix (embedSlotCircuit e (qftBitRevCircuit b)) z
          (Function.update x (Fin.last b) b0) =
        if z (Fin.last b) = b0 then
          qftMatrix b ((z ∘ e) ∘ bitRevPerm b) (x ∘ e)
        else 0 := by
      intro b0
      rw [slotCircuitMatrix_embedSlotCircuit]
      have hiff : (∀ k : Fin (b + 1), k ∉ Set.range e → z k = Function.update x (Fin.last b) b0 k) ↔
          z (Fin.last b) = b0 := by
        constructor
        · intro h
          have := h (Fin.last b) ((hnotmem (Fin.last b)).mpr rfl)
          simpa using this
        · intro h k hk
          rw [(hnotmem k).mp hk, Function.update_self]
          exact h
      by_cases hz : z (Fin.last b) = b0
      · rw [if_pos (hiff.mpr hz), if_pos hz, ih]
        congr 1; ext j; simp [e, Function.update, Fin.castSucc_ne_last]
      · rw [if_neg (mt hiff.mp hz), if_neg hz]
    rw [Fintype.sum_bool]
    dsimp only
    rw [hterm true, hterm false]
    have hxlo : (fun j : Fin b => (Function.update x (Fin.last b) false) j.castSucc) = x ∘ e := by
      ext j; simp [e, Function.update, Fin.castSucc_ne_last]
    have hcollapse : ∀ hph,
        (if z (Fin.last b) = true then qftMatrix b ((z ∘ e) ∘ bitRevPerm b) (x ∘ e) else 0) *
          (((diagUnitary2 1 (Complex.exp (2 * Real.pi * Complex.I *
            (bitStringToNat (fun j : Fin b => (Function.update x (Fin.last b) false) j.castSucc) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ))) (by simp) hph * hadamard2 : Matrix.unitaryGroup Bool ℂ) :
            Matrix Bool Bool ℂ) true (x (Fin.last b))) +
        (if z (Fin.last b) = false then qftMatrix b ((z ∘ e) ∘ bitRevPerm b) (x ∘ e) else 0) *
          (((diagUnitary2 1 (Complex.exp (2 * Real.pi * Complex.I *
            (bitStringToNat (fun j : Fin b => (Function.update x (Fin.last b) false) j.castSucc) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ))) (by simp) hph * hadamard2 : Matrix.unitaryGroup Bool ℂ) :
            Matrix Bool Bool ℂ) false (x (Fin.last b))) =
        qftMatrix b ((z ∘ e) ∘ bitRevPerm b) (x ∘ e) *
          ((Real.sqrt 2 : ℂ)⁻¹ *
            (if z (Fin.last b) then
              Complex.exp (2 * Real.pi * Complex.I * (bitStringToNat (x ∘ e) : ℂ) / ((2 ^ (b + 1) : ℕ) : ℂ)) *
                (if x (Fin.last b) then -1 else 1)
            else 1)) := by
      intro hph
      simp_rw [hxlo]
      cases hzb : z (Fin.last b) <;> cases hxb : x (Fin.last b)
      · simp [diagUnitary2, hadamard2, Matrix.mul_apply, Matrix.diagonal]
      · simp [diagUnitary2, hadamard2, Matrix.mul_apply, Matrix.diagonal]
      · simp only [Bool.false_eq_true, Bool.true_eq_false, ↓reduceIte, zero_mul, add_zero,
          Submonoid.coe_mul, diagUnitary2, hadamard2, Matrix.mul_apply, Fintype.sum_bool,
          Matrix.diagonal, Matrix.of_apply, Bool.and_false, mul_one, mul_zero, zero_add]
        ring
      · simp only [↓reduceIte, Bool.true_eq_false, Bool.false_eq_true, zero_mul, add_zero,
          Submonoid.coe_mul, diagUnitary2, hadamard2, Matrix.mul_apply, Fintype.sum_bool,
          Matrix.diagonal, Matrix.of_apply, Bool.and_true, mul_one, mul_zero, zero_add]
        ring
    rw [hcollapse _]
    have hx_split : bitStringToNat x =
        bitStringToNat (x ∘ e) + (if x (Fin.last b) then 2 ^ b else 0) := by
      rw [bitStringToNat, Fin.sum_univ_castSucc]
      simp [bitStringToNat, e]
    have hz_split : bitStringToNat (z ∘ bitRevPerm (b + 1)) =
        (if z (Fin.last b) then 1 else 0) + 2 * bitStringToNat ((z ∘ e) ∘ bitRevPerm b) := by
      rw [bitStringToNat, Fin.sum_univ_succ]
      have h0 : bitRevPerm (b + 1) 0 = Fin.last b := Fin.ext (by simp [bitRevPerm])
      have hs : ∀ j : Fin b, bitRevPerm (b + 1) j.succ = (bitRevPerm b j).castSucc := fun j =>
        Fin.ext (by simp [bitRevPerm]; omega)
      simp only [Function.comp_apply, h0, hs, Fin.val_zero, pow_zero, Fin.val_succ]
      congr 1
      rw [bitStringToNat, Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      by_cases h : z (bitRevPerm b j).castSucc = true <;> simp [h, e, pow_succ, mul_comm]
    unfold qftMatrix
    rw [hx_split, hz_split]
    have hpow : ((Real.sqrt 2 : ℂ)⁻¹) ^ (b + 1) = ((Real.sqrt 2 : ℂ)⁻¹) ^ b * (Real.sqrt 2 : ℂ)⁻¹ :=
      pow_succ _ _
    rw [hpow]
    have h_exp_pi : Complex.exp (2 * Real.pi * Complex.I * (1 / 2 : ℂ)) = -1 := by
      have : 2 * Real.pi * Complex.I * (1 / 2 : ℂ) = Real.pi * Complex.I := by ring
      rw [this, Complex.exp_pi_mul_I]
    have h_exp_int : ∀ m : ℕ, Complex.exp (2 * Real.pi * Complex.I * (m : ℂ)) = 1 := by
      intro m
      have : 2 * Real.pi * Complex.I * (m : ℂ) = (m : ℂ) * (2 * Real.pi * Complex.I) := by ring
      rw [this, Complex.exp_nat_mul, Complex.exp_two_pi_mul_I, one_pow]
    cases hzb : z (Fin.last b) <;> cases hxb : x (Fin.last b)
    · simp only [Bool.false_eq_true, ↓reduceIte, add_zero, zero_add, mul_one]
      have hexp :
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * (2 * bitStringToNat ((z ∘ e) ∘ bitRevPerm b)) : ℕ) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ) =
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ) /
            ((2 ^ b : ℕ) : ℂ) := by
        push_cast [pow_succ]; field_simp
      rw [hexp]; ring
    · simp only [Bool.false_eq_true, ↓reduceIte, zero_add, mul_one]
      have hexp :
          2 * Real.pi * Complex.I * (((bitStringToNat (x ∘ e) + 2 ^ b) * (2 * bitStringToNat ((z ∘ e) ∘ bitRevPerm b)) : ℕ) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ) =
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ) /
            ((2 ^ b : ℕ) : ℂ) +
          2 * Real.pi * Complex.I * ((bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ) := by
        push_cast [pow_succ]; field_simp; try ring
      rw [hexp, Complex.exp_add, h_exp_int]; ring
    · simp only [↓reduceIte, Bool.false_eq_true, add_zero, mul_one]
      have hexp :
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * (1 + 2 * bitStringToNat ((z ∘ e) ∘ bitRevPerm b)) : ℕ) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ) =
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ) /
            ((2 ^ b : ℕ) : ℂ) +
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) : ℕ) : ℂ) / ((2 ^ (b + 1) : ℕ) : ℂ) := by
        push_cast [pow_succ]; field_simp; try ring
      rw [hexp, Complex.exp_add]; ring
    · simp only [↓reduceIte]
      have hexp :
          2 * Real.pi * Complex.I * (((bitStringToNat (x ∘ e) + 2 ^ b) * (1 + 2 * bitStringToNat ((z ∘ e) ∘ bitRevPerm b)) : ℕ) : ℂ) /
            ((2 ^ (b + 1) : ℕ) : ℂ) =
          (2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) * bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ) /
            ((2 ^ b : ℕ) : ℂ) +
          2 * Real.pi * Complex.I * ((bitStringToNat (x ∘ e) : ℕ) : ℂ) / ((2 ^ (b + 1) : ℕ) : ℂ)) +
          (2 * Real.pi * Complex.I * (1 / 2 : ℂ) +
          2 * Real.pi * Complex.I * ((bitStringToNat ((z ∘ e) ∘ bitRevPerm b) : ℕ) : ℂ)) := by
        push_cast [pow_succ]; field_simp; try ring
      rw [hexp, Complex.exp_add, Complex.exp_add, Complex.exp_add, h_exp_pi, h_exp_int]; ring

/-- Swap circuit reversing the bit order of `b` wires, using `3 * (b / 2)` slots. -/
def bitRevSwapCircuit (b : ℕ) : List (Slot b) :=
  (List.finRange (b / 2)).flatMap fun j =>
    let a : Fin b := ⟨j.val, by omega⟩
    let c : Fin b := ⟨b - 1 - j.val, by omega⟩
    swapSlots a c (by intro h; have := congrArg Fin.val h; dsimp only [a, c] at this; omega)

lemma length_bitRevSwapCircuit (b : ℕ) : (bitRevSwapCircuit b).length ≤ 2 * b := by
  have : (bitRevSwapCircuit b).length = 3 * (b / 2) := by
    simp [bitRevSwapCircuit, List.length_flatMap, swapSlots]
    ring
  omega

lemma slotCircuitMatrix_bitRevSwapCircuit (b : ℕ) (out inp : BitString b) :
    slotCircuitMatrix (bitRevSwapCircuit b) out inp =
      if out = inp ∘ bitRevPerm b then 1 else 0 := by
  classical
  have hpref : ∀ (k : ℕ) (hk : k ≤ b / 2) (o : BitString b),
      slotCircuitMatrix ((List.ofFn fun j : Fin k => (⟨j.val, lt_of_lt_of_le j.isLt hk⟩ : Fin (b / 2))).flatMap
        fun j =>
          let a : Fin b := ⟨j.val, by omega⟩
          let c : Fin b := ⟨b - 1 - j.val, by omega⟩
          swapSlots a c (by intro h; have := congrArg Fin.val h; dsimp only [a, c] at this; omega)) o inp =
      if o = (fun t : Fin b =>
        if t.val < k ∨ b - k ≤ t.val then inp (bitRevPerm b t) else inp t) then 1 else 0 := by
    intro k
    induction k with
    | zero =>
      intro _ o
      simp only [List.ofFn_zero, List.flatMap_nil, slotCircuitMatrix_nil, Matrix.one_apply]
      have hfn : (fun t : Fin b => if t.val < 0 ∨ b - 0 ≤ t.val then inp (bitRevPerm b t) else inp t) = inp := by
        ext t
        have h1 : ¬ t.val < 0 := Nat.not_lt_zero _
        have h2 : ¬ b - 0 ≤ t.val := by have := t.isLt; omega
        simp [h1, h2]
      rw [hfn]
    | succ k ih =>
      intro hk o
      have hk' : k ≤ b / 2 := Nat.le_of_succ_le hk
      let j_last : Fin (b / 2) := ⟨k, hk⟩
      let a : Fin b := ⟨k, by omega⟩
      let c : Fin b := ⟨b - 1 - k, by omega⟩
      have hac : a ≠ c := by intro h; have := congrArg Fin.val h; dsimp only [a, c] at this; omega
      have hsp : (List.ofFn fun j : Fin (k + 1) => (⟨j.val, lt_of_lt_of_le j.isLt hk⟩ : Fin (b / 2))) =
          (List.ofFn fun j : Fin k => (⟨j.val, lt_of_lt_of_le j.isLt hk'⟩ : Fin (b / 2))) ++ [j_last] := by
        rw [List.ofFn_succ', List.concat_eq_append]; rfl
      rw [hsp, List.flatMap_append, List.flatMap_singleton, slotCircuitMatrix_append, Matrix.mul_apply]
      simp_rw [ih hk']
      let mid : BitString b := fun t => if t.val < k ∨ b - k ≤ t.val then inp (bitRevPerm b t) else inp t
      have hsum : (∑ y : BitString b,
          slotCircuitMatrix (swapSlots a c hac) o y * (if y = mid then 1 else 0)) =
          slotCircuitMatrix (swapSlots a c hac) o mid := by
        rw [Finset.sum_eq_single mid]
        · simp
        · intro y _ hy; simp [hy]
        · intro h; exact absurd (Finset.mem_univ mid) h
      rw [hsum, slotCircuitMatrix_swapSlots]
      have hfn :
          Function.update (Function.update mid a (mid c)) c (mid a) =
          fun t : Fin b => if t.val < k + 1 ∨ b - (k + 1) ≤ t.val then inp (bitRevPerm b t) else inp t := by
        ext t
        have ha_mid : ¬ (a.val < k ∨ b - k ≤ a.val) := by dsimp only [a]; omega
        have hc_mid : ¬ (c.val < k ∨ b - k ≤ c.val) := by dsimp only [c]; omega
        by_cases hta : t = a
        · subst hta
          have hrev : bitRevPerm b a = c := Fin.ext (by simp [bitRevPerm, a, c])
          have ha_lt : a.val < k + 1 := by dsimp only [a]; omega
          simp only [Function.update_of_ne hac, Function.update_self, mid, ha_mid, hc_mid, hrev,
            ha_lt, true_or, ↓reduceIte]
        · by_cases htc : t = c
          · subst htc
            have h1 : b - (k + 1) ≤ c.val := by dsimp only [c]; omega
            have hrev : bitRevPerm b c = a := Fin.ext (by simp [bitRevPerm, a, c]; omega)
            simp only [Function.update_self, mid, ha_mid, hc_mid, h1, or_true, hrev, ↓reduceIte]
          · have hiff : (t.val < k + 1 ∨ b - (k + 1) ≤ t.val) ↔ (t.val < k ∨ b - k ≤ t.val) := by
              have h1 : t.val ≠ k := fun h => hta (Fin.ext h)
              have h2 : t.val ≠ b - 1 - k := fun h => htc (Fin.ext h)
              have := t.isLt
              omega
            simp only [Function.update_of_ne htc, Function.update_of_ne hta, mid, hiff]
      rw [hfn]
  have hfr : List.finRange (b / 2) =
      List.ofFn (fun j : Fin (b / 2) => (⟨j.val, j.isLt⟩ : Fin (b / 2))) := by
    apply List.ext_getElem <;> simp
  have hfull := hpref (b / 2) le_rfl out
  rw [show bitRevSwapCircuit b = _ from by unfold bitRevSwapCircuit; rw [hfr]]
  rw [hfull]
  have hfn : (fun t : Fin b => if t.val < b / 2 ∨ b - b / 2 ≤ t.val then inp (bitRevPerm b t) else inp t) =
      inp ∘ bitRevPerm b := by
    ext t
    by_cases h : t.val < b / 2 ∨ b - b / 2 ≤ t.val
    · simp only [h, ↓reduceIte, Function.comp_apply]
    · simp only [h, ↓reduceIte, Function.comp_apply]
      have ht := t.isLt
      have hmid : bitRevPerm b t = t := Fin.ext (by
        change b - 1 - t.val = t.val
        push_neg at h; omega)
      rw [hmid]
  rw [hfn]

/-- Full QFT slot circuit on `b` qubits: bit-reversed QFT followed by bit-reversal swaps.
    Length is `≤ 3 * b`. -/
def qftSlotCircuit (b : ℕ) : List (Slot b) :=
  qftBitRevCircuit b ++ bitRevSwapCircuit b

lemma length_qftSlotCircuit (b : ℕ) : (qftSlotCircuit b).length ≤ 3 * b := by
  simp only [qftSlotCircuit, List.length_append, length_qftBitRevCircuit]
  have := length_bitRevSwapCircuit b
  omega

lemma slotCircuitMatrix_qftSlotCircuit (b : ℕ) :
    slotCircuitMatrix (qftSlotCircuit b) = qftMatrix b := by
  ext z x
  rw [qftSlotCircuit, slotCircuitMatrix_append, Matrix.mul_apply]
  simp_rw [slotCircuitMatrix_bitRevSwapCircuit]
  have hinv : ∀ j : Fin b, bitRevPerm b (bitRevPerm b j) = j := fun j =>
    (bitRevPerm b).left_inv j
  have hsum : ∀ y : BitString b,
      (if z = y ∘ bitRevPerm b then (1 : ℂ) else 0) * slotCircuitMatrix (qftBitRevCircuit b) y x =
      if y = z ∘ bitRevPerm b then slotCircuitMatrix (qftBitRevCircuit b) y x else 0 := by
    intro y
    have hiff : z = y ∘ bitRevPerm b ↔ y = z ∘ bitRevPerm b := by
      constructor <;> intro h <;> ext j
      · have := congrFun h (bitRevPerm b j)
        simpa [hinv] using this.symm
      · have := congrFun h (bitRevPerm b j)
        simpa [hinv] using this.symm
    by_cases h1 : z = y ∘ bitRevPerm b
    · rw [if_pos h1, if_pos (hiff.mp h1), one_mul]
    · rw [if_neg h1, if_neg (mt hiff.mpr h1), zero_mul]
  simp_rw [hsum]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, slotCircuitMatrix_qftBitRevCircuit]
  congr 1
  ext j; simp [hinv]

/-- Product of `m` QFTs on `m * b` qubits (acting on each `b`-qubit block independently),
    using `≤ 3 * m * b` slots. -/
def multiQftSlotCircuit (m b : ℕ) : List (Slot (m * b)) :=
  (List.finRange m).flatMap fun k =>
    embedSlotCircuit
      ⟨fun j : Fin b => finProdFinEquiv (k, j),
        fun j1 j2 h => (Prod.mk.inj (finProdFinEquiv.injective h)).2⟩
      (qftSlotCircuit b)

lemma length_multiQftSlotCircuit (m b : ℕ) :
    (multiQftSlotCircuit m b).length ≤ 3 * m * b := by
  simp only [multiQftSlotCircuit, List.length_flatMap, length_embedSlotCircuit]
  have hsum : (List.map (fun _ : Fin m => (qftSlotCircuit b).length) (List.finRange m)).sum =
      m * (qftSlotCircuit b).length := by
    rw [List.map_const', List.sum_replicate, List.length_finRange, smul_eq_mul]
  rw [hsum]
  calc m * (qftSlotCircuit b).length
      ≤ m * (3 * b) := Nat.mul_le_mul_left m (length_qftSlotCircuit b)
    _ = 3 * m * b := by ring

lemma slotCircuitMatrix_multiQftSlotCircuit (m b : ℕ) (z x : BitString (m * b)) :
    slotCircuitMatrix (multiQftSlotCircuit m b) z x =
      ∏ k : Fin m,
        qftMatrix b (fun j => z (finProdFinEquiv (k, j))) (fun j => x (finProdFinEquiv (k, j))) := by
  classical
  have hpref : ∀ (r : ℕ) (hr : r ≤ m) (o i : BitString (m * b)),
      slotCircuitMatrix
        ((List.ofFn fun k : Fin r => (⟨k.val, lt_of_lt_of_le k.isLt hr⟩ : Fin m)).flatMap fun k =>
          embedSlotCircuit
            ⟨fun j : Fin b => finProdFinEquiv (k, j),
              fun j1 j2 h => (Prod.mk.inj (finProdFinEquiv.injective h)).2⟩
            (qftSlotCircuit b)) o i =
      if ∀ (k : Fin m), r ≤ k.val → ∀ j : Fin b,
          o (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j)) then
        ∏ k : Fin r,
          qftMatrix b (fun j => o (finProdFinEquiv (⟨k.val, lt_of_lt_of_le k.isLt hr⟩, j)))
                      (fun j => i (finProdFinEquiv (⟨k.val, lt_of_lt_of_le k.isLt hr⟩, j)))
      else 0 := by
    intro r
    induction r with
    | zero =>
      intro _ o i
      simp only [List.ofFn_zero, List.flatMap_nil, slotCircuitMatrix_nil, Matrix.one_apply,
        Finset.univ_eq_empty, Finset.prod_empty, Nat.zero_le, forall_true_left]
      have hiff : o = i ↔ ∀ (k : Fin m) (j : Fin b), o (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j)) := by
        constructor
        · intro h _ _; rw [h]
        · intro h; ext t
          obtain ⟨⟨k, j⟩, rfl⟩ := finProdFinEquiv.surjective t
          exact h k j
      simp [hiff]
    | succ r ih =>
      intro hr o i
      have hr' : r ≤ m := Nat.le_of_succ_le hr
      let k_last : Fin m := ⟨r, hr⟩
      let e_last : Fin b ↪ Fin (m * b) :=
        ⟨fun j => finProdFinEquiv (k_last, j),
          fun j1 j2 h => (Prod.mk.inj (finProdFinEquiv.injective h)).2⟩
      have hsp : (List.ofFn fun k : Fin (r + 1) => (⟨k.val, lt_of_lt_of_le k.isLt hr⟩ : Fin m)) =
          (List.ofFn fun k : Fin r => (⟨k.val, lt_of_lt_of_le k.isLt hr'⟩ : Fin m)) ++ [k_last] := by
        rw [List.ofFn_succ', List.concat_eq_append]; rfl
      rw [hsp, List.flatMap_append, List.flatMap_singleton, slotCircuitMatrix_append, Matrix.mul_apply]
      simp_rw [slotCircuitMatrix_embedSlotCircuit, slotCircuitMatrix_qftSlotCircuit, ih hr']
      by_cases hrest : ∀ (k : Fin m), r + 1 ≤ k.val → ∀ j : Fin b,
          o (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j))
      · rw [if_pos hrest]
        let y0 : BitString (m * b) := fun t =>
          let kj := finProdFinEquiv.symm t
          if kj.1.val < r then o t else i t
        have hy0_eval : ∀ (k : Fin m) (j : Fin b),
            y0 (finProdFinEquiv (k, j)) = if k.val < r then o (finProdFinEquiv (k, j)) else i (finProdFinEquiv (k, j)) := by
          intro k j; simp only [y0, Equiv.symm_apply_apply]
        rw [Finset.sum_eq_single y0]
        · have hy0_out : ∀ t : Fin (m * b), t ∉ Set.range e_last → o t = y0 t := by
            intro t ht
            obtain ⟨⟨k, j⟩, rfl⟩ := finProdFinEquiv.surjective t
            have hkne : k ≠ k_last := fun h => ht ⟨j, by subst h; rfl⟩
            rw [hy0_eval]
            by_cases hkr : k.val < r
            · simp [hkr]
            · simp only [hkr, ↓reduceIte]
              have hge : r + 1 ≤ k.val := by
                have : k.val ≠ r := fun h => hkne (Fin.ext h); omega
              exact hrest k hge j
          have hy0_in : ∀ (k : Fin m), r ≤ k.val → ∀ j : Fin b,
              y0 (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j)) := by
            intro k hk j
            rw [hy0_eval, if_neg (not_lt.mpr hk)]
          rw [if_pos hy0_out, if_pos hy0_in, Fin.prod_univ_castSucc, mul_comm]
          congr 1
          · refine Finset.prod_congr rfl fun k _ => ?_
            have hkeq : (⟨k.val, lt_of_lt_of_le k.isLt hr'⟩ : Fin m) =
                ⟨k.castSucc.val, lt_of_lt_of_le k.castSucc.isLt hr⟩ := Fin.ext rfl
            congr 1
            ext j
            rw [hy0_eval ⟨k.val, lt_of_lt_of_le k.isLt hr'⟩ j, if_pos k.isLt, hkeq]
          · congr 1
            ext j
            change y0 (finProdFinEquiv (k_last, j)) = i (finProdFinEquiv (⟨r, hr⟩, j))
            rw [hy0_eval k_last j]
            simp [k_last]
        · intro y _ hyne
          by_cases h1 : ∀ t : Fin (m * b), t ∉ Set.range e_last → o t = y t
          · by_cases h2 : ∀ (k : Fin m), r ≤ k.val → ∀ j : Fin b,
                y (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j))
            · exfalso; apply hyne; ext t
              obtain ⟨⟨k, j⟩, rfl⟩ := finProdFinEquiv.surjective t
              rw [hy0_eval]
              by_cases hkr : k.val < r
              · rw [if_pos hkr]
                have hnot : finProdFinEquiv (k, j) ∉ Set.range e_last := by
                  rintro ⟨j', hj'⟩
                  have := (Prod.mk.inj (finProdFinEquiv.injective hj')).1
                  have := congrArg Fin.val this; simp [k_last] at this; omega
                exact (h1 _ hnot).symm
              · rw [if_neg hkr]
                exact h2 k (not_lt.mp hkr) j
            · rw [if_neg h2, mul_zero]
          · rw [if_neg h1, zero_mul]
        · intro hy0; exact absurd (Finset.mem_univ y0) hy0
      · rw [if_neg hrest]
        refine Finset.sum_eq_zero fun y _ => ?_
        by_cases h1 : ∀ t : Fin (m * b), t ∉ Set.range e_last → o t = y t
        · by_cases h2 : ∀ (k : Fin m), r ≤ k.val → ∀ j : Fin b,
              y (finProdFinEquiv (k, j)) = i (finProdFinEquiv (k, j))
          · exfalso; apply hrest; intro k hk j
            have hnot : finProdFinEquiv (k, j) ∉ Set.range e_last := by
              rintro ⟨j', hj'⟩
              have := (Prod.mk.inj (finProdFinEquiv.injective hj')).1
              have := congrArg Fin.val this; simp [k_last] at this; omega
            rw [h1 _ hnot, h2 k (Nat.le_of_succ_le hk) j]
          · rw [if_neg h2, mul_zero]
        · rw [if_neg h1, zero_mul]
  have hfr : List.finRange m = List.ofFn (fun k : Fin m => (⟨k.val, k.isLt⟩ : Fin m)) := by
    apply List.ext_getElem <;> simp
  have hfull := hpref m le_rfl z x
  rw [show multiQftSlotCircuit m b = _ from by unfold multiQftSlotCircuit; rw [hfr]]
  rw [hfull, if_pos (fun k hk => absurd hk (not_le.mpr k.isLt))]

end

end QuantumMassProduction

end Bundle_SlotLib

/-! ==========================================================================
    Module: PC1063.Exactification
    ========================================================================== -/

section Bundle_Exactification

open Filter
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator ComplexInnerProductSpace

namespace QuantumMassProduction

noncomputable section

/-! ### Part 1: Compactness of unitary group and slot fillings -/

lemma isCompact_unitaryGroup (α : Type*) [Fintype α] [DecidableEq α] :
    IsCompact (Matrix.unitaryGroup α ℂ : Set (Matrix α α ℂ)) := by
  have hbox : IsCompact ((Metric.closedBall (0 : ℂ) 1).matrix : Set (Matrix α α ℂ)) :=
    (isCompact_closedBall (0 : ℂ) 1).matrix
  have hcont : Continuous (fun A : Matrix α α ℂ => A * Aᴴ) := by
    refine continuous_matrix fun i j => ?_
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply]
    refine continuous_finsetSum _ fun k _ => ?_
    exact (continuous_id.matrix_elem i k).mul (continuous_star.comp (continuous_id.matrix_elem j k))
  have hclosed : IsClosed (Matrix.unitaryGroup α ℂ : Set (Matrix α α ℂ)) := by
    have heq : (Matrix.unitaryGroup α ℂ : Set (Matrix α α ℂ)) =
        (fun A : Matrix α α ℂ => A * Aᴴ) ⁻¹' {1} := by
      ext A
      simp [Set.mem_preimage, Set.mem_singleton_iff, Matrix.mem_unitaryGroup_iff,
        Matrix.star_eq_conjTranspose]
    rw [heq]
    exact isClosed_singleton.preimage hcont
  refine hbox.of_isClosed_subset hclosed fun U hU i j => ?_
  simp only [Metric.mem_closedBall, dist_zero_right]
  exact entry_norm_bound_of_unitary hU i j

instance instCompactSpaceUnitaryGroup (α : Type*) [Fintype α] [DecidableEq α] :
    CompactSpace (Matrix.unitaryGroup α ℂ) :=
  isCompact_iff_compactSpace.mp (isCompact_unitaryGroup α)

lemma continuous_slotMatrix {w : ℕ} (q : Fin w) :
    Continuous (fun tbl : SlotTable w => slotMatrix (q, tbl)) := by
  classical
  refine continuous_matrix fun out inp => ?_
  by_cases h : ∀ j : Fin w, j ≠ q → out j = inp j
  · have heq : (fun tbl : SlotTable w => slotMatrix (q, tbl) out inp) =
        fun tbl => ((tbl (Function.update inp q false) : Matrix Bool Bool ℂ) (out q) (inp q)) := by
      funext tbl; unfold slotMatrix; exact ite_eq_left_iff.mpr fun hn => absurd h hn
    rw [heq]
    have h1 : Continuous (fun tbl : SlotTable w => tbl (Function.update inp q false)) :=
      continuous_apply _
    have h2 : Continuous (fun U : Matrix.unitaryGroup Bool ℂ => (U : Matrix Bool Bool ℂ)) :=
      continuous_subtype_val
    exact (h2.comp h1).matrix_elem (out q) (inp q)
  · have heq : (fun tbl : SlotTable w => slotMatrix (q, tbl) out inp) = fun _ => 0 := by
      funext tbl; unfold slotMatrix; exact ite_eq_right_iff.mpr fun hp => absurd hp h
    rw [heq]
    exact continuous_const

lemma continuous_matrix_mul {α β γ : Type*} [Fintype β] :
    Continuous (fun p : Matrix α β ℂ × Matrix β γ ℂ => p.1 * p.2) := by
  refine continuous_matrix fun i j => ?_
  simp only [Matrix.mul_apply]
  refine continuous_finsetSum _ fun k _ => ?_
  exact (continuous_fst.matrix_elem i k).mul (continuous_snd.matrix_elem k j)

lemma continuous_slotCircuitMatrix_fill {w : ℕ} (skel : SlotSkeleton w) :
    Continuous (fun F : Filling skel => slotCircuitMatrix (fillSkeleton skel F)) := by
  induction skel with
  | nil =>
    have : (fun F : Filling ([] : SlotSkeleton w) => slotCircuitMatrix (fillSkeleton [] F)) =
        fun _ => 1 := by
      funext F; simp [fillSkeleton]
    rw [this]; exact continuous_const
  | cons q rest ih =>
    have hcons : ∀ F : Filling (q :: rest),
        fillSkeleton (q :: rest) F =
          (q, F ⟨0, by simp⟩) :: fillSkeleton rest (fun i => F i.succ) := by
      intro F
      apply List.ext_getElem
      · simp [fillSkeleton]
      · intro i h1 h2
        cases i <;> simp [fillSkeleton]
    have heq : (fun F : Filling (q :: rest) => slotCircuitMatrix (fillSkeleton (q :: rest) F)) =
        fun F => slotCircuitMatrix (fillSkeleton rest (fun i => F i.succ)) *
          slotMatrix (q, F ⟨0, by simp⟩) := by
      funext F; rw [hcons, slotCircuitMatrix_cons]
    rw [heq]
    have h1 : Continuous (fun F : Filling (q :: rest) =>
        slotCircuitMatrix (fillSkeleton rest (fun i => F i.succ))) :=
      ih.comp (continuous_pi fun i => continuous_apply i.succ)
    have h2 : Continuous (fun F : Filling (q :: rest) => slotMatrix (q, F ⟨0, by simp⟩)) :=
      (continuous_slotMatrix q).comp
        (continuous_apply (⟨0, by simp⟩ : Fin (q :: rest).length))
    exact continuous_matrix_mul.comp (h1.prodMk h2)

lemma continuous_zeroCompression {n a : ℕ} :
    Continuous (fun A : QubitMatrix (n + a) => zeroCompression A) := by
  refine continuous_matrix fun out inp => ?_
  exact continuous_id.matrix_elem _ _

/-! ### Part 2: Finite-dimensional SVD via `Matrix.IsHermitian.spectral_theorem` -/

lemma exists_svd {α : Type*} [Fintype α] [DecidableEq α] (H : Matrix α α ℂ) :
    ∃ (L R : Matrix.unitaryGroup α ℂ) (σ : α → ℝ),
      (∀ i, 0 ≤ σ i) ∧
      H = (L : Matrix α α ℂ) * Matrix.diagonal (fun i => (σ i : ℂ)) * (R : Matrix α α ℂ)ᴴ := by
  classical
  let A : Matrix α α ℂ := Hᴴ * H
  have hA : A.IsHermitian := Matrix.isHermitian_conjTranspose_mul_self H
  let R : Matrix.unitaryGroup α ℂ := hA.eigenvectorUnitary
  let ev : α → ℝ := hA.eigenvalues
  let M : Matrix α α ℂ := H * (R : Matrix α α ℂ)
  have hR_left : (R : Matrix α α ℂ)ᴴ * (R : Matrix α α ℂ) = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp R.2
  have hR_right : (R : Matrix α α ℂ) * (R : Matrix α α ℂ)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp R.2
  have hR_diag : (R : Matrix α α ℂ)ᴴ * A * (R : Matrix α α ℂ) =
      Matrix.diagonal (RCLike.ofReal ∘ ev) := by
    have hspec : A = (R : Matrix α α ℂ) * Matrix.diagonal (RCLike.ofReal ∘ ev) *
        (R : Matrix α α ℂ)ᴴ := by
      simpa [R, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose] using
        hA.spectral_theorem
    calc (R : Matrix α α ℂ)ᴴ * A * (R : Matrix α α ℂ)
        = ((R : Matrix α α ℂ)ᴴ * (R : Matrix α α ℂ)) *
            Matrix.diagonal (RCLike.ofReal ∘ ev) *
            ((R : Matrix α α ℂ)ᴴ * (R : Matrix α α ℂ)) := by
          rw [hspec]; simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (RCLike.ofReal ∘ ev) := by rw [hR_left, Matrix.one_mul, Matrix.mul_one]
  have hMHM_ev : Mᴴ * M = Matrix.diagonal (fun i => (ev i : ℂ)) := by
    calc Mᴴ * M = (R : Matrix α α ℂ)ᴴ * A * (R : Matrix α α ℂ) := by
          simp [M, A, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      _ = Matrix.diagonal (RCLike.ofReal ∘ ev) := hR_diag
      _ = Matrix.diagonal (fun i => (ev i : ℂ)) := by
          congr 1
  have hev_nonneg : ∀ i : α, 0 ≤ ev i := by
    intro i
    have hdiag := congrFun (congrFun hMHM_ev i) i
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq] at hdiag
    have hsum_eq : ((∑ r : α, ‖M r i‖ ^ 2 : ℝ) : ℂ) = (ev i : ℂ) := by
      rw [← hdiag, Complex.ofReal_sum]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [Complex.ofReal_pow, Complex.star_def, Complex.conj_mul']
    have hre := Complex.ofReal_injective hsum_eq
    rw [← hre]
    exact Finset.sum_nonneg fun r _ => sq_nonneg _
  let σ : α → ℝ := fun i => Real.sqrt (ev i)
  have hσ_nonneg : ∀ i, 0 ≤ σ i := fun i => Real.sqrt_nonneg _
  have hσ_sq : ∀ i, σ i ^ 2 = ev i := fun i => Real.sq_sqrt (hev_nonneg i)
  have hMHM : Mᴴ * M = Matrix.diagonal (fun i => ((σ i ^ 2 : ℝ) : ℂ)) := by
    rw [hMHM_ev]; congr 1; funext i; simp [hσ_sq]
  -- Define normalized columns for indices with σ i > 0
  let s : Set α := {i : α | 0 < σ i}
  let v : α → EuclideanSpace ℂ α := fun i =>
    WithLp.toLp 2 (fun r => (σ i : ℂ)⁻¹ * M r i)
  have hv_ortho : Orthonormal ℂ (s.domRestrict v) := by
    rw [orthonormal_iff_ite]
    intro ⟨i, hi⟩ ⟨j, hj⟩
    simp only [Set.domRestrict_apply, v, PiLp.inner_apply, RCLike.inner_apply]
    have hinner :
        (∑ r : α, ((σ j : ℂ)⁻¹ * M r j) * (starRingEnd ℂ) ((σ i : ℂ)⁻¹ * M r i)) =
        (σ j : ℂ)⁻¹ * star (σ i : ℂ)⁻¹ * (Mᴴ * M) i j := by
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Finset.mul_sum]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [← Complex.star_def, star_mul']
      ring
    rw [hinner, hMHM]
    have hsi : (σ i : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt hi)
    by_cases hij : i = j
    · subst hij
      simp only [Subtype.mk.injEq, ↓reduceIte, Matrix.diagonal_apply_eq, Complex.star_def,
        Complex.conj_ofReal, map_inv₀]
      push_cast
      field_simp [hsi]
    · have hne : (⟨i, hi⟩ : s) ≠ ⟨j, hj⟩ := fun h => hij (congrArg Subtype.val h)
      simp [hne, hij]
  have hcard : Module.finrank ℂ (EuclideanSpace ℂ α) = Fintype.card α := finrank_euclideanSpace
  obtain ⟨b, hb⟩ := hv_ortho.exists_orthonormalBasis_extension_of_card_eq hcard
  -- Let L be the matrix whose j-th column is b j
  let Lmat : Matrix α α ℂ := Matrix.of fun r j => (b j).ofLp r
  have hL_unitary : Lmat ∈ Matrix.unitaryGroup α ℂ := by
    rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose]
    ext i j
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Lmat, Matrix.of_apply,
      Matrix.one_apply]
    have horth := b.orthonormal
    rw [orthonormal_iff_ite] at horth
    have hij := horth i j
    simp only [PiLp.inner_apply, RCLike.inner_apply] at hij
    convert hij using 1
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [mul_comm, Complex.star_def]
  let L : Matrix.unitaryGroup α ℂ := ⟨Lmat, hL_unitary⟩
  refine ⟨L, R, σ, hσ_nonneg, ?_⟩
  -- Show L * diag(σ) = M = H * R, then multiply on right by Rᴴ
  have hLM : (L : Matrix α α ℂ) * Matrix.diagonal (fun i => (σ i : ℂ)) = M := by
    ext r j
    simp only [Matrix.mul_diagonal, L, Lmat, Matrix.of_apply]
    by_cases hpos : 0 < σ j
    · have hbj : b j = v j := hb j hpos
      rw [hbj]
      simp only [v]
      have hsj : (σ j : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt hpos)
      field_simp [hsj]
    · have hσ0 : σ j = 0 := le_antisymm (not_lt.mp hpos) (hσ_nonneg j)
      have hcol0 : ∑ r' : α, ‖M r' j‖ ^ 2 = 0 := by
        have hdiag := congrFun (congrFun hMHM j) j
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.diagonal_apply_eq, hσ0,
          ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, Complex.ofReal_zero] at hdiag
        have hsum_eq : ((∑ r' : α, ‖M r' j‖ ^ 2 : ℝ) : ℂ) = 0 := by
          rw [← hdiag]
          simp only [Complex.ofReal_sum, Complex.ofReal_pow]
          refine Finset.sum_congr rfl fun r' _ => ?_
          rw [Complex.star_def, Complex.conj_mul']
        exact Complex.ofReal_injective (by simpa using hsum_eq)
      have hMrj : M r j = 0 := by
        have hle : ‖M r j‖ ^ 2 ≤ ∑ r' : α, ‖M r' j‖ ^ 2 :=
          Finset.single_le_sum (f := fun r' => ‖M r' j‖ ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ r)
        have hsq0 : ‖M r j‖ ^ 2 = 0 := le_antisymm (by linarith) (sq_nonneg _)
        exact norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)
      simp [hσ0, hMrj]
  calc H = H * ((R : Matrix α α ℂ) * (R : Matrix α α ℂ)ᴴ) := by
        rw [hR_right, Matrix.mul_one]
    _ = M * (R : Matrix α α ℂ)ᴴ := by simp [M, Matrix.mul_assoc]
    _ = (L : Matrix α α ℂ) * Matrix.diagonal (fun i => (σ i : ℂ)) * (R : Matrix α α ℂ)ᴴ := by
        rw [hLM]

/-! ### Part 3: Bo Chen Lemma 1 (Convex Separation + Carathéodory) -/

lemma norm_entry_le_l2_opNorm {α β : Type*} [Fintype α] [Fintype β] [DecidableEq β]
    (A : Matrix α β ℂ) (i : α) (j : β) : ‖A i j‖ ≤ ‖A‖ := by
  let ej : β → ℂ := fun k => if k = j then 1 else 0
  have hle := (l2_opNorm_le_iff (norm_nonneg A)).mp le_rfl ej
  have hin : ∑ k : β, ‖ej k‖ ^ 2 = 1 := by
    rw [Finset.sum_eq_single j]
    · simp [ej]
    · intro k _ hkj; simp [ej, hkj]
    · intro hj; exact absurd (Finset.mem_univ j) hj
  have hmul : (A *ᵥ ej) i = A i j := by
    simp only [Matrix.mulVec, dotProduct, ej]
    rw [Finset.sum_eq_single j]
    · simp
    · intro k _ hkj; simp [hkj]
    · intro hj; exact absurd (Finset.mem_univ j) hj
  have hout : ‖A i j‖ ^ 2 ≤ ∑ r : α, ‖(A *ᵥ ej) r‖ ^ 2 := by
    rw [← hmul]
    exact Finset.single_le_sum (f := fun r => ‖(A *ᵥ ej) r‖ ^ 2)
      (fun _ _ => sq_nonneg _) (Finset.mem_univ i)
  rw [hin, mul_one] at hle
  have hsq : ‖A i j‖ ^ 2 ≤ ‖A‖ ^ 2 := hout.trans hle
  exact (sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)).mp hsq

/-- Bo Chen Lemma 1: If a fixed skeleton `skel : SlotSkeleton (n + a)` has zero-workspace blocks
    within operator distance `1/2` of every `n`-qubit unitary, then for every `U ∈ U(2^n)`,
    `U / 2` is a convex combination of at most `2^(2n + 2)` blocks of fillings of `skel`. -/
theorem exists_convex_decomp_half {n a : ℕ} (skel : SlotSkeleton (n + a))
    (happrox : ∀ V : Matrix.unitaryGroup (BitString n) ℂ,
      ∃ F : Filling skel,
        ‖zeroCompression (slotCircuitMatrix (fillSkeleton skel F)) - (V : QubitMatrix n)‖ ≤
          (1 : ℝ) / 2)
    (U : Matrix.unitaryGroup (BitString n) ℂ) :
    ∃ (p : BitString (2 * n + 2) → ℝ) (F : BitString (2 * n + 2) → Filling skel),
      (∀ j, 0 ≤ p j) ∧ (∑ j, p j = 1) ∧
      ∑ j : BitString (2 * n + 2),
        (p j : ℂ) • zeroCompression (slotCircuitMatrix (fillSkeleton skel (F j))) =
        ((1 : ℂ) / 2) • (U : QubitMatrix n) := by
  classical
  let φ : Filling skel → QubitMatrix n :=
    fun F => zeroCompression (slotCircuitMatrix (fillSkeleton skel F))
  let S : Set (QubitMatrix n) := Set.range φ
  let lab := 2 * n + 2
  -- Surjectivity of simplex combinations of length 2^(2n+2) onto convexHull ℝ S (Carathéodory)
  let comb : stdSimplex ℝ (BitString lab) × (BitString lab → Filling skel) → QubitMatrix n :=
    fun q => ∑ j : BitString lab, (q.1 : BitString lab → ℝ) j • φ (q.2 j)
  have hcard_le : Module.finrank ℝ (QubitMatrix n) + 1 ≤ 2 ^ lab := by
    have hfr : Module.finrank ℝ (QubitMatrix n) = 2 * (2 ^ n) ^ 2 := by
      have h1 : Module.finrank ℝ (QubitMatrix n) =
          Module.finrank ℝ ℂ * Module.finrank ℂ (QubitMatrix n) :=
        (Module.finrank_mul_finrank ℝ ℂ (QubitMatrix n)).symm
      have h2 : Module.finrank ℂ (QubitMatrix n) =
          Fintype.card (BitString n) * Fintype.card (BitString n) := by
        simp [QubitMatrix, Module.finrank_matrix]
      rw [h1, h2, Complex.finrank_real_complex]
      simp [BitString, sq]
    rw [hfr]
    have hpow : 2 ^ lab = 4 * (2 ^ n) ^ 2 := by
      dsimp only [lab]
      rw [pow_add, mul_comm 2 n, pow_mul]; ring
    have hpos : 1 ≤ (2 ^ n) ^ 2 := Nat.one_le_pow _ _ (by positivity)
    omega
  have hHull_eq : convexHull ℝ S = Set.range comb := by
    ext X
    constructor
    · intro hX
      rw [convexHull_eq_union] at hX
      simp only [Set.mem_iUnion] at hX
      rcases hX with ⟨t, htS, hAff, hXt⟩
      have ht_card : t.card ≤ 2 ^ lab := by
        have h1 : t.card ≤ Module.finrank ℝ (QubitMatrix n) + 1 := by
          by_cases hne : t.Nonempty
          · have hpos : 1 ≤ t.card := Finset.card_pos.mpr hne
            have hcard_t : Fintype.card ↥t = (t.card - 1) + 1 := by
              rw [Fintype.card_coe]; omega
            have h2 := hAff.finrank_vectorSpan hcard_t
            have hle : Module.finrank ℝ (vectorSpan ℝ (Set.range ((↑) : t → QubitMatrix n))) ≤
                Module.finrank ℝ (QubitMatrix n) := Submodule.finrank_le _
            omega
          · rw [Finset.not_nonempty_iff_eq_empty.mp hne]; simp
        exact h1.trans hcard_le
      rw [Finset.convexHull_eq] at hXt
      rcases hXt with ⟨w, hw0, hw1, hwsum⟩
      -- Embed t into BitString lab
      let eT : t ↪ BitString lab :=
        (t.equivFin.toEmbedding.trans (Fin.castLEEmb ht_card)).trans
          (bitStringEquivFin lab).symm.toEmbedding
      -- Choose preimage filling for each element of t
      have hpre : ∀ x : t, ∃ f : Filling skel, φ f = x.1 := fun x => htS x.2
      choose f_of hf_of using hpre
      let F0 : Filling skel := fun _ _ => 1
      let p : BitString lab → ℝ := fun j =>
        if h : ∃ x : t, eT x = j then w h.choose else 0
      let F : BitString lab → Filling skel := fun j =>
        if h : ∃ x : t, eT x = j then f_of h.choose else F0
      have hp0 : ∀ j, 0 ≤ p j := by
        intro j; dsimp only [p]; split_ifs with h
        · exact hw0 h.choose.1 h.choose.2
        · exact le_rfl
      have hp_eq : ∀ x : t, p (eT x) = w x.1 := by
        intro x
        have hex : ∃ y : t, eT y = eT x := ⟨x, rfl⟩
        simp only [p, hex, ↓reduceDIte]
        have heq : hex.choose = x := eT.injective hex.choose_spec
        rw [heq]
      have hF_eq : ∀ x : t, φ (F (eT x)) = x.1 := by
        intro x
        have hex : ∃ y : t, eT y = eT x := ⟨x, rfl⟩
        simp only [F, hex, ↓reduceDIte]
        have heq : hex.choose = x := eT.injective hex.choose_spec
        rw [heq, hf_of x]
      have hp1 : ∑ j : BitString lab, p j = 1 := by
        rw [← hw1]
        have hsub : (∑ j : BitString lab, p j) = ∑ j ∈ Finset.univ.image eT, p j := by
          symm; refine Finset.sum_subset (Finset.subset_univ _) fun j _ hj => ?_
          dsimp only [p]
          have hnot : ¬ ∃ x : t, eT x = j := by
            rintro ⟨x, rfl⟩; exact hj (Finset.mem_image_of_mem eT (Finset.mem_univ x))
          rw [dite_eq_right_iff.mpr (fun h => absurd h hnot)]
        rw [hsub, Finset.sum_image (fun a _ b _ h => eT.injective h)]
        simp_rw [hp_eq]
        exact Finset.sum_coe_sort t w
      have hcomb : ∑ j : BitString lab, p j • φ (F j) = X := by
        rw [← hwsum]
        have hsub : (∑ j : BitString lab, p j • φ (F j)) =
            ∑ j ∈ Finset.univ.image eT, p j • φ (F j) := by
          symm; refine Finset.sum_subset (Finset.subset_univ _) fun j _ hj => ?_
          have hnot : ¬ ∃ x : t, eT x = j := by
            rintro ⟨x, rfl⟩; exact hj (Finset.mem_image_of_mem eT (Finset.mem_univ x))
          have hp0j : p j = 0 := by
            dsimp only [p]; exact dite_eq_right_iff.mpr (fun h => absurd h hnot)
          rw [hp0j, zero_smul]
        rw [hsub, Finset.sum_image (fun a _ b _ h => eT.injective h)]
        simp_rw [hp_eq, hF_eq]
        rw [t.centerMass_eq_of_sum_1 id hw1]
        exact Finset.sum_coe_sort t (fun x => w x • x)
      exact ⟨(⟨p, ⟨hp0, hp1⟩⟩, F), hcomb⟩
    · rintro ⟨⟨⟨p, hp0, hp1⟩, F⟩, rfl⟩
      exact (convex_convexHull ℝ S).sum_mem (fun j _ => hp0 j) hp1
        (fun j _ => subset_convexHull ℝ S ⟨F j, rfl⟩)
  -- Compactness and closedness of convexHull ℝ S
  have hcont_φ : Continuous φ :=
    continuous_zeroCompression.comp (continuous_slotCircuitMatrix_fill skel)
  have hcont_comb : Continuous comb := by
    refine continuous_finsetSum _ fun j _ => ?_
    have h1 : Continuous (fun q : stdSimplex ℝ (BitString lab) × (BitString lab → Filling skel) =>
        (q.1 : BitString lab → ℝ) j) :=
      (continuous_apply j).comp (continuous_subtype_val.comp continuous_fst)
    have h2 : Continuous (fun q : stdSimplex ℝ (BitString lab) × (BitString lab → Filling skel) =>
        φ (q.2 j)) :=
      hcont_φ.comp ((continuous_apply j).comp continuous_snd)
    exact h1.smul h2
  have : CompactSpace (stdSimplex ℝ (BitString lab)) :=
    isCompact_iff_compactSpace.mp (isCompact_stdSimplex ℝ (BitString lab))
  have hHull_compact : IsCompact (convexHull ℝ S) := by
    rw [hHull_eq]
    exact isCompact_range hcont_comb
  have hHull_closed : IsClosed (convexHull ℝ S) := hHull_compact.isClosed
  -- Show (1/2 : ℝ) • U ∈ convexHull ℝ S by Hahn-Banach separation
  have hmem : ((1 / 2 : ℝ) • (U : QubitMatrix n)) ∈ convexHull ℝ S := by
    by_contra hnotmem
    obtain ⟨f, u, hfu, hfb⟩ :=
      geometric_hahn_banach_point_closed (convex_convexHull ℝ S) hHull_closed hnotmem
    -- Represent (-f) as X ↦ (trace (Hᴴ * X)).re
    let g : QubitMatrix n →ₗ[ℝ] ℝ := -f.toLinearMap
    let H : QubitMatrix n := fun i j =>
      ⟨g (Matrix.single i j (1 : ℂ)), g (Matrix.single i j Complex.I)⟩
    have hg_eq : ∀ X : QubitMatrix n, g X = (Matrix.trace (Hᴴ * X)).re := by
      intro X
      have hX_decomp : X = ∑ i : BitString n, ∑ j : BitString n,
          ((X i j).re • Matrix.single i j (1 : ℂ) + (X i j).im • Matrix.single i j Complex.I) := by
        ext r c
        simp only [Matrix.sum_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.single_apply,
          Complex.real_smul]
        rw [Finset.sum_eq_single r]
        · rw [Finset.sum_eq_single c]
          · simp [Complex.re_add_im]
          · intro j _ hjc; simp [hjc]
          · intro hc; exact absurd (Finset.mem_univ c) hc
        · intro i _ hir
          refine Finset.sum_eq_zero fun j _ => ?_
          simp [hir]
        · intro hr; exact absurd (Finset.mem_univ r) hr
      conv_lhs => rw [hX_decomp]
      simp only [map_sum, map_add, LinearMap.map_smul, smul_eq_mul]
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Complex.re_sum, Complex.mul_re, Complex.star_def, Complex.conj_re, Complex.conj_im,
        neg_mul, sub_neg_eq_add]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      simp [H, mul_comm]
    -- Apply SVD to H = L * diag(σ) * Rᴴ
    obtain ⟨L, R, σ, hσ_nonneg, hSVD⟩ := exists_svd H
    let W : Matrix.unitaryGroup (BitString n) ℂ := L * R⁻¹
    have hW_coe : (W : QubitMatrix n) = (L : QubitMatrix n) * (R : QubitMatrix n)ᴴ := by
      simp [W, Matrix.star_eq_conjTranspose]
    have hg_bound : ∀ X : QubitMatrix n, g X ≤ (∑ i, σ i) * ‖X‖ := by
      intro X
      rw [hg_eq, hSVD]
      let Y : QubitMatrix n := (L : QubitMatrix n)ᴴ * X * (R : QubitMatrix n)
      have htr : Matrix.trace (((L : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
          (R : QubitMatrix n)ᴴ)ᴴ * X) =
          Matrix.trace (Matrix.diagonal (fun i => (σ i : ℂ)) * Y) := by
        have h1 : ((L : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
            (R : QubitMatrix n)ᴴ)ᴴ =
            (R : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) * (L : QubitMatrix n)ᴴ := by
          simp only [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
            Matrix.diagonal_conjTranspose, Matrix.mul_assoc]
          congr 2
          ext i j; by_cases hij : i = j <;> simp [hij]
        rw [h1]
        calc Matrix.trace ((R : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
              (L : QubitMatrix n)ᴴ * X)
            = Matrix.trace ((R : QubitMatrix n) *
                (Matrix.diagonal (fun i => (σ i : ℂ)) * ((L : QubitMatrix n)ᴴ * X))) := by
              simp only [Matrix.mul_assoc]
          _ = Matrix.trace ((Matrix.diagonal (fun i => (σ i : ℂ)) * ((L : QubitMatrix n)ᴴ * X)) *
                (R : QubitMatrix n)) := Matrix.trace_mul_comm _ _
          _ = Matrix.trace (Matrix.diagonal (fun i => (σ i : ℂ)) * Y) := by
              simp [Y, Matrix.mul_assoc]
      rw [htr]
      simp only [Matrix.trace, Matrix.diag, Matrix.diagonal_mul, Complex.re_sum,
        Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      have hY_norm : ‖Y‖ = ‖X‖ := by
        simp only [Y]
        rw [l2_opNorm_mul_unitary_right _ R.2, ← Matrix.star_eq_conjTranspose,
          l2_opNorm_mul_unitary_left (Unitary.star_mem L.2)]
      calc ∑ i : BitString n, σ i * (Y i i).re
          ≤ ∑ i : BitString n, σ i * ‖Y‖ := by
            refine Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left ?_ (hσ_nonneg i)
            exact (Complex.re_le_norm (Y i i)).trans (norm_entry_le_l2_opNorm Y i i)
        _ = (∑ i, σ i) * ‖X‖ := by rw [← Finset.sum_mul, hY_norm]
    have hg_W : g (W : QubitMatrix n) = ∑ i, σ i := by
      rw [hg_eq, hSVD, hW_coe]
      have hLL : (L : QubitMatrix n)ᴴ * (L : QubitMatrix n) = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp L.2
      have hRR : (R : QubitMatrix n)ᴴ * (R : QubitMatrix n) = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp R.2
      have h1 : ((L : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
          (R : QubitMatrix n)ᴴ)ᴴ * ((L : QubitMatrix n) * (R : QubitMatrix n)ᴴ) =
          (R : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) * (R : QubitMatrix n)ᴴ := by
        have hdiagH : (Matrix.diagonal (fun i => (σ i : ℂ)))ᴴ =
            Matrix.diagonal (fun i => (σ i : ℂ)) := by
          ext i j; by_cases hij : i = j <;> simp [hij, Ne.symm]
        calc ((L : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
              (R : QubitMatrix n)ᴴ)ᴴ * ((L : QubitMatrix n) * (R : QubitMatrix n)ᴴ)
            = (R : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) *
              ((L : QubitMatrix n)ᴴ * (L : QubitMatrix n)) * (R : QubitMatrix n)ᴴ := by
              simp [Matrix.conjTranspose_mul, hdiagH, Matrix.mul_assoc]
          _ = (R : QubitMatrix n) * Matrix.diagonal (fun i => (σ i : ℂ)) * (R : QubitMatrix n)ᴴ := by
              rw [hLL, Matrix.mul_one]
      rw [h1, Matrix.trace_mul_cycle, hRR, Matrix.one_mul]
      simp [Matrix.trace, Matrix.diag]
    -- Pick approximating filling for W
    obtain ⟨Fw, hFw⟩ := happrox W
    have hB_mem : φ Fw ∈ convexHull ℝ S := subset_convexHull ℝ S ⟨Fw, rfl⟩
    have hg_B_lt : g (φ Fw) < g ((1 / 2 : ℝ) • (U : QubitMatrix n)) := by
      have h1 := hfb (φ Fw) hB_mem
      have h2 : -f (φ Fw) < -u := neg_lt_neg h1
      have h3 : -u < -f ((1 / 2 : ℝ) • (U : QubitMatrix n)) := neg_lt_neg hfu
      exact h2.trans h3
    have hdiff : g (W : QubitMatrix n) - g (φ Fw) ≤ ((1 : ℝ) / 2) * ∑ i, σ i := by
      rw [← map_sub]
      calc g ((W : QubitMatrix n) - φ Fw)
          ≤ (∑ i, σ i) * ‖(W : QubitMatrix n) - φ Fw‖ := hg_bound _
        _ = (∑ i, σ i) * ‖φ Fw - (W : QubitMatrix n)‖ := by rw [norm_sub_rev]
        _ ≤ (∑ i, σ i) * ((1 : ℝ) / 2) :=
            mul_le_mul_of_nonneg_left hFw (Finset.sum_nonneg fun i _ => hσ_nonneg i)
        _ = ((1 : ℝ) / 2) * ∑ i, σ i := mul_comm _ _
    have hg_U : g ((1 / 2 : ℝ) • (U : QubitMatrix n)) ≤ ((1 : ℝ) / 2) * ∑ i, σ i := by
      rw [LinearMap.map_smul, smul_eq_mul]
      have hU_le : g (U : QubitMatrix n) ≤ ∑ i, σ i := by
        calc g (U : QubitMatrix n) ≤ (∑ i, σ i) * ‖(U : QubitMatrix n)‖ := hg_bound _
          _ ≤ (∑ i, σ i) * 1 :=
              mul_le_mul_of_nonneg_left (l2_opNorm_unitary_le_one U.2)
                (Finset.sum_nonneg fun i _ => hσ_nonneg i)
          _ = ∑ i, σ i := mul_one _
      linarith
    linarith
  -- Extract convex combination from hHull_eq
  rw [hHull_eq] at hmem
  rcases hmem with ⟨⟨⟨p, hp0, hp1⟩, F⟩, hEq⟩
  refine ⟨p, F, hp0, hp1, ?_⟩
  ext i j
  have h : (∑ x : BitString lab, (p x : ℝ) • φ (F x)) i j = ((1 / 2 : ℝ) • (U : QubitMatrix n)) i j :=
    congrFun (congrFun hEq i) j
  simpa [φ, Matrix.sum_apply, Matrix.smul_apply, Complex.real_smul, smul_eq_mul] using h

/-! ### Part 4: Bo Chen Lemma 2 (Exact One-Step Oblivious Amplitude Amplification) -/

/-- Bo Chen Lemmas 1 & 2 combined: If a fixed skeleton `skel : SlotSkeleton (n + a)` approximates
    every `n`-qubit unitary within operator norm `1/2` via zero-workspace compression, then every
    `U ∈ U(2^n)` is EXACTLY cleanly implemented by a slot circuit on `n + (a + (2 * n + 2))` wires
    with at most `3 * (skel.length + 4 * n + 4) + 2` slots. -/
theorem exact_clean_slot_of_approx_skeleton
    {n a : ℕ} (skel : SlotSkeleton (n + a))
    (happrox : ∀ V : Matrix.unitaryGroup (BitString n) ℂ,
      ∃ F : Filling skel,
        ‖zeroCompression (slotCircuitMatrix (fillSkeleton skel F)) - (V : QubitMatrix n)‖ ≤
          (1 : ℝ) / 2)
    (U : Matrix.unitaryGroup (BitString n) ℂ) :
    ∃ c : List (Slot (n + (a + (2 * n + 2)))),
      c.length ≤ 3 * (skel.length + 4 * n + 4) + 2 ∧
      cleanImplementsSlot c (U : QubitMatrix n) := by
  classical
  let lab := 2 * n + 2
  have hlab_pos : 1 ≤ lab := by omega
  let W_tot := n + (a + lab)
  have hW_pos : 0 < W_tot := by omega
  obtain ⟨p, F, hp0, hp1, hdecomp⟩ := exists_convex_decomp_half skel happrox U
  -- 1. Prepare P |0^lab⟩ = ∑_j √(p j) |j⟩ on the last `lab` wires
  let amp : BitString lab → ℂ := fun j => (Real.sqrt (p j) : ℂ)
  have hamp_norm : ∑ j : BitString lab, ‖amp j‖ ^ 2 = 1 := by
    simp only [amp, Complex.norm_real, Real.norm_eq_abs, sq_abs]
    simp_rw [Real.sq_sqrt (hp0 _)]
    exact hp1
  obtain ⟨Fp, hFp⟩ := exists_statePrep_filling hlab_pos amp hamp_norm
  let P_small : List (Slot lab) := fillSkeleton (statePrepSkeleton lab) Fp
  let eLab : Fin lab ↪ Fin W_tot :=
    ⟨fun k => Fin.natAdd n (Fin.natAdd a k), fun x y h =>
      Fin.ext (by have := congrArg Fin.val h; simp at this; omega)⟩
  have heLab : ∀ k : Fin lab, eLab k = Fin.natAdd n (Fin.natAdd a k) := fun _ => rfl
  let P_circ : List (Slot W_tot) := embedSlotCircuit eLab P_small
  -- 2. Controlled circuit A_ctrl = ∑_j |j⟩⟨j| ⊗ A_j acting on first `n + a` wires controlled on last `lab` wires
  -- Reorder `lab + (n + a)` → `n + (a + lab)` via injection `eCtrl`
  let eCtrlFun : Fin (lab + (n + a)) → Fin W_tot :=
    Fin.addCases
      (fun k => Fin.natAdd n (Fin.natAdd a k))
      (Fin.addCases (fun i => Fin.castAdd (a + lab) i) (fun j => Fin.natAdd n (Fin.castAdd lab j)))
  have heCtrl_inj : Function.Injective eCtrlFun := by
    intro x y
    refine Fin.addCases (fun x1 => ?_) (fun x2 => ?_) x <;>
      refine Fin.addCases (fun y1 => ?_) (fun y2 => ?_) y
    · intro hxy
      have := congrArg Fin.val hxy
      simp [eCtrlFun] at this
      exact congrArg (Fin.castAdd (n + a)) (Fin.ext (by omega))
    · refine Fin.addCases (fun y21 => ?_) (fun y22 => ?_) y2
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
    · refine Fin.addCases (fun x21 => ?_) (fun x22 => ?_) x2
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
    · refine Fin.addCases (fun x21 => ?_) (fun x22 => ?_) x2 <;>
        refine Fin.addCases (fun y21 => ?_) (fun y22 => ?_) y2
      · intro hxy; have := congrArg Fin.val hxy; simp [eCtrlFun] at this
        exact congrArg (fun z => Fin.natAdd lab (Fin.castAdd a z)) (Fin.ext (by omega))
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
      · intro hxy; exfalso; have := congrArg Fin.val hxy; simp [eCtrlFun] at this; omega
      · intro hxy; have := congrArg Fin.val hxy; simp [eCtrlFun] at this
        exact congrArg (fun z => Fin.natAdd lab (Fin.natAdd n z)) (Fin.ext (by omega))
  let eCtrl : Fin (lab + (n + a)) ↪ Fin W_tot := ⟨eCtrlFun, heCtrl_inj⟩
  have heCtrl_surj : ∀ k : Fin W_tot, k ∈ Set.range eCtrl := by
    intro k
    refine Fin.addCases (fun i => ⟨Fin.natAdd lab (Fin.castAdd a i), by simp [eCtrl, eCtrlFun]⟩)
      (fun r => Fin.addCases
        (fun j => ⟨Fin.natAdd lab (Fin.natAdd n j), by simp [eCtrl, eCtrlFun]⟩)
        (fun l => ⟨Fin.castAdd (n + a) l, by simp [eCtrl, eCtrlFun]⟩) r) k
  let Actrl_circ : List (Slot W_tot) := embedSlotCircuit eCtrl (ctrlSlotCircuit skel F)
  -- 3. Combine W_circ = P_circ ++ Actrl_circ ++ adjointSlotCircuit P_circ
  let W_circ : List (Slot W_tot) := P_circ ++ Actrl_circ ++ adjointSlotCircuit P_circ
  let W_mat : QubitMatrix W_tot := slotCircuitMatrix W_circ
  have hW_unitary : W_mat ∈ Matrix.unitaryGroup (BitString W_tot) ℂ :=
    slotCircuitMatrix_mem_unitaryGroup W_circ
  -- Verify zeroCompression W_mat = (1/2) • U
  have hW_block : zeroCompression (a := a + lab) W_mat = ((1 : ℂ) / 2) • (U : QubitMatrix n) := by
    -- Helper to split a W_tot string into (na : BitString (n+a), l : BitString lab)
    let join3 (x : BitString n) (y : BitString a) (l : BitString lab) : BitString W_tot :=
      bitJoin x (bitJoin y l)
    have hjoin0 : ∀ x : BitString n, bitJoin x (fun _ : Fin (a + lab) => false) =
        join3 x (fun _ => false) (fun _ => false) := by
      intro x; ext k
      refine Fin.addCases (fun i => by simp [join3, bitJoin])
        (fun r => Fin.addCases (fun j => by simp [join3, bitJoin])
          (fun l => by simp [join3, bitJoin]) r) k
    have hP_eval : ∀ (x : BitString n) (y : BitString a) (l : BitString lab) (o : BitString W_tot),
        slotCircuitMatrix P_circ o (join3 x y l) =
          if (fun i => o (Fin.castAdd (a + lab) i)) = x ∧
             (fun j => o (Fin.natAdd n (Fin.castAdd lab j))) = y then
            slotCircuitMatrix P_small (o ∘ eLab) l
          else 0 := by
      intro x y l o
      rw [slotCircuitMatrix_embedSlotCircuit]
      have hcond : (∀ k : Fin W_tot, k ∉ Set.range eLab → o k = join3 x y l k) ↔
          (fun i => o (Fin.castAdd (a + lab) i)) = x ∧
          (fun j => o (Fin.natAdd n (Fin.castAdd lab j))) = y := by
        constructor
        · intro h
          constructor
          · ext i
            have hnot : Fin.castAdd (a + lab) i ∉ Set.range eLab := by
              rintro ⟨k, hk⟩
              rw [heLab] at hk
              have := congrArg Fin.val hk; simp at this; omega
            simpa [join3, bitJoin] using h _ hnot
          · ext j
            have hnot : Fin.natAdd n (Fin.castAdd lab j) ∉ Set.range eLab := by
              rintro ⟨k, hk⟩
              rw [heLab] at hk
              have := congrArg Fin.val hk; simp at this; omega
            simpa [join3, bitJoin] using h _ hnot
        · rintro ⟨hx, hy⟩ k
          refine Fin.addCases (fun i hk => ?_)
            (fun r => Fin.addCases (fun j hk => ?_) (fun l' hk => ?_) r) k
          · simpa [join3, bitJoin] using congrFun hx i
          · simpa [join3, bitJoin] using congrFun hy j
          · exfalso; exact hk ⟨l', heLab l'⟩
      have hcomp : join3 x y l ∘ eLab = l := by
        ext k; simp [join3, bitJoin, heLab]
      rw [hcomp]
      by_cases hc : (fun i => o (Fin.castAdd (a + lab) i)) = x ∧
          (fun j => o (Fin.natAdd n (Fin.castAdd lab j))) = y
      · rw [ite_eq_left_iff.mpr (fun h => absurd (hcond.mpr hc) h),
          ite_eq_left_iff.mpr (fun h => absurd hc h)]
      · rw [ite_eq_right_iff.mpr (fun h => absurd (hcond.mp h) hc),
          ite_eq_right_iff.mpr (fun h => absurd h hc)]
    have hActrl_eval : ∀ (x1 x2 : BitString n) (y1 y2 : BitString a) (l1 l2 : BitString lab),
        slotCircuitMatrix Actrl_circ (join3 x1 y1 l1) (join3 x2 y2 l2) =
          if l1 = l2 then
            slotCircuitMatrix (fillSkeleton skel (F l1)) (bitJoin x1 y1) (bitJoin x2 y2)
          else 0 := by
      intro x1 x2 y1 y2 l1 l2
      rw [slotCircuitMatrix_embedSlotCircuit,
        ite_eq_left_iff.mpr (fun h => absurd (fun k hk => absurd (heCtrl_surj k) hk) h)]
      have hcomp : ∀ x y l, join3 x y l ∘ eCtrl = bitJoin l (bitJoin x y) := by
        intro x y l; ext k
        refine Fin.addCases (fun l' => by simp [eCtrl, eCtrlFun, join3, bitJoin])
          (fun r => Fin.addCases (fun i => by simp [eCtrl, eCtrlFun, join3, bitJoin])
            (fun j => by simp [eCtrl, eCtrlFun, join3, bitJoin]) r) k
      rw [hcomp, hcomp, slotCircuitMatrix_ctrlSlotCircuit]
    ext out inp
    unfold zeroCompression
    rw [hjoin0 out, hjoin0 inp]
    dsimp only [W_mat, W_circ]
    rw [slotCircuitMatrix_append, slotCircuitMatrix_append, slotCircuitMatrix_adjoint]
    rw [Matrix.mul_apply]
    -- Collapse outer sum over intermediate state `z1` after P† (only `z1 = join3 out 0 l` survives)
    have houter : ∀ z : BitString W_tot,
        (slotCircuitMatrix P_circ)ᴴ (join3 out (fun _ => false) (fun _ => false)) z =
          if (fun i => z (Fin.castAdd (a + lab) i)) = out ∧
             (fun j => z (Fin.natAdd n (Fin.castAdd lab j))) = fun _ => false then
            star (amp (z ∘ eLab))
          else 0 := by
      intro z
      rw [Matrix.conjTranspose_apply, hP_eval]
      have hiff : ((fun i => z (Fin.castAdd (a + lab) i)) = out ∧
          (fun j => z (Fin.natAdd n (Fin.castAdd lab j))) = fun _ => false) ↔
          ((fun i => z (Fin.castAdd (a + lab) i)) = out ∧
          (fun j => z (Fin.natAdd n (Fin.castAdd lab j))) = fun _ => false) := Iff.rfl
      split_ifs with h
      · rw [hFp (z ∘ eLab)]
      · simp
    simp_rw [houter]
    -- Sum over BitString W_tot via equiv (BitString n × BitString a × BitString lab)
    let e3 : (BitString n × BitString a × BitString lab) ≃ BitString W_tot :=
      { toFun := fun t => join3 t.1 t.2.1 t.2.2
        invFun := fun z => (fun i => z (Fin.castAdd (a + lab) i),
                            fun j => z (Fin.natAdd n (Fin.castAdd lab j)),
                            z ∘ eLab)
        left_inv := fun ⟨x, y, l⟩ => by
          ext <;> simp [join3, bitJoin, heLab]
        right_inv := fun z => by
          ext k
          refine Fin.addCases (fun i => by simp [join3, bitJoin])
            (fun r => Fin.addCases (fun j => by simp [join3, bitJoin])
              (fun l => by simp [join3, bitJoin, heLab]) r) k }
    rw [← e3.sum_comp]
    simp_rw [Fintype.sum_prod_type]
    rw [Finset.sum_eq_single out]
    · rw [Finset.sum_eq_single (fun _ => false)]
      · simp only [e3, Equiv.coe_fn_mk, join3, bitJoin, Fin.addCases_left, Fin.addCases_right,
          and_self, ↓reduceIte]
        have hcomp_l : ∀ l : BitString lab,
            (join3 out (fun _ => false) l) ∘ eLab = l := fun l => by
          ext k; simp [join3, bitJoin, heLab]
        have hinner : ∀ l : BitString lab,
            (slotCircuitMatrix Actrl_circ * slotCircuitMatrix P_circ)
              (join3 out (fun _ => false) l) (join3 inp (fun _ => false) (fun _ => false)) =
            slotCircuitMatrix (fillSkeleton skel (F l))
              (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false)) * amp l := by
          intro l
          rw [Matrix.mul_apply, ← e3.sum_comp]
          simp_rw [Fintype.sum_prod_type]
          simp_rw [hP_eval]
          rw [Finset.sum_eq_single inp]
          · rw [Finset.sum_eq_single (fun _ => false)]
            · rw [Finset.sum_eq_single l]
              · simp only [e3, Equiv.coe_fn_mk, join3, bitJoin, Fin.addCases_left,
                  Fin.addCases_right, and_self, ↓reduceIte]
                rw [hActrl_eval, ite_eq_left_iff.mpr (fun h => absurd rfl h)]
                have hcl : (join3 inp (fun _ => false) l) ∘ eLab = l := by
                  ext k; simp [join3, bitJoin, heLab]
                rw [hcl, hFp l]
              · intro l' _ hl'
                simp only [e3, Equiv.coe_fn_mk]
                rw [hActrl_eval, ite_eq_right_iff.mpr (fun h => absurd h hl'.symm), zero_mul]
              · intro hl; exact absurd (Finset.mem_univ l) hl
            · intro y _ hy
              refine Finset.sum_eq_zero fun l' _ => ?_
              have hne : (fun j => join3 inp y l' (Fin.natAdd n (Fin.castAdd lab j))) ≠
                  fun _ => false := by
                intro h; apply hy; ext j; simpa [join3, bitJoin] using congrFun h j
              simp [e3, hne]
            · intro h; exact absurd (Finset.mem_univ _) h
          · intro x _ hx
            refine Finset.sum_eq_zero fun y _ => Finset.sum_eq_zero fun l' _ => ?_
            have hne : (fun i => join3 x y l' (Fin.castAdd (a + lab) i)) ≠ inp := by
              intro h; apply hx; ext i; simpa [join3, bitJoin] using congrFun h i
            simp [e3, hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        have hstep : ∑ l : BitString lab,
            star (amp ((join3 out (fun _ => false) l) ∘ eLab)) *
            (slotCircuitMatrix Actrl_circ * slotCircuitMatrix P_circ)
              (join3 out (fun _ => false) l) (join3 inp (fun _ => false) (fun _ => false)) =
            ∑ l : BitString lab,
              (p l : ℂ) * zeroCompression (slotCircuitMatrix (fillSkeleton skel (F l))) out inp := by
          refine Finset.sum_congr rfl fun l _ => ?_
          rw [hcomp_l l, hinner l]
          have hamp_sq : star (amp l) * amp l = (p l : ℂ) := by
            simp only [amp, Complex.star_def, Complex.conj_ofReal, ← Complex.ofReal_mul,
              Real.mul_self_sqrt (hp0 l)]
          unfold zeroCompression
          calc star (amp l) * (slotCircuitMatrix (fillSkeleton skel (F l))
                (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false)) * amp l)
              = (star (amp l) * amp l) * slotCircuitMatrix (fillSkeleton skel (F l))
                (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false)) := by ring
            _ = (p l : ℂ) * slotCircuitMatrix (fillSkeleton skel (F l))
                (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false)) := by rw [hamp_sq]
        have htarget := congrFun (congrFun hdecomp out) inp
        simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul] at htarget
        convert hstep.trans htarget using 1
      · intro y _ hy
        refine Finset.sum_eq_zero fun l _ => ?_
        have hne : (fun j => join3 out y l (Fin.natAdd n (Fin.castAdd lab j))) ≠ fun _ => false := by
          intro h; apply hy; ext j; simpa [join3, bitJoin] using congrFun h j
        simp [e3, hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro x _ hx
      refine Finset.sum_eq_zero fun y _ => Finset.sum_eq_zero fun l _ => ?_
      have hne : (fun i => join3 x y l (Fin.castAdd (a + lab) i)) ≠ out := by
        intro h; apply hx; ext i; simpa [join3, bitJoin] using congrFun h i
      simp [e3, hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- 4. One-step exact oblivious amplitude amplification:
  --    Q = W * R_plus * Wᴴ * R_minus * W
  let isZeroAnc : BitString W_tot → Prop :=
    fun x => ∀ j : Fin (a + lab), x (Fin.natAdd n j) = false
  let d_minus : BitString W_tot → ℂ := fun x => if isZeroAnc x then -1 else 1
  let d_plus : BitString W_tot → ℂ := fun x => if isZeroAnc x then 1 else -1
  have hd_minus : ∀ x, ‖d_minus x‖ = 1 := fun x => by dsimp only [d_minus]; split_ifs <;> simp
  have hd_plus : ∀ x, ‖d_plus x‖ = 1 := fun x => by dsimp only [d_plus]; split_ifs <;> simp
  let R_minus : Slot W_tot := diagSlot hW_pos d_minus hd_minus
  let R_plus : Slot W_tot := diagSlot hW_pos d_plus hd_plus
  -- Head acts first: Q_circ = W ++ [R_minus] ++ W† ++ [R_plus] ++ W
  -- Matrix = W * R_plus * Wᴴ * R_minus * W
  let Q_circ : List (Slot W_tot) :=
    W_circ ++ [R_minus] ++ adjointSlotCircuit W_circ ++ [R_plus] ++ W_circ
  refine ⟨Q_circ, ?_, ?_⟩
  · -- Slot count: 3 * (skel.length + 2 * lab) + 2 = 3 * (skel.length + 4*n + 4) + 2
    have hW_len : W_circ.length = skel.length + 4 * n + 4 := by
      simp only [W_circ, P_circ, Actrl_circ, P_small, adjointSlotCircuit, List.length_append,
        List.length_reverse, List.length_map, length_embedSlotCircuit, length_fillSkeleton,
        length_statePrepSkeleton, length_ctrlSlotCircuit, lab]
      omega
    simp only [Q_circ, adjointSlotCircuit, List.length_append, List.length_cons, List.length_nil,
      List.length_reverse, List.length_map, hW_len]
    omega
  · -- Verify cleanImplementsSlot Q_circ U
    -- Define isometry E : Matrix (BitString W_tot) (BitString n) ℂ
    let E : Matrix (BitString W_tot) (BitString n) ℂ :=
      Matrix.of fun out inp => if out = bitJoin inp (fun _ => false) then 1 else 0
    have hE_iso : Eᴴ * E = 1 := by
      ext x y
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, E, Matrix.of_apply, Matrix.one_apply]
      rw [Finset.sum_eq_single (bitJoin x (fun _ => false))]
      · by_cases hxy : x = y
        · subst hxy; simp
        · have hne : bitJoin x (fun _ : Fin (a + lab) => false) ≠ bitJoin y (fun _ => false) :=
            fun h => hxy (bitJoin_eq_iff.mp h).1
          simp [hxy, hne]
      · intro z _ hz; simp [hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hEE : E * Eᴴ = Matrix.diagonal (fun x : BitString W_tot => if isZeroAnc x then (1 : ℂ) else 0) := by
      ext x y
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, E, Matrix.of_apply]
      by_cases hxy : x = y
      · subst hxy
        simp only [Matrix.diagonal_apply_eq]
        by_cases hanc : isZeroAnc x
        · simp only [hanc, ↓reduceIte]
          let x0 : BitString n := (bitSplit x).1
          have hx_eq : x = bitJoin x0 (fun _ => false) := by
            ext k; refine Fin.addCases (fun i => by simp [x0, bitSplit, bitJoin])
              (fun j => by simp [bitJoin, hanc j]) k
          rw [Finset.sum_eq_single x0]
          · simp [hx_eq]
          · intro z _ hz
            have hne : x ≠ bitJoin z (fun _ => false) := by
              rw [hx_eq]; intro h; exact hz (bitJoin_eq_iff.mp h).1.symm
            simp [hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        · simp only [hanc, ↓reduceIte]
          refine Finset.sum_eq_zero fun z _ => ?_
          have hne : x ≠ bitJoin z (fun _ => false) := by
            intro h; apply hanc; intro j; rw [h]; simp [bitJoin]
          simp [hne]
      · rw [Matrix.diagonal_apply_ne _ hxy]
        refine Finset.sum_eq_zero fun z _ => ?_
        by_cases h1 : x = bitJoin z (fun _ => false)
        · have h2 : y ≠ bitJoin z (fun _ => false) := fun h2 => hxy (h1.trans h2.symm)
          simp [h2]
        · simp [h1]
    have hR_minus_mat : slotMatrix R_minus = 1 - (2 : ℂ) • (E * Eᴴ) := by
      rw [slotMatrix_diagSlot, hEE]
      ext x y
      by_cases hxy : x = y
      · subst hxy
        simp only [Matrix.diagonal_apply_eq, Matrix.sub_apply, Matrix.one_apply_eq,
          Matrix.smul_apply, smul_eq_mul, d_minus]
        split_ifs <;> ring
      · simp [Matrix.diagonal_apply_ne _ hxy, Matrix.one_apply_ne hxy]
    have hR_plus_mat : slotMatrix R_plus = (2 : ℂ) • (E * Eᴴ) - 1 := by
      rw [slotMatrix_diagSlot, hEE]
      ext x y
      by_cases hxy : x = y
      · subst hxy
        simp only [Matrix.diagonal_apply_eq, Matrix.sub_apply, Matrix.one_apply_eq,
          Matrix.smul_apply, smul_eq_mul, d_plus]
        split_ifs <;> ring
      · simp [Matrix.diagonal_apply_ne _ hxy, Matrix.one_apply_ne hxy]
    have hB_eq : Eᴴ * W_mat * E = ((1 : ℂ) / 2) • (U : QubitMatrix n) := by
      rw [← hW_block]
      ext out inp
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, E, Matrix.of_apply, zeroCompression]
      rw [Finset.sum_eq_single (bitJoin inp (fun _ => false))]
      · rw [Finset.sum_eq_single (bitJoin out (fun _ => false))]
        · simp
        · intro z _ hz; simp [hz]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro z _ hz; simp [hz]
      · intro h; exact absurd (Finset.mem_univ _) h
    let Q_mat : QubitMatrix W_tot := slotCircuitMatrix Q_circ
    have hQ_eq : Q_mat = W_mat * slotMatrix R_plus * W_matᴴ * slotMatrix R_minus * W_mat := by
      simp only [Q_mat, Q_circ, slotCircuitMatrix_append, slotCircuitMatrix_cons,
        slotCircuitMatrix_nil, Matrix.one_mul, slotCircuitMatrix_adjoint, W_mat, Matrix.mul_assoc]
    have hQ_block : Eᴴ * Q_mat * E = (U : QubitMatrix n) := by
      let B : QubitMatrix n := Eᴴ * W_mat * E
      have hWW : W_mat * W_matᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hW_unitary
      have hW_W : W_matᴴ * W_mat = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hW_unitary
      have halg : Eᴴ * Q_mat * E = (3 : ℂ) • B - (4 : ℂ) • (B * Bᴴ * B) := by
        rw [hQ_eq, hR_plus_mat, hR_minus_mat]
        have hBH : Bᴴ = Eᴴ * W_matᴴ * E := by
          simp [B, Matrix.conjTranspose_mul, Matrix.mul_assoc]
        -- Expand step by step
        have h1 : Eᴴ * (W_mat * ((2 : ℂ) • (E * Eᴴ) - 1) * W_matᴴ *
            (1 - (2 : ℂ) • (E * Eᴴ)) * W_mat) * E =
            (2 : ℂ) • (Eᴴ * W_mat * E * (Eᴴ * (W_matᴴ * W_mat) * E)) -
            (4 : ℂ) • ((Eᴴ * W_mat * E) * (Eᴴ * W_matᴴ * E) * (Eᴴ * W_mat * E)) -
            (Eᴴ * (W_mat * W_matᴴ) * W_mat * E) +
            (2 : ℂ) • ((Eᴴ * (W_mat * W_matᴴ) * E) * (Eᴴ * W_mat * E)) := by
          simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, Matrix.one_mul,
            Matrix.mul_smul, Matrix.smul_mul, smul_smul, Matrix.mul_assoc]
          ext i j
          simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
          ring
        rw [h1, hWW, hW_W]
        simp only [Matrix.mul_one, Matrix.one_mul, hE_iso]
        rw [← hBH]
        change (2 : ℂ) • B - (4 : ℂ) • (B * Bᴴ * B) - B + (2 : ℂ) • B =
            (3 : ℂ) • B - (4 : ℂ) • (B * Bᴴ * B)
        ext i j; simp; ring
      rw [halg]
      have hB : B = ((1 : ℂ) / 2) • (U : QubitMatrix n) := hB_eq
      rw [hB]
      have hU_mul : (U : QubitMatrix n) * (U : QubitMatrix n)ᴴ * (U : QubitMatrix n) =
          (U : QubitMatrix n) := by
        have hUU : (U : QubitMatrix n) * (U : QubitMatrix n)ᴴ = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp U.2
        rw [hUU, Matrix.one_mul]
      ext i j
      simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.conjTranspose_smul, Matrix.mul_smul,
        Matrix.smul_mul, hU_mul, star_div₀, star_one, star_ofNat, smul_eq_mul]
      ring
    -- Exact zeroCompression equality
    have hQ_zero : ∀ out inp : BitString n,
        Q_mat (bitJoin out (fun _ => false)) (bitJoin inp (fun _ => false)) = (U : QubitMatrix n) out inp := by
      intro out inp
      have h := congrFun (congrFun hQ_block out) inp
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, E, Matrix.of_apply] at h
      rw [Finset.sum_eq_single (bitJoin inp (fun _ => false))] at h
      · rw [Finset.sum_eq_single (bitJoin out (fun _ => false))] at h
        · simpa using h
        · intro z _ hz; simp [hz]
        · intro h'; exact absurd (Finset.mem_univ _) h'
      · intro z _ hz; simp [hz]
      · intro h'; exact absurd (Finset.mem_univ _) h'
    -- Exact cleanup: unitarity of Q_mat and U forces all nonzero-ancilla amplitudes to 0
    have hQ_unitary : Q_mat ∈ Matrix.unitaryGroup (BitString W_tot) ℂ :=
      slotCircuitMatrix_mem_unitaryGroup Q_circ
    intro inp out
    by_cases hanc : isZeroAnc out
    · simp only [isZeroAnc] at hanc
      simp only [hanc, implies_true, ↓reduceIte]
      have hout_eq : out = bitJoin (fun j => out (Fin.castAdd (a + lab) j)) (fun _ => false) := by
        ext k; refine Fin.addCases (fun i => by simp [bitJoin, lab])
          (fun j => by simp [bitJoin, lab, hanc j]) k
      conv_lhs => rw [hout_eq]
      exact hQ_zero _ inp
    · have hanc' : ¬ ∀ j : Fin (a + (2 * n + 2)), out (Fin.natAdd n j) = false := hanc
      simp only [hanc', ↓reduceIte]
      -- Total squared norm of column `bitJoin inp 0` of Q_mat is 1
      have hcol_Q : ∑ z : BitString W_tot, ‖Q_mat z (bitJoin inp (fun _ => false))‖ ^ 2 = 1 := by
        have hQQ : Q_matᴴ * Q_mat = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hQ_unitary
        have h1 := congrFun (congrFun hQQ (bitJoin inp (fun _ => false))) (bitJoin inp (fun _ => false))
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at h1
        apply Complex.ofReal_injective
        rw [Complex.ofReal_sum, Complex.ofReal_one, ← h1]
        refine Finset.sum_congr rfl fun z _ => ?_
        rw [Complex.ofReal_pow, Complex.star_def, Complex.conj_mul']
      -- Squared norm on the zero-ancilla subset is already 1 (by unitarity of U)
      have hcol_U : ∑ x : BitString n, ‖Q_mat (bitJoin x (fun _ => false)) (bitJoin inp (fun _ => false))‖ ^ 2 = 1 := by
        simp_rw [hQ_zero]
        have hUU : (U : QubitMatrix n)ᴴ * (U : QubitMatrix n) = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp U.2
        have h1 := congrFun (congrFun hUU inp) inp
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at h1
        apply Complex.ofReal_injective
        rw [Complex.ofReal_sum, Complex.ofReal_one, ← h1]
        refine Finset.sum_congr rfl fun x _ => ?_
        rw [Complex.ofReal_pow, Complex.star_def, Complex.conj_mul']
      -- Since `out` is not in the zero-ancilla subset, its squared norm ≤ 1 - 1 = 0
      let zeroSet : Finset (BitString W_tot) :=
        Finset.univ.image (fun x : BitString n => bitJoin x (fun _ => false))
      have hout_notmem : out ∉ zeroSet := by
        simp only [zeroSet, Finset.mem_image, Finset.mem_univ, true_and, not_exists]
        intro x hx; apply hanc; intro j; rw [← hx]; simp [bitJoin]
      have hsum_zeroSet : ∑ z ∈ zeroSet, ‖Q_mat z (bitJoin inp (fun _ => false))‖ ^ 2 = 1 := by
        rw [Finset.sum_image (fun x _ y _ h => (bitJoin_eq_iff.mp h).1)]
        exact hcol_U
      have hsum_le : ∑ z ∈ insert out zeroSet, ‖Q_mat z (bitJoin inp (fun _ => false))‖ ^ 2 ≤ 1 := by
        rw [← hcol_Q]
        exact Finset.sum_le_univ_sum_of_nonneg fun _ => sq_nonneg _
      rw [Finset.sum_insert hout_notmem, hsum_zeroSet] at hsum_le
      have hsq0 : ‖Q_mat out (bitJoin inp (fun _ => false))‖ ^ 2 = 0 :=
        le_antisymm (by linarith) (sq_nonneg _)
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)

end

end QuantumMassProduction

end Bundle_Exactification

/-! ==========================================================================
    Module: PC1063.FourierFields
    ========================================================================== -/

section Bundle_FourierFields

open Filter
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator

namespace QuantumMassProduction

noncomputable section

/-! ### OpenAI Section 4: Fourier fields for a smaller unitary -/

/-- Number of bits per frequency coordinate: `2 * n * L + ⌈log₂(L + 1)⌉ + 1`. -/
def freqBits (n L : ℕ) : ℕ := 2 * n * L + Nat.clog 2 (L + 1) + 1

/-- Number of frequency coordinates: `2 * L + 1` (records length and `2 * L` power sums). -/
def freqDims (L : ℕ) : ℕ := 2 * L + 1

/-- Total phase-register qubits `K = (2 * L + 1) * b`. -/
abbrev freqQubits (n L : ℕ) : ℕ := freqDims L * freqBits n L

/-- BitString encoding of a phase/frequency vector `z ∈ (ℤ/2^b)^(2L+1)`. -/
abbrev PhaseLabel (n L : ℕ) := BitString (freqQubits n L)

/-- Extract the `t`-th coordinate `z_t ∈ {0, ..., 2^b - 1}` of `z : PhaseLabel n L`. -/
def phaseCoord {n L : ℕ} (z : PhaseLabel n L) (t : Fin (freqDims L)) : ℕ :=
  bitStringToNat (fun j : Fin (freqBits n L) => z (finProdFinEquiv (t, j)))

lemma phaseCoord_lt {n L : ℕ} (z : PhaseLabel n L) (t : Fin (freqDims L)) :
    phaseCoord z t < 2 ^ freqBits n L :=
  bitStringToNat_lt _

/-- Equivalence between `PhaseLabel n L` and `Fin (freqDims L) → Fin (2 ^ freqBits n L)`. -/
def phaseLabelEquiv (n L : ℕ) :
    PhaseLabel n L ≃ (Fin (freqDims L) → Fin (2 ^ freqBits n L)) where
  toFun z t := ⟨phaseCoord z t, phaseCoord_lt z t⟩
  invFun f idx :=
    let tj := finProdFinEquiv.symm idx
    natToBitString (freqBits n L) (f tj.1).val tj.2
  left_inv z := by
    ext idx
    obtain ⟨⟨t, j⟩, rfl⟩ := finProdFinEquiv.surjective idx
    simp only [Equiv.symm_apply_apply, phaseCoord]
    exact congrFun (natToBitString_bitStringToNat _) j
  right_inv f := by
    ext t
    simp only [phaseCoord]
    have hfn : (fun j : Fin (freqBits n L) =>
        natToBitString (freqBits n L) (f (finProdFinEquiv.symm (finProdFinEquiv (t, j))).1).val
          (finProdFinEquiv.symm (finProdFinEquiv (t, j))).2) =
        natToBitString (freqBits n L) (f t).val := by
      ext j; simp
    rw [hfn, bitStringToNat_natToBitString (f t).isLt]

lemma phaseCoord_strict_bound {n L : ℕ} (hL : 1 ≤ L) :
    L * (2 ^ n) ^ (2 * L) < 2 ^ freqBits n L := by
  unfold freqBits
  rw [pow_add, pow_add, pow_one, ← pow_mul]
  have hclog : L + 1 ≤ 2 ^ Nat.clog 2 (L + 1) := Nat.le_pow_clog (by norm_num) (L + 1)
  have hpos : 0 < 2 ^ (n * (2 * L)) := by positivity
  have h1 : 2 * n * L = n * (2 * L) := by ring
  rw [h1]
  have h2 : L < 2 ^ Nat.clog 2 (L + 1) * 2 := by omega
  calc L * 2 ^ (n * (2 * L))
      < (2 ^ Nat.clog 2 (L + 1) * 2) * 2 ^ (n * (2 * L)) := Nat.mul_lt_mul_of_pos_right h2 hpos
    _ = 2 ^ (n * (2 * L)) * 2 ^ Nat.clog 2 (L + 1) * 2 := by ring

lemma L_lt_two_pow_freqBits {n L : ℕ} (hL : 1 ≤ L) : L < 2 ^ freqBits n L := by
  have h1 := phaseCoord_strict_bound (n := n) hL
  have h2 : 1 ≤ (2 ^ n) ^ (2 * L) := Nat.one_le_pow _ _ (by positivity)
  nlinarith

/-! ### Part 1: Root-of-unity orthogonality and `multiQftMatrix` -/

lemma sum_root_of_unity (N : ℕ) (hN : 0 < N) (a : ℤ) :
    (∑ x : Fin N, Complex.exp (2 * Real.pi * Complex.I * ((a * (x.val : ℤ) : ℤ) : ℂ) / (N : ℂ))) =
      if (N : ℤ) ∣ a then (N : ℂ) else 0 := by
  let ζ : ℂ := Complex.exp (2 * Real.pi * Complex.I * (a : ℂ) / (N : ℂ))
  have hN0 : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (ne_of_gt hN)
  have hterm : ∀ x : Fin N,
      Complex.exp (2 * Real.pi * Complex.I * ((a * (x.val : ℤ) : ℤ) : ℂ) / (N : ℂ)) = ζ ^ x.val := by
    intro x
    rw [← Complex.exp_nat_mul]
    congr 1
    push_cast
    ring
  simp_rw [hterm]
  have hζN : ζ ^ N = 1 := by
    rw [← Complex.exp_nat_mul]
    have hexp : (N : ℂ) * (2 * Real.pi * Complex.I * (a : ℂ) / (N : ℂ)) =
        (a : ℂ) * (2 * Real.pi * Complex.I) := by
      field_simp [hN0]
    rw [hexp, Complex.exp_int_mul_two_pi_mul_I]
  by_cases hdvd : (N : ℤ) ∣ a
  · rw [if_pos hdvd]
    rcases hdvd with ⟨k, rfl⟩
    have hζ1 : ζ = 1 := by
      have hexp : 2 * Real.pi * Complex.I * (((N : ℤ) * k : ℤ) : ℂ) / (N : ℂ) =
          (k : ℂ) * (2 * Real.pi * Complex.I) := by
        push_cast; field_simp [hN0]
      simp only [ζ, hexp, Complex.exp_int_mul_two_pi_mul_I]
    simp [hζ1]
  · rw [if_neg hdvd]
    have hζne : ζ ≠ 1 := by
      intro h1
      rw [Complex.exp_eq_one_iff] at h1
      rcases h1 with ⟨k, hk⟩
      have h2pi : (2 * Real.pi * Complex.I : ℂ) ≠ 0 := by
        simp [Real.pi_ne_zero, Complex.I_ne_zero]
      have ha_eq : (a : ℂ) / (N : ℂ) = (k : ℂ) := by
        have hk' : (2 * Real.pi * Complex.I) * ((a : ℂ) / (N : ℂ)) =
            (2 * Real.pi * Complex.I) * (k : ℂ) := by
          calc (2 * Real.pi * Complex.I) * ((a : ℂ) / (N : ℂ))
              = 2 * Real.pi * Complex.I * (a : ℂ) / (N : ℂ) := by ring
            _ = (k : ℂ) * (2 * Real.pi * Complex.I) := hk
            _ = (2 * Real.pi * Complex.I) * (k : ℂ) := by ring
        exact mul_left_cancel₀ h2pi hk'
      have ha_int : a = (N : ℤ) * k := by
        have hC : (a : ℂ) = (((N : ℤ) * k : ℤ) : ℂ) := by
          have h1 := (div_eq_iff hN0).mp ha_eq
          push_cast
          rw [h1, mul_comm]
        exact Int.cast_injective (α := ℂ) hC
      exact hdvd ⟨k, ha_int⟩
    have hgeom : (∑ x : Fin N, ζ ^ x.val) * (ζ - 1) = ζ ^ N - 1 := by
      rw [Fin.sum_univ_eq_sum_range (fun j => ζ ^ j)]
      exact geom_sum_mul ζ N
    rw [hζN, sub_self] at hgeom
    exact (mul_eq_zero.mp hgeom).resolve_right (sub_ne_zero.mpr hζne)

lemma sum_phaseLabel_char {n L : ℕ} (u : Fin (freqDims L) → ℤ) :
    (∑ z : PhaseLabel n L,
      Complex.exp (2 * Real.pi * Complex.I *
        (∑ t : Fin (freqDims L), (u t : ℂ) * (phaseCoord z t : ℂ)) /
        ((2 ^ freqBits n L : ℕ) : ℂ))) =
      if ∀ t : Fin (freqDims L), ((2 ^ freqBits n L : ℕ) : ℤ) ∣ u t then
        ((2 ^ freqQubits n L : ℕ) : ℂ)
      else 0 := by
  let b := freqBits n L
  let m := freqDims L
  have hfactor : ∀ z : PhaseLabel n L,
      Complex.exp (2 * Real.pi * Complex.I *
        (∑ t : Fin (freqDims L), (u t : ℂ) * (phaseCoord z t : ℂ)) /
        ((2 ^ freqBits n L : ℕ) : ℂ)) =
      ∏ t : Fin (freqDims L), Complex.exp (2 * Real.pi * Complex.I *
        ((u t * (phaseCoord z t : ℤ) : ℤ) : ℂ) / ((2 ^ freqBits n L : ℕ) : ℂ)) := by
    intro z
    rw [← Complex.exp_sum]
    congr 1
    rw [Finset.mul_sum, Finset.sum_div]
    refine Finset.sum_congr rfl fun t _ => ?_
    push_cast; ring
  simp_rw [hfactor]
  rw [← (phaseLabelEquiv n L).symm.sum_comp]
  have heval : ∀ (f : Fin m → Fin (2 ^ b)) (t : Fin m),
      phaseCoord ((phaseLabelEquiv n L).symm f) t = (f t).val := by
    intro f t
    have h := congrFun ((phaseLabelEquiv n L).apply_symm_apply f) t
    exact congrArg Fin.val h
  simp_rw [heval]
  rw [← Fintype.prod_sum (fun (t : Fin m) (x : Fin (2 ^ b)) =>
    Complex.exp (2 * Real.pi * Complex.I * ((u t * (x.val : ℤ) : ℤ) : ℂ) / ((2 ^ b : ℕ) : ℂ)))]
  have h1d : ∀ t : Fin m,
      (∑ x : Fin (2 ^ b),
        Complex.exp (2 * Real.pi * Complex.I * ((u t * (x.val : ℤ) : ℤ) : ℂ) / ((2 ^ b : ℕ) : ℂ))) =
      if ((2 ^ b : ℕ) : ℤ) ∣ u t then ((2 ^ b : ℕ) : ℂ) else 0 := fun t =>
    sum_root_of_unity (2 ^ b) (by positivity) (u t)
  simp_rw [h1d]
  by_cases hall : ∀ t : Fin m, ((2 ^ b : ℕ) : ℤ) ∣ u t
  · rw [if_pos hall]
    simp only [hall, ↓reduceIte, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    simp only [freqQubits, m, b]
    push_cast
    rw [← pow_mul, mul_comm]
  · rw [if_neg hall]
    push_neg at hall
    rcases hall with ⟨t0, ht0⟩
    exact Finset.prod_eq_zero (Finset.mem_univ t0) (if_neg ht0)

/-- Tensor product of `multiQftSlotCircuit (freqDims L) (freqBits n L)` with `I_k`. -/
def multiQftTensor (n k L : ℕ) :
    Matrix (PhaseLabel n L × Fin k) (PhaseLabel n L × Fin k) ℂ :=
  Matrix.of fun p q =>
    if p.2 = q.2 then
      slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) p.1 q.1
    else 0

lemma multiQftTensor_mem_unitaryGroup (n k L : ℕ) :
    multiQftTensor n k L ∈ Matrix.unitaryGroup (PhaseLabel n L × Fin k) ℂ := by
  have hQ := slotCircuitMatrix_mem_unitaryGroup (multiQftSlotCircuit (freqDims L) (freqBits n L))
  rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose] at hQ ⊢
  ext ⟨z1, a1⟩ ⟨z2, a2⟩
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, multiQftTensor, Matrix.of_apply,
    Matrix.one_apply, Fintype.sum_prod_type]
  by_cases ha : a1 = a2
  · subst ha
    rw [Finset.sum_comm, Finset.sum_eq_single a1]
    · simp only [↓reduceIte, Prod.mk.injEq, and_true]
      have := congrFun (congrFun hQ z1) z2
      simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using this
    · intro a _ haa; refine Finset.sum_eq_zero fun z _ => by simp [Ne.symm haa]
    · intro h; exact absurd (Finset.mem_univ a1) h
  · have hne : (z1, a1) ≠ (z2, a2) := fun h => ha (congrArg Prod.snd h)
    rw [ite_eq_right_iff.mpr fun h => absurd h hne]
    refine Finset.sum_eq_zero fun z _ => Finset.sum_eq_zero fun a _ => ?_
    by_cases h1 : a1 = a
    · subst h1; simp [Ne.symm ha]
    · simp [h1]

lemma multiQft_entry (n L : ℕ) (z w : PhaseLabel n L) :
    slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w =
      ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
        Complex.exp (2 * Real.pi * Complex.I *
          (∑ t : Fin (freqDims L), (phaseCoord w t : ℂ) * (phaseCoord z t : ℂ)) /
          ((2 ^ freqBits n L : ℕ) : ℂ)) := by
  rw [slotCircuitMatrix_multiQftSlotCircuit]
  unfold qftMatrix
  rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin, ← pow_mul,
    mul_comm (freqBits n L) (freqDims L), ← Complex.exp_sum]
  congr 2
  rw [Finset.mul_sum, Finset.sum_div]
  refine Finset.sum_congr rfl fun t _ => ?_
  simp only [phaseCoord]
  push_cast; ring

/-! ### Part 2: Block decomposition & Lemma 4.1 (Feedback transfer function) -/

def blockA {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) : Matrix (Fin k) (Fin k) ℂ :=
  Matrix.of fun i j => V (Fin.castAdd s i) (Fin.castAdd s j)

def blockB {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) : Matrix (Fin k) (Fin s) ℂ :=
  Matrix.of fun i j => V (Fin.castAdd s i) (Fin.natAdd k j)

def blockC {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) : Matrix (Fin s) (Fin k) ℂ :=
  Matrix.of fun i j => V (Fin.natAdd k i) (Fin.castAdd s j)

def blockD {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) : Matrix (Fin s) (Fin s) ℂ :=
  Matrix.of fun i j => V (Fin.natAdd k i) (Fin.natAdd k j)

/-- Stack a `k × m` top block and an `s × m` bottom block into a `(k + s) × m` matrix. -/
def stackMat {k s m : ℕ} (T : Matrix (Fin k) (Fin m) ℂ) (B : Matrix (Fin s) (Fin m) ℂ) :
    Matrix (Fin (k + s)) (Fin m) ℂ :=
  Matrix.of fun i j => Fin.addCases (fun a => T a j) (fun b => B b j) i

lemma sum_fin_add {k s : ℕ} {α : Type*} [AddCommMonoid α] (f : Fin (k + s) → α) :
    ∑ i : Fin (k + s), f i = (∑ a : Fin k, f (Fin.castAdd s a)) + (∑ b : Fin s, f (Fin.natAdd k b)) :=
  Fin.sum_univ_add f

lemma mul_stackMat {k s m : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
    (T : Matrix (Fin k) (Fin m) ℂ) (B : Matrix (Fin s) (Fin m) ℂ) :
    V * stackMat T B = stackMat (blockA V * T + blockB V * B) (blockC V * T + blockD V * B) := by
  ext i j
  simp only [Matrix.mul_apply, stackMat, Matrix.of_apply, Matrix.add_apply, blockA, blockB, blockC,
    blockD]
  rw [sum_fin_add]
  refine Fin.addCases (fun a => ?_) (fun b => ?_) i <;> simp

lemma conjTranspose_stackMat_mul_stackMat {k s m : ℕ}
    (T1 T2 : Matrix (Fin k) (Fin m) ℂ) (B1 B2 : Matrix (Fin s) (Fin m) ℂ) :
    (stackMat T1 B1)ᴴ * stackMat T2 B2 = T1ᴴ * T2 + B1ᴴ * B2 := by
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.add_apply, stackMat, Matrix.of_apply]
  rw [sum_fin_add]
  simp

lemma unitary_blocks_CC_star {k s : ℕ} {V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ}
    (hV : V ∈ Matrix.unitaryGroup (Fin (k + s)) ℂ) :
    blockC V * (blockC V)ᴴ + blockD V * (blockD V)ᴴ = 1 := by
  have h1 : V * Vᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hV
  ext i j
  have hij := congrFun (congrFun h1 (Fin.natAdd k i)) (Fin.natAdd k j)
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at hij
  rw [sum_fin_add] at hij
  have hiff : Fin.natAdd k i = Fin.natAdd k j ↔ i = j :=
    ⟨fun h => Fin.ext (by have := congrArg Fin.val h; simp at this; omega), fun h => by rw [h]⟩
  simpa [Matrix.add_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, blockC, blockD,
    Matrix.of_apply, Matrix.one_apply, hiff] using hij

lemma unitary_blocks_BB_star {k s : ℕ} {V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ}
    (hV : V ∈ Matrix.unitaryGroup (Fin (k + s)) ℂ) :
    (blockB V)ᴴ * blockB V + (blockD V)ᴴ * blockD V = 1 := by
  have h1 : Vᴴ * V = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hV
  ext i j
  have hij := congrFun (congrFun h1 (Fin.natAdd k i)) (Fin.natAdd k j)
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at hij
  rw [sum_fin_add] at hij
  have hiff : Fin.natAdd k i = Fin.natAdd k j ↔ i = j :=
    ⟨fun h => Fin.ext (by have := congrArg Fin.val h; simp at this; omega), fun h => by rw [h]⟩
  simpa [Matrix.add_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, blockB, blockD,
    Matrix.of_apply, Matrix.one_apply, hiff] using hij

lemma l2_opNorm_pow_le {s : ℕ} (M : Matrix (Fin s) (Fin s) ℂ) (m : ℕ) :
    ‖M ^ m‖ ≤ ‖M‖ ^ m := by
  induction m with
  | zero =>
    simp only [pow_zero]
    exact l2_opNorm_unitary_le_one (Submonoid.one_mem _)
  | succ k ih =>
    rw [pow_succ, pow_succ]
    exact (Matrix.l2_opNorm_mul _ _).trans (mul_le_mul_of_nonneg_right ih (norm_nonneg M))

lemma l2_opNorm_blockB_le_one {k s : ℕ} {V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ}
    (hV : V ∈ Matrix.unitaryGroup (Fin (k + s)) ℂ) : ‖blockB V‖ ≤ 1 := by
  rw [l2_opNorm_le_iff zero_le_one]
  intro x
  let x' : Fin (k + s) → ℂ := Fin.addCases (fun _ => 0) x
  have hV_sq := l2_opNorm_isometry_mul_vec_sq (Matrix.mem_unitaryGroup_iff'.mp hV) x'
  have hin : ∑ j : Fin (k + s), ‖x' j‖ ^ 2 = ∑ j : Fin s, ‖x j‖ ^ 2 := by
    rw [sum_fin_add]; simp [x']
  have hout : ∑ a : Fin k, ‖(blockB V *ᵥ x) a‖ ^ 2 ≤ ∑ i : Fin (k + s), ‖(V *ᵥ x') i‖ ^ 2 := by
    rw [sum_fin_add]
    have hmul : ∀ a : Fin k, (V *ᵥ x') (Fin.castAdd s a) = (blockB V *ᵥ x) a := by
      intro a
      simp only [Matrix.mulVec, dotProduct, blockB]
      rw [sum_fin_add]; simp [x']
    simp_rw [hmul]
    linarith [Finset.sum_nonneg (s := Finset.univ) (f := fun b : Fin s => ‖(V *ᵥ x') (Fin.natAdd k b)‖ ^ 2)
      (fun _ _ => sq_nonneg _)]
  linarith

lemma l2_opNorm_blockC_le_one {k s : ℕ} {V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ}
    (hV : V ∈ Matrix.unitaryGroup (Fin (k + s)) ℂ) : ‖blockC V‖ ≤ 1 := by
  rw [l2_opNorm_le_iff zero_le_one]
  intro x
  let x' : Fin (k + s) → ℂ := Fin.addCases x (fun _ => 0)
  have hV_sq := l2_opNorm_isometry_mul_vec_sq (Matrix.mem_unitaryGroup_iff'.mp hV) x'
  have hin : ∑ j : Fin (k + s), ‖x' j‖ ^ 2 = ∑ j : Fin k, ‖x j‖ ^ 2 := by
    rw [sum_fin_add]; simp [x']
  have hout : ∑ b : Fin s, ‖(blockC V *ᵥ x) b‖ ^ 2 ≤ ∑ i : Fin (k + s), ‖(V *ᵥ x') i‖ ^ 2 := by
    rw [sum_fin_add]
    have hmul : ∀ b : Fin s, (V *ᵥ x') (Fin.natAdd k b) = (blockC V *ᵥ x) b := by
      intro b
      simp only [Matrix.mulVec, dotProduct, blockC]
      rw [sum_fin_add]; simp [x']
    simp_rw [hmul]
    linarith [Finset.sum_nonneg (s := Finset.univ) (f := fun a : Fin k => ‖(V *ᵥ x') (Fin.castAdd s a)‖ ^ 2)
      (fun _ _ => sq_nonneg _)]
  linarith

/-- If `‖M‖ ≤ r < 1`, then `1 - M` is invertible and `‖(1 - M)⁻¹‖ ≤ 1 / (1 - r)`. -/
lemma isUnit_one_sub_of_norm_le {s : ℕ} {M : Matrix (Fin s) (Fin s) ℂ} {r : ℝ}
    (hM : ‖M‖ ≤ r) (hr1 : r < 1) :
    IsUnit (1 - M) ∧ ‖(1 - M)⁻¹‖ ≤ 1 / (1 - r) := by
  have hr0 : 0 ≤ r := (norm_nonneg M).trans hM
  have hlower : ∀ x : EuclideanSpace ℂ (Fin s),
      (1 - r) * ‖x‖ ≤ ‖(EuclideanSpace.equiv (Fin s) ℂ).symm ((1 - M) *ᵥ x)‖ := by
    intro x
    let y : EuclideanSpace ℂ (Fin s) := (EuclideanSpace.equiv (Fin s) ℂ).symm ((1 - M) *ᵥ x)
    let Mx : EuclideanSpace ℂ (Fin s) := (EuclideanSpace.equiv (Fin s) ℂ).symm (M *ᵥ x)
    have hMx : ‖Mx‖ ≤ r * ‖x‖ :=
      (Matrix.l2_opNorm_mulVec M x).trans (mul_le_mul_of_nonneg_right hM (norm_nonneg x))
    have hEq : x = y + Mx := by
      ext i
      simp [y, Mx, Matrix.sub_mulVec, Matrix.one_mulVec]
    have htri : ‖x‖ ≤ ‖y‖ + ‖Mx‖ := by
      conv_lhs => rw [hEq]
      exact norm_add_le y Mx
    linarith
  have hinj : Function.Injective ((1 - M).mulVecLin) := by
    intro x1 x2 h12
    have h0 : (1 - M) *ᵥ (x1 - x2) = 0 := by
      rw [Matrix.mulVec_sub, sub_eq_zero]
      exact h12
    have hle := hlower (WithLp.toLp 2 (x1 - x2))
    have hy0 : ‖(EuclideanSpace.equiv (Fin s) ℂ).symm ((1 - M) *ᵥ (WithLp.toLp 2 (x1 - x2)))‖ = 0 := by
      have : (1 - M) *ᵥ (WithLp.toLp 2 (x1 - x2)) = 0 := h0
      simp [this]
    rw [hy0] at hle
    have hnorm0 : ‖WithLp.toLp 2 (x1 - x2)‖ = 0 := by
      have hpos : 0 < 1 - r := by linarith
      nlinarith [norm_nonneg (WithLp.toLp 2 (x1 - x2))]
    have hx0 : WithLp.toLp 2 (x1 - x2) = 0 := norm_eq_zero.mp hnorm0
    ext i
    have := congrFun (congrArg WithLp.ofLp hx0) i
    exact sub_eq_zero.mp this
  have hunit : IsUnit (1 - M) := by
    rw [Matrix.isUnit_iff_isUnit_det]
    have hdet_ne : (1 - M).det ≠ 0 := by
      intro hdet0
      obtain ⟨v, hv_ne, hv0⟩ := Matrix.exists_mulVec_eq_zero_iff.mpr hdet0
      have h0 : (1 - M).mulVecLin v = (1 - M).mulVecLin 0 := by
        rw [Matrix.mulVecLin_apply, Matrix.mulVecLin_apply, hv0, Matrix.mulVec_zero]
      exact hv_ne (hinj h0)
    exact isUnit_iff_ne_zero.mpr hdet_ne
  refine ⟨hunit, ?_⟩
  have hinv_mul : (1 - M) * (1 - M)⁻¹ = 1 :=
    Matrix.mul_nonsing_inv (1 - M) ((Matrix.isUnit_iff_isUnit_det (1 - M)).mp hunit)
  have hpos : 0 < 1 - r := by linarith
  rw [Matrix.l2_opNorm_def]
  refine ContinuousLinearMap.opNorm_le_bound _ (by positivity) fun y => ?_
  let x : EuclideanSpace ℂ (Fin s) := (EuclideanSpace.equiv (Fin s) ℂ).symm ((1 - M)⁻¹ *ᵥ y)
  have hmul : (1 - M) *ᵥ x = y := by
    change (1 - M) *ᵥ ((1 - M)⁻¹ *ᵥ y) = y
    rw [Matrix.mulVec_mulVec, hinv_mul, Matrix.one_mulVec]
  have hle := hlower x
  have heq_y : (EuclideanSpace.equiv (Fin s) ℂ).symm ((1 - M) *ᵥ x) = y := by
    ext i; exact congrFun hmul i
  rw [heq_y] at hle
  change ‖x‖ ≤ 1 / (1 - r) * ‖y‖
  rw [one_div, inv_mul_eq_div, le_div_iff₀ hpos, mul_comm]
  exact hle

/-- Power-sum phase vector `v_i = (1, i+1, (i+1)^2, ..., (i+1)^(2L))` for `i : Fin s`. -/
def phaseVec (L : ℕ) {s : ℕ} (i : Fin s) (t : Fin (freqDims L)) : ℕ :=
  (i.val + 1) ^ t.val

/-- Diagonal phase unitary `Z(z) = diag(χ_{v_0}(z), ..., χ_{v_{s-1}}(z))`. -/
def phaseDiag (n L : ℕ) {s : ℕ} (z : PhaseLabel n L) : Matrix (Fin s) (Fin s) ℂ :=
  Matrix.diagonal fun i : Fin s =>
    Complex.exp (2 * Real.pi * Complex.I *
      ((∑ t : Fin (freqDims L), phaseVec L i t * phaseCoord z t : ℕ) : ℂ) /
      ((2 ^ freqBits n L : ℕ) : ℂ))

lemma phaseDiag_mem_unitaryGroup (n L : ℕ) {s : ℕ} (z : PhaseLabel n L) :
    phaseDiag n L (s := s) z ∈ Matrix.unitaryGroup (Fin s) ℂ := by
  rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose]
  ext i j
  simp only [phaseDiag, Matrix.diagonal_conjTranspose, Matrix.diagonal_mul_diagonal,
    Matrix.one_apply]
  by_cases hij : i = j
  · subst hij
    simp only [Matrix.diagonal_apply_eq, ↓reduceIte, Pi.star_apply, Complex.star_def,
      ← Complex.exp_conj]
    have hconj : (starRingEnd ℂ) (2 * Real.pi * Complex.I *
        ((∑ t : Fin (freqDims L), phaseVec L i t * phaseCoord z t : ℕ) : ℂ) /
        ((2 ^ freqBits n L : ℕ) : ℂ)) =
        -(2 * Real.pi * Complex.I *
        ((∑ t : Fin (freqDims L), phaseVec L i t * phaseCoord z t : ℕ) : ℂ) /
        ((2 ^ freqBits n L : ℕ) : ℂ)) := by
      simp only [map_div₀, map_mul, map_ofNat, map_natCast, Complex.conj_ofReal, Complex.conj_I]
      ring
    rw [hconj, ← Complex.exp_add, add_neg_cancel, Complex.exp_zero]
  · simp [Matrix.diagonal_apply_ne _ hij, hij]

/-- Feedback transfer unitary `F(z) = A + B Z (I - D Z)⁻¹ C` (Lemma 4.1). -/
def transferUnitary {n k s L : ℕ} (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r) (hr1 : r < 1)
    (z : PhaseLabel n L) : Matrix.unitaryGroup (Fin k) ℂ :=
  let Vm := (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  let Z := phaseDiag n L (s := s) z
  let DZ := blockD Vm * Z
  have hDZ : ‖DZ‖ ≤ r := by
    rw [l2_opNorm_mul_unitary_right _ (phaseDiag_mem_unitaryGroup n L z)]
    exact hD
  let X := (1 - DZ)⁻¹ * blockC Vm
  let F := blockA Vm + blockB Vm * Z * X
  ⟨F, by
    have hunit := (isUnit_one_sub_of_norm_le hDZ hr1).1
    have hinv : (1 - DZ) * (1 - DZ)⁻¹ = 1 :=
      Matrix.mul_nonsing_inv (1 - DZ) ((Matrix.isUnit_iff_isUnit_det (1 - DZ)).mp hunit)
    let E : Matrix (Fin (k + s)) (Fin k) ℂ := stackMat 1 (Z * X)
    let O : Matrix (Fin (k + s)) (Fin k) ℂ := stackMat F X
    have hVE : Vm * E = O := by
      rw [mul_stackMat]
      congr 1
      · simp [F, Matrix.mul_assoc]
      · have h1 : (1 - DZ) * X = blockC Vm := by
          simp only [X, ← Matrix.mul_assoc, hinv, Matrix.one_mul]
        have h2 : X - DZ * X = blockC Vm := by
          simpa [Matrix.sub_mul, Matrix.one_mul] using h1
        calc blockC Vm * (1 : Matrix (Fin k) (Fin k) ℂ) + blockD Vm * (Z * X)
            = (X - DZ * X) + DZ * X := by rw [Matrix.mul_one, h2, ← Matrix.mul_assoc]
          _ = X := sub_add_cancel _ _
    have hEHE : Eᴴ * E = 1 + Xᴴ * X := by
      rw [conjTranspose_stackMat_mul_stackMat]
      have hZZ : Zᴴ * Z = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using
          Matrix.mem_unitaryGroup_iff'.mp (phaseDiag_mem_unitaryGroup n L z)
      simp only [Matrix.conjTranspose_one, Matrix.one_mul, Matrix.conjTranspose_mul,
        Matrix.mul_assoc]
      rw [← Matrix.mul_assoc Zᴴ Z, hZZ, Matrix.one_mul]
    have hOHO : Oᴴ * O = Fᴴ * F + Xᴴ * X := by
      rw [conjTranspose_stackMat_mul_stackMat]
    have heq : Eᴴ * E = Oᴴ * O := by
      have hVV : Vmᴴ * Vm = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp V.2
      calc Eᴴ * E = Eᴴ * (Vmᴴ * Vm) * E := by rw [hVV, Matrix.mul_one]
        _ = (Vm * E)ᴴ * (Vm * E) := by simp [Matrix.conjTranspose_mul, Matrix.mul_assoc]
        _ = Oᴴ * O := by rw [hVE]
    rw [hEHE, hOHO] at heq
    have hFF : Fᴴ * F = 1 := add_right_cancel heq.symm
    rw [Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose]
    exact hFF⟩

/-- Block-diagonal controlled transfer unitary `∑ z |z⟩⟨z| ⊗ F(z)`. -/
def transferBlockDiag {n k s L : ℕ} (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r) (hr1 : r < 1) :
    Matrix (PhaseLabel n L × Fin k) (PhaseLabel n L × Fin k) ℂ :=
  Matrix.of fun p q =>
    if p.1 = q.1 then (transferUnitary (n := n) (L := L) V hD hr1 p.1 : Matrix (Fin k) (Fin k) ℂ) p.2 q.2
    else 0

/-! ### Part 3: Truncated Neumann fields `EL`, `RL` and Proposition 4.2 -/

/-- Truncated forward Neumann sum `EL_mat(z) = [I_k; ∑_{ℓ=0}^{L-1} Z (D Z)^ℓ C]`. -/
def truncE (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
    (z : PhaseLabel n L) : Matrix (Fin (k + s)) (Fin k) ℂ :=
  let Z := phaseDiag n L (s := s) z
  stackMat 1 (∑ ℓ : Fin L, Z * (blockD V * Z) ^ ℓ.val * blockC V)

/-- Truncated backward Neumann sum `RL_mat(z) = [I_k; ∑_{ℓ=0}^{L-1} (Zᴴ Dᴴ)^ℓ Zᴴ Bᴴ]`. -/
def truncR (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
    (z : PhaseLabel n L) : Matrix (Fin (k + s)) (Fin k) ℂ :=
  let Z := phaseDiag n L (s := s) z
  stackMat 1 (∑ ℓ : Fin L, (Zᴴ * (blockD V)ᴴ) ^ ℓ.val * Zᴴ * (blockB V)ᴴ)

/-- Phase-basis forward field map `ℰ_L : ℂ^(k+s) → ℂ^(PhaseLabel n L × Fin k)`. -/
def fieldE_phase (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    Matrix (PhaseLabel n L × Fin k) (Fin (k + s)) ℂ :=
  Matrix.of fun p x => ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * (truncE n L V p.1)ᴴ p.2 x

/-- Phase-basis backward field map `ℛ_L : ℂ^(k+s) → ℂ^(PhaseLabel n L × Fin k)`. -/
def fieldR_phase (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    Matrix (PhaseLabel n L × Fin k) (Fin (k + s)) ℂ :=
  Matrix.of fun p x => ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * (truncR n L V p.1)ᴴ p.2 x

/-- Fourier-basis forward field map `ℰ̂_L = (QFTᴴ ⊗ I_k) * ℰ_L`. -/
def fieldE_fourier (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    Matrix (PhaseLabel n L × Fin k) (Fin (k + s)) ℂ :=
  (multiQftTensor n k L)ᴴ * fieldE_phase n L V

/-- Fourier-basis backward field map `ℛ̂_L = (QFTᴴ ⊗ I_k) * ℛ_L`. -/
def fieldR_fourier (n L : ℕ) {k s : ℕ} (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    Matrix (PhaseLabel n L × Fin k) (Fin (k + s)) ℂ :=
  (multiQftTensor n k L)ᴴ * fieldR_phase n L V

lemma multiQftTensor_mul_fieldE_fourier (n L : ℕ) {k s : ℕ}
    (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    multiQftTensor n k L * fieldE_fourier n L V = fieldE_phase n L V := by
  have hQ : multiQftTensor n k L * (multiQftTensor n k L)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using
      Matrix.mem_unitaryGroup_iff.mp (multiQftTensor_mem_unitaryGroup n k L)
  rw [fieldE_fourier, ← Matrix.mul_assoc, hQ, Matrix.one_mul]

lemma multiQftTensor_mul_fieldR_fourier (n L : ℕ) {k s : ℕ}
    (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) :
    multiQftTensor n k L * fieldR_fourier n L V = fieldR_phase n L V := by
  have hQ : multiQftTensor n k L * (multiQftTensor n k L)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using
      Matrix.mem_unitaryGroup_iff.mp (multiQftTensor_mem_unitaryGroup n k L)
  rw [fieldR_fourier, ← Matrix.mul_assoc, hQ, Matrix.one_mul]

/-- Helper: telescoping identity `∑_{ℓ=0}^{L-1} W^ℓ (I - W Wᴴ) (Wᴴ)^ℓ = I - W^L (Wᴴ)^L`. -/
lemma sum_telescope_gram {s : ℕ} (W : Matrix (Fin s) (Fin s) ℂ) (L : ℕ) :
    (∑ ℓ : Fin L, W ^ ℓ.val * (1 - W * Wᴴ) * (Wᴴ) ^ ℓ.val) = 1 - W ^ L * (Wᴴ) ^ L := by
  induction L with
  | zero => simp
  | succ L ih =>
    rw [Fin.sum_univ_castSucc]
    simp only [Fin.val_castSucc, Fin.val_last]
    rw [ih]
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one]
    have h1 : W ^ L * (W * Wᴴ) * Wᴴ ^ L = W ^ (L + 1) * Wᴴ ^ (L + 1) := by
      rw [pow_succ, pow_succ']
      simp [Matrix.mul_assoc]
    rw [h1]
    abel

/-- Helper: `((√2)⁻¹)^(2 * q) = (2^q : ℂ)⁻¹`. -/
lemma inv_sqrt_two_pow_sq (q : ℕ) :
    star (((Real.sqrt 2 : ℂ)⁻¹) ^ q) * ((Real.sqrt 2 : ℂ)⁻¹) ^ q = ((2 ^ q : ℕ) : ℂ)⁻¹ := by
  have h1 : star (Real.sqrt 2 : ℂ)⁻¹ = (Real.sqrt 2 : ℂ)⁻¹ := by
    simp [Complex.conj_ofReal]
  rw [star_pow, h1, ← mul_pow]
  have hsq : (Real.sqrt 2 : ℂ)⁻¹ * (Real.sqrt 2 : ℂ)⁻¹ = (2 : ℂ)⁻¹ := by
    rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt (by positivity)]; norm_num
  rw [hsq, inv_pow]
  push_cast; rfl

/-- Helper: splitting a `PhaseLabel n L` into its 0-th coordinate `z₀ ∈ Fin (2^b)` and
    the remaining coordinates `z' : Fin (2 * L) → Fin (2^b)`. -/
def splitFirstCoord (n L : ℕ) :
    PhaseLabel n L ≃ Fin (2 ^ freqBits n L) × (Fin (2 * L) → Fin (2 ^ freqBits n L)) :=
  (phaseLabelEquiv n L).trans
    { toFun := fun f => (f ⟨0, by simp [freqDims]⟩, fun t => f ⟨t.val + 1, by simp [freqDims]⟩)
      invFun := fun p t =>
        if ht : t.val = 0 then p.1 else p.2 ⟨t.val - 1, by have := t.isLt; simp [freqDims] at this; omega⟩
      left_inv := fun f => by
        ext t; by_cases ht : t.val = 0
        · simp [show t = ⟨0, by simp [freqDims]⟩ from Fin.ext ht]
        · simp only [ht, ↓reduceDIte]
          have hval : t.val - 1 + 1 = t.val := by omega
          have hteq : (⟨t.val - 1 + 1, by simp [freqDims]; have := t.isLt; simp [freqDims] at this; omega⟩ :
              Fin (freqDims L)) = t := Fin.ext hval
          exact congrArg (fun u => (f u).val) hteq
      right_inv := fun p => by
        ext <;> simp }

lemma phaseDiag_split_first {n L s : ℕ} (z0 : Fin (2 ^ freqBits n L))
    (zrest : Fin (2 * L) → Fin (2 ^ freqBits n L)) :
    phaseDiag n L (s := s) ((splitFirstCoord n L).symm (z0, zrest)) =
      Complex.exp (2 * Real.pi * Complex.I * (z0.val : ℂ) / ((2 ^ freqBits n L : ℕ) : ℂ)) •
        phaseDiag n L (s := s) ((splitFirstCoord n L).symm (⟨0, by positivity⟩, zrest)) := by
  let b := freqBits n L
  let z := (splitFirstCoord n L).symm (z0, zrest)
  let z' := (splitFirstCoord n L).symm (⟨0, by positivity⟩, zrest)
  have hz0 : phaseCoord z ⟨0, by simp [freqDims]⟩ = z0.val := by
    have h := congrArg Prod.fst ((splitFirstCoord n L).apply_symm_apply (z0, zrest))
    exact congrArg Fin.val h
  have hz'0 : phaseCoord z' ⟨0, by simp [freqDims]⟩ = 0 := by
    have h := congrArg Prod.fst ((splitFirstCoord n L).apply_symm_apply (⟨0, by positivity⟩, zrest))
    exact congrArg Fin.val h
  have hz_rest : ∀ t : Fin (2 * L),
      phaseCoord z ⟨t.val + 1, by simp [freqDims]⟩ =
      phaseCoord z' ⟨t.val + 1, by simp [freqDims]⟩ := by
    intro t
    have h1 := congrFun (congrArg Prod.snd ((splitFirstCoord n L).apply_symm_apply (z0, zrest))) t
    have h2 := congrFun (congrArg Prod.snd ((splitFirstCoord n L).apply_symm_apply (⟨0, by positivity⟩, zrest))) t
    exact (congrArg Fin.val h1).trans (congrArg Fin.val h2).symm
  ext i j
  simp only [phaseDiag, Matrix.smul_apply, smul_eq_mul]
  by_cases hij : i = j
  · subst hij
    simp only [Matrix.diagonal_apply_eq, ← Complex.exp_add]
    congr 1
    have hsplit : ∀ w : PhaseLabel n L,
        (∑ t : Fin (freqDims L), phaseVec L i t * phaseCoord w t) =
        phaseCoord w ⟨0, by simp [freqDims]⟩ +
          ∑ t : Fin (2 * L), phaseVec L i ⟨t.val + 1, by simp [freqDims]⟩ *
            phaseCoord w ⟨t.val + 1, by simp [freqDims]⟩ := by
      intro w
      change (∑ t : Fin (2 * L + 1), phaseVec L i t * phaseCoord w t) = _
      rw [Fin.sum_univ_succ]
      simp [phaseVec]
      rfl
    rw [hsplit z, hsplit z', hz0, hz'0, zero_add]
    simp_rw [hz_rest]
    push_cast; ring
  · simp [Matrix.diagonal_apply_ne _ hij]

/-- Proposition 4.2 (Gram matrix near-isometry for `fieldE_phase` and `fieldE_fourier`). -/
theorem fieldE_near_isometry {n k s L : ℕ} (hL : 1 ≤ L)
    (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hr0 : 0 ≤ r) (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r)
    (x : Fin (k + s) → ℂ) :
    (1 - r ^ (2 * L)) * (∑ i, ‖x i‖ ^ 2) ≤ ∑ p, ‖(fieldE_fourier n L (V : Matrix _ _ ℂ) *ᵥ x) p‖ ^ 2 ∧
    ∑ p, ‖(fieldE_fourier n L (V : Matrix _ _ ℂ) *ᵥ x) p‖ ^ 2 ≤ ∑ i, ‖x i‖ ^ 2 := by
  let Vm := (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  -- Since multiQftTensor is unitary, ‖fieldE_fourier *ᵥ x‖² = ‖fieldE_phase *ᵥ x‖²
  have hqft_eq : ∑ p, ‖(fieldE_fourier n L Vm *ᵥ x) p‖ ^ 2 =
      ∑ p, ‖(fieldE_phase n L Vm *ᵥ x) p‖ ^ 2 := by
    rw [fieldE_fourier, ← Matrix.mulVec_mulVec]
    have hQ : (multiQftTensor n k L)ᴴᴴ * (multiQftTensor n k L)ᴴ = 1 := by
      rw [Matrix.conjTranspose_conjTranspose]
      simpa [Matrix.star_eq_conjTranspose] using
        Matrix.mem_unitaryGroup_iff.mp (multiQftTensor_mem_unitaryGroup n k L)
    exact l2_opNorm_isometry_mul_vec_sq hQ (fieldE_phase n L Vm *ᵥ x)
  rw [hqft_eq]
  -- Compute squared norm as average over z of ‖truncE(z)ᴴ *ᵥ x‖²
  let b := freqBits n L
  let N := 2 ^ b
  have hN_pos : 0 < N := by positivity
  have hL_lt_N : L < N := L_lt_two_pow_freqBits hL
  -- Express ∑_p ‖(fieldE_phase *ᵥ x) p‖² via Gram matrix Eᴴ E = (1/|G|) ∑_z truncE(z) * truncE(z)ᴴ
  have hsum_z : ((∑ p, ‖(fieldE_phase n L Vm *ᵥ x) p‖ ^ 2 : ℝ) : ℂ) =
      ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
        ∑ z : PhaseLabel n L, star x ⬝ᵥ ((truncE n L Vm z * (truncE n L Vm z)ᴴ) *ᵥ x) := by
    rw [sum_norm_sq_eq_star_dotProduct]
    have hfactor : ∀ z : PhaseLabel n L,
        ∑ a : Fin k,
          star ((fieldE_phase n L Vm *ᵥ x) (z, a)) * ((fieldE_phase n L Vm *ᵥ x) (z, a)) =
        ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
          star x ⬝ᵥ ((truncE n L Vm z * (truncE n L Vm z)ᴴ) *ᵥ x) := by
      intro z
      have h1 : ∀ a : Fin k,
          (fieldE_phase n L Vm *ᵥ x) (z, a) =
          ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * ((truncE n L Vm z)ᴴ *ᵥ x) a := by
        intro a
        simp only [Matrix.mulVec, dotProduct, fieldE_phase, Matrix.of_apply, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
      simp_rw [h1, star_mul']
      calc ∑ a : Fin k, (star (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) * star (((truncE n L Vm z)ᴴ *ᵥ x) a)) *
              (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * ((truncE n L Vm z)ᴴ *ᵥ x) a)
          = (star (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) * ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) *
              (star ((truncE n L Vm z)ᴴ *ᵥ x) ⬝ᵥ ((truncE n L Vm z)ᴴ *ᵥ x)) := by
            simp only [dotProduct, Pi.star_apply, Finset.mul_sum]
            refine Finset.sum_congr rfl fun a _ => by ring
        _ = ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
              star x ⬝ᵥ ((truncE n L Vm z * (truncE n L Vm z)ᴴ) *ᵥ x) := by
            rw [inv_sqrt_two_pow_sq]
            congr 1
            rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
              Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
    change ∑ p : PhaseLabel n L × Fin k,
      star ((fieldE_phase n L Vm *ᵥ x) p) * (fieldE_phase n L Vm *ᵥ x) p = _
    rw [Fintype.sum_prod_type]
    simp_rw [hfactor, ← Finset.mul_sum]
  -- Split x into top (Fin k) and bottom (Fin s) parts
  let xTop : Fin k → ℂ := fun a => x (Fin.castAdd s a)
  let xBot : Fin s → ℂ := fun b => x (Fin.natAdd k b)
  have hx_sq : ∑ i : Fin (k + s), ‖x i‖ ^ 2 = (∑ a : Fin k, ‖xTop a‖ ^ 2) + (∑ i : Fin s, ‖xBot i‖ ^ 2) :=
    sum_fin_add (fun i => ‖x i‖ ^ 2)
  -- Average over z0 for fixed zrest
  have havg_z0 : ∀ zrest : Fin (2 * L) → Fin N,
      let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
      let Z' := phaseDiag n L (s := s) z'
      let W := blockD Vm * Z'
      (∑ z0 : Fin N, star x ⬝ᵥ ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
          (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) =
        (N : ℂ) * (star xTop ⬝ᵥ xTop +
          star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)) := by
    intro zrest
    dsimp only
    let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
    let Z' := phaseDiag n L (s := s) z'
    let W := blockD Vm * Z'
    let ω : Fin N → ℂ := fun z0 =>
      Complex.exp (2 * Real.pi * Complex.I * (z0.val : ℂ) / (N : ℂ))
    have hω_pow : ∀ (z0 : Fin N) (m : ℕ), ω z0 ^ m =
        Complex.exp (2 * Real.pi * Complex.I * ((m * z0.val : ℕ) : ℂ) / (N : ℂ)) := by
      intro z0 m; rw [← Complex.exp_nat_mul]; congr 1; push_cast; ring
    have hω_conj : ∀ (z0 : Fin N), star (ω z0) =
        Complex.exp (2 * Real.pi * Complex.I * ((-(1 : ℤ) * (z0.val : ℤ) : ℤ) : ℂ) / (N : ℂ)) := by
      intro z0
      simp only [ω, Complex.star_def, ← Complex.exp_conj]
      congr 1
      simp only [map_div₀, map_mul, map_ofNat, map_natCast, Complex.conj_ofReal, Complex.conj_I]
      push_cast; ring
    -- Express truncE(z0, zrest)ᴴ *ᵥ x as xTop + ∑ ℓ, star(ω^(ℓ+1)) • (Cᴴ (Wᴴ)^ℓ Z'ᴴ xBot)
    let v : Fin L → (Fin k → ℂ) := fun ℓ => (Z' * W ^ ℓ.val * blockC Vm)ᴴ *ᵥ xBot
    have hterm_z0 : ∀ z0 : Fin N,
        star x ⬝ᵥ ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
            (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x) =
        star xTop ⬝ᵥ xTop +
        (∑ ℓ : Fin L, star (ω z0) ^ (ℓ.val + 1) * (star xTop ⬝ᵥ v ℓ)) +
        (∑ ℓ : Fin L, ω z0 ^ (ℓ.val + 1) * (star (v ℓ) ⬝ᵥ xTop)) +
        (∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
          (ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) := by
      intro z0
      have hZ := phaseDiag_split_first (n := n) (L := L) (s := s) z0 zrest
      have hvec : (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x =
          xTop + ∑ ℓ : Fin L, star (ω z0) ^ (ℓ.val + 1) • v ℓ := by
        ext a
        simp only [Matrix.mulVec, dotProduct, Matrix.conjTranspose_apply, truncE, stackMat,
          Matrix.of_apply, Pi.add_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
        rw [sum_fin_add]
        simp only [Fin.addCases_left, Fin.addCases_right]
        congr 1
        · rw [Finset.sum_eq_single a]
          · simp [xTop]
          · intro b _ hba; simp [Matrix.one_apply_ne hba]
          · intro h; exact absurd (Finset.mem_univ a) h
        · have hpow_smul : ∀ ℓ : Fin L,
              phaseDiag n L ((splitFirstCoord n L).symm (z0, zrest)) *
                (blockD Vm * phaseDiag n L ((splitFirstCoord n L).symm (z0, zrest))) ^ ℓ.val * blockC Vm =
              (ω z0 ^ (ℓ.val + 1)) • (Z' * W ^ ℓ.val * blockC Vm) := by
            intro ℓ
            rw [hZ]
            change (ω z0 • Z') * (blockD Vm * (ω z0 • Z')) ^ ℓ.val * blockC Vm = _
            have hW : blockD Vm * (ω z0 • Z') = ω z0 • W := by simp [W]
            rw [hW, smul_pow]
            simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul]
            congr 1
          simp_rw [hpow_smul]
          simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, star_sum, star_mul',
            Finset.sum_mul, Finset.mul_sum, v, Matrix.mulVec, dotProduct, Matrix.conjTranspose_apply]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun ℓ _ => Finset.sum_congr rfl fun j _ => ?_
          simp only [star_pow, xBot]; ring
      have hquad : star x ⬝ᵥ ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
          (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x) =
          star ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x) ⬝ᵥ
            ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x) := by
        symm
        rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
          Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
      rw [hquad, hvec]
      simp only [star_add, star_sum, star_smul, star_pow, star_star, add_dotProduct, dotProduct_add,
        sum_dotProduct, dotProduct_sum, smul_dotProduct, dotProduct_smul, smul_eq_mul,
        mul_add, Finset.sum_add_distrib, Finset.mul_sum]
      have hdouble :
          (∑ x_1 : Fin L, ∑ x_2 : Fin L,
            star (ω z0) ^ (x_1.val + 1) * (ω z0 ^ (x_2.val + 1) * star (v x_2) ⬝ᵥ v x_1)) =
          (∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
            (ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun ℓ1 _ => Finset.sum_congr rfl fun ℓ2 _ => by ring
      rw [hdouble]
      ring
    simp_rw [hterm_z0]
    rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Finset.sum_add_distrib]
    -- Orthogonality of powers of ω(z0)
    have hsum_pos : ∀ ℓ : Fin L, ∑ z0 : Fin N, ω z0 ^ (ℓ.val + 1) = 0 := by
      intro ℓ
      have h := sum_root_of_unity N hN_pos ((ℓ.val + 1 : ℕ) : ℤ)
      have hndvd : ¬ (N : ℤ) ∣ ((ℓ.val + 1 : ℕ) : ℤ) := by
        intro hdvd
        have hle : N ≤ ℓ.val + 1 := Int.ofNat_le.mp (Int.le_of_dvd (by positivity) hdvd)
        have := ℓ.isLt; omega
      rw [ite_eq_right_iff.mpr fun hd => absurd hd hndvd] at h
      rw [← h]
      refine Finset.sum_congr rfl fun z0 _ => ?_
      rw [hω_pow]; congr 1
    have hsum_neg : ∀ ℓ : Fin L, ∑ z0 : Fin N, star (ω z0) ^ (ℓ.val + 1) = 0 := by
      intro ℓ
      have := congrArg star (hsum_pos ℓ)
      simpa [star_sum, star_pow] using this
    have hsum_diff : ∀ ℓ1 ℓ2 : Fin L,
        ∑ z0 : Fin N, ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1) =
        if ℓ1 = ℓ2 then (N : ℂ) else 0 := by
      intro ℓ1 ℓ2
      have h := sum_root_of_unity N hN_pos (((ℓ1.val : ℤ) - (ℓ2.val : ℤ)))
      have hterm : ∀ z0 : Fin N,
          ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1) =
          Complex.exp (2 * Real.pi * Complex.I *
            ((((ℓ1.val : ℤ) - (ℓ2.val : ℤ)) * (z0.val : ℤ) : ℤ) : ℂ) / (N : ℂ)) := by
        intro z0
        rw [hω_pow, hω_conj, ← Complex.exp_nat_mul, ← Complex.exp_add]
        congr 1; push_cast; ring
      simp_rw [hterm, h]
      have hiff : (N : ℤ) ∣ ((ℓ1.val : ℤ) - (ℓ2.val : ℤ)) ↔ ℓ1 = ℓ2 := by
        constructor
        · rintro ⟨q, hq⟩
          have h1 := ℓ1.isLt; have h2 := ℓ2.isLt
          have hq0 : q = 0 := by nlinarith
          subst hq0
          exact Fin.ext (by omega)
        · intro heq; subst heq; simp
      by_cases heq : ℓ1 = ℓ2
      · subst heq; simp
      · simp only [mt hiff.mp heq, heq, ↓reduceIte]
    -- Collapse cross terms
    have hc1 : (∑ z0 : Fin N, ∑ ℓ : Fin L, star (ω z0) ^ (ℓ.val + 1) * (star xTop ⬝ᵥ v ℓ)) = 0 := by
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun ℓ _ => by rw [← Finset.sum_mul, hsum_neg, zero_mul]
    have hc2 : (∑ z0 : Fin N, ∑ ℓ : Fin L, ω z0 ^ (ℓ.val + 1) * (star (v ℓ) ⬝ᵥ xTop)) = 0 := by
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun ℓ _ => by rw [← Finset.sum_mul, hsum_pos, zero_mul]
    have hc3 : (∑ z0 : Fin N, ∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
        (ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) =
        (N : ℂ) * ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ := by
      rw [Finset.sum_comm]
      calc ∑ ℓ1 : Fin L, ∑ z0 : Fin N, ∑ ℓ2 : Fin L,
              (ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)
          = ∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
              (∑ z0 : Fin N, ω z0 ^ (ℓ1.val + 1) * star (ω z0) ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2) := by
            refine Finset.sum_congr rfl fun ℓ1 _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun ℓ2 _ => by rw [Finset.sum_mul]
        _ = ∑ ℓ1 : Fin L, (N : ℂ) * (star (v ℓ1) ⬝ᵥ v ℓ1) := by
            refine Finset.sum_congr rfl fun ℓ1 _ => ?_
            simp_rw [hsum_diff]
            rw [Finset.sum_eq_single ℓ1]
            · simp
            · intro ℓ2 _ hne; simp [Ne.symm hne]
            · intro h; exact absurd (Finset.mem_univ ℓ1) h
        _ = (N : ℂ) * ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ := by rw [Finset.mul_sum]
    -- Telescoping Gram sum: ∑_ℓ ‖v ℓ‖² = xBotᴴ (Z' (I - W^L (Wᴴ)^L) Z'ᴴ) xBot
    have hCC : blockC Vm * (blockC Vm)ᴴ = 1 - W * Wᴴ := by
      have h1 := unitary_blocks_CC_star V.2
      have hZZ : Z' * Z'ᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using
          Matrix.mem_unitaryGroup_iff.mp (phaseDiag_mem_unitaryGroup n L z')
      have hWW : W * Wᴴ = blockD Vm * (blockD Vm)ᴴ := by
        simp only [W, Matrix.conjTranspose_mul, Matrix.mul_assoc]
        rw [← Matrix.mul_assoc Z', hZZ, Matrix.one_mul]
      rw [hWW]
      exact eq_sub_of_add_eq h1
    have hv_sum : ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ =
        star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot) := by
      have hv_each : ∀ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ =
          star xBot ⬝ᵥ ((Z' * (W ^ ℓ.val * (1 - W * Wᴴ) * (Wᴴ) ^ ℓ.val) * Z'ᴴ) *ᵥ xBot) := by
        intro ℓ
        simp only [v]
        rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
          Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
        congr 2
        rw [← hCC]
        simp [Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mul_assoc]
      simp_rw [hv_each]
      rw [← dotProduct_sum, ← Matrix.sum_mulVec, ← Matrix.sum_mul, ← Matrix.mul_sum,
        sum_telescope_gram]
    rw [hc1, hc2, hc3, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
      add_zero, add_zero, ← mul_add, hv_sum]
  -- Now bound each zrest's real value between (1 - r^(2L)) * ‖x‖² and ‖x‖²
  have hreal_bound : ∀ zrest : Fin (2 * L) → Fin N,
      let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
      let Z' := phaseDiag n L (s := s) z'
      let W := blockD Vm * Z'
      ((1 - r ^ (2 * L)) * ∑ i : Fin (k + s), ‖x i‖ ^ 2) ≤
        (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)).re ∧
      (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)).re ≤
        ∑ i : Fin (k + s), ‖x i‖ ^ 2 := by
    intro zrest
    dsimp only
    let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
    let Z' := phaseDiag n L (s := s) z'
    let W := blockD Vm * Z'
    have hZ'_u := phaseDiag_mem_unitaryGroup n L (s := s) z'
    have hW_norm : ‖W‖ ≤ r := by
      rw [l2_opNorm_mul_unitary_right _ hZ'_u]; exact hD
    let y : Fin s → ℂ := (Wᴴ) ^ L *ᵥ (Z'ᴴ *ᵥ xBot)
    have hquad_eq : star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot) =
        ((∑ i : Fin s, ‖xBot i‖ ^ 2 : ℝ) : ℂ) - ((∑ i : Fin s, ‖y i‖ ^ 2 : ℝ) : ℂ) := by
      have h1 : Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ =
          1 - (Z' * W ^ L) * (Z' * W ^ L)ᴴ := by
        have hZZ : Z' * Z'ᴴ = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hZ'_u
        rw [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, hZZ]
        simp [Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mul_assoc]
      rw [h1, Matrix.sub_mulVec, Matrix.one_mulVec, dotProduct_sub, ← sum_norm_sq_eq_star_dotProduct]
      congr 1
      rw [sum_norm_sq_eq_star_dotProduct]
      have hy : y = (Z' * W ^ L)ᴴ *ᵥ xBot := by
        simp [y, Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mulVec_mulVec]
      symm
      rw [hy, Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
        Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
    have hy_nonneg : 0 ≤ ∑ i : Fin s, ‖y i‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hy_le : ∑ i : Fin s, ‖y i‖ ^ 2 ≤ r ^ (2 * L) * ∑ i : Fin s, ‖xBot i‖ ^ 2 := by
      have hpow_norm : ‖(Wᴴ) ^ L‖ ≤ r ^ L := by
        have h1 : ‖(Wᴴ) ^ L‖ ≤ ‖Wᴴ‖ ^ L := l2_opNorm_pow_le Wᴴ L
        rw [Matrix.l2_opNorm_conjTranspose] at h1
        exact h1.trans (pow_le_pow_left₀ (norm_nonneg W) hW_norm L)
      have h2 := (l2_opNorm_le_iff (pow_nonneg hr0 L)).mp hpow_norm (Z'ᴴ *ᵥ xBot)
      have hZ'_iso : Z'ᴴᴴ * Z'ᴴ = 1 := by
        rw [Matrix.conjTranspose_conjTranspose]
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hZ'_u
      have h3 : ∑ i : Fin s, ‖(Z'ᴴ *ᵥ xBot) i‖ ^ 2 = ∑ i : Fin s, ‖xBot i‖ ^ 2 :=
        l2_opNorm_isometry_mul_vec_sq hZ'_iso xBot
      rw [h3, ← pow_mul, mul_comm L 2] at h2
      exact h2
    rw [hquad_eq, ← sum_norm_sq_eq_star_dotProduct xTop, Complex.add_re, Complex.sub_re,
      Complex.ofReal_re, Complex.ofReal_re, Complex.ofReal_re, hx_sq]
    have htop_nn : 0 ≤ ∑ a : Fin k, ‖xTop a‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hr_nn : 0 ≤ r ^ (2 * L) := pow_nonneg hr0 (2 * L)
    constructor <;> nlinarith
  -- Sum havg_z0 over all zrest and take real part!
  have hsum_real : ∑ p, ‖(fieldE_phase n L Vm *ᵥ x) p‖ ^ 2 =
      ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
        ∑ zrest : Fin (2 * L) → Fin N,
          let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
          let Z' := phaseDiag n L (s := s) z'
          let W := blockD Vm * Z'
          (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)).re := by
    have hC : ((∑ p, ‖(fieldE_phase n L Vm *ᵥ x) p‖ ^ 2 : ℝ) : ℂ) =
        ((2 ^ (2 * L * b) : ℕ) : ℂ)⁻¹ *
          ∑ zrest : Fin (2 * L) → Fin N,
            let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
            let Z' := phaseDiag n L (s := s) z'
            let W := blockD Vm * Z'
            (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)) := by
      rw [hsum_z, ← (splitFirstCoord n L).symm.sum_comp, Fintype.sum_prod_type, Finset.sum_comm]
      have havg_sum : (∑ zrest : Fin (2 * L) → Fin N, ∑ z0 : Fin N,
          star x ⬝ᵥ ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
            (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) =
          ∑ zrest : Fin (2 * L) → Fin N,
            (N : ℂ) * (let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest);
              let Z' := phaseDiag n L (s := s) z'; let W := blockD Vm * Z';
              star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((Z' * (1 - W ^ L * (Wᴴ) ^ L) * Z'ᴴ) *ᵥ xBot)) :=
        Finset.sum_congr rfl fun zrest _ => havg_z0 zrest
      change ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
          (∑ zrest : Fin (2 * L) → Fin N, ∑ z0 : Fin N,
            star x ⬝ᵥ ((truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
              (truncE n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) = _
      rw [havg_sum, ← Finset.mul_sum]
      rw [← mul_assoc]
      congr 1
      have hpow_q : freqQubits n L = b + 2 * L * b := by
        simp only [freqQubits, freqDims, b]; ring
      rw [hpow_q, pow_add]
      have hNb : (N : ℂ) = ((2 ^ b : ℕ) : ℂ) := rfl
      have hNne : ((2 ^ b : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by positivity)
      have h2ne : ((2 ^ (2 * L * b) : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by positivity)
      rw [hNb]; push_cast; field_simp [hNne, h2ne]
    have hre := congrArg Complex.re hC
    rw [Complex.ofReal_re] at hre
    rw [hre]
    have hinv_real : ((2 ^ (2 * L * b) : ℕ) : ℂ)⁻¹ = ((((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hinv_real, Complex.re_ofReal_mul, Complex.re_sum]
  rw [hsum_real]
  have hcard_zrest : (Fintype.card (Fin (2 * L) → Fin N) : ℝ) = ((2 ^ (2 * L * b) : ℕ) : ℝ) := by
    rw [Fintype.card_fun, Fintype.card_fin, Fintype.card_fin]
    norm_cast
    simp only [N, ← pow_mul, mul_comm b (2 * L)]
  have hpos_inv : 0 ≤ (((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹) := by positivity
  have hnz : ((2 ^ (2 * L * b) : ℕ) : ℝ) ≠ 0 := by positivity
  constructor
  · calc (1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2
        = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ * (((2 ^ (2 * L * b) : ℕ) : ℝ) *
            ((1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2)) := by field_simp [hnz]
      _ = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
            ∑ _zrest : Fin (2 * L) → Fin N, ((1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2) := by
          rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard_zrest]
      _ ≤ _ := mul_le_mul_of_nonneg_left
            (Finset.sum_le_sum fun zrest _ => (hreal_bound zrest).1) hpos_inv
  · calc _ ≤ ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
            ∑ _zrest : Fin (2 * L) → Fin N, (∑ i, ‖x i‖ ^ 2) :=
          mul_le_mul_of_nonneg_left
            (Finset.sum_le_sum fun zrest _ => (hreal_bound zrest).2) hpos_inv
      _ = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ * (((2 ^ (2 * L * b) : ℕ) : ℝ) * ∑ i, ‖x i‖ ^ 2) := by
          rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard_zrest]
      _ = ∑ i, ‖x i‖ ^ 2 := by field_simp [hnz]

/-- Proposition 4.2 (Gram matrix near-isometry for `fieldR_phase` and `fieldR_fourier`). -/
theorem fieldR_near_isometry {n k s L : ℕ} (hL : 1 ≤ L)
    (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hr0 : 0 ≤ r) (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r)
    (x : Fin (k + s) → ℂ) :
    (1 - r ^ (2 * L)) * (∑ i, ‖x i‖ ^ 2) ≤ ∑ p, ‖(fieldR_fourier n L (V : Matrix _ _ ℂ) *ᵥ x) p‖ ^ 2 ∧
    ∑ p, ‖(fieldR_fourier n L (V : Matrix _ _ ℂ) *ᵥ x) p‖ ^ 2 ≤ ∑ i, ‖x i‖ ^ 2 := by
  let Vm := (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  have hqft_eq : ∑ p, ‖(fieldR_fourier n L Vm *ᵥ x) p‖ ^ 2 =
      ∑ p, ‖(fieldR_phase n L Vm *ᵥ x) p‖ ^ 2 := by
    rw [fieldR_fourier, ← Matrix.mulVec_mulVec]
    have hQ : (multiQftTensor n k L)ᴴᴴ * (multiQftTensor n k L)ᴴ = 1 := by
      rw [Matrix.conjTranspose_conjTranspose]
      simpa [Matrix.star_eq_conjTranspose] using
        Matrix.mem_unitaryGroup_iff.mp (multiQftTensor_mem_unitaryGroup n k L)
    exact l2_opNorm_isometry_mul_vec_sq hQ (fieldR_phase n L Vm *ᵥ x)
  rw [hqft_eq]
  let b := freqBits n L
  let N := 2 ^ b
  have hN_pos : 0 < N := by positivity
  have hL_lt_N : L < N := L_lt_two_pow_freqBits hL
  have hsum_z : ((∑ p, ‖(fieldR_phase n L Vm *ᵥ x) p‖ ^ 2 : ℝ) : ℂ) =
      ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
        ∑ z : PhaseLabel n L, star x ⬝ᵥ ((truncR n L Vm z * (truncR n L Vm z)ᴴ) *ᵥ x) := by
    rw [sum_norm_sq_eq_star_dotProduct]
    have hfactor : ∀ z : PhaseLabel n L,
        ∑ a : Fin k,
          star ((fieldR_phase n L Vm *ᵥ x) (z, a)) * ((fieldR_phase n L Vm *ᵥ x) (z, a)) =
        ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
          star x ⬝ᵥ ((truncR n L Vm z * (truncR n L Vm z)ᴴ) *ᵥ x) := by
      intro z
      have h1 : ∀ a : Fin k,
          (fieldR_phase n L Vm *ᵥ x) (z, a) =
          ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * ((truncR n L Vm z)ᴴ *ᵥ x) a := by
        intro a
        simp only [Matrix.mulVec, dotProduct, fieldR_phase, Matrix.of_apply, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
      simp_rw [h1, star_mul']
      calc ∑ a : Fin k, (star (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) * star (((truncR n L Vm z)ᴴ *ᵥ x) a)) *
              (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * ((truncR n L Vm z)ᴴ *ᵥ x) a)
          = (star (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) * ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L) *
              (star ((truncR n L Vm z)ᴴ *ᵥ x) ⬝ᵥ ((truncR n L Vm z)ᴴ *ᵥ x)) := by
            simp only [dotProduct, Pi.star_apply, Finset.mul_sum]
            refine Finset.sum_congr rfl fun a _ => by ring
        _ = ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
              star x ⬝ᵥ ((truncR n L Vm z * (truncR n L Vm z)ᴴ) *ᵥ x) := by
            rw [inv_sqrt_two_pow_sq]
            congr 1
            rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
              Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
    change ∑ p : PhaseLabel n L × Fin k,
      star ((fieldR_phase n L Vm *ᵥ x) p) * (fieldR_phase n L Vm *ᵥ x) p = _
    rw [Fintype.sum_prod_type]
    simp_rw [hfactor, ← Finset.mul_sum]
  let xTop : Fin k → ℂ := fun a => x (Fin.castAdd s a)
  let xBot : Fin s → ℂ := fun b => x (Fin.natAdd k b)
  have hx_sq : ∑ i : Fin (k + s), ‖x i‖ ^ 2 = (∑ a : Fin k, ‖xTop a‖ ^ 2) + (∑ i : Fin s, ‖xBot i‖ ^ 2) :=
    sum_fin_add (fun i => ‖x i‖ ^ 2)
  have havg_z0 : ∀ zrest : Fin (2 * L) → Fin N,
      let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
      let Z' := phaseDiag n L (s := s) z'
      let W := Z'ᴴ * (blockD Vm)ᴴ
      (∑ z0 : Fin N, star x ⬝ᵥ ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
          (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) =
        (N : ℂ) * (star xTop ⬝ᵥ xTop +
          star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)) := by
    intro zrest
    dsimp only
    let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
    let Z' := phaseDiag n L (s := s) z'
    let W := Z'ᴴ * (blockD Vm)ᴴ
    let C0 := Z'ᴴ * (blockB Vm)ᴴ
    let ω : Fin N → ℂ := fun z0 =>
      Complex.exp (2 * Real.pi * Complex.I * (z0.val : ℂ) / (N : ℂ))
    have hω_pow : ∀ (z0 : Fin N) (m : ℕ), ω z0 ^ m =
        Complex.exp (2 * Real.pi * Complex.I * ((m * z0.val : ℕ) : ℂ) / (N : ℂ)) := by
      intro z0 m; rw [← Complex.exp_nat_mul]; congr 1; push_cast; ring
    have hω_conj : ∀ (z0 : Fin N), star (ω z0) =
        Complex.exp (2 * Real.pi * Complex.I * ((-(1 : ℤ) * (z0.val : ℤ) : ℤ) : ℂ) / (N : ℂ)) := by
      intro z0
      simp only [ω, Complex.star_def, ← Complex.exp_conj]
      congr 1
      simp only [map_div₀, map_mul, map_ofNat, map_natCast, Complex.conj_ofReal, Complex.conj_I]
      push_cast; ring
    let v : Fin L → (Fin k → ℂ) := fun ℓ => (W ^ ℓ.val * C0)ᴴ *ᵥ xBot
    have hterm_z0 : ∀ z0 : Fin N,
        star x ⬝ᵥ ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
            (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x) =
        star xTop ⬝ᵥ xTop +
        (∑ ℓ : Fin L, ω z0 ^ (ℓ.val + 1) * (star xTop ⬝ᵥ v ℓ)) +
        (∑ ℓ : Fin L, star (ω z0) ^ (ℓ.val + 1) * (star (v ℓ) ⬝ᵥ xTop)) +
        (∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
          (star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) := by
      intro z0
      have hZ := phaseDiag_split_first (n := n) (L := L) (s := s) z0 zrest
      have hvec : (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x =
          xTop + ∑ ℓ : Fin L, ω z0 ^ (ℓ.val + 1) • v ℓ := by
        ext a
        simp only [Matrix.mulVec, dotProduct, Matrix.conjTranspose_apply, truncR, stackMat,
          Matrix.of_apply, Pi.add_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
        rw [sum_fin_add]
        simp only [Fin.addCases_left, Fin.addCases_right]
        congr 1
        · rw [Finset.sum_eq_single a]
          · simp [xTop]
          · intro b _ hba; simp [Matrix.one_apply_ne hba]
          · intro h; exact absurd (Finset.mem_univ a) h
        · have hpow_smul : ∀ ℓ : Fin L,
              ((phaseDiag n L ((splitFirstCoord n L).symm (z0, zrest)))ᴴ * (blockD Vm)ᴴ) ^ ℓ.val *
                (phaseDiag n L ((splitFirstCoord n L).symm (z0, zrest)))ᴴ * (blockB Vm)ᴴ =
              (star (ω z0) ^ (ℓ.val + 1)) • (W ^ ℓ.val * C0) := by
            intro ℓ
            rw [hZ]
            change ((ω z0 • Z')ᴴ * (blockD Vm)ᴴ) ^ ℓ.val * (ω z0 • Z')ᴴ * (blockB Vm)ᴴ = _
            have h1 : (ω z0 • Z')ᴴ * (blockD Vm)ᴴ = star (ω z0) • W := by
              simp [W, Matrix.conjTranspose_smul]
            rw [h1, smul_pow, Matrix.conjTranspose_smul]
            simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.mul_assoc, C0]
            congr 1; rw [pow_succ']
          simp_rw [hpow_smul]
          simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, star_sum, star_mul',
            star_pow, star_star, Finset.sum_mul, Finset.mul_sum, v, Matrix.mulVec, dotProduct,
            Matrix.conjTranspose_apply]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun ℓ _ => Finset.sum_congr rfl fun j _ => ?_
          simp only [xBot]; ring
      have hquad : star x ⬝ᵥ ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
          (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x) =
          star ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x) ⬝ᵥ
            ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ *ᵥ x) := by
        symm
        rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
          Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
      rw [hquad, hvec]
      simp only [star_add, star_sum, star_smul, star_pow, add_dotProduct, dotProduct_add,
        sum_dotProduct, dotProduct_sum, smul_dotProduct, dotProduct_smul, smul_eq_mul,
        mul_add, Finset.sum_add_distrib, Finset.mul_sum]
      have hdouble :
          (∑ x_1 : Fin L, ∑ x_2 : Fin L,
            ω z0 ^ (x_1.val + 1) * (star (ω z0) ^ (x_2.val + 1) * star (v x_2) ⬝ᵥ v x_1)) =
          (∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
            (star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun ℓ1 _ => Finset.sum_congr rfl fun ℓ2 _ => by ring
      rw [hdouble]
      ring
    simp_rw [hterm_z0]
    rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Finset.sum_add_distrib]
    have hsum_pos : ∀ ℓ : Fin L, ∑ z0 : Fin N, ω z0 ^ (ℓ.val + 1) = 0 := by
      intro ℓ
      have h := sum_root_of_unity N hN_pos ((ℓ.val + 1 : ℕ) : ℤ)
      have hndvd : ¬ (N : ℤ) ∣ ((ℓ.val + 1 : ℕ) : ℤ) := by
        intro hdvd
        have hle : N ≤ ℓ.val + 1 := Int.ofNat_le.mp (Int.le_of_dvd (by positivity) hdvd)
        have := ℓ.isLt; omega
      rw [ite_eq_right_iff.mpr fun hd => absurd hd hndvd] at h
      rw [← h]
      refine Finset.sum_congr rfl fun z0 _ => ?_
      rw [hω_pow]; congr 1
    have hsum_neg : ∀ ℓ : Fin L, ∑ z0 : Fin N, star (ω z0) ^ (ℓ.val + 1) = 0 := by
      intro ℓ
      have := congrArg star (hsum_pos ℓ)
      simpa [star_sum, star_pow] using this
    have hsum_diff : ∀ ℓ1 ℓ2 : Fin L,
        ∑ z0 : Fin N, star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1) =
        if ℓ1 = ℓ2 then (N : ℂ) else 0 := by
      intro ℓ1 ℓ2
      have h := sum_root_of_unity N hN_pos (((ℓ2.val : ℤ) - (ℓ1.val : ℤ)))
      have hterm : ∀ z0 : Fin N,
          star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1) =
          Complex.exp (2 * Real.pi * Complex.I *
            ((((ℓ2.val : ℤ) - (ℓ1.val : ℤ)) * (z0.val : ℤ) : ℤ) : ℂ) / (N : ℂ)) := by
        intro z0
        rw [hω_pow, hω_conj, ← Complex.exp_nat_mul, ← Complex.exp_add]
        congr 1; push_cast; ring
      simp_rw [hterm, h]
      have hiff : (N : ℤ) ∣ ((ℓ2.val : ℤ) - (ℓ1.val : ℤ)) ↔ ℓ1 = ℓ2 := by
        constructor
        · rintro ⟨q, hq⟩
          have h1 := ℓ1.isLt; have h2 := ℓ2.isLt
          have hq0 : q = 0 := by nlinarith
          subst hq0
          exact Fin.ext (by omega)
        · intro heq; subst heq; simp
      by_cases heq : ℓ1 = ℓ2
      · subst heq; simp
      · simp only [mt hiff.mp heq, heq, ↓reduceIte]
    have hc1 : (∑ z0 : Fin N, ∑ ℓ : Fin L, ω z0 ^ (ℓ.val + 1) * (star xTop ⬝ᵥ v ℓ)) = 0 := by
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun ℓ _ => by rw [← Finset.sum_mul, hsum_pos, zero_mul]
    have hc2 : (∑ z0 : Fin N, ∑ ℓ : Fin L, star (ω z0) ^ (ℓ.val + 1) * (star (v ℓ) ⬝ᵥ xTop)) = 0 := by
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun ℓ _ => by rw [← Finset.sum_mul, hsum_neg, zero_mul]
    have hc3 : (∑ z0 : Fin N, ∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
        (star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)) =
        (N : ℂ) * ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ := by
      rw [Finset.sum_comm]
      calc ∑ ℓ1 : Fin L, ∑ z0 : Fin N, ∑ ℓ2 : Fin L,
              (star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2)
          = ∑ ℓ1 : Fin L, ∑ ℓ2 : Fin L,
              (∑ z0 : Fin N, star (ω z0) ^ (ℓ1.val + 1) * ω z0 ^ (ℓ2.val + 1)) * (star (v ℓ1) ⬝ᵥ v ℓ2) := by
            refine Finset.sum_congr rfl fun ℓ1 _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun ℓ2 _ => by rw [Finset.sum_mul]
        _ = ∑ ℓ1 : Fin L, (N : ℂ) * (star (v ℓ1) ⬝ᵥ v ℓ1) := by
            refine Finset.sum_congr rfl fun ℓ1 _ => ?_
            simp_rw [hsum_diff]
            rw [Finset.sum_eq_single ℓ1]
            · simp
            · intro ℓ2 _ hne; simp [Ne.symm hne]
            · intro h; exact absurd (Finset.mem_univ ℓ1) h
        _ = (N : ℂ) * ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ := by rw [Finset.mul_sum]
    have hC0 : C0 * C0ᴴ = 1 - W * Wᴴ := by
      have h1 := unitary_blocks_BB_star V.2
      have hZZ : Z'ᴴ * Z' = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using
          Matrix.mem_unitaryGroup_iff'.mp (phaseDiag_mem_unitaryGroup n L z')
      calc C0 * C0ᴴ = Z'ᴴ * ((blockB Vm)ᴴ * blockB Vm) * Z' := by
            simp [C0, Matrix.conjTranspose_mul, Matrix.mul_assoc]
        _ = Z'ᴴ * (1 - (blockD Vm)ᴴ * blockD Vm) * Z' := by rw [eq_sub_of_add_eq h1]
        _ = Z'ᴴ * Z' - (Z'ᴴ * (blockD Vm)ᴴ) * (blockD Vm * Z') := by
            simp [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
        _ = 1 - W * Wᴴ := by simp [W, hZZ, Matrix.conjTranspose_mul]
    have hv_sum : ∑ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ =
        star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot) := by
      have hv_each : ∀ ℓ : Fin L, star (v ℓ) ⬝ᵥ v ℓ =
          star xBot ⬝ᵥ ((W ^ ℓ.val * (1 - W * Wᴴ) * (Wᴴ) ^ ℓ.val) *ᵥ xBot) := by
        intro ℓ
        simp only [v]
        rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
          Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
        congr 2
        rw [← hC0]
        simp [Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mul_assoc]
      simp_rw [hv_each]
      rw [← dotProduct_sum, ← Matrix.sum_mulVec, sum_telescope_gram]
    rw [hc1, hc2, hc3, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
      add_zero, add_zero, ← mul_add, hv_sum]
  have hreal_bound : ∀ zrest : Fin (2 * L) → Fin N,
      let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
      let Z' := phaseDiag n L (s := s) z'
      let W := Z'ᴴ * (blockD Vm)ᴴ
      ((1 - r ^ (2 * L)) * ∑ i : Fin (k + s), ‖x i‖ ^ 2) ≤
        (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)).re ∧
      (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)).re ≤
        ∑ i : Fin (k + s), ‖x i‖ ^ 2 := by
    intro zrest
    dsimp only
    let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
    let Z' := phaseDiag n L (s := s) z'
    let W := Z'ᴴ * (blockD Vm)ᴴ
    have hZ'_u := phaseDiag_mem_unitaryGroup n L (s := s) z'
    have hW_norm : ‖W‖ ≤ r := by
      simp only [W]
      rw [← Matrix.star_eq_conjTranspose, l2_opNorm_mul_unitary_left (Unitary.star_mem hZ'_u),
        Matrix.l2_opNorm_conjTranspose]
      exact hD
    let y : Fin s → ℂ := (Wᴴ) ^ L *ᵥ xBot
    have hquad_eq : star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot) =
        ((∑ i : Fin s, ‖xBot i‖ ^ 2 : ℝ) : ℂ) - ((∑ i : Fin s, ‖y i‖ ^ 2 : ℝ) : ℂ) := by
      rw [Matrix.sub_mulVec, Matrix.one_mulVec, dotProduct_sub, ← sum_norm_sq_eq_star_dotProduct]
      congr 1
      rw [sum_norm_sq_eq_star_dotProduct]
      simp only [y]
      symm
      rw [Matrix.star_mulVec, ← Matrix.conjTranspose_pow, Matrix.conjTranspose_conjTranspose,
        Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul, ← Matrix.dotProduct_mulVec]
    have hy_nonneg : 0 ≤ ∑ i : Fin s, ‖y i‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hy_le : ∑ i : Fin s, ‖y i‖ ^ 2 ≤ r ^ (2 * L) * ∑ i : Fin s, ‖xBot i‖ ^ 2 := by
      have hpow_norm : ‖(Wᴴ) ^ L‖ ≤ r ^ L := by
        have h1 : ‖(Wᴴ) ^ L‖ ≤ ‖Wᴴ‖ ^ L := l2_opNorm_pow_le Wᴴ L
        rw [Matrix.l2_opNorm_conjTranspose] at h1
        exact h1.trans (pow_le_pow_left₀ (norm_nonneg W) hW_norm L)
      have h2 := (l2_opNorm_le_iff (pow_nonneg hr0 L)).mp hpow_norm xBot
      rw [← pow_mul, mul_comm L 2] at h2
      exact h2
    rw [hquad_eq, ← sum_norm_sq_eq_star_dotProduct xTop, Complex.add_re, Complex.sub_re,
      Complex.ofReal_re, Complex.ofReal_re, Complex.ofReal_re, hx_sq]
    have htop_nn : 0 ≤ ∑ a : Fin k, ‖xTop a‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hr_nn : 0 ≤ r ^ (2 * L) := pow_nonneg hr0 (2 * L)
    constructor <;> nlinarith
  have hsum_real : ∑ p, ‖(fieldR_phase n L Vm *ᵥ x) p‖ ^ 2 =
      ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
        ∑ zrest : Fin (2 * L) → Fin N,
          let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
          let Z' := phaseDiag n L (s := s) z'
          let W := Z'ᴴ * (blockD Vm)ᴴ
          (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)).re := by
    have hC : ((∑ p, ‖(fieldR_phase n L Vm *ᵥ x) p‖ ^ 2 : ℝ) : ℂ) =
        ((2 ^ (2 * L * b) : ℕ) : ℂ)⁻¹ *
          ∑ zrest : Fin (2 * L) → Fin N,
            let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest)
            let Z' := phaseDiag n L (s := s) z'
            let W := Z'ᴴ * (blockD Vm)ᴴ
            (star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)) := by
      rw [hsum_z, ← (splitFirstCoord n L).symm.sum_comp, Fintype.sum_prod_type, Finset.sum_comm]
      have havg_sum : (∑ zrest : Fin (2 * L) → Fin N, ∑ z0 : Fin N,
          star x ⬝ᵥ ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
            (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) =
          ∑ zrest : Fin (2 * L) → Fin N,
            (N : ℂ) * (let z' := (splitFirstCoord n L).symm (⟨0, hN_pos⟩, zrest);
              let Z' := phaseDiag n L (s := s) z'; let W := Z'ᴴ * (blockD Vm)ᴴ;
              star xTop ⬝ᵥ xTop + star xBot ⬝ᵥ ((1 - W ^ L * (Wᴴ) ^ L) *ᵥ xBot)) :=
        Finset.sum_congr rfl fun zrest _ => havg_z0 zrest
      change ((2 ^ freqQubits n L : ℕ) : ℂ)⁻¹ *
          (∑ zrest : Fin (2 * L) → Fin N, ∑ z0 : Fin N,
            star x ⬝ᵥ ((truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)) *
              (truncR n L Vm ((splitFirstCoord n L).symm (z0, zrest)))ᴴ) *ᵥ x)) = _
      rw [havg_sum, ← Finset.mul_sum]
      rw [← mul_assoc]
      congr 1
      have hpow_q : freqQubits n L = b + 2 * L * b := by
        simp only [freqQubits, freqDims, b]; ring
      rw [hpow_q, pow_add]
      have hNb : (N : ℂ) = ((2 ^ b : ℕ) : ℂ) := rfl
      have hNne : ((2 ^ b : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by positivity)
      have h2ne : ((2 ^ (2 * L * b) : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by positivity)
      rw [hNb]; push_cast; field_simp [hNne, h2ne]
    have hre := congrArg Complex.re hC
    rw [Complex.ofReal_re] at hre
    rw [hre]
    have hinv_real : ((2 ^ (2 * L * b) : ℕ) : ℂ)⁻¹ = ((((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ : ℝ) : ℂ) := by
      push_cast; rfl
    rw [hinv_real, Complex.re_ofReal_mul, Complex.re_sum]
  rw [hsum_real]
  have hcard_zrest : (Fintype.card (Fin (2 * L) → Fin N) : ℝ) = ((2 ^ (2 * L * b) : ℕ) : ℝ) := by
    rw [Fintype.card_fun, Fintype.card_fin, Fintype.card_fin]
    norm_cast
    simp only [N, ← pow_mul, mul_comm b (2 * L)]
  have hpos_inv : 0 ≤ (((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹) := by positivity
  have hnz : ((2 ^ (2 * L * b) : ℕ) : ℝ) ≠ 0 := by positivity
  constructor
  · calc (1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2
        = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ * (((2 ^ (2 * L * b) : ℕ) : ℝ) *
            ((1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2)) := by field_simp [hnz]
      _ = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
            ∑ _zrest : Fin (2 * L) → Fin N, ((1 - r ^ (2 * L)) * ∑ i, ‖x i‖ ^ 2) := by
          rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard_zrest]
      _ ≤ _ := mul_le_mul_of_nonneg_left
            (Finset.sum_le_sum fun zrest _ => (hreal_bound zrest).1) hpos_inv
  · calc _ ≤ ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ *
            ∑ _zrest : Fin (2 * L) → Fin N, (∑ i, ‖x i‖ ^ 2) :=
          mul_le_mul_of_nonneg_left
            (Finset.sum_le_sum fun zrest _ => (hreal_bound zrest).2) hpos_inv
      _ = ((2 ^ (2 * L * b) : ℕ) : ℝ)⁻¹ * (((2 ^ (2 * L * b) : ℕ) : ℝ) * ∑ i, ‖x i‖ ^ 2) := by
          rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard_zrest]
      _ = ∑ i, ‖x i‖ ^ 2 := by field_simp [hnz]

lemma l2_opNorm_fieldE_phase_le_one {n k s L : ℕ} (hL : 1 ≤ L)
    (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hr0 : 0 ≤ r) (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r) :
    ‖fieldE_phase n L (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ 1 := by
  rw [l2_opNorm_le_iff zero_le_one]
  intro x
  have hQ : (multiQftTensor n k L)ᴴ * multiQftTensor n k L = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using
      Matrix.mem_unitaryGroup_iff'.mp (multiQftTensor_mem_unitaryGroup n k L)
  rw [one_pow, one_mul, ← multiQftTensor_mul_fieldE_fourier, ← Matrix.mulVec_mulVec,
    l2_opNorm_isometry_mul_vec_sq hQ]
  exact (fieldE_near_isometry hL V hr0 hD x).2

/-- Helper: finite geometric series telescoping for matrices. -/
lemma one_sub_mul_geom_sum {s : ℕ} (M : Matrix (Fin s) (Fin s) ℂ) (L : ℕ) :
    (1 - M) * (∑ ℓ : Fin L, M ^ ℓ.val) = 1 - M ^ L := by
  induction L with
  | zero => simp
  | succ L ih =>
    rw [Fin.sum_univ_castSucc, Matrix.mul_add]
    simp only [Fin.val_castSucc, Fin.val_last]
    rw [ih]
    simp only [Matrix.sub_mul, Matrix.one_mul, pow_succ']
    abel

/-- Proposition 4.2 (Intertwining bound `‖F̃ ℰ_L - ℛ_L V‖ ≤ 2 r^L / (1 - r)`). -/
theorem field_intertwining {n k s L : ℕ}
    (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hr0 : 0 ≤ r) (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r)
    (hr1 : r < 1) :
    ‖transferBlockDiag (n := n) (L := L) V hD hr1 *
        fieldE_phase n L (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) -
      fieldR_phase n L (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) *
        (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤
      2 * r ^ L / (1 - r) := by
  let Vm := (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  have hpos : 0 < 1 - r := by linarith
  have hτ_nn : 0 ≤ r ^ L / (1 - r) := div_nonneg (pow_nonneg hr0 L) (le_of_lt hpos)
  -- Pointwise norm bound for each z : PhaseLabel n L
  have hpointwise : ∀ z : PhaseLabel n L,
      let Fz := (transferUnitary (n := n) (L := L) V hD hr1 z : Matrix (Fin k) (Fin k) ℂ)
      ‖Fz * (truncE n L Vm z)ᴴ - (truncR n L Vm z)ᴴ * Vm‖ ≤ 2 * r ^ L / (1 - r) := by
    intro z
    dsimp only
    let Z := phaseDiag n L (s := s) z
    have hZ_u := phaseDiag_mem_unitaryGroup n L (s := s) z
    let DZ := blockD Vm * Z
    have hDZ : ‖DZ‖ ≤ r := by
      rw [l2_opNorm_mul_unitary_right _ hZ_u]; exact hD
    have hDZ_inv := isUnit_one_sub_of_norm_le hDZ hr1
    let X := (1 - DZ)⁻¹ * blockC Vm
    let Fz := (transferUnitary (n := n) (L := L) V hD hr1 z : Matrix (Fin k) (Fin k) ℂ)
    have hFz_def : Fz = blockA Vm + blockB Vm * Z * X := rfl
    have hFz_u := (transferUnitary (n := n) (L := L) V hD hr1 z).2
    let Ez : Matrix (Fin (k + s)) (Fin k) ℂ := stackMat 1 (Z * X)
    let Oz : Matrix (Fin (k + s)) (Fin k) ℂ := stackMat Fz X
    let Y := X * Fzᴴ
    let Rz : Matrix (Fin (k + s)) (Fin k) ℂ := stackMat 1 Y
    have hVE : Vm * Ez = Oz := by
      rw [mul_stackMat]
      congr 1
      · simp [hFz_def, Matrix.mul_assoc]
      · have hinv : (1 - DZ) * (1 - DZ)⁻¹ = 1 :=
          Matrix.mul_nonsing_inv (1 - DZ) ((Matrix.isUnit_iff_isUnit_det (1 - DZ)).mp hDZ_inv.1)
        have h1 : (1 - DZ) * X = blockC Vm := by
          simp only [X, ← Matrix.mul_assoc, hinv, Matrix.one_mul]
        have h2 : X - DZ * X = blockC Vm := by simpa [Matrix.sub_mul, Matrix.one_mul] using h1
        calc blockC Vm * (1 : Matrix (Fin k) (Fin k) ℂ) + blockD Vm * (Z * X)
            = (X - DZ * X) + DZ * X := by rw [Matrix.mul_one, h2, ← Matrix.mul_assoc]
          _ = X := sub_add_cancel _ _
    -- Exact intertwining: Fz * Ezᴴ = Rzᴴ * Vm
    have hinter : Fz * Ezᴴ = Rzᴴ * Vm := by
      have hOR : Oz * Fzᴴ = Rz := by
        ext i j
        simp only [Matrix.mul_apply, Oz, Rz, stackMat, Matrix.of_apply, Y]
        refine Fin.addCases (fun a => ?_) (fun b => ?_) i
        · simp only [Fin.addCases_left]
          have hFF : Fz * Fzᴴ = 1 := by
            simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hFz_u
          have := congrFun (congrFun hFF a) j
          simpa [Matrix.mul_apply] using this
        · simp
      have hVV : Vmᴴ * Vm = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp V.2
      have h1 : Vmᴴ * Rz = Ez * Fzᴴ := by
        calc Vmᴴ * Rz = Vmᴴ * (Oz * Fzᴴ) := by rw [hOR]
          _ = (Vmᴴ * Vm) * Ez * Fzᴴ := by rw [← hVE]; simp [Matrix.mul_assoc]
          _ = Ez * Fzᴴ := by rw [hVV, Matrix.one_mul]
      have h2 := congrArg Matrix.conjTranspose h1
      simpa [Matrix.conjTranspose_mul] using h2.symm
    -- Y = (1 - Zᴴ Dᴴ)⁻¹ * Zᴴ * Bᴴ
    have hZD : ‖Zᴴ * (blockD Vm)ᴴ‖ ≤ r := by
      rw [← Matrix.conjTranspose_mul, Matrix.l2_opNorm_conjTranspose]; exact hDZ
    have hZD_inv := isUnit_one_sub_of_norm_le hZD hr1
    have hY_eq : Y = (1 - Zᴴ * (blockD Vm)ᴴ)⁻¹ * Zᴴ * (blockB Vm)ᴴ := by
      have h1 : Vmᴴ * Rz = Ez * Fzᴴ := by
        have := congrArg Matrix.conjTranspose hinter
        simpa [Matrix.conjTranspose_mul] using this.symm
      -- Bottom block of Vmᴴ * Rz = Ez * Fzᴴ gives Bᴴ + Dᴴ * Y = Z * Y
      have hbot : (blockB Vm)ᴴ + (blockD Vm)ᴴ * Y = Z * Y := by
        ext i j
        have hij := congrFun (congrFun h1 (Fin.natAdd k i)) j
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Rz, Ez, stackMat,
          Matrix.of_apply] at hij
        rw [sum_fin_add] at hij
        simp only [Fin.addCases_left, Fin.addCases_right] at hij
        have hLHS1 : (∑ a : Fin k, star (Vm (Fin.castAdd s a) (Fin.natAdd k i)) *
            (1 : Matrix (Fin k) (Fin k) ℂ) a j) = (blockB Vm)ᴴ i j := by
          rw [Finset.sum_eq_single j]
          · simp [blockB]
          · intro a _ haj; simp [Matrix.one_apply_ne haj]
          · intro h; exact absurd (Finset.mem_univ j) h
        have hLHS2 : (∑ b : Fin s, star (Vm (Fin.natAdd k b) (Fin.natAdd k i)) * Y b j) =
            ((blockD Vm)ᴴ * Y) i j := by
          simp [Matrix.mul_apply, Matrix.conjTranspose_apply, blockD]
        have hRHS : (∑ a : Fin k, (Z * X) i a * star (Fz j a)) = (Z * Y) i j := by
          have hZY : Z * Y = (Z * X) * Fzᴴ := by simp [Y, Matrix.mul_assoc]
          rw [hZY]
          simp [Matrix.mul_apply, Matrix.conjTranspose_apply]
        rw [Matrix.add_apply, ← hLHS1, ← hLHS2, ← hRHS]
        exact hij
      have hmulZ : (1 - Zᴴ * (blockD Vm)ᴴ) * Y = Zᴴ * (blockB Vm)ᴴ := by
        have hZZ : Zᴴ * Z = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hZ_u
        have h2 : Zᴴ * ((blockB Vm)ᴴ + (blockD Vm)ᴴ * Y) = Zᴴ * (Z * Y) := congrArg (Zᴴ * ·) hbot
        rw [Matrix.mul_add, ← Matrix.mul_assoc Zᴴ Z, hZZ, Matrix.one_mul] at h2
        calc (1 - Zᴴ * (blockD Vm)ᴴ) * Y
            = Y - Zᴴ * ((blockD Vm)ᴴ * Y) := by simp [Matrix.sub_mul, Matrix.mul_assoc]
          _ = (Zᴴ * (blockB Vm)ᴴ + Zᴴ * ((blockD Vm)ᴴ * Y)) - Zᴴ * ((blockD Vm)ᴴ * Y) := by
              rw [h2]
          _ = Zᴴ * (blockB Vm)ᴴ := add_sub_cancel_right _ _
      have hinvL : (1 - Zᴴ * (blockD Vm)ᴴ)⁻¹ * (1 - Zᴴ * (blockD Vm)ᴴ) = 1 :=
        Matrix.nonsing_inv_mul _ ((Matrix.isUnit_iff_isUnit_det _).mp hZD_inv.1)
      calc Y = ((1 - Zᴴ * (blockD Vm)ᴴ)⁻¹ * (1 - Zᴴ * (blockD Vm)ᴴ)) * Y := by
            rw [hinvL, Matrix.one_mul]
        _ = (1 - Zᴴ * (blockD Vm)ᴴ)⁻¹ * (Zᴴ * (blockB Vm)ᴴ) := by rw [Matrix.mul_assoc, hmulZ]
        _ = (1 - Zᴴ * (blockD Vm)ᴴ)⁻¹ * Zᴴ * (blockB Vm)ᴴ := by rw [Matrix.mul_assoc]
    -- Helper: norm of stacked [0; M] equals ‖M‖
    have hstack0 : ∀ M : Matrix (Fin s) (Fin k) ℂ, ‖stackMat (0 : Matrix (Fin k) (Fin k) ℂ) M‖ ≤ ‖M‖ := by
      intro M
      rw [l2_opNorm_le_iff (norm_nonneg M)]
      intro v
      rw [sum_fin_add]
      have htop : ∀ a : Fin k, (stackMat (0 : Matrix (Fin k) (Fin k) ℂ) M *ᵥ v) (Fin.castAdd s a) = 0 := by
        intro a; simp [Matrix.mulVec, dotProduct, stackMat]
      have hbot' : ∀ b : Fin s, (stackMat (0 : Matrix (Fin k) (Fin k) ℂ) M *ᵥ v) (Fin.natAdd k b) = (M *ᵥ v) b := by
        intro b; simp [Matrix.mulVec, dotProduct, stackMat]
      simp_rw [htop, hbot']
      simp only [norm_zero, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow,
        Finset.sum_const_zero, zero_add]
      exact (l2_opNorm_le_iff (norm_nonneg M)).mp le_rfl v
    -- Bound ‖Ez - truncE‖ ≤ r^L / (1 - r)
    have hE_diff : ‖Ez - truncE n L Vm z‖ ≤ r ^ L / (1 - r) := by
      have hsub : Ez - truncE n L Vm z = stackMat 0 (Z * (DZ ^ L * X)) := by
        have hinvL : (1 - DZ)⁻¹ * (1 - DZ) = 1 :=
          Matrix.nonsing_inv_mul _ ((Matrix.isUnit_iff_isUnit_det _).mp hDZ_inv.1)
        have hinvR : (1 - DZ) * (1 - DZ)⁻¹ = 1 :=
          Matrix.mul_nonsing_inv _ ((Matrix.isUnit_iff_isUnit_det _).mp hDZ_inv.1)
        have hgeom : (∑ ℓ : Fin L, DZ ^ ℓ.val) * blockC Vm = (1 - DZ ^ L) * X := by
          have h1 := one_sub_mul_geom_sum DZ L
          have h2 : (∑ ℓ : Fin L, DZ ^ ℓ.val) = (1 - DZ)⁻¹ * (1 - DZ ^ L) := by
            calc ∑ ℓ : Fin L, DZ ^ ℓ.val
                = ((1 - DZ)⁻¹ * (1 - DZ)) * (∑ ℓ : Fin L, DZ ^ ℓ.val) := by rw [hinvL, Matrix.one_mul]
              _ = (1 - DZ)⁻¹ * (1 - DZ ^ L) := by rw [Matrix.mul_assoc, h1]
          have hcomm : (1 - DZ)⁻¹ * (1 - DZ ^ L) = (1 - DZ ^ L) * (1 - DZ)⁻¹ := by
            have h3 : (1 - DZ ^ L) * (1 - DZ) = (1 - DZ) * (1 - DZ ^ L) := by
              simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, Matrix.one_mul,
                ← pow_succ, ← pow_succ']
              abel
            calc (1 - DZ)⁻¹ * (1 - DZ ^ L)
                = (1 - DZ)⁻¹ * (1 - DZ ^ L) * ((1 - DZ) * (1 - DZ)⁻¹) := by
                  rw [hinvR, Matrix.mul_one]
              _ = (1 - DZ)⁻¹ * ((1 - DZ ^ L) * (1 - DZ)) * (1 - DZ)⁻¹ := by
                  simp only [Matrix.mul_assoc]
              _ = ((1 - DZ)⁻¹ * (1 - DZ)) * (1 - DZ ^ L) * (1 - DZ)⁻¹ := by
                  rw [h3]; simp only [Matrix.mul_assoc]
              _ = (1 - DZ ^ L) * (1 - DZ)⁻¹ := by rw [hinvL, Matrix.one_mul]
          rw [h2, hcomm, Matrix.mul_assoc]
        ext i j
        simp only [Matrix.sub_apply, Ez, truncE, stackMat, Matrix.of_apply]
        refine Fin.addCases (fun a => by simp) (fun b => ?_) i
        simp only [Fin.addCases_right]
        have hsum_Z : (∑ ℓ : Fin L, Z * (blockD Vm * Z) ^ ℓ.val * blockC Vm) =
            Z * ((∑ ℓ : Fin L, DZ ^ ℓ.val) * blockC Vm) := by
          rw [Matrix.sum_mul, Matrix.mul_sum]; simp [DZ, Matrix.mul_assoc]
        rw [hsum_Z, hgeom]
        have hdiff_mat : Z * X - Z * ((1 - DZ ^ L) * X) = Z * (DZ ^ L * X) := by
          simp [Matrix.sub_mul, Matrix.mul_sub]
        exact congrFun (congrFun hdiff_mat b) j
      rw [hsub]
      refine (hstack0 _).trans ?_
      rw [l2_opNorm_mul_unitary_left hZ_u]
      have hDZL : ‖DZ ^ L‖ ≤ r ^ L :=
        (l2_opNorm_pow_le DZ L).trans (pow_le_pow_left₀ (norm_nonneg _) hDZ L)
      have hX_norm : ‖X‖ ≤ 1 / (1 - r) := by
        calc ‖X‖ ≤ ‖(1 - DZ)⁻¹‖ * ‖blockC Vm‖ := Matrix.l2_opNorm_mul _ _
          _ ≤ (1 / (1 - r)) * 1 := mul_le_mul hDZ_inv.2 (l2_opNorm_blockC_le_one V.2) (norm_nonneg _) (by positivity)
          _ = 1 / (1 - r) := mul_one _
      calc ‖DZ ^ L * X‖ ≤ ‖DZ ^ L‖ * ‖X‖ := Matrix.l2_opNorm_mul _ _
        _ ≤ r ^ L * (1 / (1 - r)) := mul_le_mul hDZL hX_norm (norm_nonneg _) (pow_nonneg hr0 L)
        _ = r ^ L / (1 - r) := by ring
    -- Bound ‖Rz - truncR‖ ≤ r^L / (1 - r)
    have hR_diff : ‖Rz - truncR n L Vm z‖ ≤ r ^ L / (1 - r) := by
      let W := Zᴴ * (blockD Vm)ᴴ
      have hsub : Rz - truncR n L Vm z = stackMat 0 (W ^ L * Y) := by
        have hinvL : (1 - W)⁻¹ * (1 - W) = 1 :=
          Matrix.nonsing_inv_mul _ ((Matrix.isUnit_iff_isUnit_det _).mp hZD_inv.1)
        have hinvR : (1 - W) * (1 - W)⁻¹ = 1 :=
          Matrix.mul_nonsing_inv _ ((Matrix.isUnit_iff_isUnit_det _).mp hZD_inv.1)
        have hgeom : (∑ ℓ : Fin L, W ^ ℓ.val * Zᴴ * (blockB Vm)ᴴ) = (1 - W ^ L) * Y := by
          have h1 := one_sub_mul_geom_sum W L
          have h2 : (∑ ℓ : Fin L, W ^ ℓ.val) = (1 - W)⁻¹ * (1 - W ^ L) := by
            calc ∑ ℓ : Fin L, W ^ ℓ.val
                = ((1 - W)⁻¹ * (1 - W)) * (∑ ℓ : Fin L, W ^ ℓ.val) := by rw [hinvL, Matrix.one_mul]
              _ = (1 - W)⁻¹ * (1 - W ^ L) := by rw [Matrix.mul_assoc, h1]
          have hcomm : (1 - W)⁻¹ * (1 - W ^ L) = (1 - W ^ L) * (1 - W)⁻¹ := by
            have h3 : (1 - W ^ L) * (1 - W) = (1 - W) * (1 - W ^ L) := by
              simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, Matrix.one_mul,
                ← pow_succ, ← pow_succ']
              abel
            calc (1 - W)⁻¹ * (1 - W ^ L)
                = (1 - W)⁻¹ * (1 - W ^ L) * ((1 - W) * (1 - W)⁻¹) := by
                  rw [hinvR, Matrix.mul_one]
              _ = (1 - W)⁻¹ * ((1 - W ^ L) * (1 - W)) * (1 - W)⁻¹ := by
                  simp only [Matrix.mul_assoc]
              _ = ((1 - W)⁻¹ * (1 - W)) * (1 - W ^ L) * (1 - W)⁻¹ := by
                  rw [h3]; simp only [Matrix.mul_assoc]
              _ = (1 - W ^ L) * (1 - W)⁻¹ := by rw [hinvL, Matrix.one_mul]
          calc ∑ ℓ : Fin L, W ^ ℓ.val * Zᴴ * (blockB Vm)ᴴ
              = (∑ ℓ : Fin L, W ^ ℓ.val) * (Zᴴ * (blockB Vm)ᴴ) := by
                simp only [Matrix.sum_mul, Matrix.mul_assoc]
            _ = (1 - W ^ L) * ((1 - W)⁻¹ * Zᴴ * (blockB Vm)ᴴ) := by
                rw [h2, hcomm]; simp [Matrix.mul_assoc]
            _ = (1 - W ^ L) * Y := by rw [← hY_eq]
        ext i j
        simp only [Matrix.sub_apply, Rz, truncR, stackMat, Matrix.of_apply]
        refine Fin.addCases (fun a => by simp) (fun b => ?_) i
        simp only [Fin.addCases_right]
        rw [hgeom]
        have hdiff_mat : Y - (1 - W ^ L) * Y = W ^ L * Y := by simp [Matrix.sub_mul]
        exact congrFun (congrFun hdiff_mat b) j
      rw [hsub]
      refine (hstack0 _).trans ?_
      have hWL : ‖W ^ L‖ ≤ r ^ L :=
        (l2_opNorm_pow_le W L).trans (pow_le_pow_left₀ (norm_nonneg _) hZD L)
      have hY_norm : ‖Y‖ ≤ 1 / (1 - r) := by
        rw [hY_eq]
        have hZB : ‖Zᴴ * (blockB Vm)ᴴ‖ ≤ 1 := by
          rw [← Matrix.star_eq_conjTranspose, l2_opNorm_mul_unitary_left (Unitary.star_mem hZ_u),
            Matrix.l2_opNorm_conjTranspose]
          exact l2_opNorm_blockB_le_one V.2
        calc ‖(1 - W)⁻¹ * Zᴴ * (blockB Vm)ᴴ‖
            = ‖(1 - W)⁻¹ * (Zᴴ * (blockB Vm)ᴴ)‖ := by rw [Matrix.mul_assoc]
          _ ≤ ‖(1 - W)⁻¹‖ * ‖Zᴴ * (blockB Vm)ᴴ‖ := Matrix.l2_opNorm_mul _ _
          _ ≤ (1 / (1 - r)) * 1 := mul_le_mul hZD_inv.2 hZB (norm_nonneg _) (by positivity)
          _ = 1 / (1 - r) := mul_one _
      calc ‖W ^ L * Y‖ ≤ ‖W ^ L‖ * ‖Y‖ := Matrix.l2_opNorm_mul _ _
        _ ≤ r ^ L * (1 / (1 - r)) := mul_le_mul hWL hY_norm (norm_nonneg _) (pow_nonneg hr0 L)
        _ = r ^ L / (1 - r) := by ring
    -- Triangle inequality using hinter
    have hsplit : Fz * (truncE n L Vm z)ᴴ - (truncR n L Vm z)ᴴ * Vm =
        Fz * (truncE n L Vm z - Ez)ᴴ + (Rz - truncR n L Vm z)ᴴ * Vm := by
      simp only [Matrix.conjTranspose_sub, Matrix.mul_sub, Matrix.sub_mul]
      rw [hinter]; abel
    rw [hsplit]
    calc ‖Fz * (truncE n L Vm z - Ez)ᴴ + (Rz - truncR n L Vm z)ᴴ * Vm‖
        ≤ ‖Fz * (truncE n L Vm z - Ez)ᴴ‖ + ‖(Rz - truncR n L Vm z)ᴴ * Vm‖ := norm_add_le _ _
      _ = ‖truncE n L Vm z - Ez‖ + ‖Rz - truncR n L Vm z‖ := by
          rw [l2_opNorm_mul_unitary_left hFz_u, l2_opNorm_mul_unitary_right _ V.2,
            Matrix.l2_opNorm_conjTranspose, Matrix.l2_opNorm_conjTranspose]
      _ = ‖Ez - truncE n L Vm z‖ + ‖Rz - truncR n L Vm z‖ := by rw [norm_sub_rev]
      _ ≤ r ^ L / (1 - r) + r ^ L / (1 - r) := add_le_add hE_diff hR_diff
      _ = 2 * r ^ L / (1 - r) := by ring
  -- Average squared norm over z : PhaseLabel n L
  rw [l2_opNorm_le_iff (by positivity)]
  intro x
  rw [Fintype.sum_prod_type]
  have hrow : ∀ (z : PhaseLabel n L) (a : Fin k),
      ((transferBlockDiag (n := n) (L := L) V hD hr1 * fieldE_phase n L Vm -
        fieldR_phase n L Vm * Vm) *ᵥ x) (z, a) =
      ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
        (((transferUnitary (n := n) (L := L) V hD hr1 z : Matrix (Fin k) (Fin k) ℂ) *
          (truncE n L Vm z)ᴴ - (truncR n L Vm z)ᴴ * Vm) *ᵥ x) a := by
    intro z a
    rw [Matrix.sub_mulVec, Pi.sub_apply, Matrix.sub_mulVec, Pi.sub_apply]
    have hL1 : ((transferBlockDiag (n := n) (L := L) V hD hr1 * fieldE_phase n L Vm) *ᵥ x) (z, a) =
        ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
          (((transferUnitary (n := n) (L := L) V hD hr1 z : Matrix (Fin k) (Fin k) ℂ) * (truncE n L Vm z)ᴴ) *ᵥ x) a := by
      simp only [Matrix.mulVec, dotProduct, Matrix.mul_apply, transferBlockDiag, fieldE_phase,
        Matrix.of_apply, Fintype.sum_prod_type, Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_eq_single z]
      · simp only [↓reduceIte, Finset.sum_mul, Finset.mul_sum]
        refine Finset.sum_congr rfl fun a' _ => by ring
      · intro z' _ hz'; simp [Ne.symm hz']
      · intro h; exact absurd (Finset.mem_univ z) h
    have hL2 : ((fieldR_phase n L Vm * Vm) *ᵥ x) (z, a) =
        ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * (((truncR n L Vm z)ᴴ * Vm) *ᵥ x) a := by
      simp only [Matrix.mulVec, dotProduct, Matrix.mul_apply, fieldR_phase, Matrix.of_apply,
        Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
    rw [hL1, hL2, ← mul_sub]
  change ∑ z : PhaseLabel n L, ∑ a : Fin k,
      ‖((transferBlockDiag (n := n) (L := L) V hD hr1 * fieldE_phase n L Vm -
        fieldR_phase n L Vm * Vm) *ᵥ x) (z, a)‖ ^ 2 ≤ _
  simp_rw [hrow, norm_mul, mul_pow, ← Finset.mul_sum]
  have hsqrt_sq : ‖((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L‖ ^ 2 = ((2 ^ freqQubits n L : ℕ) : ℝ)⁻¹ := by
    rw [norm_pow, norm_inv, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg 2),
      ← pow_mul, mul_comm (freqQubits n L) 2, pow_mul, inv_pow, Real.sq_sqrt (by positivity)]
    push_cast; exact inv_pow 2 (freqQubits n L)
  rw [hsqrt_sq]
  have hle_sum : ∑ z : PhaseLabel n L,
      ∑ a : Fin k, ‖(((transferUnitary (n := n) (L := L) V hD hr1 z : Matrix (Fin k) (Fin k) ℂ) *
        (truncE n L Vm z)ᴴ - (truncR n L Vm z)ᴴ * Vm) *ᵥ x) a‖ ^ 2 ≤
      ∑ _z : PhaseLabel n L, (2 * r ^ L / (1 - r)) ^ 2 * ∑ j : Fin (k + s), ‖x j‖ ^ 2 :=
    Finset.sum_le_sum fun z _ =>
      (l2_opNorm_le_iff (by positivity)).mp (hpointwise z) x
  have hcard : (Fintype.card (PhaseLabel n L) : ℝ) = ((2 ^ freqQubits n L : ℕ) : ℝ) := by
    simp [PhaseLabel, BitString, Fintype.card_fun]
  have hnz : ((2 ^ freqQubits n L : ℕ) : ℝ) ≠ 0 := by positivity
  calc ((2 ^ freqQubits n L : ℕ) : ℝ)⁻¹ * _
      ≤ ((2 ^ freqQubits n L : ℕ) : ℝ)⁻¹ *
          ∑ _z : PhaseLabel n L, (2 * r ^ L / (1 - r)) ^ 2 * ∑ j : Fin (k + s), ‖x j‖ ^ 2 :=
        mul_le_mul_of_nonneg_left hle_sum (by positivity)
    _ = ((2 ^ freqQubits n L : ℕ) : ℝ)⁻¹ *
          (((2 ^ freqQubits n L : ℕ) : ℝ) * ((2 * r ^ L / (1 - r)) ^ 2 * ∑ j : Fin (k + s), ‖x j‖ ^ 2)) := by
        rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcard]
    _ = (2 * r ^ L / (1 - r)) ^ 2 * ∑ j : Fin (k + s), ‖x j‖ ^ 2 := by field_simp [hnz]

/-! ### Part 4: Proposition 4.3 (Vandermonde multiset uniqueness & row sparsity `≤ L`) -/

lemma multiset_sum_map_eq_sum_count (M : Multiset ℕ) (f : ℕ → ℕ) :
    (M.map f).sum = ∑ u ∈ M.toFinset, M.count u * f u := by
  classical
  induction M using Multiset.induction_on with
  | empty => simp
  | cons a s ih =>
    rw [Multiset.map_cons, Multiset.sum_cons, ih, Multiset.toFinset_cons]
    by_cases ha : a ∈ s.toFinset
    · rw [Finset.insert_eq_of_mem ha]
      have hsplit : ∑ u ∈ s.toFinset, (a ::ₘ s).count u * f u =
          (a ::ₘ s).count a * f a + ∑ u ∈ s.toFinset.erase a, (a ::ₘ s).count u * f u :=
        (Finset.add_sum_erase _ _ ha).symm
      have hsplit' : ∑ u ∈ s.toFinset, s.count u * f u =
          s.count a * f a + ∑ u ∈ s.toFinset.erase a, s.count u * f u :=
        (Finset.add_sum_erase _ _ ha).symm
      rw [hsplit, hsplit', Multiset.count_cons_self]
      have hrest : ∑ u ∈ s.toFinset.erase a, (a ::ₘ s).count u * f u =
          ∑ u ∈ s.toFinset.erase a, s.count u * f u :=
        Finset.sum_congr rfl fun u hu => by
          rw [Multiset.count_cons_of_ne (Finset.ne_of_mem_erase hu)]
      rw [hrest]; ring
    · rw [Finset.sum_insert ha, Multiset.count_cons_self]
      have hc0 : s.count a = 0 :=
        Multiset.count_eq_zero.mpr (by simpa [Multiset.mem_toFinset] using ha)
      have hrest : ∑ u ∈ s.toFinset, (a ::ₘ s).count u * f u =
          ∑ u ∈ s.toFinset, s.count u * f u :=
        Finset.sum_congr rfl fun u hu => by
          rw [Multiset.count_cons_of_ne (fun h => by subst h; exact ha hu)]
      rw [hc0, hrest]; ring

/-- Vandermonde uniqueness: two multisets of natural numbers of cardinality `≤ L` with identical
    power sums of degrees `0, 1, ..., 2 * L` are equal. -/
lemma multiset_eq_of_power_sums_eq {L : ℕ} {A B : Multiset ℕ}
    (hA : A.card ≤ L) (hB : B.card ≤ L)
    (hpow : ∀ t : Fin (freqDims L),
      (A.map (fun x : ℕ => x ^ t.val)).sum = (B.map (fun x : ℕ => x ^ t.val)).sum) :
    A = B := by
  classical
  let U : Finset ℕ := A.toFinset ∪ B.toFinset
  have hU_card : U.card ≤ 2 * L := by
    calc U.card ≤ A.toFinset.card + B.toFinset.card := Finset.card_union_le _ _
      _ ≤ A.card + B.card := add_le_add (Multiset.toFinset_card_le A) (Multiset.toFinset_card_le B)
      _ ≤ L + L := add_le_add hA hB
      _ = 2 * L := by ring
  let m := U.card
  let e : Fin m ≃ U := U.equivFin.symm
  let v : Fin m → ℚ := fun i => ((e i).val : ℚ)
  let c : Fin m → ℚ := fun i => (A.count (e i).val : ℚ) - (B.count (e i).val : ℚ)
  have hv_inj : Function.Injective v := by
    intro i j hij
    have hnat : (e i).val = (e j).val := Nat.cast_injective hij
    exact e.injective (Subtype.ext hnat)
  -- Check (vandermonde v)ᵀ *ᵥ c = 0
  have hmul0 : (Matrix.vandermonde v)ᵀ *ᵥ c = 0 := by
    ext j
    simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply, Matrix.vandermonde_apply,
      Pi.zero_apply, v, c]
    have hj_lt : j.val < freqDims L := by simp only [freqDims]; have := j.isLt; omega
    have hsum_count : ∀ M : Multiset ℕ, M.toFinset ⊆ U →
        (∑ i : Fin m, ((e i).val : ℚ) ^ j.val * (M.count (e i).val : ℚ)) =
        (((M.map (fun x : ℕ => x ^ j.val)).sum : ℕ) : ℚ) := by
      intro M hMU
      rw [Equiv.sum_comp e (fun u : U => (u.val : ℚ) ^ j.val * (M.count u.val : ℚ))]
      rw [Finset.sum_coe_sort U (fun u => (u : ℚ) ^ j.val * (M.count u : ℚ))]
      have hsub : ∑ u ∈ U, (u : ℚ) ^ j.val * (M.count u : ℚ) =
          ∑ u ∈ M.toFinset, (u : ℚ) ^ j.val * (M.count u : ℚ) := by
        symm; refine Finset.sum_subset hMU fun u _ hu => ?_
        have hc0 : M.count u = 0 :=
          Multiset.count_eq_zero.mpr (by simpa [Multiset.mem_toFinset] using hu)
        simp [hc0]
      rw [hsub, multiset_sum_map_eq_sum_count]
      push_cast
      refine Finset.sum_congr rfl fun u _ => by ring
    simp_rw [mul_sub]
    rw [Finset.sum_sub_distrib, hsum_count A Finset.subset_union_left,
      hsum_count B Finset.subset_union_right]
    have hEq := hpow ⟨j.val, hj_lt⟩
    simp [hEq]
  -- Vandermonde matrix is invertible since v is injective
  have hdet_ne : ((Matrix.vandermonde v)ᵀ).det ≠ 0 := by
    rw [Matrix.det_transpose, Matrix.det_vandermonde]
    refine Finset.prod_ne_zero_iff.mpr fun i _ => Finset.prod_ne_zero_iff.mpr fun j hj => ?_
    rw [Finset.mem_Ioi] at hj
    exact sub_ne_zero.mpr (fun h => ne_of_gt hj (hv_inj h))
  have hunit : IsUnit ((Matrix.vandermonde v)ᵀ) :=
    (Matrix.isUnit_iff_isUnit_det _).mpr (isUnit_iff_ne_zero.mpr hdet_ne)
  have hc0 : c = 0 := by
    have hinv := Matrix.nonsing_inv_mul ((Matrix.vandermonde v)ᵀ)
      ((Matrix.isUnit_iff_isUnit_det _).mp hunit)
    calc c = 1 *ᵥ c := (Matrix.one_mulVec c).symm
      _ = ((Matrix.vandermonde v)ᵀ)⁻¹ *ᵥ ((Matrix.vandermonde v)ᵀ *ᵥ c) := by
          rw [Matrix.mulVec_mulVec, hinv]
      _ = 0 := by rw [hmul0, Matrix.mulVec_zero]
  ext u
  by_cases hu : u ∈ U
  · let i : Fin m := e.symm ⟨u, hu⟩
    have hci : c i = 0 := congrFun hc0 i
    have hei : (e i).val = u := congrArg Subtype.val (e.apply_symm_apply ⟨u, hu⟩)
    simp only [c, hei, sub_eq_zero] at hci
    exact Nat.cast_injective hci
  · have hA0 : A.count u = 0 := Multiset.count_eq_zero.mpr (fun h =>
      hu (Finset.mem_union_left _ (Multiset.mem_toFinset.mpr h)))
    have hB0 : B.count u = 0 := Multiset.count_eq_zero.mpr (fun h =>
      hu (Finset.mem_union_right _ (Multiset.mem_toFinset.mpr h)))
    rw [hA0, hB0]

/-- Character associated to a multiset `S` of indices and sign `σ ∈ {1, -1}`. -/
def multisetChar (n L : ℕ) (sign : ℤ) (S : Multiset ℕ) (z : PhaseLabel n L) : ℂ :=
  Complex.exp (2 * Real.pi * Complex.I *
    (∑ t : Fin (freqDims L),
      (sign * (((S.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) : ℂ) * (phaseCoord z t : ℂ)) /
    ((2 ^ freqBits n L : ℕ) : ℂ))

/-- Frequency matching condition between frequency `w` and multiset `S` with sign `sign`. -/
def MatchesFreq (n L s : ℕ) (sign : ℤ) (w : PhaseLabel n L) (S : Multiset ℕ) : Prop :=
  1 ≤ S.card ∧ S.card ≤ L ∧ (∀ u ∈ S, 1 ≤ u ∧ u ≤ s) ∧
  ∀ t : Fin (freqDims L), ((2 ^ freqBits n L : ℕ) : ℤ) ∣
    (sign * (((S.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) - (phaseCoord w t : ℤ))

/-- Any two multisets matching the same frequency `w` (with `sign = ±1`) are EQUAL! -/
lemma matchesFreq_unique {n L s : ℕ} (hL : 1 ≤ L) (hs : s ≤ 2 ^ n)
    {sign : ℤ} (hsign : sign = 1 ∨ sign = -1) {w : PhaseLabel n L}
    {S1 S2 : Multiset ℕ}
    (h1 : MatchesFreq n L s sign w S1) (h2 : MatchesFreq n L s sign w S2) :
    S1 = S2 := by
  apply multiset_eq_of_power_sums_eq h1.2.1 h2.2.1
  intro t
  have hd1 := h1.2.2.2 t
  have hd2 := h2.2.2.2 t
  have hsub : ((2 ^ freqBits n L : ℕ) : ℤ) ∣
      (sign * ((((S1.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) -
        (((S2.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ))) := by
    have hdiff := dvd_sub hd1 hd2
    convert hdiff using 1
    ring
  have hdvd : ((2 ^ freqBits n L : ℕ) : ℤ) ∣
      ((((S1.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) -
        (((S2.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ)) := by
    rcases hsign with rfl | rfl
    · simpa using hsub
    · simpa using dvd_neg.mp (by simpa using hsub)
  have hbound : ∀ S : Multiset ℕ, S.card ≤ L → (∀ u ∈ S, 1 ≤ u ∧ u ≤ s) →
      (S.map (fun x : ℕ => x ^ t.val)).sum < 2 ^ freqBits n L := by
    intro S hSc hSu
    have hle1 : (S.map (fun x : ℕ => x ^ t.val)).sum ≤ S.card * (2 ^ n) ^ (2 * L) := by
      have hterm : ∀ x ∈ S.map (fun x : ℕ => x ^ t.val), x ≤ (2 ^ n) ^ (2 * L) := by
        intro x hx
        rcases Multiset.mem_map.mp hx with ⟨u, hu, rfl⟩
        have hu1 : u ≤ 2 ^ n := (hSu u hu).2.trans hs
        have ht_le : t.val ≤ 2 * L := by have := t.isLt; simp [freqDims] at this; omega
        calc u ^ t.val ≤ (2 ^ n) ^ t.val := Nat.pow_le_pow_left hu1 t.val
          _ ≤ (2 ^ n) ^ (2 * L) := Nat.pow_le_pow_right (by positivity) ht_le
      have hsum_le : ∀ (M : Multiset ℕ), (∀ x ∈ M, x ≤ (2 ^ n) ^ (2 * L)) →
          M.sum ≤ M.card * (2 ^ n) ^ (2 * L) := by
        intro M
        induction M using Multiset.induction_on with
        | empty => intro _; simp
        | cons a m ihm =>
          intro hm_all
          simp only [Multiset.sum_cons, Multiset.card_cons]
          have ha : a ≤ (2 ^ n) ^ (2 * L) := hm_all a (Multiset.mem_cons_self a m)
          have hm : m.sum ≤ m.card * (2 ^ n) ^ (2 * L) :=
            ihm (fun x hx => hm_all x (Multiset.mem_cons_of_mem hx))
          linarith
      simpa [Multiset.card_map] using hsum_le (S.map (fun x : ℕ => x ^ t.val)) hterm
    exact lt_of_le_of_lt (hle1.trans (Nat.mul_le_mul_right _ hSc)) (phaseCoord_strict_bound hL)
  have hb1 : (((S1.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) < ((2 ^ freqBits n L : ℕ) : ℤ) :=
    Int.ofNat_lt.mpr (hbound S1 h1.2.1 h1.2.2.1)
  have hb2 : (((S2.map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) < ((2 ^ freqBits n L : ℕ) : ℤ) :=
    Int.ofNat_lt.mpr (hbound S2 h2.2.1 h2.2.2.1)
  rcases hdvd with ⟨q, hq⟩
  have hq0 : q = 0 := by nlinarith
  subst hq0
  omega

/-- If `MatchesFreq n L s sign w S` holds (with `1 ≤ L`, `sign = ±1`), then `w ≠ 0`
    (specifically `phaseCoord w 0 ≠ 0`). -/
lemma matchesFreq_ne_zero {n L s : ℕ} (hL : 1 ≤ L)
    {sign : ℤ} (hsign : sign = 1 ∨ sign = -1) {w : PhaseLabel n L} {S : Multiset ℕ}
    (h : MatchesFreq n L s sign w S) : w ≠ fun _ => false := by
  intro hw0
  have h0 := h.2.2.2 ⟨0, by simp [freqDims]⟩
  have hcoord0 : phaseCoord w ⟨0, by simp [freqDims]⟩ = 0 := by
    simp [phaseCoord, hw0, bitStringToNat]
  rw [hcoord0] at h0
  have hcard_map : (S.map (fun x : ℕ => x ^ 0)).sum = S.card := by simp
  rw [hcard_map] at h0
  have hdvd : ((2 ^ freqBits n L : ℕ) : ℤ) ∣ (S.card : ℤ) := by
    rcases hsign with rfl | rfl
    · simpa using h0
    · simpa using dvd_neg.mp (by simpa using h0)
  have hSc_pos : 1 ≤ S.card := h.1
  have hSc_le : S.card ≤ L := h.2.1
  have hle : 2 ^ freqBits n L ≤ S.card := Int.ofNat_le.mp (Int.le_of_dvd (by omega) hdvd)
  have hlt := L_lt_two_pow_freqBits (n := n) hL
  omega

/-- Inductive helper: any entry `(M0 * Z_sign * (M * Z_sign)^ℓ) a i` (where `Z_sign = diag(χ_{v_j}^{sign})`)
    is a finite linear combination of `multisetChar n L sign S` over multisets `S` of size `ℓ + 1`
    with elements in `{1..s}` and `i.val + 1 ∈ S`. Consequently, if its Fourier transform at `w`
    is nonzero, then `∃ S, MatchesFreq n L s sign w S ∧ i.val + 1 ∈ S`. -/
lemma fourier_walk_nonzero_implies_matchesFreq {n k s L : ℕ}
    (M0 : Matrix (Fin k) (Fin s) ℂ) (M : Matrix (Fin s) (Fin s) ℂ)
    (sign : ℤ) (hsign : sign = 1 ∨ sign = -1)
    (ℓ : ℕ) (hℓ : ℓ < L) (a : Fin k) (i : Fin s) (w : PhaseLabel n L) :
    let Zs : PhaseLabel n L → Matrix (Fin s) (Fin s) ℂ := fun z =>
      if sign = 1 then phaseDiag n L (s := s) z else (phaseDiag n L (s := s) z)ᴴ
    (∑ z : PhaseLabel n L,
      star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
        (M0 * Zs z * (M * Zs z) ^ ℓ) a i) ≠ 0 →
    ∃ S : Multiset ℕ, MatchesFreq n L s sign w S ∧ i.val + 1 ∈ S := by
  intro Zs
  -- Prove stronger claim: for ANY matrix product entry, we have a finite linear combination over
  -- `Fin (s ^ ℓ)` (the intermediate walk vertices) of `multisetChar n L sign S` with `S.card = ℓ + 1`,
  -- elements in `{1..s}`, and `i.val + 1 ∈ S`!
  have hdiag_entry : ∀ (z : PhaseLabel n L) (j : Fin s),
      Zs z j j = multisetChar n L sign {j.val + 1} z := by
    intro z j
    dsimp only [Zs, multisetChar]
    rcases hsign with rfl | rfl
    · simp only [↓reduceIte, phaseDiag, Matrix.diagonal_apply_eq, Multiset.map_singleton,
        Multiset.sum_singleton, phaseVec]
      congr 1; congr 1
      push_cast; rw [Finset.mul_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun t _ => by ring
    · simp only [Int.reduceNeg, show (-1 : ℤ) ≠ 1 by decide, ↓reduceIte, phaseDiag,
        Matrix.diagonal_conjTranspose, Matrix.diagonal_apply_eq, Pi.star_apply, Complex.star_def,
        ← Complex.exp_conj, Multiset.map_singleton, Multiset.sum_singleton, phaseVec]
      congr 1
      simp only [map_div₀, map_mul, map_ofNat, map_natCast, Complex.conj_ofReal, Complex.conj_I]
      push_cast; rw [Finset.mul_sum, Finset.mul_sum]
      congr 1
      refine Finset.sum_congr rfl fun t _ => by ring
  have hchar_mul : ∀ (S1 S2 : Multiset ℕ) (z : PhaseLabel n L),
      multisetChar n L sign S1 z * multisetChar n L sign S2 z =
      multisetChar n L sign (S1 + S2) z := by
    intro S1 S2 z
    simp only [multisetChar, ← Complex.exp_add, Multiset.map_add, Multiset.sum_add]
    congr 1
    push_cast
    rw [← add_div, ← mul_add, ← Finset.sum_add_distrib]
    congr 2; refine Finset.sum_congr rfl fun t _ => by ring
  -- Induct on ℓ to show: `∃ (N : ℕ) (coeff : Fin N → ℂ) (S : Fin N → Multiset ℕ), ...`
  have hexp : ∀ (m : ℕ) (a' : Fin k) (i' : Fin s),
      ∃ (idx : Type) (_ : Fintype idx) (coeff : idx → ℂ) (Sm : idx → Multiset ℕ),
        (∀ r : idx, (Sm r).card = m + 1 ∧ (∀ u ∈ Sm r, 1 ≤ u ∧ u ≤ s) ∧ i'.val + 1 ∈ Sm r) ∧
        (∀ z : PhaseLabel n L, (M0 * Zs z * (M * Zs z) ^ m) a' i' =
          ∑ r : idx, coeff r * multisetChar n L sign (Sm r) z) := by
    intro m
    induction m with
    | zero =>
      intro a' i'
      refine ⟨Unit, inferInstance, fun _ => M0 a' i', fun _ => {i'.val + 1}, ?_, ?_⟩
      · intro _
        refine ⟨by simp, fun u hu => ?_, by simp⟩
        rw [Multiset.mem_singleton] at hu; subst hu; exact ⟨by omega, i'.isLt⟩
      · intro z
        simp only [pow_zero, Matrix.mul_one, Finset.univ_unique, Finset.sum_singleton]
        have hMZ : (M0 * Zs z) a' i' = M0 a' i' * Zs z i' i' := by
          dsimp only [Zs]; split_ifs
          · simp [phaseDiag, Matrix.mul_diagonal]
          · simp [phaseDiag, Matrix.diagonal_conjTranspose, Matrix.mul_diagonal]
        rw [hMZ, hdiag_entry]
    | succ m ihm =>
      intro a' i'
      choose idx instF coeff Sm hSm hEq using fun j : Fin s => ihm a' j
      letI := instF
      refine ⟨(j : Fin s) × idx j, inferInstance,
        fun p => coeff p.1 p.2 * M p.1 i',
        fun p => (i'.val + 1) ::ₘ Sm p.1 p.2, ?_, ?_⟩
      · rintro ⟨j, r⟩
        obtain ⟨hcard, hmem, _⟩ := hSm j r
        refine ⟨by simp [hcard], fun u hu => ?_, Multiset.mem_cons_self _ _⟩
        rcases Multiset.mem_cons.mp hu with rfl | hu'
        · exact ⟨by omega, i'.isLt⟩
        · exact hmem u hu'
      · intro z
        rw [pow_succ]
        have hassoc : M0 * Zs z * ((M * Zs z) ^ m * (M * Zs z)) =
            (M0 * Zs z * (M * Zs z) ^ m * M) * Zs z := by
          simp only [Matrix.mul_assoc]
        rw [hassoc]
        have hMZ : ((M0 * Zs z * (M * Zs z) ^ m * M) * Zs z) a' i' =
            (M0 * Zs z * (M * Zs z) ^ m * M) a' i' * Zs z i' i' := by
          dsimp only [Zs]; split_ifs
          · simp [phaseDiag, Matrix.mul_diagonal]
          · simp [phaseDiag, Matrix.diagonal_conjTranspose, Matrix.mul_diagonal]
        rw [hMZ, hdiag_entry, Matrix.mul_apply]
        simp_rw [hEq, Finset.sum_mul, Finset.sum_sigma']
        refine Finset.sum_congr rfl fun ⟨j, r⟩ _ => ?_
        have hcons : (i'.val + 1) ::ₘ Sm j r = {i'.val + 1} + Sm j r := rfl
        rw [hcons, ← hchar_mul]
        ring
  obtain ⟨idx, instF, coeff, Sm, hSm, hEq⟩ := hexp ℓ a i
  let _ := instF
  intro hne
  simp_rw [hEq, Finset.mul_sum] at hne
  rw [Finset.sum_comm] at hne
  -- At least one term r : idx has nonzero Fourier sum!
  have hex_r : ∃ r : idx,
      (∑ z : PhaseLabel n L,
        star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
        (coeff r * multisetChar n L sign (Sm r) z)) ≠ 0 := by
    by_contra hall
    push Not at hall
    exact hne (Finset.sum_eq_zero fun r _ => hall r)
  rcases hex_r with ⟨r, hr⟩
  refine ⟨Sm r, ?_, (hSm r).2.2⟩
  refine ⟨by rw [(hSm r).1]; omega, by rw [(hSm r).1]; omega, (hSm r).2.1, ?_⟩
  -- Evaluate the Fourier sum explicitly using sum_phaseLabel_char!
  let u : Fin (freqDims L) → ℤ := fun t =>
    sign * ((((Sm r).map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) - (phaseCoord w t : ℤ)
  have hsum_eval :
      (∑ z : PhaseLabel n L,
        star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
        (coeff r * multisetChar n L sign (Sm r) z)) =
      (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * coeff r) *
        ∑ z : PhaseLabel n L,
          Complex.exp (2 * Real.pi * Complex.I *
            (∑ t : Fin (freqDims L), (u t : ℂ) * (phaseCoord z t : ℂ)) /
            ((2 ^ freqBits n L : ℕ) : ℂ)) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    rw [multiQft_entry, star_mul', star_pow]
    have hstar_sqrt : star (Real.sqrt 2 : ℂ)⁻¹ = (Real.sqrt 2 : ℂ)⁻¹ := by
      simp [Complex.conj_ofReal]
    have hstar_exp : star (Complex.exp (2 * Real.pi * Complex.I *
        (∑ t : Fin (freqDims L), (phaseCoord w t : ℂ) * (phaseCoord z t : ℂ)) /
        ((2 ^ freqBits n L : ℕ) : ℂ))) =
        Complex.exp (-(2 * Real.pi * Complex.I *
        (∑ t : Fin (freqDims L), (phaseCoord w t : ℂ) * (phaseCoord z t : ℂ)) /
        ((2 ^ freqBits n L : ℕ) : ℂ))) := by
      simp only [Complex.star_def, ← Complex.exp_conj, map_div₀, map_mul, map_ofNat, map_sum,
        map_natCast, Complex.conj_ofReal, Complex.conj_I]
      congr 1; ring
    rw [hstar_sqrt, hstar_exp]
    dsimp only [multisetChar]
    calc (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
            Complex.exp (-(2 * Real.pi * Complex.I *
            (∑ t : Fin (freqDims L), (phaseCoord w t : ℂ) * (phaseCoord z t : ℂ)) /
            ((2 ^ freqBits n L : ℕ) : ℂ)))) *
          (coeff r * Complex.exp (2 * Real.pi * Complex.I *
            (∑ t : Fin (freqDims L),
              (sign * ((((Sm r).map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) : ℂ) *
                (phaseCoord z t : ℂ)) /
            ((2 ^ freqBits n L : ℕ) : ℂ)))
        = (((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L * coeff r) *
          (Complex.exp (2 * Real.pi * Complex.I *
            (∑ t : Fin (freqDims L),
              (sign * ((((Sm r).map (fun x : ℕ => x ^ t.val)).sum : ℕ) : ℤ) : ℂ) *
                (phaseCoord z t : ℂ)) /
            ((2 ^ freqBits n L : ℕ) : ℂ)) *
          Complex.exp (-(2 * Real.pi * Complex.I *
            (∑ t : Fin (freqDims L), (phaseCoord w t : ℂ) * (phaseCoord z t : ℂ)) /
            ((2 ^ freqBits n L : ℕ) : ℂ)))) := by ring
      _ = _ := by
          rw [← Complex.exp_add]
          congr 2
          simp only [u, Int.cast_sub, Int.cast_mul, Int.cast_natCast]
          rw [← sub_eq_add_neg, ← sub_div, ← mul_sub, ← Finset.sum_sub_distrib]
          congr 2; refine Finset.sum_congr rfl fun t _ => by ring
  rw [hsum_eval, sum_phaseLabel_char] at hr
  by_contra hnot
  rw [if_neg hnot, mul_zero] at hr
  exact hr rfl

/-- Helper: `(Zᴴ * Dᴴ)^ℓ * Zᴴ = Zᴴ * (Dᴴ * Zᴴ)^ℓ`. -/
lemma pow_mul_comm_shift {s : ℕ} (A B : Matrix (Fin s) (Fin s) ℂ) (ℓ : ℕ) :
    (A * B) ^ ℓ * A = A * (B * A) ^ ℓ := by
  induction ℓ with
  | zero => simp
  | succ m ih =>
    rw [pow_succ', pow_succ', Matrix.mul_assoc (A * B), ih]
    simp only [Matrix.mul_assoc]

/-- Helper: Fourier transform of constant function `1` at `w` is `0` unless `w = 0`. -/
lemma fourier_const_eq_zero_of_ne_zero {n L : ℕ} {w : PhaseLabel n L}
    (hw : w ≠ fun _ => false) :
    (∑ z : PhaseLabel n L,
      star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w)) = 0 := by
  have hterm : ∀ z : PhaseLabel n L,
      star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) =
      ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
        Complex.exp (2 * Real.pi * Complex.I *
          (∑ t : Fin (freqDims L), ((-(phaseCoord w t : ℤ) : ℤ) : ℂ) * (phaseCoord z t : ℂ)) /
          ((2 ^ freqBits n L : ℕ) : ℂ)) := by
    intro z
    rw [multiQft_entry, star_mul', star_pow]
    have hstar_sqrt : star (Real.sqrt 2 : ℂ)⁻¹ = (Real.sqrt 2 : ℂ)⁻¹ := by
      simp [Complex.conj_ofReal]
    rw [hstar_sqrt]
    congr 1
    simp only [Complex.star_def, ← Complex.exp_conj, map_div₀, map_mul, map_ofNat, map_sum,
      map_natCast, Complex.conj_ofReal, Complex.conj_I]
    congr 1
    push_cast
    rw [Finset.mul_sum, Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl fun t _ => by ring
  simp_rw [hterm, ← Finset.mul_sum, sum_phaseLabel_char]
  have hnot : ¬ ∀ t : Fin (freqDims L), ((2 ^ freqBits n L : ℕ) : ℤ) ∣ -(phaseCoord w t : ℤ) := by
    intro hall
    apply hw
    have hcoord0 : ∀ t : Fin (freqDims L), phaseCoord w t = 0 := by
      intro t
      have hdvd : ((2 ^ freqBits n L : ℕ) : ℤ) ∣ (phaseCoord w t : ℤ) := dvd_neg.mp (hall t)
      have hlt := phaseCoord_lt w t
      by_contra hnz
      have hle : 2 ^ freqBits n L ≤ phaseCoord w t :=
        Int.ofNat_le.mp (Int.le_of_dvd (by omega) hdvd)
      omega
    ext idx
    obtain ⟨⟨t, j⟩, rfl⟩ := finProdFinEquiv.surjective idx
    have hbt := natToBitString_bitStringToNat (fun j' : Fin (freqBits n L) => w (finProdFinEquiv (t, j')))
    have h0 : bitStringToNat (fun j' : Fin (freqBits n L) => w (finProdFinEquiv (t, j'))) = 0 := hcoord0 t
    rw [h0] at hbt
    have := congrFun hbt j
    simpa [natToBitString] using this.symm
  rw [if_neg hnot, mul_zero]

/-- Proposition 4.3 (Row sparsity `≤ L` for `fieldE_fourier`). -/
theorem fieldE_fourier_row_sparse {n k s L : ℕ} (hL : 1 ≤ L) (hs : s ≤ 2 ^ n)
    (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) (p : PhaseLabel n L × Fin k) :
    (Finset.univ.filter fun j : Fin (k + s) => fieldE_fourier n L V p j ≠ 0).card ≤ L := by
  classical
  rcases p with ⟨w, a⟩
  -- Explicit formula for fieldE_fourier (w, a) j
  have hentry : ∀ j : Fin (k + s),
      fieldE_fourier n L V (w, a) j =
      ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
        ∑ z : PhaseLabel n L,
          star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
            (truncE n L V z)ᴴ a j := by
    intro j
    simp only [fieldE_fourier, Matrix.mul_apply, Matrix.conjTranspose_apply, multiQftTensor,
      fieldE_phase, Matrix.of_apply, Fintype.sum_prod_type]
    rw [Finset.sum_comm, Finset.sum_eq_single a]
    · simp only [↓reduceIte, Finset.mul_sum]
      refine Finset.sum_congr rfl fun z _ => by ring
    · intro a' _ ha'
      refine Finset.sum_eq_zero fun z _ => by simp [ha']
    · intro h; exact absurd (Finset.mem_univ a) h
  -- For an internal column `j = natAdd k i`, nonzero implies ∃ S matching w (sign = -1) with i+1 ∈ S
  have hinternal : ∀ i : Fin s,
      fieldE_fourier n L V (w, a) (Fin.natAdd k i) ≠ 0 →
      ∃ S : Multiset ℕ, MatchesFreq n L s (-1) w S ∧ i.val + 1 ∈ S := by
    intro i hne
    rw [hentry] at hne
    have hsum_ne : (∑ z : PhaseLabel n L,
        star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
          (truncE n L V z)ᴴ a (Fin.natAdd k i)) ≠ 0 := right_ne_zero_of_mul hne
    have hbot : ∀ z : PhaseLabel n L,
        (truncE n L V z)ᴴ a (Fin.natAdd k i) =
        ∑ ℓ : Fin L, ((blockC V)ᴴ * (phaseDiag n L (s := s) z)ᴴ *
          ((blockD V)ᴴ * (phaseDiag n L (s := s) z)ᴴ) ^ ℓ.val) a i := by
      intro z
      simp only [truncE, stackMat, Matrix.of_apply, Matrix.conjTranspose_apply, Fin.addCases_right,
        Matrix.sum_apply, star_sum]
      refine Finset.sum_congr rfl fun ℓ _ => ?_
      have hterm : (phaseDiag n L (s := s) z * (blockD V * phaseDiag n L (s := s) z) ^ ℓ.val * blockC V)ᴴ =
          (blockC V)ᴴ * (phaseDiag n L (s := s) z)ᴴ *
            ((blockD V)ᴴ * (phaseDiag n L (s := s) z)ᴴ) ^ ℓ.val := by
        simp only [Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mul_assoc]
        congr 1
        exact pow_mul_comm_shift (phaseDiag n L (s := s) z)ᴴ (blockD V)ᴴ ℓ.val
      exact congrFun (congrFun hterm a) i
    simp_rw [hbot, Finset.mul_sum] at hsum_ne
    rw [Finset.sum_comm] at hsum_ne
    have hex_l : ∃ ℓ : Fin L,
        (∑ z : PhaseLabel n L,
          star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
            ((blockC V)ᴴ * (phaseDiag n L (s := s) z)ᴴ *
              ((blockD V)ᴴ * (phaseDiag n L (s := s) z)ᴴ) ^ ℓ.val) a i) ≠ 0 := by
      by_contra hall; push Not at hall
      exact hsum_ne (Finset.sum_eq_zero fun ℓ _ => hall ℓ)
    rcases hex_l with ⟨ℓ, hℓ⟩
    exact fourier_walk_nonzero_implies_matchesFreq (blockC V)ᴴ (blockD V)ᴴ (-1) (Or.inr rfl)
      ℓ.val ℓ.isLt a i w (by simpa using hℓ)
  -- Case split on whether w = 0
  by_cases hw : w = fun _ => false
  · -- At w = 0, no internal column is nonzero, and only port column `castAdd s a` can be nonzero!
    have hsub : (Finset.univ.filter fun j : Fin (k + s) => fieldE_fourier n L V (w, a) j ≠ 0) ⊆
        {Fin.castAdd s a} := by
      intro j hj
      rw [Finset.mem_filter] at hj
      rw [Finset.mem_singleton]
      refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j hj.2
      · rw [hentry] at hne
        have htop : ∀ z : PhaseLabel n L,
            (truncE n L V z)ᴴ a (Fin.castAdd s b) = if a = b then 1 else 0 := by
          intro z; simp [truncE, stackMat, Matrix.conjTranspose_apply, Matrix.one_apply, eq_comm]
        by_contra hba
        have hab : a ≠ b := fun h => hba (congrArg (Fin.castAdd s) h.symm)
        simp_rw [htop] at hne
        simp [hab] at hne
      · obtain ⟨S, hS, _⟩ := hinternal i hne
        exact absurd hw (matchesFreq_ne_zero hL (Or.inr rfl) hS)
    exact (Finset.card_le_card hsub).trans (by simpa using hL)
  · -- At w ≠ 0, no port column is nonzero!
    let F := Finset.univ.filter fun j : Fin (k + s) => fieldE_fourier n L V (w, a) j ≠ 0
    by_cases hFempty : F = ∅
    · simp [F, hFempty]
    · obtain ⟨j0, hj0⟩ := Finset.nonempty_iff_ne_empty.mpr hFempty
      have hj0_ne : fieldE_fourier n L V (w, a) j0 ≠ 0 := (Finset.mem_filter.mp hj0).2
      have hport0 : ∀ b : Fin k, fieldE_fourier n L V (w, a) (Fin.castAdd s b) = 0 := by
        intro b
        rw [hentry]
        have htop : ∀ z : PhaseLabel n L,
            (truncE n L V z)ᴴ a (Fin.castAdd s b) = if a = b then 1 else 0 := by
          intro z; simp [truncE, stackMat, Matrix.conjTranspose_apply, Matrix.one_apply, eq_comm]
        simp_rw [htop]
        by_cases hab : a = b
        · simp only [hab, ↓reduceIte, mul_one]
          rw [fourier_const_eq_zero_of_ne_zero hw, mul_zero]
        · simp [hab]
      -- Extract witness multiset S0 from j0 (must be internal!)
      have hexS0 : ∃ S0 : Multiset ℕ, MatchesFreq n L s (-1) w S0 := by
        refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j0 hj0_ne
        · exact absurd (hport0 b) hne
        · obtain ⟨S0, hS0, _⟩ := hinternal i hne; exact ⟨S0, hS0⟩
      rcases hexS0 with ⟨S0, hS0⟩
      -- Map every j ∈ F injectively into S0.toFinset
      have hcard_le : F.card ≤ S0.toFinset.card := by
        refine Finset.card_le_card_of_injOn (fun j : Fin (k + s) => j.val - k + 1) ?_ ?_
        · intro j hj
          have hjne := (Finset.mem_filter.mp hj).2
          refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j hjne
          · exact absurd (hport0 b) hne
          · obtain ⟨S, hS, hiS⟩ := hinternal i hne
            have hEq : S = S0 := matchesFreq_unique hL hs (Or.inr rfl) hS hS0
            rw [hEq] at hiS
            dsimp only
            have hval : (Fin.natAdd k i).val - k + 1 = i.val + 1 := by simp
            rw [hval]
            exact Multiset.mem_toFinset.mpr hiS
        · intro j1 hj1 j2 hj2 heq
          dsimp only at heq
          have hj1ne := (Finset.mem_filter.mp hj1).2
          have hj2ne := (Finset.mem_filter.mp hj2).2
          have hge1 : k ≤ j1.val := by
            by_contra hlt
            have h1 : j1 = Fin.castAdd s ⟨j1.val, by omega⟩ := Fin.ext rfl
            rw [h1] at hj1ne; exact hj1ne (hport0 _)
          have hge2 : k ≤ j2.val := by
            by_contra hlt
            have h2 : j2 = Fin.castAdd s ⟨j2.val, by omega⟩ := Fin.ext rfl
            rw [h2] at hj2ne; exact hj2ne (hport0 _)
          exact Fin.ext (by omega)
      exact hcard_le.trans ((Multiset.toFinset_card_le S0).trans hS0.2.1)

/-- Proposition 4.3 (Row sparsity `≤ L` for `fieldR_fourier`). -/
theorem fieldR_fourier_row_sparse {n k s L : ℕ} (hL : 1 ≤ L) (hs : s ≤ 2 ^ n)
    (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) (p : PhaseLabel n L × Fin k) :
    (Finset.univ.filter fun j : Fin (k + s) => fieldR_fourier n L V p j ≠ 0).card ≤ L := by
  classical
  rcases p with ⟨w, a⟩
  have hentry : ∀ j : Fin (k + s),
      fieldR_fourier n L V (w, a) j =
      ((Real.sqrt 2 : ℂ)⁻¹) ^ freqQubits n L *
        ∑ z : PhaseLabel n L,
          star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
            (truncR n L V z)ᴴ a j := by
    intro j
    simp only [fieldR_fourier, Matrix.mul_apply, Matrix.conjTranspose_apply, multiQftTensor,
      fieldR_phase, Matrix.of_apply, Fintype.sum_prod_type]
    rw [Finset.sum_comm, Finset.sum_eq_single a]
    · simp only [↓reduceIte, Finset.mul_sum]
      refine Finset.sum_congr rfl fun z _ => by ring
    · intro a' _ ha'
      refine Finset.sum_eq_zero fun z _ => by simp [ha']
    · intro h; exact absurd (Finset.mem_univ a) h
  have hinternal : ∀ i : Fin s,
      fieldR_fourier n L V (w, a) (Fin.natAdd k i) ≠ 0 →
      ∃ S : Multiset ℕ, MatchesFreq n L s 1 w S ∧ i.val + 1 ∈ S := by
    intro i hne
    rw [hentry] at hne
    have hsum_ne : (∑ z : PhaseLabel n L,
        star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
          (truncR n L V z)ᴴ a (Fin.natAdd k i)) ≠ 0 := right_ne_zero_of_mul hne
    have hbot : ∀ z : PhaseLabel n L,
        (truncR n L V z)ᴴ a (Fin.natAdd k i) =
        ∑ ℓ : Fin L, (blockB V * phaseDiag n L (s := s) z *
          (blockD V * phaseDiag n L (s := s) z) ^ ℓ.val) a i := by
      intro z
      simp only [truncR, stackMat, Matrix.of_apply, Matrix.conjTranspose_apply, Fin.addCases_right,
        Matrix.sum_apply, star_sum]
      refine Finset.sum_congr rfl fun ℓ _ => ?_
      have hterm : (((phaseDiag n L (s := s) z)ᴴ * (blockD V)ᴴ) ^ ℓ.val *
          (phaseDiag n L (s := s) z)ᴴ * (blockB V)ᴴ)ᴴ =
          blockB V * phaseDiag n L (s := s) z *
            (blockD V * phaseDiag n L (s := s) z) ^ ℓ.val := by
        simp [Matrix.conjTranspose_mul, Matrix.conjTranspose_pow, Matrix.mul_assoc]
      exact congrFun (congrFun hterm a) i
    simp_rw [hbot, Finset.mul_sum] at hsum_ne
    rw [Finset.sum_comm] at hsum_ne
    have hex_l : ∃ ℓ : Fin L,
        (∑ z : PhaseLabel n L,
          star (slotCircuitMatrix (multiQftSlotCircuit (freqDims L) (freqBits n L)) z w) *
            (blockB V * phaseDiag n L (s := s) z *
              (blockD V * phaseDiag n L (s := s) z) ^ ℓ.val) a i) ≠ 0 := by
      by_contra hall; push Not at hall
      exact hsum_ne (Finset.sum_eq_zero fun ℓ _ => hall ℓ)
    rcases hex_l with ⟨ℓ, hℓ⟩
    exact fourier_walk_nonzero_implies_matchesFreq (blockB V) (blockD V) 1 (Or.inl rfl)
      ℓ.val ℓ.isLt a i w (by simpa using hℓ)
  by_cases hw : w = fun _ => false
  · have hsub : (Finset.univ.filter fun j : Fin (k + s) => fieldR_fourier n L V (w, a) j ≠ 0) ⊆
        {Fin.castAdd s a} := by
      intro j hj
      rw [Finset.mem_filter] at hj
      rw [Finset.mem_singleton]
      refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j hj.2
      · rw [hentry] at hne
        have htop : ∀ z : PhaseLabel n L,
            (truncR n L V z)ᴴ a (Fin.castAdd s b) = if a = b then 1 else 0 := by
          intro z; simp [truncR, stackMat, Matrix.conjTranspose_apply, Matrix.one_apply, eq_comm]
        by_contra hba
        have hab : a ≠ b := fun h => hba (congrArg (Fin.castAdd s) h.symm)
        simp_rw [htop] at hne
        simp [hab] at hne
      · obtain ⟨S, hS, _⟩ := hinternal i hne
        exact absurd hw (matchesFreq_ne_zero hL (Or.inl rfl) hS)
    exact (Finset.card_le_card hsub).trans (by simpa using hL)
  · let F := Finset.univ.filter fun j : Fin (k + s) => fieldR_fourier n L V (w, a) j ≠ 0
    by_cases hFempty : F = ∅
    · simp [F, hFempty]
    · obtain ⟨j0, hj0⟩ := Finset.nonempty_iff_ne_empty.mpr hFempty
      have hj0_ne : fieldR_fourier n L V (w, a) j0 ≠ 0 := (Finset.mem_filter.mp hj0).2
      have hport0 : ∀ b : Fin k, fieldR_fourier n L V (w, a) (Fin.castAdd s b) = 0 := by
        intro b
        rw [hentry]
        have htop : ∀ z : PhaseLabel n L,
            (truncR n L V z)ᴴ a (Fin.castAdd s b) = if a = b then 1 else 0 := by
          intro z; simp [truncR, stackMat, Matrix.conjTranspose_apply, Matrix.one_apply, eq_comm]
        simp_rw [htop]
        by_cases hab : a = b
        · simp only [hab, ↓reduceIte, mul_one]
          rw [fourier_const_eq_zero_of_ne_zero hw, mul_zero]
        · simp [hab]
      have hexS0 : ∃ S0 : Multiset ℕ, MatchesFreq n L s 1 w S0 := by
        refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j0 hj0_ne
        · exact absurd (hport0 b) hne
        · obtain ⟨S0, hS0, _⟩ := hinternal i hne; exact ⟨S0, hS0⟩
      rcases hexS0 with ⟨S0, hS0⟩
      have hcard_le : F.card ≤ S0.toFinset.card := by
        refine Finset.card_le_card_of_injOn (fun j : Fin (k + s) => j.val - k + 1) ?_ ?_
        · intro j hj
          have hjne := (Finset.mem_filter.mp hj).2
          refine Fin.addCases (fun b hne => ?_) (fun i hne => ?_) j hjne
          · exact absurd (hport0 b) hne
          · obtain ⟨S, hS, hiS⟩ := hinternal i hne
            have hEq : S = S0 := matchesFreq_unique hL hs (Or.inl rfl) hS hS0
            rw [hEq] at hiS
            dsimp only
            have hval : (Fin.natAdd k i).val - k + 1 = i.val + 1 := by simp
            rw [hval]
            exact Multiset.mem_toFinset.mpr hiS
        · intro j1 hj1 j2 hj2 heq
          dsimp only at heq
          have hj1ne := (Finset.mem_filter.mp hj1).2
          have hj2ne := (Finset.mem_filter.mp hj2).2
          have hge1 : k ≤ j1.val := by
            by_contra hlt
            have h1 : j1 = Fin.castAdd s ⟨j1.val, by omega⟩ := Fin.ext rfl
            rw [h1] at hj1ne; exact hj1ne (hport0 _)
          have hge2 : k ≤ j2.val := by
            by_contra hlt
            have h2 : j2 = Fin.castAdd s ⟨j2.val, by omega⟩ := Fin.ext rfl
            rw [h2] at hj2ne; exact hj2ne (hport0 _)
          exact Fin.ext (by omega)
      exact hcard_le.trans ((Multiset.toFinset_card_le S0).trans hS0.2.1)

end

end QuantumMassProduction

end Bundle_FourierFields

/-! ==========================================================================
    Module: PC1063.ContractingBlock
    ========================================================================== -/

section Bundle_ContractingBlock

open Filter MeasureTheory ProbabilityTheory
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator

namespace QuantumMassProduction

noncomputable section

/-! ### Part 1: 1D standard Gaussian moments and Wick identity -/

/-- Standard 1D Gaussian measure `N(0, 1)`. -/
abbrev stdGaussian : Measure ℝ := ProbabilityTheory.gaussianReal 0 1

/-- Product of `q` i.i.d. standard 1D Gaussians. -/
abbrev stdGaussianPi (q : ℕ) : Measure (Fin q → ℝ) :=
  Measure.pi (fun _ : Fin q => stdGaussian)

lemma gaussianPDFReal_std (x : ℝ) :
    ProbabilityTheory.gaussianPDFReal 0 1 x =
      (Real.sqrt (2 * Real.pi))⁻¹ * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
  simp only [ProbabilityTheory.gaussianPDFReal, NNReal.coe_one, mul_one, sub_zero]
  congr 1; congr 1; ring

lemma integrable_abs_pow_mul_exp_neg_half_sq (m : ℕ) :
    Integrable (fun x : ℝ => |x| ^ m * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) := by
  have hIoi : IntegrableOn (fun x : ℝ => |x| ^ m * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) (Set.Ioi 0) := by
    have h1 := integrableOn_rpow_mul_exp_neg_mul_sq (b := (1 / 2 : ℝ)) (by norm_num)
      (s := (m : ℝ)) (by linarith [Nat.cast_nonneg (α := ℝ) m])
    refine h1.congr_fun (fun x hx => ?_) measurableSet_Ioi
    have hx0 : 0 ≤ x := le_of_lt hx
    dsimp only
    rw [abs_of_nonneg hx0, Real.rpow_natCast]
  rw [← integrableOn_univ, ← Set.Iio_union_Ici (a := (0 : ℝ)), integrableOn_union,
    integrableOn_Ici_iff_integrableOn_Ioi]
  refine ⟨?_, hIoi⟩
  rw [← (Measure.measurePreserving_neg (volume : Measure ℝ)).integrableOn_comp_preimage
      (Homeomorph.neg ℝ).measurableEmbedding]
  simp only [Function.comp_def, abs_neg, neg_sq, Set.neg_preimage, Set.neg_Iio, neg_zero]
  exact hIoi

lemma integrable_pow_mul_exp_neg_half_sq (m : ℕ) :
    Integrable (fun x : ℝ => x ^ m * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) := by
  refine (integrable_abs_pow_mul_exp_neg_half_sq m).mono' ?_ ?_
  · fun_prop
  · refine ae_of_all _ fun x => ?_
    rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_of_nonneg (Real.exp_pos _).le]

lemma integrable_pow_stdGaussian (m : ℕ) :
    Integrable (fun x : ℝ => x ^ m) stdGaussian := by
  rw [stdGaussian, ProbabilityTheory.gaussianReal_of_var_ne_zero _ one_ne_zero,
    integrable_withDensity_iff (ProbabilityTheory.measurable_gaussianPDF 0 1)
      (ae_of_all _ fun _ => ProbabilityTheory.gaussianPDF_lt_top)]
  have heq : (fun x : ℝ => x ^ m * (ProbabilityTheory.gaussianPDF 0 1 x).toReal) =
      fun x : ℝ => (Real.sqrt (2 * Real.pi))⁻¹ * (x ^ m * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) := by
    funext x
    rw [ProbabilityTheory.toReal_gaussianPDF, gaussianPDFReal_std]
    ring
  rw [heq]
  exact (integrable_pow_mul_exp_neg_half_sq m).const_mul _

lemma integrable_abs_stdGaussian :
    Integrable (fun x : ℝ => |x|) stdGaussian := by
  rw [stdGaussian, ProbabilityTheory.gaussianReal_of_var_ne_zero _ one_ne_zero,
    integrable_withDensity_iff (ProbabilityTheory.measurable_gaussianPDF 0 1)
      (ae_of_all _ fun _ => ProbabilityTheory.gaussianPDF_lt_top)]
  have heq : (fun x : ℝ => |x| * (ProbabilityTheory.gaussianPDF 0 1 x).toReal) =
      fun x : ℝ => (Real.sqrt (2 * Real.pi))⁻¹ * (|x| ^ 1 * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) := by
    funext x
    rw [ProbabilityTheory.toReal_gaussianPDF, gaussianPDFReal_std]
    simp; ring
  rw [heq]
  exact (integrable_abs_pow_mul_exp_neg_half_sq 1).const_mul _

lemma integral_pow_succ_stdGaussian (m : ℕ) :
    ∫ x : ℝ, x ^ (m + 1) ∂stdGaussian = (m : ℝ) * ∫ x : ℝ, x ^ (m - 1) ∂stdGaussian := by
  rw [stdGaussian,
    ProbabilityTheory.integral_gaussianReal_eq_integral_smul one_ne_zero,
    ProbabilityTheory.integral_gaussianReal_eq_integral_smul one_ne_zero]
  simp_rw [smul_eq_mul, gaussianPDFReal_std]
  have hL : (∫ x : ℝ, (Real.sqrt (2 * Real.pi))⁻¹ * Real.exp (-(1 / 2 : ℝ) * x ^ 2) * x ^ (m + 1)) =
      (Real.sqrt (2 * Real.pi))⁻¹ * ∫ x : ℝ, x ^ (m + 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
    rw [← MeasureTheory.integral_const_mul]
    congr 1; funext x; ring
  have hR : (∫ x : ℝ, (Real.sqrt (2 * Real.pi))⁻¹ * Real.exp (-(1 / 2 : ℝ) * x ^ 2) * x ^ (m - 1)) =
      (Real.sqrt (2 * Real.pi))⁻¹ * ∫ x : ℝ, x ^ (m - 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
    rw [← MeasureTheory.integral_const_mul]
    congr 1; funext x; ring
  rw [hL, hR]
  have hibp : ∫ x : ℝ, x ^ (m + 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2) =
      (m : ℝ) * ∫ x : ℝ, x ^ (m - 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
    let f : ℝ → ℝ := fun x => x ^ m * Real.exp (-(1 / 2 : ℝ) * x ^ 2)
    let f' : ℝ → ℝ := fun x =>
      (m : ℝ) * (x ^ (m - 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) -
        x ^ (m + 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2)
    have hderiv : ∀ x : ℝ, HasDerivAt f (f' x) x := by
      intro x
      have h1 : HasDerivAt (fun t : ℝ => t ^ m) ((m : ℝ) * x ^ (m - 1)) x := hasDerivAt_pow m x
      have h2 : HasDerivAt (fun t : ℝ => -(1 / 2 : ℝ) * t ^ 2) (-x) x := by
        have hsq := hasDerivAt_pow 2 x
        convert hsq.const_mul (-(1 / 2 : ℝ)) using 1
        ring
      have h3 : HasDerivAt (fun t : ℝ => Real.exp (-(1 / 2 : ℝ) * t ^ 2))
          (Real.exp (-(1 / 2 : ℝ) * x ^ 2) * (-x)) x := h2.exp
      convert h1.mul h3 using 1
      simp only [f']
      ring
    have hf : Integrable f := integrable_pow_mul_exp_neg_half_sq m
    have hf' : Integrable f' :=
      ((integrable_pow_mul_exp_neg_half_sq (m - 1)).const_mul (m : ℝ)).sub
        (integrable_pow_mul_exp_neg_half_sq (m + 1))
    have hzero : ∫ x : ℝ, f' x = 0 :=
      MeasureTheory.integral_eq_zero_of_hasDerivAt_of_integrable hderiv hf' hf
    have hsub : ∫ x : ℝ, f' x =
        (m : ℝ) * (∫ x : ℝ, x ^ (m - 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) -
        ∫ x : ℝ, x ^ (m + 1) * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
      dsimp only [f']
      rw [MeasureTheory.integral_sub
        ((integrable_pow_mul_exp_neg_half_sq (m - 1)).const_mul (m : ℝ))
        (integrable_pow_mul_exp_neg_half_sq (m + 1)),
        MeasureTheory.integral_const_mul]
    linarith
  rw [hibp]; ring

lemma half_le_integral_abs_stdGaussian :
    (1 : ℝ) / 2 ≤ ∫ x : ℝ, |x| ∂stdGaussian := by
  rw [stdGaussian, ProbabilityTheory.integral_gaussianReal_eq_integral_smul one_ne_zero]
  simp_rw [smul_eq_mul, gaussianPDFReal_std]
  have hfact : (∫ x : ℝ, (Real.sqrt (2 * Real.pi))⁻¹ * Real.exp (-(1 / 2 : ℝ) * x ^ 2) * |x|) =
      (Real.sqrt (2 * Real.pi))⁻¹ * ∫ x : ℝ, |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2) := by
    rw [← MeasureTheory.integral_const_mul]
    congr 1; funext x; ring
  rw [hfact]
  have hint_pos : ∫ x in Set.Ioi (0 : ℝ), x * Real.exp (-(1 / 2 : ℝ) * x ^ 2) = 1 := by
    let F : ℝ → ℝ := fun x => -Real.exp (-(1 / 2 : ℝ) * x ^ 2)
    have hderiv : ∀ x ∈ Set.Ici (0 : ℝ), HasDerivAt F (x * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) x := by
      intro x _
      have h1 : HasDerivAt (fun t : ℝ => -(1 / 2 : ℝ) * t ^ 2) (-x) x := by
        convert (hasDerivAt_pow 2 x).const_mul (-(1 / 2 : ℝ)) using 1; ring
      convert h1.exp.neg using 1; ring
    have hintOn : IntegrableOn (fun x : ℝ => x * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) (Set.Ioi 0) :=
      (integrable_pow_mul_exp_neg_half_sq 1).integrableOn.congr_fun
        (fun x _ => by simp) measurableSet_Ioi
    have hlim : Tendsto F atTop (𝓝 0) := by
      have hsq : Tendsto (fun x : ℝ => -(1 / 2 : ℝ) * x ^ 2) atTop atBot := by
        have hx2 : Tendsto (fun x : ℝ => x ^ 2) atTop atTop :=
          tendsto_pow_atTop (by norm_num)
        exact Tendsto.const_mul_atTop_of_neg (by norm_num : -(1 / 2 : ℝ) < 0) hx2
      have hexp : Tendsto (fun x : ℝ => Real.exp (-(1 / 2 : ℝ) * x ^ 2)) atTop (𝓝 0) :=
        Real.tendsto_exp_atBot.comp hsq
      simpa [F] using hexp.neg
    have hftc := MeasureTheory.integral_Ioi_of_hasDerivAt_of_tendsto' hderiv hintOn hlim
    simpa [F] using hftc
  have hfull : ∫ x : ℝ, |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2) = 2 := by
    have hint := integrable_abs_pow_mul_exp_neg_half_sq 1
    have hint' : Integrable (fun x : ℝ => |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) := by
      simpa using hint
    rw [← MeasureTheory.setIntegral_univ, ← Set.Iic_union_Ioi (a := (0 : ℝ)),
      MeasureTheory.setIntegral_union (Set.Iic_disjoint_Ioi le_rfl) measurableSet_Ioi
        hint'.integrableOn hint'.integrableOn]
    have hpos_eq : ∫ x in Set.Ioi (0 : ℝ), |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2) = 1 := by
      have hcongr : ∫ x in Set.Ioi (0 : ℝ), |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2) =
          ∫ x in Set.Ioi (0 : ℝ), x * Real.exp (-(1 / 2 : ℝ) * x ^ 2) :=
        MeasureTheory.setIntegral_congr_fun measurableSet_Ioi fun x hx => by rw [abs_of_pos hx]
      rw [hcongr, hint_pos]
    have hneg_eq : ∫ x in Set.Iic (0 : ℝ), |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2) = 1 := by
      rw [MeasureTheory.integral_Iic_eq_integral_Iio]
      have hmp := (Measure.measurePreserving_neg (volume : Measure ℝ)).setIntegral_preimage_emb
        (Homeomorph.neg ℝ).measurableEmbedding
        (fun x : ℝ => |x| * Real.exp (-(1 / 2 : ℝ) * x ^ 2)) (Set.Iio 0)
      simp only [Set.neg_preimage, Set.neg_Iio, neg_zero, abs_neg, neg_sq] at hmp
      rw [← hmp, hpos_eq]
    linarith
  rw [hfull]
  have hpi : Real.pi < 4 := Real.pi_lt_four
  have hsqrt_pos : 0 < Real.sqrt (2 * Real.pi) := Real.sqrt_pos.mpr (by linarith [Real.pi_pos])
  have hsqrt_lt : Real.sqrt (2 * Real.pi) < 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by norm_num]
    exact Real.sqrt_lt_sqrt (by linarith [Real.pi_pos]) (by linarith)
  rw [show (Real.sqrt (2 * Real.pi))⁻¹ * 2 = 2 / Real.sqrt (2 * Real.pi) by ring]
  rw [le_div_iff₀ hsqrt_pos]
  linarith

lemma measurePreserving_sign_stdGaussian (b : Bool) :
    MeasurePreserving (fun x : ℝ => if b then x else -x) stdGaussian stdGaussian := by
  cases b
  · exact ⟨measurable_neg, by simpa [stdGaussian] using ProbabilityTheory.gaussianReal_map_neg (μ := 0) (v := 1)⟩
  · exact MeasurePreserving.id _

lemma measurePreserving_sign_stdGaussianPi {q : ℕ} (ε : Fin q → Bool) :
    MeasurePreserving (fun g : Fin q → ℝ => fun i => if ε i then g i else -g i)
      (stdGaussianPi q) (stdGaussianPi q) :=
  MeasureTheory.measurePreserving_pi _ _ (fun i => measurePreserving_sign_stdGaussian (ε i))

/-- Combinatorial Gaussian integration-by-parts (Wick step) for a product of `k + 2` coordinates. -/
lemma gaussian_wick_step {q k : ℕ} (seq : Fin (k + 2) → Fin q) :
    (∫ g : Fin q → ℝ, (∏ r : Fin (k + 2), g (seq r)) ∂(stdGaussianPi q)) =
    ∑ p : Fin (k + 1),
      if seq p.succ = seq 0 then
        ∫ g : Fin q → ℝ, (∏ r : Fin k, g (seq (p.succAbove r).succ)) ∂(stdGaussianPi q)
      else 0 := by
  classical
  have hprod_eq : ∀ {m : ℕ} (s : Fin m → Fin q) (g : Fin q → ℝ),
      (∏ r : Fin m, g (s r)) =
        ∏ i : Fin q, (g i) ^ (Finset.univ.filter (fun r : Fin m => s r = i)).card := by
    intro m s g
    rw [← Finset.prod_fiberwise_of_maps_to (g := s) (t := Finset.univ) (fun _ _ => Finset.mem_univ _)]
    refine Finset.prod_congr rfl fun i _ => ?_
    have : ∀ r ∈ Finset.univ.filter (fun r : Fin m => s r = i), g (s r) = g i := fun r hr => by
      rw [(Finset.mem_filter.mp hr).2]
    rw [Finset.prod_congr rfl this, Finset.prod_const]
  have hint_eq : ∀ {m : ℕ} (s : Fin m → Fin q),
      (∫ g : Fin q → ℝ, (∏ r : Fin m, g (s r)) ∂(stdGaussianPi q)) =
        ∏ i : Fin q, ∫ x : ℝ, x ^ (Finset.univ.filter (fun r : Fin m => s r = i)).card ∂stdGaussian := by
    intro m s
    simp_rw [hprod_eq s]
    exact MeasureTheory.integral_fintype_prod_eq_prod _
  rw [hint_eq seq]
  let i0 : Fin q := seq 0
  let S_tail : Finset (Fin (k + 1)) := Finset.univ.filter (fun p : Fin (k + 1) => seq p.succ = i0)
  have hcnt_i0 : (Finset.univ.filter (fun r : Fin (k + 2) => seq r = i0)).card = S_tail.card + 1 := by
    have hpart : Finset.univ.filter (fun r : Fin (k + 2) => seq r = i0) =
        insert 0 (S_tail.map ⟨Fin.succ, Fin.succ_injective _⟩) := by
      ext r
      refine Fin.cases ?_ (fun p => ?_) r
      · simp [i0]
      · simp [S_tail, Fin.succ_ne_zero]
    rw [hpart, Finset.card_insert_of_notMem, Finset.card_map]
    simp [Fin.succ_ne_zero]
  rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0), hcnt_i0,
    integral_pow_succ_stdGaussian S_tail.card, mul_assoc]
  have hcard_sum : (S_tail.card : ℝ) *
      ((∫ x : ℝ, x ^ (S_tail.card - 1) ∂stdGaussian) *
        ∏ i ∈ Finset.univ.erase i0,
          ∫ x : ℝ, x ^ (Finset.univ.filter (fun r : Fin (k + 2) => seq r = i)).card ∂stdGaussian) =
      ∑ p ∈ S_tail,
        ((∫ x : ℝ, x ^ (S_tail.card - 1) ∂stdGaussian) *
          ∏ i ∈ Finset.univ.erase i0,
            ∫ x : ℝ, x ^ (Finset.univ.filter (fun r : Fin (k + 2) => seq r = i)).card ∂stdGaussian) := by
    rw [Finset.sum_const, nsmul_eq_mul]
  rw [hcard_sum]
  rw [← Finset.sum_filter]
  refine Finset.sum_congr rfl fun p hp => ?_
  have hp_eq : seq p.succ = i0 := (Finset.mem_filter.mp hp).2
  rw [hint_eq (fun r : Fin k => seq (p.succAbove r).succ),
    ← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i0)]
  congr 1
  · congr 1; funext x; congr 1
    have hbij : (Finset.univ.filter (fun r : Fin k => seq (p.succAbove r).succ = i0)).card =
        (S_tail.erase p).card := by
      refine Finset.card_bij (fun r _ => p.succAbove r) ?_ ?_ ?_
      · intro r hr
        have hsr := (Finset.mem_filter.mp hr).2
        exact Finset.mem_erase.mpr ⟨Fin.succAbove_ne p r, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hsr⟩⟩
      · intro r1 _ r2 _ h; exact Fin.succAbove_right_injective h
      · intro q' hq'
        rcases Finset.mem_erase.mp hq' with ⟨hne, hmem⟩
        obtain ⟨r, rfl⟩ := Fin.exists_succAbove_eq hne
        exact ⟨r, Finset.mem_filter.mpr ⟨Finset.mem_univ _, (Finset.mem_filter.mp hmem).2⟩, rfl⟩
    rw [hbij, Finset.card_erase_of_mem hp]
  · refine Finset.prod_congr rfl fun i hi => ?_
    have hne : i ≠ i0 := (Finset.mem_erase.mp hi).1
    congr 1; funext x; congr 1
    symm
    refine Finset.card_bij (fun r _ => (p.succAbove r).succ) ?_ ?_ ?_
    · intro r hr
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, (Finset.mem_filter.mp hr).2⟩
    · intro r1 _ r2 _ h
      exact Fin.succAbove_right_injective (Fin.succ_injective _ h)
    · intro q' hq'
      have hsq' := (Finset.mem_filter.mp hq').2
      refine Fin.cases (fun h0 => absurd (h0.symm.trans rfl) hne) (fun q1 hq1 => ?_) q' hsq'
      have hq1_ne : q1 ≠ p := fun h => hne (by rw [← hq1, h, hp_eq])
      obtain ⟨r, rfl⟩ := Fin.exists_succAbove_eq hq1_ne
      exact ⟨r, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hq1⟩, rfl⟩

lemma integrable_prod_seq_stdGaussianPi {q m : ℕ} (seq : Fin m → Fin q) :
    Integrable (fun g : Fin q → ℝ => ∏ r : Fin m, g (seq r)) (stdGaussianPi q) := by
  have heq : (fun g : Fin q → ℝ => ∏ r : Fin m, g (seq r)) =
      fun g : Fin q → ℝ => ∏ i : Fin q, (g i) ^ (Finset.univ.filter (fun r : Fin m => seq r = i)).card := by
    funext g
    rw [← Finset.prod_fiberwise_of_maps_to (g := seq) (t := Finset.univ) (fun _ _ => Finset.mem_univ _)]
    refine Finset.prod_congr rfl fun i _ => ?_
    have : ∀ r ∈ Finset.univ.filter (fun r : Fin m => seq r = i), g (seq r) = g i := fun r hr => by
      rw [(Finset.mem_filter.mp hr).2]
    rw [Finset.prod_congr rfl this, Finset.prod_const]
  rw [heq]
  exact MeasureTheory.Integrable.fintype_prod fun i => integrable_pow_stdGaussian _

/-! ### Part 2: Matrix Rademacher moment bound (OpenAI Lemma 3.1) -/

/-- For Hermitian `A, X` and even `m = 2 * b`, `Re Tr(A X^ℓ A X^(m-ℓ)) ≤ Re Tr(A^2 X^m)`. -/
lemma trace_hermitian_reorder_le {α : Type*} [Fintype α] [DecidableEq α]
    {A X : Matrix α α ℂ} (hA : A.IsHermitian) (hX : X.IsHermitian)
    {b ℓ : ℕ} (hℓ : ℓ ≤ 2 * b) :
    (Matrix.trace (A * X ^ ℓ * A * X ^ (2 * b - ℓ))).re ≤
      (Matrix.trace (A * A * X ^ (2 * b))).re := by
  let U : Matrix α α ℂ := hX.eigenvectorUnitary
  let ev : α → ℝ := hX.eigenvalues
  have hU_left : Uᴴ * U = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hX.eigenvectorUnitary.2
  have hU_right : U * Uᴴ = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hX.eigenvectorUnitary.2
  have hX_spec : X = U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose, Function.comp_def] using
      hX.spectral_theorem
  have hX_pow : ∀ k : ℕ, X ^ k = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ := by
    intro k
    induction k with
    | zero =>
      simp only [pow_zero]
      have : Matrix.diagonal (fun _ : α => (1 : ℂ)) = 1 := Matrix.diagonal_one
      rw [this, Matrix.mul_one, hU_right]
    | succ k ih =>
      rw [pow_succ, ih, hX_spec]
      calc U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ *
            (U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ)
          = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * (Uᴴ * U) *
              Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by simp [Matrix.mul_assoc]
        _ = U * (Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) *
              Matrix.diagonal (fun i => (ev i : ℂ))) * Uᴴ := by
              rw [hU_left, Matrix.mul_one]; simp [Matrix.mul_assoc]
        _ = U * Matrix.diagonal (fun i => ((ev i) ^ (k + 1) : ℂ)) * Uᴴ := by
              rw [Matrix.diagonal_mul_diagonal]
              simp only [← pow_succ]
  let B : Matrix α α ℂ := Uᴴ * A * U
  have hB : B.IsHermitian := by
    rw [Matrix.IsHermitian]
    simp only [B, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, hA.eq, Matrix.mul_assoc]
  have hB_sym : ∀ j k : α, ‖B j k‖ = ‖B k j‖ := by
    intro j k
    have hjk : B j k = star (B k j) := by
      have := congrFun (congrFun hB.eq j) k
      simpa [Matrix.conjTranspose_apply] using this.symm
    rw [hjk, Complex.star_def, Complex.norm_conj]
  have hLHS : Matrix.trace (A * X ^ ℓ * A * X ^ (2 * b - ℓ)) =
      ∑ j : α, ∑ k : α, ((‖B j k‖ ^ 2 : ℝ) : ℂ) * ((ev k ^ ℓ * ev j ^ (2 * b - ℓ) : ℝ) : ℂ) := by
    rw [hX_pow ℓ, hX_pow (2 * b - ℓ)]
    have hcyc : Matrix.trace (A * (U * Matrix.diagonal (fun i => ((ev i) ^ ℓ : ℂ)) * Uᴴ) *
        A * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b - ℓ) : ℂ)) * Uᴴ)) =
      Matrix.trace (B * Matrix.diagonal (fun i => ((ev i) ^ ℓ : ℂ)) *
        B * Matrix.diagonal (fun i => ((ev i) ^ (2 * b - ℓ) : ℂ))) := by
      have h1 : A * (U * Matrix.diagonal (fun i => ((ev i) ^ ℓ : ℂ)) * Uᴴ) *
          A * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b - ℓ) : ℂ)) * Uᴴ) =
        (A * U * Matrix.diagonal (fun i => ((ev i) ^ ℓ : ℂ)) * Uᴴ *
          A * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b - ℓ) : ℂ))) * Uᴴ := by
        simp [Matrix.mul_assoc]
      rw [h1, Matrix.trace_mul_comm]
      congr 1; simp [B, Matrix.mul_assoc]
    rw [hcyc]
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_diagonal]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Matrix.mul_apply, Finset.sum_mul]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Matrix.mul_diagonal]
    have hkj : B k j = star (B j k) := by
      have := congrFun (congrFun hB.eq k) j
      simpa [Matrix.conjTranspose_apply] using this.symm
    rw [hkj]
    have hmul : B j k * star (B j k) = ((‖B j k‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [Complex.ofReal_mul, Complex.ofReal_pow, Complex.ofReal_pow]
    calc B j k * (ev k : ℂ) ^ ℓ * star (B j k) * (ev j : ℂ) ^ (2 * b - ℓ)
        = (B j k * star (B j k)) * ((ev k : ℂ) ^ ℓ * (ev j : ℂ) ^ (2 * b - ℓ)) := by ring
      _ = ((‖B j k‖ ^ 2 : ℝ) : ℂ) * ((ev k : ℂ) ^ ℓ * (ev j : ℂ) ^ (2 * b - ℓ)) := by rw [hmul]
      _ = ((‖B j k‖ : ℂ) ^ 2) * ((ev k : ℂ) ^ ℓ * ((ev j ^ (2 * b - ℓ) : ℝ) : ℂ)) := by
          rw [Complex.ofReal_pow, Complex.ofReal_pow]
  have hRHS : Matrix.trace (A * A * X ^ (2 * b)) =
      ∑ j : α, ∑ k : α, ((‖B j k‖ ^ 2 : ℝ) : ℂ) * ((ev j ^ (2 * b) : ℝ) : ℂ) := by
    rw [hX_pow (2 * b)]
    have hcyc : Matrix.trace (A * A * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ)) =
        Matrix.trace (B * B * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) := by
      have h1 : A * A * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ) =
          (A * A * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) * Uᴴ := by
        simp [Matrix.mul_assoc]
      rw [h1, Matrix.trace_mul_comm]
      have h2 : Uᴴ * (A * A * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) =
          B * B * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) := by
        calc Uᴴ * (A * A * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)))
            = Uᴴ * A * (U * Uᴴ) * A * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) := by
                rw [hU_right, Matrix.mul_one]; simp [Matrix.mul_assoc]
          _ = B * B * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) := by
                simp [B, Matrix.mul_assoc]
      rw [h2]
    rw [hcyc]
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_diagonal]
    simp only [Matrix.mul_apply]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun k _ => ?_
    have hkj : B k j = star (B j k) := by
      have := congrFun (congrFun hB.eq k) j
      simpa [Matrix.conjTranspose_apply] using this.symm
    rw [hkj]
    have hmul : B j k * star (B j k) = ((‖B j k‖ ^ 2 : ℝ) : ℂ) := by
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    rw [hmul, ← Complex.ofReal_pow]
  rw [hLHS, hRHS]
  simp only [Complex.re_sum, ← Complex.ofReal_mul, Complex.ofReal_re]
  -- Symmetrize over (j, k) and (k, j)
  have hsymL : (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * (ev k ^ ℓ * ev j ^ (2 * b - ℓ))) =
      ∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * (ev j ^ ℓ * ev k ^ (2 * b - ℓ)) := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => ?_
    rw [hB_sym k j]
  have hsymR : (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * ev j ^ (2 * b)) =
      ∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * ev k ^ (2 * b) := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => ?_
    rw [hB_sym k j]
  have h2le :
      (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * (ev k ^ ℓ * ev j ^ (2 * b - ℓ))) +
      (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * (ev j ^ ℓ * ev k ^ (2 * b - ℓ))) ≤
      (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * ev j ^ (2 * b)) +
      (∑ j : α, ∑ k : α, ‖B j k‖ ^ 2 * ev k ^ (2 * b)) := by
    simp only [← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun j _ => Finset.sum_le_sum fun k _ => ?_
    have hpt : ev k ^ ℓ * ev j ^ (2 * b - ℓ) + ev j ^ ℓ * ev k ^ (2 * b - ℓ) ≤
        ev j ^ (2 * b) + ev k ^ (2 * b) := by
      have habs : |ev j| ^ (2 * b) = ev j ^ (2 * b) ∧ |ev k| ^ (2 * b) = ev k ^ (2 * b) := by
        constructor <;> rw [pow_mul, sq_abs, ← pow_mul]
      have htri1 : ev k ^ ℓ * ev j ^ (2 * b - ℓ) ≤ |ev k| ^ ℓ * |ev j| ^ (2 * b - ℓ) := by
        calc ev k ^ ℓ * ev j ^ (2 * b - ℓ)
            ≤ |ev k ^ ℓ * ev j ^ (2 * b - ℓ)| := le_abs_self _
          _ = |ev k| ^ ℓ * |ev j| ^ (2 * b - ℓ) := by rw [abs_mul, abs_pow, abs_pow]
      have htri2 : ev j ^ ℓ * ev k ^ (2 * b - ℓ) ≤ |ev j| ^ ℓ * |ev k| ^ (2 * b - ℓ) := by
        calc ev j ^ ℓ * ev k ^ (2 * b - ℓ)
            ≤ |ev j ^ ℓ * ev k ^ (2 * b - ℓ)| := le_abs_self _
          _ = |ev j| ^ ℓ * |ev k| ^ (2 * b - ℓ) := by rw [abs_mul, abs_pow, abs_pow]
      have hcheb : 0 ≤ (|ev j| ^ ℓ - |ev k| ^ ℓ) * (|ev j| ^ (2 * b - ℓ) - |ev k| ^ (2 * b - ℓ)) := by
        rcases le_total |ev j| |ev k| with hle | hle
        · exact mul_nonneg_of_nonpos_of_nonpos
            (sub_nonpos.mpr (pow_le_pow_left₀ (abs_nonneg _) hle _))
            (sub_nonpos.mpr (pow_le_pow_left₀ (abs_nonneg _) hle _))
        · exact mul_nonneg
            (sub_nonneg.mpr (pow_le_pow_left₀ (abs_nonneg _) hle _))
            (sub_nonneg.mpr (pow_le_pow_left₀ (abs_nonneg _) hle _))
      have hexp : (|ev j| ^ ℓ - |ev k| ^ ℓ) * (|ev j| ^ (2 * b - ℓ) - |ev k| ^ (2 * b - ℓ)) =
          |ev j| ^ (2 * b) + |ev k| ^ (2 * b) -
          (|ev k| ^ ℓ * |ev j| ^ (2 * b - ℓ) + |ev j| ^ ℓ * |ev k| ^ (2 * b - ℓ)) := by
        have hp1 : |ev j| ^ ℓ * |ev j| ^ (2 * b - ℓ) = |ev j| ^ (2 * b) := by
          rw [← pow_add, Nat.add_sub_of_le hℓ]
        have hp2 : |ev k| ^ ℓ * |ev k| ^ (2 * b - ℓ) = |ev k| ^ (2 * b) := by
          rw [← pow_add, Nat.add_sub_of_le hℓ]
        linarith
      linarith
    have hnn : 0 ≤ ‖B j k‖ ^ 2 := sq_nonneg _
    nlinarith
  linarith

/-- For Hermitian `S, X` and `v ≥ 0` with `‖S‖ ≤ v`, `Re Tr(S X^(2b)) ≤ v * Re Tr(X^(2b))`. -/
lemma trace_hermitian_mul_even_pow_le {α : Type*} [Fintype α] [DecidableEq α]
    {S X : Matrix α α ℂ} (hX : X.IsHermitian) {v : ℝ} (hS : ‖S‖ ≤ v) (b : ℕ) :
    (Matrix.trace (S * X ^ (2 * b))).re ≤ v * (Matrix.trace (X ^ (2 * b))).re := by
  let U : Matrix α α ℂ := hX.eigenvectorUnitary
  let ev : α → ℝ := hX.eigenvalues
  have hU_left : Uᴴ * U = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hX.eigenvectorUnitary.2
  have hU_right : U * Uᴴ = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hX.eigenvectorUnitary.2
  have hX_spec : X = U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose, Function.comp_def] using
      hX.spectral_theorem
  have hX_pow : X ^ (2 * b) = U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ := by
    have hpow : ∀ k : ℕ, X ^ k = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ := by
      intro k
      induction k with
      | zero =>
        simp only [pow_zero]
        rw [Matrix.diagonal_one, Matrix.mul_one, hU_right]
      | succ k ih =>
        rw [pow_succ, ih, hX_spec]
        calc U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ *
              (U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ)
            = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * (Uᴴ * U) *
                Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by simp [Matrix.mul_assoc]
          _ = U * (Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) *
                Matrix.diagonal (fun i => (ev i : ℂ))) * Uᴴ := by
                rw [hU_left, Matrix.mul_one]; simp [Matrix.mul_assoc]
          _ = U * Matrix.diagonal (fun i => ((ev i) ^ (k + 1) : ℂ)) * Uᴴ := by
                rw [Matrix.diagonal_mul_diagonal]
                simp only [← pow_succ]
    exact hpow (2 * b)
  let T : Matrix α α ℂ := Uᴴ * S * U
  have hT_norm : ‖T‖ ≤ v := by
    have hT : ‖T‖ = ‖S‖ := by
      dsimp only [T]
      rw [l2_opNorm_mul_unitary_right _ hX.eigenvectorUnitary.2,
        ← Matrix.star_eq_conjTranspose,
        l2_opNorm_mul_unitary_left (Unitary.star_mem hX.eigenvectorUnitary.2)]
    linarith
  have hL : Matrix.trace (S * X ^ (2 * b)) =
      ∑ i : α, T i i * ((ev i ^ (2 * b) : ℝ) : ℂ) := by
    rw [hX_pow]
    have hcyc : Matrix.trace (S * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ)) =
        Matrix.trace (T * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) := by
      have h1 : S * (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ) =
          (S * U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) * Uᴴ := by
        simp [Matrix.mul_assoc]
      rw [h1, Matrix.trace_mul_comm]
      congr 1; simp [T, Matrix.mul_assoc]
    rw [hcyc]
    simp [Matrix.trace, Matrix.diag, Matrix.mul_diagonal]
  have hR : Matrix.trace (X ^ (2 * b)) = ∑ i : α, ((ev i ^ (2 * b) : ℝ) : ℂ) := by
    rw [hX_pow]
    have hcyc : Matrix.trace (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ)) * Uᴴ) =
        Matrix.trace (Matrix.diagonal (fun i => ((ev i) ^ (2 * b) : ℂ))) := by
      rw [Matrix.trace_mul_comm, ← Matrix.mul_assoc, hU_left, Matrix.one_mul]
    rw [hcyc]
    simp [Matrix.trace, Matrix.diag]
  rw [hL, hR]
  simp only [Complex.re_sum, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, mul_zero,
    sub_zero, Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  have hev_nn : 0 ≤ ev i ^ (2 * b) := by rw [pow_mul]; exact pow_nonneg (sq_nonneg _) b
  have hTii : (T i i).re ≤ v :=
    (Complex.re_le_norm (T i i)).trans ((norm_entry_le_l2_opNorm T i i).trans hT_norm)
  exact mul_le_mul_of_nonneg_right hTii hev_nn

/-- For Hermitian `X`, `‖X‖^(2a) ≤ Re Tr(X^(2a))`. -/
lemma l2_opNorm_pow_even_le_trace_re {α : Type*} [Fintype α] [DecidableEq α]
    {X : Matrix α α ℂ} (hX : X.IsHermitian) (a : ℕ) (ha : 1 ≤ a) :
    ‖X‖ ^ (2 * a) ≤ (Matrix.trace (X ^ (2 * a))).re := by
  let U : Matrix α α ℂ := hX.eigenvectorUnitary
  let ev : α → ℝ := hX.eigenvalues
  have hU_left : Uᴴ * U = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hX.eigenvectorUnitary.2
  have hU_right : U * Uᴴ = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hX.eigenvectorUnitary.2
  have hX_spec : X = U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose, Function.comp_def] using
      hX.spectral_theorem
  have hX_pow : ∀ k : ℕ, X ^ k = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ := by
    intro k
    induction k with
    | zero =>
      simp only [pow_zero]
      rw [Matrix.diagonal_one, Matrix.mul_one, hU_right]
    | succ k ih =>
      rw [pow_succ, ih, hX_spec]
      calc U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * Uᴴ *
            (U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ)
          = U * Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) * (Uᴴ * U) *
              Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by simp [Matrix.mul_assoc]
        _ = U * (Matrix.diagonal (fun i => ((ev i) ^ k : ℂ)) *
              Matrix.diagonal (fun i => (ev i : ℂ))) * Uᴴ := by
              rw [hU_left, Matrix.mul_one]; simp [Matrix.mul_assoc]
        _ = U * Matrix.diagonal (fun i => ((ev i) ^ (k + 1) : ℂ)) * Uᴴ := by
              rw [Matrix.diagonal_mul_diagonal]
              simp only [← pow_succ]
  have htr : (Matrix.trace (X ^ (2 * a))).re = ∑ i : α, ev i ^ (2 * a) := by
    rw [hX_pow (2 * a)]
    have hcyc : Matrix.trace (U * Matrix.diagonal (fun i => ((ev i) ^ (2 * a) : ℂ)) * Uᴴ) =
        Matrix.trace (Matrix.diagonal (fun i => ((ev i) ^ (2 * a) : ℂ))) := by
      rw [Matrix.trace_mul_comm, ← Matrix.mul_assoc, hU_left, Matrix.one_mul]
    rw [hcyc]
    simp [Matrix.trace, Matrix.diag, ← Complex.ofReal_pow]
  rw [htr]
  have hnorm_le : ‖X‖ ≤ ((∑ i : α, ev i ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ)) := by
    have hsum_nn : 0 ≤ ∑ i : α, ev i ^ (2 * a) :=
      Finset.sum_nonneg fun i _ => by rw [pow_mul]; exact pow_nonneg (sq_nonneg _) a
    have hdiag_le : ‖Matrix.diagonal (fun i : α => (ev i : ℂ))‖ ≤
        ((∑ i : α, ev i ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ)) := by
      rw [l2_opNorm_le_iff (Real.rpow_nonneg hsum_nn _)]
      intro x
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun i _ => ?_
      simp only [Matrix.mulVec_diagonal, norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow,
        sq_abs]
      refine mul_le_mul_of_nonneg_right ?_ (sq_nonneg _)
      have hle_sum : ev i ^ (2 * a) ≤ ∑ j : α, ev j ^ (2 * a) :=
        Finset.single_le_sum (f := fun j => ev j ^ (2 * a))
          (fun j _ => by rw [pow_mul]; exact pow_nonneg (sq_nonneg _) a) (Finset.mem_univ i)
      have ha_pos : (0 : ℝ) < 2 * a := by positivity
      have hpow_le : (ev i ^ 2) ^ a ≤ ((((∑ j : α, ev j ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ))) ^ 2) ^ a := by
        calc (ev i ^ 2) ^ a = ev i ^ (2 * a) := by rw [← pow_mul]
          _ ≤ ∑ j : α, ev j ^ (2 * a) := hle_sum
          _ = (((∑ j : α, ev j ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ))) ^ (2 * a) := by
              rw [← Real.rpow_natCast, ← Real.rpow_mul hsum_nn]
              have : (1 / (2 * a : ℝ)) * ((2 * a : ℕ) : ℝ) = 1 := by
                push_cast; field_simp
              rw [this, Real.rpow_one]
          _ = ((((∑ j : α, ev j ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ))) ^ 2) ^ a := by rw [pow_mul]
      exact le_of_pow_le_pow_left₀ (Nat.pos_iff_ne_zero.mp ha) (sq_nonneg _) hpow_le
    have hX_norm : ‖X‖ = ‖Matrix.diagonal (fun i : α => (ev i : ℂ))‖ := by
      rw [hX_spec, ← Matrix.star_eq_conjTranspose,
        l2_opNorm_mul_unitary_right _ (Unitary.star_mem hX.eigenvectorUnitary.2),
        l2_opNorm_mul_unitary_left hX.eigenvectorUnitary.2]
    rw [hX_norm]; exact hdiag_le
  have hsum_nn : 0 ≤ ∑ i : α, ev i ^ (2 * a) :=
    Finset.sum_nonneg fun i _ => by rw [pow_mul]; exact pow_nonneg (sq_nonneg _) a
  calc ‖X‖ ^ (2 * a)
      ≤ (((∑ i : α, ev i ^ (2 * a)) : ℝ) ^ (1 / (2 * a : ℝ))) ^ (2 * a) :=
        pow_le_pow_left₀ (norm_nonneg _) hnorm_le _
    _ = ∑ i : α, ev i ^ (2 * a) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul hsum_nn]
        have : (1 / (2 * a : ℝ)) * ((2 * a : ℕ) : ℝ) = 1 := by
          have : (a : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
          push_cast; field_simp
        rw [this, Real.rpow_one]

/-- Elementary Young inequality: `m * t ≤ t^m + (m - 1)` for `t ≥ 0`, `m ≥ 1`. -/
lemma nat_mul_le_pow_add_sub {t : ℝ} (ht : 0 ≤ t) :
    ∀ m : ℕ, 1 ≤ m → (m : ℝ) * t ≤ t ^ m + ((m - 1 : ℕ) : ℝ) := by
  intro m hm
  induction m with
  | zero => omega
  | succ m ih =>
    cases m with
    | zero => simp
    | succ m' =>
      have hm' : 1 ≤ m' + 1 := by omega
      have hih := ih hm'
      have hprod : 0 ≤ (t - 1) * (t ^ (m' + 1) - 1) := by
        rcases le_total t 1 with hle | hle
        · exact mul_nonneg_of_nonpos_of_nonpos (by linarith)
            (sub_nonpos.mpr (pow_le_one₀ ht hle))
        · exact mul_nonneg (by linarith) (sub_nonneg.mpr (one_le_pow₀ hle))
      have hexp : t ^ (m' + 2) = t * t ^ (m' + 1) := by ring
      have hcast1 : ((m' + 1 + 1 : ℕ) : ℝ) = ((m' + 1 : ℕ) : ℝ) + 1 := by push_cast; ring
      have hcast2 : ((m' + 1 + 1 - 1 : ℕ) : ℝ) = ((m' + 1 - 1 : ℕ) : ℝ) + 1 := by
        have : m' + 1 + 1 - 1 = (m' + 1 - 1) + 1 := by omega
        rw [this]; push_cast; ring
      rw [hcast1, hcast2]
      nlinarith

/-- For a Hermitian matrix `M`, there is a unit vector `u` and sign `s ∈ {-1, 1}` attaining `‖M‖`. -/
lemma exists_unit_vec_sign_attaining_l2_opNorm {α : Type*} [Fintype α] [DecidableEq α]
    [Nonempty α] {M : Matrix α α ℂ} (hM : M.IsHermitian) :
    ∃ (u : α → ℂ) (s : ℝ), (s = 1 ∨ s = -1) ∧
      (∑ i : α, ‖u i‖ ^ 2 = 1) ∧
      ‖M‖ = s * (star u ⬝ᵥ (M *ᵥ u)).re := by
  let U : Matrix α α ℂ := hM.eigenvectorUnitary
  let ev : α → ℝ := hM.eigenvalues
  have hU_left : Uᴴ * U = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hM.eigenvectorUnitary.2
  have hU_right : U * Uᴴ = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hM.eigenvectorUnitary.2
  have hM_spec : M = U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose, Function.comp_def] using
      hM.spectral_theorem
  obtain ⟨i0, _, hi0⟩ := Finset.exists_max_image Finset.univ (fun i : α => |ev i|) Finset.univ_nonempty
  have hnorm_eq : ‖M‖ = |ev i0| := by
    have hM_diag : ‖M‖ = ‖Matrix.diagonal (fun i : α => (ev i : ℂ))‖ := by
      rw [hM_spec, ← Matrix.star_eq_conjTranspose,
        l2_opNorm_mul_unitary_right _ (Unitary.star_mem hM.eigenvectorUnitary.2),
        l2_opNorm_mul_unitary_left hM.eigenvectorUnitary.2]
    rw [hM_diag]
    apply le_antisymm
    · rw [l2_opNorm_le_iff (abs_nonneg _)]
      intro x
      rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun i _ => ?_
      simp only [Matrix.mulVec_diagonal, norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow]
      exact mul_le_mul_of_nonneg_right
        (pow_le_pow_left₀ (abs_nonneg _) (hi0 i (Finset.mem_univ i)) 2) (sq_nonneg _)
    · simpa [Complex.norm_real, Real.norm_eq_abs] using
        norm_entry_le_l2_opNorm (Matrix.diagonal (fun i : α => (ev i : ℂ))) i0 i0
  let u : α → ℂ := fun j => U j i0
  have hu_norm : ∑ j : α, ‖u j‖ ^ 2 = 1 := by
    apply Complex.ofReal_injective
    rw [sum_norm_sq_eq_star_dotProduct u]
    have hdiag := congrFun (congrFun hU_left i0) i0
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at hdiag
    simpa [dotProduct, u] using hdiag
  have hquad : star u ⬝ᵥ (M *ᵥ u) = (ev i0 : ℂ) := by
    have hMu : M *ᵥ u = (ev i0 : ℂ) • u := by
      ext j
      have h1 : M * U = U * Matrix.diagonal (fun i => (ev i : ℂ)) := by
        rw [hM_spec, Matrix.mul_assoc, hU_left, Matrix.mul_one]
      have h2 := congrFun (congrFun h1 j) i0
      rw [Matrix.mul_diagonal] at h2
      simpa [Matrix.mulVec, dotProduct, Matrix.mul_apply, u, mul_comm] using h2
    rw [hMu, dotProduct_smul, smul_eq_mul, ← sum_norm_sq_eq_star_dotProduct u, hu_norm,
      Complex.ofReal_one, mul_one]
  refine ⟨u, if 0 ≤ ev i0 then 1 else -1, ?_, hu_norm, ?_⟩
  · split_ifs <;> simp
  · rw [hnorm_eq, hquad, Complex.ofReal_re]
    split_ifs with h
    · rw [abs_of_nonneg h, one_mul]
    · rw [abs_of_neg (not_le.mp h)]; ring

lemma re_quad_le_l2_opNorm {α : Type*} [Fintype α] [DecidableEq α]
    (A : Matrix α α ℂ) {u : α → ℂ} (hu : ∑ i : α, ‖u i‖ ^ 2 = 1) :
    |(star u ⬝ᵥ (A *ᵥ u)).re| ≤ ‖A‖ := by
  have h1 : |(star u ⬝ᵥ (A *ᵥ u)).re| ≤ ‖star u ⬝ᵥ (A *ᵥ u)‖ := Complex.abs_re_le_norm _
  refine h1.trans ?_
  have hcs : ‖star u ⬝ᵥ (A *ᵥ u)‖ ^ 2 ≤ (∑ i : α, ‖u i‖ ^ 2) * (∑ i : α, ‖(A *ᵥ u) i‖ ^ 2) := by
    have htri : ‖star u ⬝ᵥ (A *ᵥ u)‖ ≤ ∑ i : α, ‖u i‖ * ‖(A *ᵥ u) i‖ := by
      calc ‖∑ i : α, star (u i) * (A *ᵥ u) i‖
          ≤ ∑ i : α, ‖star (u i) * (A *ᵥ u) i‖ := norm_sum_le _ _
        _ = ∑ i : α, ‖u i‖ * ‖(A *ᵥ u) i‖ := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [norm_mul, Complex.star_def, Complex.norm_conj]
    calc ‖star u ⬝ᵥ (A *ᵥ u)‖ ^ 2
        ≤ (∑ i : α, ‖u i‖ * ‖(A *ᵥ u) i‖) ^ 2 := pow_le_pow_left₀ (norm_nonneg _) htri 2
      _ ≤ (∑ i : α, ‖u i‖ ^ 2) * (∑ i : α, ‖(A *ᵥ u) i‖ ^ 2) :=
          Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => ‖u i‖) (fun i => ‖(A *ᵥ u) i‖)
  have hop : ∑ i : α, ‖(A *ᵥ u) i‖ ^ 2 ≤ ‖A‖ ^ 2 * ∑ i : α, ‖u i‖ ^ 2 :=
    (l2_opNorm_le_iff (norm_nonneg A)).mp le_rfl u
  rw [hu, one_mul] at hcs
  rw [hu, mul_one] at hop
  exact le_of_sq_le_sq (hcs.trans hop) (norm_nonneg A)

/-- Moment bound for Gaussian matrix series `X(g) = ∑ i, g_i L_i` (Hermitian `L_i`). -/
lemma gaussian_matrix_moment_bound {α : Type*} [Fintype α] [DecidableEq α]
    {q : ℕ} (L : Fin q → Matrix α α ℂ) (hL : ∀ i, (L i).IsHermitian)
    {v : ℝ} (hv : 0 ≤ v) (hvar : ‖∑ i : Fin q, L i * L i‖ ≤ v) :
    ∀ a : ℕ,
      (∫ g : Fin q → ℝ,
        (Matrix.trace ((∑ i : Fin q, (g i : ℂ) • L i) ^ (2 * a))).re ∂(stdGaussianPi q)) ≤
        (Fintype.card α : ℝ) * (((2 * a : ℝ) - 1) * v) ^ a ∨ a = 0 := by
  -- Stronger clean version for all `a : ℕ` with `(2 * a - 1)` replaced by `max 1 (2 * a - 1)` or `a ≥ 1`.
  -- Let's prove directly for `a` via `hbound` below!
  intro a
  by_cases ha0 : a = 0
  · exact Or.inr ha0
  · left
    -- Prove for all b : ℕ that E[Re Tr(X^(2*b))] ≤ card α * ((2*b) * v)^b is not tight enough?
    -- Wait: let's prove E[Re Tr(X^(2*b))] ≤ card α * ((2*b - 1 : ℕ) * v)^b for b ≥ 1, and card α for b = 0!
    have haux : ∀ b : ℕ,
        (∫ g : Fin q → ℝ,
          (Matrix.trace ((∑ i : Fin q, (g i : ℂ) • L i) ^ (2 * b))).re ∂(stdGaussianPi q)) ≤
          (Fintype.card α : ℝ) * (∏ k : Fin b, ((2 * k.val + 1 : ℝ) * v)) := by
      intro b
      induction b with
      | zero =>
        simp only [mul_zero, pow_zero, Matrix.trace_one, Complex.natCast_re, Finset.univ_eq_empty,
          Finset.prod_empty, mul_one, MeasureTheory.integral_const,
          MeasureTheory.probReal_univ, one_smul, le_refl]
      | succ b ih =>
        let X : (Fin q → ℝ) → Matrix α α ℂ := fun g => ∑ i : Fin q, (g i : ℂ) • L i
        have hX_herm : ∀ g, (X g).IsHermitian := by
          intro g
          dsimp only [X]
          rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, (hL i).eq]
        -- Helper to expand (X g)^m as sum over seq : Fin m → Fin q
        have hpow_expand : ∀ (m : ℕ) (g : Fin q → ℝ),
            (X g) ^ m = ∑ seq : Fin m → Fin q,
              ((∏ r : Fin m, g (seq r) : ℝ) : ℂ) • (List.ofFn fun r : Fin m => L (seq r)).prod := by
          intro m g
          induction m with
          | zero => simp
          | succ m ihm =>
            rw [pow_succ', ihm, Finset.mul_sum]
            have hX_def : X g = ∑ i : Fin q, (g i : ℂ) • L i := rfl
            simp_rw [hX_def, Finset.sum_mul, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
            rw [Finset.sum_comm]
            let e : (Fin q × (Fin m → Fin q)) ≃ (Fin (m + 1) → Fin q) :=
              { toFun := fun p => Fin.cons p.1 p.2
                invFun := fun s => (s 0, fun r => s r.succ)
                left_inv := fun p => by ext <;> simp
                right_inv := fun s => by ext r; refine Fin.cases (by simp) (fun j => by simp) r }
            rw [← e.sum_comp, Fintype.sum_prod_type]
            refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun rest _ => ?_
            simp only [e, Equiv.coe_fn_mk, Fin.prod_univ_succ, Fin.cons_zero, Fin.cons_succ,
              List.ofFn_succ, List.prod_cons, Complex.ofReal_mul]
        -- Integrability of Re Tr(A * X(g)^m) for any matrix A
        have hint_tr_mul : ∀ (m : ℕ) (A : Matrix α α ℂ),
            Integrable (fun g : Fin q → ℝ => (Matrix.trace (A * (X g) ^ m)).re) (stdGaussianPi q) := by
          intro m A
          have heq : (fun g : Fin q → ℝ => (Matrix.trace (A * (X g) ^ m)).re) =
              fun g => ∑ seq : Fin m → Fin q,
                (∏ r : Fin m, g (seq r)) *
                  (Matrix.trace (A * (List.ofFn fun r : Fin m => L (seq r)).prod)).re := by
            funext g
            rw [hpow_expand m g, Finset.mul_sum, Matrix.trace_sum, Complex.re_sum]
            refine Finset.sum_congr rfl fun seq _ => ?_
            rw [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul, Complex.mul_re,
              Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
          rw [heq]
          exact MeasureTheory.integrable_finset_sum _ fun seq _ =>
            (integrable_prod_seq_stdGaussianPi seq).mul_const _
        -- Key Wick identity: E[Re Tr(X^(2b+2))] = ∑ p : Fin (2b+1), ∑ i, E[Re Tr(L_i X^p L_i X^(2b-p))]
        have hwick_mat :
            (∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * (b + 1)))).re ∂(stdGaussianPi q)) =
            ∑ p : Fin (2 * b + 1), ∑ i : Fin q,
              ∫ g : Fin q → ℝ,
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re ∂(stdGaussianPi q) := by
          have h2 : 2 * (b + 1) = 2 * b + 2 := by ring
          rw [h2]
          have hLHS_exp :
              (fun g : Fin q → ℝ => (Matrix.trace ((X g) ^ (2 * b + 2))).re) =
              fun g => ∑ seq : Fin (2 * b + 2) → Fin q,
                (∏ r : Fin (2 * b + 2), g (seq r)) *
                  (Matrix.trace ((List.ofFn fun r : Fin (2 * b + 2) => L (seq r)).prod)).re := by
            funext g
            rw [hpow_expand (2 * b + 2) g, Matrix.trace_sum, Complex.re_sum]
            refine Finset.sum_congr rfl fun seq _ => ?_
            rw [Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
              Complex.ofReal_im, zero_mul, sub_zero]
          rw [hLHS_exp, MeasureTheory.integral_finset_sum _ (fun seq _ =>
            (integrable_prod_seq_stdGaussianPi seq).mul_const _)]
          simp_rw [MeasureTheory.integral_mul_const, gaussian_wick_step, Finset.sum_mul]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun p _ => ?_
          -- Split `seq` into `i = seq 0`, check `seq p.succ = i`, and remaining `rest : Fin (2 * b) → Fin q`
          have hterm_eq :
              (∑ seq : Fin (2 * b + 2) → Fin q,
                (if seq p.succ = seq 0 then
                  ∫ g : Fin q → ℝ, (∏ r : Fin (2 * b), g (seq (p.succAbove r).succ)) ∂(stdGaussianPi q)
                else 0) *
                (Matrix.trace ((List.ofFn fun r : Fin (2 * b + 2) => L (seq r)).prod)).re) =
              ∑ i : Fin q, ∑ r1 : Fin p.val → Fin q, ∑ r2 : Fin (2 * b - p.val) → Fin q,
                (∫ g : Fin q → ℝ,
                  ((∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) ∂(stdGaussianPi q)) *
                (Matrix.trace (L i * (List.ofFn fun j : Fin p.val => L (r1 j)).prod *
                  L i * (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)).prod)).re := by
            -- First reindex seq with `seq p.succ = seq 0` by `(i, rest : Fin (2 * b) → Fin q)`
            have hfilter :
                (∑ seq : Fin (2 * b + 2) → Fin q,
                  (if seq p.succ = seq 0 then
                    ∫ g : Fin q → ℝ, (∏ r : Fin (2 * b), g (seq (p.succAbove r).succ)) ∂(stdGaussianPi q)
                  else 0) *
                  (Matrix.trace ((List.ofFn fun r : Fin (2 * b + 2) => L (seq r)).prod)).re) =
                ∑ seq ∈ Finset.univ.filter (fun seq : Fin (2 * b + 2) → Fin q => seq p.succ = seq 0),
                  (∫ g : Fin q → ℝ, (∏ r : Fin (2 * b), g (seq (p.succAbove r).succ)) ∂(stdGaussianPi q)) *
                  (Matrix.trace ((List.ofFn fun r : Fin (2 * b + 2) => L (seq r)).prod)).re := by
              simp only [ite_mul, zero_mul]
              rw [← Finset.sum_filter]
            rw [hfilter]
            -- Bijection between `{seq | seq p.succ = seq 0}` and `Fin q × (Fin p.val → Fin q) × (Fin (2 * b - p.val) → Fin q)`
            have hp_le : p.val ≤ 2 * b := Nat.lt_succ_iff.mp p.isLt
            let mkSeq : Fin q × (Fin p.val → Fin q) × (Fin (2 * b - p.val) → Fin q) →
                (Fin (2 * b + 2) → Fin q) := fun ⟨i, r1, r2⟩ idx =>
              if h0 : idx.val = 0 then i
              else if h1 : idx.val ≤ p.val then r1 ⟨idx.val - 1, by omega⟩
              else if h2 : idx.val = p.val + 1 then i
              else r2 ⟨idx.val - p.val - 2, by have := idx.isLt; omega⟩
            have hsum_prod :
                (∑ i : Fin q, ∑ r1 : Fin p.val → Fin q, ∑ r2 : Fin (2 * b - p.val) → Fin q,
                  (∫ g : Fin q → ℝ,
                    ((∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) ∂(stdGaussianPi q)) *
                  (Matrix.trace (L i * (List.ofFn fun j : Fin p.val => L (r1 j)).prod *
                    L i * (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)).prod)).re) =
                ∑ t : Fin q × (Fin p.val → Fin q) × (Fin (2 * b - p.val) → Fin q),
                  (∫ g : Fin q → ℝ,
                    ((∏ j : Fin p.val, g (t.2.1 j)) * (∏ j : Fin (2 * b - p.val), g (t.2.2 j))) ∂(stdGaussianPi q)) *
                  (Matrix.trace (L t.1 * (List.ofFn fun j : Fin p.val => L (t.2.1 j)).prod *
                    L t.1 * (List.ofFn fun j : Fin (2 * b - p.val) => L (t.2.2 j)).prod)).re := by
              rw [Fintype.sum_prod_type]
              refine Finset.sum_congr rfl fun i _ => ?_
              rw [Fintype.sum_prod_type]
            rw [hsum_prod]
            symm
            refine Finset.sum_bij (fun t _ => mkSeq t) ?_ ?_ ?_ ?_
            · intro ⟨i, r1, r2⟩ _
              refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
              simp [mkSeq]
            · intro ⟨i1, r11, r12⟩ _ ⟨i2, r21, r22⟩ _ heq
              have hi : i1 = i2 := by
                have := congrFun heq 0; simpa [mkSeq] using this
              have hr1 : r11 = r21 := by
                funext j
                have := congrFun heq ⟨j.val + 1, by omega⟩
                simp only [mkSeq, Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte,
                  Nat.add_sub_cancel] at this
                rw [dif_pos (Nat.succ_le_of_lt j.isLt), dif_pos (Nat.succ_le_of_lt j.isLt)] at this
                exact this
              have hr2 : r12 = r22 := by
                funext j
                have hlt : j.val + p.val + 2 < 2 * b + 2 := by have := j.isLt; omega
                have := congrFun heq ⟨j.val + p.val + 2, hlt⟩
                have h1' : ¬ j.val + p.val + 2 = 0 := by omega
                have h2' : ¬ j.val + p.val + 2 ≤ p.val := by omega
                have h3' : ¬ j.val + p.val + 2 = p.val + 1 := by omega
                simp only [mkSeq, h1', h2', h3', ↓reduceDIte] at this
                have hsub : j.val + p.val + 2 - p.val - 2 = j.val := by omega
                simpa [hsub] using this
              subst hi hr1 hr2; rfl
            · intro seq hseq
              have hp_eq : seq p.succ = seq 0 := (Finset.mem_filter.mp hseq).2
              let i := seq 0
              let r1 : Fin p.val → Fin q := fun j => seq ⟨j.val + 1, by omega⟩
              let r2 : Fin (2 * b - p.val) → Fin q := fun j => seq ⟨j.val + p.val + 2, by have := j.isLt; omega⟩
              refine ⟨(i, r1, r2), Finset.mem_univ _, ?_⟩
              funext idx
              simp only [mkSeq]
              split_ifs with h0 h1 h2
              · exact congrArg seq (Fin.ext (by simp [h0]))
              · exact congrArg seq (Fin.ext (by dsimp [r1]; omega))
              · have hidx : idx = p.succ := Fin.ext (by simpa using h2)
                rw [hidx, hp_eq]
              · exact congrArg seq (Fin.ext (by dsimp [r2]; omega))
            · intro ⟨i, r1, r2⟩ _
              congr 1
              · congr 1; funext g
                -- Show product of g over Fin (2*b) equals product over r1 * product over r2
                let eSplit : Fin p.val ⊕ Fin (2 * b - p.val) ≃ Fin (2 * b) :=
                  (finSumFinEquiv).trans (finCongr (by omega))
                rw [← eSplit.prod_comp, Fintype.prod_sum_type]
                congr 1
                · refine Finset.prod_congr rfl fun j _ => ?_
                  have hlt : j.val < p.val := j.isLt
                  have hcast : (eSplit (Sum.inl j)).val = j.val := by simp [eSplit]
                  have hsa : (p.succAbove (eSplit (Sum.inl j))).val = j.val := by
                    rw [Fin.succAbove_of_castSucc_lt]
                    · simpa using hcast
                    · exact Fin.lt_def.mpr (by simpa [hcast] using hlt)
                  have hval : (p.succAbove (eSplit (Sum.inl j))).succ.val = j.val + 1 := by
                    simp [hsa]
                  congr 1
                  simp only [mkSeq, hval, Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte,
                    Nat.add_sub_cancel]
                  rw [dif_pos (Nat.succ_le_of_lt hlt)]
                · refine Finset.prod_congr rfl fun j _ => ?_
                  have hcast : (eSplit (Sum.inr j)).val = p.val + j.val := by simp [eSplit]
                  have hsa : (p.succAbove (eSplit (Sum.inr j))).val = p.val + j.val + 1 := by
                    rw [Fin.succAbove_of_le_castSucc]
                    · simp [hcast]
                    · exact Fin.le_def.mpr (by simp [hcast])
                  have hval : (p.succAbove (eSplit (Sum.inr j))).succ.val = p.val + j.val + 2 := by
                    simp [hsa]
                  congr 1
                  have h1' : ¬ p.val + j.val + 2 = 0 := by omega
                  have h2' : ¬ p.val + j.val + 2 ≤ p.val := by omega
                  have h3' : ¬ p.val + j.val + 2 = p.val + 1 := by omega
                  simp only [mkSeq, hval, h1', h2', h3', ↓reduceDIte]
                  congr 1; ext; dsimp; omega
              · -- Show list product of L (mkSeq ...) equals L i * prod r1 * L i * prod r2
                congr 2
                have hlist : (List.ofFn fun idx : Fin (2 * b + 2) => L (mkSeq (i, r1, r2) idx)) =
                    [L i] ++ (List.ofFn fun j : Fin p.val => L (r1 j)) ++
                    [L i] ++ (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)) := by
                  apply List.ext_getElem
                  · simp; omega
                  · intro idx h1 h2
                    simp only [List.getElem_ofFn, List.append_assoc, List.singleton_append]
                    cases idx with
                    | zero => simp [mkSeq]
                    | succ idx' =>
                      simp only [List.cons_append, List.getElem_cons_succ]
                      by_cases hlt : idx' < p.val
                      · rw [List.getElem_append_left (by simp [hlt])]
                        simp only [List.getElem_ofFn, mkSeq, Nat.add_eq_zero_iff, one_ne_zero,
                          and_false, ↓reduceDIte, Nat.add_sub_cancel]
                        rw [dif_pos (Nat.succ_le_of_lt hlt)]
                      · rw [List.getElem_append_right (by simp; omega)]
                        simp only [List.length_ofFn]
                        by_cases heqp : idx' = p.val
                        · subst heqp
                          simp only [Nat.sub_self, List.getElem_cons_zero, mkSeq,
                            Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte]
                          rw [dif_neg (by omega)]
                        · have hidx_lt : idx' + 1 < 2 * b + 2 := by simpa using h1
                          have hidx_eq :
                              (L i :: List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j))[idx' - p.val]'(by simp; omega) =
                              (L i :: List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j))[(idx' - p.val - 1) + 1]'(by simp; omega) := by
                            congr 1; omega
                          rw [hidx_eq, List.getElem_cons_succ, List.getElem_ofFn]
                          simp only [mkSeq]
                          have h1' : ¬ idx' + 1 = 0 := by omega
                          have h2' : ¬ idx' + 1 ≤ p.val := by omega
                          have h3' : ¬ idx' + 1 = p.val + 1 := by omega
                          rw [dif_neg h1', dif_neg h2', dif_neg h3']
                          congr 2; ext; dsimp; omega
                rw [hlist]
                simp [Matrix.mul_assoc]
          rw [hterm_eq]
          refine Finset.sum_congr rfl fun i _ => ?_
          -- Fold back the double sum over r1, r2 into E[Re Tr(L i * X^p * L i * X^(2b - p))]
          have hRHS_exp :
              (fun g : Fin q → ℝ =>
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re) =
              fun g => ∑ r1 : Fin p.val → Fin q, ∑ r2 : Fin (2 * b - p.val) → Fin q,
                ((∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) *
                (Matrix.trace (L i * (List.ofFn fun j : Fin p.val => L (r1 j)).prod *
                  L i * (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)).prod)).re := by
            funext g
            rw [hpow_expand p.val g, hpow_expand (2 * b - p.val) g]
            simp only [Finset.mul_sum, Finset.sum_mul, Matrix.trace_sum, Complex.re_sum]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun r1 _ => Finset.sum_congr rfl fun r2 _ => ?_
            simp only [Matrix.mul_smul, Matrix.smul_mul, smul_smul, Matrix.trace_smul, smul_eq_mul,
              ← Complex.ofReal_mul, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
              zero_mul, sub_zero]
            rw [mul_comm (∏ r, g (r2 r))]
          have hint_pair : ∀ (r1 : Fin p.val → Fin q) (r2 : Fin (2 * b - p.val) → Fin q),
              Integrable (fun g : Fin q → ℝ =>
                (∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j)))
                (stdGaussianPi q) := by
            intro r1 r2
            let eSplit : Fin p.val ⊕ Fin (2 * b - p.val) ≃ Fin (p.val + (2 * b - p.val)) :=
              finSumFinEquiv
            let comb : Fin (p.val + (2 * b - p.val)) → Fin q :=
              fun k => Sum.elim r1 r2 (eSplit.symm k)
            have heq_prod : (fun g : Fin q → ℝ =>
                (∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) =
                fun g => ∏ k : Fin (p.val + (2 * b - p.val)), g (comb k) := by
              funext g
              rw [← eSplit.prod_comp, Fintype.prod_sum_type]
              simp [comb]
            rw [heq_prod]
            exact integrable_prod_seq_stdGaussianPi comb
          rw [hRHS_exp, MeasureTheory.integral_finset_sum _ (fun r1 _ =>
            MeasureTheory.integrable_finset_sum _ fun r2 _ => (hint_pair r1 r2).mul_const _)]
          refine Finset.sum_congr rfl fun r1 _ => ?_
          rw [MeasureTheory.integral_finset_sum _ (fun r2 _ => (hint_pair r1 r2).mul_const _)]
          refine Finset.sum_congr rfl fun r2 _ => ?_
          rw [MeasureTheory.integral_mul_const]
        -- Now bound each term via `trace_hermitian_reorder_le` and `trace_hermitian_mul_even_pow_le`
        rw [hwick_mat]
        have hstep_p : ∀ p : Fin (2 * b + 1),
            (∑ i : Fin q,
              ∫ g : Fin q → ℝ,
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re ∂(stdGaussianPi q)) ≤
            v * ∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
          intro p
          have h1 : ∀ i : Fin q,
              (∫ g : Fin q → ℝ,
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re ∂(stdGaussianPi q)) ≤
              ∫ g : Fin q → ℝ, (Matrix.trace (L i * L i * (X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
            intro i
            have hintL : Integrable (fun g : Fin q → ℝ =>
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re) (stdGaussianPi q) := by
              have hpair : ∀ (r1 : Fin p.val → Fin q) (r2 : Fin (2 * b - p.val) → Fin q),
                  Integrable (fun g : Fin q → ℝ =>
                    ((∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) *
                    (Matrix.trace (L i * (List.ofFn fun j : Fin p.val => L (r1 j)).prod *
                      L i * (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)).prod)).re) (stdGaussianPi q) := by
                intro r1 r2
                let eSplit : Fin p.val ⊕ Fin (2 * b - p.val) ≃ Fin (p.val + (2 * b - p.val)) :=
                  finSumFinEquiv
                let comb : Fin (p.val + (2 * b - p.val)) → Fin q :=
                  fun k => Sum.elim r1 r2 (eSplit.symm k)
                have heq_p : (fun g : Fin q → ℝ =>
                    (∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) =
                    fun g => ∏ k : Fin (p.val + (2 * b - p.val)), g (comb k) := by
                  funext g; rw [← eSplit.prod_comp, Fintype.prod_sum_type]; simp [comb]
                exact ((heq_p ▸ integrable_prod_seq_stdGaussianPi comb)).mul_const _
              have heq_f : (fun g : Fin q → ℝ =>
                  (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re) =
                  fun g => ∑ r1 : Fin p.val → Fin q, ∑ r2 : Fin (2 * b - p.val) → Fin q,
                    ((∏ j : Fin p.val, g (r1 j)) * (∏ j : Fin (2 * b - p.val), g (r2 j))) *
                    (Matrix.trace (L i * (List.ofFn fun j : Fin p.val => L (r1 j)).prod *
                      L i * (List.ofFn fun j : Fin (2 * b - p.val) => L (r2 j)).prod)).re := by
                funext g
                rw [hpow_expand p.val g, hpow_expand (2 * b - p.val) g]
                simp only [Finset.mul_sum, Finset.sum_mul, Matrix.trace_sum, Complex.re_sum]
                rw [Finset.sum_comm]
                refine Finset.sum_congr rfl fun r1 _ => Finset.sum_congr rfl fun r2 _ => ?_
                simp only [Matrix.mul_smul, Matrix.smul_mul, smul_smul, Matrix.trace_smul,
                  smul_eq_mul, ← Complex.ofReal_mul, Complex.mul_re, Complex.ofReal_re,
                  Complex.ofReal_im, zero_mul, sub_zero]
                rw [mul_comm (∏ r, g (r2 r))]
              rw [heq_f]
              exact MeasureTheory.integrable_finset_sum _ fun r1 _ =>
                MeasureTheory.integrable_finset_sum _ fun r2 _ => hpair r1 r2
            exact MeasureTheory.integral_mono hintL (hint_tr_mul (2 * b) (L i * L i))
              (fun g => trace_hermitian_reorder_le (hL i) (hX_herm g) (Nat.lt_succ_iff.mp p.isLt))
          calc (∑ i : Fin q,
                ∫ g : Fin q → ℝ,
                  (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re ∂(stdGaussianPi q))
              ≤ ∑ i : Fin q,
                ∫ g : Fin q → ℝ, (Matrix.trace (L i * L i * (X g) ^ (2 * b))).re ∂(stdGaussianPi q) :=
                Finset.sum_le_sum fun i _ => h1 i
            _ = ∫ g : Fin q → ℝ,
                (Matrix.trace ((∑ i : Fin q, L i * L i) * (X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
                rw [← MeasureTheory.integral_finset_sum _ (fun i _ => hint_tr_mul (2 * b) (L i * L i))]
                congr 1; funext g
                rw [Finset.sum_mul, Matrix.trace_sum, Complex.re_sum]
            _ ≤ ∫ g : Fin q → ℝ,
                v * (Matrix.trace ((X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
                refine MeasureTheory.integral_mono
                  (hint_tr_mul (2 * b) (∑ i : Fin q, L i * L i))
                  ((hint_tr_mul (2 * b) 1).congr (ae_of_all _ fun g => by simp) |>.const_mul v)
                  (fun g => trace_hermitian_mul_even_pow_le (hX_herm g) hvar b)
            _ = v * ∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
                rw [MeasureTheory.integral_const_mul]
        calc (∑ p : Fin (2 * b + 1), ∑ i : Fin q,
              ∫ g : Fin q → ℝ,
                (Matrix.trace (L i * (X g) ^ p.val * L i * (X g) ^ (2 * b - p.val))).re ∂(stdGaussianPi q))
            ≤ ∑ _p : Fin (2 * b + 1),
              (v * ∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * b))).re ∂(stdGaussianPi q)) :=
              Finset.sum_le_sum fun p _ => hstep_p p
          _ = ((2 * b + 1 : ℝ) * v) *
              ∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * b))).re ∂(stdGaussianPi q) := by
              rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
              push_cast; ring
          _ ≤ ((2 * b + 1 : ℝ) * v) *
              ((Fintype.card α : ℝ) * ∏ k : Fin b, ((2 * k.val + 1 : ℝ) * v)) :=
              mul_le_mul_of_nonneg_left ih (by positivity)
          _ = (Fintype.card α : ℝ) * ∏ k : Fin (b + 1), ((2 * k.val + 1 : ℝ) * v) := by
              rw [Fin.prod_univ_castSucc]; simp only [Fin.val_castSucc, Fin.val_last]; ring
    have ha1 : 1 ≤ a := Nat.pos_of_ne_zero ha0
    have hprod_le : (∏ k : Fin a, ((2 * k.val + 1 : ℝ) * v)) ≤ (((2 * a : ℝ) - 1) * v) ^ a := by
      have hcard : (((2 * a : ℝ) - 1) * v) ^ a = ∏ _k : Fin a, (((2 * a : ℝ) - 1) * v) := by
        rw [Finset.prod_const, Finset.card_univ, Fintype.card_fin]
      rw [hcard]
      refine Finset.prod_le_prod₀ (fun k _ => by positivity) fun k _ => ?_
      refine mul_le_mul_of_nonneg_right ?_ hv
      have hk : k.val + 1 ≤ a := k.isLt
      have hkR : (k.val : ℝ) + 1 ≤ (a : ℝ) := by exact_mod_cast hk
      linarith
    exact (haux a).trans (mul_le_mul_of_nonneg_left hprod_le (Nat.cast_nonneg _))

/-- OpenAI Lemma 3.1: Matrix Rademacher sign choice for Hermitian matrices `L_i`. -/
theorem matrix_rademacher_sign_exists {α : Type*} [Fintype α] [DecidableEq α] [Nonempty α]
    {q a : ℕ} (ha : 1 ≤ a) (L : Fin q → Matrix α α ℂ) (hL : ∀ i, (L i).IsHermitian)
    {v : ℝ} (hv : 0 ≤ v) (hvar : ‖∑ i : Fin q, L i * L i‖ ≤ v) :
    ∃ ε : Fin q → Bool,
      ‖∑ i : Fin q, (if ε i then (1 : ℂ) else -1) • L i‖ ≤
        2 * (Fintype.card α : ℝ) ^ (1 / (2 * a : ℝ)) * Real.sqrt (((2 * a : ℝ) - 1) * v) := by
  classical
  let h : ℕ := Fintype.card α
  have hh_pos : (0 : ℝ) < (h : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  -- Degenerate case v = 0: every L_i = 0
  by_cases hv0 : v = 0
  · refine ⟨fun _ => true, ?_⟩
    have hsum0 : ∑ i : Fin q, L i * L i = 0 := by
      have : ‖∑ i : Fin q, L i * L i‖ ≤ 0 := hv0 ▸ hvar
      exact norm_le_zero_iff.mp this
    have hLi0 : ∀ i : Fin q, L i = 0 := by
      intro i
      have htr : Matrix.trace (∑ j : Fin q, L j * L j) = 0 := by rw [hsum0, Matrix.trace_zero]
      have hre : ∑ j : Fin q, ∑ r : α, ∑ c : α, ‖L j r c‖ ^ 2 = 0 := by
        have htr_re : (Matrix.trace (∑ j : Fin q, L j * L j)).re =
            ∑ j : Fin q, ∑ r : α, ∑ c : α, ‖L j r c‖ ^ 2 := by
          rw [Matrix.trace_sum, Complex.re_sum]
          refine Finset.sum_congr rfl fun j _ => ?_
          simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Complex.re_sum]
          refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun c _ => ?_
          have hcr : L j c r = star (L j r c) := by
            have := congrFun (congrFun (hL j).eq c) r
            simpa [Matrix.conjTranspose_apply] using this.symm
          rw [hcr, Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_re]
        rw [← htr_re, htr, Complex.zero_re]
      ext r c
      have hle1 : ‖L i r c‖ ^ 2 ≤ ∑ c' : α, ‖L i r c'‖ ^ 2 :=
        Finset.single_le_sum (f := fun c' => ‖L i r c'‖ ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ c)
      have hle2 : ∑ c' : α, ‖L i r c'‖ ^ 2 ≤ ∑ r' : α, ∑ c' : α, ‖L i r' c'‖ ^ 2 :=
        Finset.single_le_sum (f := fun r' => ∑ c' : α, ‖L i r' c'‖ ^ 2)
          (fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _) (Finset.mem_univ r)
      have hle3 : ∑ r' : α, ∑ c' : α, ‖L i r' c'‖ ^ 2 ≤
          ∑ j : Fin q, ∑ r' : α, ∑ c' : α, ‖L j r' c'‖ ^ 2 :=
        Finset.single_le_sum (f := fun j => ∑ r' : α, ∑ c' : α, ‖L j r' c'‖ ^ 2)
          (fun _ _ => Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)
          (Finset.mem_univ i)
      have hsq0 : ‖L i r c‖ ^ 2 = 0 := le_antisymm (by linarith) (sq_nonneg _)
      exact norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)
    simp [hLi0, hv0]
  have hv_pos : 0 < v := lt_of_le_of_ne hv (Ne.symm hv0)
  let X : (Fin q → ℝ) → Matrix α α ℂ := fun g => ∑ i : Fin q, (g i : ℂ) • L i
  have hX_herm : ∀ g, (X g).IsHermitian := by
    intro g; dsimp only [X]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.conjTranspose_smul, Complex.star_def, Complex.conj_ofReal, (hL i).eq]
  -- Integrability of g ↦ ‖X g‖
  have hX_cont : Continuous X :=
    continuous_finset_sum _ fun i _ =>
      (Complex.continuous_ofReal.comp (continuous_apply i)).smul continuous_const
  have hint_norm_X : Integrable (fun g : Fin q → ℝ => ‖X g‖) (stdGaussianPi q) := by
    have hdom : Integrable (fun g : Fin q → ℝ => ∑ i : Fin q, |g i| * ‖L i‖) (stdGaussianPi q) := by
      refine MeasureTheory.integrable_finset_sum _ fun i _ => ?_
      have h1 : Integrable (fun g : Fin q → ℝ => |g i|) (stdGaussianPi q) := by
        have heq : (fun g : Fin q → ℝ => |g i|) =
            fun g : Fin q → ℝ => ∏ j : Fin q, (if j = i then |g j| else 1) := by
          funext g
          rw [Finset.prod_eq_single i]
          · simp
          · intro j _ hji; simp [hji]
          · intro hi; exact absurd (Finset.mem_univ i) hi
        rw [heq]
        unfold stdGaussianPi
        refine MeasureTheory.Integrable.fintype_prod
          (f := fun (j : Fin q) (x : ℝ) => if j = i then |x| else 1)
          (μ := fun _ : Fin q => stdGaussian) fun j => ?_
        by_cases hji : j = i
        · subst hji; simpa using integrable_abs_stdGaussian
        · simp [hji]
      exact h1.mul_const _
    refine hdom.mono' (continuous_norm.comp hX_cont).aestronglyMeasurable (ae_of_all _ fun g => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
    calc ‖∑ i : Fin q, (g i : ℂ) • L i‖
        ≤ ∑ i : Fin q, ‖(g i : ℂ) • L i‖ := norm_sum_le _ _
      _ = ∑ i : Fin q, |g i| * ‖L i‖ := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [norm_smul, Complex.norm_real, Real.norm_eq_abs]
  -- Step 1: Bound E[‖X g‖] ≤ B via elementary Young inequality + moment bound
  let B : ℝ := (h : ℝ) ^ (1 / (2 * a : ℝ)) * Real.sqrt (((2 * a : ℝ) - 1) * v)
  have h2a_sub_pos : (0 : ℝ) < (2 * a : ℝ) - 1 := by
    have : (1 : ℝ) ≤ (a : ℝ) := by exact_mod_cast ha
    linarith
  have hB_pos : 0 < B := mul_pos (Real.rpow_pos_of_pos hh_pos _) (Real.sqrt_pos.mpr (mul_pos h2a_sub_pos hv_pos))
  have hB_pow : B ^ (2 * a) = (h : ℝ) * (((2 * a : ℝ) - 1) * v) ^ a := by
    dsimp only [B]
    rw [mul_pow]
    congr 1
    · rw [← Real.rpow_natCast, ← Real.rpow_mul hh_pos.le]
      have : (1 / (2 * a : ℝ)) * ((2 * a : ℕ) : ℝ) = 1 := by
        have : (a : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
        push_cast; field_simp
      rw [this, Real.rpow_one]
    · rw [pow_mul, Real.sq_sqrt (mul_pos h2a_sub_pos hv_pos).le]
  have hint_tr : Integrable (fun g : Fin q → ℝ => (Matrix.trace ((X g) ^ (2 * a))).re) (stdGaussianPi q) := by
    have hpow_expand : ∀ (m : ℕ) (g : Fin q → ℝ),
        (X g) ^ m = ∑ seq : Fin m → Fin q,
          ((∏ r : Fin m, g (seq r) : ℝ) : ℂ) • (List.ofFn fun r : Fin m => L (seq r)).prod := by
      intro m g
      induction m with
      | zero => simp
      | succ m ihm =>
        rw [pow_succ', ihm, Finset.mul_sum]
        have hX_def : X g = ∑ i : Fin q, (g i : ℂ) • L i := rfl
        simp_rw [hX_def, Finset.sum_mul, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
        rw [Finset.sum_comm]
        let e : (Fin q × (Fin m → Fin q)) ≃ (Fin (m + 1) → Fin q) :=
          { toFun := fun p => Fin.cons p.1 p.2
            invFun := fun s => (s 0, fun r => s r.succ)
            left_inv := fun p => by ext <;> simp
            right_inv := fun s => by ext r; refine Fin.cases (by simp) (fun j => by simp) r }
        rw [← e.sum_comp, Fintype.sum_prod_type]
        refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun rest _ => ?_
        simp only [e, Equiv.coe_fn_mk, Fin.prod_univ_succ, Fin.cons_zero, Fin.cons_succ,
          List.ofFn_succ, List.prod_cons, Complex.ofReal_mul]
    have heq : (fun g : Fin q → ℝ => (Matrix.trace ((X g) ^ (2 * a))).re) =
        fun g => ∑ seq : Fin (2 * a) → Fin q,
          (∏ r : Fin (2 * a), g (seq r)) *
            (Matrix.trace ((List.ofFn fun r : Fin (2 * a) => L (seq r)).prod)).re := by
      funext g
      rw [hpow_expand (2 * a) g, Matrix.trace_sum, Complex.re_sum]
      refine Finset.sum_congr rfl fun seq _ => ?_
      rw [Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero]
    rw [heq]
    exact MeasureTheory.integrable_finset_sum _ fun seq _ =>
      (integrable_prod_seq_stdGaussianPi seq).mul_const _
  have hEX_le_B : (∫ g : Fin q → ℝ, ‖X g‖ ∂(stdGaussianPi q)) ≤ B := by
    have hpt : ∀ g : Fin q → ℝ,
        ((2 * a : ℕ) : ℝ) * (‖X g‖ / B) ≤
          (Matrix.trace ((X g) ^ (2 * a))).re / B ^ (2 * a) + ((2 * a - 1 : ℕ) : ℝ) := by
      intro g
      have hy := nat_mul_le_pow_add_sub (div_nonneg (norm_nonneg (X g)) hB_pos.le) (2 * a) (by omega)
      have hpow_le : (‖X g‖ / B) ^ (2 * a) ≤ (Matrix.trace ((X g) ^ (2 * a))).re / B ^ (2 * a) := by
        rw [div_pow]
        exact div_le_div_of_nonneg_right (l2_opNorm_pow_even_le_trace_re (hX_herm g) a ha)
          (pow_nonneg hB_pos.le _)
      linarith
    have hintL : Integrable (fun g : Fin q → ℝ => ((2 * a : ℕ) : ℝ) * (‖X g‖ / B)) (stdGaussianPi q) :=
      (hint_norm_X.div_const B).const_mul _
    have hintR : Integrable (fun g : Fin q → ℝ =>
        (Matrix.trace ((X g) ^ (2 * a))).re / B ^ (2 * a) + ((2 * a - 1 : ℕ) : ℝ)) (stdGaussianPi q) :=
      (hint_tr.div_const _).add (integrable_const _)
    have hint_ineq := MeasureTheory.integral_mono hintL hintR hpt
    rw [MeasureTheory.integral_const_mul, MeasureTheory.integral_div,
      MeasureTheory.integral_add (hint_tr.div_const _) (integrable_const _),
      MeasureTheory.integral_div, MeasureTheory.integral_const,
      MeasureTheory.probReal_univ, one_smul] at hint_ineq
    have hmom : (∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * a))).re ∂(stdGaussianPi q)) ≤ B ^ (2 * a) := by
      rw [hB_pow]
      rcases gaussian_matrix_moment_bound L hL hv hvar a with hle | h0
      · exact hle
      · omega
    have hdiv_le : (∫ g : Fin q → ℝ, (Matrix.trace ((X g) ^ (2 * a))).re ∂(stdGaussianPi q)) / B ^ (2 * a) ≤ 1 :=
      (div_le_one (pow_pos hB_pos _)).mpr hmom
    have h2a_pos : (0 : ℝ) < ((2 * a : ℕ) : ℝ) := by positivity
    have hcast : ((2 * a - 1 : ℕ) : ℝ) + 1 = ((2 * a : ℕ) : ℝ) := by
      have : 2 * a - 1 + 1 = 2 * a := by omega
      exact_mod_cast this
    have hstep : ((2 * a : ℕ) : ℝ) * ((∫ g : Fin q → ℝ, ‖X g‖ ∂(stdGaussianPi q)) / B) ≤
        ((2 * a : ℕ) : ℝ) := by linarith
    have hstep2 : (∫ g : Fin q → ℝ, ‖X g‖ ∂(stdGaussianPi q)) / B ≤ 1 := by
      nlinarith
    exact (div_le_one hB_pos).mp hstep2
  -- Step 2: Symmetrization against Rademacher signs
  let M : (Fin q → Bool) → Matrix α α ℂ :=
    fun ε => ∑ i : Fin q, (if ε i then (1 : ℂ) else -1) • L i
  let Mg : (Fin q → Bool) → (Fin q → ℝ) → Matrix α α ℂ :=
    fun ε g => ∑ i : Fin q, (((if ε i then |g i| else -|g i|) : ℝ) : ℂ) • L i
  have hM_herm : ∀ ε, (M ε).IsHermitian := by
    intro ε; dsimp only [M]
    rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.conjTranspose_smul, (hL i).eq]
    cases ε i <;> simp
  -- Integrability of g ↦ ‖Mg ε g‖
  have hint_Mg : ∀ ε, Integrable (fun g : Fin q → ℝ => ‖Mg ε g‖) (stdGaussianPi q) := by
    intro ε
    have hcont : Continuous (Mg ε) := by
      refine continuous_finsetSum _ fun i _ => ?_
      have hci : Continuous (fun g : Fin q → ℝ => if ε i then |g i| else -|g i|) := by
        cases hε : ε i <;> simp only [hε, ↓reduceIte, Bool.false_eq_true] <;> fun_prop
      exact (Complex.continuous_ofReal.comp hci).smul continuous_const
    have hdom : Integrable (fun g : Fin q → ℝ => ∑ i : Fin q, |g i| * ‖L i‖) (stdGaussianPi q) := by
      refine MeasureTheory.integrable_finset_sum _ fun i _ => ?_
      have h1 : Integrable (fun g : Fin q → ℝ => |g i|) (stdGaussianPi q) := by
        have heq : (fun g : Fin q → ℝ => |g i|) =
            fun g : Fin q → ℝ => ∏ j : Fin q, (if j = i then |g j| else 1) := by
          funext g
          rw [Finset.prod_eq_single i]
          · simp
          · intro j _ hji; simp [hji]
          · intro hi; exact absurd (Finset.mem_univ i) hi
        rw [heq]
        unfold stdGaussianPi
        refine MeasureTheory.Integrable.fintype_prod
          (f := fun (j : Fin q) (x : ℝ) => if j = i then |x| else 1)
          (μ := fun _ : Fin q => stdGaussian) fun j => ?_
        by_cases hji : j = i
        · subst hji; simpa using integrable_abs_stdGaussian
        · simp [hji]
      exact h1.mul_const _
    refine hdom.mono' (continuous_norm.comp hcont).aestronglyMeasurable (ae_of_all _ fun g => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
    calc ‖Mg ε g‖
        ≤ ∑ i : Fin q, ‖(((if ε i then |g i| else -|g i|) : ℝ) : ℂ) • L i‖ := norm_sum_le _ _
      _ = ∑ i : Fin q, |g i| * ‖L i‖ := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [norm_smul, Complex.norm_real, Real.norm_eq_abs]
          cases ε i <;> simp
  -- For each ε, (1/2) * ‖M ε‖ ≤ E[‖Mg ε g‖]
  have hlower : ∀ ε : Fin q → Bool,
      ((1 : ℝ) / 2) * ‖M ε‖ ≤ ∫ g : Fin q → ℝ, ‖Mg ε g‖ ∂(stdGaussianPi q) := by
    intro ε
    obtain ⟨u, s, hs, hu, hMu⟩ := exists_unit_vec_sign_attaining_l2_opNorm (hM_herm ε)
    have hpt : ∀ g : Fin q → ℝ, s * (star u ⬝ᵥ (Mg ε g *ᵥ u)).re ≤ ‖Mg ε g‖ := by
      intro g
      have hle := re_quad_le_l2_opNorm (Mg ε g) hu
      rcases hs with rfl | rfl
      · simpa using (le_abs_self _).trans hle
      · simpa using (neg_le_abs _).trans hle
    have hquad_exp : ∀ g : Fin q → ℝ,
        s * (star u ⬝ᵥ (Mg ε g *ᵥ u)).re =
        ∑ i : Fin q, |g i| * (s * (if ε i then (1 : ℝ) else -1) * (star u ⬝ᵥ (L i *ᵥ u)).re) := by
      intro g
      have hmul : Mg ε g *ᵥ u =
          ∑ i : Fin q, (((if ε i then |g i| else -|g i|) : ℝ) : ℂ) • (L i *ᵥ u) := by
        simp only [Mg, Matrix.sum_mulVec, Matrix.smul_mulVec]
      rw [hmul, dotProduct_sum, Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [dotProduct_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
        zero_mul, sub_zero]
      cases ε i <;> simp <;> ring
    have hint_abs_i : ∀ i : Fin q, Integrable (fun g : Fin q → ℝ => |g i|) (stdGaussianPi q) := by
      intro i
      have heq : (fun g : Fin q → ℝ => |g i|) =
          fun g : Fin q → ℝ => ∏ j : Fin q, (if j = i then |g j| else 1) := by
        funext g
        rw [Finset.prod_eq_single i]
        · simp
        · intro j _ hji; simp [hji]
        · intro hi; exact absurd (Finset.mem_univ i) hi
      rw [heq]
      unfold stdGaussianPi
      refine MeasureTheory.Integrable.fintype_prod
        (f := fun (j : Fin q) (x : ℝ) => if j = i then |x| else 1)
        (μ := fun _ : Fin q => stdGaussian) fun j => ?_
      by_cases hji : j = i
      · subst hji; simpa using integrable_abs_stdGaussian
      · simp [hji]
    have hint_abs_val : ∀ i : Fin q,
        (∫ g : Fin q → ℝ, |g i| ∂(stdGaussianPi q)) = ∫ x : ℝ, |x| ∂stdGaussian := by
      intro i
      have heq : (fun g : Fin q → ℝ => |g i|) =
          fun g : Fin q → ℝ => ∏ j : Fin q, (if j = i then |g j| else 1) := by
        funext g
        rw [Finset.prod_eq_single i]
        · simp
        · intro j _ hji; simp [hji]
        · intro hi; exact absurd (Finset.mem_univ i) hi
      rw [heq]
      unfold stdGaussianPi
      rw [MeasureTheory.integral_fintype_prod_eq_prod
        (f := fun (j : Fin q) (x : ℝ) => if j = i then |x| else 1)
        (μ := fun _ : Fin q => stdGaussian)]
      rw [Finset.prod_eq_single i]
      · simp
      · intro j _ hji; simp [hji, MeasureTheory.integral_const, MeasureTheory.probReal_univ]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    have hquad_M :
        ∑ i : Fin q, (s * (if ε i then (1 : ℝ) else -1) * (star u ⬝ᵥ (L i *ᵥ u)).re) = ‖M ε‖ := by
      rw [hMu]
      have hmul : M ε *ᵥ u = ∑ i : Fin q, (if ε i then (1 : ℂ) else -1) • (L i *ᵥ u) := by
        simp only [M, Matrix.sum_mulVec, Matrix.smul_mulVec]
      rw [hmul, dotProduct_sum, Complex.re_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [dotProduct_smul, smul_eq_mul]
      cases ε i <;> simp <;> ring
    have hint_lhs : Integrable (fun g : Fin q → ℝ => s * (star u ⬝ᵥ (Mg ε g *ᵥ u)).re) (stdGaussianPi q) := by
      simp_rw [hquad_exp]
      exact MeasureTheory.integrable_finset_sum _ fun i _ => (hint_abs_i i).mul_const _
    have hmono := MeasureTheory.integral_mono hint_lhs (hint_Mg ε) hpt
    have heval : (∫ g : Fin q → ℝ, s * (star u ⬝ᵥ (Mg ε g *ᵥ u)).re ∂(stdGaussianPi q)) =
        (∫ x : ℝ, |x| ∂stdGaussian) * ‖M ε‖ := by
      simp_rw [hquad_exp]
      rw [MeasureTheory.integral_finset_sum _ (fun i _ => (hint_abs_i i).mul_const _)]
      simp_rw [MeasureTheory.integral_mul_const, hint_abs_val, ← Finset.mul_sum, hquad_M]
    rw [heval] at hmono
    exact (mul_le_mul_of_nonneg_right half_le_integral_abs_stdGaussian (norm_nonneg _)).trans hmono
  -- Pointwise bijection over ε: ∑_ε ‖Mg ε g‖ = ∑_ε ‖X (sign(ε) * g)‖
  have hbij_g : ∀ g : Fin q → ℝ,
      (∑ ε : Fin q → Bool, ‖Mg ε g‖) =
      ∑ ε : Fin q → Bool, ‖X (fun i => if ε i then g i else -g i)‖ := by
    intro g
    let flip : (Fin q → Bool) ≃ (Fin q → Bool) :=
      { toFun := fun ε i => Bool.xor (ε i) (decide (g i < 0))
        invFun := fun ε i => Bool.xor (ε i) (decide (g i < 0))
        left_inv := fun ε => by ext i; dsimp only; cases ε i <;> cases decide (g i < 0) <;> rfl
        right_inv := fun ε => by ext i; dsimp only; cases ε i <;> cases decide (g i < 0) <;> rfl }
    rw [← flip.sum_comp]
    refine Finset.sum_congr rfl fun ε _ => ?_
    congr 1; dsimp only [Mg, X, flip]
    refine Finset.sum_congr rfl fun i _ => ?_
    congr 1
    by_cases hneg : g i < 0
    · have habs : |g i| = -g i := abs_of_neg hneg
      cases hε : ε i <;> simp [hneg, habs, hε]
    · have habs : |g i| = g i := abs_of_nonneg (not_lt.mp hneg)
      cases hε : ε i <;> simp [hneg, habs, hε]
  -- Each ε term on RHS integrates to E[‖X g‖] by sign invariance of stdGaussianPi
  let eSign (ε : Fin q → Bool) : (Fin q → ℝ) ≃ᵐ (Fin q → ℝ) :=
    { toFun := fun g i => if ε i then g i else -g i
      invFun := fun g i => if ε i then g i else -g i
      left_inv := fun g => by ext i; dsimp only; cases ε i <;> simp
      right_inv := fun g => by ext i; dsimp only; cases ε i <;> simp
      measurable_toFun := measurable_pi_iff.mpr fun i => by
        change Measurable (fun g : Fin q → ℝ => if ε i then g i else -g i)
        cases hε : ε i <;> simp only [hε, ↓reduceIte, Bool.false_eq_true] <;> fun_prop
      measurable_invFun := measurable_pi_iff.mpr fun i => by
        change Measurable (fun g : Fin q → ℝ => if ε i then g i else -g i)
        cases hε : ε i <;> simp only [hε, ↓reduceIte, Bool.false_eq_true] <;> fun_prop }
  have hsym_int : ∀ ε : Fin q → Bool,
      (∫ g : Fin q → ℝ, ‖X (fun i => if ε i then g i else -g i)‖ ∂(stdGaussianPi q)) =
      ∫ g : Fin q → ℝ, ‖X g‖ ∂(stdGaussianPi q) := fun ε =>
    (measurePreserving_sign_stdGaussianPi ε).integral_comp (eSign ε).measurableEmbedding
      (fun g => ‖X g‖)
  -- Sum over all ε : Fin q → Bool
  have hsum_le :
      ((1 : ℝ) / 2) * (∑ ε : Fin q → Bool, ‖M ε‖) ≤
      (Fintype.card (Fin q → Bool) : ℝ) * B := by
    calc ((1 : ℝ) / 2) * (∑ ε : Fin q → Bool, ‖M ε‖)
        = ∑ ε : Fin q → Bool, ((1 : ℝ) / 2) * ‖M ε‖ := by rw [Finset.mul_sum]
      _ ≤ ∑ ε : Fin q → Bool, ∫ g : Fin q → ℝ, ‖Mg ε g‖ ∂(stdGaussianPi q) :=
          Finset.sum_le_sum fun ε _ => hlower ε
      _ = ∫ g : Fin q → ℝ, (∑ ε : Fin q → Bool, ‖Mg ε g‖) ∂(stdGaussianPi q) := by
          rw [← MeasureTheory.integral_finsetSum _ (fun ε _ => hint_Mg ε)]
      _ = ∫ g : Fin q → ℝ, (∑ ε : Fin q → Bool, ‖X (fun i => if ε i then g i else -g i)‖)
            ∂(stdGaussianPi q) :=
          MeasureTheory.integral_congr_ae (ae_of_all _ hbij_g)
      _ = ∑ ε : Fin q → Bool,
            ∫ g : Fin q → ℝ, ‖X (fun i => if ε i then g i else -g i)‖ ∂(stdGaussianPi q) := by
          refine MeasureTheory.integral_finsetSum _ fun ε _ => ?_
          exact ((measurePreserving_sign_stdGaussianPi ε).integrable_comp_emb
            (eSign ε).measurableEmbedding).mpr hint_norm_X
      _ = ∑ _ε : Fin q → Bool, ∫ g : Fin q → ℝ, ‖X g‖ ∂(stdGaussianPi q) := by
          refine Finset.sum_congr rfl fun ε _ => hsym_int ε
      _ ≤ ∑ _ε : Fin q → Bool, B := Finset.sum_le_sum fun _ _ => hEX_le_B
      _ = (Fintype.card (Fin q → Bool) : ℝ) * B := by
          rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  -- Pick ε attaining the minimum of ‖M ε‖
  obtain ⟨ε0, _, hε0⟩ := Finset.exists_min_image Finset.univ (fun ε : Fin q → Bool => ‖M ε‖)
    Finset.univ_nonempty
  have hcard_pos : (0 : ℝ) < (Fintype.card (Fin q → Bool) : ℝ) :=
    Nat.cast_pos.mpr Fintype.card_pos
  have hmin_le : (Fintype.card (Fin q → Bool) : ℝ) * ‖M ε0‖ ≤ ∑ ε : Fin q → Bool, ‖M ε‖ := by
    calc (Fintype.card (Fin q → Bool) : ℝ) * ‖M ε0‖
        = ∑ _ε : Fin q → Bool, ‖M ε0‖ := by rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
      _ ≤ ∑ ε : Fin q → Bool, ‖M ε‖ := Finset.sum_le_sum fun ε _ => hε0 ε (Finset.mem_univ ε)
  refine ⟨ε0, ?_⟩
  have hle_2B : ‖M ε0‖ ≤ 2 * B := by nlinarith
  dsimp only [M, B, h] at hle_2B
  linarith

/-! ### Part 3: Hoeffding bound, Hadamard block slots, and Proposition 3.2 -/

/-- Finite-sum Hoeffding tail bound over uniform Rademacher signs `ε : Fin q → Bool`. -/
lemma card_rademacher_abs_ge_le {q : ℕ} (a : Fin q → ℝ) {σ2 t : ℝ}
    (hσ2 : 0 < σ2) (ht : 0 < t) (hsum : ∑ j : Fin q, a j ^ 2 ≤ σ2) :
    ((Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j|)).card : ℝ) ≤
      2 * (2 ^ q : ℝ) * Real.exp (-(t ^ 2 / (2 * σ2))) := by
  classical
  have hone_side : ∀ (b : Fin q → ℝ), (∑ j : Fin q, b j ^ 2 ≤ σ2) →
      ((Finset.univ.filter (fun ε : Fin q → Bool =>
          t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j)).card : ℝ) ≤
        (2 ^ q : ℝ) * Real.exp (-(t ^ 2 / (2 * σ2))) := by
    intro b hb
    let lam : ℝ := t / σ2
    have hlam : 0 < lam := div_pos ht hσ2
    let S := Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j)
    -- Markov with exp(lam * X)
    have hmarkov : (S.card : ℝ) * Real.exp (lam * t) ≤
        ∑ ε : Fin q → Bool, Real.exp (lam * ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j) := by
      calc (S.card : ℝ) * Real.exp (lam * t)
          = ∑ _ε ∈ S, Real.exp (lam * t) := by rw [Finset.sum_const, nsmul_eq_mul]
        _ ≤ ∑ ε ∈ S, Real.exp (lam * ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j) := by
            refine Finset.sum_le_sum fun ε hε => ?_
            exact Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left (Finset.mem_filter.mp hε).2 hlam.le)
        _ ≤ ∑ ε : Fin q → Bool,
              Real.exp (lam * ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j) :=
            Finset.sum_le_univ_sum_of_nonneg fun _ => (Real.exp_pos _).le
    -- Factor sum over ε into product of cosh
    have hmgf :
        (∑ ε : Fin q → Bool, Real.exp (lam * ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j)) =
        (2 ^ q : ℝ) * ∏ j : Fin q, Real.cosh (lam * b j) := by
      have hexp_prod : ∀ ε : Fin q → Bool,
          Real.exp (lam * ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * b j) =
          ∏ j : Fin q, Real.exp (lam * ((if ε j then (1 : ℝ) else -1) * b j)) := by
        intro ε
        rw [Finset.mul_sum, Real.exp_sum]
      simp_rw [hexp_prod]
      rw [← Fintype.prod_sum (fun (j : Fin q) (c : Bool) =>
        Real.exp (lam * ((if c then (1 : ℝ) else -1) * b j)))]
      have hterm : ∀ j : Fin q,
          (∑ c : Bool, Real.exp (lam * ((if c then (1 : ℝ) else -1) * b j))) =
          2 * Real.cosh (lam * b j) := by
        intro j
        rw [Fintype.sum_bool, Real.cosh_eq]
        simp only [↓reduceIte, Bool.false_eq_true, one_mul, neg_mul]
        ring
      simp_rw [hterm, Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    -- Apply Real.cosh_le_exp_half_sq
    have hcosh : (∏ j : Fin q, Real.cosh (lam * b j)) ≤ Real.exp (lam ^ 2 * σ2 / 2) := by
      calc (∏ j : Fin q, Real.cosh (lam * b j))
          ≤ ∏ j : Fin q, Real.exp ((lam * b j) ^ 2 / 2) := by
              refine Finset.prod_le_prod₀ (fun j _ => (Real.cosh_pos _).le) fun j _ =>
                Real.cosh_le_exp_half_sq (lam * b j)
        _ = Real.exp (∑ j : Fin q, (lam * b j) ^ 2 / 2) := by rw [← Real.exp_sum]
        _ ≤ Real.exp (lam ^ 2 * σ2 / 2) := by
              apply Real.exp_le_exp.mpr
              have hsum_eq : (∑ j : Fin q, (lam * b j) ^ 2 / 2) =
                  (lam ^ 2 / 2) * ∑ j : Fin q, b j ^ 2 := by
                rw [Finset.mul_sum]
                refine Finset.sum_congr rfl fun j _ => by ring
              rw [hsum_eq]
              have hnn : 0 ≤ lam ^ 2 / 2 := by positivity
              have := mul_le_mul_of_nonneg_left hb hnn
              linarith
    have hcomb : (S.card : ℝ) * Real.exp (lam * t) ≤
        (2 ^ q : ℝ) * Real.exp (lam ^ 2 * σ2 / 2) := by
      calc (S.card : ℝ) * Real.exp (lam * t)
          ≤ (2 ^ q : ℝ) * ∏ j : Fin q, Real.cosh (lam * b j) := by linarith [hmarkov, hmgf]
        _ ≤ (2 ^ q : ℝ) * Real.exp (lam ^ 2 * σ2 / 2) :=
            mul_le_mul_of_nonneg_left hcosh (by positivity)
    have hdiv := (le_div_iff₀ (Real.exp_pos (lam * t))).mpr hcomb
    have hexp_simp : (2 ^ q : ℝ) * Real.exp (lam ^ 2 * σ2 / 2) / Real.exp (lam * t) =
        (2 ^ q : ℝ) * Real.exp (-(t ^ 2 / (2 * σ2))) := by
      rw [mul_div_assoc, ← Real.exp_sub]
      congr 2
      dsimp only [lam]
      field_simp [hσ2.ne']
      ring
    rwa [hexp_simp] at hdiv
  have hsub : Finset.univ.filter (fun ε : Fin q → Bool =>
      t ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j|) ⊆
      Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j) ∪
      Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * (-a j)) := by
    intro ε hε
    have habs : t ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j| := (Finset.mem_filter.mp hε).2
    rw [Finset.mem_union, Finset.mem_filter, Finset.mem_filter]
    rcases le_or_gt 0 (∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j) with hnn | hneg
    · left; refine ⟨Finset.mem_univ _, by rwa [abs_of_nonneg hnn] at habs⟩
    · right
      refine ⟨Finset.mem_univ _, ?_⟩
      rw [abs_of_neg hneg] at habs
      have : (∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * (-a j)) =
          -(∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j) := by
        rw [← Finset.sum_neg_distrib]
        refine Finset.sum_congr rfl fun j _ => by ring
      linarith
  have hcard_le :
      ((Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j|)).card : ℝ) ≤
      ((Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * a j)).card : ℝ) +
      ((Finset.univ.filter (fun ε : Fin q → Bool =>
        t ≤ ∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * (-a j))).card : ℝ) := by
    exact_mod_cast (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
  have h1 := hone_side a hsum
  have h2 := hone_side (fun j => -a j) (by simpa using hsum)
  linarith

/-- Parameters for OpenAI Section 3 dimension reduction. -/
def M_param (n : ℕ) : ℕ := 262144 * (n + 1) ^ 2

def m_log (d : ℕ) : ℕ := Nat.log 2 d

def q_pow (d : ℕ) : ℕ := 2 ^ m_log d

def stepSize (n d : ℕ) : ℕ := max 1 (q_pow d / M_param n)

lemma stepSize_pos (n d : ℕ) : 1 ≤ stepSize n d := le_max_left _ _

lemma q_pow_le {d : ℕ} (hd : 1 ≤ d) : q_pow d ≤ d :=
  Nat.pow_log_le_self 2 (by omega)

lemma lt_two_mul_q_pow (d : ℕ) : d < 2 * q_pow d := by
  have h := Nat.lt_pow_succ_log_self (by norm_num : 1 < 2) d
  rw [pow_succ'] at h
  exact h

lemma m_log_le {n d : ℕ} (hd : d ≤ 2 ^ n) : m_log d ≤ n := by
  by_cases hd0 : d = 0
  · simp [m_log, hd0]
  · have h1 : 2 ^ m_log d ≤ 2 ^ n := (q_pow_le (Nat.pos_of_ne_zero hd0)).trans hd
    exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).mp h1

lemma stepSize_lt {n d : ℕ} (hd : 2 ≤ d) : stepSize n d < d := by
  unfold stepSize
  apply max_lt
  · omega
  · have hM : 2 ≤ M_param n := by
      unfold M_param
      have : 1 ≤ (n + 1) ^ 2 := Nat.one_le_pow 2 (n + 1) (Nat.succ_pos n)
      nlinarith
    have hq : q_pow d ≤ d := q_pow_le (by omega)
    have hdiv : q_pow d / M_param n < q_pow d := by
      have hqpos : 0 < q_pow d := by unfold q_pow; positivity
      exact Nat.div_lt_self hqpos (by omega)
    omega

/-! ### Part 4: Pure-`ℕ` octave step count bound (OpenAI Lemma 3.3) -/

/-- Number of dimension-reduction steps from `d` down to `≤ 1`. -/
def stepsToOne (n : ℕ) : ℕ → ℕ
  | d =>
    if hd : d ≤ 1 then 0
    else 1 + stepsToOne n (d - stepSize n d)
termination_by d => d
decreasing_by
  exact Nat.sub_lt (by omega) (stepSize_pos n _)

lemma stepsToOne_le_one {n d : ℕ} (hd : d ≤ 1) : stepsToOne n d = 0 := by
  unfold stepsToOne; rw [dif_pos hd]

lemma stepsToOne_step {n d : ℕ} (hd : 2 ≤ d) :
    stepsToOne n d = 1 + stepsToOne n (d - stepSize n d) := by
  conv_lhs => unfold stepsToOne
  rw [dif_neg (by omega)]

/-- Octave bound: `d ≤ 2^j → stepsToOne n d ≤ 2 * M_param n * (j + 1)`. -/
lemma stepsToOne_le_octave (n : ℕ) :
    ∀ j d : ℕ, d ≤ 2 ^ j → stepsToOne n d ≤ 2 * M_param n * (j + 1) := by
  intro j
  induction j with
  | zero =>
    intro d hd
    have : d ≤ 1 := by simpa using hd
    rw [stepsToOne_le_one this]
    exact Nat.zero_le _
  | succ j ih =>
    let s0 := stepSize n (2 ^ j)
    have hs0_pos : 1 ≤ s0 := stepSize_pos n (2 ^ j)
    have hstep_k : ∀ k d : ℕ, d ≤ 2 ^ j + k * s0 →
        stepsToOne n d ≤ 2 * M_param n * (j + 1) + k := by
      intro k
      induction k with
      | zero =>
        intro d hd
        simpa using ih d (by simpa using hd)
      | succ k ihk =>
        intro d hd
        by_cases hle : d ≤ 2 ^ j
        · exact (ih d hle).trans (Nat.le_add_right _ _)
        · have hd_gt : 2 ^ j < d := not_le.mp hle
          have hd2 : 2 ≤ d := by
            have : 1 ≤ 2 ^ j := Nat.one_le_pow j 2 (by norm_num)
            omega
          have hq_ge : q_pow (2 ^ j) ≤ q_pow d := by
            unfold q_pow m_log
            exact Nat.pow_le_pow_right (by norm_num) (Nat.log_mono_right (le_of_lt hd_gt))
          have hs_ge : s0 ≤ stepSize n d := by
            unfold s0 stepSize
            exact max_le_max_left 1 (Nat.div_le_div_right hq_ge)
          rw [stepsToOne_step hd2]
          have hd'_le : d - stepSize n d ≤ 2 ^ j + k * s0 := by
            have hstep_sum : 2 ^ j + (k + 1) * s0 = 2 ^ j + k * s0 + s0 := by ring
            have hle1 : d ≤ 2 ^ j + k * s0 + stepSize n d := by omega
            exact Nat.sub_le_of_le_add hle1
          have := ihk (d - stepSize n d) hd'_le
          omega
    -- Now show 2^(j+1) ≤ 2^j + (2 * M_param n) * s0!
    intro d hd
    have hcover : 2 ^ (j + 1) ≤ 2 ^ j + (2 * M_param n) * s0 := by
      have hpow2 : 2 ^ (j + 1) = 2 ^ j + 2 ^ j := by ring
      rw [hpow2]
      refine Nat.add_le_add_left ?_ _
      have hqj : q_pow (2 ^ j) = 2 ^ j := by
        unfold q_pow m_log
        rw [Nat.log_pow (by norm_num : 1 < 2)]
      have hs0_ge1 : 1 ≤ s0 := hs0_pos
      have hs0_ge2 : 2 ^ j / M_param n ≤ s0 := by
        unfold s0 stepSize
        rw [hqj]
        exact le_max_right _ _
      by_cases hsmall : 2 ^ j < M_param n
      · calc 2 ^ j ≤ M_param n := le_of_lt hsmall
          _ ≤ 2 * M_param n := by omega
          _ = 2 * M_param n * 1 := (mul_one _).symm
          _ ≤ 2 * M_param n * s0 := Nat.mul_le_mul_left _ hs0_ge1
      · have hge : M_param n ≤ 2 ^ j := not_lt.mp hsmall
        have hMpos : 0 < M_param n := by unfold M_param; positivity
        have hq_pos : 1 ≤ 2 ^ j / M_param n := (Nat.le_div_iff_mul_le hMpos).mpr (by omega)
        have hrem : 2 ^ j < M_param n * (2 ^ j / M_param n + 1) := by
          have := Nat.div_add_mod (2 ^ j) (M_param n)
          have hmod := Nat.mod_lt (2 ^ j) hMpos
          nlinarith
        have h2mul : M_param n * (2 ^ j / M_param n + 1) ≤ 2 * M_param n * (2 ^ j / M_param n) := by
          nlinarith
        have hle_s0 : 2 * M_param n * (2 ^ j / M_param n) ≤ 2 * M_param n * s0 :=
          Nat.mul_le_mul_left _ hs0_ge2
        omega
    have hres := hstep_k (2 * M_param n) d (hd.trans hcover)
    calc stepsToOne n d ≤ 2 * M_param n * (j + 1) + 2 * M_param n := hres
      _ = 2 * M_param n * (j + 1 + 1) := by ring

lemma stepsToOne_le_poly {n d : ℕ} (hd : d ≤ 2 ^ n) :
    stepsToOne n d ≤ 524288 * (n + 1) ^ 3 := by
  have h := stepsToOne_le_octave n n d hd
  unfold M_param at h
  calc stepsToOne n d ≤ 2 * (262144 * (n + 1) ^ 2) * (n + 1) := h
    _ = 524288 * (n + 1) ^ 3 := by ring

/-! ### Part 5: Hadamard block slots, fixed prep skeletons, and Proposition 3.2 -/

lemma bitStringToNat_lt_two_pow_iff {n m : ℕ} (hm : m ≤ n) (x : BitString n) :
    bitStringToNat x < 2 ^ m ↔ ∀ j : Fin n, m ≤ j.val → x j = false := by
  constructor
  · intro hlt j hj
    have htb := congrFun (natToBitString_bitStringToNat x) j
    rw [← htb]
    simp only [natToBitString]
    have hlt2 : bitStringToNat x < 2 ^ j.val :=
      lt_of_lt_of_le hlt (Nat.pow_le_pow_right (by norm_num) hj)
    exact Nat.testBit_lt_two_pow hlt2
  · intro hall
    unfold bitStringToNat
    have hsplit : (∑ j : Fin n, if x j then 2 ^ j.val else 0) =
        ∑ j ∈ Finset.univ.filter (fun j : Fin n => j.val < m), if x j then 2 ^ j.val else 0 := by
      symm
      refine Finset.sum_subset (Finset.filter_subset _ _) fun j _ hj => ?_
      have hge : m ≤ j.val := by
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hj
        exact hj
      simp [hall j hge]
    rw [hsplit]
    have hle : (∑ j ∈ Finset.univ.filter (fun j : Fin n => j.val < m), if x j then 2 ^ j.val else 0) ≤
        ∑ j ∈ Finset.univ.filter (fun j : Fin n => j.val < m), 2 ^ j.val := by
      refine Finset.sum_le_sum fun j _ => ?_
      split_ifs
      · exact le_rfl
      · exact Nat.zero_le _
    have hsum_m : (∑ j ∈ Finset.univ.filter (fun j : Fin n => j.val < m), 2 ^ j.val) =
        ∑ r : Fin m, 2 ^ r.val := by
      symm
      refine Finset.sum_bij (fun (r : Fin m) _ => (⟨r.val, lt_of_lt_of_le r.isLt hm⟩ : Fin n)) ?_ ?_ ?_ ?_
      · intro r _; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, r.isLt⟩
      · intro r1 _ r2 _ h; exact Fin.ext (congrArg (Fin.val : Fin n → ℕ) h)
      · intro j hj
        have hlt : j.val < m := (Finset.mem_filter.mp hj).2
        exact ⟨⟨j.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩
      · intro r _; rfl
    have hgeom : (∑ r : Fin m, 2 ^ r.val) < 2 ^ m := by
      clear hsplit hle hsum_m hall hm
      induction m with
      | zero => simp
      | succ m ih =>
        rw [Fin.sum_univ_castSucc]
        simp only [Fin.val_castSucc, Fin.val_last, pow_succ]
        omega
    omega

/-- Slots applying `H^{⊗ m}` on wires `0..m-1` conditioned on wires `m..n-1` all being `0`. -/
def hadamardBlockSlots (n m : ℕ) (hm : m ≤ n) : List (Slot (n + n)) :=
  List.ofFn fun i : Fin m =>
    (Fin.castAdd n ⟨i.val, lt_of_lt_of_le i.isLt hm⟩,
      fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1)

/-- Matrix of `H^{⊗ m} ⊕ I_{2^n - 2^m}` on `BitString n`. -/
def hadamardBlockMatrix (n m : ℕ) (hm : m ≤ n) : QubitMatrix n :=
  Matrix.of fun out inp =>
    if ∀ j : Fin n, m ≤ j.val → inp j = false then
      if ∀ j : Fin n, m ≤ j.val → out j = false then
        ((Real.sqrt 2 : ℂ)⁻¹) ^ m *
          ∏ i : Fin m,
            if out ⟨i.val, lt_of_lt_of_le i.isLt hm⟩ && inp ⟨i.val, lt_of_lt_of_le i.isLt hm⟩
            then -1 else 1
      else 0
    else if out = inp then 1 else 0

lemma slotCircuitMatrix_hadamardBlockSlots (n m : ℕ) (hm : m ≤ n)
    (out inp : BitString (n + n)) :
    slotCircuitMatrix (hadamardBlockSlots n m hm) out inp =
      if (bitSplit out).2 = (bitSplit inp).2 then
        hadamardBlockMatrix n m hm (bitSplit out).1 (bitSplit inp).1
      else 0 := by
  classical
  have hprefix : ∀ (k : ℕ) (hk : k ≤ m) (o i : BitString (n + n)),
      slotCircuitMatrix (List.ofFn fun r : Fin k =>
        (Fin.castAdd n ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk) hm⟩,
          fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1)) o i =
      if (bitSplit o).2 = (bitSplit i).2 ∧ (∀ j : Fin n, k ≤ j.val → (bitSplit o).1 j = (bitSplit i).1 j) then
        if ∀ j : Fin n, m ≤ j.val → (bitSplit i).1 j = false then
          ((Real.sqrt 2 : ℂ)⁻¹) ^ k *
            ∏ r : Fin k,
              if (bitSplit o).1 ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk) hm⟩ &&
                 (bitSplit i).1 ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk) hm⟩
              then -1 else 1
        else if (bitSplit o).1 = (bitSplit i).1 then 1 else 0
      else 0 := by
    intro k
    induction k with
    | zero =>
      intro _ o i
      simp only [List.ofFn_zero, slotCircuitMatrix_nil, Matrix.one_apply, Nat.zero_le,
        forall_true_left, pow_zero, Finset.univ_eq_empty, Finset.prod_empty, mul_one]
      have hiff : o = i ↔ (bitSplit o).2 = (bitSplit i).2 ∧ ∀ j : Fin n, (bitSplit o).1 j = (bitSplit i).1 j := by
        constructor
        · intro h; subst h; exact ⟨rfl, fun _ => rfl⟩
        · rintro ⟨h2, h1⟩
          rw [← bitJoin_bitSplit o, ← bitJoin_bitSplit i]
          congr 1; exact funext h1
      by_cases heq : o = i
      · subst heq
        rw [if_pos rfl, if_pos (hiff.mp rfl)]
        split_ifs <;> simp_all
      · rw [if_neg heq, if_neg (mt hiff.mpr heq)]
    | succ k ih =>
      intro hk o i
      have hk' : k ≤ m := Nat.le_of_succ_le hk
      let j_k : Fin n := ⟨k, lt_of_lt_of_le hk hm⟩
      let lastSlot : Slot (n + n) :=
        (Fin.castAdd n j_k,
          fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1)
      have hsplit : (List.ofFn fun r : Fin (k + 1) =>
          (Fin.castAdd n ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk) hm⟩,
            fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1)) =
          (List.ofFn fun r : Fin k =>
            (Fin.castAdd n ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩,
              fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1)) ++
          [lastSlot] := by
        rw [List.ofFn_succ', List.concat_eq_append]; rfl
      rw [hsplit, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
        Matrix.one_mul, slotMatrix_mul_apply]
      simp_rw [ih hk']
      -- Check each b : Bool in the sum: only b = (bitSplit i).1 j_k can have nonzero second factor!
      have hupd2 : ∀ b : Bool, (bitSplit (Function.update o (Fin.castAdd n j_k) b)).2 = (bitSplit o).2 := by
        intro b; ext j
        have hne : Fin.natAdd n j ≠ Fin.castAdd n j_k := by
          intro h; have := congrArg Fin.val h; simp at this; omega
        dsimp only [bitSplit]
        exact Function.update_of_ne hne b o
      have hupd1 : ∀ (b : Bool) (j : Fin n),
          (bitSplit (Function.update o (Fin.castAdd n j_k) b)).1 j =
            if j = j_k then b else (bitSplit o).1 j := by
        intro b j
        by_cases hj : j = j_k
        · subst hj; simp [bitSplit]
        · have hne : Fin.castAdd n j ≠ Fin.castAdd n j_k := fun h =>
            hj (Fin.ext (by have := congrArg Fin.val h; simpa using this))
          simp [bitSplit, hj, Function.update_of_ne hne]
      have hcond_upd : ∀ (b : Bool),
          ((bitSplit (Function.update o (Fin.castAdd n j_k) b)).2 = (bitSplit i).2 ∧
            ∀ j : Fin n, k ≤ j.val → (bitSplit (Function.update o (Fin.castAdd n j_k) b)).1 j = (bitSplit i).1 j) ↔
          ((bitSplit o).2 = (bitSplit i).2 ∧
            (∀ j : Fin n, k + 1 ≤ j.val → (bitSplit o).1 j = (bitSplit i).1 j) ∧
            b = (bitSplit i).1 j_k) := by
        intro b
        rw [hupd2 b]
        constructor
        · rintro ⟨h2, h1⟩
          refine ⟨h2, fun j hj => ?_, ?_⟩
          · have hne : j ≠ j_k := fun h => by subst h; simp [j_k] at hj
            have hge : k ≤ j.val := by omega
            simpa [hupd1 b j, hne] using h1 j hge
          · simpa [hupd1 b j_k] using h1 j_k le_rfl
        · rintro ⟨h2, h1, hb⟩
          refine ⟨h2, fun j hj => ?_⟩
          rw [hupd1 b j]
          by_cases hjj : j = j_k
          · subst hjj; simpa using hb
          · rw [if_neg hjj]
            have hge : k + 1 ≤ j.val := by
              have : j.val ≠ k := fun h => hjj (Fin.ext h)
              omega
            exact h1 j hge
      by_cases hmain : (bitSplit o).2 = (bitSplit i).2 ∧
          ∀ j : Fin n, k + 1 ≤ j.val → (bitSplit o).1 j = (bitSplit i).1 j
      · rw [if_pos hmain]
        -- Only b = (bitSplit i).1 j_k contributes
        rw [Finset.sum_eq_single ((bitSplit i).1 j_k)]
        · rw [if_pos ((hcond_upd _).mpr ⟨hmain.1, hmain.2, rfl⟩)]
          -- Evaluate the table condition at Function.update o (Fin.castAdd n j_k) false
          have htbl_iff :
              (∀ j : Fin n, m ≤ j.val → Function.update o (Fin.castAdd n j_k) false (Fin.castAdd n j) = false) ↔
              (∀ j : Fin n, m ≤ j.val → (bitSplit i).1 j = false) := by
            constructor <;> intro hall j hj
            · have hge1 : k + 1 ≤ j.val := by omega
              have hne : Fin.castAdd n j ≠ Fin.castAdd n j_k := by
                intro h; have := congrArg Fin.val h; simp [j_k] at this; omega
              have := hall j hj
              rw [Function.update_of_ne hne] at this
              rw [← hmain.2 j hge1]; exact this
            · have hge1 : k + 1 ≤ j.val := by omega
              have hne : Fin.castAdd n j ≠ Fin.castAdd n j_k := by
                intro h; have := congrArg Fin.val h; simp [j_k] at this; omega
              rw [Function.update_of_ne hne]
              change (bitSplit o).1 j = false
              rw [hmain.2 j hge1]; exact hall j hj
          dsimp only [lastSlot]
          by_cases hlow : ∀ j : Fin n, m ≤ j.val → (bitSplit i).1 j = false
          · rw [if_pos (htbl_iff.mpr hlow), if_pos hlow, if_pos hlow]
            dsimp only [hadamard2]
            simp only [Matrix.of_apply, pow_succ, Fin.prod_univ_castSucc, Fin.val_castSucc, Fin.val_last]
            have hprod_upd :
                (∏ r : Fin k,
                  if (bitSplit (Function.update o (Fin.castAdd n j_k) ((bitSplit i).1 j_k))).1
                      ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩ &&
                    (bitSplit i).1 ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩
                  then (-1 : ℂ) else 1) =
                ∏ r : Fin k,
                  if (bitSplit o).1 ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩ &&
                    (bitSplit i).1 ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩
                  then (-1 : ℂ) else 1 := by
              refine Finset.prod_congr rfl fun r _ => ?_
              have hne : (⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt hk') hm⟩ : Fin n) ≠ j_k := by
                intro h; have := congrArg Fin.val h; simp [j_k] at this; have := r.isLt; omega
              rw [hupd1 _ _, if_neg hne]
            rw [hprod_upd]
            change ((Real.sqrt 2 : ℂ)⁻¹ * if (bitSplit o).1 j_k && (bitSplit i).1 j_k then (-1 : ℂ) else 1) * _ = _
            ring
          · rw [if_neg (mt htbl_iff.mp hlow), if_neg hlow, if_neg hlow]
            simp only [OneMemClass.coe_one, Matrix.one_apply]
            have hupd_eq : (bitSplit (Function.update o (Fin.castAdd n j_k) ((bitSplit i).1 j_k))).1 =
                (bitSplit i).1 ↔ (∀ j : Fin n, j ≠ j_k → (bitSplit o).1 j = (bitSplit i).1 j) := by
              constructor
              · intro h j hne
                have := congrFun h j
                simpa [hupd1 _ j, hne] using this
              · intro h; ext j
                rw [hupd1 _ j]
                split_ifs with hj
                · subst hj; rfl
                · exact h j hj
            change (if (bitSplit o).1 j_k = (bitSplit i).1 j_k then (1 : ℂ) else 0) * _ = _
            by_cases hok : (bitSplit o).1 j_k = (bitSplit i).1 j_k
            · rw [if_pos hok, one_mul]
              by_cases hall : (bitSplit o).1 = (bitSplit i).1
              · rw [if_pos (hupd_eq.mpr fun j _ => congrFun hall j), if_pos hall]
              · rw [if_neg (fun h => hall (funext fun j => by
                  by_cases hj : j = j_k
                  · subst hj; exact hok
                  · exact hupd_eq.mp h j hj)), if_neg hall]
            · rw [if_neg hok, zero_mul, if_neg (fun h => hok (congrFun h j_k))]
        · intro b _ hb
          rw [if_neg (mt (hcond_upd b).mp (fun h => hb h.2.2)), mul_zero]
        · intro h; exact absurd (Finset.mem_univ _) h
      · rw [if_neg hmain]
        refine Finset.sum_eq_zero fun b _ => ?_
        rw [if_neg (mt (hcond_upd b).mp (fun h => hmain ⟨h.1, h.2.1⟩)), mul_zero]
  have hfull := hprefix m le_rfl out inp
  change slotCircuitMatrix (hadamardBlockSlots n m hm) out inp = _
  rw [show hadamardBlockSlots n m hm =
      List.ofFn fun r : Fin m =>
        (Fin.castAdd n ⟨r.val, lt_of_lt_of_le (lt_of_lt_of_le r.isLt le_rfl) hm⟩,
          fun z => if ∀ j : Fin n, m ≤ j.val → z (Fin.castAdd n j) = false then hadamard2 else 1) from rfl]
  rw [hfull]
  dsimp only [hadamardBlockMatrix, Matrix.of_apply]
  by_cases h2 : (bitSplit out).2 = (bitSplit inp).2
  · rw [if_pos h2]
    by_cases hlow : ∀ j : Fin n, m ≤ j.val → (bitSplit inp).1 j = false
    · have hiff : (∀ j : Fin n, m ≤ j.val → (bitSplit out).1 j = (bitSplit inp).1 j) ↔
          (∀ j : Fin n, m ≤ j.val → (bitSplit out).1 j = false) := by
        constructor <;> intro h j hj
        · rw [h j hj, hlow j hj]
        · rw [h j hj, hlow j hj]
      by_cases hout : ∀ j : Fin n, m ≤ j.val → (bitSplit out).1 j = false
      · rw [if_pos ⟨h2, hiff.mpr hout⟩, if_pos hlow, if_pos hlow, if_pos hout]
      · rw [if_neg (fun h => hout (hiff.mp h.2)), if_pos hlow, if_neg hout]
    · by_cases heq : (bitSplit out).1 = (bitSplit inp).1
      · rw [if_pos ⟨h2, fun j _ => congrFun heq j⟩, if_neg hlow, if_neg hlow, if_pos heq]
      · by_cases hhi : ∀ j : Fin n, m ≤ j.val → (bitSplit out).1 j = (bitSplit inp).1 j
        · rw [if_pos ⟨h2, hhi⟩, if_neg hlow, if_neg hlow, if_neg heq]
        · rw [if_neg (fun h => hhi h.2), if_neg hlow, if_neg heq]
  · rw [if_neg (fun h => h2 h.1), if_neg h2]

/-- Fixed left-prep skeleton on `n + n` wires: diag slot, `m_log d` Hadamard slots, `permSkeleton n`. -/
def leftPrepSkeleton (n d : ℕ) (hn : 0 < n) (hd : d ≤ 2 ^ n) : SlotSkeleton (n + n) :=
  [Fin.castAdd n ⟨0, hn⟩] ++
  (List.ofFn fun i : Fin (m_log d) =>
    Fin.castAdd n ⟨i.val, lt_of_lt_of_le i.isLt (m_log_le hd)⟩) ++
  permSkeleton n

/-- Fixed right-prep skeleton on `n + n` wires: `permSkeleton n`, `m_log d` Hadamard slots, diag slot. -/
def rightPrepSkeleton (n d : ℕ) (hn : 0 < n) (hd : d ≤ 2 ^ n) : SlotSkeleton (n + n) :=
  permSkeleton n ++
  (List.ofFn fun i : Fin (m_log d) =>
    Fin.castAdd n ⟨i.val, lt_of_lt_of_le i.isLt (m_log_le hd)⟩) ++
  [Fin.castAdd n ⟨0, hn⟩]

lemma length_leftPrepSkeleton_le (n d : ℕ) (hn : 0 < n) (hd : d ≤ 2 ^ n) :
    (leftPrepSkeleton n d hn hd).length ≤ 6 * n + 1 := by
  have hm := m_log_le hd
  simp only [leftPrepSkeleton, List.length_append, List.length_cons, List.length_nil,
    List.length_ofFn, length_permSkeleton]
  omega

lemma length_rightPrepSkeleton_le (n d : ℕ) (hn : 0 < n) (hd : d ≤ 2 ^ n) :
    (rightPrepSkeleton n d hn hd).length ≤ 6 * n + 1 := by
  have hm := m_log_le hd
  simp only [rightPrepSkeleton, List.length_append, List.length_cons, List.length_nil,
    List.length_ofFn, length_permSkeleton]
  omega

/-- Helper: a single diagonal slot on wire `Fin.castAdd n ⟨0, hn⟩` implementing a diagonal unitary
    `d : BitString n → ℂ` on the data register (acting as identity on the ancilla register). -/
def dataDiagSlot {n : ℕ} (hn : 0 < n) (diagVal : BitString n → ℂ)
    (hdiag : ∀ x, ‖diagVal x‖ = 1) : Slot (n + n) :=
  (Fin.castAdd n ⟨0, hn⟩, fun z =>
    let x := (bitSplit z).1
    diagUnitary2 (diagVal (Function.update x ⟨0, hn⟩ false))
      (diagVal (Function.update x ⟨0, hn⟩ true)) (hdiag _) (hdiag _))

lemma slotMatrix_dataDiagSlot {n : ℕ} (hn : 0 < n) (diagVal : BitString n → ℂ)
    (hdiag : ∀ x, ‖diagVal x‖ = 1) (out inp : BitString (n + n)) :
    slotMatrix (dataDiagSlot hn diagVal hdiag) out inp =
      if out = inp then diagVal (bitSplit inp).1 else 0 := by
  classical
  dsimp only [slotMatrix, dataDiagSlot, diagUnitary2]
  by_cases heq : out = inp
  · subst heq
    rw [if_pos rfl, if_pos (fun _ _ => rfl), Matrix.diagonal_apply_eq]
    have hupd_eq : (bitSplit (Function.update out (Fin.castAdd n ⟨0, hn⟩) false)).1 =
        Function.update (bitSplit out).1 ⟨0, hn⟩ false := by
      ext j
      by_cases hj : j = ⟨0, hn⟩
      · subst hj; simp [bitSplit]
      · have hne : Fin.castAdd n j ≠ Fin.castAdd n ⟨0, hn⟩ := fun h =>
          hj (Fin.ext (by have := congrArg Fin.val h; simpa using this))
        dsimp only [bitSplit]
        rw [Function.update_of_ne hne, Function.update_of_ne hj]
    rw [hupd_eq]
    cases hb : out (Fin.castAdd n ⟨0, hn⟩)
    · simp only [Bool.false_eq_true, ↓reduceIte, Function.update_idem]
      congr 1; ext j; by_cases hj : j = ⟨0, hn⟩
      · subst hj; simpa [bitSplit] using hb.symm
      · simp [hj]
    · simp only [↓reduceIte, Function.update_idem]
      congr 1; ext j; by_cases hj : j = ⟨0, hn⟩
      · subst hj; simpa [bitSplit] using hb.symm
      · simp [hj]
  · rw [if_neg heq]
    split_ifs with hall
    · have h0 : out (Fin.castAdd n ⟨0, hn⟩) ≠ inp (Fin.castAdd n ⟨0, hn⟩) := by
        intro h0; apply heq; ext j
        by_cases hj : j = Fin.castAdd n ⟨0, hn⟩
        · subst hj; exact h0
        · exact hall j hj
      exact Matrix.diagonal_apply_ne _ h0
    · rfl

/-- Helper: fill a skeleton from a concrete slot circuit having the exact same skeleton. -/
lemma exists_filling_of_slotSkeleton_eq {w : ℕ} {skel : SlotSkeleton w} {c : List (Slot w)}
    (h : slotSkeleton c = skel) :
    ∃ F : Filling skel, fillSkeleton skel F = c := by
  subst h
  exact ⟨fillingOfSlotCircuit c, fillSkeleton_fillingOfSlotCircuit c⟩

/-- Helper: for a Hermitian matrix `A`, if `0 ≤ Re ⟨x, A x⟩ ≤ v ‖x‖²` for all `x`, then `‖A‖ ≤ v`. -/
lemma l2_opNorm_le_of_hermitian_quad {α : Type*} [Fintype α] [DecidableEq α]
    {A : Matrix α α ℂ} (hA : A.IsHermitian) {v : ℝ} (hv : 0 ≤ v)
    (hquad : ∀ x : α → ℂ, 0 ≤ (star x ⬝ᵥ (A *ᵥ x)).re ∧
      (star x ⬝ᵥ (A *ᵥ x)).re ≤ v * ∑ i : α, ‖x i‖ ^ 2) :
    ‖A‖ ≤ v := by
  let U : Matrix α α ℂ := hA.eigenvectorUnitary
  let ev : α → ℝ := hA.eigenvalues
  have hU_left : Uᴴ * U = 1 := by
    simpa [U, Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hA.eigenvectorUnitary.2
  have hA_spec : A = U * Matrix.diagonal (fun i => (ev i : ℂ)) * Uᴴ := by
    simpa [U, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose, Function.comp_def] using
      hA.spectral_theorem
  have hA_diag : ‖A‖ = ‖Matrix.diagonal (fun i : α => (ev i : ℂ))‖ := by
    rw [hA_spec, ← Matrix.star_eq_conjTranspose,
      l2_opNorm_mul_unitary_right _ (Unitary.star_mem hA.eigenvectorUnitary.2),
      l2_opNorm_mul_unitary_left hA.eigenvectorUnitary.2]
  rw [hA_diag, l2_opNorm_le_iff hv]
  intro x
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  simp only [Matrix.mulVec_diagonal, norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]
  refine mul_le_mul_of_nonneg_right ?_ (sq_nonneg _)
  -- Show 0 ≤ ev i ≤ v using the i-th eigenvector u_i
  let ui : α → ℂ := fun j => U j i
  have hui_norm : ∑ j : α, ‖ui j‖ ^ 2 = 1 := by
    apply Complex.ofReal_injective
    rw [sum_norm_sq_eq_star_dotProduct ui]
    have hdiag := congrFun (congrFun hU_left i) i
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at hdiag
    simpa [dotProduct, ui] using hdiag
  have hquad_ui : star ui ⬝ᵥ (A *ᵥ ui) = (ev i : ℂ) := by
    have hAui : A *ᵥ ui = (ev i : ℂ) • ui := by
      ext j
      have h1 : A * U = U * Matrix.diagonal (fun k => (ev k : ℂ)) := by
        rw [hA_spec, Matrix.mul_assoc, hU_left, Matrix.mul_one]
      have h2 := congrFun (congrFun h1 j) i
      rw [Matrix.mul_diagonal] at h2
      simpa [Matrix.mulVec, dotProduct, Matrix.mul_apply, ui, mul_comm] using h2
    rw [hAui, dotProduct_smul, smul_eq_mul, ← sum_norm_sq_eq_star_dotProduct ui, hui_norm,
      Complex.ofReal_one, mul_one]
  have hq := hquad ui
  rw [hquad_ui, Complex.ofReal_re, hui_norm, mul_one] at hq
  exact pow_le_pow_left₀ hq.1 hq.2 2

/-- OpenAI Proposition 3.2: Fixed-skeleton pre/post-processing unitaries `P_L, P_R` making the
    bottom-right `stepSize n d × stepSize n d` block of `P_L * U * P_R` have norm `≤ 3 / 4`. -/
theorem exists_contracting_block_prep {n d : ℕ} (hn : 0 < n) (hd2 : 2 ≤ d) (hd : d ≤ 2 ^ n)
    (U : Matrix.unitaryGroup (Fin d) ℂ) :
    ∃ (PL PR : Matrix.unitaryGroup (Fin d) ℂ)
      (FL : Filling (leftPrepSkeleton n d hn hd))
      (FR : Filling (rightPrepSkeleton n d hn hd)),
      (∀ (i : Fin d) (out : BitString (n + n)),
        slotCircuitMatrix (fillSkeleton (leftPrepSkeleton n d hn hd) FL) out
            (bitJoin (natToBitString n i.val) (fun _ => false)) =
          if h : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
              bitStringToNat (fun j => out (Fin.castAdd n j)) < d then
            (PL : Matrix (Fin d) (Fin d) ℂ)
              ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), h.2⟩ i
          else 0) ∧
      (∀ (i : Fin d) (out : BitString (n + n)),
        slotCircuitMatrix (fillSkeleton (rightPrepSkeleton n d hn hd) FR) out
            (bitJoin (natToBitString n i.val) (fun _ => false)) =
          if h : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
              bitStringToNat (fun j => out (Fin.castAdd n j)) < d then
            (PR : Matrix (Fin d) (Fin d) ℂ)
              ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), h.2⟩ i
          else 0) ∧
      ‖blockD (k := d - stepSize n d) (s := stepSize n d)
        (Matrix.reindex (finCongr (by have := stepSize_lt (n := n) hd2; omega))
          (finCongr (by have := stepSize_lt (n := n) hd2; omega))
          ((PL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
            (PR : Matrix (Fin d) (Fin d) ℂ)))‖ ≤ (3 : ℝ) / 4 := by
  classical
  let s := stepSize n d
  have hs_pos : 1 ≤ s := stepSize_pos n d
  have hs_lt : s < d := stepSize_lt hd2
  let k := d - s
  have hks : k + s = d := by omega
  let m := m_log d
  let q := q_pow d
  have hm_le : m ≤ n := m_log_le hd
  have hq_le_d : q ≤ d := q_pow_le (by omega)
  have hq_le_2n : q ≤ 2 ^ n := hq_le_d.trans hd
  have hq_pos : 0 < q := by dsimp [q, q_pow]; positivity
  -- Helper: identity Hadamard-block slots with the same skeleton as `hadamardBlockSlots n m hm_le`
  let idHSlots : List (Slot (n + n)) :=
    List.ofFn fun i : Fin m =>
      (Fin.castAdd n ⟨i.val, lt_of_lt_of_le i.isLt hm_le⟩, fun _ => 1)
  have hidH_mat : slotCircuitMatrix idHSlots = 1 := by
    have hgen : ∀ (l : List (Slot (n + n))), (∀ sl ∈ l, sl.2 = fun _ => 1) →
        slotCircuitMatrix l = 1 := by
      intro l hl
      induction l with
      | nil => rfl
      | cons sl rest ih =>
        rw [slotCircuitMatrix_cons, ih (fun x hx => hl x (List.mem_cons_of_mem _ hx)), Matrix.one_mul]
        have h1 : sl.2 = fun _ => 1 := hl sl (List.mem_cons_self ..)
        ext out inp
        dsimp only [slotMatrix]
        rw [h1, Matrix.one_apply]
        by_cases heq : out = inp
        · subst heq; simp
        · split_ifs with hall
          · simp only [OneMemClass.coe_one, Matrix.one_apply]
            have hne : out sl.1 ≠ inp sl.1 := by
              intro h0; apply heq; ext j; by_cases hj : j = sl.1
              · subst hj; exact h0
              · exact hall j hj
            rw [if_neg hne]
          · rfl
    exact hgen idHSlots fun sl hsl => by
      simp only [idHSlots, List.mem_ofFn] at hsl
      rcases hsl with ⟨i, rfl⟩; rfl
  let idDiagSlot : Slot (n + n) := dataDiagSlot hn (fun _ => 1) (fun _ => by simp)
  have hidDiag_mat : slotMatrix idDiagSlot = 1 := by
    ext out inp
    rw [slotMatrix_dataDiagSlot, Matrix.one_apply]
  -- Helper to lift a permutation `π` of `Fin d` to a permutation of `BitString n` fixing `≥ d`
  let liftPerm (π : Equiv.Perm (Fin d)) : Equiv.Perm (BitString n) :=
    let mid : Equiv.Perm (Fin (2 ^ n)) :=
      { toFun := fun x =>
          if h : x.val < d then ⟨(π ⟨x.val, h⟩).val, lt_of_lt_of_le (π ⟨x.val, h⟩).isLt hd⟩ else x
        invFun := fun x =>
          if h : x.val < d then ⟨(π.symm ⟨x.val, h⟩).val, lt_of_lt_of_le (π.symm ⟨x.val, h⟩).isLt hd⟩ else x
        left_inv := fun x => by
          by_cases h : x.val < d
          · simp [h, (π ⟨x.val, h⟩).isLt]
          · simp [h]
        right_inv := fun x => by
          by_cases h : x.val < d
          · simp [h, (π.symm ⟨x.val, h⟩).isLt]
          · simp [h] }
    ((bitStringEquivFin n).trans mid).trans (bitStringEquivFin n).symm
  have hliftPerm_lt : ∀ (π : Equiv.Perm (Fin d)) (i : Fin d),
      liftPerm π (natToBitString n i.val) = natToBitString n (π i).val := by
    intro π i
    have hi : i.val < 2 ^ n := lt_of_lt_of_le i.isLt hd
    simp only [liftPerm, Equiv.trans_apply, bitStringEquivFin, Equiv.coe_fn_mk,
      Equiv.coe_fn_symm_mk, bitStringToNat_natToBitString hi, i.isLt, ↓reduceDIte]
  -- Helper: permutation matrix for `π : Equiv.Perm (Fin d)`
  let permMat (π : Equiv.Perm (Fin d)) : Matrix.unitaryGroup (Fin d) ℂ :=
    ⟨Matrix.of fun r c => if r = π c then 1 else 0, by
      rw [Matrix.mem_unitaryGroup_iff]
      ext i j
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.one_apply]
      rw [Finset.sum_eq_single (π.symm i)]
      · simp [eq_comm]
      · intro c _ hc
        have hne : i ≠ π c := fun h => hc (by rw [h, Equiv.symm_apply_apply])
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h⟩
  -- Split into Case 1 (`s = 1`) and Case 2 (`s ≥ 2`)
  by_cases hs1 : s = 1
  · -- Case 1: s = 1, pick minimum-magnitude entry in row 0 of U
    have hrow0_sum : ∑ j : Fin d, ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j‖ ^ 2 = 1 := by
      have hUU : (U : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp U.2
      have hdiag := congrFun (congrFun hUU ⟨0, by omega⟩) ⟨0, by omega⟩
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at hdiag
      apply Complex.ofReal_injective
      rw [Complex.ofReal_one, ← hdiag, Complex.ofReal_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_pow]
    obtain ⟨j0, _, hj0⟩ := Finset.exists_min_image Finset.univ
      (fun j : Fin d => ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j‖ ^ 2)
      (by have : Nonempty (Fin d) := ⟨⟨0, by omega⟩⟩; exact Finset.univ_nonempty)
    have hj0_le : ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2 ≤ 1 / (d : ℝ) := by
      have hmul : (d : ℝ) * ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2 ≤ 1 := by
        calc (d : ℝ) * ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2
            = ∑ _j : Fin d, ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2 := by
                rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
          _ ≤ ∑ j : Fin d, ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j‖ ^ 2 :=
                Finset.sum_le_sum fun j _ => hj0 j (Finset.mem_univ j)
          _ = 1 := hrow0_sum
      have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
      exact (le_div_iff₀ hd_pos).mpr (by linarith)
    have hj0_norm : ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ≤ (3 : ℝ) / 4 := by
      have hdR : (2 : ℝ) ≤ (d : ℝ) := by exact_mod_cast hd2
      have hsq : ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2 ≤ ((3 : ℝ) / 4) ^ 2 := by
        have h1 : 1 / (d : ℝ) ≤ 1 / 2 := one_div_le_one_div_of_le (by norm_num) hdR
        linarith
      exact le_of_sq_le_sq hsq (by norm_num)
    let lastIdx : Fin d := ⟨d - 1, by omega⟩
    let πL : Equiv.Perm (Fin d) := Equiv.swap ⟨0, by omega⟩ lastIdx
    let πR : Equiv.Perm (Fin d) := Equiv.swap j0 lastIdx
    obtain ⟨FpL, hFpL⟩ := exists_perm_filling (liftPerm πL)
    obtain ⟨FpR, hFpR⟩ := exists_perm_filling (liftPerm πR)
    let cL : List (Slot (n + n)) := [idDiagSlot] ++ idHSlots ++ fillSkeleton (permSkeleton n) FpL
    let cR : List (Slot (n + n)) := fillSkeleton (permSkeleton n) FpR ++ idHSlots ++ [idDiagSlot]
    have hskelL : slotSkeleton cL = leftPrepSkeleton n d hn hd := by
      simp only [cL, slotSkeleton, List.map_append]
      rw [show (fillSkeleton (permSkeleton n) FpL).map Prod.fst = permSkeleton n from
        slotSkeleton_fillSkeleton _ _]
      simp [idDiagSlot, dataDiagSlot, idHSlots, leftPrepSkeleton, List.map_ofFn, Function.comp_def]
      rfl
    have hskelR : slotSkeleton cR = rightPrepSkeleton n d hn hd := by
      simp only [cR, slotSkeleton, List.map_append]
      rw [show (fillSkeleton (permSkeleton n) FpR).map Prod.fst = permSkeleton n from
        slotSkeleton_fillSkeleton _ _]
      simp [idDiagSlot, dataDiagSlot, idHSlots, rightPrepSkeleton, List.map_ofFn, Function.comp_def]
      rfl
    obtain ⟨FL, hFL⟩ := exists_filling_of_slotSkeleton_eq hskelL
    obtain ⟨FR, hFR⟩ := exists_filling_of_slotSkeleton_eq hskelR
    refine ⟨permMat πL, permMat πR, FL, FR, ?_, ?_, ?_⟩
    · intro i out
      rw [hFL]
      have hmatL : slotCircuitMatrix cL = slotCircuitMatrix (fillSkeleton (permSkeleton n) FpL) := by
        simp [cL, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
          hidH_mat, hidDiag_mat]
      rw [hmatL, hFpL, hliftPerm_lt]
      by_cases hcond : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
          bitStringToNat (fun j => out (Fin.castAdd n j)) < d
      · rw [dif_pos hcond]
        dsimp only [permMat, Matrix.of_apply]
        have hout_eq : out = bitJoin (natToBitString n (πL i).val) (fun _ => false) ↔
            (⟨bitStringToNat (fun j => out (Fin.castAdd n j)), hcond.2⟩ : Fin d) = πL i := by
          constructor
          · intro h; subst h
            apply Fin.ext
            dsimp only
            have h1 : (fun j : Fin n => bitJoin (natToBitString n (πL i).val) (fun _ => false)
                (Fin.castAdd n j)) = natToBitString n (πL i).val := by ext j; simp [bitJoin]
            rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (πL i).isLt hd)]
          · intro h
            have hval : bitStringToNat (fun j => out (Fin.castAdd n j)) = (πL i).val :=
              congrArg Fin.val h
            ext idx; refine Fin.addCases (fun j => ?_) (fun j => ?_) idx
            · simp only [bitJoin, Fin.addCases_left, ← hval]
              exact (congrFun (natToBitString_bitStringToNat (fun j => out (Fin.castAdd n j))) j).symm
            · simp only [bitJoin, Fin.addCases_right, hcond.1 j]
        by_cases heq : out = bitJoin (natToBitString n (πL i).val) (fun _ => false)
        · rw [if_pos heq, if_pos (hout_eq.mp heq)]
        · rw [if_neg heq, if_neg (mt hout_eq.mpr heq)]
      · rw [dif_neg hcond, if_neg]
        intro heq; apply hcond; subst heq
        refine ⟨fun j => by rw [bitJoin, Fin.addCases_right], ?_⟩
        have h1 : (fun j : Fin n => bitJoin (natToBitString n (πL i).val) (fun _ => false)
            (Fin.castAdd n j)) = natToBitString n (πL i).val := by ext j; simp [bitJoin]
        rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (πL i).isLt hd)]
        exact (πL i).isLt
    · intro i out
      rw [hFR]
      have hmatR : slotCircuitMatrix cR = slotCircuitMatrix (fillSkeleton (permSkeleton n) FpR) := by
        simp [cR, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
          hidH_mat, hidDiag_mat]
      rw [hmatR, hFpR, hliftPerm_lt]
      by_cases hcond : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
          bitStringToNat (fun j => out (Fin.castAdd n j)) < d
      · rw [dif_pos hcond]
        dsimp only [permMat, Matrix.of_apply]
        have hout_eq : out = bitJoin (natToBitString n (πR i).val) (fun _ => false) ↔
            (⟨bitStringToNat (fun j => out (Fin.castAdd n j)), hcond.2⟩ : Fin d) = πR i := by
          constructor
          · intro h; subst h
            apply Fin.ext
            dsimp only
            have h1 : (fun j : Fin n => bitJoin (natToBitString n (πR i).val) (fun _ => false)
                (Fin.castAdd n j)) = natToBitString n (πR i).val := by ext j; simp [bitJoin]
            rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (πR i).isLt hd)]
          · intro h
            have hval : bitStringToNat (fun j => out (Fin.castAdd n j)) = (πR i).val :=
              congrArg Fin.val h
            ext idx; refine Fin.addCases (fun j => ?_) (fun j => ?_) idx
            · simp only [bitJoin, Fin.addCases_left, ← hval]
              exact (congrFun (natToBitString_bitStringToNat (fun j => out (Fin.castAdd n j))) j).symm
            · simp only [bitJoin, Fin.addCases_right, hcond.1 j]
        by_cases heq : out = bitJoin (natToBitString n (πR i).val) (fun _ => false)
        · rw [if_pos heq, if_pos (hout_eq.mp heq)]
        · rw [if_neg heq, if_neg (mt hout_eq.mpr heq)]
      · rw [dif_neg hcond, if_neg]
        intro heq; apply hcond; subst heq
        refine ⟨fun j => by rw [bitJoin, Fin.addCases_right], ?_⟩
        have h1 : (fun j : Fin n => bitJoin (natToBitString n (πR i).val) (fun _ => false)
            (Fin.castAdd n j)) = natToBitString n (πR i).val := by ext j; simp [bitJoin]
        rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (πR i).isLt hd)]
        exact (πR i).isLt
    · -- Bound norm of 1x1 blockD
      rw [l2_opNorm_le_iff (by norm_num)]
      intro x
      -- Every element of Fin s has val = 0 since s = 1
      have huniq : ∀ a : Fin s, a = ⟨0, by omega⟩ := fun a => Fin.ext (by have := a.isLt; omega)
      have hentry : ∀ a b : Fin s,
          blockD (k := d - stepSize n d) (s := stepSize n d)
            (Matrix.reindex (finCongr (by have := stepSize_lt (n := n) hd2; omega))
              (finCongr (by have := stepSize_lt (n := n) hd2; omega))
              ((permMat πL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
                (permMat πR : Matrix (Fin d) (Fin d) ℂ))) a b =
          (U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0 := by
        intro a b
        have ha0 : a.val = 0 := by have := a.isLt; omega
        have hb0 : b.val = 0 := by have := b.isLt; omega
        simp only [blockD, Matrix.of_apply, Matrix.reindex_apply, Matrix.submatrix_apply,
          finCongr_symm, finCongr_apply]
        have hidxL : Fin.cast (by have := stepSize_lt (n := n) hd2; omega)
            (Fin.natAdd (d - stepSize n d) a) = lastIdx :=
          Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd, lastIdx]; omega)
        have hidxR : Fin.cast (by have := stepSize_lt (n := n) hd2; omega)
            (Fin.natAdd (d - stepSize n d) b) = lastIdx :=
          Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd, lastIdx]; omega)
        rw [hidxL, hidxR, Matrix.mul_apply]
        rw [Finset.sum_eq_single j0]
        · rw [Matrix.mul_apply, Finset.sum_eq_single ⟨0, by omega⟩]
          · simp [permMat, πL, πR]
          · intro r _ hr
            have hne : lastIdx ≠ πL r := fun h => hr (by
              have := congrArg πL h
              simp only [πL, Equiv.swap_apply_right, Equiv.swap_apply_self] at this
              exact this.symm)
            simp [permMat, hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro c _ hc
          have hne : c ≠ πR lastIdx := by simp [πR, hc]
          simp [permMat, hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      have hsum_x : (∑ a : Fin s, ‖x a‖ ^ 2) = ‖x ⟨0, by omega⟩‖ ^ 2 := by
        rw [Finset.sum_eq_single ⟨0, by omega⟩]
        · intro a _ ha; exact absurd (huniq a) ha
        · intro h; exact absurd (Finset.mem_univ _) h
      have hsum_out : (∑ a : Fin s,
          ‖(blockD (k := d - stepSize n d) (s := stepSize n d)
            (Matrix.reindex (finCongr (by have := stepSize_lt (n := n) hd2; omega))
              (finCongr (by have := stepSize_lt (n := n) hd2; omega))
              ((permMat πL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
                (permMat πR : Matrix (Fin d) (Fin d) ℂ))) *ᵥ x) a‖ ^ 2) =
          ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ j0‖ ^ 2 * ‖x ⟨0, by omega⟩‖ ^ 2 := by
        rw [Finset.sum_eq_single ⟨0, by omega⟩]
        · simp only [Matrix.mulVec, dotProduct]
          rw [Finset.sum_eq_single ⟨0, by omega⟩]
          · rw [hentry, norm_mul, mul_pow]
          · intro b _ hb; exact absurd (huniq b) hb
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro a _ ha; exact absurd (huniq a) ha
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hsum_out, hsum_x]
      exact mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (norm_nonneg _) hj0_norm 2) (sq_nonneg _)
  · -- Case 2: s ≥ 2, so s = q / M_param n and s * M_param n ≤ q
    have hs2 : 2 ≤ s := by omega
    have hs_eq_div : s = q / M_param n := by
      have hgt : 1 < q / M_param n := by
        by_contra hle
        have hle' : q / M_param n ≤ 1 := not_lt.mp hle
        have : s = 1 := by dsimp [s, q, stepSize]; exact max_eq_left hle'
        omega
      dsimp [s, q, stepSize]; exact max_eq_right (le_of_lt hgt)
    have hs_mul_M : s * M_param n ≤ q := by
      rw [hs_eq_div]; exact Nat.div_mul_le_self q (M_param n)
    have hM2 : 2 ≤ M_param n := by
      unfold M_param
      have h1 : 1 ≤ (n + 1) ^ 2 := Nat.one_le_pow 2 (n + 1) (Nat.succ_pos n)
      exact le_trans (by norm_num : 2 ≤ 262144 * 1) (Nat.mul_le_mul_left 262144 h1)
    have h2s_le_q : 2 * s ≤ q := by
      have h1 : s * 2 ≤ s * M_param n := Nat.mul_le_mul_left s hM2
      have h2 : 2 * s ≤ s * M_param n := by rwa [mul_comm s 2] at h1
      exact h2.trans hs_mul_M
    have hs_le_k : s ≤ k := by omega
    have hs_lt_q : s < q := by omega
    -- Define H_q : Matrix (Fin q) (Fin q) ℂ = top-left q × q block of hadamardBlockMatrix n m hm_le
    let Hq : Matrix (Fin q) (Fin q) ℂ :=
      Matrix.of fun a b =>
        ((Real.sqrt 2 : ℂ)⁻¹) ^ m *
          ∏ r : Fin m, if a.val.testBit r.val && b.val.testBit r.val then -1 else 1
    -- Hq is the restriction of hadamardBlockMatrix n m hm_le to `< q`
    have hHq_eq_block : ∀ a b : Fin q,
        hadamardBlockMatrix n m hm_le (natToBitString n a.val) (natToBitString n b.val) = Hq a b := by
      intro a b
      have ha_lt : a.val < 2 ^ m := a.isLt
      have hb_lt : b.val < 2 ^ m := b.isLt
      have ha_low : ∀ j : Fin n, m ≤ j.val → natToBitString n a.val j = false :=
        (bitStringToNat_lt_two_pow_iff hm_le _).mp
          (by rw [bitStringToNat_natToBitString (lt_of_lt_of_le a.isLt hq_le_2n)]; exact ha_lt)
      have hb_low : ∀ j : Fin n, m ≤ j.val → natToBitString n b.val j = false :=
        (bitStringToNat_lt_two_pow_iff hm_le _).mp
          (by rw [bitStringToNat_natToBitString (lt_of_lt_of_le b.isLt hq_le_2n)]; exact hb_lt)
      dsimp only [hadamardBlockMatrix, Matrix.of_apply, Hq]
      rw [if_pos hb_low, if_pos ha_low]
      rfl
    -- Hq is real-symmetric and unitary (inherited from hadamardBlockSlots being unitary!)
    have hHq_symm : ∀ a b : Fin q, Hq a b = Hq b a := by
      intro a b; simp only [Hq, Matrix.of_apply, Bool.and_comm]
    have hHq_conj : ∀ a b : Fin q, star (Hq a b) = Hq a b := by
      intro a b
      simp only [Hq, Matrix.of_apply, star_mul', star_pow, Complex.star_def, star_prod]
      congr 1
      · congr 1; simp [Complex.conj_ofReal]
      · refine Finset.prod_congr rfl fun r _ => ?_
        split_ifs <;> simp
    have hHq_entry_norm_sq : ∀ a b : Fin q, ‖Hq a b‖ ^ 2 = 1 / (q : ℝ) := by
      intro a b
      simp only [Hq, Matrix.of_apply, norm_mul, norm_pow, norm_inv, Complex.norm_real,
        Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg _), norm_prod]
      have hprod1 : (∏ r : Fin m,
          ‖if a.val.testBit r.val && b.val.testBit r.val then (-1 : ℂ) else 1‖) = 1 := by
        refine Finset.prod_eq_one fun r _ => ?_
        split_ifs <;> simp
      rw [hprod1, mul_one, ← pow_mul, mul_comm m 2, pow_mul, inv_pow,
        Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2), inv_pow]
      have hq_cast : ((2 : ℝ) ^ m) = (q : ℝ) := by dsimp [q, q_pow]; push_cast; rfl
      rw [hq_cast, one_div]
    have hHq_unitary : Hq ∈ Matrix.unitaryGroup (Fin q) ℂ := by
      -- Inherit unitarity from `slotCircuitMatrix (hadamardBlockSlots n m hm_le)`
      have hcircU : slotCircuitMatrix (hadamardBlockSlots n m hm_le) ∈
          Matrix.unitaryGroup (BitString (n + n)) ℂ :=
        slotCircuitMatrix_mem_unitaryGroup _
      have hUU : slotCircuitMatrix (hadamardBlockSlots n m hm_le) *
          (slotCircuitMatrix (hadamardBlockSlots n m hm_le))ᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hcircU
      rw [Matrix.mem_unitaryGroup_iff]
      ext a b
      have h1 := congrFun (congrFun hUU
        (bitJoin (natToBitString n a.val) (fun _ => false)))
        (bitJoin (natToBitString n b.val) (fun _ => false))
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at h1
      have h1_rhs : (if bitJoin (natToBitString n a.val) (fun _ : Fin n => false) =
          bitJoin (natToBitString n b.val) (fun _ : Fin n => false) then (1 : ℂ) else 0) =
          if a = b then 1 else 0 := by
        have hiff : bitJoin (natToBitString n a.val) (fun _ : Fin n => false) =
            bitJoin (natToBitString n b.val) (fun _ : Fin n => false) ↔ a = b := by
          constructor
          · intro h
            have h2 := (bitJoin_eq_iff.mp h).1
            exact natToBitString_inj hq_le_2n h2
          · intro h; subst h; rfl
        by_cases hab : a = b
        · rw [if_pos (hiff.mpr hab), if_pos hab]
        · rw [if_neg (mt hiff.mp hab), if_neg hab]
      rw [h1_rhs] at h1
      rw [Matrix.mul_apply, Matrix.one_apply, ← h1]
      symm
      rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun c : Fin q =>
          bitJoin (natToBitString n c.val) (fun _ => false))) (Finset.subset_univ _)]
      · rw [Finset.sum_image]
        · refine Finset.sum_congr rfl fun c _ => ?_
          simp only [slotCircuitMatrix_hadamardBlockSlots, bitSplit_bitJoin, ↓reduceIte,
            hHq_eq_block, Matrix.star_apply, Matrix.conjTranspose_apply]
        · intro c1 _ c2 _ h
          exact natToBitString_inj hq_le_2n (bitJoin_eq_iff.mp h).1
      · intro x _ hx
        rw [slotCircuitMatrix_hadamardBlockSlots, slotCircuitMatrix_hadamardBlockSlots]
        simp only [bitSplit_bitJoin]
        by_cases hx2 : (bitSplit x).2 = fun _ => false
        · by_cases hxlow : bitStringToNat (bitSplit x).1 < q
          · exfalso; apply hx
            rw [Finset.mem_image]
            refine ⟨⟨bitStringToNat (bitSplit x).1, hxlow⟩, Finset.mem_univ _, ?_⟩
            rw [natToBitString_bitStringToNat, ← hx2, bitJoin_bitSplit]
          · have hnot : ¬ ∀ j : Fin n, m ≤ j.val → (bitSplit x).1 j = false :=
              mt (bitStringToNat_lt_two_pow_iff hm_le _).mpr hxlow
            have hne : (bitSplit x).1 ≠ natToBitString n a.val := by
              intro h; apply hxlow; rw [h, bitStringToNat_natToBitString (lt_of_lt_of_le a.isLt hq_le_2n)]
              exact a.isLt
            simp [hx2, hadamardBlockMatrix, hnot, Ne.symm hne]
        · simp [hx2, Ne.symm hx2]
    -- Define `M0 : Matrix (Fin s) (Fin q) ℂ` = first `s` rows of `Hq`
    let M0 : Matrix (Fin s) (Fin q) ℂ :=
      Matrix.of fun a i => Hq ⟨a.val, lt_trans a.isLt hs_lt_q⟩ i
    have hM0_iso : M0 * M0ᴴ = 1 := by
      have hHqU : Hq * Hqᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hHq_unitary
      ext a b
      have h1 := congrFun (congrFun hHqU ⟨a.val, lt_trans a.isLt hs_lt_q⟩)
        ⟨b.val, lt_trans b.isLt hs_lt_q⟩
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, M0,
        Matrix.of_apply] at h1 ⊢
      convert h1 using 1
      by_cases hab : a = b
      · subst hab; simp
      · have hne : (⟨a.val, lt_trans a.isLt hs_lt_q⟩ : Fin q) ≠ ⟨b.val, lt_trans b.isLt hs_lt_q⟩ :=
          fun h => hab (Fin.ext (congrArg (Fin.val : Fin q → ℕ) h))
        simp [hab, hne]
    -- Define `W : Matrix (Fin q) (Fin q) ℂ` = top-left `q × q` submatrix of `U`
    let W : Matrix (Fin q) (Fin q) ℂ :=
      Matrix.of fun i j => (U : Matrix (Fin d) (Fin d) ℂ)
        ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ ⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩
    have hW_norm : ‖W‖ ≤ 1 := by
      rw [l2_opNorm_le_iff zero_le_one]
      intro x
      rw [one_pow, one_mul]
      let xext : Fin d → ℂ := fun j => if h : j.val < q then x ⟨j.val, h⟩ else 0
      have hU_le := (l2_opNorm_le_iff zero_le_one).mp (l2_opNorm_unitary_le_one U.2) xext
      rw [one_pow, one_mul] at hU_le
      have hsum_in : ∑ j : Fin d, ‖xext j‖ ^ 2 = ∑ j : Fin q, ‖x j‖ ^ 2 := by
        rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun j : Fin q =>
            (⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩ : Fin d))) (Finset.subset_univ _)]
        · rw [Finset.sum_image]
          · refine Finset.sum_congr rfl fun j _ => by simp [xext, j.isLt]
          · intro j1 _ j2 _ h; exact Fin.ext (congrArg (Fin.val : Fin d → ℕ) h)
        · intro j _ hj
          have hge : ¬ j.val < q := by
            intro hlt; apply hj; rw [Finset.mem_image]
            exact ⟨⟨j.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩
          simp [xext, hge]
      have hmul_eq : ∀ i : Fin q,
          (W *ᵥ x) i = ((U : Matrix (Fin d) (Fin d) ℂ) *ᵥ xext)
            ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ := by
        intro i
        simp only [Matrix.mulVec, dotProduct, W, Matrix.of_apply]
        symm
        rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun j : Fin q =>
            (⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩ : Fin d))) (Finset.subset_univ _)]
        · rw [Finset.sum_image]
          · refine Finset.sum_congr rfl fun j _ => by simp [xext, j.isLt]
          · intro j1 _ j2 _ h; exact Fin.ext (congrArg (Fin.val : Fin d → ℕ) h)
        · intro j _ hj
          have hge : ¬ j.val < q := by
            intro hlt; apply hj; rw [Finset.mem_image]
            exact ⟨⟨j.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩
          simp [xext, hge]
      have hsum_out : ∑ i : Fin q, ‖(W *ᵥ x) i‖ ^ 2 ≤
          ∑ i : Fin d, ‖((U : Matrix (Fin d) (Fin d) ℂ) *ᵥ xext) i‖ ^ 2 := by
        simp_rw [hmul_eq]
        rw [← Finset.sum_image (f := fun i : Fin d => ‖((U : Matrix (Fin d) (Fin d) ℂ) *ᵥ xext) i‖ ^ 2)
          (g := fun i : Fin q => (⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ : Fin d))
          (fun i1 _ i2 _ h => Fin.ext (congrArg (Fin.val : Fin d → ℕ) h))]
        exact Finset.sum_le_univ_sum_of_nonneg fun _ => sq_nonneg _
      linarith
    have hW_row_sq : ∀ i : Fin q, ∑ j : Fin q, ‖W i j‖ ^ 2 ≤ 1 := by
      intro i
      have hUU : (U : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
        simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp U.2
      have hrow1 : ∑ j : Fin d, ‖(U : Matrix (Fin d) (Fin d) ℂ)
          ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ j‖ ^ 2 = 1 := by
        have hdiag := congrFun (congrFun hUU ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩)
          ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply_eq] at hdiag
        apply Complex.ofReal_injective
        rw [Complex.ofReal_one, ← hdiag, Complex.ofReal_sum]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_pow]
      rw [← hrow1]
      dsimp only [W, Matrix.of_apply]
      rw [← Finset.sum_image (f := fun j : Fin d => ‖(U : Matrix (Fin d) (Fin d) ℂ)
            ⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ j‖ ^ 2)
          (g := fun j : Fin q => (⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩ : Fin d))
          (fun j1 _ j2 _ h => Fin.ext (congrArg (Fin.val : Fin d → ℕ) h))]
      exact Finset.sum_le_univ_sum_of_nonneg fun _ => sq_nonneg _
    -- Step A: Choose ε2 : Fin q → Bool via finite-sum Hoeffding so every entry of
    -- C = W * diag(ε2) * M0ᴴ has ‖C i b‖² ≤ 36 * (n + 1) / q
    let t_hoeff : ℝ := 4 * Real.sqrt ((n + 1 : ℝ) / (q : ℝ))
    have ht_pos : 0 < t_hoeff := by dsimp [t_hoeff]; positivity
    have hσ2_pos : (0 : ℝ) < 1 / (q : ℝ) := by positivity
    have hex_eps2 : ∃ ε2 : Fin q → Bool, ∀ (i : Fin q) (b : Fin s),
        ‖∑ j : Fin q, (if ε2 j then (1 : ℂ) else -1) * (W i j * star (M0 b j))‖ ^ 2 ≤
          36 * ((n + 1 : ℝ) / (q : ℝ)) := by
      let badRe (i : Fin q) (b : Fin s) : Finset (Fin q → Bool) :=
        Finset.univ.filter fun ε =>
          t_hoeff ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).re|
      let badIm (i : Fin q) (b : Fin s) : Finset (Fin q → Bool) :=
        Finset.univ.filter fun ε =>
          t_hoeff ≤ |∑ j : Fin q, (if ε j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).im|
      let badAll : Finset (Fin q → Bool) :=
        Finset.univ.biUnion fun p : Fin q × Fin s => badRe p.1 p.2 ∪ badIm p.1 p.2
      have hbad_card : (badAll.card : ℝ) < (2 ^ q : ℝ) := by
        have h1 : (badAll.card : ℝ) ≤
            ∑ p : Fin q × Fin s, ((badRe p.1 p.2).card + (badIm p.1 p.2).card : ℝ) := by
          have hle1 := Finset.card_biUnion_le (s := (Finset.univ : Finset (Fin q × Fin s)))
            (t := fun p => badRe p.1 p.2 ∪ badIm p.1 p.2)
          have hle2 : (∑ p : Fin q × Fin s, (badRe p.1 p.2 ∪ badIm p.1 p.2).card) ≤
              ∑ p : Fin q × Fin s, ((badRe p.1 p.2).card + (badIm p.1 p.2).card) :=
            Finset.sum_le_sum fun p _ => Finset.card_union_le _ _
          exact_mod_cast hle1.trans hle2
        have hpair : ∀ (i : Fin q) (b : Fin s),
            ((badRe i b).card + (badIm i b).card : ℝ) ≤
              4 * (2 ^ q : ℝ) * Real.exp (-(8 * (n + 1 : ℝ))) := by
          intro i b
          have hsum_sq : ∑ j : Fin q, ‖W i j * star (M0 b j)‖ ^ 2 ≤ 1 / (q : ℝ) := by
            calc ∑ j : Fin q, ‖W i j * star (M0 b j)‖ ^ 2
                = ∑ j : Fin q, ‖W i j‖ ^ 2 * (1 / (q : ℝ)) := by
                    refine Finset.sum_congr rfl fun j _ => ?_
                    rw [norm_mul, mul_pow, Complex.star_def, Complex.norm_conj]
                    congr 1; exact hHq_entry_norm_sq ⟨b.val, lt_trans b.isLt hs_lt_q⟩ j
              _ = (∑ j : Fin q, ‖W i j‖ ^ 2) * (1 / (q : ℝ)) := by rw [← Finset.sum_mul]
              _ ≤ 1 * (1 / (q : ℝ)) := mul_le_mul_of_nonneg_right (hW_row_sq i) (by positivity)
              _ = 1 / (q : ℝ) := one_mul _
          have hsum_re : ∑ j : Fin q, (W i j * star (M0 b j)).re ^ 2 ≤ 1 / (q : ℝ) :=
            (Finset.sum_le_sum fun j _ => by
              have := Complex.abs_re_le_norm (W i j * star (M0 b j))
              have hsq := pow_le_pow_left₀ (abs_nonneg _) this 2
              simpa [sq_abs] using hsq).trans hsum_sq
          have hsum_im : ∑ j : Fin q, (W i j * star (M0 b j)).im ^ 2 ≤ 1 / (q : ℝ) :=
            (Finset.sum_le_sum fun j _ => by
              have := Complex.abs_im_le_norm (W i j * star (M0 b j))
              have hsq := pow_le_pow_left₀ (abs_nonneg _) this 2
              simpa [sq_abs] using hsq).trans hsum_sq
          have hexp_eq : t_hoeff ^ 2 / (2 * (1 / (q : ℝ))) = 8 * (n + 1 : ℝ) := by
            dsimp only [t_hoeff]
            rw [mul_pow, Real.sq_sqrt (by positivity)]
            have hqne : (q : ℝ) ≠ 0 := by positivity
            field_simp [hqne]; ring
          have hre := card_rademacher_abs_ge_le (fun j => (W i j * star (M0 b j)).re)
            hσ2_pos ht_pos hsum_re
          have him := card_rademacher_abs_ge_le (fun j => (W i j * star (M0 b j)).im)
            hσ2_pos ht_pos hsum_im
          rw [hexp_eq] at hre him
          linarith
        have h2 : (badAll.card : ℝ) ≤
            (q : ℝ) * (s : ℝ) * (4 * (2 ^ q : ℝ) * Real.exp (-(8 * (n + 1 : ℝ)))) := by
          calc (badAll.card : ℝ)
              ≤ ∑ p : Fin q × Fin s, ((badRe p.1 p.2).card + (badIm p.1 p.2).card : ℝ) := h1
            _ ≤ ∑ _p : Fin q × Fin s, (4 * (2 ^ q : ℝ) * Real.exp (-(8 * (n + 1 : ℝ)))) :=
                Finset.sum_le_sum fun p _ => hpair p.1 p.2
            _ = (q : ℝ) * (s : ℝ) * (4 * (2 ^ q : ℝ) * Real.exp (-(8 * (n + 1 : ℝ)))) := by
                rw [Finset.sum_const, Finset.card_univ, Fintype.card_prod, Fintype.card_fin,
                  Fintype.card_fin, nsmul_eq_mul]; push_cast; ring
        have hqs_le : 4 * (q : ℝ) * (s : ℝ) ≤ (4 : ℝ) ^ (n + 1) := by
          have hqR : (q : ℝ) ≤ (2 : ℝ) ^ n := by exact_mod_cast hq_le_2n
          have hsR : (s : ℝ) ≤ (2 : ℝ) ^ n := by exact_mod_cast (le_of_lt hs_lt_q).trans hq_le_2n
          calc 4 * (q : ℝ) * (s : ℝ) ≤ 4 * (2 : ℝ) ^ n * (2 : ℝ) ^ n := by nlinarith
            _ = 4 * ((2 : ℝ) ^ n * (2 : ℝ) ^ n) := by ring
            _ = 4 * (2 * 2 : ℝ) ^ n := by rw [← mul_pow]
            _ = (4 : ℝ) ^ (n + 1) := by norm_num; rw [pow_succ']
        have hexp_lt : (4 : ℝ) ^ (n + 1) * Real.exp (-(8 * (n + 1 : ℝ))) < 1 := by
          have he2 : (2 : ℝ) ≤ Real.exp 1 := by linarith [Real.add_one_le_exp (1 : ℝ)]
          have he8 : (256 : ℝ) ≤ Real.exp 8 := by
            have h1 : (2 : ℝ) ^ 8 ≤ (Real.exp 1) ^ 8 := pow_le_pow_left₀ (by norm_num) he2 8
            rw [← Real.exp_nat_mul] at h1
            norm_num at h1; exact h1
          have hpow : (4 : ℝ) ^ (n + 1) < (Real.exp 8) ^ (n + 1) :=
            pow_lt_pow_left₀ (by linarith) (by norm_num) (Nat.succ_ne_zero n)
          rw [← Real.exp_nat_mul] at hpow
          have hmul_eq : ((n + 1 : ℕ) : ℝ) * 8 = 8 * (n + 1 : ℝ) := by push_cast; ring
          rw [hmul_eq] at hpow
          rw [Real.exp_neg, ← div_eq_mul_inv, div_lt_one (Real.exp_pos _)]
          exact hpow
        calc (badAll.card : ℝ)
            ≤ (4 * (q : ℝ) * (s : ℝ)) * Real.exp (-(8 * (n + 1 : ℝ))) * (2 ^ q : ℝ) := by linarith
          _ ≤ (4 : ℝ) ^ (n + 1) * Real.exp (-(8 * (n + 1 : ℝ))) * (2 ^ q : ℝ) := by
              refine mul_le_mul_of_nonneg_right ?_ (by positivity)
              exact mul_le_mul_of_nonneg_right hqs_le (Real.exp_pos _).le
          _ < 1 * (2 ^ q : ℝ) := mul_lt_mul_of_pos_right hexp_lt (by positivity)
          _ = (2 ^ q : ℝ) := one_mul _
      have hcard_lt_univ : badAll.card < (Finset.univ : Finset (Fin q → Bool)).card := by
        have huniv : ((Finset.univ : Finset (Fin q → Bool)).card : ℝ) = (2 ^ q : ℝ) := by
          simp
        exact_mod_cast (huniv.symm ▸ hbad_card)
      have hnonempty : (Finset.univ \ badAll).Nonempty := by
        rw [Finset.nonempty_iff_ne_empty]
        intro hemp
        have hsub : (Finset.univ : Finset (Fin q → Bool)) ⊆ badAll := Finset.sdiff_eq_empty_iff_subset.mp hemp
        have := Finset.card_le_card hsub
        omega
      obtain ⟨ε2, hε2⟩ := hnonempty
      have hnotbad : ε2 ∉ badAll := (Finset.mem_sdiff.mp hε2).2
      refine ⟨ε2, fun i b => ?_⟩
      have hnot_re : ε2 ∉ badRe i b := fun h => hnotbad
        (Finset.mem_biUnion.mpr ⟨(i, b), Finset.mem_univ _, Finset.mem_union_left _ h⟩)
      have hnot_im : ε2 ∉ badIm i b := fun h => hnotbad
        (Finset.mem_biUnion.mpr ⟨(i, b), Finset.mem_univ _, Finset.mem_union_right _ h⟩)
      have hre_lt : |∑ j : Fin q, (if ε2 j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).re| < t_hoeff := by
        simpa [badRe] using hnot_re
      have him_lt : |∑ j : Fin q, (if ε2 j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).im| < t_hoeff := by
        simpa [badIm] using hnot_im
      let z : ℂ := ∑ j : Fin q, (if ε2 j then (1 : ℂ) else -1) * (W i j * star (M0 b j))
      have hz_re : z.re = ∑ j : Fin q, (if ε2 j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).re := by
        simp only [z, Complex.re_sum]
        refine Finset.sum_congr rfl fun j _ => ?_
        cases ε2 j <;> simp
      have hz_im : z.im = ∑ j : Fin q, (if ε2 j then (1 : ℝ) else -1) * (W i j * star (M0 b j)).im := by
        simp only [z, Complex.im_sum]
        refine Finset.sum_congr rfl fun j _ => ?_
        cases ε2 j <;> simp
      have hz_sq : ‖z‖ ^ 2 = z.re ^ 2 + z.im ^ 2 := by
        rw [← Complex.normSq_eq_norm_sq, Complex.normSq_apply]; ring
      have hre_sq : z.re ^ 2 ≤ t_hoeff ^ 2 := by
        rw [hz_re, ← sq_abs]; exact pow_le_pow_left₀ (abs_nonneg _) hre_lt.le 2
      have him_sq : z.im ^ 2 ≤ t_hoeff ^ 2 := by
        rw [hz_im, ← sq_abs]; exact pow_le_pow_left₀ (abs_nonneg _) him_lt.le 2
      have ht_sq : t_hoeff ^ 2 = 16 * ((n + 1 : ℝ) / (q : ℝ)) := by
        dsimp only [t_hoeff]; rw [mul_pow, Real.sq_sqrt (by positivity)]; ring
      have hnn : 0 ≤ (n + 1 : ℝ) / (q : ℝ) := by positivity
      linarith
    obtain ⟨ε2, hε2⟩ := hex_eps2
    -- Define `C : Matrix (Fin q) (Fin s) ℂ := W * diag(ε2) * M0ᴴ`
    let diag2 : Matrix (Fin q) (Fin q) ℂ := Matrix.diagonal fun j => if ε2 j then 1 else -1
    let C : Matrix (Fin q) (Fin s) ℂ := W * diag2 * M0ᴴ
    have hC_entry_sq : ∀ (i : Fin q) (b : Fin s), ‖C i b‖ ^ 2 ≤ 36 * ((n + 1 : ℝ) / (q : ℝ)) := by
      intro i b
      have hCeq : C i b = ∑ j : Fin q, (if ε2 j then (1 : ℂ) else -1) * (W i j * star (M0 b j)) := by
        dsimp only [C]
        rw [Matrix.mul_apply]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Matrix.mul_diagonal, Matrix.conjTranspose_apply]
        ring
      rw [hCeq]; exact hε2 i b
    have hC_norm : ‖C‖ ≤ 1 := by
      have hd2_U : diag2 ∈ Matrix.unitaryGroup (Fin q) ℂ := by
        rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose]
        ext i j
        simp only [diag2, Matrix.diagonal_conjTranspose, Matrix.diagonal_mul_diagonal,
          Matrix.diagonal_apply, Matrix.one_apply, Pi.star_apply]
        by_cases hij : i = j
        · subst hij; simp only [↓reduceIte]; cases ε2 i <;> simp
        · simp [hij]
      have hM0H_norm : ‖M0ᴴ‖ ≤ 1 := by
        rw [Matrix.l2_opNorm_conjTranspose]
        have : M0ᴴᴴ * M0ᴴ = 1 := by rw [Matrix.conjTranspose_conjTranspose]; exact hM0_iso
        rw [← Matrix.l2_opNorm_conjTranspose]
        exact l2_opNorm_isometry_le_one this
      calc ‖W * diag2 * M0ᴴ‖
          ≤ ‖W * diag2‖ * ‖M0ᴴ‖ := Matrix.l2_opNorm_mul _ _
        _ = ‖W‖ * ‖M0ᴴ‖ := by rw [l2_opNorm_mul_unitary_right W hd2_U]
        _ ≤ 1 * 1 := mul_le_mul hW_norm hM0H_norm (norm_nonneg _) zero_le_one
        _ = 1 := mul_one _
    -- Step B: Apply Lemma 3.1 to Hermitian dilations `L i` on `Fin s ⊕ Fin s`
    let R_mat (i : Fin q) : Matrix (Fin s) (Fin s) ℂ := Matrix.of fun a b => M0 a i * C i b
    let L_mat (i : Fin q) : Matrix (Fin s ⊕ Fin s) (Fin s ⊕ Fin s) ℂ :=
      Matrix.of fun p1 p2 =>
        match p1, p2 with
        | Sum.inl a, Sum.inr b => R_mat i a b
        | Sum.inr a, Sum.inl b => (R_mat i)ᴴ a b
        | _, _ => 0
    have hL_herm : ∀ i : Fin q, (L_mat i).IsHermitian := by
      intro i
      rw [Matrix.IsHermitian]
      ext p1 p2
      cases p1 <;> cases p2 <;> simp [L_mat, Matrix.conjTranspose_apply]
    let v_bound : ℝ := 36 * (s : ℝ) * ((n + 1 : ℝ) / (q : ℝ))
    have hv_nn : 0 ≤ v_bound := by dsimp [v_bound]; positivity
    -- Bound ‖∑ i, L_mat i * L_mat i‖ ≤ v_bound
    have hL_var : ‖∑ i : Fin q, L_mat i * L_mat i‖ ≤ v_bound := by
      -- First compute the two diagonal blocks: A1 = ∑ i, R_mat i * (R_mat i)ᴴ, A2 = ∑ i, (R_mat i)ᴴ * R_mat i
      let A1 : Matrix (Fin s) (Fin s) ℂ := ∑ i : Fin q, R_mat i * (R_mat i)ᴴ
      let A2 : Matrix (Fin s) (Fin s) ℂ := ∑ i : Fin q, (R_mat i)ᴴ * R_mat i
      have hA1_herm : A1.IsHermitian := by
        rw [Matrix.IsHermitian, Matrix.conjTranspose_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose]
      have hA1_norm : ‖A1‖ ≤ v_bound := by
        refine l2_opNorm_le_of_hermitian_quad hA1_herm hv_nn fun x => ?_
        have hquad_eq : (star x ⬝ᵥ (A1 *ᵥ x)) =
            ∑ i : Fin q,
              ((∑ b : Fin s, ‖C i b‖ ^ 2 : ℝ) : ℂ) *
                ((‖(M0ᴴ *ᵥ x) i‖ ^ 2 : ℝ) : ℂ) := by
          simp only [A1, Matrix.sum_mulVec, dotProduct_sum]
          refine Finset.sum_congr rfl fun i _ => ?_
          have hRi : star x ⬝ᵥ ((R_mat i * (R_mat i)ᴴ) *ᵥ x) =
              ∑ b : Fin s, ((‖((R_mat i)ᴴ *ᵥ x) b‖ ^ 2 : ℝ) : ℂ) := by
            rw [← Complex.ofReal_sum, sum_norm_sq_eq_star_dotProduct ((R_mat i)ᴴ *ᵥ x),
              Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose, Matrix.dotProduct_mulVec,
              Matrix.dotProduct_mulVec, ← Matrix.vecMul_vecMul]
          rw [hRi]
          have hent : ∀ b : Fin s, ‖((R_mat i)ᴴ *ᵥ x) b‖ ^ 2 =
              ‖C i b‖ ^ 2 * ‖(M0ᴴ *ᵥ x) i‖ ^ 2 := by
            intro b
            have hv : ((R_mat i)ᴴ *ᵥ x) b = star (C i b) * (M0ᴴ *ᵥ x) i := by
              simp only [Matrix.mulVec, dotProduct, Matrix.conjTranspose_apply, R_mat, Matrix.of_apply,
                star_mul', Finset.mul_sum]
              refine Finset.sum_congr rfl fun a _ => by ring
            rw [hv, norm_mul, mul_pow, Complex.star_def, Complex.norm_conj]
          simp_rw [hent, Complex.ofReal_mul, ← Finset.sum_mul, Complex.ofReal_sum]
        rw [hquad_eq, Complex.re_sum]
        simp only [← Complex.ofReal_mul, Complex.ofReal_re]
        constructor
        · exact Finset.sum_nonneg fun i _ =>
            mul_nonneg (Finset.sum_nonneg fun b _ => sq_nonneg _) (sq_nonneg _)
        · calc ∑ i : Fin q, (∑ b : Fin s, ‖C i b‖ ^ 2) * ‖(M0ᴴ *ᵥ x) i‖ ^ 2
              ≤ ∑ i : Fin q, v_bound * ‖(M0ᴴ *ᵥ x) i‖ ^ 2 := by
                refine Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right ?_ (sq_nonneg _)
                calc ∑ b : Fin s, ‖C i b‖ ^ 2
                    ≤ ∑ _b : Fin s, (36 * ((n + 1 : ℝ) / (q : ℝ))) :=
                      Finset.sum_le_sum fun b _ => hC_entry_sq i b
                  _ = v_bound := by
                      rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
                      dsimp [v_bound]; ring
            _ = v_bound * ∑ i : Fin q, ‖(M0ᴴ *ᵥ x) i‖ ^ 2 := by rw [← Finset.mul_sum]
            _ = v_bound * ∑ a : Fin s, ‖x a‖ ^ 2 := by
                congr 1
                have hM0H_iso : M0ᴴᴴ * M0ᴴ = 1 := by
                  rw [Matrix.conjTranspose_conjTranspose]; exact hM0_iso
                exact l2_opNorm_isometry_mul_vec_sq hM0H_iso x
      have hA2_eq : A2 = (((s : ℝ) / (q : ℝ) : ℝ) : ℂ) • (Cᴴ * C) := by
        ext b1 b2
        simp only [A2, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
          R_mat, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul, Finset.mul_sum]
        rw [Finset.sum_comm]
        -- Wait: LHS is ∑ i : Fin q, ∑ a : Fin s, star (M0 a i * C i b1) * (M0 a i * C i b2)
        -- = ∑ i : Fin q, (∑ a : Fin s, star (M0 a i) * M0 a i) * (star (C i b1) * C i b2)
        -- Let's simplify cleanly without sum_comm
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hcol_sq : (∑ a : Fin s, star (M0 a i) * M0 a i) = (((s : ℝ) / (q : ℝ) : ℝ) : ℂ) := by
          have hterm : ∀ a : Fin s, star (M0 a i) * M0 a i = ((1 / (q : ℝ) : ℝ) : ℂ) := by
            intro a
            rw [Complex.star_def, Complex.conj_mul', ← Complex.ofReal_pow,
              show ‖M0 a i‖ ^ 2 = 1 / (q : ℝ) from hHq_entry_norm_sq ⟨a.val, lt_trans a.isLt hs_lt_q⟩ i]
          simp_rw [hterm]
          rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
          push_cast; ring
        calc ∑ a : Fin s, star (M0 a i * C i b1) * (M0 a i * C i b2)
            = (∑ a : Fin s, star (M0 a i) * M0 a i) * (star (C i b1) * C i b2) := by
                rw [Finset.sum_mul]
                refine Finset.sum_congr rfl fun a _ => by rw [star_mul']; ring
          _ = (((s : ℝ) / (q : ℝ) : ℝ) : ℂ) * (star (C i b1) * C i b2) := by rw [hcol_sq]
      have hA2_norm : ‖A2‖ ≤ v_bound := by
        rw [hA2_eq, norm_smul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
        have hCHC : ‖Cᴴ * C‖ ≤ 1 :=
          (Matrix.l2_opNorm_mul Cᴴ C).trans (by
            rw [Matrix.l2_opNorm_conjTranspose]
            simpa using mul_le_mul hC_norm hC_norm (norm_nonneg _) zero_le_one)
        calc (s : ℝ) / (q : ℝ) * ‖Cᴴ * C‖ ≤ (s : ℝ) / (q : ℝ) * 1 :=
              mul_le_mul_of_nonneg_left hCHC (by positivity)
          _ = (s : ℝ) / (q : ℝ) := mul_one _
          _ ≤ v_bound := by
              dsimp only [v_bound]
              have h1 : (1 : ℝ) ≤ 36 * (n + 1 : ℝ) := by
                have : (0 : ℝ) ≤ (n : ℝ) := Nat.cast_nonneg n
                linarith
              have hsq : 0 ≤ (s : ℝ) / (q : ℝ) := by positivity
              calc (s : ℝ) / (q : ℝ) = 1 * ((s : ℝ) / (q : ℝ)) := (one_mul _).symm
                _ ≤ (36 * (n + 1 : ℝ)) * ((s : ℝ) / (q : ℝ)) := mul_le_mul_of_nonneg_right h1 hsq
                _ = 36 * (s : ℝ) * ((n + 1 : ℝ) / (q : ℝ)) := by ring
      -- Show ∑ i, L_mat i * L_mat i is block-diagonal with blocks A1, A2
      have hLsq : ∀ p1 p2 : Fin s ⊕ Fin s,
          (∑ i : Fin q, L_mat i * L_mat i) p1 p2 =
            match p1, p2 with
            | Sum.inl a, Sum.inl b => A1 a b
            | Sum.inr a, Sum.inr b => A2 a b
            | _, _ => 0 := by
        intro p1 p2
        simp only [Matrix.sum_apply, Matrix.mul_apply, Fintype.sum_sum_type, L_mat, Matrix.of_apply,
          A1, A2]
        cases p1 <;> cases p2 <;> simp
      rw [l2_opNorm_le_iff hv_nn]
      intro x
      rw [Fintype.sum_sum_type, Fintype.sum_sum_type, mul_add]
      have hmul_l : ∀ a : Fin s,
          ((∑ i : Fin q, L_mat i * L_mat i) *ᵥ x) (Sum.inl a) =
            (A1 *ᵥ (fun b => x (Sum.inl b))) a := by
        intro a
        simp only [Matrix.mulVec, dotProduct, Fintype.sum_sum_type, hLsq]
        simp
      have hmul_r : ∀ a : Fin s,
          ((∑ i : Fin q, L_mat i * L_mat i) *ᵥ x) (Sum.inr a) =
            (A2 *ᵥ (fun b => x (Sum.inr b))) a := by
        intro a
        simp only [Matrix.mulVec, dotProduct, Fintype.sum_sum_type, hLsq]
        simp
      simp_rw [hmul_l, hmul_r]
      exact add_le_add
        ((l2_opNorm_le_iff hv_nn).mp hA1_norm (fun b => x (Sum.inl b)))
        ((l2_opNorm_le_iff hv_nn).mp hA2_norm (fun b => x (Sum.inr b)))
    -- Invoke Lemma 3.1 with `a = n + 1`!
    have hNonempty : Nonempty (Fin s ⊕ Fin s) := ⟨Sum.inl ⟨0, by omega⟩⟩
    obtain ⟨ε1, hε1⟩ := matrix_rademacher_sign_exists (a := n + 1) (by omega) L_mat hL_herm hv_nn hL_var
    -- Bound RHS of Lemma 3.1 by 3 / 4
    have hRHS_le : 2 * (Fintype.card (Fin s ⊕ Fin s) : ℝ) ^ (1 / (2 * (n + 1 : ℕ) : ℝ)) *
        Real.sqrt (((2 * (n + 1 : ℕ) : ℝ) - 1) * v_bound) ≤ (3 : ℝ) / 4 := by
      have hcard_le : (Fintype.card (Fin s ⊕ Fin s) : ℝ) ≤ (2 : ℝ) ^ (n + 1) := by
        have h2s : 2 * s ≤ 2 ^ (n + 1) := by
          have : s ≤ 2 ^ n := (le_of_lt hs_lt_q).trans hq_le_2n
          rw [pow_succ']; omega
        simp only [Fintype.card_sum, Fintype.card_fin]
        have : s + s = 2 * s := by ring
        rw [this]; exact_mod_cast h2s
      have hpow_le : (Fintype.card (Fin s ⊕ Fin s) : ℝ) ^ (1 / (2 * (n + 1 : ℕ) : ℝ)) ≤ 2 := by
        calc (Fintype.card (Fin s ⊕ Fin s) : ℝ) ^ (1 / (2 * (n + 1 : ℕ) : ℝ))
            ≤ ((2 : ℝ) ^ (n + 1)) ^ (1 / (2 * (n + 1 : ℕ) : ℝ)) :=
              Real.rpow_le_rpow (Nat.cast_nonneg _) hcard_le (by positivity)
          _ = (2 : ℝ) ^ (((n + 1 : ℕ) : ℝ) * (1 / (2 * (n + 1 : ℕ) : ℝ))) := by
              rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]
          _ = (2 : ℝ) ^ (1 / 2 : ℝ) := by
              congr 1
              have hne : ((n + 1 : ℕ) : ℝ) ≠ 0 := by positivity
              push_cast; field_simp
          _ ≤ (2 : ℝ) ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_le (by norm_num) (by norm_num)
          _ = 2 := Real.rpow_one 2
      have hsq_le : ((2 * (n + 1 : ℕ) : ℝ) - 1) * v_bound ≤ ((1 : ℝ) / 16) ^ 2 := by
        have hM_real : (s : ℝ) * (262144 * ((n + 1 : ℝ) ^ 2)) ≤ (q : ℝ) := by
          have := hs_mul_M
          unfold M_param at this
          exact_mod_cast this
        have h1 : ((2 * (n + 1 : ℕ) : ℝ) - 1) * v_bound ≤
            72 * (s : ℝ) * (n + 1 : ℝ) ^ 2 / (q : ℝ) := by
          dsimp only [v_bound]
          have hle1 : ((2 * (n + 1 : ℕ) : ℝ) - 1) ≤ 2 * (n + 1 : ℝ) := by push_cast; linarith
          calc ((2 * (n + 1 : ℕ) : ℝ) - 1) * (36 * (s : ℝ) * ((n + 1 : ℝ) / (q : ℝ)))
              ≤ (2 * (n + 1 : ℝ)) * (36 * (s : ℝ) * ((n + 1 : ℝ) / (q : ℝ))) :=
                mul_le_mul_of_nonneg_right hle1 (by positivity)
            _ = 72 * (s : ℝ) * (n + 1 : ℝ) ^ 2 / (q : ℝ) := by ring
        have h2 : 72 * (s : ℝ) * (n + 1 : ℝ) ^ 2 / (q : ℝ) ≤ ((1 : ℝ) / 16) ^ 2 := by
          rw [div_le_iff₀ (by positivity : (0 : ℝ) < (q : ℝ))]
          nlinarith
        exact h1.trans h2
      have hsqrt_le : Real.sqrt (((2 * (n + 1 : ℕ) : ℝ) - 1) * v_bound) ≤ (1 : ℝ) / 16 := by
        rw [show (1 : ℝ) / 16 = Real.sqrt (((1 : ℝ) / 16) ^ 2) by
          rw [Real.sqrt_sq (by norm_num)]]
        exact Real.sqrt_le_sqrt hsq_le
      have h1 : 2 * (Fintype.card (Fin s ⊕ Fin s) : ℝ) ^ (1 / (2 * (n + 1 : ℕ) : ℝ)) ≤ 4 := by linarith
      calc 2 * (Fintype.card (Fin s ⊕ Fin s) : ℝ) ^ (1 / (2 * (n + 1 : ℕ) : ℝ)) *
            Real.sqrt (((2 * (n + 1 : ℕ) : ℝ) - 1) * v_bound)
          ≤ 4 * ((1 : ℝ) / 16) := mul_le_mul h1 hsqrt_le (Real.sqrt_nonneg _) (by norm_num)
        _ ≤ (3 : ℝ) / 4 := by norm_num
    -- Extract norm bound on `D_mat := M0 * diag(ε1) * C = ∑ i, sign(ε1 i) • R_mat i`
    let diag1 : Matrix (Fin q) (Fin q) ℂ := Matrix.diagonal fun i => if ε1 i then 1 else -1
    let D_mat : Matrix (Fin s) (Fin s) ℂ := M0 * diag1 * C
    have hD_norm : ‖D_mat‖ ≤ (3 : ℝ) / 4 := by
      have hD_eq : D_mat = ∑ i : Fin q, (if ε1 i then (1 : ℂ) else -1) • R_mat i := by
        ext a b
        dsimp only [D_mat]
        rw [Matrix.mul_apply]
        simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, R_mat, Matrix.of_apply]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Matrix.mul_diagonal]; ring
      have hD_le_L : ‖D_mat‖ ≤ ‖∑ i : Fin q, (if ε1 i then (1 : ℂ) else -1) • L_mat i‖ := by
        let SL := ∑ i : Fin q, (if ε1 i then (1 : ℂ) else -1) • L_mat i
        rw [l2_opNorm_le_iff (norm_nonneg SL)]
        intro x
        let xext : Fin s ⊕ Fin s → ℂ := fun p => match p with | Sum.inl _ => 0 | Sum.inr b => x b
        have hL_le := (l2_opNorm_le_iff (norm_nonneg SL)).mp (le_refl ‖SL‖) xext
        have hsum_in : ∑ p : Fin s ⊕ Fin s, ‖xext p‖ ^ 2 = ∑ b : Fin s, ‖x b‖ ^ 2 := by
          rw [Fintype.sum_sum_type]; simp [xext]
        have hmul_l : ∀ a : Fin s,
            ((∑ i : Fin q, (if ε1 i then (1 : ℂ) else -1) • L_mat i) *ᵥ xext) (Sum.inl a) =
              (D_mat *ᵥ x) a := by
          intro a
          rw [hD_eq]
          simp only [Matrix.mulVec, dotProduct, Fintype.sum_sum_type, Matrix.sum_apply,
            Matrix.smul_apply, smul_eq_mul, L_mat, Matrix.of_apply, xext, mul_zero,
            Finset.sum_const_zero, zero_add]
        have hsum_out : ∑ a : Fin s, ‖(D_mat *ᵥ x) a‖ ^ 2 ≤
            ∑ p : Fin s ⊕ Fin s, ‖(SL *ᵥ xext) p‖ ^ 2 := by
          rw [Fintype.sum_sum_type]
          simp_rw [show ∀ a, (SL *ᵥ xext) (Sum.inl a) = (D_mat *ᵥ x) a from hmul_l]
          linarith [Finset.sum_nonneg (s := (Finset.univ : Finset (Fin s)))
            (f := fun b => ‖(SL *ᵥ xext) (Sum.inr b)‖ ^ 2)
            (fun _ _ => sq_nonneg _)]
        exact hsum_out.trans (by simpa [hsum_in] using hL_le)
      exact hD_le_L.trans (hε1.trans hRHS_le)
    -- Construct the shift permutation `π_shift : Equiv.Perm (Fin d)` swapping `{0..s-1}` with `{k..d-1}`
    let π_shiftFun : Fin d → Fin d := fun idx =>
      if h1 : idx.val < s then ⟨k + idx.val, by omega⟩
      else if h2 : k ≤ idx.val then ⟨idx.val - k, by omega⟩
      else idx
    have hπ_invol : Function.Involutive π_shiftFun := by
      intro idx
      dsimp only [π_shiftFun]
      by_cases h1 : idx.val < s
      · rw [dif_pos h1]
        have hn1 : ¬ k + idx.val < s := by omega
        have hge : k ≤ k + idx.val := by omega
        rw [dif_neg hn1, dif_pos hge]
        exact Fin.ext (by simp)
      · by_cases h2 : k ≤ idx.val
        · rw [dif_neg h1, dif_pos h2]
          have hlt : idx.val - k < s := by omega
          rw [dif_pos hlt]
          exact Fin.ext (by simp; omega)
        · rw [dif_neg h1, dif_neg h2, dif_neg h1, dif_neg h2]
    let π_shift : Equiv.Perm (Fin d) := hπ_invol.toPerm
    -- Define `Hd_mat : Matrix.unitaryGroup (Fin d) ℂ` = `Hq ⊕ I_{d-q}`
    let Hd_mat : Matrix.unitaryGroup (Fin d) ℂ :=
      ⟨Matrix.of fun i j =>
        if hi : i.val < q then
          if hj : j.val < q then Hq ⟨i.val, hi⟩ ⟨j.val, hj⟩ else 0
        else if i = j then 1 else 0, by
        have hHqU : Hq * Hqᴴ = 1 := by
          simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hHq_unitary
        rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose]
        ext i j
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.one_apply]
        by_cases hi : i.val < q
        · by_cases hj : j.val < q
          · have h1 := congrFun (congrFun hHqU ⟨i.val, hi⟩) ⟨j.val, hj⟩
            simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at h1
            have hsum_eq :
                (∑ x : Fin d, (if hx : x.val < q then Hq ⟨i.val, hi⟩ ⟨x.val, hx⟩ else 0) *
                  star (if hx : x.val < q then Hq ⟨j.val, hj⟩ ⟨x.val, hx⟩ else 0)) =
                ∑ x : Fin q, Hq ⟨i.val, hi⟩ x * star (Hq ⟨j.val, hj⟩ x) := by
              rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun x : Fin q =>
                  (⟨x.val, lt_of_lt_of_le x.isLt hq_le_d⟩ : Fin d))) (Finset.subset_univ _)]
              · rw [Finset.sum_image]
                · refine Finset.sum_congr rfl fun x _ => by simp [x.isLt]
                · intro x1 _ x2 _ h; exact Fin.ext (congrArg (Fin.val : Fin d → ℕ) h)
              · intro x _ hx
                have hge : ¬ x.val < q := fun hlt => hx (Finset.mem_image.mpr
                  ⟨⟨x.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩)
                simp [hge]
            simp only [hi, hj, ↓reduceDIte]
            rw [hsum_eq, h1]
            by_cases hij : i = j
            · subst hij; simp
            · have hne : (⟨i.val, hi⟩ : Fin q) ≠ ⟨j.val, hj⟩ :=
                fun h => hij (Fin.ext (congrArg (Fin.val : Fin q → ℕ) h))
              simp [hij, hne]
          · simp only [hi, hj, ↓reduceDIte]
            have hne : i ≠ j := fun h => hj (h ▸ hi)
            rw [if_neg hne]
            refine Finset.sum_eq_zero fun x _ => ?_
            by_cases hx : x.val < q
            · have hne2 : j ≠ x := fun h => hj (h ▸ hx)
              simp [hx, hne2]
            · simp [hx]
        · simp only [hi, ↓reduceDIte]
          rw [Finset.sum_eq_single i]
          · simp only [↓reduceIte, one_mul]
            by_cases hj : j.val < q
            · have hne : i ≠ j := fun h => hi (h.symm ▸ hj)
              simp [hj, hi, hne]
            · simp only [hj, ↓reduceDIte]
              by_cases hij : i = j
              · subst hij; simp
              · simp [hij, Ne.symm hij]
          · intro x _ hxi; simp [Ne.symm hxi]
          · intro h; exact absurd (Finset.mem_univ _) h⟩
    -- Define diagonal unitaries `D1_mat, D2_mat : Matrix.unitaryGroup (Fin d) ℂ`
    let mkDiagD (ε : Fin q → Bool) : Matrix.unitaryGroup (Fin d) ℂ :=
      ⟨Matrix.diagonal fun i => if h : i.val < q then (if ε ⟨i.val, h⟩ then 1 else -1) else 1, by
        rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose]
        ext i j
        simp only [Matrix.diagonal_conjTranspose, Matrix.diagonal_mul_diagonal,
          Matrix.diagonal_apply, Matrix.one_apply, Pi.star_apply]
        by_cases hij : i = j
        · subst hij
          simp only [↓reduceIte]
          by_cases hq' : i.val < q
          · simp only [hq', ↓reduceDIte]; cases ε ⟨i.val, hq'⟩ <;> simp
          · simp [hq']
        · simp [hij]⟩
    let D1_mat := mkDiagD ε1
    let D2_mat := mkDiagD ε2
    let PL : Matrix.unitaryGroup (Fin d) ℂ := permMat π_shift * Hd_mat * D1_mat
    let PR : Matrix.unitaryGroup (Fin d) ℂ := D2_mat * Hd_mat * permMat π_shift
    -- Construct fixed-skeleton fillings for PL and PR
    let diagVal1 : BitString n → ℂ := fun x =>
      if h : bitStringToNat x < q then (if ε1 ⟨bitStringToNat x, h⟩ then 1 else -1) else 1
    let diagVal2 : BitString n → ℂ := fun x =>
      if h : bitStringToNat x < q then (if ε2 ⟨bitStringToNat x, h⟩ then 1 else -1) else 1
    have hdiagVal1 : ∀ x, ‖diagVal1 x‖ = 1 := fun x => by
      dsimp only [diagVal1]; split_ifs <;> simp
    have hdiagVal2 : ∀ x, ‖diagVal2 x‖ = 1 := fun x => by
      dsimp only [diagVal2]; split_ifs <;> simp
    obtain ⟨FpShift, hFpShift⟩ := exists_perm_filling (liftPerm π_shift)
    let cL : List (Slot (n + n)) :=
      [dataDiagSlot hn diagVal1 hdiagVal1] ++
      hadamardBlockSlots n m hm_le ++
      fillSkeleton (permSkeleton n) FpShift
    let cR : List (Slot (n + n)) :=
      fillSkeleton (permSkeleton n) FpShift ++
      hadamardBlockSlots n m hm_le ++
      [dataDiagSlot hn diagVal2 hdiagVal2]
    have hskelL : slotSkeleton cL = leftPrepSkeleton n d hn hd := by
      simp only [cL, slotSkeleton, List.map_append]
      rw [show (fillSkeleton (permSkeleton n) FpShift).map Prod.fst = permSkeleton n from
        slotSkeleton_fillSkeleton _ _]
      simp [dataDiagSlot, hadamardBlockSlots, leftPrepSkeleton, List.map_ofFn, Function.comp_def]
      rfl
    have hskelR : slotSkeleton cR = rightPrepSkeleton n d hn hd := by
      simp only [cR, slotSkeleton, List.map_append]
      rw [show (fillSkeleton (permSkeleton n) FpShift).map Prod.fst = permSkeleton n from
        slotSkeleton_fillSkeleton _ _]
      simp [dataDiagSlot, hadamardBlockSlots, rightPrepSkeleton, List.map_ofFn, Function.comp_def]
      rfl
    obtain ⟨FL, hFL⟩ := exists_filling_of_slotSkeleton_eq hskelL
    obtain ⟨FR, hFR⟩ := exists_filling_of_slotSkeleton_eq hskelR
    -- Helper lemma: action of `hadamardBlockMatrix n m hm_le` on `natToBitString n i.val` (`i : Fin d`)
    have hHd_act : ∀ (i : Fin d) (out_d : BitString n),
        hadamardBlockMatrix n m hm_le out_d (natToBitString n i.val) =
          if h : bitStringToNat out_d < d then
            (Hd_mat : Matrix (Fin d) (Fin d) ℂ) ⟨bitStringToNat out_d, h⟩ i
          else 0 := by
      intro i out_d
      dsimp only [hadamardBlockMatrix, Matrix.of_apply, Hd_mat]
      have hi_iff : (∀ j : Fin n, m ≤ j.val → natToBitString n i.val j = false) ↔ i.val < q := by
        rw [← bitStringToNat_lt_two_pow_iff hm_le,
          bitStringToNat_natToBitString (lt_of_lt_of_le i.isLt hd)]; rfl
      have hout_iff : (∀ j : Fin n, m ≤ j.val → out_d j = false) ↔ bitStringToNat out_d < q :=
        (bitStringToNat_lt_two_pow_iff hm_le _).symm
      by_cases hi : i.val < q
      · rw [if_pos (hi_iff.mpr hi)]
        by_cases ho : bitStringToNat out_d < q
        · have hod : bitStringToNat out_d < d := lt_of_lt_of_le ho hq_le_d
          rw [if_pos (hout_iff.mpr ho), dif_pos hod, dif_pos ho, dif_pos hi]
          dsimp only [Hq, Matrix.of_apply]
          congr 1
          refine Finset.prod_congr rfl fun r _ => ?_
          have h1 : out_d ⟨r.val, lt_of_lt_of_le r.isLt hm_le⟩ = (bitStringToNat out_d).testBit r.val := by
            have := congrFun (natToBitString_bitStringToNat out_d) ⟨r.val, lt_of_lt_of_le r.isLt hm_le⟩
            simpa [natToBitString] using this.symm
          simp [h1, natToBitString]
        · rw [if_neg (mt hout_iff.mp ho)]
          by_cases hod : bitStringToNat out_d < d
          · rw [dif_pos hod, dif_neg ho]
            have hne : (⟨bitStringToNat out_d, hod⟩ : Fin d) ≠ i := fun h =>
              ho (by have := congrArg Fin.val h; dsimp at this; omega)
            rw [if_neg hne]
          · rw [dif_neg hod]
      · rw [if_neg (mt hi_iff.mp hi)]
        by_cases heq : out_d = natToBitString n i.val
        · subst heq
          have hnat : bitStringToNat (natToBitString n i.val) = i.val :=
            bitStringToNat_natToBitString (lt_of_lt_of_le i.isLt hd)
          rw [if_pos rfl, dif_pos (by rw [hnat]; exact i.isLt), dif_neg (by rw [hnat]; exact hi),
            if_pos (Fin.ext hnat)]
        · rw [if_neg heq]
          by_cases hod : bitStringToNat out_d < d
          · rw [dif_pos hod]
            by_cases ho : bitStringToNat out_d < q
            · rw [dif_pos ho, dif_neg hi]
            · rw [dif_neg ho, if_neg]
              intro h; apply heq
              have hval : bitStringToNat out_d = i.val := congrArg Fin.val h
              rw [← hval, natToBitString_bitStringToNat]
          · rw [dif_neg hod]
    refine ⟨PL, PR, FL, FR, ?_, ?_, ?_⟩
    · -- Verify `cL` implements `PL = permMat π_shift * Hd_mat * D1_mat` on `< d`
      intro i out
      rw [hFL]
      have hcL_mat : slotCircuitMatrix cL =
          (slotCircuitMatrix (fillSkeleton (permSkeleton n) FpShift) *
            slotCircuitMatrix (hadamardBlockSlots n m hm_le)) *
            slotMatrix (dataDiagSlot hn diagVal1 hdiagVal1) := by
        simp [cL, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
          Matrix.mul_assoc]
      rw [hcL_mat, Matrix.mul_apply]
      -- First apply dataDiagSlot on the right (acts on input `bitJoin (natToBitString n i.val) 0`)
      have hstep1 : ∀ y : BitString (n + n),
          slotMatrix (dataDiagSlot hn diagVal1 hdiagVal1) y
            (bitJoin (natToBitString n i.val) (fun _ => false)) =
          if y = bitJoin (natToBitString n i.val) (fun _ => false) then
            (D1_mat : Matrix (Fin d) (Fin d) ℂ) i i
          else 0 := by
        intro y
        rw [slotMatrix_dataDiagSlot]
        split_ifs with hy
        · simp only [bitSplit_bitJoin, diagVal1, D1_mat, mkDiagD, Matrix.diagonal_apply_eq,
            bitStringToNat_natToBitString (lt_of_lt_of_le i.isLt hd)]
        · rfl
      simp_rw [hstep1]
      rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
      · rw [if_pos rfl]
        rw [Matrix.mul_apply]
        -- Middle step: hadamardBlockSlots maps `|i, 0⟩` to `∑ j : Fin d, Hd_mat j i |j, 0⟩`
        have hstep2 :
            (∑ x : BitString (n + n),
              slotCircuitMatrix (fillSkeleton (permSkeleton n) FpShift) out x *
              slotCircuitMatrix (hadamardBlockSlots n m hm_le) x
                (bitJoin (natToBitString n i.val) (fun _ => false))) =
            ∑ j : Fin d,
              slotCircuitMatrix (fillSkeleton (permSkeleton n) FpShift) out
                (bitJoin (natToBitString n j.val) (fun _ => false)) *
              (Hd_mat : Matrix (Fin d) (Fin d) ℂ) j i := by
          rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun j : Fin d =>
              bitJoin (natToBitString n j.val) (fun _ => false))) (Finset.subset_univ _)]
          · rw [Finset.sum_image]
            · refine Finset.sum_congr rfl fun j _ => ?_
              rw [slotCircuitMatrix_hadamardBlockSlots, bitSplit_bitJoin, bitSplit_bitJoin,
                if_pos rfl, hHd_act]
              have hnat : bitStringToNat (natToBitString n j.val) = j.val :=
                bitStringToNat_natToBitString (lt_of_lt_of_le j.isLt hd)
              rw [dif_pos (by rw [hnat]; exact j.isLt)]
              have hfin : (⟨bitStringToNat (natToBitString n j.val), by rw [hnat]; exact j.isLt⟩ : Fin d) = j :=
                Fin.ext hnat
              rw [hfin]
            · intro j1 _ j2 _ h
              exact natToBitString_inj hd (bitJoin_eq_iff.mp h).1
          · intro x _ hx
            rw [slotCircuitMatrix_hadamardBlockSlots, bitSplit_bitJoin]
            by_cases hx2 : (bitSplit x).2 = fun _ => false
            · rw [if_pos hx2, hHd_act]
              by_cases hxd : bitStringToNat (bitSplit x).1 < d
              · exfalso; apply hx; rw [Finset.mem_image]
                refine ⟨⟨bitStringToNat (bitSplit x).1, hxd⟩, Finset.mem_univ _, ?_⟩
                rw [natToBitString_bitStringToNat, ← hx2, bitJoin_bitSplit]
              · rw [dif_neg hxd, mul_zero]
            · rw [if_neg hx2, mul_zero]
        rw [hstep2]
        simp_rw [hFpShift, hliftPerm_lt]
        by_cases hcond : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
            bitStringToNat (fun j => out (Fin.castAdd n j)) < d
        · rw [dif_pos hcond]
          let outIdx : Fin d := ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), hcond.2⟩
          have hout_eq : ∀ j : Fin d,
              out = bitJoin (natToBitString n (π_shift j).val) (fun _ => false) ↔ outIdx = π_shift j := by
            intro j
            constructor
            · intro h; subst h; apply Fin.ext
              dsimp only [outIdx]
              have h1 : (fun r : Fin n => bitJoin (natToBitString n (π_shift j).val)
                  (fun _ => false) (Fin.castAdd n r)) = natToBitString n (π_shift j).val := by
                ext r; simp [bitJoin]
              rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (π_shift j).isLt hd)]
            · intro h
              have hval : bitStringToNat (fun r => out (Fin.castAdd n r)) = (π_shift j).val :=
                congrArg Fin.val h
              ext idx; refine Fin.addCases (fun r => ?_) (fun r => ?_) idx
              · simp only [bitJoin, Fin.addCases_left, ← hval]
                exact (congrFun (natToBitString_bitStringToNat (fun r => out (Fin.castAdd n r))) r).symm
              · simp only [bitJoin, Fin.addCases_right, hcond.1 r]
          have hsum_val : (∑ j : Fin d,
              (if out = bitJoin (natToBitString n (π_shift j).val) (fun _ => false) then (1 : ℂ) else 0) *
                (Hd_mat : Matrix (Fin d) (Fin d) ℂ) j i) =
              ((permMat π_shift : Matrix (Fin d) (Fin d) ℂ) * (Hd_mat : Matrix (Fin d) (Fin d) ℂ)) outIdx i := by
            rw [Matrix.mul_apply]
            refine Finset.sum_congr rfl fun j _ => ?_
            dsimp only [permMat, Matrix.of_apply]
            by_cases h : out = bitJoin (natToBitString n (π_shift j).val) (fun _ => false)
            · rw [if_pos h, if_pos ((hout_eq j).mp h)]
            · rw [if_neg h, if_neg (mt (hout_eq j).mpr h)]
          rw [hsum_val]
          change _ = (((permMat π_shift : Matrix (Fin d) (Fin d) ℂ) *
            (Hd_mat : Matrix (Fin d) (Fin d) ℂ)) * (D1_mat : Matrix (Fin d) (Fin d) ℂ)) outIdx i
          symm
          rw [Matrix.mul_apply, Finset.sum_eq_single i]
          · intro j _ hji; simp [D1_mat, mkDiagD, Matrix.diagonal_apply_ne _ hji]
          · intro h; exact absurd (Finset.mem_univ _) h
        · rw [dif_neg hcond]
          have hzero : ∀ j : Fin d,
              out ≠ bitJoin (natToBitString n (π_shift j).val) (fun _ => false) := by
            intro j heq; apply hcond; subst heq
            refine ⟨fun r => by rw [bitJoin, Fin.addCases_right], ?_⟩
            have h1 : (fun r : Fin n => bitJoin (natToBitString n (π_shift j).val)
                (fun _ => false) (Fin.castAdd n r)) = natToBitString n (π_shift j).val := by
              ext r; simp [bitJoin]
            rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le (π_shift j).isLt hd)]
            exact (π_shift j).isLt
          simp [hzero]
      · intro y _ hy; rw [if_neg hy, mul_zero]
      · intro h; exact absurd (Finset.mem_univ _) h
    · -- Verify `cR` implements `PR = D2_mat * Hd_mat * permMat π_shift` on `< d`
      intro i out
      rw [hFR]
      have hcR_mat : slotCircuitMatrix cR =
          slotMatrix (dataDiagSlot hn diagVal2 hdiagVal2) *
            (slotCircuitMatrix (hadamardBlockSlots n m hm_le) *
              slotCircuitMatrix (fillSkeleton (permSkeleton n) FpShift)) := by
        simp [cR, slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil,
          Matrix.mul_assoc]
      rw [hcR_mat, Matrix.mul_apply]
      -- First apply `dataDiagSlot` on the left (`out`), and `permSkeleton` on the right (`i`)
      have hdiag_out : ∀ x : BitString (n + n),
          slotMatrix (dataDiagSlot hn diagVal2 hdiagVal2) out x =
            if out = x then diagVal2 (bitSplit out).1 else 0 := fun x => by
        rw [slotMatrix_dataDiagSlot]
        split_ifs with h
        · subst h; rfl
        · rfl
      simp_rw [hdiag_out]
      rw [Finset.sum_eq_single out]
      · rw [if_pos rfl, Matrix.mul_apply]
        simp_rw [hFpShift, hliftPerm_lt]
        rw [Finset.sum_eq_single (bitJoin (natToBitString n (π_shift i).val) (fun _ => false))]
        · rw [if_pos rfl, mul_one, slotCircuitMatrix_hadamardBlockSlots, bitSplit_bitJoin]
          by_cases hcond : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
              bitStringToNat (fun j => out (Fin.castAdd n j)) < d
          · rw [dif_pos hcond]
            have h2 : (bitSplit out).2 = fun _ => false := funext hcond.1
            have hlt_split : bitStringToNat (bitSplit out).1 < d := hcond.2
            rw [if_pos h2, hHd_act, dif_pos hlt_split]
            let outIdx : Fin d := ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), hcond.2⟩
            have hdv2 : diagVal2 (bitSplit out).1 = (D2_mat : Matrix (Fin d) (Fin d) ℂ) outIdx outIdx := by
              simp [diagVal2, D2_mat, mkDiagD, outIdx, bitSplit]
            rw [hdv2]
            change _ = (((D2_mat : Matrix (Fin d) (Fin d) ℂ) *
              (Hd_mat : Matrix (Fin d) (Fin d) ℂ)) * (permMat π_shift : Matrix (Fin d) (Fin d) ℂ)) outIdx i
            symm
            rw [Matrix.mul_apply, Finset.sum_eq_single (π_shift i)]
            · simp only [permMat, Matrix.of_apply, ↓reduceIte, mul_one, Matrix.mul_apply]
              rw [Finset.sum_eq_single outIdx]
              · rfl
              · intro j _ hj; simp [D2_mat, mkDiagD, Matrix.diagonal_apply_ne _ (Ne.symm hj)]
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro j _ hj; simp [permMat, hj]
            · intro h; exact absurd (Finset.mem_univ _) h
          · rw [dif_neg hcond]
            by_cases h2 : (bitSplit out).2 = fun _ => false
            · rw [if_pos h2, hHd_act]
              have hnotd : ¬ bitStringToNat (bitSplit out).1 < d := fun hlt =>
                hcond ⟨fun j => congrFun h2 j, hlt⟩
              rw [dif_neg hnotd, mul_zero]
            · rw [if_neg h2, mul_zero]
        · intro x _ hx; rw [if_neg hx, mul_zero]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro x _ hx; rw [if_neg (Ne.symm hx), zero_mul]
      · intro h; exact absurd (Finset.mem_univ _) h
    · -- Show `blockD (PL * U * PR) = D_mat` and hence norm `≤ 3 / 4`!
      have hblock_eq : blockD (k := d - stepSize n d) (s := stepSize n d)
          (Matrix.reindex (finCongr (by have := stepSize_lt (n := n) hd2; omega))
            (finCongr (by have := stepSize_lt (n := n) hd2; omega))
            ((PL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
              (PR : Matrix (Fin d) (Fin d) ℂ))) = D_mat := by
        ext a b
        simp only [blockD, Matrix.of_apply, Matrix.reindex_apply, Matrix.submatrix_apply,
          finCongr_symm, finCongr_apply]
        let ka : Fin d := ⟨k + a.val, by omega⟩
        let kb : Fin d := ⟨k + b.val, by omega⟩
        have hka : Fin.cast (by have := stepSize_lt (n := n) hd2; omega)
            (Fin.natAdd (d - stepSize n d) a) = ka :=
          Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd, ka, k, s])
        have hkb : Fin.cast (by have := stepSize_lt (n := n) hd2; omega)
            (Fin.natAdd (d - stepSize n d) b) = kb :=
          Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd, kb, k, s])
        rw [hka, hkb]
        have hπ_ka : π_shift ka = ⟨a.val, lt_trans a.isLt hs_lt⟩ := by
          apply Fin.ext
          have hn1 : ¬ k + a.val < s := by omega
          have hge : k ≤ k + a.val := by omega
          simp [π_shift, π_shiftFun, ka, hn1, hge]
        have hπ_kb : π_shift kb = ⟨b.val, lt_trans b.isLt hs_lt⟩ := by
          apply Fin.ext
          have hn1 : ¬ k + b.val < s := by omega
          have hge : k ≤ k + b.val := by omega
          simp [π_shift, π_shiftFun, kb, hn1, hge]
        have hπ_a : π_shift ⟨a.val, lt_trans a.isLt hs_lt⟩ = ka := by
          rw [← hπ_ka]; exact hπ_invol ka
        have hπ_b : π_shift ⟨b.val, lt_trans b.isLt hs_lt⟩ = kb := by
          rw [← hπ_kb]; exact hπ_invol kb
        -- Evaluate ((permMat π_shift * Hd_mat * D1_mat) * U * (D2_mat * Hd_mat * permMat π_shift)) ka kb
        -- First pull out permMat π_shift on left and right:
        have hπ_sq : ∀ x : Fin d, π_shift (π_shift x) = x := hπ_invol
        have hpermL : ∀ (X : Matrix (Fin d) (Fin d) ℂ) (r c : Fin d),
            ((permMat π_shift : Matrix (Fin d) (Fin d) ℂ) * X) r c = X (π_shift r) c := by
          intro X r c
          rw [Matrix.mul_apply, Finset.sum_eq_single (π_shift r)]
          · simp [permMat, hπ_sq r]
          · intro x _ hx
            have hne : r ≠ π_shift x := fun h => hx (by rw [h, hπ_sq])
            simp [permMat, hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        have hpermR : ∀ (X : Matrix (Fin d) (Fin d) ℂ) (r c : Fin d),
            (X * (permMat π_shift : Matrix (Fin d) (Fin d) ℂ)) r c = X r (π_shift c) := by
          intro X r c
          rw [Matrix.mul_apply, Finset.sum_eq_single (π_shift c)]
          · simp [permMat]
          · intro x _ hx; simp [permMat, hx]
          · intro h; exact absurd (Finset.mem_univ _) h
        have hassoc : ((PL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
              (PR : Matrix (Fin d) (Fin d) ℂ)) =
            (permMat π_shift : Matrix (Fin d) (Fin d) ℂ) *
              ((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ) *
                (U : Matrix (Fin d) (Fin d) ℂ) * (D2_mat : Matrix (Fin d) (Fin d) ℂ) *
                (Hd_mat : Matrix (Fin d) (Fin d) ℂ)) *
              (permMat π_shift : Matrix (Fin d) (Fin d) ℂ) := by
          simp [PL, PR, Matrix.mul_assoc]
        rw [hassoc, hpermR, hpermL, hπ_ka, hπ_kb]
        -- Now evaluate (Hd_mat * D1_mat * U * D2_mat * Hd_mat) a b and match with D_mat = M0 * diag1 * W * diag2 * M0ᴴ
        have hLHS_sum :
            ((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ) *
              (U : Matrix (Fin d) (Fin d) ℂ) * (D2_mat : Matrix (Fin d) (Fin d) ℂ) *
              (Hd_mat : Matrix (Fin d) (Fin d) ℂ))
              ⟨a.val, lt_trans a.isLt hs_lt⟩ ⟨b.val, lt_trans b.isLt hs_lt⟩ =
            ∑ i : Fin q, ∑ j : Fin q,
              M0 a i * (if ε1 i then (1 : ℂ) else -1) * W i j *
                (if ε2 j then (1 : ℂ) else -1) * star (M0 b j) := by
          have hHd_D1 : ∀ x : Fin d,
              ((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ))
                ⟨a.val, lt_trans a.isLt hs_lt⟩ x =
              if hx : x.val < q then M0 a ⟨x.val, hx⟩ * (if ε1 ⟨x.val, hx⟩ then (1 : ℂ) else -1) else 0 := by
            intro x
            rw [show (D1_mat : Matrix (Fin d) (Fin d) ℂ) =
              Matrix.diagonal (fun i => if h : i.val < q then (if ε1 ⟨i.val, h⟩ then 1 else -1) else 1) from rfl,
              Matrix.mul_diagonal]
            have ha_lt_q : a.val < q := lt_trans a.isLt hs_lt_q
            dsimp only [Hd_mat, Matrix.of_apply, M0]
            rw [dif_pos ha_lt_q]
            by_cases hx : x.val < q
            · rw [dif_pos hx, dif_pos hx, dif_pos hx]
            · rw [dif_neg hx, dif_neg hx, dif_neg hx, zero_mul]
          have hD2_Hd : ∀ y : Fin d,
              ((D2_mat : Matrix (Fin d) (Fin d) ℂ) * (Hd_mat : Matrix (Fin d) (Fin d) ℂ))
                y ⟨b.val, lt_trans b.isLt hs_lt⟩ =
              if hy : y.val < q then (if ε2 ⟨y.val, hy⟩ then (1 : ℂ) else -1) * star (M0 b ⟨y.val, hy⟩) else 0 := by
            intro y
            rw [show (D2_mat : Matrix (Fin d) (Fin d) ℂ) =
              Matrix.diagonal (fun i => if h : i.val < q then (if ε2 ⟨i.val, h⟩ then 1 else -1) else 1) from rfl,
              Matrix.diagonal_mul]
            have hb_lt_q : b.val < q := lt_trans b.isLt hs_lt_q
            dsimp only [Hd_mat, Matrix.of_apply, M0]
            by_cases hy : y.val < q
            · rw [dif_pos hy, dif_pos hy, dif_pos hy, dif_pos hb_lt_q, hHq_conj, hHq_symm]
            · rw [dif_neg hy, dif_neg hy, dif_neg hy]
              have hne : y ≠ ⟨b.val, lt_trans b.isLt hs_lt⟩ := fun h =>
                hy (by rw [h]; exact hb_lt_q)
              rw [if_neg hne, mul_zero]
          have hreassoc :
              (Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ) *
                (U : Matrix (Fin d) (Fin d) ℂ) * (D2_mat : Matrix (Fin d) (Fin d) ℂ) *
                (Hd_mat : Matrix (Fin d) (Fin d) ℂ) =
              ((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ)) *
                (U : Matrix (Fin d) (Fin d) ℂ) *
                ((D2_mat : Matrix (Fin d) (Fin d) ℂ) * (Hd_mat : Matrix (Fin d) (Fin d) ℂ)) := by
            simp [Matrix.mul_assoc]
          rw [hreassoc, Matrix.mul_apply]
          have hmul_inner : ∀ y : Fin d,
              (((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ)) *
                (U : Matrix (Fin d) (Fin d) ℂ)) ⟨a.val, lt_trans a.isLt hs_lt⟩ y =
              ∑ x : Fin d,
                ((Hd_mat : Matrix (Fin d) (Fin d) ℂ) * (D1_mat : Matrix (Fin d) (Fin d) ℂ))
                  ⟨a.val, lt_trans a.isLt hs_lt⟩ x * (U : Matrix (Fin d) (Fin d) ℂ) x y :=
            fun y => by rw [Matrix.mul_apply]
          simp_rw [hmul_inner, hHd_D1, hD2_Hd, Finset.sum_mul]
          rw [Finset.sum_comm]
          -- Restrict outer sum over x : Fin d to Fin q
          rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun i : Fin q =>
              (⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ : Fin d))) (Finset.subset_univ _)]
          · rw [Finset.sum_image (g := fun i : Fin q => (⟨i.val, lt_of_lt_of_le i.isLt hq_le_d⟩ : Fin d))
              (fun i1 _ i2 _ h => Fin.ext (congrArg (Fin.val : Fin d → ℕ) h))]
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [← Finset.sum_subset (s₁ := Finset.univ.image (fun j : Fin q =>
                (⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩ : Fin d))) (Finset.subset_univ _)]
            · rw [Finset.sum_image (g := fun j : Fin q => (⟨j.val, lt_of_lt_of_le j.isLt hq_le_d⟩ : Fin d))
                (fun j1 _ j2 _ h => Fin.ext (congrArg (Fin.val : Fin d → ℕ) h))]
              refine Finset.sum_congr rfl fun j _ => ?_
              simp only [i.isLt, j.isLt, ↓reduceDIte, W, Matrix.of_apply]
              ring
            · intro y _ hy
              have hge : ¬ y.val < q := fun hlt => hy (Finset.mem_image.mpr
                ⟨⟨y.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩)
              simp [hge]
          · intro x _ hx
            have hge : ¬ x.val < q := fun hlt => hx (Finset.mem_image.mpr
              ⟨⟨x.val, hlt⟩, Finset.mem_univ _, Fin.ext rfl⟩)
            simp [hge]
        rw [hLHS_sum]
        dsimp only [D_mat]
        rw [Matrix.mul_apply]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Matrix.mul_diagonal]
        dsimp only [C]
        rw [Matrix.mul_apply, Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Matrix.mul_diagonal, Matrix.conjTranspose_apply]
        ring
      rw [hblock_eq]; exact hD_norm

end

end QuantumMassProduction

end Bundle_ContractingBlock

/-! ==========================================================================
    Module: PC1063.FieldEncoding
    ========================================================================== -/

section Bundle_FieldEncoding

open Filter
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator

namespace QuantumMassProduction.FieldEncoding

open QuantumMassProduction

noncomputable section

/-! ### Part 1: Filling combinators, controlled wire embedding, and `Finset` padding -/

/-- Concatenate fillings of two skeletons. -/
def appendFilling {w : ℕ} {s₁ s₂ : SlotSkeleton w} (F₁ : Filling s₁) (F₂ : Filling s₂) :
    Filling (s₁ ++ s₂) :=
  fun i =>
    if hi : i.val < s₁.length then
      F₁ ⟨i.val, hi⟩
    else
      F₂ ⟨i.val - s₁.length, by have := i.isLt; simp at this; omega⟩

lemma fillSkeleton_appendFilling {w : ℕ} {s₁ s₂ : SlotSkeleton w}
    (F₁ : Filling s₁) (F₂ : Filling s₂) :
    fillSkeleton (s₁ ++ s₂) (appendFilling F₁ F₂) =
      fillSkeleton s₁ F₁ ++ fillSkeleton s₂ F₂ := by
  apply List.ext_getElem
  · simp [fillSkeleton]
  · intro i h1 h2
    simp only [fillSkeleton, appendFilling, List.getElem_ofFn, List.get_eq_getElem,
      List.getElem_append]
    by_cases hi : i < s₁.length
    · simp [hi]
    · simp [hi]

/-- Adjoint filling on the reversed skeleton. -/
def adjointFilling {w : ℕ} {skel : SlotSkeleton w} (F : Filling skel) :
    Filling skel.reverse :=
  fun i x => star (F ⟨skel.length - 1 - i.val, by have := i.isLt; simp at this; omega⟩ x)

lemma fillSkeleton_adjointFilling {w : ℕ} {skel : SlotSkeleton w} (F : Filling skel) :
    fillSkeleton skel.reverse (adjointFilling F) = adjointSlotCircuit (fillSkeleton skel F) := by
  apply List.ext_getElem
  · simp [fillSkeleton, adjointSlotCircuit]
  · intro i h1 h2
    simp only [fillSkeleton, adjointSlotCircuit, adjointSlot, List.getElem_ofFn,
      List.get_eq_getElem, List.getElem_reverse, List.getElem_map, List.length_ofFn,
      List.length_map]
    rfl

/-- Filling for a single-slot skeleton `[s.1]`. -/
def singleSlotFilling {w : ℕ} (s : Slot w) : Filling [s.1] :=
  fun _ => s.2

lemma fillSkeleton_singleSlotFilling {w : ℕ} (s : Slot w) :
    fillSkeleton [s.1] (singleSlotFilling s) = [s] := by
  apply List.ext_getElem
  · simp [fillSkeleton]
  · intro i h1 h2
    have hi : i = 0 := by simp [fillSkeleton] at h1; omega
    subst hi
    simp [fillSkeleton, singleSlotFilling]

/-- Repeat a skeleton `m` times. -/
def repeatSkel {w : ℕ} (skel : SlotSkeleton w) : ℕ → SlotSkeleton w
  | 0 => []
  | m + 1 => repeatSkel skel m ++ skel

@[simp] lemma length_repeatSkel {w : ℕ} (skel : SlotSkeleton w) (m : ℕ) :
    (repeatSkel skel m).length = m * skel.length := by
  induction m with
  | zero => simp [repeatSkel]
  | succ m ih =>
    simp only [repeatSkel, List.length_append, ih, Nat.succ_mul]

/-- Repeat a filling `m` times on `repeatSkel skel m`. -/
def repeatFilling {w : ℕ} {skel : SlotSkeleton w} (F : Filling skel) :
    (m : ℕ) → Filling (repeatSkel skel m)
  | 0 => fun i => Fin.elim0 i
  | m + 1 => appendFilling (repeatFilling F m) F

lemma slotCircuitMatrix_repeatFilling {w : ℕ} {skel : SlotSkeleton w}
    (F : Filling skel) (m : ℕ) :
    slotCircuitMatrix (fillSkeleton (repeatSkel skel m) (repeatFilling F m)) =
      (slotCircuitMatrix (fillSkeleton skel F)) ^ m := by
  induction m with
  | zero =>
    simp [repeatSkel, fillSkeleton]
  | succ m ih =>
    simp only [repeatSkel, repeatFilling, fillSkeleton_appendFilling, slotCircuitMatrix_append, ih,
      pow_succ']

/-- Embed a family of fillings on `skel : SlotSkeleton u` along `e : Fin u ↪ Fin W`,
    controlled by the wires outside `Set.range e`. -/
def ctrlEmbedFilling {u W : ℕ} (e : Fin u ↪ Fin W) (skel : SlotSkeleton u)
    (F : BitString W → Filling skel) : Filling (skel.map e) :=
  fun i x => F x (i.cast (by simp)) (x ∘ e)

lemma slotCircuitMatrix_ctrlEmbed {u W : ℕ} (e : Fin u ↪ Fin W) (skel : SlotSkeleton u)
    (F : BitString W → Filling skel)
    (hF : ∀ x₁ x₂ : BitString W, (∀ k : Fin W, k ∉ Set.range e → x₁ k = x₂ k) → F x₁ = F x₂)
    (out inp : BitString W) :
    slotCircuitMatrix (fillSkeleton (skel.map e) (ctrlEmbedFilling e skel F)) out inp =
      if ∀ k : Fin W, k ∉ Set.range e → out k = inp k then
        slotCircuitMatrix (fillSkeleton skel (F inp)) (out ∘ e) (inp ∘ e)
      else 0 := by
  classical
  induction skel generalizing out inp with
  | nil =>
    simp only [List.map_nil, fillSkeleton, List.length_nil, List.ofFn_zero, slotCircuitMatrix_nil,
      Matrix.one_apply]
    by_cases hout : ∀ k : Fin W, k ∉ Set.range e → out k = inp k
    · rw [if_pos hout]
      by_cases hcomp : out ∘ e = inp ∘ e
      · have : out = inp := by
          ext k
          by_cases hr : k ∈ Set.range e
          · rcases hr with ⟨j, rfl⟩; exact congrFun hcomp j
          · exact hout k hr
        simp [hcomp, this]
      · have : out ≠ inp := fun h => hcomp (by rw [h])
        simp [hcomp, this]
    · have : out ≠ inp := fun h => hout (fun k _ => congrFun h k)
      rw [if_neg hout, if_neg this]
  | cons q rest ih =>
    have hcons_ctrl :
        fillSkeleton ((q :: rest).map e) (ctrlEmbedFilling e (q :: rest) F) =
          (e q, fun x => F x ⟨0, by simp⟩ (x ∘ e)) ::
            fillSkeleton (rest.map e) (ctrlEmbedFilling e rest (fun x i => F x i.succ)) := by
      apply List.ext_getElem
      · simp [fillSkeleton]
      · intro i h1 h2
        cases i with
        | zero =>
          simp only [fillSkeleton, ctrlEmbedFilling, List.map_cons, List.getElem_ofFn,
            List.get_eq_getElem, List.getElem_cons_zero, Fin.val_cast]
          rfl
        | succ i =>
          simp only [fillSkeleton, ctrlEmbedFilling, List.map_cons, List.getElem_ofFn,
            List.get_eq_getElem, List.getElem_cons_succ, Fin.val_cast]
          rfl
    have hcons_plain : ∀ x : BitString W,
        fillSkeleton (q :: rest) (F x) =
          (q, F x ⟨0, by simp⟩) :: fillSkeleton rest (fun i => F x i.succ) := by
      intro x
      apply List.ext_getElem
      · simp [fillSkeleton]
      · intro i h1 h2
        cases i <;> simp [fillSkeleton]
    have hF_rest : ∀ x₁ x₂ : BitString W,
        (∀ k : Fin W, k ∉ Set.range e → x₁ k = x₂ k) →
        (fun i : Fin rest.length => F x₁ i.succ) = (fun i => F x₂ i.succ) := by
      intro x₁ x₂ hx
      funext i
      exact congrFun (hF x₁ x₂ hx) i.succ
    rw [hcons_ctrl, hcons_plain inp, slotCircuitMatrix_cons, slotCircuitMatrix_cons,
      mul_slotMatrix_apply, mul_slotMatrix_apply]
    have hupd_eq : ∀ b : Bool, F (Function.update inp (e q) b) = F inp := fun b =>
      hF _ _ fun k hk => Function.update_of_ne (fun h => hk ⟨q, h.symm⟩) b inp
    have hupd_comp : ∀ b : Bool,
        (Function.update inp (e q) b) ∘ e = Function.update (inp ∘ e) q b := by
      intro b; ext j; by_cases hj : j = q
      · subst hj; simp
      · simp [Function.update, hj, e.injective.ne hj]
    by_cases hout : ∀ k : Fin W, k ∉ Set.range e → out k = inp k
    · rw [if_pos hout]
      refine Finset.sum_congr rfl fun b _ => ?_
      dsimp only
      have hout' : ∀ k : Fin W, k ∉ Set.range e → out k = Function.update inp (e q) b k := by
        intro k hk
        rw [Function.update_of_ne (fun h => hk ⟨q, h.symm⟩), hout k hk]
      rw [ih (fun x i => F x i.succ) hF_rest out (Function.update inp (e q) b),
        if_pos hout', hupd_eq b, hupd_eq false, hupd_comp b, hupd_comp false]
      rfl
    · rw [if_neg hout]
      refine Finset.sum_eq_zero fun b _ => ?_
      dsimp only
      have nhout' : ¬ ∀ k : Fin W, k ∉ Set.range e → out k = Function.update inp (e q) b k := by
        intro h'; apply hout; intro k hk
        simpa [Function.update_of_ne (fun h => hk ⟨q, h.symm⟩)] using h' k hk
      rw [ih (fun x i => F x i.succ) hF_rest out (Function.update inp (e q) b),
        if_neg nhout', zero_mul]

/-- Pad any `Finset` of cardinality `≤ L` inside a finite type of cardinality `≥ L`
    to a superset of exact cardinality `L`. -/
lemma exists_superset_card_eq {α : Type*} [Fintype α] [DecidableEq α]
    (s : Finset α) {L : ℕ} (hs : s.card ≤ L) (hL : L ≤ Fintype.card α) :
    ∃ I : Finset α, s ⊆ I ∧ I.card = L := by
  have hcomp : L - s.card ≤ (Finset.univ \ s).card := by
    rw [Finset.card_sdiff, Finset.inter_univ, Finset.card_univ]
    omega
  obtain ⟨t, ht_sub, ht_card⟩ := Finset.exists_subset_card_eq hcomp
  refine ⟨s ∪ t, Finset.subset_union_left, ?_⟩
  have hdisj : Disjoint s t :=
    Disjoint.mono_right ht_sub disjoint_sdiff_self_right
  rw [Finset.card_union_of_disjoint hdisj, ht_card]
  omega

/-! ### Part 2: Register layout, embeddings, and projections for Lemma 5.1 -/

/-- Total wires for Lemma 5.1: `n` input-index bits, `h` extension bits, `w` row bits, `2` flags. -/
abbrev encTotalWires (n h w : ℕ) : ℕ := n + (h + (w + 2))

/-- Canonical input basis string for index `i : Fin d`. -/
def encInputBits (n h w : ℕ) (i : ℕ) : BitString (encTotalWires n h w) :=
  bitJoin (natToBitString n i) (fun _ : Fin (h + (w + 2)) => false)

/-- Canonical output basis string for row bitstring `u : BitString w`. -/
def encOutputBits (n h w : ℕ) (u : BitString w) : BitString (encTotalWires n h w) :=
  bitJoin (fun _ : Fin n => false)
    (bitJoin (fun _ : Fin h => false)
      (bitJoin u (fun _ : Fin 2 => true)))

/-- Input embedding `ι : ℂ^d → ℂ^(2^W)`. -/
def encInputMat (n h w d : ℕ) (_hd : d ≤ 2 ^ n) :
    Matrix (BitString (encTotalWires n h w)) (Fin d) ℂ := by
  classical
  exact Matrix.of fun out i => if out = encInputBits n h w i.val then 1 else 0

/-- Output embedding `ȷ : ℂ^Row → ℂ^(2^W)` along an injection `encRow : Row ↪ BitString w`. -/
def encOutputMat {Row : Type*} (n h w : ℕ) (encRow : Row ↪ BitString w) :
    Matrix (BitString (encTotalWires n h w)) Row ℂ := by
  classical
  exact Matrix.of fun out r => if out = encOutputBits n h w (encRow r) then 1 else 0

lemma encInputMat_isometry (n h w d : ℕ) (hd : d ≤ 2 ^ n) :
    (encInputMat n h w d hd)ᴴ * encInputMat n h w d hd = 1 := by
  classical
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, encInputMat, Matrix.of_apply,
    Matrix.one_apply]
  have hterm : ∀ x : BitString (encTotalWires n h w),
      star (if x = encInputBits n h w i.val then (1 : ℂ) else 0) *
        (if x = encInputBits n h w j.val then 1 else 0) =
      if x = encInputBits n h w i.val then
        (if encInputBits n h w i.val = encInputBits n h w j.val then 1 else 0)
      else 0 := by
    intro x
    by_cases hx : x = encInputBits n h w i.val
    · subst hx; by_cases hij : encInputBits n h w i.val = encInputBits n h w j.val <;> simp [hij]
    · simp [hx]
  simp_rw [hterm]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  have hiff : encInputBits n h w i.val = encInputBits n h w j.val ↔ i = j := by
    constructor
    · intro heq
      exact natToBitString_inj hd (bitJoin_eq_iff.mp heq).1
    · intro heq; subst heq; rfl
  by_cases hij : i = j
  · rw [if_pos (hiff.mpr hij), if_pos hij]
  · rw [if_neg (mt hiff.mp hij), if_neg hij]

lemma encOutputMat_isometry {Row : Type*} [DecidableEq Row] (n h w : ℕ)
    (encRow : Row ↪ BitString w) :
    (encOutputMat n h w encRow)ᴴ * encOutputMat n h w encRow = 1 := by
  classical
  ext r₁ r₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, encOutputMat, Matrix.of_apply,
    Matrix.one_apply]
  have hterm : ∀ x : BitString (encTotalWires n h w),
      star (if x = encOutputBits n h w (encRow r₁) then (1 : ℂ) else 0) *
        (if x = encOutputBits n h w (encRow r₂) then 1 else 0) =
      if x = encOutputBits n h w (encRow r₁) then
        (if encOutputBits n h w (encRow r₁) = encOutputBits n h w (encRow r₂) then 1 else 0)
      else 0 := by
    intro x
    by_cases hx : x = encOutputBits n h w (encRow r₁)
    · subst hx
      by_cases hr : encOutputBits n h w (encRow r₁) = encOutputBits n h w (encRow r₂) <;> simp [hr]
    · simp [hx]
  simp_rw [hterm]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  have hiff : encOutputBits n h w (encRow r₁) = encOutputBits n h w (encRow r₂) ↔ r₁ = r₂ := by
    constructor
    · intro heq
      have h1 := (bitJoin_eq_iff.mp heq).2
      have h2 := (bitJoin_eq_iff.mp h1).2
      have h3 := (bitJoin_eq_iff.mp h2).1
      exact encRow.injective h3
    · intro heq; subst heq; rfl
  by_cases hr : r₁ = r₂
  · rw [if_pos (hiff.mpr hr), if_pos hr]
  · rw [if_neg (mt hiff.mp hr), if_neg hr]

/-- Reflection `2 P₀ - I` as a single diagonal slot on wire `0`. -/
def reflectP0Slot (n h w d : ℕ) : Slot (encTotalWires n h w) := by
  classical
  exact diagSlot (by dsimp [encTotalWires]; omega : 0 < encTotalWires n h w)
    (fun x => if ∃ i : Fin d, x = encInputBits n h w i.val then (1 : ℂ) else -1)
    (fun x => by split_ifs <;> simp)

lemma slotMatrix_reflectP0Slot (n h w d : ℕ) (hd : d ≤ 2 ^ n) :
    slotMatrix (reflectP0Slot n h w d) =
      (2 : ℂ) • (encInputMat n h w d hd * (encInputMat n h w d hd)ᴴ) - 1 := by
  classical
  unfold reflectP0Slot
  rw [slotMatrix_diagSlot]
  ext x y
  simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
    encInputMat, Matrix.of_apply, Matrix.one_apply, smul_eq_mul]
  by_cases hxy : x = y
  · subst hxy
    rw [Matrix.diagonal_apply_eq, if_pos rfl]
    by_cases hex : ∃ i : Fin d, x = encInputBits n h w i.val
    · rcases hex with ⟨i₀, hi₀⟩
      rw [if_pos ⟨i₀, hi₀⟩]
      have hsum : (∑ i : Fin d, (if x = encInputBits n h w i.val then (1 : ℂ) else 0) *
          star (if x = encInputBits n h w i.val then (1 : ℂ) else 0)) = 1 := by
        rw [Finset.sum_eq_single i₀]
        · simp [hi₀]
        · intro i _ hine
          have hne : x ≠ encInputBits n h w i.val := by
            rw [hi₀]; intro h
            exact hine (natToBitString_inj hd (bitJoin_eq_iff.mp h).1).symm
          simp [hne]
        · intro hm; exact absurd (Finset.mem_univ i₀) hm
      rw [hsum]; ring
    · rw [if_neg hex]
      have hsum : (∑ i : Fin d, (if x = encInputBits n h w i.val then (1 : ℂ) else 0) *
          star (if x = encInputBits n h w i.val then (1 : ℂ) else 0)) = 0 := by
        refine Finset.sum_eq_zero fun i _ => ?_
        have hne : x ≠ encInputBits n h w i.val := fun h => hex ⟨i, h⟩
        simp [hne]
      rw [hsum]; ring
  · rw [Matrix.diagonal_apply_ne _ hxy, if_neg hxy]
    have hsum : (∑ i : Fin d, (if x = encInputBits n h w i.val then (1 : ℂ) else 0) *
        star (if y = encInputBits n h w i.val then (1 : ℂ) else 0)) = 0 := by
      refine Finset.sum_eq_zero fun i _ => ?_
      by_cases hx : x = encInputBits n h w i.val
      · have hy : y ≠ encInputBits n h w i.val := fun hy => hxy (hx.trans hy.symm)
        simp [hx, hy]
      · simp [hx]
    rw [hsum]; ring

/-- Reflection `I - 2 Q` as a single diagonal slot on wire `0`. -/
def reflectQSlot {Row : Type*} (n h w : ℕ) (encRow : Row ↪ BitString w) :
    Slot (encTotalWires n h w) := by
  classical
  exact diagSlot (by dsimp [encTotalWires]; omega : 0 < encTotalWires n h w)
    (fun x => if ∃ r : Row, x = encOutputBits n h w (encRow r) then (-1 : ℂ) else 1)
    (fun x => by split_ifs <;> simp)

lemma slotMatrix_reflectQSlot {Row : Type*} [Fintype Row] [DecidableEq Row]
    (n h w : ℕ) (encRow : Row ↪ BitString w) :
    slotMatrix (reflectQSlot n h w encRow) =
      1 - (2 : ℂ) • (encOutputMat n h w encRow * (encOutputMat n h w encRow)ᴴ) := by
  classical
  unfold reflectQSlot
  rw [slotMatrix_diagSlot]
  ext x y
  simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
    encOutputMat, Matrix.of_apply, Matrix.one_apply, smul_eq_mul]
  by_cases hxy : x = y
  · subst hxy
    rw [Matrix.diagonal_apply_eq, if_pos rfl]
    by_cases hex : ∃ r : Row, x = encOutputBits n h w (encRow r)
    · rcases hex with ⟨r₀, hr₀⟩
      rw [if_pos ⟨r₀, hr₀⟩]
      have hsum : (∑ r : Row, (if x = encOutputBits n h w (encRow r) then (1 : ℂ) else 0) *
          star (if x = encOutputBits n h w (encRow r) then (1 : ℂ) else 0)) = 1 := by
        rw [Finset.sum_eq_single r₀]
        · simp [hr₀]
        · intro r _ hrne
          have hne : x ≠ encOutputBits n h w (encRow r) := by
            rw [hr₀]; intro h
            have h1 := (bitJoin_eq_iff.mp h).2
            have h2 := (bitJoin_eq_iff.mp h1).2
            exact hrne (encRow.injective (bitJoin_eq_iff.mp h2).1).symm
          simp [hne]
        · intro hm; exact absurd (Finset.mem_univ r₀) hm
      rw [hsum]; ring
    · rw [if_neg hex]
      have hsum : (∑ r : Row, (if x = encOutputBits n h w (encRow r) then (1 : ℂ) else 0) *
          star (if x = encOutputBits n h w (encRow r) then (1 : ℂ) else 0)) = 0 := by
        refine Finset.sum_eq_zero fun r _ => ?_
        have hne : x ≠ encOutputBits n h w (encRow r) := fun h => hex ⟨r, h⟩
        simp [hne]
      rw [hsum]; ring
  · rw [Matrix.diagonal_apply_ne _ hxy, if_neg hxy]
    have hsum : (∑ r : Row, (if x = encOutputBits n h w (encRow r) then (1 : ℂ) else 0) *
        star (if y = encOutputBits n h w (encRow r) then (1 : ℂ) else 0)) = 0 := by
      refine Finset.sum_eq_zero fun r _ => ?_
      by_cases hx : x = encOutputBits n h w (encRow r)
      · have hy : y ≠ encOutputBits n h w (encRow r) := fun hy => hxy (hx.trans hy.symm)
        simp [hx, hy]
      · simp [hx]
    rw [hsum]; ring

/-! ### Part 3: Block-encoding unitary `B` with `ȷᴴ * B * ι = t₀ • T` -/

/-- Embedding of the `(w + 1)`-qubit `(row, flag1)` register into `encTotalWires n h w`. -/
def embRowFlag1 (n h w : ℕ) : Fin (w + 1) ↪ Fin (encTotalWires n h w) where
  toFun j :=
    Fin.natAdd n (Fin.natAdd h
      (Fin.addCases (m := w) (n := 1) (fun a => Fin.castAdd 2 a) (fun _ => Fin.natAdd w 0) j))
  inj' j₁ j₂ hEq := by
    have hval : ∀ j : Fin (w + 1),
        (Fin.natAdd n (Fin.natAdd h
          (Fin.addCases (m := w) (n := 1) (fun a => Fin.castAdd 2 a) (fun _ => Fin.natAdd w 0) j))).val =
        n + h + j.val := by
      intro j
      refine Fin.addCases (fun a => ?_) (fun b => ?_) j
      · simp [add_assoc]
      · have hb : b = 0 := Subsingleton.elim b 0
        subst hb; simp [add_assoc]
    have hv := congrArg Fin.val hEq
    dsimp only at hv
    rw [hval j₁, hval j₂] at hv
    exact Fin.ext (by omega)

/-- Embedding of the `(n + h)`-qubit extended index register into `encTotalWires n h w`. -/
def embExtIdx (n h w : ℕ) : Fin (n + h) ↪ Fin (encTotalWires n h w) where
  toFun j :=
    Fin.addCases (m := n) (n := h)
      (fun a => Fin.castAdd (h + (w + 2)) a)
      (fun b => Fin.natAdd n (Fin.castAdd (w + 2) b)) j
  inj' j₁ j₂ hEq := by
    have hval : ∀ j : Fin (n + h),
        (Fin.addCases (m := n) (n := h) (motive := fun _ => Fin (encTotalWires n h w))
          (fun a => Fin.castAdd (h + (w + 2)) a)
          (fun b => Fin.natAdd n (Fin.castAdd (w + 2) b)) j).val = j.val := by
      intro j
      refine Fin.addCases (m := n) (n := h) (fun a => ?_) (fun b => ?_) j
      · simp
      · simp
    have hv := congrArg Fin.val hEq
    dsimp only at hv
    rw [hval j₁, hval j₂] at hv
    exact Fin.ext hv

/-- Wire index of the second flag bit (`flag2`). -/
def flag2Wire (n h w : ℕ) : Fin (encTotalWires n h w) :=
  Fin.natAdd n (Fin.natAdd h (Fin.natAdd w (1 : Fin 2)))

lemma embRowFlag1_apply (n h w : ℕ) (j : Fin (w + 1)) :
    embRowFlag1 n h w j =
      Fin.natAdd n (Fin.natAdd h
        (Fin.addCases (m := w) (n := 1) (fun a => Fin.castAdd 2 a) (fun _ => Fin.natAdd w 0) j)) :=
  rfl

lemma embExtIdx_apply (n h w : ℕ) (j : Fin (n + h)) :
    embExtIdx n h w j =
      Fin.addCases (m := n) (n := h)
        (fun a => Fin.castAdd (h + (w + 2)) a)
        (fun b => Fin.natAdd n (Fin.castAdd (w + 2) b)) j :=
  rfl

lemma embRowFlag1_val (n h w : ℕ) (j : Fin (w + 1)) :
    (embRowFlag1 n h w j).val = n + h + j.val := by
  rw [embRowFlag1_apply]
  refine Fin.addCases (m := w) (n := 1) (fun a => ?_) (fun b => ?_) j
  · simp [add_assoc]
  · have hb : b = 0 := Subsingleton.elim b 0
    subst hb; simp [add_assoc]

lemma embExtIdx_val (n h w : ℕ) (j : Fin (n + h)) :
    (embExtIdx n h w j).val = j.val := by
  rw [embExtIdx_apply]
  refine Fin.addCases (m := n) (n := h) (fun a => ?_) (fun b => ?_) j <;> simp

lemma flag2Wire_val (n h w : ℕ) :
    (flag2Wire n h w).val = n + h + w + 1 := by
  simp [flag2Wire, add_assoc]

lemma mem_range_embRowFlag1_iff (n h w : ℕ) (k : Fin (encTotalWires n h w)) :
    k ∈ Set.range (embRowFlag1 n h w) ↔ n + h ≤ k.val ∧ k.val < n + h + w + 1 := by
  constructor
  · rintro ⟨j, rfl⟩
    rw [embRowFlag1_val]; have := j.isLt; omega
  · rintro ⟨h1, h2⟩
    refine ⟨⟨k.val - (n + h), by omega⟩, Fin.ext ?_⟩
    rw [embRowFlag1_val]; dsimp only; omega

lemma mem_range_embExtIdx_iff (n h w : ℕ) (k : Fin (encTotalWires n h w)) :
    k ∈ Set.range (embExtIdx n h w) ↔ k.val < n + h := by
  constructor
  · rintro ⟨j, rfl⟩
    rw [embExtIdx_val]; exact j.isLt
  · intro hk
    refine ⟨⟨k.val, hk⟩, Fin.ext ?_⟩
    rw [embExtIdx_val]

/-- Helper constructing a bitstring on `encTotalWires n h w` from its 5 logical fields. -/
def packWires {n h w : ℕ} (x : BitString n) (y : BitString h) (u : BitString w)
    (f1 f2 : Bool) : BitString (encTotalWires n h w) :=
  bitJoin x (bitJoin y (bitJoin u (fun b : Fin 2 => if b = 0 then f1 else f2)))

lemma packWires_inputBits (n h w : ℕ) (i : ℕ) :
    encInputBits n h w i = packWires (natToBitString n i) (fun _ => false) (fun _ => false) false false := by
  ext k
  refine Fin.addCases (fun a => ?_) (fun rest => ?_) k
  · simp [encInputBits, packWires, bitJoin]
  · refine Fin.addCases (fun b => ?_) (fun rest2 => ?_) rest
    · simp [encInputBits, packWires, bitJoin]
    · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
      · simp [encInputBits, packWires, bitJoin]
      · simp [encInputBits, packWires, bitJoin]

lemma packWires_outputBits (n h w : ℕ) (u : BitString w) :
    encOutputBits n h w u = packWires (fun _ => false) (fun _ => false) u true true := by
  ext k
  refine Fin.addCases (fun a => ?_) (fun rest => ?_) k
  · simp [encOutputBits, packWires, bitJoin]
  · refine Fin.addCases (fun b => ?_) (fun rest2 => ?_) rest
    · simp [encOutputBits, packWires, bitJoin]
    · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
      · simp [encOutputBits, packWires, bitJoin]
      · simp [encOutputBits, packWires, bitJoin]

lemma packWires_comp_embRowFlag1 {n h w : ℕ} (x : BitString n) (y : BitString h)
    (u : BitString w) (f1 f2 : Bool) :
    packWires x y u f1 f2 ∘ embRowFlag1 n h w = bitJoin u (fun _ : Fin 1 => f1) := by
  ext j
  simp only [Function.comp_apply, embRowFlag1_apply]
  refine Fin.addCases (m := w) (n := 1) (fun a => ?_) (fun b => ?_) j
  · simp [packWires, bitJoin]
  · have hb : b = 0 := Subsingleton.elim b 0
    subst hb; simp [packWires, bitJoin]

lemma packWires_comp_embExtIdx {n h w : ℕ} (x : BitString n) (y : BitString h)
    (u : BitString w) (f1 f2 : Bool) :
    packWires x y u f1 f2 ∘ embExtIdx n h w = bitJoin x y := by
  ext j
  simp only [Function.comp_apply, embExtIdx_apply]
  refine Fin.addCases (m := n) (n := h) (fun a => ?_) (fun b => ?_) j
  · simp [packWires, bitJoin]
  · simp [packWires, bitJoin]

lemma packWires_flag2 {n h w : ℕ} (x : BitString n) (y : BitString h)
    (u : BitString w) (f1 f2 : Bool) :
    packWires x y u f1 f2 (flag2Wire n h w) = f2 := by
  simp [packWires, flag2Wire, bitJoin]

lemma update_packWires_flag2 {n h w : ℕ} (x : BitString n) (y : BitString h)
    (u : BitString w) (f1 f2 b : Bool) :
    Function.update (packWires x y u f1 f2) (flag2Wire n h w) b =
      packWires x y u f1 b := by
  ext k
  refine Fin.addCases (fun a => ?_) (fun rest => ?_) k
  · have hne : Fin.castAdd (h + (w + 2)) a ≠ flag2Wire n h w := fun hEq => by
      have hv := congrArg Fin.val hEq; rw [flag2Wire_val] at hv
      have ha := a.isLt; simp only [Fin.val_castAdd] at hv; omega
    simp [Function.update_of_ne hne, packWires, bitJoin]
  · refine Fin.addCases (fun c => ?_) (fun rest2 => ?_) rest
    · have hne : Fin.natAdd n (Fin.castAdd (w + 2) c) ≠ flag2Wire n h w := fun hEq => by
        have hv := congrArg Fin.val hEq; rw [flag2Wire_val] at hv
        have hc := c.isLt; simp only [Fin.val_natAdd, Fin.val_castAdd] at hv; omega
      simp [Function.update_of_ne hne, packWires, bitJoin]
    · refine Fin.addCases (fun d => ?_) (fun f => ?_) rest2
      · have hne : Fin.natAdd n (Fin.natAdd h (Fin.castAdd 2 d)) ≠ flag2Wire n h w := fun hEq => by
          have hv := congrArg Fin.val hEq; rw [flag2Wire_val] at hv
          have hd := d.isLt; simp only [Fin.val_natAdd, Fin.val_castAdd] at hv; omega
        simp [Function.update_of_ne hne, packWires, bitJoin]
      · fin_cases f
        · have hne : Fin.natAdd n (Fin.natAdd h (Fin.natAdd w (0 : Fin 2))) ≠ flag2Wire n h w :=
            fun hEq => by
              have hv := congrArg Fin.val hEq; rw [flag2Wire_val] at hv
              simp only [Fin.val_natAdd, Fin.val_zero] at hv; omega
          simp [Function.update_of_ne hne, packWires, bitJoin]
        · have heq : Fin.natAdd n (Fin.natAdd h (Fin.natAdd w (1 : Fin 2))) = flag2Wire n h w := rfl
          change Function.update (packWires x y u f1 f2) (flag2Wire n h w) b (flag2Wire n h w) =
            packWires x y u f1 b (flag2Wire n h w)
          rw [Function.update_self, packWires_flag2]

/-- Extract logical fields from any bitstring on `encTotalWires n h w`. -/
def unpackX {n h w : ℕ} (z : BitString (encTotalWires n h w)) : BitString n :=
  fun a => z (Fin.castAdd (h + (w + 2)) a)

def unpackY {n h w : ℕ} (z : BitString (encTotalWires n h w)) : BitString h :=
  fun b => z (Fin.natAdd n (Fin.castAdd (w + 2) b))

def unpackU {n h w : ℕ} (z : BitString (encTotalWires n h w)) : BitString w :=
  fun c => z (Fin.natAdd n (Fin.natAdd h (Fin.castAdd 2 c)))

def unpackF1 {n h w : ℕ} (z : BitString (encTotalWires n h w)) : Bool :=
  z (Fin.natAdd n (Fin.natAdd h (Fin.natAdd w 0)))

def unpackF2 {n h w : ℕ} (z : BitString (encTotalWires n h w)) : Bool :=
  z (flag2Wire n h w)

lemma packWires_unpack {n h w : ℕ} (z : BitString (encTotalWires n h w)) :
    packWires (unpackX z) (unpackY z) (unpackU z) (unpackF1 z) (unpackF2 z) = z := by
  ext k
  refine Fin.addCases (fun a => ?_) (fun rest => ?_) k
  · simp [packWires, unpackX, bitJoin]
  · refine Fin.addCases (fun b => ?_) (fun rest2 => ?_) rest
    · simp [packWires, unpackY, bitJoin]
    · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
      · simp [packWires, unpackU, bitJoin]
      · fin_cases f
        · simp [packWires, unpackF1, bitJoin]
        · simp [packWires, unpackF2, flag2Wire, bitJoin]

lemma unpack_packWires {n h w : ℕ} (x : BitString n) (y : BitString h)
    (u : BitString w) (f1 f2 : Bool) :
    unpackX (packWires x y u f1 f2) = x ∧
    unpackY (packWires x y u f1 f2) = y ∧
    unpackU (packWires x y u f1 f2) = u ∧
    unpackF1 (packWires x y u f1 f2) = f1 ∧
    unpackF2 (packWires x y u f1 f2) = f2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · ext a; simp [unpackX, packWires, bitJoin]
  · ext b; simp [unpackY, packWires, bitJoin]
  · ext c; simp [unpackU, packWires, bitJoin]
  · simp [unpackF1, packWires, bitJoin]
  · simp [unpackF2, packWires, flag2Wire, bitJoin]

/-- Fixed skeleton of the block-encoding unitary `B` (length `n + h + w + 2`). -/
def blockBSkeleton (n h w : ℕ) : SlotSkeleton (encTotalWires n h w) :=
  (statePrepSkeleton (w + 1)).map (embRowFlag1 n h w) ++
  (statePrepSkeleton (n + h)).reverse.map (embExtIdx n h w) ++
  [flag2Wire n h w]

lemma length_blockBSkeleton (n h w : ℕ) :
    (blockBSkeleton n h w).length = encTotalWires n h w := by
  simp [blockBSkeleton, encTotalWires]
  omega

/-- Angle `θ = π / (4L + 2)` and amplitude `t₀ = sin θ` from OpenAI (5.3). -/
def ampTheta (L : ℕ) : ℝ := Real.pi / (4 * (L : ℝ) + 2)
def ampT0 (L : ℕ) : ℝ := Real.sin (ampTheta L)

lemma ampTheta_pos {L : ℕ} (hL : 1 ≤ L) : 0 < ampTheta L := by
  unfold ampTheta
  have hL' : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
  positivity

lemma ampTheta_le_pi_div_six {L : ℕ} (hL : 1 ≤ L) : ampTheta L ≤ Real.pi / 6 := by
  unfold ampTheta
  have hL' : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
  exact div_le_div_of_nonneg_left (le_of_lt Real.pi_pos) (by positivity) (by linarith)

lemma ampT0_pos {L : ℕ} (hL : 1 ≤ L) : 0 < ampT0 L := by
  unfold ampT0
  apply Real.sin_pos_of_pos_of_lt_pi (ampTheta_pos hL)
  linarith [ampTheta_le_pi_div_six hL, Real.pi_pos]

lemma ampT0_le_half {L : ℕ} (hL : 1 ≤ L) : ampT0 L ≤ 1 / 2 := by
  unfold ampT0
  rw [← Real.sin_pi_div_six]
  exact Real.sin_le_sin_of_le_of_le_pi_div_two
    (by linarith [ampTheta_pos hL, Real.pi_pos])
    (by linarith [Real.pi_pos])
    (ampTheta_le_pi_div_six hL)

lemma ampT0_mul_sqrt_le_one {L : ℕ} (hL : 1 ≤ L) : ampT0 L * Real.sqrt (L : ℝ) ≤ 1 := by
  have hL' : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
  have hsin_le : ampT0 L ≤ ampTheta L := Real.sin_le (le_of_lt (ampTheta_pos hL))
  have hsqrt_le : Real.sqrt (L : ℝ) ≤ (L : ℝ) := by
    rw [Real.sqrt_le_left (by linarith)]
    nlinarith
  have htheta_mul : ampTheta L * (L : ℝ) ≤ 1 := by
    unfold ampTheta
    rw [div_mul_eq_mul_div, div_le_one (by linarith)]
    have hpi : Real.pi < 4 := Real.pi_lt_four
    nlinarith
  calc ampT0 L * Real.sqrt (L : ℝ)
      ≤ ampTheta L * Real.sqrt (L : ℝ) :=
        mul_le_mul_of_nonneg_right hsin_le (Real.sqrt_nonneg _)
    _ ≤ ampTheta L * (L : ℝ) :=
        mul_le_mul_of_nonneg_left hsqrt_le (le_of_lt (ampTheta_pos hL))
    _ ≤ 1 := htheta_mul

/-- Step 1 of Lemma 5.1 (OpenAI (5.4)): there exists a filling of `blockBSkeleton n h w`
    whose unitary `B` satisfies `ȷᴴ * B * ι = t₀ • T`. -/
lemma exists_blockB_filling {Row : Type*} [Fintype Row] [DecidableEq Row]
    {n w d L : ℕ} (hL : 1 ≤ L) (hd : d ≤ 2 ^ n)
    (encRow : Row ↪ BitString w)
    (T : Matrix Row (Fin d) ℂ)
    (hsparse : ∀ r : Row, (Finset.univ.filter fun i : Fin d => T r i ≠ 0).card ≤ L)
    (hcol : ∀ i : Fin d, ∑ r : Row, ‖T r i‖ ^ 2 ≤ 1) :
    let h := Nat.clog 2 (L + 1)
    ∃ FB : Filling (blockBSkeleton n h w),
      (encOutputMat n h w encRow)ᴴ *
        slotCircuitMatrix (fillSkeleton (blockBSkeleton n h w) FB) *
        encInputMat n h w d hd =
      ((ampT0 L : ℝ) : ℂ) • T := by
  classical
  intro h
  have hh_pos : 1 ≤ h := by
    have : 1 < L + 1 := by omega
    exact Nat.clog_pos (by norm_num) this
  have h2h : L + 1 ≤ 2 ^ h := Nat.le_pow_clog (by norm_num) (L + 1)
  -- Stage B1: For each valid input i : Fin d, prepare `∑ r, T r i |encRow r, 1⟩ + √(1 - ‖col_i‖²) |0, 0⟩`
  have hB1_exists : ∀ i : Fin d, ∃ F1 : Filling (statePrepSkeleton (w + 1)),
      ∀ (u : BitString w) (f1 : Bool),
        slotCircuitMatrix (fillSkeleton (statePrepSkeleton (w + 1)) F1)
          (bitJoin u (fun _ : Fin 1 => f1)) (fun _ => false) =
        if f1 then
          if hru : ∃ r : Row, encRow r = u then T hru.choose i else 0
        else
          if u = fun _ => false then ((Real.sqrt (1 - ∑ r : Row, ‖T r i‖ ^ 2) : ℝ) : ℂ) else 0 := by
    intro i
    let a : BitString (w + 1) → ℂ := fun z =>
      if (bitSplit (a := w) (b := 1) z).2 0 then
        if hru : ∃ r : Row, encRow r = (bitSplit (a := w) (b := 1) z).1 then T hru.choose i else 0
      else
        if (bitSplit (a := w) (b := 1) z).1 = fun _ => false then
          ((Real.sqrt (1 - ∑ r : Row, ‖T r i‖ ^ 2) : ℝ) : ℂ)
        else 0
    have ha_norm : ∑ z : BitString (w + 1), ‖a z‖ ^ 2 = 1 := by
      let eBool : Bool ≃ BitString 1 :=
        { toFun := fun b _ => b
          invFun := fun f => f 0
          left_inv := fun _ => rfl
          right_inv := fun f => by ext j; rw [Fin.eq_zero j] }
      let e1 : BitString w × Bool ≃ BitString (w + 1) :=
        (Equiv.prodCongr (Equiv.refl (BitString w)) eBool).trans (bitSplitEquiv w 1).symm
      rw [← e1.sum_comp, Fintype.sum_prod_type_right, Fintype.sum_bool]
      have htrue : ∑ u : BitString w, ‖a (e1 (u, true))‖ ^ 2 = ∑ r : Row, ‖T r i‖ ^ 2 := by
        have hval : ∀ u : BitString w, ‖a (e1 (u, true))‖ ^ 2 =
            if hru : ∃ r : Row, encRow r = u then ‖T hru.choose i‖ ^ 2 else 0 := by
          intro u
          have hs : bitSplit (a := w) (b := 1) (e1 (u, true)) = (u, fun _ => true) := by
            simp only [e1, eBool, Equiv.trans_apply, Equiv.prodCongr_apply, Equiv.refl_apply,
              Prod.map_apply, Equiv.coe_fn_mk]
            exact (bitSplitEquiv w 1).apply_symm_apply (u, fun _ => true)
          dsimp only [a]; rw [hs]; dsimp only
          by_cases hru : ∃ r : Row, encRow r = u <;> simp [hru]
        simp_rw [hval]
        have hsub : (∑ u : BitString w, if hru : ∃ r : Row, encRow r = u then ‖T hru.choose i‖ ^ 2 else 0) =
            ∑ u ∈ Finset.univ.image encRow,
              if hru : ∃ r : Row, encRow r = u then ‖T hru.choose i‖ ^ 2 else 0 := by
          symm; refine Finset.sum_subset (Finset.subset_univ _) fun u _ hu => ?_
          have hnot : ¬ ∃ r : Row, encRow r = u := by
            rintro ⟨r, rfl⟩; exact hu (Finset.mem_image_of_mem encRow (Finset.mem_univ r))
          simp [hnot]
        rw [hsub, Finset.sum_image (fun r₁ _ r₂ _ heq => encRow.injective heq)]
        refine Finset.sum_congr rfl fun r _ => ?_
        have hru : ∃ r' : Row, encRow r' = encRow r := ⟨r, rfl⟩
        rw [dif_pos hru, encRow.injective hru.choose_spec]
      have hfalse : ∑ u : BitString w, ‖a (e1 (u, false))‖ ^ 2 = 1 - ∑ r : Row, ‖T r i‖ ^ 2 := by
        have hval : ∀ u : BitString w, ‖a (e1 (u, false))‖ ^ 2 =
            if u = fun _ => false then 1 - ∑ r : Row, ‖T r i‖ ^ 2 else 0 := by
          intro u
          have hs : bitSplit (a := w) (b := 1) (e1 (u, false)) = (u, fun _ => false) := by
            simp only [e1, eBool, Equiv.trans_apply, Equiv.prodCongr_apply, Equiv.refl_apply,
              Prod.map_apply, Equiv.coe_fn_mk]
            exact (bitSplitEquiv w 1).apply_symm_apply (u, fun _ => false)
          dsimp only [a]; rw [hs]; dsimp only
          by_cases hu : u = fun _ => false
          · simp only [Bool.false_eq_true, ↓reduceIte, hu, Complex.norm_real, Real.norm_eq_abs,
              sq_abs]
            exact Real.sq_sqrt (sub_nonneg.mpr (hcol i))
          · simp [hu]
        simp_rw [hval]
        simp
      rw [htrue, hfalse]; ring
    obtain ⟨F1, hF1⟩ := exists_statePrep_filling (Nat.succ_pos w) a ha_norm
    refine ⟨F1, fun u f1 => ?_⟩
    rw [hF1]
    simp [a, bitSplit_bitJoin]
  choose F1_of hF1_of using hB1_exists
  let F1_ctrl : BitString (encTotalWires n h w) → Filling (statePrepSkeleton (w + 1)) := fun z =>
    if hz : unpackY z = (fun _ => false) ∧ bitStringToNat (unpackX z) < d then
      F1_of ⟨bitStringToNat (unpackX z), hz.2⟩
    else fun _ _ => 1
  have hF1_ctrl : ∀ z₁ z₂ : BitString (encTotalWires n h w),
      (∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embRowFlag1 n h w) → z₁ k = z₂ k) →
      F1_ctrl z₁ = F1_ctrl z₂ := by
    intro z₁ z₂ hz
    have hx : unpackX z₁ = unpackX z₂ := by
      ext a
      exact hz _ (fun hmem => by
        have := (mem_range_embRowFlag1_iff n h w _).mp hmem
        simp at this; omega)
    have hy : unpackY z₁ = unpackY z₂ := by
      ext b
      exact hz _ (fun hmem => by
        have h1 := (mem_range_embRowFlag1_iff n h w _).mp hmem
        have hb := b.isLt
        dsimp only [h] at hb
        simp only [Fin.val_natAdd, Fin.val_castAdd] at h1
        omega)
    simp only [F1_ctrl, hx, hy]
  -- Stage B2: For each row r : Row, choose superset I_r of size L and apply adjoint of uniform state prep
  have hB2_exists : ∀ r : Row, ∃ F2 : Filling (statePrepSkeleton (n + h)).reverse,
      ∀ z : BitString (n + h),
        (∀ i : Fin d, T r i ≠ 0 → z = bitJoin (natToBitString n i.val) (fun _ : Fin h => false) →
          slotCircuitMatrix (fillSkeleton (statePrepSkeleton (n + h)).reverse F2)
            (fun _ => false) z = ((Real.sqrt (L : ℝ) : ℂ)⁻¹)) := by
    intro r
    let S : Finset (BitString (n + h)) :=
      (Finset.univ.filter fun i : Fin d => T r i ≠ 0).image
        (fun i : Fin d => bitJoin (natToBitString n i.val) (fun _ : Fin h => false))
    have hS_card : S.card ≤ L := (Finset.card_image_le).trans (hsparse r)
    have hL_le_card : L ≤ Fintype.card (BitString (n + h)) := by
      simp only [BitString, Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
      have h1 : 1 ≤ 2 ^ n := Nat.one_le_pow _ _ (by norm_num)
      rw [pow_add]
      nlinarith
    obtain ⟨I, hSI, hI_card⟩ := exists_superset_card_eq S hS_card hL_le_card
    let ψ : BitString (n + h) → ℂ := fun z => if z ∈ I then ((Real.sqrt (L : ℝ) : ℂ)⁻¹) else 0
    have hψ_norm : ∑ z : BitString (n + h), ‖ψ z‖ ^ 2 = 1 := by
      have hLpos : (0 : ℝ) < (L : ℝ) := by exact_mod_cast hL
      have hterm : ∀ z : BitString (n + h), ‖ψ z‖ ^ 2 = if z ∈ I then ((L : ℝ)⁻¹) else 0 := by
        intro z
        by_cases hz : z ∈ I
        · simp only [ψ, hz, ↓reduceIte, norm_inv, Complex.norm_real, Real.norm_eq_abs,
            inv_pow, sq_abs, Real.sq_sqrt (le_of_lt hLpos)]
        · simp [ψ, hz]
      simp_rw [hterm]
      rw [Finset.sum_ite_mem, Finset.univ_inter, Finset.sum_const, hI_card, nsmul_eq_mul]
      exact mul_inv_cancel₀ (ne_of_gt hLpos)
    obtain ⟨G, hG⟩ := exists_statePrep_filling (by omega : 1 ≤ n + h) ψ hψ_norm
    refine ⟨adjointFilling G, fun z i hTri hz => ?_⟩
    rw [fillSkeleton_adjointFilling, slotCircuitMatrix_adjoint, Matrix.conjTranspose_apply, hG z]
    have hzS : z ∈ S := by
      rw [hz]
      exact Finset.mem_image.mpr ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hTri⟩, rfl⟩
    have hzI : z ∈ I := hSI hzS
    simp [ψ, hzI, Complex.conj_ofReal]
  choose F2_of hF2_of using hB2_exists
  let F2_ctrl : BitString (encTotalWires n h w) → Filling (statePrepSkeleton (n + h)).reverse :=
    fun z =>
      if hru : ∃ r : Row, encRow r = unpackU z then F2_of hru.choose
      else fun _ _ => 1
  have hF2_ctrl : ∀ z₁ z₂ : BitString (encTotalWires n h w),
      (∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embExtIdx n h w) → z₁ k = z₂ k) →
      F2_ctrl z₁ = F2_ctrl z₂ := by
    intro z₁ z₂ hz
    have hu : unpackU z₁ = unpackU z₂ := by
      ext c
      exact hz _ (fun hmem => by
        have := (mem_range_embExtIdx_iff n h w _).mp hmem
        simp at this)
    simp only [F2_ctrl, hu]
  -- Stage B3: Rotate flag2 so amplitude at `true` is `t₀ * √L`
  let α : ℝ := ampT0 L * Real.sqrt (L : ℝ)
  have hα_nn : 0 ≤ α := mul_nonneg (le_of_lt (ampT0_pos hL)) (Real.sqrt_nonneg _)
  have hα_le : α ≤ 1 := ampT0_mul_sqrt_le_one hL
  have hα_sq : ‖((Real.sqrt (1 - α ^ 2) : ℝ) : ℂ)‖ ^ 2 + ‖(α : ℂ)‖ ^ 2 = 1 := by
    simp only [Complex.norm_real, Real.norm_eq_abs, sq_abs]
    rw [Real.sq_sqrt (by nlinarith)]
    abel_nf
  let U3 : Matrix.unitaryGroup Bool ℂ :=
    colUnitary2 ((Real.sqrt (1 - α ^ 2) : ℝ) : ℂ) (α : ℂ) hα_sq
  let s3 : Slot (encTotalWires n h w) := singleSlot (flag2Wire n h w) U3
  -- Assemble FB = B1 ++ B2 ++ B3
  let FB : Filling (blockBSkeleton n h w) :=
    appendFilling
      (appendFilling
        (ctrlEmbedFilling (embRowFlag1 n h w) (statePrepSkeleton (w + 1)) F1_ctrl)
        (ctrlEmbedFilling (embExtIdx n h w) (statePrepSkeleton (n + h)).reverse F2_ctrl))
      (singleSlotFilling s3)
  refine ⟨FB, ?_⟩
  -- Evaluate (encOutputMatᴴ * slotCircuitMatrix B * encInputMat) r i
  ext r i
  have hBmat :
      slotCircuitMatrix (fillSkeleton (blockBSkeleton n h w) FB) =
        slotMatrix s3 *
        slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (n + h)).reverse.map (embExtIdx n h w))
          (ctrlEmbedFilling (embExtIdx n h w) (statePrepSkeleton (n + h)).reverse F2_ctrl)) *
        slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (w + 1)).map (embRowFlag1 n h w))
          (ctrlEmbedFilling (embRowFlag1 n h w) (statePrepSkeleton (w + 1)) F1_ctrl)) := by
    have hs3_fill : fillSkeleton [flag2Wire n h w] (singleSlotFilling s3) = [s3] :=
      fillSkeleton_singleSlotFilling s3
    simp only [blockBSkeleton, FB, fillSkeleton_appendFilling, hs3_fill,
      slotCircuitMatrix_append, slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul,
      Matrix.mul_assoc]
  -- Collapse outer encOutputMatᴴ and encInputMat sums
  have hproj :
      ((encOutputMat n h w encRow)ᴴ *
          slotCircuitMatrix (fillSkeleton (blockBSkeleton n h w) FB) *
          encInputMat n h w d hd) r i =
        slotCircuitMatrix (fillSkeleton (blockBSkeleton n h w) FB)
          (encOutputBits n h w (encRow r)) (encInputBits n h w i.val) := by
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, encOutputMat, encInputMat,
      Matrix.of_apply]
    rw [Finset.sum_eq_single (encInputBits n h w i.val)]
    · simp only [↓reduceIte, mul_one]
      rw [Finset.sum_eq_single (encOutputBits n h w (encRow r))]
      · simp
      · intro x _ hx; simp [hx]
      · intro hm; exact absurd (Finset.mem_univ _) hm
    · intro x _ hx; simp [hx]
    · intro hm; exact absurd (Finset.mem_univ _) hm
  rw [hproj, hBmat, Matrix.smul_apply, smul_eq_mul]
  let inp_i := packWires (natToBitString n i.val) (fun _ : Fin h => false) (fun _ : Fin w => false) false false
  let mid_z := packWires (natToBitString n i.val) (fun _ : Fin h => false) (encRow r) true false
  let mid_r := packWires (fun _ : Fin n => false) (fun _ : Fin h => false) (encRow r) true false
  let out_r := packWires (fun _ : Fin n => false) (fun _ : Fin h => false) (encRow r) true true
  rw [packWires_outputBits, packWires_inputBits]
  change (slotMatrix s3 * _ * _) out_r inp_i = _
  rw [Matrix.mul_assoc, slotMatrix_mul_apply]
  have h3_out : out_r (flag2Wire n h w) = true := packWires_flag2 _ _ _ _ _
  -- Check that for b = true, the M2 * M1 entry vanishes because flag2 stays false
  have hM21_val : ∀ b : Bool,
      (slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (n + h)).reverse.map (embExtIdx n h w))
          (ctrlEmbedFilling (embExtIdx n h w) (statePrepSkeleton (n + h)).reverse F2_ctrl)) *
        slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (w + 1)).map (embRowFlag1 n h w))
          (ctrlEmbedFilling (embRowFlag1 n h w) (statePrepSkeleton (w + 1)) F1_ctrl)))
        (Function.update out_r (flag2Wire n h w) b) inp_i =
      if b then 0
      else
        slotCircuitMatrix (fillSkeleton (statePrepSkeleton (n + h)).reverse (F2_of r))
          (fun _ => false) (bitJoin (natToBitString n i.val) (fun _ : Fin h => false)) * T r i := by
    intro b
    rw [update_packWires_flag2, Matrix.mul_apply]
    simp_rw [slotCircuitMatrix_ctrlEmbed _ _ _ hF2_ctrl, slotCircuitMatrix_ctrlEmbed _ _ _ hF1_ctrl]
    by_cases hb : b = true
    · subst hb
      rw [if_pos rfl]
      refine Finset.sum_eq_zero fun z _ => ?_
      by_cases h1 : ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embExtIdx n h w) →
          packWires (fun _ => false) (fun _ => false) (encRow r) true true k = z k
      · have hzf2 : z (flag2Wire n h w) = true := by
          have := h1 (flag2Wire n h w) (fun hmem => by
            have := (mem_range_embExtIdx_iff n h w _).mp hmem
            rw [flag2Wire_val] at this; omega)
          rw [packWires_flag2] at this
          exact this.symm
        have hnot2 : ¬ ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embRowFlag1 n h w) →
            z k = inp_i k := by
          intro h2
          have := h2 (flag2Wire n h w) (fun hmem => by
            have := (mem_range_embRowFlag1_iff n h w _).mp hmem
            rw [flag2Wire_val] at this; omega)
          have hif2 : inp_i (flag2Wire n h w) = false := packWires_flag2 _ _ _ _ _
          rw [hzf2, hif2] at this
          exact Bool.noConfusion this
        rw [if_neg hnot2, mul_zero]
      · rw [if_neg h1, zero_mul]
    · have hbf : b = false := by cases b <;> simp_all
      subst hbf
      rw [if_neg Bool.false_ne_true]
      -- Only z = mid_z survives
      rw [Finset.sum_eq_single mid_z]
      · have h1 : ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embExtIdx n h w) →
            packWires (fun _ => false) (fun _ => false) (encRow r) true false k = mid_z k := by
          intro k hk
          have hge : n + h ≤ k.val := by
            have := mt (mem_range_embExtIdx_iff n h w k).mpr hk; omega
          refine Fin.addCases (fun a => ?_) (fun rest => ?_) k hge
          · intro hge'; simp at hge'; omega
          · refine Fin.addCases (fun b' => ?_) (fun rest2 => ?_) rest
            · intro hge'; have := b'.isLt; simp at hge'; omega
            · intro _; simp [packWires, mid_z, bitJoin]
        have h2 : ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embRowFlag1 n h w) →
            mid_z k = inp_i k := by
          intro k hk
          have hout_range := mt (mem_range_embRowFlag1_iff n h w k).mpr hk
          refine Fin.addCases (fun a => ?_) (fun rest => ?_) k hout_range
          · intro _; simp [packWires, mid_z, inp_i, bitJoin]
          · refine Fin.addCases (fun b' => ?_) (fun rest2 => ?_) rest
            · intro _; simp [packWires, mid_z, inp_i, bitJoin]
            · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
              · intro hout'
                have := c.isLt; simp at hout'; omega
              · fin_cases f
                · intro hout'; simp at hout'; omega
                · intro _; simp [packWires, mid_z, inp_i, bitJoin]
        rw [if_pos h1, if_pos h2]
        have hF2_val : F2_ctrl mid_z = F2_of r := by
          have hu : unpackU mid_z = encRow r := (unpack_packWires _ _ _ _ _).2.2.1
          have hru : ∃ r' : Row, encRow r' = unpackU mid_z := ⟨r, hu.symm⟩
          simp only [F2_ctrl, dif_pos hru]
          have hreq : hru.choose = r := encRow.injective (hru.choose_spec.trans hu)
          rw [hreq]
        have hF1_val : F1_ctrl inp_i = F1_of i := by
          have hx : unpackX inp_i = natToBitString n i.val := (unpack_packWires _ _ _ _ _).1
          have hy : unpackY inp_i = fun _ => false := (unpack_packWires _ _ _ _ _).2.1
          have hnat : bitStringToNat (unpackX inp_i) = i.val := by
            rw [hx]; exact bitStringToNat_natToBitString (lt_of_lt_of_le i.isLt hd)
          have hcond : unpackY inp_i = (fun _ => false) ∧ bitStringToNat (unpackX inp_i) < d :=
            ⟨hy, hnat ▸ i.isLt⟩
          simp only [F1_ctrl, dif_pos hcond]
          congr 1; exact Fin.ext hnat
        rw [hF2_val, hF1_val, packWires_comp_embExtIdx, packWires_comp_embExtIdx,
          packWires_comp_embRowFlag1, packWires_comp_embRowFlag1]
        have hzero_ext : bitJoin (fun _ : Fin n => false) (fun _ : Fin h => false) =
            (fun _ : Fin (n + h) => false) := by
          ext j; refine Fin.addCases (fun _ => ?_) (fun _ => ?_) j <;> simp [bitJoin]
        have hzero_rf : bitJoin (fun _ : Fin w => false) (fun _ : Fin 1 => false) =
            (fun _ : Fin (w + 1) => false) := by
          ext j; refine Fin.addCases (fun _ => ?_) (fun _ => ?_) j <;> simp [bitJoin]
        rw [hzero_ext, hzero_rf, hF1_of i (encRow r) true]
        have hru : ∃ r' : Row, encRow r' = encRow r := ⟨r, rfl⟩
        simp only [↓reduceIte, dif_pos hru, encRow.injective hru.choose_spec]
      · intro z _ hzne
        by_cases h1 : ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embExtIdx n h w) →
            packWires (fun _ => false) (fun _ => false) (encRow r) true false k = z k
        · by_cases h2 : ∀ k : Fin (encTotalWires n h w), k ∉ Set.range (embRowFlag1 n h w) →
              z k = inp_i k
          · exfalso; apply hzne; ext k
            by_cases hk : k.val < n + h
            · have hnot : k ∉ Set.range (embRowFlag1 n h w) := fun hmem => by
                have := (mem_range_embRowFlag1_iff n h w k).mp hmem; omega
              rw [h2 k hnot]
              refine Fin.addCases (fun a => ?_) (fun rest => ?_) k hk
              · intro _; simp [inp_i, mid_z, packWires, bitJoin]
              · refine Fin.addCases (fun b' => ?_) (fun rest2 => ?_) rest
                · intro _; simp [inp_i, mid_z, packWires, bitJoin]
                · intro hk'; simp at hk'
            · have hnot : k ∉ Set.range (embExtIdx n h w) := fun hmem =>
                hk ((mem_range_embExtIdx_iff n h w k).mp hmem)
              rw [← h1 k hnot]
              refine Fin.addCases (fun a => ?_) (fun rest => ?_) k hk
              · intro hk'; have := a.isLt; simp at hk'; omega
              · refine Fin.addCases (fun b' => ?_) (fun rest2 => ?_) rest
                · intro hk'; have := b'.isLt; simp at hk'
                · intro _; simp [mid_z, packWires, bitJoin]
          · rw [if_neg h2, mul_zero]
        · rw [if_neg h1, zero_mul]
      · intro hm; exact absurd (Finset.mem_univ mid_z) hm
  change ∑ b : Bool,
      ((s3.2 (Function.update out_r (flag2Wire n h w) false) : Matrix Bool Bool ℂ)
        (out_r (flag2Wire n h w)) b) *
      (slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (n + h)).reverse.map (embExtIdx n h w))
          (ctrlEmbedFilling (embExtIdx n h w) (statePrepSkeleton (n + h)).reverse F2_ctrl)) *
        slotCircuitMatrix (fillSkeleton ((statePrepSkeleton (w + 1)).map (embRowFlag1 n h w))
          (ctrlEmbedFilling (embRowFlag1 n h w) (statePrepSkeleton (w + 1)) F1_ctrl)))
        (Function.update out_r (flag2Wire n h w) b) inp_i = _
  simp_rw [hM21_val]
  rw [Fintype.sum_bool]
  simp only [↓reduceIte, mul_zero, zero_add, Bool.false_eq_true, s3, singleSlot, h3_out,
    U3, colUnitary2, Matrix.of_apply]
  by_cases hTri : T r i = 0
  · simp [hTri]
  · rw [hF2_of r _ i hTri rfl]
    have hsq_ne : (Real.sqrt (L : ℝ) : ℂ) ≠ 0 := by
      exact_mod_cast (Real.sqrt_ne_zero'.mpr (by exact_mod_cast hL : (0 : ℝ) < (L : ℝ)))
    simp only [α, Complex.ofReal_mul]
    field_simp [hsq_ne]

/-! ### Part 4: Amplitude amplification angle bound, 2D invariant, and Lemma 5.1 -/

/-- Elementary angle-error bound for OpenAI Lemma 5.1:
    for `L ≥ 1`, `0 ≤ ε < 1`, `√(1 - ε) ≤ σ ≤ 1`, with `θ = π/(4L+2)`, `t₀ = sin θ`,
    `β = arcsin(t₀ σ)`, we have `(sin((2L+1)β) - σ)² + cos((2L+1)β)² ≤ (5ε)²`. -/
lemma amp_angle_error_bound {L : ℕ} (hL : 1 ≤ L) {ε σ : ℝ}
    (hε0 : 0 ≤ ε) (hε1 : ε < 1) (hσ_lo : Real.sqrt (1 - ε) ≤ σ) (hσ_hi : σ ≤ 1) :
    let β := Real.arcsin (ampT0 L * σ)
    (Real.sin ((2 * (L : ℝ) + 1) * β) - σ) ^ 2 + (Real.cos ((2 * (L : ℝ) + 1) * β)) ^ 2 ≤
      (5 * ε) ^ 2 := by
  intro β
  set θ := ampTheta L
  set t₀ := ampT0 L
  have hL' : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
  have hθ_pos : 0 < θ := ampTheta_pos hL
  have hθ_le : θ ≤ Real.pi / 6 := ampTheta_le_pi_div_six hL
  have ht0_pos : 0 < t₀ := ampT0_pos hL
  have ht0_le : t₀ ≤ 1 / 2 := ampT0_le_half hL
  have hσ_pos : 0 < σ := lt_of_lt_of_le (Real.sqrt_pos.mpr (by linarith)) hσ_lo
  -- Step A: `θ = Real.arcsin t₀`
  have hθ_eq : Real.arcsin t₀ = θ :=
    Real.arcsin_sin (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  -- Step B: `0 ≤ θ - β ≤ 2 * t₀ * (1 - σ)` via Mean Value Theorem on `arcsin`
  have hβ_le_θ : β ≤ θ := by
    rw [← hθ_eq]
    exact Real.arcsin_le_arcsin (by nlinarith)
  have hdiff_le : θ - β ≤ 2 * t₀ * (1 - σ) := by
    by_cases hσ1 : σ = 1
    · subst hσ1
      have hβ1 : β = θ := by
        dsimp only [β]; rw [mul_one]; exact hθ_eq
      rw [hβ1, sub_self, sub_self, mul_zero]
    · have hlt : t₀ * σ < t₀ := mul_lt_of_lt_one_right ht0_pos (lt_of_le_of_ne hσ_hi hσ1)
      obtain ⟨c, hc, hslope⟩ := exists_hasDerivAt_eq_slope Real.arcsin
        (fun x => 1 / Real.sqrt (1 - x ^ 2)) hlt
        Real.continuous_arcsin.continuousOn
        (fun x hx => Real.hasDerivAt_arcsin
          (ne_of_gt (by
            have hpos_t0s : 0 < t₀ * σ := mul_pos ht0_pos hσ_pos
            linarith [hx.1]))
          (ne_of_lt (by linarith [hx.2, ht0_le])))
      have hc0 : 0 < c := lt_trans (by positivity) hc.1
      have hc_le : c ≤ 1 / 2 := le_trans (le_of_lt hc.2) ht0_le
      have hsqrt_ge : (1 : ℝ) / 2 ≤ Real.sqrt (1 - c ^ 2) := by
        rw [Real.le_sqrt (by norm_num) (by nlinarith)]
        nlinarith
      have hderiv_le : 1 / Real.sqrt (1 - c ^ 2) ≤ 2 := by
        rw [div_le_iff₀ (by linarith)]
        linarith
      have hsub_pos : 0 < t₀ - t₀ * σ := by linarith
      rw [hθ_eq] at hslope
      have hdiv_le : (θ - β) / (t₀ - t₀ * σ) ≤ 2 := by
        rw [← hslope]; exact hderiv_le
      have hmul := (div_le_iff₀ hsub_pos).mp hdiv_le
      linarith
  -- Step C: `1 - σ ≤ ε`
  have h1mσ : 1 - σ ≤ ε := by
    have hsqrt : 1 - ε ≤ Real.sqrt (1 - ε) := by
      rw [Real.le_sqrt (by linarith) (by linarith)]
      nlinarith
    linarith
  -- Step D: `(2L + 1) * (θ - β) + (1 - σ) ≤ 5 * ε`
  have hlin : (2 * (L : ℝ) + 1) * (θ - β) + (1 - σ) ≤ 5 * ε := by
    have ht0_le_θ : t₀ ≤ θ := Real.sin_le (le_of_lt hθ_pos)
    have hcoef : (2 * (L : ℝ) + 1) * (2 * t₀) ≤ 4 := by
      have h1 : (2 * (L : ℝ) + 1) * (2 * t₀) ≤ (2 * (L : ℝ) + 1) * (2 * θ) := by
        nlinarith
      have h2 : (2 * (L : ℝ) + 1) * (2 * θ) = Real.pi := by
        dsimp only [θ, ampTheta]
        have hden : 4 * (L : ℝ) + 2 ≠ 0 := by linarith
        field_simp [hden]; ring
      linarith [Real.pi_lt_four]
    have hstep1 : (2 * (L : ℝ) + 1) * (θ - β) ≤ (2 * (L : ℝ) + 1) * (2 * t₀ * (1 - σ)) := by
      nlinarith
    have hstep2 : (2 * (L : ℝ) + 1) * (2 * t₀ * (1 - σ)) ≤ 4 * (1 - σ) := by
      have : (2 * (L : ℝ) + 1) * (2 * t₀ * (1 - σ)) =
          ((2 * (L : ℝ) + 1) * (2 * t₀)) * (1 - σ) := by ring
      rw [this]
      exact mul_le_mul_of_nonneg_right hcoef (by linarith)
    linarith
  -- Step E: `((sin φ - 1)² + cos² φ) ≤ ((2L + 1) * (θ - β))²`
  set φ := (2 * (L : ℝ) + 1) * β
  set δ := (2 * (L : ℝ) + 1) * (θ - β)
  have hδ_nn : 0 ≤ δ := by nlinarith
  have hφ_eq : φ = Real.pi / 2 - δ := by
    have hpi2 : (2 * (L : ℝ) + 1) * θ = Real.pi / 2 := by
      dsimp only [θ, ampTheta]
      have hden : 4 * (L : ℝ) + 2 ≠ 0 := by linarith
      field_simp [hden]; ring
    dsimp only [φ, δ]
    linarith
  have harc : (Real.sin φ - 1) ^ 2 + (Real.cos φ) ^ 2 ≤ δ ^ 2 := by
    have h1 : (Real.sin φ - 1) ^ 2 + (Real.cos φ) ^ 2 = 2 - 2 * Real.sin φ := by
      have := Real.sin_sq_add_cos_sq φ
      nlinarith
    rw [h1, hφ_eq, Real.sin_pi_div_two_sub]
    have hcos_half : Real.cos δ = 1 - 2 * (Real.sin (δ / 2)) ^ 2 := by
      have h2 := Real.cos_two_mul (δ / 2)
      have hs := Real.sin_sq_add_cos_sq (δ / 2)
      rw [show 2 * (δ / 2) = δ by ring] at h2
      linarith
    rw [hcos_half]
    have hsin_abs : |Real.sin (δ / 2)| ≤ |δ / 2| := Real.abs_sin_le_abs
    have hsin_sq : (Real.sin (δ / 2)) ^ 2 ≤ (δ / 2) ^ 2 := by
      rw [← sq_abs (Real.sin (δ / 2)), ← sq_abs (δ / 2)]
      exact pow_le_pow_left₀ (abs_nonneg _) hsin_abs 2
    nlinarith
  -- Step F: Triangle inequality `(sin φ - σ)² + cos² φ ≤ (δ + (1 - σ))² ≤ (5ε)²`
  have htri : (Real.sin φ - σ) ^ 2 + (Real.cos φ) ^ 2 ≤ (δ + (1 - σ)) ^ 2 := by
    have hident : (Real.sin φ - σ) ^ 2 + (Real.cos φ) ^ 2 =
        ((Real.sin φ - 1) ^ 2 + (Real.cos φ) ^ 2) + 2 * (1 - σ) * (Real.sin φ - 1) + (1 - σ) ^ 2 := by
      ring
    have hsin_le1 : Real.sin φ - 1 ≤ 0 := by linarith [Real.sin_le_one φ]
    have hcross : 2 * (1 - σ) * (Real.sin φ - 1) ≤ 2 * δ * (1 - σ) := by nlinarith
    nlinarith
  have hfinal : (δ + (1 - σ)) ^ 2 ≤ (5 * ε) ^ 2 := by
    have hnn : 0 ≤ δ + (1 - σ) := by linarith
    exact pow_le_pow_left₀ hnn hlin 2
  exact htri.trans hfinal

/-- Fixed skeleton of the amplified encoder in Lemma 5.1. -/
def ampSkeleton (n h w L : ℕ) : SlotSkeleton (encTotalWires n h w) :=
  let hw : 0 < encTotalWires n h w := by dsimp [encTotalWires]; omega
  let roundSkel : SlotSkeleton (encTotalWires n h w) :=
    [⟨0, hw⟩] ++ (blockBSkeleton n h w).reverse ++ [⟨0, hw⟩] ++ blockBSkeleton n h w
  blockBSkeleton n h w ++ repeatSkel roundSkel L

lemma length_ampSkeleton (n h w L : ℕ) :
    (ampSkeleton n h w L).length = (2 * L + 1) * encTotalWires n h w + 2 * L := by
  simp only [ampSkeleton, List.length_append, length_repeatSkel, List.length_reverse,
    length_blockBSkeleton, List.length_singleton]
  ring

/-- Helper: trig identities for Grover's 2D plane rotation. -/
lemma grover_sin_step (α β : ℝ) :
    2 * Real.cos (α + β) * Real.sin β + Real.sin α = Real.sin (α + 2 * β) := by
  have h1 := Real.cos_add α β
  have h2 := Real.sin_add α (2 * β)
  have h3 := Real.sin_two_mul β
  have h4 := Real.cos_two_mul β
  have h5 := Real.sin_sq_add_cos_sq β
  rw [h1, h2, h3, h4]
  linear_combination -2 * Real.sin α * h5

lemma grover_cos_step (α β : ℝ) :
    2 * Real.cos (α + β) * Real.cos β - Real.cos α = Real.cos (α + 2 * β) := by
  have h1 := Real.cos_add α β
  have h2 := Real.cos_add α (2 * β)
  have h3 := Real.sin_two_mul β
  have h4 := Real.cos_two_mul β
  rw [h1, h2, h3, h4]
  ring

/-- OpenAI Lemma 5.1: Any row-`L`-sparse near-isometry `T : ℂ^d → ℂ^Row` with
    `(1 - ε) I ≤ Tᴴ T ≤ I` (`0 ≤ ε < 1`) admits a filling of `ampSkeleton n h w L`
    approximating `J * T` on `ι` to operator-norm error at most `5 * ε`. -/
theorem exists_amp_filling {Row : Type*} [Fintype Row] [DecidableEq Row]
    {n w d L : ℕ} (hL : 1 ≤ L) (hd : d ≤ 2 ^ n)
    (encRow : Row ↪ BitString w)
    (T : Matrix Row (Fin d) ℂ)
    {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε < 1)
    (hsparse : ∀ r : Row, (Finset.univ.filter fun i : Fin d => T r i ≠ 0).card ≤ L)
    (hiso : ∀ x : Fin d → ℂ,
      (1 - ε) * (∑ i, ‖x i‖ ^ 2) ≤ ∑ r, ‖(T *ᵥ x) r‖ ^ 2 ∧
      ∑ r, ‖(T *ᵥ x) r‖ ^ 2 ≤ ∑ i, ‖x i‖ ^ 2) :
    let h := Nat.clog 2 (L + 1)
    ∃ F : Filling (ampSkeleton n h w L),
      ‖slotCircuitMatrix (fillSkeleton (ampSkeleton n h w L) F) * encInputMat n h w d hd -
        encOutputMat n h w encRow * T‖ ≤ 5 * ε := by
  classical
  intro h
  have hcol : ∀ i : Fin d, ∑ r : Row, ‖T r i‖ ^ 2 ≤ 1 := by
    intro i
    let ei : Fin d → ℂ := fun j => if j = i then 1 else 0
    have hhi := (hiso ei).2
    have hin : ∑ j : Fin d, ‖ei j‖ ^ 2 = 1 := by
      rw [Finset.sum_eq_single i]
      · simp [ei]
      · intro j _ hji; simp [ei, hji]
      · intro hm; exact absurd (Finset.mem_univ i) hm
    have hmul : ∀ r : Row, (T *ᵥ ei) r = T r i := by
      intro r
      simp only [Matrix.mulVec, dotProduct, ei]
      rw [Finset.sum_eq_single i]
      · simp
      · intro j _ hji; simp [hji]
      · intro hm; exact absurd (Finset.mem_univ i) hm
    simp_rw [hmul] at hhi
    linarith
  obtain ⟨FB, hFB⟩ := exists_blockB_filling hL hd encRow T hsparse hcol
  -- Construct the filling F of ampSkeleton n h w L
  let sQ := reflectQSlot n h w encRow
  let sP := reflectP0Slot n h w d
  let hw : 0 < encTotalWires n h w := by dsimp [encTotalWires]; omega
  let Fround : Filling ([⟨0, hw⟩] ++ (blockBSkeleton n h w).reverse ++ [⟨0, hw⟩] ++
      blockBSkeleton n h w) :=
    appendFilling
      (appendFilling
        (appendFilling
          (singleSlotFilling sQ)
          (adjointFilling FB))
        (singleSlotFilling sP))
      FB
  let F : Filling (ampSkeleton n h w L) :=
    appendFilling FB (repeatFilling Fround L)
  refine ⟨F, ?_⟩
  set B := slotCircuitMatrix (fillSkeleton (blockBSkeleton n h w) FB)
  set ι := encInputMat n h w d hd
  set J := encOutputMat n h w encRow
  set P₀ := ι * ιᴴ
  set Q := J * Jᴴ
  set G := (B * ((2 : ℂ) • P₀ - 1) * Bᴴ) * (1 - (2 : ℂ) • Q)
  have hB_u : B ∈ Matrix.unitaryGroup (BitString (encTotalWires n h w)) ℂ :=
    slotCircuitMatrix_mem_unitaryGroup _
  have hB_left : Bᴴ * B = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hB_u
  have hB_right : B * Bᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hB_u
  have hι_iso : ιᴴ * ι = 1 := encInputMat_isometry n h w d hd
  have hJ_iso : Jᴴ * J = 1 := encOutputMat_isometry n h w encRow
  have hFround_mat :
      slotCircuitMatrix (fillSkeleton _ Fround) = G := by
    have hsQ_fill : fillSkeleton [⟨0, hw⟩] (singleSlotFilling sQ) = [sQ] :=
      fillSkeleton_singleSlotFilling sQ
    have hsP_fill : fillSkeleton [⟨0, hw⟩] (singleSlotFilling sP) = [sP] :=
      fillSkeleton_singleSlotFilling sP
    simp only [Fround, fillSkeleton_appendFilling, hsQ_fill, hsP_fill,
      fillSkeleton_adjointFilling, slotCircuitMatrix_append, slotCircuitMatrix_cons,
      slotCircuitMatrix_nil, Matrix.one_mul, slotCircuitMatrix_adjoint,
      slotMatrix_reflectQSlot, slotMatrix_reflectP0Slot n h w d hd, sQ, sP]
    simp only [G, B, P₀, Q, ι, J, Matrix.mul_assoc]
  have hU_eq :
      slotCircuitMatrix (fillSkeleton (ampSkeleton n h w L) F) = G ^ L * B := by
    simp only [ampSkeleton, F, fillSkeleton_appendFilling, slotCircuitMatrix_append,
      slotCircuitMatrix_repeatFilling, hFround_mat, B]
  rw [hU_eq]
  -- Spectral theorem on Hermitian `A = Tᴴ * T`
  let A : Matrix (Fin d) (Fin d) ℂ := Tᴴ * T
  have hA : A.IsHermitian := Matrix.isHermitian_conjTranspose_mul_self T
  let R : Matrix.unitaryGroup (Fin d) ℂ := hA.eigenvectorUnitary
  let ev : Fin d → ℝ := hA.eigenvalues
  have hR_left : (R : Matrix (Fin d) (Fin d) ℂ)ᴴ * (R : Matrix (Fin d) (Fin d) ℂ) = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp R.2
  have hR_right : (R : Matrix (Fin d) (Fin d) ℂ) * (R : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp R.2
  have hR_diag : (R : Matrix (Fin d) (Fin d) ℂ)ᴴ * A * (R : Matrix (Fin d) (Fin d) ℂ) =
      Matrix.diagonal (fun j => (ev j : ℂ)) := by
    have hspec : A = (R : Matrix (Fin d) (Fin d) ℂ) * Matrix.diagonal (RCLike.ofReal ∘ ev) *
        (R : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
      simpa [R, ev, Unitary.conjStarAlgAut_apply, Matrix.star_eq_conjTranspose] using
        hA.spectral_theorem
    calc (R : Matrix (Fin d) (Fin d) ℂ)ᴴ * A * (R : Matrix (Fin d) (Fin d) ℂ)
        = ((R : Matrix (Fin d) (Fin d) ℂ)ᴴ * (R : Matrix (Fin d) (Fin d) ℂ)) *
            Matrix.diagonal (RCLike.ofReal ∘ ev) *
            ((R : Matrix (Fin d) (Fin d) ℂ)ᴴ * (R : Matrix (Fin d) (Fin d) ℂ)) := by
          rw [hspec]; simp only [Matrix.mul_assoc]
      _ = Matrix.diagonal (fun j => (ev j : ℂ)) := by
          rw [hR_left, Matrix.one_mul, Matrix.mul_one]; rfl
  -- Right singular vectors `v j` (columns of `R`)
  let v : Fin d → (Fin d → ℂ) := fun j i => (R : Matrix (Fin d) (Fin d) ℂ) i j
  have hv_ortho : ∀ j k : Fin d, star (v j) ⬝ᵥ v k = if j = k then 1 else 0 := by
    intro j k
    have h := congrFun (congrFun hR_left j) k
    simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, dotProduct, v] using h
  have hv_norm : ∀ j : Fin d, ∑ i : Fin d, ‖v j i‖ ^ 2 = 1 := by
    intro j
    apply Complex.ofReal_injective
    rw [sum_norm_sq_eq_star_dotProduct, hv_ortho j j, if_pos rfl, Complex.ofReal_one]
  have hTv_inner : ∀ j k : Fin d, star (T *ᵥ v j) ⬝ᵥ (T *ᵥ v k) = if j = k then (ev j : ℂ) else 0 := by
    intro j k
    have h1 : star (T *ᵥ v j) ⬝ᵥ (T *ᵥ v k) =
        ((R : Matrix (Fin d) (Fin d) ℂ)ᴴ * A * (R : Matrix (Fin d) (Fin d) ℂ)) j k := by
      have hTR : (R : Matrix (Fin d) (Fin d) ℂ)ᴴ * A * (R : Matrix (Fin d) (Fin d) ℂ) =
          (T * (R : Matrix (Fin d) (Fin d) ℂ))ᴴ * (T * (R : Matrix (Fin d) (Fin d) ℂ)) := by
        simp only [A, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      rw [hTR, Matrix.mul_apply]
      simp only [dotProduct, Pi.star_apply, Matrix.conjTranspose_apply, Matrix.mulVec,
        Matrix.mul_apply, v]
    rw [h1, hR_diag, Matrix.diagonal_apply]
  have hev_bounds : ∀ j : Fin d, 1 - ε ≤ ev j ∧ ev j ≤ 1 := by
    intro j
    have hnorm := hiso (v j)
    rw [hv_norm j, mul_one] at hnorm
    have heq : ∑ r : Row, ‖(T *ᵥ v j) r‖ ^ 2 = ev j := by
      apply Complex.ofReal_injective
      rw [sum_norm_sq_eq_star_dotProduct, hTv_inner j j, if_pos rfl]
    rw [heq] at hnorm
    exact hnorm
  -- Singular values `σ j = √(ev j) ∈ [√(1 - ε), 1]` (all strictly positive!)
  let σ : Fin d → ℝ := fun j => Real.sqrt (ev j)
  have hσ_lo : ∀ j, Real.sqrt (1 - ε) ≤ σ j := fun j => Real.sqrt_le_sqrt (hev_bounds j).1
  have hσ_hi : ∀ j, σ j ≤ 1 := fun j => by
    calc σ j ≤ Real.sqrt 1 := Real.sqrt_le_sqrt (hev_bounds j).2
      _ = 1 := Real.sqrt_one
  have hσ_pos : ∀ j, 0 < σ j := fun j =>
    lt_of_lt_of_le (Real.sqrt_pos.mpr (by linarith)) (hσ_lo j)
  have hσ_sq : ∀ j, σ j ^ 2 = ev j := fun j =>
    Real.sq_sqrt (le_trans (by linarith) (hev_bounds j).1)
  -- Orthonormal good vectors `e j = σ_j⁻¹ (J * T) v_j` and bad vectors `e' j`
  let e : Fin d → (BitString (encTotalWires n h w) → ℂ) :=
    fun j => ((σ j : ℂ)⁻¹) • ((J * T) *ᵥ v j)
  let b : Fin d → (BitString (encTotalWires n h w) → ℂ) :=
    fun j => (B * ι) *ᵥ v j
  let β : Fin d → ℝ := fun j => Real.arcsin (ampT0 L * σ j)
  have hsinβ : ∀ j, Real.sin (β j) = ampT0 L * σ j := fun j =>
    Real.sin_arcsin
      (by have := ampT0_pos hL; have := hσ_pos j; nlinarith)
      (by have := ampT0_le_half hL; have := hσ_hi j; have := hσ_pos j; nlinarith)
  have hcosβ_pos : ∀ j, 0 < Real.cos (β j) := by
    intro j
    rw [Real.cos_arcsin]
    apply Real.sqrt_pos.mpr
    have h1 : 0 < ampT0 L * σ j := mul_pos (ampT0_pos hL) (hσ_pos j)
    have h2 : ampT0 L * σ j ≤ 1 / 2 := by
      calc ampT0 L * σ j ≤ (1 / 2) * 1 :=
            mul_le_mul (ampT0_le_half hL) (hσ_hi j) (le_of_lt (hσ_pos j)) (by norm_num)
        _ = 1 / 2 := mul_one _
    nlinarith
  let e' : Fin d → (BitString (encTotalWires n h w) → ℂ) :=
    fun j => ((Real.cos (β j) : ℂ)⁻¹) • (b j - ((Real.sin (β j) : ℂ) • e j))
  -- Key properties of `e`, `b`, `e'`, `Q`, `B * P₀ * Bᴴ`
  have hQ_J : Q * J = J := by
    simp only [Q, Matrix.mul_assoc, hJ_iso, Matrix.mul_one]
  have hQ_e : ∀ j, Q *ᵥ e j = e j := by
    intro j
    simp only [e, Matrix.mulVec_smul, Matrix.mulVec_mulVec]
    rw [← Matrix.mul_assoc, hQ_J]
  have hQ_b : ∀ j, Q *ᵥ b j = ((Real.sin (β j) : ℂ)) • e j := by
    intro j
    have h1 : Q *ᵥ b j = (J * (Jᴴ * B * ι)) *ᵥ v j := by
      simp only [b, Q, Matrix.mulVec_mulVec, Matrix.mul_assoc]
    rw [h1, hFB, Matrix.mul_smul, Matrix.smul_mulVec, hsinβ j]
    simp only [e, smul_smul, Complex.ofReal_mul]
    have hσne : (σ j : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hσ_pos j))
    congr 1; field_simp [hσne]
  have hQ_e' : ∀ j, Q *ᵥ e' j = 0 := by
    intro j
    simp only [e', Matrix.mulVec_smul, Matrix.mulVec_sub, hQ_b j, hQ_e j, sub_self, smul_zero]
  have hb_decomp : ∀ j, b j = (Real.sin (β j) : ℂ) • e j + (Real.cos (β j) : ℂ) • e' j := by
    intro j
    have hcne : (Real.cos (β j) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hcosβ_pos j))
    simp only [e', smul_smul, mul_inv_cancel₀ hcne, one_smul, add_sub_cancel]
  have he_ortho : ∀ j k : Fin d, star (e j) ⬝ᵥ e k = if j = k then 1 else 0 := by
    intro j k
    have h1 : star ((J * T) *ᵥ v j) ⬝ᵥ ((J * T) *ᵥ v k) = star (T *ᵥ v j) ⬝ᵥ (T *ᵥ v k) := by
      rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.star_mulVec,
        Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul, hJ_iso, Matrix.vecMul_one]
    simp only [e, star_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul]
    rw [h1, hTv_inner j k]
    by_cases hjk : j = k
    · subst hjk
      rw [if_pos rfl, if_pos rfl]
      have hσne : (σ j : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hσ_pos j))
      have hst : star ((σ j : ℂ)⁻¹) = (σ j : ℂ)⁻¹ := by
        simp [Complex.star_def, Complex.conj_ofReal]
      rw [hst, ← hσ_sq j]
      push_cast; field_simp [hσne]
    · simp [hjk]
  have hb_ortho : ∀ j k : Fin d, star (b j) ⬝ᵥ b k = if j = k then 1 else 0 := by
    intro j k
    simp only [b]
    rw [Matrix.star_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul,
      ← Matrix.dotProduct_mulVec]
    have hBi : (B * ι)ᴴ * (B * ι) = 1 := by
      rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Bᴴ B, hB_left,
        Matrix.one_mul, hι_iso]
    rw [hBi, Matrix.one_mulVec, hv_ortho j k]
  have he_e'_ortho : ∀ j k : Fin d, star (e j) ⬝ᵥ e' k = 0 := by
    intro j k
    have hQH : Qᴴ = Q := by simp [Q, Matrix.conjTranspose_mul]
    calc star (e j) ⬝ᵥ e' k
        = star (Q *ᵥ e j) ⬝ᵥ e' k := by rw [hQ_e j]
      _ = star (e j) ⬝ᵥ (Q *ᵥ e' k) := by
          rw [Matrix.star_mulVec, hQH, Matrix.dotProduct_mulVec]
      _ = 0 := by rw [hQ_e' k, dotProduct_zero]
  have he'_e_ortho : ∀ j k : Fin d, star (e' j) ⬝ᵥ e k = 0 := by
    intro j k
    have h := congrArg star (he_e'_ortho k j)
    simp only [dotProduct, Pi.star_apply, star_sum, star_mul', star_star, star_zero] at h
    rw [← h]
    refine Finset.sum_congr rfl fun x _ => mul_comm _ _
  have he'_ortho : ∀ j k : Fin d, star (e' j) ⬝ᵥ e' k = if j = k then 1 else 0 := by
    intro j k
    have hb_exp := hb_ortho j k
    rw [hb_decomp j, hb_decomp k] at hb_exp
    simp only [star_add, star_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
      dotProduct_smul, smul_eq_mul, he_ortho, he_e'_ortho, he'_e_ortho, mul_zero, add_zero,
      zero_add] at hb_exp
    have hst_sin : star ((Real.sin (β j) : ℝ) : ℂ) = (Real.sin (β j) : ℂ) := by
      rw [Complex.star_def, Complex.conj_ofReal]
    have hst_cos : star ((Real.cos (β j) : ℝ) : ℂ) = (Real.cos (β j) : ℂ) := by
      rw [Complex.star_def, Complex.conj_ofReal]
    rw [hst_sin, hst_cos] at hb_exp
    have hcj : (Real.cos (β j) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hcosβ_pos j))
    have hck : (Real.cos (β k) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hcosβ_pos k))
    by_cases hjk : j = k
    · subst hjk
      rw [if_pos rfl] at hb_exp ⊢
      have hsc : (Real.sin (β j) : ℂ) * (Real.sin (β j) : ℂ) +
          (Real.cos (β j) : ℂ) * (Real.cos (β j) : ℂ) = 1 := by
        exact_mod_cast (by simpa [sq] using Real.sin_sq_add_cos_sq (β j))
      have hmul : (Real.cos (β j) : ℂ) * ((Real.cos (β j) : ℂ) * (star (e' j) ⬝ᵥ e' j)) =
          (Real.cos (β j) : ℂ) * ((Real.cos (β j) : ℂ) * 1) := by
        linear_combination hb_exp - hsc
      exact mul_left_cancel₀ hcj (mul_left_cancel₀ hcj hmul)
    · rw [if_neg hjk] at hb_exp ⊢
      simp only [mul_zero, zero_add] at hb_exp
      have hmul : (Real.cos (β k) : ℂ) * ((Real.cos (β j) : ℂ) * (star (e' j) ⬝ᵥ e' k)) = 0 := by
        linear_combination hb_exp
      have h1 : (Real.cos (β j) : ℂ) * (star (e' j) ⬝ᵥ e' k) = 0 :=
        mul_left_cancel₀ hck (by simpa using hmul)
      exact mul_left_cancel₀ hcj (by simpa using h1)
  -- Action of `B * P₀ * Bᴴ` as sum of rank-1 projections `∑ k, ⟨b k, ·⟩ b k`
  have hBPB_mulVec : ∀ y : BitString (encTotalWires n h w) → ℂ,
      (B * P₀ * Bᴴ) *ᵥ y = ∑ k : Fin d, (star (b k) ⬝ᵥ y) • b k := by
    intro y
    have hP₀_R : B * P₀ * Bᴴ = (B * ι * (R : Matrix (Fin d) (Fin d) ℂ)) *
        (B * ι * (R : Matrix (Fin d) (Fin d) ℂ))ᴴ := by
      simp only [P₀, Matrix.conjTranspose_mul, Matrix.mul_assoc]
      rw [← Matrix.mul_assoc (R : Matrix (Fin d) (Fin d) ℂ), hR_right, Matrix.one_mul]
    have hcol_b : ∀ (out : BitString (encTotalWires n h w)) (k : Fin d),
        (B * ι * (R : Matrix (Fin d) (Fin d) ℂ)) out k = b k out := by
      intro out k
      simp only [b, Matrix.mulVec, dotProduct, Matrix.mul_apply, v]
    ext out
    rw [hP₀_R, Matrix.mulVec, dotProduct]
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Finset.sum_apply, Pi.smul_apply,
      smul_eq_mul, hcol_b, dotProduct, Pi.star_apply, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    refine Finset.sum_congr rfl fun out' _ => by ring
  -- One Grover step on `sin α • e j + cos α • e' j`
  have hG_step : ∀ (j : Fin d) (α : ℝ),
      G *ᵥ ((Real.sin α : ℂ) • e j + (Real.cos α : ℂ) • e' j) =
        (Real.sin (α + 2 * β j) : ℂ) • e j + (Real.cos (α + 2 * β j) : ℂ) • e' j := by
    intro j α
    set u := (Real.sin α : ℂ) • e j + (Real.cos α : ℂ) • e' j
    have hQ_act : (1 - (2 : ℂ) • Q) *ᵥ u =
        (-(Real.sin α : ℂ)) • e j + (Real.cos α : ℂ) • e' j := by
      have hQ_u : Q *ᵥ u = (Real.sin α : ℂ) • e j := by
        calc Q *ᵥ u
            = Q *ᵥ ((Real.sin α : ℂ) • e j) + Q *ᵥ ((Real.cos α : ℂ) • e' j) :=
              Matrix.mulVec_add Q _ _
          _ = (Real.sin α : ℂ) • (Q *ᵥ e j) + (Real.cos α : ℂ) • (Q *ᵥ e' j) :=
              congr_arg₂ (· + ·) (Matrix.mulVec_smul Q _ (e j)) (Matrix.mulVec_smul Q _ (e' j))
          _ = (Real.sin α : ℂ) • e j := by rw [hQ_e j, hQ_e' j, smul_zero, add_zero]
      rw [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec, hQ_u]
      ext out; simp [u]; ring
    have hproj_act : ∀ k : Fin d,
        star (b k) ⬝ᵥ ((1 - (2 : ℂ) • Q) *ᵥ u) =
          if k = j then (Real.cos (α + β j) : ℂ) else 0 := by
      intro k
      rw [hQ_act, hb_decomp k]
      simp only [star_add, star_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
        dotProduct_smul, smul_eq_mul, he_ortho, he'_ortho, he_e'_ortho, he'_e_ortho,
        mul_zero, add_zero, zero_add]
      have hst_sin : star ((Real.sin (β k) : ℝ) : ℂ) = (Real.sin (β k) : ℂ) := by
        rw [Complex.star_def, Complex.conj_ofReal]
      have hst_cos : star ((Real.cos (β k) : ℝ) : ℂ) = (Real.cos (β k) : ℂ) := by
        rw [Complex.star_def, Complex.conj_ofReal]
      rw [hst_sin, hst_cos]
      by_cases hkj : k = j
      · subst hkj
        rw [if_pos rfl, if_pos rfl, Real.cos_add]
        push_cast; ring
      · simp [hkj]
    have hBPB_eq : B * ((2 : ℂ) • P₀ - 1) * Bᴴ = (2 : ℂ) • (B * P₀ * Bᴴ) - 1 := by
      rw [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, hB_right]
      simp [Matrix.mul_smul, Matrix.smul_mul]
    rw [show G *ᵥ u = (B * ((2 : ℂ) • P₀ - 1) * Bᴴ) *ᵥ ((1 - (2 : ℂ) • Q) *ᵥ u) by
      simp [G, Matrix.mulVec_mulVec]]
    rw [hBPB_eq, Matrix.sub_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec, hBPB_mulVec]
    simp_rw [hproj_act]
    rw [Finset.sum_eq_single j]
    · rw [if_pos rfl, hb_decomp j, hQ_act]
      ext out
      simp only [Pi.sub_apply, Pi.smul_apply, Pi.add_apply, smul_eq_mul]
      have hs := congrArg (fun r : ℝ => (r : ℂ)) (grover_sin_step α (β j))
      have hc := congrArg (fun r : ℝ => (r : ℂ)) (grover_cos_step α (β j))
      simp only [Complex.ofReal_sub, Complex.ofReal_add, Complex.ofReal_mul,
        Complex.ofReal_ofNat] at hs hc
      rw [← hs, ← hc]
      ring
    · intro k _ hkj; simp [hkj]
    · intro hm; exact absurd (Finset.mem_univ j) hm
  -- Induction for `m` rounds: `(G ^ m * (B * ι)) *ᵥ v j = sin((2m+1)β j) e j + cos((2m+1)β j) e' j`
  have hG_pow : ∀ (m : ℕ) (j : Fin d),
      (G ^ m * (B * ι)) *ᵥ v j =
        (Real.sin ((2 * (m : ℝ) + 1) * β j) : ℂ) • e j +
        (Real.cos ((2 * (m : ℝ) + 1) * β j) : ℂ) • e' j := by
    intro m
    induction m with
    | zero =>
      intro j
      simp only [pow_zero, Matrix.one_mul, Nat.cast_zero, mul_zero, zero_add, one_mul]
      exact hb_decomp j
    | succ m ih =>
      intro j
      rw [pow_succ', Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ih j, hG_step j]
      have harg : (2 * (m : ℝ) + 1) * β j + 2 * β j = (2 * ((m + 1 : ℕ) : ℝ) + 1) * β j := by
        push_cast; ring
      rw [harg]
  -- Now bound operator norm `‖(G ^ L * B) * ι - J * T‖ ≤ 5 * ε`
  rw [l2_opNorm_le_iff (by positivity : (0 : ℝ) ≤ 5 * ε)]
  intro x
  let M := G ^ L * B * ι - J * T
  -- Expand `x = ∑ j, c j • v j` with `c = Rᴴ *ᵥ x`
  let c : Fin d → ℂ := (R : Matrix (Fin d) (Fin d) ℂ)ᴴ *ᵥ x
  have hx_exp : x = ∑ j : Fin d, c j • v j := by
    have hRx : (R : Matrix (Fin d) (Fin d) ℂ) *ᵥ c = x := by
      simp only [c, Matrix.mulVec_mulVec, hR_right, Matrix.one_mulVec]
    rw [← hRx]
    ext i
    simp only [Matrix.mulVec, dotProduct, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, v, mul_comm]
  have hc_norm : ∑ j : Fin d, ‖c j‖ ^ 2 = ∑ i : Fin d, ‖x i‖ ^ 2 := by
    have hR'_iso : (R : Matrix (Fin d) (Fin d) ℂ)ᴴᴴ * (R : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
      rw [Matrix.conjTranspose_conjTranspose]; exact hR_right
    exact l2_opNorm_isometry_mul_vec_sq hR'_iso x
  -- Action of `M` on `v j`
  let a_s : Fin d → ℝ := fun j => Real.sin ((2 * (L : ℝ) + 1) * β j) - σ j
  let a_c : Fin d → ℝ := fun j => Real.cos ((2 * (L : ℝ) + 1) * β j)
  have hMv : ∀ j : Fin d, M *ᵥ v j = (a_s j : ℂ) • e j + (a_c j : ℂ) • e' j := by
    intro j
    have hJT : (J * T) *ᵥ v j = (σ j : ℂ) • e j := by
      have hσne : (σ j : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (hσ_pos j))
      simp only [e, smul_smul, mul_inv_cancel₀ hσne, one_smul]
    simp only [M, Matrix.sub_mulVec, Matrix.mul_assoc, hG_pow L j, hJT]
    ext out
    simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul, a_s, a_c, Complex.ofReal_sub]
    ring
  have hMv_inner : ∀ j k : Fin d,
      star (M *ᵥ v j) ⬝ᵥ (M *ᵥ v k) =
        if j = k then (((a_s j ^ 2 + a_c j ^ 2 : ℝ)) : ℂ) else 0 := by
    intro j k
    rw [hMv j, hMv k]
    simp only [star_add, star_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
      dotProduct_smul, smul_eq_mul, he_ortho, he'_ortho, he_e'_ortho, he'_e_ortho,
      mul_zero, add_zero, zero_add]
    have hs : star ((a_s j : ℝ) : ℂ) = (a_s j : ℂ) := by simp [Complex.star_def, Complex.conj_ofReal]
    have hc : star ((a_c j : ℝ) : ℂ) = (a_c j : ℂ) := by simp [Complex.star_def, Complex.conj_ofReal]
    rw [hs, hc]
    by_cases hjk : j = k
    · subst hjk; simp [sq]
    · simp [hjk]
  have hMx : M *ᵥ x = ∑ j : Fin d, c j • (M *ᵥ v j) := by
    rw [hx_exp, Matrix.mulVec_sum]
    refine Finset.sum_congr rfl fun j _ => Matrix.mulVec_smul M (c j) (v j)
  have hMx_norm :
      ∑ out : BitString (encTotalWires n h w), ‖(M *ᵥ x) out‖ ^ 2 =
        ∑ j : Fin d, ‖c j‖ ^ 2 * (a_s j ^ 2 + a_c j ^ 2) := by
    apply Complex.ofReal_injective
    rw [sum_norm_sq_eq_star_dotProduct, hMx, star_sum, sum_dotProduct]
    simp only [dotProduct_sum, star_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul,
      hMv_inner]
    push_cast
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Finset.sum_eq_single j]
    · rw [if_pos rfl]
      have hcn : c j * star (c j) = (‖c j‖ : ℂ) ^ 2 := by
        rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.ofReal_pow]
      calc c j * (star (c j) * (((a_s j : ℂ) ^ 2 + (a_c j : ℂ) ^ 2)))
          = (c j * star (c j)) * ((a_s j : ℂ) ^ 2 + (a_c j : ℂ) ^ 2) := by ring
        _ = (‖c j‖ : ℂ) ^ 2 * ((a_s j : ℂ) ^ 2 + (a_c j : ℂ) ^ 2) := by rw [hcn]
    · intro k _ hkj; simp [Ne.symm hkj]
    · intro hm; exact absurd (Finset.mem_univ j) hm
  rw [show G ^ L * B * ι - J * T = M from rfl, hMx_norm, ← hc_norm, Finset.mul_sum]
  refine Finset.sum_le_sum fun j _ => ?_
  rw [mul_comm]
  exact mul_le_mul_of_nonneg_right
    (amp_angle_error_bound hL hε0 hε1 (hσ_lo j) (hσ_hi j)) (sq_nonneg _)

/-! ### Part 5: Multi-QFT layer and Proposition 5.2 -/

/-- Embedding of the `freqQubits n L` frequency wires into `encTotalWires n (Nat.clog 2 (L+1)) (freqQubits n L + n)`. -/
def embFreq (n L : ℕ) :
    Fin (freqQubits n L) ↪ Fin (encTotalWires n (Nat.clog 2 (L + 1)) (freqQubits n L + n)) where
  toFun j := Fin.natAdd n (Fin.natAdd (Nat.clog 2 (L + 1)) (Fin.castAdd 2 (Fin.castAdd n j)))
  inj' j₁ j₂ hEq := by
    have hv := congrArg Fin.val hEq
    simp only [Fin.val_natAdd, Fin.val_castAdd] at hv
    exact Fin.ext (by omega)

lemma embFreq_apply (n L : ℕ) (j : Fin (freqQubits n L)) :
    embFreq n L j =
      Fin.natAdd n (Fin.natAdd (Nat.clog 2 (L + 1)) (Fin.castAdd 2 (Fin.castAdd n j))) :=
  rfl

lemma embFreq_val (n L : ℕ) (j : Fin (freqQubits n L)) :
    (embFreq n L j).val = n + Nat.clog 2 (L + 1) + j.val := by
  rw [embFreq_apply]
  simp [add_assoc]

lemma mem_range_embFreq_iff (n L : ℕ)
    (k : Fin (encTotalWires n (Nat.clog 2 (L + 1)) (freqQubits n L + n))) :
    k ∈ Set.range (embFreq n L) ↔
      n + Nat.clog 2 (L + 1) ≤ k.val ∧ k.val < n + Nat.clog 2 (L + 1) + freqQubits n L := by
  constructor
  · rintro ⟨j, rfl⟩
    rw [embFreq_val]; have := j.isLt; omega
  · rintro ⟨h1, h2⟩
    refine ⟨⟨k.val - (n + Nat.clog 2 (L + 1)), by omega⟩, Fin.ext ?_⟩
    rw [embFreq_val]; dsimp only; omega

/-- Fixed multi-QFT slot circuit embedded onto the frequency register. -/
def qftLayer (n L : ℕ) :
    List (Slot (encTotalWires n (Nat.clog 2 (L + 1)) (freqQubits n L + n))) :=
  embedSlotCircuit (embFreq n L) (multiQftSlotCircuit (freqDims L) (freqBits n L))

lemma length_qftLayer_le (n L : ℕ) :
    (qftLayer n L).length ≤ 3 * freqQubits n L := by
  simp only [qftLayer, length_embedSlotCircuit, freqQubits]
  have h := length_multiQftSlotCircuit (freqDims L) (freqBits n L)
  linarith

/-- Row encoding `(z, a) ↦ bitJoin z (natToBitString n a.val)` into `BitString (freqQubits n L + n)`. -/
def fieldRowEmb (n k L : ℕ) (hk : k ≤ 2 ^ n) :
    (PhaseLabel n L × Fin k) ↪ BitString (freqQubits n L + n) where
  toFun p := bitJoin p.1 (natToBitString n p.2.val)
  inj' p₁ p₂ hEq := by
    have h := bitJoin_eq_iff.mp hEq
    exact Prod.ext h.1 (natToBitString_inj hk h.2)

lemma fieldRowEmb_apply (n k L : ℕ) (hk : k ≤ 2 ^ n) (p : PhaseLabel n L × Fin k) :
    fieldRowEmb n k L hk p = bitJoin p.1 (natToBitString n p.2.val) :=
  rfl

/-- Intertwining: `slotCircuitMatrix (qftLayer n L) * J = J * multiQftTensor n k L`. -/
lemma slotCircuitMatrix_qftLayer_mul_output (n k L : ℕ) (hk : k ≤ 2 ^ n) :
    slotCircuitMatrix (qftLayer n L) *
      encOutputMat n (Nat.clog 2 (L + 1)) (freqQubits n L + n) (fieldRowEmb n k L hk) =
    encOutputMat n (Nat.clog 2 (L + 1)) (freqQubits n L + n) (fieldRowEmb n k L hk) *
      multiQftTensor n k L := by
  classical
  ext out q
  rcases q with ⟨w₀, a₀⟩
  simp only [Matrix.mul_apply, encOutputMat, Matrix.of_apply, multiQftTensor]
  rw [Finset.sum_eq_single
    (encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n) (fieldRowEmb n k L hk (w₀, a₀)))]
  · simp only [↓reduceIte, mul_one, qftLayer, slotCircuitMatrix_embedSlotCircuit]
    have hinp_comp : ∀ (z : PhaseLabel n L) (a : Fin k),
        encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n)
          (fieldRowEmb n k L hk (z, a)) ∘ embFreq n L = z := by
      intro z a
      ext j
      simp only [Function.comp_apply, embFreq_apply, fieldRowEmb_apply]
      simp [encOutputBits, bitJoin]
    by_cases hout :
        ∀ t : Fin (encTotalWires n (Nat.clog 2 (L + 1)) (freqQubits n L + n)),
          t ∉ Set.range (embFreq n L) →
          out t = encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n)
            (fieldRowEmb n k L hk (w₀, a₀)) t
    · rw [if_pos hout, hinp_comp w₀ a₀]
      let z₀ : PhaseLabel n L := out ∘ embFreq n L
      have hout_eq :
          out = encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n)
            (fieldRowEmb n k L hk (z₀, a₀)) := by
        ext t
        by_cases ht : t ∈ Set.range (embFreq n L)
        · rcases ht with ⟨j, rfl⟩
          have hj := congrFun (hinp_comp z₀ a₀) j
          simp only [Function.comp_apply] at hj
          rw [hj]; rfl
        · rw [hout t ht]
          have hnot_in := mt (mem_range_embFreq_iff n L t).mpr ht
          refine Fin.addCases (fun a => ?_) (fun rest => ?_) t hnot_in
          · intro _; simp [encOutputBits, bitJoin]
          · refine Fin.addCases (fun b => ?_) (fun rest2 => ?_) rest
            · intro _; simp [encOutputBits, bitJoin]
            · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
              · refine Fin.addCases (fun fq => ?_) (fun pt => ?_) c
                · intro hn; have := fq.isLt; simp at hn; omega
                · intro _
                  simp [encOutputBits, fieldRowEmb_apply, bitJoin]
              · intro _; simp [encOutputBits, bitJoin]
      symm
      rw [Finset.sum_eq_single (z₀, a₀)]
      · simp [hout_eq, hinp_comp z₀ a₀]
      · intro p _ hpne
        by_cases heq : out = encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n)
            (fieldRowEmb n k L hk p)
        · exfalso; apply hpne
          rw [hout_eq] at heq
          have h1 := (bitJoin_eq_iff.mp heq).2
          have h2 := (bitJoin_eq_iff.mp h1).2
          exact ((fieldRowEmb n k L hk).injective (bitJoin_eq_iff.mp h2).1).symm
        · simp [heq]
      · intro hm; exact absurd (Finset.mem_univ (z₀, a₀)) hm
    · rw [if_neg hout]
      symm
      refine Finset.sum_eq_zero fun p _ => ?_
      rcases p with ⟨z, a⟩
      by_cases ha : a = a₀
      · subst ha
        have hne : out ≠ encOutputBits n (Nat.clog 2 (L + 1)) (freqQubits n L + n)
            (fieldRowEmb n k L hk (z, a)) := by
          intro heq; apply hout; intro t ht
          rw [heq]
          have hnot_in := mt (mem_range_embFreq_iff n L t).mpr ht
          refine Fin.addCases (fun a' => ?_) (fun rest => ?_) t hnot_in
          · intro _; simp [encOutputBits, bitJoin]
          · refine Fin.addCases (fun b => ?_) (fun rest2 => ?_) rest
            · intro _; simp [encOutputBits, bitJoin]
            · refine Fin.addCases (fun c => ?_) (fun f => ?_) rest2
              · refine Fin.addCases (fun fq => ?_) (fun pt => ?_) c
                · intro hn; have := fq.isLt; simp at hn; omega
                · intro _
                  simp [encOutputBits, fieldRowEmb_apply, bitJoin]
              · intro _; simp [encOutputBits, bitJoin]
        simp [hne]
      · simp [ha]
  · intro x _ hx; simp [hx]
  · intro hm; exact absurd (Finset.mem_univ _) hm

end

end QuantumMassProduction.FieldEncoding

/-! ### Public API exported in `namespace QuantumMassProduction` -/

namespace QuantumMassProduction

open QuantumMassProduction.FieldEncoding

noncomputable section

abbrev encHighBits (L : ℕ) : ℕ := Nat.clog 2 (L + 1)
abbrev fieldFreshWires (n L : ℕ) : ℕ := encHighBits L + ((freqQubits n L + n) + 2)
abbrev fieldTotalWires (n L : ℕ) : ℕ := n + fieldFreshWires n L

def fieldInputEmbed (n d L : ℕ) (_hd : d ≤ 2 ^ n) :
    Matrix (BitString (fieldTotalWires n L)) (Fin d) ℂ := by
  classical
  exact Matrix.of fun out i =>
    if out = bitJoin (natToBitString n i.val) (fun _ => false) then 1 else 0

def fieldOutputEmbed (n k L : ℕ) (_hk : k ≤ 2 ^ n) :
    Matrix (BitString (fieldTotalWires n L)) (PhaseLabel n L × Fin k) ℂ := by
  classical
  exact Matrix.of fun out p =>
    if out = bitJoin (fun _ : Fin n => false)
        (bitJoin (fun _ : Fin (encHighBits L) => false)
          (bitJoin (bitJoin p.1 (natToBitString n p.2.val)) (fun _ : Fin 2 => true)))
    then 1 else 0

lemma fieldInputEmbed_isometry (n d L : ℕ) (hd : d ≤ 2 ^ n) :
    (fieldInputEmbed n d L hd)ᴴ * fieldInputEmbed n d L hd = 1 :=
  encInputMat_isometry n (encHighBits L) (freqQubits n L + n) d hd

lemma fieldOutputEmbed_isometry (n k L : ℕ) (hk : k ≤ 2 ^ n) :
    (fieldOutputEmbed n k L hk)ᴴ * fieldOutputEmbed n k L hk = 1 :=
  encOutputMat_isometry n (encHighBits L) (freqQubits n L + n) (fieldRowEmb n k L hk)

def fieldEncoderSkeleton (n L : ℕ) : SlotSkeleton (fieldTotalWires n L) :=
  ampSkeleton n (encHighBits L) (freqQubits n L + n) L ++ slotSkeleton (qftLayer n L)

lemma length_fieldEncoderSkeleton_le (n L : ℕ) :
    (fieldEncoderSkeleton n L).length ≤ (2 * L + 5) * fieldTotalWires n L + 2 * L := by
  simp only [fieldEncoderSkeleton, List.length_append, length_ampSkeleton, slotSkeleton,
    List.length_map]
  have hq : (qftLayer n L).length ≤ 3 * freqQubits n L := length_qftLayer_le n L
  have hfreq : freqQubits n L ≤ fieldTotalWires n L := by
    dsimp only [fieldTotalWires, fieldFreshWires]
    omega
  have hq' : (qftLayer n L).length ≤ 3 * fieldTotalWires n L :=
    hq.trans (Nat.mul_le_mul_left 3 hfreq)
  have htot : (2 * L + 1) * fieldTotalWires n L + 2 * L + 3 * fieldTotalWires n L ≤
      (2 * L + 5) * fieldTotalWires n L + 2 * L := by
    have : (2 * L + 5) * fieldTotalWires n L =
        (2 * L + 1) * fieldTotalWires n L + 3 * fieldTotalWires n L + fieldTotalWires n L := by ring
    omega
  exact (Nat.add_le_add_left hq' _).trans htot

/-- OpenAI Proposition 5.2: Fixed-skeleton slot encoders for both `fieldE_phase` and `fieldR_phase`
    achieving operator-norm error at most `5 * r ^ (2 * L)`. -/
theorem exists_field_encoder_fillings {n k s L : ℕ} (hL : 1 ≤ L)
    (hks : k + s ≤ 2 ^ n) (V : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    {r : ℝ} (hr0 : 0 ≤ r) (hr1 : r < 1)
    (hD : ‖blockD (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ r) :
    ∃ (FE FR : Filling (fieldEncoderSkeleton n L)),
      ‖slotCircuitMatrix (fillSkeleton (fieldEncoderSkeleton n L) FE) *
          fieldInputEmbed n (k + s) L hks -
        fieldOutputEmbed n k L (by omega) *
          fieldE_phase n L (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ 5 * r ^ (2 * L) ∧
      ‖slotCircuitMatrix (fillSkeleton (fieldEncoderSkeleton n L) FR) *
          fieldInputEmbed n (k + s) L hks -
        fieldOutputEmbed n k L (by omega) *
          fieldR_phase n L (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ 5 * r ^ (2 * L) := by
  have hk : k ≤ 2 ^ n := by omega
  have hs : s ≤ 2 ^ n := by omega
  have hε0 : 0 ≤ r ^ (2 * L) := pow_nonneg hr0 _
  have hε1 : r ^ (2 * L) < 1 := pow_lt_one₀ hr0 hr1 (by omega)
  let Vm := (V : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  obtain ⟨FE0, hFE0⟩ := exists_amp_filling hL hks (fieldRowEmb n k L hk)
    (fieldE_fourier n L Vm) hε0 hε1
    (fieldE_fourier_row_sparse hL hs Vm)
    (fieldE_near_isometry hL V hr0 hD)
  obtain ⟨FR0, hFR0⟩ := exists_amp_filling hL hks (fieldRowEmb n k L hk)
    (fieldR_fourier n L Vm) hε0 hε1
    (fieldR_fourier_row_sparse hL hs Vm)
    (fieldR_near_isometry hL V hr0 hD)
  let FQ : Filling (slotSkeleton (qftLayer n L)) := fillingOfSlotCircuit (qftLayer n L)
  let FE : Filling (fieldEncoderSkeleton n L) := appendFilling FE0 FQ
  let FR : Filling (fieldEncoderSkeleton n L) := appendFilling FR0 FQ
  have hQ_u : slotCircuitMatrix (qftLayer n L) ∈
      Matrix.unitaryGroup (BitString (fieldTotalWires n L)) ℂ :=
    slotCircuitMatrix_mem_unitaryGroup _
  have hQ_inter :
      slotCircuitMatrix (qftLayer n L) * fieldOutputEmbed n k L hk =
        fieldOutputEmbed n k L hk * multiQftTensor n k L :=
    slotCircuitMatrix_qftLayer_mul_output n k L hk
  refine ⟨FE, FR, ?_, ?_⟩
  · have hEq :
        slotCircuitMatrix (fillSkeleton (fieldEncoderSkeleton n L) FE) *
            fieldInputEmbed n (k + s) L hks -
          fieldOutputEmbed n k L hk * fieldE_phase n L Vm =
        slotCircuitMatrix (qftLayer n L) *
          (slotCircuitMatrix (fillSkeleton (ampSkeleton n (encHighBits L) (freqQubits n L + n) L) FE0) *
              fieldInputEmbed n (k + s) L hks -
            fieldOutputEmbed n k L hk * fieldE_fourier n L Vm) := by
      have hfill : fillSkeleton (fieldEncoderSkeleton n L) FE =
          fillSkeleton (ampSkeleton n (encHighBits L) (freqQubits n L + n) L) FE0 ++ qftLayer n L := by
        unfold fieldEncoderSkeleton
        rw [show FE = appendFilling FE0 FQ from rfl, fillSkeleton_appendFilling,
          show fillSkeleton (slotSkeleton (qftLayer n L)) FQ = qftLayer n L from
            fillSkeleton_fillingOfSlotCircuit _]
      rw [hfill, slotCircuitMatrix_append, ← multiQftTensor_mul_fieldE_fourier n L Vm,
        Matrix.mul_sub, Matrix.mul_assoc,
        ← Matrix.mul_assoc (fieldOutputEmbed n k L hk), ← hQ_inter, Matrix.mul_assoc]
    rw [hEq, l2_opNorm_mul_unitary_left hQ_u]
    exact hFE0
  · have hEq :
        slotCircuitMatrix (fillSkeleton (fieldEncoderSkeleton n L) FR) *
            fieldInputEmbed n (k + s) L hks -
          fieldOutputEmbed n k L hk * fieldR_phase n L Vm =
        slotCircuitMatrix (qftLayer n L) *
          (slotCircuitMatrix (fillSkeleton (ampSkeleton n (encHighBits L) (freqQubits n L + n) L) FR0) *
              fieldInputEmbed n (k + s) L hks -
            fieldOutputEmbed n k L hk * fieldR_fourier n L Vm) := by
      have hfill : fillSkeleton (fieldEncoderSkeleton n L) FR =
          fillSkeleton (ampSkeleton n (encHighBits L) (freqQubits n L + n) L) FR0 ++ qftLayer n L := by
        unfold fieldEncoderSkeleton
        rw [show FR = appendFilling FR0 FQ from rfl, fillSkeleton_appendFilling,
          show fillSkeleton (slotSkeleton (qftLayer n L)) FQ = qftLayer n L from
            fillSkeleton_fillingOfSlotCircuit _]
      rw [hfill, slotCircuitMatrix_append, ← multiQftTensor_mul_fieldR_fourier n L Vm,
        Matrix.mul_sub, Matrix.mul_assoc,
        ← Matrix.mul_assoc (fieldOutputEmbed n k L hk), ← hQ_inter, Matrix.mul_assoc]
    rw [hEq, l2_opNorm_mul_unitary_left hQ_u]
    exact hFR0

end

end QuantumMassProduction

end Bundle_FieldEncoding

/-! ==========================================================================
    Module: PC1063.BatchAndFekete
    ========================================================================== -/

section Bundle_BatchAndFekete

open Filter
open scoped BigOperators ENNReal Topology

namespace QuantumMassProduction.BatchAndFekete

open QuantumMassProduction

noncomputable section

/-! ### Section 1: Polymorphic Circuit Algebra & Bridge to `Gate n` / `circuitMatrix` -/

/-- A ket in the computational basis of a register whose wires are indexed by `ι`. -/
abbrev Ket (ι : Type) := (ι → Bool) → ℂ

/-- Polymorphic gate set on arbitrary wire type `ι`. -/
inductive PGate (ι : Type) where
  | single (wire : ι) (matrix : Matrix.unitaryGroup Bool ℂ)
  | cnot (control target : ι) (distinct : control ≠ target)

def PGate.apply {ι : Type} [DecidableEq ι] (gate : PGate ι) (ket : Ket ι) : Ket ι :=
  fun x => match gate with
  | .single q U => ∑ b : Bool, U.val (x q) b * ket (Function.update x q b)
  | .cnot c t _ => ket (if x c then Function.update x t (!(x t)) else x)

def PGate.isCnot {ι : Type} : PGate ι → Bool
  | .single _ _ => false
  | .cnot _ _ _ => true

abbrev PCircuit (ι : Type) := List (PGate ι)

def applyPCircuit {ι : Type} [DecidableEq ι] (c : PCircuit ι) (ket : Ket ι) : Ket ι :=
  c.foldl (fun k g => g.apply k) ket

def pCnotCount {ι : Type} (c : PCircuit ι) : ℕ :=
  c.countP PGate.isCnot

@[simp] lemma applyPCircuit_nil {ι : Type} [DecidableEq ι] (ket : Ket ι) :
    applyPCircuit [] ket = ket := rfl

@[simp] lemma applyPCircuit_cons {ι : Type} [DecidableEq ι] (g : PGate ι) (c : PCircuit ι)
    (ket : Ket ι) :
    applyPCircuit (g :: c) ket = applyPCircuit c (g.apply ket) := rfl

@[simp] lemma applyPCircuit_append {ι : Type} [DecidableEq ι] (c₁ c₂ : PCircuit ι)
    (ket : Ket ι) :
    applyPCircuit (c₁ ++ c₂) ket = applyPCircuit c₂ (applyPCircuit c₁ ket) := by
  simp [applyPCircuit, List.foldl_append]

@[simp] lemma pCnotCount_nil {ι : Type} : pCnotCount ([] : PCircuit ι) = 0 := rfl

@[simp] lemma pCnotCount_cons {ι : Type} (g : PGate ι) (c : PCircuit ι) :
    pCnotCount (g :: c) = (if g.isCnot then 1 else 0) + pCnotCount c := by
  simp [pCnotCount, List.countP_cons, Nat.add_comm]

@[simp] lemma pCnotCount_append {ι : Type} (c₁ c₂ : PCircuit ι) :
    pCnotCount (c₁ ++ c₂) = pCnotCount c₁ + pCnotCount c₂ := by
  simp [pCnotCount, List.countP_append]

def adjointPGate {ι : Type} : PGate ι → PGate ι
  | .single q U => .single q U⁻¹
  | .cnot c t h => .cnot c t h

@[simp] lemma isCnot_adjointPGate {ι : Type} (g : PGate ι) :
    (adjointPGate g).isCnot = g.isCnot := by
  cases g <;> rfl

lemma apply_adjointPGate_left {ι : Type} [DecidableEq ι] (g : PGate ι) (ket : Ket ι) :
    (adjointPGate g).apply (g.apply ket) = ket := by
  funext x
  cases g with
  | single q U =>
    simp only [adjointPGate, PGate.apply, Function.update_self]
    have hmul : (U⁻¹).val * U.val = (1 : Matrix Bool Bool ℂ) := by
      have h := congrArg Subtype.val (inv_mul_cancel U)
      simpa using h
    calc
      ∑ b : Bool, (U⁻¹).val (x q) b *
          ∑ c : Bool, U.val b c * ket (Function.update (Function.update x q b) q c)
        = ∑ b : Bool, ∑ c : Bool,
            ((U⁻¹).val (x q) b * U.val b c) * ket (Function.update x q c) := by
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun c _ => ?_
          rw [Function.update_idem, mul_assoc]
      _ = ∑ c : Bool, (∑ b : Bool, (U⁻¹).val (x q) b * U.val b c) *
            ket (Function.update x q c) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun c _ => ?_
          rw [Finset.sum_mul]
      _ = ∑ c : Bool, ((U⁻¹).val * U.val) (x q) c * ket (Function.update x q c) := by
          simp [Matrix.mul_apply]
      _ = ∑ c : Bool, (1 : Matrix Bool Bool ℂ) (x q) c * ket (Function.update x q c) := by
          rw [hmul]
      _ = ket (Function.update x q (x q)) := by
          simp [Matrix.one_apply]
      _ = ket x := by simp
  | cnot c t h =>
    simp only [adjointPGate, PGate.apply]
    by_cases hxc : x c = true
    · have h1 : (Function.update x t (!(x t))) c = true := by
        rw [Function.update_of_ne h, hxc]
      simp [hxc, h1, Function.update_idem]
    · simp [hxc]

def adjointPCircuit {ι : Type} (c : PCircuit ι) : PCircuit ι :=
  (c.map adjointPGate).reverse

@[simp] lemma adjointPCircuit_nil {ι : Type} : adjointPCircuit ([] : PCircuit ι) = [] := rfl

@[simp] lemma adjointPCircuit_cons {ι : Type} (g : PGate ι) (c : PCircuit ι) :
    adjointPCircuit (g :: c) = adjointPCircuit c ++ [adjointPGate g] := by
  simp [adjointPCircuit]

@[simp] lemma adjointPCircuit_append {ι : Type} (c₁ c₂ : PCircuit ι) :
    adjointPCircuit (c₁ ++ c₂) = adjointPCircuit c₂ ++ adjointPCircuit c₁ := by
  simp [adjointPCircuit]

lemma applyPCircuit_adjoint_left {ι : Type} [DecidableEq ι] (c : PCircuit ι) (ket : Ket ι) :
    applyPCircuit (adjointPCircuit c) (applyPCircuit c ket) = ket := by
  induction c generalizing ket with
  | nil => simp
  | cons g cs ih =>
    simp [ih, apply_adjointPGate_left]

lemma pCnotCount_adjointPCircuit {ι : Type} (c : PCircuit ι) :
    pCnotCount (adjointPCircuit c) = pCnotCount c := by
  induction c with
  | nil => simp
  | cons g cs ih => simp [ih, Nat.add_comm]

/-- Map a polymorphic gate along an injective wire embedding. -/
def mapPGate {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e) : PGate ι₁ → PGate ι₂
  | .single q U => .single (e q) U
  | .cnot c t h => .cnot (e c) (e t) (fun h' => h (he h'))

@[simp] lemma isCnot_mapPGate {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e)
    (g : PGate ι₁) : (mapPGate e he g).isCnot = g.isCnot := by
  cases g <;> rfl

def mapPCircuit {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e) (c : PCircuit ι₁) :
    PCircuit ι₂ :=
  c.map (mapPGate e he)

@[simp] lemma pCnotCount_mapPCircuit {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e)
    (c : PCircuit ι₁) : pCnotCount (mapPCircuit e he c) = pCnotCount c := by
  induction c with
  | nil => simp [mapPCircuit]
  | cons g cs ih => simp [mapPCircuit] at ih ⊢; omega

lemma apply_mapPGate_equiv {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (g : PGate ι₁) (ket : Ket ι₂) (x : ι₂ → Bool) :
    (mapPGate e e.injective g).apply ket x = g.apply (fun y => ket (y ∘ e.symm)) (x ∘ e) := by
  cases g with
  | single q U =>
    simp only [mapPGate, PGate.apply, Function.comp_apply]
    refine Finset.sum_congr rfl fun b _ => ?_
    congr 2
    funext z
    by_cases hz : z = e q
    · subst hz; simp
    · have hne : e.symm z ≠ q := fun h => hz (by rw [← h, e.apply_symm_apply])
      simp [Function.update_of_ne hz, Function.update_of_ne hne]
  | cnot c t h =>
    simp only [mapPGate, PGate.apply, Function.comp_apply]
    split_ifs with hxc
    · congr 1
      funext z
      by_cases hz : z = e t
      · subst hz; simp
      · have hne : e.symm z ≠ t := fun h' => hz (by rw [← h', e.apply_symm_apply])
        simp [Function.update_of_ne hz, Function.update_of_ne hne]
    · congr 1
      funext z
      simp

lemma applyPCircuit_map_equiv {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (c : PCircuit ι₁) (ket : Ket ι₂) (x : ι₂ → Bool) :
    applyPCircuit (mapPCircuit e e.injective c) ket x =
      applyPCircuit c (fun y => ket (y ∘ e.symm)) (x ∘ e) := by
  induction c generalizing ket with
  | nil =>
    simp only [mapPCircuit, List.map_nil, applyPCircuit_nil]
    congr 1; funext z; simp
  | cons g cs ih =>
    change applyPCircuit (mapPGate e e.injective g :: mapPCircuit e e.injective cs) ket x = _
    rw [applyPCircuit_cons, applyPCircuit_cons, ih]
    congr 1
    funext y
    rw [apply_mapPGate_equiv]
    congr 1
    funext q
    simp

lemma apply_mapPGate_inl {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (g : PGate ι₁) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    (mapPGate Sum.inl Sum.inl_injective g).apply ket (Sum.elim x₁ x₂) =
      g.apply (fun y₁ => ket (Sum.elim y₁ x₂)) x₁ := by
  cases g with
  | single q U =>
    simp only [mapPGate, PGate.apply, Sum.elim_inl]
    refine Finset.sum_congr rfl fun b _ => ?_
    congr 2
    funext z
    cases z with
    | inl z₁ =>
      by_cases h : z₁ = q
      · subst h; simp
      · rw [Function.update_of_ne (by simp [h]), Sum.elim_inl, Sum.elim_inl,
            Function.update_of_ne h]
    | inr z₂ =>
      rw [Function.update_of_ne (by simp), Sum.elim_inr, Sum.elim_inr]
  | cnot c t h =>
    simp only [mapPGate, PGate.apply, Sum.elim_inl]
    by_cases hxc : x₁ c = true
    · simp only [hxc, ↓reduceIte]
      congr 1
      funext z
      cases z with
      | inl z₁ =>
        by_cases h' : z₁ = t
        · subst h'; simp
        · rw [Function.update_of_ne (by simp [h']), Sum.elim_inl, Sum.elim_inl,
              Function.update_of_ne h']
      | inr z₂ =>
        rw [Function.update_of_ne (by simp), Sum.elim_inr, Sum.elim_inr]
    · simp [hxc]

lemma applyPCircuit_map_inl {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (c : PCircuit ι₁) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    applyPCircuit (mapPCircuit Sum.inl Sum.inl_injective c) ket (Sum.elim x₁ x₂) =
      applyPCircuit c (fun y₁ => ket (Sum.elim y₁ x₂)) x₁ := by
  induction c generalizing ket with
  | nil => simp [mapPCircuit]
  | cons g cs ih =>
    change applyPCircuit (mapPGate Sum.inl Sum.inl_injective g ::
      mapPCircuit Sum.inl Sum.inl_injective cs) ket (Sum.elim x₁ x₂) = _
    rw [applyPCircuit_cons, applyPCircuit_cons, ih]
    congr 1
    funext y₁
    exact apply_mapPGate_inl g ket y₁ x₂

lemma apply_mapPGate_inr {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (g : PGate ι₂) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    (mapPGate Sum.inr Sum.inr_injective g).apply ket (Sum.elim x₁ x₂) =
      g.apply (fun y₂ => ket (Sum.elim x₁ y₂)) x₂ := by
  cases g with
  | single q U =>
    simp only [mapPGate, PGate.apply, Sum.elim_inr]
    refine Finset.sum_congr rfl fun b _ => ?_
    congr 2
    funext z
    cases z with
    | inl z₁ =>
      rw [Function.update_of_ne (by simp), Sum.elim_inl, Sum.elim_inl]
    | inr z₂ =>
      by_cases h : z₂ = q
      · subst h; simp
      · rw [Function.update_of_ne (by simp [h]), Sum.elim_inr, Sum.elim_inr,
            Function.update_of_ne h]
  | cnot c t h =>
    simp only [mapPGate, PGate.apply, Sum.elim_inr]
    by_cases hxc : x₂ c = true
    · simp only [hxc, ↓reduceIte]
      congr 1
      funext z
      cases z with
      | inl z₁ =>
        rw [Function.update_of_ne (by simp), Sum.elim_inl, Sum.elim_inl]
      | inr z₂ =>
        by_cases h' : z₂ = t
        · subst h'; simp
        · rw [Function.update_of_ne (by simp [h']), Sum.elim_inr, Sum.elim_inr,
              Function.update_of_ne h']
    · simp [hxc]

lemma applyPCircuit_map_inr {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (c : PCircuit ι₂) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    applyPCircuit (mapPCircuit Sum.inr Sum.inr_injective c) ket (Sum.elim x₁ x₂) =
      applyPCircuit c (fun y₂ => ket (Sum.elim x₁ y₂)) x₂ := by
  induction c generalizing ket with
  | nil => simp [mapPCircuit]
  | cons g cs ih =>
    change applyPCircuit (mapPGate Sum.inr Sum.inr_injective g ::
      mapPCircuit Sum.inr Sum.inr_injective cs) ket (Sum.elim x₁ x₂) = _
    rw [applyPCircuit_cons, applyPCircuit_cons, ih]
    congr 1
    funext y₂
    exact apply_mapPGate_inr g ket x₁ y₂

lemma apply_pgate_smul {ι : Type} [DecidableEq ι] (g : PGate ι) (α : ℂ) (ket : Ket ι) :
    g.apply (fun x => α * ket x) = fun x => α * g.apply ket x := by
  funext x
  cases g with
  | single q U =>
    simp only [PGate.apply, Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    ring
  | cnot c t h =>
    simp [PGate.apply]

lemma applyPCircuit_smul {ι : Type} [DecidableEq ι] (c : PCircuit ι) (α : ℂ) (ket : Ket ι) :
    applyPCircuit c (fun x => α * ket x) = fun x => α * applyPCircuit c ket x := by
  induction c generalizing ket with
  | nil => simp
  | cons g cs ih =>
    simp only [applyPCircuit_cons, apply_pgate_smul, ih]

/-- Classical reversible (basis permutation) specification: `c` maps `|v⟩ ↦ |f v⟩`. -/
def ImplementsPerm {ι : Type} [DecidableEq ι] (c : PCircuit ι) (f : Equiv.Perm (ι → Bool)) : Prop :=
  ∀ (ket : Ket ι) (x : ι → Bool), applyPCircuit c ket x = ket (f.symm x)

lemma ImplementsPerm.nil {ι : Type} [DecidableEq ι] :
    ImplementsPerm ([] : PCircuit ι) (1 : Equiv.Perm (ι → Bool)) := by
  intro ket x
  simp [Equiv.Perm.one_def]

lemma ImplementsPerm.append {ι : Type} [DecidableEq ι] {c₁ c₂ : PCircuit ι}
    {f₁ f₂ : Equiv.Perm (ι → Bool)}
    (h₁ : ImplementsPerm c₁ f₁) (h₂ : ImplementsPerm c₂ f₂) :
    ImplementsPerm (c₁ ++ c₂) (f₂ * f₁) := by
  intro ket x
  rw [applyPCircuit_append, h₂, h₁]
  rfl

lemma ImplementsPerm.adjoint {ι : Type} [DecidableEq ι] {c : PCircuit ι}
    {f : Equiv.Perm (ι → Bool)} (h : ImplementsPerm c f) :
    ImplementsPerm (adjointPCircuit c) f.symm := by
  intro ket x
  have h1 : applyPCircuit c (fun y => ket (f y)) = ket := by
    funext z
    rw [h]
    simp
  have h2 := congrFun (applyPCircuit_adjoint_left c (fun y => ket (f y))) x
  rw [h1] at h2
  simpa using h2

/-- Diagonal phase specification: `c` maps `|v⟩ ↦ φ v |v⟩`. -/
def ImplementsDiag {ι : Type} [DecidableEq ι] (c : PCircuit ι) (φ : (ι → Bool) → ℂ) : Prop :=
  ∀ (ket : Ket ι) (x : ι → Bool), applyPCircuit c ket x = φ x * ket x

lemma ImplementsDiag.nil {ι : Type} [DecidableEq ι] :
    ImplementsDiag ([] : PCircuit ι) (fun _ => 1) := by
  intro ket x; simp

lemma ImplementsDiag.append {ι : Type} [DecidableEq ι] {c₁ c₂ : PCircuit ι}
    {φ₁ φ₂ : (ι → Bool) → ℂ}
    (h₁ : ImplementsDiag c₁ φ₁) (h₂ : ImplementsDiag c₂ φ₂) :
    ImplementsDiag (c₁ ++ c₂) (fun x => φ₁ x * φ₂ x) := by
  intro ket x
  rw [applyPCircuit_append, h₂, h₁]
  ring

/-- Conjugating a diagonal phase circuit `d` by a permutation circuit `c` evaluates the phase at `f x`
and automatically uncomputes all ancillas. -/
lemma ImplementsDiag.conjugate {ι : Type} [DecidableEq ι] {c d : PCircuit ι}
    {f : Equiv.Perm (ι → Bool)} {φ : (ι → Bool) → ℂ}
    (hc : ImplementsPerm c f) (hd : ImplementsDiag d φ) :
    ImplementsDiag (c ++ d ++ adjointPCircuit c) (fun x => φ (f x)) := by
  intro ket x
  have hadj := hc.adjoint
  simp only [applyPCircuit_append]
  rw [hadj]
  simp only [Equiv.symm_symm]
  rw [hd, hc]
  simp

/-! #### Bridge between `PCircuit (Fin N)` and `List (Gate N)` / `circuitMatrix` -/

def toGate {N : ℕ} : PGate (Fin N) → Gate N
  | .single q U => .single q U
  | .cnot c t h => .cnot c t h

def ofGate {N : ℕ} : Gate N → PGate (Fin N)
  | .single q U => .single q U
  | .cnot c t h => .cnot c t h

def toCircuit {N : ℕ} (c : PCircuit (Fin N)) : List (Gate N) :=
  c.map toGate

def ofCircuit {N : ℕ} (c : List (Gate N)) : PCircuit (Fin N) :=
  c.map ofGate

@[simp] lemma toGate_ofGate {N : ℕ} (g : Gate N) : toGate (ofGate g) = g := by
  cases g <;> rfl

@[simp] lemma ofGate_toGate {N : ℕ} (g : PGate (Fin N)) : ofGate (toGate g) = g := by
  cases g <;> rfl

@[simp] lemma toCircuit_ofCircuit {N : ℕ} (c : List (Gate N)) : toCircuit (ofCircuit c) = c := by
  induction c with
  | nil => rfl
  | cons g cs ih => simp [toCircuit, ofCircuit] at ih ⊢; exact ih

@[simp] lemma cnotCount_toCircuit {N : ℕ} (c : PCircuit (Fin N)) :
    cnotCount (toCircuit c) = pCnotCount c := by
  induction c with
  | nil => rfl
  | cons g cs ih =>
    cases g <;> simp [toCircuit, toGate, cnotCount, PGate.isCnot] at ih ⊢ <;> omega

@[simp] lemma pCnotCount_ofCircuit {N : ℕ} (c : List (Gate N)) :
    pCnotCount (ofCircuit c) = cnotCount c := by
  rw [← cnotCount_toCircuit (ofCircuit c), toCircuit_ofCircuit]

/-- Computational basis ket `|z⟩` on wire type `ι`. -/
def basisKet {ι : Type} (z : ι → Bool) : Ket ι := by
  classical
  exact fun y => if y = z then 1 else 0

lemma gateMatrix_mulVec_toGate {N : ℕ} (g : PGate (Fin N)) (ψ : Ket (Fin N)) :
    (gateMatrix (toGate g)).mulVec ψ = g.apply ψ := by
  classical
  funext x
  cases g with
  | single q U =>
    simp only [toGate, gateMatrix, Matrix.mulVec, dotProduct, PGate.apply]
    let y0 : BitString N := Function.update x q false
    let y1 : BitString N := Function.update x q true
    have hy01 : y0 ≠ y1 := by
      intro h
      have := congrFun h q
      simp [y0, y1] at this
    have hsupp : ∀ y : BitString N, y ∉ ({y0, y1} : Finset (BitString N)) →
        (if ∀ j : Fin N, j ≠ q → x j = y j then U.val (x q) (y q) else 0) * ψ y = 0 := by
      intro y hy
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hy
      have hnot : ¬ (∀ j : Fin N, j ≠ q → x j = y j) := by
        intro hall
        have heq : y = Function.update x q (y q) := by
          funext j
          by_cases hj : j = q
          · subst hj; simp
          · rw [Function.update_of_ne hj, hall j hj]
        cases hq : y q
        · exact hy.1 (by simpa [y0, hq] using heq)
        · exact hy.2 (by simpa [y1, hq] using heq)
      simp [hnot]
    rw [← Finset.sum_subset (Finset.subset_univ ({y0, y1} : Finset (BitString N))) (fun y _ hy => hsupp y hy)]
    rw [Finset.sum_pair hy01, Fintype.sum_bool]
    have h0 : ∀ j : Fin N, j ≠ q → x j = y0 j := fun j hj => by simp [y0, Function.update_of_ne hj]
    have h1 : ∀ j : Fin N, j ≠ q → x j = y1 j := fun j hj => by simp [y1, Function.update_of_ne hj]
    simp only [if_pos h0, if_pos h1, y0, y1, Function.update_self]
    ring
  | cnot c t h =>
    simp only [toGate, gateMatrix, Matrix.mulVec, dotProduct, PGate.apply]
    let y0 : BitString N := if x c then Function.update x t (!(x t)) else x
    have hiff : ∀ y : BitString N,
        (∀ j : Fin N, x j = (if j = t then Bool.xor (y j) (y c) else y j)) ↔ y = y0 := by
      intro y
      constructor
      · intro hy
        have hxc : x c = y c := by simpa [h] using hy c
        funext j
        by_cases hjt : j = t
        · subst hjt
          have hxt := hy j
          simp only [↓reduceIte, ← hxc] at hxt
          simp only [y0]
          cases h1 : x c <;> cases h2 : y j <;> simp_all
        · have hxj := hy j
          simp only [hjt, ↓reduceIte] at hxj
          simp only [y0]
          split_ifs <;> simp [Function.update_of_ne hjt, hxj]
      · rintro rfl j
        have hy0c : y0 c = x c := by
          simp only [y0]
          split_ifs <;> simp [Function.update_of_ne h]
        by_cases hjt : j = t
        · subst hjt
          simp only [↓reduceIte, hy0c, y0]
          cases h1 : x c <;> cases h2 : x j <;> simp [h1, h2]
        · simp only [hjt, ↓reduceIte, y0]
          split_ifs <;> simp [Function.update_of_ne hjt]
    rw [Finset.sum_eq_single y0]
    · have h0 : ∀ j : Fin N, x j = (if j = t then Bool.xor (y0 j) (y0 c) else y0 j) :=
        (hiff y0).mpr rfl
      rw [if_pos h0, one_mul]
    · intro y _ hy
      have hnot : ¬ (∀ j : Fin N, x j = (if j = t then Bool.xor (y j) (y c) else y j)) :=
        fun hall => hy ((hiff y).mp hall)
      simp [hnot]
    · intro hmem; exact absurd (Finset.mem_univ y0) hmem

lemma circuitMatrix_mulVec_toCircuit {N : ℕ} (c : PCircuit (Fin N)) (ψ : Ket (Fin N)) :
    (circuitMatrix (toCircuit c)).mulVec ψ = applyPCircuit c ψ := by
  induction c generalizing ψ with
  | nil => simp [toCircuit, circuitMatrix]
  | cons g cs ih =>
    simp only [toCircuit, List.map_cons, circuitMatrix, applyPCircuit_cons]
    rw [← Matrix.mulVec_mulVec, gateMatrix_mulVec_toGate]
    exact ih _

lemma circuitMatrix_toCircuit_apply {N : ℕ} (c : PCircuit (Fin N)) (out inp : BitString N) :
    circuitMatrix (toCircuit c) out inp = applyPCircuit c (basisKet inp) out := by
  classical
  have h := congrFun (circuitMatrix_mulVec_toCircuit c (basisKet inp)) out
  rw [← h]
  simp only [Matrix.mulVec, dotProduct, basisKet]
  rw [Finset.sum_eq_single inp]
  · simp
  · intro y _ hy; simp [hy]
  · intro hm; exact absurd (Finset.mem_univ inp) hm

lemma circuitMatrix_eq_applyPCircuit {N : ℕ} (c : List (Gate N)) (out inp : BitString N) :
    circuitMatrix c out inp = applyPCircuit (ofCircuit c) (basisKet inp) out := by
  rw [← toCircuit_ofCircuit c, circuitMatrix_toCircuit_apply]
  simp

/-! ### Section 2: Single-Qubit Gates, Toffoli, Fredkin, and Ripple Comparator -/

lemma star_exp_I_mul_real (θ : ℝ) :
    star (Complex.exp (Complex.I * (θ : ℂ))) = Complex.exp (-(Complex.I * (θ : ℂ))) := by
  rw [Complex.star_def, ← Complex.exp_conj, map_mul, Complex.conj_I, Complex.conj_ofReal]
  ring_nf

lemma exp_I_mul_real_mul_star (θ : ℝ) :
    Complex.exp (Complex.I * (θ : ℂ)) * star (Complex.exp (Complex.I * (θ : ℂ))) = 1 := by
  rw [star_exp_I_mul_real, ← Complex.exp_add]
  simp

lemma exp_I_mul_real_mul_conj (θ : ℝ) :
    Complex.exp (Complex.I * (θ : ℂ)) * (starRingEnd ℂ) (Complex.exp (Complex.I * (θ : ℂ))) = 1 := by
  simpa [Complex.star_def] using exp_I_mul_real_mul_star θ

def scalarPhaseU (θ : ℝ) : Matrix.unitaryGroup Bool ℂ :=
  ⟨Complex.exp (Complex.I * (θ : ℂ)) • (1 : Matrix Bool Bool ℂ), by
    rw [Matrix.mem_unitaryGroup_iff]
    ext i j
    cases i <;> cases j <;>
      simp [Matrix.mul_apply, Matrix.star_apply, exp_I_mul_real_mul_conj]⟩

def phaseU (θ : ℝ) : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.diagonal (fun b : Bool => if b then Complex.exp (Complex.I * (θ : ℂ)) else 1), by
    rw [Matrix.mem_unitaryGroup_iff]
    ext i j
    cases i <;> cases j <;>
      simp [Matrix.mul_apply, Matrix.star_apply, Matrix.diagonal, exp_I_mul_real_mul_conj]⟩

def xU : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of (fun i j : Bool => if i = !j then (1 : ℂ) else 0), by
    rw [Matrix.mem_unitaryGroup_iff]
    ext i j
    cases i <;> cases j <;> simp [Matrix.mul_apply, Matrix.star_apply]⟩

def hU : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of (fun i j : Bool =>
      if i && j then -((1 : ℂ) / (Real.sqrt 2 : ℂ)) else ((1 : ℂ) / (Real.sqrt 2 : ℂ))), by
    rw [Matrix.mem_unitaryGroup_iff]
    have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
      norm_cast
      exact Real.sq_sqrt (by norm_num)
    have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
      exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
    ext i j
    cases i <;> cases j <;> simp [Matrix.mul_apply, Matrix.star_apply] <;>
      field_simp [hne] <;> linear_combination -hs⟩

/-- Eigenbasis unitary for `R_y(2θ)`: `vU * diag(e^{-iθ}, e^{iθ}) * vU⁻¹ = [[cos θ, -sin θ], [sin θ, cos θ]]`. -/
def vU : Matrix.unitaryGroup Bool ℂ :=
  ⟨Matrix.of (fun i j : Bool =>
      match i, j with
      | false, false => (1 : ℂ) / (Real.sqrt 2 : ℂ)
      | false, true  => (1 : ℂ) / (Real.sqrt 2 : ℂ)
      | true,  false => Complex.I / (Real.sqrt 2 : ℂ)
      | true,  true  => -(Complex.I / (Real.sqrt 2 : ℂ))), by
    rw [Matrix.mem_unitaryGroup_iff]
    have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
      norm_cast
      exact Real.sq_sqrt (by norm_num)
    have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
      exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
    ext i j
    cases i <;> cases j
    · simp only [Matrix.mul_apply, Matrix.star_apply, Matrix.of_apply, Matrix.one_apply,
        Fintype.sum_bool, Complex.star_def, map_div₀, map_one, Complex.conj_ofReal, ↓reduceIte]
      field_simp [hne]; rw [hs]; ring
    · simp only [Matrix.mul_apply, Matrix.star_apply, Matrix.of_apply, Matrix.one_apply,
        Fintype.sum_bool, Complex.star_def, map_div₀, map_one, map_neg, Complex.conj_I,
        Complex.conj_ofReal, Bool.false_eq_true, ↓reduceIte]
      ring
    · simp only [Matrix.mul_apply, Matrix.star_apply, Matrix.of_apply, Matrix.one_apply,
        Fintype.sum_bool, Complex.star_def, map_div₀, map_one, map_neg, Complex.conj_I,
        Complex.conj_ofReal, Bool.true_eq_false, ↓reduceIte]
      ring
    · simp only [Matrix.mul_apply, Matrix.star_apply, Matrix.of_apply, Matrix.one_apply,
        Fintype.sum_bool, Complex.star_def, map_div₀, map_one, map_neg, Complex.conj_I,
        Complex.conj_ofReal, ↓reduceIte]
      field_simp [hne]
      rw [hs]; ring_nf; simp [Complex.I_sq]⟩

lemma update_eq_self_of_eq {ι : Type} [DecidableEq ι] {x : ι → Bool} {q : ι} {b : Bool}
    (h : x q = b) : Function.update x q b = x := by
  rw [← h]
  exact Function.update_eq_self q x

lemma implementsDiag_scalarPhase {ι : Type} [DecidableEq ι] (q : ι) (θ : ℝ) :
    ImplementsDiag [.single q (scalarPhaseU θ)] (fun _ => Complex.exp (Complex.I * (θ : ℂ))) := by
  intro ket x
  simp only [applyPCircuit_cons, applyPCircuit_nil, PGate.apply, scalarPhaseU,
    Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, Fintype.sum_bool]
  cases hxq : x q <;> simp [hxq, update_eq_self_of_eq hxq]

lemma implementsDiag_phase {ι : Type} [DecidableEq ι] (q : ι) (θ : ℝ) :
    ImplementsDiag [.single q (phaseU θ)]
      (fun x => if x q then Complex.exp (Complex.I * (θ : ℂ)) else 1) := by
  intro ket x
  simp only [applyPCircuit_cons, applyPCircuit_nil, PGate.apply, phaseU, Matrix.diagonal,
    Fintype.sum_bool]
  cases hxq : x q <;> simp [hxq, update_eq_self_of_eq hxq]

def flipPerm {ι : Type} [DecidableEq ι] (q : ι) : Equiv.Perm (ι → Bool) where
  toFun x := Function.update x q (!(x q))
  invFun x := Function.update x q (!(x q))
  left_inv x := by funext z; by_cases h : z = q <;> simp [h]
  right_inv x := by funext z; by_cases h : z = q <;> simp [h]

lemma implementsPerm_x {ι : Type} [DecidableEq ι] (q : ι) :
    ImplementsPerm [.single q xU] (flipPerm q) := by
  intro ket x
  simp only [applyPCircuit_cons, applyPCircuit_nil, PGate.apply, xU, flipPerm, Equiv.coe_fn_symm_mk]
  cases hxq : x q <;> simp [hxq]

def cnotPerm {ι : Type} [DecidableEq ι] (c t : ι) (h : c ≠ t) : Equiv.Perm (ι → Bool) where
  toFun x := if x c then Function.update x t (!(x t)) else x
  invFun x := if x c then Function.update x t (!(x t)) else x
  left_inv x := by
    by_cases hxc : x c = true
    · have hc : (Function.update x t (!(x t))) c = true := by rw [Function.update_of_ne h, hxc]
      simp [hxc, hc, Function.update_idem]
    · simp [hxc]
  right_inv x := by
    by_cases hxc : x c = true
    · have hc : (Function.update x t (!(x t))) c = true := by rw [Function.update_of_ne h, hxc]
      simp [hxc, hc, Function.update_idem]
    · simp [hxc]

lemma implementsPerm_cnot {ι : Type} [DecidableEq ι] (c t : ι) (h : c ≠ t) :
    ImplementsPerm [.cnot c t h] (cnotPerm c t h) := by
  intro ket x
  rfl

/-- 6-CNOT CCZ circuit using `4(abc) = a + b + c - (a⊕b) - (a⊕c) - (b⊕c) + (a⊕b⊕c)`. -/
def cczCircuit {ι : Type} (a b c : ι) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) : PCircuit ι :=
  let α : ℝ := Real.pi / 4
  [ .single a (phaseU α),
    .single b (phaseU α),
    .single c (phaseU α),
    .cnot b c hbc,
    .single c (phaseU (-α)),
    .cnot a c hac,
    .single c (phaseU α),
    .cnot b c hbc,
    .single c (phaseU (-α)),
    .cnot a c hac,
    .cnot a b hab,
    .single b (phaseU (-α)),
    .cnot a b hab ]

lemma pCnotCount_cczCircuit {ι : Type} (a b c : ι) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    pCnotCount (cczCircuit a b c hab hac hbc) = 6 := by
  simp [cczCircuit, PGate.isCnot]

lemma implementsDiag_ccz {ι : Type} [DecidableEq ι] (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ImplementsDiag (cczCircuit a b c hab hac hbc)
      (fun x => if x a && x b && x c then (-1 : ℂ) else 1) := by
  intro ket x
  have hba : b ≠ a := hab.symm
  have hca : c ≠ a := hac.symm
  have hcb : c ≠ b := hbc.symm
  have hph : ∀ (q : ι) (θ : ℝ) (k : Ket ι) (y : ι → Bool),
      (PGate.single q (phaseU θ)).apply k y =
        (if y q then Complex.exp (Complex.I * (θ : ℂ)) else 1) * k y := by
    intro q θ k y
    simpa using implementsDiag_phase q θ k y
  have hcnot : ∀ (u v : ι) (huv : u ≠ v) (k : Ket ι) (y : ι → Bool),
      (PGate.cnot u v huv).apply k y = k (if y u then Function.update y v (!(y v)) else y) := by
    intro u v huv k y; rfl
  have h0 : ∀ z : ℂ, z = 0 → Complex.exp z * ket x = ket x := by
    intro z hz; simp [hz]
  have hpi : ∀ z : ℂ, z = (Real.pi : ℂ) * Complex.I → Complex.exp z * ket x = -(ket x) := by
    intro z hz; rw [hz, Complex.exp_pi_mul_I]; ring
  simp only [cczCircuit, applyPCircuit_cons, applyPCircuit_nil, hph, hcnot]
  cases ha : x a <;> cases hb : x b <;> cases hc : x c <;>
    simp [ha, hb, hc, Function.update_of_ne, hab, hac, hbc, hba, hca, hcb,
      Function.update_idem, update_eq_self_of_eq hb, update_eq_self_of_eq hc,
      ← mul_assoc, ← Complex.exp_add]
  all_goals
    first
    | (apply h0; push_cast; ring)
    | (apply hpi; push_cast; ring)

def toffoliPerm {ι : Type} [DecidableEq ι] (a b c : ι) (hac : a ≠ c) (hbc : b ≠ c) :
    Equiv.Perm (ι → Bool) where
  toFun x := if x a && x b then Function.update x c (!(x c)) else x
  invFun x := if x a && x b then Function.update x c (!(x c)) else x
  left_inv x := by
    by_cases h : (x a && x b) = true
    · have ha : (Function.update x c (!(x c))) a = x a := Function.update_of_ne hac _ _
      have hb : (Function.update x c (!(x c))) b = x b := Function.update_of_ne hbc _ _
      simp [h, ha, hb, Function.update_idem]
    · simp [h]
  right_inv x := by
    by_cases h : (x a && x b) = true
    · have ha : (Function.update x c (!(x c))) a = x a := Function.update_of_ne hac _ _
      have hb : (Function.update x c (!(x c))) b = x b := Function.update_of_ne hbc _ _
      simp [h, ha, hb, Function.update_idem]
    · simp [h]

def toffoliCircuit {ι : Type} (a b c : ι) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    PCircuit ι :=
  [.single c hU] ++ cczCircuit a b c hab hac hbc ++ [.single c hU]

lemma pCnotCount_toffoliCircuit {ι : Type} (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    pCnotCount (toffoliCircuit a b c hab hac hbc) = 6 := by
  simp [toffoliCircuit, pCnotCount_cczCircuit, PGate.isCnot]

lemma implementsPerm_toffoli {ι : Type} [DecidableEq ι] (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ImplementsPerm (toffoliCircuit a b c hab hac hbc) (toffoliPerm a b c hac hbc) := by
  intro ket x
  have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
    norm_cast
    exact Real.sq_sqrt (by norm_num)
  have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
  simp only [toffoliCircuit, applyPCircuit_append, applyPCircuit_cons, applyPCircuit_nil]
  rw [show applyPCircuit (cczCircuit a b c hab hac hbc) ((PGate.single c hU).apply ket) =
      fun y => (if y a && y b && y c then (-1 : ℂ) else 1) * (PGate.single c hU).apply ket y by
    funext y; exact implementsDiag_ccz a b c hab hac hbc _ y]
  simp only [PGate.apply, Fintype.sum_bool, Function.update_self, Function.update_idem,
    Function.update_of_ne hac, Function.update_of_ne hbc, toffoliPerm, Equiv.coe_fn_symm_mk, hU,
    Matrix.of_apply]
  cases ha : x a <;> cases hb : x b <;> cases hc : x c <;>
    simp [ha, hb, hc, update_eq_self_of_eq hc] <;>
    field_simp [hne] <;>
    rw [show ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 from hs] <;>
    ring

def fredkinPerm {ι : Type} [DecidableEq ι] (c a b : ι) (hca : c ≠ a) (hcb : c ≠ b) :
    Equiv.Perm (ι → Bool) where
  toFun x := if x c then x ∘ Equiv.swap a b else x
  invFun x := if x c then x ∘ Equiv.swap a b else x
  left_inv x := by
    by_cases hxc : x c = true
    · simp only [hxc, ↓reduceIte, Function.comp_apply, Equiv.swap_apply_of_ne_of_ne hca hcb]
      funext z; simp
    · simp [hxc]
  right_inv x := by
    by_cases hxc : x c = true
    · simp only [hxc, ↓reduceIte, Function.comp_apply, Equiv.swap_apply_of_ne_of_ne hca hcb]
      funext z; simp
    · simp [hxc]

def fredkinCircuit {ι : Type} (c a b : ι) (hca : c ≠ a) (hcb : c ≠ b) (hab : a ≠ b) :
    PCircuit ι :=
  [.cnot b a hab.symm] ++ toffoliCircuit c a b hca hcb hab ++ [.cnot b a hab.symm]

lemma pCnotCount_fredkinCircuit {ι : Type} (c a b : ι)
    (hca : c ≠ a) (hcb : c ≠ b) (hab : a ≠ b) :
    pCnotCount (fredkinCircuit c a b hca hcb hab) = 8 := by
  simp [fredkinCircuit, pCnotCount_toffoliCircuit, PGate.isCnot]

lemma implementsPerm_fredkin {ι : Type} [DecidableEq ι] (c a b : ι)
    (hca : c ≠ a) (hcb : c ≠ b) (hab : a ≠ b) :
    ImplementsPerm (fredkinCircuit c a b hca hcb hab) (fredkinPerm c a b hca hcb) := by
  have h1 := implementsPerm_cnot b a hab.symm
  have h2 := implementsPerm_toffoli c a b hca hcb hab
  have h3 := (h1.append h2).append h1
  intro ket x
  rw [fredkinCircuit, h3]
  congr 1
  simp only [Equiv.Perm.mul_def, Equiv.symm_trans_apply, cnotPerm, toffoliPerm, fredkinPerm,
    Equiv.coe_fn_symm_mk]
  funext z
  by_cases hzc : z = c
  · rw [hzc]
    cases hxc : x c <;> cases hxa : x a <;> cases hxb : x b <;>
      simp [hxc, hxa, hxb, hca, hcb, hab, hca.symm, hcb.symm, hab.symm,
        Function.update_of_ne, Equiv.swap_apply_of_ne_of_ne]
  · by_cases hza : z = a
    · rw [hza]
      cases hxc : x c <;> cases hxa : x a <;> cases hxb : x b <;>
        simp [hxc, hxa, hxb, hca, hcb, hab, hca.symm, hcb.symm, hab.symm,
          Function.update_of_ne]
    · by_cases hzb : z = b
      · rw [hzb]
        cases hxc : x c <;> cases hxa : x a <;> cases hxb : x b <;>
          simp [hxc, hxa, hxb, hca, hcb, hab, hca.symm, hcb.symm, hab.symm,
            Function.update_of_ne]
      · cases hxc : x c <;> cases hxa : x a <;> cases hxb : x b <;>
          simp [hxc, hxa, hxb, hca, hcb, hab, hca.symm, hcb.symm, hab.symm,
            hza, hzb, Function.update_of_ne, Equiv.swap_apply_of_ne_of_ne]

/-! #### Ripple Unsigned Comparator using `bitStringToNat` / `natToBitString` -/

abbrev bitsToNat {w : ℕ} (v : Fin w → Bool) : ℕ := bitStringToNat v
abbrev natToBits {w : ℕ} (n : ℕ) : Fin w → Bool := natToBitString w n

lemma bitsToNat_lt {w : ℕ} (v : Fin w → Bool) : bitsToNat v < 2 ^ w :=
  bitStringToNat_lt v

lemma bitsToNat_natToBits {w : ℕ} (n : ℕ) (hn : n < 2 ^ w) :
    bitsToNat (natToBits (w := w) n) = n :=
  bitStringToNat_natToBitString hn

lemma natToBits_bitsToNat {w : ℕ} (v : Fin w → Bool) :
    natToBits (w := w) (bitsToNat v) = v :=
  natToBitString_bitStringToNat v

def ltStep (a b prev : Bool) : Bool :=
  xor prev ((xor a b) && (xor b prev))

def ltRec {w : ℕ} (a b : Fin w → Bool) : (k : ℕ) → k ≤ w → Bool
  | 0, _ => false
  | k + 1, hk => ltStep (a ⟨k, hk⟩) (b ⟨k, hk⟩) (ltRec a b k (Nat.le_of_succ_le hk))

lemma ltRec_eq_decide {w : ℕ} (a b : Fin w → Bool) (k : ℕ) (hk : k ≤ w) :
    ltRec a b k hk =
      decide (bitsToNat (fun i : Fin k => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩) <
              bitsToNat (fun i : Fin k => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩)) := by
  induction k with
  | zero => simp [ltRec, bitsToNat, bitStringToNat]
  | succ k ih =>
    have hk' : k ≤ w := Nat.le_of_succ_le hk
    rw [ltRec, ih hk']
    have hA :
        bitsToNat (fun i : Fin (k + 1) => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩) =
        bitsToNat (fun i : Fin k => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩) +
          (if a ⟨k, hk⟩ then 2 ^ k else 0) := by
      rw [bitsToNat, bitStringToNat, Fin.sum_univ_castSucc, bitsToNat, bitStringToNat]; rfl
    have hB :
        bitsToNat (fun i : Fin (k + 1) => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩) =
        bitsToNat (fun i : Fin k => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩) +
          (if b ⟨k, hk⟩ then 2 ^ k else 0) := by
      rw [bitsToNat, bitStringToNat, Fin.sum_univ_castSucc, bitsToNat, bitStringToNat]; rfl
    have hAlt := bitsToNat_lt (fun i : Fin k => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩)
    have hBlt := bitsToNat_lt (fun i : Fin k => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩)
    rw [hA, hB]
    cases ha : a ⟨k, hk⟩ <;> cases hb : b ⟨k, hk⟩ <;> simp [ltStep] <;> omega

structure LtWires (ι : Type) (w : ℕ) where
  A : Fin w → ι
  B : Fin w → ι
  S : Fin w → Fin 3 → ι
  hS_inj : ∀ k₁ r₁ k₂ r₂, S k₁ r₁ = S k₂ r₂ → k₁ = k₂ ∧ r₁ = r₂
  hAS : ∀ i k r, A i ≠ S k r
  hBS : ∀ i k r, B i ≠ S k r

def ltBitCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) (k : Fin w) : PCircuit ι :=
  have h01 : W.S k 0 ≠ W.S k 1 := fun h => by have := (W.hS_inj k 0 k 1 h).2; contradiction
  have h02 : W.S k 0 ≠ W.S k 2 := fun h => by have := (W.hS_inj k 0 k 2 h).2; contradiction
  have h12 : W.S k 1 ≠ W.S k 2 := fun h => by have := (W.hS_inj k 1 k 2 h).2; contradiction
  if hk : k.val = 0 then
    [ .cnot (W.A k) (W.S k 0) (W.hAS k k 0),
      .cnot (W.B k) (W.S k 0) (W.hBS k k 0),
      .cnot (W.B k) (W.S k 1) (W.hBS k k 1) ] ++
    toffoliCircuit (W.S k 0) (W.S k 1) (W.S k 2) h01 h02 h12
  else
    let prev : Fin w := ⟨k.val - 1, by omega⟩
    have hpk : prev ≠ k := fun h => by
      have : prev.val = k.val := congrArg Fin.val h
      simp [prev] at this; omega
    have hp1 : W.S prev 2 ≠ W.S k 1 := fun h => hpk (W.hS_inj prev 2 k 1 h).1
    have hp2 : W.S prev 2 ≠ W.S k 2 := fun h => hpk (W.hS_inj prev 2 k 2 h).1
    [ .cnot (W.A k) (W.S k 0) (W.hAS k k 0),
      .cnot (W.B k) (W.S k 0) (W.hBS k k 0),
      .cnot (W.B k) (W.S k 1) (W.hBS k k 1),
      .cnot (W.S prev 2) (W.S k 1) hp1,
      .cnot (W.S prev 2) (W.S k 2) hp2 ] ++
    toffoliCircuit (W.S k 0) (W.S k 1) (W.S k 2) h01 h02 h12

lemma pCnotCount_ltBitCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) (k : Fin w) :
    pCnotCount (ltBitCircuit W k) ≤ 11 := by
  unfold ltBitCircuit
  split_ifs <;> simp [pCnotCount_toffoliCircuit, PGate.isCnot]

def ltPrefixCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) : (k : ℕ) → k ≤ w → PCircuit ι
  | 0, _ => []
  | k + 1, hk => ltPrefixCircuit W k (Nat.le_of_succ_le hk) ++ ltBitCircuit W ⟨k, hk⟩

def ltCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) : PCircuit ι :=
  ltPrefixCircuit W w le_rfl

lemma pCnotCount_ltPrefixCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) (k : ℕ) (hk : k ≤ w) :
    pCnotCount (ltPrefixCircuit W k hk) ≤ 11 * k := by
  induction k with
  | zero => simp [ltPrefixCircuit]
  | succ k ih =>
    simp only [ltPrefixCircuit, pCnotCount_append]
    have h1 := ih (Nat.le_of_succ_le hk)
    have h2 := pCnotCount_ltBitCircuit_le W ⟨k, hk⟩
    omega

lemma pCnotCount_ltCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) :
    pCnotCount (ltCircuit W) ≤ 11 * w :=
  pCnotCount_ltPrefixCircuit_le W w le_rfl

lemma ltBitCircuit_spec {ι : Type} [DecidableEq ι] {w : ℕ} (W : LtWires ι w) (k : Fin w) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (ltBitCircuit W k) f ∧
      (∀ x z, (∀ r : Fin 3, z ≠ W.S k r) → f x z = x z) ∧
      (∀ x, (∀ r : Fin 3, x (W.S k r) = false) →
        f x (W.S k 2) =
          if hk : k.val = 0 then ltStep (x (W.A k)) (x (W.B k)) false
          else ltStep (x (W.A k)) (x (W.B k)) (x (W.S ⟨k.val - 1, by omega⟩ 2))) := by
  unfold ltBitCircuit
  have h01 : W.S k 0 ≠ W.S k 1 := fun h => by have := (W.hS_inj k 0 k 1 h).2; contradiction
  have h02 : W.S k 0 ≠ W.S k 2 := fun h => by have := (W.hS_inj k 0 k 2 h).2; contradiction
  have h12 : W.S k 1 ≠ W.S k 2 := fun h => by have := (W.hS_inj k 1 k 2 h).2; contradiction
  split_ifs with hk
  · let f :=
      toffoliPerm (W.S k 0) (W.S k 1) (W.S k 2) h02 h12 *
      (cnotPerm (W.B k) (W.S k 1) (W.hBS k k 1) *
        (cnotPerm (W.B k) (W.S k 0) (W.hBS k k 0) *
          cnotPerm (W.A k) (W.S k 0) (W.hAS k k 0)))
    refine ⟨f, ?_, ?_, ?_⟩
    · have hc1 := implementsPerm_cnot (W.A k) (W.S k 0) (W.hAS k k 0)
      have hc2 := implementsPerm_cnot (W.B k) (W.S k 0) (W.hBS k k 0)
      have hc3 := implementsPerm_cnot (W.B k) (W.S k 1) (W.hBS k k 1)
      have ht  := implementsPerm_toffoli (W.S k 0) (W.S k 1) (W.S k 2) h01 h02 h12
      have h123 := ((hc1.append hc2).append hc3).append ht
      simpa [f, mul_assoc] using h123
    · intro x z hz
      have hz0 : z ≠ W.S k 0 := hz 0
      have hz1 : z ≠ W.S k 1 := hz 1
      have hz2 : z ≠ W.S k 2 := hz 2
      have hcnot_ne : ∀ (u v : ι) (huv : u ≠ v) (y : ι → Bool), z ≠ v → cnotPerm u v huv y z = y z := by
        intro u v huv y hzv
        simp only [cnotPerm, Equiv.coe_fn_mk]
        split_ifs <;> simp [Function.update_of_ne hzv]
      have htoff_ne : ∀ (u v t : ι) (hut : u ≠ t) (hvt : v ≠ t) (y : ι → Bool),
          z ≠ t → toffoliPerm u v t hut hvt y z = y z := by
        intro u v t hut hvt y hzt
        simp only [toffoliPerm, Equiv.coe_fn_mk]
        split_ifs <;> simp [Function.update_of_ne hzt]
      simp only [f, Equiv.Perm.mul_apply]
      rw [htoff_ne _ _ _ _ _ _ hz2, hcnot_ne _ _ _ _ hz1,
          hcnot_ne _ _ _ _ hz0, hcnot_ne _ _ _ _ hz0]
    · intro x hx
      have h0 : x (W.S k 0) = false := hx 0
      have h1 : x (W.S k 1) = false := hx 1
      have h2 : x (W.S k 2) = false := hx 2
      simp only [f, Equiv.Perm.mul_apply, cnotPerm, toffoliPerm, Equiv.coe_fn_mk, hk, ↓reduceDIte]
      have hBS0 : W.B k ≠ W.S k 0 := W.hBS k k 0
      have hBS1 : W.B k ≠ W.S k 1 := W.hBS k k 1
      have hAS0 : W.A k ≠ W.S k 0 := W.hAS k k 0
      cases hxa : x (W.A k) <;> cases hxb : x (W.B k) <;>
        simp [hxa, hxb, h0, h1, h2, h01, h02, h12, h01.symm, h02.symm, h12.symm,
          hBS0, hBS1, hAS0, Function.update_of_ne, ltStep]
  · let prev : Fin w := ⟨k.val - 1, by omega⟩
    have hpk : prev ≠ k := fun h => by
      have : prev.val = k.val := congrArg Fin.val h
      simp [prev] at this; omega
    have hp0 : W.S prev 2 ≠ W.S k 0 := fun h => hpk (W.hS_inj prev 2 k 0 h).1
    have hp1 : W.S prev 2 ≠ W.S k 1 := fun h => hpk (W.hS_inj prev 2 k 1 h).1
    have hp2 : W.S prev 2 ≠ W.S k 2 := fun h => hpk (W.hS_inj prev 2 k 2 h).1
    let f :=
      toffoliPerm (W.S k 0) (W.S k 1) (W.S k 2) h02 h12 *
      (cnotPerm (W.S prev 2) (W.S k 2) hp2 *
        (cnotPerm (W.S prev 2) (W.S k 1) hp1 *
          (cnotPerm (W.B k) (W.S k 1) (W.hBS k k 1) *
            (cnotPerm (W.B k) (W.S k 0) (W.hBS k k 0) *
              cnotPerm (W.A k) (W.S k 0) (W.hAS k k 0)))))
    refine ⟨f, ?_, ?_, ?_⟩
    · have hc1 := implementsPerm_cnot (W.A k) (W.S k 0) (W.hAS k k 0)
      have hc2 := implementsPerm_cnot (W.B k) (W.S k 0) (W.hBS k k 0)
      have hc3 := implementsPerm_cnot (W.B k) (W.S k 1) (W.hBS k k 1)
      have hc4 := implementsPerm_cnot (W.S prev 2) (W.S k 1) hp1
      have hc5 := implementsPerm_cnot (W.S prev 2) (W.S k 2) hp2
      have ht  := implementsPerm_toffoli (W.S k 0) (W.S k 1) (W.S k 2) h01 h02 h12
      have hall := (((((hc1.append hc2).append hc3).append hc4).append hc5).append ht)
      simpa [f, mul_assoc] using hall
    · intro x z hz
      have hz0 : z ≠ W.S k 0 := hz 0
      have hz1 : z ≠ W.S k 1 := hz 1
      have hz2 : z ≠ W.S k 2 := hz 2
      have hcnot_ne : ∀ (u v : ι) (huv : u ≠ v) (y : ι → Bool), z ≠ v → cnotPerm u v huv y z = y z := by
        intro u v huv y hzv
        simp only [cnotPerm, Equiv.coe_fn_mk]
        split_ifs <;> simp [Function.update_of_ne hzv]
      have htoff_ne : ∀ (u v t : ι) (hut : u ≠ t) (hvt : v ≠ t) (y : ι → Bool),
          z ≠ t → toffoliPerm u v t hut hvt y z = y z := by
        intro u v t hut hvt y hzt
        simp only [toffoliPerm, Equiv.coe_fn_mk]
        split_ifs <;> simp [Function.update_of_ne hzt]
      simp only [f, Equiv.Perm.mul_apply]
      rw [htoff_ne _ _ _ _ _ _ hz2, hcnot_ne _ _ _ _ hz2, hcnot_ne _ _ _ _ hz1,
          hcnot_ne _ _ _ _ hz1, hcnot_ne _ _ _ _ hz0, hcnot_ne _ _ _ _ hz0]
    · intro x hx
      have h0 : x (W.S k 0) = false := hx 0
      have h1 : x (W.S k 1) = false := hx 1
      have h2 : x (W.S k 2) = false := hx 2
      simp only [f, Equiv.Perm.mul_apply, hk, ↓reduceDIte]
      have hBS0 : W.B k ≠ W.S k 0 := W.hBS k k 0
      have hBS1 : W.B k ≠ W.S k 1 := W.hBS k k 1
      have hAS0 : W.A k ≠ W.S k 0 := W.hAS k k 0
      have hcnot_at : ∀ (u v : ι) (huv : u ≠ v) (y : ι → Bool) (z : ι),
          cnotPerm u v huv y z = if z = v then xor (y v) (y u) else y z := by
        intro u v huv y z
        simp only [cnotPerm, Equiv.coe_fn_mk]
        by_cases hz : z = v
        · rw [hz]; cases hyu : y u <;> cases hyv : y v <;> simp [hyu, hyv]
        · split_ifs <;> simp [Function.update_of_ne hz]
      have htoff_at : ∀ (u v t : ι) (hut : u ≠ t) (hvt : v ≠ t) (y : ι → Bool) (z : ι),
          toffoliPerm u v t hut hvt y z = if z = t then xor (y t) (y u && y v) else y z := by
        intro u v t hut hvt y z
        simp only [toffoliPerm, Equiv.coe_fn_mk]
        by_cases hz : z = t
        · rw [hz]; cases hyu : y u <;> cases hyv : y v <;> cases hyt : y t <;> simp [hyu, hyv, hyt]
        · split_ifs <;> simp [Function.update_of_ne hz]
      set y1 := cnotPerm (W.A k) (W.S k 0) hAS0 x
      set y2 := cnotPerm (W.B k) (W.S k 0) hBS0 y1
      set y3 := cnotPerm (W.B k) (W.S k 1) hBS1 y2
      set y4 := cnotPerm (W.S prev 2) (W.S k 1) hp1 y3
      set y5 := cnotPerm (W.S prev 2) (W.S k 2) hp2 y4
      have hy5_2 : y5 (W.S k 2) = xor (x (W.S k 2)) (x (W.S prev 2)) := by
        simp [y5, y4, y3, y2, y1, hcnot_at, h01, h02, h12, h01.symm, h02.symm, h12.symm,
          hp0, hp1, hp2, hBS0, hBS1, hAS0]
      have hy5_0 : y5 (W.S k 0) = xor (xor (x (W.S k 0)) (x (W.A k))) (x (W.B k)) := by
        simp [y5, y4, y3, y2, y1, hcnot_at, h01, h02, h12, h01.symm, h02.symm, h12.symm,
          hp0, hp1, hp2, hBS0, hBS1, hAS0]
      have hy5_1 : y5 (W.S k 1) = xor (xor (x (W.S k 1)) (x (W.B k))) (x (W.S prev 2)) := by
        simp [y5, y4, y3, y2, y1, hcnot_at, h01, h02, h12, h01.symm, h02.symm, h12.symm,
          hp0, hp1, hp2, hBS0, hBS1, hAS0]
      rw [htoff_at, if_pos rfl, hy5_2, hy5_0, hy5_1, h0, h1, h2]
      cases x (W.A k) <;> cases x (W.B k) <;> cases x (W.S prev 2) <;> rfl

lemma ltPrefixCircuit_spec {ι : Type} [DecidableEq ι] {w : ℕ} (W : LtWires ι w)
    (k : ℕ) (hk : k ≤ w) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (ltPrefixCircuit W k hk) f ∧
      (∀ x z, (∀ (j : Fin w) (r : Fin 3), j.val < k → z ≠ W.S j r) → f x z = x z) ∧
      (∀ x, (∀ (j : Fin w) (r : Fin 3), j.val < k → x (W.S j r) = false) →
        ∀ (j : Fin w) (hj : j.val < k),
          f x (W.S j 2) = ltRec (fun i => x (W.A i)) (fun i => x (W.B i)) (j.val + 1) (by omega)) := by
  induction k with
  | zero =>
    refine ⟨1, ImplementsPerm.nil, ?_, ?_⟩
    · intro x z _; rfl
    · intro x _ j hj; omega
  | succ k ih =>
    have hk' : k ≤ w := Nat.le_of_succ_le hk
    obtain ⟨f₁, hf₁, hpres₁, hval₁⟩ := ih hk'
    obtain ⟨f₂, hf₂, hpres₂, hval₂⟩ := ltBitCircuit_spec W ⟨k, hk⟩
    refine ⟨f₂ * f₁, hf₁.append hf₂, ?_, ?_⟩
    · intro x z hz
      rw [Equiv.Perm.mul_apply, hpres₂ _ z (fun r => hz ⟨k, hk⟩ r (Nat.lt_succ_self k))]
      exact hpres₁ x z (fun j r hj => hz j r (Nat.lt_succ_of_lt hj))
    · intro x hx j hj
      rw [Equiv.Perm.mul_apply]
      by_cases hjk : j.val = k
      · have hjeq : j = ⟨k, hk⟩ := Fin.ext hjk
        subst hjeq
        have hfresh : ∀ r : Fin 3, f₁ x (W.S ⟨k, hk⟩ r) = false := by
          intro r
          rw [hpres₁ x (W.S ⟨k, hk⟩ r) (fun j' r' hj' h => by
            have := (W.hS_inj ⟨k, hk⟩ r j' r' h).1
            have : k = j'.val := congrArg Fin.val this
            omega)]
          exact hx ⟨k, hk⟩ r (Nat.lt_succ_self k)
        rw [hval₂ (f₁ x) hfresh]
        have hA : f₁ x (W.A ⟨k, hk⟩) = x (W.A ⟨k, hk⟩) :=
          hpres₁ x _ (fun j' r' _ => W.hAS ⟨k, hk⟩ j' r')
        have hB : f₁ x (W.B ⟨k, hk⟩) = x (W.B ⟨k, hk⟩) :=
          hpres₁ x _ (fun j' r' _ => W.hBS ⟨k, hk⟩ j' r')
        rw [hA, hB]
        cases k with
        | zero => simp [ltRec]
        | succ k' =>
          simp only [Nat.add_eq_zero_iff, one_ne_zero, and_false, ↓reduceDIte, Nat.add_sub_cancel]
          have hprev := hval₁ x (fun j' r' hj' => hx j' r' (Nat.lt_succ_of_lt hj'))
            ⟨k', by omega⟩ (Nat.lt_succ_self k')
          rw [hprev]
          rfl
      · have hjlt : j.val < k := by omega
        rw [hpres₂ _ (W.S j 2) (fun r h => by
          have := (W.hS_inj j 2 ⟨k, hk⟩ r h).1
          have : j.val = k := congrArg Fin.val this
          omega)]
        exact hval₁ x (fun j' r' hj' => hx j' r' (Nat.lt_succ_of_lt hj')) j hjlt

lemma ltCircuit_spec {ι : Type} [DecidableEq ι] {w : ℕ} (hw : 0 < w) (W : LtWires ι w) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (ltCircuit W) f ∧
      (∀ x z, (∀ (j : Fin w) (r : Fin 3), z ≠ W.S j r) → f x z = x z) ∧
      (∀ x, (∀ (j : Fin w) (r : Fin 3), x (W.S j r) = false) →
        f x (W.S ⟨w - 1, by omega⟩ 2) =
          decide (bitsToNat (fun i => x (W.A i)) < bitsToNat (fun i => x (W.B i)))) := by
  obtain ⟨f, hf, hpres, hval⟩ := ltPrefixCircuit_spec W w le_rfl
  refine ⟨f, hf, ?_, ?_⟩
  · intro x z hz; exact hpres x z (fun j r _ => hz j r)
  · intro x hx
    have h1 := hval x (fun j r _ => hx j r) ⟨w - 1, by omega⟩ (by omega)
    have h2 := ltRec_eq_decide (fun i => x (W.A i)) (fun i => x (W.B i)) w le_rfl
    have heq : w - 1 + 1 = w := by omega
    rw [h1]
    have h3 : ltRec (fun i => x (W.A i)) (fun i => x (W.B i)) (w - 1 + 1) (by omega) =
        ltRec (fun i => x (W.A i)) (fun i => x (W.B i)) w le_rfl := by
      congr 1
    rw [h3, h2]

/-! ### Section 3: Batcher's Bitonic Sorting Network and 0-1 Principle -/

abbrev CompPair (n : ℕ) := { p : Fin n × Fin n // p.1 ≠ p.2 }

def applyComp {n : ℕ} {α : Type*} [LinearOrder α] (p : CompPair n) (v : Fin n → α) : Fin n → α :=
  if v p.val.2 < v p.val.1 then v ∘ Equiv.swap p.val.1 p.val.2 else v

def applyNet {n : ℕ} {α : Type*} [LinearOrder α] (net : List (CompPair n)) (v : Fin n → α) :
    Fin n → α :=
  net.foldl (fun acc p => applyComp p acc) v

@[simp] lemma applyNet_nil {n : ℕ} {α : Type*} [LinearOrder α] (v : Fin n → α) :
    applyNet [] v = v := rfl

@[simp] lemma applyNet_cons {n : ℕ} {α : Type*} [LinearOrder α] (p : CompPair n)
    (net : List (CompPair n)) (v : Fin n → α) :
    applyNet (p :: net) v = applyNet net (applyComp p v) := rfl

@[simp] lemma applyNet_append {n : ℕ} {α : Type*} [LinearOrder α]
    (net₁ net₂ : List (CompPair n)) (v : Fin n → α) :
    applyNet (net₁ ++ net₂) v = applyNet net₂ (applyNet net₁ v) := by
  simp [applyNet, List.foldl_append]

def compSwap {n : ℕ} {α : Type*} [LinearOrder α] (p : CompPair n) (v : Fin n → α) :
    Equiv.Perm (Fin n) :=
  if v p.val.2 < v p.val.1 then Equiv.swap p.val.1 p.val.2 else 1

lemma applyComp_eq_compSwap {n : ℕ} {α : Type*} [LinearOrder α] (p : CompPair n) (v : Fin n → α) :
    applyComp p v = v ∘ compSwap p v := by
  unfold applyComp compSwap
  split_ifs <;> rfl

def netPerm {n : ℕ} {α : Type*} [LinearOrder α] :
    List (CompPair n) → (Fin n → α) → Equiv.Perm (Fin n)
  | [], _ => 1
  | p :: ps, v => compSwap p v * netPerm ps (applyComp p v)

lemma applyNet_eq_comp_netPerm {n : ℕ} {α : Type*} [LinearOrder α]
    (net : List (CompPair n)) (v : Fin n → α) :
    applyNet net v = v ∘ netPerm net v := by
  induction net generalizing v with
  | nil => rfl
  | cons p ps ih =>
    simp only [applyNet_cons, netPerm]
    rw [ih (applyComp p v), applyComp_eq_compSwap]
    rfl

lemma applyComp_monotone_comp {n : ℕ} {α β : Type*} [LinearOrder α] [LinearOrder β]
    {f : α → β} (hf : Monotone f) (p : CompPair n) (v : Fin n → α) :
    applyComp p (f ∘ v) = f ∘ applyComp p v := by
  unfold applyComp
  simp only [Function.comp_apply]
  split_ifs with h1 h2 h2
  · rfl
  · exact absurd (lt_of_lt_of_le h1 (hf (le_of_not_gt h2))) (lt_irrefl _)
  · have hle : f (v p.val.2) ≤ f (v p.val.1) := hf (le_of_lt h2)
    have heq : f (v p.val.2) = f (v p.val.1) := le_antisymm hle (le_of_not_gt h1)
    funext i
    by_cases hi1 : i = p.val.1
    · subst hi1; simp [heq]
    · by_cases hi2 : i = p.val.2
      · subst hi2; simp [heq]
      · simp [Equiv.swap_apply_of_ne_of_ne hi1 hi2]
  · rfl

lemma applyNet_monotone_comp {n : ℕ} {α β : Type*} [LinearOrder α] [LinearOrder β]
    {f : α → β} (hf : Monotone f) (net : List (CompPair n)) (v : Fin n → α) :
    applyNet net (f ∘ v) = f ∘ applyNet net v := by
  induction net generalizing v with
  | nil => rfl
  | cons p ps ih =>
    simp only [applyNet_cons, applyComp_monotone_comp hf, ih]

lemma zero_one_principle {n : ℕ} (net : List (CompPair n))
    (hbool : ∀ b : Fin n → Bool, Monotone (applyNet net b)) :
    ∀ {α : Type*} [LinearOrder α] (v : Fin n → α), Monotone (applyNet net v) := by
  intro α _ v i j hij
  by_contra hlt
  push Not at hlt
  let f : α → Bool := fun x => decide (applyNet net v i ≤ x)
  have hf : Monotone f := by
    intro x y hxy
    simp only [f]
    by_cases hx : applyNet net v i ≤ x
    · simp [hx, le_trans hx hxy]
    · simp [hx]
  have hm := hbool (f ∘ v) hij
  rw [applyNet_monotone_comp hf] at hm
  simp only [Function.comp_apply, f, le_refl, decide_true,
    decide_eq_false_iff_not.mpr (not_le_of_gt hlt)] at hm
  exact absurd hm (by decide)

def mapCompPair {m n : ℕ} (e : Fin m → Fin n) (he : Function.Injective e) (p : CompPair m) :
    CompPair n :=
  ⟨(e p.val.1, e p.val.2), fun h => p.prop (he h)⟩

def mapNet {m n : ℕ} (e : Fin m → Fin n) (he : Function.Injective e)
    (net : List (CompPair m)) : List (CompPair n) :=
  net.map (mapCompPair e he)

@[simp] lemma length_mapNet {m n : ℕ} (e : Fin m → Fin n) (he : Function.Injective e)
    (net : List (CompPair m)) : (mapNet e he net).length = net.length := by
  simp [mapNet]

lemma applyComp_mapCompPair_of_mem {m n : ℕ} {α : Type*} [LinearOrder α]
    (e : Fin m → Fin n) (he : Function.Injective e) (p : CompPair m) (v : Fin n → α) :
    (applyComp (mapCompPair e he p) v) ∘ e = applyComp p (v ∘ e) := by
  unfold applyComp mapCompPair
  simp only [Function.comp_apply]
  split_ifs with h
  · funext i
    simp only [Function.comp_apply]
    by_cases h1 : i = p.val.1
    · subst h1; simp
    · by_cases h2 : i = p.val.2
      · subst h2; simp
      · have he1 : e i ≠ e p.val.1 := fun heq => h1 (he heq)
        have he2 : e i ≠ e p.val.2 := fun heq => h2 (he heq)
        simp [Equiv.swap_apply_of_ne_of_ne h1 h2, Equiv.swap_apply_of_ne_of_ne he1 he2]
  · rfl

lemma applyComp_mapCompPair_of_not_mem {m n : ℕ} {α : Type*} [LinearOrder α]
    (e : Fin m → Fin n) (he : Function.Injective e) (p : CompPair m) (v : Fin n → α)
    (j : Fin n) (hj : ∀ i : Fin m, e i ≠ j) :
    applyComp (mapCompPair e he p) v j = v j := by
  unfold applyComp mapCompPair
  split_ifs
  · simp only [Function.comp_apply]
    rw [Equiv.swap_apply_of_ne_of_ne (hj p.val.1).symm (hj p.val.2).symm]
  · rfl

lemma applyNet_mapNet_comp {m n : ℕ} {α : Type*} [LinearOrder α]
    (e : Fin m → Fin n) (he : Function.Injective e) (net : List (CompPair m)) (v : Fin n → α) :
    (applyNet (mapNet e he net) v) ∘ e = applyNet net (v ∘ e) := by
  induction net generalizing v with
  | nil => rfl
  | cons p ps ih =>
    change applyNet (mapCompPair e he p :: mapNet e he ps) v ∘ e = _
    rw [applyNet_cons, ih, applyComp_mapCompPair_of_mem]
    rfl

lemma applyNet_mapNet_outside {m n : ℕ} {α : Type*} [LinearOrder α]
    (e : Fin m → Fin n) (he : Function.Injective e) (net : List (CompPair m)) (v : Fin n → α)
    (j : Fin n) (hj : ∀ i : Fin m, e i ≠ j) :
    applyNet (mapNet e he net) v j = v j := by
  induction net generalizing v with
  | nil => rfl
  | cons p ps ih =>
    change applyNet (mapCompPair e he p :: mapNet e he ps) v j = v j
    rw [applyNet_cons, ih, applyComp_mapCompPair_of_not_mem e he p v j hj]

def loEmb (k : ℕ) : Fin (2 ^ k) → Fin (2 ^ (k + 1)) :=
  fun i => ⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩

def hiEmb (k : ℕ) : Fin (2 ^ k) → Fin (2 ^ (k + 1)) :=
  fun i => ⟨i.val + 2 ^ k, by have := i.isLt; rw [pow_succ]; omega⟩

def hiRevEmb (k : ℕ) : Fin (2 ^ k) → Fin (2 ^ (k + 1)) :=
  fun i => ⟨2 ^ (k + 1) - 1 - i.val, by have := i.isLt; rw [pow_succ]; omega⟩

lemma loEmb_injective (k : ℕ) : Function.Injective (loEmb k) := by
  intro a b h; exact Fin.ext (by simpa [loEmb] using congrArg Fin.val h)

lemma hiEmb_injective (k : ℕ) : Function.Injective (hiEmb k) := by
  intro a b h; exact Fin.ext (by have := congrArg Fin.val h; simp [hiEmb] at this; omega)

lemma hiRevEmb_injective (k : ℕ) : Function.Injective (hiRevEmb k) := by
  intro a b h
  have := congrArg Fin.val h
  simp [hiRevEmb] at this
  have ha := a.isLt; have hb := b.isLt; have hpow : 2 ^ (k + 1) = 2 * 2 ^ k := by ring
  exact Fin.ext (by omega)

def halfCleanerPair (k : ℕ) (i : Fin (2 ^ k)) : CompPair (2 ^ (k + 1)) :=
  ⟨(loEmb k i, hiEmb k i), fun h => by
    have := congrArg Fin.val h
    simp [loEmb, hiEmb] at this⟩

def halfCleaner (k : ℕ) : List (CompPair (2 ^ (k + 1))) :=
  (List.finRange (2 ^ k)).map (halfCleanerPair k)

lemma length_halfCleaner (k : ℕ) : (halfCleaner k).length = 2 ^ k := by
  simp [halfCleaner]

def bitonicMerge : (k : ℕ) → List (CompPair (2 ^ k))
  | 0 => []
  | k + 1 =>
    halfCleaner k ++
    mapNet (loEmb k) (loEmb_injective k) (bitonicMerge k) ++
    mapNet (hiEmb k) (hiEmb_injective k) (bitonicMerge k)

def bitonicSort : (k : ℕ) → List (CompPair (2 ^ k))
  | 0 => []
  | k + 1 =>
    mapNet (loEmb k) (loEmb_injective k) (bitonicSort k) ++
    mapNet (hiRevEmb k) (hiRevEmb_injective k) (bitonicSort k) ++
    bitonicMerge (k + 1)

lemma length_bitonicMerge_le (k : ℕ) : (bitonicMerge k).length ≤ k * 2 ^ k := by
  induction k with
  | zero => simp [bitonicMerge]
  | succ k ih =>
    simp only [bitonicMerge, List.length_append, length_halfCleaner, length_mapNet]
    have hpow : (k + 1) * 2 ^ (k + 1) = 2 * (k * 2 ^ k) + 2 * 2 ^ k := by ring
    omega

lemma length_bitonicSort_le (k : ℕ) : (bitonicSort k).length ≤ k ^ 2 * 2 ^ k := by
  induction k with
  | zero => simp [bitonicSort]
  | succ k ih =>
    simp only [bitonicSort, List.length_append, length_mapNet]
    have hm := length_bitonicMerge_le (k + 1)
    have h1 : 2 * (bitonicSort k).length ≤ 2 * (k ^ 2 * 2 ^ k) := Nat.mul_le_mul_left 2 ih
    have h2 : 2 * (k ^ 2 * 2 ^ k) + (k + 1) * 2 ^ (k + 1) ≤ (k + 1) ^ 2 * 2 ^ (k + 1) := by
      have : (k + 1) ^ 2 * 2 ^ (k + 1) = 2 * (k ^ 2 * 2 ^ k) + (k + 1) * 2 ^ (k + 1) + k * 2 ^ (k + 1) := by ring
      omega
    omega

lemma applyNet_halfCleaner_bool (k : ℕ) (v : Fin (2 ^ (k + 1)) → Bool) :
    (∀ i : Fin (2 ^ k),
      applyNet (halfCleaner k) v (loEmb k i) = (v (loEmb k i) && v (hiEmb k i))) ∧
    (∀ i : Fin (2 ^ k),
      applyNet (halfCleaner k) v (hiEmb k i) = (v (loEmb k i) || v (hiEmb k i))) := by
  have haux : ∀ (l : List (Fin (2 ^ k))) (hl : l.Nodup) (u : Fin (2 ^ (k + 1)) → Bool),
      (∀ i : Fin (2 ^ k),
        applyNet (l.map (halfCleanerPair k)) u (loEmb k i) =
        if i ∈ l then (u (loEmb k i) && u (hiEmb k i)) else u (loEmb k i)) ∧
      (∀ i : Fin (2 ^ k),
        applyNet (l.map (halfCleanerPair k)) u (hiEmb k i) =
        if i ∈ l then (u (loEmb k i) || u (hiEmb k i)) else u (hiEmb k i)) := by
    intro l
    induction l with
    | nil => intro _ u; simp
    | cons j js ih =>
      intro hl u
      rw [List.nodup_cons] at hl
      simp only [List.map_cons, applyNet_cons]
      obtain ⟨hlo, hhi⟩ := ih hl.2 (applyComp (halfCleanerPair k j) u)
      have hcomp_lo : ∀ i : Fin (2 ^ k),
          applyComp (halfCleanerPair k j) u (loEmb k i) =
          if i = j then (u (loEmb k j) && u (hiEmb k j)) else u (loEmb k i) := by
        intro i
        unfold applyComp halfCleanerPair
        by_cases hij : i = j
        · subst hij
          cases hu1 : u (loEmb k i) <;> cases hu2 : u (hiEmb k i) <;>
            simp [hu1, hu2, show ¬ ((true : Bool) < false) by decide,
              show ((false : Bool) < true) by decide]
        · have hne1 : loEmb k i ≠ loEmb k j := fun h => hij (loEmb_injective k h)
          have hne2 : loEmb k i ≠ hiEmb k j := fun h => by
            have := congrArg Fin.val h; simp [loEmb, hiEmb] at this; have := i.isLt; omega
          split_ifs <;> simp [hij, Equiv.swap_apply_of_ne_of_ne hne1 hne2]
      have hcomp_hi : ∀ i : Fin (2 ^ k),
          applyComp (halfCleanerPair k j) u (hiEmb k i) =
          if i = j then (u (loEmb k j) || u (hiEmb k j)) else u (hiEmb k i) := by
        intro i
        unfold applyComp halfCleanerPair
        by_cases hij : i = j
        · subst hij
          cases hu1 : u (loEmb k i) <;> cases hu2 : u (hiEmb k i) <;>
            simp [hu1, hu2, show ¬ ((true : Bool) < false) by decide,
              show ((false : Bool) < true) by decide]
        · have hne1 : hiEmb k i ≠ loEmb k j := fun h => by
            have := congrArg Fin.val h; simp [loEmb, hiEmb] at this; have := j.isLt; omega
          have hne2 : hiEmb k i ≠ hiEmb k j := fun h => hij (hiEmb_injective k h)
          split_ifs <;> simp [hij, Equiv.swap_apply_of_ne_of_ne hne1 hne2]
      constructor
      · intro i
        rw [hlo i, hcomp_lo i, hcomp_hi i]
        by_cases hij : i = j
        · subst hij; simp [hl.1]
        · simp [hij]
      · intro i
        rw [hhi i, hcomp_lo i, hcomp_hi i]
        by_cases hij : i = j
        · subst hij; simp [hl.1]
        · simp [hij]
  obtain ⟨h1, h2⟩ := haux (List.finRange (2 ^ k)) (List.nodup_finRange _) v
  exact ⟨fun i => by simpa [halfCleaner] using h1 i, fun i => by simpa [halfCleaner] using h2 i⟩

def IsBitonic {n : ℕ} (v : Fin n → Bool) : Prop :=
  (∃ a b : ℕ, a ≤ b ∧ b ≤ n ∧ ∀ i : Fin n, v i = decide (a ≤ i.val ∧ i.val < b)) ∨
  (∃ a b : ℕ, a ≤ b ∧ b ≤ n ∧ ∀ i : Fin n, v i = decide (¬ (a ≤ i.val ∧ i.val < b)))

lemma isBitonic_const {n : ℕ} (c : Bool) : IsBitonic (fun _ : Fin n => c) := by
  cases c
  · left; exact ⟨0, 0, le_rfl, Nat.zero_le n, fun i => by simp⟩
  · right; exact ⟨0, 0, le_rfl, Nat.zero_le n, fun i => by simp⟩

lemma halfCleaner_interval (h : ℕ) (a b : ℕ) (hab : a ≤ b) (hbn : b ≤ 2 * h)
    (v : Fin (2 * h) → Bool)
    (hv : ∀ i : Fin (2 * h), v i = decide (a ≤ i.val ∧ i.val < b)) :
    let lo : Fin h → Bool := fun i =>
      v ⟨i.val, by omega⟩ && v ⟨i.val + h, by omega⟩
    let hi : Fin h → Bool := fun i =>
      v ⟨i.val, by omega⟩ || v ⟨i.val + h, by omega⟩
    IsBitonic lo ∧ IsBitonic hi ∧ (∀ i j : Fin h, lo i ≤ hi j) := by
  intro lo hi
  by_cases hlen : b - a ≤ h
  · have hlo : lo = fun _ => false := by
      funext i
      simp only [lo, hv]
      have hi_lt := i.isLt
      by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
        simp [h1, h2] <;> omega
    refine ⟨hlo ▸ isBitonic_const false, ?_, fun i j => by rw [hlo]; exact Bool.false_le _⟩
    by_cases hbh : b ≤ h
    · left
      refine ⟨a, b, hab, hbh, fun i => ?_⟩
      simp only [hi, hv]
      have := i.isLt
      by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
        simp [h1, h2] <;> omega
    · by_cases hah : h ≤ a
      · left
        refine ⟨a - h, b - h, by omega, by omega, fun i => ?_⟩
        simp only [hi, hv]
        have := i.isLt
        by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
          simp [h1, h2] <;> omega
      · right
        refine ⟨b - h, a, by omega, by omega, fun i => ?_⟩
        simp only [hi, hv]
        have := i.isLt
        by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
          simp [h1, h2] <;> omega
  · have hhi : hi = fun _ => true := by
      funext i
      simp only [hi, hv]
      have := i.isLt
      by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
        simp [h1, h2] <;> omega
    refine ⟨?_, hhi ▸ isBitonic_const true, fun i j => by rw [hhi]; exact Bool.le_true _⟩
    left
    refine ⟨a, b - h, by omega, by omega, fun i => ?_⟩
    simp only [lo, hv]
    have := i.isLt
    by_cases h1 : a ≤ i.val ∧ i.val < b <;> by_cases h2 : a ≤ i.val + h ∧ i.val + h < b <;>
      simp [h1, h2] <;> omega

lemma isBitonic_not {n : ℕ} {v : Fin n → Bool} (hv : IsBitonic v) :
    IsBitonic (fun i => !v i) := by
  rcases hv with ⟨a, b, hab, hbn, h⟩ | ⟨a, b, hab, hbn, h⟩
  · right
    refine ⟨a, b, hab, hbn, fun i => ?_⟩
    dsimp only
    rw [h i]
    by_cases h1 : a ≤ i.val ∧ i.val < b <;> simp [h1]
  · left
    refine ⟨a, b, hab, hbn, fun i => ?_⟩
    dsimp only
    rw [h i]
    by_cases h1 : a ≤ i.val ∧ i.val < b <;> simp [h1]

lemma halfCleaner_bitonic (k : ℕ) (v : Fin (2 ^ (k + 1)) → Bool) (hv : IsBitonic v) :
    let u := applyNet (halfCleaner k) v
    IsBitonic (u ∘ loEmb k) ∧ IsBitonic (u ∘ hiEmb k) ∧
      ∀ i j : Fin (2 ^ k), u (loEmb k i) ≤ u (hiEmb k j) := by
  intro u
  obtain ⟨hlo, hhi⟩ := applyNet_halfCleaner_bool k v
  have hpow : 2 ^ (k + 1) = 2 * 2 ^ k := by ring
  let e : Fin (2 * 2 ^ k) ≃ Fin (2 ^ (k + 1)) := finCongr hpow.symm
  rcases hv with ⟨a, b, hab, hbn, h⟩ | ⟨a, b, hab, hbn, h⟩
  · have hv' : ∀ i : Fin (2 * 2 ^ k), v (e i) = decide (a ≤ i.val ∧ i.val < b) := by
      intro i; simpa [e] using h (e i)
    obtain ⟨hb1, hb2, hle⟩ := halfCleaner_interval (2 ^ k) a b hab (by omega) (v ∘ e) hv'
    have heq1 : u ∘ loEmb k = fun i : Fin (2 ^ k) =>
        (v ∘ e) ⟨i.val, by omega⟩ && (v ∘ e) ⟨i.val + 2 ^ k, by omega⟩ := by
      funext i; simp only [Function.comp_apply, u, hlo i]; rfl
    have heq2 : u ∘ hiEmb k = fun i : Fin (2 ^ k) =>
        (v ∘ e) ⟨i.val, by omega⟩ || (v ∘ e) ⟨i.val + 2 ^ k, by omega⟩ := by
      funext i; simp only [Function.comp_apply, u, hhi i]; rfl
    refine ⟨heq1 ▸ hb1, heq2 ▸ hb2, fun i j => ?_⟩
    rw [show u (loEmb k i) = (u ∘ loEmb k) i from rfl,
        show u (hiEmb k j) = (u ∘ hiEmb k) j from rfl, heq1, heq2]
    exact hle i j
  · have hv' : ∀ i : Fin (2 * 2 ^ k), (!(v (e i))) = decide (a ≤ i.val ∧ i.val < b) := by
      intro i
      rw [h (e i)]
      have hev : (e i).val = i.val := rfl
      rw [hev]
      by_cases h1 : a ≤ i.val ∧ i.val < b <;> simp [h1]
    obtain ⟨hb1, hb2, hle⟩ := halfCleaner_interval (2 ^ k) a b hab (by omega) (fun i => !(v (e i))) hv'
    have heq1 : u ∘ loEmb k = fun i : Fin (2 ^ k) =>
        !((!(v (e ⟨i.val, by omega⟩))) || (!(v (e ⟨i.val + 2 ^ k, by omega⟩)))) := by
      funext i
      simp only [Function.comp_apply, u, hlo i, Bool.not_or, Bool.not_not]
      rfl
    have heq2 : u ∘ hiEmb k = fun i : Fin (2 ^ k) =>
        !((!(v (e ⟨i.val, by omega⟩))) && (!(v (e ⟨i.val + 2 ^ k, by omega⟩)))) := by
      funext i
      simp only [Function.comp_apply, u, hhi i, Bool.not_and, Bool.not_not]
      rfl
    refine ⟨heq1 ▸ isBitonic_not hb2, heq2 ▸ isBitonic_not hb1, fun i j => ?_⟩
    have hle' := hle j i
    rw [show u (loEmb k i) = (u ∘ loEmb k) i from rfl,
        show u (hiEmb k j) = (u ∘ hiEmb k) j from rfl, heq1, heq2]
    dsimp only at hle' ⊢
    generalize v (e ⟨i.val, by omega⟩) = b1 at hle' ⊢
    generalize v (e ⟨i.val + 2 ^ k, by omega⟩) = b2 at hle' ⊢
    generalize v (e ⟨j.val, by omega⟩) = b3 at hle' ⊢
    generalize v (e ⟨j.val + 2 ^ k, by omega⟩) = b4 at hle' ⊢
    revert hle'
    cases b1 <;> cases b2 <;> cases b3 <;> cases b4 <;> decide

lemma bitonicMerge_monotone (k : ℕ) (v : Fin (2 ^ k) → Bool) (hv : IsBitonic v) :
    Monotone (applyNet (bitonicMerge k) v) := by
  induction k with
  | zero =>
    intro i j _
    have : i = j := Fin.ext (by have := i.isLt; have := j.isLt; omega)
    subst this; exact le_rfl
  | succ k ih =>
    simp only [bitonicMerge, applyNet_append]
    set u := applyNet (halfCleaner k) v
    obtain ⟨hb_lo, hb_hi, hle⟩ := halfCleaner_bitonic k v hv
    set u₁ := applyNet (mapNet (loEmb k) (loEmb_injective k) (bitonicMerge k)) u
    set u₂ := applyNet (mapNet (hiEmb k) (hiEmb_injective k) (bitonicMerge k)) u₁
    have hlo_outside : ∀ i : Fin (2 ^ k), u₁ (hiEmb k i) = u (hiEmb k i) := by
      intro i
      exact applyNet_mapNet_outside (loEmb k) (loEmb_injective k) (bitonicMerge k) u (hiEmb k i)
        (fun j h => by have := congrArg Fin.val h; simp [loEmb, hiEmb] at this; have := j.isLt; omega)
    have hhi_outside : ∀ i : Fin (2 ^ k), u₂ (loEmb k i) = u₁ (loEmb k i) := by
      intro i
      exact applyNet_mapNet_outside (hiEmb k) (hiEmb_injective k) (bitonicMerge k) u₁ (loEmb k i)
        (fun j h => by have := congrArg Fin.val h; simp [loEmb, hiEmb] at this; have := i.isLt; omega)
    have hlo_eq : u₂ ∘ loEmb k = applyNet (bitonicMerge k) (u ∘ loEmb k) := by
      funext i
      simp only [Function.comp_apply, hhi_outside i]
      exact congrFun (applyNet_mapNet_comp (loEmb k) (loEmb_injective k) (bitonicMerge k) u) i
    have hhi_eq : u₂ ∘ hiEmb k = applyNet (bitonicMerge k) (u ∘ hiEmb k) := by
      have hu1_hi : u₁ ∘ hiEmb k = u ∘ hiEmb k := by funext i; exact hlo_outside i
      rw [← hu1_hi]
      exact applyNet_mapNet_comp (hiEmb k) (hiEmb_injective k) (bitonicMerge k) u₁
    have hm_lo : Monotone (u₂ ∘ loEmb k) := hlo_eq ▸ ih (u ∘ loEmb k) hb_lo
    have hm_hi : Monotone (u₂ ∘ hiEmb k) := hhi_eq ▸ ih (u ∘ hiEmb k) hb_hi
    have hcross : ∀ i j : Fin (2 ^ k), u₂ (loEmb k i) ≤ u₂ (hiEmb k j) := by
      intro i j
      have h1 : u₂ (loEmb k i) = (u ∘ loEmb k) (netPerm (bitonicMerge k) (u ∘ loEmb k) i) := by
        have := congrFun (hlo_eq.trans (applyNet_eq_comp_netPerm (bitonicMerge k) (u ∘ loEmb k))) i
        simpa using this
      have h2 : u₂ (hiEmb k j) = (u ∘ hiEmb k) (netPerm (bitonicMerge k) (u ∘ hiEmb k) j) := by
        have := congrFun (hhi_eq.trans (applyNet_eq_comp_netPerm (bitonicMerge k) (u ∘ hiEmb k))) j
        simpa using this
      rw [h1, h2]
      exact hle _ _
    have hpow : 2 ^ (k + 1) = 2 * 2 ^ k := by ring
    intro x y hxy
    by_cases hx : x.val < 2 ^ k
    · by_cases hy : y.val < 2 ^ k
      · have hx' : x = loEmb k ⟨x.val, hx⟩ := Fin.ext rfl
        have hy' : y = loEmb k ⟨y.val, hy⟩ := Fin.ext rfl
        rw [hx', hy']
        exact hm_lo (show (⟨x.val, hx⟩ : Fin (2 ^ k)) ≤ ⟨y.val, hy⟩ from hxy)
      · have hx' : x = loEmb k ⟨x.val, hx⟩ := Fin.ext rfl
        have hy_lt : y.val - 2 ^ k < 2 ^ k := by have := y.isLt; omega
        have hy' : y = hiEmb k ⟨y.val - 2 ^ k, hy_lt⟩ := Fin.ext (by simp [hiEmb]; omega)
        rw [hx', hy']
        exact hcross _ _
    · have hy : ¬ (y.val < 2 ^ k) := by
        have : x.val ≤ y.val := hxy; omega
      have hx_lt : x.val - 2 ^ k < 2 ^ k := by have := x.isLt; omega
      have hy_lt : y.val - 2 ^ k < 2 ^ k := by have := y.isLt; omega
      have hx' : x = hiEmb k ⟨x.val - 2 ^ k, hx_lt⟩ := Fin.ext (by simp [hiEmb]; omega)
      have hy' : y = hiEmb k ⟨y.val - 2 ^ k, hy_lt⟩ := Fin.ext (by simp [hiEmb]; omega)
      rw [hx', hy']
      exact hm_hi (show (⟨x.val - 2 ^ k, hx_lt⟩ : Fin (2 ^ k)) ≤ ⟨y.val - 2 ^ k, hy_lt⟩ by
        show x.val - 2 ^ k ≤ y.val - 2 ^ k; have : x.val ≤ y.val := hxy; omega)

lemma monotone_bool_interval {n : ℕ} (v : Fin n → Bool) (hv : Monotone v) :
    ∃ a : ℕ, a ≤ n ∧ ∀ i : Fin n, v i = decide (a ≤ i.val) := by
  by_cases hex : ∃ i : Fin n, v i = true
  · classical
    let s : Finset (Fin n) := Finset.univ.filter (fun i => v i = true)
    have hs : s.Nonempty := by
      obtain ⟨i, hi⟩ := hex; exact ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hi⟩⟩
    let m := s.min' hs
    refine ⟨m.val, Nat.le_of_lt m.isLt, fun i => ?_⟩
    by_cases hmi : m.val ≤ i.val
    · have hm_true : v m = true := (Finset.mem_filter.mp (Finset.min'_mem s hs)).2
      have hi_true : v i = true := by
        have hle := hv (show m ≤ i from hmi)
        rw [hm_true] at hle
        cases hvi : v i
        · rw [hvi] at hle; exact absurd hle (by decide)
        · rfl
      simp [hmi, hi_true]
    · have hi_false : v i = false := by
        by_contra h
        have hi_true : v i = true := by cases hvi : v i <;> simp_all
        have hmem : i ∈ s := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hi_true⟩
        have hle : m ≤ i := Finset.min'_le s i hmem
        exact hmi hle
      simp [hmi, hi_false]
  · push Not at hex
    refine ⟨n, le_rfl, fun i => ?_⟩
    have hi_false : v i = false := by
      cases hvi : v i
      · rfl
      · exact absurd hvi (hex i)
    have hlt : ¬ (n ≤ i.val) := Nat.not_le_of_gt i.isLt
    simp [hi_false, hlt]

lemma bitonicSort_monotone_bool (k : ℕ) (v : Fin (2 ^ k) → Bool) :
    Monotone (applyNet (bitonicSort k) v) := by
  induction k with
  | zero =>
    intro i j _
    have : i = j := Fin.ext (by have := i.isLt; have := j.isLt; omega)
    subst this; exact le_rfl
  | succ k ih =>
    simp only [bitonicSort, applyNet_append]
    have hpow : 2 ^ (k + 1) = 2 * 2 ^ k := by ring
    set u₁ := applyNet (mapNet (loEmb k) (loEmb_injective k) (bitonicSort k)) v
    set u₂ := applyNet (mapNet (hiRevEmb k) (hiRevEmb_injective k) (bitonicSort k)) u₁
    have hlo_outside : ∀ i : Fin (2 ^ k), u₁ (hiRevEmb k i) = v (hiRevEmb k i) := by
      intro i
      exact applyNet_mapNet_outside (loEmb k) (loEmb_injective k) (bitonicSort k) v (hiRevEmb k i)
        (fun j h => by
          have := congrArg Fin.val h; simp [loEmb, hiRevEmb] at this
          have := i.isLt; have := j.isLt; omega)
    have hhi_outside : ∀ i : Fin (2 ^ k), u₂ (loEmb k i) = u₁ (loEmb k i) := by
      intro i
      exact applyNet_mapNet_outside (hiRevEmb k) (hiRevEmb_injective k) (bitonicSort k) u₁ (loEmb k i)
        (fun j h => by
          have := congrArg Fin.val h; simp [loEmb, hiRevEmb] at this
          have := i.isLt; have := j.isLt; omega)
    have hm_lo : Monotone (u₂ ∘ loEmb k) := by
      have heq : u₂ ∘ loEmb k = applyNet (bitonicSort k) (v ∘ loEmb k) := by
        funext i
        simp only [Function.comp_apply, hhi_outside i]
        exact congrFun (applyNet_mapNet_comp (loEmb k) (loEmb_injective k) (bitonicSort k) v) i
      rw [heq]; exact ih _
    have hm_hiRev : Monotone (u₂ ∘ hiRevEmb k) := by
      have heq : u₂ ∘ hiRevEmb k = applyNet (bitonicSort k) (u₁ ∘ hiRevEmb k) :=
        applyNet_mapNet_comp (hiRevEmb k) (hiRevEmb_injective k) (bitonicSort k) u₁
      rw [heq]; exact ih _
    obtain ⟨a, ha, hlo_int⟩ := monotone_bool_interval (u₂ ∘ loEmb k) hm_lo
    obtain ⟨c, hc, hhi_int⟩ := monotone_bool_interval (u₂ ∘ hiRevEmb k) hm_hiRev
    have hbit : IsBitonic u₂ := by
      left
      have hpow : 2 ^ (k + 1) = 2 * 2 ^ k := by ring
      refine ⟨a, 2 ^ (k + 1) - c, by omega, by omega, fun x => ?_⟩
      by_cases hx : x.val < 2 ^ k
      · have hx' : x = loEmb k ⟨x.val, hx⟩ := Fin.ext rfl
        have := hlo_int ⟨x.val, hx⟩
        simp only [Function.comp_apply, ← hx'] at this
        rw [this]
        have : x.val < 2 ^ (k + 1) - c := by omega
        simp [this]
      · have hidx_lt : 2 ^ (k + 1) - 1 - x.val < 2 ^ k := by
          have := x.isLt; omega
        have hx' : x = hiRevEmb k ⟨2 ^ (k + 1) - 1 - x.val, hidx_lt⟩ := by
          apply Fin.ext; simp [hiRevEmb]; have := x.isLt; omega
        have := hhi_int ⟨2 ^ (k + 1) - 1 - x.val, hidx_lt⟩
        simp only [Function.comp_apply, ← hx'] at this
        rw [this]
        have h1 : a ≤ x.val := by omega
        have h2 : (c ≤ 2 ^ (k + 1) - 1 - x.val) ↔ x.val < 2 ^ (k + 1) - c := by
          have := x.isLt; omega
        simp [h1, h2]
    exact bitonicMerge_monotone (k + 1) u₂ hbit

theorem bitonicSort_monotone {α : Type*} [LinearOrder α] (k : ℕ) (v : Fin (2 ^ k) → α) :
    Monotone (applyNet (bitonicSort k) v) :=
  zero_one_principle (bitonicSort k) (bitonicSort_monotone_bool k) v

lemma sorted_unique_pos {n : ℕ} {α : Type*} [LinearOrder α] (v : Fin n → α)
    (π : Equiv.Perm (Fin n)) (hmono : Monotone (v ∘ π))
    (i₀ : Fin n) (huniq : ∀ j : Fin n, v j = v i₀ → j = i₀) :
    (π.symm i₀).val = (Finset.univ.filter (fun j : Fin n => v j < v i₀)).card := by
  let t : Fin n := π.symm i₀
  have hvt : (v ∘ π) t = v i₀ := by simp [t]
  have hfilt :
      Finset.univ.filter (fun k : Fin n => (v ∘ π) k < v i₀) =
      Finset.univ.filter (fun k : Fin n => k.val < t.val) := by
    ext k
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · intro hlt
      by_contra hge
      have htk : t ≤ k := Nat.le_of_not_gt hge
      have := hmono htk
      rw [hvt] at this
      exact not_lt_of_ge this hlt
    · intro hlt
      have hkt : k ≤ t := Nat.le_of_lt hlt
      have hle : (v ∘ π) k ≤ v i₀ := hvt ▸ hmono hkt
      refine lt_of_le_of_ne hle fun heq => ?_
      have hpk : π k = i₀ := huniq (π k) heq
      have hkt_eq : k = t := by
        apply π.injective
        simp [t, hpk]
      omega
  have hcard1 :
      (Finset.univ.filter (fun j : Fin n => v j < v i₀)).card =
      (Finset.univ.filter (fun k : Fin n => (v ∘ π) k < v i₀)).card := by
    refine Finset.card_bij (fun j _ => π.symm j) ?_ ?_ ?_
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Function.comp_apply] at hj ⊢
      simpa using hj
    · intro j₁ _ j₂ _ h; exact π.symm.injective h
    · intro k hk
      refine ⟨π k, ?_, by simp⟩
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Function.comp_apply] at hk ⊢
      exact hk
  rw [hcard1, hfilt]
  have hcard2 : (Finset.univ.filter (fun k : Fin n => k.val < t.val)).card = t.val := by
    conv_rhs => rw [← Finset.card_range t.val]
    refine Finset.card_bij (fun k _ => k.val) ?_ ?_ ?_
    · intro k hk
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_range] at hk ⊢
      exact hk
    · intro k₁ _ k₂ _ h; exact Fin.ext h
    · intro m hm
      rw [Finset.mem_range] at hm
      refine ⟨⟨m, Nat.lt_trans hm t.isLt⟩, ?_, rfl⟩
      rw [Finset.mem_filter]
      exact ⟨Finset.mem_univ _, hm⟩
  exact hcard2.symm

/-! ### Section 4: Batched Diagonal Gate `D^{⊗ 2^m}` via Bitonic Sort + Abel Summation -/

def flipListPerm {ι : Type} [DecidableEq ι] (l : List ι) : Equiv.Perm (ι → Bool) where
  toFun x z := if z ∈ l then !(x z) else x z
  invFun x z := if z ∈ l then !(x z) else x z
  left_inv x := by funext z; by_cases h : z ∈ l <;> simp [h]
  right_inv x := by funext z; by_cases h : z ∈ l <;> simp [h]

def flipListCircuit {ι : Type} (l : List ι) : PCircuit ι :=
  l.map (fun q => .single q xU)

lemma pCnotCount_flipListCircuit {ι : Type} (l : List ι) :
    pCnotCount (flipListCircuit l) = 0 := by
  induction l with
  | nil => rfl
  | cons q qs ih => simp [flipListCircuit, PGate.isCnot] at ih ⊢; exact ih

lemma implementsPerm_flipList {ι : Type} [DecidableEq ι] (l : List ι) (hl : l.Nodup) :
    ImplementsPerm (flipListCircuit l) (flipListPerm l) := by
  induction l with
  | nil =>
    intro ket x
    simp [flipListCircuit, flipListPerm]
  | cons q qs ih =>
    rw [List.nodup_cons] at hl
    have hq := implementsPerm_x q
    have hqs := ih hl.2
    have hcomp := hq.append hqs
    intro ket x
    change applyPCircuit ([.single q xU] ++ flipListCircuit qs) ket x = _
    rw [hcomp]
    congr 1
    funext z
    simp only [Equiv.Perm.mul_def, Equiv.symm_trans_apply, flipListPerm, flipPerm,
      Equiv.coe_fn_symm_mk]
    by_cases hzq : z = q
    · rw [hzq]; simp [hl.1]
    · by_cases hzs : z ∈ qs <;> simp [hzq, hzs, Function.update_of_ne hzq]

def flipFinsetCircuit {ι : Type} [DecidableEq ι] (s : Finset ι) : PCircuit ι :=
  flipListCircuit s.toList

lemma pCnotCount_flipFinsetCircuit {ι : Type} [DecidableEq ι] (s : Finset ι) :
    pCnotCount (flipFinsetCircuit s) = 0 :=
  pCnotCount_flipListCircuit s.toList

lemma flipFinsetCircuit_spec {ι : Type} [DecidableEq ι] (s : Finset ι) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (flipFinsetCircuit s) f ∧
      ∀ x z, f x z = if z ∈ s then !(x z) else x z := by
  refine ⟨flipListPerm s.toList, implementsPerm_flipList s.toList (Finset.nodup_toList s), ?_⟩
  intro x z
  simp [flipListPerm]

structure SwapRegWires (ι : Type) (w : ℕ) where
  ctrl : ι
  A : Fin w → ι
  B : Fin w → ι
  hA_inj : Function.Injective A
  hB_inj : Function.Injective B
  hAB : ∀ i j, A i ≠ B j
  hcA : ∀ i, ctrl ≠ A i
  hcB : ∀ i, ctrl ≠ B i

def swapRegPrefix {ι : Type} {w : ℕ} (W : SwapRegWires ι w) : (k : ℕ) → k ≤ w → PCircuit ι
  | 0, _ => []
  | k + 1, hk =>
    swapRegPrefix W k (Nat.le_of_succ_le hk) ++
    fredkinCircuit W.ctrl (W.A ⟨k, hk⟩) (W.B ⟨k, hk⟩)
      (W.hcA ⟨k, hk⟩) (W.hcB ⟨k, hk⟩) (W.hAB ⟨k, hk⟩ ⟨k, hk⟩)

def swapRegCircuit {ι : Type} {w : ℕ} (W : SwapRegWires ι w) : PCircuit ι :=
  swapRegPrefix W w le_rfl

lemma pCnotCount_swapRegPrefix {ι : Type} {w : ℕ} (W : SwapRegWires ι w) (k : ℕ) (hk : k ≤ w) :
    pCnotCount (swapRegPrefix W k hk) = 8 * k := by
  induction k with
  | zero => simp [swapRegPrefix]
  | succ k ih =>
    simp only [swapRegPrefix, pCnotCount_append, pCnotCount_fredkinCircuit]
    rw [ih (Nat.le_of_succ_le hk)]
    omega

lemma pCnotCount_swapRegCircuit {ι : Type} {w : ℕ} (W : SwapRegWires ι w) :
    pCnotCount (swapRegCircuit W) = 8 * w :=
  pCnotCount_swapRegPrefix W w le_rfl

lemma swapRegPrefix_spec {ι : Type} [DecidableEq ι] {w : ℕ} (W : SwapRegWires ι w)
    (k : ℕ) (hk : k ≤ w) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (swapRegPrefix W k hk) f ∧
      (∀ x z, (∀ j : Fin w, j.val < k → z ≠ W.A j ∧ z ≠ W.B j) → f x z = x z) ∧
      (∀ x (j : Fin w), j.val < k → f x (W.A j) = if x W.ctrl then x (W.B j) else x (W.A j)) ∧
      (∀ x (j : Fin w), j.val < k → f x (W.B j) = if x W.ctrl then x (W.A j) else x (W.B j)) := by
  induction k with
  | zero =>
    refine ⟨1, ImplementsPerm.nil, ?_, ?_, ?_⟩
    · intro x z _; rfl
    · intro x j hj; omega
    · intro x j hj; omega
  | succ k ih =>
    have hk' : k ≤ w := Nat.le_of_succ_le hk
    obtain ⟨f₁, hf₁, hpres₁, hA₁, hB₁⟩ := ih hk'
    let kFin : Fin w := ⟨k, hk⟩
    let f₂ := fredkinPerm W.ctrl (W.A kFin) (W.B kFin) (W.hcA kFin) (W.hcB kFin)
    have hf₂ := implementsPerm_fredkin W.ctrl (W.A kFin) (W.B kFin)
      (W.hcA kFin) (W.hcB kFin) (W.hAB kFin kFin)
    have hctrl : ∀ x, f₁ x W.ctrl = x W.ctrl := fun x =>
      hpres₁ x W.ctrl (fun j _ => ⟨W.hcA j, W.hcB j⟩)
    refine ⟨f₂ * f₁, hf₁.append hf₂, ?_, ?_, ?_⟩
    · intro x z hz
      have hzk := hz kFin (Nat.lt_succ_self k)
      rw [Equiv.Perm.mul_apply]
      have h2 : f₂ (f₁ x) z = f₁ x z := by
        simp only [f₂, fredkinPerm, Equiv.coe_fn_mk]
        split_ifs
        · simp [Equiv.swap_apply_of_ne_of_ne hzk.1 hzk.2]
        · rfl
      rw [h2]
      exact hpres₁ x z (fun j hj => hz j (Nat.lt_succ_of_lt hj))
    · intro x j hj
      rw [Equiv.Perm.mul_apply]
      by_cases hjk : j.val = k
      · have hjeq : j = kFin := Fin.ext hjk
        rw [hjeq]
        have hA_pre : f₁ x (W.A kFin) = x (W.A kFin) :=
          hpres₁ x (W.A kFin) (fun i hi => ⟨fun h => by have := congrArg Fin.val (W.hA_inj h); simp [kFin] at this; omega,
            fun h => W.hAB kFin i h⟩)
        have hB_pre : f₁ x (W.B kFin) = x (W.B kFin) :=
          hpres₁ x (W.B kFin) (fun i hi => ⟨fun h => (W.hAB i kFin) h.symm,
            fun h => by have := congrArg Fin.val (W.hB_inj h); simp [kFin] at this; omega⟩)
        simp only [f₂, fredkinPerm, Equiv.coe_fn_mk, hctrl x]
        split_ifs
        · simp [hB_pre]
        · exact hA_pre
      · have hjlt : j.val < k := by omega
        have hneA : W.A j ≠ W.A kFin := fun h => hjk (congrArg Fin.val (W.hA_inj h))
        have hneB : W.A j ≠ W.B kFin := W.hAB j kFin
        have h2 : f₂ (f₁ x) (W.A j) = f₁ x (W.A j) := by
          simp only [f₂, fredkinPerm, Equiv.coe_fn_mk]
          split_ifs
          · simp [Equiv.swap_apply_of_ne_of_ne hneA hneB]
          · rfl
        rw [h2, hA₁ x j hjlt]
    · intro x j hj
      rw [Equiv.Perm.mul_apply]
      by_cases hjk : j.val = k
      · have hjeq : j = kFin := Fin.ext hjk
        rw [hjeq]
        have hA_pre : f₁ x (W.A kFin) = x (W.A kFin) :=
          hpres₁ x (W.A kFin) (fun i hi => ⟨fun h => by have := congrArg Fin.val (W.hA_inj h); simp [kFin] at this; omega,
            fun h => W.hAB kFin i h⟩)
        have hB_pre : f₁ x (W.B kFin) = x (W.B kFin) :=
          hpres₁ x (W.B kFin) (fun i hi => ⟨fun h => (W.hAB i kFin) h.symm,
            fun h => by have := congrArg Fin.val (W.hB_inj h); simp [kFin] at this; omega⟩)
        simp only [f₂, fredkinPerm, Equiv.coe_fn_mk, hctrl x]
        split_ifs
        · simp [hA_pre]
        · exact hB_pre
      · have hjlt : j.val < k := by omega
        have hneA : W.B j ≠ W.A kFin := fun h => W.hAB kFin j h.symm
        have hneB : W.B j ≠ W.B kFin := fun h => hjk (congrArg Fin.val (W.hB_inj h))
        have h2 : f₂ (f₁ x) (W.B j) = f₁ x (W.B j) := by
          simp only [f₂, fredkinPerm, Equiv.coe_fn_mk]
          split_ifs
          · simp [Equiv.swap_apply_of_ne_of_ne hneA hneB]
          · rfl
        rw [h2, hB₁ x j hjlt]

lemma swapRegCircuit_spec {ι : Type} [DecidableEq ι] {w : ℕ} (W : SwapRegWires ι w) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (swapRegCircuit W) f ∧
      (∀ x z, (∀ j : Fin w, z ≠ W.A j ∧ z ≠ W.B j) → f x z = x z) ∧
      (∀ x (j : Fin w), f x (W.A j) = if x W.ctrl then x (W.B j) else x (W.A j)) ∧
      (∀ x (j : Fin w), f x (W.B j) = if x W.ctrl then x (W.A j) else x (W.B j)) := by
  obtain ⟨f, hf, hpres, hA, hB⟩ := swapRegPrefix_spec W w le_rfl
  exact ⟨f, hf, fun x z hz => hpres x z (fun j _ => hz j),
    fun x j => hA x j j.isLt, fun x j => hB x j j.isLt⟩

def diagPhaseList {ι : Type} (l : List (ι × ℝ)) : PCircuit ι :=
  l.map (fun p => .single p.1 (phaseU p.2))

lemma pCnotCount_diagPhaseList {ι : Type} (l : List (ι × ℝ)) :
    pCnotCount (diagPhaseList l) = 0 := by
  induction l with
  | nil => rfl
  | cons p ps ih => simp [diagPhaseList, PGate.isCnot] at ih ⊢; exact ih

lemma implementsDiag_diagPhaseList {ι : Type} [DecidableEq ι] (l : List (ι × ℝ)) :
    ImplementsDiag (diagPhaseList l)
      (fun x => Complex.exp (Complex.I * (((l.map (fun p => if x p.1 then p.2 else 0)).sum : ℝ) : ℂ))) := by
  induction l with
  | nil =>
    intro ket x
    simp [diagPhaseList]
  | cons p ps ih =>
    intro ket x
    change applyPCircuit ([.single p.1 (phaseU p.2)] ++ diagPhaseList ps) ket x = _
    rw [applyPCircuit_append, ih, implementsDiag_phase]
    dsimp only
    have h1 : (if x p.1 then Complex.exp (Complex.I * (p.2 : ℂ)) else 1) =
        Complex.exp (Complex.I * ((if x p.1 then p.2 else 0 : ℝ) : ℂ)) := by
      cases x p.1 <;> simp
    rw [h1, ← mul_assoc, ← Complex.exp_add]
    congr 2
    simp only [List.map_cons, List.sum_cons, Complex.ofReal_add]
    ring

lemma compSwap_symm {n : ℕ} {α : Type*} [LinearOrder α] (p : CompPair n) (v : Fin n → α) :
    (compSwap p v).symm = compSwap p v := by
  unfold compSwap
  split_ifs
  · exact Equiv.symm_swap _ _
  · rfl

lemma netPerm_append {n : ℕ} {α : Type*} [LinearOrder α]
    (net₁ net₂ : List (CompPair n)) (v : Fin n → α) :
    netPerm (net₁ ++ net₂) v = netPerm net₁ v * netPerm net₂ (applyNet net₁ v) := by
  induction net₁ generalizing v with
  | nil => simp [netPerm]
  | cons p ps ih =>
    simp only [List.cons_append, netPerm, applyNet_cons]
    rw [ih (applyComp p v), mul_assoc]

lemma netPerm_take_succ_symm {n : ℕ} {α : Type*} [LinearOrder α]
    (net : List (CompPair n)) (v : Fin n → α) (t : ℕ) (ht : t < net.length) :
    (netPerm (net.take (t + 1)) v).symm =
      compSwap net[t] (applyNet (net.take t) v) * (netPerm (net.take t) v).symm := by
  rw [List.take_add_one, List.getElem?_eq_getElem ht, Option.toList_some, netPerm_append]
  have hsingle : netPerm [net[t]] (applyNet (net.take t) v) =
      compSwap net[t] (applyNet (net.take t) v) := by
    simp [netPerm]
  rw [hsingle]
  change (netPerm (net.take t) v * compSwap net[t] (applyNet (net.take t) v))⁻¹ = _
  rw [mul_inv_rev]
  change (compSwap net[t] (applyNet (net.take t) v)).symm * (netPerm (net.take t) v).symm = _
  rw [compSwap_symm]

def diagNet (m : ℕ) : List (CompPair (2 ^ (m + 1))) := bitonicSort (m + 1)

inductive DiagWire (m : ℕ) where
  | query (i : Fin (2 ^ m)) (b : Fin m)
  | queryFlag (i : Fin (2 ^ m))
  | markerKey (y : Fin (2 ^ m)) (b : Fin m)
  | markerFlag (y : Fin (2 ^ m))
  | compScratch (step : Fin (diagNet m).length) (b : Fin (m + 1)) (role : Fin 3)
  | pos (slot : Fin (2 ^ (m + 1))) (b : Fin (m + 1))
  deriving DecidableEq

def recWire (m : ℕ) (slot : Fin (2 ^ (m + 1))) (b : Fin (m + 1)) : DiagWire m :=
  if hs : slot.val < 2 ^ m then
    if hb : b.val = 0 then .queryFlag ⟨slot.val, hs⟩
    else .query ⟨slot.val, hs⟩ ⟨b.val - 1, by have := b.isLt; omega⟩
  else
    have hy : slot.val - 2 ^ m < 2 ^ m := by
      have := slot.isLt
      have hpow : 2 ^ (m + 1) = 2 * 2 ^ m := by ring
      omega
    if hb : b.val = 0 then .markerFlag ⟨slot.val - 2 ^ m, hy⟩
    else .markerKey ⟨slot.val - 2 ^ m, hy⟩ ⟨b.val - 1, by have := b.isLt; omega⟩

lemma recWire_inj (m : ℕ) {s₁ s₂ : Fin (2 ^ (m + 1))} {b₁ b₂ : Fin (m + 1)}
    (h : recWire m s₁ b₁ = recWire m s₂ b₂) : s₁ = s₂ ∧ b₁ = b₂ := by
  unfold recWire at h
  by_cases hs1 : s₁.val < 2 ^ m <;> by_cases hb1 : b₁.val = 0 <;>
    by_cases hs2 : s₂.val < 2 ^ m <;> by_cases hb2 : b₂.val = 0 <;>
    simp only [hs1, hb1, hs2, hb2, ↓reduceDIte] at h <;> try contradiction
  · simp only [DiagWire.queryFlag.injEq, Fin.mk.injEq] at h
    exact ⟨Fin.ext h, Fin.ext (by omega)⟩
  · simp only [DiagWire.query.injEq, Fin.mk.injEq] at h
    exact ⟨Fin.ext h.1, Fin.ext (by omega)⟩
  · simp only [DiagWire.markerFlag.injEq, Fin.mk.injEq] at h
    exact ⟨Fin.ext (by omega), Fin.ext (by omega)⟩
  · simp only [DiagWire.markerKey.injEq, Fin.mk.injEq] at h
    exact ⟨Fin.ext (by omega), Fin.ext (by omega)⟩

lemma recWire_ne_compScratch (m : ℕ) (slot : Fin (2 ^ (m + 1))) (b : Fin (m + 1))
    (step : Fin (diagNet m).length) (b' : Fin (m + 1)) (r : Fin 3) :
    recWire m slot b ≠ .compScratch step b' r := by
  unfold recWire
  split_ifs <;> simp

lemma recWire_ne_pos (m : ℕ) (slot : Fin (2 ^ (m + 1))) (b : Fin (m + 1))
    (slot' : Fin (2 ^ (m + 1))) (b' : Fin (m + 1)) :
    recWire m slot b ≠ .pos slot' b' := by
  unfold recWire
  split_ifs <;> simp

def recVal (m : ℕ) (x : DiagWire m → Bool) (slot : Fin (2 ^ (m + 1))) : ℕ :=
  bitsToNat (fun b : Fin (m + 1) => x (recWire m slot b))

def posVal (m : ℕ) (x : DiagWire m → Bool) (slot : Fin (2 ^ (m + 1))) : ℕ :=
  bitsToNat (fun b : Fin (m + 1) => x (.pos slot b))

def isNonQueryWire {m : ℕ} : DiagWire m → Prop
  | .query _ _ => False
  | _ => True

def initMarkersFinset (m : ℕ) : Finset (DiagWire m) :=
  (Finset.univ.image (fun y : Fin (2 ^ m) => DiagWire.markerFlag y)) ∪
  ((Finset.univ.filter (fun p : Fin (2 ^ m) × Fin m => p.1.val.testBit p.2.val = true)).image
    (fun p => DiagWire.markerKey p.1 p.2))

def initMarkersCircuit (m : ℕ) : PCircuit (DiagWire m) :=
  flipFinsetCircuit (initMarkersFinset m)

lemma pCnotCount_initMarkersCircuit (m : ℕ) : pCnotCount (initMarkersCircuit m) = 0 :=
  pCnotCount_flipFinsetCircuit _

def casLtWires (m : ℕ) (step : Fin (diagNet m).length) : LtWires (DiagWire m) (m + 1) where
  A := recWire m (diagNet m)[step].val.2
  B := recWire m (diagNet m)[step].val.1
  S := fun b r => .compScratch step b r
  hS_inj := by intro k₁ r₁ k₂ r₂ h; injection h with _ hk hr; exact ⟨hk, hr⟩
  hAS := fun i k r => recWire_ne_compScratch m _ i step k r
  hBS := fun i k r => recWire_ne_compScratch m _ i step k r

def casSwapWires (m : ℕ) (step : Fin (diagNet m).length) : SwapRegWires (DiagWire m) (m + 1) where
  ctrl := .compScratch step ⟨m, Nat.lt_succ_self m⟩ 2
  A := recWire m (diagNet m)[step].val.1
  B := recWire m (diagNet m)[step].val.2
  hA_inj := fun _ _ h => (recWire_inj m h).2
  hB_inj := fun _ _ h => (recWire_inj m h).2
  hAB := fun i j h => (diagNet m)[step].prop (recWire_inj m h).1
  hcA := fun i h => (recWire_ne_compScratch m _ i step _ 2) h.symm
  hcB := fun i h => (recWire_ne_compScratch m _ i step _ 2) h.symm

def casStepCircuit (m : ℕ) (step : Fin (diagNet m).length) : PCircuit (DiagWire m) :=
  ltCircuit (casLtWires m step) ++ swapRegCircuit (casSwapWires m step)

lemma pCnotCount_casStepCircuit_le (m : ℕ) (step : Fin (diagNet m).length) :
    pCnotCount (casStepCircuit m step) ≤ 19 * (m + 1) := by
  simp only [casStepCircuit, pCnotCount_append, pCnotCount_swapRegCircuit]
  have hlt := pCnotCount_ltCircuit_le (casLtWires m step)
  omega

def sortPrefixCircuit (m : ℕ) : (t : ℕ) → t ≤ (diagNet m).length → PCircuit (DiagWire m)
  | 0, _ => []
  | t + 1, ht => sortPrefixCircuit m t (Nat.le_of_succ_le ht) ++ casStepCircuit m ⟨t, ht⟩

def sortRecsCircuit (m : ℕ) : PCircuit (DiagWire m) :=
  sortPrefixCircuit m (diagNet m).length le_rfl

lemma pCnotCount_sortPrefixCircuit_le (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    pCnotCount (sortPrefixCircuit m t ht) ≤ 19 * t * (m + 1) := by
  induction t with
  | zero => simp [sortPrefixCircuit]
  | succ t ih =>
    simp only [sortPrefixCircuit, pCnotCount_append]
    have h1 := ih (Nat.le_of_succ_le ht)
    have h2 := pCnotCount_casStepCircuit_le m ⟨t, ht⟩
    have hmul : 19 * (t + 1) * (m + 1) = 19 * t * (m + 1) + 19 * (m + 1) := by ring
    omega

def initPosFinset (m : ℕ) : Finset (DiagWire m) :=
  (Finset.univ.filter (fun p : Fin (2 ^ (m + 1)) × Fin (m + 1) =>
    p.1.val.testBit p.2.val = true)).image (fun p => DiagWire.pos p.1 p.2)

def initPosCircuit (m : ℕ) : PCircuit (DiagWire m) :=
  flipFinsetCircuit (initPosFinset m)

lemma pCnotCount_initPosCircuit (m : ℕ) : pCnotCount (initPosCircuit m) = 0 :=
  pCnotCount_flipFinsetCircuit _

def posSwapWires (m : ℕ) (step : Fin (diagNet m).length) : SwapRegWires (DiagWire m) (m + 1) where
  ctrl := .compScratch step ⟨m, Nat.lt_succ_self m⟩ 2
  A := fun b => .pos (diagNet m)[step].val.1 b
  B := fun b => .pos (diagNet m)[step].val.2 b
  hA_inj := fun _ _ h => by injection h
  hB_inj := fun _ _ h => by injection h
  hAB := fun _ _ h => by injection h with hs _; exact (diagNet m)[step].prop hs
  hcA := fun _ h => by injection h
  hcB := fun _ h => by injection h

def unsortPrefixCircuit (m : ℕ) : (t : ℕ) → t ≤ (diagNet m).length → PCircuit (DiagWire m)
  | 0, _ => []
  | t + 1, ht =>
    swapRegCircuit (posSwapWires m ⟨t, ht⟩) ++ unsortPrefixCircuit m t (Nat.le_of_succ_le ht)

def unsortPosCircuit (m : ℕ) : PCircuit (DiagWire m) :=
  unsortPrefixCircuit m (diagNet m).length le_rfl

lemma pCnotCount_unsortPrefixCircuit (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    pCnotCount (unsortPrefixCircuit m t ht) = 8 * t * (m + 1) := by
  induction t with
  | zero => simp [unsortPrefixCircuit]
  | succ t ih =>
    simp only [unsortPrefixCircuit, pCnotCount_append, pCnotCount_swapRegCircuit]
    rw [ih (Nat.le_of_succ_le ht)]
    ring

def sortAndPosCircuit (m : ℕ) : PCircuit (DiagWire m) :=
  initMarkersCircuit m ++ sortRecsCircuit m ++ initPosCircuit m ++ unsortPosCircuit m

lemma pCnotCount_sortAndPosCircuit_le (m : ℕ) :
    pCnotCount (sortAndPosCircuit m) ≤ 54 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [sortAndPosCircuit, pCnotCount_append, pCnotCount_initMarkersCircuit,
    pCnotCount_initPosCircuit, zero_add, add_zero, sortRecsCircuit, unsortPosCircuit]
  have h1 := pCnotCount_sortPrefixCircuit_le m (diagNet m).length le_rfl
  have h2 := pCnotCount_unsortPrefixCircuit m (diagNet m).length le_rfl
  have hL : (diagNet m).length ≤ (m + 1) ^ 2 * 2 ^ (m + 1) := length_bitonicSort_le (m + 1)
  have hpow : 2 ^ (m + 1) = 2 * 2 ^ m := by ring
  have h3 : (19 * (diagNet m).length * (m + 1) + 8 * (diagNet m).length * (m + 1)) =
      27 * (diagNet m).length * (m + 1) := by ring
  have h4 : 27 * (diagNet m).length * (m + 1) ≤ 27 * ((m + 1) ^ 2 * (2 * 2 ^ m)) * (m + 1) := by
    have : (diagNet m).length ≤ (m + 1) ^ 2 * (2 * 2 ^ m) := hpow ▸ hL
    exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ this)
  have h5 : 27 * ((m + 1) ^ 2 * (2 * 2 ^ m)) * (m + 1) = 54 * 2 ^ m * (m + 1) ^ 3 := by ring
  omega

lemma sortPrefixCircuit_spec (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    ∃ f : Equiv.Perm (DiagWire m → Bool),
      ImplementsPerm (sortPrefixCircuit m t ht) f ∧
      (∀ x slot b, f x (.pos slot b) = x (.pos slot b)) ∧
      (∀ x (s : Fin (diagNet m).length) b r, t ≤ s.val →
        f x (.compScratch s b r) = x (.compScratch s b r)) ∧
      (∀ x, (∀ (s : Fin (diagNet m).length) b r, s.val < t → x (.compScratch s b r) = false) →
        (∀ slot, recVal m (f x) slot = applyNet ((diagNet m).take t) (recVal m x) slot) ∧
        (∀ (s : Fin (diagNet m).length) (hs : s.val < t),
          f x (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
            decide (applyNet ((diagNet m).take s.val) (recVal m x) (diagNet m)[s].val.2 <
                    applyNet ((diagNet m).take s.val) (recVal m x) (diagNet m)[s].val.1))) := by
  induction t with
  | zero =>
    refine ⟨1, ImplementsPerm.nil, ?_, ?_, ?_⟩
    · intro x slot b; rfl
    · intro x s b r _; rfl
    · intro x _
      exact ⟨fun slot => rfl, fun s hs => absurd hs (Nat.not_lt_zero _)⟩
  | succ t ih =>
    have ht' : t ≤ (diagNet m).length := Nat.le_of_succ_le ht
    obtain ⟨f₁, hf₁, hpos₁, hsc₁, hspec₁⟩ := ih ht'
    let step : Fin (diagNet m).length := ⟨t, ht⟩
    obtain ⟨flt, hflt, hlt_pres, hlt_val⟩ := ltCircuit_spec (Nat.succ_pos m) (casLtWires m step)
    obtain ⟨fsw, hfsw, hsw_pres, hsw_A, hsw_B⟩ := swapRegCircuit_spec (casSwapWires m step)
    have hstep_perm : ImplementsPerm (casStepCircuit m step) (fsw * flt) := hflt.append hfsw
    refine ⟨(fsw * flt) * f₁, hf₁.append hstep_perm, ?_, ?_, ?_⟩
    · intro x slot b
      rw [Equiv.Perm.mul_apply, Equiv.Perm.mul_apply]
      rw [hsw_pres _ (.pos slot b) (fun j => ⟨(recWire_ne_pos m _ j slot b).symm, (recWire_ne_pos m _ j slot b).symm⟩)]
      rw [hlt_pres _ (.pos slot b) (fun j r h => by injection h)]
      exact hpos₁ x slot b
    · intro x s b r hs
      rw [Equiv.Perm.mul_apply, Equiv.Perm.mul_apply]
      rw [hsw_pres _ (.compScratch s b r)
        (fun j => ⟨(recWire_ne_compScratch m _ j s b r).symm, (recWire_ne_compScratch m _ j s b r).symm⟩)]
      have hne : s ≠ step := fun h => by
        have := congrArg Fin.val h; simp [step] at this; omega
      rw [hlt_pres _ (.compScratch s b r) (fun j r' h => by injection h with hst _ _; exact hne hst)]
      exact hsc₁ x s b r (by omega)
    · intro x hx
      obtain ⟨hrec₁, hbit₁⟩ := hspec₁ x (fun s b r hs => hx s b r (Nat.lt_succ_of_lt hs))
      set y₁ := f₁ x
      set y₂ := flt y₁
      set y₃ := fsw y₂
      have hfresh_step : ∀ j r, y₁ (.compScratch step j r) = false := by
        intro j r
        rw [show y₁ (.compScratch step j r) = x (.compScratch step j r) from hsc₁ x step j r le_rfl]
        exact hx step j r (Nat.lt_succ_self t)
      have hlt_rec : ∀ slot b, y₂ (recWire m slot b) = y₁ (recWire m slot b) := fun slot b =>
        hlt_pres y₁ (recWire m slot b) (fun j r => recWire_ne_compScratch m slot b step j r)
      have hswap_bit : y₂ (.compScratch step ⟨m, Nat.lt_succ_self m⟩ 2) =
          decide (recVal m y₁ (diagNet m)[step].val.2 < recVal m y₁ (diagNet m)[step].val.1) :=
        hlt_val y₁ hfresh_step
      have hy1_rec : recVal m y₁ = applyNet ((diagNet m).take t) (recVal m x) := funext hrec₁
      constructor
      · intro slot
        rw [List.take_add_one, List.getElem?_eq_getElem ht, Option.toList_some,
            applyNet_append, applyNet_cons, applyNet_nil, ← hy1_rec]
        change recVal m y₃ slot = applyComp (diagNet m)[step] (recVal m y₁) slot
        unfold applyComp
        by_cases hcond : recVal m y₁ (diagNet m)[step].val.2 < recVal m y₁ (diagNet m)[step].val.1
        · simp only [hcond, ↓reduceIte, Function.comp_apply]
          have hctrl_t : y₂ (casSwapWires m step).ctrl = true := by
            change y₂ (.compScratch step ⟨m, Nat.lt_succ_self m⟩ 2) = true
            rw [hswap_bit, decide_eq_true_eq]
            exact hcond
          by_cases hs1 : slot = (diagNet m)[step].val.1
          · subst hs1
            simp only [Equiv.swap_apply_left, recVal]
            congr 1; funext b
            rw [show y₃ (recWire m _ b) = fsw y₂ ((casSwapWires m step).A b) from rfl,
                hsw_A y₂ b, hctrl_t]
            exact hlt_rec _ b
          · by_cases hs2 : slot = (diagNet m)[step].val.2
            · subst hs2
              simp only [Equiv.swap_apply_right, recVal]
              congr 1; funext b
              rw [show y₃ (recWire m _ b) = fsw y₂ ((casSwapWires m step).B b) from rfl,
                  hsw_B y₂ b, hctrl_t]
              exact hlt_rec _ b
            · rw [Equiv.swap_apply_of_ne_of_ne hs1 hs2]
              unfold recVal; congr 1; funext b
              rw [show y₃ (recWire m slot b) = y₂ (recWire m slot b) from
                hsw_pres y₂ (recWire m slot b) (fun j => ⟨fun h => hs1 (recWire_inj m h).1,
                  fun h => hs2 (recWire_inj m h).1⟩)]
              exact hlt_rec slot b
        · simp only [hcond, ↓reduceIte]
          have hctrl_f : y₂ (casSwapWires m step).ctrl = false := by
            change y₂ (.compScratch step ⟨m, Nat.lt_succ_self m⟩ 2) = false
            rw [hswap_bit, decide_eq_false_iff_not]
            exact hcond
          unfold recVal; congr 1; funext b
          by_cases hs1 : slot = (diagNet m)[step].val.1
          · subst hs1
            rw [show y₃ (recWire m _ b) = fsw y₂ ((casSwapWires m step).A b) from rfl,
                hsw_A y₂ b, hctrl_f]
            exact hlt_rec _ b
          · by_cases hs2 : slot = (diagNet m)[step].val.2
            · subst hs2
              rw [show y₃ (recWire m _ b) = fsw y₂ ((casSwapWires m step).B b) from rfl,
                  hsw_B y₂ b, hctrl_f]
              exact hlt_rec _ b
            · rw [show y₃ (recWire m slot b) = y₂ (recWire m slot b) from
                hsw_pres y₂ (recWire m slot b) (fun j => ⟨fun h => hs1 (recWire_inj m h).1,
                  fun h => hs2 (recWire_inj m h).1⟩)]
              exact hlt_rec slot b
      · intro s hs
        change y₃ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) = _
        have hsw_sc : y₃ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
            y₂ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) :=
          hsw_pres y₂ _ (fun j => ⟨(recWire_ne_compScratch m _ j s _ 2).symm,
            (recWire_ne_compScratch m _ j s _ 2).symm⟩)
        rw [hsw_sc]
        by_cases hst : s.val = t
        · have hseq : s = step := Fin.ext hst
          subst hseq
          rw [hswap_bit, hy1_rec]
        · have hslt : s.val < t := by omega
          have hne : s ≠ step := fun h => hst (congrArg Fin.val h)
          have hlt_sc : y₂ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
              y₁ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) :=
            hlt_pres y₁ (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2)
              (fun j r h => by injection h with h1 _ _; exact hne h1)
          rw [hlt_sc]
          exact hbit₁ s hslt

lemma unsortPrefixCircuit_spec (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    ∃ f : Equiv.Perm (DiagWire m → Bool),
      ImplementsPerm (unsortPrefixCircuit m t ht) f ∧
      (∀ x (s : Fin (diagNet m).length) b r, f x (.compScratch s b r) = x (.compScratch s b r)) ∧
      (∀ x (v₀ : Fin (2 ^ (m + 1)) → ℕ),
        (∀ (s : Fin (diagNet m).length) (_ : s.val < t),
          x (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
            decide (applyNet ((diagNet m).take s.val) v₀ (diagNet m)[s].val.2 <
                    applyNet ((diagNet m).take s.val) v₀ (diagNet m)[s].val.1)) →
        ∀ slot, posVal m (f x) slot = posVal m x ((netPerm ((diagNet m).take t) v₀).symm slot)) := by
  induction t with
  | zero =>
    refine ⟨1, ImplementsPerm.nil, ?_, ?_⟩
    · intro x s b r; rfl
    · intro x v₀ _ slot; simp [netPerm, Equiv.Perm.one_def]
  | succ t ih =>
    have ht' : t ≤ (diagNet m).length := Nat.le_of_succ_le ht
    obtain ⟨f₂, hf₂, hsc₂, hpos₂⟩ := ih ht'
    let step : Fin (diagNet m).length := ⟨t, ht⟩
    obtain ⟨f₁, hf₁, hpres₁, hA₁, hB₁⟩ := swapRegCircuit_spec (posSwapWires m step)
    refine ⟨f₂ * f₁, hf₁.append hf₂, ?_, ?_⟩
    · intro x s b r
      rw [Equiv.Perm.mul_apply, hsc₂]
      exact hpres₁ x _ (fun j => ⟨fun h => by injection h, fun h => by injection h⟩)
    · intro x v₀ hbits slot
      rw [Equiv.Perm.mul_apply]
      have hbits₁ : ∀ (s : Fin (diagNet m).length) (_ : s.val < t),
          f₁ x (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
            decide (applyNet ((diagNet m).take s.val) v₀ (diagNet m)[s].val.2 <
                    applyNet ((diagNet m).take s.val) v₀ (diagNet m)[s].val.1) := by
        intro s hs
        rw [hpres₁ x _ (fun j => ⟨fun h => by injection h, fun h => by injection h⟩)]
        exact hbits s (Nat.lt_succ_of_lt hs)
      rw [hpos₂ (f₁ x) v₀ hbits₁ slot]
      rw [netPerm_take_succ_symm (diagNet m) v₀ t ht, Equiv.Perm.mul_apply]
      set u := (netPerm ((diagNet m).take t) v₀).symm slot
      have hctrl : x (posSwapWires m step).ctrl =
          decide (applyNet ((diagNet m).take t) v₀ (diagNet m)[t].val.2 <
                  applyNet ((diagNet m).take t) v₀ (diagNet m)[t].val.1) :=
        hbits step (Nat.lt_succ_self t)
      unfold compSwap posVal
      by_cases hcond : applyNet ((diagNet m).take t) v₀ (diagNet m)[t].val.2 <
          applyNet ((diagNet m).take t) v₀ (diagNet m)[t].val.1
      · have hctrl_t : x (posSwapWires m step).ctrl = true := by
          rw [hctrl, decide_eq_true_eq]; exact hcond
        simp only [hcond, ↓reduceIte]
        congr 1; funext b
        by_cases hu1 : u = (diagNet m)[t].val.1
        · rw [hu1, Equiv.swap_apply_left]
          rw [show f₁ x (.pos (diagNet m)[t].val.1 b) = f₁ x ((posSwapWires m step).A b) from rfl,
              hA₁ x b, hctrl_t]; rfl
        · by_cases hu2 : u = (diagNet m)[t].val.2
          · rw [hu2, Equiv.swap_apply_right]
            rw [show f₁ x (.pos (diagNet m)[t].val.2 b) = f₁ x ((posSwapWires m step).B b) from rfl,
                hB₁ x b, hctrl_t]; rfl
          · rw [Equiv.swap_apply_of_ne_of_ne hu1 hu2]
            exact hpres₁ x (.pos u b) (fun j => ⟨fun h => by injection h with hs _; exact hu1 hs,
              fun h => by injection h with hs _; exact hu2 hs⟩)
      · have hctrl_f : x (posSwapWires m step).ctrl = false := by
          rw [hctrl, decide_eq_false_iff_not]; exact hcond
        simp only [hcond, ↓reduceIte, Equiv.Perm.one_apply]
        congr 1; funext b
        by_cases hu1 : u = (diagNet m)[t].val.1
        · rw [hu1]
          rw [show f₁ x (.pos (diagNet m)[t].val.1 b) = f₁ x ((posSwapWires m step).A b) from rfl,
              hA₁ x b, hctrl_f]; rfl
        · by_cases hu2 : u = (diagNet m)[t].val.2
          · rw [hu2]
            rw [show f₁ x (.pos (diagNet m)[t].val.2 b) = f₁ x ((posSwapWires m step).B b) from rfl,
                hB₁ x b, hctrl_f]; rfl
          · exact hpres₁ x (.pos u b) (fun j => ⟨fun h => by injection h with hs _; exact hu1 hs,
              fun h => by injection h with hs _; exact hu2 hs⟩)

lemma sortAndPosCircuit_spec (m : ℕ) :
    ∃ f : Equiv.Perm (DiagWire m → Bool),
      ImplementsPerm (sortAndPosCircuit m) f ∧
      ∀ (x : DiagWire m → Bool), (∀ w : DiagWire m, isNonQueryWire w → x w = false) →
        ∀ (y : Fin (2 ^ m)),
          posVal m (f x) ⟨2 ^ m + y.val, by
            have := y.isLt
            have : 2 ^ (m + 1) = 2 * 2 ^ m := by ring
            omega⟩ =
            y.val + (Finset.univ.filter (fun i : Fin (2 ^ m) =>
              bitsToNat (fun b : Fin m => x (.query i b)) ≤ y.val)).card := by
  obtain ⟨fm, hfm, hfm_val⟩ := flipFinsetCircuit_spec (initMarkersFinset m)
  obtain ⟨fs, hfs, hfs_pos, _, hfs_spec⟩ := sortPrefixCircuit_spec m (diagNet m).length le_rfl
  obtain ⟨fp, hfp, hfp_val⟩ := flipFinsetCircuit_spec (initPosFinset m)
  obtain ⟨fu, hfu, _, hfu_spec⟩ := unsortPrefixCircuit_spec m (diagNet m).length le_rfl
  refine ⟨fu * (fp * (fs * fm)), ((hfm.append hfs).append hfp).append hfu, ?_⟩
  intro x hx y
  have hpow : 2 ^ (m + 1) = 2 * 2 ^ m := by ring
  set x1 := fm x
  set x2 := fs x1
  set x3 := fp x2
  have hx1_q : ∀ i b, x1 (.query i b) = x (.query i b) := by
    intro i b
    rw [show x1 _ = _ from hfm_val x (.query i b)]
    have hnot : DiagWire.query i b ∉ initMarkersFinset m := by simp [initMarkersFinset]
    simp [hnot]
  have hx1_qf : ∀ i, x1 (.queryFlag i) = false := by
    intro i
    rw [show x1 _ = _ from hfm_val x (.queryFlag i)]
    have hnot : DiagWire.queryFlag i ∉ initMarkersFinset m := by simp [initMarkersFinset]
    simp [hnot, hx (.queryFlag i) trivial]
  have hx1_mf : ∀ z, x1 (.markerFlag z) = true := by
    intro z
    rw [show x1 _ = _ from hfm_val x (.markerFlag z)]
    have hmem : DiagWire.markerFlag z ∈ initMarkersFinset m := by simp [initMarkersFinset]
    simp [hmem, hx (.markerFlag z) trivial]
  have hx1_mk : ∀ z b, x1 (.markerKey z b) = z.val.testBit b.val := by
    intro z b
    rw [show x1 _ = _ from hfm_val x (.markerKey z b)]
    have hmem : DiagWire.markerKey z b ∈ initMarkersFinset m ↔ z.val.testBit b.val = true := by
      simp [initMarkersFinset]
    rw [hx (.markerKey z b) trivial]
    cases htb : z.val.testBit b.val <;> simp [hmem, htb]
  have hx1_sc : ∀ s b r, x1 (.compScratch s b r) = false := by
    intro s b r
    rw [show x1 _ = _ from hfm_val x (.compScratch s b r)]
    have hnot : DiagWire.compScratch s b r ∉ initMarkersFinset m := by simp [initMarkersFinset]
    simp [hnot, hx (.compScratch s b r) trivial]
  have hx1_pos : ∀ slot b, x1 (.pos slot b) = false := by
    intro slot b
    rw [show x1 _ = _ from hfm_val x (.pos slot b)]
    have hnot : DiagWire.pos slot b ∉ initMarkersFinset m := by simp [initMarkersFinset]
    simp [hnot, hx (.pos slot b) trivial]
  have hv0 : ∀ slot : Fin (2 ^ (m + 1)),
      recVal m x1 slot =
        if hs : slot.val < 2 ^ m then
          2 * bitsToNat (fun b : Fin m => x (.query ⟨slot.val, hs⟩ b))
        else
          2 * (slot.val - 2 ^ m) + 1 := by
    intro slot
    unfold recVal
    rw [bitsToNat, bitStringToNat, Fin.sum_univ_succ]
    simp only [Fin.val_zero, pow_zero]
    by_cases hs : slot.val < 2 ^ m
    · rw [dif_pos hs]
      have h0 : x1 (recWire m slot 0) = false := by simp [recWire, hs, hx1_qf]
      have hrest :
          (∑ i : Fin m, if x1 (recWire m slot i.succ) then 2 ^ i.succ.val else 0) =
          2 * bitsToNat (fun b : Fin m => x (.query ⟨slot.val, hs⟩ b)) := by
        rw [bitsToNat, bitStringToNat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hwire : recWire m slot i.succ = .query ⟨slot.val, hs⟩ i := by unfold recWire; simp [hs]
        rw [hwire, hx1_q]
        by_cases hb : x (.query ⟨slot.val, hs⟩ i) = true
        · simp [hb, pow_succ']
        · simp [hb]
      rw [h0, hrest]; simp
    · rw [dif_neg hs]
      have hy_lt : slot.val - 2 ^ m < 2 ^ m := by have := slot.isLt; omega
      have h0 : x1 (recWire m slot 0) = true := by unfold recWire; simp [hs, hx1_mf]
      have hrest :
          (∑ i : Fin m, if x1 (recWire m slot i.succ) then 2 ^ i.succ.val else 0) =
          2 * (slot.val - 2 ^ m) := by
        have hbn := bitsToNat_natToBits (w := m) (slot.val - 2 ^ m) hy_lt
        rw [← hbn, bitsToNat, bitStringToNat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hwire : recWire m slot i.succ = .markerKey ⟨slot.val - 2 ^ m, hy_lt⟩ i := by
          unfold recWire; simp [hs]
        rw [hwire, hx1_mk]
        simp only [natToBits, natToBitString]
        by_cases hb : (slot.val - 2 ^ m).testBit i.val = true
        · simp [hb, pow_succ']
        · simp [hb]
      rw [h0, hrest]; simp; omega
  obtain ⟨_, hbits₂⟩ := hfs_spec x1 (fun s b r _ => hx1_sc s b r)
  have hx2_pos : ∀ slot b, x2 (.pos slot b) = false := fun slot b =>
    (hfs_pos x1 slot b).trans (hx1_pos slot b)
  have hx3_sc : ∀ s b r, x3 (.compScratch s b r) = x2 (.compScratch s b r) := by
    intro s b r
    rw [show x3 _ = _ from hfp_val x2 (.compScratch s b r)]
    have hnot : DiagWire.compScratch s b r ∉ initPosFinset m := by simp [initPosFinset]
    simp [hnot]
  have hx3_posVal : ∀ slot : Fin (2 ^ (m + 1)), posVal m x3 slot = slot.val := by
    intro slot
    unfold posVal
    have heq : (fun b : Fin (m + 1) => x3 (.pos slot b)) = natToBits (w := m + 1) slot.val := by
      funext b
      rw [show x3 _ = _ from hfp_val x2 (.pos slot b), hx2_pos slot b]
      have hmem : DiagWire.pos slot b ∈ initPosFinset m ↔ slot.val.testBit b.val = true := by
        simp [initPosFinset]
      simp only [natToBits, natToBitString]
      cases htb : slot.val.testBit b.val <;> simp [hmem, htb]
    rw [heq]
    exact bitsToNat_natToBits slot.val slot.isLt
  have hx3_bits : ∀ (s : Fin (diagNet m).length) (_ : s.val < (diagNet m).length),
      x3 (.compScratch s ⟨m, Nat.lt_succ_self m⟩ 2) =
        decide (applyNet ((diagNet m).take s.val) (recVal m x1) (diagNet m)[s].val.2 <
                applyNet ((diagNet m).take s.val) (recVal m x1) (diagNet m)[s].val.1) := by
    intro s hs
    rw [hx3_sc]
    exact hbits₂ s hs
  let i₀ : Fin (2 ^ (m + 1)) := ⟨2 ^ m + y.val, by have := y.isLt; omega⟩
  have hpos_final : posVal m ((fu * (fp * (fs * fm))) x) i₀ =
      ((netPerm (diagNet m) (recVal m x1)).symm i₀).val := by
    have h1 := hfu_spec x3 (recVal m x1) hx3_bits i₀
    simp only [List.take_length] at h1
    rw [show (fu * (fp * (fs * fm))) x = fu x3 from rfl, h1, hx3_posVal]
  rw [hpos_final]
  have hmono : Monotone (recVal m x1 ∘ netPerm (diagNet m) (recVal m x1)) := by
    rw [← applyNet_eq_comp_netPerm]
    exact bitonicSort_monotone (m + 1) (recVal m x1)
  have hvi0 : recVal m x1 i₀ = 2 * y.val + 1 := by
    rw [hv0 i₀]
    have hnot : ¬ (i₀.val < 2 ^ m) := by simp [i₀]
    simp [hnot, i₀]
  have huniq : ∀ j : Fin (2 ^ (m + 1)), recVal m x1 j = recVal m x1 i₀ → j = i₀ := by
    intro j hj
    rw [hv0 j, hvi0] at hj
    split_ifs at hj with hs
    · omega
    · exact Fin.ext (by simp [i₀]; omega)
  rw [sorted_unique_pos (recVal m x1) (netPerm (diagNet m) (recVal m x1)) hmono i₀ huniq, hvi0]
  let S_all := Finset.univ.filter (fun j : Fin (2 ^ (m + 1)) => recVal m x1 j < 2 * y.val + 1)
  let S_q := S_all.filter (fun j => j.val < 2 ^ m)
  let S_m := S_all.filter (fun j => ¬ (j.val < 2 ^ m))
  have hdisj : Disjoint S_q S_m := Finset.disjoint_filter.mpr (fun _ _ h1 h2 => h2 h1)
  have hunion : S_all = S_q ∪ S_m := by
    ext j; simp only [S_q, S_m, Finset.mem_union, Finset.mem_filter]; tauto
  have hcard_q : S_q.card =
      (Finset.univ.filter (fun i : Fin (2 ^ m) =>
        bitsToNat (fun b : Fin m => x (.query i b)) ≤ y.val)).card := by
    refine Finset.card_bij (fun j hj => ⟨j.val, (Finset.mem_filter.mp hj).2⟩) ?_ ?_ ?_
    · intro j hj
      obtain ⟨hj_all, hj_lt⟩ := Finset.mem_filter.mp hj
      have hj_val := (Finset.mem_filter.mp hj_all).2
      rw [hv0 j, dif_pos hj_lt] at hj_val
      rw [Finset.mem_filter]
      exact ⟨Finset.mem_univ _, by omega⟩
    · intro j₁ _ j₂ _ h
      exact Fin.ext (by simpa using congrArg Fin.val h)
    · intro i hi
      have hi_le := (Finset.mem_filter.mp hi).2
      refine ⟨⟨i.val, by have := i.isLt; omega⟩, ?_, Fin.ext rfl⟩
      rw [Finset.mem_filter, Finset.mem_filter]
      refine ⟨⟨Finset.mem_univ _, ?_⟩, i.isLt⟩
      rw [hv0 ⟨i.val, by have := i.isLt; omega⟩]
      have hlt_i : (⟨i.val, by have := i.isLt; omega⟩ : Fin (2 ^ (m + 1))).val < 2 ^ m := i.isLt
      simp only [hlt_i, ↓reduceDIte, Fin.eta]
      omega
  have hcard_m : S_m.card = y.val := by
    rw [← Finset.card_range y.val]
    refine Finset.card_bij (fun j _ => j.val - 2 ^ m) ?_ ?_ ?_
    · intro j hj
      obtain ⟨hj_all, hj_ge⟩ := Finset.mem_filter.mp hj
      have hj_val := (Finset.mem_filter.mp hj_all).2
      rw [hv0 j, dif_neg hj_ge] at hj_val
      rw [Finset.mem_range]
      omega
    · intro j₁ hj₁ j₂ hj₂ h
      have h1 := (Finset.mem_filter.mp hj₁).2
      have h2 := (Finset.mem_filter.mp hj₂).2
      exact Fin.ext (by omega)
    · intro z hz
      rw [Finset.mem_range] at hz
      have hz_lt : 2 ^ m + z < 2 ^ (m + 1) := by have := y.isLt; omega
      refine ⟨⟨2 ^ m + z, hz_lt⟩, ?_, by simp⟩
      rw [Finset.mem_filter, Finset.mem_filter]
      refine ⟨⟨Finset.mem_univ _, ?_⟩, by simp⟩
      rw [hv0 ⟨2 ^ m + z, hz_lt⟩]
      have hnot : ¬ ((⟨2 ^ m + z, hz_lt⟩ : Fin (2 ^ (m + 1))).val < 2 ^ m) := by simp
      rw [dif_neg hnot]
      simp only [Nat.add_sub_cancel_left]
      omega
  rw [show (Finset.univ.filter (fun j : Fin (2 ^ (m + 1)) => recVal m x1 j < 2 * y.val + 1)).card =
      S_all.card from rfl, hunion, Finset.card_union_of_disjoint hdisj, hcard_q, hcard_m, Nat.add_comm]

lemma abel_summation (N : ℕ) (hN : 0 < N) (h : Fin N → ℕ) (f : Fin N → ℝ) :
    ((∑ z : Fin N, h z : ℕ) : ℝ) * f ⟨N - 1, by omega⟩ +
      ∑ y : Fin (N - 1),
        ((∑ z : Fin N, if z.val ≤ y.val then h z else 0 : ℕ) : ℝ) *
          (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) =
    ∑ z : Fin N, (h z : ℝ) * f z := by
  have htele : ∀ z : Fin N,
      (∑ y : Fin (N - 1), if z.val ≤ y.val then (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) =
      f z - f ⟨N - 1, by omega⟩ := by
    intro z
    have haux : ∀ (k : ℕ) (hk : k ≤ N - 1), z.val ≤ k →
        (∑ y : Fin (N - 1), if z.val ≤ y.val ∧ y.val < k then
          (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) =
        f z - f ⟨k, by omega⟩ := by
      intro k
      induction k with
      | zero =>
        intro hk hzk
        have hz0 : z = ⟨0, hN⟩ := Fin.ext (by simp; omega)
        simp [hz0]
      | succ k ih =>
        intro hk hzk
        by_cases hzeq : z.val = k + 1
        · have hz_eq : z = ⟨k + 1, by omega⟩ := Fin.ext hzeq
          have hzero : ∀ y : Fin (N - 1), ¬ (z.val ≤ y.val ∧ y.val < k + 1) := by intro y; omega
          have hsum0 : (∑ y : Fin (N - 1), if z.val ≤ y.val ∧ y.val < k + 1 then
              (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) = 0 :=
            Finset.sum_eq_zero fun y _ => if_neg (hzero y)
          rw [hsum0, hz_eq, sub_self]
        · have hzk' : z.val ≤ k := by omega
          have hk' : k ≤ N - 1 := by omega
          have hsplit :
              (∑ y : Fin (N - 1), if z.val ≤ y.val ∧ y.val < k + 1 then
                (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) =
              (∑ y : Fin (N - 1), if z.val ≤ y.val ∧ y.val < k then
                (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) +
              (f ⟨k, by omega⟩ - f ⟨k + 1, by omega⟩) := by
            have hkfin : (⟨k, by omega⟩ : Fin (N - 1)) ∈ Finset.univ := Finset.mem_univ _
            rw [← Finset.add_sum_erase _ _ hkfin, ← Finset.add_sum_erase _ _ hkfin]
            have h1 : (if z.val ≤ (⟨k, by omega⟩ : Fin (N - 1)).val ∧ (⟨k, by omega⟩ : Fin (N - 1)).val < k + 1
                then f ⟨k, by omega⟩ - f ⟨k + 1, by omega⟩ else 0) =
                f ⟨k, by omega⟩ - f ⟨k + 1, by omega⟩ := by simp [hzk']
            have h2 : (if z.val ≤ (⟨k, by omega⟩ : Fin (N - 1)).val ∧ (⟨k, by omega⟩ : Fin (N - 1)).val < k
                then f ⟨k, by omega⟩ - f ⟨k + 1, by omega⟩ else 0) = 0 := by simp
            have hrest :
                ∑ y ∈ Finset.univ.erase (⟨k, by omega⟩ : Fin (N - 1)),
                  (if z.val ≤ y.val ∧ y.val < k + 1 then
                    f ⟨y.val, by have := y.isLt; omega⟩ - f ⟨y.val + 1, by have := y.isLt; omega⟩ else 0) =
                ∑ y ∈ Finset.univ.erase (⟨k, by omega⟩ : Fin (N - 1)),
                  (if z.val ≤ y.val ∧ y.val < k then
                    f ⟨y.val, by have := y.isLt; omega⟩ - f ⟨y.val + 1, by have := y.isLt; omega⟩ else 0) := by
              refine Finset.sum_congr rfl fun y hy => ?_
              have hne : y.val ≠ k := fun heq => (Finset.mem_erase.mp hy).1 (Fin.ext heq)
              have hiff : (z.val ≤ y.val ∧ y.val < k + 1) ↔ (z.val ≤ y.val ∧ y.val < k) := by omega
              exact if_congr hiff rfl rfl
            rw [h1, h2, hrest]; ring
          rw [hsplit, ih hk' hzk']
          ring
    have hfin := haux (N - 1) le_rfl (by have := z.isLt; omega)
    rw [← hfin]
    refine Finset.sum_congr rfl fun y _ => ?_
    have hy : y.val < N - 1 := y.isLt
    simp [hy]
  have hswap :
      (∑ y : Fin (N - 1),
        ((∑ z : Fin N, if z.val ≤ y.val then h z else 0 : ℕ) : ℝ) *
          (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩)) =
      ∑ z : Fin N, (h z : ℝ) * (f z - f ⟨N - 1, by omega⟩) := by
    calc
      ∑ y : Fin (N - 1),
          ((∑ z : Fin N, if z.val ≤ y.val then h z else 0 : ℕ) : ℝ) *
            (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩)
        = ∑ y : Fin (N - 1), ∑ z : Fin N,
            (if z.val ≤ y.val then (h z : ℝ) * (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) := by
          refine Finset.sum_congr rfl fun y _ => ?_
          rw [Nat.cast_sum, Finset.sum_mul]
          refine Finset.sum_congr rfl fun z _ => ?_
          split_ifs <;> simp
      _ = ∑ z : Fin N, ∑ y : Fin (N - 1),
            (if z.val ≤ y.val then (h z : ℝ) * (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) :=
          Finset.sum_comm
      _ = ∑ z : Fin N, (h z : ℝ) *
            (∑ y : Fin (N - 1), if z.val ≤ y.val then (f ⟨y.val, by omega⟩ - f ⟨y.val + 1, by omega⟩) else 0) := by
          refine Finset.sum_congr rfl fun z _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun y _ => ?_
          split_ifs <;> simp
      _ = ∑ z : Fin N, (h z : ℝ) * (f z - f ⟨N - 1, by omega⟩) := by
          refine Finset.sum_congr rfl fun z _ => by rw [htele z]
  rw [hswap, Nat.cast_sum, Finset.sum_mul, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun z _ => ?_
  ring

def diagPhaseAngles (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    List (DiagWire m × ℝ) :=
  let N := 2 ^ m
  have hN : 0 < N := Nat.two_pow_pos m
  have hpow : 2 ^ (m + 1) = 2 * N := by ring
  let θ' : Fin N → ℝ := fun y => θ (natToBits y.val)
  (List.finRange (N - 1)).flatMap fun y =>
    let Δ := θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩
    (List.finRange (m + 1)).map fun b =>
      (DiagWire.pos ⟨N + y.val, by have := y.isLt; omega⟩ b, ((2 ^ b.val : ℕ) : ℝ) * Δ)

def diagConstPhase (m : ℕ) (θ : (Fin m → Bool) → ℝ) : ℝ :=
  let N := 2 ^ m
  have hN : 0 < N := Nat.two_pow_pos m
  let θ' : Fin N → ℝ := fun y => θ (natToBits y.val)
  (N : ℝ) * θ' ⟨N - 1, by omega⟩ -
    ∑ y : Fin (N - 1), (y.val : ℝ) * (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩)

def phaseCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) : PCircuit (DiagWire m) :=
  [.single (.queryFlag ⟨0, Nat.two_pow_pos m⟩) (scalarPhaseU (diagConstPhase m θ))] ++
  diagPhaseList (diagPhaseAngles m θ)

lemma pCnotCount_phaseCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    pCnotCount (phaseCircuit m θ) = 0 := by
  simp [phaseCircuit, pCnotCount_diagPhaseList, PGate.isCnot]

lemma sum_map_finRange {n : ℕ} (f : Fin n → ℝ) :
    ((List.finRange n).map f).sum = ∑ i : Fin n, f i := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.finRange_succ, List.map_cons, List.sum_cons, List.map_map, Fin.sum_univ_succ,
        ih (f ∘ Fin.succ)]
    rfl

lemma list_sum_flatMap {α : Type*} (l : List α) (g : α → List ℝ) :
    (l.flatMap g).sum = (l.map (fun a => (g a).sum)).sum := by
  induction l with
  | nil => simp
  | cons a as ih => simp [List.flatMap_cons, List.sum_append, ih]

lemma implementsDiag_phaseCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    let N := 2 ^ m
    have hN : 0 < N := Nat.two_pow_pos m
    have hpow : 2 ^ (m + 1) = 2 * N := by ring
    let θ' : Fin N → ℝ := fun y => θ (natToBits y.val)
    ImplementsDiag (phaseCircuit m θ)
      (fun z => Complex.exp (Complex.I * ((diagConstPhase m θ +
        ∑ y : Fin (N - 1),
          (posVal m z ⟨N + y.val, by have := y.isLt; omega⟩ : ℝ) *
            (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩) : ℝ) : ℂ))) := by
  intro N hN hpow θ' ket z
  rw [phaseCircuit, applyPCircuit_append, implementsDiag_diagPhaseList, implementsDiag_scalarPhase]
  rw [← mul_assoc, ← Complex.exp_add]
  congr 2
  have hsum :
      ((diagPhaseAngles m θ).map (fun p => if z p.1 then p.2 else 0)).sum =
      ∑ y : Fin (N - 1),
        (posVal m z ⟨N + y.val, by have := y.isLt; omega⟩ : ℝ) *
          (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩) := by
    unfold diagPhaseAngles
    rw [List.map_flatMap, list_sum_flatMap, sum_map_finRange]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [List.map_map]
    change ((List.finRange (m + 1)).map (fun b =>
      if z (.pos ⟨N + y.val, by have := y.isLt; omega⟩ b) then
        ((2 ^ b.val : ℕ) : ℝ) * (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩)
      else 0)).sum = _
    rw [sum_map_finRange]
    unfold posVal bitsToNat bitStringToNat
    rw [Nat.cast_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun b _ => ?_
    split_ifs <;> simp
  rw [hsum, Complex.ofReal_add]
  ring

def batchedDiagCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) : PCircuit (DiagWire m) :=
  sortAndPosCircuit m ++ phaseCircuit m θ ++ adjointPCircuit (sortAndPosCircuit m)

lemma pCnotCount_batchedDiagCircuit_le (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    pCnotCount (batchedDiagCircuit m θ) ≤ 108 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [batchedDiagCircuit, pCnotCount_append, pCnotCount_phaseCircuit,
    pCnotCount_adjointPCircuit, add_zero]
  have h := pCnotCount_sortAndPosCircuit_le m
  have h2 : 54 * 2 ^ m * (m + 1) ^ 3 + 54 * 2 ^ m * (m + 1) ^ 3 = 108 * 2 ^ m * (m + 1) ^ 3 := by ring
  omega

theorem batchedDiagCircuit_spec (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    ∃ φ : (DiagWire m → Bool) → ℂ,
      ImplementsDiag (batchedDiagCircuit m θ) φ ∧
      ∀ x : DiagWire m → Bool, (∀ w : DiagWire m, isNonQueryWire w → x w = false) →
        φ x = ∏ i : Fin (2 ^ m), Complex.exp (Complex.I * (θ (fun b => x (.query i b)) : ℂ)) := by
  obtain ⟨f, hf, hpos⟩ := sortAndPosCircuit_spec m
  have hph := implementsDiag_phaseCircuit m θ
  have hconj := ImplementsDiag.conjugate hf hph
  refine ⟨_, hconj, ?_⟩
  intro x hx
  set N := 2 ^ m
  have hN : 0 < N := Nat.two_pow_pos m
  have hpow : 2 ^ (m + 1) = 2 * N := by ring
  let θ' : Fin N → ℝ := fun y => θ (natToBits y.val)
  let qVal : Fin N → Fin N := fun i => ⟨bitsToNat (fun b : Fin m => x (.query i b)), bitsToNat_lt _⟩
  let h : Fin N → ℕ := fun z => (Finset.univ.filter (fun i : Fin N => qVal i = z)).card
  have hsum_h : ∑ z : Fin N, h z = N := by
    have hpart := Finset.card_eq_sum_card_fiberwise (f := qVal) (s := Finset.univ) (t := Finset.univ)
      (fun a _ => Finset.mem_univ _)
    simpa [h] using hpart.symm
  have hle_sum : ∀ y : Fin N,
      (Finset.univ.filter (fun i : Fin N => bitsToNat (fun b : Fin m => x (.query i b)) ≤ y.val)).card =
      ∑ z : Fin N, if z.val ≤ y.val then h z else 0 := by
    intro y
    have hpart := Finset.card_eq_sum_card_fiberwise (f := qVal)
      (s := Finset.univ.filter (fun i : Fin N => (qVal i).val ≤ y.val))
      (t := Finset.univ.filter (fun z : Fin N => z.val ≤ y.val))
      (fun a ha => by
        simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at ha ⊢
        exact ha)
    rw [Finset.sum_filter] at hpart
    rw [show (Finset.univ.filter (fun i : Fin N => bitsToNat (fun b : Fin m => x (.query i b)) ≤ y.val)) =
      Finset.univ.filter (fun i : Fin N => (qVal i).val ≤ y.val) from rfl, hpart]
    refine Finset.sum_congr rfl fun z _ => ?_
    split_ifs with hz
    · congr 1; ext i
      simp only [Finset.mem_filter, Finset.mem_univ, true_and]
      constructor
      · intro h1; exact h1.2
      · intro h1; exact ⟨by rw [h1]; exact hz, h1⟩
    · rfl
  have htheta_sum : ∑ z : Fin N, (h z : ℝ) * θ' z = ∑ i : Fin N, θ (fun b => x (.query i b)) := by
    have hfib := Finset.sum_fiberwise_of_maps_to (s := Finset.univ) (t := Finset.univ)
      (g := qVal) (f := fun i : Fin N => θ' (qVal i)) (fun _ _ => Finset.mem_univ _)
    have h1 : ∀ z : Fin N,
        (∑ i ∈ Finset.univ.filter (fun i : Fin N => qVal i = z), θ' (qVal i)) = (h z : ℝ) * θ' z := by
      intro z
      calc
        ∑ i ∈ Finset.univ.filter (fun i : Fin N => qVal i = z), θ' (qVal i)
          = ∑ _ ∈ Finset.univ.filter (fun i : Fin N => qVal i = z), θ' z :=
            Finset.sum_congr rfl fun i hi => by rw [(Finset.mem_filter.mp hi).2]
        _ = (h z : ℝ) * θ' z := by rw [Finset.sum_const, nsmul_eq_mul]
    have h2 : ∀ i : Fin N, θ' (qVal i) = θ (fun b => x (.query i b)) := by
      intro i
      dsimp only [θ', qVal]
      rw [natToBits_bitsToNat]
    calc
      ∑ z : Fin N, (h z : ℝ) * θ' z
        = ∑ z : Fin N, ∑ i ∈ Finset.univ.filter (fun i : Fin N => qVal i = z), θ' (qVal i) :=
          Finset.sum_congr rfl fun z _ => (h1 z).symm
      _ = ∑ i : Fin N, θ' (qVal i) := hfib
      _ = ∑ i : Fin N, θ (fun b => x (.query i b)) := Finset.sum_congr rfl fun i _ => h2 i
  have hexp_eq :
      diagConstPhase m θ +
        ∑ y : Fin (N - 1),
          (posVal m (f x) ⟨N + y.val, by have := y.isLt; omega⟩ : ℝ) *
            (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩) =
      ∑ i : Fin N, θ (fun b => x (.query i b)) := by
    have hpos_rw : ∀ y : Fin (N - 1),
        (posVal m (f x) ⟨N + y.val, by have := y.isLt; omega⟩ : ℝ) =
        (y.val : ℝ) + ((∑ z : Fin N, if z.val ≤ y.val then h z else 0 : ℕ) : ℝ) := by
      intro y
      have hp := hpos x hx ⟨y.val, by omega⟩
      rw [hp, hle_sum ⟨y.val, by omega⟩, Nat.cast_add]
    have hsum_split :
        ∑ y : Fin (N - 1),
          (posVal m (f x) ⟨N + y.val, by have := y.isLt; omega⟩ : ℝ) *
            (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩) =
        (∑ y : Fin (N - 1), (y.val : ℝ) * (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩)) +
        ∑ y : Fin (N - 1),
          ((∑ z : Fin N, if z.val ≤ y.val then h z else 0 : ℕ) : ℝ) *
            (θ' ⟨y.val, by omega⟩ - θ' ⟨y.val + 1, by omega⟩) := by
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [hpos_rw y, add_mul]
    rw [hsum_split]
    have habel := abel_summation N hN h θ'
    rw [hsum_h, htheta_sum] at habel
    unfold diagConstPhase
    linarith
  dsimp only
  rw [hexp_eq, Complex.ofReal_sum, Finset.mul_sum, Complex.exp_sum]

/-! ### Section 5: Padded Batched Diagonals, Euler Decomposition, and Batched Slot Compilation -/

/-- Wires for `r` parallel registers of `m` qubits plus `a` clean ancillas. -/
abbrev Wire (m r a : ℕ) := (Fin r × Fin m) ⊕ Fin a

abbrev AncillaWire (m r : ℕ) :=
  ((Fin (2 ^ m - r) × Fin m) ⊕ Fin (2 ^ m)) ⊕
  ((Fin (2 ^ m) × Fin m) ⊕ Fin (2 ^ m)) ⊕
  ((Fin (diagNet m).length × Fin (m + 1) × Fin 3) ⊕ (Fin (2 ^ (m + 1)) × Fin (m + 1)))

def ancCount (m r : ℕ) : ℕ := Fintype.card (AncillaWire m r)

def ancEquiv (m r : ℕ) : AncillaWire m r ≃ Fin (ancCount m r) :=
  Fintype.equivFin (AncillaWire m r)

def diagEquiv (m r : ℕ) (hr : r ≤ 2 ^ m) : DiagWire m ≃ Wire m r (ancCount m r) where
  toFun
    | .query i b =>
      if hi : i.val < r then .inl (⟨i.val, hi⟩, b)
      else .inr (ancEquiv m r (.inl (.inl (⟨i.val - r, by have := i.isLt; omega⟩, b))))
    | .queryFlag i => .inr (ancEquiv m r (.inl (.inr i)))
    | .markerKey y b => .inr (ancEquiv m r (.inr (.inl (.inl (y, b)))))
    | .markerFlag y => .inr (ancEquiv m r (.inr (.inl (.inr y))))
    | .compScratch s b k => .inr (ancEquiv m r (.inr (.inr (.inl (s, b, k)))))
    | .pos slot b => .inr (ancEquiv m r (.inr (.inr (.inr (slot, b)))))
  invFun
    | .inl (i, b) => .query ⟨i.val, by have := i.isLt; omega⟩ b
    | .inr k =>
      match (ancEquiv m r).symm k with
      | .inl (.inl (i, b)) => .query ⟨r + i.val, by have := i.isLt; omega⟩ b
      | .inl (.inr i) => .queryFlag i
      | .inr (.inl (.inl (y, b))) => .markerKey y b
      | .inr (.inl (.inr y)) => .markerFlag y
      | .inr (.inr (.inl (s, b, r'))) => .compScratch s b r'
      | .inr (.inr (.inr (slot, b))) => .pos slot b
  left_inv w := by
    cases w with
    | query i b =>
      by_cases hi : i.val < r
      · simp [hi]
      · simp only [hi, ↓reduceDIte, Equiv.symm_apply_apply]
        congr 1; exact Fin.ext (by simp; omega)
    | queryFlag i => simp
    | markerKey y b => simp
    | markerFlag y => simp
    | compScratch s b k => simp
    | pos slot b => simp
  right_inv w := by
    cases w with
    | inl p =>
      rcases p with ⟨i, b⟩
      simp [i.isLt]
    | inr k =>
      dsimp only
      have hk : ancEquiv m r ((ancEquiv m r).symm k) = k := (ancEquiv m r).apply_symm_apply k
      generalize (ancEquiv m r).symm k = u at hk ⊢
      rcases u with (⟨i, b⟩ | i) | ((⟨y, b⟩ | y) | (⟨s, b, r'⟩ | ⟨slot, b⟩))
      · have hnot : ¬ (r + i.val < r) := by omega
        simp only [hnot, ↓reduceDIte, Nat.add_sub_cancel_left]
        exact congrArg Sum.inr hk
      · exact congrArg Sum.inr hk
      · exact congrArg Sum.inr hk
      · exact congrArg Sum.inr hk
      · exact congrArg Sum.inr hk
      · exact congrArg Sum.inr hk

/-- Product ket across `r` copies with possibly distinct single-copy states `φ : Fin r → Ket (Fin m)`
and clean zero ancillas. -/
def cleanMixedKet {m r a : ℕ} (φ : Fin r → Ket (Fin m)) : Ket (Wire m r a) :=
  fun x =>
    if ∀ k : Fin a, x (.inr k) = false then
      ∏ i : Fin r, φ i (fun q => x (.inl (i, q)))
    else 0

lemma apply_single_cleanMixedKet {m r a : ℕ} (φ : Fin r → Ket (Fin m))
    (i₀ : Fin r) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    (PGate.single (.inl (i₀, q)) U).apply (cleanMixedKet (a := a) φ) =
      cleanMixedKet (a := a) (Function.update φ i₀ ((PGate.single q U).apply (φ i₀))) := by
  funext x
  simp only [PGate.apply, cleanMixedKet]
  have hanc_upd : ∀ (b : Bool),
      (∀ k : Fin a, Function.update x (.inl (i₀, q)) b (.inr k) = false) ↔
      (∀ k : Fin a, x (.inr k) = false) := by
    intro b
    refine forall_congr' fun k => ?_
    rw [Function.update_of_ne (by simp)]
  by_cases hanc : ∀ k : Fin a, x (.inr k) = false
  · simp only [hanc_upd]
    rw [if_pos hanc]
    have hsum_ite :
        (∑ b : Bool, U.val (x (.inl (i₀, q))) b *
          (if ∀ k : Fin a, x (.inr k) = false then
            ∏ i : Fin r, φ i (fun q' => Function.update x (.inl (i₀, q)) b (.inl (i, q')))
          else 0)) =
        ∑ b : Bool, U.val (x (.inl (i₀, q))) b *
          ∏ i : Fin r, φ i (fun q' => Function.update x (.inl (i₀, q)) b (.inl (i, q'))) := by
      refine Finset.sum_congr rfl fun b _ => by rw [if_pos hanc]
    rw [hsum_ite]
    conv_rhs => rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀)]
    have hrest : ∀ (b : Bool),
        (∏ i : Fin r, φ i (fun q' => Function.update x (.inl (i₀, q)) b (.inl (i, q')))) =
        φ i₀ (Function.update (fun q' => x (.inl (i₀, q'))) q b) *
          ∏ i ∈ Finset.univ.erase i₀, φ i (fun q' => x (.inl (i, q'))) := by
      intro b
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀)]
      congr 1
      · congr 1; funext q'
        by_cases hq : q' = q
        · subst hq; simp
        · simp [Function.update_of_ne hq,
            Function.update_of_ne (show (Sum.inl (i₀, q') : Wire m r a) ≠ Sum.inl (i₀, q) by simp [hq])]
      · refine Finset.prod_congr rfl fun i hi => ?_
        have hne : i ≠ i₀ := (Finset.mem_erase.mp hi).1
        congr 1; funext q'
        exact Function.update_of_ne (by simp [hne]) _ _
    simp only [hrest]
    have hpull :
        (∑ b : Bool, U.val (x (.inl (i₀, q))) b *
          (φ i₀ (Function.update (fun q' => x (.inl (i₀, q'))) q b) *
            ∏ i ∈ Finset.univ.erase i₀, φ i (fun q' => x (.inl (i, q'))))) =
        (∑ b : Bool, U.val (x (.inl (i₀, q))) b *
          φ i₀ (Function.update (fun q' => x (.inl (i₀, q'))) q b)) *
        ∏ i ∈ Finset.univ.erase i₀, φ i (fun q' => x (.inl (i, q'))) := by
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun b _ => by ring
    rw [hpull]
    congr 1
    · simp [Function.update_self, PGate.apply]
    · refine Finset.prod_congr rfl fun i hi => ?_
      rw [Function.update_of_ne (Finset.mem_erase.mp hi).1]
  · simp [hanc, hanc_upd]

def parallelSinglePrefix {m : ℕ} (r a : ℕ) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    (t : ℕ) → t ≤ r → PCircuit (Wire m r a)
  | 0, _ => []
  | t + 1, ht => parallelSinglePrefix r a q U t (Nat.le_of_succ_le ht) ++ [.single (.inl (⟨t, ht⟩, q)) U]

def parallelSingleCircuit {m : ℕ} (r a : ℕ) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    PCircuit (Wire m r a) :=
  parallelSinglePrefix r a q U r le_rfl

lemma pCnotCount_parallelSinglePrefix {m : ℕ} (r a : ℕ) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) (t : ℕ) (ht : t ≤ r) :
    pCnotCount (parallelSinglePrefix r a q U t ht) = 0 := by
  induction t with
  | zero => rfl
  | succ t ih => simp [parallelSinglePrefix, ih (Nat.le_of_succ_le ht), PGate.isCnot]

lemma pCnotCount_parallelSingleCircuit {m : ℕ} (r a : ℕ) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) :
    pCnotCount (parallelSingleCircuit r a q U) = 0 :=
  pCnotCount_parallelSinglePrefix r a q U r le_rfl

lemma apply_parallelSingleCircuit {m r a : ℕ} (φ : Fin r → Ket (Fin m)) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) :
    applyPCircuit (parallelSingleCircuit r a q U) (cleanMixedKet (a := a) φ) =
      cleanMixedKet (a := a) (fun i => (PGate.single q U).apply (φ i)) := by
  have haux : ∀ (t : ℕ) (ht : t ≤ r),
      applyPCircuit (parallelSinglePrefix r a q U t ht) (cleanMixedKet (a := a) φ) =
        cleanMixedKet (m := m) (r := r) (a := a)
          (fun i => if i.val < t then (PGate.single q U).apply (φ i) else φ i) := by
    intro t
    induction t with
    | zero =>
      intro _; simp [parallelSinglePrefix]
    | succ t ih =>
      intro ht
      rw [parallelSinglePrefix, applyPCircuit_append, ih (Nat.le_of_succ_le ht)]
      simp only [applyPCircuit_cons, applyPCircuit_nil]
      rw [apply_single_cleanMixedKet]
      congr 1
      funext i
      by_cases hit : i.val = t
      · have hieq : i = ⟨t, ht⟩ := Fin.ext hit
        rw [hieq]
        simp
      · have hne : i ≠ ⟨t, ht⟩ := fun h => hit (congrArg Fin.val h)
        rw [Function.update_of_ne hne]
        have hiff : i.val < t ↔ i.val < t + 1 := by omega
        simp [hiff]
  have hfin := haux r le_rfl
  rw [parallelSingleCircuit, hfin]
  congr 1
  funext i
  simp [i.isLt]

/-- Padded batched diagonal circuit implementing `D(θ)^{⊗ r}` on `Wire m r (ancCount m r)`
for any `r ≤ 2^m`. -/
def paddedBatchedDiagCircuit (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ) :
    PCircuit (Wire m r (ancCount m r)) :=
  let e := diagEquiv m r hr
  mapPCircuit e e.injective (batchedDiagCircuit m θ) ++
  [.single (e (.queryFlag ⟨0, Nat.two_pow_pos m⟩))
    (scalarPhaseU (-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false))))]

lemma pCnotCount_paddedBatchedDiagCircuit_le (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ) :
    pCnotCount (paddedBatchedDiagCircuit m r hr θ) ≤ 108 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [paddedBatchedDiagCircuit, pCnotCount_append, pCnotCount_mapPCircuit,
    pCnotCount_cons, pCnotCount_nil, PGate.isCnot, Bool.false_eq_true, ↓reduceIte, add_zero]
  exact pCnotCount_batchedDiagCircuit_le m θ

lemma apply_paddedBatchedDiagCircuit (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ)
    (φ : Fin r → Ket (Fin m)) :
    applyPCircuit (paddedBatchedDiagCircuit m r hr θ) (cleanMixedKet (a := ancCount m r) φ) =
      cleanMixedKet (a := ancCount m r)
        (fun i y => Complex.exp (Complex.I * (θ y : ℂ)) * φ i y) := by
  let e := diagEquiv m r hr
  obtain ⟨φ_diag, hdiag, hdiag_val⟩ := batchedDiagCircuit_spec m θ
  funext x
  rw [paddedBatchedDiagCircuit, applyPCircuit_append, implementsDiag_scalarPhase]
  rw [applyPCircuit_map_equiv e, hdiag]
  dsimp only
  have hket_eq : cleanMixedKet (a := ancCount m r) φ ((x ∘ e) ∘ e.symm) =
      cleanMixedKet (a := ancCount m r) φ x := by
    congr 1; funext w; simp
  rw [hket_eq]
  unfold cleanMixedKet
  by_cases hanc : ∀ k : Fin (ancCount m r), x (.inr k) = false
  · rw [if_pos hanc, if_pos hanc]
    have hnonq : ∀ w : DiagWire m, isNonQueryWire w → (x ∘ e) w = false := by
      intro w hw
      cases w with
      | query _ _ => exact False.elim hw
      | queryFlag _ => exact hanc _
      | markerKey _ _ => exact hanc _
      | markerFlag _ => exact hanc _
      | compScratch _ _ _ => exact hanc _
      | pos _ _ => exact hanc _
    rw [hdiag_val (x ∘ e) hnonq]
    let f_term : Fin (2 ^ m) → ℂ := fun i =>
      Complex.exp (Complex.I * (θ (fun b => (x ∘ e) (.query i b)) : ℂ))
    have hsplit_prod :
        (∏ i : Fin (2 ^ m), f_term i) =
        (∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
        Complex.exp (Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ)) := by
      let S_lo := Finset.univ.filter (fun i : Fin (2 ^ m) => i.val < r)
      let S_hi := Finset.univ.filter (fun i : Fin (2 ^ m) => ¬ (i.val < r))
      have hdisj : Disjoint S_lo S_hi := Finset.disjoint_filter.mpr (fun _ _ h1 h2 => h2 h1)
      have hunion : (Finset.univ : Finset (Fin (2 ^ m))) = S_lo ∪ S_hi := by
        ext i; simp only [S_lo, S_hi, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]; tauto
      rw [hunion, Finset.prod_union hdisj]
      congr 1
      · refine Finset.prod_bij (fun i hi => ⟨i.val, (Finset.mem_filter.mp hi).2⟩) ?_ ?_ ?_ ?_
        · intro _ _; exact Finset.mem_univ _
        · intro i₁ _ i₂ _ h; exact Fin.ext (by simpa using congrArg Fin.val h)
        · intro j _
          refine ⟨⟨j.val, by have := j.isLt; omega⟩, ?_, Fin.ext rfl⟩
          simp [S_lo, j.isLt]
        · intro i hi
          have hilt : i.val < r := (Finset.mem_filter.mp hi).2
          simp only [f_term, Function.comp_apply, e, diagEquiv, Equiv.coe_fn_mk, hilt, ↓reduceDIte]
      · have hconst : ∀ i ∈ S_hi, f_term i = Complex.exp (Complex.I * (θ (fun _ => false) : ℂ)) := by
          intro i hi
          have hge : ¬ (i.val < r) := (Finset.mem_filter.mp hi).2
          simp only [f_term]
          congr 4
          funext b
          simp only [Function.comp_apply, e, diagEquiv, Equiv.coe_fn_mk, hge, ↓reduceDIte]
          exact hanc _
        have hcard : S_hi.card = 2 ^ m - r := by
          rw [← Finset.card_range (2 ^ m - r)]
          refine Finset.card_bij (fun i _ => i.val - r) ?_ ?_ ?_
          · intro i hi
            have hge := (Finset.mem_filter.mp hi).2
            rw [Finset.mem_range]; have := i.isLt; omega
          · intro i₁ hi₁ i₂ hi₂ h
            have h1 := (Finset.mem_filter.mp hi₁).2
            have h2 := (Finset.mem_filter.mp hi₂).2
            exact Fin.ext (by omega)
          · intro k hk
            rw [Finset.mem_range] at hk
            refine ⟨⟨r + k, by omega⟩, ?_, by simp⟩
            simp [S_hi]
        rw [Finset.prod_congr rfl hconst, Finset.prod_const, hcard, ← Complex.exp_nat_mul]
        congr 1
        push_cast
        ring
    rw [hsplit_prod]
    have hcancel :
        Complex.exp (Complex.I * ((-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false)) : ℝ) : ℂ)) *
        Complex.exp (Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ)) = 1 := by
      rw [← Complex.exp_add]
      have hzero :
          Complex.I * ((-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false)) : ℝ) : ℂ) +
          Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ) = 0 := by
        push_cast; ring
      rw [hzero, Complex.exp_zero]
    calc
      Complex.exp (Complex.I * ((-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false)) : ℝ) : ℂ)) *
          ((∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
            Complex.exp (Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ)) *
            ∏ i : Fin r, φ i (fun q => x (.inl (i, q))))
        = (Complex.exp (Complex.I * ((-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false)) : ℝ) : ℂ)) *
            Complex.exp (Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ))) *
          ((∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
            ∏ i : Fin r, φ i (fun q => x (.inl (i, q)))) := by ring
      _ = (∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
            ∏ i : Fin r, φ i (fun q => x (.inl (i, q))) := by rw [hcancel, one_mul]
      _ = ∏ i : Fin r, (Complex.exp (Complex.I * (θ (fun q => x (.inl (i, q))) : ℂ)) *
            φ i (fun q => x (.inl (i, q)))) := by rw [← Finset.prod_mul_distrib]
  · simp [hanc]

/-! #### Euler `Z-Y-Z` Decomposition of `U(2)` via `vU` -/

lemma vU_inv_val : (vU⁻¹).val = star vU.val := by
  have h1 : (vU⁻¹).val = (vU⁻¹).val * (vU.val * star vU.val) := by
    rw [Matrix.mem_unitaryGroup_iff.mp vU.prop, mul_one]
  have h2 : (vU⁻¹).val * vU.val = 1 := by
    have h := congrArg Subtype.val (inv_mul_cancel vU)
    simpa using h
  rw [← Matrix.mul_assoc, h2, one_mul] at h1
  exact h1

lemma vU_diag_vU_inv (θ : ℝ) :
    vU.val *
      Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (θ : ℂ) else -(θ : ℂ)))) *
      (vU⁻¹).val =
    Matrix.of (fun i j : Bool =>
      match i, j with
      | false, false => (Real.cos θ : ℂ)
      | false, true  => -(Real.sin θ : ℂ)
      | true,  false => (Real.sin θ : ℂ)
      | true,  true  => (Real.cos θ : ℂ)) := by
  rw [vU_inv_val]
  have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
    norm_cast
    exact Real.sq_sqrt (by norm_num)
  have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
  have hcos : ((Real.cos θ : ℝ) : ℂ) =
      (Complex.exp (Complex.I * (θ : ℂ)) + Complex.exp (-(Complex.I * (θ : ℂ)))) / 2 := by
    rw [Complex.ofReal_cos, Complex.cos]
    congr 1; ring_nf
  have hsin : ((Real.sin θ : ℝ) : ℂ) =
      Complex.I * (Complex.exp (-(Complex.I * (θ : ℂ))) - Complex.exp (Complex.I * (θ : ℂ))) / 2 := by
    rw [Complex.ofReal_sin, Complex.sin]
    rw [div_eq_div_iff (by simp [Complex.I_ne_zero]) (by norm_num)]
    ring_nf
  ext i j
  cases i <;> cases j
  · simp only [Matrix.mul_apply, Matrix.mul_diagonal, Matrix.diagonal_apply, Matrix.of_apply,
      Matrix.star_apply, Fintype.sum_bool, vU, Complex.star_def, map_div₀, map_one,
      Complex.conj_ofReal, Bool.false_eq_true, Bool.true_eq_false, ↓reduceIte, mul_neg, mul_zero,
      zero_mul, add_zero, zero_add]
    rw [hcos]; field_simp [hne]; rw [hs]; ring
  · simp only [Matrix.mul_apply, Matrix.mul_diagonal, Matrix.diagonal_apply, Matrix.of_apply,
      Matrix.star_apply, Fintype.sum_bool, vU, Complex.star_def, map_div₀, map_one, map_neg,
      Complex.conj_I, Complex.conj_ofReal, Bool.false_eq_true, Bool.true_eq_false, ↓reduceIte,
      mul_neg, mul_zero, zero_mul, add_zero, zero_add]
    rw [hsin]; field_simp [hne]; rw [hs]; ring
  · simp only [Matrix.mul_apply, Matrix.mul_diagonal, Matrix.diagonal_apply, Matrix.of_apply,
      Matrix.star_apply, Fintype.sum_bool, vU, Complex.star_def, map_div₀, map_one,
      Complex.conj_ofReal, Bool.false_eq_true, Bool.true_eq_false, ↓reduceIte, mul_neg, mul_zero,
      zero_mul, add_zero, zero_add]
    rw [hsin]; field_simp [hne]; rw [hs]; ring
  · simp only [Matrix.mul_apply, Matrix.mul_diagonal, Matrix.diagonal_apply, Matrix.of_apply,
      Matrix.star_apply, Fintype.sum_bool, vU, Complex.star_def, map_div₀, map_one, map_neg,
      Complex.conj_I, Complex.conj_ofReal, Bool.false_eq_true, Bool.true_eq_false, ↓reduceIte,
      mul_neg, mul_zero, zero_mul, add_zero, zero_add]
    rw [hcos]; field_simp [hne]; rw [hs]; ring_nf; simp [Complex.I_sq]

lemma exp_I_arg_mul_norm (z : ℂ) :
    Complex.exp (Complex.I * (z.arg : ℂ)) * (‖z‖ : ℂ) = z := by
  rw [mul_comm, mul_comm Complex.I]
  exact Complex.norm_mul_exp_arg_mul_I z

lemma mul_star_eq_norm_sq (z : ℂ) : z * star z = ((‖z‖ ^ 2 : ℝ) : ℂ) := by
  rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]

lemma star_mul_eq_norm_sq (z : ℂ) : star z * z = ((‖z‖ ^ 2 : ℝ) : ℂ) := by
  rw [mul_comm, mul_star_eq_norm_sq]

/-- Every `2 × 2` unitary decomposes as `D_L * vU * D_M * vU⁻¹ * D_R` for real diagonal phases. -/
lemma euler_decomp_unitary_2x2 (U : Matrix.unitaryGroup Bool ℂ) :
    ∃ t : ℝ × ℝ × ℝ × ℝ × ℝ,
      U.val =
        Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.1 : ℂ) else (t.1 : ℂ)))) *
        (vU.val *
          Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ)))) *
          (vU⁻¹).val) *
        Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ)))) := by
  set w00 := U.val false false
  set w01 := U.val false true
  set w10 := U.val true false
  set w11 := U.val true true
  have hUU : U.val * star U.val = 1 := Matrix.mem_unitaryGroup_iff.mp U.prop
  have hU'U : star U.val * U.val = 1 := Matrix.mem_unitaryGroup_iff'.mp U.prop
  have hrow0C : w00 * star w00 + w01 * star w01 = 1 := by
    have h := congrFun (congrFun hUU false) false
    simpa [Matrix.mul_apply, Matrix.star_apply, Fintype.sum_bool, add_comm, w00, w01] using h
  have hrow1C : w10 * star w10 + w11 * star w11 = 1 := by
    have h := congrFun (congrFun hUU true) true
    simpa [Matrix.mul_apply, Matrix.star_apply, Fintype.sum_bool, add_comm, w10, w11] using h
  have hcol0C : star w00 * w00 + star w10 * w10 = 1 := by
    have h := congrFun (congrFun hU'U false) false
    simpa [Matrix.mul_apply, Matrix.star_apply, Fintype.sum_bool, add_comm, w00, w10] using h
  have horth : w00 * star w10 + w01 * star w11 = 0 := by
    have h := congrFun (congrFun hUU false) true
    simpa [Matrix.mul_apply, Matrix.star_apply, Fintype.sum_bool, add_comm, w00, w01, w10, w11] using h
  have hrow0 : ‖w00‖ ^ 2 + ‖w01‖ ^ 2 = 1 := by
    have h := hrow0C
    rw [mul_star_eq_norm_sq, mul_star_eq_norm_sq] at h
    exact_mod_cast h
  have hrow1 : ‖w10‖ ^ 2 + ‖w11‖ ^ 2 = 1 := by
    have h := hrow1C
    rw [mul_star_eq_norm_sq, mul_star_eq_norm_sq] at h
    exact_mod_cast h
  have hcol0 : ‖w00‖ ^ 2 + ‖w10‖ ^ 2 = 1 := by
    have h := hcol0C
    rw [star_mul_eq_norm_sq, star_mul_eq_norm_sq] at h
    exact_mod_cast h
  have hn01 : ‖w01‖ = ‖w10‖ := by
    have h0 : 0 ≤ ‖w01‖ := norm_nonneg w01
    have h1 : 0 ≤ ‖w10‖ := norm_nonneg w10
    nlinarith
  have hn11 : ‖w11‖ = ‖w00‖ := by
    have h0 : 0 ≤ ‖w11‖ := norm_nonneg w11
    have h1 : 0 ≤ ‖w00‖ := norm_nonneg w00
    nlinarith
  set r0 := ‖w00‖
  set r1 := ‖w10‖
  have hr0_nn : 0 ≤ r0 := norm_nonneg w00
  have hr1_nn : 0 ≤ r1 := norm_nonneg w10
  have hr0_le : r0 ≤ 1 := by nlinarith
  set θ := Real.arccos r0
  have hcos : Real.cos θ = r0 := Real.cos_arccos (by linarith) hr0_le
  have hsin : Real.sin θ = r1 := by
    rw [Real.sin_arccos, show 1 - r0 ^ 2 = r1 ^ 2 by linarith, Real.sqrt_sq hr1_nn]
  by_cases h0 : r0 = 0
  · refine ⟨(0, w10.arg, θ, 0, (-w01).arg), ?_⟩
    rw [vU_diag_vU_inv, hcos, hsin]
    have hw00 : w00 = 0 := norm_eq_zero.mp h0
    have hw11 : w11 = 0 := norm_eq_zero.mp (hn11.trans h0)
    have hr1_one : r1 = 1 := by nlinarith
    have hnw01 : ‖-w01‖ = 1 := by rw [norm_neg, hn01, hr1_one]
    ext i j
    cases i <;> cases j <;>
      simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
        ↓reduceIte, h0, hr1_one, Complex.ofReal_zero, Complex.ofReal_one, mul_zero, zero_mul,
        Complex.exp_zero, one_mul, mul_one]
    · exact hw00
    · have h := exp_I_arg_mul_norm (-w01)
      rw [hnw01, Complex.ofReal_one, mul_one] at h
      rw [neg_mul, one_mul, h, neg_neg]
    · have h := exp_I_arg_mul_norm w10
      rw [show ‖w10‖ = r1 from rfl, hr1_one, Complex.ofReal_one, mul_one] at h
      exact h.symm
    · exact hw11
  · by_cases h1 : r1 = 0
    · refine ⟨(w00.arg, w11.arg, θ, 0, 0), ?_⟩
      rw [vU_diag_vU_inv, hcos, hsin]
      have hw10 : w10 = 0 := norm_eq_zero.mp h1
      have hw01 : w01 = 0 := norm_eq_zero.mp (hn01.trans h1)
      have hr0_one : r0 = 1 := by nlinarith
      have hnw11 : ‖w11‖ = 1 := hn11.trans hr0_one
      ext i j
      cases i <;> cases j <;>
        simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
          ↓reduceIte, h1, hr0_one, Complex.ofReal_zero, Complex.ofReal_one, mul_zero, zero_mul,
          neg_zero, Complex.exp_zero, one_mul, mul_one]
      · have h := exp_I_arg_mul_norm w00
        rw [show ‖w00‖ = r0 from rfl, hr0_one, Complex.ofReal_one, mul_one] at h
        exact h.symm
      · exact hw01
      · exact hw10
      · have h := exp_I_arg_mul_norm w11
        rw [hnw11, Complex.ofReal_one, mul_one] at h
        exact h.symm
    · refine ⟨(0, w10.arg - w00.arg, θ, w00.arg, (-w01).arg), ?_⟩
      rw [vU_diag_vU_inv, hcos, hsin]
      have hw00_eq : Complex.exp (Complex.I * (w00.arg : ℂ)) * (r0 : ℂ) = w00 :=
        exp_I_arg_mul_norm w00
      have hw10_eq : Complex.exp (Complex.I * (w10.arg : ℂ)) * (r1 : ℂ) = w10 :=
        exp_I_arg_mul_norm w10
      have hw01_eq : Complex.exp (Complex.I * ((-w01).arg : ℂ)) * (r1 : ℂ) = -w01 := by
        have h := exp_I_arg_mul_norm (-w01)
        rw [norm_neg, hn01] at h
        exact h
      ext i j
      cases i <;> cases j
      · simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
          ↓reduceIte, Complex.ofReal_zero, mul_zero, Complex.exp_zero, one_mul]
        rw [mul_comm, hw00_eq]
      · simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
          ↓reduceIte, Complex.ofReal_zero, mul_zero, Complex.exp_zero, one_mul]
        calc
          w01 = -(-w01) := by ring
          _ = -(Complex.exp (Complex.I * ((-w01).arg : ℂ)) * (r1 : ℂ)) := by rw [hw01_eq]
          _ = -(r1 : ℂ) * Complex.exp (Complex.I * ((-w01).arg : ℂ)) := by ring
      · simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
          ↓reduceIte]
        have hexp :
            Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) *
            Complex.exp (Complex.I * (w00.arg : ℂ)) =
            Complex.exp (Complex.I * (w10.arg : ℂ)) := by
          rw [← Complex.exp_add]
          congr 1; push_cast; ring
        calc
          w10 = Complex.exp (Complex.I * (w10.arg : ℂ)) * (r1 : ℂ) := hw10_eq.symm
          _ = Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) * (r1 : ℂ) *
                Complex.exp (Complex.I * (w00.arg : ℂ)) := by
              rw [← hexp]; ring
      · simp only [Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, Bool.false_eq_true,
          ↓reduceIte]
        have hw00_ne : w00 ≠ 0 := fun h => h0 (by simp [r0, h])
        have hr1_ne : (r1 : ℂ) ≠ 0 := by exact_mod_cast h1
        have hfac_ne : w00 * (r1 : ℂ) ^ 2 ≠ 0 := mul_ne_zero hw00_ne (pow_ne_zero 2 hr1_ne)
        apply mul_right_cancel₀ hfac_ne
        have hexp :
            Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) *
            Complex.exp (Complex.I * (w00.arg : ℂ)) =
            Complex.exp (Complex.I * (w10.arg : ℂ)) := by
          rw [← Complex.exp_add]
          congr 1; push_cast; ring
        have hstar10 : w10 * star w10 = (r1 : ℂ) ^ 2 := by
          simpa [r1] using mul_star_eq_norm_sq w10
        have hstar11 : w11 * star w11 = (r0 : ℂ) ^ 2 := by
          have := mul_star_eq_norm_sq w11
          rw [hn11] at this
          simpa [r0] using this
        have horth' : w00 * star w10 = -(w01 * star w11) := eq_neg_of_add_eq_zero_left horth
        calc
          w11 * (w00 * (r1 : ℂ) ^ 2)
            = w11 * (w00 * (w10 * star w10)) := by rw [hstar10]
          _ = w10 * w11 * (w00 * star w10) := by ring
          _ = w10 * w11 * (-(w01 * star w11)) := by rw [horth']
          _ = w10 * (-w01) * (w11 * star w11) := by ring
          _ = w10 * (-w01) * (r0 : ℂ) ^ 2 := by rw [hstar11]
          _ = (Complex.exp (Complex.I * (w10.arg : ℂ)) * (r1 : ℂ)) *
              (Complex.exp (Complex.I * ((-w01).arg : ℂ)) * (r1 : ℂ)) * (r0 : ℂ) ^ 2 := by
              rw [hw10_eq, hw01_eq]
          _ = (Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) *
                Complex.exp (Complex.I * (w00.arg : ℂ)) * (r1 : ℂ)) *
              (Complex.exp (Complex.I * ((-w01).arg : ℂ)) * (r1 : ℂ)) * (r0 : ℂ) ^ 2 := by
              rw [hexp]
          _ = Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) * (r0 : ℂ) *
              Complex.exp (Complex.I * ((-w01).arg : ℂ)) *
              ((Complex.exp (Complex.I * (w00.arg : ℂ)) * (r0 : ℂ)) * (r1 : ℂ) ^ 2) := by ring
          _ = Complex.exp (Complex.I * (((w10.arg - w00.arg : ℝ) : ℂ))) * (r0 : ℂ) *
              Complex.exp (Complex.I * ((-w01).arg : ℂ)) * (w00 * (r1 : ℂ) ^ 2) := by
              rw [hw00_eq]

def eulerAngles (U : Matrix.unitaryGroup Bool ℂ) : ℝ × ℝ × ℝ × ℝ × ℝ :=
  Classical.choose (euler_decomp_unitary_2x2 U)

lemma eulerAngles_spec (U : Matrix.unitaryGroup Bool ℂ) :
    let t := eulerAngles U
    U.val =
      Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.1 : ℂ) else (t.1 : ℂ)))) *
      (vU.val *
        Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ)))) *
        (vU⁻¹).val) *
      Matrix.diagonal (fun b : Bool => Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ)))) :=
  Classical.choose_spec (euler_decomp_unitary_2x2 U)

def slotTheta1 {w : ℕ} (s : Slot w) (x : BitString w) : ℝ :=
  let t := eulerAngles (s.2 (Function.update x s.1 false))
  if x s.1 then t.2.2.2.2 else t.2.2.2.1

def slotTheta2 {w : ℕ} (s : Slot w) (x : BitString w) : ℝ :=
  let t := eulerAngles (s.2 (Function.update x s.1 false))
  if x s.1 then t.2.2.1 else -t.2.2.1

def slotTheta3 {w : ℕ} (s : Slot w) (x : BitString w) : ℝ :=
  let t := eulerAngles (s.2 (Function.update x s.1 false))
  if x s.1 then t.2.1 else t.1

lemma slotMatrix_mulVec {w : ℕ} (s : Slot w) (ψ : Ket (Fin w)) (x : BitString w) :
    (slotMatrix s).mulVec ψ x =
      ∑ b : Bool, (s.2 (Function.update x s.1 false)).val (x s.1) b *
        ψ (Function.update x s.1 b) := by
  classical
  simp only [slotMatrix, Matrix.mulVec, dotProduct]
  let y0 : BitString w := Function.update x s.1 false
  let y1 : BitString w := Function.update x s.1 true
  have hy01 : y0 ≠ y1 := by
    intro h; have := congrFun h s.1; simp [y0, y1] at this
  have hsupp : ∀ y : BitString w, y ∉ ({y0, y1} : Finset (BitString w)) →
      (if ∀ j : Fin w, j ≠ s.1 → x j = y j then
        (s.2 (Function.update y s.1 false)).val (x s.1) (y s.1) else 0) * ψ y = 0 := by
    intro y hy
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hy
    have hnot : ¬ (∀ j : Fin w, j ≠ s.1 → x j = y j) := by
      intro hall
      have heq : y = Function.update x s.1 (y s.1) := by
        funext j
        by_cases hj : j = s.1
        · subst hj; simp
        · rw [Function.update_of_ne hj, hall j hj]
      cases hq : y s.1
      · exact hy.1 (by simpa [y0, hq] using heq)
      · exact hy.2 (by simpa [y1, hq] using heq)
    simp [hnot]
  rw [← Finset.sum_subset (Finset.subset_univ ({y0, y1} : Finset (BitString w)))
        (fun y _ hy => hsupp y hy)]
  rw [Finset.sum_pair hy01, Fintype.sum_bool]
  have h0 : ∀ j : Fin w, j ≠ s.1 → x j = y0 j := fun j hj => by simp [y0, Function.update_of_ne hj]
  have h1 : ∀ j : Fin w, j ≠ s.1 → x j = y1 j := fun j hj => by simp [y1, Function.update_of_ne hj]
  simp only [if_pos h0, if_pos h1, y0, y1, Function.update_self, Function.update_idem]
  ring

lemma slot_singleCopy_euler {w : ℕ} (s : Slot w) (ψ : Ket (Fin w)) :
    (fun x => Complex.exp (Complex.I * (slotTheta3 s x : ℂ)) *
      (PGate.single s.1 vU).apply
        (fun y => Complex.exp (Complex.I * (slotTheta2 s y : ℂ)) *
          (PGate.single s.1 vU⁻¹).apply
            (fun z => Complex.exp (Complex.I * (slotTheta1 s z : ℂ)) * ψ z) y) x) =
    (slotMatrix s).mulVec ψ := by
  funext x
  rw [slotMatrix_mulVec]
  set U := s.2 (Function.update x s.1 false)
  set t := eulerAngles U
  have hspec := eulerAngles_spec U
  have hth3 : Complex.exp (Complex.I * (slotTheta3 s x : ℂ)) =
      Complex.exp (Complex.I * (if x s.1 then (t.2.1 : ℂ) else (t.1 : ℂ))) := by
    simp only [slotTheta3, t, U]
    cases x s.1 <;> simp
  have hth2 : ∀ a : Bool,
      Complex.exp (Complex.I * (slotTheta2 s (Function.update x s.1 a) : ℂ)) =
      Complex.exp (Complex.I * (if a then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ))) := by
    intro a
    simp only [slotTheta2, Function.update_idem, Function.update_self, t, U]
    cases a <;> simp
  have hth1 : ∀ b : Bool,
      Complex.exp (Complex.I * (slotTheta1 s (Function.update x s.1 b) : ℂ)) =
      Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ))) := by
    intro b
    simp only [slotTheta1, Function.update_idem, Function.update_self, t, U]
    cases b <;> simp
  simp only [PGate.apply, Function.update_idem, Function.update_self, hth3, hth2, hth1]
  rw [Finset.mul_sum]
  calc
    ∑ a : Bool, Complex.exp (Complex.I * (if x s.1 then (t.2.1 : ℂ) else (t.1 : ℂ))) *
        (vU.val (x s.1) a * (Complex.exp (Complex.I * (if a then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ))) *
          ∑ b : Bool, (vU⁻¹).val a b *
            (Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ))) *
              ψ (Function.update x s.1 b))))
      = ∑ a : Bool, ∑ b : Bool,
          (Complex.exp (Complex.I * (if x s.1 then (t.2.1 : ℂ) else (t.1 : ℂ))) *
            (vU.val (x s.1) a *
              Complex.exp (Complex.I * (if a then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ))) *
              (vU⁻¹).val a b) *
            Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ)))) *
          ψ (Function.update x s.1 b) := by
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum]
        refine Finset.sum_congr rfl fun b _ => by ring
    _ = ∑ b : Bool, ∑ a : Bool,
          (Complex.exp (Complex.I * (if x s.1 then (t.2.1 : ℂ) else (t.1 : ℂ))) *
            (vU.val (x s.1) a *
              Complex.exp (Complex.I * (if a then (t.2.2.1 : ℂ) else -(t.2.2.1 : ℂ))) *
              (vU⁻¹).val a b) *
            Complex.exp (Complex.I * (if b then (t.2.2.2.2 : ℂ) else (t.2.2.2.1 : ℂ)))) *
          ψ (Function.update x s.1 b) := Finset.sum_comm
    _ = ∑ b : Bool, U.val (x s.1) b * ψ (Function.update x s.1 b) := by
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [← Finset.sum_mul]
        congr 1
        have hmat := congrFun (congrFun hspec (x s.1)) b
        rw [hmat, Matrix.mul_diagonal, Matrix.diagonal_mul, Matrix.mul_apply]
        simp only [Matrix.mul_diagonal, t]
        rw [Finset.mul_sum, Finset.sum_mul]

/-- Batched circuit for a single programmable slot `s : Slot w` across `r ≤ 2^w` copies. -/
def batchedSlotCircuit (w r : ℕ) (hr : r ≤ 2 ^ w) (s : Slot w) :
    PCircuit (Wire w r (ancCount w r)) :=
  paddedBatchedDiagCircuit w r hr (slotTheta1 s) ++
  parallelSingleCircuit r (ancCount w r) s.1 vU⁻¹ ++
  paddedBatchedDiagCircuit w r hr (slotTheta2 s) ++
  parallelSingleCircuit r (ancCount w r) s.1 vU ++
  paddedBatchedDiagCircuit w r hr (slotTheta3 s)

lemma pCnotCount_batchedSlotCircuit_le (w r : ℕ) (hr : r ≤ 2 ^ w) (s : Slot w) :
    pCnotCount (batchedSlotCircuit w r hr s) ≤ 324 * 2 ^ w * (w + 1) ^ 3 := by
  simp only [batchedSlotCircuit, pCnotCount_append, pCnotCount_parallelSingleCircuit, add_zero]
  have h1 := pCnotCount_paddedBatchedDiagCircuit_le w r hr (slotTheta1 s)
  have h2 := pCnotCount_paddedBatchedDiagCircuit_le w r hr (slotTheta2 s)
  have h3 := pCnotCount_paddedBatchedDiagCircuit_le w r hr (slotTheta3 s)
  have heq : 108 * 2 ^ w * (w + 1) ^ 3 + 108 * 2 ^ w * (w + 1) ^ 3 + 108 * 2 ^ w * (w + 1) ^ 3 =
      324 * 2 ^ w * (w + 1) ^ 3 := by ring
  omega

lemma apply_batchedSlotCircuit (w r : ℕ) (hr : r ≤ 2 ^ w) (s : Slot w)
    (φ : Fin r → Ket (Fin w)) :
    applyPCircuit (batchedSlotCircuit w r hr s) (cleanMixedKet (a := ancCount w r) φ) =
      cleanMixedKet (a := ancCount w r) (fun i => (slotMatrix s).mulVec (φ i)) := by
  rw [batchedSlotCircuit, applyPCircuit_append, applyPCircuit_append,
      applyPCircuit_append, applyPCircuit_append,
      apply_paddedBatchedDiagCircuit, apply_parallelSingleCircuit,
      apply_paddedBatchedDiagCircuit, apply_parallelSingleCircuit,
      apply_paddedBatchedDiagCircuit]
  congr 1
  funext i
  exact slot_singleCopy_euler s (φ i)

/-- Batched circuit for a list of programmable slots across `r ≤ 2^w` copies. -/
def batchedSlotListCircuit (w r : ℕ) (hr : r ≤ 2 ^ w) : List (Slot w) →
    PCircuit (Wire w r (ancCount w r))
  | [] => []
  | s :: rest => batchedSlotCircuit w r hr s ++ batchedSlotListCircuit w r hr rest

lemma pCnotCount_batchedSlotListCircuit_le (w r : ℕ) (hr : r ≤ 2 ^ w) (c : List (Slot w)) :
    pCnotCount (batchedSlotListCircuit w r hr c) ≤ 324 * c.length * 2 ^ w * (w + 1) ^ 3 := by
  induction c with
  | nil => simp [batchedSlotListCircuit]
  | cons s rest ih =>
    simp only [batchedSlotListCircuit, pCnotCount_append, List.length_cons]
    have hs := pCnotCount_batchedSlotCircuit_le w r hr s
    have hmul : 324 * (rest.length + 1) * 2 ^ w * (w + 1) ^ 3 =
        324 * 2 ^ w * (w + 1) ^ 3 + 324 * rest.length * 2 ^ w * (w + 1) ^ 3 := by ring
    omega

lemma apply_batchedSlotListCircuit (w r : ℕ) (hr : r ≤ 2 ^ w) (c : List (Slot w))
    (φ : Fin r → Ket (Fin w)) :
    applyPCircuit (batchedSlotListCircuit w r hr c) (cleanMixedKet (a := ancCount w r) φ) =
      cleanMixedKet (a := ancCount w r) (fun i => (slotCircuitMatrix c).mulVec (φ i)) := by
  induction c generalizing φ with
  | nil =>
    simp [batchedSlotListCircuit, slotCircuitMatrix]
  | cons s rest ih =>
    rw [batchedSlotListCircuit, applyPCircuit_append, apply_batchedSlotCircuit, ih]
    congr 1
    funext i
    simp [slotCircuitMatrix, Matrix.mulVec_mulVec]

/-! #### Wire Mapping into `Fin (r * n + (r * a + ancCount (n + a) r))` and `cleanImplements` -/

def batchWireEquiv (n a r : ℕ) :
    Wire (n + a) r (ancCount (n + a) r) ≃ Fin (r * n + (r * a + ancCount (n + a) r)) :=
  (((Equiv.prodCongr (Equiv.refl (Fin r)) finSumFinEquiv.symm).trans
      (Equiv.prodSumDistrib (Fin r) (Fin n) (Fin a))).trans
    (Equiv.sumCongr finProdFinEquiv finProdFinEquiv)).sumCongr (Equiv.refl _) |>.trans
  (Equiv.sumAssoc _ _ _ |>.trans
    ((Equiv.sumCongr (Equiv.refl _) finSumFinEquiv).trans finSumFinEquiv))

@[simp] lemma batchWireEquiv_data (n a r : ℕ) (k : Fin r) (j : Fin n) :
    batchWireEquiv n a r (.inl (k, Fin.castAdd a j)) =
      Fin.castAdd (r * a + ancCount (n + a) r) (finProdFinEquiv (k, j)) := by
  simp [batchWireEquiv, ← finSumFinEquiv_apply_left]

@[simp] lemma batchWireEquiv_slotAnc (n a r : ℕ) (k : Fin r) (j : Fin a) :
    batchWireEquiv n a r (.inl (k, Fin.natAdd n j)) =
      Fin.natAdd (r * n) (Fin.castAdd (ancCount (n + a) r) (finProdFinEquiv (k, j))) := by
  simp [batchWireEquiv, ← finSumFinEquiv_apply_right, ← finSumFinEquiv_apply_left]

@[simp] lemma batchWireEquiv_batchAnc (n a r : ℕ) (m : Fin (ancCount (n + a) r)) :
    batchWireEquiv n a r (.inr m) =
      Fin.natAdd (r * n) (Fin.natAdd (r * a) m) := by
  simp [batchWireEquiv, ← finSumFinEquiv_apply_right]

lemma basisKet_comp_equiv {ι₁ ι₂ : Type} (e : ι₁ ≃ ι₂) (z : ι₂ → Bool) :
    (fun y : ι₁ → Bool => basisKet z (y ∘ e.symm)) = basisKet (z ∘ e) := by
  classical
  funext y
  simp only [basisKet]
  have hiff : (y ∘ e.symm = z) ↔ (y = z ∘ e) := by
    constructor
    · intro h; funext w; rw [← h]; simp
    · intro h; funext w; rw [h]; simp
  simp [hiff]

lemma cleanImplements_parallelPower_of_cleanImplementsSlot
    {n a : ℕ} {V : QubitMatrix n} {c : List (Slot (n + a))}
    (hc : cleanImplementsSlot c V) (r : ℕ) (hr : r ≤ 2 ^ (n + a)) :
    let e := batchWireEquiv n a r
    let G : List (Gate (r * n + (r * a + ancCount (n + a) r))) :=
      toCircuit (mapPCircuit e e.injective (batchedSlotListCircuit (n + a) r hr c))
    cleanImplements G (parallelPower V r) ∧
      cnotCount G ≤ 324 * c.length * 2 ^ (n + a) * (n + a + 1) ^ 3 := by
  classical
  intro e G
  refine ⟨?_, ?_⟩
  · refine ⟨1, by simp, fun input output => ?_⟩
    rw [one_mul]
    rw [show G = toCircuit (mapPCircuit e e.injective (batchedSlotListCircuit (n + a) r hr c)) from rfl]
    rw [circuitMatrix_toCircuit_apply, applyPCircuit_map_equiv e, basisKet_comp_equiv e]
    let inpK : Fin r → BitString n := fun k j => input (finProdFinEquiv (k, j))
    have hinit :
        basisKet (Fin.addCases input (fun _ : Fin (r * a + ancCount (n + a) r) => false) ∘ e) =
        cleanMixedKet (a := ancCount (n + a) r)
          (fun k => basisKet (bitJoin (inpK k) (fun _ : Fin a => false))) := by
      funext y
      simp only [basisKet, cleanMixedKet]
      by_cases hEq : y = Fin.addCases input (fun _ : Fin (r * a + ancCount (n + a) r) => false) ∘ e
      · rw [if_pos hEq]
        have hanc : ∀ m : Fin (ancCount (n + a) r), y (.inr m) = false := by
          intro m; rw [hEq]; simp [e]
        rw [if_pos hanc]
        symm
        refine Finset.prod_eq_one fun k _ => ?_
        have hk : (fun q => y (.inl (k, q))) = bitJoin (inpK k) (fun _ : Fin a => false) := by
          funext q
          refine Fin.addCases (fun j => ?_) (fun j => ?_) q
          · rw [hEq]; simp [e, bitJoin, inpK]
          · rw [hEq]; simp [e, bitJoin]
        rw [if_pos hk]
      · rw [if_neg hEq]
        by_cases hanc : ∀ m : Fin (ancCount (n + a) r), y (.inr m) = false
        · rw [if_pos hanc]
          have hex : ∃ k : Fin r, (fun q => y (.inl (k, q))) ≠ bitJoin (inpK k) (fun _ : Fin a => false) := by
            by_contra hall
            push Not at hall
            apply hEq
            funext w
            cases w with
            | inr m => simp [e, hanc m]
            | inl p =>
              rcases p with ⟨k, q⟩
              have hkq := congrFun (hall k) q
              refine Fin.addCases (fun j => ?_) (fun j => ?_) q
              · simpa [e, bitJoin, inpK] using congrFun (hall k) (Fin.castAdd a j)
              · simpa [e, bitJoin] using congrFun (hall k) (Fin.natAdd n j)
          obtain ⟨k₀, hk₀⟩ := hex
          symm
          exact Finset.prod_eq_zero (Finset.mem_univ k₀) (if_neg hk₀)
        · rw [if_neg hanc]
    rw [hinit, apply_batchedSlotListCircuit]
    unfold cleanMixedKet
    have hmul_basis : ∀ (k : Fin r) (y : BitString (n + a)),
        (slotCircuitMatrix c).mulVec (basisKet (bitJoin (inpK k) (fun _ : Fin a => false))) y =
          if ∀ j : Fin a, y (Fin.natAdd n j) = false then
            V (fun j => y (Fin.castAdd a j)) (inpK k)
          else 0 := by
      intro k y
      have h1 : (slotCircuitMatrix c).mulVec (basisKet (bitJoin (inpK k) (fun _ : Fin a => false))) y =
          slotCircuitMatrix c y (bitJoin (inpK k) (fun _ : Fin a => false)) := by
        simp only [Matrix.mulVec, dotProduct, basisKet]
        rw [Finset.sum_eq_single (bitJoin (inpK k) (fun _ : Fin a => false))]
        · simp
        · intro z _ hz; simp [hz]
        · intro hm; exact absurd (Finset.mem_univ _) hm
      rw [h1, hc (inpK k) y]
    have hanc_split :
        (∀ j : Fin (r * a + ancCount (n + a) r), output (Fin.natAdd (r * n) j) = false) ↔
        ((∀ m : Fin (ancCount (n + a) r), (output ∘ e) (.inr m) = false) ∧
         (∀ (k : Fin r) (j : Fin a), (output ∘ e) (.inl (k, Fin.natAdd n j)) = false)) := by
      constructor
      · intro hall
        exact ⟨fun m => by simpa [e] using hall (Fin.natAdd (r * a) m),
          fun k j => by simpa [e] using hall (Fin.castAdd (ancCount (n + a) r) (finProdFinEquiv (k, j)))⟩
      · rintro ⟨hbatch, hslot⟩ j
        refine Fin.addCases (fun p => ?_) (fun m => ?_) j
        · obtain ⟨⟨k, ja⟩, rfl⟩ := finProdFinEquiv.surjective p
          simpa [e] using hslot k ja
        · simpa [e] using hbatch m
    by_cases hanc_all : ∀ j : Fin (r * a + ancCount (n + a) r), output (Fin.natAdd (r * n) j) = false
    · obtain ⟨hbatch, hslot⟩ := hanc_split.mp hanc_all
      rw [if_pos hbatch, if_pos hanc_all]
      unfold parallelPower
      refine Finset.prod_congr rfl fun k _ => ?_
      dsimp only
      rw [hmul_basis k, if_pos (fun j => hslot k j)]
      congr 1
      funext j
      simp [e]
    · rw [if_neg hanc_all]
      by_cases hbatch : ∀ m : Fin (ancCount (n + a) r), (output ∘ e) (.inr m) = false
      · rw [if_pos hbatch]
        have hex : ∃ (k : Fin r) (j : Fin a), (output ∘ e) (.inl (k, Fin.natAdd n j)) ≠ false := by
          by_contra hall
          push Not at hall
          exact hanc_all (hanc_split.mpr ⟨hbatch, hall⟩)
        obtain ⟨k₀, j₀, hj₀⟩ := hex
        refine Finset.prod_eq_zero (Finset.mem_univ k₀) ?_
        dsimp only
        rw [hmul_basis k₀]
        exact if_neg (fun h => hj₀ (h j₀))
      · rw [if_neg hbatch]
  · simp only [G, cnotCount_toCircuit, pCnotCount_mapPCircuit]
    exact pCnotCount_batchedSlotListCircuit_le (n + a) r hr c

lemma cnotCost_parallelPower_le_of_cleanImplementsSlot
    {n a : ℕ} {V : QubitMatrix n} {c : List (Slot (n + a))}
    (hc : cleanImplementsSlot c V) (r : ℕ) (hr : r ≤ 2 ^ (n + a)) :
    cnotCost (parallelPower V r) ≤
      ((324 * c.length * 2 ^ (n + a) * (n + a + 1) ^ 3 : ℕ) : ℝ≥0∞) := by
  obtain ⟨himpl, hcnt⟩ := cleanImplements_parallelPower_of_cleanImplementsSlot hc r hr
  refine le_trans (sInf_le ⟨r * a + ancCount (n + a) r, _, himpl, rfl⟩) ?_
  exact Nat.cast_le.mpr hcnt

/-! ### Section 6: Subadditivity, Fekete's Lemma, and Main Theorems -/

lemma cnotCost_parallelPower_zero {n : ℕ} (V : QubitMatrix n) :
    cnotCost (parallelPower V 0) = 0 := by
  apply le_antisymm _ bot_le
  refine sInf_le ⟨0, ([] : List (Gate (0 * n + 0))), ?_, by simp [cnotCount]⟩
  refine ⟨1, by simp, fun input output => ?_⟩
  have hanc : ∀ j : Fin 0, output (Fin.natAdd (0 * n) j) = false := fun j => Fin.elim0 j
  have heq : output = Fin.addCases input (fun _ : Fin 0 => false) := by
    funext i; exact Fin.elim0 (finCongr (by simp : 0 * n + 0 = 0) i)
  simp [circuitMatrix, parallelPower, hanc, heq, Matrix.one_apply]

def splitWireEquiv (n r₁ r₂ a₁ a₂ : ℕ) :
    Fin (r₁ * n + a₁) ⊕ Fin (r₂ * n + a₂) ≃ Fin ((r₁ + r₂) * n + (a₁ + a₂)) :=
  (Equiv.sumCongr finSumFinEquiv.symm finSumFinEquiv.symm).trans <|
  (Equiv.sumSumSumComm (Fin (r₁ * n)) (Fin a₁) (Fin (r₂ * n)) (Fin a₂)).trans <|
  (Equiv.sumCongr
    (((Equiv.sumCongr finProdFinEquiv.symm finProdFinEquiv.symm).trans
      (Equiv.sumProdDistrib (Fin r₁) (Fin r₂) (Fin n)).symm).trans
      ((Equiv.prodCongr finSumFinEquiv (Equiv.refl (Fin n))).trans finProdFinEquiv))
    finSumFinEquiv).trans
  finSumFinEquiv

@[simp] lemma splitWireEquiv_inl_data (n r₁ r₂ a₁ a₂ : ℕ) (k : Fin r₁) (j : Fin n) :
    splitWireEquiv n r₁ r₂ a₁ a₂ (.inl (Fin.castAdd a₁ (finProdFinEquiv (k, j)))) =
      Fin.castAdd (a₁ + a₂) (finProdFinEquiv (Fin.castAdd r₂ k, j)) := by
  simp [splitWireEquiv, ← finSumFinEquiv_apply_left]

@[simp] lemma splitWireEquiv_inl_anc (n r₁ r₂ a₁ a₂ : ℕ) (q : Fin a₁) :
    splitWireEquiv n r₁ r₂ a₁ a₂ (.inl (Fin.natAdd (r₁ * n) q)) =
      Fin.natAdd ((r₁ + r₂) * n) (Fin.castAdd a₂ q) := by
  simp [splitWireEquiv, ← finSumFinEquiv_apply_right, ← finSumFinEquiv_apply_left]

@[simp] lemma splitWireEquiv_inr_data (n r₁ r₂ a₁ a₂ : ℕ) (k : Fin r₂) (j : Fin n) :
    splitWireEquiv n r₁ r₂ a₁ a₂ (.inr (Fin.castAdd a₂ (finProdFinEquiv (k, j)))) =
      Fin.castAdd (a₁ + a₂) (finProdFinEquiv (Fin.natAdd r₁ k, j)) := by
  simp [splitWireEquiv, ← finSumFinEquiv_apply_right, ← finSumFinEquiv_apply_left]

@[simp] lemma splitWireEquiv_inr_anc (n r₁ r₂ a₁ a₂ : ℕ) (q : Fin a₂) :
    splitWireEquiv n r₁ r₂ a₁ a₂ (.inr (Fin.natAdd (r₂ * n) q)) =
      Fin.natAdd ((r₁ + r₂) * n) (Fin.natAdd a₁ q) := by
  simp [splitWireEquiv, ← finSumFinEquiv_apply_right]

lemma ennreal_sInf_le_add {S A B : Set ℝ≥0∞}
    (h : ∀ a ∈ A, ∀ b ∈ B, sInf S ≤ a + b) :
    sInf S ≤ sInf A + sInf B := by
  have h1 : ∀ b ∈ B, sInf S ≤ sInf A + b := fun b hb =>
    tsub_le_iff_right.mp (le_sInf fun a ha => tsub_le_iff_right.mpr (h a ha b hb))
  exact tsub_le_iff_left.mp (le_sInf fun b hb => tsub_le_iff_left.mpr (h1 b hb))

lemma basisKet_sum_elim {ι₁ ι₂ : Type} (z₁ : ι₁ → Bool) (z₂ : ι₂ → Bool)
    (y₁ : ι₁ → Bool) (y₂ : ι₂ → Bool) :
    basisKet (Sum.elim z₁ z₂) (Sum.elim y₁ y₂) = basisKet z₁ y₁ * basisKet z₂ y₂ := by
  classical
  simp only [basisKet]
  have hiff : (Sum.elim y₁ y₂ = Sum.elim z₁ z₂) ↔ (y₁ = z₁ ∧ y₂ = z₂) := by
    constructor
    · intro h
      exact ⟨funext fun i => by simpa using congrFun h (.inl i),
             funext fun j => by simpa using congrFun h (.inr j)⟩
    · rintro ⟨rfl, rfl⟩; rfl
  rw [if_congr hiff rfl rfl]
  by_cases h1 : y₁ = z₁ <;> by_cases h2 : y₂ = z₂ <;> simp [h1, h2]

lemma cnotCost_parallelPower_add {n : ℕ} (V : QubitMatrix n) (r₁ r₂ : ℕ) :
    cnotCost (parallelPower V (r₁ + r₂)) ≤
      cnotCost (parallelPower V r₁) + cnotCost (parallelPower V r₂) := by
  classical
  unfold cnotCost
  refine ennreal_sInf_le_add ?_
  intro c₁ hc₁ c₂ hc₂
  obtain ⟨a₁, g₁, ⟨ph₁, hph₁, hg₁⟩, rfl⟩ := hc₁
  obtain ⟨a₂, g₂, ⟨ph₂, hph₂, hg₂⟩, rfl⟩ := hc₂
  let e := splitWireEquiv n r₁ r₂ a₁ a₂
  let cSum : PCircuit (Fin (r₁ * n + a₁) ⊕ Fin (r₂ * n + a₂)) :=
    mapPCircuit Sum.inl Sum.inl_injective (ofCircuit g₁) ++
    mapPCircuit Sum.inr Sum.inr_injective (ofCircuit g₂)
  let g : List (Gate ((r₁ + r₂) * n + (a₁ + a₂))) :=
    toCircuit (mapPCircuit e e.injective cSum)
  have hcount : (cnotCount g : ℝ≥0∞) = (cnotCount g₁ : ℝ≥0∞) + (cnotCount g₂ : ℝ≥0∞) := by
    have hnat : cnotCount g = cnotCount g₁ + cnotCount g₂ := by
      simp [g, cSum]
    rw [hnat, Nat.cast_add]
  have himpl : cleanImplements g (parallelPower V (r₁ + r₂)) := by
    refine ⟨ph₁ * ph₂, by rw [norm_mul, hph₁, hph₂, mul_one], fun input output => ?_⟩
    rw [show g = toCircuit (mapPCircuit e e.injective cSum) from rfl,
        circuitMatrix_toCircuit_apply, applyPCircuit_map_equiv e, basisKet_comp_equiv e]
    set x₁ : BitString (r₁ * n + a₁) := fun w => output (e (.inl w))
    set x₂ : BitString (r₂ * n + a₂) := fun w => output (e (.inr w))
    let input₁ : BitString (r₁ * n) := fun p =>
      input (finProdFinEquiv (Fin.castAdd r₂ (finProdFinEquiv.symm p).1, (finProdFinEquiv.symm p).2))
    let input₂ : BitString (r₂ * n) := fun p =>
      input (finProdFinEquiv (Fin.natAdd r₁ (finProdFinEquiv.symm p).1, (finProdFinEquiv.symm p).2))
    set z₁ : BitString (r₁ * n + a₁) := Fin.addCases input₁ (fun _ => false)
    set z₂ : BitString (r₂ * n + a₂) := Fin.addCases input₂ (fun _ => false)
    have hxe : output ∘ e = Sum.elim x₁ x₂ := by funext w; cases w <;> rfl
    have hze : Fin.addCases input (fun _ : Fin (a₁ + a₂) => false) ∘ e = Sum.elim z₁ z₂ := by
      funext w
      cases w with
      | inl u =>
        refine Fin.addCases (fun p => ?_) (fun q => ?_) u
        · obtain ⟨⟨k, j⟩, rfl⟩ := finProdFinEquiv.surjective p
          simp only [Function.comp_apply, Sum.elim_inl, e, splitWireEquiv_inl_data,
            Fin.addCases_left, z₁, input₁, Equiv.symm_apply_apply]
        · simp [e, z₁]
      | inr u =>
        refine Fin.addCases (fun p => ?_) (fun q => ?_) u
        · obtain ⟨⟨k, j⟩, rfl⟩ := finProdFinEquiv.surjective p
          simp only [Function.comp_apply, Sum.elim_inr, e, splitWireEquiv_inr_data,
            Fin.addCases_left, z₂, input₂, Equiv.symm_apply_apply]
        · simp [e, z₂]
    rw [hxe, hze]
    change applyPCircuit
      (mapPCircuit Sum.inl Sum.inl_injective (ofCircuit g₁) ++
       mapPCircuit Sum.inr Sum.inr_injective (ofCircuit g₂))
      (basisKet (Sum.elim z₁ z₂)) (Sum.elim x₁ x₂) = _
    rw [applyPCircuit_append, applyPCircuit_map_inr]
    have hmid :
        (fun y₂ => applyPCircuit (mapPCircuit Sum.inl Sum.inl_injective (ofCircuit g₁))
          (basisKet (Sum.elim z₁ z₂)) (Sum.elim x₁ y₂)) =
        fun y₂ => circuitMatrix g₁ x₁ z₁ * basisKet z₂ y₂ := by
      funext y₂
      rw [applyPCircuit_map_inl]
      have hfn : (fun y₁ => basisKet (Sum.elim z₁ z₂) (Sum.elim y₁ y₂)) =
          fun y₁ => basisKet z₂ y₂ * basisKet z₁ y₁ := by
        funext y₁; rw [basisKet_sum_elim, mul_comm]
      rw [hfn, applyPCircuit_smul]
      dsimp only
      rw [← circuitMatrix_eq_applyPCircuit g₁ x₁ z₁, mul_comm]
    rw [hmid, applyPCircuit_smul]
    dsimp only
    rw [← circuitMatrix_eq_applyPCircuit g₂ x₂ z₂]
    rw [show z₁ = Fin.addCases input₁ (fun _ => false) from rfl,
        show z₂ = Fin.addCases input₂ (fun _ => false) from rfl,
        hg₁ input₁ x₁, hg₂ input₂ x₂]
    have hanc_iff :
        ((∀ q : Fin a₁, x₁ (Fin.natAdd (r₁ * n) q) = false) ∧
         (∀ q : Fin a₂, x₂ (Fin.natAdd (r₂ * n) q) = false)) ↔
        (∀ q : Fin (a₁ + a₂), output (Fin.natAdd ((r₁ + r₂) * n) q) = false) := by
      constructor
      · rintro ⟨h1, h2⟩ q
        refine Fin.addCases (fun q₁ => ?_) (fun q₂ => ?_) q
        · simpa [x₁, e] using h1 q₁
        · simpa [x₂, e] using h2 q₂
      · intro hall
        exact ⟨fun q₁ => by simpa [x₁, e] using hall (Fin.castAdd a₂ q₁),
               fun q₂ => by simpa [x₂, e] using hall (Fin.natAdd a₁ q₂)⟩
    by_cases hanc : ∀ q : Fin (a₁ + a₂), output (Fin.natAdd ((r₁ + r₂) * n) q) = false
    · obtain ⟨h1, h2⟩ := hanc_iff.mpr hanc
      rw [if_pos h1, if_pos h2, if_pos hanc]
      have hprod :
          parallelPower V r₁ (fun p => x₁ (Fin.castAdd a₁ p)) input₁ *
          parallelPower V r₂ (fun p => x₂ (Fin.castAdd a₂ p)) input₂ =
          parallelPower V (r₁ + r₂) (fun p => output (Fin.castAdd (a₁ + a₂) p)) input := by
        unfold parallelPower
        rw [Fin.prod_univ_add]
        congr 1
        · refine Finset.prod_congr rfl fun k _ => ?_
          congr 1
          · funext j; simp only [x₁, e, splitWireEquiv_inl_data]
          · funext j; simp only [input₁, Equiv.symm_apply_apply]
        · refine Finset.prod_congr rfl fun k _ => ?_
          congr 1
          · funext j; simp only [x₂, e, splitWireEquiv_inr_data]
          · funext j; simp only [input₂, Equiv.symm_apply_apply]
      calc
        ph₁ * parallelPower V r₁ (fun p => x₁ (Fin.castAdd a₁ p)) input₁ *
            (ph₂ * parallelPower V r₂ (fun p => x₂ (Fin.castAdd a₂ p)) input₂)
          = ph₁ * ph₂ * (parallelPower V r₁ (fun p => x₁ (Fin.castAdd a₁ p)) input₁ *
              parallelPower V r₂ (fun p => x₂ (Fin.castAdd a₂ p)) input₂) := by ring
        _ = ph₁ * ph₂ * parallelPower V (r₁ + r₂) (fun p => output (Fin.castAdd (a₁ + a₂) p)) input := by
            rw [hprod]
    · rw [if_neg hanc]
      have hnot : ¬ ((∀ q : Fin a₁, x₁ (Fin.natAdd (r₁ * n) q) = false) ∧
                     (∀ q : Fin a₂, x₂ (Fin.natAdd (r₂ * n) q) = false)) :=
        fun h => hanc (hanc_iff.mp h)
      by_cases h1 : ∀ q : Fin a₁, x₁ (Fin.natAdd (r₁ * n) q) = false
      · have h2 : ¬ (∀ q : Fin a₂, x₂ (Fin.natAdd (r₂ * n) q) = false) := fun h => hnot ⟨h1, h⟩
        rw [if_pos h1, if_neg h2, mul_zero]
      · rw [if_neg h1, zero_mul]
  rw [← hcount]
  exact sInf_le ⟨a₁ + a₂, g, himpl, rfl⟩

lemma exists_amortized_limit_of_cleanImplementsSlot_aux
    {n a : ℕ} (V : QubitMatrix n)
    (c : List (Slot (n + a)))
    (hc : cleanImplementsSlot c V) :
    ∃ L : ℝ≥0∞,
      L ≤ ((324 * c.length * (n + a + 1) ^ 3 : ℕ) : ℝ≥0∞) ∧
      Filter.Tendsto
        (fun r : ℕ => cnotCost (parallelPower V (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞))
        Filter.atTop (𝓝 L) := by
  let w := n + a
  let B := 2 ^ w
  have hB_pos : 0 < B := Nat.two_pow_pos w
  have h1_le_B : 1 ≤ B := hB_pos
  have h_one_ne_top : cnotCost (parallelPower V 1) ≠ ⊤ :=
    ne_top_of_le_ne_top (ENNReal.natCast_ne_top _)
      (cnotCost_parallelPower_le_of_cleanImplementsSlot hc 1 h1_le_B)
  have h_fin : ∀ r : ℕ, cnotCost (parallelPower V r) ≠ ⊤ := by
    intro r
    induction r with
    | zero =>
      rw [cnotCost_parallelPower_zero]
      exact ENNReal.zero_ne_top
    | succ r ih =>
      refine ne_top_of_le_ne_top (ENNReal.add_ne_top.mpr ⟨ih, h_one_ne_top⟩) ?_
      exact cnotCost_parallelPower_add V r 1
  let f : ℕ → ℝ := fun r => (cnotCost (parallelPower V r)).toReal
  have hf_sub : Subadditive f := by
    intro r₁ r₂
    dsimp [f]
    rw [← ENNReal.toReal_add (h_fin r₁) (h_fin r₂)]
    exact ENNReal.toReal_mono (ENNReal.add_ne_top.mpr ⟨h_fin r₁, h_fin r₂⟩)
      (cnotCost_parallelPower_add V r₁ r₂)
  have hf_bdd : BddBelow (Set.range fun r : ℕ => f r / (r : ℝ)) := by
    refine ⟨0, ?_⟩
    rintro _ ⟨r, rfl⟩
    exact div_nonneg ENNReal.toReal_nonneg (Nat.cast_nonneg r)
  have htend_real : Tendsto (fun r : ℕ => f r / (r : ℝ)) atTop (𝓝 hf_sub.lim) :=
    hf_sub.tendsto_lim hf_bdd
  have htend_shift : Tendsto (fun r : ℕ => f (r + 1) / ((r + 1 : ℕ) : ℝ)) atTop (𝓝 hf_sub.lim) :=
    htend_real.comp (Filter.tendsto_add_atTop_nat 1)
  have htend_enn :
      Tendsto (fun r : ℕ => ENNReal.ofReal (f (r + 1) / ((r + 1 : ℕ) : ℝ)))
        atTop (𝓝 (ENNReal.ofReal hf_sub.lim)) :=
    (ENNReal.continuous_ofReal.tendsto hf_sub.lim).comp htend_shift
  have hcongr :
      (fun r : ℕ => ENNReal.ofReal (f (r + 1) / ((r + 1 : ℕ) : ℝ))) =
      (fun r : ℕ => cnotCost (parallelPower V (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞)) := by
    funext r
    have hpos : (0 : ℝ) < ((r + 1 : ℕ) : ℝ) := by positivity
    rw [ENNReal.ofReal_div_of_pos hpos, ENNReal.ofReal_toReal (h_fin (r + 1)),
        ENNReal.ofReal_natCast]
  rw [hcongr] at htend_enn
  refine ⟨ENNReal.ofReal hf_sub.lim, ?_, htend_enn⟩
  have hlim_le : hf_sub.lim ≤ f B / (B : ℝ) := hf_sub.lim_le_div hf_bdd hB_pos.ne'
  have hfB_le : f B ≤ ((324 * c.length * B * (w + 1) ^ 3 : ℕ) : ℝ) := by
    dsimp [f]
    have hcost := cnotCost_parallelPower_le_of_cleanImplementsSlot hc B le_rfl
    have hmono := ENNReal.toReal_mono (ENNReal.natCast_ne_top _) hcost
    simpa only [ENNReal.toReal_natCast] using hmono
  have hB_posR : (0 : ℝ) < (B : ℝ) := by exact_mod_cast hB_pos
  have hdiv_le : f B / (B : ℝ) ≤ ((324 * c.length * (w + 1) ^ 3 : ℕ) : ℝ) := by
    rw [div_le_iff₀ hB_posR]
    have heq : ((324 * c.length * (w + 1) ^ 3 : ℕ) : ℝ) * (B : ℝ) =
        ((324 * c.length * B * (w + 1) ^ 3 : ℕ) : ℝ) := by
      push_cast; ring
    rw [heq]
    exact hfB_le
  calc
    ENNReal.ofReal hf_sub.lim
      ≤ ENNReal.ofReal ((324 * c.length * (w + 1) ^ 3 : ℕ) : ℝ) :=
        ENNReal.ofReal_le_ofReal (le_trans hlim_le hdiv_le)
    _ = ((324 * c.length * (n + a + 1) ^ 3 : ℕ) : ℝ≥0∞) := by
        rw [ENNReal.ofReal_natCast]

end

end QuantumMassProduction.BatchAndFekete

namespace QuantumMassProduction

noncomputable section

/-- Any exact clean slot-circuit implementation of `U` on `n + a` wires yields a convergent
amortized CNOT limit bounded by `324 * c.length * (n + a + 1) ^ 3`. -/
theorem exists_amortized_limit_of_cleanImplementsSlot
    {n a : ℕ} (U : Matrix.unitaryGroup (BitString n) ℂ)
    (c : List (Slot (n + a)))
    (hc : cleanImplementsSlot c (U : QubitMatrix n)) :
    ∃ L : ℝ≥0∞,
      L ≤ ((324 * c.length * (n + a + 1) ^ 3 : ℕ) : ℝ≥0∞) ∧
      Filter.Tendsto
        (fun r : ℕ => cnotCost (parallelPower (U : QubitMatrix n) (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞))
        Filter.atTop (𝓝 L) :=
  QuantumMassProduction.BatchAndFekete.exists_amortized_limit_of_cleanImplementsSlot_aux
    (U : QubitMatrix n) c hc

/-- Wrapper corollary: polynomial-width, polynomial-length exact clean slot synthesis implies
the uniform polynomial amortized CNOT bound for all unitaries. -/
theorem amortized_cnot_polynomial_of_slot_synthesis
    (h_synth : ∃ K₀ d₀ : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ (a : ℕ) (c : List (Slot (n + a))),
        a ≤ K₀ * (n + 1) ^ d₀ ∧ c.length ≤ K₀ * (n + 1) ^ d₀ ∧
        cleanImplementsSlot c (U : QubitMatrix n)) :
    ∃ K d : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ L : ℝ≥0∞, L ≤ ((K * (n + 1) ^ d : ℕ) : ℝ≥0∞) ∧
        Filter.Tendsto
          (fun r : ℕ => cnotCost (parallelPower (U : QubitMatrix n) (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞))
          Filter.atTop (𝓝 L) := by
  obtain ⟨K₀, d₀, h⟩ := h_synth
  refine ⟨324 * K₀ * (K₀ + 1) ^ 3, 4 * (d₀ + 1), fun n U => ?_⟩
  obtain ⟨a, c, ha, hlen, hc⟩ := h n U
  obtain ⟨L, hL, htend⟩ := exists_amortized_limit_of_cleanImplementsSlot U c hc
  refine ⟨L, le_trans hL (Nat.cast_le.mpr ?_), htend⟩
  have hpos : 1 ≤ n + 1 := Nat.succ_pos n
  have hpow1 : (n + 1) ^ d₀ ≤ (n + 1) ^ (d₀ + 1) :=
    Nat.pow_le_pow_right hpos (Nat.le_succ d₀)
  have hpow2 : n + 1 ≤ (n + 1) ^ (d₀ + 1) := by
    simpa only [pow_one] using Nat.pow_le_pow_right hpos (Nat.succ_pos d₀)
  have ha' : a ≤ K₀ * (n + 1) ^ (d₀ + 1) :=
    le_trans ha (Nat.mul_le_mul_left K₀ hpow1)
  have hlen' : c.length ≤ K₀ * (n + 1) ^ (d₀ + 1) :=
    le_trans hlen (Nat.mul_le_mul_left K₀ hpow1)
  have hna : n + a + 1 ≤ (K₀ + 1) * (n + 1) ^ (d₀ + 1) := by
    have heq : (K₀ + 1) * (n + 1) ^ (d₀ + 1) = K₀ * (n + 1) ^ (d₀ + 1) + (n + 1) ^ (d₀ + 1) := by
      ring
    omega
  have hna3 : (n + a + 1) ^ 3 ≤ (K₀ + 1) ^ 3 * (n + 1) ^ (3 * (d₀ + 1)) := by
    calc
      (n + a + 1) ^ 3
        ≤ ((K₀ + 1) * (n + 1) ^ (d₀ + 1)) ^ 3 := Nat.pow_le_pow_left hna 3
      _ = (K₀ + 1) ^ 3 * ((n + 1) ^ (d₀ + 1)) ^ 3 := Nat.mul_pow _ _ _
      _ = (K₀ + 1) ^ 3 * (n + 1) ^ (3 * (d₀ + 1)) := by rw [← pow_mul, Nat.mul_comm (d₀ + 1) 3]
  calc
    324 * c.length * (n + a + 1) ^ 3
      ≤ 324 * (K₀ * (n + 1) ^ (d₀ + 1)) * ((K₀ + 1) ^ 3 * (n + 1) ^ (3 * (d₀ + 1))) :=
        Nat.mul_le_mul (Nat.mul_le_mul_left 324 hlen') hna3
    _ = 324 * K₀ * (K₀ + 1) ^ 3 * ((n + 1) ^ (d₀ + 1) * (n + 1) ^ (3 * (d₀ + 1))) := by ring
    _ = 324 * K₀ * (K₀ + 1) ^ 3 * (n + 1) ^ (4 * (d₀ + 1)) := by
        rw [← pow_add, show d₀ + 1 + 3 * (d₀ + 1) = 4 * (d₀ + 1) by ring]

end

end QuantumMassProduction

end Bundle_BatchAndFekete

/-! ==========================================================================
    Module: PC1063.Synthesis
    ========================================================================== -/

section Bundle_Synthesis

open Filter
open scoped BigOperators ENNReal Topology Matrix Matrix.Norms.L2Operator

namespace QuantumMassProduction.Synthesis

open QuantumMassProduction

noncomputable section

/-! ### OpenAI Section 6: Recursive Synthesis and Exactification -/

/-- Uniform step budget `J = 524288 * (n + 1)^3` from Lemma 3.3. -/
def J_steps (n : ℕ) : ℕ := 524288 * (n + 1) ^ 3

/-- Uniform Neumann truncation length `L = 10000 * J_steps n` (OpenAI eq. 6.3). -/
def L_trunc (n : ℕ) : ℕ := 10000 * J_steps n

lemma L_trunc_pos (n : ℕ) : 1 ≤ L_trunc n := by
  unfold L_trunc J_steps
  have : 1 ≤ (n + 1) ^ 3 := Nat.one_le_pow 3 (n + 1) (Nat.succ_pos n)
  nlinarith

/-- Elementary Bernoulli inequality: `1 + m / 3 ≤ (4 / 3) ^ m`. -/
lemma bernoulli_four_thirds (m : ℕ) : 1 + (m : ℝ) / 3 ≤ ((4 : ℝ) / 3) ^ m := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [pow_succ]
    have hnn : 0 ≤ (m : ℝ) := Nat.cast_nonneg m
    push_cast
    nlinarith

/-- Total recursion error bound: `18 * J_steps n * (3 / 4) ^ L_trunc n ≤ 1 / 2`. -/
lemma total_synth_error_le_half (n : ℕ) :
    (J_steps n : ℝ) * (18 * ((3 : ℝ) / 4) ^ L_trunc n) ≤ (1 : ℝ) / 2 := by
  have hJ_pos : (0 : ℝ) < (J_steps n : ℝ) := by
    unfold J_steps; positivity
  have hL_pos : (0 : ℝ) < (L_trunc n : ℝ) := by
    have := L_trunc_pos n; positivity
  have hbern := bernoulli_four_thirds (L_trunc n)
  have hpow_pos : (0 : ℝ) < ((4 : ℝ) / 3) ^ L_trunc n := by positivity
  have hinv : ((3 : ℝ) / 4) ^ L_trunc n ≤ 3 / (L_trunc n : ℝ) := by
    have hmul : ((3 : ℝ) / 4) ^ L_trunc n * ((4 : ℝ) / 3) ^ L_trunc n = 1 := by
      rw [← mul_pow]; norm_num
    rw [le_div_iff₀ hL_pos]
    have h1 : ((3 : ℝ) / 4) ^ L_trunc n * ((L_trunc n : ℝ) / 3) ≤ 1 := by
      calc ((3 : ℝ) / 4) ^ L_trunc n * ((L_trunc n : ℝ) / 3)
          ≤ ((3 : ℝ) / 4) ^ L_trunc n * (1 + (L_trunc n : ℝ) / 3) := by
              nlinarith [pow_nonneg (by norm_num : (0 : ℝ) ≤ 3 / 4) (L_trunc n)]
        _ ≤ ((3 : ℝ) / 4) ^ L_trunc n * ((4 : ℝ) / 3) ^ L_trunc n :=
              mul_le_mul_of_nonneg_left hbern (pow_nonneg (by norm_num) _)
        _ = 1 := hmul
    linarith
  have hL_eq : (L_trunc n : ℝ) = 10000 * (J_steps n : ℝ) := by
    unfold L_trunc; push_cast; ring
  calc (J_steps n : ℝ) * (18 * ((3 : ℝ) / 4) ^ L_trunc n)
      ≤ (J_steps n : ℝ) * (18 * (3 / (L_trunc n : ℝ))) := by
          refine mul_le_mul_of_nonneg_left ?_ hJ_pos.le
          exact mul_le_mul_of_nonneg_left hinv (by norm_num)
    _ = 54 / 10000 := by
          rw [hL_eq]; field_simp [hJ_pos.ne']; ring
    _ ≤ (1 : ℝ) / 2 := by norm_num

/-! ### Part 1: Embeddings, subspace adjoints, and slot-skeleton helpers -/

/-- Uncontrolled input embedding `ι : ℂ^d → ℂ^(BitString (n + w))` appending `w` zero qubits. -/
def taskEmbed (n d w : ℕ) (_hd : d ≤ 2 ^ n) : Matrix (BitString (n + w)) (Fin d) ℂ := by
  classical
  exact Matrix.of fun out i =>
    if out = bitJoin (natToBitString n i.val) (fun _ => false) then 1 else 0

lemma taskEmbed_isometry (n d w : ℕ) (hd : d ≤ 2 ^ n) :
    (taskEmbed n d w hd)ᴴ * taskEmbed n d w hd = 1 := by
  classical
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, taskEmbed, Matrix.of_apply,
    Matrix.one_apply]
  rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
  · simp only [↓reduceIte, star_one, one_mul]
    have hiff : bitJoin (natToBitString n i.val) (fun _ : Fin w => false) =
        bitJoin (natToBitString n j.val) (fun _ : Fin w => false) ↔ i = j := by
      constructor
      · intro h; exact natToBitString_inj hd (bitJoin_eq_iff.mp h).1
      · intro h; subst h; rfl
    by_cases hij : i = j
    · rw [if_pos (hiff.mpr hij), if_pos hij]
    · rw [if_neg (mt hiff.mp hij), if_neg hij]
  · intro x _ hx; simp [hx]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Isometry embedding `BitString u` into `BitString W` along `e : Fin u ↪ Fin W`, setting all
    wires outside `Set.range e` to `fixedVal k`. -/
def wirePadIso {u W : ℕ} (e : Fin u ↪ Fin W) (fixedVal : Fin W → Bool) :
    Matrix (BitString W) (BitString u) ℂ := by
  classical
  exact Matrix.of fun out inp =>
    if out ∘ e = inp ∧ ∀ k : Fin W, k ∉ Set.range e → out k = fixedVal k then 1 else 0

lemma wirePadIso_isometry {u W : ℕ} (e : Fin u ↪ Fin W) (fixedVal : Fin W → Bool) :
    (wirePadIso e fixedVal)ᴴ * wirePadIso e fixedVal = 1 := by
  classical
  ext x y
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, wirePadIso, Matrix.of_apply,
    Matrix.one_apply]
  let liftX : BitString W := fun k =>
    if h : ∃ j : Fin u, e j = k then x h.choose else fixedVal k
  have hlift_comp : liftX ∘ e = x := by
    ext j
    have hex : ∃ j' : Fin u, e j' = e j := ⟨j, rfl⟩
    simp only [Function.comp_apply, liftX, dif_pos hex]
    exact congrArg x (e.injective hex.choose_spec)
  have hlift_out : ∀ k : Fin W, k ∉ Set.range e → liftX k = fixedVal k := by
    intro k hk
    have hnex : ¬ ∃ j : Fin u, e j = k := fun ⟨j, hj⟩ => hk ⟨j, hj⟩
    simp only [liftX, dif_neg hnex]
  rw [Finset.sum_eq_single liftX]
  · rw [if_pos ⟨hlift_comp, hlift_out⟩, star_one, one_mul]
    have hiff : (liftX ∘ e = y ∧ ∀ k : Fin W, k ∉ Set.range e → liftX k = fixedVal k) ↔ x = y := by
      rw [hlift_comp]; exact ⟨fun h => h.1, fun h => ⟨h, hlift_out⟩⟩
    by_cases hxy : x = y
    · rw [if_pos (hiff.mpr hxy), if_pos hxy]
    · rw [if_neg (mt hiff.mp hxy), if_neg hxy]
  · intro z _ hzne
    have hnot : ¬ (z ∘ e = x ∧ ∀ k : Fin W, k ∉ Set.range e → z k = fixedVal k) := by
      rintro ⟨h1, h2⟩; apply hzne; ext k
      by_cases hk : k ∈ Set.range e
      · rcases hk with ⟨j, rfl⟩
        have hzj : z (e j) = x j := congrFun h1 j
        have hlj : liftX (e j) = x j := congrFun hlift_comp j
        exact hzj.trans hlj.symm
      · exact (h2 k hk).trans (hlift_out k hk).symm
    rw [if_neg hnot, star_zero, zero_mul]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Embedding a slot circuit commutes with `wirePadIso`: `embed(c) * wirePadIso = wirePadIso * c`. -/
lemma embedSlotCircuit_mul_wirePadIso {u W : ℕ} (e : Fin u ↪ Fin W) (fixedVal : Fin W → Bool)
    (c : List (Slot u)) :
    slotCircuitMatrix (embedSlotCircuit e c) * wirePadIso e fixedVal =
      wirePadIso e fixedVal * slotCircuitMatrix c := by
  classical
  ext out inp
  rw [Matrix.mul_apply, Matrix.mul_apply]
  let liftIn : BitString W := fun k =>
    if h : ∃ j : Fin u, e j = k then inp h.choose else fixedVal k
  have hlift_comp : liftIn ∘ e = inp := by
    ext j
    have hex : ∃ j' : Fin u, e j' = e j := ⟨j, rfl⟩
    simp only [Function.comp_apply, liftIn, dif_pos hex]
    exact congrArg inp (e.injective hex.choose_spec)
  have hlift_out : ∀ k : Fin W, k ∉ Set.range e → liftIn k = fixedVal k := by
    intro k hk
    have hnex : ¬ ∃ j : Fin u, e j = k := fun ⟨j, hj⟩ => hk ⟨j, hj⟩
    simp only [liftIn, dif_neg hnex]
  -- Evaluate LHS (only x = liftIn survives)
  have hLHS : (∑ x : BitString W, slotCircuitMatrix (embedSlotCircuit e c) out x *
        wirePadIso e fixedVal x inp) =
      if ∀ k : Fin W, k ∉ Set.range e → out k = fixedVal k then
        slotCircuitMatrix c (out ∘ e) inp
      else 0 := by
    rw [Finset.sum_eq_single liftIn]
    · simp only [wirePadIso, Matrix.of_apply]
      rw [if_pos ⟨hlift_comp, hlift_out⟩, mul_one, slotCircuitMatrix_embedSlotCircuit, hlift_comp]
      have hiff : (∀ k : Fin W, k ∉ Set.range e → out k = liftIn k) ↔
          (∀ k : Fin W, k ∉ Set.range e → out k = fixedVal k) := by
        constructor <;> intro h k hk
        · rw [h k hk, hlift_out k hk]
        · rw [h k hk, hlift_out k hk]
      by_cases hcond : ∀ k : Fin W, k ∉ Set.range e → out k = fixedVal k
      · rw [if_pos (hiff.mpr hcond), if_pos hcond]
      · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
    · intro x _ hxne
      have hnot : ¬ (x ∘ e = inp ∧ ∀ k : Fin W, k ∉ Set.range e → x k = fixedVal k) := by
        rintro ⟨h1, h2⟩; apply hxne; ext k
        by_cases hk : k ∈ Set.range e
        · rcases hk with ⟨j, rfl⟩
          exact (congrFun h1 j).trans (congrFun hlift_comp j).symm
        · exact (h2 k hk).trans (hlift_out k hk).symm
      simp only [wirePadIso, Matrix.of_apply, if_neg hnot, mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- Evaluate RHS (only y = out ∘ e survives)
  have hRHS : (∑ y : BitString u, wirePadIso e fixedVal out y * slotCircuitMatrix c y inp) =
      if ∀ k : Fin W, k ∉ Set.range e → out k = fixedVal k then
        slotCircuitMatrix c (out ∘ e) inp
      else 0 := by
    rw [Finset.sum_eq_single (out ∘ e)]
    · simp only [wirePadIso, Matrix.of_apply, true_and]
      split_ifs <;> simp
    · intro y _ hyne
      simp only [wirePadIso, Matrix.of_apply]
      rw [if_neg (fun h => hyne h.1.symm), zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hLHS, hRHS]

/-- If a unitary `W` on `n + n` wires cleanly implements a `d × d` unitary `P` on the `< d`
    subspace with zero ancillas, then `Wᴴ` cleanly implements `Pᴴ` on the same subspace. -/
lemma cleanImplementsSubspace_adjoint {n d : ℕ} (hd : d ≤ 2 ^ n)
    {W : QubitMatrix (n + n)} (hW : W ∈ Matrix.unitaryGroup (BitString (n + n)) ℂ)
    (P : Matrix.unitaryGroup (Fin d) ℂ)
    (himpl : ∀ (i : Fin d) (out : BitString (n + n)),
      W out (bitJoin (natToBitString n i.val) (fun _ => false)) =
        if h : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
            bitStringToNat (fun j => out (Fin.castAdd n j)) < d then
          (P : Matrix (Fin d) (Fin d) ℂ)
            ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), h.2⟩ i
        else 0) :
    Wᴴ * taskEmbed n d n hd = taskEmbed n d n hd * (P : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
  classical
  -- First restate `himpl` as `W * ι = ι * P`
  have hW_ι : W * taskEmbed n d n hd = taskEmbed n d n hd * (P : Matrix (Fin d) (Fin d) ℂ) := by
    ext out i
    rw [Matrix.mul_apply, Matrix.mul_apply]
    rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
    · simp only [taskEmbed, Matrix.of_apply, ↓reduceIte, mul_one, himpl]
      by_cases hcond : (∀ j : Fin n, out (Fin.natAdd n j) = false) ∧
          bitStringToNat (fun j => out (Fin.castAdd n j)) < d
      · rw [dif_pos hcond]
        let outIdx : Fin d := ⟨bitStringToNat (fun j => out (Fin.castAdd n j)), hcond.2⟩
        have hout_eq : out = bitJoin (natToBitString n outIdx.val) (fun _ => false) := by
          ext k; refine Fin.addCases (fun j => ?_) (fun j => ?_) k
          · simp only [bitJoin, Fin.addCases_left, outIdx]
            exact (congrFun (natToBitString_bitStringToNat (fun j => out (Fin.castAdd n j))) j).symm
          · simp only [bitJoin, Fin.addCases_right, hcond.1 j]
        rw [Finset.sum_eq_single outIdx]
        · rw [if_pos hout_eq, one_mul]
        · intro j _ hne
          have hne_out : out ≠ bitJoin (natToBitString n j.val) (fun _ => false) := by
            intro heq; apply hne
            rw [hout_eq] at heq
            exact (natToBitString_inj hd (bitJoin_eq_iff.mp heq).1).symm
          rw [if_neg hne_out, zero_mul]
        · intro h; exact absurd (Finset.mem_univ _) h
      · rw [dif_neg hcond]
        symm
        refine Finset.sum_eq_zero fun j _ => ?_
        have hne_out : out ≠ bitJoin (natToBitString n j.val) (fun _ => false) := by
          intro heq; apply hcond; subst heq
          refine ⟨fun r => by rw [bitJoin, Fin.addCases_right], ?_⟩
          have h1 : (fun r : Fin n => bitJoin (natToBitString n j.val) (fun _ : Fin n => false)
              (Fin.castAdd n r)) = natToBitString n j.val := by ext r; simp [bitJoin]
          rw [h1, bitStringToNat_natToBitString (lt_of_lt_of_le j.isLt hd)]
          exact j.isLt
        rw [if_neg hne_out, zero_mul]
    · intro x _ hx; simp [taskEmbed, hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- Multiply on left by Wᴴ and on right by Pᴴ!
  have hWW : Wᴴ * W = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp hW
  have hPP : (P : Matrix (Fin d) (Fin d) ℂ) * (P : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp P.2
  calc Wᴴ * taskEmbed n d n hd
      = Wᴴ * (taskEmbed n d n hd * ((P : Matrix (Fin d) (Fin d) ℂ) *
          (P : Matrix (Fin d) (Fin d) ℂ)ᴴ)) := by rw [hPP, Matrix.mul_one]
    _ = Wᴴ * ((taskEmbed n d n hd * (P : Matrix (Fin d) (Fin d) ℂ)) *
          (P : Matrix (Fin d) (Fin d) ℂ)ᴴ) := by simp [Matrix.mul_assoc]
    _ = Wᴴ * ((W * taskEmbed n d n hd) * (P : Matrix (Fin d) (Fin d) ℂ)ᴴ) := by rw [← hW_ι]
    _ = (Wᴴ * W) * (taskEmbed n d n hd * (P : Matrix (Fin d) (Fin d) ℂ)ᴴ) := by
          simp [Matrix.mul_assoc]
    _ = taskEmbed n d n hd * (P : Matrix (Fin d) (Fin d) ℂ)ᴴ := by rw [hWW, Matrix.one_mul]

/-- Unitary permutation matrix associated to an equivalence `e : α ≃ β` (specifically `Fin d ≃ Fin (k + s)`). -/
def reindexUnitaryMat {d1 d2 : ℕ} (e : Fin d1 ≃ Fin d2) : Matrix (Fin d2) (Fin d1) ℂ := by
  classical
  exact Matrix.of fun i j => if i = e j then 1 else 0

lemma reindexUnitaryMat_conjTranspose_mul {d1 d2 : ℕ} (e : Fin d1 ≃ Fin d2) :
    (reindexUnitaryMat e)ᴴ * reindexUnitaryMat e = 1 := by
  classical
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, reindexUnitaryMat, Matrix.of_apply,
    Matrix.one_apply]
  rw [Finset.sum_eq_single (e i)]
  · simp [e.injective.eq_iff]
  · intro x _ hx; simp [hx]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma reindexUnitaryMat_mul_conjTranspose {d1 d2 : ℕ} (e : Fin d1 ≃ Fin d2) :
    reindexUnitaryMat e * (reindexUnitaryMat e)ᴴ = 1 := by
  classical
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, reindexUnitaryMat, Matrix.of_apply,
    Matrix.one_apply]
  rw [Finset.sum_eq_single (e.symm i)]
  · simp [eq_comm]
  · intro x _ hx
    have hne : i ≠ e x := fun h => hx (by rw [h, Equiv.symm_apply_apply])
    simp [hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma l2_opNorm_mul_reindexUnitaryMat_right {α : Type*} [Fintype α] [DecidableEq α]
    {d1 d2 : ℕ} (A : Matrix α (Fin d2) ℂ) (e : Fin d1 ≃ Fin d2) :
    ‖A * reindexUnitaryMat e‖ = ‖A‖ := by
  have hR_le : ‖reindexUnitaryMat e‖ ≤ 1 :=
    l2_opNorm_isometry_le_one (reindexUnitaryMat_conjTranspose_mul e)
  have hRH_le : ‖(reindexUnitaryMat e)ᴴ‖ ≤ 1 := by
    rw [Matrix.l2_opNorm_conjTranspose]; exact hR_le
  apply le_antisymm
  · exact (Matrix.l2_opNorm_mul A _).trans (by
      simpa using mul_le_mul_of_nonneg_left hR_le (norm_nonneg A))
  · calc ‖A‖ = ‖(A * reindexUnitaryMat e) * (reindexUnitaryMat e)ᴴ‖ := by
          rw [Matrix.mul_assoc, reindexUnitaryMat_mul_conjTranspose, Matrix.mul_one]
      _ ≤ ‖A * reindexUnitaryMat e‖ * ‖(reindexUnitaryMat e)ᴴ‖ := Matrix.l2_opNorm_mul _ _
      _ ≤ ‖A * reindexUnitaryMat e‖ * 1 :=
          mul_le_mul_of_nonneg_left hRH_le (norm_nonneg _)
      _ = ‖A * reindexUnitaryMat e‖ := mul_one _

/-! ### Part 2: Wire embeddings and recursive fixed skeleton -/

/-- Fresh ancilla count at recursion level `d`: exactly `stepsToOne n d * fieldFreshWires n (L_trunc n)`. -/
def recFresh (n d : ℕ) : ℕ :=
  stepsToOne n d * fieldFreshWires n (L_trunc n)

lemma recFresh_le_one {n d : ℕ} (hd : d ≤ 1) : recFresh n d = 0 := by
  simp [recFresh, stepsToOne_le_one hd]

lemma recFresh_step {n d : ℕ} (hd : 2 ≤ d) :
    recFresh n d = fieldFreshWires n (L_trunc n) + recFresh n (d - stepSize n d) := by
  unfold recFresh
  rw [stepsToOne_step hd]
  ring

lemma n_le_fieldFreshWires (n L : ℕ) : n ≤ fieldFreshWires n L := by
  unfold fieldFreshWires; omega

/-- Wire embedding for `P_L / P_R` (`n + n` wires) into `n + (F_enc + F_inner)` wires,
    reusing the first `n` wires of `F_enc` as clean ancillas. -/
def embPrep (n L F_inner : ℕ) : Fin (n + n) ↪ Fin (n + (fieldFreshWires n L + F_inner)) :=
  ⟨fun idx => Fin.addCases
    (fun j => Fin.castAdd (fieldFreshWires n L + F_inner) j)
    (fun j => Fin.natAdd n (Fin.castAdd F_inner ⟨j.val, lt_of_lt_of_le j.isLt (n_le_fieldFreshWires n L)⟩))
    idx, by
    intro a b hab
    refine Fin.addCases (fun a1 => Fin.addCases (fun b1 => ?_) (fun b2 => ?_) b)
      (fun a2 => Fin.addCases (fun b1 => ?_) (fun b2 => ?_) b) a hab
    · intro h
      simp only [Fin.addCases_left] at h
      exact congrArg (Fin.castAdd n) (Fin.ext (by have := congrArg Fin.val h; simpa using this))
    · intro h
      simp only [Fin.addCases_left, Fin.addCases_right] at h
      have := congrArg Fin.val h; simp at this; omega
    · intro h
      simp only [Fin.addCases_left, Fin.addCases_right] at h
      have := congrArg Fin.val h; simp at this; omega
    · intro h
      simp only [Fin.addCases_right] at h
      exact congrArg (Fin.natAdd n) (Fin.ext (by have := congrArg Fin.val h; simpa using this))⟩

/-- Wire embedding for the field encoders `U_E / U_R` (`n + F_enc` wires) into
    `n + (F_enc + F_inner)` wires, leaving `F_inner` untouched. -/
def embField (n L F_inner : ℕ) :
    Fin (fieldTotalWires n L) ↪ Fin (n + (fieldFreshWires n L + F_inner)) :=
  ⟨fun idx => Fin.addCases
    (fun j => Fin.castAdd (fieldFreshWires n L + F_inner) j)
    (fun j => Fin.natAdd n (Fin.castAdd F_inner j))
    idx, by
    intro a b hab
    refine Fin.addCases (fun a1 => Fin.addCases (fun b1 => ?_) (fun b2 => ?_) b)
      (fun a2 => Fin.addCases (fun b1 => ?_) (fun b2 => ?_) b) a hab
    · intro h
      simp only [Fin.addCases_left] at h
      exact congrArg (Fin.castAdd (fieldFreshWires n L))
        (Fin.ext (by have := congrArg Fin.val h; simpa using this))
    · intro h
      simp only [Fin.addCases_left, Fin.addCases_right] at h
      have := congrArg Fin.val h; simp at this; omega
    · intro h
      simp only [Fin.addCases_left, Fin.addCases_right] at h
      have := congrArg Fin.val h; simp at this; omega
    · intro h
      simp only [Fin.addCases_right] at h
      exact congrArg (Fin.natAdd n)
        (Fin.ext (by have := congrArg Fin.val h; simpa using this))⟩

/-- Wire embedding for the controlled recursive circuit (`K + (n + F_inner)` wires) into
    `n + (F_enc + F_inner)` wires, connecting:
    - label `z` (`K` wires) to the phase register of `fieldOutputEmbed`,
    - data `a` (`n` wires) to the port register of `fieldOutputEmbed`,
    - fresh workspace (`F_inner` wires) to the trailing `F_inner` wires. -/
def embInner (n L F_inner : ℕ) :
    Fin (freqQubits n L + (n + F_inner)) ↪ Fin (n + (fieldFreshWires n L + F_inner)) :=
  ⟨fun idx => Fin.addCases
    (fun zj => Fin.natAdd n (Fin.castAdd F_inner
      (Fin.natAdd (encHighBits L) (Fin.castAdd 2 (Fin.castAdd n zj)))))
    (fun nf => Fin.addCases
      (fun aj => Fin.natAdd n (Fin.castAdd F_inner
        (Fin.natAdd (encHighBits L) (Fin.castAdd 2 (Fin.natAdd (freqQubits n L) aj)))))
      (fun fj => Fin.natAdd n (Fin.natAdd (fieldFreshWires n L) fj))
      nf)
    idx, by
    intro a b hab
    refine Fin.addCases (fun z1 => Fin.addCases (fun z2 => ?_) (fun nf2 => ?_) b)
      (fun nf1 => Fin.addCases (fun z2 => ?_) (fun nf2 => ?_) b) a hab
    · intro h
      simp only [Fin.addCases_left] at h
      exact congrArg (Fin.castAdd (n + F_inner))
        (Fin.ext (by have := congrArg Fin.val h; simp at this; omega))
    · intro h
      refine Fin.addCases (fun a2 h' => ?_) (fun f2 h' => ?_) nf2 h
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp at this; omega
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp [fieldFreshWires] at this; omega
    · intro h
      refine Fin.addCases (fun a1 h' => ?_) (fun f1 h' => ?_) nf1 h
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp at this; omega
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp [fieldFreshWires] at this; omega
    · intro h
      refine Fin.addCases (fun a1 => Fin.addCases (fun a2 h' => ?_) (fun f2 h' => ?_) nf2)
        (fun f1 => Fin.addCases (fun a2 h' => ?_) (fun f2 h' => ?_) nf2) nf1 h
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        exact congrArg (Fin.natAdd (freqQubits n L)) (congrArg (Fin.castAdd F_inner)
          (Fin.ext (by have := congrArg Fin.val h'; simp at this; omega)))
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp [fieldFreshWires] at this; omega
      · simp only [Fin.addCases_left, Fin.addCases_right] at h'
        have := congrArg Fin.val h'; simp [fieldFreshWires] at this; omega
      · simp only [Fin.addCases_right] at h'
        exact congrArg (Fin.natAdd (freqQubits n L)) (congrArg (Fin.natAdd n)
          (Fin.ext (by have := congrArg Fin.val h'; simp at this; omega)))⟩

/-- Wire cast from `n + (F_enc + F_inner)` to `n + recFresh n d` when `d ≥ 2`. -/
def stepWireEquiv (n d : ℕ) (hd2 : 2 ≤ d) :
    Fin (n + (fieldFreshWires n (L_trunc n) + recFresh n (d - stepSize n d))) ≃
    Fin (n + recFresh n d) :=
  finCongr (congrArg (n + ·) (recFresh_step hd2).symm)

lemma embPrep_left (n L F_inner : ℕ) (j : Fin n) :
    embPrep n L F_inner (Fin.castAdd n j) = Fin.castAdd (fieldFreshWires n L + F_inner) j := by
  change (embPrep n L F_inner).toFun (Fin.castAdd n j) = _
  dsimp only [embPrep]
  exact Fin.addCases_left j

lemma embPrep_right (n L F_inner : ℕ) (j : Fin n) :
    embPrep n L F_inner (Fin.natAdd n j) =
      Fin.natAdd n (Fin.castAdd F_inner ⟨j.val, lt_of_lt_of_le j.isLt (n_le_fieldFreshWires n L)⟩) := by
  change (embPrep n L F_inner).toFun (Fin.natAdd n j) = _
  dsimp only [embPrep]
  exact Fin.addCases_right j

lemma embField_left (n L F_inner : ℕ) (j : Fin n) :
    embField n L F_inner (Fin.castAdd (fieldFreshWires n L) j) =
      Fin.castAdd (fieldFreshWires n L + F_inner) j := by
  change (embField n L F_inner).toFun (Fin.castAdd (fieldFreshWires n L) j) = _
  dsimp only [embField]
  exact Fin.addCases_left j

lemma embField_right (n L F_inner : ℕ) (r : Fin (fieldFreshWires n L)) :
    embField n L F_inner (Fin.natAdd n r) = Fin.natAdd n (Fin.castAdd F_inner r) := by
  change (embField n L F_inner).toFun (Fin.natAdd n r) = _
  dsimp only [embField]
  exact Fin.addCases_right r

lemma embInner_phase (n L F_inner : ℕ) (zj : Fin (freqQubits n L)) :
    embInner n L F_inner (Fin.castAdd (n + F_inner) zj) =
      Fin.natAdd n (Fin.castAdd F_inner
        (Fin.natAdd (encHighBits L) (Fin.castAdd 2 (Fin.castAdd n zj)))) := by
  change (embInner n L F_inner).toFun (Fin.castAdd (n + F_inner) zj) = _
  dsimp only [embInner]
  exact Fin.addCases_left zj

lemma embInner_port (n L F_inner : ℕ) (aj : Fin n) :
    embInner n L F_inner (Fin.natAdd (freqQubits n L) (Fin.castAdd F_inner aj)) =
      Fin.natAdd n (Fin.castAdd F_inner
        (Fin.natAdd (encHighBits L) (Fin.castAdd 2 (Fin.natAdd (freqQubits n L) aj)))) := by
  change (embInner n L F_inner).toFun (Fin.natAdd (freqQubits n L) (Fin.castAdd F_inner aj)) = _
  dsimp only [embInner]
  rw [Fin.addCases_right, Fin.addCases_left]

lemma embInner_fresh (n L F_inner : ℕ) (fj : Fin F_inner) :
    embInner n L F_inner (Fin.natAdd (freqQubits n L) (Fin.natAdd n fj)) =
      Fin.natAdd n (Fin.natAdd (fieldFreshWires n L) fj) := by
  change (embInner n L F_inner).toFun (Fin.natAdd (freqQubits n L) (Fin.natAdd n fj)) = _
  dsimp only [embInner]
  rw [Fin.addCases_right, Fin.addCases_right]

/-- Fixed recursive skeleton on `n + recFresh n d` wires, independent of the target unitary `U`. -/
def synthSkel (n : ℕ) (hn : 0 < n) : (d : ℕ) → d ≤ 2 ^ n → SlotSkeleton (n + recFresh n d)
  | d, hd =>
    if hd1 : d ≤ 1 then
      [Fin.castAdd (recFresh n d) ⟨0, hn⟩]
    else
      have hd2 : 2 ≤ d := by omega
      have hlt : d - stepSize n d < d := Nat.sub_lt (by omega) (stepSize_pos n d)
      have hk_le : d - stepSize n d ≤ 2 ^ n := le_trans (Nat.sub_le d _) hd
      let L := L_trunc n
      let F_inner := recFresh n (d - stepSize n d)
      let eCast := (stepWireEquiv n d hd2).toEmbedding
      let skel_step : SlotSkeleton (n + (fieldFreshWires n L + F_inner)) :=
        (rightPrepSkeleton n d hn hd).reverse.map (embPrep n L F_inner) ++
        (fieldEncoderSkeleton n L).map (embField n L F_inner) ++
        ((synthSkel n hn (d - stepSize n d) hk_le).map (Fin.natAdd (freqQubits n L))).map
          (embInner n L F_inner) ++
        (fieldEncoderSkeleton n L).reverse.map (embField n L F_inner) ++
        (leftPrepSkeleton n d hn hd).reverse.map (embPrep n L F_inner)
      skel_step.map eCast
termination_by d _ => d

lemma synthSkel_le_one (n : ℕ) (hn : 0 < n) {d : ℕ} (hd1 : d ≤ 1) (hd : d ≤ 2 ^ n) :
    synthSkel n hn d hd = [Fin.castAdd (recFresh n d) ⟨0, hn⟩] := by
  conv_lhs => unfold synthSkel
  rw [dif_pos hd1]

lemma synthSkel_step (n : ℕ) (hn : 0 < n) {d : ℕ} (hd2 : 2 ≤ d) (hd : d ≤ 2 ^ n) :
    synthSkel n hn d hd =
      ((rightPrepSkeleton n d hn hd).reverse.map
          (embPrep n (L_trunc n) (recFresh n (d - stepSize n d))) ++
       (fieldEncoderSkeleton n (L_trunc n)).map
          (embField n (L_trunc n) (recFresh n (d - stepSize n d))) ++
       ((synthSkel n hn (d - stepSize n d) (le_trans (Nat.sub_le d _) hd)).map
          (Fin.natAdd (freqQubits n (L_trunc n)))).map
            (embInner n (L_trunc n) (recFresh n (d - stepSize n d))) ++
       (fieldEncoderSkeleton n (L_trunc n)).reverse.map
          (embField n (L_trunc n) (recFresh n (d - stepSize n d))) ++
       (leftPrepSkeleton n d hn hd).reverse.map
          (embPrep n (L_trunc n) (recFresh n (d - stepSize n d)))).map
        (stepWireEquiv n d hd2).toEmbedding := by
  conv_lhs => unfold synthSkel
  rw [dif_neg (by omega : ¬ d ≤ 1)]

lemma embedSlotCircuit_adjointSlotCircuit {u W : ℕ} (e : Fin u ↪ Fin W) (c : List (Slot u)) :
    embedSlotCircuit e (adjointSlotCircuit c) = adjointSlotCircuit (embedSlotCircuit e c) := by
  simp only [embedSlotCircuit, adjointSlotCircuit, List.map_reverse, List.map_map]
  rfl

/-- Per-level slot budget upper bound. -/
def stepSlotCost (n : ℕ) : ℕ :=
  12 * n + 2 + 2 * ((2 * L_trunc n + 5) * fieldTotalWires n (L_trunc n) + 2 * L_trunc n)

lemma length_synthSkel_le (n : ℕ) (hn : 0 < n) :
    ∀ (d : ℕ) (hd : d ≤ 2 ^ n),
      (synthSkel n hn d hd).length ≤ 1 + stepsToOne n d * stepSlotCost n := by
  intro d
  induction d using Nat.strong_induction_on with
  | _ d ih =>
    intro hd
    conv_lhs => unfold synthSkel
    by_cases hd1 : d ≤ 1
    · rw [dif_pos hd1]
      simp [stepsToOne_le_one hd1]
    · rw [dif_neg hd1]
      dsimp only
      have hd2 : 2 ≤ d := by omega
      have hlt : d - stepSize n d < d := Nat.sub_lt (by omega) (stepSize_pos n d)
      have hk_le : d - stepSize n d ≤ 2 ^ n := le_trans (Nat.sub_le d _) hd
      have hih := ih (d - stepSize n d) hlt hk_le
      have hL_len := length_leftPrepSkeleton_le n d hn hd
      have hR_len := length_rightPrepSkeleton_le n d hn hd
      have hE_len := length_fieldEncoderSkeleton_le n (L_trunc n)
      simp only [List.length_map, List.length_append, List.length_reverse]
      rw [stepsToOne_step hd2]
      unfold stepSlotCost at hih ⊢
      have hring : 1 + (1 + stepsToOne n (d - stepSize n d)) *
          (12 * n + 2 + 2 * ((2 * L_trunc n + 5) * fieldTotalWires n (L_trunc n) + 2 * L_trunc n)) =
          (1 + stepsToOne n (d - stepSize n d) *
            (12 * n + 2 + 2 * ((2 * L_trunc n + 5) * fieldTotalWires n (L_trunc n) + 2 * L_trunc n))) +
          (12 * n + 2 + 2 * ((2 * L_trunc n + 5) * fieldTotalWires n (L_trunc n) + 2 * L_trunc n)) := by
        ring
      omega

/-! ### Part 3: Wire-padding bridges and controlled-recursion operator-norm lemma -/

lemma slotSkeleton_append {w : ℕ} (c1 c2 : List (Slot w)) :
    slotSkeleton (c1 ++ c2) = slotSkeleton c1 ++ slotSkeleton c2 := by
  simp [slotSkeleton]

lemma wirePadIso_embPrep_mul_taskEmbed (n d L F_inner : ℕ) (hd : d ≤ 2 ^ n) :
    wirePadIso (embPrep n L F_inner) (fun _ => false) * taskEmbed n d n hd =
      taskEmbed n d (fieldFreshWires n L + F_inner) hd := by
  classical
  ext out i
  rw [Matrix.mul_apply]
  rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
  · simp only [taskEmbed, Matrix.of_apply, ↓reduceIte, mul_one, wirePadIso]
    have hiff : (out ∘ embPrep n L F_inner = bitJoin (natToBitString n i.val) (fun _ => false) ∧
        ∀ k, k ∉ Set.range (embPrep n L F_inner) → out k = false) ↔
        out = bitJoin (natToBitString n i.val) (fun _ => false) := by
      constructor
      · rintro ⟨h1, h2⟩
        ext k
        refine Fin.addCases (fun j => ?_) (fun rest => ?_) k
        · have hj := congrFun h1 (Fin.castAdd n j)
          rw [Function.comp_apply, embPrep_left, bitJoin, Fin.addCases_left] at hj
          rw [hj, bitJoin, Fin.addCases_left]
        · refine Fin.addCases (fun r => ?_) (fun f => ?_) rest
          · by_cases hr : r.val < n
            · have hj := congrFun h1 (Fin.natAdd n ⟨r.val, hr⟩)
              rw [Function.comp_apply, embPrep_right, bitJoin, Fin.addCases_right] at hj
              have hfin : (⟨r.val, lt_of_lt_of_le hr (n_le_fieldFreshWires n L)⟩ : Fin (fieldFreshWires n L)) = r :=
                Fin.ext rfl
              rw [hfin] at hj
              rw [hj, bitJoin, Fin.addCases_right]
            · have hnot : Fin.natAdd n (Fin.castAdd F_inner r) ∉ Set.range (embPrep n L F_inner) := by
                rintro ⟨idx, hidx⟩
                refine Fin.addCases (fun a ha => ?_) (fun b hb => ?_) idx hidx
                · rw [embPrep_left] at ha
                  have hv := congrArg Fin.val ha
                  simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                  have := a.isLt; omega
                · rw [embPrep_right] at hb
                  have hv := congrArg Fin.val hb
                  simp only [Fin.val_natAdd, Fin.val_castAdd] at hv
                  have := b.isLt; omega
              rw [h2 _ hnot, bitJoin, Fin.addCases_right]
          · have hnot : Fin.natAdd n (Fin.natAdd (fieldFreshWires n L) f) ∉
                Set.range (embPrep n L F_inner) := by
              rintro ⟨idx, hidx⟩
              have hle := n_le_fieldFreshWires n L
              refine Fin.addCases (fun a ha => ?_) (fun b hb => ?_) idx hidx
              · rw [embPrep_left] at ha
                have hv := congrArg Fin.val ha
                simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                have := a.isLt; omega
              · rw [embPrep_right] at hb
                have hv := congrArg Fin.val hb
                simp only [Fin.val_natAdd, Fin.val_castAdd] at hv
                have := b.isLt; omega
            rw [h2 _ hnot, bitJoin, Fin.addCases_right]
      · intro hout; subst hout
        constructor
        · ext idx
          refine Fin.addCases (fun j => ?_) (fun j => ?_) idx
          · rw [Function.comp_apply, embPrep_left, bitJoin, Fin.addCases_left, bitJoin, Fin.addCases_left]
          · rw [Function.comp_apply, embPrep_right, bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
        · intro k hk
          refine Fin.addCases (fun j hj => ?_) (fun rest _ => ?_) k hk
          · exfalso; exact hj ⟨Fin.castAdd n j, embPrep_left n L F_inner j⟩
          · rw [bitJoin, Fin.addCases_right]
    by_cases hcond : out = bitJoin (natToBitString n i.val) (fun _ => false)
    · rw [if_pos (hiff.mpr hcond), if_pos hcond]
    · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
  · intro x _ hx; simp [taskEmbed, hx]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma wirePadIso_embField_mul_input (n d L F_inner : ℕ) (hd : d ≤ 2 ^ n) :
    wirePadIso (embField n L F_inner) (fun _ => false) * fieldInputEmbed n d L hd =
      taskEmbed n d (fieldFreshWires n L + F_inner) hd := by
  classical
  ext out i
  rw [Matrix.mul_apply]
  rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
  · simp only [fieldInputEmbed, taskEmbed, Matrix.of_apply, ↓reduceIte, mul_one, wirePadIso]
    have hiff : (out ∘ embField n L F_inner = bitJoin (natToBitString n i.val) (fun _ => false) ∧
        ∀ k, k ∉ Set.range (embField n L F_inner) → out k = false) ↔
        out = bitJoin (natToBitString n i.val) (fun _ => false) := by
      constructor
      · rintro ⟨h1, h2⟩
        ext k
        refine Fin.addCases (fun j => ?_) (fun rest => ?_) k
        · have hj := congrFun h1 (Fin.castAdd (fieldFreshWires n L) j)
          rw [Function.comp_apply, embField_left, bitJoin, Fin.addCases_left] at hj
          rw [hj, bitJoin, Fin.addCases_left]
        · refine Fin.addCases (fun r => ?_) (fun f => ?_) rest
          · have hj := congrFun h1 (Fin.natAdd n r)
            rw [Function.comp_apply, embField_right, bitJoin, Fin.addCases_right] at hj
            rw [hj, bitJoin, Fin.addCases_right]
          · have hnot : Fin.natAdd n (Fin.natAdd (fieldFreshWires n L) f) ∉
                Set.range (embField n L F_inner) := by
              rintro ⟨idx, hidx⟩
              refine Fin.addCases (fun a ha => ?_) (fun b hb => ?_) idx hidx
              · rw [embField_left] at ha
                have hv := congrArg Fin.val ha
                simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                have := a.isLt; omega
              · rw [embField_right] at hb
                have hv := congrArg Fin.val hb
                simp only [Fin.val_natAdd, Fin.val_castAdd] at hv
                have := b.isLt; omega
            rw [h2 _ hnot, bitJoin, Fin.addCases_right]
      · intro hout; subst hout
        constructor
        · ext idx
          refine Fin.addCases (fun j => ?_) (fun r => ?_) idx
          · rw [Function.comp_apply, embField_left, bitJoin, Fin.addCases_left, bitJoin, Fin.addCases_left]
          · rw [Function.comp_apply, embField_right, bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
        · intro k hk
          refine Fin.addCases (fun j hj => ?_) (fun rest _ => ?_) k hk
          · exfalso; exact hj ⟨Fin.castAdd (fieldFreshWires n L) j, embField_left n L F_inner j⟩
          · rw [bitJoin, Fin.addCases_right]
    by_cases hcond : out = bitJoin (natToBitString n i.val) (fun _ => false)
    · rw [if_pos (hiff.mpr hcond), if_pos hcond]
    · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
  · intro x _ hx; simp [fieldInputEmbed, hx]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Fixed bit values outside `Set.range (embInner n L F_inner)`: `true` on the two encoder flags,
    `false` on the input and high-counter registers. -/
def fixedInner (n L F_inner : ℕ) : Fin (n + (fieldFreshWires n L + F_inner)) → Bool :=
  fun k => decide (n + encHighBits L + (freqQubits n L + n) ≤ k.val ∧ k.val < n + fieldFreshWires n L)

/-- Controlled task embedding `ℂ^(PhaseLabel n L × Fin k) → ℂ^(BitString (K + (n + F_inner)))`. -/
def ctrlTaskEmbed (n k L F_inner : ℕ) (_hk : k ≤ 2 ^ n) :
    Matrix (BitString (freqQubits n L + (n + F_inner))) (PhaseLabel n L × Fin k) ℂ := by
  classical
  exact Matrix.of fun out p =>
    if out = bitJoin p.1 (bitJoin (natToBitString n p.2.val) (fun _ : Fin F_inner => false))
    then 1 else 0

/-- Target full-register bitstring for `(z, a)` after field encoding on `n + (F_enc + F_inner)` wires. -/
def stepFieldTargetBits (n k L F_inner : ℕ) (p : PhaseLabel n L × Fin k) :
    BitString (n + (fieldFreshWires n L + F_inner)) :=
  bitJoin (fun _ : Fin n => false)
    (bitJoin
      (bitJoin (fun _ : Fin (encHighBits L) => false)
        (bitJoin (bitJoin p.1 (natToBitString n p.2.val)) (fun _ : Fin 2 => true)))
      (fun _ : Fin F_inner => false))

lemma wirePadIso_embInner_mul_ctrlTaskEmbed (n k L F_inner : ℕ) (hk : k ≤ 2 ^ n) :
    wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
        ctrlTaskEmbed n k L F_inner hk =
      wirePadIso (embField n L F_inner) (fun _ => false) *
        fieldOutputEmbed n k L hk := by
  classical
  ext out p
  let target := stepFieldTargetBits n k L F_inner p
  have hLHS : (wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
      ctrlTaskEmbed n k L F_inner hk) out p = if out = target then 1 else 0 := by
    rw [Matrix.mul_apply]
    rw [Finset.sum_eq_single
      (bitJoin p.1 (bitJoin (natToBitString n p.2.val) (fun _ : Fin F_inner => false)))]
    · simp only [ctrlTaskEmbed, Matrix.of_apply, ↓reduceIte, mul_one, wirePadIso]
      have hiff : (out ∘ embInner n L F_inner =
            bitJoin p.1 (bitJoin (natToBitString n p.2.val) (fun _ : Fin F_inner => false)) ∧
          ∀ idx, idx ∉ Set.range (embInner n L F_inner) → out idx = fixedInner n L F_inner idx) ↔
          out = target := by
        constructor
        · rintro ⟨h1, h2⟩
          ext idx
          refine Fin.addCases (fun i0 => ?_) (fun rest1 => ?_) idx
          · have hnot : Fin.castAdd (fieldFreshWires n L + F_inner) i0 ∉
                Set.range (embInner n L F_inner) := by
              rintro ⟨u, hu⟩
              refine Fin.addCases (fun zj hz => ?_) (fun nf hnf => ?_) u hu
              · rw [embInner_phase] at hz
                have hv := congrArg Fin.val hz; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                have := i0.isLt; omega
              · refine Fin.addCases (fun aj ha => ?_) (fun fj hf => ?_) nf hnf
                · rw [embInner_port] at ha
                  have hv := congrArg Fin.val ha; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                  have := i0.isLt; omega
                · rw [embInner_fresh] at hf
                  have hv := congrArg Fin.val hf; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                  have := i0.isLt; omega
            rw [h2 _ hnot]
            dsimp only [fixedInner, target, stepFieldTargetBits]
            rw [bitJoin, Fin.addCases_left, decide_eq_false_iff_not]
            simp only [Fin.val_castAdd]
            have := i0.isLt; omega
          · refine Fin.addCases (fun r_enc => ?_) (fun fj => ?_) rest1
            · refine Fin.addCases (fun hbit => ?_) (fun r_wf => ?_) r_enc
              · have hnot : Fin.natAdd n (Fin.castAdd F_inner (Fin.castAdd ((freqQubits n L + n) + 2) hbit)) ∉
                    Set.range (embInner n L F_inner) := by
                  rintro ⟨u, hu⟩
                  refine Fin.addCases (fun zj hz => ?_) (fun nf hnf => ?_) u hu
                  · rw [embInner_phase] at hz
                    have hv := congrArg Fin.val hz; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                    have := hbit.isLt; omega
                  · refine Fin.addCases (fun aj ha => ?_) (fun fj hf => ?_) nf hnf
                    · rw [embInner_port] at ha
                      have hv := congrArg Fin.val ha; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                      have := hbit.isLt; omega
                    · rw [embInner_fresh] at hf
                      have hv := congrArg Fin.val hf; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                      dsimp only [fieldFreshWires] at hv
                      have := hbit.isLt; omega
                rw [h2 _ hnot]
                dsimp only [fixedInner, target, stepFieldTargetBits]
                rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left, bitJoin, Fin.addCases_left,
                  decide_eq_false_iff_not]
                simp only [Fin.val_natAdd, Fin.val_castAdd]
                have := hbit.isLt; omega
              · refine Fin.addCases (fun r_za => ?_) (fun fl => ?_) r_wf
                · refine Fin.addCases (fun zj => ?_) (fun aj => ?_) r_za
                  · have hj := congrFun h1 (Fin.castAdd (n + F_inner) zj)
                    rw [Function.comp_apply, embInner_phase, bitJoin, Fin.addCases_left] at hj
                    rw [hj]
                    dsimp only [target, stepFieldTargetBits]
                    rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                      bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                      bitJoin, Fin.addCases_left]
                  · have hj := congrFun h1 (Fin.natAdd (freqQubits n L) (Fin.castAdd F_inner aj))
                    rw [Function.comp_apply, embInner_port, bitJoin, Fin.addCases_right,
                      bitJoin, Fin.addCases_left] at hj
                    rw [hj]
                    dsimp only [target, stepFieldTargetBits]
                    rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                      bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                      bitJoin, Fin.addCases_right]
                · have hnot : Fin.natAdd n (Fin.castAdd F_inner
                      (Fin.natAdd (encHighBits L) (Fin.natAdd (freqQubits n L + n) fl))) ∉
                      Set.range (embInner n L F_inner) := by
                    rintro ⟨u, hu⟩
                    refine Fin.addCases (fun zj hz => ?_) (fun nf hnf => ?_) u hu
                    · rw [embInner_phase] at hz
                      have hv := congrArg Fin.val hz; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                      have := zj.isLt; omega
                    · refine Fin.addCases (fun aj ha => ?_) (fun fj hf => ?_) nf hnf
                      · rw [embInner_port] at ha
                        have hv := congrArg Fin.val ha; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                        have := aj.isLt; omega
                      · rw [embInner_fresh] at hf
                        have hv := congrArg Fin.val hf; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                        dsimp only [fieldFreshWires] at hv
                        have := fl.isLt; omega
                  rw [h2 _ hnot]
                  dsimp only [fixedInner, target, stepFieldTargetBits]
                  rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                    bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right, decide_eq_true_eq]
                  simp only [Fin.val_natAdd, Fin.val_castAdd]
                  dsimp only [fieldFreshWires]
                  have := fl.isLt; omega
            · have hj := congrFun h1 (Fin.natAdd (freqQubits n L) (Fin.natAdd n fj))
              rw [Function.comp_apply, embInner_fresh, bitJoin, Fin.addCases_right,
                bitJoin, Fin.addCases_right] at hj
              rw [hj]
              dsimp only [target, stepFieldTargetBits]
              rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
        · intro hout; subst hout
          constructor
          · ext u
            refine Fin.addCases (fun zj => ?_) (fun nf => ?_) u
            · rw [Function.comp_apply, embInner_phase, bitJoin, Fin.addCases_left]
              dsimp only [target, stepFieldTargetBits]
              rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                bitJoin, Fin.addCases_left]
            · refine Fin.addCases (fun aj => ?_) (fun fj => ?_) nf
              · rw [Function.comp_apply, embInner_port, bitJoin, Fin.addCases_right,
                  bitJoin, Fin.addCases_left]
                dsimp only [target, stepFieldTargetBits]
                rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                  bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                  bitJoin, Fin.addCases_right]
              · rw [Function.comp_apply, embInner_fresh, bitJoin, Fin.addCases_right,
                  bitJoin, Fin.addCases_right]
                dsimp only [target, stepFieldTargetBits]
                rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
          · intro idx hnot
            refine Fin.addCases (fun i0 h0 => ?_) (fun rest1 h1 => ?_) idx hnot
            · dsimp only [fixedInner, target, stepFieldTargetBits]
              rw [bitJoin, Fin.addCases_left, eq_comm, decide_eq_false_iff_not]
              simp only [Fin.val_castAdd]
              have := i0.isLt; omega
            · refine Fin.addCases (fun r_enc h2 => ?_) (fun fj h2 => ?_) rest1 h1
              · refine Fin.addCases (fun hbit h3 => ?_) (fun r_wf h3 => ?_) r_enc h2
                · dsimp only [fixedInner, target, stepFieldTargetBits]
                  rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                    bitJoin, Fin.addCases_left, eq_comm, decide_eq_false_iff_not]
                  simp only [Fin.val_natAdd, Fin.val_castAdd]
                  have := hbit.isLt; omega
                · refine Fin.addCases (fun r_za h4 => ?_) (fun fl _ => ?_) r_wf h3
                  · refine Fin.addCases (fun zj h5 => ?_) (fun aj h5 => ?_) r_za h4
                    · exfalso; exact h5 ⟨Fin.castAdd (n + F_inner) zj, embInner_phase n L F_inner zj⟩
                    · exfalso; exact h5 ⟨Fin.natAdd (freqQubits n L) (Fin.castAdd F_inner aj),
                        embInner_port n L F_inner aj⟩
                  · dsimp only [fixedInner, target, stepFieldTargetBits]
                    rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left,
                      bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right,
                      eq_comm, decide_eq_true_eq]
                    simp only [Fin.val_natAdd, Fin.val_castAdd]
                    dsimp only [fieldFreshWires]
                    have := fl.isLt; omega
              · exfalso; exact h2 ⟨Fin.natAdd (freqQubits n L) (Fin.natAdd n fj),
                  embInner_fresh n L F_inner fj⟩
      by_cases hcond : out = target
      · rw [if_pos (hiff.mpr hcond), if_pos hcond]
      · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
    · intro x _ hx; simp [ctrlTaskEmbed, hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hRHS : (wirePadIso (embField n L F_inner) (fun _ => false) *
      fieldOutputEmbed n k L hk) out p = if out = target then 1 else 0 := by
    rw [Matrix.mul_apply]
    let outF : BitString (fieldTotalWires n L) :=
      bitJoin (fun _ : Fin n => false)
        (bitJoin (fun _ : Fin (encHighBits L) => false)
          (bitJoin (bitJoin p.1 (natToBitString n p.2.val)) (fun _ : Fin 2 => true)))
    rw [Finset.sum_eq_single outF]
    · simp only [fieldOutputEmbed, Matrix.of_apply, wirePadIso]
      rw [if_pos rfl, mul_one]
      have hiff : (out ∘ embField n L F_inner = outF ∧
          ∀ idx, idx ∉ Set.range (embField n L F_inner) → out idx = false) ↔
          out = target := by
        constructor
        · rintro ⟨h1, h2⟩
          ext idx
          refine Fin.addCases (fun i0 => ?_) (fun rest1 => ?_) idx
          · have hj := congrFun h1 (Fin.castAdd (fieldFreshWires n L) i0)
            rw [Function.comp_apply, embField_left] at hj
            dsimp only [outF] at hj
            rw [bitJoin, Fin.addCases_left] at hj
            rw [hj]; dsimp only [target, stepFieldTargetBits]
            rw [bitJoin, Fin.addCases_left]
          · refine Fin.addCases (fun r_enc => ?_) (fun fj => ?_) rest1
            · have hj := congrFun h1 (Fin.natAdd n r_enc)
              rw [Function.comp_apply, embField_right] at hj
              dsimp only [outF] at hj
              rw [bitJoin, Fin.addCases_right] at hj
              rw [hj]; dsimp only [target, stepFieldTargetBits]
              symm
              rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left]
            · have hnot : Fin.natAdd n (Fin.natAdd (fieldFreshWires n L) fj) ∉
                  Set.range (embField n L F_inner) := by
                rintro ⟨u, hu⟩
                refine Fin.addCases (fun a ha => ?_) (fun b hb => ?_) u hu
                · rw [embField_left] at ha
                  have hv := congrArg Fin.val ha; simp only [Fin.val_castAdd, Fin.val_natAdd] at hv
                  have := a.isLt; omega
                · rw [embField_right] at hb
                  have hv := congrArg Fin.val hb; simp only [Fin.val_natAdd, Fin.val_castAdd] at hv
                  have := b.isLt; omega
              rw [h2 _ hnot]; dsimp only [target, stepFieldTargetBits]
              rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
        · intro hout; subst hout
          constructor
          · ext u
            refine Fin.addCases (fun i0 => ?_) (fun r_enc => ?_) u
            · rw [Function.comp_apply, embField_left]
              dsimp only [outF, target, stepFieldTargetBits]
              rw [bitJoin, Fin.addCases_left, bitJoin, Fin.addCases_left]
            · rw [Function.comp_apply, embField_right]
              dsimp only [outF, target, stepFieldTargetBits]
              conv_lhs => rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_left]
              conv_rhs => rw [bitJoin, Fin.addCases_right]
          · intro idx hnot
            refine Fin.addCases (fun i0 h0 => ?_) (fun rest1 h1 => ?_) idx hnot
            · exfalso; exact h0 ⟨Fin.castAdd (fieldFreshWires n L) i0, embField_left n L F_inner i0⟩
            · refine Fin.addCases (fun r_enc h2 => ?_) (fun fj _ => ?_) rest1 h1
              · exfalso; exact h2 ⟨Fin.natAdd n r_enc, embField_right n L F_inner r_enc⟩
              · dsimp only [target, stepFieldTargetBits]
                rw [bitJoin, Fin.addCases_right, bitJoin, Fin.addCases_right]
      by_cases hcond : out = target
      · rw [if_pos (hiff.mpr hcond), if_pos hcond]
      · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
    · intro x _ hx; simp [fieldOutputEmbed, hx, outF]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hLHS, hRHS]

/-- Operator norm bound for a controlled slot circuit approximating a block-diagonal target. -/
lemma l2_opNorm_ctrlSlotCircuit_sub_blockDiag {n k L F_inner : ℕ} (hk : k ≤ 2 ^ n)
    (skel : SlotSkeleton (n + F_inner))
    (F_fam : PhaseLabel n L → Filling skel)
    (U_fam : PhaseLabel n L → Matrix (Fin k) (Fin k) ℂ)
    {δ : ℝ} (hδ : 0 ≤ δ)
    (hbound : ∀ z : PhaseLabel n L,
      ‖slotCircuitMatrix (fillSkeleton skel (F_fam z)) * taskEmbed n k F_inner hk -
        taskEmbed n k F_inner hk * U_fam z‖ ≤ δ) :
    ‖slotCircuitMatrix (ctrlSlotCircuit skel F_fam) * ctrlTaskEmbed n k L F_inner hk -
      ctrlTaskEmbed n k L F_inner hk *
        (Matrix.of fun (p q : PhaseLabel n L × Fin k) => if p.1 = q.1 then U_fam p.1 p.2 q.2 else 0)‖ ≤ δ := by
  classical
  let M_ctrl : Matrix (PhaseLabel n L × Fin k) (PhaseLabel n L × Fin k) ℂ :=
    Matrix.of fun p q => if p.1 = q.1 then U_fam p.1 p.2 q.2 else 0
  let D := slotCircuitMatrix (ctrlSlotCircuit skel F_fam) * ctrlTaskEmbed n k L F_inner hk -
    ctrlTaskEmbed n k L F_inner hk * M_ctrl
  have hD_entry : ∀ (z z' : PhaseLabel n L) (y : BitString (n + F_inner)) (a : Fin k),
      D (bitJoin z y) (z', a) =
        if z = z' then
          (slotCircuitMatrix (fillSkeleton skel (F_fam z)) * taskEmbed n k F_inner hk -
            taskEmbed n k F_inner hk * U_fam z) y a
        else 0 := by
    intro z z' y a
    dsimp only [D]
    rw [Matrix.sub_apply, Matrix.mul_apply, Matrix.mul_apply]
    have h1 : (∑ x : BitString (freqQubits n L + (n + F_inner)),
        slotCircuitMatrix (ctrlSlotCircuit skel F_fam) (bitJoin z y) x *
          ctrlTaskEmbed n k L F_inner hk x (z', a)) =
        if z = z' then
          (slotCircuitMatrix (fillSkeleton skel (F_fam z)) * taskEmbed n k F_inner hk) y a
        else 0 := by
      rw [Finset.sum_eq_single
        (bitJoin z' (bitJoin (natToBitString n a.val) (fun _ : Fin F_inner => false)))]
      · simp only [ctrlTaskEmbed, Matrix.of_apply, ↓reduceIte, mul_one,
          slotCircuitMatrix_ctrlSlotCircuit]
        split_ifs with hz
        · rw [Matrix.mul_apply]
          rw [Finset.sum_eq_single (bitJoin (natToBitString n a.val) (fun _ : Fin F_inner => false))]
          · simp [taskEmbed]
          · intro u _ hu; simp [taskEmbed, hu]
          · intro h; exact absurd (Finset.mem_univ _) h
        · rfl
      · intro x _ hx; simp [ctrlTaskEmbed, hx]
      · intro h; exact absurd (Finset.mem_univ _) h
    have h2 : (∑ q : PhaseLabel n L × Fin k,
        ctrlTaskEmbed n k L F_inner hk (bitJoin z y) q * M_ctrl q (z', a)) =
        if z = z' then
          (taskEmbed n k F_inner hk * U_fam z) y a
        else 0 := by
      rw [Fintype.sum_prod_type]
      rw [Finset.sum_eq_single z]
      · by_cases hz : z = z'
        · subst hz
          rw [if_pos rfl, Matrix.mul_apply]
          refine Finset.sum_congr rfl fun b _ => ?_
          simp only [ctrlTaskEmbed, taskEmbed, M_ctrl, Matrix.of_apply, ↓reduceIte, bitJoin_eq_iff,
            true_and]
        · rw [if_neg hz]
          refine Finset.sum_eq_zero fun b _ => ?_
          simp [M_ctrl, hz]
      · intro w _ hw
        refine Finset.sum_eq_zero fun b _ => ?_
        have hne : bitJoin z y ≠ bitJoin w (bitJoin (natToBitString n b.val) (fun _ => false)) := by
          intro h; exact hw (bitJoin_eq_iff.mp h).1.symm
        simp [ctrlTaskEmbed, hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [h1, h2]
    split_ifs <;> simp
  rw [l2_opNorm_le_iff hδ]
  intro x
  have hsum_out :
      (∑ out : BitString (freqQubits n L + (n + F_inner)), ‖(D *ᵥ x) out‖ ^ 2) =
      ∑ z : PhaseLabel n L, ∑ y : BitString (n + F_inner),
        ‖((slotCircuitMatrix (fillSkeleton skel (F_fam z)) * taskEmbed n k F_inner hk -
          taskEmbed n k F_inner hk * U_fam z) *ᵥ (fun a => x (z, a))) y‖ ^ 2 := by
    rw [← Fintype.sum_equiv (bitSplitEquiv (freqQubits n L) (n + F_inner)).symm
      (fun p => ‖(D *ᵥ x) (bitJoin p.1 p.2)‖ ^ 2) (fun out => ‖(D *ᵥ x) out‖ ^ 2)
      (fun _ => rfl)]
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun z _ => Finset.sum_congr rfl fun y _ => ?_
    congr 2
    simp only [Matrix.mulVec, dotProduct, Fintype.sum_prod_type]
    rw [Finset.sum_eq_single z]
    · refine Finset.sum_congr rfl fun a _ => ?_
      rw [hD_entry z z y a, if_pos rfl]
    · intro z' _ hz'
      refine Finset.sum_eq_zero fun a _ => ?_
      rw [hD_entry z z' y a, if_neg hz'.symm, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hsum_out, Fintype.sum_prod_type, Finset.mul_sum]
  refine Finset.sum_le_sum fun z _ => ?_
  exact (l2_opNorm_le_iff hδ).mp (hbound z) (fun a => x (z, a))

lemma wirePadIso_finCongr_mul_taskEmbed {n d w1 w2 : ℕ} (hw : w1 = w2) (hd : d ≤ 2 ^ n) :
    wirePadIso (finCongr (congrArg (n + ·) hw)).toEmbedding (fun _ => false) *
        taskEmbed n d w1 hd =
      taskEmbed n d w2 hd := by
  subst hw
  classical
  ext out i
  rw [Matrix.mul_apply]
  rw [Finset.sum_eq_single (bitJoin (natToBitString n i.val) (fun _ => false))]
  · simp only [taskEmbed, Matrix.of_apply, ↓reduceIte, mul_one, wirePadIso]
    have hsurj : ∀ k : Fin (n + w1), k ∈ Set.range (finCongr (rfl : n + w1 = n + w1)).toEmbedding :=
      fun k => ⟨k, rfl⟩
    have hcomp : out ∘ (finCongr (rfl : n + w1 = n + w1)).toEmbedding = out := by
      ext k; rfl
    rw [hcomp]
    have hiff : (out = bitJoin (natToBitString n i.val) (fun _ => false) ∧
        ∀ k, k ∉ Set.range (finCongr (rfl : n + w1 = n + w1)).toEmbedding → out k = false) ↔
        out = bitJoin (natToBitString n i.val) (fun _ => false) :=
      ⟨fun h => h.1, fun h => ⟨h, fun k hk => absurd (hsurj k) hk⟩⟩
    by_cases hcond : out = bitJoin (natToBitString n i.val) (fun _ => false)
    · rw [if_pos (hiff.mpr hcond), if_pos hcond]
    · rw [if_neg (mt hiff.mp hcond), if_neg hcond]
  · intro x _ hx; simp [taskEmbed, hx]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma reindex_eq_reindexUnitaryMat_conj {d1 d2 : ℕ} (e : Fin d1 ≃ Fin d2)
    (M : Matrix (Fin d1) (Fin d1) ℂ) :
    Matrix.reindex e e M = reindexUnitaryMat e * M * (reindexUnitaryMat e)ᴴ := by
  classical
  ext a b
  rw [Matrix.reindex_apply, Matrix.submatrix_apply, Matrix.mul_apply]
  rw [Finset.sum_eq_single (e.symm b)]
  · rw [Matrix.mul_apply, Finset.sum_eq_single (e.symm a)]
    · simp [reindexUnitaryMat]
    · intro x _ hx
      have hne : a ≠ e x := fun h => hx (by rw [h, Equiv.symm_apply_apply])
      simp [reindexUnitaryMat, hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro y _ hy
    have hne : b ≠ e y := fun h => hy (by rw [h, Equiv.symm_apply_apply])
    simp [reindexUnitaryMat, hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma taskEmbed_mul_reindexUnitaryMat {n d1 d2 w : ℕ} (h12 : d1 = d2)
    (hd1 : d1 ≤ 2 ^ n) (hd2 : d2 ≤ 2 ^ n) :
    taskEmbed n d2 w hd2 * reindexUnitaryMat (finCongr h12) = taskEmbed n d1 w hd1 := by
  classical
  ext out j
  rw [Matrix.mul_apply]
  rw [Finset.sum_eq_single (finCongr h12 j)]
  · simp [taskEmbed, reindexUnitaryMat]
  · intro i _ hi
    simp only [reindexUnitaryMat, Matrix.of_apply, if_neg hi, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma reindex_mem_unitaryGroup {α β : Type*} [Fintype α] [Fintype β]
    [DecidableEq α] [DecidableEq β] (e : α ≃ β) (U : Matrix.unitaryGroup α ℂ) :
    Matrix.reindex e e (U : Matrix α α ℂ) ∈ Matrix.unitaryGroup β ℂ := by
  rw [Matrix.mem_unitaryGroup_iff, Matrix.star_eq_conjTranspose]
  have hUU : (U : Matrix α α ℂ) * (U : Matrix α α ℂ)ᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp U.2
  ext i j
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.reindex_apply,
    Matrix.submatrix_apply, Matrix.one_apply]
  rw [Fintype.sum_equiv e.symm
    (fun k => (U : Matrix α α ℂ) (e.symm i) (e.symm k) * star ((U : Matrix α α ℂ) (e.symm j) (e.symm k)))
    (fun x => (U : Matrix α α ℂ) (e.symm i) x * star ((U : Matrix α α ℂ) (e.symm j) x))
    (fun _ => rfl)]
  have h1 := congrFun (congrFun hUU (e.symm i)) (e.symm j)
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at h1
  rw [h1]
  by_cases hij : i = j
  · subst hij; simp
  · have hne : e.symm i ≠ e.symm j := fun h => hij (e.symm.injective h)
    simp [hij, hne]

/-! ### Part 4: Algebraic recursion error lemma and main theorem (OpenAI Lemma 6.1) -/

/-- Pure matrix-algebraic form of the 4-term triangle inequality in OpenAI Lemma 6.1,
    kept completely abstract over the step unitaries to avoid unfolding `synthSkel`. -/
lemma step_recursion_norm_bound {W d k s : ℕ} {P : Type*} [Fintype P] [DecidableEq P]
    (e_ks : Fin d ≃ Fin (k + s))
    (M_PL M_PR M_UE M_UR M_C : Matrix (BitString W) (BitString W) ℂ)
    (hPL_u : M_PL ∈ Matrix.unitaryGroup (BitString W) ℂ)
    (hUR_u : M_UR ∈ Matrix.unitaryGroup (BitString W) ℂ)
    (hC_u : M_C ∈ Matrix.unitaryGroup (BitString W) ℂ)
    (U PL PR : Matrix.unitaryGroup (Fin d) ℂ)
    (V_ks : Matrix.unitaryGroup (Fin (k + s)) ℂ)
    (ι_d : Matrix (BitString W) (Fin d) ℂ)
    (ι_ks : Matrix (BitString W) (Fin (k + s)) ℂ)
    (J_step : Matrix (BitString W) P ℂ)
    (E_ph R_ph : Matrix P (Fin (k + s)) ℂ)
    (F_bd : Matrix P P ℂ)
    (hPL_act : M_PL * ι_d = ι_d * (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ)
    (hPR_act : M_PR * ι_d = ι_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ)
    (hι_ks : ι_d = ι_ks * reindexUnitaryMat e_ks)
    (hV_ks : (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) =
      Matrix.reindex e_ks e_ks
        ((PL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) *
          (PR : Matrix (Fin d) (Fin d) ℂ)))
    (hJ_iso : J_stepᴴ * J_step = 1)
    (hE_le : ‖E_ph‖ ≤ 1)
    {ε1 ε2 ε3 ε4 : ℝ} (hε2_nn : 0 ≤ ε2)
    (h1 : ‖M_UE * ι_ks - J_step * E_ph‖ ≤ ε1)
    (h2 : ‖M_C * J_step - J_step * F_bd‖ ≤ ε2)
    (h3 : ‖F_bd * E_ph - R_ph * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ ≤ ε3)
    (h4 : ‖M_UR * ι_ks - J_step * R_ph‖ ≤ ε4) :
    ‖(M_PL * (M_URᴴ * M_C * M_UE) * M_PR) * ι_d - ι_d * (U : Matrix (Fin d) (Fin d) ℂ)‖ ≤
      ε1 + ε2 + ε3 + ε4 := by
  let W_step := M_URᴴ * M_C * M_UE
  let V_d : Matrix (Fin d) (Fin d) ℂ :=
    (PL : Matrix (Fin d) (Fin d) ℂ) * (U : Matrix (Fin d) (Fin d) ℂ) * (PR : Matrix (Fin d) (Fin d) ℂ)
  -- 1. Unwrap `M_PL` on the left and `PRᴴ` on the right
  have hunwrap :
      ‖(M_PL * W_step * M_PR) * ι_d - ι_d * (U : Matrix (Fin d) (Fin d) ℂ)‖ =
      ‖W_step * ι_d - ι_d * V_d‖ := by
    have hPL_U : (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ * (PL : Matrix (Fin d) (Fin d) ℂ) = 1 := by
      simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp PL.2
    have hPR_U : (PR : Matrix (Fin d) (Fin d) ℂ) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ = 1 := by
      simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp PR.2
    have hL : (M_PL * W_step * M_PR) * ι_d =
        M_PL * (W_step * ι_d) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
      calc (M_PL * W_step * M_PR) * ι_d
          = M_PL * W_step * (M_PR * ι_d) := by simp [Matrix.mul_assoc]
        _ = M_PL * W_step * (ι_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ) := by rw [hPR_act]
        _ = M_PL * (W_step * ι_d) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by simp [Matrix.mul_assoc]
    have hR : ι_d * (U : Matrix (Fin d) (Fin d) ℂ) =
        M_PL * (ι_d * V_d) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
      calc ι_d * (U : Matrix (Fin d) (Fin d) ℂ)
          = ι_d * (((PL : Matrix (Fin d) (Fin d) ℂ)ᴴ * (PL : Matrix (Fin d) (Fin d) ℂ)) *
              (U : Matrix (Fin d) (Fin d) ℂ) *
              ((PR : Matrix (Fin d) (Fin d) ℂ) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ)) := by
              rw [hPL_U, hPR_U, Matrix.one_mul, Matrix.mul_one]
        _ = (ι_d * (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ) * V_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
              simp [V_d, Matrix.mul_assoc]
        _ = (M_PL * ι_d) * V_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by rw [hPL_act]
        _ = M_PL * (ι_d * V_d) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by simp [Matrix.mul_assoc]
    have hEq : (M_PL * W_step * M_PR) * ι_d - ι_d * (U : Matrix (Fin d) (Fin d) ℂ) =
        M_PL * (W_step * ι_d - ι_d * V_d) * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
      rw [hL, hR, Matrix.mul_sub, Matrix.sub_mul]
    rw [hEq, ← Matrix.star_eq_conjTranspose,
      l2_opNorm_mul_unitary_right _ (Unitary.star_mem PR.2),
      l2_opNorm_mul_unitary_left hPL_u]
  -- 2. Reindex from `Fin d` to `Fin (k + s)`
  have hreindex :
      ‖W_step * ι_d - ι_d * V_d‖ =
      ‖W_step * ι_ks - ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ := by
    have hV_eq : (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ) * reindexUnitaryMat e_ks =
        reindexUnitaryMat e_ks * V_d := by
      rw [hV_ks, reindex_eq_reindexUnitaryMat_conj, Matrix.mul_assoc, Matrix.mul_assoc,
        reindexUnitaryMat_conjTranspose_mul, Matrix.mul_one, ← Matrix.mul_assoc]
    have hEq : W_step * ι_d - ι_d * V_d =
        (W_step * ι_ks - ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)) *
          reindexUnitaryMat e_ks := by
      calc W_step * ι_d - ι_d * V_d
          = W_step * (ι_ks * reindexUnitaryMat e_ks) - (ι_ks * reindexUnitaryMat e_ks) * V_d := by
              rw [hι_ks]
        _ = (W_step * ι_ks) * reindexUnitaryMat e_ks - ι_ks * (reindexUnitaryMat e_ks * V_d) := by
              rw [Matrix.mul_assoc W_step, Matrix.mul_assoc ι_ks]
        _ = (W_step * ι_ks) * reindexUnitaryMat e_ks -
              (ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)) * reindexUnitaryMat e_ks := by
              rw [← hV_eq, ← Matrix.mul_assoc]
        _ = (W_step * ι_ks - ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)) *
              reindexUnitaryMat e_ks := (Matrix.sub_mul _ _ _).symm
    rw [hEq, l2_opNorm_mul_reindexUnitaryMat_right]
  -- 3. Multiply on the left by unitary `M_UR`
  have hUR_mul : M_UR * M_URᴴ = 1 := by
    simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff.mp hUR_u
  have hleft_UR :
      ‖W_step * ι_ks - ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ =
      ‖M_C * (M_UE * ι_ks) - M_UR * ι_ks * (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)‖ := by
    rw [← l2_opNorm_mul_unitary_left hUR_u]
    congr 1
    rw [Matrix.mul_sub]
    dsimp only [W_step]
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, ← Matrix.mul_assoc, hUR_mul,
      Matrix.one_mul, Matrix.mul_assoc, Matrix.mul_assoc]
  rw [hunwrap, hreindex, hleft_UR]
  -- 4. Four-term telescope + triangle inequality
  let Vm := (V_ks : Matrix (Fin (k + s)) (Fin (k + s)) ℂ)
  let T1 := M_C * (M_UE * ι_ks - J_step * E_ph)
  let T2 := (M_C * J_step - J_step * F_bd) * E_ph
  let T3 := J_step * (F_bd * E_ph - R_ph * Vm)
  let T4 := -((M_UR * ι_ks - J_step * R_ph) * Vm)
  have hdecomp : M_C * (M_UE * ι_ks) - M_UR * ι_ks * Vm = T1 + T2 + T3 + T4 := by
    simp only [T1, T2, T3, T4, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
    abel
  have hT1 : ‖T1‖ ≤ ε1 := by
    dsimp only [T1]; rw [l2_opNorm_mul_unitary_left hC_u]; exact h1
  have hT2 : ‖T2‖ ≤ ε2 := by
    dsimp only [T2]
    calc ‖(M_C * J_step - J_step * F_bd) * E_ph‖
        ≤ ‖M_C * J_step - J_step * F_bd‖ * ‖E_ph‖ := Matrix.l2_opNorm_mul _ _
      _ ≤ ε2 * 1 := mul_le_mul h2 hE_le (norm_nonneg _) hε2_nn
      _ = ε2 := mul_one _
  have hT3 : ‖T3‖ ≤ ε3 := by
    dsimp only [T3]; rw [l2_opNorm_isometry_mul_left hJ_iso]; exact h3
  have hT4 : ‖T4‖ ≤ ε4 := by
    dsimp only [T4]; rw [norm_neg, l2_opNorm_mul_unitary_right _ V_ks.2]; exact h4
  rw [hdecomp]
  calc ‖T1 + T2 + T3 + T4‖ ≤ ‖T1 + T2 + T3‖ + ‖T4‖ := norm_add_le _ _
    _ ≤ (‖T1 + T2‖ + ‖T3‖) + ‖T4‖ := by linarith [norm_add_le (T1 + T2) T3]
    _ ≤ (‖T1‖ + ‖T2‖ + ‖T3‖) + ‖T4‖ := by linarith [norm_add_le T1 T2]
    _ ≤ ε1 + ε2 + ε3 + ε4 := by linarith

/-- Base case (`d = 1`) over an abstract workspace size `w` and skeleton `skel` (keeps `recFresh`
    and `synthSkel` completely opaque to kernel matrix typechecking). -/
lemma exists_synthSkel_filling_base_aux (n d w : ℕ) (hn : 0 < n)
    (hd1 : 1 ≤ d) (hle1 : d ≤ 1) (hd : d ≤ 2 ^ n)
    (skel : SlotSkeleton (n + w)) (hskel_eq : skel = [Fin.castAdd w ⟨0, hn⟩])
    (U : Matrix.unitaryGroup (Fin d) ℂ) (B : ℝ) (hB : 0 ≤ B) :
    ∃ F : Filling skel,
      ‖slotCircuitMatrix (fillSkeleton skel F) * taskEmbed n d w hd -
        taskEmbed n d w hd * (U : Matrix (Fin d) (Fin d) ℂ)‖ ≤ B := by
  have hd_eq : d = 1 := by omega
  have hU_entry : ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ ⟨0, by omega⟩‖ = 1 := by
    have hUU : (U : Matrix (Fin d) (Fin d) ℂ)ᴴ * (U : Matrix (Fin d) (Fin d) ℂ) = 1 := by
      simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp U.2
    have h00 := congrFun (congrFun hUU ⟨0, by omega⟩) ⟨0, by omega⟩
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, ↓reduceIte] at h00
    rw [Finset.sum_eq_single ⟨0, by omega⟩] at h00
    · have hnsq : ((‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ ⟨0, by omega⟩‖ ^ 2 : ℝ) : ℂ) = 1 := by
        rw [Complex.ofReal_pow, ← Complex.conj_mul']
        simpa [Complex.star_def] using h00
      have hsq1 : ‖(U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ ⟨0, by omega⟩‖ ^ 2 = 1 :=
        Complex.ofReal_injective (by simpa using hnsq)
      nlinarith [norm_nonneg ((U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ ⟨0, by omega⟩)]
    · intro x _ hx; exact absurd (Fin.ext (by have := x.isLt; omega)) hx
    · intro h; exact absurd (Finset.mem_univ _) h
  let α : ℂ := (U : Matrix (Fin d) (Fin d) ℂ) ⟨0, by omega⟩ ⟨0, by omega⟩
  let s0 : Slot (n + w) :=
    (Fin.castAdd w ⟨0, hn⟩, fun _ => diagUnitary2 α α hU_entry hU_entry)
  have hskel : slotSkeleton [s0] = skel := by rw [hskel_eq]; rfl
  obtain ⟨F, hF⟩ := exists_filling_of_slotSkeleton_eq hskel
  refine ⟨F, ?_⟩
  rw [hF]
  have hmat : slotCircuitMatrix [s0] = α • (1 : QubitMatrix (n + w)) := by
    ext out inp
    simp only [slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul,
      Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, slotMatrix, s0, diagUnitary2,
      Matrix.diagonal_apply]
    by_cases heq : out = inp
    · subst heq; simp
    · rw [if_neg heq, mul_zero]
      by_cases hall : ∀ j : Fin (n + w), j ≠ Fin.castAdd w ⟨0, hn⟩ → out j = inp j
      · rw [if_pos hall]
        have hbit : out (Fin.castAdd w ⟨0, hn⟩) ≠ inp (Fin.castAdd w ⟨0, hn⟩) := by
          intro h0; apply heq; ext j
          by_cases hj : j = Fin.castAdd w ⟨0, hn⟩
          · subst hj; exact h0
          · exact hall j hj
        rw [if_neg hbit]
      · rw [if_neg hall]
  have hU_eq : (U : Matrix (Fin d) (Fin d) ℂ) = α • (1 : Matrix (Fin d) (Fin d) ℂ) := by
    ext i j
    have hi : i = ⟨0, by omega⟩ := Fin.ext (by have := i.isLt; omega)
    have hj : j = ⟨0, by omega⟩ := Fin.ext (by have := j.isLt; omega)
    subst hi; subst hj; simp [α]
  rw [hmat, hU_eq, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.mul_one,
    sub_self, norm_zero]
  exact hB

/-- Abstract inductive step (`d ≥ 2`) parameterized over plain `L, F_inner, F_tot : ℕ` and
    skeletons `skel_inner, skel_tot`, keeping `recFresh`, `L_trunc`, and `synthSkel` opaque. -/
lemma exists_synthSkel_filling_step_aux {n d L F_inner F_tot : ℕ}
    (hn : 0 < n) (hd2 : 2 ≤ d) (hd : d ≤ 2 ^ n) (hL1 : 1 ≤ L)
    (hF_eq : fieldFreshWires n L + F_inner = F_tot)
    (skel_inner : SlotSkeleton (n + F_inner))
    (skel_tot : SlotSkeleton (n + F_tot))
    (hskel_tot : skel_tot =
      ((rightPrepSkeleton n d hn hd).reverse.map (embPrep n L F_inner) ++
       (fieldEncoderSkeleton n L).map (embField n L F_inner) ++
       (skel_inner.map (Fin.natAdd (freqQubits n L))).map (embInner n L F_inner) ++
       (fieldEncoderSkeleton n L).reverse.map (embField n L F_inner) ++
       (leftPrepSkeleton n d hn hd).reverse.map (embPrep n L F_inner)).map
        (finCongr (congrArg (n + ·) hF_eq)).toEmbedding)
    (U : Matrix.unitaryGroup (Fin d) ℂ)
    {δ_k : ℝ} (hδ_nn : 0 ≤ δ_k)
    (hIH : ∀ V : Matrix.unitaryGroup (Fin (d - stepSize n d)) ℂ,
      ∃ F : Filling skel_inner,
        ‖slotCircuitMatrix (fillSkeleton skel_inner F) *
            taskEmbed n (d - stepSize n d) F_inner (le_trans (Nat.sub_le d _) hd) -
          taskEmbed n (d - stepSize n d) F_inner (le_trans (Nat.sub_le d _) hd) *
            (V : Matrix (Fin (d - stepSize n d)) (Fin (d - stepSize n d)) ℂ)‖ ≤ δ_k) :
    ∃ F : Filling skel_tot,
      ‖slotCircuitMatrix (fillSkeleton skel_tot F) * taskEmbed n d F_tot hd -
        taskEmbed n d F_tot hd * (U : Matrix (Fin d) (Fin d) ℂ)‖ ≤
        δ_k + 18 * ((3 : ℝ) / 4) ^ L := by
  have hs_lt : stepSize n d < d := stepSize_lt hd2
  have hks : (d - stepSize n d) + stepSize n d = d := by omega
  have hks_le : (d - stepSize n d) + stepSize n d ≤ 2 ^ n := by omega
  have hk_le : d - stepSize n d ≤ 2 ^ n := le_trans (Nat.sub_le d _) hd
  -- Step 1: Proposition 3.2
  obtain ⟨PL, PR, FL, FR, hPL_impl, hPR_impl, hblockD⟩ :=
    exists_contracting_block_prep hn hd2 hd U
  let e_ks : Fin d ≃ Fin ((d - stepSize n d) + stepSize n d) := finCongr hks.symm
  let V_d : Matrix.unitaryGroup (Fin d) ℂ := PL * U * PR
  let V_ks : Matrix.unitaryGroup (Fin ((d - stepSize n d) + stepSize n d)) ℂ :=
    ⟨Matrix.reindex e_ks e_ks (V_d : Matrix (Fin d) (Fin d) ℂ),
      reindex_mem_unitaryGroup e_ks V_d⟩
  have hD_le : ‖blockD (V_ks : Matrix (Fin ((d - stepSize n d) + stepSize n d))
      (Fin ((d - stepSize n d) + stepSize n d)) ℂ)‖ ≤ (3 : ℝ) / 4 := hblockD
  -- Step 2: Apply IH for every phase label
  choose F_inner_fam hF_inner_fam using fun z : PhaseLabel n L =>
    hIH (transferUnitary (n := n) (L := L) V_ks hD_le (by norm_num) z)
  -- Step 3: Proposition 5.2
  obtain ⟨FE, FR_enc, hFE_err, hFR_err⟩ :=
    exists_field_encoder_fillings hL1 hks_le V_ks
      (by norm_num : (0 : ℝ) ≤ (3 : ℝ) / 4) (by norm_num : (3 : ℝ) / 4 < 1) hD_le
  -- Step 4: Assemble 5-stage circuit
  let cL_small := fillSkeleton (leftPrepSkeleton n d hn hd) FL
  let cR_small := fillSkeleton (rightPrepSkeleton n d hn hd) FR
  let cUE_small := fillSkeleton (fieldEncoderSkeleton n L) FE
  let cUR_small := fillSkeleton (fieldEncoderSkeleton n L) FR_enc
  let cInner_small := ctrlSlotCircuit skel_inner F_inner_fam
  let c_PR_inv := embedSlotCircuit (embPrep n L F_inner) (adjointSlotCircuit cR_small)
  let c_UE := embedSlotCircuit (embField n L F_inner) cUE_small
  let c_Inner := embedSlotCircuit (embInner n L F_inner) cInner_small
  let c_UR_inv := embedSlotCircuit (embField n L F_inner) (adjointSlotCircuit cUR_small)
  let c_PL_inv := embedSlotCircuit (embPrep n L F_inner) (adjointSlotCircuit cL_small)
  let c_step := c_PR_inv ++ c_UE ++ c_Inner ++ c_UR_inv ++ c_PL_inv
  let eCast := (finCongr (congrArg (n + ·) hF_eq)).toEmbedding
  let c_full := embedSlotCircuit eCast c_step
  have hskel : slotSkeleton c_full = skel_tot := by
    rw [hskel_tot]
    simp only [c_full, c_step, c_PR_inv, c_UE, c_Inner, c_UR_inv, c_PL_inv,
      cL_small, cR_small, cUE_small, cUR_small, cInner_small, eCast,
      slotSkeleton_embedSlotCircuit, slotSkeleton_append, slotSkeleton_adjoint,
      slotSkeleton_fillSkeleton, slotSkeleton_ctrlSlotCircuit]
  obtain ⟨F_full, hF_full⟩ := exists_filling_of_slotSkeleton_eq hskel
  refine ⟨F_full, ?_⟩
  rw [hF_full]
  -- Step 5: Drop `eCast`
  have hcast_iso :
      wirePadIso eCast (fun _ => false) * taskEmbed n d (fieldFreshWires n L + F_inner) hd =
        taskEmbed n d F_tot hd :=
    wirePadIso_finCongr_mul_taskEmbed hF_eq hd
  have hdrop_cast :
      ‖slotCircuitMatrix c_full * taskEmbed n d F_tot hd -
        taskEmbed n d F_tot hd * (U : Matrix (Fin d) (Fin d) ℂ)‖ =
      ‖slotCircuitMatrix c_step * taskEmbed n d (fieldFreshWires n L + F_inner) hd -
        taskEmbed n d (fieldFreshWires n L + F_inner) hd * (U : Matrix (Fin d) (Fin d) ℂ)‖ := by
    have hEq :
        slotCircuitMatrix c_full * taskEmbed n d F_tot hd -
          taskEmbed n d F_tot hd * (U : Matrix (Fin d) (Fin d) ℂ) =
        wirePadIso eCast (fun _ => false) *
          (slotCircuitMatrix c_step * taskEmbed n d (fieldFreshWires n L + F_inner) hd -
            taskEmbed n d (fieldFreshWires n L + F_inner) hd * (U : Matrix (Fin d) (Fin d) ℂ)) := by
      rw [← hcast_iso, Matrix.mul_sub, ← Matrix.mul_assoc (slotCircuitMatrix c_full),
        embedSlotCircuit_mul_wirePadIso eCast (fun _ => false) c_step,
        Matrix.mul_assoc, Matrix.mul_assoc]
    rw [hEq, l2_opNorm_isometry_mul_left (wirePadIso_isometry eCast (fun _ => false))]
  rw [hdrop_cast]
  -- Step 6: Prepare inputs for `step_recursion_norm_bound`
  let M_PL := slotCircuitMatrix c_PL_inv
  let M_PR := slotCircuitMatrix c_PR_inv
  let M_UE := slotCircuitMatrix c_UE
  let M_UR := slotCircuitMatrix (embedSlotCircuit (embField n L F_inner) cUR_small)
  let M_C := slotCircuitMatrix c_Inner
  have hUR_inv_eq : slotCircuitMatrix c_UR_inv = M_URᴴ := by
    rw [show c_UR_inv = embedSlotCircuit (embField n L F_inner) (adjointSlotCircuit cUR_small) from rfl,
      embedSlotCircuit_adjointSlotCircuit, slotCircuitMatrix_adjoint]
  have hc_step_mat : slotCircuitMatrix c_step = M_PL * (M_URᴴ * M_C * M_UE) * M_PR := by
    have h1 : slotCircuitMatrix c_step =
        M_PL * (slotCircuitMatrix c_UR_inv * M_C * M_UE) * M_PR := by
      simp only [c_step, M_PL, M_PR, M_UE, M_C, slotCircuitMatrix_append, Matrix.mul_assoc]
    rw [h1, hUR_inv_eq]
  let ι_d := taskEmbed n d (fieldFreshWires n L + F_inner) hd
  let ι_ks := taskEmbed n ((d - stepSize n d) + stepSize n d) (fieldFreshWires n L + F_inner) hks_le
  let J_step : Matrix (BitString (n + (fieldFreshWires n L + F_inner)))
      (PhaseLabel n L × Fin (d - stepSize n d)) ℂ :=
    wirePadIso (embField n L F_inner) (fun _ => false) *
      fieldOutputEmbed n (d - stepSize n d) L hk_le
  let E_ph := fieldE_phase n L (V_ks : Matrix (Fin ((d - stepSize n d) + stepSize n d))
    (Fin ((d - stepSize n d) + stepSize n d)) ℂ)
  let R_ph := fieldR_phase n L (V_ks : Matrix (Fin ((d - stepSize n d) + stepSize n d))
    (Fin ((d - stepSize n d) + stepSize n d)) ℂ)
  let F_bd := transferBlockDiag (n := n) (L := L) V_ks hD_le (by norm_num)
  have hPL_act : M_PL * ι_d = ι_d * (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
    have h1 := cleanImplementsSubspace_adjoint hd (slotCircuitMatrix_mem_unitaryGroup cL_small)
      PL hPL_impl
    rw [← slotCircuitMatrix_adjoint] at h1
    calc M_PL * ι_d
        = slotCircuitMatrix (embedSlotCircuit (embPrep n L F_inner) (adjointSlotCircuit cL_small)) *
            (wirePadIso (embPrep n L F_inner) (fun _ => false) * taskEmbed n d n hd) := by
            rw [wirePadIso_embPrep_mul_taskEmbed]
      _ = wirePadIso (embPrep n L F_inner) (fun _ => false) *
            (slotCircuitMatrix (adjointSlotCircuit cL_small) * taskEmbed n d n hd) := by
            rw [← Matrix.mul_assoc, embedSlotCircuit_mul_wirePadIso, Matrix.mul_assoc]
      _ = (wirePadIso (embPrep n L F_inner) (fun _ => false) * taskEmbed n d n hd) *
            (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
            rw [h1, Matrix.mul_assoc]
      _ = ι_d * (PL : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
            rw [wirePadIso_embPrep_mul_taskEmbed]
  have hPR_act : M_PR * ι_d = ι_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
    have h1 := cleanImplementsSubspace_adjoint hd (slotCircuitMatrix_mem_unitaryGroup cR_small)
      PR hPR_impl
    rw [← slotCircuitMatrix_adjoint] at h1
    calc M_PR * ι_d
        = slotCircuitMatrix (embedSlotCircuit (embPrep n L F_inner) (adjointSlotCircuit cR_small)) *
            (wirePadIso (embPrep n L F_inner) (fun _ => false) * taskEmbed n d n hd) := by
            rw [wirePadIso_embPrep_mul_taskEmbed]
      _ = wirePadIso (embPrep n L F_inner) (fun _ => false) *
            (slotCircuitMatrix (adjointSlotCircuit cR_small) * taskEmbed n d n hd) := by
            rw [← Matrix.mul_assoc, embedSlotCircuit_mul_wirePadIso, Matrix.mul_assoc]
      _ = (wirePadIso (embPrep n L F_inner) (fun _ => false) * taskEmbed n d n hd) *
            (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
            rw [h1, Matrix.mul_assoc]
      _ = ι_d * (PR : Matrix (Fin d) (Fin d) ℂ)ᴴ := by
            rw [wirePadIso_embPrep_mul_taskEmbed]
  have hJ_iso : J_stepᴴ * J_step = 1 := by
    dsimp only [J_step]
    rw [Matrix.conjTranspose_mul, Matrix.mul_assoc,
      ← Matrix.mul_assoc (wirePadIso (embField n L F_inner) (fun _ => false))ᴴ,
      wirePadIso_isometry, Matrix.one_mul, fieldOutputEmbed_isometry]
  have hB1 : ‖M_UE * ι_ks - J_step * E_ph‖ ≤ 5 * ((3 : ℝ) / 4) ^ (2 * L) := by
    have hEq : M_UE * ι_ks - J_step * E_ph =
        wirePadIso (embField n L F_inner) (fun _ => false) *
          (slotCircuitMatrix cUE_small *
              fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le -
            fieldOutputEmbed n (d - stepSize n d) L hk_le * E_ph) := by
      calc M_UE * ι_ks - J_step * E_ph
          = slotCircuitMatrix (embedSlotCircuit (embField n L F_inner) cUE_small) *
              (wirePadIso (embField n L F_inner) (fun _ => false) *
                fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le) -
            (wirePadIso (embField n L F_inner) (fun _ => false) *
              fieldOutputEmbed n (d - stepSize n d) L hk_le) * E_ph := by
              rw [wirePadIso_embField_mul_input]
        _ = wirePadIso (embField n L F_inner) (fun _ => false) *
              (slotCircuitMatrix cUE_small *
                fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le) -
            wirePadIso (embField n L F_inner) (fun _ => false) *
              (fieldOutputEmbed n (d - stepSize n d) L hk_le * E_ph) := by
              rw [← Matrix.mul_assoc (slotCircuitMatrix _), embedSlotCircuit_mul_wirePadIso,
                Matrix.mul_assoc, Matrix.mul_assoc]
        _ = _ := (Matrix.mul_sub _ _ _).symm
    rw [hEq, l2_opNorm_isometry_mul_left (wirePadIso_isometry _ _)]
    exact hFE_err
  have hB2 : ‖M_C * J_step - J_step * F_bd‖ ≤ δ_k := by
    have hJ_eq : J_step =
        wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
        ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le :=
      (wirePadIso_embInner_mul_ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le).symm
    have hEq : M_C * J_step - J_step * F_bd =
        wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
          (slotCircuitMatrix cInner_small * ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le -
            ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le * F_bd) := by
      calc M_C * J_step - J_step * F_bd
          = slotCircuitMatrix (embedSlotCircuit (embInner n L F_inner) cInner_small) *
              (wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
                ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le) -
            (wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
              ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le) * F_bd := by rw [hJ_eq]
        _ = wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
              (slotCircuitMatrix cInner_small *
                ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le) -
            wirePadIso (embInner n L F_inner) (fixedInner n L F_inner) *
              (ctrlTaskEmbed n (d - stepSize n d) L F_inner hk_le * F_bd) := by
              rw [← Matrix.mul_assoc (slotCircuitMatrix _), embedSlotCircuit_mul_wirePadIso,
                Matrix.mul_assoc, Matrix.mul_assoc]
        _ = _ := (Matrix.mul_sub _ _ _).symm
    rw [hEq, l2_opNorm_isometry_mul_left (wirePadIso_isometry _ _)]
    exact l2_opNorm_ctrlSlotCircuit_sub_blockDiag hk_le skel_inner F_inner_fam
      (fun z => (transferUnitary (n := n) (L := L) V_ks hD_le (by norm_num) z :
        Matrix (Fin (d - stepSize n d)) (Fin (d - stepSize n d)) ℂ))
      hδ_nn hF_inner_fam
  have hB3 : ‖F_bd * E_ph - R_ph *
      (V_ks : Matrix (Fin ((d - stepSize n d) + stepSize n d))
        (Fin ((d - stepSize n d) + stepSize n d)) ℂ)‖ ≤
      8 * ((3 : ℝ) / 4) ^ L := by
    have hfi := field_intertwining (n := n) (L := L) V_ks
      (by norm_num : (0 : ℝ) ≤ (3 : ℝ) / 4) hD_le (by norm_num : (3 : ℝ) / 4 < 1)
    have h8 : 2 * ((3 : ℝ) / 4) ^ L / (1 - (3 : ℝ) / 4) = 8 * ((3 : ℝ) / 4) ^ L := by ring
    rw [h8] at hfi
    exact hfi
  have hB4 : ‖M_UR * ι_ks - J_step * R_ph‖ ≤ 5 * ((3 : ℝ) / 4) ^ (2 * L) := by
    have hEq : M_UR * ι_ks - J_step * R_ph =
        wirePadIso (embField n L F_inner) (fun _ => false) *
          (slotCircuitMatrix cUR_small *
              fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le -
            fieldOutputEmbed n (d - stepSize n d) L hk_le * R_ph) := by
      calc M_UR * ι_ks - J_step * R_ph
          = slotCircuitMatrix (embedSlotCircuit (embField n L F_inner) cUR_small) *
              (wirePadIso (embField n L F_inner) (fun _ => false) *
                fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le) -
            (wirePadIso (embField n L F_inner) (fun _ => false) *
              fieldOutputEmbed n (d - stepSize n d) L hk_le) * R_ph := by
              rw [wirePadIso_embField_mul_input]
        _ = wirePadIso (embField n L F_inner) (fun _ => false) *
              (slotCircuitMatrix cUR_small *
                fieldInputEmbed n ((d - stepSize n d) + stepSize n d) L hks_le) -
            wirePadIso (embField n L F_inner) (fun _ => false) *
              (fieldOutputEmbed n (d - stepSize n d) L hk_le * R_ph) := by
              rw [← Matrix.mul_assoc (slotCircuitMatrix _), embedSlotCircuit_mul_wirePadIso,
                Matrix.mul_assoc, Matrix.mul_assoc]
        _ = _ := (Matrix.mul_sub _ _ _).symm
    rw [hEq, l2_opNorm_isometry_mul_left (wirePadIso_isometry _ _)]
    exact hFR_err
  rw [hc_step_mat]
  have hmain := step_recursion_norm_bound e_ks M_PL M_PR M_UE M_UR M_C
    (slotCircuitMatrix_mem_unitaryGroup _)
    (slotCircuitMatrix_mem_unitaryGroup _)
    (slotCircuitMatrix_mem_unitaryGroup _)
    U PL PR V_ks ι_d ι_ks J_step E_ph R_ph F_bd
    hPL_act hPR_act
    (taskEmbed_mul_reindexUnitaryMat hks.symm hd hks_le).symm
    rfl hJ_iso
    (l2_opNorm_fieldE_phase_le_one hL1 V_ks (by norm_num) hD_le)
    hδ_nn hB1 hB2 hB3 hB4
  have hpow_le : ((3 : ℝ) / 4) ^ (2 * L) ≤ ((3 : ℝ) / 4) ^ L :=
    pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega)
  linarith

/-- Recursive approximate synthesis on the fixed skeleton `synthSkel n hn d hd` with
    operator-norm error `≤ stepsToOne n d * (18 * (3 / 4) ^ L_trunc n)`. -/
theorem exists_synthSkel_filling (n : ℕ) (hn : 0 < n) :
    ∀ (d : ℕ) (hd1 : 1 ≤ d) (hd : d ≤ 2 ^ n) (U : Matrix.unitaryGroup (Fin d) ℂ),
      ∃ F : Filling (synthSkel n hn d hd),
        ‖slotCircuitMatrix (fillSkeleton (synthSkel n hn d hd) F) *
            taskEmbed n d (recFresh n d) hd -
          taskEmbed n d (recFresh n d) hd * (U : Matrix (Fin d) (Fin d) ℂ)‖ ≤
          (stepsToOne n d : ℝ) * (18 * ((3 : ℝ) / 4) ^ L_trunc n) := by
  intro d
  induction d using Nat.strong_induction_on with
  | _ d ih =>
    intro hd1 hd U
    by_cases hle1 : d ≤ 1
    · exact exists_synthSkel_filling_base_aux n d (recFresh n d) hn hd1 hle1 hd
        (synthSkel n hn d hd) (synthSkel_le_one n hn hle1 hd) U _ (by positivity)
    · have hd2 : 2 ≤ d := by omega
      have hs_lt : stepSize n d < d := stepSize_lt hd2
      have hk_lt : d - stepSize n d < d := Nat.sub_lt (by omega) (stepSize_pos n d)
      have hres := exists_synthSkel_filling_step_aux hn hd2 hd (L_trunc_pos n)
        (recFresh_step hd2).symm
        (synthSkel n hn (d - stepSize n d) (le_trans (Nat.sub_le d _) hd))
        (synthSkel n hn d hd) (synthSkel_step n hn hd2 hd) U
        (δ_k := (stepsToOne n (d - stepSize n d) : ℝ) * (18 * ((3 : ℝ) / 4) ^ L_trunc n))
        (by positivity)
        (fun V => ih (d - stepSize n d) hk_lt (by omega) (le_trans (Nat.sub_le d _) hd) V)
      obtain ⟨F, hF⟩ := hres
      refine ⟨F, hF.trans ?_⟩
      rw [stepsToOne_step hd2]
      push_cast
      linarith

/-! ### Part 5: Polynomial resource bounds and exactification (`exists_poly_cleanImplementsSlot`) -/

lemma nat_clog_two_le (m : ℕ) : Nat.clog 2 m ≤ m := by
  rcases Nat.eq_zero_or_pos m with rfl | hm
  · simp
  · exact (Nat.clog_le_iff_le_pow (by norm_num : 1 < 2)).mpr (Nat.le_of_lt Nat.lt_two_pow_self)

lemma l2_opNorm_reindex {α β : Type*} [Fintype α] [Fintype β] [DecidableEq α] [DecidableEq β]
    (e : α ≃ β) (A : Matrix α α ℂ) :
    ‖Matrix.reindex e e A‖ = ‖A‖ := by
  apply le_antisymm
  · rw [l2_opNorm_le_iff (norm_nonneg A)]
    intro x
    let y : α → ℂ := x ∘ e
    have hin : ∑ j : β, ‖x j‖ ^ 2 = ∑ i : α, ‖y i‖ ^ 2 :=
      (Fintype.sum_equiv e (fun i => ‖y i‖ ^ 2) (fun j => ‖x j‖ ^ 2) (fun _ => rfl)).symm
    have hout : ∑ j : β, ‖(Matrix.reindex e e A *ᵥ x) j‖ ^ 2 = ∑ i : α, ‖(A *ᵥ y) i‖ ^ 2 := by
      refine (Fintype.sum_equiv e (fun i => ‖(A *ᵥ y) i‖ ^ 2)
        (fun j => ‖(Matrix.reindex e e A *ᵥ x) j‖ ^ 2) fun i => ?_).symm
      congr 2
      simp only [Matrix.mulVec, dotProduct, Matrix.reindex_apply, Matrix.submatrix_apply,
        Equiv.symm_apply_apply]
      exact Fintype.sum_equiv e (fun k => A i k * y k)
        (fun l => A i (e.symm l) * x l) fun k => by simp [y]
    rw [hin, hout]
    exact (l2_opNorm_le_iff (norm_nonneg A)).mp le_rfl y
  · rw [l2_opNorm_le_iff (norm_nonneg (Matrix.reindex e e A))]
    intro y
    let x : β → ℂ := y ∘ e.symm
    have hin : ∑ i : α, ‖y i‖ ^ 2 = ∑ j : β, ‖x j‖ ^ 2 :=
      Fintype.sum_equiv e (fun i => ‖y i‖ ^ 2) (fun j => ‖x j‖ ^ 2) (fun i => by simp [x])
    have hout : ∑ i : α, ‖(A *ᵥ y) i‖ ^ 2 = ∑ j : β, ‖(Matrix.reindex e e A *ᵥ x) j‖ ^ 2 := by
      refine Fintype.sum_equiv e (fun i => ‖(A *ᵥ y) i‖ ^ 2)
        (fun j => ‖(Matrix.reindex e e A *ᵥ x) j‖ ^ 2) fun i => ?_
      congr 2
      simp only [Matrix.mulVec, dotProduct, Matrix.reindex_apply, Matrix.submatrix_apply,
        Equiv.symm_apply_apply]
      exact Fintype.sum_equiv e (fun k => A i k * y k)
        (fun l => A i (e.symm l) * x l) fun k => by simp [x]
    rw [hin, hout]
    exact (l2_opNorm_le_iff (norm_nonneg (Matrix.reindex e e A))).mp le_rfl x

lemma fieldTotalWires_le_poly (n : ℕ) :
    fieldTotalWires n (L_trunc n) ≤ 18 * (n + 1) * (L_trunc n) ^ 2 := by
  let L := L_trunc n
  have hL1 : 1 ≤ L := L_trunc_pos n
  have hL2 : 2 ≤ L := by
    dsimp only [L, L_trunc, J_steps]
    have : 1 ≤ (n + 1) ^ 3 := Nat.one_le_pow 3 (n + 1) (Nat.succ_pos n)
    omega
  have hL_le_L2 : L ≤ L ^ 2 := by
    have := Nat.mul_le_mul_left L hL1
    simpa [sq] using this
  have h1_le_L2 : 1 ≤ L ^ 2 := le_trans hL1 hL_le_L2
  have hclog : encHighBits L ≤ L + 1 := nat_clog_two_le (L + 1)
  have hfreqB : freqBits n L ≤ 4 * (n + 1) * L := by
    unfold freqBits
    have h1 : 2 * n * L ≤ 2 * (n + 1) * L := by
      have := Nat.mul_le_mul_right L (by omega : 2 * n ≤ 2 * (n + 1))
      simpa [Nat.mul_assoc] using this
    have h2 : L + 1 + 1 ≤ 2 * (n + 1) * L := by
      have h2a : 2 * L ≤ 2 * (n + 1) * L := by
        have := Nat.mul_le_mul_right L (by omega : 2 ≤ 2 * (n + 1))
        simpa [Nat.mul_assoc] using this
      omega
    have h3 : Nat.clog 2 (L + 1) ≤ L + 1 := hclog
    have hassoc : 4 * (n + 1) * L = 2 * (n + 1) * L + 2 * (n + 1) * L := by ring
    omega
  have hfreqD : freqDims L ≤ 3 * L := by
    unfold freqDims; omega
  have hfreqQ : freqQubits n L ≤ 12 * (n + 1) * L ^ 2 := by
    dsimp only [freqQubits]
    calc freqDims L * freqBits n L
        ≤ (3 * L) * (4 * (n + 1) * L) := Nat.mul_le_mul hfreqD hfreqB
      _ = 12 * (n + 1) * L ^ 2 := by ring
  have hnl2 : (n + 1) ≤ (n + 1) * L ^ 2 := by
    simpa using Nat.mul_le_mul_left (n + 1) h1_le_L2
  have hll2 : L ≤ (n + 1) * L ^ 2 := by
    calc L ≤ 1 * L ^ 2 := by simpa using hL_le_L2
      _ ≤ (n + 1) * L ^ 2 := Nat.mul_le_mul_right (L ^ 2) (Nat.succ_pos n)
  have h1l2 : 1 ≤ (n + 1) * L ^ 2 := le_trans (Nat.succ_pos n) hnl2
  have ha12 : 12 * (n + 1) * L ^ 2 = 12 * ((n + 1) * L ^ 2) := by ring
  have ha18 : 18 * (n + 1) * L ^ 2 = 18 * ((n + 1) * L ^ 2) := by ring
  change n + (encHighBits L + ((freqQubits n L + n) + 2)) ≤ 18 * (n + 1) * L ^ 2
  omega

lemma stepSlotCost_le_poly (n : ℕ) :
    stepSlotCost n ≤ 270 * (n + 1) * (L_trunc n) ^ 3 := by
  let L := L_trunc n
  have hL1 : 1 ≤ L := L_trunc_pos n
  have hL2 : L ≤ L ^ 2 := by simpa [sq] using Nat.mul_le_mul_left L hL1
  have hL3 : L ^ 2 ≤ L ^ 3 := by
    calc L ^ 2 = L ^ 2 * 1 := (mul_one _).symm
      _ ≤ L ^ 2 * L := Nat.mul_le_mul_left (L ^ 2) hL1
      _ = L ^ 3 := by ring
  have h1_le_L3 : 1 ≤ L ^ 3 := le_trans hL1 (le_trans hL2 hL3)
  have hW : fieldTotalWires n L ≤ 18 * (n + 1) * L ^ 2 := fieldTotalWires_le_poly n
  have hmul : (2 * L + 5) * fieldTotalWires n L ≤ 126 * (n + 1) * L ^ 3 := by
    calc (2 * L + 5) * fieldTotalWires n L
        ≤ (7 * L) * (18 * (n + 1) * L ^ 2) := Nat.mul_le_mul (by omega) hW
      _ = 126 * (n + 1) * L ^ 3 := by ring
  have hnl3 : n + 1 ≤ (n + 1) * L ^ 3 := by
    simpa using Nat.mul_le_mul_left (n + 1) h1_le_L3
  have hll3 : L ≤ (n + 1) * L ^ 3 := by
    calc L ≤ 1 * L ^ 3 := by simpa using le_trans hL2 hL3
      _ ≤ (n + 1) * L ^ 3 := Nat.mul_le_mul_right (L ^ 3) (Nat.succ_pos n)
  have ha126 : 126 * (n + 1) * L ^ 3 = 126 * ((n + 1) * L ^ 3) := by ring
  have ha270 : 270 * (n + 1) * L ^ 3 = 270 * ((n + 1) * L ^ 3) := by ring
  unfold stepSlotCost
  change 12 * n + 2 + 2 * ((2 * L + 5) * fieldTotalWires n L + 2 * L) ≤ 270 * (n + 1) * L ^ 3
  omega

/-- Clean 1-slot implementation of any `0`-qubit unitary on `0 + 1` wires. -/
lemma exists_clean_slot_zero (U : Matrix.unitaryGroup (BitString 0) ℂ) :
    ∃ c : List (Slot (0 + 1)), c.length = 1 ∧ cleanImplementsSlot c (U : QubitMatrix 0) := by
  let α : ℂ := (U : QubitMatrix 0) Fin.elim0 Fin.elim0
  have hα : ‖α‖ = 1 := by
    have hUU : (U : QubitMatrix 0)ᴴ * (U : QubitMatrix 0) = 1 := by
      simpa [Matrix.star_eq_conjTranspose] using Matrix.mem_unitaryGroup_iff'.mp U.2
    have h00 := congrFun (congrFun hUU Fin.elim0) Fin.elim0
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, ↓reduceIte] at h00
    rw [Finset.sum_eq_single (Fin.elim0 : BitString 0)] at h00
    · have hnsq : ((‖α‖ ^ 2 : ℝ) : ℂ) = 1 := by
        rw [Complex.ofReal_pow, ← Complex.conj_mul']
        simpa [α, Complex.star_def] using h00
      have hsq1 : ‖α‖ ^ 2 = 1 := Complex.ofReal_injective (by simpa using hnsq)
      nlinarith [norm_nonneg α]
    · intro x _ hx; exact absurd (Subsingleton.elim x Fin.elim0) hx
    · intro h; exact absurd (Finset.mem_univ _) h
  let c0 : List (Slot (0 + 1)) := [diagSlot (by omega) (fun _ => α) (fun _ => hα)]
  refine ⟨c0, rfl, fun input output => ?_⟩
  simp only [c0, slotCircuitMatrix_cons, slotCircuitMatrix_nil, Matrix.one_mul,
    slotMatrix_diagSlot, Matrix.diagonal_apply]
  have hiff : output = bitJoin input (fun _ : Fin 1 => false) ↔
      ∀ j : Fin 1, output (Fin.natAdd 0 j) = false := by
    constructor
    · intro h j; subst h
      rw [bitJoin]; exact Fin.addCases_right j
    · intro h; ext k
      refine Fin.addCases (fun i => Fin.elim0 i) (fun j => ?_) k
      rw [h j, bitJoin, Fin.addCases_right]
  by_cases hcond : ∀ j : Fin 1, output (Fin.natAdd 0 j) = false
  · rw [if_pos (hiff.mpr hcond), if_pos hcond]
    dsimp only [α]
    rw [Subsingleton.elim (fun j : Fin 0 => output (Fin.castAdd 1 j)) Fin.elim0,
      Subsingleton.elim input Fin.elim0]
  · rw [if_neg (mt hiff.mp hcond), if_neg hcond]

/-- Convert `taskEmbed`-based `1/2`-approximation on an abstract workspace `a` and skeleton `skel`
    into exact `cleanImplementsSlot` via `Exactification.exact_clean_slot_of_approx_skeleton`. -/
lemma exact_clean_slot_of_taskEmbed_approx {n a : ℕ} (skel : SlotSkeleton (n + a))
    (happrox_fin : ∀ V : Matrix.unitaryGroup (Fin (2 ^ n)) ℂ,
      ∃ F : Filling skel,
        ‖slotCircuitMatrix (fillSkeleton skel F) * taskEmbed n (2 ^ n) a le_rfl -
          taskEmbed n (2 ^ n) a le_rfl * (V : Matrix (Fin (2 ^ n)) (Fin (2 ^ n)) ℂ)‖ ≤
          (1 : ℝ) / 2)
    (U : Matrix.unitaryGroup (BitString n) ℂ) :
    ∃ c : List (Slot (n + (a + (2 * n + 2)))),
      c.length ≤ 3 * (skel.length + 4 * n + 4) + 2 ∧
      cleanImplementsSlot c (U : QubitMatrix n) := by
  have happrox : ∀ V : Matrix.unitaryGroup (BitString n) ℂ,
      ∃ F : Filling skel,
        ‖zeroCompression (slotCircuitMatrix (fillSkeleton skel F)) - (V : QubitMatrix n)‖ ≤
          (1 : ℝ) / 2 := by
    intro V
    let eB : BitString n ≃ Fin (2 ^ n) := bitStringEquivFin n
    let V_fin : Matrix.unitaryGroup (Fin (2 ^ n)) ℂ :=
      ⟨Matrix.reindex eB eB (V : QubitMatrix n), reindex_mem_unitaryGroup eB V⟩
    obtain ⟨F, hF⟩ := happrox_fin V_fin
    refine ⟨F, ?_⟩
    let M := slotCircuitMatrix (fillSkeleton skel F)
    have hcomp_eq :
        Matrix.reindex eB eB (zeroCompression M - (V : QubitMatrix n)) =
        (taskEmbed n (2 ^ n) a le_rfl)ᴴ *
          (M * taskEmbed n (2 ^ n) a le_rfl -
            taskEmbed n (2 ^ n) a le_rfl * (V_fin : Matrix (Fin (2 ^ n)) (Fin (2 ^ n)) ℂ)) := by
      rw [Matrix.mul_sub, ← Matrix.mul_assoc, ← Matrix.mul_assoc, taskEmbed_isometry,
        Matrix.one_mul]
      ext i j
      simp only [Matrix.sub_apply, Matrix.reindex_apply, Matrix.submatrix_apply, V_fin]
      congr 1
      simp only [zeroCompression, eB, bitStringEquivFin, Equiv.coe_fn_symm_mk]
      rw [Matrix.mul_apply, Finset.sum_eq_single
        (bitJoin (natToBitString n j.val) (fun _ : Fin a => false))]
      · rw [Matrix.mul_apply, Finset.sum_eq_single
          (bitJoin (natToBitString n i.val) (fun _ : Fin a => false))]
        · simp only [taskEmbed, Matrix.of_apply, Matrix.conjTranspose_apply, ↓reduceIte,
            star_one, mul_one, one_mul]
        · intro x _ hx; simp [taskEmbed, hx]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro y _ hy; simp [taskEmbed, hy]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hnorm_iso : ‖(taskEmbed n (2 ^ n) a le_rfl)ᴴ‖ ≤ 1 := by
      rw [Matrix.l2_opNorm_conjTranspose]
      exact l2_opNorm_isometry_le_one (taskEmbed_isometry n (2 ^ n) a le_rfl)
    calc ‖zeroCompression M - (V : QubitMatrix n)‖
        = ‖Matrix.reindex eB eB (zeroCompression M - (V : QubitMatrix n))‖ :=
            (l2_opNorm_reindex eB _).symm
      _ = ‖(taskEmbed n (2 ^ n) a le_rfl)ᴴ *
            (M * taskEmbed n (2 ^ n) a le_rfl -
              taskEmbed n (2 ^ n) a le_rfl * (V_fin : Matrix (Fin (2 ^ n)) (Fin (2 ^ n)) ℂ))‖ := by
            rw [hcomp_eq]
      _ ≤ ‖(taskEmbed n (2 ^ n) a le_rfl)ᴴ‖ *
            ‖M * taskEmbed n (2 ^ n) a le_rfl -
              taskEmbed n (2 ^ n) a le_rfl * (V_fin : Matrix (Fin (2 ^ n)) (Fin (2 ^ n)) ℂ)‖ :=
            Matrix.l2_opNorm_mul _ _
      _ ≤ 1 * ((1 : ℝ) / 2) := mul_le_mul hnorm_iso hF (norm_nonneg _) zero_le_one
      _ = (1 : ℝ) / 2 := one_mul _
  exact exact_clean_slot_of_approx_skeleton skel happrox U

/-- Main synthesis output feeding directly into `BatchAndFekete.amortized_cnot_polynomial_of_slot_synthesis`:
    every `n`-qubit unitary has an exact clean slot-circuit implementation with polynomially many
    ancillas and polynomially many slots. -/
theorem exists_poly_cleanImplementsSlot :
    ∃ K₀ d₀ : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ (a : ℕ) (c : List (Slot (n + a))),
        a ≤ K₀ * (n + 1) ^ d₀ ∧ c.length ≤ K₀ * (n + 1) ^ d₀ ∧
        cleanImplementsSlot c (U : QubitMatrix n) := by
  let K_L : ℕ := 10000 * 524288
  refine ⟨827 * K_L ^ 4, 13, fun n U => ?_⟩
  by_cases hn0 : n = 0
  · subst hn0
    obtain ⟨c0, hc0_len, hc0_impl⟩ := exists_clean_slot_zero U
    have hKL : 1 ≤ K_L := by dsimp [K_L]; omega
    have hKL4 : 1 ≤ K_L ^ 4 := Nat.one_le_pow 4 K_L hKL
    refine ⟨1, c0, ?_, ?_, hc0_impl⟩
    · simpa using (by omega : 1 ≤ 827 * K_L ^ 4)
    · rw [hc0_len]; simpa using (by omega : 1 ≤ 827 * K_L ^ 4)
  · have hn : 0 < n := Nat.pos_of_ne_zero hn0
    have happrox_fin : ∀ V : Matrix.unitaryGroup (Fin (2 ^ n)) ℂ,
        ∃ F : Filling (synthSkel n hn (2 ^ n) le_rfl),
          ‖slotCircuitMatrix (fillSkeleton (synthSkel n hn (2 ^ n) le_rfl) F) *
              taskEmbed n (2 ^ n) (recFresh n (2 ^ n)) le_rfl -
            taskEmbed n (2 ^ n) (recFresh n (2 ^ n)) le_rfl *
              (V : Matrix (Fin (2 ^ n)) (Fin (2 ^ n)) ℂ)‖ ≤ (1 : ℝ) / 2 := by
      intro V
      obtain ⟨F, hF⟩ := exists_synthSkel_filling n hn (2 ^ n)
        (Nat.one_le_pow n 2 (by norm_num)) le_rfl V
      refine ⟨F, hF.trans ?_⟩
      have hsteps_le : (stepsToOne n (2 ^ n) : ℝ) ≤ (J_steps n : ℝ) := by
        exact_mod_cast stepsToOne_le_poly (n := n) (d := 2 ^ n) le_rfl
      exact (mul_le_mul_of_nonneg_right hsteps_le (by positivity)).trans
        (total_synth_error_le_half n)
    obtain ⟨c, hc_len, hc_impl⟩ :=
      exact_clean_slot_of_taskEmbed_approx (synthSkel n hn (2 ^ n) le_rfl) happrox_fin U
    refine ⟨recFresh n (2 ^ n) + (2 * n + 2), c, ?_, ?_, hc_impl⟩
    · -- Polynomial ancilla bound
      let L := L_trunc n
      have hL1 : 1 ≤ L := L_trunc_pos n
      have hL_eq : L = K_L * (n + 1) ^ 3 := by dsimp [L, L_trunc, J_steps, K_L]; ring
      have hsteps : stepsToOne n (2 ^ n) ≤ L := by
        have h1 := stepsToOne_le_poly (n := n) (d := 2 ^ n) le_rfl
        dsimp [L, L_trunc, J_steps]; omega
      have hW_le : fieldTotalWires n L ≤ 18 * (n + 1) * L ^ 2 := fieldTotalWires_le_poly n
      have hfresh_le : fieldFreshWires n L ≤ 18 * (n + 1) * L ^ 2 :=
        le_trans (by change fieldFreshWires n L ≤ n + fieldFreshWires n L; omega) hW_le
      have ha0_le : recFresh n (2 ^ n) ≤ 18 * (n + 1) * L ^ 3 := by
        dsimp only [recFresh]
        calc stepsToOne n (2 ^ n) * fieldFreshWires n L
            ≤ L * (18 * (n + 1) * L ^ 2) := Nat.mul_le_mul hsteps hfresh_le
          _ = 18 * (n + 1) * L ^ 3 := by ring
      have hL3_le_L4 : L ^ 3 ≤ L ^ 4 := by
        calc L ^ 3 = L ^ 3 * 1 := (mul_one _).symm
          _ ≤ L ^ 3 * L := Nat.mul_le_mul_left (L ^ 3) hL1
          _ = L ^ 4 := by ring
      have h1_le_L4 : 1 ≤ L ^ 4 := Nat.one_le_pow 4 L hL1
      have hnl4 : n + 1 ≤ (n + 1) * L ^ 4 := by
        simpa using Nat.mul_le_mul_left (n + 1) h1_le_L4
      have hstep1 : recFresh n (2 ^ n) + (2 * n + 2) ≤ 827 * (n + 1) * L ^ 4 := by
        have h1 : 18 * (n + 1) * L ^ 3 ≤ 18 * (n + 1) * L ^ 4 :=
          Nat.mul_le_mul_left (18 * (n + 1)) hL3_le_L4
        have ha18 : 18 * (n + 1) * L ^ 4 = 18 * ((n + 1) * L ^ 4) := by ring
        have ha827 : 827 * (n + 1) * L ^ 4 = 827 * ((n + 1) * L ^ 4) := by ring
        omega
      calc recFresh n (2 ^ n) + (2 * n + 2) ≤ 827 * (n + 1) * L ^ 4 := hstep1
        _ = 827 * K_L ^ 4 * (n + 1) ^ 13 := by rw [hL_eq]; ring
    · -- Polynomial slot-count bound
      let L := L_trunc n
      have hL1 : 1 ≤ L := L_trunc_pos n
      have hL_eq : L = K_L * (n + 1) ^ 3 := by dsimp [L, L_trunc, J_steps, K_L]; ring
      have hsteps : stepsToOne n (2 ^ n) ≤ L := by
        have h1 := stepsToOne_le_poly (n := n) (d := 2 ^ n) le_rfl
        dsimp [L, L_trunc, J_steps]; omega
      have hskel_len : (synthSkel n hn (2 ^ n) le_rfl).length ≤ 1 + 270 * (n + 1) * L ^ 4 := by
        calc (synthSkel n hn (2 ^ n) le_rfl).length ≤ 1 + stepsToOne n (2 ^ n) * stepSlotCost n :=
              length_synthSkel_le n hn (2 ^ n) le_rfl
          _ ≤ 1 + L * (270 * (n + 1) * L ^ 3) :=
              Nat.add_le_add_left (Nat.mul_le_mul hsteps (stepSlotCost_le_poly n)) 1
          _ = 1 + 270 * (n + 1) * L ^ 4 := by ring
      have h1_le_L4 : 1 ≤ L ^ 4 := Nat.one_le_pow 4 L hL1
      have hnl4 : n + 1 ≤ (n + 1) * L ^ 4 := by
        simpa using Nat.mul_le_mul_left (n + 1) h1_le_L4
      have h1_le_nl4 : 1 ≤ (n + 1) * L ^ 4 := le_trans (Nat.succ_pos n) hnl4
      have hstep1 : c.length ≤ 827 * (n + 1) * L ^ 4 := by
        have ha270 : 270 * (n + 1) * L ^ 4 = 270 * ((n + 1) * L ^ 4) := by ring
        have ha827 : 827 * (n + 1) * L ^ 4 = 827 * ((n + 1) * L ^ 4) := by ring
        omega
      calc c.length ≤ 827 * (n + 1) * L ^ 4 := hstep1
        _ = 827 * K_L ^ 4 * (n + 1) ^ 13 := by rw [hL_eq]; ring

end

end QuantumMassProduction.Synthesis

/-! ### Public API exported in `namespace QuantumMassProduction` -/

namespace QuantumMassProduction

theorem exists_poly_cleanImplementsSlot :
    ∃ K₀ d₀ : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ (a : ℕ) (c : List (Slot (n + a))),
        a ≤ K₀ * (n + 1) ^ d₀ ∧ c.length ≤ K₀ * (n + 1) ^ d₀ ∧
        cleanImplementsSlot c (U : QubitMatrix n) :=
  Synthesis.exists_poly_cleanImplementsSlot

end QuantumMassProduction

end Bundle_Synthesis

open QuantumMassProduction in
theorem amortized_cnot_polynomial :
    ∃ K d : ℕ, ∀ (n : ℕ) (U : Matrix.unitaryGroup (BitString n) ℂ),
      ∃ L : ℝ≥0∞, L ≤ ((K * (n + 1) ^ d : ℕ) : ℝ≥0∞) ∧
        Tendsto (fun r : ℕ =>
          cnotCost (parallelPower (U : QubitMatrix n) (r + 1)) / ((r + 1 : ℕ) : ℝ≥0∞))
          atTop (𝓝 L) :=
  amortized_cnot_polynomial_of_slot_synthesis exists_poly_cleanImplementsSlot
