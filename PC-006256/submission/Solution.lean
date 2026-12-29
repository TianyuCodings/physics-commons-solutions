import Mathlib

open scoped BigOperators ContDiff

namespace MagneticBilliards

noncomputable section

/-- The Euclidean plane is ℂ, with the real coordinate first. -/
abbrev PhasePoint := ℂ × ℂ

/-- A smooth Jordan billiard table. Its boundary parameter runs once around the curve on [0, 1). -/
structure Table where
  interior : Set ℂ
  isOpen_interior : IsOpen interior
  isBounded_interior : Bornology.IsBounded interior
  isConnected_interior : IsConnected interior
  boundary : ℝ → ℂ
  boundary_periodic : Function.Periodic boundary 1
  boundary_simple : Set.InjOn boundary (Set.Ico 0 1)
  boundary_smooth : ContDiff ℝ ∞ boundary
  boundary_regular : ∀ s, deriv boundary s ≠ 0
  boundary_image : Set.range boundary = frontier interior

def Circular (T : Table) : Prop :=
  ∃ (c : ℂ) (r : ℝ), 0 < r ∧ Set.range T.boundary = Metric.sphere c r

def dot (v w : ℂ) : ℝ := v.re * w.re + v.im * w.im

def quarterTurn (v : ℂ) : ℂ := Complex.I * v

def rotate (θ : ℝ) (v : ℂ) : ℂ := (⟨Real.cos θ, Real.sin θ⟩ : ℂ) * v

/-- Free flow for the counterclockwise field convention, with signed time t. -/
def freeFlow (β : ℝ) (p : PhasePoint) (t : ℝ) : PhasePoint :=
  let v := rotate (β * t) p.2
  (p.1 + β⁻¹ • (quarterTurn p.2 - quarterTurn v), v)

def tangent (T : Table) (s : ℝ) : ℂ := deriv T.boundary s

def RegularImpact (T : Table) (s : ℝ) (v : ℂ) : Prop :=
  ‖v‖ = 1 ∧ dot v (quarterTurn (tangent T s)) ≠ 0

/-- Specular reflection preserves the tangential component and reverses the normal component. -/
def reflect (T : Table) (s : ℝ) (v : ℂ) : ℂ :=
  let w := tangent T s
  (2 * dot v w / dot w w) • w - v

/-- Follow the free orbit from a transverse impact in either time direction, through the
interior. The other endpoint can be interior, a transverse impact, or the starting point at t=0. -/
def ArcFromImpact (T : Table) (β s : ℝ) (v : ℂ) (t : ℝ) : Prop :=
  let p : PhasePoint := (T.boundary s, v)
  let q := freeFlow β p t
  RegularImpact T s v ∧
    (∀ u ∈ Set.Ioo (min 0 t) (max 0 t), (freeFlow β p u).1 ∈ T.interior) ∧
    (t = 0 ∨ q.1 ∈ T.interior ∨ ∃ s', q.1 = T.boundary s' ∧ RegularImpact T s' q.2)

def collisionPhase (T : Table) (β : ℝ) : Set PhasePoint :=
  {p | ∃ s v t, ArcFromImpact T β s v t ∧ p = freeFlow β (T.boundary s, v) t}

def sweptRegion (T : Table) (β : ℝ) : Set ℂ := Prod.fst '' collisionPhase T β

/-- Invariance on each free arc and across each transverse reflection. -/
def IsFirstIntegral (T : Table) (β : ℝ) (Φ : PhasePoint → ℝ) : Prop :=
  (∀ s v t, ArcFromImpact T β s v t → Φ (freeFlow β (T.boundary s, v) t) = Φ (T.boundary s, v)) ∧
  (∀ s v, RegularImpact T s v → Φ (T.boundary s, reflect T s v) = Φ (T.boundary s, v))

def polynomialValue (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ) (p : PhasePoint) : ℝ :=
  ∑ i ∈ Finset.range (N + 1), ∑ j ∈ Finset.range (N + 1 - i),
    a i j p.1 * p.2.re ^ i * p.2.im ^ j

end

end MagneticBilliards

section ModAlgebraSection

open scoped BigOperators
open Polynomial MvPolynomial

namespace MagneticBilliards.ModAlgebra

noncomputable section

/-! ### Helper lemmas on `MvPolynomial (Fin 2) ℂ` -/

private lemma degreeOf_pderiv_lt {f : MvPolynomial (Fin 2) ℂ} {i : Fin 2}
    (h : 1 ≤ f.degreeOf i) : (MvPolynomial.pderiv i f).degreeOf i < f.degreeOf i := by
  rw [MvPolynomial.degreeOf_lt_iff (Nat.succ_le_iff.mp h)]
  intro m hm
  rw [MvPolynomial.mem_support_iff, MvPolynomial.coeff_pderiv] at hm
  have hne : f.coeff (m + Finsupp.single i 1) ≠ 0 := by
    intro h0; exact hm (by simp [h0])
  have hle := MvPolynomial.le_degreeOf_of_mem_support i (MvPolynomial.mem_support_iff.mpr hne)
  simp only [Finsupp.add_apply, Finsupp.single_eq_same] at hle
  omega

private lemma pderiv_ne_zero_of_pos_degreeOf {f : MvPolynomial (Fin 2) ℂ} {i : Fin 2}
    (h : 1 ≤ f.degreeOf i) : MvPolynomial.pderiv i f ≠ 0 := by
  have hsup : ∃ m ∈ f.support, m i = f.degreeOf i := by
    have hne : f.support.Nonempty := by
      by_contra hempty
      rw [Finset.not_nonempty_iff_eq_empty] at hempty
      have hf0 : f = 0 := by
        ext m; by_contra hc
        have : m ∈ f.support := MvPolynomial.mem_support_iff.mpr hc
        simp [hempty] at this
      simp [hf0] at h
    obtain ⟨m, hm, hmax⟩ := Finset.exists_max_image f.support (fun m => m i) hne
    refine ⟨m, hm, le_antisymm (MvPolynomial.le_degreeOf_of_mem_support i hm) ?_⟩
    rw [MvPolynomial.degreeOf_eq_sup]
    exact Finset.sup_le fun m' hm' => hmax m' hm'
  obtain ⟨m, hm, hmi⟩ := hsup
  intro hzero
  let m' : Fin 2 →₀ ℕ := m - Finsupp.single i 1
  have hadd : m' + Finsupp.single i 1 = m := by
    ext j
    simp only [m', Finsupp.add_apply, Finsupp.tsub_apply, Finsupp.single_apply]
    by_cases hj : i = j
    · subst hj; simp only [↓reduceIte]; omega
    · simp [hj]
  have hc : (MvPolynomial.pderiv i f).coeff m' = 0 := by rw [hzero]; simp
  rw [MvPolynomial.coeff_pderiv, hadd] at hc
  have hcoeff_ne : f.coeff m ≠ 0 := MvPolynomial.mem_support_iff.mp hm
  have hnat_ne : ((m' i : ℂ) + 1) ≠ 0 := by norm_cast
  exact mul_ne_zero hcoeff_ne hnat_ne hc

private lemma degreeOf_mul_eq {f g : MvPolynomial (Fin 2) ℂ} (hf : f ≠ 0) (hg : g ≠ 0)
    (i : Fin 2) : (f * g).degreeOf i = f.degreeOf i + g.degreeOf i := by
  rw [MvPolynomial.degreeOf_eq_natDegree, MvPolynomial.degreeOf_eq_natDegree,
    MvPolynomial.degreeOf_eq_natDegree, map_mul, map_mul, Polynomial.natDegree_mul]
  · exact (map_ne_zero_iff _ (AlgEquiv.injective _)).mpr
      ((map_ne_zero_iff _ (MvPolynomial.rename_injective _ (Equiv.injective _))).mpr hf)
  · exact (map_ne_zero_iff _ (AlgEquiv.injective _)).mpr
      ((map_ne_zero_iff _ (MvPolynomial.rename_injective _ (Equiv.injective _))).mpr hg)

private lemma degreeOf_aeval_X_ne {f : Polynomial ℂ} {i j : Fin 2} (hij : i ≠ j) :
    (Polynomial.aeval (MvPolynomial.X j : MvPolynomial (Fin 2) ℂ) f).degreeOf i = 0 := by
  induction f using Polynomial.induction_on' with
  | add p q hp hq =>
    rw [map_add]
    exact Nat.eq_zero_of_le_zero ((MvPolynomial.degreeOf_add_le i _ _).trans (by simp [hp, hq]))
  | monomial n a =>
    rw [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq]
    refine Nat.eq_zero_of_le_zero ((MvPolynomial.degreeOf_C_mul_le _ i a).trans ?_)
    rw [MvPolynomial.degreeOf_X_pow_of_ne n hij]

private lemma aeval_X_ne_zero {f : Polynomial ℂ} (hf : f ≠ 0) (j : Fin 2) :
    (Polynomial.aeval (MvPolynomial.X j : MvPolynomial (Fin 2) ℂ) f) ≠ 0 := by
  intro h0
  have h1 := congrArg (MvPolynomial.aeval (fun k : Fin 2 => if k = j then Polynomial.X else (0 : Polynomial ℂ))) h0
  simp only [map_zero] at h1
  have hcomp : ∀ p : Polynomial ℂ,
      MvPolynomial.aeval (fun k : Fin 2 => if k = j then Polynomial.X else (0 : Polynomial ℂ))
        (Polynomial.aeval (MvPolynomial.X j : MvPolynomial (Fin 2) ℂ) p) = p := by
    intro p
    induction p using Polynomial.induction_on' with
    | add p q hp hq => simp [map_add, hp, hq]
    | monomial n a =>
      simp [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq, Polynomial.C_mul_X_pow_eq_monomial]
  rw [hcomp] at h1
  exact hf h1

private lemma aeval_C_comp_mv {R : Type*} [CommRing R] [Algebra ℂ R] (φ : MvPolynomial (Fin 2) ℂ →ₐ[ℂ] R)
    (j : Fin 2) (f : Polynomial ℂ) :
    φ (Polynomial.aeval (MvPolynomial.X j) f) = Polynomial.aeval (φ (MvPolynomial.X j)) f := by
  induction f using Polynomial.induction_on' with
  | add p q hp hq => simp [map_add, hp, hq]
  | monomial n a => simp [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq]

/-! ### Simple `ℂ`-derivations on a field `K` -/

private structure SimpleDeriv (K : Type*) [Field K] [Algebra ℂ K] where
  toFun : K → K
  map_add : ∀ x y, toFun (x + y) = toFun x + toFun y
  map_mul : ∀ x y, toFun (x * y) = x * toFun y + y * toFun x
  map_C : ∀ c : ℂ, toFun (algebraMap ℂ K c) = 0

namespace SimpleDeriv

variable {K : Type*} [Field K] [Algebra ℂ K]

lemma map_zero (D : SimpleDeriv K) : D.toFun 0 = 0 := by
  have := D.map_C 0; simpa using this

lemma map_one (D : SimpleDeriv K) : D.toFun 1 = 0 := by
  have := D.map_C 1; simpa using this

lemma map_neg (D : SimpleDeriv K) (x : K) : D.toFun (-x) = -D.toFun x := by
  have h := D.map_add x (-x)
  rw [add_neg_cancel, D.map_zero] at h
  exact eq_neg_of_add_eq_zero_right h.symm

lemma map_sub (D : SimpleDeriv K) (x y : K) : D.toFun (x - y) = D.toFun x - D.toFun y := by
  rw [sub_eq_add_neg, D.map_add, D.map_neg, sub_eq_add_neg]

lemma map_C_mul (D : SimpleDeriv K) (c : ℂ) (x : K) :
    D.toFun (algebraMap ℂ K c * x) = algebraMap ℂ K c * D.toFun x := by
  rw [D.map_mul, D.map_C, mul_zero, add_zero]

lemma map_pow (D : SimpleDeriv K) (x : K) : ∀ n : ℕ, D.toFun (x ^ n) = (n : K) * x ^ (n - 1) * D.toFun x
  | 0 => by simp [D.map_one]
  | 1 => by simp
  | n + 2 => by
    rw [pow_succ, D.map_mul, map_pow D x (n + 1)]
    push_cast
    ring

lemma map_inv (D : SimpleDeriv K) {x : K} (hx : x ≠ 0) : D.toFun x⁻¹ = -D.toFun x / x ^ 2 := by
  have h := D.map_mul x x⁻¹
  rw [mul_inv_cancel₀ hx, D.map_one] at h
  have h1 : x * D.toFun x⁻¹ = -(x⁻¹ * D.toFun x) := eq_neg_of_add_eq_zero_left h.symm
  field_simp [hx] at h1 ⊢
  linear_combination h1

lemma map_div (D : SimpleDeriv K) (x : K) {y : K} (hy : y ≠ 0) :
    D.toFun (x / y) = (D.toFun x * y - x * D.toFun y) / y ^ 2 := by
  rw [div_eq_mul_inv, D.map_mul, D.map_inv hy]
  field_simp [hy]
  ring

lemma map_zpow (D : SimpleDeriv K) {x : K} (hx : x ≠ 0) (n : ℤ) :
    D.toFun (x ^ n) = (n : K) * x ^ (n - 1) * D.toFun x := by
  cases n with
  | ofNat n =>
    cases n with
    | zero => simp [D.map_one]
    | succ m =>
      have h1 : (Int.ofNat (m + 1) : ℤ) - 1 = (m : ℤ) := by
        change ((m + 1 : ℕ) : ℤ) - 1 = (m : ℤ); omega
      rw [h1]
      simp only [Int.ofNat_eq_natCast, zpow_natCast, Int.cast_natCast]
      exact D.map_pow x (m + 1)
  | negSucc n =>
    rw [zpow_negSucc, D.map_inv (pow_ne_zero _ hx), D.map_pow x (n + 1)]
    have : (Int.negSucc n : ℤ) - 1 = -(n + 2 : ℕ) := by omega
    rw [this, zpow_neg, zpow_natCast]
    push_cast
    have hpow : x ^ (n + 2) = x ^ (n + 1) * x := pow_succ x (n + 1)
    field_simp [hx, pow_ne_zero]
    ring

lemma map_poly (D : SimpleDeriv K) (f : Polynomial ℂ) (x : K) :
    D.toFun (Polynomial.aeval x f) = Polynomial.aeval x f.derivative * D.toFun x := by
  induction f using Polynomial.induction_on' with
  | add p q hp hq =>
    simp only [_root_.map_add, D.map_add, hp, hq, add_mul]
  | monomial n a =>
    rw [Polynomial.aeval_monomial, Polynomial.derivative_monomial, Polynomial.aeval_monomial,
      D.map_C_mul, D.map_pow]
    cases n with
    | zero => simp
    | succ m =>
      simp only [Nat.add_sub_cancel, _root_.map_mul, _root_.map_natCast]
      ring

lemma map_mvPoly (D : SimpleDeriv K) (f : MvPolynomial (Fin 2) ℂ) (x y : K) :
    D.toFun (MvPolynomial.aeval ![x, y] f) =
      MvPolynomial.aeval ![x, y] (MvPolynomial.pderiv 0 f) * D.toFun x +
      MvPolynomial.aeval ![x, y] (MvPolynomial.pderiv 1 f) * D.toFun y := by
  induction f using MvPolynomial.induction_on with
  | C c => simp [D.map_C]
  | add p q hp hq =>
    simp only [_root_.map_add, D.map_add, hp, hq]
    ring
  | mul_X p i hp =>
    rw [_root_.map_mul, D.map_mul, hp, MvPolynomial.pderiv_mul, MvPolynomial.pderiv_mul]
    fin_cases i
    · simp only [Fin.zero_eta, MvPolynomial.pderiv_X_self,
        MvPolynomial.pderiv_X_of_ne (by decide : (0 : Fin 2) ≠ 1),
        mul_one, mul_zero, _root_.map_add, _root_.map_mul, _root_.map_zero,
        MvPolynomial.aeval_X, Matrix.cons_val_zero]
      ring
    · simp only [Fin.mk_one, MvPolynomial.pderiv_X_self,
        MvPolynomial.pderiv_X_of_ne (by decide : (1 : Fin 2) ≠ 0),
        mul_one, mul_zero, _root_.map_add, _root_.map_mul, _root_.map_zero,
        MvPolynomial.aeval_X, Matrix.cons_val_one, Matrix.cons_val_fin_one]
      ring

def smul (D : SimpleDeriv K) (c : K) : SimpleDeriv K where
  toFun x := c * D.toFun x
  map_add x y := by rw [D.map_add, mul_add]
  map_mul x y := by rw [D.map_mul]; ring
  map_C a := by rw [D.map_C, mul_zero]

end SimpleDeriv

/-! ### Stage 1: Exact valuation of a bounded uniformizer-normalized derivation -/

private lemma deriv_valuation_props {K : Type*} [Field K] [Algebra ℂ K]
    (v : Valuation K (WithZero (Multiplicative ℤ)))
    (π : K) (hπ_val : v π = WithZero.exp (-1 : ℤ))
    (hv_C : ∀ c : ℂ, c ≠ 0 → v (algebraMap ℂ K c) = 1)
    (h_res_field : ∀ x : K, v x ≤ 1 → ∃ x₀ : ℂ, v (x - algebraMap ℂ K x₀) < 1)
    (Dπ : SimpleDeriv K) (hDπ_π : Dπ.toFun π = 1)
    (hDπ_bdd : ∃ C : ℕ, ∀ x : K, v x ≤ 1 → v (Dπ.toFun x) ≤ WithZero.exp (C : ℤ)) :
    (∀ x : K, v x ≤ 1 → v (Dπ.toFun x) ≤ 1) ∧
    (∀ (x : K) (n : ℤ), n ≠ 0 → v x = WithZero.exp (-n) →
      v (Dπ.toFun x) = WithZero.exp (-(n - 1))) := by
  have hπ_ne : π ≠ 0 := by
    intro h0; rw [h0, map_zero] at hπ_val; exact WithZero.coe_ne_zero hπ_val.symm
  have hπ_lt : v π < 1 := by
    rw [hπ_val, ← WithZero.exp_zero, WithZero.exp_lt_exp]; omega
  have hv_C_le : ∀ c : ℂ, v (algebraMap ℂ K c) ≤ 1 := by
    intro c
    by_cases hc : c = 0
    · simp [hc]
    · exact le_of_eq (hv_C c hc)
  have h_expand : ∀ (n : ℕ) (x : K), v x ≤ 1 →
      ∃ (f : Polynomial ℂ) (y : K), v y ≤ 1 ∧ x = Polynomial.aeval π f + π ^ n * y := by
    intro n
    induction n with
    | zero => intro x hx; exact ⟨0, x, hx, by simp⟩
    | succ n ih =>
      intro x hx
      obtain ⟨f, y, hy, rfl⟩ := ih x hx
      obtain ⟨c, hc⟩ := h_res_field y hy
      let y' : K := (y - algebraMap ℂ K c) / π
      have hy' : v y' ≤ 1 := by
        rw [map_div₀, hπ_val, div_le_one₀ (WithZero.zero_lt_coe _)]
        by_cases hd0 : y - algebraMap ℂ K c = 0
        · simp [hd0]
        · have hv0 : v (y - algebraMap ℂ K c) ≠ 0 := (Valuation.ne_zero_iff v).mpr hd0
          rw [← WithZero.exp_log hv0] at hc ⊢
          rw [← WithZero.exp_zero, WithZero.exp_lt_exp] at hc
          rw [WithZero.exp_le_exp]; omega
      refine ⟨f + Polynomial.C c * Polynomial.X ^ n, y', hy', ?_⟩
      simp only [map_add, map_mul, Polynomial.aeval_C, map_pow, Polynomial.aeval_X, y']
      have hmul : π ^ (n + 1) * ((y - algebraMap ℂ K c) / π) = π ^ n * (y - algebraMap ℂ K c) := by
        rw [pow_succ]; field_simp [hπ_ne]
      rw [hmul]; ring
  have hDπ_le_one : ∀ x : K, v x ≤ 1 → v (Dπ.toFun x) ≤ 1 := by
    obtain ⟨C, hC⟩ := hDπ_bdd
    intro x hx
    obtain ⟨f, y, hy, rfl⟩ := h_expand (C + 1) x hx
    rw [Dπ.map_add, Dπ.map_poly, hDπ_π, mul_one, Dπ.map_mul, Dπ.map_pow, hDπ_π, mul_one]
    have hv_poly_le : ∀ g : Polynomial ℂ, v (Polynomial.aeval π g) ≤ 1 := by
      intro g
      rw [Polynomial.aeval_def, Polynomial.eval₂_eq_sum, Polynomial.sum_def]
      refine Valuation.map_sum_le v fun j _ => ?_
      rw [map_mul, map_pow]
      exact mul_le_one' (hv_C_le _) (pow_le_one' (le_of_lt hπ_lt) j)
    refine (v.map_add _ _).trans (max_le (hv_poly_le f.derivative) ?_)
    refine (v.map_add _ _).trans (max_le ?_ ?_)
    · rw [map_mul, map_pow, hπ_val, ← WithZero.exp_nsmul]
      calc WithZero.exp ((C + 1) • (-1 : ℤ)) * v (Dπ.toFun y)
          ≤ WithZero.exp (-(C + 1 : ℤ)) * WithZero.exp (C : ℤ) :=
            mul_le_mul' (le_of_eq (by simp)) (hC y hy)
        _ = WithZero.exp (-1 : ℤ) := by rw [← WithZero.exp_add]; congr 1; omega
        _ ≤ 1 := by rw [← WithZero.exp_zero, WithZero.exp_le_exp]; omega
    · rw [map_mul, map_mul, map_pow]
      have hnat : v ((C + 1 : ℕ) : K) ≤ 1 := by
        have : ((C + 1 : ℕ) : K) = algebraMap ℂ K (C + 1 : ℕ) := by simp
        rw [this]; exact hv_C_le _
      exact mul_le_one' hy (mul_le_one' hnat (pow_le_one' (le_of_lt hπ_lt) _))
  refine ⟨hDπ_le_one, fun x n hn hvn => ?_⟩
  let u : K := x / π ^ n
  have hvu : v u = 1 := by
    rw [map_div₀, map_zpow₀, hvn, hπ_val, ← WithZero.exp_zsmul]
    simp only [zsmul_eq_mul, mul_neg, mul_one]
    exact div_self WithZero.exp_ne_zero
  obtain ⟨c, hc⟩ := h_res_field u (le_of_eq hvu)
  have hc_ne : c ≠ 0 := by
    intro h0; rw [h0, map_zero, sub_zero, hvu] at hc; exact lt_irrefl 1 hc
  let y : K := u - algebraMap ℂ K c
  have hvy_lt : v y < 1 := hc
  have hx_eq : x = (algebraMap ℂ K c + y) * π ^ n := by
    have hp : π ^ n ≠ 0 := zpow_ne_zero n hπ_ne
    simp only [y, u]; field_simp [hp]; ring
  rw [hx_eq, Dπ.map_mul, Dπ.map_add, Dπ.map_C, zero_add, Dπ.map_zpow hπ_ne n, hDπ_π, mul_one]
  have hrearr : (algebraMap ℂ K c + y) * ((n : K) * π ^ (n - 1)) + π ^ n * Dπ.toFun y =
      (algebraMap ℂ K (c * n) * π ^ (n - 1)) +
      (y * ((n : K) * π ^ (n - 1)) + π ^ n * Dπ.toFun y) := by
    simp only [map_mul, map_intCast]; ring
  rw [hrearr]
  have hmain : v (algebraMap ℂ K (c * n) * π ^ (n - 1)) = WithZero.exp (-(n - 1)) := by
    have hcn : (c * (n : ℂ)) ≠ 0 := mul_ne_zero hc_ne (Int.cast_ne_zero.mpr hn)
    rw [map_mul, map_zpow₀, hv_C _ hcn, one_mul, hπ_val, ← WithZero.exp_zsmul]
    simp
  have hrem : v (y * ((n : K) * π ^ (n - 1)) + π ^ n * Dπ.toFun y) < WithZero.exp (-(n - 1)) := by
    refine (v.map_add _ _).trans_lt (max_lt ?_ ?_)
    · rw [map_mul, map_mul, map_zpow₀, hπ_val, ← WithZero.exp_zsmul]
      have hn_le : v (n : K) ≤ 1 := by
        have : (n : K) = algebraMap ℂ K (n : ℂ) := by simp
        rw [this]; exact hv_C_le _
      have hpos : (0 : WithZero (Multiplicative ℤ)) < WithZero.exp (-(n - 1)) := WithZero.zero_lt_coe _
      have h2 : v (n : K) * WithZero.exp ((n - 1) • (-1 : ℤ)) ≤ WithZero.exp (-(n - 1)) := by
        have : (n - 1) • (-1 : ℤ) = -(n - 1) := by simp
        rw [this]
        calc v (n : K) * WithZero.exp (-(n - 1)) ≤ 1 * WithZero.exp (-(n - 1)) :=
              mul_le_mul_of_nonneg_right hn_le (le_of_lt hpos)
          _ = WithZero.exp (-(n - 1)) := one_mul _
      calc v y * (v (n : K) * WithZero.exp ((n - 1) • (-1 : ℤ)))
          ≤ v y * WithZero.exp (-(n - 1)) := mul_le_mul_of_nonneg_left h2 (WithZero.zero_le _)
        _ < 1 * WithZero.exp (-(n - 1)) := mul_lt_mul_of_pos_right hvy_lt hpos
        _ = WithZero.exp (-(n - 1)) := one_mul _
    · rw [map_mul, map_zpow₀, hπ_val, ← WithZero.exp_zsmul]
      have hDy : v (Dπ.toFun y) ≤ 1 := hDπ_le_one y (le_of_lt hvy_lt)
      have : n • (-1 : ℤ) = -n := by simp
      rw [this]
      calc WithZero.exp (-n) * v (Dπ.toFun y)
          ≤ WithZero.exp (-n) * 1 := mul_le_mul_of_nonneg_left hDy (WithZero.zero_le _)
        _ = WithZero.exp (-n) := mul_one _
        _ < WithZero.exp (-(n - 1)) := by rw [WithZero.exp_lt_exp]; omega
  rw [Valuation.map_add_eq_of_lt_left v (by rw [hmain]; exact hrem), hmain]

/-! ### Stage 2: Abstract valuation contradiction from (Id1') and (Id2') -/

private lemma valuation_contradiction_abstract {K : Type*} [Field K] [Algebra ℂ K]
    (d : ℕ) (hd : 2 ≤ d)
    (Q Qbar S Sbar : Polynomial ℂ)
    (hQ_monic : Q.Monic) (hQ_deg : Q.natDegree = d)
    (hQbar_monic : Qbar.Monic) (hQbar_deg : Qbar.natDegree = d)
    (hS_deg : S = 0 ∨ S.natDegree < d)
    (hSbar_deg : Sbar = 0 ∨ Sbar.natDegree < d)
    (hQbar_not_pow : ∀ w₀ : ℂ, Qbar ≠ (Polynomial.X - Polynomial.C w₀) ^ d)
    (z w : K) (hz_ne : z ≠ 0) (hw_ne : w ≠ 0)
    (hw_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval w f ≠ 0)
    (v : Valuation K (WithZero (Multiplicative ℤ)))
    (hv_z_gt : 1 < v z)
    (hv_C : ∀ c : ℂ, c ≠ 0 → v (algebraMap ℂ K c) = 1)
    (h_res_field : ∀ x : K, v x ≤ 1 → ∃ x₀ : ℂ, v (x - algebraMap ℂ K x₀) < 1)
    (Dπ : SimpleDeriv K)
    (hDπ_val_ne : ∀ (x : K) (n : ℤ), n ≠ 0 → v x = WithZero.exp (-n) →
      v (Dπ.toFun x) = WithZero.exp (-(n - 1)))
    (hId1' : Polynomial.aeval w Qbar * (Dπ.toFun z) ^ d =
      (-1 : K) ^ d * Polynomial.aeval z Q * (Dπ.toFun w) ^ d)
    (hId2' : (d : K) * Dπ.toFun (z * w) +
      (Polynomial.aeval z S / Polynomial.aeval z Q) * Dπ.toFun z +
      (Polynomial.aeval w Sbar / Polynomial.aeval w Qbar) * Dπ.toFun w = 0) :
    False := by
  have hv_C_le : ∀ c : ℂ, v (algebraMap ℂ K c) ≤ 1 := by
    intro c
    by_cases hc : c = 0
    · simp [hc]
    · exact le_of_eq (hv_C c hc)
  have hvz0 : v z ≠ 0 := (Valuation.ne_zero_iff v).mpr hz_ne
  let p : ℤ := WithZero.log (v z)
  have hp_val : v z = WithZero.exp p := (WithZero.exp_log hvz0).symm
  have hp_pos : 1 ≤ p := by
    rw [hp_val, ← WithZero.exp_zero, WithZero.exp_lt_exp] at hv_z_gt
    omega
  have hDπ_z_val : v (Dπ.toFun z) = WithZero.exp (p + 1) := by
    have := hDπ_val_ne z (-p) (by omega) (by rw [neg_neg, hp_val])
    simpa [sub_eq_add_neg, add_comm] using this
  have hv_monic_pole : ∀ (f : Polynomial ℂ) (x : K) (r : ℤ),
      f.Monic → f.natDegree = d → 1 ≤ r → v x = WithZero.exp r →
      v (Polynomial.aeval x f) = WithZero.exp ((d : ℤ) * r) := by
    intro f x r hf_mon hf_deg hr hvx
    have hsplit : Polynomial.aeval x f = x ^ d +
        ∑ j ∈ Finset.range d, algebraMap ℂ K (f.coeff j) * x ^ j := by
      rw [Polynomial.aeval_eq_sum_range, hf_deg, Finset.sum_range_succ,
        ← hf_deg, Polynomial.coeff_natDegree, hf_mon.leadingCoeff, one_smul, add_comm]
      congr 1
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Algebra.smul_def]
    rw [hsplit]
    have hlead : v (x ^ d) = WithZero.exp ((d : ℤ) * r) := by
      rw [map_pow, hvx, ← WithZero.exp_nsmul]; simp
    have hlow : v (∑ j ∈ Finset.range d, algebraMap ℂ K (f.coeff j) * x ^ j) <
        WithZero.exp ((d : ℤ) * r) := by
      refine Valuation.map_sum_lt' v (WithZero.zero_lt_coe _) fun j hj => ?_
      have hjd : j < d := Finset.mem_range.mp hj
      rw [map_mul, map_pow, hvx, ← WithZero.exp_nsmul]
      calc v (algebraMap ℂ K (f.coeff j)) * WithZero.exp (j • r)
          ≤ 1 * WithZero.exp ((j : ℤ) * r) := mul_le_mul_of_nonneg_right (hv_C_le _) (WithZero.zero_le _)
        _ = WithZero.exp ((j : ℤ) * r) := one_mul _
        _ < WithZero.exp ((d : ℤ) * r) := by
          rw [WithZero.exp_lt_exp]
          have : (j : ℤ) < (d : ℤ) := Int.ofNat_lt.mpr hjd
          nlinarith
    rw [Valuation.map_add_eq_of_lt_left v (by rw [hlead]; exact hlow), hlead]
  have hv_lt_deg_pole : ∀ (f : Polynomial ℂ) (x : K) (r : ℤ),
      (f = 0 ∨ f.natDegree < d) → 1 ≤ r → v x = WithZero.exp r →
      v (Polynomial.aeval x f) ≤ WithZero.exp (((d : ℤ) - 1) * r) := by
    intro f x r hf hr hvx
    rcases hf with rfl | hf_deg
    · simp
    · rw [Polynomial.aeval_eq_sum_range]
      refine Valuation.map_sum_le v fun j hj => ?_
      have hjle : (j : ℤ) ≤ (d : ℤ) - 1 := by
        have := Finset.mem_range.mp hj; omega
      rw [Algebra.smul_def, map_mul, map_pow, hvx, ← WithZero.exp_nsmul]
      calc v (algebraMap ℂ K (f.coeff j)) * WithZero.exp (j • r)
          ≤ 1 * WithZero.exp ((j : ℤ) * r) := mul_le_mul_of_nonneg_right (hv_C_le _) (WithZero.zero_le _)
        _ = WithZero.exp ((j : ℤ) * r) := one_mul _
        _ ≤ WithZero.exp (((d : ℤ) - 1) * r) := by
          rw [WithZero.exp_le_exp]; nlinarith
  have hv_Qz : v (Polynomial.aeval z Q) = WithZero.exp ((d : ℤ) * p) :=
    hv_monic_pole Q z p hQ_monic hQ_deg hp_pos hp_val
  by_cases hvw : 1 < v w
  · -- CASE 1: Simultaneous pole (v w > 1) -> contradiction in hId2'
    have hvw0 : v w ≠ 0 := (Valuation.ne_zero_iff v).mpr hw_ne
    let q : ℤ := WithZero.log (v w)
    have hq_val : v w = WithZero.exp q := (WithZero.exp_log hvw0).symm
    have hq_pos : 1 ≤ q := by
      rw [hq_val, ← WithZero.exp_zero, WithZero.exp_lt_exp] at hvw
      omega
    have hDπ_w_val : v (Dπ.toFun w) = WithZero.exp (q + 1) := by
      have := hDπ_val_ne w (-q) (by omega) (by rw [neg_neg, hq_val])
      simpa [sub_eq_add_neg, add_comm] using this
    have hv_zw : v (z * w) = WithZero.exp (p + q) := by
      rw [map_mul, hp_val, hq_val, ← WithZero.exp_add]
    have hv_Dzw : v ((d : K) * Dπ.toFun (z * w)) = WithZero.exp (p + q + 1) := by
      have hd_ne : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
      have hd_eq : (d : K) = algebraMap ℂ K (d : ℂ) := by simp
      rw [map_mul, hd_eq, hv_C _ hd_ne, one_mul]
      have := hDπ_val_ne (z * w) (-(p + q)) (by omega) (by rw [neg_neg, hv_zw])
      convert this using 2; omega
    have hv_Qbarw : v (Polynomial.aeval w Qbar) = WithZero.exp ((d : ℤ) * q) :=
      hv_monic_pole Qbar w q hQbar_monic hQbar_deg hq_pos hq_val
    have hv_term2 : v ((Polynomial.aeval z S / Polynomial.aeval z Q) * Dπ.toFun z) ≤ WithZero.exp (1 : ℤ) := by
      rw [map_mul, map_div₀, hv_Qz, hDπ_z_val]
      have hS := hv_lt_deg_pole S z p hS_deg hp_pos hp_val
      calc v (Polynomial.aeval z S) / WithZero.exp ((d : ℤ) * p) * WithZero.exp (p + 1)
          = v (Polynomial.aeval z S) * (WithZero.exp (p + 1) / WithZero.exp ((d : ℤ) * p)) := by
            rw [div_mul_eq_mul_div, mul_div_assoc]
        _ ≤ WithZero.exp (((d : ℤ) - 1) * p) * (WithZero.exp (p + 1) / WithZero.exp ((d : ℤ) * p)) :=
            mul_le_mul_of_nonneg_right hS (WithZero.zero_le _)
        _ = WithZero.exp (((d : ℤ) - 1) * p) * WithZero.exp ((p + 1) - (d : ℤ) * p) := by
            rw [← WithZero.exp_sub]
        _ = WithZero.exp (1 : ℤ) := by
            rw [← WithZero.exp_add]; congr 1; ring
    have hv_term3 : v ((Polynomial.aeval w Sbar / Polynomial.aeval w Qbar) * Dπ.toFun w) ≤ WithZero.exp (1 : ℤ) := by
      rw [map_mul, map_div₀, hv_Qbarw, hDπ_w_val]
      have hSb := hv_lt_deg_pole Sbar w q hSbar_deg hq_pos hq_val
      calc v (Polynomial.aeval w Sbar) / WithZero.exp ((d : ℤ) * q) * WithZero.exp (q + 1)
          = v (Polynomial.aeval w Sbar) * (WithZero.exp (q + 1) / WithZero.exp ((d : ℤ) * q)) := by
            rw [div_mul_eq_mul_div, mul_div_assoc]
        _ ≤ WithZero.exp (((d : ℤ) - 1) * q) * (WithZero.exp (q + 1) / WithZero.exp ((d : ℤ) * q)) :=
            mul_le_mul_of_nonneg_right hSb (WithZero.zero_le _)
        _ = WithZero.exp (((d : ℤ) - 1) * q) * WithZero.exp ((q + 1) - (d : ℤ) * q) := by
            rw [← WithZero.exp_sub]
        _ = WithZero.exp (1 : ℤ) := by
            rw [← WithZero.exp_add]; congr 1; ring
    have hlt_rest : v ((Polynomial.aeval z S / Polynomial.aeval z Q) * Dπ.toFun z +
        (Polynomial.aeval w Sbar / Polynomial.aeval w Qbar) * Dπ.toFun w) <
        v ((d : K) * Dπ.toFun (z * w)) := by
      rw [hv_Dzw]
      refine (v.map_add _ _).trans_lt (max_lt ?_ ?_)
      · exact hv_term2.trans_lt (by rw [WithZero.exp_lt_exp]; omega)
      · exact hv_term3.trans_lt (by rw [WithZero.exp_lt_exp]; omega)
    have hval_sum := Valuation.map_add_eq_of_lt_left v hlt_rest
    rw [← add_assoc, hId2', map_zero, hv_Dzw] at hval_sum
    exact WithZero.coe_ne_zero hval_sum.symm
  · -- CASE 2: Finite limit w₀ (v w ≤ 1) -> root collapse in hId1'
    push_neg at hvw
    obtain ⟨w₀, hw₀⟩ := h_res_field w hvw
    have hdiff_ne : w - algebraMap ℂ K w₀ ≠ 0 := by
      have := hw_trans (Polynomial.X - Polynomial.C w₀) (Polynomial.X_sub_C_ne_zero w₀)
      simpa using this
    have hvdiff0 : v (w - algebraMap ℂ K w₀) ≠ 0 := (Valuation.ne_zero_iff v).mpr hdiff_ne
    let k : ℤ := -WithZero.log (v (w - algebraMap ℂ K w₀))
    have hk_val : v (w - algebraMap ℂ K w₀) = WithZero.exp (-k) := by
      simp [k, WithZero.exp_log hvdiff0]
    have hk_pos : 1 ≤ k := by
      rw [hk_val, ← WithZero.exp_zero, WithZero.exp_lt_exp] at hw₀
      omega
    have hDπ_w_val : v (Dπ.toFun w) = WithZero.exp (-(k - 1)) := by
      have hsub : Dπ.toFun w = Dπ.toFun (w - algebraMap ℂ K w₀) := by
        rw [Dπ.map_sub, Dπ.map_C, sub_zero]
      rw [hsub]
      exact hDπ_val_ne (w - algebraMap ℂ K w₀) k (by omega) hk_val
    let m : ℕ := Qbar.rootMultiplicity w₀
    obtain ⟨Q₁, hQbar_fac, hQ₁_ndvd⟩ := Polynomial.exists_eq_pow_rootMultiplicity_mul_and_not_dvd
      Qbar hQbar_monic.ne_zero w₀
    change Qbar = (Polynomial.X - Polynomial.C w₀) ^ m * Q₁ at hQbar_fac
    have hQ₁_eval_ne : Q₁.eval w₀ ≠ 0 := by
      intro h0
      exact hQ₁_ndvd (Polynomial.dvd_iff_isRoot.mpr h0)
    have hv_Q₁ : v (Polynomial.aeval w Q₁) = 1 := by
      have hdvd : Polynomial.X - Polynomial.C w₀ ∣ Q₁ - Polynomial.C (Q₁.eval w₀) :=
        Polynomial.dvd_iff_isRoot.mpr (by simp)
      rcases hdvd with ⟨Q₂, hQ₂⟩
      have hdiff_eq : Polynomial.aeval w Q₁ - algebraMap ℂ K (Q₁.eval w₀) =
          (w - algebraMap ℂ K w₀) * Polynomial.aeval w Q₂ := by
        have := congrArg (Polynomial.aeval w) hQ₂
        simpa [map_sub, map_mul] using this
      have hv_Q₂ : v (Polynomial.aeval w Q₂) ≤ 1 := by
        rw [Polynomial.aeval_def, Polynomial.eval₂_eq_sum, Polynomial.sum_def]
        refine Valuation.map_sum_le v fun j _ => ?_
        rw [map_mul, map_pow]
        exact mul_le_one' (hv_C_le _) (pow_le_one' hvw j)
      have hlt_diff : v (Polynomial.aeval w Q₁ - algebraMap ℂ K (Q₁.eval w₀)) < 1 := by
        rw [hdiff_eq, map_mul]
        calc v (w - algebraMap ℂ K w₀) * v (Polynomial.aeval w Q₂)
            ≤ v (w - algebraMap ℂ K w₀) * 1 := mul_le_mul_of_nonneg_left hv_Q₂ (WithZero.zero_le _)
          _ = v (w - algebraMap ℂ K w₀) := mul_one _
          _ < 1 := hw₀
      have hsplit : Polynomial.aeval w Q₁ =
          algebraMap ℂ K (Q₁.eval w₀) + (Polynomial.aeval w Q₁ - algebraMap ℂ K (Q₁.eval w₀)) := by ring
      rw [hsplit, Valuation.map_add_eq_of_lt_left v (by rw [hv_C _ hQ₁_eval_ne]; exact hlt_diff),
        hv_C _ hQ₁_eval_ne]
    have hv_Qbarw : v (Polynomial.aeval w Qbar) = WithZero.exp (-(m : ℤ) * k) := by
      rw [hQbar_fac, map_mul, map_pow, map_sub, Polynomial.aeval_X, Polynomial.aeval_C,
        map_mul, map_pow, hv_Q₁, mul_one, hk_val, ← WithZero.exp_nsmul]
      congr 1; simp only [nsmul_eq_mul, mul_neg, neg_mul]
    have hv_id1 := congrArg v hId1'
    rw [map_mul, map_pow, hv_Qbarw, hDπ_z_val, ← WithZero.exp_nsmul, ← WithZero.exp_add] at hv_id1
    rw [map_mul, map_mul, map_pow, map_pow, hv_Qz, hDπ_w_val] at hv_id1
    have hv_neg1 : v (-1 : K) = 1 := by
      have : (-1 : K) = algebraMap ℂ K (-1 : ℂ) := by simp
      rw [this]; exact hv_C (-1) (by norm_num)
    rw [hv_neg1, one_pow, one_mul, ← WithZero.exp_nsmul, ← WithZero.exp_add] at hv_id1
    rw [WithZero.exp_inj] at hv_id1
    have hm_eq_d : m = d := by
      simp only [nsmul_eq_mul] at hv_id1
      have hmk : ((m : ℤ) - (d : ℤ)) * k = 0 := by linarith
      rcases mul_eq_zero.mp hmk with hmd | hk0
      · omega
      · omega
    have hQ₁_deg : Q₁.natDegree = 0 := by
      have hQ₁_ne : Q₁ ≠ 0 := by
        intro h0; rw [h0, mul_zero] at hQbar_fac; exact hQbar_monic.ne_zero hQbar_fac
      have hdeg := congrArg Polynomial.natDegree hQbar_fac
      rw [hQbar_deg, Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero w₀)) hQ₁_ne,
        (Polynomial.monic_X_sub_C w₀).natDegree_pow m, Polynomial.natDegree_X_sub_C, mul_one, hm_eq_d] at hdeg
      omega
    have hQ₁_eq_one : Q₁ = 1 := by
      have hQ₁c : Q₁ = Polynomial.C (Q₁.coeff 0) := Polynomial.eq_C_of_natDegree_eq_zero hQ₁_deg
      have hlc := congrArg Polynomial.leadingCoeff hQbar_fac
      rw [hQbar_monic.leadingCoeff, Polynomial.leadingCoeff_mul,
        ((Polynomial.monic_X_sub_C w₀).pow m).leadingCoeff, one_mul,
        hQ₁c, Polynomial.leadingCoeff_C] at hlc
      rw [hQ₁c, ← hlc, map_one]
    rw [hQ₁_eq_one, mul_one, hm_eq_d] at hQbar_fac
    exact hQbar_not_pow w₀ hQbar_fac

/-! ### Stage 3: Constructing the pole valuation on a 1-dimensional function field `K = ℂ(z, w)` -/

private lemma exists_pole_valuation {K : Type*} [Field K] [Algebra ℂ K]
    (z w : K) (hz_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval z f ≠ 0)
    (P : MvPolynomial (Fin 2) ℂ) (hP_ne : P ≠ 0)
    (hP_eval : MvPolynomial.aeval ![z, w] P = 0)
    (hGen : ∀ x : K, x ∈ IntermediateField.adjoin ℂ ({z, w} : Set K)) :
    ∃ (v : Valuation K (WithZero (Multiplicative ℤ))) (π : K),
      v π = WithZero.exp (-1 : ℤ) ∧
      1 < v z ∧
      (∀ c : ℂ, c ≠ 0 → v (algebraMap ℂ K c) = 1) ∧
      (∀ x : K, v x ≤ 1 → ∃ x₀ : ℂ, v (x - algebraMap ℂ K x₀) < 1) ∧
      (∀ D : SimpleDeriv K, ∃ C : ℕ, ∀ x : K, v x ≤ 1 → v (D.toFun x) ≤ WithZero.exp (C : ℤ)) ∧
      (∃ g : MvPolynomial (Fin 2) ℂ, g ≠ 0 ∧ MvPolynomial.aeval ![z, π] g = 0) := by
  classical
  have hz_ne : z ≠ 0 := by simpa using hz_trans Polynomial.X Polynomial.X_ne_zero
  let ιR : Polynomial ℂ →+* K := (Polynomial.aeval z⁻¹).toRingHom
  have hιR_inj : Function.Injective ιR := by
    rw [injective_iff_map_eq_zero]
    intro f hf
    by_contra hfne
    let n := f.natDegree
    let g : Polynomial ℂ := ∑ k ∈ Finset.range (n + 1), Polynomial.C (f.coeff k) * Polynomial.X ^ (n - k)
    have hg_ne : g ≠ 0 := by
      intro hg0
      have hc0 := congrArg (fun p => p.coeff 0) hg0
      simp only [g, Polynomial.finset_sum_coeff, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow,
        Polynomial.coeff_zero] at hc0
      rw [Finset.sum_eq_single n] at hc0
      · simp only [Nat.sub_self, ↓reduceIte, mul_one] at hc0
        rw [show f.coeff n = f.leadingCoeff from rfl] at hc0
        exact Polynomial.leadingCoeff_ne_zero.mpr hfne hc0
      · intro k hk hkn
        have hlt : k < n := Nat.lt_of_le_of_ne (Nat.lt_succ_iff.mp (Finset.mem_range.mp hk)) hkn
        have hne0 : (0 : ℕ) ≠ n - k := by omega
        simp [hne0]
      · intro hn; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self n)) hn
    have hg_zero : Polynomial.aeval z g = 0 := by
      have hfz : Polynomial.aeval z⁻¹ f = 0 := hf
      have hmul : z ^ n * Polynomial.aeval z⁻¹ f = 0 := by rw [hfz, mul_zero]
      rw [Polynomial.aeval_eq_sum_range, Finset.mul_sum] at hmul
      rw [← hmul]
      simp only [g, map_sum, map_mul, Polynomial.aeval_C, map_pow, Polynomial.aeval_X]
      refine Finset.sum_congr rfl fun k hk => ?_
      have hkn : k ≤ n := Nat.lt_succ_iff.mp (Finset.mem_range.mp hk)
      rw [Algebra.smul_def, inv_pow]
      have hpow : z ^ n * (z ^ k)⁻¹ = z ^ (n - k) := by
        rw [← div_eq_mul_inv, div_eq_iff (pow_ne_zero k hz_ne), ← pow_add, Nat.sub_add_cancel hkn]
      calc algebraMap ℂ K (f.coeff k) * z ^ (n - k)
          = algebraMap ℂ K (f.coeff k) * (z ^ n * (z ^ k)⁻¹) := by rw [hpow]
        _ = z ^ n * (algebraMap ℂ K (f.coeff k) * (z ^ k)⁻¹) := by ring
    exact hz_trans g hg_ne hg_zero
  letI : Algebra (Polynomial ℂ) K := ιR.toAlgebra
  have hAlg_R : ∀ f : Polynomial ℂ, algebraMap (Polynomial ℂ) K f = Polynomial.aeval z⁻¹ f := fun _ => rfl
  haveI hTower_CR : IsScalarTower ℂ (Polynomial ℂ) K := by
    refine IsScalarTower.of_algebraMap_eq fun c => ?_
    simp [hAlg_R]
  let F := FractionRing (Polynomial ℂ)
  let ιF : F →+* K := IsLocalization.lift (M := nonZeroDivisors (Polynomial ℂ)) (g := ιR) (by
    rintro ⟨f, hf⟩
    exact isUnit_iff_ne_zero.mpr (by
      intro h0
      exact nonZeroDivisors.ne_zero hf (hιR_inj (by simpa using h0))))
  letI : Algebra F K := ιF.toAlgebra
  haveI hTower_RF : IsScalarTower (Polynomial ℂ) F K := by
    refine IsScalarTower.of_algebraMap_eq fun f => ?_
    change algebraMap (Polynomial ℂ) K f = ιF (algebraMap (Polynomial ℂ) F f)
    exact (IsLocalization.lift_eq _ f).symm
  haveI hTower_CF : IsScalarTower ℂ F K := by
    refine IsScalarTower.of_algebraMap_eq fun c => ?_
    rw [IsScalarTower.algebraMap_apply ℂ (Polynomial ℂ) K,
      IsScalarTower.algebraMap_apply ℂ (Polynomial ℂ) F,
      ← IsScalarTower.algebraMap_apply (Polynomial ℂ) F K]
  have hz_mem_F : ∃ zF : F, algebraMap F K zF = z := by
    refine ⟨(algebraMap (Polynomial ℂ) F Polynomial.X)⁻¹, ?_⟩
    rw [map_inv₀, ← IsScalarTower.algebraMap_apply (Polynomial ℂ) F K, hAlg_R]
    simp
  obtain ⟨zF, hzF⟩ := hz_mem_F
  have hw_int_F : IsIntegral F w := by
    let P_W : Polynomial F := MvPolynomial.aeval ![Polynomial.C zF, Polynomial.X] P
    have hPW_eval : Polynomial.aeval w P_W = 0 := by
      have hcomp : ∀ f : MvPolynomial (Fin 2) ℂ,
          Polynomial.aeval w (MvPolynomial.aeval ![Polynomial.C zF, Polynomial.X] f) =
            MvPolynomial.aeval ![z, w] f := by
        intro f
        induction f using MvPolynomial.induction_on with
        | C c => simp [← IsScalarTower.algebraMap_apply ℂ F K]
        | add p q hp hq => simp [map_add, hp, hq]
        | mul_X p i hp =>
          simp only [map_mul, hp]
          fin_cases i
          · simp [hzF]
          · simp
      rw [hcomp, hP_eval]
    have hPW_poly_ne : P_W ≠ 0 := by
      intro h0
      have hcoeff : ∀ k : ℕ, P_W.coeff k = 0 := fun k => by rw [h0]; simp
      have hsum : P_W = ∑ m ∈ P.support,
          Polynomial.C (algebraMap ℂ F (P.coeff m) * zF ^ (m 0)) * Polynomial.X ^ (m 1) := by
        change MvPolynomial.aeval ![Polynomial.C zF, Polynomial.X] P = _
        conv_lhs => rw [P.as_sum]
        rw [map_sum]
        refine Finset.sum_congr rfl fun m _ => ?_
        rw [MvPolynomial.aeval_monomial, Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
        simp only [Fin.prod_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one,
          Matrix.cons_val_fin_one, ← Polynomial.C_pow]
        change Polynomial.C (algebraMap ℂ F (P.coeff m)) * (Polynomial.C (zF ^ m 0) * Polynomial.X ^ m 1) = _
        rw [← mul_assoc, ← Polynomial.C_mul]
      let k := P.degreeOf 1
      have hsup1 : ∃ m₀ ∈ P.support, m₀ 1 = k := by
        have hne : P.support.Nonempty := by
          by_contra hempty
          rw [Finset.not_nonempty_iff_eq_empty] at hempty
          have : P = 0 := by
            ext m; by_contra hc
            have : m ∈ P.support := MvPolynomial.mem_support_iff.mpr hc
            simp [hempty] at this
          exact hP_ne this
        obtain ⟨m₀, hm₀, hmax⟩ := Finset.exists_max_image P.support (fun m => m 1) hne
        refine ⟨m₀, hm₀, le_antisymm (MvPolynomial.le_degreeOf_of_mem_support 1 hm₀) ?_⟩
        change P.degreeOf 1 ≤ m₀ 1
        rw [MvPolynomial.degreeOf_eq_sup]
        exact Finset.sup_le fun m' hm' => hmax m' hm'
      obtain ⟨m₀, hm₀, hm₀1⟩ := hsup1
      let q : Polynomial ℂ :=
        ∑ m ∈ P.support.filter (fun m => m 1 = k),
          Polynomial.C (P.coeff m) * Polynomial.X ^ (m 0)
      have hq_ne : q ≠ 0 := by
        intro hq0
        have hc := congrArg (fun p => p.coeff (m₀ 0)) hq0
        simp only [q, Polynomial.finset_sum_coeff, Polynomial.coeff_C_mul_X_pow,
          Polynomial.coeff_zero] at hc
        rw [Finset.sum_eq_single m₀] at hc
        · simp [MvPolynomial.mem_support_iff.mp hm₀] at hc
        · intro m hm hmm₀
          rw [Finset.mem_filter] at hm
          have hne0 : m₀ 0 ≠ m 0 := by
            intro heq
            apply hmm₀
            ext j; fin_cases j
            · exact heq.symm
            · exact hm.2.trans hm₀1.symm
          simp [hne0]
        · intro hnot
          exact absurd (Finset.mem_filter.mpr ⟨hm₀, hm₀1⟩) hnot
      have hq_eval : algebraMap F K (P_W.coeff k) = Polynomial.aeval z q := by
        rw [hsum, Polynomial.finsetSum_coeff, map_sum]
        conv_rhs => simp only [q, map_sum, map_mul, Polynomial.aeval_C, map_pow, Polynomial.aeval_X]
        rw [Finset.sum_filter]
        refine Finset.sum_congr rfl fun m _ => ?_
        rw [Polynomial.coeff_C_mul_X_pow]
        by_cases hmk : m 1 = k
        · rw [if_pos hmk.symm, if_pos hmk, map_mul, map_pow, ← IsScalarTower.algebraMap_apply ℂ F K, hzF]
        · rw [if_neg (Ne.symm hmk), if_neg hmk, map_zero]
      have hne_coeff : algebraMap F K (P_W.coeff k) ≠ 0 := by
        rw [hq_eval]; exact hz_trans q hq_ne
      rw [hcoeff k, map_zero] at hne_coeff
      exact hne_coeff rfl
    exact isAlgebraic_iff_isIntegral.mp ⟨P_W, hPW_poly_ne, hPW_eval⟩
  have hK_eq_adjoin : (⊤ : IntermediateField F K) = IntermediateField.adjoin F ({w} : Set K) := by
    apply le_antisymm _ le_top
    intro x _
    have hx := hGen x
    have hle : IntermediateField.adjoin ℂ ({z, w} : Set K) ≤
        (IntermediateField.adjoin F ({w} : Set K)).restrictScalars ℂ := by
      rw [IntermediateField.adjoin_le_iff]
      intro y hy
      rcases hy with hy | hy
      · rw [hy]
        change z ∈ IntermediateField.adjoin F ({w} : Set K)
        rw [← hzF]; exact IntermediateField.algebraMap_mem _ zF
      · rw [hy]
        exact IntermediateField.subset_adjoin F {w} (Set.mem_singleton w)
    exact hle hx
  haveI hFD : FiniteDimensional F K := by
    haveI : FiniteDimensional F (IntermediateField.adjoin F ({w} : Set K)) :=
      IntermediateField.adjoin.finiteDimensional hw_int_F
    exact Module.Finite.equiv (IntermediateField.topEquiv.symm.trans
      (IntermediateField.equivOfEq hK_eq_adjoin)).symm.toLinearEquiv
  haveI hCharZero_F : CharZero F :=
    charZero_of_injective_algebraMap (IsFractionRing.injective (Polynomial ℂ) F)
  haveI hInt_FK : Algebra.IsIntegral F K := Algebra.IsIntegral.of_finite F K
  haveI hSep : Algebra.IsSeparable F K := inferInstance
  let O := integralClosure (Polynomial ℂ) K
  haveI hO_frac : IsFractionRing O K :=
    IsIntegralClosure.isFractionRing_of_finite_extension (Polynomial ℂ) F K O
  haveI hO_dedekind : IsDedekindDomain O :=
    integralClosure.isDedekindDomain (Polynomial ℂ) F K
  haveI hO_finite : Module.Finite (Polynomial ℂ) O :=
    IsIntegralClosure.finite (Polynomial ℂ) F K O
  haveI hO_int : Algebra.IsIntegral (Polynomial ℂ) O :=
    IsIntegralClosure.isIntegral_algebra (Polynomial ℂ) K
  have hX_max : (Ideal.span ({Polynomial.X} : Set (Polynomial ℂ))).IsMaximal :=
    PrincipalIdealRing.isMaximal_of_irreducible Polynomial.irreducible_X
  obtain ⟨𝔭_id, h𝔭_max, h𝔭_over⟩ :=
    Ideal.exists_ideal_over_maximal_of_isIntegral (S := O)
      (Ideal.span ({Polynomial.X} : Set (Polynomial ℂ))) (by
        intro a ha
        rw [RingHom.mem_ker] at ha
        have h0 := congrArg (algebraMap O K) ha
        simp only [← IsScalarTower.algebraMap_apply, map_zero] at h0
        have ha0 : a = 0 := hιR_inj (by rw [map_zero]; exact h0)
        rw [ha0]
        exact Submodule.zero_mem _)
  have h𝔭_ne_bot : 𝔭_id ≠ ⊥ := by
    intro hbot
    have hXmem : Polynomial.X ∈ 𝔭_id.under (Polynomial ℂ) := by
      rw [h𝔭_over]; exact Ideal.subset_span rfl
    rw [hbot, Ideal.under_def, Ideal.mem_comap, Ideal.mem_bot] at hXmem
    have h0 := congrArg (algebraMap O K) hXmem
    simp only [← IsScalarTower.algebraMap_apply, map_zero, hAlg_R, Polynomial.aeval_X] at h0
    exact inv_ne_zero hz_ne h0
  let 𝔭 : IsDedekindDomain.HeightOneSpectrum O := ⟨𝔭_id, h𝔭_max.isPrime, h𝔭_ne_bot⟩
  let v : Valuation K (WithZero (Multiplicative ℤ)) := 𝔭.valuation K
  obtain ⟨π, hπ_val⟩ := 𝔭.valuation_exists_uniformizer K
  have hv_zinv_lt : v z⁻¹ < 1 := by
    have hXmem : algebraMap (Polynomial ℂ) O Polynomial.X ∈ 𝔭.asIdeal := by
      have : Polynomial.X ∈ 𝔭.asIdeal.under (Polynomial ℂ) := by
        change Polynomial.X ∈ 𝔭_id.under (Polynomial ℂ)
        rw [h𝔭_over]; exact Ideal.subset_span rfl
      exact this
    have hv_lt := (𝔭.valuation_lt_one_iff_mem (K := K) (algebraMap (Polynomial ℂ) O Polynomial.X)).mpr hXmem
    simpa [v, ← IsScalarTower.algebraMap_apply, hAlg_R] using hv_lt
  have hv_z_gt : 1 < v z := by
    have hvz0 : v z ≠ 0 := (Valuation.ne_zero_iff v).mpr hz_ne
    rw [map_inv₀, ← WithZero.exp_log hvz0, ← WithZero.exp_neg, ← WithZero.exp_zero, WithZero.exp_lt_exp] at hv_zinv_lt
    rw [← WithZero.exp_log hvz0, ← WithZero.exp_zero, WithZero.exp_lt_exp]
    omega
  have hv_C : ∀ c : ℂ, c ≠ 0 → v (algebraMap ℂ K c) = 1 := by
    intro c hc
    have hle : v (algebraMap ℂ K c) ≤ 1 := by
      rw [IsScalarTower.algebraMap_apply ℂ O K]; exact 𝔭.valuation_le_one _
    have hle_inv : v (algebraMap ℂ K c⁻¹) ≤ 1 := by
      rw [IsScalarTower.algebraMap_apply ℂ O K]; exact 𝔭.valuation_le_one _
    rw [map_inv₀, map_inv₀] at hle_inv
    have hne : v (algebraMap ℂ K c) ≠ 0 := (Valuation.ne_zero_iff v).mpr (by simpa using hc)
    rw [← WithZero.exp_log hne, ← WithZero.exp_zero, WithZero.exp_le_exp] at hle
    rw [← WithZero.exp_log hne, ← WithZero.exp_neg, ← WithZero.exp_zero, WithZero.exp_le_exp] at hle_inv
    rw [← WithZero.exp_log hne, ← WithZero.exp_zero, WithZero.exp_inj]
    omega
  refine ⟨v, π, hπ_val, hv_z_gt, hv_C, ?_, ?_, ?_⟩
  · -- Residue field is ℂ
    intro x hx
    have hxmem : x ∈ IsDedekindDomain.HeightOneSpectrum.valuationSubringAtPrime K 𝔭 := by
      rw [IsDedekindDomain.HeightOneSpectrum.valuationSubringAtPrime_eq_valuationSubring]
      exact hx
    rcases hxmem with ⟨s, t, ht, rfl⟩
    haveI : 𝔭.asIdeal.IsMaximal := h𝔭_max
    let L := O ⧸ 𝔭.asIdeal
    letI : Field L := Ideal.Quotient.field 𝔭.asIdeal
    have h_alg_L : ∀ y : L, IsIntegral ℂ y := by
      intro y
      obtain ⟨o, rfl⟩ := Ideal.Quotient.mk_surjective y
      have ho_int : IsIntegral (Polynomial ℂ) o := Algebra.IsIntegral.isIntegral o
      rcases ho_int with ⟨f, hf_monic, hf_eval⟩
      let ev0 : Polynomial ℂ →+* ℂ := Polynomial.evalRingHom 0
      refine ⟨f.map ev0, hf_monic.map ev0, ?_⟩
      have hcomm : ∀ p : Polynomial ℂ,
          algebraMap ℂ L (ev0 p) = Ideal.Quotient.mk 𝔭.asIdeal (algebraMap (Polynomial ℂ) O p) := by
        intro p
        have hsub : p - Polynomial.C (ev0 p) ∈ Ideal.span ({Polynomial.X} : Set (Polynomial ℂ)) := by
          rw [Ideal.mem_span_singleton]
          exact Polynomial.X_dvd_iff.mpr (by simp [ev0, Polynomial.coeff_zero_eq_eval_zero])
        have hmem : algebraMap (Polynomial ℂ) O (p - Polynomial.C (ev0 p)) ∈ 𝔭.asIdeal := by
          have : p - Polynomial.C (ev0 p) ∈ 𝔭.asIdeal.under (Polynomial ℂ) := by
            change p - Polynomial.C (ev0 p) ∈ 𝔭_id.under (Polynomial ℂ)
            rw [h𝔭_over]; exact hsub
          exact this
        rw [map_sub] at hmem
        have heq := (Ideal.Quotient.eq).mpr hmem
        have hc : Ideal.Quotient.mk 𝔭.asIdeal (algebraMap (Polynomial ℂ) O (Polynomial.C (ev0 p))) =
            algebraMap ℂ L (ev0 p) := by
          rw [← Polynomial.algebraMap_eq, ← IsScalarTower.algebraMap_apply ℂ (Polynomial ℂ) O]
          rfl
        rw [hc] at heq
        exact heq.symm
      rw [Polynomial.eval₂_map]
      have hring : (algebraMap ℂ L).comp ev0 =
          (Ideal.Quotient.mk 𝔭.asIdeal).comp (algebraMap (Polynomial ℂ) O) :=
        RingHom.ext hcomm
      rw [hring]
      have hhom := Polynomial.hom_eval₂ f (algebraMap (Polynomial ℂ) O) (Ideal.Quotient.mk 𝔭.asIdeal) o
      rw [← hhom, hf_eval, map_zero]
    have h_surj : Function.Surjective (algebraMap ℂ L) := by
      intro y
      have hint := h_alg_L y
      have hdeg_pos : 0 < (minpoly ℂ y).natDegree := minpoly.natDegree_pos hint
      obtain ⟨c, hc⟩ := IsAlgClosed.exists_root (minpoly ℂ y)
        (Polynomial.natDegree_pos_iff_degree_pos.mp hdeg_pos).ne'
      have hdvd : Polynomial.X - Polynomial.C c ∣ minpoly ℂ y := Polynomial.dvd_iff_isRoot.mpr hc
      rcases hdvd with ⟨q, hq⟩
      have hq_unit : IsUnit q := by
        have hirr := minpoly.irreducible hint
        rcases hirr.isUnit_or_isUnit hq with hX | hqU
        · exact absurd hX (Polynomial.irreducible_X_sub_C c).not_isUnit
        · exact hqU
      have hq_deg0 : q.natDegree = 0 := Polynomial.natDegree_eq_zero_of_isUnit hq_unit
      have hq_eq1 : q = 1 := by
        rw [Polynomial.eq_C_of_natDegree_eq_zero hq_deg0]
        have hlc := congrArg Polynomial.leadingCoeff hq
        rw [(minpoly.monic hint).leadingCoeff, Polynomial.leadingCoeff_mul,
          (Polynomial.monic_X_sub_C c).leadingCoeff, one_mul,
          Polynomial.eq_C_of_natDegree_eq_zero hq_deg0, Polynomial.leadingCoeff_C] at hlc
        rw [← hlc, map_one]
      have hmin_eq : minpoly ℂ y = Polynomial.X - Polynomial.C c := by rw [hq, hq_eq1, mul_one]
      have hyc : y - algebraMap ℂ L c = 0 := by
        have h0 := minpoly.aeval ℂ y
        rw [hmin_eq, map_sub, Polynomial.aeval_X, Polynomial.aeval_C] at h0
        exact h0
      exact ⟨c, (sub_eq_zero.mp hyc).symm⟩
    let mkL : O →+* L := Ideal.Quotient.mk 𝔭.asIdeal
    have ht0 : mkL t ≠ 0 := by
      change Ideal.Quotient.mk 𝔭.asIdeal t ≠ 0
      rw [ne_eq, Ideal.Quotient.eq_zero_iff_mem]
      exact ht
    obtain ⟨x₀, hx₀⟩ := h_surj (mkL s / mkL t)
    refine ⟨x₀, ?_⟩
    have hdiff_mem : s - algebraMap ℂ O x₀ * t ∈ 𝔭.asIdeal := by
      rw [← Ideal.Quotient.eq_zero_iff_mem]
      change mkL (s - algebraMap ℂ O x₀ * t) = 0
      rw [map_sub, map_mul]
      have hmkx : mkL (algebraMap ℂ O x₀) = algebraMap ℂ L x₀ := rfl
      rw [hmkx, hx₀, div_mul_cancel₀ _ ht0, sub_self]
    have hvt : v (algebraMap O K t) = 1 := (𝔭.valuation_eq_one_iff_notMem (K := K)).mpr ht
    have hvs : v (algebraMap O K (s - algebraMap ℂ O x₀ * t)) < 1 :=
      (𝔭.valuation_lt_one_iff_mem (K := K) _).mpr hdiff_mem
    have h_eq : (algebraMap O K s : K) / (algebraMap O K t) - algebraMap ℂ K x₀ =
        algebraMap O K (s - algebraMap ℂ O x₀ * t) / algebraMap O K t := by
      have htK : algebraMap O K t ≠ 0 := by
        intro h0; rw [h0, map_zero] at hvt; exact zero_ne_one hvt
      simp only [map_sub, map_mul, ← IsScalarTower.algebraMap_apply]
      field_simp [htK]
    change v ((algebraMap O K s : K) * (algebraMap O K t)⁻¹ - algebraMap ℂ K x₀) < 1
    rw [← div_eq_mul_inv, h_eq, map_div₀, hvt, div_one]
    exact hvs
  · -- Boundedness of any derivation D on {x | v x ≤ 1}
    intro D
    obtain ⟨S_gen, hS_gen⟩ := hO_finite.fg_top
    let vals : Finset (WithZero (Multiplicative ℤ)) :=
      insert (v (D.toFun z⁻¹)) (S_gen.image fun e => v (D.toFun (algebraMap O K e)))
    let C : ℕ := vals.sup fun u => (WithZero.log u).toNat
    have hC : ∀ u ∈ vals, u ≤ WithZero.exp (C : ℤ) := by
      intro u hu
      by_cases hu0 : u = 0
      · simp [hu0]
      · rw [← WithZero.exp_log hu0, WithZero.exp_le_exp]
        have hle : (WithZero.log u).toNat ≤ C := Finset.le_sup (f := fun u => (WithZero.log u).toNat) hu
        omega
    refine ⟨C, fun x hx => ?_⟩
    have hv_zinv_D : v (D.toFun z⁻¹) ≤ WithZero.exp (C : ℤ) :=
      hC _ (Finset.mem_insert_self _ _)
    have hv_poly_D : ∀ f : Polynomial ℂ, v (D.toFun (algebraMap (Polynomial ℂ) K f)) ≤ WithZero.exp (C : ℤ) := by
      intro f
      rw [hAlg_R, D.map_poly, map_mul]
      have hfp : v (Polynomial.aeval z⁻¹ f.derivative) ≤ 1 := by
        rw [← hAlg_R, IsScalarTower.algebraMap_apply (Polynomial ℂ) O K]
        exact 𝔭.valuation_le_one _
      calc v (Polynomial.aeval z⁻¹ f.derivative) * v (D.toFun z⁻¹)
          ≤ 1 * WithZero.exp (C : ℤ) := mul_le_mul' hfp hv_zinv_D
        _ = WithZero.exp (C : ℤ) := one_mul _
    have hv_O_D : ∀ o : O, v (D.toFun (algebraMap O K o)) ≤ WithZero.exp (C : ℤ) := by
      intro o
      have ho : o ∈ Submodule.span (Polynomial ℂ) (S_gen : Set O) := by
        rw [hS_gen]; trivial
      induction ho using Submodule.span_induction with
      | mem e he =>
        exact hC _ (Finset.mem_insert_of_mem (Finset.mem_image_of_mem _ he))
      | zero => simp [D.map_zero]
      | add a b _ _ ha hb =>
        rw [map_add, D.map_add]
        exact (v.map_add _ _).trans (max_le ha hb)
      | smul r a _ ha =>
        rw [Algebra.smul_def, map_mul, D.map_mul, ← IsScalarTower.algebraMap_apply]
        refine (v.map_add _ _).trans (max_le ?_ ?_)
        · have hr : v (algebraMap (Polynomial ℂ) K r) ≤ 1 := by
            rw [IsScalarTower.algebraMap_apply (Polynomial ℂ) O K]; exact 𝔭.valuation_le_one _
          calc v (algebraMap (Polynomial ℂ) K r * D.toFun (algebraMap O K a))
              = v (algebraMap (Polynomial ℂ) K r) * v (D.toFun (algebraMap O K a)) := map_mul _ _ _
            _ ≤ 1 * WithZero.exp (C : ℤ) := mul_le_mul' hr ha
            _ = WithZero.exp (C : ℤ) := one_mul _
        · have hoa : v (algebraMap O K a) ≤ 1 := 𝔭.valuation_le_one _
          calc v (algebraMap O K a * D.toFun (algebraMap (Polynomial ℂ) K r))
              = v (algebraMap O K a) * v (D.toFun (algebraMap (Polynomial ℂ) K r)) := map_mul _ _ _
            _ ≤ 1 * WithZero.exp (C : ℤ) := mul_le_mul' hoa (hv_poly_D r)
            _ = WithZero.exp (C : ℤ) := one_mul _
    have hxmem : x ∈ IsDedekindDomain.HeightOneSpectrum.valuationSubringAtPrime K 𝔭 := by
      rw [IsDedekindDomain.HeightOneSpectrum.valuationSubringAtPrime_eq_valuationSubring]
      exact hx
    rcases hxmem with ⟨s, t, ht, rfl⟩
    have hvt : v (algebraMap O K t) = 1 := (𝔭.valuation_eq_one_iff_notMem (K := K)).mpr ht
    have htK : algebraMap O K t ≠ 0 := by
      intro h0; rw [h0, map_zero] at hvt; exact zero_ne_one hvt
    change v (D.toFun (algebraMap O K s * (algebraMap O K t)⁻¹)) ≤ _
    rw [← div_eq_mul_inv, D.map_div _ htK, map_div₀, map_pow, hvt, one_pow, div_one]
    refine (v.map_sub _ _).trans (max_le ?_ ?_)
    · rw [map_mul, hvt, mul_one]; exact hv_O_D s
    · rw [map_mul]
      calc v (algebraMap O K s) * v (D.toFun (algebraMap O K t))
          ≤ 1 * WithZero.exp (C : ℤ) := mul_le_mul' (𝔭.valuation_le_one _) (hv_O_D t)
        _ = WithZero.exp (C : ℤ) := one_mul _
  · -- Polynomial relation g(z, π) = 0 over ℂ
    have hπ_alg_F : IsAlgebraic F π := Algebra.IsAlgebraic.isAlgebraic π
    rcases hπ_alg_F with ⟨pF, hpF_ne, hpF_eval⟩
    have hcleard : ∀ j : ℕ, ∃ (n : Polynomial ℂ) (d : nonZeroDivisors (Polynomial ℂ)),
        pF.coeff j = IsLocalization.mk' F n d := fun j => by
      obtain ⟨⟨n, d⟩, h⟩ := IsLocalization.mk'_surjective (nonZeroDivisors (Polynomial ℂ)) (pF.coeff j)
      exact ⟨n, d, h.symm⟩
    choose num den hnd using hcleard
    let Dprod : Polynomial ℂ := ∏ j ∈ pF.support, (den j : Polynomial ℂ)
    have hDprod_ne : Dprod ≠ 0 :=
      Finset.prod_ne_zero_iff.mpr fun j _ => nonZeroDivisors.ne_zero (den j).2
    let coeffR : ℕ → Polynomial ℂ := fun j =>
      if j ∈ pF.support then num j * ∏ k ∈ pF.support.erase j, (den k : Polynomial ℂ) else 0
    have hcoeffR_eq : ∀ j ∈ pF.support,
        algebraMap (Polynomial ℂ) F (coeffR j) = algebraMap (Polynomial ℂ) F Dprod * pF.coeff j := by
      intro j hj
      simp only [coeffR, hj, ↓reduceIte, map_mul, map_prod, Dprod]
      rw [hnd j, IsFractionRing.mk'_eq_div, ← Finset.mul_prod_erase pF.support _ hj]
      have hdj : algebraMap (Polynomial ℂ) F (den j : Polynomial ℂ) ≠ 0 :=
        IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors (den j).2
      rw [mul_div_assoc', mul_assoc, mul_div_cancel_left₀ _ hdj, mul_comm]
    let M : ℕ := pF.support.sup fun j => (coeffR j).natDegree
    let g : MvPolynomial (Fin 2) ℂ :=
      ∑ j ∈ pF.support, ∑ i ∈ Finset.range (M + 1),
        MvPolynomial.C ((coeffR j).coeff i) * (MvPolynomial.X 0) ^ (M - i) * (MvPolynomial.X 1) ^ j
    refine ⟨g, ?_, ?_⟩
    · have hsupp_ne : pF.support.Nonempty := Polynomial.support_nonempty.mpr hpF_ne
      obtain ⟨j₀, hj₀⟩ := hsupp_ne
      have hcj0_ne : coeffR j₀ ≠ 0 := by
        intro h0
        have h1 := hcoeffR_eq j₀ hj₀
        rw [h0, map_zero] at h1
        have hD0 : algebraMap (Polynomial ℂ) F Dprod ≠ 0 := by
          intro hD; exact hDprod_ne (IsFractionRing.injective (Polynomial ℂ) F (by simpa using hD))
        have hpf0 : pF.coeff j₀ ≠ 0 := Polynomial.mem_support_iff.mp hj₀
        exact mul_ne_zero hD0 hpf0 h1.symm
      let i₀ := (coeffR j₀).natDegree
      have hi₀_le : i₀ ≤ M := Finset.le_sup (f := fun j => (coeffR j).natDegree) hj₀
      have hci0_ne : (coeffR j₀).coeff i₀ ≠ 0 := Polynomial.leadingCoeff_ne_zero.mpr hcj0_ne
      let m₀ : Fin 2 →₀ ℕ := Finsupp.single 0 (M - i₀) + Finsupp.single 1 j₀
      intro hg0
      have hcoeff_m0 : g.coeff m₀ = (coeffR j₀).coeff i₀ := by
        simp only [g, MvPolynomial.coeff_sum]
        rw [Finset.sum_eq_single j₀]
        · rw [Finset.sum_eq_single i₀]
          · have hmon : MvPolynomial.C ((coeffR j₀).coeff i₀) * (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) ^ (M - i₀) *
                (MvPolynomial.X 1) ^ j₀ = MvPolynomial.monomial m₀ ((coeffR j₀).coeff i₀) := by
              rw [MvPolynomial.monomial_eq, Finsupp.prod_add_index' (fun _ => pow_zero _) (fun _ _ _ => pow_add _ _ _)]
              simp [m₀, mul_assoc]
            rw [hmon, MvPolynomial.coeff_monomial, if_pos rfl]
          · intro i hi hii₀
            have hmon : MvPolynomial.C ((coeffR j₀).coeff i) * (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) ^ (M - i) *
                (MvPolynomial.X 1) ^ j₀ =
                MvPolynomial.monomial (Finsupp.single 0 (M - i) + Finsupp.single 1 j₀) ((coeffR j₀).coeff i) := by
              rw [MvPolynomial.monomial_eq, Finsupp.prod_add_index' (fun _ => pow_zero _) (fun _ _ _ => pow_add _ _ _)]
              simp [mul_assoc]
            rw [hmon, MvPolynomial.coeff_monomial, if_neg]
            intro heq
            have h0 := congrArg (fun f : Fin 2 →₀ ℕ => f 0) heq
            simp only [m₀, Finsupp.add_apply, Finsupp.single_eq_same,
              Finsupp.single_eq_of_ne (by decide : (1 : Fin 2) ≠ 0), add_zero] at h0
            have hi_le : i ≤ M := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
            exact hii₀ (by omega)
          · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_iff.mpr hi₀_le)) hnot
        · intro j _ hjj₀
          refine Finset.sum_eq_zero fun i _ => ?_
          have hmon : MvPolynomial.C ((coeffR j).coeff i) * (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) ^ (M - i) *
              (MvPolynomial.X 1) ^ j =
              MvPolynomial.monomial (Finsupp.single 0 (M - i) + Finsupp.single 1 j) ((coeffR j).coeff i) := by
            rw [MvPolynomial.monomial_eq, Finsupp.prod_add_index' (fun _ => pow_zero _) (fun _ _ _ => pow_add _ _ _)]
            simp [mul_assoc]
          rw [hmon, MvPolynomial.coeff_monomial, if_neg]
          intro heq
          have h1 := congrArg (fun f : Fin 2 →₀ ℕ => f 1) heq
          simp only [m₀, Finsupp.add_apply, Finsupp.single_apply] at h1
          exact hjj₀ (by simpa using h1)
        · intro hnot; exact absurd hj₀ hnot
      rw [hg0, MvPolynomial.coeff_zero] at hcoeff_m0
      exact hci0_ne hcoeff_m0.symm
    · have hev : z ^ M * algebraMap (Polynomial ℂ) K Dprod * Polynomial.aeval π pF = 0 := by
        rw [hpF_eval, mul_zero]
      rw [← hev, Polynomial.aeval_def, Polynomial.eval₂_eq_sum, Polynomial.sum_def, Finset.mul_sum]
      simp only [g, map_sum, map_mul, MvPolynomial.aeval_C, map_pow, MvPolynomial.aeval_X,
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
      refine Finset.sum_congr rfl fun j hj => ?_
      have hM_ge : (coeffR j).natDegree ≤ M :=
        Finset.le_sup (f := fun j => (coeffR j).natDegree) hj
      have hinner : (∑ i ∈ Finset.range (M + 1),
          algebraMap ℂ K ((coeffR j).coeff i) * z ^ (M - i) * π ^ j) =
          z ^ M * algebraMap (Polynomial ℂ) K (coeffR j) * π ^ j := by
        rw [← Finset.sum_mul]
        congr 1
        rw [hAlg_R, Polynomial.aeval_eq_sum_range' (Nat.lt_succ_iff.mpr hM_ge), Finset.mul_sum]
        refine Finset.sum_congr rfl fun i hi => ?_
        have hiM : i ≤ M := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
        rw [Algebra.smul_def, inv_pow]
        have hpow : z ^ M * (z ^ i)⁻¹ = z ^ (M - i) := by
          rw [← div_eq_mul_inv, div_eq_iff (pow_ne_zero i hz_ne), ← pow_add, Nat.sub_add_cancel hiM]
        calc algebraMap ℂ K ((coeffR j).coeff i) * z ^ (M - i)
            = algebraMap ℂ K ((coeffR j).coeff i) * (z ^ M * (z ^ i)⁻¹) := by rw [hpow]
          _ = z ^ M * (algebraMap ℂ K ((coeffR j).coeff i) * (z ^ i)⁻¹) := by ring
      rw [hinner]
      have hcf := congrArg (algebraMap F K) (hcoeffR_eq j hj)
      rw [map_mul, ← IsScalarTower.algebraMap_apply (Polynomial ℂ) F K,
        ← IsScalarTower.algebraMap_apply (Polynomial ℂ) F K] at hcf
      rw [hcf]; ring

/-! ### Stage 4: Extending a derivation from a domain `A` to `FractionRing A` -/

private def extendDerivToFrac {A : Type*} [CommRing A] [IsDomain A] [Algebra ℂ A]
    (D_A : A → FractionRing A)
    (hadd : ∀ a b, D_A (a + b) = D_A a + D_A b)
    (hmul : ∀ a b, D_A (a * b) = algebraMap A (FractionRing A) a * D_A b + algebraMap A (FractionRing A) b * D_A a)
    (hC : ∀ c : ℂ, D_A (algebraMap ℂ A c) = 0) :
    SimpleDeriv (FractionRing A) := by
  let K := FractionRing A
  have h1 : D_A 1 = 0 := by simpa using hC 1
  let Dfun : K → K := fun x => Localization.liftOn x
    (fun a (s : nonZeroDivisors A) =>
      (D_A a * algebraMap A K s - algebraMap A K a * D_A s) / (algebraMap A K s) ^ 2)
    (by
      intro a₁ a₂ s₁ s₂ h
      rw [Localization.r_iff_exists] at h
      rcases h with ⟨c, hc⟩
      have hs₁ : algebraMap A K s₁ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₁.2
      have hs₂ : algebraMap A K s₂ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₂.2
      have heq : a₁ * s₂ = a₂ * s₁ := mul_left_cancel₀ (nonZeroDivisors.ne_zero c.2) (by
        linear_combination hc)
      have hmap : algebraMap A K a₁ * algebraMap A K s₂ = algebraMap A K a₂ * algebraMap A K s₁ := by
        simpa [map_mul] using congrArg (algebraMap A K) heq
      have hD := congrArg D_A heq
      rw [hmul, hmul] at hD
      rw [div_eq_div_iff (pow_ne_zero 2 hs₁) (pow_ne_zero 2 hs₂)]
      linear_combination (algebraMap A K s₁ * algebraMap A K s₂) * hD
        - (algebraMap A K s₁ * D_A s₂ + algebraMap A K s₂ * D_A s₁) * hmap)
  have hmk : ∀ (a : A) (s : nonZeroDivisors A),
      Dfun (Localization.mk a s) =
        (D_A a * algebraMap A K s - algebraMap A K a * D_A s) / (algebraMap A K s) ^ 2 :=
    fun a s => Localization.liftOn_mk (a := a) (b := s) _ _
  refine {
    toFun := Dfun
    map_add := fun x y => by
      induction x using Localization.induction_on with | H p₁ =>
      induction y using Localization.induction_on with | H p₂ =>
      rcases p₁ with ⟨a₁, s₁⟩; rcases p₂ with ⟨a₂, s₂⟩
      rw [Localization.add_mk, hmk, hmk, hmk]
      have hs₁ : algebraMap A K s₁ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₁.2
      have hs₂ : algebraMap A K s₂ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₂.2
      simp only [Submonoid.coe_mul, map_add, map_mul, hadd, hmul]
      rw [div_add_div _ _ (pow_ne_zero 2 hs₁) (pow_ne_zero 2 hs₂),
        div_eq_div_iff (pow_ne_zero 2 (mul_ne_zero hs₁ hs₂)) (mul_ne_zero (pow_ne_zero 2 hs₁) (pow_ne_zero 2 hs₂))]
      ring
    map_mul := fun x y => by
      induction x using Localization.induction_on with | H p₁ =>
      induction y using Localization.induction_on with | H p₂ =>
      rcases p₁ with ⟨a₁, s₁⟩; rcases p₂ with ⟨a₂, s₂⟩
      rw [Localization.mk_mul, hmk, hmk, hmk]
      have hs₁ : algebraMap A K s₁ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₁.2
      have hs₂ : algebraMap A K s₂ ≠ 0 := IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors s₂.2
      have hdiv₁ : (Localization.mk a₁ s₁ : K) = algebraMap A K a₁ / algebraMap A K s₁ := by
        rw [Localization.mk_eq_mk', IsFractionRing.mk'_eq_div]
      have hdiv₂ : (Localization.mk a₂ s₂ : K) = algebraMap A K a₂ / algebraMap A K s₂ := by
        rw [Localization.mk_eq_mk', IsFractionRing.mk'_eq_div]
      rw [hdiv₁, hdiv₂]
      simp only [Submonoid.coe_mul, map_mul, hmul]
      field_simp [hs₁, hs₂]
      ring
    map_C := fun c => by
      have hmkc : algebraMap ℂ K c = Localization.mk (algebraMap ℂ A c) 1 := by
        rw [Localization.mk_one_eq_algebraMap, ← IsScalarTower.algebraMap_apply]
      rw [hmkc, hmk]
      simp [hC c, h1]
  }

private lemma extendDerivToFrac_algebraMap {A : Type*} [CommRing A] [IsDomain A] [Algebra ℂ A]
    (D_A : A → FractionRing A) (hadd hmul hC) (a : A) :
    (extendDerivToFrac D_A hadd hmul hC).toFun (algebraMap A (FractionRing A) a) = D_A a := by
  unfold extendDerivToFrac
  dsimp only
  rw [← Localization.mk_one_eq_algebraMap, Localization.liftOn_mk]
  have h1 : D_A 1 = 0 := by simpa using hC 1
  simp [h1]

/-! ### Stage 5: Non-vanishing of `D π` -/

private lemma deriv_uniformizer_ne_zero {K : Type*} [Field K] [Algebra ℂ K]
    (z π : K) (v : Valuation K (WithZero (Multiplicative ℤ)))
    (hπ_val : v π = WithZero.exp (-1 : ℤ))
    (hv_C : ∀ c : ℂ, c ≠ 0 → v (algebraMap ℂ K c) = 1)
    (D : SimpleDeriv K) (hD_z : D.toFun z = 1)
    (hex_rel : ∃ g : MvPolynomial (Fin 2) ℂ, g ≠ 0 ∧ MvPolynomial.aeval ![z, π] g = 0) :
    D.toFun π ≠ 0 := by
  classical
  have hπ_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval π f ≠ 0 := by
    intro f hf h0
    have hsupp : f.support.Nonempty := Polynomial.support_nonempty.mpr hf
    let k := f.support.min' hsupp
    have hk_mem : k ∈ f.support := Finset.min'_mem f.support hsupp
    have hck : f.coeff k ≠ 0 := Polynomial.mem_support_iff.mp hk_mem
    have hterm_val : v (algebraMap ℂ K (f.coeff k) * π ^ k) = WithZero.exp (-(k : ℤ)) := by
      rw [map_mul, map_pow, hv_C _ hck, one_mul, hπ_val, ← WithZero.exp_nsmul]; simp
    have hrest_lt : v (∑ j ∈ f.support.erase k, algebraMap ℂ K (f.coeff j) * π ^ j) <
        WithZero.exp (-(k : ℤ)) := by
      refine Valuation.map_sum_lt' v (WithZero.zero_lt_coe _) fun j hj => ?_
      rw [Finset.mem_erase] at hj
      have hjk : k < j := lt_of_le_of_ne (Finset.min'_le f.support j hj.2) (Ne.symm hj.1)
      have hcj : f.coeff j ≠ 0 := Polynomial.mem_support_iff.mp hj.2
      rw [map_mul, map_pow, hv_C _ hcj, one_mul, hπ_val, ← WithZero.exp_nsmul]
      simp only [nsmul_eq_mul, mul_neg, mul_one, WithZero.exp_lt_exp]; omega
    have hsplit : Polynomial.aeval π f =
        algebraMap ℂ K (f.coeff k) * π ^ k +
        ∑ j ∈ f.support.erase k, algebraMap ℂ K (f.coeff j) * π ^ j := by
      rw [Polynomial.aeval_def, Polynomial.eval₂_eq_sum, Polynomial.sum_def]
      exact (Finset.add_sum_erase _ _ hk_mem).symm
    rw [hsplit] at h0
    have hval_sum := Valuation.map_add_eq_of_lt_left v
      (show v (∑ j ∈ f.support.erase k, algebraMap ℂ K (f.coeff j) * π ^ j) <
            v (algebraMap ℂ K (f.coeff k) * π ^ k) by rw [hterm_val]; exact hrest_lt)
    rw [h0, map_zero, hterm_val] at hval_sum
    exact WithZero.exp_ne_zero hval_sum.symm
  let S_rel : Set ℕ := {n | ∃ g : MvPolynomial (Fin 2) ℂ, g ≠ 0 ∧ MvPolynomial.aeval ![z, π] g = 0 ∧ g.degreeOf 0 = n}
  have hS_ne : S_rel.Nonempty := by
    rcases hex_rel with ⟨g, hg1, hg2⟩; exact ⟨g.degreeOf 0, g, hg1, hg2, rfl⟩
  let n₀ := Nat.find hS_ne
  obtain ⟨g, hg_ne, hg_eval, hg_deg⟩ := Nat.find_spec hS_ne
  have hg_deg_pos : 1 ≤ g.degreeOf 0 := by
    by_contra hlt
    have h0 : g.degreeOf 0 = 0 := by omega
    let q : Polynomial ℂ := MvPolynomial.aeval ![0, Polynomial.X] g
    have hq_eval : Polynomial.aeval π q = 0 := by
      have : ∀ f : MvPolynomial (Fin 2) ℂ, f.degreeOf 0 = 0 →
          Polynomial.aeval π (MvPolynomial.aeval (![0, Polynomial.X] : Fin 2 → Polynomial ℂ) f) =
            MvPolynomial.aeval ![z, π] f := by
        intro f hf0
        conv_lhs => rw [f.as_sum]
        conv_rhs => rw [f.as_sum]
        simp only [map_sum]
        refine Finset.sum_congr rfl fun m hm => ?_
        have hm0 : m 0 = 0 := Nat.eq_zero_of_le_zero (hf0 ▸ MvPolynomial.le_degreeOf_of_mem_support 0 hm)
        rw [MvPolynomial.aeval_monomial, MvPolynomial.aeval_monomial,
          Finsupp.prod_fintype _ _ (fun _ => pow_zero _),
          Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
        simp [Fin.prod_univ_two, hm0]
      rw [this g h0, hg_eval]
    have hq_ne : q ≠ 0 := by
      intro hq0
      apply hg_ne
      ext m
      by_cases hm0 : m 0 = 0
      · have hq_sum : q = ∑ m' ∈ g.support, Polynomial.C (g.coeff m') * Polynomial.X ^ (m' 1) := by
          change MvPolynomial.aeval ![0, Polynomial.X] g = _
          conv_lhs => rw [g.as_sum]
          rw [map_sum]
          refine Finset.sum_congr rfl fun m' hm' => ?_
          have hm'0 : m' 0 = 0 := Nat.eq_zero_of_le_zero (h0 ▸ MvPolynomial.le_degreeOf_of_mem_support 0 hm')
          rw [MvPolynomial.aeval_monomial, Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
          simp [Fin.prod_univ_two, hm'0]
        have hc := congrArg (fun p => p.coeff (m 1)) hq0
        rw [hq_sum, Polynomial.finset_sum_coeff, Polynomial.coeff_zero] at hc
        simp only [Polynomial.coeff_C_mul_X_pow] at hc
        by_cases hm_mem : m ∈ g.support
        · rw [Finset.sum_eq_single m] at hc
          · simpa using hc
          · intro m' hm' hm'm
            have hm'0 : m' 0 = 0 := Nat.eq_zero_of_le_zero (h0 ▸ MvPolynomial.le_degreeOf_of_mem_support 0 hm')
            have hne1 : m 1 ≠ m' 1 := by
              intro heq; apply hm'm; ext j; fin_cases j
              · exact hm'0.trans hm0.symm
              · exact heq.symm
            simp [hne1]
          · intro hnot; exact absurd hm_mem hnot
        · simp [MvPolynomial.notMem_support_iff.mp hm_mem]
      · simp [MvPolynomial.notMem_support_iff.mp (fun hm =>
          hm0 (Nat.eq_zero_of_le_zero (h0 ▸ MvPolynomial.le_degreeOf_of_mem_support 0 hm)))]
    exact hπ_trans q hq_ne hq_eval
  have hg0_ne : MvPolynomial.pderiv 0 g ≠ 0 := pderiv_ne_zero_of_pos_degreeOf hg_deg_pos
  have hg0_eval_ne : MvPolynomial.aeval ![z, π] (MvPolynomial.pderiv 0 g) ≠ 0 := by
    intro hev0
    have hlt : (MvPolynomial.pderiv 0 g).degreeOf 0 < n₀ := by
      change (MvPolynomial.pderiv 0 g).degreeOf 0 < Nat.find hS_ne
      rw [← hg_deg]; exact degreeOf_pderiv_lt hg_deg_pos
    exact Nat.find_min hS_ne hlt ⟨MvPolynomial.pderiv 0 g, hg0_ne, hev0, rfl⟩
  intro hDπ0
  have hdiff := congrArg D.toFun hg_eval
  rw [D.map_zero, D.map_mvPoly, hD_z, hDπ0, mul_one, mul_zero, add_zero] at hdiff
  exact hg0_eval_ne hdiff

/-! ### Stage 6: Abstract finishing step (keeps `K` opaque for fast elaboration) -/

private lemma finish_contradiction {K : Type*} [Field K] [Algebra ℂ K]
    (d : ℕ) (hd : 2 ≤ d)
    (Q Qbar S Sbar : Polynomial ℂ)
    (hQ_monic : Q.Monic) (hQ_deg : Q.natDegree = d)
    (hQbar_monic : Qbar.Monic) (hQbar_deg : Qbar.natDegree = d)
    (hS_deg : S = 0 ∨ S.natDegree < d)
    (hSbar_deg : Sbar = 0 ∨ Sbar.natDegree < d)
    (hQbar_not_pow : ∀ w₀ : ℂ, Qbar ≠ (Polynomial.X - Polynomial.C w₀) ^ d)
    (P : MvPolynomial (Fin 2) ℂ) (hP_ne : P ≠ 0)
    (z w : K) (hz_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval z f ≠ 0)
    (hw_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval w f ≠ 0)
    (hP_eval : MvPolynomial.aeval ![z, w] P = 0)
    (hGen : ∀ x : K, x ∈ IntermediateField.adjoin ℂ ({z, w} : Set K))
    (D : SimpleDeriv K) (hD_z : D.toFun z = 1)
    (pz pw : K) (hpw_ne : pw ≠ 0) (hD_w : D.toFun w = -pz / pw)
    (hId1_eq : Polynomial.aeval w Qbar * pw ^ d - Polynomial.aeval z Q * pz ^ d = 0)
    (hId2_eq : Polynomial.aeval w Qbar * ((d : K) * w * Polynomial.aeval z Q + Polynomial.aeval z S) * pw -
      Polynomial.aeval z Q * ((d : K) * z * Polynomial.aeval w Qbar + Polynomial.aeval w Sbar) * pz = 0) :
    False := by
  have hz_ne : z ≠ 0 := by simpa using hz_trans Polynomial.X Polynomial.X_ne_zero
  have hw_ne : w ≠ 0 := by simpa using hw_trans Polynomial.X Polynomial.X_ne_zero
  have hQz_ne : Polynomial.aeval z Q ≠ 0 := hz_trans Q hQ_monic.ne_zero
  have hQbarw_ne : Polynomial.aeval w Qbar ≠ 0 := hw_trans Qbar hQbar_monic.ne_zero
  have hId1_K : Polynomial.aeval w Qbar = (-1 : K) ^ d * Polynomial.aeval z Q * (D.toFun w) ^ d := by
    rw [hD_w]
    have hneg : (-pz / pw) ^ d = (-1 : K) ^ d * pz ^ d / pw ^ d := by
      rw [div_pow, neg_eq_neg_one_mul, mul_pow]
    rw [hneg]
    have hpow : pw ^ d ≠ 0 := pow_ne_zero d hpw_ne
    have h1 : (-1 : K) ^ d * (-1 : K) ^ d = 1 := by rw [← mul_pow]; norm_num
    field_simp [hpow]
    linear_combination hId1_eq + (Polynomial.aeval z Q * pz ^ d) * (1 - h1)
  have hId2_K : (d : K) * D.toFun (z * w) +
      Polynomial.aeval z S / Polynomial.aeval z Q +
      Polynomial.aeval w Sbar / Polynomial.aeval w Qbar * D.toFun w = 0 := by
    rw [D.map_mul, hD_z, mul_one, hD_w]
    field_simp [hQz_ne, hQbarw_ne, hpw_ne]
    linear_combination hId2_eq
  obtain ⟨v, π, hπ_val, hv_z_gt, hv_C, h_res_field, hD_bdd_all, hex_rel⟩ :=
    exists_pole_valuation z w hz_trans P hP_ne hP_eval hGen
  have hDπ_ne : D.toFun π ≠ 0 :=
    deriv_uniformizer_ne_zero z π v hπ_val hv_C D hD_z hex_rel
  let Dπ : SimpleDeriv K := D.smul (D.toFun π)⁻¹
  have hDπ_π : Dπ.toFun π = 1 := by
    simp [Dπ, SimpleDeriv.smul, inv_mul_cancel₀ hDπ_ne]
  have ⟨_, hDπ_val_ne⟩ :=
    deriv_valuation_props v π hπ_val hv_C h_res_field Dπ hDπ_π (hD_bdd_all Dπ)
  have hDπ_z : Dπ.toFun z = (D.toFun π)⁻¹ := by simp [Dπ, SimpleDeriv.smul, hD_z]
  have hDπ_z_ne : Dπ.toFun z ≠ 0 := by rw [hDπ_z]; exact inv_ne_zero hDπ_ne
  have hDw_ratio : D.toFun w = Dπ.toFun w / Dπ.toFun z := by
    simp only [Dπ, SimpleDeriv.smul, hD_z, mul_one]; field_simp [hDπ_ne]
  have hId1' : Polynomial.aeval w Qbar * (Dπ.toFun z) ^ d =
      (-1 : K) ^ d * Polynomial.aeval z Q * (Dπ.toFun w) ^ d := by
    rw [hId1_K, hDw_ratio, div_pow]; field_simp [pow_ne_zero d hDπ_z_ne]
  have hId2' : (d : K) * Dπ.toFun (z * w) +
      (Polynomial.aeval z S / Polynomial.aeval z Q) * Dπ.toFun z +
      (Polynomial.aeval w Sbar / Polynomial.aeval w Qbar) * Dπ.toFun w = 0 := by
    have hmul := congrArg (· * (D.toFun π)⁻¹) hId2_K
    simp only [zero_mul, add_mul] at hmul
    have h1 : (d : K) * D.toFun (z * w) * (D.toFun π)⁻¹ = (d : K) * Dπ.toFun (z * w) := by
      simp [Dπ, SimpleDeriv.smul]; ring
    have h2 : Polynomial.aeval z S / Polynomial.aeval z Q * (D.toFun π)⁻¹ =
        (Polynomial.aeval z S / Polynomial.aeval z Q) * Dπ.toFun z := by rw [hDπ_z]
    have h3 : Polynomial.aeval w Sbar / Polynomial.aeval w Qbar * D.toFun w * (D.toFun π)⁻¹ =
        (Polynomial.aeval w Sbar / Polynomial.aeval w Qbar) * Dπ.toFun w := by
      simp [Dπ, SimpleDeriv.smul]; ring
    rw [h1, h2, h3] at hmul; exact hmul
  exact valuation_contradiction_abstract d hd Q Qbar S Sbar
    hQ_monic hQ_deg hQbar_monic hQbar_deg hS_deg hSbar_deg hQbar_not_pow
    z w hz_ne hw_ne hw_trans v hv_z_gt hv_C h_res_field Dπ hDπ_val_ne hId1' hId2'

/-! ### Main Theorem of Module D -/

theorem algebra_root_collapse_contradiction
    (d : ℕ) (hd : 2 ≤ d)
    (Q Qbar S Sbar : Polynomial ℂ)
    (hQ_monic : Q.Monic) (hQ_deg : Q.natDegree = d)
    (hQbar_monic : Qbar.Monic) (hQbar_deg : Qbar.natDegree = d)
    (hS_deg : S = 0 ∨ S.natDegree < d)
    (hSbar_deg : Sbar = 0 ∨ Sbar.natDegree < d)
    (hQbar_not_pow : ∀ w₀ : ℂ, Qbar ≠ (Polynomial.X - Polynomial.C w₀) ^ d)
    (P : MvPolynomial (Fin 2) ℂ)
    (hP_irred : Irreducible P)
    (hP_deg0 : 1 ≤ MvPolynomial.degreeOf 0 P)
    (hP_deg1 : 1 ≤ MvPolynomial.degreeOf 1 P)
    (hId1 : P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar * (MvPolynomial.pderiv 1 P) ^ d -
                Polynomial.aeval (MvPolynomial.X 0) Q * (MvPolynomial.pderiv 0 P) ^ d)
    (hId2 : P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar *
                  ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 1 * Polynomial.aeval (MvPolynomial.X 0) Q +
                    Polynomial.aeval (MvPolynomial.X 0) S) * MvPolynomial.pderiv 1 P -
                Polynomial.aeval (MvPolynomial.X 0) Q *
                  ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 0 * Polynomial.aeval (MvPolynomial.X 1) Qbar +
                    Polynomial.aeval (MvPolynomial.X 1) Sbar) * MvPolynomial.pderiv 0 P) :
    False := by
  classical
  have hP_prime : Prime P := hP_irred.prime
  have hSpan_prime : (Ideal.span ({P} : Set (MvPolynomial (Fin 2) ℂ))).IsPrime :=
    (Ideal.span_singleton_prime hP_irred.ne_zero).mpr hP_prime
  let A := MvPolynomial (Fin 2) ℂ ⧸ Ideal.span ({P} : Set (MvPolynomial (Fin 2) ℂ))
  let K := FractionRing A
  let mkA : MvPolynomial (Fin 2) ℂ →ₐ[ℂ] A := Ideal.Quotient.mkₐ ℂ _
  let φ : MvPolynomial (Fin 2) ℂ →ₐ[ℂ] K := (IsScalarTower.toAlgHom ℂ A K).comp mkA
  have hφ_eq_zero : ∀ f, φ f = 0 ↔ P ∣ f := by
    intro f
    simp only [φ, AlgHom.coe_comp, Function.comp_apply, IsScalarTower.coe_toAlgHom',
      map_eq_zero_iff _ (IsFractionRing.injective A K)]
    exact (Ideal.Quotient.eq_zero_iff_mem).trans Ideal.mem_span_singleton
  let z : K := φ (MvPolynomial.X 0)
  let w : K := φ (MvPolynomial.X 1)
  have hφ_eq_aeval : ∀ f : MvPolynomial (Fin 2) ℂ, φ f = MvPolynomial.aeval ![z, w] f := by
    intro f
    induction f using MvPolynomial.induction_on with
    | C c => simp [φ, mkA]
    | add p q hp hq => simp [map_add, hp, hq]
    | mul_X p i hp =>
      simp only [map_mul, hp]
      fin_cases i <;> simp [z, w]
  have hPW_ne : φ (MvPolynomial.pderiv 1 P) ≠ 0 := by
    rw [ne_eq, hφ_eq_zero]
    rintro ⟨g, hg⟩
    have hne : MvPolynomial.pderiv 1 P ≠ 0 := pderiv_ne_zero_of_pos_degreeOf hP_deg1
    have hg0 : g ≠ 0 := by rintro rfl; simp at hg; exact hne hg
    have hlt := degreeOf_pderiv_lt hP_deg1
    rw [hg, degreeOf_mul_eq hP_irred.ne_zero hg0 1] at hlt
    omega
  have hz_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval z f ≠ 0 := by
    intro f hf h0
    rw [← aeval_C_comp_mv φ 0 f, hφ_eq_zero] at h0
    rcases h0 with ⟨g, hg⟩
    have hf0 : Polynomial.aeval (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) f ≠ 0 :=
      aeval_X_ne_zero hf 0
    have hg0 : g ≠ 0 := by rintro rfl; simp at hg; exact hf0 hg
    have hd0 : (Polynomial.aeval (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) f).degreeOf 1 = 0 :=
      degreeOf_aeval_X_ne (by decide)
    rw [hg, degreeOf_mul_eq hP_irred.ne_zero hg0 1] at hd0
    omega
  have hw_trans : ∀ f : Polynomial ℂ, f ≠ 0 → Polynomial.aeval w f ≠ 0 := by
    intro f hf h0
    rw [← aeval_C_comp_mv φ 1 f, hφ_eq_zero] at h0
    rcases h0 with ⟨g, hg⟩
    have hf0 : Polynomial.aeval (MvPolynomial.X 1 : MvPolynomial (Fin 2) ℂ) f ≠ 0 :=
      aeval_X_ne_zero hf 1
    have hg0 : g ≠ 0 := by rintro rfl; simp at hg; exact hf0 hg
    have hd0 : (Polynomial.aeval (MvPolynomial.X 1 : MvPolynomial (Fin 2) ℂ) f).degreeOf 0 = 0 :=
      degreeOf_aeval_X_ne (by decide)
    rw [hg, degreeOf_mul_eq hP_irred.ne_zero hg0 0] at hd0
    omega
  let dw : K := -(φ (MvPolynomial.pderiv 0 P)) / (φ (MvPolynomial.pderiv 1 P))
  let D₀ : MvPolynomial (Fin 2) ℂ → K := fun f =>
    φ (MvPolynomial.pderiv 0 f) + φ (MvPolynomial.pderiv 1 f) * dw
  have hD₀_add : ∀ f g, D₀ (f + g) = D₀ f + D₀ g := fun f g => by simp only [D₀, map_add]; ring
  have hD₀_mul : ∀ f g, D₀ (f * g) = φ f * D₀ g + φ g * D₀ f := fun f g => by
    simp only [D₀, MvPolynomial.pderiv_mul, map_add, map_mul, smul_eq_mul]; ring
  have hD₀_C : ∀ c : ℂ, D₀ (MvPolynomial.C c) = 0 := fun c => by simp [D₀]
  have hD₀_P : D₀ P = 0 := by
    simp only [D₀, dw]
    rw [mul_div_assoc', mul_neg, neg_div, mul_comm (φ (MvPolynomial.pderiv 1 P)),
      mul_div_cancel_right₀ _ hPW_ne, add_neg_cancel]
  have hD₀_mem : ∀ f ∈ Ideal.span ({P} : Set (MvPolynomial (Fin 2) ℂ)), D₀ f = 0 := by
    intro f hf; rw [Ideal.mem_span_singleton] at hf; rcases hf with ⟨g, rfl⟩
    rw [hD₀_mul, hD₀_P, (hφ_eq_zero P).mpr dvd_rfl]; ring
  let D_A : A → K := Quotient.lift D₀ (fun f g hfg => by
    have hsub : f - g ∈ Ideal.span ({P} : Set (MvPolynomial (Fin 2) ℂ)) :=
      (Ideal.Quotient.eq).mp (Quotient.sound hfg)
    have h0 := hD₀_mem (f - g) hsub
    have h1 : D₀ f + D₀ (-g) = 0 := by simpa [sub_eq_add_neg, hD₀_add] using h0
    have h2 : D₀ (-g) = -D₀ g := by
      have := hD₀_add g (-g)
      rw [add_neg_cancel, show D₀ 0 = 0 by simpa using hD₀_C 0] at this
      exact eq_neg_of_add_eq_zero_right this.symm
    rw [h2] at h1; exact eq_of_sub_eq_zero h1)
  have hD_A_add : ∀ a b : A, D_A (a + b) = D_A a + D_A b := fun a b => by
    obtain ⟨f, rfl⟩ := Ideal.Quotient.mk_surjective a
    obtain ⟨g, rfl⟩ := Ideal.Quotient.mk_surjective b
    exact hD₀_add f g
  have hD_A_mul : ∀ a b : A, D_A (a * b) = algebraMap A K a * D_A b + algebraMap A K b * D_A a := fun a b => by
    obtain ⟨f, rfl⟩ := Ideal.Quotient.mk_surjective a
    obtain ⟨g, rfl⟩ := Ideal.Quotient.mk_surjective b
    exact hD₀_mul f g
  have hD_A_C : ∀ c : ℂ, D_A (algebraMap ℂ A c) = 0 := fun c => hD₀_C c
  let D : SimpleDeriv K := extendDerivToFrac D_A hD_A_add hD_A_mul hD_A_C
  have hD_z : D.toFun z = 1 := by
    change D.toFun (algebraMap A K (mkA (MvPolynomial.X 0))) = 1
    rw [extendDerivToFrac_algebraMap]
    change D₀ (MvPolynomial.X 0) = 1
    simp [D₀, MvPolynomial.pderiv_X_self, MvPolynomial.pderiv_X_of_ne (by decide : (0 : Fin 2) ≠ 1)]
  have hD_w : D.toFun w = dw := by
    change D.toFun (algebraMap A K (mkA (MvPolynomial.X 1))) = dw
    rw [extendDerivToFrac_algebraMap]
    change D₀ (MvPolynomial.X 1) = dw
    simp [D₀, MvPolynomial.pderiv_X_self, MvPolynomial.pderiv_X_of_ne (by decide : (1 : Fin 2) ≠ 0)]
  have hId1_eq : Polynomial.aeval w Qbar * (φ (MvPolynomial.pderiv 1 P)) ^ d -
      Polynomial.aeval z Q * (φ (MvPolynomial.pderiv 0 P)) ^ d = 0 := by
    have h0 := (hφ_eq_zero _).mpr hId1
    simp only [map_sub, map_mul, map_pow, aeval_C_comp_mv] at h0
    exact h0
  have hId2_eq : Polynomial.aeval w Qbar * ((d : K) * w * Polynomial.aeval z Q + Polynomial.aeval z S) *
        φ (MvPolynomial.pderiv 1 P) -
      Polynomial.aeval z Q * ((d : K) * z * Polynomial.aeval w Qbar + Polynomial.aeval w Sbar) *
        φ (MvPolynomial.pderiv 0 P) = 0 := by
    have h0 := (hφ_eq_zero _).mpr hId2
    simp only [map_sub, map_mul, map_add, map_natCast, aeval_C_comp_mv] at h0
    exact h0
  have hGen : ∀ x : K, x ∈ IntermediateField.adjoin ℂ ({z, w} : Set K) := by
    intro x
    induction x using Localization.induction_on with | H pair =>
    rcases pair with ⟨a, s⟩
    rw [Localization.mk_eq_mk', IsFractionRing.mk'_eq_div]
    suffices hA : ∀ b : A, algebraMap A K b ∈ IntermediateField.adjoin ℂ ({z, w} : Set K) from
      div_mem (hA a) (hA s)
    intro b
    obtain ⟨f, rfl⟩ := Ideal.Quotient.mk_surjective b
    change φ f ∈ _
    rw [hφ_eq_aeval]
    induction f using MvPolynomial.induction_on with
    | C c => rw [MvPolynomial.aeval_C]; exact IntermediateField.algebraMap_mem _ c
    | add p q hp hq => rw [map_add]; exact add_mem hp hq
    | mul_X p i hp =>
      rw [map_mul]; refine mul_mem hp ?_
      fin_cases i
      · exact IntermediateField.subset_adjoin ℂ {z, w} (by simp)
      · exact IntermediateField.subset_adjoin ℂ {z, w} (by simp)
  exact finish_contradiction d hd Q Qbar S Sbar
    hQ_monic hQ_deg hQbar_monic hQbar_deg hS_deg hSbar_deg hQbar_not_pow
    P hP_irred.ne_zero z w hz_trans hw_trans
    (by rw [← hφ_eq_aeval, (hφ_eq_zero P).mpr dvd_rfl]) hGen
    D hD_z (φ (MvPolynomial.pderiv 0 P)) (φ (MvPolynomial.pderiv 1 P)) hPW_ne hD_w hId1_eq hId2_eq

end

end MagneticBilliards.ModAlgebra

end ModAlgebraSection

section ModCurveSection

open scoped BigOperators ContDiff
open MagneticBilliards Polynomial MvPolynomial

namespace MagneticBilliards.ModCurve

noncomputable section

def unitTangent (T : Table) (s : ℝ) : ℂ :=
  tangent T s / (‖tangent T s‖ : ℂ)

def normalVec (T : Table) (σ : ℝ) (s : ℝ) : ℂ :=
  (σ : ℂ) * Complex.I * unitTangent T s

def larmorPolyEval (d : ℕ) (C : ℕ → ℕ → ℂ) (c : ℂ) : ℂ :=
  ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1),
    C p q * c ^ p * (starRingEnd ℂ c) ^ q

/-! ### Basic properties of `unitTangent`, `reflect`, and trigonometric polynomials -/

private lemma norm_unitTangent (T : Table) (s : ℝ) : ‖unitTangent T s‖ = 1 := by
  have hnorm : ‖tangent T s‖ ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
  simp [unitTangent, hnorm]

private lemma unitTangent_mul_star (T : Table) (s : ℝ) :
    unitTangent T s * starRingEnd ℂ (unitTangent T s) = 1 := by
  rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, norm_unitTangent]; norm_num

private lemma normal_mul_star (T : Table) (s : ℝ) :
    (Complex.I * unitTangent T s) * starRingEnd ℂ (Complex.I * unitTangent T s) = 1 := by
  rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, norm_mul, Complex.norm_I, one_mul,
    norm_unitTangent]; norm_num

private lemma dot_eq_re_mul_conj (v w : ℂ) :
    dot v w = (v * starRingEnd ℂ w).re := by
  simp [dot, Complex.mul_re, Complex.conj_re, Complex.conj_im]

private lemma exp_I_mul_ofReal (θ : ℝ) :
    Complex.exp (Complex.I * (θ : ℂ)) = (Real.cos θ : ℂ) + (Real.sin θ : ℂ) * Complex.I := by
  rw [mul_comm, Complex.exp_mul_I, Complex.ofReal_cos, Complex.ofReal_sin]

private lemma reflect_unitTangent_mul_exp (T : Table) (s θ : ℝ) :
    reflect T s (unitTangent T s * Complex.exp (Complex.I * (θ : ℂ))) =
      unitTangent T s * Complex.exp (Complex.I * ((-θ : ℝ) : ℂ)) := by
  set w := tangent T s
  have hw : w ≠ 0 := T.boundary_regular s
  have hwn : (‖w‖ : ℝ) ≠ 0 := norm_ne_zero_iff.mpr hw
  set τ := unitTangent T s
  have hτ_eq : w = (‖w‖ : ℂ) * τ := by
    simp only [τ, unitTangent]
    rw [mul_div_cancel₀ _ (Complex.ofReal_ne_zero.mpr hwn)]
  have hdot_ww : dot w w = ‖w‖ ^ 2 := by
    rw [dot_eq_re_mul_conj, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    norm_cast
  have hdot_vw : dot (τ * Complex.exp (Complex.I * (θ : ℂ))) w = ‖w‖ * Real.cos θ := by
    rw [dot_eq_re_mul_conj]
    conv_lhs => rw [hτ_eq]
    rw [map_mul, Complex.conj_ofReal]
    have h1 : τ * Complex.exp (Complex.I * (θ : ℂ)) * ((‖w‖ : ℂ) * starRingEnd ℂ τ) =
        (‖w‖ : ℂ) * (τ * starRingEnd ℂ τ) * Complex.exp (Complex.I * (θ : ℂ)) := by ring
    rw [h1, unitTangent_mul_star, mul_one, exp_I_mul_ofReal]
    simp only [Complex.mul_re, Complex.add_re, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im]
    ring
  simp only [reflect]
  change (2 * dot (τ * Complex.exp (Complex.I * (θ : ℂ))) w / dot w w) • w -
      τ * Complex.exp (Complex.I * (θ : ℂ)) = _
  rw [hdot_vw, hdot_ww, Complex.real_smul]
  have hcoeff : ((2 * (‖w‖ * Real.cos θ) / ‖w‖ ^ 2 : ℝ) : ℂ) * w = (2 * Real.cos θ : ℂ) * τ := by
    conv_lhs => arg 2; rw [hτ_eq]
    rw [← mul_assoc]
    congr 1
    push_cast
    have hwnC : (‖w‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hwn
    field_simp [hwnC]
  rw [hcoeff, exp_I_mul_ofReal, exp_I_mul_ofReal]
  simp only [Real.cos_neg, Real.sin_neg, Complex.ofReal_neg]
  ring

private lemma regularImpact_unitTangent_mul_exp (T : Table) (s θ : ℝ) (hsin : Real.sin θ ≠ 0) :
    RegularImpact T s (unitTangent T s * Complex.exp (Complex.I * (θ : ℂ))) := by
  refine ⟨?_, ?_⟩
  · rw [norm_mul, norm_unitTangent, one_mul, mul_comm, Complex.norm_exp_ofReal_mul_I]
  · set w := tangent T s
    have hwn : (‖w‖ : ℝ) ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
    have hw_eq : w = (‖w‖ : ℂ) * unitTangent T s := by
      simp only [unitTangent]; rw [mul_div_cancel₀ _ (Complex.ofReal_ne_zero.mpr hwn)]
    rw [dot_eq_re_mul_conj, quarterTurn, hw_eq, map_mul, map_mul, Complex.conj_I, Complex.conj_ofReal]
    have h1 : unitTangent T s * Complex.exp (Complex.I * (θ : ℂ)) *
        (-Complex.I * ((‖w‖ : ℂ) * starRingEnd ℂ (unitTangent T s))) =
        (‖w‖ : ℂ) * (unitTangent T s * starRingEnd ℂ (unitTangent T s)) *
          (-Complex.I * Complex.exp (Complex.I * (θ : ℂ))) := by ring
    rw [h1, unitTangent_mul_star, mul_one, exp_I_mul_ofReal]
    have h2 : ((‖w‖ : ℂ) * (-Complex.I * ((Real.cos θ : ℂ) + (Real.sin θ : ℂ) * Complex.I))).re =
        ‖w‖ * Real.sin θ := by
      simp only [Complex.mul_re, Complex.mul_im, Complex.add_re, Complex.add_im, Complex.neg_re,
        Complex.neg_im, Complex.ofReal_re, Complex.ofReal_im, Complex.I_re, Complex.I_im]
      ring
    rw [h2]
    exact mul_ne_zero hwn hsin

private lemma larmor_refl_all_angles (T : Table) (r : ℝ) (d : ℕ) (C : ℕ → ℕ → ℂ)
    (hRefl : ∀ s : ℝ, ∀ v : ℂ, RegularImpact T s v →
      larmorPolyEval d C (T.boundary s + Complex.I * (r : ℂ) * reflect T s v) =
      larmorPolyEval d C (T.boundary s + Complex.I * (r : ℂ) * v))
    (s θ : ℝ) :
    larmorPolyEval d C (T.boundary s + (r : ℂ) * (Complex.I * unitTangent T s) * Complex.exp (Complex.I * ((-θ : ℝ) : ℂ))) =
    larmorPolyEval d C (T.boundary s + (r : ℂ) * (Complex.I * unitTangent T s) * Complex.exp (Complex.I * (θ : ℂ))) := by
  let f : ℝ → ℂ := fun t =>
    larmorPolyEval d C (T.boundary s + (r : ℂ) * (Complex.I * unitTangent T s) * Complex.exp (Complex.I * ((-t : ℝ) : ℂ)))
  let g : ℝ → ℂ := fun t =>
    larmorPolyEval d C (T.boundary s + (r : ℂ) * (Complex.I * unitTangent T s) * Complex.exp (Complex.I * (t : ℂ)))
  have hcont_eval : Continuous (larmorPolyEval d C) := by
    unfold larmorPolyEval; fun_prop
  have hcf : Continuous f := hcont_eval.comp (by fun_prop)
  have hcg : Continuous g := hcont_eval.comp (by fun_prop)
  have heq_sin : ∀ t : ℝ, Real.sin t ≠ 0 → f t = g t := by
    intro t ht
    have hreg := regularImpact_unitTangent_mul_exp T s t ht
    have h := hRefl s _ hreg
    rw [reflect_unitTangent_mul_exp] at h
    convert h using 2 <;> ring
  have hdense : Dense {t : ℝ | Real.sin t ≠ 0} := by
    rw [dense_iff_closure_eq, Set.eq_univ_iff_forall]
    intro t
    rw [Metric.mem_closure_iff]
    intro ε hε
    by_cases ht : Real.sin t ≠ 0
    · exact ⟨t, ht, by simp [hε]⟩
    · have ht0 : Real.sin t = 0 := not_not.mp ht
      let δ := min (ε / 2) (Real.pi / 4)
      have hδ_pos : 0 < δ := lt_min (half_pos hε) (by positivity)
      have hδ_lt_pi : δ < Real.pi := (min_le_right _ _).trans_lt (by linarith [Real.pi_pos])
      refine ⟨t + δ, ?_, ?_⟩
      · change Real.sin (t + δ) ≠ 0
        rw [Real.sin_add, ht0, zero_mul, zero_add]
        have hcos : Real.cos t ≠ 0 := by
          intro hc; have := Real.sin_sq_add_cos_sq t; rw [ht0, hc] at this; norm_num at this
        exact mul_ne_zero hcos (Real.sin_pos_of_pos_of_lt_pi hδ_pos hδ_lt_pi).ne'
      · rw [Real.dist_eq]
        have : |t - (t + δ)| = δ := by rw [sub_add_cancel_left, abs_neg, abs_of_pos hδ_pos]
        rw [this]
        exact (min_le_left _ _).trans_lt (half_lt_self hε)
  exact congrFun (Continuous.ext_on hdense hcf hcg (fun t ht => heq_sin t ht)) θ

private lemma trigPoly_coeff_eq_zero (d : ℕ) (a : ℤ → ℂ)
    (h : ∀ θ : ℝ, ∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), a k * Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ)) = 0) :
    ∀ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), a k = 0 := by
  let P : Polynomial ℂ :=
    ∑ m ∈ Finset.range (2 * d + 1), Polynomial.C (a ((m : ℤ) - (d : ℤ))) * Polynomial.X ^ m
  have hP_eval : ∀ θ : ℝ, P.eval (Complex.exp (Complex.I * (θ : ℂ))) = 0 := by
    intro θ
    have hmul : Complex.exp (Complex.I * (d : ℂ) * (θ : ℂ)) *
        (∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), a k * Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ))) = 0 := by
      rw [h θ, mul_zero]
    rw [← hmul, Finset.mul_sum]
    simp only [P, Polynomial.eval_finsetSum, Polynomial.eval_mul, Polynomial.eval_C,
      Polynomial.eval_pow, Polynomial.eval_X]
    refine Finset.sum_bij (fun m _ => (m : ℤ) - (d : ℤ)) ?_ ?_ ?_ ?_
    · intro m hm; rw [Finset.mem_Icc]; have := Finset.mem_range.mp hm; omega
    · intro m₁ _ m₂ _ heq; omega
    · intro k hk; rw [Finset.mem_Icc] at hk
      exact ⟨(k + d).toNat, Finset.mem_range.mpr (by omega), by omega⟩
    · intro m _
      rw [← Complex.exp_nat_mul]
      have hexp : Complex.exp ((m : ℂ) * (Complex.I * (θ : ℂ))) =
          Complex.exp (Complex.I * (d : ℂ) * (θ : ℂ)) *
            Complex.exp (Complex.I * (((m : ℤ) - (d : ℤ) : ℤ) : ℂ) * (θ : ℂ)) := by
        rw [← Complex.exp_add]; congr 1; push_cast; ring
      rw [hexp]; ring
  have hP_zero : P = 0 := by
    by_contra hPne
    let θn : ℕ → ℝ := fun n => (1 : ℝ) / ((n : ℝ) + 1)
    have harg : ∀ n : ℕ, (Complex.exp (Complex.I * (θn n : ℂ))).arg = θn n := by
      intro n
      rw [mul_comm, Complex.arg_exp_mul_I]
      have hpos : 0 < θn n := by unfold θn; positivity
      have hle : θn n ≤ 1 := div_le_one_of_le₀ (by linarith) (by positivity)
      exact (toIocMod_eq_self Real.two_pi_pos).mpr ⟨by linarith [Real.pi_pos], by linarith [Real.pi_gt_three]⟩
    have hinf : Set.Infinite (Set.range fun n : ℕ => Complex.exp (Complex.I * (θn n : ℂ))) := by
      refine Set.infinite_range_of_injective fun n₁ n₂ heq => ?_
      have h12 : θn n₁ = θn n₂ := by rw [← harg n₁, ← harg n₂, heq]
      simp only [θn] at h12
      have hpos1 : (0 : ℝ) < (n₁ : ℝ) + 1 := by positivity
      have hpos2 : (0 : ℝ) < (n₂ : ℝ) + 1 := by positivity
      have : (n₁ : ℝ) + 1 = (n₂ : ℝ) + 1 := by field_simp [hpos1.ne', hpos2.ne'] at h12; linarith
      exact Nat.cast_injective (by linarith : (n₁ : ℝ) = (n₂ : ℝ))
    have hsub : Set.range (fun n : ℕ => Complex.exp (Complex.I * (θn n : ℂ))) ⊆
        (P.roots.toFinset : Set ℂ) := by
      rintro _ ⟨n, rfl⟩
      simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hPne, Polynomial.IsRoot]
      exact hP_eval (θn n)
    exact hinf ((Finset.finite_toSet _).subset hsub)
  intro k hk
  rw [Finset.mem_Icc] at hk
  let m : ℕ := (k + d).toNat
  have hm_lt : m < 2 * d + 1 := by omega
  have hm_eq : (m : ℤ) - (d : ℤ) = k := by omega
  have hc := congrArg (fun q : Polynomial ℂ => q.coeff m) hP_zero
  simp only [P, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul_X_pow, Polynomial.coeff_zero] at hc
  rw [Finset.sum_eq_single m] at hc
  · simpa [hm_eq] using hc
  · intro m' _ hm'm; simp [Ne.symm hm'm]
  · intro hnot; exact absurd (Finset.mem_range.mpr hm_lt) hnot

/-! ### Fourier modes `d` and `d - 1` of the Larmor polynomial -/

private lemma fourier_modes_d_and_dm1
    (r : ℝ) (hr : 0 < r) (d : ℕ) (hd : 1 ≤ d) (C : ℕ → ℕ → ℂ)
    (hHerm : ∀ p q, C q p = starRingEnd ℂ (C p q))
    (z u : ℂ) (hu : u * starRingEnd ℂ u = 1)
    (hEven : ∀ θ : ℝ,
      larmorPolyEval d C (z + (r : ℂ) * u * Complex.exp (Complex.I * ((-θ : ℝ) : ℂ))) =
      larmorPolyEval d C (z + (r : ℂ) * u * Complex.exp (Complex.I * (θ : ℂ)))) :
    let Q : Polynomial ℂ := ∑ q ∈ Finset.range (d + 1), Polynomial.C (C q d) * Polynomial.X ^ q
    let R : Polynomial ℂ := ∑ q ∈ Finset.range (d + 1), Polynomial.C (C q (d - 1)) * Polynomial.X ^ q
    let S : Polynomial ℂ := R + Polynomial.C ((r : ℂ) ^ 2) * Q.derivative
    (u ^ d * starRingEnd ℂ (Q.eval z) = (starRingEnd ℂ u) ^ d * Q.eval z) ∧
    (u ^ (d - 1) * ((d : ℂ) * z * starRingEnd ℂ (Q.eval z) + starRingEnd ℂ (S.eval z)) =
      (starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ z * Q.eval z + S.eval z)) := by
  intro Q R S
  let term : ℕ → ℕ → ℕ → ℕ → ℂ := fun p q a b =>
    C p q * (p.choose a : ℂ) * (q.choose b : ℂ) *
      z ^ (p - a) * (starRingEnd ℂ z) ^ (q - b) *
      (r : ℂ) ^ (a + b) * u ^ a * (starRingEnd ℂ u) ^ b
  let A : ℤ → ℂ := fun k =>
    ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1),
      ∑ a ∈ Finset.range (p + 1), ∑ b ∈ Finset.range (q + 1),
        if (a : ℤ) - (b : ℤ) = k then term p q a b else 0
  have hexpand : ∀ θ : ℝ,
      larmorPolyEval d C (z + (r : ℂ) * u * Complex.exp (Complex.I * (θ : ℂ))) =
      ∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), A k * Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ)) := by
    intro θ
    set E := Complex.exp (Complex.I * (θ : ℂ))
    have hE_conj : starRingEnd ℂ E = Complex.exp (-(Complex.I * (θ : ℂ))) := by
      simp only [E]
      rw [← Complex.exp_conj, map_mul, Complex.conj_I, Complex.conj_ofReal, neg_mul]
    have hE_pow : ∀ (a b : ℕ), E ^ a * (starRingEnd ℂ E) ^ b =
        Complex.exp (Complex.I * (((a : ℤ) - (b : ℤ)) : ℂ) * (θ : ℂ)) := by
      intro a b
      rw [hE_conj, ← Complex.exp_nat_mul, ← Complex.exp_nat_mul, ← Complex.exp_add]
      congr 1; push_cast; ring
    have hstep1 : larmorPolyEval d C (z + (r : ℂ) * u * E) =
        ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1),
          ∑ a ∈ Finset.range (p + 1), ∑ b ∈ Finset.range (q + 1),
            term p q a b * Complex.exp (Complex.I * (((a : ℤ) - (b : ℤ)) : ℂ) * (θ : ℂ)) := by
      unfold larmorPolyEval
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      have hconj : starRingEnd ℂ ((r : ℂ) * u * E + z) =
          (r : ℂ) * starRingEnd ℂ u * starRingEnd ℂ E + starRingEnd ℂ z := by
        simp only [map_add, map_mul, Complex.conj_ofReal]
      rw [add_comm z, add_pow, hconj, add_pow]
      rw [Finset.mul_sum (s := Finset.range (p + 1)), Finset.sum_mul]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun b _ => ?_
      simp only [term]
      rw [mul_pow, mul_pow, mul_pow, mul_pow, pow_add, ← hE_pow a b]
      ring
    rw [hstep1]
    symm
    simp only [A, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun p hp => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun q hq => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a ha => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b hb => ?_
    have hap : a ≤ d := by have := Finset.mem_range.mp hp; have := Finset.mem_range.mp ha; omega
    have hbq : b ≤ d := by have := Finset.mem_range.mp hq; have := Finset.mem_range.mp hb; omega
    rw [Finset.sum_eq_single ((a : ℤ) - (b : ℤ))]
    · simp
    · intro k _ hkne; simp [Ne.symm hkne]
    · intro hnot; exact absurd (Finset.mem_Icc.mpr (by omega)) hnot
  have hA_even : ∀ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), A k = A (-k) := by
    have hzero : ∀ θ : ℝ,
        ∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), (A (-k) - A k) * Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ)) = 0 := by
      intro θ
      have h1 := hEven θ
      rw [hexpand (-θ), hexpand θ] at h1
      have hneg : (∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), A k * Complex.exp (Complex.I * (k : ℂ) * ((-θ : ℝ) : ℂ))) =
          ∑ k ∈ Finset.Icc (-(d : ℤ)) (d : ℤ), A (-k) * Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ)) := by
        refine Finset.sum_bij (fun k _ => -k) ?_ ?_ ?_ ?_
        · intro k hk; rw [Finset.mem_Icc] at hk ⊢; omega
        · intro k₁ _ k₂ _ heq; omega
        · intro k hk; exact ⟨-k, Finset.mem_Icc.mpr (by rw [Finset.mem_Icc] at hk; omega), neg_neg k⟩
        · intro k _; simp only [neg_neg]; congr 2; push_cast; ring
      rw [hneg] at h1
      simp only [sub_mul, Finset.sum_sub_distrib, h1, sub_self]
    have hcoeff := trigPoly_coeff_eq_zero d (fun k => A (-k) - A k) hzero
    intro k hk
    exact (sub_eq_zero.mp (hcoeff k hk)).symm
  have hA_conj : ∀ k : ℤ, A (-k) = starRingEnd ℂ (A k) := by
    intro k
    simp only [A, map_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    by_cases hab : (a : ℤ) - (b : ℤ) = k
    · have hba : (b : ℤ) - (a : ℤ) = -k := by omega
      rw [if_pos hba, if_pos hab]
      simp only [term, map_mul, map_pow, map_natCast, Complex.conj_ofReal, starRingEnd_self_apply, hHerm p q]
      rw [add_comm b a]; ring
    · have hba : ¬ ((b : ℤ) - (a : ℤ) = -k) := by omega
      rw [if_neg hba, if_neg hab, map_zero]
  have hQ_star : starRingEnd ℂ (Q.eval z) = ∑ q ∈ Finset.range (d + 1), C d q * (starRingEnd ℂ z) ^ q := by
    simp only [Q, Polynomial.eval_finsetSum, Polynomial.eval_mul, Polynomial.eval_C,
      Polynomial.eval_pow, Polynomial.eval_X, map_sum, map_mul, map_pow]
    refine Finset.sum_congr rfl fun q _ => by rw [← hHerm q d]
  have hR_star : starRingEnd ℂ (R.eval z) = ∑ q ∈ Finset.range (d + 1), C (d - 1) q * (starRingEnd ℂ z) ^ q := by
    simp only [R, Polynomial.eval_finsetSum, Polynomial.eval_mul, Polynomial.eval_C,
      Polynomial.eval_pow, Polynomial.eval_X, map_sum, map_mul, map_pow]
    refine Finset.sum_congr rfl fun q _ => by rw [← hHerm q (d - 1)]
  have hQ'_star : starRingEnd ℂ (Q.derivative.eval z) =
      ∑ q ∈ Finset.range (d + 1), (q : ℂ) * C d q * (starRingEnd ℂ z) ^ (q - 1) := by
    simp only [Q, map_sum, Polynomial.derivative_C_mul_X_pow, Polynomial.eval_finsetSum,
      Polynomial.eval_mul, Polynomial.eval_C, Polynomial.eval_pow, Polynomial.eval_X,
      Polynomial.eval_natCast, map_mul, map_pow, map_natCast]
    refine Finset.sum_congr rfl fun q _ => by rw [← hHerm q d]; ring
  have hAd : A (d : ℤ) = (r : ℂ) ^ d * u ^ d * starRingEnd ℂ (Q.eval z) := by
    simp only [A]
    rw [Finset.sum_eq_single d]
    · rw [hQ_star, Finset.mul_sum]
      refine Finset.sum_congr rfl fun q hq => ?_
      rw [Finset.sum_eq_single d]
      · rw [Finset.sum_eq_single 0]
        · simp only [term, Nat.cast_zero, sub_zero, ↓reduceIte, Nat.choose_self, Nat.choose_zero_right,
            Nat.cast_one, Nat.sub_self, pow_zero, Nat.sub_zero, add_zero]
          ring
        · intro b _ hb0; rw [if_neg (by omega)]
        · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.succ_pos q)) hnot
      · intro a ha had
        refine Finset.sum_eq_zero fun b _ => ?_
        have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
    · intro p hp hpd
      refine Finset.sum_eq_zero fun q _ => Finset.sum_eq_zero fun a ha => Finset.sum_eq_zero fun b _ => ?_
      have := Finset.mem_range.mp hp; have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
    · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
  have hAdm1 : A ((d : ℤ) - 1) =
      (r : ℂ) ^ (d - 1) * u ^ (d - 1) * ((d : ℂ) * z * starRingEnd ℂ (Q.eval z) + starRingEnd ℂ (S.eval z)) := by
    have hS_star : starRingEnd ℂ (S.eval z) = starRingEnd ℂ (R.eval z) + (r : ℂ) ^ 2 * starRingEnd ℂ (Q.derivative.eval z) := by
      simp only [S, Polynomial.eval_add, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_C,
        map_add, map_mul, map_pow, Complex.conj_ofReal]
    rw [hS_star, hQ_star, hR_star, hQ'_star]
    have hsplit_p : A ((d : ℤ) - 1) =
        (∑ q ∈ Finset.range (d + 1), ∑ a ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (q + 1),
          if (a : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term d q a b else 0) +
        (∑ q ∈ Finset.range (d + 1), ∑ a ∈ Finset.range (d - 1 + 1), ∑ b ∈ Finset.range (q + 1),
          if (a : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term (d - 1) q a b else 0) := by
      simp only [A]
      rw [Finset.sum_range_succ, add_comm]
      congr 1
      rw [Finset.sum_eq_single (d - 1)]
      · intro p hp hpne
        refine Finset.sum_eq_zero fun q _ => Finset.sum_eq_zero fun a ha => Finset.sum_eq_zero fun b _ => ?_
        have := Finset.mem_range.mp hp; have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (by omega)) hnot
    rw [hsplit_p]
    have hT1 : (∑ q ∈ Finset.range (d + 1), ∑ a ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (q + 1),
          if (a : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term d q a b else 0) =
        ∑ q ∈ Finset.range (d + 1),
          ((r : ℂ) ^ (d - 1) * u ^ (d - 1) * ((d : ℂ) * z * (C d q * (starRingEnd ℂ z) ^ q)) +
           (r : ℂ) ^ (d - 1) * u ^ (d - 1) * ((r : ℂ) ^ 2 * ((q : ℂ) * C d q * (starRingEnd ℂ z) ^ (q - 1)))) := by
      refine Finset.sum_congr rfl fun q hq => ?_
      rw [Finset.sum_range_succ, add_comm]
      have ha_dm1 : (∑ a ∈ Finset.range d, ∑ b ∈ Finset.range (q + 1),
          if (a : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term d q a b else 0) =
          (r : ℂ) ^ (d - 1) * u ^ (d - 1) * ((d : ℂ) * z * (C d q * (starRingEnd ℂ z) ^ q)) := by
        rw [Finset.sum_eq_single (d - 1)]
        · rw [Finset.sum_eq_single 0]
          · have hch : d.choose (d - 1) = d := by
              rw [← Nat.choose_symm (by omega : d - 1 ≤ d), show d - (d - 1) = 1 by omega, Nat.choose_one_right]
            have hsub1 : d - (d - 1) = 1 := by omega
            have hite : ((d - 1 : ℕ) : ℤ) - ((0 : ℕ) : ℤ) = (d : ℤ) - 1 := by omega
            rw [if_pos hite]; simp only [term, hch, hsub1, Nat.choose_zero_right, Nat.sub_zero, add_zero,
              pow_one, pow_zero, Nat.cast_one, mul_one]; ring
          · intro b _ hb0; rw [if_neg (by omega)]
          · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.succ_pos q)) hnot
        · intro a ha hane
          refine Finset.sum_eq_zero fun b _ => ?_
          have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
        · intro hnot; exact absurd (Finset.mem_range.mpr (by omega)) hnot
      have ha_d : (∑ b ∈ Finset.range (q + 1),
          if (d : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term d q d b else 0) =
          (r : ℂ) ^ (d - 1) * u ^ (d - 1) * ((r : ℂ) ^ 2 * ((q : ℂ) * C d q * (starRingEnd ℂ z) ^ (q - 1))) := by
        cases q with
        | zero =>
          have hne : (d : ℤ) ≠ (d : ℤ) - 1 := by omega
          simp [hne]
        | succ q' =>
          rw [Finset.sum_eq_single 1]
          · have hite : (d : ℤ) - ((1 : ℕ) : ℤ) = (d : ℤ) - 1 := rfl
            rw [if_pos hite]
            have hu_red : u ^ d * starRingEnd ℂ u = u ^ (d - 1) := by
              have hpow : u ^ d = u ^ (d - 1) * u := by rw [← pow_succ, Nat.sub_add_cancel hd]
              rw [hpow, mul_assoc, hu, mul_one]
            have hr_red : (r : ℂ) ^ (d + 1) = (r : ℂ) ^ (d - 1) * (r : ℂ) ^ 2 := by
              rw [← pow_add]; congr 1; omega
            simp only [term, Nat.choose_self, Nat.choose_one_right, Nat.sub_self, pow_zero, pow_one,
              Nat.cast_one, mul_one, hr_red]
            calc C d (q' + 1) * ((q' + 1 : ℕ) : ℂ) * (starRingEnd ℂ z) ^ (q' + 1 - 1) *
                  ((r : ℂ) ^ (d - 1) * (r : ℂ) ^ 2) * u ^ d * starRingEnd ℂ u
                = C d (q' + 1) * ((q' + 1 : ℕ) : ℂ) * (starRingEnd ℂ z) ^ (q' + 1 - 1) *
                  ((r : ℂ) ^ (d - 1) * (r : ℂ) ^ 2) * (u ^ d * starRingEnd ℂ u) := by ring
              _ = _ := by rw [hu_red]; ring
          · intro b _ hb1; rw [if_neg (by omega)]
          · intro hnot; exact absurd (Finset.mem_range.mpr (by omega)) hnot
      rw [ha_dm1, ha_d, add_comm]
    have hT2 : (∑ q ∈ Finset.range (d + 1), ∑ a ∈ Finset.range (d - 1 + 1), ∑ b ∈ Finset.range (q + 1),
          if (a : ℤ) - (b : ℤ) = (d : ℤ) - 1 then term (d - 1) q a b else 0) =
        ∑ q ∈ Finset.range (d + 1),
          (r : ℂ) ^ (d - 1) * u ^ (d - 1) * (C (d - 1) q * (starRingEnd ℂ z) ^ q) := by
      refine Finset.sum_congr rfl fun q _ => ?_
      rw [Finset.sum_eq_single (d - 1)]
      · rw [Finset.sum_eq_single 0]
        · have hite : ((d - 1 : ℕ) : ℤ) - ((0 : ℕ) : ℤ) = (d : ℤ) - 1 := by omega
          rw [if_pos hite]; simp only [term, Nat.choose_self, Nat.choose_zero_right, Nat.sub_self,
            Nat.sub_zero, add_zero, pow_zero, Nat.cast_one, mul_one]; ring
        · intro b _ hb0; rw [if_neg (by omega)]
        · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.succ_pos q)) hnot
      · intro a ha hane
        refine Finset.sum_eq_zero fun b _ => ?_
        have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self _)) hnot
    rw [hT1, hT2, Finset.sum_add_distrib]
    simp only [← Finset.mul_sum]
    ring
  have hrC : (r : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hr.ne'
  refine ⟨?_, ?_⟩
  · have h1 : A (d : ℤ) = starRingEnd ℂ (A (d : ℤ)) := by
      rw [← hA_conj]; exact hA_even (d : ℤ) (Finset.mem_Icc.mpr (by omega))
    rw [hAd, map_mul, map_mul, map_pow, map_pow, Complex.conj_ofReal, starRingEnd_self_apply] at h1
    exact mul_left_cancel₀ (pow_ne_zero d hrC) (by linear_combination h1)
  · have h2 : A ((d : ℤ) - 1) = starRingEnd ℂ (A ((d : ℤ) - 1)) := by
      rw [← hA_conj]; exact hA_even ((d : ℤ) - 1) (Finset.mem_Icc.mpr (by omega))
    rw [hAdm1, map_mul, map_mul, map_pow, map_pow, Complex.conj_ofReal, map_add, map_mul, map_mul,
      map_natCast, starRingEnd_self_apply, starRingEnd_self_apply] at h2
    exact mul_left_cancel₀ (pow_ne_zero (d - 1) hrC) (by linear_combination h2)

/-! ### Translation & Rescaling of Table -/

private def translateTable (T : Table) (c₀ : ℂ) : Table where
  interior := (· - c₀) '' T.interior
  isOpen_interior := by
    have h : (· - c₀) '' T.interior = (· + c₀) ⁻¹' T.interior := by
      ext z; simp [sub_eq_iff_eq_add]
    rw [h]; exact T.isOpen_interior.preimage (continuous_id.add continuous_const)
  isBounded_interior := by
    obtain ⟨R, hR⟩ := T.isBounded_interior.subset_closedBall 0
    refine Metric.isBounded_iff_subset_closedBall 0 |>.mpr ⟨R + ‖c₀‖, ?_⟩
    rintro _ ⟨z, hz, rfl⟩
    simp only [Metric.mem_closedBall, dist_zero_right] at hR ⊢
    have hzR : ‖z‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hR hz
    calc ‖z - c₀‖ ≤ ‖z‖ + ‖c₀‖ := norm_sub_le z c₀
      _ ≤ R + ‖c₀‖ := by linarith
  isConnected_interior := T.isConnected_interior.image _ (continuous_id.sub continuous_const).continuousOn
  boundary := fun s => T.boundary s - c₀
  boundary_periodic := fun s => by simp [T.boundary_periodic s]
  boundary_simple := fun s₁ hs₁ s₂ hs₂ heq =>
    T.boundary_simple hs₁ hs₂ (sub_left_inj.mp heq)
  boundary_smooth := T.boundary_smooth.sub contDiff_const
  boundary_regular := fun s => by
    have hd : deriv (fun t => T.boundary t - c₀) s = deriv T.boundary s :=
      deriv_sub_const c₀
    rw [hd]; exact T.boundary_regular s
  boundary_image := by
    let e := Homeomorph.subRight c₀
    have h1 : frontier (e '' T.interior) = e '' frontier T.interior := (e.image_frontier T.interior).symm
    change Set.range (fun s => e (T.boundary s)) = frontier (e '' T.interior)
    rw [h1, ← T.boundary_image, ← Set.range_comp]; rfl

private lemma translateTable_tangent (T : Table) (c₀ : ℂ) (s : ℝ) :
    tangent (translateTable T c₀) s = tangent T s := deriv_sub_const c₀

private lemma translateTable_unitTangent (T : Table) (c₀ : ℂ) (s : ℝ) :
    unitTangent (translateTable T c₀) s = unitTangent T s := by
  simp [unitTangent, translateTable_tangent]

private lemma translateTable_normalVec (T : Table) (c₀ : ℂ) (σ s : ℝ) :
    normalVec (translateTable T c₀) σ s = normalVec T σ s := by
  simp [normalVec, translateTable_unitTangent]

private lemma translateTable_circular_iff (T : Table) (c₀ : ℂ) :
    Circular (translateTable T c₀) ↔ Circular T := by
  constructor
  · rintro ⟨c, R, hR, hrange⟩
    refine ⟨c + c₀, R, hR, ?_⟩
    ext z
    simp only [Set.mem_range, Metric.mem_sphere, dist_eq_norm] at hrange ⊢
    have hmem : z - c₀ ∈ Metric.sphere c R ↔ ∃ s, T.boundary s - c₀ = z - c₀ := by
      rw [← hrange]; rfl
    simp only [Metric.mem_sphere, dist_eq_norm, sub_left_inj] at hmem
    have hnorm : ‖z - (c + c₀)‖ = ‖z - c₀ - c‖ := by congr 1; ring
    rw [hnorm]; exact hmem.symm
  · rintro ⟨c, R, hR, hrange⟩
    refine ⟨c - c₀, R, hR, ?_⟩
    ext z
    simp only [translateTable, Set.mem_range, Metric.mem_sphere, dist_eq_norm]
    have hmem : z + c₀ ∈ Metric.sphere c R ↔ ∃ s, T.boundary s = z + c₀ := by
      rw [← hrange]; rfl
    simp only [Metric.mem_sphere, dist_eq_norm] at hmem
    have hnorm : ‖z - (c - c₀)‖ = ‖z + c₀ - c‖ := by congr 1; ring
    rw [hnorm, hmem]
    constructor <;> (rintro ⟨s, hs⟩; exact ⟨s, by linear_combination hs⟩)

private lemma boundary_notMem_interior (T : Table) (s : ℝ) : T.boundary s ∉ T.interior := by
  intro hin
  have hfr : T.boundary s ∈ frontier T.interior := by rw [← T.boundary_image]; exact ⟨s, rfl⟩
  exact hfr.2 (T.isOpen_interior.interior_eq.symm ▸ hin)

/-! ### Circle Case (`Q = X ^ d`) -/

private lemma circle_of_Q_eq_X_pow
    (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1)
    (h0_in : (0 : ℂ) ∈ T.interior)
    (hWind0 : (∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - 0)).im) = 2 * Real.pi * σ)
    (d : ℕ) (hd : 1 ≤ d)
    (hModeD : ∀ s : ℝ,
      (Complex.I * unitTangent T s) ^ d * starRingEnd ℂ ((T.boundary s) ^ d) =
      (starRingEnd ℂ (Complex.I * unitTangent T s)) ^ d * (T.boundary s) ^ d) :
    Circular T := by
  have hγ_ne : ∀ s : ℝ, T.boundary s ≠ 0 := fun s h0 =>
    boundary_notMem_interior T s (h0.symm ▸ h0_in)
  let u : ℝ → ℂ := fun s => Complex.I * unitTangent T s
  let g : ℝ → ℂ := fun s => starRingEnd ℂ (u s) * T.boundary s / (‖T.boundary s‖ : ℂ)
  have hg_pow : ∀ s, g s ^ (2 * d) = 1 := by
    intro s
    have hγn : (‖T.boundary s‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (hγ_ne s))
    have h1 := hModeD s
    have hmul : (starRingEnd ℂ (u s) * T.boundary s) ^ (2 * d) =
        ((starRingEnd ℂ (u s)) ^ d * (T.boundary s) ^ d) * ((starRingEnd ℂ (u s)) ^ d * (T.boundary s) ^ d) := by
      rw [two_mul, pow_add, mul_pow]
    rw [show g s ^ (2 * d) = (starRingEnd ℂ (u s) * T.boundary s) ^ (2 * d) / (‖T.boundary s‖ : ℂ) ^ (2 * d) from
      div_pow _ _ _]
    rw [hmul]
    nth_rw 1 [← h1]
    have hprod : ((u s) ^ d * starRingEnd ℂ (T.boundary s ^ d)) *
        ((starRingEnd ℂ (u s)) ^ d * T.boundary s ^ d) = (‖T.boundary s‖ : ℂ) ^ (2 * d) := by
      have hcu : u s * starRingEnd ℂ (u s) = 1 := normal_mul_star T s
      have hcγ : T.boundary s * starRingEnd ℂ (T.boundary s) = (‖T.boundary s‖ : ℂ) ^ 2 := by
        rw [Complex.mul_conj, Complex.normSq_eq_norm_sq]; push_cast; rfl
      calc ((u s) ^ d * starRingEnd ℂ (T.boundary s ^ d)) * ((starRingEnd ℂ (u s)) ^ d * T.boundary s ^ d)
          = (u s * starRingEnd ℂ (u s)) ^ d * (T.boundary s * starRingEnd ℂ (T.boundary s)) ^ d := by
            rw [map_pow]; ring
        _ = 1 ^ d * ((‖T.boundary s‖ : ℂ) ^ 2) ^ d := by rw [hcu, hcγ]
        _ = (‖T.boundary s‖ : ℂ) ^ (2 * d) := by rw [one_pow, one_mul, ← pow_mul]
    rw [hprod, div_self (pow_ne_zero _ hγn)]
  have hg_cont : Continuous g := by
    have hτ_cont : Continuous (unitTangent T) := by
      unfold unitTangent tangent
      exact Continuous.div (T.boundary_smooth.continuous_deriv (by simp))
        (Complex.continuous_ofReal.comp (continuous_norm.comp (T.boundary_smooth.continuous_deriv (by simp))))
        (fun s => Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (T.boundary_regular s)))
    have hu_cont : Continuous u := continuous_const.mul hτ_cont
    exact Continuous.div ((Complex.continuous_conj.comp hu_cont).mul T.boundary_smooth.continuous)
      (Complex.continuous_ofReal.comp (continuous_norm.comp T.boundary_smooth.continuous))
      (fun s => Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (hγ_ne s)))
  have hg_const : ∀ s : ℝ, g s = g 0 := by
    let F : Set ℂ := {ζ : ℂ | ζ ^ (2 * d) = 1}
    have hF_fin : F.Finite := by
      let P : Polynomial ℂ := Polynomial.X ^ (2 * d) - 1
      have hPne : P ≠ 0 := by
        intro h0
        have hc := congrArg (fun q : Polynomial ℂ => q.coeff (2 * d)) h0
        simp [P, Polynomial.coeff_X_pow, Polynomial.coeff_one, show 2 * d ≠ 0 by omega] at hc
      refine (Finset.finite_toSet P.roots.toFinset).subset fun ζ hζ => ?_
      simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hPne, Polynomial.IsRoot, P,
        Polynomial.eval_sub, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_one]
      exact sub_eq_zero.mpr hζ
    have hpre_open : ∀ c ∈ F, IsOpen (g ⁻¹' {c}) := by
      intro c _
      have hcompl : g ⁻¹' {c} = (g ⁻¹' (F \ {c}))ᶜ := by
        ext s; simp only [Set.mem_preimage, Set.mem_singleton_iff, Set.mem_compl_iff, Set.mem_diff]
        constructor
        · rintro rfl ⟨_, hne⟩; exact hne rfl
        · intro h; by_contra hne; exact h ⟨hg_pow s, hne⟩
      rw [hcompl]
      exact ((hF_fin.diff).isClosed.preimage hg_cont).isOpen_compl
    have hclopen : IsClopen (g ⁻¹' {g 0}) :=
      ⟨isClosed_singleton.preimage hg_cont, hpre_open (g 0) (hg_pow 0)⟩
    have huniv : g ⁻¹' {g 0} = Set.univ :=
      (isClopen_iff.mp hclopen).resolve_left (Set.nonempty_iff_ne_empty.mp ⟨0, rfl⟩)
    intro s
    have hmem : s ∈ g ⁻¹' {g 0} := by rw [huniv]; trivial
    exact hmem
  have hnorm_sq_deriv : ∀ s : ℝ,
      HasDerivAt (fun t => ‖T.boundary t‖ ^ 2) (2 * dot (T.boundary s) (tangent T s)) s := by
    intro s
    have hγd : HasDerivAt T.boundary (tangent T s) s :=
      (T.boundary_smooth.differentiable (by simp) s).hasDerivAt
    have hre : HasDerivAt (fun t => (T.boundary t).re) (tangent T s).re s :=
      Complex.reCLM.hasFDerivAt.comp_hasDerivAt s hγd
    have him : HasDerivAt (fun t => (T.boundary t).im) (tangent T s).im s :=
      Complex.imCLM.hasFDerivAt.comp_hasDerivAt s hγd
    have heq : (fun t => ‖T.boundary t‖ ^ 2) = fun t => (T.boundary t).re ^ 2 + (T.boundary t).im ^ 2 := by
      ext t; rw [← Complex.normSq_eq_norm_sq, Complex.normSq_apply]; ring
    rw [heq]
    convert (hre.pow 2).add (him.pow 2) using 1
    simp [dot]; ring
  obtain ⟨s₀, _, hs₀_max⟩ := isCompact_Icc.exists_isMaxOn (Set.nonempty_Icc.mpr (by norm_num : (0 : ℝ) ≤ 1))
    ((continuous_norm.comp T.boundary_smooth.continuous).pow 2).continuousOn
  have hs₀_global : IsMaxOn (fun t => ‖T.boundary t‖ ^ 2) Set.univ s₀ := by
    intro t _
    let frac := t - ⌊t⌋
    have hfrac : frac ∈ Set.Icc (0 : ℝ) 1 := ⟨Int.fract_nonneg t, le_of_lt (Int.fract_lt_one t)⟩
    have hper : T.boundary t = T.boundary frac := by
      have ht : t = frac + (⌊t⌋ : ℝ) * 1 := by simp [frac]
      conv_lhs => rw [ht]
      exact T.boundary_periodic.int_mul ⌊t⌋ frac
    change ‖T.boundary t‖ ^ 2 ≤ ‖T.boundary s₀‖ ^ 2
    rw [hper]; exact hs₀_max hfrac
  have hdot0 : dot (T.boundary s₀) (tangent T s₀) = 0 := by
    have h0 := (hs₀_global.isLocalMax Filter.univ_mem).hasDerivAt_eq_zero (hnorm_sq_deriv s₀)
    linarith
  have hg_im_formula : ∀ s : ℝ,
      (g s).im = -(dot (T.boundary s) (tangent T s) / (‖tangent T s‖ * ‖T.boundary s‖)) := by
    intro s
    simp only [g, u, unitTangent, map_mul, map_div₀, Complex.conj_I, Complex.conj_ofReal]
    have h1 : -Complex.I * (starRingEnd ℂ (tangent T s) / (‖tangent T s‖ : ℂ)) * T.boundary s /
        (‖T.boundary s‖ : ℂ) =
        (-Complex.I * (T.boundary s * starRingEnd ℂ (tangent T s))) /
          ((‖tangent T s‖ * ‖T.boundary s‖ : ℝ) : ℂ) := by
      push_cast; ring
    rw [h1, Complex.div_ofReal_im]
    simp only [Complex.mul_im, Complex.neg_re, Complex.neg_im, Complex.I_re, Complex.I_im,
      zero_mul, neg_zero, mul_zero, zero_add, neg_one_mul, add_zero, dot_eq_re_mul_conj, neg_div]
  have hg_im0 : (g s₀).im = 0 := by rw [hg_im_formula s₀, hdot0, zero_div, neg_zero]
  have hnorm_const : ∀ s : ℝ, ‖T.boundary s‖ = ‖T.boundary 0‖ := by
    have hderiv0 : ∀ s : ℝ, deriv (fun t => ‖T.boundary t‖ ^ 2) s = 0 := by
      intro s
      rw [(hnorm_sq_deriv s).deriv]
      have hgim : (g s).im = 0 := by rw [hg_const s, ← hg_const s₀, hg_im0]
      have hwn : ‖tangent T s‖ ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
      have hγn : ‖T.boundary s‖ ≠ 0 := norm_ne_zero_iff.mpr (hγ_ne s)
      rw [hg_im_formula s, neg_eq_zero, div_eq_zero_iff] at hgim
      rw [hgim.resolve_right (mul_ne_zero hwn hγn), mul_zero]
    have hsq := is_const_of_deriv_eq_zero (fun s => (hnorm_sq_deriv s).differentiableAt) hderiv0
    intro s
    have h := hsq s 0
    nlinarith [norm_nonneg (T.boundary s), norm_nonneg (T.boundary 0)]
  let R₀ : ℝ := ‖T.boundary 0‖
  have hR₀_pos : 0 < R₀ := norm_pos_iff.mpr (hγ_ne 0)
  refine ⟨0, R₀, hR₀_pos, ?_⟩
  ext p
  constructor
  · rintro ⟨s, rfl⟩; simp [Metric.mem_sphere, dist_eq_norm, hnorm_const s, R₀]
  · intro hp
    by_contra hnot
    have hp_norm : ‖p‖ = R₀ := by simpa [Metric.mem_sphere, dist_eq_norm] using hp
    have hp_ne : p ≠ 0 := norm_ne_zero_iff.mp (hp_norm ▸ hR₀_pos.ne')
    have hslit : ∀ s : ℝ, -(T.boundary s) / p ∈ Complex.slitPlane := by
      intro s
      rw [Complex.mem_slitPlane_iff]
      by_contra hnot_slit
      have hre : (-(T.boundary s) / p).re ≤ 0 := le_of_not_gt (fun h => hnot_slit (Or.inl h))
      have him : (-(T.boundary s) / p).im = 0 := not_not.mp (fun h => hnot_slit (Or.inr h))
      have hnorm1 : ‖-(T.boundary s) / p‖ = 1 := by
        rw [norm_div, norm_neg, hnorm_const s, hp_norm, div_self hR₀_pos.ne']
      have heq_neg1 : -(T.boundary s) / p = -1 := by
        apply Complex.ext
        · have hre_sq : (-(T.boundary s) / p).re ^ 2 = 1 := by
            have hns := Complex.normSq_eq_norm_sq (-(T.boundary s) / p)
            rw [hnorm1, one_pow, Complex.normSq_apply, him, mul_zero, add_zero] at hns
            nlinarith
          simp only [Complex.neg_re, Complex.one_re]
          nlinarith
        · simp [him]
      have hps : T.boundary s = p := by
        have := (div_eq_iff hp_ne).mp heq_neg1
        linear_combination -this
      exact hnot ⟨s, hps⟩
    have hderiv_φ : ∀ s : ℝ,
        HasDerivAt (fun t => (Complex.log (-(T.boundary t) / p)).im)
          ((deriv T.boundary s / T.boundary s).im) s := by
      intro s
      have hγd : HasDerivAt T.boundary (deriv T.boundary s) s :=
        (T.boundary_smooth.differentiable (by simp) s).hasDerivAt
      have hq : HasDerivAt (fun t => -(T.boundary t) / p) (-(deriv T.boundary s) / p) s :=
        (hγd.neg).div_const p
      have hlog : HasDerivAt (fun t => Complex.log (-(T.boundary t) / p))
          ((-(deriv T.boundary s) / p) / (-(T.boundary s) / p)) s :=
        hq.clog_real (hslit s)
      have hsimp : (-(deriv T.boundary s) / p) / (-(T.boundary s) / p) = deriv T.boundary s / T.boundary s := by
        field_simp [hp_ne, hγ_ne s]
      rw [hsimp] at hlog
      exact Complex.imCLM.hasFDerivAt.comp_hasDerivAt s hlog
    have hint : IntervalIntegrable (fun s => (deriv T.boundary s / T.boundary s).im) MeasureTheory.volume 0 1 := by
      refine Continuous.intervalIntegrable ?_ 0 1
      exact Complex.continuous_im.comp (Continuous.div (T.boundary_smooth.continuous_deriv (by simp))
        T.boundary_smooth.continuous hγ_ne)
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hderiv_φ s) hint
    have hper : T.boundary 1 = T.boundary 0 := by simpa using T.boundary_periodic 0
    rw [hper, sub_self] at hftc
    simp only [sub_zero] at hWind0
    rw [hftc] at hWind0
    rcases hσ with rfl | rfl <;> linarith [Real.pi_pos]

/-! ### `MvPolynomial (Fin 2) ℂ ≃ₐ[ℂ] Polynomial (Polynomial ℂ)` and 20-line proof of `H ≠ 0`! -/

private def mvToPolyPoly : MvPolynomial (Fin 2) ℂ ≃ₐ[ℂ] Polynomial (Polynomial ℂ) :=
  (MvPolynomial.renameEquiv ℂ (Equiv.swap (0 : Fin 2) 1)).trans
    ((MvPolynomial.finSuccEquiv ℂ 1).trans
      (Polynomial.mapAlgEquiv (MvPolynomial.uniqueAlgEquiv ℂ (Fin 1))))

private lemma mvToPolyPoly_X0 : mvToPolyPoly (MvPolynomial.X 0) = Polynomial.C Polynomial.X := by
  simp only [mvToPolyPoly, AlgEquiv.trans_apply, MvPolynomial.renameEquiv_apply, MvPolynomial.rename_X,
    Equiv.swap_apply_left]
  change (MvPolynomial.finSuccEquiv ℂ 1 (MvPolynomial.X (Fin.succ (0 : Fin 1)))).map
    (MvPolynomial.uniqueAlgEquiv ℂ (Fin 1)).toRingHom = _
  rw [MvPolynomial.finSuccEquiv_X_succ, Polynomial.map_C]
  simp

private lemma mvToPolyPoly_X1 : mvToPolyPoly (MvPolynomial.X 1) = Polynomial.X := by
  simp only [mvToPolyPoly, AlgEquiv.trans_apply, MvPolynomial.renameEquiv_apply, MvPolynomial.rename_X,
    Equiv.swap_apply_right]
  change (MvPolynomial.finSuccEquiv ℂ 1 (MvPolynomial.X 0)).map
    (MvPolynomial.uniqueAlgEquiv ℂ (Fin 1)).toRingHom = _
  rw [MvPolynomial.finSuccEquiv_X_zero, Polynomial.map_X]

private lemma mvToPolyPoly_aeval_X0 (f : Polynomial ℂ) :
    mvToPolyPoly (Polynomial.aeval (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) f) = Polynomial.C f := by
  induction f using Polynomial.induction_on' with
  | add p q hp hq => simp [map_add, hp, hq]
  | monomial n c =>
    rw [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq, map_mul, map_pow, mvToPolyPoly_X0]
    have hC : mvToPolyPoly (MvPolynomial.C c) = Polynomial.C (Polynomial.C c) := by
      change mvToPolyPoly (algebraMap ℂ _ c) = _
      rw [AlgEquiv.commutes]; rfl
    rw [hC, ← Polynomial.C_pow, ← Polynomial.C_mul, Polynomial.C_mul_X_pow_eq_monomial]

private lemma mvToPolyPoly_aeval_X1 (f : Polynomial ℂ) :
    mvToPolyPoly (Polynomial.aeval (MvPolynomial.X 1 : MvPolynomial (Fin 2) ℂ) f) = f.map Polynomial.C := by
  induction f using Polynomial.induction_on' with
  | add p q hp hq => simp [map_add, hp, hq]
  | monomial n c =>
    rw [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq, map_mul, map_pow, mvToPolyPoly_X1]
    have hC : mvToPolyPoly (MvPolynomial.C c) = Polynomial.C (Polynomial.C c) := by
      change mvToPolyPoly (algebraMap ℂ _ c) = _
      rw [AlgEquiv.commutes]; rfl
    rw [hC, Polynomial.map_monomial, Polynomial.C_mul_X_pow_eq_monomial]

private lemma mvToPolyPoly_eval (f : MvPolynomial (Fin 2) ℂ) (z w : ℂ) :
    (mvToPolyPoly f).eval₂ (Polynomial.evalRingHom z) w = MvPolynomial.aeval ![z, w] f := by
  induction f using MvPolynomial.induction_on with
  | C c =>
    have hC : mvToPolyPoly (MvPolynomial.C c) = Polynomial.C (Polynomial.C c) := by
      change mvToPolyPoly (algebraMap ℂ _ c) = _
      rw [AlgEquiv.commutes]; rfl
    simp [hC]
  | add p q hp hq => simp [map_add, Polynomial.eval₂_add, hp, hq]
  | mul_X p i hp =>
    rw [map_mul, map_mul, Polynomial.eval₂_mul, hp]
    fin_cases i
    · simp [mvToPolyPoly_X0]
    · simp [mvToPolyPoly_X1]

private lemma coeff_pow_mul_eq {R : Type*} [CommRing R] (p : Polynomial R) (n k : ℕ)
    (hle : p.natDegree ≤ n) : (p ^ k).coeff (k * n) = (p.coeff n) ^ k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ, pow_succ, show (k + 1) * n = k * n + n by ring]
    have hdeg_pk : (p ^ k).natDegree ≤ k * n :=
      (Polynomial.natDegree_pow_le).trans (Nat.mul_le_mul_left k hle)
    rw [Polynomial.coeff_mul_add_eq_of_natDegree_le hdeg_pk hle, ih]

/-- Ultra-clean 20-line proof of `H ≠ 0` by comparing the `W^{d²}` coefficient `d^d * Q^(d-1) * (X^d - Q)`! -/
private lemma H_ne_zero_of_Q_ne_X_pow
    (d : ℕ) (hd : 2 ≤ d)
    (Q Qbar S Sbar : Polynomial ℂ)
    (hQ_monic : Q.Monic) (hQ_deg : Q.natDegree = d)
    (hQbar_monic : Qbar.Monic) (hQbar_deg : Qbar.natDegree = d)
    (hS_deg : S = 0 ∨ S.natDegree < d)
    (hSbar_deg : Sbar = 0 ∨ Sbar.natDegree < d)
    (hQ_ne_pow : Q ≠ Polynomial.X ^ d) :
    Polynomial.aeval (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) Q ^ (d - 1) *
        ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 0 * Polynomial.aeval (MvPolynomial.X 1) Qbar +
          Polynomial.aeval (MvPolynomial.X 1) Sbar) ^ d -
      Polynomial.aeval (MvPolynomial.X 1 : MvPolynomial (Fin 2) ℂ) Qbar ^ (d - 1) *
        ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 1 * Polynomial.aeval (MvPolynomial.X 0) Q +
          Polynomial.aeval (MvPolynomial.X 0) S) ^ d ≠ 0 := by
  intro hH0
  have he : mvToPolyPoly _ = 0 := congrArg mvToPolyPoly hH0 |>.trans (map_zero _)
  simp only [map_sub, map_mul, map_pow, map_add, map_natCast,
    mvToPolyPoly_X0, mvToPolyPoly_X1, mvToPolyPoly_aeval_X0, mvToPolyPoly_aeval_X1] at he
  -- Compute coeff (d * d) of both terms in Polynomial (Polynomial ℂ)!
  have hc := congrArg (fun p : Polynomial (Polynomial ℂ) => p.coeff (d * d)) he
  rw [Polynomial.coeff_sub, Polynomial.coeff_zero] at hc
  -- Term 1: (C Q)^(d-1) * (C (d * X) * Qbar.map C + Sbar.map C)^d
  let p1 : Polynomial (Polynomial ℂ) :=
    (d : Polynomial (Polynomial ℂ)) * Polynomial.C Polynomial.X * Qbar.map Polynomial.C + Sbar.map Polynomial.C
  have hp1_deg : p1.natDegree ≤ d := by
    refine (Polynomial.natDegree_add_le _ _).trans (max_le ?_ ?_)
    · have hCeq : (d : Polynomial (Polynomial ℂ)) * Polynomial.C Polynomial.X =
          Polynomial.C ((d : Polynomial ℂ) * Polynomial.X) := by simp
      rw [hCeq]
      exact (Polynomial.natDegree_C_mul_le _ _).trans
        (by rw [Polynomial.natDegree_map_eq_of_injective Polynomial.C_injective, hQbar_deg])
    · rcases hSbar_deg with rfl | hlt
      · simp
      · rw [Polynomial.natDegree_map_eq_of_injective Polynomial.C_injective]; omega
  have hp1_cd : p1.coeff d = (d : Polynomial ℂ) * Polynomial.X := by
    have hCeq : (d : Polynomial (Polynomial ℂ)) * Polynomial.C Polynomial.X =
        Polynomial.C ((d : Polynomial ℂ) * Polynomial.X) := by simp
    simp only [p1, hCeq, Polynomial.coeff_add, Polynomial.coeff_C_mul, Polynomial.coeff_map]
    have hQbc : Qbar.coeff d = 1 := by rw [← hQbar_deg]; exact hQbar_monic.leadingCoeff
    have hSbc : Sbar.coeff d = 0 := by
      rcases hSbar_deg with rfl | hlt
      · simp
      · exact Polynomial.coeff_eq_zero_of_natDegree_lt hlt
    rw [hQbc, hSbc, map_one, map_zero, mul_one, add_zero]
  have hc1 : (Polynomial.C Q ^ (d - 1) * p1 ^ d).coeff (d * d) =
      Q ^ (d - 1) * ((d : Polynomial ℂ) * Polynomial.X) ^ d := by
    rw [← Polynomial.C_pow, Polynomial.coeff_C_mul, coeff_pow_mul_eq p1 d d hp1_deg, hp1_cd]
  -- Term 2: (Qbar.map C)^(d-1) * (C (d * Q) * X + C S)^d
  let p2 : Polynomial (Polynomial ℂ) :=
    (d : Polynomial (Polynomial ℂ)) * Polynomial.X * Polynomial.C Q + Polynomial.C S
  have hp2_eq : p2 = Polynomial.C ((d : Polynomial ℂ) * Q) * Polynomial.X + Polynomial.C S := by
    simp [p2]; ring
  have hp2_deg : p2.natDegree ≤ 1 := by
    rw [hp2_eq]
    refine (Polynomial.natDegree_add_le _ _).trans (max_le ?_ (by simp))
    exact (Polynomial.natDegree_C_mul_le _ _).trans (by simp)
  have hp2_c1 : p2.coeff 1 = (d : Polynomial ℂ) * Q := by
    rw [hp2_eq, Polynomial.coeff_add, Polynomial.coeff_mul_X, Polynomial.coeff_C_zero,
      Polynomial.coeff_C, if_neg (by decide), add_zero]
  have hQbm_deg : (Qbar.map Polynomial.C).natDegree ≤ d := by
    rw [Polynomial.natDegree_map_eq_of_injective Polynomial.C_injective, hQbar_deg]
  have hQbm_cd : (Qbar.map Polynomial.C).coeff d = 1 := by
    rw [Polynomial.coeff_map, ← hQbar_deg]
    change Polynomial.C Qbar.leadingCoeff = 1
    rw [hQbar_monic.leadingCoeff, map_one]
  have hdd : d * d = (d - 1) * d + d * 1 := by
    calc d * d = (d - 1 + 1) * d := by rw [Nat.sub_add_cancel (by omega)]
      _ = (d - 1) * d + d * 1 := by ring
  have hc2 : ((Qbar.map Polynomial.C) ^ (d - 1) * p2 ^ d).coeff (d * d) =
      ((d : Polynomial ℂ) * Q) ^ d := by
    rw [hdd]
    have hd1 : ((Qbar.map Polynomial.C) ^ (d - 1)).natDegree ≤ (d - 1) * d :=
      (Polynomial.natDegree_pow_le).trans (Nat.mul_le_mul_left (d - 1) hQbm_deg)
    have hd2 : (p2 ^ d).natDegree ≤ d * 1 :=
      (Polynomial.natDegree_pow_le).trans (Nat.mul_le_mul_left d hp2_deg)
    rw [Polynomial.coeff_mul_add_eq_of_natDegree_le hd1 hd2,
      coeff_pow_mul_eq _ d (d - 1) hQbm_deg, hQbm_cd, one_pow, one_mul,
      coeff_pow_mul_eq p2 1 d hp2_deg, hp2_c1]
  rw [hc1, hc2] at hc
  have hfac : (d : Polynomial ℂ) ^ d * Q ^ (d - 1) * (Polynomial.X ^ d - Q) = 0 := by
    have hQpow : Q ^ d = Q ^ (d - 1) * Q := by rw [← pow_succ, Nat.sub_add_cancel (by omega : 1 ≤ d)]
    rw [mul_pow, mul_pow, hQpow] at hc
    linear_combination hc
  have hd_ne : (d : Polynomial ℂ) ^ d ≠ 0 :=
    pow_ne_zero d (Nat.cast_ne_zero.mpr (by omega))
  have hQ_ne : Q ^ (d - 1) ≠ 0 := pow_ne_zero _ hQ_monic.ne_zero
  have hsub0 : Polynomial.X ^ d - Q = 0 :=
    (mul_eq_zero.mp hfac).resolve_left (mul_ne_zero hd_ne hQ_ne)
  exact hQ_ne_pow (sub_eq_zero.mp hsub0).symm

/-! ### Finite Closed Cover Lemma & Irreducible Curve Divisibility -/

private lemma exists_interval_in_closed_cover :
    ∀ (L : List (Set ℝ)), (∀ E ∈ L, IsClosed E) →
    ∀ (u v : ℝ), u < v → (∀ s ∈ Set.Icc u v, ∃ E ∈ L, s ∈ E) →
    ∃ E ∈ L, ∃ a b : ℝ, u ≤ a ∧ a < b ∧ b ≤ v ∧ Set.Ioo a b ⊆ E
  | [], _, u, v, huv, hcov => by
    obtain ⟨_, hmem, _⟩ := hcov u ⟨le_rfl, le_of_lt huv⟩
    simp at hmem
  | E :: rest, hcl, u, v, huv, hcov => by
    by_cases hE : ∃ a b : ℝ, u ≤ a ∧ a < b ∧ b ≤ v ∧ Set.Ioo a b ⊆ E
    · rcases hE with ⟨a, b, hua, hab, hbv, hsub⟩
      exact ⟨E, List.mem_cons_self .., a, b, hua, hab, hbv, hsub⟩
    · have hne : (Set.Ioo u v \ E).Nonempty := by
        by_contra hempty
        rw [Set.not_nonempty_iff_eq_empty, Set.diff_eq_empty] at hempty
        exact hE ⟨u, v, le_rfl, huv, le_rfl, hempty⟩
      obtain ⟨x, hx_ioo, hx_nE⟩ := hne
      have hopen : IsOpen (Set.Ioo u v \ E) :=
        isOpen_Ioo.sdiff (hcl E (List.mem_cons_self ..))
      obtain ⟨δ, hδ_pos, hball⟩ := Metric.isOpen_iff.mp hopen x ⟨hx_ioo, hx_nE⟩
      let u' := x - δ / 2
      let v' := x + δ / 2
      have hsub' : Set.Icc u' v' ⊆ Set.Ioo u v \ E := fun s hs => by
        refine hball ?_
        rw [Metric.mem_ball, Real.dist_eq, abs_lt]
        have h1 : x - δ / 2 ≤ s := hs.1
        have h2 : s ≤ x + δ / 2 := hs.2
        constructor <;> linarith
      have hcov_rest : ∀ s ∈ Set.Icc u' v', ∃ E' ∈ rest, s ∈ E' := by
        intro s hs
        have hsu : s ∈ Set.Icc u v := Set.Ioo_subset_Icc_self (hsub' hs).1
        obtain ⟨E', hE'_mem, hsE'⟩ := hcov s hsu
        rcases List.mem_cons.mp hE'_mem with rfl | hrest
        · exact absurd hsE' (hsub' hs).2
        · exact ⟨E', hrest, hsE'⟩
      have hu'_lt_v' : u' < v' := by dsimp only [u', v']; linarith
      obtain ⟨E', hE'_mem, a, b, hua, hab, hbv, hsub⟩ :=
        exists_interval_in_closed_cover rest (fun F hF => hcl F (List.mem_cons_of_mem _ hF))
          u' v' hu'_lt_v' hcov_rest
      have hu_le : u ≤ u' := le_of_lt (hsub' ⟨le_rfl, le_of_lt hu'_lt_v'⟩).1.1
      have hv_le : v' ≤ v := le_of_lt (hsub' ⟨le_of_lt hu'_lt_v', le_rfl⟩).1.2
      exact ⟨E', List.mem_cons_of_mem _ hE'_mem, a, b, hu_le.trans hua, hab, hbv.trans hv_le, hsub⟩

private lemma degreeOf_pderiv_lt' {f : MvPolynomial (Fin 2) ℂ} {i : Fin 2}
    (h : 1 ≤ f.degreeOf i) : (MvPolynomial.pderiv i f).degreeOf i < f.degreeOf i := by
  rw [MvPolynomial.degreeOf_lt_iff (Nat.succ_le_iff.mp h)]
  intro m hm
  rw [MvPolynomial.mem_support_iff, MvPolynomial.coeff_pderiv] at hm
  have hne : f.coeff (m + Finsupp.single i 1) ≠ 0 := fun h0 => hm (by simp [h0])
  have hle := MvPolynomial.le_degreeOf_of_mem_support i (MvPolynomial.mem_support_iff.mpr hne)
  simp only [Finsupp.add_apply, Finsupp.single_eq_same] at hle
  omega

private lemma pderiv_ne_zero_of_pos_degreeOf' {f : MvPolynomial (Fin 2) ℂ} {i : Fin 2}
    (h : 1 ≤ f.degreeOf i) : MvPolynomial.pderiv i f ≠ 0 := by
  have hne : f.support.Nonempty := by
    by_contra hempty
    rw [Finset.not_nonempty_iff_eq_empty] at hempty
    have hf0 : f = 0 := by
      ext m; by_contra hc
      have : m ∈ f.support := MvPolynomial.mem_support_iff.mpr hc
      simp [hempty] at this
    simp [hf0] at h
  obtain ⟨m, hm, hmax⟩ := Finset.exists_max_image f.support (fun m => m i) hne
  have hmi : m i = f.degreeOf i := le_antisymm (MvPolynomial.le_degreeOf_of_mem_support i hm)
    (by rw [MvPolynomial.degreeOf_eq_sup]; exact Finset.sup_le fun m' hm' => hmax m' hm')
  intro hzero
  let m' : Fin 2 →₀ ℕ := m - Finsupp.single i 1
  have hadd : m' + Finsupp.single i 1 = m := by
    ext j; simp only [m', Finsupp.add_apply, Finsupp.tsub_apply, Finsupp.single_apply]
    by_cases hj : i = j
    · subst hj; simp only [↓reduceIte]; omega
    · simp [hj]
  have hc : (MvPolynomial.pderiv i f).coeff m' = 0 := by rw [hzero]; simp
  rw [MvPolynomial.coeff_pderiv, hadd] at hc
  exact mul_ne_zero (MvPolynomial.mem_support_iff.mp hm) (by norm_cast) hc

private lemma degreeOf_mul_eq' {f g : MvPolynomial (Fin 2) ℂ} (hf : f ≠ 0) (hg : g ≠ 0)
    (i : Fin 2) : (f * g).degreeOf i = f.degreeOf i + g.degreeOf i := by
  rw [MvPolynomial.degreeOf_eq_natDegree, MvPolynomial.degreeOf_eq_natDegree,
    MvPolynomial.degreeOf_eq_natDegree, map_mul, map_mul, Polynomial.natDegree_mul]
  · exact (map_ne_zero_iff _ (AlgEquiv.injective _)).mpr
      ((map_ne_zero_iff _ (MvPolynomial.rename_injective _ (Equiv.injective _))).mpr hf)
  · exact (map_ne_zero_iff _ (AlgEquiv.injective _)).mpr
      ((map_ne_zero_iff _ (MvPolynomial.rename_injective _ (Equiv.injective _))).mpr hg)

private lemma isCoprime_of_irreducible_not_dvd {F : Type*} [Field F] {p g : Polynomial F}
    (hp : Irreducible p) (hndvd : ¬ p ∣ g) : IsCoprime p g := by
  let I : Ideal (Polynomial F) := Ideal.span ({p, g} : Set (Polynomial F))
  obtain ⟨dF, hdF⟩ := IsPrincipalIdealRing.principal I
  have hd_dvd_p : dF ∣ p := by
    have hp_mem : p ∈ I := Ideal.subset_span (by simp)
    rw [hdF] at hp_mem
    exact Ideal.mem_span_singleton.mp hp_mem
  have hd_dvd_g : dF ∣ g := by
    have hg_mem : g ∈ I := Ideal.subset_span (by simp)
    rw [hdF] at hg_mem
    exact Ideal.mem_span_singleton.mp hg_mem
  have hd_unit : IsUnit dF := by
    rcases hd_dvd_p with ⟨q, hq⟩
    rcases hp.isUnit_or_isUnit hq with h1 | h2
    · exact h1
    · exfalso; apply hndvd
      rcases h2 with ⟨u, rfl⟩
      exact dvd_trans ⟨(u⁻¹ : (Polynomial F)ˣ), by rw [hq, mul_assoc, Units.mul_inv, mul_one]⟩ hd_dvd_g
  have h1_mem : (1 : Polynomial F) ∈ I := by
    rw [hdF]; exact Ideal.mem_span_singleton.mpr hd_unit.dvd
  exact Ideal.mem_span_pair.mp h1_mem

private lemma curve_divisibility
    (T : Table) (P : MvPolynomial (Fin 2) ℂ)
    (hP_irred : Irreducible P) (hP_deg1 : 1 ≤ P.degreeOf 1)
    (a b : ℝ) (ha : 0 ≤ a) (hab : a < b) (hb : b ≤ 1)
    (hP_zero : ∀ s ∈ Set.Ioo a b, MvPolynomial.aeval ![T.boundary s, starRingEnd ℂ (T.boundary s)] P = 0)
    (G : MvPolynomial (Fin 2) ℂ)
    (hG_zero : ∀ s ∈ Set.Ioo a b, MvPolynomial.aeval ![T.boundary s, starRingEnd ℂ (T.boundary s)] G = 0) :
    P ∣ G := by
  classical
  let e := mvToPolyPoly
  let p : Polynomial (Polynomial ℂ) := e P
  let g : Polynomial (Polynomial ℂ) := e G
  have hp_irred : Irreducible p := MulEquiv.irreducible_iff e.toMulEquiv |>.mpr hP_irred
  have hp_deg : 1 ≤ p.natDegree := by
    have h1 : p.natDegree = P.degreeOf 1 := by
      change ((MvPolynomial.finSuccEquiv ℂ 1 (MvPolynomial.rename (Equiv.swap (0 : Fin 2) 1) P)).map
        (MvPolynomial.uniqueAlgEquiv ℂ (Fin 1)).toRingHom).natDegree = P.degreeOf 1
      rw [Polynomial.natDegree_map_eq_of_injective (AlgEquiv.injective _),
        MvPolynomial.natDegree_finSuccEquiv]
      have hren := MvPolynomial.degreeOf_rename_of_injective (Equiv.swap (0 : Fin 2) 1).injective (p := P) 1
      simpa using hren
    omega
  have hp_prim : p.IsPrimitive := Polynomial.isPrimitive_iff_isUnit_of_C_dvd.mpr fun r hr => by
    rcases hr with ⟨q, hq⟩
    rcases hp_irred.isUnit_or_isUnit hq with hC | hqU
    · exact Polynomial.isUnit_C.mp hC
    · have hq0 : q.natDegree = 0 := Polynomial.natDegree_eq_zero_of_isUnit hqU
      have hr0 : r ≠ 0 := by rintro rfl; simp at hq; exact hp_irred.ne_zero hq
      have hdeg := congrArg Polynomial.natDegree hq
      rw [Polynomial.natDegree_C_mul hr0, hq0] at hdeg; omega
  let F := FractionRing (Polynomial ℂ)
  let pF : Polynomial F := p.map (algebraMap (Polynomial ℂ) F)
  let gF : Polynomial F := g.map (algebraMap (Polynomial ℂ) F)
  have hpF_irred : Irreducible pF :=
    (Polynomial.IsPrimitive.irreducible_iff_irreducible_map_fraction_map hp_prim).mp hp_irred
  by_contra hndvd
  have hndvd_pg : ¬ (p ∣ g) := fun ⟨q, hq⟩ => hndvd ⟨e.symm q, by
    apply e.injective; rw [map_mul, AlgEquiv.apply_symm_apply]; exact hq⟩
  have hndvd_F : ¬ (pF ∣ gF) :=
    mt (Polynomial.IsPrimitive.dvd_iff_fraction_map_dvd_fraction_map F hp_prim).mpr hndvd_pg
  have hcop : IsCoprime pF gF := isCoprime_of_irreducible_not_dvd hpF_irred hndvd_F
  rcases hcop with ⟨uF, vF, huvF⟩
  have hclear : ∀ q : Polynomial F, ∃ (D : Polynomial ℂ) (qR : Polynomial (Polynomial ℂ)),
      D ≠ 0 ∧ Polynomial.C (algebraMap (Polynomial ℂ) F D) * q = qR.map (algebraMap (Polynomial ℂ) F) := by
    intro q
    have hcd : ∀ j : ℕ, ∃ (n : Polynomial ℂ) (d : nonZeroDivisors (Polynomial ℂ)),
        q.coeff j = IsLocalization.mk' F n d := fun j => by
      obtain ⟨⟨n, d⟩, h⟩ := IsLocalization.mk'_surjective (nonZeroDivisors (Polynomial ℂ)) (q.coeff j)
      exact ⟨n, d, h.symm⟩
    choose num den hnd using hcd
    let D : Polynomial ℂ := ∏ j ∈ q.support, (den j : Polynomial ℂ)
    have hD_ne : D ≠ 0 := Finset.prod_ne_zero_iff.mpr fun j _ => nonZeroDivisors.ne_zero (den j).2
    let qR : Polynomial (Polynomial ℂ) :=
      ∑ j ∈ q.support, Polynomial.C (num j * ∏ k ∈ q.support.erase j, (den k : Polynomial ℂ)) * Polynomial.X ^ j
    refine ⟨D, qR, hD_ne, ?_⟩
    ext j
    rw [Polynomial.coeff_C_mul, Polynomial.coeff_map]
    simp only [qR, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul_X_pow]
    by_cases hj : j ∈ q.support
    · rw [Finset.sum_eq_single j]
      · rw [if_pos rfl, map_mul, map_prod, map_prod, hnd j, IsFractionRing.mk'_eq_div,
          ← Finset.mul_prod_erase q.support (fun k => algebraMap (Polynomial ℂ) F (den k : Polynomial ℂ)) hj]
        have hdj : algebraMap (Polynomial ℂ) F (den j : Polynomial ℂ) ≠ 0 :=
          IsFractionRing.to_map_ne_zero_of_mem_nonZeroDivisors (den j).2
        rw [mul_assoc, mul_comm (∏ k ∈ q.support.erase j, _), ← mul_assoc, mul_div_assoc',
          mul_div_cancel_left₀ _ hdj, mul_comm]
      · intro k _ hkj; rw [if_neg (Ne.symm hkj)]
      · intro hnot; exact absurd hj hnot
    · rw [Polynomial.notMem_support_iff.mp hj, mul_zero]
      rw [Finset.sum_eq_zero (fun k hk => if_neg (fun (heq : j = k) => hj (heq ▸ hk))), map_zero]
  obtain ⟨Du, uR, hDu_ne, hu_eq⟩ := hclear uF
  obtain ⟨Dv, vR, hDv_ne, hv_eq⟩ := hclear vF
  let D : Polynomial ℂ := Du * Dv
  have hD_ne : D ≠ 0 := mul_ne_zero hDu_ne hDv_ne
  let U : Polynomial (Polynomial ℂ) := Polynomial.C Dv * uR
  let V : Polynomial (Polynomial ℂ) := Polynomial.C Du * vR
  have hbez_F : (U * p + V * g).map (algebraMap (Polynomial ℂ) F) =
      (Polynomial.C D).map (algebraMap (Polynomial ℂ) F) := by
    simp only [U, V, D, Polynomial.map_add, Polynomial.map_mul, Polynomial.map_C, map_mul]
    rw [← hu_eq, ← hv_eq]
    have h1 := congrArg (Polynomial.C (algebraMap (Polynomial ℂ) F Du) * Polynomial.C (algebraMap (Polynomial ℂ) F Dv) * ·) huvF
    simp only [mul_one, mul_add] at h1
    change Polynomial.C (algebraMap (Polynomial ℂ) F Dv) * (Polynomial.C (algebraMap (Polynomial ℂ) F Du) * uF) * pF +
      Polynomial.C (algebraMap (Polynomial ℂ) F Du) * (Polynomial.C (algebraMap (Polynomial ℂ) F Dv) * vF) * gF =
      Polynomial.C (algebraMap (Polynomial ℂ) F Du) * Polynomial.C (algebraMap (Polynomial ℂ) F Dv)
    linear_combination h1
  have hbez : U * p + V * g = Polynomial.C D :=
    Polynomial.map_injective _ (IsFractionRing.injective (Polynomial ℂ) F) hbez_F
  have hD_root : ∀ s ∈ Set.Ioo a b, D.eval (T.boundary s) = 0 := by
    intro s hs
    have h := congrArg (fun q : Polynomial (Polynomial ℂ) =>
      q.eval₂ (Polynomial.evalRingHom (T.boundary s)) (starRingEnd ℂ (T.boundary s))) hbez
    simp only [Polynomial.eval₂_add, Polynomial.eval₂_mul, Polynomial.eval₂_C,
      Polynomial.coe_evalRingHom, p, g, e, mvToPolyPoly_eval, hP_zero s hs, hG_zero s hs,
      mul_zero, add_zero] at h
    exact h.symm
  have hsub_ico : Set.Ioo a b ⊆ Set.Ico 0 1 := fun s hs => ⟨ha.trans (le_of_lt hs.1), hs.2.trans_le hb⟩
  have hinf : (T.boundary '' Set.Ioo a b).Infinite :=
    (Set.Ioo_infinite hab).image (T.boundary_simple.mono hsub_ico)
  have hsub_roots : T.boundary '' Set.Ioo a b ⊆ (D.roots.toFinset : Set ℂ) := by
    rintro _ ⟨s, hs, rfl⟩
    simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hD_ne, Polynomial.IsRoot]
    exact hD_root s hs
  exact hinf ((Finset.finite_toSet _).subset hsub_roots)

/-! ### Differentiation of `MvPolynomial` along `(γ(s), conj(γ(s)))` -/

private lemma hasDerivAt_aeval_curve (T : Table) (f : MvPolynomial (Fin 2) ℂ) (s : ℝ) :
    HasDerivAt (fun t => MvPolynomial.aeval ![T.boundary t, starRingEnd ℂ (T.boundary t)] f)
      (MvPolynomial.aeval ![T.boundary s, starRingEnd ℂ (T.boundary s)] (MvPolynomial.pderiv 0 f) * tangent T s +
       MvPolynomial.aeval ![T.boundary s, starRingEnd ℂ (T.boundary s)] (MvPolynomial.pderiv 1 f) *
         starRingEnd ℂ (tangent T s)) s := by
  have hγ : HasDerivAt T.boundary (tangent T s) s :=
    (T.boundary_smooth.differentiable (by simp) s).hasDerivAt
  have hγbar : HasDerivAt (fun t => starRingEnd ℂ (T.boundary t)) (starRingEnd ℂ (tangent T s)) s :=
    Complex.conjCLE.hasFDerivAt.comp_hasDerivAt s hγ
  induction f using MvPolynomial.induction_on with
  | C c =>
    simp only [MvPolynomial.aeval_C, MvPolynomial.pderiv_C, map_zero, zero_mul, add_zero]
    exact hasDerivAt_const s (algebraMap ℂ ℂ c)
  | add p q hp hq =>
    simp only [map_add]
    convert hp.add hq using 1
    ring
  | mul_X p i hp =>
    simp only [map_mul, MvPolynomial.pderiv_mul]
    fin_cases i
    · simp only [Fin.zero_eta, MvPolynomial.aeval_X, Matrix.cons_val_zero,
        MvPolynomial.pderiv_X_self, MvPolynomial.pderiv_X_of_ne (by decide : (0 : Fin 2) ≠ 1),
        map_add, map_mul, map_one, map_zero, mul_one, mul_zero, zero_add]
      convert hp.mul hγ using 1
      ring
    · simp only [Fin.mk_one, MvPolynomial.aeval_X, Matrix.cons_val_one, Matrix.cons_val_fin_one,
        MvPolynomial.pderiv_X_self, MvPolynomial.pderiv_X_of_ne (by decide : (1 : Fin 2) ≠ 0),
        map_add, map_mul, map_one, map_zero, mul_one, mul_zero, zero_add]
      convert hp.mul hγbar using 1
      ring

/-! ### Main Theorem of Module C -/

theorem circular_of_nonconstant_larmor_poly
    (T : Table) (r : ℝ) (hr : 0 < r)
    (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hIn : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T.boundary s + (ρ : ℂ) * normalVec T σ s ∈ T.interior)
    (hOut : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T.boundary s + (ρ : ℂ) * normalVec T σ s ∉ closure T.interior)
    (hExtConn : IsConnected (closure T.interior)ᶜ)
    (hWindingIn : ∀ (T' : Table),
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∈ T'.interior) →
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∉ closure T'.interior) →
      IsConnected (closure T'.interior)ᶜ →
      ∀ a ∈ T'.interior, (∫ s in (0 : ℝ)..1, (deriv T'.boundary s / (T'.boundary s - a)).im) = 2 * Real.pi * σ)
    (hBoundaryIndex : ∀ (T' : Table),
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∈ T'.interior) →
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∉ closure T'.interior) →
      IsConnected (closure T'.interior)ᶜ →
      ∀ (d : ℕ), 1 ≤ d → ∀ (Q : Polynomial ℂ), Q ≠ 0 → Q.natDegree ≤ d →
      (∀ s : ℝ, ((starRingEnd ℂ (Complex.I * unitTangent T' s)) ^ d * Q.eval (T'.boundary s)).im = 0) →
      Q.natDegree = d ∧ ∀ z : ℂ, Q.eval z = 0 → z ∈ T'.interior)
    (hAlgContradiction : ∀ (d : ℕ), 2 ≤ d →
      ∀ (Q Qbar S Sbar : Polynomial ℂ),
        Q.Monic → Q.natDegree = d →
        Qbar.Monic → Qbar.natDegree = d →
        (S = 0 ∨ S.natDegree < d) →
        (Sbar = 0 ∨ Sbar.natDegree < d) →
        (∀ w₀ : ℂ, Qbar ≠ (Polynomial.X - Polynomial.C w₀) ^ d) →
      ∀ (P : MvPolynomial (Fin 2) ℂ),
        Irreducible P →
        1 ≤ MvPolynomial.degreeOf 0 P →
        1 ≤ MvPolynomial.degreeOf 1 P →
        (P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar * (MvPolynomial.pderiv 1 P) ^ d -
             Polynomial.aeval (MvPolynomial.X 0) Q * (MvPolynomial.pderiv 0 P) ^ d) →
        (P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar *
               ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 1 * Polynomial.aeval (MvPolynomial.X 0) Q +
                 Polynomial.aeval (MvPolynomial.X 0) S) * MvPolynomial.pderiv 1 P -
             Polynomial.aeval (MvPolynomial.X 0) Q *
               ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 0 * Polynomial.aeval (MvPolynomial.X 1) Qbar +
                 Polynomial.aeval (MvPolynomial.X 1) Sbar) * MvPolynomial.pderiv 0 P) →
        False)
    (d : ℕ) (hd : 1 ≤ d) (C : ℕ → ℕ → ℂ)
    (hHerm : ∀ p q, C q p = starRingEnd ℂ (C p q))
    (hTop : ∃ q ≤ d, C d q ≠ 0)
    (hRefl : ∀ s : ℝ, ∀ v : ℂ, RegularImpact T s v →
      larmorPolyEval d C (T.boundary s + Complex.I * (r : ℂ) * reflect T s v) =
      larmorPolyEval d C (T.boundary s + Complex.I * (r : ℂ) * v)) :
    Circular T := by
  classical
  -- Step 1: Apply Boundary Index Identity to Q₀ to get C d d ≠ 0 (real!)
  let Q₀ : Polynomial ℂ := ∑ q ∈ Finset.range (d + 1), Polynomial.C (C q d) * Polynomial.X ^ q
  have hQ₀_coeff : ∀ q ≤ d, Q₀.coeff q = C q d := by
    intro q hq
    simp only [Q₀, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul_X_pow]
    rw [Finset.sum_eq_single q]
    · simp
    · intro k _ hkq; simp [Ne.symm hkq]
    · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_iff.mpr hq)) hnot
  have hQ₀_ne : Q₀ ≠ 0 := by
    rcases hTop with ⟨q, hq, hCq⟩
    intro h0
    have h1 := hQ₀_coeff q hq
    rw [h0, Polynomial.coeff_zero] at h1
    have h2 : C q d = 0 := h1.symm
    rw [hHerm d q] at h2
    exact hCq (by simpa using congrArg (starRingEnd ℂ) h2)
  have hQ₀_deg_le : Q₀.natDegree ≤ d := by
    refine Polynomial.natDegree_sum_le_of_forall_le _ _ fun q hq =>
      (Polynomial.natDegree_C_mul_X_pow_le _ _).trans (Nat.lt_succ_iff.mp (Finset.mem_range.mp hq))
  have hQ₀_real : ∀ s : ℝ, ((starRingEnd ℂ (Complex.I * unitTangent T s)) ^ d * Q₀.eval (T.boundary s)).im = 0 := by
    intro s
    have hmode := (fourier_modes_d_and_dm1 r hr d hd C hHerm (T.boundary s) (Complex.I * unitTangent T s)
      (normal_mul_star T s) (larmor_refl_all_angles T r d C hRefl s)).1
    have hconj : starRingEnd ℂ ((starRingEnd ℂ (Complex.I * unitTangent T s)) ^ d * Q₀.eval (T.boundary s)) =
        (starRingEnd ℂ (Complex.I * unitTangent T s)) ^ d * Q₀.eval (T.boundary s) := by
      rw [map_mul, map_pow, starRingEnd_self_apply]; exact hmode
    exact Complex.conj_eq_iff_im.mp hconj
  have ⟨hQ₀_deg, _⟩ := hBoundaryIndex T hIn hOut hExtConn d hd Q₀ hQ₀_ne hQ₀_deg_le hQ₀_real
  have hCdd_ne : C d d ≠ 0 := by
    rw [← hQ₀_coeff d le_rfl, ← hQ₀_deg]
    exact Polynomial.leadingCoeff_ne_zero.mpr hQ₀_ne
  have hCdd_conj : starRingEnd ℂ (C d d) = C d d := (hHerm d d).symm
  -- Step 2: Translate by c₀ = -C (d-1) d / (d * C d d) and rescale by (C d d)⁻¹
  let c₀ : ℂ := -(C (d - 1) d) / ((d : ℂ) * C d d)
  let T' : Table := translateTable T c₀
  let C' : ℕ → ℕ → ℂ := fun p q =>
    (C d d)⁻¹ * ∑ a ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (d + 1),
      if p ≤ a ∧ q ≤ b then
        C a b * (a.choose p : ℂ) * (b.choose q : ℂ) * c₀ ^ (a - p) * (starRingEnd ℂ c₀) ^ (b - q)
      else 0
  have hC'_eval : ∀ c : ℂ, larmorPolyEval d C' c = (C d d)⁻¹ * larmorPolyEval d C (c + c₀) := by
    intro c
    let term : ℕ → ℕ → ℕ → ℕ → ℂ := fun a b p q =>
      if p ≤ a ∧ q ≤ b then
        (C d d)⁻¹ * (C a b * (a.choose p : ℂ) * (b.choose q : ℂ) *
          c₀ ^ (a - p) * (starRingEnd ℂ c₀) ^ (b - q)) * c ^ p * (starRingEnd ℂ c) ^ q
      else 0
    have hlhs : larmorPolyEval d C' c =
        ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1),
          ∑ a ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (d + 1), term a b p q := by
      unfold larmorPolyEval
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      simp only [C', Finset.mul_sum, Finset.sum_mul]
      refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
      simp only [term]; split_ifs <;> ring
    have hrhs : (C d d)⁻¹ * larmorPolyEval d C (c + c₀) =
        ∑ a ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (d + 1),
          ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1), term a b p q := by
      unfold larmorPolyEval
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun a ha => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun b hb => ?_
      have ha_le : a ≤ d := Nat.lt_succ_iff.mp (Finset.mem_range.mp ha)
      have hb_le : b ≤ d := Nat.lt_succ_iff.mp (Finset.mem_range.mp hb)
      rw [add_pow, map_add, add_pow]
      have hs1 : (∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1), term a b p q) =
          ∑ p ∈ Finset.range (a + 1), ∑ q ∈ Finset.range (b + 1), term a b p q := by
        rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ ha_le))]
        · refine Finset.sum_congr rfl fun p _ => ?_
          rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ hb_le))]
          · intro q _ hq; simp only [term]; rw [if_neg (fun h => hq (Finset.mem_range.mpr (Nat.lt_succ_iff.mpr h.2)))]
        · intro p _ hp
          refine Finset.sum_eq_zero fun q _ => ?_
          simp only [term]; rw [if_neg (fun h => hp (Finset.mem_range.mpr (Nat.lt_succ_iff.mpr h.1)))]
      rw [hs1]
      rw [Finset.mul_sum (s := Finset.range (a + 1)), Finset.sum_mul, Finset.mul_sum]
      refine Finset.sum_congr rfl fun p hp => ?_
      rw [Finset.mul_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun q hq => ?_
      have hpa : p ≤ a := Nat.lt_succ_iff.mp (Finset.mem_range.mp hp)
      have hqb : q ≤ b := Nat.lt_succ_iff.mp (Finset.mem_range.mp hq)
      simp only [term]
      rw [if_pos ⟨hpa, hqb⟩]
      ring
    rw [hlhs, hrhs]
    -- Swap ∑ p ∑ q ∑ a ∑ b = ∑ a ∑ b ∑ p ∑ q cleanly!
    rw [Finset.sum_comm]
    trans (∑ q ∈ Finset.range (d + 1), ∑ a ∈ Finset.range (d + 1),
        ∑ p ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (d + 1), term a b p q)
    · refine Finset.sum_congr rfl fun q _ => Finset.sum_comm
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => ?_
    trans (∑ q ∈ Finset.range (d + 1), ∑ b ∈ Finset.range (d + 1),
        ∑ p ∈ Finset.range (d + 1), term a b p q)
    · refine Finset.sum_congr rfl fun q _ => Finset.sum_comm
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun b _ => Finset.sum_comm
  have hC'_herm : ∀ p q, C' q p = starRingEnd ℂ (C' p q) := by
    intro p q
    simp only [C', map_mul, map_inv₀, hCdd_conj, map_sum]
    congr 1
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    by_cases h : p ≤ a ∧ q ≤ b
    · have h' : q ≤ b ∧ p ≤ a := ⟨h.2, h.1⟩
      rw [if_pos h', if_pos h]
      simp only [map_mul, map_pow, map_natCast, starRingEnd_self_apply, hHerm a b]; ring
    · have h' : ¬ (q ≤ b ∧ p ≤ a) := fun h' => h ⟨h'.2, h'.1⟩
      rw [if_neg h', if_neg h, map_zero]
  have hC'_dd : C' d d = 1 := by
    simp only [C']
    rw [Finset.sum_eq_single d]
    · rw [Finset.sum_eq_single d]
      · simp [inv_mul_cancel₀ hCdd_ne]
      · intro b hb hbd; have := Finset.mem_range.mp hb; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
    · intro a ha had
      refine Finset.sum_eq_zero fun b _ => ?_
      have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
    · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
  have hC'_dm1_d : C' (d - 1) d = 0 := by
    simp only [C']
    rw [Finset.sum_range_succ, Finset.sum_eq_single (d - 1)]
    · rw [Finset.sum_eq_single d, Finset.sum_eq_single d]
      · have hch : d.choose (d - 1) = d := by
          rw [← Nat.choose_symm (by omega : d - 1 ≤ d), show d - (d - 1) = 1 by omega, Nat.choose_one_right]
        have hsub : d - (d - 1) = 1 := by omega
        have hd_ne : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
        simp only [le_refl, Nat.sub_le, and_self, ↓reduceIte, Nat.choose_self, hch, hsub,
          Nat.sub_self, pow_zero, pow_one, Nat.cast_one, mul_one, c₀]
        field_simp [hCdd_ne, hd_ne]; ring
      · intro b hb hbd; have := Finset.mem_range.mp hb; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
      · intro b hb hbd; have := Finset.mem_range.mp hb; rw [if_neg (by omega)]
      · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
    · intro a ha hane
      refine Finset.sum_eq_zero fun b _ => ?_
      have := Finset.mem_range.mp ha; rw [if_neg (by omega)]
    · intro hnot; exact absurd (Finset.mem_range.mpr (by omega)) hnot
  have hC'_d_dm1 : C' d (d - 1) = 0 := by rw [hC'_herm, hC'_dm1_d, map_zero]
  -- Transfer hIn, hOut, hExtConn, hRefl to T' and C'
  have hIn' : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∈ T'.interior := by
    intro s ρ hρ
    refine ⟨T.boundary s + (ρ : ℂ) * normalVec T σ s, hIn s ρ hρ, ?_⟩
    rw [show normalVec T' σ s = normalVec T σ s from translateTable_normalVec T c₀ σ s]
    simp only [T', translateTable]; ring
  have hOut' : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T'.boundary s + (ρ : ℂ) * normalVec T' σ s ∉ closure T'.interior := by
    intro s ρ hρ hmem
    let e := Homeomorph.subRight c₀
    have hcl : closure T'.interior = e '' closure T.interior := (e.image_closure T.interior).symm
    rw [hcl] at hmem
    rcases hmem with ⟨z, hz, heq⟩
    have hz_eq : z = T.boundary s + (ρ : ℂ) * normalVec T σ s := by
      rw [show normalVec T' σ s = normalVec T σ s from translateTable_normalVec T c₀ σ s] at heq
      simp only [e, Homeomorph.subRight_apply, T', translateTable] at heq
      linear_combination heq
    exact hOut s ρ hρ (hz_eq ▸ hz)
  have hExtConn' : IsConnected (closure T'.interior)ᶜ := by
    let e := Homeomorph.subRight c₀
    have hcl : (closure T'.interior)ᶜ = e '' (closure T.interior)ᶜ := by
      have h1 : closure T'.interior = e '' closure T.interior := (e.image_closure T.interior).symm
      rw [h1, Set.image_compl_eq e.bijective]
    rw [hcl]; exact hExtConn.image e e.continuous.continuousOn
  have hRefl' : ∀ s : ℝ, ∀ v : ℂ, RegularImpact T' s v →
      larmorPolyEval d C' (T'.boundary s + Complex.I * (r : ℂ) * reflect T' s v) =
      larmorPolyEval d C' (T'.boundary s + Complex.I * (r : ℂ) * v) := by
    intro s v hv
    have hv' : RegularImpact T s v := by simpa [RegularImpact, T', translateTable_tangent] using hv
    have href : reflect T' s v = reflect T s v := by simp [reflect, T', translateTable_tangent]
    rw [hC'_eval, hC'_eval, href]
    congr 1
    have h1 : T'.boundary s + Complex.I * (r : ℂ) * reflect T s v + c₀ =
        T.boundary s + Complex.I * (r : ℂ) * reflect T s v := by simp only [T', translateTable]; ring
    have h2 : T'.boundary s + Complex.I * (r : ℂ) * v + c₀ =
        T.boundary s + Complex.I * (r : ℂ) * v := by simp only [T', translateTable]; ring
    rw [h1, h2]
    exact hRefl s v hv'
  -- Step 3: Modes d and d - 1 on T' with normalized Q, R, S, Qbar, Sbar
  let Q : Polynomial ℂ := ∑ q ∈ Finset.range (d + 1), Polynomial.C (C' q d) * Polynomial.X ^ q
  let R : Polynomial ℂ := ∑ q ∈ Finset.range (d + 1), Polynomial.C (C' q (d - 1)) * Polynomial.X ^ q
  let S : Polynomial ℂ := R + Polynomial.C ((r : ℂ) ^ 2) * Q.derivative
  let Qbar : Polynomial ℂ := Q.map (starRingEnd ℂ)
  let Sbar : Polynomial ℂ := S.map (starRingEnd ℂ)
  have hQ_coeff : ∀ q ≤ d, Q.coeff q = C' q d := by
    intro q hq
    simp only [Q, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul_X_pow]
    rw [Finset.sum_eq_single q]
    · simp
    · intro k _ hkq; simp [Ne.symm hkq]
    · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_iff.mpr hq)) hnot
  have hQ_deg_le : Q.natDegree ≤ d := by
    refine Polynomial.natDegree_sum_le_of_forall_le _ _ fun q hq =>
      (Polynomial.natDegree_C_mul_X_pow_le _ _).trans (Nat.lt_succ_iff.mp (Finset.mem_range.mp hq))
  have hQ_deg : Q.natDegree = d := le_antisymm hQ_deg_le
    (Polynomial.le_natDegree_of_ne_zero (by rw [hQ_coeff d le_rfl, hC'_dd]; norm_num))
  have hQ_monic : Q.Monic := by
    rw [Polynomial.Monic, Polynomial.leadingCoeff, hQ_deg, hQ_coeff d le_rfl, hC'_dd]
  have hQ_sublead : Q.coeff (d - 1) = 0 := by rw [hQ_coeff (d - 1) (by omega), hC'_dm1_d]
  have hQbar_deg : Qbar.natDegree = d := by
    rw [Polynomial.natDegree_map_eq_of_injective (RingHom.injective _), hQ_deg]
  have hQbar_monic : Qbar.Monic := hQ_monic.map _
  have hQbar_sublead : Qbar.coeff (d - 1) = 0 := by
    rw [Polynomial.coeff_map, hQ_sublead, map_zero]
  have hS_deg : S = 0 ∨ S.natDegree < d := by
    by_cases hS0 : S = 0
    · exact Or.inl hS0
    · refine Or.inr ?_
      have hR_le : R.natDegree < d ∨ R = 0 := by
        by_cases hR0 : R = 0
        · exact Or.inr hR0
        · refine Or.inl ?_
          have hle : R.natDegree ≤ d :=
            Polynomial.natDegree_sum_le_of_forall_le _ _ fun q hq =>
              (Polynomial.natDegree_C_mul_X_pow_le _ _).trans (Nat.lt_succ_iff.mp (Finset.mem_range.mp hq))
          have hne_d : R.natDegree ≠ d := by
            intro hEq
            have hlc := Polynomial.leadingCoeff_ne_zero.mpr hR0
            rw [Polynomial.leadingCoeff, hEq] at hlc
            have hRc : R.coeff d = C' d (d - 1) := by
              simp only [R, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul_X_pow]
              rw [Finset.sum_eq_single d]
              · simp
              · intro k _ hkd; simp [Ne.symm hkd]
              · intro hnot; exact absurd (Finset.mem_range.mpr (Nat.lt_succ_self d)) hnot
            rw [hRc, hC'_d_dm1] at hlc
            exact hlc rfl
          omega
      have hQd_lt : (Polynomial.C ((r : ℂ) ^ 2) * Q.derivative).natDegree < d := by
        calc (Polynomial.C ((r : ℂ) ^ 2) * Q.derivative).natDegree
            ≤ Q.derivative.natDegree := Polynomial.natDegree_C_mul_le _ _
          _ ≤ Q.natDegree - 1 := Polynomial.natDegree_derivative_le _
          _ < d := by rw [hQ_deg]; omega
      refine (Polynomial.natDegree_add_le _ _).trans_lt (max_lt ?_ hQd_lt)
      rcases hR_le with hlt | hR0
      · exact hlt
      · rw [hR0, Polynomial.natDegree_zero]; omega
  have hSbar_deg : Sbar = 0 ∨ Sbar.natDegree < d := by
    rcases hS_deg with hS0 | hSlt
    · exact Or.inl (by simp [Sbar, hS0])
    · exact Or.inr (by rw [Polynomial.natDegree_map_eq_of_injective (RingHom.injective _)]; exact hSlt)
  have hModes : ∀ s : ℝ,
      let u := Complex.I * unitTangent T' s
      (u ^ d * starRingEnd ℂ (Q.eval (T'.boundary s)) = (starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s)) ∧
      (u ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s))) =
        (starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) :=
    fun s => fourier_modes_d_and_dm1 r hr d hd C' hC'_herm (T'.boundary s) (Complex.I * unitTangent T' s)
      (normal_mul_star T' s) (larmor_refl_all_angles T' r d C' hRefl' s)
  have hQ_roots_in : ∀ z : ℂ, Q.eval z = 0 → z ∈ T'.interior := by
    have hreal : ∀ s : ℝ, ((starRingEnd ℂ (Complex.I * unitTangent T' s)) ^ d * Q.eval (T'.boundary s)).im = 0 := by
      intro s
      have hm := (hModes s).1
      exact Complex.conj_eq_iff_im.mp (by rw [map_mul, map_pow, starRingEnd_self_apply]; exact hm)
    exact (hBoundaryIndex T' hIn' hOut' hExtConn' d hd Q hQ_monic.ne_zero hQ_deg.le hreal).2
  -- Step 4: Case split on Q = X ^ d vs Q ≠ X ^ d!
  rw [← translateTable_circular_iff T c₀]
  by_cases hQ_pow : Q = Polynomial.X ^ d
  · have h0_in : (0 : ℂ) ∈ T'.interior :=
      hQ_roots_in 0 (by rw [hQ_pow, Polynomial.eval_pow, Polynomial.eval_X, zero_pow (by omega)])
    have hWind0 := hWindingIn T' hIn' hOut' hExtConn' 0 h0_in
    refine circle_of_Q_eq_X_pow T' σ hσ h0_in hWind0 d hd fun s => ?_
    have hm := (hModes s).1
    simpa [hQ_pow] using hm
  · exfalso
    have hd2 : 2 ≤ d := by
      by_contra hlt
      have hd1 : d = 1 := by omega
      apply hQ_pow
      ext k
      cases k with
      | zero =>
        have h0 : Q.coeff 0 = 0 := by simpa [hd1] using hQ_sublead
        rw [h0]; simp [hd1]
      | succ k =>
        cases k with
        | zero =>
          have h1 : Q.coeff 1 = 1 := by rw [← hd1, hQ_coeff d le_rfl, hC'_dd]
          rw [h1]; simp [hd1]
        | succ m =>
          rw [Polynomial.coeff_eq_zero_of_natDegree_lt (by omega : Q.natDegree < m + 2)]
          simp [hd1, Polynomial.coeff_X]
    have hQbar_not_pow : ∀ w₀ : ℂ, Qbar ≠ (Polynomial.X - Polynomial.C w₀) ^ d := by
      intro w₀ heq
      have hc := congrArg (fun p : Polynomial ℂ => p.coeff (d - 1)) heq
      rw [hQbar_sublead] at hc
      have hcd : ((Polynomial.X - Polynomial.C w₀) ^ d).coeff (d - 1) = -(d : ℂ) * w₀ := by
        rw [sub_eq_add_neg, add_pow, Polynomial.finsetSum_coeff]
        rw [Finset.sum_eq_single (d - 1)]
        · have hch : d.choose (d - 1) = d := by
            rw [← Nat.choose_symm (by omega : d - 1 ≤ d), show d - (d - 1) = 1 by omega, Nat.choose_one_right]
          have hsub : d - (d - 1) = 1 := by omega
          rw [hsub, pow_one, hch]
          have hre : Polynomial.X ^ (d - 1) * (-Polynomial.C w₀) * (d : Polynomial ℂ) =
              Polynomial.C (-(d : ℂ) * w₀) * Polynomial.X ^ (d - 1) := by
            simp only [map_mul, map_neg, map_natCast]; ring
          rw [hre, Polynomial.coeff_C_mul_X_pow, if_pos rfl]
        · intro k hk hkne
          have hre : Polynomial.X ^ k * (-Polynomial.C w₀) ^ (d - k) * (d.choose k : Polynomial ℂ) =
              Polynomial.C ((-w₀) ^ (d - k) * (d.choose k : ℂ)) * Polynomial.X ^ k := by
            simp only [map_mul, map_pow, map_neg, map_natCast]; ring
          rw [hre, Polynomial.coeff_C_mul_X_pow, if_neg (Ne.symm hkne)]
        · intro hnot; exact absurd (Finset.mem_range.mpr (by omega)) hnot
      rw [hcd] at hc
      have hw0 : w₀ = 0 := by
        have hd_ne : -(d : ℂ) ≠ 0 := neg_ne_zero.mpr (Nat.cast_ne_zero.mpr (by omega))
        exact (mul_eq_zero.mp hc.symm).resolve_left hd_ne
      rw [hw0, map_zero, sub_zero] at heq
      apply hQ_pow
      have hmap_back := congrArg (Polynomial.map (starRingEnd ℂ)) heq
      simp only [Qbar, Polynomial.map_map, Polynomial.map_pow, Polynomial.map_X] at hmap_back
      have hid : (starRingEnd ℂ).comp (starRingEnd ℂ) = RingHom.id ℂ := by
        ext z <;> simp
      rw [hid, Polynomial.map_id] at hmap_back
      exact hmap_back
    let H : MvPolynomial (Fin 2) ℂ :=
      Polynomial.aeval (MvPolynomial.X 0) Q ^ (d - 1) *
        ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 0 * Polynomial.aeval (MvPolynomial.X 1) Qbar +
          Polynomial.aeval (MvPolynomial.X 1) Sbar) ^ d -
      Polynomial.aeval (MvPolynomial.X 1) Qbar ^ (d - 1) *
        ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 1 * Polynomial.aeval (MvPolynomial.X 0) Q +
          Polynomial.aeval (MvPolynomial.X 0) S) ^ d
    have hH_ne : H ≠ 0 := H_ne_zero_of_Q_ne_X_pow d hd2 Q Qbar S Sbar
      hQ_monic hQ_deg hQbar_monic hQbar_deg hS_deg hSbar_deg hQ_pow
    have hQbar_eval : ∀ z : ℂ, Qbar.eval (starRingEnd ℂ z) = starRingEnd ℂ (Q.eval z) := fun z => by
      simp only [Qbar, Polynomial.eval_map_apply]
    have hSbar_eval : ∀ z : ℂ, Sbar.eval (starRingEnd ℂ z) = starRingEnd ℂ (S.eval z) := fun z => by
      simp only [Sbar, Polynomial.eval_map_apply]
    have hmv_eval_poly0 : ∀ (f : Polynomial ℂ) (z w : ℂ),
        MvPolynomial.aeval ![z, w] (Polynomial.aeval (MvPolynomial.X 0 : MvPolynomial (Fin 2) ℂ) f) = f.eval z := by
      intro f z w
      induction f using Polynomial.induction_on' with
      | add p q hp hq => simp [map_add, hp, hq]
      | monomial n c => simp [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq, Polynomial.eval_monomial]
    have hmv_eval_poly1 : ∀ (f : Polynomial ℂ) (z w : ℂ),
        MvPolynomial.aeval ![z, w] (Polynomial.aeval (MvPolynomial.X 1 : MvPolynomial (Fin 2) ℂ) f) = f.eval w := by
      intro f z w
      induction f using Polynomial.induction_on' with
      | add p q hp hq => simp [map_add, hp, hq]
      | monomial n c => simp [Polynomial.aeval_monomial, MvPolynomial.algebraMap_eq, Polynomial.eval_monomial]
    have hH_zero : ∀ s : ℝ, MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] H = 0 := by
      intro s
      simp only [H, map_sub, map_mul, map_pow, map_add, map_natCast, MvPolynomial.aeval_X,
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one,
        hmv_eval_poly0, hmv_eval_poly1, hQbar_eval, hSbar_eval]
      set u := Complex.I * unitTangent T' s
      have hu : u * starRingEnd ℂ u = 1 := normal_mul_star T' s
      have hm1 := (hModes s).1
      have hm2 := (hModes s).2
      have hu2d : (u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s)) = Q.eval (T'.boundary s) := by
        have hmul := congrArg (u ^ d * ·) hm1
        have h1 : u ^ d * ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s)) = Q.eval (T'.boundary s) := by
          calc u ^ d * ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s))
              = (u * starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s) := by rw [mul_pow]; ring
            _ = Q.eval (T'.boundary s) := by rw [hu, one_pow, one_mul]
        rw [h1] at hmul
        calc (u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))
            = u ^ d * (u ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))) := by
              rw [← pow_mul, two_mul, pow_add]; ring
          _ = Q.eval (T'.boundary s) := hmul
      have hu2dm1 : (u ^ 2) ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) +
          starRingEnd ℂ (S.eval (T'.boundary s))) =
          (d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s) := by
        have hmul := congrArg (u ^ (d - 1) * ·) hm2
        have h1 : u ^ (d - 1) * ((starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) *
            Q.eval (T'.boundary s) + S.eval (T'.boundary s))) =
            (d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s) := by
          calc u ^ (d - 1) * ((starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) *
                Q.eval (T'.boundary s) + S.eval (T'.boundary s)))
              = (u * starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) *
                Q.eval (T'.boundary s) + S.eval (T'.boundary s)) := by rw [mul_pow]; ring
            _ = _ := by rw [hu, one_pow, one_mul]
        rw [h1] at hmul
        calc (u ^ 2) ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) +
              starRingEnd ℂ (S.eval (T'.boundary s)))
            = u ^ (d - 1) * (u ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) +
              starRingEnd ℂ (S.eval (T'.boundary s)))) := by
              rw [← pow_mul, two_mul, pow_add]; ring
          _ = _ := hmul
      have hpow := congrArg (· ^ d) hu2dm1
      rw [mul_pow] at hpow
      have hmul_q := congrArg (starRingEnd ℂ (Q.eval (T'.boundary s)) ^ (d - 1) * ·) hpow
      have hlhs : starRingEnd ℂ (Q.eval (T'.boundary s)) ^ (d - 1) *
          (((u ^ 2) ^ (d - 1)) ^ d * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) +
            starRingEnd ℂ (S.eval (T'.boundary s))) ^ d) =
          Q.eval (T'.boundary s) ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) +
            starRingEnd ℂ (S.eval (T'.boundary s))) ^ d := by
        have hre : starRingEnd ℂ (Q.eval (T'.boundary s)) ^ (d - 1) * ((u ^ 2) ^ (d - 1)) ^ d =
            ((u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))) ^ (d - 1) := by
          set v := u ^ 2
          rw [mul_pow, ← pow_mul v (d - 1) d, ← pow_mul v d (d - 1), mul_comm (d - 1) d, mul_comm]
        rw [← mul_assoc, hre, hu2d]
      rw [hlhs] at hmul_q
      exact sub_eq_zero.mpr hmul_q
    -- Step 5: Factor H into irreducibles in UFD MvPolynomial (Fin 2) ℂ
    obtain ⟨L, hL_irred, hL_assoc⟩ := UniqueFactorizationMonoid.exists_prime_factors H hH_ne
    obtain ⟨u_unit, hu_unit⟩ := hL_assoc
    let Llist : List (MvPolynomial (Fin 2) ℂ) := L.toList
    have hcover : ∀ s ∈ Set.Icc (0 : ℝ) 1, ∃ P ∈ Llist,
        MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] P = 0 := by
      intro s _
      have hprod0 : MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] L.prod = 0 := by
        have h1 := congrArg (MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)]) hu_unit
        rw [map_mul, hH_zero s] at h1
        have hu0 : MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (u_unit : MvPolynomial (Fin 2) ℂ) ≠ 0 :=
          isUnit_iff_ne_zero.mp (u_unit.isUnit.map (MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)]).toRingHom)
        exact (mul_eq_zero.mp h1).resolve_right hu0
      rw [map_multiset_prod] at hprod0
      have h0mem := Multiset.prod_eq_zero_iff.mp hprod0
      rcases Multiset.mem_map.mp h0mem with ⟨P, hP_mem, hP0⟩
      exact ⟨P, Multiset.mem_toList.mpr hP_mem, hP0⟩
    have hcont_mv : ∀ P : MvPolynomial (Fin 2) ℂ,
        Continuous (fun s => MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] P) := by
      intro P
      induction P using MvPolynomial.induction_on with
      | C c => simp only [MvPolynomial.aeval_C]; exact continuous_const
      | add p q hp hq => simp only [map_add]; exact hp.add hq
      | mul_X p i hp =>
        simp only [map_mul]
        refine hp.mul ?_
        fin_cases i
        · simpa using T'.boundary_smooth.continuous
        · simp only [Fin.mk_one, MvPolynomial.aeval_X, Matrix.cons_val_one, Matrix.cons_val_fin_one]
          exact Complex.continuous_conj.comp T'.boundary_smooth.continuous
    let sets : List (Set ℝ) := Llist.map fun P =>
      {s : ℝ | MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] P = 0}
    obtain ⟨E, hE_mem, a, b, ha, hab, hb, hsub⟩ :=
      exists_interval_in_closed_cover sets (by
        intro E hE
        rcases List.mem_map.mp hE with ⟨P, _, rfl⟩
        exact isClosed_singleton.preimage (hcont_mv P)) 0 1 zero_lt_one (by
        intro s hs
        obtain ⟨P, hP_mem, hP0⟩ := hcover s hs
        exact ⟨_, List.mem_map_of_mem hP_mem, hP0⟩)
    rcases List.mem_map.mp hE_mem with ⟨P, hP_list, rfl⟩
    have hP_irred : Irreducible P := (hL_irred P (Multiset.mem_toList.mp hP_list)).irreducible
    have hP_zero : ∀ s ∈ Set.Ioo a b, MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] P = 0 :=
      fun s hs => hsub hs
    have hP_deg0 : 1 ≤ P.degreeOf 0 := by
      by_contra hlt
      have h0 : P.degreeOf 0 = 0 := by omega
      let q : Polynomial ℂ := MvPolynomial.aeval (![0, Polynomial.X] : Fin 2 → Polynomial ℂ) P
      have hq_eval : ∀ s ∈ Set.Ioo a b, q.eval (starRingEnd ℂ (T'.boundary s)) = 0 := by
        intro s hs
        have hcomp : ∀ f : MvPolynomial (Fin 2) ℂ, f.degreeOf 0 = 0 →
            (MvPolynomial.aeval (![0, Polynomial.X] : Fin 2 → Polynomial ℂ) f).eval (starRingEnd ℂ (T'.boundary s)) =
              MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] f := by
          intro f hf0
          conv_lhs => rw [f.as_sum]
          conv_rhs => rw [f.as_sum]
          simp only [map_sum, Polynomial.eval_finsetSum]
          refine Finset.sum_congr rfl fun m hm => ?_
          have hm0 : m 0 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 0 hm; omega
          rw [MvPolynomial.aeval_monomial, MvPolynomial.aeval_monomial,
            Finsupp.prod_fintype _ _ (fun _ => pow_zero _),
            Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
          simp [Fin.prod_univ_two, hm0]
        rw [hcomp P h0, hP_zero s hs]
      have hq_ne : q ≠ 0 := by
        intro hq0
        apply hP_irred.ne_zero
        ext m
        by_cases hm0 : m 0 = 0
        · have hq_sum : q = ∑ m' ∈ P.support, Polynomial.C (P.coeff m') * Polynomial.X ^ (m' 1) := by
            change MvPolynomial.aeval (![0, Polynomial.X] : Fin 2 → Polynomial ℂ) P = _
            conv_lhs => rw [P.as_sum]; rw [map_sum]
            refine Finset.sum_congr rfl fun m' hm' => ?_
            have hm'0 : m' 0 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 0 hm'; omega
            rw [MvPolynomial.aeval_monomial, Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
            simp [Fin.prod_univ_two, hm'0]
          have hc := congrArg (fun p => p.coeff (m 1)) hq0
          rw [hq_sum, Polynomial.finsetSum_coeff, Polynomial.coeff_zero] at hc
          simp only [Polynomial.coeff_C_mul_X_pow] at hc
          by_cases hm_mem : m ∈ P.support
          · rw [Finset.sum_eq_single m] at hc
            · simpa using hc
            · intro m' hm' hm'm
              have hm'0 : m' 0 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 0 hm'; omega
              have hne1 : m 1 ≠ m' 1 := by
                intro heq; apply hm'm; ext j; fin_cases j
                · exact hm'0.trans hm0.symm
                · exact heq.symm
              simp [hne1]
            · intro hnot; exact absurd hm_mem hnot
          · simp [MvPolynomial.notMem_support_iff.mp hm_mem]
        · have hnot : m ∉ P.support := fun hm => by
            have := MvPolynomial.le_degreeOf_of_mem_support 0 hm; omega
          simp [MvPolynomial.notMem_support_iff.mp hnot]
      have hsub_ico : Set.Ioo a b ⊆ Set.Ico 0 1 := fun s hs => ⟨ha.trans (le_of_lt hs.1), hs.2.trans_le hb⟩
      have hinj : Set.InjOn (fun s => starRingEnd ℂ (T'.boundary s)) (Set.Ioo a b) :=
        fun s₁ hs₁ s₂ hs₂ heq => T'.boundary_simple (hsub_ico hs₁) (hsub_ico hs₂) ((starRingEnd ℂ).injective heq)
      have hinf := (Set.Ioo_infinite hab).image hinj
      have hsub_r : (fun s => starRingEnd ℂ (T'.boundary s)) '' Set.Ioo a b ⊆ (q.roots.toFinset : Set ℂ) := by
        rintro _ ⟨s, hs, rfl⟩
        simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hq_ne, Polynomial.IsRoot]
        exact hq_eval s hs
      exact hinf ((Finset.finite_toSet _).subset hsub_r)
    have hP_deg1 : 1 ≤ P.degreeOf 1 := by
      by_contra hlt
      have h0 : P.degreeOf 1 = 0 := by omega
      let q : Polynomial ℂ := MvPolynomial.aeval (![Polynomial.X, 0] : Fin 2 → Polynomial ℂ) P
      have hq_eval : ∀ s ∈ Set.Ioo a b, q.eval (T'.boundary s) = 0 := by
        intro s hs
        have hcomp : ∀ f : MvPolynomial (Fin 2) ℂ, f.degreeOf 1 = 0 →
            (MvPolynomial.aeval (![Polynomial.X, 0] : Fin 2 → Polynomial ℂ) f).eval (T'.boundary s) =
              MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] f := by
          intro f hf0
          conv_lhs => rw [f.as_sum]
          conv_rhs => rw [f.as_sum]
          simp only [map_sum, Polynomial.eval_finsetSum]
          refine Finset.sum_congr rfl fun m hm => ?_
          have hm1 : m 1 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 1 hm; omega
          rw [MvPolynomial.aeval_monomial, MvPolynomial.aeval_monomial,
            Finsupp.prod_fintype _ _ (fun _ => pow_zero _),
            Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
          simp [Fin.prod_univ_two, hm1]
        rw [hcomp P h0, hP_zero s hs]
      have hq_ne : q ≠ 0 := by
        intro hq0
        apply hP_irred.ne_zero
        ext m
        by_cases hm1 : m 1 = 0
        · have hq_sum : q = ∑ m' ∈ P.support, Polynomial.C (P.coeff m') * Polynomial.X ^ (m' 0) := by
            change MvPolynomial.aeval (![Polynomial.X, 0] : Fin 2 → Polynomial ℂ) P = _
            conv_lhs => rw [P.as_sum]; rw [map_sum]
            refine Finset.sum_congr rfl fun m' hm' => ?_
            have hm'1 : m' 1 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 1 hm'; omega
            rw [MvPolynomial.aeval_monomial, Finsupp.prod_fintype _ _ (fun _ => pow_zero _)]
            simp [Fin.prod_univ_two, hm'1]
          have hc := congrArg (fun p => p.coeff (m 0)) hq0
          rw [hq_sum, Polynomial.finsetSum_coeff, Polynomial.coeff_zero] at hc
          simp only [Polynomial.coeff_C_mul_X_pow] at hc
          by_cases hm_mem : m ∈ P.support
          · rw [Finset.sum_eq_single m] at hc
            · simpa using hc
            · intro m' hm' hm'm
              have hm'1 : m' 1 = 0 := by have := MvPolynomial.le_degreeOf_of_mem_support 1 hm'; omega
              have hne0 : m 0 ≠ m' 0 := by
                intro heq; apply hm'm; ext j; fin_cases j
                · exact heq.symm
                · exact hm'1.trans hm1.symm
              simp [hne0]
            · intro hnot; exact absurd hm_mem hnot
          · simp [MvPolynomial.notMem_support_iff.mp hm_mem]
        · have hnot : m ∉ P.support := fun hm => by
            have := MvPolynomial.le_degreeOf_of_mem_support 1 hm; omega
          simp [MvPolynomial.notMem_support_iff.mp hnot]
      have hsub_ico : Set.Ioo a b ⊆ Set.Ico 0 1 := fun s hs => ⟨ha.trans (le_of_lt hs.1), hs.2.trans_le hb⟩
      have hinf := (Set.Ioo_infinite hab).image (T'.boundary_simple.mono hsub_ico)
      have hsub_r : T'.boundary '' Set.Ioo a b ⊆ (q.roots.toFinset : Set ℂ) := by
        rintro _ ⟨s, hs, rfl⟩
        simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hq_ne, Polynomial.IsRoot]
        exact hq_eval s hs
      exact hinf ((Finset.finite_toSet _).subset hsub_r)
    -- Step 6: Shrink Ioo a b to Ioo a' b' where pderiv 0 P and pderiv 1 P are nowhere zero!
    have hndvd_0 : ¬ (P ∣ MvPolynomial.pderiv 0 P) := by
      rintro ⟨g, hg⟩
      have hne := pderiv_ne_zero_of_pos_degreeOf' hP_deg0
      have hg0 : g ≠ 0 := fun h0 => hne (by simp [hg, h0])
      have hlt := degreeOf_pderiv_lt' hP_deg0
      rw [hg, degreeOf_mul_eq' hP_irred.ne_zero hg0 0] at hlt; omega
    have hndvd_1 : ¬ (P ∣ MvPolynomial.pderiv 1 P) := by
      rintro ⟨g, hg⟩
      have hne := pderiv_ne_zero_of_pos_degreeOf' hP_deg1
      have hg0 : g ≠ 0 := fun h0 => hne (by simp [hg, h0])
      have hlt := degreeOf_pderiv_lt' hP_deg1
      rw [hg, degreeOf_mul_eq' hP_irred.ne_zero hg0 1] at hlt; omega
    have hndvd_prod : ¬ (P ∣ MvPolynomial.pderiv 0 P * MvPolynomial.pderiv 1 P) := fun h =>
      (hP_irred.prime.dvd_or_dvd h).elim hndvd_0 hndvd_1
    have hex_nz : ∃ s₀ ∈ Set.Ioo a b,
        MvPolynomial.aeval ![T'.boundary s₀, starRingEnd ℂ (T'.boundary s₀)]
          (MvPolynomial.pderiv 0 P * MvPolynomial.pderiv 1 P) ≠ 0 := by
      by_contra hall
      have hall' : ∀ s ∈ Set.Ioo a b,
          MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)]
            (MvPolynomial.pderiv 0 P * MvPolynomial.pderiv 1 P) = 0 := fun s hs =>
        not_not.mp (fun hne => hall ⟨s, hs, hne⟩)
      exact hndvd_prod (curve_divisibility T' P hP_irred hP_deg1 a b ha hab hb hP_zero _ hall')
    obtain ⟨s₀, hs₀_ioo, hs₀_ne⟩ := hex_nz
    have hopen_nz : IsOpen {s ∈ Set.Ioo a b |
        MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)]
          (MvPolynomial.pderiv 0 P * MvPolynomial.pderiv 1 P) ≠ 0} :=
      isOpen_Ioo.inter (isOpen_ne.preimage (hcont_mv _))
    obtain ⟨δ, hδ_pos, hball⟩ := Metric.isOpen_iff.mp hopen_nz s₀ ⟨hs₀_ioo, hs₀_ne⟩
    let a' := s₀ - δ / 2
    let b' := s₀ + δ / 2
    have hab' : a' < b' := by dsimp only [a', b']; linarith
    have hsub' : Set.Ioo a' b' ⊆ {s ∈ Set.Ioo a b |
        MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)]
          (MvPolynomial.pderiv 0 P * MvPolynomial.pderiv 1 P) ≠ 0} := fun s hs =>
      hball (by
        rw [Metric.mem_ball, Real.dist_eq, abs_lt]
        have h1 : s₀ - δ / 2 < s := hs.1
        have h2 : s < s₀ + δ / 2 := hs.2
        constructor <;> linarith)
    have ha'_mem : a' ∈ Metric.ball s₀ δ := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]; dsimp only [a']; constructor <;> linarith
    have hb'_mem : b' ∈ Metric.ball s₀ δ := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]; dsimp only [b']; constructor <;> linarith
    have ha' : 0 ≤ a' := ha.trans (le_of_lt (hball ha'_mem).1.1)
    have hb' : b' ≤ 1 := (le_of_lt (hball hb'_mem).1.2).trans hb
    -- Step 7: Differentiate P(γ'(s), conj(γ'(s))) = 0 on Ioo a' b' to derive hId1 and hId2!
    have hdiff_P : ∀ s ∈ Set.Ioo a' b',
        MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 0 P) * tangent T' s +
        MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 1 P) *
          starRingEnd ℂ (tangent T' s) = 0 := by
      intro s hs
      have hloc : ∀ᶠ t in nhds s,
          MvPolynomial.aeval ![T'.boundary t, starRingEnd ℂ (T'.boundary t)] P = 0 := by
        filter_upwards [isOpen_Ioo.mem_nhds hs] with t ht
        exact hP_zero t (hsub' ht).1
      have h0 : HasDerivAt (fun t => MvPolynomial.aeval ![T'.boundary t, starRingEnd ℂ (T'.boundary t)] P) 0 s :=
        (hasDerivAt_const s (0 : ℂ)).congr_of_eventuallyEq hloc
      exact (hasDerivAt_aeval_curve T' P s).unique h0
    have hId1 : P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar * (MvPolynomial.pderiv 1 P) ^ d -
        Polynomial.aeval (MvPolynomial.X 0) Q * (MvPolynomial.pderiv 0 P) ^ d := by
      refine curve_divisibility T' P hP_irred hP_deg1 a' b' ha' hab' hb'
        (fun s hs => hP_zero s (hsub' hs).1) _ fun s hs => ?_
      simp only [map_sub, map_mul, map_pow, hmv_eval_poly0, hmv_eval_poly1, hQbar_eval]
      set pz := MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 0 P)
      set pw := MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 1 P)
      have hdiff := hdiff_P s hs
      set u := Complex.I * unitTangent T' s
      have hu_sq : u ^ 2 * starRingEnd ℂ (tangent T' s) = -tangent T' s := by
        have hwn : (‖tangent T' s‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (T'.boundary_regular s))
        simp only [u, unitTangent, mul_pow, Complex.I_sq, div_pow]
        have hconj : tangent T' s * starRingEnd ℂ (tangent T' s) = (‖tangent T' s‖ : ℂ) ^ 2 := by
          rw [Complex.mul_conj, Complex.normSq_eq_norm_sq]; push_cast; rfl
        field_simp [hwn]
        linear_combination -tangent T' s * hconj
      have htang_bar_ne : starRingEnd ℂ (tangent T' s) ≠ 0 := fun h0 =>
        T'.boundary_regular s ((starRingEnd ℂ).injective (by simpa [tangent] using h0))
      have hu_sq_eq : u ^ 2 * pz = pw := by
        apply mul_right_cancel₀ htang_bar_ne
        calc u ^ 2 * pz * starRingEnd ℂ (tangent T' s)
            = pz * (u ^ 2 * starRingEnd ℂ (tangent T' s)) := by ring
          _ = pz * (-tangent T' s) := by rw [hu_sq]
          _ = pw * starRingEnd ℂ (tangent T' s) := by linear_combination -hdiff
      have hu2d : (u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s)) = Q.eval (T'.boundary s) := by
        have hmul := congrArg (u ^ d * ·) (hModes s).1
        have hu := normal_mul_star T' s
        have h1 : u ^ d * ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s)) = Q.eval (T'.boundary s) := by
          calc u ^ d * ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s))
              = (u * starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s) := by rw [mul_pow]; ring
            _ = Q.eval (T'.boundary s) := by rw [hu, one_pow, one_mul]
        rw [h1] at hmul
        calc (u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))
            = u ^ d * (u ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))) := by
              rw [← pow_mul, two_mul, pow_add]; ring
          _ = Q.eval (T'.boundary s) := hmul
      have hpw_d : pw ^ d = (u ^ 2) ^ d * pz ^ d := by rw [← hu_sq_eq, mul_pow]
      rw [hpw_d]
      calc starRingEnd ℂ (Q.eval (T'.boundary s)) * ((u ^ 2) ^ d * pz ^ d) - Q.eval (T'.boundary s) * pz ^ d
          = ((u ^ 2) ^ d * starRingEnd ℂ (Q.eval (T'.boundary s)) - Q.eval (T'.boundary s)) * pz ^ d := by ring
        _ = 0 := by rw [hu2d, sub_self, zero_mul]
    have hId2 : P ∣ Polynomial.aeval (MvPolynomial.X 1) Qbar *
          ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 1 * Polynomial.aeval (MvPolynomial.X 0) Q +
            Polynomial.aeval (MvPolynomial.X 0) S) * MvPolynomial.pderiv 1 P -
        Polynomial.aeval (MvPolynomial.X 0) Q *
          ((d : MvPolynomial (Fin 2) ℂ) * MvPolynomial.X 0 * Polynomial.aeval (MvPolynomial.X 1) Qbar +
            Polynomial.aeval (MvPolynomial.X 1) Sbar) * MvPolynomial.pderiv 0 P := by
      refine curve_divisibility T' P hP_irred hP_deg1 a' b' ha' hab' hb'
        (fun s hs => hP_zero s (hsub' hs).1) _ fun s hs => ?_
      simp only [map_sub, map_mul, map_add, map_natCast, MvPolynomial.aeval_X,
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one,
        hmv_eval_poly0, hmv_eval_poly1, hQbar_eval, hSbar_eval]
      set pz := MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 0 P)
      set pw := MvPolynomial.aeval ![T'.boundary s, starRingEnd ℂ (T'.boundary s)] (MvPolynomial.pderiv 1 P)
      have hdiff := hdiff_P s hs
      set u := Complex.I * unitTangent T' s
      have hu := normal_mul_star T' s
      have hu_sq : u ^ 2 * starRingEnd ℂ (tangent T' s) = -tangent T' s := by
        have hwn : (‖tangent T' s‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (T'.boundary_regular s))
        simp only [u, unitTangent, mul_pow, Complex.I_sq, div_pow]
        have hconj : tangent T' s * starRingEnd ℂ (tangent T' s) = (‖tangent T' s‖ : ℂ) ^ 2 := by
          rw [Complex.mul_conj, Complex.normSq_eq_norm_sq]; push_cast; rfl
        field_simp [hwn]
        linear_combination -tangent T' s * hconj
      have htang_bar_ne : starRingEnd ℂ (tangent T' s) ≠ 0 := fun h0 =>
        T'.boundary_regular s ((starRingEnd ℂ).injective (by simpa [tangent] using h0))
      have hu_sq_eq : u ^ 2 * pz = pw := by
        apply mul_right_cancel₀ htang_bar_ne
        calc u ^ 2 * pz * starRingEnd ℂ (tangent T' s)
            = pz * (u ^ 2 * starRingEnd ℂ (tangent T' s)) := by ring
          _ = pz * (-tangent T' s) := by rw [hu_sq]
          _ = pw * starRingEnd ℂ (tangent T' s) := by linear_combination -hdiff
      have hm1 := (hModes s).1
      have hm2 := (hModes s).2
      have hcomb : u ^ 2 * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
            ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) =
          Q.eval (T'.boundary s) *
            ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s))) := by
        have hA : (u ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))) *
            ((starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) =
            ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s)) *
            (u ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s)))) := by
          rw [hm1, ← hm2]
        have hredL : u ^ d * (starRingEnd ℂ u) ^ (d - 1) = u := by
          have hpow : u ^ d = u * u ^ (d - 1) := by rw [← pow_succ', Nat.sub_add_cancel hd]
          rw [hpow, mul_assoc, ← mul_pow, hu, one_pow, mul_one]
        have hredR : (starRingEnd ℂ u) ^ d * u ^ (d - 1) = starRingEnd ℂ u := by
          have hpow : (starRingEnd ℂ u) ^ d = starRingEnd ℂ u * (starRingEnd ℂ u) ^ (d - 1) := by
            rw [← pow_succ', Nat.sub_add_cancel hd]
          have hu' : starRingEnd ℂ u * u = 1 := by rw [mul_comm, hu]
          rw [hpow, mul_assoc, ← mul_pow, hu', one_pow, mul_one]
        have hB : u * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
              ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) =
            starRingEnd ℂ u * (Q.eval (T'.boundary s) *
              ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s)))) := by
          calc u * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
                ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s)))
              = (u ^ d * (starRingEnd ℂ u) ^ (d - 1)) * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
                ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) := by rw [hredL]
            _ = (u ^ d * starRingEnd ℂ (Q.eval (T'.boundary s))) *
                ((starRingEnd ℂ u) ^ (d - 1) * ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s))) := by ring
            _ = ((starRingEnd ℂ u) ^ d * Q.eval (T'.boundary s)) *
                (u ^ (d - 1) * ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s)))) := hA
            _ = ((starRingEnd ℂ u) ^ d * u ^ (d - 1)) * (Q.eval (T'.boundary s) *
                ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s)))) := by ring
            _ = _ := by rw [hredR]
        have hC := congrArg (u * ·) hB
        calc u ^ 2 * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
              ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s)))
            = u * (u * (starRingEnd ℂ (Q.eval (T'.boundary s)) *
              ((d : ℂ) * starRingEnd ℂ (T'.boundary s) * Q.eval (T'.boundary s) + S.eval (T'.boundary s)))) := by ring
          _ = u * (starRingEnd ℂ u * (Q.eval (T'.boundary s) *
              ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s))))) := hC
          _ = (u * starRingEnd ℂ u) * (Q.eval (T'.boundary s) *
              ((d : ℂ) * T'.boundary s * starRingEnd ℂ (Q.eval (T'.boundary s)) + starRingEnd ℂ (S.eval (T'.boundary s)))) := by ring
          _ = _ := by rw [hu, one_mul]
      rw [← hu_sq_eq]
      linear_combination pz * hcomb
    exact hAlgContradiction d hd2 Q Qbar S Sbar hQ_monic hQ_deg hQbar_monic hQbar_deg
      hS_deg hSbar_deg hQbar_not_pow P hP_irred hP_deg0 hP_deg1 hId1 hId2

end

end MagneticBilliards.ModCurve

end ModCurveSection

section ModWindingSection

open scoped BigOperators ContDiff
open MagneticBilliards Polynomial

namespace MagneticBilliards.ModWinding

noncomputable section

def unitTangent (T : Table) (s : ℝ) : ℂ :=
  tangent T s / (‖tangent T s‖ : ℂ)

def normalVec (T : Table) (σ : ℝ) (s : ℝ) : ℂ :=
  (σ : ℂ) * Complex.I * unitTangent T s

def winding (T : Table) (a : ℂ) : ℝ :=
  ∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - a)).im

/-! ### Basic periodicity & smoothness helpers -/

private lemma boundary_periodic_int (T : Table) (k : ℤ) (s : ℝ) :
    T.boundary (s + k) = T.boundary s := by
  simpa using T.boundary_periodic.int_mul k s

private lemma deriv_comp_add_const (f : ℝ → ℂ) (hf : Differentiable ℝ f) (c s : ℝ) :
    deriv (fun t => f (c + t)) s = deriv f (c + s) := by
  have hd : HasDerivAt (fun t => f (c + t)) ((1 : ℝ) • deriv f (c + s)) s :=
    (hf (c + s)).hasDerivAt.scomp s ((hasDerivAt_id s).const_add c)
  simpa using hd.deriv

private lemma deriv_comp_add_right (f : ℝ → ℂ) (hf : Differentiable ℝ f) (c s : ℝ) :
    deriv (fun t => f (t + c)) s = deriv f (s + c) := by
  have hd : HasDerivAt (fun t => f (t + c)) ((1 : ℝ) • deriv f (s + c)) s :=
    (hf (s + c)).hasDerivAt.scomp s ((hasDerivAt_id s).add_const c)
  simpa using hd.deriv

private lemma deriv_comp_sub_const (f : ℝ → ℂ) (hf : Differentiable ℝ f) (c s : ℝ) :
    deriv (fun t => f (c - t)) s = -deriv f (c - s) := by
  have hd : HasDerivAt (fun t => f (c - t)) ((-1 : ℝ) • deriv f (c - s)) s :=
    (hf (c - s)).hasDerivAt.scomp s ((hasDerivAt_id s).const_sub c)
  simpa using hd.deriv

private lemma deriv_boundary_periodic (T : Table) : Function.Periodic (deriv T.boundary) 1 := by
  intro s
  have h1 : (fun t => T.boundary (t + 1)) = T.boundary := funext T.boundary_periodic
  have h2 := deriv_comp_add_right T.boundary (T.boundary_smooth.differentiable (by simp)) 1 s
  rw [h1] at h2
  exact h2.symm

private lemma unitTangent_periodic (T : Table) : Function.Periodic (unitTangent T) 1 := by
  intro s
  simp only [unitTangent, tangent, deriv_boundary_periodic T s]

private lemma unitTangent_smooth (T : Table) : ContDiff ℝ ∞ (unitTangent T) := by
  have hd : ContDiff ℝ ∞ (deriv T.boundary) :=
    contDiffOn_univ.mp (T.boundary_smooth.contDiffOn.deriv_of_isOpen isOpen_univ (by simp))
  have hnorm_pos : ∀ s, deriv T.boundary s ≠ 0 := T.boundary_regular
  have heq : unitTangent T = fun s => (‖deriv T.boundary s‖)⁻¹ • deriv T.boundary s := by
    ext s; simp only [unitTangent, tangent, Complex.real_smul, Complex.ofReal_inv, div_eq_inv_mul]
  rw [heq]
  exact ((ContDiff.norm ℝ hd hnorm_pos).inv (fun s => norm_ne_zero_iff.mpr (hnorm_pos s))).smul hd

private lemma norm_unitTangent (T : Table) (s : ℝ) : ‖unitTangent T s‖ = 1 := by
  have hne : ‖tangent T s‖ ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
  simp [unitTangent, hne]

private lemma unitTangent_ne_zero (T : Table) (s : ℝ) : unitTangent T s ≠ 0 :=
  norm_ne_zero_iff.mp (by rw [norm_unitTangent]; norm_num)

private lemma boundary_eq_iff_sub_int (T : Table) (s₁ s₂ : ℝ) :
    T.boundary s₁ = T.boundary s₂ ↔ ∃ k : ℤ, s₁ - s₂ = k := by
  constructor
  · intro heq
    have hper1 : T.boundary (Int.fract s₁) = T.boundary s₁ := by
      have : s₁ = Int.fract s₁ + (⌊s₁⌋ : ℝ) := (Int.fract_add_floor s₁).symm
      conv_rhs => rw [this]
      exact (boundary_periodic_int T ⌊s₁⌋ (Int.fract s₁)).symm
    have hper2 : T.boundary (Int.fract s₂) = T.boundary s₂ := by
      have : s₂ = Int.fract s₂ + (⌊s₂⌋ : ℝ) := (Int.fract_add_floor s₂).symm
      conv_rhs => rw [this]
      exact (boundary_periodic_int T ⌊s₂⌋ (Int.fract s₂)).symm
    have hfeq : Int.fract s₁ = Int.fract s₂ :=
      T.boundary_simple ⟨Int.fract_nonneg s₁, Int.fract_lt_one s₁⟩
        ⟨Int.fract_nonneg s₂, Int.fract_lt_one s₂⟩ (by rw [hper1, hper2, heq])
    refine ⟨⌊s₁⌋ - ⌊s₂⌋, ?_⟩
    have h1 := Int.fract_add_floor s₁
    have h2 := Int.fract_add_floor s₂
    push_cast; linarith
  · rintro ⟨k, hk⟩
    have h1 : s₁ = s₂ + k := by linarith
    rw [h1]
    exact boundary_periodic_int T k s₂

private lemma boundary_range_eq_image_Icc (T : Table) :
    Set.range T.boundary = T.boundary '' Set.Icc 0 1 := by
  ext z
  constructor
  · rintro ⟨s, rfl⟩
    refine ⟨Int.fract s, ⟨Int.fract_nonneg s, le_of_lt (Int.fract_lt_one s)⟩, ?_⟩
    have hs : s = Int.fract s + (⌊s⌋ : ℝ) := (Int.fract_add_floor s).symm
    conv_rhs => rw [hs]
    exact (boundary_periodic_int T ⌊s⌋ (Int.fract s)).symm
  · rintro ⟨s, _, rfl⟩; exact ⟨s, rfl⟩

/-! ### Part 1: Winding numbers off the boundary (integrality, local constancy, exterior = 0) -/

private lemma winding_exists_int (T : Table) (a : ℂ) (ha : a ∉ Set.range T.boundary) :
    ∃ k : ℤ, winding T a = 2 * Real.pi * (k : ℝ) := by
  have hne : ∀ s : ℝ, T.boundary s - a ≠ 0 := fun s h0 =>
    ha ⟨s, sub_eq_zero.mp h0⟩
  let f : ℝ → ℂ := fun s => deriv T.boundary s / (T.boundary s - a)
  have hf_cont : Continuous f :=
    (T.boundary_smooth.continuous_deriv (by simp)).div
      (T.boundary_smooth.continuous.sub continuous_const) hne
  let F : ℝ → ℂ := fun t => ∫ s in (0 : ℝ)..t, f s
  have hF_deriv : ∀ t : ℝ, HasDerivAt F (f t) t := fun t =>
    intervalIntegral.integral_hasDerivAt_right (hf_cont.intervalIntegrable 0 t)
      hf_cont.aestronglyMeasurable.stronglyMeasurableAtFilter hf_cont.continuousAt
  let g : ℝ → ℂ := fun t => (T.boundary t - a) * Complex.exp (-F t)
  have hg_deriv : ∀ t : ℝ, HasDerivAt g 0 t := by
    intro t
    have h1 : HasDerivAt (fun s => T.boundary s - a) (deriv T.boundary t) t :=
      (T.boundary_smooth.differentiable (by simp) t).hasDerivAt.sub_const a
    have h2 : HasDerivAt (fun s => Complex.exp (-F s)) (Complex.exp (-F t) * (-f t)) t :=
      (hF_deriv t).neg.cexp
    convert h1.mul h2 using 1
    simp only [f]
    field_simp [hne t]
    ring
  have hg_const : g 1 = g 0 :=
    is_const_of_deriv_eq_zero (fun t => (hg_deriv t).differentiableAt) (fun t => (hg_deriv t).deriv) 1 0
  have hper : T.boundary 1 = T.boundary 0 := by simpa using T.boundary_periodic 0
  have hF0 : F 0 = 0 := intervalIntegral.integral_same
  simp only [g, hper, hF0, neg_zero, Complex.exp_zero, mul_one] at hg_const
  have hexp_neg : Complex.exp (-F 1) = 1 :=
    mul_left_cancel₀ (hne 0) (by rw [hg_const, mul_one])
  have hexp : Complex.exp (F 1) = 1 := by
    have hmul : Complex.exp (F 1) * Complex.exp (-F 1) = 1 := by
      rw [← Complex.exp_add, add_neg_cancel, Complex.exp_zero]
    rw [hexp_neg, mul_one] at hmul; exact hmul
  obtain ⟨k, hk⟩ := Complex.exp_eq_one_iff.mp hexp
  refine ⟨k, ?_⟩
  have him : winding T a = (F 1).im := by
    unfold winding
    exact Complex.imCLM.intervalIntegral_comp_comm (hf_cont.intervalIntegrable 0 1)
  rw [him, hk]
  simp [Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
  ring

private lemma continuousOn_winding (T : Table) :
    ContinuousOn (winding T) (Set.range T.boundary)ᶜ := by
  intro a₀ ha₀
  rw [Metric.continuousWithinAt_iff]
  intro ε hε
  have hne : ∀ s ∈ Set.Icc (0 : ℝ) 1, T.boundary s - a₀ ≠ 0 := fun s _ h0 =>
    ha₀ ⟨s, sub_eq_zero.mp h0⟩
  obtain ⟨s_min, hs_min, hmin⟩ := isCompact_Icc.exists_isMinOn
    (Set.nonempty_Icc.mpr (by norm_num : (0 : ℝ) ≤ 1))
    (continuous_norm.comp (T.boundary_smooth.continuous.sub continuous_const)).continuousOn
  let d₀ : ℝ := ‖T.boundary s_min - a₀‖
  have hd₀_pos : 0 < d₀ := norm_pos_iff.mpr (hne s_min hs_min)
  obtain ⟨s_max, _, hmax⟩ := isCompact_Icc.exists_isMaxOn
    (Set.nonempty_Icc.mpr (by norm_num : (0 : ℝ) ≤ 1))
    (continuous_norm.comp (T.boundary_smooth.continuous_deriv (by simp))).continuousOn
  let M : ℝ := ‖deriv T.boundary s_max‖ + 1
  have hM_pos : 0 < M := by positivity
  let δ : ℝ := min (d₀ / 2) (ε * d₀ ^ 2 / (4 * M))
  have hδ_pos : 0 < δ := lt_min (half_pos hd₀_pos) (by positivity)
  refine ⟨δ, hδ_pos, fun a ha hdist => ?_⟩
  have hdist' : ‖a - a₀‖ < δ := by simpa [dist_eq_norm] using hdist
  have hdist_d₀ : ‖a - a₀‖ < d₀ / 2 := hdist'.trans_le (min_le_left _ _)
  have hdist_ε : ‖a - a₀‖ < ε * d₀ ^ 2 / (4 * M) := hdist'.trans_le (min_le_right _ _)
  have hfa : Continuous (fun s => (deriv T.boundary s / (T.boundary s - a)).im) :=
    Complex.continuous_im.comp ((T.boundary_smooth.continuous_deriv (by simp)).div
      (T.boundary_smooth.continuous.sub continuous_const) (fun s h0 => ha ⟨s, sub_eq_zero.mp h0⟩))
  have hfa₀ : Continuous (fun s => (deriv T.boundary s / (T.boundary s - a₀)).im) :=
    Complex.continuous_im.comp ((T.boundary_smooth.continuous_deriv (by simp)).div
      (T.boundary_smooth.continuous.sub continuous_const) (fun s h0 => ha₀ ⟨s, sub_eq_zero.mp h0⟩))
  rw [Real.dist_eq, winding, winding, ← intervalIntegral.integral_sub
    (hfa.intervalIntegrable 0 1) (hfa₀.intervalIntegrable 0 1)]
  have hbd : ∀ s ∈ Set.uIoc (0 : ℝ) 1,
      ‖(deriv T.boundary s / (T.boundary s - a)).im - (deriv T.boundary s / (T.boundary s - a₀)).im‖ ≤
        2 * M * ‖a - a₀‖ / d₀ ^ 2 := by
    intro s hs
    have hs_icc : s ∈ Set.Icc (0 : ℝ) 1 := by
      rw [Set.uIoc_of_le (by norm_num : (0 : ℝ) ≤ 1)] at hs; exact ⟨le_of_lt hs.1, hs.2⟩
    have hga₀ : d₀ ≤ ‖T.boundary s - a₀‖ := hmin hs_icc
    have hga : d₀ / 2 ≤ ‖T.boundary s - a‖ := by
      have htri := norm_sub_norm_le (T.boundary s - a₀) (a - a₀)
      have hsub : (T.boundary s - a₀) - (a - a₀) = T.boundary s - a := by ring
      rw [hsub] at htri
      linarith
    have hga₀_pos : 0 < ‖T.boundary s - a₀‖ := lt_of_lt_of_le hd₀_pos hga₀
    have hga_pos : 0 < ‖T.boundary s - a‖ := lt_of_lt_of_le (half_pos hd₀_pos) hga
    have hdiff : deriv T.boundary s / (T.boundary s - a) - deriv T.boundary s / (T.boundary s - a₀) =
        deriv T.boundary s * (a - a₀) / ((T.boundary s - a) * (T.boundary s - a₀)) := by
      have h1 : T.boundary s - a ≠ 0 := norm_pos_iff.mp hga_pos
      have h2 : T.boundary s - a₀ ≠ 0 := norm_pos_iff.mp hga₀_pos
      field_simp [h1, h2]; ring
    have hnorm_im : ‖(deriv T.boundary s / (T.boundary s - a)).im - (deriv T.boundary s / (T.boundary s - a₀)).im‖ ≤
        ‖deriv T.boundary s / (T.boundary s - a) - deriv T.boundary s / (T.boundary s - a₀)‖ := by
      rw [← Complex.sub_im]; exact Complex.abs_im_le_norm _
    refine hnorm_im.trans ?_
    rw [hdiff, norm_div, norm_mul, norm_mul]
    have hderiv_le : ‖deriv T.boundary s‖ ≤ M := by
      have h1 : ‖deriv T.boundary s‖ ≤ ‖deriv T.boundary s_max‖ := hmax hs_icc
      dsimp only [M]; linarith
    have hden_ge : d₀ ^ 2 / 2 ≤ ‖T.boundary s - a‖ * ‖T.boundary s - a₀‖ := by
      nlinarith [hd₀_pos]
    have hnum_le : ‖deriv T.boundary s‖ * ‖a - a₀‖ ≤ M * ‖a - a₀‖ :=
      mul_le_mul_of_nonneg_right hderiv_le (norm_nonneg _)
    calc ‖deriv T.boundary s‖ * ‖a - a₀‖ / (‖T.boundary s - a‖ * ‖T.boundary s - a₀‖)
        ≤ M * ‖a - a₀‖ / (d₀ ^ 2 / 2) :=
          div_le_div₀ (by positivity) hnum_le (by positivity) hden_ge
      _ = 2 * M * ‖a - a₀‖ / d₀ ^ 2 := by ring
  have hint_le := intervalIntegral.norm_integral_le_of_norm_le_const hbd
  simp only [Real.norm_eq_abs, sub_zero, abs_one, mul_one] at hint_le
  refine hint_le.trans_lt ?_
  have h1 : 2 * M * ‖a - a₀‖ / d₀ ^ 2 < 2 * M * (ε * d₀ ^ 2 / (4 * M)) / d₀ ^ 2 := by
    apply div_lt_div_of_pos_right _ (by positivity)
    exact mul_lt_mul_of_pos_left hdist_ε (by positivity)
  have h2 : 2 * M * (ε * d₀ ^ 2 / (4 * M)) / d₀ ^ 2 = ε / 2 := by
    field_simp [hM_pos.ne', hd₀_pos.ne']; ring
  linarith

private lemma winding_const_on_connected (T : Table) {U : Set ℂ}
    (hU_conn : IsConnected U) (hU_disj : U ⊆ (Set.range T.boundary)ᶜ)
    {a b : ℂ} (ha : a ∈ U) (hb : b ∈ U) : winding T a = winding T b := by
  let S : Set ℂ := {z : ℂ | winding T z = winding T a}
  have hcont : ContinuousOn (winding T) U := (continuousOn_winding T).mono hU_disj
  have hopen : ∀ z ∈ U, ∃ V ∈ nhdsWithin z U, ∀ w ∈ V, winding T w = winding T z := by
    intro z hz
    have hlim := Metric.continuousWithinAt_iff.mp (hcont z hz) Real.pi Real.pi_pos
    obtain ⟨δ, hδ, hball⟩ := hlim
    refine ⟨U ∩ Metric.ball z δ, inter_mem_nhdsWithin U (Metric.ball_mem_nhds z hδ), fun w hw => ?_⟩
    have hlt : |winding T w - winding T z| < Real.pi := by
      simpa [Real.dist_eq] using hball hw.1 hw.2
    obtain ⟨kw, hkw⟩ := winding_exists_int T w (hU_disj hw.1)
    obtain ⟨kz, hkz⟩ := winding_exists_int T z (hU_disj hz)
    rw [hkw, hkz] at hlt ⊢
    have hdiff : 2 * Real.pi * |(kw : ℝ) - (kz : ℝ)| < Real.pi := by
      have : |2 * Real.pi * (kw : ℝ) - 2 * Real.pi * (kz : ℝ)| = 2 * Real.pi * |(kw : ℝ) - (kz : ℝ)| := by
        rw [← mul_sub, abs_mul, abs_of_pos Real.two_pi_pos]
      linarith
    have hlt1 : |(kw : ℝ) - (kz : ℝ)| < 1 := by nlinarith [Real.pi_pos]
    have hkeq : kw = kz := by
      have hcast : |((kw - kz : ℤ) : ℝ)| < 1 := by push_cast; exact hlt1
      have hltZ : |kw - kz| < 1 := by exact_mod_cast hcast
      have := abs_lt.mp hltZ
      omega
    rw [hkeq]
  have hsub : U ⊆ S := by
    have hpre : IsClopen {x : U | winding T x.1 = winding T a} := by
      constructor
      · exact isClosed_eq (hcont.domRestrict) continuous_const
      · rw [isOpen_iff_mem_nhds]
        rintro ⟨z, hz⟩ hza
        obtain ⟨V, hV, hVeq⟩ := hopen z hz
        obtain ⟨W, hW_open, hzW, hWV⟩ := mem_nhdsWithin.mp hV
        refine Filter.mem_of_superset ((hW_open.preimage continuous_subtype_val).mem_nhds hzW) ?_
        rintro ⟨w, hw⟩ hwW
        exact (hVeq w (hWV ⟨hwW, hw⟩)).trans hza
    have hne : ({x : U | winding T x.1 = winding T a} : Set U).Nonempty := ⟨⟨a, ha⟩, rfl⟩
    haveI : ConnectedSpace U := Subtype.connectedSpace hU_conn
    have huniv := (isClopen_iff.mp hpre).resolve_left (Set.nonempty_iff_ne_empty.mp hne)
    intro z hz
    have : (⟨z, hz⟩ : U) ∈ ({x : U | winding T x.1 = winding T a} : Set U) := by rw [huniv]; trivial
    exact this
  exact (hsub hb).symm

theorem winding_eq_zero_of_notMem_closure (T : Table)
    (hExtConn : IsConnected (closure T.interior)ᶜ)
    (a : ℂ) (ha : a ∉ closure T.interior) :
    winding T a = 0 := by
  have hdisj : (closure T.interior)ᶜ ⊆ (Set.range T.boundary)ᶜ := by
    intro z hz hmem
    apply hz
    rw [T.boundary_image] at hmem
    exact frontier_subset_closure hmem
  obtain ⟨R, hR⟩ := T.isBounded_interior.subset_closedBall 0
  have hcl_sub : closure T.interior ⊆ Metric.closedBall 0 R :=
    closure_minimal hR Metric.isClosed_closedBall
  obtain ⟨s_max, _, hmax⟩ := isCompact_Icc.exists_isMaxOn
    (Set.nonempty_Icc.mpr (by norm_num : (0 : ℝ) ≤ 1))
    (continuous_norm.comp (T.boundary_smooth.continuous_deriv (by simp))).continuousOn
  let M : ℝ := ‖deriv T.boundary s_max‖ + 1
  have hM_pos : 0 < M := by positivity
  let R' : ℝ := max R 0
  let a₁ : ℂ := ((R' + M + 1 : ℝ) : ℂ)
  have ha₁_not : a₁ ∉ closure T.interior := by
    intro hmem
    have h1 := hcl_sub hmem
    simp only [Metric.mem_closedBall, dist_zero_right, a₁, Complex.norm_real, Real.norm_eq_abs] at h1
    have hpos : 0 ≤ R' + M + 1 := by dsimp only [R']; linarith [le_max_right R 0]
    rw [abs_of_nonneg hpos] at h1
    linarith [le_max_left R 0]
  have hbd : ∀ s ∈ Set.uIoc (0 : ℝ) 1, ‖(deriv T.boundary s / (T.boundary s - a₁)).im‖ ≤ 1 := by
    intro s hs
    have hs_icc : s ∈ Set.Icc (0 : ℝ) 1 := by
      rw [Set.uIoc_of_le (by norm_num : (0 : ℝ) ≤ 1)] at hs; exact ⟨le_of_lt hs.1, hs.2⟩
    have hγ_le : ‖T.boundary s‖ ≤ R' := by
      have hmem : T.boundary s ∈ closure T.interior := by
        have : T.boundary s ∈ frontier T.interior := by rw [← T.boundary_image]; exact ⟨s, rfl⟩
        exact frontier_subset_closure this
      have h1 : ‖T.boundary s‖ ≤ R := by simpa [Metric.mem_closedBall, dist_zero_right] using hcl_sub hmem
      exact h1.trans (le_max_left R 0)
    have ha₁_norm : ‖a₁‖ = R' + M + 1 := by
      simp only [a₁, Complex.norm_real, Real.norm_eq_abs]
      exact abs_of_nonneg (by dsimp only [R']; linarith [le_max_right R 0])
    have hden_ge : M ≤ ‖T.boundary s - a₁‖ := by
      have htri := norm_sub_norm_le a₁ (T.boundary s)
      rw [norm_sub_rev, ha₁_norm] at htri
      linarith
    have hnum_le : ‖deriv T.boundary s‖ ≤ M := by
      have h1 : ‖deriv T.boundary s‖ ≤ ‖deriv T.boundary s_max‖ := hmax hs_icc
      dsimp only [M]; linarith
    calc ‖(deriv T.boundary s / (T.boundary s - a₁)).im‖
        ≤ ‖deriv T.boundary s / (T.boundary s - a₁)‖ := Complex.abs_im_le_norm _
      _ = ‖deriv T.boundary s‖ / ‖T.boundary s - a₁‖ := norm_div _ _
      _ ≤ M / M := div_le_div₀ (le_of_lt hM_pos) hnum_le hM_pos hden_ge
      _ = 1 := div_self hM_pos.ne'
  have hint_le : |winding T a₁| ≤ 1 := by
    simpa [winding] using intervalIntegral.norm_integral_le_of_norm_le_const hbd
  obtain ⟨k, hk⟩ := winding_exists_int T a₁ (hdisj ha₁_not)
  have hk0 : k = 0 := by
    rw [hk, abs_mul, abs_of_pos Real.two_pi_pos] at hint_le
    have hlt1 : |(k : ℝ)| < 1 := by nlinarith [Real.pi_gt_three]
    have hltZ : |k| < 1 := by exact_mod_cast hlt1
    have := abs_lt.mp hltZ
    omega
  have hw₁ : winding T a₁ = 0 := by rw [hk, hk0]; simp
  rw [winding_const_on_connected T hExtConn hdisj ha ha₁_not, hw₁]

/-! ### Part 2: Unified Jump Formula + Boundary Principal Value (`I(0) = πσ`, `W_in = 2πσ`) -/

private lemma integral_arctan_kernel (σ c δ : ℝ) (hc : c ≠ 0) (hδ : 0 < δ) :
    (∫ t in (-δ)..δ, σ * c / (t ^ 2 + c ^ 2)) = 2 * σ * Real.arctan (δ / c) := by
  have hderiv : ∀ t : ℝ, HasDerivAt (fun x => σ * Real.arctan (x / c)) (σ * c / (t ^ 2 + c ^ 2)) t := by
    intro t
    have h1 : HasDerivAt (fun x => x / c) (1 / c) t := (hasDerivAt_id t).div_const c
    have h2 := (Real.hasDerivAt_arctan (t / c)).comp t h1
    change HasDerivAt (fun x => Real.arctan (x / c)) _ t at h2
    have h3 := h2.const_mul σ
    refine h3.congr_deriv ?_
    have hpos : t ^ 2 + c ^ 2 ≠ 0 := by positivity
    field_simp [hc, hpos]; ring
  have hcont : Continuous (fun t => σ * c / (t ^ 2 + c ^ 2)) :=
    continuous_const.div ((continuous_pow 2).add continuous_const) (fun t => by positivity)
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hderiv t) (hcont.intervalIntegrable _ _)]
  rw [neg_div, Real.arctan_neg]
  ring

private lemma boundary_local_data
    (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s₀ : ℝ) :
    let γ : ℝ → ℂ := fun t => T.boundary (s₀ + t)
    let v₀ : ℂ := deriv T.boundary s₀
    let L : ℝ := ‖v₀‖
    let n₀ : ℂ := normalVec T σ s₀
    let g : ℝ → ℝ → ℝ := fun η t => (deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀)).im
    let glin : ℝ → ℝ → ℝ := fun η t => σ * (η / L) / (t ^ 2 + (η / L) ^ 2)
    let f₀ : ℝ → ℝ := fun s => (deriv T.boundary s / (T.boundary s - T.boundary s₀)).im
    ∃ (δ₀ M₀ : ℝ), 0 < δ₀ ∧ δ₀ ≤ 1 / 4 ∧ 0 < M₀ ∧
      (∀ η t : ℝ, (v₀ / ((t : ℂ) * v₀ - (η : ℂ) * n₀)).im = glin η t) ∧
      (∀ η t : ℝ, |t| ≤ δ₀ → t ≠ 0 → |g η t - glin η t| ≤ M₀) ∧
      (∀ η t : ℝ, |t| ≤ δ₀ → t ≠ 0 → γ t - γ 0 - (η : ℂ) * n₀ ≠ 0) ∧
      (∀ a b : ℝ, -(1 / 2 : ℝ) ≤ a → a ≤ b → b ≤ 1 / 2 → IntervalIntegrable (g 0) MeasureTheory.volume a b) ∧
      IntervalIntegrable f₀ MeasureTheory.volume 0 1 ∧
      ((∫ s in (0 : ℝ)..1, f₀ s) = ∫ t in (-(1 / 2 : ℝ))..(1 / 2), g 0 t) ∧
      (∀ η : ℝ, winding T (T.boundary s₀ + (η : ℂ) * n₀) = ∫ t in (-(1 / 2 : ℝ))..(1 / 2), g η t) := by
  intro γ v₀ L n₀ g glin f₀
  have hγ_smooth : ContDiff ℝ ∞ γ := T.boundary_smooth.comp (contDiff_const.add contDiff_id)
  have hγ_deriv : ∀ t, deriv γ t = deriv T.boundary (s₀ + t) := fun t =>
    deriv_comp_add_const T.boundary (T.boundary_smooth.differentiable (by simp)) s₀ t
  have hγ_per : Function.Periodic γ 1 := fun t => by
    simp only [γ, ← add_assoc]; exact T.boundary_periodic _
  have hγ_ne0 : ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), t ≠ 0 → γ t ≠ γ 0 := by
    intro t ht ht0 heq
    rw [boundary_eq_iff_sub_int] at heq
    rcases heq with ⟨k, hk⟩
    have htk : t = (k : ℝ) := by linarith
    have hk0 : k = 0 := by
      have h1 : -(1 / 2 : ℝ) ≤ (k : ℝ) := by linarith [ht.1]
      have h2 : (k : ℝ) ≤ 1 / 2 := by linarith [ht.2]
      have : -1 < k ∧ k < 1 := ⟨by exact_mod_cast (by linarith : (-1 : ℝ) < k),
        by exact_mod_cast (by linarith : (k : ℝ) < 1)⟩
      omega
    exact ht0 (by rw [htk, hk0]; norm_num)
  have hv₀_ne : v₀ ≠ 0 := T.boundary_regular s₀
  have hL_pos : 0 < L := norm_pos_iff.mpr hv₀_ne
  have hn₀_eq : n₀ = (σ : ℂ) * Complex.I * (v₀ / (L : ℂ)) := rfl
  -- Lipschitz bounds on γ' and Taylor remainder on [-1/2, 1/2]
  have hγ'_smooth : ContDiff ℝ ∞ (deriv γ) :=
    contDiffOn_univ.mp (hγ_smooth.contDiffOn.deriv_of_isOpen isOpen_univ (by simp))
  obtain ⟨t_max, _, ht_max⟩ := isCompact_Icc.exists_isMaxOn
    (Set.nonempty_Icc.mpr (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2))
    (continuous_norm.comp (hγ'_smooth.continuous_deriv (by simp))).continuousOn
  let C₁ : ℝ := ‖deriv (deriv γ) t_max‖ + 1
  have hC₁_pos : 0 < C₁ := by positivity
  have hB_bound : ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), ‖deriv γ t - v₀‖ ≤ C₁ * |t| := by
    intro t ht
    have hv₀' : deriv γ 0 = v₀ := by simp [hγ_deriv, v₀]
    rw [← hv₀']
    have hmem : ∀ x ∈ Set.Icc (min 0 t) (max 0 t), ‖deriv (deriv γ) x‖ ≤ C₁ := by
      intro x hx
      have hx_icc : x ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) :=
        ⟨(le_min (by norm_num) ht.1).trans hx.1, hx.2.trans (max_le (by norm_num) ht.2)⟩
      have h1 : ‖deriv (deriv γ) x‖ ≤ ‖deriv (deriv γ) t_max‖ := ht_max hx_icc
      dsimp only [C₁]; linarith
    have hcont : Continuous (deriv (deriv γ)) := hγ'_smooth.continuous_deriv (by simp)
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => (hγ'_smooth.differentiable (by simp) x).hasDerivAt)
      (hcont.intervalIntegrable 0 t)
    rw [← hftc]
    have hbd_u : ∀ x ∈ Set.uIoc 0 t, ‖deriv (deriv γ) x‖ ≤ C₁ := fun x hx =>
      hmem x (Set.Ioc_subset_Icc_self hx)
    simpa [sub_zero] using intervalIntegral.norm_integral_le_of_norm_le_const hbd_u
  have hA_bound : ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), ‖γ t - γ 0 - (t : ℂ) * v₀‖ ≤ C₁ * t ^ 2 := by
    intro t ht
    let h : ℝ → ℂ := fun x => γ x - γ 0 - (x : ℂ) * v₀
    have hh_deriv : ∀ x : ℝ, HasDerivAt h (deriv γ x - v₀) x := fun x => by
      have h1 := (hγ_smooth.differentiable (by simp) x).hasDerivAt.sub_const (γ 0)
      have h2 : HasDerivAt (fun y : ℝ => (y : ℂ) * v₀) ((1 : ℂ) * v₀) x :=
        Complex.ofRealCLM.hasDerivAt.mul_const v₀
      convert h1.sub h2 using 1
      ring
    have hcont : Continuous (fun x => deriv γ x - v₀) :=
      (hγ_smooth.continuous_deriv (by simp)).sub continuous_const
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => hh_deriv x) (hcont.intervalIntegrable 0 t)
    have hh0 : h 0 = 0 := by simp [h]
    rw [hh0, sub_zero] at hftc
    change ‖h t‖ ≤ C₁ * t ^ 2
    rw [← hftc]
    have hbd_u : ∀ x ∈ Set.uIoc 0 t, ‖deriv γ x - v₀‖ ≤ C₁ * |t| := by
      intro x hx
      have hx_icc : x ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) :=
        ⟨(le_min (by norm_num) ht.1).trans (le_of_lt hx.1), hx.2.trans (max_le (by norm_num) ht.2)⟩
      have hx_le : |x| ≤ |t| := by
        rw [abs_le]
        rcases le_total 0 t with ht0 | ht0
        · rw [Set.uIoc_of_le ht0] at hx; rw [abs_of_nonneg ht0]; constructor <;> linarith [hx.1, hx.2]
        · rw [Set.uIoc_of_ge ht0] at hx; rw [abs_of_nonpos ht0]; constructor <;> linarith [hx.1, hx.2]
      exact (hB_bound x hx_icc).trans (mul_le_mul_of_nonneg_left hx_le (le_of_lt hC₁_pos))
    have hnorm := intervalIntegral.norm_integral_le_of_norm_le_const hbd_u
    simpa [sub_zero, sq, mul_assoc] using hnorm
  -- Uniform comparison bound between g(t, η) and g_lin(t, η) on |t| ≤ δ₀!
  let δ₀ : ℝ := min (1 / 4 : ℝ) (L / (2 * C₁))
  have hδ₀_pos : 0 < δ₀ := lt_min (by norm_num) (by positivity)
  have hδ₀_le_quarter : δ₀ ≤ 1 / 4 := min_le_left _ _
  have hglin_eq : ∀ η t : ℝ, (v₀ / ((t : ℂ) * v₀ - (η : ℂ) * n₀)).im = glin η t := by
    intro η t
    have hσ_sq : σ ^ 2 = 1 := by rcases hσ with rfl | rfl <;> norm_num
    have hden_eq : (t : ℂ) * v₀ - (η : ℂ) * n₀ = ((t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I) * v₀ := by
      rw [hn₀_eq]; push_cast; ring
    rw [hden_eq, mul_comm _ v₀, div_mul_eq_div_div, div_self hv₀_ne]
    by_cases h0 : t = 0 ∧ η = 0
    · rcases h0 with ⟨rfl, rfl⟩; simp [glin]
    · have hsq_pos : t ^ 2 + (η * σ / L) ^ 2 ≠ 0 := by
        have hpos : 0 < t ^ 2 + (η * σ / L) ^ 2 := by
          by_cases ht : t = 0
          · have hη : η ≠ 0 := fun h => h0 ⟨ht, h⟩
            have hσn : σ ≠ 0 := by rcases hσ with rfl | rfl <;> norm_num
            have : (η * σ / L) ^ 2 > 0 := by positivity
            linarith [sq_nonneg t]
          · have : t ^ 2 > 0 := by positivity
            linarith [sq_nonneg (η * σ / L)]
        exact hpos.ne'
      have hsq_eq : t ^ 2 + (η * σ / L) ^ 2 = t ^ 2 + (η / L) ^ 2 := by
        have : (η * σ / L) ^ 2 = (η / L) ^ 2 * σ ^ 2 := by ring
        rw [this, hσ_sq, mul_one]
      have hinv : (1 : ℂ) / ((t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I) =
          ((t : ℂ) + ((η * σ / L : ℝ) : ℂ) * Complex.I) / ((t ^ 2 + (η * σ / L) ^ 2 : ℝ) : ℂ) := by
        have hneC : (t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I ≠ 0 := by
          intro hzero
          have hre := congrArg Complex.re hzero
          have him := congrArg Complex.im hzero
          simp only [Complex.sub_re, Complex.sub_im, Complex.mul_re, Complex.mul_im,
            Complex.ofReal_re, Complex.ofReal_im, Complex.I_re, Complex.I_im,
            Complex.zero_re, Complex.zero_im, mul_zero, mul_one, sub_zero, add_zero, zero_add] at hre him
          rw [hre, show η * σ / L = 0 by linarith] at hsq_pos
          norm_num at hsq_pos
        rw [div_eq_div_iff hneC (Complex.ofReal_ne_zero.mpr hsq_pos)]
        push_cast; ring_nf; rw [Complex.I_sq]; ring
      rw [hinv, Complex.div_ofReal_im, hsq_eq]
      simp [glin, mul_div_assoc]
      ring
  have hlin_norm : ∀ η t : ℝ, ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖ ≥ L * |t| := by
    intro η t
    have hden_eq : (t : ℂ) * v₀ - (η : ℂ) * n₀ = ((t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I) * v₀ := by
      rw [hn₀_eq]; push_cast; ring
    rw [hden_eq, norm_mul]
    have h1 : |t| ≤ ‖(t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I‖ := by
      calc |t| = |((t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I).re| := by simp
        _ ≤ ‖(t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I‖ := Complex.abs_re_le_norm _
    calc L * |t| = |t| * ‖v₀‖ := by ring
      _ ≤ ‖(t : ℂ) - ((η * σ / L : ℝ) : ℂ) * Complex.I‖ * ‖v₀‖ :=
        mul_le_mul_of_nonneg_right h1 (norm_nonneg _)
  have hden_lower : ∀ η t : ℝ, |t| ≤ δ₀ → (L / 2) * |t| ≤ ‖γ t - γ 0 - (η : ℂ) * n₀‖ := by
    intro η t ht
    have ht_icc : t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) := by
      rw [abs_le] at ht; constructor <;> linarith [hδ₀_le_quarter]
    have hlin_ge : L * |t| ≤ ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖ := hlin_norm η t
    have hA_le : ‖γ t - γ 0 - (t : ℂ) * v₀‖ ≤ (L / 2) * |t| := by
      have h1 := hA_bound t ht_icc
      have h2 : C₁ * |t| ≤ L / 2 := by
        have hδL : δ₀ ≤ L / (2 * C₁) := min_le_right _ _
        have : C₁ * δ₀ ≤ L / 2 := by
          have := mul_le_mul_of_nonneg_left hδL (le_of_lt hC₁_pos)
          have heq : C₁ * (L / (2 * C₁)) = L / 2 := by field_simp [hC₁_pos.ne']
          linarith
        nlinarith [hC₁_pos]
      have htsq : t ^ 2 = |t| * |t| := by rw [← sq_abs, sq]
      rw [htsq] at h1
      nlinarith [abs_nonneg t]
    have hsplit : γ t - γ 0 - (η : ℂ) * n₀ =
        ((t : ℂ) * v₀ - (η : ℂ) * n₀) + (γ t - γ 0 - (t : ℂ) * v₀) := by ring
    have htri := norm_sub_norm_le ((t : ℂ) * v₀ - (η : ℂ) * n₀) (-(γ t - γ 0 - (t : ℂ) * v₀))
    rw [sub_neg_eq_add, norm_neg, ← hsplit] at htri
    linarith
  let M₀ : ℝ := 4 * C₁ / L
  have hM₀_pos : 0 < M₀ := by positivity
  have hdiff_bound : ∀ η t : ℝ, |t| ≤ δ₀ → t ≠ 0 → |g η t - glin η t| ≤ M₀ := by
    intro η t ht ht0
    have ht_icc : t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) := by
      rw [abs_le] at ht; constructor <;> linarith [hδ₀_le_quarter]
    have hlin_ge : L * |t| ≤ ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖ := hlin_norm η t
    have hlin_pos : 0 < ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖ :=
      lt_of_lt_of_le (mul_pos hL_pos (abs_pos.mpr ht0)) hlin_ge
    have hden_ge : (L / 2) * |t| ≤ ‖γ t - γ 0 - (η : ℂ) * n₀‖ := hden_lower η t ht
    have hden_pos : 0 < ‖γ t - γ 0 - (η : ℂ) * n₀‖ :=
      lt_of_lt_of_le (mul_pos (half_pos hL_pos) (abs_pos.mpr ht0)) hden_ge
    have hcomp : |g η t - glin η t| ≤
        ‖deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀) - v₀ / ((t : ℂ) * v₀ - (η : ℂ) * n₀)‖ := by
      rw [← hglin_eq η t, ← Complex.sub_im]; exact Complex.abs_im_le_norm _
    refine hcomp.trans ?_
    have hne1 : γ t - γ 0 - (η : ℂ) * n₀ ≠ 0 := norm_pos_iff.mp hden_pos
    have hne2 : (t : ℂ) * v₀ - (η : ℂ) * n₀ ≠ 0 := norm_pos_iff.mp hlin_pos
    have hdecomp : deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀) - v₀ / ((t : ℂ) * v₀ - (η : ℂ) * n₀) =
        (deriv γ t - v₀) / (γ t - γ 0 - (η : ℂ) * n₀) -
        v₀ * (γ t - γ 0 - (t : ℂ) * v₀) / ((γ t - γ 0 - (η : ℂ) * n₀) * ((t : ℂ) * v₀ - (η : ℂ) * n₀)) := by
      rw [div_sub_div _ _ hne1 hne2, div_sub_div _ _ hne1 (mul_ne_zero hne1 hne2)]
      rw [div_eq_div_iff (mul_ne_zero hne1 hne2) (mul_ne_zero hne1 (mul_ne_zero hne1 hne2))]
      ring
    rw [hdecomp]
    refine (norm_sub_le _ _).trans ?_
    have ht1 : ‖(deriv γ t - v₀) / (γ t - γ 0 - (η : ℂ) * n₀)‖ ≤ 2 * C₁ / L := by
      rw [norm_div]
      calc ‖deriv γ t - v₀‖ / ‖γ t - γ 0 - (η : ℂ) * n₀‖
          ≤ (C₁ * |t|) / ((L / 2) * |t|) :=
            div_le_div₀ (by positivity) (hB_bound t ht_icc) (by positivity) hden_ge
        _ = 2 * C₁ / L := by field_simp [hL_pos.ne', (abs_pos.mpr ht0).ne']
    have ht2 : ‖v₀ * (γ t - γ 0 - (t : ℂ) * v₀) /
        ((γ t - γ 0 - (η : ℂ) * n₀) * ((t : ℂ) * v₀ - (η : ℂ) * n₀))‖ ≤ 2 * C₁ / L := by
      rw [norm_div, norm_mul, norm_mul]
      have hprod_ge : ((L / 2) * |t|) * (L * |t|) ≤
          ‖γ t - γ 0 - (η : ℂ) * n₀‖ * ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖ :=
        mul_le_mul hden_ge hlin_ge (by positivity) (norm_nonneg _)
      have hnum_le : ‖v₀‖ * ‖γ t - γ 0 - (t : ℂ) * v₀‖ ≤ L * (C₁ * t ^ 2) :=
        mul_le_mul_of_nonneg_left (hA_bound t ht_icc) (le_of_lt hL_pos)
      calc ‖v₀‖ * ‖γ t - γ 0 - (t : ℂ) * v₀‖ /
            (‖γ t - γ 0 - (η : ℂ) * n₀‖ * ‖(t : ℂ) * v₀ - (η : ℂ) * n₀‖)
          ≤ (L * (C₁ * t ^ 2)) / (((L / 2) * |t|) * (L * |t|)) :=
            div_le_div₀ (by positivity) hnum_le (by positivity) hprod_ge
        _ = 2 * C₁ / L := by
            rw [show t ^ 2 = |t| * |t| from (sq_abs t).symm.trans (sq |t|)]
            field_simp [hL_pos.ne', (abs_pos.mpr ht0).ne']
    have hsum : 2 * C₁ / L + 2 * C₁ / L = M₀ := by dsimp only [M₀]; ring
    linarith
  have hden_ne_small : ∀ η t : ℝ, |t| ≤ δ₀ → t ≠ 0 → γ t - γ 0 - (η : ℂ) * n₀ ≠ 0 := by
    intro η t ht ht0
    exact norm_pos_iff.mp (lt_of_lt_of_le (mul_pos (half_pos hL_pos) (abs_pos.mpr ht0)) (hden_lower η t ht))
  -- Global bound on g 0 on [-1/2, 1/2] ⇒ IntervalIntegrable g 0 (-1/2) (1/2) and f₀ on [0, 1]!
  have hg0_bd : ∃ B : ℝ, ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), ‖g 0 t‖ ≤ B := by
    let K : Set ℝ := Set.Icc (-(1 / 2 : ℝ)) (-δ₀) ∪ Set.Icc δ₀ (1 / 2)
    have hK_comp : IsCompact K := isCompact_Icc.union isCompact_Icc
    have hK_cont : ContinuousOn (fun t => ‖g 0 t‖) K := by
      refine continuous_norm.comp_continuousOn ?_
      refine Complex.continuous_im.comp_continuousOn ?_
      refine ContinuousOn.div (hγ_smooth.continuous_deriv (by simp)).continuousOn
        ((hγ_smooth.continuous.sub continuous_const).sub continuous_const).continuousOn ?_
      intro t ht hsub
      have ht_icc : t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) := by
        rcases ht with h1 | h2
        · exact ⟨h1.1, h1.2.trans (by linarith)⟩
        · exact ⟨(by linarith : -(1 / 2 : ℝ) ≤ δ₀).trans h2.1, h2.2⟩
      have ht0 : t ≠ 0 := by
        rcases ht with h1 | h2
        · linarith [h1.2]
        · linarith [h2.1]
      have : γ t = γ 0 := sub_eq_zero.mp (by simpa using hsub)
      exact hγ_ne0 t ht_icc ht0 this
    have hK_ne : K.Nonempty := ⟨1 / 2, Or.inr ⟨by linarith [hδ₀_le_quarter], le_rfl⟩⟩
    obtain ⟨tK, _, htK⟩ := hK_comp.exists_isMaxOn hK_ne hK_cont
    refine ⟨max M₀ ‖g 0 tK‖, fun t ht => ?_⟩
    by_cases hsmall : |t| ≤ δ₀
    · by_cases ht0 : t = 0
      · subst ht0
        have h0 : ‖g 0 0‖ = 0 := by simp [g]
        rw [h0]; exact le_max_of_le_left (le_of_lt hM₀_pos)
      · have h1 := hdiff_bound 0 t hsmall ht0
        simp only [glin, zero_div, mul_zero, sub_zero] at h1
        exact (by simpa [Real.norm_eq_abs] using h1 : ‖g 0 t‖ ≤ M₀).trans (le_max_left _ _)
    · have htK_mem : t ∈ K := by
        rw [not_le, lt_abs] at hsmall
        rcases hsmall with hpos | hneg
        · exact Or.inr ⟨le_of_lt hpos, ht.2⟩
        · exact Or.inl ⟨ht.1, by linarith⟩
      exact (htK htK_mem).trans (le_max_right _ _)
  obtain ⟨B₀, hB₀⟩ := hg0_bd
  have hg0_meas : Measurable (g 0) :=
    Complex.continuous_im.measurable.comp
      ((hγ_smooth.continuous_deriv (by simp)).measurable.div
        (((hγ_smooth.continuous.sub continuous_const).sub continuous_const).measurable))
  have hg0_int : ∀ a b : ℝ, -(1 / 2 : ℝ) ≤ a → a ≤ b → b ≤ 1 / 2 →
      IntervalIntegrable (g 0) MeasureTheory.volume a b := by
    intro a b ha hab hb
    have hio : MeasureTheory.IntegrableOn (g 0) (Set.uIcc a b) MeasureTheory.volume := by
      refine (MeasureTheory.integrableOn_const (C := B₀) (hs := measure_Icc_lt_top.ne)).mono'
        hg0_meas.aestronglyMeasurable ?_
      filter_upwards [MeasureTheory.ae_restrict_mem measurableSet_Icc] with t ht
      rw [min_eq_left hab, max_eq_right hab] at ht
      exact hB₀ t ⟨ha.trans ht.1, ht.2.trans hb⟩
    exact hio.intervalIntegrable
  have hf₀_per : Function.Periodic f₀ 1 := fun s => by
    simp only [f₀, deriv_boundary_periodic T s, T.boundary_periodic s]
  have hg0_eq_f₀ : ∀ t, g 0 t = f₀ (s₀ + t) := fun t => by
    simp [g, f₀, γ, hγ_deriv]
  have hf₀_int : IntervalIntegrable f₀ MeasureTheory.volume 0 1 := by
    have hf₀_meas : Measurable f₀ :=
      Complex.continuous_im.measurable.comp
        ((T.boundary_smooth.continuous_deriv (by simp)).measurable.div
          ((T.boundary_smooth.continuous.sub continuous_const).measurable))
    have hf₀_bd : ∀ s : ℝ, ‖f₀ s‖ ≤ B₀ := by
      intro s
      let u := Int.fract (s - s₀ + 1 / 2) - 1 / 2
      have hu_mem : u ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) :=
        ⟨by dsimp only [u]; linarith [Int.fract_nonneg (s - s₀ + 1 / 2)],
         by dsimp only [u]; linarith [Int.fract_lt_one (s - s₀ + 1 / 2)]⟩
      have hshift : s = (s₀ + u) + (⌊s - s₀ + 1 / 2⌋ : ℤ) := by
        have h := Int.fract_add_floor (s - s₀ + 1 / 2)
        dsimp only [u]; linarith
      have hfeq : f₀ s = g 0 u := by
        rw [hshift, show f₀ ((s₀ + u) + (⌊s - s₀ + 1 / 2⌋ : ℤ)) = f₀ (s₀ + u) from by
          simpa using hf₀_per.int_mul ⌊s - s₀ + 1 / 2⌋ (s₀ + u), ← hg0_eq_f₀ u]
      rw [hfeq]
      exact hB₀ u hu_mem
    have hio : MeasureTheory.IntegrableOn f₀ (Set.uIcc (0 : ℝ) 1) MeasureTheory.volume := by
      refine (MeasureTheory.integrableOn_const (C := B₀) (hs := measure_Icc_lt_top.ne)).mono'
        hf₀_meas.aestronglyMeasurable ?_
      filter_upwards with s
      exact hf₀_bd s
    exact hio.intervalIntegrable
  have hint_shift_0 : (∫ s in (0 : ℝ)..1, f₀ s) = ∫ t in (-(1 / 2 : ℝ))..(1 / 2), g 0 t := by
    have h1 := hf₀_per.intervalIntegral_add_eq 0 (s₀ - 1 / 2)
    rw [zero_add, show s₀ - 1 / 2 + 1 = s₀ + 1 / 2 by ring] at h1
    rw [h1]
    have h2 := intervalIntegral.integral_comp_add_right f₀ s₀ (a := -(1 / 2 : ℝ)) (b := 1 / 2)
    rw [show -(1 / 2 : ℝ) + s₀ = s₀ - 1 / 2 by ring, show (1 / 2 : ℝ) + s₀ = s₀ + 1 / 2 by ring] at h2
    rw [← h2]
    refine intervalIntegral.integral_congr fun t _ => ?_
    rw [hg0_eq_f₀, add_comm]
  have hint_shift_η : ∀ η : ℝ,
      winding T (T.boundary s₀ + (η : ℂ) * n₀) = ∫ t in (-(1 / 2 : ℝ))..(1 / 2), g η t := by
    intro η
    let fη : ℝ → ℝ := fun s => (deriv T.boundary s / (T.boundary s - (T.boundary s₀ + (η : ℂ) * n₀))).im
    have hfη_per : Function.Periodic fη 1 := fun s => by
      simp only [fη, deriv_boundary_periodic T s, T.boundary_periodic s]
    have h1 := hfη_per.intervalIntegral_add_eq 0 (s₀ - 1 / 2)
    rw [zero_add, show s₀ - 1 / 2 + 1 = s₀ + 1 / 2 by ring] at h1
    change ∫ s in (0 : ℝ)..1, fη s = _
    rw [h1]
    have h2 := intervalIntegral.integral_comp_add_right fη s₀ (a := -(1 / 2 : ℝ)) (b := 1 / 2)
    rw [show -(1 / 2 : ℝ) + s₀ = s₀ - 1 / 2 by ring, show (1 / 2 : ℝ) + s₀ = s₀ + 1 / 2 by ring] at h2
    rw [← h2]
    refine intervalIntegral.integral_congr fun t _ => ?_
    simp only [fη, g, γ, hγ_deriv, add_zero, add_comm t s₀, sub_add_eq_sub_sub]
  exact ⟨δ₀, M₀, hδ₀_pos, hδ₀_le_quarter, hM₀_pos, hglin_eq, hdiff_bound, hden_ne_small,
    hg0_int, hf₀_int, hint_shift_0, hint_shift_η⟩

private lemma boundary_limit_and_pv
    (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s₀ : ℝ) :
    let f₀ : ℝ → ℝ := fun s => (deriv T.boundary s / (T.boundary s - T.boundary s₀)).im
    IntervalIntegrable f₀ MeasureTheory.volume 0 1 ∧
    Filter.Tendsto (fun η : ℝ => winding T (T.boundary s₀ + (η : ℂ) * normalVec T σ s₀))
      (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((∫ s in (0 : ℝ)..1, f₀ s) + Real.pi * σ)) ∧
    Filter.Tendsto (fun η : ℝ => winding T (T.boundary s₀ + (η : ℂ) * normalVec T σ s₀))
      (nhdsWithin (0 : ℝ) (Set.Iio (0 : ℝ))) (nhds ((∫ s in (0 : ℝ)..1, f₀ s) - Real.pi * σ)) := by
  intro f₀
  let γ : ℝ → ℂ := fun t => T.boundary (s₀ + t)
  have hγ_smooth : ContDiff ℝ ∞ γ := T.boundary_smooth.comp (contDiff_const.add contDiff_id)
  have hγ_deriv : ∀ t, deriv γ t = deriv T.boundary (s₀ + t) := fun t =>
    deriv_comp_add_const T.boundary (T.boundary_smooth.differentiable (by simp)) s₀ t
  have hγ_ne0 : ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), t ≠ 0 → γ t ≠ γ 0 := by
    intro t ht ht0 heq
    rw [boundary_eq_iff_sub_int] at heq
    rcases heq with ⟨k, hk⟩
    have htk : t = (k : ℝ) := by linarith
    have hk0 : k = 0 := by
      have h1 : -(1 / 2 : ℝ) ≤ (k : ℝ) := by linarith [ht.1]
      have h2 : (k : ℝ) ≤ 1 / 2 := by linarith [ht.2]
      have : -1 < k ∧ k < 1 := ⟨by exact_mod_cast (by linarith : (-1 : ℝ) < k),
        by exact_mod_cast (by linarith : (k : ℝ) < 1)⟩
      omega
    exact ht0 (by rw [htk, hk0]; norm_num)
  let v₀ : ℂ := deriv T.boundary s₀
  let L : ℝ := ‖v₀‖
  have hv₀_ne : v₀ ≠ 0 := T.boundary_regular s₀
  have hL_pos : 0 < L := norm_pos_iff.mpr hv₀_ne
  let n₀ : ℂ := normalVec T σ s₀
  have hn₀_eq : n₀ = (σ : ℂ) * Complex.I * (v₀ / (L : ℂ)) := rfl
  let g : ℝ → ℝ → ℝ := fun η t => (deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀)).im
  let glin : ℝ → ℝ → ℝ := fun η t => σ * (η / L) / (t ^ 2 + (η / L) ^ 2)
  obtain ⟨δ₀, M₀, hδ₀_pos, hδ₀_le_quarter, hM₀_pos, hglin_eq, hdiff_bound, hden_ne_small,
    hg0_int, hf₀_int, hint_shift_0, hint_shift_η⟩ := boundary_local_data T σ hσ s₀
  -- Now prove BOTH Tendsto limits simultaneously via an ε-δ argument!
  have hTendsto_both : ∀ (sgn : ℝ), (sgn = 1 ∨ sgn = -1) →
      ∀ ε > 0, ∃ η₁ > 0, ∀ η : ℝ, 0 < sgn * η → sgn * η < η₁ →
        |winding T (T.boundary s₀ + (η : ℂ) * n₀) - ((∫ s in (0 : ℝ)..1, f₀ s) + sgn * Real.pi * σ)| < ε := by
    intro sgn hsgn ε hε
    let δ : ℝ := min δ₀ (ε / (16 * M₀))
    have hδ_pos : 0 < δ := lt_min hδ₀_pos (by positivity)
    have hδ_le_δ₀ : δ ≤ δ₀ := min_le_left _ _
    have hδ_lt_half : δ < 1 / 2 := hδ_le_δ₀.trans_lt (hδ₀_le_quarter.trans_lt (by norm_num))
    have h4δM : 4 * δ * M₀ ≤ ε / 4 := by
      have h1 : δ ≤ ε / (16 * M₀) := min_le_right _ _
      have h2 := mul_le_mul_of_nonneg_left h1 (by positivity : (0 : ℝ) ≤ 4 * M₀)
      have h3 : 4 * M₀ * (ε / (16 * M₀)) = ε / 4 := by field_simp [hM₀_pos.ne']; ring
      linarith
    -- Compact outer set K_δ = [-1/2, -δ] ∪ [δ, 1/2] where γ t ≠ γ 0
    let Kδ : Set ℝ := Set.Icc (-(1 / 2 : ℝ)) (-δ) ∪ Set.Icc δ (1 / 2)
    have hKδ_comp : IsCompact Kδ := isCompact_Icc.union isCompact_Icc
    have hKδ_ne : Kδ.Nonempty := ⟨1 / 2, Or.inr ⟨le_of_lt hδ_lt_half, le_rfl⟩⟩
    obtain ⟨t_min, ht_min, hmin_K⟩ := hKδ_comp.exists_isMinOn hKδ_ne
      (continuous_norm.comp (hγ_smooth.continuous.sub (continuous_const (y := γ 0)))).continuousOn
    let dK : ℝ := ‖γ t_min - γ 0‖
    have hdK_pos : 0 < dK := by
      refine norm_pos_iff.mpr (sub_ne_zero.mpr (hγ_ne0 t_min ?_ ?_))
      · rcases ht_min with h1 | h2
        · exact ⟨h1.1, h1.2.trans (by linarith)⟩
        · exact ⟨(by linarith : -(1 / 2 : ℝ) ≤ δ).trans h2.1, h2.2⟩
      · rcases ht_min with h1 | h2
        · linarith [h1.2]
        · linarith [h2.1]
    obtain ⟨t_dmax, _, hmax_d⟩ := isCompact_Icc.exists_isMaxOn
      (Set.nonempty_Icc.mpr (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2))
      (continuous_norm.comp (hγ_smooth.continuous_deriv (by simp))).continuousOn
    let Md : ℝ := ‖deriv γ t_dmax‖ + 1
    have hMd_pos : 0 < Md := by positivity
    -- Also find η_arc > 0 so |2 * σ * arctan(δ * L / η) - sgn * π * σ| < ε / 4 for 0 < sgn * η < η_arc
    have harctan_lim : ∃ η_arc > 0, ∀ η : ℝ, 0 < sgn * η → sgn * η < η_arc →
        |2 * σ * Real.arctan (δ / (η / L)) - sgn * Real.pi * σ| < ε / 4 := by
      rcases hsgn with rfl | rfl
      · have htend : Filter.Tendsto (fun η : ℝ => 2 * σ * Real.arctan (δ * L * η⁻¹))
            (nhdsWithin 0 (Set.Ioi 0)) (nhds (2 * σ * (Real.pi / 2))) := by
          refine Filter.Tendsto.const_mul (2 * σ) ?_
          refine (Real.tendsto_arctan_atTop.mono_right nhdsWithin_le_nhds).comp ?_
          exact Filter.Tendsto.const_mul_atTop (mul_pos hδ_pos hL_pos) tendsto_inv_nhdsGT_zero
        rw [Metric.tendsto_nhdsWithin_nhds] at htend
        obtain ⟨η_arc, hη_arc, hlt⟩ := htend (ε / 4) (by positivity)
        refine ⟨η_arc, hη_arc, fun η hpos hltη => ?_⟩
        have hη_pos : 0 < η := by linarith
        have h1 := hlt hη_pos (by rw [Real.dist_eq, sub_zero, abs_of_pos hη_pos]; linarith)
        have hEq1 : δ / (η / L) = δ * L * η⁻¹ := by rw [div_div_eq_mul_div, div_eq_mul_inv]
        have hEq2 : 2 * σ * (Real.pi / 2) = 1 * Real.pi * σ := by ring
        rw [hEq1, ← hEq2]; simpa [Real.dist_eq] using h1
      · have htend : Filter.Tendsto (fun η : ℝ => 2 * σ * Real.arctan (δ * L * η⁻¹))
            (nhdsWithin 0 (Set.Iio 0)) (nhds (2 * σ * (-(Real.pi / 2)))) := by
          refine Filter.Tendsto.const_mul (2 * σ) ?_
          refine (Real.tendsto_arctan_atBot.mono_right nhdsWithin_le_nhds).comp ?_
          exact Filter.Tendsto.const_mul_atBot (mul_pos hδ_pos hL_pos) tendsto_inv_nhdsLT_zero
        rw [Metric.tendsto_nhdsWithin_nhds] at htend
        obtain ⟨η_arc, hη_arc, hlt⟩ := htend (ε / 4) (by positivity)
        refine ⟨η_arc, hη_arc, fun η hpos hltη => ?_⟩
        have hη_neg : η < 0 := by linarith
        have h1 := hlt hη_neg (by rw [Real.dist_eq, sub_zero, abs_of_neg hη_neg]; linarith)
        have hEq1 : δ / (η / L) = δ * L * η⁻¹ := by rw [div_div_eq_mul_div, div_eq_mul_inv]
        have hEq2 : 2 * σ * (-(Real.pi / 2)) = -1 * Real.pi * σ := by ring
        rw [hEq1, ← hEq2]; simpa [Real.dist_eq] using h1
    obtain ⟨η_arc, hη_arc_pos, hη_arc⟩ := harctan_lim
    let η₁ : ℝ := min η_arc (min (dK / 2) (ε * dK ^ 2 / (16 * Md)))
    have hη₁_pos : 0 < η₁ := lt_min hη_arc_pos (lt_min (half_pos hdK_pos) (by positivity))
    refine ⟨η₁, hη₁_pos, fun η hpos hltη => ?_⟩
    have hη_abs : |η| = sgn * η := by
      rcases hsgn with rfl | rfl
      · rw [one_mul] at hpos ⊢; exact abs_of_pos hpos
      · rw [neg_one_mul] at hpos ⊢; exact abs_of_neg (by linarith)
    have hη_ne : η ≠ 0 := by intro h0; rw [h0, mul_zero] at hpos; exact lt_irrefl 0 hpos
    have hη_lt_arc : sgn * η < η_arc := hltη.trans_le (min_le_left _ _)
    have hη_lt_dK : |η| < dK / 2 := by rw [hη_abs]; exact hltη.trans_le ((min_le_right _ _).trans (min_le_left _ _))
    have hη_lt_ε : |η| < ε * dK ^ 2 / (16 * Md) := by
      rw [hη_abs]; exact hltη.trans_le ((min_le_right _ _).trans (min_le_right _ _))
    have hn₀_norm : ‖n₀‖ = 1 := by
      rw [hn₀_eq, norm_mul, norm_mul, norm_div, Complex.norm_real, Complex.norm_I, Complex.norm_real,
        Real.norm_eq_abs, Real.norm_eq_abs, abs_of_pos hL_pos, div_self hL_pos.ne']
      rcases hσ with rfl | rfl <;> norm_num
    -- Continuity of g η on [-1/2, 1/2]: denominator γ t - γ 0 - η n₀ ≠ 0 everywhere!
    have hden_ne_all : ∀ t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2), γ t - γ 0 - (η : ℂ) * n₀ ≠ 0 := by
      intro t ht
      by_cases hsmall : |t| ≤ δ₀
      · by_cases ht0 : t = 0
        · subst ht0; simp [hη_ne, norm_ne_zero_iff.mp (by rw [hn₀_norm]; norm_num)]
        · exact hden_ne_small η t hsmall ht0
      · have htK : t ∈ Kδ := by
          rw [not_le, lt_abs] at hsmall
          rcases hsmall with h1 | h2
          · exact Or.inr ⟨hδ_le_δ₀.trans (le_of_lt h1), ht.2⟩
          · exact Or.inl ⟨ht.1, by linarith [hδ_le_δ₀]⟩
        have h1 : dK ≤ ‖γ t - γ 0‖ := hmin_K htK
        have htri := norm_sub_norm_le (γ t - γ 0) ((η : ℂ) * n₀)
        rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, hn₀_norm, mul_one] at htri
        exact norm_pos_iff.mp (by linarith)
    have hgη_cont : ContinuousOn (g η) (Set.Icc (-(1 / 2 : ℝ)) (1 / 2)) :=
      Complex.continuous_im.comp_continuousOn
        ((hγ_smooth.continuous_deriv (by simp)).continuousOn.div
          (((hγ_smooth.continuous.sub continuous_const).sub continuous_const).continuousOn) hden_ne_all)
    have hgη_int : ∀ a b : ℝ, -(1 / 2 : ℝ) ≤ a → a ≤ b → b ≤ 1 / 2 →
        IntervalIntegrable (g η) MeasureTheory.volume a b := fun a b ha hab hb =>
      (hgη_cont.mono (by rw [Set.uIcc_of_le hab]; exact Set.Icc_subset_Icc ha hb)).intervalIntegrable
    -- Split [-1/2, 1/2] into [-1/2, -δ], [-δ, δ], [δ, 1/2]
    have hsplit_η : (∫ t in (-(1 / 2 : ℝ))..(1 / 2), g η t) =
        (∫ t in (-(1 / 2 : ℝ))..(-δ), g η t) + (∫ t in (-δ)..δ, g η t) + (∫ t in δ..(1 / 2), g η t) := by
      have h12 := intervalIntegral.integral_add_adjacent_intervals
        (hgη_int (-(1 / 2)) (-δ) le_rfl (by linarith) (by linarith))
        (hgη_int (-δ) δ (by linarith) (by linarith) (by linarith))
      have h123 := intervalIntegral.integral_add_adjacent_intervals
        (hgη_int (-(1 / 2)) δ le_rfl (by linarith) (by linarith))
        (hgη_int δ (1 / 2) (by linarith) (by linarith) le_rfl)
      linarith
    have hsplit_0 : (∫ t in (-(1 / 2 : ℝ))..(1 / 2), g 0 t) =
        (∫ t in (-(1 / 2 : ℝ))..(-δ), g 0 t) + (∫ t in (-δ)..δ, g 0 t) + (∫ t in δ..(1 / 2), g 0 t) := by
      have h12 := intervalIntegral.integral_add_adjacent_intervals
        (hg0_int (-(1 / 2)) (-δ) le_rfl (by linarith) (by linarith))
        (hg0_int (-δ) δ (by linarith) (by linarith) (by linarith))
      have h123 := intervalIntegral.integral_add_adjacent_intervals
        (hg0_int (-(1 / 2)) δ le_rfl (by linarith) (by linarith))
        (hg0_int δ (1 / 2) (by linarith) (by linarith) le_rfl)
      linarith
    -- Outer difference bound on Kδ
    have houter_pt : ∀ t ∈ Kδ, ‖g η t - g 0 t‖ ≤ 2 * Md * |η| / dK ^ 2 := by
      intro t ht
      have ht_icc : t ∈ Set.Icc (-(1 / 2 : ℝ)) (1 / 2) := by
        rcases ht with h1 | h2
        · exact ⟨h1.1, h1.2.trans (by linarith)⟩
        · exact ⟨(by linarith : -(1 / 2 : ℝ) ≤ δ).trans h2.1, h2.2⟩
      have hd1 : dK ≤ ‖γ t - γ 0‖ := hmin_K ht
      have hd2 : dK / 2 ≤ ‖γ t - γ 0 - (η : ℂ) * n₀‖ := by
        have htri := norm_sub_norm_le (γ t - γ 0) ((η : ℂ) * n₀)
        rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, hn₀_norm, mul_one] at htri; linarith
      have hne1 : γ t - γ 0 - (η : ℂ) * n₀ ≠ 0 := norm_pos_iff.mp (lt_of_lt_of_le (half_pos hdK_pos) hd2)
      have hne2 : γ t - γ 0 ≠ 0 := norm_pos_iff.mp (lt_of_lt_of_le hdK_pos hd1)
      have hcomp : ‖g η t - g 0 t‖ ≤
          ‖deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀) - deriv γ t / (γ t - γ 0)‖ := by
        simp only [g, Complex.ofReal_zero, zero_mul, sub_zero, ← Complex.sub_im]
        exact Complex.abs_im_le_norm _
      refine hcomp.trans ?_
      have hdeq : deriv γ t / (γ t - γ 0 - (η : ℂ) * n₀) - deriv γ t / (γ t - γ 0) =
          deriv γ t * ((η : ℂ) * n₀) / ((γ t - γ 0 - (η : ℂ) * n₀) * (γ t - γ 0)) := by
        field_simp [hne1, hne2]; ring
      rw [hdeq, norm_div, norm_mul, norm_mul, norm_mul, Complex.norm_real, Real.norm_eq_abs, hn₀_norm, mul_one]
      have hnum : ‖deriv γ t‖ * |η| ≤ Md * |η| := by
        have h1 : ‖deriv γ t‖ ≤ ‖deriv γ t_dmax‖ := hmax_d ht_icc
        exact mul_le_mul_of_nonneg_right (h1.trans (le_add_of_nonneg_right zero_le_one)) (abs_nonneg _)
      have hden : dK ^ 2 / 2 ≤ ‖γ t - γ 0 - (η : ℂ) * n₀‖ * ‖γ t - γ 0‖ := by
        calc dK ^ 2 / 2 = (dK / 2) * dK := by ring
          _ ≤ ‖γ t - γ 0 - (η : ℂ) * n₀‖ * ‖γ t - γ 0‖ :=
            mul_le_mul hd2 hd1 (le_of_lt hdK_pos) (norm_nonneg _)
      calc ‖deriv γ t‖ * |η| / (‖γ t - γ 0 - (η : ℂ) * n₀‖ * ‖γ t - γ 0‖)
          ≤ Md * |η| / (dK ^ 2 / 2) :=
            div_le_div₀ (mul_nonneg hMd_pos.le (abs_nonneg η)) hnum (div_pos (sq_pos_of_pos hdK_pos) two_pos) hden
        _ = 2 * Md * |η| / dK ^ 2 := by ring
    have houter_left : |(∫ t in (-(1 / 2 : ℝ))..(-δ), g η t) - ∫ t in (-(1 / 2 : ℝ))..(-δ), g 0 t| < ε / 8 := by
      rw [← intervalIntegral.integral_sub (hgη_int _ _ le_rfl (by linarith) (by linarith))
        (hg0_int _ _ le_rfl (by linarith) (by linarith))]
      have h1 := intervalIntegral.norm_integral_le_of_norm_le_const (a := -(1 / 2 : ℝ)) (b := -δ)
        (C := 2 * Md * |η| / dK ^ 2)
        (fun t ht => houter_pt t (Or.inl (by rw [Set.uIoc_of_le (by linarith)] at ht; exact ⟨le_of_lt ht.1, ht.2⟩)))
      simp only [Real.norm_eq_abs] at h1
      have hlen : |-δ - -(1 / 2 : ℝ)| ≤ 1 / 2 := by rw [abs_of_nonneg (by linarith)]; linarith
      have h2 : 2 * Md * |η| / dK ^ 2 * |-δ - -(1 / 2 : ℝ)| ≤ Md * |η| / dK ^ 2 :=
        calc 2 * Md * |η| / dK ^ 2 * |-δ - -(1 / 2 : ℝ)|
            ≤ 2 * Md * |η| / dK ^ 2 * (1 / 2) :=
              mul_le_mul_of_nonneg_left hlen (div_nonneg (mul_nonneg (mul_nonneg two_pos.le hMd_pos.le) (abs_nonneg η)) (sq_nonneg dK))
          _ = Md * |η| / dK ^ 2 := by ring
      have h3 : Md * |η| / dK ^ 2 < ε / 8 := by
        have hmul := mul_lt_mul_of_pos_left hη_lt_ε (div_pos hMd_pos (sq_pos_of_pos hdK_pos))
        have hEq1 : Md / dK ^ 2 * |η| = Md * |η| / dK ^ 2 := by ring
        have hEq2 : Md / dK ^ 2 * (ε * dK ^ 2 / (16 * Md)) = ε / 16 := by field_simp [hMd_pos.ne', hdK_pos.ne']
        linarith
      linarith
    have houter_right : |(∫ t in δ..(1 / 2), g η t) - ∫ t in δ..(1 / 2), g 0 t| < ε / 8 := by
      rw [← intervalIntegral.integral_sub (hgη_int _ _ (by linarith) (by linarith) le_rfl)
        (hg0_int _ _ (by linarith) (by linarith) le_rfl)]
      have h1 := intervalIntegral.norm_integral_le_of_norm_le_const (a := δ) (b := 1 / 2)
        (C := 2 * Md * |η| / dK ^ 2)
        (fun t ht => houter_pt t (Or.inr (by rw [Set.uIoc_of_le (by linarith)] at ht; exact ⟨le_of_lt ht.1, ht.2⟩)))
      simp only [Real.norm_eq_abs] at h1
      have hlen : |(1 / 2 : ℝ) - δ| ≤ 1 / 2 := by rw [abs_of_nonneg (by linarith)]; linarith
      have h2 : 2 * Md * |η| / dK ^ 2 * |(1 / 2 : ℝ) - δ| ≤ Md * |η| / dK ^ 2 :=
        calc 2 * Md * |η| / dK ^ 2 * |(1 / 2 : ℝ) - δ|
            ≤ 2 * Md * |η| / dK ^ 2 * (1 / 2) :=
              mul_le_mul_of_nonneg_left hlen (div_nonneg (mul_nonneg (mul_nonneg two_pos.le hMd_pos.le) (abs_nonneg η)) (sq_nonneg dK))
          _ = Md * |η| / dK ^ 2 := by ring
      have h3 : Md * |η| / dK ^ 2 < ε / 8 := by
        have hmul := mul_lt_mul_of_pos_left hη_lt_ε (div_pos hMd_pos (sq_pos_of_pos hdK_pos))
        have hEq1 : Md / dK ^ 2 * |η| = Md * |η| / dK ^ 2 := by ring
        have hEq2 : Md / dK ^ 2 * (ε * dK ^ 2 / (16 * Md)) = ε / 16 := by field_simp [hMd_pos.ne', hdK_pos.ne']
        linarith
      linarith
    -- Inner bounds on [-δ, δ]
    have hglin_cont : Continuous (glin η) :=
      continuous_const.div ((continuous_pow 2).add continuous_const)
        (fun t => (add_pos_of_nonneg_of_pos (sq_nonneg t) (sq_pos_of_ne_zero (div_ne_zero hη_ne hL_pos.ne'))).ne')
    have hinner_η : |(∫ t in (-δ)..δ, g η t) - ∫ t in (-δ)..δ, glin η t| ≤ 2 * δ * M₀ := by
      rw [← intervalIntegral.integral_sub (hgη_int _ _ (by linarith) (by linarith) (by linarith))
        (hglin_cont.intervalIntegrable (-δ) δ)]
      have h1 := intervalIntegral.norm_integral_le_of_norm_le_const (a := -δ) (b := δ)
        (f := fun t => g η t - glin η t) (C := M₀) (fun t ht => ?_)
      · simp only [Real.norm_eq_abs] at h1
        have hlen : |δ - -δ| = 2 * δ := by rw [sub_neg_eq_add, abs_of_pos (by linarith)]; ring
        rw [hlen] at h1; linarith
      · rw [Set.uIoc_of_le (by linarith)] at ht
        by_cases ht0 : t = 0
        · subst ht0
          have hg0' : g η 0 = glin η 0 := by
            have : g η 0 = (v₀ / (-(η : ℂ) * n₀)).im := by simp [g, v₀, hγ_deriv]
            rw [this]
            have h0 := hglin_eq η 0
            simp only [Complex.ofReal_zero, zero_mul, zero_sub] at h0
            rw [← neg_mul] at h0
            exact h0
          rw [hg0', sub_self, norm_zero]; exact le_of_lt hM₀_pos
        · have habs : |t| ≤ δ₀ := (abs_le.mpr ⟨le_of_lt ht.1, ht.2⟩).trans hδ_le_δ₀
          rw [Real.norm_eq_abs]; exact hdiff_bound η t habs ht0
    have hinner_0 : |∫ t in (-δ)..δ, g 0 t| ≤ 2 * δ * M₀ := by
      have h1 := intervalIntegral.norm_integral_le_of_norm_le_const (a := -δ) (b := δ)
        (f := g 0) (C := M₀) (fun t ht => ?_)
      · simp only [Real.norm_eq_abs] at h1
        have hlen : |δ - -δ| = 2 * δ := by rw [sub_neg_eq_add, abs_of_pos (by linarith)]; ring
        rw [hlen] at h1; linarith
      · rw [Set.uIoc_of_le (by linarith)] at ht
        by_cases ht0 : t = 0
        · subst ht0
          have h0 : ‖g 0 0‖ = 0 := by simp [g]
          rw [h0]; exact le_of_lt hM₀_pos
        · have habs : |t| ≤ δ₀ := (abs_le.mpr ⟨le_of_lt ht.1, ht.2⟩).trans hδ_le_δ₀
          have hb := hdiff_bound 0 t habs ht0
          simp only [glin, zero_div, mul_zero, sub_zero] at hb
          rw [Real.norm_eq_abs]; exact hb
    have harc_eval : (∫ t in (-δ)..δ, glin η t) = 2 * σ * Real.arctan (δ / (η / L)) :=
      integral_arctan_kernel σ (η / L) δ (div_ne_zero hη_ne hL_pos.ne') hδ_pos
    have harc_err := hη_arc η hpos hη_lt_arc
    rw [hint_shift_η η, hint_shift_0, hsplit_η, hsplit_0]
    let A1 := (∫ t in (-(1 / 2 : ℝ))..(-δ), g η t) - (∫ t in (-(1 / 2 : ℝ))..(-δ), g 0 t)
    let A2 := (∫ t in δ..(1 / 2), g η t) - (∫ t in δ..(1 / 2), g 0 t)
    let A3 := (∫ t in (-δ)..δ, g η t) - (∫ t in (-δ)..δ, glin η t)
    let A4 := -(∫ t in (-δ)..δ, g 0 t)
    let A5 := (∫ t in (-δ)..δ, glin η t) - sgn * Real.pi * σ
    have hdecomp_tot :
        ((∫ t in (-(1 / 2 : ℝ))..(-δ), g η t) + (∫ t in (-δ)..δ, g η t) + (∫ t in δ..(1 / 2), g η t)) -
        (((∫ t in (-(1 / 2 : ℝ))..(-δ), g 0 t) + (∫ t in (-δ)..δ, g 0 t) + (∫ t in δ..(1 / 2), g 0 t)) +
          sgn * Real.pi * σ) = A1 + A2 + A3 + A4 + A5 := by
      dsimp only [A1, A2, A3, A4, A5]; ring
    rw [hdecomp_tot]
    have hA1 : |A1| < ε / 8 := houter_left
    have hA2 : |A2| < ε / 8 := houter_right
    have hA3 : |A3| ≤ 2 * δ * M₀ := hinner_η
    have hA4 : |A4| ≤ 2 * δ * M₀ := by dsimp only [A4]; rw [abs_neg]; exact hinner_0
    have hA5 : |A5| < ε / 4 := by dsimp only [A5]; rw [harc_eval]; exact harc_err
    have htri : |A1 + A2 + A3 + A4 + A5| ≤ |A1| + |A2| + |A3| + |A4| + |A5| := by
      have h1 := abs_add_le (A1 + A2 + A3 + A4) A5
      have h2 := abs_add_le (A1 + A2 + A3) A4
      have h3 := abs_add_le (A1 + A2) A3
      have h4 := abs_add_le A1 A2
      linarith
    linarith
  refine ⟨hf₀_int, ?_, ?_⟩
  · rw [Metric.tendsto_nhdsWithin_nhds]
    intro ε hε
    obtain ⟨η₁, hη₁, hbd⟩ := hTendsto_both 1 (Or.inl rfl) ε hε
    refine ⟨η₁, hη₁, fun η hpos hdist => ?_⟩
    have hη_pos : 0 < η := hpos
    have hη_lt : η < η₁ := by simpa [Real.dist_eq, sub_zero, abs_of_pos hη_pos] using hdist
    simpa [Real.dist_eq] using hbd η (by linarith) (by linarith)
  · rw [Metric.tendsto_nhdsWithin_nhds]
    intro ε hε
    obtain ⟨η₁, hη₁, hbd⟩ := hTendsto_both (-1) (Or.inr rfl) ε hε
    refine ⟨η₁, hη₁, fun η hneg hdist => ?_⟩
    have hη_neg : η < 0 := hneg
    have hη_lt : -η < η₁ := by simpa [Real.dist_eq, sub_zero, abs_of_neg hη_neg] using hdist
    have h1 := hbd η (by linarith) (by linarith)
    have hEq : (∫ s in (0 : ℝ)..1, f₀ s) + -1 * Real.pi * σ = (∫ s in (0 : ℝ)..1, f₀ s) - Real.pi * σ := by ring
    rw [hEq] at h1
    rw [Real.dist_eq]; exact h1

theorem winding_boundary_pv
    (T : Table) (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hOut : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T.boundary s + (ρ : ℂ) * normalVec T σ s ∉ closure T.interior)
    (hExtConn : IsConnected (closure T.interior)ᶜ) (s₀ : ℝ) :
    IntervalIntegrable (fun s => (deriv T.boundary s / (T.boundary s - T.boundary s₀)).im) MeasureTheory.volume 0 1 ∧
    (∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - T.boundary s₀)).im) = Real.pi * σ := by
  obtain ⟨hint, _, hlim_neg⟩ := boundary_limit_and_pv T σ hσ s₀
  have hzero_ev : (fun η : ℝ => winding T (T.boundary s₀ + (η : ℂ) * normalVec T σ s₀)) =ᶠ[nhdsWithin (0 : ℝ) (Set.Iio (0 : ℝ))]
      fun _ => (0 : ℝ) := by
    have hmem : Set.Ioo (-ε₀) 0 ∈ nhdsWithin (0 : ℝ) (Set.Iio (0 : ℝ)) :=
      Ioo_mem_nhdsLT (neg_lt_zero.mpr hε₀)
    filter_upwards [hmem] with η hη
    exact winding_eq_zero_of_notMem_closure T hExtConn _ (hOut s₀ η hη)
  have hlim0 : Filter.Tendsto (fun η : ℝ => winding T (T.boundary s₀ + (η : ℂ) * normalVec T σ s₀))
      (nhdsWithin (0 : ℝ) (Set.Iio (0 : ℝ))) (nhds 0) :=
    tendsto_const_nhds.congr' hzero_ev.symm
  have heq : (∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - T.boundary s₀)).im) - Real.pi * σ = 0 :=
    tendsto_nhds_unique hlim_neg hlim0
  exact ⟨hint, sub_eq_zero.mp heq⟩

theorem winding_eq_sigma_of_mem_interior
    (T : Table) (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hIn : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T.boundary s + (ρ : ℂ) * normalVec T σ s ∈ T.interior)
    (hOut : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T.boundary s + (ρ : ℂ) * normalVec T σ s ∉ closure T.interior)
    (hExtConn : IsConnected (closure T.interior)ᶜ)
    (a : ℂ) (ha : a ∈ T.interior) :
    (∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - a)).im) = 2 * Real.pi * σ := by
  have hdisj : T.interior ⊆ (Set.range T.boundary)ᶜ := by
    intro z hz hmem
    rw [T.boundary_image] at hmem
    exact hmem.2 (T.isOpen_interior.interior_eq.symm ▸ hz)
  obtain ⟨_, hlim_pos, _⟩ := boundary_limit_and_pv T σ hσ 0
  have hpv := (winding_boundary_pv T σ ε₀ hσ hε₀ hOut hExtConn 0).2
  rw [hpv] at hlim_pos
  have hconst_ev : (fun η : ℝ => winding T (T.boundary 0 + (η : ℂ) * normalVec T σ 0)) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))]
      fun _ => winding T a := by
    have hmem : Set.Ioo 0 ε₀ ∈ nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ)) :=
      Ioo_mem_nhdsGT hε₀
    filter_upwards [hmem] with η hη
    exact winding_const_on_connected T T.isConnected_interior hdisj (hIn 0 η hη) ha
  have hlima : Filter.Tendsto (fun η : ℝ => winding T (T.boundary 0 + (η : ℂ) * normalVec T σ 0))
      (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (winding T a)) :=
    tendsto_const_nhds.congr' hconst_ev.symm
  have heq := tendsto_nhds_unique hlima hlim_pos
  change winding T a = 2 * Real.pi * σ
  linarith

/-! ### Part 3: Elementary Hopf Umlaufsatz (Constructive Star-Shaped Angle Lift) -/

private lemma umlaufsatz_normalized (γ : ℝ → ℂ)
    (hPer : Function.Periodic γ 1)
    (hSimple : Set.InjOn γ (Set.Ico 0 1))
    (hSmooth : ContDiff ℝ ∞ γ)
    (hReg : ∀ t, deriv γ t ≠ 0)
    (hMin : ∀ t, (γ 0).im ≤ (γ t).im)
    (hDir0 : deriv γ 0 / (‖deriv γ 0‖ : ℂ) = 1) :
    (∫ t in (0 : ℝ)..1, (deriv (fun s => deriv γ s / (‖deriv γ s‖ : ℂ)) t /
      (deriv γ t / (‖deriv γ t‖ : ℂ))).im) = 2 * Real.pi := by
  let τ : ℝ → ℂ := fun s => deriv γ s / (‖deriv γ s‖ : ℂ)
  have hτ_norm : ∀ s, ‖τ s‖ = 1 := fun s => by
    simp [τ, norm_ne_zero_iff.mpr (hReg s)]
  have hτ_ne : ∀ s, τ s ≠ 0 := fun s => norm_ne_zero_iff.mp (by rw [hτ_norm s]; norm_num)
  have hτ_smooth : ContDiff ℝ ∞ τ := by
    have hd : ContDiff ℝ ∞ (deriv γ) :=
      contDiffOn_univ.mp (hSmooth.contDiffOn.deriv_of_isOpen isOpen_univ (by simp))
    have heq : τ = fun s => (‖deriv γ s‖)⁻¹ • deriv γ s := by
      ext s; simp only [τ, Complex.real_smul, Complex.ofReal_inv, div_eq_inv_mul]
    rw [heq]
    exact ((ContDiff.norm ℝ hd hReg).inv (fun s => norm_ne_zero_iff.mpr (hReg s))).smul hd
  have hγ_per_int : ∀ (k : ℤ) (s : ℝ), γ (s + k) = γ s := fun k s => by simpa using hPer.int_mul k s
  have hτ_per : Function.Periodic τ 1 := fun s => by
    have hderiv_per : deriv γ (s + 1) = deriv γ s := by
      have h1 : (fun t => γ (t + 1)) = γ := funext hPer
      have h2 := deriv_comp_add_right γ (hSmooth.differentiable (by simp)) 1 s
      rw [h1] at h2; exact h2.symm
    simp only [τ, hderiv_per]
  -- Compact triangle Δ = {(s, t) : 0 ≤ s ≤ t ≤ 1}
  let Δ : Set (ℝ × ℝ) := {p | 0 ≤ p.1 ∧ p.1 ≤ p.2 ∧ p.2 ≤ 1}
  have hΔ_comp : IsCompact Δ := by
    have hsub : Δ ⊆ Set.Icc (0 : ℝ) 1 ×ˢ Set.Icc (0 : ℝ) 1 := fun p hp =>
      ⟨⟨hp.1, hp.2.1.trans hp.2.2⟩, ⟨hp.1.trans hp.2.1, hp.2.2⟩⟩
    have hcl : IsClosed Δ :=
      (isClosed_le continuous_const continuous_fst).inter
        ((isClosed_le continuous_fst continuous_snd).inter (isClosed_le continuous_snd continuous_const))
    exact (isCompact_Icc.prod isCompact_Icc).of_isClosed_subset hcl hsub
  -- Secant integral v(s, t) = ∫ u in 0..1, deriv γ (s + u * (t - s))
  let v : ℝ × ℝ → ℂ := fun p => ∫ u in (0 : ℝ)..1, deriv γ (p.1 + u * (p.2 - p.1))
  have hv_cont : Continuous v := by
    rw [continuous_iff_continuousAt]
    intro p₀
    rw [Metric.continuousAt_iff]
    intro ε hε
    let R : ℝ := |p₀.1| + |p₀.2| + 4
    have huc := (isCompact_Icc (a := -R) (b := R)).uniformContinuousOn_of_continuous
      (hSmooth.continuous_deriv (by simp)).continuousOn
    rw [Metric.uniformContinuousOn_iff] at huc
    obtain ⟨δ₁, hδ₁, huc_bd⟩ := huc (ε / 2) (half_pos hε)
    let δ : ℝ := min 1 (δ₁ / 4)
    have hδ_pos : 0 < δ := lt_min zero_lt_one (by positivity)
    refine ⟨δ, hδ_pos, fun p hp => ?_⟩
    have hp1 : |p.1 - p₀.1| < δ := (le_max_left _ _).trans_lt (by simpa [Prod.dist_eq, Real.dist_eq] using hp)
    have hp2 : |p.2 - p₀.2| < δ := (le_max_right _ _).trans_lt (by simpa [Prod.dist_eq, Real.dist_eq] using hp)
    have hcont1 : Continuous (fun u : ℝ => deriv γ (p.1 + u * (p.2 - p.1))) :=
      (hSmooth.continuous_deriv (by simp)).comp (by fun_prop)
    have hcont0 : Continuous (fun u : ℝ => deriv γ (p₀.1 + u * (p₀.2 - p₀.1))) :=
      (hSmooth.continuous_deriv (by simp)).comp (by fun_prop)
    rw [dist_eq_norm, show v p - v p₀ = ∫ u in (0 : ℝ)..1,
        (deriv γ (p.1 + u * (p.2 - p.1)) - deriv γ (p₀.1 + u * (p₀.2 - p₀.1))) from
      (intervalIntegral.integral_sub (hcont1.intervalIntegrable 0 1) (hcont0.intervalIntegrable 0 1)).symm]
    have hbd : ∀ u ∈ Set.uIoc (0 : ℝ) 1,
        ‖deriv γ (p.1 + u * (p.2 - p.1)) - deriv γ (p₀.1 + u * (p₀.2 - p₀.1))‖ ≤ ε / 2 := by
      intro u hu
      rw [Set.uIoc_of_le zero_le_one] at hu
      have hx1 : p.1 + u * (p.2 - p.1) ∈ Set.Icc (-R) R := by
        have h1 : |p.1| ≤ |p₀.1| + 1 := by
          have := abs_sub_abs_le_abs_sub p.1 p₀.1; linarith [hp1, min_le_left (1 : ℝ) (δ₁ / 4)]
        have h2 : |p.2| ≤ |p₀.2| + 1 := by
          have := abs_sub_abs_le_abs_sub p.2 p₀.2; linarith [hp2, min_le_left (1 : ℝ) (δ₁ / 4)]
        have hcomb : |p.1 + u * (p.2 - p.1)| ≤ R := by
          have : p.1 + u * (p.2 - p.1) = (1 - u) * p.1 + u * p.2 := by ring
          rw [this]
          calc |(1 - u) * p.1 + u * p.2| ≤ |(1 - u) * p.1| + |u * p.2| := abs_add_le _ _
            _ = (1 - u) * |p.1| + u * |p.2| := by
                rw [abs_mul, abs_mul, abs_of_nonneg (by linarith [hu.2]), abs_of_nonneg (le_of_lt hu.1)]
            _ ≤ 1 * |p.1| + 1 * |p.2| := by nlinarith [hu.1, hu.2, abs_nonneg p.1, abs_nonneg p.2]
            _ ≤ R := by dsimp only [R]; linarith
        exact abs_le.mp hcomb
      have hx0 : p₀.1 + u * (p₀.2 - p₀.1) ∈ Set.Icc (-R) R := by
        have hcomb : |p₀.1 + u * (p₀.2 - p₀.1)| ≤ R := by
          have : p₀.1 + u * (p₀.2 - p₀.1) = (1 - u) * p₀.1 + u * p₀.2 := by ring
          rw [this]
          calc |(1 - u) * p₀.1 + u * p₀.2| ≤ |(1 - u) * p₀.1| + |u * p₀.2| := abs_add_le _ _
            _ = (1 - u) * |p₀.1| + u * |p₀.2| := by
                rw [abs_mul, abs_mul, abs_of_nonneg (by linarith [hu.2]), abs_of_nonneg (le_of_lt hu.1)]
            _ ≤ 1 * |p₀.1| + 1 * |p₀.2| := by nlinarith [hu.1, hu.2, abs_nonneg p₀.1, abs_nonneg p₀.2]
            _ ≤ R := by dsimp only [R]; linarith
        exact abs_le.mp hcomb
      have hdist_u : dist (p.1 + u * (p.2 - p.1)) (p₀.1 + u * (p₀.2 - p₀.1)) < δ₁ := by
        rw [Real.dist_eq]
        have : (p.1 + u * (p.2 - p.1)) - (p₀.1 + u * (p₀.2 - p₀.1)) =
            (1 - u) * (p.1 - p₀.1) + u * (p.2 - p₀.2) := by ring
        rw [this]
        calc |(1 - u) * (p.1 - p₀.1) + u * (p.2 - p₀.2)|
            ≤ |(1 - u) * (p.1 - p₀.1)| + |u * (p.2 - p₀.2)| := abs_add_le _ _
          _ = (1 - u) * |p.1 - p₀.1| + u * |p.2 - p₀.2| := by
              rw [abs_mul, abs_mul, abs_of_nonneg (by linarith [hu.2]), abs_of_nonneg (le_of_lt hu.1)]
          _ ≤ 1 * δ + 1 * δ := by nlinarith [hu.1, hu.2, abs_nonneg (p.1 - p₀.1), abs_nonneg (p.2 - p₀.2)]
          _ < δ₁ := by linarith [min_le_right (1 : ℝ) (δ₁ / 4)]
      exact le_of_lt (by simpa [dist_eq_norm] using huc_bd _ hx1 _ hx0 hdist_u)
    have hint_le := intervalIntegral.norm_integral_le_of_norm_le_const hbd
    simp only [sub_zero, abs_one, mul_one] at hint_le
    linarith
  have hv_ftc : ∀ s t : ℝ, γ t - γ s = ((t - s : ℝ) : ℂ) * v (s, t) := by
    intro s t
    have hderiv : ∀ u : ℝ, HasDerivAt (fun x => γ (s + x * (t - s)))
        (deriv γ (s + u * (t - s)) * ((t - s : ℝ) : ℂ)) u := by
      intro u
      have h1 : HasDerivAt (fun x => s + x * (t - s)) (1 * (t - s)) u :=
        ((hasDerivAt_id u).mul_const (t - s)).const_add s
      have h2 := (hSmooth.differentiable (by simp) (s + u * (t - s))).hasDerivAt.scomp u h1
      change HasDerivAt (γ ∘ fun x => s + x * (t - s)) _ u
      refine h2.congr_deriv ?_
      simp only [Complex.real_smul, one_mul]; ring
    have hcont : Continuous (fun u : ℝ => deriv γ (s + u * (t - s)) * ((t - s : ℝ) : ℂ)) :=
      ((hSmooth.continuous_deriv (by simp)).comp (by fun_prop)).mul continuous_const
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hderiv u) (hcont.intervalIntegrable 0 1)
    rw [intervalIntegral.integral_mul_const] at hftc
    simp only [one_mul, zero_mul, add_zero, add_sub_cancel] at hftc
    rw [← hftc, mul_comm]
  have hv_diag : ∀ s : ℝ, v (s, s) = deriv γ s := fun s => by
    simp [v]
  -- Define secant direction e : ℝ × ℝ → ℂ
  let e : ℝ × ℝ → ℂ := fun p =>
    if p.1 = p.2 then τ p.1
    else if p.1 = 0 ∧ p.2 = 1 then -τ 0
    else (γ p.2 - γ p.1) / (‖γ p.2 - γ p.1‖ : ℂ)
  have hγ_diff_ne : ∀ p ∈ Δ, p.1 ≠ p.2 → ¬ (p.1 = 0 ∧ p.2 = 1) → γ p.2 - γ p.1 ≠ 0 := by
    intro p hp hne h01 h0
    have heq : γ p.2 = γ p.1 := sub_eq_zero.mp h0
    by_cases hp2 : p.2 = 1
    · have hper1 : γ p.2 = γ 0 := by rw [hp2]; simpa using hPer 0
      rw [hper1] at heq
      have hp1_lt : p.1 < 1 := lt_of_le_of_ne (hp.2.1.trans hp.2.2) (fun h => hne (h.trans hp2.symm))
      have hp1_eq : p.1 = 0 := hSimple ⟨hp.1, hp1_lt⟩ ⟨le_rfl, zero_lt_one⟩ heq.symm
      exact h01 ⟨hp1_eq, hp2⟩
    · have hp2_lt : p.2 < 1 := lt_of_le_of_ne hp.2.2 hp2
      have hp1_lt : p.1 < 1 := hp.2.1.trans_lt hp2_lt
      exact hne (hSimple ⟨hp.1, hp1_lt⟩ ⟨hp.2.1.trans' hp.1, hp2_lt⟩ heq.symm)
  have he_norm : ∀ p ∈ Δ, ‖e p‖ = 1 := by
    intro p hp
    simp only [e]
    split_ifs with h1 h2
    · exact hτ_norm p.1
    · rw [norm_neg]; exact hτ_norm 0
    · have hne : ‖γ p.2 - γ p.1‖ ≠ 0 := norm_ne_zero_iff.mpr (hγ_diff_ne p hp h1 h2)
      simp [hne]
  have he_cont : ContinuousOn e Δ := by
    intro p₀ hp₀
    by_cases h1 : p₀.1 = p₀.2
    · -- Near diagonal: e p = v p / ‖v p‖!
      have hv₀_ne : v p₀ ≠ 0 := by
        have : p₀ = (p₀.1, p₀.1) := Prod.ext rfl h1.symm
        rw [this, hv_diag]; exact hReg p₀.1
      have hev : ∀ᶠ p in nhdsWithin p₀ Δ, e p = v p / (‖v p‖ : ℂ) := by
        have hopen_v : IsOpen {p : ℝ × ℝ | v p ≠ 0} := isOpen_ne.preimage hv_cont
        have hopen_01 : IsOpen {p : ℝ × ℝ | p.2 - p.1 < 1 / 2} :=
          isOpen_lt (continuous_snd.sub continuous_fst) continuous_const
        have hmem_v : {p | v p ≠ 0} ∈ nhds p₀ := hopen_v.mem_nhds hv₀_ne
        have hmem_01 : {p | p.2 - p.1 < 1 / 2} ∈ nhds p₀ := hopen_01.mem_nhds (by dsimp; linarith)
        filter_upwards [nhdsWithin_le_nhds (Filter.inter_mem hmem_v hmem_01), self_mem_nhdsWithin] with p ⟨hvp, hlt⟩ hpΔ
        simp only [e]
        by_cases hpeq : p.1 = p.2
        · rw [if_pos hpeq]
          have : p = (p.1, p.1) := Prod.ext rfl hpeq.symm
          rw [this, hv_diag]
        · have hnot01 : ¬ (p.1 = 0 ∧ p.2 = 1) := by rintro ⟨h0, h1'⟩; dsimp at hlt; linarith
          rw [if_neg hpeq, if_neg hnot01]
          have hpos : 0 < p.2 - p.1 := sub_pos.mpr (lt_of_le_of_ne hpΔ.2.1 hpeq)
          rw [hv_ftc p.1 p.2, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hpos]
          have hposC : ((p.2 - p.1 : ℝ) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hpos.ne'
          rw [Complex.ofReal_mul, mul_div_mul_left _ _ hposC]
      have hcont_rat : ContinuousAt (fun p => v p / (‖v p‖ : ℂ)) p₀ :=
        hv_cont.continuousAt.div
          (Complex.continuous_ofReal.comp (continuous_norm.comp hv_cont)).continuousAt
          (Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hv₀_ne))
      exact hcont_rat.continuousWithinAt.congr_of_eventuallyEq hev (by
        simp only [e, if_pos h1]
        have : p₀ = (p₀.1, p₀.1) := Prod.ext rfl h1.symm
        rw [this, hv_diag])
    · by_cases h2 : p₀.1 = 0 ∧ p₀.2 = 1
      · -- Near (0, 1): e p = -v (p.2 - 1, p.1) / ‖v (p.2 - 1, p.1)‖!
        let w : ℝ × ℝ → ℂ := fun p => v (p.2 - 1, p.1)
        have hw_cont : Continuous w := hv_cont.comp ((continuous_snd.sub continuous_const).prodMk continuous_fst)
        have hw₀ : w p₀ = deriv γ 0 := by simp [w, h2.1, h2.2, hv_diag]
        have hw₀_ne : w p₀ ≠ 0 := hw₀ ▸ hReg 0
        have hev : ∀ᶠ p in nhdsWithin p₀ Δ, e p = -(w p / (‖w p‖ : ℂ)) := by
          have hopen_w : IsOpen {p : ℝ × ℝ | w p ≠ 0} := isOpen_ne.preimage hw_cont
          have hopen_diag : IsOpen {p : ℝ × ℝ | (1 / 2 : ℝ) < p.2 - p.1} :=
            isOpen_lt continuous_const (continuous_snd.sub continuous_fst)
          filter_upwards [nhdsWithin_le_nhds (Filter.inter_mem (hopen_w.mem_nhds hw₀_ne)
            (hopen_diag.mem_nhds (by dsimp; linarith [h2.1, h2.2]))), self_mem_nhdsWithin] with p ⟨hwp, hgt⟩ hpΔ
          have hne_p : p.1 ≠ p.2 := by intro heq; dsimp at hgt; linarith
          simp only [e, if_neg hne_p]
          by_cases h01 : p.1 = 0 ∧ p.2 = 1
          · rw [if_pos h01]; simp [w, h01.1, h01.2, hv_diag, τ]
          · rw [if_neg h01]
            have hpos : 0 < p.1 - (p.2 - 1) := by
              have : p.1 ≥ 0 ∧ p.2 ≤ 1 := ⟨hpΔ.1, hpΔ.2.2⟩
              by_contra hle
              have heq0 : p.1 = 0 ∧ p.2 = 1 := ⟨by linarith, by linarith⟩
              exact h01 heq0
            have hdiff : γ p.2 - γ p.1 = -(((p.1 - (p.2 - 1) : ℝ) : ℂ) * w p) := by
              have hper2 : γ p.2 = γ (p.2 - 1) := by
                have := hγ_per_int (-1) p.2; simpa [sub_eq_add_neg] using this.symm
              rw [hper2]
              have hftc := hv_ftc (p.2 - 1) p.1
              dsimp only [w]; linear_combination -hftc
            rw [hdiff, norm_neg, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hpos]
            have hposC : ((p.1 - (p.2 - 1) : ℝ) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hpos.ne'
            rw [Complex.ofReal_mul, neg_div, mul_div_mul_left _ _ hposC]
        have hcont_rat : ContinuousAt (fun p => -(w p / (‖w p‖ : ℂ))) p₀ :=
          (hw_cont.continuousAt.div
            (Complex.continuous_ofReal.comp (continuous_norm.comp hw_cont)).continuousAt
            (Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hw₀_ne))).neg
        exact hcont_rat.continuousWithinAt.congr_of_eventuallyEq hev (by
          simp only [e, if_neg h1, if_pos h2, hw₀, τ])
      · -- Generic interior/edge point where γ p₀.2 ≠ γ p₀.1
        have hne₀ : γ p₀.2 - γ p₀.1 ≠ 0 := hγ_diff_ne p₀ hp₀ h1 h2
        have hev : ∀ᶠ p in nhdsWithin p₀ Δ, e p = (γ p.2 - γ p.1) / (‖γ p.2 - γ p.1‖ : ℂ) := by
          have hopen1 : IsOpen {p : ℝ × ℝ | p.1 ≠ p.2} := isOpen_ne_fun continuous_fst continuous_snd
          have hopen2 : IsOpen {p : ℝ × ℝ | p ≠ (0, 1)} := isOpen_ne
          filter_upwards [nhdsWithin_le_nhds (Filter.inter_mem (hopen1.mem_nhds h1)
            (hopen2.mem_nhds (fun h => h2 ⟨congrArg Prod.fst h, congrArg Prod.snd h⟩)))] with p ⟨hp1, hp2⟩
          have hnot01 : ¬ (p.1 = 0 ∧ p.2 = 1) := fun h => hp2 (Prod.ext h.1 h.2)
          simp only [e, if_neg hp1, if_neg hnot01]
        have hcont_rat : ContinuousAt (fun p : ℝ × ℝ => (γ p.2 - γ p.1) / (‖γ p.2 - γ p.1‖ : ℂ)) p₀ :=
          ((hSmooth.continuous.comp continuous_snd).sub (hSmooth.continuous.comp continuous_fst)).continuousAt.div
            (Complex.continuous_ofReal.comp (continuous_norm.comp
              ((hSmooth.continuous.comp continuous_snd).sub (hSmooth.continuous.comp continuous_fst)))).continuousAt
            (Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hne₀))
        exact hcont_rat.continuousWithinAt.congr_of_eventuallyEq hev (by simp only [e, if_neg h1, if_neg h2])
  -- Constructive star-shaped angle lift θ : ℝ × ℝ → ℝ on Δ!
  have huc_e := hΔ_comp.uniformContinuousOn_of_continuous he_cont
  rw [Metric.uniformContinuousOn_iff] at huc_e
  obtain ⟨δ_e, hδ_e_pos, huc_e_bd⟩ := huc_e 1 zero_lt_one
  obtain ⟨N, hN_gt⟩ := exists_nat_gt (1 / δ_e)
  have hN_pos : 0 < N := by
    by_contra h0
    have hN0 : N = 0 := by omega
    rw [hN0] at hN_gt; simp at hN_gt; linarith [div_pos zero_lt_one hδ_e_pos]
  have hN_inv : (1 : ℝ) / (N : ℝ) < δ_e := by
    have hN_posR : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN_pos
    rw [div_lt_iff₀ hN_posR]
    have := (div_lt_iff₀ hδ_e_pos).mp hN_gt
    linarith
  let ray : ℕ → ℝ × ℝ → ℝ × ℝ := fun k p => (((k : ℝ) / (N : ℝ)) * p.1, ((k : ℝ) / (N : ℝ)) * p.2)
  have hray_mem : ∀ k ≤ N, ∀ p ∈ Δ, ray k p ∈ Δ := by
    intro k hk p hp
    have h0 : 0 ≤ (k : ℝ) / (N : ℝ) := by positivity
    have h1 : (k : ℝ) / (N : ℝ) ≤ 1 := div_le_one_of_le₀ (Nat.cast_le.mpr hk) (by positivity)
    refine ⟨mul_nonneg h0 hp.1, mul_le_mul_of_nonneg_left hp.2.1 h0, ?_⟩
    nlinarith [hp.1, hp.2.1, hp.2.2]
  have hray_slit : ∀ k < N, ∀ p ∈ Δ, e (ray (k + 1) p) / e (ray k p) ∈ Complex.slitPlane := by
    intro k hk p hp
    have hp1 : ray (k + 1) p ∈ Δ := hray_mem (k + 1) hk p hp
    have hp0 : ray k p ∈ Δ := hray_mem k (le_of_lt hk) p hp
    have hdist_r : dist (ray (k + 1) p) (ray k p) < δ_e := by
      rw [Prod.dist_eq, max_lt_iff]
      have hN_ne : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN_pos.ne'
      have hsub1 : ((k + 1 : ℕ) : ℝ) / (N : ℝ) * p.1 - (k : ℝ) / (N : ℝ) * p.1 = p.1 / (N : ℝ) := by
        push_cast; field_simp [hN_ne]; ring
      have hsub2 : ((k + 1 : ℕ) : ℝ) / (N : ℝ) * p.2 - (k : ℝ) / (N : ℝ) * p.2 = p.2 / (N : ℝ) := by
        push_cast; field_simp [hN_ne]; ring
      constructor
      · dsimp only [ray]; rw [Real.dist_eq, hsub1, abs_of_nonneg (div_nonneg hp.1 (by positivity))]
        have hp1_le : p.1 ≤ 1 := hp.2.1.trans hp.2.2
        exact (div_le_div_of_nonneg_right hp1_le (by positivity)).trans_lt hN_inv
      · dsimp only [ray]; rw [Real.dist_eq, hsub2, abs_of_nonneg (div_nonneg (hp.1.trans hp.2.1) (by positivity))]
        exact (div_le_div_of_nonneg_right hp.2.2 (by positivity)).trans_lt hN_inv
    have hed : ‖e (ray (k + 1) p) - e (ray k p)‖ < 1 := by
      simpa [dist_eq_norm] using huc_e_bd _ hp1 _ hp0 hdist_r
    have hn1 : ‖e (ray (k + 1) p)‖ = 1 := he_norm _ hp1
    have hn0 : ‖e (ray k p)‖ = 1 := he_norm _ hp0
    have hne0 : e (ray k p) ≠ 0 := norm_ne_zero_iff.mp (by rw [hn0]; norm_num)
    have hre_pos : 0 < (e (ray (k + 1) p) / e (ray k p)).re := by
      set w := e (ray (k + 1) p) / e (ray k p)
      have hw_norm : ‖w‖ = 1 := by simp [w, norm_div, hn1, hn0]
      have hw_sub : ‖w - 1‖ < 1 := by
        have hEq : w - 1 = (e (ray (k + 1) p) - e (ray k p)) / e (ray k p) := by
          simp only [w]; field_simp [hne0]
        rw [hEq, norm_div, hn0, div_one]; exact hed
      have hsq : ‖w - 1‖ ^ 2 < 1 := by nlinarith [norm_nonneg (w - 1)]
      rw [← Complex.normSq_eq_norm_sq, Complex.normSq_apply] at hsq
      have hsqw := Complex.normSq_eq_norm_sq w
      rw [hw_norm, one_pow, Complex.normSq_apply] at hsqw
      simp only [Complex.sub_re, Complex.one_re, Complex.sub_im, Complex.one_im, sub_zero] at hsq
      nlinarith
    exact Complex.mem_slitPlane_iff.mpr (Or.inl hre_pos)
  let θ : ℝ × ℝ → ℝ := fun p => ∑ k ∈ Finset.range N, (e (ray (k + 1) p) / e (ray k p)).arg
  have hθ_cont : ContinuousOn θ Δ := by
    refine continuousOn_finset_sum _ fun k hk => ?_
    have hk_lt : k < N := Finset.mem_range.mp hk
    intro p hp
    have hray_cont1 : Continuous (ray (k + 1)) :=
      (continuous_const.mul continuous_fst).prodMk (continuous_const.mul continuous_snd)
    have hray_cont0 : Continuous (ray k) :=
      (continuous_const.mul continuous_fst).prodMk (continuous_const.mul continuous_snd)
    have he1 : ContinuousWithinAt (fun q => e (ray (k + 1) q)) Δ p :=
      (he_cont _ (hray_mem (k + 1) hk_lt p hp)).comp hray_cont1.continuousWithinAt
        (fun q hq => hray_mem (k + 1) hk_lt q hq)
    have he0 : ContinuousWithinAt (fun q => e (ray k q)) Δ p :=
      (he_cont _ (hray_mem k (le_of_lt hk_lt) p hp)).comp hray_cont0.continuousWithinAt
        (fun q hq => hray_mem k (le_of_lt hk_lt) q hq)
    have hne0 : e (ray k p) ≠ 0 := norm_ne_zero_iff.mp (by rw [he_norm _ (hray_mem k (le_of_lt hk_lt) p hp)]; norm_num)
    have hdiv : ContinuousWithinAt (fun q => e (ray (k + 1) q) / e (ray k q)) Δ p := he1.div he0 hne0
    exact ContinuousAt.comp_continuousWithinAt (g := Complex.arg)
      (f := fun q => e (ray (k + 1) q) / e (ray k q))
      (Complex.continuousAt_arg (hray_slit k hk_lt p hp)) hdiv
  have hθ_lift : ∀ p ∈ Δ, Complex.exp ((θ p : ℂ) * Complex.I) = e p := by
    intro p hp
    have hsum : Complex.exp ((θ p : ℂ) * Complex.I) =
        ∏ k ∈ Finset.range N, (e (ray (k + 1) p) / e (ray k p)) := by
      simp only [θ, Complex.ofReal_sum, Finset.sum_mul, Complex.exp_sum]
      refine Finset.prod_congr rfl fun k hk => ?_
      have hk_lt : k < N := Finset.mem_range.mp hk
      have hnorm_q : ‖e (ray (k + 1) p) / e (ray k p)‖ = 1 := by
        rw [norm_div, he_norm _ (hray_mem (k + 1) hk_lt p hp), he_norm _ (hray_mem k (le_of_lt hk_lt) p hp), div_one]
      have h := Complex.norm_mul_exp_arg_mul_I (e (ray (k + 1) p) / e (ray k p))
      rw [hnorm_q, Complex.ofReal_one, one_mul] at h
      exact h
    rw [hsum]
    have htele : ∀ m ≤ N, (∏ k ∈ Finset.range m, (e (ray (k + 1) p) / e (ray k p))) =
        e (ray m p) / e (ray 0 p) := by
      intro m hm
      induction m with
      | zero =>
        have hne0 : e (ray 0 p) ≠ 0 := norm_ne_zero_iff.mp (by rw [he_norm _ (hray_mem 0 (Nat.zero_le N) p hp)]; norm_num)
        simp [div_self hne0]
      | succ m ih =>
        rw [Finset.prod_range_succ, ih (Nat.le_of_succ_le hm)]
        have hnem : e (ray m p) ≠ 0 := norm_ne_zero_iff.mp (by rw [he_norm _ (hray_mem m (Nat.le_of_succ_le hm) p hp)]; norm_num)
        have hne0 : e (ray 0 p) ≠ 0 := norm_ne_zero_iff.mp (by rw [he_norm _ (hray_mem 0 (Nat.zero_le N) p hp)]; norm_num)
        field_simp [hnem, hne0]
    rw [htele N le_rfl]
    have hrayN : ray N p = p := by
      have hN_ne : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN_pos.ne'
      ext <;> simp [ray, div_self hN_ne]
    have hray0 : ray 0 p = (0, 0) := by ext <;> simp [ray]
    have he00 : e (0, 0) = 1 := by simp [e, τ, hDir0]
    rw [hrayN, hray0, he00, div_one]
  have hθ_00 : θ (0, 0) = 0 := by
    simp only [θ]
    refine Finset.sum_eq_zero fun k _ => ?_
    have hr0 : ∀ m, ray m (0, 0) = (0, 0) := fun m => by ext <;> simp [ray]
    have he00 : e (0, 0) = 1 := by simp [e, τ, hDir0]
    simp [hr0, he00]
  -- Edge 1: t ↦ (0, t) stays in upper half-plane ⇒ θ(0, 1) = π!
  have hθ_01 : θ (0, 1) = Real.pi := by
    have hcont1 : ContinuousOn (fun t => θ (0, t)) (Set.Icc 0 1) :=
      hθ_cont.comp (continuous_const.prodMk continuous_id).continuousOn (fun t ht => ⟨le_rfl, ht.1, ht.2⟩)
    have hsin_nonneg : ∀ t ∈ Set.Icc (0 : ℝ) 1, 0 ≤ Real.sin (θ (0, t)) := by
      intro t ht
      have hmem : (0, t) ∈ Δ := ⟨le_rfl, ht.1, ht.2⟩
      have hl := congrArg Complex.im (hθ_lift (0, t) hmem)
      rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin] at hl
      simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re, Complex.I_re, Complex.I_im,
        mul_zero, add_zero, mul_one, zero_add] at hl
      rw [hl]
      simp only [e]
      split_ifs with h1 h2
      · subst h1; simp [τ, hDir0]
      · simp [τ, hDir0]
      · rw [Complex.div_ofReal_im]
        exact div_nonneg (sub_nonneg.mpr (hMin t)) (norm_nonneg _)
    have hge0 : 0 ≤ θ (0, 1) := by
      by_contra hlt
      push Not at hlt
      let y := max (-(Real.pi / 2)) (θ (0, 1))
      have hy_mem : y ∈ Set.Icc (θ (0, 1)) (θ (0, 0)) := by
        rw [hθ_00]; exact ⟨le_max_right _ _, max_le (by linarith [Real.pi_pos]) (le_of_lt hlt)⟩
      obtain ⟨t₀, ht₀, hθt₀⟩ := intermediate_value_Icc' zero_le_one hcont1 hy_mem
      dsimp only at hθt₀
      have hsin_neg : Real.sin (θ (0, t₀)) < 0 := by
        rw [hθt₀]
        have hy_neg : y < 0 := max_lt (by linarith [Real.pi_pos]) hlt
        have hy_gt : -Real.pi < y := lt_of_lt_of_le (by linarith [Real.pi_pos]) (le_max_left _ _)
        have hpos := Real.sin_pos_of_pos_of_lt_pi (neg_pos.mpr hy_neg) (by linarith)
        rw [Real.sin_neg] at hpos; linarith
      linarith [hsin_nonneg t₀ ht₀]
    have hle_pi : θ (0, 1) ≤ Real.pi := by
      by_contra hgt
      push Not at hgt
      let y := min (3 * Real.pi / 2) (θ (0, 1))
      have hy_mem : y ∈ Set.Icc (θ (0, 0)) (θ (0, 1)) := by
        rw [hθ_00]; exact ⟨le_min (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]), min_le_right _ _⟩
      obtain ⟨t₀, ht₀, hθt₀⟩ := intermediate_value_Icc zero_le_one hcont1 hy_mem
      dsimp only at hθt₀
      have hsin_neg : Real.sin (θ (0, t₀)) < 0 := by
        rw [hθt₀]
        have hy_gt : Real.pi < y := lt_min (by linarith [Real.pi_pos]) hgt
        have hy_lt : y < 2 * Real.pi := (min_le_left _ _).trans_lt (by linarith [Real.pi_pos])
        have hpos := Real.sin_pos_of_pos_of_lt_pi (sub_pos.mpr hy_gt) (by linarith)
        rw [Real.sin_sub_pi] at hpos; linarith
      linarith [hsin_nonneg t₀ ht₀]
    have hexp01 : Complex.exp ((θ (0, 1) : ℂ) * Complex.I) = -1 := by
      rw [hθ_lift (0, 1) ⟨le_rfl, zero_le_one, le_rfl⟩]
      simp [e, τ, hDir0]
    have hcos : Real.cos (θ (0, 1)) = -1 := by
      have hre := congrArg Complex.re hexp01
      rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin] at hre
      simp only [Complex.add_re, Complex.ofReal_re, Complex.mul_re, Complex.ofReal_im, Complex.I_re,
        Complex.I_im, Complex.neg_re, Complex.one_re, mul_zero, sub_zero, add_zero] at hre
      linarith
    by_contra hne
    have hlt_pi : θ (0, 1) < Real.pi := lt_of_le_of_ne hle_pi hne
    have h1 : Real.cos (θ (0, 1)) > Real.cos Real.pi :=
      Real.strictAntiOn_cos ⟨hge0, hle_pi⟩ ⟨le_of_lt Real.pi_pos, le_rfl⟩ hlt_pi
    rw [Real.cos_pi, hcos] at h1; linarith
  -- Edge 2: s ↦ (s, 1) stays in lower half-plane ⇒ θ(1, 1) = 2π!
  have hθ_11 : θ (1, 1) = 2 * Real.pi := by
    have hcont2 : ContinuousOn (fun s => θ (s, 1)) (Set.Icc 0 1) :=
      hθ_cont.comp (continuous_id.prodMk continuous_const).continuousOn (fun s hs => ⟨hs.1, hs.2, le_rfl⟩)
    have hsin_nonpos : ∀ s ∈ Set.Icc (0 : ℝ) 1, Real.sin (θ (s, 1)) ≤ 0 := by
      intro s hs
      have hmem : (s, 1) ∈ Δ := ⟨hs.1, hs.2, le_rfl⟩
      have hl := congrArg Complex.im (hθ_lift (s, 1) hmem)
      rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin] at hl
      simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re, Complex.I_re, Complex.I_im,
        mul_zero, add_zero, mul_one, zero_add] at hl
      rw [hl]
      simp only [e]
      split_ifs with h1 h2
      · rw [h1, show τ 1 = τ 0 from by simpa using hτ_per 0]; simp [τ, hDir0]
      · simp [τ, hDir0]
      · rw [Complex.div_ofReal_im]
        have hper1 : γ 1 = γ 0 := by simpa using hPer 0
        rw [hper1]
        exact div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr (hMin s)) (norm_nonneg _)
    have hge_pi : Real.pi ≤ θ (1, 1) := by
      by_contra hlt
      push Not at hlt
      let y := max (Real.pi / 2) (θ (1, 1))
      have hy_mem : y ∈ Set.Icc (θ (1, 1)) (θ (0, 1)) := by
        rw [hθ_01]; exact ⟨le_max_right _ _, max_le (by linarith [Real.pi_pos]) (le_of_lt hlt)⟩
      obtain ⟨s₀, hs₀, hθs₀⟩ := intermediate_value_Icc' zero_le_one hcont2 hy_mem
      dsimp only at hθs₀
      have hsin_pos : 0 < Real.sin (θ (s₀, 1)) := by
        rw [hθs₀]
        have hy_pos : 0 < y := lt_of_lt_of_le (by positivity) (le_max_left _ _)
        have hy_lt : y < Real.pi := max_lt (by linarith [Real.pi_pos]) hlt
        exact Real.sin_pos_of_pos_of_lt_pi hy_pos hy_lt
      linarith [hsin_nonpos s₀ hs₀]
    have hle_2pi : θ (1, 1) ≤ 2 * Real.pi := by
      by_contra hgt
      push Not at hgt
      let y := min (5 * Real.pi / 2) (θ (1, 1))
      have hy_mem : y ∈ Set.Icc (θ (0, 1)) (θ (1, 1)) := by
        rw [hθ_01]; exact ⟨le_min (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]), min_le_right _ _⟩
      obtain ⟨s₀, hs₀, hθs₀⟩ := intermediate_value_Icc zero_le_one hcont2 hy_mem
      dsimp only at hθs₀
      have hsin_pos : 0 < Real.sin (θ (s₀, 1)) := by
        rw [hθs₀]
        have hy_gt : 2 * Real.pi < y := lt_min (by linarith [Real.pi_pos]) hgt
        have hy_lt : y < 3 * Real.pi := (min_le_left _ _).trans_lt (by linarith [Real.pi_pos])
        have hpos := Real.sin_pos_of_pos_of_lt_pi (sub_pos.mpr hy_gt) (by linarith)
        rw [Real.sin_sub_two_pi] at hpos; exact hpos
      linarith [hsin_nonpos s₀ hs₀]
    have hexp11 : Complex.exp ((θ (1, 1) : ℂ) * Complex.I) = 1 := by
      rw [hθ_lift (1, 1) ⟨zero_le_one, le_rfl, le_rfl⟩]
      simp [e, show τ 1 = τ 0 from by simpa using hτ_per 0, τ, hDir0]
    have hcos : Real.cos (θ (1, 1)) = 1 := by
      have hre := congrArg Complex.re hexp11
      rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin] at hre
      simp only [Complex.add_re, Complex.ofReal_re, Complex.mul_re, Complex.ofReal_im, Complex.I_re,
        Complex.I_im, Complex.one_re, mul_zero, sub_zero, add_zero] at hre
      linarith
    by_contra hne
    have hlt_2pi : θ (1, 1) < 2 * Real.pi := lt_of_le_of_ne hle_2pi hne
    have hcos_eq : Real.cos (2 * Real.pi - θ (1, 1)) = 1 := by
      rw [Real.cos_two_pi_sub, hcos]
    have hgt0 : 0 < 2 * Real.pi - θ (1, 1) := sub_pos.mpr hlt_2pi
    have hle_pi' : 2 * Real.pi - θ (1, 1) ≤ Real.pi := by linarith
    have h1 : Real.cos (2 * Real.pi - θ (1, 1)) < Real.cos 0 :=
      Real.strictAntiOn_cos ⟨le_rfl, le_of_lt Real.pi_pos⟩ ⟨le_of_lt hgt0, hle_pi'⟩ hgt0
    rw [Real.cos_zero, hcos_eq] at h1; linarith
  -- Diagonal s ↦ (s, s): match continuous lift α(s) = θ(s, s) with β(s) = ∫ u in 0..s, (τ' u / τ u).im!
  let α : ℝ → ℝ := fun s => θ (s, s)
  have hα_cont : ContinuousOn α (Set.Icc 0 1) :=
    hθ_cont.comp (continuous_id.prodMk continuous_id).continuousOn (fun s hs => ⟨hs.1, le_rfl, hs.2⟩)
  have hα_lift : ∀ s ∈ Set.Icc (0 : ℝ) 1, Complex.exp ((α s : ℂ) * Complex.I) = τ s := fun s hs => by
    have := hθ_lift (s, s) ⟨hs.1, le_rfl, hs.2⟩
    simpa [α, e] using this
  let κ : ℝ → ℝ := fun s => (deriv τ s / τ s).im
  have hκ_cont : Continuous κ :=
    Complex.continuous_im.comp ((hτ_smooth.continuous_deriv (by simp)).div hτ_smooth.continuous hτ_ne)
  have hτ'_re_zero : ∀ s : ℝ, (deriv τ s / τ s).re = 0 := by
    intro s
    have hnsq : (fun t => ‖τ t‖ ^ 2) = fun _ => (1 : ℝ) := funext fun t => by rw [hτ_norm t, one_pow]
    have hdτ : HasDerivAt τ (deriv τ s) s := (hτ_smooth.differentiable (by simp) s).hasDerivAt
    have hre := Complex.reCLM.hasFDerivAt.comp_hasDerivAt s hdτ
    have him := Complex.imCLM.hasFDerivAt.comp_hasDerivAt s hdτ
    have hderiv_sq : HasDerivAt (fun t => ‖τ t‖ ^ 2) (2 * ((τ s).re * (deriv τ s).re + (τ s).im * (deriv τ s).im)) s := by
      have heq : (fun t => ‖τ t‖ ^ 2) = fun t => (τ t).re ^ 2 + (τ t).im ^ 2 := by
        ext t; rw [← Complex.normSq_eq_norm_sq, Complex.normSq_apply]; ring
      rw [heq]
      refine ((hre.pow 2).add (him.pow 2)).congr_deriv ?_
      simp only [Nat.cast_ofNat, Nat.add_one_sub_one, pow_one, Function.comp_apply,
        Complex.reCLM_apply, Complex.imCLM_apply]
      ring
    rw [hnsq] at hderiv_sq
    have hdot0 : (τ s).re * (deriv τ s).re + (τ s).im * (deriv τ s).im = 0 := by
      have h0 := hderiv_sq.unique (hasDerivAt_const s (1 : ℝ)); linarith
    have hdiv_eq : deriv τ s / τ s = deriv τ s * starRingEnd ℂ (τ s) := by
      have hmul : τ s * starRingEnd ℂ (τ s) = 1 := by
        rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, hτ_norm s]; norm_num
      rw [div_eq_iff (hτ_ne s), mul_assoc, mul_comm (starRingEnd ℂ (τ s)), hmul, mul_one]
    rw [hdiv_eq]
    simp only [Complex.mul_re, Complex.conj_re, Complex.conj_im]
    linarith
  let β : ℝ → ℝ := fun s => ∫ u in (0 : ℝ)..s, κ u
  have hβ_deriv : ∀ s : ℝ, HasDerivAt β (κ s) s := fun s =>
    intervalIntegral.integral_hasDerivAt_right (hκ_cont.intervalIntegrable 0 s)
      hκ_cont.aestronglyMeasurable.stronglyMeasurableAtFilter hκ_cont.continuousAt
  have hβ_lift : ∀ s : ℝ, Complex.exp ((β s : ℂ) * Complex.I) = τ s := by
    let g : ℝ → ℂ := fun s => τ s * Complex.exp (-((β s : ℂ) * Complex.I))
    have hg_deriv : ∀ s : ℝ, HasDerivAt g 0 s := by
      intro s
      have h1 : HasDerivAt τ (deriv τ s) s := (hτ_smooth.differentiable (by simp) s).hasDerivAt
      have hβC : HasDerivAt (fun t => (β t : ℂ)) (κ s : ℂ) s := by
        have h := Complex.ofRealCLM.hasDerivAt.scomp s (hβ_deriv s)
        change HasDerivAt (Complex.ofRealCLM ∘ β) _ s
        refine h.congr_deriv ?_
        simp [Complex.real_smul]
      have h2 : HasDerivAt (fun t => -((β t : ℂ) * Complex.I)) (-((κ s : ℂ) * Complex.I)) s :=
        (hβC.mul_const Complex.I).neg
      have h3 : HasDerivAt (fun t => Complex.exp (-((β t : ℂ) * Complex.I)))
          (Complex.exp (-((β s : ℂ) * Complex.I)) * (-((κ s : ℂ) * Complex.I))) s := h2.cexp
      convert h1.mul h3 using 1
      have hratio : deriv τ s = τ s * ((κ s : ℂ) * Complex.I) := by
        have hEq : deriv τ s / τ s = (κ s : ℂ) * Complex.I := by
          apply Complex.ext
          · simp [hτ'_re_zero s]
          · simp [κ]
        have := (div_eq_iff (hτ_ne s)).mp hEq
        linear_combination this
      rw [hratio]; ring
    have hg_const : ∀ s, g s = g 0 := fun s =>
      is_const_of_deriv_eq_zero (fun t => (hg_deriv t).differentiableAt) (fun t => (hg_deriv t).deriv) s 0
    intro s
    have h0 := hg_const s
    have hβ0 : β 0 = 0 := intervalIntegral.integral_same
    have hτ0 : τ 0 = 1 := hDir0
    simp only [g, hβ0, Complex.ofReal_zero, zero_mul, neg_zero, Complex.exp_zero, hτ0, mul_one] at h0
    have hmul := congrArg (· * Complex.exp ((β s : ℂ) * Complex.I)) h0
    simp only [one_mul, mul_assoc, ← Complex.exp_add, neg_add_cancel, Complex.exp_zero, mul_one] at hmul
    exact hmul.symm
  -- α - β is continuous on [0, 1], vanishes at 0, and takes values in 2πℤ ⇒ α = β on [0, 1]!
  let diff : ℝ → ℝ := fun s => (α s - β s) / (2 * Real.pi)
  have hdiff_cont : ContinuousOn diff (Set.Icc 0 1) :=
    (hα_cont.sub (fun s _ => (hβ_deriv s).continuousAt.continuousWithinAt)).div_const _
  have hdiff_int : ∀ s ∈ Set.Icc (0 : ℝ) 1, ∃ k : ℤ, diff s = k := by
    intro s hs
    have hexp : Complex.exp (((α s - β s : ℝ) : ℂ) * Complex.I) = 1 := by
      have hEq : ((α s - β s : ℝ) : ℂ) * Complex.I = (α s : ℂ) * Complex.I + -((β s : ℂ) * Complex.I) := by
        push_cast; ring
      rw [hEq, Complex.exp_add, Complex.exp_neg, hα_lift s hs, hβ_lift s, mul_inv_cancel₀ (hτ_ne s)]
    obtain ⟨k, hk⟩ := Complex.exp_eq_one_iff.mp hexp
    refine ⟨k, ?_⟩
    have him := congrArg Complex.im hk
    simp [Complex.mul_im, Complex.mul_re] at him
    simp only [diff]
    have h2pi : 2 * Real.pi ≠ 0 := Real.two_pi_pos.ne'
    rw [div_eq_iff h2pi]; linarith
  have hdiff_zero : diff 1 = 0 := by
    by_contra hne
    have hdiff0 : diff 0 = 0 := by simp [diff, α, hθ_00, β]
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have hy : (-1 / 2 : ℝ) ∈ Set.Icc (diff 1) (diff 0) := by
        obtain ⟨k, hk⟩ := hdiff_int 1 ⟨zero_le_one, le_rfl⟩
        rw [hk] at hlt ⊢
        have hk_le : k ≤ -1 := by
          have : (k : ℝ) < 0 := hlt
          have : k < 0 := by exact_mod_cast this
          omega
        have hk_leR : (k : ℝ) ≤ -1 := by exact_mod_cast hk_le
        rw [hdiff0]; constructor <;> linarith
      obtain ⟨s₀, hs₀, hds₀⟩ := intermediate_value_Icc' zero_le_one hdiff_cont hy
      obtain ⟨k, hk⟩ := hdiff_int s₀ hs₀
      rw [hk] at hds₀
      have h1 : (-1 : ℝ) < (k : ℝ) := by linarith
      have h2 : (k : ℝ) < 0 := by linarith
      have : -1 < k ∧ k < 0 := ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩
      omega
    · have hy : (1 / 2 : ℝ) ∈ Set.Icc (diff 0) (diff 1) := by
        obtain ⟨k, hk⟩ := hdiff_int 1 ⟨zero_le_one, le_rfl⟩
        rw [hk] at hgt ⊢
        have hk_ge : 1 ≤ k := by
          have : (0 : ℝ) < k := hgt
          have : 0 < k := by exact_mod_cast this
          omega
        have hk_geR : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk_ge
        rw [hdiff0]; constructor <;> linarith
      obtain ⟨s₀, hs₀, hds₀⟩ := intermediate_value_Icc zero_le_one hdiff_cont hy
      obtain ⟨k, hk⟩ := hdiff_int s₀ hs₀
      rw [hk] at hds₀
      have h1 : (0 : ℝ) < (k : ℝ) := by linarith
      have h2 : (k : ℝ) < 1 := by linarith
      have : 0 < k ∧ k < 1 := ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩
      omega
  have hαβ1 : α 1 = β 1 := sub_eq_zero.mp ((div_eq_zero_iff.mp hdiff_zero).resolve_right Real.two_pi_pos.ne')
  change β 1 = 2 * Real.pi
  rw [← hαβ1]
  exact hθ_11

theorem umlaufsatz
    (T : Table) (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hIn : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T.boundary s + (ρ : ℂ) * normalVec T σ s ∈ T.interior) :
    (∫ s in (0 : ℝ)..1, (deriv (unitTangent T) s / unitTangent T s).im) = 2 * Real.pi * σ := by
  -- Find global minimum s_* of Im(T.boundary s)
  obtain ⟨s₀, _, hs₀_min⟩ := isCompact_Icc.exists_isMinOn
    (Set.nonempty_Icc.mpr zero_le_one)
    (Complex.continuous_im.comp T.boundary_smooth.continuous).continuousOn
  have hMin_all : ∀ s : ℝ, (T.boundary s₀).im ≤ (T.boundary s).im := by
    intro s
    have hper : T.boundary s = T.boundary (Int.fract s) := by
      have hs : s = Int.fract s + (⌊s⌋ : ℝ) := (Int.fract_add_floor s).symm
      conv_lhs => rw [hs]
      exact boundary_periodic_int T ⌊s⌋ (Int.fract s)
    rw [hper]
    exact hs₀_min ⟨Int.fract_nonneg s, le_of_lt (Int.fract_lt_one s)⟩
  -- Every z ∈ T.interior satisfies (T.boundary s₀).im ≤ z.im!
  have hInt_ge : ∀ z ∈ T.interior, (T.boundary s₀).im ≤ z.im := by
    let H : Set ℂ := {z : ℂ | z.im < (T.boundary s₀).im}
    have hH_open : IsOpen H := isOpen_lt Complex.continuous_im continuous_const
    have hH_conn : IsConnected H := by
      have hconv : Convex ℝ H := fun x hx y hy a b ha hb hab => by
        change (a • x + b • y).im < (T.boundary s₀).im
        have hx' : x.im < (T.boundary s₀).im := hx
        have hy' : y.im < (T.boundary s₀).im := hy
        simp only [Complex.add_im, Complex.real_smul, Complex.mul_im, Complex.ofReal_re,
          Complex.ofReal_im, zero_mul, add_zero]
        by_cases ha0 : a = 0
        · subst ha0; have hb1 : b = 1 := by linarith
          rw [hb1]; linarith
        · have hapos : 0 < a := lt_of_le_of_ne ha (Ne.symm ha0)
          have h1 := mul_lt_mul_of_pos_left hx' hapos
          have h2 := mul_le_mul_of_nonneg_left (le_of_lt hy') hb
          have h3 : a * (T.boundary s₀).im + b * (T.boundary s₀).im = (T.boundary s₀).im := by
            linear_combination (T.boundary s₀).im * hab
          linarith
      have hne : H.Nonempty := ⟨((T.boundary s₀).im - 1 : ℝ) * Complex.I, by simp [H]⟩
      exact hconv.isConnected hne
    have hH_disj : Disjoint H (frontier T.interior) := by
      rw [Set.disjoint_left, ← T.boundary_image]
      rintro z hz ⟨s, rfl⟩
      exact not_le_of_gt hz (hMin_all s)
    have hH_not_sub : ¬ (H ⊆ T.interior) := by
      intro hsub
      obtain ⟨R, hR⟩ := T.isBounded_interior.subset_closedBall 0
      let z_big : ℂ := ((min (T.boundary s₀).im 0 - |R| - 2 : ℝ) : ℂ) * Complex.I
      have hz_H : z_big ∈ H := by
        simp only [H, Set.mem_setOf_eq, z_big, Complex.mul_im, Complex.ofReal_re,
          Complex.ofReal_im, Complex.I_re, Complex.I_im, mul_one, mul_zero, add_zero]
        linarith [min_le_left (T.boundary s₀).im 0, abs_nonneg R]
      have hz_bd := hR (hsub hz_H)
      simp only [Metric.mem_closedBall, dist_zero_right, z_big, norm_mul, Complex.norm_real,
        Complex.norm_I, mul_one, Real.norm_eq_abs] at hz_bd
      have hneg : min (T.boundary s₀).im 0 - |R| - 2 < 0 := by linarith [min_le_right (T.boundary s₀).im 0, abs_nonneg R]
      rw [abs_of_neg hneg] at hz_bd
      linarith [le_abs_self R, min_le_right (T.boundary s₀).im 0]
    have hH_empty : T.interior ∩ H = ∅ := by
      have hclopen : IsClopen {x : H | x.1 ∈ T.interior} := by
        constructor
        · have heq : ({x : H | x.1 ∈ T.interior} : Set H) = {x : H | x.1 ∈ closure T.interior} := by
            ext ⟨z, hz⟩
            simp only [Set.mem_setOf_eq]
            constructor
            · exact fun h => subset_closure h
            · intro hcl
              by_contra hnot
              have hfr : z ∈ frontier T.interior := ⟨hcl, by rw [T.isOpen_interior.interior_eq]; exact hnot⟩
              exact Set.disjoint_left.mp hH_disj hz hfr
          rw [heq]
          exact isClosed_closure.preimage continuous_subtype_val
        · exact T.isOpen_interior.preimage continuous_subtype_val
      haveI : ConnectedSpace H := Subtype.connectedSpace hH_conn
      rcases isClopen_iff.mp hclopen with hemp | huniv
      · ext z; simp only [Set.mem_inter_iff, Set.mem_empty_iff_false, iff_false, not_and]
        intro hzi hzH
        have : (⟨z, hzH⟩ : H) ∈ (∅ : Set H) := hemp ▸ hzi
        exact this
      · exfalso; apply hH_not_sub
        intro z hzH
        have : (⟨z, hzH⟩ : H) ∈ ({x : H | x.1 ∈ T.interior} : Set H) := by rw [huniv]; trivial
        exact this
    intro z hz
    by_contra hlt
    push Not at hlt
    have : z ∈ T.interior ∩ H := ⟨hz, hlt⟩
    rw [hH_empty] at this; exact this
  -- Hence unitTangent T s₀ = σ!
  have hτ_s₀ : unitTangent T s₀ = (σ : ℂ) := by
    have hderiv_im0 : (deriv T.boundary s₀).im = 0 := by
      have hd : HasDerivAt (fun s => (T.boundary s).im) (deriv T.boundary s₀).im s₀ :=
        Complex.imCLM.hasFDerivAt.comp_hasDerivAt s₀ (T.boundary_smooth.differentiable (by simp) s₀).hasDerivAt
      have hmin_univ : IsMinOn (fun s => (T.boundary s).im) Set.univ s₀ := fun s _ => hMin_all s
      exact (hmin_univ.isLocalMin Filter.univ_mem).hasDerivAt_eq_zero hd
    have hτ_im0 : (unitTangent T s₀).im = 0 := by
      simp [unitTangent, tangent, Complex.div_ofReal_im, hderiv_im0]
    have hτ_re_sq : (unitTangent T s₀).re ^ 2 = 1 := by
      have h := Complex.normSq_eq_norm_sq (unitTangent T s₀)
      rw [norm_unitTangent, one_pow, Complex.normSq_apply, hτ_im0, mul_zero, add_zero] at h
      nlinarith
    have hpin : T.boundary s₀ + ((ε₀ / 2 : ℝ) : ℂ) * normalVec T σ s₀ ∈ T.interior :=
      hIn s₀ (ε₀ / 2) ⟨half_pos hε₀, half_lt_self hε₀⟩
    have hpin_im := hInt_ge _ hpin
    simp only [normalVec, Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im, mul_zero, zero_mul, add_zero, zero_add, mul_one, hτ_im0] at hpin_im
    have hprod_nonneg : 0 ≤ σ * (unitTangent T s₀).re := by nlinarith [half_pos hε₀]
    apply Complex.ext
    · simp only [Complex.ofReal_re]
      rcases hσ with rfl | rfl <;> nlinarith
    · simp [hτ_im0]
  -- Reduce both σ = 1 and σ = -1 to umlaufsatz_normalized!
  have hintegrand_per : Function.Periodic (fun s => (deriv (unitTangent T) s / unitTangent T s).im) 1 := by
    intro s
    have hd_per : deriv (unitTangent T) (s + 1) = deriv (unitTangent T) s := by
      have h1 : (fun t => unitTangent T (t + 1)) = unitTangent T := funext (unitTangent_periodic T)
      have h2 := deriv_comp_add_right (unitTangent T) ((unitTangent_smooth T).differentiable (by simp)) 1 s
      rw [h1] at h2; exact h2.symm
    simp only [hd_per, unitTangent_periodic T s]
  rcases hσ with rfl | rfl
  · -- σ = 1: γ(t) = T.boundary (s₀ + t)
    let γ : ℝ → ℂ := fun t => T.boundary (s₀ + t)
    have hγ_deriv : ∀ t, deriv γ t = deriv T.boundary (s₀ + t) := fun t =>
      deriv_comp_add_const T.boundary (T.boundary_smooth.differentiable (by simp)) s₀ t
    have hγ_simple : Set.InjOn γ (Set.Ico 0 1) := fun t₁ ht₁ t₂ ht₂ heq => by
      rw [boundary_eq_iff_sub_int] at heq
      rcases heq with ⟨k, hk⟩
      have hsub : t₁ - t₂ = (k : ℝ) := by linarith
      have hk0 : k = 0 := by
        have h1 : (-1 : ℝ) < (k : ℝ) := by linarith [ht₁.1, ht₂.2]
        have h2 : (k : ℝ) < 1 := by linarith [ht₁.2, ht₂.1]
        have : -1 < k ∧ k < 1 := ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩
        omega
      rw [hk0, Int.cast_zero] at hsub; linarith
    have hU := umlaufsatz_normalized γ
      (fun t => by simp only [γ, ← add_assoc, add_right_comm]; exact T.boundary_periodic _)
      hγ_simple (T.boundary_smooth.comp (contDiff_const.add contDiff_id))
      (fun t => by rw [hγ_deriv]; exact T.boundary_regular _)
      (fun t => by simpa [γ] using hMin_all (s₀ + t))
      (by simpa [hγ_deriv, unitTangent, tangent] using hτ_s₀)
    have hτ_shift : ∀ s, deriv γ s / (‖deriv γ s‖ : ℂ) = unitTangent T (s₀ + s) :=
      fun s => by simp [hγ_deriv, unitTangent, tangent]
    simp_rw [hτ_shift] at hU
    have hdτ_shift : ∀ t, deriv (fun s => unitTangent T (s₀ + s)) t = deriv (unitTangent T) (s₀ + t) := fun t =>
      deriv_comp_add_const (unitTangent T) ((unitTangent_smooth T).differentiable (by simp)) s₀ t
    have hEq_int : (∫ t in (0 : ℝ)..1, (deriv (fun s => unitTangent T (s₀ + s)) t / unitTangent T (s₀ + t)).im) =
        ∫ s in (0 : ℝ)..1, (deriv (unitTangent T) s / unitTangent T s).im := by
      have h1 := intervalIntegral.integral_comp_add_right
        (fun s => (deriv (unitTangent T) s / unitTangent T s).im) s₀ (a := 0) (b := 1)
      have h2 := hintegrand_per.intervalIntegral_add_eq s₀ 0
      rw [zero_add] at h2
      rw [show (0 : ℝ) + s₀ = s₀ by ring, show (1 : ℝ) + s₀ = s₀ + 1 by ring, h2] at h1
      rw [← h1]
      refine intervalIntegral.integral_congr fun t _ => by rw [hdτ_shift t, add_comm]
    rw [← hEq_int, hU, mul_one]
  · -- σ = -1: γ(t) = T.boundary (s₀ - t)
    let γ : ℝ → ℂ := fun t => T.boundary (s₀ - t)
    have hγ_deriv : ∀ t, deriv γ t = -deriv T.boundary (s₀ - t) := fun t =>
      deriv_comp_sub_const T.boundary (T.boundary_smooth.differentiable (by simp)) s₀ t
    have hγ_per : Function.Periodic γ 1 := fun t => by
      simp only [γ]
      have : s₀ - (t + 1) = (s₀ - t) + (-1 : ℤ) := by push_cast; ring
      rw [this]; exact boundary_periodic_int T (-1) (s₀ - t)
    have hγ_simple : Set.InjOn γ (Set.Ico 0 1) := fun t₁ ht₁ t₂ ht₂ heq => by
      rw [boundary_eq_iff_sub_int] at heq
      rcases heq with ⟨k, hk⟩
      have hsub : t₂ - t₁ = (k : ℝ) := by linarith
      have hk0 : k = 0 := by
        have h1 : (-1 : ℝ) < (k : ℝ) := by linarith [ht₁.2, ht₂.1]
        have h2 : (k : ℝ) < 1 := by linarith [ht₁.1, ht₂.2]
        have : -1 < k ∧ k < 1 := ⟨by exact_mod_cast h1, by exact_mod_cast h2⟩
        omega
      rw [hk0, Int.cast_zero] at hsub; linarith
    have hU := umlaufsatz_normalized γ hγ_per hγ_simple
      (T.boundary_smooth.comp (contDiff_const.sub contDiff_id))
      (fun t => by rw [hγ_deriv]; exact neg_ne_zero.mpr (T.boundary_regular _))
      (fun t => by simpa [γ] using hMin_all (s₀ - t))
      (by
        rw [hγ_deriv, sub_zero, norm_neg, neg_div]
        change -unitTangent T s₀ = 1
        rw [hτ_s₀]; norm_num)
    have hτ_rev : ∀ s, deriv γ s / (‖deriv γ s‖ : ℂ) = -unitTangent T (s₀ - s) :=
      fun s => by simp [hγ_deriv, norm_neg, neg_div, unitTangent, tangent]
    simp_rw [hτ_rev] at hU
    have hdτ_rev : ∀ t, deriv (fun s => -unitTangent T (s₀ - s)) t = deriv (unitTangent T) (s₀ - t) := fun t => by
      have hd1 : HasDerivAt (fun s => unitTangent T (s₀ - s)) (-deriv (unitTangent T) (s₀ - t)) t := by
        have h := ((unitTangent_smooth T).differentiable (by simp) (s₀ - t)).hasDerivAt.scomp t
          ((hasDerivAt_id t).const_sub s₀)
        change HasDerivAt (unitTangent T ∘ fun s => s₀ - s) _ t
        refine h.congr_deriv ?_; simp [Complex.real_smul]
      simpa using hd1.neg.deriv
    have hEq_int : (∫ t in (0 : ℝ)..1, (deriv (fun s => -unitTangent T (s₀ - s)) t / (-unitTangent T (s₀ - t))).im) =
        -(∫ s in (0 : ℝ)..1, (deriv (unitTangent T) s / unitTangent T s).im) := by
      have hsimp : (fun t => (deriv (fun s => -unitTangent T (s₀ - s)) t / (-unitTangent T (s₀ - t))).im) =
          fun t => -((deriv (unitTangent T) (s₀ - t) / unitTangent T (s₀ - t)).im) :=
        funext fun t => by rw [hdτ_rev t, div_neg, Complex.neg_im]
      rw [hsimp, intervalIntegral.integral_neg]
      congr 1
      have h1 := intervalIntegral.integral_comp_sub_left
        (fun s => (deriv (unitTangent T) s / unitTangent T s).im) s₀ (a := 0) (b := 1)
      have h2 := hintegrand_per.intervalIntegral_add_eq (s₀ - 1) 0
      rw [sub_add_cancel, zero_add] at h2
      rw [sub_zero, h2] at h1
      exact h1
    rw [hEq_int] at hU
    linarith

/-! ### Part 4: Boundary Index Identity (`2 * N_in + N_on = 2 * d`) -/

private lemma hasDerivAt_list_prod_sub (T : Table) (L : List ℂ) (s : ℝ)
    (hne : ∀ a ∈ L, T.boundary s - a ≠ 0) :
    HasDerivAt (fun t => (L.map fun a => T.boundary t - a).prod)
      ((L.map fun a => T.boundary s - a).prod *
        (L.map fun a => deriv T.boundary s / (T.boundary s - a)).sum) s := by
  induction L with
  | nil =>
    simp only [List.map_nil, List.prod_nil, List.sum_nil, mul_zero]
    exact hasDerivAt_const s (1 : ℂ)
  | cons a rest ih =>
    have ha : T.boundary s - a ≠ 0 := hne a (List.mem_cons_self ..)
    have hrest : ∀ b ∈ rest, T.boundary s - b ≠ 0 := fun b hb => hne b (List.mem_cons_of_mem _ hb)
    have hd1 : HasDerivAt (fun t => T.boundary t - a) (deriv T.boundary s) s :=
      (T.boundary_smooth.differentiable (by simp) s).hasDerivAt.sub_const a
    have hd2 := ih hrest
    simp only [List.map_cons, List.prod_cons, List.sum_cons]
    convert hd1.mul hd2 using 1
    field_simp [ha]

theorem boundary_index_identity
    (T : Table) (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hIn : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T.boundary s + (ρ : ℂ) * normalVec T σ s ∈ T.interior)
    (hOut : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T.boundary s + (ρ : ℂ) * normalVec T σ s ∉ closure T.interior)
    (hExtConn : IsConnected (closure T.interior)ᶜ)
    (d : ℕ) (hd : 1 ≤ d) (Q : Polynomial ℂ) (hQ_ne : Q ≠ 0) (hQ_deg_le : Q.natDegree ≤ d)
    (hReal : ∀ s : ℝ, ((starRingEnd ℂ (Complex.I * unitTangent T s)) ^ d * Q.eval (T.boundary s)).im = 0) :
    Q.natDegree = d ∧ ∀ z : ℂ, Q.eval z = 0 → z ∈ T.interior := by
  classical
  -- Factor Q = C (leadingCoeff) * ∏_{a ∈ L} (X - C a)
  have hcard : Q.roots.card = Q.natDegree := ((IsAlgClosed.splits Q).natDegree_eq_card_roots).symm
  have hfac := Polynomial.C_leadingCoeff_mul_prod_multiset_X_sub_C hcard
  let L : List ℂ := Q.roots.toList
  have hL_len : L.length = Q.natDegree := by simp [L, hcard]
  have hQ_eval : ∀ z : ℂ, Q.eval z = Q.leadingCoeff * (L.map fun a => z - a).prod := by
    intro z
    conv_lhs => rw [← hfac]
    rw [Polynomial.eval_mul, Polynomial.eval_C, Polynomial.eval_multiset_prod]
    congr 1
    have hm : (Multiset.map (Polynomial.eval z) (Multiset.map (fun a => Polynomial.X - Polynomial.C a) Q.roots)) =
        (L.map fun a => z - a) := by
      simp only [L, Multiset.map_map, Function.comp_def, Polynomial.eval_sub, Polynomial.eval_X, Polynomial.eval_C]
      rw [← Multiset.map_coe, Multiset.coe_toList]
    rw [hm, Multiset.prod_coe]
  have hlc_ne : Q.leadingCoeff ≠ 0 := Polynomial.leadingCoeff_ne_zero.mpr hQ_ne
  -- Logarithmic derivative vanishes away from roots of Q on γ
  have hlog_eq : ∀ s : ℝ, (∀ a ∈ L, T.boundary s - a ≠ 0) →
      -(d : ℝ) * (deriv (unitTangent T) s / unitTangent T s).im +
      (L.map fun a => (deriv T.boundary s / (T.boundary s - a)).im).sum = 0 := by
    intro s hne
    let u : ℝ → ℂ := fun t => Complex.I * unitTangent T t
    have hu_ne : ∀ t, u t ≠ 0 := fun t => mul_ne_zero Complex.I_ne_zero (unitTangent_ne_zero T t)
    have hu_inv : ∀ t, starRingEnd ℂ (u t) = (u t)⁻¹ := fun t => by
      have hmul : u t * starRingEnd ℂ (u t) = 1 := by
        rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, norm_mul, Complex.norm_I, one_mul,
          norm_unitTangent]; norm_num
      exact eq_inv_of_mul_eq_one_right hmul
    have hu_deriv : HasDerivAt u (Complex.I * deriv (unitTangent T) s) s :=
      ((unitTangent_smooth T).differentiable (by simp) s).hasDerivAt.const_mul Complex.I
    have hub_deriv : HasDerivAt (fun t => (starRingEnd ℂ (u t)) ^ d)
        ((starRingEnd ℂ (u s)) ^ d * (-(d : ℂ) * (deriv (unitTangent T) s / unitTangent T s))) s := by
      have heq : (fun t => (starRingEnd ℂ (u t)) ^ d) = fun t => ((u t) ^ d)⁻¹ :=
        funext fun t => by rw [hu_inv t, inv_pow]
      rw [heq]
      have hpow : HasDerivAt (fun t => (u t) ^ d) ((d : ℂ) * (u s) ^ (d - 1) * (Complex.I * deriv (unitTangent T) s)) s :=
        hu_deriv.pow d
      have hinv := hpow.inv (pow_ne_zero d (hu_ne s))
      convert hinv using 1
      rw [hu_inv s, inv_pow]
      have hupow : (u s) ^ d = u s * (u s) ^ (d - 1) := by rw [← pow_succ', Nat.sub_add_cancel hd]
      have hτne : unitTangent T s ≠ 0 := unitTangent_ne_zero T s
      have hune : u s ≠ 0 := hu_ne s
      have hupne : (u s) ^ (d - 1) ≠ 0 := pow_ne_zero _ hune
      have hupow' : (Complex.I * unitTangent T s) ^ d =
          (Complex.I * unitTangent T s) * (Complex.I * unitTangent T s) ^ (d - 1) := by
        rw [← pow_succ', Nat.sub_add_cancel hd]
      simp only [u] at hune hupne ⊢
      field_simp [hune, hupne, hτne, Complex.I_ne_zero]
      rw [hupow']; ring
    have hQ_deriv : HasDerivAt (fun t => Q.eval (T.boundary t))
        (Q.eval (T.boundary s) * (L.map fun a => deriv T.boundary s / (T.boundary s - a)).sum) s := by
      have heq : (fun t => Q.eval (T.boundary t)) = fun t => Q.leadingCoeff * (L.map fun a => T.boundary t - a).prod :=
        funext fun t => hQ_eval (T.boundary t)
      rw [heq, hQ_eval]
      convert (hasDerivAt_list_prod_sub T L s hne).const_mul Q.leadingCoeff using 1
      ring
    let h : ℝ → ℂ := fun t => (starRingEnd ℂ (u t)) ^ d * Q.eval (T.boundary t)
    have hh_deriv : HasDerivAt h
        (h s * (-(d : ℂ) * (deriv (unitTangent T) s / unitTangent T s) +
          (L.map fun a => deriv T.boundary s / (T.boundary s - a)).sum)) s := by
      convert hub_deriv.mul hQ_deriv using 1
      simp only [h]; ring
    have hh_ne : h s ≠ 0 := by
      refine mul_ne_zero (pow_ne_zero d (by rw [hu_inv]; exact inv_ne_zero (hu_ne s))) ?_
      rw [hQ_eval]
      refine mul_ne_zero hlc_ne ?_
      refine List.prod_ne_zero fun h0 => ?_
      rcases List.mem_map.mp h0 with ⟨a, ha, hsa⟩
      exact hne a ha hsa
    have hh_real : ∀ t, h t = ((h t).re : ℂ) := fun t => Complex.ext rfl (hReal t)
    have hh_re_deriv : HasDerivAt (fun t => (h t).re) (deriv (fun t => (h t).re) s) s :=
      (Complex.reCLM.hasFDerivAt.comp_hasDerivAt s hh_deriv).differentiableAt.hasDerivAt
    have hh_ofReal_deriv : HasDerivAt h (((deriv (fun t => (h t).re) s : ℝ) : ℂ)) s := by
      have h1 := Complex.ofRealCLM.hasDerivAt.scomp s hh_re_deriv
      convert h1 using 1
      · ext t; exact hh_real t
      · simp [Complex.real_smul]
    have hderiv_eq := hh_deriv.unique hh_ofReal_deriv
    have hdiv_real : (-(d : ℂ) * (deriv (unitTangent T) s / unitTangent T s) +
        (L.map fun a => deriv T.boundary s / (T.boundary s - a)).sum) =
        (((deriv (fun t => (h t).re) s : ℝ) / (h s).re : ℝ) : ℂ) := by
      have hh_re_ne : (h s).re ≠ 0 := fun h0 => hh_ne (by rw [hh_real s, h0]; simp)
      rw [hh_real s] at hderiv_eq
      have hmul : ((h s).re : ℂ) * (-(d : ℂ) * (deriv (unitTangent T) s / unitTangent T s) +
          (L.map fun a => deriv T.boundary s / (T.boundary s - a)).sum) =
          ((h s).re : ℂ) * (((deriv (fun t => (h t).re) s : ℝ) / (h s).re : ℝ) : ℂ) := by
        rw [hderiv_eq, Complex.ofReal_div, mul_div_cancel₀ _ (Complex.ofReal_ne_zero.mpr hh_re_ne)]
      exact mul_left_cancel₀ (Complex.ofReal_ne_zero.mpr hh_re_ne) hmul
    have him0 := congrArg Complex.im hdiv_real
    simp only [Complex.ofReal_im, Complex.add_im, Complex.mul_im, Complex.neg_re, Complex.neg_im,
      Complex.natCast_re, Complex.natCast_im, neg_zero, zero_mul, add_zero] at him0
    have hlist_im : ∀ M : List ℂ, (M.sum).im = (M.map Complex.im).sum := fun M => by
      induction M with
      | nil => simp
      | cons x xs ih => simp [ih]
    rw [hlist_im, List.map_map] at him0
    exact him0
  -- Integrate each term over [0, 1]!
  have hroot_int : ∀ a : ℂ,
      IntervalIntegrable (fun s => (deriv T.boundary s / (T.boundary s - a)).im) MeasureTheory.volume 0 1 ∧
      (∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - a)).im) =
        if a ∈ T.interior then 2 * Real.pi * σ
        else if a ∈ Set.range T.boundary then Real.pi * σ
        else 0 := by
    intro a
    by_cases hin : a ∈ T.interior
    · have hne : ∀ s, T.boundary s - a ≠ 0 := fun s h0 => by
        have hfr : a ∈ frontier T.interior := by
          rw [← T.boundary_image]; exact ⟨s, sub_eq_zero.mp h0⟩
        exact hfr.2 (T.isOpen_interior.interior_eq.symm ▸ hin)
      have hcont : Continuous (fun s => (deriv T.boundary s / (T.boundary s - a)).im) :=
        Complex.continuous_im.comp ((T.boundary_smooth.continuous_deriv (by simp)).div
          (T.boundary_smooth.continuous.sub continuous_const) hne)
      refine ⟨hcont.intervalIntegrable 0 1, ?_⟩
      rw [if_pos hin]
      exact winding_eq_sigma_of_mem_interior T σ ε₀ hσ hε₀ hIn hOut hExtConn a hin
    · by_cases hon : a ∈ Set.range T.boundary
      · rcases hon with ⟨s₀, rfl⟩
        have h := winding_boundary_pv T σ ε₀ hσ hε₀ hOut hExtConn s₀
        refine ⟨h.1, ?_⟩
        rw [if_neg hin, if_pos ⟨s₀, rfl⟩]
        exact h.2
      · have hnotcl : a ∉ closure T.interior := by
          intro hcl
          have hfr : a ∈ frontier T.interior := ⟨hcl, by rw [T.isOpen_interior.interior_eq]; exact hin⟩
          rw [← T.boundary_image] at hfr
          exact hon hfr
        have hne : ∀ s, T.boundary s - a ≠ 0 := fun s h0 => hon ⟨s, sub_eq_zero.mp h0⟩
        have hcont : Continuous (fun s => (deriv T.boundary s / (T.boundary s - a)).im) :=
          Complex.continuous_im.comp ((T.boundary_smooth.continuous_deriv (by simp)).div
            (T.boundary_smooth.continuous.sub continuous_const) hne)
        refine ⟨hcont.intervalIntegrable 0 1, ?_⟩
        rw [if_neg hin, if_neg hon]
        exact winding_eq_zero_of_notMem_closure T hExtConn a hnotcl
  -- Bad set {s ∈ (0, 1] | ∃ a ∈ L, T.boundary s = a} is finite ⇒ measure 0!
  let bad : Set ℝ := {s ∈ Set.uIoc (0 : ℝ) 1 | ∃ a ∈ L, T.boundary s = a}
  have hbad_fin : bad.Finite := by
    have hsub : bad ⊆ {1} ∪ (⋃ a ∈ (L.toFinset : Set ℂ), {s ∈ Set.Ico (0 : ℝ) 1 | T.boundary s = a}) := by
      intro s ⟨hs_u, a, haL, hsa⟩
      rw [Set.uIoc_of_le zero_le_one] at hs_u
      by_cases hs1 : s = 1
      · exact Or.inl hs1
      · refine Or.inr (Set.mem_biUnion (by simpa using haL) ⟨⟨le_of_lt hs_u.1, lt_of_le_of_ne hs_u.2 hs1⟩, hsa⟩)
    refine ((Set.finite_singleton 1).union ((Finset.finite_toSet L.toFinset).biUnion fun a _ => ?_)).subset hsub
    refine Set.Subsingleton.finite fun s₁ hs₁ s₂ hs₂ => ?_
    exact T.boundary_simple hs₁.1 hs₂.1 (hs₁.2.trans hs₂.2.symm)
  have hae_eq : ∀ᵐ s ∂MeasureTheory.volume, s ∈ Set.uIoc (0 : ℝ) 1 →
      (-(d : ℝ) * (deriv (unitTangent T) s / unitTangent T s).im +
        (L.map fun a => (deriv T.boundary s / (T.boundary s - a)).im).sum) = 0 := by
    rw [MeasureTheory.ae_iff]
    refine MeasureTheory.measure_mono_null (fun s hs => ?_) (hbad_fin.measure_zero MeasureTheory.volume)
    simp only [Set.mem_setOf_eq, not_forall] at hs
    rcases hs with ⟨hs_u, hne0⟩
    refine ⟨hs_u, ?_⟩
    by_contra hno
    push Not at hno
    exact hne0 (hlog_eq s fun a ha hsub => hno a ha (sub_eq_zero.mp hsub))
  have hint_zero : (∫ s in (0 : ℝ)..1,
      (-(d : ℝ) * (deriv (unitTangent T) s / unitTangent T s).im +
        (L.map fun a => (deriv T.boundary s / (T.boundary s - a)).im).sum)) = 0 := by
    rw [intervalIntegral.integral_congr_ae hae_eq, intervalIntegral.integral_zero]
  -- Distribute integral over sum
  have hlist_int : ∀ M : List ℂ,
      IntervalIntegrable (fun s => (M.map fun a => (deriv T.boundary s / (T.boundary s - a)).im).sum)
        MeasureTheory.volume 0 1 ∧
      (∫ s in (0 : ℝ)..1, (M.map fun a => (deriv T.boundary s / (T.boundary s - a)).im).sum) =
        (M.map fun a => ∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - a)).im).sum := by
    intro M
    induction M with
    | nil => simp
    | cons a rest ih =>
      simp only [List.map_cons, List.sum_cons]
      refine ⟨(hroot_int a).1.add ih.1, ?_⟩
      rw [intervalIntegral.integral_add (hroot_int a).1 ih.1, ih.2]
  have hτ_cont : Continuous (fun s => (deriv (unitTangent T) s / unitTangent T s).im) :=
    Complex.continuous_im.comp (((unitTangent_smooth T).continuous_deriv (by simp)).div
      (unitTangent_smooth T).continuous (unitTangent_ne_zero T))
  rw [intervalIntegral.integral_add ((hτ_cont.intervalIntegrable 0 1).const_mul (-(d : ℝ))) (hlist_int L).1,
    intervalIntegral.integral_const_mul, umlaufsatz T σ ε₀ hσ hε₀ hIn, (hlist_int L).2] at hint_zero
  -- Count N_in and N_on!
  let N_in : ℕ := (L.filter fun a => decide (a ∈ T.interior)).length
  let N_on : ℕ := (L.filter fun a => decide (a ∉ T.interior ∧ a ∈ Set.range T.boundary)).length
  have hsum_count : ∀ M : List ℂ,
      (M.map fun a => ∫ s in (0 : ℝ)..1, (deriv T.boundary s / (T.boundary s - a)).im).sum =
      (2 * ((M.filter fun a => decide (a ∈ T.interior)).length : ℝ) +
        ((M.filter fun a => decide (a ∉ T.interior ∧ a ∈ Set.range T.boundary)).length : ℝ)) *
        (Real.pi * σ) := by
    intro M
    induction M with
    | nil => simp
    | cons a rest ih =>
      simp only [List.map_cons, List.sum_cons, ih, (hroot_int a).2, List.filter_cons]
      by_cases hin : a ∈ T.interior
      · simp [hin]; ring
      · by_cases hon : a ∈ Set.range T.boundary
        · simp [hin, hon]; ring
        · simp [hin, hon]
  have hcount_le : ∀ M : List ℂ,
      (M.filter fun a => decide (a ∈ T.interior)).length +
      (M.filter fun a => decide (a ∉ T.interior ∧ a ∈ Set.range T.boundary)).length ≤ M.length := by
    intro M
    induction M with
    | nil => simp
    | cons a rest ih =>
      simp only [List.filter_cons, List.length_cons]
      by_cases hin : a ∈ T.interior
      · simp only [hin, decide_true, not_true_eq_false, false_and, decide_false, Bool.false_eq_true, ↓reduceIte, List.length_cons]; omega
      · by_cases hon : a ∈ Set.range T.boundary
        · simp only [hin, hon, decide_false, Bool.false_eq_true, not_false_eq_true, and_self, decide_true, ↓reduceIte, List.length_cons]; omega
        · simp only [hin, hon, decide_false, Bool.false_eq_true, not_false_eq_true, and_false, ↓reduceIte, List.length_cons]; omega
  rw [hsum_count L] at hint_zero
  have hpiσ_ne : Real.pi * σ ≠ 0 := by
    rcases hσ with rfl | rfl <;> [exact mul_ne_zero Real.pi_ne_zero one_ne_zero;
      exact mul_ne_zero Real.pi_ne_zero (by norm_num)]
  have hident_R : (2 * (N_in : ℝ) + (N_on : ℝ) - 2 * (d : ℝ)) * (Real.pi * σ) = 0 := by
    dsimp only [N_in, N_on]; linear_combination hint_zero
  have hident : 2 * N_in + N_on = 2 * d := by
    have h0 : 2 * (N_in : ℝ) + (N_on : ℝ) = 2 * (d : ℝ) :=
      sub_eq_zero.mp ((mul_eq_zero.mp hident_R).resolve_right hpiσ_ne)
    exact_mod_cast h0
  have hle_tot : N_in + N_on ≤ d := (hcount_le L).trans (by rw [hL_len]; exact hQ_deg_le)
  have hNin_eq : N_in = d := by omega
  have hNon_eq : N_on = 0 := by omega
  have hdeg_eq : Q.natDegree = d := by
    have hle1 : N_in ≤ L.length := List.length_filter_le _ _
    omega
  refine ⟨hdeg_eq, fun z hz => ?_⟩
  have hz_mem : z ∈ L := by
    simp only [L, Multiset.mem_toList, Polynomial.mem_roots hQ_ne, Polynomial.IsRoot]; exact hz
  have hfilt_eq : (L.filter fun a => decide (a ∈ T.interior)).length = L.length := by
    rw [hL_len, hdeg_eq]; exact hNin_eq
  have hall : ∀ a ∈ L, decide (a ∈ T.interior) = true :=
    List.length_filter_eq_length_iff.mp hfilt_eq
  exact of_decide_eq_true (hall z hz_mem)

end

end MagneticBilliards.ModWinding

end ModWindingSection

section ModCollarSection

open scoped BigOperators ContDiff
open MagneticBilliards

namespace MagneticBilliards.ModCollar

noncomputable section

def unitTangent (T : Table) (s : ℝ) : ℂ :=
  tangent T s / (‖tangent T s‖ : ℂ)

def normalVec (T : Table) (σ : ℝ) (s : ℝ) : ℂ :=
  (σ : ℂ) * Complex.I * unitTangent T s

def collarMap (T : Table) (σ : ℝ) (p : ℝ × ℝ) : ℂ :=
  T.boundary p.1 + (p.2 : ℂ) * normalVec T σ p.1

/-! ### Basic periodicity, smoothness, and geometry of `unitTangent` and `normalVec` -/

private lemma boundary_periodic_int (T : Table) (k : ℤ) (s : ℝ) :
    T.boundary (s + k) = T.boundary s := by
  simpa using T.boundary_periodic.int_mul k s

private lemma deriv_boundary_periodic (T : Table) : Function.Periodic (deriv T.boundary) 1 := by
  intro s
  have h1 : (fun t => T.boundary (t + 1)) = T.boundary := funext T.boundary_periodic
  have hd : HasDerivAt (fun t => T.boundary (t + 1)) ((1 : ℝ) • deriv T.boundary (s + 1)) s :=
    ((T.boundary_smooth.differentiable (by simp)) (s + 1)).hasDerivAt.scomp s
      ((hasDerivAt_id s).add_const 1)
  have h2 : deriv (fun t => T.boundary (t + 1)) s = deriv T.boundary (s + 1) := by
    simpa using hd.deriv
  rw [h1] at h2
  exact h2.symm

private lemma unitTangent_periodic (T : Table) : Function.Periodic (unitTangent T) 1 := by
  intro s; simp only [unitTangent, tangent, deriv_boundary_periodic T s]

private lemma normalVec_periodic (T : Table) (σ : ℝ) : Function.Periodic (normalVec T σ) 1 := by
  intro s; simp only [normalVec, unitTangent_periodic T s]

private lemma normalVec_periodic_int (T : Table) (σ : ℝ) (k : ℤ) (s : ℝ) :
    normalVec T σ (s + k) = normalVec T σ s := by
  simpa using (normalVec_periodic T σ).int_mul k s

private lemma collarMap_periodic_int (T : Table) (σ : ℝ) (k : ℤ) (s ρ : ℝ) :
    collarMap T σ (s + k, ρ) = collarMap T σ (s, ρ) := by
  simp only [collarMap, boundary_periodic_int, normalVec_periodic_int]

private lemma unitTangent_smooth (T : Table) : ContDiff ℝ ∞ (unitTangent T) := by
  have hd : ContDiff ℝ ∞ (deriv T.boundary) :=
    contDiffOn_univ.mp (T.boundary_smooth.contDiffOn.deriv_of_isOpen isOpen_univ (by simp))
  have hne : ∀ s, deriv T.boundary s ≠ 0 := T.boundary_regular
  have heq : unitTangent T = fun s => (‖deriv T.boundary s‖)⁻¹ • deriv T.boundary s := by
    ext s; simp only [unitTangent, tangent, Complex.real_smul, Complex.ofReal_inv, div_eq_inv_mul]
  rw [heq]
  exact ((ContDiff.norm ℝ hd hne).inv (fun s => norm_ne_zero_iff.mpr (hne s))).smul hd

private lemma normalVec_smooth (T : Table) (σ : ℝ) : ContDiff ℝ ∞ (normalVec T σ) :=
  contDiff_const.mul (unitTangent_smooth T)

private lemma collarMap_smooth (T : Table) (σ : ℝ) : ContDiff ℝ ∞ (collarMap T σ) := by
  unfold collarMap
  have h1 : ContDiff ℝ ∞ (fun p : ℝ × ℝ => T.boundary p.1) :=
    T.boundary_smooth.comp contDiff_fst
  have h2 : ContDiff ℝ ∞ (fun p : ℝ × ℝ => (p.2 : ℂ)) :=
    Complex.ofRealCLM.contDiff.comp contDiff_snd
  have h3 : ContDiff ℝ ∞ (fun p : ℝ × ℝ => normalVec T σ p.1) :=
    (normalVec_smooth T σ).comp contDiff_fst
  exact h1.add (h2.mul h3)

private lemma norm_unitTangent (T : Table) (s : ℝ) : ‖unitTangent T s‖ = 1 := by
  have hne : ‖tangent T s‖ ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
  simp [unitTangent, hne]

private lemma norm_normalVec (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    ‖normalVec T σ s‖ = 1 := by
  simp only [normalVec, norm_mul, Complex.norm_real, Real.norm_eq_abs, Complex.norm_I,
    norm_unitTangent, mul_one]
  rcases hσ with rfl | rfl <;> norm_num

private lemma normalVec_ne_zero (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    normalVec T σ s ≠ 0 :=
  norm_ne_zero_iff.mp (by rw [norm_normalVec T σ hσ s]; norm_num)

private lemma dot_eq_re_mul_conj (v w : ℂ) : dot v w = (v * starRingEnd ℂ w).re := by
  simp [dot, Complex.mul_re, Complex.conj_re, Complex.conj_im]

private lemma dot_self_eq_norm_sq (v : ℂ) : dot v v = ‖v‖ ^ 2 := by
  rw [dot_eq_re_mul_conj, Complex.mul_conj, Complex.normSq_eq_norm_sq]
  norm_cast

private lemma dot_unitTangent_self (T : Table) (s : ℝ) :
    dot (unitTangent T s) (unitTangent T s) = 1 := by
  rw [dot_self_eq_norm_sq, norm_unitTangent]; norm_num

private lemma dot_normalVec_self (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    dot (normalVec T σ s) (normalVec T σ s) = 1 := by
  rw [dot_self_eq_norm_sq, norm_normalVec T σ hσ s]; norm_num

private lemma dot_unitTangent_normalVec (T : Table) (σ : ℝ) (s : ℝ) :
    dot (unitTangent T s) (normalVec T σ s) = 0 := by
  simp only [dot, normalVec, Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
    Complex.I_re, Complex.I_im]
  ring

private lemma dot_normalVec_unitTangent (T : Table) (σ : ℝ) (s : ℝ) :
    dot (normalVec T σ s) (unitTangent T s) = 0 := by
  simp only [dot, normalVec, Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
    Complex.I_re, Complex.I_im]
  ring

private lemma tangent_eq_norm_mul_unitTangent (T : Table) (s : ℝ) :
    tangent T s = (‖tangent T s‖ : ℂ) * unitTangent T s := by
  have hne : (‖tangent T s‖ : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr (T.boundary_regular s))
  simp only [unitTangent]
  rw [mul_div_cancel₀ _ hne]

private lemma dot_smul_left (c : ℝ) (v w : ℂ) : dot (c • v) w = c * dot v w := by
  simp only [dot, Complex.real_smul, Complex.mul_re, Complex.mul_im, Complex.ofReal_re,
    Complex.ofReal_im]
  ring

private lemma dot_add_left (u v w : ℂ) : dot (u + v) w = dot u w + dot v w := by
  simp only [dot, Complex.add_re, Complex.add_im]; ring

private lemma dot_smul_right (c : ℝ) (v w : ℂ) : dot v (c • w) = c * dot v w := by
  simp only [dot, Complex.real_smul, Complex.mul_re, Complex.mul_im, Complex.ofReal_re,
    Complex.ofReal_im]
  ring

private lemma dot_tangent_normalVec (T : Table) (σ : ℝ) (s : ℝ) :
    dot (tangent T s) (normalVec T σ s) = 0 := by
  rw [tangent_eq_norm_mul_unitTangent, ← Complex.real_smul, dot_smul_left,
    dot_unitTangent_normalVec, mul_zero]

/-! ### Invertible differential of `collarMap` at `(s, 0)` -/

private def dCollarEquiv (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    (ℝ × ℝ) ≃L[ℝ] ℂ := by
  let τ := unitTangent T s
  let n := normalVec T σ s
  let L : (ℝ × ℝ) →ₗ[ℝ] ℂ :=
    { toFun := fun p => p.1 • tangent T s + p.2 • n
      map_add' := fun p q => by simp [add_smul]; abel
      map_smul' := fun c p => by simp [smul_add, mul_smul] }
  let Linv : ℂ →ₗ[ℝ] (ℝ × ℝ) :=
    { toFun := fun w => (dot w τ / ‖tangent T s‖, dot w n)
      map_add' := fun u v => by
        ext <;> simp [dot_add_left, add_div]
      map_smul' := fun c v => by
        apply Prod.ext
        · change dot (c • v) τ / ‖tangent T s‖ = c * (dot v τ / ‖tangent T s‖)
          rw [dot_smul_left]; ring
        · change dot (c • v) n = c * dot v n
          rw [dot_smul_left] }
  have hnorm : ‖tangent T s‖ ≠ 0 := norm_ne_zero_iff.mpr (T.boundary_regular s)
  have hσsq : σ ^ 2 = 1 := by rcases hσ with rfl | rfl <;> norm_num
  have hτsq : τ.re ^ 2 + τ.im ^ 2 = 1 := by
    have h := dot_unitTangent_self T s
    simpa [dot, τ, sq] using h
  have hdt : dot (tangent T s) τ = ‖tangent T s‖ := by
    conv_lhs => rw [tangent_eq_norm_mul_unitTangent]
    rw [← Complex.real_smul, dot_smul_left, dot_unitTangent_self, mul_one]
  have hleft : Function.LeftInverse Linv L := by
    intro p
    apply Prod.ext
    · simp only [L, Linv, LinearMap.coe_mk, AddHom.coe_mk]
      rw [dot_add_left, dot_smul_left, dot_smul_left, dot_normalVec_unitTangent, mul_zero,
        add_zero, hdt, mul_div_cancel_right₀ _ hnorm]
    · simp only [L, Linv, LinearMap.coe_mk, AddHom.coe_mk]
      rw [dot_add_left, dot_smul_left, dot_smul_left, dot_tangent_normalVec,
        dot_normalVec_self T σ hσ s]
      ring
  have hright : Function.RightInverse Linv L := by
    intro w
    simp only [L, Linv, LinearMap.coe_mk, AddHom.coe_mk]
    have h1 : (dot w τ / ‖tangent T s‖) • tangent T s = dot w τ • τ := by
      conv_lhs => arg 2; rw [tangent_eq_norm_mul_unitTangent]
      rw [← Complex.real_smul, smul_smul, div_mul_cancel₀ _ hnorm]
    rw [h1]
    apply Complex.ext
    · simp only [Complex.add_re, Complex.real_smul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, dot, n, normalVec, τ, Complex.I_re, Complex.I_im, Complex.mul_im]
      rcases hσ with rfl | rfl <;> linear_combination w.re * hτsq
    · simp only [Complex.add_im, Complex.real_smul, Complex.mul_im, Complex.ofReal_re,
        Complex.ofReal_im, dot, n, normalVec, τ, Complex.I_re, Complex.I_im, Complex.mul_re]
      rcases hσ with rfl | rfl <;> linear_combination w.im * hτsq
  exact (LinearEquiv.ofLinearMap L Linv
    (LinearMap.ext fun w => hright w)
    (LinearMap.ext fun p => hleft p)).toContinuousLinearEquiv

private lemma dCollarEquiv_apply (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ)
    (p : ℝ × ℝ) :
    dCollarEquiv T σ hσ s p = p.1 • tangent T s + p.2 • normalVec T σ s := rfl

private lemma dCollarEquiv_symm_snd (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ)
    (w : ℂ) :
    ((dCollarEquiv T σ hσ s).symm w).2 = dot w (normalVec T σ s) := rfl

private lemma hasFDerivAt_collarMap_zero (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    HasFDerivAt (collarMap T σ) (dCollarEquiv T σ hσ s : (ℝ × ℝ) →L[ℝ] ℂ) (s, 0) := by
  have hγ : HasDerivAt T.boundary (tangent T s) s :=
    (T.boundary_smooth.differentiable (by simp) s).hasDerivAt
  have h1 : HasFDerivAt (fun p : ℝ × ℝ => T.boundary p.1)
      ((ContinuousLinearMap.smulRight (1 : ℝ →L[ℝ] ℝ) (tangent T s)).comp
        (ContinuousLinearMap.fst ℝ ℝ ℝ)) (s, 0) :=
    hγ.hasFDerivAt.comp (s, 0) (hasFDerivAt_fst)
  have hn : HasDerivAt (normalVec T σ) (deriv (normalVec T σ) s) s :=
    ((normalVec_smooth T σ).differentiable (by simp) s).hasDerivAt
  have h2a : HasFDerivAt (fun p : ℝ × ℝ => (p.2 : ℂ))
      (Complex.ofRealCLM.comp (ContinuousLinearMap.snd ℝ ℝ ℝ)) (s, 0) :=
    Complex.ofRealCLM.hasFDerivAt.comp (s, 0) hasFDerivAt_snd
  have h2b := hn.hasFDerivAt.comp (s, (0 : ℝ)) (hasFDerivAt_fst (𝕜 := ℝ) (E := ℝ) (F := ℝ))
  have h2 := h2a.mul h2b
  have hsum := h1.add h2
  have hfun : collarMap T σ =
      (fun p : ℝ × ℝ => T.boundary p.1) + (fun p : ℝ × ℝ => (p.2 : ℂ)) * (normalVec T σ ∘ Prod.fst) := rfl
  rw [hfun]
  convert hsum using 1
  ext p
  · simp [dCollarEquiv_apply, Complex.real_smul]
  · simp [dCollarEquiv_apply, Complex.real_smul]

private lemma hasStrictFDerivAt_collarMap_zero (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) (s : ℝ) :
    HasStrictFDerivAt (collarMap T σ) (dCollarEquiv T σ hσ s : (ℝ × ℝ) →L[ℝ] ℂ) (s, 0) :=
  ((collarMap_smooth T σ).contDiffAt).hasStrictFDerivAt'
    (hasFDerivAt_collarMap_zero T σ hσ s) (by simp)

/-! ### Part A1: Tubular neighborhood, `σ, ε₀, hIn, hOut`, and `hExtConn` -/

private lemma exists_local_open_radius (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) :
    ∃ ε > 0, ∀ W : Set (ℝ × ℝ), IsOpen W → W ⊆ Set.univ ×ˢ Set.Ioo (-ε) ε →
      IsOpen (collarMap T σ '' W) := by
  have hcov : ∀ s ∈ Set.Icc (0 : ℝ) 1,
      ∃ δ > 0, ∃ η > 0,
        Set.Ioo (s - δ) (s + δ) ×ˢ Set.Ioo (-η) η ⊆
          ((hasStrictFDerivAt_collarMap_zero T σ hσ s).toOpenPartialHomeomorph
            (collarMap T σ)).source := by
    intro s _
    set e := (hasStrictFDerivAt_collarMap_zero T σ hσ s).toOpenPartialHomeomorph (collarMap T σ)
    have hmem : (s, (0 : ℝ)) ∈ e.source :=
      (hasStrictFDerivAt_collarMap_zero T σ hσ s).mem_toOpenPartialHomeomorph_source
    have hnhds : e.source ∈ nhds (s, (0 : ℝ)) := e.open_source.mem_nhds hmem
    rw [nhds_prod_eq, Filter.mem_prod_iff] at hnhds
    obtain ⟨U₁, hU₁, U₂, hU₂, hsub⟩ := hnhds
    obtain ⟨δ, hδ, hB₁⟩ := Metric.mem_nhds_iff.mp hU₁
    obtain ⟨η, hη, hB₂⟩ := Metric.mem_nhds_iff.mp hU₂
    refine ⟨δ, hδ, η, hη, fun p hp => hsub ⟨hB₁ ?_, hB₂ ?_⟩⟩
    · simp only [Metric.mem_ball, Real.dist_eq]
      exact abs_lt.mpr ⟨by linarith [hp.1.1], by linarith [hp.1.2]⟩
    · simp only [Metric.mem_ball, Real.dist_eq, sub_zero]
      exact abs_lt.mpr ⟨by linarith [hp.2.1], by linarith [hp.2.2]⟩
  choose δ hδ η hη hsub using hcov
  have hcomp : IsCompact (Set.Icc (0 : ℝ) 1) := isCompact_Icc
  obtain ⟨F, hF⟩ := hcomp.elim_finite_subcover
    (fun s : Set.Icc (0 : ℝ) 1 => Set.Ioo (s.1 - δ s.1 s.2) (s.1 + δ s.1 s.2))
    (fun s => isOpen_Ioo)
    (fun x hx => Set.mem_iUnion.mpr ⟨⟨x, hx⟩, by constructor <;> linarith [hδ x hx]⟩)
  have hFne : F.Nonempty := by
    by_contra h
    rw [Finset.not_nonempty_iff_eq_empty] at h
    have h0 : (0 : ℝ) ∈ Set.Icc (0 : ℝ) 1 := ⟨le_rfl, zero_le_one⟩
    have := hF h0
    simp [h] at this
  let ε : ℝ := F.inf' hFne (fun s => η s.1 s.2)
  have hε : 0 < ε := (Finset.lt_inf'_iff hFne).mpr fun s _ => hη s.1 s.2
  refine ⟨ε, hε, fun W hW hWsub => ?_⟩
  rw [isOpen_iff_mem_nhds]
  rintro z ⟨⟨s, ρ⟩, hpW, rfl⟩
  let k : ℤ := ⌊s⌋
  let s' : ℝ := Int.fract s
  have hs'_mem : s' ∈ Set.Icc (0 : ℝ) 1 := ⟨Int.fract_nonneg s, le_of_lt (Int.fract_lt_one s)⟩
  have hcov_s' := hF hs'_mem
  simp only [Set.mem_iUnion] at hcov_s'
  obtain ⟨c, hcF, hs'_Ioo⟩ := hcov_s'
  set e := (hasStrictFDerivAt_collarMap_zero T σ hσ c.1).toOpenPartialHomeomorph (collarMap T σ)
  have hρ_lt : ρ ∈ Set.Ioo (-(η c.1 c.2)) (η c.1 c.2) := by
    have hle : ε ≤ η c.1 c.2 := Finset.inf'_le (fun s => η s.1 s.2) hcF
    have hρW := (hWsub hpW).2
    exact ⟨by linarith [hρW.1], by linarith [hρW.2]⟩
  let W' : Set (ℝ × ℝ) := (fun p : ℝ × ℝ => (p.1 + (k : ℝ), p.2)) ⁻¹' W ∩ e.source
  have hW'_open : IsOpen W' :=
    (hW.preimage ((continuous_fst.add continuous_const).prodMk continuous_snd)).inter e.open_source
  have hp'_mem : (s', ρ) ∈ W' := by
    refine ⟨?_, hsub c.1 c.2 ⟨hs'_Ioo, hρ_lt⟩⟩
    change (s' + (k : ℝ), ρ) ∈ W
    have : s' + (k : ℝ) = s := Int.fract_add_floor s
    rwa [this]
  have himg_open : IsOpen (e '' W') :=
    e.isOpen_image_iff_of_subset_source Set.inter_subset_right |>.mpr hW'_open
  have hz_eq : e (s', ρ) = collarMap T σ (s, ρ) := by
    have hcoe : (e : (ℝ × ℝ) → ℂ) = collarMap T σ :=
      (hasStrictFDerivAt_collarMap_zero T σ hσ c.1).toOpenPartialHomeomorph_coe
    rw [hcoe]
    have hs_eq : s = s' + (k : ℝ) := (Int.fract_add_floor s).symm
    conv_rhs => rw [hs_eq]
    exact (collarMap_periodic_int T σ k s' ρ).symm
  have hsub_img : e '' W' ⊆ collarMap T σ '' W := by
    rintro y ⟨⟨t, r⟩, ⟨htW, _⟩, rfl⟩
    have hcoe : (e : (ℝ × ℝ) → ℂ) = collarMap T σ :=
      (hasStrictFDerivAt_collarMap_zero T σ hσ c.1).toOpenPartialHomeomorph_coe
    rw [hcoe]
    exact ⟨(t + (k : ℝ), r), htW, collarMap_periodic_int T σ k t r⟩
  exact Filter.mem_of_superset (himg_open.mem_nhds ⟨(s', ρ), hp'_mem, hz_eq⟩) hsub_img

private lemma exists_disjoint_boundary_radius (T : Table) (σ : ℝ) (hσ : σ = 1 ∨ σ = -1) :
    ∃ ε > 0, ∀ s₁ s₂ : ℝ, ∀ ρ ∈ Set.Ioo (-ε) ε, ρ ≠ 0 →
      collarMap T σ (s₁, ρ) ≠ T.boundary s₂ := by
  by_contra h
  push Not at h
  have hseq : ∀ n : ℕ, ∃ s₁ ∈ Set.Icc (0 : ℝ) 1, ∃ s₂ ∈ Set.Icc (0 : ℝ) 1,
      ∃ ρ : ℝ, |ρ| < (1 : ℝ) / (n + 1) ∧ ρ ≠ 0 ∧ collarMap T σ (s₁, ρ) = T.boundary s₂ := by
    intro n
    have hpos : (0 : ℝ) < 1 / (n + 1 : ℝ) := by positivity
    obtain ⟨s₁, s₂, ρ, hρ, hρne, heq⟩ := h (1 / (n + 1 : ℝ)) hpos
    refine ⟨Int.fract s₁, ⟨Int.fract_nonneg _, le_of_lt (Int.fract_lt_one _)⟩,
            Int.fract s₂, ⟨Int.fract_nonneg _, le_of_lt (Int.fract_lt_one _)⟩,
            ρ, abs_lt.mpr hρ, hρne, ?_⟩
    have h1 : collarMap T σ (Int.fract s₁, ρ) = collarMap T σ (s₁, ρ) := by
      have hs : s₁ = Int.fract s₁ + (⌊s₁⌋ : ℝ) := (Int.fract_add_floor s₁).symm
      conv_rhs => rw [hs]
      exact (collarMap_periodic_int T σ ⌊s₁⌋ (Int.fract s₁) ρ).symm
    have h2 : T.boundary (Int.fract s₂) = T.boundary s₂ := by
      have hs : s₂ = Int.fract s₂ + (⌊s₂⌋ : ℝ) := (Int.fract_add_floor s₂).symm
      conv_rhs => rw [hs]
      exact (boundary_periodic_int T ⌊s₂⌋ (Int.fract s₂)).symm
    rw [h1, h2, heq]
  choose s₁ hs₁ s₂ hs₂ ρ hρlt hρne heq using hseq
  have hcomp : IsCompact (Set.Icc (0 : ℝ) 1 ×ˢ Set.Icc (0 : ℝ) 1) :=
    isCompact_Icc.prod isCompact_Icc
  obtain ⟨⟨a, b⟩, ⟨ha, hb⟩, φ, hφ_mono, hφ_tend⟩ :=
    hcomp.tendsto_subseq (fun n => show (s₁ n, s₂ n) ∈ _ from ⟨hs₁ n, hs₂ n⟩)
  have hs₁_tend : Filter.Tendsto (fun n => s₁ (φ n)) Filter.atTop (nhds a) :=
    (continuous_fst.tendsto (a, b)).comp hφ_tend
  have hs₂_tend : Filter.Tendsto (fun n => s₂ (φ n)) Filter.atTop (nhds b) :=
    (continuous_snd.tendsto (a, b)).comp hφ_tend
  have hρ_tend : Filter.Tendsto (fun n => ρ (φ n)) Filter.atTop (nhds 0) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    obtain ⟨N, hN⟩ := exists_nat_gt (1 / ε)
    refine ⟨N, fun n hn => ?_⟩
    rw [Real.dist_eq, sub_zero]
    have hφn : N ≤ φ n := le_trans hn (hφ_mono.id_le n)
    have h1 : (1 : ℝ) / ((φ n : ℝ) + 1) < ε := by
      rw [div_lt_iff₀ (by positivity)]
      have hN' : 1 < (N : ℝ) * ε := (div_lt_iff₀ hε).mp hN
      have hle : (N : ℝ) ≤ (φ n : ℝ) := by exact_mod_cast hφn
      nlinarith
    exact lt_trans (hρlt (φ n)) h1
  have hab_eq : T.boundary a = T.boundary b := by
    have hLHS : Filter.Tendsto (fun n => collarMap T σ (s₁ (φ n), ρ (φ n)))
        Filter.atTop (nhds (collarMap T σ (a, 0))) :=
      ((collarMap_smooth T σ).continuous.tendsto (a, 0)).comp (hs₁_tend.prodMk_nhds hρ_tend)
    have hRHS : Filter.Tendsto (fun n => T.boundary (s₂ (φ n)))
        Filter.atTop (nhds (T.boundary b)) :=
      (T.boundary_smooth.continuous.tendsto b).comp hs₂_tend
    have heq' : (fun n => collarMap T σ (s₁ (φ n), ρ (φ n))) = fun n => T.boundary (s₂ (φ n)) :=
      funext fun n => heq (φ n)
    rw [heq'] at hLHS
    have := tendsto_nhds_unique hLHS hRHS
    simpa [collarMap] using this
  -- Since a, b ∈ [0, 1] and T.boundary a = T.boundary b, a - b ∈ {-1, 0, 1}
  have hshift : ∃ k : ℤ, b + (k : ℝ) = a := by
    by_cases ha1 : a = 1
    · by_cases hb1 : b = 1
      · exact ⟨0, by simp [ha1, hb1]⟩
      · have hb_ico : b ∈ Set.Ico (0 : ℝ) 1 := ⟨hb.1, lt_of_le_of_ne hb.2 hb1⟩
        have h0_ico : (0 : ℝ) ∈ Set.Ico (0 : ℝ) 1 := ⟨le_rfl, zero_lt_one⟩
        have h0b : T.boundary 0 = T.boundary b := by
          have : T.boundary 1 = T.boundary 0 := by simpa using T.boundary_periodic 0
          rw [← this, ← ha1, hab_eq]
        have hb0 : b = 0 := (T.boundary_simple h0_ico hb_ico h0b).symm
        exact ⟨1, by simp [ha1, hb0]⟩
    · have ha_ico : a ∈ Set.Ico (0 : ℝ) 1 := ⟨ha.1, lt_of_le_of_ne ha.2 ha1⟩
      by_cases hb1 : b = 1
      · have h0_ico : (0 : ℝ) ∈ Set.Ico (0 : ℝ) 1 := ⟨le_rfl, zero_lt_one⟩
        have ha0 : T.boundary a = T.boundary 0 := by
          have : T.boundary 1 = T.boundary 0 := by simpa using T.boundary_periodic 0
          rw [← this, ← hb1, hab_eq]
        have ha_eq0 : a = 0 := T.boundary_simple ha_ico h0_ico ha0
        exact ⟨-1, by simp [ha_eq0, hb1]⟩
      · have hb_ico : b ∈ Set.Ico (0 : ℝ) 1 := ⟨hb.1, lt_of_le_of_ne hb.2 hb1⟩
        exact ⟨0, by simp [T.boundary_simple ha_ico hb_ico hab_eq]⟩
  obtain ⟨k, hk⟩ := hshift
  set e := (hasStrictFDerivAt_collarMap_zero T σ hσ a).toOpenPartialHomeomorph (collarMap T σ)
  have hsrc : e.source ∈ nhds (a, (0 : ℝ)) :=
    e.open_source.mem_nhds
      (hasStrictFDerivAt_collarMap_zero T σ hσ a).mem_toOpenPartialHomeomorph_source
  have htend1 : Filter.Tendsto (fun n => (s₁ (φ n), ρ (φ n))) Filter.atTop (nhds (a, 0)) :=
    hs₁_tend.prodMk_nhds hρ_tend
  have htend2 : Filter.Tendsto (fun n => (s₂ (φ n) + (k : ℝ), (0 : ℝ))) Filter.atTop (nhds (a, 0)) := by
    have : Filter.Tendsto (fun n => s₂ (φ n) + (k : ℝ)) Filter.atTop (nhds a) := by
      rw [← hk]
      exact hs₂_tend.add tendsto_const_nhds
    exact this.prodMk_nhds tendsto_const_nhds
  have hev : ∀ᶠ n in Filter.atTop,
      (s₁ (φ n), ρ (φ n)) ∈ e.source ∧ (s₂ (φ n) + (k : ℝ), (0 : ℝ)) ∈ e.source :=
    (htend1.eventually hsrc).and (htend2.eventually hsrc)
  obtain ⟨n, h1, h2⟩ := hev.exists
  have hcoe : (e : (ℝ × ℝ) → ℂ) = collarMap T σ :=
    (hasStrictFDerivAt_collarMap_zero T σ hσ a).toOpenPartialHomeomorph_coe
  have hfeq : e (s₁ (φ n), ρ (φ n)) = e (s₂ (φ n) + (k : ℝ), (0 : ℝ)) := by
    rw [hcoe, heq (φ n)]
    simp only [collarMap, Complex.ofReal_zero, zero_mul, add_zero, boundary_periodic_int]
  have hpeq := e.injOn h1 h2 hfeq
  have hρ0 : ρ (φ n) = 0 := congrArg Prod.snd hpeq
  exact hρne (φ n) hρ0

private lemma connected_disjoint_frontier_trichotomy (T : Table) {S : Set ℂ}
    (hS_conn : IsConnected S) (hS_disj : Disjoint S (frontier T.interior)) :
    S ⊆ T.interior ∨ S ⊆ (closure T.interior)ᶜ := by
  have hcov : S ⊆ T.interior ∪ (closure T.interior)ᶜ := by
    intro z hz
    by_cases hcl : z ∈ closure T.interior
    · left
      by_contra hint
      have hfr : z ∈ frontier T.interior := ⟨hcl, by rwa [T.isOpen_interior.interior_eq]⟩
      exact Set.disjoint_left.mp hS_disj hz hfr
    · exact Or.inr hcl
  by_cases hne : (S ∩ T.interior).Nonempty
  · left
    exact hS_conn.isPreconnected.subset_left_of_subset_union
      T.isOpen_interior isClosed_closure.isOpen_compl
      (Set.disjoint_left.mpr fun z hz1 hz2 => hz2 (subset_closure hz1))
      hcov hne
  · right
    intro z hz
    rcases hcov hz with hi | ho
    · exact (hne ⟨z, hz, hi⟩).elim
    · exact ho

theorem exists_collar_and_exterior_connected (T : Table) :
    ∃ (σ ε₀ : ℝ),
      (σ = 1 ∨ σ = -1) ∧
      0 < ε₀ ∧
      (∀ W : Set (ℝ × ℝ), IsOpen W → W ⊆ Set.univ ×ˢ Set.Ioo (-ε₀) ε₀ →
        IsOpen (collarMap T σ '' W)) ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, collarMap T σ (s, ρ) ∈ T.interior) ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, collarMap T σ (s, ρ) ∉ closure T.interior) ∧
      IsConnected (closure T.interior)ᶜ := by
  obtain ⟨ε₁, hε₁, hopen₁⟩ := exists_local_open_radius T 1 (Or.inl rfl)
  obtain ⟨ε₂, hε₂, hdisj₂⟩ := exists_disjoint_boundary_radius T 1 (Or.inl rfl)
  let ε₀ : ℝ := min ε₁ ε₂
  have hε₀ : 0 < ε₀ := lt_min hε₁ hε₂
  have hε₀_le1 : ε₀ ≤ ε₁ := min_le_left _ _
  have hε₀_le2 : ε₀ ≤ ε₂ := min_le_right _ _
  let U : Set ℂ := collarMap T 1 '' (Set.univ ×ˢ Set.Ioo (-ε₀) ε₀)
  let Up : Set ℂ := collarMap T 1 '' (Set.univ ×ˢ Set.Ioo 0 ε₀)
  let Um : Set ℂ := collarMap T 1 '' (Set.univ ×ˢ Set.Ioo (-ε₀) 0)
  have hU_open : IsOpen U := hopen₁ _ (isOpen_univ.prod isOpen_Ioo)
    (Set.prod_mono Set.Subset.rfl (Set.Ioo_subset_Ioo (by linarith) hε₀_le1))
  have hUp_conn : IsConnected Up :=
    (isConnected_univ.prod (isConnected_Ioo hε₀)).image _ (collarMap_smooth T 1).continuous.continuousOn
  have hUm_conn : IsConnected Um :=
    (isConnected_univ.prod (isConnected_Ioo (neg_lt_zero.mpr hε₀))).image _
      (collarMap_smooth T 1).continuous.continuousOn
  have hUp_disj : Disjoint Up (frontier T.interior) := by
    rw [← T.boundary_image, Set.disjoint_left]
    rintro z ⟨⟨s₁, ρ⟩, ⟨_, hρ⟩, rfl⟩ ⟨s₂, hs₂⟩
    exact hdisj₂ s₁ s₂ ρ ⟨by linarith [hρ.1], lt_of_lt_of_le hρ.2 hε₀_le2⟩ (ne_of_gt hρ.1) hs₂.symm
  have hUm_disj : Disjoint Um (frontier T.interior) := by
    rw [← T.boundary_image, Set.disjoint_left]
    rintro z ⟨⟨s₁, ρ⟩, ⟨_, hρ⟩, rfl⟩ ⟨s₂, hs₂⟩
    exact hdisj₂ s₁ s₂ ρ ⟨lt_of_le_of_lt (by linarith) hρ.1, by linarith [hρ.2]⟩ (ne_of_lt hρ.2) hs₂.symm
  have hUp_tri := connected_disjoint_frontier_trichotomy T hUp_conn hUp_disj
  have hUm_tri := connected_disjoint_frontier_trichotomy T hUm_conn hUm_disj
  have hU_eq : U = Up ∪ Set.range T.boundary ∪ Um := by
    ext z
    constructor
    · rintro ⟨⟨s, ρ⟩, ⟨_, hρ⟩, rfl⟩
      rcases lt_trichotomy ρ 0 with hlt | rfl | hgt
      · exact Or.inr ⟨(s, ρ), ⟨trivial, hρ.1, hlt⟩, rfl⟩
      · exact Or.inl (Or.inr ⟨s, by simp [collarMap]⟩)
      · exact Or.inl (Or.inl ⟨(s, ρ), ⟨trivial, hgt, hρ.2⟩, rfl⟩)
    · rintro ((⟨⟨s, ρ⟩, ⟨_, hρ⟩, rfl⟩ | ⟨s, rfl⟩) | ⟨⟨s, ρ⟩, ⟨_, hρ⟩, rfl⟩)
      · exact ⟨(s, ρ), ⟨trivial, by linarith [hρ.1], hρ.2⟩, rfl⟩
      · exact ⟨(s, 0), ⟨trivial, neg_lt_zero.mpr hε₀, hε₀⟩, by simp [collarMap]⟩
      · exact ⟨(s, ρ), ⟨trivial, hρ.1, by linarith [hρ.2]⟩, rfl⟩
  -- Neither both in (closure T.interior)ᶜ nor both in T.interior
  have hnot_both_out : ¬ (Up ⊆ (closure T.interior)ᶜ ∧ Um ⊆ (closure T.interior)ᶜ) := by
    rintro ⟨hp, hm⟩
    have h0_mem : T.boundary 0 ∈ frontier T.interior := T.boundary_image ▸ Set.mem_range_self 0
    have h0_U : T.boundary 0 ∈ U := ⟨(0, 0), ⟨trivial, neg_lt_zero.mpr hε₀, hε₀⟩, by simp [collarMap]⟩
    obtain ⟨w, hwU, hwInt⟩ := mem_closure_iff.mp h0_mem.1 U hU_open h0_U
    rw [hU_eq] at hwU
    rcases hwU with (hwUp | hwB) | hwUm
    · exact hp hwUp (subset_closure hwInt)
    · rw [T.boundary_image] at hwB
      exact hwB.2 (T.isOpen_interior.interior_eq.symm ▸ hwInt)
    · exact hm hwUm (subset_closure hwInt)
  have hnot_both_in : ¬ (Up ⊆ T.interior ∧ Um ⊆ T.interior) := by
    rintro ⟨hp, hm⟩
    have hU_sub_cl : U ⊆ closure T.interior := by
      rw [hU_eq]
      refine Set.union_subset (Set.union_subset (hp.trans subset_closure) ?_)
        (hm.trans subset_closure)
      rw [T.boundary_image]; exact frontier_subset_closure
    have hcl_eq : closure T.interior = T.interior ∪ U := by
      apply Set.Subset.antisymm
      · intro z hz
        by_cases hi : z ∈ T.interior
        · exact Or.inl hi
        · right
          have hfr : z ∈ frontier T.interior := ⟨hz, by rwa [T.isOpen_interior.interior_eq]⟩
          rw [← T.boundary_image] at hfr
          rw [hU_eq]; exact Or.inl (Or.inr hfr)
      · exact Set.union_subset subset_closure hU_sub_cl
    have hcl_open : IsOpen (closure T.interior) := by
      rw [hcl_eq]; exact T.isOpen_interior.union hU_open
    have hcl_clopen : IsClopen (closure T.interior) := ⟨isClosed_closure, hcl_open⟩
    rcases isClopen_iff.mp hcl_clopen with hemp | huniv
    · obtain ⟨x, hx⟩ := T.isConnected_interior.nonempty
      have : x ∈ (∅ : Set ℂ) := hemp ▸ subset_closure hx
      exact this
    · have hbd : Bornology.IsBounded (Set.univ : Set ℂ) := huniv ▸ T.isBounded_interior.closure
      obtain ⟨R, hR⟩ := hbd.subset_closedBall (0 : ℂ)
      have hmem : ((|R| + 1 : ℝ) : ℂ) ∈ Metric.closedBall (0 : ℂ) R := hR trivial
      simp only [Metric.mem_closedBall, dist_zero_right, Complex.norm_real, Real.norm_eq_abs] at hmem
      have : |(|R| + 1)| = |R| + 1 := abs_of_pos (by positivity)
      linarith [le_abs_self R]
  -- Pick σ ∈ {1, -1} so that U_in = collarMap T σ '' (univ × Ioo 0 ε₀) ⊆ T.interior
  -- and U_out = collarMap T σ '' (univ × Ioo (-ε₀) 0) ⊆ (closure T.interior)ᶜ
  have hexists_σ : ∃ σ : ℝ, (σ = 1 ∨ σ = -1) ∧
      (∀ W : Set (ℝ × ℝ), IsOpen W → W ⊆ Set.univ ×ˢ Set.Ioo (-ε₀) ε₀ →
        IsOpen (collarMap T σ '' W)) ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, collarMap T σ (s, ρ) ∈ T.interior) ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, collarMap T σ (s, ρ) ∉ closure T.interior) := by
    rcases hUp_tri with hp_in | hp_out
    · rcases hUm_tri with hm_in | hm_out
      · exact (hnot_both_in ⟨hp_in, hm_in⟩).elim
      · refine ⟨1, Or.inl rfl, fun W hW hWsub => hopen₁ W hW
          (hWsub.trans (Set.prod_mono Set.Subset.rfl (Set.Ioo_subset_Ioo (by linarith) hε₀_le1))),
          fun s ρ hρ => hp_in ⟨(s, ρ), ⟨trivial, hρ⟩, rfl⟩,
          fun s ρ hρ => hm_out ⟨(s, ρ), ⟨trivial, hρ⟩, rfl⟩⟩
    · rcases hUm_tri with hm_in | hm_out
      · have hflip : ∀ s ρ, collarMap T (-1) (s, ρ) = collarMap T 1 (s, -ρ) := by
          intro s ρ; simp only [collarMap, normalVec]; push_cast; ring
        refine ⟨-1, Or.inr rfl, ?_, ?_, ?_⟩
        · intro W hW hWsub
          let flip : ℝ × ℝ → ℝ × ℝ := fun p => (p.1, -p.2)
          have himg : collarMap T (-1) '' W = collarMap T 1 '' (flip '' W) := by
            ext z; constructor
            · rintro ⟨⟨s, ρ⟩, hp, rfl⟩; exact ⟨(s, -ρ), ⟨(s, ρ), hp, rfl⟩, (hflip s ρ).symm⟩
            · rintro ⟨_, ⟨⟨s, ρ⟩, hp, rfl⟩, rfl⟩; exact ⟨(s, ρ), hp, hflip s ρ⟩
          rw [himg]
          have hflip_open : IsOpen (flip '' W) := by
            have hpre : flip '' W = flip ⁻¹' W := by
              ext ⟨s, ρ⟩
              constructor
              · rintro ⟨⟨a, b⟩, hab, h2⟩
                simp only [flip, Prod.mk.injEq] at h2
                rcases h2 with ⟨rfl, rfl⟩
                simpa [flip] using hab
              · intro h
                exact ⟨(s, -ρ), h, by simp [flip]⟩
            rw [hpre]
            exact hW.preimage (continuous_fst.prodMk continuous_snd.neg)
          refine hopen₁ _ hflip_open ?_
          rintro _ ⟨⟨s, ρ⟩, hp, rfl⟩
          have hρ := (hWsub hp).2
          exact ⟨trivial, by linarith [hρ.2], by linarith [hρ.1]⟩
        · intro s ρ hρ
          rw [hflip]
          exact hm_in ⟨(s, -ρ), ⟨trivial, by linarith [hρ.2], by linarith [hρ.1]⟩, rfl⟩
        · intro s ρ hρ
          rw [hflip]
          exact hp_out ⟨(s, -ρ), ⟨trivial, by linarith [hρ.2], by linarith [hρ.1]⟩, rfl⟩
      · exact (hnot_both_out ⟨hp_out, hm_out⟩).elim
  obtain ⟨σ, hσ, hopenσ, hIn, hOut⟩ := hexists_σ
  -- Prove hExtConn : IsConnected (closure T.interior)ᶜ
  have hExtConn : IsConnected (closure T.interior)ᶜ := by
    let E : Set ℂ := (closure T.interior)ᶜ
    have hE_open : IsOpen E := isClosed_closure.isOpen_compl
    let Uout : Set ℂ := collarMap T σ '' (Set.univ ×ˢ Set.Ioo (-ε₀) 0)
    have hUout_sub : Uout ⊆ E := by
      rintro z ⟨⟨s, ρ⟩, ⟨_, hρ⟩, rfl⟩; exact hOut s ρ hρ
    have hUout_conn : IsConnected Uout :=
      (isConnected_univ.prod (isConnected_Ioo (neg_lt_zero.mpr hε₀))).image _
        (collarMap_smooth T σ).continuous.continuousOn
    obtain ⟨x₀, hx₀_Uout⟩ := hUout_conn.nonempty
    have hx₀_E : x₀ ∈ E := hUout_sub hx₀_Uout
    let Uσ : Set ℂ := collarMap T σ '' (Set.univ ×ˢ Set.Ioo (-ε₀) ε₀)
    have hUσ_open : IsOpen Uσ := hopenσ _ (isOpen_univ.prod isOpen_Ioo) Set.Subset.rfl
    have hE_eq_cc : E = connectedComponentIn E x₀ := by
      apply Set.Subset.antisymm _ (connectedComponentIn_subset E x₀)
      intro x hxE
      let C : Set ℂ := connectedComponentIn E x
      have hC_sub : C ⊆ E := connectedComponentIn_subset E x
      have hC_open : IsOpen C := hE_open.connectedComponentIn
      have hxC : x ∈ C := mem_connectedComponentIn hxE
      have hC_ne_univ : C ≠ Set.univ := by
        intro huniv
        obtain ⟨y, hy⟩ := T.isConnected_interior.nonempty
        have hyC : y ∈ C := huniv ▸ trivial
        exact hC_sub hyC (subset_closure hy)
      have hC_not_closed : ¬ IsClosed C := by
        intro hcl
        rcases isClopen_iff.mp ⟨hcl, hC_open⟩ with hemp | huniv
        · exact Set.notMem_empty x (hemp ▸ hxC)
        · exact hC_ne_univ huniv
      have hfr_ne : (frontier C).Nonempty := by
        by_contra hemp
        rw [Set.not_nonempty_iff_eq_empty] at hemp
        have hsub : closure C ⊆ C := by
          intro z hz
          by_contra hzC
          have : z ∈ frontier C := ⟨hz, by rwa [hC_open.interior_eq]⟩
          rw [hemp] at this; exact this
        exact hC_not_closed (closure_subset_iff_isClosed.mp hsub)
      obtain ⟨z, hz_cl, hz_not_int⟩ := hfr_ne
      have hz_not_C : z ∉ C := by rwa [hC_open.interior_eq] at hz_not_int
      have hz_not_E : z ∉ E := by
        intro hzE
        have hCz_open : IsOpen (connectedComponentIn E z) := hE_open.connectedComponentIn
        have hzCz : z ∈ connectedComponentIn E z := mem_connectedComponentIn hzE
        obtain ⟨w, hwCz, hwC⟩ := mem_closure_iff.mp hz_cl _ hCz_open hzCz
        have heq : connectedComponentIn E z = C := by
          have h1 : connectedComponentIn E z = connectedComponentIn E w :=
            connectedComponentIn_eq hwCz
          have h2 : C = connectedComponentIn E w := connectedComponentIn_eq hwC
          exact h1.trans h2.symm
        exact hz_not_C (heq ▸ hzCz)
      have hz_cl_int : z ∈ closure T.interior := not_not.mp hz_not_E
      have hz_not_intT : z ∉ T.interior := by
        intro hzInt
        obtain ⟨w, hwInt, hwC⟩ := mem_closure_iff.mp hz_cl _ T.isOpen_interior hzInt
        exact hC_sub hwC (subset_closure hwInt)
      have hz_bdry : z ∈ Set.range T.boundary := by
        rw [T.boundary_image]
        exact ⟨hz_cl_int, by rwa [T.isOpen_interior.interior_eq]⟩
      obtain ⟨s, rfl⟩ := hz_bdry
      have hz_Uσ : T.boundary s ∈ Uσ :=
        ⟨(s, 0), ⟨trivial, neg_lt_zero.mpr hε₀, hε₀⟩, by simp [collarMap]⟩
      obtain ⟨w, hwUσ, hwC⟩ := mem_closure_iff.mp hz_cl _ hUσ_open hz_Uσ
      obtain ⟨⟨sw, ρw⟩, ⟨_, hρw⟩, rfl⟩ := hwUσ
      have hw_Uout : collarMap T σ (sw, ρw) ∈ Uout := by
        rcases lt_trichotomy ρw 0 with hlt | rfl | hgt
        · exact ⟨(sw, ρw), ⟨trivial, hρw.1, hlt⟩, rfl⟩
        · exfalso
          have hmem : T.boundary sw ∈ closure T.interior :=
            frontier_subset_closure (T.boundary_image ▸ Set.mem_range_self sw)
          have : collarMap T σ (sw, 0) = T.boundary sw := by simp [collarMap]
          rw [this] at hwC
          exact hC_sub hwC hmem
        · exfalso
          exact hC_sub hwC (subset_closure (hIn sw ρw ⟨hgt, hρw.2⟩))
      have hUout_sub_C : Uout ⊆ C := by
        have h1 : Uout ⊆ connectedComponentIn E (collarMap T σ (sw, ρw)) :=
          hUout_conn.isPreconnected.subset_connectedComponentIn hw_Uout hUout_sub
        have h2 : C = connectedComponentIn E (collarMap T σ (sw, ρw)) :=
          connectedComponentIn_eq hwC
        exact h2 ▸ h1
      have hx₀C : x₀ ∈ C := hUout_sub_C hx₀_Uout
      have hcc_eq : C = connectedComponentIn E x₀ := connectedComponentIn_eq hx₀C
      exact hcc_eq ▸ hxC
    refine ⟨⟨x₀, hx₀_E⟩, ?_⟩
    change IsPreconnected E
    rw [hE_eq_cc]
    exact isPreconnected_connectedComponentIn
  exact ⟨σ, ε₀, hσ, hε₀, hopenσ, hIn, hOut, hExtConn⟩

/-! ### Part A1b: Free flow properties and local backward impact on an inner collar -/

private lemma rotate_eq_exp_mul (θ : ℝ) (v : ℂ) :
    rotate θ v = Complex.exp (Complex.I * (θ : ℂ)) * v := by
  simp only [rotate]
  congr 1
  rw [mul_comm, Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
  apply Complex.ext
  · simp only [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im]; ring
  · simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im]; ring

private lemma freeFlow_zero (β : ℝ) (p : PhasePoint) : freeFlow β p 0 = p := by
  apply Prod.ext
  · simp [freeFlow, rotate_eq_exp_mul, quarterTurn]
  · simp [freeFlow, rotate_eq_exp_mul]

private lemma norm_exp_I_mul (θ : ℝ) : ‖Complex.exp (Complex.I * (θ : ℂ))‖ = 1 := by
  rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I θ

private lemma norm_rotate (θ : ℝ) (v : ℂ) : ‖rotate θ v‖ = ‖v‖ := by
  rw [rotate_eq_exp_mul, norm_mul, norm_exp_I_mul, one_mul]

private lemma rotate_add (θ₁ θ₂ : ℝ) (v : ℂ) :
    rotate θ₁ (rotate θ₂ v) = rotate (θ₁ + θ₂) v := by
  rw [rotate_eq_exp_mul, rotate_eq_exp_mul, rotate_eq_exp_mul, ← mul_assoc, ← Complex.exp_add]
  congr 2; push_cast; ring

private lemma freeFlow_add (β : ℝ) (p : PhasePoint) (t₁ t₂ : ℝ) :
    freeFlow β (freeFlow β p t₁) t₂ = freeFlow β p (t₁ + t₂) := by
  apply Prod.ext
  · dsimp only [freeFlow, quarterTurn]
    have hrot : rotate (β * t₂) (rotate (β * t₁) p.2) = rotate (β * (t₁ + t₂)) p.2 := by
      rw [rotate_add]; congr 1; ring
    rw [hrot]
    simp only [Complex.real_smul]
    ring
  · dsimp only [freeFlow]
    rw [rotate_add]; congr 1; ring

private lemma hasDerivAt_freeFlow_fst (β : ℝ) (hβ : 0 < β) (x v : ℂ) (t : ℝ) :
    HasDerivAt (fun u => (freeFlow β (x, v) u).1) (rotate (β * t) v) t := by
  have heq : (fun u => (freeFlow β (x, v) u).1) =
      fun u => x + (β⁻¹ : ℂ) * (Complex.I * v - Complex.I * (Complex.exp (Complex.I * ((β * u : ℝ) : ℂ)) * v)) := by
    ext u
    simp only [freeFlow, quarterTurn, Complex.real_smul, rotate_eq_exp_mul, Complex.ofReal_inv]
  rw [heq]
  have hlin : HasDerivAt (fun u : ℝ => Complex.I * ((β * u : ℝ) : ℂ)) (Complex.I * (β : ℂ)) t := by
    have h1 : HasDerivAt (fun u : ℝ => ((β * u : ℝ) : ℂ)) ((β : ℂ)) t := by
      have : (fun u : ℝ => ((β * u : ℝ) : ℂ)) = fun u : ℝ => (β : ℂ) * (u : ℂ) := by
        ext u; push_cast; rfl
      rw [this]
      simpa using (Complex.ofRealCLM.hasDerivAt (x := t)).const_mul (β : ℂ)
    simpa using h1.const_mul Complex.I
  have hexp : HasDerivAt (fun u : ℝ => Complex.exp (Complex.I * ((β * u : ℝ) : ℂ)))
      (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * (Complex.I * (β : ℂ))) t :=
    hlin.cexp
  have hsub : HasDerivAt (fun u : ℝ =>
      x + (β⁻¹ : ℂ) * (Complex.I * v - Complex.I * (Complex.exp (Complex.I * ((β * u : ℝ) : ℂ)) * v)))
      (0 + (β⁻¹ : ℂ) * (0 - Complex.I * ((Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * (Complex.I * (β : ℂ))) * v))) t :=
    (hasDerivAt_const t x).add (((hasDerivAt_const t (Complex.I * v)).sub
      ((hexp.mul_const v).const_mul Complex.I)).const_mul (β⁻¹ : ℂ))
  convert hsub using 1
  rw [rotate_eq_exp_mul]
  have hβC : (β : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt hβ)
  have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
  calc Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * v
      = (β⁻¹ : ℂ) * (β : ℂ) * (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * v) := by
        rw [inv_mul_cancel₀ hβC, one_mul]
    _ = 0 + (β⁻¹ : ℂ) * (0 - Complex.I * (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * (Complex.I * (β : ℂ)) * v)) := by
        linear_combination (β⁻¹ : ℂ) * (β : ℂ) * Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * v * hI2

private lemma norm_exp_I_sub_one_le (θ : ℝ) :
    ‖Complex.exp (Complex.I * (θ : ℂ)) - 1‖ ≤ |θ| := by
  let g : ℝ → ℂ := fun u => Complex.exp (Complex.I * (u : ℂ))
  have hderiv : ∀ u : ℝ, HasDerivAt g (Complex.exp (Complex.I * (u : ℂ)) * Complex.I) u := by
    intro u
    have h1 : HasDerivAt (fun t : ℝ => Complex.I * (t : ℂ)) Complex.I u := by
      simpa using (Complex.ofRealCLM.hasDerivAt (x := u)).const_mul Complex.I
    exact h1.cexp
  have hbd : ∀ u ∈ Set.Icc (min 0 θ) (max 0 θ), ‖Complex.exp (Complex.I * (u : ℂ)) * Complex.I‖ ≤ 1 := by
    intro u _
    rw [norm_mul, norm_exp_I_mul, Complex.norm_I, mul_one]
  have h1 := Convex.norm_image_sub_le_of_norm_hasDerivWithin_le
    (f := g) (f' := fun u => Complex.exp (Complex.I * (u : ℂ)) * Complex.I)
    (fun u _ => (hderiv u).hasDerivWithinAt) hbd (convex_Icc _ _)
    (Set.left_mem_Icc.mpr (min_le_max)) (Set.right_mem_Icc.mpr (min_le_max))
  have h2 : g θ - g 0 = Complex.exp (Complex.I * (θ : ℂ)) - 1 := by simp [g]
  rcases le_total 0 θ with hle | hle
  · simp only [min_eq_left hle, max_eq_right hle, sub_zero] at h1
    simpa [h2, abs_of_nonneg hle] using h1
  · simp only [min_eq_right hle, max_eq_left hle] at h1
    rw [← norm_neg] at h1
    have : -(g 0 - g θ) = Complex.exp (Complex.I * (θ : ℂ)) - 1 := by simp [g]
    rw [this, zero_sub, norm_neg, Real.norm_eq_abs] at h1
    simpa [one_mul] using h1

private lemma norm_freeFlow_fst_sub_le (β : ℝ) (hβ : 0 < β) (x v : ℂ) (hv : ‖v‖ = 1) (t : ℝ) :
    ‖(freeFlow β (x, v) t).1 - x‖ ≤ |t| := by
  simp only [freeFlow, quarterTurn, add_sub_cancel_left, Complex.real_smul, rotate_eq_exp_mul]
  have hfac : ((β⁻¹ : ℝ) : ℂ) * (Complex.I * v - Complex.I * (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * v)) =
      -((β⁻¹ : ℝ) : ℂ) * Complex.I * v * (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) - 1) := by ring
  rw [hfac, norm_mul, norm_mul, norm_mul, norm_neg, Complex.norm_real, Real.norm_eq_abs,
    Complex.norm_I, hv, mul_one, mul_one, abs_of_pos (inv_pos.mpr hβ)]
  calc β⁻¹ * ‖Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) - 1‖
      ≤ β⁻¹ * |β * t| := mul_le_mul_of_nonneg_left (norm_exp_I_sub_one_le (β * t)) (inv_nonneg.mpr (le_of_lt hβ))
    _ = |t| := by rw [abs_mul, abs_of_pos hβ, ← mul_assoc, inv_mul_cancel₀ (ne_of_gt hβ), one_mul]

private lemma norm_rotate_sub_self_le (β : ℝ) (hβ : 0 < β) (v : ℂ) (hv : ‖v‖ = 1) (t : ℝ) :
    ‖rotate (β * t) v - v‖ ≤ β * |t| := by
  rw [rotate_eq_exp_mul]
  have hfac : Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) * v - v =
      (Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) - 1) * v := by ring
  rw [hfac, norm_mul, hv, mul_one]
  calc ‖Complex.exp (Complex.I * ((β * t : ℝ) : ℂ)) - 1‖
      ≤ |β * t| := norm_exp_I_sub_one_le (β * t)
    _ = β * |t| := by rw [abs_mul, abs_of_pos hβ]

private lemma local_backward_impact_patch
    (T : Table) (β : ℝ) (hβ : 0 < β)
    (σ ε₀ : ℝ) (hσ : σ = 1 ∨ σ = -1) (hε₀ : 0 < ε₀)
    (hIn : ∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, collarMap T σ (s, ρ) ∈ T.interior)
    (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ)
    (hInvariant : IsFirstIntegral T β (polynomialValue N a))
    (s₀ : ℝ) :
    ∃ δ > 0, ∃ η > 0, η ≤ ε₀ ∧
      ∀ s ∈ Set.Ioo (s₀ - δ) (s₀ + δ), ∀ ρ ∈ Set.Ioo 0 η,
        collarMap T σ (s, ρ) ∈ sweptRegion T β ∧
        ∃ θ₁ θ₂ : ℝ, θ₁ < θ₂ ∧
          ∀ θ ∈ Set.Ioo θ₁ θ₂, ∃ τ > 0, ∀ t ∈ Set.Ioo (-τ) τ,
            polynomialValue N a (freeFlow β (collarMap T σ (s, ρ), Complex.exp (Complex.I * (θ : ℂ))) t) =
            polynomialValue N a (collarMap T σ (s, ρ), Complex.exp (Complex.I * (θ : ℂ))) := by
  have hsmooth : ContDiffAt ℝ ∞ (collarMap T σ) (s₀, (0 : ℝ)) := (collarMap_smooth T σ).contDiffAt
  have hfderiv : HasFDerivAt (collarMap T σ) (dCollarEquiv T σ hσ s₀ : (ℝ × ℝ) →L[ℝ] ℂ) (s₀, (0 : ℝ)) :=
    hasFDerivAt_collarMap_zero T σ hσ s₀
  have hstrict : HasStrictFDerivAt (collarMap T σ) (dCollarEquiv T σ hσ s₀ : (ℝ × ℝ) →L[ℝ] ℂ) (s₀, (0 : ℝ)) :=
    hsmooth.hasStrictFDerivAt' hfderiv (by simp)
  let g : ℂ → ℝ × ℝ := hsmooth.localInverse hfderiv (by simp)
  have hg_def : g = hstrict.localInverse (collarMap T σ) (dCollarEquiv T σ hσ s₀) (s₀, (0 : ℝ)) := rfl
  have hg_smooth : ContDiffAt ℝ ∞ g (T.boundary s₀) := by
    have h0 : collarMap T σ (s₀, 0) = T.boundary s₀ := by simp [collarMap]
    simpa [h0] using hsmooth.to_localInverse hfderiv (by simp)
  have hg_left : ∀ᶠ p in nhds (s₀, (0 : ℝ)), g (collarMap T σ p) = p :=
    hstrict.eventually_left_inverse
  have hg_right : ∀ᶠ y in nhds (T.boundary s₀), collarMap T σ (g y) = y := by
    have h0 : collarMap T σ (s₀, 0) = T.boundary s₀ := by simp [collarMap]
    have hr := hstrict.eventually_right_inverse
    rw [h0] at hr
    exact hr
  have hg_val : g (T.boundary s₀) = (s₀, 0) := by
    have h0 : collarMap T σ (s₀, 0) = T.boundary s₀ := by simp [collarMap]
    have hv := hstrict.localInverse_apply_image
    rw [h0] at hv
    exact hv
  have hg_fderiv0 : HasFDerivAt g ((dCollarEquiv T σ hσ s₀).symm : ℂ →L[ℝ] ℝ × ℝ) (T.boundary s₀) := by
    have h0 : collarMap T σ (s₀, 0) = T.boundary s₀ := by simp [collarMap]
    have hd := hstrict.to_localInverse.hasFDerivAt
    rw [h0] at hd
    exact hd
  -- ρ_loc = Prod.snd ∘ g is C^∞ near T.boundary s₀, with fderiv at T.boundary s₀ applied to n₀ equal to 1
  let ρ_loc : ℂ → ℝ := fun y => (g y).2
  have hρ_smooth : ContDiffAt ℝ ∞ ρ_loc (T.boundary s₀) := contDiffAt_snd.comp _ hg_smooth
  have hρ_contDiffOn : ∃ r₁ > 0, ContDiffOn ℝ 2 g (Metric.ball (T.boundary s₀) r₁) ∧
      (∀ y ∈ Metric.ball (T.boundary s₀) r₁, collarMap T σ (g y) = y) ∧
      (∀ y ∈ Metric.ball (T.boundary s₀) r₁, |(g y).2| < ε₀) := by
    obtain ⟨U₁, hU₁_nhds, hU₁_cd⟩ := hg_smooth.contDiffOn (m := 2) (by simp) (by simp)
    have hU₂ : {y | collarMap T σ (g y) = y} ∈ nhds (T.boundary s₀) := hg_right
    have hU₃ : {y | |(g y).2| < ε₀} ∈ nhds (T.boundary s₀) := by
      have hcont : ContinuousAt ρ_loc (T.boundary s₀) := hρ_smooth.continuousAt
      have hval : |ρ_loc (T.boundary s₀)| < ε₀ := by simp [ρ_loc, hg_val, hε₀]
      exact (continuous_abs.continuousAt.comp hcont).eventually (gt_mem_nhds hval)
    obtain ⟨r₁, hr₁, hB⟩ := Metric.mem_nhds_iff.mp (Filter.inter_mem hU₁_nhds (Filter.inter_mem hU₂ hU₃))
    exact ⟨r₁, hr₁, hU₁_cd.mono (fun y hy => (hB hy).1),
      fun y hy => (hB hy).2.1, fun y hy => (hB hy).2.2⟩
  obtain ⟨r₁, hr₁, hg_cdOn, hg_right_ball, hg_rho_lt⟩ := hρ_contDiffOn
  -- Continuity of (y, w) ↦ fderiv ℝ ρ_loc y w at (T.boundary s₀, n₀)
  let n₀ : ℂ := normalVec T σ s₀
  have hderiv_at0 : fderiv ℝ ρ_loc (T.boundary s₀) n₀ = 1 := by
    have hfd : HasFDerivAt ρ_loc
        ((ContinuousLinearMap.snd ℝ ℝ ℝ).comp ((dCollarEquiv T σ hσ s₀).symm : ℂ →L[ℝ] ℝ × ℝ))
        (T.boundary s₀) :=
      hasFDerivAt_snd.comp (T.boundary s₀) hg_fderiv0
    rw [hfd.fderiv]
    change ((dCollarEquiv T σ hσ s₀).symm n₀).2 = 1
    rw [dCollarEquiv_symm_snd]
    exact dot_normalVec_self T σ hσ s₀
  have hfderiv_cont : ContinuousAt (fun p : ℂ × ℂ => fderiv ℝ ρ_loc p.1 p.2) (T.boundary s₀, n₀) := by
    have hρ_cdOn : ContDiffOn ℝ 2 ρ_loc (Metric.ball (T.boundary s₀) r₁) :=
      contDiff_snd.contDiffOn.comp hg_cdOn (Set.mapsTo_univ _ _)
    have hfd_contOn : ContinuousOn (fderiv ℝ ρ_loc) (Metric.ball (T.boundary s₀) r₁) := by
      have h1 := hρ_cdOn.continuousOn_fderivWithin Metric.isOpen_ball.uniqueDiffOn (by simp)
      refine h1.congr fun y hy => ?_
      exact (fderivWithin_of_isOpen Metric.isOpen_ball hy).symm
    have hfd_contAt : ContinuousAt (fderiv ℝ ρ_loc) (T.boundary s₀) :=
      hfd_contOn.continuousAt (Metric.isOpen_ball.mem_nhds (Metric.mem_ball_self hr₁))
    exact isBoundedBilinearMap_apply.continuous.continuousAt.comp
      (hfd_contAt.prodMap continuousAt_id)
  have hderiv_gt : {p : ℂ × ℂ | (1 / 2 : ℝ) < fderiv ℝ ρ_loc p.1 p.2} ∈ nhds (T.boundary s₀, n₀) :=
    hfderiv_cont.eventually (lt_mem_nhds (by linarith [hderiv_at0]))
  rw [nhds_prod_eq, Filter.mem_prod_iff] at hderiv_gt
  obtain ⟨V₁, hV₁, V₂, hV₂, hV_sub⟩ := hderiv_gt
  obtain ⟨r₂, hr₂, hBr₂⟩ := Metric.mem_nhds_iff.mp hV₁
  obtain ⟨α₀, hα₀, hBα₀⟩ := Metric.mem_nhds_iff.mp hV₂
  let r₀ : ℝ := min r₁ r₂
  have hr₀ : 0 < r₀ := lt_min hr₁ hr₂
  -- Choose δ > 0 and η > 0 so (s₀ - δ, s₀ + δ) × (-η, η) satisfies left inverse and small ball
  have hnear : {p : ℝ × ℝ |
      g (collarMap T σ p) = p ∧ dist (collarMap T σ p) (T.boundary s₀) < r₀ / 4} ∈ nhds (s₀, (0 : ℝ)) := by
    have hcont : ContinuousAt (collarMap T σ) (s₀, 0) := (collarMap_smooth T σ).continuous.continuousAt
    have h0 : collarMap T σ (s₀, 0) = T.boundary s₀ := by simp [collarMap]
    have hball : ∀ᶠ p in nhds (s₀, (0 : ℝ)), dist (collarMap T σ p) (T.boundary s₀) < r₀ / 4 := by
      have hmem : Metric.ball (T.boundary s₀) (r₀ / 4) ∈ nhds (collarMap T σ (s₀, 0)) := by
        rw [h0]; exact Metric.ball_mem_nhds _ (by positivity)
      exact hcont.eventually hmem
    exact hg_left.and hball
  rw [nhds_prod_eq, Filter.mem_prod_iff] at hnear
  obtain ⟨W₁, hW₁, W₂, hW₂, hW_sub⟩ := hnear
  obtain ⟨δ, hδ, hBδ⟩ := Metric.mem_nhds_iff.mp hW₁
  obtain ⟨η₁, hη₁, hBη₁⟩ := Metric.mem_nhds_iff.mp hW₂
  let η : ℝ := min ε₀ (min η₁ (min (r₀ / 16) (α₀ / (8 * β))))
  have hη : 0 < η := lt_min hε₀ (lt_min hη₁ (lt_min (by positivity) (by positivity)))
  refine ⟨δ, hδ, η, hη, min_le_left _ _, fun s hs ρ hρ => ?_⟩
  let x : ℂ := collarMap T σ (s, ρ)
  have hsp_near : g x = (s, ρ) ∧ dist x (T.boundary s₀) < r₀ / 4 := by
    have h1 : s ∈ Metric.ball s₀ δ := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]; exact ⟨by linarith [hs.1], by linarith [hs.2]⟩
    have h2 : ρ ∈ Metric.ball (0 : ℝ) η₁ := by
      have hle : η ≤ η₁ := le_trans (min_le_right _ _) (min_le_left _ _)
      rw [Metric.mem_ball, Real.dist_eq, sub_zero, abs_lt]
      exact ⟨by linarith [hρ.1], by linarith [hρ.2]⟩
    exact hW_sub ⟨hBδ h1, hBη₁ h2⟩
  have hρ_r0 : 3 * ρ < r₀ / 4 := by
    have hle : η ≤ r₀ / 16 := le_trans (min_le_right _ _) (le_trans (min_le_right _ _) (min_le_left _ _))
    linarith [hρ.2]
  have hρ_α0 : 3 * β * ρ < α₀ / 2 := by
    have hle : η ≤ α₀ / (8 * β) := le_trans (min_le_right _ _) (le_trans (min_le_right _ _) (min_le_right _ _))
    have hβρ : β * ρ < β * (α₀ / (8 * β)) := mul_lt_mul_of_pos_left (lt_of_lt_of_le hρ.2 hle) hβ
    have hsimp : β * (α₀ / (8 * β)) = α₀ / 8 := by field_simp [ne_of_gt hβ]
    linarith
  -- Construct an open interval of angles θ around arg n₀
  let θ₀ : ℝ := Complex.arg n₀
  have hexp_θ₀ : Complex.exp (Complex.I * (θ₀ : ℂ)) = n₀ := by
    have hn_norm : ‖n₀‖ = 1 := norm_normalVec T σ hσ s₀
    have hn_ne : n₀ ≠ 0 := normalVec_ne_zero T σ hσ s₀
    have := Complex.norm_mul_exp_arg_mul_I n₀
    rw [hn_norm, Complex.ofReal_one, one_mul, mul_comm] at this
    exact this
  let μ : ℝ := α₀ / 4
  have hμ : 0 < μ := by positivity
  -- Helper: for any θ ∈ (θ₀ - μ, θ₀ + μ), backward impact produces ArcFromImpact for small t
  have hkey : ∀ θ ∈ Set.Ioo (θ₀ - μ) (θ₀ + μ),
      ∃ s' v' u τ, 0 < τ ∧ τ < u ∧
        (∀ t ∈ Set.Ioo (-τ) τ,
          ArcFromImpact T β s' v' (u + t) ∧
          freeFlow β (T.boundary s', v') (u + t) =
            freeFlow β (x, Complex.exp (Complex.I * (θ : ℂ))) t) := by
    intro θ hθ
    let v : ℂ := Complex.exp (Complex.I * (θ : ℂ))
    have hv_norm : ‖v‖ = 1 := norm_exp_I_mul θ
    have hv_near : dist v n₀ < α₀ / 2 := by
      rw [dist_eq_norm, ← hexp_θ₀]
      have hfac : Complex.exp (Complex.I * (θ : ℂ)) - Complex.exp (Complex.I * (θ₀ : ℂ)) =
          Complex.exp (Complex.I * (θ₀ : ℂ)) * (Complex.exp (Complex.I * ((θ - θ₀ : ℝ) : ℂ)) - 1) := by
        rw [mul_sub, mul_one, ← Complex.exp_add]; congr 2; push_cast; ring
      rw [hfac, norm_mul, norm_exp_I_mul, one_mul]
      calc ‖Complex.exp (Complex.I * ((θ - θ₀ : ℝ) : ℂ)) - 1‖
          ≤ |θ - θ₀| := norm_exp_I_sub_one_le (θ - θ₀)
        _ < μ := abs_lt.mpr ⟨by linarith [hθ.1], by linarith [hθ.2]⟩
        _ < α₀ / 2 := by simp only [μ]; linarith
    let γ : ℝ → ℂ := fun t => (freeFlow β (x, v) t).1
    let vel : ℝ → ℂ := fun t => (freeFlow β (x, v) t).2
    let h : ℝ → ℝ := fun t => ρ_loc (γ t)
    have hγ_in_ball : ∀ t ∈ Set.Icc (-3 * ρ) ρ, γ t ∈ Metric.ball (T.boundary s₀) r₀ := by
      intro t ht
      rw [Metric.mem_ball]
      have h1 : dist (γ t) x ≤ |t| := by
        rw [dist_eq_norm]; exact norm_freeFlow_fst_sub_le β hβ x v hv_norm t
      have h2 : |t| ≤ 3 * ρ := abs_le.mpr ⟨by linarith [ht.1], by linarith [ht.2, hρ.1]⟩
      calc dist (γ t) (T.boundary s₀)
          ≤ dist (γ t) x + dist x (T.boundary s₀) := dist_triangle _ _ _
        _ < 3 * ρ + r₀ / 4 := by linarith [hsp_near.2]
        _ < r₀ := by linarith
    have hvel_near : ∀ t ∈ Set.Icc (-3 * ρ) ρ, vel t ∈ Metric.ball n₀ α₀ := by
      intro t ht
      rw [Metric.mem_ball]
      have h1 : dist (vel t) v ≤ β * |t| := by
        rw [dist_eq_norm]; exact norm_rotate_sub_self_le β hβ v hv_norm t
      have h2 : |t| ≤ 3 * ρ := abs_le.mpr ⟨by linarith [ht.1], by linarith [ht.2, hρ.1]⟩
      calc dist (vel t) n₀
          ≤ dist (vel t) v + dist v n₀ := dist_triangle _ _ _
        _ ≤ β * (3 * ρ) + dist v n₀ := by nlinarith
        _ < α₀ / 2 + α₀ / 2 := by linarith
        _ = α₀ := by ring
    have hh_deriv : ∀ t ∈ Set.Icc (-3 * ρ) ρ, HasDerivAt h (fderiv ℝ ρ_loc (γ t) (vel t)) t := by
      intro t ht
      have hball1 : γ t ∈ Metric.ball (T.boundary s₀) r₁ :=
        Metric.ball_subset_ball (min_le_left _ _) (hγ_in_ball t ht)
      have hρ_diff : DifferentiableAt ℝ ρ_loc (γ t) := by
        have hcd : ContDiffOn ℝ 2 ρ_loc (Metric.ball (T.boundary s₀) r₁) :=
          contDiff_snd.contDiffOn.comp hg_cdOn (Set.mapsTo_univ _ _)
        exact (hcd.contDiffAt (Metric.isOpen_ball.mem_nhds hball1)).differentiableAt (by simp)
      exact hρ_diff.hasFDerivAt.comp_hasDerivAt t (hasDerivAt_freeFlow_fst β hβ x v t)
    have hh_deriv_gt : ∀ t ∈ Set.Icc (-3 * ρ) ρ, (1 / 2 : ℝ) < fderiv ℝ ρ_loc (γ t) (vel t) := by
      intro t ht
      exact hV_sub ⟨hBr₂ (Metric.ball_subset_ball (min_le_right _ _) (hγ_in_ball t ht)),
        hBα₀ (hvel_near t ht)⟩
    have hh_mono : StrictMonoOn h (Set.Icc (-3 * ρ) ρ) :=
      strictMonoOn_of_deriv_pos (convex_Icc _ _)
        (fun t ht => (hh_deriv t ht).continuousAt.continuousWithinAt)
        (fun t ht => by
          have ht' : t ∈ Set.Icc (-3 * ρ) ρ := interior_subset ht
          rw [(hh_deriv t ht').deriv]; linarith [hh_deriv_gt t ht'])
    have hh_zero : h 0 = ρ := by
      have hγ0 : γ 0 = x := by simp [γ, freeFlow_zero]
      simp [h, hγ0, ρ_loc, hsp_near.1]
    -- MVT on [-3ρ, 0] gives h(-3ρ) < 0
    have hh_neg : h (-3 * ρ) < 0 := by
      have hcont : ContinuousOn h (Set.Icc (-3 * ρ) 0) :=
        fun t ht => (hh_deriv t ⟨ht.1, by linarith [ht.2, hρ.1]⟩).continuousAt.continuousWithinAt
      have hdiff : DifferentiableOn ℝ h (Set.Ioo (-3 * ρ) 0) :=
        fun t ht => (hh_deriv t ⟨le_of_lt ht.1, by linarith [ht.2, hρ.1]⟩).differentiableAt.differentiableWithinAt
      obtain ⟨c, hc, hce⟩ := exists_deriv_eq_slope h (by linarith [hρ.1] : -3 * ρ < 0) hcont hdiff
      have hcI : c ∈ Set.Icc (-3 * ρ) ρ := ⟨le_of_lt hc.1, by linarith [hc.2, hρ.1]⟩
      have hdc : (1 / 2 : ℝ) < deriv h c := by
        rw [(hh_deriv c hcI).deriv]; exact hh_deriv_gt c hcI
      have hden : (0 : ℝ) - -3 * ρ = 3 * ρ := by ring
      rw [hce, hh_zero, hden] at hdc
      have h3ρ : 0 < 3 * ρ := by linarith [hρ.1]
      have hmul : (1 / 2 : ℝ) * (3 * ρ) < ρ - h (-3 * ρ) := (lt_div_iff₀ h3ρ).mp hdc
      linarith
    -- IVT on [-3ρ, 0] gives t* ∈ (-3ρ, 0) with h(t*) = 0
    have h0_mem : (0 : ℝ) ∈ Set.Icc (h (-3 * ρ)) (h 0) := ⟨le_of_lt hh_neg, le_of_lt (hh_zero ▸ hρ.1)⟩
    have hcont_iv : ContinuousOn h (Set.Icc (-3 * ρ) 0) :=
      fun t ht => (hh_deriv t ⟨ht.1, by linarith [ht.2, hρ.1]⟩).continuousAt.continuousWithinAt
    obtain ⟨tstar, htstar_Icc, htstar_zero⟩ :=
      intermediate_value_Icc (by linarith [hρ.1] : -3 * ρ ≤ 0) hcont_iv h0_mem
    have htstar_gt : -3 * ρ < tstar := by
      rcases eq_or_lt_of_le htstar_Icc.1 with rfl | hlt
      · linarith
      · exact hlt
    have htstar_lt : tstar < 0 := by
      rcases eq_or_lt_of_le htstar_Icc.2 with rfl | hlt
      · linarith [hρ.1]
      · exact hlt
    let s' : ℝ := (g (γ tstar)).1
    let v' : ℂ := vel tstar
    have hγ_tstar_ball1 : γ tstar ∈ Metric.ball (T.boundary s₀) r₁ :=
      Metric.ball_subset_ball (min_le_left _ _) (hγ_in_ball tstar ⟨htstar_Icc.1, by linarith [htstar_Icc.2, hρ.1]⟩)
    have hγ_tstar_eq : γ tstar = T.boundary s' := by
      have hrig := hg_right_ball (γ tstar) hγ_tstar_ball1
      have hsnd : (g (γ tstar)).2 = 0 := htstar_zero
      rw [← hrig]
      simp only [collarMap, s', hsnd, Complex.ofReal_zero, zero_mul, add_zero]
    -- Show RegularImpact T s' v' via chain rule on collarMap ∘ g = id near γ tstar
    have hreg : RegularImpact T s' v' := by
      refine ⟨?_, ?_⟩
      · simp [v', vel, freeFlow, norm_rotate, hv_norm]
      · have hg_diff_t : DifferentiableAt ℝ g (γ tstar) :=
          (hg_cdOn.contDiffAt (Metric.isOpen_ball.mem_nhds hγ_tstar_ball1)).differentiableAt (by simp)
        have hcomp_id : (collarMap T σ ∘ g) =ᶠ[nhds (γ tstar)] id := by
          filter_upwards [Metric.isOpen_ball.mem_nhds hγ_tstar_ball1] with y hy
          exact hg_right_ball y hy
        have hfd_col : HasFDerivAt (collarMap T σ)
            (dCollarEquiv T σ hσ s' : (ℝ × ℝ) →L[ℝ] ℂ) (g (γ tstar)) := by
          have hpair : g (γ tstar) = (s', 0) := Prod.ext rfl htstar_zero
          rw [hpair]
          exact hasFDerivAt_collarMap_zero T σ hσ s'
        have hfd_comp : HasFDerivAt (collarMap T σ ∘ g)
            ((dCollarEquiv T σ hσ s' : (ℝ × ℝ) →L[ℝ] ℂ).comp (fderiv ℝ g (γ tstar))) (γ tstar) :=
          hfd_col.comp (γ tstar) hg_diff_t.hasFDerivAt
        have hfd_eq : ((dCollarEquiv T σ hσ s' : (ℝ × ℝ) →L[ℝ] ℂ).comp (fderiv ℝ g (γ tstar))) =
            ContinuousLinearMap.id ℝ ℂ :=
          (hfd_comp.congr_of_eventuallyEq hcomp_id.symm).unique (hasFDerivAt_id (γ tstar))
        have hv'_eq : dCollarEquiv T σ hσ s' (fderiv ℝ g (γ tstar) v') = v' := by
          have := congrArg (fun L => L v') hfd_eq
          simpa using this
        have hdot_n : dot v' (normalVec T σ s') = (fderiv ℝ g (γ tstar) v').2 := by
          conv_lhs => rw [← hv'_eq]
          rw [dCollarEquiv_apply, dot_add_left, dot_smul_left, dot_smul_left,
            dot_tangent_normalVec, dot_normalVec_self T σ hσ s']
          ring
        have hρ_fd : (fderiv ℝ g (γ tstar) v').2 = fderiv ℝ ρ_loc (γ tstar) v' := by
          have hfd2 : HasFDerivAt ρ_loc
              ((ContinuousLinearMap.snd ℝ ℝ ℝ).comp (fderiv ℝ g (γ tstar))) (γ tstar) :=
            hasFDerivAt_snd.comp (γ tstar) hg_diff_t.hasFDerivAt
          rw [hfd2.fderiv]
          rfl
        have hdot_pos : (1 / 2 : ℝ) < dot v' (normalVec T σ s') := by
          rw [hdot_n, hρ_fd]
          exact hh_deriv_gt tstar ⟨htstar_Icc.1, by linarith [htstar_Icc.2, hρ.1]⟩
        intro hzero
        have hn_smul : normalVec T σ s' = (σ / ‖tangent T s'‖) • quarterTurn (tangent T s') := by
          simp only [normalVec, unitTangent, quarterTurn, Complex.real_smul]
          push_cast; ring
        rw [hn_smul, dot_smul_right, hzero, mul_zero] at hdot_pos
        linarith
    -- Every w ∈ (0, -tstar + ρ] lands in T.interior!
    let u : ℝ := -tstar
    have hu_pos : 0 < u := by linarith
    let τ : ℝ := min ρ (u / 2)
    have hτ_pos : 0 < τ := lt_min hρ.1 (by linarith)
    have hτ_lt_u : τ < u := lt_of_le_of_lt (min_le_right _ _) (by linarith)
    have hflow_shift : ∀ w : ℝ, freeFlow β (T.boundary s', v') w = freeFlow β (x, v) (tstar + w) := by
      intro w
      have hp_eq : (T.boundary s', v') = freeFlow β (x, v) tstar := Prod.ext hγ_tstar_eq.symm rfl
      rw [hp_eq, freeFlow_add]
    have hint_all : ∀ w ∈ Set.Ioc 0 (u + τ), (freeFlow β (T.boundary s', v') w).1 ∈ T.interior := by
      intro w hw
      rw [hflow_shift]
      change γ (tstar + w) ∈ T.interior
      have htw_Icc : tstar + w ∈ Set.Icc (-3 * ρ) ρ := by
        have hτρ : τ ≤ ρ := min_le_left _ _
        exact ⟨by linarith [htstar_Icc.1, hw.1], by linarith [hw.2, hτρ]⟩
      have htw_ball1 : γ (tstar + w) ∈ Metric.ball (T.boundary s₀) r₁ :=
        Metric.ball_subset_ball (min_le_left _ _) (hγ_in_ball _ htw_Icc)
      have hpos : 0 < h (tstar + w) := by
        rw [← htstar_zero]
        exact hh_mono ⟨htstar_Icc.1, by linarith [htstar_Icc.2, hρ.1]⟩ htw_Icc (by linarith [hw.1])
      have hlt : h (tstar + w) < ε₀ := lt_of_le_of_lt (le_abs_self _) (hg_rho_lt _ htw_ball1)
      have hrig := hg_right_ball _ htw_ball1
      rw [← hrig]
      exact hIn (g (γ (tstar + w))).1 (h (tstar + w)) ⟨hpos, hlt⟩
    refine ⟨s', v', u, τ, hτ_pos, hτ_lt_u, fun t ht => ?_⟩
    have hut_pos : 0 < u + t := by linarith [ht.1]
    have hut_le : u + t ≤ u + τ := by linarith [ht.2]
    refine ⟨⟨hreg, ?_, Or.inr (Or.inl (hint_all (u + t) ⟨hut_pos, hut_le⟩))⟩, ?_⟩
    · intro w hw
      rw [min_eq_left (le_of_lt hut_pos), max_eq_right (le_of_lt hut_pos)] at hw
      exact hint_all w ⟨hw.1, le_of_lt (lt_of_lt_of_le hw.2 hut_le)⟩
    · rw [hflow_shift]
      congr 1; simp [u]
  refine ⟨?_, θ₀ - μ, θ₀ + μ, by linarith, ?_⟩
  · obtain ⟨s', v', u, τ, hτ, _, harc⟩ := hkey θ₀ ⟨by linarith, by linarith⟩
    obtain ⟨harc0, hflow0⟩ := harc 0 ⟨by linarith, hτ⟩
    rw [freeFlow_zero, add_zero] at hflow0
    rw [add_zero] at harc0
    exact ⟨(x, Complex.exp (Complex.I * (θ₀ : ℂ))),
      ⟨s', v', u, harc0, hflow0.symm⟩, rfl⟩
  · intro θ hθ
    obtain ⟨s', v', u, τ, hτ, _, harc⟩ := hkey θ hθ
    refine ⟨τ, hτ, fun t ht => ?_⟩
    obtain ⟨harct, hflowt⟩ := harc t ht
    obtain ⟨harc0, hflow0⟩ := harc 0 ⟨by linarith, hτ⟩
    rw [← hflowt, hInvariant.1 s' v' (u + t) harct,
      ← hInvariant.1 s' v' (u + 0) harc0, hflow0, freeFlow_zero]

theorem exists_tubular_collar_and_swept_inner
    (T : Table) (β : ℝ) (hβ : 0 < β)
    (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ)
    (hInvariant : IsFirstIntegral T β (polynomialValue N a)) :
    ∃ (σ ε₀ : ℝ) (U : Set ℂ),
      (σ = 1 ∨ σ = -1) ∧
      0 < ε₀ ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo 0 ε₀, T.boundary s + (ρ : ℂ) * normalVec T σ s ∈ T.interior) ∧
      (∀ s : ℝ, ∀ ρ ∈ Set.Ioo (-ε₀) 0, T.boundary s + (ρ : ℂ) * normalVec T σ s ∉ closure T.interior) ∧
      IsConnected (closure T.interior)ᶜ ∧
      IsOpen U ∧
      IsConnected U ∧
      U ⊆ sweptRegion T β ∧
      Set.range T.boundary ⊆ closure U ∧
      (∀ z ∈ U, ∃ θ₁ θ₂ : ℝ, θ₁ < θ₂ ∧
        ∀ θ ∈ Set.Ioo θ₁ θ₂, ∃ τ > 0, ∀ t ∈ Set.Ioo (-τ) τ,
          polynomialValue N a (freeFlow β (z, Complex.exp (Complex.I * (θ : ℂ))) t) =
          polynomialValue N a (z, Complex.exp (Complex.I * (θ : ℂ)))) := by
  obtain ⟨σ, ε₀, hσ, hε₀, hopenσ, hIn, hOut, hExtConn⟩ := exists_collar_and_exterior_connected T
  have hpatch : ∀ s ∈ Set.Icc (0 : ℝ) 1,
      ∃ δ > 0, ∃ η > 0, η ≤ ε₀ ∧
        ∀ t ∈ Set.Ioo (s - δ) (s + δ), ∀ ρ ∈ Set.Ioo 0 η,
          collarMap T σ (t, ρ) ∈ sweptRegion T β ∧
          ∃ θ₁ θ₂ : ℝ, θ₁ < θ₂ ∧
            ∀ θ ∈ Set.Ioo θ₁ θ₂, ∃ τ > 0, ∀ u ∈ Set.Ioo (-τ) τ,
              polynomialValue N a (freeFlow β (collarMap T σ (t, ρ), Complex.exp (Complex.I * (θ : ℂ))) u) =
              polynomialValue N a (collarMap T σ (t, ρ), Complex.exp (Complex.I * (θ : ℂ))) :=
    fun s _ => local_backward_impact_patch T β hβ σ ε₀ hσ hε₀ hIn N a hInvariant s
  choose δ hδ η hη hη_le hprop using hpatch
  obtain ⟨F, hF⟩ := isCompact_Icc.elim_finite_subcover
    (fun s : Set.Icc (0 : ℝ) 1 => Set.Ioo (s.1 - δ s.1 s.2) (s.1 + δ s.1 s.2))
    (fun _ => isOpen_Ioo)
    (fun x hx => Set.mem_iUnion.mpr ⟨⟨x, hx⟩, by constructor <;> linarith [hδ x hx]⟩)
  have hFne : F.Nonempty := by
    by_contra h
    rw [Finset.not_nonempty_iff_eq_empty] at h
    have := hF (⟨le_rfl, zero_le_one⟩ : (0 : ℝ) ∈ Set.Icc 0 1)
    simp [h] at this
  let ε₁ : ℝ := F.inf' hFne (fun s => η s.1 s.2)
  have hε₁ : 0 < ε₁ := (Finset.lt_inf'_iff hFne).mpr fun s _ => hη s.1 s.2
  have hε₁_le : ε₁ ≤ ε₀ := by
    obtain ⟨c, hc⟩ := hFne
    exact le_trans (Finset.inf'_le (fun s => η s.1 s.2) hc) (hη_le c.1 c.2)
  let U : Set ℂ := collarMap T σ '' (Set.univ ×ˢ Set.Ioo 0 ε₁)
  have hU_open : IsOpen U :=
    hopenσ _ (isOpen_univ.prod isOpen_Ioo)
      (Set.prod_mono Set.Subset.rfl (Set.Ioo_subset_Ioo (by linarith) hε₁_le))
  have hU_conn : IsConnected U :=
    (isConnected_univ.prod (isConnected_Ioo hε₁)).image _
      (collarMap_smooth T σ).continuous.continuousOn
  have hU_prop : ∀ z ∈ U,
      z ∈ sweptRegion T β ∧
      ∃ θ₁ θ₂ : ℝ, θ₁ < θ₂ ∧
        ∀ θ ∈ Set.Ioo θ₁ θ₂, ∃ τ > 0, ∀ u ∈ Set.Ioo (-τ) τ,
          polynomialValue N a (freeFlow β (z, Complex.exp (Complex.I * (θ : ℂ))) u) =
          polynomialValue N a (z, Complex.exp (Complex.I * (θ : ℂ))) := by
    rintro z ⟨⟨s, ρ⟩, ⟨_, hρ⟩, rfl⟩
    let s' : ℝ := Int.fract s
    have hs'_mem : s' ∈ Set.Icc (0 : ℝ) 1 := ⟨Int.fract_nonneg s, le_of_lt (Int.fract_lt_one s)⟩
    have hcov_s' := hF hs'_mem
    simp only [Set.mem_iUnion] at hcov_s'
    obtain ⟨c, hcF, hs'_Ioo⟩ := hcov_s'
    have hρ_lt : ρ < η c.1 c.2 := lt_of_lt_of_le hρ.2 (Finset.inf'_le (fun s => η s.1 s.2) hcF)
    have hper : collarMap T σ (s, ρ) = collarMap T σ (s', ρ) := by
      have hs_eq : s = s' + (⌊s⌋ : ℝ) := (Int.fract_add_floor s).symm
      conv_lhs => rw [hs_eq]
      exact collarMap_periodic_int T σ ⌊s⌋ s' ρ
    rw [hper]
    exact hprop c.1 c.2 s' hs'_Ioo ρ ⟨hρ.1, hρ_lt⟩
  have hbdry_cl : Set.range T.boundary ⊆ closure U := by
    rintro _ ⟨s, rfl⟩
    rw [mem_closure_iff_seq_limit]
    refine ⟨fun n => collarMap T σ (s, ε₁ / (n + 2 : ℝ)), fun n => ?_, ?_⟩
    · refine ⟨(s, ε₁ / (n + 2 : ℝ)), ⟨trivial, by positivity, ?_⟩, rfl⟩
      exact div_lt_self hε₁ (by linarith)
    · have htend : Filter.Tendsto (fun n : ℕ => (s, ε₁ / ((n : ℝ) + 2))) Filter.atTop (nhds (s, (0 : ℝ))) := by
        refine tendsto_const_nhds.prodMk_nhds ?_
        have h1 : Filter.Tendsto (fun n : ℕ => (n : ℝ) + 2) Filter.atTop Filter.atTop :=
          tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds
        simpa using tendsto_const_nhds.div_atTop h1
      have := ((collarMap_smooth T σ).continuous.tendsto (s, 0)).comp htend
      simpa [collarMap, Function.comp_def] using this
  exact ⟨σ, ε₀, U, hσ, hε₀, hIn, hOut, hExtConn, hU_open, hU_conn,
    fun z hz => (hU_prop z hz).1, hbdry_cl, fun z hz => (hU_prop z hz).2⟩

end

end MagneticBilliards.ModCollar

end ModCollarSection

section ModPDESection

open scoped BigOperators ContDiff
open MagneticBilliards

namespace MagneticBilliards.ModPDE

noncomputable section

def larmorPolyEval (d : ℕ) (C : ℕ → ℕ → ℂ) (c : ℂ) : ℂ :=
  ∑ p ∈ Finset.range (d + 1), ∑ q ∈ Finset.range (d + 1),
    C p q * c ^ p * (starRingEnd ℂ c) ^ q

/-! ### Section 1: Complex exponentials and trigonometric polynomial uniqueness -/

private def eI (θ : ℝ) : ℂ := Complex.exp (Complex.I * (θ : ℂ))

private lemma eI_zero : eI 0 = 1 := by simp [eI]

private lemma eI_add (θ₁ θ₂ : ℝ) : eI (θ₁ + θ₂) = eI θ₁ * eI θ₂ := by
  simp only [eI, ← Complex.exp_add]; congr 1; push_cast; ring

private lemma eI_mul_nat (n : ℕ) (θ : ℝ) : eI ((n : ℝ) * θ) = (eI θ) ^ n := by
  simp only [eI, ← Complex.exp_nat_mul]; congr 1; push_cast; ring

private lemma eI_mul_int (k : ℤ) (θ : ℝ) : eI ((k : ℝ) * θ) = (eI θ) ^ k := by
  simp only [eI, ← Complex.exp_int_mul]; congr 1; push_cast; ring

private lemma eI_ne_zero (θ : ℝ) : eI θ ≠ 0 := Complex.exp_ne_zero _

private lemma norm_eI (θ : ℝ) : ‖eI θ‖ = 1 := by
  simp only [eI]; rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I θ

private lemma conj_eI (θ : ℝ) : starRingEnd ℂ (eI θ) = eI (-θ) := by
  simp only [eI, ← Complex.exp_conj, map_mul, Complex.conj_I, Complex.conj_ofReal,
    Complex.ofReal_neg]
  congr 1; ring

private lemma eI_eq_cos_add_sin (θ : ℝ) :
    eI θ = (Real.cos θ : ℂ) + (Real.sin θ : ℂ) * Complex.I := by
  rw [eI, mul_comm, Complex.exp_mul_I, Complex.ofReal_cos, Complex.ofReal_sin]

private lemma eI_re (θ : ℝ) : (eI θ).re = Real.cos θ := by
  rw [eI_eq_cos_add_sin]
  simp only [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
    Complex.I_re, Complex.I_im]
  ring

private lemma eI_im (θ : ℝ) : (eI θ).im = Real.sin θ := by
  rw [eI_eq_cos_add_sin]
  simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
    Complex.I_re, Complex.I_im]
  ring

private lemma cos_eq_eI (θ : ℝ) : (Real.cos θ : ℂ) = (1 / 2 : ℂ) * eI θ + (1 / 2 : ℂ) * eI (-θ) := by
  rw [eI_eq_cos_add_sin, eI_eq_cos_add_sin]
  simp only [Real.cos_neg, Real.sin_neg, Complex.ofReal_neg]
  ring

private lemma sin_eq_eI (θ : ℝ) :
    (Real.sin θ : ℂ) = (1 / (2 * Complex.I)) * eI θ - (1 / (2 * Complex.I)) * eI (-θ) := by
  rw [eI_eq_cos_add_sin, eI_eq_cos_add_sin]
  simp only [Real.cos_neg, Real.sin_neg, Complex.ofReal_neg]
  have hI : Complex.I ≠ 0 := Complex.I_ne_zero
  field_simp [hI]
  ring

private def monomialTrigCoeff : ℕ → ℕ → ℤ → ℂ
  | 0, 0, k => if k = 0 then 1 else 0
  | i + 1, j, k =>
      (1 / 2 : ℂ) * monomialTrigCoeff i j (k - 1) + (1 / 2 : ℂ) * monomialTrigCoeff i j (k + 1)
  | 0, j + 1, k =>
      (1 / (2 * Complex.I)) * monomialTrigCoeff 0 j (k - 1) -
      (1 / (2 * Complex.I)) * monomialTrigCoeff 0 j (k + 1)

private lemma monomialTrigCoeff_eq_zero_of_abs_gt :
    ∀ (i j : ℕ) (k : ℤ), ((i + j : ℕ) : ℤ) < |k| → monomialTrigCoeff i j k = 0
  | 0, 0, k, hk => by
    simp only [monomialTrigCoeff] at hk ⊢
    have hk0 : k ≠ 0 := fun h => by simp [h] at hk
    simp [hk0]
  | i + 1, j, k, hk => by
    simp only [monomialTrigCoeff]
    rw [lt_abs] at hk
    have h1 : ((i + j : ℕ) : ℤ) < |k - 1| := by rw [lt_abs]; omega
    have h2 : ((i + j : ℕ) : ℤ) < |k + 1| := by rw [lt_abs]; omega
    rw [monomialTrigCoeff_eq_zero_of_abs_gt i j (k - 1) h1,
      monomialTrigCoeff_eq_zero_of_abs_gt i j (k + 1) h2]
    ring
  | 0, j + 1, k, hk => by
    simp only [monomialTrigCoeff]
    rw [lt_abs] at hk
    have h1 : ((0 + j : ℕ) : ℤ) < |k - 1| := by rw [lt_abs]; omega
    have h2 : ((0 + j : ℕ) : ℤ) < |k + 1| := by rw [lt_abs]; omega
    rw [monomialTrigCoeff_eq_zero_of_abs_gt 0 j (k - 1) h1,
      monomialTrigCoeff_eq_zero_of_abs_gt 0 j (k + 1) h2]
    ring

private lemma sum_Icc_mul_eI_pos (M : ℕ) (g : ℤ → ℂ) (θ : ℝ)
    (hvan : ∀ k : ℤ, (M : ℤ) < |k| → g k = 0) :
    eI θ * (∑ k ∈ Finset.Icc (-(M : ℤ)) M, g k * eI ((k : ℝ) * θ)) =
      ∑ k ∈ Finset.Icc (-((M + 1 : ℕ) : ℤ)) (M + 1 : ℕ), g (k - 1) * eI ((k : ℝ) * θ) := by
  rw [Finset.mul_sum]
  have h1 : ∑ k ∈ Finset.Icc (-((M + 1 : ℕ) : ℤ)) (M + 1 : ℕ), g (k - 1) * eI ((k : ℝ) * θ) =
      ∑ k ∈ Finset.Icc (-(M : ℤ) + 1) (M + 1), g (k - 1) * eI ((k : ℝ) * θ) := by
    symm
    refine Finset.sum_subset (fun k hk => by simp only [Finset.mem_Icc] at hk ⊢; omega) ?_
    intro k hk hnot
    simp only [Finset.mem_Icc] at hk hnot
    have hgt : (M : ℤ) < |k - 1| := by rw [lt_abs]; omega
    simp [hvan (k - 1) hgt]
  rw [h1]
  refine Finset.sum_bij (fun k _ => k + 1) ?_ ?_ ?_ ?_
  · intro k hk; simp only [Finset.mem_Icc] at hk ⊢; omega
  · intro k₁ _ k₂ _ h; omega
  · intro b hb
    refine ⟨b - 1, ?_, by ring⟩
    simp only [Finset.mem_Icc] at hb ⊢; omega
  · intro k _
    have : eI θ * (g k * eI ((k : ℝ) * θ)) = g k * (eI θ * eI ((k : ℝ) * θ)) := by ring
    rw [this, ← eI_add]
    simp only [add_sub_cancel_right]
    congr 2; push_cast; ring

private lemma sum_Icc_mul_eI_neg (M : ℕ) (g : ℤ → ℂ) (θ : ℝ)
    (hvan : ∀ k : ℤ, (M : ℤ) < |k| → g k = 0) :
    eI (-θ) * (∑ k ∈ Finset.Icc (-(M : ℤ)) M, g k * eI ((k : ℝ) * θ)) =
      ∑ k ∈ Finset.Icc (-((M + 1 : ℕ) : ℤ)) (M + 1 : ℕ), g (k + 1) * eI ((k : ℝ) * θ) := by
  rw [Finset.mul_sum]
  have h1 : ∑ k ∈ Finset.Icc (-((M + 1 : ℕ) : ℤ)) (M + 1 : ℕ), g (k + 1) * eI ((k : ℝ) * θ) =
      ∑ k ∈ Finset.Icc (-(M : ℤ) - 1) ((M : ℤ) - 1), g (k + 1) * eI ((k : ℝ) * θ) := by
    symm
    refine Finset.sum_subset (fun k hk => by simp only [Finset.mem_Icc] at hk ⊢; omega) ?_
    intro k hk hnot
    simp only [Finset.mem_Icc] at hk hnot
    have hgt : (M : ℤ) < |k + 1| := by rw [lt_abs]; omega
    simp [hvan (k + 1) hgt]
  rw [h1]
  refine Finset.sum_bij (fun k _ => k - 1) ?_ ?_ ?_ ?_
  · intro k hk; simp only [Finset.mem_Icc] at hk ⊢; omega
  · intro k₁ _ k₂ _ h; omega
  · intro b hb
    refine ⟨b + 1, ?_, by ring⟩
    simp only [Finset.mem_Icc] at hb ⊢; omega
  · intro k _
    have : eI (-θ) * (g k * eI ((k : ℝ) * θ)) = g k * (eI (-θ) * eI ((k : ℝ) * θ)) := by ring
    rw [this, ← eI_add]
    simp only [sub_add_cancel]
    congr 2; push_cast; ring

private lemma cos_pow_mul_sin_pow_eq_sum_exact :
    ∀ (i j : ℕ) (θ : ℝ),
      (Real.cos θ : ℂ) ^ i * (Real.sin θ : ℂ) ^ j =
        ∑ k ∈ Finset.Icc (-((i + j : ℕ) : ℤ)) (i + j : ℕ),
          monomialTrigCoeff i j k * eI ((k : ℝ) * θ)
  | 0, 0, θ => by simp [monomialTrigCoeff, eI_zero]
  | i + 1, j, θ => by
    have ih := cos_pow_mul_sin_pow_eq_sum_exact i j θ
    have hvan := monomialTrigCoeff_eq_zero_of_abs_gt i j
    have hM : i + 1 + j = (i + j) + 1 := by omega
    rw [hM, pow_succ', mul_assoc, ih, cos_eq_eI, add_mul, mul_assoc, mul_assoc,
      sum_Icc_mul_eI_pos (i + j) _ θ hvan, sum_Icc_mul_eI_neg (i + j) _ θ hvan,
      Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    simp only [monomialTrigCoeff]; ring
  | 0, j + 1, θ => by
    have ih := cos_pow_mul_sin_pow_eq_sum_exact 0 j θ
    have hvan := monomialTrigCoeff_eq_zero_of_abs_gt 0 j
    have hM : 0 + (j + 1) = (0 + j) + 1 := by omega
    rw [hM, pow_zero, one_mul, pow_succ', show (Real.sin θ : ℂ) ^ j = 1 * (Real.sin θ : ℂ) ^ j by ring]
    rw [show (1 : ℂ) = (Real.cos θ : ℂ) ^ 0 by simp, ih, sin_eq_eI, sub_mul, mul_assoc, mul_assoc,
      sum_Icc_mul_eI_pos (0 + j) _ θ hvan, sum_Icc_mul_eI_neg (0 + j) _ θ hvan,
      Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    simp only [monomialTrigCoeff]; ring

private lemma cos_pow_mul_sin_pow_eq_sum (i j M : ℕ) (hij : i + j ≤ M) (θ : ℝ) :
    (Real.cos θ : ℂ) ^ i * (Real.sin θ : ℂ) ^ j =
      ∑ k ∈ Finset.Icc (-(M : ℤ)) M, monomialTrigCoeff i j k * eI ((k : ℝ) * θ) := by
  rw [cos_pow_mul_sin_pow_eq_sum_exact]
  refine Finset.sum_subset (fun k hk => by simp only [Finset.mem_Icc] at hk ⊢; omega) ?_
  intro k hk hnot
  simp only [Finset.mem_Icc] at hk hnot
  have hgt : ((i + j : ℕ) : ℤ) < |k| := by rw [lt_abs]; omega
  simp [monomialTrigCoeff_eq_zero_of_abs_gt i j k hgt]

private lemma eI_injOn_unit_interval (θ₁ : ℝ) :
    Set.InjOn eI (Set.Ioo θ₁ (θ₁ + 1)) := by
  intro a ha b hb heq
  simp only [eI, Complex.exp_eq_exp_iff_exists_int] at heq
  obtain ⟨n, hn⟩ := heq
  have hI : Complex.I ≠ 0 := Complex.I_ne_zero
  have hreal : (a : ℂ) - (b : ℂ) = (n : ℂ) * (2 * (Real.pi : ℂ)) := by
    apply mul_left_cancel₀ hI
    linear_combination hn
  have hre : a - b = (n : ℝ) * (2 * Real.pi) := by
    have := congrArg Complex.re hreal
    simpa using this
  have hpi : (3 : ℝ) < Real.pi := Real.pi_gt_three
  have hab : |a - b| < 1 := abs_lt.mpr ⟨by linarith [ha.1, hb.2], by linarith [ha.2, hb.1]⟩
  have hn0 : n = 0 := by
    by_contra hne
    have h1 : (1 : ℝ) ≤ |(n : ℝ)| := by
      have : (1 : ℤ) ≤ |n| := Int.one_le_abs hne
      exact_mod_cast this
    have h2 : |(n : ℝ) * (2 * Real.pi)| = |(n : ℝ)| * (2 * Real.pi) := by
      rw [abs_mul, abs_of_pos (by linarith : (0 : ℝ) < 2 * Real.pi)]
    rw [hre, h2] at hab
    nlinarith
  rw [hn0] at hre
  simp only [Int.cast_zero, zero_mul] at hre
  linarith

private lemma trig_poly_eq_zero_of_eq_zero_on_Ioo (M : ℕ) (c : ℤ → ℂ)
    {θ₁ θ₂ : ℝ} (hθ : θ₁ < θ₂)
    (hzero : ∀ θ ∈ Set.Ioo θ₁ θ₂, ∑ k ∈ Finset.Icc (-(M : ℤ)) M, c k * eI ((k : ℝ) * θ) = 0) :
    ∀ k ∈ Finset.Icc (-(M : ℤ)) M, c k = 0 := by
  let P : Polynomial ℂ :=
    ∑ j ∈ Finset.range (2 * M + 1), Polynomial.C (c ((j : ℤ) - M)) * Polynomial.X ^ j
  have hPeval : ∀ θ : ℝ,
      P.eval (eI θ) = eI ((M : ℝ) * θ) * ∑ k ∈ Finset.Icc (-(M : ℤ)) M, c k * eI ((k : ℝ) * θ) := by
    intro θ
    simp only [P, Polynomial.eval_finsetSum, Polynomial.eval_mul, Polynomial.eval_C,
      Polynomial.eval_pow, Polynomial.eval_X, Finset.mul_sum]
    refine Finset.sum_bij (fun j _ => (j : ℤ) - M) ?_ ?_ ?_ ?_
    · intro j hj; simp only [Finset.mem_range] at hj; simp only [Finset.mem_Icc]; omega
    · intro j₁ _ j₂ _ h; omega
    · intro k hk
      simp only [Finset.mem_Icc] at hk
      refine ⟨(k + M).toNat, ?_, ?_⟩
      · simp only [Finset.mem_range]; omega
      · omega
    · intro j _
      rw [← eI_mul_nat, show eI ((M : ℝ) * θ) * (c ((j : ℤ) - M) * eI ((((j : ℤ) - M : ℤ) : ℝ) * θ)) =
        c ((j : ℤ) - M) * (eI ((M : ℝ) * θ) * eI ((((j : ℤ) - M : ℤ) : ℝ) * θ)) by ring, ← eI_add]
      congr 2; push_cast; ring
  have hPzero : P = 0 := by
    by_contra hPne
    let θ₃ : ℝ := min θ₂ (θ₁ + 1)
    have hθ₃ : θ₁ < θ₃ := lt_min hθ (by linarith)
    have hinf : (eI '' Set.Ioo θ₁ θ₃).Infinite :=
      (Set.Ioo_infinite hθ₃).image
        ((eI_injOn_unit_interval θ₁).mono (Set.Ioo_subset_Ioo_right (min_le_right _ _)))
    have hsub : eI '' Set.Ioo θ₁ θ₃ ⊆ (P.roots.toFinset : Set ℂ) := by
      rintro _ ⟨θ, hθm, rfl⟩
      simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hPne, Polynomial.IsRoot]
      rw [hPeval, hzero θ ⟨hθm.1, lt_of_lt_of_le hθm.2 (min_le_left _ _)⟩, mul_zero]
    exact hinf ((Finset.finite_toSet _).subset hsub)
  intro k hk
  simp only [Finset.mem_Icc] at hk
  let j : ℕ := (k + M).toNat
  have hj_lt : j < 2 * M + 1 := by omega
  have hj_eq : (j : ℤ) - M = k := by omega
  have hcoeff : P.coeff j = 0 := by rw [hPzero, Polynomial.coeff_zero]
  simp only [P, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow] at hcoeff
  rw [Finset.sum_eq_single j] at hcoeff
  · simp only [↓reduceIte, mul_one, hj_eq] at hcoeff
    exact hcoeff
  · intro b _ hbj; simp [Ne.symm hbj]
  · intro hnot; exact (hnot (Finset.mem_range.mpr hj_lt)).elim

/-! ### Section 2: Wirtinger operators on an open set `U ⊆ ℂ` -/

private def dx (g : ℂ → ℂ) (z : ℂ) : ℂ := fderiv ℝ g z 1
private def dy (g : ℂ → ℂ) (z : ℂ) : ℂ := fderiv ℝ g z Complex.I
private def dz (g : ℂ → ℂ) (z : ℂ) : ℂ := (1 / 2 : ℂ) * (dx g z - Complex.I * dy g z)
private def dzb (g : ℂ → ℂ) (z : ℂ) : ℂ := (1 / 2 : ℂ) * (dx g z + Complex.I * dy g z)

private lemma dx_contDiffOn {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ} (hg : ContDiffOn ℝ ∞ g U) :
    ContDiffOn ℝ ∞ (dx g) U := by
  have hfd : ContDiffOn ℝ ∞ (fderivWithin ℝ g U) U := hg.fderivWithin hU.uniqueDiffOn (by simp)
  have happ : ContDiffOn ℝ ∞ (fun z => fderivWithin ℝ g U z 1) U :=
    (ContinuousLinearMap.apply ℝ ℂ (1 : ℂ)).contDiff.comp_contDiffOn hfd
  refine happ.congr fun z hz => ?_
  simp only [dx, fderivWithin_of_isOpen hU hz]

private lemma dy_contDiffOn {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ} (hg : ContDiffOn ℝ ∞ g U) :
    ContDiffOn ℝ ∞ (dy g) U := by
  have hfd : ContDiffOn ℝ ∞ (fderivWithin ℝ g U) U := hg.fderivWithin hU.uniqueDiffOn (by simp)
  have happ : ContDiffOn ℝ ∞ (fun z => fderivWithin ℝ g U z Complex.I) U :=
    (ContinuousLinearMap.apply ℝ ℂ Complex.I).contDiff.comp_contDiffOn hfd
  refine happ.congr fun z hz => ?_
  simp only [dy, fderivWithin_of_isOpen hU hz]

private lemma dz_contDiffOn {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ} (hg : ContDiffOn ℝ ∞ g U) :
    ContDiffOn ℝ ∞ (dz g) U :=
  contDiffOn_const.mul ((dx_contDiffOn hU hg).sub (contDiffOn_const.mul (dy_contDiffOn hU hg)))

private lemma dzb_contDiffOn {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ} (hg : ContDiffOn ℝ ∞ g U) :
    ContDiffOn ℝ ∞ (dzb g) U :=
  contDiffOn_const.mul ((dx_contDiffOn hU hg).add (contDiffOn_const.mul (dy_contDiffOn hU hg)))

private lemma dx_congrOn {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ} (heq : Set.EqOn g₁ g₂ U) :
    Set.EqOn (dx g₁) (dx g₂) U := fun z hz => by
  have hev : g₁ =ᶠ[nhds z] g₂ := Filter.eventuallyEq_iff_exists_mem.mpr ⟨U, hU.mem_nhds hz, heq⟩
  simp only [dx, hev.fderiv_eq]

private lemma dy_congrOn {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ} (heq : Set.EqOn g₁ g₂ U) :
    Set.EqOn (dy g₁) (dy g₂) U := fun z hz => by
  have hev : g₁ =ᶠ[nhds z] g₂ := Filter.eventuallyEq_iff_exists_mem.mpr ⟨U, hU.mem_nhds hz, heq⟩
  simp only [dy, hev.fderiv_eq]

private lemma dz_congrOn {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ} (heq : Set.EqOn g₁ g₂ U) :
    Set.EqOn (dz g₁) (dz g₂) U := fun z hz => by
  simp only [dz, dx_congrOn hU heq hz, dy_congrOn hU heq hz]

private lemma dzb_congrOn {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ} (heq : Set.EqOn g₁ g₂ U) :
    Set.EqOn (dzb g₁) (dzb g₂) U := fun z hz => by
  simp only [dzb, dx_congrOn hU heq hz, dy_congrOn hU heq hz]

private lemma dx_zero : dx (0 : ℂ → ℂ) = 0 := by ext z; simp [dx]
private lemma dy_zero : dy (0 : ℂ → ℂ) = 0 := by ext z; simp [dy]
private lemma dz_zero : dz (0 : ℂ → ℂ) = 0 := by ext z; simp [dz, dx_zero, dy_zero]
private lemma dzb_zero : dzb (0 : ℂ → ℂ) = 0 := by ext z; simp [dzb, dx_zero, dy_zero]

private lemma fderiv_const_mul_apply (c : ℂ) {g : ℂ → ℂ} {z : ℂ} (hg : DifferentiableAt ℝ g z)
    (v : ℂ) : fderiv ℝ (fun y => c * g y) z v = c * fderiv ℝ g z v := by
  have hclm : HasFDerivAt (fun w : ℂ => c * w) (ContinuousLinearMap.mul ℝ ℂ c) (g z) :=
    (ContinuousLinearMap.mul ℝ ℂ c).hasFDerivAt
  have hcomp : HasFDerivAt (fun y => c * g y) ((ContinuousLinearMap.mul ℝ ℂ c).comp (fderiv ℝ g z)) z :=
    hclm.comp z hg.hasFDerivAt
  rw [hcomp.fderiv]
  rfl

private lemma dx_add {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dx (fun z => g₁ z + g₂ z)) (fun z => dx g₁ z + dx g₂ z) U := fun z hz => by
  have d1 := (h1.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have d2 := (h2.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have hadd : HasFDerivAt (fun w => g₁ w + g₂ w) (fderiv ℝ g₁ z + fderiv ℝ g₂ z) z :=
    d1.hasFDerivAt.add d2.hasFDerivAt
  simp only [dx, hadd.fderiv]; rfl

private lemma dy_add {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dy (fun z => g₁ z + g₂ z)) (fun z => dy g₁ z + dy g₂ z) U := fun z hz => by
  have d1 := (h1.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have d2 := (h2.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have hadd : HasFDerivAt (fun w => g₁ w + g₂ w) (fderiv ℝ g₁ z + fderiv ℝ g₂ z) z :=
    d1.hasFDerivAt.add d2.hasFDerivAt
  simp only [dy, hadd.fderiv]; rfl

private lemma dx_sub {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dx (fun z => g₁ z - g₂ z)) (fun z => dx g₁ z - dx g₂ z) U := fun z hz => by
  have d1 := (h1.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have d2 := (h2.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have hsub : HasFDerivAt (fun w => g₁ w - g₂ w) (fderiv ℝ g₁ z - fderiv ℝ g₂ z) z :=
    d1.hasFDerivAt.sub d2.hasFDerivAt
  simp only [dx, hsub.fderiv]; rfl

private lemma dy_sub {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dy (fun z => g₁ z - g₂ z)) (fun z => dy g₁ z - dy g₂ z) U := fun z hz => by
  have d1 := (h1.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have d2 := (h2.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have hsub : HasFDerivAt (fun w => g₁ w - g₂ w) (fderiv ℝ g₁ z - fderiv ℝ g₂ z) z :=
    d1.hasFDerivAt.sub d2.hasFDerivAt
  simp only [dy, hsub.fderiv]; rfl

private lemma dx_const_mul {U : Set ℂ} (hU : IsOpen U) (c : ℂ) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) :
    Set.EqOn (dx (fun z => c * g z)) (fun z => c * dx g z) U := fun z hz =>
  fderiv_const_mul_apply c ((hg.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)) 1

private lemma dy_const_mul {U : Set ℂ} (hU : IsOpen U) (c : ℂ) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) :
    Set.EqOn (dy (fun z => c * g z)) (fun z => c * dy g z) U := fun z hz =>
  fderiv_const_mul_apply c ((hg.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)) Complex.I

private lemma dz_add {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dz (fun z => g₁ z + g₂ z)) (fun z => dz g₁ z + dz g₂ z) U := fun z hz => by
  simp only [dz, dx_add hU h1 h2 hz, dy_add hU h1 h2 hz]; ring

private lemma dz_sub {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dz (fun z => g₁ z - g₂ z)) (fun z => dz g₁ z - dz g₂ z) U := fun z hz => by
  simp only [dz, dx_sub hU h1 h2 hz, dy_sub hU h1 h2 hz]; ring

private lemma dz_const_mul {U : Set ℂ} (hU : IsOpen U) (c : ℂ) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) :
    Set.EqOn (dz (fun z => c * g z)) (fun z => c * dz g z) U := fun z hz => by
  simp only [dz, dx_const_mul hU c hg hz, dy_const_mul hU c hg hz]; ring

private lemma dzb_add {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dzb (fun z => g₁ z + g₂ z)) (fun z => dzb g₁ z + dzb g₂ z) U := fun z hz => by
  simp only [dzb, dx_add hU h1 h2 hz, dy_add hU h1 h2 hz]; ring

private lemma dzb_sub {U : Set ℂ} (hU : IsOpen U) {g₁ g₂ : ℂ → ℂ}
    (h1 : ContDiffOn ℝ ∞ g₁ U) (h2 : ContDiffOn ℝ ∞ g₂ U) :
    Set.EqOn (dzb (fun z => g₁ z - g₂ z)) (fun z => dzb g₁ z - dzb g₂ z) U := fun z hz => by
  simp only [dzb, dx_sub hU h1 h2 hz, dy_sub hU h1 h2 hz]; ring

private lemma dzb_const_mul {U : Set ℂ} (hU : IsOpen U) (c : ℂ) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) :
    Set.EqOn (dzb (fun z => c * g z)) (fun z => c * dzb g z) U := fun z hz => by
  simp only [dzb, dx_const_mul hU c hg hz, dy_const_mul hU c hg hz]; ring

private lemma dx_eq_dz_add_dzb (g : ℂ → ℂ) (z : ℂ) : dx g z = dz g z + dzb g z := by
  simp only [dz, dzb]; ring

private lemma dy_eq_I_mul_dz_sub_dzb (g : ℂ → ℂ) (z : ℂ) :
    dy g z = Complex.I * (dz g z - dzb g z) := by
  simp only [dz, dzb]
  have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
  linear_combination dy g z * hI2

private lemma dy_dx_eq_dx_dy {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) : Set.EqOn (dy (dx g)) (dx (dy g)) U := by
  intro z hz
  have hcd : ContDiffAt ℝ ∞ g z := hg.contDiffAt (hU.mem_nhds hz)
  have hsymm := hcd.isSymmSndFDerivAt (by simp)
  have hfd_diff : DifferentiableAt ℝ (fderiv ℝ g) z := by
    have hfd_cd : ContDiffOn ℝ ∞ (fderiv ℝ g) U := by
      refine (hg.fderivWithin hU.uniqueDiffOn (by simp)).congr fun y hy => ?_
      exact (fderivWithin_of_isOpen hU hy).symm
    exact (hfd_cd.contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
  have h1 : fderiv ℝ (dx g) z Complex.I = fderiv ℝ (fderiv ℝ g) z Complex.I 1 := by
    have hcomp := ((ContinuousLinearMap.apply ℝ ℂ (1 : ℂ)).hasFDerivAt.comp z hfd_diff.hasFDerivAt)
    change fderiv ℝ ((ContinuousLinearMap.apply ℝ ℂ (1 : ℂ)) ∘ fderiv ℝ g) z Complex.I = _
    rw [hcomp.fderiv]; rfl
  have h2 : fderiv ℝ (dy g) z 1 = fderiv ℝ (fderiv ℝ g) z 1 Complex.I := by
    have hcomp := ((ContinuousLinearMap.apply ℝ ℂ Complex.I).hasFDerivAt.comp z hfd_diff.hasFDerivAt)
    change fderiv ℝ ((ContinuousLinearMap.apply ℝ ℂ Complex.I) ∘ fderiv ℝ g) z 1 = _
    rw [hcomp.fderiv]; rfl
  change fderiv ℝ (dx g) z Complex.I = fderiv ℝ (dy g) z 1
  rw [h1, h2]
  exact hsymm.eq Complex.I 1

private lemma dz_dzb_eq_dzb_dz {U : Set ℂ} (hU : IsOpen U) {g : ℂ → ℂ}
    (hg : ContDiffOn ℝ ∞ g U) : Set.EqOn (dz (dzb g)) (dzb (dz g)) U := by
  intro z hz
  have hdx := dx_contDiffOn hU hg
  have hdy := dy_contDiffOn hU hg
  have hIdy : ContDiffOn ℝ ∞ (fun w => Complex.I * dy g w) U :=
    (contDiffOn_const (c := Complex.I)).mul hdy
  have hcomm := dy_dx_eq_dx_dy hU hg hz
  change (1 / 2 : ℂ) * (dx (fun w => (1 / 2 : ℂ) * (dx g w + Complex.I * dy g w)) z -
      Complex.I * dy (fun w => (1 / 2 : ℂ) * (dx g w + Complex.I * dy g w)) z) =
    (1 / 2 : ℂ) * (dx (fun w => (1 / 2 : ℂ) * (dx g w - Complex.I * dy g w)) z +
      Complex.I * dy (fun w => (1 / 2 : ℂ) * (dx g w - Complex.I * dy g w)) z)
  rw [dx_const_mul hU (1 / 2 : ℂ) (hdx.add hIdy) hz,
      dy_const_mul hU (1 / 2 : ℂ) (hdx.add hIdy) hz,
      dx_const_mul hU (1 / 2 : ℂ) (hdx.sub hIdy) hz,
      dy_const_mul hU (1 / 2 : ℂ) (hdx.sub hIdy) hz]
  dsimp only
  rw [dx_add hU hdx hIdy hz,
      dy_add hU hdx hIdy hz,
      dx_sub hU hdx hIdy hz,
      dy_sub hU hdx hIdy hz]
  dsimp only
  rw [dx_const_mul hU Complex.I hdy hz,
      dy_const_mul hU Complex.I hdy hz]
  dsimp only
  rw [hcomm]
  ring

/-! ### Iterated operators and linearity on `U` -/

private lemma iter_contDiffOn {U : Set ℂ} {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (hop : ∀ g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op g) U) :
    ∀ n g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op^[n] g) U
  | 0, _, hg => hg
  | n + 1, g, hg => by
    rw [Function.iterate_succ_apply']
    exact hop _ (iter_contDiffOn hop n g hg)

private lemma iter_congrOn {U : Set ℂ} {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (hop : ∀ g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op g₁) (op g₂) U) :
    ∀ n g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op^[n] g₁) (op^[n] g₂) U
  | 0, _, _, heq => heq
  | n + 1, g₁, g₂, heq => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
    exact hop _ _ (iter_congrOn hop n g₁ g₂ heq)

private lemma iter_zero {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (h0 : op 0 = 0) : ∀ n, op^[n] (0 : ℂ → ℂ) = 0
  | 0 => rfl
  | n + 1 => by rw [Function.iterate_succ_apply', iter_zero h0 n, h0]

private lemma iter_sub {U : Set ℂ} {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (hcd : ∀ g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op g) U)
    (hcg : ∀ g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op g₁) (op g₂) U)
    (hsub : ∀ g₁ g₂, ContDiffOn ℝ ∞ g₁ U → ContDiffOn ℝ ∞ g₂ U →
      Set.EqOn (op (fun z => g₁ z - g₂ z)) (fun z => op g₁ z - op g₂ z) U) :
    ∀ n g₁ g₂, ContDiffOn ℝ ∞ g₁ U → ContDiffOn ℝ ∞ g₂ U →
      Set.EqOn (op^[n] (fun z => g₁ z - g₂ z)) (fun z => op^[n] g₁ z - op^[n] g₂ z) U
  | 0, _, _, _, _ => fun _ _ => rfl
  | n + 1, g₁, g₂, h1, h2 => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply', Function.iterate_succ_apply']
    have ih := iter_sub hcd hcg hsub n g₁ g₂ h1 h2
    exact (hcg _ _ ih).trans (hsub _ _ (iter_contDiffOn hcd n g₁ h1) (iter_contDiffOn hcd n g₂ h2))

private lemma iter_add {U : Set ℂ} {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (hcd : ∀ g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op g) U)
    (hcg : ∀ g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op g₁) (op g₂) U)
    (hadd : ∀ g₁ g₂, ContDiffOn ℝ ∞ g₁ U → ContDiffOn ℝ ∞ g₂ U →
      Set.EqOn (op (fun z => g₁ z + g₂ z)) (fun z => op g₁ z + op g₂ z) U) :
    ∀ n g₁ g₂, ContDiffOn ℝ ∞ g₁ U → ContDiffOn ℝ ∞ g₂ U →
      Set.EqOn (op^[n] (fun z => g₁ z + g₂ z)) (fun z => op^[n] g₁ z + op^[n] g₂ z) U
  | 0, _, _, _, _ => fun _ _ => rfl
  | n + 1, g₁, g₂, h1, h2 => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply', Function.iterate_succ_apply']
    have ih := iter_add hcd hcg hadd n g₁ g₂ h1 h2
    exact (hcg _ _ ih).trans (hadd _ _ (iter_contDiffOn hcd n g₁ h1) (iter_contDiffOn hcd n g₂ h2))

private lemma iter_const_mul {U : Set ℂ} {op : (ℂ → ℂ) → (ℂ → ℂ)}
    (hcd : ∀ g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op g) U)
    (hcg : ∀ g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op g₁) (op g₂) U)
    (hmul : ∀ c g, ContDiffOn ℝ ∞ g U →
      Set.EqOn (op (fun z => c * g z)) (fun z => c * op g z) U) :
    ∀ n c g, ContDiffOn ℝ ∞ g U →
      Set.EqOn (op^[n] (fun z => c * g z)) (fun z => c * op^[n] g z) U
  | 0, _, _, _ => fun _ _ => rfl
  | n + 1, c, g, hg => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
    have ih := iter_const_mul hcd hcg hmul n c g hg
    exact (hcg _ _ ih).trans (hmul c _ (iter_contDiffOn hcd n g hg))

private lemma iter_comm_right {U : Set ℂ} {op₁ op₂ : (ℂ → ℂ) → (ℂ → ℂ)}
    (hcd₁ : ∀ g, ContDiffOn ℝ ∞ g U → ContDiffOn ℝ ∞ (op₁ g) U)
    (hcg₁ : ∀ g₁ g₂, Set.EqOn g₁ g₂ U → Set.EqOn (op₁ g₁) (op₁ g₂) U)
    (hcomm : ∀ g, ContDiffOn ℝ ∞ g U → Set.EqOn (op₁ (op₂ g)) (op₂ (op₁ g)) U) :
    ∀ n g, ContDiffOn ℝ ∞ g U → Set.EqOn (op₁^[n] (op₂ g)) (op₂ (op₁^[n] g)) U
  | 0, _, _ => fun _ _ => rfl
  | n + 1, g, hg => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
    have ih := iter_comm_right hcd₁ hcg₁ hcomm n g hg
    exact (hcg₁ _ _ ih).trans (hcomm _ (iter_contDiffOn hcd₁ n g hg))

private lemma dx_iter_dy_iter_eq_zero_of_dz_dzb {U : Set ℂ} (hU : IsOpen U) :
    ∀ M : ℕ, ∀ g : ℂ → ℂ, ContDiffOn ℝ ∞ g U →
      (∀ a b : ℕ, a + b = M → Set.EqOn (dz^[a] (dzb^[b] g)) 0 U) →
      ∀ p q : ℕ, p + q = M → Set.EqOn (dx^[p] (dy^[q] g)) 0 U
  | 0, g, _, hvan, p, q, hpq => by
    have hp : p = 0 := by omega
    have hq : q = 0 := by omega
    subst hp; subst hq
    exact hvan 0 0 rfl
  | M + 1, g, hg, hvan, p, q, hpq => by
    have hdz_van : ∀ a b, a + b = M → Set.EqOn (dz^[a] (dzb^[b] (dz g))) 0 U := by
      intro a b hab
      have hcomm := iter_comm_right (fun f => dzb_contDiffOn hU) (fun _ _ => dzb_congrOn hU)
        (fun f hf => (dz_dzb_eq_dzb_dz hU hf).symm) b g hg
      have h1 := iter_congrOn (fun _ _ => dz_congrOn hU) a _ _ hcomm
      have h2 : dz^[a] (dz (dzb^[b] g)) = dz^[a + 1] (dzb^[b] g) :=
        (Function.iterate_succ_apply dz a (dzb^[b] g)).symm
      rw [h2] at h1
      exact h1.trans (hvan (a + 1) b (by omega))
    have hdzb_van : ∀ a b, a + b = M → Set.EqOn (dz^[a] (dzb^[b] (dzb g))) 0 U := by
      intro a b hab
      have h2 : dzb^[b] (dzb g) = dzb^[b + 1] g := (Function.iterate_succ_apply dzb b g).symm
      rw [h2]
      exact hvan a (b + 1) (by omega)
    have hdz_cd := dz_contDiffOn hU hg
    have hdzb_cd := dzb_contDiffOn hU hg
    cases q with
    | zero =>
      cases p with
      | zero => omega
      | succ p' =>
        have h1 : dx^[p' + 1] (dy^[0] g) = dx^[p'] (dx g) := Function.iterate_succ_apply dx p' g
        rw [h1]
        have heq : Set.EqOn (dx g) (fun z => dz g z + dzb g z) U := fun z _ => dx_eq_dz_add_dzb g z
        have hstep1 := iter_congrOn (fun _ _ => dx_congrOn hU) p' _ _ heq
        have hstep2 := iter_add (fun f => dx_contDiffOn hU) (fun _ _ => dx_congrOn hU)
          (fun _ _ => dx_add hU) p' (dz g) (dzb g) hdz_cd hdzb_cd
        have hz1 := dx_iter_dy_iter_eq_zero_of_dz_dzb hU M (dz g) hdz_cd hdz_van p' 0 (by omega)
        have hz2 := dx_iter_dy_iter_eq_zero_of_dz_dzb hU M (dzb g) hdzb_cd hdzb_van p' 0 (by omega)
        intro z hz
        rw [hstep1 hz, hstep2 hz]
        dsimp only
        have hz1' : dx^[p'] (dz g) z = 0 := hz1 hz
        have hz2' : dx^[p'] (dzb g) z = 0 := hz2 hz
        rw [hz1', hz2']; simp
    | succ q' =>
      have h1 : dy^[q' + 1] g = dy^[q'] (dy g) := Function.iterate_succ_apply dy q' g
      rw [h1]
      have heq : Set.EqOn (dy g) (fun z => Complex.I * (dz g z - dzb g z)) U :=
        fun z _ => dy_eq_I_mul_dz_sub_dzb g z
      have hdy1 := iter_congrOn (fun _ _ => dy_congrOn hU) q' _ _ heq
      have hdy2 := iter_const_mul (fun _ hf => dy_contDiffOn hU hf) (fun _ _ => dy_congrOn hU)
        (fun c _ hf => dy_const_mul hU c hf) q' Complex.I (fun z => dz g z - dzb g z) (hdz_cd.sub hdzb_cd)
      have hdy3 := iter_sub (fun _ hf => dy_contDiffOn hU hf) (fun _ _ => dy_congrOn hU)
        (fun _ _ h1 h2 => dy_sub hU h1 h2) q' (dz g) (dzb g) hdz_cd hdzb_cd
      have hdy_comb : Set.EqOn (dy^[q'] (dy g))
          (fun z => Complex.I * (dy^[q'] (dz g) z - dy^[q'] (dzb g) z)) U := fun z hz => by
        rw [hdy1 hz, hdy2 hz]
        dsimp only
        rw [hdy3 hz]
      have hdx1 := iter_congrOn (fun _ _ => dx_congrOn hU) p _ _ hdy_comb
      have hdy_cd1 := iter_contDiffOn (fun _ hf => dy_contDiffOn hU hf) q' (dz g) hdz_cd
      have hdy_cd2 := iter_contDiffOn (fun _ hf => dy_contDiffOn hU hf) q' (dzb g) hdzb_cd
      have hdx2 := iter_const_mul (fun _ hf => dx_contDiffOn hU hf) (fun _ _ => dx_congrOn hU)
        (fun c _ hf => dx_const_mul hU c hf) p Complex.I _ (hdy_cd1.sub hdy_cd2)
      have hdx3 := iter_sub (fun _ hf => dx_contDiffOn hU hf) (fun _ _ => dx_congrOn hU)
        (fun _ _ h1 h2 => dx_sub hU h1 h2) p _ _ hdy_cd1 hdy_cd2
      have hz1 := dx_iter_dy_iter_eq_zero_of_dz_dzb hU M (dz g) hdz_cd hdz_van p q' (by omega)
      have hz2 := dx_iter_dy_iter_eq_zero_of_dz_dzb hU M (dzb g) hdzb_cd hdzb_van p q' (by omega)
      intro z hz
      rw [hdx1 hz, hdx2 hz]
      dsimp only
      rw [hdx3 hz]
      dsimp only
      rw [hz1 hz, hz2 hz]; simp

/-! ### Section 3: Free-flow derivative → Wirtinger PDE → Iterated annihilation -/

private lemma fderiv_apply_eI {g : ℂ → ℂ} {z : ℂ} (_hg : DifferentiableAt ℝ g z) (θ : ℝ) :
    fderiv ℝ g z (eI θ) = dz g z * eI θ + dzb g z * eI (-θ) := by
  have hdecomp : eI θ = (Real.cos θ) • (1 : ℂ) + (Real.sin θ) • Complex.I := by
    rw [eI_eq_cos_add_sin, Complex.real_smul, Complex.real_smul]; ring
  have hlin : fderiv ℝ g z (eI θ) = (Real.cos θ : ℂ) * dx g z + (Real.sin θ : ℂ) * dy g z := by
    conv_lhs => rw [hdecomp]
    rw [map_add, map_smul, map_smul, Complex.real_smul, Complex.real_smul]
    rfl
  rw [hlin, cos_eq_eI, sin_eq_eI]
  simp only [dz, dzb]
  have hI : Complex.I ≠ 0 := Complex.I_ne_zero
  have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
  field_simp [hI]
  linear_combination (dy g z * eI θ - dy g z * eI (-θ)) * hI2

private lemma mk_cos_sin_eq_eI (φ : ℝ) : (⟨Real.cos φ, Real.sin φ⟩ : ℂ) = eI φ := by
  rw [eI_eq_cos_add_sin]
  apply Complex.ext
  · simp only [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im]; ring
  · simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im]; ring

private lemma hasDerivAt_freeFlow_eI (β : ℝ) (hβ : 0 < β) (z : ℂ) (θ : ℝ) :
    HasDerivAt (fun t => (freeFlow β (z, eI θ) t).1) (eI θ) 0 := by
  have heq : (fun t => (freeFlow β (z, eI θ) t).1) =
      fun t => z + ((β⁻¹ : ℝ) : ℂ) * (Complex.I * eI θ - Complex.I * (eI (β * t) * eI θ)) := by
    ext t
    simp only [freeFlow, quarterTurn, rotate, Complex.real_smul, mk_cos_sin_eq_eI]
  rw [heq]
  have hlin : HasDerivAt (fun t : ℝ => Complex.I * ((β * t : ℝ) : ℂ)) (Complex.I * (β : ℂ)) 0 := by
    have h1 : HasDerivAt (fun t : ℝ => (β : ℂ) * (t : ℂ)) (β : ℂ) 0 := by
      simpa using (Complex.ofRealCLM.hasDerivAt (x := (0 : ℝ))).const_mul (β : ℂ)
    have h2 : (fun t : ℝ => Complex.I * ((β * t : ℝ) : ℂ)) =
        fun t : ℝ => Complex.I * ((β : ℂ) * (t : ℂ)) := by
      ext t; push_cast; rfl
    rw [h2]; simpa using h1.const_mul Complex.I
  have hexp : HasDerivAt (fun t => eI (β * t)) (Complex.I * (β : ℂ)) 0 := by
    simpa [eI] using hlin.cexp
  have hfull := (hasDerivAt_const (0 : ℝ) z).add
    (((hasDerivAt_const (0 : ℝ) (Complex.I * eI θ)).sub
      ((hexp.mul_const (eI θ)).const_mul Complex.I)).const_mul ((β⁻¹ : ℝ) : ℂ))
  convert hfull using 1
  have hβC : (β : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt hβ)
  have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
  push_cast
  calc eI θ = (β : ℂ)⁻¹ * (β : ℂ) * eI θ := by rw [inv_mul_cancel₀ hβC, one_mul]
    _ = 0 + (β : ℂ)⁻¹ * (0 - Complex.I * (Complex.I * (β : ℂ) * eI θ)) := by
        linear_combination (β : ℂ)⁻¹ * (β : ℂ) * eI θ * hI2

private lemma freeFlow_snd_eI (β θ t : ℝ) (z : ℂ) :
    (freeFlow β (z, eI θ) t).2 = eI (θ + β * t) := by
  simp only [freeFlow, rotate]
  have h1 : (⟨Real.cos (β * t), Real.sin (β * t)⟩ : ℂ) = eI (β * t) := by
    rw [eI_eq_cos_add_sin]
    apply Complex.ext
    · simp only [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im,
        Complex.I_re, Complex.I_im]; ring
    · simp only [Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
        Complex.I_re, Complex.I_im]; ring
  rw [h1, ← eI_add, add_comm]

private lemma hasDerivAt_fourier_sum_along_freeFlow
    (β : ℝ) (hβ : 0 < β) {U : Set ℂ} (hU : IsOpen U) (N : ℕ)
    (f : ℤ → ℂ → ℂ) (hf_cd : ∀ k, ContDiffOn ℝ ∞ (f k) U)
    (hf_van : ∀ k : ℤ, (N : ℤ) < |k| → ∀ z, f k z = 0)
    (z : ℂ) (hz : z ∈ U) (θ : ℝ) :
    HasDerivAt
      (fun t => ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
        f k (freeFlow β (z, eI θ) t).1 * eI ((k : ℝ) * (θ + β * t)))
      (∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ),
        (dz (f (m - 1)) z + Complex.I * (β : ℂ) * (m : ℂ) * f m z + dzb (f (m + 1)) z) *
          eI ((m : ℝ) * θ)) 0 := by
  have hγ : HasDerivAt (fun t => (freeFlow β (z, eI θ) t).1) (eI θ) 0 :=
    hasDerivAt_freeFlow_eI β hβ z θ
  have hγ0 : (freeFlow β (z, eI θ) 0).1 = z := by
    simp only [freeFlow, quarterTurn, rotate, mk_cos_sin_eq_eI, mul_zero, eI_zero, one_mul,
      sub_self, smul_zero, add_zero]
  have hterm : ∀ k ∈ Finset.Icc (-(N : ℤ)) N,
      HasDerivAt (fun t => f k (freeFlow β (z, eI θ) t).1 * eI ((k : ℝ) * (θ + β * t)))
        ((dz (f k) z * eI θ + dzb (f k) z * eI (-θ)) * eI ((k : ℝ) * θ) +
          f k z * (Complex.I * (k : ℂ) * (β : ℂ) * eI ((k : ℝ) * θ))) 0 := by
    intro k _
    have hfk_diff : DifferentiableAt ℝ (f k) z :=
      ((hf_cd k).contDiffAt (hU.mem_nhds hz)).differentiableAt (by simp)
    have h1 : HasDerivAt (fun t => f k (freeFlow β (z, eI θ) t).1) (fderiv ℝ (f k) z (eI θ)) 0 := by
      have hfk' : HasFDerivAt (f k) (fderiv ℝ (f k) z) ((freeFlow β (z, eI θ) 0).1) :=
        hγ0.symm ▸ hfk_diff.hasFDerivAt
      exact hfk'.comp_hasDerivAt (0 : ℝ) hγ
    rw [fderiv_apply_eI hfk_diff θ] at h1
    have h2 : HasDerivAt (fun t : ℝ => eI ((k : ℝ) * (θ + β * t)))
        (Complex.I * (k : ℂ) * (β : ℂ) * eI ((k : ℝ) * θ)) 0 := by
      have harg : HasDerivAt (fun t : ℝ => Complex.I * (((k : ℝ) * (θ + β * t) : ℝ) : ℂ))
          (Complex.I * (k : ℂ) * (β : ℂ)) 0 := by
        have hlin0 : HasDerivAt (fun t : ℝ => (β : ℂ) * (t : ℂ)) (β : ℂ) 0 := by
          simpa using (Complex.ofRealCLM.hasDerivAt (x := (0 : ℝ))).const_mul (β : ℂ)
        have hlin : HasDerivAt (fun t : ℝ => (θ : ℂ) + (β : ℂ) * (t : ℂ)) (β : ℂ) 0 := by
          simpa using hlin0.const_add (θ : ℂ)
        have heq : (fun t : ℝ => Complex.I * (((k : ℝ) * (θ + β * t) : ℝ) : ℂ)) =
            fun t : ℝ => (Complex.I * (k : ℂ)) * ((θ : ℂ) + (β : ℂ) * (t : ℂ)) := by
          ext t; push_cast; ring
        rw [heq]
        simpa [mul_assoc] using hlin.const_mul (Complex.I * (k : ℂ))
      have h0e : Complex.exp (Complex.I * (((k : ℝ) * (θ + β * 0) : ℝ) : ℂ)) = eI ((k : ℝ) * θ) := by
        simp [eI]
      have hcexp : HasDerivAt (fun t : ℝ => eI ((k : ℝ) * (θ + β * t)))
          (Complex.exp (Complex.I * (((k : ℝ) * (θ + β * 0) : ℝ) : ℂ)) * (Complex.I * (k : ℂ) * (β : ℂ))) 0 :=
        harg.cexp
      convert hcexp using 1
      rw [h0e]; ring
    have hmul := h1.mul h2
    convert hmul using 1
    simp [hγ0]
  have hsum := HasDerivAt.fun_sum hterm
  convert hsum using 1
  -- Reindex the three sums on the RHS
  have hdz_van : ∀ k : ℤ, (N : ℤ) < |k| → dz (f k) z = 0 := by
    intro k hk
    have heq : Set.EqOn (f k) 0 U := fun y _ => hf_van k hk y
    simpa [dz_zero] using dz_congrOn hU heq hz
  have hdzb_van : ∀ k : ℤ, (N : ℤ) < |k| → dzb (f k) z = 0 := by
    intro k hk
    have heq : Set.EqOn (f k) 0 U := fun y _ => hf_van k hk y
    simpa [dzb_zero] using dzb_congrOn hU heq hz
  have hsplit : ∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ),
      (dz (f (m - 1)) z + Complex.I * (β : ℂ) * (m : ℂ) * f m z + dzb (f (m + 1)) z) *
        eI ((m : ℝ) * θ) =
      (∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ), dz (f (m - 1)) z * eI ((m : ℝ) * θ)) +
      (∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ),
        Complex.I * (β : ℂ) * (m : ℂ) * f m z * eI ((m : ℝ) * θ)) +
      (∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ), dzb (f (m + 1)) z * eI ((m : ℝ) * θ)) := by
    simp only [add_mul, Finset.sum_add_distrib]
  rw [hsplit]
  rw [← sum_Icc_mul_eI_pos N (fun k => dz (f k) z) θ hdz_van,
      ← sum_Icc_mul_eI_neg N (fun k => dzb (f k) z) θ hdzb_van]
  have hmid : ∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ),
      Complex.I * (β : ℂ) * (m : ℂ) * f m z * eI ((m : ℝ) * θ) =
      ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
        Complex.I * (β : ℂ) * (k : ℂ) * f k z * eI ((k : ℝ) * θ) := by
    symm
    refine Finset.sum_subset (fun k hk => by simp only [Finset.mem_Icc] at hk ⊢; omega) ?_
    intro k hk hnot
    simp only [Finset.mem_Icc] at hk hnot
    have hgt : (N : ℤ) < |k| := by rw [lt_abs]; omega
    simp [hf_van k hgt z]
  rw [hmid, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun k _ => ?_
  ring

/-! ### Section 4: Polynomiality on connected open `U ⊆ ℂ` by induction on `M` -/

private def evalXY (M : ℕ) (c : ℕ → ℕ → ℂ) (z : ℂ) : ℂ :=
  ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
    c p q * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q

private lemma evalXY_contDiff (M : ℕ) (c : ℕ → ℕ → ℂ) : ContDiff ℝ ∞ (evalXY M c) := by
  unfold evalXY
  refine ContDiff.sum fun p _ => ContDiff.sum fun q _ => ?_
  have hre : ContDiff ℝ ∞ (fun z : ℂ => (z.re : ℂ)) :=
    Complex.ofRealCLM.contDiff.comp Complex.reCLM.contDiff
  have him : ContDiff ℝ ∞ (fun z : ℂ => (z.im : ℂ)) :=
    Complex.ofRealCLM.contDiff.comp Complex.imCLM.contDiff
  exact (contDiff_const.mul (hre.pow p)).mul (him.pow q)

private lemma hasFDerivAt_re_pow : ∀ (p : ℕ) (z : ℂ),
    HasFDerivAt (fun w : ℂ => (w.re : ℂ) ^ p)
      ((ContinuousLinearMap.mul ℝ ℂ (if p = 0 then 0 else ((p : ℂ) * (z.re : ℂ) ^ (p - 1)))).comp
        (Complex.ofRealCLM.comp Complex.reCLM)) z
  | 0, z => by
    have h0 : ((ContinuousLinearMap.mul ℝ ℂ (0 : ℂ)).comp (Complex.ofRealCLM.comp Complex.reCLM)) = 0 := by
      ext w; simp
    simpa [h0] using hasFDerivAt_const (1 : ℂ) z
  | p + 1, z => by
    have ih := hasFDerivAt_re_pow p z
    have h1 : HasFDerivAt (fun w : ℂ => (w.re : ℂ)) (Complex.ofRealCLM.comp Complex.reCLM) z :=
      (Complex.ofRealCLM.comp Complex.reCLM).hasFDerivAt
    have hmul := ih.mul h1
    have hfun : (fun w : ℂ => (w.re : ℂ) ^ (p + 1)) = (fun w : ℂ => (w.re : ℂ) ^ p * (w.re : ℂ)) := by
      ext w; rw [pow_succ]
    rw [hfun]
    convert hmul using 1
    ext w
    cases p with
    | zero => simp
    | succ p' =>
      simp only [Nat.succ_ne_zero, ↓reduceIte, Nat.add_sub_cancel, ContinuousLinearMap.comp_apply,
        ContinuousLinearMap.mul_apply', Complex.ofRealCLM_apply, Complex.reCLM_apply,
        ContinuousLinearMap.add_apply, ContinuousLinearMap.smul_apply, smul_eq_mul,
        Nat.cast_add, Nat.cast_one]
      ring

private lemma hasFDerivAt_im_pow : ∀ (q : ℕ) (z : ℂ),
    HasFDerivAt (fun w : ℂ => (w.im : ℂ) ^ q)
      ((ContinuousLinearMap.mul ℝ ℂ (if q = 0 then 0 else ((q : ℂ) * (z.im : ℂ) ^ (q - 1)))).comp
        (Complex.ofRealCLM.comp Complex.imCLM)) z
  | 0, z => by
    have h0 : ((ContinuousLinearMap.mul ℝ ℂ (0 : ℂ)).comp (Complex.ofRealCLM.comp Complex.imCLM)) = 0 := by
      ext w; simp
    simpa [h0] using hasFDerivAt_const (1 : ℂ) z
  | q + 1, z => by
    have ih := hasFDerivAt_im_pow q z
    have h1 : HasFDerivAt (fun w : ℂ => (w.im : ℂ)) (Complex.ofRealCLM.comp Complex.imCLM) z :=
      (Complex.ofRealCLM.comp Complex.imCLM).hasFDerivAt
    have hmul := ih.mul h1
    have hfun : (fun w : ℂ => (w.im : ℂ) ^ (q + 1)) = (fun w : ℂ => (w.im : ℂ) ^ q * (w.im : ℂ)) := by
      ext w; rw [pow_succ]
    rw [hfun]
    convert hmul using 1
    ext w
    cases q with
    | zero => simp
    | succ q' =>
      simp only [Nat.succ_ne_zero, ↓reduceIte, Nat.add_sub_cancel, ContinuousLinearMap.comp_apply,
        ContinuousLinearMap.mul_apply', Complex.ofRealCLM_apply, Complex.imCLM_apply,
        ContinuousLinearMap.add_apply, ContinuousLinearMap.smul_apply, smul_eq_mul,
        Nat.cast_add, Nat.cast_one]
      ring

private lemma dx_evalXY (M : ℕ) (c : ℕ → ℕ → ℂ) (z : ℂ) :
    dx (evalXY M c) z =
      ∑ p ∈ Finset.range M, ∑ q ∈ Finset.range (M + 1),
        ((p + 1 : ℕ) : ℂ) * c (p + 1) q * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q := by
  have hderiv : ∀ p q : ℕ,
      dx (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z =
        (if p = 0 then 0 else ((p : ℂ) * c p q * (z.re : ℂ) ^ (p - 1) * (z.im : ℂ) ^ q)) := by
    intro p q
    have hre := hasFDerivAt_re_pow p z
    have him := hasFDerivAt_im_pow q z
    have hc : HasFDerivAt (fun w : ℂ => c p q * (w.re : ℂ) ^ p)
        ((ContinuousLinearMap.mul ℝ ℂ (c p q)).comp
          ((ContinuousLinearMap.mul ℝ ℂ (if p = 0 then 0 else ((p : ℂ) * (z.re : ℂ) ^ (p - 1)))).comp
            (Complex.ofRealCLM.comp Complex.reCLM))) z :=
      (ContinuousLinearMap.mul ℝ ℂ (c p q)).hasFDerivAt.comp z hre
    have h1 : HasFDerivAt (fun w : ℂ => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) _ z := hc.mul him
    rw [dx, h1.fderiv]
    simp only [add_apply, smul_apply, smul_eq_mul,
      ContinuousLinearMap.comp_apply, ContinuousLinearMap.mul_apply', Complex.reCLM_apply,
      Complex.imCLM_apply, Complex.one_re, Complex.one_im, Complex.ofRealCLM_apply,
      Complex.ofReal_one, Complex.ofReal_zero]
    split_ifs <;> ring
  have hsum : HasFDerivAt (evalXY M c)
      (∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
        fderiv ℝ (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z) z := by
    unfold evalXY
    refine HasFDerivAt.fun_sum fun p _ => HasFDerivAt.fun_sum fun q _ => ?_
    exact (((ContinuousLinearMap.mul ℝ ℂ (c p q)).hasFDerivAt.comp z (hasFDerivAt_re_pow p z)).mul
      (hasFDerivAt_im_pow q z)).differentiableAt.hasFDerivAt
  rw [dx, hsum.fderiv]
  simp only [FunLike.coe_sum, Finset.sum_apply]
  simp_rw [show ∀ p q, fderiv ℝ (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z 1 =
      dx (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z from fun _ _ => rfl, hderiv]
  rw [Finset.sum_range_succ']
  simp

private lemma dy_evalXY (M : ℕ) (c : ℕ → ℕ → ℂ) (z : ℂ) :
    dy (evalXY M c) z =
      ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range M,
        ((q + 1 : ℕ) : ℂ) * c p (q + 1) * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q := by
  have hderiv : ∀ p q : ℕ,
      dy (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z =
        (if q = 0 then 0 else ((q : ℂ) * c p q * (z.re : ℂ) ^ p * (z.im : ℂ) ^ (q - 1))) := by
    intro p q
    have hre := hasFDerivAt_re_pow p z
    have him := hasFDerivAt_im_pow q z
    have hc : HasFDerivAt (fun w : ℂ => c p q * (w.re : ℂ) ^ p)
        ((ContinuousLinearMap.mul ℝ ℂ (c p q)).comp
          ((ContinuousLinearMap.mul ℝ ℂ (if p = 0 then 0 else ((p : ℂ) * (z.re : ℂ) ^ (p - 1)))).comp
            (Complex.ofRealCLM.comp Complex.reCLM))) z :=
      (ContinuousLinearMap.mul ℝ ℂ (c p q)).hasFDerivAt.comp z hre
    have h1 : HasFDerivAt (fun w : ℂ => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) _ z := hc.mul him
    rw [dy, h1.fderiv]
    simp only [add_apply, smul_apply, smul_eq_mul,
      ContinuousLinearMap.comp_apply, ContinuousLinearMap.mul_apply', Complex.reCLM_apply,
      Complex.imCLM_apply, Complex.I_re, Complex.I_im, Complex.ofRealCLM_apply,
      Complex.ofReal_one, Complex.ofReal_zero]
    split_ifs <;> ring
  have hsum : HasFDerivAt (evalXY M c)
      (∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
        fderiv ℝ (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z) z := by
    unfold evalXY
    refine HasFDerivAt.fun_sum fun p _ => HasFDerivAt.fun_sum fun q _ => ?_
    exact (((ContinuousLinearMap.mul ℝ ℂ (c p q)).hasFDerivAt.comp z (hasFDerivAt_re_pow p z)).mul
      (hasFDerivAt_im_pow q z)).differentiableAt.hasFDerivAt
  rw [dy, hsum.fderiv]
  simp only [FunLike.coe_sum, Finset.sum_apply]
  simp_rw [show ∀ p q, fderiv ℝ (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z Complex.I =
      dy (fun w => c p q * (w.re : ℂ) ^ p * (w.im : ℂ) ^ q) z from fun _ _ => rfl, hderiv]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [Finset.sum_range_succ']
  simp

private lemma poly_eq_zero_of_eval_Ioo_eq_zero (M : ℕ) (d : ℕ → ℂ)
    {a b : ℝ} (hab : a < b)
    (hzero : ∀ x ∈ Set.Ioo a b, ∑ k ∈ Finset.range (M + 1), d k * (x : ℂ) ^ k = 0) :
    ∀ k ≤ M, d k = 0 := by
  let P : Polynomial ℂ := ∑ k ∈ Finset.range (M + 1), Polynomial.C (d k) * Polynomial.X ^ k
  have hP0 : P = 0 := by
    by_contra hPne
    have hinf : ((Complex.ofReal : ℝ → ℂ) '' Set.Ioo a b).Infinite :=
      (Set.Ioo_infinite hab).image Complex.ofReal_injective.injOn
    have hsub : (Complex.ofReal : ℝ → ℂ) '' Set.Ioo a b ⊆ (P.roots.toFinset : Set ℂ) := by
      rintro _ ⟨x, hx, rfl⟩
      simp only [Finset.mem_coe, Multiset.mem_toFinset, Polynomial.mem_roots hPne, Polynomial.IsRoot]
      simp only [P, Polynomial.eval_finsetSum, Polynomial.eval_mul, Polynomial.eval_C,
        Polynomial.eval_pow, Polynomial.eval_X]
      exact hzero x hx
    exact hinf ((Finset.finite_toSet _).subset hsub)
  intro k hk
  have hc : P.coeff k = 0 := by rw [hP0, Polynomial.coeff_zero]
  simp only [P, Polynomial.finsetSum_coeff, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow] at hc
  rw [Finset.sum_eq_single k] at hc
  · simpa using hc
  · intro b _ hbk; simp [Ne.symm hbk]
  · intro hnot; exact (hnot (Finset.mem_range.mpr (Nat.lt_succ_of_le hk))).elim

private lemma evalXY_coeff_eq_zero_of_eq_zero_on_open {V : Set ℂ} (hV : IsOpen V)
    (hVne : V.Nonempty) (M : ℕ) (c : ℕ → ℕ → ℂ)
    (hzero : ∀ z ∈ V, evalXY M c z = 0) :
    ∀ p ≤ M, ∀ q ≤ M, c p q = 0 := by
  obtain ⟨z₀, hz₀⟩ := hVne
  obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.mp hV z₀ hz₀
  have hbox : ∀ x ∈ Set.Ioo (z₀.re - r / 2) (z₀.re + r / 2),
      ∀ y ∈ Set.Ioo (z₀.im - r / 2) (z₀.im + r / 2), (⟨x, y⟩ : ℂ) ∈ V := by
    intro x hx y hy
    apply hball
    rw [Metric.mem_ball, dist_eq_norm]
    have h1 : |x - z₀.re| < r / 2 := abs_lt.mpr ⟨by linarith [hx.1], by linarith [hx.2]⟩
    have h2 : |y - z₀.im| < r / 2 := abs_lt.mpr ⟨by linarith [hy.1], by linarith [hy.2]⟩
    have hsq : ‖(⟨x, y⟩ : ℂ) - z₀‖ ^ 2 < r ^ 2 := by
      rw [← Complex.normSq_eq_norm_sq]
      simp only [Complex.normSq_apply, Complex.sub_re, Complex.sub_im]
      have ha : (x - z₀.re) ^ 2 < (r / 2) ^ 2 := by nlinarith [abs_lt.mp h1]
      have hb : (y - z₀.im) ^ 2 < (r / 2) ^ 2 := by nlinarith [abs_lt.mp h2]
      nlinarith
    nlinarith [norm_nonneg ((⟨x, y⟩ : ℂ) - z₀)]
  have hinner : ∀ y ∈ Set.Ioo (z₀.im - r / 2) (z₀.im + r / 2),
      ∀ p ≤ M, ∑ q ∈ Finset.range (M + 1), c p q * (y : ℂ) ^ q = 0 := by
    intro y hy
    refine poly_eq_zero_of_eval_Ioo_eq_zero M
      (fun p => ∑ q ∈ Finset.range (M + 1), c p q * (y : ℂ) ^ q)
      (a := z₀.re - r / 2) (b := z₀.re + r / 2) (by linarith) ?_
    intro x hx
    have h0 := hzero ⟨x, y⟩ (hbox x hx y hy)
    simp only [evalXY] at h0
    convert h0 using 1
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun q _ => ?_
    ring
  intro p hp
  exact poly_eq_zero_of_eval_Ioo_eq_zero M (fun q => c p q) (by linarith)
    (fun y hy => hinner y hy p hp)

private lemma isConst_of_dx_dy_eq_zero {U : Set ℂ} (hU : IsOpen U) (hUconn : IsConnected U)
    {g : ℂ → ℂ} (hg : ContDiffOn ℝ ∞ g U)
    (hdx : Set.EqOn (dx g) 0 U) (hdy : Set.EqOn (dy g) 0 U) :
    ∃ c : ℂ, ∀ z ∈ U, g z = c := by
  have hfd0 : ∀ z ∈ U, fderiv ℝ g z = 0 := by
    intro z hz
    ext w
    have hw : w = w.re • (1 : ℂ) + w.im • Complex.I := by
      apply Complex.ext <;> simp [Complex.real_smul]
    conv_lhs => rw [hw]
    rw [map_add, map_smul, map_smul]
    change w.re • dx g z + w.im • dy g z = 0
    rw [hdx hz, hdy hz]; simp
  obtain ⟨z₀, hz₀⟩ := hUconn.nonempty
  let S : Set ℂ := {z ∈ U | g z = g z₀}
  let T : Set ℂ := {z ∈ U | g z ≠ g z₀}
  have hS_open : IsOpen S := by
    rw [isOpen_iff_mem_nhds]
    intro z hz
    obtain ⟨r, hr, hball⟩ := Metric.isOpen_iff.mp hU z hz.1
    refine Filter.mem_of_superset (Metric.ball_mem_nhds z hr) fun y hy => ⟨hball hy, ?_⟩
    have hdiff : DifferentiableOn ℝ g (Metric.ball z r) :=
      (hg.mono hball).differentiableOn (by simp)
    have hfd_w : ∀ w ∈ Metric.ball z r, fderivWithin ℝ g (Metric.ball z r) w = 0 := by
      intro w hw
      rw [fderivWithin_of_isOpen Metric.isOpen_ball hw]
      exact hfd0 w (hball hw)
    have hconst := (convex_ball z r).is_const_of_fderivWithin_eq_zero hdiff hfd_w
      (Metric.mem_ball_self hr) hy
    rw [← hconst, hz.2]
  have hT_open : IsOpen T := by
    have hcont : ContinuousOn g U := hg.continuousOn
    exact hcont.isOpen_inter_preimage hU isOpen_ne
  have hcov : U ⊆ S ∪ T := fun z hz => by
    by_cases h : g z = g z₀
    · exact Or.inl ⟨hz, h⟩
    · exact Or.inr ⟨hz, h⟩
  have hdisj : Disjoint S T := Set.disjoint_left.mpr fun _ h1 h2 => h2.2 h1.2
  have hsub := hUconn.isPreconnected.subset_left_of_subset_union hS_open hT_open hdisj hcov
    ⟨z₀, hz₀, hz₀, rfl⟩
  exact ⟨g z₀, fun z hz => (hsub hz).2⟩

private lemma exists_evalXY_of_iter_dx_dy_eq_zero {U : Set ℂ} (hU : IsOpen U)
    (hUconn : IsConnected U) :
    ∀ M : ℕ, ∀ g : ℂ → ℂ, ContDiffOn ℝ ∞ g U →
      (∀ p q : ℕ, p + q = M + 1 → Set.EqOn (dx^[p] (dy^[q] g)) 0 U) →
      ∃ c : ℕ → ℕ → ℂ, (∀ p q, M < p + q → c p q = 0) ∧ Set.EqOn g (evalXY M c) U
  | 0, g, hg, hvan => by
    have hdx : Set.EqOn (dx g) 0 U := hvan 1 0 rfl
    have hdy : Set.EqOn (dy g) 0 U := hvan 0 1 rfl
    obtain ⟨c₀, hc₀⟩ := isConst_of_dx_dy_eq_zero hU hUconn hg hdx hdy
    refine ⟨fun p q => if p = 0 ∧ q = 0 then c₀ else 0, ?_, ?_⟩
    · intro p q hpq
      have : ¬ (p = 0 ∧ q = 0) := by omega
      simp [this]
    · intro z hz
      simp [evalXY, hc₀ z hz]
  | M + 1, g, hg, hvan => by
    have hdx_cd := dx_contDiffOn hU hg
    have hdy_cd := dy_contDiffOn hU hg
    have hdx_van : ∀ p q, p + q = M + 1 → Set.EqOn (dx^[p] (dy^[q] (dx g))) 0 U := by
      intro p q hpq
      have hcomm := iter_comm_right (op₁ := dy) (op₂ := dx)
        (fun _ hf => dy_contDiffOn hU hf) (fun _ _ => dy_congrOn hU)
        (fun _ hf => dy_dx_eq_dx_dy hU hf) q g hg
      have h1 := iter_congrOn (fun _ _ => dx_congrOn hU) p _ _ hcomm
      have h2 : dx^[p] (dx (dy^[q] g)) = dx^[p + 1] (dy^[q] g) :=
        (Function.iterate_succ_apply dx p (dy^[q] g)).symm
      rw [h2] at h1
      exact h1.trans (hvan (p + 1) q (by omega))
    have hdy_van : ∀ p q, p + q = M + 1 → Set.EqOn (dx^[p] (dy^[q] (dy g))) 0 U := by
      intro p q hpq
      have h2 : dy^[q] (dy g) = dy^[q + 1] g := (Function.iterate_succ_apply dy q g).symm
      rw [h2]
      exact hvan p (q + 1) (by omega)
    obtain ⟨α, hα_deg, hα_eq⟩ := exists_evalXY_of_iter_dx_dy_eq_zero hU hUconn M (dx g) hdx_cd hdx_van
    obtain ⟨β, hβ_deg, hβ_eq⟩ := exists_evalXY_of_iter_dx_dy_eq_zero hU hUconn M (dy g) hdy_cd hdy_van
    -- Compatibility from dy (dx g) = dx (dy g) on U
    have hcompat : ∀ p q : ℕ,
        ((q + 1 : ℕ) : ℂ) * α p (q + 1) = ((p + 1 : ℕ) : ℂ) * β (p + 1) q := by
      let diffC : ℕ → ℕ → ℂ := fun p q =>
        ((q + 1 : ℕ) : ℂ) * α p (q + 1) - ((p + 1 : ℕ) : ℂ) * β (p + 1) q
      have hzero : ∀ z ∈ U, evalXY M diffC z = 0 := by
        intro z hz
        have hcomm := dy_dx_eq_dx_dy hU hg hz
        have h1 : dy (dx g) z = dy (evalXY M α) z := dy_congrOn hU hα_eq hz
        have h2 : dx (dy g) z = dx (evalXY M β) z := dx_congrOn hU hβ_eq hz
        rw [h1, h2, dy_evalXY, dx_evalXY] at hcomm
        have hLHS : ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range M,
            ((q + 1 : ℕ) : ℂ) * α p (q + 1) * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q =
            ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
              ((q + 1 : ℕ) : ℂ) * α p (q + 1) * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q := by
          refine Finset.sum_congr rfl fun p _ => ?_
          rw [Finset.sum_range_succ]
          have h0 : α p (M + 1) = 0 := hα_deg p (M + 1) (by omega)
          simp [h0]
        have hRHS : ∑ p ∈ Finset.range M, ∑ q ∈ Finset.range (M + 1),
            ((p + 1 : ℕ) : ℂ) * β (p + 1) q * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q =
            ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
              ((p + 1 : ℕ) : ℂ) * β (p + 1) q * (z.re : ℂ) ^ p * (z.im : ℂ) ^ q := by
          rw [Finset.sum_range_succ]
          have h0 : ∑ q ∈ Finset.range (M + 1),
              ((M + 1 : ℕ) : ℂ) * β (M + 1) q * (z.re : ℂ) ^ M * (z.im : ℂ) ^ q = 0 := by
            refine Finset.sum_eq_zero fun q _ => ?_
            simp [hβ_deg (M + 1) q (by omega)]
          rw [h0, add_zero]
        rw [hLHS, hRHS] at hcomm
        simp only [evalXY, diffC, sub_mul, Finset.sum_sub_distrib]
        exact sub_eq_zero.mpr hcomm
      have hcoeff := evalXY_coeff_eq_zero_of_eq_zero_on_open hU hUconn.nonempty M diffC hzero
      intro p q
      by_cases hle : p ≤ M ∧ q ≤ M
      · exact sub_eq_zero.mp (hcoeff p hle.1 q hle.2)
      · have h1 : α p (q + 1) = 0 := hα_deg p (q + 1) (by omega)
        have h2 : β (p + 1) q = 0 := hβ_deg (p + 1) q (by omega)
        simp [h1, h2]
    -- Explicit antiderivative polynomial H
    let c₀ : ℕ → ℕ → ℂ := fun p q =>
      match p, q with
      | 0, 0 => 0
      | p' + 1, q => α p' q / ((p' + 1 : ℕ) : ℂ)
      | 0, q' + 1 => β 0 q' / ((q' + 1 : ℕ) : ℂ)
    have hc₀_deg : ∀ p q, M + 1 < p + q → c₀ p q = 0 := by
      intro p q hpq
      cases p with
      | zero =>
        cases q with
        | zero => omega
        | succ q' => simp [c₀, hβ_deg 0 q' (by omega)]
      | succ p' =>
        simp [c₀, hα_deg p' q (by omega)]
    have hH_dx : ∀ z, dx (evalXY (M + 1) c₀) z = evalXY M α z := by
      intro z
      rw [dx_evalXY]
      unfold evalXY
      refine Finset.sum_congr rfl fun p _ => ?_
      rw [Finset.sum_range_succ]
      have hlast : ((p + 1 : ℕ) : ℂ) * c₀ (p + 1) (M + 1) * (z.re : ℂ) ^ p * (z.im : ℂ) ^ (M + 1) = 0 := by
        simp [hc₀_deg (p + 1) (M + 1) (by omega)]
      rw [hlast, add_zero]
      refine Finset.sum_congr rfl fun q _ => ?_
      have hne : ((p + 1 : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero p)
      simp only [c₀, mul_div_cancel₀ _ hne]
    have hH_dy : ∀ z, dy (evalXY (M + 1) c₀) z = evalXY M β z := by
      intro z
      rw [dy_evalXY]
      unfold evalXY
      rw [Finset.sum_range_succ]
      have hlast : ∑ q ∈ Finset.range (M + 1),
          ((q + 1 : ℕ) : ℂ) * c₀ (M + 1) (q + 1) * (z.re : ℂ) ^ (M + 1) * (z.im : ℂ) ^ q = 0 := by
        refine Finset.sum_eq_zero fun q _ => ?_
        simp [hc₀_deg (M + 1) (q + 1) (by omega)]
      rw [hlast, add_zero]
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      cases p with
      | zero =>
        have hne : ((q + 1 : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero q)
        simp only [c₀, mul_div_cancel₀ _ hne]
      | succ p' =>
        have hne : ((p' + 1 : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero p')
        simp only [c₀]
        have hcc := hcompat p' q
        have hmul : ((q + 1 : ℕ) : ℂ) * (α p' (q + 1) / ((p' + 1 : ℕ) : ℂ)) = β (p' + 1) q := by
          rw [mul_div_assoc', hcc, mul_div_cancel_left₀ _ hne]
        rw [hmul]
    -- g - evalXY (M + 1) c₀ has zero dx and dy on U, hence is constant
    have hdiff_cd : ContDiffOn ℝ ∞ (fun z => g z - evalXY (M + 1) c₀ z) U :=
      hg.sub (evalXY_contDiff (M + 1) c₀).contDiffOn
    have hdiff_dx : Set.EqOn (dx (fun z => g z - evalXY (M + 1) c₀ z)) 0 U := fun z hz => by
      rw [dx_sub hU hg (evalXY_contDiff (M + 1) c₀).contDiffOn hz]
      dsimp only
      rw [hα_eq hz, hH_dx z, sub_self]; rfl
    have hdiff_dy : Set.EqOn (dy (fun z => g z - evalXY (M + 1) c₀ z)) 0 U := fun z hz => by
      rw [dy_sub hU hg (evalXY_contDiff (M + 1) c₀).contDiffOn hz]
      dsimp only
      rw [hβ_eq hz, hH_dy z, sub_self]; rfl
    obtain ⟨K, hK⟩ := isConst_of_dx_dy_eq_zero hU hUconn hdiff_cd hdiff_dx hdiff_dy
    let c : ℕ → ℕ → ℂ := fun p q => if p = 0 ∧ q = 0 then K else c₀ p q
    refine ⟨c, ?_, ?_⟩
    · intro p q hpq
      have hne : ¬ (p = 0 ∧ q = 0) := by omega
      simp only [c, hne, ↓reduceIte]
      exact hc₀_deg p q hpq
    · intro z hz
      have hK_eq := hK z hz
      have heval_eq : evalXY (M + 1) c z = K + evalXY (M + 1) c₀ z := by
        have hdiff : evalXY (M + 1) c z - evalXY (M + 1) c₀ z = K := by
          simp only [evalXY, ← Finset.sum_sub_distrib]
          rw [Finset.sum_eq_single 0]
          · rw [Finset.sum_eq_single 0]
            · simp [c, c₀]
            · intro q _ hq; simp [c, hq]
            · intro h; exact (h (Finset.mem_range.mpr (Nat.succ_pos _))).elim
          · intro p _ hp
            refine Finset.sum_eq_zero fun q _ => ?_
            simp [c, hp]
          · intro h; exact (h (Finset.mem_range.mpr (Nat.succ_pos _))).elim
        exact eq_add_of_sub_eq hdiff
      rw [heval_eq]
      exact eq_add_of_sub_eq hK_eq

/-! ### Section 5: Convert `(x, y)` to `(z, z̄)`, change to Larmor center, and finish -/

private def evalZZb (M : ℕ) (A : ℕ → ℕ → ℂ) (z : ℂ) : ℂ :=
  ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
    A p q * z ^ p * (starRingEnd ℂ z) ^ q

private lemma re_pow_mul_im_pow_as_ZZb (a b M : ℕ) (hab : a + b ≤ M) :
    ∃ A : ℕ → ℕ → ℂ, ∀ z : ℂ, (z.re : ℂ) ^ a * (z.im : ℂ) ^ b = evalZZb M A z := by
  have hre : ∀ z : ℂ, (z.re : ℂ) = (1 / 2 : ℂ) * z + (1 / 2 : ℂ) * starRingEnd ℂ z := fun z => by
    apply Complex.ext <;> simp <;> ring
  have him : ∀ z : ℂ, (z.im : ℂ) = (1 / (2 * Complex.I)) * z + (-1 / (2 * Complex.I)) * starRingEnd ℂ z := fun z => by
    have hinv : (2 * Complex.I)⁻¹ = -(1 / 2 : ℂ) * Complex.I := by
      symm
      apply eq_inv_of_mul_eq_one_right
      have hI2 : Complex.I * Complex.I = -1 := Complex.I_mul_I
      linear_combination -hI2
    apply Complex.ext
    · simp only [Complex.ofReal_re, Complex.add_re, Complex.mul_re, Complex.conj_re, Complex.conj_im,
        div_eq_mul_inv, hinv]
      simp; ring
    · simp only [Complex.ofReal_im, Complex.add_im, Complex.mul_im, Complex.conj_re, Complex.conj_im,
        div_eq_mul_inv, hinv]
      simp
  let A : ℕ → ℕ → ℂ := fun p q =>
    ∑ i ∈ Finset.range (a + 1), ∑ j ∈ Finset.range (b + 1),
      if i + j = p ∧ (a - i) + (b - j) = q then
        ((a.choose i : ℂ) * (1 / 2 : ℂ) ^ a) *
        ((b.choose j : ℂ) * (1 / (2 * Complex.I)) ^ j * (-1 / (2 * Complex.I)) ^ (b - j))
      else 0
  refine ⟨A, fun z => ?_⟩
  rw [hre z, him z, add_pow, add_pow, Finset.sum_mul]
  simp_rw [Finset.mul_sum]
  have hswap : ∀ i ∈ Finset.range (a + 1), ∀ j ∈ Finset.range (b + 1),
      ((1 / 2 : ℂ) * z) ^ i * ((1 / 2 : ℂ) * starRingEnd ℂ z) ^ (a - i) * (a.choose i : ℂ) *
      (((1 / (2 * Complex.I)) * z) ^ j * ((-1 / (2 * Complex.I)) * starRingEnd ℂ z) ^ (b - j) * (b.choose j : ℂ)) =
      (((a.choose i : ℂ) * (1 / 2 : ℂ) ^ a) *
        ((b.choose j : ℂ) * (1 / (2 * Complex.I)) ^ j * (-1 / (2 * Complex.I)) ^ (b - j))) *
        z ^ (i + j) * (starRingEnd ℂ z) ^ ((a - i) + (b - j)) := by
    intro i hi j hj
    have hi_le : i ≤ a := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
    rw [mul_pow, mul_pow, mul_pow, mul_pow, pow_add, pow_add]
    have hpow : (1 / 2 : ℂ) ^ i * (1 / 2 : ℂ) ^ (a - i) = (1 / 2 : ℂ) ^ a := by
      rw [← pow_add, Nat.add_sub_cancel' hi_le]
    linear_combination
      z ^ i * z ^ j * starRingEnd ℂ z ^ (a - i) * starRingEnd ℂ z ^ (b - j) *
        (a.choose i : ℂ) * (b.choose j : ℂ) * (1 / (2 * Complex.I)) ^ j *
        (-1 / (2 * Complex.I)) ^ (b - j) * hpow
  have hLHS : ∑ i ∈ Finset.range (a + 1), ∑ j ∈ Finset.range (b + 1),
      ((1 / 2 : ℂ) * z) ^ i * ((1 / 2 : ℂ) * starRingEnd ℂ z) ^ (a - i) * (a.choose i : ℂ) *
      (((1 / (2 * Complex.I)) * z) ^ j * ((-1 / (2 * Complex.I)) * starRingEnd ℂ z) ^ (b - j) * (b.choose j : ℂ)) =
      ∑ i ∈ Finset.range (a + 1), ∑ j ∈ Finset.range (b + 1),
        (((a.choose i : ℂ) * (1 / 2 : ℂ) ^ a) *
          ((b.choose j : ℂ) * (1 / (2 * Complex.I)) ^ j * (-1 / (2 * Complex.I)) ^ (b - j))) *
          z ^ (i + j) * (starRingEnd ℂ z) ^ ((a - i) + (b - j)) :=
    Finset.sum_congr rfl fun i hi => Finset.sum_congr rfl fun j hj => hswap i hi j hj
  rw [hLHS]
  unfold evalZZb
  simp only [A, Finset.sum_mul]
  -- Swap (p, q, i, j) on RHS to (i, j, p, q)
  conv_rhs =>
    arg 2; ext p
    rw [Finset.sum_comm]
    arg 2; ext i
    rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i hi => ?_
  conv_rhs => rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j hj => ?_
  have hi_le : i ≤ a := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
  have hj_le : j ≤ b := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
  have hp_mem : i + j ∈ Finset.range (M + 1) := Finset.mem_range.mpr (by omega)
  have hq_mem : (a - i) + (b - j) ∈ Finset.range (M + 1) := Finset.mem_range.mpr (by omega)
  rw [Finset.sum_eq_single (i + j)]
  · rw [Finset.sum_eq_single ((a - i) + (b - j))]
    · simp
    · intro q _ hq; simp [Ne.symm hq]
    · intro hnot; exact (hnot hq_mem).elim
  · intro p _ hp
    refine Finset.sum_eq_zero fun q _ => ?_
    simp [Ne.symm hp]
  · intro hnot; exact (hnot hp_mem).elim

private lemma evalXY_as_evalZZb (M : ℕ) (c : ℕ → ℕ → ℂ) (hc_deg : ∀ p q, M < p + q → c p q = 0) :
    ∃ A : ℕ → ℕ → ℂ, ∀ z : ℂ, evalXY M c z = evalZZb M A z := by
  have hterm : ∀ a ∈ Finset.range (M + 1), ∀ b ∈ Finset.range (M + 1),
      ∃ A : ℕ → ℕ → ℂ, ∀ z : ℂ, c a b * (z.re : ℂ) ^ a * (z.im : ℂ) ^ b = evalZZb M A z := by
    intro a _ b _
    by_cases hab : a + b ≤ M
    · obtain ⟨A₀, hA₀⟩ := re_pow_mul_im_pow_as_ZZb a b M hab
      refine ⟨fun p q => c a b * A₀ p q, fun z => ?_⟩
      rw [mul_assoc, hA₀ z]
      simp only [evalZZb, Finset.mul_sum]
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      ring
    · refine ⟨fun _ _ => 0, fun z => ?_⟩
      simp [hc_deg a b (by omega), evalZZb]
  choose A hA using hterm
  refine ⟨fun p q => ∑ a ∈ Finset.range (M + 1), ∑ b ∈ Finset.range (M + 1),
    if ha : a ∈ Finset.range (M + 1) then
      if hb : b ∈ Finset.range (M + 1) then A a ha b hb p q else 0 else 0, fun z => ?_⟩
  simp only [evalXY]
  trans ∑ a ∈ Finset.range (M + 1), ∑ b ∈ Finset.range (M + 1),
    ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
      (if ha : a ∈ Finset.range (M + 1) then
        if hb : b ∈ Finset.range (M + 1) then A a ha b hb p q else 0 else 0) *
        z ^ p * (starRingEnd ℂ z) ^ q
  · refine Finset.sum_congr rfl fun a ha => Finset.sum_congr rfl fun b hb => ?_
    rw [hA a ha b hb z]
    simp only [evalZZb, ha, hb, ↓reduceDIte]
  · simp only [evalZZb, Finset.sum_mul]
    conv_lhs =>
      arg 2; ext a
      rw [Finset.sum_comm]
      arg 2; ext p
      rw [Finset.sum_comm]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_comm]

private lemma evalZZb_as_evalXY (M : ℕ) (B : ℕ → ℕ → ℂ) :
    ∃ D : ℕ → ℕ → ℂ, ∀ c : ℂ, evalZZb M B c = evalXY (2 * M) D c := by
  have hmono : ∀ p ≤ M, ∀ q ≤ M, ∃ D : ℕ → ℕ → ℂ,
      ∀ c : ℂ, c ^ p * (starRingEnd ℂ c) ^ q = evalXY (2 * M) D c := by
    intro p hp q hq
    let D : ℕ → ℕ → ℂ := fun a b =>
      ∑ i ∈ Finset.range (p + 1), ∑ j ∈ Finset.range (q + 1),
        if i + j = a ∧ (p - i) + (q - j) = b then
          (p.choose i : ℂ) * (q.choose j : ℂ) * Complex.I ^ (p - i) * (-Complex.I) ^ (q - j)
        else 0
    refine ⟨D, fun c => ?_⟩
    have hc1 : c = (c.re : ℂ) + Complex.I * (c.im : ℂ) := by apply Complex.ext <;> simp
    have hc2 : starRingEnd ℂ c = (c.re : ℂ) + (-Complex.I) * (c.im : ℂ) := by
      apply Complex.ext <;> simp
    conv_lhs => arg 1; arg 1; rw [hc1]
    conv_lhs => arg 2; arg 1; rw [hc2]
    rw [add_pow, add_pow, Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    have hrew : ∀ i ∈ Finset.range (p + 1), ∀ j ∈ Finset.range (q + 1),
        (c.re : ℂ) ^ i * (Complex.I * (c.im : ℂ)) ^ (p - i) * (p.choose i : ℂ) *
        ((c.re : ℂ) ^ j * (-Complex.I * (c.im : ℂ)) ^ (q - j) * (q.choose j : ℂ)) =
        ((p.choose i : ℂ) * (q.choose j : ℂ) * Complex.I ^ (p - i) * (-Complex.I) ^ (q - j)) *
          (c.re : ℂ) ^ (i + j) * (c.im : ℂ) ^ ((p - i) + (q - j)) := by
      intro i _ j _
      rw [mul_pow, mul_pow, pow_add, pow_add]; ring
    trans ∑ i ∈ Finset.range (p + 1), ∑ j ∈ Finset.range (q + 1),
      ((p.choose i : ℂ) * (q.choose j : ℂ) * Complex.I ^ (p - i) * (-Complex.I) ^ (q - j)) *
        (c.re : ℂ) ^ (i + j) * (c.im : ℂ) ^ ((p - i) + (q - j))
    · exact Finset.sum_congr rfl fun i hi => Finset.sum_congr rfl fun j hj => hrew i hi j hj
    · unfold evalXY
      simp only [D, Finset.sum_mul]
      conv_rhs =>
        arg 2; ext a
        rw [Finset.sum_comm]
        arg 2; ext i
        rw [Finset.sum_comm]
      conv_rhs => rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i hi => ?_
      conv_rhs => rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun j hj => ?_
      have hi_le : i ≤ p := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
      have hj_le : j ≤ q := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
      have ha_mem : i + j ∈ Finset.range (2 * M + 1) := Finset.mem_range.mpr (by omega)
      have hb_mem : (p - i) + (q - j) ∈ Finset.range (2 * M + 1) := Finset.mem_range.mpr (by omega)
      rw [Finset.sum_eq_single (i + j)]
      · rw [Finset.sum_eq_single ((p - i) + (q - j))]
        · simp
        · intro b _ hb; simp [Ne.symm hb]
        · intro hnot; exact (hnot hb_mem).elim
      · intro a _ ha
        refine Finset.sum_eq_zero fun b _ => ?_
        simp [Ne.symm ha]
      · intro hnot; exact (hnot ha_mem).elim
  choose D hD using fun p (hp : p ∈ Finset.range (M + 1)) q (hq : q ∈ Finset.range (M + 1)) =>
    hmono p (Nat.lt_succ_iff.mp (Finset.mem_range.mp hp)) q (Nat.lt_succ_iff.mp (Finset.mem_range.mp hq))
  refine ⟨fun a b => ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
    if hp : p ∈ Finset.range (M + 1) then
      if hq : q ∈ Finset.range (M + 1) then B p q * D p hp q hq a b else 0 else 0, fun c => ?_⟩
  simp only [evalZZb]
  trans ∑ p ∈ Finset.range (M + 1), ∑ q ∈ Finset.range (M + 1),
    ∑ a ∈ Finset.range (2 * M + 1), ∑ b ∈ Finset.range (2 * M + 1),
      (if hp : p ∈ Finset.range (M + 1) then
        if hq : q ∈ Finset.range (M + 1) then B p q * D p hp q hq a b else 0 else 0) *
        (c.re : ℂ) ^ a * (c.im : ℂ) ^ b
  · refine Finset.sum_congr rfl fun p hp => Finset.sum_congr rfl fun q hq => ?_
    rw [mul_assoc, hD p hp q hq c]
    simp only [evalXY, hp, hq, ↓reduceDIte, Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    ring
  · simp only [evalXY, Finset.sum_mul]
    conv_lhs =>
      arg 2; ext p
      rw [Finset.sum_comm]
      arg 2; ext a
      rw [Finset.sum_comm]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [Finset.sum_comm]

private lemma evalZZb_eq_zero_of_eq_zero_on_open {V : Set ℂ} (hV : IsOpen V) (hVne : V.Nonempty)
    (M : ℕ) (B : ℕ → ℕ → ℂ) (hzero : ∀ c ∈ V, evalZZb M B c = 0) :
    ∀ c : ℂ, evalZZb M B c = 0 := by
  obtain ⟨D, hD⟩ := evalZZb_as_evalXY M B
  have hD0 := evalXY_coeff_eq_zero_of_eq_zero_on_open hV hVne (2 * M) D
    (fun c hc => by rw [← hD c]; exact hzero c hc)
  intro c
  rw [hD c]
  refine Finset.sum_eq_zero fun a ha => Finset.sum_eq_zero fun b hb => ?_
  rw [hD0 a (Nat.lt_succ_iff.mp (Finset.mem_range.mp ha))
      b (Nat.lt_succ_iff.mp (Finset.mem_range.mp hb))]
  ring

private lemma norm_eI_sub_one_le (θ : ℝ) : ‖eI θ - 1‖ ≤ |θ| := by
  have hderiv : ∀ u : ℝ, HasDerivAt eI (eI u * Complex.I) u := by
    intro u
    have h1 : HasDerivAt (fun t : ℝ => Complex.I * (t : ℂ)) Complex.I u := by
      simpa using (Complex.ofRealCLM.hasDerivAt (x := u)).const_mul Complex.I
    exact h1.cexp
  have hbd : ∀ u ∈ Set.Icc (min 0 θ) (max 0 θ), ‖eI u * Complex.I‖ ≤ 1 := by
    intro u _; rw [norm_mul, norm_eI, Complex.norm_I, mul_one]
  have h1 := Convex.norm_image_sub_le_of_norm_hasDerivWithin_le
    (f := eI) (f' := fun u => eI u * Complex.I)
    (fun u _ => (hderiv u).hasDerivWithinAt) hbd (convex_Icc _ _)
    (Set.left_mem_Icc.mpr min_le_max) (Set.right_mem_Icc.mpr min_le_max)
  rcases le_total 0 θ with hle | hle
  · simp only [min_eq_left hle, max_eq_right hle, eI_zero, sub_zero, one_mul, Real.norm_eq_abs] at h1
    exact h1
  · simp only [min_eq_right hle, max_eq_left hle, eI_zero, zero_sub, norm_neg, one_mul,
      Real.norm_eq_abs] at h1
    rw [← norm_neg, neg_sub] at h1
    exact h1

/-! ### Main Theorem of Module PDE -/

theorem larmor_poly_of_freeFlow_const_on_open_connected
    (β : ℝ) (hβ : 0 < β)
    (U : Set ℂ) (hU_open : IsOpen U) (hU_conn : IsConnected U)
    (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ)
    (hSmooth : ∀ i j, i + j ≤ N → ContDiffOn ℝ ∞ (a i j) U)
    (hFlowConst : ∀ z ∈ U, ∃ θ₁ θ₂ : ℝ, θ₁ < θ₂ ∧
      ∀ θ ∈ Set.Ioo θ₁ θ₂, ∃ τ > 0, ∀ t ∈ Set.Ioo (-τ) τ,
        polynomialValue N a (freeFlow β (z, Complex.exp (Complex.I * (θ : ℂ))) t) =
        polynomialValue N a (z, Complex.exp (Complex.I * (θ : ℂ)))) :
    ∃ (d : ℕ) (C : ℕ → ℕ → ℂ),
      (∀ p q, C q p = starRingEnd ℂ (C p q)) ∧
      (d = 0 ∨ ∃ q ≤ d, C d q ≠ 0) ∧
      ∀ z ∈ U, ∀ θ : ℝ,
        (polynomialValue N a (z, Complex.exp (Complex.I * (θ : ℂ))) : ℂ) =
          larmorPolyEval d C (z + Complex.I * ((β⁻¹ : ℝ) : ℂ) * Complex.exp (Complex.I * (θ : ℂ))) := by
  classical
  -- Step 1: Fourier coefficients f k z
  let f : ℤ → ℂ → ℂ := fun k z =>
    ∑ i ∈ Finset.range (N + 1), ∑ j ∈ Finset.range (N + 1 - i),
      (a i j z : ℂ) * monomialTrigCoeff i j k
  have hf_cd : ∀ k, ContDiffOn ℝ ∞ (f k) U := by
    intro k
    refine ContDiffOn.sum fun i hi => ContDiffOn.sum fun j hj => ?_
    have hij : i + j ≤ N := by
      have hi' := Finset.mem_range.mp hi
      have hj' := Finset.mem_range.mp hj
      omega
    exact (Complex.ofRealCLM.contDiff.comp_contDiffOn (hSmooth i j hij)).mul contDiffOn_const
  have hf_van : ∀ k : ℤ, (N : ℤ) < |k| → ∀ z, f k z = 0 := by
    intro k hk z
    refine Finset.sum_eq_zero fun i hi => Finset.sum_eq_zero fun j hj => ?_
    have hi' := Finset.mem_range.mp hi
    have hj' := Finset.mem_range.mp hj
    have hgt : ((i + j : ℕ) : ℤ) < |k| := by omega
    simp [monomialTrigCoeff_eq_zero_of_abs_gt i j k hgt]
  have hpoly_eq : ∀ z θ,
      (polynomialValue N a (z, eI θ) : ℂ) =
        ∑ k ∈ Finset.Icc (-(N : ℤ)) N, f k z * eI ((k : ℝ) * θ) := by
    intro z θ
    simp only [polynomialValue, Complex.ofReal_sum, Complex.ofReal_mul, Complex.ofReal_pow,
      eI_re, eI_im]
    have h1 : ∀ i ∈ Finset.range (N + 1), ∀ j ∈ Finset.range (N + 1 - i),
        (a i j z : ℂ) * (Real.cos θ : ℂ) ^ i * (Real.sin θ : ℂ) ^ j =
        ∑ k ∈ Finset.Icc (-(N : ℤ)) N, (a i j z : ℂ) * monomialTrigCoeff i j k * eI ((k : ℝ) * θ) := by
      intro i hi j hj
      have hij : i + j ≤ N := by
        have := Finset.mem_range.mp hi; have := Finset.mem_range.mp hj; omega
      rw [mul_assoc, cos_pow_mul_sin_pow_eq_sum i j N hij θ, Finset.mul_sum]
      refine Finset.sum_congr rfl fun k _ => by ring
    trans ∑ i ∈ Finset.range (N + 1), ∑ j ∈ Finset.range (N + 1 - i),
      ∑ k ∈ Finset.Icc (-(N : ℤ)) N, (a i j z : ℂ) * monomialTrigCoeff i j k * eI ((k : ℝ) * θ)
    · exact Finset.sum_congr rfl fun i hi => Finset.sum_congr rfl fun j hj => h1 i hi j hj
    · simp only [f, Finset.sum_mul]
      conv_lhs => arg 2; ext i; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
  -- Step 2: Wirtinger PDE holds for ALL m : ℤ and z ∈ U
  have hPDE : ∀ z ∈ U, ∀ m : ℤ,
      dz (f (m - 1)) z + Complex.I * (β : ℂ) * (m : ℂ) * f m z + dzb (f (m + 1)) z = 0 := by
    intro z hz
    obtain ⟨θ₁, θ₂, hθlt, hconst⟩ := hFlowConst z hz
    have htrig0 : ∀ θ ∈ Set.Ioo θ₁ θ₂,
        ∑ m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ),
          (dz (f (m - 1)) z + Complex.I * (β : ℂ) * (m : ℂ) * f m z + dzb (f (m + 1)) z) *
            eI ((m : ℝ) * θ) = 0 := by
      intro θ hθ
      obtain ⟨τ, hτ, hτeq⟩ := hconst θ hθ
      have hhd := hasDerivAt_fourier_sum_along_freeFlow β hβ hU_open N f hf_cd hf_van z hz θ
      have hev_const : (fun t => ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
          f k (freeFlow β (z, eI θ) t).1 * eI ((k : ℝ) * (θ + β * t))) =ᶠ[nhds (0 : ℝ)]
          fun _ => (polynomialValue N a (z, eI θ) : ℂ) := by
        filter_upwards [Ioo_mem_nhds (neg_lt_zero.mpr hτ) hτ] with t ht
        rw [← hpoly_eq (freeFlow β (z, eI θ) t).1 (θ + β * t)]
        have hpair : ((freeFlow β (z, eI θ) t).1, eI (θ + β * t)) = freeFlow β (z, eI θ) t :=
          Prod.ext rfl (freeFlow_snd_eI β θ t z).symm
        rw [hpair]
        exact congrArg Complex.ofReal (hτeq t ht)
      exact (hhd.congr_of_eventuallyEq hev_const.symm).unique (hasDerivAt_const (0 : ℝ) _)
    have hcoeff := trig_poly_eq_zero_of_eq_zero_on_Ioo (N + 1) _ hθlt htrig0
    intro m
    by_cases hm : m ∈ Finset.Icc (-((N + 1 : ℕ) : ℤ)) (N + 1 : ℕ)
    · exact hcoeff m hm
    · simp only [Finset.mem_Icc] at hm
      have hm_gt : (N : ℤ) < |m| := by rw [lt_abs]; omega
      have h1 : dz (f (m - 1)) z = 0 := by
        have hgt1 : (N : ℤ) < |m - 1| := by rw [lt_abs]; omega
        have heq1 : Set.EqOn (f (m - 1)) 0 U := fun y _ => hf_van (m - 1) hgt1 y
        simpa [dz_zero] using dz_congrOn hU_open heq1 hz
      have h2 : f m z = 0 := hf_van m hm_gt z
      have h3 : dzb (f (m + 1)) z = 0 := by
        have hgt3 : (N : ℤ) < |m + 1| := by rw [lt_abs]; omega
        have heq3 : Set.EqOn (f (m + 1)) 0 U := fun y _ => hf_van (m + 1) hgt3 y
        simpa [dzb_zero] using dzb_congrOn hU_open heq3 hz
      simp [h1, h2, h3]
  -- Step 3: Strong induction for dz^[n+1] (f (N - n)) = 0 and dzb^[n+1] (f (-N + n)) = 0 on U
  have hdz_kill : ∀ n : ℕ, Set.EqOn (dz^[n + 1] (f ((N : ℤ) - n))) 0 U := by
    intro n
    induction n using Nat.strong_induction_on with
    | h n ih =>
      have hrel : Set.EqOn (dz (f ((N : ℤ) - n)))
          (fun z => (-(Complex.I * (β : ℂ) * (((N : ℤ) - n + 1 : ℤ) : ℂ))) * f ((N : ℤ) - n + 1) z -
            dzb (f ((N : ℤ) - n + 2)) z) U := by
        intro z hz
        have hp := hPDE z hz ((N : ℤ) - n + 1)
        have hsub1 : (N : ℤ) - n + 1 - 1 = (N : ℤ) - n := by ring
        have hadd1 : (N : ℤ) - n + 1 + 1 = (N : ℤ) - n + 2 := by ring
        rw [hsub1, hadd1] at hp
        linear_combination hp
      rw [Function.iterate_succ_apply]
      have h1 := iter_congrOn (fun _ _ => dz_congrOn hU_open) n _ _ hrel
      let c_coeff : ℂ := -(Complex.I * (β : ℂ) * (((N : ℤ) - n + 1 : ℤ) : ℂ))
      have h2 := iter_sub (op := dz) (fun _ hg => dz_contDiffOn hU_open hg)
        (fun _ _ => dz_congrOn hU_open) (fun _ _ h1 h2 => dz_sub hU_open h1 h2) n
        (fun z => c_coeff * f ((N : ℤ) - n + 1) z) (dzb (f ((N : ℤ) - n + 2)))
        ((contDiffOn_const (c := c_coeff)).mul (hf_cd ((N : ℤ) - n + 1)))
        (dzb_contDiffOn hU_open (hf_cd ((N : ℤ) - n + 2)))
      have h3 := iter_const_mul (op := dz) (fun _ hg => dz_contDiffOn hU_open hg)
        (fun _ _ => dz_congrOn hU_open) (fun c _ hg => dz_const_mul hU_open c hg) n
        c_coeff (f ((N : ℤ) - n + 1)) (hf_cd ((N : ℤ) - n + 1))
      have h4 := iter_comm_right (op₁ := dz) (op₂ := dzb)
        (fun _ hg => dz_contDiffOn hU_open hg) (fun _ _ => dz_congrOn hU_open)
        (fun _ hg => dz_dzb_eq_dzb_dz hU_open hg) n (f ((N : ℤ) - n + 2)) (hf_cd ((N : ℤ) - n + 2))
      have hterm1 : Set.EqOn (dz^[n] (f ((N : ℤ) - n + 1))) 0 U := by
        cases n with
        | zero =>
          intro z _
          have : (N : ℤ) < |(N : ℤ) - (0 : ℕ) + 1| := by rw [lt_abs]; omega
          simpa using hf_van _ this z
        | succ n' =>
          have heq_idx : (N : ℤ) - ((n' + 1 : ℕ) : ℤ) + 1 = (N : ℤ) - n' := by push_cast; ring
          rw [heq_idx]
          exact ih n' (Nat.lt_succ_self n')
      have hterm2 : Set.EqOn (dzb (dz^[n] (f ((N : ℤ) - n + 2)))) 0 U := by
        match n with
        | 0 =>
          have heq0 : Set.EqOn (f ((N : ℤ) - (0 : ℕ) + 2)) 0 U := fun z _ =>
            hf_van _ (by rw [lt_abs]; omega) z
          exact (dzb_congrOn hU_open heq0).trans (fun _ _ => by simp [dzb_zero])
        | 1 =>
          have heq1 : Set.EqOn (f ((N : ℤ) - (1 : ℕ) + 2)) 0 U := fun z _ =>
            hf_van _ (by rw [lt_abs]; omega) z
          have hdz1 : Set.EqOn (dz^[1] (f ((N : ℤ) - (1 : ℕ) + 2))) 0 U :=
            (iter_congrOn (fun _ _ => dz_congrOn hU_open) 1 _ _ heq1).trans
              (fun _ _ => by rw [iter_zero dz_zero])
          exact (dzb_congrOn hU_open hdz1).trans (fun _ _ => by simp [dzb_zero])
        | n' + 2 =>
          have heq_idx : (N : ℤ) - ((n' + 2 : ℕ) : ℤ) + 2 = (N : ℤ) - n' := by push_cast; ring
          rw [heq_idx]
          have hprev : Set.EqOn (dz^[n' + 1] (f ((N : ℤ) - n'))) 0 U := ih n' (by omega)
          have hnext : Set.EqOn (dz^[n' + 2] (f ((N : ℤ) - n'))) 0 U := by
            rw [Function.iterate_succ_apply']
            exact (dz_congrOn hU_open hprev).trans (fun _ _ => by simp [dz_zero])
          exact (dzb_congrOn hU_open hnext).trans (fun _ _ => by simp [dzb_zero])
      intro z hz
      rw [h1 hz, h2 hz]
      dsimp only
      rw [h3 hz, h4 hz]
      dsimp only
      rw [hterm1 hz, hterm2 hz]; simp
  have hdzb_kill : ∀ n : ℕ, Set.EqOn (dzb^[n + 1] (f (-(N : ℤ) + n))) 0 U := by
    intro n
    induction n using Nat.strong_induction_on with
    | h n ih =>
      have hrel : Set.EqOn (dzb (f (-(N : ℤ) + n)))
          (fun z => (-(Complex.I * (β : ℂ) * ((-(N : ℤ) + n - 1 : ℤ) : ℂ))) * f (-(N : ℤ) + n - 1) z -
            dz (f (-(N : ℤ) + n - 2)) z) U := by
        intro z hz
        have hp := hPDE z hz (-(N : ℤ) + n - 1)
        have hadd1 : -(N : ℤ) + n - 1 + 1 = -(N : ℤ) + n := by ring
        have hsub1 : -(N : ℤ) + n - 1 - 1 = -(N : ℤ) + n - 2 := by ring
        rw [hadd1, hsub1] at hp
        linear_combination hp
      rw [Function.iterate_succ_apply]
      have h1 := iter_congrOn (fun _ _ => dzb_congrOn hU_open) n _ _ hrel
      let c_coeff : ℂ := -(Complex.I * (β : ℂ) * ((-(N : ℤ) + n - 1 : ℤ) : ℂ))
      have h2 := iter_sub (op := dzb) (fun _ hg => dzb_contDiffOn hU_open hg)
        (fun _ _ => dzb_congrOn hU_open) (fun _ _ h1 h2 => dzb_sub hU_open h1 h2) n
        (fun z => c_coeff * f (-(N : ℤ) + n - 1) z) (dz (f (-(N : ℤ) + n - 2)))
        ((contDiffOn_const (c := c_coeff)).mul (hf_cd (-(N : ℤ) + n - 1)))
        (dz_contDiffOn hU_open (hf_cd (-(N : ℤ) + n - 2)))
      have h3 := iter_const_mul (op := dzb) (fun _ hg => dzb_contDiffOn hU_open hg)
        (fun _ _ => dzb_congrOn hU_open) (fun c _ hg => dzb_const_mul hU_open c hg) n
        c_coeff (f (-(N : ℤ) + n - 1)) (hf_cd (-(N : ℤ) + n - 1))
      have h4 := iter_comm_right (op₁ := dzb) (op₂ := dz)
        (fun _ hg => dzb_contDiffOn hU_open hg) (fun _ _ => dzb_congrOn hU_open)
        (fun _ hg => (dz_dzb_eq_dzb_dz hU_open hg).symm) n (f (-(N : ℤ) + n - 2)) (hf_cd (-(N : ℤ) + n - 2))
      have hterm1 : Set.EqOn (dzb^[n] (f (-(N : ℤ) + n - 1))) 0 U := by
        cases n with
        | zero =>
          intro z _
          have : (N : ℤ) < |-(N : ℤ) + (0 : ℕ) - 1| := by rw [lt_abs]; omega
          simpa using hf_van _ this z
        | succ n' =>
          have heq_idx : -(N : ℤ) + ((n' + 1 : ℕ) : ℤ) - 1 = -(N : ℤ) + n' := by push_cast; ring
          rw [heq_idx]
          exact ih n' (Nat.lt_succ_self n')
      have hterm2 : Set.EqOn (dz (dzb^[n] (f (-(N : ℤ) + n - 2)))) 0 U := by
        match n with
        | 0 =>
          have heq0 : Set.EqOn (f (-(N : ℤ) + (0 : ℕ) - 2)) 0 U := fun z _ =>
            hf_van _ (by rw [lt_abs]; omega) z
          exact (dz_congrOn hU_open heq0).trans (fun _ _ => by simp [dz_zero])
        | 1 =>
          have heq1 : Set.EqOn (f (-(N : ℤ) + (1 : ℕ) - 2)) 0 U := fun z _ =>
            hf_van _ (by rw [lt_abs]; omega) z
          have hdzb1 : Set.EqOn (dzb^[1] (f (-(N : ℤ) + (1 : ℕ) - 2))) 0 U :=
            (iter_congrOn (fun _ _ => dzb_congrOn hU_open) 1 _ _ heq1).trans
              (fun _ _ => by rw [iter_zero dzb_zero])
          exact (dz_congrOn hU_open hdzb1).trans (fun _ _ => by simp [dz_zero])
        | n' + 2 =>
          have heq_idx : -(N : ℤ) + ((n' + 2 : ℕ) : ℤ) - 2 = -(N : ℤ) + n' := by push_cast; ring
          rw [heq_idx]
          have hprev : Set.EqOn (dzb^[n' + 1] (f (-(N : ℤ) + n'))) 0 U := ih n' (by omega)
          have hnext : Set.EqOn (dzb^[n' + 2] (f (-(N : ℤ) + n'))) 0 U := by
            rw [Function.iterate_succ_apply']
            exact (dzb_congrOn hU_open hprev).trans (fun _ _ => by simp [dzb_zero])
          exact (dz_congrOn hU_open hnext).trans (fun _ _ => by simp [dz_zero])
      intro z hz
      rw [h1 hz, h2 hz]
      dsimp only
      rw [h3 hz, h4 hz]
      dsimp only
      rw [hterm1 hz, hterm2 hz]; simp
  -- Step 4: Every f k (for k ∈ Icc (-N) N) agrees on U with a polynomial evalZZb (2*N) (A k)
  have hf_poly : ∀ k ∈ Finset.Icc (-(N : ℤ)) N,
      ∃ A : ℕ → ℕ → ℂ, Set.EqOn (f k) (evalZZb (2 * N) A) U := by
    intro k hk
    simp only [Finset.mem_Icc] at hk
    have hdz_dzb : ∀ a b : ℕ, a + b = 2 * N + 1 → Set.EqOn (dz^[a] (dzb^[b] (f k))) 0 U := by
      intro a b hab
      let n₁ : ℕ := ((N : ℤ) - k).toNat
      let n₂ : ℕ := (k + (N : ℤ)).toNat
      have hn1 : (N : ℤ) - n₁ = k := by omega
      have hn2 : -(N : ℤ) + n₂ = k := by omega
      have hsum_n : n₁ + n₂ = 2 * N := by omega
      by_cases ha : n₁ + 1 ≤ a
      · have hcomm : Set.EqOn (dz^[a] (dzb^[b] (f k))) (dzb^[b] (dz^[a] (f k))) U := by
          clear hab hsum_n ha
          induction b with
          | zero => exact fun _ _ => rfl
          | succ b' ih =>
            rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
            have hc1 := iter_comm_right (op₁ := dz) (op₂ := dzb)
              (fun _ hg => dz_contDiffOn hU_open hg)
              (fun _ _ => dz_congrOn hU_open) (fun _ hg => dz_dzb_eq_dzb_dz hU_open hg) a
              (dzb^[b'] (f k)) (iter_contDiffOn (fun _ hg => dzb_contDiffOn hU_open hg) b' (f k) (hf_cd k))
            exact hc1.trans (dzb_congrOn hU_open ih)
        have hkill_a : Set.EqOn (dz^[a] (f k)) 0 U := by
          have ha_eq : a = (a - (n₁ + 1)) + (n₁ + 1) := by omega
          rw [ha_eq, Function.iterate_add_apply]
          have hbase : Set.EqOn (dz^[n₁ + 1] (f k)) 0 U := hn1 ▸ hdz_kill n₁
          exact (iter_congrOn (fun _ _ => dz_congrOn hU_open) _ _ _ hbase).trans
            (fun _ _ => by rw [iter_zero dz_zero])
        exact hcomm.trans ((iter_congrOn (fun _ _ => dzb_congrOn hU_open) b _ _ hkill_a).trans
          (fun _ _ => by rw [iter_zero dzb_zero]))
      · have hb : n₂ + 1 ≤ b := by omega
        have hkill_b : Set.EqOn (dzb^[b] (f k)) 0 U := by
          have hb_eq : b = (b - (n₂ + 1)) + (n₂ + 1) := by omega
          rw [hb_eq, Function.iterate_add_apply]
          have hbase : Set.EqOn (dzb^[n₂ + 1] (f k)) 0 U := hn2 ▸ hdzb_kill n₂
          exact (iter_congrOn (fun _ _ => dzb_congrOn hU_open) _ _ _ hbase).trans
            (fun _ _ => by rw [iter_zero dzb_zero])
        exact (iter_congrOn (fun _ _ => dz_congrOn hU_open) a _ _ hkill_b).trans
          (fun _ _ => by rw [iter_zero dz_zero])
    have hdx_dy := dx_iter_dy_iter_eq_zero_of_dz_dzb hU_open (2 * N + 1) (f k) (hf_cd k) hdz_dzb
    obtain ⟨c, hc_deg, hc_eq⟩ :=
      exists_evalXY_of_iter_dx_dy_eq_zero hU_open hU_conn (2 * N) (f k) (hf_cd k) hdx_dy
    obtain ⟨A, hA⟩ := evalXY_as_evalZZb (2 * N) c hc_deg
    exact ⟨A, fun z hz => (hc_eq hz).trans (hA z)⟩
  choose A_sub hA_sub using hf_poly
  let A : ℤ → ℕ → ℕ → ℂ := fun k p q =>
    if hk : k ∈ Finset.Icc (-(N : ℤ)) N then A_sub k hk p q else 0
  let F : ℂ → ℝ → ℂ := fun z θ =>
    ∑ k ∈ Finset.Icc (-(N : ℤ)) N, evalZZb (2 * N) (A k) z * eI ((k : ℝ) * θ)
  have hF_eq : ∀ z ∈ U, ∀ θ : ℝ, (polynomialValue N a (z, eI θ) : ℂ) = F z θ := by
    intro z hz θ
    rw [hpoly_eq]
    refine Finset.sum_congr rfl fun k hk => ?_
    simp only [A, hk, ↓reduceDIte]
    rw [hA_sub k hk hz]
  -- Step 5: Expand F (c - I * r * eI θ) θ in Fourier modes eI (m * θ) with coefficients Q m c
  let r : ℝ := β⁻¹
  have hr : 0 < r := inv_pos.mpr hβ
  let M_L : ℕ := 3 * N
  let B : ℤ → ℕ → ℕ → ℂ := fun m p q =>
    ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
      ∑ P ∈ Finset.range (2 * N + 1), ∑ Q ∈ Finset.range (2 * N + 1),
        if p ≤ P ∧ q ≤ Q ∧ k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ) = m then
          A k P Q * (P.choose p : ℂ) * (-Complex.I * (r : ℂ)) ^ (P - p) *
            (Q.choose q : ℂ) * (Complex.I * (r : ℂ)) ^ (Q - q)
        else 0
  have hF_expand : ∀ c : ℂ, ∀ θ : ℝ,
      F (c - Complex.I * (r : ℂ) * eI θ) θ =
        ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L, evalZZb (2 * N) (B m) c * eI ((m : ℝ) * θ) := by
    intro c θ
    have hconj : starRingEnd ℂ (c - Complex.I * (r : ℂ) * eI θ) =
        starRingEnd ℂ c + Complex.I * (r : ℂ) * eI (-θ) := by
      simp only [map_sub, map_mul, Complex.conj_I, Complex.conj_ofReal, conj_eI]; ring
    have hsub1 : c - Complex.I * (r : ℂ) * eI θ = c + (-Complex.I * (r : ℂ) * eI θ) := by ring
    have hterm_exp : ∀ k ∈ Finset.Icc (-(N : ℤ)) N,
        ∀ P ∈ Finset.range (2 * N + 1), ∀ Q ∈ Finset.range (2 * N + 1),
        A k P Q * (c - Complex.I * (r : ℂ) * eI θ) ^ P *
          (starRingEnd ℂ (c - Complex.I * (r : ℂ) * eI θ)) ^ Q * eI ((k : ℝ) * θ) =
        ∑ p ∈ Finset.range (2 * N + 1), ∑ q ∈ Finset.range (2 * N + 1),
          ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
            (if p ≤ P ∧ q ≤ Q ∧ k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ) = m then
              A k P Q * (P.choose p : ℂ) * (-Complex.I * (r : ℂ)) ^ (P - p) *
                (Q.choose q : ℂ) * (Complex.I * (r : ℂ)) ^ (Q - q)
            else 0) * c ^ p * (starRingEnd ℂ c) ^ q * eI ((m : ℝ) * θ) := by
      intro k hk P hP Q hQ
      have hP_le : P ≤ 2 * N := Nat.lt_succ_iff.mp (Finset.mem_range.mp hP)
      have hQ_le : Q ≤ 2 * N := Nat.lt_succ_iff.mp (Finset.mem_range.mp hQ)
      simp only [Finset.mem_Icc] at hk
      rw [hconj, hsub1, add_pow, add_pow]
      -- Pull out binomial sums over p ∈ range (P + 1), q ∈ range (Q + 1)
      have hmul_sum : A k P Q *
          (∑ p ∈ Finset.range (P + 1), c ^ p * (-Complex.I * (r : ℂ) * eI θ) ^ (P - p) * (P.choose p : ℂ)) *
          (∑ q ∈ Finset.range (Q + 1), (starRingEnd ℂ c) ^ q * (Complex.I * (r : ℂ) * eI (-θ)) ^ (Q - q) * (Q.choose q : ℂ)) *
          eI ((k : ℝ) * θ) =
          ∑ p ∈ Finset.range (P + 1), ∑ q ∈ Finset.range (Q + 1),
            A k P Q * (P.choose p : ℂ) * (-Complex.I * (r : ℂ)) ^ (P - p) *
              (Q.choose q : ℂ) * (Complex.I * (r : ℂ)) ^ (Q - q) *
              c ^ p * (starRingEnd ℂ c) ^ q *
              eI ((((k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ)) : ℤ) : ℝ) * θ) := by
        conv_lhs => arg 1; arg 1; rw [Finset.mul_sum]
        rw [Finset.sum_mul, Finset.sum_mul]
        refine Finset.sum_congr rfl fun p _ => ?_
        conv_lhs => arg 1; rw [Finset.mul_sum]
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun q _ => ?_
        have hp1 : (-Complex.I * (r : ℂ) * eI θ) ^ (P - p) =
            (-Complex.I * (r : ℂ)) ^ (P - p) * eI (((P - p : ℕ) : ℝ) * θ) := by
          rw [mul_pow, ← eI_mul_nat]
        have hp2 : (Complex.I * (r : ℂ) * eI (-θ)) ^ (Q - q) =
            (Complex.I * (r : ℂ)) ^ (Q - q) * eI (((Q - q : ℕ) : ℝ) * (-θ)) := by
          rw [mul_pow, ← eI_mul_nat]
        rw [hp1, hp2]
        have he1 : eI (((P - p : ℕ) : ℝ) * θ) * eI (((Q - q : ℕ) : ℝ) * (-θ)) * eI ((k : ℝ) * θ) =
            eI ((((k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ)) : ℤ) : ℝ) * θ) := by
          rw [← eI_add, ← eI_add]; congr 1; push_cast; ring
        linear_combination
          A k P Q * (P.choose p : ℂ) * (-Complex.I * (r : ℂ)) ^ (P - p) *
            (Q.choose q : ℂ) * (Complex.I * (r : ℂ)) ^ (Q - q) *
            c ^ p * (starRingEnd ℂ c) ^ q * he1
      rw [hmul_sum]
      symm
      rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ hP_le))]
      · refine Finset.sum_congr rfl fun p hp => ?_
        have hp_le : p ≤ P := Nat.lt_succ_iff.mp (Finset.mem_range.mp hp)
        rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ hQ_le))]
        · refine Finset.sum_congr rfl fun q hq => ?_
          have hq_le : q ≤ Q := Nat.lt_succ_iff.mp (Finset.mem_range.mp hq)
          let m₀ : ℤ := k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ)
          have hm₀_mem : m₀ ∈ Finset.Icc (-(M_L : ℤ)) M_L := by
            simp only [Finset.mem_Icc, M_L, m₀]; omega
          rw [Finset.sum_eq_single m₀]
          · simp [m₀, hp_le, hq_le]
          · intro m _ hm; simp [m₀, Ne.symm hm]
          · intro hnot; exact (hnot hm₀_mem).elim
        · intro q _ hq_not
          have hq_gt : ¬ q ≤ Q := fun h => hq_not (Finset.mem_range.mpr (Nat.lt_succ_of_le h))
          refine Finset.sum_eq_zero fun m _ => ?_
          simp [hq_gt]
      · intro p _ hp_not
        have hp_gt : ¬ p ≤ P := fun h => hp_not (Finset.mem_range.mpr (Nat.lt_succ_of_le h))
        refine Finset.sum_eq_zero fun q _ => Finset.sum_eq_zero fun m _ => ?_
        simp [hp_gt]
    -- Sum hterm_exp over k, P, Q and swap sums
    simp only [F, evalZZb, Finset.sum_mul]
    trans ∑ k ∈ Finset.Icc (-(N : ℤ)) N, ∑ P ∈ Finset.range (2 * N + 1),
      ∑ Q ∈ Finset.range (2 * N + 1),
        ∑ p ∈ Finset.range (2 * N + 1), ∑ q ∈ Finset.range (2 * N + 1),
          ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
            (if p ≤ P ∧ q ≤ Q ∧ k + ((P - p : ℕ) : ℤ) - ((Q - q : ℕ) : ℤ) = m then
              A k P Q * (P.choose p : ℂ) * (-Complex.I * (r : ℂ)) ^ (P - p) *
                (Q.choose q : ℂ) * (Complex.I * (r : ℂ)) ^ (Q - q)
            else 0) * c ^ p * (starRingEnd ℂ c) ^ q * eI ((m : ℝ) * θ)
    · refine Finset.sum_congr rfl fun k hk => Finset.sum_congr rfl fun P hP =>
        Finset.sum_congr rfl fun Q hQ => hterm_exp k hk P hP Q hQ
    · simp only [B, Finset.sum_mul]
      -- Move m to outermost: (k, P, Q, p, q, m) → (m, k, P, Q, p, q)
      conv_lhs =>
        arg 2; ext k; arg 2; ext P; arg 2; ext Q; arg 2; ext p; rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext k; arg 2; ext P; arg 2; ext Q; rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext k; arg 2; ext P; rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext k; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun m _ => ?_
      -- Move p to outermost: (k, P, Q, p, q) → (p, k, P, Q, q)
      conv_lhs =>
        arg 2; ext k; arg 2; ext P; rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext k; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => ?_
      -- Move q to outermost: (k, P, Q, q) → (q, k, P, Q)
      conv_lhs =>
        arg 2; ext k; arg 2; ext P; rw [Finset.sum_comm]
      conv_lhs =>
        arg 2; ext k; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
  -- Step 6: Derivative in θ of F (c - I * r * eI θ) θ vanishes whenever c - I * r * eI θ ∈ U
  have hderiv_zero : ∀ c : ℂ, ∀ θ : ℝ, c - Complex.I * (r : ℂ) * eI θ ∈ U →
      ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
        (Complex.I * (m : ℂ) * evalZZb (2 * N) (B m) c) * eI ((m : ℝ) * θ) = 0 := by
    intro c θ hzU
    let z : ℂ := c - Complex.I * (r : ℂ) * eI θ
    -- Curve t ↦ F (c - I * r * eI (θ + β * t)) (θ + β * t) agrees near t = 0 with
    -- t ↦ ∑ k, f k (freeFlow β (z, eI θ) t).1 * eI (k * (θ + β * t))!
    have hcurve_eq : ∀ t : ℝ, (freeFlow β (z, eI θ) t).1 = c - Complex.I * (r : ℂ) * eI (θ + β * t) := by
      intro t
      have hrot : (freeFlow β (z, eI θ) t).2 = eI (θ + β * t) := freeFlow_snd_eI β θ t z
      simp only [freeFlow, quarterTurn, Complex.real_smul] at hrot ⊢
      rw [hrot]
      simp only [z, r]
      ring
    have hev_U : ∀ᶠ t in nhds (0 : ℝ), (freeFlow β (z, eI θ) t).1 ∈ U := by
      have hcont : Continuous (fun t => (freeFlow β (z, eI θ) t).1) := by
        have : (fun t => (freeFlow β (z, eI θ) t).1) = fun t => c - Complex.I * (r : ℂ) * eI (θ + β * t) :=
          funext hcurve_eq
        rw [this]
        exact continuous_const.sub (continuous_const.mul
          (Complex.continuous_exp.comp (continuous_const.mul
            (Complex.continuous_ofReal.comp (continuous_const.add (continuous_const.mul continuous_id))))))
      have h0 : (freeFlow β (z, eI θ) 0).1 = z := by rw [hcurve_eq]; simp [z]
      have hmem : U ∈ nhds ((freeFlow β (z, eI θ) 0).1) := h0.symm ▸ hU_open.mem_nhds hzU
      exact hcont.continuousAt.eventually hmem
    have hfun_eq : (fun t => ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
          evalZZb (2 * N) (B m) c * eI ((m : ℝ) * (θ + β * t))) =ᶠ[nhds (0 : ℝ)]
        (fun t => ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
          f k (freeFlow β (z, eI θ) t).1 * eI ((k : ℝ) * (θ + β * t))) := by
      filter_upwards [hev_U] with t ht
      rw [← hF_expand c (θ + β * t), ← hcurve_eq t, ← hF_eq _ ht (θ + β * t), hpoly_eq]
    -- Derivative of RHS at t = 0 is 0 by hPDE!
    have hd_RHS : HasDerivAt
        (fun t => ∑ k ∈ Finset.Icc (-(N : ℤ)) N,
          f k (freeFlow β (z, eI θ) t).1 * eI ((k : ℝ) * (θ + β * t))) 0 0 := by
      have h1 := hasDerivAt_fourier_sum_along_freeFlow β hβ hU_open N f hf_cd hf_van z hzU θ
      convert h1 using 1
      symm
      refine Finset.sum_eq_zero fun m _ => ?_
      rw [hPDE z hzU m, zero_mul]
    -- Derivative of LHS at t = 0 is β * ∑ m, (I * m * Q m c) * eI (m * θ)
    have hd_LHS : HasDerivAt
        (fun t => ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
          evalZZb (2 * N) (B m) c * eI ((m : ℝ) * (θ + β * t)))
        ((β : ℂ) * ∑ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
          (Complex.I * (m : ℂ) * evalZZb (2 * N) (B m) c) * eI ((m : ℝ) * θ)) 0 := by
      have hterm : ∀ m ∈ Finset.Icc (-(M_L : ℤ)) M_L,
          HasDerivAt (fun t : ℝ => evalZZb (2 * N) (B m) c * eI ((m : ℝ) * (θ + β * t)))
            ((β : ℂ) * ((Complex.I * (m : ℂ) * evalZZb (2 * N) (B m) c) * eI ((m : ℝ) * θ))) 0 := by
        intro m _
        have harg : HasDerivAt (fun t : ℝ => Complex.I * (((m : ℝ) * (θ + β * t) : ℝ) : ℂ))
            (Complex.I * (m : ℂ) * (β : ℂ)) 0 := by
          have hlin0 : HasDerivAt (fun t : ℝ => (β : ℂ) * (t : ℂ)) (β : ℂ) 0 := by
            simpa using (Complex.ofRealCLM.hasDerivAt (x := (0 : ℝ))).const_mul (β : ℂ)
          have hlin : HasDerivAt (fun t : ℝ => (θ : ℂ) + (β : ℂ) * (t : ℂ)) (β : ℂ) 0 := by
            simpa using hlin0.const_add (θ : ℂ)
          have heq : (fun t : ℝ => Complex.I * (((m : ℝ) * (θ + β * t) : ℝ) : ℂ)) =
              fun t : ℝ => (Complex.I * (m : ℂ)) * ((θ : ℂ) + (β : ℂ) * (t : ℂ)) := by
            ext t; push_cast; ring
          rw [heq]; simpa [mul_assoc] using hlin.const_mul (Complex.I * (m : ℂ))
        have h0e : Complex.exp (Complex.I * (((m : ℝ) * (θ + β * 0) : ℝ) : ℂ)) = eI ((m : ℝ) * θ) := by
          simp [eI]
        have hexp : HasDerivAt (fun t : ℝ => evalZZb (2 * N) (B m) c * eI ((m : ℝ) * (θ + β * t)))
            (evalZZb (2 * N) (B m) c * (Complex.exp (Complex.I * (((m : ℝ) * (θ + β * 0) : ℝ) : ℂ)) *
              (Complex.I * (m : ℂ) * (β : ℂ)))) 0 :=
          harg.cexp.const_mul (evalZZb (2 * N) (B m) c)
        convert hexp using 1
        rw [h0e]; ring
      simpa [Finset.mul_sum] using HasDerivAt.fun_sum hterm
    have heq0 := (hd_LHS.congr_of_eventuallyEq hfun_eq.symm).unique hd_RHS
    exact (mul_eq_zero.mp heq0).resolve_left (Complex.ofReal_ne_zero.mpr (ne_of_gt hβ))
  -- Step 7: All modes m ≠ 0 vanish identically in c!
  obtain ⟨z₀, hz₀⟩ := hU_conn.nonempty
  obtain ⟨δ, hδ, hball⟩ := Metric.isOpen_iff.mp hU_open z₀ hz₀
  let c₀ : ℂ := z₀ + Complex.I * (r : ℂ)
  have hB_van : ∀ m ∈ Finset.Icc (-(M_L : ℤ)) M_L, m ≠ 0 → ∀ c : ℂ, evalZZb (2 * N) (B m) c = 0 := by
    intro m hm hm0
    refine evalZZb_eq_zero_of_eq_zero_on_open Metric.isOpen_ball
      ⟨c₀, Metric.mem_ball_self (by positivity : 0 < δ / 2)⟩ (2 * N) (B m) ?_
    intro c hc
    have htrig : ∀ θ ∈ Set.Ioo (-(δ / (2 * r))) (δ / (2 * r)),
        ∑ k ∈ Finset.Icc (-(M_L : ℤ)) M_L,
          (Complex.I * (k : ℂ) * evalZZb (2 * N) (B k) c) * eI ((k : ℝ) * θ) = 0 := by
      intro θ hθ
      apply hderiv_zero c θ
      apply hball
      rw [Metric.mem_ball, dist_eq_norm]
      have hdecomp : c - Complex.I * (r : ℂ) * eI θ - z₀ =
          (c - c₀) - Complex.I * (r : ℂ) * (eI θ - 1) := by simp only [c₀]; ring
      rw [hdecomp]
      have h1 : ‖c - c₀‖ < δ / 2 := by simpa [Metric.mem_ball, dist_eq_norm] using hc
      have h2 : ‖Complex.I * (r : ℂ) * (eI θ - 1)‖ < δ / 2 := by
        rw [norm_mul, norm_mul, Complex.norm_I, one_mul, Complex.norm_real, Real.norm_eq_abs,
          abs_of_pos hr]
        have hθabs : |θ| < δ / (2 * r) := abs_lt.mpr hθ
        calc r * ‖eI θ - 1‖ ≤ r * |θ| := mul_le_mul_of_nonneg_left (norm_eI_sub_one_le θ) (le_of_lt hr)
          _ < r * (δ / (2 * r)) := mul_lt_mul_of_pos_left hθabs hr
          _ = δ / 2 := by field_simp [ne_of_gt hr]
      calc ‖(c - c₀) - Complex.I * (r : ℂ) * (eI θ - 1)‖
          ≤ ‖c - c₀‖ + ‖Complex.I * (r : ℂ) * (eI θ - 1)‖ := norm_sub_le _ _
        _ < δ / 2 + δ / 2 := add_lt_add h1 h2
        _ = δ := by ring
    have hcoeff := trig_poly_eq_zero_of_eq_zero_on_Ioo M_L
      (fun k => Complex.I * (k : ℂ) * evalZZb (2 * N) (B k) c)
      (by linarith [show 0 < δ / (2 * r) by positivity]) htrig m hm
    have hIm : Complex.I * (m : ℂ) ≠ 0 := mul_ne_zero Complex.I_ne_zero (Int.cast_ne_zero.mpr hm0)
    exact (mul_eq_zero.mp hcoeff).resolve_left hIm
  have hF_larmor : ∀ z ∈ U, ∀ θ : ℝ,
      (polynomialValue N a (z, eI θ) : ℂ) =
        evalZZb (2 * N) (B 0) (z + Complex.I * (r : ℂ) * eI θ) := by
    intro z hz θ
    rw [hF_eq z hz θ]
    have hsub : z = (z + Complex.I * (r : ℂ) * eI θ) - Complex.I * (r : ℂ) * eI θ := by ring
    conv_lhs => rw [hsub]
    rw [hF_expand]
    rw [Finset.sum_eq_single (0 : ℤ)]
    · simp [eI_zero]
    · intro m hm hm0; rw [hB_van m hm hm0, zero_mul]
    · intro hnot
      exfalso; apply hnot
      simp only [Finset.mem_Icc]; omega
  -- Step 8: Symmetrize coefficients to enforce Hermiticity, then truncate to top degree d
  let C : ℕ → ℕ → ℂ := fun p q =>
    if p ≤ 2 * N ∧ q ≤ 2 * N then (B 0 p q + starRingEnd ℂ (B 0 q p)) / 2 else 0
  have hHerm : ∀ p q, C q p = starRingEnd ℂ (C p q) := by
    intro p q
    by_cases h : p ≤ 2 * N ∧ q ≤ 2 * N
    · have h' : q ≤ 2 * N ∧ p ≤ 2 * N := ⟨h.2, h.1⟩
      simp only [C, h, and_self, ↓reduceIte, map_div₀, map_add, map_ofNat,
        RingHomCompTriple.comp_apply, RingHom.id_apply]
      ring
    · have h' : ¬ (q ≤ 2 * N ∧ p ≤ 2 * N) := fun ⟨h1, h2⟩ => h ⟨h2, h1⟩
      simp [C, h, h']
  have hC_eq_re : ∀ z ∈ U, ∀ θ : ℝ,
      (polynomialValue N a (z, eI θ) : ℂ) =
        larmorPolyEval (2 * N) C (z + Complex.I * (r : ℂ) * eI θ) := by
    intro z hz θ
    set c := z + Complex.I * (r : ℂ) * eI θ
    have hval := hF_larmor z hz θ
    have hreal : starRingEnd ℂ (evalZZb (2 * N) (B 0) c) = evalZZb (2 * N) (B 0) c := by
      rw [← hval, Complex.conj_ofReal]
    have hconj_eval : starRingEnd ℂ (evalZZb (2 * N) (B 0) c) =
        ∑ p ∈ Finset.range (2 * N + 1), ∑ q ∈ Finset.range (2 * N + 1),
          starRingEnd ℂ (B 0 q p) * c ^ p * (starRingEnd ℂ c) ^ q := by
      simp only [evalZZb, map_sum, map_mul, map_pow]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun p _ => Finset.sum_congr rfl fun q _ => ?_
      have : starRingEnd ℂ (starRingEnd ℂ c) = c := Complex.conj_conj c
      rw [this]; ring
    rw [hval]
    have havg : evalZZb (2 * N) (B 0) c =
        (evalZZb (2 * N) (B 0) c + starRingEnd ℂ (evalZZb (2 * N) (B 0) c)) / 2 := by
      rw [hreal]; ring
    rw [havg, hconj_eval]
    simp only [larmorPolyEval, evalZZb, ← Finset.sum_add_distrib, Finset.sum_div]
    refine Finset.sum_congr rfl fun p hp => Finset.sum_congr rfl fun q hq => ?_
    have hp' : p ≤ 2 * N := Nat.lt_succ_iff.mp (Finset.mem_range.mp hp)
    have hq' : q ≤ 2 * N := Nat.lt_succ_iff.mp (Finset.mem_range.mp hq)
    simp only [C, hp', hq', and_self, ↓reduceIte]
    ring
  -- Truncate to maximal nonzero index d ≤ 2 * N
  let P_nz : ℕ → Prop := fun p => ∃ q ∈ Finset.range (2 * N + 1), C p q ≠ 0
  let S : Finset ℕ := (Finset.range (2 * N + 1)).filter P_nz
  by_cases hSne : S.Nonempty
  · let d : ℕ := S.max' hSne
    have hd_mem : d ∈ S := Finset.max'_mem S hSne
    have hd_le : d ≤ 2 * N := Nat.lt_succ_iff.mp (Finset.mem_range.mp (Finset.mem_filter.mp hd_mem).1)
    have hC_zero_gt : ∀ p q, d < p ∨ d < q → C p q = 0 := by
      intro p q hgt
      by_contra hne
      have hp_le : p ≤ 2 * N := by
        by_contra hp; apply hne; simp [C, hp]
      have hq_le : q ≤ 2 * N := by
        by_contra hq; apply hne; simp [C, hq]
      rcases hgt with hp_gt | hq_gt
      · have hp_S : p ∈ S := Finset.mem_filter.mpr
          ⟨Finset.mem_range.mpr (Nat.lt_succ_of_le hp_le), ⟨q, Finset.mem_range.mpr (Nat.lt_succ_of_le hq_le), hne⟩⟩
        exact not_lt_of_ge (Finset.le_max' S p hp_S) hp_gt
      · have hqp_ne : C q p ≠ 0 := by
          rw [hHerm p q]; exact fun h0 => hne ((map_eq_zero _).mp h0)
        have hq_S : q ∈ S := Finset.mem_filter.mpr
          ⟨Finset.mem_range.mpr (Nat.lt_succ_of_le hq_le), ⟨p, Finset.mem_range.mpr (Nat.lt_succ_of_le hp_le), hqp_ne⟩⟩
        exact not_lt_of_ge (Finset.le_max' S q hq_S) hq_gt
    have htop : d = 0 ∨ ∃ q ≤ d, C d q ≠ 0 := by
      right
      obtain ⟨q, _, hCdq⟩ := (Finset.mem_filter.mp hd_mem).2
      have hqd : q ≤ d := by
        by_contra hgt
        exact hCdq (hC_zero_gt d q (Or.inr (Nat.lt_of_not_le hgt)))
      exact ⟨q, hqd, hCdq⟩
    have htrunc : ∀ c : ℂ, larmorPolyEval (2 * N) C c = larmorPolyEval d C c := by
      intro c
      simp only [larmorPolyEval]
      symm
      rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ hd_le))]
      · refine Finset.sum_congr rfl fun p _ => ?_
        rw [← Finset.sum_subset (Finset.range_mono (Nat.succ_le_succ hd_le))]
        intro q _ hq_not
        have hqd : d < q := Nat.lt_of_not_le fun h => hq_not (Finset.mem_range.mpr (Nat.lt_succ_of_le h))
        simp [hC_zero_gt p q (Or.inr hqd)]
      · intro p _ hp_not
        have hpd : d < p := Nat.lt_of_not_le fun h => hp_not (Finset.mem_range.mpr (Nat.lt_succ_of_le h))
        refine Finset.sum_eq_zero fun q _ => ?_
        simp [hC_zero_gt p q (Or.inl hpd)]
    refine ⟨d, C, hHerm, htop, fun z hz θ => ?_⟩
    simpa [eI, r, htrunc] using hC_eq_re z hz θ
  · -- S is empty, so C p q = 0 for all p, q!
    have hC0 : ∀ p q, C p q = 0 := by
      intro p q
      by_cases h : p ≤ 2 * N ∧ q ≤ 2 * N
      · by_contra hne
        exact hSne ⟨p, Finset.mem_filter.mpr
          ⟨Finset.mem_range.mpr (Nat.lt_succ_of_le h.1),
           ⟨q, Finset.mem_range.mpr (Nat.lt_succ_of_le h.2), hne⟩⟩⟩
      · simp [C, h]
    refine ⟨0, C, hHerm, Or.inl rfl, fun z hz θ => ?_⟩
    have h1 := hC_eq_re z hz θ
    simp only [larmorPolyEval, hC0, zero_mul, Finset.sum_const_zero] at h1 ⊢
    simpa [eI] using h1

end

end MagneticBilliards.ModPDE

end ModPDESection

private lemma dot_self_eq_norm_sq_main (v : ℂ) :
    MagneticBilliards.dot v v = ‖v‖ ^ 2 := by
  simp only [MagneticBilliards.dot, ← Complex.normSq_eq_norm_sq, Complex.normSq_apply]

private lemma norm_reflect_eq_one (T : MagneticBilliards.Table) (s : ℝ) (v : ℂ) (hv : ‖v‖ = 1) :
    ‖MagneticBilliards.reflect T s v‖ = 1 := by
  set w := MagneticBilliards.tangent T s
  have hw : w ≠ 0 := T.boundary_regular s
  have hww : MagneticBilliards.dot w w ≠ 0 := by
    rw [dot_self_eq_norm_sq_main]
    exact pow_ne_zero 2 (norm_ne_zero_iff.mpr hw)
  have hsq : ‖MagneticBilliards.reflect T s v‖ ^ 2 = 1 := by
    rw [← dot_self_eq_norm_sq_main]
    have hvv : v.re * v.re + v.im * v.im = 1 := by
      have := dot_self_eq_norm_sq_main v
      rw [hv] at this
      simpa [MagneticBilliards.dot] using this
    have hww' : w.re * w.re + w.im * w.im ≠ 0 := by
      simpa [MagneticBilliards.dot] using hww
    let t : ℝ := 2 * (v.re * w.re + v.im * w.im) / (w.re * w.re + w.im * w.im)
    have ht : t * (w.re * w.re + w.im * w.im) = 2 * (v.re * w.re + v.im * w.im) :=
      div_mul_cancel₀ _ hww'
    simp only [MagneticBilliards.reflect, MagneticBilliards.dot, Complex.sub_re, Complex.sub_im,
      Complex.real_smul, Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
    change (t * w.re - 0 * w.im - v.re) * (t * w.re - 0 * w.im - v.re) +
        (t * w.im + 0 * w.re - v.im) * (t * w.im + 0 * w.re - v.im) = 1
    linear_combination t * ht + hvv
  nlinarith [norm_nonneg (MagneticBilliards.reflect T s v)]

open MagneticBilliards in
/-- For every positive field magnitude, a smooth noncircular table has only constant
polynomial first integrals on its transverse collision phase space. -/
theorem polynomial_integral_constant_of_noncircular
    (T : Table) (β : ℝ) (hβ : 0 < β) (hTable : ¬ Circular T)
    (N : ℕ) (a : ℕ → ℕ → ℂ → ℝ)
    (hSmooth : ∀ i j, i + j ≤ N → ContDiffOn ℝ ∞ (a i j) (closure (sweptRegion T β)))
    (hInvariant : IsFirstIntegral T β (polynomialValue N a)) :
    ∀ p ∈ collisionPhase T β, ∀ q ∈ collisionPhase T β,
      polynomialValue N a p = polynomialValue N a q := by
  obtain ⟨σ, ε₀, U, hσ, hε₀, hIn, hOut, hExtConn, hU_open, hU_conn,
    hU_sub, hbdry_clU, hFlowConst⟩ :=
    MagneticBilliards.ModCollar.exists_tubular_collar_and_swept_inner T β hβ N a hInvariant
  have hSmoothU : ∀ i j, i + j ≤ N → ContDiffOn ℝ ∞ (a i j) U :=
    fun i j hij => (hSmooth i j hij).mono (hU_sub.trans subset_closure)
  obtain ⟨d, C, hHerm, hTopOrZero, hEqU⟩ :=
    MagneticBilliards.ModPDE.larmor_poly_of_freeFlow_const_on_open_connected
      β hβ U hU_open hU_conn N a hSmoothU hFlowConst
  have hEqU_unit : ∀ z ∈ U, ∀ v : ℂ, ‖v‖ = 1 →
      (polynomialValue N a (z, v) : ℂ) =
        MagneticBilliards.ModCurve.larmorPolyEval d C (z + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v) := by
    intro z hz v hv
    have hexp : Complex.exp (Complex.I * (Complex.arg v : ℂ)) = v := by
      have h1 := Complex.norm_mul_exp_arg_mul_I v
      rw [hv, Complex.ofReal_one, one_mul, mul_comm] at h1
      exact h1
    simpa [hexp, MagneticBilliards.ModCurve.larmorPolyEval, MagneticBilliards.ModPDE.larmorPolyEval]
      using hEqU z hz (Complex.arg v)
  have hEqBdry : ∀ s : ℝ, ∀ v : ℂ, ‖v‖ = 1 →
      (polynomialValue N a (T.boundary s, v) : ℂ) =
        MagneticBilliards.ModCurve.larmorPolyEval d C
          (T.boundary s + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v) := by
    intro s v hv
    have hclU_sub : closure U ⊆ closure (sweptRegion T β) := closure_mono hU_sub
    have hmem_cl : T.boundary s ∈ closure U := hbdry_clU (Set.mem_range_self s)
    obtain ⟨u, huU, hu_tend⟩ := mem_closure_iff_seq_limit.mp hmem_cl
    have hcont_lhs : ContinuousOn (fun z : ℂ => (polynomialValue N a (z, v) : ℂ)) (closure U) := by
      unfold polynomialValue
      dsimp only
      refine Complex.continuous_ofReal.continuousOn.comp ?_ (Set.mapsTo_univ _ _)
      refine continuousOn_finsetSum _ fun i hi => continuousOn_finsetSum _ fun j hj => ?_
      have hij : i + j ≤ N := by
        have := Finset.mem_range.mp hi; have := Finset.mem_range.mp hj; omega
      exact (((hSmooth i j hij).mono hclU_sub).continuousOn.mul
        (continuousOn_const (c := v.re ^ i))).mul (continuousOn_const (c := v.im ^ j))
    have hcont_rhs : Continuous
        (fun z : ℂ => MagneticBilliards.ModCurve.larmorPolyEval d C
          (z + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v)) := by
      unfold MagneticBilliards.ModCurve.larmorPolyEval
      refine continuous_finsetSum _ fun p _ => continuous_finsetSum _ fun q _ => ?_
      have hlin : Continuous (fun z : ℂ => z + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v) :=
        continuous_id.add continuous_const
      exact (continuous_const.mul (hlin.pow p)).mul ((Complex.continuous_conj.comp hlin).pow q)
    have htend_lhs : Filter.Tendsto (fun n => (polynomialValue N a (u n, v) : ℂ))
        Filter.atTop (nhds (polynomialValue N a (T.boundary s, v) : ℂ)) :=
      (hcont_lhs.continuousWithinAt hmem_cl).tendsto.comp
        (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _ hu_tend
          (Filter.Eventually.of_forall fun n => subset_closure (huU n)))
    have htend_rhs : Filter.Tendsto
        (fun n => MagneticBilliards.ModCurve.larmorPolyEval d C
          (u n + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v))
        Filter.atTop
        (nhds (MagneticBilliards.ModCurve.larmorPolyEval d C
          (T.boundary s + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v))) :=
      (hcont_rhs.tendsto _).comp hu_tend
    have heq_seq : (fun n => (polynomialValue N a (u n, v) : ℂ)) =
        fun n => MagneticBilliards.ModCurve.larmorPolyEval d C
          (u n + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v) :=
      funext fun n => hEqU_unit (u n) (huU n) v hv
    rw [heq_seq] at htend_lhs
    exact tendsto_nhds_unique htend_lhs htend_rhs
  by_cases hd0 : d = 0
  · subst hd0
    have hbdry_const : ∀ s : ℝ, ∀ v : ℂ, ‖v‖ = 1 →
        polynomialValue N a (T.boundary s, v) = (C 0 0).re := by
      intro s v hv
      have h1 := hEqBdry s v hv
      have hre := congrArg Complex.re h1
      simpa [MagneticBilliards.ModCurve.larmorPolyEval] using hre
    intro p hp q hq
    obtain ⟨s₁, v₁, t₁, harc₁, rfl⟩ := hp
    obtain ⟨s₂, v₂, t₂, harc₂, rfl⟩ := hq
    rw [hInvariant.1 s₁ v₁ t₁ harc₁, hInvariant.1 s₂ v₂ t₂ harc₂,
      hbdry_const s₁ v₁ harc₁.1.1, hbdry_const s₂ v₂ harc₂.1.1]
  · have hd : 1 ≤ d := Nat.one_le_iff_ne_zero.mpr hd0
    have hTop : ∃ q ≤ d, C d q ≠ 0 := hTopOrZero.resolve_left hd0
    have hRefl : ∀ s : ℝ, ∀ v : ℂ, RegularImpact T s v →
        MagneticBilliards.ModCurve.larmorPolyEval d C
          (T.boundary s + Complex.I * ((β⁻¹ : ℝ) : ℂ) * reflect T s v) =
        MagneticBilliards.ModCurve.larmorPolyEval d C
          (T.boundary s + Complex.I * ((β⁻¹ : ℝ) : ℂ) * v) := by
      intro s v hreg
      rw [← hEqBdry s (reflect T s v) (norm_reflect_eq_one T s v hreg.1),
          ← hEqBdry s v hreg.1,
          hInvariant.2 s v hreg]
    exact absurd
      (MagneticBilliards.ModCurve.circular_of_nonconstant_larmor_poly
        T β⁻¹ (inv_pos.mpr hβ) σ ε₀ hσ hε₀ hIn hOut hExtConn
        (fun T' hIn' hOut' hExt' =>
          MagneticBilliards.ModWinding.winding_eq_sigma_of_mem_interior
            T' σ ε₀ hσ hε₀ hIn' hOut' hExt')
        (fun T' hIn' hOut' hExt' =>
          MagneticBilliards.ModWinding.boundary_index_identity
            T' σ ε₀ hσ hε₀ hIn' hOut' hExt')
        MagneticBilliards.ModAlgebra.algebra_root_collapse_contradiction
        d hd C hHerm hTop hRefl)
      hTable

