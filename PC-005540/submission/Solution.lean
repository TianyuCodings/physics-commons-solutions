import Mathlib

namespace PC005540

open MeasureTheory Set
open scoped BigOperators Matrix Matrix.Norms.L2Operator

noncomputable section

/-- Product basis configurations on `n` sites of dimension `d`. -/
abbrev Configurations (d n : ℕ) := Fin n → Fin d

abbrev State (d n : ℕ) := Configurations d n → ℂ

/-- Each term is a matrix on the sites in its support. -/
abbrev LocalTerms (d n : ℕ) := (X : Finset (Fin n)) → Matrix (X → Fin d) (X → Fin d) ℂ

/-- Extend a local matrix by the identity on the complement of its support. -/
def embedTerm {d n : ℕ} (X : Finset (Fin n)) (K : Matrix (X → Fin d) (X → Fin d) ℂ) :
    Matrix (Configurations d n) (Configurations d n) ℂ := by
  classical
  exact fun a b =>
    if ∀ j : Fin n, j ∉ X → a j = b j then
      K (fun j => a j.val) (fun j => b j.val)
    else 0

def hamiltonian {d n : ℕ} (h : LocalTerms d n) :
    Matrix (Configurations d n) (Configurations d n) ℂ :=
  ∑ X, embedTerm X (h X)

/-- Open-chain range and per-site strength, in units of the strength bound. -/
structure BoundedInteraction {d n : ℕ} (r : ℕ) (h : LocalTerms d n) : Prop where
  hermitian : ∀ X, (h X).IsHermitian
  empty : h ∅ = 0
  range_bound : ∀ X, h X ≠ 0 → ∀ i ∈ X, ∀ j ∈ X, i.val ≤ j.val + r
  strength : ∀ j : Fin n, ∑ X ∈ Finset.univ.filter (fun X => j ∈ X), ‖h X‖ ≤ 1

def normalizedSites {d n : ℕ} (φ : Fin n → Fin d → ℂ) : Prop :=
  ∀ j, ∑ k, ‖φ j k‖ ^ 2 = 1

def productState {d n : ℕ} (φ : Fin n → Fin d → ℂ) : State d n :=
  fun x => ∏ j, φ j (x j)

def staticState {d n : ℕ} (h : LocalTerms d n) (ψ₀ : State d n) (t : ℝ) : State d n :=
  NormedSpace.exp ((-Complex.I * (t : ℂ)) • hamiltonian h) *ᵥ ψ₀

/-- Integral Schrödinger evolution with measurable couplings and uniformly local time slices. -/
structure DrivenEvolution {d n : ℕ} (r : ℕ) (h : ℝ → LocalTerms d n)
    (ψ₀ : State d n) (ψ : ℝ → State d n) : Prop where
  local_at : ∀ s, 0 ≤ s → BoundedInteraction r (h s)
  terms_measurable : ∀ (X : Finset (Fin n)) (a b : X → Fin d),
    AEStronglyMeasurable (fun s => h s X a b) (volume.restrict (Ici 0))
  state_continuous : ∀ a, ContinuousOn (fun s => ψ s a) (Ici 0)
  integral_equation : ∀ t, 0 ≤ t → ∀ a,
    ψ t a = ψ₀ a + (∫ s in (0 : ℝ)..t, -Complex.I * (hamiltonian (h s) *ᵥ ψ s) a)

/-- Arrange the amplitudes as a matrix with one basis index per side of the cut. -/
def coefficients {d a b : ℕ} (ψ : State d (a + b)) :
    Matrix (Configurations d a) (Configurations d b) ℂ :=
  fun x y => ψ (Fin.append x y)

/-- Natural-log Rényi entropy of the reduced left density matrix. -/
def renyiEntropy {d a b : ℕ} (α : ℝ) (ψ : State d (a + b)) : ℝ :=
  let M := coefficients (a := a) (b := b) ψ
  let p := (Matrix.isHermitian_mul_conjTranspose_self M).eigenvalues
  Real.log (∑ j, Real.rpow (p j) α) / (1 - α)


/-! ============================================================================
    Section 1: Dyadic tree records, forest encoding, and exponential moments
    ============================================================================ -/

/-! ### Dyadic splitting on `Fin (2 ^ h)` -/

def leftHalf {h : ℕ} (f : Fin (2 ^ (h + 1)) → Bool) : Fin (2 ^ h) → Bool :=
  fun i => f ⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩

def rightHalf {h : ℕ} (f : Fin (2 ^ (h + 1)) → Bool) : Fin (2 ^ h) → Bool :=
  fun i => f ⟨i.val + 2 ^ h, by have := i.isLt; rw [pow_succ]; omega⟩

lemma fin_sub_pow_lt {h : ℕ} (i : Fin (2 ^ (h + 1))) (hi : ¬ i.val < 2 ^ h) :
    i.val - 2 ^ h < 2 ^ h := by
  have hlt : i.val < 2 ^ h * 2 := by simpa [pow_succ] using i.isLt
  omega

def splitFinEquiv (h : ℕ) : Fin (2 ^ (h + 1)) ≃ Fin (2 ^ h) ⊕ Fin (2 ^ h) where
  toFun i :=
    if hi : i.val < 2 ^ h then
      Sum.inl ⟨i.val, hi⟩
    else
      Sum.inr ⟨i.val - 2 ^ h, fin_sub_pow_lt i hi⟩
  invFun
    | Sum.inl i => ⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩
    | Sum.inr i => ⟨i.val + 2 ^ h, by have := i.isLt; rw [pow_succ]; omega⟩
  left_inv i := by
    by_cases hi : i.val < 2 ^ h
    · simp [hi]
    · simp only [hi, ↓reduceDIte]
      ext
      simp only
      omega
  right_inv x := by
    cases x with
    | inl i =>
      have hi : i.val < 2 ^ h := i.isLt
      simp [hi]
    | inr i =>
      have hi : ¬ (i.val + 2 ^ h < 2 ^ h) := by omega
      simp [hi]

def splitFunEquiv (h : ℕ) :
    (Fin (2 ^ (h + 1)) → Bool) ≃ (Fin (2 ^ h) → Bool) × (Fin (2 ^ h) → Bool) where
  toFun f := (leftHalf f, rightHalf f)
  invFun p i :=
    if hi : i.val < 2 ^ h then
      p.1 ⟨i.val, hi⟩
    else
      p.2 ⟨i.val - 2 ^ h, fin_sub_pow_lt i hi⟩
  left_inv f := by
    funext i
    by_cases hi : i.val < 2 ^ h
    · simp [leftHalf, hi]
    · simp only [rightHalf, hi, ↓reduceDIte]
      congr 1
      apply Fin.ext
      dsimp
      omega
  right_inv p := by
    rcases p with ⟨l, r⟩
    ext i
    · have hi : i.val < 2 ^ h := i.isLt
      simp [leftHalf, hi]
    · have hi : ¬ (i.val + 2 ^ h < 2 ^ h) := by omega
      simp [rightHalf, hi]

lemma exists_true_iff_halves {h : ℕ} (f : Fin (2 ^ (h + 1)) → Bool) :
    (∃ i : Fin (2 ^ (h + 1)), f i = true) ↔
      (∃ i : Fin (2 ^ h), leftHalf f i = true) ∨ (∃ i : Fin (2 ^ h), rightHalf f i = true) := by
  constructor
  · rintro ⟨i, hi⟩
    by_cases hlt : i.val < 2 ^ h
    · exact Or.inl ⟨⟨i.val, hlt⟩, hi⟩
    · refine Or.inr ⟨⟨i.val - 2 ^ h, fin_sub_pow_lt i hlt⟩, ?_⟩
      simp only [rightHalf]
      convert hi using 2
      ext
      dsimp
      omega
  · rintro (⟨i, hi⟩ | ⟨i, hi⟩)
    · exact ⟨⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩, hi⟩
    · exact ⟨⟨i.val + 2 ^ h, by have := i.isLt; rw [pow_succ]; omega⟩, hi⟩

/-! ### Dyadic labeled trees -/

inductive DTree : ℕ → Type
  | leaf (h : ℕ) (lam eL eR : Bool) : DTree h
  | split {h : ℕ} (left right : DTree h) : DTree (h + 1)
  deriving DecidableEq

def DTree.splits : ∀ {h : ℕ}, DTree h → ℕ
  | _, .leaf _ _ _ _ => 0
  | _, .split l r => 1 + l.splits + r.splits

def DTree.activeLeaves : ∀ {h : ℕ}, DTree h → ℕ
  | _, .leaf _ lam _ _ => if lam then 1 else 0
  | _, .split l r => l.activeLeaves + r.activeLeaves

def DTree.hasLam : ∀ {h : ℕ}, DTree h → Bool
  | _, .leaf _ lam _ _ => lam
  | _, .split l r => l.hasLam || r.hasLam

def DTree.hasE : ∀ {h : ℕ}, DTree h → Bool
  | _, .leaf _ _ eL eR => eL || eR
  | _, .split l r => l.hasE || r.hasE

def DTree.Valid : ∀ {h : ℕ}, DTree h → Prop
  | _, .leaf 0 _ _ _ => True
  | _, .leaf (_ + 1) lam eL eR => ¬ (lam = true ∧ (eL = true ∨ eR = true))
  | _, .split l r =>
      l.Valid ∧ r.Valid ∧ (l.hasLam = true ∨ r.hasLam = true) ∧ (l.hasE = true ∨ r.hasE = true)

instance instDecidableValid : ∀ {h : ℕ} (T : DTree h), Decidable T.Valid
  | _, .leaf 0 _ _ _ => isTrue trivial
  | _, .leaf (_ + 1) lam eL eR =>
    inferInstanceAs (Decidable (¬ (lam = true ∧ (eL = true ∨ eR = true))))
  | _, .split l r =>
    haveI := instDecidableValid l
    haveI := instDecidableValid r
    inferInstanceAs (Decidable (l.Valid ∧ r.Valid ∧ (l.hasLam = true ∨ r.hasLam = true) ∧
      (l.hasE = true ∨ r.hasE = true)))

def dtreeEquivZero : DTree 0 ≃ Bool × Bool × Bool where
  toFun
    | .leaf 0 lam eL eR => (lam, eL, eR)
  invFun p := .leaf 0 p.1 p.2.1 p.2.2
  left_inv t := by cases t; rfl
  right_inv p := by rcases p with ⟨_, _, _⟩; rfl

def dtreeEquivSucc (h : ℕ) :
    DTree (h + 1) ≃ (Bool × Bool × Bool) ⊕ (DTree h × DTree h) where
  toFun
    | .leaf _ lam eL eR => Sum.inl (lam, eL, eR)
    | .split l r => Sum.inr (l, r)
  invFun
    | Sum.inl (lam, eL, eR) => .leaf (h + 1) lam eL eR
    | Sum.inr (l, r) => .split l r
  left_inv t := by cases t <;> rfl
  right_inv x := by rcases x with ⟨_, _, _⟩ | ⟨_, _⟩ <;> rfl

instance instFintypeDTree : ∀ {h : ℕ}, Fintype (DTree h)
  | 0 => Fintype.ofEquiv (Bool × Bool × Bool) dtreeEquivZero.symm
  | h + 1 =>
    haveI : Fintype (DTree h) := instFintypeDTree
    Fintype.ofEquiv ((Bool × Bool × Bool) ⊕ (DTree h × DTree h)) (dtreeEquivSucc h).symm

def buildTree : ∀ {h : ℕ}, (Fin (2 ^ h) → Bool) → (Fin (2 ^ h) → Bool) →
    (Fin (2 ^ h) → Bool) → DTree h
  | 0, sJ, sL, sR => DTree.leaf 0 (sJ ⟨0, by simp⟩) (sL ⟨0, by simp⟩) (sR ⟨0, by simp⟩)
  | h + 1, sJ, sL, sR =>
    let lam := decide (∃ i, sJ i = true)
    let eL := decide (∃ i, sL i = true)
    let eR := decide (∃ i, sR i = true)
    if lam && (eL || eR) then
      DTree.split (buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR))
                  (buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR))
    else
      DTree.leaf (h + 1) lam eL eR

def DTree.matchesJ : ∀ {h : ℕ}, DTree h → (Fin (2 ^ h) → Bool) → Prop
  | _, .leaf _ lam _ _, sJ => (∃ i, sJ i = true) ↔ (lam = true)
  | _, .split l r, sJ => l.matchesJ (leftHalf sJ) ∧ r.matchesJ (rightHalf sJ)

def DTree.matchesL : ∀ {h : ℕ}, DTree h → (Fin (2 ^ h) → Bool) → Prop
  | _, .leaf _ _ eL _, sL => (∃ i, sL i = true) ↔ (eL = true)
  | _, .split l r, sL => l.matchesL (leftHalf sL) ∧ r.matchesL (rightHalf sL)

def DTree.matchesR : ∀ {h : ℕ}, DTree h → (Fin (2 ^ h) → Bool) → Prop
  | _, .leaf _ _ _ eR, sR => (∃ i, sR i = true) ↔ (eR = true)
  | _, .split l r, sR => l.matchesR (leftHalf sR) ∧ r.matchesR (rightHalf sR)

instance instDecidableMatchesJ : ∀ {h : ℕ} (T : DTree h) (sJ : Fin (2 ^ h) → Bool),
    Decidable (T.matchesJ sJ)
  | _, .leaf _ _ _ _, _ => inferInstanceAs (Decidable (_ ↔ _))
  | _, .split l r, sJ =>
    haveI := instDecidableMatchesJ l (leftHalf sJ)
    haveI := instDecidableMatchesJ r (rightHalf sJ)
    inferInstanceAs (Decidable (_ ∧ _))

instance instDecidableMatchesL : ∀ {h : ℕ} (T : DTree h) (sL : Fin (2 ^ h) → Bool),
    Decidable (T.matchesL sL)
  | _, .leaf _ _ _ _, _ => inferInstanceAs (Decidable (_ ↔ _))
  | _, .split l r, sL =>
    haveI := instDecidableMatchesL l (leftHalf sL)
    haveI := instDecidableMatchesL r (rightHalf sL)
    inferInstanceAs (Decidable (_ ∧ _))

instance instDecidableMatchesR : ∀ {h : ℕ} (T : DTree h) (sR : Fin (2 ^ h) → Bool),
    Decidable (T.matchesR sR)
  | _, .leaf _ _ _ _, _ => inferInstanceAs (Decidable (_ ↔ _))
  | _, .split l r, sR =>
    haveI := instDecidableMatchesR l (leftHalf sR)
    haveI := instDecidableMatchesR r (rightHalf sR)
    inferInstanceAs (Decidable (_ ∧ _))

lemma exists_fin1_iff (f : Fin (2 ^ 0) → Bool) :
    (∃ i : Fin (2 ^ 0), f i = true) ↔ f ⟨0, by simp⟩ = true := by
  constructor
  · rintro ⟨i, hi⟩
    have : i = ⟨0, by simp⟩ := by ext; omega
    rwa [← this]
  · intro h
    exact ⟨⟨0, by simp⟩, h⟩

lemma buildTree_hasLam : ∀ {h : ℕ} (sJ sL sR : Fin (2 ^ h) → Bool),
    (buildTree sJ sL sR).hasLam = decide (∃ i, sJ i = true)
  | 0, sJ, sL, sR => by
    simp only [buildTree, DTree.hasLam]
    apply Bool.eq_iff_iff.mpr
    simp
  | h + 1, sJ, sL, sR => by
    simp only [buildTree]
    split_ifs with hcond
    · simp only [DTree.hasLam, buildTree_hasLam]
      apply Bool.eq_iff_iff.mpr
      simp [exists_true_iff_halves]
    · simp [DTree.hasLam]

lemma buildTree_hasE : ∀ {h : ℕ} (sJ sL sR : Fin (2 ^ h) → Bool),
    (buildTree sJ sL sR).hasE = (decide (∃ i, sL i = true) || decide (∃ i, sR i = true))
  | 0, sJ, sL, sR => by
    simp only [buildTree, DTree.hasE]
    apply Bool.eq_iff_iff.mpr
    simp
  | h + 1, sJ, sL, sR => by
    simp only [buildTree]
    split_ifs with hcond
    · simp only [DTree.hasE, buildTree_hasE]
      apply Bool.eq_iff_iff.mpr
      simp only [Bool.or_eq_true, decide_eq_true_eq, exists_true_iff_halves]
      tauto
    · simp [DTree.hasE]

theorem buildTree_valid : ∀ {h : ℕ} (sJ sL sR : Fin (2 ^ h) → Bool),
    (buildTree sJ sL sR).Valid
  | 0, sJ, sL, sR => trivial
  | h + 1, sJ, sL, sR => by
    simp only [buildTree]
    split_ifs with hcond
    · refine ⟨buildTree_valid _ _ _, buildTree_valid _ _ _, ?_, ?_⟩
      · simp only [buildTree_hasLam, decide_eq_true_eq, ← exists_true_iff_halves]
        simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at hcond
        exact hcond.1
      · simp only [buildTree_hasE, Bool.or_eq_true, decide_eq_true_eq]
        simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at hcond
        rcases hcond.2 with hL | hR
        · rw [exists_true_iff_halves] at hL; tauto
        · rw [exists_true_iff_halves] at hR; tauto
    · simp only [DTree.Valid]
      simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at hcond ⊢
      exact hcond

lemma DTree.matchesJ_hasLam : ∀ {h : ℕ} {T : DTree h} {sJ : Fin (2 ^ h) → Bool},
    T.matchesJ sJ → ((∃ i, sJ i = true) ↔ T.hasLam = true)
  | _, .leaf _ lam _ _, sJ, hm => hm
  | _, .split l r, sJ, hm => by
    simp only [DTree.matchesJ] at hm
    simp only [DTree.hasLam, Bool.or_eq_true, exists_true_iff_halves]
    rw [DTree.matchesJ_hasLam hm.1, DTree.matchesJ_hasLam hm.2]

lemma DTree.matchesLR_hasE : ∀ {h : ℕ} {T : DTree h} {sL sR : Fin (2 ^ h) → Bool},
    T.matchesL sL → T.matchesR sR →
    (((∃ i, sL i = true) ∨ (∃ i, sR i = true)) ↔ T.hasE = true)
  | _, .leaf _ _ eL eR, sL, sR, hmL, hmR => by
    simp only [DTree.matchesL] at hmL
    simp only [DTree.matchesR] at hmR
    simp only [DTree.hasE, Bool.or_eq_true]
    rw [hmL, hmR]
  | _, .split l r, sL, sR, hmL, hmR => by
    simp only [DTree.matchesL] at hmL
    simp only [DTree.matchesR] at hmR
    simp only [DTree.hasE, Bool.or_eq_true]
    rw [exists_true_iff_halves, exists_true_iff_halves]
    have hl := DTree.matchesLR_hasE hmL.1 hmR.1
    have hr := DTree.matchesLR_hasE hmL.2 hmR.2
    tauto

lemma buildTree_matches : ∀ {h : ℕ} (sJ sL sR : Fin (2 ^ h) → Bool),
    (buildTree sJ sL sR).matchesJ sJ ∧
    (buildTree sJ sL sR).matchesL sL ∧
    (buildTree sJ sL sR).matchesR sR
  | 0, sJ, sL, sR => by
    simp [buildTree, DTree.matchesJ, DTree.matchesL, DTree.matchesR]
  | h + 1, sJ, sL, sR => by
    simp only [buildTree]
    split_ifs with hcond
    · have hl := buildTree_matches (leftHalf sJ) (leftHalf sL) (leftHalf sR)
      have hr := buildTree_matches (rightHalf sJ) (rightHalf sL) (rightHalf sR)
      exact ⟨⟨hl.1, hr.1⟩, ⟨hl.2.1, hr.2.1⟩, ⟨hl.2.2, hr.2.2⟩⟩
    · simp [DTree.matchesJ, DTree.matchesL, DTree.matchesR]

theorem buildTree_eq_iff : ∀ {h : ℕ} (T : DTree h), T.Valid →
    ∀ (sJ sL sR : Fin (2 ^ h) → Bool),
      buildTree sJ sL sR = T ↔ T.matchesJ sJ ∧ T.matchesL sL ∧ T.matchesR sR
  | 0, .leaf 0 lam eL eR, _, sJ, sL, sR => by
    simp only [buildTree, DTree.leaf.injEq, DTree.matchesJ, DTree.matchesL, DTree.matchesR,
      exists_fin1_iff]
    constructor
    · rintro ⟨rfl, rfl, rfl⟩; simp
    · rintro ⟨hJ, hL, hR⟩
      exact ⟨Bool.eq_iff_iff.mpr hJ, Bool.eq_iff_iff.mpr hL, Bool.eq_iff_iff.mpr hR⟩
  | h + 1, .leaf _ lam eL eR, hT, sJ, sL, sR => by
    constructor
    · intro heq
      have hm := buildTree_matches sJ sL sR
      rwa [heq] at hm
    · rintro ⟨hJ, hL, hR⟩
      simp only [DTree.matchesJ] at hJ
      simp only [DTree.matchesL] at hL
      simp only [DTree.matchesR] at hR
      simp only [DTree.Valid] at hT
      have hlam : decide (∃ i, sJ i = true) = lam := Bool.eq_iff_iff.mpr (by simpa using hJ)
      have heL : decide (∃ i, sL i = true) = eL := Bool.eq_iff_iff.mpr (by simpa using hL)
      have heR : decide (∃ i, sR i = true) = eR := Bool.eq_iff_iff.mpr (by simpa using hR)
      have hnot : ¬ ((lam && (eL || eR)) = true) := by
        simp only [Bool.and_eq_true, Bool.or_eq_true]
        exact hT
      simp [buildTree, hlam, heL, heR, hnot]
  | h + 1, .split l r, hT, sJ, sL, sR => by
    rcases hT with ⟨hlV, hrV, hlam, hE⟩
    constructor
    · intro heq
      have hm := buildTree_matches sJ sL sR
      rwa [heq] at hm
    · rintro ⟨hJ, hL, hR⟩
      simp only [DTree.matchesJ] at hJ
      simp only [DTree.matchesL] at hL
      simp only [DTree.matchesR] at hR
      rcases hJ with ⟨hJl, hJr⟩
      rcases hL with ⟨hLl, hLr⟩
      rcases hR with ⟨hRl, hRr⟩
      have hJex : ∃ i, sJ i = true := by
        rw [exists_true_iff_halves, DTree.matchesJ_hasLam hJl, DTree.matchesJ_hasLam hJr]
        exact hlam
      have hEex : (∃ i, sL i = true) ∨ (∃ i, sR i = true) := by
        have hl := DTree.matchesLR_hasE hLl hRl
        have hr := DTree.matchesLR_hasE hLr hRr
        rw [exists_true_iff_halves, exists_true_iff_halves]
        tauto
      have hcond : (decide (∃ i, sJ i = true) &&
          (decide (∃ i, sL i = true) || decide (∃ i, sR i = true))) = true := by
        simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq]
        exact ⟨hJex, hEex⟩
      simp only [buildTree, hcond, ↓reduceIte, DTree.split.injEq]
      exact ⟨(buildTree_eq_iff l hlV _ _ _).mpr ⟨hJl, hLl, hRl⟩,
             (buildTree_eq_iff r hrV _ _ _).mpr ⟨hJr, hLr, hRr⟩⟩

/-! ### Forests and preorder counting -/

abbrev DForest (M₀ D : ℕ) := Fin M₀ → DTree D

def forestSplits {M₀ D : ℕ} (F : DForest M₀ D) : ℕ :=
  ∑ a : Fin M₀, (F a).splits

def forestActive {M₀ D : ℕ} (F : DForest M₀ D) : ℕ :=
  ∑ a : Fin M₀, (F a).activeLeaves

def buildForest {M₀ D : ℕ} (sJ sL sR : Fin M₀ → Fin (2 ^ D) → Bool) : DForest M₀ D :=
  fun a => buildTree (sJ a) (sL a) (sR a)

def encodeDTree : ∀ {h : ℕ}, DTree h → List Bool
  | _, .leaf _ lam eL eR => [false, lam, eL, eR]
  | _, .split l r => true :: (encodeDTree l ++ encodeDTree r)

lemma encodeDTree_length : ∀ {h : ℕ} (T : DTree h),
    (encodeDTree T).length = 4 + 5 * T.splits
  | _, .leaf _ _ _ _ => by simp [encodeDTree, DTree.splits]
  | _, .split l r => by
    simp only [encodeDTree, List.length_cons, List.length_append, encodeDTree_length, DTree.splits]
    omega

lemma encodeDTree_prefix_inj : ∀ {h : ℕ} (T₁ T₂ : DTree h) (r₁ r₂ : List Bool),
    encodeDTree T₁ ++ r₁ = encodeDTree T₂ ++ r₂ → T₁ = T₂ ∧ r₁ = r₂
  | _, .leaf _ lam₁ eL₁ eR₁, .leaf _ lam₂ eL₂ eR₂, r₁, r₂, heq => by
    simp only [encodeDTree, List.cons_append, List.nil_append, List.cons.injEq] at heq
    rcases heq with ⟨_, rfl, rfl, rfl, rfl⟩
    exact ⟨rfl, rfl⟩
  | _, .leaf _ _ _ _, .split _ _, _, _, heq => by
    simp [encodeDTree] at heq
  | _, .split _ _, .leaf _ _ _ _, _, _, heq => by
    simp [encodeDTree] at heq
  | _, .split l₁ r₁', .split l₂ r₂', rem₁, rem₂, heq => by
    simp only [encodeDTree, List.cons_append, List.cons.injEq, List.append_assoc] at heq
    have hl := encodeDTree_prefix_inj l₁ l₂ (encodeDTree r₁' ++ rem₁) (encodeDTree r₂' ++ rem₂) heq.2
    rcases hl with ⟨rfl, hrem⟩
    have hr := encodeDTree_prefix_inj r₁' r₂' rem₁ rem₂ hrem
    rcases hr with ⟨rfl, rfl⟩
    exact ⟨rfl, rfl⟩

def encodeForest {D : ℕ} : ∀ {M₀ : ℕ}, DForest M₀ D → List Bool
  | 0, _ => []
  | _ + 1, F => encodeDTree (F 0) ++ encodeForest (fun i => F i.succ)

lemma encodeForest_length {D : ℕ} : ∀ {M₀ : ℕ} (F : DForest M₀ D),
    (encodeForest F).length = 4 * M₀ + 5 * forestSplits F
  | 0, F => by simp [encodeForest, forestSplits]
  | M₀ + 1, F => by
    simp only [encodeForest, List.length_append, encodeDTree_length, encodeForest_length,
      forestSplits, Fin.sum_univ_succ]
    omega

lemma encodeForest_injective {D : ℕ} : ∀ {M₀ : ℕ}, Function.Injective (@encodeForest D M₀)
  | 0, F₁, F₂, _ => by
    funext i
    exact Fin.elim0 i
  | M₀ + 1, F₁, F₂, heq => by
    simp only [encodeForest] at heq
    have h0 := encodeDTree_prefix_inj (F₁ 0) (F₂ 0) _ _ heq
    rcases h0 with ⟨hF0, hrest⟩
    have htail := encodeForest_injective hrest
    funext i
    refine Fin.cases hF0 (fun j => congrFun htail j) i

lemma list_eq_of_sigma_eq {N : ℕ} {l₁ l₂ : List Bool}
    (h₁ : l₁.length ≤ N) (h₂ : l₂.length ≤ N)
    (heq : (⟨⟨l₁.length, Nat.lt_succ_of_le h₁⟩, fun i : Fin l₁.length => l₁.get i⟩ :
        Σ k : Fin (N + 1), Fin k.val → Bool) =
      ⟨⟨l₂.length, Nat.lt_succ_of_le h₂⟩, fun i : Fin l₂.length => l₂.get i⟩) :
    l₁ = l₂ := by
  have hlen : l₁.length = l₂.length := congrArg (fun x => x.1.val) heq
  apply List.ext_get hlen
  intro n hn₁ hn₂
  have hget : ∀ (k₁ k₂ : Fin (N + 1)) (g₁ : Fin k₁.val → Bool) (g₂ : Fin k₂.val → Bool),
      (⟨k₁, g₁⟩ : Σ k : Fin (N + 1), Fin k.val → Bool) = ⟨k₂, g₂⟩ →
      ∀ (m : ℕ) (hm₁ : m < k₁.val) (hm₂ : m < k₂.val), g₁ ⟨m, hm₁⟩ = g₂ ⟨m, hm₂⟩ := by
    intro k₁ k₂ g₁ g₂ h
    cases h
    intro m hm₁ hm₂
    rfl
  exact hget _ _ _ _ heq n hn₁ hn₂

theorem card_forest_splits_le (M₀ D m : ℕ) :
    (Finset.univ.filter (fun F : DForest M₀ D => forestSplits F ≤ m)).card ≤
      2 ^ (4 * M₀ + 5 * m + 1) := by
  set N := 4 * M₀ + 5 * m
  let S := Finset.univ.filter (fun F : DForest M₀ D => forestSplits F ≤ m)
  let f : DForest M₀ D → Σ k : Fin (N + 1), (Fin k.val → Bool) := fun F =>
    if hlen : (encodeForest F).length ≤ N then
      ⟨⟨(encodeForest F).length, Nat.lt_succ_of_le hlen⟩, fun i => (encodeForest F).get i⟩
    else
      ⟨⟨0, Nat.zero_lt_succ N⟩, fun i => Fin.elim0 i⟩
  have hinj : Set.InjOn f S := by
    intro F₁ hF₁ F₂ hF₂ hfeq
    simp only [S, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hF₁ hF₂
    have hlen₁ : (encodeForest F₁).length ≤ N := by rw [encodeForest_length]; omega
    have hlen₂ : (encodeForest F₂).length ≤ N := by rw [encodeForest_length]; omega
    simp only [f, hlen₁, hlen₂, ↓reduceDIte] at hfeq
    exact encodeForest_injective (list_eq_of_sigma_eq hlen₁ hlen₂ hfeq)
  have hcard : S.card ≤ Fintype.card (Σ k : Fin (N + 1), (Fin k.val → Bool)) := by
    calc S.card = (S.image f).card := (Finset.card_image_of_injOn hinj).symm
      _ ≤ Finset.univ.card := Finset.card_le_univ _
      _ = Fintype.card _ := rfl
  refine hcard.trans ?_
  rw [Fintype.card_sigma]
  simp only [Fintype.card_pi, Fintype.card_bool, Finset.prod_const, Finset.card_univ,
    Fintype.card_fin]
  have hsum : ∑ k : Fin (N + 1), 2 ^ k.val ≤ 2 ^ (N + 1) := by
    rw [Fin.sum_univ_eq_sum_range (fun k => 2 ^ k)]
    have hgeom : ∀ n : ℕ, ∑ k ∈ Finset.range n, 2 ^ k + 1 = 2 ^ n := by
      intro n
      induction n with
      | zero => simp
      | succ n ih =>
        rw [Finset.sum_range_succ]
        omega
    have := hgeom (N + 1)
    omega
  exact hsum

/-! ### Bernoulli weights and exponential moments -/

def bernWeight {h : ℕ} (p : ℝ) (s : Fin (2 ^ h) → Bool) : ℝ :=
  ∏ i : Fin (2 ^ h), if s i then p else (1 - p)

lemma bernWeight_nonneg {h : ℕ} {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1)
    (s : Fin (2 ^ h) → Bool) : 0 ≤ bernWeight p s := by
  apply Finset.prod_nonneg
  intro i _
  cases s i <;> simp <;> linarith

lemma bernWeight_split {h : ℕ} (p : ℝ) (s : Fin (2 ^ (h + 1)) → Bool) :
    bernWeight p s = bernWeight p (leftHalf s) * bernWeight p (rightHalf s) := by
  unfold bernWeight
  rw [Fintype.prod_equiv (splitFinEquiv h) _ (fun x =>
    match x with
    | Sum.inl i => if leftHalf s i then p else (1 - p)
    | Sum.inr i => if rightHalf s i then p else (1 - p))]
  · rw [Fintype.prod_sum_type]
  · intro i
    simp only [splitFinEquiv, Equiv.coe_fn_mk]
    by_cases hi : i.val < 2 ^ h
    · simp only [hi, ↓reduceDIte, leftHalf]
      rfl
    · simp only [hi, ↓reduceDIte, rightHalf]
      congr 1
      have : (⟨i.val - 2 ^ h + 2 ^ h, by have := i.isLt; omega⟩ : Fin (2 ^ (h + 1))) = i :=
        Fin.ext (by dsimp; omega)
      rw [this]

lemma sum_bernWeight {h : ℕ} (p : ℝ) :
    ∑ s : Fin (2 ^ h) → Bool, bernWeight p s = 1 := by
  unfold bernWeight
  rw [← Fintype.prod_sum (fun (_ : Fin (2 ^ h)) (b : Bool) => if b then p else (1 - p))]
  simp

lemma sum_bernWeight_triple {h : ℕ} (p : ℝ) :
    ∑ sJ : Fin (2 ^ h) → Bool, ∑ sL : Fin (2 ^ h) → Bool, ∑ sR : Fin (2 ^ h) → Bool,
      bernWeight p sJ * bernWeight p sL * bernWeight p sR = 1 := by
  simp_rw [← Finset.mul_sum, sum_bernWeight, mul_one, ← Finset.mul_sum, sum_bernWeight, mul_one,
    sum_bernWeight]

lemma sum_bernWeight_eq_false {h : ℕ} (p : ℝ) :
    ∑ s : Fin (2 ^ h) → Bool,
      (if (∃ i, s i = true) then (0 : ℝ) else bernWeight p s) = (1 - p) ^ (2 ^ h) := by
  have huniq : ∀ s : Fin (2 ^ h) → Bool,
      (¬ ∃ i, s i = true) ↔ s = fun _ => false := by
    intro s
    constructor
    · intro h
      funext i
      cases hsi : s i
      · rfl
      · exact False.elim (h ⟨i, hsi⟩)
    · rintro rfl ⟨i, hi⟩
      simp at hi
  rw [Finset.sum_eq_single (fun _ => false)]
  · simp [bernWeight]
  · intro s _ hs
    have : ∃ i, s i = true := by
      by_contra h
      exact hs ((huniq s).mp h)
    simp [this]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma sum_bernWeight_exists_true {h : ℕ} (p : ℝ) :
    ∑ s : Fin (2 ^ h) → Bool,
      (if (∃ i, s i = true) then bernWeight p s else 0) = 1 - (1 - p) ^ (2 ^ h) := by
  have htot := sum_bernWeight (h := h) p
  have hfalse := sum_bernWeight_eq_false (h := h) p
  have hadd :
      (∑ s : Fin (2 ^ h) → Bool, if (∃ i, s i = true) then bernWeight p s else 0) +
      (∑ s : Fin (2 ^ h) → Bool, if (∃ i, s i = true) then 0 else bernWeight p s) =
      ∑ s : Fin (2 ^ h) → Bool, bernWeight p s := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro s _
    split_ifs <;> ring
  linarith

lemma one_sub_pow_le_mul (n : ℕ) {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1) :
    1 - (1 - p) ^ n ≤ (n : ℝ) * p := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hpow : (1 - p) ^ n ≤ 1 := pow_le_one₀ (by linarith) (by linarith)
    rw [pow_succ, Nat.cast_succ]
    nlinarith

lemma exp_quarter_le : Real.exp (1 / 4 : ℝ) ≤ 13 / 10 := by
  have hpos : 0 ≤ Real.exp (1 / 4 : ℝ) := (Real.exp_pos _).le
  have hpow : (Real.exp (1 / 4 : ℝ)) ^ 4 ≤ (13 / 10 : ℝ) ^ 4 := by
    rw [← Real.exp_nat_mul]
    norm_num
    have h1 := Real.exp_one_lt_d9
    linarith
  nlinarith [sq_nonneg (Real.exp (1 / 4 : ℝ)), sq_nonneg (Real.exp (1 / 4 : ℝ) - 13 / 10),
    sq_nonneg ((Real.exp (1 / 4 : ℝ)) ^ 2 - (13 / 10 : ℝ) ^ 2)]

lemma prod_le_prod_real {ι : Type*} (s : Finset ι) (f g : ι → ℝ)
    (hf : ∀ i ∈ s, 0 ≤ f i) (hfg : ∀ i ∈ s, f i ≤ g i) :
    ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i := by
  classical
  induction s using Finset.induction with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.prod_insert ha, Finset.prod_insert ha]
    have hfa : 0 ≤ f a := hf a (Finset.mem_insert_self a s)
    have hga : f a ≤ g a := hfg a (Finset.mem_insert_self a s)
    have hfs : 0 ≤ ∏ i ∈ s, f i := Finset.prod_nonneg (fun i hi => hf i (Finset.mem_insert_of_mem hi))
    have hgs : ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i :=
      ih (fun i hi => hf i (Finset.mem_insert_of_mem hi)) (fun i hi => hfg i (Finset.mem_insert_of_mem hi))
    exact mul_le_mul hga hgs hfs (le_trans hfa hga)

lemma one_le_prod_real {ι : Type*} (s : Finset ι) (f : ι → ℝ) (hf : ∀ i ∈ s, 1 ≤ f i) :
    1 ≤ ∏ i ∈ s, f i := by
  simpa using prod_le_prod_real s (fun _ => 1) f (fun _ _ => zero_le_one) hf

/-- Pointwise identity for `buildTree` splits at level `h + 1`. -/
lemma exp_splits_step {h : ℕ} (θ : ℝ) (sJ sL sR : Fin (2 ^ (h + 1)) → Bool) :
    Real.exp (θ * ((buildTree sJ sL sR).splits : ℝ)) - 1 =
      (Real.exp θ - 1) *
        (if (∃ i, sJ i = true) ∧ ((∃ i, sL i = true) ∨ (∃ i, sR i = true)) then (1 : ℝ) else 0) +
      Real.exp θ *
        (Real.exp (θ * ((buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR)).splits : ℝ)) *
         Real.exp (θ * ((buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR)).splits : ℝ)) - 1) := by
  by_cases hE : (∃ i, sJ i = true) ∧ ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
  · have hcond : (decide (∃ i, sJ i = true) &&
        (decide (∃ i, sL i = true) || decide (∃ i, sR i = true))) = true := by
      simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq]
      exact hE
    have hbt : buildTree sJ sL sR =
        DTree.split (buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR))
                    (buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR)) := by
      change (if (decide (∃ i, sJ i = true) &&
          (decide (∃ i, sL i = true) || decide (∃ i, sR i = true))) = true then _ else _) = _
      rw [hcond]; rfl
    rw [hbt, ite_eq_left_iff.mpr (fun hn => absurd hE hn)]
    simp only [DTree.splits]
    push_cast
    rw [mul_add, mul_add, Real.exp_add, Real.exp_add, mul_one]
    ring
  · have hzero_tree : ∀ {k : ℕ} (a b c : Fin (2 ^ k) → Bool),
        ¬ ((∃ i, a i = true) ∧ ((∃ i, b i = true) ∨ (∃ i, c i = true))) →
        (buildTree a b c).splits = 0 := by
      intro k a b c hnot
      cases k with
      | zero => rfl
      | succ k' =>
        have hc : (decide (∃ i, a i = true) &&
            (decide (∃ i, b i = true) || decide (∃ i, c i = true))) = false := by
          apply Bool.eq_false_iff.mpr
          intro ht
          simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at ht
          exact hnot ht
        have hbt : buildTree a b c = DTree.leaf (k' + 1) (decide (∃ i, a i = true))
            (decide (∃ i, b i = true)) (decide (∃ i, c i = true)) := by
          change (if (decide (∃ i, a i = true) &&
              (decide (∃ i, b i = true) || decide (∃ i, c i = true))) = true then _ else _) = _
          rw [hc]; simp
        rw [hbt]; rfl
    have hnotL : ¬ ((∃ i, leftHalf sJ i = true) ∧
        ((∃ i, leftHalf sL i = true) ∨ (∃ i, leftHalf sR i = true))) := by
      intro hL
      apply hE
      rw [exists_true_iff_halves, exists_true_iff_halves, exists_true_iff_halves]
      tauto
    have hnotR : ¬ ((∃ i, rightHalf sJ i = true) ∧
        ((∃ i, rightHalf sL i = true) ∨ (∃ i, rightHalf sR i = true))) := by
      intro hR
      apply hE
      rw [exists_true_iff_halves, exists_true_iff_halves, exists_true_iff_halves]
      tauto
    have hs := hzero_tree sJ sL sR hE
    have hsL := hzero_tree _ _ _ hnotL
    have hsR := hzero_tree _ _ _ hnotR
    rw [hs, hsL, hsR, ite_eq_right_iff.mpr (fun hp => absurd hp hE)]
    simp

lemma splits_arith_step {LHS Fh PE lam : ℝ}
    (hlam0 : 0 ≤ lam) (hlam : lam ≤ 1 / 4)
    (hFh_ge : 1 ≤ Fh) (hFh_le : Fh ≤ 1 + 3 * (lam / 2) ^ 2)
    (hPE0 : 0 ≤ PE) (hPE_le : PE ≤ 2 * lam ^ 2)
    (hdiff : LHS - 1 = (Real.exp (1 / 4 : ℝ) - 1) * PE + Real.exp (1 / 4 : ℝ) * (Fh ^ 2 - 1)) :
    LHS ≤ 1 + 3 * lam ^ 2 := by
  set Hh : ℝ := Fh - 1
  have hHh0 : 0 ≤ Hh := by linarith
  have hHh_le : Hh ≤ (3 / 4 : ℝ) * lam ^ 2 := by linarith
  have hFh2_sub : Fh ^ 2 - 1 = 2 * Hh + Hh ^ 2 := by ring
  have hexp_le : Real.exp (1 / 4 : ℝ) ≤ 13 / 10 := exp_quarter_le
  have hexp_ge : 1 ≤ Real.exp (1 / 4 : ℝ) := Real.one_le_exp (by norm_num)
  have hlam_sq_le : lam ^ 2 ≤ 1 / 16 := by nlinarith
  have hHh_sq : Hh ^ 2 ≤ (9 / 16 : ℝ) * lam ^ 4 := by nlinarith
  have hHh_sq2 : Hh ^ 2 ≤ (9 / 256 : ℝ) * lam ^ 2 := by nlinarith
  have hterm1 : (Real.exp (1 / 4 : ℝ) - 1) * PE ≤ (6 / 10 : ℝ) * lam ^ 2 := by nlinarith
  have hterm2 : Real.exp (1 / 4 : ℝ) * (Fh ^ 2 - 1) ≤ (24 / 10 : ℝ) * lam ^ 2 := by
    rw [hFh2_sub]
    have : 2 * Hh + Hh ^ 2 ≤ (393 / 256 : ℝ) * lam ^ 2 := by linarith
    have : 0 ≤ 2 * Hh + Hh ^ 2 := by nlinarith
    nlinarith
  linarith

/-- Exponential moment bound for splits on a single dyadic tree of height `h`. -/
lemma splits_exp_moment : ∀ (h : ℕ) {p : ℝ}, 0 ≤ p → p ≤ 1 → (2 ^ h : ℝ) * p ≤ 1 / 4 →
    ∑ sJ : Fin (2 ^ h) → Bool, ∑ sL : Fin (2 ^ h) → Bool, ∑ sR : Fin (2 ^ h) → Bool,
      bernWeight p sJ * bernWeight p sL * bernWeight p sR *
        Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ))
    ≤ 1 + 3 * ((2 ^ h : ℝ) * p) ^ 2
  | 0, p, hp0, hp1, _ => by
    simp only [buildTree, DTree.splits, Nat.cast_zero, mul_zero, Real.exp_zero, mul_one,
      sum_bernWeight_triple]
    nlinarith
  | h + 1, p, hp0, hp1, hlam => by
    set lam : ℝ := (2 ^ (h + 1) : ℝ) * p
    have hlam_half : (2 ^ h : ℝ) * p = lam / 2 := by
      simp only [lam, pow_succ]
      ring
    have hlam_half_le : (2 ^ h : ℝ) * p ≤ 1 / 4 := by linarith
    have ih := splits_exp_moment h hp0 hp1 hlam_half_le
    set Fh : ℝ :=
      ∑ sJ : Fin (2 ^ h) → Bool, ∑ sL : Fin (2 ^ h) → Bool, ∑ sR : Fin (2 ^ h) → Bool,
        bernWeight p sJ * bernWeight p sL * bernWeight p sR *
          Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ))
    have hsum1 := sum_bernWeight_triple (h := h + 1) p
    have hFh_ge : 1 ≤ Fh := by
      rw [← sum_bernWeight_triple (h := h) p]
      apply Finset.sum_le_sum; intro sJ _
      apply Finset.sum_le_sum; intro sL _
      apply Finset.sum_le_sum; intro sR _
      have hw : 0 ≤ bernWeight p sJ * bernWeight p sL * bernWeight p sR :=
        mul_nonneg (mul_nonneg (bernWeight_nonneg hp0 hp1 _) (bernWeight_nonneg hp0 hp1 _))
          (bernWeight_nonneg hp0 hp1 _)
      have hexp : 1 ≤ Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ)) :=
        Real.one_le_exp (by positivity)
      nlinarith
    have hFh2 :
        ∑ sJ : Fin (2 ^ (h + 1)) → Bool, ∑ sL : Fin (2 ^ (h + 1)) → Bool,
          ∑ sR : Fin (2 ^ (h + 1)) → Bool,
            bernWeight p sJ * bernWeight p sL * bernWeight p sR *
              (Real.exp ((1 / 4 : ℝ) * ((buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR)).splits : ℝ)) *
               Real.exp ((1 / 4 : ℝ) * ((buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR)).splits : ℝ))) =
        Fh ^ 2 := by
      let g (a b c : Fin (2 ^ h) → Bool) : ℝ :=
        bernWeight p a * bernWeight p b * bernWeight p c *
          Real.exp ((1 / 4 : ℝ) * ((buildTree a b c).splits : ℝ))
      have hstep1 :
          ∀ sJ sL sR : Fin (2 ^ (h + 1)) → Bool,
            bernWeight p sJ * bernWeight p sL * bernWeight p sR *
              (Real.exp ((1 / 4 : ℝ) * ((buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR)).splits : ℝ)) *
               Real.exp ((1 / 4 : ℝ) * ((buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR)).splits : ℝ))) =
            g (leftHalf sJ) (leftHalf sL) (leftHalf sR) *
            g (rightHalf sJ) (rightHalf sL) (rightHalf sR) := by
        intro sJ sL sR
        simp only [g, bernWeight_split]
        ring
      simp_rw [hstep1]
      trans ∑ pJ : (Fin (2 ^ h) → Bool) × (Fin (2 ^ h) → Bool),
          ∑ pL : (Fin (2 ^ h) → Bool) × (Fin (2 ^ h) → Bool),
          ∑ pR : (Fin (2 ^ h) → Bool) × (Fin (2 ^ h) → Bool),
            g pJ.1 pL.1 pR.1 * g pJ.2 pL.2 pR.2
      · refine Fintype.sum_equiv (splitFunEquiv h) _ _ (fun sJ => ?_)
        refine Fintype.sum_equiv (splitFunEquiv h) _ _ (fun sL => ?_)
        refine Fintype.sum_equiv (splitFunEquiv h) _ _ (fun sR => rfl)
      · simp_rw [Fintype.sum_prod_type]
        calc ∑ aJ, ∑ bJ, ∑ aL, ∑ bL, ∑ aR, ∑ bR, g aJ aL aR * g bJ bL bR
            = ∑ aJ, ∑ bJ, ∑ aL, ∑ bL, (∑ aR, g aJ aL aR) * (∑ bR, g bJ bL bR) := by
              congr 1; funext aJ; congr 1; funext bJ; congr 1; funext aL; congr 1; funext bL
              rw [Finset.sum_mul_sum]
          _ = ∑ aJ, ∑ bJ, (∑ aL, ∑ aR, g aJ aL aR) * (∑ bL, ∑ bR, g bJ bL bR) := by
              congr 1; funext aJ; congr 1; funext bJ
              rw [Finset.sum_mul_sum]
          _ = (∑ aJ, ∑ aL, ∑ aR, g aJ aL aR) * (∑ bJ, ∑ bL, ∑ bR, g bJ bL bR) := by
              rw [Finset.sum_mul_sum]
          _ = Fh ^ 2 := by rw [sq]
    have hdiff :
        (∑ sJ : Fin (2 ^ (h + 1)) → Bool, ∑ sL : Fin (2 ^ (h + 1)) → Bool,
          ∑ sR : Fin (2 ^ (h + 1)) → Bool,
            bernWeight p sJ * bernWeight p sL * bernWeight p sR *
              Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ))) - 1 =
        (Real.exp (1 / 4 : ℝ) - 1) *
          (∑ sJ : Fin (2 ^ (h + 1)) → Bool, ∑ sL : Fin (2 ^ (h + 1)) → Bool,
            ∑ sR : Fin (2 ^ (h + 1)) → Bool,
              bernWeight p sJ * bernWeight p sL * bernWeight p sR *
                (if (∃ i, sJ i = true) ∧ ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
                 then (1 : ℝ) else 0)) +
        Real.exp (1 / 4 : ℝ) * (Fh ^ 2 - 1) := by
      calc (∑ sJ, ∑ sL, ∑ sR, bernWeight p sJ * bernWeight p sL * bernWeight p sR *
              Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ))) - 1
          = ∑ sJ, ∑ sL, ∑ sR, bernWeight p sJ * bernWeight p sL * bernWeight p sR *
              (Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ)) - 1) := by
            conv_lhs => rhs; rw [← hsum1]
            simp_rw [← Finset.sum_sub_distrib]
            congr 1; funext sJ; congr 1; funext sL; congr 1; funext sR
            ring
        _ = ∑ sJ, ∑ sL, ∑ sR,
              ((Real.exp (1 / 4 : ℝ) - 1) *
                (bernWeight p sJ * bernWeight p sL * bernWeight p sR *
                  (if (∃ i, sJ i = true) ∧ ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
                   then (1 : ℝ) else 0)) +
               Real.exp (1 / 4 : ℝ) *
                (bernWeight p sJ * bernWeight p sL * bernWeight p sR *
                  (Real.exp ((1 / 4 : ℝ) * ((buildTree (leftHalf sJ) (leftHalf sL) (leftHalf sR)).splits : ℝ)) *
                   Real.exp ((1 / 4 : ℝ) * ((buildTree (rightHalf sJ) (rightHalf sL) (rightHalf sR)).splits : ℝ))) -
                 bernWeight p sJ * bernWeight p sL * bernWeight p sR)) := by
            congr 1; funext sJ; congr 1; funext sL; congr 1; funext sR
            rw [exp_splits_step]
            ring
        _ = _ := by
            simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
            rw [hFh2, hsum1]
    set PE : ℝ :=
      ∑ sJ : Fin (2 ^ (h + 1)) → Bool, ∑ sL : Fin (2 ^ (h + 1)) → Bool,
        ∑ sR : Fin (2 ^ (h + 1)) → Bool,
          bernWeight p sJ * bernWeight p sL * bernWeight p sR *
            (if (∃ i, sJ i = true) ∧ ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
             then (1 : ℝ) else 0)
    have hPE : PE ≤ 2 * lam ^ 2 := by
      have hfactor : PE =
          (∑ sJ : Fin (2 ^ (h + 1)) → Bool, if (∃ i, sJ i = true) then bernWeight p sJ else 0) *
          (∑ sL : Fin (2 ^ (h + 1)) → Bool, ∑ sR : Fin (2 ^ (h + 1)) → Bool,
            if ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
            then bernWeight p sL * bernWeight p sR else 0) := by
        simp only [PE]
        rw [Finset.sum_mul]
        congr 1; funext sJ
        rw [Finset.mul_sum]
        congr 1; funext sL
        rw [Finset.mul_sum]
        congr 1; funext sR
        by_cases hJ : ∃ i, sJ i = true <;> by_cases hLR : (∃ i, sL i = true) ∨ (∃ i, sR i = true) <;>
          simp [hJ, hLR, mul_assoc]
      rw [hfactor, sum_bernWeight_exists_true]
      have hLR_le :
          (∑ sL : Fin (2 ^ (h + 1)) → Bool, ∑ sR : Fin (2 ^ (h + 1)) → Bool,
            if ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
            then bernWeight p sL * bernWeight p sR else 0) ≤ 2 * lam := by
        have hstep :
            ∀ sL sR : Fin (2 ^ (h + 1)) → Bool,
              (if ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
               then bernWeight p sL * bernWeight p sR else 0) ≤
              (if (∃ i, sL i = true) then bernWeight p sL else 0) * bernWeight p sR +
              bernWeight p sL * (if (∃ i, sR i = true) then bernWeight p sR else 0) := by
          intro sL sR
          have hL0 := bernWeight_nonneg hp0 hp1 sL
          have hR0 := bernWeight_nonneg hp0 hp1 sR
          by_cases h1 : ∃ i, sL i = true <;> by_cases h2 : ∃ i, sR i = true <;>
            simp [h1, h2] <;> nlinarith
        calc _ ≤ ∑ sL, ∑ sR,
                ((if (∃ i, sL i = true) then bernWeight p sL else 0) * bernWeight p sR +
                 bernWeight p sL * (if (∃ i, sR i = true) then bernWeight p sR else 0)) := by
              apply Finset.sum_le_sum; intro sL _; apply Finset.sum_le_sum; intro sR _
              exact hstep sL sR
          _ = (1 - (1 - p) ^ (2 ^ (h + 1))) + (1 - (1 - p) ^ (2 ^ (h + 1))) := by
              have hpart1 :
                  ∑ sL : Fin (2 ^ (h + 1)) → Bool, ∑ sR : Fin (2 ^ (h + 1)) → Bool,
                    (if (∃ i, sL i = true) then bernWeight p sL else 0) * bernWeight p sR =
                  1 - (1 - p) ^ (2 ^ (h + 1)) := by
                simp_rw [← Finset.mul_sum, sum_bernWeight, mul_one, sum_bernWeight_exists_true]
              have hpart2 :
                  ∑ sL : Fin (2 ^ (h + 1)) → Bool, ∑ sR : Fin (2 ^ (h + 1)) → Bool,
                    bernWeight p sL * (if (∃ i, sR i = true) then bernWeight p sR else 0) =
                  1 - (1 - p) ^ (2 ^ (h + 1)) := by
                simp_rw [← Finset.mul_sum, sum_bernWeight_exists_true, ← Finset.sum_mul,
                  sum_bernWeight, one_mul]
              simp_rw [Finset.sum_add_distrib]
              rw [hpart1, hpart2]
          _ ≤ 2 * lam := by
              have h1 := one_sub_pow_le_mul (2 ^ (h + 1)) hp0 hp1
              push_cast at h1
              linarith
      have hJ_le : 1 - (1 - p) ^ (2 ^ (h + 1)) ≤ lam := by
        have h1 := one_sub_pow_le_mul (2 ^ (h + 1)) hp0 hp1
        push_cast at h1
        exact h1
      have hJ_nn : 0 ≤ 1 - (1 - p) ^ (2 ^ (h + 1)) := by
        have : (1 - p) ^ (2 ^ (h + 1)) ≤ 1 := pow_le_one₀ (by linarith) (by linarith)
        linarith
      have hLR_nn : 0 ≤ ∑ sL : Fin (2 ^ (h + 1)) → Bool, ∑ sR : Fin (2 ^ (h + 1)) → Bool,
          if ((∃ i, sL i = true) ∨ (∃ i, sR i = true))
          then bernWeight p sL * bernWeight p sR else 0 := by
        apply Finset.sum_nonneg; intro sL _; apply Finset.sum_nonneg; intro sR _
        split_ifs
        · exact mul_nonneg (bernWeight_nonneg hp0 hp1 _) (bernWeight_nonneg hp0 hp1 _)
        · exact le_rfl
      nlinarith
    have hPE0 : 0 ≤ PE := by
      apply Finset.sum_nonneg; intro sJ _; apply Finset.sum_nonneg; intro sL _
      apply Finset.sum_nonneg; intro sR _
      have hw := mul_nonneg (mul_nonneg (bernWeight_nonneg hp0 hp1 sJ) (bernWeight_nonneg hp0 hp1 sL))
        (bernWeight_nonneg hp0 hp1 sR)
      split_ifs <;> linarith
    exact splits_arith_step (by positivity) hlam hFh_ge (by rwa [hlam_half] at ih) hPE0 hPE hdiff

lemma activeLeaves_le_card : ∀ {h : ℕ} (sJ sL sR : Fin (2 ^ h) → Bool),
    (buildTree sJ sL sR).activeLeaves ≤ (Finset.univ.filter (fun i => sJ i = true)).card
  | 0, sJ, sL, sR => by
    simp only [buildTree, DTree.activeLeaves]
    cases hs : sJ ⟨0, by simp⟩
    · simp
    · simp only [↓reduceIte]
      exact Finset.card_pos.mpr ⟨⟨0, by simp⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hs⟩⟩
  | h + 1, sJ, sL, sR => by
    simp only [buildTree]
    split_ifs with hcond
    · simp only [DTree.activeLeaves]
      have hl := activeLeaves_le_card (leftHalf sJ) (leftHalf sL) (leftHalf sR)
      have hr := activeLeaves_le_card (rightHalf sJ) (rightHalf sL) (rightHalf sR)
      have hcard_split :
          (Finset.univ.filter (fun i : Fin (2 ^ h) => leftHalf sJ i = true)).card +
          (Finset.univ.filter (fun i : Fin (2 ^ h) => rightHalf sJ i = true)).card =
          (Finset.univ.filter (fun i : Fin (2 ^ (h + 1)) => sJ i = true)).card := by
        rw [Finset.card_filter, Finset.card_filter, Finset.card_filter]
        symm
        rw [Fintype.sum_equiv (splitFinEquiv h) _ (fun x =>
          match x with
          | Sum.inl i => if leftHalf sJ i = true then 1 else 0
          | Sum.inr i => if rightHalf sJ i = true then 1 else 0)]
        · rw [Fintype.sum_sum_type]
        · intro i
          simp only [splitFinEquiv, Equiv.coe_fn_mk]
          by_cases hi : i.val < 2 ^ h
          · simp only [hi, ↓reduceDIte, leftHalf]
            rfl
          · have hidx : rightHalf sJ ⟨i.val - 2 ^ h, fin_sub_pow_lt i hi⟩ = sJ i := by
              simp only [rightHalf]
              congr 1
              exact Fin.ext (by dsimp; omega)
            simp only [hi, ↓reduceDIte, hidx]
      omega
    · simp only [DTree.activeLeaves]
      by_cases hJ : ∃ i, sJ i = true
      · simp only [decide_eq_true hJ, ↓reduceIte]
        exact Finset.card_pos.mpr (by rcases hJ with ⟨i, hi⟩; exact ⟨i, by simp [hi]⟩)
      · simp [hJ]

lemma active_exp_moment (h : ℕ) {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1) :
    ∑ sJ : Fin (2 ^ h) → Bool, ∑ sL : Fin (2 ^ h) → Bool, ∑ sR : Fin (2 ^ h) → Bool,
      bernWeight p sJ * bernWeight p sL * bernWeight p sR *
        Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).activeLeaves : ℝ))
    ≤ Real.exp ((2 ^ h : ℝ) * p) := by
  have hle :
      ∑ sJ : Fin (2 ^ h) → Bool, ∑ sL : Fin (2 ^ h) → Bool, ∑ sR : Fin (2 ^ h) → Bool,
        bernWeight p sJ * bernWeight p sL * bernWeight p sR *
          Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).activeLeaves : ℝ))
      ≤ ∑ sJ : Fin (2 ^ h) → Bool,
          bernWeight p sJ *
            Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) := by
    apply Finset.sum_le_sum; intro sJ _
    calc ∑ sL, ∑ sR, bernWeight p sJ * bernWeight p sL * bernWeight p sR *
            Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).activeLeaves : ℝ))
        ≤ ∑ sL, ∑ sR, bernWeight p sJ * bernWeight p sL * bernWeight p sR *
            Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) := by
          apply Finset.sum_le_sum; intro sL _; apply Finset.sum_le_sum; intro sR _
          apply mul_le_mul_of_nonneg_left
          · apply Real.exp_le_exp.mpr
            have hact := activeLeaves_le_card sJ sL sR
            exact mul_le_mul_of_nonneg_left (Nat.cast_le.mpr hact) (by norm_num)
          · exact mul_nonneg (mul_nonneg (bernWeight_nonneg hp0 hp1 _) (bernWeight_nonneg hp0 hp1 _))
              (bernWeight_nonneg hp0 hp1 _)
      _ = bernWeight p sJ *
            Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) := by
          have h1 : ∀ sL : Fin (2 ^ h) → Bool,
              ∑ sR : Fin (2 ^ h) → Bool, bernWeight p sJ * bernWeight p sL * bernWeight p sR *
                Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) =
              bernWeight p sJ * bernWeight p sL *
                Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) := by
            intro sL
            rw [← Finset.sum_mul, ← Finset.mul_sum, sum_bernWeight, mul_one]
          simp_rw [h1, ← Finset.sum_mul, ← Finset.mul_sum, sum_bernWeight, mul_one]
  refine hle.trans ?_
  have hprod_eq :
      ∑ sJ : Fin (2 ^ h) → Bool,
        bernWeight p sJ *
          Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) =
      (1 - p + p * Real.exp (1 / 4 : ℝ)) ^ (2 ^ h) := by
    have hterm : ∀ sJ : Fin (2 ^ h) → Bool,
        bernWeight p sJ *
          Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) =
        ∏ i : Fin (2 ^ h), (if sJ i then p * Real.exp (1 / 4 : ℝ) else (1 - p)) := by
      intro sJ
      unfold bernWeight
      have hcard :
          Real.exp ((1 / 4 : ℝ) * ((Finset.univ.filter (fun i => sJ i = true)).card : ℝ)) =
          ∏ i : Fin (2 ^ h), if sJ i then Real.exp (1 / 4 : ℝ) else 1 := by
        rw [Finset.card_filter, Nat.cast_sum, Finset.mul_sum, Real.exp_sum]
        apply Finset.prod_congr rfl
        intro i _
        cases sJ i <;> simp
      rw [hcard, ← Finset.prod_mul_distrib]
      apply Finset.prod_congr rfl
      intro i _
      cases sJ i <;> simp
    simp_rw [hterm]
    rw [← Fintype.prod_sum (fun (_ : Fin (2 ^ h)) (b : Bool) =>
      if b then p * Real.exp (1 / 4 : ℝ) else (1 - p))]
    simp [add_comm]
  rw [hprod_eq]
  have hbase_le : 1 - p + p * Real.exp (1 / 4 : ℝ) ≤ Real.exp p := by
    have h1 := exp_quarter_le
    have h2 : 1 - p + p * Real.exp (1 / 4 : ℝ) ≤ 1 + p := by nlinarith
    exact h2.trans (by linarith [Real.add_one_le_exp p])
  have hbase_nn : 0 ≤ 1 - p + p * Real.exp (1 / 4 : ℝ) := by
    have : 0 ≤ Real.exp (1 / 4 : ℝ) := (Real.exp_pos _).le
    nlinarith
  calc (1 - p + p * Real.exp (1 / 4 : ℝ)) ^ (2 ^ h)
      ≤ (Real.exp p) ^ (2 ^ h) := pow_le_pow_left₀ hbase_nn hbase_le _
    _ = Real.exp ((2 ^ h : ℝ) * p) := by rw [← Real.exp_nat_mul]; push_cast; rfl

/-! ### Elementary Cauchy-Schwarz and 3-way Hölder on finite weighted sums -/

lemma weighted_cauchy_schwarz {α : Type*} [Fintype α] (w f g : α → ℝ)
    (hw : ∀ x, 0 ≤ w x) (hf : ∀ x, 0 < f x) (hg : ∀ x, 0 < g x)
    (hA : 0 < ∑ x, w x * f x ^ 2) (hB : 0 < ∑ x, w x * g x ^ 2) :
    ∑ x, w x * f x * g x ≤ Real.sqrt (∑ x, w x * f x ^ 2) * Real.sqrt (∑ x, w x * g x ^ 2) := by
  set A := Real.sqrt (∑ x, w x * f x ^ 2)
  set B := Real.sqrt (∑ x, w x * g x ^ 2)
  have hApos : 0 < A := Real.sqrt_pos.mpr hA
  have hBpos : 0 < B := Real.sqrt_pos.mpr hB
  have hAB : 0 < A * B := mul_pos hApos hBpos
  have hsum : ∑ x, w x * (f x / A) * (g x / B) ≤ 1 := by
    calc ∑ x, w x * (f x / A) * (g x / B)
        ≤ ∑ x, w x * ((f x / A) ^ 2 + (g x / B) ^ 2) / 2 := by
          apply Finset.sum_le_sum; intro x _
          have := sq_nonneg (f x / A - g x / B)
          have hwx := hw x
          nlinarith
      _ = ((∑ x, w x * f x ^ 2) / A ^ 2 + (∑ x, w x * g x ^ 2) / B ^ 2) / 2 := by
          have h1 : ∀ x : α, w x * ((f x / A) ^ 2 + (g x / B) ^ 2) / 2 =
              (w x * f x ^ 2 / A ^ 2 + w x * g x ^ 2 / B ^ 2) / 2 := by
            intro x; ring
          simp_rw [h1, ← Finset.sum_div, Finset.sum_add_distrib, ← Finset.sum_div]
      _ = 1 := by
          rw [Real.sq_sqrt hA.le, Real.sq_sqrt hB.le, div_self hA.ne', div_self hB.ne']
          norm_num
  have hmul : ∑ x, w x * (f x / A) * (g x / B) = (∑ x, w x * f x * g x) / (A * B) := by
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl; intro x _; ring
  rw [hmul, div_le_one hAB] at hsum
  exact hsum

lemma weighted_holder3 {α : Type*} [Fintype α] (w f₀ f₁ f₂ : α → ℝ)
    (hw : ∀ x, 0 ≤ w x) (hf₀ : ∀ x, 0 < f₀ x) (hf₁ : ∀ x, 0 < f₁ x) (hf₂ : ∀ x, 0 < f₂ x)
    (hS₀ : 0 < ∑ x, w x * f₀ x ^ 3) (hS₁ : 0 < ∑ x, w x * f₁ x ^ 3)
    (hS₂ : 0 < ∑ x, w x * f₂ x ^ 3) :
    ∑ x, w x * (f₀ x * f₁ x * f₂ x) ≤
      (∑ x, w x * f₀ x ^ 3) ^ (1 / 3 : ℝ) *
      (∑ x, w x * f₁ x ^ 3) ^ (1 / 3 : ℝ) *
      (∑ x, w x * f₂ x ^ 3) ^ (1 / 3 : ℝ) := by
  set A₀ := (∑ x, w x * f₀ x ^ 3) ^ (1 / 3 : ℝ)
  set A₁ := (∑ x, w x * f₁ x ^ 3) ^ (1 / 3 : ℝ)
  set A₂ := (∑ x, w x * f₂ x ^ 3) ^ (1 / 3 : ℝ)
  have hA₀ : 0 < A₀ := Real.rpow_pos_of_pos hS₀ _
  have hA₁ : 0 < A₁ := Real.rpow_pos_of_pos hS₁ _
  have hA₂ : 0 < A₂ := Real.rpow_pos_of_pos hS₂ _
  have hA₀3 : A₀ ^ 3 = ∑ x, w x * f₀ x ^ 3 := by
    rw [← Real.rpow_natCast A₀ 3, ← Real.rpow_mul hS₀.le]
    norm_num
  have hA₁3 : A₁ ^ 3 = ∑ x, w x * f₁ x ^ 3 := by
    rw [← Real.rpow_natCast A₁ 3, ← Real.rpow_mul hS₁.le]
    norm_num
  have hA₂3 : A₂ ^ 3 = ∑ x, w x * f₂ x ^ 3 := by
    rw [← Real.rpow_natCast A₂ 3, ← Real.rpow_mul hS₂.le]
    norm_num
  have hsum : ∑ x, w x * ((f₀ x / A₀) * (f₁ x / A₁) * (f₂ x / A₂)) ≤ 1 := by
    calc ∑ x, w x * ((f₀ x / A₀) * (f₁ x / A₁) * (f₂ x / A₂))
        ≤ ∑ x, w x * ((f₀ x / A₀) ^ 3 + (f₁ x / A₁) ^ 3 + (f₂ x / A₂) ^ 3) / 3 := by
          apply Finset.sum_le_sum; intro x _
          set a := f₀ x / A₀
          set b := f₁ x / A₁
          set c := f₂ x / A₂
          have ha : 0 < a := div_pos (hf₀ x) hA₀
          have hb : 0 < b := div_pos (hf₁ x) hA₁
          have hc : 0 < c := div_pos (hf₂ x) hA₂
          have hamgm : a * b * c ≤ (a ^ 3 + b ^ 3 + c ^ 3) / 3 := by
            have hident : a ^ 3 + b ^ 3 + c ^ 3 - 3 * (a * b * c) =
                (a + b + c) * ((a - b) ^ 2 + (b - c) ^ 2 + (c - a) ^ 2) / 2 := by ring
            have hnn : 0 ≤ (a + b + c) * ((a - b) ^ 2 + (b - c) ^ 2 + (c - a) ^ 2) / 2 := by
              positivity
            linarith
          have hwx := hw x
          nlinarith
      _ = ((∑ x, w x * f₀ x ^ 3) / A₀ ^ 3 + (∑ x, w x * f₁ x ^ 3) / A₁ ^ 3 +
           (∑ x, w x * f₂ x ^ 3) / A₂ ^ 3) / 3 := by
          have h1 : ∀ x : α, w x * ((f₀ x / A₀) ^ 3 + (f₁ x / A₁) ^ 3 + (f₂ x / A₂) ^ 3) / 3 =
              (w x * f₀ x ^ 3 / A₀ ^ 3 + w x * f₁ x ^ 3 / A₁ ^ 3 + w x * f₂ x ^ 3 / A₂ ^ 3) / 3 := by
            intro x; ring
          simp_rw [h1, ← Finset.sum_div, Finset.sum_add_distrib, ← Finset.sum_div]
      _ = 1 := by
          rw [hA₀3, hA₁3, hA₂3, div_self hS₀.ne', div_self hS₁.ne', div_self hS₂.ne']
          norm_num
  have hmul : ∑ x, w x * ((f₀ x / A₀) * (f₁ x / A₁) * (f₂ x / A₂)) =
      (∑ x, w x * (f₀ x * f₁ x * f₂ x)) / (A₀ * A₁ * A₂) := by
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl; intro x _; ring
  rw [hmul, div_le_one (mul_pos (mul_pos hA₀ hA₁) hA₂)] at hsum
  exact hsum

/-- Single bond, single root interval moment bound. -/
lemma single_bond_root_moment (D : ℕ) {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1)
    (hlam : (2 ^ D : ℝ) * p ≤ 1 / 4) :
    ∑ sJ : Fin (2 ^ D) → Bool, ∑ sL : Fin (2 ^ D) → Bool, ∑ sR : Fin (2 ^ D) → Bool,
      bernWeight p sJ * bernWeight p sL * bernWeight p sR *
        Real.exp ((1 / 8 : ℝ) * (((buildTree sJ sL sR).splits +
          (buildTree sJ sL sR).activeLeaves : ℕ) : ℝ))
    ≤ Real.exp ((2 ^ D : ℝ) * p) := by
  let β := (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool)
  let wt : β → ℝ := fun x => bernWeight p x.1 * bernWeight p x.2.1 * bernWeight p x.2.2
  let f : β → ℝ := fun x => Real.exp ((1 / 8 : ℝ) * ((buildTree x.1 x.2.1 x.2.2).splits : ℝ))
  let g : β → ℝ := fun x => Real.exp ((1 / 8 : ℝ) * ((buildTree x.1 x.2.1 x.2.2).activeLeaves : ℝ))
  have hwt_nn : ∀ x, 0 ≤ wt x := fun x =>
    mul_nonneg (mul_nonneg (bernWeight_nonneg hp0 hp1 _) (bernWeight_nonneg hp0 hp1 _))
      (bernWeight_nonneg hp0 hp1 _)
  have hwt_sum : ∑ x : β, wt x = 1 := by
    simp only [β, wt, Fintype.sum_prod_type]
    exact sum_bernWeight_triple p
  have hf_pos : ∀ x, 0 < f x := fun _ => Real.exp_pos _
  have hg_pos : ∀ x, 0 < g x := fun _ => Real.exp_pos _
  have hS1_pos : 0 < ∑ x : β, wt x * f x ^ 2 := by
    have : (1 : ℝ) ≤ ∑ x : β, wt x * f x ^ 2 := by
      rw [← hwt_sum]
      apply Finset.sum_le_sum; intro x _
      have : 1 ≤ f x ^ 2 := by
        rw [sq, ← Real.exp_add]; exact Real.one_le_exp (by positivity)
      nlinarith [hwt_nn x]
    linarith
  have hS2_pos : 0 < ∑ x : β, wt x * g x ^ 2 := by
    have : (1 : ℝ) ≤ ∑ x : β, wt x * g x ^ 2 := by
      rw [← hwt_sum]
      apply Finset.sum_le_sum; intro x _
      have : 1 ≤ g x ^ 2 := by
        rw [sq, ← Real.exp_add]; exact Real.one_le_exp (by positivity)
      nlinarith [hwt_nn x]
    linarith
  have hcs := weighted_cauchy_schwarz wt f g hwt_nn hf_pos hg_pos hS1_pos hS2_pos
  have hlhs :
      ∑ sJ : Fin (2 ^ D) → Bool, ∑ sL : Fin (2 ^ D) → Bool, ∑ sR : Fin (2 ^ D) → Bool,
        bernWeight p sJ * bernWeight p sL * bernWeight p sR *
          Real.exp ((1 / 8 : ℝ) * (((buildTree sJ sL sR).splits +
            (buildTree sJ sL sR).activeLeaves : ℕ) : ℝ)) =
      ∑ x : β, wt x * f x * g x := by
    simp only [β, wt, f, g, Fintype.sum_prod_type]
    congr 1; funext sJ; congr 1; funext sL; congr 1; funext sR
    push_cast
    rw [mul_add, Real.exp_add]
    ring
  rw [hlhs]
  refine hcs.trans ?_
  have h1 : ∑ x : β, wt x * f x ^ 2 ≤ Real.exp ((2 ^ D : ℝ) * p) := by
    have heq : ∑ x : β, wt x * f x ^ 2 =
        ∑ sJ : Fin (2 ^ D) → Bool, ∑ sL : Fin (2 ^ D) → Bool, ∑ sR : Fin (2 ^ D) → Bool,
          bernWeight p sJ * bernWeight p sL * bernWeight p sR *
            Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).splits : ℝ)) := by
      simp only [β, wt, f, Fintype.sum_prod_type]
      congr 1; funext sJ; congr 1; funext sL; congr 1; funext sR
      rw [sq, ← Real.exp_add]
      congr 2; ring
    rw [heq]
    have hsp := splits_exp_moment D hp0 hp1 hlam
    have hlam0 : 0 ≤ (2 ^ D : ℝ) * p := by positivity
    calc _ ≤ 1 + 3 * ((2 ^ D : ℝ) * p) ^ 2 := hsp
      _ ≤ 1 + (2 ^ D : ℝ) * p := by nlinarith
      _ ≤ Real.exp ((2 ^ D : ℝ) * p) := by linarith [Real.add_one_le_exp ((2 ^ D : ℝ) * p)]
  have h2 : ∑ x : β, wt x * g x ^ 2 ≤ Real.exp ((2 ^ D : ℝ) * p) := by
    have heq : ∑ x : β, wt x * g x ^ 2 =
        ∑ sJ : Fin (2 ^ D) → Bool, ∑ sL : Fin (2 ^ D) → Bool, ∑ sR : Fin (2 ^ D) → Bool,
          bernWeight p sJ * bernWeight p sL * bernWeight p sR *
            Real.exp ((1 / 4 : ℝ) * ((buildTree sJ sL sR).activeLeaves : ℝ)) := by
      simp only [β, wt, g, Fintype.sum_prod_type]
      congr 1; funext sJ; congr 1; funext sL; congr 1; funext sR
      rw [sq, ← Real.exp_add]
      congr 2; ring
    rw [heq]
    exact active_exp_moment D hp0 hp1
  calc Real.sqrt (∑ x : β, wt x * f x ^ 2) * Real.sqrt (∑ x : β, wt x * g x ^ 2)
      ≤ Real.sqrt (Real.exp ((2 ^ D : ℝ) * p)) * Real.sqrt (Real.exp ((2 ^ D : ℝ) * p)) := by
        exact mul_le_mul (Real.sqrt_le_sqrt h1) (Real.sqrt_le_sqrt h2) (Real.sqrt_nonneg _)
          (Real.sqrt_nonneg _)
    _ = Real.exp ((2 ^ D : ℝ) * p) := Real.mul_self_sqrt (Real.exp_pos _).le

/-- Product factorization of disjoint consecutive triples on `Fin N → α`. -/
def finShift1 {N : ℕ} (j : Fin N) : Fin N :=
  if h : j.val + 1 < N then ⟨j.val + 1, h⟩ else j

def finShift2 {N : ℕ} (j : Fin N) : Fin N :=
  if h : j.val + 2 < N then ⟨j.val + 2, h⟩ else j

lemma prod_triples_expectation_sub {α : Type*} [Fintype α] (N : ℕ) (w : α → ℝ)
    (hw1 : ∑ x : α, w x = 1) (g : ℕ → α → α → α → ℝ)
    (A : Finset (Fin N)) (K : Finset (Fin N))
    (hlt : ∀ j ∈ K, j.val + 2 < N)
    (hmem : ∀ j ∈ K, j ∈ A ∧ finShift1 j ∈ A ∧ finShift2 j ∈ A)
    (hsep : ∀ j₁ ∈ K, ∀ j₂ ∈ K, j₁ ≠ j₂ → j₁.val + 2 < j₂.val ∨ j₂.val + 2 < j₁.val) :
    ∑ S : {k : Fin N // k ∈ A} → α, (∏ k : {k : Fin N // k ∈ A}, w (S k)) *
      (∏ j ∈ K.attach, g j.val.val
        (S ⟨j.val, (hmem j.val j.prop).1⟩)
        (S ⟨finShift1 j.val, (hmem j.val j.prop).2.1⟩)
        (S ⟨finShift2 j.val, (hmem j.val j.prop).2.2⟩)) =
    ∏ j ∈ K, (∑ x : α, ∑ y : α, ∑ z : α, w x * w y * w z * g j.val x y z) := by
  classical
  induction K using Finset.induction generalizing A with
  | empty =>
    simp only [Finset.attach_empty, Finset.prod_empty, mul_one]
    rw [← Fintype.prod_sum (fun (_ : {k : Fin N // k ∈ A}) (x : α) => w x)]
    simp [hw1]
  | insert j₀ K' hj₀ ih =>
    have hlt0 : j₀.val + 2 < N := hlt j₀ (Finset.mem_insert_self j₀ K')
    have hlt01 : j₀.val + 1 < N := by omega
    have hmem0 := hmem j₀ (Finset.mem_insert_self j₀ K')
    let T0 : Finset (Fin N) := {j₀, finShift1 j₀, finShift2 j₀}
    let A' : Finset (Fin N) := A \ T0
    have hne01 : j₀ ≠ finShift1 j₀ := by
      intro heq; have := congrArg Fin.val heq; simp [finShift1, hlt01] at this
    have hne02 : j₀ ≠ finShift2 j₀ := by
      intro heq; have := congrArg Fin.val heq; simp [finShift2, hlt0] at this
    have hne12 : finShift1 j₀ ≠ finShift2 j₀ := by
      intro heq; have := congrArg Fin.val heq; simp [finShift1, finShift2, hlt01, hlt0] at this
    let eCoord : {k : Fin N // k ∈ A} ≃ Fin 3 ⊕ {k : Fin N // k ∈ A'} :=
      { toFun := fun k =>
          if h0 : k.val = j₀ then Sum.inl 0
          else if h1 : k.val = finShift1 j₀ then Sum.inl 1
          else if h2 : k.val = finShift2 j₀ then Sum.inl 2
          else Sum.inr ⟨k.val, Finset.mem_sdiff.mpr ⟨k.prop, by
            simp only [T0, Finset.mem_insert, Finset.mem_singleton, not_or]
            exact ⟨h0, h1, h2⟩⟩⟩
        invFun := fun
          | Sum.inl ⟨0, _⟩ => ⟨j₀, hmem0.1⟩
          | Sum.inl ⟨1, _⟩ => ⟨finShift1 j₀, hmem0.2.1⟩
          | Sum.inl ⟨2, _⟩ => ⟨finShift2 j₀, hmem0.2.2⟩
          | Sum.inr k => ⟨k.val, (Finset.mem_sdiff.mp k.prop).1⟩
        left_inv := fun k => by
          by_cases h0 : k.val = j₀
          · dsimp only; rw [dif_pos h0]; exact Subtype.ext h0.symm
          · by_cases h1 : k.val = finShift1 j₀
            · dsimp only; rw [dif_neg h0, dif_pos h1]; exact Subtype.ext h1.symm
            · by_cases h2 : k.val = finShift2 j₀
              · dsimp only; rw [dif_neg h0, dif_neg h1, dif_pos h2]; exact Subtype.ext h2.symm
              · dsimp only; rw [dif_neg h0, dif_neg h1, dif_neg h2]
        right_inv := fun x => by
          rcases x with i | k
          · fin_cases i
            · simp
            · simp [hne01.symm]
            · simp [hne02.symm, hne12.symm]
          · have hk := Finset.mem_sdiff.mp k.prop
            simp only [T0, Finset.mem_insert, Finset.mem_singleton, not_or] at hk
            simp [hk.2.1, hk.2.2.1, hk.2.2.2] }
    let eFun : ({k : Fin N // k ∈ A} → α) ≃ (Fin 3 → α) × ({k : Fin N // k ∈ A'} → α) :=
      (Equiv.arrowCongr eCoord (Equiv.refl α)).trans (Equiv.sumArrowEquivProdArrow _ _ α)
    have hK'_lt : ∀ j ∈ K', j.val + 2 < N := fun j hj => hlt j (Finset.mem_insert_of_mem hj)
    have hK'_mem : ∀ j ∈ K', j ∈ A' ∧ finShift1 j ∈ A' ∧ finShift2 j ∈ A' := by
      intro j hj
      have hj_ins : j ∈ insert j₀ K' := Finset.mem_insert_of_mem hj
      have hmj := hmem j hj_ins
      have hltj := hlt j hj_ins
      have hltj1 : j.val + 1 < N := by omega
      have hne : j ≠ j₀ := fun h => hj₀ (h ▸ hj)
      have hsepj := hsep j hj_ins j₀ (Finset.mem_insert_self _ _) hne
      have hnotT0 : ∀ x : Fin N, (x.val = j.val ∨ x.val = j.val + 1 ∨ x.val = j.val + 2) → x ∉ T0 := by
        intro x hx hxT
        simp only [T0, Finset.mem_insert, Finset.mem_singleton] at hxT
        rcases hxT with rfl | rfl | rfl
        · rcases hx with h | h | h <;> omega
        · simp only [finShift1, hlt01, ↓reduceDIte] at hx; rcases hx with h | h | h <;> omega
        · simp only [finShift2, hlt0, ↓reduceDIte] at hx; rcases hx with h | h | h <;> omega
      refine ⟨Finset.mem_sdiff.mpr ⟨hmj.1, hnotT0 j (Or.inl rfl)⟩,
              Finset.mem_sdiff.mpr ⟨hmj.2.1, hnotT0 (finShift1 j) (Or.inr (Or.inl (by simp [finShift1, hltj1])))⟩,
              Finset.mem_sdiff.mpr ⟨hmj.2.2, hnotT0 (finShift2 j) (Or.inr (Or.inr (by simp [finShift2, hltj])))⟩⟩
    have hK'_sep : ∀ j₁ ∈ K', ∀ j₂ ∈ K', j₁ ≠ j₂ → j₁.val + 2 < j₂.val ∨ j₂.val + 2 < j₁.val :=
      fun j₁ h1 j₂ h2 hne => hsep j₁ (Finset.mem_insert_of_mem h1) j₂ (Finset.mem_insert_of_mem h2) hne
    rw [Finset.prod_insert hj₀, ← ih A' hK'_lt hK'_mem hK'_sep]
    refine (Fintype.sum_equiv eFun _ (fun p =>
      (w (p.1 0) * w (p.1 1) * w (p.1 2) * g j₀.val (p.1 0) (p.1 1) (p.1 2)) *
      ((∏ k : {k : Fin N // k ∈ A'}, w (p.2 k)) *
        (∏ j ∈ K'.attach, g j.val.val
          (p.2 ⟨j.val, (hK'_mem j.val j.prop).1⟩)
          (p.2 ⟨finShift1 j.val, (hK'_mem j.val j.prop).2.1⟩)
          (p.2 ⟨finShift2 j.val, (hK'_mem j.val j.prop).2.2⟩)))) ?_).trans ?_
    · intro S
      have hprod_w : ∏ k : {k : Fin N // k ∈ A}, w (S k) =
          (w ((eFun S).1 0) * w ((eFun S).1 1) * w ((eFun S).1 2)) *
          (∏ k : {k : Fin N // k ∈ A'}, w ((eFun S).2 k)) := by
        rw [Fintype.prod_equiv eCoord _ (fun x => match x with
          | Sum.inl i => w ((eFun S).1 i)
          | Sum.inr k => w ((eFun S).2 k))]
        · rw [Fintype.prod_sum_type, Fin.prod_univ_three]
        · intro k
          simp only [eFun, Equiv.trans_apply, Equiv.sumArrowEquivProdArrow_apply_fst,
            Equiv.sumArrowEquivProdArrow_apply_snd, Equiv.arrowCongr_apply]
          cases hx : eCoord k with
          | inl i =>
            dsimp
            have hinv : eCoord.symm (Sum.inl i) = k := by rw [← hx, Equiv.symm_apply_apply]
            rw [hinv]
          | inr k' =>
            dsimp
            have hinv : eCoord.symm (Sum.inr k') = k := by rw [← hx, Equiv.symm_apply_apply]
            rw [hinv]
      have h0_eq : (eFun S).1 0 = S ⟨j₀, hmem0.1⟩ := by simp [eFun, eCoord]
      have h1_eq : (eFun S).1 1 = S ⟨finShift1 j₀, hmem0.2.1⟩ := by simp [eFun, eCoord]
      have h2_eq : (eFun S).1 2 = S ⟨finShift2 j₀, hmem0.2.2⟩ := by simp [eFun, eCoord]
      have hK'_eq : ∀ (x : Fin N) (hx : x ∈ A'), (eFun S).2 ⟨x, hx⟩ = S ⟨x, (Finset.mem_sdiff.mp hx).1⟩ := by
        intro x hx; simp [eFun, eCoord]
      -- Split `∏ j ∈ (insert j₀ K').attach` into `j₀` and `K'.attach`
      have hprod_ins :
          ∏ j ∈ (insert j₀ K').attach, g j.val.val
            (S ⟨j.val, (hmem j.val j.prop).1⟩)
            (S ⟨finShift1 j.val, (hmem j.val j.prop).2.1⟩)
            (S ⟨finShift2 j.val, (hmem j.val j.prop).2.2⟩) =
          g j₀.val (S ⟨j₀, hmem0.1⟩) (S ⟨finShift1 j₀, hmem0.2.1⟩) (S ⟨finShift2 j₀, hmem0.2.2⟩) *
          ∏ j ∈ K'.attach, g j.val.val
            ((eFun S).2 ⟨j.val, (hK'_mem j.val j.prop).1⟩)
            ((eFun S).2 ⟨finShift1 j.val, (hK'_mem j.val j.prop).2.1⟩)
            ((eFun S).2 ⟨finShift2 j.val, (hK'_mem j.val j.prop).2.2⟩) := by
        rw [Finset.attach_insert, Finset.prod_insert (by
          simp only [Finset.mem_image, Finset.mem_attach, true_and, not_exists]
          intro x hx
          have : x.val = j₀ := congrArg Subtype.val hx
          exact hj₀ (this ▸ x.prop))]
        congr 1
        rw [Finset.prod_image (by
          intro a _ b _ h
          exact Subtype.ext (congrArg (fun x : {x : Fin N // x ∈ insert j₀ K'} => x.val) h))]
        apply Finset.prod_congr rfl; intro j _
        rw [hK'_eq, hK'_eq, hK'_eq]
      rw [hprod_w, hprod_ins, h0_eq, h1_eq, h2_eq]
      ring
    · rw [Fintype.sum_prod_type]
      dsimp only
      rw [← Finset.sum_mul_sum]
      congr 1
      let e3 : (Fin 3 → α) ≃ α × α × α :=
        { toFun := fun f => (f 0, f 1, f 2)
          invFun := fun q i => match i with
            | ⟨0, _⟩ => q.1
            | ⟨1, _⟩ => q.2.1
            | ⟨2, _⟩ => q.2.2
          left_inv := fun f => by funext i; fin_cases i <;> rfl
          right_inv := fun q => by rcases q with ⟨_, _, _⟩; rfl }
      refine (Fintype.sum_equiv e3 _ (fun q => w q.1 * w q.2.1 * w q.2.2 * g j₀.val q.1 q.2.1 q.2.2)
        (fun _ => rfl)).trans ?_
      simp only [Fintype.sum_prod_type]

lemma prod_triples_expectation {α : Type*} [Fintype α] (N : ℕ) (w : α → ℝ)
    (hw1 : ∑ x : α, w x = 1) (g : ℕ → α → α → α → ℝ)
    (J : Finset (Fin N))
    (hJ_lt : ∀ j ∈ J, j.val + 2 < N)
    (hJ_sep : ∀ j₁ ∈ J, ∀ j₂ ∈ J, j₁ ≠ j₂ → j₁.val + 2 < j₂.val ∨ j₂.val + 2 < j₁.val) :
    ∑ S : Fin N → α, (∏ k : Fin N, w (S k)) *
      (∏ j ∈ J, g j.val (S j) (S (finShift1 j)) (S (finShift2 j))) =
    ∏ j ∈ J, (∑ x : α, ∑ y : α, ∑ z : α, w x * w y * w z * g j.val x y z) := by
  have h := prod_triples_expectation_sub N w hw1 g Finset.univ J hJ_lt
    (fun j _ => ⟨Finset.mem_univ _, Finset.mem_univ _, Finset.mem_univ _⟩) hJ_sep
  rw [← h]
  refine Fintype.sum_equiv
    (Equiv.arrowCongr (Equiv.subtypeUnivEquiv (fun _ => Finset.mem_univ _)).symm (Equiv.refl α))
    _ _ ?_
  intro S
  congr 1
  · exact Fintype.prod_equiv (Equiv.subtypeUnivEquiv (fun _ => Finset.mem_univ _)).symm _ _ (fun _ => rfl)
  · rw [← Finset.prod_attach J (fun j => g j.val (S j) (S (finShift1 j)) (S (finShift2 j)))]
    rfl

/-- Single bond forest exponential moment over `M₀` independent root intervals. -/
lemma single_bond_forest_moment (M₀ D : ℕ) {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1)
    (hlam : (2 ^ D : ℝ) * p ≤ 1 / 4) :
    let α := Fin M₀ → Fin (2 ^ D) → Bool
    let wSite : α → ℝ := fun f => ∏ a : Fin M₀, bernWeight p (f a)
    ∑ x : α, ∑ y : α, ∑ z : α,
      wSite x * wSite y * wSite z *
        Real.exp ((1 / 8 : ℝ) * (((forestSplits (buildForest y x z) +
          forestActive (buildForest y x z)) : ℕ) : ℝ))
    ≤ Real.exp ((M₀ : ℝ) * (2 ^ D : ℝ) * p) := by
  intro α wSite
  have hprod_roots :
      ∑ x : α, ∑ y : α, ∑ z : α,
        wSite x * wSite y * wSite z *
          Real.exp ((1 / 8 : ℝ) * (((forestSplits (buildForest y x z) +
            forestActive (buildForest y x z)) : ℕ) : ℝ)) =
      ∏ _a : Fin M₀,
        (∑ sL : Fin (2 ^ D) → Bool, ∑ sJ : Fin (2 ^ D) → Bool, ∑ sR : Fin (2 ^ D) → Bool,
          bernWeight p sL * bernWeight p sJ * bernWeight p sR *
            Real.exp ((1 / 8 : ℝ) * (((buildTree sJ sL sR).splits +
              (buildTree sJ sL sR).activeLeaves : ℕ) : ℝ))) := by
    have hterm : ∀ x y z : α,
        wSite x * wSite y * wSite z *
          Real.exp ((1 / 8 : ℝ) * (((forestSplits (buildForest y x z) +
            forestActive (buildForest y x z)) : ℕ) : ℝ)) =
        ∏ a : Fin M₀,
          (bernWeight p (x a) * bernWeight p (y a) * bernWeight p (z a) *
            Real.exp ((1 / 8 : ℝ) * (((buildTree (y a) (x a) (z a)).splits +
              (buildTree (y a) (x a) (z a)).activeLeaves : ℕ) : ℝ))) := by
      intro x y z
      simp only [wSite, forestSplits, forestActive, buildForest]
      rw [← Finset.sum_add_distrib, Nat.cast_sum, Finset.mul_sum, Real.exp_sum]
      simp_rw [← Finset.prod_mul_distrib]
    simp_rw [hterm]
    let eTri : (α × α × α) ≃
        (Fin M₀ → (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool)) :=
      { toFun := fun t a => (t.1 a, t.2.1 a, t.2.2 a)
        invFun := fun F => (fun a => (F a).1, fun a => (F a).2.1, fun a => (F a).2.2)
        left_inv := fun ⟨_, _, _⟩ => rfl
        right_inv := fun _ => rfl }
    have h1 :
        ∑ x : α, ∑ y : α, ∑ z : α,
          ∏ a : Fin M₀,
            (bernWeight p (x a) * bernWeight p (y a) * bernWeight p (z a) *
              Real.exp ((1 / 8 : ℝ) * (((buildTree (y a) (x a) (z a)).splits +
                (buildTree (y a) (x a) (z a)).activeLeaves : ℕ) : ℝ))) =
        ∑ t : α × α × α,
          ∏ a : Fin M₀,
            (bernWeight p (t.1 a) * bernWeight p (t.2.1 a) * bernWeight p (t.2.2 a) *
              Real.exp ((1 / 8 : ℝ) * (((buildTree (t.2.1 a) (t.1 a) (t.2.2 a)).splits +
                (buildTree (t.2.1 a) (t.1 a) (t.2.2 a)).activeLeaves : ℕ) : ℝ))) := by
      simp only [Fintype.sum_prod_type]
    have h2 :
        ∑ t : α × α × α,
          ∏ a : Fin M₀,
            (bernWeight p (t.1 a) * bernWeight p (t.2.1 a) * bernWeight p (t.2.2 a) *
              Real.exp ((1 / 8 : ℝ) * (((buildTree (t.2.1 a) (t.1 a) (t.2.2 a)).splits +
                (buildTree (t.2.1 a) (t.1 a) (t.2.2 a)).activeLeaves : ℕ) : ℝ))) =
        ∑ F : Fin M₀ → (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool),
          ∏ a : Fin M₀,
            (bernWeight p (F a).1 * bernWeight p (F a).2.1 * bernWeight p (F a).2.2 *
              Real.exp ((1 / 8 : ℝ) * (((buildTree (F a).2.1 (F a).1 (F a).2.2).splits +
                (buildTree (F a).2.1 (F a).1 (F a).2.2).activeLeaves : ℕ) : ℝ))) :=
      Fintype.sum_equiv eTri _ _ (fun _ => rfl)
    rw [h1, h2]
    rw [← Fintype.prod_sum (fun (_ : Fin M₀)
      (t : (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool) × (Fin (2 ^ D) → Bool)) =>
        bernWeight p t.1 * bernWeight p t.2.1 * bernWeight p t.2.2 *
          Real.exp ((1 / 8 : ℝ) * (((buildTree t.2.1 t.1 t.2.2).splits +
            (buildTree t.2.1 t.1 t.2.2).activeLeaves : ℕ) : ℝ)))]
    apply Finset.prod_congr rfl; intro a _
    simp only [Fintype.sum_prod_type]
  rw [hprod_roots]
  calc _ ≤ ∏ _a : Fin M₀, Real.exp ((2 ^ D : ℝ) * p) := by
        apply prod_le_prod_real
        · intro a _
          apply Finset.sum_nonneg; intro sL _; apply Finset.sum_nonneg; intro sJ _
          apply Finset.sum_nonneg; intro sR _
          exact mul_nonneg (mul_nonneg (mul_nonneg (bernWeight_nonneg hp0 hp1 _)
            (bernWeight_nonneg hp0 hp1 _)) (bernWeight_nonneg hp0 hp1 _)) (Real.exp_pos _).le
        · intro a _
          have hs := single_bond_root_moment D hp0 hp1 hlam
          rw [Finset.sum_comm]
          refine le_trans (le_of_eq ?_) hs
          apply Finset.sum_congr rfl; intro sJ _
          apply Finset.sum_congr rfl; intro sL _
          apply Finset.sum_congr rfl; intro sR _
          ring
    _ = Real.exp ((M₀ : ℝ) * (2 ^ D : ℝ) * p) := by
        rw [Finset.prod_const, Finset.card_univ, Fintype.card_fin, ← Real.exp_nat_mul]
        congr 1; ring

/-- Main combinatorial exponential moment bound across `L` bonds and `M₀` root intervals. -/
def siteWeight {M₀ D : ℕ} (p : ℝ) (f : Fin M₀ → Fin (2 ^ D) → Bool) : ℝ :=
  ∏ a : Fin M₀, bernWeight p (f a)

def bondScore {M₀ D : ℕ} (fL fJ fR : Fin M₀ → Fin (2 ^ D) → Bool) : ℕ :=
  forestSplits (buildForest fJ fL fR) + forestActive (buildForest fJ fL fR)

/-- Abstract 3-dependent triple exponential moment bound via 3-way Hölder. -/
lemma normalized_exp_moment_abstract {α : Type*} [Fintype α] (L : ℕ)
    (wSite : α → ℝ) (hwSite_nn : ∀ f : α, 0 ≤ wSite f) (hwSite_sum : ∑ f : α, wSite f = 1)
    (score : α → α → α → ℕ) (B : ℝ)
    (hsingle : ∑ x : α, ∑ y : α, ∑ z : α,
      wSite x * wSite y * wSite z * Real.exp ((1 / 8 : ℝ) * (score x y z : ℝ)) ≤ Real.exp B) :
    ∑ S : Fin (L + 2) → α,
      (∏ k : Fin (L + 2), wSite (S k)) *
        Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
          ((score (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℕ) : ℝ))
    ≤ Real.exp ((1 / 3 : ℝ) * (L : ℝ) * B) := by
  let J (r : ℕ) : Finset (Fin (L + 2)) :=
    Finset.univ.filter (fun j : Fin (L + 2) => j.val < L ∧ j.val % 3 = r)
  let fr (r : ℕ) (S : Fin (L + 2) → α) : ℝ :=
    ∏ j ∈ J r, Real.exp ((1 / 24 : ℝ) * (score (S j) (S (finShift1 j)) (S (finShift2 j)) : ℝ))
  have hexp_split : ∀ S : Fin (L + 2) → α,
      Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
        ((score (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℕ) : ℝ)) =
      fr 0 S * fr 1 S * fr 2 S := by
    intro S
    rw [Finset.mul_sum, Real.exp_sum]
    have hL_eq :
        (∏ j : Fin L, Real.exp ((1 / 24 : ℝ) *
          (score (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℝ))) =
        ∏ j ∈ Finset.univ.filter (fun j : Fin (L + 2) => j.val < L),
          Real.exp ((1 / 24 : ℝ) * (score (S j) (S (finShift1 j)) (S (finShift2 j)) : ℝ)) := by
      refine Finset.prod_nbij (fun j : Fin L => j.castSucc.castSucc) ?_ ?_ ?_ ?_
      · intro j _; simp
      · intro j₁ _ j₂ _ heq
        exact Fin.ext (congrArg (fun x : Fin (L + 2) => x.val) heq)
      · intro k hk
        simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hk
        exact ⟨⟨k.val, hk⟩, Finset.mem_univ _, by ext; rfl⟩
      · intro j _
        have h1 : j.val + 1 < L + 2 := by omega
        have h2 : j.val + 2 < L + 2 := by omega
        have hidx1 : finShift1 j.castSucc.castSucc = j.succ.castSucc := by
          ext; simp [finShift1, h1]
        have hidx2 : finShift2 j.castSucc.castSucc = j.succ.succ := by
          ext; simp [finShift2, h2]
        rw [hidx1, hidx2]
    rw [hL_eq]
    have hdisj01 : Disjoint (J 0) (J 1) := by
      rw [Finset.disjoint_left]; intro x hx0 hx1
      simp only [J, Finset.mem_filter] at hx0 hx1; omega
    have hdisj012 : Disjoint (J 0 ∪ J 1) (J 2) := by
      rw [Finset.disjoint_left]; intro x hx01 hx2
      simp only [J, Finset.mem_union, Finset.mem_filter] at hx01 hx2; omega
    have hunion : J 0 ∪ J 1 ∪ J 2 = Finset.univ.filter (fun j : Fin (L + 2) => j.val < L) := by
      ext j
      simp only [J, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
      omega
    rw [← hunion, Finset.prod_union hdisj012, Finset.prod_union hdisj01]
  have hcube : ∀ r : ℕ,
      ∑ S : Fin (L + 2) → α, (∏ k : Fin (L + 2), wSite (S k)) * (fr r S) ^ 3 ≤
      Real.exp (((J r).card : ℝ) * B) := by
    intro r
    have hfr3 : ∀ S : Fin (L + 2) → α,
        (fr r S) ^ 3 = ∏ j ∈ J r,
          Real.exp ((1 / 8 : ℝ) * (score (S j) (S (finShift1 j)) (S (finShift2 j)) : ℝ)) := by
      intro S
      simp only [fr, ← Finset.prod_pow]
      apply Finset.prod_congr rfl; intro j _
      rw [← Real.exp_nat_mul]
      congr 1; ring
    simp_rw [hfr3]
    have hlt : ∀ j ∈ J r, j.val + 2 < L + 2 := by
      intro j hj; simp only [J, Finset.mem_filter] at hj; omega
    have hsep : ∀ j₁ ∈ J r, ∀ j₂ ∈ J r, j₁ ≠ j₂ → j₁.val + 2 < j₂.val ∨ j₂.val + 2 < j₁.val := by
      intro j₁ h1 j₂ h2 hne
      simp only [J, Finset.mem_filter] at h1 h2
      have hne' : j₁.val ≠ j₂.val := fun hv => hne (Fin.ext hv)
      omega
    rw [prod_triples_expectation (L + 2) wSite hwSite_sum
      (fun _ x y z => Real.exp ((1 / 8 : ℝ) * (score x y z : ℝ))) (J r) hlt hsep]
    calc _ ≤ ∏ _j ∈ J r, Real.exp B := by
          apply prod_le_prod_real
          · intro j _
            apply Finset.sum_nonneg; intro x _; apply Finset.sum_nonneg; intro y _
            apply Finset.sum_nonneg; intro z _
            exact mul_nonneg (mul_nonneg (mul_nonneg (hwSite_nn x) (hwSite_nn y)) (hwSite_nn z))
              (Real.exp_pos _).le
          · intro j _; exact hsingle
      _ = Real.exp (((J r).card : ℝ) * B) := by
          rw [Finset.prod_const, ← Real.exp_nat_mul]
  have hW_nn : ∀ S : Fin (L + 2) → α, 0 ≤ ∏ k : Fin (L + 2), wSite (S k) :=
    fun S => Finset.prod_nonneg (fun k _ => hwSite_nn (S k))
  have hW_sum : ∑ S : Fin (L + 2) → α, ∏ k : Fin (L + 2), wSite (S k) = 1 := by
    rw [← Fintype.prod_sum (fun (_ : Fin (L + 2)) (x : α) => wSite x)]
    simp [hwSite_sum]
  have hfr_pos : ∀ r S, 0 < fr r S := fun r S => Finset.prod_pos (fun j _ => Real.exp_pos _)
  have hS_pos : ∀ r, 0 < ∑ S : Fin (L + 2) → α,
      (∏ k : Fin (L + 2), wSite (S k)) * (fr r S) ^ 3 := by
    intro r
    have hge : (1 : ℝ) ≤ ∑ S : Fin (L + 2) → α,
        (∏ k : Fin (L + 2), wSite (S k)) * (fr r S) ^ 3 := by
      rw [← hW_sum]
      apply Finset.sum_le_sum; intro S _
      have hfr1 : 1 ≤ fr r S :=
        one_le_prod_real (J r) _ (fun j _ => Real.one_le_exp (by positivity))
      have h1 : 1 ≤ (fr r S) ^ 3 := by nlinarith [sq_nonneg (fr r S)]
      exact le_mul_of_one_le_right (hW_nn S) h1
    linarith
  have hholder := weighted_holder3 (fun S => ∏ k : Fin (L + 2), wSite (S k))
    (fr 0) (fr 1) (fr 2) hW_nn (hfr_pos 0) (hfr_pos 1) (hfr_pos 2)
    (hS_pos 0) (hS_pos 1) (hS_pos 2)
  have hcard_sum : (J 0).card + (J 1).card + (J 2).card = L := by
    have hdisj01 : Disjoint (J 0) (J 1) := by
      rw [Finset.disjoint_left]; intro x hx0 hx1
      simp only [J, Finset.mem_filter] at hx0 hx1; omega
    have hdisj012 : Disjoint (J 0 ∪ J 1) (J 2) := by
      rw [Finset.disjoint_left]; intro x hx01 hx2
      simp only [J, Finset.mem_union, Finset.mem_filter] at hx01 hx2; omega
    have hunion : J 0 ∪ J 1 ∪ J 2 = Finset.univ.filter (fun j : Fin (L + 2) => j.val < L) := by
      ext j
      simp only [J, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
      omega
    rw [← Finset.card_union_of_disjoint hdisj01, ← Finset.card_union_of_disjoint hdisj012, hunion]
    have hbij : (Finset.univ.filter (fun j : Fin (L + 2) => j.val < L)).card =
        (Finset.univ : Finset (Fin L)).card := by
      symm
      refine Finset.card_nbij (fun j : Fin L => j.castSucc.castSucc) ?_ ?_ ?_
      · intro j _; simp
      · intro j₁ _ j₂ _ heq; exact Fin.ext (congrArg (fun x : Fin (L + 2) => x.val) heq)
      · intro k hk
        simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hk
        exact ⟨⟨k.val, hk⟩, Finset.mem_univ _, by ext; rfl⟩
    rw [hbij, Finset.card_univ, Fintype.card_fin]
  simp_rw [hexp_split]
  refine hholder.trans ?_
  have hr_le : ∀ r, (∑ S : Fin (L + 2) → α,
      (∏ k : Fin (L + 2), wSite (S k)) * (fr r S) ^ 3) ^ (1 / 3 : ℝ) ≤
      Real.exp ((1 / 3 : ℝ) * ((J r).card : ℝ) * B) := by
    intro r
    calc _ ≤ (Real.exp (((J r).card : ℝ) * B)) ^ (1 / 3 : ℝ) :=
          Real.rpow_le_rpow (hS_pos r).le (hcube r) (by norm_num)
      _ = Real.exp ((1 / 3 : ℝ) * ((J r).card : ℝ) * B) := by
          rw [← Real.exp_mul]; congr 1; ring
  calc _ ≤ Real.exp ((1 / 3 : ℝ) * ((J 0).card : ℝ) * B) *
           Real.exp ((1 / 3 : ℝ) * ((J 1).card : ℝ) * B) *
           Real.exp ((1 / 3 : ℝ) * ((J 2).card : ℝ) * B) := by
        apply mul_le_mul
        · exact mul_le_mul (hr_le 0) (hr_le 1) (Real.rpow_nonneg (hS_pos 1).le _) (Real.exp_pos _).le
        · exact hr_le 2
        · exact Real.rpow_nonneg (hS_pos 2).le _
        · exact mul_nonneg (Real.exp_pos _).le (Real.exp_pos _).le
    _ = Real.exp ((1 / 3 : ℝ) * (L : ℝ) * B) := by
        rw [← Real.exp_add, ← Real.exp_add]
        congr 1
        have hc : ((J 0).card : ℝ) + ((J 1).card : ℝ) + ((J 2).card : ℝ) = (L : ℝ) := by
          exact_mod_cast hcard_sum
        linear_combination ((1 / 3 : ℝ) * B) * hc

theorem exponential_moment_bound (L M₀ D : ℕ) (hL : 1 ≤ L) (w : ℝ)
    (hw0 : 0 ≤ w) (hw : (2 ^ D : ℝ) * w ≤ 1 / 4) :
    ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
      (∏ j : Fin (L + 2), ∏ a : Fin M₀, ∏ i : Fin (2 ^ D),
        if S j a i then w else (1 : ℝ)) *
        Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
          ((forestSplits (buildForest (S j.succ.castSucc) (S j.castSucc.castSucc) (S j.succ.succ)) +
            forestActive (buildForest (S j.succ.castSucc) (S j.castSucc.castSucc) (S j.succ.succ)) : ℕ) : ℝ))
    ≤ Real.exp (4 * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by
  let p : ℝ := w / (1 + w)
  have h1w : 0 < 1 + w := by linarith
  have hp0 : 0 ≤ p := div_nonneg hw0 h1w.le
  have hp_le_w : p ≤ w := by rw [div_le_iff₀ h1w]; nlinarith
  have hp1 : p ≤ 1 := by rw [div_le_one h1w]; linarith
  have hlam_p : (2 ^ D : ℝ) * p ≤ 1 / 4 := by
    have : (2 ^ D : ℝ) * p ≤ (2 ^ D : ℝ) * w :=
      mul_le_mul_of_nonneg_left hp_le_w (by positivity)
    linarith
  have hwSite_nn : ∀ f : Fin M₀ → Fin (2 ^ D) → Bool, 0 ≤ siteWeight p f := fun f =>
    Finset.prod_nonneg (fun a _ => bernWeight_nonneg hp0 hp1 (f a))
  have hwSite_sum : ∑ f : Fin M₀ → Fin (2 ^ D) → Bool, siteWeight p f = 1 := by
    unfold siteWeight
    rw [← Fintype.prod_sum (fun (_ : Fin M₀) (s : Fin (2 ^ D) → Bool) => bernWeight p s)]
    simp [sum_bernWeight]
  have hweight_norm : ∀ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
      (∏ j : Fin (L + 2), ∏ a : Fin M₀, ∏ i : Fin (2 ^ D), if S j a i then w else (1 : ℝ)) =
      (1 + w) ^ ((L + 2) * M₀ * 2 ^ D) * (∏ j : Fin (L + 2), siteWeight p (S j)) := by
    intro S
    have hinner : ∀ (j : Fin (L + 2)) (a : Fin M₀),
        (∏ i : Fin (2 ^ D), if S j a i then w else (1 : ℝ)) =
        (1 + w) ^ (2 ^ D) * bernWeight p (S j a) := by
      intro j a
      unfold bernWeight
      have : (1 + w) ^ (2 ^ D) = ∏ _i : Fin (2 ^ D), (1 + w) := by simp
      rw [this, ← Finset.prod_mul_distrib]
      apply Finset.prod_congr rfl; intro i _
      cases S j a i
      · simp only [Bool.false_eq_true, ↓reduceIte, p]
        field_simp [h1w.ne']; ring
      · simp only [↓reduceIte, p]
        field_simp [h1w.ne']
    simp_rw [hinner, Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ,
      Fintype.card_fin]
    rw [← pow_mul, ← pow_mul]
    congr 1
    · ring
  simp_rw [hweight_norm, mul_assoc]
  rw [← Finset.mul_sum]
  have hpref : (1 + w) ^ ((L + 2) * M₀ * 2 ^ D) ≤
      Real.exp (((L + 2 : ℕ) : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by
    calc (1 + w) ^ ((L + 2) * M₀ * 2 ^ D)
        ≤ (Real.exp w) ^ ((L + 2) * M₀ * 2 ^ D) :=
          pow_le_pow_left₀ h1w.le (by linarith [Real.add_one_le_exp w]) _
      _ = Real.exp ((((L + 2) * M₀ * 2 ^ D : ℕ) : ℝ) * w) := by rw [← Real.exp_nat_mul]
      _ = Real.exp (((L + 2 : ℕ) : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by push_cast; rfl
  have hexp_exp :
      ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
        (∏ j : Fin (L + 2), siteWeight p (S j)) *
          Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
            ((bondScore (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℕ) : ℝ))
      ≤ Real.exp ((1 / 3 : ℝ) * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by
    have hnorm := normalized_exp_moment_abstract L (siteWeight p) hwSite_nn hwSite_sum
      bondScore ((M₀ : ℝ) * (2 ^ D : ℝ) * p) (single_bond_forest_moment M₀ D hp0 hp1 hlam_p)
    refine hnorm.trans ?_
    apply Real.exp_le_exp.mpr
    have heq : (1 / 3 : ℝ) * (L : ℝ) * ((M₀ : ℝ) * (2 ^ D : ℝ) * p) =
        ((1 / 3 : ℝ) * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ)) * p := by ring
    rw [heq]
    exact mul_le_mul_of_nonneg_left hp_le_w (by positivity)
  have hsum_nn : 0 ≤ ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
      (∏ j : Fin (L + 2), siteWeight p (S j)) *
        Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
          ((bondScore (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℕ) : ℝ)) := by
    apply Finset.sum_nonneg; intro S _
    exact mul_nonneg (Finset.prod_nonneg (fun k _ => hwSite_nn (S k))) (Real.exp_pos _).le
  have hbound :
      (1 + w) ^ ((L + 2) * M₀ * 2 ^ D) *
        ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
          (∏ j : Fin (L + 2), siteWeight p (S j)) *
            Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
              ((bondScore (S j.castSucc.castSucc) (S j.succ.castSucc) (S j.succ.succ) : ℕ) : ℝ))
      ≤ Real.exp (4 * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by
    calc _ ≤ Real.exp (((L + 2 : ℕ) : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) *
            Real.exp ((1 / 3 : ℝ) * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) :=
          mul_le_mul hpref hexp_exp hsum_nn (Real.exp_pos _).le
      _ = Real.exp ((((L + 2 : ℕ) : ℝ) + (1 / 3 : ℝ) * (L : ℝ)) * ((M₀ : ℝ) * (2 ^ D : ℝ) * w)) := by
          rw [← Real.exp_add]; congr 1; ring
      _ ≤ Real.exp (4 * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w) := by
          apply Real.exp_le_exp.mpr
          have hL_real : (1 : ℝ) ≤ (L : ℝ) := by exact_mod_cast hL
          have hfac : (((L + 2 : ℕ) : ℝ) + (1 / 3 : ℝ) * (L : ℝ)) ≤ 4 * (L : ℝ) := by
            push_cast; linarith
          have hnn : 0 ≤ (M₀ : ℝ) * (2 ^ D : ℝ) * w := by positivity
          have hmul := mul_le_mul_of_nonneg_right hfac hnn
          linarith
  simpa only [bondScore, mul_assoc] using hbound

/-! ============================================================================
    Section 2: Eckart-Young tail bound and Schmidt-rank to Rényi entropy bound
    ============================================================================ -/

/-! ### Elementary inner product and spectral helpers -/

lemma orthonormal_proj_norm_sq {ι : Type*} [Fintype ι] {r : ℕ}
    (q : Fin r → EuclideanSpace ℂ ι) (hq : Orthonormal ℂ q) (x : EuclideanSpace ℂ ι) :
    ‖x - ∑ k : Fin r, (inner ℂ (q k) x) • q k‖ ^ 2 =
      ‖x‖ ^ 2 - ∑ k : Fin r, ‖inner ℂ (q k) x‖ ^ 2 := by
  set p := ∑ k : Fin r, (inner ℂ (q k) x) • q k
  have horth_k : ∀ k : Fin r, inner ℂ (q k) (x - p) = 0 := by
    intro k
    rw [inner_sub_right, inner_sum]
    have hsum : ∑ j : Fin r, inner ℂ (q k) ((inner ℂ (q j) x) • q j) = inner ℂ (q k) x := by
      rw [Finset.sum_eq_single k]
      · rw [inner_smul_right, inner_self_eq_norm_sq_to_K, hq.1 k]; simp
      · intro j _ hjk
        rw [inner_smul_right, hq.2 (Ne.symm hjk)]; simp
      · intro hk; exact absurd (Finset.mem_univ k) hk
    rw [hsum, sub_self]
  have horth : inner ℂ p (x - p) = 0 := by
    simp only [p, sum_inner, inner_smul_left, horth_k, mul_zero, Finset.sum_const_zero]
  have hpyth : ‖x‖ ^ 2 = ‖p‖ ^ 2 + ‖x - p‖ ^ 2 := by
    have hsplit : x = p + (x - p) := by abel
    conv_lhs => rw [hsplit]
    rw [norm_add_sq (𝕜 := ℂ), horth]
    simp
  have hp_norm : ‖p‖ ^ 2 = ∑ k : Fin r, ‖inner ℂ (q k) x‖ ^ 2 := by
    have hinner_p : inner ℂ p p = ((∑ k : Fin r, ‖inner ℂ (q k) x‖ ^ 2 : ℝ) : ℂ) := by
      simp only [p, sum_inner, inner_sum, inner_smul_left, inner_smul_right]
      push_cast
      apply Finset.sum_congr rfl; intro k _
      rw [Finset.sum_eq_single k]
      · rw [inner_self_eq_norm_sq_to_K, hq.1 k]
        simp only [map_one, one_pow, mul_one]
        rw [mul_comm, RCLike.conj_mul]
        norm_cast
      · intro j _ hjk
        rw [hq.2 hjk]; simp
      · intro hk; exact absurd (Finset.mem_univ k) hk
    have hsq : (‖p‖ ^ 2 : ℂ) = inner ℂ p p := by
      rw [inner_self_eq_norm_sq_to_K]; norm_cast
    exact_mod_cast (hsq.trans hinner_p)
  linarith

lemma orthonormal_bessel {ι : Type*} [Fintype ι] {r : ℕ}
    (q : Fin r → EuclideanSpace ℂ ι) (hq : Orthonormal ℂ q) (x : EuclideanSpace ℂ ι) :
    ∑ k : Fin r, ‖inner ℂ (q k) x‖ ^ 2 ≤ ‖x‖ ^ 2 := by
  have h := orthonormal_proj_norm_sq q hq x
  have hnn : 0 ≤ ‖x - ∑ k : Fin r, (inner ℂ (q k) x) • q k‖ ^ 2 := sq_nonneg _
  linarith

lemma orthonormal_dist_ge_proj {ι : Type*} [Fintype ι] {r : ℕ}
    (q : Fin r → EuclideanSpace ℂ ι) (hq : Orthonormal ℂ q)
    (x : EuclideanSpace ℂ ι) (c : Fin r → ℂ) :
    ‖x‖ ^ 2 - ∑ k : Fin r, ‖inner ℂ (q k) x‖ ^ 2 ≤
      ‖x - ∑ k : Fin r, c k • q k‖ ^ 2 := by
  set p := ∑ k : Fin r, (inner ℂ (q k) x) • q k
  set a := ∑ k : Fin r, c k • q k
  have horth_k : ∀ k : Fin r, inner ℂ (q k) (x - p) = 0 := by
    intro k
    rw [inner_sub_right, inner_sum]
    have hsum : ∑ j : Fin r, inner ℂ (q k) ((inner ℂ (q j) x) • q j) = inner ℂ (q k) x := by
      rw [Finset.sum_eq_single k]
      · rw [inner_smul_right, inner_self_eq_norm_sq_to_K, hq.1 k]; simp
      · intro j _ hjk
        rw [inner_smul_right, hq.2 (Ne.symm hjk)]; simp
      · intro hk; exact absurd (Finset.mem_univ k) hk
    rw [hsum, sub_self]
  have horth : inner ℂ (p - a) (x - p) = 0 := by
    have hpa : p - a = ∑ k : Fin r, (inner ℂ (q k) x - c k) • q k := by
      simp only [p, a, ← Finset.sum_sub_distrib, ← sub_smul]
    rw [hpa, sum_inner]
    simp [inner_smul_left, horth_k]
  have hsplit : x - a = (p - a) + (x - p) := by abel
  rw [← orthonormal_proj_norm_sq q hq x, hsplit, norm_add_sq (𝕜 := ℂ), horth]
  simp only [map_zero, mul_zero, add_zero]
  nlinarith [sq_nonneg ‖p - a‖]

/-- Bathtub / rearrangement inequality for decreasing nonnegative sequences. -/
lemma bathtub_tail_le {N : ℕ} (q w : Fin N → ℝ) (hq_anti : Antitone q)
    (hq_nn : ∀ i, 0 ≤ q i) (hw0 : ∀ i, 0 ≤ w i) (hw1 : ∀ i, w i ≤ 1)
    (R : ℕ) (hw_sum : ∑ i : Fin N, w i ≤ (R : ℝ)) :
    ∑ i ∈ Finset.univ.filter (fun i : Fin N => R ≤ i.val), q i ≤
      (∑ i : Fin N, q i) - ∑ i : Fin N, q i * w i := by
  by_cases hRN : R < N
  · set c : ℝ := q ⟨R, hRN⟩
    have hc0 : 0 ≤ c := hq_nn ⟨R, hRN⟩
    set S_lt := Finset.univ.filter (fun i : Fin N => i.val < R)
    set S_ge := Finset.univ.filter (fun i : Fin N => R ≤ i.val)
    have hdisj : Disjoint S_lt S_ge := by
      rw [Finset.disjoint_left]; intro i h1 h2
      simp only [S_lt, S_ge, Finset.mem_filter] at h1 h2; omega
    have hunion : S_lt ∪ S_ge = Finset.univ := by
      ext i; simp only [S_lt, S_ge, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and,
        iff_true]
      omega
    have hcard_lt : (S_lt.card : ℝ) = (R : ℝ) := by
      have hcard : S_lt.card = R := by
        have hbij : S_lt.card = (Finset.univ : Finset (Fin R)).card := by
          symm
          refine Finset.card_nbij (fun i : Fin R => ⟨i.val, lt_trans i.isLt hRN⟩) ?_ ?_ ?_
          · intro i _; simp [S_lt]
          · intro i₁ _ i₂ _ h; exact Fin.ext (congrArg (fun x : Fin N => x.val) h)
          · intro k hk
            simp only [S_lt, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hk
            exact ⟨⟨k.val, hk⟩, Finset.mem_univ _, by ext; rfl⟩
        rw [hbij, Finset.card_univ, Fintype.card_fin]
      exact_mod_cast hcard
    have hsplit_q : ∑ i : Fin N, q i = (∑ i ∈ S_lt, q i) + ∑ i ∈ S_ge, q i := by
      rw [← Finset.sum_union hdisj, hunion]
    have hsplit_qw : ∑ i : Fin N, q i * w i = (∑ i ∈ S_lt, q i * w i) + ∑ i ∈ S_ge, q i * w i := by
      rw [← Finset.sum_union hdisj, hunion]
    have hsplit_w : ∑ i : Fin N, w i = (∑ i ∈ S_lt, w i) + ∑ i ∈ S_ge, w i := by
      rw [← Finset.sum_union hdisj, hunion]
    have h1 : 0 ≤ ∑ i ∈ S_lt, (q i - c) * (1 - w i) := by
      apply Finset.sum_nonneg; intro i hi
      simp only [S_lt, Finset.mem_filter] at hi
      have hqi : c ≤ q i := hq_anti (Fin.mk_le_mk.mpr (le_of_lt hi.2))
      exact mul_nonneg (by linarith) (by linarith [hw1 i])
    have h2 : 0 ≤ ∑ i ∈ S_ge, (c - q i) * w i := by
      apply Finset.sum_nonneg; intro i hi
      simp only [S_ge, Finset.mem_filter] at hi
      have hqi : q i ≤ c := hq_anti (Fin.mk_le_mk.mpr hi.2)
      exact mul_nonneg (by linarith) (hw0 i)
    have hident :
        (∑ i ∈ S_lt, q i) - ∑ i : Fin N, q i * w i =
          (∑ i ∈ S_lt, (q i - c) * (1 - w i)) + (∑ i ∈ S_ge, (c - q i) * w i) +
          c * ((R : ℝ) - ∑ i : Fin N, w i) := by
      rw [hsplit_qw, hsplit_w, ← hcard_lt]
      have hlt_exp : ∑ i ∈ S_lt, (q i - c) * (1 - w i) =
          (∑ i ∈ S_lt, q i) - (∑ i ∈ S_lt, q i * w i) - c * (S_lt.card : ℝ) +
          c * (∑ i ∈ S_lt, w i) := by
        have hstep : ∀ i : Fin N, (q i - c) * (1 - w i) = q i - q i * w i - c + c * w i := by
          intro i; ring
        simp_rw [hstep, Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_const,
          nsmul_eq_mul, ← Finset.mul_sum]
        ring
      have hge_exp : ∑ i ∈ S_ge, (c - q i) * w i =
          c * (∑ i ∈ S_ge, w i) - ∑ i ∈ S_ge, q i * w i := by
        have hstep : ∀ i : Fin N, (c - q i) * w i = c * w i - q i * w i := by intro i; ring
        simp_rw [hstep, Finset.sum_sub_distrib, ← Finset.mul_sum]
      rw [hlt_exp, hge_exp]
      ring
    have h3 : 0 ≤ c * ((R : ℝ) - ∑ i : Fin N, w i) := mul_nonneg hc0 (by linarith)
    linarith
  · have hempty : Finset.univ.filter (fun i : Fin N => R ≤ i.val) = ∅ := by
      ext i; simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false]
      omega
    rw [hempty, Finset.sum_empty]
    have hle : ∑ i : Fin N, q i * w i ≤ ∑ i : Fin N, q i := by
      apply Finset.sum_le_sum; intro i _
      nlinarith [hq_nn i, hw1 i]
    linarith

lemma quad_col_inner_eq_eig {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]
    (M : Matrix ι κ ℂ) (q : EuclideanSpace ℂ ι) :
    let hH := Matrix.isHermitian_mul_conjTranspose_self M
    ∑ y : κ, ‖inner ℂ q (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 =
      ∑ j : ι, hH.eigenvalues j * ‖inner ℂ (hH.eigenvectorBasis j) q‖ ^ 2 := by
  intro hH
  let eb : OrthonormalBasis ι ℂ (EuclideanSpace ℂ ι) := hH.eigenvectorBasis
  have hlhsC : ((∑ y : κ, ‖inner ℂ q (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 : ℝ) : ℂ) =
      inner ℂ q (WithLp.toLp 2 ((M * Mᴴ) *ᵥ q.ofLp)) := by
    push_cast
    have hinner_my : ∀ y : κ,
        inner ℂ q (WithLp.toLp 2 (fun x => M x y)) = ∑ x : ι, star (q.ofLp x) * M x y := by
      intro y
      simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, mul_comm]
    have hterm : ∀ y : κ,
        (‖inner ℂ q (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 : ℂ) =
        (∑ x : ι, star (q.ofLp x) * M x y) * (∑ x' : ι, star (M x' y) * q.ofLp x') := by
      intro y
      rw [← Complex.mul_conj', hinner_my y, map_sum]
      congr 1
      apply Finset.sum_congr rfl; intro x' _
      rw [map_mul, starRingEnd_apply, starRingEnd_apply, star_star, mul_comm]
    simp_rw [hterm]
    rw [EuclideanSpace.inner_eq_star_dotProduct]
    simp only [dotProduct, Matrix.mulVec, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Finset.sum_mul, Finset.mul_sum]
    calc ∑ y : κ, ∑ x' : ι, ∑ x : ι,
            star (q.ofLp x) * M x y * (star (M x' y) * q.ofLp x')
        = ∑ x' : ι, ∑ y : κ, ∑ x : ι,
            star (q.ofLp x) * M x y * (star (M x' y) * q.ofLp x') := Finset.sum_comm
      _ = ∑ x' : ι, ∑ x : ι, ∑ y : κ,
            star (q.ofLp x) * M x y * (star (M x' y) * q.ofLp x') := by
          apply Finset.sum_congr rfl; intro x' _; exact Finset.sum_comm
      _ = ∑ x : ι, ∑ x' : ι, ∑ y : κ,
            star (q.ofLp x) * M x y * (star (M x' y) * q.ofLp x') := Finset.sum_comm
      _ = ∑ x : ι, ∑ x' : ι, ∑ y : κ,
            M x y * star (M x' y) * q.ofLp x' * star (q.ofLp x) := by
          apply Finset.sum_congr rfl; intro x _
          apply Finset.sum_congr rfl; intro x' _
          apply Finset.sum_congr rfl; intro y _
          ring
  have hrhsC : inner ℂ q (WithLp.toLp 2 ((M * Mᴴ) *ᵥ q.ofLp)) =
      ((∑ j : ι, hH.eigenvalues j * ‖inner ℂ (eb j) q‖ ^ 2 : ℝ) : ℂ) := by
    have hexp : q = ∑ j : ι, (inner ℂ (eb j) q) • eb j := (eb.sum_repr' q).symm
    have hmul : WithLp.toLp 2 ((M * Mᴴ) *ᵥ q.ofLp) =
        ∑ j : ι, ((hH.eigenvalues j : ℂ) * inner ℂ (eb j) q) • eb j := by
      have hlin : (M * Mᴴ) *ᵥ q.ofLp =
          ∑ j : ι, ((hH.eigenvalues j : ℂ) * inner ℂ (eb j) q) • (eb j).ofLp := by
        conv_lhs => rw [hexp]
        simp only [WithLp.ofLp_sum, WithLp.ofLp_smul, Matrix.mulVec_sum, Matrix.mulVec_smul]
        apply Finset.sum_congr rfl; intro j _
        have hev : (M * Mᴴ) *ᵥ (eb j).ofLp = (hH.eigenvalues j) • (eb j).ofLp :=
          hH.mulVec_eigenvectorBasis j
        rw [hev]
        ext x
        simp only [Pi.smul_apply, smul_eq_mul, Complex.real_smul]
        ring
      ext x
      simp [hlin]
    rw [hmul, inner_sum]
    push_cast
    apply Finset.sum_congr rfl; intro j _
    rw [inner_smul_right, mul_assoc]
    have hconj : inner ℂ (eb j) q * inner ℂ q (eb j) =
        (‖inner ℂ (eb j) q‖ ^ 2 : ℂ) := by
      rw [← inner_conj_symm q (eb j), Complex.mul_conj']
    rw [hconj]
  exact_mod_cast (hlhsC.trans hrhsC)

/-- Eckart-Young Frobenius tail bound for `M * Mᴴ`. -/
lemma eckart_young_tail {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]
    (M : Matrix ι κ ℂ) (R : ℕ) (u : Fin R → ι → ℂ) (v : Fin R → κ → ℂ) :
    let hH := Matrix.isHermitian_mul_conjTranspose_self M
    let q := hH.eigenvalues₀
    ∑ i ∈ Finset.univ.filter (fun i : Fin (Fintype.card ι) => R ≤ i.val), q i ≤
      ∑ x : ι, ∑ y : κ, ‖M x y - ∑ k : Fin R, u k x * v k y‖ ^ 2 := by
  intro hH q
  -- Subspace W spanned by `{u k}` in `EuclideanSpace ℂ ι`
  let W : Submodule ℂ (EuclideanSpace ℂ ι) :=
    Submodule.span ℂ (Set.range (fun k : Fin R => WithLp.toLp 2 (u k)))
  set r := Module.finrank ℂ W
  have hr_le : r ≤ R := by
    let s : Finset (EuclideanSpace ℂ ι) := Finset.univ.image (fun k : Fin R => WithLp.toLp 2 (u k))
    have hspan : W = Submodule.span ℂ (s : Set (EuclideanSpace ℂ ι)) := by
      simp [W, s, Set.range]
    have h1 : Module.finrank ℂ W ≤ s.card := by
      rw [hspan]
      simpa using finrank_span_le_card (s : Set (EuclideanSpace ℂ ι))
    exact h1.trans (Finset.card_image_le.trans (by simp))
  let bW : OrthonormalBasis (Fin r) ℂ W := stdOrthonormalBasis ℂ W
  let qv : Fin r → EuclideanSpace ℂ ι := fun k => (bW k : EuclideanSpace ℂ ι)
  have hqv_orth : Orthonormal ℂ qv := by
    refine ⟨fun k => ?_, fun k₁ k₂ hne => ?_⟩
    · exact bW.orthonormal.1 k
    · exact bW.orthonormal.2 hne
  -- Each column of the rank-R approximation lies in W, hence is a linear combination of `qv`
  have hcol_lower : ∀ y : κ,
      (∑ x : ι, ‖M x y‖ ^ 2) - ∑ k : Fin r, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 ≤
        ∑ x : ι, ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 := by
    intro y
    let my : EuclideanSpace ℂ ι := WithLp.toLp 2 (fun x => M x y)
    let ay : EuclideanSpace ℂ ι := WithLp.toLp 2 (fun x => ∑ i : Fin R, u i x * v i y)
    have hay_mem : ay ∈ W := by
      have hay_eq : ay = ∑ i : Fin R, v i y • WithLp.toLp 2 (u i) := by
        ext x
        simp [ay, mul_comm]
      rw [hay_eq]
      exact Submodule.sum_mem W (fun i _ => Submodule.smul_mem W _ (Submodule.subset_span ⟨i, rfl⟩))
    let ay_sub : W := ⟨ay, hay_mem⟩
    have hay_repr : ay = ∑ k : Fin r, (bW.repr ay_sub k) • qv k := by
      have h := bW.sum_repr ay_sub
      have hval := congrArg Subtype.val h
      simpa [ay_sub, qv] using hval.symm
    have hdist := orthonormal_dist_ge_proj qv hqv_orth my (fun k => bW.repr ay_sub k)
    rw [← hay_repr] at hdist
    have hmy_sq : ‖my‖ ^ 2 = ∑ x : ι, ‖M x y‖ ^ 2 := by
      simpa [my] using EuclideanSpace.norm_sq_eq my
    have hdiff_sq : ‖my - ay‖ ^ 2 = ∑ x : ι, ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 := by
      simpa [my, ay] using EuclideanSpace.norm_sq_eq (my - ay)
    linarith
  -- Sum `hcol_lower` over `y : κ`
  have hsum_lower :
      (∑ x : ι, ∑ y : κ, ‖M x y‖ ^ 2) -
        ∑ k : Fin r, ∑ y : κ, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 ≤
      ∑ x : ι, ∑ y : κ, ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 := by
    calc (∑ x : ι, ∑ y : κ, ‖M x y‖ ^ 2) -
            ∑ k : Fin r, ∑ y : κ, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2
        = ∑ y : κ, ((∑ x : ι, ‖M x y‖ ^ 2) -
            ∑ k : Fin r, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2) := by
          rw [Finset.sum_sub_distrib, Finset.sum_comm (s := Finset.univ) (t := Finset.univ)]
          congr 1
          exact Finset.sum_comm
      _ ≤ ∑ y : κ, ∑ x : ι, ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 :=
          Finset.sum_le_sum (fun y _ => hcol_lower y)
      _ = ∑ x : ι, ∑ y : κ, ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 := Finset.sum_comm
  -- Relate `∑ x, ∑ y, ‖M x y‖ ^ 2` to `∑ j, hH.eigenvalues j`
  have htrace_eq : ∑ x : ι, ∑ y : κ, ‖M x y‖ ^ 2 = ∑ j : ι, hH.eigenvalues j := by
    have htrC : (M * Mᴴ).trace = ((∑ x : ι, ∑ y : κ, ‖M x y‖ ^ 2 : ℝ) : ℂ) := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
      push_cast
      apply Finset.sum_congr rfl; intro x _
      apply Finset.sum_congr rfl; intro y _
      rw [← starRingEnd_apply, RCLike.mul_conj]
      norm_cast
    have heigC : (M * Mᴴ).trace = ((∑ j : ι, hH.eigenvalues j : ℝ) : ℂ) := by
      rw [hH.trace_eq_sum_eigenvalues]
      push_cast; rfl
    exact_mod_cast (htrC.symm.trans heigC)
  -- Relate `∑ y, ‖inner (qv k) m_y‖ ^ 2` to `∑ j, hH.eigenvalues j * ‖inner (eb j) (qv k)‖ ^ 2`
  let eb : OrthonormalBasis ι ℂ (EuclideanSpace ℂ ι) := hH.eigenvectorBasis
  have hquad_eq : ∀ k : Fin r,
      ∑ y : κ, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 =
        ∑ j : ι, hH.eigenvalues j * ‖inner ℂ (eb j) (qv k)‖ ^ 2 :=
    fun k => quad_col_inner_eq_eig M (qv k)
  -- Define weights `w j := ∑ k : Fin r, ‖inner (eb j) (qv k)‖ ^ 2`
  let w : ι → ℝ := fun j => ∑ k : Fin r, ‖inner ℂ (eb j) (qv k)‖ ^ 2
  have hw0 : ∀ j : ι, 0 ≤ w j := fun j => Finset.sum_nonneg (fun k _ => sq_nonneg _)
  have hw1 : ∀ j : ι, w j ≤ 1 := by
    intro j
    have hsymm : w j = ∑ k : Fin r, ‖inner ℂ (qv k) (eb j)‖ ^ 2 := by
      apply Finset.sum_congr rfl; intro k _
      rw [norm_inner_symm]
    rw [hsymm]
    calc ∑ k : Fin r, ‖inner ℂ (qv k) (eb j)‖ ^ 2 ≤ ‖eb j‖ ^ 2 :=
          orthonormal_bessel qv hqv_orth (eb j)
      _ = 1 := by rw [eb.orthonormal.1 j]; norm_num
  have hw_sum : ∑ j : ι, w j ≤ (R : ℝ) := by
    have hparseval : ∑ j : ι, w j = (r : ℝ) := by
      simp only [w]
      rw [Finset.sum_comm]
      have hk : ∀ k : Fin r, ∑ j : ι, ‖inner ℂ (eb j) (qv k)‖ ^ 2 = 1 := by
        intro k
        have h := eb.sum_sq_norm_inner_right (qv k)
        rw [hqv_orth.1 k] at h
        simpa using h
      simp [hk]
    rw [hparseval]
    exact_mod_cast hr_le
  -- Transport via `e : Fin (Fintype.card ι) ≃ ι` to `q = hH.eigenvalues₀`
  let e : Fin (Fintype.card ι) ≃ ι := Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card ι))
  have hqe : ∀ i : Fin (Fintype.card ι), hH.eigenvalues (e i) = q i := by
    intro i
    simp [Matrix.IsHermitian.eigenvalues, e, q]
  have hq_nn : ∀ i : Fin (Fintype.card ι), 0 ≤ q i := by
    intro i
    rw [← hqe i]
    exact Matrix.eigenvalues_self_mul_conjTranspose_nonneg M (e i)
  have hsum_q : ∑ i : Fin (Fintype.card ι), q i = ∑ j : ι, hH.eigenvalues j := by
    rw [← Fintype.sum_equiv e (fun i => q i) (fun j => hH.eigenvalues j) (fun i => (hqe i).symm)]
  have hsum_qw : ∑ i : Fin (Fintype.card ι), q i * w (e i) =
      ∑ k : Fin r, ∑ y : κ, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 := by
    calc ∑ i : Fin (Fintype.card ι), q i * w (e i)
        = ∑ j : ι, hH.eigenvalues j * w j :=
          Fintype.sum_equiv e (fun i => q i * w (e i)) (fun j => hH.eigenvalues j * w j)
            (fun i => by rw [hqe i])
      _ = ∑ j : ι, ∑ k : Fin r, hH.eigenvalues j * ‖inner ℂ (eb j) (qv k)‖ ^ 2 := by
          simp only [w, Finset.mul_sum]
      _ = ∑ k : Fin r, ∑ j : ι, hH.eigenvalues j * ‖inner ℂ (eb j) (qv k)‖ ^ 2 := Finset.sum_comm
      _ = ∑ k : Fin r, ∑ y : κ, ‖inner ℂ (qv k) (WithLp.toLp 2 (fun x => M x y))‖ ^ 2 := by
          apply Finset.sum_congr rfl; intro k _; exact (hquad_eq k).symm
  have hsum_we : ∑ i : Fin (Fintype.card ι), w (e i) ≤ (R : ℝ) := by
    rwa [Fintype.sum_equiv e (fun i => w (e i)) w (fun _ => rfl)]
  have hbt := bathtub_tail_le q (fun i => w (e i)) hH.eigenvalues₀_antitone hq_nn
    (fun i => hw0 (e i)) (fun i => hw1 (e i)) R hsum_we
  linarith only [hsum_lower, htrace_eq, hsum_q, hsum_qw, hbt]

/-! ### Finite concavity / Hölder for `x ↦ x ^ α` -/

lemma sum_rpow_le_card_mul_sum_rpow {ι : Type*} (s : Finset ι) (q : ι → ℝ)
    (hq : ∀ i ∈ s, 0 ≤ q i) {α : ℝ} (hα0 : 0 < α) (hα1 : α < 1) :
    ∑ i ∈ s, (q i) ^ α ≤
      (s.card : ℝ) ^ (1 - α) * (∑ i ∈ s, q i) ^ α := by
  by_cases hs : s = ∅
  · subst hs; simp [Real.zero_rpow hα0.ne']
  have hcard_pos : (0 : ℝ) < (s.card : ℝ) := Nat.cast_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hs).card_pos
  set S : ℝ := ∑ i ∈ s, q i
  have hS_nn : 0 ≤ S := Finset.sum_nonneg hq
  by_cases hS0 : S = 0
  · have hq0 : ∀ i ∈ s, q i = 0 := (Finset.sum_eq_zero_iff_of_nonneg hq).mp hS0
    have hlhs : ∑ i ∈ s, (q i) ^ α = 0 := by
      apply Finset.sum_eq_zero; intro i hi
      rw [hq0 i hi, Real.zero_rpow hα0.ne']
    rw [hlhs, hS0, Real.zero_rpow hα0.ne', mul_zero]
  have hS_pos : 0 < S := lt_of_le_of_ne hS_nn (Ne.symm hS0)
  set C : ℝ := (s.card : ℝ)
  have hSC_pos : 0 < C ^ (1 - α) * S ^ α :=
    mul_pos (Real.rpow_pos_of_pos hcard_pos _) (Real.rpow_pos_of_pos hS_pos _)
  have hdiv : ∑ i ∈ s, (q i / S) ^ α * (1 / C) ^ (1 - α) ≤ 1 := by
    calc ∑ i ∈ s, (q i / S) ^ α * (1 / C) ^ (1 - α)
        ≤ ∑ i ∈ s, (α * (q i / S) + (1 - α) * (1 / C)) := by
          apply Finset.sum_le_sum; intro i hi
          have hqi : 0 ≤ q i / S := div_nonneg (hq i hi) hS_pos.le
          have hci : 0 ≤ 1 / C := div_nonneg zero_le_one hcard_pos.le
          exact Real.geom_mean_le_arith_mean2_weighted hα0.le (by linarith) hqi hci (by ring)
      _ = α * (S / S) + (1 - α) * (C / C) := by
          rw [Finset.sum_add_distrib]
          simp_rw [← Finset.mul_sum, ← Finset.sum_div, Finset.sum_const, nsmul_eq_mul, mul_one]
          simp only [S, C]
      _ = 1 := by
          rw [div_self hS_pos.ne', div_self hcard_pos.ne']
          ring
  have hlhs_eq : ∑ i ∈ s, (q i / S) ^ α * (1 / C) ^ (1 - α) =
      (∑ i ∈ s, (q i) ^ α) / (C ^ (1 - α) * S ^ α) := by
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl; intro i hi
    rw [Real.div_rpow (hq i hi) hS_pos.le, Real.div_rpow zero_le_one hcard_pos.le, Real.one_rpow]
    ring
  rw [hlhs_eq, div_le_one hSC_pos] at hdiv
  exact hdiv

/-! ### Helper connecting `coefficients ψ` norm squared to `ψ` norm squared -/

lemma sum_coefficients_norm_sq {d a b : ℕ} (ψ : State d (a + b)) :
    ∑ x : Configurations d a, ∑ y : Configurations d b, ‖coefficients ψ x y‖ ^ 2 =
      ∑ z : Configurations d (a + b), ‖ψ z‖ ^ 2 := by
  let e : Configurations d a × Configurations d b ≃ Configurations d (a + b) :=
    { toFun := fun p => Fin.append p.1 p.2
      invFun := fun z =>
        (fun i : Fin a => z (Fin.castAdd b i), fun j : Fin b => z (Fin.natAdd a j))
      left_inv := fun p => by
        ext i
        · simp [Fin.append_left]
        · simp [Fin.append_right]
      right_inv := fun z => by
        funext k
        refine Fin.addCases (fun i => ?_) (fun j => ?_) k
        · simp [Fin.append_left]
        · simp [Fin.append_right] }
  rw [← Fintype.sum_prod_type']
  exact Fintype.sum_equiv e (fun p => ‖coefficients ψ p.1 p.2‖ ^ 2) (fun z => ‖ψ z‖ ^ 2)
    (fun _ => rfl)

lemma trace_coefficients_eq_one {d a b : ℕ} (ψ : State d (a + b))
    (hnorm : ∑ z : Configurations d (a + b), ‖ψ z‖ ^ 2 = 1) :
    let hH := Matrix.isHermitian_mul_conjTranspose_self (coefficients (a := a) (b := b) ψ)
    ∑ i : Fin (Fintype.card (Configurations d a)), hH.eigenvalues₀ i = 1 := by
  intro hH
  set M := coefficients (a := a) (b := b) ψ
  have htr : ∑ x : Configurations d a, ∑ y : Configurations d b, ‖M x y‖ ^ 2 =
      ∑ j : Configurations d a, hH.eigenvalues j := by
    have htrC : (M * Mᴴ).trace =
        ((∑ x : Configurations d a, ∑ y : Configurations d b, ‖M x y‖ ^ 2 : ℝ) : ℂ) := by
      simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.conjTranspose_apply]
      push_cast
      apply Finset.sum_congr rfl; intro x _
      apply Finset.sum_congr rfl; intro y _
      rw [← starRingEnd_apply, RCLike.mul_conj]
      norm_cast
    have heigC : (M * Mᴴ).trace = ((∑ j : Configurations d a, hH.eigenvalues j : ℝ) : ℂ) := by
      rw [hH.trace_eq_sum_eigenvalues]
      push_cast; rfl
    exact_mod_cast (htrC.symm.trans heigC)
  let e := Fintype.equivOfCardEq (Fintype.card_fin (Fintype.card (Configurations d a)))
  have hsum_eq : ∑ i : Fin (Fintype.card (Configurations d a)), hH.eigenvalues₀ i =
      ∑ j : Configurations d a, hH.eigenvalues j :=
    Fintype.sum_equiv e _ _ (fun i => by simp [Matrix.IsHermitian.eigenvalues, e])
  rw [hsum_eq, ← htr, sum_coefficients_norm_sq, hnorm]

/-! ### Target Theorem 2: Rank-1 states have zero Rényi entropy -/

theorem renyi_eq_zero_of_rank_one {d a b : ℕ} (hd : 2 ≤ d) (ha : 0 < a) (hb : 0 < b)
    (ψ : State d (a + b))
    (hnorm : ∑ x : Configurations d (a + b), ‖ψ x‖ ^ 2 = 1)
    (u : Configurations d a → ℂ) (v : Configurations d b → ℂ)
    (hprod : ∀ x y, coefficients ψ x y = u x * v y)
    {α : ℝ} (hα0 : 0 < α) (hα1 : α < 1) :
    renyiEntropy (a := a) (b := b) α ψ = 0 := by
  dsimp only [renyiEntropy]
  set M := coefficients (a := a) (b := b) ψ
  set hH := Matrix.isHermitian_mul_conjTranspose_self M
  set N := Fintype.card (Configurations d a)
  have hN_pos : 0 < N := by
    have : Nonempty (Fin d) := ⟨⟨0, by omega⟩⟩
    exact Fintype.card_pos
  set q := hH.eigenvalues₀
  let e := Fintype.equivOfCardEq (Fintype.card_fin N)
  have hqe : ∀ i : Fin N, hH.eigenvalues (e i) = q i := fun i => by
    simp [Matrix.IsHermitian.eigenvalues, e, q]
  have hq_nn : ∀ i : Fin N, 0 ≤ q i := fun i => by
    rw [← hqe i]; exact Matrix.eigenvalues_self_mul_conjTranspose_nonneg M (e i)
  have hq_sum : ∑ i : Fin N, q i = 1 := trace_coefficients_eq_one ψ hnorm
  have htail : ∑ i ∈ Finset.univ.filter (fun i : Fin N => 1 ≤ i.val), q i ≤ 0 := by
    have h := eckart_young_tail M 1 (fun _ => u) (fun _ => v)
    have hzero : ∑ x : Configurations d a, ∑ y : Configurations d b,
        ‖M x y - ∑ _ : Fin 1, u x * v y‖ ^ 2 = 0 := by
      apply Finset.sum_eq_zero; intro x _
      apply Finset.sum_eq_zero; intro y _
      simp [M, hprod x y]
    exact h.trans hzero.le
  have htail_zero : ∑ i ∈ Finset.univ.filter (fun i : Fin N => 1 ≤ i.val), q i = 0 :=
    le_antisymm htail (Finset.sum_nonneg (fun i _ => hq_nn i))
  have hq_rest : ∀ i : Fin N, 1 ≤ i.val → q i = 0 := by
    intro i hi
    exact (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hq_nn j)).mp htail_zero i
      (Finset.mem_filter.mpr ⟨Finset.mem_univ i, hi⟩)
  let zeroFin : Fin N := ⟨0, hN_pos⟩
  have hq0 : q zeroFin = 1 := by
    rw [← hq_sum]
    symm
    refine Finset.sum_eq_single zeroFin ?_ ?_
    · intro i _ hne
      have hi1 : 1 ≤ i.val := by
        by_contra hlt
        exact hne (Fin.ext (by simp only [zeroFin]; omega))
      exact hq_rest i hi1
    · intro h; exact absurd (Finset.mem_univ _) h
  have hsum_rpow : ∑ j : Configurations d a, (hH.eigenvalues j) ^ α = 1 := by
    rw [← Fintype.sum_equiv e (fun i => (q i) ^ α)
      (fun j => (hH.eigenvalues j) ^ α) (fun i => by rw [hqe i])]
    refine (Finset.sum_eq_single zeroFin ?_ ?_).trans ?_
    · intro i _ hne
      have hi1 : 1 ≤ i.val := by
        by_contra hlt
        exact hne (Fin.ext (by simp only [zeroFin]; omega))
      rw [hq_rest i hi1, Real.zero_rpow hα0.ne']
    · intro h; exact absurd (Finset.mem_univ _) h
    · rw [hq0, Real.one_rpow]
  change Real.log (∑ j : Configurations d a, (hH.eigenvalues j) ^ α) / (1 - α) = 0
  rw [hsum_rpow, Real.log_one, zero_div]

/-! ### Target Theorem 1: Schmidt-tail to Rényi entropy bound -/

lemma inv_one_sub_exp_neg_le {α : ℝ} (hα0 : 0 < α) (hα1 : α < 1 / 2) :
    1 / (1 - Real.exp (-α)) ≤ 2 / α := by
  have hexp_ge : 1 + α ≤ Real.exp α := by linarith [Real.add_one_le_exp α]
  have hprod : 1 ≤ (1 - α / 2) * (1 + α) := by nlinarith
  have hinv : (1 + α)⁻¹ ≤ 1 - α / 2 := by
    rw [inv_le_iff_one_le_mul₀' (by linarith)]
    linarith
  have hexp_le : Real.exp (-α) ≤ 1 - α / 2 := by
    rw [Real.exp_neg]
    exact (inv_anti₀ (by linarith) hexp_ge).trans hinv
  have hden : α / 2 ≤ 1 - Real.exp (-α) := by linarith
  have hden_pos : 0 < 1 - Real.exp (-α) := by linarith
  rw [div_le_div_iff₀ hden_pos hα0]
  linarith

theorem renyi_le_of_rank_approx {d a b : ℕ} (hd : 2 ≤ d) (ha : 0 < a) (hb : 0 < b)
    (ψ : State d (a + b))
    (hnorm : ∑ x : Configurations d (a + b), ‖ψ x‖ ^ 2 = 1)
    {A B : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B)
    (happrox : ∀ k : ℕ, ∃ (R : ℕ) (u : Fin R → Configurations d a → ℂ)
      (v : Fin R → Configurations d b → ℂ),
      (R : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) ∧
      ∑ x : Configurations d a, ∑ y : Configurations d b,
        ‖coefficients ψ x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 ≤ Real.exp (-2 * (k : ℝ)))
    {α : ℝ} (hα0 : 0 < α) (hα1 : α < 1 / 2) :
    renyiEntropy (a := a) (b := b) α ψ ≤ A + (B ^ 2 / 2 + B + 4) * α⁻¹ := by
  dsimp only [renyiEntropy]
  set M := coefficients (a := a) (b := b) ψ
  set hH := Matrix.isHermitian_mul_conjTranspose_self M
  set N := Fintype.card (Configurations d a)
  set q := hH.eigenvalues₀
  let e := Fintype.equivOfCardEq (Fintype.card_fin N)
  have hqe : ∀ i : Fin N, hH.eigenvalues (e i) = q i := fun i => by
    simp [Matrix.IsHermitian.eigenvalues, e, q]
  have hq_nn : ∀ i : Fin N, 0 ≤ q i := fun i => by
    rw [← hqe i]; exact Matrix.eigenvalues_self_mul_conjTranspose_nonneg M (e i)
  have hq_sum : ∑ i : Fin N, q i = 1 := trace_coefficients_eq_one ψ hnorm
  change Real.log (∑ j : Configurations d a, (hH.eigenvalues j) ^ α) / (1 - α) ≤ _
  have hsum_rpow_eq : ∑ j : Configurations d a, (hH.eigenvalues j) ^ α =
      ∑ i : Fin N, (q i) ^ α :=
    (Fintype.sum_equiv e (fun i => (q i) ^ α)
      (fun j => (hH.eigenvalues j) ^ α) (fun i => by rw [hqe i])).symm
  rw [hsum_rpow_eq]
  have h1α_pos : 0 < 1 - α := by linarith
  have hsum_pos : 0 < ∑ i : Fin N, (q i) ^ α := by
    have hge1 : (1 : ℝ) ≤ ∑ i : Fin N, (q i) ^ α := by
      rw [← hq_sum]
      apply Finset.sum_le_sum; intro i _
      have hqi_le1 : q i ≤ 1 := by
        rw [← hq_sum]
        exact Finset.single_le_sum (fun j _ => hq_nn j) (Finset.mem_univ i)
      by_cases hqi0 : q i = 0
      · rw [hqi0, Real.zero_rpow hα0.ne']
      · have hqi_pos : 0 < q i := lt_of_le_of_ne (hq_nn i) (Ne.symm hqi0)
        have hle := Real.rpow_le_rpow_of_exponent_ge hqi_pos hqi_le1 (show α ≤ 1 by linarith)
        simpa [Real.rpow_one] using hle
    linarith
  -- Define monotone cutoff sequence `S k = ⌊exp(A + B √k)⌋`
  let S : ℕ → ℕ := fun k => Nat.floor (Real.exp (A + B * Real.sqrt (k : ℝ)))
  have hS_le : ∀ k : ℕ, (S k : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) :=
    fun k => Nat.floor_le (Real.exp_pos _).le
  have hS_mono : Monotone S := by
    intro k₁ k₂ hk
    apply Nat.floor_mono
    apply Real.exp_le_exp.mpr
    have hsq : Real.sqrt (k₁ : ℝ) ≤ Real.sqrt (k₂ : ℝ) := Real.sqrt_le_sqrt (Nat.cast_le.mpr hk)
    nlinarith
  have htail_S : ∀ k : ℕ,
      ∑ i ∈ Finset.univ.filter (fun i : Fin N => S k ≤ i.val), q i ≤ Real.exp (-2 * (k : ℝ)) := by
    intro k
    rcases happrox k with ⟨R, u, v, hR_le, herr⟩
    have hRS : R ≤ S k := Nat.le_floor hR_le
    calc ∑ i ∈ Finset.univ.filter (fun i : Fin N => S k ≤ i.val), q i
        ≤ ∑ i ∈ Finset.univ.filter (fun i : Fin N => R ≤ i.val), q i := by
          apply Finset.sum_le_sum_of_subset_of_nonneg
          · intro i hi
            simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hi ⊢
            omega
          · intro i _ _; exact hq_nn i
      _ ≤ ∑ x : Configurations d a, ∑ y : Configurations d b,
            ‖M x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 := eckart_young_tail M R u v
      _ ≤ Real.exp (-2 * (k : ℝ)) := herr
  -- Case split on `B = 0` vs `0 < B`
  by_cases hB0 : B = 0
  · -- Tail after `S 0` is ≤ exp(-2 k) for all k, hence 0!
    have htail0 : ∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i = 0 := by
      have hnn : 0 ≤ ∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i :=
        Finset.sum_nonneg (fun i _ => hq_nn i)
      by_contra hne
      have hpos : 0 < ∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i :=
        lt_of_le_of_ne hnn (Ne.symm hne)
      obtain ⟨k, hk⟩ := exists_nat_gt ((∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i)⁻¹)
      have hSk : S k = S 0 := by simp [S, hB0]
      have htk := htail_S k
      rw [hSk] at htk
      have hexp_lt : Real.exp (-2 * (k : ℝ)) <
          ∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i := by
        have h1 : (k : ℝ) < Real.exp (2 * (k : ℝ)) := by
          have := Real.add_one_le_exp (2 * (k : ℝ))
          linarith
        have h2 : Real.exp (-2 * (k : ℝ)) = (Real.exp (2 * (k : ℝ)))⁻¹ := by
          rw [← Real.exp_neg]; congr 1; ring
        rw [h2]
        have hkpos : 0 < (k : ℝ) := lt_trans (inv_pos.mpr hpos) hk
        calc (Real.exp (2 * (k : ℝ)))⁻¹ < (k : ℝ)⁻¹ := inv_strictAnti₀ hkpos h1
          _ < ∑ i ∈ Finset.univ.filter (fun i : Fin N => S 0 ≤ i.val), q i := by
              rw [inv_lt_comm₀ hkpos hpos]
              exact hk
      linarith
    have hq_tail0 : ∀ i : Fin N, S 0 ≤ i.val → q i = 0 := by
      intro i hi
      exact (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hq_nn j)).mp htail0 i
        (Finset.mem_filter.mpr ⟨Finset.mem_univ i, hi⟩)
    set Sh0 := Finset.univ.filter (fun i : Fin N => i.val < S 0)
    have hsum_Sh0 : ∑ i : Fin N, (q i) ^ α = ∑ i ∈ Sh0, (q i) ^ α := by
      symm
      apply Finset.sum_subset (Finset.subset_univ _)
      intro i _ hi
      simp only [Sh0, Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hi
      rw [hq_tail0 i hi, Real.zero_rpow hα0.ne']
    have hcard_Sh0 : Sh0.card ≤ S 0 := by
      have hbij : Sh0.card ≤ (Finset.range (S 0)).card := by
        refine Finset.card_le_card_of_injOn Fin.val ?_ ?_
        · intro i hi
          simp only [Sh0, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hi
          exact Finset.mem_coe.mpr (Finset.mem_range.mpr hi)
        · intro i₁ _ i₂ _ h; exact Fin.ext h
      simpa using hbij
    have hbound : ∑ i : Fin N, (q i) ^ α ≤ Real.exp ((1 - α) * A) := by
      rw [hsum_Sh0]
      calc ∑ i ∈ Sh0, (q i) ^ α
          ≤ (Sh0.card : ℝ) ^ (1 - α) * (∑ i ∈ Sh0, q i) ^ α :=
            sum_rpow_le_card_mul_sum_rpow Sh0 q (fun i _ => hq_nn i) hα0 (by linarith)
        _ ≤ (Real.exp A) ^ (1 - α) * (1 : ℝ) ^ α := by
            have hc : (Sh0.card : ℝ) ≤ Real.exp A := by
              have hS0 : (S 0 : ℝ) ≤ Real.exp A := by simpa using hS_le 0
              exact (Nat.cast_le.mpr hcard_Sh0).trans hS0
            have hs : ∑ i ∈ Sh0, q i ≤ 1 := by
              rw [← hq_sum]
              exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun i _ _ => hq_nn i)
            exact mul_le_mul (Real.rpow_le_rpow (Nat.cast_nonneg _) hc h1α_pos.le)
              (Real.rpow_le_rpow (Finset.sum_nonneg (fun i _ => hq_nn i)) hs hα0.le)
              (Real.rpow_nonneg (Finset.sum_nonneg (fun i _ => hq_nn i)) _)
              (Real.rpow_nonneg (Real.exp_pos _).le _)
        _ = Real.exp ((1 - α) * A) := by
            rw [Real.one_rpow, mul_one, ← Real.exp_mul, mul_comm]
    have hlog : Real.log (∑ i : Fin N, (q i) ^ α) ≤ (1 - α) * A := by
      calc Real.log (∑ i : Fin N, (q i) ^ α)
          ≤ Real.log (Real.exp ((1 - α) * A)) := Real.log_le_log hsum_pos hbound
        _ = (1 - α) * A := Real.log_exp _
    rw [div_le_iff₀ h1α_pos]
    have hadd_nn : 0 ≤ (B ^ 2 / 2 + B + 4) * α⁻¹ := by positivity
    nlinarith
  · -- Main case `0 < B`
    have hB_pos : 0 < B := lt_of_le_of_ne hB (Ne.symm hB0)
    -- Choose `K : ℕ` large enough that `N ≤ S K`
    have hexists_K : ∃ K : ℕ, N ≤ S K := by
      obtain ⟨M_nat, hM⟩ := exists_nat_gt ((N : ℝ) / B + 1)
      refine ⟨M_nat ^ 2, ?_⟩
      apply Nat.le_floor
      have hsq : Real.sqrt ((M_nat ^ 2 : ℕ) : ℝ) = (M_nat : ℝ) := by
        rw [Nat.cast_pow, Real.sqrt_sq (Nat.cast_nonneg M_nat)]
      rw [hsq]
      have hBM : (N : ℝ) < B * (M_nat : ℝ) := by
        have h1 : (N : ℝ) / B < (M_nat : ℝ) := by linarith
        rw [div_lt_iff₀ hB_pos] at h1
        linarith
      have hexp := Real.add_one_le_exp (A + B * (M_nat : ℝ))
      linarith
    rcases hexists_K with ⟨K, hNK⟩
    -- Partition `Fin N` into `Sh0 = {i < S 0}` and `Sh (k + 1) = {S k ≤ i < S (k + 1)}` for `k < K`
    let Sh0 : Finset (Fin N) := Finset.univ.filter (fun i : Fin N => i.val < S 0)
    let Sh (k : ℕ) : Finset (Fin N) :=
      Finset.univ.filter (fun i : Fin N => S k ≤ i.val ∧ i.val < S (k + 1))
    have hpart : ∑ i : Fin N, (q i) ^ α =
        (∑ i ∈ Sh0, (q i) ^ α) + ∑ k ∈ Finset.range K, ∑ i ∈ Sh k, (q i) ^ α := by
      have hstep : ∀ m : ℕ,
          ∑ i ∈ Finset.univ.filter (fun i : Fin N => i.val < S m), (q i) ^ α =
          (∑ i ∈ Sh0, (q i) ^ α) + ∑ k ∈ Finset.range m, ∑ i ∈ Sh k, (q i) ^ α := by
        intro m
        induction m with
        | zero => simp [Sh0]
        | succ m ih =>
          rw [Finset.sum_range_succ, ← add_assoc, ← ih]
          have hdisj : Disjoint (Finset.univ.filter (fun i : Fin N => i.val < S m)) (Sh m) := by
            rw [Finset.disjoint_left]; intro i h1 h2
            simp only [Sh, Finset.mem_filter] at h1 h2; omega
          have hunion : Finset.univ.filter (fun i : Fin N => i.val < S m) ∪ Sh m =
              Finset.univ.filter (fun i : Fin N => i.val < S (m + 1)) := by
            ext i
            simp only [Sh, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
            have hm : S m ≤ S (m + 1) := hS_mono (Nat.le_succ m)
            omega
          rw [← Finset.sum_union hdisj, hunion]
      have hfull : Finset.univ.filter (fun i : Fin N => i.val < S K) = Finset.univ := by
        ext i; simp only [Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
        exact lt_of_lt_of_le i.isLt hNK
      rw [← hfull, hstep K]
    -- Bound Shell 0
    have hSh0_le : ∑ i ∈ Sh0, (q i) ^ α ≤ Real.exp ((1 - α) * A) := by
      have hcard_Sh0 : Sh0.card ≤ S 0 := by
        have hbij : Sh0.card ≤ (Finset.range (S 0)).card := by
          refine Finset.card_le_card_of_injOn Fin.val ?_ ?_
          · intro i hi
            simp only [Sh0, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hi
            exact Finset.mem_coe.mpr (Finset.mem_range.mpr hi)
          · intro i₁ _ i₂ _ h; exact Fin.ext h
        simpa using hbij
      calc ∑ i ∈ Sh0, (q i) ^ α
          ≤ (Sh0.card : ℝ) ^ (1 - α) * (∑ i ∈ Sh0, q i) ^ α :=
            sum_rpow_le_card_mul_sum_rpow Sh0 q (fun i _ => hq_nn i) hα0 (by linarith)
        _ ≤ (Real.exp A) ^ (1 - α) * (1 : ℝ) ^ α := by
            have hc : (Sh0.card : ℝ) ≤ Real.exp A := by
              have hS0 : (S 0 : ℝ) ≤ Real.exp A := by simpa using hS_le 0
              exact (Nat.cast_le.mpr hcard_Sh0).trans hS0
            have hs : ∑ i ∈ Sh0, q i ≤ 1 := by
              rw [← hq_sum]
              exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun i _ _ => hq_nn i)
            exact mul_le_mul (Real.rpow_le_rpow (Nat.cast_nonneg _) hc h1α_pos.le)
              (Real.rpow_le_rpow (Finset.sum_nonneg (fun i _ => hq_nn i)) hs hα0.le)
              (Real.rpow_nonneg (Finset.sum_nonneg (fun i _ => hq_nn i)) _)
              (Real.rpow_nonneg (Real.exp_pos _).le _)
        _ = Real.exp ((1 - α) * A) := by
            rw [Real.one_rpow, mul_one, ← Real.exp_mul, mul_comm]
    -- Bound Shell `k` for each `k`
    have hShk_le : ∀ k : ℕ, ∑ i ∈ Sh k, (q i) ^ α ≤
        Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * Real.exp (-α * (k : ℝ)) := by
      intro k
      have hcard_Shk : (Sh k).card ≤ S (k + 1) := by
        have hbij : (Sh k).card ≤ (Finset.range (S (k + 1))).card := by
          refine Finset.card_le_card_of_injOn Fin.val ?_ ?_
          · intro i hi
            simp only [Sh, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hi
            exact Finset.mem_coe.mpr (Finset.mem_range.mpr hi.2)
          · intro i₁ _ i₂ _ h; exact Fin.ext h
        simpa using hbij
      have hmass_Shk : ∑ i ∈ Sh k, q i ≤ Real.exp (-2 * (k : ℝ)) := by
        calc ∑ i ∈ Sh k, q i
            ≤ ∑ i ∈ Finset.univ.filter (fun i : Fin N => S k ≤ i.val), q i := by
              apply Finset.sum_le_sum_of_subset_of_nonneg
              · intro i hi
                simp only [Sh, Finset.mem_filter, Finset.mem_univ, true_and] at hi ⊢
                exact hi.1
              · intro i _ _; exact hq_nn i
          _ ≤ Real.exp (-2 * (k : ℝ)) := htail_S k
      have hsqrt_step : Real.sqrt ((k + 1 : ℕ) : ℝ) ≤ Real.sqrt (k : ℝ) + 1 := by
        have hnn : 0 ≤ Real.sqrt (k : ℝ) + 1 := by positivity
        rw [Real.sqrt_le_left hnn]
        push_cast
        have hsq : (Real.sqrt (k : ℝ)) ^ 2 = (k : ℝ) := Real.sq_sqrt (Nat.cast_nonneg k)
        nlinarith [Real.sqrt_nonneg (k : ℝ)]
      have hquad : (1 - α) * B * Real.sqrt (k : ℝ) - α * (k : ℝ) ≤ B ^ 2 / (4 * α) := by
        have hsq : (Real.sqrt (k : ℝ)) ^ 2 = (k : ℝ) := Real.sq_sqrt (Nat.cast_nonneg k)
        have hcomp : 0 ≤ α * (Real.sqrt (k : ℝ) - (1 - α) * B / (2 * α)) ^ 2 := by positivity
        have hexp : α * (Real.sqrt (k : ℝ) - (1 - α) * B / (2 * α)) ^ 2 =
            α * (k : ℝ) - (1 - α) * B * Real.sqrt (k : ℝ) + ((1 - α) * B) ^ 2 / (4 * α) := by
          have h1 : α * (Real.sqrt (k : ℝ) - (1 - α) * B / (2 * α)) ^ 2 =
              α * (Real.sqrt (k : ℝ)) ^ 2 - (1 - α) * B * Real.sqrt (k : ℝ) + ((1 - α) * B) ^ 2 / (4 * α) := by
            field_simp [hα0.ne']; ring
          rw [h1, hsq]
        have hB1 : ((1 - α) * B) ^ 2 / (4 * α) ≤ B ^ 2 / (4 * α) := by
          apply div_le_div_of_nonneg_right _ (by positivity)
          have : (1 - α) ^ 2 ≤ 1 := by nlinarith
          nlinarith [sq_nonneg B]
        linarith
      calc ∑ i ∈ Sh k, (q i) ^ α
          ≤ ((Sh k).card : ℝ) ^ (1 - α) * (∑ i ∈ Sh k, q i) ^ α :=
            sum_rpow_le_card_mul_sum_rpow (Sh k) q (fun i _ => hq_nn i) hα0 (by linarith)
        _ ≤ (Real.exp (A + B * Real.sqrt ((k + 1 : ℕ) : ℝ))) ^ (1 - α) *
            (Real.exp (-2 * (k : ℝ))) ^ α := by
            have hc : ((Sh k).card : ℝ) ≤ Real.exp (A + B * Real.sqrt ((k + 1 : ℕ) : ℝ)) :=
              (Nat.cast_le.mpr hcard_Shk).trans (hS_le (k + 1))
            exact mul_le_mul (Real.rpow_le_rpow (Nat.cast_nonneg _) hc h1α_pos.le)
              (Real.rpow_le_rpow (Finset.sum_nonneg (fun i _ => hq_nn i)) hmass_Shk hα0.le)
              (Real.rpow_nonneg (Finset.sum_nonneg (fun i _ => hq_nn i)) _)
              (Real.rpow_nonneg (Real.exp_pos _).le _)
        _ = Real.exp ((1 - α) * (A + B * Real.sqrt ((k + 1 : ℕ) : ℝ)) + (-2 * α * (k : ℝ))) := by
            rw [← Real.exp_mul, ← Real.exp_mul, ← Real.exp_add]
            congr 1; ring
        _ ≤ Real.exp ((1 - α) * A + (B + B ^ 2 / (4 * α)) + (-α * (k : ℝ))) := by
            apply Real.exp_le_exp.mpr
            have h1 : (1 - α) * (B * Real.sqrt ((k + 1 : ℕ) : ℝ)) ≤
                (1 - α) * B * Real.sqrt (k : ℝ) + (1 - α) * B := by
              have : B * Real.sqrt ((k + 1 : ℕ) : ℝ) ≤ B * (Real.sqrt (k : ℝ) + 1) :=
                mul_le_mul_of_nonneg_left hsqrt_step hB
              nlinarith
            nlinarith
        _ = Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * Real.exp (-α * (k : ℝ)) := by
            rw [Real.exp_add, Real.exp_add]
    -- Geometric series sum bound
    have hgeom : ∑ k ∈ Finset.range K, Real.exp (-α * (k : ℝ)) ≤ 2 / α := by
      have hpow : ∀ k : ℕ, Real.exp (-α * (k : ℝ)) = (Real.exp (-α)) ^ k := by
        intro k; rw [← Real.exp_nat_mul]; congr 1; ring
      simp_rw [hpow]
      have hr_lt1 : Real.exp (-α) < 1 := Real.exp_lt_one_iff.mpr (by linarith)
      have hr_nn : 0 ≤ Real.exp (-α) := (Real.exp_pos _).le
      have hgs : ∑ k ∈ Finset.range K, (Real.exp (-α)) ^ k ≤ 1 / (1 - Real.exp (-α)) := by
        have h1 : 0 < 1 - Real.exp (-α) := by linarith
        rw [le_div_iff₀ h1]
        have hind : ∀ n : ℕ, (∑ k ∈ Finset.range n, (Real.exp (-α)) ^ k) * (1 - Real.exp (-α)) =
            1 - (Real.exp (-α)) ^ n := by
          intro n
          induction n with
          | zero => simp
          | succ n ih =>
            rw [Finset.sum_range_succ, add_mul, ih, pow_succ]
            ring
        rw [hind K]
        have h2 : 0 ≤ (Real.exp (-α)) ^ K := pow_nonneg hr_nn K
        linarith
      exact hgs.trans (inv_one_sub_exp_neg_le hα0 hα1)
    -- Combine Shell 0 + all Shell k
    have htotal_rpow : ∑ i : Fin N, (q i) ^ α ≤
        Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * (1 + 2 / α) := by
      rw [hpart]
      have hsum_k : ∑ k ∈ Finset.range K, ∑ i ∈ Sh k, (q i) ^ α ≤
          Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * (2 / α) := by
        calc ∑ k ∈ Finset.range K, ∑ i ∈ Sh k, (q i) ^ α
            ≤ ∑ k ∈ Finset.range K,
                Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * Real.exp (-α * (k : ℝ)) :=
              Finset.sum_le_sum (fun k _ => hShk_le k)
          _ = Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) *
              ∑ k ∈ Finset.range K, Real.exp (-α * (k : ℝ)) := by
              rw [← Finset.mul_sum]
          _ ≤ Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * (2 / α) :=
              mul_le_mul_of_nonneg_left hgeom (mul_nonneg (Real.exp_pos _).le (Real.exp_pos _).le)
      have hexpB_ge1 : 1 ≤ Real.exp (B + B ^ 2 / (4 * α)) := Real.one_le_exp (by positivity)
      have hexpA_pos : 0 ≤ Real.exp ((1 - α) * A) := (Real.exp_pos _).le
      nlinarith
    -- Take log and divide by `1 - α`
    have hlog_le : Real.log (∑ i : Fin N, (q i) ^ α) ≤
        (1 - α) * A + B + B ^ 2 / (4 * α) + 2 / α := by
      have h1 : Real.log (∑ i : Fin N, (q i) ^ α) ≤
          Real.log (Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * (1 + 2 / α)) :=
        Real.log_le_log hsum_pos htotal_rpow
      have h12_pos : 0 < 1 + 2 / α := by positivity
      have hlog_prod :
          Real.log (Real.exp ((1 - α) * A) * Real.exp (B + B ^ 2 / (4 * α)) * (1 + 2 / α)) =
          (1 - α) * A + (B + B ^ 2 / (4 * α)) + Real.log (1 + 2 / α) := by
        rw [Real.log_mul (mul_pos (Real.exp_pos _) (Real.exp_pos _)).ne' h12_pos.ne',
          Real.log_mul (Real.exp_pos _).ne' (Real.exp_pos _).ne',
          Real.log_exp, Real.log_exp]
      have hlog_2a : Real.log (1 + 2 / α) ≤ 2 / α := by
        have := Real.log_le_sub_one_of_pos h12_pos
        linarith
      linarith
    rw [div_le_iff₀ h1α_pos]
    have hinv_gt2 : 2 ≤ α⁻¹ := by
      rw [le_inv_comm₀ (by norm_num) hα0]
      linarith
    have hB_inv : B + B ^ 2 / (4 * α) + 2 / α ≤ (1 - α) * ((B ^ 2 / 2 + B + 4) * α⁻¹) := by
      have hhalf : (1 / 2 : ℝ) ≤ 1 - α := by linarith
      have h2B : B ≤ (1 / 2 : ℝ) * (B * α⁻¹) := by nlinarith
      have hrew1 : B ^ 2 / (4 * α) = (1 / 2 : ℝ) * ((B ^ 2 / 2) * α⁻¹) := by
        field_simp [hα0.ne']; ring
      have hrew2 : 2 / α = (1 / 2 : ℝ) * (4 * α⁻¹) := by
        field_simp [hα0.ne']; ring
      have hnn_rhs : 0 ≤ (B ^ 2 / 2 + B + 4) * α⁻¹ := by positivity
      have hstep1 : B + B ^ 2 / (4 * α) + 2 / α ≤ (1 / 2 : ℝ) * ((B ^ 2 / 2 + B + 4) * α⁻¹) := by
        linarith
      nlinarith
    linarith

/-! ============================================================================
    Section 3: Local embedding algebra, Picard propagators, and discretization
    ============================================================================ -/

/-! ### Part 1: `embedTerm` algebra, commutation, support lifting, norm, and integrals -/

lemma embedTerm_zero {d n : ℕ} (X : Finset (Fin n)) :
    embedTerm (d := d) X 0 = 0 := by
  ext a b; simp [embedTerm]

lemma embedTerm_one {d n : ℕ} (X : Finset (Fin n)) :
    embedTerm (d := d) X 1 = 1 := by
  classical
  ext a b
  simp only [embedTerm, Matrix.one_apply]
  by_cases hab : a = b
  · subst hab; simp
  · rw [ite_eq_right_iff.mpr (fun h => absurd h hab)]
    by_cases h1 : ∀ j : Fin n, j ∉ X → a j = b j
    · rw [ite_eq_left_iff.mpr (fun hn => absurd h1 hn)]
      have hne : (fun j : X => a j.val) ≠ (fun j : X => b j.val) := by
        intro heq; apply hab; funext j
        by_cases hj : j ∈ X
        · exact congrFun heq ⟨j, hj⟩
        · exact h1 j hj
      rw [ite_eq_right_iff.mpr (fun h => absurd h hne)]
    · rw [ite_eq_right_iff.mpr (fun h => absurd h h1)]

lemma embedTerm_add {d n : ℕ} (X : Finset (Fin n))
    (A B : Matrix (X → Fin d) (X → Fin d) ℂ) :
    embedTerm X (A + B) = embedTerm X A + embedTerm X B := by
  ext a b; simp only [embedTerm, Matrix.add_apply]; split_ifs <;> simp

lemma embedTerm_smul {d n : ℕ} (X : Finset (Fin n)) (c : ℂ)
    (A : Matrix (X → Fin d) (X → Fin d) ℂ) :
    embedTerm X (c • A) = c • embedTerm X A := by
  ext a b; simp only [embedTerm, Matrix.smul_apply, smul_eq_mul]; split_ifs <;> simp

lemma embedTerm_sum {d n : ℕ} {ι : Type*} (s : Finset ι) (X : Finset (Fin n))
    (f : ι → Matrix (X → Fin d) (X → Fin d) ℂ) :
    embedTerm X (∑ i ∈ s, f i) = ∑ i ∈ s, embedTerm X (f i) := by
  classical
  induction s using Finset.induction with
  | empty => simp [embedTerm_zero]
  | insert a s ha ih => rw [Finset.sum_insert ha, Finset.sum_insert ha, embedTerm_add, ih]

lemma embedTerm_conjTranspose {d n : ℕ} (X : Finset (Fin n))
    (A : Matrix (X → Fin d) (X → Fin d) ℂ) :
    (embedTerm X A)ᴴ = embedTerm X Aᴴ := by
  ext a b
  simp only [Matrix.conjTranspose_apply, embedTerm]
  have hiff : (∀ j : Fin n, j ∉ X → b j = a j) ↔ (∀ j : Fin n, j ∉ X → a j = b j) :=
    ⟨fun h j hj => (h j hj).symm, fun h j hj => (h j hj).symm⟩
  by_cases h : ∀ j : Fin n, j ∉ X → a j = b j
  · rw [ite_eq_left_iff.mpr (fun hn => absurd (hiff.mpr h) hn),
        ite_eq_left_iff.mpr (fun hn => absurd h hn)]
  · rw [ite_eq_right (fun h' => absurd (hiff.mp h') h), ite_eq_right (fun h' => absurd h' h), star_zero]

lemma embedTerm_mul_clean {d n : ℕ} (X : Finset (Fin n))
    (A B : Matrix (X → Fin d) (X → Fin d) ℂ) :
    embedTerm X (A * B) = embedTerm X A * embedTerm X B := by
  classical
  ext a c
  simp only [embedTerm, Matrix.mul_apply]
  by_cases hac : ∀ j : Fin n, j ∉ X → a j = c j
  · rw [ite_eq_left_iff.mpr (fun hn => absurd hac hn)]
    let S := Finset.univ.filter (fun b : Configurations d n => ∀ j : Fin n, j ∉ X → a j = b j)
    have hsub :
        ∑ b : Configurations d n,
          (if ∀ j : Fin n, j ∉ X → a j = b j then A (fun j => a j.val) (fun j => b j.val) else 0) *
          (if ∀ j : Fin n, j ∉ X → b j = c j then B (fun j => b j.val) (fun j => c j.val) else 0) =
        ∑ b ∈ S, A (fun j => a j.val) (fun j => b j.val) * B (fun j => b j.val) (fun j => c j.val) := by
      rw [← Finset.sum_subset (Finset.subset_univ S)]
      · apply Finset.sum_congr rfl; intro b hb
        have hab : ∀ j : Fin n, j ∉ X → a j = b j := (Finset.mem_filter.mp hb).2
        have hbc : ∀ j : Fin n, j ∉ X → b j = c j := fun j hj => (hab j hj).symm.trans (hac j hj)
        rw [ite_eq_left_iff.mpr (fun hn => absurd hab hn),
            ite_eq_left_iff.mpr (fun hn => absurd hbc hn)]
      · intro b _ hb
        have hab : ¬ (∀ j : Fin n, j ∉ X → a j = b j) := by simpa [S] using hb
        rw [ite_eq_right_iff.mpr (fun h => absurd h hab), zero_mul]
    rw [hsub]
    let embedCfg : (X → Fin d) → Configurations d n := fun u j =>
      if hj : j ∈ X then u ⟨j, hj⟩ else a j
    refine Finset.sum_nbij' embedCfg (fun b j => b j.val) ?_ ?_ ?_ ?_ ?_
    · intro u _
      simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]
      intro j hj; simp [embedCfg, hj]
    · intro b _; exact Finset.mem_univ _
    · intro u _; funext j; simp [embedCfg, j.prop]
    · intro b hb
      have hab : ∀ j : Fin n, j ∉ X → a j = b j := (Finset.mem_filter.mp hb).2
      funext j
      by_cases hj : j ∈ X
      · simp [embedCfg, hj]
      · simp [embedCfg, hj, hab j hj]
    · intro u _
      have hu : (fun j : X => embedCfg u j.val) = u := by funext j; simp [embedCfg, j.prop]
      rw [hu]
  · rw [ite_eq_right_iff.mpr (fun h => absurd h hac)]
    symm
    apply Finset.sum_eq_zero; intro b _
    by_cases hab : ∀ j : Fin n, j ∉ X → a j = b j
    · have hbc : ¬ (∀ j : Fin n, j ∉ X → b j = c j) := fun h =>
        hac (fun j hj => (hab j hj).trans (h j hj))
      rw [ite_eq_right_iff.mpr (fun h => absurd h hbc), mul_zero]
    · rw [ite_eq_right_iff.mpr (fun h => absurd h hab), zero_mul]

lemma embedTerm_mul_disjoint_entry {d n : ℕ} {X Y : Finset (Fin n)} (hXY : Disjoint X Y)
    (A : Matrix (X → Fin d) (X → Fin d) ℂ) (B : Matrix (Y → Fin d) (Y → Fin d) ℂ)
    (a c : Configurations d n) :
    (embedTerm X A * embedTerm Y B) a c =
      if ∀ j : Fin n, j ∉ X → j ∉ Y → a j = c j then
        A (fun j => a j.val) (fun j => c j.val) * B (fun j => a j.val) (fun j => c j.val)
      else 0 := by
  classical
  simp only [Matrix.mul_apply, embedTerm]
  by_cases hac : ∀ j : Fin n, j ∉ X → j ∉ Y → a j = c j
  · rw [ite_eq_left_iff.mpr (fun hn => absurd hac hn)]
    let b₀ : Configurations d n := fun j => if j ∈ X then c j else a j
    rw [Finset.sum_eq_single b₀]
    · have hab₀ : ∀ j : Fin n, j ∉ X → a j = b₀ j := fun j hj => by simp [b₀, hj]
      have hb₀c : ∀ j : Fin n, j ∉ Y → b₀ j = c j := by
        intro j hjY
        by_cases hjX : j ∈ X
        · simp [b₀, hjX]
        · simp [b₀, hjX, hac j hjX hjY]
      rw [ite_eq_left_iff.mpr (fun hn => absurd hab₀ hn),
          ite_eq_left_iff.mpr (fun hn => absurd hb₀c hn)]
      have hX : (fun j : X => b₀ j.val) = (fun j : X => c j.val) := by
        funext j; simp [b₀, j.prop]
      have hY : (fun j : Y => b₀ j.val) = (fun j : Y => a j.val) := by
        funext j
        have hjX : j.val ∉ X := Finset.disjoint_right.mp hXY j.prop
        simp [b₀, hjX]
      rw [hX, hY]
    · intro b _ hne
      by_cases hab : ∀ j : Fin n, j ∉ X → a j = b j
      · by_cases hbc : ∀ j : Fin n, j ∉ Y → b j = c j
        · exfalso; apply hne; funext j
          by_cases hjX : j ∈ X
          · have hjY : j ∉ Y := Finset.disjoint_left.mp hXY hjX
            simp [b₀, hjX, hbc j hjY]
          · simp [b₀, hjX, (hab j hjX).symm]
        · rw [ite_eq_right_iff.mpr (fun h => absurd h hbc), mul_zero]
      · rw [ite_eq_right_iff.mpr (fun h => absurd h hab), zero_mul]
    · intro h; exact absurd (Finset.mem_univ b₀) h
  · rw [ite_eq_right_iff.mpr (fun h => absurd h hac)]
    apply Finset.sum_eq_zero; intro b _
    by_cases hab : ∀ j : Fin n, j ∉ X → a j = b j
    · by_cases hbc : ∀ j : Fin n, j ∉ Y → b j = c j
      · exfalso; exact hac (fun j hjX hjY => (hab j hjX).trans (hbc j hjY))
      · rw [ite_eq_right_iff.mpr (fun h => absurd h hbc), mul_zero]
    · rw [ite_eq_right_iff.mpr (fun h => absurd h hab), zero_mul]

lemma embedTerm_comm_of_disjoint {d n : ℕ} {X Y : Finset (Fin n)} (hXY : Disjoint X Y)
    (A : Matrix (X → Fin d) (X → Fin d) ℂ) (B : Matrix (Y → Fin d) (Y → Fin d) ℂ) :
    embedTerm X A * embedTerm Y B = embedTerm Y B * embedTerm X A := by
  ext a c
  rw [embedTerm_mul_disjoint_entry hXY, embedTerm_mul_disjoint_entry hXY.symm]
  by_cases h : ∀ j : Fin n, j ∉ X → j ∉ Y → a j = c j
  · have h' : ∀ j : Fin n, j ∉ Y → j ∉ X → a j = c j := fun j hy hx => h j hx hy
    rw [ite_eq_left_iff.mpr (fun hn => absurd h hn),
        ite_eq_left_iff.mpr (fun hn => absurd h' hn), mul_comm]
  · have h' : ¬ (∀ j : Fin n, j ∉ Y → j ∉ X → a j = c j) := fun hc => h (fun j hx hy => hc j hy hx)
    rw [ite_eq_right_iff.mpr (fun hc => absurd hc h),
        ite_eq_right_iff.mpr (fun hc => absurd hc h')]

/-- Lift a local matrix from `X` to a larger support `Y ⊇ X`. -/
def liftLocal {d n : ℕ} {X Y : Finset (Fin n)} (hXY : X ⊆ Y)
    (K : Matrix (X → Fin d) (X → Fin d) ℂ) : Matrix (Y → Fin d) (Y → Fin d) ℂ := by
  classical
  exact fun a b =>
    if ∀ j : Y, j.val ∉ X → a j = b j then
      K (fun j => a ⟨j.val, hXY j.prop⟩) (fun j => b ⟨j.val, hXY j.prop⟩)
    else 0

lemma embedTerm_liftLocal {d n : ℕ} {X Y : Finset (Fin n)} (hXY : X ⊆ Y)
    (K : Matrix (X → Fin d) (X → Fin d) ℂ) :
    embedTerm Y (liftLocal hXY K) = embedTerm X K := by
  classical
  ext a b
  simp only [embedTerm, liftLocal]
  by_cases hX : ∀ j : Fin n, j ∉ X → a j = b j
  · have hY : ∀ j : Fin n, j ∉ Y → a j = b j := fun j hj => hX j (fun hx => hj (hXY hx))
    have hYX : ∀ j : Y, j.val ∉ X → a j.val = b j.val := fun j hj => hX j.val hj
    rw [ite_eq_left_iff.mpr (fun hn => absurd hY hn),
        ite_eq_left_iff.mpr (fun hn => absurd hYX hn),
        ite_eq_left_iff.mpr (fun hn => absurd hX hn)]
  · rw [ite_eq_right_iff.mpr (fun h => absurd h hX)]
    by_cases hY : ∀ j : Fin n, j ∉ Y → a j = b j
    · rw [ite_eq_left_iff.mpr (fun hn => absurd hY hn)]
      have hYX : ¬ (∀ j : Y, j.val ∉ X → a j.val = b j.val) := by
        intro h; apply hX; intro j hjX
        by_cases hjY : j ∈ Y
        · exact h ⟨j, hjY⟩ hjX
        · exact hY j hjY
      rw [ite_eq_right_iff.mpr (fun h => absurd h hYX)]
    · rw [ite_eq_right_iff.mpr (fun h => absurd h hY)]

lemma liftLocal_hermitian {d n : ℕ} {X Y : Finset (Fin n)} (hXY : X ⊆ Y)
    {K : Matrix (X → Fin d) (X → Fin d) ℂ} (hK : K.IsHermitian) :
    (liftLocal hXY K).IsHermitian := by
  classical
  ext a b
  simp only [Matrix.conjTranspose_apply, liftLocal]
  have hiff : (∀ j : Y, j.val ∉ X → b j = a j) ↔ (∀ j : Y, j.val ∉ X → a j = b j) :=
    ⟨fun h j hj => (h j hj).symm, fun h j hj => (h j hj).symm⟩
  by_cases h : ∀ j : Y, j.val ∉ X → a j = b j
  · rw [ite_eq_left_iff.mpr (fun hn => absurd (hiff.mpr h) hn),
        ite_eq_left_iff.mpr (fun hn => absurd h hn)]
    have := congrFun (congrFun hK (fun j : X => a ⟨j.val, hXY j.prop⟩))
      (fun j : X => b ⟨j.val, hXY j.prop⟩)
    simpa [Matrix.conjTranspose_apply] using this
  · rw [ite_eq_right (fun h' => absurd (hiff.mp h') h), ite_eq_right (fun h' => absurd h' h), star_zero]

lemma embedTerm_linearMap_apply {d n : ℕ} (X : Finset (Fin n)) :
    ∃ L : Matrix (X → Fin d) (X → Fin d) ℂ →ₗ[ℂ]
      Matrix (Configurations d n) (Configurations d n) ℂ,
      ∀ K, L K = embedTerm X K :=
  ⟨{ toFun := embedTerm X
     map_add' := embedTerm_add X
     map_smul' := fun c K => embedTerm_smul X c K }, fun _ => rfl⟩

lemma clm_intervalIntegrable_comp {E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    [NormedAddCommGroup F] [NormedSpace ℝ F] (L : E →L[ℝ] F) {f : ℝ → E} {u v : ℝ}
    (hf : IntervalIntegrable f volume u v) :
    IntervalIntegrable (fun s => L (f s)) volume u v :=
  ⟨L.integrable_comp hf.1, L.integrable_comp hf.2⟩

lemma intervalIntegrable_const_smul {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E]
    (c : ℂ) {f : ℝ → E} {u v : ℝ} (hf : IntervalIntegrable f volume u v) :
    IntervalIntegrable (fun s => c • f s) volume u v :=
  ⟨hf.1.smul c, hf.2.smul c⟩

lemma intervalIntegrable_finset_sum {ι E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (s : Finset ι) (f : ι → ℝ → E) {u v : ℝ}
    (hf : ∀ i ∈ s, IntervalIntegrable (f i) volume u v) :
    IntervalIntegrable (fun x => ∑ i ∈ s, f i x) volume u v := by
  classical
  induction s using Finset.induction with
  | empty => simp [intervalIntegrable_const]
  | insert a s ha ih =>
    simp_rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add (ih (fun i hi => hf i (Finset.mem_insert_of_mem hi)))

lemma matrix_entry_continuousOn {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq κ]
    {A : ℝ → Matrix ι κ ℂ} {s : Set ℝ} (hA : ContinuousOn A s) (i : ι) (j : κ) :
    ContinuousOn (fun u => A u i j) s := by
  let ev : Matrix ι κ ℂ →L[ℝ] ℂ :=
    ({ toFun := fun M => M i j
       map_add' := fun _ _ => rfl
       map_smul' := fun _ _ => rfl } : Matrix ι κ ℂ →ₗ[ℝ] ℂ).toContinuousLinearMap
  exact ev.continuous.comp_continuousOn hA

lemma intervalIntegral_embedTerm {d n : ℕ} (X : Finset (Fin n))
    (K : ℝ → Matrix (X → Fin d) (X → Fin d) ℂ) {u v : ℝ}
    (hK : IntervalIntegrable K volume u v) :
    ∫ s in u..v, embedTerm X (K s) = embedTerm X (∫ s in u..v, K s) := by
  obtain ⟨L, hL⟩ := embedTerm_linearMap_apply (d := d) X
  let CL : Matrix (X → Fin d) (X → Fin d) ℂ →L[ℂ]
      Matrix (Configurations d n) (Configurations d n) ℂ :=
    L.toContinuousLinearMap
  have hCL : ∀ M, CL M = embedTerm X M := hL
  simp_rw [← hCL]
  exact CL.intervalIntegral_comp_comm hK

/-- Operator norm bound `‖embedTerm X K‖ ≤ ‖K‖`. -/
lemma norm_embedTerm_le {d n : ℕ} (X : Finset (Fin n))
    (K : Matrix (X → Fin d) (X → Fin d) ℂ) :
    ‖embedTerm X K‖ ≤ ‖K‖ := by
  classical
  rw [← Matrix.l2_opNorm_toEuclideanCLM]
  refine ContinuousLinearMap.opNorm_le_bound _ (norm_nonneg K) (fun v => ?_)
  refine (sq_le_sq₀ (norm_nonneg _) (mul_nonneg (norm_nonneg K) (norm_nonneg v))).mp ?_
  rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
  simp only [Matrix.ofLp_toEuclideanCLM]
  let e : Configurations d n ≃ (X → Fin d) × ({j : Fin n // j ∉ X} → Fin d) :=
    { toFun := fun x => (fun j => x j.val, fun j => x j.val)
      invFun := fun p j => if hj : j ∈ X then p.1 ⟨j, hj⟩ else p.2 ⟨j, hj⟩
      left_inv := fun x => by funext j; by_cases hj : j ∈ X <;> simp [hj]
      right_inv := fun p => by
        rcases p with ⟨p1, p2⟩
        ext j
        · simp [j.prop]
        · simp [j.prop] }
  have hslice : ∀ (u : X → Fin d) (w : {j : Fin n // j ∉ X} → Fin d),
      (embedTerm X K *ᵥ v.ofLp) (e.symm (u, w)) =
        (K *ᵥ (fun u' : X → Fin d => v.ofLp (e.symm (u', w)))) u := by
    intro u w
    simp only [Matrix.mulVec, dotProduct, embedTerm]
    rw [Fintype.sum_equiv e _ (fun p =>
      (if ∀ j : Fin n, j ∉ X → e.symm (u, w) j = e.symm p j then
        K (fun j => e.symm (u, w) j.val) (fun j => e.symm p j.val) else 0) * v.ofLp (e.symm p))
      (fun x => by simp)]
    rw [Fintype.sum_prod_type]
    apply Finset.sum_congr rfl; intro u' _
    rw [Finset.sum_eq_single w]
    · have hcond : ∀ j : Fin n, j ∉ X → e.symm (u, w) j = e.symm (u', w) j := by
        intro j hj; simp [e, hj]
      rw [ite_eq_left_iff.mpr (fun hn => absurd hcond hn)]
      have hu1 : (fun j : X => e.symm (u, w) j.val) = u := by funext j; simp [e, j.prop]
      have hu2 : (fun j : X => e.symm (u', w) j.val) = u' := by funext j; simp [e, j.prop]
      rw [hu1, hu2]
    · intro w' _ hne
      have hnot : ¬ (∀ j : Fin n, j ∉ X → e.symm (u, w) j = e.symm (u', w') j) := by
        intro h; apply hne; funext j
        have := h j.val j.prop
        simpa [e, j.prop] using this.symm
      rw [ite_eq_right_iff.mpr (fun h => absurd h hnot), zero_mul]
    · intro h; exact absurd (Finset.mem_univ w) h
  have hlhs :
      ∑ x : Configurations d n, ‖(embedTerm X K *ᵥ v.ofLp) x‖ ^ 2 =
      ∑ w : {j : Fin n // j ∉ X} → Fin d,
        ∑ u : X → Fin d, ‖(K *ᵥ (fun u' => v.ofLp (e.symm (u', w)))) u‖ ^ 2 := by
    rw [Fintype.sum_equiv e _ (fun p => ‖(embedTerm X K *ᵥ v.ofLp) (e.symm p)‖ ^ 2)
      (fun x => by simp), Fintype.sum_prod_type, Finset.sum_comm]
    apply Finset.sum_congr rfl; intro w _
    apply Finset.sum_congr rfl; intro u _
    rw [hslice u w]
  have hrhs :
      ∑ x : Configurations d n, ‖v.ofLp x‖ ^ 2 =
      ∑ w : {j : Fin n // j ∉ X} → Fin d,
        ∑ u : X → Fin d, ‖v.ofLp (e.symm (u, w))‖ ^ 2 := by
    rw [Fintype.sum_equiv e _ (fun p => ‖v.ofLp (e.symm p)‖ ^ 2) (fun x => by simp),
      Fintype.sum_prod_type, Finset.sum_comm]
  rw [hlhs, hrhs, Finset.mul_sum]
  apply Finset.sum_le_sum; intro w _
  let vw : EuclideanSpace ℂ (X → Fin d) := WithLp.toLp 2 (fun u' => v.ofLp (e.symm (u', w)))
  have hmv := Matrix.l2_opNorm_mulVec K vw
  have hsq : ‖(EuclideanSpace.equiv (X → Fin d) ℂ).symm (K *ᵥ vw.ofLp)‖ ^ 2 ≤ (‖K‖ * ‖vw‖) ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) hmv 2
  rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq] at hsq
  simpa [vw] using hsq

/-- Basis expansion of `embedTerm (L ∪ R) K` for disjoint `L` and `R`. -/
def leftSlice {d n : ℕ} {L R : Finset (Fin n)} (_hdisj : Disjoint L R)
    (K : Matrix ((L ∪ R : Finset (Fin n)) → Fin d) ((L ∪ R : Finset (Fin n)) → Fin d) ℂ)
    (p q : R → Fin d) : Matrix (L → Fin d) (L → Fin d) ℂ := by
  classical
  exact fun u v =>
    K (fun j => if hj : j.val ∈ L then u ⟨j.val, hj⟩ else p ⟨j.val, by
        rcases Finset.mem_union.mp j.prop with h | h; exact absurd h hj; exact h⟩)
      (fun j => if hj : j.val ∈ L then v ⟨j.val, hj⟩ else q ⟨j.val, by
        rcases Finset.mem_union.mp j.prop with h | h; exact absurd h hj; exact h⟩)

def matrixUnit {ι : Type*} [DecidableEq ι] (p q : ι) : Matrix ι ι ℂ :=
  fun x y => if x = p ∧ y = q then 1 else 0

lemma embedTerm_union_expand {d n : ℕ} {L R : Finset (Fin n)} (hdisj : Disjoint L R)
    (K : Matrix ((L ∪ R : Finset (Fin n)) → Fin d) ((L ∪ R : Finset (Fin n)) → Fin d) ℂ) :
    embedTerm (L ∪ R) K =
      ∑ pq : (R → Fin d) × (R → Fin d),
        embedTerm L (leftSlice hdisj K pq.1 pq.2) *
        embedTerm R (matrixUnit pq.1 pq.2) := by
  classical
  ext a c
  simp only [Matrix.sum_apply, embedTerm_mul_disjoint_entry hdisj, embedTerm, matrixUnit]
  by_cases hac : ∀ j : Fin n, j ∉ L ∪ R → a j = c j
  · have hac' : ∀ j : Fin n, j ∉ L → j ∉ R → a j = c j := by
      intro j hL hR; exact hac j (by simp [hL, hR])
    rw [ite_eq_left_iff.mpr (fun hn => absurd hac hn)]
    let pq₀ : (R → Fin d) × (R → Fin d) := (fun j => a j.val, fun j => c j.val)
    rw [Finset.sum_eq_single pq₀]
    · rw [ite_eq_left_iff.mpr (fun hn => absurd hac' hn),
          ite_eq_left_iff.mpr (fun hn => absurd ⟨rfl, rfl⟩ hn), mul_one]
      simp only [leftSlice]
      congr 1 <;> funext j <;> by_cases hj : j.val ∈ L <;> simp [hj, pq₀]
    · intro pq _ hne
      rw [ite_eq_left_iff.mpr (fun hn => absurd hac' hn)]
      have hnot : ¬ ((fun j : R => a j.val) = pq.1 ∧ (fun j : R => c j.val) = pq.2) := by
        intro h; apply hne; ext1; exact h.1.symm; exact h.2.symm
      rw [ite_eq_right_iff.mpr (fun h => absurd h hnot), mul_zero]
    · intro h; exact absurd (Finset.mem_univ pq₀) h
  · have hac' : ¬ (∀ j : Fin n, j ∉ L → j ∉ R → a j = c j) := by
      intro h; apply hac; intro j hj
      simp only [Finset.mem_union, not_or] at hj
      exact h j hj.1 hj.2
    rw [ite_eq_right_iff.mpr (fun h => absurd h hac)]
    symm
    apply Finset.sum_eq_zero; intro pq _
    rw [ite_eq_right_iff.mpr (fun h => absurd h hac')]

/-! ### Part 2: Cut sites, pure-tensor action, and cut shifting -/

def leftSites (n c : ℕ) : Finset (Fin n) :=
  Finset.univ.filter (fun i : Fin n => i.val < c)

def rightSites (n c : ℕ) : Finset (Fin n) :=
  Finset.univ.filter (fun i : Fin n => c ≤ i.val)

def midSites (n a c : ℕ) : Finset (Fin n) :=
  Finset.univ.filter (fun i : Fin n => a ≤ i.val ∧ i.val < c)

lemma disjoint_leftSites_rightSites (n c : ℕ) :
    Disjoint (leftSites n c) (rightSites n c) := by
  rw [Finset.disjoint_left]; intro i h1 h2
  simp only [leftSites, rightSites, Finset.mem_filter] at h1 h2; omega

lemma card_midSites {n a c : ℕ} (hac : a ≤ c) (hcn : c ≤ n) :
    (midSites n a c).card = c - a := by
  have hbij : (midSites n a c).card = (Finset.univ : Finset (Fin (c - a))).card := by
    symm
    refine Finset.card_nbij (fun i : Fin (c - a) => ⟨a + i.val, by omega⟩) ?_ ?_ ?_
    · intro i _
      simp only [midSites, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and]
      omega
    · intro i₁ _ i₂ _ h
      have hv := congrArg (fun x : Fin n => x.val) h
      exact Fin.ext (by dsimp at hv; omega)
    · intro k hk
      simp only [midSites, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hk
      exact ⟨⟨k.val - a, by omega⟩, Finset.mem_univ _, Fin.ext (by dsimp; omega)⟩
  rw [hbij, Finset.card_univ, Fintype.card_fin]

lemma embedTerm_left_right_mulVec_tensor {d n c : ℕ}
    (A : Matrix (leftSites n c → Fin d) (leftSites n c → Fin d) ℂ)
    (B : Matrix (rightSites n c → Fin d) (rightSites n c → Fin d) ℂ)
    (u : (leftSites n c → Fin d) → ℂ) (v : (rightSites n c → Fin d) → ℂ) :
    (embedTerm (leftSites n c) A * embedTerm (rightSites n c) B) *ᵥ
      (fun x : Configurations d n => u (fun j => x j.val) * v (fun j => x j.val)) =
    fun x : Configurations d n =>
      (A *ᵥ u) (fun j => x j.val) * (B *ᵥ v) (fun j => x j.val) := by
  classical
  funext x
  simp only [Matrix.mulVec, dotProduct,
    embedTerm_mul_disjoint_entry (disjoint_leftSites_rightSites n c)]
  have hall : ∀ y : Configurations d n,
      ∀ j : Fin n, j ∉ leftSites n c → j ∉ rightSites n c → x j = y j := by
    intro y j h1 h2
    simp only [leftSites, rightSites, Finset.mem_filter, Finset.mem_univ, true_and] at h1 h2
    omega
  simp_rw [ite_eq_left_iff.mpr (fun hn => absurd (hall _) hn)]
  let e : Configurations d n ≃ (leftSites n c → Fin d) × (rightSites n c → Fin d) :=
    { toFun := fun y => (fun j => y j.val, fun j => y j.val)
      invFun := fun p j =>
        if hj : j.val < c then p.1 ⟨j, Finset.mem_filter.mpr ⟨Finset.mem_univ j, hj⟩⟩
        else p.2 ⟨j, Finset.mem_filter.mpr ⟨Finset.mem_univ j, Nat.le_of_not_lt hj⟩⟩
      left_inv := fun y => by funext j; by_cases hj : j.val < c <;> simp [hj]
      right_inv := fun p => by
        rcases p with ⟨p1, p2⟩
        ext j
        · have hj : j.val.val < c := (Finset.mem_filter.mp j.prop).2
          simp [hj]
        · have hj : ¬ j.val.val < c := by
            have := (Finset.mem_filter.mp j.prop).2; omega
          simp [hj] }
  have hsum_eq :
      ∑ y : Configurations d n,
        (A (fun j => x j.val) (fun j => y j.val) * B (fun j => x j.val) (fun j => y j.val)) *
          (u (fun j => y j.val) * v (fun j => y j.val)) =
      ∑ p : (leftSites n c → Fin d) × (rightSites n c → Fin d),
        (A (fun j => x j.val) p.1 * B (fun j => x j.val) p.2) * (u p.1 * v p.2) :=
    Fintype.sum_equiv e _ _ (fun _ => rfl)
  rw [hsum_eq, Fintype.sum_prod_type]
  calc ∑ p1, ∑ p2, (A (fun j => x j.val) p1 * B (fun j => x j.val) p2) * (u p1 * v p2)
      = ∑ p1, ∑ p2, (A (fun j => x j.val) p1 * u p1) * (B (fun j => x j.val) p2 * v p2) := by
        apply Finset.sum_congr rfl; intro p1 _; apply Finset.sum_congr rfl; intro p2 _; ring
    _ = (∑ p1, A (fun j => x j.val) p1 * u p1) * (∑ p2, B (fun j => x j.val) p2 * v p2) := by
        rw [Finset.sum_mul_sum]

lemma productState_factorize_cut {d n c : ℕ} (φ : Fin n → Fin d → ℂ) :
    productState φ = fun x : Configurations d n =>
      (∏ j : leftSites n c, φ j.val (x j.val)) * (∏ j : rightSites n c, φ j.val (x j.val)) := by
  funext x
  unfold productState
  have hdisj := disjoint_leftSites_rightSites n c
  have hunion : leftSites n c ∪ rightSites n c = Finset.univ := by
    ext j; simp only [leftSites, rightSites, Finset.mem_union, Finset.mem_filter, Finset.mem_univ,
      true_and, iff_true]; omega
  rw [← hunion, Finset.prod_union hdisj]
  rw [← Finset.prod_coe_sort (leftSites n c), ← Finset.prod_coe_sort (rightSites n c)]

lemma fin_append_lt {d a b : ℕ} (x : Configurations d a) (y : Configurations d b)
    (k : Fin (a + b)) (hk : k.val < a) :
    Fin.append x y k = x ⟨k.val, hk⟩ := by
  have heq : k = Fin.castAdd b ⟨k.val, hk⟩ := Fin.ext rfl
  conv_lhs => rw [heq]
  exact Fin.append_left x y ⟨k.val, hk⟩

lemma fin_append_ge {d a b : ℕ} (x : Configurations d a) (y : Configurations d b)
    (k : Fin (a + b)) (hk : a ≤ k.val) :
    Fin.append x y k = y ⟨k.val - a, by have := k.isLt; omega⟩ := by
  have hlt : k.val - a < b := by have := k.isLt; omega
  have heq : k = Fin.natAdd a ⟨k.val - a, hlt⟩ := Fin.ext (by simp; omega)
  conv_lhs => rw [heq]
  exact Fin.append_right x y ⟨k.val - a, hlt⟩

/-- Shift a pure tensor across cut `c` (`a ≤ c ≤ a + b`) to a sum of `d ^ (c - a)` pure tensors
across cut `a`. -/
lemma pure_tensor_cut_shift {d a b c : ℕ} (hac : a ≤ c) (hcn : c ≤ a + b)
    (u : (leftSites (a + b) c → Fin d) → ℂ) (v : (rightSites (a + b) c → Fin d) → ℂ) :
    ∃ (u' : (midSites (a + b) a c → Fin d) → Configurations d a → ℂ)
      (v' : (midSites (a + b) a c → Fin d) → Configurations d b → ℂ),
      ∀ (x : Configurations d a) (y : Configurations d b),
        u (fun j => Fin.append x y j.val) * v (fun j => Fin.append x y j.val) =
          ∑ z : midSites (a + b) a c → Fin d, u' z x * v' z y := by
  classical
  let u' : (midSites (a + b) a c → Fin d) → Configurations d a → ℂ := fun z x =>
    u (fun j =>
      if hj : j.val.val < a then x ⟨j.val.val, hj⟩
      else z ⟨j.val, Finset.mem_filter.mpr ⟨Finset.mem_univ _,
        Nat.le_of_not_lt hj, (Finset.mem_filter.mp j.prop).2⟩⟩)
  let v' : (midSites (a + b) a c → Fin d) → Configurations d b → ℂ := fun z y =>
    if ∀ j : midSites (a + b) a c, y ⟨j.val.val - a, by
        have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩ = z j then
      v (fun j => y ⟨j.val.val - a, by
        have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩)
    else 0
  refine ⟨u', v', fun x y => ?_⟩
  let z₀ : midSites (a + b) a c → Fin d := fun j =>
    y ⟨j.val.val - a, by
      have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩
  rw [Finset.sum_eq_single z₀]
  · have hcond : ∀ j : midSites (a + b) a c, y ⟨j.val.val - a, by
        have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩ = z₀ j := fun _ => rfl
    simp only [v', ite_eq_left_iff.mpr (fun hn => absurd hcond hn)]
    congr 1
    · congr 1; funext j
      by_cases hj : j.val.val < a
      · simp only [hj, ↓reduceDIte]
        exact fin_append_lt x y j.val hj
      · simp only [hj, ↓reduceDIte, z₀]
        exact fin_append_ge x y j.val (Nat.le_of_not_lt hj)
    · congr 1; funext j
      have hge : a ≤ j.val.val := le_trans hac (Finset.mem_filter.mp j.prop).2
      exact fin_append_ge x y j.val hge
  · intro z _ hne
    have hnot : ¬ (∀ j : midSites (a + b) a c, y ⟨j.val.val - a, by
        have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩ = z j) := by
      intro h; apply hne; funext j; exact (h j).symm
    have hv0 : v' z y = 0 := by simp only [v']; exact ite_eq_right_iff.mpr (fun h => absurd h hnot)
    rw [hv0, mul_zero]
  · intro h; exact absurd (Finset.mem_univ z₀) h

/-! ### Part 3: Integral product rule for Bochner-integrable complex & matrix functions -/

lemma real_integral_mul_eq {f f' g g' : ℝ → ℝ} {t : ℝ} (ht : 0 ≤ t)
    (hf' : IntervalIntegrable f' volume 0 t) (hg' : IntervalIntegrable g' volume 0 t)
    (hf : ∀ s ∈ Icc 0 t, f s = f 0 + ∫ u in (0 : ℝ)..s, f' u)
    (hg : ∀ s ∈ Icc 0 t, g s = g 0 + ∫ u in (0 : ℝ)..s, g' u) :
    f t * g t = f 0 * g 0 + ∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s) := by
  let F : ℝ → ℝ := fun s => ∫ u in (0 : ℝ)..s, f' u
  let G : ℝ → ℝ := fun s => ∫ u in (0 : ℝ)..s, g' u
  have h0mem : (0 : ℝ) ∈ uIcc 0 t := left_mem_uIcc
  have hF_ac : AbsolutelyContinuousOnInterval F 0 t :=
    hf'.absolutelyContinuousOnInterval_intervalIntegral h0mem
  have hG_ac : AbsolutelyContinuousOnInterval G 0 t :=
    hg'.absolutelyContinuousOnInterval_intervalIntegral h0mem
  have hsub := hF_ac.integral_deriv_mul_eq_sub hG_ac
  have hF_ae : ∀ᵐ s, s ∈ uIoc 0 t → deriv F s = f' s := by
    filter_upwards [hf'.ae_hasDerivAt_integral] with s hs hs_mem
    exact (hs (uIoc_subset_uIcc hs_mem) 0 h0mem).deriv
  have hG_ae : ∀ᵐ s, s ∈ uIoc 0 t → deriv G s = g' s := by
    filter_upwards [hg'.ae_hasDerivAt_integral] with s hs hs_mem
    exact (hs (uIoc_subset_uIcc hs_mem) 0 h0mem).deriv
  have hFG_eq : F t * G t = ∫ s in (0 : ℝ)..t, (f' s * G s + F s * g' s) := by
    have hF0 : F 0 = 0 := by simp [F]
    have hG0 : G 0 = 0 := by simp [G]
    rw [hF0, hG0, mul_zero, sub_zero] at hsub
    rw [← hsub]
    apply intervalIntegral.integral_congr_ae
    filter_upwards [hF_ae, hG_ae] with s hFs hGs hs_mem
    rw [hFs hs_mem, hGs hs_mem]
  have hF_cont : ContinuousOn F (uIcc 0 t) :=
    intervalIntegral.continuousOn_primitive_interval' hf' h0mem
  have hG_cont : ContinuousOn G (uIcc 0 t) :=
    intervalIntegral.continuousOn_primitive_interval' hg' h0mem
  have h1 : IntervalIntegrable (fun s => f' s * G s + F s * g' s) volume 0 t :=
    (hf'.mul_continuousOn hG_cont).add (hg'.continuousOn_mul hF_cont)
  have h2 : IntervalIntegrable (fun s => f' s * g 0 + f 0 * g' s) volume 0 t :=
    (hf'.mul_const (g 0)).add (hg'.const_mul (f 0))
  have hlin : ∫ s in (0 : ℝ)..t, (f' s * g 0 + f 0 * g' s) = F t * g 0 + f 0 * G t := by
    rw [intervalIntegral.integral_add (hf'.mul_const (g 0)) (hg'.const_mul (f 0)),
      intervalIntegral.integral_mul_const, intervalIntegral.integral_const_mul]
  have hcomb : ∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s) =
      (∫ s in (0 : ℝ)..t, (f' s * G s + F s * g' s)) +
      (∫ s in (0 : ℝ)..t, (f' s * g 0 + f 0 * g' s)) := by
    rw [← intervalIntegral.integral_add h1 h2]
    apply intervalIntegral.integral_congr
    intro s hs
    dsimp only
    have hs_cc : s ∈ Icc 0 t := by rwa [uIcc_of_le ht] at hs
    rw [hf s hs_cc, hg s hs_cc]
    simp only [F, G]; ring
  have hft : f t = f 0 + F t := hf t ⟨ht, le_rfl⟩
  have hgt : g t = g 0 + G t := hg t ⟨ht, le_rfl⟩
  rw [hcomb, ← hFG_eq, hlin, hft, hgt]
  ring

lemma complex_integral_mul_eq {f f' g g' : ℝ → ℂ} {t : ℝ} (ht : 0 ≤ t)
    (hf' : IntervalIntegrable f' volume 0 t) (hg' : IntervalIntegrable g' volume 0 t)
    (hf : ∀ s ∈ Icc 0 t, f s = f 0 + ∫ u in (0 : ℝ)..s, f' u)
    (hg : ∀ s ∈ Icc 0 t, g s = g 0 + ∫ u in (0 : ℝ)..s, g' u) :
    f t * g t = f 0 * g 0 + ∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s) := by
  have hfre : IntervalIntegrable (fun s => (f' s).re) volume 0 t :=
    clm_intervalIntegrable_comp Complex.reCLM hf'
  have hfim : IntervalIntegrable (fun s => (f' s).im) volume 0 t :=
    clm_intervalIntegrable_comp Complex.imCLM hf'
  have hgre : IntervalIntegrable (fun s => (g' s).re) volume 0 t :=
    clm_intervalIntegrable_comp Complex.reCLM hg'
  have hgim : IntervalIntegrable (fun s => (g' s).im) volume 0 t :=
    clm_intervalIntegrable_comp Complex.imCLM hg'
  have hf_re : ∀ s ∈ Icc 0 t, (f s).re = (f 0).re + ∫ u in (0 : ℝ)..s, (f' u).re := by
    intro s hs
    have hsub : IntervalIntegrable f' volume 0 s :=
      hf'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
    rw [hf s hs, Complex.add_re]
    congr 1
    exact (Complex.reCLM.intervalIntegral_comp_comm hsub).symm
  have hf_im : ∀ s ∈ Icc 0 t, (f s).im = (f 0).im + ∫ u in (0 : ℝ)..s, (f' u).im := by
    intro s hs
    have hsub : IntervalIntegrable f' volume 0 s :=
      hf'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
    rw [hf s hs, Complex.add_im]
    congr 1
    exact (Complex.imCLM.intervalIntegral_comp_comm hsub).symm
  have hg_re : ∀ s ∈ Icc 0 t, (g s).re = (g 0).re + ∫ u in (0 : ℝ)..s, (g' u).re := by
    intro s hs
    have hsub : IntervalIntegrable g' volume 0 s :=
      hg'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
    rw [hg s hs, Complex.add_re]
    congr 1
    exact (Complex.reCLM.intervalIntegral_comp_comm hsub).symm
  have hg_im : ∀ s ∈ Icc 0 t, (g s).im = (g 0).im + ∫ u in (0 : ℝ)..s, (g' u).im := by
    intro s hs
    have hsub : IntervalIntegrable g' volume 0 s :=
      hg'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
    rw [hg s hs, Complex.add_im]
    congr 1
    exact (Complex.imCLM.intervalIntegral_comp_comm hsub).symm
  have hrr := real_integral_mul_eq ht hfre hgre hf_re hg_re
  have hii := real_integral_mul_eq ht hfim hgim hf_im hg_im
  have hri := real_integral_mul_eq ht hfre hgim hf_re hg_im
  have hir := real_integral_mul_eq ht hfim hgre hf_im hg_re
  have hf_cont : ContinuousOn f (uIcc 0 t) :=
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' hf' left_mem_uIcc)).congr
      (fun s hs => hf s (by rwa [uIcc_of_le ht] at hs))
  have hg_cont : ContinuousOn g (uIcc 0 t) :=
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' hg' left_mem_uIcc)).congr
      (fun s hs => hg s (by rwa [uIcc_of_le ht] at hs))
  have hprod_int : IntervalIntegrable (fun s => f' s * g s + f s * g' s) volume 0 t :=
    (hf'.mul_continuousOn hg_cont).add (hg'.continuousOn_mul hf_cont)
  have hf_re_cont : ContinuousOn (fun s => (f s).re) (uIcc 0 t) :=
    Complex.continuous_re.comp_continuousOn hf_cont
  have hf_im_cont : ContinuousOn (fun s => (f s).im) (uIcc 0 t) :=
    Complex.continuous_im.comp_continuousOn hf_cont
  have hg_re_cont : ContinuousOn (fun s => (g s).re) (uIcc 0 t) :=
    Complex.continuous_re.comp_continuousOn hg_cont
  have hg_im_cont : ContinuousOn (fun s => (g s).im) (uIcc 0 t) :=
    Complex.continuous_im.comp_continuousOn hg_cont
  have hint_rr : IntervalIntegrable (fun s => (f' s).re * (g s).re + (f s).re * (g' s).re) volume 0 t :=
    (hfre.mul_continuousOn hg_re_cont).add (hgre.continuousOn_mul hf_re_cont)
  have hint_ii : IntervalIntegrable (fun s => (f' s).im * (g s).im + (f s).im * (g' s).im) volume 0 t :=
    (hfim.mul_continuousOn hg_im_cont).add (hgim.continuousOn_mul hf_im_cont)
  have hint_ri : IntervalIntegrable (fun s => (f' s).re * (g s).im + (f s).re * (g' s).im) volume 0 t :=
    (hfre.mul_continuousOn hg_im_cont).add (hgim.continuousOn_mul hf_re_cont)
  have hint_ir : IntervalIntegrable (fun s => (f' s).im * (g s).re + (f s).im * (g' s).re) volume 0 t :=
    (hfim.mul_continuousOn hg_re_cont).add (hgre.continuousOn_mul hf_im_cont)
  apply Complex.ext
  · rw [Complex.add_re]
    have hre_int : (∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s)).re =
        ∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s).re :=
      (Complex.reCLM.intervalIntegral_comp_comm hprod_int).symm
    rw [hre_int]
    simp only [Complex.mul_re, Complex.add_re]
    have heq : (fun s => (f' s).re * (g s).re - (f' s).im * (g s).im +
        ((f s).re * (g' s).re - (f s).im * (g' s).im)) =
        (fun s => ((f' s).re * (g s).re + (f s).re * (g' s).re) -
                  ((f' s).im * (g s).im + (f s).im * (g' s).im)) := by funext s; ring
    rw [heq, intervalIntegral.integral_sub hint_rr hint_ii]
    linarith
  · rw [Complex.add_im]
    have him_int : (∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s)).im =
        ∫ s in (0 : ℝ)..t, (f' s * g s + f s * g' s).im :=
      (Complex.imCLM.intervalIntegral_comp_comm hprod_int).symm
    rw [him_int]
    simp only [Complex.mul_im, Complex.add_im]
    have heq : (fun s => (f' s).re * (g s).im + (f' s).im * (g s).re +
        ((f s).re * (g' s).im + (f s).im * (g' s).re)) =
        (fun s => ((f' s).re * (g s).im + (f s).re * (g' s).im) +
                  ((f' s).im * (g s).re + (f s).im * (g' s).re)) := by funext s; ring
    rw [heq, intervalIntegral.integral_add hint_ri hint_ir]
    linarith

lemma intervalIntegral_matrix_apply {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq κ]
    (A : ℝ → Matrix ι κ ℂ) {u v : ℝ} (hA : IntervalIntegrable A volume u v) (i : ι) (j : κ) :
    (∫ s in u..v, A s) i j = ∫ s in u..v, A s i j := by
  let ev : Matrix ι κ ℂ →L[ℝ] ℂ :=
    ({ toFun := fun M => M i j
       map_add' := fun _ _ => rfl
       map_smul' := fun _ _ => rfl } : Matrix ι κ ℂ →ₗ[ℝ] ℂ).toContinuousLinearMap
  exact (ev.intervalIntegral_comp_comm hA).symm

lemma intervalIntegral_conjTranspose {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : ℝ → Matrix ι ι ℂ) {u v : ℝ} (hA : IntervalIntegrable A volume u v) :
    (∫ s in u..v, A s)ᴴ = ∫ s in u..v, (A s)ᴴ := by
  let starCLM : Matrix ι ι ℂ →L[ℝ] Matrix ι ι ℂ :=
    ({ toFun := fun M => Mᴴ
       map_add' := fun _ _ => Matrix.conjTranspose_add _ _
       map_smul' := fun r M => by
         ext i j; simp [Matrix.conjTranspose_apply, Complex.real_smul] } :
       Matrix ι ι ℂ →ₗ[ℝ] Matrix ι ι ℂ).toContinuousLinearMap
  exact (starCLM.intervalIntegral_comp_comm hA).symm

lemma matrix_aestronglyMeasurable_of_entries {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {μ : Measure ℝ}
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) μ) :
    AEStronglyMeasurable H μ := by
  have hdecomp : H = fun s => ∑ i : ι, ∑ j : ι, H s i j • matrixUnit i j := by
    funext s; ext i' j'
    simp only [Matrix.sum_apply, Matrix.smul_apply, matrixUnit, smul_eq_mul]
    rw [Finset.sum_eq_single i']
    · rw [Finset.sum_eq_single j']
      · simp
      · intro j _ hne; simp [hne.symm]
      · intro h; exact absurd (Finset.mem_univ j') h
    · intro i _ hne
      apply Finset.sum_eq_zero; intro j _; simp [hne.symm]
    · intro h; exact absurd (Finset.mem_univ i') h
  rw [hdecomp]
  refine Finset.aestronglyMeasurable_fun_sum Finset.univ (fun i _ => ?_)
  refine Finset.aestronglyMeasurable_fun_sum Finset.univ (fun j _ => ?_)
  exact (hmeas i j).smul_const _

lemma matrix_intervalIntegrable_of_bounded {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {M T : ℝ} (hT : 0 ≤ T)
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) (volume.restrict (Ici 0)))
    (hbd : ∀ s, 0 ≤ s → ‖H s‖ ≤ M) :
    IntervalIntegrable H volume 0 T := by
  rw [intervalIntegrable_iff_integrableOn_Ioc_of_le hT]
  have hsub : Ioc (0 : ℝ) T ⊆ Ici 0 := fun x hx => le_of_lt hx.1
  have hm : AEStronglyMeasurable H (volume.restrict (Ioc 0 T)) :=
    (matrix_aestronglyMeasurable_of_entries H hmeas).mono_measure (Measure.restrict_mono hsub le_rfl)
  refine IntegrableOn.of_bound measure_Ioc_lt_top hm M ?_
  filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
  exact hbd s (le_of_lt hs.1)

lemma intervalIntegrable_matrix_entry {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq κ]
    (A : ℝ → Matrix ι κ ℂ) {u v : ℝ} (hA : IntervalIntegrable A volume u v) (i : ι) (j : κ) :
    IntervalIntegrable (fun s => A s i j) volume u v := by
  let ev : Matrix ι κ ℂ →L[ℝ] ℂ :=
    ({ toFun := fun M => M i j
       map_add' := fun _ _ => rfl
       map_smul' := fun _ _ => rfl } : Matrix ι κ ℂ →ₗ[ℝ] ℂ).toContinuousLinearMap
  exact clm_intervalIntegrable_comp ev hA

lemma matrix_integral_mul_eq {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A A' B B' : ℝ → Matrix ι ι ℂ} {t : ℝ} (ht : 0 ≤ t)
    (hA' : IntervalIntegrable A' volume 0 t) (hB' : IntervalIntegrable B' volume 0 t)
    (hA : ∀ s ∈ Icc 0 t, A s = A 0 + ∫ u in (0 : ℝ)..s, A' u)
    (hB : ∀ s ∈ Icc 0 t, B s = B 0 + ∫ u in (0 : ℝ)..s, B' u) :
    A t * B t = A 0 * B 0 + ∫ s in (0 : ℝ)..t, (A' s * B s + A s * B' s) := by
  have hA_cont : ContinuousOn A (uIcc 0 t) :=
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' hA' left_mem_uIcc)).congr
      (fun s hs => hA s (by rwa [uIcc_of_le ht] at hs))
  have hB_cont : ContinuousOn B (uIcc 0 t) :=
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' hB' left_mem_uIcc)).congr
      (fun s hs => hB s (by rwa [uIcc_of_le ht] at hs))
  have hprod_int : IntervalIntegrable (fun s => A' s * B s + A s * B' s) volume 0 t :=
    (hA'.mul_continuousOn hB_cont).add (hB'.continuousOn_mul hA_cont)
  ext i k
  rw [Matrix.add_apply, intervalIntegral_matrix_apply _ hprod_int]
  simp only [Matrix.mul_apply, Matrix.add_apply]
  have hterm : ∀ j : ι,
      A t i j * B t j k = A 0 i j * B 0 j k +
        ∫ s in (0 : ℝ)..t, (A' s i j * B s j k + A s i j * B' s j k) := by
    intro j
    apply complex_integral_mul_eq ht
    · exact intervalIntegrable_matrix_entry A' hA' i j
    · exact intervalIntegrable_matrix_entry B' hB' j k
    · intro s hs
      have hsub : IntervalIntegrable A' volume 0 s :=
        hA'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
      have := congrFun (congrFun (hA s hs) i) j
      rwa [Matrix.add_apply, intervalIntegral_matrix_apply _ hsub] at this
    · intro s hs
      have hsub : IntervalIntegrable B' volume 0 s :=
        hB'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
      have := congrFun (congrFun (hB s hs) j) k
      rwa [Matrix.add_apply, intervalIntegral_matrix_apply _ hsub] at this
  have hsum_int : ∀ j : ι,
      IntervalIntegrable (fun s => A' s i j * B s j k + A s i j * B' s j k) volume 0 t := by
    intro j
    have hA'ij := intervalIntegrable_matrix_entry A' hA' i j
    have hB'jk := intervalIntegrable_matrix_entry B' hB' j k
    have hAij_cont : ContinuousOn (fun s => A s i j) (uIcc 0 t) :=
      matrix_entry_continuousOn hA_cont i j
    have hBjk_cont : ContinuousOn (fun s => B s j k) (uIcc 0 t) :=
      matrix_entry_continuousOn hB_cont j k
    exact (hA'ij.mul_continuousOn hBjk_cont).add (hB'jk.continuousOn_mul hAij_cont)
  calc ∑ j : ι, A t i j * B t j k
      = ∑ j : ι, (A 0 i j * B 0 j k +
          ∫ s in (0 : ℝ)..t, (A' s i j * B s j k + A s i j * B' s j k)) :=
        Finset.sum_congr rfl (fun j _ => hterm j)
    _ = (∑ j : ι, A 0 i j * B 0 j k) +
        ∑ j : ι, ∫ s in (0 : ℝ)..t, (A' s i j * B s j k + A s i j * B' s j k) :=
        Finset.sum_add_distrib
    _ = (∑ j : ι, A 0 i j * B 0 j k) +
        ∫ s in (0 : ℝ)..t, ∑ j : ι, (A' s i j * B s j k + A s i j * B' s j k) := by
        rw [intervalIntegral.integral_finsetSum (fun j _ => hsum_int j)]
    _ = (∑ j : ι, A 0 i j * B 0 j k) +
        ∫ s in (0 : ℝ)..t, ((∑ j : ι, A' s i j * B s j k) + ∑ j : ι, A s i j * B' s j k) := by
        congr 1; apply intervalIntegral.integral_congr; intro s _; exact Finset.sum_add_distrib

lemma matrix_integral_mulVec_eq {ι : Type*} [Fintype ι] [DecidableEq ι]
    {A A' : ℝ → Matrix ι ι ℂ} {v v' : ℝ → (ι → ℂ)} {t : ℝ} (ht : 0 ≤ t)
    (hA' : IntervalIntegrable A' volume 0 t)
    (hv' : ∀ j : ι, IntervalIntegrable (fun s => v' s j) volume 0 t)
    (hA : ∀ s ∈ Icc 0 t, A s = A 0 + ∫ u in (0 : ℝ)..s, A' u)
    (hv : ∀ s ∈ Icc 0 t, ∀ j : ι, v s j = v 0 j + ∫ u in (0 : ℝ)..s, v' u j) (i : ι) :
    (A t *ᵥ v t) i = (A 0 *ᵥ v 0) i + ∫ s in (0 : ℝ)..t, (A' s *ᵥ v s + A s *ᵥ v' s) i := by
  have hA_cont : ContinuousOn A (uIcc 0 t) :=
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' hA' left_mem_uIcc)).congr
      (fun s hs => hA s (by rwa [uIcc_of_le ht] at hs))
  have hv_cont : ∀ j : ι, ContinuousOn (fun s => v s j) (uIcc 0 t) := fun j =>
    (continuousOn_const.add (intervalIntegral.continuousOn_primitive_interval' (hv' j) left_mem_uIcc)).congr
      (fun s hs => hv s (by rwa [uIcc_of_le ht] at hs) j)
  simp only [Matrix.mulVec, dotProduct, Pi.add_apply]
  have hterm : ∀ j : ι,
      A t i j * v t j = A 0 i j * v 0 j +
        ∫ s in (0 : ℝ)..t, (A' s i j * v s j + A s i j * v' s j) := by
    intro j
    apply complex_integral_mul_eq ht
    · exact intervalIntegrable_matrix_entry A' hA' i j
    · exact hv' j
    · intro s hs
      have hsub : IntervalIntegrable A' volume 0 s :=
        hA'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
      have := congrFun (congrFun (hA s hs) i) j
      rwa [Matrix.add_apply, intervalIntegral_matrix_apply _ hsub] at this
    · intro s hs; exact hv s hs j
  have hsum_int : ∀ j : ι,
      IntervalIntegrable (fun s => A' s i j * v s j + A s i j * v' s j) volume 0 t := by
    intro j
    have hA'ij := intervalIntegrable_matrix_entry A' hA' i j
    have hAij_cont : ContinuousOn (fun s => A s i j) (uIcc 0 t) :=
      matrix_entry_continuousOn hA_cont i j
    exact (hA'ij.mul_continuousOn (hv_cont j)).add ((hv' j).continuousOn_mul hAij_cont)
  calc ∑ j : ι, A t i j * v t j
      = ∑ j : ι, (A 0 i j * v 0 j + ∫ s in (0 : ℝ)..t, (A' s i j * v s j + A s i j * v' s j)) :=
        Finset.sum_congr rfl (fun j _ => hterm j)
    _ = (∑ j : ι, A 0 i j * v 0 j) +
        ∑ j : ι, ∫ s in (0 : ℝ)..t, (A' s i j * v s j + A s i j * v' s j) :=
        Finset.sum_add_distrib
    _ = (∑ j : ι, A 0 i j * v 0 j) +
        ∫ s in (0 : ℝ)..t, ∑ j : ι, (A' s i j * v s j + A s i j * v' s j) := by
        rw [intervalIntegral.integral_finsetSum (fun j _ => hsum_int j)]
    _ = (∑ j : ι, A 0 i j * v 0 j) +
        ∫ s in (0 : ℝ)..t, ((∑ j : ι, A' s i j * v s j) + ∑ j : ι, A s i j * v' s j) := by
        congr 1; apply intervalIntegral.integral_congr; intro s _; exact Finset.sum_add_distrib

/-! ### Part 4: Picard propagator for bounded measurable Hermitian Hamiltonians -/

def picardIter {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) : ℕ → ℝ → Matrix ι ι ℂ
  | 0, _ => 1
  | k + 1, t => ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * picardIter H k s

lemma picardIter_bound_and_cont {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {M : ℝ} (hM : 0 ≤ M)
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) (volume.restrict (Ici 0)))
    (hbd : ∀ s, 0 ≤ s → ‖H s‖ ≤ M) :
    ∀ k : ℕ, ContinuousOn (picardIter H k) (Ici 0) ∧
      ∀ t, 0 ≤ t → ‖picardIter H k t‖ ≤ (M * t) ^ k / (Nat.factorial k : ℝ) := by
  have hH_int : ∀ T, 0 ≤ T → IntervalIntegrable (fun s => (-Complex.I) • H s) volume 0 T := by
    intro T hT
    exact intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded H hT hmeas hbd)
  intro k
  induction k with
  | zero =>
    refine ⟨continuousOn_const, fun t _ => ?_⟩
    simp only [picardIter, pow_zero, Nat.factorial_zero, Nat.cast_one, div_one]
    by_cases hne : Nonempty ι
    · exact le_of_eq norm_one
    · have : Subsingleton (Matrix ι ι ℂ) := ⟨fun a b => by ext i; exact False.elim (hne ⟨i⟩)⟩
      rw [Subsingleton.elim (1 : Matrix ι ι ℂ) 0, norm_zero]; exact zero_le_one
  | succ k ih =>
    rcases ih with ⟨hcont, hnorm⟩
    have hint : ∀ T, 0 ≤ T →
        IntervalIntegrable (fun s => ((-Complex.I) • H s) * picardIter H k s) volume 0 T := by
      intro T hT
      have hcont_u : ContinuousOn (picardIter H k) (uIcc 0 T) :=
        hcont.mono (by rw [uIcc_of_le hT]; exact fun s hs => hs.1)
      exact (hH_int T hT).mul_continuousOn hcont_u
    constructor
    · intro t ht
      have ht0 : (0 : ℝ) ≤ t := ht
      have hT : 0 ≤ t + 1 := by linarith
      have hc := intervalIntegral.continuousOn_primitive_interval' (hint (t + 1) hT) left_mem_uIcc
      have hnhds : Ici 0 ∩ Iio (t + 1) ∈ nhdsWithin t (Ici 0) :=
        inter_mem_nhdsWithin _ (isOpen_Iio.mem_nhds (show t < t + 1 by linarith))
      have hsub : Ici 0 ∩ Iio (t + 1) ⊆ uIcc 0 (t + 1) := by
        rw [uIcc_of_le hT]; intro x hx; exact ⟨hx.1, le_of_lt hx.2⟩
      have hmem : t ∈ Ici 0 ∩ Iio (t + 1) := ⟨ht0, show t < t + 1 by linarith⟩
      exact ((hc t (hsub hmem)).mono hsub).mono_of_mem_nhdsWithin hnhds
    · intro t ht
      simp only [picardIter]
      calc ‖∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * picardIter H k s‖
          ≤ ∫ s in (0 : ℝ)..t, ‖((-Complex.I) • H s) * picardIter H k s‖ :=
            intervalIntegral.norm_integral_le_integral_norm ht
        _ ≤ ∫ s in (0 : ℝ)..t, M * ((M * s) ^ k / (Nat.factorial k : ℝ)) := by
            apply intervalIntegral.integral_mono_on ht
            · exact (hint t ht).norm
            · apply ContinuousOn.intervalIntegrable; fun_prop
            · intro s hs
              calc ‖((-Complex.I) • H s) * picardIter H k s‖
                  ≤ ‖(-Complex.I) • H s‖ * ‖picardIter H k s‖ := norm_mul_le _ _
                _ = ‖H s‖ * ‖picardIter H k s‖ := by rw [norm_smul]; simp
                _ ≤ M * ((M * s) ^ k / (Nat.factorial k : ℝ)) :=
                    mul_le_mul (hbd s hs.1) (hnorm s hs.1) (norm_nonneg _) hM
        _ = (M * t) ^ (k + 1) / (Nat.factorial (k + 1) : ℝ) := by
            have hderiv : ∀ s ∈ uIcc 0 t,
                HasDerivAt (fun x => (M * x) ^ (k + 1) / (Nat.factorial (k + 1) : ℝ))
                  (M * ((M * s) ^ k / (Nat.factorial k : ℝ))) s := by
              intro s _
              have h1 : HasDerivAt (fun x => M * x) M s := by
                simpa using (hasDerivAt_id s).const_mul M
              have h2 := (h1.pow (k + 1)).div_const (Nat.factorial (k + 1) : ℝ)
              convert h2 using 1
              rw [Nat.add_sub_cancel, Nat.factorial_succ, Nat.cast_mul, Nat.cast_add, Nat.cast_one]
              have hne1 : ((k : ℝ) + 1) ≠ 0 := by positivity
              have hne2 : (Nat.factorial k : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero k)
              field_simp [hne1, hne2]
            rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
              (by apply ContinuousOn.intervalIntegrable; fun_prop)]
            simp

/-- The unitary propagator solving `U t = 1 + ∫_0^t (-i H s) * U s`. -/
def picardPropagator {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) (t : ℝ) : Matrix ι ι ℂ :=
  ∑' k : ℕ, picardIter H k t

lemma picardPropagator_cont {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {M : ℝ} (hM : 0 ≤ M)
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) (volume.restrict (Ici 0)))
    (hbd : ∀ s, 0 ≤ s → ‖H s‖ ≤ M) :
    ContinuousOn (picardPropagator H) (Ici 0) := by
  have hiter := picardIter_bound_and_cont H hM hmeas hbd
  intro t ht
  have ht0 : (0 : ℝ) ≤ t := ht
  have hT : 0 ≤ t + 1 := by linarith
  have hcIcc : ContinuousOn (picardPropagator H) (Icc 0 (t + 1)) := by
    refine continuousOn_tsum (u := fun k => (M * (t + 1)) ^ k / (Nat.factorial k : ℝ))
      (fun k => (hiter k).1.mono (fun s hs => hs.1))
      (Real.summable_pow_div_factorial (M * (t + 1))) (fun k s hs => ?_)
    calc ‖picardIter H k s‖ ≤ (M * s) ^ k / (Nat.factorial k : ℝ) := (hiter k).2 s hs.1
      _ ≤ (M * (t + 1)) ^ k / (Nat.factorial k : ℝ) := by
          apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
          exact pow_le_pow_left₀ (mul_nonneg hM hs.1) (mul_le_mul_of_nonneg_left hs.2 hM) k
  have hnhds : Ici 0 ∩ Iio (t + 1) ∈ nhdsWithin t (Ici 0) :=
    inter_mem_nhdsWithin _ (isOpen_Iio.mem_nhds (show t < t + 1 by linarith))
  have hsub : Ici 0 ∩ Iio (t + 1) ⊆ Icc 0 (t + 1) := fun x hx => ⟨hx.1, le_of_lt hx.2⟩
  have hmem : t ∈ Ici 0 ∩ Iio (t + 1) := ⟨ht0, show t < t + 1 by linarith⟩
  exact ((hcIcc t (hsub hmem)).mono hsub).mono_of_mem_nhdsWithin hnhds

lemma picardPropagator_integral_eq {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {M : ℝ} (hM : 0 ≤ M)
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) (volume.restrict (Ici 0)))
    (hbd : ∀ s, 0 ≤ s → ‖H s‖ ≤ M) {t : ℝ} (ht : 0 ≤ t) :
    picardPropagator H t = 1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * picardPropagator H s := by
  set U := picardPropagator H
  have hiter := picardIter_bound_and_cont H hM hmeas hbd
  have hcontU := picardPropagator_cont H hM hmeas hbd
  have hH_int : IntervalIntegrable (fun s => (-Complex.I) • H s) volume 0 t :=
    intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded H ht hmeas hbd)
  have hU_int : IntervalIntegrable (fun s => ((-Complex.I) • H s) * U s) volume 0 t :=
    hH_int.mul_continuousOn (hcontU.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
  have hsummable_M : Summable (fun k : ℕ => (M * t) ^ k / (Nat.factorial k : ℝ)) :=
    Real.summable_pow_div_factorial (M * t)
  have hbound_Icc : ∀ k : ℕ, ∀ s ∈ Icc (0 : ℝ) t,
      ‖picardIter H k s‖ ≤ (M * t) ^ k / (Nat.factorial k : ℝ) := by
    intro k s hs
    calc ‖picardIter H k s‖ ≤ (M * s) ^ k / (Nat.factorial k : ℝ) := (hiter k).2 s hs.1
      _ ≤ (M * t) ^ k / (Nat.factorial k : ℝ) := by
          apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
          exact pow_le_pow_left₀ (mul_nonneg hM hs.1) (mul_le_mul_of_nonneg_left hs.2 hM) k
  have hsum_t : Summable (fun k : ℕ => picardIter H k t) :=
    Summable.of_norm_bounded hsummable_M (fun k => (hiter k).2 t ht)
  have hpart_eq : ∀ N : ℕ,
      ∑ k ∈ Finset.range (N + 1), picardIter H k t =
      1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * (∑ k ∈ Finset.range N, picardIter H k s) := by
    intro N
    rw [Finset.sum_range_succ']
    simp only [picardIter, add_comm]
    congr 1
    have hterm_int : ∀ k ∈ Finset.range N,
        IntervalIntegrable (fun s => ((-Complex.I) • H s) * picardIter H k s) volume 0 t :=
      fun k _ => hH_int.mul_continuousOn
        ((hiter k).1.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
    rw [← intervalIntegral.integral_finsetSum hterm_int]
    apply intervalIntegral.integral_congr; intro s _
    dsimp only
    rw [Finset.mul_sum]
  have hlim_lhs : Filter.Tendsto (fun N : ℕ => ∑ k ∈ Finset.range (N + 1), picardIter H k t)
      Filter.atTop (nhds (U t)) :=
    (hsum_t.hasSum.tendsto_sum_nat).comp (Filter.tendsto_add_atTop_nat 1)
  have hlim_rhs : Filter.Tendsto
      (fun N : ℕ => 1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) *
        (∑ k ∈ Finset.range N, picardIter H k s))
      Filter.atTop (nhds (1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * U s)) := by
    apply Filter.Tendsto.const_add
    rw [Metric.tendsto_atTop]
    intro ε hε
    have htail_lim : Filter.Tendsto
        (fun N : ℕ => ∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ))
        Filter.atTop (nhds 0) := by
      have h := hsummable_M.hasSum.tendsto_sum_nat
      have hsub : Filter.Tendsto
          (fun N : ℕ => (∑' k : ℕ, (M * t) ^ k / (Nat.factorial k : ℝ)) -
            ∑ k ∈ Finset.range N, (M * t) ^ k / (Nat.factorial k : ℝ))
          Filter.atTop (nhds 0) := by
        simpa [sub_self] using
          (tendsto_const_nhds (x := ∑' k : ℕ, (M * t) ^ k / (Nat.factorial k : ℝ))).sub h
      refine hsub.congr (fun N => ?_)
      have hsplit := hsummable_M.sum_add_tsum_nat_add N
      linarith
    have hpos : 0 < ε / (M * t + 1) := div_pos hε (by positivity)
    obtain ⟨N₀, hN₀⟩ := (Metric.tendsto_atTop.mp htail_lim) (ε / (M * t + 1)) hpos
    refine ⟨N₀, fun N hN => ?_⟩
    rw [dist_eq_norm]
    have hintN : IntervalIntegrable (fun s => ((-Complex.I) • H s) *
        (∑ k ∈ Finset.range N, picardIter H k s)) volume 0 t := by
      have hcontN : ContinuousOn (fun s => ∑ k ∈ Finset.range N, picardIter H k s) (uIcc 0 t) :=
        continuousOn_finsetSum _ (fun k _ =>
          (hiter k).1.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
      exact hH_int.mul_continuousOn hcontN
    rw [← intervalIntegral.integral_sub hintN hU_int]
    have hdiff_le : ∀ s ∈ Icc (0 : ℝ) t,
        ‖((∑ k ∈ Finset.range N, picardIter H k s) - U s)‖ ≤
        ∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ) := by
      intro s hs
      have hsum_s : Summable (fun k : ℕ => picardIter H k s) :=
        Summable.of_norm_bounded hsummable_M (fun k => hbound_Icc k s hs)
      have hsub_eq : (∑ k ∈ Finset.range N, picardIter H k s) - U s =
          -(∑' k : ℕ, picardIter H (k + N) s) := by
        have hsp := hsum_s.sum_add_tsum_nat_add N
        change (∑ k ∈ Finset.range N, picardIter H k s) - (∑' k, picardIter H k s) = _
        rw [← hsp]; abel
      rw [hsub_eq, norm_neg]
      have hsum_shift : Summable (fun k : ℕ => (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ)) :=
        hsummable_M.comp_injective (add_left_injective N)
      exact (norm_tsum_le_tsum_norm (hsum_s.comp_injective (add_left_injective N)).norm).trans
        (Summable.tsum_le_tsum (fun k => hbound_Icc (k + N) s hs)
          (hsum_s.comp_injective (add_left_injective N)).norm hsum_shift)
    calc ‖∫ s in (0 : ℝ)..t, (((-Complex.I) • H s) * (∑ k ∈ Finset.range N, picardIter H k s) -
            ((-Complex.I) • H s) * U s)‖
        ≤ ∫ s in (0 : ℝ)..t, ‖((-Complex.I) • H s) * (∑ k ∈ Finset.range N, picardIter H k s) -
            ((-Complex.I) • H s) * U s‖ :=
          intervalIntegral.norm_integral_le_integral_norm ht
      _ ≤ ∫ _s in (0 : ℝ)..t, M * (∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ)) := by
          apply intervalIntegral.integral_mono_on ht (hintN.sub hU_int).norm intervalIntegrable_const
          intro s hs
          rw [← mul_sub]
          calc ‖((-Complex.I) • H s) * ((∑ k ∈ Finset.range N, picardIter H k s) - U s)‖
              ≤ ‖(-Complex.I) • H s‖ * ‖(∑ k ∈ Finset.range N, picardIter H k s) - U s‖ :=
                norm_mul_le _ _
            _ = ‖H s‖ * ‖(∑ k ∈ Finset.range N, picardIter H k s) - U s‖ := by rw [norm_smul]; simp
            _ ≤ M * (∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ)) :=
                mul_le_mul (hbd s hs.1) (hdiff_le s hs) (norm_nonneg _) hM
      _ = M * t * (∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ)) := by
          rw [intervalIntegral.integral_const, smul_eq_mul]; ring
      _ < ε := by
          have htail_lt : ∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ) < ε / (M * t + 1) := by
            have hd := hN₀ N hN
            rw [Real.dist_eq, sub_zero, abs_of_nonneg (tsum_nonneg (fun k => by positivity))] at hd
            exact hd
          have htail_nn : 0 ≤ ∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ) :=
            tsum_nonneg (fun k => by positivity)
          have hMt1 : 0 < M * t + 1 := by positivity
          calc M * t * (∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ))
              ≤ (M * t + 1) * (∑' k : ℕ, (M * t) ^ (k + N) / (Nat.factorial (k + N) : ℝ)) := by nlinarith
            _ < (M * t + 1) * (ε / (M * t + 1)) := mul_lt_mul_of_pos_left htail_lt hMt1
            _ = ε := mul_div_cancel₀ ε hMt1.ne'
  have hlim_rhs' : Filter.Tendsto (fun N : ℕ => ∑ k ∈ Finset.range (N + 1), picardIter H k t)
      Filter.atTop (nhds (1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * U s)) :=
    hlim_rhs.congr (fun N => (hpart_eq N).symm)
  exact tendsto_nhds_unique hlim_lhs hlim_rhs'

lemma picardPropagator_spec {ι : Type*} [Fintype ι] [DecidableEq ι]
    (H : ℝ → Matrix ι ι ℂ) {M : ℝ} (hM : 0 ≤ M)
    (hHerm : ∀ s, 0 ≤ s → (H s).IsHermitian)
    (hmeas : ∀ i j, AEStronglyMeasurable (fun s => H s i j) (volume.restrict (Ici 0)))
    (hbd : ∀ s, 0 ≤ s → ‖H s‖ ≤ M) :
    let U := picardPropagator H
    ContinuousOn U (Ici 0) ∧
    (∀ t, 0 ≤ t → U t = 1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * U s) ∧
    (∀ t, 0 ≤ t → (U t)ᴴ * U t = 1 ∧ U t * (U t)ᴴ = 1) ∧
    (∀ t, 0 ≤ t → ‖U t‖ ≤ 1) := by
  intro U
  have hcontU := picardPropagator_cont H hM hmeas hbd
  have hint_eq : ∀ t, 0 ≤ t → U t = 1 + ∫ s in (0 : ℝ)..t, ((-Complex.I) • H s) * U s :=
    fun t ht => picardPropagator_integral_eq H hM hmeas hbd ht
  have hU0 : U 0 = 1 := by have := hint_eq 0 le_rfl; simpa using this
  have hunit : ∀ t, 0 ≤ t → (U t)ᴴ * U t = 1 ∧ U t * (U t)ᴴ = 1 := by
    intro t ht
    have hH_int : IntervalIntegrable (fun s => (-Complex.I) • H s) volume 0 t :=
      intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded H ht hmeas hbd)
    have hU' : IntervalIntegrable (fun s => ((-Complex.I) • H s) * U s) volume 0 t :=
      hH_int.mul_continuousOn (hcontU.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
    have hUH' : IntervalIntegrable (fun s => (U s)ᴴ * (Complex.I • H s)) volume 0 t := by
      let starCLM : Matrix ι ι ℂ →L[ℝ] Matrix ι ι ℂ :=
        ({ toFun := fun M => Mᴴ
           map_add' := fun _ _ => Matrix.conjTranspose_add _ _
           map_smul' := fun r M => by
             ext i j; simp [Matrix.conjTranspose_apply, Complex.real_smul] } :
           Matrix ι ι ℂ →ₗ[ℝ] Matrix ι ι ℂ).toContinuousLinearMap
      refine (clm_intervalIntegrable_comp starCLM hU').congr_ae ?_
      filter_upwards [ae_restrict_mem measurableSet_uIoc] with s hs
      have hs0 : 0 ≤ s := by rw [uIoc_of_le ht] at hs; exact le_of_lt hs.1
      change (((-Complex.I) • H s) * U s)ᴴ = (U s)ᴴ * (Complex.I • H s)
      rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hHerm s hs0).eq]
      simp [Matrix.mul_smul, Matrix.smul_mul]
    have hprod := matrix_integral_mul_eq (A := fun s => (U s)ᴴ) (B := U) ht hUH' hU'
      (fun s hs => by
        have hsub : IntervalIntegrable (fun u => ((-Complex.I) • H u) * U u) volume 0 s :=
          hU'.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
        have heq := congrArg Matrix.conjTranspose (hint_eq s hs.1)
        rw [Matrix.conjTranspose_add, Matrix.conjTranspose_one,
          intervalIntegral_conjTranspose _ hsub] at heq
        rw [hU0, Matrix.conjTranspose_one, heq]
        congr 1
        apply intervalIntegral.integral_congr; intro u hu
        dsimp only
        have hu0 : 0 ≤ u := by rw [uIcc_of_le hs.1] at hu; exact hu.1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hHerm u hu0).eq]
        simp)
      (fun s hs => by rw [hU0]; exact hint_eq s hs.1)
    have hzero : ∫ s in (0 : ℝ)..t,
        ((U s)ᴴ * (Complex.I • H s) * U s + (U s)ᴴ * (((-Complex.I) • H s) * U s)) = 0 := by
      have h0 : ∀ s, (U s)ᴴ * (Complex.I • H s) * U s + (U s)ᴴ * (((-Complex.I) • H s) * U s) = 0 := by
        intro s
        simp [Matrix.mul_assoc]
      simp_rw [h0]; simp
    rw [hU0, Matrix.conjTranspose_one, one_mul, hzero, add_zero] at hprod
    exact ⟨hprod, mul_eq_one_comm.mp hprod⟩
  have hnormU : ∀ t, 0 ≤ t → ‖U t‖ ≤ 1 := by
    intro t ht
    have h1 : ‖(U t)ᴴ * U t‖ = ‖U t‖ * ‖U t‖ := Matrix.l2_opNorm_conjTranspose_mul_self (U t)
    rw [(hunit t ht).1] at h1
    have hnorm1 : ‖(1 : Matrix ι ι ℂ)‖ ≤ 1 := by
      by_cases hne : Nonempty ι
      · exact le_of_eq norm_one
      · have : Subsingleton (Matrix ι ι ℂ) := ⟨fun a b => by ext i; exact False.elim (hne ⟨i⟩)⟩
        rw [Subsingleton.elim (1 : Matrix ι ι ℂ) 0, norm_zero]; exact zero_le_one
    nlinarith [norm_nonneg (U t)]
  exact ⟨hcontU, hint_eq, hunit, hnormU⟩

/-! ### Part 5: `staticState` satisfies `DrivenEvolution` -/

lemma staticState_drivenEvolution {d n r : ℕ} (h : LocalTerms d n)
    (hh : BoundedInteraction r h) (ψ₀ : State d n) :
    DrivenEvolution r (fun _ => h) ψ₀ (staticState h ψ₀) where
  local_at := fun _ _ => hh
  terms_measurable := fun _ _ _ => aestronglyMeasurable_const
  state_continuous := fun a => by
    let A : Matrix (Configurations d n) (Configurations d n) ℂ := (-Complex.I) • hamiltonian h
    have hexp_eq : ∀ s : ℝ,
        NormedSpace.exp ((-Complex.I * (s : ℂ)) • hamiltonian h) = NormedSpace.exp (s • A) := by
      intro s; congr 1; ext x y
      simp only [A, Matrix.smul_apply, smul_eq_mul, Complex.real_smul]; ring
    have hcont_exp : Continuous (fun s : ℝ => NormedSpace.exp (s • A)) :=
      (differentiable_exp_smul_const ℝ A).continuous
    have hcont_vec : Continuous (fun s : ℝ => staticState h ψ₀ s a) := by
      unfold staticState
      simp_rw [hexp_eq]
      simp only [Matrix.mulVec, dotProduct]
      exact continuous_finsetSum _ (fun b _ =>
        ((continuous_apply b |>.comp (continuous_apply a)).comp hcont_exp).mul continuous_const)
    exact hcont_vec.continuousOn
  integral_equation := fun t _ a => by
    let A : Matrix (Configurations d n) (Configurations d n) ℂ := (-Complex.I) • hamiltonian h
    have hexp_eq : ∀ s : ℝ,
        NormedSpace.exp ((-Complex.I * (s : ℂ)) • hamiltonian h) = NormedSpace.exp (s • A) := by
      intro s; congr 1; ext x y
      simp only [A, Matrix.smul_apply, smul_eq_mul, Complex.real_smul]; ring
    let ev : Matrix (Configurations d n) (Configurations d n) ℂ →L[ℝ] ℂ :=
      ({ toFun := fun M => (M *ᵥ ψ₀) a
         map_add' := fun M₁ M₂ => by simp [Matrix.add_mulVec]
         map_smul' := fun r M => by
           simp only [Matrix.smul_mulVec, Pi.smul_apply, RingHom.id_apply, Complex.real_smul,
             smul_eq_mul] } :
        Matrix (Configurations d n) (Configurations d n) ℂ →ₗ[ℝ] ℂ).toContinuousLinearMap
    have hderiv : ∀ s ∈ uIcc (0 : ℝ) t,
        HasDerivAt (fun u : ℝ => staticState h ψ₀ u a)
          (-Complex.I * (hamiltonian h *ᵥ staticState h ψ₀ s) a) s := by
      intro s _
      have hd1 : HasDerivAt (fun u : ℝ => NormedSpace.exp (u • A))
          (A * NormedSpace.exp (s • A)) s :=
        hasDerivAt_exp_smul_const' A s
      have hd2 : HasDerivAt (fun u : ℝ => ev (NormedSpace.exp (u • A)))
          (ev (A * NormedSpace.exp (s • A))) s :=
        ev.hasFDerivAt.comp_hasDerivAt s hd1
      have hfun : (fun u : ℝ => ev (NormedSpace.exp (u • A))) =
          (fun u : ℝ => staticState h ψ₀ u a) := by
        funext u
        simp only [ev, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk, AddHom.coe_mk,
          staticState, hexp_eq]
      rw [hfun] at hd2
      convert hd2 using 1
      simp only [ev, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk, AddHom.coe_mk,
        staticState, hexp_eq, A, Matrix.smul_mulVec, Matrix.mulVec_mulVec, Pi.smul_apply,
        smul_eq_mul, Matrix.smul_mul]
    have hcont : Continuous (fun s : ℝ => -Complex.I * (hamiltonian h *ᵥ staticState h ψ₀ s) a) := by
      have hcont_exp : Continuous (fun s : ℝ => NormedSpace.exp (s • A)) :=
        (differentiable_exp_smul_const ℝ A).continuous
      have hcont_st : ∀ b, Continuous (fun s : ℝ => staticState h ψ₀ s b) := fun b => by
        simp only [staticState, hexp_eq, Matrix.mulVec, dotProduct]
        exact continuous_finsetSum _ (fun c _ =>
          ((continuous_apply c |>.comp (continuous_apply b)).comp hcont_exp).mul continuous_const)
      simp only [Matrix.mulVec, dotProduct]
      exact continuous_const.mul (continuous_finsetSum _ (fun b _ => continuous_const.mul (hcont_st b)))
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv (hcont.intervalIntegrable 0 t)
    have h0 : staticState h ψ₀ 0 a = ψ₀ a := by
      simp [staticState, NormedSpace.exp_zero]
    rw [hftc, h0]
    ring

/-! ### Part 6: Disjoint block propagator `U₀`, norm conservation, and `r = 0` -/

lemma isHermitian_finset_sum {ι κ : Type*} [Fintype ι] [DecidableEq ι]
    (s : Finset κ) (f : κ → Matrix ι ι ℂ) (hf : ∀ k ∈ s, (f k).IsHermitian) :
    (∑ k ∈ s, f k).IsHermitian := by
  classical
  induction s using Finset.induction with
  | empty => simp [Matrix.isHermitian_zero]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add
      (ih (fun k hk => hf k (Finset.mem_insert_of_mem hk)))

def blockHamiltonian {d n : ℕ} (h : LocalTerms d n) (B : Finset (Fin n)) :
    Matrix (B → Fin d) (B → Fin d) ℂ :=
  ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => X ⊆ B),
    if hXB : X ⊆ B then liftLocal hXB (h X) else 0

lemma embedTerm_blockHamiltonian {d n : ℕ} (h : LocalTerms d n) (B : Finset (Fin n)) :
    embedTerm B (blockHamiltonian h B) =
      ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => X ⊆ B), embedTerm X (h X) := by
  classical
  unfold blockHamiltonian
  rw [embedTerm_sum]
  apply Finset.sum_congr rfl; intro X hX
  have hXB : X ⊆ B := (Finset.mem_filter.mp hX).2
  rw [dif_pos hXB, embedTerm_liftLocal]

lemma blockHamiltonian_hermitian {d n r : ℕ} {h : LocalTerms d n}
    (hh : BoundedInteraction r h) (B : Finset (Fin n)) :
    (blockHamiltonian h B).IsHermitian := by
  classical
  unfold blockHamiltonian
  refine isHermitian_finset_sum _ _ (fun X hX => ?_)
  have hXB : X ⊆ B := (Finset.mem_filter.mp hX).2
  rw [dif_pos hXB]
  exact liftLocal_hermitian hXB (hh.hermitian X)

lemma norm_liftLocal_le {d n : ℕ} {X B : Finset (Fin n)} (hXB : X ⊆ B)
    (K : Matrix (X → Fin d) (X → Fin d) ℂ) :
    ‖liftLocal hXB K‖ ≤ ‖K‖ := by
  classical
  rw [← Matrix.l2_opNorm_toEuclideanCLM]
  refine ContinuousLinearMap.opNorm_le_bound _ (norm_nonneg K) (fun v => ?_)
  refine (sq_le_sq₀ (norm_nonneg _) (mul_nonneg (norm_nonneg K) (norm_nonneg v))).mp ?_
  rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
  simp only [Matrix.ofLp_toEuclideanCLM]
  let e : (B → Fin d) ≃ (X → Fin d) × ({j : B // j.val ∉ X} → Fin d) :=
    { toFun := fun x => (fun j => x ⟨j.val, hXB j.prop⟩, fun j => x j.val)
      invFun := fun p j => if hj : j.val ∈ X then p.1 ⟨j.val, hj⟩ else p.2 ⟨j, hj⟩
      left_inv := fun x => by funext j; by_cases hj : j.val ∈ X <;> simp [hj]
      right_inv := fun p => by
        rcases p with ⟨p1, p2⟩; ext j
        · simp [j.prop]
        · simp [j.prop] }
  have hslice : ∀ (u : X → Fin d) (w : {j : B // j.val ∉ X} → Fin d),
      (liftLocal hXB K *ᵥ v.ofLp) (e.symm (u, w)) =
        (K *ᵥ (fun u' => v.ofLp (e.symm (u', w)))) u := by
    intro u w
    simp only [Matrix.mulVec, dotProduct, liftLocal]
    rw [Fintype.sum_equiv e _ (fun p =>
      (if ∀ j : B, j.val ∉ X → e.symm (u, w) j = e.symm p j then
        K (fun j => e.symm (u, w) ⟨j.val, hXB j.prop⟩)
          (fun j => e.symm p ⟨j.val, hXB j.prop⟩) else 0) * v.ofLp (e.symm p))
      (fun x => by simp)]
    rw [Fintype.sum_prod_type]
    apply Finset.sum_congr rfl; intro u' _
    rw [Finset.sum_eq_single w]
    · have hcond : ∀ j : B, j.val ∉ X → e.symm (u, w) j = e.symm (u', w) j := fun j hj => by
        simp [e, hj]
      rw [ite_eq_left_iff.mpr (fun hn => absurd hcond hn)]
      have hu1 : (fun j : X => e.symm (u, w) ⟨j.val, hXB j.prop⟩) = u := by
        funext j; simp [e, j.prop]
      have hu2 : (fun j : X => e.symm (u', w) ⟨j.val, hXB j.prop⟩) = u' := by
        funext j; simp [e, j.prop]
      rw [hu1, hu2]
    · intro w' _ hne
      have hnot : ¬ (∀ j : B, j.val ∉ X → e.symm (u, w) j = e.symm (u', w') j) := by
        intro h; apply hne; funext j
        have := h j.val j.prop
        simpa [e, j.prop] using this.symm
      rw [ite_eq_right_iff.mpr (fun h => absurd h hnot), zero_mul]
    · intro h; exact absurd (Finset.mem_univ w) h
  have hlhs :
      ∑ x : B → Fin d, ‖(liftLocal hXB K *ᵥ v.ofLp) x‖ ^ 2 =
      ∑ w : {j : B // j.val ∉ X} → Fin d,
        ∑ u : X → Fin d, ‖(K *ᵥ (fun u' => v.ofLp (e.symm (u', w)))) u‖ ^ 2 := by
    rw [Fintype.sum_equiv e _ (fun p => ‖(liftLocal hXB K *ᵥ v.ofLp) (e.symm p)‖ ^ 2)
      (fun x => by simp), Fintype.sum_prod_type, Finset.sum_comm]
    apply Finset.sum_congr rfl; intro w _; apply Finset.sum_congr rfl; intro u _
    rw [hslice u w]
  have hrhs :
      ∑ x : B → Fin d, ‖v.ofLp x‖ ^ 2 =
      ∑ w : {j : B // j.val ∉ X} → Fin d,
        ∑ u : X → Fin d, ‖v.ofLp (e.symm (u, w))‖ ^ 2 := by
    rw [Fintype.sum_equiv e _ (fun p => ‖v.ofLp (e.symm p)‖ ^ 2) (fun x => by simp),
      Fintype.sum_prod_type, Finset.sum_comm]
  rw [hlhs, hrhs, Finset.mul_sum]
  apply Finset.sum_le_sum; intro w _
  let vw : EuclideanSpace ℂ (X → Fin d) := WithLp.toLp 2 (fun u' => v.ofLp (e.symm (u', w)))
  have hsq : ‖(EuclideanSpace.equiv (X → Fin d) ℂ).symm (K *ᵥ vw.ofLp)‖ ^ 2 ≤ (‖K‖ * ‖vw‖) ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) (Matrix.l2_opNorm_mulVec K vw) 2
  rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq] at hsq
  simpa [vw] using hsq

lemma norm_blockHamiltonian_le {d n r : ℕ} {h : LocalTerms d n}
    (hh : BoundedInteraction r h) (B : Finset (Fin n)) :
    ‖blockHamiltonian h B‖ ≤ (n : ℝ) := by
  classical
  unfold blockHamiltonian
  calc ‖∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => X ⊆ B),
          if hXB : X ⊆ B then liftLocal hXB (h X) else 0‖
      ≤ ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => X ⊆ B),
          ‖if hXB : X ⊆ B then liftLocal hXB (h X) else 0‖ := norm_sum_le _ _
    _ ≤ ∑ X : Finset (Fin n), ‖h X‖ := by
        calc _ ≤ ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => X ⊆ B), ‖h X‖ := by
              apply Finset.sum_le_sum; intro X hX
              have hXB : X ⊆ B := (Finset.mem_filter.mp hX).2
              rw [dif_pos hXB]; exact norm_liftLocal_le hXB (h X)
          _ ≤ ∑ X : Finset (Fin n), ‖h X‖ :=
              Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun _ _ _ => norm_nonneg _)
    _ ≤ ∑ j : Fin n, ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => j ∈ X), ‖h X‖ := by
        have hswap :
            ∑ j : Fin n, ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin n) => j ∈ X), ‖h X‖ =
            ∑ X : Finset (Fin n), (X.card : ℝ) * ‖h X‖ := by
          simp_rw [Finset.sum_filter]
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro X _
          rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
          congr 2; congr 1; ext j; simp
        rw [hswap]
        apply Finset.sum_le_sum; intro X _
        by_cases hX0 : X = ∅
        · rw [hX0, hh.empty, norm_zero, mul_zero]
        · have hcard : (1 : ℝ) ≤ (X.card : ℝ) := by
            exact_mod_cast (Finset.nonempty_iff_ne_empty.mpr hX0).card_pos
          nlinarith [norm_nonneg (h X)]
    _ ≤ ∑ _j : Fin n, (1 : ℝ) := Finset.sum_le_sum (fun j _ => hh.strength j)
    _ = (n : ℝ) := by simp

lemma blockHamiltonian_measurable {d n r : ℕ} {h : ℝ → LocalTerms d n}
    {ψ₀ : State d n} {ψ : ℝ → State d n} (hev : DrivenEvolution r h ψ₀ ψ)
    (B : Finset (Fin n)) (a b : B → Fin d) :
    AEStronglyMeasurable (fun s => blockHamiltonian (h s) B a b) (volume.restrict (Ici 0)) := by
  classical
  unfold blockHamiltonian
  simp only [Matrix.sum_apply]
  refine Finset.aestronglyMeasurable_fun_sum _ (fun X hX => ?_)
  have hXB : X ⊆ B := (Finset.mem_filter.mp hX).2
  have hterm : (fun s => (if hXB' : X ⊆ B then liftLocal hXB' (h s X) else 0) a b) =
      (fun s => liftLocal hXB (h s X) a b) := by
    funext s; rw [dif_pos hXB]
  rw [hterm]
  simp only [liftLocal]
  by_cases hcond : ∀ j : B, j.val ∉ X → a j = b j
  · simp only [ite_eq_left_iff.mpr (fun hn => absurd hcond hn)]
    exact hev.terms_measurable X _ _
  · simp only [ite_eq_right_iff.mpr (fun hc => absurd hc hcond)]
    exact aestronglyMeasurable_const

/-- Integral equation for a finite product of pairwise commuting propagators. -/
lemma prod_commuting_propagators {ι : Type*} [Fintype ι] [DecidableEq ι]
    {K : ℕ} (A H : Fin K → ℝ → Matrix ι ι ℂ)
    (hcommA : ∀ m₁ m₂ : Fin K, m₁ ≠ m₂ → ∀ t₁ t₂, A m₁ t₁ * A m₂ t₂ = A m₂ t₂ * A m₁ t₁)
    (hcommAH : ∀ m₁ m₂ : Fin K, m₁ ≠ m₂ → ∀ t₁ t₂, A m₁ t₁ * H m₂ t₂ = H m₂ t₂ * A m₁ t₁)
    (hH_int : ∀ m : Fin K, ∀ T, 0 ≤ T → IntervalIntegrable (H m) volume 0 T)
    (hA_cont : ∀ m : Fin K, ContinuousOn (A m) (Ici 0))
    (hA0 : ∀ m : Fin K, A m 0 = 1)
    (hA_eq : ∀ m : Fin K, ∀ t, 0 ≤ t → A m t = 1 + ∫ s in (0 : ℝ)..t, H m s * A m s) :
    ∀ t, 0 ≤ t →
      (List.ofFn (fun m : Fin K => A m t)).prod =
        1 + ∫ s in (0 : ℝ)..t, (∑ m : Fin K, H m s) * (List.ofFn (fun m : Fin K => A m s)).prod := by
  induction K with
  | zero => intro t _; simp
  | succ K ih =>
    intro t ht
    let P : ℝ → Matrix ι ι ℂ := fun s => (List.ofFn (fun m : Fin K => A m.succ s)).prod
    have hP_eq : ∀ s, 0 ≤ s →
        P s = 1 + ∫ u in (0 : ℝ)..s, (∑ m : Fin K, H m.succ u) * P u :=
      ih (fun m => A m.succ) (fun m => H m.succ)
        (fun m₁ m₂ hne => hcommA m₁.succ m₂.succ (by simpa using hne))
        (fun m₁ m₂ hne => hcommAH m₁.succ m₂.succ (by simpa using hne))
        (fun m => hH_int m.succ) (fun m => hA_cont m.succ)
        (fun m => hA0 m.succ) (fun m => hA_eq m.succ)
    have hP_cont : ContinuousOn P (Ici 0) := by
      have hlist : ∀ (l : List (ℝ → Matrix ι ι ℂ)),
          (∀ f ∈ l, ContinuousOn f (Ici 0)) →
          ContinuousOn (fun s => (l.map (fun f => f s)).prod) (Ici 0) := by
        intro l hl
        induction l with
        | nil => simp [continuousOn_const]
        | cons f fs ih_l =>
          simp only [List.map_cons, List.prod_cons]
          exact (hl f List.mem_cons_self).mul
            (ih_l (fun g hg => hl g (List.mem_cons_of_mem f hg)))
      have hpeq : P = fun s => ((List.ofFn (fun m : Fin K => A m.succ)).map (fun f => f s)).prod := by
        funext s; simp only [P, List.map_ofFn]; rfl
      rw [hpeq]
      exact hlist _ (by intro f hf; rw [List.mem_ofFn] at hf; rcases hf with ⟨m, rfl⟩; exact hA_cont m.succ)
    have hA0_int : IntervalIntegrable (fun s => H 0 s * A 0 s) volume 0 t :=
      (hH_int 0 t ht).mul_continuousOn ((hA_cont 0).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
    have hP_int : IntervalIntegrable (fun s => (∑ m : Fin K, H m.succ s) * P s) volume 0 t := by
      have hsumH : IntervalIntegrable (fun s => ∑ m : Fin K, H m.succ s) volume 0 t :=
        intervalIntegrable_finset_sum Finset.univ (fun m : Fin K => H m.succ) (fun m _ => hH_int m.succ t ht)
      exact hsumH.mul_continuousOn (hP_cont.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
    have hP0 : P 0 = 1 := by have := hP_eq 0 le_rfl; simpa using this
    have hmul := matrix_integral_mul_eq (A := A 0) (B := P) ht hA0_int hP_int
      (fun s hs => by rw [hA0 0]; exact hA_eq 0 s hs.1)
      (fun s hs => by rw [hP0]; exact hP_eq s hs.1)
    rw [List.ofFn_succ, List.prod_cons]
    change A 0 t * P t = _
    rw [hmul, hA0 0, hP0, one_mul]
    congr 1
    apply intervalIntegral.integral_congr; intro s _
    dsimp only
    rw [List.ofFn_succ, List.prod_cons, Fin.sum_univ_succ, add_mul, Matrix.mul_assoc]
    congr 1
    rw [← Matrix.mul_assoc, Finset.mul_sum, Finset.sum_mul, Finset.sum_mul]
    apply Finset.sum_congr rfl; intro m _
    rw [← Matrix.mul_assoc, hcommAH 0 m.succ (Fin.succ_ne_zero m).symm s s, Matrix.mul_assoc]

/-- Norm conservation `∑ x, ‖ψ t x‖ ^ 2 = 1` for ANY `DrivenEvolution` from a normalized product state. -/
lemma drivenEvolution_norm_sq {d n r : ℕ} {h : ℝ → LocalTerms d n}
    {φ : Fin n → Fin d → ℂ} {ψ : ℝ → State d n}
    (hφ : normalizedSites φ) (hev : DrivenEvolution r h (productState φ) ψ)
    {t : ℝ} (ht : 0 ≤ t) :
    ∑ x : Configurations d n, ‖ψ t x‖ ^ 2 = 1 := by
  have hH_herm : ∀ s, 0 ≤ s → (hamiltonian (h s)).IsHermitian := by
    intro s hs; unfold hamiltonian
    refine isHermitian_finset_sum _ _ (fun X _ => ?_)
    rw [Matrix.IsHermitian, embedTerm_conjTranspose, ((hev.local_at s hs).hermitian X).eq]
  have hH_meas : ∀ a b, AEStronglyMeasurable (fun s => hamiltonian (h s) a b) (volume.restrict (Ici 0)) := by
    intro a b; unfold hamiltonian; simp only [Matrix.sum_apply]
    refine Finset.aestronglyMeasurable_fun_sum _ (fun X _ => ?_)
    simp only [embedTerm]
    by_cases hc : ∀ j : Fin n, j ∉ X → a j = b j
    · simp only [ite_eq_left_iff.mpr (fun hn => absurd hc hn)]; exact hev.terms_measurable X _ _
    · simp only [ite_eq_right_iff.mpr (fun h => absurd h hc)]; exact aestronglyMeasurable_const
  have hH_bd : ∀ s, 0 ≤ s → ‖hamiltonian (h s)‖ ≤ (n : ℝ) := by
    intro s hs
    have hfull : hamiltonian (h s) = embedTerm Finset.univ (blockHamiltonian (h s) Finset.univ) := by
      rw [embedTerm_blockHamiltonian]; unfold hamiltonian; congr 1; ext X; simp
    rw [hfull]
    exact (norm_embedTerm_le _ _).trans (norm_blockHamiltonian_le (hev.local_at s hs) Finset.univ)
  let U := picardPropagator (fun s => hamiltonian (h s))
  obtain ⟨hU_cont, hU_eq, hU_unit, _⟩ :=
    picardPropagator_spec (fun s => hamiltonian (h s)) (Nat.cast_nonneg n) hH_herm hH_meas hH_bd
  have hH_int : IntervalIntegrable (fun s => (-Complex.I) • hamiltonian (h s)) volume 0 t :=
    intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded _ ht hH_meas hH_bd)
  have hU_int : IntervalIntegrable (fun s => ((-Complex.I) • hamiltonian (h s)) * U s) volume 0 t :=
    hH_int.mul_continuousOn (hU_cont.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
  have hUH_int : IntervalIntegrable (fun s => (U s)ᴴ * (Complex.I • hamiltonian (h s))) volume 0 t := by
    let starCLM : Matrix (Configurations d n) (Configurations d n) ℂ →L[ℝ]
        Matrix (Configurations d n) (Configurations d n) ℂ :=
      ({ toFun := fun M => Mᴴ
         map_add' := fun _ _ => Matrix.conjTranspose_add _ _
         map_smul' := fun r M => by ext i j; simp [Matrix.conjTranspose_apply, Complex.real_smul] } :
        Matrix (Configurations d n) (Configurations d n) ℂ →ₗ[ℝ] _).toContinuousLinearMap
    refine (clm_intervalIntegrable_comp starCLM hU_int).congr_ae ?_
    filter_upwards [ae_restrict_mem measurableSet_uIoc] with s hs
    have hs0 : 0 ≤ s := by rw [uIoc_of_le ht] at hs; exact le_of_lt hs.1
    change (((-Complex.I) • hamiltonian (h s)) * U s)ᴴ = _
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hH_herm s hs0).eq]
    simp
  have hψ_int : ∀ a : Configurations d n,
      IntervalIntegrable (fun s => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) a) volume 0 t := by
    intro a
    simp only [Matrix.mulVec, dotProduct, Finset.mul_sum]
    refine intervalIntegrable_finset_sum Finset.univ
      (fun b s => -Complex.I * (hamiltonian (h s) a b * ψ s b)) (fun b _ => ?_)
    have hHb : IntervalIntegrable (fun s => -Complex.I * hamiltonian (h s) a b) volume 0 t := by
      have := intervalIntegrable_matrix_entry _ hH_int a b
      simpa [Matrix.smul_apply, smul_eq_mul] using this
    have hψb : ContinuousOn (fun s => ψ s b) (uIcc 0 t) :=
      (hev.state_continuous b).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1)
    simpa [mul_assoc] using hHb.mul_continuousOn hψb
  have hU0 : U 0 = 1 := by have := hU_eq 0 le_rfl; simpa using this
  have hψ0 : ψ 0 = productState φ := by
    funext a; have := hev.integral_equation 0 le_rfl a; simpa using this
  have hconst : (U t)ᴴ *ᵥ ψ t = productState φ := by
    funext a
    have hmv := matrix_integral_mulVec_eq (A := fun s => (U s)ᴴ) (v := ψ) ht hUH_int hψ_int
      (fun s hs => by
        have hsub : IntervalIntegrable (fun u => ((-Complex.I) • hamiltonian (h u)) * U u) volume 0 s :=
          hU_int.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
        have heq := congrArg Matrix.conjTranspose (hU_eq s hs.1)
        rw [Matrix.conjTranspose_add, Matrix.conjTranspose_one,
          intervalIntegral_conjTranspose _ hsub] at heq
        rw [hU0, Matrix.conjTranspose_one, heq]
        congr 1
        apply intervalIntegral.integral_congr; intro u hu
        dsimp only
        have hu0 : 0 ≤ u := by rw [uIcc_of_le hs.1] at hu; exact hu.1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hH_herm u hu0).eq]
        simp)
      (fun s hs j => by rw [hψ0]; exact hev.integral_equation s hs.1 j) a
    have hzero : ∫ s in (0 : ℝ)..t,
        (((U s)ᴴ * (Complex.I • hamiltonian (h s))) *ᵥ ψ s +
          (U s)ᴴ *ᵥ (fun b => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) b)) a = 0 := by
      have h0 : ∀ s, (((U s)ᴴ * (Complex.I • hamiltonian (h s))) *ᵥ ψ s +
          (U s)ᴴ *ᵥ (fun b => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) b)) a = 0 := by
        intro s
        have hfun : (fun b => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) b) =
            (-Complex.I) • (hamiltonian (h s) *ᵥ ψ s) := rfl
        rw [hfun, Matrix.mulVec_smul, Matrix.mul_smul, Matrix.smul_mulVec, Matrix.mulVec_mulVec]
        simp
      simp_rw [h0]; simp
    rw [hU0, Matrix.conjTranspose_one, Matrix.one_mulVec, hψ0, hzero, add_zero] at hmv
    exact hmv
  have hψ_eq : ψ t = U t *ᵥ productState φ := by
    rw [← hconst, Matrix.mulVec_mulVec, (hU_unit t ht).2, Matrix.one_mulVec]
  have hnorm_unit : ∑ x : Configurations d n, ‖(U t *ᵥ productState φ) x‖ ^ 2 =
      ∑ x : Configurations d n, ‖productState φ x‖ ^ 2 := by
    have hC : ((∑ x : Configurations d n, ‖(U t *ᵥ productState φ) x‖ ^ 2 : ℝ) : ℂ) =
        ((∑ x : Configurations d n, ‖productState φ x‖ ^ 2 : ℝ) : ℂ) := by
      push_cast
      have hl : ∀ v : State d n, ∑ x : Configurations d n, (‖v x‖ ^ 2 : ℂ) = star v ⬝ᵥ v := by
        intro v
        simp only [dotProduct, Pi.star_apply]
        apply Finset.sum_congr rfl; intro x _
        rw [← starRingEnd_apply, Complex.conj_mul']
      rw [hl, hl, Matrix.star_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul,
        (hU_unit t ht).1, Matrix.vecMul_one]
    exact_mod_cast hC
  rw [hψ_eq, hnorm_unit]
  have hprod_norm : ∑ x : Configurations d n, ‖productState φ x‖ ^ 2 =
      ∏ j : Fin n, ∑ k : Fin d, ‖φ j k‖ ^ 2 := by
    have hterm : ∀ x : Configurations d n,
        ‖productState φ x‖ ^ 2 = ∏ j : Fin n, ‖φ j (x j)‖ ^ 2 := by
      intro x; unfold productState; rw [norm_prod, Finset.prod_pow]
    simp_rw [hterm]
    rw [← Fintype.prod_sum (fun (j : Fin n) (k : Fin d) => ‖φ j k‖ ^ 2)]
  rw [hprod_norm]
  exact Finset.prod_eq_one (fun j _ => hφ j)

/-- For `r = 0`, `DrivenEvolution` preserves product states (rank 1 across every cut). -/
lemma drivenEvolution_r_zero_product {d a b : ℕ}
    {h : ℝ → LocalTerms d (a + b)} {φ : Fin (a + b) → Fin d → ℂ}
    {ψ : ℝ → State d (a + b)}
    (hev : DrivenEvolution 0 h (productState φ) ψ) {t : ℝ} (ht : 0 ≤ t) :
    ∃ (u : Configurations d a → ℂ) (v : Configurations d b → ℂ),
      ∀ x y, coefficients (a := a) (b := b) (ψ t) x y = u x * v y := by
  classical
  let L := leftSites (a + b) a
  let R := rightSites (a + b) a
  have hH_split : ∀ s, 0 ≤ s →
      hamiltonian (h s) = embedTerm L (blockHamiltonian (h s) L) +
                          embedTerm R (blockHamiltonian (h s) R) := by
    intro s hs
    rw [embedTerm_blockHamiltonian, embedTerm_blockHamiltonian]
    unfold hamiltonian
    have hdisj : Disjoint (Finset.univ.filter (fun X : Finset (Fin (a + b)) => X ⊆ L))
        (Finset.univ.filter (fun X : Finset (Fin (a + b)) => X ⊆ R ∧ X ≠ ∅)) := by
      rw [Finset.disjoint_left]; intro X h1 h2
      simp only [Finset.mem_filter] at h1 h2
      obtain ⟨j, hj⟩ := Finset.nonempty_iff_ne_empty.mpr h2.2.2
      exact Finset.disjoint_left.mp (disjoint_leftSites_rightSites (a + b) a) (h1.2 hj) (h2.2.1 hj)
    have hR_ne : ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => X ⊆ R),
          embedTerm X (h s X) =
        ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => X ⊆ R ∧ X ≠ ∅),
          embedTerm X (h s X) := by
      symm
      apply Finset.sum_subset
      · intro X hX; simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hX ⊢; exact hX.1
      · intro X hX hnot
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, not_and, not_not] at hX hnot
        rw [hnot hX, (hev.local_at s hs).empty, embedTerm_zero]
    rw [hR_ne, ← Finset.sum_union hdisj]
    symm
    apply Finset.sum_subset (Finset.subset_univ _)
    intro X _ hnot
    by_cases hzero : h s X = 0
    · rw [hzero, embedTerm_zero]
    · exfalso
      have hne : X ≠ ∅ := fun h0 => hzero (h0 ▸ (hev.local_at s hs).empty)
      obtain ⟨j₀, hj₀⟩ := Finset.nonempty_iff_ne_empty.mpr hne
      have hsing : ∀ j ∈ X, j = j₀ := by
        intro j hj
        have h1 := (hev.local_at s hs).range_bound X hzero j hj j₀ hj₀
        have h2 := (hev.local_at s hs).range_bound X hzero j₀ hj₀ j hj
        exact Fin.ext (by omega)
      apply hnot
      simp only [Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
      by_cases hlt : j₀.val < a
      · left; intro j hj; rw [hsing j hj]; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hlt⟩
      · right; refine ⟨fun j hj => ?_, hne⟩
        rw [hsing j hj]; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, Nat.le_of_not_lt hlt⟩
  let UL := picardPropagator (fun s => blockHamiltonian (h s) L)
  let UR := picardPropagator (fun s => blockHamiltonian (h s) R)
  have hUL := picardPropagator_spec (fun s => blockHamiltonian (h s) L) (Nat.cast_nonneg (a + b))
    (fun s hs => blockHamiltonian_hermitian (hev.local_at s hs) L)
    (blockHamiltonian_measurable hev L)
    (fun s hs => norm_blockHamiltonian_le (hev.local_at s hs) L)
  have hUR := picardPropagator_spec (fun s => blockHamiltonian (h s) R) (Nat.cast_nonneg (a + b))
    (fun s hs => blockHamiltonian_hermitian (hev.local_at s hs) R)
    (blockHamiltonian_measurable hev R)
    (fun s hs => norm_blockHamiltonian_le (hev.local_at s hs) R)
  let U0 : ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
    fun s => embedTerm L (UL s) * embedTerm R (UR s)
  have hUL_int_eq : ∀ u, 0 ≤ u →
      embedTerm L (UL u) = 1 + ∫ v in (0 : ℝ)..u,
        ((-Complex.I) • embedTerm L (blockHamiltonian (h v) L)) * embedTerm L (UL v) := by
    intro u hu
    have heq := congrArg (embedTerm L) (hUL.2.1 u hu)
    rw [embedTerm_add, embedTerm_one] at heq
    have hint : IntervalIntegrable (fun v => ((-Complex.I) • blockHamiltonian (h v) L) * UL v) volume 0 u :=
      (intervalIntegrable_const_smul (-Complex.I)
        (matrix_intervalIntegrable_of_bounded _ hu (blockHamiltonian_measurable hev L)
          (fun v hv => norm_blockHamiltonian_le (hev.local_at v hv) L))).mul_continuousOn
        (hUL.1.mono (by rw [uIcc_of_le hu]; exact fun v hv => hv.1))
    rw [← intervalIntegral_embedTerm L _ hint] at heq
    rw [heq]; congr 1
    apply intervalIntegral.integral_congr; intro v _
    dsimp only
    rw [embedTerm_mul_clean, embedTerm_smul]
  have hUR_int_eq : ∀ u, 0 ≤ u →
      embedTerm R (UR u) = 1 + ∫ v in (0 : ℝ)..u,
        ((-Complex.I) • embedTerm R (blockHamiltonian (h v) R)) * embedTerm R (UR v) := by
    intro u hu
    have heq := congrArg (embedTerm R) (hUR.2.1 u hu)
    rw [embedTerm_add, embedTerm_one] at heq
    have hint : IntervalIntegrable (fun v => ((-Complex.I) • blockHamiltonian (h v) R) * UR v) volume 0 u :=
      (intervalIntegrable_const_smul (-Complex.I)
        (matrix_intervalIntegrable_of_bounded _ hu (blockHamiltonian_measurable hev R)
          (fun v hv => norm_blockHamiltonian_le (hev.local_at v hv) R))).mul_continuousOn
        (hUR.1.mono (by rw [uIcc_of_le hu]; exact fun v hv => hv.1))
    rw [← intervalIntegral_embedTerm R _ hint] at heq
    rw [heq]; congr 1
    apply intervalIntegral.integral_congr; intro v _
    dsimp only
    rw [embedTerm_mul_clean, embedTerm_smul]
  have hU0_eq : ∀ s, 0 ≤ s → U0 s = 1 + ∫ u in (0 : ℝ)..s, ((-Complex.I) • hamiltonian (h u)) * U0 u := by
    intro s hs
    have hprod := prod_commuting_propagators
      (fun (m : Fin 2) u => if m.val = 0 then embedTerm L (UL u) else embedTerm R (UR u))
      (fun (m : Fin 2) u => if m.val = 0 then (-Complex.I) • embedTerm L (blockHamiltonian (h u) L)
        else (-Complex.I) • embedTerm R (blockHamiltonian (h u) R))
      (fun m₁ m₂ hne t₁ t₂ => by
        fin_cases m₁ <;> fin_cases m₂
        · exact absurd rfl hne
        · dsimp only; exact embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) a) _ _
        · dsimp only; exact embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) a).symm _ _
        · exact absurd rfl hne)
      (fun m₁ m₂ hne t₁ t₂ => by
        fin_cases m₁ <;> fin_cases m₂
        · exact absurd rfl hne
        · simp only [Fin.val_zero, ↓reduceIte, Fin.val_one, one_ne_zero]
          rw [Matrix.mul_smul, Matrix.smul_mul,
            embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) a) _ _]
        · simp only [Fin.val_zero, ↓reduceIte, Fin.val_one, one_ne_zero]
          rw [Matrix.mul_smul, Matrix.smul_mul,
            embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) a).symm _ _]
        · exact absurd rfl hne)
      (fun m T hT => by
        fin_cases m
        · simp only [Fin.val_zero, ↓reduceIte]
          obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) L
          let CL := (Lm.restrictScalars ℝ).toContinuousLinearMap
          have hCL : ∀ K, CL K = embedTerm L K := hLm
          have hH_int := intervalIntegrable_const_smul (-Complex.I)
            (matrix_intervalIntegrable_of_bounded _ hT (blockHamiltonian_measurable hev L)
              (fun v hv => norm_blockHamiltonian_le (hev.local_at v hv) L))
          have hcomp := clm_intervalIntegrable_comp CL hH_int
          refine hcomp.congr_ae (Filter.Eventually.of_forall (fun v => ?_))
          dsimp only
          rw [hCL, embedTerm_smul]
        · simp only [Fin.val_one, one_ne_zero, ↓reduceIte]
          obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) R
          let CL := (Lm.restrictScalars ℝ).toContinuousLinearMap
          have hCL : ∀ K, CL K = embedTerm R K := hLm
          have hH_int := intervalIntegrable_const_smul (-Complex.I)
            (matrix_intervalIntegrable_of_bounded _ hT (blockHamiltonian_measurable hev R)
              (fun v hv => norm_blockHamiltonian_le (hev.local_at v hv) R))
          have hcomp := clm_intervalIntegrable_comp CL hH_int
          refine hcomp.congr_ae (Filter.Eventually.of_forall (fun v => ?_))
          dsimp only
          rw [hCL, embedTerm_smul])
      (fun m => by
        fin_cases m
        · simp only [Fin.val_zero, ↓reduceIte]
          obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) L
          exact (Lm.toContinuousLinearMap.continuous.comp_continuousOn hUL.1).congr (fun s _ => (hLm (UL s)).symm)
        · simp only [Fin.val_one, one_ne_zero, ↓reduceIte]
          obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) R
          exact (Lm.toContinuousLinearMap.continuous.comp_continuousOn hUR.1).congr (fun s _ => (hLm (UR s)).symm))
      (fun m => by
        fin_cases m
        · simp only [Fin.val_zero, ↓reduceIte]
          have h0 : UL 0 = 1 := by have := hUL.2.1 0 le_rfl; simpa [UL] using this
          rw [h0, embedTerm_one]
        · simp only [Fin.val_one, one_ne_zero, ↓reduceIte]
          have h0 : UR 0 = 1 := by have := hUR.2.1 0 le_rfl; simpa [UR] using this
          rw [h0, embedTerm_one])
      (fun m u hu => by fin_cases m <;> simp only [Fin.val_zero, Fin.val_one, one_ne_zero, ↓reduceIte] <;> [exact hUL_int_eq u hu; exact hUR_int_eq u hu]) s hs
    simp only [List.ofFn_succ, List.ofFn_zero, List.prod_cons, List.prod_nil, mul_one,
      Fin.sum_univ_two, Fin.val_zero, Fin.val_one, Fin.val_succ, zero_add, one_ne_zero, ↓reduceIte] at hprod
    change embedTerm L (UL s) * embedTerm R (UR s) = _
    rw [hprod]
    congr 1
    apply intervalIntegral.integral_congr; intro u hu
    dsimp only [U0]
    have hu0 : 0 ≤ u := by rw [uIcc_of_le hs] at hu; exact hu.1
    rw [hH_split u hu0, smul_add]
  have hU0_unit : ∀ s, 0 ≤ s → (U0 s)ᴴ * U0 s = 1 ∧ U0 s * (U0 s)ᴴ = 1 := by
    intro s hs
    have h1 : (U0 s)ᴴ * U0 s = 1 := by
      simp only [U0, Matrix.conjTranspose_mul, embedTerm_conjTranspose, Matrix.mul_assoc]
      rw [← Matrix.mul_assoc (embedTerm L (UL s)ᴴ), ← embedTerm_mul_clean, (hUL.2.2.1 s hs).1,
        embedTerm_one, one_mul, ← embedTerm_mul_clean, (hUR.2.2.1 s hs).1, embedTerm_one]
    exact ⟨h1, mul_eq_one_comm.mp h1⟩
  have hU0_0 : U0 0 = 1 := by have := hU0_eq 0 le_rfl; simpa using this
  have hψ0 : ψ 0 = productState φ := by
    funext x; have := hev.integral_equation 0 le_rfl x; simpa using this
  have hH_herm : ∀ s, 0 ≤ s → (hamiltonian (h s)).IsHermitian := by
    intro s hs; unfold hamiltonian
    refine isHermitian_finset_sum _ _ (fun X _ => ?_)
    rw [Matrix.IsHermitian, embedTerm_conjTranspose, ((hev.local_at s hs).hermitian X).eq]
  have hU0_cont : ContinuousOn U0 (Ici 0) := by
    obtain ⟨LL, hLL⟩ := embedTerm_linearMap_apply (d := d) L
    obtain ⟨LR, hLR⟩ := embedTerm_linearMap_apply (d := d) R
    exact ((LL.toContinuousLinearMap.continuous.comp_continuousOn hUL.1).congr (fun s _ => (hLL (UL s)).symm)).mul
      ((LR.toContinuousLinearMap.continuous.comp_continuousOn hUR.1).congr (fun s _ => (hLR (UR s)).symm))
  have hH_meas : ∀ x y, AEStronglyMeasurable (fun s => hamiltonian (h s) x y) (volume.restrict (Ici 0)) := by
    intro x y; unfold hamiltonian; simp only [Matrix.sum_apply]
    refine Finset.aestronglyMeasurable_fun_sum _ (fun X _ => ?_)
    simp only [embedTerm]
    by_cases hc : ∀ j : Fin (a + b), j ∉ X → x j = y j
    · simp only [ite_eq_left_iff.mpr (fun hn => absurd hc hn)]; exact hev.terms_measurable X _ _
    · simp only [ite_eq_right_iff.mpr (fun h => absurd h hc)]; exact aestronglyMeasurable_const
  have hH_bd : ∀ s, 0 ≤ s → ‖hamiltonian (h s)‖ ≤ ((a + b : ℕ) : ℝ) := by
    intro s hs
    have hfull : hamiltonian (h s) = embedTerm Finset.univ (blockHamiltonian (h s) Finset.univ) := by
      rw [embedTerm_blockHamiltonian]; unfold hamiltonian; congr 1; ext X; simp
    rw [hfull]; exact (norm_embedTerm_le _ _).trans (norm_blockHamiltonian_le (hev.local_at s hs) _)
  have hH_int : IntervalIntegrable (fun s => (-Complex.I) • hamiltonian (h s)) volume 0 t :=
    intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded _ ht hH_meas hH_bd)
  have hU0_int : IntervalIntegrable (fun s => ((-Complex.I) • hamiltonian (h s)) * U0 s) volume 0 t :=
    hH_int.mul_continuousOn (hU0_cont.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
  have hU0H_int : IntervalIntegrable (fun s => (U0 s)ᴴ * (Complex.I • hamiltonian (h s))) volume 0 t := by
    let starCLM : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ →L[ℝ]
        Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
      ({ toFun := fun M => Mᴴ
         map_add' := fun _ _ => Matrix.conjTranspose_add _ _
         map_smul' := fun r M => by ext i j; simp [Matrix.conjTranspose_apply, Complex.real_smul] } :
        Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ →ₗ[ℝ] _).toContinuousLinearMap
    refine (clm_intervalIntegrable_comp starCLM hU0_int).congr_ae ?_
    filter_upwards [ae_restrict_mem measurableSet_uIoc] with s hs
    have hs0 : 0 ≤ s := by rw [uIoc_of_le ht] at hs; exact le_of_lt hs.1
    change (((-Complex.I) • hamiltonian (h s)) * U0 s)ᴴ = _
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hH_herm s hs0).eq]
    simp
  have hψ_int : ∀ x : Configurations d (a + b),
      IntervalIntegrable (fun s => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) x) volume 0 t := by
    intro x
    simp only [Matrix.mulVec, dotProduct, Finset.mul_sum]
    refine intervalIntegrable_finset_sum Finset.univ
      (fun y s => -Complex.I * (hamiltonian (h s) x y * ψ s y)) (fun y _ => ?_)
    have hHb : IntervalIntegrable (fun s => -Complex.I * hamiltonian (h s) x y) volume 0 t := by
      have := intervalIntegrable_matrix_entry _ hH_int x y
      simpa [Matrix.smul_apply, smul_eq_mul] using this
    have hψy : ContinuousOn (fun s => ψ s y) (uIcc 0 t) :=
      (hev.state_continuous y).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1)
    simpa [mul_assoc] using hHb.mul_continuousOn hψy
  have hconst : (U0 t)ᴴ *ᵥ ψ t = productState φ := by
    funext x
    have hmv := matrix_integral_mulVec_eq (A := fun s => (U0 s)ᴴ) (v := ψ) ht hU0H_int hψ_int
      (fun s hs => by
        have hsub : IntervalIntegrable (fun u => ((-Complex.I) • hamiltonian (h u)) * U0 u) volume 0 s :=
          hU0_int.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact hs))
        have heq := congrArg Matrix.conjTranspose (hU0_eq s hs.1)
        rw [Matrix.conjTranspose_add, Matrix.conjTranspose_one,
          intervalIntegral_conjTranspose _ hsub] at heq
        rw [hU0_0, Matrix.conjTranspose_one, heq]
        congr 1
        apply intervalIntegral.integral_congr; intro u hu
        dsimp only
        have hu0 : 0 ≤ u := by rw [uIcc_of_le hs.1] at hu; exact hu.1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hH_herm u hu0).eq]
        simp)
      (fun s hs y => by rw [hψ0]; exact hev.integral_equation s hs.1 y) x
    have hzero : ∫ s in (0 : ℝ)..t,
        (((U0 s)ᴴ * (Complex.I • hamiltonian (h s))) *ᵥ ψ s +
          (U0 s)ᴴ *ᵥ (fun y => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) y)) x = 0 := by
      have h0 : ∀ s, (((U0 s)ᴴ * (Complex.I • hamiltonian (h s))) *ᵥ ψ s +
          (U0 s)ᴴ *ᵥ (fun y => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) y)) x = 0 := by
        intro s
        have hfun : (fun y => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) y) =
            (-Complex.I) • (hamiltonian (h s) *ᵥ ψ s) := rfl
        rw [hfun, Matrix.mulVec_smul, Matrix.mul_smul, Matrix.smul_mulVec, Matrix.mulVec_mulVec]
        simp
      simp_rw [h0]; simp
    rw [hU0_0, Matrix.conjTranspose_one, Matrix.one_mulVec, hψ0, hzero, add_zero] at hmv
    exact hmv
  have hψ_eq : ψ t = U0 t *ᵥ productState φ := by
    rw [← hconst, Matrix.mulVec_mulVec, (hU0_unit t ht).2, Matrix.one_mulVec]
  rw [productState_factorize_cut (c := a) φ] at hψ_eq
  dsimp only [U0, L, R] at hψ_eq
  rw [embedTerm_left_right_mulVec_tensor (u := fun u => ∏ j, φ j.val (u j))
    (v := fun v => ∏ j, φ j.val (v j))] at hψ_eq
  refine ⟨fun x => (UL t *ᵥ fun u => ∏ j : L, φ j.val (u j))
      (fun j => x ⟨j.val.val, (Finset.mem_filter.mp j.prop).2⟩),
    fun y => (UR t *ᵥ fun v => ∏ j : R, φ j.val (v j))
      (fun j => y ⟨j.val.val - a, by have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩),
    fun x y => ?_⟩
  simp only [coefficients, hψ_eq]
  congr 1
  · congr 1; funext j
    exact fin_append_lt x y j.val (Finset.mem_filter.mp j.prop).2
  · congr 1; funext j
    exact fin_append_ge x y j.val (Finset.mem_filter.mp j.prop).2

/-! ### Part 7: Micro-step product expansion and discretization error -/

lemma pow_one_add_le_quad {ε : ℝ} (hε : 0 ≤ ε) :
    ∀ K : ℕ, (K : ℝ) * ε ≤ 1 → (1 + ε) ^ K ≤ 1 + (K : ℝ) * ε + ((K : ℝ) * ε) ^ 2 := by
  intro K
  induction K with
  | zero => intro _; simp
  | succ K ih =>
    intro hK1
    have hK : (K : ℝ) * ε ≤ 1 := by
      have : (K : ℝ) ≤ (K + 1 : ℕ) := by norm_cast; omega
      nlinarith
    have hih := ih hK
    rw [pow_succ, Nat.cast_succ]
    have hcub : ((K : ℝ) * ε) ^ 2 * ε ≤ ((K : ℝ) + 1) * ε ^ 2 := by
      have h1 : ((K : ℝ) * ε) * ((K : ℝ) * ε) ≤ 1 * ((K : ℝ) * ε) :=
        mul_le_mul_of_nonneg_right hK (by positivity)
      have h2 : ((K : ℝ) * ε) ^ 2 ≤ (K : ℝ) * ε := by nlinarith
      nlinarith [sq_nonneg ε]
    nlinarith

lemma prod_one_add_bounds {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι] :
    ∀ (K : ℕ) (X : Fin K → Matrix ι ι ℂ) {ε : ℝ} (_hε : 0 ≤ ε),
      (∀ j, ‖X j‖ ≤ ε) →
      ‖(List.ofFn (fun j : Fin K => 1 + X j)).prod‖ ≤ (1 + ε) ^ K ∧
      ‖(List.ofFn (fun j : Fin K => 1 + X j)).prod - 1‖ ≤ (1 + ε) ^ K - 1 ∧
      ‖(List.ofFn (fun j : Fin K => 1 + X j)).prod - (1 + ∑ j : Fin K, X j)‖ ≤
        (1 + ε) ^ K - 1 - (K : ℝ) * ε
  | 0, _, _, _, _ => by simp [norm_one]
  | K + 1, X, ε, hε, hX => by
    have ih := prod_one_add_bounds K (fun j => X j.succ) hε (fun j => hX j.succ)
    set P := (List.ofFn (fun j : Fin K => 1 + X j.succ)).prod
    rw [List.ofFn_succ, List.prod_cons, Fin.sum_univ_succ]
    refine ⟨?_, ?_, ?_⟩
    · calc ‖(1 + X 0) * P‖ ≤ ‖1 + X 0‖ * ‖P‖ := norm_mul_le _ _
        _ ≤ (1 + ε) * (1 + ε) ^ K := by
            apply mul_le_mul _ ih.1 (norm_nonneg _) (by linarith)
            calc ‖1 + X 0‖ ≤ ‖(1 : Matrix ι ι ℂ)‖ + ‖X 0‖ := norm_add_le _ _
              _ ≤ 1 + ε := by rw [norm_one]; linarith [hX 0]
        _ = (1 + ε) ^ (K + 1) := by rw [pow_succ']
    · have hsplit : (1 + X 0) * P - 1 = X 0 + (P - 1) + X 0 * (P - 1) := by
        rw [add_mul, one_mul, mul_sub, mul_one]; abel
      rw [hsplit]
      calc ‖X 0 + (P - 1) + X 0 * (P - 1)‖
          ≤ ‖X 0 + (P - 1)‖ + ‖X 0 * (P - 1)‖ := norm_add_le _ _
        _ ≤ ‖X 0‖ + ‖P - 1‖ + ‖X 0‖ * ‖P - 1‖ := by
            linarith [norm_add_le (X 0) (P - 1), norm_mul_le (X 0) (P - 1)]
        _ ≤ ε + ((1 + ε) ^ K - 1) + ε * ((1 + ε) ^ K - 1) := by
            have h1 : 0 ≤ (1 + ε) ^ K - 1 := by
              have : (1 : ℝ) ≤ (1 + ε) ^ K := one_le_pow₀ (by linarith)
              linarith
            have hmul := mul_le_mul (hX 0) ih.2.1 (norm_nonneg _) hε
            linarith [hX 0, ih.2.1]
        _ = (1 + ε) ^ (K + 1) - 1 := by rw [pow_succ']; ring
    · have hsplit : (1 + X 0) * P - (1 + (X 0 + ∑ j : Fin K, X j.succ)) =
          (P - (1 + ∑ j : Fin K, X j.succ)) + X 0 * (P - 1) := by
        rw [add_mul, one_mul, mul_sub, mul_one]; abel
      rw [hsplit]
      calc ‖(P - (1 + ∑ j : Fin K, X j.succ)) + X 0 * (P - 1)‖
          ≤ ‖P - (1 + ∑ j : Fin K, X j.succ)‖ + ‖X 0 * (P - 1)‖ := norm_add_le _ _
        _ ≤ ((1 + ε) ^ K - 1 - (K : ℝ) * ε) + ε * ((1 + ε) ^ K - 1) := by
            have hmul : ‖X 0 * (P - 1)‖ ≤ ε * ((1 + ε) ^ K - 1) :=
              (norm_mul_le _ _).trans (mul_le_mul (hX 0) ih.2.1 (norm_nonneg _) hε)
            linarith [ih.2.2]
        _ = (1 + ε) ^ (K + 1) - 1 - ((K + 1 : ℕ) : ℝ) * ε := by
            rw [pow_succ', Nat.cast_succ]; ring

/-- Micro-step discretization error over `N` equal subintervals of `[0, t]`. -/
lemma microstep_discretization_error {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι]
    {K N : ℕ} (hN : 1 ≤ N) {t R_bd : ℝ} (ht : 0 ≤ t) (hR : 0 ≤ R_bd)
    (B : Fin K → ℝ → Matrix ι ι ℂ)
    (hB_int : ∀ j, IntervalIntegrable (B j) volume 0 t)
    (hB_bd : ∀ j s, 0 ≤ s → s ≤ t → ‖B j s‖ ≤ R_bd)
    (φ : ℝ → (ι → ℂ))
    (hφ_cont : ∀ x, ContinuousOn (fun s => φ s x) (uIcc 0 t))
    (hφ_norm : ∀ s, 0 ≤ s → s ≤ t → ‖WithLp.toLp 2 (φ s)‖ = 1)
    (hφ_eq : ∀ s, 0 ≤ s → s ≤ t → ∀ x,
      φ s x = φ 0 x + ∫ u in (0 : ℝ)..s, (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x)
    (hstep_small : (K : ℝ) * R_bd * (t / (N : ℝ)) ≤ 1) :
    let δ : ℝ := t / (N : ℝ)
    let G : Fin K → Fin N → Matrix ι ι ℂ := fun j p =>
      (-Complex.I) • ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B j s
    let W_step : Fin N → Matrix ι ι ℂ := fun p =>
      (List.ofFn (fun j : Fin K => 1 + G j.rev p)).prod
    let W_tot : Matrix ι ι ℂ := (List.ofFn (fun p : Fin N => W_step p.rev)).prod
    ‖WithLp.toLp 2 (φ t - W_tot *ᵥ φ 0)‖ ≤
      2 * (N : ℝ) * Real.exp ((K : ℝ) * R_bd * t) * ((K : ℝ) * R_bd * δ) ^ 2 := by
  intro δ G W_step W_tot
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
  have hδ0 : 0 ≤ δ := div_nonneg ht hN_pos.le
  have hNδ : (N : ℝ) * δ = t := mul_div_cancel₀ t hN_pos.ne'
  have hKR : 0 ≤ (K : ℝ) * R_bd := mul_nonneg (Nat.cast_nonneg K) hR
  have hBsum_int : IntervalIntegrable (fun u => (-Complex.I) • ∑ j : Fin K, B j u) volume 0 t :=
    intervalIntegrable_const_smul (-Complex.I)
      (intervalIntegrable_finset_sum Finset.univ B (fun j _ => hB_int j))
  have hBsum_bd : ∀ u, 0 ≤ u → u ≤ t → ‖(-Complex.I) • ∑ j : Fin K, B j u‖ ≤ (K : ℝ) * R_bd := by
    intro u hu0 hut
    rw [norm_smul]
    simp only [norm_neg, Complex.norm_I, one_mul]
    calc ‖∑ j : Fin K, B j u‖ ≤ ∑ j : Fin K, ‖B j u‖ := norm_sum_le _ _
      _ ≤ ∑ _j : Fin K, R_bd := Finset.sum_le_sum (fun j _ => hB_bd j u hu0 hut)
      _ = (K : ℝ) * R_bd := by simp
  -- Coordinatewise integrability of the RHS of `hφ_eq`
  have hg_int : ∀ x : ι,
      IntervalIntegrable (fun u => (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x) volume 0 t := by
    intro x
    simp only [Matrix.mulVec, dotProduct]
    refine intervalIntegrable_finset_sum Finset.univ
      (fun y u => ((-Complex.I) • ∑ j : Fin K, B j u) x y * φ u y) (fun y _ => ?_)
    exact (intervalIntegrable_matrix_entry _ hBsum_int x y).mul_continuousOn (hφ_cont y)
  -- Vector-valued integrand `f : ℝ → EuclideanSpace ℂ ι`
  let f : ℝ → EuclideanSpace ℂ ι := fun u =>
    WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u)
  have hf_int : IntervalIntegrable f volume 0 t := by
    have hdecomp : f = fun u => ∑ x : ι,
        ((((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x) • WithLp.toLp 2 (Pi.single x (1 : ℂ)) := by
      funext u
      apply PiLp.ext; intro y
      simp only [f, WithLp.ofLp_sum, WithLp.ofLp_smul, WithLp.ofLp_toLp, Finset.sum_apply,
        Pi.smul_apply, smul_eq_mul, Pi.single_apply]
      rw [Finset.sum_eq_single y]
      · simp
      · intro x _ hxy; simp [hxy.symm]
      · intro hy; exact absurd (Finset.mem_univ y) hy
    rw [hdecomp]
    refine intervalIntegrable_finset_sum Finset.univ _ (fun x _ => ?_)
    let smCLM : ℂ →L[ℝ] EuclideanSpace ℂ ι :=
      ({ toFun := fun c => c • WithLp.toLp 2 (Pi.single x (1 : ℂ))
         map_add' := fun a b => add_smul a b _
         map_smul' := fun r c => by simp [Complex.real_smul, mul_smul] } :
        ℂ →ₗ[ℝ] EuclideanSpace ℂ ι).toContinuousLinearMap
    exact clm_intervalIntegrable_comp smCLM (hg_int x)
  -- `toLp 2 (φ s₂ - φ s₁) = ∫ u in s₁..s₂, f u` for `0 ≤ s₁ ≤ s₂ ≤ t`
  have hφ_sub_int : ∀ s₁ s₂ : ℝ, 0 ≤ s₁ → s₁ ≤ s₂ → s₂ ≤ t →
      WithLp.toLp 2 (φ s₂ - φ s₁) = ∫ u in s₁..s₂, f u := by
    intro s₁ s₂ hs₁ hs₁₂ hs₂
    have hf_sub : IntervalIntegrable f volume s₁ s₂ :=
      hf_int.mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs₁, hs₁₂.trans hs₂⟩)
        (by rw [uIcc_of_le ht]; exact ⟨hs₁.trans hs₁₂, hs₂⟩))
    apply PiLp.ext; intro x
    let ev : EuclideanSpace ℂ ι →L[ℝ] ℂ :=
      ({ toFun := fun v => v.ofLp x
         map_add' := fun _ _ => rfl
         map_smul' := fun _ _ => rfl } : EuclideanSpace ℂ ι →ₗ[ℝ] ℂ).toContinuousLinearMap
    change φ s₂ x - φ s₁ x = ev (∫ u in s₁..s₂, f u)
    rw [← ev.intervalIntegral_comp_comm hf_sub]
    have hg1 : IntervalIntegrable (fun u => (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x) volume 0 s₁ :=
      (hg_int x).mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs₁, hs₁₂.trans hs₂⟩))
    have hg2 : IntervalIntegrable (fun u => (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x) volume s₁ s₂ :=
      (hg_int x).mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs₁, hs₁₂.trans hs₂⟩)
        (by rw [uIcc_of_le ht]; exact ⟨hs₁.trans hs₁₂, hs₂⟩))
    rw [hφ_eq s₂ (hs₁.trans hs₁₂) hs₂ x, hφ_eq s₁ hs₁ (hs₁₂.trans hs₂) x]
    have hadj := intervalIntegral.integral_add_adjacent_intervals hg1 hg2
    have hev : (fun u => ev (f u)) = (fun u => (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ u) x) := rfl
    rw [hev]
    rw [← hadj]; ring
  -- Lipschitz bound on `φ`
  have hφ_lip : ∀ s₁ s₂ : ℝ, 0 ≤ s₁ → s₁ ≤ s₂ → s₂ ≤ t →
      ‖WithLp.toLp 2 (φ s₂ - φ s₁)‖ ≤ (K : ℝ) * R_bd * (s₂ - s₁) := by
    intro s₁ s₂ hs₁ hs₁₂ hs₂
    rw [hφ_sub_int s₁ s₂ hs₁ hs₁₂ hs₂]
    have hf_sub : IntervalIntegrable f volume s₁ s₂ :=
      hf_int.mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs₁, hs₁₂.trans hs₂⟩)
        (by rw [uIcc_of_le ht]; exact ⟨hs₁.trans hs₁₂, hs₂⟩))
    calc ‖∫ u in s₁..s₂, f u‖
        ≤ ∫ u in s₁..s₂, ‖f u‖ := intervalIntegral.norm_integral_le_integral_norm hs₁₂
      _ ≤ ∫ _u in s₁..s₂, (K : ℝ) * R_bd := by
          apply intervalIntegral.integral_mono_on hs₁₂ hf_sub.norm intervalIntegrable_const
          intro u hu
          have hu0 : 0 ≤ u := hs₁.trans hu.1
          have hut : u ≤ t := hu.2.trans hs₂
          have hmv : ‖f u‖ ≤ ‖(-Complex.I) • ∑ j : Fin K, B j u‖ * ‖WithLp.toLp 2 (φ u)‖ :=
            Matrix.l2_opNorm_mulVec _ (WithLp.toLp 2 (φ u))
          rw [hφ_norm u hu0 hut, mul_one] at hmv
          exact hmv.trans (hBsum_bd u hu0 hut)
      _ = (K : ℝ) * R_bd * (s₂ - s₁) := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
  -- Helper: interval endpoints for step `p : Fin N`
  have hp_bounds : ∀ p : Fin N,
      0 ≤ (p.val : ℝ) * δ ∧ (p.val : ℝ) * δ ≤ ((p.val : ℝ) + 1) * δ ∧ ((p.val : ℝ) + 1) * δ ≤ t := by
    intro p
    refine ⟨mul_nonneg (Nat.cast_nonneg _) hδ0, by nlinarith, ?_⟩
    have hp1 : ((p.val : ℝ) + 1) ≤ (N : ℝ) := by exact_mod_cast p.isLt
    calc ((p.val : ℝ) + 1) * δ ≤ (N : ℝ) * δ := mul_le_mul_of_nonneg_right hp1 hδ0
      _ = t := hNδ
  -- Bound `‖G j p‖ ≤ R_bd * δ`
  have hG_bd : ∀ j : Fin K, ∀ p : Fin N, ‖G j p‖ ≤ R_bd * δ := by
    intro j p
    rcases hp_bounds p with ⟨ht0, ht01, ht1⟩
    have hBj_sub : IntervalIntegrable (B j) volume ((p.val : ℝ) * δ) (((p.val : ℝ) + 1) * δ) :=
      (hB_int j).mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
        (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
    simp only [G, norm_smul, norm_neg, Complex.norm_I, one_mul]
    calc ‖∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B j s‖
        ≤ ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), ‖B j s‖ :=
          intervalIntegral.norm_integral_le_integral_norm ht01
      _ ≤ ∫ _s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), R_bd := by
          apply intervalIntegral.integral_mono_on ht01 hBj_sub.norm intervalIntegrable_const
          intro s hs
          exact hB_bd j s (ht0.trans hs.1) (hs.2.trans ht1)
      _ = R_bd * δ := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
  -- Bounds on `W_step p`
  have hW_step_norm : ∀ p : Fin N, ‖W_step p‖ ≤ Real.exp ((K : ℝ) * R_bd * δ) := by
    intro p
    have hpb := (prod_one_add_bounds K (fun j => G j.rev p) (mul_nonneg hR hδ0) (fun j => hG_bd j.rev p)).1
    calc ‖W_step p‖ ≤ (1 + R_bd * δ) ^ K := hpb
      _ ≤ (Real.exp (R_bd * δ)) ^ K := by
          apply pow_le_pow_left₀ (by positivity)
          linarith [Real.add_one_le_exp (R_bd * δ)]
      _ = Real.exp ((K : ℝ) * R_bd * δ) := by rw [← Real.exp_nat_mul]; congr 1; ring
  have hW_step_approx : ∀ p : Fin N,
      ‖W_step p - (1 + ∑ j : Fin K, G j p)‖ ≤ ((K : ℝ) * R_bd * δ) ^ 2 := by
    intro p
    have hpb := (prod_one_add_bounds K (fun j => G j.rev p) (mul_nonneg hR hδ0) (fun j => hG_bd j.rev p)).2.2
    have hsum_rev : ∑ j : Fin K, G j.rev p = ∑ j : Fin K, G j p :=
      Equiv.sum_comp Fin.revPerm (fun j => G j p)
    rw [hsum_rev] at hpb
    have hquad := pow_one_add_le_quad (mul_nonneg hR hδ0) K (by rwa [← mul_assoc])
    have heq : (K : ℝ) * (R_bd * δ) = (K : ℝ) * R_bd * δ := by ring
    linarith
  -- Single-step local truncation error
  have hstep_err : ∀ p : Fin N,
      ‖WithLp.toLp 2 (φ (((p.val : ℝ) + 1) * δ) - W_step p *ᵥ φ ((p.val : ℝ) * δ))‖ ≤
        2 * ((K : ℝ) * R_bd * δ) ^ 2 := by
    intro p
    rcases hp_bounds p with ⟨ht0, ht01, ht1⟩
    set t₀ := (p.val : ℝ) * δ
    set t₁ := ((p.val : ℝ) + 1) * δ
    have hGsum_eq : ∑ j : Fin K, G j p = ∫ u in t₀..t₁, (-Complex.I) • ∑ j : Fin K, B j u := by
      have hBj_sub : ∀ j : Fin K, IntervalIntegrable (B j) volume t₀ t₁ := fun j =>
        (hB_int j).mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
          (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
      dsimp only [G]
      rw [← Finset.smul_sum, ← intervalIntegral.integral_finsetSum (fun j _ => hBj_sub j),
        ← intervalIntegral.integral_smul]
    -- Express `toLp 2 ((∑ G j p) *ᵥ φ t₀)` as an interval integral
    let mvCLM : Matrix ι ι ℂ →L[ℝ] EuclideanSpace ℂ ι :=
      ({ toFun := fun M => WithLp.toLp 2 (M *ᵥ φ t₀)
         map_add' := fun M₁ M₂ => by apply PiLp.ext; intro x; simp [Matrix.add_mulVec]
         map_smul' := fun r M => by
           apply PiLp.ext; intro x
           simp [Matrix.smul_mulVec, Complex.real_smul] } :
        Matrix ι ι ℂ →ₗ[ℝ] EuclideanSpace ℂ ι).toContinuousLinearMap
    have hBsum_sub : IntervalIntegrable (fun u => (-Complex.I) • ∑ j : Fin K, B j u) volume t₀ t₁ :=
      hBsum_int.mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
        (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
    have hmv_int_eq : WithLp.toLp 2 ((∑ j : Fin K, G j p) *ᵥ φ t₀) =
        ∫ u in t₀..t₁, WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ t₀) := by
      change mvCLM (∑ j : Fin K, G j p) = _
      rw [hGsum_eq, ← mvCLM.intervalIntegral_comp_comm hBsum_sub]
      rfl
    have hf_sub : IntervalIntegrable f volume t₀ t₁ :=
      hf_int.mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
        (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
    have hmv_sub : IntervalIntegrable
        (fun u => WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ φ t₀)) volume t₀ t₁ :=
      clm_intervalIntegrable_comp mvCLM hBsum_sub
    have hlin_err :
        ‖WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀)‖ ≤ ((K : ℝ) * R_bd * δ) ^ 2 := by
      have hvec_eq : WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀) =
          ∫ u in t₀..t₁, WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ (φ u - φ t₀)) := by
        have h1 : WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀) =
            WithLp.toLp 2 (φ t₁ - φ t₀) - WithLp.toLp 2 ((∑ j : Fin K, G j p) *ᵥ φ t₀) := by
          apply PiLp.ext; intro x
          simp only [WithLp.ofLp_sub, WithLp.ofLp_toLp, Pi.sub_apply, Matrix.add_mulVec,
            Matrix.one_mulVec, Pi.add_apply]
          ring
        rw [h1, hφ_sub_int t₀ t₁ ht0 ht01 ht1, hmv_int_eq,
          ← intervalIntegral.integral_sub hf_sub hmv_sub]
        apply intervalIntegral.integral_congr; intro u _
        apply PiLp.ext; intro x
        simp [f, Matrix.mulVec_sub]
      rw [hvec_eq]
      have hdiff_int : IntervalIntegrable
          (fun u => WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ (φ u - φ t₀))) volume t₀ t₁ := by
        refine (hf_sub.sub hmv_sub).congr_ae (Filter.Eventually.of_forall (fun u => ?_))
        apply PiLp.ext; intro x; simp [f, Matrix.mulVec_sub]
      calc ‖∫ u in t₀..t₁, WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ (φ u - φ t₀))‖
          ≤ ∫ u in t₀..t₁, ‖WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ (φ u - φ t₀))‖ :=
            intervalIntegral.norm_integral_le_integral_norm ht01
        _ ≤ ∫ _u in t₀..t₁, ((K : ℝ) * R_bd) * ((K : ℝ) * R_bd * δ) := by
            apply intervalIntegral.integral_mono_on ht01 hdiff_int.norm intervalIntegrable_const
            intro u hu
            have hmv_bd : ‖WithLp.toLp 2 (((-Complex.I) • ∑ j : Fin K, B j u) *ᵥ (φ u - φ t₀))‖ ≤
                ‖(-Complex.I) • ∑ j : Fin K, B j u‖ * ‖WithLp.toLp 2 (φ u - φ t₀)‖ :=
              Matrix.l2_opNorm_mulVec _ (WithLp.toLp 2 (φ u - φ t₀))
            have hlip_u : ‖WithLp.toLp 2 (φ u - φ t₀)‖ ≤ (K : ℝ) * R_bd * δ := by
              have h1 := hφ_lip t₀ u ht0 hu.1 (hu.2.trans ht1)
              have hu_le : u - t₀ ≤ δ := by have := hu.2; dsimp only [t₀, t₁] at *; linarith
              calc ‖WithLp.toLp 2 (φ u - φ t₀)‖ ≤ (K : ℝ) * R_bd * (u - t₀) := h1
                _ ≤ (K : ℝ) * R_bd * δ := mul_le_mul_of_nonneg_left hu_le hKR
            exact hmv_bd.trans (mul_le_mul (hBsum_bd u (ht0.trans hu.1) (hu.2.trans ht1))
              hlip_u (norm_nonneg _) hKR)
        _ = ((K : ℝ) * R_bd * δ) ^ 2 := by
            rw [intervalIntegral.integral_const, smul_eq_mul]
            dsimp only [t₀, t₁]; ring
    have hsplit_vec : WithLp.toLp 2 (φ t₁ - W_step p *ᵥ φ t₀) =
        WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀) -
        WithLp.toLp 2 ((W_step p - (1 + ∑ j : Fin K, G j p)) *ᵥ φ t₀) := by
      apply PiLp.ext; intro x
      simp only [WithLp.ofLp_sub, WithLp.ofLp_toLp, Pi.sub_apply, Matrix.sub_mulVec]
      ring
    rw [hsplit_vec]
    calc ‖WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀) -
            WithLp.toLp 2 ((W_step p - (1 + ∑ j : Fin K, G j p)) *ᵥ φ t₀)‖
        ≤ ‖WithLp.toLp 2 (φ t₁ - (1 + ∑ j : Fin K, G j p) *ᵥ φ t₀)‖ +
            ‖WithLp.toLp 2 ((W_step p - (1 + ∑ j : Fin K, G j p)) *ᵥ φ t₀)‖ := norm_sub_le _ _
      _ ≤ ((K : ℝ) * R_bd * δ) ^ 2 +
            ‖W_step p - (1 + ∑ j : Fin K, G j p)‖ * ‖WithLp.toLp 2 (φ t₀)‖ := by
          have hmv : ‖WithLp.toLp 2 ((W_step p - (1 + ∑ j : Fin K, G j p)) *ᵥ φ t₀)‖ ≤
              ‖W_step p - (1 + ∑ j : Fin K, G j p)‖ * ‖WithLp.toLp 2 (φ t₀)‖ :=
            Matrix.l2_opNorm_mulVec (W_step p - (1 + ∑ j : Fin K, G j p)) (WithLp.toLp 2 (φ t₀))
          linarith
      _ ≤ 2 * ((K : ℝ) * R_bd * δ) ^ 2 := by
          rw [hφ_norm t₀ ht0 (ht01.trans ht1), mul_one]
          linarith [hW_step_approx p]
  -- Prefix telescoping induction on `q ≤ N`
  let W_pref : ∀ q : ℕ, q ≤ N → Matrix ι ι ℂ := fun q hq =>
    (List.ofFn (fun p : Fin q => W_step ⟨q - 1 - p.val, by omega⟩)).prod
  have hind : ∀ q : ℕ, ∀ hq : q ≤ N,
      ‖WithLp.toLp 2 (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0)‖ ≤
        2 * (q : ℝ) * Real.exp ((K : ℝ) * R_bd * ((q : ℝ) * δ)) * ((K : ℝ) * R_bd * δ) ^ 2 := by
    intro q
    induction q with
    | zero =>
      intro _
      simp [W_pref]
    | succ q ih =>
      intro hq1
      have hq : q ≤ N := by omega
      have hpref_succ : W_pref (q + 1) hq1 = W_step ⟨q, hq1⟩ * W_pref q hq := by
        simp only [W_pref, List.ofFn_succ, List.prod_cons]
        exact congrArg₂ (· * ·) (congrArg W_step (Fin.ext (by simp)))
          (congrArg List.prod (congrArg List.ofFn (funext fun p => congrArg W_step (Fin.ext (by dsimp; omega)))))
      rw [hpref_succ]
      have hsplit_q :
          WithLp.toLp 2 (φ (((q + 1 : ℕ) : ℝ) * δ) - (W_step ⟨q, hq1⟩ * W_pref q hq) *ᵥ φ 0) =
          WithLp.toLp 2 (φ (((q : ℝ) + 1) * δ) - W_step ⟨q, hq1⟩ *ᵥ φ ((q : ℝ) * δ)) +
          WithLp.toLp 2 (W_step ⟨q, hq1⟩ *ᵥ (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0)) := by
        apply PiLp.ext; intro x
        simp only [WithLp.ofLp_add, WithLp.ofLp_toLp, Pi.sub_apply, Pi.add_apply, Matrix.mulVec_sub,
          Matrix.mulVec_mulVec, Nat.cast_succ]
        ring
      rw [hsplit_q]
      have hstep_q := hstep_err ⟨q, hq1⟩
      have hnorm_q := hW_step_norm ⟨q, hq1⟩
      have hih := ih hq
      have hmv_q : ‖WithLp.toLp 2 (W_step ⟨q, hq1⟩ *ᵥ (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0))‖ ≤
          ‖W_step ⟨q, hq1⟩‖ * ‖WithLp.toLp 2 (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0)‖ :=
        Matrix.l2_opNorm_mulVec _ (WithLp.toLp 2 (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0))
      have hexp_mul :
          Real.exp ((K : ℝ) * R_bd * δ) * Real.exp ((K : ℝ) * R_bd * ((q : ℝ) * δ)) =
          Real.exp ((K : ℝ) * R_bd * (((q + 1 : ℕ) : ℝ) * δ)) := by
        rw [← Real.exp_add]; congr 1; push_cast; ring
      have hexp_ge1 : 1 ≤ Real.exp ((K : ℝ) * R_bd * (((q + 1 : ℕ) : ℝ) * δ)) :=
        Real.one_le_exp (by positivity)
      calc ‖WithLp.toLp 2 (φ (((q : ℝ) + 1) * δ) - W_step ⟨q, hq1⟩ *ᵥ φ ((q : ℝ) * δ)) +
              WithLp.toLp 2 (W_step ⟨q, hq1⟩ *ᵥ (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0))‖
          ≤ ‖WithLp.toLp 2 (φ (((q : ℝ) + 1) * δ) - W_step ⟨q, hq1⟩ *ᵥ φ ((q : ℝ) * δ))‖ +
              ‖WithLp.toLp 2 (W_step ⟨q, hq1⟩ *ᵥ (φ ((q : ℝ) * δ) - W_pref q hq *ᵥ φ 0))‖ :=
            norm_add_le _ _
        _ ≤ 2 * ((K : ℝ) * R_bd * δ) ^ 2 +
              Real.exp ((K : ℝ) * R_bd * δ) *
                (2 * (q : ℝ) * Real.exp ((K : ℝ) * R_bd * ((q : ℝ) * δ)) * ((K : ℝ) * R_bd * δ) ^ 2) := by
            have hmul_le := mul_le_mul hnorm_q hih (norm_nonneg _) (Real.exp_pos _).le
            linarith
        _ = 2 * ((K : ℝ) * R_bd * δ) ^ 2 * (1 + (q : ℝ) * Real.exp ((K : ℝ) * R_bd * (((q + 1 : ℕ) : ℝ) * δ))) := by
            have := congrArg (fun z => 2 * (q : ℝ) * z * ((K : ℝ) * R_bd * δ) ^ 2) hexp_mul
            linarith
        _ ≤ 2 * ((K : ℝ) * R_bd * δ) ^ 2 *
              (((q + 1 : ℕ) : ℝ) * Real.exp ((K : ℝ) * R_bd * (((q + 1 : ℕ) : ℝ) * δ))) := by
            apply mul_le_mul_of_nonneg_left _ (by positivity)
            push_cast at hexp_ge1 ⊢
            nlinarith
        _ = 2 * ((q + 1 : ℕ) : ℝ) * Real.exp ((K : ℝ) * R_bd * (((q + 1 : ℕ) : ℝ) * δ)) *
              ((K : ℝ) * R_bd * δ) ^ 2 := by ring
  have hfinal := hind N le_rfl
  have hpref_eq : W_pref N le_rfl = W_tot := by
    simp only [W_pref, W_tot]
    congr 1; congr 1; funext p; congr 1; ext; simp only [Fin.val_rev]; omega
  rwa [hNδ, hpref_eq] at hfinal

/-- Rewriting a flat reversed product of length `M₀ * B` as a nested reversed product over `Fin M₀` and `Fin B`. -/
lemma prod_fin_mul_rev {α : Type*} [Monoid α] (M₀ B : ℕ) (f : Fin (M₀ * B) → α) :
    (List.ofFn (fun p : Fin (M₀ * B) => f p.rev)).prod =
    (List.ofFn (fun a : Fin M₀ =>
      (List.ofFn (fun i : Fin B =>
        f ⟨a.rev.val * B + i.rev.val, by
          have ha := a.rev.isLt; have hi := i.rev.isLt
          calc a.rev.val * B + i.rev.val < a.rev.val * B + B := by omega
            _ = (a.rev.val + 1) * B := by ring
            _ ≤ M₀ * B := Nat.mul_le_mul_right B ha⟩)).prod)).prod := by
  induction M₀ with
  | zero => simp
  | succ M₀ ih =>
    rw [List.ofFn_succ, List.prod_cons]
    have hsplit_list :
        List.ofFn (fun p : Fin ((M₀ + 1) * B) => f p.rev) =
        List.ofFn (fun i : Fin B =>
          f ⟨(0 : Fin (M₀ + 1)).rev.val * B + i.rev.val, by
            have hi := i.rev.isLt
            have h0 : (0 : Fin (M₀ + 1)).rev.val = M₀ := by simp [Fin.val_rev]
            rw [h0]
            calc M₀ * B + i.rev.val < M₀ * B + B := by omega
              _ = (M₀ + 1) * B := by ring⟩) ++
        List.ofFn (fun p : Fin (M₀ * B) =>
          f ⟨p.rev.val, by have := p.rev.isLt; nlinarith⟩) := by
      apply List.ext_getElem
      · simp; ring
      · intro k hk1 hk2
        simp only [List.length_ofFn] at hk1
        rw [List.getElem_ofFn, List.getElem_append]
        split_ifs with hlt
        · rw [List.getElem_ofFn]
          simp only [List.length_ofFn] at hlt
          congr 1; ext
          simp only [Fin.val_rev, Fin.val_zero]
          have hM : (M₀ + 1 - (0 + 1)) * B = M₀ * B := by simp
          have hMB : (M₀ + 1) * B = M₀ * B + B := by ring
          rw [hM, hMB]; omega
        · rw [List.getElem_ofFn]
          simp only [List.length_ofFn] at hlt
          congr 1; ext
          simp only [Fin.val_rev, List.length_ofFn]
          have hMB : (M₀ + 1) * B = M₀ * B + B := by ring
          rw [hMB]; omega
    rw [hsplit_list, List.prod_append]
    congr 1
    rw [ih (fun p => f ⟨p.val, by have := p.isLt; nlinarith⟩)]
    congr 1; congr 1; funext a; congr 1; congr 1; funext i; congr 1; ext
    simp only [Fin.val_rev, Fin.val_succ]
    congr 1; congr 1; omega

/-! ============================================================================
    Section 4: Block/bond cut geometry and interaction-picture decomposition
    ============================================================================ -/

/-! ### Part 1: Block and bond cut geometry -/

/-- The `j`-th cut position (`j : Fin (L + 2)`), starting at `a` with step `r`. -/
def cutPos (a r : ℕ) {L : ℕ} (j : Fin (L + 2)) : ℕ :=
  a + j.val * r

/-- The `L + 3` contiguous blocks partitioning `Fin (a + b)`. -/
def blkSet (a b r L : ℕ) (m : Fin (L + 3)) : Finset (Fin (a + b)) :=
  if m.val = 0 then
    Finset.univ.filter (fun x : Fin (a + b) => x.val < a)
  else if m.val ≤ L + 1 then
    Finset.univ.filter (fun x : Fin (a + b) =>
      a + (m.val - 1) * r ≤ x.val ∧ x.val < a + m.val * r)
  else
    Finset.univ.filter (fun x : Fin (a + b) => a + (L + 1) * r ≤ x.val)

lemma blkSet_zero (a b r L : ℕ) :
    blkSet a b r L 0 = leftSites (a + b) a := by
  simp [blkSet, leftSites]

lemma blkSet_mem_iff {a b r L : ℕ} (m : Fin (L + 3)) (x : Fin (a + b)) :
    x ∈ blkSet a b r L m ↔
      (m.val = 0 ∧ x.val < a) ∨
      (1 ≤ m.val ∧ m.val ≤ L + 1 ∧ a + (m.val - 1) * r ≤ x.val ∧ x.val < a + m.val * r) ∨
      (m.val = L + 2 ∧ a + (L + 1) * r ≤ x.val) := by
  have hm := m.isLt
  unfold blkSet
  split_ifs with h0 hle
  · simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega
  · simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega
  · simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega

lemma blkSet_disjoint {a b r L : ℕ} {m₁ m₂ : Fin (L + 3)} (hne : m₁ ≠ m₂) :
    Disjoint (blkSet a b r L m₁) (blkSet a b r L m₂) := by
  rw [Finset.disjoint_left]
  intro x h1 h2
  rw [blkSet_mem_iff] at h1 h2
  have hv : m₁.val ≠ m₂.val := fun h => hne (Fin.ext h)
  rcases h1 with ⟨h1a, h1b⟩ | ⟨h1a, h1b, h1c, h1d⟩ | ⟨h1a, h1b⟩ <;>
  rcases h2 with ⟨h2a, h2b⟩ | ⟨h2a, h2b, h2c, h2d⟩ | ⟨h2a, h2b⟩
  · omega
  · have : a ≤ a + (m₂.val - 1) * r := Nat.le_add_right _ _; omega
  · have : a ≤ a + (L + 1) * r := Nat.le_add_right _ _; omega
  · have : a ≤ a + (m₁.val - 1) * r := Nat.le_add_right _ _; omega
  · rcases Nat.lt_or_gt_of_ne hv with hlt | hgt
    · have : m₁.val * r ≤ (m₂.val - 1) * r := Nat.mul_le_mul_right r (by omega)
      omega
    · have : m₂.val * r ≤ (m₁.val - 1) * r := Nat.mul_le_mul_right r (by omega)
      omega
  · have : m₁.val * r ≤ (L + 1) * r := Nat.mul_le_mul_right r h1b
    omega
  · have : a ≤ a + (L + 1) * r := Nat.le_add_right _ _; omega
  · have : m₂.val * r ≤ (L + 1) * r := Nat.mul_le_mul_right r h2b
    omega
  · omega

lemma blkSet_exists_mem {a b r L : ℕ} (hr : 1 ≤ r) (x : Fin (a + b)) :
    ∃ m : Fin (L + 3), x ∈ blkSet a b r L m := by
  by_cases hlt : x.val < a
  · exact ⟨0, by rw [blkSet_mem_iff]; left; exact ⟨rfl, hlt⟩⟩
  · by_cases hge : a + (L + 1) * r ≤ x.val
    · exact ⟨⟨L + 2, by omega⟩, by rw [blkSet_mem_iff]; right; right; exact ⟨rfl, hge⟩⟩
    · have hq_lt : (x.val - a) / r < L + 1 := by
        rw [Nat.div_lt_iff_lt_mul (by omega)]
        omega
      refine ⟨⟨(x.val - a) / r + 1, by omega⟩, ?_⟩
      rw [blkSet_mem_iff]; right; left
      have hdiv := Nat.div_add_mod (x.val - a) r
      have hmod := Nat.mod_lt (x.val - a) (show 0 < r by omega)
      have hmul1 : ((x.val - a) / r) * r ≤ x.val - a := by
        rw [mul_comm]; exact Nat.mul_div_le (x.val - a) r
      have hmul2 : x.val - a < ((x.val - a) / r + 1) * r := by
        rw [Nat.add_mul, one_mul, mul_comm ((x.val - a) / r) r]; omega
      refine ⟨Nat.succ_pos _, Nat.succ_le_of_lt hq_lt, ?_, ?_⟩
      · dsimp only; simp only [Nat.add_sub_cancel]; omega
      · dsimp only; omega

lemma blkSet_succ_subset_rightSites (a b r L : ℕ) (m : Fin (L + 2)) :
    blkSet a b r L m.succ ⊆ rightSites (a + b) a := by
  intro x hx
  rw [blkSet_mem_iff] at hx
  simp only [rightSites, Finset.mem_filter, Finset.mem_univ, true_and]
  rcases hx with ⟨h0, _⟩ | ⟨_, _, hlo, _⟩ | ⟨_, hlo⟩
  · simp at h0
  · omega
  · omega

lemma blkSet_mid_card {a b r L : ℕ} (hbL : (L + 1) * r < b) (j : Fin (L + 1)) :
    (blkSet a b r L j.succ.castSucc).card = r := by
  have heq : blkSet a b r L j.succ.castSucc =
      midSites (a + b) (a + j.val * r) (a + (j.val + 1) * r) := by
    ext x
    rw [blkSet_mem_iff]
    simp only [midSites, Finset.mem_filter, Finset.mem_univ, true_and, Fin.val_castSucc, Fin.val_succ,
      Nat.add_sub_cancel]
    have hj := j.isLt
    constructor
    · rintro (⟨h, _⟩ | ⟨_, _, h1, h2⟩ | ⟨h, _⟩) <;> [omega; exact ⟨h1, h2⟩; omega]
    · intro h; right; left; exact ⟨by omega, by omega, h.1, h.2⟩
  rw [heq, card_midSites]
  · have : (j.val + 1) * r = j.val * r + r := by ring
    omega
  · have : j.val * r ≤ (j.val + 1) * r := Nat.mul_le_mul_right r (by omega)
    omega
  · have : (j.val + 1) * r ≤ (L + 1) * r := Nat.mul_le_mul_right r (by omega)
    omega

/-- Support of bond `j : Fin (L + 2)` = union of its two adjacent blocks. -/
def bondSupp (a b r L : ℕ) (j : Fin (L + 2)) : Finset (Fin (a + b)) :=
  blkSet a b r L j.castSucc ∪ blkSet a b r L j.succ

lemma blkSet_castSucc_subset_bondSupp (a b r L : ℕ) (j : Fin (L + 2)) :
    blkSet a b r L j.castSucc ⊆ bondSupp a b r L j :=
  Finset.subset_union_left

lemma blkSet_succ_subset_bondSupp (a b r L : ℕ) (j : Fin (L + 2)) :
    blkSet a b r L j.succ ⊆ bondSupp a b r L j :=
  Finset.subset_union_right

lemma bondSupp_disjoint_blk {a b r L : ℕ} (j : Fin (L + 2)) (m : Fin (L + 3))
    (h1 : m ≠ j.castSucc) (h2 : m ≠ j.succ) :
    Disjoint (blkSet a b r L m) (bondSupp a b r L j) := by
  unfold bondSupp
  exact Finset.disjoint_union_right.mpr ⟨blkSet_disjoint h1, blkSet_disjoint h2⟩

lemma bondSupp_disjoint_far {a b r L : ℕ} {j k : Fin (L + 2)}
    (hfar : j.val + 1 < k.val ∨ k.val + 1 < j.val) :
    Disjoint (bondSupp a b r L j) (bondSupp a b r L k) := by
  unfold bondSupp
  rw [Finset.disjoint_union_left, Finset.disjoint_union_right, Finset.disjoint_union_right]
  refine ⟨⟨blkSet_disjoint (by intro h; have := congrArg Fin.val h; simp at this; omega),
           blkSet_disjoint (by intro h; have := congrArg Fin.val h; simp at this; omega)⟩,
          ⟨blkSet_disjoint (by intro h; have := congrArg Fin.val h; simp at this; omega),
           blkSet_disjoint (by intro h; have := congrArg Fin.val h; simp at this; omega)⟩⟩

lemma blkSet_subset_leftSites_of_le {a b r L : ℕ} (m : Fin (L + 3)) (j : Fin (L + 2))
    (hm : m.val ≤ j.val) :
    blkSet a b r L m ⊆ leftSites (a + b) (cutPos a r j) := by
  intro x hx
  rw [blkSet_mem_iff] at hx
  rw [leftSites, Finset.mem_filter]
  refine ⟨Finset.mem_univ _, ?_⟩
  unfold cutPos
  have hj := j.isLt
  rcases hx with ⟨_, hlt⟩ | ⟨_, _, _, hlt⟩ | ⟨heq, _⟩
  · omega
  · have : m.val * r ≤ j.val * r := Nat.mul_le_mul_right r hm
    omega
  · omega

lemma blkSet_subset_rightSites_of_gt {a b r L : ℕ} (m : Fin (L + 3)) (j : Fin (L + 2))
    (hm : j.val < m.val) :
    blkSet a b r L m ⊆ rightSites (a + b) (cutPos a r j) := by
  intro x hx
  rw [blkSet_mem_iff] at hx
  rw [rightSites, Finset.mem_filter]
  refine ⟨Finset.mem_univ _, ?_⟩
  unfold cutPos
  have hj := j.isLt
  rcases hx with ⟨h0, _⟩ | ⟨_, _, hlo, _⟩ | ⟨_, hlo⟩
  · omega
  · have : j.val * r ≤ (m.val - 1) * r := Nat.mul_le_mul_right r (by omega)
    omega
  · have : j.val * r ≤ (L + 1) * r := Nat.mul_le_mul_right r (by omega)
    omega

lemma bondSupp_subset_leftSites_of_lt {a b r L : ℕ} {j k : Fin (L + 2)} (hjk : j.val < k.val) :
    bondSupp a b r L j ⊆ leftSites (a + b) (cutPos a r k) := by
  unfold bondSupp
  exact Finset.union_subset
    (blkSet_subset_leftSites_of_le j.castSucc k (by simp; omega))
    (blkSet_subset_leftSites_of_le j.succ k (by simp; omega))

lemma bondSupp_subset_rightSites_of_gt {a b r L : ℕ} {j k : Fin (L + 2)} (hjk : k.val < j.val) :
    bondSupp a b r L j ⊆ rightSites (a + b) (cutPos a r k) := by
  unfold bondSupp
  exact Finset.union_subset
    (blkSet_subset_rightSites_of_gt j.castSucc k (by simp; omega))
    (blkSet_subset_rightSites_of_gt j.succ k (by simp; omega))

/-! ### Part 2: Crossing terms and Hamiltonian decomposition -/

def crossesCut {n : ℕ} (c : ℕ) (X : Finset (Fin n)) : Prop :=
  (∃ x ∈ X, x.val < c) ∧ (∃ y ∈ X, c ≤ y.val)

instance instDecidableCrossesCut {n : ℕ} (c : ℕ) (X : Finset (Fin n)) :
    Decidable (crossesCut c X) :=
  inferInstanceAs (Decidable ((∃ x ∈ X, x.val < c) ∧ (∃ y ∈ X, c ≤ y.val)))

lemma crossesCut_subset_bondSupp {d a b r L : ℕ} {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) {X : Finset (Fin (a + b))} (hX : h X ≠ 0)
    (j : Fin (L + 2)) (hc : crossesCut (cutPos a r j) X) :
    X ⊆ bondSupp a b r L j := by
  rcases hc with ⟨⟨x, hx, hxl⟩, ⟨y, hy, hyr⟩⟩
  intro z hz
  have hzx : z.val ≤ x.val + r := hh.range_bound X hX z hz x hx
  have hyz : y.val ≤ z.val + r := hh.range_bound X hX y hy z hz
  have hj := j.isLt
  unfold bondSupp
  rw [Finset.mem_union, blkSet_mem_iff, blkSet_mem_iff]
  by_cases hlt : z.val < cutPos a r j
  · left
    simp only [cutPos] at hlt hxl hyr
    by_cases hj0 : j.val = 0
    · left; refine ⟨by simp [hj0], by simpa [hj0] using hlt⟩
    · right; left
      have hmul : (j.val - 1) * r + r = j.val * r := by
        calc (j.val - 1) * r + r = (j.val - 1 + 1) * r := by ring
          _ = j.val * r := by rw [Nat.sub_add_cancel (by omega)]
      refine ⟨by simp; omega, by simp; omega, ?_, ?_⟩
      · simp only [Fin.val_castSucc]; omega
      · simp only [Fin.val_castSucc]; omega
  · right
    simp only [cutPos] at hlt hxl hyr
    by_cases hjL : j.val = L + 1
    · right; right
      refine ⟨by simp [hjL], by simpa [hjL] using Nat.le_of_not_lt hlt⟩
    · right; left
      have hmul : (j.val + 1) * r = j.val * r + r := by ring
      refine ⟨by simp, by simp; omega, ?_, ?_⟩
      · simp only [Fin.val_succ, Nat.add_sub_cancel]; omega
      · simp only [Fin.val_succ]; omega

lemma crossesCut_unique {d a b r L : ℕ} {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) {X : Finset (Fin (a + b))} (hX : h X ≠ 0)
    {j₁ j₂ : Fin (L + 2)} (h1 : crossesCut (cutPos a r j₁) X) (h2 : crossesCut (cutPos a r j₂) X) :
    j₁ = j₂ := by
  by_contra hne
  have hv : j₁.val ≠ j₂.val := fun hv => hne (Fin.ext hv)
  rcases Nat.lt_or_gt_of_ne hv with hlt | hgt
  · have hsub := crossesCut_subset_bondSupp hh hX j₁ h1
    rcases h2.2 with ⟨y, hy, hyr⟩
    have hyL := bondSupp_subset_leftSites_of_lt hlt (hsub hy)
    simp only [leftSites, Finset.mem_filter, Finset.mem_univ, true_and] at hyL
    omega
  · have hsub := crossesCut_subset_bondSupp hh hX j₂ h2
    rcases h1.2 with ⟨y, hy, hyr⟩
    have hyL := bondSupp_subset_leftSites_of_lt hgt (hsub hy)
    simp only [leftSites, Finset.mem_filter, Finset.mem_univ, true_and] at hyL
    omega

lemma not_crossesCut_subset_blkSet {d a b r L : ℕ} (hr : 1 ≤ r) {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) {X : Finset (Fin (a + b))} (hX : h X ≠ 0)
    (hnc : ∀ j : Fin (L + 2), ¬ crossesCut (cutPos a r j) X) :
    ∃ m : Fin (L + 3), X ⊆ blkSet a b r L m := by
  have hne : X ≠ ∅ := fun h0 => hX (h0 ▸ hh.empty)
  obtain ⟨x₀, hx₀⟩ := Finset.nonempty_iff_ne_empty.mpr hne
  obtain ⟨m, hm⟩ := blkSet_exists_mem (a := a) (b := b) (L := L) hr x₀
  refine ⟨m, fun z hz => ?_⟩
  have hsame : ∀ j : Fin (L + 2), (z.val < cutPos a r j ↔ x₀.val < cutPos a r j) := by
    intro j
    have hncj := hnc j
    unfold crossesCut at hncj
    constructor
    · intro hzl
      by_contra hxr
      exact hncj ⟨⟨z, hz, hzl⟩, ⟨x₀, hx₀, Nat.le_of_not_lt hxr⟩⟩
    · intro hxl
      by_contra hzr
      exact hncj ⟨⟨x₀, hx₀, hxl⟩, ⟨z, hz, Nat.le_of_not_lt hzr⟩⟩
  rw [blkSet_mem_iff] at hm ⊢
  rcases hm with ⟨hm0, hxlt⟩ | ⟨hm1, hm2, hxlo, hxhi⟩ | ⟨hmL, hxlo⟩
  · left
    have h0 := (hsame 0).mpr (by simpa [cutPos] using hxlt)
    exact ⟨hm0, by simpa [cutPos] using h0⟩
  · right; left
    let j1 : Fin (L + 2) := ⟨m.val - 1, by omega⟩
    let j2 : Fin (L + 2) := ⟨m.val, by omega⟩
    have h1 := mt (hsame j1).mp (by simp only [j1, cutPos]; omega)
    have h2 := (hsame j2).mpr (by simp only [j2, cutPos]; exact hxhi)
    simp only [j1, j2, cutPos] at h1 h2
    exact ⟨hm1, hm2, by omega, h2⟩
  · right; right
    let jL : Fin (L + 2) := ⟨L + 1, by omega⟩
    have hL' := mt (hsame jL).mp (by simp only [jL, cutPos]; omega)
    simp only [jL, cutPos] at hL'
    exact ⟨hmL, by omega⟩

lemma subset_blkSet_not_crossesCut {a b r L : ℕ} {X : Finset (Fin (a + b))}
    {m : Fin (L + 3)} (hsub : X ⊆ blkSet a b r L m) (j : Fin (L + 2)) :
    ¬ crossesCut (cutPos a r j) X := by
  intro hc
  by_cases hmj : m.val ≤ j.val
  · rcases hc.2 with ⟨y, hy, hyr⟩
    have hyL := blkSet_subset_leftSites_of_le m j hmj (hsub hy)
    simp only [leftSites, Finset.mem_filter, Finset.mem_univ, true_and] at hyL
    omega
  · rcases hc.1 with ⟨x, hx, hxl⟩
    have hxR := blkSet_subset_rightSites_of_gt m j (by omega) (hsub hx)
    simp only [rightSites, Finset.mem_filter, Finset.mem_univ, true_and] at hxR
    omega

/-- Local matrix for all terms crossing cut `j`, lifted to `bondSupp a b r L j`. -/
def bondLocal {d a b r L : ℕ} (h : LocalTerms d (a + b)) (j : Fin (L + 2)) :
    Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
  ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
    if hX : X ⊆ bondSupp a b r L j then liftLocal hX (h X) else 0

lemma embedTerm_bondLocal {d a b r L : ℕ} {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) (j : Fin (L + 2)) :
    embedTerm (bondSupp a b r L j) (bondLocal (a := a) (b := b) (r := r) (L := L) h j) =
      ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
        embedTerm X (h X) := by
  classical
  unfold bondLocal
  rw [embedTerm_sum]
  apply Finset.sum_congr rfl; intro X hX
  have hc : crossesCut (cutPos a r j) X := (Finset.mem_filter.mp hX).2
  by_cases hzero : h X = 0
  · split_ifs with hsub
    · rw [embedTerm_liftLocal, hzero, embedTerm_zero]
    · rw [hzero, embedTerm_zero, embedTerm_zero]
  · have hsub : X ⊆ bondSupp a b r L j := crossesCut_subset_bondSupp hh hzero j hc
    simp only [hsub, ↓reduceDIte]
    exact embedTerm_liftLocal hsub (h X)

lemma norm_bondLocal_le {d a b r L : ℕ} {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) (j : Fin (L + 2)) :
    ‖bondLocal (a := a) (b := b) (r := r) (L := L) h j‖ ≤ (r : ℝ) := by
  classical
  let W : Finset (Fin (a + b)) :=
    Finset.univ.filter (fun s : Fin (a + b) =>
      a + j.val * r ≤ s.val ∧ s.val < a + (j.val + 1) * r)
  have hW_card : W.card ≤ r := by
    have hbij : W.card ≤ (Finset.range r).card := by
      refine Finset.card_le_card_of_injOn (fun s : Fin (a + b) => s.val - (a + j.val * r)) ?_ ?_
      · intro s hs
        simp only [W, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hs
        have : (j.val + 1) * r = j.val * r + r := by ring
        refine Finset.mem_coe.mpr (Finset.mem_range.mpr ?_)
        dsimp only; omega
      · intro s₁ h₁ s₂ h₂ heq
        simp only [W, Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at h₁ h₂
        dsimp only at heq
        exact Fin.ext (by omega)
    simpa using hbij
  unfold bondLocal
  calc ‖∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
          if hX : X ⊆ bondSupp a b r L j then liftLocal hX (h X) else 0‖
      ≤ ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
          ‖if hX : X ⊆ bondSupp a b r L j then liftLocal hX (h X) else 0‖ := norm_sum_le _ _
    _ ≤ ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
          ‖h X‖ := by
        apply Finset.sum_le_sum; intro X _
        split_ifs with hX
        · exact norm_liftLocal_le hX (h X)
        · rw [norm_zero]; exact norm_nonneg _
    _ ≤ ∑ s ∈ W, ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => s ∈ X), ‖h X‖ := by
        have hswap :
            ∑ s ∈ W, ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => s ∈ X), ‖h X‖ =
            ∑ X : Finset (Fin (a + b)), ((W.filter (fun s => s ∈ X)).card : ℝ) * ‖h X‖ := by
          simp_rw [Finset.sum_filter]
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro X _
          rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
        rw [hswap]
        calc ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X), ‖h X‖
            ≤ ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
                ((W.filter (fun s => s ∈ X)).card : ℝ) * ‖h X‖ := by
              apply Finset.sum_le_sum; intro X hX
              have hc : crossesCut (cutPos a r j) X := (Finset.mem_filter.mp hX).2
              by_cases hzero : h X = 0
              · rw [hzero, norm_zero, mul_zero]
              · rcases hc with ⟨⟨x, hx, hxl⟩, ⟨y, hy, hyr⟩⟩
                have hyx : y.val ≤ x.val + r := hh.range_bound X hzero y hy x hx
                have hyW : y ∈ W.filter (fun s => s ∈ X) := by
                  simp only [W, cutPos, Finset.mem_filter, Finset.mem_univ, true_and] at hxl hyr ⊢
                  have : (j.val + 1) * r = j.val * r + r := by ring
                  exact ⟨⟨hyr, by omega⟩, hy⟩
                have hpos : (1 : ℝ) ≤ ((W.filter (fun s => s ∈ X)).card : ℝ) := by
                  exact_mod_cast Finset.card_pos.mpr ⟨y, hyW⟩
                nlinarith [norm_nonneg (h X)]
          _ ≤ ∑ X : Finset (Fin (a + b)), ((W.filter (fun s => s ∈ X)).card : ℝ) * ‖h X‖ :=
              Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
                (fun _ _ _ => mul_nonneg (Nat.cast_nonneg _) (norm_nonneg _))
    _ ≤ ∑ _s ∈ W, (1 : ℝ) := Finset.sum_le_sum (fun s _ => hh.strength s)
    _ = (W.card : ℝ) := by simp
    _ ≤ (r : ℝ) := by exact_mod_cast hW_card

lemma bondLocal_measurable {d a b r L : ℕ} {h : ℝ → LocalTerms d (a + b)}
    {ψ₀ : State d (a + b)} {ψ : ℝ → State d (a + b)}
    (hev : DrivenEvolution r h ψ₀ ψ) (j : Fin (L + 2))
    (u v : bondSupp a b r L j → Fin d) :
    AEStronglyMeasurable
      (fun s => bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j u v)
      (volume.restrict (Ici 0)) := by
  classical
  unfold bondLocal
  simp only [Matrix.sum_apply]
  refine Finset.aestronglyMeasurable_fun_sum _ (fun X _ => ?_)
  by_cases hsub : X ⊆ bondSupp a b r L j
  · have hterm : (fun s => (if hX : X ⊆ bondSupp a b r L j then liftLocal hX (h s X) else 0) u v) =
        (fun s => liftLocal hsub (h s X) u v) := by
      funext s; simp only [hsub, ↓reduceDIte]
    rw [hterm]
    simp only [liftLocal]
    by_cases hc : ∀ k : bondSupp a b r L j, k.val ∉ X → u k = v k
    · simp only [ite_eq_left_iff.mpr (fun hn => absurd hc hn)]
      exact hev.terms_measurable X _ _
    · simp only [ite_eq_right_iff.mpr (fun h => absurd h hc)]
      exact aestronglyMeasurable_const
  · have hterm : (fun s => (if hX : X ⊆ bondSupp a b r L j then liftLocal hX (h s X) else 0) u v) =
        fun _ => 0 := by
      funext s; simp only [hsub, ↓reduceDIte]; rfl
    rw [hterm]; exact aestronglyMeasurable_const

lemma bondLocal_hermitian {d a b r L : ℕ} {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) (j : Fin (L + 2)) :
    (bondLocal (a := a) (b := b) (r := r) (L := L) h j).IsHermitian := by
  classical
  unfold bondLocal
  refine isHermitian_finset_sum _ _ (fun X _ => ?_)
  split_ifs with hX
  · exact liftLocal_hermitian hX (hh.hermitian X)
  · simp

lemma hamiltonian_cut_decomp {d a b r L : ℕ} (hr : 1 ≤ r) {h : LocalTerms d (a + b)}
    (hh : BoundedInteraction r h) :
    hamiltonian h =
      (∑ m : Fin (L + 3), embedTerm (blkSet a b r L m) (blockHamiltonian h (blkSet a b r L m))) +
      (∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j)
        (bondLocal (a := a) (b := b) (r := r) (L := L) h j)) := by
  classical
  simp_rw [embedTerm_blockHamiltonian, embedTerm_bondLocal hh]
  -- Drop `X = ∅` from block sums and use pairwise disjointness of all `L + 3` block families
  -- and `L + 2` crossing families on nonzero terms.
  let blkFam (m : Fin (L + 3)) : Finset (Finset (Fin (a + b))) :=
    Finset.univ.filter (fun X => X ⊆ blkSet a b r L m ∧ h X ≠ 0)
  let crossFam (j : Fin (L + 2)) : Finset (Finset (Fin (a + b))) :=
    Finset.univ.filter (fun X => crossesCut (cutPos a r j) X ∧ h X ≠ 0)
  have hblk_eq : ∀ m : Fin (L + 3),
      ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => X ⊆ blkSet a b r L m),
        embedTerm X (h X) =
      ∑ X ∈ blkFam m, embedTerm X (h X) := by
    intro m; symm
    refine Finset.sum_subset (fun X hX => ?_) (fun X hX hnot => ?_)
    · simp only [blkFam, Finset.mem_filter, Finset.mem_univ, true_and] at hX ⊢; exact hX.1
    · simp only [blkFam, Finset.mem_filter, Finset.mem_univ, true_and, not_and, not_not] at hX hnot
      rw [hnot hX, embedTerm_zero]
  have hcross_eq : ∀ j : Fin (L + 2),
      ∑ X ∈ Finset.univ.filter (fun X : Finset (Fin (a + b)) => crossesCut (cutPos a r j) X),
        embedTerm X (h X) =
      ∑ X ∈ crossFam j, embedTerm X (h X) := by
    intro j; symm
    refine Finset.sum_subset (fun X hX => ?_) (fun X hX hnot => ?_)
    · simp only [crossFam, Finset.mem_filter, Finset.mem_univ, true_and] at hX ⊢; exact hX.1
    · simp only [crossFam, Finset.mem_filter, Finset.mem_univ, true_and, not_and, not_not] at hX hnot
      rw [hnot hX, embedTerm_zero]
  simp_rw [hblk_eq, hcross_eq]
  have hblk_disj : Set.PairwiseDisjoint (↑(Finset.univ : Finset (Fin (L + 3)))) blkFam := by
    intro m₁ _ m₂ _ hne
    rw [Function.onFun, Finset.disjoint_left]
    intro X h1 h2
    simp only [blkFam, Finset.mem_filter] at h1 h2
    have hXne : X ≠ ∅ := fun h0 => h1.2.2 (h0 ▸ hh.empty)
    obtain ⟨x, hx⟩ := Finset.nonempty_iff_ne_empty.mpr hXne
    exact Finset.disjoint_left.mp (blkSet_disjoint hne) (h1.2.1 hx) (h2.2.1 hx)
  have hcross_disj : Set.PairwiseDisjoint (↑(Finset.univ : Finset (Fin (L + 2)))) crossFam := by
    intro j₁ _ j₂ _ hne
    rw [Function.onFun, Finset.disjoint_left]
    intro X h1 h2
    simp only [crossFam, Finset.mem_filter] at h1 h2
    exact hne (crossesCut_unique hh h1.2.2 h1.2.1 h2.2.1)
  rw [← Finset.sum_biUnion hblk_disj, ← Finset.sum_biUnion hcross_disj]
  have hdisj_bc : Disjoint (Finset.univ.biUnion blkFam) (Finset.univ.biUnion crossFam) := by
    rw [Finset.disjoint_left]; intro X h1 h2
    rw [Finset.mem_biUnion] at h1 h2
    rcases h1 with ⟨m, _, hm⟩; rcases h2 with ⟨j, _, hj⟩
    simp only [blkFam, crossFam, Finset.mem_filter] at hm hj
    exact subset_blkSet_not_crossesCut hm.2.1 j hj.2.1
  rw [← Finset.sum_union hdisj_bc]
  unfold hamiltonian
  symm
  refine Finset.sum_subset (Finset.subset_univ _) (fun X _ hnot => ?_)
  by_cases hzero : h X = 0
  · rw [hzero, embedTerm_zero]
  · exfalso; apply hnot
    by_cases hcr : ∃ j : Fin (L + 2), crossesCut (cutPos a r j) X
    · rcases hcr with ⟨j, hj⟩
      exact Finset.mem_union_right _ (Finset.mem_biUnion.mpr
        ⟨j, Finset.mem_univ j, Finset.mem_filter.mpr ⟨Finset.mem_univ X, hj, hzero⟩⟩)
    · push_neg at hcr
      obtain ⟨m, hm⟩ := not_crossesCut_subset_blkSet hr hh hzero hcr
      exact Finset.mem_union_left _ (Finset.mem_biUnion.mpr
        ⟨m, Finset.mem_univ m, Finset.mem_filter.mpr ⟨Finset.mem_univ X, hm, hzero⟩⟩)

/-! ### Part 3: Block unitary `U₀` and interaction picture -/

/-- Conjugation of `M` by a product of pairwise commuting unitaries where all factors
except `j₁, j₂` commute with `M`. -/
lemma conj_list_prod_pair {ι : Type*} [Fintype ι] [DecidableEq ι] {K : ℕ}
    (U : Fin K → Matrix ι ι ℂ) (j₁ j₂ : Fin K) (hj : j₁ ≠ j₂)
    (hunit : ∀ m, (U m)ᴴ * U m = 1)
    (hcomm : ∀ m₁ m₂, m₁ ≠ m₂ → U m₁ * U m₂ = U m₂ * U m₁)
    (hcommH : ∀ m₁ m₂, m₁ ≠ m₂ → (U m₁)ᴴ * U m₂ = U m₂ * (U m₁)ᴴ)
    (hcommHH : ∀ m₁ m₂, m₁ ≠ m₂ → (U m₁)ᴴ * (U m₂)ᴴ = (U m₂)ᴴ * (U m₁)ᴴ) :
    ∀ (l : List (Fin K)), l.Nodup →
    ∀ (M : Matrix ι ι ℂ), (∀ m, m ≠ j₁ → m ≠ j₂ → U m * M = M * U m) →
      (l.map U).prodᴴ * M * (l.map U).prod =
        (if j₂ ∈ l then (U j₂)ᴴ else 1) * (if j₁ ∈ l then (U j₁)ᴴ else 1) * M *
        (if j₁ ∈ l then U j₁ else 1) * (if j₂ ∈ l then U j₂ else 1)
  | [], _, M, _ => by simp
  | a :: rest, hnd, M, hM => by
    rw [List.nodup_cons] at hnd
    rcases hnd with ⟨ha_not, hrest_nd⟩
    simp only [List.map_cons, List.prod_cons, Matrix.conjTranspose_mul]
    have hassoc :
        (rest.map U).prodᴴ * (U a)ᴴ * M * (U a * (rest.map U).prod) =
        (rest.map U).prodᴴ * ((U a)ᴴ * M * U a) * (rest.map U).prod := by
      simp only [Matrix.mul_assoc]
    rw [hassoc]
    by_cases ha1 : a = j₁
    · subst ha1
      have ha2 : a ≠ j₂ := hj
      have hM' : ∀ m, m ≠ a → m ≠ j₂ → U m * ((U a)ᴴ * M * U a) = ((U a)ᴴ * M * U a) * U m := by
        intro m hm1 hm2
        calc U m * ((U a)ᴴ * M * U a)
            = (U m * (U a)ᴴ) * M * U a := by simp only [Matrix.mul_assoc]
          _ = ((U a)ᴴ * U m) * M * U a := by rw [(hcommH a m hm1.symm).symm]
          _ = (U a)ᴴ * (U m * M) * U a := by simp only [Matrix.mul_assoc]
          _ = (U a)ᴴ * (M * U m) * U a := by rw [hM m hm1 hm2]
          _ = (U a)ᴴ * M * (U m * U a) := by simp only [Matrix.mul_assoc]
          _ = (U a)ᴴ * M * (U a * U m) := by rw [hcomm m a hm1]
          _ = ((U a)ᴴ * M * U a) * U m := by simp only [Matrix.mul_assoc]
      rw [conj_list_prod_pair U a j₂ hj hunit hcomm hcommH hcommHH rest hrest_nd _ hM']
      simp only [ha_not, ↓reduceIte, List.mem_cons, true_or, ha2.symm, false_or,
        mul_one, one_mul, Matrix.mul_assoc]
    · by_cases ha2 : a = j₂
      · subst ha2
        have hM' : ∀ m, m ≠ j₁ → m ≠ a → U m * ((U a)ᴴ * M * U a) = ((U a)ᴴ * M * U a) * U m := by
          intro m hm1 hm2
          calc U m * ((U a)ᴴ * M * U a)
              = (U m * (U a)ᴴ) * M * U a := by simp only [Matrix.mul_assoc]
            _ = ((U a)ᴴ * U m) * M * U a := by rw [(hcommH a m hm2.symm).symm]
            _ = (U a)ᴴ * (U m * M) * U a := by simp only [Matrix.mul_assoc]
            _ = (U a)ᴴ * (M * U m) * U a := by rw [hM m hm1 hm2]
            _ = (U a)ᴴ * M * (U m * U a) := by simp only [Matrix.mul_assoc]
            _ = (U a)ᴴ * M * (U a * U m) := by rw [hcomm m a hm2]
            _ = ((U a)ᴴ * M * U a) * U m := by simp only [Matrix.mul_assoc]
        rw [conj_list_prod_pair U j₁ a hj hunit hcomm hcommH hcommHH rest hrest_nd _ hM']
        have hne1 : j₁ ≠ a := Ne.symm ha1
        simp only [ha_not, ↓reduceIte, List.mem_cons, true_or, hne1, false_or,
          mul_one, one_mul]
        by_cases hj1 : j₁ ∈ rest
        · simp only [hj1, ↓reduceIte]
          calc (U j₁)ᴴ * ((U a)ᴴ * M * U a) * U j₁
              = ((U j₁)ᴴ * (U a)ᴴ) * M * (U a * U j₁) := by simp only [Matrix.mul_assoc]
            _ = ((U a)ᴴ * (U j₁)ᴴ) * M * (U j₁ * U a) := by
                rw [hcommHH j₁ a hj, hcomm a j₁ hj.symm]
            _ = (U a)ᴴ * (U j₁)ᴴ * M * U j₁ * U a := by simp only [Matrix.mul_assoc]
        · simp only [hj1, ↓reduceIte, mul_one, one_mul]
      · have hcancel : (U a)ᴴ * M * U a = M := by
          rw [Matrix.mul_assoc, ← hM a ha1 ha2, ← Matrix.mul_assoc, hunit a, one_mul]
        rw [hcancel, conj_list_prod_pair U j₁ j₂ hj hunit hcomm hcommH hcommHH rest hrest_nd M hM]
        simp only [List.mem_cons, Ne.symm ha1, Ne.symm ha2, false_or]

/-- Unitary product of pairwise commuting unitaries. -/
lemma list_prod_unitary {ι : Type*} [Fintype ι] [DecidableEq ι]
    (l : List (Matrix ι ι ℂ)) (hunit : ∀ A ∈ l, Aᴴ * A = 1) :
    l.prodᴴ * l.prod = 1 ∧ l.prod * l.prodᴴ = 1 := by
  have h1 : l.prodᴴ * l.prod = 1 := by
    induction l with
    | nil => simp
    | cons A rest ih =>
      simp only [List.prod_cons, Matrix.conjTranspose_mul]
      calc rest.prodᴴ * Aᴴ * (A * rest.prod)
          = rest.prodᴴ * (Aᴴ * A) * rest.prod := by simp only [Matrix.mul_assoc]
        _ = rest.prodᴴ * rest.prod := by rw [hunit A List.mem_cons_self, mul_one]
        _ = 1 := ih (fun B hB => hunit B (List.mem_cons_of_mem A hB))
  exact ⟨h1, mul_eq_one_comm.mp h1⟩

/-- Conjugation transpose as an `ℝ`-continuous linear map on L2-operator-normed matrices. -/
def matrixConjTransposeCLM (ι : Type*) [Fintype ι] [DecidableEq ι] :
    Matrix ι ι ℂ →L[ℝ] Matrix ι ι ℂ :=
  ({ toFun := fun M => Mᴴ
     map_add' := fun _ _ => Matrix.conjTranspose_add _ _
     map_smul' := fun c M => by
       ext u v; simp [Matrix.conjTranspose_apply, Complex.real_smul] } :
    Matrix ι ι ℂ →ₗ[ℝ] Matrix ι ι ℂ).toContinuousLinearMap

/-- Lifting a local matrix from `X` to `Y ⊇ X` as an `ℝ`-continuous linear map. -/
def liftLocalCLM {d n : ℕ} {X Y : Finset (Fin n)} (hXY : X ⊆ Y) :
    Matrix (X → Fin d) (X → Fin d) ℂ →L[ℝ] Matrix (Y → Fin d) (Y → Fin d) ℂ :=
  ({ toFun := liftLocal hXY
     map_add' := fun A B => by
       ext u v; simp only [liftLocal, Matrix.add_apply]; split_ifs <;> simp
     map_smul' := fun c A => by
       ext u v; simp only [liftLocal, Matrix.smul_apply, RingHom.id_apply, Complex.real_smul]
       split_ifs <;> simp } :
    Matrix (X → Fin d) (X → Fin d) ℂ →ₗ[ℝ] Matrix (Y → Fin d) (Y → Fin d) ℂ).toContinuousLinearMap

/-- Complete interaction-picture setup for `L + 2` cuts at `a, a + r, ..., a + (L + 1) * r`. -/
lemma interaction_picture_setup {d a b r L : ℕ} (hr : 1 ≤ r)
    {h : ℝ → LocalTerms d (a + b)} {φ : Fin (a + b) → Fin d → ℂ}
    {ψ : ℝ → State d (a + b)}
    (hφ : normalizedSites φ) (hev : DrivenEvolution r h (productState φ) ψ)
    {t : ℝ} (ht : 0 ≤ t) :
    ∃ (U₀ : ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ)
      (B_loc : (j : Fin (L + 2)) → ℝ →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
      (U₀_L : Matrix (leftSites (a + b) a → Fin d) (leftSites (a + b) a → Fin d) ℂ)
      (U₀_R : Matrix (rightSites (a + b) a → Fin d) (rightSites (a + b) a → Fin d) ℂ),
      let φ_int : ℝ → State d (a + b) := fun s => (U₀ s)ᴴ *ᵥ ψ s
      (∀ s, 0 ≤ s → (U₀ s)ᴴ * U₀ s = 1 ∧ U₀ s * (U₀ s)ᴴ = 1) ∧
      U₀ t = embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R ∧
      ψ t = U₀ t *ᵥ φ_int t ∧
      φ_int 0 = productState φ ∧
      (∀ x, ContinuousOn (fun s => φ_int s x) (uIcc 0 t)) ∧
      (∀ s, 0 ≤ s → s ≤ t → ‖WithLp.toLp 2 (φ_int s)‖ = 1) ∧
      (∀ j, IntervalIntegrable (B_loc j) volume 0 t) ∧
      (∀ j s, 0 ≤ s → s ≤ t → ‖B_loc j s‖ ≤ (r : ℝ)) ∧
      (∀ s, 0 ≤ s → s ≤ t → ∀ x,
        φ_int s x = φ_int 0 x +
          ∫ u in (0 : ℝ)..s,
            (((-Complex.I) • ∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j) (B_loc j u)) *ᵥ
              φ_int u) x) := by
  classical
  let U_blk : (m : Fin (L + 3)) → ℝ → Matrix (blkSet a b r L m → Fin d) (blkSet a b r L m → Fin d) ℂ :=
    fun m => picardPropagator (fun s => blockHamiltonian (h s) (blkSet a b r L m))
  have hU_blk : ∀ m : Fin (L + 3),
      ContinuousOn (U_blk m) (Ici 0) ∧
      (∀ s, 0 ≤ s → U_blk m s = 1 + ∫ u in (0 : ℝ)..s,
        ((-Complex.I) • blockHamiltonian (h u) (blkSet a b r L m)) * U_blk m u) ∧
      (∀ s, 0 ≤ s → (U_blk m s)ᴴ * U_blk m s = 1 ∧ U_blk m s * (U_blk m s)ᴴ = 1) ∧
      (∀ s, 0 ≤ s → ‖U_blk m s‖ ≤ 1) :=
    fun m => picardPropagator_spec (fun s => blockHamiltonian (h s) (blkSet a b r L m))
      (Nat.cast_nonneg (a + b))
      (fun s hs => blockHamiltonian_hermitian (hev.local_at s hs) (blkSet a b r L m))
      (blockHamiltonian_measurable hev (blkSet a b r L m))
      (fun s hs => norm_blockHamiltonian_le (hev.local_at s hs) (blkSet a b r L m))
  let U_emb : Fin (L + 3) → ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
    fun m s => embedTerm (blkSet a b r L m) (U_blk m s)
  let U₀ : ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
    fun s => (List.ofFn (fun m : Fin (L + 3) => U_emb m s)).prod
  have hU_emb_cont : ∀ m, ContinuousOn (U_emb m) (Ici 0) := by
    intro m
    obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) (blkSet a b r L m)
    exact (Lm.toContinuousLinearMap.continuous.comp_continuousOn (hU_blk m).1).congr
      (fun s _ => (hLm (U_blk m s)).symm)
  have hU_emb_unit : ∀ m s, 0 ≤ s → (U_emb m s)ᴴ * U_emb m s = 1 ∧ U_emb m s * (U_emb m s)ᴴ = 1 := by
    intro m s hs
    have h1 : (U_emb m s)ᴴ * U_emb m s = 1 := by
      simp only [U_emb, embedTerm_conjTranspose, ← embedTerm_mul_clean,
        ((hU_blk m).2.2.1 s hs).1, embedTerm_one]
    exact ⟨h1, mul_eq_one_comm.mp h1⟩
  have hU₀_unit : ∀ s, 0 ≤ s → (U₀ s)ᴴ * U₀ s = 1 ∧ U₀ s * (U₀ s)ᴴ = 1 := by
    intro s hs
    refine list_prod_unitary _ (fun A hA => ?_)
    rw [List.mem_ofFn] at hA; rcases hA with ⟨m, rfl⟩
    exact (hU_emb_unit m s hs).1
  have hU₀_cont : ContinuousOn U₀ (Ici 0) := by
    have hlist : ∀ (l : List (ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ)),
        (∀ f ∈ l, ContinuousOn f (Ici 0)) →
        ContinuousOn (fun s => (l.map (fun f => f s)).prod) (Ici 0) := by
      intro l hl
      induction l with
      | nil => simp [continuousOn_const]
      | cons f fs ih_l =>
        simp only [List.map_cons, List.prod_cons]
        exact (hl f List.mem_cons_self).mul (ih_l (fun g hg => hl g (List.mem_cons_of_mem f hg)))
    have heq : U₀ = fun s => ((List.ofFn (fun m : Fin (L + 3) => U_emb m)).map (fun f => f s)).prod := by
      funext s; simp only [U₀, List.map_ofFn]; rfl
    rw [heq]
    exact hlist _ (by intro f hf; rw [List.mem_ofFn] at hf; rcases hf with ⟨m, rfl⟩; exact hU_emb_cont m)
  let H_blk : Fin (L + 3) → ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
    fun m s => embedTerm (blkSet a b r L m) (blockHamiltonian (h s) (blkSet a b r L m))
  have hU_emb_int_eq : ∀ m s, 0 ≤ s →
      U_emb m s = 1 + ∫ u in (0 : ℝ)..s, ((-Complex.I) • H_blk m u) * U_emb m u := by
    intro m s hs
    have heq := congrArg (embedTerm (blkSet a b r L m)) ((hU_blk m).2.1 s hs)
    rw [embedTerm_add, embedTerm_one] at heq
    have hint : IntervalIntegrable
        (fun u => ((-Complex.I) • blockHamiltonian (h u) (blkSet a b r L m)) * U_blk m u) volume 0 s :=
      (intervalIntegrable_const_smul (-Complex.I)
        (matrix_intervalIntegrable_of_bounded _ hs (blockHamiltonian_measurable hev _)
          (fun u hu => norm_blockHamiltonian_le (hev.local_at u hu) _))).mul_continuousOn
        ((hU_blk m).1.mono (by rw [uIcc_of_le hs]; exact fun u hu => hu.1))
    rw [← intervalIntegral_embedTerm (blkSet a b r L m) _ hint] at heq
    rw [show U_emb m s = embedTerm (blkSet a b r L m) (U_blk m s) from rfl, heq]
    congr 1; apply intervalIntegral.integral_congr; intro u _; dsimp only
    rw [embedTerm_mul_clean, embedTerm_smul]
  have hU₀_eq : ∀ s, 0 ≤ s →
      U₀ s = 1 + ∫ u in (0 : ℝ)..s, ((-Complex.I) • ∑ m : Fin (L + 3), H_blk m u) * U₀ u := by
    intro s hs
    have hprod := prod_commuting_propagators U_emb (fun m u => (-Complex.I) • H_blk m u)
      (fun m₁ m₂ hne t₁ t₂ => embedTerm_comm_of_disjoint (blkSet_disjoint hne) _ _)
      (fun m₁ m₂ hne t₁ t₂ => by
        rw [Matrix.mul_smul, Matrix.smul_mul, embedTerm_comm_of_disjoint (blkSet_disjoint hne)])
      (fun m T hT => by
        obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) (blkSet a b r L m)
        let CL := (Lm.restrictScalars ℝ).toContinuousLinearMap
        have hCL : ∀ K, CL K = embedTerm (blkSet a b r L m) K := hLm
        have hH_int := intervalIntegrable_const_smul (-Complex.I)
          (matrix_intervalIntegrable_of_bounded
            (fun u => blockHamiltonian (h u) (blkSet a b r L m)) hT
            (blockHamiltonian_measurable hev (blkSet a b r L m))
            (fun u hu => norm_blockHamiltonian_le (hev.local_at u hu) (blkSet a b r L m)))
        refine (clm_intervalIntegrable_comp CL hH_int).congr_ae (Filter.Eventually.of_forall (fun u => ?_))
        dsimp only; rw [hCL, embedTerm_smul])
      hU_emb_cont
      (fun m => by
        have h0 : U_blk m 0 = 1 := by have := (hU_blk m).2.1 0 le_rfl; simpa [U_blk] using this
        simp only [U_emb, h0, embedTerm_one])
      hU_emb_int_eq s hs
    rw [show U₀ s = (List.ofFn (fun m : Fin (L + 3) => U_emb m s)).prod from rfl, hprod]
    congr 1; apply intervalIntegral.integral_congr; intro u _; dsimp only [U₀]
    rw [Finset.smul_sum]
  -- Rotated local bond operators `B_loc j s`
  let U_pair : (j : Fin (L + 2)) → ℝ →
      Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
    fun j s =>
      liftLocal (blkSet_castSucc_subset_bondSupp a b r L j) (U_blk j.castSucc s) *
      liftLocal (blkSet_succ_subset_bondSupp a b r L j) (U_blk j.succ s)
  let B_loc : (j : Fin (L + 2)) → ℝ →
      Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
    fun j s => (U_pair j s)ᴴ * bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j * U_pair j s
  have hU_pair_cont : ∀ j, ContinuousOn (U_pair j) (Ici 0) := fun j =>
    ((liftLocalCLM (d := d) (blkSet_castSucc_subset_bondSupp a b r L j)).continuous.comp_continuousOn
      (hU_blk j.castSucc).1).mul
      ((liftLocalCLM (d := d) (blkSet_succ_subset_bondSupp a b r L j)).continuous.comp_continuousOn
        (hU_blk j.succ).1)
  have hU_pair_norm : ∀ j s, 0 ≤ s → ‖U_pair j s‖ ≤ 1 ∧ ‖(U_pair j s)ᴴ‖ ≤ 1 := by
    intro j s hs
    have h1 : ‖U_pair j s‖ ≤ 1 := by
      calc ‖U_pair j s‖
          ≤ ‖liftLocal (blkSet_castSucc_subset_bondSupp a b r L j) (U_blk j.castSucc s)‖ *
            ‖liftLocal (blkSet_succ_subset_bondSupp a b r L j) (U_blk j.succ s)‖ := norm_mul_le _ _
        _ ≤ ‖U_blk j.castSucc s‖ * ‖U_blk j.succ s‖ :=
            mul_le_mul (norm_liftLocal_le _ _) (norm_liftLocal_le _ _) (norm_nonneg _) (norm_nonneg _)
        _ ≤ 1 * 1 := mul_le_mul ((hU_blk j.castSucc).2.2.2 s hs) ((hU_blk j.succ).2.2.2 s hs)
            (norm_nonneg _) zero_le_one
        _ = 1 := one_mul 1
    have h2 : ‖(U_pair j s)ᴴ‖ ≤ 1 := by
      have hU_adj : ∀ m, ‖(U_blk m s)ᴴ‖ ≤ 1 := fun m => by
        have hsq := Matrix.l2_opNorm_conjTranspose_mul_self (U_blk m s)ᴴ
        rw [Matrix.conjTranspose_conjTranspose, ((hU_blk m).2.2.1 s hs).2] at hsq
        have hnorm1 : ‖(1 : Matrix (blkSet a b r L m → Fin d) (blkSet a b r L m → Fin d) ℂ)‖ ≤ 1 := by
          by_cases hne : Nonempty (blkSet a b r L m → Fin d)
          · exact le_of_eq norm_one
          · have : Subsingleton (Matrix (blkSet a b r L m → Fin d) (blkSet a b r L m → Fin d) ℂ) :=
              ⟨fun x y => by ext i; exact False.elim (hne ⟨i⟩)⟩
            rw [Subsingleton.elim (1 : Matrix _ _ ℂ) 0, norm_zero]; exact zero_le_one
        nlinarith [norm_nonneg (U_blk m s)ᴴ]
      have hlift_conj : ∀ {X Y : Finset (Fin (a + b))} (hXY : X ⊆ Y)
          (K : Matrix (X → Fin d) (X → Fin d) ℂ), (liftLocal hXY K)ᴴ = liftLocal hXY Kᴴ := by
        intro X Y hXY K; ext u v; simp only [Matrix.conjTranspose_apply, liftLocal]
        have hiff : (∀ k : Y, k.val ∉ X → v k = u k) ↔ (∀ k : Y, k.val ∉ X → u k = v k) :=
          ⟨fun hc k hk => (hc k hk).symm, fun hc k hk => (hc k hk).symm⟩
        by_cases hc : ∀ k : Y, k.val ∉ X → u k = v k
        · rw [ite_eq_left_iff.mpr (fun hn => absurd (hiff.mpr hc) hn),
              ite_eq_left_iff.mpr (fun hn => absurd hc hn)]
        · rw [ite_eq_right (fun hc' => absurd (hiff.mp hc') hc),
              ite_eq_right (fun hc' => absurd hc' hc), star_zero]
      change ‖(liftLocal (blkSet_castSucc_subset_bondSupp a b r L j) (U_blk j.castSucc s) *
          liftLocal (blkSet_succ_subset_bondSupp a b r L j) (U_blk j.succ s))ᴴ‖ ≤ 1
      rw [Matrix.conjTranspose_mul, hlift_conj, hlift_conj]
      calc ‖liftLocal (blkSet_succ_subset_bondSupp a b r L j) (U_blk j.succ s)ᴴ *
              liftLocal (blkSet_castSucc_subset_bondSupp a b r L j) (U_blk j.castSucc s)ᴴ‖
          ≤ ‖liftLocal (blkSet_succ_subset_bondSupp a b r L j) (U_blk j.succ s)ᴴ‖ *
            ‖liftLocal (blkSet_castSucc_subset_bondSupp a b r L j) (U_blk j.castSucc s)ᴴ‖ := norm_mul_le _ _
        _ ≤ ‖(U_blk j.succ s)ᴴ‖ * ‖(U_blk j.castSucc s)ᴴ‖ :=
            mul_le_mul (norm_liftLocal_le _ _) (norm_liftLocal_le _ _) (norm_nonneg _) (norm_nonneg _)
        _ ≤ 1 * 1 := mul_le_mul (hU_adj j.succ) (hU_adj j.castSucc) (norm_nonneg _) zero_le_one
        _ = 1 := one_mul 1
    exact ⟨h1, h2⟩
  have hB_loc_bd : ∀ j s, 0 ≤ s → s ≤ t → ‖B_loc j s‖ ≤ (r : ℝ) := by
    intro j s hs _
    have hnb : ‖bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j‖ ≤ (r : ℝ) :=
      norm_bondLocal_le (hev.local_at s hs) j
    calc ‖B_loc j s‖
        ≤ ‖(U_pair j s)ᴴ * bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j‖ * ‖U_pair j s‖ :=
          norm_mul_le _ _
      _ ≤ (‖(U_pair j s)ᴴ‖ * ‖bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j‖) * ‖U_pair j s‖ :=
          mul_le_mul_of_nonneg_right (norm_mul_le _ _) (norm_nonneg _)
      _ ≤ (1 * (r : ℝ)) * 1 := by
          apply mul_le_mul _ (hU_pair_norm j s hs).1 (norm_nonneg _) (by positivity)
          exact mul_le_mul (hU_pair_norm j s hs).2 hnb (norm_nonneg _) zero_le_one
      _ = (r : ℝ) := by ring
  have hB_loc_int : ∀ j, IntervalIntegrable (B_loc j) volume 0 t := by
    intro j
    have hbond_int : IntervalIntegrable
        (fun s => bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j) volume 0 t :=
      matrix_intervalIntegrable_of_bounded _ ht (bondLocal_measurable hev j)
        (fun s hs => norm_bondLocal_le (hev.local_at s hs) j)
    have hUp_u : ContinuousOn (U_pair j) (uIcc 0 t) :=
      (hU_pair_cont j).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1)
    have hUpH_u : ContinuousOn (fun s => (U_pair j s)ᴴ) (uIcc 0 t) :=
      (matrixConjTransposeCLM (bondSupp a b r L j → Fin d)).continuous.comp_continuousOn hUp_u
    exact (hbond_int.continuousOn_mul hUpH_u).mul_continuousOn hUp_u
  have hB_conj : ∀ j s, 0 ≤ s →
      (U₀ s)ᴴ * embedTerm (bondSupp a b r L j) (bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j) * U₀ s =
        embedTerm (bondSupp a b r L j) (B_loc j s) := by
    intro j s hs
    have hlist_eq : List.ofFn (fun m : Fin (L + 3) => U_emb m s) =
        (List.finRange (L + 3)).map (fun m => U_emb m s) :=
      List.ofFn_eq_map
    have hne_j : j.castSucc ≠ j.succ := by
      intro hc; have := congrArg Fin.val hc; simp at this
    have hconj := conj_list_prod_pair (fun m => U_emb m s) j.castSucc j.succ hne_j
      (fun m => (hU_emb_unit m s hs).1)
      (fun m₁ m₂ hne => embedTerm_comm_of_disjoint (blkSet_disjoint hne) _ _)
      (fun m₁ m₂ hne => by
        simp only [U_emb, embedTerm_conjTranspose]
        exact embedTerm_comm_of_disjoint (blkSet_disjoint hne) _ _)
      (fun m₁ m₂ hne => by
        simp only [U_emb, embedTerm_conjTranspose]
        exact embedTerm_comm_of_disjoint (blkSet_disjoint hne) _ _)
      (List.finRange (L + 3)) (List.nodup_finRange (L + 3))
      (embedTerm (bondSupp a b r L j) (bondLocal (a := a) (b := b) (r := r) (L := L) (h s) j))
      (fun m h1 h2 => embedTerm_comm_of_disjoint (bondSupp_disjoint_blk j m h1 h2) _ _)
    rw [show U₀ s = ((List.finRange (L + 3)).map (fun m => U_emb m s)).prod by
      simp only [U₀, hlist_eq]]
    rw [hconj]
    simp only [List.mem_finRange, ↓reduceIte]
    have hUp_emb : embedTerm (bondSupp a b r L j) (U_pair j s) = U_emb j.castSucc s * U_emb j.succ s := by
      simp only [U_pair, U_emb, embedTerm_mul_clean, embedTerm_liftLocal]
    have hUpH_emb : embedTerm (bondSupp a b r L j) (U_pair j s)ᴴ =
        (U_emb j.succ s)ᴴ * (U_emb j.castSucc s)ᴴ := by
      rw [← embedTerm_conjTranspose, hUp_emb, Matrix.conjTranspose_mul]
    simp only [B_loc, embedTerm_mul_clean, hUp_emb, hUpH_emb, Matrix.mul_assoc]
  -- Factorization of `U₀ t` across cut `a`
  let U₀_L : Matrix (leftSites (a + b) a → Fin d) (leftSites (a + b) a → Fin d) ℂ :=
    liftLocal (show blkSet a b r L 0 ⊆ leftSites (a + b) a by rw [blkSet_zero]) (U_blk 0 t)
  have hU₀_L_emb : embedTerm (leftSites (a + b) a) U₀_L = U_emb 0 t :=
    embedTerm_liftLocal _ (U_blk 0 t)
  let U₀_R : Matrix (rightSites (a + b) a → Fin d) (rightSites (a + b) a → Fin d) ℂ :=
    (List.ofFn (fun m : Fin (L + 2) =>
      liftLocal (blkSet_succ_subset_rightSites a b r L m) (U_blk m.succ t))).prod
  have hU₀_R_emb : embedTerm (rightSites (a + b) a) U₀_R =
      (List.ofFn (fun m : Fin (L + 2) => U_emb m.succ t)).prod := by
    have hlist_emb : ∀ (l : List (Matrix (rightSites (a + b) a → Fin d)
        (rightSites (a + b) a → Fin d) ℂ)),
        embedTerm (rightSites (a + b) a) l.prod =
          (l.map (embedTerm (rightSites (a + b) a))).prod := by
      intro l
      induction l with
      | nil => simp [embedTerm_one]
      | cons A rest ih => simp [embedTerm_mul_clean, ih]
    rw [show U₀_R = _ from rfl, hlist_emb, List.map_ofFn]
    congr 1; congr 1; funext m
    exact embedTerm_liftLocal (blkSet_succ_subset_rightSites a b r L m) (U_blk m.succ t)
  have hU₀_fact : U₀ t = embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R := by
    rw [hU₀_L_emb, hU₀_R_emb]
    simp only [U₀, List.ofFn_succ, List.prod_cons]
  -- Interaction picture state `φ_int`
  let φ_int : ℝ → State d (a + b) := fun s => (U₀ s)ᴴ *ᵥ ψ s
  have hU₀_0 : U₀ 0 = 1 := by have := hU₀_eq 0 le_rfl; simpa using this
  have hψ0 : ψ 0 = productState φ := by
    funext x; have := hev.integral_equation 0 le_rfl x; simpa using this
  have hφ_int_0 : φ_int 0 = productState φ := by
    simp [φ_int, hU₀_0, hψ0]
  have hψ_t_eq : ψ t = U₀ t *ᵥ φ_int t := by
    simp only [φ_int, Matrix.mulVec_mulVec, (hU₀_unit t ht).2, Matrix.one_mulVec]
  have hφ_int_cont : ∀ x, ContinuousOn (fun s => φ_int s x) (uIcc 0 t) := by
    intro x
    have hU₀H_cont : ContinuousOn (fun s => (U₀ s)ᴴ) (uIcc 0 t) :=
      (matrixConjTransposeCLM (Configurations d (a + b))).continuous.comp_continuousOn
        (hU₀_cont.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
    simp only [φ_int, Matrix.mulVec, dotProduct]
    refine continuousOn_finsetSum Finset.univ (fun y _ => ?_)
    exact (matrix_entry_continuousOn hU₀H_cont x y).mul
      ((hev.state_continuous y).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
  have hφ_int_norm : ∀ s, 0 ≤ s → s ≤ t → ‖WithLp.toLp 2 (φ_int s)‖ = 1 := by
    intro s hs _
    have hsq : ‖WithLp.toLp 2 (φ_int s)‖ ^ 2 = 1 := by
      rw [EuclideanSpace.norm_sq_eq]
      have hC : ((∑ x : Configurations d (a + b), ‖φ_int s x‖ ^ 2 : ℝ) : ℂ) =
          ((∑ x : Configurations d (a + b), ‖ψ s x‖ ^ 2 : ℝ) : ℂ) := by
        push_cast
        have hl : ∀ v : State d (a + b), ∑ x : Configurations d (a + b), (‖v x‖ ^ 2 : ℂ) = star v ⬝ᵥ v := by
          intro v; simp only [dotProduct, Pi.star_apply]
          apply Finset.sum_congr rfl; intro x _
          rw [← starRingEnd_apply, Complex.conj_mul']
        rw [hl, hl]
        simp only [φ_int, Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose,
          Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul, (hU₀_unit s hs).2, Matrix.vecMul_one]
      have hR : ∑ x : Configurations d (a + b), ‖φ_int s x‖ ^ 2 =
          ∑ x : Configurations d (a + b), ‖ψ s x‖ ^ 2 := by exact_mod_cast hC
      simpa using hR.trans (drivenEvolution_norm_sq hφ hev hs)
    nlinarith [norm_nonneg (WithLp.toLp 2 (φ_int s))]
  -- Integral equation for `φ_int`
  have hHblk_herm : ∀ s, 0 ≤ s → (∑ m : Fin (L + 3), H_blk m s).IsHermitian := by
    intro s hs
    refine isHermitian_finset_sum Finset.univ _ (fun m _ => ?_)
    simp only [H_blk, Matrix.IsHermitian, embedTerm_conjTranspose,
      (blockHamiltonian_hermitian (hev.local_at s hs) (blkSet a b r L m)).eq]
  have hHblk_int : IntervalIntegrable (fun s => (-Complex.I) • ∑ m : Fin (L + 3), H_blk m s) volume 0 t := by
    refine intervalIntegrable_const_smul (-Complex.I) (intervalIntegrable_finset_sum Finset.univ H_blk (fun m _ => ?_))
    obtain ⟨Lm, hLm⟩ := embedTerm_linearMap_apply (d := d) (blkSet a b r L m)
    let CL := (Lm.restrictScalars ℝ).toContinuousLinearMap
    have hH_m := matrix_intervalIntegrable_of_bounded _ ht (blockHamiltonian_measurable hev (blkSet a b r L m))
      (fun u hu => norm_blockHamiltonian_le (hev.local_at u hu) _)
    exact (clm_intervalIntegrable_comp CL hH_m).congr_ae (Filter.Eventually.of_forall (fun u => hLm _))
  have hU₀_int : IntervalIntegrable (fun s => ((-Complex.I) • ∑ m : Fin (L + 3), H_blk m s) * U₀ s) volume 0 t :=
    hHblk_int.mul_continuousOn (hU₀_cont.mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1))
  have hU₀H_int : IntervalIntegrable (fun s => (U₀ s)ᴴ * (Complex.I • ∑ m : Fin (L + 3), H_blk m s)) volume 0 t := by
    refine (clm_intervalIntegrable_comp (matrixConjTransposeCLM (Configurations d (a + b))) hU₀_int).congr_ae ?_
    filter_upwards [ae_restrict_mem measurableSet_uIoc] with s hs
    have hs0 : 0 ≤ s := by rw [uIoc_of_le ht] at hs; exact le_of_lt hs.1
    change (((-Complex.I) • ∑ m : Fin (L + 3), H_blk m s) * U₀ s)ᴴ = _
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hHblk_herm s hs0).eq]
    simp
  have hH_full_int : IntervalIntegrable (fun s => (-Complex.I) • hamiltonian (h s)) volume 0 t := by
    have hH_meas : ∀ x y, AEStronglyMeasurable (fun s => hamiltonian (h s) x y) (volume.restrict (Ici 0)) := by
      intro x y; unfold hamiltonian; simp only [Matrix.sum_apply]
      refine Finset.aestronglyMeasurable_fun_sum _ (fun X _ => ?_)
      simp only [embedTerm]
      by_cases hc : ∀ j : Fin (a + b), j ∉ X → x j = y j
      · simp only [ite_eq_left_iff.mpr (fun hn => absurd hc hn)]; exact hev.terms_measurable X _ _
      · simp only [ite_eq_right_iff.mpr (fun h => absurd h hc)]; exact aestronglyMeasurable_const
    have hH_bd : ∀ s, 0 ≤ s → ‖hamiltonian (h s)‖ ≤ ((a + b : ℕ) : ℝ) := by
      intro s hs
      have hfull : hamiltonian (h s) = embedTerm Finset.univ (blockHamiltonian (h s) Finset.univ) := by
        rw [embedTerm_blockHamiltonian]; unfold hamiltonian; congr 1; ext X; simp
      rw [hfull]; exact (norm_embedTerm_le _ _).trans (norm_blockHamiltonian_le (hev.local_at s hs) _)
    exact intervalIntegrable_const_smul (-Complex.I) (matrix_intervalIntegrable_of_bounded _ ht hH_meas hH_bd)
  have hψ_int : ∀ x : Configurations d (a + b),
      IntervalIntegrable (fun s => -Complex.I * (hamiltonian (h s) *ᵥ ψ s) x) volume 0 t := by
    intro x
    simp only [Matrix.mulVec, dotProduct, Finset.mul_sum]
    refine intervalIntegrable_finset_sum Finset.univ
      (fun y s => -Complex.I * (hamiltonian (h s) x y * ψ s y)) (fun y _ => ?_)
    have hHb : IntervalIntegrable (fun s => -Complex.I * hamiltonian (h s) x y) volume 0 t := by
      have := intervalIntegrable_matrix_entry _ hH_full_int x y
      simpa [Matrix.smul_apply, smul_eq_mul] using this
    have hψy : ContinuousOn (fun s => ψ s y) (uIcc 0 t) :=
      (hev.state_continuous y).mono (by rw [uIcc_of_le ht]; exact fun s hs => hs.1)
    simpa [mul_assoc] using hHb.mul_continuousOn hψy
  have hφ_int_eq : ∀ s, 0 ≤ s → s ≤ t → ∀ x,
      φ_int s x = φ_int 0 x +
        ∫ u in (0 : ℝ)..s,
          (((-Complex.I) • ∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j) (B_loc j u)) *ᵥ
            φ_int u) x := by
    intro s hs0 hst x
    have hsub_U₀H : IntervalIntegrable (fun u => (U₀ u)ᴴ * (Complex.I • ∑ m : Fin (L + 3), H_blk m u)) volume 0 s :=
      hU₀H_int.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs0, hst⟩))
    have hsub_ψ : ∀ y, IntervalIntegrable (fun u => -Complex.I * (hamiltonian (h u) *ᵥ ψ u) y) volume 0 s :=
      fun y => (hψ_int y).mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact ⟨hs0, hst⟩))
    have hmv := matrix_integral_mulVec_eq (A := fun u => (U₀ u)ᴴ) (v := ψ) hs0 hsub_U₀H hsub_ψ
      (fun u hu => by
        have hsub : IntervalIntegrable (fun v => ((-Complex.I) • ∑ m : Fin (L + 3), H_blk m v) * U₀ v) volume 0 u :=
          hU₀_int.mono_set (uIcc_subset_uIcc left_mem_uIcc (by rw [uIcc_of_le ht]; exact ⟨hu.1, hu.2.trans hst⟩))
        have heq := congrArg Matrix.conjTranspose (hU₀_eq u hu.1)
        rw [Matrix.conjTranspose_add, Matrix.conjTranspose_one,
          intervalIntegral_conjTranspose _ hsub] at heq
        rw [hU₀_0, Matrix.conjTranspose_one, heq]
        congr 1; apply intervalIntegral.integral_congr; intro v hv
        dsimp only
        have hv0 : 0 ≤ v := by rw [uIcc_of_le hu.1] at hv; exact hv.1
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_smul, (hHblk_herm v hv0).eq]
        simp)
      (fun u hu y => by rw [hψ0]; exact hev.integral_equation u hu.1 y) x
    change ((U₀ s)ᴴ *ᵥ ψ s) x = ((U₀ 0)ᴴ *ᵥ ψ 0) x + _
    rw [hmv]
    congr 1
    apply intervalIntegral.integral_congr; intro u hu
    dsimp only
    have hu0 : 0 ≤ u := by rw [uIcc_of_le hs0] at hu; exact hu.1
    have hfun : (fun y => -Complex.I * (hamiltonian (h u) *ᵥ ψ u) y) =
        (-Complex.I) • (hamiltonian (h u) *ᵥ ψ u) := rfl
    rw [hfun, Matrix.mulVec_smul, Matrix.mul_smul, Matrix.smul_mulVec, Matrix.mulVec_mulVec]
    have hdecomp := hamiltonian_cut_decomp (a := a) (b := b) (L := L) hr (hev.local_at u hu0)
    have hmat_eq : (U₀ u)ᴴ * (∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j)
        (bondLocal (a := a) (b := b) (r := r) (L := L) (h u) j)) =
      (∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j) (B_loc j u)) * (U₀ u)ᴴ := by
      rw [Matrix.mul_sum, Finset.sum_mul]
      apply Finset.sum_congr rfl; intro j _
      rw [← hB_conj j u hu0, Matrix.mul_assoc, Matrix.mul_assoc, (hU₀_unit u hu0).2, Matrix.mul_one]
    have hcancel :
        (Complex.I • (((U₀ u)ᴴ * ∑ m : Fin (L + 3), H_blk m u) *ᵥ ψ u)) +
        ((-Complex.I) • (((U₀ u)ᴴ * hamiltonian (h u)) *ᵥ ψ u)) =
        ((-Complex.I) • ∑ j : Fin (L + 2), embedTerm (bondSupp a b r L j) (B_loc j u)) *ᵥ φ_int u := by
      rw [hdecomp]
      simp only [H_blk, Matrix.mul_add, Matrix.add_mulVec, smul_add]
      rw [neg_smul, add_neg_cancel_left, hmat_eq, Matrix.smul_mulVec, ← Matrix.mulVec_mulVec]
    have hcon := congrFun hcancel x
    simpa [Pi.add_apply] using hcon
  exact ⟨U₀, B_loc, U₀_L, U₀_R, hU₀_unit, hU₀_fact, hψ_t_eq, hφ_int_0, hφ_int_cont,
    hφ_int_norm, hB_loc_int, hB_loc_bd, hφ_int_eq⟩

/-! ============================================================================
    Section 5: Dyadic tree/forest factorization and bucket cut-shifting
    ============================================================================ -/

/-! ### Part 1: Finite product expansions and norm bounds -/

lemma list_prod_one_add {R : Type*} [Ring R] :
    ∀ (K : ℕ) (X : Fin K → R),
      (List.ofFn (fun j : Fin K => (1 : R) + X j)).prod =
        ∑ s : Fin K → Bool, (List.ofFn (fun j : Fin K => if s j then X j else 1)).prod
  | 0, X => by
    have huniq : (Finset.univ : Finset (Fin 0 → Bool)) = {Fin.elim0} := by
      ext s; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]; funext i; exact Fin.elim0 i
    rw [huniq]; simp
  | K + 1, X => by
    rw [List.ofFn_succ, List.prod_cons, list_prod_one_add K (fun j => X j.succ),
      add_mul, one_mul, Finset.mul_sum]
    let e : (Bool × (Fin K → Bool)) ≃ (Fin (K + 1) → Bool) :=
      { toFun := fun p => Fin.cons p.1 p.2
        invFun := fun s => (s 0, fun j => s j.succ)
        left_inv := fun ⟨b, t⟩ => by ext <;> simp
        right_inv := fun s => by funext i; refine Fin.cases (by simp) (fun j => by simp) i }
    rw [← Fintype.sum_equiv e _ _ (fun _ => rfl), Fintype.sum_prod_type]
    rw [Fintype.sum_bool, add_comm]
    congr 1
    · apply Finset.sum_congr rfl; intro t _
      simp [e, List.ofFn_succ]
    · apply Finset.sum_congr rfl; intro t _
      simp [e, List.ofFn_succ]

lemma list_prod_sum {R : Type*} [Ring R] {α : Type*} [Fintype α] :
    ∀ (K : ℕ) (f : Fin K → α → R),
      (List.ofFn (fun k : Fin K => ∑ x : α, f k x)).prod =
        ∑ g : Fin K → α, (List.ofFn (fun k : Fin K => f k (g k))).prod
  | 0, f => by
    have huniq : (Finset.univ : Finset (Fin 0 → α)) = {Fin.elim0} := by
      ext g; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]; funext i; exact Fin.elim0 i
    rw [huniq]; simp
  | K + 1, f => by
    rw [List.ofFn_succ, List.prod_cons, list_prod_sum K (fun k => f k.succ), Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    let e : (α × (Fin K → α)) ≃ (Fin (K + 1) → α) :=
      { toFun := fun p => Fin.cons p.1 p.2
        invFun := fun g => (g 0, fun k => g k.succ)
        left_inv := fun ⟨x, t⟩ => by ext <;> simp
        right_inv := fun g => by funext i; refine Fin.cases (by simp) (fun k => by simp) i }
    rw [← Fintype.sum_equiv e _ _ (fun _ => rfl), Fintype.sum_prod_type]
    apply Finset.sum_congr rfl; intro x _
    apply Finset.sum_congr rfl; intro t _
    simp [e, List.ofFn_succ]

lemma list_prod_norm_le {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι] :
    ∀ (l : List (Matrix ι ι ℂ)), ‖l.prod‖ ≤ (l.map norm).prod
  | [] => by simp [norm_one]
  | A :: rest => by
    simp only [List.prod_cons, List.map_cons]
    exact (norm_mul_le A rest.prod).trans
      (mul_le_mul_of_nonneg_left (list_prod_norm_le rest) (norm_nonneg A))

lemma list_map_ofFn_prod_eq {α : Type*} [CommMonoid α] (K : ℕ) (f : Fin K → α) :
    ((List.ofFn f).prod) = ∏ j : Fin K, f j := by
  induction K with
  | zero => simp
  | succ K ih => rw [List.ofFn_succ, List.prod_cons, Fin.prod_univ_succ, ih]

/-- Micro-step product definitions for `L + 2` bonds over `M₀` blocks of `2 ^ D` substeps. -/
def stepOp {ι : Type*} [Fintype ι] [DecidableEq ι] {K : ℕ}
    (G : Fin K → Matrix ι ι ℂ) (s : Fin K → Bool) : Matrix ι ι ℂ :=
  (List.ofFn (fun j : Fin K => if s j.rev then G j.rev else 1)).prod

def treeOp {ι : Type*} [Fintype ι] [DecidableEq ι] {K h : ℕ}
    (G : Fin K → Fin (2 ^ h) → Matrix ι ι ℂ) (S : Fin K → Fin (2 ^ h) → Bool) : Matrix ι ι ℂ :=
  (List.ofFn (fun i : Fin (2 ^ h) => stepOp (fun j => G j i.rev) (fun j => S j i.rev))).prod

def totalTerm {ι : Type*} [Fintype ι] [DecidableEq ι] {K M₀ D : ℕ}
    (G : Fin K → Fin M₀ → Fin (2 ^ D) → Matrix ι ι ℂ)
    (S : Fin K → Fin M₀ → Fin (2 ^ D) → Bool) : Matrix ι ι ℂ :=
  (List.ofFn (fun a : Fin M₀ => treeOp (fun j => G j a.rev) (fun j => S j a.rev))).prod

lemma nested_prod_one_add_expand {ι : Type*} [Fintype ι] [DecidableEq ι] {K M₀ D : ℕ}
    (G : Fin K → Fin M₀ → Fin (2 ^ D) → Matrix ι ι ℂ) :
    (List.ofFn (fun a : Fin M₀ =>
      (List.ofFn (fun i : Fin (2 ^ D) =>
        (List.ofFn (fun j : Fin K => (1 : Matrix ι ι ℂ) + G j.rev a.rev i.rev)).prod)).prod)).prod =
    ∑ S : Fin K → Fin M₀ → Fin (2 ^ D) → Bool, totalTerm G S := by
  have hstep : ∀ (a : Fin M₀) (i : Fin (2 ^ D)),
      (List.ofFn (fun j : Fin K => (1 : Matrix ι ι ℂ) + G j.rev a i)).prod =
        ∑ s : Fin K → Bool, stepOp (fun j => G j a i) s := by
    intro a i
    rw [list_prod_one_add K (fun j => G j.rev a i)]
    let eRev : (Fin K → Bool) ≃ (Fin K → Bool) :=
      { toFun := fun s j => s j.rev
        invFun := fun s j => s j.rev
        left_inv := fun s => by funext j; simp
        right_inv := fun s => by funext j; simp }
    rw [← Fintype.sum_equiv eRev
      (fun s => (List.ofFn (fun j : Fin K => if s j then G j.rev a i else 1)).prod)
      (fun s => stepOp (fun j => G j a i) s)
      (fun s => by simp only [stepOp, eRev, Equiv.coe_fn_mk, Fin.rev_rev])]
  simp_rw [hstep]
  have hblock : ∀ a : Fin M₀,
      (List.ofFn (fun i : Fin (2 ^ D) =>
        ∑ s : Fin K → Bool, stepOp (fun j => G j a i.rev) s)).prod =
      ∑ Sa : Fin K → Fin (2 ^ D) → Bool, treeOp (fun j => G j a) Sa := by
    intro a
    rw [list_prod_sum (2 ^ D) (fun i s => stepOp (fun j => G j a i.rev) s)]
    let eBlk : (Fin (2 ^ D) → Fin K → Bool) ≃ (Fin K → Fin (2 ^ D) → Bool) :=
      { toFun := fun f j i => f i.rev j
        invFun := fun Sa i j => Sa j i.rev
        left_inv := fun f => by funext i j; simp
        right_inv := fun Sa => by funext j i; simp }
    exact Fintype.sum_equiv eBlk _ (fun Sa => treeOp (fun j => G j a) Sa) (fun f => by
      simp [treeOp, eBlk])
  simp_rw [hblock]
  rw [list_prod_sum M₀ (fun a Sa => treeOp (fun j => G j a.rev) Sa)]
  let eTot : (Fin M₀ → Fin K → Fin (2 ^ D) → Bool) ≃ (Fin K → Fin M₀ → Fin (2 ^ D) → Bool) :=
    { toFun := fun F j a i => F a.rev j i
      invFun := fun S a j i => S j a.rev i
      left_inv := fun F => by funext a j i; simp
      right_inv := fun S => by funext j a i; simp }
  exact Fintype.sum_equiv eTot _ (fun S => totalTerm G S) (fun F => by simp [totalTerm, eTot])

lemma norm_totalTerm_le {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι] {K M₀ D : ℕ}
    (G : Fin K → Fin M₀ → Fin (2 ^ D) → Matrix ι ι ℂ) {w : ℝ} (hw : 0 ≤ w)
    (hG : ∀ j a i, ‖G j a i‖ ≤ w) (S : Fin K → Fin M₀ → Fin (2 ^ D) → Bool) :
    ‖totalTerm G S‖ ≤
      ∏ j : Fin K, ∏ a : Fin M₀, ∏ i : Fin (2 ^ D), if S j a i then w else (1 : ℝ) := by
  have hstep_le : ∀ (a : Fin M₀) (i : Fin (2 ^ D)),
      ‖stepOp (fun j => G j a i) (fun j => S j a i)‖ ≤
        ∏ j : Fin K, if S j a i then w else (1 : ℝ) := by
    intro a i
    calc ‖stepOp (fun j => G j a i) (fun j => S j a i)‖
        ≤ ((List.ofFn (fun j : Fin K => if S j.rev a i then G j.rev a i else 1)).map norm).prod :=
          list_prod_norm_le _
      _ = ∏ j : Fin K, ‖if S j.rev a i then G j.rev a i else (1 : Matrix ι ι ℂ)‖ := by
          rw [List.map_ofFn, list_map_ofFn_prod_eq]; rfl
      _ ≤ ∏ j : Fin K, if S j.rev a i then w else (1 : ℝ) := by
          apply prod_le_prod_real
          · intro j _; exact norm_nonneg _
          · intro j _; cases S j.rev a i
            · simp [norm_one]
            · simp [hG j.rev a i]
      _ = ∏ j : Fin K, if S j a i then w else (1 : ℝ) :=
          Equiv.prod_comp Fin.revPerm (fun j => if S j a i then w else (1 : ℝ))
  have htree_le : ∀ (a : Fin M₀),
      ‖treeOp (fun j => G j a) (fun j => S j a)‖ ≤
        ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a i then w else (1 : ℝ) := by
    intro a
    calc ‖treeOp (fun j => G j a) (fun j => S j a)‖
        ≤ ((List.ofFn (fun i : Fin (2 ^ D) =>
            stepOp (fun j => G j a i.rev) (fun j => S j a i.rev))).map norm).prod :=
          list_prod_norm_le _
      _ = ∏ i : Fin (2 ^ D), ‖stepOp (fun j => G j a i.rev) (fun j => S j a i.rev)‖ := by
          rw [List.map_ofFn, list_map_ofFn_prod_eq]; rfl
      _ ≤ ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a i.rev then w else (1 : ℝ) := by
          apply prod_le_prod_real
          · intro i _; exact norm_nonneg _
          · intro i _; exact hstep_le a i.rev
      _ = ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a i then w else (1 : ℝ) :=
          Equiv.prod_comp Fin.revPerm (fun i => ∏ j : Fin K, if S j a i then w else (1 : ℝ))
  calc ‖totalTerm G S‖
      ≤ ((List.ofFn (fun a : Fin M₀ => treeOp (fun j => G j a.rev) (fun j => S j a.rev))).map norm).prod :=
        list_prod_norm_le _
    _ = ∏ a : Fin M₀, ‖treeOp (fun j => G j a.rev) (fun j => S j a.rev)‖ := by
        rw [List.map_ofFn, list_map_ofFn_prod_eq]; rfl
    _ ≤ ∏ a : Fin M₀, ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a.rev i then w else (1 : ℝ) := by
        apply prod_le_prod_real
        · intro a _; exact norm_nonneg _
        · intro a _; exact htree_le a.rev
    _ = ∏ a : Fin M₀, ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a i then w else (1 : ℝ) :=
        Equiv.prod_comp Fin.revPerm (fun a => ∏ i : Fin (2 ^ D), ∏ j : Fin K, if S j a i then w else (1 : ℝ))
    _ = ∏ j : Fin K, ∏ a : Fin M₀, ∏ i : Fin (2 ^ D), if S j a i then w else (1 : ℝ) := by
        simp_rw [Finset.prod_comm (s := (Finset.univ : Finset (Fin (2 ^ D))))]
        rw [Finset.prod_comm]

/-! ### Part 2: Dyadic splitting of `treeOp` and cut separation at bond `k = jstar + 1` -/

lemma treeOp_split {ι : Type*} [Fintype ι] [DecidableEq ι] {K h : ℕ}
    (G : Fin K → Fin (2 ^ (h + 1)) → Matrix ι ι ℂ)
    (S : Fin K → Fin (2 ^ (h + 1)) → Bool) :
    treeOp G S =
      treeOp (fun j (i : Fin (2 ^ h)) => G j ⟨i.val + 2 ^ h, by have := i.isLt; rw [pow_succ]; omega⟩)
        (fun j => rightHalf (S j)) *
      treeOp (fun j (i : Fin (2 ^ h)) => G j ⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩)
        (fun j => leftHalf (S j)) := by
  unfold treeOp
  have hlist :
      List.ofFn (fun i : Fin (2 ^ (h + 1)) => stepOp (fun j => G j i.rev) (fun j => S j i.rev)) =
      List.ofFn (fun i : Fin (2 ^ h) =>
        stepOp (fun j => G j ⟨i.rev.val + 2 ^ h, by have := i.rev.isLt; rw [pow_succ]; omega⟩)
          (fun j => rightHalf (S j) i.rev)) ++
      List.ofFn (fun i : Fin (2 ^ h) =>
        stepOp (fun j => G j ⟨i.rev.val, by have := i.rev.isLt; rw [pow_succ]; omega⟩)
          (fun j => leftHalf (S j) i.rev)) := by
    apply List.ext_getElem
    · simp [pow_succ]; omega
    · intro n hn1 hn2
      simp only [List.length_ofFn] at hn1
      rw [List.getElem_ofFn, List.getElem_append]
      split_ifs with hlt
      · rw [List.getElem_ofFn]
        simp only [List.length_ofFn] at hlt
        congr 1
        · funext j; congr 1; ext; simp only [Fin.val_rev]; rw [pow_succ]; omega
        · funext j; simp only [rightHalf]; congr 1; ext; simp only [Fin.val_rev]; rw [pow_succ]; omega
      · rw [List.getElem_ofFn]
        simp only [List.length_ofFn] at hlt
        congr 1
        · funext j; congr 1; ext; simp only [Fin.val_rev, List.length_ofFn]; rw [pow_succ]; omega
        · funext j; simp only [leftHalf]; congr 1; ext
          simp only [Fin.val_rev, List.length_ofFn]; rw [pow_succ]; omega
  rw [hlist, List.prod_append]

/-- Splitting a single micro-step `stepOp` around bond `k : Fin K` into right (`> k`),
middle (`= k`), and left (`< k`) products. -/
lemma stepOp_split_at {ι : Type*} [Fintype ι] [DecidableEq ι] {K : ℕ}
    (G : Fin K → Matrix ι ι ℂ) (s : Fin K → Bool) (k : Fin K) :
    stepOp G s =
      (List.ofFn (fun p : Fin (K - 1 - k.val) =>
        let j : Fin K := ⟨K - 1 - p.val, by omega⟩
        if s j then G j else 1)).prod *
      (if s k then G k else 1) *
      (List.ofFn (fun p : Fin k.val =>
        let j : Fin K := ⟨k.val - 1 - p.val, by omega⟩
        if s j then G j else 1)).prod := by
  unfold stepOp
  have hlist :
      List.ofFn (fun j : Fin K => if s j.rev then G j.rev else 1) =
      (List.ofFn (fun p : Fin (K - 1 - k.val) =>
        let j : Fin K := ⟨K - 1 - p.val, by omega⟩
        if s j then G j else 1)) ++
      [if s k then G k else 1] ++
      (List.ofFn (fun p : Fin k.val =>
        let j : Fin K := ⟨k.val - 1 - p.val, by omega⟩
        if s j then G j else 1)) := by
    apply List.ext_getElem
    · simp; omega
    · intro n hn1 hn2
      simp only [List.length_ofFn] at hn1
      rw [List.getElem_ofFn]
      by_cases h1 : n < ((List.ofFn (fun p : Fin (K - 1 - k.val) =>
          let j : Fin K := ⟨K - 1 - p.val, by omega⟩
          if s j then G j else 1)) ++ [if s k then G k else 1]).length
      · rw [List.getElem_append_left h1]
        simp only [List.length_append, List.length_ofFn, List.length_singleton] at h1
        by_cases h2 : n < (List.ofFn (fun p : Fin (K - 1 - k.val) =>
            let j : Fin K := ⟨K - 1 - p.val, by omega⟩
            if s j then G j else 1)).length
        · rw [List.getElem_append_left h2, List.getElem_ofFn]
          simp only [List.length_ofFn] at h2
          have hfin : (⟨n, hn1⟩ : Fin K).rev = ⟨K - 1 - n, by omega⟩ := by
            ext; simp only [Fin.val_rev]; omega
          rw [hfin]
        · rw [List.getElem_append_right (Nat.le_of_not_lt h2)]
          simp only [List.length_ofFn] at h2 ⊢
          have hidx : n - (K - 1 - k.val) = 0 := by omega
          simp only [hidx, List.getElem_singleton]
          have hfin : (⟨n, hn1⟩ : Fin K).rev = k := by
            ext; simp only [Fin.val_rev]; omega
          rw [hfin]
      · rw [List.getElem_append_right (Nat.le_of_not_lt h1), List.getElem_ofFn]
        simp only [List.length_append, List.length_ofFn, List.length_singleton] at h1 ⊢
        have hfin : (⟨n, hn1⟩ : Fin K).rev = ⟨k.val - 1 - (n - (K - 1 - k.val + 1)), by omega⟩ := by
          ext; simp only [Fin.val_rev]; omega
        rw [hfin]
  rw [hlist, List.prod_append, List.prod_append, List.prod_singleton]

/-- Local product of matrices lifted into a target Finset `T`. -/
lemma embedTerm_list_prod {d n : ℕ} (T : Finset (Fin n)) :
    ∀ (l : List (Matrix (T → Fin d) (T → Fin d) ℂ)),
      embedTerm T l.prod = (l.map (embedTerm T)).prod
  | [] => by simp [embedTerm_one]
  | A :: rest => by simp [embedTerm_mul_clean, embedTerm_list_prod T rest]

/-- Product of alternating `(R_i * M_i * L_i)` when all three streams pairwise commute. -/
lemma list_prod_three_comm {R : Type*} [Monoid R] :
    ∀ (l : List (R × R × R)),
      (∀ x ∈ l, ∀ y ∈ l, x.1 * y.2.1 = y.2.1 * x.1 ∧ x.1 * y.2.2 = y.2.2 * x.1 ∧
        x.2.1 * y.2.2 = y.2.2 * x.2.1) →
      (l.map (fun x => x.1 * x.2.1 * x.2.2)).prod =
        (l.map (fun x => x.1)).prod * (l.map (fun x => x.2.1)).prod * (l.map (fun x => x.2.2)).prod
  | [], _ => by simp
  | x :: rest, hcomm => by
    simp only [List.map_cons, List.prod_cons]
    have hrest := list_prod_three_comm rest
      (fun a ha b hb => hcomm a (List.mem_cons_of_mem x ha) b (List.mem_cons_of_mem x hb))
    rw [hrest]
    have hcomm_prod : ∀ {A : R} {xs : List R}, (∀ b ∈ xs, A * b = b * A) → A * xs.prod = xs.prod * A := by
      intro A xs h
      induction xs with
      | nil => simp
      | cons b bs ih =>
        rw [List.prod_cons, ← mul_assoc, h b List.mem_cons_self, mul_assoc,
          ih (fun c hc => h c (List.mem_cons_of_mem b hc)), ← mul_assoc]
    have hx2_R : x.2.1 * (rest.map (fun y => y.1)).prod = (rest.map (fun y => y.1)).prod * x.2.1 :=
      hcomm_prod (fun b hb => by
        rw [List.mem_map] at hb; rcases hb with ⟨y, hy, rfl⟩
        exact (hcomm y (List.mem_cons_of_mem x hy) x List.mem_cons_self).1.symm)
    have hx3_R : x.2.2 * (rest.map (fun y => y.1)).prod = (rest.map (fun y => y.1)).prod * x.2.2 :=
      hcomm_prod (fun b hb => by
        rw [List.mem_map] at hb; rcases hb with ⟨y, hy, rfl⟩
        exact (hcomm y (List.mem_cons_of_mem x hy) x List.mem_cons_self).2.1.symm)
    have hx3_M : x.2.2 * (rest.map (fun y => y.2.1)).prod = (rest.map (fun y => y.2.1)).prod * x.2.2 :=
      hcomm_prod (fun b hb => by
        rw [List.mem_map] at hb; rcases hb with ⟨y, hy, rfl⟩
        exact (hcomm y (List.mem_cons_of_mem x hy) x List.mem_cons_self).2.2.symm)
    set R' := (rest.map (fun y => y.1)).prod
    set M' := (rest.map (fun y => y.2.1)).prod
    set L' := (rest.map (fun y => y.2.2)).prod
    calc x.1 * x.2.1 * x.2.2 * (R' * M' * L')
        = x.1 * x.2.1 * (x.2.2 * R') * M' * L' := by simp only [mul_assoc]
      _ = x.1 * (x.2.1 * R') * (x.2.2 * M') * L' := by rw [hx3_R]; simp only [mul_assoc]
      _ = x.1 * (R' * x.2.1) * (M' * x.2.2) * L' := by rw [hx2_R, hx3_M]
      _ = x.1 * R' * (x.2.1 * M') * (x.2.2 * L') := by simp only [mul_assoc]

/-! ### Part 3: Structural induction factorization for `DTree` and `DForest` -/

/-- Basis index type for splitting bond `k` across its right block `blkSet k.succ`. -/
abbrev BondIdx (d a b r L : ℕ) (k : Fin (L + 2)) :=
  (blkSet a b r L k.succ → Fin d) × (blkSet a b r L k.succ → Fin d)

def bondLeftSlice {d a b r L : ℕ} (k : Fin (L + 2))
    (K : Matrix (bondSupp a b r L k → Fin d) (bondSupp a b r L k → Fin d) ℂ)
    (p q : blkSet a b r L k.succ → Fin d) :
    Matrix (blkSet a b r L k.castSucc → Fin d) (blkSet a b r L k.castSucc → Fin d) ℂ :=
  leftSlice (blkSet_disjoint (by intro hc; have := congrArg Fin.val hc; simp at this)) K p q

lemma embedTerm_bondSupp_expand {d a b r L : ℕ} (k : Fin (L + 2))
    (K : Matrix (bondSupp a b r L k → Fin d) (bondSupp a b r L k → Fin d) ℂ) :
    embedTerm (bondSupp a b r L k) K =
      ∑ pq : BondIdx d a b r L k,
        embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k K pq.1 pq.2) *
        embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2) :=
  embedTerm_union_expand (blkSet_disjoint (by intro hc; have := congrArg Fin.val hc; simp at this)) K

/-- Split `S : Fin (L + 2) → α` into bonds `≤ jstar + 1` (length `jstar + 2`) and
bonds `> jstar + 1` (length `L - jstar`). -/
def splitLE {L : ℕ} {α : Type*} (jstar : Fin L) (S : Fin (L + 2) → α) :
    Fin (jstar.val + 2) → α :=
  fun j => S ⟨j.val, by have := jstar.isLt; have := j.isLt; omega⟩

def splitGT {L : ℕ} {α : Type*} (jstar : Fin L) (S : Fin (L + 2) → α) :
    Fin (L - jstar.val) → α :=
  fun j => S ⟨jstar.val + 2 + j.val, by have := jstar.isLt; have := j.isLt; omega⟩

def splitEquiv {L : ℕ} {α : Type*} (jstar : Fin L) :
    (Fin (L + 2) → α) ≃ (Fin (jstar.val + 2) → α) × (Fin (L - jstar.val) → α) where
  toFun S := (splitLE jstar S, splitGT jstar S)
  invFun p j :=
    if hj : j.val < jstar.val + 2 then
      p.1 ⟨j.val, hj⟩
    else
      p.2 ⟨j.val - (jstar.val + 2), by have := jstar.isLt; have := j.isLt; omega⟩
  left_inv S := by
    funext j
    by_cases hj : j.val < jstar.val + 2
    · simp [splitLE, hj]
    · simp only [splitGT, hj, ↓reduceDIte]
      congr 1; ext; dsimp; omega
  right_inv p := by
    rcases p with ⟨pL, pR⟩
    ext j
    · have hj : j.val < jstar.val + 2 := j.isLt
      simp [splitLE, hj]
    · have hj : ¬ (jstar.val + 2 + j.val < jstar.val + 2) := by omega
      simp only [splitGT, hj, ↓reduceDIte]
      congr 1; ext; dsimp; omega

/-- Local left/right factor of a single micro-step around bond `k = jstar.succ.castSucc`. -/
def stepLeftLoc {d a b r L : ℕ} (jstar : Fin L)
    (G_loc : (j : Fin (L + 2)) → Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (sLE : Fin (jstar.val + 2) → Bool) :
    Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
           (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ :=
  (List.ofFn (fun p : Fin (jstar.val + 1) =>
    let j : Fin (L + 2) := ⟨jstar.val - p.val, by have := jstar.isLt; omega⟩
    let jLE : Fin (jstar.val + 2) := ⟨jstar.val - p.val, by omega⟩
    if sLE jLE then
      liftLocal (bondSupp_subset_leftSites_of_lt (j := j) (k := jstar.succ.castSucc) (by
        simp only [j, Fin.val_castSucc, Fin.val_succ]; omega)) (G_loc j)
    else 1)).prod

def stepRightLoc {d a b r L : ℕ} (jstar : Fin L)
    (G_loc : (j : Fin (L + 2)) → Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (sGT : Fin (L - jstar.val) → Bool) :
    Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
           (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ :=
  (List.ofFn (fun p : Fin (L - jstar.val) =>
    let j : Fin (L + 2) := ⟨L + 1 - p.val, by omega⟩
    let jGT : Fin (L - jstar.val) := ⟨L - jstar.val - 1 - p.val, by omega⟩
    if sGT jGT then
      liftLocal (bondSupp_subset_rightSites_of_gt (j := j) (k := jstar.succ.castSucc) (by
        have := jstar.isLt; have := p.isLt
        simp only [j, Fin.val_castSucc, Fin.val_succ]; omega)) (G_loc j)
    else 1)).prod

lemma stepOp_eq_right_mid_left {d a b r L : ℕ} (jstar : Fin L)
    (G_loc : (j : Fin (L + 2)) → Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (s : Fin (L + 2) → Bool) :
    stepOp (fun j => embedTerm (bondSupp a b r L j) (G_loc j)) s =
      embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
        (stepRightLoc jstar G_loc (splitGT jstar s)) *
      (if s jstar.succ.castSucc then
        embedTerm (bondSupp a b r L jstar.succ.castSucc) (G_loc jstar.succ.castSucc) else 1) *
      embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
        (stepLeftLoc jstar G_loc (splitLE jstar s)) := by
  have hsp := stepOp_split_at (fun j => embedTerm (bondSupp a b r L j) (G_loc j)) s jstar.succ.castSucc
  rw [hsp]
  have hR_eq :
      embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
        (stepRightLoc jstar G_loc (splitGT jstar s)) =
      (List.ofFn (fun p : Fin (L + 2 - 1 - jstar.succ.castSucc.val) =>
        let j : Fin (L + 2) := ⟨L + 2 - 1 - p.val, by omega⟩
        if s j then embedTerm (bondSupp a b r L j) (G_loc j) else 1)).prod := by
    unfold stepRightLoc
    rw [embedTerm_list_prod, List.map_ofFn]
    congr 1
    apply List.ext_getElem
    · simp only [List.length_ofFn, Fin.val_castSucc, Fin.val_succ]; omega
    · intro n hn1 hn2
      simp only [List.length_ofFn] at hn1 hn2
      rw [List.getElem_ofFn, List.getElem_ofFn]
      dsimp only [Function.comp_apply]
      have hidx : (⟨L + 2 - 1 - n, by omega⟩ : Fin (L + 2)) = ⟨L + 1 - n, by omega⟩ := by
        ext; dsimp
      have hs_eq : splitGT jstar s ⟨L - jstar.val - 1 - n, by omega⟩ = s ⟨L + 1 - n, by omega⟩ := by
        simp only [splitGT]; congr 1; ext; dsimp; have := jstar.isLt; omega
      rw [hidx]
      by_cases hc : s ⟨L + 1 - n, by omega⟩ = true
      · simp only [hs_eq, hc, ↓reduceIte, embedTerm_liftLocal]
      · simp only [hs_eq, Bool.eq_false_iff.mpr hc, Bool.false_eq_true, ↓reduceIte, embedTerm_one]
  have hL_eq :
      embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
        (stepLeftLoc jstar G_loc (splitLE jstar s)) =
      (List.ofFn (fun p : Fin jstar.succ.castSucc.val =>
        let j : Fin (L + 2) := ⟨jstar.succ.castSucc.val - 1 - p.val, by omega⟩
        if s j then embedTerm (bondSupp a b r L j) (G_loc j) else 1)).prod := by
    unfold stepLeftLoc
    rw [embedTerm_list_prod, List.map_ofFn]
    congr 1
    apply List.ext_getElem
    · simp only [List.length_ofFn, Fin.val_castSucc, Fin.val_succ]
    · intro n hn1 hn2
      simp only [List.length_ofFn] at hn1 hn2
      rw [List.getElem_ofFn, List.getElem_ofFn]
      dsimp only [Function.comp_apply]
      have hidx : (⟨jstar.succ.castSucc.val - 1 - n, by omega⟩ : Fin (L + 2)) =
          ⟨jstar.val - n, by have := jstar.isLt; omega⟩ := by
        ext; simp only [Fin.val_castSucc, Fin.val_succ]; omega
      have hs_eq : splitLE jstar s ⟨jstar.val - n, by omega⟩ = s ⟨jstar.val - n, by have := jstar.isLt; omega⟩ := rfl
      rw [hidx]
      by_cases hc : s ⟨jstar.val - n, by have := jstar.isLt; omega⟩ = true
      · simp only [hs_eq, hc, ↓reduceIte, embedTerm_liftLocal]
      · simp only [hs_eq, Bool.eq_false_iff.mpr hc, Bool.false_eq_true, ↓reduceIte, embedTerm_one]
  rw [hR_eq, hL_eq]

/-- When neighbor `kL = jstar` is inactive (`s kL = false`), `stepLeftLoc` commutes with any
operator supported on `bondSupp k`. -/
lemma stepLeftLoc_comm_bondSupp {d a b r L : ℕ} (jstar : Fin L)
    (G_loc : (j : Fin (L + 2)) → Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (sLE : Fin (jstar.val + 2) → Bool) (hsL : sLE ⟨jstar.val, by omega⟩ = false)
    (M : Matrix (bondSupp a b r L jstar.succ.castSucc → Fin d)
                (bondSupp a b r L jstar.succ.castSucc → Fin d) ℂ) :
    embedTerm (bondSupp a b r L jstar.succ.castSucc) M *
      embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc)) (stepLeftLoc jstar G_loc sLE) =
    embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc)) (stepLeftLoc jstar G_loc sLE) *
      embedTerm (bondSupp a b r L jstar.succ.castSucc) M := by
  unfold stepLeftLoc
  rw [embedTerm_list_prod, List.map_ofFn]
  have hcomm_list : ∀ {l : List (Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ)},
      (∀ A ∈ l, embedTerm (bondSupp a b r L jstar.succ.castSucc) M * A =
                A * embedTerm (bondSupp a b r L jstar.succ.castSucc) M) →
      embedTerm (bondSupp a b r L jstar.succ.castSucc) M * l.prod =
        l.prod * embedTerm (bondSupp a b r L jstar.succ.castSucc) M := by
    intro l hl
    induction l with
    | nil => simp
    | cons A rest ih =>
      rw [List.prod_cons, ← Matrix.mul_assoc, hl A List.mem_cons_self, Matrix.mul_assoc,
        ih (fun B hB => hl B (List.mem_cons_of_mem A hB)), ← Matrix.mul_assoc]
  apply hcomm_list
  intro A hA
  rw [List.mem_ofFn] at hA
  rcases hA with ⟨p, rfl⟩
  dsimp only [Function.comp_apply]
  by_cases hp0 : p.val = 0
  · have hidx : (⟨jstar.val - p.val, by omega⟩ : Fin (jstar.val + 2)) = ⟨jstar.val, by omega⟩ := by
      ext; dsimp; omega
    rw [hidx, hsL]; simp [embedTerm_one]
  · split_ifs
    · rw [embedTerm_liftLocal]
      exact embedTerm_comm_of_disjoint (bondSupp_disjoint_far (Or.inr (by
        simp only [Fin.val_castSucc, Fin.val_succ]; omega))) _ _
    · simp [embedTerm_one]

/-- When neighbor `kR = jstar + 2` is inactive (`s kR = false`), `stepRightLoc` commutes with any
operator supported on `bondSupp k`. -/
lemma stepRightLoc_comm_bondSupp {d a b r L : ℕ} (jstar : Fin L)
    (G_loc : (j : Fin (L + 2)) → Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (sGT : Fin (L - jstar.val) → Bool) (hsR : sGT ⟨0, by have := jstar.isLt; omega⟩ = false)
    (M : Matrix (bondSupp a b r L jstar.succ.castSucc → Fin d)
                (bondSupp a b r L jstar.succ.castSucc → Fin d) ℂ) :
    embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc)) (stepRightLoc jstar G_loc sGT) *
      embedTerm (bondSupp a b r L jstar.succ.castSucc) M =
    embedTerm (bondSupp a b r L jstar.succ.castSucc) M *
      embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc)) (stepRightLoc jstar G_loc sGT) := by
  unfold stepRightLoc
  rw [embedTerm_list_prod, List.map_ofFn]
  have hcomm_list : ∀ {l : List (Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ)},
      (∀ A ∈ l, A * embedTerm (bondSupp a b r L jstar.succ.castSucc) M =
                embedTerm (bondSupp a b r L jstar.succ.castSucc) M * A) →
      l.prod * embedTerm (bondSupp a b r L jstar.succ.castSucc) M =
        embedTerm (bondSupp a b r L jstar.succ.castSucc) M * l.prod := by
    intro l hl
    induction l with
    | nil => simp
    | cons A rest ih =>
      rw [List.prod_cons, Matrix.mul_assoc, ih (fun B hB => hl B (List.mem_cons_of_mem A hB)),
        ← Matrix.mul_assoc, hl A List.mem_cons_self, Matrix.mul_assoc]
  apply hcomm_list
  intro A hA
  rw [List.mem_ofFn] at hA
  rcases hA with ⟨p, rfl⟩
  dsimp only [Function.comp_apply]
  by_cases hplast : p.val = L - jstar.val - 1
  · have hidx : (⟨L - jstar.val - 1 - p.val, by omega⟩ : Fin (L - jstar.val)) =
        ⟨0, by have := jstar.isLt; omega⟩ := by ext; dsimp; omega
    rw [hidx, hsR]; simp [embedTerm_one]
  · split_ifs
    · rw [embedTerm_liftLocal]
      exact embedTerm_comm_of_disjoint (bondSupp_disjoint_far (Or.inr (by
        have := jstar.isLt; have := p.isLt
        simp only [Fin.val_castSucc, Fin.val_succ]; omega))) _ _
    · simp [embedTerm_one]

/-- Structural induction: for any valid `T : DTree h`, `treeOp` factorizes across
`cutPos a r jstar.succ.castSucc` into `(d ^ (2 * r)) ^ T.activeLeaves` left-right products
whose left factors depend only on `splitLE` and right factors depend only on `splitGT`. -/
private lemma dtree_factorize_leaf_false {d a b r L h : ℕ} (jstar : Fin L) (eL eR : Bool)
    (G_loc : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ) :
    ∃ (A_T : (Fin (DTree.leaf h false eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin (2 ^ h) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_T : (Fin (DTree.leaf h false eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin (2 ^ h) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin (2 ^ h) → Bool),
        (DTree.leaf h false eL eR).matchesJ (S jstar.succ.castSucc) →
        (DTree.leaf h false eL eR).matchesL (S jstar.castSucc.castSucc) →
        (DTree.leaf h false eL eR).matchesR (S jstar.succ.succ) →
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
          ∑ q : Fin (DTree.leaf h false eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_T q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_T q (splitGT jstar S)) := by
    let LS := leftSites (a + b) (cutPos a r jstar.succ.castSucc)
    let RS := rightSites (a + b) (cutPos a r jstar.succ.castSucc)
    let A_T : (Fin 0 → BondIdx d a b r L jstar.succ.castSucc) →
        (Fin (jstar.val + 2) → Fin (2 ^ h) → Bool) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
      fun _ S_LE =>
        (List.ofFn (fun i : Fin (2 ^ h) =>
          stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => S_LE j i.rev))).prod
    let B_T : (Fin 0 → BondIdx d a b r L jstar.succ.castSucc) →
        (Fin (L - jstar.val) → Fin (2 ^ h) → Bool) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
      fun _ S_GT =>
        (List.ofFn (fun i : Fin (2 ^ h) =>
          stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => S_GT j i.rev))).prod
    refine ⟨A_T, B_T, fun S hJ _ _ => ?_⟩
    have hS0 : ∀ i : Fin (2 ^ h), S jstar.succ.castSucc i = false := by
      intro i
      by_contra hne
      have ht : S jstar.succ.castSucc i = true := by cases h : S jstar.succ.castSucc i <;> simp_all
      have : (false : Bool) = true := hJ.mp ⟨i, ht⟩
      exact Bool.false_ne_true this
    have huniq : (Finset.univ : Finset (Fin 0 → BondIdx d a b r L jstar.succ.castSucc)) = {Fin.elim0} := by
      ext q; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]; funext i; exact Fin.elim0 i
    change treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
      ∑ q : Fin 0 → BondIdx d a b r L jstar.succ.castSucc,
        embedTerm LS (A_T q (splitLE jstar S)) * embedTerm RS (B_T q (splitGT jstar S))
    rw [huniq, Finset.sum_singleton]
    unfold treeOp
    have hstep_eq : ∀ i : Fin (2 ^ h),
        stepOp (fun j => embedTerm (bondSupp a b r L j) (G_loc j i.rev)) (fun j => S j i.rev) =
          embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)) *
          (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ) *
          embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev)) := by
      intro i
      have h1 := stepOp_eq_right_mid_left jstar (fun j => G_loc j i.rev) (fun j => S j i.rev)
      simp only [hS0 i.rev, Bool.false_eq_true, ↓reduceIte] at h1
      exact h1
    simp_rw [hstep_eq]
    let lst := List.ofFn (fun i : Fin (2 ^ h) =>
      (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)),
       (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ),
       embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))))
    have hmap : List.ofFn (fun i : Fin (2 ^ h) =>
        embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)) *
        1 * embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))) =
        lst.map (fun x => x.1 * x.2.1 * x.2.2) := by
      simp only [lst, List.map_ofFn]; rfl
    rw [hmap, list_prod_three_comm lst]
    · have h1s : (lst.map (fun x => x.2.1)).prod = 1 := by
        simp only [lst, List.map_ofFn]
        have hcomp : ((fun x : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ ×
            Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ ×
            Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ => x.2.1) ∘
            fun i : Fin (2 ^ h) =>
              (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)),
               (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ),
               embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev)))) =
            fun _ : Fin (2 ^ h) => (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ) := rfl
        rw [hcomp]
        have hprod1 : ∀ n : ℕ, (List.ofFn (fun _ : Fin n => (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ))).prod = 1 := by
          intro n; induction n with | zero => simp | succ n ih => simp [List.ofFn_succ, ih]
        exact hprod1 (2 ^ h)
      rw [h1s, mul_one]
      have hR_prod : (lst.map (fun x => x.1)).prod = embedTerm RS (B_T Fin.elim0 (splitGT jstar S)) := by
        simp only [lst, B_T, embedTerm_list_prod, List.map_ofFn]; rfl
      have hL_prod : (lst.map (fun x => x.2.2)).prod = embedTerm LS (A_T Fin.elim0 (splitLE jstar S)) := by
        simp only [lst, A_T, embedTerm_list_prod, List.map_ofFn]; rfl
      rw [hR_prod, hL_prod]
      exact embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) _).symm _ _
    · intro x hx y hy
      simp only [lst, List.mem_ofFn] at hx hy
      rcases hx with ⟨i₁, rfl⟩; rcases hy with ⟨i₂, rfl⟩
      refine ⟨by simp, embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) _).symm _ _, by simp⟩
private lemma dtree_factorize_leaf_true_zero {d a b r L : ℕ} (jstar : Fin L) (eL eR : Bool)
    (G_loc : (j : Fin (L + 2)) → Fin (2 ^ 0) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ) :
    ∃ (A_T : (Fin (DTree.leaf 0 true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin (2 ^ 0) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_T : (Fin (DTree.leaf 0 true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin (2 ^ 0) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin (2 ^ 0) → Bool),
        (DTree.leaf 0 true eL eR).matchesJ (S jstar.succ.castSucc) →
        (DTree.leaf 0 true eL eR).matchesL (S jstar.castSucc.castSucc) →
        (DTree.leaf 0 true eL eR).matchesR (S jstar.succ.succ) →
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
          ∑ q : Fin (DTree.leaf 0 true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_T q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_T q (splitGT jstar S)) := by
    let k := jstar.succ.castSucc
    let LS := leftSites (a + b) (cutPos a r k)
    let RS := rightSites (a + b) (cutPos a r k)
    have hdisj_mid : Disjoint (blkSet a b r L k.castSucc) (blkSet a b r L k.succ) :=
      blkSet_disjoint (by intro hc; have := congrArg Fin.val hc; simp at this)
    have hL_sub : blkSet a b r L k.castSucc ⊆ LS :=
      blkSet_subset_leftSites_of_le k.castSucc k (by simp)
    have hR_sub : blkSet a b r L k.succ ⊆ RS :=
      blkSet_subset_rightSites_of_gt k.succ k (by simp)
    let i₀ : Fin (2 ^ 0) := ⟨0, by simp⟩
    let A_T : (Fin 1 → BondIdx d a b r L k) →
        (Fin (jstar.val + 2) → Fin (2 ^ 0) → Bool) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
      fun q S_LE =>
        liftLocal hL_sub (bondLeftSlice k (G_loc k i₀) (q 0).1 (q 0).2) *
        stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => S_LE j i₀)
    let B_T : (Fin 1 → BondIdx d a b r L k) →
        (Fin (L - jstar.val) → Fin (2 ^ 0) → Bool) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
      fun q S_GT =>
        stepRightLoc jstar (fun j => G_loc j i₀) (fun j => S_GT j i₀) *
        liftLocal hR_sub (matrixUnit (q 0).1 (q 0).2)
    refine ⟨A_T, B_T, fun S hJ _ _ => ?_⟩
    change treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
      ∑ q : Fin 1 → BondIdx d a b r L k,
        embedTerm LS (A_T q (splitLE jstar S)) * embedTerm RS (B_T q (splitGT jstar S))
    have hS1 : S k i₀ = true := (exists_fin1_iff (S k)).mp (hJ.mpr rfl)
    unfold treeOp
    have h0 : (0 : Fin (2 ^ 0)) = i₀ := Fin.ext rfl
    have hrev0 : i₀.rev = i₀ := Fin.ext (by simp [i₀])
    rw [show List.ofFn (fun i : Fin (2 ^ 0) =>
        stepOp (fun j => embedTerm (bondSupp a b r L j) (G_loc j i.rev)) (fun j => S j i.rev)) =
        [stepOp (fun j => embedTerm (bondSupp a b r L j) (G_loc j i₀)) (fun j => S j i₀)] by
      simp [List.ofFn_succ, h0, hrev0]]
    rw [List.prod_singleton, stepOp_eq_right_mid_left jstar (fun j => G_loc j i₀) (fun j => S j i₀)]
    simp only [k] at hS1
    rw [ite_eq_left_iff.mpr (fun hn => absurd hS1 hn)]
    rw [embedTerm_bondSupp_expand k (G_loc k i₀), Matrix.mul_sum, Finset.sum_mul]
    let e1 : BondIdx d a b r L k ≃ (Fin 1 → BondIdx d a b r L k) :=
      { toFun := fun pq _ => pq
        invFun := fun q => q 0
        left_inv := fun _ => rfl
        right_inv := fun q => by funext i; fin_cases i; rfl }
    rw [← Fintype.sum_equiv e1 _ _ (fun _ => rfl)]
    apply Finset.sum_congr rfl; intro pq _
    simp only [e1, Equiv.coe_fn_mk, A_T, B_T, embedTerm_mul_clean, embedTerm_liftLocal]
    have hc1 := embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k))
      (liftLocal hL_sub (bondLeftSlice k (G_loc k i₀) pq.1 pq.2))
      (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀))
    have hc2 := embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k))
      (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀))
      (liftLocal hR_sub (matrixUnit pq.1 pq.2))
    rw [embedTerm_liftLocal] at hc1 hc2
    calc embedTerm RS (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀)) *
          (embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (G_loc k i₀) pq.1 pq.2) *
           embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) *
          embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀))
        = (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀)) *
           embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (G_loc k i₀) pq.1 pq.2)) *
          (embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2) *
           embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀))) := by
            simp only [Matrix.mul_assoc]
      _ = (embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (G_loc k i₀) pq.1 pq.2) *
           embedTerm RS (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀))) *
          (embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀)) *
           embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) := by
            rw [← hc1, ← hc2]
      _ = embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (G_loc k i₀) pq.1 pq.2) *
          (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀)) *
           embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀))) *
          embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2) := by
            simp only [Matrix.mul_assoc]
      _ = embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (G_loc k i₀) pq.1 pq.2) *
          embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i₀) (fun j => splitLE jstar S j i₀)) *
          (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i₀) (fun j => splitGT jstar S j i₀)) *
           embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) := by
            rw [embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k)).symm]
            simp only [Matrix.mul_assoc]; rfl
private lemma dtree_factorize_leaf_true_succ {d a b r L h : ℕ} (jstar : Fin L) (eL eR : Bool)
    (hV : (DTree.leaf (h + 1) true eL eR).Valid)
    (G_loc : (j : Fin (L + 2)) → Fin (2 ^ (h + 1)) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ) :
    ∃ (A_T : (Fin (DTree.leaf (h + 1) true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin (2 ^ (h + 1)) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_T : (Fin (DTree.leaf (h + 1) true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin (2 ^ (h + 1)) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin (2 ^ (h + 1)) → Bool),
        (DTree.leaf (h + 1) true eL eR).matchesJ (S jstar.succ.castSucc) →
        (DTree.leaf (h + 1) true eL eR).matchesL (S jstar.castSucc.castSucc) →
        (DTree.leaf (h + 1) true eL eR).matchesR (S jstar.succ.succ) →
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
          ∑ q : Fin (DTree.leaf (h + 1) true eL eR).activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_T q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_T q (splitGT jstar S)) := by
    simp only [DTree.Valid, true_and, not_or] at hV
    have heL : eL = false := by cases eL <;> simp_all
    have heR : eR = false := by cases eR <;> simp_all
    let k := jstar.succ.castSucc
    let LS := leftSites (a + b) (cutPos a r k)
    let RS := rightSites (a + b) (cutPos a r k)
    have hdisj_mid : Disjoint (blkSet a b r L k.castSucc) (blkSet a b r L k.succ) :=
      blkSet_disjoint (by intro hc; have := congrArg Fin.val hc; simp at this)
    have hL_sub : blkSet a b r L k.castSucc ⊆ LS :=
      blkSet_subset_leftSites_of_le k.castSucc k (by simp)
    have hR_sub : blkSet a b r L k.succ ⊆ RS :=
      blkSet_subset_rightSites_of_gt k.succ k (by simp)
    let K_prod : (Fin (jstar.val + 2) → Fin (2 ^ (h + 1)) → Bool) →
        Matrix (bondSupp a b r L k → Fin d) (bondSupp a b r L k → Fin d) ℂ :=
      fun S_LE =>
        (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
          if S_LE ⟨jstar.val + 1, by omega⟩ i.rev then G_loc k i.rev else 1)).prod
    let A_T : (Fin 1 → BondIdx d a b r L k) →
        (Fin (jstar.val + 2) → Fin (2 ^ (h + 1)) → Bool) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
      fun q S_LE =>
        liftLocal hL_sub (bondLeftSlice k (K_prod S_LE) (q 0).1 (q 0).2) *
        (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
          stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => S_LE j i.rev))).prod
    let B_T : (Fin 1 → BondIdx d a b r L k) →
        (Fin (L - jstar.val) → Fin (2 ^ (h + 1)) → Bool) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
      fun q S_GT =>
        (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
          stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => S_GT j i.rev))).prod *
        liftLocal hR_sub (matrixUnit (q 0).1 (q 0).2)
    refine ⟨A_T, B_T, fun S _ hL hR => ?_⟩
    change treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
      ∑ q : Fin 1 → BondIdx d a b r L k,
        embedTerm LS (A_T q (splitLE jstar S)) * embedTerm RS (B_T q (splitGT jstar S))
    have hSL0 : ∀ i : Fin (2 ^ (h + 1)), S jstar.castSucc.castSucc i = false := by
      intro i; by_contra hne
      have ht : S jstar.castSucc.castSucc i = true := by
        cases hc : S jstar.castSucc.castSucc i <;> simp_all
      have : eL = true := hL.mp ⟨i, ht⟩
      rw [heL] at this; exact Bool.false_ne_true this
    have hSR0 : ∀ i : Fin (2 ^ (h + 1)), S jstar.succ.succ i = false := by
      intro i; by_contra hne
      have ht : S jstar.succ.succ i = true := by
        cases hc : S jstar.succ.succ i <;> simp_all
      have : eR = true := hR.mp ⟨i, ht⟩
      rw [heR] at this; exact Bool.false_ne_true this
    unfold treeOp
    have hstep_eq : ∀ i : Fin (2 ^ (h + 1)),
        stepOp (fun j => embedTerm (bondSupp a b r L j) (G_loc j i.rev)) (fun j => S j i.rev) =
          embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)) *
          embedTerm (bondSupp a b r L k)
            (if splitLE jstar S ⟨jstar.val + 1, by omega⟩ i.rev then G_loc k i.rev else 1) *
          embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev)) := by
      intro i
      rw [stepOp_eq_right_mid_left jstar (fun j => G_loc j i.rev) (fun j => S j i.rev)]
      congr 2
      have hidx : splitLE jstar S ⟨jstar.val + 1, by omega⟩ i.rev = S k i.rev := rfl
      change (if S k i.rev = true then embedTerm (bondSupp a b r L k) (G_loc k i.rev) else 1) = _
      by_cases hc : S k i.rev = true
      · simp only [hidx, hc, ↓reduceIte]
      · simp only [hidx, Bool.eq_false_iff.mpr hc, Bool.false_eq_true, ↓reduceIte, embedTerm_one]
    simp_rw [hstep_eq]
    let lst := List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
      (embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)),
       embedTerm (bondSupp a b r L k)
         (if splitLE jstar S ⟨jstar.val + 1, by omega⟩ i.rev then G_loc k i.rev else 1),
       embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))))
    have hmap : List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
        embedTerm RS (stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev)) *
        embedTerm (bondSupp a b r L k)
          (if splitLE jstar S ⟨jstar.val + 1, by omega⟩ i.rev then G_loc k i.rev else 1) *
        embedTerm LS (stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))) =
        lst.map (fun x => x.1 * x.2.1 * x.2.2) := by
      simp only [lst, List.map_ofFn]; rfl
    rw [hmap, list_prod_three_comm lst]
    · have hR_prod : (lst.map (fun x => x.1)).prod =
          embedTerm RS (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
            stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev))).prod := by
        simp only [lst, embedTerm_list_prod, List.map_ofFn]; rfl
      have hM_prod : (lst.map (fun x => x.2.1)).prod =
          embedTerm (bondSupp a b r L k) (K_prod (splitLE jstar S)) := by
        simp only [lst, K_prod, embedTerm_list_prod, List.map_ofFn]; rfl
      have hL_prod : (lst.map (fun x => x.2.2)).prod =
          embedTerm LS (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
            stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))).prod := by
        simp only [lst, embedTerm_list_prod, List.map_ofFn]; rfl
      rw [hR_prod, hM_prod, hL_prod]
      rw [embedTerm_bondSupp_expand k (K_prod (splitLE jstar S)), Matrix.mul_sum, Finset.sum_mul]
      let e1 : BondIdx d a b r L k ≃ (Fin 1 → BondIdx d a b r L k) :=
        { toFun := fun pq _ => pq
          invFun := fun q => q 0
          left_inv := fun _ => rfl
          right_inv := fun q => by funext i; fin_cases i; rfl }
      rw [← Fintype.sum_equiv e1 _ _ (fun _ => rfl)]
      apply Finset.sum_congr rfl; intro pq _
      simp only [e1, Equiv.coe_fn_mk, A_T, B_T, embedTerm_mul_clean, embedTerm_liftLocal]
      set R_all := (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
        stepRightLoc jstar (fun j => G_loc j i.rev) (fun j => splitGT jstar S j i.rev))).prod
      set L_all := (List.ofFn (fun i : Fin (2 ^ (h + 1)) =>
        stepLeftLoc jstar (fun j => G_loc j i.rev) (fun j => splitLE jstar S j i.rev))).prod
      have hc1 := embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k))
        (liftLocal hL_sub (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2)) R_all
      have hc2 := embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k))
        L_all (liftLocal hR_sub (matrixUnit pq.1 pq.2))
      rw [embedTerm_liftLocal] at hc1 hc2
      calc embedTerm RS R_all *
            (embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2) *
             embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) *
            embedTerm LS L_all
          = (embedTerm RS R_all *
             embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2)) *
            (embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2) * embedTerm LS L_all) := by
              simp only [Matrix.mul_assoc]
        _ = (embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2) *
             embedTerm RS R_all) *
            (embedTerm LS L_all * embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) := by
              rw [← hc1, ← hc2]
        _ = embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2) *
            (embedTerm RS R_all * embedTerm LS L_all) *
            embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2) := by
              simp only [Matrix.mul_assoc]
        _ = embedTerm (blkSet a b r L k.castSucc) (bondLeftSlice k (K_prod (splitLE jstar S)) pq.1 pq.2) *
            embedTerm LS L_all *
            (embedTerm RS R_all * embedTerm (blkSet a b r L k.succ) (matrixUnit pq.1 pq.2)) := by
              rw [embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k)).symm]
              simp only [Matrix.mul_assoc]; rfl
    · intro x hx y hy
      simp only [lst, List.mem_ofFn] at hx hy
      rcases hx with ⟨i₁, rfl⟩; rcases hy with ⟨i₂, rfl⟩
      refine ⟨?_, embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) _).symm _ _, ?_⟩
      · exact stepRightLoc_comm_bondSupp jstar (fun j => G_loc j i₁.rev)
          (fun j => splitGT jstar S j i₁.rev)
          (by simp only [splitGT]; convert hSR0 i₁.rev using 2; ext; simp) _
      · exact stepLeftLoc_comm_bondSupp jstar (fun j => G_loc j i₂.rev)
          (fun j => splitLE jstar S j i₂.rev)
          (by simp only [splitLE]; convert hSL0 i₂.rev using 2; ext; simp) _
private lemma dtree_factorize_split {d a b r L h : ℕ} (jstar : Fin L) (tl tr : DTree h)
    (G_loc : (j : Fin (L + 2)) → Fin (2 ^ (h + 1)) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (ihl : ∀ (G_L : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ),
      ∃ (Al : (Fin tl.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
            (Fin (jstar.val + 2) → Fin (2 ^ h) → Bool) →
            Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                   (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
        (Bl : (Fin tl.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
            (Fin (L - jstar.val) → Fin (2 ^ h) → Bool) →
            Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                   (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
        ∀ (S : Fin (L + 2) → Fin (2 ^ h) → Bool),
          tl.matchesJ (S jstar.succ.castSucc) →
          tl.matchesL (S jstar.castSucc.castSucc) →
          tl.matchesR (S jstar.succ.succ) →
          treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_L j i)) S =
            ∑ q : Fin tl.activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
              embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
                (Al q (splitLE jstar S)) *
              embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
                (Bl q (splitGT jstar S)))
    (ihr : ∀ (G_R : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ),
      ∃ (Ar : (Fin tr.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
            (Fin (jstar.val + 2) → Fin (2 ^ h) → Bool) →
            Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                   (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
        (Br : (Fin tr.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
            (Fin (L - jstar.val) → Fin (2 ^ h) → Bool) →
            Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                   (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
        ∀ (S : Fin (L + 2) → Fin (2 ^ h) → Bool),
          tr.matchesJ (S jstar.succ.castSucc) →
          tr.matchesL (S jstar.castSucc.castSucc) →
          tr.matchesR (S jstar.succ.succ) →
          treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_R j i)) S =
            ∑ q : Fin tr.activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
              embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
                (Ar q (splitLE jstar S)) *
              embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
                (Br q (splitGT jstar S))) :
    ∃ (A_T : (Fin (DTree.split tl tr).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin (2 ^ (h + 1)) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_T : (Fin (DTree.split tl tr).activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin (2 ^ (h + 1)) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin (2 ^ (h + 1)) → Bool),
        (DTree.split tl tr).matchesJ (S jstar.succ.castSucc) →
        (DTree.split tl tr).matchesL (S jstar.castSucc.castSucc) →
        (DTree.split tl tr).matchesR (S jstar.succ.succ) →
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
          ∑ q : Fin (DTree.split tl tr).activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_T q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_T q (splitGT jstar S)) := by
    let k := jstar.succ.castSucc
    let LS := leftSites (a + b) (cutPos a r k)
    let RS := rightSites (a + b) (cutPos a r k)
    let G_L : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
      fun j i => G_loc j ⟨i.val, by have := i.isLt; rw [pow_succ]; omega⟩
    let G_R : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
      fun j i => G_loc j ⟨i.val + 2 ^ h, by have := i.isLt; rw [pow_succ]; omega⟩
    obtain ⟨Al, Bl, hfl⟩ := ihl G_L
    obtain ⟨Ar, Br, hfr⟩ := ihr G_R
    let splitQ : (Fin (tl.activeLeaves + tr.activeLeaves) → BondIdx d a b r L k) ≃
        (Fin tl.activeLeaves → BondIdx d a b r L k) × (Fin tr.activeLeaves → BondIdx d a b r L k) :=
      { toFun := fun q => (fun i => q (Fin.castAdd tr.activeLeaves i),
                           fun i => q (Fin.natAdd tl.activeLeaves i))
        invFun := fun p => Fin.append p.1 p.2
        left_inv := fun q => by
          funext i
          dsimp only
          by_cases hi : i.val < tl.activeLeaves
          · have heq : i = Fin.castAdd tr.activeLeaves ⟨i.val, hi⟩ := Fin.ext rfl
            conv_lhs => rw [heq]; rw [Fin.append_left]
            congr 1
          · have heq : i = Fin.natAdd tl.activeLeaves ⟨i.val - tl.activeLeaves, by omega⟩ :=
              Fin.ext (by simp; omega)
            conv_lhs => rw [heq]; rw [Fin.append_right]
            exact congrArg q heq.symm
        right_inv := fun ⟨qL, qR⟩ => by
          apply Prod.ext <;> funext i
          · exact Fin.append_left qL qR i
          · exact Fin.append_right qL qR i }
    let A_T : (Fin (tl.activeLeaves + tr.activeLeaves) → BondIdx d a b r L k) →
        (Fin (jstar.val + 2) → Fin (2 ^ (h + 1)) → Bool) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
      fun q S_LE =>
        Ar (splitQ q).2 (fun j => rightHalf (S_LE j)) *
        Al (splitQ q).1 (fun j => leftHalf (S_LE j))
    let B_T : (Fin (tl.activeLeaves + tr.activeLeaves) → BondIdx d a b r L k) →
        (Fin (L - jstar.val) → Fin (2 ^ (h + 1)) → Bool) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
      fun q S_GT =>
        Br (splitQ q).2 (fun j => rightHalf (S_GT j)) *
        Bl (splitQ q).1 (fun j => leftHalf (S_GT j))
    refine ⟨A_T, B_T, fun S hJ hL hR => ?_⟩
    change treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
      ∑ q : Fin (tl.activeLeaves + tr.activeLeaves) → BondIdx d a b r L k,
        embedTerm LS (A_T q (splitLE jstar S)) * embedTerm RS (B_T q (splitGT jstar S))
    rw [treeOp_split, hfr (fun j => rightHalf (S j)) hJ.2 hL.2 hR.2,
      hfl (fun j => leftHalf (S j)) hJ.1 hL.1 hR.1]
    rw [Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    rw [← Fintype.sum_prod_type (f := fun p : (Fin tl.activeLeaves → BondIdx d a b r L k) ×
        (Fin tr.activeLeaves → BondIdx d a b r L k) =>
      (embedTerm LS (Ar p.2 (splitLE jstar (fun j => rightHalf (S j)))) *
       embedTerm RS (Br p.2 (splitGT jstar (fun j => rightHalf (S j))))) *
      (embedTerm LS (Al p.1 (splitLE jstar (fun j => leftHalf (S j)))) *
       embedTerm RS (Bl p.1 (splitGT jstar (fun j => leftHalf (S j))))))]
    rw [← Fintype.sum_equiv splitQ _ (fun p =>
      (embedTerm LS (Ar p.2 (splitLE jstar (fun j => rightHalf (S j)))) *
       embedTerm RS (Br p.2 (splitGT jstar (fun j => rightHalf (S j))))) *
      (embedTerm LS (Al p.1 (splitLE jstar (fun j => leftHalf (S j)))) *
       embedTerm RS (Bl p.1 (splitGT jstar (fun j => leftHalf (S j)))))) (fun _ => rfl)]
    apply Finset.sum_congr rfl; intro q _
    simp only [A_T, B_T, embedTerm_mul_clean]
    have hleR : splitLE jstar (fun j => rightHalf (S j)) = fun j => rightHalf (splitLE jstar S j) := rfl
    have hgtR : splitGT jstar (fun j => rightHalf (S j)) = fun j => rightHalf (splitGT jstar S j) := rfl
    have hleL : splitLE jstar (fun j => leftHalf (S j)) = fun j => leftHalf (splitLE jstar S j) := rfl
    have hgtL : splitGT jstar (fun j => leftHalf (S j)) = fun j => leftHalf (splitGT jstar S j) := rfl
    rw [hleR, hgtR, hleL, hgtL]
    calc (embedTerm LS (Ar (splitQ q).2 (fun j => rightHalf (splitLE jstar S j))) *
          embedTerm RS (Br (splitQ q).2 (fun j => rightHalf (splitGT jstar S j)))) *
         (embedTerm LS (Al (splitQ q).1 (fun j => leftHalf (splitLE jstar S j))) *
          embedTerm RS (Bl (splitQ q).1 (fun j => leftHalf (splitGT jstar S j))))
        = embedTerm LS (Ar (splitQ q).2 (fun j => rightHalf (splitLE jstar S j))) *
          (embedTerm RS (Br (splitQ q).2 (fun j => rightHalf (splitGT jstar S j))) *
           embedTerm LS (Al (splitQ q).1 (fun j => leftHalf (splitLE jstar S j)))) *
          embedTerm RS (Bl (splitQ q).1 (fun j => leftHalf (splitGT jstar S j))) := by
            simp only [Matrix.mul_assoc]
      _ = embedTerm LS (Ar (splitQ q).2 (fun j => rightHalf (splitLE jstar S j))) *
          (embedTerm LS (Al (splitQ q).1 (fun j => leftHalf (splitLE jstar S j))) *
           embedTerm RS (Br (splitQ q).2 (fun j => rightHalf (splitGT jstar S j)))) *
          embedTerm RS (Bl (splitQ q).1 (fun j => leftHalf (splitGT jstar S j))) := by
            rw [embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k)).symm]
      _ = (embedTerm LS (Ar (splitQ q).2 (fun j => rightHalf (splitLE jstar S j))) *
           embedTerm LS (Al (splitQ q).1 (fun j => leftHalf (splitLE jstar S j)))) *
          (embedTerm RS (Br (splitQ q).2 (fun j => rightHalf (splitGT jstar S j))) *
           embedTerm RS (Bl (splitQ q).1 (fun j => leftHalf (splitGT jstar S j)))) := by
            simp only [Matrix.mul_assoc]

theorem dtree_factorize {d a b r L : ℕ} (jstar : Fin L) :
    ∀ {h : ℕ} (T : DTree h), T.Valid →
    ∀ (G_loc : (j : Fin (L + 2)) → Fin (2 ^ h) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ),
    ∃ (A_T : (Fin T.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin (2 ^ h) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_T : (Fin T.activeLeaves → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin (2 ^ h) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin (2 ^ h) → Bool),
        T.matchesJ (S jstar.succ.castSucc) →
        T.matchesL (S jstar.castSucc.castSucc) →
        T.matchesR (S jstar.succ.succ) →
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j i)) S =
          ∑ q : Fin T.activeLeaves → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_T q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_T q (splitGT jstar S)) := by
  intro h T
  induction T with
  | leaf h lam eL eR =>
    intro hV G_loc
    cases lam with
    | false => exact dtree_factorize_leaf_false jstar eL eR G_loc
    | true =>
      cases h with
      | zero => exact dtree_factorize_leaf_true_zero jstar eL eR G_loc
      | succ h => exact dtree_factorize_leaf_true_succ jstar eL eR hV G_loc
  | split tl tr ihl ihr =>
    intro hV G_loc
    exact dtree_factorize_split jstar tl tr G_loc (ihl hV.1) (ihr hV.2.1)

/-- Lift `dtree_factorize` across `M₀` root intervals to `DForest M₀ D`. -/
theorem dforest_factorize {d a b r L D : ℕ} (jstar : Fin L) :
    ∀ {M₀ : ℕ} (F : DForest M₀ D), (∀ a₀, (F a₀).Valid) →
    ∀ (G_loc : (j : Fin (L + 2)) → Fin M₀ → Fin (2 ^ D) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ),
    ∃ (A_F : (Fin (forestActive F) → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (jstar.val + 2) → Fin M₀ → Fin (2 ^ D) → Bool) →
          Matrix (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (leftSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ)
      (B_F : (Fin (forestActive F) → BondIdx d a b r L jstar.succ.castSucc) →
          (Fin (L - jstar.val) → Fin M₀ → Fin (2 ^ D) → Bool) →
          Matrix (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d)
                 (rightSites (a + b) (cutPos a r jstar.succ.castSucc) → Fin d) ℂ),
      ∀ (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool),
        (∀ a₀ : Fin M₀, (F a₀).matchesJ (S jstar.succ.castSucc a₀) ∧
                        (F a₀).matchesL (S jstar.castSucc.castSucc a₀) ∧
                        (F a₀).matchesR (S jstar.succ.succ a₀)) →
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S =
          ∑ q : Fin (forestActive F) → BondIdx d a b r L jstar.succ.castSucc,
            embedTerm (leftSites (a + b) (cutPos a r jstar.succ.castSucc))
              (A_F q (splitLE jstar S)) *
            embedTerm (rightSites (a + b) (cutPos a r jstar.succ.castSucc))
              (B_F q (splitGT jstar S)) := by
  intro M₀
  induction M₀ with
  | zero =>
    intro F _ _
    have hact : forestActive F = 0 := by simp [forestActive]
    refine ⟨fun _ _ => 1, fun _ _ => 1, fun S _ => ?_⟩
    have huniq : (Finset.univ : Finset (Fin (forestActive F) → BondIdx d a b r L jstar.succ.castSucc)) =
        {fun i => Fin.elim0 (hact ▸ i)} := by
      ext q; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
      funext i; exact Fin.elim0 (hact ▸ i)
    rw [huniq, Finset.sum_singleton]
    simp [totalTerm, embedTerm_one]
  | succ M₀ ih =>
    intro F hFV G_loc
    let k := jstar.succ.castSucc
    let LS := leftSites (a + b) (cutPos a r k)
    let RS := rightSites (a + b) (cutPos a r k)
    let F_init : DForest M₀ D := fun a => F a.castSucc
    let F_last : DTree D := F (Fin.last M₀)
    have hact_eq : forestActive F = forestActive F_init + F_last.activeLeaves := by
      unfold forestActive; rw [Fin.sum_univ_castSucc]
    obtain ⟨A_i, B_i, hf_i⟩ := ih F_init (fun a => hFV a.castSucc)
      (fun j a i => G_loc j a.castSucc i)
    obtain ⟨A_l, B_l, hf_l⟩ := dtree_factorize jstar F_last (hFV (Fin.last M₀))
      (fun j i => G_loc j (Fin.last M₀) i)
    let eQ : (Fin (forestActive F) → BondIdx d a b r L k) ≃
        (Fin (forestActive F_init) → BondIdx d a b r L k) ×
        (Fin F_last.activeLeaves → BondIdx d a b r L k) :=
      { toFun := fun q =>
          (fun i => q ⟨i.val, by omega⟩,
           fun i => q ⟨forestActive F_init + i.val, by omega⟩)
        invFun := fun p i =>
          if hi : i.val < forestActive F_init then
            p.1 ⟨i.val, hi⟩
          else
            p.2 ⟨i.val - forestActive F_init, by omega⟩
        left_inv := fun q => by
          funext i
          by_cases hi : i.val < forestActive F_init
          · simp [hi]
          · simp only [hi, ↓reduceDIte]; congr 1; ext; dsimp; omega
        right_inv := fun ⟨q1, q2⟩ => by
          apply Prod.ext <;> funext i
          · simp [i.isLt]
          · have hge : ¬ (forestActive F_init + i.val < forestActive F_init) := by omega
            simp only [hge, ↓reduceDIte]; congr 1; ext; dsimp; omega }
    let A_F : (Fin (forestActive F) → BondIdx d a b r L k) →
        (Fin (jstar.val + 2) → Fin (M₀ + 1) → Fin (2 ^ D) → Bool) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
      fun q S_LE =>
        A_l (eQ q).2 (fun j => S_LE j (Fin.last M₀)) *
        A_i (eQ q).1 (fun j a₀ => S_LE j a₀.castSucc)
    let B_F : (Fin (forestActive F) → BondIdx d a b r L k) →
        (Fin (L - jstar.val) → Fin (M₀ + 1) → Fin (2 ^ D) → Bool) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
      fun q S_GT =>
        B_l (eQ q).2 (fun j => S_GT j (Fin.last M₀)) *
        B_i (eQ q).1 (fun j a₀ => S_GT j a₀.castSucc)
    refine ⟨A_F, B_F, fun S hM => ?_⟩
    have hsplit_tot :
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S =
        treeOp (fun j i => embedTerm (bondSupp a b r L j) (G_loc j (Fin.last M₀) i))
          (fun j => S j (Fin.last M₀)) *
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀.castSucc i))
          (fun j a₀ => S j a₀.castSucc) := by
      unfold totalTerm
      rw [List.ofFn_succ, List.prod_cons]
      have hrev0 : (0 : Fin (M₀ + 1)).rev = Fin.last M₀ := by ext; simp
      have hrevs : ∀ a₀ : Fin M₀, a₀.succ.rev = a₀.rev.castSucc := fun a₀ => by
        ext; simp [Fin.val_rev]
      simp_rw [hrev0, hrevs]
    rw [hsplit_tot]
    have hl := hf_l (fun j => S j (Fin.last M₀)) (hM (Fin.last M₀)).1 (hM (Fin.last M₀)).2.1
      (hM (Fin.last M₀)).2.2
    have hi := hf_i (fun j a => S j a.castSucc) (fun a => hM a.castSucc)
    rw [hl, hi, Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    rw [← Fintype.sum_prod_type (f := fun p : (Fin (forestActive F_init) → BondIdx d a b r L k) ×
        (Fin F_last.activeLeaves → BondIdx d a b r L k) =>
      (embedTerm LS (A_l p.2 (splitLE jstar (fun j => S j (Fin.last M₀)))) *
       embedTerm RS (B_l p.2 (splitGT jstar (fun j => S j (Fin.last M₀))))) *
      (embedTerm LS (A_i p.1 (splitLE jstar (fun j a => S j a.castSucc))) *
       embedTerm RS (B_i p.1 (splitGT jstar (fun j a => S j a.castSucc)))))]
    rw [← Fintype.sum_equiv eQ _ (fun p =>
      (embedTerm LS (A_l p.2 (splitLE jstar (fun j => S j (Fin.last M₀)))) *
       embedTerm RS (B_l p.2 (splitGT jstar (fun j => S j (Fin.last M₀))))) *
      (embedTerm LS (A_i p.1 (splitLE jstar (fun j a => S j a.castSucc))) *
       embedTerm RS (B_i p.1 (splitGT jstar (fun j a => S j a.castSucc))))) (fun _ => rfl)]
    apply Finset.sum_congr rfl; intro q _
    simp only [A_F, B_F, embedTerm_mul_clean]
    have hle1 : splitLE jstar (fun j => S j (Fin.last M₀)) = fun j => splitLE jstar S j (Fin.last M₀) := rfl
    have hgt1 : splitGT jstar (fun j => S j (Fin.last M₀)) = fun j => splitGT jstar S j (Fin.last M₀) := rfl
    have hle2 : splitLE jstar (fun j (a₀ : Fin M₀) => S j a₀.castSucc) = fun j (a₀ : Fin M₀) => splitLE jstar S j a₀.castSucc := rfl
    have hgt2 : splitGT jstar (fun j (a₀ : Fin M₀) => S j a₀.castSucc) = fun j (a₀ : Fin M₀) => splitGT jstar S j a₀.castSucc := rfl
    rw [hle1, hgt1, hle2, hgt2]
    calc (embedTerm LS (A_l (eQ q).2 (fun j => splitLE jstar S j (Fin.last M₀))) *
          embedTerm RS (B_l (eQ q).2 (fun j => splitGT jstar S j (Fin.last M₀)))) *
         (embedTerm LS (A_i (eQ q).1 (fun j a => splitLE jstar S j a.castSucc)) *
          embedTerm RS (B_i (eQ q).1 (fun j a => splitGT jstar S j a.castSucc)))
        = embedTerm LS (A_l (eQ q).2 (fun j => splitLE jstar S j (Fin.last M₀))) *
          (embedTerm RS (B_l (eQ q).2 (fun j => splitGT jstar S j (Fin.last M₀))) *
           embedTerm LS (A_i (eQ q).1 (fun j a => splitLE jstar S j a.castSucc))) *
          embedTerm RS (B_i (eQ q).1 (fun j a => splitGT jstar S j a.castSucc)) := by
            simp only [Matrix.mul_assoc]
      _ = embedTerm LS (A_l (eQ q).2 (fun j => splitLE jstar S j (Fin.last M₀))) *
          (embedTerm LS (A_i (eQ q).1 (fun j a => splitLE jstar S j a.castSucc)) *
           embedTerm RS (B_l (eQ q).2 (fun j => splitGT jstar S j (Fin.last M₀)))) *
          embedTerm RS (B_i (eQ q).1 (fun j a => splitGT jstar S j a.castSucc)) := by
            rw [embedTerm_comm_of_disjoint (disjoint_leftSites_rightSites (a + b) (cutPos a r k)).symm]
      _ = (embedTerm LS (A_l (eQ q).2 (fun j => splitLE jstar S j (Fin.last M₀))) *
           embedTerm LS (A_i (eQ q).1 (fun j a => splitLE jstar S j a.castSucc))) *
          (embedTerm RS (B_l (eQ q).2 (fun j => splitGT jstar S j (Fin.last M₀))) *
           embedTerm RS (B_i (eQ q).1 (fun j a => splitGT jstar S j a.castSucc))) := by
            simp only [Matrix.mul_assoc]

/-! ### Part 4: First-affordable-bond bucket sum factorization -/

def bondForest {L M₀ D : ℕ} (jstar : Fin L) (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) :
    DForest M₀ D :=
  buildForest (S jstar.succ.castSucc) (S jstar.castSucc.castSucc) (S jstar.succ.succ)

def isAffordable {L M₀ D : ℕ} (m : ℕ) (jstar : Fin L)
    (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) : Prop :=
  forestSplits (bondForest jstar S) + forestActive (bondForest jstar S) ≤ m

instance instDecidableIsAffordable {L M₀ D : ℕ} (m : ℕ) (jstar : Fin L)
    (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) : Decidable (isAffordable m jstar S) :=
  inferInstanceAs (Decidable (_ ≤ m))

def inBucket {L M₀ D : ℕ} (m : ℕ) (jstar : Fin L) (F : DForest M₀ D)
    (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) : Prop :=
  (∀ j : Fin L, j.val < jstar.val → ¬ isAffordable m j S) ∧ bondForest jstar S = F

instance instDecidableInBucket {L M₀ D : ℕ} (m : ℕ) (jstar : Fin L) (F : DForest M₀ D)
    (S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) : Decidable (inBucket m jstar F S) :=
  inferInstanceAs (Decidable (_ ∧ _))

/-- Bucket sum factorizes into `(d ^ (2 * r)) ^ (forestActive F)` pure tensors across
`cutPos a r jstar.succ.castSucc`, hence `(d ^ (2 * r)) ^ (forestActive F) * d ^ ((jstar + 1) * r)`
pure tensors across cut `a` after multiplying by `U₀ t`. -/
theorem bucket_sum_rank_cut_a {d a b r L M₀ D : ℕ} (hbL : (L + 1) * r < b)
    (m : ℕ) (jstar : Fin L) (F : DForest M₀ D) (hFV : ∀ a₀, (F a₀).Valid)
    (G_loc : (j : Fin (L + 2)) → Fin M₀ → Fin (2 ^ D) →
      Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (U₀_L : Matrix (leftSites (a + b) a → Fin d) (leftSites (a + b) a → Fin d) ℂ)
    (U₀_R : Matrix (rightSites (a + b) a → Fin d) (rightSites (a + b) a → Fin d) ℂ)
    (φ : Fin (a + b) → Fin d → ℂ) :
    let k := jstar.succ.castSucc
    let c := cutPos a r k
    ∃ (u : ((Fin (forestActive F) → BondIdx d a b r L k) × (midSites (a + b) a c → Fin d)) →
            Configurations d a → ℂ)
      (v : ((Fin (forestActive F) → BondIdx d a b r L k) × (midSites (a + b) a c → Fin d)) →
            Configurations d b → ℂ),
      ∀ (x : Configurations d a) (y : Configurations d b),
        coefficients (a := a) (b := b)
          ((embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
            ((∑ S ∈ Finset.univ.filter (inBucket m jstar F),
              totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S) *ᵥ
              productState φ)) x y =
        ∑ idx, u idx x * v idx y := by
  classical
  intro k c
  let LS := leftSites (a + b) c
  let RS := rightSites (a + b) c
  obtain ⟨A_F, B_F, hfac⟩ := dforest_factorize jstar F hFV G_loc
  -- Separate `inBucket m jstar F S` into `P_LE (splitLE jstar S) ∧ P_GT (splitGT jstar S)`
  let P_LE : (Fin (jstar.val + 2) → Fin M₀ → Fin (2 ^ D) → Bool) → Prop := fun S_LE =>
    (∀ j : Fin L, ∀ hj : j.val < jstar.val,
      ¬ (forestSplits (buildForest
            (S_LE ⟨j.val + 1, by omega⟩)
            (S_LE ⟨j.val, by omega⟩)
            (S_LE ⟨j.val + 2, by omega⟩)) +
         forestActive (buildForest
            (S_LE ⟨j.val + 1, by omega⟩)
            (S_LE ⟨j.val, by omega⟩)
            (S_LE ⟨j.val + 2, by omega⟩)) ≤ m)) ∧
    (∀ a₀ : Fin M₀, (F a₀).matchesJ (S_LE ⟨jstar.val + 1, by omega⟩ a₀) ∧
                    (F a₀).matchesL (S_LE ⟨jstar.val, by omega⟩ a₀))
  let P_GT : (Fin (L - jstar.val) → Fin M₀ → Fin (2 ^ D) → Bool) → Prop := fun S_GT =>
    ∀ a₀ : Fin M₀, (F a₀).matchesR (S_GT ⟨0, by have := jstar.isLt; omega⟩ a₀)
  have hsep : ∀ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
      inBucket m jstar F S ↔ P_LE (splitLE jstar S) ∧ P_GT (splitGT jstar S) := by
    intro S
    have hbf : bondForest jstar S = F ↔
        ∀ a₀ : Fin M₀, (F a₀).matchesJ (S k a₀) ∧
                       (F a₀).matchesL (S jstar.castSucc.castSucc a₀) ∧
                       (F a₀).matchesR (S jstar.succ.succ a₀) := by
      constructor
      · intro heq a₀
        exact (buildTree_eq_iff (F a₀) (hFV a₀) _ _ _).mp (congrFun heq a₀)
      · intro hall; funext a₀
        exact (buildTree_eq_iff (F a₀) (hFV a₀) _ _ _).mpr (hall a₀)
    unfold inBucket
    rw [hbf]
    simp only [P_LE, P_GT, isAffordable, bondForest, splitLE, splitGT]
    have h1 : ∀ j : Fin L, j.val < jstar.val →
        S j.succ.castSucc = S ⟨j.val + 1, by have := jstar.isLt; omega⟩ ∧
        S j.castSucc.castSucc = S ⟨j.val, by have := jstar.isLt; omega⟩ ∧
        S j.succ.succ = S ⟨j.val + 2, by have := jstar.isLt; omega⟩ := fun j _ =>
      ⟨rfl, rfl, rfl⟩
    have h2 : S k = S ⟨jstar.val + 1, by have := jstar.isLt; omega⟩ := rfl
    have h3 : S jstar.castSucc.castSucc = S ⟨jstar.val, by have := jstar.isLt; omega⟩ := rfl
    have h4 : S jstar.succ.succ = S ⟨jstar.val + 2 + 0, by have := jstar.isLt; omega⟩ := by
      congr 1
    constructor
    · rintro ⟨hprev, hm⟩
      refine ⟨⟨fun j hj => ?_, fun a₀ => ⟨?_, ?_⟩⟩, fun a₀ => ?_⟩
      · have := hprev j hj
        rwa [(h1 j hj).1, (h1 j hj).2.1, (h1 j hj).2.2] at this
      · rw [← h2]; exact (hm a₀).1
      · rw [← h3]; exact (hm a₀).2.1
      · rw [← h4]; exact (hm a₀).2.2
    · rintro ⟨⟨hprev, hmL⟩, hmR⟩
      refine ⟨fun j hj => ?_, fun a₀ => ⟨?_, ?_, ?_⟩⟩
      · rw [(h1 j hj).1, (h1 j hj).2.1, (h1 j hj).2.2]; exact hprev j hj
      · rw [h2]; exact (hmL a₀).1
      · rw [h3]; exact (hmL a₀).2
      · rw [h4]; exact hmR a₀
  -- Factorize the bucket operator sum
  let A_sum : (Fin (forestActive F) → BondIdx d a b r L k) → Matrix (LS → Fin d) (LS → Fin d) ℂ :=
    fun q => ∑ S_LE ∈ Finset.univ.filter P_LE, A_F q S_LE
  let B_sum : (Fin (forestActive F) → BondIdx d a b r L k) → Matrix (RS → Fin d) (RS → Fin d) ℂ :=
    fun q => ∑ S_GT ∈ Finset.univ.filter P_GT, B_F q S_GT
  have hbucket_op :
      ∑ S ∈ Finset.univ.filter (inBucket m jstar F),
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S =
      ∑ q : Fin (forestActive F) → BondIdx d a b r L k,
        embedTerm LS (A_sum q) * embedTerm RS (B_sum q) := by
    have hcongr :
        ∑ S ∈ Finset.univ.filter (inBucket m jstar F),
          totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S =
        ∑ S ∈ Finset.univ.filter (inBucket m jstar F),
          ∑ q : Fin (forestActive F) → BondIdx d a b r L k,
            embedTerm LS (A_F q (splitLE jstar S)) * embedTerm RS (B_F q (splitGT jstar S)) := by
      apply Finset.sum_congr rfl; intro S hS
      have hmem : inBucket m jstar F S := (Finset.mem_filter.mp hS).2
      exact hfac S (fun a₀ => (buildTree_eq_iff (F a₀) (hFV a₀) _ _ _).mp (congrFun hmem.2 a₀))
    rw [hcongr, Finset.sum_comm]
    apply Finset.sum_congr rfl; intro q _
    simp only [A_sum, B_sum, embedTerm_sum, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_filter]
    rw [Fintype.sum_equiv (splitEquiv jstar) _
      (fun p => if P_LE p.1 ∧ P_GT p.2 then embedTerm LS (A_F q p.1) * embedTerm RS (B_F q p.2) else 0)
      (fun S => by
        split_ifs with h1 h2 h2
        · rfl
        · exact absurd ((hsep S).mp h1) h2
        · exact absurd ((hsep S).mpr h2) h1
        · rfl)]
    rw [Fintype.sum_prod_type, Finset.sum_comm]
    rw [Finset.sum_filter]
    apply Finset.sum_congr rfl; intro S_GT _
    by_cases h2 : P_GT S_GT
    · rw [ite_eq_left_iff.mpr (fun hn => absurd h2 hn), Finset.sum_filter]
      apply Finset.sum_congr rfl; intro S_LE _
      by_cases h1 : P_LE S_LE
      · rw [ite_eq_left_iff.mpr (fun hn => absurd ⟨h1, h2⟩ hn),
            ite_eq_left_iff.mpr (fun hn => absurd h1 hn)]
      · rw [ite_eq_right_iff.mpr (fun h => absurd h.1 h1),
            ite_eq_right_iff.mpr (fun h => absurd h h1)]
    · rw [ite_eq_right_iff.mpr (fun h => absurd h h2)]
      apply Finset.sum_eq_zero; intro S_LE _
      exact ite_eq_right_iff.mpr (fun h => absurd h.2 h2)
  -- Act on `productState φ`, shift cut `c → a`, and apply `U₀_L ⊗ U₀_R`
  have hcut_ac : a ≤ c := Nat.le_add_right _ _
  have hcut_cn : c ≤ a + b := by
    have hj := jstar.isLt
    have hmul : (jstar.val + 1) * r ≤ (L + 1) * r := Nat.mul_le_mul_right r (by omega)
    simp only [c, k, cutPos, Fin.val_castSucc, Fin.val_succ]; omega
  let u_c : (Fin (forestActive F) → BondIdx d a b r L k) → (LS → Fin d) → ℂ :=
    fun q => A_sum q *ᵥ (fun u => ∏ j : LS, φ j.val (u j))
  let v_c : (Fin (forestActive F) → BondIdx d a b r L k) → (RS → Fin d) → ℂ :=
    fun q => B_sum q *ᵥ (fun v => ∏ j : RS, φ j.val (v j))
  have hstate_c :
      (∑ S ∈ Finset.univ.filter (inBucket m jstar F),
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S) *ᵥ productState φ =
      fun w : Configurations d (a + b) =>
        ∑ q : Fin (forestActive F) → BondIdx d a b r L k,
          u_c q (fun j => w j.val) * v_c q (fun j => w j.val) := by
    rw [hbucket_op, Matrix.sum_mulVec]
    funext w
    simp only [Finset.sum_apply]
    apply Finset.sum_congr rfl; intro q _
    rw [productState_factorize_cut (c := c) φ]
    have hmv := embedTerm_left_right_mulVec_tensor (c := c) (A_sum q) (B_sum q)
      (fun u => ∏ j : LS, φ j.val (u j)) (fun v => ∏ j : RS, φ j.val (v j))
    exact congrFun hmv w
  -- Shift each `q`-term from cut `c` to cut `a`
  have hshift : ∀ q,
      ∃ (u' : (midSites (a + b) a c → Fin d) → Configurations d a → ℂ)
        (v' : (midSites (a + b) a c → Fin d) → Configurations d b → ℂ),
        ∀ (x : Configurations d a) (y : Configurations d b),
          u_c q (fun j => Fin.append x y j.val) * v_c q (fun j => Fin.append x y j.val) =
            ∑ z : midSites (a + b) a c → Fin d, u' z x * v' z y :=
    fun q => pure_tensor_cut_shift hcut_ac hcut_cn (u_c q) (v_c q)
  choose u_sh v_sh hsh using hshift
  -- Lift `u_sh q z : Configurations d a → ℂ` and `v_sh q z : Configurations d b → ℂ` to `leftSites`/`rightSites` at `a`
  let eL : (leftSites (a + b) a → Fin d) ≃ Configurations d a :=
    { toFun := fun u i => u ⟨⟨i.val, by have := i.isLt; omega⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, i.isLt⟩⟩
      invFun := fun x j => x ⟨j.val.val, (Finset.mem_filter.mp j.prop).2⟩
      left_inv := fun u => by funext j; congr 1
      right_inv := fun x => by funext i; rfl }
  let eR : (rightSites (a + b) a → Fin d) ≃ Configurations d b :=
    { toFun := fun v i => v ⟨⟨a + i.val, by have := i.isLt; omega⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp⟩⟩
      invFun := fun y j => y ⟨j.val.val - a, by
        have := j.val.isLt; have := (Finset.mem_filter.mp j.prop).2; omega⟩
      left_inv := fun v => by
        funext j; dsimp only; congr 1; apply Subtype.ext; apply Fin.ext; dsimp
        have := (Finset.mem_filter.mp j.prop).2; omega
      right_inv := fun y => by funext i; dsimp only; congr 1; apply Fin.ext; dsimp; omega }
  let u_a : ((Fin (forestActive F) → BondIdx d a b r L k) × (midSites (a + b) a c → Fin d)) →
      Configurations d a → ℂ :=
    fun idx x => (U₀_L *ᵥ (fun u => u_sh idx.1 idx.2 (eL u))) (eL.symm x)
  let v_a : ((Fin (forestActive F) → BondIdx d a b r L k) × (midSites (a + b) a c → Fin d)) →
      Configurations d b → ℂ :=
    fun idx y => (U₀_R *ᵥ (fun v => v_sh idx.1 idx.2 (eR v))) (eR.symm y)
  refine ⟨u_a, v_a, fun x y => ?_⟩
  have hstate_a :
      (∑ S ∈ Finset.univ.filter (inBucket m jstar F),
        totalTerm (fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)) S) *ᵥ productState φ =
      ∑ idx : (Fin (forestActive F) → BondIdx d a b r L k) × (midSites (a + b) a c → Fin d),
        fun w : Configurations d (a + b) =>
          u_sh idx.1 idx.2 (eL (fun j => w j.val)) * v_sh idx.1 idx.2 (eR (fun j => w j.val)) := by
    rw [hstate_c]
    funext w
    simp only [Finset.sum_apply, Fintype.sum_prod_type]
    let xw : Configurations d a := eL (fun j => w j.val)
    let yw : Configurations d b := eR (fun j => w j.val)
    have hw_eq : Fin.append xw yw = w := by
      funext i
      by_cases hi : i.val < a
      · rw [fin_append_lt xw yw i hi]; rfl
      · rw [fin_append_ge xw yw i (Nat.le_of_not_lt hi)]
        simp only [yw, eR, Equiv.coe_fn_mk]; congr 1; ext; dsimp; omega
    apply Finset.sum_congr rfl; intro q _
    have hq := hsh q xw yw
    rw [hw_eq] at hq
    exact hq
  simp only [coefficients]
  rw [hstate_a, Matrix.mulVec_sum, Finset.sum_apply]
  apply Finset.sum_congr rfl; intro idx _
  have hmv := embedTerm_left_right_mulVec_tensor (c := a) U₀_L U₀_R
    (fun u => u_sh idx.1 idx.2 (eL u)) (fun v => v_sh idx.1 idx.2 (eR v))
  rw [congrFun hmv (Fin.append x y)]
  simp only [u_a, v_a]
  congr 1
  · congr 1; funext j; exact fin_append_lt x y j.val (Finset.mem_filter.mp j.prop).2
  · congr 1; funext j; exact fin_append_ge x y j.val (Finset.mem_filter.mp j.prop).2

/-! ============================================================================
    Section 6: Rank-error assembly and main theorems
    ============================================================================ -/

/-! ### Helper arithmetic bounds -/

private lemma nat_pow_cast_eq_exp_mul_log {d E : ℕ} (hd : 2 ≤ d) :
    ((d ^ E : ℕ) : ℝ) = Real.exp ((E : ℝ) * Real.log (d : ℝ)) := by
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  rw [Nat.cast_pow, ← Real.log_pow, Real.exp_log (pow_pos hd_pos E)]

private lemma sqrt_24_succ_le (k : ℕ) :
    Real.sqrt (24 * ((k : ℝ) + 1)) ≤ 5 * Real.sqrt (k : ℝ) + 5 := by
  have h1 : 0 ≤ (k : ℝ) := Nat.cast_nonneg k
  have h2 : 0 ≤ 5 * Real.sqrt (k : ℝ) + 5 := by positivity
  rw [Real.sqrt_le_left h2]
  have hsq : Real.sqrt (k : ℝ) ^ 2 = (k : ℝ) := Real.sq_sqrt h1
  nlinarith [Real.sqrt_nonneg (k : ℝ)]

private lemma exp_neg_one_le_half : Real.exp (-1 : ℝ) ≤ 1 / 2 := by
  rw [Real.exp_neg]
  have h2 : (2 : ℝ) ≤ Real.exp 1 := by linarith [Real.add_one_le_exp (1 : ℝ)]
  rw [one_div]
  exact inv_anti₀ (by norm_num) h2

private lemma card_bondIdx_eq {d a b r L : ℕ} (hbL : (L + 1) * r < b) (jstar : Fin L) :
    Fintype.card (BondIdx d a b r L jstar.succ.castSucc) = d ^ (2 * r) := by
  unfold BondIdx
  rw [Fintype.card_prod, Fintype.card_fun, Fintype.card_coe, Fintype.card_fin]
  have hidx : jstar.succ.castSucc.succ = jstar.succ.succ.castSucc := Fin.ext (by simp)
  rw [hidx, blkSet_mid_card hbL jstar.succ, ← pow_add, two_mul]

private lemma card_midSites_cutPos_le {a b r L : ℕ} (hbL : (L + 1) * r < b) (jstar : Fin L) :
    (midSites (a + b) a (cutPos a r jstar.succ.castSucc)).card ≤ L * r := by
  have h1 : a ≤ cutPos a r jstar.succ.castSucc := Nat.le_add_right _ _
  have hj : jstar.val + 1 ≤ L := jstar.isLt
  have h2 : cutPos a r jstar.succ.castSucc ≤ a + b := by
    simp only [cutPos, Fin.val_castSucc, Fin.val_succ]
    have hm : (jstar.val + 1) * r ≤ (L + 1) * r := Nat.mul_le_mul_right r (by omega)
    omega
  rw [card_midSites h1 h2]
  simp only [cutPos, Fin.val_castSucc, Fin.val_succ, Nat.add_sub_cancel_left]
  exact Nat.mul_le_mul_right r hj

private lemma norm_le_one_of_conjTranspose_mul_self {ι : Type*} [Fintype ι] [DecidableEq ι]
    [Nonempty ι] {U : Matrix ι ι ℂ} (hU : Uᴴ * U = 1) : ‖U‖ ≤ 1 := by
  have hsq := Matrix.l2_opNorm_conjTranspose_mul_self U
  rw [hU, norm_one] at hsq
  nlinarith [norm_nonneg U]

private lemma good_buckets_rank_bound {d a b r L M₀ D m : ℕ} (hd : 2 ≤ d)
    (hbL : (L + 1) * r < b)
    (G_loc : (j : Fin (L + 2)) → Fin M₀ → Fin (2 ^ D) →
      Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ)
    (U₀_L : Matrix (leftSites (a + b) a → Fin d) (leftSites (a + b) a → Fin d) ℂ)
    (U₀_R : Matrix (rightSites (a + b) a → Fin d) (rightSites (a + b) a → Fin d) ℂ)
    (φ : Fin (a + b) → Fin d → ℂ) :
    let G_emb : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) →
        Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
      fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)
    let Good : Finset (Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) :=
      Finset.univ.filter (fun S => ∃ jstar : Fin L, isAffordable m jstar S)
    let ψ_good : State d (a + b) :=
      (embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
        ((∑ S ∈ Good, totalTerm G_emb S) *ᵥ productState φ)
    ∃ (R : ℕ) (u : Fin R → Configurations d a → ℂ) (v : Fin R → Configurations d b → ℂ),
      R ≤ d ^ (L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r) ∧
      ∀ x y, coefficients (a := a) (b := b) ψ_good x y = ∑ i : Fin R, u i x * v i y := by
  classical
  intro G_emb Good ψ_good
  let ValidAff : Finset (DForest M₀ D) :=
    Finset.univ.filter (fun F => (∀ a₀, (F a₀).Valid) ∧ forestSplits F + forestActive F ≤ m)
  let Buckets : Finset (Fin L × DForest M₀ D) := Finset.univ ×ˢ ValidAff
  let bucketSet : Fin L × DForest M₀ D →
      Finset (Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) :=
    fun p => Finset.univ.filter (inBucket m p.1 p.2)
  have hBuckets_disj : Set.PairwiseDisjoint (Buckets : Set (Fin L × DForest M₀ D)) bucketSet := by
    intro p₁ hp₁ p₂ hp₂ hne
    rw [Function.onFun, Finset.disjoint_left]
    intro S hS₁ hS₂
    simp only [Buckets, ValidAff, Finset.mem_coe, Finset.mem_product, Finset.mem_univ, true_and,
      Finset.mem_filter] at hp₁ hp₂
    have hb₁ : inBucket m p₁.1 p₁.2 S := (Finset.mem_filter.mp hS₁).2
    have hb₂ : inBucket m p₂.1 p₂.2 S := (Finset.mem_filter.mp hS₂).2
    have haff₁ : isAffordable m p₁.1 S := by
      unfold isAffordable; rw [hb₁.2]; exact hp₁.2
    have haff₂ : isAffordable m p₂.1 S := by
      unfold isAffordable; rw [hb₂.2]; exact hp₂.2
    rcases lt_trichotomy p₁.1.val p₂.1.val with hlt | heq | hgt
    · exact hb₂.1 p₁.1 hlt haff₁
    · have hj : p₁.1 = p₂.1 := Fin.ext heq
      have hF : p₁.2 = p₂.2 := by rw [← hb₁.2, ← hb₂.2, hj]
      exact hne (Prod.ext hj hF)
    · exact hb₁.1 p₂.1 hgt haff₂
  have hBuckets_union : Buckets.biUnion bucketSet = Good := by
    ext S
    simp only [Finset.mem_biUnion, bucketSet, Buckets, ValidAff, Good, Finset.mem_product,
      Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · rintro ⟨⟨jstar, F⟩, ⟨_, hFaff⟩, hS⟩
      refine ⟨jstar, ?_⟩
      unfold isAffordable; rw [hS.2]; exact hFaff
    · rintro ⟨j₀, hj₀⟩
      have hex : ∃ n : ℕ, ∃ hn : n < L, isAffordable m ⟨n, hn⟩ S := ⟨j₀.val, j₀.isLt, hj₀⟩
      let n₀ := Nat.find hex
      have hspec := Nat.find_spec hex
      let jstar : Fin L := ⟨n₀, hspec.1⟩
      let F : DForest M₀ D := bondForest jstar S
      refine ⟨(jstar, F), ⟨fun a₀ => buildTree_valid _ _ _, hspec.2⟩, ⟨fun j hj => ?_, rfl⟩⟩
      intro haff
      exact Nat.find_min hex hj ⟨j.isLt, haff⟩
  have hGood_sum :
      (∑ S ∈ Good, totalTerm G_emb S) =
        ∑ p ∈ Buckets, ∑ S ∈ bucketSet p, totalTerm G_emb S := by
    rw [← hBuckets_union, Finset.sum_biUnion hBuckets_disj]
  let Fiber : Fin L × DForest M₀ D → Type := fun p =>
    (Fin (forestActive p.2) → BondIdx d a b r L p.1.succ.castSucc) ×
    (midSites (a + b) a (cutPos a r p.1.succ.castSucc) → Fin d)
  have hbucket_fact : ∀ p : Fin L × DForest M₀ D,
      ∃ (u_p : Fiber p → Configurations d a → ℂ) (v_p : Fiber p → Configurations d b → ℂ),
        p ∈ Buckets →
        ∀ x y, coefficients (a := a) (b := b)
          ((embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
            ((∑ S ∈ bucketSet p, totalTerm G_emb S) *ᵥ productState φ)) x y =
          ∑ idx : Fiber p, u_p idx x * v_p idx y := by
    intro p
    by_cases hp : p ∈ Buckets
    · have hFV : ∀ a₀, (p.2 a₀).Valid := by
        simp only [Buckets, ValidAff, Finset.mem_product, Finset.mem_univ, true_and,
          Finset.mem_filter] at hp
        exact hp.1
      obtain ⟨u_p, v_p, huv⟩ := bucket_sum_rank_cut_a hbL m p.1 p.2 hFV G_loc U₀_L U₀_R φ
      exact ⟨u_p, v_p, fun _ => huv⟩
    · exact ⟨fun _ _ => 0, fun _ _ => 0, fun h => absurd h hp⟩
  choose u_b v_b hb_eq using hbucket_fact
  let S_idx : Finset (Σ p : Fin L × DForest M₀ D, Fiber p) :=
    Buckets.sigma (fun p => (Finset.univ : Finset (Fiber p)))
  let R : ℕ := S_idx.card
  let eIdx : {s // s ∈ S_idx} ≃ Fin R := S_idx.equivFin
  let u : Fin R → Configurations d a → ℂ := fun i x => u_b (eIdx.symm i).val.1 (eIdx.symm i).val.2 x
  let v : Fin R → Configurations d b → ℂ := fun i y => v_b (eIdx.symm i).val.1 (eIdx.symm i).val.2 y
  have hψ_good_eq : ∀ x y, coefficients (a := a) (b := b) ψ_good x y =
      ∑ i : Fin R, u i x * v i y := by
    intro x y
    have h1 : ψ_good = ∑ p ∈ Buckets,
        (embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
          ((∑ S ∈ bucketSet p, totalTerm G_emb S) *ᵥ productState φ) := by
      dsimp only [ψ_good]
      rw [hGood_sum, Matrix.sum_mulVec, Matrix.mulVec_sum]
    calc coefficients (a := a) (b := b) ψ_good x y
        = ∑ p ∈ Buckets, coefficients (a := a) (b := b)
            ((embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
              ((∑ S ∈ bucketSet p, totalTerm G_emb S) *ᵥ productState φ)) x y := by
          simp only [coefficients, h1, Finset.sum_apply]
      _ = ∑ p ∈ Buckets, ∑ idx : Fiber p, u_b p idx x * v_b p idx y := by
          apply Finset.sum_congr rfl; intro p hp; exact hb_eq p hp x y
      _ = ∑ s ∈ S_idx, u_b s.1 s.2 x * v_b s.1 s.2 y := by
          symm
          exact Finset.sum_sigma Buckets (fun p => (Finset.univ : Finset (Fiber p)))
            (fun s => u_b s.1 s.2 x * v_b s.1 s.2 y)
      _ = ∑ s : {s // s ∈ S_idx}, u_b s.val.1 s.val.2 x * v_b s.val.1 s.val.2 y := by
          rw [Finset.sum_coe_sort S_idx (fun s => u_b s.1 s.2 x * v_b s.1 s.2 y)]
      _ = ∑ i : Fin R, u i x * v i y := by
          exact Fintype.sum_equiv eIdx _ _ (fun s => by
            dsimp only [u, v]
            rw [Equiv.symm_apply_apply])
  have hR_card : R ≤ d ^ (L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r) := by
    have hcard_idx : R = ∑ p ∈ Buckets, Fintype.card (Fiber p) := by
      simp only [R, S_idx, Finset.card_sigma, Finset.card_univ]
    have hfiber_le : ∀ p ∈ Buckets, Fintype.card (Fiber p) ≤ d ^ (2 * r * m + L * r) := by
      intro p hp
      simp only [Buckets, ValidAff, Finset.mem_product, Finset.mem_univ, true_and,
        Finset.mem_filter] at hp
      have hact_le : forestActive p.2 ≤ m := by omega
      dsimp only [Fiber]
      rw [Fintype.card_prod, Fintype.card_fun, Fintype.card_fun, Fintype.card_fin,
        Fintype.card_fin, Fintype.card_coe, card_bondIdx_eq hbL p.1, ← pow_mul, pow_add]
      apply Nat.mul_le_mul
      · exact Nat.pow_le_pow_right (by omega) (Nat.mul_le_mul_left (2 * r) hact_le)
      · exact Nat.pow_le_pow_right (by omega) (card_midSites_cutPos_le hbL p.1)
    have hValid_card : ValidAff.card ≤ 2 ^ (4 * M₀ + 5 * m + 1) := by
      have hsub : ValidAff ⊆ Finset.univ.filter (fun F : DForest M₀ D => forestSplits F ≤ m) := by
        intro F hF
        simp only [ValidAff, Finset.mem_filter, Finset.mem_univ, true_and] at hF ⊢
        omega
      exact (Finset.card_le_card hsub).trans (card_forest_splits_le M₀ D m)
    have hBuckets_card : Buckets.card ≤ d ^ (L + (4 * M₀ + 5 * m + 1)) := by
      have hbc : Buckets.card = L * ValidAff.card := by
        simp [Buckets, Finset.card_product]
      rw [hbc]
      calc L * ValidAff.card
          ≤ 2 ^ L * 2 ^ (4 * M₀ + 5 * m + 1) :=
            Nat.mul_le_mul Nat.lt_two_pow_self.le hValid_card
        _ = 2 ^ (L + (4 * M₀ + 5 * m + 1)) := (pow_add 2 _ _).symm
        _ ≤ d ^ (L + (4 * M₀ + 5 * m + 1)) := Nat.pow_le_pow_left hd _
    calc R = ∑ p ∈ Buckets, Fintype.card (Fiber p) := hcard_idx
      _ ≤ ∑ _p ∈ Buckets, d ^ (2 * r * m + L * r) :=
          Finset.sum_le_sum hfiber_le
      _ = Buckets.card * d ^ (2 * r * m + L * r) := by simp
      _ ≤ d ^ (L + (4 * M₀ + 5 * m + 1)) * d ^ (2 * r * m + L * r) :=
          Nat.mul_le_mul_right _ hBuckets_card
      _ = d ^ (L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r) := by
          rw [← pow_add]; congr 1; omega
  exact ⟨R, u, v, hR_card, hψ_good_eq⟩

/-! ### Core rank-error approximation for driven evolution with `r ≥ 1` -/

theorem driven_rank_approx {d a b r : ℕ} (hd : 2 ≤ d) (hr : 1 ≤ r) (ha : 0 < a) (hb : 0 < b)
    {h : ℝ → LocalTerms d (a + b)} {φ : Fin (a + b) → Fin d → ℂ}
    {ψ : ℝ → State d (a + b)}
    (hφ : normalizedSites φ) (hev : DrivenEvolution r h (productState φ) ψ)
    {t : ℝ} (ht : 0 ≤ t) (k : ℕ) :
    let A : ℝ := ((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
      (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) * Real.log (d : ℝ)
    let B : ℝ := (30 + 15 * (r : ℝ)) * Real.log (d : ℝ)
    ∃ (R : ℕ) (u : Fin R → Configurations d a → ℂ) (v : Fin R → Configurations d b → ℂ),
      (R : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) ∧
      ∑ x : Configurations d a, ∑ y : Configurations d b,
        ‖coefficients (a := a) (b := b) (ψ t) x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 ≤
          Real.exp (-2 * (k : ℝ)) := by
  classical
  intro A B
  have hd1 : 1 ≤ d := by omega
  have hlogd_pos : 0 < Real.log (d : ℝ) := Real.log_pos (by exact_mod_cast (show 1 < d by omega))
  -- Core integer parameters
  set L : ℕ := Nat.ceil (Real.sqrt (24 * ((k : ℝ) + 1))) + 1
  set M₀ : ℕ := Nat.ceil (4 * (r : ℝ) * t) + 1
  set m : ℕ := Nat.ceil (96 * (r : ℝ) * t) + L
  have hL1 : 1 ≤ L := by omega
  have hM0_1 : 1 ≤ M₀ := by omega
  have hL_sq : 24 * ((k : ℝ) + 1) ≤ (L : ℝ) ^ 2 := by
    have h1 : Real.sqrt (24 * ((k : ℝ) + 1)) ≤ (L : ℝ) := by
      have hc := Nat.le_ceil (Real.sqrt (24 * ((k : ℝ) + 1)))
      have hcast : (L : ℝ) = (Nat.ceil (Real.sqrt (24 * ((k : ℝ) + 1))) : ℝ) + 1 := by
        simp [L]
      linarith
    have hsq := pow_le_pow_left₀ (Real.sqrt_nonneg _) h1 2
    rwa [Real.sq_sqrt (by positivity)] at hsq
  have hL_ub : (L : ℝ) ≤ 5 * Real.sqrt (k : ℝ) + 7 := by
    have hc : (Nat.ceil (Real.sqrt (24 * ((k : ℝ) + 1))) : ℝ) <
        Real.sqrt (24 * ((k : ℝ) + 1)) + 1 := Nat.ceil_lt_add_one (Real.sqrt_nonneg _)
    have hs := sqrt_24_succ_le k
    have hcast : (L : ℝ) = (Nat.ceil (Real.sqrt (24 * ((k : ℝ) + 1))) : ℝ) + 1 := by
      simp [L]
    linarith
  have hM0_lb : 4 * (r : ℝ) * t ≤ (M₀ : ℝ) := by
    have hc := Nat.le_ceil (4 * (r : ℝ) * t)
    have hcast : (M₀ : ℝ) = (Nat.ceil (4 * (r : ℝ) * t) : ℝ) + 1 := by simp [M₀]
    linarith
  have hM0_ub : (M₀ : ℝ) ≤ 4 * (r : ℝ) * t + 2 := by
    have hc : (Nat.ceil (4 * (r : ℝ) * t) : ℝ) < 4 * (r : ℝ) * t + 1 :=
      Nat.ceil_lt_add_one (by positivity)
    have hcast : (M₀ : ℝ) = (Nat.ceil (4 * (r : ℝ) * t) : ℝ) + 1 := by simp [M₀]
    linarith
  have hm_lb : 96 * (r : ℝ) * t + (L : ℝ) ≤ (m : ℝ) := by
    have hc := Nat.le_ceil (96 * (r : ℝ) * t)
    have hcast : (m : ℝ) = (Nat.ceil (96 * (r : ℝ) * t) : ℝ) + (L : ℝ) := by simp [m]
    linarith
  have hm_ub : (m : ℝ) ≤ 96 * (r : ℝ) * t + 5 * Real.sqrt (k : ℝ) + 8 := by
    have hc : (Nat.ceil (96 * (r : ℝ) * t) : ℝ) < 96 * (r : ℝ) * t + 1 :=
      Nat.ceil_lt_add_one (by positivity)
    have hcast : (m : ℝ) = (Nat.ceil (96 * (r : ℝ) * t) : ℝ) + (L : ℝ) := by simp [m]
    linarith
  -- Case split on whether the right side `b` is small or large
  by_cases hbL : (L + 1) * r < b
  · -- Main case: `(L + 1) * r < b`
    obtain ⟨U₀, B_loc, U₀_L, U₀_R, hU₀_unit, hU₀_fact, hψ_t_eq, hφ_int_0,
      hφ_int_cont, hφ_int_norm, hB_loc_int, hB_loc_bd, hφ_int_eq⟩ :=
      interaction_picture_setup (L := L) hr hφ hev ht
    set φ_int : ℝ → State d (a + b) := fun s => (U₀ s)ᴴ *ᵥ ψ s
    -- Choose dyadic depth `D` so microstep discretization error ≤ exp(-k) / 2
    set C_err : ℝ := 2 * Real.exp (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) *
      (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) ^ 2
    obtain ⟨D, hD⟩ := exists_nat_gt
      (max (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) (2 * C_err * Real.exp (k : ℝ)))
    set N : ℕ := M₀ * 2 ^ D
    have hN1 : 1 ≤ N := Nat.one_le_iff_ne_zero.mpr (by positivity)
    have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (by omega)
    have hD_le_N : (D : ℝ) ≤ (N : ℝ) := by
      have h1 : D ≤ 2 ^ D := Nat.lt_two_pow_self.le
      have h2 : 2 ^ D ≤ M₀ * 2 ^ D := Nat.le_mul_of_pos_left _ (by omega)
      exact_mod_cast h1.trans h2
    set δ : ℝ := t / (N : ℝ)
    have hδ0 : 0 ≤ δ := div_nonneg ht hN_pos.le
    have hstep_small : ((L + 2 : ℕ) : ℝ) * (r : ℝ) * δ ≤ 1 := by
      have h1 : ((L + 2 : ℕ) : ℝ) * (r : ℝ) * t ≤ (N : ℝ) :=
        (le_max_left _ _).trans (hD.le.trans hD_le_N)
      have hrew : ((L + 2 : ℕ) : ℝ) * (r : ℝ) * δ =
          (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) / (N : ℝ) := by simp only [δ]; ring
      rw [hrew, div_le_one hN_pos]
      exact h1
    have hdisc_le : 2 * (N : ℝ) * Real.exp (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) *
        (((L + 2 : ℕ) : ℝ) * (r : ℝ) * δ) ^ 2 ≤ Real.exp (-(k : ℝ)) / 2 := by
      have hrew : 2 * (N : ℝ) * Real.exp (((L + 2 : ℕ) : ℝ) * (r : ℝ) * t) *
          (((L + 2 : ℕ) : ℝ) * (r : ℝ) * δ) ^ 2 = C_err / (N : ℝ) := by
        simp only [C_err, δ]
        field_simp [hN_pos.ne']
      rw [hrew]
      have h2C : 2 * C_err * Real.exp (k : ℝ) ≤ (N : ℝ) :=
        (le_max_right _ _).trans (hD.le.trans hD_le_N)
      rw [div_le_div_iff₀ hN_pos (by norm_num : (0 : ℝ) < 2)]
      have hexp_mul : Real.exp (-(k : ℝ)) * Real.exp (k : ℝ) = 1 := by
        rw [← Real.exp_add]; simp
      have hC_nn : 0 ≤ C_err := by positivity
      have hexp_pos : 0 < Real.exp (k : ℝ) := Real.exp_pos _
      calc C_err * 2 = (2 * C_err * Real.exp (k : ℝ)) * Real.exp (-(k : ℝ)) := by
            have := congrArg (fun z => 2 * C_err * z) hexp_mul
            linarith
        _ ≤ (N : ℝ) * Real.exp (-(k : ℝ)) :=
            mul_le_mul_of_nonneg_right h2C (Real.exp_pos _).le
        _ = Real.exp (-(k : ℝ)) * (N : ℝ) := mul_comm _ _
    -- Set up embedded bond operators `B_emb` and micro-step operators `G_loc`, `G_emb`
    let B_emb : Fin (L + 2) → ℝ → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
      fun j s => embedTerm (bondSupp a b r L j) (B_loc j s)
    have hB_emb_int : ∀ j, IntervalIntegrable (B_emb j) volume 0 t := by
      intro j
      obtain ⟨Lj, hLj⟩ := embedTerm_linearMap_apply (d := d) (bondSupp a b r L j)
      let CL := (Lj.restrictScalars ℝ).toContinuousLinearMap
      refine (clm_intervalIntegrable_comp CL (hB_loc_int j)).congr_ae (Filter.Eventually.of_forall (fun s => ?_))
      exact hLj (B_loc j s)
    have hB_emb_bd : ∀ j s, 0 ≤ s → s ≤ t → ‖B_emb j s‖ ≤ (r : ℝ) := fun j s hs0 hst =>
      (norm_embedTerm_le _ _).trans (hB_loc_bd j s hs0 hst)
    have hnonempty : Nonempty (Configurations d (a + b)) := ⟨fun _ => ⟨0, by omega⟩⟩
    have hdisc := microstep_discretization_error (K := L + 2) (N := N) hN1 ht (Nat.cast_nonneg r)
      B_emb hB_emb_int hB_emb_bd φ_int hφ_int_cont hφ_int_norm hφ_int_eq hstep_small
    -- Define `G_flat_loc`, `G_loc`, `G_emb`
    let G_flat_loc : (j : Fin (L + 2)) → Fin N →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
      fun j p => (-Complex.I) • ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B_loc j s
    let G_loc : (j : Fin (L + 2)) → Fin M₀ → Fin (2 ^ D) →
        Matrix (bondSupp a b r L j → Fin d) (bondSupp a b r L j → Fin d) ℂ :=
      fun j a₀ i => G_flat_loc j ⟨a₀.val * 2 ^ D + i.val, by
        have ha₀ := a₀.isLt; have hi := i.isLt
        calc a₀.val * 2 ^ D + i.val < a₀.val * 2 ^ D + 2 ^ D := by omega
          _ = (a₀.val + 1) * 2 ^ D := by ring
          _ ≤ M₀ * 2 ^ D := Nat.mul_le_mul_right _ ha₀⟩
    let G_emb : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) →
        Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ :=
      fun j a₀ i => embedTerm (bondSupp a b r L j) (G_loc j a₀ i)
    have hp_sub : ∀ p : Fin N, 0 ≤ (p.val : ℝ) * δ ∧ (p.val : ℝ) * δ ≤ ((p.val : ℝ) + 1) * δ ∧
        ((p.val : ℝ) + 1) * δ ≤ t := by
      intro p
      refine ⟨mul_nonneg (Nat.cast_nonneg _) hδ0, by nlinarith only [hδ0], ?_⟩
      have hp1 : ((p.val : ℝ) + 1) ≤ (N : ℝ) := by exact_mod_cast p.isLt
      have hNδ : (N : ℝ) * δ = t := mul_div_cancel₀ t hN_pos.ne'
      calc ((p.val : ℝ) + 1) * δ ≤ (N : ℝ) * δ := mul_le_mul_of_nonneg_right hp1 hδ0
        _ = t := hNδ
    have hG_flat_emb : ∀ (j : Fin (L + 2)) (p : Fin N),
        embedTerm (bondSupp a b r L j) (G_flat_loc j p) =
          (-Complex.I) • ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B_emb j s := by
      intro j p
      rcases hp_sub p with ⟨ht0, ht01, ht1⟩
      have hBj_sub : IntervalIntegrable (B_loc j) volume ((p.val : ℝ) * δ) (((p.val : ℝ) + 1) * δ) :=
        (hB_loc_int j).mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
          (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
      simp only [G_flat_loc, embedTerm_smul]
      rw [intervalIntegral_embedTerm (bondSupp a b r L j) _ hBj_sub]
    -- Show `W_tot` from `microstep_discretization_error` equals `∑ S, totalTerm G_emb S`
    have hW_eq_sum :
        (List.ofFn (fun p : Fin N =>
          (List.ofFn (fun j : Fin (L + 2) =>
            (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ) +
              (-Complex.I) • ∫ s in ((p.rev.val : ℝ) * δ)..(((p.rev.val : ℝ) + 1) * δ),
                B_emb j.rev s)).prod)).prod =
        ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool, totalTerm G_emb S := by
      rw [← nested_prod_one_add_expand G_emb]
      let W_step : Fin N → Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ := fun p =>
        (List.ofFn (fun j : Fin (L + 2) =>
          (1 : Matrix (Configurations d (a + b)) (Configurations d (a + b)) ℂ) +
            (-Complex.I) • ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B_emb j.rev s)).prod
      change (List.ofFn (fun p : Fin (M₀ * 2 ^ D) => W_step p.rev)).prod = _
      rw [prod_fin_mul_rev M₀ (2 ^ D) W_step]
      congr 1; congr 1; funext a₀; congr 1; congr 1; funext i
      dsimp only [W_step]
      congr 1; congr 1; funext j
      simp only [G_emb, G_loc, hG_flat_emb]
    have hdisc_sum :
        ‖WithLp.toLp 2 (φ_int t - (∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
          totalTerm G_emb S) *ᵥ productState φ)‖ ≤ Real.exp (-(k : ℝ)) / 2 := by
      dsimp only at hdisc
      rw [hφ_int_0, hW_eq_sum] at hdisc
      exact hdisc.trans hdisc_le
    -- Bound `‖G_emb j a₀ i‖ ≤ (r : ℝ) * δ`
    set w : ℝ := (r : ℝ) * δ
    have hw0 : 0 ≤ w := mul_nonneg (Nat.cast_nonneg r) hδ0
    have hG_emb_bd : ∀ j a₀ i, ‖G_emb j a₀ i‖ ≤ w := by
      intro j a₀ i
      let p : Fin N := ⟨a₀.val * 2 ^ D + i.val, by
        have ha₀ := a₀.isLt; have hi := i.isLt
        calc a₀.val * 2 ^ D + i.val < a₀.val * 2 ^ D + 2 ^ D := by omega
          _ = (a₀.val + 1) * 2 ^ D := by ring
          _ ≤ M₀ * 2 ^ D := Nat.mul_le_mul_right _ ha₀⟩
      change ‖embedTerm (bondSupp a b r L j) (G_flat_loc j p)‖ ≤ w
      rw [hG_flat_emb j p, norm_smul, norm_neg, Complex.norm_I, one_mul]
      rcases hp_sub p with ⟨ht0, ht01, ht1⟩
      have hBj_sub : IntervalIntegrable (B_emb j) volume ((p.val : ℝ) * δ) (((p.val : ℝ) + 1) * δ) :=
        (hB_emb_int j).mono_set (uIcc_subset_uIcc (by rw [uIcc_of_le ht]; exact ⟨ht0, ht01.trans ht1⟩)
          (by rw [uIcc_of_le ht]; exact ⟨ht0.trans ht01, ht1⟩))
      calc ‖∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), B_emb j s‖
          ≤ ∫ s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), ‖B_emb j s‖ :=
            intervalIntegral.norm_integral_le_integral_norm ht01
        _ ≤ ∫ _s in ((p.val : ℝ) * δ)..(((p.val : ℝ) + 1) * δ), (r : ℝ) := by
            apply intervalIntegral.integral_mono_on ht01 hBj_sub.norm intervalIntegrable_const
            intro s hs; exact hB_emb_bd j s (ht0.trans hs.1) (hs.2.trans ht1)
        _ = w := by rw [intervalIntegral.integral_const, smul_eq_mul]; simp only [w]; ring
    have hw_small : (2 ^ D : ℝ) * w ≤ 1 / 4 := by
      have hM0_pos : (0 : ℝ) < (M₀ : ℝ) := Nat.cast_pos.mpr (by omega)
      have h2D_pos : (0 : ℝ) < (2 ^ D : ℝ) := by positivity
      have heq : (2 ^ D : ℝ) * w = (r : ℝ) * t / (M₀ : ℝ) := by
        simp only [w, δ, N]; push_cast; field_simp [hM0_pos.ne', h2D_pos.ne']
      rw [heq, div_le_iff₀ hM0_pos]
      linarith
    have h4L_eq : 4 * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w = 4 * (L : ℝ) * (r : ℝ) * t := by
      have hN_eq : (M₀ : ℝ) * (2 ^ D : ℝ) = (N : ℝ) := by simp [N]
      have hNδ : (N : ℝ) * δ = t := mul_div_cancel₀ t hN_pos.ne'
      calc 4 * (L : ℝ) * (M₀ : ℝ) * (2 ^ D : ℝ) * w
          = 4 * (L : ℝ) * (r : ℝ) * (((M₀ : ℝ) * (2 ^ D : ℝ)) * δ) := by simp only [w]; ring
        _ = 4 * (L : ℝ) * (r : ℝ) * t := by rw [hN_eq, hNδ]
    -- Partition histories `S` into `Good` (has an affordable bond) and `Bad` (no affordable bond)
    let Good : Finset (Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) :=
      Finset.univ.filter (fun S => ∃ jstar : Fin L, isAffordable m jstar S)
    let Bad : Finset (Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool) :=
      Finset.univ.filter (fun S => ∀ jstar : Fin L, ¬ isAffordable m jstar S)
    have hGB_disj : Disjoint Good Bad := by
      rw [Finset.disjoint_left]; intro S h1 h2
      simp only [Good, Bad, Finset.mem_filter] at h1 h2
      rcases h1.2 with ⟨jstar, hj⟩
      exact h2.2 jstar hj
    have hGB_union : Good ∪ Bad = Finset.univ := by
      ext S
      simp only [Good, Bad, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
      by_cases hS : ∃ jstar : Fin L, isAffordable m jstar S
      · exact Or.inl hS
      · exact Or.inr (fun jstar hj => hS ⟨jstar, hj⟩)
    have hsum_split :
        (∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool, totalTerm G_emb S) =
          (∑ S ∈ Good, totalTerm G_emb S) + (∑ S ∈ Bad, totalTerm G_emb S) := by
      rw [← hGB_union, Finset.sum_union hGB_disj]
    -- Exponential moment tail bound on `Bad`
    have hBad_norm : ‖∑ S ∈ Bad, totalTerm G_emb S‖ ≤ Real.exp (-(k : ℝ)) / 2 := by
      have hexp_mom := exponential_moment_bound L M₀ D hL1 w hw0 hw_small
      rw [h4L_eq] at hexp_mom
      have hterm_le : ∀ S ∈ Bad, ‖totalTerm G_emb S‖ ≤
          Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
            ((∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
              if S j a₀ i then w else (1 : ℝ)) *
              Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ))) := by
        intro S hS
        have hSbad : ∀ j : Fin L, ¬ isAffordable m j S := (Finset.mem_filter.mp hS).2
        have hscore_ge : (L : ℝ) * (m : ℝ) ≤ ∑ j : Fin L,
            ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ) := by
          calc (L : ℝ) * (m : ℝ) = ∑ _j : Fin L, (m : ℝ) := by simp
            _ ≤ ∑ j : Fin L,
                ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ) := by
                apply Finset.sum_le_sum; intro j _
                have hgt : m < forestSplits (bondForest j S) + forestActive (bondForest j S) :=
                  Nat.lt_of_not_ge (hSbad j)
                exact_mod_cast hgt.le
        have hexp_ge1 : (1 : ℝ) ≤ Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
            Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
              ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ)) := by
          rw [← Real.exp_add]
          exact Real.one_le_exp (by linarith only [hscore_ge])
        have hnt := norm_totalTerm_le G_emb hw0 hG_emb_bd S
        have hprod_nn : 0 ≤ ∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
            if S j a₀ i then w else (1 : ℝ) :=
          Finset.prod_nonneg (fun j _ => Finset.prod_nonneg (fun a₀ _ =>
            Finset.prod_nonneg (fun i _ => by cases S j a₀ i <;> simp [hw0])))
        calc ‖totalTerm G_emb S‖
            ≤ (∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) * 1 := by simpa only [mul_one] using hnt
          _ ≤ (∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) *
              (Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
                Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                  ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ))) :=
              mul_le_mul_of_nonneg_left hexp_ge1 hprod_nn
          _ = Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
              ((∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) *
                Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                  ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ))) := by
              ring
      calc ‖∑ S ∈ Bad, totalTerm G_emb S‖
          ≤ ∑ S ∈ Bad, ‖totalTerm G_emb S‖ := norm_sum_le _ _
        _ ≤ ∑ S ∈ Bad,
            Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
              ((∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) *
                Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                  ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ))) :=
            Finset.sum_le_sum hterm_le
        _ ≤ ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
            Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
              ((∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) *
                Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                  ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ))) := by
            apply Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
            intro S _ _
            have hprod_nn : 0 ≤ ∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ) :=
              Finset.prod_nonneg (fun j _ => Finset.prod_nonneg (fun a₀ _ =>
                Finset.prod_nonneg (fun i _ => by cases S j a₀ i <;> simp [hw0])))
            exact mul_nonneg (Real.exp_pos _).le (mul_nonneg hprod_nn (Real.exp_pos _).le)
        _ = Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) *
            ∑ S : Fin (L + 2) → Fin M₀ → Fin (2 ^ D) → Bool,
              (∏ j : Fin (L + 2), ∏ a₀ : Fin M₀, ∏ i : Fin (2 ^ D),
                if S j a₀ i then w else (1 : ℝ)) *
                Real.exp ((1 / 24 : ℝ) * ∑ j : Fin L,
                  ((forestSplits (bondForest j S) + forestActive (bondForest j S) : ℕ) : ℝ)) := by
            rw [← Finset.mul_sum]
        _ ≤ Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ)) * Real.exp (4 * (L : ℝ) * (r : ℝ) * t) :=
            mul_le_mul_of_nonneg_left hexp_mom (Real.exp_pos _).le
        _ = Real.exp (-(1 / 24 : ℝ) * (L : ℝ) * (m : ℝ) + 4 * (L : ℝ) * (r : ℝ) * t) := by
            rw [← Real.exp_add]
        _ ≤ Real.exp (-((k : ℝ) + 1)) := by
            apply Real.exp_le_exp.mpr
            have hLm : (1 / 24 : ℝ) * (L : ℝ) * (96 * (r : ℝ) * t + (L : ℝ)) ≤
                (1 / 24 : ℝ) * (L : ℝ) * (m : ℝ) :=
              mul_le_mul_of_nonneg_left hm_lb (by positivity)
            nlinarith only [hLm, hL_sq]
        _ = Real.exp (-(k : ℝ)) * Real.exp (-1 : ℝ) := by rw [← Real.exp_add]; congr 1; ring
        _ ≤ Real.exp (-(k : ℝ)) / 2 := by
            have h1 := mul_le_mul_of_nonneg_left exp_neg_one_le_half (Real.exp_pos (-(k : ℝ))).le
            linarith only [h1]
    -- Define the good approximation state `ψ_good := U₀ t *ᵥ ((∑ S ∈ Good, totalTerm G_emb S) *ᵥ productState φ)`
    let φ_good : State d (a + b) := (∑ S ∈ Good, totalTerm G_emb S) *ᵥ productState φ
    let ψ_good : State d (a + b) := U₀ t *ᵥ φ_good
    have herr_φ : ‖WithLp.toLp 2 (φ_int t - φ_good)‖ ≤ Real.exp (-(k : ℝ)) := by
      have hdiff_eq : WithLp.toLp 2 (φ_int t - φ_good) =
          WithLp.toLp 2 (φ_int t - (∑ S, totalTerm G_emb S) *ᵥ productState φ) +
          WithLp.toLp 2 ((∑ S ∈ Bad, totalTerm G_emb S) *ᵥ productState φ) := by
        apply PiLp.ext; intro x
        simp only [φ_good, hsum_split, Matrix.add_mulVec, WithLp.ofLp_add,
          Pi.sub_apply, Pi.add_apply]
        ring
      rw [hdiff_eq]
      have hbad_vec : ‖WithLp.toLp 2 ((∑ S ∈ Bad, totalTerm G_emb S) *ᵥ productState φ)‖ ≤
          Real.exp (-(k : ℝ)) / 2 := by
        have hmv := Matrix.l2_opNorm_mulVec (∑ S ∈ Bad, totalTerm G_emb S)
          (WithLp.toLp 2 (productState φ))
        have hnorm_prod : ‖WithLp.toLp 2 (productState φ)‖ = 1 := by
          rw [← hφ_int_0]; exact hφ_int_norm 0 le_rfl ht
        rw [hnorm_prod, mul_one] at hmv
        exact hmv.trans hBad_norm
      exact (norm_add_le _ _).trans (by linarith only [hdisc_sum, hbad_vec])
    have hU₀_norm : ‖U₀ t‖ ≤ 1 := norm_le_one_of_conjTranspose_mul_self (hU₀_unit t ht).1
    have herr_ψ : ‖WithLp.toLp 2 (ψ t - ψ_good)‖ ≤ Real.exp (-(k : ℝ)) := by
      have hsub : ψ t - ψ_good = U₀ t *ᵥ (φ_int t - φ_good) := by
        rw [hψ_t_eq, Matrix.mulVec_sub]
      rw [hsub]
      have hmv := Matrix.l2_opNorm_mulVec (U₀ t) (WithLp.toLp 2 (φ_int t - φ_good))
      calc ‖WithLp.toLp 2 (U₀ t *ᵥ (φ_int t - φ_good))‖
          ≤ ‖U₀ t‖ * ‖WithLp.toLp 2 (φ_int t - φ_good)‖ := hmv
        _ ≤ 1 * Real.exp (-(k : ℝ)) :=
            mul_le_mul hU₀_norm herr_φ (norm_nonneg _) zero_le_one
        _ = Real.exp (-(k : ℝ)) := one_mul _
    have hfrob_err : ∑ x : Configurations d a, ∑ y : Configurations d b,
        ‖coefficients (a := a) (b := b) (ψ t) x y -
          coefficients (a := a) (b := b) ψ_good x y‖ ^ 2 ≤ Real.exp (-2 * (k : ℝ)) := by
      have hcoeff_sub : ∀ x y, coefficients (a := a) (b := b) (ψ t) x y -
          coefficients (a := a) (b := b) ψ_good x y =
          coefficients (a := a) (b := b) (ψ t - ψ_good) x y := fun _ _ => rfl
      simp_rw [hcoeff_sub]
      rw [sum_coefficients_norm_sq (ψ t - ψ_good)]
      have hsq : ∑ w : Configurations d (a + b), ‖(ψ t - ψ_good) w‖ ^ 2 =
          ‖WithLp.toLp 2 (ψ t - ψ_good)‖ ^ 2 := by
        simpa using (EuclideanSpace.norm_sq_eq (WithLp.toLp 2 (ψ t - ψ_good))).symm
      rw [hsq]
      calc ‖WithLp.toLp 2 (ψ t - ψ_good)‖ ^ 2
          ≤ (Real.exp (-(k : ℝ))) ^ 2 := pow_le_pow_left₀ (norm_nonneg _) herr_ψ 2
        _ = Real.exp (-2 * (k : ℝ)) := by rw [← Real.exp_nat_mul]; congr 1; ring
    -- Factorize `ψ_good` across all affordable buckets using `good_buckets_rank_bound`
    obtain ⟨R, u, v, hR_card, hψ_good_eq_LR⟩ :=
      good_buckets_rank_bound (m := m) hd hbL G_loc U₀_L U₀_R φ
    have hψ_good_eq : ∀ x y, coefficients (a := a) (b := b) ψ_good x y =
        ∑ i : Fin R, u i x * v i y := by
      intro x y
      have hψ_eq : ψ_good =
          (embedTerm (leftSites (a + b) a) U₀_L * embedTerm (rightSites (a + b) a) U₀_R) *ᵥ
            ((∑ S ∈ Good, totalTerm G_emb S) *ᵥ productState φ) := by
        simp only [ψ_good, φ_good, hU₀_fact]
      rw [hψ_eq]
      exact hψ_good_eq_LR x y
    have hR_exp : (R : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) := by
      have hR_real : (R : ℝ) ≤ ((d ^ (L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r) : ℕ) : ℝ) :=
        Nat.cast_le.mpr hR_card
      rw [nat_pow_cast_eq_exp_mul_log hd] at hR_real
      refine hR_real.trans (Real.exp_le_exp.mpr ?_)
      have hexp_le : ((L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r : ℕ) : ℝ) ≤
          ((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
            (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) +
          (30 + 15 * (r : ℝ)) * Real.sqrt (k : ℝ) := by
        push_cast
        have h1 : (1 + (r : ℝ)) * (L : ℝ) ≤ (1 + (r : ℝ)) * (5 * Real.sqrt (k : ℝ) + 7) :=
          mul_le_mul_of_nonneg_left hL_ub (by positivity)
        have h2 : (5 + 2 * (r : ℝ)) * (m : ℝ) ≤
            (5 + 2 * (r : ℝ)) * (96 * (r : ℝ) * t + 5 * Real.sqrt (k : ℝ) + 8) :=
          mul_le_mul_of_nonneg_left hm_ub (by positivity)
        have hr_nn : (0 : ℝ) ≤ (r : ℝ) := Nat.cast_nonneg r
        nlinarith only [h1, h2, hM0_ub, hr_nn]
      calc ((L + (4 * M₀ + 5 * m + 1) + 2 * r * m + L * r : ℕ) : ℝ) * Real.log (d : ℝ)
          ≤ (((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
              (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) +
            (30 + 15 * (r : ℝ)) * Real.sqrt (k : ℝ)) * Real.log (d : ℝ) :=
            mul_le_mul_of_nonneg_right hexp_le hlogd_pos.le
        _ = A + B * Real.sqrt (k : ℝ) := by simp only [A, B]; ring
    refine ⟨R, u, v, hR_exp, ?_⟩
    simpa only [← hψ_good_eq] using hfrob_err
  · -- Small right side: `b ≤ (L + 1) * r`; exact rank `d ^ b` gives zero error!
    have hb_le : b ≤ (L + 1) * r := Nat.le_of_not_lt hbL
    let R : ℕ := Fintype.card (Configurations d b)
    let eB : Configurations d b ≃ Fin R := Fintype.equivFin (Configurations d b)
    let u : Fin R → Configurations d a → ℂ :=
      fun i x => coefficients (a := a) (b := b) (ψ t) x (eB.symm i)
    let v : Fin R → Configurations d b → ℂ :=
      fun i y => if y = eB.symm i then 1 else 0
    have hexact : ∀ x y, ∑ i : Fin R, u i x * v i y = coefficients (a := a) (b := b) (ψ t) x y := by
      intro x y
      rw [Finset.sum_eq_single (eB y)]
      · simp [u, v]
      · intro i _ hne
        have hy : y ≠ eB.symm i := fun hc => hne (by rw [hc, Equiv.apply_symm_apply])
        simp [v, hy]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hR_eq : R = d ^ b := by simp [R]
    have hR_card : R ≤ d ^ ((L + 1) * r) := by
      rw [hR_eq]; exact Nat.pow_le_pow_right (by omega) hb_le
    have hR_exp : (R : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) := by
      have hR_real : (R : ℝ) ≤ ((d ^ ((L + 1) * r) : ℕ) : ℝ) := Nat.cast_le.mpr hR_card
      rw [nat_pow_cast_eq_exp_mul_log hd] at hR_real
      refine hR_real.trans (Real.exp_le_exp.mpr ?_)
      have hexp_le : (((L + 1) * r : ℕ) : ℝ) ≤
          ((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
            (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) +
          (30 + 15 * (r : ℝ)) * Real.sqrt (k : ℝ) := by
        push_cast
        have h1 : (r : ℝ) * (L : ℝ) ≤ (r : ℝ) * (5 * Real.sqrt (k : ℝ) + 7) :=
          mul_le_mul_of_nonneg_left hL_ub (Nat.cast_nonneg r)
        have hsq : 0 ≤ Real.sqrt (k : ℝ) := Real.sqrt_nonneg _
        have hr_nn : (0 : ℝ) ≤ (r : ℝ) := Nat.cast_nonneg r
        have ht_term : 0 ≤ (16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t := by positivity
        nlinarith only [h1, hsq, hr_nn, ht_term]
      calc (((L + 1) * r : ℕ) : ℝ) * Real.log (d : ℝ)
          ≤ (((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
              (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) +
            (30 + 15 * (r : ℝ)) * Real.sqrt (k : ℝ)) * Real.log (d : ℝ) :=
            mul_le_mul_of_nonneg_right hexp_le hlogd_pos.le
        _ = A + B * Real.sqrt (k : ℝ) := by simp only [A, B]; ring
    refine ⟨R, u, v, hR_exp, ?_⟩
    have hzero : ∑ x : Configurations d a, ∑ y : Configurations d b,
        ‖coefficients (a := a) (b := b) (ψ t) x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 = 0 := by
      apply Finset.sum_eq_zero; intro x _
      apply Finset.sum_eq_zero; intro y _
      rw [hexact x y, sub_self, norm_zero, zero_pow two_ne_zero]
    rw [hzero]
    exact (Real.exp_pos _).le

/-! ### Stronger unified bound `E_α(ψ t) ≤ K * (t + α⁻¹)` for all driven evolutions -/

theorem driven_strong_log_free_renyi (d r : ℕ) (hd : 2 ≤ d) :
    ∃ K : ℝ, 0 < K ∧
      ∀ (a b : ℕ), 0 < a → 0 < b →
      ∀ (h : ℝ → LocalTerms d (a + b)) (φ : Fin (a + b) → Fin d → ℂ)
        (ψ : ℝ → State d (a + b)),
      normalizedSites φ → DrivenEvolution r h (productState φ) ψ →
      ∀ (t α : ℝ), 0 ≤ t → 0 < α → α < 1 / 2 →
        renyiEntropy (a := a) (b := b) α (ψ t) ≤ K * (t + α⁻¹) := by
  by_cases hr0 : r = 0
  · subst hr0
    refine ⟨1, zero_lt_one, fun a b ha hb h φ ψ hφ hev t α ht hα0 hα1 => ?_⟩
    obtain ⟨u, v, huv⟩ := drivenEvolution_r_zero_product hev ht
    have hnorm := drivenEvolution_norm_sq hφ hev ht
    have h0 := renyi_eq_zero_of_rank_one hd ha hb (ψ t) hnorm u v huv hα0 (by linarith)
    rw [h0]
    have hinv_pos : 0 < α⁻¹ := inv_pos.mpr hα0
    linarith
  · have hr1 : 1 ≤ r := Nat.one_le_iff_ne_zero.mpr hr0
    have hlogd_pos : 0 < Real.log (d : ℝ) := Real.log_pos (by exact_mod_cast (show 1 < d by omega))
    let C_t : ℝ := (16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * Real.log (d : ℝ)
    let C_0 : ℝ := (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ)) * Real.log (d : ℝ)
    let B : ℝ := (30 + 15 * (r : ℝ)) * Real.log (d : ℝ)
    let K : ℝ := max C_t (C_0 + (B ^ 2 / 2 + B + 4)) + 1
    have hK_pos : 0 < K := by
      have hCt : 0 ≤ C_t := by positivity
      have : C_t ≤ max C_t (C_0 + (B ^ 2 / 2 + B + 4)) := le_max_left _ _
      linarith
    refine ⟨K, hK_pos, fun a b ha hb h φ ψ hφ hev t α ht hα0 hα1 => ?_⟩
    have hnorm := drivenEvolution_norm_sq hφ hev ht
    let A : ℝ := C_t * t + C_0
    have hA_nn : 0 ≤ A := by
      have hCt : 0 ≤ C_t := by positivity
      have hC0 : 0 ≤ C_0 := by positivity
      nlinarith
    have hB_nn : 0 ≤ B := by positivity
    have happrox : ∀ k : ℕ, ∃ (R : ℕ) (u : Fin R → Configurations d a → ℂ)
        (v : Fin R → Configurations d b → ℂ),
        (R : ℝ) ≤ Real.exp (A + B * Real.sqrt (k : ℝ)) ∧
        ∑ x : Configurations d a, ∑ y : Configurations d b,
          ‖coefficients (a := a) (b := b) (ψ t) x y - ∑ i : Fin R, u i x * v i y‖ ^ 2 ≤
            Real.exp (-2 * (k : ℝ)) := by
      intro k
      have hA_eq : A = ((16 * (r : ℝ) + (5 + 2 * (r : ℝ)) * 96 * (r : ℝ)) * t +
          (8 + (5 + 2 * (r : ℝ)) * 8 + (1 + (r : ℝ)) * 7 + 1 + (r : ℝ))) * Real.log (d : ℝ) := by
        simp only [A, C_t, C_0]; ring
      rw [hA_eq]
      exact driven_rank_approx hd hr1 ha hb hφ hev ht k
    have hrenyi := renyi_le_of_rank_approx hd ha hb (ψ t) hnorm hA_nn hB_nn happrox hα0 hα1
    have hinv_ge1 : (1 : ℝ) ≤ α⁻¹ := by
      have : (2 : ℝ) ≤ α⁻¹ := by rw [le_inv_comm₀ (by norm_num) hα0]; linarith
      linarith
    have hC0_nn : 0 ≤ C_0 := by positivity
    have hCt_le_K : C_t ≤ K := by
      have := le_max_left C_t (C_0 + (B ^ 2 / 2 + B + 4))
      dsimp only [K]; linarith
    have hC0B_le_K : C_0 + (B ^ 2 / 2 + B + 4) ≤ K := by
      have := le_max_right C_t (C_0 + (B ^ 2 / 2 + B + 4))
      dsimp only [K]; linarith
    have hinv_pos : 0 < α⁻¹ := inv_pos.mpr hα0
    calc renyiEntropy (a := a) (b := b) α (ψ t)
        ≤ A + (B ^ 2 / 2 + B + 4) * α⁻¹ := hrenyi
      _ = C_t * t + C_0 + (B ^ 2 / 2 + B + 4) * α⁻¹ := rfl
      _ ≤ C_t * t + C_0 * α⁻¹ + (B ^ 2 / 2 + B + 4) * α⁻¹ := by nlinarith
      _ = C_t * t + (C_0 + (B ^ 2 / 2 + B + 4)) * α⁻¹ := by ring
      _ ≤ K * t + K * α⁻¹ := by nlinarith
      _ = K * (t + α⁻¹) := by ring

/-- Joint log-free upper bound for time-independent finite-range interactions. -/
theorem static_log_free_renyi (d r : ℕ) (hd : 2 ≤ d) :
    ∃ K : ℝ, 0 < K ∧
      ∀ (a b : ℕ), 0 < a → 0 < b →
      ∀ (h : LocalTerms d (a + b)) (φ : Fin (a + b) → Fin d → ℂ),
      BoundedInteraction r h → normalizedSites φ →
      ∀ (t α : ℝ), 0 ≤ t → 0 < α → α < 1 / 2 →
        renyiEntropy (a := a) (b := b) α (staticState h (productState φ) t) ≤
          K * (t + α⁻¹) := by
  obtain ⟨K, hK, hbound⟩ := driven_strong_log_free_renyi d r hd
  exact ⟨K, hK, fun a b ha hb h φ hh hφ t α ht hα0 hα1 =>
    hbound a b ha hb (fun _ => h) φ (staticState h (productState φ)) hφ
      (staticState_drivenEvolution h hh (productState φ)) t α ht hα0 hα1⟩

/-- Joint log-free upper bound for driven finite-range interactions. -/
theorem driven_log_free_renyi (d r : ℕ) (hd : 2 ≤ d) :
    ∃ K : ℝ, 0 < K ∧
      ∀ (a b : ℕ), 0 < a → 0 < b →
      ∀ (h : ℝ → LocalTerms d (a + b)) (φ : Fin (a + b) → Fin d → ℂ)
        (ψ : ℝ → State d (a + b)),
      normalizedSites φ → DrivenEvolution r h (productState φ) ψ →
      ∀ (t α : ℝ), 0 ≤ t → 0 < α → α < 1 / 2 →
        renyiEntropy (a := a) (b := b) α (ψ t) ≤ K * (t / α + (α⁻¹) ^ 2) := by
  obtain ⟨K, hK, hbound⟩ := driven_strong_log_free_renyi d r hd
  refine ⟨K, hK, fun a b ha hb h φ ψ hφ hev t α ht hα0 hα1 => ?_⟩
  have h1 := hbound a b ha hb h φ ψ hφ hev t α ht hα0 hα1
  have hinv_ge1 : (1 : ℝ) ≤ α⁻¹ := by
    have : (2 : ℝ) ≤ α⁻¹ := by rw [le_inv_comm₀ (by norm_num) hα0]; linarith
    linarith
  have ht_le : t ≤ t / α := by
    rw [div_eq_mul_inv]
    nlinarith
  have hinv_sq : α⁻¹ ≤ (α⁻¹) ^ 2 := by
    have : 0 < α⁻¹ := inv_pos.mpr hα0
    nlinarith
  have hsum : t + α⁻¹ ≤ t / α + (α⁻¹) ^ 2 := by linarith
  exact h1.trans (mul_le_mul_of_nonneg_left hsum hK.le)

end

end PC005540
