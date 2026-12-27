import Mathlib

open scoped ENNReal

namespace QuantumMassProduction

noncomputable section

/-- A ket in the computational basis of a register whose wires are indexed by `ι`. -/
abbrev Ket (ι : Type) := (ι → Bool) → ℂ

structure PureState (m : ℕ) where
  amplitude : Ket (Fin m)
  normalized : ∑ x : Fin m → Bool, Complex.normSq (amplitude x) = 1

inductive Gate (ι : Type) where
  | single (wire : ι) (matrix : Matrix.unitaryGroup Bool ℂ)
  | cnot (control target : ι) (distinct : control ≠ target)

/-- The amplitude at output string `x` is obtained from its input strings. CNOT is
its own inverse, so the same controlled flip gives the input string in its case. -/
def Gate.apply {ι : Type} [DecidableEq ι] (gate : Gate ι) (ket : Ket ι) : Ket ι :=
  fun x => match gate with
  | .single q U => ∑ b : Bool, U.val (x q) b * ket (Function.update x q b)
  | .cnot c t _ => ket (if x c then Function.update x t (!(x t)) else x)

def Gate.isCnot {ι : Type} : Gate ι → Bool
  | .single _ _ => false
  | .cnot _ _ _ => true

def zeroKet (ι : Type) [Fintype ι] : Ket ι :=
  fun x => if ∀ q : ι, x q = false then 1 else 0

/-- Output wires are indexed by (copy, qubit), with a separate set of ancilla wires. -/
abbrev Wire (m r a : ℕ) := (Fin r × Fin m) ⊕ Fin a

/-- Amplitudes of the tensor power with the ancillas in the all-zero basis state. -/
def cleanCopyKet {m : ℕ} (ψ : PureState m) (r a : ℕ) : Ket (Wire m r a) :=
  fun x =>
    if ∀ k : Fin a, x (.inr k) = false then
      ∏ i : Fin r, ψ.amplitude (fun q => x (.inl (i, q)))
    else 0

/-- Minimum CNOT count over all finite exact preparations with any finite number of
clean ancillas. The empty infimum is `⊤`. -/
def cnotCost {m : ℕ} (ψ : PureState m) (r : ℕ) : ℝ≥0∞ :=
  sInf {cost | ∃ a : ℕ, ∃ gates : List (Gate (Wire m r a)),
    gates.foldl (fun ket gate => gate.apply ket) (zeroKet (Wire m r a)) = cleanCopyKet ψ r a ∧
    cost = (gates.countP Gate.isCnot : ℝ≥0∞)}

end

end QuantumMassProduction

/-! ### Proof of `uniform_polynomial_amortized_cnot_cost` -/

namespace QuantumMassProduction.Proof

open QuantumMassProduction

noncomputable section

/-! #### Section 1: Circuit algebra, adjoints, wire maps, permutations & diagonals -/

abbrev Circuit (ι : Type) := List (Gate ι)

def applyCircuit {ι : Type} [DecidableEq ι] (c : Circuit ι) (ket : Ket ι) : Ket ι :=
  c.foldl (fun k g => g.apply k) ket

def cnotCount {ι : Type} (c : Circuit ι) : ℕ :=
  c.countP Gate.isCnot

@[simp] lemma applyCircuit_nil {ι : Type} [DecidableEq ι] (ket : Ket ι) :
    applyCircuit [] ket = ket := rfl

@[simp] lemma applyCircuit_cons {ι : Type} [DecidableEq ι] (g : Gate ι) (c : Circuit ι)
    (ket : Ket ι) :
    applyCircuit (g :: c) ket = applyCircuit c (g.apply ket) := rfl

@[simp] lemma applyCircuit_append {ι : Type} [DecidableEq ι] (c₁ c₂ : Circuit ι)
    (ket : Ket ι) :
    applyCircuit (c₁ ++ c₂) ket = applyCircuit c₂ (applyCircuit c₁ ket) := by
  simp [applyCircuit, List.foldl_append]

@[simp] lemma cnotCount_nil {ι : Type} : cnotCount ([] : Circuit ι) = 0 := rfl

@[simp] lemma cnotCount_cons {ι : Type} (g : Gate ι) (c : Circuit ι) :
    cnotCount (g :: c) = (if g.isCnot then 1 else 0) + cnotCount c := by
  simp [cnotCount, List.countP_cons, Nat.add_comm]

@[simp] lemma cnotCount_append {ι : Type} (c₁ c₂ : Circuit ι) :
    cnotCount (c₁ ++ c₂) = cnotCount c₁ + cnotCount c₂ := by
  simp [cnotCount, List.countP_append]

def adjointGate {ι : Type} : Gate ι → Gate ι
  | .single q U => .single q U⁻¹
  | .cnot c t h => .cnot c t h

@[simp] lemma isCnot_adjointGate {ι : Type} (g : Gate ι) :
    (adjointGate g).isCnot = g.isCnot := by
  cases g <;> rfl

lemma apply_adjointGate_left {ι : Type} [DecidableEq ι] (g : Gate ι) (ket : Ket ι) :
    (adjointGate g).apply (g.apply ket) = ket := by
  funext x
  cases g with
  | single q U =>
    simp only [adjointGate, Gate.apply, Function.update_self]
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
    simp only [adjointGate, Gate.apply]
    by_cases hxc : x c = true
    · have h1 : (Function.update x t (!(x t))) c = true := by
        rw [Function.update_of_ne h, hxc]
      simp [hxc, h1, Function.update_idem]
    · simp [hxc]

def adjointCircuit {ι : Type} (c : Circuit ι) : Circuit ι :=
  (c.map adjointGate).reverse

@[simp] lemma adjointCircuit_nil {ι : Type} : adjointCircuit ([] : Circuit ι) = [] := rfl

@[simp] lemma adjointCircuit_cons {ι : Type} (g : Gate ι) (c : Circuit ι) :
    adjointCircuit (g :: c) = adjointCircuit c ++ [adjointGate g] := by
  simp [adjointCircuit]

@[simp] lemma adjointCircuit_append {ι : Type} (c₁ c₂ : Circuit ι) :
    adjointCircuit (c₁ ++ c₂) = adjointCircuit c₂ ++ adjointCircuit c₁ := by
  simp [adjointCircuit]

lemma applyCircuit_adjoint_left {ι : Type} [DecidableEq ι] (c : Circuit ι) (ket : Ket ι) :
    applyCircuit (adjointCircuit c) (applyCircuit c ket) = ket := by
  induction c generalizing ket with
  | nil => simp
  | cons g cs ih =>
    simp [ih, apply_adjointGate_left]

lemma cnotCount_adjointCircuit {ι : Type} (c : Circuit ι) :
    cnotCount (adjointCircuit c) = cnotCount c := by
  induction c with
  | nil => simp
  | cons g cs ih => simp [ih, Nat.add_comm]

/-- Map a gate along an injective wire embedding. -/
def mapGate {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e) : Gate ι₁ → Gate ι₂
  | .single q U => .single (e q) U
  | .cnot c t h => .cnot (e c) (e t) (fun h' => h (he h'))

@[simp] lemma isCnot_mapGate {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e)
    (g : Gate ι₁) : (mapGate e he g).isCnot = g.isCnot := by
  cases g <;> rfl

def mapCircuit {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e) (c : Circuit ι₁) :
    Circuit ι₂ :=
  c.map (mapGate e he)

@[simp] lemma cnotCount_mapCircuit {ι₁ ι₂ : Type} (e : ι₁ → ι₂) (he : Function.Injective e)
    (c : Circuit ι₁) : cnotCount (mapCircuit e he c) = cnotCount c := by
  induction c with
  | nil => simp [mapCircuit]
  | cons g cs ih => simp [mapCircuit] at ih ⊢; omega

lemma apply_mapGate_equiv {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (g : Gate ι₁) (ket : Ket ι₂) (x : ι₂ → Bool) :
    (mapGate e e.injective g).apply ket x = g.apply (fun y => ket (y ∘ e.symm)) (x ∘ e) := by
  cases g with
  | single q U =>
    simp only [mapGate, Gate.apply, Function.comp_apply]
    refine Finset.sum_congr rfl fun b _ => ?_
    congr 2
    funext z
    by_cases hz : z = e q
    · subst hz; simp
    · have hne : e.symm z ≠ q := fun h => hz (by rw [← h, e.apply_symm_apply])
      simp [Function.update_of_ne hz, Function.update_of_ne hne]
  | cnot c t h =>
    simp only [mapGate, Gate.apply, Function.comp_apply]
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

lemma applyCircuit_map_equiv {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (c : Circuit ι₁) (ket : Ket ι₂) (x : ι₂ → Bool) :
    applyCircuit (mapCircuit e e.injective c) ket x =
      applyCircuit c (fun y => ket (y ∘ e.symm)) (x ∘ e) := by
  induction c generalizing ket with
  | nil =>
    simp only [mapCircuit, List.map_nil, applyCircuit_nil]
    congr 1; funext z; simp
  | cons g cs ih =>
    change applyCircuit (mapGate e e.injective g :: mapCircuit e e.injective cs) ket x = _
    rw [applyCircuit_cons, applyCircuit_cons, ih]
    congr 1
    funext y
    rw [apply_mapGate_equiv]
    congr 1
    funext q
    simp

lemma apply_mapGate_inl {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (g : Gate ι₁) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    (mapGate Sum.inl Sum.inl_injective g).apply ket (Sum.elim x₁ x₂) =
      g.apply (fun y₁ => ket (Sum.elim y₁ x₂)) x₁ := by
  cases g with
  | single q U =>
    simp only [mapGate, Gate.apply, Sum.elim_inl]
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
    simp only [mapGate, Gate.apply, Sum.elim_inl]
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

lemma applyCircuit_map_inl {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (c : Circuit ι₁) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    applyCircuit (mapCircuit Sum.inl Sum.inl_injective c) ket (Sum.elim x₁ x₂) =
      applyCircuit c (fun y₁ => ket (Sum.elim y₁ x₂)) x₁ := by
  induction c generalizing ket with
  | nil => simp [mapCircuit]
  | cons g cs ih =>
    change applyCircuit (mapGate Sum.inl Sum.inl_injective g ::
      mapCircuit Sum.inl Sum.inl_injective cs) ket (Sum.elim x₁ x₂) = _
    rw [applyCircuit_cons, applyCircuit_cons, ih]
    congr 1
    funext y₁
    exact apply_mapGate_inl g ket y₁ x₂

lemma apply_mapGate_inr {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (g : Gate ι₂) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    (mapGate Sum.inr Sum.inr_injective g).apply ket (Sum.elim x₁ x₂) =
      g.apply (fun y₂ => ket (Sum.elim x₁ y₂)) x₂ := by
  cases g with
  | single q U =>
    simp only [mapGate, Gate.apply, Sum.elim_inr]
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
    simp only [mapGate, Gate.apply, Sum.elim_inr]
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

lemma applyCircuit_map_inr {ι₁ ι₂ : Type} [DecidableEq ι₁] [DecidableEq ι₂]
    (c : Circuit ι₂) (ket : Ket (ι₁ ⊕ ι₂)) (x₁ : ι₁ → Bool) (x₂ : ι₂ → Bool) :
    applyCircuit (mapCircuit Sum.inr Sum.inr_injective c) ket (Sum.elim x₁ x₂) =
      applyCircuit c (fun y₂ => ket (Sum.elim x₁ y₂)) x₂ := by
  induction c generalizing ket with
  | nil => simp [mapCircuit]
  | cons g cs ih =>
    change applyCircuit (mapGate Sum.inr Sum.inr_injective g ::
      mapCircuit Sum.inr Sum.inr_injective cs) ket (Sum.elim x₁ x₂) = _
    rw [applyCircuit_cons, applyCircuit_cons, ih]
    congr 1
    funext y₂
    exact apply_mapGate_inr g ket x₁ y₂

lemma apply_gate_smul {ι : Type} [DecidableEq ι] (g : Gate ι) (α : ℂ) (ket : Ket ι) :
    g.apply (fun x => α * ket x) = fun x => α * g.apply ket x := by
  funext x
  cases g with
  | single q U =>
    simp only [Gate.apply, Finset.mul_sum]
    refine Finset.sum_congr rfl fun b _ => ?_
    ring
  | cnot c t h =>
    simp [Gate.apply]

lemma applyCircuit_smul {ι : Type} [DecidableEq ι] (c : Circuit ι) (α : ℂ) (ket : Ket ι) :
    applyCircuit c (fun x => α * ket x) = fun x => α * applyCircuit c ket x := by
  induction c generalizing ket with
  | nil => simp
  | cons g cs ih =>
    simp only [applyCircuit_cons, apply_gate_smul, ih]

/-- Classical reversible (basis permutation) specification: `c` maps `|v⟩ ↦ |f v⟩`. -/
def ImplementsPerm {ι : Type} [DecidableEq ι] (c : Circuit ι) (f : Equiv.Perm (ι → Bool)) : Prop :=
  ∀ (ket : Ket ι) (x : ι → Bool), applyCircuit c ket x = ket (f.symm x)

lemma ImplementsPerm.nil {ι : Type} [DecidableEq ι] :
    ImplementsPerm ([] : Circuit ι) (1 : Equiv.Perm (ι → Bool)) := by
  intro ket x
  simp [Equiv.Perm.one_def]

lemma ImplementsPerm.append {ι : Type} [DecidableEq ι] {c₁ c₂ : Circuit ι}
    {f₁ f₂ : Equiv.Perm (ι → Bool)}
    (h₁ : ImplementsPerm c₁ f₁) (h₂ : ImplementsPerm c₂ f₂) :
    ImplementsPerm (c₁ ++ c₂) (f₂ * f₁) := by
  intro ket x
  rw [applyCircuit_append, h₂, h₁]
  rfl

lemma ImplementsPerm.adjoint {ι : Type} [DecidableEq ι] {c : Circuit ι}
    {f : Equiv.Perm (ι → Bool)} (h : ImplementsPerm c f) :
    ImplementsPerm (adjointCircuit c) f.symm := by
  intro ket x
  have h1 : applyCircuit c (fun y => ket (f y)) = ket := by
    funext z
    rw [h]
    simp
  have h2 := congrFun (applyCircuit_adjoint_left c (fun y => ket (f y))) x
  rw [h1] at h2
  simpa using h2

/-- Diagonal phase specification: `c` maps `|v⟩ ↦ φ v |v⟩`. -/
def ImplementsDiag {ι : Type} [DecidableEq ι] (c : Circuit ι) (φ : (ι → Bool) → ℂ) : Prop :=
  ∀ (ket : Ket ι) (x : ι → Bool), applyCircuit c ket x = φ x * ket x

lemma ImplementsDiag.nil {ι : Type} [DecidableEq ι] :
    ImplementsDiag ([] : Circuit ι) (fun _ => 1) := by
  intro ket x; simp

lemma ImplementsDiag.append {ι : Type} [DecidableEq ι] {c₁ c₂ : Circuit ι}
    {φ₁ φ₂ : (ι → Bool) → ℂ}
    (h₁ : ImplementsDiag c₁ φ₁) (h₂ : ImplementsDiag c₂ φ₂) :
    ImplementsDiag (c₁ ++ c₂) (fun x => φ₁ x * φ₂ x) := by
  intro ket x
  rw [applyCircuit_append, h₂, h₁]
  ring

/-- Conjugating a diagonal phase circuit `d` by a permutation circuit `c` evaluates the phase at `f x`
and automatically uncomputes all ancillas. -/
lemma ImplementsDiag.conjugate {ι : Type} [DecidableEq ι] {c d : Circuit ι}
    {f : Equiv.Perm (ι → Bool)} {φ : (ι → Bool) → ℂ}
    (hc : ImplementsPerm c f) (hd : ImplementsDiag d φ) :
    ImplementsDiag (c ++ d ++ adjointCircuit c) (fun x => φ (f x)) := by
  intro ket x
  have hadj := hc.adjoint
  simp only [applyCircuit_append]
  rw [hadj]
  simp only [Equiv.symm_symm]
  rw [hd, hc]
  simp

/-! #### Section 2: Single-qubit gates, Toffoli, Fredkin, and Ripple Comparator -/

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
  simp only [applyCircuit_cons, applyCircuit_nil, Gate.apply, scalarPhaseU,
    Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, Fintype.sum_bool]
  cases hxq : x q <;> simp [hxq, update_eq_self_of_eq hxq]

lemma implementsDiag_phase {ι : Type} [DecidableEq ι] (q : ι) (θ : ℝ) :
    ImplementsDiag [.single q (phaseU θ)]
      (fun x => if x q then Complex.exp (Complex.I * (θ : ℂ)) else 1) := by
  intro ket x
  simp only [applyCircuit_cons, applyCircuit_nil, Gate.apply, phaseU, Matrix.diagonal,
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
  simp only [applyCircuit_cons, applyCircuit_nil, Gate.apply, xU, flipPerm, Equiv.coe_fn_symm_mk]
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

/-- Applying `vU⁻¹`, then diagonal `e^{±iθ}` on wire `q`, then `vU`, acts as `R_y(2θ)` on `|0⟩_q`. -/
lemma apply_vU_diag_vU_inv {ι : Type} [DecidableEq ι] (q : ι) (θ : (ι → Bool) → ℝ)
    (hθ : ∀ x b, θ (Function.update x q b) = θ x)
    (ket : Ket ι) (x : ι → Bool) (h0 : ket (Function.update x q true) = 0) :
    (Gate.single q vU).apply
      (fun y => Complex.exp (Complex.I * (if y q then (θ y : ℂ) else -(θ y : ℂ))) *
        (Gate.single q vU⁻¹).apply ket y) x =
    (if x q then (Real.sin (θ x) : ℂ) else (Real.cos (θ x) : ℂ)) *
      ket (Function.update x q false) := by
  have hvInv : (vU⁻¹).val = star vU.val := by
    have h1 : (vU⁻¹).val = (vU⁻¹).val * (vU.val * star vU.val) := by
      rw [Matrix.mem_unitaryGroup_iff.mp vU.prop, mul_one]
    have h2 : (vU⁻¹).val * vU.val = 1 := by
      have h := congrArg Subtype.val (inv_mul_cancel vU)
      simpa using h
    rw [← Matrix.mul_assoc, h2, one_mul] at h1
    exact h1
  have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
    norm_cast
    exact Real.sq_sqrt (by norm_num)
  have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
  simp only [Gate.apply, Fintype.sum_bool, Function.update_self, Function.update_idem, hθ, h0,
    mul_zero, add_zero, zero_add]
  rw [hvInv]
  simp only [vU, Matrix.of_apply, Matrix.star_apply, Complex.star_def, map_div₀, map_one, map_neg,
    Complex.conj_I, Complex.conj_ofReal]
  have hcos : ((Real.cos (θ x) : ℝ) : ℂ) =
      (Complex.exp (Complex.I * (θ x : ℂ)) + Complex.exp (-(Complex.I * (θ x : ℂ)))) / 2 := by
    rw [Complex.ofReal_cos, Complex.cos]
    congr 1; ring_nf
  have hsin : ((Real.sin (θ x) : ℝ) : ℂ) =
      Complex.I * (Complex.exp (-(Complex.I * (θ x : ℂ))) - Complex.exp (Complex.I * (θ x : ℂ))) / 2 := by
    rw [Complex.ofReal_sin, Complex.sin]
    rw [div_eq_div_iff (by simp [Complex.I_ne_zero]) (by norm_num)]
    ring_nf
  cases hxq : x q
  · simp only [Bool.false_eq_true, ↓reduceIte]
    rw [hcos]
    field_simp [hne]
    rw [show ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 from hs]
    ring
  · simp only [↓reduceIte]
    rw [hsin]
    field_simp [hne]
    rw [show ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 from hs]
    ring_nf
    simp [Complex.I_sq]

/-- 6-CNOT CCZ circuit using `4(abc) = a + b + c - (a⊕b) - (a⊕c) - (b⊕c) + (a⊕b⊕c)`. -/
def cczCircuit {ι : Type} (a b c : ι) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) : Circuit ι :=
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

lemma cnotCount_cczCircuit {ι : Type} (a b c : ι) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    cnotCount (cczCircuit a b c hab hac hbc) = 6 := by
  simp [cczCircuit, Gate.isCnot]

lemma implementsDiag_ccz {ι : Type} [DecidableEq ι] (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ImplementsDiag (cczCircuit a b c hab hac hbc)
      (fun x => if x a && x b && x c then (-1 : ℂ) else 1) := by
  intro ket x
  have hba : b ≠ a := hab.symm
  have hca : c ≠ a := hac.symm
  have hcb : c ≠ b := hbc.symm
  -- Rewrite each phaseU gate cleanly on a ket
  have hph : ∀ (q : ι) (θ : ℝ) (k : Ket ι) (y : ι → Bool),
      (Gate.single q (phaseU θ)).apply k y =
        (if y q then Complex.exp (Complex.I * (θ : ℂ)) else 1) * k y := by
    intro q θ k y
    simpa using implementsDiag_phase q θ k y
  have hcnot : ∀ (u v : ι) (huv : u ≠ v) (k : Ket ι) (y : ι → Bool),
      (Gate.cnot u v huv).apply k y = k (if y u then Function.update y v (!(y v)) else y) := by
    intro u v huv k y; rfl
  have h0 : ∀ z : ℂ, z = 0 → Complex.exp z * ket x = ket x := by
    intro z hz; simp [hz]
  have hpi : ∀ z : ℂ, z = (Real.pi : ℂ) * Complex.I → Complex.exp z * ket x = -(ket x) := by
    intro z hz; rw [hz, Complex.exp_pi_mul_I]; ring
  simp only [cczCircuit, applyCircuit_cons, applyCircuit_nil, hph, hcnot]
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
    Circuit ι :=
  [.single c hU] ++ cczCircuit a b c hab hac hbc ++ [.single c hU]

lemma cnotCount_toffoliCircuit {ι : Type} (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    cnotCount (toffoliCircuit a b c hab hac hbc) = 6 := by
  simp [toffoliCircuit, cnotCount_cczCircuit, Gate.isCnot]

lemma implementsPerm_toffoli {ι : Type} [DecidableEq ι] (a b c : ι)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ImplementsPerm (toffoliCircuit a b c hab hac hbc) (toffoliPerm a b c hac hbc) := by
  intro ket x
  have hs : ((Real.sqrt 2 : ℝ) : ℂ) ^ 2 = 2 := by
    norm_cast
    exact Real.sq_sqrt (by norm_num)
  have hne : ((Real.sqrt 2 : ℝ) : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2))
  simp only [toffoliCircuit, applyCircuit_append, applyCircuit_cons, applyCircuit_nil]
  rw [show applyCircuit (cczCircuit a b c hab hac hbc) ((Gate.single c hU).apply ket) =
      fun y => (if y a && y b && y c then (-1 : ℂ) else 1) * (Gate.single c hU).apply ket y by
    funext y; exact implementsDiag_ccz a b c hab hac hbc _ y]
  simp only [Gate.apply, Fintype.sum_bool, Function.update_self, Function.update_idem,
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
    Circuit ι :=
  [.cnot b a hab.symm] ++ toffoliCircuit c a b hca hcb hab ++ [.cnot b a hab.symm]

lemma cnotCount_fredkinCircuit {ι : Type} (c a b : ι)
    (hca : c ≠ a) (hcb : c ≠ b) (hab : a ≠ b) :
    cnotCount (fredkinCircuit c a b hca hcb hab) = 8 := by
  simp [fredkinCircuit, cnotCount_toffoliCircuit, Gate.isCnot]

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

/-! #### Bitstring ↔ Nat encoding and Ripple Unsigned Comparator -/

def bitsToNat {w : ℕ} (v : Fin w → Bool) : ℕ :=
  ∑ k : Fin w, if v k then 2 ^ k.val else 0

lemma bitsToNat_lt {w : ℕ} (v : Fin w → Bool) : bitsToNat v < 2 ^ w := by
  induction w with
  | zero => simp [bitsToNat]
  | succ w ih =>
    rw [bitsToNat, Fin.sum_univ_castSucc]
    have hlo : ∑ i : Fin w, (if v i.castSucc then 2 ^ i.castSucc.val else 0) < 2 ^ w :=
      ih (fun i => v i.castSucc)
    have hhi : (if v (Fin.last w) then 2 ^ (Fin.last w).val else 0) ≤ 2 ^ w := by
      split_ifs <;> simp
    have : 2 ^ (w + 1) = 2 ^ w + 2 ^ w := by ring
    omega

def natToBits {w : ℕ} (n : ℕ) : Fin w → Bool :=
  fun k => n.testBit k.val

lemma bitsToNat_natToBits {w : ℕ} (n : ℕ) (hn : n < 2 ^ w) :
    bitsToNat (natToBits (w := w) n) = n := by
  induction w generalizing n with
  | zero =>
    simp [bitsToNat]; omega
  | succ w ih =>
    rw [bitsToNat, Fin.sum_univ_succ]
    have hhalf : n / 2 < 2 ^ w := by
      have : 2 ^ (w + 1) = 2 * 2 ^ w := by ring
      omega
    have hrest :
        (∑ i : Fin w, if natToBits (w := w + 1) n i.succ then 2 ^ i.succ.val else 0) =
        2 * bitsToNat (natToBits (w := w) (n / 2)) := by
      rw [bitsToNat, Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => ?_
      simp only [natToBits, Fin.val_succ, Nat.testBit_succ]
      by_cases h : (n / 2).testBit i.val = true
      · simp [h, pow_succ']
      · simp [h]
    rw [hrest, ih (n / 2) hhalf]
    simp only [natToBits, Fin.val_zero, pow_zero, Nat.testBit_zero]
    have hmod : n % 2 = 0 ∨ n % 2 = 1 := Nat.mod_two_eq_zero_or_one n
    rcases hmod with h | h <;> simp [h] <;> omega

lemma natToBits_bitsToNat {w : ℕ} (v : Fin w → Bool) :
    natToBits (w := w) (bitsToNat v) = v := by
  induction w with
  | zero => funext k; exact k.elim0
  | succ w ih =>
    have hsplit : bitsToNat v = (if v 0 then 1 else 0) + 2 * bitsToNat (fun i : Fin w => v i.succ) := by
      rw [bitsToNat, Fin.sum_univ_succ, bitsToNat, Finset.mul_sum]
      simp only [Fin.val_zero, pow_zero]
      congr 1
      refine Finset.sum_congr rfl fun i _ => ?_
      by_cases h : v i.succ = true
      · simp [h, pow_succ']
      · simp [h]
    funext k
    refine Fin.cases ?_ ?_ k
    · simp only [natToBits, Fin.val_zero, Nat.testBit_zero, hsplit]
      cases v 0 <;> simp
    · intro i
      simp only [natToBits, Fin.val_succ, Nat.testBit_succ, hsplit]
      have hdiv : ((if v 0 then 1 else 0) + 2 * bitsToNat (fun j : Fin w => v j.succ)) / 2 =
          bitsToNat (fun j : Fin w => v j.succ) := by
        cases v 0 <;> simp <;> omega
      rw [hdiv]
      exact congrFun (ih (fun j : Fin w => v j.succ)) i

/-- Pure Boolean recursion for unsigned `<` on `k` LSBs. -/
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
  | zero => simp [ltRec, bitsToNat]
  | succ k ih =>
    have hk' : k ≤ w := Nat.le_of_succ_le hk
    rw [ltRec, ih hk']
    have hA :
        bitsToNat (fun i : Fin (k + 1) => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩) =
        bitsToNat (fun i : Fin k => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩) +
          (if a ⟨k, hk⟩ then 2 ^ k else 0) := by
      rw [bitsToNat, Fin.sum_univ_castSucc, bitsToNat]; rfl
    have hB :
        bitsToNat (fun i : Fin (k + 1) => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk⟩) =
        bitsToNat (fun i : Fin k => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩) +
          (if b ⟨k, hk⟩ then 2 ^ k else 0) := by
      rw [bitsToNat, Fin.sum_univ_castSucc, bitsToNat]; rfl
    have hAlt := bitsToNat_lt (fun i : Fin k => a ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩)
    have hBlt := bitsToNat_lt (fun i : Fin k => b ⟨i.val, Nat.lt_of_lt_of_le i.isLt hk'⟩)
    rw [hA, hB]
    cases ha : a ⟨k, hk⟩ <;> cases hb : b ⟨k, hk⟩ <;> simp [ltStep] <;> omega

/-- Reversible unsigned comparator circuit for `w ≥ 1` bits, writing `bitsToNat a < bitsToNat b`
into `S ⟨w - 1, _⟩ 2` without modifying any wire outside `S`. -/
structure LtWires (ι : Type) (w : ℕ) where
  A : Fin w → ι
  B : Fin w → ι
  S : Fin w → Fin 3 → ι
  hS_inj : ∀ k₁ r₁ k₂ r₂, S k₁ r₁ = S k₂ r₂ → k₁ = k₂ ∧ r₁ = r₂
  hAS : ∀ i k r, A i ≠ S k r
  hBS : ∀ i k r, B i ≠ S k r

def ltBitCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) (k : Fin w) : Circuit ι :=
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

lemma cnotCount_ltBitCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) (k : Fin w) :
    cnotCount (ltBitCircuit W k) ≤ 11 := by
  unfold ltBitCircuit
  split_ifs <;> simp [cnotCount_toffoliCircuit, Gate.isCnot]

def ltPrefixCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) : (k : ℕ) → k ≤ w → Circuit ι
  | 0, _ => []
  | k + 1, hk => ltPrefixCircuit W k (Nat.le_of_succ_le hk) ++ ltBitCircuit W ⟨k, hk⟩

def ltCircuit {ι : Type} {w : ℕ} (W : LtWires ι w) : Circuit ι :=
  ltPrefixCircuit W w le_rfl

lemma cnotCount_ltPrefixCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) (k : ℕ) (hk : k ≤ w) :
    cnotCount (ltPrefixCircuit W k hk) ≤ 11 * k := by
  induction k with
  | zero => simp [ltPrefixCircuit]
  | succ k ih =>
    simp only [ltPrefixCircuit, cnotCount_append]
    have h1 := ih (Nat.le_of_succ_le hk)
    have h2 := cnotCount_ltBitCircuit_le W ⟨k, hk⟩
    omega

lemma cnotCount_ltCircuit_le {ι : Type} {w : ℕ} (W : LtWires ι w) :
    cnotCount (ltCircuit W) ≤ 11 * w :=
  cnotCount_ltPrefixCircuit_le W w le_rfl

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
      -- Evaluate step by step so Lean does not expand nested updates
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

/-! #### Section 3: Batcher's Bitonic Sorting Network and 0-1 Principle -/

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

/-- 0-1 Principle: a comparator network that sorts every `Bool` vector sorts every `LinearOrder`. -/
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

/-- Map a comparator network through an injective index map. -/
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

/-- Index embeddings for lower half, upper half, and reversed upper half of `Fin (2^(k+1))`. -/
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

/-- Half-cleaner pair at index `i`. -/
def halfCleanerPair (k : ℕ) (i : Fin (2 ^ k)) : CompPair (2 ^ (k + 1)) :=
  ⟨(loEmb k i, hiEmb k i), fun h => by
    have := congrArg Fin.val h
    simp [loEmb, hiEmb] at this⟩

/-- Half-cleaner layer on `2^(k+1)` wires: compares `(i, i + 2^k)` for `i < 2^k`. -/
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

/-- Effect of `halfCleaner k` on a `Bool` vector: puts `min` in lower half and `max` in upper half. -/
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

/-- A `Bool` vector is bitonic iff it is `0*1*0*` (a contiguous `true` interval) or `1*0*1*`. -/
def IsBitonic {n : ℕ} (v : Fin n → Bool) : Prop :=
  (∃ a b : ℕ, a ≤ b ∧ b ≤ n ∧ ∀ i : Fin n, v i = decide (a ≤ i.val ∧ i.val < b)) ∨
  (∃ a b : ℕ, a ≤ b ∧ b ≤ n ∧ ∀ i : Fin n, v i = decide (¬ (a ≤ i.val ∧ i.val < b)))

lemma isBitonic_const {n : ℕ} (c : Bool) : IsBitonic (fun _ : Fin n => c) := by
  cases c
  · left; exact ⟨0, 0, le_rfl, Nat.zero_le n, fun i => by simp⟩
  · right; exact ⟨0, 0, le_rfl, Nat.zero_le n, fun i => by simp⟩

/-- Half-cleaner lemma for a `0*1*0*` bitonic vector. -/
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
  · -- Lower half is all `false`, upper half is bitonic
    have hlo : lo = fun _ => false := by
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
  · -- Upper half is all `true`, lower half is `[a, b - h)`
    have hhi : hi = fun _ => true := by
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

/-- Half-cleaner lemma for any bitonic `Bool` vector of length `2^(k+1)`. -/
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
    -- Combine into a single contiguous interval `[a, 2^(k+1) - c)` of `true`s!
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

/-- Main sorting theorem: `bitonicSort k` sorts any `LinearOrder` array of length `2^k`. -/
theorem bitonicSort_monotone {α : Type*} [LinearOrder α] (k : ℕ) (v : Fin (2 ^ k) → α) :
    Monotone (applyNet (bitonicSort k) v) :=
  zero_one_principle (bitonicSort k) (bitonicSort_monotone_bool k) v

/-- For a sorted permutation `v ∘ π` of `v`, any unique element `v i₀` lands at `π.symm i₀`,
whose index equals the number of elements strictly smaller than `v i₀`. -/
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

/-! #### Section 4: Batched Diagonal Gate `D^{⊗ 2^m}` via Bitonic Sort + Abel Summation -/

/-! ##### 4.1 Helper circuit combinators: `flipFinsetCircuit`, `swapRegCircuit`, `diagPhaseListCircuit` -/

def flipListPerm {ι : Type} [DecidableEq ι] (l : List ι) : Equiv.Perm (ι → Bool) where
  toFun x z := if z ∈ l then !(x z) else x z
  invFun x z := if z ∈ l then !(x z) else x z
  left_inv x := by funext z; by_cases h : z ∈ l <;> simp [h]
  right_inv x := by funext z; by_cases h : z ∈ l <;> simp [h]

def flipListCircuit {ι : Type} (l : List ι) : Circuit ι :=
  l.map (fun q => .single q xU)

lemma cnotCount_flipListCircuit {ι : Type} (l : List ι) :
    cnotCount (flipListCircuit l) = 0 := by
  induction l with
  | nil => rfl
  | cons q qs ih => simp [flipListCircuit, Gate.isCnot] at ih ⊢; exact ih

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
    change applyCircuit ([.single q xU] ++ flipListCircuit qs) ket x = _
    rw [hcomp]
    congr 1
    funext z
    simp only [Equiv.Perm.mul_def, Equiv.symm_trans_apply, flipListPerm, flipPerm,
      Equiv.coe_fn_symm_mk]
    by_cases hzq : z = q
    · rw [hzq]; simp [hl.1]
    · by_cases hzs : z ∈ qs <;> simp [hzq, hzs, Function.update_of_ne hzq]

def flipFinsetCircuit {ι : Type} [DecidableEq ι] (s : Finset ι) : Circuit ι :=
  flipListCircuit s.toList

lemma cnotCount_flipFinsetCircuit {ι : Type} [DecidableEq ι] (s : Finset ι) :
    cnotCount (flipFinsetCircuit s) = 0 :=
  cnotCount_flipListCircuit s.toList

lemma flipFinsetCircuit_spec {ι : Type} [DecidableEq ι] (s : Finset ι) :
    ∃ f : Equiv.Perm (ι → Bool),
      ImplementsPerm (flipFinsetCircuit s) f ∧
      ∀ x z, f x z = if z ∈ s then !(x z) else x z := by
  refine ⟨flipListPerm s.toList, implementsPerm_flipList s.toList (Finset.nodup_toList s), ?_⟩
  intro x z
  simp [flipListPerm]

/-- Controlled register swap of `w`-bit registers `A` and `B` controlled by `ctrl`. -/
structure SwapRegWires (ι : Type) (w : ℕ) where
  ctrl : ι
  A : Fin w → ι
  B : Fin w → ι
  hA_inj : Function.Injective A
  hB_inj : Function.Injective B
  hAB : ∀ i j, A i ≠ B j
  hcA : ∀ i, ctrl ≠ A i
  hcB : ∀ i, ctrl ≠ B i

def swapRegPrefix {ι : Type} {w : ℕ} (W : SwapRegWires ι w) : (k : ℕ) → k ≤ w → Circuit ι
  | 0, _ => []
  | k + 1, hk =>
    swapRegPrefix W k (Nat.le_of_succ_le hk) ++
    fredkinCircuit W.ctrl (W.A ⟨k, hk⟩) (W.B ⟨k, hk⟩)
      (W.hcA ⟨k, hk⟩) (W.hcB ⟨k, hk⟩) (W.hAB ⟨k, hk⟩ ⟨k, hk⟩)

def swapRegCircuit {ι : Type} {w : ℕ} (W : SwapRegWires ι w) : Circuit ι :=
  swapRegPrefix W w le_rfl

lemma cnotCount_swapRegPrefix {ι : Type} {w : ℕ} (W : SwapRegWires ι w) (k : ℕ) (hk : k ≤ w) :
    cnotCount (swapRegPrefix W k hk) = 8 * k := by
  induction k with
  | zero => simp [swapRegPrefix]
  | succ k ih =>
    simp only [swapRegPrefix, cnotCount_append, cnotCount_fredkinCircuit]
    rw [ih (Nat.le_of_succ_le hk)]
    omega

lemma cnotCount_swapRegCircuit {ι : Type} {w : ℕ} (W : SwapRegWires ι w) :
    cnotCount (swapRegCircuit W) = 8 * w :=
  cnotCount_swapRegPrefix W w le_rfl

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

/-- Diagonal circuit applying a list of single-qubit `phaseU` gates (0 CNOTs). -/
def diagPhaseList {ι : Type} (l : List (ι × ℝ)) : Circuit ι :=
  l.map (fun p => .single p.1 (phaseU p.2))

lemma cnotCount_diagPhaseList {ι : Type} (l : List (ι × ℝ)) :
    cnotCount (diagPhaseList l) = 0 := by
  induction l with
  | nil => rfl
  | cons p ps ih => simp [diagPhaseList, Gate.isCnot] at ih ⊢; exact ih

lemma implementsDiag_diagPhaseList {ι : Type} [DecidableEq ι] (l : List (ι × ℝ)) :
    ImplementsDiag (diagPhaseList l)
      (fun x => Complex.exp (Complex.I * (((l.map (fun p => if x p.1 then p.2 else 0)).sum : ℝ) : ℂ))) := by
  induction l with
  | nil =>
    intro ket x
    simp [diagPhaseList]
  | cons p ps ih =>
    intro ket x
    change applyCircuit ([.single p.1 (phaseU p.2)] ++ diagPhaseList ps) ket x = _
    rw [applyCircuit_append, ih, implementsDiag_phase]
    dsimp only
    have h1 : (if x p.1 then Complex.exp (Complex.I * (p.2 : ℂ)) else 1) =
        Complex.exp (Complex.I * ((if x p.1 then p.2 else 0 : ℝ) : ℂ)) := by
      cases x p.1 <;> simp
    rw [h1, ← mul_assoc, ← Complex.exp_add]
    congr 2
    simp only [List.map_cons, List.sum_cons, Complex.ofReal_add]
    ring

/-! ##### 4.2 Permutation lemmas for `netPerm` -/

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

/-! ##### 4.3 `DiagWire`, `sortAndPosCircuit`, `phaseCircuit`, and Abel Summation -/

def diagNet (m : ℕ) : List (CompPair (2 ^ (m + 1))) := bitonicSort (m + 1)

inductive DiagWire (m : ℕ) where
  | query (i : Fin (2 ^ m)) (b : Fin m)
  | queryFlag (i : Fin (2 ^ m))
  | markerKey (y : Fin (2 ^ m)) (b : Fin m)
  | markerFlag (y : Fin (2 ^ m))
  | compScratch (step : Fin (diagNet m).length) (b : Fin (m + 1)) (role : Fin 3)
  | pos (slot : Fin (2 ^ (m + 1))) (b : Fin (m + 1))
  deriving DecidableEq

/-- Unified record wire array: `2^(m+1)` records of `m+1` bits (LSB = isMarker flag, MSBs = key). -/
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

/-- Stage 1: Initialize markers (`markerFlag y = true`, `markerKey y b = y.testBit b`). -/
def initMarkersFinset (m : ℕ) : Finset (DiagWire m) :=
  (Finset.univ.image (fun y : Fin (2 ^ m) => DiagWire.markerFlag y)) ∪
  ((Finset.univ.filter (fun p : Fin (2 ^ m) × Fin m => p.1.val.testBit p.2.val = true)).image
    (fun p => DiagWire.markerKey p.1 p.2))

def initMarkersCircuit (m : ℕ) : Circuit (DiagWire m) :=
  flipFinsetCircuit (initMarkersFinset m)

lemma cnotCount_initMarkersCircuit (m : ℕ) : cnotCount (initMarkersCircuit m) = 0 :=
  cnotCount_flipFinsetCircuit _

/-- Stage 2: One CAS step of the bitonic sorting network. -/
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

def casStepCircuit (m : ℕ) (step : Fin (diagNet m).length) : Circuit (DiagWire m) :=
  ltCircuit (casLtWires m step) ++ swapRegCircuit (casSwapWires m step)

lemma cnotCount_casStepCircuit_le (m : ℕ) (step : Fin (diagNet m).length) :
    cnotCount (casStepCircuit m step) ≤ 19 * (m + 1) := by
  simp only [casStepCircuit, cnotCount_append, cnotCount_swapRegCircuit]
  have hlt := cnotCount_ltCircuit_le (casLtWires m step)
  omega

def sortPrefixCircuit (m : ℕ) : (t : ℕ) → t ≤ (diagNet m).length → Circuit (DiagWire m)
  | 0, _ => []
  | t + 1, ht => sortPrefixCircuit m t (Nat.le_of_succ_le ht) ++ casStepCircuit m ⟨t, ht⟩

def sortRecsCircuit (m : ℕ) : Circuit (DiagWire m) :=
  sortPrefixCircuit m (diagNet m).length le_rfl

lemma cnotCount_sortPrefixCircuit_le (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    cnotCount (sortPrefixCircuit m t ht) ≤ 19 * t * (m + 1) := by
  induction t with
  | zero => simp [sortPrefixCircuit]
  | succ t ih =>
    simp only [sortPrefixCircuit, cnotCount_append]
    have h1 := ih (Nat.le_of_succ_le ht)
    have h2 := cnotCount_casStepCircuit_le m ⟨t, ht⟩
    have hmul : 19 * (t + 1) * (m + 1) = 19 * t * (m + 1) + 19 * (m + 1) := by ring
    omega

/-- Stage 3: Initialize `pos slot := slot` using `X` gates (0 CNOTs). -/
def initPosFinset (m : ℕ) : Finset (DiagWire m) :=
  (Finset.univ.filter (fun p : Fin (2 ^ (m + 1)) × Fin (m + 1) =>
    p.1.val.testBit p.2.val = true)).image (fun p => DiagWire.pos p.1 p.2)

def initPosCircuit (m : ℕ) : Circuit (DiagWire m) :=
  flipFinsetCircuit (initPosFinset m)

lemma cnotCount_initPosCircuit (m : ℕ) : cnotCount (initPosCircuit m) = 0 :=
  cnotCount_flipFinsetCircuit _

/-- Stage 4: Unsort `pos` by replaying the saved swaps in reverse order. -/
def posSwapWires (m : ℕ) (step : Fin (diagNet m).length) : SwapRegWires (DiagWire m) (m + 1) where
  ctrl := .compScratch step ⟨m, Nat.lt_succ_self m⟩ 2
  A := fun b => .pos (diagNet m)[step].val.1 b
  B := fun b => .pos (diagNet m)[step].val.2 b
  hA_inj := fun _ _ h => by injection h
  hB_inj := fun _ _ h => by injection h
  hAB := fun _ _ h => by injection h with hs _; exact (diagNet m)[step].prop hs
  hcA := fun _ h => by injection h
  hcB := fun _ h => by injection h

def unsortPrefixCircuit (m : ℕ) : (t : ℕ) → t ≤ (diagNet m).length → Circuit (DiagWire m)
  | 0, _ => []
  | t + 1, ht =>
    swapRegCircuit (posSwapWires m ⟨t, ht⟩) ++ unsortPrefixCircuit m t (Nat.le_of_succ_le ht)

def unsortPosCircuit (m : ℕ) : Circuit (DiagWire m) :=
  unsortPrefixCircuit m (diagNet m).length le_rfl

lemma cnotCount_unsortPrefixCircuit (m : ℕ) (t : ℕ) (ht : t ≤ (diagNet m).length) :
    cnotCount (unsortPrefixCircuit m t ht) = 8 * t * (m + 1) := by
  induction t with
  | zero => simp [unsortPrefixCircuit]
  | succ t ih =>
    simp only [unsortPrefixCircuit, cnotCount_append, cnotCount_swapRegCircuit]
    rw [ih (Nat.le_of_succ_le ht)]
    ring

def sortAndPosCircuit (m : ℕ) : Circuit (DiagWire m) :=
  initMarkersCircuit m ++ sortRecsCircuit m ++ initPosCircuit m ++ unsortPosCircuit m

lemma cnotCount_sortAndPosCircuit_le (m : ℕ) :
    cnotCount (sortAndPosCircuit m) ≤ 54 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [sortAndPosCircuit, cnotCount_append, cnotCount_initMarkersCircuit,
    cnotCount_initPosCircuit, zero_add, add_zero, sortRecsCircuit, unsortPosCircuit]
  have h1 := cnotCount_sortPrefixCircuit_le m (diagNet m).length le_rfl
  have h2 := cnotCount_unsortPrefixCircuit m (diagNet m).length le_rfl
  have hL : (diagNet m).length ≤ (m + 1) ^ 2 * 2 ^ (m + 1) := length_bitonicSort_le (m + 1)
  have hpow : 2 ^ (m + 1) = 2 * 2 ^ m := by ring
  have h3 : (19 * (diagNet m).length * (m + 1) + 8 * (diagNet m).length * (m + 1)) =
      27 * (diagNet m).length * (m + 1) := by ring
  have h4 : 27 * (diagNet m).length * (m + 1) ≤ 27 * ((m + 1) ^ 2 * (2 * 2 ^ m)) * (m + 1) := by
    have : (diagNet m).length ≤ (m + 1) ^ 2 * (2 * 2 ^ m) := hpow ▸ hL
    exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ this)
  have h5 : 27 * ((m + 1) ^ 2 * (2 * 2 ^ m)) * (m + 1) = 54 * 2 ^ m * (m + 1) ^ 3 := by ring
  omega

/-- Specification of `sortPrefixCircuit m t ht`. -/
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
          decide (recVal m y₁ (diagNet m)[step].val.2 < recVal m y₁ (diagNet m)[step].val.1) := by
        have h := hlt_val y₁ hfresh_step
        exact h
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

/-- Specification of `unsortPrefixCircuit m t ht`: applies `(netPerm (take t) v₀).symm` to `pos`. -/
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

/-- Full classical specification of `sortAndPosCircuit m`:
when all non-query wires start as `false`, `pos (2^m + y)` ends holding `y + ∑_{z ≤ y} h_z`. -/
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
  -- Compute `recVal m x1` explicitly
  have hx1_q : ∀ i b, x1 (.query i b) = x (.query i b) := by
    intro i b
    rw [show x1 _ = _ from hfm_val x (.query i b)]
    have hnot : DiagWire.query i b ∉ initMarkersFinset m := by
      simp [initMarkersFinset]
    simp [hnot]
  have hx1_qf : ∀ i, x1 (.queryFlag i) = false := by
    intro i
    rw [show x1 _ = _ from hfm_val x (.queryFlag i)]
    have hnot : DiagWire.queryFlag i ∉ initMarkersFinset m := by
      simp [initMarkersFinset]
    simp [hnot, hx (.queryFlag i) trivial]
  have hx1_mf : ∀ z, x1 (.markerFlag z) = true := by
    intro z
    rw [show x1 _ = _ from hfm_val x (.markerFlag z)]
    have hmem : DiagWire.markerFlag z ∈ initMarkersFinset m := by
      simp [initMarkersFinset]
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
    have hnot : DiagWire.compScratch s b r ∉ initMarkersFinset m := by
      simp [initMarkersFinset]
    simp [hnot, hx (.compScratch s b r) trivial]
  have hx1_pos : ∀ slot b, x1 (.pos slot b) = false := by
    intro slot b
    rw [show x1 _ = _ from hfm_val x (.pos slot b)]
    have hnot : DiagWire.pos slot b ∉ initMarkersFinset m := by
      simp [initMarkersFinset]
    simp [hnot, hx (.pos slot b) trivial]
  have hv0 : ∀ slot : Fin (2 ^ (m + 1)),
      recVal m x1 slot =
        if hs : slot.val < 2 ^ m then
          2 * bitsToNat (fun b : Fin m => x (.query ⟨slot.val, hs⟩ b))
        else
          2 * (slot.val - 2 ^ m) + 1 := by
    intro slot
    unfold recVal
    rw [bitsToNat, Fin.sum_univ_succ]
    simp only [Fin.val_zero, pow_zero]
    by_cases hs : slot.val < 2 ^ m
    · rw [dif_pos hs]
      have h0 : x1 (recWire m slot 0) = false := by
        simp [recWire, hs, hx1_qf]
      have hrest :
          (∑ i : Fin m, if x1 (recWire m slot i.succ) then 2 ^ i.succ.val else 0) =
          2 * bitsToNat (fun b : Fin m => x (.query ⟨slot.val, hs⟩ b)) := by
        rw [bitsToNat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hwire : recWire m slot i.succ = .query ⟨slot.val, hs⟩ i := by
          unfold recWire
          simp [hs]
        rw [hwire, hx1_q]
        by_cases hb : x (.query ⟨slot.val, hs⟩ i) = true
        · simp [hb, pow_succ']
        · simp [hb]
      rw [h0, hrest]; simp
    · rw [dif_neg hs]
      have hy_lt : slot.val - 2 ^ m < 2 ^ m := by have := slot.isLt; omega
      have h0 : x1 (recWire m slot 0) = true := by
        unfold recWire
        simp [hs, hx1_mf]
      have hrest :
          (∑ i : Fin m, if x1 (recWire m slot i.succ) then 2 ^ i.succ.val else 0) =
          2 * (slot.val - 2 ^ m) := by
        have hbn := bitsToNat_natToBits (w := m) (slot.val - 2 ^ m) hy_lt
        rw [← hbn, bitsToNat, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hwire : recWire m slot i.succ = .markerKey ⟨slot.val - 2 ^ m, hy_lt⟩ i := by
          unfold recWire
          simp [hs]
        rw [hwire, hx1_mk]
        simp only [natToBits]
        by_cases hb : (slot.val - 2 ^ m).testBit i.val = true
        · simp [hb, pow_succ']
        · simp [hb]
      rw [h0, hrest]; simp; omega
  -- After Stage 2 (`sortRecsCircuit`)
  obtain ⟨_, hbits₂⟩ := hfs_spec x1 (fun s b r _ => hx1_sc s b r)
  have hx2_pos : ∀ slot b, x2 (.pos slot b) = false := fun slot b =>
    (hfs_pos x1 slot b).trans (hx1_pos slot b)
  -- After Stage 3 (`initPosCircuit`)
  have hx3_sc : ∀ s b r, x3 (.compScratch s b r) = x2 (.compScratch s b r) := by
    intro s b r
    rw [show x3 _ = _ from hfp_val x2 (.compScratch s b r)]
    have hnot : DiagWire.compScratch s b r ∉ initPosFinset m := by
      simp [initPosFinset]
    simp [hnot]
  have hx3_posVal : ∀ slot : Fin (2 ^ (m + 1)), posVal m x3 slot = slot.val := by
    intro slot
    unfold posVal
    have heq : (fun b : Fin (m + 1) => x3 (.pos slot b)) = natToBits (w := m + 1) slot.val := by
      funext b
      rw [show x3 _ = _ from hfp_val x2 (.pos slot b), hx2_pos slot b]
      have hmem : DiagWire.pos slot b ∈ initPosFinset m ↔ slot.val.testBit b.val = true := by
        simp [initPosFinset]
      simp only [natToBits]
      cases htb : slot.val.testBit b.val <;> simp [hmem, htb]
    rw [heq]
    exact bitsToNat_natToBits slot.val slot.isLt
  -- After Stage 4 (`unsortPosCircuit`)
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
  -- Apply `sorted_unique_pos` + `bitonicSort_monotone`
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
  -- Partition `{j | recVal m x1 j < 2*y + 1}` into query slots (`< 2^m`) and marker slots (`≥ 2^m`)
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

/-- Abel summation identity on `Fin N` (`N ≥ 1`). -/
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
    -- Rewrite as a telescoping sum over `k ∈ [z.val, N - 1)`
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
  -- Swap sums and apply `htele`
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

/-- Phase circuit on the marker `pos` registers + one global scalar phase gate (0 CNOTs). -/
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

def phaseCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) : Circuit (DiagWire m) :=
  [.single (.queryFlag ⟨0, Nat.two_pow_pos m⟩) (scalarPhaseU (diagConstPhase m θ))] ++
  diagPhaseList (diagPhaseAngles m θ)

lemma cnotCount_phaseCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    cnotCount (phaseCircuit m θ) = 0 := by
  simp [phaseCircuit, cnotCount_diagPhaseList, Gate.isCnot]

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
  rw [phaseCircuit, applyCircuit_append, implementsDiag_diagPhaseList, implementsDiag_scalarPhase]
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
    unfold posVal bitsToNat
    rw [Nat.cast_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun b _ => ?_
    split_ifs <;> simp
  rw [hsum, Complex.ofReal_add]
  ring

/-- The complete batched diagonal gate `D^{⊗ 2^m}` on `DiagWire m`. -/
def batchedDiagCircuit (m : ℕ) (θ : (Fin m → Bool) → ℝ) : Circuit (DiagWire m) :=
  sortAndPosCircuit m ++ phaseCircuit m θ ++ adjointCircuit (sortAndPosCircuit m)

lemma cnotCount_batchedDiagCircuit_le (m : ℕ) (θ : (Fin m → Bool) → ℝ) :
    cnotCount (batchedDiagCircuit m θ) ≤ 108 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [batchedDiagCircuit, cnotCount_append, cnotCount_phaseCircuit,
    cnotCount_adjointCircuit, add_zero]
  have h := cnotCount_sortAndPosCircuit_le m
  have h2 : 54 * 2 ^ m * (m + 1) ^ 3 + 54 * 2 ^ m * (m + 1) ^ 3 = 108 * 2 ^ m * (m + 1) ^ 3 := by ring
  omega

/-- Main theorem for Section 4: `batchedDiagCircuit m θ` implements a diagonal unitary that
equals `∏_{i < 2^m} exp(i θ(query_i))` on every basis state with all ancillas `false`. -/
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
  -- Compute the exponent in `φ x`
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

/-! #### Section 5: Grover-Rudolph Batched Exact State Preparation for `r ≤ 2^m` -/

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

/-- Product ket across `r` copies with different single-copy states `φ : Fin r → Ket (Fin m)`
and clean zero ancillas. -/
def cleanMixedKet {m r a : ℕ} (φ : Fin r → Ket (Fin m)) : Ket (Wire m r a) :=
  fun x =>
    if ∀ k : Fin a, x (.inr k) = false then
      ∏ i : Fin r, φ i (fun q => x (.inl (i, q)))
    else 0

def cleanProductKet {m : ℕ} (φ : Ket (Fin m)) (r a : ℕ) : Ket (Wire m r a) :=
  cleanMixedKet (m := m) (r := r) (a := a) (fun _ => φ)

lemma cleanProductKet_zeroKet (m r a : ℕ) :
    cleanProductKet (zeroKet (Fin m)) r a = zeroKet (Wire m r a) := by
  funext x
  unfold cleanProductKet cleanMixedKet zeroKet
  by_cases hanc : ∀ k : Fin a, x (.inr k) = false
  · rw [if_pos hanc]
    by_cases hout : ∀ (i : Fin r) (q : Fin m), x (.inl (i, q)) = false
    · have hall : ∀ w : Wire m r a, x w = false := by
        intro w; cases w with
        | inl p => exact hout p.1 p.2
        | inr k => exact hanc k
      rw [if_pos hall]
      refine Finset.prod_eq_one fun i _ => ?_
      exact if_pos (fun q => hout i q)
    · have hnotall : ¬ (∀ w : Wire m r a, x w = false) := by
        intro hall; exact hout (fun i q => hall (.inl (i, q)))
      rw [if_neg hnotall]
      push Not at hout
      obtain ⟨i₀, q₀, hq₀⟩ := hout
      have hnot : ¬ (∀ q : Fin m, x (.inl (i₀, q)) = false) := fun h => hq₀ (h q₀)
      exact Finset.prod_eq_zero (Finset.mem_univ i₀) (if_neg hnot)
  · have hnotall : ¬ (∀ w : Wire m r a, x w = false) := by
      intro hall; exact hanc (fun k => hall (.inr k))
    rw [if_neg hanc, if_neg hnotall]

lemma apply_single_cleanMixedKet {m r a : ℕ} (φ : Fin r → Ket (Fin m))
    (i₀ : Fin r) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    (Gate.single (.inl (i₀, q)) U).apply (cleanMixedKet (a := a) φ) =
      cleanMixedKet (a := a) (Function.update φ i₀ ((Gate.single q U).apply (φ i₀))) := by
  funext x
  simp only [Gate.apply, cleanMixedKet]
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
    · simp [Function.update_self, Gate.apply]
    · refine Finset.prod_congr rfl fun i hi => ?_
      rw [Function.update_of_ne (Finset.mem_erase.mp hi).1]
  · simp [hanc, hanc_upd]

def parallelSinglePrefix {m : ℕ} (r a : ℕ) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    (t : ℕ) → t ≤ r → Circuit (Wire m r a)
  | 0, _ => []
  | t + 1, ht => parallelSinglePrefix r a q U t (Nat.le_of_succ_le ht) ++ [.single (.inl (⟨t, ht⟩, q)) U]

def parallelSingleCircuit {m : ℕ} (r a : ℕ) (q : Fin m) (U : Matrix.unitaryGroup Bool ℂ) :
    Circuit (Wire m r a) :=
  parallelSinglePrefix r a q U r le_rfl

lemma cnotCount_parallelSinglePrefix {m : ℕ} (r a : ℕ) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) (t : ℕ) (ht : t ≤ r) :
    cnotCount (parallelSinglePrefix r a q U t ht) = 0 := by
  induction t with
  | zero => rfl
  | succ t ih => simp [parallelSinglePrefix, ih (Nat.le_of_succ_le ht), Gate.isCnot]

lemma cnotCount_parallelSingleCircuit {m : ℕ} (r a : ℕ) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) :
    cnotCount (parallelSingleCircuit r a q U) = 0 :=
  cnotCount_parallelSinglePrefix r a q U r le_rfl

lemma apply_parallelSingleCircuit {m r a : ℕ} (φ : Ket (Fin m)) (q : Fin m)
    (U : Matrix.unitaryGroup Bool ℂ) :
    applyCircuit (parallelSingleCircuit r a q U) (cleanProductKet φ r a) =
      cleanProductKet ((Gate.single q U).apply φ) r a := by
  have haux : ∀ (t : ℕ) (ht : t ≤ r),
      applyCircuit (parallelSinglePrefix r a q U t ht) (cleanProductKet φ r a) =
        cleanMixedKet (m := m) (r := r) (a := a) (fun i => if i.val < t then (Gate.single q U).apply φ else φ) := by
    intro t
    induction t with
    | zero =>
      intro _; simp [parallelSinglePrefix, cleanProductKet]
    | succ t ih =>
      intro ht
      rw [parallelSinglePrefix, applyCircuit_append, ih (Nat.le_of_succ_le ht)]
      simp only [applyCircuit_cons, applyCircuit_nil]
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
  unfold cleanProductKet
  congr 1
  funext i
  simp [i.isLt]

/-- Padded batched diagonal circuit implementing `D(θ)^{⊗ r}` on `Wire m r (ancCount m r)`
for any `r ≤ 2^m`. -/
def paddedBatchedDiagCircuit (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ) :
    Circuit (Wire m r (ancCount m r)) :=
  let e := diagEquiv m r hr
  mapCircuit e e.injective (batchedDiagCircuit m θ) ++
  [.single (e (.queryFlag ⟨0, Nat.two_pow_pos m⟩))
    (scalarPhaseU (-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false))))]

lemma cnotCount_paddedBatchedDiagCircuit_le (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ) :
    cnotCount (paddedBatchedDiagCircuit m r hr θ) ≤ 108 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [paddedBatchedDiagCircuit, cnotCount_append, cnotCount_mapCircuit,
    cnotCount_cons, cnotCount_nil, Gate.isCnot, Bool.false_eq_true, ↓reduceIte, add_zero]
  exact cnotCount_batchedDiagCircuit_le m θ

lemma apply_paddedBatchedDiagCircuit (m r : ℕ) (hr : r ≤ 2 ^ m) (θ : (Fin m → Bool) → ℝ)
    (φ : Ket (Fin m)) :
    applyCircuit (paddedBatchedDiagCircuit m r hr θ) (cleanProductKet φ r (ancCount m r)) =
      cleanProductKet (fun y => Complex.exp (Complex.I * (θ y : ℂ)) * φ y) r (ancCount m r) := by
  let e := diagEquiv m r hr
  obtain ⟨φ_diag, hdiag, hdiag_val⟩ := batchedDiagCircuit_spec m θ
  funext x
  rw [paddedBatchedDiagCircuit, applyCircuit_append, implementsDiag_scalarPhase]
  rw [applyCircuit_map_equiv e, hdiag]
  dsimp only
  have hket_eq : cleanProductKet φ r (ancCount m r) ((x ∘ e) ∘ e.symm) =
      cleanProductKet φ r (ancCount m r) x := by
    congr 1; funext w; simp
  rw [hket_eq]
  unfold cleanProductKet cleanMixedKet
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
    -- Split `∏ i : Fin (2^m)` into `i < r` (real copies) and `i ≥ r` (dummy copies = `false`)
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
            ∏ i : Fin r, φ (fun q => x (.inl (i, q))))
        = (Complex.exp (Complex.I * ((-(((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false)) : ℝ) : ℂ)) *
            Complex.exp (Complex.I * (((2 ^ m - r : ℕ) : ℝ) * θ (fun _ => false) : ℝ))) *
          ((∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
            ∏ i : Fin r, φ (fun q => x (.inl (i, q)))) := by ring
      _ = (∏ i : Fin r, Complex.exp (Complex.I * (θ (fun b => x (.inl (i, b))) : ℂ))) *
            ∏ i : Fin r, φ (fun q => x (.inl (i, q))) := by rw [hcancel, one_mul]
      _ = ∏ i : Fin r, (Complex.exp (Complex.I * (θ (fun q => x (.inl (i, q))) : ℂ)) *
            φ (fun q => x (.inl (i, q)))) := by rw [← Finset.prod_mul_distrib]
  · simp [hanc]

/-! ##### 5.2 Grover-Rudolph Prefix Probabilities and State Prep Circuit -/

def prefixProb {m : ℕ} (ψ : PureState m) (k : ℕ) (x : Fin m → Bool) : ℝ :=
  ∑ y : Fin m → Bool,
    if ∀ j : Fin m, j.val < k → y j = x j then Complex.normSq (ψ.amplitude y) else 0

lemma prefixProb_nonneg {m : ℕ} (ψ : PureState m) (k : ℕ) (x : Fin m → Bool) :
    0 ≤ prefixProb ψ k x :=
  Finset.sum_nonneg fun y _ => by split_ifs <;> [exact Complex.normSq_nonneg _; exact le_rfl]

lemma prefixProb_zero {m : ℕ} (ψ : PureState m) (x : Fin m → Bool) :
    prefixProb ψ 0 x = 1 := by
  unfold prefixProb
  have h : ∀ y : Fin m → Bool, (∀ j : Fin m, j.val < 0 → y j = x j) := fun _ _ hj => absurd hj (Nat.not_lt_zero _)
  simp [h, ψ.normalized]

lemma prefixProb_full {m : ℕ} (ψ : PureState m) (x : Fin m → Bool) :
    prefixProb ψ m x = Complex.normSq (ψ.amplitude x) := by
  unfold prefixProb
  rw [Finset.sum_eq_single x]
  · simp
  · intro y _ hyx
    have hnot : ¬ (∀ j : Fin m, j.val < m → y j = x j) := by
      intro h; exact hyx (funext fun j => h j j.isLt)
    exact if_neg hnot
  · intro hx; exact absurd (Finset.mem_univ x) hx

lemma prefixProb_update_ge {m : ℕ} (ψ : PureState m) (k : ℕ) (x : Fin m → Bool)
    (q : Fin m) (hq : k ≤ q.val) (b : Bool) :
    prefixProb ψ k (Function.update x q b) = prefixProb ψ k x := by
  unfold prefixProb
  refine Finset.sum_congr rfl fun y _ => ?_
  have hiff : (∀ j : Fin m, j.val < k → y j = Function.update x q b j) ↔
      (∀ j : Fin m, j.val < k → y j = x j) := by
    refine forall_congr' fun j => imp_congr_right fun hj => ?_
    have hne : j ≠ q := fun h => by subst h; omega
    rw [Function.update_of_ne hne]
  simp [hiff]

lemma prefixProb_split {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) :
    prefixProb ψ k.val x =
      prefixProb ψ (k.val + 1) (Function.update x k false) +
      prefixProb ψ (k.val + 1) (Function.update x k true) := by
  unfold prefixProb
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun y _ => ?_
  have h0 : (∀ j : Fin m, j.val < k.val + 1 → y j = Function.update x k false j) ↔
      ((∀ j : Fin m, j.val < k.val → y j = x j) ∧ y k = false) := by
    constructor
    · intro h
      refine ⟨fun j hj => ?_, ?_⟩
      · have hne : j ≠ k := fun heq => by subst heq; omega
        simpa [Function.update_of_ne hne] using h j (Nat.lt_succ_of_lt hj)
      · simpa [Function.update_self] using h k (Nat.lt_succ_self k.val)
    · rintro ⟨hlo, hk⟩ j hj
      by_cases hjk : j = k
      · subst hjk; simpa [Function.update_self] using hk
      · have hjlt : j.val < k.val := by
          have : j.val ≠ k.val := fun heq => hjk (Fin.ext heq)
          omega
        simpa [Function.update_of_ne hjk] using hlo j hjlt
  have h1 : (∀ j : Fin m, j.val < k.val + 1 → y j = Function.update x k true j) ↔
      ((∀ j : Fin m, j.val < k.val → y j = x j) ∧ y k = true) := by
    constructor
    · intro h
      refine ⟨fun j hj => ?_, ?_⟩
      · have hne : j ≠ k := fun heq => by subst heq; omega
        simpa [Function.update_of_ne hne] using h j (Nat.lt_succ_of_lt hj)
      · simpa [Function.update_self] using h k (Nat.lt_succ_self k.val)
    · rintro ⟨hlo, hk⟩ j hj
      by_cases hjk : j = k
      · subst hjk; simpa [Function.update_self] using hk
      · have hjlt : j.val < k.val := by
          have : j.val ≠ k.val := fun heq => hjk (Fin.ext heq)
          omega
        simpa [Function.update_of_ne hjk] using hlo j hjlt
  simp only [h0, h1]
  by_cases hpref : ∀ j : Fin m, j.val < k.val → y j = x j
  · cases hyk : y k <;> simp [hpref, hyk]
  · simp only [hpref, false_and, ↓reduceIte, add_zero]

def prefixKet {m : ℕ} (ψ : PureState m) (k : ℕ) : Ket (Fin m) :=
  fun x =>
    if ∀ j : Fin m, k ≤ j.val → x j = false then
      ((Real.sqrt (prefixProb ψ k x) : ℝ) : ℂ)
    else 0

lemma prefixKet_zero {m : ℕ} (ψ : PureState m) :
    prefixKet ψ 0 = zeroKet (Fin m) := by
  funext x
  simp [prefixKet, zeroKet, prefixProb_zero]

lemma prefixKet_full {m : ℕ} (ψ : PureState m) (x : Fin m → Bool) :
    prefixKet ψ m x = (‖ψ.amplitude x‖ : ℂ) := by
  unfold prefixKet
  have hvac : ∀ j : Fin m, m ≤ j.val → x j = false := fun j hj => absurd hj (Nat.not_le_of_gt j.isLt)
  rw [if_pos hvac, prefixProb_full, ← Complex.norm_def]

def rotAngle {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) : ℝ :=
  let p := prefixProb ψ k.val x
  if p = 0 then 0
  else Real.arccos (Real.sqrt (prefixProb ψ (k.val + 1) (Function.update x k false) / p))

lemma rotAngle_update {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) (b : Bool) :
    rotAngle ψ k (Function.update x k b) = rotAngle ψ k x := by
  unfold rotAngle
  rw [prefixProb_update_ge ψ k.val x k le_rfl b, Function.update_idem]

lemma cos_rotAngle_mul_sqrt {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) :
    Real.cos (rotAngle ψ k x) * Real.sqrt (prefixProb ψ k.val x) =
      Real.sqrt (prefixProb ψ (k.val + 1) (Function.update x k false)) := by
  unfold rotAngle
  dsimp only
  set p := prefixProb ψ k.val x
  set p0 := prefixProb ψ (k.val + 1) (Function.update x k false)
  set p1 := prefixProb ψ (k.val + 1) (Function.update x k true)
  have hp_eq : p = p0 + p1 := prefixProb_split ψ k x
  have hp0_nn : 0 ≤ p0 := prefixProb_nonneg ψ _ _
  have hp1_nn : 0 ≤ p1 := prefixProb_nonneg ψ _ _
  by_cases hp : p = 0
  · have hp0 : p0 = 0 := by linarith
    simp [hp, hp0]
  · have hp_pos : 0 < p := lt_of_le_of_ne (prefixProb_nonneg ψ _ _) (Ne.symm hp)
    have hle1 : p0 / p ≤ 1 := (div_le_one hp_pos).mpr (by linarith)
    have hsq_le : Real.sqrt (p0 / p) ≤ 1 := Real.sqrt_le_one.mpr hle1
    have hsq_ge : -1 ≤ Real.sqrt (p0 / p) := le_trans (by norm_num) (Real.sqrt_nonneg _)
    rw [if_neg hp, Real.cos_arccos hsq_ge hsq_le, Real.sqrt_div hp0_nn]
    have hsp : Real.sqrt p ≠ 0 := Real.sqrt_ne_zero'.mpr hp_pos
    field_simp [hsp]

lemma sin_rotAngle_mul_sqrt {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) :
    Real.sin (rotAngle ψ k x) * Real.sqrt (prefixProb ψ k.val x) =
      Real.sqrt (prefixProb ψ (k.val + 1) (Function.update x k true)) := by
  unfold rotAngle
  dsimp only
  set p := prefixProb ψ k.val x
  set p0 := prefixProb ψ (k.val + 1) (Function.update x k false)
  set p1 := prefixProb ψ (k.val + 1) (Function.update x k true)
  have hp_eq : p = p0 + p1 := prefixProb_split ψ k x
  have hp0_nn : 0 ≤ p0 := prefixProb_nonneg ψ _ _
  have hp1_nn : 0 ≤ p1 := prefixProb_nonneg ψ _ _
  by_cases hp : p = 0
  · have hp1 : p1 = 0 := by linarith
    simp [hp, hp1]
  · have hp_pos : 0 < p := lt_of_le_of_ne (prefixProb_nonneg ψ _ _) (Ne.symm hp)
    have hnn : 0 ≤ p0 / p := div_nonneg hp0_nn (le_of_lt hp_pos)
    rw [if_neg hp, Real.sin_arccos, Real.sq_sqrt hnn]
    have hsub : 1 - p0 / p = p1 / p := by
      have hpne : p ≠ 0 := hp
      field_simp [hpne]
      linarith
    rw [hsub, Real.sqrt_div hp1_nn]
    have hsp : Real.sqrt p ≠ 0 := Real.sqrt_ne_zero'.mpr hp_pos
    field_simp [hsp]

def rotPhase {m : ℕ} (ψ : PureState m) (k : Fin m) (x : Fin m → Bool) : ℝ :=
  if x k then rotAngle ψ k x else -(rotAngle ψ k x)

lemma groverRudolph_singleCopy_step {m : ℕ} (ψ : PureState m) (k : Fin m) :
    (Gate.single k vU).apply
      (fun y => Complex.exp (Complex.I * (rotPhase ψ k y : ℂ)) *
        (Gate.single k vU⁻¹).apply (prefixKet ψ k.val) y) =
    prefixKet ψ (k.val + 1) := by
  funext x
  have h0 : prefixKet ψ k.val (Function.update x k true) = 0 := by
    unfold prefixKet
    have hnot : ¬ (∀ j : Fin m, k.val ≤ j.val → Function.update x k true j = false) := by
      intro h; have := h k le_rfl; simp at this
    exact if_neg hnot
  have hphase : ∀ y,
      Complex.exp (Complex.I * (rotPhase ψ k y : ℂ)) =
      Complex.exp (Complex.I * (if y k then (rotAngle ψ k y : ℂ) else -(rotAngle ψ k y : ℂ))) := by
    intro y; unfold rotPhase; cases y k <;> simp
  simp only [hphase]
  rw [apply_vU_diag_vU_inv k (rotAngle ψ k) (rotAngle_update ψ k) (prefixKet ψ k.val) x h0]
  unfold prefixKet
  have htail_iff :
      (∀ j : Fin m, k.val ≤ j.val → Function.update x k false j = false) ↔
      (∀ j : Fin m, k.val + 1 ≤ j.val → x j = false) := by
    constructor
    · intro h j hj
      have hne : j ≠ k := fun heq => by subst heq; omega
      simpa [Function.update_of_ne hne] using h j (by omega)
    · intro h j hj
      by_cases hjk : j = k
      · subst hjk; simp
      · have hjgt : k.val + 1 ≤ j.val := by
          have : j.val ≠ k.val := fun heq => hjk (Fin.ext heq); omega
        simpa [Function.update_of_ne hjk] using h j hjgt
  by_cases htail : ∀ j : Fin m, k.val + 1 ≤ j.val → x j = false
  · have htail' := htail_iff.mpr htail
    rw [if_pos htail', if_pos htail, prefixProb_update_ge ψ k.val x k le_rfl false]
    cases hxk : x k
    · simp only [Bool.false_eq_true, ↓reduceIte]
      rw [← Complex.ofReal_mul, cos_rotAngle_mul_sqrt ψ k x, update_eq_self_of_eq hxk]
    · simp only [↓reduceIte]
      rw [← Complex.ofReal_mul, sin_rotAngle_mul_sqrt ψ k x, update_eq_self_of_eq hxk]
  · have htail' : ¬ (∀ j : Fin m, k.val ≤ j.val → Function.update x k false j = false) :=
      fun h => htail (htail_iff.mp h)
    rw [if_neg htail', if_neg htail, mul_zero]

def grStepCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) (k : Fin m) :
    Circuit (Wire m r (ancCount m r)) :=
  parallelSingleCircuit r (ancCount m r) k vU⁻¹ ++
  paddedBatchedDiagCircuit m r hr (rotPhase ψ k) ++
  parallelSingleCircuit r (ancCount m r) k vU

lemma cnotCount_grStepCircuit_le {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) (k : Fin m) :
    cnotCount (grStepCircuit ψ r hr k) ≤ 108 * 2 ^ m * (m + 1) ^ 3 := by
  simp only [grStepCircuit, cnotCount_append, cnotCount_parallelSingleCircuit, zero_add, add_zero]
  exact cnotCount_paddedBatchedDiagCircuit_le m r hr _

lemma apply_grStepCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) (k : Fin m) :
    applyCircuit (grStepCircuit ψ r hr k) (cleanProductKet (prefixKet ψ k.val) r (ancCount m r)) =
      cleanProductKet (prefixKet ψ (k.val + 1)) r (ancCount m r) := by
  rw [grStepCircuit, applyCircuit_append, applyCircuit_append,
      apply_parallelSingleCircuit, apply_paddedBatchedDiagCircuit, apply_parallelSingleCircuit,
      groverRudolph_singleCopy_step]

def grPrefixCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) :
    (k : ℕ) → k ≤ m → Circuit (Wire m r (ancCount m r))
  | 0, _ => []
  | k + 1, hk => grPrefixCircuit ψ r hr k (Nat.le_of_succ_le hk) ++ grStepCircuit ψ r hr ⟨k, hk⟩

lemma cnotCount_grPrefixCircuit_le {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m)
    (k : ℕ) (hk : k ≤ m) :
    cnotCount (grPrefixCircuit ψ r hr k hk) ≤ k * (108 * 2 ^ m * (m + 1) ^ 3) := by
  induction k with
  | zero => simp [grPrefixCircuit]
  | succ k ih =>
    simp only [grPrefixCircuit, cnotCount_append]
    have h1 := ih (Nat.le_of_succ_le hk)
    have h2 := cnotCount_grStepCircuit_le ψ r hr ⟨k, hk⟩
    have hmul : (k + 1) * (108 * 2 ^ m * (m + 1) ^ 3) =
        k * (108 * 2 ^ m * (m + 1) ^ 3) + 108 * 2 ^ m * (m + 1) ^ 3 := by ring
    omega

lemma apply_grPrefixCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m)
    (k : ℕ) (hk : k ≤ m) :
    applyCircuit (grPrefixCircuit ψ r hr k hk) (zeroKet (Wire m r (ancCount m r))) =
      cleanProductKet (prefixKet ψ k) r (ancCount m r) := by
  induction k with
  | zero =>
    rw [grPrefixCircuit, applyCircuit_nil, prefixKet_zero, cleanProductKet_zeroKet]
  | succ k ih =>
    rw [grPrefixCircuit, applyCircuit_append, ih (Nat.le_of_succ_le hk)]
    exact apply_grStepCircuit ψ r hr ⟨k, hk⟩

/-- Complete exact state preparation circuit for `r ≤ 2^m` copies of `ψ`. -/
def statePrepCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) :
    Circuit (Wire m r (ancCount m r)) :=
  grPrefixCircuit ψ r hr m le_rfl ++
  paddedBatchedDiagCircuit m r hr (fun x => (ψ.amplitude x).arg)

lemma cnotCount_statePrepCircuit_le {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) :
    cnotCount (statePrepCircuit ψ r hr) ≤ 108 * 2 ^ m * (m + 1) ^ 4 := by
  simp only [statePrepCircuit, cnotCount_append]
  have h1 := cnotCount_grPrefixCircuit_le ψ r hr m le_rfl
  have h2 := cnotCount_paddedBatchedDiagCircuit_le m r hr (fun x => (ψ.amplitude x).arg)
  have hmul : m * (108 * 2 ^ m * (m + 1) ^ 3) + 108 * 2 ^ m * (m + 1) ^ 3 =
      108 * 2 ^ m * (m + 1) ^ 4 := by ring
  omega

lemma apply_statePrepCircuit {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) :
    applyCircuit (statePrepCircuit ψ r hr) (zeroKet (Wire m r (ancCount m r))) =
      cleanCopyKet ψ r (ancCount m r) := by
  rw [statePrepCircuit, applyCircuit_append, apply_grPrefixCircuit, apply_paddedBatchedDiagCircuit]
  have hamp : (fun y => Complex.exp (Complex.I * ((ψ.amplitude y).arg : ℂ)) * prefixKet ψ m y) =
      ψ.amplitude := by
    funext y
    rw [prefixKet_full, mul_comm, mul_comm Complex.I]
    exact Complex.norm_mul_exp_arg_mul_I (ψ.amplitude y)
  rw [hamp]
  funext x
  simp [cleanProductKet, cleanMixedKet, cleanCopyKet]

lemma cnotCost_le_of_le_two_pow {m : ℕ} (ψ : PureState m) (r : ℕ) (hr : r ≤ 2 ^ m) :
    cnotCost ψ r ≤ ((108 * 2 ^ m * (m + 1) ^ 4 : ℕ) : ℝ≥0∞) := by
  refine le_trans (sInf_le ⟨ancCount m r, statePrepCircuit ψ r hr,
    apply_statePrepCircuit ψ r hr, rfl⟩) ?_
  exact Nat.cast_le.mpr (cnotCount_statePrepCircuit_le ψ r hr)

/-! #### Section 6: Subadditivity and Amortized `limsup` Bound -/

def splitWireEquiv (m r₁ r₂ a₁ a₂ : ℕ) :
    Wire m r₁ a₁ ⊕ Wire m r₂ a₂ ≃ Wire m (r₁ + r₂) (a₁ + a₂) where
  toFun
    | .inl (.inl (i, q)) => .inl (⟨i.val, by have := i.isLt; omega⟩, q)
    | .inl (.inr k)      => .inr ⟨k.val, by have := k.isLt; omega⟩
    | .inr (.inl (i, q)) => .inl (⟨r₁ + i.val, by have := i.isLt; omega⟩, q)
    | .inr (.inr k)      => .inr ⟨a₁ + k.val, by have := k.isLt; omega⟩
  invFun
    | .inl (i, q) =>
      if hi : i.val < r₁ then .inl (.inl (⟨i.val, hi⟩, q))
      else .inr (.inl (⟨i.val - r₁, by have := i.isLt; omega⟩, q))
    | .inr k =>
      if hk : k.val < a₁ then .inl (.inr ⟨k.val, hk⟩)
      else .inr (.inr ⟨k.val - a₁, by have := k.isLt; omega⟩)
  left_inv w := by
    rcases w with (⟨i, q⟩ | k) | (⟨i, q⟩ | k)
    · simp [i.isLt]
    · simp [k.isLt]
    · have h : ¬ (r₁ + i.val < r₁) := by omega
      simp [h]
    · have h : ¬ (a₁ + k.val < a₁) := by omega
      simp [h]
  right_inv w := by
    rcases w with ⟨i, q⟩ | k
    · by_cases hi : i.val < r₁
      · simp [hi]
      · simp only [hi, ↓reduceDIte]
        congr 1; exact Prod.ext (Fin.ext (by simp; omega)) rfl
    · by_cases hk : k.val < a₁
      · simp [hk]
      · simp only [hk, ↓reduceDIte]
        congr 1; exact Fin.ext (by simp; omega)

lemma ennreal_sInf_le_add {S A B : Set ℝ≥0∞}
    (h : ∀ a ∈ A, ∀ b ∈ B, sInf S ≤ a + b) :
    sInf S ≤ sInf A + sInf B := by
  have h1 : ∀ b ∈ B, sInf S ≤ sInf A + b := fun b hb =>
    tsub_le_iff_right.mp (le_sInf fun a ha => tsub_le_iff_right.mpr (h a ha b hb))
  exact tsub_le_iff_left.mp (le_sInf fun b hb => tsub_le_iff_left.mpr (h1 b hb))

lemma cnotCost_add {m : ℕ} (ψ : PureState m) (r₁ r₂ : ℕ) :
    cnotCost ψ (r₁ + r₂) ≤ cnotCost ψ r₁ + cnotCost ψ r₂ := by
  unfold cnotCost
  refine ennreal_sInf_le_add ?_
  intro c₁ hc₁ c₂ hc₂
  obtain ⟨a₁, g₁, hg₁, rfl⟩ := hc₁
  obtain ⟨a₂, g₂, hg₂, rfl⟩ := hc₂
  let e := splitWireEquiv m r₁ r₂ a₁ a₂
  let cSum : Circuit (Wire m r₁ a₁ ⊕ Wire m r₂ a₂) :=
    mapCircuit Sum.inl Sum.inl_injective g₁ ++ mapCircuit Sum.inr Sum.inr_injective g₂
  let g := mapCircuit e e.injective cSum
  have hcount : (g.countP Gate.isCnot : ℝ≥0∞) =
      (g₁.countP Gate.isCnot : ℝ≥0∞) + (g₂.countP Gate.isCnot : ℝ≥0∞) := by
    change (cnotCount g : ℝ≥0∞) = (cnotCount g₁ : ℝ≥0∞) + (cnotCount g₂ : ℝ≥0∞)
    have hnat : cnotCount g = cnotCount g₁ + cnotCount g₂ := by
      simp [g, cSum]
    rw [hnat, Nat.cast_add]
  have hprep : applyCircuit g (zeroKet (Wire m (r₁ + r₂) (a₁ + a₂))) =
      cleanCopyKet ψ (r₁ + r₂) (a₁ + a₂) := by
    funext x
    rw [show g = mapCircuit e e.injective cSum from rfl, applyCircuit_map_equiv e]
    set x₁ : Wire m r₁ a₁ → Bool := fun w => x (e (.inl w))
    set x₂ : Wire m r₂ a₂ → Bool := fun w => x (e (.inr w))
    have hxe : x ∘ e = Sum.elim x₁ x₂ := by
      funext w; cases w <;> rfl
    rw [hxe, show cSum = mapCircuit Sum.inl Sum.inl_injective g₁ ++
        mapCircuit Sum.inr Sum.inr_injective g₂ from rfl,
        applyCircuit_append, applyCircuit_map_inr]
    have hzero_split : ∀ y₁ y₂,
        zeroKet (Wire m (r₁ + r₂) (a₁ + a₂)) (Sum.elim y₁ y₂ ∘ e.symm) =
        zeroKet (Wire m r₁ a₁) y₁ * zeroKet (Wire m r₂ a₂) y₂ := by
      intro y₁ y₂
      unfold zeroKet
      by_cases h1 : ∀ w, y₁ w = false <;> by_cases h2 : ∀ w, y₂ w = false
      · have hall : ∀ w, (Sum.elim y₁ y₂ ∘ e.symm) w = false := by
          intro w; simp only [Function.comp_apply]
          cases hw : e.symm w with
          | inl w₁ => exact h1 w₁
          | inr w₂ => exact h2 w₂
        rw [if_pos hall, if_pos h1, if_pos h2, mul_one]
      · have hnot : ¬ (∀ w, (Sum.elim y₁ y₂ ∘ e.symm) w = false) := by
          intro hall; apply h2; intro w₂
          have := hall (e (.inr w₂))
          simpa using this
        rw [if_neg hnot, if_pos h1, if_neg h2, mul_zero]
      · have hnot : ¬ (∀ w, (Sum.elim y₁ y₂ ∘ e.symm) w = false) := by
          intro hall; apply h1; intro w₁
          have := hall (e (.inl w₁))
          simpa using this
        rw [if_neg hnot, if_neg h1, zero_mul]
      · have hnot : ¬ (∀ w, (Sum.elim y₁ y₂ ∘ e.symm) w = false) := by
          intro hall; apply h1; intro w₁
          have := hall (e (.inl w₁))
          simpa using this
        rw [if_neg hnot, if_neg h1, zero_mul]
    have hmid : (fun y₂ => applyCircuit (mapCircuit Sum.inl Sum.inl_injective g₁)
        (fun y => zeroKet (Wire m (r₁ + r₂) (a₁ + a₂)) (y ∘ e.symm)) (Sum.elim x₁ y₂)) =
        fun y₂ => cleanCopyKet ψ r₁ a₁ x₁ * zeroKet (Wire m r₂ a₂) y₂ := by
      funext y₂
      rw [applyCircuit_map_inl]
      have hfn : (fun y₁ => zeroKet (Wire m (r₁ + r₂) (a₁ + a₂)) (Sum.elim y₁ y₂ ∘ e.symm)) =
          fun y₁ => zeroKet (Wire m r₂ a₂) y₂ * zeroKet (Wire m r₁ a₁) y₁ := by
        funext y₁; rw [hzero_split, mul_comm]
      rw [hfn, applyCircuit_smul, show applyCircuit g₁ (zeroKet (Wire m r₁ a₁)) = cleanCopyKet ψ r₁ a₁ from hg₁,
          mul_comm]
    rw [hmid, applyCircuit_smul, show applyCircuit g₂ (zeroKet (Wire m r₂ a₂)) = cleanCopyKet ψ r₂ a₂ from hg₂]
    dsimp only
    -- Show `cleanCopyKet ψ r₁ a₁ x₁ * cleanCopyKet ψ r₂ a₂ x₂ = cleanCopyKet ψ (r₁ + r₂) (a₁ + a₂) x`
    unfold cleanCopyKet
    have hanc_iff :
        ((∀ k : Fin a₁, x₁ (.inr k) = false) ∧ (∀ k : Fin a₂, x₂ (.inr k) = false)) ↔
        (∀ k : Fin (a₁ + a₂), x (.inr k) = false) := by
      constructor
      · rintro ⟨h1, h2⟩ k
        by_cases hk : k.val < a₁
        · exact h1 ⟨k.val, hk⟩
        · have hk2 : k.val - a₁ < a₂ := by have := k.isLt; omega
          have := h2 ⟨k.val - a₁, hk2⟩
          have heq : (⟨a₁ + (k.val - a₁), by have := k.isLt; omega⟩ : Fin (a₁ + a₂)) = k :=
            Fin.ext (by simp; omega)
          simpa [x₂, e, splitWireEquiv, heq] using this
      · intro hall
        exact ⟨fun k => hall _, fun k => hall _⟩
    by_cases hanc : ∀ k : Fin (a₁ + a₂), x (.inr k) = false
    · obtain ⟨h1, h2⟩ := hanc_iff.mpr hanc
      rw [if_pos h1, if_pos h2, if_pos hanc, Fin.prod_univ_add]
      rfl
    · have hnot : ¬ ((∀ k : Fin a₁, x₁ (.inr k) = false) ∧ (∀ k : Fin a₂, x₂ (.inr k) = false)) :=
        fun h => hanc (hanc_iff.mp h)
      rw [if_neg hanc]
      by_cases h1 : ∀ k : Fin a₁, x₁ (.inr k) = false
      · have h2 : ¬ (∀ k : Fin a₂, x₂ (.inr k) = false) := fun h => hnot ⟨h1, h⟩
        rw [if_pos h1, if_neg h2, mul_zero]
      · rw [if_neg h1, zero_mul]
  rw [← hcount]
  exact sInf_le ⟨a₁ + a₂, g, hprep, rfl⟩

lemma cnotCost_zero {m : ℕ} (ψ : PureState m) : cnotCost ψ 0 = 0 := by
  apply le_antisymm _ bot_le
  refine sInf_le ⟨0, [], ?_, by simp⟩
  funext x
  have hempty : ∀ w : Wire m 0 0, x w = false := by
    intro w
    rcases w with ⟨i, _⟩ | k
    · exact absurd i.isLt (Nat.not_lt_zero _)
    · exact absurd k.isLt (Nat.not_lt_zero _)
  simp [zeroKet, cleanCopyKet, hempty]

lemma cnotCost_mul {m : ℕ} (ψ : PureState m) (q B : ℕ) :
    cnotCost ψ (q * B) ≤ (q : ℝ≥0∞) * cnotCost ψ B := by
  induction q with
  | zero => simp [cnotCost_zero]
  | succ q ih =>
    rw [Nat.succ_mul]
    calc
      cnotCost ψ (q * B + B)
        ≤ cnotCost ψ (q * B) + cnotCost ψ B := cnotCost_add ψ (q * B) B
      _ ≤ (q : ℝ≥0∞) * cnotCost ψ B + cnotCost ψ B := add_le_add ih le_rfl
      _ = ((q + 1 : ℕ) : ℝ≥0∞) * cnotCost ψ B := by
          rw [Nat.cast_add, Nat.cast_one, add_mul, one_mul]

lemma cnotCost_linear_bound {m : ℕ} (ψ : PureState m) (n : ℕ) :
    cnotCost ψ n ≤ (((n + 2 ^ m) * (108 * (m + 1) ^ 4) : ℕ) : ℝ≥0∞) := by
  let B := 2 ^ m
  let M := 108 * (m + 1) ^ 4
  have hB : 0 < B := Nat.two_pow_pos m
  have hdiv : n = (n / B) * B + n % B := by
    have := Nat.div_add_mod n B
    linarith
  have hrem_le : n % B ≤ B := le_of_lt (Nat.mod_lt n hB)
  have hB_bound : cnotCost ψ B ≤ ((B * M : ℕ) : ℝ≥0∞) := by
    have h := cnotCost_le_of_le_two_pow ψ B le_rfl
    have heq : 108 * 2 ^ m * (m + 1) ^ 4 = B * M := by dsimp [B, M]; ring
    simpa [heq] using h
  have hrem_bound : cnotCost ψ (n % B) ≤ ((B * M : ℕ) : ℝ≥0∞) := by
    have h := cnotCost_le_of_le_two_pow ψ (n % B) hrem_le
    have heq : 108 * 2 ^ m * (m + 1) ^ 4 = B * M := by dsimp [B, M]; ring
    simpa [heq] using h
  calc
    cnotCost ψ n
      = cnotCost ψ ((n / B) * B + n % B) := by rw [← hdiv]
    _ ≤ cnotCost ψ ((n / B) * B) + cnotCost ψ (n % B) := cnotCost_add ψ _ _
    _ ≤ ((n / B : ℕ) : ℝ≥0∞) * cnotCost ψ B + ((B * M : ℕ) : ℝ≥0∞) :=
        add_le_add (cnotCost_mul ψ (n / B) B) hrem_bound
    _ ≤ ((n / B : ℕ) : ℝ≥0∞) * ((B * M : ℕ) : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞) :=
        add_le_add (mul_le_mul' le_rfl hB_bound) le_rfl
    _ = (((n / B * B + B) * M : ℕ) : ℝ≥0∞) := by
        push_cast; ring
    _ ≤ (((n + B) * M : ℕ) : ℝ≥0∞) := by
        exact Nat.cast_le.mpr (Nat.mul_le_mul_right M (by omega))

lemma limsup_amortized_cnotCost_le (m : ℕ) (ψ : PureState m) :
    Filter.limsup (fun r : ℕ => cnotCost ψ (r + 1) / ((r + 1 : ℕ) : ℝ≥0∞)) Filter.atTop ≤
      ((108 * (m + 1) ^ 4 : ℕ) : ℝ≥0∞) := by
  let B := 2 ^ m
  let M := 108 * (m + 1) ^ 4
  refine ENNReal.le_of_forall_pos_le_add fun ε hε _ => ?_
  have hε_pos : (0 : ℝ) < (ε : ℝ) := NNReal.coe_pos.mpr hε
  obtain ⟨N₀, hN₀⟩ := exists_nat_gt (((B * M : ℕ) : ℝ) / (ε : ℝ))
  have hbound : ∀ r : ℕ, N₀ ≤ r →
      cnotCost ψ (r + 1) / ((r + 1 : ℕ) : ℝ≥0∞) ≤ (M : ℝ≥0∞) + (ε : ℝ≥0∞) := by
    intro r hr
    have hr_pos : ((r + 1 : ℕ) : ℝ≥0∞) ≠ 0 := by simp
    have hr_top : ((r + 1 : ℕ) : ℝ≥0∞) ≠ ⊤ := ENNReal.natCast_ne_top _
    have h1 : cnotCost ψ (r + 1) ≤ ((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞) := by
      have hlin := cnotCost_linear_bound ψ (r + 1)
      have heq : ((((r + 1) + B) * M : ℕ) : ℝ≥0∞) =
          ((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞) := by
        push_cast; ring
      simpa [B, M, heq] using hlin
    have hcancel : ((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) = (M : ℝ≥0∞) := by
      calc
        ((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞)
          = (M : ℝ≥0∞) * (((r + 1 : ℕ) : ℝ≥0∞) * ((r + 1 : ℕ) : ℝ≥0∞)⁻¹) := by
              rw [div_eq_mul_inv]; ring
        _ = (M : ℝ≥0∞) := by rw [ENNReal.mul_inv_cancel hr_pos hr_top, mul_one]
    have hdiv_le : cnotCost ψ (r + 1) / ((r + 1 : ℕ) : ℝ≥0∞) ≤
        (M : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) := by
      calc
        cnotCost ψ (r + 1) / ((r + 1 : ℕ) : ℝ≥0∞)
          ≤ (((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞)) / ((r + 1 : ℕ) : ℝ≥0∞) :=
            ENNReal.div_le_div_right h1 _
        _ = ((r + 1 : ℕ) : ℝ≥0∞) * (M : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) +
            ((B * M : ℕ) : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) := ENNReal.add_div
        _ = (M : ℝ≥0∞) + ((B * M : ℕ) : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) := by rw [hcancel]
    have htail : ((B * M : ℕ) : ℝ≥0∞) / ((r + 1 : ℕ) : ℝ≥0∞) ≤ (ε : ℝ≥0∞) := by
      refine ENNReal.div_le_of_le_mul ?_
      have hreal : ((B * M : ℕ) : ℝ) ≤ (ε : ℝ) * ((r + 1 : ℕ) : ℝ) := by
        have hlt : ((B * M : ℕ) : ℝ) / (ε : ℝ) < ((r + 1 : ℕ) : ℝ) := by
          have hr' : (N₀ : ℝ) ≤ ((r + 1 : ℕ) : ℝ) := by exact_mod_cast (by omega : N₀ ≤ r + 1)
          exact lt_of_lt_of_le hN₀ hr'
        have := (div_lt_iff₀ hε_pos).mp hlt
        linarith
      have hnn : ((B * M : ℕ) : NNReal) ≤ ε * ((r + 1 : ℕ) : NNReal) := by
        exact_mod_cast hreal
      exact_mod_cast hnn
    exact le_trans hdiv_le (add_le_add le_rfl htail)
  refine Filter.limsup_le_of_le ⟨0, fun _ _ => bot_le⟩ ?_
  exact Filter.eventually_atTop.mpr ⟨N₀, hbound⟩

end

end QuantumMassProduction.Proof

open QuantumMassProduction in
/-- A single polynomial majorant for the limiting upper cost per copy, uniformly over states. -/
theorem uniform_polynomial_amortized_cnot_cost :
    ∃ K d : ℕ, ∀ (m : ℕ) (ψ : PureState m),
      Filter.limsup (fun r : ℕ => cnotCost ψ (r + 1) / (↑(r + 1) : ℝ≥0∞)) Filter.atTop ≤
        ↑(K * (m + 1) ^ d) :=
  ⟨108, 4, fun m ψ => QuantumMassProduction.Proof.limsup_amortized_cnotCost_le m ψ⟩
