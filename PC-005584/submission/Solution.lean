import Mathlib

open MeasureTheory
open scoped BigOperators ENNReal

noncomputable section

namespace PC005584

abbrev Space (ι : Type) := EuclideanSpace ℝ ι

/-- An L² function with all of its L² weak partial derivatives. -/
structure H1 (ι : Type) [Fintype ι] [DecidableEq ι] (𝕜 : Type) [RCLike 𝕜] where
  value : Space ι → 𝕜
  gradient : ι → Space ι → 𝕜
  value_memLp : MemLp value 2 volume
  gradient_memLp : ∀ k, MemLp (gradient k) 2 volume
  weak_gradient : ∀ (k : ι) (φ : Space ι → ℝ),
    ContDiff ℝ ⊤ φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • value x) =
        -(∫ x, φ x • gradient k x)

def gradientEnergy {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    (u : H1 ι 𝕜) : ℝ :=
  ∑ k, ∫ x, ‖u.gradient k x‖ ^ 2

def thomasFermiConstant (d : ℕ) : ℝ :=
  let unitBallVolume := (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal
  2 * Real.pi ^ 2 * (d : ℝ) / ((d : ℝ) + 2) * unitBallVolume ^ (-2 / (d : ℝ))

def densityPowerIntegral {d : ℕ} (u : H1 (Fin d) ℝ) : ℝ≥0∞ :=
  ∫⁻ x, ENNReal.ofReal ((u.value x ^ 2) ^ (1 + 2 / (d : ℝ)))

def semiclassicalBound {d : ℕ} (q : ℕ) (ε B : ℝ) (u : H1 (Fin d) ℝ) : ℝ≥0∞ :=
  ENNReal.ofReal ((1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d) *
    densityPowerIntegral u + ENNReal.ofReal (B * gradientEnergy u)

def orbitalInner {d q : ℕ} (φ χ : Fin q → H1 (Fin d) ℂ) : ℂ :=
  ∑ s, ∫ x, star ((φ s).value x) * (χ s).value x

def slaterDensity {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) (x : Space (Fin d)) : ℝ :=
  ∑ j, ∑ s, ‖(φ j s).value x‖ ^ 2

def slaterEnergy {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) : ℝ :=
  (1 / 2 : ℝ) * ∑ j, ∑ s, gradientEnergy (φ j s)

set_option maxHeartbeats 1000000 in
/-- The canonical Slater bound, expressed by trial determinants to arbitrary energy tolerance. -/
theorem slater_semiclassical_upper_bound :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ N : ℕ, 1 ≤ N → ∀ u : H1 (Fin d) ℝ,
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (N : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ φ : Fin N → Fin q → H1 (Fin d) ℂ,
        (∀ i j, orbitalInner (φ i) (φ j) = if i = j then 1 else 0) ∧
        (∀ᵐ x ∂volume, slaterDensity φ x = u.value x ^ 2) ∧
        ENNReal.ofReal (slaterEnergy φ) ≤ semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  exact sorry

/-- The wavefunction has one H¹ component for each configuration of the N spins. -/
abbrev Wavefunction (d q N : ℕ) := (Fin N → Fin q) → H1 (Fin N × Fin d) ℂ

def Antisymmetric {d q N : ℕ} (Ψ : Wavefunction d q N) : Prop :=
  ∀ (σ : Equiv.Perm (Fin N)) (s : Fin N → Fin q), ∀ᵐ x ∂volume,
    (Ψ (s ∘ σ)).value (WithLp.toLp 2 (fun i => x (σ i.1, i.2))) =
      ((σ.sign : ℤ) : ℂ) * (Ψ s).value x

def wavefunctionNormSq {d q N : ℕ} (Ψ : Wavefunction d q N) : ℝ :=
  ∑ s, ∫ x, ‖(Ψ s).value x‖ ^ 2

/-- Spatial marginal, with particle 0 fixed at x and all spin labels summed out. -/
def wavefunctionDensity {d q n : ℕ} (Ψ : Wavefunction d q (n + 1)) (x : Space (Fin d)) : ℝ :=
  (↑(n + 1) : ℝ) * ∑ s, ∫ y : Space (Fin n × Fin d),
    ‖(Ψ s).value (WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1))‖ ^ 2

def wavefunctionEnergy {d q N : ℕ} (Ψ : Wavefunction d q N) : ℝ :=
  (1 / 2 : ℝ) * ∑ s, gradientEnergy (Ψ s)


end PC005584

section Mod1_Comb

open scoped BigOperators


namespace PC005584Aux.Comb

section Nullstellensatz

open MvPolynomial

private lemma totalDegree_le_iff' {K : Type*} [CommSemiring K] {σ : Type*}
    (p : MvPolynomial σ K) (D : ℕ) :
    p.totalDegree ≤ D ↔ ∀ m ∈ p.support, m.sum (fun _ e => e) ≤ D := by
  simp [MvPolynomial.totalDegree, Finset.sup_le_iff]

private lemma totalDegree_finSuccEquiv_symm_le {K : Type*} [CommSemiring K] {n : ℕ}
    (Q : Polynomial (MvPolynomial (Fin n) K)) (D : ℕ) :
    ((finSuccEquiv K n).symm Q).totalDegree ≤ D ↔
      ∀ k, k + (Q.coeff k).totalDegree ≤ D ∨ Q.coeff k = 0 := by
  constructor
  · intro hQ k
    by_cases hk : Q.coeff k = 0
    · exact Or.inr hk
    · left
      rw [totalDegree_le_iff'] at hQ
      obtain ⟨s₀, hs₀⟩ := MvPolynomial.support_nonempty.mpr hk
      have hmem₀ : Finsupp.cons k s₀ ∈ ((finSuccEquiv K n).symm Q).support := by
        rw [MvPolynomial.mem_support_iff] at hs₀ ⊢
        have hc := MvPolynomial.finSuccEquiv_coeff_coeff s₀ ((finSuccEquiv K n).symm Q) k
        simp only [AlgEquiv.apply_symm_apply] at hc
        rw [← hc]
        exact hs₀
      have hle₀ := hQ (Finsupp.cons k s₀) hmem₀
      simp only [Finsupp.sum_cons] at hle₀
      have hsub : (Q.coeff k).totalDegree ≤ D - k := by
        rw [totalDegree_le_iff']
        intro s hs
        have hmem : Finsupp.cons k s ∈ ((finSuccEquiv K n).symm Q).support := by
          rw [MvPolynomial.mem_support_iff] at hs ⊢
          have hc := MvPolynomial.finSuccEquiv_coeff_coeff s ((finSuccEquiv K n).symm Q) k
          simp only [AlgEquiv.apply_symm_apply] at hc
          rw [← hc]
          exact hs
        have hle := hQ (Finsupp.cons k s) hmem
        simp only [Finsupp.sum_cons] at hle
        omega
      omega
  · intro h
    rw [totalDegree_le_iff']
    intro m hm
    rw [MvPolynomial.mem_support_iff] at hm
    have hc := MvPolynomial.finSuccEquiv_coeff_coeff (Finsupp.tail m)
      ((finSuccEquiv K n).symm Q) (m 0)
    simp only [AlgEquiv.apply_symm_apply, Finsupp.cons_tail] at hc
    rw [← hc] at hm
    rcases h (m 0) with hle | h0
    · have htail : (Finsupp.tail m).sum (fun _ e => e) ≤ (Q.coeff (m 0)).totalDegree :=
        MvPolynomial.le_totalDegree (MvPolynomial.mem_support_iff.mpr hm)
      have hsum : m.sum (fun _ e => e) = m 0 + (Finsupp.tail m).sum (fun _ e => e) := by
        simp [Finsupp.sum_fintype, Fin.sum_univ_succ, Finsupp.tail, Fin.tail]
      omega
    · rw [h0] at hm
      exact (hm (by simp)).elim

private lemma finSuccEquiv_symm_map_C {K : Type*} [CommSemiring K] {n : ℕ}
    (g : Polynomial K) :
    ((finSuccEquiv K n).symm (g.map MvPolynomial.C)).totalDegree ≤ g.natDegree := by
  rw [totalDegree_finSuccEquiv_symm_le]
  intro k
  by_cases hk : g.coeff k = 0
  · right; simp [Polynomial.coeff_map, hk]
  · left
    rw [Polynomial.coeff_map, MvPolynomial.totalDegree_C, add_zero]
    exact Polynomial.le_natDegree_of_ne_zero hk

private lemma div_mod_totalDegree_bound {K : Type*} [Field K] {n : ℕ}
    (g : Polynomial K) (hg : g.Monic) (D : ℕ)
    (Q : Polynomial (MvPolynomial (Fin n) K))
    (hQ : ((finSuccEquiv K n).symm Q).totalDegree ≤ D) :
    let G := g.map (MvPolynomial.C : K →+* MvPolynomial (Fin n) K)
    ((finSuccEquiv K n).symm (Q %ₘ G)).totalDegree ≤ D ∧
    (((finSuccEquiv K n).symm (Q /ₘ G)).totalDegree + g.natDegree ≤ D ∨ Q /ₘ G = 0) := by
  intro G
  have hG_monic : G.Monic := hg.map _
  have hG_deg : G.natDegree = g.natDegree := hg.natDegree_map _
  induction hN : Q.natDegree using Nat.strong_induction_on generalizing Q with
  | h m ih =>
    by_cases hQ0 : Q = 0
    · subst hQ0
      simp
    · by_cases hlt : Q.natDegree < G.natDegree
      · have hdeg_lt : Q.degree < G.degree := Polynomial.degree_lt_degree hlt
        have hdiv0 : Q /ₘ G = 0 := (Polynomial.divByMonic_eq_zero_iff hG_monic).mpr hdeg_lt
        have hmod : Q %ₘ G = Q := (Polynomial.modByMonic_eq_self_iff hG_monic).mpr hdeg_lt
        rw [hmod]
        exact ⟨hQ, Or.inr hdiv0⟩
      · push Not at hlt
        by_cases hg0 : g.natDegree = 0
        · have hG1 : G = 1 := Polynomial.eq_one_of_monic_natDegree_zero hG_monic (hG_deg.trans hg0)
          rw [hG1, Polynomial.modByMonic_one, Polynomial.divByMonic_one, hg0, add_zero]
          exact ⟨by simp, Or.inl hQ⟩
        · set k := Q.natDegree
          set c := Q.coeff k
          have hc0 : c ≠ 0 := Polynomial.leadingCoeff_ne_zero.mpr hQ0
          have hk_ge : g.natDegree ≤ k := hG_deg ▸ hlt
          have hk_pos : 0 < k := by omega
          have hkc_le : k + c.totalDegree ≤ D :=
            ((totalDegree_finSuccEquiv_symm_le Q D).mp hQ k).resolve_right hc0
          set subTerm : Polynomial (MvPolynomial (Fin n) K) :=
            Polynomial.C c * Polynomial.X ^ (k - g.natDegree)
          set Q' := Q - subTerm * G
          have hsub1 : ((finSuccEquiv K n).symm subTerm).totalDegree ≤ (k - g.natDegree) + c.totalDegree := by
            rw [totalDegree_finSuccEquiv_symm_le]
            intro j
            simp only [subTerm, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow]
            split_ifs with hj
            · left; subst hj; simp
            · right; simp
          have hsub_deg : ((finSuccEquiv K n).symm (subTerm * G)).totalDegree ≤ D := by
            rw [map_mul]
            calc ((finSuccEquiv K n).symm subTerm * (finSuccEquiv K n).symm G).totalDegree
                ≤ ((finSuccEquiv K n).symm subTerm).totalDegree + ((finSuccEquiv K n).symm G).totalDegree :=
                  MvPolynomial.totalDegree_mul _ _
              _ ≤ ((k - g.natDegree) + c.totalDegree) + g.natDegree :=
                  add_le_add hsub1 (finSuccEquiv_symm_map_C g)
              _ ≤ D := by omega
          have hQ'_deg : ((finSuccEquiv K n).symm Q').totalDegree ≤ D := by
            rw [show (finSuccEquiv K n).symm Q' =
              (finSuccEquiv K n).symm Q - (finSuccEquiv K n).symm (subTerm * G) from map_sub _ _ _]
            exact le_trans (MvPolynomial.totalDegree_sub _ _) (max_le hQ hsub_deg)
          have hQ'_natDeg : Q'.natDegree < k := by
            by_cases hQ'0 : Q' = 0
            · rw [hQ'0, Polynomial.natDegree_zero]; exact hk_pos
            · apply lt_of_le_of_ne
              · have hsubG_deg : (subTerm * G).natDegree ≤ k := by
                  calc (subTerm * G).natDegree
                      ≤ subTerm.natDegree + G.natDegree := Polynomial.natDegree_mul_le
                    _ ≤ (k - g.natDegree) + g.natDegree := by
                        rw [hG_deg]
                        gcongr
                        calc (Polynomial.C c * Polynomial.X ^ (k - g.natDegree)).natDegree
                            ≤ (Polynomial.C c).natDegree + (Polynomial.X ^ (k - g.natDegree)).natDegree :=
                              Polynomial.natDegree_mul_le
                          _ ≤ 0 + (k - g.natDegree) := by simp
                          _ = k - g.natDegree := zero_add _
                    _ = k := Nat.sub_add_cancel hk_ge
                exact le_trans (Polynomial.natDegree_sub_le Q (subTerm * G)) (max_le le_rfl hsubG_deg)
              · intro heq
                have hcoeff : Q'.coeff k = 0 := by
                  simp only [Q', Polynomial.coeff_sub]
                  have hprod : (subTerm * G).coeff k = c := by
                    rw [show subTerm * G = Polynomial.C c * (Polynomial.X ^ (k - g.natDegree) * G) by ring]
                    rw [Polynomial.coeff_C_mul, Polynomial.coeff_X_pow_mul']
                    rw [if_pos (by omega)]
                    have : k - (k - g.natDegree) = G.natDegree := by omega
                    rw [this, hG_monic.coeff_natDegree, mul_one]
                  rw [hprod, sub_self]
                exact Polynomial.leadingCoeff_ne_zero.mpr hQ'0 (by rw [Polynomial.leadingCoeff, heq]; exact hcoeff)
          have hQ'_lt : Q'.natDegree < m := hN ▸ hQ'_natDeg
          have hQeq : Q = G * subTerm + Q' := by ring
          have hdiv_eq : Q /ₘ G = subTerm + Q' /ₘ G := by
            have h2 : Q' %ₘ G + G * (subTerm + Q' /ₘ G) = Q := by
              rw [mul_add, ← add_assoc, add_comm (Q' %ₘ G), add_assoc, Polynomial.modByMonic_add_div Q' G]
              exact hQeq.symm
            have hdeg_r : (Q' %ₘ G).degree < G.degree := Polynomial.degree_modByMonic_lt Q' hG_monic
            have hsub_div : Q /ₘ G = (Q' %ₘ G + G * (subTerm + Q' /ₘ G)) /ₘ G := by rw [h2]
            rw [hsub_div, Polynomial.add_divByMonic]
            rw [(Polynomial.divByMonic_eq_zero_iff hG_monic).mpr hdeg_r, zero_add]
            rw [Polynomial.mul_divByMonic_cancel_left _ hG_monic]
          have hmod_eq : Q %ₘ G = Q' %ₘ G := by
            have h1 := Polynomial.modByMonic_add_div Q G
            have h2 := Polynomial.modByMonic_add_div Q' G
            rw [hdiv_eq, mul_add] at h1
            have : Q %ₘ G - Q' %ₘ G = 0 := by
              have h3 : Q %ₘ G + G * subTerm + G * (Q' /ₘ G) = Q' %ₘ G + G * (Q' /ₘ G) + G * subTerm := by
                rw [add_assoc, h1, h2]; ring
              -- Wait: cancel G * (Q' /ₘ G) + G * subTerm
              have h4 : (Q %ₘ G) + (G * subTerm + G * (Q' /ₘ G)) =
                  (Q' %ₘ G) + (G * subTerm + G * (Q' /ₘ G)) := by
                rw [← add_assoc, h3]; ring
              exact sub_eq_zero.mpr (add_right_cancel h4)
            exact sub_eq_zero.mp this
          obtain ⟨hmod', hdiv'⟩ := ih Q'.natDegree hQ'_lt Q' hQ'_deg rfl
          refine ⟨hmod_eq ▸ hmod', Or.inl ?_⟩
          rw [hdiv_eq, map_add]
          rcases hdiv' with hdiv_le | hdiv0
          · have hadd := MvPolynomial.totalDegree_add ((finSuccEquiv K n).symm subTerm)
              ((finSuccEquiv K n).symm (Q' /ₘ G))
            omega
          · rw [hdiv0, map_zero, add_zero]
            omega

private lemma eval_finSuccEquiv_symm {K : Type*} [CommSemiring K] {n : ℕ}
    (Q : Polynomial (MvPolynomial (Fin n) K)) (a : Fin (n + 1) → K) :
    MvPolynomial.eval a ((finSuccEquiv K n).symm Q) =
      Polynomial.eval (a 0) (Q.map (MvPolynomial.eval (fun i => a i.succ))) := by
  induction Q using Polynomial.induction_on' with
  | add p q hp hq =>
    simp [map_add, Polynomial.map_add, Polynomial.eval_add, hp, hq]
  | monomial k c =>
    have h1 : (finSuccEquiv K n).symm (Polynomial.monomial k c) =
        MvPolynomial.X 0 ^ k * MvPolynomial.rename Fin.succ c := by
      apply (finSuccEquiv K n).injective
      rw [AlgEquiv.apply_symm_apply, map_mul, map_pow, MvPolynomial.finSuccEquiv_X_zero]
      have hren : (finSuccEquiv K n) (MvPolynomial.rename Fin.succ c) = Polynomial.C c := by
        induction c using MvPolynomial.induction_on with
        | C r =>
          simp [MvPolynomial.rename_C, MvPolynomial.finSuccEquiv_apply]
        | add p q hp hq =>
          simp [map_add, hp, hq]
        | mul_X p j hp =>
          simp [map_mul, hp, MvPolynomial.finSuccEquiv_X_succ]
      rw [hren, ← Polynomial.C_mul_X_pow_eq_monomial, mul_comm]
    rw [h1, map_mul, map_pow, MvPolynomial.eval_X, MvPolynomial.eval_rename,
      Polynomial.map_monomial, Polynomial.eval_monomial, mul_comm]
    rfl

/-- Alon's Combinatorial Nullstellensatz over an arbitrary field `K`. -/
theorem combinatorial_nullstellensatz {K : Type*} [Field K] {l : ℕ}
    (P : MvPolynomial (Fin l) K) (d : Fin l → ℕ) (S : Fin l → Finset K)
    (hdeg : P.totalDegree ≤ ∑ i, d i)
    (hcoeff : P.coeff (Finsupp.equivFunOnFinite.symm d) ≠ 0)
    (hcard : ∀ i, d i < (S i).card) :
    ∃ a : Fin l → K, (∀ i, a i ∈ S i) ∧ MvPolynomial.eval a P ≠ 0 := by
  induction l with
  | zero =>
    refine ⟨Fin.elim0, fun i => i.elim0, ?_⟩
    have h0 : P = MvPolynomial.C (P.coeff 0) :=
      MvPolynomial.totalDegree_eq_zero_iff_eq_C.mp (Nat.eq_zero_of_le_zero (by simpa using hdeg))
    rw [h0, MvPolynomial.eval_C]
    convert hcoeff using 2
    ext i; exact i.elim0
  | succ n ih =>
    by_contra hAll
    push Not at hAll
    set Q := finSuccEquiv K n P
    obtain ⟨T, hT_sub, hT_card⟩ := Finset.exists_subset_card_eq (Nat.succ_le_of_lt (hcard 0))
    set g : Polynomial K := ∏ s ∈ T, (Polynomial.X - Polynomial.C s)
    have hg_monic : g.Monic := Polynomial.monic_prod_of_monic _ _ (fun s _ => Polynomial.monic_X_sub_C s)
    have hg_deg : g.natDegree = d 0 + 1 := by
      rw [Polynomial.natDegree_prod_of_monic _ _ (fun s _ => Polynomial.monic_X_sub_C s)]
      simp [hT_card]
    set G := g.map (MvPolynomial.C : K →+* MvPolynomial (Fin n) K)
    have hG_monic : G.Monic := hg_monic.map _
    have hG_deg : G.natDegree = d 0 + 1 := (hg_monic.natDegree_map _).trans hg_deg
    set R := Q %ₘ G
    set H := Q /ₘ G
    have hQR : R + G * H = Q := Polynomial.modByMonic_add_div Q G
    have hR_zero : ∀ a' : Fin n → K, (∀ i, a' i ∈ S i.succ) →
        MvPolynomial.eval a' (R.coeff (d 0)) = 0 := by
      intro a' ha'
      set r_poly : Polynomial K := R.map (MvPolynomial.eval a')
      have hr_zero : r_poly = 0 := by
        by_contra hr_ne
        have hr_deg : r_poly.natDegree < T.card := by
          rw [hT_card]
          have hR_ne : R ≠ 0 := fun h0 => hr_ne (by simp [r_poly, h0])
          calc r_poly.natDegree ≤ R.natDegree := Polynomial.natDegree_map_le
            _ < G.natDegree :=
                Polynomial.natDegree_lt_natDegree hR_ne (Polynomial.degree_modByMonic_lt Q hG_monic)
            _ = d 0 + 1 := hG_deg
        have hroots : ∀ s ∈ T, r_poly.IsRoot s := by
          intro s hs
          rw [Polynomial.IsRoot]
          set a : Fin (n + 1) → K := Fin.cons s a'
          have ha_mem : ∀ i, a i ∈ S i := by
            intro i; refine Fin.cases ?_ ?_ i
            · exact hT_sub hs
            · exact ha'
          have hP0 : MvPolynomial.eval a P = 0 := hAll a ha_mem
          have hQeval : Polynomial.eval s (Q.map (MvPolynomial.eval a')) = 0 := by
            have := eval_finSuccEquiv_symm Q a
            simp only [Q, AlgEquiv.symm_apply_apply, a, Fin.cons_zero, Fin.cons_succ] at this
            rw [← this]; exact hP0
          have hg0 : Polynomial.eval s g = 0 := by
            simp [g, Polynomial.eval_prod, Finset.prod_eq_zero hs]
          have hmap : Q.map (MvPolynomial.eval a') = r_poly + g * H.map (MvPolynomial.eval a') := by
            have h1 := congr_arg (Polynomial.map (MvPolynomial.eval a')) hQR.symm
            simp only [Polynomial.map_add, Polynomial.map_mul, G, Polynomial.map_map] at h1
            have hcomp : (MvPolynomial.eval a').comp MvPolynomial.C = RingHom.id K := by
              ext x; simp
            rw [hcomp, Polynomial.map_id] at h1
            exact h1
          rw [hmap, Polynomial.eval_add, Polynomial.eval_mul, hg0, zero_mul, add_zero] at hQeval
          exact hQeval
        have hcard_le : T.card ≤ r_poly.roots.card := by
          calc T.card = T.val.card := rfl
            _ ≤ r_poly.roots.card := Multiset.card_le_card ((Multiset.le_iff_subset T.nodup).mpr
                (fun s hs => (Polynomial.mem_roots hr_ne).mpr (hroots s hs)))
        have hroots_le := Polynomial.card_roots' r_poly
        omega
      have := congr_arg (fun p => p.coeff (d 0)) hr_zero
      simpa [r_poly, Polynomial.coeff_map] using this
    have hQ_deg : ((finSuccEquiv K n).symm Q).totalDegree ≤ ∑ i, d i := by
      simpa [Q] using hdeg
    obtain ⟨hR_deg, hH_bound⟩ := div_mod_totalDegree_bound g hg_monic (∑ i, d i) Q hQ_deg
    have hRd_deg : (R.coeff (d 0)).totalDegree ≤ ∑ i : Fin n, d i.succ := by
      rcases (totalDegree_finSuccEquiv_symm_le R (∑ i, d i)).mp hR_deg (d 0) with hle | h0
      · rw [Fin.sum_univ_succ] at hle; omega
      · rw [h0, MvPolynomial.totalDegree_zero]; exact Nat.zero_le _
    set d' : Fin n → ℕ := fun i => d i.succ
    have hGH_coeff_zero : ((G * H).coeff (d 0)).coeff (Finsupp.equivFunOnFinite.symm d') = 0 := by
      rcases hH_bound with hH_deg | hH0
      · change ((finSuccEquiv K n).symm H).totalDegree + g.natDegree ≤ ∑ i, d i at hH_deg
        rw [hg_deg, Fin.sum_univ_succ] at hH_deg
        have hd'_sum : ∑ i, d' i = ∑ i : Fin n, d i.succ := rfl
        have hGH_deg : ((G * H).coeff (d 0)).totalDegree < ∑ i, d' i ∨ (G * H).coeff (d 0) = 0 := by
          rw [Polynomial.coeff_mul]
          by_cases hsum0 : ∑ i, d' i = 0
          · omega
          · left
            refine lt_of_le_of_lt (MvPolynomial.totalDegree_finsetSum _ _) ?_
            rw [Finset.sup_lt_iff (Nat.pos_of_ne_zero hsum0)]
            intro p _
            rw [Polynomial.coeff_map]
            calc (MvPolynomial.C (g.coeff p.1) * H.coeff p.2).totalDegree
                ≤ (MvPolynomial.C (g.coeff p.1)).totalDegree + (H.coeff p.2).totalDegree :=
                  MvPolynomial.totalDegree_mul _ _
              _ = (H.coeff p.2).totalDegree := by simp
              _ ≤ ((finSuccEquiv K n).symm H).totalDegree := by
                  rcases (totalDegree_finSuccEquiv_symm_le H ((finSuccEquiv K n).symm H).totalDegree).mp le_rfl p.2 with hle | h0
                  · omega
                  · rw [h0, MvPolynomial.totalDegree_zero]; exact Nat.zero_le _
              _ < ∑ i, d' i := by omega
        rcases hGH_deg with hlt | h0
        · by_contra hne
          have hle := MvPolynomial.le_totalDegree (MvPolynomial.mem_support_iff.mpr hne)
          have hsum : (Finsupp.equivFunOnFinite.symm d').sum (fun _ e => e) = ∑ i, d' i := by
            simp [Finsupp.sum_fintype]
          omega
        · rw [h0]; simp
      · change H = 0 at hH0
        rw [hH0, mul_zero, Polynomial.coeff_zero]; simp
    have hRd_coeff_ne : (R.coeff (d 0)).coeff (Finsupp.equivFunOnFinite.symm d') ≠ 0 := by
      have hQ_coeff : (Q.coeff (d 0)).coeff (Finsupp.equivFunOnFinite.symm d') =
          P.coeff (Finsupp.equivFunOnFinite.symm d) := by
        have hc := MvPolynomial.finSuccEquiv_coeff_coeff (Finsupp.equivFunOnFinite.symm d') P (d 0)
        rw [hc]
        congr 1
        ext i
        refine Fin.cases ?_ ?_ i
        · simp
        · intro j; simp [d']
      have hsplit : Q.coeff (d 0) = R.coeff (d 0) + (G * H).coeff (d 0) := by
        rw [← hQR, Polynomial.coeff_add]
      rw [← hQ_coeff, hsplit, MvPolynomial.coeff_add, hGH_coeff_zero, add_zero] at hcoeff
      exact hcoeff
    obtain ⟨a', ha'_mem, ha'_ne⟩ := ih (R.coeff (d 0)) d' (fun i => S i.succ)
      hRd_deg hRd_coeff_ne (fun i => hcard i.succ)
    exact ha'_ne (hR_zero a' ha'_mem)

end Nullstellensatz

section DiasDaSilvaHamidoune

open MvPolynomial

private lemma descPochhammer_monic' {R : Type*} [CommRing R] (n : ℕ) :
    (descPochhammer R n).Monic := by
  induction n with
  | zero => simp [descPochhammer]
  | succ k ih =>
    rw [descPochhammer_succ_right]
    exact ih.mul (Polynomial.monic_X_sub_C (k : R))

private lemma det_descFactorial_eq_det_vandermonde {K : Type*} [Field K] {l : ℕ}
    (d : Fin l → ℕ) :
    (Matrix.of (fun i j : Fin l => ((d i).descFactorial j.val : K))).det =
      (Matrix.vandermonde (fun i : Fin l => (d i : K))).det := by
  let U : Matrix (Fin l) (Fin l) K := Matrix.of (fun k j => (descPochhammer K j.val).coeff k.val)
  have hmul : Matrix.of (fun i j : Fin l => ((d i).descFactorial j.val : K)) =
      Matrix.vandermonde (fun i : Fin l => (d i : K)) * U := by
    ext i j
    simp only [Matrix.of_apply, Matrix.mul_apply, Matrix.vandermonde_apply, U]
    rw [← descPochhammer_eval_eq_descFactorial K (d i) j.val]
    rw [Polynomial.eval_eq_sum_range' (n := l)]
    · rw [← Fin.sum_univ_eq_sum_range (fun k => (descPochhammer K j.val).coeff k * (d i : K) ^ k)]
      refine Finset.sum_congr rfl fun k _ => mul_comm _ _
    · rw [descPochhammer_natDegree]; exact j.isLt
  rw [hmul, Matrix.det_mul]
  have hU_tri : U.IsUpperTriangular := by
    intro i j hij
    simp only [U, Matrix.of_apply]
    apply Polynomial.coeff_eq_zero_of_natDegree_lt
    rw [descPochhammer_natDegree]
    exact hij
  have hU_det : U.det = 1 := by
    rw [Matrix.det_of_isUpperTriangular hU_tri]
    refine Finset.prod_eq_one fun i _ => ?_
    simp only [U, Matrix.of_apply]
    have hmonic : (descPochhammer K i.val).Monic := descPochhammer_monic' i.val
    have hdeg : (descPochhammer K i.val).natDegree = i.val := descPochhammer_natDegree K i.val
    simpa [hdeg] using hmonic.coeff_natDegree
  rw [hU_det, mul_one]

private lemma coeff_prod_X_pow_mul_sum_pow {K : Type*} [Field K] {l m : ℕ}
    (e d : Fin l → ℕ) (hd_sum : ∑ i, d i = (∑ i, e i) + m) :
    (∏ i : Fin l, ((d i).factorial : K)) *
      ((∏ i : Fin l, (MvPolynomial.X i : MvPolynomial (Fin l) K) ^ e i) *
        (∑ i : Fin l, MvPolynomial.X i) ^ m).coeff (Finsupp.equivFunOnFinite.symm d) =
      (m.factorial : K) * ∏ i : Fin l, ((d i).descFactorial (e i) : K) := by
  have hprod : (∏ i : Fin l, (MvPolynomial.X i : MvPolynomial (Fin l) K) ^ e i) =
      MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm e) 1 := by
    rw [MvPolynomial.monomial_eq, map_one, one_mul, Finsupp.prod_fintype]
    · simp
    · intro i; simp
  rw [hprod, Finset.sum_pow_eq_sum_piAntidiag, Finset.mul_sum, MvPolynomial.coeff_sum]
  have hterm : ∀ k ∈ (Finset.univ : Finset (Fin l)).piAntidiag m,
      (MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm e) (1 : K) *
        ((Nat.multinomial Finset.univ k : MvPolynomial (Fin l) K) *
          ∏ i : Fin l, (MvPolynomial.X i : MvPolynomial (Fin l) K) ^ k i)).coeff
        (Finsupp.equivFunOnFinite.symm d) =
      if (∀ i, e i + k i = d i) then (Nat.multinomial Finset.univ k : K) else 0 := by
    intro k _
    have hpk : (∏ i : Fin l, (MvPolynomial.X i : MvPolynomial (Fin l) K) ^ k i) =
        MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm k) 1 := by
      rw [MvPolynomial.monomial_eq, map_one, one_mul, Finsupp.prod_fintype]
      · simp
      · intro i; simp
    rw [hpk, show MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm e) (1 : K) *
        ((Nat.multinomial Finset.univ k : MvPolynomial (Fin l) K) *
          MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm k) 1) =
        MvPolynomial.monomial (Finsupp.equivFunOnFinite.symm e + Finsupp.equivFunOnFinite.symm k)
          (Nat.multinomial Finset.univ k : K) by
          rw [← map_natCast MvPolynomial.C, MvPolynomial.C_mul_monomial, mul_one,
            MvPolynomial.monomial_mul, one_mul]]
    rw [MvPolynomial.coeff_monomial]
    have hiff : Finsupp.equivFunOnFinite.symm e + Finsupp.equivFunOnFinite.symm k =
        Finsupp.equivFunOnFinite.symm d ↔ ∀ i, e i + k i = d i := by
      constructor
      · intro h i; have := DFunLike.congr_fun h i; simpa using this
      · intro h; ext i; simpa using h i
    simp only [hiff]
  rw [Finset.sum_congr rfl hterm]
  by_cases hle : ∀ i, e i ≤ d i
  · set k₀ : Fin l → ℕ := fun i => d i - e i
    have hk₀_mem : k₀ ∈ (Finset.univ : Finset (Fin l)).piAntidiag m := by
      rw [Finset.mem_piAntidiag]
      refine ⟨?_, fun x _ => Finset.mem_univ x⟩
      have h1 : ∑ i : Fin l, (d i - e i) + ∑ i : Fin l, e i = ∑ i : Fin l, d i := by
        rw [← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => Nat.sub_add_cancel (hle i)
      show ∑ i : Fin l, (d i - e i) = m
      omega
    have hsum_eq : ∑ k ∈ (Finset.univ : Finset (Fin l)).piAntidiag m,
        (if ∀ i, e i + k i = d i then (Nat.multinomial Finset.univ k : K) else 0) =
        (Nat.multinomial Finset.univ k₀ : K) := by
      rw [Finset.sum_eq_single k₀]
      · rw [if_pos (fun i => Nat.add_sub_of_le (hle i))]
      · intro k _ hne
        rw [if_neg]
        intro hall
        apply hne
        ext i
        have := hall i
        simp [k₀]; omega
      · intro hnot; exact (hnot hk₀_mem).elim
    rw [hsum_eq]
    have hnat : (∏ i : Fin l, (d i).factorial) * Nat.multinomial Finset.univ k₀ =
        m.factorial * ∏ i : Fin l, (d i).descFactorial (e i) := by
      have hmul_eq : (∏ i : Fin l, (k₀ i).factorial) * Nat.multinomial Finset.univ k₀ = m.factorial := by
        have hsum_k₀ : ∑ i : Fin l, k₀ i = m := (Finset.mem_piAntidiag.mp hk₀_mem).1
        rw [← hsum_k₀]
        exact Nat.multinomial_spec Finset.univ k₀
      have hdesc : ∀ i : Fin l, (d i).factorial = (k₀ i).factorial * (d i).descFactorial (e i) := by
        intro i
        have := Nat.factorial_mul_descFactorial (hle i)
        simpa [k₀, mul_comm] using this.symm
      calc (∏ i : Fin l, (d i).factorial) * Nat.multinomial Finset.univ k₀
          = (∏ i : Fin l, ((k₀ i).factorial * (d i).descFactorial (e i))) * Nat.multinomial Finset.univ k₀ := by
              congr 1; exact Finset.prod_congr rfl fun i _ => hdesc i
        _ = (∏ i : Fin l, (k₀ i).factorial) * (∏ i : Fin l, (d i).descFactorial (e i)) *
              Nat.multinomial Finset.univ k₀ := by rw [Finset.prod_mul_distrib]
        _ = ((∏ i : Fin l, (k₀ i).factorial) * Nat.multinomial Finset.univ k₀) *
              (∏ i : Fin l, (d i).descFactorial (e i)) := by ring
        _ = m.factorial * ∏ i : Fin l, (d i).descFactorial (e i) := by rw [hmul_eq]
    have hcast := congr_arg (Nat.cast : ℕ → K) hnat
    simpa only [Nat.cast_mul, Nat.cast_prod] using hcast
  · push Not at hle
    obtain ⟨i₀, hi₀⟩ := hle
    have hsum0 : ∑ k ∈ (Finset.univ : Finset (Fin l)).piAntidiag m,
        (if ∀ i, e i + k i = d i then (Nat.multinomial Finset.univ k : K) else 0) = 0 := by
      refine Finset.sum_eq_zero fun k _ => if_neg ?_
      intro hall
      have := hall i₀
      omega
    have hdesc0 : (d i₀).descFactorial (e i₀) = 0 := Nat.descFactorial_eq_zero_iff_lt.mpr hi₀
    rw [hsum0, mul_zero]
    symm
    rw [mul_eq_zero]
    right
    exact Finset.prod_eq_zero (Finset.mem_univ i₀) (by simp [hdesc0])

private lemma coeff_vandermonde_mul_sum_pow {K : Type*} [Field K] {l m : ℕ}
    (d : Fin l → ℕ) (hd_sum : ∑ i, d i = l * (l - 1) / 2 + m) :
    (∏ i : Fin l, ((d i).factorial : K)) *
      ((Matrix.vandermonde (fun i : Fin l => (MvPolynomial.X i : MvPolynomial (Fin l) K))).det *
        (∑ i : Fin l, MvPolynomial.X i) ^ m).coeff (Finsupp.equivFunOnFinite.symm d) =
      (m.factorial : K) * (Matrix.vandermonde (fun i : Fin l => (d i : K))).det := by
  rw [Matrix.det_apply, Finset.sum_mul, MvPolynomial.coeff_sum, Finset.mul_sum]
  rw [← det_descFactorial_eq_det_vandermonde d, Matrix.det_apply, Finset.mul_sum]
  refine Finset.sum_congr rfl fun σ _ => ?_
  simp only [Matrix.vandermonde_apply, Matrix.of_apply, Units.smul_def, zsmul_eq_mul]
  rw [mul_assoc, ← map_intCast (MvPolynomial.C : K →+* MvPolynomial (Fin l) K), MvPolynomial.coeff_C_mul]
  have hsum_σ : ∑ i : Fin l, (σ⁻¹ i).val = l * (l - 1) / 2 := by
    have h1 : ∑ i : Fin l, (σ⁻¹ i).val = ∑ i : Fin l, i.val :=
      Equiv.sum_comp σ⁻¹ (fun i : Fin l => i.val)
    rw [h1, Fin.sum_univ_eq_sum_range (fun x => x), Finset.sum_range_id]
  have hprodX : (∏ i : Fin l, (MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val) =
      ∏ j : Fin l, (MvPolynomial.X j : MvPolynomial (Fin l) K) ^ (σ⁻¹ j).val := by
    refine Fintype.prod_equiv σ _ _ fun i => ?_
    simp
  have hprodD : (∏ i : Fin l, ((d (σ i)).descFactorial i.val : K)) =
      ∏ j : Fin l, ((d j).descFactorial (σ⁻¹ j).val : K) := by
    refine Fintype.prod_equiv σ _ _ fun i => ?_
    simp
  rw [hprodX, hprodD]
  have hterm := coeff_prod_X_pow_mul_sum_pow (K := K) (fun j => (σ⁻¹ j).val) d (by rw [hsum_σ]; exact hd_sum)
  calc (∏ i : Fin l, ((d i).factorial : K)) *
        ((Equiv.Perm.sign σ : ℤ) *
          ((∏ j : Fin l, (MvPolynomial.X j : MvPolynomial (Fin l) K) ^ (σ⁻¹ j).val) *
            (∑ i : Fin l, MvPolynomial.X i) ^ m).coeff (Finsupp.equivFunOnFinite.symm d))
      = (Equiv.Perm.sign σ : ℤ) * ((∏ i : Fin l, ((d i).factorial : K)) *
          ((∏ j : Fin l, (MvPolynomial.X j : MvPolynomial (Fin l) K) ^ (σ⁻¹ j).val) *
            (∑ i : Fin l, MvPolynomial.X i) ^ m).coeff (Finsupp.equivFunOnFinite.symm d)) := by ring
    _ = (Equiv.Perm.sign σ : ℤ) * ((m.factorial : K) * ∏ j : Fin l, ((d j).descFactorial (σ⁻¹ j).val : K)) := by
          rw [hterm]
    _ = (m.factorial : K) * ((Equiv.Perm.sign σ : ℤ) * ∏ j : Fin l, ((d j).descFactorial (σ⁻¹ j).val : K)) := by ring

private lemma totalDegree_vandermonde_le {K : Type*} [Field K] {l : ℕ} :
    (Matrix.vandermonde (fun i : Fin l => (MvPolynomial.X i : MvPolynomial (Fin l) K))).det.totalDegree ≤
      l * (l - 1) / 2 := by
  rw [Matrix.det_apply]
  refine le_trans (MvPolynomial.totalDegree_finsetSum _ _) ?_
  rw [Finset.sup_le_iff]
  intro σ _
  rw [Units.smul_def, zsmul_eq_mul, ← map_intCast (MvPolynomial.C : K →+* MvPolynomial (Fin l) K)]
  simp only [Matrix.vandermonde_apply]
  calc (MvPolynomial.C ((Equiv.Perm.sign σ : ℤ) : K) *
        ∏ i : Fin l, (MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val).totalDegree
      ≤ (MvPolynomial.C ((Equiv.Perm.sign σ : ℤ) : K)).totalDegree +
        (∏ i : Fin l, (MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val).totalDegree :=
          MvPolynomial.totalDegree_mul _ _
    _ = (∏ i : Fin l, (MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val).totalDegree := by
          rw [MvPolynomial.totalDegree_C, zero_add]
    _ ≤ ∑ i : Fin l, ((MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val).totalDegree :=
          MvPolynomial.totalDegree_finsetProd _ _
    _ ≤ ∑ i : Fin l, i.val := by
          refine Finset.sum_le_sum fun i _ => ?_
          calc ((MvPolynomial.X (σ i) : MvPolynomial (Fin l) K) ^ i.val).totalDegree
              ≤ i.val * (MvPolynomial.X (σ i) : MvPolynomial (Fin l) K).totalDegree :=
                MvPolynomial.totalDegree_pow _ _
            _ ≤ i.val * 1 := by
                gcongr
                rw [MvPolynomial.totalDegree_X]
            _ = i.val := mul_one _
    _ = l * (l - 1) / 2 := by
          rw [Fin.sum_univ_eq_sum_range (fun x => x), Finset.sum_range_id]

/-- Dias da Silva–Hamidoune theorem over `ZMod p` for prime `p`. -/
theorem dias_da_silva_hamidoune {p : ℕ} [Fact p.Prime]
    (A : Finset (ZMod p)) (l : ℕ) (hl1 : 1 ≤ l) (hlA : l ≤ A.card) :
    min p (l * (A.card - l) + 1) ≤
      ((A.powersetCard l).image (fun T => ∑ x ∈ T, x)).card := by
  set R := (A.powersetCard l).image (fun T => ∑ x ∈ T, x)
  by_contra hlt
  push Not at hlt
  set m := min p (l * (A.card - l) + 1) - 1
  have hp_pos : 0 < p := (Fact.out : p.Prime).pos
  have hmin_pos : 1 ≤ min p (l * (A.card - l) + 1) := le_min hp_pos (Nat.succ_le_succ (Nat.zero_le _))
  have hm_lt_p : m < p := by omega
  have hm_le_prod : m ≤ l * (A.card - l) := by omega
  have hR_le_m : R.card ≤ m := by omega
  -- Pick C ⊇ R of cardinality m inside ZMod p
  have hcompl_card : m - R.card ≤ (Finset.univ \ R).card := by
    rw [Finset.card_sdiff, Finset.inter_univ, Finset.card_univ, ZMod.card]
    omega
  obtain ⟨E, hE_sub, hE_card⟩ := Finset.exists_subset_card_eq hcompl_card
  set C := R ∪ E
  have hdisj : Disjoint R E := Disjoint.mono_right hE_sub disjoint_sdiff_self_right
  have hC_card : C.card = m := by
    rw [Finset.card_union_of_disjoint hdisj, hE_card]; omega
  have hR_sub_C : R ⊆ C := Finset.subset_union_left
  -- Define P = det(vandermonde X) * ∏_{c ∈ C} (∑ X_i - C c)
  set V : MvPolynomial (Fin l) (ZMod p) :=
    (Matrix.vandermonde (fun i : Fin l => (MvPolynomial.X i : MvPolynomial (Fin l) (ZMod p)))).det
  set S : MvPolynomial (Fin l) (ZMod p) := ∑ i : Fin l, MvPolynomial.X i
  set P : MvPolynomial (Fin l) (ZMod p) := V * ∏ c ∈ C, (S - MvPolynomial.C c)
  -- Step 1: P vanishes on A^l
  have hP_zero : ∀ a : Fin l → ZMod p, (∀ i, a i ∈ A) → MvPolynomial.eval a P = 0 := by
    intro a ha
    rw [map_mul, mul_eq_zero]
    by_cases hinj : Function.Injective a
    · right
      rw [map_prod]
      have himg_mem : Finset.univ.image a ∈ A.powersetCard l := by
        rw [Finset.mem_powersetCard]
        refine ⟨fun x hx => ?_, ?_⟩
        · obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp hx; exact ha i
        · rw [Finset.card_image_of_injective _ hinj, Finset.card_univ, Fintype.card_fin]
      have hsum_mem : ∑ i : Fin l, a i ∈ C := by
        apply hR_sub_C
        rw [Finset.mem_image]
        refine ⟨Finset.univ.image a, himg_mem, ?_⟩
        rw [Finset.sum_image (fun i _ j _ h => hinj h)]
      refine Finset.prod_eq_zero hsum_mem ?_
      simp [S]
    · left
      rw [Function.Injective] at hinj
      push Not at hinj
      obtain ⟨i, j, hij_eq, hij_ne⟩ := hinj
      have hV_eval : MvPolynomial.eval a V = (Matrix.vandermonde a).det := by
        simp only [V]
        rw [RingHom.map_det]
        congr 1
        ext r c
        simp [Matrix.vandermonde_apply]
      rw [hV_eval, Matrix.det_vandermonde]
      rcases lt_or_gt_of_ne hij_ne with hlt_ij | hgt_ij
      · exact Finset.prod_eq_zero (Finset.mem_univ i)
          (Finset.prod_eq_zero (Finset.mem_Ioi.mpr hlt_ij) (by simp [hij_eq]))
      · exact Finset.prod_eq_zero (Finset.mem_univ j)
          (Finset.prod_eq_zero (Finset.mem_Ioi.mpr hgt_ij) (by simp [hij_eq]))
  -- Step 2: Choose exponents d_i
  set q₀ := m / l
  set r₀ := m % l
  have hqr : m = q₀ * l + r₀ := by rw [mul_comm]; exact (Nat.div_add_mod m l).symm
  have hr₀_lt : r₀ < l := Nat.mod_lt m (by omega)
  let d : Fin l → ℕ := fun i => i.val + q₀ + if l - r₀ ≤ i.val then 1 else 0
  have hd_strict : StrictMono d := by
    intro i j hij
    have : i.val < j.val := hij
    simp only [d]
    split_ifs <;> omega
  have hd_lt_A : ∀ i : Fin l, d i < A.card := by
    intro i
    simp only [d]
    have hi : i.val < l := i.isLt
    split_ifs with hif
    · -- here l - r₀ ≤ i.val < l, so r₀ ≥ 1, hence q₀ * l < m ≤ l * (A.card - l), so q₀ < A.card - l
      have hr1 : 1 ≤ r₀ := by omega
      have hq_lt : q₀ < A.card - l := by
        by_contra hge
        push Not at hge
        have : l * (A.card - l) ≤ q₀ * l := by nlinarith
        omega
      omega
    · have hq_le : q₀ ≤ A.card - l := by
        by_contra hgt
        push Not at hgt
        have : l * (A.card - l) + l ≤ q₀ * l := by nlinarith
        omega
      omega
  have hd_sum : ∑ i : Fin l, d i = l * (l - 1) / 2 + m := by
    have h1 : ∑ i : Fin l, d i =
        (∑ i : Fin l, i.val) + (∑ _i : Fin l, q₀) + ∑ i : Fin l, (if l - r₀ ≤ i.val then 1 else 0) := by
      simp only [d, Finset.sum_add_distrib]
    rw [h1]
    have hsum1 : ∑ i : Fin l, i.val = l * (l - 1) / 2 := by
      rw [Fin.sum_univ_eq_sum_range (fun x => x), Finset.sum_range_id]
    have hsum2 : ∑ _i : Fin l, q₀ = l * q₀ := by simp
    have hsum3 : ∑ i : Fin l, (if l - r₀ ≤ i.val then 1 else 0) = r₀ := by
      rw [Finset.sum_boole]
      have hcard_f : (Finset.univ.filter (fun i : Fin l => l - r₀ ≤ i.val)).card = r₀ := by
        have hbij : (Finset.univ.filter (fun i : Fin l => l - r₀ ≤ i.val)).card =
            (Finset.Ico (l - r₀) l).card := by
          refine Finset.card_bij (fun i _ => i.val) ?_ ?_ ?_
          · intro i hi
            rw [Finset.mem_filter] at hi
            exact Finset.mem_Ico.mpr ⟨hi.2, i.isLt⟩
          · intro i _ j _ h; exact Fin.ext h
          · intro k hk
            rw [Finset.mem_Ico] at hk
            exact ⟨⟨k, hk.2⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hk.1⟩, rfl⟩
        rw [hbij, Nat.card_Ico]; omega
      exact_mod_cast hcard_f
    rw [hsum1, hsum2, hsum3]
    nlinarith
  -- Step 3: totalDegree P ≤ ∑ d_i
  have hP_deg : P.totalDegree ≤ ∑ i : Fin l, d i := by
    rw [hd_sum]
    have hS_deg : S.totalDegree ≤ 1 := by
      refine le_trans (MvPolynomial.totalDegree_finsetSum _ _) ?_
      rw [Finset.sup_le_iff]; intro i _; rw [MvPolynomial.totalDegree_X]
    have hC_deg : (∏ c ∈ C, (S - MvPolynomial.C c)).totalDegree ≤ m := by
      rw [← hC_card]
      have h1 : (∏ c ∈ C, (S - MvPolynomial.C c)).totalDegree ≤
          ∑ c ∈ C, (S - MvPolynomial.C c).totalDegree := MvPolynomial.totalDegree_finsetProd _ _
      have h2 : ∑ c ∈ C, (S - MvPolynomial.C c).totalDegree ≤ ∑ _c ∈ C, 1 :=
        Finset.sum_le_sum fun c _ =>
          le_trans (MvPolynomial.totalDegree_sub _ _) (max_le hS_deg (by simp))
      simpa using le_trans h1 h2
    exact le_trans (MvPolynomial.totalDegree_mul _ _) (add_le_add totalDegree_vandermonde_le hC_deg)
  -- Step 4: Coefficient of ∏ X_i^{d_i} in P equals coeff in V * S^m, which is nonzero in ZMod p
  have hcoeff_eq : P.coeff (Finsupp.equivFunOnFinite.symm d) =
      (V * S ^ m).coeff (Finsupp.equivFunOnFinite.symm d) := by
    have hsub : P - V * S ^ m = V * (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m) := by ring
    have hcoeff0 : (P - V * S ^ m).coeff (Finsupp.equivFunOnFinite.symm d) = 0 := by
      rw [hsub]
      -- If totalDegree of (∏(S - c) - S^m) < m (or = 0), then totalDegree of product < l*(l-1)/2 + m = ∑ d_i
      have hdiff_deg : (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m).totalDegree < m ∨
          (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m) = 0 := by
        rw [← hC_card]
        -- reuse degree bound: prove every m' with sum ≥ C.card has coeff 0? Better: direct induction!
        clear hsub hP_deg hP_zero hR_sub_C hC_card
        induction C using Finset.induction_on with
        | empty => right; simp
        | @insert a T ha ih =>
          rw [Finset.prod_insert ha, Finset.card_insert_of_notMem ha, pow_succ']
          have hrewrite : (S - MvPolynomial.C a) * (∏ c ∈ T, (S - MvPolynomial.C c)) - S * S ^ T.card =
              S * (∏ c ∈ T, (S - MvPolynomial.C c) - S ^ T.card) -
                MvPolynomial.C a * ∏ c ∈ T, (S - MvPolynomial.C c) := by ring
          rw [hrewrite]
          left
          have hS_deg : S.totalDegree ≤ 1 := by
            refine le_trans (MvPolynomial.totalDegree_finsetSum _ _) ?_
            rw [Finset.sup_le_iff]; intro i _; rw [MvPolynomial.totalDegree_X]
          have hP_deg' : (∏ c ∈ T, (S - MvPolynomial.C c)).totalDegree ≤ T.card := by
            have h1 : (∏ c ∈ T, (S - MvPolynomial.C c)).totalDegree ≤
                ∑ c ∈ T, (S - MvPolynomial.C c).totalDegree := MvPolynomial.totalDegree_finsetProd _ _
            have h2 : ∑ c ∈ T, (S - MvPolynomial.C c).totalDegree ≤ ∑ _c ∈ T, 1 :=
              Finset.sum_le_sum fun c _ =>
                le_trans (MvPolynomial.totalDegree_sub _ _) (max_le hS_deg (by simp))
            simpa using le_trans h1 h2
          have h1 : (S * (∏ c ∈ T, (S - MvPolynomial.C c) - S ^ T.card)).totalDegree < T.card + 1 := by
            rcases ih with hlt' | h0
            · calc (S * (∏ c ∈ T, (S - MvPolynomial.C c) - S ^ T.card)).totalDegree
                  ≤ S.totalDegree + (∏ c ∈ T, (S - MvPolynomial.C c) - S ^ T.card).totalDegree :=
                    MvPolynomial.totalDegree_mul _ _
                _ < 1 + T.card := by omega
                _ = T.card + 1 := by omega
            · rw [h0, mul_zero, MvPolynomial.totalDegree_zero]; omega
          have h2 : (MvPolynomial.C a * ∏ c ∈ T, (S - MvPolynomial.C c)).totalDegree < T.card + 1 := by
            calc (MvPolynomial.C a * ∏ c ∈ T, (S - MvPolynomial.C c)).totalDegree
                ≤ (MvPolynomial.C a).totalDegree + (∏ c ∈ T, (S - MvPolynomial.C c)).totalDegree :=
                  MvPolynomial.totalDegree_mul _ _
              _ ≤ 0 + T.card := by simp [hP_deg']
              _ < T.card + 1 := by omega
          exact lt_of_le_of_lt (MvPolynomial.totalDegree_sub _ _) (max_lt h1 h2)
      rcases hdiff_deg with hlt_m | h0
      · by_contra hne
        have hle := MvPolynomial.le_totalDegree (MvPolynomial.mem_support_iff.mpr hne)
        have hmul_lt : (V * (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m)).totalDegree < ∑ i, d i := by
          rw [hd_sum]
          calc (V * (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m)).totalDegree
              ≤ V.totalDegree + (∏ c ∈ C, (S - MvPolynomial.C c) - S ^ m).totalDegree :=
                MvPolynomial.totalDegree_mul _ _
            _ < l * (l - 1) / 2 + m := by
                have hV_deg : V.totalDegree ≤ l * (l - 1) / 2 := totalDegree_vandermonde_le
                omega
        have hsum_d : (Finsupp.equivFunOnFinite.symm d).sum (fun _ e => e) = ∑ i, d i := by
          simp [Finsupp.sum_fintype]
        omega
      · rw [h0, mul_zero]; simp
    rw [MvPolynomial.coeff_sub] at hcoeff0
    exact sub_eq_zero.mp hcoeff0
  have hP_coeff_ne : P.coeff (Finsupp.equivFunOnFinite.symm d) ≠ 0 := by
    rw [hcoeff_eq]
    intro hzero
    have hmul := coeff_vandermonde_mul_sum_pow (K := ZMod p) d hd_sum
    rw [hzero, mul_zero] at hmul
    -- RHS is m! * det(vandermonde d) ≠ 0 in ZMod p
    have hm_ne : (m.factorial : ZMod p) ≠ 0 := by
      rw [Ne, ZMod.natCast_eq_zero_iff]
      intro hdvd
      have := (Nat.Prime.dvd_factorial (Fact.out : p.Prime)).mp hdvd
      omega
    have hA_le_p : A.card ≤ p := by
      calc A.card ≤ (Finset.univ : Finset (ZMod p)).card := Finset.card_le_univ A
        _ = p := ZMod.card p
    have hdet_ne : (Matrix.vandermonde (fun i : Fin l => (d i : ZMod p))).det ≠ 0 := by
      rw [Matrix.det_vandermonde]
      refine Finset.prod_ne_zero_iff.mpr fun i _ => Finset.prod_ne_zero_iff.mpr fun j hj => ?_
      have hlt_ij : i < j := Finset.mem_Ioi.mp hj
      have hlt_d : d i < d j := hd_strict hlt_ij
      have hdj_lt_p : d j < p := lt_of_lt_of_le (hd_lt_A j) hA_le_p
      have hsub_ne : ((d j - d i : ℕ) : ZMod p) ≠ 0 := by
        rw [Ne, ZMod.natCast_eq_zero_iff]
        intro hdvd
        have hpos : 0 < d j - d i := by omega
        have hle := Nat.le_of_dvd hpos hdvd
        omega
      rwa [Nat.cast_sub (le_of_lt hlt_d)] at hsub_ne
    exact mul_ne_zero hm_ne hdet_ne hmul.symm
  -- Step 5: Contradiction via Combinatorial Nullstellensatz!
  obtain ⟨a, ha_mem, ha_ne⟩ := combinatorial_nullstellensatz P d (fun _ => A) hP_deg hP_coeff_ne hd_lt_A
  exact ha_ne (hP_zero a ha_mem)

end DiasDaSilvaHamidoune

section GrahamSloanePurification

/-- Graham-Sloane distance-4 purification via Dias da Silva–Hamidoune, Hahn-Banach, and Abel summation. -/
theorem graham_sloane_purification
    {η C : ℝ} (hη0 : 0 < η) (hη1 : η < 1) (hC : 0 < C)
    {N M : ℕ} (hN_pos : 1 ≤ N)
    (hN1 : (20 * C) / η ^ 2 < (N : ℝ))
    (hN2 : 6 / η < (N : ℝ))
    (hN3 : 4 < N)
    (hM_le : (M : ℝ) ≤ C * (N : ℝ))
    (μ : Fin M → ℝ)
    (hμ_nonneg : ∀ k, 0 ≤ μ k)
    (hμ_le : ∀ k, μ k ≤ 1 - η)
    (hμ_sum : ∑ k, μ k = (N : ℝ)) :
    ∃ (F : Finset (Finset (Fin M))) (p : Finset (Fin M) → ℝ),
      (∀ S ∈ F, S.card = N) ∧
      (∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card ≤ N - 2) ∧
      (∀ S ∈ F, 0 ≤ p S) ∧
      (∑ S ∈ F, p S = 1) ∧
      (∀ k : Fin M, ∑ S ∈ F, (if k ∈ S then p S else 0) = μ k) := by
  -- Step 1: Parameter bounds
  have hN_le_M_eta : (N : ℝ) ≤ (M : ℝ) * (1 - η) := by
    calc (N : ℝ) = ∑ k : Fin M, μ k := hμ_sum.symm
      _ ≤ ∑ _k : Fin M, (1 - η) := Finset.sum_le_sum fun k _ => hμ_le k
      _ = (M : ℝ) * (1 - η) := by simp; ring
  have hM_pos : 0 < M := by
    by_contra h0
    have hM0 : M = 0 := by omega
    rw [hM0] at hN_le_M_eta
    simp at hN_le_M_eta
    have : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN_pos
    linarith
  set l : ℕ := Nat.floor (η * (N : ℝ) / 2)
  have hl_le_real : (l : ℝ) ≤ η * (N : ℝ) / 2 := Nat.floor_le (by positivity)
  have hl_gt_real : η * (N : ℝ) / 2 - 1 < (l : ℝ) := by
    have := Nat.lt_floor_add_one (η * (N : ℝ) / 2)
    linarith
  have hηN_gt_6 : 6 < η * (N : ℝ) := by
    have := (div_lt_iff₀ hη0).mp hN2
    linarith
  have hl_ge_2 : 2 ≤ l := by
    have : (2 : ℝ) < (l : ℝ) := by linarith
    exact_mod_cast le_of_lt this
  have hNl_le_M : N + l ≤ M := by
    have h1 : ((N + l : ℕ) : ℝ) < (M : ℝ) := by
      push_cast
      have h1_sub : 0 < 1 - η := by linarith
      have hM_ge : (N : ℝ) / (1 - η) ≤ (M : ℝ) := (div_le_iff₀ h1_sub).mpr hN_le_M_eta
      have hdiff : (N : ℝ) + η * (N : ℝ) / 2 < (N : ℝ) / (1 - η) := by
        rw [lt_div_iff₀ h1_sub]
        have hN_posR : (0 : ℝ) < N := by positivity
        nlinarith
      linarith
    exact_mod_cast le_of_lt h1
  have hl_le_N : l ≤ N := by
    have : (l : ℝ) ≤ (N : ℝ) := by nlinarith
    exact_mod_cast this
  -- Bertrand's postulate: prime p with M < p ≤ 2 * M
  obtain ⟨p, hp_prime, hM_lt_p, hp_le_2M⟩ := Nat.exists_prime_lt_and_le_two_mul M (by omega)
  haveI : Fact p.Prime := ⟨hp_prime⟩
  have hp_le_l2 : p ≤ l * l := by
    have h1 : (p : ℝ) ≤ ((l * l : ℕ) : ℝ) := by
      push_cast
      have hl_ge_third : η * (N : ℝ) / 3 < (l : ℝ) := by linarith
      have h2CN : 2 * C * (N : ℝ) < (η * (N : ℝ) / 3) ^ 2 := by
        have hN1' : 20 * C < η ^ 2 * (N : ℝ) := by
          have := (div_lt_iff₀ (sq_pos_of_pos hη0)).mp hN1
          linarith
        have hN_posR : (0 : ℝ) < N := by positivity
        nlinarith
      have hp_le_2CN : (p : ℝ) ≤ 2 * C * (N : ℝ) := by
        have hp2M : (p : ℝ) ≤ 2 * (M : ℝ) := by exact_mod_cast hp_le_2M
        nlinarith
      nlinarith
    exact_mod_cast h1
  -- Step 2: Define Graham-Sloane family F0
  let F0 : Finset (Finset (Fin M)) :=
    (Finset.univ.powersetCard N).filter (fun S => ∑ k ∈ S, (k.val : ZMod p) = 0)
  have hF0_card : ∀ S ∈ F0, S.card = N := by
    intro S hS
    exact (Finset.mem_powersetCard.mp (Finset.mem_filter.mp hS).1).2
  have hF0_dist : ∀ S ∈ F0, ∀ S' ∈ F0, S ≠ S' → (S ∩ S').card ≤ N - 2 := by
    intro S hS S' hS' hne
    have hSc : S.card = N := hF0_card S hS
    have hS'c : S'.card = N := hF0_card S' hS'
    have hSsum : ∑ k ∈ S, (k.val : ZMod p) = 0 := (Finset.mem_filter.mp hS).2
    have hS'sum : ∑ k ∈ S', (k.val : ZMod p) = 0 := (Finset.mem_filter.mp hS').2
    have hle_N : (S ∩ S').card ≤ N := hSc ▸ Finset.card_le_card Finset.inter_subset_left
    have hne_N : (S ∩ S').card ≠ N := by
      intro heq
      have hsub1 : S ∩ S' = S := Finset.eq_of_subset_of_card_le Finset.inter_subset_left (by omega)
      have hsub2 : S ∩ S' = S' := Finset.eq_of_subset_of_card_le Finset.inter_subset_right (by omega)
      exact hne (hsub1.symm.trans hsub2)
    have hne_N1 : (S ∩ S').card ≠ N - 1 := by
      intro heq
      have hdiff1 : (S \ S').card = 1 := by
        have := Finset.card_sdiff_add_card_inter S S'
        omega
      have hdiff2 : (S' \ S).card = 1 := by
        have := Finset.card_sdiff_add_card_inter S' S
        rw [Finset.inter_comm] at this
        omega
      obtain ⟨a, ha⟩ := Finset.card_eq_one.mp hdiff1
      obtain ⟨b, hb⟩ := Finset.card_eq_one.mp hdiff2
      have hsum1 : ∑ k ∈ S, (k.val : ZMod p) =
          (a.val : ZMod p) + ∑ k ∈ S ∩ S', (k.val : ZMod p) := by
        have hpart : (S \ S') ∪ (S ∩ S') = S := Finset.sdiff_union_inter S S'
        conv_lhs => rw [← hpart]
        rw [Finset.sum_union (Finset.disjoint_sdiff_inter S S'), ha, Finset.sum_singleton]
      have hsum2 : ∑ k ∈ S', (k.val : ZMod p) =
          (b.val : ZMod p) + ∑ k ∈ S ∩ S', (k.val : ZMod p) := by
        have hpart : (S' \ S) ∪ (S' ∩ S) = S' := Finset.sdiff_union_inter S' S
        conv_lhs => rw [← hpart]
        rw [Finset.sum_union (Finset.disjoint_sdiff_inter S' S), hb, Finset.sum_singleton, Finset.inter_comm]
      have hab_mod : (a.val : ZMod p) = (b.val : ZMod p) := by
        have h1 : (a.val : ZMod p) + ∑ k ∈ S ∩ S', (k.val : ZMod p) =
            (b.val : ZMod p) + ∑ k ∈ S ∩ S', (k.val : ZMod p) := by
          rw [← hsum1, ← hsum2, hSsum, hS'sum]
        exact add_right_cancel h1
      have hab : a = b := by
        apply Fin.ext
        have ha_lt : a.val < p := lt_trans a.isLt hM_lt_p
        have hb_lt : b.val < p := lt_trans b.isLt hM_lt_p
        have := congr_arg ZMod.val hab_mod
        rwa [ZMod.val_natCast_of_lt ha_lt, ZMod.val_natCast_of_lt hb_lt] at this
      have ha_in : a ∈ S \ S' := ha ▸ Finset.mem_singleton_self a
      have hb_in : b ∈ S' \ S := hb ▸ Finset.mem_singleton_self b
      rw [hab] at ha_in
      exact (Finset.mem_sdiff.mp ha_in).2 (Finset.mem_sdiff.mp hb_in).1
    omega
  -- Step 3: Show μ ∈ convexHull ℝ (ind '' F0) in (Fin M → ℝ)
  let ind : Finset (Fin M) → (Fin M → ℝ) := fun S k => if k ∈ S then 1 else 0
  let pts : Finset (Fin M → ℝ) := F0.image ind
  have hμ_mem : μ ∈ convexHull ℝ (pts : Set (Fin M → ℝ)) := by
    by_contra hnot
    have hclosed : IsClosed (convexHull ℝ (pts : Set (Fin M → ℝ))) :=
      (pts.finite_toSet.isCompact_convexHull ℝ).isClosed
    obtain ⟨f, u, hfu_lt, hfu_gt⟩ :=
      geometric_hahn_banach_point_closed (convex_convexHull ℝ _) hclosed hnot
    -- Define w k = -f (Pi.single k 1), so ∑ w k * x k = -f x!
    -- Wait: hfu_lt : f μ < u, hfu_gt : ∀ b ∈ K, u < f b.
    -- So for w k = -f (Pi.single k 1), ∑ w k * b k < -u < ∑ w k * μ k!
    let w₀ : Fin M → ℝ := fun k => -f (Pi.single k 1)
    have hf_eq : ∀ x : Fin M → ℝ, ∑ k : Fin M, w₀ k * x k = -f x := by
      intro x
      have hx : x = ∑ k : Fin M, x k • Pi.single k (1 : ℝ) := by
        ext j
        simp [Finset.sum_apply, Pi.single_apply]
      conv_rhs => rw [hx]
      rw [map_sum, ← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [map_smul, smul_eq_mul]
      simp [w₀]; ring
    -- Shift w₀ by its minimum so w ≥ 0
    have hne_univ : (Finset.univ : Finset (Fin M)).Nonempty :=
      ⟨⟨0, hM_pos⟩, Finset.mem_univ _⟩
    obtain ⟨k_min, _, hk_min⟩ := Finset.exists_min_image Finset.univ w₀ hne_univ
    let w : Fin M → ℝ := fun k => w₀ k - w₀ k_min
    have hw_nonneg : ∀ k, 0 ≤ w k := fun k => sub_nonneg.mpr (hk_min k (Finset.mem_univ k))
    -- Sort indices so w (π i) is antitone (decreasing)
    let π_asc : Equiv.Perm (Fin M) := Tuple.sort w
    let rev : Equiv.Perm (Fin M) := Fin.revPerm
    let π : Equiv.Perm (Fin M) := rev.trans π_asc
    have hw_anti : Antitone (fun i : Fin M => w (π i)) := by
      intro i j hij
      have hrev : rev j ≤ rev i := Fin.rev_le_rev.mpr hij
      exact Tuple.monotone_sort w hrev
    -- Build S ∈ F0 via Dias da Silva–Hamidoune on W = {π j | N - l ≤ j < N + l}
    let P_fin : Finset (Fin M) := Finset.univ.filter (fun i : Fin M => i.val < N - l)
    let W_fin : Finset (Fin M) := Finset.univ.filter (fun i : Fin M => N - l ≤ i.val ∧ i.val < N + l)
    let P_set : Finset (Fin M) := P_fin.image π
    let W_set : Finset (Fin M) := W_fin.image π
    have hP_card : P_set.card = N - l := by
      rw [Finset.card_image_of_injective _ π.injective]
      have hbij : P_fin.card = (Finset.range (N - l)).card := by
        refine Finset.card_bij (fun i _ => i.val) ?_ ?_ ?_
        · intro i hi; exact Finset.mem_range.mpr (Finset.mem_filter.mp hi).2
        · intro i _ j _ h; exact Fin.ext h
        · intro k hk
          rw [Finset.mem_range] at hk
          exact ⟨⟨k, by omega⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hk⟩, rfl⟩
      rw [hbij, Finset.card_range]
    have hW_card : W_set.card = 2 * l := by
      rw [Finset.card_image_of_injective _ π.injective]
      have hbij : W_fin.card = (Finset.Ico (N - l) (N + l)).card := by
        refine Finset.card_bij (fun i _ => i.val) ?_ ?_ ?_
        · intro i hi
          have := (Finset.mem_filter.mp hi).2
          exact Finset.mem_Ico.mpr this
        · intro i _ j _ h; exact Fin.ext h
        · intro k hk
          rw [Finset.mem_Ico] at hk
          exact ⟨⟨k, by omega⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hk⟩, rfl⟩
      rw [hbij, Nat.card_Ico]; omega
    have hPW_disj : Disjoint P_set W_set := by
      rw [Finset.disjoint_left]
      intro x hxP hxW
      obtain ⟨i, hiP, rfl⟩ := Finset.mem_image.mp hxP
      obtain ⟨j, hjW, hj_eq⟩ := Finset.mem_image.mp hxW
      have hij : i = j := π.injective hj_eq.symm
      subst hij
      have h1 := (Finset.mem_filter.mp hiP).2
      have h2 := (Finset.mem_filter.mp hjW).2
      omega
    -- Map W_set injectively into ZMod p
    let toZ : Fin M → ZMod p := fun k => (k.val : ZMod p)
    have htoZ_inj : Function.Injective toZ := by
      intro a b hab
      apply Fin.ext
      have ha_lt : a.val < p := lt_trans a.isLt hM_lt_p
      have hb_lt : b.val < p := lt_trans b.isLt hM_lt_p
      have := congr_arg ZMod.val hab
      rwa [ZMod.val_natCast_of_lt ha_lt, ZMod.val_natCast_of_lt hb_lt] at this
    let A : Finset (ZMod p) := W_set.image toZ
    have hA_card : A.card = 2 * l := by
      rw [Finset.card_image_of_injective _ htoZ_inj, hW_card]
    have hddsh := dias_da_silva_hamidoune A l (by omega) (by omega)
    rw [hA_card] at hddsh
    have hmin_eq : min p (l * (2 * l - l) + 1) = p := by
      rw [show 2 * l - l = l by omega]
      exact min_eq_left (by omega)
    rw [hmin_eq] at hddsh
    have himg_eq_univ : (A.powersetCard l).image (fun T => ∑ x ∈ T, x) = Finset.univ := by
      apply Finset.eq_univ_of_card
      exact le_antisymm (Finset.card_le_univ _) (by rwa [ZMod.card])
    -- Pick T_z ∈ A.powersetCard l summing to -(∑ k ∈ P_set, toZ k)
    set target : ZMod p := -(∑ k ∈ P_set, toZ k)
    have htarget_mem : target ∈ (A.powersetCard l).image (fun T => ∑ x ∈ T, x) := by
      rw [himg_eq_univ]; exact Finset.mem_univ target
    obtain ⟨Tz, hTz_mem, hTz_sum⟩ := Finset.mem_image.mp htarget_mem
    obtain ⟨hTz_sub, hTz_card⟩ := Finset.mem_powersetCard.mp hTz_mem
    -- Pull back Tz along toZ to T ⊆ W_set
    let T : Finset (Fin M) := W_set.filter (fun k => toZ k ∈ Tz)
    have hT_image : T.image toZ = Tz := by
      ext z
      simp only [Finset.mem_image, T, Finset.mem_filter]
      constructor
      · rintro ⟨k, ⟨_, hkz⟩, rfl⟩; exact hkz
      · intro hz
        obtain ⟨k, hkW, rfl⟩ := Finset.mem_image.mp (hTz_sub hz)
        exact ⟨k, ⟨hkW, hz⟩, rfl⟩
    have hT_card : T.card = l := by
      rw [← Finset.card_image_of_injective T htoZ_inj, hT_image, hTz_card]
    have hT_sub_W : T ⊆ W_set := Finset.filter_subset _ _
    have hT_sum : ∑ k ∈ T, toZ k = target := by
      rw [← hTz_sum, ← hT_image, Finset.sum_image (fun a _ b _ h => htoZ_inj h)]
    let S : Finset (Fin M) := P_set ∪ T
    have hPT_disj : Disjoint P_set T := Disjoint.mono_right hT_sub_W hPW_disj
    have hS_card : S.card = N := by
      rw [Finset.card_union_of_disjoint hPT_disj, hP_card, hT_card]; omega
    have hS_sum0 : ∑ k ∈ S, toZ k = 0 := by
      rw [Finset.sum_union hPT_disj, hT_sum]
      simp [target]
    have hS_in_F0 : S ∈ F0 :=
      Finset.mem_filter.mpr ⟨Finset.mem_powersetCard.mpr ⟨Finset.subset_univ _, hS_card⟩, hS_sum0⟩
    -- Step 4: Abel summation shows ∑ w k * (ind S k) ≥ ∑ w k * μ k
    let a_seq : Fin M → ℝ := fun i => ind S (π i) - μ (π i)
    let pref : ℕ → ℝ := fun t => ∑ i : Fin M, if i.val < t then a_seq i else 0
    have hpref_nonneg : ∀ t : ℕ, t ≤ M → 0 ≤ pref t := by
      intro t ht
      have hsplit : pref t =
          (∑ i : Fin M, if i.val < t then ind S (π i) else 0) -
          (∑ i : Fin M, if i.val < t then μ (π i) else 0) := by
        simp only [pref, a_seq, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        split_ifs <;> ring
      rw [hsplit, sub_nonneg]
      by_cases ht1 : t ≤ N - l
      · -- For every i < t, π i ∈ P_set ⊆ S, so ind S (π i) = 1 ≥ μ (π i)
        refine Finset.sum_le_sum fun i _ => ?_
        split_ifs with hi
        · have hmem : π i ∈ S :=
            Finset.mem_union_left T (Finset.mem_image.mpr ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by omega⟩, rfl⟩)
          simp only [ind, if_pos hmem]
          linarith [hμ_le (π i)]
        · exact le_rfl
      · by_cases ht2 : t < N + l
        · -- N - l < t < N + l: LHS ≥ N - l, RHS ≤ t * (1 - η) ≤ (N + l) * (1 - η) ≤ N - l
          have hLHS : ((N - l : ℕ) : ℝ) ≤ ∑ i : Fin M, if i.val < t then ind S (π i) else 0 := by
            have hsub : (∑ i : Fin M, if i.val < N - l then (1 : ℝ) else 0) ≤
                ∑ i : Fin M, if i.val < t then ind S (π i) else 0 := by
              refine Finset.sum_le_sum fun i _ => ?_
              split_ifs with h1 h2
              · have hmem : π i ∈ S :=
                  Finset.mem_union_left T (Finset.mem_image.mpr ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ _, h1⟩, rfl⟩)
                simp [ind, hmem]
              · omega
              · simp only [ind]; split_ifs <;> norm_num
              · exact le_rfl
            have hcnt : ∑ i : Fin M, (if i.val < N - l then (1 : ℝ) else 0) = ((N - l : ℕ) : ℝ) := by
              rw [Finset.sum_boole]
              have : (Finset.univ.filter (fun i : Fin M => i.val < N - l)).card = N - l := by
                have := hP_card
                rwa [Finset.card_image_of_injective _ π.injective] at this
              exact_mod_cast this
            linarith
          have hRHS : (∑ i : Fin M, if i.val < t then μ (π i) else 0) ≤ (t : ℝ) * (1 - η) := by
            calc (∑ i : Fin M, if i.val < t then μ (π i) else 0)
                ≤ ∑ i : Fin M, if i.val < t then (1 - η) else 0 := by
                  refine Finset.sum_le_sum fun i _ => ?_
                  split_ifs
                  · exact hμ_le (π i)
                  · exact le_rfl
              _ = (Finset.univ.filter (fun i : Fin M => i.val < t)).card * (1 - η) := by
                  rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
              _ = (t : ℝ) * (1 - η) := by
                  congr 1
                  have hbij : (Finset.univ.filter (fun i : Fin M => i.val < t)).card = (Finset.range t).card := by
                    refine Finset.card_bij (fun i _ => i.val) ?_ ?_ ?_
                    · intro i hi; exact Finset.mem_range.mpr (Finset.mem_filter.mp hi).2
                    · intro i _ j _ h; exact Fin.ext h
                    · intro k hk
                      rw [Finset.mem_range] at hk
                      exact ⟨⟨k, by omega⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hk⟩, rfl⟩
                  rw [hbij, Finset.card_range]
          have hkey : (t : ℝ) * (1 - η) ≤ ((N - l : ℕ) : ℝ) := by
            have ht_le : (t : ℝ) ≤ (N : ℝ) + (l : ℝ) := by exact_mod_cast le_of_lt ht2
            have h1_sub : 0 ≤ 1 - η := by linarith
            rw [Nat.cast_sub hl_le_N]
            nlinarith
          linarith
        · -- t ≥ N + l: all of S ⊆ {π i | i.val < N + l}, so LHS = N, RHS ≤ ∑_all μ = N
          have hLHS : ∑ i : Fin M, (if i.val < t then ind S (π i) else 0) = (N : ℝ) := by
            have hall : ∀ i : Fin M, (if i.val < t then ind S (π i) else 0) = ind S (π i) := by
              intro i
              split_ifs with hi
              · rfl
              · symm
                simp only [ind]
                rw [if_neg]
                intro hmem
                rcases Finset.mem_union.mp hmem with hP | hT
                · obtain ⟨j, hjP, hj_eq⟩ := Finset.mem_image.mp hP
                  have : j = i := π.injective hj_eq
                  subst this
                  have := (Finset.mem_filter.mp hjP).2
                  omega
                · obtain ⟨j, hjW, hj_eq⟩ := Finset.mem_image.mp (hT_sub_W hT)
                  have : j = i := π.injective hj_eq
                  subst this
                  have := (Finset.mem_filter.mp hjW).2
                  omega
            simp_rw [hall]
            rw [Equiv.sum_comp π (ind S)]
            simp only [ind, Finset.sum_boole]
            have : (Finset.univ.filter (fun k : Fin M => k ∈ S)).card = S.card := by
              congr 1; ext k; simp
            rw [this, hS_card]
          have hRHS : (∑ i : Fin M, if i.val < t then μ (π i) else 0) ≤ (N : ℝ) := by
            calc (∑ i : Fin M, if i.val < t then μ (π i) else 0)
                ≤ ∑ i : Fin M, μ (π i) := by
                  refine Finset.sum_le_sum fun i _ => ?_
                  split_ifs
                  · exact le_rfl
                  · exact hμ_nonneg (π i)
              _ = ∑ k : Fin M, μ k := Equiv.sum_comp π μ
              _ = (N : ℝ) := hμ_sum
          linarith
    -- Abel summation identity: ∑ i, w (π i) * a_seq i ≥ 0
    have habel : 0 ≤ ∑ i : Fin M, w (π i) * a_seq i := by
      let w' : ℕ → ℝ := fun j => if hj : j < M then w (π ⟨j, hj⟩) else 0
      have hw'_eq : ∀ i : Fin M, w (π i) = w' i.val := fun i => by simp [w', i.isLt]
      have hstep : ∀ k : ℕ, k ≤ M →
          ∑ i : Fin M, (if i.val < k then w' i.val * a_seq i else 0) =
            (if k = 0 then 0
             else w' (k - 1) * pref k +
               ∑ j ∈ Finset.range (k - 1), (w' j - w' (j + 1)) * pref (j + 1)) := by
        intro k hk
        induction k with
        | zero => simp
        | succ m ih =>
          simp only [Nat.succ_ne_zero, ↓reduceIte, Nat.add_sub_cancel]
          have hsplit_sum :
              ∑ i : Fin M, (if i.val < m + 1 then w' i.val * a_seq i else 0) =
                (∑ i : Fin M, if i.val < m then w' i.val * a_seq i else 0) +
                w' m * a_seq ⟨m, by omega⟩ := by
            have h1 : ∀ i : Fin M,
                (if i.val < m + 1 then w' i.val * a_seq i else 0) =
                  (if i.val < m then w' i.val * a_seq i else 0) +
                  (if i = ⟨m, by omega⟩ then w' i.val * a_seq i else 0) := by
              intro i
              by_cases h1 : i.val < m
              · have h2 : i.val < m + 1 := by omega
                have h3 : i ≠ ⟨m, by omega⟩ := fun h => by
                  have := congr_arg Fin.val h; simp at this; omega
                simp [h1, h2, h3]
              · by_cases h2 : i.val = m
                · have h3 : i = ⟨m, by omega⟩ := Fin.ext h2
                  have h4 : i.val < m + 1 := by omega
                  simp [h1, h3, h4]
                · have h3 : ¬ (i.val < m + 1) := by omega
                  have h4 : i ≠ ⟨m, by omega⟩ := fun h => h2 (congr_arg Fin.val h)
                  simp [h1, h3, h4]
            simp_rw [h1]
            rw [Finset.sum_add_distrib]
            simp
          have hpref_succ : pref (m + 1) = pref m + a_seq ⟨m, by omega⟩ := by
            have h1 : ∀ i : Fin M,
                (if i.val < m + 1 then a_seq i else 0) =
                  (if i.val < m then a_seq i else 0) + (if i = ⟨m, by omega⟩ then a_seq i else 0) := by
              intro i
              by_cases h1 : i.val < m
              · have h2 : i.val < m + 1 := by omega
                have h3 : i ≠ ⟨m, by omega⟩ := fun h => by
                  have := congr_arg Fin.val h; simp at this; omega
                simp [h1, h2, h3]
              · by_cases h2 : i.val = m
                · have h3 : i = ⟨m, by omega⟩ := Fin.ext h2
                  have h4 : i.val < m + 1 := by omega
                  simp [h1, h3, h4]
                · have h3 : ¬ (i.val < m + 1) := by omega
                  have h4 : i ≠ ⟨m, by omega⟩ := fun h => h2 (congr_arg Fin.val h)
                  simp [h1, h3, h4]
            simp only [pref]
            simp_rw [h1]
            rw [Finset.sum_add_distrib]
            simp
          rw [hsplit_sum, ih (by omega)]
          cases m with
          | zero =>
            have hp0 : pref 0 = 0 := by simp [pref]
            rw [hpref_succ, hp0]; simp
          | succ r =>
            simp only [Nat.succ_ne_zero, ↓reduceIte, Nat.add_sub_cancel]
            rw [hpref_succ, Finset.sum_range_succ]
            ring
      have hfull := hstep M le_rfl
      have hlhs : ∑ i : Fin M, (if i.val < M then w' i.val * a_seq i else 0) =
          ∑ i : Fin M, w (π i) * a_seq i :=
        Finset.sum_congr rfl fun i _ => by rw [if_pos i.isLt, hw'_eq]
      rw [hlhs] at hfull
      rw [hfull, if_neg (by omega)]
      refine add_nonneg (mul_nonneg ?_ (hpref_nonneg M le_rfl)) ?_
      · simp only [w', show M - 1 < M by omega, ↓reduceDIte]
        exact hw_nonneg _
      · refine Finset.sum_nonneg fun j hj => ?_
        rw [Finset.mem_range] at hj
        have hj1 : j < M := by omega
        have hj2 : j + 1 < M := by omega
        simp only [w', hj1, hj2, ↓reduceDIte]
        have hdiff : 0 ≤ w (π ⟨j, hj1⟩) - w (π ⟨j + 1, hj2⟩) :=
          sub_nonneg.mpr (hw_anti (show (⟨j, hj1⟩ : Fin M) ≤ ⟨j + 1, hj2⟩ from Nat.le_succ j))
        exact mul_nonneg hdiff (hpref_nonneg (j + 1) (by omega))
    -- Translate habel back to f (ind S) ≤ f μ, contradicting hfu_lt < u < f (ind S)
    have hdot_le : ∑ k : Fin M, w₀ k * μ k ≤ ∑ k : Fin M, w₀ k * ind S k := by
      have h1 : 0 ≤ ∑ k : Fin M, w k * (ind S k - μ k) := by
        rw [← Equiv.sum_comp π (fun k => w k * (ind S k - μ k))]
        exact habel
      have hsum_ind : ∑ k : Fin M, ind S k = (N : ℝ) := by
        simp only [ind, Finset.sum_boole]
        have : (Finset.univ.filter (fun k : Fin M => k ∈ S)).card = S.card := by
          congr 1; ext k; simp
        rw [this, hS_card]
      have hshift : ∑ k : Fin M, w k * (ind S k - μ k) =
          (∑ k : Fin M, w₀ k * ind S k) - (∑ k : Fin M, w₀ k * μ k) := by
        simp only [w, sub_mul, mul_sub, Finset.sum_sub_distrib, ← Finset.mul_sum, hsum_ind, hμ_sum]
        ring
      linarith
    rw [hf_eq μ, hf_eq (ind S)] at hdot_le
    have hS_in_K : ind S ∈ convexHull ℝ (pts : Set (Fin M → ℝ)) :=
      subset_convexHull ℝ _ (Finset.mem_coe.mpr (Finset.mem_image_of_mem ind hS_in_F0))
    have hgt := hfu_gt (ind S) hS_in_K
    linarith
  -- Step 5: Extract convex combination weights from Finset.convexHull_eq
  rw [Finset.convexHull_eq] at hμ_mem
  obtain ⟨w_pts, hw_nonneg, hw_sum, hcm⟩ := hμ_mem
  -- Pull back weights from pts = F0.image ind to F0 (ind is injective!)
  have hind_inj : Function.Injective ind := by
    intro S₁ S₂ h
    ext k
    have hk := congr_fun h k
    simp only [ind] at hk
    by_cases h1 : k ∈ S₁ <;> by_cases h2 : k ∈ S₂ <;> simp [h1, h2] at hk ⊢
  let p_wt : Finset (Fin M) → ℝ := fun S => w_pts (ind S)
  refine ⟨F0, p_wt, hF0_card, hF0_dist, ?_, ?_, ?_⟩
  · intro S hS
    exact hw_nonneg (ind S) (Finset.mem_image_of_mem ind hS)
  · rw [← hw_sum]
    symm
    exact Finset.sum_image (fun a _ b _ h => hind_inj h)
  · intro k
    have hcm_k := congr_fun hcm k
    rw [Finset.centerMass_eq_of_sum_1 _ _ hw_sum] at hcm_k
    simp only [id, Finset.sum_apply, Pi.smul_apply, smul_eq_mul] at hcm_k
    rw [← hcm_k]
    symm
    rw [Finset.sum_image (fun a _ b _ h => hind_inj h)]
    refine Finset.sum_congr rfl fun S _ => ?_
    simp only [p_wt, ind]
    split_ifs <;> ring

end GrahamSloanePurification

end PC005584Aux.Comb

end Mod1_Comb

section Mod2b_Harriman

open MeasureTheory Filter Topology PC005584
open scoped BigOperators ENNReal ContDiff


namespace PC005584Aux.Harriman

/-! ### Genuine Sobolev H¹ predicate (`C^∞_c` test functions, `ContDiff ℝ (↑(⊤ : ℕ∞))`) -/

/-- Genuine weak-gradient condition tested against all `C^∞_c` functions (`ContDiff ℝ (↑(⊤ : ℕ∞))`).
Note: `Challenge.lean`'s `H1.weak_gradient` writes `ContDiff ℝ ⊤` (analytic `ω` in Lean 4.35).
`IsTrueH1 u` implies `u.weak_gradient` because `ContDiff ℝ ⊤ → ContDiff ℝ (↑(⊤ : ℕ∞))`. -/
def IsTrueH1 {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜] (u : H1 ι 𝕜) : Prop :=
  ∀ (k : ι) (φ : Space ι → ℝ),
    ContDiff ℝ (↑(⊤ : ℕ∞)) φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) =
        -(∫ x, φ x • u.gradient k x)

lemma IsTrueH1.weak_gradient_top {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    {u : H1 ι 𝕜} (hu : IsTrueH1 u) :
    ∀ (k : ι) (φ : Space ι → ℝ),
      ContDiff ℝ ⊤ φ → HasCompactSupport φ →
        (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) =
          -(∫ x, φ x • u.gradient k x) :=
  fun k φ hφ hcs => hu k φ (hφ.of_le le_top) hcs

/-! ### Section 1: Basic H1 helpers (zero, real-to-complex lift, smooth product rules) -/

def h1Zero {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜] : H1 ι 𝕜 where
  value := 0
  gradient := fun _ => 0
  value_memLp := MemLp.zero
  gradient_memLp := fun _ => MemLp.zero
  weak_gradient := fun _ _ _ _ => by simp

lemma h1Zero_isTrueH1 {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜] :
    IsTrueH1 (h1Zero (ι := ι) (𝕜 := 𝕜)) := fun _ _ _ _ => by simp [h1Zero]

private lemma hasCompactSupport_fderiv_dir {ι : Type} [Fintype ι] [DecidableEq ι]
    {φ : Space ι → ℝ} (hsupp : HasCompactSupport φ) (k : ι) :
    HasCompactSupport (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) := by
  refine HasCompactSupport.of_support_subset_isCompact hsupp.isCompact ?_
  intro x hx
  by_contra hx'
  have hzero : φ =ᶠ[nhds x] 0 := by
    filter_upwards [(isClosed_tsupport φ).isOpen_compl.mem_nhds hx'] with y hy
    exact image_eq_zero_of_notMem_tsupport hy
  have hdf : fderiv ℝ φ x = 0 := by rw [hzero.fderiv_eq]; simp
  exact hx (by simp [hdf])

private lemma one_le_infty : (1 : WithTop ℕ∞) ≤ (↑(⊤ : ℕ∞) : WithTop ℕ∞) := by
  exact_mod_cast (le_top : (1 : ℕ∞) ≤ ⊤)

private lemma memLp_real_smul_bdd {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    {g : Space ι → 𝕜} (hg : MemLp g 2 volume) {f : Space ι → ℝ}
    (hf_m : AEStronglyMeasurable f volume) (C : ℝ) (hC : ∀ x, ‖f x‖ ≤ C) :
    MemLp (fun x => f x • g x) 2 volume := by
  have hdom : MemLp (fun x => max C 0 * ‖g x‖) 2 volume := hg.norm.const_mul (max C 0)
  refine hdom.mono' (hf_m.smul hg.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
  rw [norm_smul]
  exact mul_le_mul_of_nonneg_right ((hC x).trans (le_max_left C 0)) (norm_nonneg _)

private lemma memLp_complex_mul_bdd {ι : Type} [Fintype ι] [DecidableEq ι]
    {g : Space ι → ℂ} (hg : MemLp g 2 volume) {f : Space ι → ℂ}
    (hf_m : AEStronglyMeasurable f volume) (C : ℝ) (hC : ∀ x, ‖f x‖ ≤ C) :
    MemLp (fun x => f x * g x) 2 volume := by
  have hdom : MemLp (fun x => max C 0 * ‖g x‖) 2 volume := hg.norm.const_mul (max C 0)
  refine hdom.mono' (hf_m.mul hg.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
  rw [norm_mul]
  exact mul_le_mul_of_nonneg_right ((hC x).trans (le_max_left C 0)) (norm_nonneg _)

private lemma memLp_integrable_real_smul {ι : Type} [Fintype ι] [DecidableEq ι]
    {𝕜 : Type} [RCLike 𝕜] {f : Space ι → ℝ} {g : Space ι → 𝕜}
    (hf : MemLp f 2 volume) (hg : MemLp g 2 volume) :
    Integrable (fun x => f x • g x) volume := by
  have h1 : MemLp (fun x => (f x : 𝕜)) 2 volume := by
    simpa [Function.comp_def] using (RCLike.ofRealCLM (K := 𝕜)).comp_memLp' hf
  exact (h1.integrable_mul hg).congr (ae_of_all _ fun x => by simp [RCLike.real_smul_eq_coe_mul])

def h1OfReal {ι : Type} [Fintype ι] [DecidableEq ι] (u : H1 ι ℝ) : H1 ι ℂ where
  value := fun x => (u.value x : ℂ)
  gradient := fun k x => (u.gradient k x : ℂ)
  value_memLp := by simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' u.value_memLp
  gradient_memLp := fun k => by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' (u.gradient_memLp k)
  weak_gradient := fun k φ hφ hsupp => by
    have h1 : (fun x => (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (u.value x : ℂ)) =
        fun x => Complex.ofRealCLM ((fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) := by
      ext x; simp [Complex.real_smul]
    have h2 : (fun x => φ x • (u.gradient k x : ℂ)) =
        fun x => Complex.ofRealCLM (φ x • u.gradient k x) := by
      ext x; simp [Complex.real_smul]
    have hderiv_cs := hasCompactSupport_fderiv_dir hsupp k
    have hderiv_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
      (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
    have hint1 : Integrable (fun x => (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) volume :=
      memLp_integrable_real_smul (hderiv_cont.memLp_of_hasCompactSupport hderiv_cs) u.value_memLp
    have hint2 : Integrable (fun x => φ x • u.gradient k x) volume :=
      memLp_integrable_real_smul (hφ.continuous.memLp_of_hasCompactSupport hsupp) (u.gradient_memLp k)
    rw [h1, h2, Complex.ofRealCLM.integral_comp_comm hint1,
      Complex.ofRealCLM.integral_comp_comm hint2, ← map_neg, u.weak_gradient k φ hφ hsupp]

lemma h1OfReal_isTrueH1 {ι : Type} [Fintype ι] [DecidableEq ι] {u : H1 ι ℝ} (hu : IsTrueH1 u) :
    IsTrueH1 (h1OfReal u) := fun k φ hφ hsupp => by
  have h1 : (fun x => (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (u.value x : ℂ)) =
      fun x => Complex.ofRealCLM ((fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) := by
    ext x; simp [Complex.real_smul]
  have h2 : (fun x => φ x • (u.gradient k x : ℂ)) =
      fun x => Complex.ofRealCLM (φ x • u.gradient k x) := by
    ext x; simp [Complex.real_smul]
  have hderiv_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hint1 : Integrable (fun x => (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) volume :=
    memLp_integrable_real_smul (hderiv_cont.memLp_of_hasCompactSupport hderiv_cs) u.value_memLp
  have hint2 : Integrable (fun x => φ x • u.gradient k x) volume :=
    memLp_integrable_real_smul (hφ.continuous.memLp_of_hasCompactSupport hsupp) (u.gradient_memLp k)
  simp only [h1OfReal]
  rw [h1, h2, Complex.ofRealCLM.integral_comp_comm hint1,
    Complex.ofRealCLM.integral_comp_comm hint2, ← map_neg, hu k φ hφ hsupp]

def h1MulSmoothReal {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    (u : H1 ι 𝕜) (hu : IsTrueH1 u) (f : Space ι → ℝ) (hf : ContDiff ℝ (↑(⊤ : ℕ∞)) f)
    (Cf Cdf : ℝ) (hf_bd : ∀ x, ‖f x‖ ≤ Cf)
    (hdf_bd : ∀ k x, ‖fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)‖ ≤ Cdf) : H1 ι 𝕜 where
  value := fun x => f x • u.value x
  gradient := fun k x => (fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)) • u.value x + f x • u.gradient k x
  value_memLp := memLp_real_smul_bdd u.value_memLp hf.continuous.aestronglyMeasurable Cf hf_bd
  gradient_memLp := fun k =>
    (memLp_real_smul_bdd u.value_memLp
      ((hf.continuous_fderiv (by simp)).clm_apply continuous_const).aestronglyMeasurable Cdf (hdf_bd k)).add
      (memLp_real_smul_bdd (u.gradient_memLp k) hf.continuous.aestronglyMeasurable Cf hf_bd)
  weak_gradient := fun k φ hφ hsupp => by
    let e := EuclideanSpace.basisFun ι ℝ k
    have hφ' : ContDiff ℝ (↑(⊤ : ℕ∞)) φ := hφ.of_le le_top
    have hψ_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x => φ x * f x) := hφ'.mul hf
    have hψ_cs : HasCompactSupport (fun x => φ x * f x) := hsupp.mul_right
    have hprod : ∀ x, fderiv ℝ (fun y => φ y * f y) x e =
        (fderiv ℝ φ x e) * f x + φ x * (fderiv ℝ f x e) := fun x => by
      have h1 : HasFDerivAt (fun y => φ y * f y)
          (φ x • fderiv ℝ f x + f x • fderiv ℝ φ x) x :=
        (hφ'.differentiable (by simp) x).hasFDerivAt.mul (hf.differentiable (by simp) x).hasFDerivAt
      rw [h1.fderiv]; simp [mul_comm, add_comm]
    have hwg := hu k (fun x => φ x * f x) hψ_cd hψ_cs
    have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
    have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
      (hφ'.continuous_fderiv (by simp)).clm_apply continuous_const
    have hderiv_f_cont : Continuous (fun x => fderiv ℝ f x e) :=
      (hf.continuous_fderiv (by simp)).clm_apply continuous_const
    have hint_A : Integrable (fun x => (fderiv ℝ φ x e) • (f x • u.value x)) volume :=
      memLp_integrable_real_smul (hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs)
        (memLp_real_smul_bdd u.value_memLp hf.continuous.aestronglyMeasurable Cf hf_bd)
    have hint_B : Integrable (fun x => φ x • ((fderiv ℝ f x e) • u.value x)) volume :=
      memLp_integrable_real_smul (hφ'.continuous.memLp_of_hasCompactSupport hsupp)
        (memLp_real_smul_bdd u.value_memLp hderiv_f_cont.aestronglyMeasurable Cdf (hdf_bd k))
    have hint_C : Integrable (fun x => φ x • (f x • u.gradient k x)) volume :=
      memLp_integrable_real_smul (hφ'.continuous.memLp_of_hasCompactSupport hsupp)
        (memLp_real_smul_bdd (u.gradient_memLp k) hf.continuous.aestronglyMeasurable Cf hf_bd)
    have hLHS : (∫ x, fderiv ℝ (fun y => φ y * f y) x e • u.value x) =
        (∫ x, (fderiv ℝ φ x e) • (f x • u.value x)) +
        (∫ x, φ x • ((fderiv ℝ f x e) • u.value x)) := by
      rw [← integral_add hint_A hint_B]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      dsimp only
      rw [hprod x, add_smul, mul_smul, mul_smul]
    have hRHS : (∫ x, (φ x * f x) • u.gradient k x) =
        ∫ x, φ x • (f x • u.gradient k x) := by
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      dsimp only; rw [mul_smul]
    rw [hLHS, hRHS] at hwg
    have hsplit : (∫ x, φ x • ((fderiv ℝ f x e) • u.value x + f x • u.gradient k x)) =
        (∫ x, φ x • ((fderiv ℝ f x e) • u.value x)) + (∫ x, φ x • (f x • u.gradient k x)) := by
      simp_rw [smul_add]
      exact integral_add hint_B hint_C
    rw [hsplit]
    exact (eq_sub_of_add_eq hwg).trans (by abel)

lemma h1MulSmoothReal_isTrueH1 {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]
    (u : H1 ι 𝕜) (hu : IsTrueH1 u) (f : Space ι → ℝ) (hf : ContDiff ℝ (↑(⊤ : ℕ∞)) f)
    (Cf Cdf : ℝ) (hf_bd : ∀ x, ‖f x‖ ≤ Cf)
    (hdf_bd : ∀ k x, ‖fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)‖ ≤ Cdf) :
    IsTrueH1 (h1MulSmoothReal u hu f hf Cf Cdf hf_bd hdf_bd) := fun k φ hφ hsupp => by
  let e := EuclideanSpace.basisFun ι ℝ k
  have hψ_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x => φ x * f x) := hφ.mul hf
  have hψ_cs : HasCompactSupport (fun x => φ x * f x) := hsupp.mul_right
  have hprod : ∀ x, fderiv ℝ (fun y => φ y * f y) x e =
      (fderiv ℝ φ x e) * f x + φ x * (fderiv ℝ f x e) := fun x => by
    have h1 : HasFDerivAt (fun y => φ y * f y)
        (φ x • fderiv ℝ f x + f x • fderiv ℝ φ x) x :=
      (hφ.differentiable (by simp) x).hasFDerivAt.mul (hf.differentiable (by simp) x).hasFDerivAt
    rw [h1.fderiv]; simp [mul_comm, add_comm]
  have hwg := hu k (fun x => φ x * f x) hψ_cd hψ_cs
  have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hderiv_f_cont : Continuous (fun x => fderiv ℝ f x e) :=
    (hf.continuous_fderiv (by simp)).clm_apply continuous_const
  have hint_A : Integrable (fun x => (fderiv ℝ φ x e) • (f x • u.value x)) volume :=
    memLp_integrable_real_smul (hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs)
      (memLp_real_smul_bdd u.value_memLp hf.continuous.aestronglyMeasurable Cf hf_bd)
  have hint_B : Integrable (fun x => φ x • ((fderiv ℝ f x e) • u.value x)) volume :=
    memLp_integrable_real_smul (hφ.continuous.memLp_of_hasCompactSupport hsupp)
      (memLp_real_smul_bdd u.value_memLp hderiv_f_cont.aestronglyMeasurable Cdf (hdf_bd k))
  have hint_C : Integrable (fun x => φ x • (f x • u.gradient k x)) volume :=
    memLp_integrable_real_smul (hφ.continuous.memLp_of_hasCompactSupport hsupp)
      (memLp_real_smul_bdd (u.gradient_memLp k) hf.continuous.aestronglyMeasurable Cf hf_bd)
  have hLHS : (∫ x, fderiv ℝ (fun y => φ y * f y) x e • u.value x) =
      (∫ x, (fderiv ℝ φ x e) • (f x • u.value x)) +
      (∫ x, φ x • ((fderiv ℝ f x e) • u.value x)) := by
    rw [← integral_add hint_A hint_B]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    dsimp only; rw [hprod x, add_smul, mul_smul, mul_smul]
  have hRHS : (∫ x, (φ x * f x) • u.gradient k x) =
      ∫ x, φ x • (f x • u.gradient k x) := by
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    dsimp only; rw [mul_smul]
  rw [hLHS, hRHS] at hwg
  simp only [h1MulSmoothReal]
  have hsplit : (∫ x, φ x • ((fderiv ℝ f x e) • u.value x + f x • u.gradient k x)) =
      (∫ x, φ x • ((fderiv ℝ f x e) • u.value x)) + (∫ x, φ x • (f x • u.gradient k x)) := by
    simp_rw [smul_add]
    exact integral_add hint_B hint_C
  rw [hsplit]
  exact (eq_sub_of_add_eq hwg).trans (by abel)

private lemma h1MulSmoothComplex_true {ι : Type} [Fintype ι] [DecidableEq ι]
    (u : H1 ι ℂ) (hu : IsTrueH1 u) (f : Space ι → ℂ) (hf : ContDiff ℝ (↑(⊤ : ℕ∞)) f)
    (Cf Cdf : ℝ) (hf_bd : ∀ x, ‖f x‖ ≤ Cf)
    (hdf_bd : ∀ k x, ‖fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)‖ ≤ Cdf) :
    ∀ (k : ι) (φ : Space ι → ℝ), ContDiff ℝ (↑(⊤ : ℕ∞)) φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (f x * u.value x)) =
        -(∫ x, φ x • ((fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)) * u.value x + f x * u.gradient k x)) := by
  intro k φ hφ hsupp
  let e := EuclideanSpace.basisFun ι ℝ k
  let fre : Space ι → ℝ := fun x => (f x).re
  let fim : Space ι → ℝ := fun x => (f x).im
  have hfre_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) fre := (Complex.reCLM.contDiff.of_le le_top).comp hf
  have hfim_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) fim := (Complex.imCLM.contDiff.of_le le_top).comp hf
  have hfre_fd : ∀ x v, fderiv ℝ fre x v = (fderiv ℝ f x v).re := fun x v => by
    have h : HasFDerivAt fre (Complex.reCLM.comp (fderiv ℝ f x)) x :=
      Complex.reCLM.hasFDerivAt.comp x (hf.differentiable (by simp) x).hasFDerivAt
    rw [h.fderiv]; rfl
  have hfim_fd : ∀ x v, fderiv ℝ fim x v = (fderiv ℝ f x v).im := fun x v => by
    have h : HasFDerivAt fim (Complex.imCLM.comp (fderiv ℝ f x)) x :=
      Complex.imCLM.hasFDerivAt.comp x (hf.differentiable (by simp) x).hasFDerivAt
    rw [h.fderiv]; rfl
  have hfre_bd : ∀ x, ‖fre x‖ ≤ Cf := fun x => (Complex.abs_re_le_norm (f x)).trans (hf_bd x)
  have hfim_bd : ∀ x, ‖fim x‖ ≤ Cf := fun x => (Complex.abs_im_le_norm (f x)).trans (hf_bd x)
  have hdfre_bd : ∀ j x, ‖fderiv ℝ fre x (EuclideanSpace.basisFun ι ℝ j)‖ ≤ Cdf := fun j x => by
    rw [hfre_fd]; exact (Complex.abs_re_le_norm _).trans (hdf_bd j x)
  have hdfim_bd : ∀ j x, ‖fderiv ℝ fim x (EuclideanSpace.basisFun ι ℝ j)‖ ≤ Cdf := fun j x => by
    rw [hfim_fd]; exact (Complex.abs_im_le_norm _).trans (hdf_bd j x)
  let ure := h1MulSmoothReal u hu fre hfre_cd Cf Cdf hfre_bd hdfre_bd
  let uim := h1MulSmoothReal u hu fim hfim_cd Cf Cdf hfim_bd hdfim_bd
  have hure := h1MulSmoothReal_isTrueH1 u hu fre hfre_cd Cf Cdf hfre_bd hdfre_bd k φ hφ hsupp
  have huim := h1MulSmoothReal_isTrueH1 u hu fim hfim_cd Cf Cdf hfim_bd hdfim_bd k φ hφ hsupp
  have hval : ∀ x, f x * u.value x = ure.value x + Complex.I * uim.value x := fun x => by
    simp only [ure, uim, h1MulSmoothReal, Complex.real_smul, fre, fim]
    have hdecomp : f x = ((f x).re : ℂ) + ((f x).im : ℂ) * Complex.I := (Complex.re_add_im (f x)).symm
    conv_lhs => rw [hdecomp]
    ring
  have hgrad : ∀ x, (fderiv ℝ f x e) * u.value x + f x * u.gradient k x =
      ure.gradient k x + Complex.I * uim.gradient k x := fun x => by
    simp only [ure, uim, h1MulSmoothReal, Complex.real_smul, hfre_fd, hfim_fd, fre, fim]
    have hd1 : fderiv ℝ f x e = ((fderiv ℝ f x e).re : ℂ) + ((fderiv ℝ f x e).im : ℂ) * Complex.I :=
      (Complex.re_add_im _).symm
    have hd2 : f x = ((f x).re : ℂ) + ((f x).im : ℂ) * Complex.I := (Complex.re_add_im _).symm
    conv_lhs => rw [hd1, hd2]
    ring
  have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hφ_L2 : MemLp φ 2 volume := hφ.continuous.memLp_of_hasCompactSupport hsupp
  have hdφ_L2 : MemLp (fun x => fderiv ℝ φ x e) 2 volume :=
    hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs
  have hLHS_eq : (∫ x, (fderiv ℝ φ x e) • (f x * u.value x)) =
      (∫ x, (fderiv ℝ φ x e) • ure.value x) + Complex.I * (∫ x, (fderiv ℝ φ x e) • uim.value x) := by
    rw [← integral_const_mul, ← integral_add (memLp_integrable_real_smul hdφ_L2 ure.value_memLp)
      ((memLp_integrable_real_smul hdφ_L2 uim.value_memLp).const_mul Complex.I)]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    dsimp only; rw [hval x, smul_add, Complex.real_smul, Complex.real_smul, Complex.real_smul]; ring
  have hRHS_eq : (∫ x, φ x • ((fderiv ℝ f x e) * u.value x + f x * u.gradient k x)) =
      (∫ x, φ x • ure.gradient k x) + Complex.I * (∫ x, φ x • uim.gradient k x) := by
    rw [← integral_const_mul, ← integral_add (memLp_integrable_real_smul hφ_L2 (ure.gradient_memLp k))
      ((memLp_integrable_real_smul hφ_L2 (uim.gradient_memLp k)).const_mul Complex.I)]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    dsimp only; rw [hgrad x, smul_add, Complex.real_smul, Complex.real_smul, Complex.real_smul]; ring
  rw [hLHS_eq, hRHS_eq, hure, huim]; ring

def h1MulSmoothComplex {ι : Type} [Fintype ι] [DecidableEq ι]
    (u : H1 ι ℂ) (hu : IsTrueH1 u) (f : Space ι → ℂ) (hf : ContDiff ℝ (↑(⊤ : ℕ∞)) f)
    (Cf Cdf : ℝ) (hf_bd : ∀ x, ‖f x‖ ≤ Cf)
    (hdf_bd : ∀ k x, ‖fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)‖ ≤ Cdf) : H1 ι ℂ where
  value := fun x => f x * u.value x
  gradient := fun k x => (fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)) * u.value x + f x * u.gradient k x
  value_memLp := memLp_complex_mul_bdd u.value_memLp hf.continuous.aestronglyMeasurable Cf hf_bd
  gradient_memLp := fun k =>
    (memLp_complex_mul_bdd u.value_memLp
      ((hf.continuous_fderiv (by simp)).clm_apply continuous_const).aestronglyMeasurable Cdf (hdf_bd k)).add
      (memLp_complex_mul_bdd (u.gradient_memLp k) hf.continuous.aestronglyMeasurable Cf hf_bd)
  weak_gradient := fun k φ hφ hsupp =>
    h1MulSmoothComplex_true u hu f hf Cf Cdf hf_bd hdf_bd k φ (hφ.of_le le_top) hsupp

lemma h1MulSmoothComplex_isTrueH1 {ι : Type} [Fintype ι] [DecidableEq ι]
    (u : H1 ι ℂ) (hu : IsTrueH1 u) (f : Space ι → ℂ) (hf : ContDiff ℝ (↑(⊤ : ℕ∞)) f)
    (Cf Cdf : ℝ) (hf_bd : ∀ x, ‖f x‖ ≤ Cf)
    (hdf_bd : ∀ k x, ‖fderiv ℝ f x (EuclideanSpace.basisFun ι ℝ k)‖ ≤ Cdf) :
    IsTrueH1 (h1MulSmoothComplex u hu f hf Cf Cdf hf_bd hdf_bd) :=
  h1MulSmoothComplex_true u hu f hf Cf Cdf hf_bd hdf_bd

/-! ### Section 2: General Mollification in L¹ and L² on Finite-Dimensional Normed Spaces -/

section Mollifier

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] [FiniteDimensional ℝ E]
  [MeasureSpace E] [BorelSpace E] [HasContDiffBump E]
  [(volume : Measure E).IsAddHaarMeasure]

private def stdBump (r : ℝ) (hr : 0 < r) : ContDiffBump (0 : E) where
  rIn := r / 2
  rOut := r
  rIn_pos := by linarith
  rIn_lt_rOut := by linarith

private def stdKernel (r : ℝ) (hr : 0 < r) : E → ℝ :=
  (stdBump (E := E) r hr).normed volume

private lemma stdKernel_nonneg (r : ℝ) (hr : 0 < r) (x : E) : 0 ≤ stdKernel r hr x := by
  unfold stdKernel
  rw [ContDiffBump.normed_def]
  exact div_nonneg (stdBump r hr).nonneg (le_of_lt (stdBump r hr).integral_pos)

private lemma stdKernel_integral (r : ℝ) (hr : 0 < r) : ∫ x : E, stdKernel r hr x = 1 :=
  (stdBump (E := E) r hr).integral_normed

private lemma stdKernel_contDiff (r : ℝ) (hr : 0 < r) :
    ContDiff ℝ (↑(⊤ : ℕ∞)) (stdKernel (E := E) r hr) :=
  (stdBump (E := E) r hr).contDiff_normed

private lemma stdKernel_hasCompactSupport (r : ℝ) (hr : 0 < r) :
    HasCompactSupport (stdKernel (E := E) r hr) :=
  (stdBump (E := E) r hr).hasCompactSupport_normed

private lemma stdKernel_integrable (r : ℝ) (hr : 0 < r) : Integrable (stdKernel (E := E) r hr) volume :=
  (stdKernel_contDiff r hr).continuous.integrable_of_hasCompactSupport (stdKernel_hasCompactSupport r hr)

private lemma stdKernel_lintegral (r : ℝ) (hr : 0 < r) :
    ∫⁻ x : E, ENNReal.ofReal (stdKernel r hr x) = 1 := by
  rw [← ofReal_integral_eq_lintegral_ofReal (stdKernel_integrable r hr)
    (ae_of_all _ (stdKernel_nonneg r hr)), stdKernel_integral r hr, ENNReal.ofReal_one]

private lemma stdKernel_eq_zero_of_le_norm (r : ℝ) (hr : 0 < r) {x : E} (hx : r ≤ ‖x‖) :
    stdKernel r hr x = 0 := by
  by_contra hne
  have hmem : x ∈ Function.support (stdKernel (E := E) r hr) := hne
  rw [stdKernel, ContDiffBump.support_normed_eq] at hmem
  simp only [stdBump, Metric.mem_ball, dist_zero_right] at hmem
  linarith

private def moll (r : ℝ) (hr : 0 < r) (g : E → ℝ) : E → ℝ :=
  convolution (stdKernel (E := E) r hr) g (ContinuousLinearMap.lsmul ℝ ℝ) volume

omit [FiniteDimensional ℝ E] [BorelSpace E] [(volume : Measure E).IsAddHaarMeasure] in
private lemma moll_apply (r : ℝ) (hr : 0 < r) (g : E → ℝ) (x : E) :
    moll r hr g x = ∫ y : E, stdKernel r hr y * g (x - y) := by
  simp [moll, convolution]

private lemma moll_contDiff (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : LocallyIntegrable g volume) :
    ContDiff ℝ (↑(⊤ : ℕ∞)) (moll r hr g) :=
  (stdKernel_hasCompactSupport r hr).contDiff_convolution_left (ContinuousLinearMap.lsmul ℝ ℝ)
    (stdKernel_contDiff r hr) hg

private lemma moll_fderiv_apply (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : LocallyIntegrable g volume)
    (x v : E) :
    fderiv ℝ (moll r hr g) x v = ∫ y : E, (fderiv ℝ (stdKernel r hr) y v) * g (x - y) := by
  have hfd := (stdKernel_hasCompactSupport r hr).hasFDerivAt_convolution_left
    (ContinuousLinearMap.lsmul ℝ ℝ) ((stdKernel_contDiff r hr).of_le one_le_infty) hg x
  change (fderiv ℝ (convolution (stdKernel (E := E) r hr) g (ContinuousLinearMap.lsmul ℝ ℝ) volume) x) v = _
  rw [hfd.fderiv]
  have hcs : HasCompactSupport (fderiv ℝ (stdKernel (E := E) r hr)) := by
    refine HasCompactSupport.of_support_subset_isCompact
      (stdKernel_hasCompactSupport (E := E) r hr).isCompact ?_
    intro y hy
    by_contra hy'
    have hzero : stdKernel (E := E) r hr =ᶠ[nhds y] 0 := by
      filter_upwards [(isClosed_tsupport _).isOpen_compl.mem_nhds hy'] with z hz
      exact image_eq_zero_of_notMem_tsupport hz
    have h0 : fderiv ℝ (stdKernel (E := E) r hr) y = 0 := by rw [hzero.fderiv_eq]; simp
    exact hy h0
  have hcont : Continuous (fderiv ℝ (stdKernel (E := E) r hr)) :=
    (stdKernel_contDiff (E := E) r hr).continuous_fderiv (by simp)
  have hint := hcs.convolutionExists_left
    (ContinuousLinearMap.precompL E (ContinuousLinearMap.lsmul ℝ ℝ)) hcont hg x
  have hconv := ContinuousLinearMap.integral_apply hint v
  simpa [convolution, ContinuousLinearMap.precompL_apply] using hconv

private lemma quasiMeasurePreserving_sub_prod :
    QuasiMeasurePreserving (fun p : E × E => p.1 - p.2) (volume.prod volume) volume := by
  let e : E × E ≃ᵐ E × E :=
    { toFun := fun p => (p.1 - p.2, p.2)
      invFun := fun p => (p.1 + p.2, p.2)
      left_inv := fun p => by simp
      right_inv := fun p => by simp
      measurable_toFun := (measurable_fst.sub measurable_snd).prodMk measurable_snd
      measurable_invFun := (measurable_fst.add measurable_snd).prodMk measurable_snd }
  have he_mp : MeasurePreserving e (volume.prod volume) (volume.prod volume) := by
    refine ⟨e.measurable, ?_⟩
    symm
    refine Measure.prod_eq fun s t hs ht => ?_
    rw [Measure.map_apply e.measurable (hs.prod ht), Measure.prod_apply_symm (e.measurable (hs.prod ht))]
    have hsec : ∀ y : E, volume ((fun x => (x, y)) ⁻¹' (e ⁻¹' (s ×ˢ t))) =
        t.indicator (fun _ => volume s) y := by
      intro y
      by_cases hy : y ∈ t
      · rw [Set.indicator_of_mem hy]
        have hpre : (fun x => (x, y)) ⁻¹' (e ⁻¹' (s ×ˢ t)) = (fun x => x - y) ⁻¹' s := by
          ext x; simp [e, hy]
        rw [hpre]
        exact (measurePreserving_sub_right volume y).measure_preimage hs.nullMeasurableSet
      · rw [Set.indicator_of_notMem hy]
        have hpre : (fun x => (x, y)) ⁻¹' (e ⁻¹' (s ×ˢ t)) = ∅ := by ext x; simp [e, hy]
        rw [hpre, measure_empty]
    simp_rw [hsec]
    rw [lintegral_indicator ht, lintegral_const, Measure.restrict_apply_univ, mul_comm]
  exact Measure.quasiMeasurePreserving_fst.comp he_mp.quasiMeasurePreserving

/-- Jensen / Cauchy-Schwarz for a nonnegative probability kernel `ρ` with `∫ ρ = 1`. -/
private lemma sq_integral_mul_le {ρ h : E → ℝ}
    (hρ_nn : ∀ y, 0 ≤ ρ y) (hρ_int : Integrable ρ volume) (hρ_one : ∫ y, ρ y = 1)
    (hh1 : Integrable (fun y => ρ y * h y) volume)
    (hh2 : Integrable (fun y => ρ y * h y ^ 2) volume) :
    (∫ y, ρ y * h y) ^ 2 ≤ ∫ y, ρ y * h y ^ 2 := by
  set a : ℝ := ∫ y, ρ y * h y
  have hnn : 0 ≤ ∫ y, ρ y * (h y - a) ^ 2 :=
    integral_nonneg fun y => mul_nonneg (hρ_nn y) (sq_nonneg _)
  have hexp : (∫ y, ρ y * (h y - a) ^ 2) =
      (∫ y, ρ y * h y ^ 2) - 2 * a * (∫ y, ρ y * h y) + a ^ 2 * (∫ y, ρ y) := by
    have h1 : (fun y => ρ y * (h y - a) ^ 2) =
        fun y => (ρ y * h y ^ 2 - (2 * a) * (ρ y * h y)) + a ^ 2 * ρ y := by ext y; ring
    have hsub_int : Integrable (fun y => ρ y * h y ^ 2 - (2 * a) * (ρ y * h y)) volume :=
      hh2.sub (hh1.const_mul (2 * a))
    rw [h1, integral_add hsub_int (hρ_int.const_mul (a ^ 2)),
      integral_sub hh2 (hh1.const_mul (2 * a)), integral_const_mul, integral_const_mul]
  rw [hexp, hρ_one] at hnn
  have : a = ∫ y, ρ y * h y := rfl
  linarith

private lemma eLpNorm_two_eq (f : E → ℝ) (hf : AEStronglyMeasurable f volume) :
    eLpNorm f 2 volume = (∫⁻ x : E, ‖f x‖ₑ ^ (2 : ℝ)) ^ (1 / (2 : ℝ)) := by
  rw [eLpNorm_eq_eLpNorm' (by norm_num) (by norm_num) hf, eLpNorm'_eq_lintegral_enorm]
  simp

/-- Translation continuity in `L^p` (`1 ≤ p < ∞`). -/
private lemma eLpNorm_comp_sub_tendsto_zero {p : ℝ≥0∞} (hp1 : 1 ≤ p) (hp_top : p ≠ ⊤)
    {g : E → ℝ} (hg : MemLp g p volume) :
    ∀ ε : ℝ, 0 < ε → ∃ δ : ℝ, 0 < δ ∧
      ∀ y : E, ‖y‖ < δ → eLpNorm (fun x => g (x - y) - g x) p volume ≤ ENNReal.ofReal ε := by
  intro ε hε
  have hp0 : p ≠ 0 := (lt_of_lt_of_le zero_lt_one hp1).ne'
  have hε3 : 0 < ε / 3 := by linarith
  obtain ⟨h, hcs, hgh, hcont, hh_Lp⟩ :=
    hg.exists_hasCompactSupport_eLpNorm_sub_le hp_top (ENNReal.ofReal_pos.mpr hε3).ne'
  obtain ⟨R, hR⟩ := hcs.isCompact.isBounded.subset_closedBall (0 : E)
  set R' : ℝ := max R 0 + 1
  set B : Set E := Metric.closedBall (0 : E) R'
  have hB_meas : MeasurableSet B := measurableSet_closedBall
  have hB_lt : volume B < ⊤ := (isCompact_closedBall (0 : E) R').measure_lt_top
  have hvol_pow_lt : (volume B) ^ (1 / p.toReal) < ⊤ :=
    ENNReal.rpow_lt_top_of_nonneg (by positivity) hB_lt.ne
  set Mvol : ℝ := ((volume B) ^ (1 / p.toReal)).toReal + 1
  have hMvol_pos : 0 < Mvol := by positivity
  have hη_pos : 0 < (ε / 3) / Mvol := div_pos hε3 hMvol_pos
  have huc : UniformContinuous h := hcs.uniformContinuous_of_continuous hcont
  rw [Metric.uniformContinuous_iff] at huc
  obtain ⟨δ₀, hδ₀_pos, hδ₀⟩ := huc ((ε / 3) / Mvol) hη_pos
  refine ⟨min δ₀ 1, lt_min hδ₀_pos one_pos, fun y hy => ?_⟩
  have hy1 : ‖y‖ < 1 := lt_of_lt_of_le hy (min_le_right _ _)
  have hy0 : ‖y‖ < δ₀ := lt_of_lt_of_le hy (min_le_left _ _)
  have htr : eLpNorm (fun x => g (x - y) - h (x - y)) p volume ≤ ENNReal.ofReal (ε / 3) := by
    have heq : eLpNorm (fun x => g (x - y) - h (x - y)) p volume = eLpNorm (g - h) p volume :=
      eLpNorm_comp_measurePreserving (hg.sub hh_Lp).aestronglyMeasurable
        (measurePreserving_sub_right volume y)
    rw [heq]; exact hgh
  have hrev : eLpNorm (fun x => h x - g x) p volume ≤ ENNReal.ofReal (ε / 3) := by
    have heq : (fun x => h x - g x) = -(g - h) := by ext x; simp
    rw [heq, eLpNorm_neg]; exact hgh
  have hmid : eLpNorm (fun x => h (x - y) - h x) p volume ≤ ENNReal.ofReal (ε / 3) := by
    have hpt : ∀ x : E, ‖h (x - y) - h x‖ ≤
        ((ε / 3) / Mvol) * B.indicator (fun _ => (1 : ℝ)) x := by
      intro x
      by_cases hx : x ∈ B
      · rw [Set.indicator_of_mem hx, mul_one]
        have hd : dist (x - y) x < δ₀ := by simpa [dist_eq_norm] using hy0
        exact le_of_lt (by simpa [Real.dist_eq] using hδ₀ hd)
      · rw [Set.indicator_of_notMem hx, mul_zero]
        have hx_norm : R' < ‖x‖ := by
          simpa [B, Metric.mem_closedBall, dist_zero_right] using hx
        have hx_not : x ∉ tsupport h := by
          intro hmem
          have := hR hmem
          simp only [Metric.mem_closedBall, dist_zero_right] at this
          have : R ≤ max R 0 := le_max_left _ _
          linarith
        have hxy_not : x - y ∉ tsupport h := by
          intro hmem
          have h1 := hR hmem
          simp only [Metric.mem_closedBall, dist_zero_right] at h1
          have h2 : ‖x‖ ≤ ‖x - y‖ + ‖y‖ := by simpa using norm_add_le (x - y) y
          have : R ≤ max R 0 := le_max_left _ _
          linarith
        rw [image_eq_zero_of_notMem_tsupport hx_not, image_eq_zero_of_notMem_tsupport hxy_not,
          sub_self, norm_zero]
    have hle1 : eLpNorm (fun x => h (x - y) - h x) p volume ≤
        eLpNorm (fun x => ((ε / 3) / Mvol) * B.indicator (fun _ => (1 : ℝ)) x) p volume :=
      eLpNorm_mono_ae (((hcont.comp (continuous_id.sub continuous_const)).sub hcont).aestronglyMeasurable)
        (ae_of_all _ fun x => by
          rw [Real.norm_of_nonneg (mul_nonneg hη_pos.le (Set.indicator_nonneg (fun _ _ => zero_le_one) _))]
          exact hpt x)
    have hle2 : eLpNorm (fun x => ((ε / 3) / Mvol) * B.indicator (fun _ => (1 : ℝ)) x) p volume =
        ENNReal.ofReal ((ε / 3) / Mvol) * (volume B) ^ (1 / p.toReal) := by
      have hsc : (fun x => ((ε / 3) / Mvol) * B.indicator (fun _ => (1 : ℝ)) x) =
          ((ε / 3) / Mvol) • B.indicator (fun _ => (1 : ℝ)) := by ext x; simp [smul_eq_mul]
      rw [hsc, eLpNorm_const_smul, eLpNorm_indicator_const hB_meas.nullMeasurableSet hp0 hp_top]
      simp [Real.enorm_eq_ofReal hη_pos.le]
    rw [hle2] at hle1
    refine hle1.trans ?_
    have hvol_le : (volume B) ^ (1 / p.toReal) ≤ ENNReal.ofReal Mvol := by
      rw [← ENNReal.ofReal_toReal hvol_pow_lt.ne]
      exact ENNReal.ofReal_le_ofReal (by simp [Mvol])
    calc ENNReal.ofReal ((ε / 3) / Mvol) * (volume B) ^ (1 / p.toReal)
        ≤ ENNReal.ofReal ((ε / 3) / Mvol) * ENNReal.ofReal Mvol := by gcongr
      _ = ENNReal.ofReal (((ε / 3) / Mvol) * Mvol) := (ENNReal.ofReal_mul hη_pos.le).symm
      _ = ENNReal.ofReal (ε / 3) := by rw [div_mul_cancel₀ _ hMvol_pos.ne']
  have hsplit : (fun x => g (x - y) - g x) =
      (fun x => g (x - y) - h (x - y)) + ((fun x => h (x - y) - h x) + (fun x => h x - g x)) := by
    ext x; simp
  rw [hsplit]
  calc eLpNorm ((fun x => g (x - y) - h (x - y)) +
        ((fun x => h (x - y) - h x) + (fun x => h x - g x))) p volume
      ≤ eLpNorm (fun x => g (x - y) - h (x - y)) p volume +
          eLpNorm ((fun x => h (x - y) - h x) + (fun x => h x - g x)) p volume :=
        eLpNorm_add_le hp1
    _ ≤ eLpNorm (fun x => g (x - y) - h (x - y)) p volume +
          (eLpNorm (fun x => h (x - y) - h x) p volume + eLpNorm (fun x => h x - g x) p volume) := by
        gcongr; exact eLpNorm_add_le hp1
    _ ≤ ENNReal.ofReal (ε / 3) + (ENNReal.ofReal (ε / 3) + ENNReal.ofReal (ε / 3)) :=
        add_le_add htr (add_le_add hmid hrev)
    _ = ENNReal.ofReal ε := by
        rw [← ENNReal.ofReal_add hε3.le hε3.le, ← ENNReal.ofReal_add hε3.le (by linarith)]
        congr 1; ring

private lemma moll_eLpNorm_two_le (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : MemLp g 2 volume) :
    eLpNorm (moll r hr g) 2 volume ≤ eLpNorm g 2 volume := by
  have hcont_moll : Continuous (moll r hr g) :=
    (moll_contDiff r hr (hg.locallyIntegrable (by norm_num))).continuous
  have hker_L2 : MemLp (stdKernel (E := E) r hr) 2 volume :=
    (stdKernel_contDiff r hr).continuous.memLp_of_hasCompactSupport (stdKernel_hasCompactSupport r hr)
  obtain ⟨Cker, hCker⟩ := (stdKernel_contDiff (E := E) r hr).continuous.bounded_above_of_compact_support
    (stdKernel_hasCompactSupport r hr)
  have hpt : ∀ x : E, ‖moll r hr g x‖ₑ ^ (2 : ℝ) ≤
      ∫⁻ y : E, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y)‖ₑ ^ (2 : ℝ) := by
    intro x
    have hg_shift : MemLp (fun y => g (x - y)) 2 volume :=
      hg.comp_measurePreserving (Measure.measurePreserving_sub_left volume x)
    have hh1 : Integrable (fun y => stdKernel r hr y * g (x - y)) volume :=
      hker_L2.integrable_mul hg_shift
    have hh2 : Integrable (fun y => stdKernel r hr y * g (x - y) ^ 2) volume := by
      have hg2 : Integrable (fun y => g (x - y) ^ 2) volume := hg_shift.integrable_sq
      refine (hg2.const_mul (max Cker 0)).mono'
        (((stdKernel_contDiff r hr).continuous.aestronglyMeasurable).mul hg2.aestronglyMeasurable)
        (ae_of_all _ fun y => ?_)
      rw [Real.norm_of_nonneg (mul_nonneg (stdKernel_nonneg r hr y) (sq_nonneg _))]
      exact mul_le_mul_of_nonneg_right ((le_trans (le_abs_self _) (hCker y)).trans (le_max_left _ _)) (sq_nonneg _)
    have hsq : (moll r hr g x) ^ 2 ≤ ∫ y, stdKernel r hr y * g (x - y) ^ 2 := by
      rw [moll_apply]
      exact sq_integral_mul_le (stdKernel_nonneg r hr) (stdKernel_integrable r hr)
        (stdKernel_integral r hr) hh1 hh2
    have h1 : ‖moll r hr g x‖ₑ ^ (2 : ℝ) = ENNReal.ofReal ((moll r hr g x) ^ 2) := by
      rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast,
        Real.enorm_eq_ofReal_abs, ← ENNReal.ofReal_pow (abs_nonneg _), sq_abs]
    rw [h1]
    refine (ENNReal.ofReal_le_ofReal hsq).trans ?_
    rw [ofReal_integral_eq_lintegral_ofReal hh2 (ae_of_all _ fun y => mul_nonneg (stdKernel_nonneg r hr y) (sq_nonneg _))]
    refine lintegral_mono fun y => ?_
    rw [ENNReal.ofReal_mul (stdKernel_nonneg r hr y)]
    congr 1
    rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast,
      Real.enorm_eq_ofReal_abs, ← ENNReal.ofReal_pow (abs_nonneg _), sq_abs]
  have hmeas_prod : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2) * ‖g (p.1 - p.2)‖ₑ ^ (2 : ℝ))
      (volume.prod volume) := by
    have h1 : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2)) (volume.prod volume) :=
      ((ENNReal.continuous_ofReal.comp ((stdKernel_contDiff r hr).continuous.comp continuous_snd)).measurable).aemeasurable
    exact h1.mul ((hg.aestronglyMeasurable.enorm.pow_const 2).comp_quasiMeasurePreserving quasiMeasurePreserving_sub_prod)
  have hg_fin : (∫⁻ x : E, ‖g x‖ₑ ^ (2 : ℝ)) < ⊤ := by
    have hi := hg.eLpNorm_lt_top
    rw [eLpNorm_lt_top_iff_lintegral_rpow_enorm_lt_top (by norm_num) (by norm_num)
      hg.aestronglyMeasurable] at hi
    simpa [ENNReal.toReal_ofNat] using hi
  have hlint_le : (∫⁻ x, ‖moll r hr g x‖ₑ ^ (2 : ℝ)) ≤ ∫⁻ x, ‖g x‖ₑ ^ (2 : ℝ) := by
    calc ∫⁻ x, ‖moll r hr g x‖ₑ ^ (2 : ℝ)
        ≤ ∫⁻ x, ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y)‖ₑ ^ (2 : ℝ) :=
          lintegral_mono hpt
      _ = ∫⁻ y, ∫⁻ x, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y)‖ₑ ^ (2 : ℝ) :=
          lintegral_lintegral_swap hmeas_prod
      _ = ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ∫⁻ x, ‖g (x - y)‖ₑ ^ (2 : ℝ) := by
          refine lintegral_congr fun y => lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ = (∫⁻ y, ENNReal.ofReal (stdKernel r hr y)) * ∫⁻ x, ‖g x‖ₑ ^ (2 : ℝ) := by
          have htr : ∀ y : E, (∫⁻ x, ‖g (x - y)‖ₑ ^ (2 : ℝ)) = ∫⁻ x, ‖g x‖ₑ ^ (2 : ℝ) := fun y =>
            (measurePreserving_sub_right volume y).lintegral_comp_emb
              (MeasurableEquiv.subRight y).measurableEmbedding (fun z => ‖g z‖ₑ ^ (2 : ℝ))
          simp_rw [htr]
          rw [lintegral_mul_const' _ _ hg_fin.ne]
      _ = ∫⁻ x, ‖g x‖ₑ ^ (2 : ℝ) := by rw [stdKernel_lintegral r hr, one_mul]
  rw [eLpNorm_two_eq _ hcont_moll.aestronglyMeasurable, eLpNorm_two_eq _ hg.aestronglyMeasurable]
  exact ENNReal.rpow_le_rpow hlint_le (by norm_num)

private lemma moll_memLp_two (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : MemLp g 2 volume) :
    MemLp (moll r hr g) 2 volume :=
  (moll_eLpNorm_two_le r hr hg).trans_lt hg.eLpNorm_lt_top

private lemma moll_sub_eLpNorm_two_le (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : MemLp g 2 volume)
    {M : ℝ} (hM : 0 ≤ M)
    (hbound : ∀ y : E, ‖y‖ < r → eLpNorm (fun x => g (x - y) - g x) 2 volume ≤ ENNReal.ofReal M) :
    eLpNorm (moll r hr g - g) 2 volume ≤ ENNReal.ofReal M := by
  have hcont_moll : Continuous (moll r hr g) :=
    (moll_contDiff r hr (hg.locallyIntegrable (by norm_num))).continuous
  have hker_L2 : MemLp (stdKernel (E := E) r hr) 2 volume :=
    (stdKernel_contDiff r hr).continuous.memLp_of_hasCompactSupport (stdKernel_hasCompactSupport r hr)
  obtain ⟨Cker, hCker⟩ := (stdKernel_contDiff (E := E) r hr).continuous.bounded_above_of_compact_support
    (stdKernel_hasCompactSupport r hr)
  have hpt : ∀ x : E, ‖(moll r hr g - g) x‖ₑ ^ (2 : ℝ) ≤
      ∫⁻ y : E, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ ^ (2 : ℝ) := by
    intro x
    have hg_shift : MemLp (fun y => g (x - y)) 2 volume :=
      hg.comp_measurePreserving (Measure.measurePreserving_sub_left volume x)
    have hh1 : Integrable (fun y => stdKernel r hr y * (g (x - y) - g x)) volume := by
      have hsub : (fun y => stdKernel r hr y * (g (x - y) - g x)) =
          fun y => stdKernel r hr y * g (x - y) - g x * stdKernel r hr y := by ext y; ring
      rw [hsub]
      exact (hker_L2.integrable_mul hg_shift).sub ((stdKernel_integrable r hr).const_mul (g x))
    have hh2 : Integrable (fun y => stdKernel r hr y * (g (x - y) - g x) ^ 2) volume := by
      have hbd : ∀ y, (g (x - y) - g x) ^ 2 ≤ 2 * g (x - y) ^ 2 + 2 * (g x) ^ 2 := fun y => by
        nlinarith [sq_nonneg (g (x - y) + g x)]
      have hdom1 : Integrable (fun y => stdKernel r hr y * (2 * g (x - y) ^ 2)) volume := by
        have hg2 : Integrable (fun y => g (x - y) ^ 2) volume := hg_shift.integrable_sq
        refine (hg2.const_mul (2 * max Cker 0)).mono'
          (((stdKernel_contDiff (E := E) r hr).continuous.aestronglyMeasurable).mul
            (hg2.aestronglyMeasurable.const_mul 2)) (ae_of_all _ fun y => ?_)
        rw [Real.norm_of_nonneg (mul_nonneg (stdKernel_nonneg r hr y) (by positivity))]
        have hC : stdKernel r hr y ≤ max Cker 0 := (le_abs_self _).trans ((hCker y).trans (le_max_left _ _))
        nlinarith [sq_nonneg (g (x - y))]
      have hdom2 : Integrable (fun y => stdKernel r hr y * (2 * (g x) ^ 2)) volume :=
        (stdKernel_integrable (E := E) r hr).mul_const _
      refine (hdom1.add hdom2).mono'
        (((stdKernel_contDiff r hr).continuous.aestronglyMeasurable).mul
          ((hg_shift.aestronglyMeasurable.sub aestronglyMeasurable_const).pow 2))
        (ae_of_all _ fun y => ?_)
      rw [Real.norm_of_nonneg (mul_nonneg (stdKernel_nonneg r hr y) (sq_nonneg _))]
      have := mul_le_mul_of_nonneg_left (hbd y) (stdKernel_nonneg r hr y)
      dsimp only [Pi.add_apply]; linarith
    have hdiff : (moll r hr g - g) x = ∫ y, stdKernel r hr y * (g (x - y) - g x) := by
      simp only [Pi.sub_apply, moll_apply]
      have hsub : (fun y => stdKernel r hr y * (g (x - y) - g x)) =
          fun y => stdKernel r hr y * g (x - y) - g x * stdKernel r hr y := by ext y; ring
      have hmul1 : Integrable (fun y => stdKernel r hr y * g (x - y)) volume :=
        hker_L2.integrable_mul hg_shift
      rw [hsub, integral_sub hmul1 ((stdKernel_integrable r hr).const_mul (g x)),
        integral_const_mul, stdKernel_integral r hr, mul_one]
    have hsq : ((moll r hr g - g) x) ^ 2 ≤ ∫ y, stdKernel r hr y * (g (x - y) - g x) ^ 2 := by
      rw [hdiff]
      exact sq_integral_mul_le (stdKernel_nonneg r hr) (stdKernel_integrable r hr)
        (stdKernel_integral r hr) hh1 hh2
    have h1 : ‖(moll r hr g - g) x‖ₑ ^ (2 : ℝ) = ENNReal.ofReal (((moll r hr g - g) x) ^ 2) := by
      rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast,
        Real.enorm_eq_ofReal_abs, ← ENNReal.ofReal_pow (abs_nonneg _), sq_abs]
    rw [h1]
    refine (ENNReal.ofReal_le_ofReal hsq).trans ?_
    rw [ofReal_integral_eq_lintegral_ofReal hh2 (ae_of_all _ fun y => mul_nonneg (stdKernel_nonneg r hr y) (sq_nonneg _))]
    refine lintegral_mono fun y => ?_
    rw [ENNReal.ofReal_mul (stdKernel_nonneg r hr y)]
    congr 1
    rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast,
      Real.enorm_eq_ofReal_abs, ← ENNReal.ofReal_pow (abs_nonneg _), sq_abs]
  have hmeas_prod : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2) *
      ‖g (p.1 - p.2) - g p.1‖ₑ ^ (2 : ℝ)) (volume.prod volume) := by
    have h1 : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2)) (volume.prod volume) :=
      ((ENNReal.continuous_ofReal.comp ((stdKernel_contDiff r hr).continuous.comp continuous_snd)).measurable).aemeasurable
    have hg1 : AEStronglyMeasurable (fun p : E × E => g (p.1 - p.2)) (volume.prod volume) :=
      hg.aestronglyMeasurable.comp_quasiMeasurePreserving quasiMeasurePreserving_sub_prod
    have hg2 : AEStronglyMeasurable (fun p : E × E => g p.1) (volume.prod volume) :=
      hg.aestronglyMeasurable.comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_fst
    exact h1.mul ((hg1.sub hg2).enorm.pow_const 2)
  have hlint_le : ∫⁻ x, ‖(moll r hr g - g) x‖ₑ ^ (2 : ℝ) ≤ ENNReal.ofReal M ^ (2 : ℝ) := by
    calc ∫⁻ x, ‖(moll r hr g - g) x‖ₑ ^ (2 : ℝ)
        ≤ ∫⁻ x, ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ ^ (2 : ℝ) :=
          lintegral_mono hpt
      _ = ∫⁻ y, ∫⁻ x, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ ^ (2 : ℝ) :=
          lintegral_lintegral_swap hmeas_prod
      _ = ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ∫⁻ x, ‖g (x - y) - g x‖ₑ ^ (2 : ℝ) := by
          refine lintegral_congr fun y => lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ ≤ ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ENNReal.ofReal M ^ (2 : ℝ) := by
          refine lintegral_mono fun y => ?_
          by_cases hy : ‖y‖ < r
          · gcongr
            have hby := hbound y hy
            have hae_sub : AEStronglyMeasurable (fun x => g (x - y) - g x) volume :=
              (hg.aestronglyMeasurable.comp_measurePreserving (measurePreserving_sub_right volume y)).sub
                hg.aestronglyMeasurable
            rw [eLpNorm_two_eq _ hae_sub] at hby
            have hpow := ENNReal.rpow_le_rpow hby (by norm_num : (0 : ℝ) ≤ 2)
            rw [← ENNReal.rpow_mul, one_div_mul_cancel (by norm_num : (2 : ℝ) ≠ 0), ENNReal.rpow_one] at hpow
            exact hpow
          · rw [stdKernel_eq_zero_of_le_norm r hr (le_of_not_gt hy), ENNReal.ofReal_zero, zero_mul, zero_mul]
      _ = (∫⁻ y, ENNReal.ofReal (stdKernel r hr y)) * ENNReal.ofReal M ^ (2 : ℝ) :=
          lintegral_mul_const' _ _ (ENNReal.rpow_lt_top_of_nonneg (by norm_num) ENNReal.ofReal_ne_top).ne
      _ = ENNReal.ofReal M ^ (2 : ℝ) := by rw [stdKernel_lintegral r hr, one_mul]
  rw [eLpNorm_two_eq _ (hcont_moll.aestronglyMeasurable.sub hg.aestronglyMeasurable)]
  have := ENNReal.rpow_le_rpow hlint_le (by norm_num : (0 : ℝ) ≤ 1 / 2)
  rw [← ENNReal.rpow_mul, mul_one_div_cancel (by norm_num : (2 : ℝ) ≠ 0), ENNReal.rpow_one] at this
  exact this

private lemma moll_sub_eLpNorm_one_le (r : ℝ) (hr : 0 < r) {g : E → ℝ} (hg : Integrable g volume)
    {M : ℝ} (hM : 0 ≤ M)
    (hbound : ∀ y : E, ‖y‖ < r → eLpNorm (fun x => g (x - y) - g x) 1 volume ≤ ENNReal.ofReal M) :
    eLpNorm (moll r hr g - g) 1 volume ≤ ENNReal.ofReal M := by
  obtain ⟨Cker, hCker⟩ := (stdKernel_contDiff (E := E) r hr).continuous.bounded_above_of_compact_support
    (stdKernel_hasCompactSupport r hr)
  have hpt : ∀ x : E, ‖(moll r hr g - g) x‖ₑ ≤
      ∫⁻ y : E, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ := by
    intro x
    have hg_shift : Integrable (fun y => g (x - y)) volume :=
      ((Measure.measurePreserving_sub_left volume x).integrable_comp_emb
        (MeasurableEquiv.subLeft x).measurableEmbedding).mpr hg
    have hmul : Integrable (fun y => stdKernel r hr y * g (x - y)) volume := by
      refine (hg_shift.norm.const_mul (max Cker 0)).mono'
        (((stdKernel_contDiff r hr).continuous.aestronglyMeasurable).mul hg_shift.aestronglyMeasurable)
        (ae_of_all _ fun y => ?_)
      rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg r hr y)]
      exact mul_le_mul_of_nonneg_right ((le_abs_self _).trans ((hCker y).trans (le_max_left _ _))) (norm_nonneg _)
    have hdiff : (moll r hr g - g) x = ∫ y, stdKernel r hr y * (g (x - y) - g x) := by
      simp only [Pi.sub_apply, moll_apply]
      have hsub : (fun y => stdKernel r hr y * (g (x - y) - g x)) =
          fun y => stdKernel r hr y * g (x - y) - g x * stdKernel r hr y := by ext y; ring
      rw [hsub, integral_sub hmul ((stdKernel_integrable r hr).const_mul (g x)),
        integral_const_mul, stdKernel_integral r hr, mul_one]
    rw [hdiff]
    calc ‖∫ y, stdKernel r hr y * (g (x - y) - g x)‖ₑ
        ≤ ∫⁻ y, ‖stdKernel r hr y * (g (x - y) - g x)‖ₑ := enorm_integral_le_lintegral_enorm _
      _ = ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ := by
          refine lintegral_congr fun y => ?_
          rw [enorm_mul, Real.enorm_eq_ofReal (stdKernel_nonneg r hr y)]
  have hmeas_prod : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2) *
      ‖g (p.1 - p.2) - g p.1‖ₑ) (volume.prod volume) := by
    have h1 : AEMeasurable (fun p : E × E => ENNReal.ofReal (stdKernel r hr p.2)) (volume.prod volume) :=
      ((ENNReal.continuous_ofReal.comp ((stdKernel_contDiff r hr).continuous.comp continuous_snd)).measurable).aemeasurable
    have hg1 : AEStronglyMeasurable (fun p : E × E => g (p.1 - p.2)) (volume.prod volume) :=
      hg.aestronglyMeasurable.comp_quasiMeasurePreserving quasiMeasurePreserving_sub_prod
    have hg2 : AEStronglyMeasurable (fun p : E × E => g p.1) (volume.prod volume) :=
      hg.aestronglyMeasurable.comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_fst
    exact h1.mul (hg1.sub hg2).enorm
  have hcont_moll : Continuous (moll r hr g) :=
    (moll_contDiff r hr hg.locallyIntegrable).continuous
  rw [eLpNorm_one_eq_lintegral_enorm (hcont_moll.aestronglyMeasurable.sub hg.aestronglyMeasurable)]
  calc ∫⁻ x, ‖(moll r hr g - g) x‖ₑ
      ≤ ∫⁻ x, ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ :=
        lintegral_mono hpt
    _ = ∫⁻ y, ∫⁻ x, ENNReal.ofReal (stdKernel r hr y) * ‖g (x - y) - g x‖ₑ :=
        lintegral_lintegral_swap hmeas_prod
    _ = ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ∫⁻ x, ‖g (x - y) - g x‖ₑ := by
        refine lintegral_congr fun y => lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
    _ ≤ ∫⁻ y, ENNReal.ofReal (stdKernel r hr y) * ENNReal.ofReal M := by
        refine lintegral_mono fun y => ?_
        by_cases hy : ‖y‖ < r
        · gcongr
          have hae_y : AEStronglyMeasurable (fun x => g (x - y) - g x) volume :=
            (hg.aestronglyMeasurable.comp_measurePreserving (measurePreserving_sub_right volume y)).sub
              hg.aestronglyMeasurable
          have hby := hbound y hy
          rw [eLpNorm_one_eq_lintegral_enorm hae_y] at hby
          exact hby
        · rw [stdKernel_eq_zero_of_le_norm r hr (le_of_not_gt hy), ENNReal.ofReal_zero, zero_mul, zero_mul]
    _ = (∫⁻ y, ENNReal.ofReal (stdKernel r hr y)) * ENNReal.ofReal M :=
        lintegral_mul_const' _ _ ENNReal.ofReal_ne_top
    _ = ENNReal.ofReal M := by rw [stdKernel_lintegral r hr, one_mul]

private lemma moll_tendsto_L2 {g : E → ℝ} (hg : MemLp g 2 volume) :
    Tendsto (fun n : ℕ => eLpNorm (moll (1 / ((n : ℝ) + 1)) (by positivity) g - g) 2 volume)
      atTop (nhds 0) := by
  rw [ENNReal.tendsto_atTop_zero]
  intro ε hε
  obtain ⟨ε', hε'_pos, hε'_le⟩ : ∃ ε' : ℝ, 0 < ε' ∧ ENNReal.ofReal ε' ≤ ε := by
    by_cases htop : ε = ⊤
    · exact ⟨1, one_pos, by simp [htop]⟩
    · exact ⟨ε.toReal, ENNReal.toReal_pos hε.ne' htop, by rw [ENNReal.ofReal_toReal htop]⟩
  obtain ⟨δ, hδ_pos, hδ⟩ := eLpNorm_comp_sub_tendsto_zero (by norm_num) (by norm_num) hg ε' hε'_pos
  obtain ⟨N, hN⟩ := exists_nat_gt (1 / δ)
  refine ⟨N, fun n hn => (moll_sub_eLpNorm_two_le (1 / ((n : ℝ) + 1)) (by positivity) hg hε'_pos.le
    fun y hy => hδ y (lt_trans hy ?_)).trans hε'_le⟩
  have hpos : (0 : ℝ) < (n : ℝ) + 1 := by positivity
  rw [div_lt_iff₀ hpos]
  have h1 : 1 / δ < (n : ℝ) + 1 := lt_of_lt_of_le hN (by exact_mod_cast Nat.le_succ_of_le hn)
  have := (div_lt_iff₀ hδ_pos).mp h1
  linarith

private lemma moll_tendsto_L1 {g : E → ℝ} (hg : Integrable g volume) :
    Tendsto (fun n : ℕ => eLpNorm (moll (1 / ((n : ℝ) + 1)) (by positivity) g - g) 1 volume)
      atTop (nhds 0) := by
  rw [ENNReal.tendsto_atTop_zero]
  intro ε hε
  obtain ⟨ε', hε'_pos, hε'_le⟩ : ∃ ε' : ℝ, 0 < ε' ∧ ENNReal.ofReal ε' ≤ ε := by
    by_cases htop : ε = ⊤
    · exact ⟨1, one_pos, by simp [htop]⟩
    · exact ⟨ε.toReal, ENNReal.toReal_pos hε.ne' htop, by rw [ENNReal.ofReal_toReal htop]⟩
  obtain ⟨δ, hδ_pos, hδ⟩ := eLpNorm_comp_sub_tendsto_zero le_rfl ENNReal.one_ne_top
    (memLp_one_iff_integrable.mpr hg) ε' hε'_pos
  obtain ⟨N, hN⟩ := exists_nat_gt (1 / δ)
  refine ⟨N, fun n hn => (moll_sub_eLpNorm_one_le (1 / ((n : ℝ) + 1)) (by positivity) hg hε'_pos.le
    fun y hy => hδ y (lt_trans hy ?_)).trans hε'_le⟩
  have hpos : (0 : ℝ) < (n : ℝ) + 1 := by positivity
  rw [div_lt_iff₀ hpos]
  have h1 : 1 / δ < (n : ℝ) + 1 := lt_of_lt_of_le hN (by exact_mod_cast Nat.le_succ_of_le hn)
  have := (div_lt_iff₀ hδ_pos).mp h1
  linarith

end Mollifier

/-! ### Section 3: Mollification of genuine H¹ and 1D Integration by Parts -/

private lemma moll_H1_deriv {d : ℕ} (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (r : ℝ) (hr : 0 < r)
    (k : Fin d) (x : Space (Fin d)) :
    fderiv ℝ (moll r hr u.value) x (EuclideanSpace.basisFun (Fin d) ℝ k) =
      moll r hr (u.gradient k) x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  rw [moll_fderiv_apply r hr (u.value_memLp.locallyIntegrable (by norm_num)) x e]
  have hsub1 : (∫ y : Space (Fin d), (fderiv ℝ (stdKernel r hr) y e) * u.value (x - y)) =
      ∫ z : Space (Fin d), (fderiv ℝ (stdKernel r hr) (x - z) e) * u.value z := by
    have hmp := Measure.measurePreserving_sub_left (volume : Measure (Space (Fin d))) x
    have := hmp.integral_comp (MeasurableEquiv.subLeft x).measurableEmbedding
      (fun y => (fderiv ℝ (stdKernel r hr) y e) * u.value (x - y))
    simpa [sub_sub_cancel] using this.symm
  rw [hsub1]
  let ψ : Space (Fin d) → ℝ := fun z => stdKernel r hr (x - z)
  have hψ_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) ψ :=
    (stdKernel_contDiff r hr).comp ((contDiff_const.sub contDiff_id).of_le le_top)
  have hψ_cs : HasCompactSupport ψ :=
    (stdKernel_hasCompactSupport r hr).comp_homeomorph (Homeomorph.subLeft x)
  have hψ_fd : ∀ z, fderiv ℝ ψ z e = -(fderiv ℝ (stdKernel r hr) (x - z) e) := fun z => by
    have h1 : HasFDerivAt (fun w : Space (Fin d) => x - w) (-ContinuousLinearMap.id ℝ (Space (Fin d))) z := by
      simpa using (hasFDerivAt_id (𝕜 := ℝ) z).const_sub x
    have h2 : HasFDerivAt (stdKernel (E := Space (Fin d)) r hr)
        (fderiv ℝ (stdKernel r hr) (x - z)) (x - z) :=
      ((stdKernel_contDiff r hr).differentiable (by simp) (x - z)).hasFDerivAt
    have hcomp : HasFDerivAt ψ ((fderiv ℝ (stdKernel r hr) (x - z)).comp (-ContinuousLinearMap.id ℝ (Space (Fin d)))) z :=
      h2.comp z h1
    rw [hcomp.fderiv]
    simp
  have hwg := hu k ψ hψ_cd hψ_cs
  have hLHS_wg : (∫ z, (fderiv ℝ ψ z e) • u.value z) =
      -(∫ z, (fderiv ℝ (stdKernel r hr) (x - z) e) * u.value z) := by
    rw [← integral_neg]
    refine integral_congr_ae (ae_of_all _ fun z => ?_)
    dsimp only; rw [hψ_fd z, smul_eq_mul, neg_mul]
  have hRHS_wg : (∫ z, ψ z • u.gradient k z) = ∫ z, stdKernel r hr (x - z) * u.gradient k z :=
    integral_congr_ae (ae_of_all _ fun z => by simp [ψ, smul_eq_mul])
  rw [hLHS_wg, hRHS_wg] at hwg
  have heq : (∫ z, (fderiv ℝ (stdKernel r hr) (x - z) e) * u.value z) =
      ∫ z, stdKernel r hr (x - z) * u.gradient k z := neg_inj.mp hwg
  rw [heq, moll_apply]
  have hmp := Measure.measurePreserving_sub_left (volume : Measure (Space (Fin d))) x
  have := hmp.integral_comp (MeasurableEquiv.subLeft x).measurableEmbedding
    (fun y => stdKernel r hr y * u.gradient k (x - y))
  simpa [sub_sub_cancel] using this

private lemma integral_deriv_eq_zero_of_hasCompactSupport_real {f : ℝ → ℝ}
    (hf : ContDiff ℝ 1 f) (hcs : HasCompactSupport f) :
    ∫ t : ℝ, deriv f t = 0 := by
  obtain ⟨R, hR⟩ := hcs.isCompact.isBounded.subset_closedBall (0 : ℝ)
  set M : ℝ := max R 0 + 1
  have hzero_out : ∀ t : ℝ, t ∉ Set.Ioc (-M) M → deriv f t = 0 := by
    intro t ht
    have hnot : t ∉ tsupport f := by
      intro hmem
      have h1 := hR hmem
      simp only [Metric.mem_closedBall, dist_zero_right, Real.norm_eq_abs] at h1
      have hle : R ≤ max R 0 := le_max_left _ _
      exact ht ⟨by linarith [abs_le.mp h1], by linarith [abs_le.mp h1]⟩
    have hz : f =ᶠ[nhds t] 0 := by
      filter_upwards [(isClosed_tsupport f).isOpen_compl.mem_nhds hnot] with s hs
      exact image_eq_zero_of_notMem_tsupport hs
    rw [hz.deriv_eq]; simp
  have hcompl : ∫ t in Set.Ioc (-M) M, deriv f t = ∫ t : ℝ, deriv f t :=
    setIntegral_eq_integral_of_forall_compl_eq_zero hzero_out
  rw [← hcompl, ← intervalIntegral.integral_of_le (by linarith [le_max_right R 0] : -M ≤ M)]
  have hftc : ∫ t in (-M)..M, deriv f t = f M - f (-M) :=
    intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => (hf.differentiable (by simp) x).hasDerivAt)
      ((hf.continuous_deriv (by simp)).intervalIntegrable _ _)
  rw [hftc]
  have hM_not : M ∉ tsupport f := by
    intro hmem
    have h1 := hR hmem
    simp only [Metric.mem_closedBall, dist_zero_right, Real.norm_eq_abs] at h1
    linarith [abs_le.mp h1, le_max_left R 0]
  have hnegM_not : -M ∉ tsupport f := by
    intro hmem
    have h1 := hR hmem
    simp only [Metric.mem_closedBall, dist_zero_right, Real.norm_eq_abs] at h1
    linarith [abs_le.mp h1, le_max_left R 0]
  rw [image_eq_zero_of_notMem_tsupport hM_not, image_eq_zero_of_notMem_tsupport hnegM_not, sub_self]

private lemma integral_fderiv_eq_zero_of_hasCompactSupport {d : ℕ} (k : Fin d)
    {F : Space (Fin d) → ℝ} (hF : ContDiff ℝ 1 F) (hcs : HasCompactSupport F) :
    ∫ x : Space (Fin d), fderiv ℝ F x (EuclideanSpace.basisFun (Fin d) ℝ k) = 0 := by
  cases d with
  | zero => exact k.elim0
  | succ m =>
    let e : Space (Fin (m + 1)) ≃ᵐ ℝ × (Fin m → ℝ) :=
      (MeasurableEquiv.toLp 2 (Fin (m + 1) → ℝ)).symm.trans
        (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) k)
    have he_mp : MeasurePreserving e volume (volume.prod volume) :=
      (volume_preserving_piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) k).comp
        (PiLp.volume_preserving_ofLp (Fin (m + 1)))
    have hfd_cont : Continuous (fun x => fderiv ℝ F x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)) :=
      (hF.continuous_fderiv (by simp)).clm_apply continuous_const
    have hfd_cs : HasCompactSupport (fun x => fderiv ℝ F x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)) :=
      hasCompactSupport_fderiv_dir hcs k
    have hfd_int : Integrable (fun x => fderiv ℝ F x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)) volume :=
      hfd_cont.integrable_of_hasCompactSupport hfd_cs
    have hcomp_eq : (∫ x : Space (Fin (m + 1)), fderiv ℝ F x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)) =
        ∫ p : ℝ × (Fin m → ℝ), fderiv ℝ F (e.symm p) (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)
          ∂(volume.prod volume) :=
      (he_mp.symm.integral_comp e.symm.measurableEmbedding
        (fun x => fderiv ℝ F x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k))).symm
    rw [hcomp_eq]
    have hint_prod : Integrable
        (fun p : ℝ × (Fin m → ℝ) => fderiv ℝ F (e.symm p) (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k))
        (volume.prod volume) :=
      (he_mp.symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hfd_int
    rw [integral_prod_symm _ hint_prod]
    refine integral_eq_zero_of_ae (ae_of_all _ fun y => ?_)
    let ins : ℝ → Space (Fin (m + 1)) := fun t => e.symm (t, y)
    have hins_eq : ∀ t : ℝ, ins t = ins 0 + t • EuclideanSpace.basisFun (Fin (m + 1)) ℝ k := by
      intro t
      ext j
      simp only [ins, e, MeasurableEquiv.trans_symm, MeasurableEquiv.trans_apply,
        MeasurableEquiv.symm_symm, MeasurableEquiv.toLp_apply, PiLp.add_apply, PiLp.smul_apply,
        smul_eq_mul]
      by_cases hj : j = k
      · subst hj; simp [MeasurableEquiv.piFinSuccAbove_symm_apply, EuclideanSpace.basisFun_apply]
      · obtain ⟨i, rfl⟩ := Fin.exists_succAbove_eq hj
        simp [MeasurableEquiv.piFinSuccAbove_symm_apply, EuclideanSpace.basisFun_apply,
          Fin.succAbove_ne]
    have hins_deriv : ∀ t : ℝ, HasDerivAt ins (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k) t := fun t => by
      have h1 : HasDerivAt (fun s : ℝ => ins 0 + s • EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)
          (0 + (1 : ℝ) • EuclideanSpace.basisFun (Fin (m + 1)) ℝ k) t :=
        (hasDerivAt_const t (ins 0)).add ((hasDerivAt_id' t).smul_const (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k))
      simp only [zero_add, one_smul] at h1
      exact h1.congr_of_eventuallyEq (Eventually.of_forall hins_eq)
    have hins_cd : ContDiff ℝ 1 ins := by
      rw [show ins = fun t => ins 0 + t • EuclideanSpace.basisFun (Fin (m + 1)) ℝ k from funext hins_eq]
      exact contDiff_const.add (contDiff_id.smul contDiff_const)
    have hslice_cd : ContDiff ℝ 1 (F ∘ ins) := hF.comp hins_cd
    have hslice_cs : HasCompactSupport (F ∘ ins) := by
      obtain ⟨R, hR⟩ := hcs.isCompact.isBounded.subset_closedBall (0 : Space (Fin (m + 1)))
      refine HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall (0 : ℝ) (max R 0)) ?_
      intro t ht
      have hmem : ins t ∈ tsupport F := subset_tsupport F ht
      have h1 := hR hmem
      simp only [Metric.mem_closedBall, dist_zero_right] at h1 ⊢
      have hcoord : ‖t‖ ≤ ‖ins t‖ := by
        have htk : (ins t) k = t := by
          simp [ins, e, MeasurableEquiv.piFinSuccAbove_symm_apply]
        calc ‖t‖ = ‖(ins t) k‖ := by rw [htk]
          _ ≤ ‖ins t‖ := PiLp.norm_apply_le (ins t) k
      exact hcoord.trans (h1.trans (le_max_left R 0))
    have hslice_deriv : ∀ t : ℝ, deriv (F ∘ ins) t =
        fderiv ℝ F (e.symm (t, y)) (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k) := fun t => by
      have h1 : HasDerivAt (F ∘ ins) ((fderiv ℝ F (ins t)) (EuclideanSpace.basisFun (Fin (m + 1)) ℝ k)) t :=
        (hF.differentiable (by simp) (ins t)).hasFDerivAt.comp_hasDerivAt t (hins_deriv t)
      exact h1.deriv
    simp_rw [← hslice_deriv]
    exact integral_deriv_eq_zero_of_hasCompactSupport_real hslice_cd hslice_cs

/-! ### Section 4: H¹ Chain Rule, Square Weak Derivative, and 1D-C¹ Product Rule -/

private lemma lintegral_enorm_mul_le_eLpNorm {d : ℕ} {𝕜 : Type} [RCLike 𝕜]
    {f g : Space (Fin d) → 𝕜} (hf : AEStronglyMeasurable f volume) (hg : AEStronglyMeasurable g volume) :
    (∫⁻ x, ‖f x‖ₑ * ‖g x‖ₑ) ≤ eLpNorm f 2 volume * eLpNorm g 2 volume := by
  have hH := ENNReal.lintegral_mul_le_Lp_mul_Lq volume Real.HolderConjugate.two_two
    hf.enorm hg.enorm
  rw [eLpNorm_eq_eLpNorm' (by norm_num) (by norm_num) hf, eLpNorm'_eq_lintegral_enorm,
    eLpNorm_eq_eLpNorm' (by norm_num) (by norm_num) hg, eLpNorm'_eq_lintegral_enorm]
  simpa using hH

private lemma integral_tendsto_of_L2_tendsto {d : ℕ} {𝕜 : Type} [RCLike 𝕜]
    {w : Space (Fin d) → 𝕜} (hw : MemLp w 2 volume)
    {fn : ℕ → Space (Fin d) → 𝕜} {f : Space (Fin d) → 𝕜}
    (hfn : ∀ n, MemLp (fn n) 2 volume) (hf : MemLp f 2 volume)
    (htend : Tendsto (fun n => eLpNorm (fn n - f) 2 volume) atTop (nhds 0)) :
    Tendsto (fun n => ∫ x, w x * fn n x) atTop (nhds (∫ x, w x * f x)) := by
  have hlim : Tendsto (fun n => ∫ x, w x * (fn n x - f x)) atTop (nhds 0) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    have hw_lt : eLpNorm w 2 volume < ⊤ := hw.eLpNorm_lt_top
    set Cw : ℝ := (eLpNorm w 2 volume).toReal + 1
    have hCw_pos : 0 < Cw := by positivity
    rw [ENNReal.tendsto_atTop_zero] at htend
    obtain ⟨N, hN⟩ := htend (ENNReal.ofReal ((ε / 2) / Cw))
      (ENNReal.ofReal_pos.mpr (div_pos (by linarith) hCw_pos))
    refine ⟨N, fun n hn => ?_⟩
    rw [dist_zero_right]
    have hsub_L2 : MemLp (fn n - f) 2 volume := (hfn n).sub hf
    have hlint : ∫⁻ x, ‖w x * (fn n x - f x)‖ₑ ≤ eLpNorm w 2 volume * eLpNorm (fn n - f) 2 volume := by
      have h1 : (∫⁻ x, ‖w x * (fn n x - f x)‖ₑ) = ∫⁻ x, ‖w x‖ₑ * ‖(fn n - f) x‖ₑ :=
        lintegral_congr fun x => by simp [enorm_mul]
      rw [h1]
      exact lintegral_enorm_mul_le_eLpNorm hw.aestronglyMeasurable hsub_L2.aestronglyMeasurable
    have hnorm_le : ‖∫ x, w x * (fn n x - f x)‖ₑ ≤ ENNReal.ofReal (Cw * ((ε / 2) / Cw)) := by
      calc ‖∫ x, w x * (fn n x - f x)‖ₑ
          ≤ ∫⁻ x, ‖w x * (fn n x - f x)‖ₑ := enorm_integral_le_lintegral_enorm _
        _ ≤ eLpNorm w 2 volume * eLpNorm (fn n - f) 2 volume := hlint
        _ ≤ ENNReal.ofReal Cw * ENNReal.ofReal ((ε / 2) / Cw) := by
            refine mul_le_mul' ?_ (hN n hn)
            rw [← ENNReal.ofReal_toReal hw_lt.ne]
            exact ENNReal.ofReal_le_ofReal (by simp [Cw])
        _ = ENNReal.ofReal (Cw * ((ε / 2) / Cw)) := (ENNReal.ofReal_mul hCw_pos.le).symm
    have hreal : ‖∫ x, w x * (fn n x - f x)‖ ≤ Cw * ((ε / 2) / Cw) := by
      rw [← ENNReal.ofReal_le_ofReal_iff (mul_nonneg hCw_pos.le (div_pos (by linarith) hCw_pos).le)]
      simpa [Real.enorm_eq_ofReal (norm_nonneg _)] using hnorm_le
    rw [mul_div_cancel₀ _ hCw_pos.ne'] at hreal
    linarith
  have heq : (fun n => ∫ x, w x * fn n x) =
      fun n => (∫ x, w x * (fn n x - f x)) + (∫ x, w x * f x) := by
    ext n
    have hint1 : Integrable (fun x => w x * fn n x) volume := hw.integrable_mul (hfn n)
    have hint2 : Integrable (fun x => w x * f x) volume := hw.integrable_mul hf
    have hsub : (fun x => w x * (fn n x - f x)) = fun x => w x * fn n x - w x * f x := by
      ext x; ring
    rw [hsub, integral_sub hint1 hint2, sub_add_cancel]
  rw [heq]
  simpa using hlim.add tendsto_const_nhds

private lemma integral_mul_L2_tendsto {d : ℕ}
    {w : Space (Fin d) → ℝ} (hw_m : AEStronglyMeasurable w volume)
    (Cw : ℝ) (hCw : ∀ x, ‖w x‖ ≤ Cw)
    {fn gn : ℕ → Space (Fin d) → ℝ} {f g : Space (Fin d) → ℝ}
    (hfn : ∀ n, MemLp (fn n) 2 volume) (hgn : ∀ n, MemLp (gn n) 2 volume)
    (hf : MemLp f 2 volume) (hg : MemLp g 2 volume)
    (hgn_bd : ∀ n, eLpNorm (gn n) 2 volume ≤ eLpNorm g 2 volume)
    (hft : Tendsto (fun n => eLpNorm (fn n - f) 2 volume) atTop (nhds 0))
    (hgt : Tendsto (fun n => eLpNorm (gn n - g) 2 volume) atTop (nhds 0)) :
    Tendsto (fun n => ∫ x, w x * (fn n x * gn n x)) atTop (nhds (∫ x, w x * (f x * g x))) := by
  have h1 : Tendsto (fun n => ∫ x, w x * ((fn n x - f x) * gn n x)) atTop (nhds 0) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    set M : ℝ := (max Cw 0 + 1) * ((eLpNorm g 2 volume).toReal + 1)
    have hM_pos : 0 < M := by positivity
    rw [ENNReal.tendsto_atTop_zero] at hft
    obtain ⟨N, hN⟩ := hft (ENNReal.ofReal ((ε / 2) / M))
      (ENNReal.ofReal_pos.mpr (div_pos (by linarith) hM_pos))
    refine ⟨N, fun n hn => ?_⟩
    rw [dist_zero_right]
    have hlint : ∫⁻ x, ‖w x * ((fn n x - f x) * gn n x)‖ₑ ≤
        ENNReal.ofReal (max Cw 0 + 1) * (eLpNorm (fn n - f) 2 volume * eLpNorm (gn n) 2 volume) := by
      calc ∫⁻ x, ‖w x * ((fn n x - f x) * gn n x)‖ₑ
          ≤ ∫⁻ x, ENNReal.ofReal (max Cw 0 + 1) * (‖(fn n - f) x‖ₑ * ‖gn n x‖ₑ) := by
            refine lintegral_mono fun x => ?_
            rw [enorm_mul, enorm_mul]
            change ‖w x‖ₑ * (‖(fn n - f) x‖ₑ * ‖gn n x‖ₑ) ≤ _
            gcongr
            rw [Real.enorm_eq_ofReal_abs]
            exact ENNReal.ofReal_le_ofReal (by
              have := hCw x; rw [Real.norm_eq_abs] at this; linarith [le_max_left Cw 0])
        _ = ENNReal.ofReal (max Cw 0 + 1) * ∫⁻ x, ‖(fn n - f) x‖ₑ * ‖gn n x‖ₑ :=
            lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
        _ ≤ ENNReal.ofReal (max Cw 0 + 1) * (eLpNorm (fn n - f) 2 volume * eLpNorm (gn n) 2 volume) := by
            gcongr
            exact lintegral_enorm_mul_le_eLpNorm ((hfn n).sub hf).aestronglyMeasurable
              (hgn n).aestronglyMeasurable
    have hle : ‖∫ x, w x * ((fn n x - f x) * gn n x)‖ₑ ≤ ENNReal.ofReal (ε / 2) := by
      calc ‖∫ x, w x * ((fn n x - f x) * gn n x)‖ₑ
          ≤ ∫⁻ x, ‖w x * ((fn n x - f x) * gn n x)‖ₑ := enorm_integral_le_lintegral_enorm _
        _ ≤ ENNReal.ofReal (max Cw 0 + 1) * (eLpNorm (fn n - f) 2 volume * eLpNorm (gn n) 2 volume) := hlint
        _ ≤ ENNReal.ofReal (max Cw 0 + 1) * (ENNReal.ofReal ((ε / 2) / M) * ENNReal.ofReal ((eLpNorm g 2 volume).toReal + 1)) := by
            gcongr
            · exact hN n hn
            · refine (hgn_bd n).trans ?_
              have h1 : eLpNorm g 2 volume = ENNReal.ofReal (eLpNorm g 2 volume).toReal :=
                (ENNReal.ofReal_toReal hg.eLpNorm_lt_top.ne).symm
              conv_lhs => rw [h1]
              exact ENNReal.ofReal_le_ofReal (by linarith)
        _ = ENNReal.ofReal (M * ((ε / 2) / M)) := by
            rw [← ENNReal.ofReal_mul (div_pos (by linarith) hM_pos).le,
              ← ENNReal.ofReal_mul (by positivity)]
            congr 1; simp only [M]; ring
        _ = ENNReal.ofReal (ε / 2) := by rw [mul_div_cancel₀ _ hM_pos.ne']
    have hreal : ‖∫ x, w x * ((fn n x - f x) * gn n x)‖ ≤ ε / 2 := by
      rw [← ENNReal.ofReal_le_ofReal_iff (by linarith : 0 ≤ ε / 2)]
      simpa [Real.enorm_eq_ofReal_abs, Real.norm_eq_abs] using hle
    linarith
  have hw_f : MemLp (fun x => w x * f x) 2 volume :=
    memLp_real_smul_bdd hf hw_m Cw hCw
  have h2 : Tendsto (fun n => ∫ x, (w x * f x) * gn n x) atTop (nhds (∫ x, (w x * f x) * g x)) :=
    integral_tendsto_of_L2_tendsto hw_f hgn hg hgt
  have heq : (fun n => ∫ x, w x * (fn n x * gn n x)) =
      fun n => (∫ x, w x * ((fn n x - f x) * gn n x)) + (∫ x, (w x * f x) * gn n x) := by
    ext n
    have hint1 : Integrable (fun x => w x * ((fn n x - f x) * gn n x)) volume := by
      have hL2 : MemLp (fun x => w x * (fn n x - f x)) 2 volume :=
        memLp_real_smul_bdd ((hfn n).sub hf) hw_m Cw hCw
      exact (hL2.integrable_mul (hgn n)).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
    have hint2 : Integrable (fun x => (w x * f x) * gn n x) volume :=
      hw_f.integrable_mul (hgn n)
    rw [← integral_add hint1 hint2]
    refine integral_congr_ae (ae_of_all _ fun x => ?_); dsimp only; ring
  rw [heq]
  have hgoal : (∫ x, w x * (f x * g x)) = 0 + (∫ x, (w x * f x) * g x) := by
    rw [zero_add]
    exact integral_congr_ae (ae_of_all _ fun x => by ring)
  rw [hgoal]
  exact h1.add h2

private lemma h1CompC1_true {d : ℕ} (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (F F' : ℝ → ℝ)
    (hderiv : ∀ r, HasDerivAt F (F' r) r) (hcont : Continuous F')
    (hzero : F 0 = 0) (M : ℝ) (hM : 0 ≤ M) (hbd : ∀ r, ‖F' r‖ ≤ M) :
    ∀ (k : Fin d) (φ : Space (Fin d) → ℝ), ContDiff ℝ (↑(⊤ : ℕ∞)) φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • F (u.value x)) =
        -(∫ x, φ x • (F' (u.value x) * u.gradient k x)) := by
  intro k φ hφ hsupp
  have hF_lip : ∀ a b : ℝ, ‖F a - F b‖ ≤ M * ‖a - b‖ := fun a b =>
    Convex.norm_image_sub_le_of_norm_hasDerivWithin_le
      (fun x _ => (hderiv x).hasDerivWithinAt) (fun x _ => hbd x) convex_univ (Set.mem_univ b) (Set.mem_univ a)
  have hF_cont : Continuous F := continuous_iff_continuousAt.mpr fun r => (hderiv r).continuousAt
  have hF_cd : ContDiff ℝ 1 F := contDiff_one_iff_deriv.mpr
    ⟨fun r => (hderiv r).differentiableAt, by
      have : deriv F = F' := funext fun r => (hderiv r).deriv
      rw [this]; exact hcont⟩
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  let rn : ℕ → ℝ := fun n => 1 / ((n : ℝ) + 1)
  have hrn : ∀ n, 0 < rn n := fun n => by positivity
  let un : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) u.value
  let gn : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) (u.gradient k)
  have hun_cd : ∀ n, ContDiff ℝ (↑(⊤ : ℕ∞)) (un n) := fun n =>
    moll_contDiff (rn n) (hrn n) (u.value_memLp.locallyIntegrable (by norm_num))
  have hun_deriv : ∀ n x, fderiv ℝ (un n) x e = gn n x := fun n x =>
    moll_H1_deriv u hu (rn n) (hrn n) k x
  have hun_L2 : ∀ n, MemLp (un n) 2 volume := fun n => moll_memLp_two (rn n) (hrn n) u.value_memLp
  have hgn_L2 : ∀ n, MemLp (gn n) 2 volume := fun n => moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k)
  have hun_tend : Tendsto (fun n => eLpNorm (un n - u.value) 2 volume) atTop (nhds 0) :=
    moll_tendsto_L2 u.value_memLp
  have hgn_tend : Tendsto (fun n => eLpNorm (gn n - u.gradient k) 2 volume) atTop (nhds 0) :=
    moll_tendsto_L2 (u.gradient_memLp k)
  have htim : TendstoInMeasure volume un atTop u.value :=
    tendstoInMeasure_of_tendsto_eLpNorm (by norm_num) hun_tend
  obtain ⟨ns, hns_mono, hns_ae⟩ := htim.exists_seq_tendsto_ae
  have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hφ_L2 : MemLp φ 2 volume := hφ.continuous.memLp_of_hasCompactSupport hsupp
  have hdφ_L2 : MemLp (fun x => fderiv ℝ φ x e) 2 volume :=
    hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs
  have hibp : ∀ i : ℕ,
      (∫ x, (fderiv ℝ φ x e) * F (un (ns i) x)) =
        -(∫ x, φ x * (F' (un (ns i) x) * gn (ns i) x)) := by
    intro i
    let G : Space (Fin d) → ℝ := fun x => φ x * F (un (ns i) x)
    have hG_cd : ContDiff ℝ 1 G :=
      (hφ.of_le one_le_infty).mul (hF_cd.comp ((hun_cd (ns i)).of_le one_le_infty))
    have hG_cs : HasCompactSupport G := hsupp.mul_right
    have hG_zero := integral_fderiv_eq_zero_of_hasCompactSupport k hG_cd hG_cs
    have hG_fd : ∀ x, fderiv ℝ G x e =
        (fderiv ℝ φ x e) * F (un (ns i) x) + φ x * (F' (un (ns i) x) * gn (ns i) x) := by
      intro x
      have hfu : HasFDerivAt (un (ns i)) (fderiv ℝ (un (ns i)) x) x :=
        ((hun_cd (ns i)).differentiable (by simp) x).hasFDerivAt
      have h1 : HasFDerivAt (fun y => F (un (ns i) y))
          ((F' (un (ns i) x)) • fderiv ℝ (un (ns i)) x) x :=
        (hderiv (un (ns i) x)).comp_hasFDerivAt x hfu
      have h2 : HasFDerivAt G
          (φ x • ((F' (un (ns i) x)) • fderiv ℝ (un (ns i)) x) + F (un (ns i) x) • fderiv ℝ φ x) x :=
        (hφ.differentiable (by simp) x).hasFDerivAt.mul h1
      rw [h2.fderiv]
      simp [hun_deriv]; ring
    have hFun_L2 : MemLp (fun x => F (un (ns i) x)) 2 volume := by
      refine ((hun_L2 (ns i)).norm.const_mul M).mono'
        (hF_cont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable (ae_of_all _ fun x => ?_)
      simpa [hzero] using hF_lip (un (ns i) x) 0
    have hF'gn_L2 : MemLp (fun x => F' (un (ns i) x) * gn (ns i) x) 2 volume :=
      memLp_real_smul_bdd (hgn_L2 (ns i))
        (hcont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable M (fun x => hbd (un (ns i) x))
    change ∫ x, fderiv ℝ G x e = 0 at hG_zero
    simp_rw [hG_fd] at hG_zero
    have hint1 : Integrable (fun x => (fderiv ℝ φ x e) * F (un (ns i) x)) volume :=
      hdφ_L2.integrable_mul hFun_L2
    have hint2 : Integrable (fun x => φ x * (F' (un (ns i) x) * gn (ns i) x)) volume :=
      hφ_L2.integrable_mul hF'gn_L2
    rw [integral_add hint1 hint2] at hG_zero
    linarith
  have hFun_tend : Tendsto (fun i => eLpNorm ((fun x => F (un (ns i) x)) - (fun x => F (u.value x))) 2 volume)
      atTop (nhds 0) := by
    have hle : ∀ i, eLpNorm ((fun x => F (un (ns i) x)) - (fun x => F (u.value x))) 2 volume ≤
        ENNReal.ofReal M * eLpNorm (un (ns i) - u.value) 2 volume := fun i => by
      have hae_diff : AEStronglyMeasurable ((fun x => F (un (ns i) x)) - (fun x => F (u.value x))) volume :=
        (hF_cont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable.sub
          (hF_cont.comp_aestronglyMeasurable u.value_memLp.aestronglyMeasurable)
      have h1 : eLpNorm ((fun x => F (un (ns i) x)) - (fun x => F (u.value x))) 2 volume ≤
          eLpNorm (M • (un (ns i) - u.value)) 2 volume :=
        eLpNorm_mono_ae hae_diff (ae_of_all _ fun x => by
          simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, norm_mul, Real.norm_of_nonneg hM]
          exact hF_lip (un (ns i) x) (u.value x))
      rw [eLpNorm_const_smul, Real.enorm_eq_ofReal hM] at h1
      exact h1
    have h0 : Tendsto (fun i => ENNReal.ofReal M * eLpNorm (un (ns i) - u.value) 2 volume)
        atTop (nhds 0) := by
      have h := ENNReal.Tendsto.const_mul (a := ENNReal.ofReal M)
        (hun_tend.comp hns_mono.tendsto_atTop) (Or.inr ENNReal.ofReal_ne_top)
      simpa using h
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds h0 (fun _ => bot_le) hle
  have hLHS_tend : Tendsto (fun i => ∫ x, (fderiv ℝ φ x e) * F (un (ns i) x)) atTop
      (nhds (∫ x, (fderiv ℝ φ x e) * F (u.value x))) :=
    integral_tendsto_of_L2_tendsto hdφ_L2
      (fun i => ((hun_L2 (ns i)).norm.const_mul M).mono'
        (hF_cont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable
        (ae_of_all _ fun x => by simpa [hzero] using hF_lip (un (ns i) x) 0))
      ((u.value_memLp.norm.const_mul M).mono'
        (hF_cont.comp_aestronglyMeasurable u.value_memLp.aestronglyMeasurable)
        (ae_of_all _ fun x => by simpa [hzero] using hF_lip (u.value x) 0))
      hFun_tend
  have hRHS_part1 : Tendsto (fun i => ∫ x, φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x)))
      atTop (nhds 0) := by
    rw [Metric.tendsto_atTop]
    intro ε hε
    set C : ℝ := M * (eLpNorm φ 2 volume).toReal + 1
    have hC_pos : 0 < C := by positivity
    have hgt := hgn_tend.comp hns_mono.tendsto_atTop
    rw [ENNReal.tendsto_atTop_zero] at hgt
    obtain ⟨N, hN⟩ := hgt (ENNReal.ofReal ((ε / 2) / C))
      (ENNReal.ofReal_pos.mpr (div_pos (by linarith) hC_pos))
    refine ⟨N, fun i hi => ?_⟩
    rw [dist_zero_right]
    have hlint : ∫⁻ x, ‖φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ₑ ≤
        ENNReal.ofReal M * (eLpNorm φ 2 volume * eLpNorm (gn (ns i) - u.gradient k) 2 volume) := by
      calc ∫⁻ x, ‖φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ₑ
          ≤ ∫⁻ x, ENNReal.ofReal M * (‖φ x‖ₑ * ‖(gn (ns i) - u.gradient k) x‖ₑ) := by
            refine lintegral_mono fun x => ?_
            rw [enorm_mul, enorm_mul]
            have hM' : ‖F' (un (ns i) x)‖ₑ ≤ ENNReal.ofReal M := by
              rw [Real.enorm_eq_ofReal_abs]
              exact ENNReal.ofReal_le_ofReal (by simpa [Real.norm_eq_abs] using hbd (un (ns i) x))
            calc ‖φ x‖ₑ * (‖F' (un (ns i) x)‖ₑ * ‖gn (ns i) x - u.gradient k x‖ₑ)
                ≤ ‖φ x‖ₑ * (ENNReal.ofReal M * ‖gn (ns i) x - u.gradient k x‖ₑ) := by gcongr
              _ = ENNReal.ofReal M * (‖φ x‖ₑ * ‖(gn (ns i) - u.gradient k) x‖ₑ) := by
                  simp [Pi.sub_apply]; ring
        _ = ENNReal.ofReal M * ∫⁻ x, ‖φ x‖ₑ * ‖(gn (ns i) - u.gradient k) x‖ₑ :=
            lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
        _ ≤ ENNReal.ofReal M * (eLpNorm φ 2 volume * eLpNorm (gn (ns i) - u.gradient k) 2 volume) := by
            gcongr
            exact lintegral_enorm_mul_le_eLpNorm hφ_L2.aestronglyMeasurable
              ((hgn_L2 (ns i)).sub (u.gradient_memLp k)).aestronglyMeasurable
    have hle : ‖∫ x, φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ₑ ≤ ENNReal.ofReal (ε / 2) := by
      calc ‖∫ x, φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ₑ
          ≤ ∫⁻ x, ‖φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ₑ :=
            enorm_integral_le_lintegral_enorm _
        _ ≤ ENNReal.ofReal M * (eLpNorm φ 2 volume * eLpNorm (gn (ns i) - u.gradient k) 2 volume) := hlint
        _ ≤ ENNReal.ofReal M * (ENNReal.ofReal (eLpNorm φ 2 volume).toReal * ENNReal.ofReal ((ε / 2) / C)) := by
            gcongr
            · rw [ENNReal.ofReal_toReal hφ_L2.eLpNorm_lt_top.ne]
            · exact hN i hi
        _ = ENNReal.ofReal (M * (eLpNorm φ 2 volume).toReal * ((ε / 2) / C)) := by
            rw [← ENNReal.ofReal_mul ENNReal.toReal_nonneg, ← ENNReal.ofReal_mul hM]
            congr 1; ring
        _ ≤ ENNReal.ofReal (C * ((ε / 2) / C)) :=
            ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right (by simp [C]) (div_pos (by linarith) hC_pos).le)
        _ = ENNReal.ofReal (ε / 2) := by rw [mul_div_cancel₀ _ hC_pos.ne']
    have hreal : ‖∫ x, φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))‖ ≤ ε / 2 := by
      rw [← ENNReal.ofReal_le_ofReal_iff (by linarith : 0 ≤ ε / 2)]
      simpa [Real.enorm_eq_ofReal_abs, Real.norm_eq_abs] using hle
    linarith
  have hRHS_part2 : Tendsto (fun i => ∫ x, φ x * (F' (un (ns i) x) * u.gradient k x))
      atTop (nhds (∫ x, φ x * (F' (u.value x) * u.gradient k x))) := by
    refine tendsto_integral_of_dominated_convergence (fun x => M * (‖φ x‖ * ‖u.gradient k x‖))
      (fun i => (hφ.continuous.aestronglyMeasurable.mul
        ((hcont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable.mul
          (u.gradient_memLp k).aestronglyMeasurable)))
      ((hφ_L2.norm.integrable_mul (u.gradient_memLp k).norm).const_mul M)
      (fun i => ae_of_all _ fun x => by
        rw [norm_mul, norm_mul]
        have := hbd (un (ns i) x)
        have h1 : ‖F' (un (ns i) x)‖ * ‖u.gradient k x‖ ≤ M * ‖u.gradient k x‖ :=
          mul_le_mul_of_nonneg_right this (norm_nonneg _)
        have h2 := mul_le_mul_of_nonneg_left h1 (norm_nonneg (φ x))
        linarith)
      ?_
    filter_upwards [hns_ae] with x hx
    exact tendsto_const_nhds.mul ((hcont.continuousAt.tendsto.comp hx).mul tendsto_const_nhds)
  have hRHS_tend : Tendsto (fun i => -(∫ x, φ x * (F' (un (ns i) x) * gn (ns i) x))) atTop
      (nhds (-(∫ x, φ x * (F' (u.value x) * u.gradient k x)))) := by
    have hsum : ∀ i, (∫ x, φ x * (F' (un (ns i) x) * gn (ns i) x)) =
        (∫ x, φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))) +
          (∫ x, φ x * (F' (un (ns i) x) * u.gradient k x)) := by
      intro i
      have hint1 : Integrable (fun x => φ x * (F' (un (ns i) x) * (gn (ns i) x - u.gradient k x))) volume :=
        hφ_L2.integrable_mul (memLp_real_smul_bdd ((hgn_L2 (ns i)).sub (u.gradient_memLp k))
          (hcont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable M (fun x => hbd (un (ns i) x)))
      have hint2 : Integrable (fun x => φ x * (F' (un (ns i) x) * u.gradient k x)) volume :=
        hφ_L2.integrable_mul (memLp_real_smul_bdd (u.gradient_memLp k)
          (hcont.comp (hun_cd (ns i)).continuous).aestronglyMeasurable M (fun x => hbd (un (ns i) x)))
      rw [← integral_add hint1 hint2]
      refine integral_congr_ae (ae_of_all _ fun x => ?_); dsimp only; ring
    simp_rw [hsum]
    simpa using (hRHS_part1.add hRHS_part2).neg
  have hLHS_eq : (fun i => ∫ x, (fderiv ℝ φ x e) * F (un (ns i) x)) =
      fun i => -(∫ x, φ x * (F' (un (ns i) x) * gn (ns i) x)) := funext hibp
  rw [hLHS_eq] at hLHS_tend
  have heq := tendsto_nhds_unique hLHS_tend hRHS_tend
  simpa only [smul_eq_mul] using heq

/-- Chain rule for genuine `H¹`: `F ∘ u ∈ H¹` when `F ∈ C¹(ℝ)`, `F(0) = 0`, and `F'` is uniformly bounded. -/
def h1CompC1 {d : ℕ} (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (F F' : ℝ → ℝ)
    (hderiv : ∀ r, HasDerivAt F (F' r) r) (hcont : Continuous F')
    (hzero : F 0 = 0) (M : ℝ) (hM : 0 ≤ M) (hbd : ∀ r, ‖F' r‖ ≤ M) : H1 (Fin d) ℝ :=
  have hF_lip : ∀ a b : ℝ, ‖F a - F b‖ ≤ M * ‖a - b‖ := fun a b =>
    Convex.norm_image_sub_le_of_norm_hasDerivWithin_le
      (fun x _ => (hderiv x).hasDerivWithinAt) (fun x _ => hbd x) convex_univ (Set.mem_univ b) (Set.mem_univ a)
  have hF_cont : Continuous F := continuous_iff_continuousAt.mpr fun r => (hderiv r).continuousAt
  { value := fun x => F (u.value x)
    gradient := fun k x => F' (u.value x) * u.gradient k x
    value_memLp := by
      refine (u.value_memLp.norm.const_mul M).mono'
        (hF_cont.comp_aestronglyMeasurable u.value_memLp.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
      simpa [hzero] using hF_lip (u.value x) 0
    gradient_memLp := fun k =>
      memLp_real_smul_bdd (u.gradient_memLp k)
        (hcont.comp_aestronglyMeasurable u.value_memLp.aestronglyMeasurable) M (fun x => hbd (u.value x))
    weak_gradient := fun k φ hφ hsupp =>
      h1CompC1_true u hu F F' hderiv hcont hzero M hM hbd k φ (hφ.of_le le_top) hsupp }

lemma h1CompC1_isTrueH1 {d : ℕ} (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (F F' : ℝ → ℝ)
    (hderiv : ∀ r, HasDerivAt F (F' r) r) (hcont : Continuous F')
    (hzero : F 0 = 0) (M : ℝ) (hM : 0 ≤ M) (hbd : ∀ r, ‖F' r‖ ≤ M) :
    IsTrueH1 (h1CompC1 u hu F F' hderiv hcont hzero M hM hbd) :=
  h1CompC1_true u hu F F' hderiv hcont hzero M hM hbd

/-- Weak derivative of `u^2` along coordinate `k` for genuine `u ∈ H¹(ℝ^d; ℝ)`. -/
lemma h1SqWeakDeriv {d : ℕ} (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (k : Fin d)
    (φ : Space (Fin d) → ℝ) (hφ : ContDiff ℝ (↑(⊤ : ℕ∞)) φ) (hsupp : HasCompactSupport φ) :
    (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) * u.value x ^ 2) =
      -(∫ x, φ x * (2 * u.value x * u.gradient k x)) := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  let rn : ℕ → ℝ := fun n => 1 / ((n : ℝ) + 1)
  have hrn : ∀ n, 0 < rn n := fun n => by positivity
  let un : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) u.value
  let gn : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) (u.gradient k)
  have hun_cd : ∀ n, ContDiff ℝ (↑(⊤ : ℕ∞)) (un n) := fun n =>
    moll_contDiff (rn n) (hrn n) (u.value_memLp.locallyIntegrable (by norm_num))
  have hun_deriv : ∀ n x, fderiv ℝ (un n) x e = gn n x := fun n x =>
    moll_H1_deriv u hu (rn n) (hrn n) k x
  have hun_L2 : ∀ n, MemLp (un n) 2 volume := fun n => moll_memLp_two (rn n) (hrn n) u.value_memLp
  have hgn_L2 : ∀ n, MemLp (gn n) 2 volume := fun n => moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k)
  have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  obtain ⟨Cdφ, hCdφ⟩ := hderiv_φ_cont.bounded_above_of_compact_support hderiv_φ_cs
  obtain ⟨Cφ, hCφ⟩ := hφ.continuous.bounded_above_of_compact_support hsupp
  have h2φ_bd : ∀ x, ‖2 * φ x‖ ≤ 2 * max Cφ 0 := fun x => by
    rw [norm_mul, Real.norm_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]
    exact mul_le_mul_of_nonneg_left ((hCφ x).trans (le_max_left _ _)) (by norm_num)
  have hibp : ∀ n : ℕ,
      (∫ x, (fderiv ℝ φ x e) * (un n x * un n x)) =
        -(∫ x, (2 * φ x) * (un n x * gn n x)) := by
    intro n
    let G : Space (Fin d) → ℝ := fun x => φ x * (un n x * un n x)
    have hG_cd : ContDiff ℝ 1 G :=
      (hφ.of_le one_le_infty).mul (((hun_cd n).of_le one_le_infty).mul ((hun_cd n).of_le one_le_infty))
    have hG_cs : HasCompactSupport G := hsupp.mul_right
    have hG_zero := integral_fderiv_eq_zero_of_hasCompactSupport k hG_cd hG_cs
    have hG_fd : ∀ x, fderiv ℝ G x e =
        (fderiv ℝ φ x e) * (un n x * un n x) + (2 * φ x) * (un n x * gn n x) := fun x => by
      have h1 : HasFDerivAt (fun y => un n y * un n y)
          (un n x • fderiv ℝ (un n) x + un n x • fderiv ℝ (un n) x) x :=
        ((hun_cd n).differentiable (by simp) x).hasFDerivAt.mul
          ((hun_cd n).differentiable (by simp) x).hasFDerivAt
      have h2 : HasFDerivAt G
          (φ x • (un n x • fderiv ℝ (un n) x + un n x • fderiv ℝ (un n) x) +
            (un n x * un n x) • fderiv ℝ φ x) x :=
        (hφ.differentiable (by simp) x).hasFDerivAt.mul h1
      rw [h2.fderiv]
      simp [hun_deriv]; ring
    have hint1 : Integrable (fun x => (fderiv ℝ φ x e) * (un n x * un n x)) volume := by
      have h1 : MemLp (fun x => (fderiv ℝ φ x e) * un n x) 2 volume :=
        memLp_real_smul_bdd (hun_L2 n) hderiv_φ_cont.aestronglyMeasurable Cdφ hCdφ
      exact (h1.integrable_mul (hun_L2 n)).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
    have hint2 : Integrable (fun x => (2 * φ x) * (un n x * gn n x)) volume := by
      have h1 : MemLp (fun x => (2 * φ x) * un n x) 2 volume :=
        memLp_real_smul_bdd (hun_L2 n) (continuous_const.mul hφ.continuous).aestronglyMeasurable
          (2 * max Cφ 0) h2φ_bd
      exact (h1.integrable_mul (hgn_L2 n)).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
    change ∫ x, fderiv ℝ G x e = 0 at hG_zero
    simp_rw [hG_fd] at hG_zero
    rw [integral_add hint1 hint2] at hG_zero
    linarith
  have hLHS_tend := integral_mul_L2_tendsto hderiv_φ_cont.aestronglyMeasurable Cdφ hCdφ
    hun_L2 hun_L2 u.value_memLp u.value_memLp
    (fun n => moll_eLpNorm_two_le (rn n) (hrn n) u.value_memLp)
    (moll_tendsto_L2 u.value_memLp) (moll_tendsto_L2 u.value_memLp)
  have hRHS_tend := (integral_mul_L2_tendsto (w := fun x => 2 * φ x)
    (continuous_const.mul hφ.continuous).aestronglyMeasurable (2 * max Cφ 0) h2φ_bd
    hun_L2 hgn_L2 u.value_memLp (u.gradient_memLp k)
    (fun n => moll_eLpNorm_two_le (rn n) (hrn n) (u.gradient_memLp k))
    (moll_tendsto_L2 u.value_memLp) (moll_tendsto_L2 (u.gradient_memLp k))).neg
  rw [show (fun n => ∫ x, (fderiv ℝ φ x e) * (un n x * un n x)) =
      fun n => -(∫ x, (2 * φ x) * (un n x * gn n x)) from funext hibp] at hLHS_tend
  have heq := tendsto_nhds_unique hLHS_tend hRHS_tend
  convert heq using 1
  · exact integral_congr_ae (ae_of_all _ fun x => by ring)
  · congr 1; exact integral_congr_ae (ae_of_all _ fun x => by ring)

private lemma h1MulC1Coord0_true {d : ℕ} (hd : 1 ≤ d) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u)
    (g g' : ℝ → ℂ) (hderiv : ∀ t, HasDerivAt g (g' t) t) (hcont : Continuous g')
    (Cg Cdg : ℝ) (hg_bd : ∀ t, ‖g t‖ ≤ Cg) (hdg_bd : ∀ t, ‖g' t‖ ≤ Cdg) :
    let i0 : Fin d := ⟨0, hd⟩
    ∀ (k : Fin d) (φ : Space (Fin d) → ℝ), ContDiff ℝ (↑(⊤ : ℕ∞)) φ → HasCompactSupport φ →
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • (g (x i0) * (u.value x : ℂ))) =
        -(∫ x, φ x • ((if k = i0 then g' (x i0) * (u.value x : ℂ) else 0) + g (x i0) * (u.gradient k x : ℂ))) := by
  intro i0 k φ hφ hsupp
  have hg_cont : Continuous g := continuous_iff_continuousAt.mpr fun t => (hderiv t).continuousAt
  let huC : H1 (Fin d) ℂ := h1OfReal u
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  let rn : ℕ → ℝ := fun n => 1 / ((n : ℝ) + 1)
  have hrn : ∀ n, 0 < rn n := fun n => by positivity
  let un : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) u.value
  let gn : ℕ → Space (Fin d) → ℝ := fun n => moll (rn n) (hrn n) (u.gradient k)
  have hun_cd : ∀ n, ContDiff ℝ (↑(⊤ : ℕ∞)) (un n) := fun n =>
    moll_contDiff (rn n) (hrn n) (u.value_memLp.locallyIntegrable (by norm_num))
  have hun_deriv : ∀ n x, fderiv ℝ (un n) x e = gn n x := fun n x =>
    moll_H1_deriv u hu (rn n) (hrn n) k x
  have hun_L2 : ∀ n, MemLp (fun x => (un n x : ℂ)) 2 volume := fun n => by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' (moll_memLp_two (rn n) (hrn n) u.value_memLp)
  have hgn_L2 : ∀ n, MemLp (fun x => (gn n x : ℂ)) 2 volume := fun n => by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' (moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k))
  have hun_tend : Tendsto (fun n => eLpNorm ((fun x => (un n x : ℂ)) - huC.value) 2 volume) atTop (nhds 0) := by
    have hEq : ∀ n, eLpNorm ((fun x => (un n x : ℂ)) - huC.value) 2 volume =
        eLpNorm (un n - u.value) 2 volume := fun n => by
      refine eLpNorm_congr_norm_ae ((hun_L2 n).sub huC.value_memLp).aestronglyMeasurable
        ((moll_memLp_two (rn n) (hrn n) u.value_memLp).sub u.value_memLp).aestronglyMeasurable
        (ae_of_all _ fun x => ?_)
      simp only [Pi.sub_apply, huC, h1OfReal, ← Complex.ofReal_sub, Complex.norm_real]
    simp_rw [hEq]; exact moll_tendsto_L2 u.value_memLp
  have hgn_tend : Tendsto (fun n => eLpNorm ((fun x => (gn n x : ℂ)) - huC.gradient k) 2 volume) atTop (nhds 0) := by
    have hEq : ∀ n, eLpNorm ((fun x => (gn n x : ℂ)) - huC.gradient k) 2 volume =
        eLpNorm (gn n - u.gradient k) 2 volume := fun n => by
      refine eLpNorm_congr_norm_ae ((hgn_L2 n).sub (huC.gradient_memLp k)).aestronglyMeasurable
        ((moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k)).sub (u.gradient_memLp k)).aestronglyMeasurable
        (ae_of_all _ fun x => ?_)
      simp only [Pi.sub_apply, huC, h1OfReal, ← Complex.ofReal_sub, Complex.norm_real]
    simp_rw [hEq]; exact moll_tendsto_L2 (u.gradient_memLp k)
  have hderiv_φ_cs := hasCompactSupport_fderiv_dir hsupp k
  have hderiv_φ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hφ_L2 : MemLp (fun x => (φ x : ℂ)) 2 volume := by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp'
      (hφ.continuous.memLp_of_hasCompactSupport hsupp)
  have hdφ_L2 : MemLp (fun x => (fderiv ℝ φ x e : ℂ)) 2 volume := by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp'
      (hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs)
  have hcoord0_cont : Continuous (fun x : Space (Fin d) => x i0) := PiLp.continuous_apply 2 (fun _ => ℝ) i0
  have hg_ae : AEStronglyMeasurable (fun x : Space (Fin d) => g (x i0)) volume :=
    (hg_cont.comp hcoord0_cont).aestronglyMeasurable
  have hg'_ae : AEStronglyMeasurable (fun x : Space (Fin d) => g' (x i0)) volume :=
    (hcont.comp hcoord0_cont).aestronglyMeasurable
  have hibp_real : ∀ (h h' : ℝ → ℝ), (∀ t, HasDerivAt h (h' t) t) → Continuous h' →
      (∀ t, ‖h t‖ ≤ Cg) → (∀ t, ‖h' t‖ ≤ Cdg) → ∀ n : ℕ,
      (∫ x, (fderiv ℝ φ x e) * h (x i0) * un n x) =
        -(∫ x, φ x * ((if k = i0 then h' (x i0) * un n x else 0) + h (x i0) * gn n x)) := by
    intro h h' hhd hh'c hhbd hh'bd n
    have hh_cd : ContDiff ℝ 1 h := contDiff_one_iff_deriv.mpr
      ⟨fun t => (hhd t).differentiableAt, by
        have : deriv h = h' := funext fun t => (hhd t).deriv
        rw [this]; exact hh'c⟩
    let coord0 : Space (Fin d) →L[ℝ] ℝ := EuclideanSpace.proj i0
    let G : Space (Fin d) → ℝ := fun x => φ x * h (x i0) * un n x
    have hG_cd : ContDiff ℝ 1 G :=
      ((hφ.of_le one_le_infty).mul (hh_cd.comp coord0.contDiff)).mul ((hun_cd n).of_le one_le_infty)
    have hG_cs : HasCompactSupport G := (hsupp.mul_right).mul_right
    have hG_zero := integral_fderiv_eq_zero_of_hasCompactSupport k hG_cd hG_cs
    have hcoord0_e : coord0 e = if k = i0 then 1 else 0 := by
      change (EuclideanSpace.basisFun (Fin d) ℝ k) i0 = _
      simp [EuclideanSpace.basisFun_apply, eq_comm]
    have hG_fd : ∀ x, fderiv ℝ G x e =
        (fderiv ℝ φ x e) * h (x i0) * un n x +
          φ x * ((if k = i0 then h' (x i0) * un n x else 0) + h (x i0) * gn n x) := fun x => by
      have hhx : HasFDerivAt (fun y : Space (Fin d) => h (y i0)) ((h' (x i0)) • coord0) x :=
        (hhd (x i0)).comp_hasFDerivAt x coord0.hasFDerivAt
      have hφh : HasFDerivAt (fun y => φ y * h (y i0))
          (φ x • ((h' (x i0)) • coord0) + h (x i0) • fderiv ℝ φ x) x :=
        (hφ.differentiable (by simp) x).hasFDerivAt.mul hhx
      have hAll : HasFDerivAt G
          ((φ x * h (x i0)) • fderiv ℝ (un n) x +
            un n x • (φ x • ((h' (x i0)) • coord0) + h (x i0) • fderiv ℝ φ x)) x :=
        hφh.mul ((hun_cd n).differentiable (by simp) x).hasFDerivAt
      rw [hAll.fderiv]
      simp only [ContinuousLinearMap.add_apply, ContinuousLinearMap.smul_apply,
        hun_deriv, hcoord0_e, smul_eq_mul]
      by_cases hk : k = i0 <;> simp [hk] <;> ring
    have hφ_L2r : MemLp φ 2 volume := hφ.continuous.memLp_of_hasCompactSupport hsupp
    have hdφ_L2r : MemLp (fun x => fderiv ℝ φ x e) 2 volume :=
      hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs
    have hh_ae : AEStronglyMeasurable (fun x : Space (Fin d) => h (x i0)) volume :=
      (hh_cd.continuous.comp hcoord0_cont).aestronglyMeasurable
    have hh'_ae : AEStronglyMeasurable (fun x : Space (Fin d) => h' (x i0)) volume :=
      (hh'c.comp hcoord0_cont).aestronglyMeasurable
    have hint1 : Integrable (fun x => (fderiv ℝ φ x e) * h (x i0) * un n x) volume := by
      have h1 : MemLp (fun x => h (x i0) * un n x) 2 volume :=
        memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp) hh_ae Cg (fun x => hhbd (x i0))
      exact (hdφ_L2r.integrable_mul h1).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
    have hint2 : Integrable (fun x => φ x * ((if k = i0 then h' (x i0) * un n x else 0) + h (x i0) * gn n x)) volume := by
      have h2a : MemLp (fun x => if k = i0 then h' (x i0) * un n x else 0) 2 volume := by
        by_cases hk : k = i0
        · simp only [hk, ite_true]
          exact memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp) hh'_ae Cdg (fun x => hh'bd (x i0))
        · simp only [hk, ite_false]; exact MemLp.zero
      have h2b : MemLp (fun x => h (x i0) * gn n x) 2 volume :=
        memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k)) hh_ae Cg (fun x => hhbd (x i0))
      exact hφ_L2r.integrable_mul (h2a.add h2b)
    change ∫ x, fderiv ℝ G x e = 0 at hG_zero
    simp_rw [hG_fd] at hG_zero
    rw [integral_add hint1 hint2] at hG_zero
    linarith
  have hre_d : ∀ t, HasDerivAt (fun s => (g s).re) (g' t).re t := fun t =>
    Complex.reCLM.hasFDerivAt.comp_hasDerivAt t (hderiv t)
  have him_d : ∀ t, HasDerivAt (fun s => (g s).im) (g' t).im t := fun t =>
    Complex.imCLM.hasFDerivAt.comp_hasDerivAt t (hderiv t)
  have hibp : ∀ n : ℕ,
      (∫ x, ((fderiv ℝ φ x e : ℂ) * g (x i0)) * (un n x : ℂ)) =
        -(∫ x, ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * (un n x : ℂ)) -
        (∫ x, ((φ x : ℂ) * g (x i0)) * (gn n x : ℂ)) := by
    intro n
    have hre := hibp_real (fun t => (g t).re) (fun t => (g' t).re) hre_d
      (Complex.reCLM.continuous.comp hcont)
      (fun t => (Complex.abs_re_le_norm _).trans (hg_bd t))
      (fun t => (Complex.abs_re_le_norm _).trans (hdg_bd t)) n
    have him := hibp_real (fun t => (g t).im) (fun t => (g' t).im) him_d
      (Complex.imCLM.continuous.comp hcont)
      (fun t => (Complex.abs_im_le_norm _).trans (hg_bd t))
      (fun t => (Complex.abs_im_le_norm _).trans (hdg_bd t)) n
    have hgre_ae : AEStronglyMeasurable (fun x : Space (Fin d) => (g (x i0)).re) volume :=
      ((Complex.reCLM.continuous.comp hg_cont).comp hcoord0_cont).aestronglyMeasurable
    have hgim_ae : AEStronglyMeasurable (fun x : Space (Fin d) => (g (x i0)).im) volume :=
      ((Complex.imCLM.continuous.comp hg_cont).comp hcoord0_cont).aestronglyMeasurable
    have hg're_ae : AEStronglyMeasurable (fun x : Space (Fin d) => (g' (x i0)).re) volume :=
      ((Complex.reCLM.continuous.comp hcont).comp hcoord0_cont).aestronglyMeasurable
    have hg'im_ae : AEStronglyMeasurable (fun x : Space (Fin d) => (g' (x i0)).im) volume :=
      ((Complex.imCLM.continuous.comp hcont).comp hcoord0_cont).aestronglyMeasurable
    have hLHS_re : (∫ x, ((fderiv ℝ φ x e : ℂ) * g (x i0)) * (un n x : ℂ)) =
        ((∫ x, (fderiv ℝ φ x e) * (g (x i0)).re * un n x : ℝ) : ℂ) +
          Complex.I * ((∫ x, (fderiv ℝ φ x e) * (g (x i0)).im * un n x : ℝ) : ℂ) := by
      have hdφ_L2r' : MemLp (fun x => fderiv ℝ φ x e) 2 volume :=
        hderiv_φ_cont.memLp_of_hasCompactSupport hderiv_φ_cs
      have h1 : Integrable (fun x => (fderiv ℝ φ x e) * (g (x i0)).re * un n x) volume := by
        have hL := memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp)
          hgre_ae Cg (fun x => (Complex.abs_re_le_norm _).trans (hg_bd (x i0)))
        exact (hdφ_L2r'.integrable_mul hL).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
      have h2 : Integrable (fun x => (fderiv ℝ φ x e) * (g (x i0)).im * un n x) volume := by
        have hL := memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp)
          hgim_ae Cg (fun x => (Complex.abs_im_le_norm _).trans (hg_bd (x i0)))
        exact (hdφ_L2r'.integrable_mul hL).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
      simp only [← Complex.ofRealCLM_apply]
      rw [← Complex.ofRealCLM.integral_comp_comm h1, ← Complex.ofRealCLM.integral_comp_comm h2,
        ← integral_const_mul, ← integral_add (Complex.ofRealCLM.integrable_comp h1)
          ((Complex.ofRealCLM.integrable_comp h2).const_mul Complex.I)]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      dsimp only
      have hd' : g (x i0) = ((g (x i0)).re : ℂ) + ((g (x i0)).im : ℂ) * Complex.I :=
        (Complex.re_add_im _).symm
      conv_lhs => rw [hd']
      simp only [Complex.ofRealCLM_apply]; push_cast; ring
    have hRHS_re : (∫ x, ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * (un n x : ℂ)) +
        (∫ x, ((φ x : ℂ) * g (x i0)) * (gn n x : ℂ)) =
        ((∫ x, φ x * ((if k = i0 then (g' (x i0)).re * un n x else 0) + (g (x i0)).re * gn n x) : ℝ) : ℂ) +
          Complex.I * ((∫ x, φ x * ((if k = i0 then (g' (x i0)).im * un n x else 0) + (g (x i0)).im * gn n x) : ℝ) : ℂ) := by
      have hφ_L2r : MemLp φ 2 volume := hφ.continuous.memLp_of_hasCompactSupport hsupp
      have h1 : Integrable (fun x => φ x * ((if k = i0 then (g' (x i0)).re * un n x else 0) + (g (x i0)).re * gn n x)) volume := by
        have ha : MemLp (fun x => if k = i0 then (g' (x i0)).re * un n x else 0) 2 volume := by
          by_cases hk : k = i0
          · simp only [hk, ite_true]
            exact memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp)
              hg're_ae Cdg (fun x => (Complex.abs_re_le_norm _).trans (hdg_bd (x i0)))
          · simp only [hk, ite_false]; exact MemLp.zero
        have hb : MemLp (fun x => (g (x i0)).re * gn n x) 2 volume :=
          memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k))
            hgre_ae Cg (fun x => (Complex.abs_re_le_norm _).trans (hg_bd (x i0)))
        exact hφ_L2r.integrable_mul (ha.add hb)
      have h2 : Integrable (fun x => φ x * ((if k = i0 then (g' (x i0)).im * un n x else 0) + (g (x i0)).im * gn n x)) volume := by
        have ha : MemLp (fun x => if k = i0 then (g' (x i0)).im * un n x else 0) 2 volume := by
          by_cases hk : k = i0
          · simp only [hk, ite_true]
            exact memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) u.value_memLp)
              hg'im_ae Cdg (fun x => (Complex.abs_im_le_norm _).trans (hdg_bd (x i0)))
          · simp only [hk, ite_false]; exact MemLp.zero
        have hb : MemLp (fun x => (g (x i0)).im * gn n x) 2 volume :=
          memLp_real_smul_bdd (moll_memLp_two (rn n) (hrn n) (u.gradient_memLp k))
            hgim_ae Cg (fun x => (Complex.abs_im_le_norm _).trans (hg_bd (x i0)))
        exact hφ_L2r.integrable_mul (ha.add hb)
      have hA : Integrable (fun x => ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * (un n x : ℂ)) volume := by
        by_cases hk : k = i0
        · simp only [hk, ite_true]
          have hL := memLp_complex_mul_bdd (hun_L2 n) hg'_ae Cdg (fun x => hdg_bd (x i0))
          exact (hφ_L2.integrable_mul hL).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
        · simp only [hk, ite_false, mul_zero, zero_mul]; exact integrable_zero _ _ _
      have hB : Integrable (fun x => ((φ x : ℂ) * g (x i0)) * (gn n x : ℂ)) volume := by
        have hL := memLp_complex_mul_bdd (hgn_L2 n) hg_ae Cg (fun x => hg_bd (x i0))
        exact (hφ_L2.integrable_mul hL).congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
      rw [← integral_add hA hB]
      simp only [← Complex.ofRealCLM_apply]
      rw [← Complex.ofRealCLM.integral_comp_comm h1,
        ← Complex.ofRealCLM.integral_comp_comm h2, ← integral_const_mul,
        ← integral_add (Complex.ofRealCLM.integrable_comp h1)
          ((Complex.ofRealCLM.integrable_comp h2).const_mul Complex.I)]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      dsimp only
      have hd1 : g (x i0) = ((g (x i0)).re : ℂ) + ((g (x i0)).im : ℂ) * Complex.I :=
        (Complex.re_add_im _).symm
      have hd2 : g' (x i0) = ((g' (x i0)).re : ℂ) + ((g' (x i0)).im : ℂ) * Complex.I :=
        (Complex.re_add_im _).symm
      by_cases hk : k = i0
      · simp only [hk, ite_true, Complex.ofRealCLM_apply]
        conv_lhs => rw [hd1, hd2]
        push_cast; ring
      · simp only [hk, ite_false, mul_zero, zero_mul, zero_add, Complex.ofRealCLM_apply]
        conv_lhs => rw [hd1]
        push_cast; ring
    rw [hLHS_re, hre, him]
    push_cast
    have hneg : -((∫ x, φ x * ((if k = i0 then (g' (x i0)).re * un n x else 0) + (g (x i0)).re * gn n x) : ℝ) : ℂ) +
        Complex.I * -((∫ x, φ x * ((if k = i0 then (g' (x i0)).im * un n x else 0) + (g (x i0)).im * gn n x) : ℝ) : ℂ) =
        -(((∫ x, φ x * ((if k = i0 then (g' (x i0)).re * un n x else 0) + (g (x i0)).re * gn n x) : ℝ) : ℂ) +
          Complex.I * ((∫ x, φ x * ((if k = i0 then (g' (x i0)).im * un n x else 0) + (g (x i0)).im * gn n x) : ℝ) : ℂ)) := by
      ring
    rw [hneg, ← hRHS_re]; ring
  have hw1 : MemLp (fun x => (fderiv ℝ φ x e : ℂ) * g (x i0)) 2 volume :=
    (memLp_complex_mul_bdd hdφ_L2 hg_ae Cg (fun x => hg_bd (x i0))).ae_eq (ae_of_all _ fun x => mul_comm _ _)
  have hw2 : MemLp (fun x => (φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) 2 volume := by
    by_cases hk : k = i0
    · simp only [hk, ite_true]
      exact (memLp_complex_mul_bdd hφ_L2 hg'_ae Cdg (fun x => hdg_bd (x i0))).ae_eq
        (ae_of_all _ fun x => mul_comm _ _)
    · simp only [hk, ite_false, mul_zero]; exact MemLp.zero
  have hw3 : MemLp (fun x => (φ x : ℂ) * g (x i0)) 2 volume :=
    (memLp_complex_mul_bdd hφ_L2 hg_ae Cg (fun x => hg_bd (x i0))).ae_eq
      (ae_of_all _ fun x => mul_comm _ _)
  have hL := integral_tendsto_of_L2_tendsto hw1 hun_L2 huC.value_memLp hun_tend
  have hR1 := integral_tendsto_of_L2_tendsto hw2 hun_L2 huC.value_memLp hun_tend
  have hR2 := integral_tendsto_of_L2_tendsto hw3 hgn_L2 (huC.gradient_memLp k) hgn_tend
  have hR := (hR1.neg).sub hR2
  rw [show (fun n => ∫ x, ((fderiv ℝ φ x e : ℂ) * g (x i0)) * (un n x : ℂ)) =
      fun n => -(∫ x, ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * (un n x : ℂ)) -
        (∫ x, ((φ x : ℂ) * g (x i0)) * (gn n x : ℂ)) from funext hibp] at hL
  have heq := tendsto_nhds_unique hL hR
  have hLHS_simp : (∫ x, (fderiv ℝ φ x e) • (g (x i0) * (u.value x : ℂ))) =
      ∫ x, ((fderiv ℝ φ x e : ℂ) * g (x i0)) * huC.value x :=
    integral_congr_ae (ae_of_all _ fun x => by simp [huC, h1OfReal, Complex.real_smul, mul_assoc])
  have hRHS_simp : -(∫ x, φ x • ((if k = i0 then g' (x i0) * (u.value x : ℂ) else 0) +
        g (x i0) * (u.gradient k x : ℂ))) =
      -(∫ x, ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * huC.value x) -
        (∫ x, ((φ x : ℂ) * g (x i0)) * huC.gradient k x) := by
    have hadd : (∫ x, (((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * huC.value x +
          ((φ x : ℂ) * g (x i0)) * huC.gradient k x)) =
        (∫ x, ((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * huC.value x) +
          (∫ x, ((φ x : ℂ) * g (x i0)) * huC.gradient k x) :=
      integral_add (hw2.integrable_mul huC.value_memLp) (hw3.integrable_mul (huC.gradient_memLp k))
    have hEq_int : (∫ x, φ x • ((if k = i0 then g' (x i0) * (u.value x : ℂ) else 0) +
          g (x i0) * (u.gradient k x : ℂ))) =
        ∫ x, (((φ x : ℂ) * (if k = i0 then g' (x i0) else 0)) * huC.value x +
          ((φ x : ℂ) * g (x i0)) * huC.gradient k x) := by
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      by_cases hk : k = i0 <;> simp [hk, huC, h1OfReal, Complex.real_smul] <;> ring
    rw [hEq_int, hadd]; ring
  rw [hLHS_simp, hRHS_simp]
  exact heq

/-- Multiply genuine `u ∈ H¹(ℝ^d; ℝ)` by a bounded `C¹` function `g : ℝ → ℂ` of coordinate `0`. -/
def h1MulC1Coord0 {d : ℕ} (hd : 1 ≤ d) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (g g' : ℝ → ℂ)
    (hderiv : ∀ t, HasDerivAt g (g' t) t) (hcont : Continuous g')
    (Cg Cdg : ℝ) (hg_bd : ∀ t, ‖g t‖ ≤ Cg) (hdg_bd : ∀ t, ‖g' t‖ ≤ Cdg) : H1 (Fin d) ℂ :=
  let i0 : Fin d := ⟨0, hd⟩
  have hg_cont : Continuous g := continuous_iff_continuousAt.mpr fun t => (hderiv t).continuousAt
  have hcoord0_cont : Continuous (fun x : Space (Fin d) => x i0) := PiLp.continuous_apply 2 (fun _ => ℝ) i0
  have hg_ae : AEStronglyMeasurable (fun x : Space (Fin d) => g (x i0)) volume :=
    (hg_cont.comp hcoord0_cont).aestronglyMeasurable
  have hg'_ae : AEStronglyMeasurable (fun x : Space (Fin d) => g' (x i0)) volume :=
    (hcont.comp hcoord0_cont).aestronglyMeasurable
  have huC_val : MemLp (fun x => (u.value x : ℂ)) 2 volume :=
    (h1OfReal u).value_memLp
  have huC_grad : ∀ k, MemLp (fun x => (u.gradient k x : ℂ)) 2 volume :=
    fun k => (h1OfReal u).gradient_memLp k
  { value := fun x => g (x i0) * (u.value x : ℂ)
    gradient := fun k x =>
      (if k = i0 then g' (x i0) * (u.value x : ℂ) else 0) + g (x i0) * (u.gradient k x : ℂ)
    value_memLp := memLp_complex_mul_bdd huC_val hg_ae Cg (fun x => hg_bd (x i0))
    gradient_memLp := fun k => by
      refine MemLp.add ?_ (memLp_complex_mul_bdd (huC_grad k) hg_ae Cg (fun x => hg_bd (x i0)))
      by_cases hk : k = i0
      · simp only [hk, ite_true]
        exact memLp_complex_mul_bdd huC_val hg'_ae Cdg (fun x => hdg_bd (x i0))
      · simp only [hk, ite_false]; exact MemLp.zero
    weak_gradient := fun k φ hφ hsupp =>
      h1MulC1Coord0_true hd u hu g g' hderiv hcont Cg Cdg hg_bd hdg_bd k φ (hφ.of_le le_top) hsupp }

lemma h1MulC1Coord0_isTrueH1 {d : ℕ} (hd : 1 ≤ d) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u)
    (g g' : ℝ → ℂ) (hderiv : ∀ t, HasDerivAt g (g' t) t) (hcont : Continuous g')
    (Cg Cdg : ℝ) (hg_bd : ∀ t, ‖g t‖ ≤ Cg) (hdg_bd : ∀ t, ‖g' t‖ ≤ Cdg) :
    IsTrueH1 (h1MulC1Coord0 hd u hu g g' hderiv hcont Cg Cdg hg_bd hdg_bd) :=
  h1MulC1Coord0_true hd u hu g g' hderiv hcont Cg Cdg hg_bd hdg_bd

/-! ### Section 5: 1D Harriman Slater Determinant Construction (`harriman_bounded_N`) -/

private def splitCoord0Equiv (m : ℕ) : Space (Fin (m + 1)) ≃ᵐ ℝ × Space (Fin m) :=
  (MeasurableEquiv.toLp 2 (Fin (m + 1) → ℝ)).symm.trans
    ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) 0).trans
      (MeasurableEquiv.prodCongr (MeasurableEquiv.refl ℝ) (MeasurableEquiv.toLp 2 (Fin m → ℝ))))

private lemma volume_preserving_splitCoord0Equiv (m : ℕ) :
    MeasurePreserving (splitCoord0Equiv m) volume (volume.prod volume) := by
  have h1 := PiLp.volume_preserving_ofLp (Fin (m + 1))
  have h2 := volume_preserving_piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) 0
  have h3 : MeasurePreserving (MeasurableEquiv.prodCongr (MeasurableEquiv.refl ℝ)
      (MeasurableEquiv.toLp 2 (Fin m → ℝ))) (volume.prod volume) (volume.prod volume) :=
    (MeasurePreserving.id volume).prod (PiLp.volume_preserving_toLp (Fin m))
  exact h3.comp (h2.comp h1)

private lemma splitCoord0Equiv_fst {m : ℕ} (x : Space (Fin (m + 1))) :
    (splitCoord0Equiv m x).1 = x 0 := rfl

private lemma splitCoord0Equiv_symm_zero {m : ℕ} (t : ℝ) (y : Space (Fin m)) :
    (splitCoord0Equiv m).symm (t, y) 0 = t := rfl

private lemma splitCoord0Equiv_symm_succ {m : ℕ} (t : ℝ) (y : Space (Fin m)) (j : Fin m) :
    (splitCoord0Equiv m).symm (t, y) j.succ = y j := rfl

private lemma tendsto_integral_Iic_atBot {f : ℝ → ℝ} (hf : Integrable f volume) :
    Tendsto (fun t : ℝ => ∫ x in Set.Iic t, f x) atBot (nhds 0) := by
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) =
      fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [hrew, show (0 : ℝ) = ∫ _ : ℝ, (0 : ℝ) by simp]
  refine tendsto_integral_filter_of_dominated_convergence (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm (ae_of_all _ fun x => ?_)
  refine tendsto_const_nhds.congr' ?_
  filter_upwards [eventually_lt_atBot x] with t ht
  exact (Set.indicator_of_notMem (s := Set.Iic t) (not_le.mpr ht) f).symm

private lemma tendsto_integral_Iic_atTop {f : ℝ → ℝ} (hf : Integrable f volume) :
    Tendsto (fun t : ℝ => ∫ x in Set.Iic t, f x) atTop (nhds (∫ x, f x)) := by
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) =
      fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [hrew]
  refine tendsto_integral_filter_of_dominated_convergence (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm (ae_of_all _ fun x => ?_)
  refine tendsto_const_nhds.congr' ?_
  filter_upwards [eventually_ge_atTop x] with t ht
  exact (Set.indicator_of_mem (s := Set.Iic t) ht f).symm

private lemma continuous_integral_Iic {f : ℝ → ℝ} (hf : Integrable f volume) :
    Continuous (fun t : ℝ => ∫ x in Set.Iic t, f x) := by
  rw [continuous_iff_continuousAt]
  intro t₀
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) =
      fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [ContinuousAt, hrew, ← integral_indicator measurableSet_Iic]
  refine tendsto_integral_filter_of_dominated_convergence (l := nhds t₀) (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm ?_
  have hne : ∀ᵐ x : ℝ ∂volume, x ≠ t₀ := by
    rw [ae_iff]; simp
  filter_upwards [hne] with x hx
  rcases lt_or_gt_of_ne hx with hlt | hgt
  · rw [Set.indicator_of_mem (s := Set.Iic t₀) hlt.le]
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_nhds hlt] with t ht
    exact (Set.indicator_of_mem (s := Set.Iic t) ht.le f).symm
  · rw [Set.indicator_of_notMem (s := Set.Iic t₀) (not_le.mpr hgt)]
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_lt_nhds hgt] with t ht
    exact (Set.indicator_of_notMem (s := Set.Iic t) (not_le.mpr ht) f).symm

private lemma hasDerivAt_integral_Iic {f : ℝ → ℝ} (hf_int : Integrable f volume)
    (hf_cont : Continuous f) (t₀ : ℝ) :
    HasDerivAt (fun t : ℝ => ∫ x in Set.Iic t, f x) (f t₀) t₀ := by
  let a : ℝ := t₀ - 1
  have h1 : HasDerivAt (fun t : ℝ => (∫ x in Set.Iic a, f x) + ∫ x in a..t, f x) (f t₀) t₀ := by
    have hd := intervalIntegral.integral_hasDerivAt_right (hf_cont.intervalIntegrable a t₀)
      (hf_cont.stronglyMeasurableAtFilter volume (nhds t₀)) hf_cont.continuousAt
    exact ((hasDerivAt_const t₀ (∫ x in Set.Iic a, f x)).add hd).congr_deriv (zero_add _)
  refine h1.congr_of_eventuallyEq ?_
  filter_upwards [eventually_gt_nhds (by linarith : a < t₀)] with t ht
  rw [intervalIntegral.integral_of_le ht.le, ← setIntegral_union (Set.Iic_disjoint_Ioc le_rfl)
    measurableSet_Ioc hf_int.integrableOn hf_int.integrableOn, Set.Iic_union_Ioc_eq_Iic ht.le]

private lemma integral_deriv_mul_Iic {ψ g : ℝ → ℝ}
    (hψ_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) ψ) (hψ_cs : HasCompactSupport ψ)
    (hg : Integrable g volume) :
    (∫ t : ℝ, deriv ψ t * ∫ s in Set.Iic t, g s) = -(∫ s : ℝ, ψ s * g s) := by
  have hdψ_cont : Continuous (deriv ψ) := hψ_cd.continuous_deriv (by simp)
  have hdψ_cs : HasCompactSupport (deriv ψ) := by
    refine HasCompactSupport.of_support_subset_isCompact hψ_cs.isCompact ?_
    intro t ht
    by_contra ht'
    have hz : ψ =ᶠ[nhds t] 0 := by
      filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds ht'] with s hs
      exact image_eq_zero_of_notMem_tsupport hs
    exact ht (by rw [hz.deriv_eq]; simp)
  have hdψ_int : Integrable (deriv ψ) volume := hdψ_cont.integrable_of_hasCompactSupport hdψ_cs
  let S : Set (ℝ × ℝ) := {p : ℝ × ℝ | p.2 ≤ p.1}
  have hS_meas : MeasurableSet S := measurableSet_le measurable_snd measurable_fst
  let K : ℝ × ℝ → ℝ := S.indicator (fun p => deriv ψ p.1 * g p.2)
  have hK_int : Integrable K (volume.prod volume) :=
    (hdψ_int.mul_prod hg).indicator hS_meas
  have hLHS : (∫ t : ℝ, deriv ψ t * ∫ s in Set.Iic t, g s) = ∫ p : ℝ × ℝ, K p ∂(volume.prod volume) := by
    rw [integral_prod K hK_int]
    refine integral_congr_ae (ae_of_all _ fun t => ?_)
    dsimp only
    rw [← integral_const_mul, ← integral_indicator measurableSet_Iic]
    refine integral_congr_ae (ae_of_all _ fun s => ?_)
    by_cases hs : s ≤ t
    · simp [K, S, Set.mem_Iic, hs]
    · simp [K, S, Set.mem_Iic, hs]
  rw [hLHS, integral_prod_symm K hK_int]
  rw [← integral_neg]
  refine integral_congr_ae (ae_of_all _ fun s => ?_)
  dsimp only
  have hinner : (∫ t : ℝ, K (t, s)) = (∫ t in Set.Ici s, deriv ψ t) * g s := by
    rw [← integral_mul_const, ← integral_indicator measurableSet_Ici]
    refine integral_congr_ae (ae_of_all _ fun t => ?_)
    by_cases ht : s ≤ t
    · simp [K, S, Set.mem_Ici, ht]
    · simp [K, S, Set.mem_Ici, ht]
  rw [hinner]
  -- Compute ∫_{Ici s} deriv ψ = - ψ s via FTC on [s, M]
  obtain ⟨R, hR⟩ := hψ_cs.isCompact.isBounded.subset_closedBall (0 : ℝ)
  set M : ℝ := max (max R 0) s + 1
  have hsM : s ≤ M := by linarith [le_max_right (max R 0) s]
  have hM_not : M ∉ tsupport ψ := by
    intro hmem
    have h1 := hR hmem
    simp only [Metric.mem_closedBall, dist_zero_right, Real.norm_eq_abs] at h1
    linarith [abs_le.mp h1, le_max_left R 0, le_max_left (max R 0) s]
  have hIci_eq : ∫ t in Set.Ici s, deriv ψ t = ∫ t in Set.Ioc s M, deriv ψ t := by
    have h1 : Set.Ici s = Set.Icc s M ∪ Set.Ioi M := (Set.Icc_union_Ioi_eq_Ici hsM).symm
    have hdisj : Disjoint (Set.Icc s M) (Set.Ioi M) :=
      Set.disjoint_left.mpr fun t ht1 ht2 => not_lt_of_ge ht1.2 ht2
    rw [h1, setIntegral_union hdisj measurableSet_Ioi
      hdψ_int.integrableOn hdψ_int.integrableOn, integral_Icc_eq_integral_Ioc]
    have hzero : ∫ t in Set.Ioi M, deriv ψ t = 0 := by
      refine setIntegral_eq_zero_of_forall_eq_zero fun t ht => ?_
      have ht_not : t ∉ tsupport ψ := by
        intro hmem
        have h1 := hR hmem
        simp only [Metric.mem_closedBall, dist_zero_right, Real.norm_eq_abs] at h1
        have : M < t := ht
        linarith [abs_le.mp h1, le_max_left R 0, le_max_left (max R 0) s]
      have hz : ψ =ᶠ[nhds t] 0 := by
        filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds ht_not] with r hr
        exact image_eq_zero_of_notMem_tsupport hr
      rw [hz.deriv_eq]; simp
    rw [hzero, add_zero]
  rw [hIci_eq, ← intervalIntegral.integral_of_le hsM,
    intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun x _ => (hψ_cd.differentiable (by simp) x).hasDerivAt)
      (hdψ_cont.intervalIntegrable s M),
    image_eq_zero_of_notMem_tsupport hM_not]
  ring

private lemma ae_eq_of_weak_deriv_eq_zero_real {f g : ℝ → ℝ}
    (hf : Integrable f volume) (hg_cont : Continuous g)
    (Cg : ℝ) (hg_bd : ∀ t, ‖g t‖ ≤ Cg) (hg_bot : Tendsto g atBot (nhds 0))
    (hweak : ∀ ψ : ℝ → ℝ, ContDiff ℝ (↑(⊤ : ℕ∞)) ψ → HasCompactSupport ψ →
      ∫ t : ℝ, deriv ψ t * (f t - g t) = 0) :
    f =ᵐ[volume] g := by
  let rn : ℕ → ℝ := fun n => 1 / ((n : ℝ) + 1)
  have hrn : ∀ n, 0 < rn n := fun n => by positivity
  have hloc : LocallyIntegrable (fun t => f t - g t) volume :=
    hf.locallyIntegrable.sub hg_cont.locallyIntegrable
  -- For every n, moll (rn n) (f - g) has derivative 0 everywhere, hence is constant, and → 0 at -∞, hence = 0!
  have hmoll_eq : ∀ n x, moll (rn n) (hrn n) f x = moll (rn n) (hrn n) g x := by
    intro n
    let hn : ℝ → ℝ := moll (rn n) (hrn n) (fun t => f t - g t)
    have hhn_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) hn := moll_contDiff (rn n) (hrn n) hloc
    have hderiv_zero : ∀ x : ℝ, deriv hn x = 0 := by
      intro x
      have hfd := moll_fderiv_apply (E := ℝ) (rn n) (hrn n) hloc x 1
      have h1 : deriv hn x = fderiv ℝ hn x 1 := rfl
      rw [h1, hfd]
      have hsub1 : (∫ y : ℝ, (fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) y 1) * (f (x - y) - g (x - y))) =
          ∫ z : ℝ, (fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) (x - z) 1) * (f z - g z) := by
        have hmp := Measure.measurePreserving_sub_left (volume : Measure ℝ) x
        have := hmp.integral_comp (MeasurableEquiv.subLeft x).measurableEmbedding
          (fun y => (fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) y 1) * (f (x - y) - g (x - y)))
        simpa [sub_sub_cancel] using this.symm
      rw [hsub1]
      let ψ : ℝ → ℝ := fun z => stdKernel (E := ℝ) (rn n) (hrn n) (x - z)
      have hψ_cd : ContDiff ℝ (↑(⊤ : ℕ∞)) ψ :=
        (stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).comp ((contDiff_const.sub contDiff_id).of_le le_top)
      have hψ_cs : HasCompactSupport ψ :=
        (stdKernel_hasCompactSupport (E := ℝ) (rn n) (hrn n)).comp_homeomorph (Homeomorph.subLeft x)
      have hψ_deriv : ∀ z, deriv ψ z = -(fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) (x - z) 1) := fun z => by
        have h2 : HasDerivAt (stdKernel (E := ℝ) (rn n) (hrn n))
            (fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) (x - z) 1) (x - z) :=
          ((stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).differentiable (by simp) (x - z)).hasDerivAt
        have h3 : HasDerivAt (fun w : ℝ => x - w) (-1) z := by
          simpa using (hasDerivAt_id' z).const_sub x
        have hcomp : HasDerivAt ψ ((fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) (x - z) 1) * (-1)) z :=
          h2.comp z h3
        rw [hcomp.deriv]; ring
      have h0 := hweak ψ hψ_cd hψ_cs
      have hrew : (∫ z : ℝ, deriv ψ z * (f z - g z)) =
          -(∫ z : ℝ, (fderiv ℝ (stdKernel (E := ℝ) (rn n) (hrn n)) (x - z) 1) * (f z - g z)) := by
        rw [← integral_neg]
        refine integral_congr_ae (ae_of_all _ fun z => ?_)
        dsimp only; rw [hψ_deriv z, neg_mul]
      rw [hrew] at h0
      linarith
    have hconst : ∀ x y : ℝ, hn x = hn y :=
      is_const_of_deriv_eq_zero (hhn_cd.differentiable (by simp)) hderiv_zero
    -- Split hn x = moll f x - moll g x
    obtain ⟨Cker, hCker⟩ := (stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).continuous.bounded_above_of_compact_support
      (stdKernel_hasCompactSupport (E := ℝ) (rn n) (hrn n))
    have hsplit_hn : ∀ x : ℝ, hn x = moll (rn n) (hrn n) f x - moll (rn n) (hrn n) g x := by
      intro x
      simp only [hn, moll_apply]
      have hf_shift : Integrable (fun y : ℝ => f (x - y)) volume :=
        ((Measure.measurePreserving_sub_left volume x).integrable_comp_emb
          (MeasurableEquiv.subLeft x).measurableEmbedding).mpr hf
      have hint_f : Integrable (fun y : ℝ => stdKernel (E := ℝ) (rn n) (hrn n) y * f (x - y)) volume := by
        refine (hf_shift.norm.const_mul (max Cker 0)).mono'
          ((stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).continuous.aestronglyMeasurable.mul
            hf_shift.aestronglyMeasurable) (ae_of_all _ fun y => ?_)
        rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
        exact mul_le_mul_of_nonneg_right ((le_abs_self _).trans ((hCker y).trans (le_max_left _ _))) (norm_nonneg _)
      have hint_g : Integrable (fun y : ℝ => stdKernel (E := ℝ) (rn n) (hrn n) y * g (x - y)) volume := by
        refine ((stdKernel_integrable (E := ℝ) (rn n) (hrn n)).const_mul (max Cg 0)).mono'
          ((stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).continuous.aestronglyMeasurable.mul
            (hg_cont.comp (continuous_const.sub continuous_id)).aestronglyMeasurable) (ae_of_all _ fun y => ?_)
        rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
        have h1 : ‖g (x - y)‖ ≤ max Cg 0 := (hg_bd (x - y)).trans (le_max_left _ _)
        have := mul_le_mul_of_nonneg_left h1 (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)
        linarith
      rw [← integral_sub hint_f hint_g]
      refine integral_congr_ae (ae_of_all _ fun y => ?_); dsimp only; ring
    -- Show moll f x → 0 and moll g x → 0 as x → -∞
    have hf_bot : Tendsto (fun x : ℝ => moll (rn n) (hrn n) f x) atBot (nhds 0) := by
      have hbd : ∀ x : ℝ, ‖moll (rn n) (hrn n) f x‖ ≤ max Cker 0 * ∫ z in Set.Iic (x + rn n), ‖f z‖ := by
        intro x
        rw [moll_apply]
        calc ‖∫ y : ℝ, stdKernel (E := ℝ) (rn n) (hrn n) y * f (x - y)‖
            ≤ ∫ y : ℝ, ‖stdKernel (E := ℝ) (rn n) (hrn n) y * f (x - y)‖ := norm_integral_le_integral_norm _
          _ ≤ ∫ y : ℝ, max Cker 0 * (Set.Iic (x + rn n)).indicator (fun z => ‖f z‖) (x - y) := by
              have hf_shift : Integrable (fun y : ℝ => f (x - y)) volume :=
                ((Measure.measurePreserving_sub_left volume x).integrable_comp_emb
                  (MeasurableEquiv.subLeft x).measurableEmbedding).mpr hf
              have hint_L : Integrable (fun y : ℝ => ‖stdKernel (E := ℝ) (rn n) (hrn n) y * f (x - y)‖) volume := by
                refine (hf_shift.norm.const_mul (max Cker 0)).mono'
                  (((stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).continuous.aestronglyMeasurable.mul
                    hf_shift.aestronglyMeasurable).norm) (ae_of_all _ fun y => ?_)
                rw [norm_norm, norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
                exact mul_le_mul_of_nonneg_right ((le_abs_self _).trans ((hCker y).trans (le_max_left _ _))) (norm_nonneg _)
              have hint_R : Integrable (fun y : ℝ => max Cker 0 * (Set.Iic (x + rn n)).indicator (fun z => ‖f z‖) (x - y)) volume := by
                have h1 : Integrable (fun z => (Set.Iic (x + rn n)).indicator (fun w => ‖f w‖) z) volume :=
                  hf.norm.indicator measurableSet_Iic
                exact (((Measure.measurePreserving_sub_left volume x).integrable_comp_emb
                  (MeasurableEquiv.subLeft x).measurableEmbedding).mpr h1).const_mul (max Cker 0)
              refine integral_mono hint_L hint_R fun y => ?_
              rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
              by_cases hy : ‖y‖ < rn n
              · have hxmy : x - y ∈ Set.Iic (x + rn n) := by
                  rw [Real.norm_eq_abs] at hy
                  simp only [Set.mem_Iic]
                  linarith [abs_lt.mp hy]
                rw [Set.indicator_of_mem hxmy]
                exact mul_le_mul_of_nonneg_right ((le_abs_self _).trans ((hCker y).trans (le_max_left _ _))) (norm_nonneg _)
              · rw [stdKernel_eq_zero_of_le_norm (E := ℝ) (rn n) (hrn n) (le_of_not_gt hy), zero_mul]
                exact mul_nonneg (le_max_right _ _) (Set.indicator_nonneg (fun _ _ => norm_nonneg _) _)
          _ = max Cker 0 * ∫ z in Set.Iic (x + rn n), ‖f z‖ := by
              rw [integral_const_mul, ← integral_indicator measurableSet_Iic]
              congr 1
              have hmp := Measure.measurePreserving_sub_left (volume : Measure ℝ) x
              exact hmp.integral_comp (MeasurableEquiv.subLeft x).measurableEmbedding
                (fun z => (Set.Iic (x + rn n)).indicator (fun w => ‖f w‖) z)
      have h0 : Tendsto (fun x : ℝ => max Cker 0 * ∫ z in Set.Iic (x + rn n), ‖f z‖) atBot (nhds 0) := by
        have ht1 : Tendsto (fun x : ℝ => x + rn n) atBot atBot :=
          tendsto_atBot_add_const_right atBot (rn n) tendsto_id
        have ht2 := (tendsto_integral_Iic_atBot hf.norm).comp ht1
        simpa using ht2.const_mul (max Cker 0)
      exact squeeze_zero_norm hbd h0
    have hg_moll_bot : Tendsto (fun x : ℝ => moll (rn n) (hrn n) g x) atBot (nhds 0) := by
      rw [Metric.tendsto_nhds]
      intro ε hε
      rw [Metric.tendsto_nhds] at hg_bot
      have hgb := hg_bot (ε / 2) (by linarith)
      rw [eventually_atBot] at hgb ⊢
      obtain ⟨M, hM⟩ := hgb
      refine ⟨M - rn n, fun x hx => ?_⟩
      rw [dist_zero_right, moll_apply]
      have hint_g : Integrable (fun y : ℝ => stdKernel (E := ℝ) (rn n) (hrn n) y * g (x - y)) volume := by
        refine ((stdKernel_integrable (E := ℝ) (rn n) (hrn n)).const_mul (max Cg 0)).mono'
          ((stdKernel_contDiff (E := ℝ) (rn n) (hrn n)).continuous.aestronglyMeasurable.mul
            (hg_cont.comp (continuous_const.sub continuous_id)).aestronglyMeasurable) (ae_of_all _ fun y => ?_)
        rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
        have h1 : ‖g (x - y)‖ ≤ max Cg 0 := (hg_bd (x - y)).trans (le_max_left _ _)
        have := mul_le_mul_of_nonneg_left h1 (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)
        linarith
      have hle : ‖∫ y : ℝ, stdKernel (E := ℝ) (rn n) (hrn n) y * g (x - y)‖ ≤ ε / 2 := by
        calc ‖∫ y : ℝ, stdKernel (E := ℝ) (rn n) (hrn n) y * g (x - y)‖
            ≤ ∫ y : ℝ, ‖stdKernel (E := ℝ) (rn n) (hrn n) y * g (x - y)‖ := norm_integral_le_integral_norm _
          _ ≤ ∫ y : ℝ, (ε / 2) * stdKernel (E := ℝ) (rn n) (hrn n) y := by
              refine integral_mono hint_g.norm ((stdKernel_integrable (E := ℝ) (rn n) (hrn n)).const_mul (ε / 2)) fun y => ?_
              rw [norm_mul, Real.norm_of_nonneg (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)]
              by_cases hy : ‖y‖ < rn n
              · have hxmy : x - y ≤ M := by
                  rw [Real.norm_eq_abs] at hy
                  linarith [abs_lt.mp hy]
                have hgx := hM (x - y) hxmy
                rw [dist_zero_right] at hgx
                have := mul_le_mul_of_nonneg_left hgx.le (stdKernel_nonneg (E := ℝ) (rn n) (hrn n) y)
                linarith
              · rw [stdKernel_eq_zero_of_le_norm (E := ℝ) (rn n) (hrn n) (le_of_not_gt hy), zero_mul, mul_zero]
          _ = ε / 2 := by rw [integral_const_mul, stdKernel_integral (E := ℝ) (rn n) (hrn n), mul_one]
      linarith
    have hhn_bot : Tendsto hn atBot (nhds 0) := by
      have heq : hn = fun x => moll (rn n) (hrn n) f x - moll (rn n) (hrn n) g x := funext hsplit_hn
      rw [heq]; simpa using hf_bot.sub hg_moll_bot
    intro x
    have hconst_tend : Tendsto (fun _ : ℝ => hn x) atBot (nhds 0) :=
      hhn_bot.congr fun y => hconst y x
    have hzero : hn x = 0 := tendsto_nhds_unique tendsto_const_nhds hconst_tend
    rw [hsplit_hn x] at hzero
    linarith
  -- Pass to a.e. limit as n → ∞
  have hg_pt : ∀ x : ℝ, Tendsto (fun n : ℕ => moll (rn n) (hrn n) g x) atTop (nhds (g x)) := by
    intro x
    have hr_tend : Tendsto (fun n : ℕ => (stdBump (E := ℝ) (rn n) (hrn n)).rOut) atTop (nhds 0) := by
      simp only [stdBump, rn]
      exact tendsto_one_div_add_atTop_nhds_zero_nat
    exact ContDiffBump.convolution_tendsto_right hr_tend
      (Eventually.of_forall fun _ => hg_cont.aestronglyMeasurable)
      (hg_cont.continuousAt.tendsto.comp tendsto_snd) tendsto_const_nhds
  have hf_tim : TendstoInMeasure volume (fun n => moll (rn n) (hrn n) f) atTop f :=
    tendstoInMeasure_of_tendsto_eLpNorm one_ne_zero (moll_tendsto_L1 hf)
  obtain ⟨ns, hns_mono, hns_ae⟩ := hf_tim.exists_seq_tendsto_ae
  filter_upwards [hns_ae] with x hx
  have hg_sub : Tendsto (fun i => moll (rn (ns i)) (hrn (ns i)) g x) atTop (nhds (g x)) :=
    (hg_pt x).comp hns_mono.tendsto_atTop
  have hEq : (fun i => moll (rn (ns i)) (hrn (ns i)) f x) =
      fun i => moll (rn (ns i)) (hrn (ns i)) g x := funext fun i => hmoll_eq (ns i) x
  rw [hEq] at hx
  exact tendsto_nhds_unique hx hg_sub

private lemma cauchy_schwarz_sq {d : ℕ} {a b : Space (Fin d) → ℝ}
    (ha : MemLp a 2 volume) (hb : MemLp b 2 volume) :
    (∫ x, ‖a x‖ * ‖b x‖) ^ 2 ≤ (∫ x, a x ^ 2) * (∫ x, b x ^ 2) := by
  set A : ℝ := ∫ x, a x ^ 2
  set B : ℝ := ∫ x, ‖a x‖ * ‖b x‖
  set C : ℝ := ∫ x, b x ^ 2
  have hA_nn : 0 ≤ A := integral_nonneg fun x => sq_nonneg _
  have hC_nn : 0 ≤ C := integral_nonneg fun x => sq_nonneg _
  have hquad : ∀ t : ℝ, 0 ≤ t ^ 2 * A - 2 * t * B + C := by
    intro t
    have hnn : 0 ≤ ∫ x, (t * ‖a x‖ - ‖b x‖) ^ 2 := integral_nonneg fun x => sq_nonneg _
    have h1 : (fun x => (t * ‖a x‖ - ‖b x‖) ^ 2) =
        fun x => (t ^ 2 * (a x ^ 2) - (2 * t) * (‖a x‖ * ‖b x‖)) + b x ^ 2 := by
      ext x; rw [Real.norm_eq_abs, Real.norm_eq_abs]; ring_nf; simp [sq_abs]
    have hint_a2 : Integrable (fun x => a x ^ 2) volume := ha.integrable_sq
    have hint_b2 : Integrable (fun x => b x ^ 2) volume := hb.integrable_sq
    have hint_ab : Integrable (fun x => ‖a x‖ * ‖b x‖) volume := ha.norm.integrable_mul hb.norm
    have hsub : Integrable (fun x => t ^ 2 * a x ^ 2 - (2 * t) * (‖a x‖ * ‖b x‖)) volume :=
      (hint_a2.const_mul (t ^ 2)).sub (hint_ab.const_mul (2 * t))
    rw [h1, integral_add hsub hint_b2, integral_sub (hint_a2.const_mul (t ^ 2)) (hint_ab.const_mul (2 * t)),
      integral_const_mul, integral_const_mul] at hnn
    exact hnn
  by_cases hA0 : A = 0
  · have h := hquad (-B)
    rw [hA0] at h
    have h2 : ∀ t : ℝ, 0 ≤ -2 * t * B + C := fun t => by have := hquad t; rw [hA0] at this; linarith
    by_contra hlt
    push_neg at hlt
    rw [hA0, zero_mul] at hlt
    have hBne : B ≠ 0 := fun hB0 => by rw [hB0] at hlt; linarith
    have hcontra := h2 ((C + 1) / (2 * B))
    have hmul : -2 * ((C + 1) / (2 * B)) * B = -(C + 1) := by field_simp [hBne]
    linarith
  · have hA_pos : 0 < A := lt_of_le_of_ne hA_nn (Ne.symm hA0)
    have h := hquad (B / A)
    have hsimp : (B / A) ^ 2 * A - 2 * (B / A) * B + C = (A * C - B ^ 2) / A := by
      field_simp [hA_pos.ne']; ring
    rw [hsimp, div_nonneg_iff] at h
    rcases h with ⟨h1, _⟩ | ⟨_, h2⟩
    · linarith
    · linarith

private lemma integral_exp_mul_deriv_eq_zero {ρ : ℝ → ℝ}
    (hρ_cont : Continuous ρ) (hρ_nn : ∀ t, 0 ≤ ρ t) (hρ_int : Integrable ρ volume)
    {N : ℕ} (hN : 1 ≤ N) (hρ_mass : ∫ t : ℝ, ρ t = (N : ℝ))
    {m : ℤ} (hm : m ≠ 0) :
    ∫ t : ℝ, (ρ t : ℂ) * Complex.exp (Complex.I * (((2 * Real.pi * (m : ℝ) / (N : ℝ)) * ∫ s in Set.Iic t, ρ s : ℝ) : ℂ)) = 0 := by
  let F : ℝ → ℝ := fun t => ∫ s in Set.Iic t, ρ s
  let c : ℝ := 2 * Real.pi * (m : ℝ) / (N : ℝ)
  have hN_pos : (0 : ℝ) < (N : ℝ) := by positivity
  have hc_ne : c ≠ 0 := by
    simp only [c]
    exact div_ne_zero (mul_ne_zero (mul_ne_zero two_ne_zero Real.pi_pos.ne') (Int.cast_ne_zero.mpr hm)) hN_pos.ne'
  have hIc_ne : Complex.I * (c : ℂ) ≠ 0 :=
    mul_ne_zero Complex.I_ne_zero (Complex.ofReal_ne_zero.mpr hc_ne)
  let f : ℝ → ℂ := fun t => (ρ t : ℂ) * Complex.exp (Complex.I * ((c * F t : ℝ) : ℂ))
  have hf_cont : Continuous f := by
    have hF_cont : Continuous F := continuous_integral_Iic hρ_int
    exact (Complex.continuous_ofReal.comp hρ_cont).mul
      (Complex.continuous_exp.comp (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.mul hF_cont))))
  have hf_norm : ∀ t, ‖f t‖ = ρ t := fun t => by
    simp only [f, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hρ_nn t)]
    have h1 : ‖Complex.exp (Complex.I * ((c * F t : ℝ) : ℂ))‖ = 1 := by
      rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I (c * F t)
    rw [h1, mul_one]
  -- ∫_{-R}^R f = (I*c)⁻¹ * (exp(I*c*F(R)) - exp(I*c*F(-R)))
  have hR_int : ∀ R : ℝ, 0 ≤ R →
      (∫ t in Set.Ioc (-R) R, f t) =
        (Complex.I * (c : ℂ))⁻¹ *
          (Complex.exp (Complex.I * ((c * F R : ℝ) : ℂ)) -
            Complex.exp (Complex.I * ((c * F (-R) : ℝ) : ℂ))) := by
    intro R hR
    rw [← intervalIntegral.integral_of_le (by linarith : -R ≤ R)]
    let G : ℝ → ℂ := fun t => (Complex.I * (c : ℂ))⁻¹ * Complex.exp (Complex.I * ((c * F t : ℝ) : ℂ))
    have hG_deriv : ∀ t, HasDerivAt G (f t) t := fun t => by
      have hF' : HasDerivAt F (ρ t) t := hasDerivAt_integral_Iic hρ_int hρ_cont t
      have harg : HasDerivAt (fun s : ℝ => Complex.I * ((c * F s : ℝ) : ℂ))
          (Complex.I * ((c * ρ t : ℝ) : ℂ)) t := by
        have h1 : HasDerivAt (fun s : ℝ => c * F s) (c * ρ t) t := hF'.const_mul c
        have h2 : HasDerivAt (fun s : ℝ => ((c * F s : ℝ) : ℂ)) ((c * ρ t : ℝ) : ℂ) t :=
          Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h1
        exact h2.const_mul Complex.I
      have hexp : HasDerivAt (fun s => Complex.exp (Complex.I * ((c * F s : ℝ) : ℂ)))
          (Complex.exp (Complex.I * ((c * F t : ℝ) : ℂ)) * (Complex.I * ((c * ρ t : ℝ) : ℂ))) t :=
        (Complex.hasDerivAt_exp _).comp t harg
      have hG' := hexp.const_mul (Complex.I * (c : ℂ))⁻¹
      convert hG' using 1
      simp only [f, Complex.ofReal_mul]
      field_simp [hIc_ne, Complex.ofReal_ne_zero.mpr hc_ne]
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun t _ => hG_deriv t) (hf_cont.intervalIntegrable (-R) R)
    rw [hftc]; simp only [G]; ring
  -- Take R → ∞ via DCT on (Set.Ioc (-R) R).indicator f
  have hLHS_tend : Tendsto (fun R : ℝ => ∫ t in Set.Ioc (-R) R, f t) atTop (nhds (∫ t : ℝ, f t)) := by
    have hrew : (fun R : ℝ => ∫ t in Set.Ioc (-R) R, f t) =
        fun R => ∫ t : ℝ, (Set.Ioc (-R) R).indicator f t :=
      funext fun R => (integral_indicator measurableSet_Ioc).symm
    rw [hrew]
    refine tendsto_integral_filter_of_dominated_convergence ρ
      (Eventually.of_forall fun R => hf_cont.aestronglyMeasurable.indicator measurableSet_Ioc)
      (Eventually.of_forall fun R => ae_of_all _ fun t =>
        (norm_indicator_le_norm_self f t).trans_eq (hf_norm t))
      hρ_int (ae_of_all _ fun t => ?_)
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_atTop |t|] with R hR
    have hmem : t ∈ Set.Ioc (-R) R := ⟨by linarith [(abs_lt.mp hR).1], by linarith [(abs_lt.mp hR).2]⟩
    exact (Set.indicator_of_mem hmem f).symm
  have hF_top : Tendsto F atTop (nhds (N : ℝ)) := by
    simpa [F, hρ_mass] using tendsto_integral_Iic_atTop hρ_int
  have hF_bot : Tendsto (fun R : ℝ => F (-R)) atTop (nhds 0) :=
    (tendsto_integral_Iic_atBot hρ_int).comp tendsto_neg_atTop_atBot
  have hexp_top : Tendsto (fun R : ℝ => Complex.exp (Complex.I * ((c * F R : ℝ) : ℂ))) atTop (nhds 1) := by
    have h1 : Tendsto (fun R : ℝ => Complex.I * ((c * F R : ℝ) : ℂ)) atTop
        (nhds (Complex.I * ((c * (N : ℝ) : ℝ) : ℂ))) :=
      tendsto_const_nhds.mul (Complex.continuous_ofReal.continuousAt.tendsto.comp (hF_top.const_mul c))
    have h2 : Complex.exp (Complex.I * ((c * (N : ℝ) : ℝ) : ℂ)) = 1 := by
      have harg : Complex.I * ((c * (N : ℝ) : ℝ) : ℂ) = (m : ℂ) * (2 * Real.pi * Complex.I) := by
        simp only [c]
        rw [div_mul_cancel₀ _ hN_pos.ne']
        push_cast; ring
      rw [harg]
      exact Complex.exp_int_mul_two_pi_mul_I m
    rw [← h2]
    exact Complex.continuous_exp.continuousAt.tendsto.comp h1
  have hexp_bot : Tendsto (fun R : ℝ => Complex.exp (Complex.I * ((c * F (-R) : ℝ) : ℂ))) atTop (nhds 1) := by
    have h1 : Tendsto (fun R : ℝ => Complex.I * ((c * F (-R) : ℝ) : ℂ)) atTop (nhds 0) := by
      simpa using tendsto_const_nhds.mul
        (Complex.continuous_ofReal.continuousAt.tendsto.comp (hF_bot.const_mul c))
    have h2 := Complex.continuous_exp.continuousAt.tendsto.comp h1
    simpa [Function.comp_def] using h2
  have hRHS_tend : Tendsto (fun R : ℝ => ∫ t in Set.Ioc (-R) R, f t) atTop (nhds 0) := by
    have h0 : Tendsto (fun R : ℝ => (Complex.I * (c : ℂ))⁻¹ *
        (Complex.exp (Complex.I * ((c * F R : ℝ) : ℂ)) -
          Complex.exp (Complex.I * ((c * F (-R) : ℝ) : ℂ)))) atTop (nhds 0) := by
      simpa using (hexp_top.sub hexp_bot).const_mul (Complex.I * (c : ℂ))⁻¹
    refine h0.congr' ?_
    filter_upwards [eventually_ge_atTop (0 : ℝ)] with R hR
    exact (hR_int R hR).symm
  exact tendsto_nhds_unique hLHS_tend hRHS_tend

set_option maxHeartbeats 800000 in
/-- 1D Harriman Slater determinant for any genuine `u ∈ H¹(ℝ^d; ℝ)` with `∫ u² = N` (`d ≥ 1`, `q ≥ 1`, `N ≥ 1`),
yielding orthonormal genuine `H¹` orbitals with exact spatial density `u²` and kinetic energy
`≤ (1/2 + 8 π² N²) * gradientEnergy u`. -/
theorem harriman_bounded_N {d q N : ℕ} (hd : 1 ≤ d) (hq : 1 ≤ q) (hN : 1 ≤ N)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (hu_mass : (∫ x, u.value x ^ 2) = (N : ℝ)) :
    ∃ φ : Fin N → Fin q → H1 (Fin d) ℂ,
      (∀ j s, IsTrueH1 (φ j s)) ∧
      (∀ i j, orbitalInner (φ i) (φ j) = if i = j then 1 else 0) ∧
      (∀ᵐ x ∂volume, slaterDensity φ x = u.value x ^ 2) ∧
      slaterEnergy φ ≤ (1 / 2 + 8 * Real.pi ^ 2 * (N : ℝ) ^ 2) * gradientEnergy u := by
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hd
  let e := splitCoord0Equiv m
  have he_mp : MeasurePreserving e volume (volume.prod volume) := volume_preserving_splitCoord0Equiv m
  have hu2_int : Integrable (fun x => u.value x ^ 2) volume := u.value_memLp.integrable_sq
  have h2ug_int : Integrable (fun x => 2 * u.value x * u.gradient 0 x) volume := by
    have h1 := (u.value_memLp.integrable_mul (u.gradient_memLp 0)).const_mul 2
    exact h1.congr (ae_of_all _ fun x => by dsimp only [Pi.mul_apply]; ring)
  have hu2_prod : Integrable (fun p : ℝ × Space (Fin m) => u.value (e.symm p) ^ 2) (volume.prod volume) :=
    (he_mp.symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hu2_int
  have h2ug_prod : Integrable (fun p : ℝ × Space (Fin m) => 2 * u.value (e.symm p) * u.gradient 0 (e.symm p))
      (volume.prod volume) :=
    (he_mp.symm.integrable_comp_emb e.symm.measurableEmbedding).mpr h2ug_int
  let ρ₁ : ℝ → ℝ := fun t => ∫ y : Space (Fin m), u.value (e.symm (t, y)) ^ 2
  let g₁ : ℝ → ℝ := fun t => ∫ y : Space (Fin m), 2 * u.value (e.symm (t, y)) * u.gradient 0 (e.symm (t, y))
  have hρ₁_int : Integrable ρ₁ volume := hu2_prod.integral_prod_left
  have hg₁_int : Integrable g₁ volume := h2ug_prod.integral_prod_left
  have hρ₁_nn : ∀ t, 0 ≤ ρ₁ t := fun t => integral_nonneg fun y => sq_nonneg _
  have hρ₁_mass : ∫ t : ℝ, ρ₁ t = (N : ℝ) := by
    rw [← hu_mass, ← integral_prod _ hu2_prod]
    exact he_mp.symm.integral_comp e.symm.measurableEmbedding (fun x => u.value x ^ 2)
  let rho1Tilde : ℝ → ℝ := fun t => ∫ s in Set.Iic t, g₁ s
  have hrho1Tilde_cont : Continuous rho1Tilde := continuous_integral_Iic hg₁_int
  have hrho1Tilde_bot : Tendsto rho1Tilde atBot (nhds 0) := tendsto_integral_Iic_atBot hg₁_int
  have hrho1Tilde_bd : ∀ t : ℝ, ‖rho1Tilde t‖ ≤ ∫ s : ℝ, ‖g₁ s‖ := fun t => by
    calc ‖∫ s in Set.Iic t, g₁ s‖
        ≤ ∫ s in Set.Iic t, ‖g₁ s‖ := norm_integral_le_integral_norm _
      _ ≤ ∫ s : ℝ, ‖g₁ s‖ := setIntegral_le_integral hg₁_int.norm (ae_of_all _ fun _ => norm_nonneg _)
  -- Prove ρ₁ =ᵐ[volume] rho1Tilde via weak derivative identity
  have hρ₁_eq_ae : ρ₁ =ᵐ[volume] rho1Tilde := by
    refine ae_eq_of_weak_deriv_eq_zero_real hρ₁_int hrho1Tilde_cont (∫ s, ‖g₁ s‖) hrho1Tilde_bd hrho1Tilde_bot ?_
    intro ψ hψ_cd hψ_cs
    have hdψ_cont : Continuous (deriv ψ) := hψ_cd.continuous_deriv (by simp)
    have hdψ_cs : HasCompactSupport (deriv ψ) := by
      refine HasCompactSupport.of_support_subset_isCompact hψ_cs.isCompact ?_
      intro t ht; by_contra ht'
      have hz : ψ =ᶠ[nhds t] 0 := by
        filter_upwards [(isClosed_tsupport ψ).isOpen_compl.mem_nhds ht'] with s hs
        exact image_eq_zero_of_notMem_tsupport hs
      exact ht (by rw [hz.deriv_eq]; simp)
    obtain ⟨Cψ, hCψ⟩ := hψ_cd.continuous.bounded_above_of_compact_support hψ_cs
    obtain ⟨Cdψ, hCdψ⟩ := hdψ_cont.bounded_above_of_compact_support hdψ_cs
    -- First show ∫ deriv ψ * ρ₁ = - ∫ ψ * g₁ by testing h1SqWeakDeriv with ψ(x₀) * χ_R(x')
    have hweak_ρ₁ : (∫ t : ℝ, deriv ψ t * ρ₁ t) = -(∫ t : ℝ, ψ t * g₁ t) := by
      let bR : ℕ → ContDiffBump (0 : Space (Fin m)) := fun R =>
        { rIn := (R : ℝ) + 1, rOut := (R : ℝ) + 2, rIn_pos := by positivity, rIn_lt_rOut := by linarith }
      let φR : ℕ → Space (Fin (m + 1)) → ℝ := fun R x => ψ (e x).1 * (bR R) (e x).2
      have hcoord0_cont : Continuous (fun x : Space (Fin (m + 1)) => (e x).1) :=
        PiLp.continuous_apply 2 (fun _ => ℝ) 0
      let hprojRest_clm : Space (Fin (m + 1)) →L[ℝ] Space (Fin m) :=
        LinearMap.toContinuousLinearMap
          { toFun := fun x => WithLp.toLp 2 (fun j : Fin m => x j.succ)
            map_add' := fun x y => by ext j; simp
            map_smul' := fun c x => by ext j; simp }
      have he_snd : ∀ x : Space (Fin (m + 1)), (e x).2 = hprojRest_clm x := fun _ => rfl
      have he_fst : ∀ x : Space (Fin (m + 1)), (e x).1 = EuclideanSpace.proj (0 : Fin (m + 1)) x := fun _ => rfl
      have hφR_cd : ∀ R, ContDiff ℝ (↑(⊤ : ℕ∞)) (φR R) := fun R => by
        have h1 : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin (m + 1)) => ψ (e x).1) := by
          simp_rw [he_fst]
          exact hψ_cd.comp ((EuclideanSpace.proj (0 : Fin (m + 1)) : Space (Fin (m + 1)) →L[ℝ] ℝ).contDiff.of_le le_top)
        have h2 : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin (m + 1)) => (bR R : Space (Fin m) → ℝ) (e x).2) := by
          simp_rw [he_snd]; exact (bR R).contDiff.comp (hprojRest_clm.contDiff.of_le le_top)
        exact h1.mul h2
      have hφR_cs : ∀ R, HasCompactSupport (φR R) := fun R => by
        obtain ⟨R1, hR1⟩ := hψ_cs.isCompact.isBounded.subset_closedBall (0 : ℝ)
        set B := max R1 0 + ((R : ℝ) + 2) + 1
        refine HasCompactSupport.of_support_subset_isCompact (isCompact_closedBall (0 : Space (Fin (m + 1))) B) ?_
        intro x hx
        simp only [Function.mem_support, φR, mul_ne_zero_iff] at hx
        have h1 : ‖(e x).1‖ ≤ max R1 0 := by
          have hm := hR1 (subset_tsupport ψ hx.1)
          simp only [Metric.mem_closedBall, dist_zero_right] at hm
          exact hm.trans (le_max_left _ _)
        have h2 : ‖(e x).2‖ ≤ (R : ℝ) + 2 := by
          have hm : (e x).2 ∈ Function.support (bR R) := hx.2
          rw [(bR R).support_eq] at hm
          simp only [Metric.mem_ball, dist_zero_right, bR] at hm
          exact hm.le
        simp only [Metric.mem_closedBall, dist_zero_right]
        have hnorm_sq : ‖x‖ ^ 2 = ‖(e x).1‖ ^ 2 + ‖(e x).2‖ ^ 2 := by
          rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq, Fin.sum_univ_succ]
          simp only [Real.norm_eq_abs, sq_abs]
          rfl
        have hsq : ‖x‖ ^ 2 ≤ B ^ 2 := by
          rw [hnorm_sq]
          have h1' : 0 ≤ max R1 0 := le_max_right _ _
          nlinarith [sq_nonneg ‖(e x).1‖, sq_nonneg ‖(e x).2‖, norm_nonneg (e x).1, norm_nonneg (e x).2]
        nlinarith [norm_nonneg x, (by positivity : (0 : ℝ) ≤ B)]
      have hφR_deriv : ∀ R x, fderiv ℝ (φR R) x (EuclideanSpace.basisFun (Fin (m + 1)) ℝ 0) =
          deriv ψ (e x).1 * (bR R) (e x).2 := fun R x => by
        let e0 := EuclideanSpace.basisFun (Fin (m + 1)) ℝ 0
        let p0 : Space (Fin (m + 1)) →L[ℝ] ℝ := EuclideanSpace.proj (0 : Fin (m + 1))
        have h1 : HasFDerivAt (fun y : Space (Fin (m + 1)) => ψ (e y).1)
            (deriv ψ (e x).1 • p0) x := by
          change HasFDerivAt (ψ ∘ p0) (deriv ψ (p0 x) • p0) x
          exact ((hψ_cd.differentiable (by simp) (p0 x)).hasDerivAt).comp_hasFDerivAt x p0.hasFDerivAt
        have h2 : HasFDerivAt (fun y : Space (Fin (m + 1)) => (bR R : Space (Fin m) → ℝ) (e y).2)
            ((fderiv ℝ (bR R) (e x).2).comp hprojRest_clm) x := by
          have hcomp : (fun y : Space (Fin (m + 1)) => (bR R : Space (Fin m) → ℝ) (e y).2) =
              (bR R) ∘ hprojRest_clm := rfl
          rw [hcomp]
          exact (((bR R).contDiff (n := ⊤)).differentiable (by simp) (hprojRest_clm x)).hasFDerivAt.comp x
            hprojRest_clm.hasFDerivAt
        have hmul : HasFDerivAt (φR R)
            (ψ (e x).1 • ((fderiv ℝ (bR R) (e x).2).comp hprojRest_clm) +
              (bR R) (e x).2 • (deriv ψ (e x).1 • p0)) x :=
          h1.mul h2
        change fderiv ℝ (φR R) x e0 = _
        rw [hmul.fderiv]
        have hp0 : p0 e0 = 1 := by
          change (EuclideanSpace.basisFun (Fin (m + 1)) ℝ 0) 0 = 1
          simp [EuclideanSpace.basisFun_apply]
        have hpr0 : hprojRest_clm e0 = 0 := by
          ext j; simp [hprojRest_clm, e0, EuclideanSpace.basisFun_apply]
        simp [hp0, hpr0, mul_comm]
      have hibpR : ∀ R : ℕ,
          (∫ x : Space (Fin (m + 1)), deriv ψ (e x).1 * (bR R) (e x).2 * u.value x ^ 2) =
            -(∫ x : Space (Fin (m + 1)), ψ (e x).1 * (bR R) (e x).2 * (2 * u.value x * u.gradient 0 x)) := by
        intro R
        have h := h1SqWeakDeriv u hu 0 (φR R) (hφR_cd R) (hφR_cs R)
        simp_rw [hφR_deriv R] at h
        exact h
      have hbR_tend : ∀ y : Space (Fin m), Tendsto (fun R : ℕ => (bR R : Space (Fin m) → ℝ) y) atTop (nhds 1) := by
        intro y
        refine tendsto_const_nhds.congr' ?_
        obtain ⟨N₀, hN₀⟩ := exists_nat_gt ‖y‖
        filter_upwards [eventually_ge_atTop N₀] with R hR
        symm
        apply (bR R).one_of_mem_closedBall
        simp only [Metric.mem_closedBall, dist_zero_right, bR]
        have : (N₀ : ℝ) ≤ (R : ℝ) := by exact_mod_cast hR
        linarith
      have hLHS_tend : Tendsto (fun R : ℕ => ∫ x : Space (Fin (m + 1)), deriv ψ (e x).1 * (bR R) (e x).2 * u.value x ^ 2)
          atTop (nhds (∫ x : Space (Fin (m + 1)), deriv ψ (e x).1 * u.value x ^ 2)) := by
        refine tendsto_integral_of_dominated_convergence (fun x => max Cdψ 0 * u.value x ^ 2)
          (fun R => ((hdψ_cont.comp hcoord0_cont).aestronglyMeasurable.mul
            ((bR R).continuous.comp hprojRest_clm.continuous).aestronglyMeasurable).mul
            hu2_int.aestronglyMeasurable)
          (hu2_int.const_mul (max Cdψ 0))
          (fun R => ae_of_all _ fun x => by
            rw [norm_mul, norm_mul, Real.norm_of_nonneg (sq_nonneg _), Real.norm_of_nonneg (bR R).nonneg]
            have h1 : ‖deriv ψ (e x).1‖ ≤ max Cdψ 0 := (hCdψ (e x).1).trans (le_max_left _ _)
            have h2 : (bR R : Space (Fin m) → ℝ) (e x).2 ≤ 1 := (bR R).le_one
            have h12 : ‖deriv ψ (e x).1‖ * (bR R : Space (Fin m) → ℝ) (e x).2 ≤ max Cdψ 0 * 1 :=
              mul_le_mul h1 h2 (bR R).nonneg (le_max_right _ _)
            rw [mul_one] at h12
            exact mul_le_mul_of_nonneg_right h12 (sq_nonneg _))
          (ae_of_all _ fun x => by
            have := ((hbR_tend (e x).2).const_mul (deriv ψ (e x).1)).mul_const (u.value x ^ 2)
            simpa using this)
      have hRHS_tend : Tendsto (fun R : ℕ => -(∫ x : Space (Fin (m + 1)), ψ (e x).1 * (bR R) (e x).2 * (2 * u.value x * u.gradient 0 x)))
          atTop (nhds (-(∫ x : Space (Fin (m + 1)), ψ (e x).1 * (2 * u.value x * u.gradient 0 x)))) := by
        refine (tendsto_integral_of_dominated_convergence (fun x => max Cψ 0 * ‖2 * u.value x * u.gradient 0 x‖)
          (fun R => ((hψ_cd.continuous.comp hcoord0_cont).aestronglyMeasurable.mul
            ((bR R).continuous.comp hprojRest_clm.continuous).aestronglyMeasurable).mul
            h2ug_int.aestronglyMeasurable)
          (h2ug_int.norm.const_mul (max Cψ 0))
          (fun R => ae_of_all _ fun x => by
            change ‖ψ (e x).1 * (bR R) (e x).2 * (2 * u.value x * u.gradient 0 x)‖ ≤ _
            rw [norm_mul, norm_mul, Real.norm_of_nonneg (bR R).nonneg]
            have h1 : ‖ψ (e x).1‖ ≤ max Cψ 0 := (hCψ (e x).1).trans (le_max_left _ _)
            have h2 : (bR R : Space (Fin m) → ℝ) (e x).2 ≤ 1 := (bR R).le_one
            have h12 : ‖ψ (e x).1‖ * (bR R : Space (Fin m) → ℝ) (e x).2 ≤ max Cψ 0 * 1 :=
              mul_le_mul h1 h2 (bR R).nonneg (le_max_right _ _)
            rw [mul_one] at h12
            exact mul_le_mul_of_nonneg_right h12 (norm_nonneg _))
          (ae_of_all _ fun x => by
            have := ((hbR_tend (e x).2).const_mul (ψ (e x).1)).mul_const (2 * u.value x * u.gradient 0 x)
            change Tendsto (fun n => ψ (e x).1 * (bR n) (e x).2 * (2 * u.value x * u.gradient 0 x)) atTop _
            simpa using this)).neg
      rw [show (fun R : ℕ => ∫ x : Space (Fin (m + 1)), deriv ψ (e x).1 * (bR R) (e x).2 * u.value x ^ 2) =
          fun R => -(∫ x : Space (Fin (m + 1)), ψ (e x).1 * (bR R) (e x).2 * (2 * u.value x * u.gradient 0 x))
          from funext hibpR] at hLHS_tend
      have heq_int := tendsto_nhds_unique hLHS_tend hRHS_tend
      -- Rewrite both sides via Fubini on e
      have hLHS_fub : (∫ x : Space (Fin (m + 1)), deriv ψ (e x).1 * u.value x ^ 2) =
          ∫ t : ℝ, deriv ψ t * ρ₁ t := by
        have hint : Integrable (fun p : ℝ × Space (Fin m) => deriv ψ p.1 * u.value (e.symm p) ^ 2) (volume.prod volume) := by
          refine (hu2_prod.const_mul (max Cdψ 0)).mono'
            ((hdψ_cont.comp continuous_fst).aestronglyMeasurable.mul hu2_prod.aestronglyMeasurable)
            (ae_of_all _ fun p => ?_)
          rw [norm_mul, Real.norm_of_nonneg (sq_nonneg _)]
          exact mul_le_mul_of_nonneg_right ((hCdψ p.1).trans (le_max_left _ _)) (sq_nonneg _)
        have hcomp := he_mp.symm.integral_comp e.symm.measurableEmbedding
          (fun x : Space (Fin (m + 1)) => deriv ψ (e x).1 * u.value x ^ 2)
        simp only [MeasurableEquiv.apply_symm_apply] at hcomp
        rw [← hcomp, integral_prod _ hint]
        refine integral_congr_ae (ae_of_all _ fun t => by dsimp only; exact integral_const_mul _ _)
      have hRHS_fub : (∫ x : Space (Fin (m + 1)), ψ (e x).1 * (2 * u.value x * u.gradient 0 x)) =
          ∫ t : ℝ, ψ t * g₁ t := by
        have hint : Integrable (fun p : ℝ × Space (Fin m) => ψ p.1 * (2 * u.value (e.symm p) * u.gradient 0 (e.symm p)))
            (volume.prod volume) := by
          refine (h2ug_prod.norm.const_mul (max Cψ 0)).mono'
            ((hψ_cd.continuous.comp continuous_fst).aestronglyMeasurable.mul h2ug_prod.aestronglyMeasurable)
            (ae_of_all _ fun p => ?_)
          rw [norm_mul]
          exact mul_le_mul_of_nonneg_right ((hCψ p.1).trans (le_max_left _ _)) (norm_nonneg _)
        have hcomp := he_mp.symm.integral_comp e.symm.measurableEmbedding
          (fun x : Space (Fin (m + 1)) => ψ (e x).1 * (2 * u.value x * u.gradient 0 x))
        simp only [MeasurableEquiv.apply_symm_apply] at hcomp
        rw [← hcomp, integral_prod _ hint]
        refine integral_congr_ae (ae_of_all _ fun t => by dsimp only; exact integral_const_mul _ _)
      rw [← hLHS_fub, ← hRHS_fub]; exact heq_int
    have hweak_rho1Tilde : (∫ t : ℝ, deriv ψ t * rho1Tilde t) = -(∫ t : ℝ, ψ t * g₁ t) :=
      integral_deriv_mul_Iic hψ_cd hψ_cs hg₁_int
    have hint1 : Integrable (fun t => deriv ψ t * ρ₁ t) volume := by
      refine (hρ₁_int.const_mul (max Cdψ 0)).mono' (hdψ_cont.aestronglyMeasurable.mul hρ₁_int.aestronglyMeasurable)
        (ae_of_all _ fun t => ?_)
      rw [norm_mul, Real.norm_of_nonneg (hρ₁_nn t)]
      exact mul_le_mul_of_nonneg_right ((hCdψ t).trans (le_max_left _ _)) (hρ₁_nn t)
    have hint2 : Integrable (fun t => deriv ψ t * rho1Tilde t) volume := by
      have hdψ_int : Integrable (deriv ψ) volume := hdψ_cont.integrable_of_hasCompactSupport hdψ_cs
      refine (hdψ_int.norm.const_mul (max (∫ s, ‖g₁ s‖) 0)).mono'
        (hdψ_cont.aestronglyMeasurable.mul hrho1Tilde_cont.aestronglyMeasurable) (ae_of_all _ fun t => ?_)
      rw [norm_mul]
      have h1 : ‖rho1Tilde t‖ ≤ max (∫ s, ‖g₁ s‖) 0 := (hrho1Tilde_bd t).trans (le_max_left _ _)
      have := mul_le_mul_of_nonneg_left h1 (norm_nonneg (deriv ψ t))
      linarith
    have hsub : (fun t => deriv ψ t * (ρ₁ t - rho1Tilde t)) = fun t => deriv ψ t * ρ₁ t - deriv ψ t * rho1Tilde t := by
      ext t; ring
    rw [hsub, integral_sub hint1 hint2, hweak_ρ₁, hweak_rho1Tilde, sub_self]
  -- Deduce rho1Tilde ≥ 0 everywhere, integrable, ∫ rho1Tilde = N, and rho1Tilde(t)² ≤ 4 N E₀
  have hrho1Tilde_nn : ∀ t : ℝ, 0 ≤ rho1Tilde t := by
    intro t
    by_contra hlt
    push_neg at hlt
    have hopen : IsOpen {s : ℝ | rho1Tilde s < 0} := isOpen_lt hrho1Tilde_cont continuous_const
    have hne : ({s : ℝ | rho1Tilde s < 0} : Set ℝ).Nonempty := ⟨t, hlt⟩
    have hpos : 0 < volume {s : ℝ | rho1Tilde s < 0} := hopen.measure_pos volume hne
    have hsub : {s : ℝ | rho1Tilde s < 0} ⊆ {s : ℝ | ρ₁ s ≠ rho1Tilde s} := fun s hs => by
      have h1 : 0 ≤ ρ₁ s := hρ₁_nn s
      have h2 : rho1Tilde s < 0 := hs
      intro heq; linarith
    have hzero : volume {s : ℝ | ρ₁ s ≠ rho1Tilde s} = 0 := by
      simpa [Filter.EventuallyEq, ae_iff] using hρ₁_eq_ae
    exact hpos.ne' (le_antisymm ((measure_mono hsub).trans hzero.le) bot_le)
  have hrho1Tilde_int : Integrable rho1Tilde volume := hρ₁_int.congr hρ₁_eq_ae
  have hrho1Tilde_mass : ∫ t : ℝ, rho1Tilde t = (N : ℝ) := (integral_congr_ae hρ₁_eq_ae).symm.trans hρ₁_mass
  have hrho1Tilde_sq_bd : ∀ t : ℝ, rho1Tilde t ^ 2 ≤ 4 * (N : ℝ) * gradientEnergy u := by
    intro t
    have h1 : 0 ≤ ∫ s, ‖g₁ s‖ := integral_nonneg fun _ => norm_nonneg _
    have h2 : ∫ s, ‖g₁ s‖ ≤ ∫ x : Space (Fin (m + 1)), 2 * (‖u.value x‖ * ‖u.gradient 0 x‖) := by
      have hprod_norm : Integrable (fun p : ℝ × Space (Fin m) => ‖2 * u.value (e.symm p) * u.gradient 0 (e.symm p)‖)
          (volume.prod volume) := h2ug_prod.norm
      have hcomp := he_mp.symm.integral_comp e.symm.measurableEmbedding
        (fun x : Space (Fin (m + 1)) => ‖2 * u.value x * u.gradient 0 x‖)
      calc ∫ s, ‖g₁ s‖
          ≤ ∫ s, ∫ y : Space (Fin m), ‖2 * u.value (e.symm (s, y)) * u.gradient 0 (e.symm (s, y))‖ :=
            integral_mono hg₁_int.norm hprod_norm.integral_prod_left fun s => norm_integral_le_integral_norm _
        _ = ∫ p : ℝ × Space (Fin m), ‖2 * u.value (e.symm p) * u.gradient 0 (e.symm p)‖ ∂(volume.prod volume) :=
            (integral_prod _ hprod_norm).symm
        _ = ∫ x : Space (Fin (m + 1)), ‖2 * u.value x * u.gradient 0 x‖ := hcomp
        _ = ∫ x : Space (Fin (m + 1)), 2 * (‖u.value x‖ * ‖u.gradient 0 x‖) :=
            integral_congr_ae (ae_of_all _ fun x => by
              dsimp only
              rw [norm_mul, norm_mul, Real.norm_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]; ring)
    have h3 : (∫ s, ‖g₁ s‖) ^ 2 ≤ 4 * (∫ x, u.value x ^ 2) * (∫ x, u.gradient 0 x ^ 2) := by
      have hcs := cauchy_schwarz_sq u.value_memLp (u.gradient_memLp 0)
      rw [integral_const_mul] at h2
      have h2' : 0 ≤ 2 * ∫ x, ‖u.value x‖ * ‖u.gradient 0 x‖ := by
        exact mul_nonneg (by norm_num) (integral_nonneg fun x => mul_nonneg (norm_nonneg _) (norm_nonneg _))
      calc (∫ s, ‖g₁ s‖) ^ 2
          ≤ (2 * ∫ x, ‖u.value x‖ * ‖u.gradient 0 x‖) ^ 2 := by nlinarith
        _ = 4 * (∫ x, ‖u.value x‖ * ‖u.gradient 0 x‖) ^ 2 := by ring
        _ ≤ 4 * ((∫ x, u.value x ^ 2) * (∫ x, u.gradient 0 x ^ 2)) := by linarith
        _ = 4 * (∫ x, u.value x ^ 2) * (∫ x, u.gradient 0 x ^ 2) := by ring
    have hgrad0_le : ∫ x, u.gradient 0 x ^ 2 ≤ gradientEnergy u := by
      unfold gradientEnergy
      have hterm : (∫ x, ‖u.gradient 0 x‖ ^ 2) ≤ ∑ k : Fin (m + 1), ∫ x, ‖u.gradient k x‖ ^ 2 :=
        Finset.single_le_sum (f := fun k => ∫ x, ‖u.gradient k x‖ ^ 2)
          (fun k _ => integral_nonneg fun x => sq_nonneg _) (Finset.mem_univ 0)
      simpa [Real.norm_eq_abs, sq_abs] using hterm
    have h4 : rho1Tilde t ^ 2 ≤ (∫ s, ‖g₁ s‖) ^ 2 := by
      have := hrho1Tilde_bd t
      rw [Real.norm_of_nonneg (hrho1Tilde_nn t)] at this
      nlinarith [hrho1Tilde_nn t]
    rw [hu_mass] at h3
    calc rho1Tilde t ^ 2
        ≤ (∫ s, ‖g₁ s‖) ^ 2 := h4
      _ ≤ 4 * (N : ℝ) * (∫ x, u.gradient 0 x ^ 2) := h3
      _ ≤ 4 * (N : ℝ) * gradientEnergy u :=
          mul_le_mul_of_nonneg_left hgrad0_le (by positivity)
  -- Construct cumulative phase F(t) = ∫_{Iic t} rho1Tilde and Harriman orbitals
  let F : ℝ → ℝ := fun t => ∫ s in Set.Iic t, rho1Tilde s
  have hF_deriv : ∀ t, HasDerivAt F (rho1Tilde t) t := fun t => hasDerivAt_integral_Iic hrho1Tilde_int hrho1Tilde_cont t
  have hN_pos : (0 : ℝ) < (N : ℝ) := by positivity
  have hsqrtN_pos : 0 < Real.sqrt (N : ℝ) := Real.sqrt_pos.mpr hN_pos
  let c_k : Fin N → ℝ := fun j => 2 * Real.pi * (j : ℝ) / (N : ℝ)
  let g_k : Fin N → ℝ → ℂ := fun j t =>
    ((Real.sqrt (N : ℝ))⁻¹ : ℂ) * Complex.exp (Complex.I * ((c_k j * F t : ℝ) : ℂ))
  let g'_k : Fin N → ℝ → ℂ := fun j t =>
    Complex.I * ((c_k j * rho1Tilde t : ℝ) : ℂ) * g_k j t
  have hg_deriv : ∀ j t, HasDerivAt (g_k j) (g'_k j t) t := fun j t => by
    have h1 : HasDerivAt (fun s => c_k j * F s) (c_k j * rho1Tilde t) t := (hF_deriv t).const_mul (c_k j)
    have h2 : HasDerivAt (fun s => Complex.I * ((c_k j * F s : ℝ) : ℂ))
        (Complex.I * ((c_k j * rho1Tilde t : ℝ) : ℂ)) t :=
      (Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h1).const_mul Complex.I
    have h3 := ((Complex.hasDerivAt_exp _).comp t h2).const_mul ((Real.sqrt (N : ℝ))⁻¹ : ℂ)
    exact h3.congr_deriv (by simp only [g'_k, g_k]; ring)
  have hg'_cont : ∀ j, Continuous (g'_k j) := fun j => by
    have hF_cont : Continuous F := continuous_integral_Iic hrho1Tilde_int
    exact (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.mul hrho1Tilde_cont))).mul
      (continuous_const.mul (Complex.continuous_exp.comp
        (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.mul hF_cont)))))
  have hg_norm : ∀ j t, ‖g_k j t‖ = (Real.sqrt (N : ℝ))⁻¹ := fun j t => by
    simp only [g_k, norm_mul, norm_inv, Complex.norm_real, Real.norm_of_nonneg hsqrtN_pos.le]
    have h1 : ‖Complex.exp (Complex.I * ((c_k j * F t : ℝ) : ℂ))‖ = 1 := by
      rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I _
    rw [h1, mul_one]
  let Mρ : ℝ := ∫ s, ‖g₁ s‖
  have hg'_bd : ∀ j t, ‖g'_k j t‖ ≤ |c_k j| * Mρ * (Real.sqrt (N : ℝ))⁻¹ := fun j t => by
    simp only [g'_k, norm_mul, Complex.norm_I, one_mul, hg_norm, Complex.norm_real, Real.norm_eq_abs, abs_mul]
    have h1 : |rho1Tilde t| ≤ Mρ := by simpa [Real.norm_eq_abs, Mρ] using hrho1Tilde_bd t
    exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left h1 (abs_nonneg _)) (inv_nonneg.mpr hsqrtN_pos.le)
  let s0 : Fin q := ⟨0, hq⟩
  let φ : Fin N → Fin q → H1 (Fin (m + 1)) ℂ := fun j s =>
    if s = s0 then
      h1MulC1Coord0 (Nat.succ_pos m) u hu (g_k j) (g'_k j) (hg_deriv j) (hg'_cont j)
        (Real.sqrt (N : ℝ))⁻¹ (|c_k j| * Mρ * (Real.sqrt (N : ℝ))⁻¹)
        (fun t => (hg_norm j t).le) (hg'_bd j)
    else h1Zero
  refine ⟨φ, ?_, ?_, ?_, ?_⟩
  · -- Genuine H¹
    intro j s
    by_cases hs : s = s0
    · simp only [φ, hs, ite_true]
      exact h1MulC1Coord0_isTrueH1 (Nat.succ_pos m) u hu (g_k j) (g'_k j) (hg_deriv j) (hg'_cont j)
        (Real.sqrt (N : ℝ))⁻¹ (|c_k j| * Mρ * (Real.sqrt (N : ℝ))⁻¹)
        (fun t => (hg_norm j t).le) (hg'_bd j)
    · simp only [φ, hs, ite_false]; exact h1Zero_isTrueH1
  · -- Orthonormality
    intro i j
    unfold orbitalInner
    rw [Finset.sum_eq_single s0]
    · simp only [φ, ite_true, h1MulC1Coord0]
      have hintegrand : ∀ x : Space (Fin (m + 1)),
          star (g_k i (x 0) * (u.value x : ℂ)) * (g_k j (x 0) * (u.value x : ℂ)) =
            ((N : ℝ)⁻¹ : ℂ) * Complex.exp (Complex.I * (((2 * Real.pi * ((j : ℤ) - (i : ℤ) : ℝ) / (N : ℝ)) * F (x 0) : ℝ) : ℂ)) *
              ((u.value x ^ 2 : ℝ) : ℂ) := by
        intro x
        simp only [g_k, star_mul', star_inv₀, Complex.star_def, Complex.conj_ofReal, ← Complex.exp_conj]
        have hconj : starRingEnd ℂ (Complex.I * ((c_k i * F (x 0) : ℝ) : ℂ)) =
            -(Complex.I * ((c_k i * F (x 0) : ℝ) : ℂ)) := by
          simp
        rw [hconj]
        have hsq : ((Real.sqrt (N : ℝ)) : ℂ)⁻¹ * ((Real.sqrt (N : ℝ)) : ℂ)⁻¹ = ((N : ℝ) : ℂ)⁻¹ := by
          rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt hN_pos.le]
        have hexp : Complex.exp (-(Complex.I * ((c_k i * F (x 0) : ℝ) : ℂ))) *
            Complex.exp (Complex.I * ((c_k j * F (x 0) : ℝ) : ℂ)) =
            Complex.exp (Complex.I * (((2 * Real.pi * ((j : ℤ) - (i : ℤ) : ℝ) / (N : ℝ)) * F (x 0) : ℝ) : ℂ)) := by
          rw [← Complex.exp_add]
          congr 1
          simp only [c_k]
          push_cast; ring
        calc ((Real.sqrt (N : ℝ)) : ℂ)⁻¹ * Complex.exp (-(Complex.I * ((c_k i * F (x 0) : ℝ) : ℂ))) *
              (u.value x : ℂ) *
              (((Real.sqrt (N : ℝ)) : ℂ)⁻¹ * Complex.exp (Complex.I * ((c_k j * F (x 0) : ℝ) : ℂ)) *
                (u.value x : ℂ))
            = (((Real.sqrt (N : ℝ)) : ℂ)⁻¹ * ((Real.sqrt (N : ℝ)) : ℂ)⁻¹) *
              (Complex.exp (-(Complex.I * ((c_k i * F (x 0) : ℝ) : ℂ))) *
                Complex.exp (Complex.I * ((c_k j * F (x 0) : ℝ) : ℂ))) *
              ((u.value x : ℂ) * (u.value x : ℂ)) := by ring
          _ = ((N : ℝ)⁻¹ : ℂ) *
              Complex.exp (Complex.I * (((2 * Real.pi * ((j : ℤ) - (i : ℤ) : ℝ) / (N : ℝ)) * F (x 0) : ℝ) : ℂ)) *
              ((u.value x ^ 2 : ℝ) : ℂ) := by rw [hsq, hexp]; push_cast; ring
      change ∫ x : Space (Fin (m + 1)), star (g_k i (x 0) * (u.value x : ℂ)) * (g_k j (x 0) * (u.value x : ℂ)) = _
      simp_rw [hintegrand]
      let phase : ℝ → ℂ := fun t =>
        Complex.exp (Complex.I * (((2 * Real.pi * ((j : ℤ) - (i : ℤ) : ℝ) / (N : ℝ)) * F t : ℝ) : ℂ))
      have hphase_cont : Continuous phase :=
        Complex.continuous_exp.comp (continuous_const.mul
          (Complex.continuous_ofReal.comp (continuous_const.mul (continuous_integral_Iic hrho1Tilde_int))))
      have hphase_norm : ∀ t, ‖phase t‖ = 1 := fun t => by
        simp only [phase]; rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I _
      have hprod_int : Integrable (fun p : ℝ × Space (Fin m) =>
          phase p.1 * ((u.value (e.symm p) ^ 2 : ℝ) : ℂ)) (volume.prod volume) := by
        refine hu2_prod.mono' ((hphase_cont.comp continuous_fst).aestronglyMeasurable.mul
          (Complex.ofRealCLM.continuous.comp_aestronglyMeasurable hu2_prod.aestronglyMeasurable))
          (ae_of_all _ fun p => ?_)
        rw [norm_mul, hphase_norm, one_mul, Complex.norm_real, Real.norm_of_nonneg (sq_nonneg _)]
      have hrew : (∫ x : Space (Fin (m + 1)), ((N : ℝ)⁻¹ : ℂ) * phase (x 0) * ((u.value x ^ 2 : ℝ) : ℂ)) =
          ((N : ℝ)⁻¹ : ℂ) * ∫ t : ℝ, (rho1Tilde t : ℂ) * phase t := by
        have h1 : (∫ x : Space (Fin (m + 1)), ((N : ℝ)⁻¹ : ℂ) * phase (x 0) * ((u.value x ^ 2 : ℝ) : ℂ)) =
            ((N : ℝ)⁻¹ : ℂ) * ∫ x : Space (Fin (m + 1)), phase (e x).1 * ((u.value x ^ 2 : ℝ) : ℂ) := by
          rw [← integral_const_mul]
          refine integral_congr_ae (ae_of_all _ fun x => ?_); dsimp only; rw [splitCoord0Equiv_fst]; ring
        rw [h1]; congr 1
        have hcomp := he_mp.symm.integral_comp e.symm.measurableEmbedding
          (fun x : Space (Fin (m + 1)) => phase (e x).1 * ((u.value x ^ 2 : ℝ) : ℂ))
        simp only [MeasurableEquiv.apply_symm_apply] at hcomp
        rw [← hcomp, integral_prod _ hprod_int]
        have hinner : ∀ᵐ t : ℝ ∂volume, (∫ y : Space (Fin m), phase t * ((u.value (e.symm (t, y)) ^ 2 : ℝ) : ℂ)) =
            (ρ₁ t : ℂ) * phase t := by
          filter_upwards [hu2_prod.prod_right_ae] with t ht
          rw [integral_const_mul, mul_comm]
          congr 1
          simpa [ρ₁] using Complex.ofRealCLM.integral_comp_comm ht
        rw [integral_congr_ae hinner]
        refine integral_congr_ae ?_
        filter_upwards [hρ₁_eq_ae] with t ht
        rw [ht]
      rw [hrew]
      by_cases hij : i = j
      · subst hij
        simp only [ite_true, phase, sub_self, mul_zero, zero_div, zero_mul, Complex.ofReal_zero,
          Complex.exp_zero, mul_one]
        have hmassC : (∫ t : ℝ, (rho1Tilde t : ℂ)) = (N : ℂ) := by
          simpa [hrho1Tilde_mass] using Complex.ofRealCLM.integral_comp_comm hrho1Tilde_int
        rw [hmassC]
        exact inv_mul_cancel₀ (by exact_mod_cast hN_pos.ne')
      · simp only [hij, ite_false]
        have hm_ne : (j : ℤ) - (i : ℤ) ≠ 0 := by
          intro h0; apply hij
          have hval : (j : ℤ) = (i : ℤ) := sub_eq_zero.mp h0
          exact Fin.ext (by omega)
        have h0 := integral_exp_mul_deriv_eq_zero hrho1Tilde_cont hrho1Tilde_nn hrho1Tilde_int hN hrho1Tilde_mass hm_ne
        have hphase_eq : (fun t => (rho1Tilde t : ℂ) * phase t) =
            fun t => (rho1Tilde t : ℂ) * Complex.exp (Complex.I * (((2 * Real.pi * (((j : ℤ) - (i : ℤ) : ℤ) : ℝ) / (N : ℝ)) * ∫ s in Set.Iic t, rho1Tilde s : ℝ) : ℂ)) := by
          ext t; simp [phase, F]
        rw [hphase_eq, h0, mul_zero]
    · intro s _ hs
      simp [φ, hs, h1Zero]
    · intro h; exact absurd (Finset.mem_univ s0) h
  · -- Exact density
    refine ae_of_all _ fun x => ?_
    unfold slaterDensity
    have hterm : ∀ j : Fin N, ∑ s : Fin q, ‖(φ j s).value x‖ ^ 2 = u.value x ^ 2 / (N : ℝ) := by
      intro j
      rw [Finset.sum_eq_single s0]
      · simp only [φ, ite_true, h1MulC1Coord0, norm_mul, hg_norm, Complex.norm_real, Real.norm_eq_abs]
        rw [mul_pow, inv_pow, Real.sq_sqrt hN_pos.le, sq_abs, div_eq_inv_mul]
      · intro s _ hs; simp [φ, hs, h1Zero]
      · intro h; exact absurd (Finset.mem_univ s0) h
    simp_rw [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    exact mul_div_cancel₀ _ hN_pos.ne'
  · -- Kinetic energy bound
    unfold slaterEnergy
    have hgrad_j : ∀ j : Fin N,
        ∑ s : Fin q, gradientEnergy (φ j s) =
          (1 / (N : ℝ)) * gradientEnergy u +
            (c_k j ^ 2 / (N : ℝ)) * ∫ x : Space (Fin (m + 1)), rho1Tilde (x 0) ^ 2 * u.value x ^ 2 := by
      intro j
      rw [Finset.sum_eq_single s0]
      · simp only [φ, ite_true, gradientEnergy, h1MulC1Coord0]
        have hpt_k : ∀ (k : Fin (m + 1)) (x : Space (Fin (m + 1))),
            ‖(if k = 0 then g'_k j (x 0) * (u.value x : ℂ) else 0) + g_k j (x 0) * (u.gradient k x : ℂ)‖ ^ 2 =
              (1 / (N : ℝ)) * ‖u.gradient k x‖ ^ 2 +
                (if k = 0 then (c_k j ^ 2 / (N : ℝ)) * (rho1Tilde (x 0) ^ 2 * u.value x ^ 2) else 0) := by
          intro k x
          by_cases hk : k = 0
          · subst hk
            simp only [ite_true, g'_k]
            have hfac : Complex.I * ((c_k j * rho1Tilde (x 0) : ℝ) : ℂ) * g_k j (x 0) * (u.value x : ℂ) +
                g_k j (x 0) * (u.gradient 0 x : ℂ) =
                g_k j (x 0) * ((u.gradient 0 x : ℂ) + ((c_k j * rho1Tilde (x 0) * u.value x : ℝ) : ℂ) * Complex.I) := by
              push_cast; ring
            rw [hfac, norm_mul, mul_pow, hg_norm, inv_pow, Real.sq_sqrt hN_pos.le,
              ← Complex.normSq_eq_norm_sq, Complex.normSq_add_mul_I, Real.norm_eq_abs, sq_abs]
            ring
          · simp only [hk, ite_false, zero_add, add_zero, norm_mul, mul_pow, hg_norm, inv_pow,
              Real.sq_sqrt hN_pos.le, Complex.norm_real]
            ring
        change ∑ k : Fin (m + 1), ∫ x : Space (Fin (m + 1)),
            ‖(if k = 0 then g'_k j (x 0) * (u.value x : ℂ) else 0) + g_k j (x 0) * (u.gradient k x : ℂ)‖ ^ 2 = _
        simp_rw [hpt_k]
        have hρu_int : Integrable (fun x : Space (Fin (m + 1)) => rho1Tilde (x 0) ^ 2 * u.value x ^ 2) volume := by
          refine (hu2_int.const_mul (4 * (N : ℝ) * gradientEnergy u)).mono'
            (((hrho1Tilde_cont.comp (PiLp.continuous_apply 2 (fun _ => ℝ) 0)).pow 2).aestronglyMeasurable.mul
              hu2_int.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
          rw [Real.norm_of_nonneg (mul_nonneg (sq_nonneg _) (sq_nonneg _))]
          exact mul_le_mul_of_nonneg_right (hrho1Tilde_sq_bd (x 0)) (sq_nonneg _)
        have hsum_split : ∀ k : Fin (m + 1),
            (∫ x : Space (Fin (m + 1)), ((1 / (N : ℝ)) * ‖u.gradient k x‖ ^ 2 +
              if k = 0 then (c_k j ^ 2 / (N : ℝ)) * (rho1Tilde (x 0) ^ 2 * u.value x ^ 2) else 0)) =
            (1 / (N : ℝ)) * (∫ x, ‖u.gradient k x‖ ^ 2) +
              if k = 0 then (c_k j ^ 2 / (N : ℝ)) * ∫ x, rho1Tilde (x 0) ^ 2 * u.value x ^ 2 else 0 := by
          intro k
          have hint1 : Integrable (fun x : Space (Fin (m + 1)) => (1 / (N : ℝ)) * ‖u.gradient k x‖ ^ 2) volume :=
            (u.gradient_memLp k).norm.integrable_sq.const_mul _
          by_cases hk : k = 0
          · subst hk; simp only [ite_true]
            rw [integral_add hint1 (hρu_int.const_mul _), integral_const_mul, integral_const_mul]
          · simp only [hk, ite_false, add_zero, integral_const_mul]
        simp_rw [hsum_split, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_ite_eq', Finset.mem_univ, ite_true]
      · intro s _ hs; simp [φ, hs, gradientEnergy, h1Zero]
      · intro h; exact absurd (Finset.mem_univ s0) h
    simp_rw [hgrad_j, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul, ← Finset.sum_mul]
    have hfirst : (N : ℝ) * ((1 / (N : ℝ)) * gradientEnergy u) = gradientEnergy u := by
      field_simp [hN_pos.ne']
    rw [hfirst]
    have hcsum : ∑ j : Fin N, c_k j ^ 2 / (N : ℝ) ≤ 4 * Real.pi ^ 2 := by
      have hle : ∀ j : Fin N, c_k j ^ 2 / (N : ℝ) ≤ (4 * Real.pi ^ 2) / (N : ℝ) := fun j => by
        apply div_le_div_of_nonneg_right _ hN_pos.le
        have hj_le : (j : ℝ) ≤ (N : ℝ) := by exact_mod_cast j.isLt.le
        have hcj_le : c_k j ≤ 2 * Real.pi := by
          simp only [c_k]
          rw [div_le_iff₀ hN_pos]
          nlinarith [Real.pi_pos]
        have hcj_nn : 0 ≤ c_k j := by simp only [c_k]; positivity
        nlinarith [Real.pi_pos]
      calc ∑ j : Fin N, c_k j ^ 2 / (N : ℝ)
          ≤ ∑ _j : Fin N, (4 * Real.pi ^ 2) / (N : ℝ) := Finset.sum_le_sum fun j _ => hle j
        _ = (N : ℝ) * ((4 * Real.pi ^ 2) / (N : ℝ)) := by simp
        _ = 4 * Real.pi ^ 2 := mul_div_cancel₀ _ hN_pos.ne'
    have hρu_le : ∫ x : Space (Fin (m + 1)), rho1Tilde (x 0) ^ 2 * u.value x ^ 2 ≤
        4 * (N : ℝ) ^ 2 * gradientEnergy u := by
      have hρu_int : Integrable (fun x : Space (Fin (m + 1)) => rho1Tilde (x 0) ^ 2 * u.value x ^ 2) volume := by
        refine (hu2_int.const_mul (4 * (N : ℝ) * gradientEnergy u)).mono'
          (((hrho1Tilde_cont.comp (PiLp.continuous_apply 2 (fun _ => ℝ) 0)).pow 2).aestronglyMeasurable.mul
            hu2_int.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
        rw [Real.norm_of_nonneg (mul_nonneg (sq_nonneg _) (sq_nonneg _))]
        exact mul_le_mul_of_nonneg_right (hrho1Tilde_sq_bd (x 0)) (sq_nonneg _)
      calc ∫ x : Space (Fin (m + 1)), rho1Tilde (x 0) ^ 2 * u.value x ^ 2
          ≤ ∫ x : Space (Fin (m + 1)), (4 * (N : ℝ) * gradientEnergy u) * u.value x ^ 2 :=
            integral_mono hρu_int (hu2_int.const_mul _) fun x =>
              mul_le_mul_of_nonneg_right (hrho1Tilde_sq_bd (x 0)) (sq_nonneg _)
        _ = 4 * (N : ℝ) * gradientEnergy u * (∫ x, u.value x ^ 2) := integral_const_mul _ _
        _ = 4 * (N : ℝ) ^ 2 * gradientEnergy u := by rw [hu_mass]; ring
    have hρu_nn : 0 ≤ ∫ x : Space (Fin (m + 1)), rho1Tilde (x 0) ^ 2 * u.value x ^ 2 :=
      integral_nonneg fun x => mul_nonneg (sq_nonneg _) (sq_nonneg _)
    have hE_nn : 0 ≤ gradientEnergy u :=
      Finset.sum_nonneg fun k _ => integral_nonneg fun x => sq_nonneg _
    have hprod_le : (∑ j : Fin N, c_k j ^ 2 / (N : ℝ)) *
        (∫ x : Space (Fin (m + 1)), rho1Tilde (x 0) ^ 2 * u.value x ^ 2) ≤
        (4 * Real.pi ^ 2) * (4 * (N : ℝ) ^ 2 * gradientEnergy u) :=
      mul_le_mul hcsum hρu_le hρu_nn (by positivity)
    linarith

end PC005584Aux.Harriman
end Mod2b_Harriman

section Mod2a_SlaterCondon

open MeasureTheory PC005584
open scoped BigOperators ENNReal ContDiff


namespace PC005584Aux.SC

section H1Linear

variable {ι : Type} [Fintype ι] [DecidableEq ι] {𝕜 : Type} [RCLike 𝕜]

def h1Zero : H1 ι 𝕜 where
  value := fun _ => 0
  gradient := fun _ _ => 0
  value_memLp := MemLp.zero
  gradient_memLp := fun _ => MemLp.zero
  weak_gradient := fun _ _ _ _ => by simp

omit [DecidableEq ι] in
private lemma integrable_smul_of_memLp {g : Space ι → 𝕜} {ψ : Space ι → ℝ}
    (hg : MemLp g 2 volume) (hψ : Continuous ψ) (hψs : HasCompactSupport ψ) :
    Integrable (fun x => ψ x • g x) volume := by
  have hψL2 : MemLp ψ 2 volume := hψ.memLp_of_hasCompactSupport hψs
  refine Integrable.mono' (hψL2.norm.integrable_mul hg.norm)
    (hψ.aestronglyMeasurable.smul hg.aestronglyMeasurable)
    (Filter.Eventually.of_forall fun x => by simp [norm_smul])

omit [DecidableEq ι] in
private lemma hasCompactSupport_fderiv_apply {φ : Space ι → ℝ}
    (hsupp : HasCompactSupport φ) (v : Space ι) :
    HasCompactSupport (fun x => fderiv ℝ φ x v) :=
  HasCompactSupport.of_support_subset_isCompact hsupp.isCompact fun x hx => by
    by_contra hnot
    have hzero : φ =ᶠ[nhds x] 0 := by
      filter_upwards [(isClosed_tsupport φ).isOpen_compl.mem_nhds hnot] with y hy
      exact image_eq_zero_of_notMem_tsupport hy
    have hf0 : fderiv ℝ φ x = 0 := by rw [hzero.fderiv_eq]; simp
    simp [Function.mem_support, hf0] at hx

def h1Add (u v : H1 ι 𝕜) : H1 ι 𝕜 where
  value := fun x => u.value x + v.value x
  gradient := fun k x => u.gradient k x + v.gradient k x
  value_memLp := u.value_memLp.add v.value_memLp
  gradient_memLp := fun k => (u.gradient_memLp k).add (v.gradient_memLp k)
  weak_gradient := fun k φ hφ hsupp => by
    have hφ_cont : Continuous φ := hφ.continuous
    have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
      ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
    have hdφ_supp := hasCompactSupport_fderiv_apply hsupp (EuclideanSpace.basisFun ι ℝ k)
    have h1 : (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (u.value x + v.value x)) =
        (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) +
        (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • v.value x) := by
      simp_rw [smul_add]
      exact integral_add (integrable_smul_of_memLp u.value_memLp hdφ_cont hdφ_supp)
        (integrable_smul_of_memLp v.value_memLp hdφ_cont hdφ_supp)
    have h2 : (∫ x, φ x • (u.gradient k x + v.gradient k x)) =
        (∫ x, φ x • u.gradient k x) + (∫ x, φ x • v.gradient k x) := by
      simp_rw [smul_add]
      exact integral_add (integrable_smul_of_memLp (u.gradient_memLp k) hφ_cont hsupp)
        (integrable_smul_of_memLp (v.gradient_memLp k) hφ_cont hsupp)
    rw [h1, h2, u.weak_gradient k φ hφ hsupp, v.weak_gradient k φ hφ hsupp]
    abel

def h1Smul (c : 𝕜) (u : H1 ι 𝕜) : H1 ι 𝕜 where
  value := fun x => c * u.value x
  gradient := fun k x => c * u.gradient k x
  value_memLp := u.value_memLp.const_mul c
  gradient_memLp := fun k => (u.gradient_memLp k).const_mul c
  weak_gradient := fun k φ hφ hsupp => by
    have h1 : (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (c * u.value x)) =
        c * ∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x := by
      rw [← integral_const_mul]
      congr 1; ext x
      simp [RCLike.real_smul_eq_coe_mul]; ring
    have h2 : (∫ x, φ x • (c * u.gradient k x)) =
        c * ∫ x, φ x • u.gradient k x := by
      rw [← integral_const_mul]
      congr 1; ext x
      simp [RCLike.real_smul_eq_coe_mul]; ring
    rw [h1, h2, u.weak_gradient k φ hφ hsupp, mul_neg]

def h1FinsetSum {α : Type*} (s : Finset α) (f : α → H1 ι 𝕜) : H1 ι 𝕜 where
  value := fun x => ∑ a ∈ s, (f a).value x
  gradient := fun k x => ∑ a ∈ s, (f a).gradient k x
  value_memLp := memLp_finsetSum s fun a _ => (f a).value_memLp
  gradient_memLp := fun k => memLp_finsetSum s fun a _ => (f a).gradient_memLp k
  weak_gradient := fun k φ hφ hsupp => by
    have hφ_cont : Continuous φ := hφ.continuous
    have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
      ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
    have hdφ_supp := hasCompactSupport_fderiv_apply hsupp (EuclideanSpace.basisFun ι ℝ k)
    simp_rw [Finset.smul_sum]
    rw [integral_finset_sum _ (fun a _ => integrable_smul_of_memLp (f a).value_memLp hdφ_cont hdφ_supp)]
    rw [integral_finset_sum _ (fun a _ => integrable_smul_of_memLp ((f a).gradient_memLp k) hφ_cont hsupp)]
    rw [← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun a _ => (f a).weak_gradient k φ hφ hsupp

lemma h1Zero_isTrueH1 : PC005584Aux.Harriman.IsTrueH1 (h1Zero (ι := ι) (𝕜 := 𝕜)) :=
  fun _ _ _ _ => by simp [h1Zero]

lemma h1Add_isTrueH1 {u v : H1 ι 𝕜}
    (hu : PC005584Aux.Harriman.IsTrueH1 u) (hv : PC005584Aux.Harriman.IsTrueH1 v) :
    PC005584Aux.Harriman.IsTrueH1 (h1Add u v) := fun k φ hφ hsupp => by
  have hφ_cont : Continuous φ := hφ.continuous
  have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
    ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
  have hdφ_supp := hasCompactSupport_fderiv_apply hsupp (EuclideanSpace.basisFun ι ℝ k)
  simp only [h1Add]
  have h1 : (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (u.value x + v.value x)) =
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x) +
      (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • v.value x) := by
    simp_rw [smul_add]
    exact integral_add (integrable_smul_of_memLp u.value_memLp hdφ_cont hdφ_supp)
      (integrable_smul_of_memLp v.value_memLp hdφ_cont hdφ_supp)
  have h2 : (∫ x, φ x • (u.gradient k x + v.gradient k x)) =
      (∫ x, φ x • u.gradient k x) + (∫ x, φ x • v.gradient k x) := by
    simp_rw [smul_add]
    exact integral_add (integrable_smul_of_memLp (u.gradient_memLp k) hφ_cont hsupp)
      (integrable_smul_of_memLp (v.gradient_memLp k) hφ_cont hsupp)
  rw [h1, h2, hu k φ hφ hsupp, hv k φ hφ hsupp]
  abel

lemma h1Smul_isTrueH1 (c : 𝕜) {u : H1 ι 𝕜} (hu : PC005584Aux.Harriman.IsTrueH1 u) :
    PC005584Aux.Harriman.IsTrueH1 (h1Smul c u) := fun k φ hφ hsupp => by
  simp only [h1Smul]
  have h1 : (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (c * u.value x)) =
      c * ∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • u.value x := by
    rw [← integral_const_mul]; congr 1; ext x; simp [RCLike.real_smul_eq_coe_mul]; ring
  have h2 : (∫ x, φ x • (c * u.gradient k x)) = c * ∫ x, φ x • u.gradient k x := by
    rw [← integral_const_mul]; congr 1; ext x; simp [RCLike.real_smul_eq_coe_mul]; ring
  rw [h1, h2, hu k φ hφ hsupp, mul_neg]

lemma h1FinsetSum_isTrueH1 {α : Type*} (s : Finset α) (f : α → H1 ι 𝕜)
    (hf : ∀ a ∈ s, PC005584Aux.Harriman.IsTrueH1 (f a)) :
    PC005584Aux.Harriman.IsTrueH1 (h1FinsetSum s f) := fun k φ hφ hsupp => by
  have hφ_cont : Continuous φ := hφ.continuous
  have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) :=
    ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
  have hdφ_supp := hasCompactSupport_fderiv_apply hsupp (EuclideanSpace.basisFun ι ℝ k)
  simp only [h1FinsetSum]
  simp_rw [Finset.smul_sum]
  rw [integral_finsetSum s (f := fun a x => (fderiv ℝ φ x (EuclideanSpace.basisFun ι ℝ k)) • (f a).value x)
      (fun a _ => integrable_smul_of_memLp (f a).value_memLp hdφ_cont hdφ_supp),
    integral_finsetSum s (f := fun a x => φ x • (f a).gradient k x)
      (fun a _ => integrable_smul_of_memLp ((f a).gradient_memLp k) hφ_cont hsupp),
    ← Finset.sum_neg_distrib]
  exact Finset.sum_congr rfl fun a ha => hf a ha k φ hφ hsupp

end H1Linear

section ProductMeasure

private lemma volume_preserving_curry (ι κ : Type) [Fintype ι] [Fintype κ] :
    MeasurePreserving (MeasurableEquiv.curry ι κ ℝ) volume volume := by
  refine MeasurePreserving.symm (MeasurableEquiv.curry ι κ ℝ).symm ?_
  constructor
  · exact (MeasurableEquiv.curry ι κ ℝ).symm.measurable
  · symm
    refine Measure.pi_eq fun s hs => ?_
    rw [Measure.map_apply (MeasurableEquiv.curry ι κ ℝ).symm.measurable (MeasurableSet.univ_pi hs)]
    have hpre : (MeasurableEquiv.curry ι κ ℝ).symm ⁻¹' Set.univ.pi s =
        Set.univ.pi (fun i => Set.univ.pi (fun j => s (i, j))) := by
      ext f
      simp [MeasurableEquiv.curry, Set.mem_pi]
    rw [hpre]
    change (Measure.pi (fun _ : ι => Measure.pi (fun _ : κ => (volume : Measure ℝ))))
      (Set.univ.pi fun i => Set.univ.pi fun j => s (i, j)) = ∏ p : ι × κ, volume (s p)
    rw [Measure.pi_pi]
    simp_rw [Measure.pi_pi]
    rw [Fintype.prod_prod_type]

private lemma volume_preserving_pi_toLp (ι κ : Type) [Fintype ι] [Fintype κ] :
    MeasurePreserving (fun (f : ι → κ → ℝ) (i : ι) => WithLp.toLp 2 (f i)) volume volume :=
  MeasureTheory.measurePreserving_pi _ _ (fun _ => PiLp.volume_preserving_toLp κ)

def spaceProdEquiv (N d : ℕ) : Space (Fin N × Fin d) ≃ᵐ (Fin N → Space (Fin d)) where
  toFun x i := WithLp.toLp 2 (fun a => x (i, a))
  invFun f := WithLp.toLp 2 (fun p => f p.1 p.2)
  left_inv x := by ext ⟨i, a⟩; rfl
  right_inv f := by ext i a; rfl
  measurable_toFun := by
    refine measurable_pi_iff.mpr fun i => ?_
    exact (PiLp.continuous_toLp 2 (fun _ : Fin d => ℝ)).measurable.comp
      (measurable_pi_iff.mpr fun a =>
        (PiLp.continuous_apply 2 (fun _ : Fin N × Fin d => ℝ) (i, a)).measurable)
  measurable_invFun := by
    exact (PiLp.continuous_toLp 2 (fun _ : Fin N × Fin d => ℝ)).measurable.comp
      (measurable_pi_iff.mpr fun (p : Fin N × Fin d) =>
        ((PiLp.continuous_apply 2 (fun _ : Fin d => ℝ) p.2).comp (continuous_apply p.1)).measurable)

lemma volume_preserving_spaceProdEquiv (N d : ℕ) :
    MeasurePreserving (spaceProdEquiv N d) volume volume := by
  have hcomp : (spaceProdEquiv N d : Space (Fin N × Fin d) → (Fin N → Space (Fin d))) =
      (fun (f : Fin N → Fin d → ℝ) (i : Fin N) => WithLp.toLp 2 (f i)) ∘
        (MeasurableEquiv.curry (Fin N) (Fin d) ℝ) ∘ WithLp.ofLp := by
    ext x i a; rfl
  rw [hcomp]
  exact ((volume_preserving_pi_toLp (Fin N) (Fin d)).comp
    (volume_preserving_curry (Fin N) (Fin d))).comp (PiLp.volume_preserving_ofLp (Fin N × Fin d))

def splitParticleEquiv (n d : ℕ) (i₀ : Fin (n + 1)) :
    Space (Fin (n + 1) × Fin d) ≃ᵐ Space (Fin d) × Space (Fin n × Fin d) :=
  (spaceProdEquiv (n + 1) d).trans
    ((MeasurableEquiv.piFinSuccAbove (fun _ => Space (Fin d)) i₀).trans
      (MeasurableEquiv.prodCongr (MeasurableEquiv.refl _) (spaceProdEquiv n d).symm))

lemma volume_preserving_splitParticleEquiv (n d : ℕ) (i₀ : Fin (n + 1)) :
    MeasurePreserving (splitParticleEquiv n d i₀) volume volume := by
  have h1 := volume_preserving_spaceProdEquiv (n + 1) d
  have h2 := volume_preserving_piFinSuccAbove (fun _ : Fin (n + 1) => Space (Fin d)) i₀
  have h3 : MeasurePreserving
      (MeasurableEquiv.prodCongr (MeasurableEquiv.refl (Space (Fin d))) (spaceProdEquiv n d).symm)
      volume volume :=
    (MeasurePreserving.id volume).prod (volume_preserving_spaceProdEquiv n d).symm
  exact h3.comp (h2.comp h1)

def projParticle {N d : ℕ} (i : Fin N) (x : Space (Fin N × Fin d)) : Space (Fin d) :=
  WithLp.toLp 2 (fun a => x (i, a))

lemma projParticle_splitParticleEquiv_symm_self {n d : ℕ} (i₀ : Fin (n + 1))
    (x₀ : Space (Fin d)) (y : Space (Fin n × Fin d)) :
    projParticle i₀ ((splitParticleEquiv n d i₀).symm (x₀, y)) = x₀ := by
  ext a
  change (Fin.insertNth (α := fun _ => Space (Fin d)) i₀ x₀ (spaceProdEquiv n d y) i₀) a = x₀ a
  simp

lemma projParticle_splitParticleEquiv_symm_succAbove {n d : ℕ} (i₀ : Fin (n + 1))
    (j : Fin n) (x₀ : Space (Fin d)) (y : Space (Fin n × Fin d)) :
    projParticle (i₀.succAbove j) ((splitParticleEquiv n d i₀).symm (x₀, y)) = projParticle j y := by
  ext a
  change (Fin.insertNth (α := fun _ => Space (Fin d)) i₀ x₀ (spaceProdEquiv n d y) (i₀.succAbove j)) a =
    (projParticle j y) a
  simp [projParticle, spaceProdEquiv]

lemma splitParticleEquiv_zero_symm (n d : ℕ) (x : Space (Fin d)) (y : Space (Fin n × Fin d)) :
    (splitParticleEquiv n d 0).symm (x, y) =
      WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1) := by
  ext ⟨k, a⟩
  refine Fin.cases ?_ ?_ k
  · have h := congr_arg (fun z : Space (Fin d) => z a) (projParticle_splitParticleEquiv_symm_self (0 : Fin (n + 1)) x y)
    simpa [projParticle] using h
  · intro j
    have h := congr_arg (fun z : Space (Fin d) => z a)
      (projParticle_splitParticleEquiv_symm_succAbove (0 : Fin (n + 1)) j x y)
    simpa [projParticle, Fin.succAbove_zero] using h

private lemma quasiMeasurePreserving_eval_pi {N d : ℕ} (i₀ : Fin N) :
    QuasiMeasurePreserving (fun h : Fin N → Space (Fin d) => h i₀) volume volume := by
  cases N with
  | zero => exact i₀.elim0
  | succ n =>
    have hcomp : (fun h : Fin (n + 1) → Space (Fin d) => h i₀) =
        Prod.fst ∘ (MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => Space (Fin d)) i₀) := rfl
    rw [hcomp]
    exact Measure.quasiMeasurePreserving_fst.comp
      (volume_preserving_piFinSuccAbove (fun _ : Fin (n + 1) => Space (Fin d)) i₀).quasiMeasurePreserving

private lemma quasiMeasurePreserving_projParticle {N d : ℕ} (i₀ : Fin N) :
    QuasiMeasurePreserving (projParticle i₀ : Space (Fin N × Fin d) → Space (Fin d)) volume volume := by
  have hcomp : (projParticle i₀ : Space (Fin N × Fin d) → Space (Fin d)) =
      (fun h : Fin N → Space (Fin d) => h i₀) ∘ (spaceProdEquiv N d) := rfl
  rw [hcomp]
  exact (quasiMeasurePreserving_eval_pi i₀).comp (volume_preserving_spaceProdEquiv N d).quasiMeasurePreserving

private lemma lintegral_fin_prod_eq_prod {N d : ℕ}
    (g : Fin N → Space (Fin d) → ℝ≥0∞)
    (hg : ∀ i, AEMeasurable (g i) volume) :
    (∫⁻ h : Fin N → Space (Fin d), ∏ i : Fin N, g i (h i)) =
      ∏ i : Fin N, ∫⁻ z : Space (Fin d), g i z := by
  induction N with
  | zero =>
    simp only [Fintype.prod_empty, lintegral_const, one_mul]
    have huniv : (Set.univ : Set (Fin 0 → Space (Fin d))) = Set.univ.pi (fun _ => Set.univ) := by
      ext f; simp
    change (Measure.pi (fun _ : Fin 0 => (volume : Measure (Space (Fin d))))) Set.univ = 1
    rw [huniv, Measure.pi_pi, Fintype.prod_empty]
  | succ n ih =>
    let e := MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => Space (Fin d)) 0
    have hmp := volume_preserving_piFinSuccAbove (fun _ : Fin (n + 1) => Space (Fin d)) 0
    have hrew : ∀ h : Fin (n + 1) → Space (Fin d),
        (∏ i : Fin (n + 1), g i (h i)) = g 0 (e h).1 * ∏ j : Fin n, g j.succ ((e h).2 j) := by
      intro h
      rw [Fin.prod_univ_succ]
      rfl
    simp_rw [hrew]
    rw [hmp.lintegral_comp_emb e.measurableEmbedding
      (fun p : Space (Fin d) × (Fin n → Space (Fin d)) => g 0 p.1 * ∏ j : Fin n, g j.succ (p.2 j))]
    have hae_prod : AEMeasurable
        (fun p : Space (Fin d) × (Fin n → Space (Fin d)) =>
          g 0 p.1 * ∏ j : Fin n, g j.succ (p.2 j)) (volume.prod volume) := by
      refine ((hg 0).comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_fst).mul ?_
      refine Finset.aemeasurable_fun_prod Finset.univ fun j _ => ?_
      have hqmp : QuasiMeasurePreserving
          (fun p : Space (Fin d) × (Fin n → Space (Fin d)) => p.2 j) (volume.prod volume) volume :=
        (quasiMeasurePreserving_eval_pi j).comp Measure.quasiMeasurePreserving_snd
      exact (hg j.succ).comp_quasiMeasurePreserving hqmp
    change (∫⁻ p : Space (Fin d) × (Fin n → Space (Fin d)),
        g 0 p.1 * ∏ j : Fin n, g j.succ (p.2 j) ∂(volume.prod volume)) = _
    rw [lintegral_prod _ hae_prod]
    have hinner : ∀ x : Space (Fin d),
        (∫⁻ y : Fin n → Space (Fin d), g 0 x * ∏ j : Fin n, g j.succ (y j)) =
          g 0 x * ∏ j : Fin n, ∫⁻ z : Space (Fin d), g j.succ z := by
      intro x
      have hae_y : AEMeasurable (fun y : Fin n → Space (Fin d) => ∏ j : Fin n, g j.succ (y j)) volume :=
        Finset.aemeasurable_fun_prod Finset.univ fun j _ =>
          (hg j.succ).comp_quasiMeasurePreserving (quasiMeasurePreserving_eval_pi j)
      rw [lintegral_const_mul'' _ hae_y, ih (fun j => g j.succ) (fun j => hg j.succ)]
    simp_rw [hinner]
    rw [lintegral_mul_const'' _ (hg 0), Fin.prod_univ_succ]

private lemma memLp_tensorProd_aux {N d : ℕ}
    (g : Fin N → Space (Fin d) → ℂ) (hg : ∀ i, MemLp (g i) 2 volume) :
    MemLp (fun x : Space (Fin N × Fin d) => ∏ i : Fin N, g i (projParticle i x)) 2 volume := by
  have hmp := volume_preserving_spaceProdEquiv N d
  have hae : AEStronglyMeasurable (fun x : Space (Fin N × Fin d) => ∏ i : Fin N, g i (projParticle i x)) volume :=
    Finset.aestronglyMeasurable_fun_prod Finset.univ fun i _ =>
      (hg i).aestronglyMeasurable.comp_quasiMeasurePreserving (quasiMeasurePreserving_projParticle i)
  rw [MemLp, eLpNorm_lt_top_iff_lintegral_rpow_enorm_lt_top (by norm_num) (by norm_num) hae]
  have hpow : ∀ x : Space (Fin N × Fin d),
      ‖∏ i : Fin N, g i (projParticle i x)‖ₑ ^ (2 : ℝ) =
        ∏ i : Fin N, ‖g i (projParticle i x)‖ₑ ^ (2 : ℕ) := fun x => by
    rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast]
    have h1 : ‖∏ i : Fin N, g i (projParticle i x)‖ₑ = ∏ i : Fin N, ‖g i (projParticle i x)‖ₑ := by
      simp only [enorm_eq_nnnorm, nnnorm_prod, ENNReal.coe_finset_prod]
    rw [h1, Finset.prod_pow]
  simp_rw [ENNReal.toReal_ofNat, hpow]
  have hcomp : (∫⁻ x : Space (Fin N × Fin d), ∏ i : Fin N, ‖g i (projParticle i x)‖ₑ ^ (2 : ℕ)) =
      ∫⁻ h : Fin N → Space (Fin d), ∏ i : Fin N, ‖g i (h i)‖ₑ ^ (2 : ℕ) :=
    hmp.lintegral_comp_emb (spaceProdEquiv N d).measurableEmbedding
      (fun h => ∏ i : Fin N, ‖g i (h i)‖ₑ ^ (2 : ℕ))
  rw [hcomp, lintegral_fin_prod_eq_prod _ fun i => ((hg i).aestronglyMeasurable.enorm.pow_const 2)]
  refine ENNReal.prod_lt_top fun i _ => ?_
  have hi := (hg i).eLpNorm_lt_top
  rw [eLpNorm_lt_top_iff_lintegral_rpow_enorm_lt_top (by norm_num) (by norm_num)
    (hg i).aestronglyMeasurable] at hi
  simpa [ENNReal.toReal_ofNat, ENNReal.rpow_natCast] using hi

private def insertParticleCLM {n d : ℕ} (i₀ : Fin (n + 1)) :
    Space (Fin d) →L[ℝ] Space (Fin (n + 1) × Fin d) :=
  LinearMap.toContinuousLinearMap
    { toFun := fun v => WithLp.toLp 2 (fun p => if p.1 = i₀ then v p.2 else 0)
      map_add' := fun u v => by
        ext ⟨k, a⟩
        simp only [PiLp.add_apply, WithLp.ofLp_toLp]
        split_ifs <;> simp
      map_smul' := fun r v => by
        ext ⟨k, a⟩
        simp only [PiLp.smul_apply, RingHom.id_apply, WithLp.ofLp_toLp]
        split_ifs <;> simp }

private lemma insertParticle_eq_add_clm {n d : ℕ} (i₀ : Fin (n + 1)) (y : Space (Fin n × Fin d))
    (x₀ : Space (Fin d)) :
    (splitParticleEquiv n d i₀).symm (x₀, y) =
      (splitParticleEquiv n d i₀).symm (0, y) + insertParticleCLM i₀ x₀ := by
  ext ⟨k, a⟩
  simp only [insertParticleCLM, PiLp.add_apply, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk,
    AddHom.coe_mk, WithLp.ofLp_toLp]
  by_cases hk : k = i₀
  · subst hk
    have h1 := congr_arg (fun z : Space (Fin d) => z a) (projParticle_splitParticleEquiv_symm_self k x₀ y)
    have h0 := congr_arg (fun z : Space (Fin d) => z a) (projParticle_splitParticleEquiv_symm_self k 0 y)
    simp [projParticle] at h1 h0
    simp [h1, h0]
  · obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq hk
    have h1 := congr_arg (fun z : Space (Fin d) => z a)
      (projParticle_splitParticleEquiv_symm_succAbove i₀ j x₀ y)
    have h0 := congr_arg (fun z : Space (Fin d) => z a)
      (projParticle_splitParticleEquiv_symm_succAbove i₀ j 0 y)
    simp [projParticle] at h1 h0
    simp [hk, h1, h0]

private lemma hasFDerivAt_insertParticle {n d : ℕ} (i₀ : Fin (n + 1)) (y : Space (Fin n × Fin d))
    (x₀ : Space (Fin d)) :
    HasFDerivAt (fun x₁ => (splitParticleEquiv n d i₀).symm (x₁, y)) (insertParticleCLM i₀) x₀ := by
  have heq : (fun x₁ : Space (Fin d) => (splitParticleEquiv n d i₀).symm (x₁, y)) =
      fun x₁ => (splitParticleEquiv n d i₀).symm (0, y) + insertParticleCLM i₀ x₁ :=
    funext (insertParticle_eq_add_clm i₀ y)
  rw [heq]
  exact (insertParticleCLM i₀).hasFDerivAt.const_add _

private lemma contDiff_insertParticle {n d : ℕ} (i₀ : Fin (n + 1)) (y : Space (Fin n × Fin d)) :
    ContDiff ℝ ⊤ (fun x₀ : Space (Fin d) => (splitParticleEquiv n d i₀).symm (x₀, y)) := by
  have heq : (fun x₀ : Space (Fin d) => (splitParticleEquiv n d i₀).symm (x₀, y)) =
      fun x₀ => (splitParticleEquiv n d i₀).symm (0, y) + insertParticleCLM i₀ x₀ :=
    funext (insertParticle_eq_add_clm i₀ y)
  rw [heq]
  exact contDiff_const.add (insertParticleCLM i₀).contDiff

/-- Tensor product of `N` functions in `H1 (Fin d) ℂ`. -/
def h1TensorProd {N d : ℕ} (f : Fin N → H1 (Fin d) ℂ) : H1 (Fin N × Fin d) ℂ where
  value := fun x => ∏ i : Fin N, (f i).value (projParticle i x)
  gradient := fun p x =>
    (f p.1).gradient p.2 (projParticle p.1 x) *
      ∏ i ∈ Finset.univ.erase p.1, (f i).value (projParticle i x)
  value_memLp := memLp_tensorProd_aux (fun i => (f i).value) (fun i => (f i).value_memLp)
  gradient_memLp := fun ⟨i₀, a⟩ => by
    let g : Fin N → Space (Fin d) → ℂ := fun i => if i = i₀ then (f i₀).gradient a else (f i).value
    have hprod_eq : (fun x : Space (Fin N × Fin d) =>
        (f i₀).gradient a (projParticle i₀ x) *
          ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i x)) =
        fun x => ∏ i : Fin N, g i (projParticle i x) := by
      ext x
      rw [← Finset.mul_prod_erase Finset.univ (fun i => g i (projParticle i x)) (Finset.mem_univ i₀)]
      simp only [g, ↓reduceIte]
      congr 1
      refine Finset.prod_congr rfl fun i hi => ?_
      rw [if_neg (Finset.ne_of_mem_erase hi)]
    rw [hprod_eq]
    exact memLp_tensorProd_aux g fun i => by
      simp only [g]; split_ifs
      · exact (f i₀).gradient_memLp a
      · exact (f i).value_memLp
  weak_gradient := fun ⟨i₀, a⟩ φ hφ hsupp => by
    cases N with
    | zero => exact i₀.elim0
    | succ n =>
      let e := splitParticleEquiv n d i₀
      have hmp := volume_preserving_splitParticleEquiv n d i₀
      have hmp_symm := hmp.symm
      have hφ_cont : Continuous φ := hφ.continuous
      have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) :=
        ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
      have hdφ_supp := hasCompactSupport_fderiv_apply hsupp
        (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))
      have hmem_val : MemLp (fun x : Space (Fin (n + 1) × Fin d) => ∏ i : Fin (n + 1), (f i).value (projParticle i x)) 2 volume :=
        memLp_tensorProd_aux (fun i => (f i).value) (fun i => (f i).value_memLp)
      have hmem_grad : MemLp (fun x : Space (Fin (n + 1) × Fin d) =>
          (f i₀).gradient a (projParticle i₀ x) *
            ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i x)) 2 volume := by
        let g : Fin (n + 1) → Space (Fin d) → ℂ := fun i => if i = i₀ then (f i₀).gradient a else (f i).value
        have hprod_eq : (fun x : Space (Fin (n + 1) × Fin d) =>
            (f i₀).gradient a (projParticle i₀ x) *
              ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i x)) =
            fun x => ∏ i : Fin (n + 1), g i (projParticle i x) := by
          ext x
          rw [← Finset.mul_prod_erase Finset.univ (fun i => g i (projParticle i x)) (Finset.mem_univ i₀)]
          simp only [g, ↓reduceIte]
          congr 1; exact Finset.prod_congr rfl fun i hi => by rw [if_neg (Finset.ne_of_mem_erase hi)]
        rw [hprod_eq]
        exact memLp_tensorProd_aux g fun i => by
          simp only [g]; split_ifs
          · exact (f i₀).gradient_memLp a
          · exact (f i).value_memLp
      have hint_val := integrable_smul_of_memLp hmem_val hdφ_cont hdφ_supp
      have hint_grad := integrable_smul_of_memLp hmem_grad hφ_cont hsupp
      have hint_val' : Integrable (fun z : Space (Fin d) × Space (Fin n × Fin d) =>
          (fderiv ℝ φ (e.symm z) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
            ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm z))) (volume.prod volume) :=
        (hmp_symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hint_val
      have hint_grad' : Integrable (fun z : Space (Fin d) × Space (Fin n × Fin d) =>
          φ (e.symm z) • ((f i₀).gradient a (projParticle i₀ (e.symm z)) *
            ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm z)))) (volume.prod volume) :=
        (hmp_symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hint_grad
      rw [← hmp_symm.integral_comp e.symm.measurableEmbedding]
      rw [← hmp_symm.integral_comp e.symm.measurableEmbedding]
      change (∫ z : Space (Fin d) × Space (Fin n × Fin d),
          (fderiv ℝ φ (e.symm z) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
            ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm z)) ∂(volume.prod volume)) =
        -(∫ z : Space (Fin d) × Space (Fin n × Fin d),
          φ (e.symm z) • ((f i₀).gradient a (projParticle i₀ (e.symm z)) *
            ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm z))) ∂(volume.prod volume))
      rw [integral_prod_symm _ hint_val', integral_prod_symm _ hint_grad']
      rw [← integral_neg]
      refine integral_congr_ae (Filter.Eventually.of_forall fun y => ?_)
      let φ_y : Space (Fin d) → ℝ := fun x₀ => φ (e.symm (x₀, y))
      have hφy_smooth : ContDiff ℝ ⊤ φ_y := hφ.comp (contDiff_insertParticle i₀ y)
      have hφy_supp : HasCompactSupport φ_y := by
        have hisom : Isometry (fun x₀ : Space (Fin d) => e.symm (x₀, y)) := by
          intro x₁ x₂
          rw [edist_dist, edist_dist]
          congr 1
          simp only [EuclideanSpace.dist_eq]
          congr 1
          have hsum_split :
              ∑ p : Fin (n + 1) × Fin d, dist (e.symm (x₁, y) p) (e.symm (x₂, y) p) ^ 2 =
                ∑ k : Fin (n + 1), ∑ b : Fin d, dist (e.symm (x₁, y) (k, b)) (e.symm (x₂, y) (k, b)) ^ 2 :=
            Fintype.sum_prod_type _
          rw [hsum_split, ← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ i₀)]
          have h1 : ∑ b : Fin d, dist (e.symm (x₁, y) (i₀, b)) (e.symm (x₂, y) (i₀, b)) ^ 2 =
              ∑ b : Fin d, dist (x₁ b) (x₂ b) ^ 2 := by
            refine Finset.sum_congr rfl fun b _ => ?_
            have hx1 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_self i₀ x₁ y)
            have hx2 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_self i₀ x₂ y)
            simp [projParticle, e] at hx1 hx2
            rw [hx1, hx2]
          have h2 : ∑ k ∈ Finset.univ.erase i₀, ∑ b : Fin d,
              dist (e.symm (x₁, y) (k, b)) (e.symm (x₂, y) (k, b)) ^ 2 = 0 := by
            refine Finset.sum_eq_zero fun k hk => Finset.sum_eq_zero fun b _ => ?_
            obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq (Finset.ne_of_mem_erase hk)
            have hx1 := congr_arg (fun z : Space (Fin d) => z b)
              (projParticle_splitParticleEquiv_symm_succAbove i₀ j x₁ y)
            have hx2 := congr_arg (fun z : Space (Fin d) => z b)
              (projParticle_splitParticleEquiv_symm_succAbove i₀ j x₂ y)
            simp [projParticle, e] at hx1 hx2
            rw [hx1, hx2, dist_self, zero_pow (by norm_num)]
          rw [h1, h2, add_zero]
        exact hsupp.comp_isClosedEmbedding hisom.isClosedEmbedding
      have hfderiv_eq : ∀ x₀, fderiv ℝ φ_y x₀ (EuclideanSpace.basisFun (Fin d) ℝ a) =
          fderiv ℝ φ (e.symm (x₀, y)) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a)) := by
        intro x₀
        have hcomp_deriv : HasFDerivAt φ_y
            ((fderiv ℝ φ (e.symm (x₀, y))).comp (insertParticleCLM i₀)) x₀ :=
          (hφ.differentiable (by simp) (e.symm (x₀, y))).hasFDerivAt.comp x₀
            (hasFDerivAt_insertParticle i₀ y x₀)
        rw [hcomp_deriv.fderiv, ContinuousLinearMap.comp_apply]
        congr 1
        ext ⟨k, b⟩
        simp only [insertParticleCLM, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk, AddHom.coe_mk,
          WithLp.ofLp_toLp, EuclideanSpace.basisFun_apply]
        by_cases hk : k = i₀
        · subst hk; simp [PiLp.single_apply, Prod.mk.injEq]
        · simp [hk, PiLp.single_apply, Prod.mk.injEq]
      let c_y : ℂ := ∏ j : Fin n, (f (i₀.succAbove j)).value (projParticle j y)
      have hprod_other : ∀ x₀, ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm (x₀, y))) = c_y := by
        intro x₀
        refine (Finset.prod_bij (fun (j : Fin n) _ => i₀.succAbove j) ?_ ?_ ?_ ?_).symm
        · intro j _; exact Finset.mem_erase.mpr ⟨Fin.succAbove_ne i₀ j, Finset.mem_univ _⟩
        · intro j₁ _ j₂ _ h; exact Fin.succAbove_right_injective h
        · intro i hi
          obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq (Finset.ne_of_mem_erase hi)
          exact ⟨j, Finset.mem_univ j, rfl⟩
        · intro j _
          rw [projParticle_splitParticleEquiv_symm_succAbove]
      have hprod_all : ∀ x₀, ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm (x₀, y))) =
          (f i₀).value x₀ * c_y := by
        intro x₀
        rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀),
          projParticle_splitParticleEquiv_symm_self, hprod_other x₀]
      have h1 : (∫ x₀, (fderiv ℝ φ (e.symm (x₀, y)) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
          ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm (x₀, y)))) =
          (∫ x₀, (fderiv ℝ φ_y x₀ (EuclideanSpace.basisFun (Fin d) ℝ a)) • (f i₀).value x₀) * c_y := by
        rw [← integral_mul_const]
        congr 1; ext x₀
        rw [hprod_all x₀, ← hfderiv_eq x₀, smul_mul_assoc]
      have h2 : (∫ x₀, φ (e.symm (x₀, y)) •
          ((f i₀).gradient a (projParticle i₀ (e.symm (x₀, y))) *
            ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm (x₀, y))))) =
          (∫ x₀, φ_y x₀ • (f i₀).gradient a x₀) * c_y := by
        rw [← integral_mul_const]
        congr 1; ext x₀
        rw [projParticle_splitParticleEquiv_symm_self, hprod_other x₀, smul_mul_assoc]
      dsimp only
      rw [h1, h2, (f i₀).weak_gradient a φ_y hφy_smooth hφy_supp, neg_mul]

lemma h1TensorProd_isTrueH1 {N d : ℕ} (f : Fin N → H1 (Fin d) ℂ)
    (hf : ∀ i, PC005584Aux.Harriman.IsTrueH1 (f i)) :
    PC005584Aux.Harriman.IsTrueH1 (h1TensorProd f) := fun ⟨i₀, a⟩ φ hφ hsupp => by
  cases N with
  | zero => exact i₀.elim0
  | succ n =>
    simp only [h1TensorProd]
    let e := splitParticleEquiv n d i₀
    have hmp := volume_preserving_splitParticleEquiv n d i₀
    have hmp_symm := hmp.symm
    have hφ_cont : Continuous φ := hφ.continuous
    have hdφ_cont : Continuous (fun x => fderiv ℝ φ x (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) :=
      ((hφ.continuous_fderiv (by simp)).clm_apply continuous_const)
    have hdφ_supp := hasCompactSupport_fderiv_apply hsupp
      (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))
    have hmem_val : MemLp (fun x : Space (Fin (n + 1) × Fin d) => ∏ i : Fin (n + 1), (f i).value (projParticle i x)) 2 volume :=
      memLp_tensorProd_aux (fun i => (f i).value) (fun i => (f i).value_memLp)
    have hmem_grad : MemLp (fun x : Space (Fin (n + 1) × Fin d) =>
        (f i₀).gradient a (projParticle i₀ x) *
          ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i x)) 2 volume := by
      let g : Fin (n + 1) → Space (Fin d) → ℂ := fun i => if i = i₀ then (f i₀).gradient a else (f i).value
      have hprod_eq : (fun x : Space (Fin (n + 1) × Fin d) =>
          (f i₀).gradient a (projParticle i₀ x) *
            ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i x)) =
          fun x => ∏ i : Fin (n + 1), g i (projParticle i x) := by
        ext x
        rw [← Finset.mul_prod_erase Finset.univ (fun i => g i (projParticle i x)) (Finset.mem_univ i₀)]
        simp only [g, ↓reduceIte]
        congr 1; exact Finset.prod_congr rfl fun i hi => by rw [if_neg (Finset.ne_of_mem_erase hi)]
      rw [hprod_eq]
      exact memLp_tensorProd_aux g fun i => by
        simp only [g]; split_ifs
        · exact (f i₀).gradient_memLp a
        · exact (f i).value_memLp
    have hint_val := integrable_smul_of_memLp hmem_val hdφ_cont hdφ_supp
    have hint_grad := integrable_smul_of_memLp hmem_grad hφ_cont hsupp
    have hint_val' : Integrable (fun z : Space (Fin d) × Space (Fin n × Fin d) =>
        (fderiv ℝ φ (e.symm z) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
          ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm z))) (volume.prod volume) :=
      (hmp_symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hint_val
    have hint_grad' : Integrable (fun z : Space (Fin d) × Space (Fin n × Fin d) =>
        φ (e.symm z) • ((f i₀).gradient a (projParticle i₀ (e.symm z)) *
          ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm z)))) (volume.prod volume) :=
      (hmp_symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hint_grad
    rw [← hmp_symm.integral_comp e.symm.measurableEmbedding]
    rw [← hmp_symm.integral_comp e.symm.measurableEmbedding]
    change (∫ z : Space (Fin d) × Space (Fin n × Fin d),
        (fderiv ℝ φ (e.symm z) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
          ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm z)) ∂(volume.prod volume)) =
      -(∫ z : Space (Fin d) × Space (Fin n × Fin d),
        φ (e.symm z) • ((f i₀).gradient a (projParticle i₀ (e.symm z)) *
          ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm z))) ∂(volume.prod volume))
    rw [integral_prod_symm _ hint_val', integral_prod_symm _ hint_grad', ← integral_neg]
    refine integral_congr_ae (Filter.Eventually.of_forall fun y => ?_)
    let φ_y : Space (Fin d) → ℝ := fun x₀ => φ (e.symm (x₀, y))
    have hφy_smooth : ContDiff ℝ (↑(⊤ : ℕ∞)) φ_y := hφ.comp ((contDiff_insertParticle i₀ y).of_le le_top)
    have hφy_supp : HasCompactSupport φ_y := by
      have hisom : Isometry (fun x₀ : Space (Fin d) => e.symm (x₀, y)) := by
        intro x₁ x₂
        rw [edist_dist, edist_dist]; congr 1
        simp only [EuclideanSpace.dist_eq]; congr 1
        have hsum_split :
            ∑ p : Fin (n + 1) × Fin d, dist (e.symm (x₁, y) p) (e.symm (x₂, y) p) ^ 2 =
              ∑ k : Fin (n + 1), ∑ b : Fin d, dist (e.symm (x₁, y) (k, b)) (e.symm (x₂, y) (k, b)) ^ 2 :=
          Fintype.sum_prod_type _
        rw [hsum_split, ← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ i₀)]
        have h1 : ∑ b : Fin d, dist (e.symm (x₁, y) (i₀, b)) (e.symm (x₂, y) (i₀, b)) ^ 2 =
            ∑ b : Fin d, dist (x₁ b) (x₂ b) ^ 2 := by
          refine Finset.sum_congr rfl fun b _ => ?_
          have hx1 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_self i₀ x₁ y)
          have hx2 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_self i₀ x₂ y)
          simp [projParticle, e] at hx1 hx2; rw [hx1, hx2]
        have h2 : ∑ k ∈ Finset.univ.erase i₀, ∑ b : Fin d,
            dist (e.symm (x₁, y) (k, b)) (e.symm (x₂, y) (k, b)) ^ 2 = 0 := by
          refine Finset.sum_eq_zero fun k hk => Finset.sum_eq_zero fun b _ => ?_
          obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq (Finset.ne_of_mem_erase hk)
          have hx1 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_succAbove i₀ j x₁ y)
          have hx2 := congr_arg (fun z : Space (Fin d) => z b) (projParticle_splitParticleEquiv_symm_succAbove i₀ j x₂ y)
          simp [projParticle, e] at hx1 hx2; rw [hx1, hx2, dist_self, zero_pow (by norm_num)]
        rw [h1, h2, add_zero]
      exact hsupp.comp_isClosedEmbedding hisom.isClosedEmbedding
    have hfderiv_eq : ∀ x₀, fderiv ℝ φ_y x₀ (EuclideanSpace.basisFun (Fin d) ℝ a) =
        fderiv ℝ φ (e.symm (x₀, y)) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a)) := by
      intro x₀
      have hcomp_deriv : HasFDerivAt φ_y ((fderiv ℝ φ (e.symm (x₀, y))).comp (insertParticleCLM i₀)) x₀ :=
        (hφ.differentiable (by simp) (e.symm (x₀, y))).hasFDerivAt.comp x₀ (hasFDerivAt_insertParticle i₀ y x₀)
      rw [hcomp_deriv.fderiv, ContinuousLinearMap.comp_apply]; congr 1
      ext ⟨k, b⟩
      simp only [insertParticleCLM, LinearMap.coe_toContinuousLinearMap', LinearMap.coe_mk, AddHom.coe_mk,
        WithLp.ofLp_toLp, EuclideanSpace.basisFun_apply]
      by_cases hk : k = i₀
      · subst hk; simp [PiLp.single_apply, Prod.mk.injEq]
      · simp [hk, PiLp.single_apply, Prod.mk.injEq]
    let c_y : ℂ := ∏ j : Fin n, (f (i₀.succAbove j)).value (projParticle j y)
    have hprod_other : ∀ x₀, ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm (x₀, y))) = c_y := by
      intro x₀
      refine (Finset.prod_bij (fun (j : Fin n) _ => i₀.succAbove j) ?_ ?_ ?_ ?_).symm
      · intro j _; exact Finset.mem_erase.mpr ⟨Fin.succAbove_ne i₀ j, Finset.mem_univ _⟩
      · intro j₁ _ j₂ _ h; exact Fin.succAbove_right_injective h
      · intro i hi
        obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq (Finset.ne_of_mem_erase hi)
        exact ⟨j, Finset.mem_univ j, rfl⟩
      · intro j _; rw [projParticle_splitParticleEquiv_symm_succAbove]
    have hprod_all : ∀ x₀, ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm (x₀, y))) =
        (f i₀).value x₀ * c_y := by
      intro x₀
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀),
        projParticle_splitParticleEquiv_symm_self, hprod_other x₀]
    have h1 : (∫ x₀, (fderiv ℝ φ (e.symm (x₀, y)) (EuclideanSpace.basisFun (Fin (n + 1) × Fin d) ℝ (i₀, a))) •
        ∏ i : Fin (n + 1), (f i).value (projParticle i (e.symm (x₀, y)))) =
        (∫ x₀, (fderiv ℝ φ_y x₀ (EuclideanSpace.basisFun (Fin d) ℝ a)) • (f i₀).value x₀) * c_y := by
      rw [← integral_mul_const]; congr 1; ext x₀; rw [hprod_all x₀, ← hfderiv_eq x₀, smul_mul_assoc]
    have h2 : (∫ x₀, φ (e.symm (x₀, y)) •
        ((f i₀).gradient a (projParticle i₀ (e.symm (x₀, y))) *
          ∏ i ∈ Finset.univ.erase i₀, (f i).value (projParticle i (e.symm (x₀, y))))) =
        (∫ x₀, φ_y x₀ • (f i₀).gradient a x₀) * c_y := by
      rw [← integral_mul_const]; congr 1; ext x₀; rw [projParticle_splitParticleEquiv_symm_self, hprod_other x₀, smul_mul_assoc]
    dsimp only
    rw [h1, h2, hf i₀ a φ_y hφy_smooth hφy_supp, neg_mul]

end ProductMeasure

section SlaterCondon

private lemma integral_ofReal_eq {α : Type*} [MeasurableSpace α] {μ : Measure α}
    (f : α → ℝ) (hf : Integrable f μ) :
    (∫ x, (f x : ℂ) ∂μ) = ((∫ x, f x ∂μ : ℝ) : ℂ) :=
  Complex.ofRealCLM.integral_comp_comm hf

private lemma integral_star_tensorProd {N d : ℕ}
    (f g : Fin N → Space (Fin d) → ℂ) :
    (∫ x : Space (Fin N × Fin d),
        star (∏ i : Fin N, f i (projParticle i x)) * ∏ i : Fin N, g i (projParticle i x)) =
      ∏ i : Fin N, ∫ z : Space (Fin d), star (f i z) * g i z := by
  have hmp := volume_preserving_spaceProdEquiv N d
  have hrew : ∀ x : Space (Fin N × Fin d),
      star (∏ i : Fin N, f i (projParticle i x)) * ∏ i : Fin N, g i (projParticle i x) =
      ∏ i : Fin N, (star (f i (spaceProdEquiv N d x i)) * g i (spaceProdEquiv N d x i)) := by
    intro x
    rw [star_prod, ← Finset.prod_mul_distrib]
    rfl
  simp_rw [hrew]
  rw [hmp.integral_comp (spaceProdEquiv N d).measurableEmbedding
    (fun h : Fin N → Space (Fin d) => ∏ i : Fin N, (star (f i (h i)) * g i (h i)))]
  exact integral_fintype_prod_eq_prod (fun i z => star (f i z) * g i z)

private lemma sum_spin_integral_tensorProd {N d q : ℕ}
    (φ ψ : Fin N → Fin q → H1 (Fin d) ℂ) :
    (∑ s : Fin N → Fin q, ∫ x : Space (Fin N × Fin d),
        star ((h1TensorProd (fun i => φ i (s i))).value x) *
          (h1TensorProd (fun i => ψ i (s i))).value x) =
      ∏ i : Fin N, orbitalInner (φ i) (ψ i) := by
  have hterm : ∀ s : Fin N → Fin q,
      (∫ x : Space (Fin N × Fin d),
        star ((h1TensorProd (fun i => φ i (s i))).value x) *
          (h1TensorProd (fun i => ψ i (s i))).value x) =
      ∏ i : Fin N, ∫ z : Space (Fin d), star ((φ i (s i)).value z) * (ψ i (s i)).value z :=
    fun s => integral_star_tensorProd (fun i => (φ i (s i)).value) (fun i => (ψ i (s i)).value)
  simp_rw [hterm]
  rw [← Fintype.prod_sum (fun i (s0 : Fin q) => ∫ z : Space (Fin d), star ((φ i s0).value z) * (ψ i s0).value z)]
  rfl

/-- Slater determinant of `N` orbitals `φ : Fin N → Fin q → H1 (Fin d) ℂ`. -/
def slaterDet {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) : Wavefunction d q N :=
  fun s =>
    h1Smul (((Real.sqrt (Nat.factorial N : ℝ) : ℂ))⁻¹)
      (h1FinsetSum Finset.univ fun σ : Equiv.Perm (Fin N) =>
        h1Smul ((σ.sign : ℤ) : ℂ) (h1TensorProd fun i => φ (σ i) (s i)))

lemma slaterDet_isTrueH1 {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ)
    (hφ : ∀ i s, PC005584Aux.Harriman.IsTrueH1 (φ i s)) (s : Fin N → Fin q) :
    PC005584Aux.Harriman.IsTrueH1 (slaterDet φ s) :=
  h1Smul_isTrueH1 _ (h1FinsetSum_isTrueH1 Finset.univ _ fun σ _ =>
    h1Smul_isTrueH1 _ (h1TensorProd_isTrueH1 _ fun i => hφ (σ i) (s i)))

lemma slaterDet_antisymmetric {d q N : ℕ} (φ : Fin N → Fin q → H1 (Fin d) ℂ) :
    Antisymmetric (slaterDet φ) := by
  intro τ s
  refine Filter.Eventually.of_forall fun x => ?_
  simp only [slaterDet, h1Smul, h1FinsetSum, h1TensorProd, projParticle, Function.comp_apply]
  rw [mul_left_comm ((τ.sign : ℤ) : ℂ)]
  congr 1
  rw [Finset.mul_sum]
  refine Fintype.sum_equiv (Equiv.mulRight τ⁻¹) _ _ fun σ => ?_
  have hprod : (∏ i : Fin N, (φ (σ i) (s (τ i))).value
        (WithLp.toLp 2 fun a => (WithLp.toLp 2 fun p : Fin N × Fin d => x (τ p.1, p.2)) (i, a))) =
      ∏ j : Fin N, (φ ((σ * τ⁻¹) j) (s j)).value (WithLp.toLp 2 fun a => x (j, a)) := by
    refine Fintype.prod_equiv τ _ _ fun i => ?_
    simp [Equiv.Perm.mul_apply]
  have hsign : ((σ.sign : ℤ) : ℂ) = ((τ.sign : ℤ) : ℂ) * (((σ * τ⁻¹).sign : ℤ) : ℂ) := by
    have h1 : σ.sign = τ.sign * (σ * τ⁻¹).sign := by
      rw [map_mul, map_inv, mul_comm (σ.sign), ← mul_assoc, mul_inv_cancel, one_mul]
    have h2 : (σ.sign : ℤ) = (τ.sign : ℤ) * ((σ * τ⁻¹).sign : ℤ) := by
      rw [h1, Units.val_mul]
    exact_mod_cast h2
  rw [hprod, hsign, mul_assoc]
  rfl

private lemma card_inter_ge_of_agree_erase {n M : ℕ}
    {S1 S2 : Finset (Fin M)} (h1 : S1.card = n + 1) (h2 : S2.card = n + 1)
    {i₀ : Fin (n + 1)} {σ τ : Equiv.Perm (Fin (n + 1))}
    (hagree : ∀ j : Fin (n + 1), j ≠ i₀ →
      S1.orderEmbOfFin h1 (σ j) = S2.orderEmbOfFin h2 (τ j)) :
    n ≤ (S1 ∩ S2).card := by
  let e1 := S1.orderEmbOfFin h1
  let e2 := S2.orderEmbOfFin h2
  let img : Finset (Fin M) := (Finset.univ.erase i₀).image (fun j => e1 (σ j))
  have himg_sub : img ⊆ S1 ∩ S2 := by
    intro k hk
    obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hk
    rw [Finset.mem_inter]
    refine ⟨Finset.orderEmbOfFin_mem S1 h1 (σ j), ?_⟩
    rw [hagree j (Finset.ne_of_mem_erase hj)]
    exact Finset.orderEmbOfFin_mem S2 h2 (τ j)
  have himg_card : img.card = n := by
    dsimp only [img]
    rw [Finset.card_image_of_injective _ (fun a b h => σ.injective (e1.injective h))]
    rw [Finset.card_erase_of_mem (Finset.mem_univ i₀), Finset.card_univ, Fintype.card_fin]
    omega
  exact himg_card ▸ Finset.card_le_card himg_sub

private lemma perm_eq_of_agree_erase {n : ℕ} {i₀ : Fin (n + 1)}
    {σ τ : Equiv.Perm (Fin (n + 1))}
    (hagree : ∀ j : Fin (n + 1), j ≠ i₀ → σ j = τ j) : σ = τ := by
  ext j
  by_cases hj : j = i₀
  · subst hj
    have hset : (Finset.univ.erase j).image σ = (Finset.univ.erase j).image τ :=
      Finset.image_congr fun k hk => hagree k (Finset.ne_of_mem_erase hk)
    have hnot1 : σ j ∉ (Finset.univ.erase j).image σ := by
      simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
      rintro ⟨k, hk, hEq⟩
      exact hk (σ.injective hEq)
    have hnot2 : τ j ∉ (Finset.univ.erase j).image τ := by
      simp only [Finset.mem_image, Finset.mem_erase, Finset.mem_univ, and_true]
      rintro ⟨k, hk, hEq⟩
      exact hk (τ.injective hEq)
    rw [hset] at hnot1
    have hcard : ((Finset.univ.erase j).image τ).card = n := by
      rw [Finset.card_image_of_injective _ τ.injective,
        Finset.card_erase_of_mem (Finset.mem_univ j), Finset.card_univ, Fintype.card_fin]
      omega
    have hdiff_card : (Finset.univ \ (Finset.univ.erase j).image τ).card = 1 := by
      rw [Finset.card_sdiff, Finset.inter_univ, Finset.card_univ, Fintype.card_fin, hcard]
      omega
    obtain ⟨a, ha⟩ := Finset.card_eq_one.mp hdiff_card
    have h1 : σ j ∈ ({a} : Finset (Fin (n + 1))) := ha ▸ Finset.mem_sdiff.mpr ⟨Finset.mem_univ _, hnot1⟩
    have h2 : τ j ∈ ({a} : Finset (Fin (n + 1))) := ha ▸ Finset.mem_sdiff.mpr ⟨Finset.mem_univ _, hnot2⟩
    rw [Finset.mem_singleton] at h1 h2
    exact congr_arg Fin.val (h1.trans h2.symm)
  · exact congr_arg Fin.val (hagree j hj)

private lemma sum_perm_eval_eq {n : ℕ} (i₀ : Fin (n + 1)) (f : Fin (n + 1) → ℂ) :
    (∑ σ : Equiv.Perm (Fin (n + 1)), f (σ i₀)) =
      (Nat.factorial n : ℂ) * ∑ k : Fin (n + 1), f k := by
  have h0 : (∑ σ : Equiv.Perm (Fin (n + 1)), f (σ i₀)) =
      ∑ σ : Equiv.Perm (Fin (n + 1)), f (σ 0) := by
    refine Fintype.sum_equiv (Equiv.mulRight (Equiv.swap 0 i₀)) _ _ fun σ => ?_
    simp [Equiv.Perm.mul_apply]
  rw [h0, ← Equiv.sum_comp Equiv.Perm.decomposeFin.symm, Fintype.sum_prod_type]
  simp_rw [Equiv.Perm.decomposeFin_symm_apply_zero, Finset.sum_const, Finset.card_univ,
    Fintype.card_perm, Fintype.card_fin, nsmul_eq_mul, ← Finset.mul_sum]

private lemma slaterDet_inner_eq {d q N M : ℕ}
    (χ : Fin M → Fin q → H1 (Fin d) ℂ)
    (horth : ∀ i j, orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    {S1 S2 : Finset (Fin M)} (h1 : S1.card = N) (h2 : S2.card = N) :
    (∑ s : Fin N → Fin q, ∫ x : Space (Fin N × Fin d),
        star ((slaterDet (fun i => χ (S1.orderEmbOfFin h1 i)) s).value x) *
          (slaterDet (fun i => χ (S2.orderEmbOfFin h2 i)) s).value x) =
      if S1 = S2 then 1 else 0 := by
  let e1 := S1.orderEmbOfFin h1
  let e2 := S2.orderEmbOfFin h2
  have hfact_pos : (0 : ℝ) < (Nat.factorial N : ℝ) := by positivity
  have hsqrt_sq : (Real.sqrt (Nat.factorial N : ℝ) : ℂ)⁻¹ * (Real.sqrt (Nat.factorial N : ℝ) : ℂ)⁻¹ =
      ((Nat.factorial N : ℝ) : ℂ)⁻¹ := by
    rw [← mul_inv]; congr 1
    exact_mod_cast Real.mul_self_sqrt (le_of_lt hfact_pos)
  have hexpand : ∀ s : Fin N → Fin q,
      (∫ x : Space (Fin N × Fin d),
        star ((slaterDet (fun i => χ (e1 i)) s).value x) *
          (slaterDet (fun i => χ (e2 i)) s).value x) =
      ((Nat.factorial N : ℝ) : ℂ)⁻¹ *
        ∑ σ : Equiv.Perm (Fin N), ∑ τ : Equiv.Perm (Fin N),
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            ∫ x : Space (Fin N × Fin d),
              star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
                (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x := by
    intro s
    have hmem_t : ∀ (k : Fin N → Fin M),
        MemLp (h1TensorProd (fun i => χ (k i) (s i))).value 2 volume :=
      fun k => (h1TensorProd (fun i => χ (k i) (s i))).value_memLp
    have hrew : (fun x : Space (Fin N × Fin d) =>
        star ((slaterDet (fun i => χ (e1 i)) s).value x) *
          (slaterDet (fun i => χ (e2 i)) s).value x) =
        fun x => ((Nat.factorial N : ℝ) : ℂ)⁻¹ *
          ∑ σ : Equiv.Perm (Fin N), ∑ τ : Equiv.Perm (Fin N),
            (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
              (star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
                (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x) := by
      ext x
      simp only [slaterDet, h1Smul, h1FinsetSum, star_mul', star_inv₀, star_sum]
      have hstar_sqrt : star (Real.sqrt (Nat.factorial N : ℝ) : ℂ) = (Real.sqrt (Nat.factorial N : ℝ) : ℂ) := by simp
      have hstar_sign : ∀ σ : Equiv.Perm (Fin N), star ((σ.sign : ℤ) : ℂ) = ((σ.sign : ℤ) : ℂ) := fun _ => by simp
      rw [hstar_sqrt]; simp_rw [hstar_sign]
      trans (((Real.sqrt (Nat.factorial N : ℝ) : ℂ)⁻¹ * (Real.sqrt (Nat.factorial N : ℝ) : ℂ)⁻¹) *
        ((∑ σ : Equiv.Perm (Fin N), ((σ.sign : ℤ) : ℂ) *
            star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x)) *
          ∑ τ : Equiv.Perm (Fin N), ((τ.sign : ℤ) : ℂ) *
            (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x))
      · ring
      · rw [hsqrt_sq]
        congr 1
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun σ _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun τ _ => by ring
    rw [hrew, integral_const_mul]
    congr 1
    have hint_pair : ∀ σ τ : Equiv.Perm (Fin N),
        Integrable (fun x => (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          (star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
            (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x)) volume :=
      fun σ τ => ((hmem_t (e1 ∘ σ)).star.integrable_mul (hmem_t (e2 ∘ τ))).const_mul _
    rw [integral_finset_sum _ fun σ _ => integrable_finset_sum _ fun τ _ => hint_pair σ τ]
    refine Finset.sum_congr rfl fun σ _ => ?_
    rw [integral_finset_sum _ fun τ _ => hint_pair σ τ]
    refine Finset.sum_congr rfl fun τ _ => integral_const_mul _ _
  rw [Finset.sum_congr rfl fun s _ => hexpand s]
  rw [← Finset.mul_sum, Finset.sum_comm]
  have hcomm2 :
      (∑ σ : Equiv.Perm (Fin N), ∑ s : Fin N → Fin q, ∑ τ : Equiv.Perm (Fin N),
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          ∫ x : Space (Fin N × Fin d),
            star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
              (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x) =
      ∑ σ : Equiv.Perm (Fin N), ∑ τ : Equiv.Perm (Fin N), ∑ s : Fin N → Fin q,
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          ∫ x : Space (Fin N × Fin d),
            star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
              (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x :=
    Finset.sum_congr rfl fun _ _ => Finset.sum_comm
  rw [hcomm2]
  have hsum_spin : ∀ σ τ : Equiv.Perm (Fin N),
      (∑ s : Fin N → Fin q,
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          ∫ x : Space (Fin N × Fin d),
            star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).value x) *
              (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).value x) =
      (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
        ∏ i : Fin N, (if e1 (σ i) = e2 (τ i) then (1 : ℂ) else 0) := by
    intro σ τ
    rw [← Finset.mul_sum, sum_spin_integral_tensorProd]
    congr 1
    exact Finset.prod_congr rfl fun i _ => horth _ _
  simp_rw [hsum_spin]
  by_cases hS : S1 = S2
  · subst hS
    rw [if_pos rfl]
    have he2 : e2 = e1 := rfl
    have hinner : ∀ σ : Equiv.Perm (Fin N),
        (∑ τ : Equiv.Perm (Fin N),
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            ∏ i : Fin N, (if e1 (σ i) = e2 (τ i) then (1 : ℂ) else 0)) = 1 := by
      intro σ
      rw [he2]
      rw [Finset.sum_eq_single σ]
      · simp only [↓reduceIte, Finset.prod_const_one, mul_one]
        have : (σ.sign : ℤ) * (σ.sign : ℤ) = 1 := by
          rcases Int.units_eq_one_or σ.sign with h | h <;> simp [h]
        exact_mod_cast this
      · intro τ _ hne
        have ⟨i, hi⟩ : ∃ i, σ i ≠ τ i := by
          by_contra hall; push Not at hall; exact hne (Equiv.ext hall).symm
        have hprod0 : (∏ j : Fin N, if e1 (σ j) = e1 (τ j) then (1 : ℂ) else 0) = 0 :=
          Finset.prod_eq_zero (Finset.mem_univ i) (if_neg (fun h => hi (e1.injective h)))
        rw [hprod0, mul_zero]
      · intro h; exact (h (Finset.mem_univ σ)).elim
    rw [Finset.sum_congr rfl fun σ _ => hinner σ]
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_perm, Fintype.card_fin, nsmul_eq_mul, mul_one]
    exact inv_mul_cancel₀ (by exact_mod_cast Nat.factorial_ne_zero N)
  · rw [if_neg hS]
    have hzero : ∀ σ τ : Equiv.Perm (Fin N),
        (∏ i : Fin N, if e1 (σ i) = e2 (τ i) then (1 : ℂ) else 0) = 0 := by
      intro σ τ
      by_contra hne
      have hall : ∀ i : Fin N, e1 (σ i) = e2 (τ i) := by
        intro i; by_contra hi
        exact hne (Finset.prod_eq_zero (Finset.mem_univ i) (if_neg hi))
      apply hS
      ext k
      constructor
      · intro hk
        have : k ∈ Set.range e1 := by rw [Finset.range_orderEmbOfFin]; exact hk
        obtain ⟨j, rfl⟩ := this
        have h1' := hall (σ⁻¹ j)
        simp at h1'
        rw [h1']; exact Finset.orderEmbOfFin_mem S2 h2 _
      · intro hk
        have : k ∈ Set.range e2 := by rw [Finset.range_orderEmbOfFin]; exact hk
        obtain ⟨j, rfl⟩ := this
        have h1' := hall (τ⁻¹ j)
        simp at h1'
        rw [← h1']; exact Finset.orderEmbOfFin_mem S1 h1 _
    simp [hzero]

private lemma slaterDet_density_cross {d q n M : ℕ}
    (χ : Fin M → Fin q → H1 (Fin d) ℂ)
    (horth : ∀ i j, orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    {S1 S2 : Finset (Fin M)} (h1 : S1.card = n + 1) (h2 : S2.card = n + 1)
    (hsep : S1 = S2 ∨ (S1 ∩ S2).card < n) :
    ∀ x : Space (Fin d),
      (∑ s : Fin (n + 1) → Fin q, ∫ y : Space (Fin n × Fin d),
        star ((slaterDet (fun i => χ (S1.orderEmbOfFin h1 i)) s).value
          (WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1))) *
        (slaterDet (fun i => χ (S2.orderEmbOfFin h2 i)) s).value
          (WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1))) =
      if S1 = S2 then
        (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ * ∑ k ∈ S1, ∑ s0 : Fin q,
          star ((χ k s0).value x) * (χ k s0).value x
      else 0 := by
  intro x
  let e1 := S1.orderEmbOfFin h1
  let e2 := S2.orderEmbOfFin h2
  have hfact_pos : (0 : ℝ) < (Nat.factorial (n + 1) : ℝ) := by positivity
  have hsqrt_sq : (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
      (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ =
      ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ := by
    rw [← mul_inv]; congr 1
    exact_mod_cast Real.mul_self_sqrt (le_of_lt hfact_pos)
  let pt (y : Space (Fin n × Fin d)) : Space (Fin (n + 1) × Fin d) :=
    WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1)
  have hpt_eq : ∀ y, pt y = (splitParticleEquiv n d 0).symm (x, y) := fun y =>
    (splitParticleEquiv_zero_symm n d x y).symm
  have htp_split : ∀ (k : Fin (n + 1) → Fin M) (s : Fin (n + 1) → Fin q) (y : Space (Fin n × Fin d)),
      (h1TensorProd (fun i => χ (k i) (s i))).value (pt y) =
        (χ (k 0) (s 0)).value x *
          (h1TensorProd (fun j : Fin n => χ (k j.succ) (s j.succ))).value y := by
    intro k s y
    simp only [h1TensorProd]
    rw [Fin.prod_univ_succ]
    congr 1
  have hexpand : ∀ s : Fin (n + 1) → Fin q,
      (∫ y : Space (Fin n × Fin d),
        star ((slaterDet (fun i => χ (e1 i)) s).value (pt y)) *
          (slaterDet (fun i => χ (e2 i)) s).value (pt y)) =
      ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
        ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)),
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x) *
            ∫ y : Space (Fin n × Fin d),
              star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
                (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y := by
    intro s
    have hrew : (fun y : Space (Fin n × Fin d) =>
        star ((slaterDet (fun i => χ (e1 i)) s).value (pt y)) *
          (slaterDet (fun i => χ (e2 i)) s).value (pt y)) =
        fun y => ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
          ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)),
            (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ) *
              (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x)) *
              (star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
                (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y) := by
      ext y
      simp only [slaterDet, h1Smul, h1FinsetSum, star_mul', star_inv₀, star_sum]
      have hstar_sqrt : star (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ) =
          (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ) := by simp
      have hstar_sign : ∀ σ : Equiv.Perm (Fin (n + 1)), star ((σ.sign : ℤ) : ℂ) = ((σ.sign : ℤ) : ℂ) := fun _ => by simp
      rw [hstar_sqrt]; simp_rw [hstar_sign, htp_split, star_mul']
      trans (((Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
          (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹) *
        ((∑ σ : Equiv.Perm (Fin (n + 1)), ((σ.sign : ℤ) : ℂ) *
            (star ((χ (e1 (σ 0)) (s 0)).value x) *
              star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y))) *
          ∑ τ : Equiv.Perm (Fin (n + 1)), ((τ.sign : ℤ) : ℂ) *
            ((χ (e2 (τ 0)) (s 0)).value x *
              (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y)))
      · ring
      · rw [hsqrt_sq]
        congr 1
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun σ _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun τ _ => by ring
    rw [hrew, integral_const_mul]
    congr 1
    have hint_pair : ∀ (σ τ : Equiv.Perm (Fin (n + 1))),
        Integrable (fun y : Space (Fin n × Fin d) =>
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ) *
            (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x)) *
            (star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
              (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y)) volume := fun σ τ =>
      ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value_memLp.star.integrable_mul
        (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value_memLp).const_mul _
    rw [integral_finset_sum _ fun σ _ => integrable_finset_sum _ fun τ _ => hint_pair σ τ]
    refine Finset.sum_congr rfl fun σ _ => ?_
    rw [integral_finset_sum _ fun τ _ => hint_pair σ τ]
    refine Finset.sum_congr rfl fun τ _ => ?_
    rw [integral_const_mul, mul_assoc]
  rw [Finset.sum_congr rfl fun s _ => hexpand s]
  rw [← Finset.mul_sum, Finset.sum_comm]
  have hcomm2 :
      (∑ σ : Equiv.Perm (Fin (n + 1)), ∑ s : Fin (n + 1) → Fin q, ∑ τ : Equiv.Perm (Fin (n + 1)),
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x) *
          ∫ y : Space (Fin n × Fin d),
            star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
              (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y) =
      ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)), ∑ s : Fin (n + 1) → Fin q,
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x) *
          ∫ y : Space (Fin n × Fin d),
            star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
              (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y :=
    Finset.sum_congr rfl fun _ _ => Finset.sum_comm
  rw [hcomm2]
  let eSpin : Fin q × (Fin n → Fin q) ≃ (Fin (n + 1) → Fin q) :=
    Fin.insertNthEquiv (fun _ => Fin q) 0
  have hsum_spin : ∀ σ τ : Equiv.Perm (Fin (n + 1)),
      (∑ s : Fin (n + 1) → Fin q,
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          (star ((χ (e1 (σ 0)) (s 0)).value x) * (χ (e2 (τ 0)) (s 0)).value x) *
          ∫ y : Space (Fin n × Fin d),
            star ((h1TensorProd (fun j : Fin n => χ (e1 (σ j.succ)) (s j.succ))).value y) *
              (h1TensorProd (fun j : Fin n => χ (e2 (τ j.succ)) (s j.succ))).value y) =
      (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
        (∑ s0 : Fin q, star ((χ (e1 (σ 0)) s0).value x) * (χ (e2 (τ 0)) s0).value x) *
        ∏ j : Fin n, (if e1 (σ j.succ) = e2 (τ j.succ) then (1 : ℂ) else 0) := by
    intro σ τ
    rw [← Equiv.sum_comp eSpin, Fintype.sum_prod_type]
    have heSpin_zero : ∀ (s0 : Fin q) (s' : Fin n → Fin q), eSpin (s0, s') 0 = s0 := fun s0 s' => by simp [eSpin]
    have heSpin_succ : ∀ (s0 : Fin q) (s' : Fin n → Fin q) (j : Fin n),
        eSpin (s0, s') j.succ = s' j := fun s0 s' j => by
      change Fin.insertNth (α := fun _ => Fin q) 0 s0 s' (Fin.succAbove 0 j) = s' j
      simp
    simp_rw [heSpin_zero, heSpin_succ, ← Finset.mul_sum]
    rw [← Finset.sum_mul, ← Finset.mul_sum]
    congr 1
    rw [sum_spin_integral_tensorProd]
    exact Finset.prod_congr rfl fun j _ => horth _ _
  simp_rw [hsum_spin]
  rcases hsep with rfl | hlt
  · rw [if_pos rfl]
    have he2 : e2 = e1 := rfl
    have hinner : ∀ σ : Equiv.Perm (Fin (n + 1)),
        (∑ τ : Equiv.Perm (Fin (n + 1)),
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            (∑ s0 : Fin q, star ((χ (e1 (σ 0)) s0).value x) * (χ (e2 (τ 0)) s0).value x) *
            ∏ j : Fin n, (if e1 (σ j.succ) = e2 (τ j.succ) then (1 : ℂ) else 0)) =
        ∑ s0 : Fin q, star ((χ (e1 (σ 0)) s0).value x) * (χ (e1 (σ 0)) s0).value x := by
      intro σ
      rw [he2]
      rw [Finset.sum_eq_single σ]
      · simp only [↓reduceIte, Finset.prod_const_one, mul_one]
        have hsq : ((σ.sign : ℤ) : ℂ) * ((σ.sign : ℤ) : ℂ) = 1 := by
          have : (σ.sign : ℤ) * (σ.sign : ℤ) = 1 := by
            rcases Int.units_eq_one_or σ.sign with h | h <;> simp [h]
          exact_mod_cast this
        rw [hsq, one_mul]
      · intro τ _ hne
        have hnot : ¬ ∀ j : Fin n, e1 (σ j.succ) = e1 (τ j.succ) := by
          intro hall; apply hne; symm
          apply perm_eq_of_agree_erase (i₀ := 0)
          intro k hk
          obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq hk
          simpa [Fin.succAbove_zero] using e1.injective (hall j)
        push Not at hnot
        obtain ⟨j, hj⟩ := hnot
        have hprod0 : (∏ i : Fin n, if e1 (σ i.succ) = e1 (τ i.succ) then (1 : ℂ) else 0) = 0 :=
          Finset.prod_eq_zero (Finset.mem_univ j) (if_neg hj)
        rw [hprod0, mul_zero]
      · intro h; exact (h (Finset.mem_univ σ)).elim
    rw [Finset.sum_congr rfl fun σ _ => hinner σ]
    rw [sum_perm_eval_eq (0 : Fin (n + 1)) (fun i => ∑ s0 : Fin q, star ((χ (e1 i) s0).value x) * (χ (e1 i) s0).value x)]
    rw [← mul_assoc]
    have hratio : ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ * (Nat.factorial n : ℂ) =
        (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ := by
      have hne : (Nat.factorial n : ℂ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
      have hne1 : ((n + 1 : ℕ) : ℂ) ≠ 0 := by exact_mod_cast Nat.succ_ne_zero n
      rw [Nat.factorial_succ]; push_cast
      field_simp [hne, hne1]
    rw [hratio]
    congr 1
    rw [← Finset.sum_image (f := fun k => ∑ s0 : Fin q, star ((χ k s0).value x) * (χ k s0).value x)
      (g := e1) (fun a _ b _ h => e1.injective h)]
    congr 1
    ext k
    simp only [Finset.mem_image, Finset.mem_univ, true_and]
    constructor
    · rintro ⟨i, rfl⟩; exact Finset.orderEmbOfFin_mem S1 h1 i
    · intro hk
      have : k ∈ Set.range e1 := by rw [Finset.range_orderEmbOfFin]; exact hk
      exact this
  · have hne : S1 ≠ S2 := by
      intro h; subst h; rw [Finset.inter_self, h1] at hlt; omega
    rw [if_neg hne]
    have hzero : ∀ σ τ : Equiv.Perm (Fin (n + 1)),
        (∏ j : Fin n, if e1 (σ j.succ) = e2 (τ j.succ) then (1 : ℂ) else 0) = 0 := by
      intro σ τ
      by_contra hprod_ne
      have hall : ∀ j : Fin n, e1 (σ j.succ) = e2 (τ j.succ) := by
        intro j; by_contra hj
        exact hprod_ne (Finset.prod_eq_zero (Finset.mem_univ j) (if_neg hj))
      have hge := card_inter_ge_of_agree_erase h1 h2 (i₀ := 0) (σ := σ) (τ := τ) fun k hk => by
        obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq hk
        simpa [Fin.succAbove_zero] using hall j
      omega
    simp [hzero]

private lemma slaterDet_grad_cross {d q n M : ℕ}
    (χ : Fin M → Fin q → H1 (Fin d) ℂ)
    (horth : ∀ i j, orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    {S1 S2 : Finset (Fin M)} (h1 : S1.card = n + 1) (h2 : S2.card = n + 1)
    (hsep : S1 = S2 ∨ (S1 ∩ S2).card < n) :
    (∑ s : Fin (n + 1) → Fin q, ∑ p : Fin (n + 1) × Fin d, ∫ x : Space (Fin (n + 1) × Fin d),
        star ((slaterDet (fun i => χ (S1.orderEmbOfFin h1 i)) s).gradient p x) *
          (slaterDet (fun i => χ (S2.orderEmbOfFin h2 i)) s).gradient p x) =
      if S1 = S2 then
        ((∑ k ∈ S1, ∑ s0 : Fin q, gradientEnergy (χ k s0) : ℝ) : ℂ)
      else 0 := by
  let e1 := S1.orderEmbOfFin h1
  let e2 := S2.orderEmbOfFin h2
  have hfact_pos : (0 : ℝ) < (Nat.factorial (n + 1) : ℝ) := by positivity
  have hsqrt_sq : (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
      (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ =
      ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ := by
    rw [← mul_inv]; congr 1
    exact_mod_cast Real.mul_self_sqrt (le_of_lt hfact_pos)
  have hterm_p : ∀ (i₀ : Fin (n + 1)) (a : Fin d),
      (∑ s : Fin (n + 1) → Fin q, ∫ x : Space (Fin (n + 1) × Fin d),
        star ((slaterDet (fun i => χ (e1 i)) s).gradient (i₀, a) x) *
          (slaterDet (fun i => χ (e2 i)) s).gradient (i₀, a) x) =
      if S1 = S2 then
        (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ *
          ∑ k ∈ S1, ∑ s0 : Fin q,
            ∫ z : Space (Fin d), star ((χ k s0).gradient a z) * (χ k s0).gradient a z
      else 0 := by
    intro i₀ a
    have hexpand : ∀ s : Fin (n + 1) → Fin q,
        (∫ x : Space (Fin (n + 1) × Fin d),
          star ((slaterDet (fun i => χ (e1 i)) s).gradient (i₀, a) x) *
            (slaterDet (fun i => χ (e2 i)) s).gradient (i₀, a) x) =
        ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
          ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)),
            (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
              ((∫ z : Space (Fin d), star ((χ (e1 (σ i₀)) (s i₀)).gradient a z) *
                  (χ (e2 (τ i₀)) (s i₀)).gradient a z) *
                ∏ j ∈ Finset.univ.erase i₀,
                  ∫ z : Space (Fin d), star ((χ (e1 (σ j)) (s j)).value z) * (χ (e2 (τ j)) (s j)).value z) := by
      intro s
      have hgrad_tp : ∀ (k : Fin (n + 1) → Fin M) (x : Space (Fin (n + 1) × Fin d)),
          (h1TensorProd (fun i => χ (k i) (s i))).gradient (i₀, a) x =
            ∏ i : Fin (n + 1), (if i = i₀ then (χ (k i₀) (s i₀)).gradient a else (χ (k i) (s i)).value)
              (projParticle i x) := by
        intro k x
        simp only [h1TensorProd]
        rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀), if_pos rfl]
        congr 1; exact Finset.prod_congr rfl fun j hj => by rw [if_neg (Finset.ne_of_mem_erase hj)]
      have hrew : (fun x : Space (Fin (n + 1) × Fin d) =>
          star ((slaterDet (fun i => χ (e1 i)) s).gradient (i₀, a) x) *
            (slaterDet (fun i => χ (e2 i)) s).gradient (i₀, a) x) =
          fun x => ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
            ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)),
              (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
                (star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).gradient (i₀, a) x) *
                  (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).gradient (i₀, a) x) := by
        ext x
        simp only [slaterDet, h1Smul, h1FinsetSum, star_mul', star_inv₀, star_sum]
        have hstar_sqrt : star (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ) =
            (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ) := by simp
        have hstar_sign : ∀ σ : Equiv.Perm (Fin (n + 1)), star ((σ.sign : ℤ) : ℂ) = ((σ.sign : ℤ) : ℂ) := fun _ => by simp
        rw [hstar_sqrt]; simp_rw [hstar_sign]
        trans (((Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ *
            (Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹) *
          ((∑ σ : Equiv.Perm (Fin (n + 1)), ((σ.sign : ℤ) : ℂ) *
              star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).gradient (i₀, a) x)) *
            ∑ τ : Equiv.Perm (Fin (n + 1)), ((τ.sign : ℤ) : ℂ) *
              (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).gradient (i₀, a) x))
        · ring
        · rw [hsqrt_sq]
          congr 1
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun σ _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun τ _ => by ring
      rw [hrew, integral_const_mul]
      congr 1
      have hint_pair : ∀ σ τ : Equiv.Perm (Fin (n + 1)),
          Integrable (fun x => (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            (star ((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).gradient (i₀, a) x) *
              (h1TensorProd (fun i => χ (e2 (τ i)) (s i))).gradient (i₀, a) x)) volume := fun σ τ =>
        (((h1TensorProd (fun i => χ (e1 (σ i)) (s i))).gradient_memLp (i₀, a)).star.integrable_mul
          ((h1TensorProd (fun i => χ (e2 (τ i)) (s i))).gradient_memLp (i₀, a))).const_mul _
      rw [integral_finset_sum _ fun σ _ => integrable_finset_sum _ fun τ _ => hint_pair σ τ]
      refine Finset.sum_congr rfl fun σ _ => ?_
      rw [integral_finset_sum _ fun τ _ => hint_pair σ τ]
      refine Finset.sum_congr rfl fun τ _ => ?_
      rw [integral_const_mul]
      congr 1
      simp_rw [hgrad_tp]
      rw [integral_star_tensorProd]
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀), if_pos rfl, if_pos rfl]
      congr 1
      refine Finset.prod_congr rfl fun j hj => ?_
      rw [if_neg (Finset.ne_of_mem_erase hj), if_neg (Finset.ne_of_mem_erase hj)]
    simp_rw [hexpand]
    rw [← Finset.mul_sum, Finset.sum_comm]
    have hcomm2 :
        (∑ σ : Equiv.Perm (Fin (n + 1)), ∑ s : Fin (n + 1) → Fin q, ∑ τ : Equiv.Perm (Fin (n + 1)),
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            ((∫ z : Space (Fin d), star ((χ (e1 (σ i₀)) (s i₀)).gradient a z) *
                (χ (e2 (τ i₀)) (s i₀)).gradient a z) *
              ∏ j ∈ Finset.univ.erase i₀,
                ∫ z : Space (Fin d), star ((χ (e1 (σ j)) (s j)).value z) * (χ (e2 (τ j)) (s j)).value z)) =
        ∑ σ : Equiv.Perm (Fin (n + 1)), ∑ τ : Equiv.Perm (Fin (n + 1)), ∑ s : Fin (n + 1) → Fin q,
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            ((∫ z : Space (Fin d), star ((χ (e1 (σ i₀)) (s i₀)).gradient a z) *
                (χ (e2 (τ i₀)) (s i₀)).gradient a z) *
              ∏ j ∈ Finset.univ.erase i₀,
                ∫ z : Space (Fin d), star ((χ (e1 (σ j)) (s j)).value z) * (χ (e2 (τ j)) (s j)).value z) :=
      Finset.sum_congr rfl fun _ _ => Finset.sum_comm
    rw [hcomm2]
    let eSpin : Fin q × (Fin n → Fin q) ≃ (Fin (n + 1) → Fin q) :=
      Fin.insertNthEquiv (fun _ => Fin q) i₀
    have hsum_spin : ∀ σ τ : Equiv.Perm (Fin (n + 1)),
        (∑ s : Fin (n + 1) → Fin q,
          (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
            ((∫ z : Space (Fin d), star ((χ (e1 (σ i₀)) (s i₀)).gradient a z) *
                (χ (e2 (τ i₀)) (s i₀)).gradient a z) *
              ∏ j ∈ Finset.univ.erase i₀,
                ∫ z : Space (Fin d), star ((χ (e1 (σ j)) (s j)).value z) * (χ (e2 (τ j)) (s j)).value z)) =
        (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
          (∑ s0 : Fin q, ∫ z : Space (Fin d),
            star ((χ (e1 (σ i₀)) s0).gradient a z) * (χ (e2 (τ i₀)) s0).gradient a z) *
          ∏ j : Fin n, (if e1 (σ (i₀.succAbove j)) = e2 (τ (i₀.succAbove j)) then (1 : ℂ) else 0) := by
      intro σ τ
      rw [← Equiv.sum_comp eSpin, Fintype.sum_prod_type]
      have hprod_erase : ∀ (s0 : Fin q) (s' : Fin n → Fin q),
          (∏ j ∈ Finset.univ.erase i₀,
            ∫ z : Space (Fin d),
              star ((χ (e1 (σ j)) (eSpin (s0, s') j)).value z) *
                (χ (e2 (τ j)) (eSpin (s0, s') j)).value z) =
          ∏ j : Fin n,
            ∫ z : Space (Fin d),
              star ((χ (e1 (σ (i₀.succAbove j))) (s' j)).value z) *
                (χ (e2 (τ (i₀.succAbove j))) (s' j)).value z := by
        intro s0 s'
        refine (Finset.prod_bij (fun (j : Fin n) _ => i₀.succAbove j) ?_ ?_ ?_ ?_).symm
        · intro j _; exact Finset.mem_erase.mpr ⟨Fin.succAbove_ne i₀ j, Finset.mem_univ _⟩
        · intro j₁ _ j₂ _ h; exact Fin.succAbove_right_injective h
        · intro k hk
          obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq (Finset.ne_of_mem_erase hk)
          exact ⟨j, Finset.mem_univ j, rfl⟩
        · intro j _
          have hs' : eSpin (s0, s') (i₀.succAbove j) = s' j := by
            change Fin.insertNth (α := fun _ => Fin q) i₀ s0 s' (i₀.succAbove j) = s' j; simp
          rw [hs']
      have hs0 : ∀ (s0 : Fin q) (s' : Fin n → Fin q), eSpin (s0, s') i₀ = s0 := fun s0 s' => by simp [eSpin]
      simp_rw [hs0, hprod_erase, ← Finset.mul_sum]
      rw [← Finset.sum_mul, ← mul_assoc]
      congr 1
      rw [← Fintype.prod_sum (fun j (sj : Fin q) =>
        ∫ z : Space (Fin d), star ((χ (e1 (σ (i₀.succAbove j))) sj).value z) *
          (χ (e2 (τ (i₀.succAbove j))) sj).value z)]
      exact Finset.prod_congr rfl fun j _ => horth _ _
    simp_rw [hsum_spin]
    rcases hsep with rfl | hlt
    · rw [if_pos rfl]
      have he2 : e2 = e1 := rfl
      have hinner : ∀ σ : Equiv.Perm (Fin (n + 1)),
          (∑ τ : Equiv.Perm (Fin (n + 1)),
            (((σ.sign : ℤ) : ℂ) * ((τ.sign : ℤ) : ℂ)) *
              (∑ s0 : Fin q, ∫ z : Space (Fin d),
                star ((χ (e1 (σ i₀)) s0).gradient a z) * (χ (e2 (τ i₀)) s0).gradient a z) *
              ∏ j : Fin n, (if e1 (σ (i₀.succAbove j)) = e2 (τ (i₀.succAbove j)) then (1 : ℂ) else 0)) =
          ∑ s0 : Fin q, ∫ z : Space (Fin d),
            star ((χ (e1 (σ i₀)) s0).gradient a z) * (χ (e1 (σ i₀)) s0).gradient a z := by
        intro σ
        rw [he2]
        rw [Finset.sum_eq_single σ]
        · simp only [↓reduceIte, Finset.prod_const_one, mul_one]
          have hsq : ((σ.sign : ℤ) : ℂ) * ((σ.sign : ℤ) : ℂ) = 1 := by
            have : (σ.sign : ℤ) * (σ.sign : ℤ) = 1 := by
              rcases Int.units_eq_one_or σ.sign with h | h <;> simp [h]
            exact_mod_cast this
          rw [hsq, one_mul]
        · intro τ _ hne
          have hnot : ¬ ∀ j : Fin n, e1 (σ (i₀.succAbove j)) = e1 (τ (i₀.succAbove j)) := by
            intro hall; apply hne; symm
            apply perm_eq_of_agree_erase (i₀ := i₀)
            intro k hk
            obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq hk
            exact e1.injective (hall j)
          push Not at hnot
          obtain ⟨j, hj⟩ := hnot
          have hprod0 : (∏ i : Fin n, if e1 (σ (i₀.succAbove i)) = e1 (τ (i₀.succAbove i)) then (1 : ℂ) else 0) = 0 :=
            Finset.prod_eq_zero (Finset.mem_univ j) (if_neg hj)
          rw [hprod0, mul_zero]
        · intro h; exact (h (Finset.mem_univ σ)).elim
      rw [Finset.sum_congr rfl fun σ _ => hinner σ]
      rw [sum_perm_eval_eq i₀ (fun i => ∑ s0 : Fin q, ∫ z : Space (Fin d),
        star ((χ (e1 i) s0).gradient a z) * (χ (e1 i) s0).gradient a z)]
      rw [← mul_assoc]
      have hratio : ((Nat.factorial (n + 1) : ℝ) : ℂ)⁻¹ * (Nat.factorial n : ℂ) =
          (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ := by
        have hne : (Nat.factorial n : ℂ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
        have hne1 : ((n + 1 : ℕ) : ℂ) ≠ 0 := by exact_mod_cast Nat.succ_ne_zero n
        rw [Nat.factorial_succ]; push_cast
        field_simp [hne, hne1]
      rw [hratio]
      congr 1
      rw [← Finset.sum_image (f := fun k => ∑ s0 : Fin q, ∫ z : Space (Fin d),
        star ((χ k s0).gradient a z) * (χ k s0).gradient a z)
        (g := e1) (fun a _ b _ h => e1.injective h)]
      congr 1; ext k
      simp only [Finset.mem_image, Finset.mem_univ, true_and]
      constructor
      · rintro ⟨i, rfl⟩; exact Finset.orderEmbOfFin_mem S1 h1 i
      · intro hk
        have : k ∈ Set.range e1 := by rw [Finset.range_orderEmbOfFin]; exact hk
        exact this
    · have hne : S1 ≠ S2 := by
        intro h; subst h; rw [Finset.inter_self, h1] at hlt; omega
      rw [if_neg hne]
      have hzero : ∀ σ τ : Equiv.Perm (Fin (n + 1)),
          (∏ j : Fin n, if e1 (σ (i₀.succAbove j)) = e2 (τ (i₀.succAbove j)) then (1 : ℂ) else 0) = 0 := by
        intro σ τ
        by_contra hprod_ne
        have hall : ∀ j : Fin n, e1 (σ (i₀.succAbove j)) = e2 (τ (i₀.succAbove j)) := by
          intro j; by_contra hj
          exact hprod_ne (Finset.prod_eq_zero (Finset.mem_univ j) (if_neg hj))
        have hge := card_inter_ge_of_agree_erase h1 h2 (i₀ := i₀) (σ := σ) (τ := τ) fun k hk => by
          obtain ⟨j, rfl⟩ := Fin.exists_succAbove_eq hk
          exact hall j
        omega
      simp [hzero]
  rw [Finset.sum_comm, Fintype.sum_prod_type]
  rw [Finset.sum_congr rfl fun i₀ _ => Finset.sum_congr rfl fun a _ => hterm_p i₀ a]
  split_ifs with hS
  · subst hS
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    rw [← Finset.mul_sum, ← mul_assoc]
    have hcancel : ((n + 1 : ℕ) : ℂ) * (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ = 1 := by
      have hne : ((n + 1 : ℕ) : ℂ) ≠ 0 := by exact_mod_cast Nat.succ_ne_zero n
      simpa using mul_inv_cancel₀ hne
    rw [hcancel, one_mul]
    have hcomm_d :
        (∑ a : Fin d, ∑ k ∈ S1, ∑ s0 : Fin q,
          ∫ z : Space (Fin d), star ((χ k s0).gradient a z) * (χ k s0).gradient a z) =
        ∑ k ∈ S1, ∑ s0 : Fin q, ∑ a : Fin d,
          ∫ z : Space (Fin d), star ((χ k s0).gradient a z) * (χ k s0).gradient a z := by
      rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun _ _ => Finset.sum_comm
    rw [hcomm_d]
    push_cast
    refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun s0 _ => ?_
    simp only [gradientEnergy]
    push_cast
    refine Finset.sum_congr rfl fun a _ => ?_
    have hnorm : ∀ z : Space (Fin d), star ((χ k s0).gradient a z) * (χ k s0).gradient a z =
        ((‖(χ k s0).gradient a z‖ ^ 2 : ℝ) : ℂ) := fun z => by
      push_cast; rw [RCLike.star_def, Complex.conj_mul']
    simp_rw [hnorm]
    exact integral_ofReal_eq _ ((χ k s0).gradient_memLp a).norm.integrable_sq
  · simp

/-- Superposition of Slater determinants for a distance-4 family `F` with weights `p`. -/
def slaterSuperpos {d q n M : ℕ}
    (χ : Fin M → Fin q → PC005584.H1 (Fin d) ℂ)
    (F : Finset (Finset (Fin M))) (p : Finset (Fin M) → ℝ) : Wavefunction d q (n + 1) :=
  let Φ (S : Finset (Fin M)) : Wavefunction d q (n + 1) :=
    if hS : S.card = n + 1 then slaterDet (fun i => χ (S.orderEmbOfFin hS i)) else fun _ => h1Zero
  fun s => h1FinsetSum F fun S => h1Smul (Real.sqrt (p S) : ℂ) (Φ S s)

lemma slaterSuperpos_isTrueH1 {d q n M : ℕ}
    (χ : Fin M → Fin q → PC005584.H1 (Fin d) ℂ)
    (hχ : ∀ k s, PC005584Aux.Harriman.IsTrueH1 (χ k s))
    (F : Finset (Finset (Fin M))) (p : Finset (Fin M) → ℝ)
    (s : Fin (n + 1) → Fin q) :
    PC005584Aux.Harriman.IsTrueH1 (slaterSuperpos (n := n) χ F p s) := by
  refine h1FinsetSum_isTrueH1 F _ fun S _ => h1Smul_isTrueH1 _ ?_
  dsimp only
  split_ifs with hS
  · exact slaterDet_isTrueH1 _ (fun i s' => hχ _ s') s
  · exact h1Zero_isTrueH1

/-- Main Slater-Condon theorem: `slaterSuperpos χ F p` for a distance-4 family
has exact norm 1, exact spatial density, and exact kinetic energy with zero cross-terms. -/
theorem slaterSuperpos_spec
    {d q n M : ℕ}
    (χ : Fin M → Fin q → PC005584.H1 (Fin d) ℂ)
    (horth : ∀ i j, PC005584.orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    (F : Finset (Finset (Fin M)))
    (p : Finset (Fin M) → ℝ)
    (hcard : ∀ S ∈ F, S.card = n + 1)
    (hdist : ∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card < n)
    (hp_nonneg : ∀ S ∈ F, 0 ≤ p S)
    (hp_sum : ∑ S ∈ F, p S = 1)
    (μ : Fin M → ℝ)
    (hμ : ∀ k : Fin M, ∑ S ∈ F, (if k ∈ S then p S else 0) = μ k) :
    PC005584.Antisymmetric (slaterSuperpos (n := n) χ F p) ∧
    PC005584.wavefunctionNormSq (slaterSuperpos (n := n) χ F p) = 1 ∧
    (∀ᵐ x ∂volume, PC005584.wavefunctionDensity (slaterSuperpos (n := n) χ F p) x =
      ∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) ∧
    PC005584.wavefunctionEnergy (slaterSuperpos (n := n) χ F p) =
      (1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, PC005584.gradientEnergy (χ k s) := by
  let Φ (S : Finset (Fin M)) : Wavefunction d q (n + 1) :=
    if hS : S.card = n + 1 then slaterDet (fun i => χ (S.orderEmbOfFin hS i)) else fun _ => h1Zero
  let Ψ : Wavefunction d q (n + 1) :=
    fun s => h1FinsetSum F fun S => h1Smul (Real.sqrt (p S) : ℂ) (Φ S s)
  change PC005584.Antisymmetric Ψ ∧ PC005584.wavefunctionNormSq Ψ = 1 ∧
    (∀ᵐ x ∂volume, PC005584.wavefunctionDensity Ψ x =
      ∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) ∧
    PC005584.wavefunctionEnergy Ψ =
      (1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, PC005584.gradientEnergy (χ k s)
  have hΦ_eq : ∀ S ∈ F, ∀ (hS : S.card = n + 1), Φ S = slaterDet (fun i => χ (S.orderEmbOfFin hS i)) :=
    fun S _ hS => dif_pos hS
  refine ⟨?_, ?_, ?_, ?_⟩
  · -- 1. Antisymmetry
    intro σ s
    have hΦ_anti : ∀ S ∈ F, ∀ᵐ x ∂volume,
        (Φ S (s ∘ σ)).value (WithLp.toLp 2 (fun i => x (σ i.1, i.2))) =
          ((σ.sign : ℤ) : ℂ) * (Φ S s).value x := by
      intro S hS
      rw [hΦ_eq S hS (hcard S hS)]
      exact slaterDet_antisymmetric _ σ s
    have hall := (Filter.eventually_all_finset F).mpr hΦ_anti
    filter_upwards [hall] with x hx
    simp only [Ψ, h1FinsetSum, h1Smul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun S hS => ?_
    rw [hx S hS]; ring
  · -- 2. Norm squared = 1
    have hnorm_C : ((wavefunctionNormSq Ψ : ℝ) : ℂ) = 1 := by
      simp only [wavefunctionNormSq]
      push_cast
      have hterm : ∀ s : Fin (n + 1) → Fin q,
          ((∫ x : Space (Fin (n + 1) × Fin d), ‖(Ψ s).value x‖ ^ 2 : ℝ) : ℂ) =
            ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).value x) * (Φ S2 s).value x := by
        intro s
        rw [← integral_ofReal_eq _ (Ψ s).value_memLp.norm.integrable_sq]
        have hrew : (fun x : Space (Fin (n + 1) × Fin d) => ((‖(Ψ s).value x‖ ^ 2 : ℝ) : ℂ)) =
            fun x => ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              (star ((Φ S1 s).value x) * (Φ S2 s).value x) := by
          ext x
          push_cast
          rw [← Complex.conj_mul', ← RCLike.star_def]
          simp only [Ψ, h1FinsetSum, h1Smul, star_sum, star_mul']
          have hst : ∀ S, star (Real.sqrt (p S) : ℂ) = (Real.sqrt (p S) : ℂ) := fun _ => by simp
          simp_rw [hst]
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun S1 _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun S2 _ => by ring
        rw [hrew]
        have hint : ∀ S1 S2, Integrable (fun x => (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            (star ((Φ S1 s).value x) * (Φ S2 s).value x)) volume :=
          fun S1 S2 => ((Φ S1 s).value_memLp.star.integrable_mul (Φ S2 s).value_memLp).const_mul _
        rw [integral_finset_sum _ fun S1 _ => integrable_finset_sum _ fun S2 _ => hint S1 S2]
        refine Finset.sum_congr rfl fun S1 _ => ?_
        rw [integral_finset_sum _ fun S2 _ => hint S1 S2]
        refine Finset.sum_congr rfl fun S2 _ => integral_const_mul _ _
      simp_rw [hterm]
      rw [Finset.sum_comm]
      have hcomm2 :
          (∑ S1 ∈ F, ∑ s : Fin (n + 1) → Fin q, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).value x) * (Φ S2 s).value x) =
          ∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).value x) * (Φ S2 s).value x :=
        Finset.sum_congr rfl fun _ _ => Finset.sum_comm
      rw [hcomm2]
      have hinner : ∀ S1 ∈ F, ∀ S2 ∈ F,
          (∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).value x) * (Φ S2 s).value x) =
          if S1 = S2 then (p S1 : ℂ) else 0 := by
        intro S1 hS1 S2 hS2
        rw [← Finset.mul_sum]
        rw [hΦ_eq S1 hS1 (hcard S1 hS1), hΦ_eq S2 hS2 (hcard S2 hS2)]
        rw [slaterDet_inner_eq χ horth (hcard S1 hS1) (hcard S2 hS2)]
        split_ifs with heq
        · subst heq; rw [mul_one]
          exact_mod_cast Real.mul_self_sqrt (hp_nonneg S1 hS1)
        · rw [mul_zero]
      have hsum : (∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q,
            (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).value x) * (Φ S2 s).value x) =
          ∑ S1 ∈ F, (p S1 : ℂ) := by
        refine Finset.sum_congr rfl fun S1 hS1 => ?_
        rw [Finset.sum_congr rfl fun S2 hS2 => hinner S1 hS1 S2 hS2]
        simp [hS1]
      rw [hsum]
      exact_mod_cast hp_sum
    exact_mod_cast hnorm_C
  · -- 3. Spatial density
    refine Filter.Eventually.of_forall fun x => ?_
    have hdens_C : ((wavefunctionDensity Ψ x : ℝ) : ℂ) =
        ((∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2 : ℝ) : ℂ) := by
      simp only [wavefunctionDensity]
      push_cast
      let pt (y : Space (Fin n × Fin d)) : Space (Fin (n + 1) × Fin d) :=
        WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1)
      have hpt_eq : ∀ y, pt y = (splitParticleEquiv n d 0).symm (x, y) := fun y =>
        (splitParticleEquiv_zero_symm n d x y).symm
      have hmem_slice : ∀ S ∈ F, ∀ s : Fin (n + 1) → Fin q,
          MemLp (fun y : Space (Fin n × Fin d) => (Φ S s).value (pt y)) 2 volume := by
        intro S hS s
        rw [hΦ_eq S hS (hcard S hS)]
        let e := S.orderEmbOfFin (hcard S hS)
        have hrew : (fun y : Space (Fin n × Fin d) => (slaterDet (fun i => χ (e i)) s).value (pt y)) =
            fun y => ((Real.sqrt (Nat.factorial (n + 1) : ℝ) : ℂ))⁻¹ *
              ∑ σ : Equiv.Perm (Fin (n + 1)),
                (((σ.sign : ℤ) : ℂ) * (χ (e (σ 0)) (s 0)).value x) *
                  (h1TensorProd (fun j : Fin n => χ (e (σ j.succ)) (s j.succ))).value y := by
          ext y
          simp only [slaterDet, h1Smul, h1FinsetSum, h1TensorProd]
          congr 1
          refine Finset.sum_congr rfl fun σ _ => ?_
          rw [Fin.prod_univ_succ, hpt_eq y, projParticle_splitParticleEquiv_symm_self]
          have htail : (∏ j : Fin n, (χ (e (σ j.succ)) (s j.succ)).value
                (projParticle j.succ ((splitParticleEquiv n d 0).symm (x, y)))) =
              ∏ j : Fin n, (χ (e (σ j.succ)) (s j.succ)).value (projParticle j y) := by
            refine Finset.prod_congr rfl fun j _ => ?_
            have := projParticle_splitParticleEquiv_symm_succAbove (0 : Fin (n + 1)) j x y
            simpa [Fin.succAbove_zero] using congr_arg (fun z => (χ (e (σ j.succ)) (s j.succ)).value z) this
          rw [htail]; ring
        rw [hrew]
        refine MemLp.const_mul ?_ _
        exact memLp_finsetSum Finset.univ fun σ _ =>
          (h1TensorProd (fun j : Fin n => χ (e (σ j.succ)) (s j.succ))).value_memLp.const_mul _
      have hmem_Ψ_slice : ∀ s : Fin (n + 1) → Fin q,
          MemLp (fun y : Space (Fin n × Fin d) => (Ψ s).value (pt y)) 2 volume := fun s => by
        change MemLp (fun y => ∑ S ∈ F, (Real.sqrt (p S) : ℂ) * (Φ S s).value (pt y)) 2 volume
        exact memLp_finsetSum F fun S hS => (hmem_slice S hS s).const_mul _
      have hterm : ∀ s : Fin (n + 1) → Fin q,
          ((∫ y : Space (Fin n × Fin d), ‖(Ψ s).value (pt y)‖ ^ 2 : ℝ) : ℂ) =
            ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y) := by
        intro s
        rw [← integral_ofReal_eq _ (hmem_Ψ_slice s).norm.integrable_sq]
        have hrew : (fun y : Space (Fin n × Fin d) => ((‖(Ψ s).value (pt y)‖ ^ 2 : ℝ) : ℂ)) =
            fun y => ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              (star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y)) := by
          ext y
          push_cast
          rw [← Complex.conj_mul', ← RCLike.star_def]
          simp only [Ψ, h1FinsetSum, h1Smul, star_sum, star_mul']
          have hst : ∀ S, star (Real.sqrt (p S) : ℂ) = (Real.sqrt (p S) : ℂ) := fun _ => by simp
          simp_rw [hst]
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun S1 _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun S2 _ => by ring
        rw [hrew]
        have hint : ∀ S1 ∈ F, ∀ S2 ∈ F, Integrable (fun y : Space (Fin n × Fin d) =>
            (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              (star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y))) volume :=
          fun S1 hS1 S2 hS2 => ((hmem_slice S1 hS1 s).star.integrable_mul (hmem_slice S2 hS2 s)).const_mul _
        rw [integral_finset_sum _ fun S1 hS1 => integrable_finset_sum _ fun S2 hS2 => hint S1 hS1 S2 hS2]
        refine Finset.sum_congr rfl fun S1 hS1 => ?_
        rw [integral_finset_sum _ fun S2 hS2 => hint S1 hS1 S2 hS2]
        refine Finset.sum_congr rfl fun S2 _ => integral_const_mul _ _
      simp_rw [show ∀ s : Fin (n + 1) → Fin q,
          ((∫ y : Space (Fin n × Fin d),
            ‖(Ψ s).value (WithLp.toLp 2 (fun i => Fin.cases (x i.2) (fun j => y (j, i.2)) i.1))‖ ^ 2 : ℝ) : ℂ) =
          ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y) from hterm]
      rw [Finset.sum_comm]
      have hcomm2 :
          (∑ S1 ∈ F, ∑ s : Fin (n + 1) → Fin q, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y)) =
          ∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y) :=
        Finset.sum_congr rfl fun _ _ => Finset.sum_comm
      rw [hcomm2]
      have hinner : ∀ S1 ∈ F, ∀ S2 ∈ F,
          (∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y)) =
          if S1 = S2 then
            (p S1 : ℂ) * (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ *
              ∑ k ∈ S1, ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ)
          else 0 := by
        intro S1 hS1 S2 hS2
        rw [← Finset.mul_sum]
        rw [hΦ_eq S1 hS1 (hcard S1 hS1), hΦ_eq S2 hS2 (hcard S2 hS2)]
        have hsep : S1 = S2 ∨ (S1 ∩ S2).card < n := by
          by_cases h : S1 = S2
          · exact Or.inl h
          · exact Or.inr (hdist S1 hS1 S2 hS2 h)
        rw [slaterDet_density_cross χ horth (hcard S1 hS1) (hcard S2 hS2) hsep x]
        split_ifs with heq
        · subst heq
          have hsq : (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S1) : ℂ) = (p S1 : ℂ) := by
            exact_mod_cast Real.mul_self_sqrt (hp_nonneg S1 hS1)
          rw [← mul_assoc, hsq]
          congr 1
          refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun s0 _ => ?_
          push_cast; rw [RCLike.star_def, Complex.conj_mul']
        · rw [mul_zero]
      have hsum : (∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q,
            (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ y : Space (Fin n × Fin d), star ((Φ S1 s).value (pt y)) * (Φ S2 s).value (pt y)) =
          (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹ *
            ∑ S1 ∈ F, (p S1 : ℂ) * ∑ k ∈ S1, ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ) := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun S1 hS1 => ?_
        rw [Finset.sum_congr rfl fun S2 hS2 => hinner S1 hS1 S2 hS2]
        simp only [Finset.sum_ite_eq, hS1, ↓reduceIte]
        ring
      rw [hsum, ← mul_assoc]
      have hcancel : (((n : ℂ) + 1) * (((n + 1 : ℕ) : ℝ) : ℂ)⁻¹) = 1 := by
        have hne : ((n + 1 : ℕ) : ℂ) ≠ 0 := by exact_mod_cast Nat.succ_ne_zero n
        simpa using mul_inv_cancel₀ hne
      rw [hcancel, one_mul]
      have hswap : (∑ S ∈ F, (p S : ℂ) * ∑ k ∈ S, ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ)) =
          ∑ k : Fin M, (μ k : ℂ) * ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ) := by
        have h1 : ∀ S ∈ F,
            (p S : ℂ) * ∑ k ∈ S, ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ) =
              ∑ k : Fin M, (if k ∈ S then (p S : ℂ) else 0) *
                ∑ s0 : Fin q, ((‖(χ k s0).value x‖ ^ 2 : ℝ) : ℂ) := by
          intro S _
          rw [Finset.mul_sum]
          have hfilt : (Finset.univ.filter (fun k : Fin M => k ∈ S)) = S := by ext k; simp
          simp only [ite_mul, zero_mul, ← Finset.sum_filter, hfilt]
        rw [Finset.sum_congr rfl h1, Finset.sum_comm]
        refine Finset.sum_congr rfl fun k _ => ?_
        rw [← Finset.sum_mul]
        congr 1
        have hμC : (∑ S ∈ F, if k ∈ S then (p S : ℂ) else 0) = (μ k : ℂ) := by
          rw [← hμ k]
          push_cast
          refine Finset.sum_congr rfl fun S _ => by split_ifs <;> simp
        exact hμC
      simpa using hswap
    exact_mod_cast hdens_C
  · -- 4. Kinetic energy
    have henergy_C : ((wavefunctionEnergy Ψ : ℝ) : ℂ) =
        (((1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, gradientEnergy (χ k s) : ℝ) : ℂ) := by
      simp only [wavefunctionEnergy, gradientEnergy]
      push_cast
      congr 1
      have hterm : ∀ (s : Fin (n + 1) → Fin q) (p₀ : Fin (n + 1) × Fin d),
          ((∫ x : Space (Fin (n + 1) × Fin d), ‖(Ψ s).gradient p₀ x‖ ^ 2 : ℝ) : ℂ) =
            ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x := by
        intro s p₀
        rw [← integral_ofReal_eq _ ((Ψ s).gradient_memLp p₀).norm.integrable_sq]
        have hrew : (fun x : Space (Fin (n + 1) × Fin d) => ((‖(Ψ s).gradient p₀ x‖ ^ 2 : ℝ) : ℂ)) =
            fun x => ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              (star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x) := by
          ext x
          push_cast
          rw [← Complex.conj_mul', ← RCLike.star_def]
          simp only [Ψ, h1FinsetSum, h1Smul, star_sum, star_mul']
          have hst : ∀ S, star (Real.sqrt (p S) : ℂ) = (Real.sqrt (p S) : ℂ) := fun _ => by simp
          simp_rw [hst]
          rw [Finset.sum_mul]
          refine Finset.sum_congr rfl fun S1 _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun S2 _ => by ring
        rw [hrew]
        have hint : ∀ S1 S2, Integrable (fun x => (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            (star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x)) volume :=
          fun S1 S2 => (((Φ S1 s).gradient_memLp p₀).star.integrable_mul ((Φ S2 s).gradient_memLp p₀)).const_mul _
        rw [integral_finset_sum _ fun S1 _ => integrable_finset_sum _ fun S2 _ => hint S1 S2]
        refine Finset.sum_congr rfl fun S1 _ => ?_
        rw [integral_finset_sum _ fun S2 _ => hint S1 S2]
        refine Finset.sum_congr rfl fun S2 _ => integral_const_mul _ _
      simp_rw [hterm]
      have hcomm1 : ∀ s : Fin (n + 1) → Fin q,
          (∑ p₀ : Fin (n + 1) × Fin d, ∑ S1 ∈ F, ∑ S2 ∈ F,
            (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x) =
          ∑ S1 ∈ F, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∑ p₀ : Fin (n + 1) × Fin d,
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x := by
        intro s
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun S1 _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun S2 _ => (Finset.mul_sum _ _ _).symm
      simp_rw [hcomm1]
      rw [Finset.sum_comm]
      have hcomm2 :
          (∑ S1 ∈ F, ∑ s : Fin (n + 1) → Fin q, ∑ S2 ∈ F, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∑ p₀ : Fin (n + 1) × Fin d,
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x) =
          ∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∑ p₀ : Fin (n + 1) × Fin d,
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x :=
        Finset.sum_congr rfl fun _ _ => Finset.sum_comm
      rw [hcomm2]
      have hinner : ∀ S1 ∈ F, ∀ S2 ∈ F,
          (∑ s : Fin (n + 1) → Fin q, (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
            ∑ p₀ : Fin (n + 1) × Fin d,
              ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x) =
          if S1 = S2 then
            (p S1 : ℂ) * ((∑ k ∈ S1, ∑ s0 : Fin q, gradientEnergy (χ k s0) : ℝ) : ℂ)
          else 0 := by
        intro S1 hS1 S2 hS2
        rw [← Finset.mul_sum]
        rw [hΦ_eq S1 hS1 (hcard S1 hS1), hΦ_eq S2 hS2 (hcard S2 hS2)]
        have hsep : S1 = S2 ∨ (S1 ∩ S2).card < n := by
          by_cases h : S1 = S2
          · exact Or.inl h
          · exact Or.inr (hdist S1 hS1 S2 hS2 h)
        rw [slaterDet_grad_cross χ horth (hcard S1 hS1) (hcard S2 hS2) hsep]
        split_ifs with heq
        · subst heq
          have hsq : (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S1) : ℂ) = (p S1 : ℂ) := by
            exact_mod_cast Real.mul_self_sqrt (hp_nonneg S1 hS1)
          rw [hsq]
        · rw [mul_zero]
      have hsum : (∑ S1 ∈ F, ∑ S2 ∈ F, ∑ s : Fin (n + 1) → Fin q,
            (Real.sqrt (p S1) : ℂ) * (Real.sqrt (p S2) : ℂ) *
              ∑ p₀ : Fin (n + 1) × Fin d,
                ∫ x : Space (Fin (n + 1) × Fin d), star ((Φ S1 s).gradient p₀ x) * (Φ S2 s).gradient p₀ x) =
          ∑ S1 ∈ F, (p S1 : ℂ) * ∑ k ∈ S1, ∑ s0 : Fin q, ((gradientEnergy (χ k s0) : ℝ) : ℂ) := by
        refine Finset.sum_congr rfl fun S1 hS1 => ?_
        rw [Finset.sum_congr rfl fun S2 hS2 => hinner S1 hS1 S2 hS2]
        simp only [Finset.sum_ite_eq, hS1, ↓reduceIte]
        push_cast; rfl
      rw [hsum]
      have hswap : (∑ S ∈ F, (p S : ℂ) * ∑ k ∈ S, ∑ s0 : Fin q, ((gradientEnergy (χ k s0) : ℝ) : ℂ)) =
          ∑ k : Fin M, (μ k : ℂ) * ∑ s0 : Fin q, ((gradientEnergy (χ k s0) : ℝ) : ℂ) := by
        have h1 : ∀ S ∈ F,
            (p S : ℂ) * ∑ k ∈ S, ∑ s0 : Fin q, ((gradientEnergy (χ k s0) : ℝ) : ℂ) =
              ∑ k : Fin M, (if k ∈ S then (p S : ℂ) else 0) *
                ∑ s0 : Fin q, ((gradientEnergy (χ k s0) : ℝ) : ℂ) := by
          intro S _
          rw [Finset.mul_sum]
          have hfilt : (Finset.univ.filter (fun k : Fin M => k ∈ S)) = S := by ext k; simp
          simp only [ite_mul, zero_mul, ← Finset.sum_filter, hfilt]
        rw [Finset.sum_congr rfl h1, Finset.sum_comm]
        refine Finset.sum_congr rfl fun k _ => ?_
        rw [← Finset.sum_mul]
        congr 1
        have hμC : (∑ S ∈ F, if k ∈ S then (p S : ℂ) else 0) = (μ k : ℂ) := by
          rw [← hμ k]; push_cast
          refine Finset.sum_congr rfl fun S _ => by split_ifs <;> simp
        exact hμC
      rw [hswap]
      refine Finset.sum_congr rfl fun k _ => ?_
      congr 1
      refine Finset.sum_congr rfl fun s0 _ => ?_
      simp [gradientEnergy]
    exact_mod_cast henergy_C

theorem slater_condon_pure_state_true
    {d q n M : ℕ}
    (χ : Fin M → Fin q → PC005584.H1 (Fin d) ℂ)
    (hχ_true : ∀ k s, PC005584Aux.Harriman.IsTrueH1 (χ k s))
    (horth : ∀ i j, PC005584.orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    (F : Finset (Finset (Fin M)))
    (p : Finset (Fin M) → ℝ)
    (hcard : ∀ S ∈ F, S.card = n + 1)
    (hdist : ∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card < n)
    (hp_nonneg : ∀ S ∈ F, 0 ≤ p S)
    (hp_sum : ∑ S ∈ F, p S = 1)
    (μ : Fin M → ℝ)
    (hμ : ∀ k : Fin M, ∑ S ∈ F, (if k ∈ S then p S else 0) = μ k) :
    ∃ Ψ : PC005584.Wavefunction d q (n + 1),
      (∀ s, PC005584Aux.Harriman.IsTrueH1 (Ψ s)) ∧
      PC005584.Antisymmetric Ψ ∧
      PC005584.wavefunctionNormSq Ψ = 1 ∧
      (∀ᵐ x ∂volume, PC005584.wavefunctionDensity Ψ x =
        ∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) ∧
      PC005584.wavefunctionEnergy Ψ =
        (1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, PC005584.gradientEnergy (χ k s) :=
  ⟨slaterSuperpos (n := n) χ F p, slaterSuperpos_isTrueH1 χ hχ_true F p,
    slaterSuperpos_spec χ horth F p hcard hdist hp_nonneg hp_sum μ hμ⟩

theorem slater_condon_pure_state
    {d q n M : ℕ}
    (χ : Fin M → Fin q → PC005584.H1 (Fin d) ℂ)
    (horth : ∀ i j, PC005584.orbitalInner (χ i) (χ j) = if i = j then 1 else 0)
    (F : Finset (Finset (Fin M)))
    (p : Finset (Fin M) → ℝ)
    (hcard : ∀ S ∈ F, S.card = n + 1)
    (hdist : ∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card < n)
    (hp_nonneg : ∀ S ∈ F, 0 ≤ p S)
    (hp_sum : ∑ S ∈ F, p S = 1)
    (μ : Fin M → ℝ)
    (hμ : ∀ k : Fin M, ∑ S ∈ F, (if k ∈ S then p S else 0) = μ k) :
    ∃ Ψ : PC005584.Wavefunction d q (n + 1),
      PC005584.Antisymmetric Ψ ∧
      PC005584.wavefunctionNormSq Ψ = 1 ∧
      (∀ᵐ x ∂volume, PC005584.wavefunctionDensity Ψ x =
        ∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) ∧
      PC005584.wavefunctionEnergy Ψ =
        (1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, PC005584.gradientEnergy (χ k s) :=
  ⟨slaterSuperpos (n := n) χ F p,
    slaterSuperpos_spec χ horth F p hcard hdist hp_nonneg hp_sum μ hμ⟩

end SlaterCondon

end PC005584Aux.SC
end Mod2a_SlaterCondon

section Mod3a_Tools

open MeasureTheory Filter Topology PC005584 PC005584Aux.Harriman
open scoped BigOperators ENNReal ContDiff


namespace PC005584Aux.RDM

/-! ### Section 1: 1D Smooth Quadratic Partition of Unity `psi0` -/

def smoothRamp (t : ℝ) : ℝ :=
  expNegInvGlue t / (expNegInvGlue t + expNegInvGlue (1 - t))

private lemma smoothRamp_denom_pos (t : ℝ) : 0 < expNegInvGlue t + expNegInvGlue (1 - t) := by
  by_cases ht : 0 < t
  · exact add_pos_of_pos_of_nonneg (expNegInvGlue.pos_of_pos ht) (expNegInvGlue.nonneg _)
  · push Not at ht
    exact add_pos_of_nonneg_of_pos (expNegInvGlue.nonneg _) (expNegInvGlue.pos_of_pos (by linarith))

lemma smoothRamp_contDiff : ContDiff ℝ (↑(⊤ : ℕ∞)) smoothRamp := by
  unfold smoothRamp
  refine (expNegInvGlue.contDiff (n := ⊤)).div
    ((expNegInvGlue.contDiff (n := ⊤)).add
      ((expNegInvGlue.contDiff (n := ⊤)).comp ((contDiff_const.sub contDiff_id).of_le le_top)))
    (fun t => (smoothRamp_denom_pos t).ne')

lemma smoothRamp_eq_zero {t : ℝ} (ht : t ≤ 0) : smoothRamp t = 0 := by
  simp [smoothRamp, expNegInvGlue.zero_of_nonpos ht]

lemma smoothRamp_eq_one {t : ℝ} (ht : 1 ≤ t) : smoothRamp t = 1 := by
  have h1 : 1 - t ≤ 0 := by linarith
  have hpos : 0 < expNegInvGlue t := expNegInvGlue.pos_of_pos (by linarith)
  simp [smoothRamp, expNegInvGlue.zero_of_nonpos h1, div_self hpos.ne']

lemma smoothRamp_nonneg (t : ℝ) : 0 ≤ smoothRamp t :=
  div_nonneg (expNegInvGlue.nonneg _) (smoothRamp_denom_pos t).le

lemma smoothRamp_le_one (t : ℝ) : smoothRamp t ≤ 1 := by
  unfold smoothRamp
  rw [div_le_one (smoothRamp_denom_pos t)]
  linarith [expNegInvGlue.nonneg (1 - t)]

/-- Smooth 1D quadratic partition bump supported in `(-1, 1)` with `∑_{k ∈ ℤ} psi0 (t - k)² = 1`. -/
def psi0 (t : ℝ) : ℝ :=
  Real.sin ((Real.pi / 2) * smoothRamp (t + 1)) * Real.cos ((Real.pi / 2) * smoothRamp t)

lemma psi0_contDiff : ContDiff ℝ (↑(⊤ : ℕ∞)) psi0 := by
  unfold psi0
  have h1 : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun t : ℝ => (Real.pi / 2) * smoothRamp (t + 1)) :=
    (contDiff_const.of_le le_top).mul (smoothRamp_contDiff.comp ((contDiff_id.add contDiff_const).of_le le_top))
  have h2 : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun t : ℝ => (Real.pi / 2) * smoothRamp t) :=
    (contDiff_const.of_le le_top).mul smoothRamp_contDiff
  exact ((Real.contDiff_sin.of_le le_top).comp h1).mul ((Real.contDiff_cos.of_le le_top).comp h2)

lemma psi0_eq_zero_of_le_neg_one {t : ℝ} (ht : t ≤ -1) : psi0 t = 0 := by
  simp [psi0, smoothRamp_eq_zero (by linarith : t + 1 ≤ 0)]

lemma psi0_eq_zero_of_one_le {t : ℝ} (ht : 1 ≤ t) : psi0 t = 0 := by
  simp [psi0, smoothRamp_eq_one ht]

lemma psi0_eq_zero_of_one_le_abs {t : ℝ} (ht : 1 ≤ |t|) : psi0 t = 0 := by
  rcases le_abs.mp ht with h | h
  · exact psi0_eq_zero_of_one_le h
  · exact psi0_eq_zero_of_le_neg_one (by linarith)

lemma psi0_hasCompactSupport : HasCompactSupport psi0 := by
  refine HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := (-1 : ℝ)) (b := 1)) ?_
  intro t ht
  by_contra hnot
  simp only [Set.mem_Icc, not_and_or, not_le] at hnot
  rcases hnot with h | h
  · exact ht (psi0_eq_zero_of_le_neg_one h.le)
  · exact ht (psi0_eq_zero_of_one_le h.le)

lemma psi0_nonneg (t : ℝ) : 0 ≤ psi0 t := by
  unfold psi0
  have h1 : 0 ≤ (Real.pi / 2) * smoothRamp (t + 1) := mul_nonneg (by positivity) (smoothRamp_nonneg _)
  have h2 : (Real.pi / 2) * smoothRamp (t + 1) ≤ Real.pi := by
    have := smoothRamp_le_one (t + 1); nlinarith [Real.pi_pos]
  have h3 : -(Real.pi / 2) ≤ (Real.pi / 2) * smoothRamp t := by
    have := smoothRamp_nonneg t; nlinarith [Real.pi_pos]
  have h4 : (Real.pi / 2) * smoothRamp t ≤ Real.pi / 2 := by
    have := smoothRamp_le_one t; nlinarith [Real.pi_pos]
  exact mul_nonneg (Real.sin_nonneg_of_nonneg_of_le_pi h1 h2) (Real.cos_nonneg_of_mem_Icc ⟨h3, h4⟩)

lemma psi0_le_one (t : ℝ) : psi0 t ≤ 1 := by
  unfold psi0
  calc Real.sin ((Real.pi / 2) * smoothRamp (t + 1)) * Real.cos ((Real.pi / 2) * smoothRamp t)
      ≤ |Real.sin ((Real.pi / 2) * smoothRamp (t + 1))| * |Real.cos ((Real.pi / 2) * smoothRamp t)| := by
        rw [← abs_mul]; exact le_abs_self _
    _ ≤ 1 * 1 := mul_le_mul (Real.abs_sin_le_one _) (Real.abs_cos_le_one _) (abs_nonneg _) zero_le_one
    _ = 1 := one_mul 1

lemma deriv_psi0_eq_zero_of_one_le_abs {t : ℝ} (ht : 1 ≤ |t|) : deriv psi0 t = 0 := by
  by_cases hgt : 1 < |t|
  · have hz : psi0 =ᶠ[nhds t] 0 := by
      have hopen : IsOpen {s : ℝ | 1 < |s|} := isOpen_lt continuous_const continuous_abs
      filter_upwards [hopen.mem_nhds hgt] with s hs
      exact psi0_eq_zero_of_one_le_abs (le_of_lt hs)
    rw [hz.deriv_eq]; simp
  · -- At t = ±1, use continuity of deriv psi0 from the outside!
    have hcont : Continuous (deriv psi0) := psi0_contDiff.continuous_deriv (by simp)
    have habs : |t| = 1 := le_antisymm (le_of_not_gt hgt) ht
    rcases eq_or_eq_neg_of_abs_eq habs with rfl | rfl
    · have harg : Tendsto (fun n : ℕ => (1 : ℝ) + 1 / ((n : ℝ) + 1)) atTop (nhds 1) := by
        simpa using (tendsto_const_nhds (x := (1 : ℝ))).add tendsto_one_div_add_atTop_nhds_zero_nat
      have hlim : Tendsto (fun n : ℕ => deriv psi0 (1 + 1 / ((n : ℝ) + 1))) atTop (nhds (deriv psi0 1)) :=
        hcont.continuousAt.tendsto.comp harg
      have h0 : ∀ n : ℕ, deriv psi0 (1 + 1 / ((n : ℝ) + 1)) = 0 := fun n => by
        have hpos : (0 : ℝ) < 1 / ((n : ℝ) + 1) := by positivity
        have hz : psi0 =ᶠ[nhds (1 + 1 / ((n : ℝ) + 1))] 0 := by
          filter_upwards [eventually_gt_nhds (by linarith : (1 : ℝ) < 1 + 1 / ((n : ℝ) + 1))] with s hs
          exact psi0_eq_zero_of_one_le hs.le
        rw [hz.deriv_eq]; simp
      simp_rw [h0] at hlim
      exact tendsto_nhds_unique hlim tendsto_const_nhds
    · have harg : Tendsto (fun n : ℕ => (-1 : ℝ) - 1 / ((n : ℝ) + 1)) atTop (nhds (-1)) := by
        simpa using (tendsto_const_nhds (x := (-1 : ℝ))).sub tendsto_one_div_add_atTop_nhds_zero_nat
      have hlim : Tendsto (fun n : ℕ => deriv psi0 (-1 - 1 / ((n : ℝ) + 1))) atTop (nhds (deriv psi0 (-1))) :=
        hcont.continuousAt.tendsto.comp harg
      have h0 : ∀ n : ℕ, deriv psi0 (-1 - 1 / ((n : ℝ) + 1)) = 0 := fun n => by
        have hpos : (0 : ℝ) < 1 / ((n : ℝ) + 1) := by positivity
        have hz : psi0 =ᶠ[nhds (-1 - 1 / ((n : ℝ) + 1))] 0 := by
          filter_upwards [eventually_lt_nhds (by linarith : -1 - 1 / ((n : ℝ) + 1) < (-1 : ℝ))] with s hs
          exact psi0_eq_zero_of_le_neg_one hs.le
        rw [hz.deriv_eq]; simp
      simp_rw [h0] at hlim
      exact tendsto_nhds_unique hlim tendsto_const_nhds

lemma psi0_sq_pair_eq_one (t : ℝ) :
    psi0 (t - (⌊t⌋ : ℝ)) ^ 2 + psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ)) ^ 2 = 1 := by
  set s : ℝ := t - (⌊t⌋ : ℝ)
  have hs0 : 0 ≤ s := Int.fract_nonneg t
  have hs1 : s < 1 := Int.fract_lt_one t
  have h1 : psi0 s = Real.cos ((Real.pi / 2) * smoothRamp s) := by
    simp [psi0, smoothRamp_eq_one (by linarith : 1 ≤ s + 1)]
  have h2 : t - ((⌊t⌋ + 1 : ℤ) : ℝ) = s - 1 := by push_cast; ring
  have h3 : psi0 (s - 1) = Real.sin ((Real.pi / 2) * smoothRamp s) := by
    simp [psi0, smoothRamp_eq_zero (by linarith : s - 1 ≤ 0)]
  rw [h2, h1, h3]
  exact Real.cos_sq_add_sin_sq _

lemma psi0_shift_eq_zero_of_ne (t : ℝ) {k : ℤ} (hk0 : k ≠ ⌊t⌋) (hk1 : k ≠ ⌊t⌋ + 1) :
    psi0 (t - (k : ℝ)) = 0 := by
  have hf0 : (⌊t⌋ : ℝ) ≤ t := Int.floor_le t
  have hf1 : t < (⌊t⌋ : ℝ) + 1 := Int.lt_floor_add_one t
  rcases lt_or_gt_of_ne hk0 with hlt | hgt
  · have hle : k ≤ ⌊t⌋ - 1 := by omega
    have hleR : (k : ℝ) ≤ (⌊t⌋ : ℝ) - 1 := by exact_mod_cast hle
    exact psi0_eq_zero_of_one_le (by linarith)
  · have hge : ⌊t⌋ + 2 ≤ k := by omega
    have hgeR : (⌊t⌋ : ℝ) + 2 ≤ (k : ℝ) := by exact_mod_cast hge
    exact psi0_eq_zero_of_le_neg_one (by linarith)

lemma deriv_psi0_shift_eq_zero_of_ne (t : ℝ) {k : ℤ} (hk0 : k ≠ ⌊t⌋) (hk1 : k ≠ ⌊t⌋ + 1) :
    deriv psi0 (t - (k : ℝ)) = 0 := by
  have hf0 : (⌊t⌋ : ℝ) ≤ t := Int.floor_le t
  have hf1 : t < (⌊t⌋ : ℝ) + 1 := Int.lt_floor_add_one t
  rcases lt_or_gt_of_ne hk0 with hlt | hgt
  · have hle : (k : ℝ) ≤ (⌊t⌋ : ℝ) - 1 := by exact_mod_cast (by omega : k ≤ ⌊t⌋ - 1)
    exact deriv_psi0_eq_zero_of_one_le_abs (le_trans (by linarith) (le_abs_self _))
  · have hge : (⌊t⌋ : ℝ) + 2 ≤ (k : ℝ) := by exact_mod_cast (by omega : ⌊t⌋ + 2 ≤ k)
    exact deriv_psi0_eq_zero_of_one_le_abs (le_trans (by linarith) (neg_le_abs _))

lemma psi0_sq_sum_eq_one_of_subset (t : ℝ) {S : Finset ℤ}
    (h0 : ⌊t⌋ ∈ S) (h1 : ⌊t⌋ + 1 ∈ S) :
    ∑ k ∈ S, psi0 (t - (k : ℝ)) ^ 2 = 1 := by
  have hpair : ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ) ⊆ S := by
    intro k hk; simp only [Finset.mem_insert, Finset.mem_singleton] at hk
    rcases hk with rfl | rfl <;> assumption
  rw [← Finset.sum_subset hpair fun k _ hk => by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hk
    rw [psi0_shift_eq_zero_of_ne t hk.1 hk.2, zero_pow two_ne_zero]]
  rw [Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)]
  exact psi0_sq_pair_eq_one t

lemma psi0_sq_tsum_eq_one (t : ℝ) : ∑' k : ℤ, psi0 (t - (k : ℝ)) ^ 2 = 1 := by
  have hfin : ∑' k : ℤ, psi0 (t - (k : ℝ)) ^ 2 =
      ∑ k ∈ ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ), psi0 (t - (k : ℝ)) ^ 2 := by
    refine tsum_eq_sum fun k hk => ?_
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hk
    rw [psi0_shift_eq_zero_of_ne t hk.1 hk.2, zero_pow two_ne_zero]
  rw [hfin, Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)]
  exact psi0_sq_pair_eq_one t

lemma psi0_mul_deriv_tsum_eq_zero (t : ℝ) :
    ∑' k : ℤ, psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ)) = 0 := by
  let S : Finset ℤ := Finset.Icc (⌊t⌋ - 1) (⌊t⌋ + 2)
  have hconst : (fun s : ℝ => ∑ k ∈ S, psi0 (s - (k : ℝ)) ^ 2) =ᶠ[nhds t] (fun _ => (1 : ℝ)) := by
    have hopen : IsOpen (Set.Ioo ((⌊t⌋ : ℝ) - 1) ((⌊t⌋ : ℝ) + 2)) := isOpen_Ioo
    have ht_mem : t ∈ Set.Ioo ((⌊t⌋ : ℝ) - 1) ((⌊t⌋ : ℝ) + 2) :=
      ⟨by linarith [Int.floor_le t], by linarith [Int.lt_floor_add_one t]⟩
    filter_upwards [hopen.mem_nhds ht_mem] with s hs
    have hfl_ge : ⌊t⌋ - 1 ≤ ⌊s⌋ := Int.le_floor.mpr (by push_cast; linarith [hs.1])
    have hfl_le : ⌊s⌋ ≤ ⌊t⌋ + 1 := by
      have : (⌊s⌋ : ℝ) < (⌊t⌋ : ℝ) + 2 := (Int.floor_le s).trans_lt hs.2
      have : ⌊s⌋ < ⌊t⌋ + 2 := by exact_mod_cast this
      omega
    exact psi0_sq_sum_eq_one_of_subset s
      (Finset.mem_Icc.mpr ⟨hfl_ge, by omega⟩) (Finset.mem_Icc.mpr ⟨by omega, by omega⟩)
  have hderiv : HasDerivAt (fun s : ℝ => ∑ k ∈ S, psi0 (s - (k : ℝ)) ^ 2)
      (∑ k ∈ S, (2 * psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ)))) t := by
    have hterm : ∀ k ∈ S, HasDerivAt (fun s : ℝ => psi0 (s - (k : ℝ)) ^ 2)
        (2 * psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ))) t := fun k _ => by
      have hsub : HasDerivAt (fun s : ℝ => s - (k : ℝ)) 1 t := by
        simpa using (hasDerivAt_id' t).sub_const (k : ℝ)
      have hψ : HasDerivAt (fun s : ℝ => psi0 (s - (k : ℝ))) (deriv psi0 (t - (k : ℝ))) t := by
        have hψ' := HasDerivAt.comp t ((psi0_contDiff.differentiable (by simp) (t - (k : ℝ))).hasDerivAt) hsub
        rw [mul_one] at hψ'
        exact hψ'
      have hsq := hψ.pow 2
      convert hsq using 1; ring
    exact HasDerivAt.fun_sum hterm
  have h0 : deriv (fun s : ℝ => ∑ k ∈ S, psi0 (s - (k : ℝ)) ^ 2) t = 0 := by
    rw [hconst.deriv_eq, deriv_const]
  rw [hderiv.deriv] at h0
  have hS_sum : ∑ k ∈ S, psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ)) = 0 := by
    have hmul : ∑ k ∈ S, (2 * psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ))) =
        2 * ∑ k ∈ S, psi0 (t - (k : ℝ)) * deriv psi0 (t - (k : ℝ)) := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun k _ => by ring
    linarith
  rw [tsum_eq_sum (s := S) fun k hk => ?_]
  · exact hS_sum
  · have hne0 : k ≠ ⌊t⌋ := fun heq => hk (by subst heq; exact Finset.mem_Icc.mpr ⟨by omega, by omega⟩)
    have hne1 : k ≠ ⌊t⌋ + 1 := fun heq => hk (by subst heq; exact Finset.mem_Icc.mpr ⟨by omega, by omega⟩)
    rw [psi0_shift_eq_zero_of_ne t hne0 hne1, zero_mul]

/-- Uniform bound on `|deriv psi0 t|`. -/
def Cpsi : ℝ :=
  Classical.choose ((psi0_contDiff.continuous_deriv (by simp)).bounded_above_of_compact_support
    (HasCompactSupport.of_support_subset_isCompact psi0_hasCompactSupport.isCompact fun t ht => by
      by_contra hnot
      have hz : psi0 =ᶠ[nhds t] 0 := by
        filter_upwards [(isClosed_tsupport psi0).isOpen_compl.mem_nhds hnot] with s hs
        exact image_eq_zero_of_notMem_tsupport hs
      exact ht (by rw [hz.deriv_eq]; simp)))

lemma Cpsi_bound (t : ℝ) : ‖deriv psi0 t‖ ≤ max Cpsi 1 := by
  have h := Classical.choose_spec ((psi0_contDiff.continuous_deriv (by simp)).bounded_above_of_compact_support
    (HasCompactSupport.of_support_subset_isCompact psi0_hasCompactSupport.isCompact fun t ht => by
      by_contra hnot
      have hz : psi0 =ᶠ[nhds t] 0 := by
        filter_upwards [(isClosed_tsupport psi0).isOpen_compl.mem_nhds hnot] with s hs
        exact image_eq_zero_of_notMem_tsupport hs
      exact ht (by rw [hz.deriv_eq]; simp))) t
  exact h.trans (le_max_left _ _)

def CpsiPos : ℝ := max Cpsi 1

lemma CpsiPos_pos : 0 < CpsiPos := lt_of_lt_of_le one_pos (le_max_right _ _)

lemma abs_deriv_psi0_le (t : ℝ) : |deriv psi0 t| ≤ CpsiPos := by
  simpa [Real.norm_eq_abs, CpsiPos] using Cpsi_bound t

lemma deriv_psi0_sq_tsum_le (t : ℝ) :
    ∑' k : ℤ, deriv psi0 (t - (k : ℝ)) ^ 2 ≤ 2 * CpsiPos ^ 2 := by
  rw [tsum_eq_sum (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun k hk => by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hk
    rw [deriv_psi0_shift_eq_zero_of_ne t hk.1 hk.2, zero_pow two_ne_zero]]
  rw [Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)]
  have h1 := abs_deriv_psi0_le (t - (⌊t⌋ : ℝ))
  have h2 := abs_deriv_psi0_le (t - ((⌊t⌋ + 1 : ℤ) : ℝ))
  have h1sq : deriv psi0 (t - (⌊t⌋ : ℝ)) ^ 2 ≤ CpsiPos ^ 2 := by
    nlinarith [h1, abs_nonneg (deriv psi0 (t - (⌊t⌋ : ℝ))), sq_abs (deriv psi0 (t - (⌊t⌋ : ℝ))), CpsiPos_pos]
  have h2sq : deriv psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ)) ^ 2 ≤ CpsiPos ^ 2 := by
    nlinarith [h2, abs_nonneg (deriv psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ))), sq_abs (deriv psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ))), CpsiPos_pos]
  linarith

/-! ### Section 2: Narrow-Band Amplitude Partition `bandF a m` -/

def bandEta (a : ℝ) (m : ℤ) (r : ℝ) : ℝ :=
  if r ≤ 0 then 0 else psi0 (2 * Real.log r / Real.log a - (m : ℝ))

def bandF (a : ℝ) (m : ℤ) (r : ℝ) : ℝ :=
  r * bandEta a m r

def bandF' (a : ℝ) (m : ℤ) (r : ℝ) : ℝ :=
  if r ≤ 0 then 0
  else psi0 (2 * Real.log r / Real.log a - (m : ℝ)) +
    (2 / Real.log a) * deriv psi0 (2 * Real.log r / Real.log a - (m : ℝ))

lemma bandF_zero (a : ℝ) (m : ℤ) : bandF a m 0 = 0 := by simp [bandF, bandEta]

lemma bandF_eq_zero_of_nonpos {a : ℝ} (m : ℤ) {r : ℝ} (hr : r ≤ 0) : bandF a m r = 0 := by
  simp [bandF, bandEta, hr]

lemma bandEta_eq_zero_of_not_mem {a : ℝ} (ha : 1 < a) (m : ℤ) {r : ℝ}
    (hr : r ≤ a ^ (((m : ℝ) - 1) / 2) ∨ a ^ (((m : ℝ) + 1) / 2) ≤ r) :
    bandEta a m r = 0 := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  have ha0 : 0 < a := by linarith
  by_cases hr0 : r ≤ 0
  · simp [bandEta, hr0]
  · push Not at hr0
    simp only [bandEta, not_le.mpr hr0, ite_false]
    rcases hr with hle | hge
    · apply psi0_eq_zero_of_le_neg_one
      have hlog := Real.log_le_log hr0 hle
      rw [Real.log_rpow ha0] at hlog
      have hdiv : 2 * Real.log r / Real.log a ≤ (m : ℝ) - 1 := (div_le_iff₀ hloga).mpr (by linarith)
      linarith
    · apply psi0_eq_zero_of_one_le
      have hlog := Real.log_le_log (Real.rpow_pos_of_pos ha0 _) hge
      rw [Real.log_rpow ha0] at hlog
      have hdiv : (m : ℝ) + 1 ≤ 2 * Real.log r / Real.log a := (le_div_iff₀ hloga).mpr (by linarith)
      linarith

lemma bandF_hasDerivAt {a : ℝ} (ha : 1 < a) (m : ℤ) (r : ℝ) :
    HasDerivAt (bandF a m) (bandF' a m r) r := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  have ha0 : 0 < a := by linarith
  set r0 : ℝ := a ^ (((m : ℝ) - 1) / 2)
  have hr0_pos : 0 < r0 := Real.rpow_pos_of_pos ha0 _
  by_cases hr : r < r0
  · have hzero : bandF a m =ᶠ[nhds r] 0 := by
      filter_upwards [eventually_lt_nhds hr] with s hs
      simp [bandF, bandEta_eq_zero_of_not_mem ha m (Or.inl hs.le)]
    have hval : bandF' a m r = 0 := by
      by_cases hr' : r ≤ 0
      · simp [bandF', hr']
      · push Not at hr'
        simp only [bandF', not_le.mpr hr', ite_false]
        have hlog := Real.log_lt_log hr' hr
        rw [Real.log_rpow ha0] at hlog
        have harg : 2 * Real.log r / Real.log a - (m : ℝ) ≤ -1 := by
          have : 2 * Real.log r / Real.log a < (m : ℝ) - 1 := by
            rw [div_lt_iff₀ hloga]; linarith
          linarith
        rw [psi0_eq_zero_of_le_neg_one harg,
          deriv_psi0_eq_zero_of_one_le_abs (le_trans (by linarith) (neg_le_abs _)), mul_zero, add_zero]
    rw [hval]
    exact (hasDerivAt_const r (0 : ℝ)).congr_of_eventuallyEq hzero
  · push Not at hr
    have hr_pos : 0 < r := lt_of_lt_of_le hr0_pos hr
    have harg : HasDerivAt (fun s : ℝ => 2 * Real.log s / Real.log a - (m : ℝ))
        (2 / (r * Real.log a)) r := by
      have h1 := ((Real.hasDerivAt_log hr_pos.ne').const_mul 2).div_const (Real.log a) |>.sub_const (m : ℝ)
      convert h1 using 1; field_simp [hr_pos.ne', hloga.ne']
    have hψ : HasDerivAt (fun s : ℝ => psi0 (2 * Real.log s / Real.log a - (m : ℝ)))
        (deriv psi0 (2 * Real.log r / Real.log a - (m : ℝ)) * (2 / (r * Real.log a))) r :=
      ((psi0_contDiff.differentiable (by simp) _).hasDerivAt).comp r harg
    have hmul := (hasDerivAt_id' r).mul hψ
    have heq : bandF a m =ᶠ[nhds r] fun s => s * psi0 (2 * Real.log s / Real.log a - (m : ℝ)) := by
      filter_upwards [eventually_gt_nhds hr_pos] with s hs
      simp [bandF, bandEta, not_le.mpr hs]
    refine (hmul.congr_of_eventuallyEq heq).congr_deriv ?_
    simp only [bandF', not_le.mpr hr_pos, ite_false]
    field_simp [hr_pos.ne', hloga.ne']

lemma bandF'_continuous {a : ℝ} (ha : 1 < a) (m : ℤ) : Continuous (bandF' a m) := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  have ha0 : 0 < a := by linarith
  set r0 : ℝ := a ^ (((m : ℝ) - 1) / 2)
  have hr0_pos : 0 < r0 := Real.rpow_pos_of_pos ha0 _
  rw [continuous_iff_continuousAt]
  intro r
  by_cases hr : r < r0
  · have hz : bandF' a m =ᶠ[nhds r] (fun _ => 0) := by
      filter_upwards [eventually_lt_nhds hr] with s hs
      by_cases hs0 : s ≤ 0
      · simp [bandF', hs0]
      · push Not at hs0
        simp only [bandF', not_le.mpr hs0, ite_false]
        have hlog := Real.log_lt_log hs0 hs
        rw [Real.log_rpow ha0] at hlog
        have harg : 2 * Real.log s / Real.log a - (m : ℝ) ≤ -1 := by
          have : 2 * Real.log s / Real.log a < (m : ℝ) - 1 := by rw [div_lt_iff₀ hloga]; linarith
          linarith
        rw [psi0_eq_zero_of_le_neg_one harg,
          deriv_psi0_eq_zero_of_one_le_abs (le_trans (by linarith) (neg_le_abs _)), mul_zero, add_zero]
    exact continuousAt_const.congr hz.symm
  · push Not at hr
    have hr_pos : 0 < r := lt_of_lt_of_le hr0_pos hr
    have heq : bandF' a m =ᶠ[nhds r] fun s =>
        psi0 (2 * Real.log s / Real.log a - (m : ℝ)) +
          (2 / Real.log a) * deriv psi0 (2 * Real.log s / Real.log a - (m : ℝ)) := by
      filter_upwards [eventually_gt_nhds hr_pos] with s hs
      simp [bandF', not_le.mpr hs]
    have harg_cont : ContinuousAt (fun s : ℝ => 2 * Real.log s / Real.log a - (m : ℝ)) r :=
      (((Real.continuousAt_log hr_pos.ne').const_mul 2).div_const _).sub continuousAt_const
    have hcont : ContinuousAt (fun s =>
        psi0 (2 * Real.log s / Real.log a - (m : ℝ)) +
          (2 / Real.log a) * deriv psi0 (2 * Real.log s / Real.log a - (m : ℝ))) r :=
      (psi0_contDiff.continuous.continuousAt.comp harg_cont).add
        (continuousAt_const.mul ((psi0_contDiff.continuous_deriv (by simp)).continuousAt.comp harg_cont))
    exact hcont.congr heq.symm

lemma bandF'_norm_le {a : ℝ} (ha : 1 < a) (m : ℤ) (r : ℝ) :
    ‖bandF' a m r‖ ≤ 1 + (2 / Real.log a) * CpsiPos := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  by_cases hr : r ≤ 0
  · simp [bandF', hr]; have := CpsiPos_pos; positivity
  · simp only [bandF', hr, ite_false]
    calc ‖psi0 (2 * Real.log r / Real.log a - (m : ℝ)) +
          (2 / Real.log a) * deriv psi0 (2 * Real.log r / Real.log a - (m : ℝ))‖
        ≤ ‖psi0 (2 * Real.log r / Real.log a - (m : ℝ))‖ +
          ‖(2 / Real.log a) * deriv psi0 (2 * Real.log r / Real.log a - (m : ℝ))‖ := norm_add_le _ _
      _ ≤ 1 + (2 / Real.log a) * CpsiPos := by
          gcongr
          · rw [Real.norm_of_nonneg (psi0_nonneg _)]; exact psi0_le_one _
          · rw [norm_mul, Real.norm_of_nonneg (by positivity : 0 ≤ 2 / Real.log a), Real.norm_eq_abs]
            exact mul_le_mul_of_nonneg_left (abs_deriv_psi0_le _) (by positivity)

lemma bandEta_sq_tsum {a : ℝ} (_ha : 1 < a) {r : ℝ} (hr : 0 < r) :
    ∑' m : ℤ, bandEta a m r ^ 2 = 1 := by
  simp only [bandEta, not_le.mpr hr, ite_false]
  exact psi0_sq_tsum_eq_one (2 * Real.log r / Real.log a)

lemma bandF_sq_tsum {a : ℝ} (ha : 1 < a) {r : ℝ} (hr : 0 ≤ r) :
    ∑' m : ℤ, bandF a m r ^ 2 = r ^ 2 := by
  rcases hr.eq_or_lt with rfl | hpos
  · simp [bandF, bandEta]
  · simp only [bandF, mul_pow, tsum_mul_left, bandEta_sq_tsum ha hpos, mul_one]

lemma bandF'_sq_tsum_le {a : ℝ} (ha : 1 < a) (r : ℝ) :
    ∑' m : ℤ, bandF' a m r ^ 2 ≤ 2 * (1 + (2 / Real.log a) * CpsiPos) ^ 2 := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  by_cases hr : r ≤ 0
  · simp [bandF', hr]; have := CpsiPos_pos; positivity
  · push Not at hr
    set t : ℝ := 2 * Real.log r / Real.log a
    have hfin : ∑' m : ℤ, bandF' a m r ^ 2 =
        ∑ m ∈ ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ), bandF' a m r ^ 2 := by
      refine tsum_eq_sum fun m hm => ?_
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hm
      simp only [bandF', not_le.mpr hr, ite_false]
      rw [psi0_shift_eq_zero_of_ne t hm.1 hm.2, deriv_psi0_shift_eq_zero_of_ne t hm.1 hm.2]
      ring
    rw [hfin, Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)]
    have h1 := bandF'_norm_le ha ⌊t⌋ r
    have h2 := bandF'_norm_le ha (⌊t⌋ + 1) r
    rw [Real.norm_eq_abs] at h1 h2
    have hC := CpsiPos_pos
    have hM_nn : 0 ≤ 1 + 2 / Real.log a * CpsiPos := by positivity
    have h1sq : bandF' a ⌊t⌋ r ^ 2 ≤ (1 + 2 / Real.log a * CpsiPos) ^ 2 := by
      nlinarith [h1, abs_nonneg (bandF' a ⌊t⌋ r), sq_abs (bandF' a ⌊t⌋ r), hM_nn]
    have h2sq : bandF' a (⌊t⌋ + 1) r ^ 2 ≤ (1 + 2 / Real.log a * CpsiPos) ^ 2 := by
      nlinarith [h2, abs_nonneg (bandF' a (⌊t⌋ + 1) r), sq_abs (bandF' a (⌊t⌋ + 1) r), hM_nn]
    linarith

lemma bandEta_support_r_sq_bounds {a : ℝ} (ha : 1 < a) {m : ℤ} {r : ℝ}
    (hne : bandEta a m r ≠ 0) :
    0 < r ∧ a ^ ((m : ℝ) - 1) < r ^ 2 ∧ r ^ 2 < a ^ ((m : ℝ) + 1) := by
  have hloga : 0 < Real.log a := Real.log_pos ha
  have ha0 : 0 < a := by linarith
  have hr_pos : 0 < r := by
    by_contra hle; push Not at hle; exact hne (by simp [bandEta, hle])
  refine ⟨hr_pos, ?_, ?_⟩
  · by_contra hle; push Not at hle
    have h1 : r ≤ a ^ (((m : ℝ) - 1) / 2) := by
      have hpow : (a ^ (((m : ℝ) - 1) / 2)) ^ 2 = a ^ ((m : ℝ) - 1) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le]; congr 1; push_cast; ring
      have hsq : r ^ 2 ≤ (a ^ (((m : ℝ) - 1) / 2)) ^ 2 := by rw [hpow]; exact hle
      nlinarith [Real.rpow_pos_of_pos ha0 (((m : ℝ) - 1) / 2)]
    exact hne (bandEta_eq_zero_of_not_mem ha m (Or.inl h1))
  · by_contra hge; push Not at hge
    have h1 : a ^ (((m : ℝ) + 1) / 2) ≤ r := by
      have hpow : (a ^ (((m : ℝ) + 1) / 2)) ^ 2 = a ^ ((m : ℝ) + 1) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le]; congr 1; push_cast; ring
      have hsq : (a ^ (((m : ℝ) + 1) / 2)) ^ 2 ≤ r ^ 2 := by rw [hpow]; exact hge
      nlinarith [Real.rpow_pos_of_pos ha0 (((m : ℝ) + 1) / 2)]
    exact hne (bandEta_eq_zero_of_not_mem ha m (Or.inr h1))

/-! ### Section 3: Lattice Ball Counting & Semiclassical Parameter Selection -/

/-- The finite set of lattice vectors `k ∈ ℤ^d` with Euclidean norm `‖k‖ ≤ R`. -/
def latticeBall (d : ℕ) (R : ℝ) : Finset (Fin d → ℤ) :=
  let M : ℤ := ⌈max R 0⌉ + 1
  (Fintype.piFinset fun _ : Fin d => Finset.Icc (-M) M).filter
    fun k => ∑ j : Fin d, ((k j : ℝ) ^ 2) ≤ R ^ 2

lemma mem_latticeBall_iff {d : ℕ} {R : ℝ} (hR : 0 ≤ R) (k : Fin d → ℤ) :
    k ∈ latticeBall d R ↔ ∑ j : Fin d, ((k j : ℝ) ^ 2) ≤ R ^ 2 := by
  simp only [latticeBall, Finset.mem_filter, Fintype.mem_piFinset, Finset.mem_Icc, and_iff_right_iff_imp]
  intro hsq j
  have h1 : (k j : ℝ) ^ 2 ≤ R ^ 2 :=
    (Finset.single_le_sum (f := fun i : Fin d => (k i : ℝ) ^ 2) (fun i _ => sq_nonneg _) (Finset.mem_univ j)).trans hsq
  have habs : |(k j : ℝ)| ≤ R := by nlinarith [abs_nonneg (k j : ℝ), sq_abs (k j : ℝ)]
  have hM : R ≤ (⌈max R 0⌉ + 1 : ℤ) := by
    have : R ≤ max R 0 := le_max_left _ _
    have hceil : max R 0 ≤ (⌈max R 0⌉ : ℝ) := Int.le_ceil _
    push_cast; linarith
  have hbounds := abs_le.mp (habs.trans hM)
  exact ⟨by exact_mod_cast hbounds.1, by exact_mod_cast hbounds.2⟩

private def unitCube (d : ℕ) (k : Fin d → ℤ) : Set (Space (Fin d)) :=
  WithLp.ofLp ⁻¹' (Set.univ.pi fun j : Fin d => Set.Ico (k j : ℝ) ((k j : ℝ) + 1))

private lemma measurableSet_unitCube (d : ℕ) (k : Fin d → ℤ) : MeasurableSet (unitCube d k) :=
  (MeasurableSet.univ_pi fun _ => measurableSet_Ico).preimage (PiLp.continuous_ofLp 2 _).measurable

private lemma volume_unitCube (d : ℕ) (k : Fin d → ℤ) : volume (unitCube d k) = 1 := by
  have hmp := PiLp.volume_preserving_ofLp (Fin d)
  rw [unitCube, hmp.measure_preimage (MeasurableSet.univ_pi fun _ => measurableSet_Ico).nullMeasurableSet,
    volume_pi_pi]
  simp [Real.volume_Ico]

private lemma pairwiseDisjoint_unitCube (d : ℕ) :
    Set.PairwiseDisjoint (Set.univ : Set (Fin d → ℤ)) (unitCube d) := by
  intro k₁ _ k₂ _ hne
  rw [Function.onFun, Set.disjoint_left]
  intro x hx₁ hx₂
  apply hne; ext j
  have h1 := hx₁ j (Set.mem_univ j)
  have h2 := hx₂ j (Set.mem_univ j)
  simp only [Set.mem_Ico] at h1 h2
  have hlt1 : (k₁ j : ℝ) < (k₂ j : ℝ) + 1 := lt_of_le_of_lt h1.1 h2.2
  have hlt2 : (k₂ j : ℝ) < (k₁ j : ℝ) + 1 := lt_of_le_of_lt h2.1 h1.2
  have h1' : k₁ j < k₂ j + 1 := by exact_mod_cast hlt1
  have h2' : k₂ j < k₁ j + 1 := by exact_mod_cast hlt2
  omega

private lemma norm_sub_of_mem_unitCube {d : ℕ} {k : Fin d → ℤ} {x : Space (Fin d)}
    (hx : x ∈ unitCube d k) :
    ‖x - WithLp.toLp 2 (fun j : Fin d => (k j : ℝ))‖ ≤ Real.sqrt (d : ℝ) := by
  have hsq : ‖x - WithLp.toLp 2 (fun j : Fin d => (k j : ℝ))‖ ^ 2 ≤ (d : ℝ) := by
    rw [EuclideanSpace.norm_sq_eq]
    calc ∑ j : Fin d, ‖(x - WithLp.toLp 2 (fun i : Fin d => (k i : ℝ))) j‖ ^ 2
        ≤ ∑ _j : Fin d, (1 : ℝ) := by
          refine Finset.sum_le_sum fun j _ => ?_
          have hj := hx j (Set.mem_univ j)
          simp only [Set.mem_Ico] at hj
          simp only [PiLp.sub_apply, Real.norm_eq_abs, sq_abs]
          nlinarith
      _ = (d : ℝ) := by simp
  rw [← Real.sqrt_sq (norm_nonneg _)]
  exact Real.sqrt_le_sqrt hsq

/-- Exact integral of `‖x‖²` over `Metric.closedBall (0 : Space (Fin d)) S` via 1D Fubini layer-cake. -/
lemma ball_sq_integral {d : ℕ} (hd : 1 ≤ d) {S : ℝ} (hS : 0 ≤ S) :
    ∫ x in Metric.closedBall (0 : Space (Fin d)) S, ‖x‖ ^ 2 =
      ((d : ℝ) / ((d : ℝ) + 2)) * (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * S ^ (d + 2) := by
  classical
  have : Nontrivial (Space (Fin d)) := by
    refine ⟨⟨0, EuclideanSpace.basisFun (Fin d) ℝ ⟨0, hd⟩, ?_⟩⟩
    intro h
    have h1 := congr_arg (fun v : Space (Fin d) => v ⟨0, hd⟩) h
    simp [EuclideanSpace.basisFun_apply] at h1
  set ωd : ℝ := (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal
  have hvol_fin : volume (Metric.ball (0 : Space (Fin d)) 1) < ⊤ :=
    (isCompact_closedBall (0 : Space (Fin d)) 1).measure_lt_top.trans_le' (measure_mono Metric.ball_subset_closedBall)
  have hB_fin : volume (Metric.closedBall (0 : Space (Fin d)) S) < ⊤ :=
    (isCompact_closedBall (0 : Space (Fin d)) S).measure_lt_top
  rcases hS.eq_or_lt with rfl | hS_pos
  · have hzero : volume (Metric.closedBall (0 : Space (Fin d)) 0) = 0 := by
      rw [Metric.closedBall_zero]; exact measure_singleton 0
    rw [Measure.restrict_eq_zero.mpr hzero, integral_zero_measure]
    simp [zero_pow (by omega : d + 2 ≠ 0)]
  -- Layer-cake: for x ∈ closedBall 0 S, ‖x‖² = ∫ t in Ioc 0 (S²), 1_{t ≤ ‖x‖²}
  let K : Space (Fin d) × ℝ → ℝ := fun p =>
    if p.1 ∈ Metric.closedBall (0 : Space (Fin d)) S ∧ p.2 ∈ Set.Ioc 0 (S ^ 2) ∧ p.2 ≤ ‖p.1‖ ^ 2
    then 1 else 0
  let Bset : Set (Space (Fin d) × ℝ) :=
    (Metric.closedBall (0 : Space (Fin d)) S) ×ˢ Set.Ioc 0 (S ^ 2)
  have hK_meas : MeasurableSet {p : Space (Fin d) × ℝ |
      p.1 ∈ Metric.closedBall (0 : Space (Fin d)) S ∧ p.2 ∈ Set.Ioc 0 (S ^ 2) ∧ p.2 ≤ ‖p.1‖ ^ 2} :=
    (measurableSet_closedBall.preimage measurable_fst).inter
      ((measurableSet_Ioc.preimage measurable_snd).inter
        (measurableSet_le measurable_snd ((continuous_norm.pow 2).measurable.comp measurable_fst)))
  have hK_int : Integrable K (volume.prod volume) := by
    have hB_int : Integrable (Bset.indicator fun _ => (1 : ℝ)) (volume.prod volume) := by
      refine (integrable_indicator_iff (measurableSet_closedBall.prod measurableSet_Ioc)).mpr ?_
      exact integrableOn_const (hs := by
        rw [Measure.prod_prod, Real.volume_Ioc]
        exact (ENNReal.mul_lt_top hB_fin ENNReal.ofReal_lt_top).ne)
    refine hB_int.mono' (((aestronglyMeasurable_const (b := (1 : ℝ))).indicator hK_meas).congr (ae_of_all _ fun p => by
      simp only [K, Set.indicator, Set.mem_ofPred_eq])) (ae_of_all _ fun p => ?_)
    by_cases hp : p.1 ∈ Metric.closedBall (0 : Space (Fin d)) S ∧ p.2 ∈ Set.Ioc 0 (S ^ 2) ∧ p.2 ≤ ‖p.1‖ ^ 2
    · have hmem : p ∈ Bset := ⟨hp.1, hp.2.1⟩
      simp only [K, hp, and_self, ite_true, Set.indicator_of_mem hmem, norm_one, le_refl]
    · simp only [K, hp, ite_false, norm_zero]
      exact Set.indicator_nonneg (fun _ _ => zero_le_one) p
  have hLHS : (∫ x in Metric.closedBall (0 : Space (Fin d)) S, ‖x‖ ^ 2) =
      ∫ p : Space (Fin d) × ℝ, K p ∂(volume.prod volume) := by
    rw [integral_prod K hK_int, ← integral_indicator measurableSet_closedBall]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    dsimp only
    by_cases hx : x ∈ Metric.closedBall (0 : Space (Fin d)) S
    · rw [Set.indicator_of_mem hx]
      have hx_le : ‖x‖ ^ 2 ≤ S ^ 2 := by
        simp only [Metric.mem_closedBall, dist_zero_right] at hx
        nlinarith [norm_nonneg x]
      have hK_x : (fun t : ℝ => K (x, t)) = (Set.Ioc 0 (‖x‖ ^ 2)).indicator (fun _ => (1 : ℝ)) := by
        ext t
        by_cases ht : t ∈ Set.Ioc 0 (‖x‖ ^ 2)
        · have htS : t ∈ Set.Ioc 0 (S ^ 2) := ⟨ht.1, ht.2.trans hx_le⟩
          simp only [K, hx, htS, ht.2, and_self, ite_true, Set.indicator_of_mem ht]
        · rw [Set.indicator_of_notMem ht]
          have hnot : ¬(t ∈ Set.Ioc 0 (S ^ 2) ∧ t ≤ ‖x‖ ^ 2) := fun ⟨h1, h2⟩ => ht ⟨h1.1, h2⟩
          simp only [K, hx, hnot, and_false, ite_false]
      rw [hK_x, integral_indicator measurableSet_Ioc, setIntegral_const, smul_eq_mul, mul_one,
        Measure.real_def, Real.volume_Ioc, sub_zero, ENNReal.toReal_ofReal (sq_nonneg _)]
    · rw [Set.indicator_of_notMem hx]
      have : (fun t : ℝ => K (x, t)) = fun _ => 0 := by ext t; simp only [K, hx, false_and, ite_false]
      rw [this, integral_zero]
  rw [hLHS, integral_prod_symm K hK_int]
  have hinner : ∀ t : ℝ, (∫ x : Space (Fin d), K (x, t)) =
      (Set.Ioc 0 (S ^ 2)).indicator (fun s => ωd * (S ^ d - s ^ ((d : ℝ) / 2))) t := by
    intro t
    by_cases ht : t ∈ Set.Ioc 0 (S ^ 2)
    · rw [Set.indicator_of_mem ht]
      have ht_pos : 0 < t := ht.1
      have hsqrt_le : Real.sqrt t ≤ S := by
        rw [Real.sqrt_le_left hS]; exact ht.2
      have hset : {x : Space (Fin d) | t ≤ ‖x‖ ^ 2} = (Metric.ball (0 : Space (Fin d)) (Real.sqrt t))ᶜ := by
        ext x
        simp only [Set.mem_ofPred_eq, Set.mem_compl_iff, Metric.mem_ball, dist_zero_right, not_lt]
        constructor
        · intro h; rw [Real.sqrt_le_iff]; exact ⟨norm_nonneg x, h⟩
        · intro h; calc t = Real.sqrt t ^ 2 := (Real.sq_sqrt ht_pos.le).symm
            _ ≤ ‖x‖ ^ 2 := by nlinarith [Real.sqrt_nonneg t, norm_nonneg x]
      have hKt : (fun x : Space (Fin d) => K (x, t)) =
          (Metric.closedBall (0 : Space (Fin d)) S \ Metric.ball (0 : Space (Fin d)) (Real.sqrt t)).indicator
            (fun _ => (1 : ℝ)) := by
        ext x
        have hmem : (x ∈ Metric.closedBall (0 : Space (Fin d)) S ∧ t ≤ ‖x‖ ^ 2) ↔
            x ∈ Metric.closedBall (0 : Space (Fin d)) S \ Metric.ball (0 : Space (Fin d)) (Real.sqrt t) := by
          rw [Set.mem_sdiff, ← Set.mem_compl_iff, ← hset]; rfl
        by_cases hx : x ∈ Metric.closedBall (0 : Space (Fin d)) S \ Metric.ball (0 : Space (Fin d)) (Real.sqrt t)
        · rw [Set.indicator_of_mem hx]
          have h1 := hmem.mpr hx
          simp only [K, ht, h1.1, h1.2, and_self, ite_true]
        · rw [Set.indicator_of_notMem hx]
          have h1 : ¬(x ∈ Metric.closedBall (0 : Space (Fin d)) S ∧ t ≤ ‖x‖ ^ 2) := fun h => hx (hmem.mp h)
          by_cases h1a : x ∈ Metric.closedBall (0 : Space (Fin d)) S
          · have h1b : ¬(t ≤ ‖x‖ ^ 2) := fun h => h1 ⟨h1a, h⟩
            simp only [K, ht, h1a, h1b, and_false, ite_false]
          · simp only [K, h1a, false_and, ite_false]
      rw [hKt, integral_indicator (measurableSet_closedBall.diff measurableSet_ball),
        setIntegral_const, smul_eq_mul, mul_one, Measure.real_def]
      have hsub : Metric.ball (0 : Space (Fin d)) (Real.sqrt t) ⊆ Metric.closedBall (0 : Space (Fin d)) S :=
        Metric.ball_subset_closedBall.trans (Metric.closedBall_subset_closedBall hsqrt_le)
      have hfin_ball : volume (Metric.ball (0 : Space (Fin d)) (Real.sqrt t)) ≠ ⊤ :=
        ((measure_mono hsub).trans_lt hB_fin).ne
      rw [measure_sdiff hsub measurableSet_ball.nullMeasurableSet hfin_ball,
        ENNReal.toReal_sub_of_le (measure_mono hsub) hB_fin.ne,
        Measure.addHaar_closedBall volume 0 hS, Measure.addHaar_ball volume 0 (Real.sqrt_nonneg t),
        finrank_euclideanSpace_fin, ENNReal.toReal_mul, ENNReal.toReal_mul,
        ENNReal.toReal_ofReal (by positivity), ENNReal.toReal_ofReal (by positivity)]
      have hpow : (Real.sqrt t) ^ d = t ^ ((d : ℝ) / 2) := by
        rw [Real.sqrt_eq_rpow, ← Real.rpow_natCast, ← Real.rpow_mul ht_pos.le]
        congr 1; ring
      rw [hpow]; ring
    · rw [Set.indicator_of_notMem ht]
      have : (fun x : Space (Fin d) => K (x, t)) = fun _ => 0 := by ext x; simp only [K, ht, false_and, and_false, ite_false]
      rw [this, integral_zero]
  simp_rw [hinner]
  rw [integral_indicator measurableSet_Ioc, ← intervalIntegral.integral_of_le (sq_nonneg S),
    intervalIntegral.integral_const_mul]
  -- Evaluate ∫_0^{S²} (S^d - t^{d/2}) dt via FTC
  have hftc : ∫ s in (0 : ℝ)..(S ^ 2), (S ^ d - s ^ ((d : ℝ) / 2)) =
      ((d : ℝ) / ((d : ℝ) + 2)) * S ^ (d + 2) := by
    let G : ℝ → ℝ := fun s => S ^ d * s - (2 / ((d : ℝ) + 2)) * s ^ ((d : ℝ) / 2 + 1)
    have hG_deriv : ∀ s ∈ Set.uIcc (0 : ℝ) (S ^ 2),
        HasDerivAt G (S ^ d - s ^ ((d : ℝ) / 2)) s := fun s hs => by
      have hs0 : 0 ≤ s := by
        rw [Set.uIcc_of_le (sq_nonneg S)] at hs; exact hs.1
      have h1 : HasDerivAt (fun x : ℝ => S ^ d * x) (S ^ d) s := by
        simpa using (hasDerivAt_id' s).const_mul (S ^ d)
      have h2 : HasDerivAt (fun x : ℝ => x ^ ((d : ℝ) / 2 + 1))
          (((d : ℝ) / 2 + 1) * s ^ ((d : ℝ) / 2)) s := by
        have hp : 1 ≤ (d : ℝ) / 2 + 1 := by linarith [show (0 : ℝ) ≤ (d : ℝ) / 2 by positivity]
        simpa [add_sub_cancel_right] using Real.hasDerivAt_rpow_const (p := (d : ℝ) / 2 + 1) (x := s) (Or.inr hp)
      have h3 := h1.sub (h2.const_mul (2 / ((d : ℝ) + 2)))
      refine h3.congr_deriv ?_
      have hd2 : (d : ℝ) + 2 ≠ 0 := by positivity
      field_simp [hd2]
    have hcont : ContinuousOn (fun s : ℝ => S ^ d - s ^ ((d : ℝ) / 2)) (Set.uIcc 0 (S ^ 2)) :=
      continuousOn_const.sub (ContinuousOn.rpow_const continuousOn_id fun _ _ => Or.inr (by positivity))
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hG_deriv (hcont.intervalIntegrable)]
    have hG0 : G 0 = 0 := by
      simp only [G, mul_zero, zero_sub]
      rw [Real.zero_rpow (by positivity : (d : ℝ) / 2 + 1 ≠ 0), mul_zero, neg_zero]
    have hpowS : (S ^ 2) ^ ((d : ℝ) / 2 + 1) = S ^ (d + 2) := by
      rw [← Real.rpow_natCast S 2, ← Real.rpow_mul hS, ← Real.rpow_natCast S (d + 2)]
      congr 1; push_cast; ring
    have hS_pow : S ^ d * S ^ 2 = S ^ (d + 2) := by rw [← pow_add]
    rw [hG0, sub_zero]
    simp only [G, hpowS, hS_pow]
    have hd2 : (d : ℝ) + 2 ≠ 0 := by positivity
    field_simp [hd2]; ring
  rw [hftc]; ring

lemma latticeBall_card_lower {d : ℕ} (hd : 1 ≤ d) {R : ℝ} (hR : Real.sqrt (d : ℝ) ≤ R) :
    (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * (R - Real.sqrt (d : ℝ)) ^ d ≤
      ((latticeBall d R).card : ℝ) := by
  have : Nontrivial (Space (Fin d)) := ⟨⟨0, EuclideanSpace.basisFun (Fin d) ℝ ⟨0, hd⟩, fun h => by
    have := congr_arg (fun v : Space (Fin d) => v ⟨0, hd⟩) h
    simp [EuclideanSpace.basisFun_apply] at this⟩⟩
  have hR_nn : 0 ≤ R := (Real.sqrt_nonneg _).trans hR
  have hsub : Metric.ball (0 : Space (Fin d)) (R - Real.sqrt (d : ℝ)) ⊆
      ⋃ k ∈ latticeBall d R, unitCube d k := by
    intro x hx
    simp only [Metric.mem_ball, dist_zero_right] at hx
    let k : Fin d → ℤ := fun j => ⌊x j⌋
    have hx_cube : x ∈ unitCube d k := fun j _ => ⟨Int.floor_le (x j), Int.lt_floor_add_one (x j)⟩
    have hk_mem : k ∈ latticeBall d R := by
      rw [mem_latticeBall_iff hR_nn]
      let kv : Space (Fin d) := WithLp.toLp 2 (fun j => (k j : ℝ))
      have hnorm : ‖kv‖ ≤ R := by
        have h1 : ‖kv‖ ≤ ‖x‖ + ‖x - kv‖ := by
          have := norm_sub_le x (x - kv); simpa using this
        have h2 := norm_sub_of_mem_unitCube hx_cube
        linarith
      have hsq : ‖kv‖ ^ 2 ≤ R ^ 2 := by nlinarith [norm_nonneg kv]
      simpa [kv, EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs] using hsq
    exact Set.mem_biUnion hk_mem hx_cube
  have hmeas_le : volume (Metric.ball (0 : Space (Fin d)) (R - Real.sqrt (d : ℝ))) ≤
      ((latticeBall d R).card : ℝ≥0∞) := by
    calc volume (Metric.ball (0 : Space (Fin d)) (R - Real.sqrt (d : ℝ)))
        ≤ volume (⋃ k ∈ latticeBall d R, unitCube d k) := measure_mono hsub
      _ = ∑ k ∈ latticeBall d R, volume (unitCube d k) := by
          rw [measure_biUnion_finset (fun k₁ _ k₂ _ hne => pairwiseDisjoint_unitCube d (Set.mem_univ k₁) (Set.mem_univ k₂) hne)
            (fun k _ => measurableSet_unitCube d k)]
      _ = ((latticeBall d R).card : ℝ≥0∞) := by simp [volume_unitCube]
  rw [Measure.addHaar_ball volume 0 (sub_nonneg.mpr hR), finrank_euclideanSpace_fin] at hmeas_le
  have hfin : ENNReal.ofReal ((R - Real.sqrt (d : ℝ)) ^ d) * volume (Metric.ball (0 : Space (Fin d)) 1) < ⊤ :=
    ENNReal.mul_lt_top ENNReal.ofReal_lt_top
      ((measure_mono Metric.ball_subset_closedBall).trans_lt (isCompact_closedBall (0 : Space (Fin d)) 1).measure_lt_top)
  have htoReal := ENNReal.toReal_mono (ENNReal.natCast_ne_top _) hmeas_le
  rw [ENNReal.toReal_mul, ENNReal.toReal_ofReal (pow_nonneg (sub_nonneg.mpr hR) _),
    ENNReal.toReal_natCast, mul_comm] at htoReal
  exact htoReal

lemma latticeBall_card_upper {d : ℕ} {R : ℝ} (hR : 0 ≤ R) :
    ((latticeBall d R).card : ℝ) ≤
      (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * (R + Real.sqrt (d : ℝ)) ^ d := by
  have hsub : (⋃ k ∈ latticeBall d R, unitCube d k) ⊆
      Metric.closedBall (0 : Space (Fin d)) (R + Real.sqrt (d : ℝ)) := by
    intro x hx
    simp only [Set.mem_iUnion, exists_prop] at hx
    obtain ⟨k, hk, hx_cube⟩ := hx
    rw [mem_latticeBall_iff hR] at hk
    let kv : Space (Fin d) := WithLp.toLp 2 (fun j => (k j : ℝ))
    have hkv_norm : ‖kv‖ ≤ R := by
      have hsq : ‖kv‖ ^ 2 ≤ R ^ 2 := by
        simpa [kv, EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs] using hk
      nlinarith [norm_nonneg kv]
    simp only [Metric.mem_closedBall, dist_zero_right]
    have h1 : ‖x‖ ≤ ‖kv‖ + ‖x - kv‖ := by
      have := norm_add_le kv (x - kv); simpa using this
    linarith [norm_sub_of_mem_unitCube hx_cube]
  have hmeas_le : ((latticeBall d R).card : ℝ≥0∞) ≤
      volume (Metric.closedBall (0 : Space (Fin d)) (R + Real.sqrt (d : ℝ))) := by
    calc ((latticeBall d R).card : ℝ≥0∞)
        = ∑ k ∈ latticeBall d R, volume (unitCube d k) := by simp [volume_unitCube]
      _ = volume (⋃ k ∈ latticeBall d R, unitCube d k) :=
          (measure_biUnion_finset (fun k₁ _ k₂ _ hne => pairwiseDisjoint_unitCube d (Set.mem_univ k₁) (Set.mem_univ k₂) hne)
            (fun k _ => measurableSet_unitCube d k)).symm
      _ ≤ volume (Metric.closedBall (0 : Space (Fin d)) (R + Real.sqrt (d : ℝ))) := measure_mono hsub
  have hfin : volume (Metric.closedBall (0 : Space (Fin d)) (R + Real.sqrt (d : ℝ))) ≠ ⊤ :=
    (isCompact_closedBall (0 : Space (Fin d)) _).measure_lt_top.ne
  rw [Measure.addHaar_closedBall volume 0 (by positivity), finrank_euclideanSpace_fin] at hmeas_le hfin
  have htoReal := ENNReal.toReal_mono hfin hmeas_le
  rw [ENNReal.toReal_mul, ENNReal.toReal_ofReal (by positivity), ENNReal.toReal_natCast, mul_comm] at htoReal
  exact htoReal

lemma latticeBall_sq_sum_upper {d : ℕ} (hd : 1 ≤ d) {R : ℝ} (hR : 0 ≤ R) :
    (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2) ≤
      ((d : ℝ) / ((d : ℝ) + 2)) * (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal *
        (R + Real.sqrt (d : ℝ)) ^ (d + 2) +
      (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * (R + Real.sqrt (d : ℝ)) ^ d *
        (2 * Real.sqrt (d : ℝ) * (R + Real.sqrt (d : ℝ)) + (d : ℝ)) := by
  set S : ℝ := R + Real.sqrt (d : ℝ)
  have hS : 0 ≤ S := by positivity
  set E : ℝ := 2 * Real.sqrt (d : ℝ) * S + (d : ℝ)
  have hcube_le : ∀ k ∈ latticeBall d R,
      (∑ j : Fin d, (k j : ℝ) ^ 2) ≤ (∫ x in unitCube d k, ‖x‖ ^ 2) + E := by
    intro k hk
    rw [mem_latticeBall_iff hR] at hk
    let kv : Space (Fin d) := WithLp.toLp 2 (fun j => (k j : ℝ))
    have hkv_sq : ∑ j : Fin d, (k j : ℝ) ^ 2 = ‖kv‖ ^ 2 := by
      simp [kv, EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs]
    have hkv_norm : ‖kv‖ ≤ R := by nlinarith [norm_nonneg kv]
    have hpt : ∀ x ∈ unitCube d k, ‖kv‖ ^ 2 ≤ ‖x‖ ^ 2 + E := by
      intro x hx
      have hdiff := norm_sub_of_mem_unitCube hx
      have h1 : ‖kv‖ ≤ ‖x‖ + Real.sqrt (d : ℝ) := by
        have := norm_sub_le x (x - kv); simp at this; linarith
      have h2 : ‖x‖ ≤ S := by
        have := norm_add_le kv (x - kv); simp at this; linarith
      have hsq : ‖kv‖ ^ 2 ≤ (‖x‖ + Real.sqrt (d : ℝ)) ^ 2 := by
        nlinarith [norm_nonneg kv, norm_nonneg x, Real.sqrt_nonneg (d : ℝ)]
      have hsq_d : Real.sqrt (d : ℝ) ^ 2 = (d : ℝ) := Real.sq_sqrt (Nat.cast_nonneg d)
      nlinarith [Real.sqrt_nonneg (d : ℝ)]
    have hcube_fin : volume (unitCube d k) < ⊤ := by rw [volume_unitCube]; exact ENNReal.one_lt_top
    have hint_const : IntegrableOn (fun _ : Space (Fin d) => ‖kv‖ ^ 2) (unitCube d k) volume :=
      integrableOn_const (hs := hcube_fin.ne)
    have hint_sq : IntegrableOn (fun x : Space (Fin d) => ‖x‖ ^ 2) (unitCube d k) volume := by
      have hsub : unitCube d k ⊆ Metric.closedBall (0 : Space (Fin d)) S := fun x hx => by
        simp only [Metric.mem_closedBall, dist_zero_right]
        have := norm_add_le kv (x - kv); simp at this
        linarith [norm_sub_of_mem_unitCube hx]
      exact ((continuous_norm.pow 2).continuousOn.integrableOn_compact
        (isCompact_closedBall (0 : Space (Fin d)) S)).mono_set hsub
    have hint_norm : IntegrableOn (fun x : Space (Fin d) => ‖x‖ ^ 2 + E) (unitCube d k) volume :=
      hint_sq.add (integrableOn_const (hs := hcube_fin.ne))
    have hint_le : ∫ _x in unitCube d k, ‖kv‖ ^ 2 ≤ ∫ x in unitCube d k, (‖x‖ ^ 2 + E) :=
      setIntegral_mono_on hint_const hint_norm (measurableSet_unitCube d k) hpt
    rw [setIntegral_const, smul_eq_mul, Measure.real_def, volume_unitCube, ENNReal.toReal_one, one_mul,
      integral_add hint_sq (integrableOn_const (C := E) (hs := hcube_fin.ne)),
      setIntegral_const, smul_eq_mul, Measure.real_def, volume_unitCube, ENNReal.toReal_one, one_mul] at hint_le
    rw [hkv_sq]; exact hint_le
  have hsum_le : (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2) ≤
      (∑ k ∈ latticeBall d R, ∫ x in unitCube d k, ‖x‖ ^ 2) + ((latticeBall d R).card : ℝ) * E := by
    calc ∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2
        ≤ ∑ k ∈ latticeBall d R, ((∫ x in unitCube d k, ‖x‖ ^ 2) + E) :=
          Finset.sum_le_sum hcube_le
      _ = (∑ k ∈ latticeBall d R, ∫ x in unitCube d k, ‖x‖ ^ 2) + ((latticeBall d R).card : ℝ) * E := by
          rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul]
  have hunion_sub : (⋃ k ∈ latticeBall d R, unitCube d k) ⊆ Metric.closedBall (0 : Space (Fin d)) S := by
    intro x hx
    simp only [Set.mem_iUnion, exists_prop] at hx
    obtain ⟨k, hk, hx_cube⟩ := hx
    rw [mem_latticeBall_iff hR] at hk
    let kv : Space (Fin d) := WithLp.toLp 2 (fun j => (k j : ℝ))
    have hkv_norm : ‖kv‖ ≤ R := by
      have hsq : ‖kv‖ ^ 2 ≤ R ^ 2 := by simpa [kv, EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs] using hk
      nlinarith [norm_nonneg kv]
    simp only [Metric.mem_closedBall, dist_zero_right]
    have := norm_add_le kv (x - kv); simp at this; linarith [norm_sub_of_mem_unitCube hx_cube]
  have hint_ball : IntegrableOn (fun x : Space (Fin d) => ‖x‖ ^ 2) (Metric.closedBall (0 : Space (Fin d)) S) volume :=
    (continuous_norm.pow 2).continuousOn.integrableOn_compact (isCompact_closedBall (0 : Space (Fin d)) S)
  have hint_union : (∑ k ∈ latticeBall d R, ∫ x in unitCube d k, ‖x‖ ^ 2) ≤
      ∫ x in Metric.closedBall (0 : Space (Fin d)) S, ‖x‖ ^ 2 := by
    rw [← integral_biUnion_finset (latticeBall d R) (fun k _ => measurableSet_unitCube d k)
      (fun k₁ _ k₂ _ hne => pairwiseDisjoint_unitCube d (Set.mem_univ k₁) (Set.mem_univ k₂) hne)
      (fun k hk => hint_ball.mono_set (fun x hx => hunion_sub (Set.mem_biUnion hk hx)))]
    exact setIntegral_mono_set hint_ball (ae_of_all _ fun x => sq_nonneg _) (Eventually.of_forall hunion_sub)
  have hcard_le := latticeBall_card_upper (d := d) hR
  have hE_nn : 0 ≤ E := by positivity
  calc ∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2
      ≤ (∫ x in Metric.closedBall (0 : Space (Fin d)) S, ‖x‖ ^ 2) + ((latticeBall d R).card : ℝ) * E :=
        hsum_le.trans (by linarith)
    _ ≤ ((d : ℝ) / ((d : ℝ) + 2)) * (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * S ^ (d + 2) +
        (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal * S ^ d * E := by
        rw [ball_sq_integral hd hS]
        have := mul_le_mul_of_nonneg_right hcard_le hE_nn
        linarith

/-- Parameter selection for the narrow-band cubic Fourier RDM:
produces `η ∈ (0, 1/4)`, `a > 1`, `R > √d`, `α > 0` with `Λ = latticeBall d R` nonempty,
`(2α)^d * a / (q * (1 - 2η)) = Λ.card`, and total semiclassical coefficient `≤ (1 + ε) q^{-2/d} c_TF(d)`. -/
lemma exists_semiclassical_params {d q : ℕ} (hd : 2 ≤ d) (hq : 1 ≤ q) {ε : ℝ} (hε : 0 < ε) :
    ∃ (η a R α : ℝ),
      0 < η ∧ η < 1 / 4 ∧ 1 < a ∧ Real.sqrt (d : ℝ) < R ∧ 0 < α ∧
      0 < (latticeBall d R).card ∧
      (2 * α) ^ d * a / ((q : ℝ) * (1 - 2 * η)) = ((latticeBall d R).card : ℝ) ∧
      a ^ (2 / (d : ℝ)) *
        ((1 / (2 * ((latticeBall d R).card : ℝ))) * (2 * Real.pi / (2 * α)) ^ 2 *
          (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2) +
          (d : ℝ) * CpsiPos ^ 2 / α ^ 2) ≤
        (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d := by
  have hd1 : 1 ≤ d := by omega
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  have hq_pos : (0 : ℝ) < (q : ℝ) := by positivity
  set ωd : ℝ := (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal
  have hω_pos : 0 < ωd := by
    have hpos : 0 < volume (Metric.ball (0 : Space (Fin d)) 1) :=
      Metric.isOpen_ball.measure_pos volume ⟨0, Metric.mem_ball_self one_pos⟩
    have hfin : volume (Metric.ball (0 : Space (Fin d)) 1) < ⊤ :=
      (measure_mono Metric.ball_subset_closedBall).trans_lt (isCompact_closedBall (0 : Space (Fin d)) 1).measure_lt_top
    exact ENNReal.toReal_pos hpos.ne' hfin.ne
  have hcTF_pos : 0 < thomasFermiConstant d := by
    unfold thomasFermiConstant
    have : 0 < ωd ^ (-2 / (d : ℝ)) := Real.rpow_pos_of_pos hω_pos _
    have hpi : 0 < Real.pi := Real.pi_pos
    positivity
  -- Step 1: Choose η ∈ (0, 1/4) and a > 1 close to 1 so a^(4/d) * (1 - 2η)^(-2/d) ≤ 1 + ε / 4
  have h_tend_a : Tendsto (fun t : ℝ => t ^ (4 / (d : ℝ))) (nhds 1) (nhds 1) := by
    simpa using (Real.continuousAt_rpow_const (x := (1 : ℝ)) (q := 4 / (d : ℝ)) (Or.inl one_ne_zero)).tendsto
  have h_ev_a := (tendsto_order.mp h_tend_a).2 (1 + ε / 8) (by linarith)
  rw [Metric.eventually_nhds_iff] at h_ev_a
  obtain ⟨δa, hδa_pos, hδa⟩ := h_ev_a
  let a : ℝ := 1 + δa / 2
  have ha1 : 1 < a := by simp only [a]; linarith
  have ha_pos : 0 < a := by linarith
  have ha_pow : a ^ (4 / (d : ℝ)) < 1 + ε / 8 := hδa (by
    simp only [a, Real.dist_eq, add_sub_cancel_left, abs_of_pos (half_pos hδa_pos)]; linarith)
  have h_tend_η : Tendsto (fun t : ℝ => (1 - 2 * t) ^ (-2 / (d : ℝ))) (nhds 0) (nhds 1) := by
    have h1 : Tendsto (fun t : ℝ => 1 - 2 * t) (nhds 0) (nhds 1) := by
      simpa using (tendsto_const_nhds (x := (1 : ℝ)) (f := nhds (0 : ℝ))).sub ((tendsto_id (α := ℝ)).const_mul 2)
    have h2 : ContinuousAt (fun s : ℝ => s ^ (-2 / (d : ℝ))) 1 :=
      Real.continuousAt_rpow_const (x := (1 : ℝ)) (q := -2 / (d : ℝ)) (Or.inl one_ne_zero)
    have h3 := h2.tendsto.comp h1
    simpa only [Function.comp_def, Real.one_rpow] using h3
  have h_ev_η := (tendsto_order.mp h_tend_η).2 ((1 + ε / 4) / (1 + ε / 8)) (by
    change 1 < _; rw [one_lt_div (by linarith)]; linarith)
  rw [Metric.eventually_nhds_iff] at h_ev_η
  obtain ⟨δη, hδη_pos, hδη⟩ := h_ev_η
  let η : ℝ := min (δη / 2) (1 / 8)
  have hη_pos : 0 < η := lt_min (half_pos hδη_pos) (by norm_num)
  have hη_lt : η < 1 / 4 := lt_of_le_of_lt (min_le_right _ _) (by norm_num)
  have h12η_pos : 0 < 1 - 2 * η := by linarith
  have hη_pow : (1 - 2 * η) ^ (-2 / (d : ℝ)) < (1 + ε / 4) / (1 + ε / 8) :=
    hδη (by
      rw [Real.dist_eq, sub_zero, abs_of_pos hη_pos]
      exact lt_of_le_of_lt (min_le_left _ _) (by linarith))
  have haη_prod : a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ)) ≤ 1 + ε / 4 := by
    have h1 : a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ)) <
        (1 + ε / 8) * ((1 + ε / 4) / (1 + ε / 8)) :=
      mul_lt_mul'' ha_pow hη_pow (Real.rpow_pos_of_pos ha_pos _).le (Real.rpow_pos_of_pos h12η_pos _).le
    rw [mul_div_cancel₀ _ (by linarith : 1 + ε / 8 ≠ 0)] at h1
    exact h1.le
  -- Step 2: Show the asymptotic upper bound on R → ∞ converges to the exact TF constant!
  set sd : ℝ := Real.sqrt (d : ℝ)
  have hsd_nn : 0 ≤ sd := Real.sqrt_nonneg _
  -- Define ratio f(R) for R > sd:
  -- Ratio 1: ((R + sd)/(R - sd))^(d + 2) + ((d + 2)/d) * ((R + sd)/(R - sd))^d * (2*sd*(R+sd) + d)/(R - sd)^2 → 1
  -- Ratio 2: (a^(2/d) * d * CpsiPos^2) / (α(R)^2) → 0 since α(R) ≥ c * (R - sd) → ∞
  have htend_ratio : Tendsto (fun R : ℝ =>
      ((R + sd) / (R - sd)) ^ (d + 2) +
      (((d : ℝ) + 2) / (d : ℝ)) * ((R + sd) / (R - sd)) ^ d *
        ((2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2)) atTop (nhds 1) := by
    have hq1 : Tendsto (fun R : ℝ => (R + sd) / (R - sd)) atTop (nhds 1) := by
      have hrew : ∀ᶠ R : ℝ in atTop, (R + sd) / (R - sd) = (1 + sd / R) / (1 - sd / R) := by
        filter_upwards [eventually_gt_atTop (max sd 1)] with R hR
        have hR0 : R ≠ 0 := by linarith [le_max_right sd 1]
        have hsub0 : R - sd ≠ 0 := by linarith [le_max_left sd 1]
        field_simp [hR0, hsub0]
      refine Tendsto.congr' (hrew.mono fun _ h => h.symm) ?_
      have hsdR : Tendsto (fun R : ℝ => sd / R) atTop (nhds 0) :=
        tendsto_const_nhds.div_atTop tendsto_id
      have hnum : Tendsto (fun R : ℝ => 1 + sd / R) atTop (nhds 1) := by simpa using tendsto_const_nhds.add hsdR
      have hden : Tendsto (fun R : ℝ => 1 - sd / R) atTop (nhds 1) := by simpa using tendsto_const_nhds.sub hsdR
      have hdiv := hnum.div hden one_ne_zero
      rw [div_one] at hdiv
      exact hdiv
    have hq2 : Tendsto (fun R : ℝ => (2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2) atTop (nhds 0) := by
      have hrew : ∀ᶠ R : ℝ in atTop, (2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2 =
          (2 * sd / R + (2 * sd ^ 2 + (d : ℝ)) / R ^ 2) / (1 - sd / R) ^ 2 := by
        filter_upwards [eventually_gt_atTop (max sd 1)] with R hR
        have hR0 : R ≠ 0 := by linarith [le_max_right sd 1]
        have hsub0 : R - sd ≠ 0 := by linarith [le_max_left sd 1]
        field_simp [hR0, hsub0]; ring
      refine Tendsto.congr' (hrew.mono fun _ h => h.symm) ?_
      have hsdR : Tendsto (fun R : ℝ => sd / R) atTop (nhds 0) := tendsto_const_nhds.div_atTop tendsto_id
      have h1 : Tendsto (fun R : ℝ => 2 * sd / R) atTop (nhds 0) := tendsto_const_nhds.div_atTop tendsto_id
      have h2 : Tendsto (fun R : ℝ => (2 * sd ^ 2 + (d : ℝ)) / R ^ 2) atTop (nhds 0) :=
        tendsto_const_nhds.div_atTop (tendsto_pow_atTop (by norm_num : 2 ≠ 0))
      have hden : Tendsto (fun R : ℝ => (1 - sd / R) ^ 2) atTop (nhds 1) := by
        simpa using ((tendsto_const_nhds (x := (1 : ℝ))).sub hsdR).pow 2
      have hdiv := (h1.add h2).div hden one_ne_zero
      rw [add_zero, zero_div] at hdiv
      exact hdiv
    have hp1 : Tendsto (fun R : ℝ => ((R + sd) / (R - sd)) ^ (d + 2)) atTop (nhds 1) := by
      simpa using hq1.pow (d + 2)
    have hp2 : Tendsto (fun R : ℝ => (((d : ℝ) + 2) / (d : ℝ)) * ((R + sd) / (R - sd)) ^ d *
        ((2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2)) atTop (nhds 0) := by
      simpa using ((hq1.pow d).const_mul (((d : ℝ) + 2) / (d : ℝ))).mul hq2
    simpa using hp1.add hp2
  have htarget_pos : 0 < (1 + ε / 2) / (1 + ε / 4) := div_pos (by linarith) (by linarith)
  have htarget_gt1 : 1 < (1 + ε / 2) / (1 + ε / 4) := by rw [one_lt_div (by linarith)]; linarith
  have hev1 := (tendsto_order.mp htend_ratio).2 ((1 + ε / 2) / (1 + ε / 4)) htarget_gt1
  rw [eventually_atTop] at hev1
  obtain ⟨R₁, hR₁⟩ := hev1
  -- Also choose R₂ large so that the localization error a^(2/d) * d * CpsiPos^2 / α^2 ≤ (ε/2) * q^(-2/d) * c_TF(d)
  set cα : ℝ := ((q : ℝ) * (1 - 2 * η) * ωd / a) ^ (1 / (d : ℝ)) / 2
  have hcα_pos : 0 < cα := by
    have : 0 < (q : ℝ) * (1 - 2 * η) * ωd / a := by positivity
    exact div_pos (Real.rpow_pos_of_pos this _) two_pos
  set locErrTarget : ℝ := (ε / 2) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d
  have hloc_pos : 0 < locErrTarget := by
    have : 0 < (q : ℝ) ^ (-2 / (d : ℝ)) := Real.rpow_pos_of_pos hq_pos _
    positivity
  set R₂ : ℝ := sd + Real.sqrt (a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget) / cα + 1
  set R : ℝ := max (max R₁ R₂) (sd + 1)
  have hR_gt_sd : sd < R := by
    have : sd + 1 ≤ R := le_max_right _ _
    linarith
  have hR_ge_R1 : R₁ ≤ R := (le_max_left _ _).trans (le_max_left _ _)
  have hR_ge_R2 : R₂ ≤ R := (le_max_right _ _).trans (le_max_left _ _)
  have hR_nn : 0 ≤ R := hsd_nn.trans hR_gt_sd.le
  have hRsub_pos : 0 < R - sd := by linarith
  -- Card lower bound gives card > 0
  have hcard_lower : ωd * (R - sd) ^ d ≤ ((latticeBall d R).card : ℝ) :=
    latticeBall_card_lower hd1 hR_gt_sd.le
  have hcard_pos_real : (0 : ℝ) < ((latticeBall d R).card : ℝ) :=
    lt_of_lt_of_le (by positivity) hcard_lower
  have hcard_pos : 0 < (latticeBall d R).card := by exact_mod_cast hcard_pos_real
  -- Define α from (2α)^d * a / (q * (1 - 2η)) = Λ.card
  let α : ℝ := ((q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a) ^ (1 / (d : ℝ)) / 2
  have hα_pos : 0 < α := by
    have : 0 < (q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a := by positivity
    exact div_pos (Real.rpow_pos_of_pos this _) two_pos
  have h2α_pow_d : (2 * α) ^ d = (q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a := by
    have h2α : 2 * α = ((q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a) ^ (1 / (d : ℝ)) := by
      simp only [α]; ring
    rw [h2α, ← Real.rpow_natCast, ← Real.rpow_mul (by positivity : 0 ≤ (q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a),
      one_div_mul_cancel hd_pos.ne', Real.rpow_one]
  have hα_exact : (2 * α) ^ d * a / ((q : ℝ) * (1 - 2 * η)) = ((latticeBall d R).card : ℝ) := by
    rw [h2α_pow_d]
    have hne1 : a ≠ 0 := ha_pos.ne'
    have hne2 : (q : ℝ) * (1 - 2 * η) ≠ 0 := by positivity
    field_simp [hne1, hne2]
  -- Lower bound on α: α ≥ cα * (R - sd)
  have hα_lower : cα * (R - sd) ≤ α := by
    have h1 : (q : ℝ) * (1 - 2 * η) * (ωd * (R - sd) ^ d) / a ≤
        (q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a := by
      have : 0 ≤ (q : ℝ) * (1 - 2 * η) / a := by positivity
      calc (q : ℝ) * (1 - 2 * η) * (ωd * (R - sd) ^ d) / a
          = ((q : ℝ) * (1 - 2 * η) / a) * (ωd * (R - sd) ^ d) := by ring
        _ ≤ ((q : ℝ) * (1 - 2 * η) / a) * ((latticeBall d R).card : ℝ) :=
            mul_le_mul_of_nonneg_left hcard_lower this
        _ = (q : ℝ) * (1 - 2 * η) * ((latticeBall d R).card : ℝ) / a := by ring
    have h2 := Real.rpow_le_rpow (by positivity) h1 (by positivity : (0 : ℝ) ≤ 1 / (d : ℝ))
    have hLHS_simp : ((q : ℝ) * (1 - 2 * η) * (ωd * (R - sd) ^ d) / a) ^ (1 / (d : ℝ)) =
        ((q : ℝ) * (1 - 2 * η) * ωd / a) ^ (1 / (d : ℝ)) * (R - sd) := by
      rw [show (q : ℝ) * (1 - 2 * η) * (ωd * (R - sd) ^ d) / a =
          ((q : ℝ) * (1 - 2 * η) * ωd / a) * (R - sd) ^ d by ring,
        Real.mul_rpow (by positivity) (by positivity), ← Real.rpow_natCast (R - sd) d,
        ← Real.rpow_mul hRsub_pos.le, mul_one_div_cancel hd_pos.ne', Real.rpow_one]
    rw [hLHS_simp] at h2
    simp only [cα, α]; linarith
  -- Localization error bound: a^(2/d) * d * CpsiPos^2 / α^2 ≤ (ε/2) * q^(-2/d) * c_TF(d)
  have hloc_bound : a ^ (2 / (d : ℝ)) * ((d : ℝ) * CpsiPos ^ 2 / α ^ 2) ≤ locErrTarget := by
    have hRsub_ge : Real.sqrt (a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget) / cα ≤ R - sd := by
      have : R₂ ≤ R := hR_ge_R2; simp only [R₂] at this; linarith
    have hα_ge : Real.sqrt (a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget) ≤ α := by
      have := mul_le_mul_of_nonneg_left hRsub_ge hcα_pos.le
      rw [mul_div_cancel₀ _ hcα_pos.ne'] at this
      exact this.trans hα_lower
    have hsq_le : a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget ≤ α ^ 2 := by
      have hnn : 0 ≤ a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget := by
        have := Real.rpow_pos_of_pos ha_pos (2 / (d : ℝ)); positivity
      rw [← Real.sq_sqrt hnn]
      nlinarith [Real.sqrt_nonneg (a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / locErrTarget)]
    rw [div_le_iff₀ hloc_pos] at hsq_le
    rw [show a ^ (2 / (d : ℝ)) * ((d : ℝ) * CpsiPos ^ 2 / α ^ 2) =
        a ^ (2 / (d : ℝ)) * (d : ℝ) * CpsiPos ^ 2 / α ^ 2 by ring,
      div_le_iff₀ (sq_pos_of_pos hα_pos)]
    linarith
  -- Momentum term bound: ≤ (1 + ε/2) * q^(-2/d) * c_TF(d)
  have hmom_bound : a ^ (2 / (d : ℝ)) *
      ((1 / (2 * ((latticeBall d R).card : ℝ))) * (2 * Real.pi / (2 * α)) ^ 2 *
        (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2)) ≤
      (1 + ε / 2) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d := by
    set Lcard : ℝ := ((latticeBall d R).card : ℝ)
    have h2α_sq : (2 * α) ^ (-2 : ℝ) =
        (q : ℝ) ^ (-2 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ)) *
          Lcard ^ (-2 / (d : ℝ)) * a ^ (2 / (d : ℝ)) := by
      have h2α_eq : 2 * α = ((q : ℝ) * (1 - 2 * η) * Lcard / a) ^ (1 / (d : ℝ)) := by
        simp only [α, Lcard]; ring
      rw [h2α_eq, ← Real.rpow_mul (by positivity : 0 ≤ (q : ℝ) * (1 - 2 * η) * Lcard / a)]
      have hexp : 1 / (d : ℝ) * (-2 : ℝ) = -2 / (d : ℝ) := by ring
      rw [hexp, Real.div_rpow (by positivity) ha_pos.le,
        Real.mul_rpow (by positivity) hcard_pos_real.le,
        Real.mul_rpow hq_pos.le h12η_pos.le,
        div_eq_mul_inv, ← Real.rpow_neg ha_pos.le, neg_div, neg_neg]
    have hcoeff : a ^ (2 / (d : ℝ)) * ((1 / (2 * Lcard)) * (2 * Real.pi / (2 * α)) ^ 2) =
        (a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ))) * (q : ℝ) ^ (-2 / (d : ℝ)) *
          (2 * Real.pi ^ 2) * Lcard ^ (-(1 + 2 / (d : ℝ))) := by
      have h2α_inv : ((2 * α) ^ 2)⁻¹ = (2 * α) ^ (-2 : ℝ) := by
        rw [Real.rpow_neg (by positivity : 0 ≤ 2 * α), show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, Real.rpow_natCast]
      have hLcard_pow : Lcard⁻¹ * Lcard ^ (-2 / (d : ℝ)) = Lcard ^ (-(1 + 2 / (d : ℝ))) := by
        rw [← Real.rpow_neg_one Lcard, ← Real.rpow_add hcard_pos_real]
        congr 1; ring
      have ha_pow4 : a ^ (2 / (d : ℝ)) * a ^ (2 / (d : ℝ)) = a ^ (4 / (d : ℝ)) := by
        rw [← Real.rpow_add ha_pos]; congr 1; ring
      calc a ^ (2 / (d : ℝ)) * ((1 / (2 * Lcard)) * (2 * Real.pi / (2 * α)) ^ 2)
          = a ^ (2 / (d : ℝ)) * (2 * Real.pi ^ 2) * Lcard⁻¹ * ((2 * α) ^ 2)⁻¹ := by
              have hne : 2 * α ≠ 0 := by positivity
              field_simp [hcard_pos_real.ne', hne]
        _ = a ^ (2 / (d : ℝ)) * (2 * Real.pi ^ 2) * Lcard⁻¹ *
              ((q : ℝ) ^ (-2 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ)) * Lcard ^ (-2 / (d : ℝ)) * a ^ (2 / (d : ℝ))) := by
              rw [h2α_inv, h2α_sq]
        _ = (a ^ (2 / (d : ℝ)) * a ^ (2 / (d : ℝ))) * (1 - 2 * η) ^ (-2 / (d : ℝ)) *
              (q : ℝ) ^ (-2 / (d : ℝ)) * (2 * Real.pi ^ 2) * (Lcard⁻¹ * Lcard ^ (-2 / (d : ℝ))) := by ring
        _ = (a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ))) * (q : ℝ) ^ (-2 / (d : ℝ)) *
              (2 * Real.pi ^ 2) * Lcard ^ (-(1 + 2 / (d : ℝ))) := by rw [ha_pow4, hLcard_pow]
    -- Bound Lcard^{-(1+2/d)} * ∑ ‖k‖² ≤ ((1 + ε/2)/(1 + ε/4)) * (d/(d+2)) * ω^(-2/d)
    have hLcard_pow_le : Lcard ^ (-(1 + 2 / (d : ℝ))) ≤
        (ωd * (R - sd) ^ d) ^ (-(1 + 2 / (d : ℝ))) :=
      Real.rpow_le_rpow_of_nonpos (by positivity) hcard_lower (by
        have : 0 ≤ 1 + 2 / (d : ℝ) := by positivity
        linarith)
    have hdenom_simp : (ωd * (R - sd) ^ d) ^ (-(1 + 2 / (d : ℝ))) =
        ωd ^ (-1 - 2 / (d : ℝ)) * ((R - sd) ^ (d + 2))⁻¹ := by
      rw [Real.mul_rpow hω_pos.le (by positivity),
        ← Real.rpow_natCast (R - sd) d, ← Real.rpow_mul hRsub_pos.le]
      have h1 : (d : ℝ) * -(1 + 2 / (d : ℝ)) = -((d + 2 : ℕ) : ℝ) := by
        push_cast; field_simp [hd_pos.ne']
      rw [h1, Real.rpow_neg hRsub_pos.le, Real.rpow_natCast]
      congr 1; ring
    have hsq_le := latticeBall_sq_sum_upper hd1 hR_nn
    have hsum_nn : 0 ≤ ∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2 :=
      Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hrat_lt : ((R + sd) / (R - sd)) ^ (d + 2) +
        (((d : ℝ) + 2) / (d : ℝ)) * ((R + sd) / (R - sd)) ^ d *
          ((2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2) < (1 + ε / 2) / (1 + ε / 4) := hR₁ R hR_ge_R1
    have hprod_bound : Lcard ^ (-(1 + 2 / (d : ℝ))) *
        (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2) ≤
        ((1 + ε / 2) / (1 + ε / 4)) * ((d : ℝ) / ((d : ℝ) + 2)) * ωd ^ (-2 / (d : ℝ)) := by
      have hstep1 : Lcard ^ (-(1 + 2 / (d : ℝ))) *
          (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2) ≤
          (ωd ^ (-1 - 2 / (d : ℝ)) * ((R - sd) ^ (d + 2))⁻¹) *
            (((d : ℝ) / ((d : ℝ) + 2)) * ωd * (R + sd) ^ (d + 2) +
              ωd * (R + sd) ^ d * (2 * sd * (R + sd) + (d : ℝ))) := by
        rw [← hdenom_simp]
        exact mul_le_mul hLcard_pow_le hsq_le hsum_nn (Real.rpow_nonneg (by positivity) _)
      have hω_simp : ωd ^ (-1 - 2 / (d : ℝ)) * ωd = ωd ^ (-2 / (d : ℝ)) := by
        conv_lhs => arg 2; rw [← Real.rpow_one ωd]
        rw [← Real.rpow_add hω_pos]
        congr 1; ring
      have hstep2 : (ωd ^ (-1 - 2 / (d : ℝ)) * ((R - sd) ^ (d + 2))⁻¹) *
            (((d : ℝ) / ((d : ℝ) + 2)) * ωd * (R + sd) ^ (d + 2) +
              ωd * (R + sd) ^ d * (2 * sd * (R + sd) + (d : ℝ))) =
          (((R + sd) / (R - sd)) ^ (d + 2) +
            (((d : ℝ) + 2) / (d : ℝ)) * ((R + sd) / (R - sd)) ^ d *
              ((2 * sd * (R + sd) + (d : ℝ)) / (R - sd) ^ 2)) *
            ((d : ℝ) / ((d : ℝ) + 2)) * ωd ^ (-2 / (d : ℝ)) := by
        have hd2 : (d : ℝ) + 2 ≠ 0 := by positivity
        have hRne : R - sd ≠ 0 := hRsub_pos.ne'
        rw [← hω_simp]
        rw [div_pow, div_pow, pow_add (R - sd) d 2]
        field_simp [hd_pos.ne', hd2, hRne]
      rw [hstep2] at hstep1
      exact hstep1.trans (mul_le_mul_of_nonneg_right
        (mul_le_mul_of_nonneg_right hrat_lt.le (by positivity))
        (Real.rpow_pos_of_pos hω_pos _).le)
    rw [← mul_assoc, hcoeff]
    have hq_nn : 0 ≤ (q : ℝ) ^ (-2 / (d : ℝ)) := (Real.rpow_pos_of_pos hq_pos _).le
    have haη_nn : 0 ≤ a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ)) :=
      mul_nonneg (Real.rpow_pos_of_pos ha_pos _).le (Real.rpow_pos_of_pos h12η_pos _).le
    calc (a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ))) * (q : ℝ) ^ (-2 / (d : ℝ)) *
          (2 * Real.pi ^ 2) * Lcard ^ (-(1 + 2 / (d : ℝ))) *
          (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2)
        = (a ^ (4 / (d : ℝ)) * (1 - 2 * η) ^ (-2 / (d : ℝ))) * (q : ℝ) ^ (-2 / (d : ℝ)) *
          (2 * Real.pi ^ 2) * (Lcard ^ (-(1 + 2 / (d : ℝ))) *
            (∑ k ∈ latticeBall d R, ∑ j : Fin d, (k j : ℝ) ^ 2)) := by ring
      _ ≤ (1 + ε / 4) * (q : ℝ) ^ (-2 / (d : ℝ)) * (2 * Real.pi ^ 2) *
          (((1 + ε / 2) / (1 + ε / 4)) * ((d : ℝ) / ((d : ℝ) + 2)) * ωd ^ (-2 / (d : ℝ))) := by
          refine mul_le_mul ?_ hprod_bound (mul_nonneg (Real.rpow_nonneg hcard_pos_real.le _) hsum_nn) (by positivity)
          exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right haη_prod hq_nn) (by positivity)
      _ = (1 + ε / 2) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d := by
          unfold thomasFermiConstant
          have h14 : 1 + ε / 4 ≠ 0 := by linarith
          simp only [ωd]
          field_simp [h14]
  refine ⟨η, a, R, α, hη_pos, hη_lt, ha1, hR_gt_sd, hα_pos, hcard_pos, hα_exact, ?_⟩
  rw [mul_add]
  have : locErrTarget = (ε / 2) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d := rfl
  linarith

/-! ### Section 4: Finite-Set Fourier Bessel Inequality on a Box `B(z, L)` -/

/-- Box centered at `z * (L/2)` of side length `L`: `∏_j [(z_j - 1)(L/2), (z_j + 1)(L/2)]`. -/
def boxSet {d : ℕ} (z : Fin d → ℤ) (L : ℝ) : Set (Space (Fin d)) :=
  WithLp.ofLp ⁻¹' (Set.univ.pi fun j : Fin d => Set.Icc (((z j : ℝ) - 1) * (L / 2)) (((z j : ℝ) + 1) * (L / 2)))

lemma measurableSet_boxSet {d : ℕ} (z : Fin d → ℤ) (L : ℝ) : MeasurableSet (boxSet z L) :=
  (MeasurableSet.univ_pi fun _ => measurableSet_Icc).preimage (PiLp.continuous_ofLp 2 _).measurable

/-- Normalized Fourier mode `L^{-d/2} exp(2π i k·x / L)` on `Space (Fin d)`. -/
def boxFourierMode {d : ℕ} (L : ℝ) (k : Fin d → ℤ) (x : Space (Fin d)) : ℂ :=
  ((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) *
    Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ))

private lemma integral_exp_box_1D {a L : ℝ} (hL : 0 < L) (m : ℤ) :
    ∫ t in Set.Icc a (a + L), Complex.exp (Complex.I * (((2 * Real.pi * (m : ℝ) / L) * t : ℝ) : ℂ)) =
      if m = 0 then (L : ℂ) else 0 := by
  rw [integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by linarith : a ≤ a + L)]
  by_cases hm : m = 0
  · subst hm
    simp [intervalIntegral.integral_const, Complex.real_smul]
  · simp only [hm, ite_false]
    set c : ℝ := 2 * Real.pi * (m : ℝ) / L
    have hc_ne : c ≠ 0 := div_ne_zero (mul_ne_zero (mul_ne_zero two_ne_zero Real.pi_pos.ne')
      (Int.cast_ne_zero.mpr hm)) hL.ne'
    have hIc_ne : Complex.I * (c : ℂ) ≠ 0 := mul_ne_zero Complex.I_ne_zero (Complex.ofReal_ne_zero.mpr hc_ne)
    let G : ℝ → ℂ := fun t => (Complex.I * (c : ℂ))⁻¹ * Complex.exp (Complex.I * ((c * t : ℝ) : ℂ))
    have hG_deriv : ∀ t, HasDerivAt G (Complex.exp (Complex.I * ((c * t : ℝ) : ℂ))) t := fun t => by
      have h1 : HasDerivAt (fun s : ℝ => c * s) c t := by simpa using (hasDerivAt_id' t).const_mul c
      have h2 : HasDerivAt (fun s : ℝ => Complex.I * ((c * s : ℝ) : ℂ)) (Complex.I * (c : ℂ)) t :=
        (Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h1).const_mul Complex.I
      have h3 := ((Complex.hasDerivAt_exp _).comp t h2).const_mul (Complex.I * (c : ℂ))⁻¹
      refine h3.congr_deriv ?_
      have hcC : (c : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hc_ne
      field_simp [Complex.I_ne_zero, hcC]
    have hcont : Continuous (fun t : ℝ => Complex.exp (Complex.I * ((c * t : ℝ) : ℂ))) :=
      Complex.continuous_exp.comp (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.mul continuous_id)))
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hG_deriv t) (hcont.intervalIntegrable _ _)]
    have hexp_eq : Complex.exp (Complex.I * ((c * (a + L) : ℝ) : ℂ)) =
        Complex.exp (Complex.I * ((c * a : ℝ) : ℂ)) := by
      have harg : Complex.I * ((c * (a + L) : ℝ) : ℂ) =
          Complex.I * ((c * a : ℝ) : ℂ) + (m : ℂ) * (2 * Real.pi * Complex.I) := by
        simp only [c]; push_cast; field_simp [hL.ne']
      rw [harg, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
    simp only [G]
    rw [hexp_eq, sub_self]

private lemma setIntegral_pi_prod_eq_prod {d : ℕ} (I : Fin d → Set ℝ)
    (hI : ∀ j, MeasurableSet (I j)) (f : Fin d → ℝ → ℂ) :
    (∫ x in Set.univ.pi I, ∏ j : Fin d, f j (x j)) =
      ∏ j : Fin d, ∫ t in I j, f j t := by
  induction d with
  | zero =>
    have hset : (Set.univ.pi I : Set (Fin 0 → ℝ)) = Set.univ := by ext x; simp
    rw [hset, Measure.restrict_univ]
    simp only [Finset.univ_eq_empty, Finset.prod_empty, integral_const]
    have hvol : volume (Set.univ : Set (Fin 0 → ℝ)) = 1 := by
      simpa using volume_pi_pi (fun j : Fin 0 => (Set.univ : Set ℝ))
    simp [Measure.real_def, hvol]
  | succ n ih =>
    let e := MeasurableEquiv.piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) 0
    have he_mp : MeasurePreserving e volume (volume.prod volume) :=
      volume_preserving_piFinSuccAbove (fun _ : Fin (n + 1) => ℝ) 0
    have hpre : e ⁻¹' (I 0 ×ˢ Set.univ.pi (fun j : Fin n => I j.succ)) = Set.univ.pi I := by
      ext x
      simp only [Set.mem_preimage, Set.mem_prod, Set.mem_pi, Set.mem_univ, forall_true_left,
        e, MeasurableEquiv.piFinSuccAbove_apply]
      constructor
      · intro ⟨h0, htail⟩ i; exact Fin.cases h0 htail i
      · intro hx; exact ⟨hx 0, fun j => hx j.succ⟩
    have hres : MeasurePreserving e (volume.restrict (Set.univ.pi I))
        ((volume.restrict (I 0)).prod (volume.restrict (Set.univ.pi fun j : Fin n => I j.succ))) := by
      rw [← hpre, Measure.prod_restrict]
      exact he_mp.restrict_preimage ((hI 0).prod (MeasurableSet.univ_pi fun j => hI j.succ))
    have hcomp := hres.integral_comp e.measurableEmbedding
      (fun p : ℝ × (Fin n → ℝ) => f 0 p.1 * ∏ j : Fin n, f j.succ (p.2 j))
    have hLHS : (∫ x in Set.univ.pi I, ∏ j : Fin (n + 1), f j (x j)) =
        ∫ x in Set.univ.pi I, f 0 (e x).1 * ∏ j : Fin n, f j.succ ((e x).2 j) := by
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      dsimp only
      rw [Fin.prod_univ_succ]; rfl
    rw [hLHS, hcomp]
    have hmul := integral_prod_mul (μ := volume.restrict (I 0))
      (ν := volume.restrict (Set.univ.pi fun j : Fin n => I j.succ))
      (f := fun t : ℝ => f 0 t) (g := fun y : Fin n → ℝ => ∏ j : Fin n, f j.succ (y j))
    rw [hmul, Fin.prod_univ_succ, ih (fun j => I j.succ) (fun j => hI j.succ)]

lemma boxFourierMode_orthonormal {d : ℕ} {z : Fin d → ℤ} {L : ℝ} (hL : 0 < L)
    (k l : Fin d → ℤ) :
    ∫ x in boxSet z L, star (boxFourierMode L k x) * boxFourierMode L l x =
      if k = l then 1 else 0 := by
  let I : Fin d → Set ℝ := fun j => Set.Icc (((z j : ℝ) - 1) * (L / 2)) (((z j : ℝ) + 1) * (L / 2))
  have hI : ∀ j, MeasurableSet (I j) := fun _ => measurableSet_Icc
  have hmp := PiLp.volume_preserving_ofLp (Fin d)
  have hres : MeasurePreserving WithLp.ofLp (volume.restrict (boxSet z L)) (volume.restrict (Set.univ.pi I)) :=
    hmp.restrict_preimage (MeasurableSet.univ_pi hI)
  have hpow : ((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) * ((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) = ((L ^ d : ℝ)⁻¹ : ℂ) := by
    rw [← Complex.ofReal_mul, ← Real.rpow_add hL]
    have h1 : -(d : ℝ) / 2 + -(d : ℝ) / 2 = -((d : ℕ) : ℝ) := by ring
    rw [h1, Real.rpow_neg hL.le, Real.rpow_natCast, Complex.ofReal_inv]
  have hrew : ∀ x : Space (Fin d),
      star (boxFourierMode L k x) * boxFourierMode L l x =
        ((L ^ d : ℝ)⁻¹ : ℂ) *
          ∏ j : Fin d, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * x j : ℝ) : ℂ)) := by
    intro x
    simp only [boxFourierMode, star_mul', Complex.star_def, Complex.conj_ofReal, ← Complex.exp_conj]
    have hconj : starRingEnd ℂ (Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ)) =
        -(Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ)) := by
      rw [map_mul, Complex.conj_I, Complex.conj_ofReal]; ring
    rw [hconj]
    have hexp_prod : ∏ j : Fin d, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * x j : ℝ) : ℂ)) =
        Complex.exp (-(Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ))) *
          Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (l j : ℝ) * x j : ℝ) : ℂ)) := by
      rw [← Complex.exp_sum, ← Complex.exp_add]
      congr 1
      have hsum_sub : (∑ j : Fin d, (((l j : ℂ) - (k j : ℂ)) * (x j : ℂ))) =
          (∑ j : Fin d, (l j : ℂ) * (x j : ℂ)) - (∑ j : Fin d, (k j : ℂ) * (x j : ℂ)) := by
        rw [← Finset.sum_sub_distrib]; refine Finset.sum_congr rfl fun j _ => by ring
      have hpull : (∑ j : Fin d, Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * x j : ℝ) : ℂ)) =
          Complex.I * (((2 * Real.pi / L : ℝ) : ℂ)) * ∑ j : Fin d, (((l j : ℂ) - (k j : ℂ)) * (x j : ℂ)) := by
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by push_cast; ring
      rw [hpull, hsum_sub]; push_cast; ring
    calc ((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) * Complex.exp (-(Complex.I * (((2 * Real.pi / L) * ∑ j, (k j : ℝ) * x j : ℝ) : ℂ))) *
          (((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) * Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j, (l j : ℝ) * x j : ℝ) : ℂ)))
        = (((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) * ((L ^ (-(d : ℝ) / 2) : ℝ) : ℂ)) *
            (Complex.exp (-(Complex.I * (((2 * Real.pi / L) * ∑ j, (k j : ℝ) * x j : ℝ) : ℂ))) *
              Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j, (l j : ℝ) * x j : ℝ) : ℂ))) := by ring
      _ = ((L ^ d : ℝ)⁻¹ : ℂ) *
            ∏ j : Fin d, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * x j : ℝ) : ℂ)) := by
          rw [hpow, ← hexp_prod]
  simp_rw [hrew]
  rw [integral_const_mul]
  have hcomp := hres.integral_comp (MeasurableEquiv.toLp 2 (Fin d → ℝ)).symm.measurableEmbedding
    (fun y : Fin d → ℝ => ∏ j : Fin d, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * y j : ℝ) : ℂ)))
  rw [hcomp]
  change ((L ^ d : ℝ)⁻¹ : ℂ) *
      (∫ y : Fin d → ℝ in Set.univ.pi I,
        ∏ j : Fin d, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * y j : ℝ) : ℂ))) = _
  rw [setIntegral_pi_prod_eq_prod I hI
    (fun j t => Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * t : ℝ) : ℂ)))]
  have h1D : ∀ j : Fin d,
      (∫ t in I j, Complex.exp (Complex.I * (((2 * Real.pi * ((l j - k j : ℤ) : ℝ) / L) * t : ℝ) : ℂ))) =
        if k j = l j then (L : ℂ) else 0 := fun j => by
    have hI_eq : I j = Set.Icc (((z j : ℝ) - 1) * (L / 2)) ((((z j : ℝ) - 1) * (L / 2)) + L) := by
      simp only [I]; congr 1; ring
    rw [hI_eq, integral_exp_box_1D hL (l j - k j)]
    have : l j - k j = 0 ↔ k j = l j := by omega
    simp [this]
  simp_rw [h1D]
  by_cases hkl : k = l
  · subst hkl
    simp only [ite_true, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
    push_cast
    exact inv_mul_cancel₀ (pow_ne_zero d (Complex.ofReal_ne_zero.mpr hL.ne'))
  · simp only [hkl, ite_false]
    have hex : ∃ j : Fin d, k j ≠ l j := by
      by_contra hall; push Not at hall; exact hkl (funext hall)
    obtain ⟨j, hj⟩ := hex
    rw [Finset.prod_eq_zero (Finset.mem_univ j) (by simp [hj]), mul_zero]

/-- Finite-set Bessel inequality for `{boxFourierMode L k}_{k ∈ Λ}` on `boxSet z L`:
for any `f ∈ L²(ℝ^d; ℂ)` vanishing outside `boxSet z L`,
`∑ k ∈ Λ, ‖∫ x, star (boxFourierMode L k x) * f x‖² ≤ ∫ x, ‖f x‖²`. -/
lemma box_fourier_bessel {d : ℕ} {z : Fin d → ℤ} {L : ℝ} (hL : 0 < L)
    (Λ : Finset (Fin d → ℤ)) {f : Space (Fin d) → ℂ} (hf : MemLp f 2 volume)
    (hsupp : ∀ x, x ∉ boxSet z L → f x = 0) :
    (∑ k ∈ Λ, ‖∫ x : Space (Fin d), star (boxFourierMode L k x) * f x‖ ^ 2) ≤
      ∫ x : Space (Fin d), ‖f x‖ ^ 2 := by
  let c : (Fin d → ℤ) → ℂ := fun k => ∫ x in boxSet z L, star (boxFourierMode L k x) * f x
  have hc_eq : ∀ k, (∫ x : Space (Fin d), star (boxFourierMode L k x) * f x) = c k := fun k =>
    (setIntegral_eq_integral_of_forall_compl_eq_zero fun x hx => by simp [hsupp x hx]).symm
  simp_rw [hc_eq]
  have hf_box : (∫ x in boxSet z L, ‖f x‖ ^ 2) = ∫ x : Space (Fin d), ‖f x‖ ^ 2 :=
    setIntegral_eq_integral_of_forall_compl_eq_zero fun x hx => by simp [hsupp x hx]
  rw [← hf_box]
  have hB_fin : volume (boxSet z L) < ⊤ := by
    have hmp := PiLp.volume_preserving_ofLp (Fin d)
    rw [boxSet, hmp.measure_preimage (MeasurableSet.univ_pi fun _ => measurableSet_Icc).nullMeasurableSet,
      volume_pi_pi]
    exact ENNReal.prod_lt_top fun _ _ => by rw [Real.volume_Icc]; exact ENNReal.ofReal_lt_top
  have hmode_cont : ∀ k : Fin d → ℤ, Continuous (boxFourierMode L k) := fun k =>
    continuous_const.mul (Complex.continuous_exp.comp (continuous_const.mul
      (Complex.continuous_ofReal.comp (continuous_const.mul
        (continuous_finsetSum Finset.univ fun j _ => continuous_const.mul (PiLp.continuous_apply 2 (fun _ => ℝ) j))))))
  have hmode_norm : ∀ (k : Fin d → ℤ) (x : Space (Fin d)), ‖boxFourierMode L k x‖ = L ^ (-(d : ℝ) / 2) := fun k x => by
    simp only [boxFourierMode, norm_mul, Complex.norm_real,
      Real.norm_of_nonneg (Real.rpow_pos_of_pos hL _).le]
    have h1 : ‖Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ))‖ = 1 := by
      rw [mul_comm]; exact Complex.norm_exp_ofReal_mul_I _
    rw [h1, mul_one]
  have : IsFiniteMeasure (volume.restrict (boxSet z L)) := ⟨by simpa using hB_fin⟩
  have hmode_L2 : ∀ k : Fin d → ℤ, MemLp (boxFourierMode L k) 2 (volume.restrict (boxSet z L)) := fun k =>
    MemLp.of_bound (hmode_cont k).aestronglyMeasurable (L ^ (-(d : ℝ) / 2)) (ae_of_all _ fun x => (hmode_norm k x).le)
  -- Expand 0 ≤ ∫_{boxSet} ‖f x - ∑ k ∈ Λ, c k * e_k x‖²
  have hnn : 0 ≤ ∫ x in boxSet z L, ‖f x - ∑ k ∈ Λ, c k * boxFourierMode L k x‖ ^ 2 :=
    integral_nonneg fun _ => sq_nonneg _
  have hexp_C : ((∫ x in boxSet z L, ‖f x - ∑ k ∈ Λ, c k * boxFourierMode L k x‖ ^ 2 : ℝ) : ℂ) =
      ((∫ x in boxSet z L, ‖f x‖ ^ 2 : ℝ) : ℂ) - ((∑ k ∈ Λ, ‖c k‖ ^ 2 : ℝ) : ℂ) := by
    have hdiff_L2 : MemLp (fun x => f x - ∑ k ∈ Λ, c k * boxFourierMode L k x) 2 (volume.restrict (boxSet z L)) := by
      refine hf.restrict (boxSet z L) |>.sub ?_
      exact memLp_finsetSum Λ fun k _ => (hmode_L2 k).const_mul (c k)
    change Complex.ofRealCLM _ = Complex.ofRealCLM _ - _
    rw [← Complex.ofRealCLM.integral_comp_comm hdiff_L2.norm.integrable_sq,
      ← Complex.ofRealCLM.integral_comp_comm (hf.restrict (boxSet z L)).norm.integrable_sq]
    have hpt : ∀ x : Space (Fin d),
        ((‖f x - ∑ k ∈ Λ, c k * boxFourierMode L k x‖ ^ 2 : ℝ) : ℂ) =
          ((‖f x‖ ^ 2 : ℝ) : ℂ) -
            (∑ k ∈ Λ, c k * (star (f x) * boxFourierMode L k x)) -
            (∑ k ∈ Λ, star (c k) * (star (boxFourierMode L k x) * f x)) +
            (∑ k ∈ Λ, ∑ l ∈ Λ, (star (c k) * c l) * (star (boxFourierMode L k x) * boxFourierMode L l x)) := by
      intro x
      have hsq : ∀ w : ℂ, ((‖w‖ ^ 2 : ℝ) : ℂ) = star w * w := fun w => by
        push_cast; rw [RCLike.star_def, Complex.conj_mul']
      rw [hsq, hsq, star_sub, star_sum]
      simp_rw [star_mul']
      have h1 : (∑ k ∈ Λ, star (c k) * star (boxFourierMode L k x)) * (∑ l ∈ Λ, c l * boxFourierMode L l x) =
          ∑ k ∈ Λ, ∑ l ∈ Λ, (star (c k) * c l) * (star (boxFourierMode L k x) * boxFourierMode L l x) := by
        rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun k _ => ?_
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun l _ => by ring
      have h2 : star (f x) * (∑ k ∈ Λ, c k * boxFourierMode L k x) =
          ∑ k ∈ Λ, c k * (star (f x) * boxFourierMode L k x) := by
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun k _ => by ring
      have h3 : (∑ k ∈ Λ, star (c k) * star (boxFourierMode L k x)) * f x =
          ∑ k ∈ Λ, star (c k) * (star (boxFourierMode L k x) * f x) := by
        rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun k _ => by ring
      calc (star (f x) - ∑ k ∈ Λ, star (c k) * star (boxFourierMode L k x)) *
            (f x - ∑ l ∈ Λ, c l * boxFourierMode L l x)
          = star (f x) * f x - star (f x) * (∑ k ∈ Λ, c k * boxFourierMode L k x) -
              (∑ k ∈ Λ, star (c k) * star (boxFourierMode L k x)) * f x +
              (∑ k ∈ Λ, star (c k) * star (boxFourierMode L k x)) * (∑ l ∈ Λ, c l * boxFourierMode L l x) := by ring
        _ = _ := by rw [h1, h2, h3]
    simp only [Complex.ofRealCLM_apply]
    simp_rw [hpt]
    have hint0 : IntegrableOn (fun x => ((‖f x‖ ^ 2 : ℝ) : ℂ)) (boxSet z L) volume :=
      Complex.ofRealCLM.integrable_comp (hf.restrict (boxSet z L)).norm.integrable_sq
    have hint1 : ∀ k ∈ Λ, IntegrableOn (fun x => c k * (star (f x) * boxFourierMode L k x)) (boxSet z L) volume :=
      fun k _ => (((hf.restrict (boxSet z L)).star.integrable_mul (hmode_L2 k)).const_mul (c k))
    have hint2 : ∀ k ∈ Λ, IntegrableOn (fun x => star (c k) * (star (boxFourierMode L k x) * f x)) (boxSet z L) volume :=
      fun k _ => (((hmode_L2 k).star.integrable_mul (hf.restrict (boxSet z L))).const_mul (star (c k)))
    have hint3 : ∀ k ∈ Λ, ∀ l ∈ Λ, IntegrableOn
        (fun x => (star (c k) * c l) * (star (boxFourierMode L k x) * boxFourierMode L l x)) (boxSet z L) volume :=
      fun k _ l _ => (((hmode_L2 k).star.integrable_mul (hmode_L2 l)).const_mul _)
    have hI1 : IntegrableOn (fun x => ∑ k ∈ Λ, c k * (star (f x) * boxFourierMode L k x)) (boxSet z L) volume :=
      integrable_finsetSum Λ hint1
    have hI2 : IntegrableOn (fun x => ∑ k ∈ Λ, star (c k) * (star (boxFourierMode L k x) * f x)) (boxSet z L) volume :=
      integrable_finsetSum Λ hint2
    have hI3 : IntegrableOn (fun x => ∑ k ∈ Λ, ∑ l ∈ Λ, (star (c k) * c l) *
        (star (boxFourierMode L k x) * boxFourierMode L l x)) (boxSet z L) volume :=
      integrable_finsetSum Λ fun k hk => integrable_finsetSum Λ fun l hl => hint3 k hk l hl
    have hsub1 : IntegrableOn (fun x => ((‖f x‖ ^ 2 : ℝ) : ℂ) - ∑ k ∈ Λ, c k * (star (f x) * boxFourierMode L k x))
        (boxSet z L) volume := hint0.sub hI1
    have hsub2 : IntegrableOn (fun x => ((‖f x‖ ^ 2 : ℝ) : ℂ) - ∑ k ∈ Λ, c k * (star (f x) * boxFourierMode L k x) -
        ∑ k ∈ Λ, star (c k) * (star (boxFourierMode L k x) * f x)) (boxSet z L) volume := hsub1.sub hI2
    rw [integral_add hsub2 hI3, integral_sub hsub1 hI2, integral_sub hint0 hI1,
      integral_finsetSum Λ hint1, integral_finsetSum Λ hint2,
      integral_finsetSum Λ fun k hk => integrable_finsetSum Λ fun l hl => hint3 k hk l hl]
    have hterm1 : ∑ k ∈ Λ, ∫ x in boxSet z L, c k * (star (f x) * boxFourierMode L k x) =
        ∑ k ∈ Λ, c k * star (c k) := by
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [integral_const_mul]
      congr 1
      have hconj : star (c k) = ∫ x in boxSet z L, star (star (boxFourierMode L k x) * f x) := by
        simp only [c, RCLike.star_def]; exact (integral_conj).symm
      rw [hconj]; refine integral_congr_ae (ae_of_all _ fun x => ?_)
      simp [star_mul', mul_comm]
    have hterm2 : ∑ k ∈ Λ, ∫ x in boxSet z L, star (c k) * (star (boxFourierMode L k x) * f x) =
        ∑ k ∈ Λ, star (c k) * c k := by
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [integral_const_mul]
    have hterm3 : ∑ k ∈ Λ, ∫ x in boxSet z L, ∑ l ∈ Λ, (star (c k) * c l) *
          (star (boxFourierMode L k x) * boxFourierMode L l x) =
        ∑ k ∈ Λ, star (c k) * c k := by
      refine Finset.sum_congr rfl fun k hk => ?_
      rw [integral_finsetSum Λ fun l hl => hint3 k hk l hl]
      have hinner : ∀ l ∈ Λ, (∫ x in boxSet z L, (star (c k) * c l) *
          (star (boxFourierMode L k x) * boxFourierMode L l x)) =
          if k = l then star (c k) * c k else 0 := fun l _ => by
        rw [integral_const_mul, boxFourierMode_orthonormal hL k l]
        split_ifs with heq
        · subst heq; ring
        · ring
      rw [Finset.sum_congr rfl hinner, Finset.sum_ite_eq, ite_eq_left hk]
    rw [hterm1, hterm2, hterm3]
    have hnorm_sum : ((∑ k ∈ Λ, ‖c k‖ ^ 2 : ℝ) : ℂ) = ∑ k ∈ Λ, star (c k) * c k := by
      push_cast; refine Finset.sum_congr rfl fun k _ => by rw [RCLike.star_def, Complex.conj_mul']
    have hcomm : ∑ k ∈ Λ, c k * star (c k) = ∑ k ∈ Λ, star (c k) * c k :=
      Finset.sum_congr rfl fun k _ => mul_comm _ _
    rw [hnorm_sum, hcomm]; ring
  have hexp_R : (∫ x in boxSet z L, ‖f x - ∑ k ∈ Λ, c k * boxFourierMode L k x‖ ^ 2) =
      (∫ x in boxSet z L, ‖f x‖ ^ 2) - ∑ k ∈ Λ, ‖c k‖ ^ 2 := by
    exact_mod_cast hexp_C
  linarith

/-! ### Section 5: Greedy Bin-Packing, Disjoint Countable H¹ Sum, and Finite-Rank Gram Diagonalization -/

/-- Greedy bin-packing of a summable nonnegative sequence with all weights `< c₀` into
at most `⌊W / c₀⌋ + 1` bins, each of total mass `< 2 c₀`. -/
lemma greedy_bin_pack {c₀ : ℝ} (hc₀ : 0 < c₀) {w : ℕ → ℝ}
    (hw_nn : ∀ n, 0 ≤ w n) (hw_lt : ∀ n, w n < c₀) (hw_sum : Summable w) :
    ∃ (K : ℕ) (bin : ℕ → Fin K),
      (K : ℝ) ≤ (∑' n, w n) / c₀ + 1 ∧
      ∀ b : Fin K, (∑' n : ℕ, if bin n = b then w n else 0) ≤ 2 * c₀ := by
  -- Recursive greedy state: (bin index of n, running sum of that bin AFTER adding n)
  let step : ℕ → ℕ × ℝ :=
    Nat.rec (0, 0) fun n prev =>
      if prev.2 + w n < 2 * c₀ then (prev.1, prev.2 + w n)
      else (prev.1 + 1, w n)
  have hstep0 : step 0 = (0, 0) := rfl
  have hstep_succ : ∀ n, step (n + 1) =
      if (step n).2 + w n < 2 * c₀ then ((step n).1, (step n).2 + w n)
      else ((step n).1 + 1, w n) := fun _ => rfl
  let bIdx : ℕ → ℕ := fun n => (step (n + 1)).1
  have hbIdx_mono : Monotone bIdx := by
    refine monotone_nat_of_le_succ fun n => ?_
    change (step (n + 1)).1 ≤ (step (n + 2)).1
    rw [hstep_succ (n + 1)]
    split_ifs <;> omega
  have hinv : ∀ n : ℕ,
      0 ≤ (step n).2 ∧ (step n).2 < 2 * c₀ ∧
      ((step n).1 : ℝ) * c₀ + (step n).2 ≤ ∑ i ∈ Finset.range n, w i ∧
      ∀ b : ℕ, (∑ i ∈ (Finset.range n).filter (fun i => bIdx i = b), w i) ≤
        if b < (step n).1 then 2 * c₀ else if b = (step n).1 then (step n).2 else 0 := by
    intro n
    induction n with
    | zero =>
      simp only [hstep0]
      exact ⟨le_rfl, by linarith, by simp, fun b => by simp⟩
    | succ n ih =>
      obtain ⟨hnn, hlt, hmass, hbins⟩ := ih
      have hfilt : ∀ b : ℕ, (Finset.range (n + 1)).filter (fun i => bIdx i = b) =
          if bIdx n = b then insert n ((Finset.range n).filter (fun i => bIdx i = b))
          else (Finset.range n).filter (fun i => bIdx i = b) := fun b => by
        ext i
        split_ifs with hb
        · simp only [Finset.mem_insert, Finset.mem_filter, Finset.mem_range]
          constructor
          · intro ⟨hi, hib⟩; rcases Nat.lt_succ_iff_lt_or_eq.mp hi with h | rfl
            · exact Or.inr ⟨h, hib⟩
            · exact Or.inl rfl
          · rintro (heq | ⟨h, hib⟩)
            · subst heq; exact ⟨Nat.lt_succ_self _, hb⟩
            · exact ⟨Nat.lt_succ_of_lt h, hib⟩
        · simp only [Finset.mem_filter, Finset.mem_range]
          constructor
          · intro ⟨hi, hib⟩; rcases Nat.lt_succ_iff_lt_or_eq.mp hi with h | rfl
            · exact ⟨h, hib⟩
            · exact absurd hib hb
          · intro ⟨h, hib⟩; exact ⟨Nat.lt_succ_of_lt h, hib⟩
      have hnotmem : ∀ b, n ∉ (Finset.range n).filter (fun i => bIdx i = b) := fun b h =>
        (Nat.lt_irrefl n) (Finset.mem_range.mp (Finset.mem_filter.mp h).1)
      rw [hstep_succ n]
      split_ifs with hfit
      · dsimp only
        have hbn : bIdx n = (step n).1 := by simp only [bIdx, hstep_succ, hfit, ite_true]
        refine ⟨by linarith [hw_nn n], hfit, ?_, fun b => ?_⟩
        · rw [Finset.sum_range_succ]; linarith
        · rw [hfilt b, hbn]
          by_cases hb1 : (step n).1 = b
          · subst hb1
            simp only [ite_true, lt_irrefl, ite_false]
            rw [Finset.sum_insert (hnotmem _)]
            have hprev := hbins (step n).1
            simp only [lt_irrefl, ite_false, ite_true] at hprev
            linarith
          · simp only [hb1, ite_false]
            have hne' : b ≠ (step n).1 := Ne.symm hb1
            simp only [hne', ite_false]
            have hprev := hbins b
            simp only [hne', ite_false] at hprev
            exact hprev
      · dsimp only
        push Not at hfit
        have hbn : bIdx n = (step n).1 + 1 := by simp only [bIdx, hstep_succ, not_lt.mpr hfit, ite_false]
        have hs_ge : c₀ ≤ (step n).2 := by linarith [hw_lt n]
        refine ⟨hw_nn n, lt_trans (hw_lt n) (by linarith), ?_, fun b => ?_⟩
        · rw [Finset.sum_range_succ]; push_cast; linarith
        · rw [hfilt b, hbn]
          split_ifs with hb1 hb2 hb3
          · omega
          · subst hb1
            rw [Finset.sum_insert (hnotmem _)]
            have hprev := hbins ((step n).1 + 1)
            have hnot1 : ¬((step n).1 + 1 < (step n).1) := by omega
            have hnot2 : ¬((step n).1 + 1 = (step n).1) := by omega
            simp only [hnot1, hnot2, ite_false] at hprev
            linarith
          · exact absurd hb1.symm hb3
          · have hprev := hbins b
            by_cases hlt' : b < (step n).1
            · simp only [hlt', ite_true] at hprev; exact hprev
            · have heq' : b = (step n).1 := by omega
              subst heq'
              simp only [lt_irrefl, ite_false, ite_true] at hprev
              exact hprev.trans hlt.le
          · omega
          · have hprev := hbins b
            have hnot1 : ¬(b < (step n).1) := by omega
            have hnot2 : ¬(b = (step n).1) := by omega
            simp only [hnot1, hnot2, ite_false] at hprev; exact hprev
  set W : ℝ := ∑' n, w n
  have hW_nn : 0 ≤ W := tsum_nonneg hw_nn
  set K : ℕ := Nat.floor (W / c₀) + 1
  have hK_le : (K : ℝ) ≤ W / c₀ + 1 := by
    simp only [K]; push_cast; linarith [Nat.floor_le (div_nonneg hW_nn hc₀.le)]
  have hbIdx_lt : ∀ n : ℕ, bIdx n < K := by
    intro n
    obtain ⟨hnn, _, hmass, _⟩ := hinv (n + 1)
    have hsum_le : ∑ i ∈ Finset.range (n + 1), w i ≤ W :=
      hw_sum.sum_le_tsum (Finset.range (n + 1)) fun i _ => hw_nn i
    have h1 : (bIdx n : ℝ) * c₀ ≤ W := by change ((step (n + 1)).1 : ℝ) * c₀ ≤ W; linarith
    have h2 : (bIdx n : ℝ) ≤ W / c₀ := (le_div_iff₀ hc₀).mpr h1
    have h3 : bIdx n ≤ Nat.floor (W / c₀) := Nat.le_floor h2
    omega
  refine ⟨K, fun n => ⟨bIdx n, hbIdx_lt n⟩, hK_le, fun b => ?_⟩
  have hsumm : Summable (fun n : ℕ => if (⟨bIdx n, hbIdx_lt n⟩ : Fin K) = b then w n else 0) :=
    hw_sum.of_nonneg_of_le (fun n => by split_ifs <;> [exact hw_nn n; exact le_rfl])
      (fun n => by split_ifs <;> [exact le_rfl; exact hw_nn n])
  refine hsumm.tsum_le_of_sum_range_le fun N => ?_
  have hrew : ∑ i ∈ Finset.range N, (if (⟨bIdx i, hbIdx_lt i⟩ : Fin K) = b then w i else 0) =
      ∑ i ∈ (Finset.range N).filter (fun i => bIdx i = b.val), w i := by
    rw [Finset.sum_filter]
    refine Finset.sum_congr rfl fun i _ => by simp [Fin.ext_iff]
  rw [hrew]
  obtain ⟨_, hlt, _, hbins⟩ := hinv N
  have hb := hbins b.val
  split_ifs at hb with h1 h2
  · exact hb
  · exact hb.trans hlt.le
  · exact hb.trans (by positivity)

/-- General `L²` membership and pointwise convergence for a countable sum of pairwise disjoint `L²` functions. -/
private lemma disjoint_tsum_L2 {d : ℕ} (g : ℕ → Space (Fin d) → ℝ)
    (hg : ∀ n, MemLp (g n) 2 volume)
    (hdisj : ∀ i j x, i ≠ j → g i x = 0 ∨ g j x = 0)
    (hsum : Summable fun n => ∫ x, g n x ^ 2) :
    MemLp (fun x => ∑' n, g n x) 2 volume ∧
    (∀ N x, ‖∑ n ∈ Finset.range N, g n x‖ ≤ ‖∑' n, g n x‖) ∧
    (∀ x, Tendsto (fun N => ∑ n ∈ Finset.range N, g n x) atTop (nhds (∑' n, g n x))) := by
  have hpt : ∀ x, (∑' n, g n x) ^ 2 = ∑' n, g n x ^ 2 := fun x => by
    by_cases hex : ∃ n, g n x ≠ 0
    · obtain ⟨n₀, hn₀⟩ := hex
      have hother : ∀ n, n ≠ n₀ → g n x = 0 := fun n hne => (hdisj n n₀ x hne).resolve_right hn₀
      rw [tsum_eq_single n₀ hother, tsum_eq_single n₀ fun n hne => by rw [hother n hne, zero_pow two_ne_zero]]
    · push Not at hex; simp [hex]
  have hpartial : ∀ N x, ‖∑ n ∈ Finset.range N, g n x‖ ≤ ‖∑' n, g n x‖ := fun N x => by
    by_cases hex : ∃ n, g n x ≠ 0
    · obtain ⟨n₀, hn₀⟩ := hex
      have hother : ∀ n, n ≠ n₀ → g n x = 0 := fun n hne => (hdisj n n₀ x hne).resolve_right hn₀
      rw [tsum_eq_single n₀ hother]
      by_cases hmem : n₀ ∈ Finset.range N
      · rw [Finset.sum_eq_single n₀ (fun n _ hne => hother n hne) (fun h => absurd hmem h)]
      · rw [Finset.sum_eq_zero fun n hn => hother n fun heq => hmem (heq ▸ hn), norm_zero]; exact norm_nonneg _
    · push Not at hex; simp [hex]
  have htend : ∀ x, Tendsto (fun N => ∑ n ∈ Finset.range N, g n x) atTop (nhds (∑' n, g n x)) := fun x => by
    by_cases hex : ∃ n, g n x ≠ 0
    · obtain ⟨n₀, hn₀⟩ := hex
      have hother : ∀ n, n ≠ n₀ → g n x = 0 := fun n hne => (hdisj n n₀ x hne).resolve_right hn₀
      rw [tsum_eq_single n₀ hother]
      refine tendsto_const_nhds.congr' ?_
      filter_upwards [eventually_gt_atTop n₀] with N hN
      exact (Finset.sum_eq_single n₀ (fun n _ hne => hother n hne) (fun h => absurd (Finset.mem_range.mpr hN) h)).symm
    · push Not at hex; simp [hex]
  have hae : AEStronglyMeasurable (fun x => ∑' n, g n x) volume :=
    aestronglyMeasurable_of_tendsto_ae atTop
      (fun N => Finset.aestronglyMeasurable_fun_sum _ fun n _ => (hg n).aestronglyMeasurable)
      (ae_of_all _ htend)
  have hL2 : MemLp (fun x => ∑' n, g n x) 2 volume := by
    rw [MemLp, eLpNorm_lt_top_iff_lintegral_rpow_enorm_lt_top (by norm_num) (by norm_num) hae]
    simp only [ENNReal.toReal_ofNat]
    have hrew : ∀ x, ‖∑' n, g n x‖ₑ ^ (2 : ℝ) = ∑' n, ENNReal.ofReal (g n x ^ 2) := fun x => by
      rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, ENNReal.rpow_natCast,
        Real.enorm_eq_ofReal_abs, ← ENNReal.ofReal_pow (abs_nonneg _), sq_abs, hpt x]
      by_cases hex : ∃ n, g n x ≠ 0
      · obtain ⟨n₀, hn₀⟩ := hex
        have hother : ∀ n, n ≠ n₀ → g n x = 0 := fun n hne => (hdisj n n₀ x hne).resolve_right hn₀
        rw [tsum_eq_single n₀ fun n hne => by rw [hother n hne, zero_pow two_ne_zero],
          tsum_eq_single n₀ fun n hne => by rw [hother n hne, zero_pow two_ne_zero, ENNReal.ofReal_zero]]
      · push Not at hex; simp [hex]
    simp_rw [hrew]
    rw [lintegral_tsum (f := fun n x => ENNReal.ofReal (g n x ^ 2))
      fun n => ((hg n).aestronglyMeasurable.pow 2).aemeasurable.ennreal_ofReal]
    have hterm : ∀ n, ∫⁻ x, ENNReal.ofReal (g n x ^ 2) = ENNReal.ofReal (∫ x, g n x ^ 2) := fun n =>
      (ofReal_integral_eq_lintegral_ofReal (hg n).integrable_sq (ae_of_all _ fun _ => sq_nonneg _)).symm
    simp_rw [hterm, ← ENNReal.ofReal_tsum_of_nonneg (fun n => integral_nonneg fun _ => sq_nonneg _) hsum]
    exact ENNReal.ofReal_lt_top
  exact ⟨hL2, hpartial, htend⟩

/-- Weak gradient identity for a countable sum of genuine `H¹` functions with disjoint supports. -/
private lemma h1TsumDisjoint_weak {d : ℕ} (f : ℕ → H1 (Fin d) ℝ)
    (hf_true : ∀ n, IsTrueH1 (f n))
    (hdisj : ∀ i j x, i ≠ j →
      ((f i).value x = 0 ∧ ∀ k, (f i).gradient k x = 0) ∨
      ((f j).value x = 0 ∧ ∀ k, (f j).gradient k x = 0))
    (hval_sum : Summable fun n => ∫ x, (f n).value x ^ 2)
    (hgrad_sum : ∀ k, Summable fun n => ∫ x, (f n).gradient k x ^ 2)
    (k : Fin d) (φ : Space (Fin d) → ℝ) (hφ : ContDiff ℝ (↑(⊤ : ℕ∞)) φ) (hsupp : HasCompactSupport φ) :
    (∫ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • (∑' n, (f n).value x)) =
      -(∫ x, φ x • (∑' n, (f n).gradient k x)) := by
  obtain ⟨hval_L2, hval_partial_le, hval_tend⟩ :=
    disjoint_tsum_L2 (fun n => (f n).value) (fun n => (f n).value_memLp)
      (fun i j x hne => (hdisj i j x hne).imp And.left And.left) hval_sum
  obtain ⟨hgrad_L2, hgrad_partial_le, hgrad_tend⟩ :=
    disjoint_tsum_L2 (fun n => (f n).gradient k) (fun n => (f n).gradient_memLp k)
      (fun i j x hne => (hdisj i j x hne).imp (fun h => h.2 k) (fun h => h.2 k)) (hgrad_sum k)
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  have hderiv_cs : HasCompactSupport (fun x => fderiv ℝ φ x e) :=
    HasCompactSupport.of_support_subset_isCompact hsupp.isCompact fun x hx => by
      by_contra hx'
      have hz : φ =ᶠ[nhds x] 0 := by
        filter_upwards [(isClosed_tsupport φ).isOpen_compl.mem_nhds hx'] with y hy
        exact image_eq_zero_of_notMem_tsupport hy
      exact hx (by dsimp only; rw [hz.fderiv_eq]; simp)
  have hdφ_cont : Continuous (fun x => fderiv ℝ φ x e) :=
    (hφ.continuous_fderiv (by simp)).clm_apply continuous_const
  have hφ_L2 : MemLp φ 2 volume := hφ.continuous.memLp_of_hasCompactSupport hsupp
  have hdφ_L2 : MemLp (fun x => fderiv ℝ φ x e) 2 volume :=
    hdφ_cont.memLp_of_hasCompactSupport hderiv_cs
  have hfin : ∀ N, (∫ x, (fderiv ℝ φ x e) * ∑ n ∈ Finset.range N, (f n).value x) =
      -(∫ x, φ x * ∑ n ∈ Finset.range N, (f n).gradient k x) := fun N => by
    simp_rw [Finset.mul_sum]
    rw [integral_finsetSum (Finset.range N) (f := fun n x => (fderiv ℝ φ x e) * (f n).value x)
        fun n _ => hdφ_L2.integrable_mul (f n).value_memLp,
      integral_finsetSum (Finset.range N) (f := fun n x => φ x * (f n).gradient k x)
        fun n _ => hφ_L2.integrable_mul ((f n).gradient_memLp k),
      ← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun n _ => by simpa only [smul_eq_mul] using hf_true n k φ hφ hsupp
  have hL : Tendsto (fun N => ∫ x, (fderiv ℝ φ x e) * ∑ n ∈ Finset.range N, (f n).value x)
      atTop (nhds (∫ x, (fderiv ℝ φ x e) * ∑' n, (f n).value x)) :=
    tendsto_integral_of_dominated_convergence
      (F := fun N x => (fderiv ℝ φ x e) * ∑ n ∈ Finset.range N, (f n).value x)
      (fun x => ‖fderiv ℝ φ x e‖ * ‖∑' n, (f n).value x‖)
      (fun N => hdφ_cont.aestronglyMeasurable.mul
        (Finset.aestronglyMeasurable_fun_sum _ fun n _ => (f n).value_memLp.aestronglyMeasurable))
      (hdφ_L2.norm.integrable_mul hval_L2.norm)
      (fun N => ae_of_all _ fun x => by
        rw [norm_mul]; exact mul_le_mul_of_nonneg_left (hval_partial_le N x) (norm_nonneg _))
      (ae_of_all _ fun x => tendsto_const_nhds.mul (hval_tend x))
  have hR : Tendsto (fun N => -(∫ x, φ x * ∑ n ∈ Finset.range N, (f n).gradient k x))
      atTop (nhds (-(∫ x, φ x * ∑' n, (f n).gradient k x))) :=
    (tendsto_integral_of_dominated_convergence
      (F := fun N x => φ x * ∑ n ∈ Finset.range N, (f n).gradient k x)
      (fun x => ‖φ x‖ * ‖∑' n, (f n).gradient k x‖)
      (fun N => hφ.continuous.aestronglyMeasurable.mul
        (Finset.aestronglyMeasurable_fun_sum _ fun n _ => ((f n).gradient_memLp k).aestronglyMeasurable))
      (hφ_L2.norm.integrable_mul hgrad_L2.norm)
      (fun N => ae_of_all _ fun x => by
        rw [norm_mul]; exact mul_le_mul_of_nonneg_left (hgrad_partial_le N x) (norm_nonneg _))
      (ae_of_all _ fun x => tendsto_const_nhds.mul (hgrad_tend x))).neg
  rw [show (fun N => ∫ x, (fderiv ℝ φ x e) * ∑ n ∈ Finset.range N, (f n).value x) =
      fun N => -(∫ x, φ x * ∑ n ∈ Finset.range N, (f n).gradient k x) from funext hfin] at hL
  simpa only [smul_eq_mul] using tendsto_nhds_unique hL hR

def h1TsumDisjoint {d : ℕ} (f : ℕ → H1 (Fin d) ℝ)
    (hf_true : ∀ n, IsTrueH1 (f n))
    (hdisj : ∀ i j x, i ≠ j →
      ((f i).value x = 0 ∧ ∀ k, (f i).gradient k x = 0) ∨
      ((f j).value x = 0 ∧ ∀ k, (f j).gradient k x = 0))
    (hval_sum : Summable fun n => ∫ x, (f n).value x ^ 2)
    (hgrad_sum : ∀ k, Summable fun n => ∫ x, (f n).gradient k x ^ 2) :
    H1 (Fin d) ℝ where
  value := fun x => ∑' n, (f n).value x
  gradient := fun k x => ∑' n, (f n).gradient k x
  value_memLp := (disjoint_tsum_L2 (fun n => (f n).value) (fun n => (f n).value_memLp)
    (fun i j x hne => (hdisj i j x hne).imp And.left And.left) hval_sum).1
  gradient_memLp := fun k => (disjoint_tsum_L2 (fun n => (f n).gradient k) (fun n => (f n).gradient_memLp k)
    (fun i j x hne => (hdisj i j x hne).imp (fun h => h.2 k) (fun h => h.2 k)) (hgrad_sum k)).1
  weak_gradient := fun k φ hφ hsupp =>
    h1TsumDisjoint_weak f hf_true hdisj hval_sum hgrad_sum k φ (hφ.of_le le_top) hsupp

lemma h1TsumDisjoint_isTrueH1 {d : ℕ} (f : ℕ → H1 (Fin d) ℝ)
    (hf_true : ∀ n, IsTrueH1 (f n))
    (hdisj : ∀ i j x, i ≠ j →
      ((f i).value x = 0 ∧ ∀ k, (f i).gradient k x = 0) ∨
      ((f j).value x = 0 ∧ ∀ k, (f j).gradient k x = 0))
    (hval_sum : Summable fun n => ∫ x, (f n).value x ^ 2)
    (hgrad_sum : ∀ k, Summable fun n => ∫ x, (f n).gradient k x ^ 2) :
    IsTrueH1 (h1TsumDisjoint f hf_true hdisj hval_sum hgrad_sum) :=
  h1TsumDisjoint_weak f hf_true hdisj hval_sum hgrad_sum

private def h1SmulC {d : ℕ} (c : ℂ) (u : H1 (Fin d) ℂ) : H1 (Fin d) ℂ where
  value := fun x => c * u.value x
  gradient := fun k x => c * u.gradient k x
  value_memLp := u.value_memLp.const_mul c
  gradient_memLp := fun k => (u.gradient_memLp k).const_mul c
  weak_gradient := fun k φ hφ hsupp => by
    have h1 : ∀ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • (c * u.value x) =
        c * ((fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • u.value x) := fun x => by
      simp [Complex.real_smul]; ring
    have h2 : ∀ x, φ x • (c * u.gradient k x) = c * (φ x • u.gradient k x) := fun x => by
      simp [Complex.real_smul]; ring
    simp_rw [h1, h2, integral_const_mul, u.weak_gradient k φ hφ hsupp]; ring

private lemma h1SmulC_isTrueH1 {d : ℕ} (c : ℂ) {u : H1 (Fin d) ℂ} (hu : IsTrueH1 u) :
    IsTrueH1 (h1SmulC c u) := fun k φ hφ hsupp => by
  have h1 : ∀ x, (fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • (c * u.value x) =
      c * ((fderiv ℝ φ x (EuclideanSpace.basisFun (Fin d) ℝ k)) • u.value x) := fun x => by
    simp [Complex.real_smul]; ring
  have h2 : ∀ x, φ x • (c * u.gradient k x) = c * (φ x • u.gradient k x) := fun x => by
    simp [Complex.real_smul]; ring
  simp only [h1SmulC]
  simp_rw [h1, h2, integral_const_mul, hu k φ hφ hsupp]; ring

private def h1FinsetSumC {d : ℕ} {α : Type*} (s : Finset α) (f : α → H1 (Fin d) ℂ) : H1 (Fin d) ℂ where
  value := fun x => ∑ i ∈ s, (f i).value x
  gradient := fun k x => ∑ i ∈ s, (f i).gradient k x
  value_memLp := memLp_finsetSum s fun i _ => (f i).value_memLp
  gradient_memLp := fun k => memLp_finsetSum s fun i _ => (f i).gradient_memLp k
  weak_gradient := fun k φ hφ hsupp => by
    let e := EuclideanSpace.basisFun (Fin d) ℝ k
    have hderiv_cs : HasCompactSupport (fun x => fderiv ℝ φ x e) :=
      HasCompactSupport.of_support_subset_isCompact hsupp.isCompact fun x hx => by
        by_contra hx'
        have hz : φ =ᶠ[nhds x] 0 := by
          filter_upwards [(isClosed_tsupport φ).isOpen_compl.mem_nhds hx'] with y hy
          exact image_eq_zero_of_notMem_tsupport hy
        exact hx (by dsimp only; rw [hz.fderiv_eq]; simp)
    have hφ_L2 : MemLp (fun x => (φ x : ℂ)) 2 volume := by
      simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' (hφ.continuous.memLp_of_hasCompactSupport hsupp)
    have hdφ_L2 : MemLp (fun x => (fderiv ℝ φ x e : ℂ)) 2 volume := by
      simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp'
        (((hφ.continuous_fderiv (by simp)).clm_apply continuous_const).memLp_of_hasCompactSupport hderiv_cs)
    simp_rw [Finset.smul_sum]
    rw [integral_finsetSum s (f := fun i x => (fderiv ℝ φ x e) • (f i).value x) fun i _ =>
        (hdφ_L2.integrable_mul (f i).value_memLp).congr (ae_of_all _ fun x => by simp [Complex.real_smul]),
      integral_finsetSum s (f := fun i x => φ x • (f i).gradient k x) fun i _ =>
        (hφ_L2.integrable_mul ((f i).gradient_memLp k)).congr (ae_of_all _ fun x => by simp [Complex.real_smul]),
      ← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun i _ => (f i).weak_gradient k φ hφ hsupp

private lemma h1FinsetSumC_isTrueH1 {d : ℕ} {α : Type*} (s : Finset α) (f : α → H1 (Fin d) ℂ)
    (hf : ∀ i ∈ s, IsTrueH1 (f i)) :
    IsTrueH1 (h1FinsetSumC s f) := fun k φ hφ hsupp => by
  let e := EuclideanSpace.basisFun (Fin d) ℝ k
  have hderiv_cs : HasCompactSupport (fun x => fderiv ℝ φ x e) :=
    HasCompactSupport.of_support_subset_isCompact hsupp.isCompact fun x hx => by
      by_contra hx'
      have hz : φ =ᶠ[nhds x] 0 := by
        filter_upwards [(isClosed_tsupport φ).isOpen_compl.mem_nhds hx'] with y hy
        exact image_eq_zero_of_notMem_tsupport hy
      exact hx (by dsimp only; rw [hz.fderiv_eq]; simp)
  have hφ_L2 : MemLp (fun x => (φ x : ℂ)) 2 volume := by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp' (hφ.continuous.memLp_of_hasCompactSupport hsupp)
  have hdφ_L2 : MemLp (fun x => (fderiv ℝ φ x e : ℂ)) 2 volume := by
    simpa [Function.comp_def] using Complex.ofRealCLM.comp_memLp'
      (((hφ.continuous_fderiv (by simp)).clm_apply continuous_const).memLp_of_hasCompactSupport hderiv_cs)
  simp only [h1FinsetSumC]
  simp_rw [Finset.smul_sum]
  rw [integral_finsetSum s (f := fun i x => (fderiv ℝ φ x e) • (f i).value x) fun i _ =>
      (hdφ_L2.integrable_mul (f i).value_memLp).congr (ae_of_all _ fun x => by simp [Complex.real_smul]),
    integral_finsetSum s (f := fun i x => φ x • (f i).gradient k x) fun i _ =>
      (hφ_L2.integrable_mul ((f i).gradient_memLp k)).congr (ae_of_all _ fun x => by simp [Complex.real_smul]),
    ← Finset.sum_neg_distrib]
  exact Finset.sum_congr rfl fun i hi => hf i hi k φ hφ hsupp

/-- Finite-rank Gram matrix diagonalization of `γ = ∑_{j : Fin K} |v_j⟩⟨v_j|`:
produces `M ≤ K` orthonormal genuine `H¹` orbitals `χ_k` and eigenvalues `μ_k ∈ (0, Λ_max]`
with exact trace, exact a.e. spatial density, and kinetic energy `≤ ∑_j ∑_s gradientEnergy (v j s)`. -/
lemma gram_diagonalize {d q K : ℕ} {Λ_max : ℝ} (hΛ_nn : 0 ≤ Λ_max)
    (v : Fin K → Fin q → H1 (Fin d) ℂ)
    (hv_true : ∀ j s, IsTrueH1 (v j s))
    (hop : ∀ f : Fin q → Space (Fin d) → ℂ, (∀ s, MemLp (f s) 2 volume) →
      (∑ j : Fin K, ‖∑ s : Fin q, ∫ x, star ((v j s).value x) * f s x‖ ^ 2) ≤
        Λ_max * ∑ s : Fin q, ∫ x, ‖f s x‖ ^ 2) :
    ∃ (M : ℕ) (χ : Fin M → Fin q → H1 (Fin d) ℂ) (μ : Fin M → ℝ),
      M ≤ K ∧
      (∀ k s, IsTrueH1 (χ k s)) ∧
      (∀ i j, orbitalInner (χ i) (χ j) = if i = j then 1 else 0) ∧
      (∀ k, 0 < μ k ∧ μ k ≤ Λ_max) ∧
      (∑ k : Fin M, μ k) = ∑ j : Fin K, ∑ s : Fin q, ∫ x, ‖(v j s).value x‖ ^ 2 ∧
      (∀ᵐ x ∂volume, (∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) =
        ∑ j : Fin K, ∑ s : Fin q, ‖(v j s).value x‖ ^ 2) ∧
      (∑ k : Fin M, μ k * ∑ s : Fin q, gradientEnergy (χ k s)) ≤
        ∑ j : Fin K, ∑ s : Fin q, gradientEnergy (v j s) := by
  let G : Matrix (Fin K) (Fin K) ℂ := fun i j => orbitalInner (v i) (v j)
  have hG_herm : G.IsHermitian := by
    rw [Matrix.IsHermitian]
    refine Matrix.ext fun i j => ?_
    change star (orbitalInner (v j) (v i)) = orbitalInner (v i) (v j)
    simp only [orbitalInner, star_sum]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [RCLike.star_def, ← integral_conj]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    simp [star_mul', mul_comm]
  let eb : OrthonormalBasis (Fin K) ℂ (EuclideanSpace ℂ (Fin K)) := hG_herm.eigenvectorBasis
  let ev : Fin K → ℝ := hG_herm.eigenvalues
  let U : Fin K → Fin K → ℂ := fun r j => (eb r).ofLp j
  have hU_orth : ∀ r r', ∑ j : Fin K, star (U r j) * U r' j = if r = r' then 1 else 0 := fun r r' => by
    have hor := eb.orthonormal
    have h1 := orthonormal_iff_ite.mp hor r r'
    rw [EuclideanSpace.inner_eq_star_dotProduct] at h1
    simpa [U, dotProduct, mul_comm] using h1
  have hU_eig : ∀ r i, ∑ j : Fin K, G i j * U r j = (ev r : ℂ) * U r i := fun r i => by
    have h1 := congr_fun (hG_herm.mulVec_eigenvectorBasis r) i
    simpa [U, Matrix.mulVec, dotProduct, Complex.real_smul] using h1
  have hU_parseval : ∀ z : Fin K → ℂ, ∑ r : Fin K, ‖∑ j : Fin K, U r j * z j‖ ^ 2 = ∑ j : Fin K, ‖z j‖ ^ 2 := by
    intro z
    let zv : EuclideanSpace ℂ (Fin K) := WithLp.toLp 2 (fun j => star (z j))
    have h1 := eb.sum_sq_norm_inner_right zv
    have hLHS : ∀ r : Fin K, ‖inner ℂ (eb r) zv‖ = ‖∑ j : Fin K, U r j * z j‖ := fun r => by
      rw [EuclideanSpace.inner_eq_star_dotProduct, ← norm_star]
      congr 1
      simp only [zv, U, dotProduct, star_sum, star_mul', star_star]
      refine Finset.sum_congr rfl fun j _ => by simp [mul_comm]
    simp_rw [hLHS] at h1
    rw [h1, EuclideanSpace.norm_sq_eq]
    refine Finset.sum_congr rfl fun j _ => by simp [zv]
  -- Define eigenvectors w r = ∑ j, U r j • v j
  let w : Fin K → Fin q → H1 (Fin d) ℂ := fun r s =>
    h1FinsetSumC Finset.univ fun j => h1SmulC (U r j) (v j s)
  have hw_true : ∀ r s, IsTrueH1 (w r s) := fun r s =>
    h1FinsetSumC_isTrueH1 Finset.univ _ fun j _ => h1SmulC_isTrueH1 (U r j) (hv_true j s)
  have hw_inner : ∀ r r', orbitalInner (w r) (w r') = if r = r' then (ev r : ℂ) else 0 := by
    intro r r'
    unfold orbitalInner
    have hterm : ∀ s : Fin q,
        (∫ x, star ((w r s).value x) * (w r' s).value x) =
          ∑ i : Fin K, ∑ j : Fin K, star (U r i) * U r' j *
            ∫ x, star ((v i s).value x) * (v j s).value x := by
      intro s
      have hrew : (fun x => star ((w r s).value x) * (w r' s).value x) =
          fun x => ∑ i : Fin K, ∑ j : Fin K, (star (U r i) * U r' j) *
            (star ((v i s).value x) * (v j s).value x) := by
        ext x
        simp only [w, h1FinsetSumC, h1SmulC, star_sum, star_mul']
        rw [Finset.sum_mul]; refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
      rw [hrew]
      have hint : ∀ i j, Integrable (fun x => (star (U r i) * U r' j) *
          (star ((v i s).value x) * (v j s).value x)) volume := fun i j =>
        ((v i s).value_memLp.star.integrable_mul (v j s).value_memLp).const_mul _
      rw [integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => hint i j]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [integral_finsetSum _ fun j _ => hint i j]
      exact Finset.sum_congr rfl fun j _ => integral_const_mul _ _
    simp_rw [hterm]
    -- Swap s with i, j
    have hswap : (∑ s : Fin q, ∑ i : Fin K, ∑ j : Fin K, star (U r i) * U r' j *
          ∫ x, star ((v i s).value x) * (v j s).value x) =
        ∑ i : Fin K, ∑ j : Fin K, star (U r i) * U r' j * G i j := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← Finset.mul_sum]; rfl
    rw [hswap]
    have h2 : (∑ i : Fin K, ∑ j : Fin K, star (U r i) * U r' j * G i j) =
        (ev r' : ℂ) * ∑ i : Fin K, star (U r i) * U r' i := by
      have hinner : ∀ i : Fin K, (∑ j : Fin K, star (U r i) * U r' j * G i j) =
          (ev r' : ℂ) * (star (U r i) * U r' i) := fun i => by
        have h1 : (∑ j : Fin K, star (U r i) * U r' j * G i j) =
            star (U r i) * ∑ j : Fin K, G i j * U r' j := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun j _ => by ring
        rw [h1, hU_eig r' i]; ring
      simp_rw [hinner, ← Finset.mul_sum]
    rw [h2, hU_orth r r']
    split_ifs with heq
    · subst heq; ring
    · ring
  have hw_normSq : ∀ r, ∑ s : Fin q, ∫ x, ‖(w r s).value x‖ ^ 2 = ev r := by
    intro r
    have h1 := hw_inner r r
    simp only [ite_true, orbitalInner] at h1
    have hC : ((∑ s : Fin q, ∫ x, ‖(w r s).value x‖ ^ 2 : ℝ) : ℂ) = (ev r : ℂ) := by
      rw [← h1]; push_cast
      refine Finset.sum_congr rfl fun s _ => ?_
      change Complex.ofRealCLM _ = _
      rw [← Complex.ofRealCLM.integral_comp_comm (w r s).value_memLp.norm.integrable_sq]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      simp [Complex.ofRealCLM_apply, RCLike.star_def, Complex.conj_mul']
    exact_mod_cast hC
  have hev_nn : ∀ r, 0 ≤ ev r := fun r => by
    rw [← hw_normSq r]
    exact Finset.sum_nonneg fun s _ => integral_nonneg fun _ => sq_nonneg _
  have hev_le : ∀ r, ev r ≤ Λ_max := by
    intro r
    have htest := hop (fun s => (w r s).value) (fun s => (w r s).value_memLp)
    have hLHS_j : ∀ j : Fin K, (∑ s : Fin q, ∫ x, star ((v j s).value x) * (w r s).value x) =
        (ev r : ℂ) * U r j := by
      intro j
      have hterm : ∀ s : Fin q, (∫ x, star ((v j s).value x) * (w r s).value x) =
          ∑ l : Fin K, U r l * ∫ x, star ((v j s).value x) * (v l s).value x := fun s => by
        have hrew : (fun x => star ((v j s).value x) * (w r s).value x) =
            fun x => ∑ l : Fin K, U r l * (star ((v j s).value x) * (v l s).value x) := by
          ext x; simp only [w, h1FinsetSumC, h1SmulC, Finset.mul_sum]
          refine Finset.sum_congr rfl fun l _ => by ring
        rw [hrew, integral_finsetSum Finset.univ
            (f := fun l x => U r l * (star ((v j s).value x) * (v l s).value x))
            fun l _ => ((v j s).value_memLp.star.integrable_mul (v l s).value_memLp).const_mul _]
        exact Finset.sum_congr rfl fun l _ => integral_const_mul _ _
      simp_rw [hterm]
      rw [Finset.sum_comm]
      have hinner : ∀ l : Fin K, (∑ s : Fin q, U r l * ∫ x, star ((v j s).value x) * (v l s).value x) =
          G j l * U r l := fun l => by rw [← Finset.mul_sum]; simp [G, orbitalInner, mul_comm]
      simp_rw [hinner]
      exact hU_eig r j
    simp_rw [hLHS_j, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hev_nn r), mul_pow,
      ← Finset.mul_sum, hw_normSq r] at htest
    have hUnorm : ∑ j : Fin K, ‖U r j‖ ^ 2 = 1 := by
      have h1 := hU_orth r r
      simp only [ite_true] at h1
      have hC : ((∑ j : Fin K, ‖U r j‖ ^ 2 : ℝ) : ℂ) = 1 := by
        rw [← h1]; push_cast
        exact Finset.sum_congr rfl fun j _ => by rw [RCLike.star_def, Complex.conj_mul']
      exact_mod_cast hC
    rw [hUnorm, mul_one] at htest
    rcases (hev_nn r).eq_or_lt with h0 | hpos
    · rw [← h0]; exact hΛ_nn
    · nlinarith
  -- Filter positive eigenvalues
  let P : Finset (Fin K) := Finset.univ.filter fun r => 0 < ev r
  let M : ℕ := P.card
  let eP : Fin M ≃ P := (Fintype.equivFinOfCardEq (Fintype.card_coe P)).symm
  let μ : Fin M → ℝ := fun k => ev (eP k).val
  let χ : Fin M → Fin q → H1 (Fin d) ℂ := fun k s =>
    h1SmulC ((Real.sqrt (μ k))⁻¹ : ℂ) (w (eP k).val s)
  have hμ_pos : ∀ k : Fin M, 0 < μ k := fun k => (Finset.mem_filter.mp (eP k).property).2
  have hM_le : M ≤ K := by
    calc M = P.card := rfl
      _ ≤ (Finset.univ : Finset (Fin K)).card := Finset.card_le_univ P
      _ = K := Fintype.card_fin K
  refine ⟨M, χ, μ, hM_le, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · -- Genuine H¹
    intro k s; exact h1SmulC_isTrueH1 _ (hw_true (eP k).val s)
  · -- Orthonormality
    intro i j
    unfold orbitalInner
    have hterm : ∀ s : Fin q,
        (∫ x, star ((χ i s).value x) * (χ j s).value x) =
          ((Real.sqrt (μ i))⁻¹ : ℂ) * ((Real.sqrt (μ j))⁻¹ : ℂ) *
            ∫ x, star ((w (eP i).val s).value x) * (w (eP j).val s).value x := fun s => by
      rw [← integral_const_mul]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      simp only [χ, h1SmulC, star_mul', star_inv₀, Complex.star_def, Complex.conj_ofReal]
      ring
    simp_rw [hterm, ← Finset.mul_sum]
    change ((Real.sqrt (μ i))⁻¹ : ℂ) * ((Real.sqrt (μ j))⁻¹ : ℂ) * orbitalInner (w (eP i).val) (w (eP j).val) = _
    rw [hw_inner (eP i).val (eP j).val]
    by_cases hij : i = j
    · subst hij
      simp only [ite_true]
      have hsq : ((Real.sqrt (μ i))⁻¹ : ℂ) * ((Real.sqrt (μ i))⁻¹ : ℂ) = ((μ i)⁻¹ : ℂ) := by
        rw [← Complex.ofReal_inv, ← Complex.ofReal_inv, ← Complex.ofReal_mul, ← mul_inv,
          Real.mul_self_sqrt (hμ_pos i).le]
      rw [hsq, ← Complex.ofReal_inv, ← Complex.ofReal_mul, inv_mul_cancel₀ (hμ_pos i).ne', Complex.ofReal_one]
    · have hne : (eP i).val ≠ (eP j).val := fun heq => hij (eP.injective (Subtype.ext heq))
      simp [hij, hne]
  · -- Eigenvalue bounds
    intro k; exact ⟨hμ_pos k, hev_le (eP k).val⟩
  · -- Trace = ∑ j, ∑ s, ∫ ‖v j s‖²
    have hsum_P : ∑ k : Fin M, μ k = ∑ r : Fin K, ev r := by
      have h1 : ∑ k : Fin M, μ k = ∑ r ∈ P, ev r := by
        rw [← Finset.sum_coe_sort P ev]
        exact Equiv.sum_comp eP (fun r : P => ev r.val)
      rw [h1]
      refine Finset.sum_subset (Finset.subset_univ P) fun r _ hr => ?_
      simp only [P, Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hr
      exact le_antisymm hr (hev_nn r)
    rw [hsum_P]
    simp_rw [← hw_normSq]
    rw [Finset.sum_comm]
    conv_rhs => rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [← integral_finsetSum Finset.univ fun r _ => (w r s).value_memLp.norm.integrable_sq,
      ← integral_finsetSum Finset.univ fun j _ => (v j s).value_memLp.norm.integrable_sq]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    exact hU_parseval fun j => (v j s).value x
  · -- Exact density a.e.
    have hzero_ae : ∀ r : Fin K, r ∉ P → ∀ s : Fin q, ∀ᵐ x ∂volume, (w r s).value x = 0 := by
      intro r hr s
      simp only [P, Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hr
      have hev0 : ev r = 0 := le_antisymm hr (hev_nn r)
      have hsum0 : ∑ s' : Fin q, ∫ x, ‖(w r s').value x‖ ^ 2 = 0 := (hw_normSq r).trans hev0
      have hs0 : ∫ x, ‖(w r s).value x‖ ^ 2 = 0 :=
        le_antisymm (hsum0 ▸ Finset.single_le_sum (f := fun s' : Fin q => ∫ x, ‖(w r s').value x‖ ^ 2)
            (fun s' _ => integral_nonneg fun _ => sq_nonneg _) (Finset.mem_univ s))
          (integral_nonneg fun _ => sq_nonneg _)
      have hae0 := (integral_eq_zero_iff_of_nonneg (fun _ => sq_nonneg _)
        (w r s).value_memLp.norm.integrable_sq).mp hs0
      filter_upwards [hae0] with x hx
      simpa using hx
    have hall_zero : ∀ᵐ x ∂volume, ∀ r : Fin K, r ∉ P → ∀ s : Fin q, (w r s).value x = 0 := by
      rw [ae_all_iff]; intro r
      by_cases hr : r ∈ P
      · exact ae_of_all _ fun _ h => absurd hr h
      · rw [ae_all_iff]; intro _; rw [ae_all_iff]; exact hzero_ae r hr
    filter_upwards [hall_zero] with x hx
    have hterm_k : ∀ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2 =
        ∑ s : Fin q, ‖(w (eP k).val s).value x‖ ^ 2 := fun k => by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun s _ => ?_
      simp only [χ, h1SmulC, norm_mul, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg (Real.sqrt_nonneg _), mul_pow, inv_pow, Real.sq_sqrt (hμ_pos k).le]
      field_simp [(hμ_pos k).ne']
    simp_rw [hterm_k]
    have hsum_P : (∑ k : Fin M, ∑ s : Fin q, ‖(w (eP k).val s).value x‖ ^ 2) =
        ∑ r : Fin K, ∑ s : Fin q, ‖(w r s).value x‖ ^ 2 := by
      have h1 : (∑ k : Fin M, ∑ s : Fin q, ‖(w (eP k).val s).value x‖ ^ 2) =
          ∑ r ∈ P, ∑ s : Fin q, ‖(w r s).value x‖ ^ 2 := by
        rw [← Finset.sum_coe_sort P fun r => ∑ s : Fin q, ‖(w r s).value x‖ ^ 2]
        exact Equiv.sum_comp eP (fun r : P => ∑ s : Fin q, ‖(w r.val s).value x‖ ^ 2)
      rw [h1]
      refine Finset.sum_subset (Finset.subset_univ P) fun r _ hr => ?_
      exact Finset.sum_eq_zero fun s _ => by rw [hx r hr s, norm_zero, zero_pow two_ne_zero]
    rw [hsum_P, Finset.sum_comm]
    conv_rhs => rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun s _ => hU_parseval fun j => (v j s).value x
  · -- Kinetic energy bound (using Parseval on gradients + dropping r ∉ P nonnegative terms!)
    have hterm_k : ∀ k : Fin M, μ k * ∑ s : Fin q, gradientEnergy (χ k s) =
        ∑ s : Fin q, gradientEnergy (w (eP k).val s) := fun k => by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun s _ => ?_
      simp only [gradientEnergy, Finset.mul_sum]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [← integral_const_mul]
      refine integral_congr_ae (ae_of_all _ fun x => ?_)
      simp only [χ, h1SmulC, norm_mul, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg (Real.sqrt_nonneg _), mul_pow, inv_pow, Real.sq_sqrt (hμ_pos k).le]
      field_simp [(hμ_pos k).ne']
    simp_rw [hterm_k]
    have hle_all : (∑ k : Fin M, ∑ s : Fin q, gradientEnergy (w (eP k).val s)) ≤
        ∑ r : Fin K, ∑ s : Fin q, gradientEnergy (w r s) := by
      have h1 : (∑ k : Fin M, ∑ s : Fin q, gradientEnergy (w (eP k).val s)) =
          ∑ r ∈ P, ∑ s : Fin q, gradientEnergy (w r s) := by
        rw [← Finset.sum_coe_sort P fun r => ∑ s : Fin q, gradientEnergy (w r s)]
        exact Equiv.sum_comp eP (fun r : P => ∑ s : Fin q, gradientEnergy (w r.val s))
      rw [h1]
      exact Finset.sum_le_univ_sum_of_nonneg fun r =>
        Finset.sum_nonneg fun s _ => Finset.sum_nonneg fun a _ => integral_nonneg fun _ => sq_nonneg _
    refine hle_all.trans_eq ?_
    rw [Finset.sum_comm]
    conv_rhs => rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun s _ => ?_
    simp only [gradientEnergy]
    rw [Finset.sum_comm]
    conv_rhs => rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [← integral_finsetSum Finset.univ fun r _ => ((w r s).gradient_memLp a).norm.integrable_sq,
      ← integral_finsetSum Finset.univ fun j _ => ((v j s).gradient_memLp a).norm.integrable_sq]
    refine integral_congr_ae (ae_of_all _ fun x => ?_)
    exact hU_parseval fun j => (v j s).gradient a x

end PC005584Aux.RDM
end Mod3a_Tools

section Mod3b_RDM

open MeasureTheory Filter Topology PC005584 PC005584Aux.Harriman PC005584Aux.RDM
open scoped BigOperators ENNReal ContDiff


namespace PC005584Aux.RDM

/-! ### Section 1: `d`-Dimensional Cube Partition of Unity `chiCube` and IMS Identities -/

/-- Smooth `d`-dimensional quadratic partition bump centered at `z * ℓ` with support in `boxSet z (2 * ℓ)`. -/
def chiCube {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (x : Space (Fin d)) : ℝ :=
  ∏ j : Fin d, psi0 (x j / ℓ - (z j : ℝ))

private lemma contDiff_coord_shift {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (j : Fin d) :
    ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin d) => x j / ℓ - (z j : ℝ)) := by
  have hcoord : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin d) => x j) :=
    ((EuclideanSpace.proj j : Space (Fin d) →L[ℝ] ℝ).contDiff).of_le le_top
  exact (hcoord.div_const ℓ).sub (contDiff_const.of_le le_top)

lemma chiCube_contDiff {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) :
    ContDiff ℝ (↑(⊤ : ℕ∞)) (chiCube ℓ z) := by
  unfold chiCube
  refine Finset.induction_on (Finset.univ : Finset (Fin d))
    (by simpa using (contDiff_const (c := (1 : ℝ))).of_le le_top) ?_
  intro j s hj ih
  simp_rw [Finset.prod_insert hj]
  exact (psi0_contDiff.comp (contDiff_coord_shift ℓ z j)).mul ih

private lemma finset_prod_le_one_real {ι : Type*} [DecidableEq ι] (s : Finset ι) {f : ι → ℝ}
    (h0 : ∀ i ∈ s, 0 ≤ f i) (h1 : ∀ i ∈ s, f i ≤ 1) : ∏ i ∈ s, f i ≤ 1 := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [Finset.prod_insert ha]
    have ha0 : 0 ≤ f a := h0 a (Finset.mem_insert_self a s)
    have ha1 : f a ≤ 1 := h1 a (Finset.mem_insert_self a s)
    have hs0 : 0 ≤ ∏ i ∈ s, f i := Finset.prod_nonneg fun i hi => h0 i (Finset.mem_insert_of_mem hi)
    have hs1 : ∏ i ∈ s, f i ≤ 1 := ih (fun i hi => h0 i (Finset.mem_insert_of_mem hi))
      (fun i hi => h1 i (Finset.mem_insert_of_mem hi))
    nlinarith

lemma chiCube_nonneg {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (x : Space (Fin d)) :
    0 ≤ chiCube ℓ z x :=
  Finset.prod_nonneg fun _j _ => psi0_nonneg _

lemma chiCube_le_one {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (x : Space (Fin d)) :
    chiCube ℓ z x ≤ 1 :=
  finset_prod_le_one_real _ (fun _ _ => psi0_nonneg _) (fun _ _ => psi0_le_one _)

lemma chiCube_norm_le {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (x : Space (Fin d)) :
    ‖chiCube ℓ z x‖ ≤ 1 := by
  rw [Real.norm_of_nonneg (chiCube_nonneg ℓ z x)]
  exact chiCube_le_one ℓ z x

private lemma hasDerivAt_coord_factor {d : ℕ} {ℓ : ℝ} (z : Fin d → ℤ)
    (x : Space (Fin d)) (a j : Fin d) :
    HasDerivAt (fun t : ℝ => psi0 ((x + t • EuclideanSpace.basisFun (Fin d) ℝ a) j / ℓ - (z j : ℝ)))
      (if j = a then deriv psi0 (x a / ℓ - (z a : ℝ)) * (1 / ℓ) else 0) 0 := by
  by_cases hja : j = a
  · subst hja
    have hrew : (fun t : ℝ => psi0 ((x + t • EuclideanSpace.basisFun (Fin d) ℝ j) j / ℓ - (z j : ℝ))) =
        fun t : ℝ => psi0 ((x j + t) / ℓ - (z j : ℝ)) := by
      ext t; simp [EuclideanSpace.basisFun_apply]
    rw [hrew, ite_eq_left rfl]
    have hlin : HasDerivAt (fun t : ℝ => (x j + t) / ℓ - (z j : ℝ)) (1 / ℓ) 0 := by
      have h1 : HasDerivAt (fun t : ℝ => x j + t) 1 0 := by simpa using (hasDerivAt_id' (0 : ℝ)).const_add (x j)
      simpa using (h1.div_const ℓ).sub_const (z j : ℝ)
    have hψ : HasDerivAt psi0 (deriv psi0 (x j / ℓ - (z j : ℝ))) ((x j + 0) / ℓ - (z j : ℝ)) := by
      rw [add_zero]; exact (psi0_contDiff.differentiable (by simp) _).hasDerivAt
    exact hψ.comp (0 : ℝ) hlin
  · have hrew : (fun t : ℝ => psi0 ((x + t • EuclideanSpace.basisFun (Fin d) ℝ a) j / ℓ - (z j : ℝ))) =
        fun _ : ℝ => psi0 (x j / ℓ - (z j : ℝ)) := by
      ext t; simp [EuclideanSpace.basisFun_apply, hja]
    rw [hrew, ite_eq_right hja]
    exact hasDerivAt_const 0 _

lemma chiCube_fderiv_basisFun {d : ℕ} (ℓ : ℝ) (z : Fin d → ℤ) (x : Space (Fin d)) (a : Fin d) :
    fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a) =
      (1 / ℓ) * deriv psi0 (x a / ℓ - (z a : ℝ)) *
        ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ)) := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ a
  have hline : HasDerivAt (fun t : ℝ => x + t • e) e 0 := by
    have h1 := ((hasDerivAt_id' (0 : ℝ)).smul_const e).const_add x
    rwa [one_smul] at h1
  have hcomp : HasDerivAt (fun t : ℝ => chiCube ℓ z (x + t • e)) (fderiv ℝ (chiCube ℓ z) x e) 0 := by
    have hf : HasFDerivAt (chiCube ℓ z) (fderiv ℝ (chiCube ℓ z) x) (x + (0 : ℝ) • e) := by
      simpa using ((chiCube_contDiff ℓ z).differentiable (by simp) x).hasFDerivAt
    exact hf.comp_hasDerivAt 0 hline
  have hprod_deriv : HasDerivAt (fun t : ℝ => ∏ j : Fin d, psi0 ((x + t • e) j / ℓ - (z j : ℝ)))
      (∑ j : Fin d, (∏ i ∈ Finset.univ.erase j, psi0 ((x + (0 : ℝ) • e) i / ℓ - (z i : ℝ))) •
        (if j = a then deriv psi0 (x a / ℓ - (z a : ℝ)) * (1 / ℓ) else 0)) 0 :=
    HasDerivAt.fun_finsetProd fun j _ => hasDerivAt_coord_factor z x a j
  have heq := hcomp.unique hprod_deriv
  rw [heq, Finset.sum_eq_single a (fun j _ hne => by simp [hne]) (fun h => absurd (Finset.mem_univ a) h)]
  simp only [zero_smul, add_zero, ite_true, smul_eq_mul]
  ring

lemma chiCube_fderiv_norm_le {d : ℕ} {ℓ : ℝ} (hℓ : 0 < ℓ) (z : Fin d → ℤ)
    (x : Space (Fin d)) (a : Fin d) :
    ‖fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a)‖ ≤ CpsiPos / ℓ := by
  rw [chiCube_fderiv_basisFun, norm_mul, norm_mul, Real.norm_of_nonneg (by positivity : 0 ≤ 1 / ℓ),
    Real.norm_eq_abs, Real.norm_of_nonneg (Finset.prod_nonneg fun j _ => psi0_nonneg _)]
  have hprod : ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ)) ≤ 1 :=
    finset_prod_le_one_real _ (fun _ _ => psi0_nonneg _) (fun _ _ => psi0_le_one _)
  have h1 : (1 / ℓ) * |deriv psi0 (x a / ℓ - (z a : ℝ))| ≤ CpsiPos / ℓ := by
    rw [one_div, div_eq_mul_inv, mul_comm]
    exact mul_le_mul_of_nonneg_right (abs_deriv_psi0_le _) (inv_nonneg.mpr hℓ.le)
  calc (1 / ℓ) * |deriv psi0 (x a / ℓ - (z a : ℝ))| *
        ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ))
      ≤ (1 / ℓ) * |deriv psi0 (x a / ℓ - (z a : ℝ))| * 1 :=
        mul_le_mul_of_nonneg_left hprod (by positivity)
    _ = (1 / ℓ) * |deriv psi0 (x a / ℓ - (z a : ℝ))| := mul_one _
    _ ≤ CpsiPos / ℓ := h1

lemma chiCube_eq_zero_of_not_mem_box {d : ℕ} {ℓ : ℝ} (hℓ : 0 < ℓ) (z : Fin d → ℤ)
    {x : Space (Fin d)} (hx : x ∉ boxSet z (2 * ℓ)) :
    chiCube ℓ z x = 0 := by
  simp only [boxSet, Set.mem_preimage, Set.mem_pi, Set.mem_univ, forall_true_left,
    Set.mem_Icc, not_forall, not_and_or, not_le] at hx
  obtain ⟨j, hj⟩ := hx
  have hℓ2 : 2 * ℓ / 2 = ℓ := by ring
  rw [hℓ2] at hj
  refine Finset.prod_eq_zero (Finset.mem_univ j) ?_
  rcases hj with hlt | hgt
  · apply psi0_eq_zero_of_le_neg_one
    have : x j / ℓ < (z j : ℝ) - 1 := (div_lt_iff₀ hℓ).mpr hlt
    linarith
  · apply psi0_eq_zero_of_one_le
    have : (z j : ℝ) + 1 < x j / ℓ := (lt_div_iff₀ hℓ).mpr hgt
    linarith

private def activeCubes {d : ℕ} (ℓ : ℝ) (x : Space (Fin d)) : Finset (Fin d → ℤ) :=
  Fintype.piFinset fun j : Fin d => ({⌊x j / ℓ⌋, ⌊x j / ℓ⌋ + 1} : Finset ℤ)

private lemma chiCube_eq_zero_of_not_mem_active {d : ℕ} (ℓ : ℝ) (x : Space (Fin d))
    {z : Fin d → ℤ} (hz : z ∉ activeCubes ℓ x) :
    chiCube ℓ z x = 0 := by
  simp only [activeCubes, Fintype.mem_piFinset, Finset.mem_insert, Finset.mem_singleton,
    not_forall, not_or] at hz
  obtain ⟨j, hj0, hj1⟩ := hz
  exact Finset.prod_eq_zero (Finset.mem_univ j) (psi0_shift_eq_zero_of_ne (x j / ℓ) hj0 hj1)

private lemma chiCube_fderiv_eq_zero_of_not_mem_active {d : ℕ} (ℓ : ℝ) (x : Space (Fin d))
    (a : Fin d) {z : Fin d → ℤ} (hz : z ∉ activeCubes ℓ x) :
    fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a) = 0 := by
  simp only [activeCubes, Fintype.mem_piFinset, Finset.mem_insert, Finset.mem_singleton,
    not_forall, not_or] at hz
  obtain ⟨j, hj0, hj1⟩ := hz
  rw [chiCube_fderiv_basisFun]
  by_cases hja : j = a
  · subst hja; rw [deriv_psi0_shift_eq_zero_of_ne (x j / ℓ) hj0 hj1]; ring
  · rw [Finset.prod_eq_zero (Finset.mem_erase.mpr ⟨hja, Finset.mem_univ j⟩)
      (psi0_shift_eq_zero_of_ne (x j / ℓ) hj0 hj1), mul_zero]

lemma chiCube_sq_tsum_eq_one {d : ℕ} (ℓ : ℝ) (x : Space (Fin d)) :
    ∑' z : Fin d → ℤ, chiCube ℓ z x ^ 2 = 1 := by
  rw [tsum_eq_sum (s := activeCubes ℓ x) fun z hz => by
    rw [chiCube_eq_zero_of_not_mem_active ℓ x hz, zero_pow two_ne_zero]]
  have hrew : ∑ z ∈ activeCubes ℓ x, chiCube ℓ z x ^ 2 =
      ∑ z ∈ activeCubes ℓ x, ∏ j : Fin d, psi0 (x j / ℓ - (z j : ℝ)) ^ 2 :=
    Finset.sum_congr rfl fun z _ => by simp only [chiCube, Finset.prod_pow]
  rw [hrew, activeCubes, ← Finset.prod_univ_sum (f := fun j (k : ℤ) => psi0 (x j / ℓ - (k : ℝ)) ^ 2)]
  refine Finset.prod_eq_one fun j _ => ?_
  rw [Finset.sum_pair (by omega : ⌊x j / ℓ⌋ ≠ ⌊x j / ℓ⌋ + 1)]
  exact psi0_sq_pair_eq_one (x j / ℓ)

private lemma psi0_mul_deriv_pair_eq_zero (t : ℝ) :
    psi0 (t - (⌊t⌋ : ℝ)) * deriv psi0 (t - (⌊t⌋ : ℝ)) +
      psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ)) * deriv psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ)) = 0 := by
  have h := psi0_mul_deriv_tsum_eq_zero t
  rw [tsum_eq_sum (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun k hk => by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hk
    rw [psi0_shift_eq_zero_of_ne t hk.1 hk.2, zero_mul]] at h
  rwa [Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)] at h

private lemma deriv_psi0_sq_pair_le (t : ℝ) :
    deriv psi0 (t - (⌊t⌋ : ℝ)) ^ 2 + deriv psi0 (t - ((⌊t⌋ + 1 : ℤ) : ℝ)) ^ 2 ≤ 2 * CpsiPos ^ 2 := by
  have h := deriv_psi0_sq_tsum_le t
  rw [tsum_eq_sum (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun k hk => by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hk
    rw [deriv_psi0_shift_eq_zero_of_ne t hk.1 hk.2, zero_pow two_ne_zero]] at h
  rwa [Finset.sum_pair (by omega : ⌊t⌋ ≠ ⌊t⌋ + 1)] at h

lemma chiCube_mul_fderiv_sum_eq_zero {d : ℕ} (ℓ : ℝ) (x : Space (Fin d)) (a : Fin d) :
    ∑ z ∈ activeCubes ℓ x,
      chiCube ℓ z x * fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a) = 0 := by
  have hrew : ∀ z : Fin d → ℤ,
      chiCube ℓ z x * fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a) =
        (1 / ℓ) * ∏ j : Fin d,
          (if j = a then psi0 (x j / ℓ - (z j : ℝ)) * deriv psi0 (x j / ℓ - (z j : ℝ))
           else psi0 (x j / ℓ - (z j : ℝ)) ^ 2) := fun z => by
    rw [chiCube_fderiv_basisFun]
    have hsplit : chiCube ℓ z x = psi0 (x a / ℓ - (z a : ℝ)) *
        ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ)) := by
      unfold chiCube; exact (Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ a)).symm
    have hprod_rhs : (∏ j : Fin d,
          (if j = a then psi0 (x j / ℓ - (z j : ℝ)) * deriv psi0 (x j / ℓ - (z j : ℝ))
           else psi0 (x j / ℓ - (z j : ℝ)) ^ 2)) =
        (psi0 (x a / ℓ - (z a : ℝ)) * deriv psi0 (x a / ℓ - (z a : ℝ))) *
          ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ)) ^ 2 := by
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ a)]
      simp only [ite_true]
      congr 1
      refine Finset.prod_congr rfl fun j hj => by rw [ite_eq_right (Finset.ne_of_mem_erase hj)]
    rw [hsplit, hprod_rhs, Finset.prod_pow]
    ring
  simp_rw [hrew, ← Finset.mul_sum]
  rw [activeCubes, ← Finset.prod_univ_sum (f := fun j (k : ℤ) =>
    if j = a then psi0 (x j / ℓ - (k : ℝ)) * deriv psi0 (x j / ℓ - (k : ℝ))
    else psi0 (x j / ℓ - (k : ℝ)) ^ 2)]
  have hfac : ∑ k ∈ ({⌊x a / ℓ⌋, ⌊x a / ℓ⌋ + 1} : Finset ℤ),
      (if a = a then psi0 (x a / ℓ - (k : ℝ)) * deriv psi0 (x a / ℓ - (k : ℝ))
       else psi0 (x a / ℓ - (k : ℝ)) ^ 2) = 0 := by
    simp only [ite_true, Finset.sum_pair (by omega : ⌊x a / ℓ⌋ ≠ ⌊x a / ℓ⌋ + 1)]
    exact psi0_mul_deriv_pair_eq_zero (x a / ℓ)
  rw [Finset.prod_eq_zero (Finset.mem_univ a) hfac, mul_zero]

lemma chiCube_fderiv_sq_sum_le {d : ℕ} {ℓ : ℝ} (hℓ : 0 < ℓ) (x : Space (Fin d)) (a : Fin d) :
    ∑ z ∈ activeCubes ℓ x,
      (fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a)) ^ 2 ≤
        2 * CpsiPos ^ 2 / ℓ ^ 2 := by
  have hrew : ∀ z : Fin d → ℤ,
      (fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ a)) ^ 2 =
        (1 / ℓ ^ 2) * ∏ j : Fin d,
          (if j = a then deriv psi0 (x j / ℓ - (z j : ℝ)) ^ 2
           else psi0 (x j / ℓ - (z j : ℝ)) ^ 2) := fun z => by
    rw [chiCube_fderiv_basisFun]
    have hprod_rhs : (∏ j : Fin d,
          (if j = a then deriv psi0 (x j / ℓ - (z j : ℝ)) ^ 2
           else psi0 (x j / ℓ - (z j : ℝ)) ^ 2)) =
        deriv psi0 (x a / ℓ - (z a : ℝ)) ^ 2 *
          ∏ j ∈ Finset.univ.erase a, psi0 (x j / ℓ - (z j : ℝ)) ^ 2 := by
      rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ a)]
      simp only [ite_true]
      congr 1
      refine Finset.prod_congr rfl fun j hj => by rw [ite_eq_right (Finset.ne_of_mem_erase hj)]
    rw [hprod_rhs, Finset.prod_pow]; ring
  simp_rw [hrew, ← Finset.mul_sum]
  rw [activeCubes, ← Finset.prod_univ_sum (f := fun j (k : ℤ) =>
    if j = a then deriv psi0 (x j / ℓ - (k : ℝ)) ^ 2
    else psi0 (x j / ℓ - (k : ℝ)) ^ 2), ← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ a)]
  have hother : ∏ j ∈ Finset.univ.erase a,
      ∑ k ∈ ({⌊x j / ℓ⌋, ⌊x j / ℓ⌋ + 1} : Finset ℤ),
        (if j = a then deriv psi0 (x j / ℓ - (k : ℝ)) ^ 2 else psi0 (x j / ℓ - (k : ℝ)) ^ 2) = 1 := by
    refine Finset.prod_eq_one fun j hj => ?_
    simp only [ite_eq_right (Finset.ne_of_mem_erase hj), Finset.sum_pair (by omega : ⌊x j / ℓ⌋ ≠ ⌊x j / ℓ⌋ + 1)]
    exact psi0_sq_pair_eq_one (x j / ℓ)
  rw [hother, mul_one]
  simp only [ite_true, Finset.sum_pair (by omega : ⌊x a / ℓ⌋ ≠ ⌊x a / ℓ⌋ + 1)]
  calc (1 / ℓ ^ 2) * (deriv psi0 (x a / ℓ - (⌊x a / ℓ⌋ : ℝ)) ^ 2 +
        deriv psi0 (x a / ℓ - ((⌊x a / ℓ⌋ + 1 : ℤ) : ℝ)) ^ 2)
      ≤ (1 / ℓ ^ 2) * (2 * CpsiPos ^ 2) :=
        mul_le_mul_of_nonneg_left (deriv_psi0_sq_pair_le (x a / ℓ)) (by positivity)
    _ = 2 * CpsiPos ^ 2 / ℓ ^ 2 := by ring

/-! ### Section 2: Narrow-Band Amplitude `uBand`, Cube Pieces `psiCube`, and Energy / Mass Sums -/

def uBand {d : ℕ} {a : ℝ} (ha : 1 < a) (m : ℤ) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) :
    H1 (Fin d) ℝ :=
  h1CompC1 u hu (bandF a m) (bandF' a m) (bandF_hasDerivAt ha m) (bandF'_continuous ha m)
    (bandF_zero a m) (1 + (2 / Real.log a) * CpsiPos)
    (by have := Real.log_pos ha; have := CpsiPos_pos; positivity)
    (bandF'_norm_le ha m)

lemma uBand_isTrueH1 {d : ℕ} {a : ℝ} (ha : 1 < a) (m : ℤ) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) :
    IsTrueH1 (uBand ha m u hu) :=
  h1CompC1_isTrueH1 u hu (bandF a m) (bandF' a m) (bandF_hasDerivAt ha m) (bandF'_continuous ha m)
    (bandF_zero a m) (1 + (2 / Real.log a) * CpsiPos)
    (by have := Real.log_pos ha; have := CpsiPos_pos; positivity)
    (bandF'_norm_le ha m)

def psiCube {d : ℕ} {a ℓ : ℝ} (ha : 1 < a) (hℓ : 0 < ℓ) (m : ℤ) (z : Fin d → ℤ)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) : H1 (Fin d) ℝ :=
  h1MulSmoothReal (uBand ha m u hu) (uBand_isTrueH1 ha m u hu) (chiCube ℓ z)
    (chiCube_contDiff ℓ z) 1 (CpsiPos / ℓ) (chiCube_norm_le ℓ z) (fun k x => chiCube_fderiv_norm_le hℓ z x k)

lemma psiCube_isTrueH1 {d : ℕ} {a ℓ : ℝ} (ha : 1 < a) (hℓ : 0 < ℓ) (m : ℤ) (z : Fin d → ℤ)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) : IsTrueH1 (psiCube ha hℓ m z u hu) :=
  h1MulSmoothReal_isTrueH1 (uBand ha m u hu) (uBand_isTrueH1 ha m u hu) (chiCube ℓ z)
    (chiCube_contDiff ℓ z) 1 (CpsiPos / ℓ) (chiCube_norm_le ℓ z) (fun k x => chiCube_fderiv_norm_le hℓ z x k)

/-- Clean Tonelli lemma assuming pointwise summability (always satisfied for locally finite partitions!). -/
private lemma tsum_integral_le_of_summable {d : ℕ} {α : Type*} [Countable α]
    {g : α → Space (Fin d) → ℝ} {H : Space (Fin d) → ℝ}
    (hg_int : ∀ i, Integrable (g i) volume)
    (hg_nn : ∀ i x, 0 ≤ g i x)
    (hg_sum : ∀ x, Summable fun i => g i x)
    (hH_int : Integrable H volume)
    (hH_nn : ∀ᵐ x ∂volume, 0 ≤ H x)
    (hle : ∀ᵐ x ∂volume, ∑' i, g i x ≤ H x) :
    Summable (fun i => ∫ x, g i x) ∧ (∑' i, ∫ x, g i x) ≤ ∫ x, H x := by
  have hlint_le : (∑' i, ENNReal.ofReal (∫ x, g i x)) ≤ ENNReal.ofReal (∫ x, H x) := by
    have hterm : ∀ i, ENNReal.ofReal (∫ x, g i x) = ∫⁻ x, ENNReal.ofReal (g i x) := fun i =>
      ofReal_integral_eq_lintegral_ofReal (hg_int i) (ae_of_all _ (hg_nn i))
    simp_rw [hterm]
    rw [← lintegral_tsum fun i => (hg_int i).aestronglyMeasurable.aemeasurable.ennreal_ofReal,
      ofReal_integral_eq_lintegral_ofReal hH_int hH_nn]
    refine lintegral_mono_ae ?_
    filter_upwards [hle] with x hx
    rw [← ENNReal.ofReal_tsum_of_nonneg (fun i => hg_nn i x) (hg_sum x)]
    exact ENNReal.ofReal_le_ofReal hx
  have hfin : (∑' i, ENNReal.ofReal (∫ x, g i x)) ≠ ⊤ :=
    (hlint_le.trans_lt ENNReal.ofReal_lt_top).ne
  have hsumm : Summable (fun i => ∫ x, g i x) := by
    have hnn : ∀ i, 0 ≤ ∫ x, g i x := fun i => integral_nonneg (hg_nn i)
    refine summable_of_sum_le hnn (c := ∫ x, H x) fun s => ?_
    rw [← ENNReal.ofReal_le_ofReal_iff (integral_nonneg_of_ae hH_nn)]
    rw [ENNReal.ofReal_sum_of_nonneg fun i _ => hnn i]
    exact (ENNReal.summable.sum_le_tsum s fun _ _ => zero_le).trans hlint_le
  refine ⟨hsumm, ?_⟩
  rw [← ENNReal.ofReal_le_ofReal_iff (integral_nonneg_of_ae hH_nn),
    ENNReal.ofReal_tsum_of_nonneg (fun i => integral_nonneg (hg_nn i)) hsumm]
  exact hlint_le

private lemma tsum_integral_eq_of_summable {d : ℕ} {α : Type*} [Countable α]
    {g : α → Space (Fin d) → ℝ} {H : Space (Fin d) → ℝ}
    (hg_int : ∀ i, Integrable (g i) volume)
    (hg_nn : ∀ i x, 0 ≤ g i x)
    (hg_sum : ∀ x, Summable fun i => g i x)
    (hH_int : Integrable H volume)
    (hH_nn : ∀ᵐ x ∂volume, 0 ≤ H x)
    (heq : ∀ᵐ x ∂volume, ∑' i, g i x = H x) :
    Summable (fun i => ∫ x, g i x) ∧ (∑' i, ∫ x, g i x) = ∫ x, H x := by
  have h1 := tsum_integral_le_of_summable hg_int hg_nn hg_sum hH_int hH_nn (heq.mono fun _ h => h.le)
  refine ⟨h1.1, ?_⟩
  have hofReal : ENNReal.ofReal (∑' i, ∫ x, g i x) = ENNReal.ofReal (∫ x, H x) := by
    rw [ENNReal.ofReal_tsum_of_nonneg (fun i => integral_nonneg (hg_nn i)) h1.1,
      ofReal_integral_eq_lintegral_ofReal hH_int hH_nn]
    have hterm : ∀ i, ENNReal.ofReal (∫ x, g i x) = ∫⁻ x, ENNReal.ofReal (g i x) := fun i =>
      ofReal_integral_eq_lintegral_ofReal (hg_int i) (ae_of_all _ (hg_nn i))
    simp_rw [hterm]
    rw [← lintegral_tsum fun i => (hg_int i).aestronglyMeasurable.aemeasurable.ennreal_ofReal]
    refine lintegral_congr_ae ?_
    filter_upwards [heq] with x hx
    rw [← ENNReal.ofReal_tsum_of_nonneg (fun i => hg_nn i x) (hg_sum x), hx]
  exact (ENNReal.ofReal_eq_ofReal_iff (tsum_nonneg fun i => integral_nonneg (hg_nn i))
    (integral_nonneg_of_ae hH_nn)).mp hofReal

lemma psiCube_ims_pointwise {d : ℕ} {a ℓ : ℝ} (ha : 1 < a) (hℓ : 0 < ℓ) (m : ℤ)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (k : Fin d) (x : Space (Fin d)) :
    Summable (fun z : Fin d → ℤ => (psiCube ha hℓ m z u hu).gradient k x ^ 2) ∧
    (∑' z : Fin d → ℤ, (psiCube ha hℓ m z u hu).gradient k x ^ 2) ≤
      (uBand ha m u hu).gradient k x ^ 2 + (2 * CpsiPos ^ 2 / ℓ ^ 2) * (uBand ha m u hu).value x ^ 2 := by
  have hzero : ∀ z : Fin d → ℤ, z ∉ activeCubes ℓ x → (psiCube ha hℓ m z u hu).gradient k x ^ 2 = 0 := by
    intro z hz
    simp only [psiCube, h1MulSmoothReal, smul_eq_mul,
      chiCube_eq_zero_of_not_mem_active ℓ x hz, chiCube_fderiv_eq_zero_of_not_mem_active ℓ x k hz]
    ring
  refine ⟨summable_of_ne_finset_zero hzero, ?_⟩
  rw [tsum_eq_sum hzero]
  set v : ℝ := (uBand ha m u hu).value x
  set g : ℝ := (uBand ha m u hu).gradient k x
  have hexp : ∀ z : Fin d → ℤ, (psiCube ha hℓ m z u hu).gradient k x ^ 2 =
      (fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ k)) ^ 2 * v ^ 2 +
      2 * (v * g) * (chiCube ℓ z x * fderiv ℝ (chiCube ℓ z) x (EuclideanSpace.basisFun (Fin d) ℝ k)) +
      chiCube ℓ z x ^ 2 * g ^ 2 := fun z => by
    simp only [psiCube, h1MulSmoothReal, smul_eq_mul, v, g]; ring
  simp_rw [hexp, Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum]
  rw [chiCube_mul_fderiv_sum_eq_zero ℓ x k, mul_zero, add_zero]
  have hsq1 : ∑ z ∈ activeCubes ℓ x, chiCube ℓ z x ^ 2 = 1 := by
    rw [← chiCube_sq_tsum_eq_one ℓ x,
      tsum_eq_sum (s := activeCubes ℓ x) fun z hz => by
        rw [chiCube_eq_zero_of_not_mem_active ℓ x hz, zero_pow two_ne_zero]]
  rw [hsq1, one_mul]
  have hsq2 := chiCube_fderiv_sq_sum_le hℓ x k
  nlinarith [sq_nonneg v]

lemma psiCube_mass_tsum {d : ℕ} {a ℓ : ℝ} (ha : 1 < a) (hℓ : 0 < ℓ) (m : ℤ)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) :
    Summable (fun z : Fin d → ℤ => ∫ x, (psiCube ha hℓ m z u hu).value x ^ 2) ∧
    (∑' z : Fin d → ℤ, ∫ x, (psiCube ha hℓ m z u hu).value x ^ 2) =
      ∫ x, (uBand ha m u hu).value x ^ 2 := by
  refine tsum_integral_eq_of_summable
    (fun z => (psiCube ha hℓ m z u hu).value_memLp.integrable_sq)
    (fun _ _ => sq_nonneg _)
    (fun x => summable_of_ne_finset_zero (s := activeCubes ℓ x) fun z hz => by
      simp [psiCube, h1MulSmoothReal, chiCube_eq_zero_of_not_mem_active ℓ x hz])
    (uBand ha m u hu).value_memLp.integrable_sq
    (ae_of_all _ fun _ => sq_nonneg _)
    (ae_of_all _ fun x => by
      simp only [psiCube, h1MulSmoothReal, smul_eq_mul, mul_pow, tsum_mul_right,
        chiCube_sq_tsum_eq_one, one_mul])

lemma psiCube_grad_energy_tsum_le {d : ℕ} {a ℓ : ℝ} (ha : 1 < a) (hℓ : 0 < ℓ) (m : ℤ)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) :
    Summable (fun z : Fin d → ℤ => gradientEnergy (psiCube ha hℓ m z u hu)) ∧
    (∑' z : Fin d → ℤ, gradientEnergy (psiCube ha hℓ m z u hu)) ≤
      gradientEnergy (uBand ha m u hu) +
        (2 * (d : ℝ) * CpsiPos ^ 2 / ℓ ^ 2) * ∫ x, (uBand ha m u hu).value x ^ 2 := by
  have hk : ∀ k : Fin d,
      Summable (fun z : Fin d → ℤ => ∫ x, (psiCube ha hℓ m z u hu).gradient k x ^ 2) ∧
      (∑' z : Fin d → ℤ, ∫ x, (psiCube ha hℓ m z u hu).gradient k x ^ 2) ≤
        (∫ x, (uBand ha m u hu).gradient k x ^ 2) +
          (2 * CpsiPos ^ 2 / ℓ ^ 2) * ∫ x, (uBand ha m u hu).value x ^ 2 := fun k => by
    have hH_int : Integrable (fun x => (uBand ha m u hu).gradient k x ^ 2 +
        (2 * CpsiPos ^ 2 / ℓ ^ 2) * (uBand ha m u hu).value x ^ 2) volume :=
      ((uBand ha m u hu).gradient_memLp k).integrable_sq.add
        ((uBand ha m u hu).value_memLp.integrable_sq.const_mul _)
    have hres := tsum_integral_le_of_summable
      (fun z => ((psiCube ha hℓ m z u hu).gradient_memLp k).integrable_sq)
      (fun _ _ => sq_nonneg _)
      (fun x => (psiCube_ims_pointwise ha hℓ m u hu k x).1)
      hH_int
      (ae_of_all _ fun x => add_nonneg (sq_nonneg _) (mul_nonneg (by positivity) (sq_nonneg _)))
      (ae_of_all _ fun x => (psiCube_ims_pointwise ha hℓ m u hu k x).2)
    rw [integral_add ((uBand ha m u hu).gradient_memLp k).integrable_sq
        ((uBand ha m u hu).value_memLp.integrable_sq.const_mul _),
      integral_const_mul] at hres
    exact hres
  have hrew : ∀ z : Fin d → ℤ, gradientEnergy (psiCube ha hℓ m z u hu) =
      ∑ k : Fin d, ∫ x, (psiCube ha hℓ m z u hu).gradient k x ^ 2 := fun z => by
    simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]
  simp_rw [hrew]
  refine ⟨summable_sum fun k _ => (hk k).1, ?_⟩
  rw [Summable.tsum_finsetSum fun k _ => (hk k).1]
  calc ∑ k : Fin d, ∑' z : Fin d → ℤ, ∫ x, (psiCube ha hℓ m z u hu).gradient k x ^ 2
      ≤ ∑ k : Fin d, ((∫ x, (uBand ha m u hu).gradient k x ^ 2) +
          (2 * CpsiPos ^ 2 / ℓ ^ 2) * ∫ x, (uBand ha m u hu).value x ^ 2) :=
        Finset.sum_le_sum fun k _ => (hk k).2
    _ = gradientEnergy (uBand ha m u hu) +
          (2 * (d : ℝ) * CpsiPos ^ 2 / ℓ ^ 2) * ∫ x, (uBand ha m u hu).value x ^ 2 := by
        rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
        simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]
        ring

private lemma bandF_sq_summable {a : ℝ} (_ha : 1 < a) (r : ℝ) :
    Summable (fun m : ℤ => bandF a m r ^ 2) := by
  by_cases hr : r ≤ 0
  · exact summable_of_ne_finset_zero (s := ∅) fun m _ => by simp [bandF, bandEta, hr]
  · push Not at hr
    set t : ℝ := 2 * Real.log r / Real.log a
    refine summable_of_ne_finset_zero (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun m hm => ?_
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hm
    simp only [bandF, bandEta, not_le.mpr hr, ite_false]
    rw [psi0_shift_eq_zero_of_ne t hm.1 hm.2]; ring

private lemma bandF'_sq_summable {a : ℝ} (_ha : 1 < a) (r : ℝ) :
    Summable (fun m : ℤ => bandF' a m r ^ 2) := by
  by_cases hr : r ≤ 0
  · exact summable_of_ne_finset_zero (s := ∅) fun m _ => by simp [bandF', hr]
  · push Not at hr
    set t : ℝ := 2 * Real.log r / Real.log a
    refine summable_of_ne_finset_zero (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun m hm => ?_
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hm
    simp only [bandF', not_le.mpr hr, ite_false]
    rw [psi0_shift_eq_zero_of_ne t hm.1 hm.2, deriv_psi0_shift_eq_zero_of_ne t hm.1 hm.2]; ring

lemma uBand_mass_tsum {d : ℕ} {a : ℝ} (ha : 1 < a) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u)
    (hu_nn : ∀ᵐ x ∂volume, 0 ≤ u.value x) :
    Summable (fun m : ℤ => ∫ x, (uBand ha m u hu).value x ^ 2) ∧
    (∑' m : ℤ, ∫ x, (uBand ha m u hu).value x ^ 2) = ∫ x, u.value x ^ 2 := by
  refine tsum_integral_eq_of_summable
    (fun m => (uBand ha m u hu).value_memLp.integrable_sq)
    (fun _ _ => sq_nonneg _)
    (fun x => bandF_sq_summable ha (u.value x))
    u.value_memLp.integrable_sq
    (ae_of_all _ fun _ => sq_nonneg _)
    (by filter_upwards [hu_nn] with x hx; exact bandF_sq_tsum ha hx)

lemma uBand_grad_energy_tsum_le {d : ℕ} {a : ℝ} (ha : 1 < a) (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) :
    Summable (fun m : ℤ => gradientEnergy (uBand ha m u hu)) ∧
    (∑' m : ℤ, gradientEnergy (uBand ha m u hu)) ≤
      2 * (1 + (2 / Real.log a) * CpsiPos) ^ 2 * gradientEnergy u := by
  set M := 2 * (1 + (2 / Real.log a) * CpsiPos) ^ 2
  have hM_nn : 0 ≤ M := by positivity
  have hk : ∀ k : Fin d,
      Summable (fun m : ℤ => ∫ x, (uBand ha m u hu).gradient k x ^ 2) ∧
      (∑' m : ℤ, ∫ x, (uBand ha m u hu).gradient k x ^ 2) ≤
        M * ∫ x, u.gradient k x ^ 2 := fun k => by
    have hres := tsum_integral_le_of_summable
      (fun m => ((uBand ha m u hu).gradient_memLp k).integrable_sq)
      (fun _ _ => sq_nonneg _)
      (fun x => by
        simp only [uBand, h1CompC1, mul_pow]
        exact (bandF'_sq_summable ha (u.value x)).mul_right _)
      ((u.gradient_memLp k).integrable_sq.const_mul M)
      (ae_of_all _ fun _ => mul_nonneg hM_nn (sq_nonneg _))
      (ae_of_all _ fun x => by
        simp only [uBand, h1CompC1, mul_pow, tsum_mul_right]
        exact mul_le_mul_of_nonneg_right (bandF'_sq_tsum_le ha (u.value x)) (sq_nonneg _))
    rwa [integral_const_mul] at hres
  have hrew : ∀ m : ℤ, gradientEnergy (uBand ha m u hu) =
      ∑ k : Fin d, ∫ x, (uBand ha m u hu).gradient k x ^ 2 := fun m => by
    simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]
  simp_rw [hrew]
  refine ⟨summable_sum fun k _ => (hk k).1, ?_⟩
  rw [Summable.tsum_finsetSum fun k _ => (hk k).1]
  calc ∑ k : Fin d, ∑' m : ℤ, ∫ x, (uBand ha m u hu).gradient k x ^ 2
      ≤ ∑ k : Fin d, M * ∫ x, u.gradient k x ^ 2 := Finset.sum_le_sum fun k _ => (hk k).2
    _ = M * gradientEnergy u := by
        rw [← Finset.mul_sum]; simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]

lemma uBand_weighted_mass_tsum_le {d : ℕ} (hd : 1 ≤ d) {a : ℝ} (ha : 1 < a)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u)
    (hu_nn : ∀ᵐ x ∂volume, 0 ≤ u.value x)
    (hfin : densityPowerIntegral u ≠ ⊤) :
    Summable (fun m : ℤ => a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha m u hu).value x ^ 2) ∧
    (∑' m : ℤ, a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha m u hu).value x ^ 2) ≤
      a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal := by
  have ha0 : 0 < a := by linarith
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  have hH_ae : AEStronglyMeasurable (fun x => (u.value x ^ 2) ^ (1 + 2 / (d : ℝ))) volume :=
    ((u.value_memLp.aestronglyMeasurable.pow 2).aemeasurable.pow_const _).aestronglyMeasurable
  have hH_int : Integrable (fun x => (u.value x ^ 2) ^ (1 + 2 / (d : ℝ))) volume := by
    refine ⟨hH_ae, ?_⟩
    rw [HasFiniteIntegral]
    have hrew : ∀ x, ‖(u.value x ^ 2) ^ (1 + 2 / (d : ℝ))‖ₑ =
        ENNReal.ofReal ((u.value x ^ 2) ^ (1 + 2 / (d : ℝ))) := fun x =>
      Real.enorm_eq_ofReal (Real.rpow_nonneg (sq_nonneg _) _)
    simp_rw [hrew]
    exact lt_top_iff_ne_top.mpr hfin
  have hH_eq : (∫ x, (u.value x ^ 2) ^ (1 + 2 / (d : ℝ))) = (densityPowerIntegral u).toReal := by
    have h1 := ofReal_integral_eq_lintegral_ofReal hH_int
      (ae_of_all _ fun _ => Real.rpow_nonneg (sq_nonneg _) _)
    have h2 : ENNReal.ofReal (∫ x, (u.value x ^ 2) ^ (1 + 2 / (d : ℝ))) = densityPowerIntegral u := h1
    rw [← h2, ENNReal.toReal_ofReal (integral_nonneg fun _ => Real.rpow_nonneg (sq_nonneg _) _)]
  have hpt : ∀ (m : ℤ) (x : Space (Fin d)),
      a ^ (2 * (m : ℝ) / (d : ℝ)) * (uBand ha m u hu).value x ^ 2 ≤
        a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (2 / (d : ℝ)) * (uBand ha m u hu).value x ^ 2 := by
    intro m x
    by_cases h0 : bandEta a m (u.value x) = 0
    · simp [uBand, h1CompC1, bandF, h0]
    · have hbd := bandEta_support_r_sq_bounds ha h0
      have h1 : a ^ (m : ℝ) ≤ a * u.value x ^ 2 := by
        have hmul : a * a ^ ((m : ℝ) - 1) = a ^ (m : ℝ) := by
          conv_lhs => arg 1; rw [← Real.rpow_one a]
          rw [← Real.rpow_add ha0]; congr 1; ring
        nlinarith [hbd.2.1]
      have hpow : a ^ (2 * (m : ℝ) / (d : ℝ)) ≤ a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (2 / (d : ℝ)) := by
        have hLHS : a ^ (2 * (m : ℝ) / (d : ℝ)) = (a ^ (m : ℝ)) ^ (2 / (d : ℝ)) := by
          rw [← Real.rpow_mul ha0.le]; congr 1; ring
        rw [hLHS, ← Real.mul_rpow ha0.le (sq_nonneg _)]
        exact Real.rpow_le_rpow (Real.rpow_pos_of_pos ha0 _).le h1 (by positivity)
      exact mul_le_mul_of_nonneg_right hpow (sq_nonneg _)
  have hsum_pt : ∀ x : Space (Fin d),
      Summable (fun m : ℤ => a ^ (2 * (m : ℝ) / (d : ℝ)) * (uBand ha m u hu).value x ^ 2) := fun x => by
    by_cases hr : u.value x ≤ 0
    · exact summable_of_ne_finset_zero (s := ∅) fun m _ => by simp [uBand, h1CompC1, bandF, bandEta, hr]
    · push Not at hr
      set t : ℝ := 2 * Real.log (u.value x) / Real.log a
      refine summable_of_ne_finset_zero (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun m hm => ?_
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hm
      simp only [uBand, h1CompC1, bandF, bandEta, not_le.mpr hr, ite_false]
      rw [psi0_shift_eq_zero_of_ne t hm.1 hm.2]; ring
  have hres := tsum_integral_le_of_summable
    (g := fun (m : ℤ) (x : Space (Fin d)) => a ^ (2 * (m : ℝ) / (d : ℝ)) * (uBand ha m u hu).value x ^ 2)
    (H := fun x => a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (1 + 2 / (d : ℝ)))
    (fun m => (uBand ha m u hu).value_memLp.integrable_sq.const_mul _)
    (fun m x => mul_nonneg (Real.rpow_pos_of_pos ha0 _).le (sq_nonneg _))
    hsum_pt
    (hH_int.const_mul _)
    (ae_of_all _ fun _ => mul_nonneg (Real.rpow_pos_of_pos ha0 _).le (Real.rpow_nonneg (sq_nonneg _) _))
    (by
      filter_upwards [hu_nn] with x hx
      calc ∑' m : ℤ, a ^ (2 * (m : ℝ) / (d : ℝ)) * (uBand ha m u hu).value x ^ 2
          ≤ ∑' m : ℤ, a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (2 / (d : ℝ)) * (uBand ha m u hu).value x ^ 2 :=
            (hsum_pt x).tsum_le_tsum (fun m => hpt m x) ((bandF_sq_summable ha (u.value x)).mul_left _)
        _ = a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (2 / (d : ℝ)) * ∑' m : ℤ, bandF a m (u.value x) ^ 2 := by
            rw [tsum_mul_left]; rfl
        _ = a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (2 / (d : ℝ)) * u.value x ^ 2 := by
            rw [bandF_sq_tsum ha hx]
        _ = a ^ (2 / (d : ℝ)) * (u.value x ^ 2) ^ (1 + 2 / (d : ℝ)) := by
            by_cases hx0 : u.value x = 0
            · simp [hx0, Real.zero_rpow (by positivity : (2 : ℝ) / (d : ℝ) ≠ 0),
                Real.zero_rpow (by positivity : 1 + (2 : ℝ) / (d : ℝ) ≠ 0)]
            · have hpos : 0 < u.value x ^ 2 := sq_pos_of_ne_zero hx0
              rw [Real.rpow_add hpos, Real.rpow_one]; ring)
  simp_rw [integral_const_mul] at hres
  rwa [hH_eq] at hres

/-! ### Section 3: Modulated Plane Waves and Disjoint-Support Cauchy–Schwarz -/

def planeWave {d : ℕ} (L : ℝ) (k : Fin d → ℤ) (c : ℝ) (x : Space (Fin d)) : ℂ :=
  (c : ℂ) * Complex.exp (Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ))

lemma planeWave_contDiff {d : ℕ} (L : ℝ) (k : Fin d → ℤ) (c : ℝ) :
    ContDiff ℝ (↑(⊤ : ℕ∞)) (planeWave L k c) := by
  unfold planeWave
  have hsum : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin d) => ∑ j : Fin d, (k j : ℝ) * x j) :=
    ContDiff.sum fun j _ =>
      (contDiff_const.of_le le_top).mul (((EuclideanSpace.proj j : Space (Fin d) →L[ℝ] ℝ).contDiff).of_le le_top)
  have hphase : ContDiff ℝ (↑(⊤ : ℕ∞)) (fun x : Space (Fin d) =>
      Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j : ℝ) : ℂ)) :=
    (contDiff_const.of_le le_top).mul
      ((Complex.ofRealCLM.contDiff.of_le le_top).comp ((contDiff_const.of_le le_top).mul hsum))
  exact (contDiff_const.of_le le_top).mul ((Complex.contDiff_exp (𝕜 := ℝ) (n := (↑(⊤ : ℕ∞) : WithTop ℕ∞))).comp hphase)

lemma planeWave_norm {d : ℕ} (L : ℝ) (k : Fin d → ℤ) {c : ℝ} (hc : 0 ≤ c) (x : Space (Fin d)) :
    ‖planeWave L k c x‖ = c := by
  simp only [planeWave, norm_mul, Complex.norm_real, Real.norm_of_nonneg hc]
  rw [mul_comm Complex.I, Complex.norm_exp_ofReal_mul_I, mul_one]

lemma planeWave_fderiv_basisFun {d : ℕ} (L : ℝ) (k : Fin d → ℤ) (c : ℝ)
    (x : Space (Fin d)) (a : Fin d) :
    fderiv ℝ (planeWave L k c) x (EuclideanSpace.basisFun (Fin d) ℝ a) =
      Complex.I * (((2 * Real.pi * (k a : ℝ) / L : ℝ) : ℂ)) * planeWave L k c x := by
  let e := EuclideanSpace.basisFun (Fin d) ℝ a
  have hline : HasDerivAt (fun t : ℝ => x + t • e) e 0 := by
    have h1 := ((hasDerivAt_id' (0 : ℝ)).smul_const e).const_add x
    rwa [one_smul] at h1
  have hcomp : HasDerivAt (fun t : ℝ => planeWave L k c (x + t • e)) (fderiv ℝ (planeWave L k c) x e) 0 := by
    have hf : HasFDerivAt (planeWave L k c) (fderiv ℝ (planeWave L k c) x) (x + (0 : ℝ) • e) := by
      simpa using ((planeWave_contDiff L k c).differentiable (by simp) x).hasFDerivAt
    exact hf.comp_hasDerivAt 0 hline
  have hlin_eq : (fun t : ℝ => (2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * (x + t • e) j) =
      fun t : ℝ => (2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j + (2 * Real.pi * (k a : ℝ) / L) * t := by
    ext t
    have hsum_t : (∑ j : Fin d, (k j : ℝ) * (x + t • e) j) =
        (∑ j : Fin d, (k j : ℝ) * x j) + (k a : ℝ) * t := by
      have hterm : ∀ j : Fin d, (k j : ℝ) * (x + t • e) j =
          (k j : ℝ) * x j + if j = a then (k a : ℝ) * t else 0 := fun j => by
        by_cases hj : j = a
        · subst hj; simp [e, EuclideanSpace.basisFun_apply]; ring
        · simp [e, EuclideanSpace.basisFun_apply, hj]
      simp_rw [hterm, Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    rw [hsum_t]; ring
  have h1 : HasDerivAt (fun t : ℝ => (2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * (x + t • e) j)
      (2 * Real.pi * (k a : ℝ) / L) 0 := by
    rw [hlin_eq]
    have h1' := ((hasDerivAt_id' (0 : ℝ)).const_mul (2 * Real.pi * (k a : ℝ) / L)).const_add
      ((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * x j)
    rwa [mul_one] at h1'
  have h2 : HasDerivAt (fun t : ℝ => Complex.I * (((2 * Real.pi / L) * ∑ j : Fin d, (k j : ℝ) * (x + t • e) j : ℝ) : ℂ))
      (Complex.I * ((2 * Real.pi * (k a : ℝ) / L : ℝ) : ℂ)) 0 :=
    (Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt 0 h1).const_mul Complex.I
  have h3 := ((Complex.hasDerivAt_exp _).comp 0 h2).const_mul (c : ℂ)
  have heq := hcomp.unique h3
  rw [heq]
  simp only [planeWave, zero_smul, add_zero]
  ring

def highModeOrbital {d : ℕ} (ψ : H1 (Fin d) ℝ) (hψ : IsTrueH1 ψ)
    (L : ℝ) (k : Fin d → ℤ) (c : ℝ) (hc : 0 ≤ c) : H1 (Fin d) ℂ :=
  h1MulSmoothComplex (h1OfReal ψ) (h1OfReal_isTrueH1 hψ) (planeWave L k c)
    (planeWave_contDiff L k c) c (c * (2 * Real.pi * (∑ j : Fin d, |(k j : ℝ)|) / |L|))
    (fun x => (planeWave_norm L k hc x).le)
    (fun a x => by
      rw [planeWave_fderiv_basisFun, norm_mul, norm_mul, Complex.norm_I, one_mul,
        Complex.norm_real, Real.norm_eq_abs, planeWave_norm L k hc x, mul_comm]
      refine mul_le_mul_of_nonneg_left ?_ hc
      rw [abs_div, abs_mul, abs_mul, abs_of_pos two_pos, abs_of_pos Real.pi_pos]
      gcongr
      exact Finset.single_le_sum (f := fun j : Fin d => |(k j : ℝ)|) (fun _ _ => abs_nonneg _) (Finset.mem_univ a))

lemma highModeOrbital_isTrueH1 {d : ℕ} (ψ : H1 (Fin d) ℝ) (hψ : IsTrueH1 ψ)
    (L : ℝ) (k : Fin d → ℤ) (c : ℝ) (hc : 0 ≤ c) :
    IsTrueH1 (highModeOrbital ψ hψ L k c hc) :=
  h1MulSmoothComplex_isTrueH1 _ _ _ _ _ _ _ _

lemma highModeOrbital_value_norm_sq {d : ℕ} (ψ : H1 (Fin d) ℝ) (hψ : IsTrueH1 ψ)
    (L : ℝ) (k : Fin d → ℤ) {c : ℝ} (hc : 0 ≤ c) (x : Space (Fin d)) :
    ‖(highModeOrbital ψ hψ L k c hc).value x‖ ^ 2 = c ^ 2 * ψ.value x ^ 2 := by
  simp only [highModeOrbital, h1MulSmoothComplex, h1OfReal, norm_mul, planeWave_norm L k hc x,
    Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]

lemma highModeOrbital_grad_norm_sq {d : ℕ} (ψ : H1 (Fin d) ℝ) (hψ : IsTrueH1 ψ)
    (L : ℝ) (k : Fin d → ℤ) {c : ℝ} (hc : 0 ≤ c) (a : Fin d) (x : Space (Fin d)) :
    ‖(highModeOrbital ψ hψ L k c hc).gradient a x‖ ^ 2 =
      c ^ 2 * (ψ.gradient a x ^ 2 + (2 * Real.pi * (k a : ℝ) / L) ^ 2 * ψ.value x ^ 2) := by
  simp only [highModeOrbital, h1MulSmoothComplex, h1OfReal, planeWave_fderiv_basisFun]
  set β : ℝ := 2 * Real.pi * (k a : ℝ) / L
  have hfac : Complex.I * (β : ℂ) * planeWave L k c x * (ψ.value x : ℂ) +
      planeWave L k c x * (ψ.gradient a x : ℂ) =
      planeWave L k c x * ((ψ.gradient a x : ℂ) + Complex.I * ((β * ψ.value x : ℝ) : ℂ)) := by
    push_cast; ring
  rw [hfac, norm_mul, planeWave_norm L k hc x, mul_pow]
  congr 1
  have hre : (((ψ.gradient a x : ℂ) + Complex.I * ((β * ψ.value x : ℝ) : ℂ)).re) = ψ.gradient a x := by simp
  have him : (((ψ.gradient a x : ℂ) + Complex.I * ((β * ψ.value x : ℝ) : ℂ)).im) = β * ψ.value x := by simp
  rw [Complex.sq_norm, Complex.normSq_apply, hre, him]; ring

lemma highModeOrbital_gradientEnergy {d : ℕ} (ψ : H1 (Fin d) ℝ) (hψ : IsTrueH1 ψ)
    (L : ℝ) (k : Fin d → ℤ) {c : ℝ} (hc : 0 ≤ c) :
    gradientEnergy (highModeOrbital ψ hψ L k c hc) =
      c ^ 2 * (gradientEnergy ψ + ((2 * Real.pi / L) ^ 2 * ∑ a : Fin d, (k a : ℝ) ^ 2) * ∫ x, ψ.value x ^ 2) := by
  unfold gradientEnergy
  have hterm : ∀ a : Fin d,
      (∫ x, ‖(highModeOrbital ψ hψ L k c hc).gradient a x‖ ^ 2) =
        c ^ 2 * ((∫ x, ‖ψ.gradient a x‖ ^ 2) + (2 * Real.pi / L) ^ 2 * (k a : ℝ) ^ 2 * ∫ x, ψ.value x ^ 2) := fun a => by
    simp_rw [highModeOrbital_grad_norm_sq ψ hψ L k hc a]
    rw [integral_const_mul, integral_add (ψ.gradient_memLp a).integrable_sq
      (ψ.value_memLp.integrable_sq.const_mul _), integral_const_mul]
    simp only [Real.norm_eq_abs, sq_abs]
    congr 1; ring
  simp_rw [hterm, ← Finset.mul_sum, Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum]

/-- Real Cauchy–Schwarz for `L²` functions on `Space (Fin d)` via quadratic discriminant. -/
private lemma integral_mul_sq_le_L2 {d : ℕ} {a b : Space (Fin d) → ℝ}
    (ha : MemLp a 2 volume) (hb : MemLp b 2 volume) :
    (∫ x, a x * b x) ^ 2 ≤ (∫ x, a x ^ 2) * (∫ x, b x ^ 2) := by
  set A : ℝ := ∫ x, a x ^ 2
  set B : ℝ := ∫ x, a x * b x
  set C : ℝ := ∫ x, b x ^ 2
  have hquad : ∀ t : ℝ, 0 ≤ A * t ^ 2 + 2 * B * t + C := fun t => by
    have hnn : 0 ≤ ∫ x, (t * a x + b x) ^ 2 := integral_nonneg fun _ => sq_nonneg _
    have hexp : (∫ x, (t * a x + b x) ^ 2) = A * t ^ 2 + 2 * B * t + C := by
      have h1 : (fun x => (t * a x + b x) ^ 2) =
          fun x => (t ^ 2 * a x ^ 2 + (2 * t) * (a x * b x)) + b x ^ 2 := by ext x; ring
      have hia : Integrable (fun x => t ^ 2 * a x ^ 2) volume := ha.integrable_sq.const_mul _
      have hib : Integrable (fun x => (2 * t) * (a x * b x)) volume := (ha.integrable_mul hb).const_mul _
      have hiab : Integrable (fun x => t ^ 2 * a x ^ 2 + (2 * t) * (a x * b x)) volume := hia.add hib
      rw [h1, integral_add hiab hb.integrable_sq, integral_add hia hib,
        integral_const_mul, integral_const_mul]
      ring
    linarith
  by_cases hA : A = 0
  · have hB0 : B = 0 := by
      by_contra hB
      have h := hquad (-(C + 1) / (2 * B))
      rw [hA, zero_mul, zero_add] at h
      have : 2 * B * (-(C + 1) / (2 * B)) = -(C + 1) := mul_div_cancel₀ _ (mul_ne_zero two_ne_zero hB)
      linarith
    rw [hA, hB0]; norm_num
  · have hA_pos : 0 < A := lt_of_le_of_ne (integral_nonneg fun _ => sq_nonneg _) (Ne.symm hA)
    have h := hquad (-B / A)
    have hsimp : A * (-B / A) ^ 2 + 2 * B * (-B / A) + C = (A * C - B ^ 2) / A := by
      field_simp [hA_pos.ne']; ring
    rw [hsimp, div_nonneg_iff] at h
    rcases h with ⟨h1, _⟩ | ⟨_, h2⟩
    · linarith
    · linarith

/-- Disjoint-support Cauchy–Schwarz for finitely many real `L²` functions paired against a complex `L²` function. -/
lemma cauchy_schwarz_disjoint_L2 {d K : ℕ} {M_max : ℝ} (hM : 0 ≤ M_max)
    (g : Fin K → Space (Fin d) → ℝ)
    (hg : ∀ b, MemLp (g b) 2 volume)
    (hdisj : ∀ b₁ b₂ x, b₁ ≠ b₂ → g b₁ x = 0 ∨ g b₂ x = 0)
    (hmass : ∀ b, ∫ x, g b x ^ 2 ≤ M_max)
    {f : Space (Fin d) → ℂ} (hf : MemLp f 2 volume) :
    (∑ b : Fin K, ‖∫ x, (g b x : ℂ) * f x‖ ^ 2) ≤ M_max * ∫ x, ‖f x‖ ^ 2 := by
  let gm : Fin K → Space (Fin d) → ℝ := fun b => (hg b).aestronglyMeasurable.mk (g b)
  have hgm_sm : ∀ b, StronglyMeasurable (gm b) := fun b => (hg b).aestronglyMeasurable.stronglyMeasurable_mk
  have hgm_ae : ∀ b, g b =ᵐ[volume] gm b := fun b => (hg b).aestronglyMeasurable.ae_eq_mk
  let E : Fin K → Set (Space (Fin d)) := fun b => {x | gm b x ≠ 0}
  have hE_meas : ∀ b, MeasurableSet (E b) := fun b =>
    (measurableSet_singleton (0 : ℝ)).compl.preimage (hgm_sm b).measurable
  have hgm_L2 : ∀ b, MemLp (gm b) 2 volume := fun b => (hg b).ae_eq (hgm_ae b)
  have hterm : ∀ b : Fin K,
      ‖∫ x, (g b x : ℂ) * f x‖ ^ 2 ≤ M_max * ∫ x, (E b).indicator (fun y => ‖f y‖ ^ 2) x := by
    intro b
    have hnorm_le : ‖∫ x, (g b x : ℂ) * f x‖ ≤
        ∫ x, |gm b x| * (E b).indicator (fun y => ‖f y‖) x := by
      have hae_eq : (fun x => (g b x : ℂ) * f x) =ᵐ[volume] fun x => (gm b x : ℂ) * f x := by
        filter_upwards [hgm_ae b] with x hx; rw [hx]
      rw [integral_congr_ae hae_eq]
      calc ‖∫ x, (gm b x : ℂ) * f x‖
          ≤ ∫ x, ‖(gm b x : ℂ) * f x‖ := norm_integral_le_integral_norm _
        _ = ∫ x, |gm b x| * (E b).indicator (fun y => ‖f y‖) x := by
            refine integral_congr_ae (ae_of_all _ fun x => ?_)
            by_cases hx : gm b x = 0
            · simp [hx]
            · have hmem : x ∈ E b := hx
              simp [Set.indicator_of_mem hmem, Complex.norm_real, Real.norm_eq_abs]
    have hEf_L2 : MemLp ((E b).indicator (fun y => ‖f y‖)) 2 volume :=
      hf.norm.indicator (hE_meas b).nullMeasurableSet
    have hgm_abs : MemLp (fun x => |gm b x|) 2 volume := (hgm_L2 b).abs
    have hcs := integral_mul_sq_le_L2 hgm_abs hEf_L2
    have hgm_mass : ∫ x, |gm b x| ^ 2 = ∫ x, g b x ^ 2 := by
      refine integral_congr_ae ?_
      filter_upwards [hgm_ae b] with x hx; rw [hx, sq_abs]
    have hEf_sq : (fun x => ((E b).indicator (fun y => ‖f y‖) x) ^ 2) =
        (E b).indicator (fun y => ‖f y‖ ^ 2) := by
      ext x; by_cases hx : x ∈ E b <;> simp [hx]
    rw [hgm_mass, hEf_sq] at hcs
    have hint_nn : 0 ≤ ∫ x, |gm b x| * (E b).indicator (fun y => ‖f y‖) x :=
      integral_nonneg fun x => mul_nonneg (abs_nonneg (gm b x))
        (Set.indicator_nonneg (fun _ _ => norm_nonneg _) x)
    calc ‖∫ x, (g b x : ℂ) * f x‖ ^ 2
        ≤ (∫ x, |gm b x| * (E b).indicator (fun y => ‖f y‖) x) ^ 2 := by
          nlinarith [norm_nonneg (∫ x, (g b x : ℂ) * f x), hint_nn]
      _ ≤ (∫ x, g b x ^ 2) * (∫ x, (E b).indicator (fun y => ‖f y‖ ^ 2) x) := hcs
      _ ≤ M_max * ∫ x, (E b).indicator (fun y => ‖f y‖ ^ 2) x :=
          mul_le_mul_of_nonneg_right (hmass b) (integral_nonneg fun x => Set.indicator_nonneg (fun _ _ => sq_nonneg _) x)
  calc ∑ b : Fin K, ‖∫ x, (g b x : ℂ) * f x‖ ^ 2
      ≤ ∑ b : Fin K, M_max * ∫ x, (E b).indicator (fun y => ‖f y‖ ^ 2) x := Finset.sum_le_sum fun b _ => hterm b
    _ = M_max * ∑ b : Fin K, ∫ x, (E b).indicator (fun y => ‖f y‖ ^ 2) x := (Finset.mul_sum _ _ _).symm
    _ = M_max * ∫ x, ∑ b : Fin K, (E b).indicator (fun y => ‖f y‖ ^ 2) x := by
        rw [integral_finsetSum Finset.univ fun b _ => hf.norm.integrable_sq.indicator (hE_meas b)]
    _ ≤ M_max * ∫ x, ‖f x‖ ^ 2 := by
        refine mul_le_mul_of_nonneg_left ?_ hM
        refine integral_mono_ae
          (integrable_finsetSum Finset.univ fun b _ => hf.norm.integrable_sq.indicator (hE_meas b))
          hf.norm.integrable_sq ?_
        have hall_ae : ∀ᵐ x ∂volume, ∀ b : Fin K, g b x = gm b x := ae_all_iff.mpr hgm_ae
        filter_upwards [hall_ae] with x hx
        by_cases hex : ∃ b : Fin K, x ∈ E b
        · obtain ⟨b₀, hb₀⟩ := hex
          have hother : ∀ b : Fin K, b ≠ b₀ → x ∉ E b := fun b hne hb => by
            have h1 : g b₀ x ≠ 0 := by rw [hx b₀]; exact hb₀
            have h2 : g b x ≠ 0 := by rw [hx b]; exact hb
            exact (hdisj b b₀ x hne).elim h2 h1
          rw [Finset.sum_eq_single b₀ (fun b _ hne => Set.indicator_of_notMem (hother b hne) _)
            (fun h => absurd (Finset.mem_univ b₀) h), Set.indicator_of_mem hb₀]
        · push Not at hex
          rw [Finset.sum_eq_zero fun b _ => Set.indicator_of_notMem (hex b) _]
          exact sq_nonneg _

/-! ### Section 4: 3^{d+1}-Coloring Disjointness and Main Semiclassical 1-RDM Theorem -/

private abbrev Color (d : ℕ) := Fin 3 × (Fin d → Fin 3)

private def latticeColor {d : ℕ} (p : ℤ × (Fin d → ℤ)) : Color d :=
  (⟨(p.1 % 3).toNat, by omega⟩, fun j => ⟨(p.2 j % 3).toNat, by omega⟩)

private lemma mod3_eq_abs_ge_three {x y : ℤ} (hne : x ≠ y)
    (hmod : (x % 3).toNat = (y % 3).toNat) :
    3 ≤ |x - y| := by
  have hx0 : 0 ≤ x % 3 := Int.emod_nonneg x (by norm_num)
  have hy0 : 0 ≤ y % 3 := Int.emod_nonneg y (by norm_num)
  have hmodZ : x % 3 = y % 3 := by omega
  have hdvd : (3 : ℤ) ∣ (x - y) := Int.dvd_iff_emod_eq_zero.mpr (by omega)
  obtain ⟨k, hk⟩ := hdvd
  have hk0 : k ≠ 0 := fun h => hne (by omega)
  have habs : 1 ≤ |k| := by
    rcases lt_or_gt_of_ne hk0 with h | h
    · rw [abs_of_neg h]; omega
    · rw [abs_of_pos h]; omega
  rw [hk, abs_mul, abs_of_pos (by norm_num : (0 : ℤ) < 3)]
  linarith

private lemma sameColor_psiCube_disjoint {d : ℕ} {a α : ℝ} (ha : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u)
    {p₁ p₂ : ℤ × (Fin d → ℤ)} (hne : p₁ ≠ p₂) (hcol : latticeColor p₁ = latticeColor p₂)
    (x : Space (Fin d)) :
    let ℓ : ℤ → ℝ := fun m => α * a ^ (-(m : ℝ) / (d : ℝ))
    have hℓ : ∀ m, 0 < ℓ m := fun m => mul_pos hα (Real.rpow_pos_of_pos (by linarith) _)
    ((psiCube ha (hℓ p₁.1) p₁.1 p₁.2 u hu).value x = 0 ∧
      ∀ k, (psiCube ha (hℓ p₁.1) p₁.1 p₁.2 u hu).gradient k x = 0) ∨
    ((psiCube ha (hℓ p₂.1) p₂.1 p₂.2 u hu).value x = 0 ∧
      ∀ k, (psiCube ha (hℓ p₂.1) p₂.1 p₂.2 u hu).gradient k x = 0) := by
  intro ℓ hℓ
  have hloga : 0 < Real.log a := Real.log_pos ha
  by_cases hm : p₁.1 ≠ p₂.1
  · have hmod : (p₁.1 % 3).toNat = (p₂.1 % 3).toNat := by
      have := congr_arg (fun c : Color d => c.1.val) hcol
      simpa [latticeColor] using this
    have hsep : 3 ≤ |p₁.1 - p₂.1| := mod3_eq_abs_ge_three hm hmod
    have hsepR : (3 : ℝ) ≤ |(p₁.1 : ℝ) - (p₂.1 : ℝ)| := by exact_mod_cast hsep
    by_cases hr : u.value x ≤ 0
    · left
      have hv0 : (uBand ha p₁.1 u hu).value x = 0 := by simp [uBand, h1CompC1, bandF, bandEta, hr]
      have hg0 : ∀ k, (uBand ha p₁.1 u hu).gradient k x = 0 := fun k => by simp [uBand, h1CompC1, bandF', hr]
      exact ⟨by simp [psiCube, h1MulSmoothReal, hv0], fun k => by simp [psiCube, h1MulSmoothReal, hv0, hg0 k]⟩
    · push Not at hr
      set t : ℝ := 2 * Real.log (u.value x) / Real.log a
      have hor : 1 ≤ |t - (p₁.1 : ℝ)| ∨ 1 ≤ |t - (p₂.1 : ℝ)| := by
        by_contra hboth; push Not at hboth
        have htri : |(p₁.1 : ℝ) - (p₂.1 : ℝ)| ≤ |t - (p₁.1 : ℝ)| + |t - (p₂.1 : ℝ)| := by
          have h1 := abs_sub_le (p₁.1 : ℝ) t (p₂.1 : ℝ)
          rw [abs_sub_comm (p₁.1 : ℝ) t] at h1; exact h1
        linarith
      rcases hor with h1 | h2
      · left
        have hψ0 : psi0 (t - (p₁.1 : ℝ)) = 0 := psi0_eq_zero_of_one_le_abs h1
        have hd0 : deriv psi0 (t - (p₁.1 : ℝ)) = 0 := deriv_psi0_eq_zero_of_one_le_abs h1
        have hv0 : (uBand ha p₁.1 u hu).value x = 0 := by
          simp [uBand, h1CompC1, bandF, bandEta, not_le.mpr hr, t, hψ0]
        have hg0 : ∀ k, (uBand ha p₁.1 u hu).gradient k x = 0 := fun k => by
          simp [uBand, h1CompC1, bandF', not_le.mpr hr, t, hψ0, hd0]
        exact ⟨by simp [psiCube, h1MulSmoothReal, hv0], fun k => by simp [psiCube, h1MulSmoothReal, hv0, hg0 k]⟩
      · right
        have hψ0 : psi0 (t - (p₂.1 : ℝ)) = 0 := psi0_eq_zero_of_one_le_abs h2
        have hd0 : deriv psi0 (t - (p₂.1 : ℝ)) = 0 := deriv_psi0_eq_zero_of_one_le_abs h2
        have hv0 : (uBand ha p₂.1 u hu).value x = 0 := by
          simp [uBand, h1CompC1, bandF, bandEta, not_le.mpr hr, t, hψ0]
        have hg0 : ∀ k, (uBand ha p₂.1 u hu).gradient k x = 0 := fun k => by
          simp [uBand, h1CompC1, bandF', not_le.mpr hr, t, hψ0, hd0]
        exact ⟨by simp [psiCube, h1MulSmoothReal, hv0], fun k => by simp [psiCube, h1MulSmoothReal, hv0, hg0 k]⟩
  · push Not at hm
    have hz_ne : p₁.2 ≠ p₂.2 := fun hz => hne (Prod.ext hm hz)
    have hex : ∃ j : Fin d, p₁.2 j ≠ p₂.2 j := by
      by_contra hall; push Not at hall; exact hz_ne (funext hall)
    obtain ⟨j, hj⟩ := hex
    have hmod : (p₁.2 j % 3).toNat = (p₂.2 j % 3).toNat := by
      have := congr_arg (fun c : Color d => (c.2 j).val) hcol
      simpa [latticeColor] using this
    have hsep : 3 ≤ |p₁.2 j - p₂.2 j| := mod3_eq_abs_ge_three hj hmod
    have hsepR : (3 : ℝ) ≤ |(p₁.2 j : ℝ) - (p₂.2 j : ℝ)| := by exact_mod_cast hsep
    set t : ℝ := x j / ℓ p₁.1
    have hor : 1 ≤ |t - (p₁.2 j : ℝ)| ∨ 1 ≤ |t - (p₂.2 j : ℝ)| := by
      by_contra hboth; push Not at hboth
      have htri : |(p₁.2 j : ℝ) - (p₂.2 j : ℝ)| ≤ |t - (p₁.2 j : ℝ)| + |t - (p₂.2 j : ℝ)| := by
        have h1 := abs_sub_le (p₁.2 j : ℝ) t (p₂.2 j : ℝ)
        rw [abs_sub_comm (p₁.2 j : ℝ) t] at h1; exact h1
      linarith
    rcases hor with h1 | h2
    · left
      have hψ0 : psi0 (t - (p₁.2 j : ℝ)) = 0 := psi0_eq_zero_of_one_le_abs h1
      have hd0 : deriv psi0 (t - (p₁.2 j : ℝ)) = 0 := deriv_psi0_eq_zero_of_one_le_abs h1
      have hχ0 : chiCube (ℓ p₁.1) p₁.2 x = 0 :=
        Finset.prod_eq_zero (Finset.mem_univ j) hψ0
      have hdχ0 : ∀ k, fderiv ℝ (chiCube (ℓ p₁.1) p₁.2) x (EuclideanSpace.basisFun (Fin d) ℝ k) = 0 := fun k => by
        rw [chiCube_fderiv_basisFun]
        by_cases hjk : j = k
        · subst hjk; rw [hd0]; ring
        · rw [Finset.prod_eq_zero (Finset.mem_erase.mpr ⟨hjk, Finset.mem_univ j⟩) hψ0, mul_zero]
      exact ⟨by simp [psiCube, h1MulSmoothReal, hχ0],
        fun k => by simp only [psiCube, h1MulSmoothReal, hχ0, hdχ0 k, zero_smul, add_zero]⟩
    · right
      have ht2 : x j / ℓ p₂.1 = t := by rw [← hm]
      have hψ0 : psi0 (x j / ℓ p₂.1 - (p₂.2 j : ℝ)) = 0 := by rw [ht2]; exact psi0_eq_zero_of_one_le_abs h2
      have hd0 : deriv psi0 (x j / ℓ p₂.1 - (p₂.2 j : ℝ)) = 0 := by rw [ht2]; exact deriv_psi0_eq_zero_of_one_le_abs h2
      have hχ0 : chiCube (ℓ p₂.1) p₂.2 x = 0 :=
        Finset.prod_eq_zero (Finset.mem_univ j) hψ0
      have hdχ0 : ∀ k, fderiv ℝ (chiCube (ℓ p₂.1) p₂.2) x (EuclideanSpace.basisFun (Fin d) ℝ k) = 0 := fun k => by
        rw [chiCube_fderiv_basisFun]
        by_cases hjk : j = k
        · subst hjk; rw [hd0]; ring
        · rw [Finset.prod_eq_zero (Finset.mem_erase.mpr ⟨hjk, Finset.mem_univ j⟩) hψ0, mul_zero]
      exact ⟨by simp [psiCube, h1MulSmoothReal, hχ0],
        fun k => by simp only [psiCube, h1MulSmoothReal, hχ0, hdχ0 k, zero_smul, add_zero]⟩

private def enumLattice (d : ℕ) : ℕ ≃ ℤ × (Fin d → ℤ) :=
  (@Denumerable.eqv (ℤ × (Fin d → ℤ))
    (@Denumerable.ofEncodableOfInfinite (ℤ × (Fin d → ℤ))
      (Encodable.ofCountable _) inferInstance)).symm

private lemma summable_prod_of_iterated {α β : Type*} [Countable α] [Countable β]
    {f : α → β → ℝ} (hf_nn : ∀ a b, 0 ≤ f a b)
    (hf_inner : ∀ a, Summable (fun b => f a b))
    (hf_outer : Summable (fun a => ∑' b, f a b)) :
    Summable (fun p : α × β => f p.1 p.2) ∧
    (∑' p : α × β, f p.1 p.2) = ∑' a, ∑' b, f a b := by
  classical
  have hsumm : Summable (fun p : α × β => f p.1 p.2) := by
    refine summable_of_sum_le (fun p => hf_nn p.1 p.2) (c := ∑' a, ∑' b, f a b) fun s => ?_
    let s1 : Finset α := s.image Prod.fst
    let s2 : Finset β := s.image Prod.snd
    have hsub : s ⊆ s1 ×ˢ s2 := fun p hp =>
      Finset.mem_product.mpr ⟨Finset.mem_image_of_mem _ hp, Finset.mem_image_of_mem _ hp⟩
    calc ∑ p ∈ s, f p.1 p.2
        ≤ ∑ p ∈ s1 ×ˢ s2, f p.1 p.2 := Finset.sum_le_sum_of_subset_of_nonneg hsub fun p _ _ => hf_nn p.1 p.2
      _ = ∑ a ∈ s1, ∑ b ∈ s2, f a b := Finset.sum_product s1 s2 _
      _ ≤ ∑ a ∈ s1, ∑' b, f a b :=
          Finset.sum_le_sum fun a _ => (hf_inner a).sum_le_tsum s2 fun b _ => hf_nn a b
      _ ≤ ∑' a, ∑' b, f a b := hf_outer.sum_le_tsum s1 fun a _ => tsum_nonneg fun b => hf_nn a b
  exact ⟨hsumm, hsumm.tsum_prod⟩

private lemma integrable_bandEta_chiCube_mul {d : ℕ} {a ℓ : ℝ} (m : ℤ) (z : Fin d → ℤ)
    (u : H1 (Fin d) ℝ) {f : Space (Fin d) → ℂ} (hf : MemLp f 2 volume) :
    Integrable (fun x => bandEta a m (u.value x) ^ 2 * chiCube ℓ z x ^ 2 * ‖f x‖ ^ 2) volume := by
  have hη_ae : AEStronglyMeasurable (fun x => bandEta a m (u.value x)) volume := by
    have hmeas : Measurable (bandEta a m) := by
      unfold bandEta
      exact Measurable.ite measurableSet_Iic measurable_const
        (psi0_contDiff.continuous.measurable.comp
          (((Real.measurable_log.const_mul 2).div_const _).sub measurable_const))
    exact (hmeas.comp_aemeasurable u.value_memLp.aestronglyMeasurable.aemeasurable).aestronglyMeasurable
  refine hf.norm.integrable_sq.mono'
    (((hη_ae.pow 2).mul ((chiCube_contDiff ℓ z).continuous.aestronglyMeasurable.pow 2)).mul
      hf.norm.integrable_sq.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
  have hη1 : bandEta a m (u.value x) ^ 2 ≤ 1 := by
    unfold bandEta; split_ifs
    · norm_num
    · nlinarith [psi0_nonneg (2 * Real.log (u.value x) / Real.log a - (m : ℝ)),
        psi0_le_one (2 * Real.log (u.value x) / Real.log a - (m : ℝ))]
  have hχ1 : chiCube ℓ z x ^ 2 ≤ 1 := by
    nlinarith [chiCube_nonneg ℓ z x, chiCube_le_one ℓ z x]
  rw [Real.norm_of_nonneg (by positivity)]
  calc bandEta a m (u.value x) ^ 2 * chiCube ℓ z x ^ 2 * ‖f x‖ ^ 2
      ≤ 1 * 1 * ‖f x‖ ^ 2 :=
        mul_le_mul_of_nonneg_right (mul_le_mul hη1 hχ1 (sq_nonneg _) zero_le_one) (sq_nonneg _)
    _ = ‖f x‖ ^ 2 := by ring

private lemma highMode_op_bound_single {d q : ℕ} (hd : 1 ≤ d) (hq : 1 ≤ q)
    {η a α cMode : ℝ} (ha1 : 1 < a) (hα : 0 < α) (h12η : 0 < 1 - 2 * η) (hcMode_pos : 0 < cMode)
    (Λ : Finset (Fin d → ℤ)) (hΛ_pos : 0 < Λ.card)
    (hα_exact : (2 * α) ^ d * a / ((q : ℝ) * (1 - 2 * η)) = (Λ.card : ℝ))
    (hcMode_sq : cMode ^ 2 = ((q : ℝ) * (Λ.card : ℝ))⁻¹)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (m : ℤ) (z : Fin d → ℤ)
    {f : Space (Fin d) → ℂ} (hf : MemLp f 2 volume) :
    let ℓm : ℝ := α * a ^ (-(m : ℝ) / (d : ℝ))
    have hℓm : 0 < ℓm := mul_pos hα (Real.rpow_pos_of_pos (by linarith) _)
    (∑ k ∈ Λ, ‖∫ x, star ((highModeOrbital (psiCube ha1 hℓm m z u hu)
        (psiCube_isTrueH1 ha1 hℓm m z u hu) (2 * ℓm) k cMode hcMode_pos.le).value x) * f x‖ ^ 2) ≤
      (1 - 2 * η) * ∫ x, bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2 := by
  intro ℓm hℓm
  have ha0 : 0 < a := by linarith
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  have hq_pos : (0 : ℝ) < (q : ℝ) := by positivity
  have hΛ_card_pos : (0 : ℝ) < (Λ.card : ℝ) := by exact_mod_cast hΛ_pos
  set L : ℝ := 2 * ℓm
  have hL_pos : 0 < L := by positivity
  let ψp := psiCube ha1 hℓm m z u hu
  have hψ_bdd : ∀ x, ‖ψp.value x‖ ≤ a ^ (((m : ℝ) + 1) / 2) := fun x => by
    simp only [ψp, psiCube, h1MulSmoothReal, uBand, h1CompC1, smul_eq_mul, bandF]
    by_cases h0 : bandEta a m (u.value x) = 0
    · simp [h0]; exact (Real.rpow_pos_of_pos ha0 _).le
    · have hbd := bandEta_support_r_sq_bounds ha1 h0
      have hle_r : u.value x ≤ a ^ (((m : ℝ) + 1) / 2) := by
        have hpow : (a ^ (((m : ℝ) + 1) / 2)) ^ 2 = a ^ ((m : ℝ) + 1) := by
          rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le]; congr 1; push_cast; ring
        nlinarith [hbd.1, hbd.2.2, Real.rpow_pos_of_pos ha0 (((m : ℝ) + 1) / 2)]
      have hη_le : 0 ≤ bandEta a m (u.value x) ∧ bandEta a m (u.value x) ≤ 1 := by
        simp only [bandEta, not_le.mpr hbd.1, ite_false]
        exact ⟨psi0_nonneg _, psi0_le_one _⟩
      have hχ_le : 0 ≤ chiCube ℓm z x ∧ chiCube ℓm z x ≤ 1 :=
        ⟨chiCube_nonneg _ _ _, chiCube_le_one _ _ _⟩
      rw [Real.norm_of_nonneg (mul_nonneg hχ_le.1 (mul_nonneg hbd.1.le hη_le.1))]
      calc chiCube ℓm z x * (u.value x * bandEta a m (u.value x))
          ≤ 1 * (u.value x * 1) :=
            mul_le_mul hχ_le.2 (mul_le_mul_of_nonneg_left hη_le.2 hbd.1.le)
              (mul_nonneg hbd.1.le hη_le.1) zero_le_one
        _ = u.value x := by ring
        _ ≤ a ^ (((m : ℝ) + 1) / 2) := hle_r
  have hψf_L2 : MemLp (fun x => (ψp.value x : ℂ) * f x) 2 volume := by
    refine (hf.norm.const_mul (a ^ (((m : ℝ) + 1) / 2))).mono'
      ((Complex.ofRealCLM.comp_memLp' ψp.value_memLp).aestronglyMeasurable.mul
        hf.aestronglyMeasurable) (ae_of_all _ fun x => ?_)
    rw [norm_mul, Complex.norm_real]
    exact mul_le_mul_of_nonneg_right (hψ_bdd x) (norm_nonneg _)
  have hψf_supp : ∀ x, x ∉ boxSet z L → (ψp.value x : ℂ) * f x = 0 := fun x hx => by
    have h0 : chiCube ℓm z x = 0 := chiCube_eq_zero_of_not_mem_box hℓm z hx
    simp [ψp, psiCube, h1MulSmoothReal, h0]
  have hmode_rel : ∀ k : Fin d → ℤ,
      ‖∫ x, star ((highModeOrbital ψp (psiCube_isTrueH1 ha1 hℓm m z u hu) L k cMode hcMode_pos.le).value x) * f x‖ ^ 2 =
        cMode ^ 2 * L ^ d *
          ‖∫ x, star (boxFourierMode L k x) * ((ψp.value x : ℂ) * f x)‖ ^ 2 := fun k => by
    simp only [highModeOrbital, h1MulSmoothComplex, h1OfReal]
    have hpt_eq : ∀ x, star (planeWave L k cMode x * (ψp.value x : ℂ)) * f x =
        ((cMode * L ^ ((d : ℝ) / 2) : ℝ) : ℂ) *
          (star (boxFourierMode L k x) * ((ψp.value x : ℂ) * f x)) := fun x => by
      simp only [planeWave, boxFourierMode, star_mul', Complex.star_def, Complex.conj_ofReal]
      have hLcancel : L ^ ((d : ℝ) / 2) * L ^ (-(d : ℝ) / 2) = 1 := by
        rw [← Real.rpow_add hL_pos, show (d : ℝ) / 2 + -(d : ℝ) / 2 = 0 by ring, Real.rpow_zero]
      push_cast
      calc (cMode : ℂ) * (starRingEnd ℂ) (Complex.exp _) * (ψp.value x : ℂ) * f x
          = (cMode : ℂ) * ((L ^ ((d : ℝ) / 2) * L ^ (-(d : ℝ) / 2) : ℝ) : ℂ) *
              (starRingEnd ℂ) (Complex.exp _) * ((ψp.value x : ℂ) * f x) := by
              rw [hLcancel, Complex.ofReal_one, mul_one]; ring
        _ = _ := by push_cast; ring
    simp_rw [hpt_eq, integral_const_mul, norm_mul, Complex.norm_real,
      Real.norm_of_nonneg (mul_nonneg hcMode_pos.le (Real.rpow_pos_of_pos hL_pos _).le), mul_pow]
    have hLsq : (L ^ ((d : ℝ) / 2)) ^ 2 = L ^ d := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hL_pos.le,
        show (d : ℝ) / 2 * ((2 : ℕ) : ℝ) = ((d : ℕ) : ℝ) by push_cast; ring, Real.rpow_natCast]
    rw [hLsq]
  change (∑ k ∈ Λ, ‖∫ x, star ((highModeOrbital ψp (psiCube_isTrueH1 ha1 hℓm m z u hu)
      L k cMode hcMode_pos.le).value x) * f x‖ ^ 2) ≤ _
  simp_rw [hmode_rel, ← Finset.mul_sum]
  have hbess := box_fourier_bessel hL_pos Λ hψf_L2 hψf_supp
  have hconst : cMode ^ 2 * L ^ d = ((1 - 2 * η) / a) * a ^ (-(m : ℝ)) := by
    have hLd : L ^ d = (2 * α) ^ d * a ^ (-(m : ℝ)) := by
      simp only [L, ℓm]
      have hpow : (a ^ (-(m : ℝ) / (d : ℝ))) ^ d = a ^ (-(m : ℝ)) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le,
          show -(m : ℝ) / (d : ℝ) * (d : ℝ) = -(m : ℝ) by field_simp [hd_pos.ne']]
      rw [show 2 * (α * a ^ (-(m : ℝ) / (d : ℝ))) = (2 * α) * a ^ (-(m : ℝ) / (d : ℝ)) by ring,
        mul_pow, hpow]
    rw [hcMode_sq, hLd]
    have h2α : (2 * α) ^ d = (q : ℝ) * (1 - 2 * η) * (Λ.card : ℝ) / a := by
      have hne : (q : ℝ) * (1 - 2 * η) ≠ 0 := by positivity
      rw [div_eq_iff hne] at hα_exact
      rw [eq_div_iff ha0.ne']; linarith
    rw [h2α]
    field_simp [hq_pos.ne', hΛ_card_pos.ne', ha0.ne']
  have hpt_bound : ∀ x, cMode ^ 2 * L ^ d * ‖(ψp.value x : ℂ) * f x‖ ^ 2 ≤
      (1 - 2 * η) * (bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2) := fun x => by
    rw [hconst, norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]
    simp only [ψp, psiCube, h1MulSmoothReal, uBand, h1CompC1, smul_eq_mul, bandF, mul_pow]
    by_cases h0 : bandEta a m (u.value x) = 0
    · simp [h0]
    · have hbd := bandEta_support_r_sq_bounds ha1 h0
      have ha_le : a ^ (-(m : ℝ)) * u.value x ^ 2 ≤ a := by
        have h1 : a ^ (-(m : ℝ)) * a ^ ((m : ℝ) + 1) = a := by rw [← Real.rpow_add ha0]; simp
        calc a ^ (-(m : ℝ)) * u.value x ^ 2
            ≤ a ^ (-(m : ℝ)) * a ^ ((m : ℝ) + 1) :=
              mul_le_mul_of_nonneg_left hbd.2.2.le (Real.rpow_pos_of_pos ha0 _).le
          _ = a := h1
      have hfac2 : ((1 - 2 * η) / a) * a = 1 - 2 * η := div_mul_cancel₀ _ ha0.ne'
      have hmain : ((1 - 2 * η) / a) * (a ^ (-(m : ℝ)) * u.value x ^ 2) ≤ 1 - 2 * η := by
        calc ((1 - 2 * η) / a) * (a ^ (-(m : ℝ)) * u.value x ^ 2)
            ≤ ((1 - 2 * η) / a) * a := mul_le_mul_of_nonneg_left ha_le (by positivity)
          _ = 1 - 2 * η := hfac2
      calc ((1 - 2 * η) / a) * a ^ (-(m : ℝ)) *
            (chiCube ℓm z x ^ 2 * (u.value x ^ 2 * bandEta a m (u.value x) ^ 2) * ‖f x‖ ^ 2)
          = (((1 - 2 * η) / a) * (a ^ (-(m : ℝ)) * u.value x ^ 2)) *
              (bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2) := by ring
        _ ≤ (1 - 2 * η) * (bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2) :=
            mul_le_mul_of_nonneg_right hmain (by positivity)
  have hint_rhs := integrable_bandEta_chiCube_mul (a := a) (ℓ := ℓm) m z u hf
  calc cMode ^ 2 * L ^ d * ∑ k ∈ Λ, ‖∫ x, star (boxFourierMode L k x) * ((ψp.value x : ℂ) * f x)‖ ^ 2
      ≤ cMode ^ 2 * L ^ d * ∫ x, ‖(ψp.value x : ℂ) * f x‖ ^ 2 := mul_le_mul_of_nonneg_left hbess (by positivity)
    _ = ∫ x, cMode ^ 2 * L ^ d * ‖(ψp.value x : ℂ) * f x‖ ^ 2 := (integral_const_mul _ _).symm
    _ ≤ ∫ x, (1 - 2 * η) * (bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2) :=
        integral_mono (hψf_L2.norm.integrable_sq.const_mul _) (hint_rhs.const_mul _) hpt_bound
    _ = (1 - 2 * η) * ∫ x, bandEta a m (u.value x) ^ 2 * chiCube ℓm z x ^ 2 * ‖f x‖ ^ 2 :=
        integral_const_mul _ _

private lemma sum_H_bandEta_chiCube_le_one {d : ℕ} {a : ℝ} (ha1 : 1 < a)
    (ℓ : ℤ → ℝ) (H : Finset (ℤ × (Fin d → ℤ))) (r : ℝ) (x : Space (Fin d)) :
    (∑ p ∈ H, bandEta a p.1 r ^ 2 * chiCube (ℓ p.1) p.2 x ^ 2) ≤ 1 := by
  classical
  let ms : Finset ℤ := H.image Prod.fst
  let zs : Finset (Fin d → ℤ) := H.image Prod.snd
  have hsub : H ⊆ ms ×ˢ zs := fun p hp =>
    Finset.mem_product.mpr ⟨Finset.mem_image_of_mem _ hp, Finset.mem_image_of_mem _ hp⟩
  calc ∑ p ∈ H, bandEta a p.1 r ^ 2 * chiCube (ℓ p.1) p.2 x ^ 2
      ≤ ∑ p ∈ ms ×ˢ zs, bandEta a p.1 r ^ 2 * chiCube (ℓ p.1) p.2 x ^ 2 :=
        Finset.sum_le_sum_of_subset_of_nonneg hsub fun _ _ _ => mul_nonneg (sq_nonneg _) (sq_nonneg _)
    _ = ∑ m ∈ ms, bandEta a m r ^ 2 * ∑ z ∈ zs, chiCube (ℓ m) z x ^ 2 := by
        rw [Finset.sum_product]; simp only [← Finset.mul_sum]
    _ ≤ ∑ m ∈ ms, bandEta a m r ^ 2 * 1 := by
        refine Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left ?_ (sq_nonneg _)
        have hsumm_z : Summable (fun z : Fin d → ℤ => chiCube (ℓ m) z x ^ 2) :=
          summable_of_ne_finset_zero (s := activeCubes (ℓ m) x) fun z hz => by
            rw [chiCube_eq_zero_of_not_mem_active (ℓ m) x hz, zero_pow two_ne_zero]
        calc ∑ z ∈ zs, chiCube (ℓ m) z x ^ 2
            ≤ ∑' z : Fin d → ℤ, chiCube (ℓ m) z x ^ 2 := hsumm_z.sum_le_tsum zs fun _ _ => sq_nonneg _
          _ = 1 := chiCube_sq_tsum_eq_one (ℓ m) x
    _ = ∑ m ∈ ms, bandEta a m r ^ 2 := by simp
    _ ≤ 1 := by
        by_cases hr : r ≤ 0
        · simp [bandEta, hr]
        · push Not at hr
          set t : ℝ := 2 * Real.log r / Real.log a
          have hsumm_m : Summable (fun m : ℤ => bandEta a m r ^ 2) :=
            summable_of_ne_finset_zero (s := ({⌊t⌋, ⌊t⌋ + 1} : Finset ℤ)) fun m hm => by
              simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hm
              simp only [bandEta, not_le.mpr hr, ite_false]
              rw [psi0_shift_eq_zero_of_ne t hm.1 hm.2, zero_pow two_ne_zero]
          calc ∑ m ∈ ms, bandEta a m r ^ 2
              ≤ ∑' m : ℤ, bandEta a m r ^ 2 := hsumm_m.sum_le_tsum ms fun _ _ => sq_nonneg _
            _ = 1 := bandEta_sq_tsum ha1 hr

private lemma sum_color_bin_tsum {d : ℕ}
    (enum : ℕ ≃ ℤ × (Fin d → ℤ))
    (Kcol : Color d → ℕ) (binCol : ∀ c : Color d, ℕ → Fin (Kcol c))
    (P : ℤ × (Fin d → ℤ) → Prop) [DecidablePred P]
    (F : ℤ × (Fin d → ℤ) → ℝ) (hF_nn : ∀ p, 0 ≤ F p) (hF_summ : Summable F) :
    (∑ c : Color d, ∑ b : Fin (Kcol c),
      ∑' n : ℕ, if latticeColor (enum n) = c ∧ P (enum n) ∧ binCol c n = b then F (enum n) else 0) =
      ∑' p : ℤ × (Fin d → ℤ), if P p then F p else 0 := by
  have hsumm_n : Summable (fun n : ℕ => F (enum n)) := hF_summ.comp_injective enum.injective
  have hinner : ∀ c : Color d,
      (∑ b : Fin (Kcol c),
        ∑' n : ℕ, if latticeColor (enum n) = c ∧ P (enum n) ∧ binCol c n = b then F (enum n) else 0) =
      ∑' n : ℕ, if latticeColor (enum n) = c ∧ P (enum n) then F (enum n) else 0 := fun c => by
    rw [← Summable.tsum_finsetSum fun b _ =>
      hsumm_n.of_nonneg_of_le (fun n => by split_ifs <;> [exact hF_nn _; exact le_rfl])
        (fun n => by split_ifs <;> [exact le_rfl; exact hF_nn _])]
    refine tsum_congr fun n => ?_
    by_cases hc : latticeColor (enum n) = c ∧ P (enum n)
    · simp only [hc, true_and, ite_true]
      rw [Finset.sum_eq_single (binCol c n) (fun b _ hne => by simp [hne.symm])
        (fun h => absurd (Finset.mem_univ _) h), ite_eq_left rfl]
    · by_cases h1 : latticeColor (enum n) = c
      · have h2 : ¬ P (enum n) := fun hp => hc ⟨h1, hp⟩
        simp [h1, h2]
      · simp [h1]
  simp_rw [hinner]
  rw [← Summable.tsum_finsetSum fun c _ =>
    hsumm_n.of_nonneg_of_le (fun n => by split_ifs <;> [exact hF_nn _; exact le_rfl])
      (fun n => by split_ifs <;> [exact le_rfl; exact hF_nn _])]
  rw [← Equiv.tsum_eq enum (fun p => if P p then F p else 0)]
  refine tsum_congr fun n => ?_
  rw [Finset.sum_eq_single (latticeColor (enum n))
    (fun c _ hne => by simp [hne.symm]) (fun h => absurd (Finset.mem_univ _) h)]
  simp


private noncomputable def rdmScale (d : ℕ) (a α : ℝ) (m : ℤ) : ℝ :=
  α * a ^ (-(m : ℝ) / (d : ℝ))

private lemma rdmScale_pos (d : ℕ) {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α) (m : ℤ) :
    0 < rdmScale d a α m :=
  mul_pos hα (Real.rpow_pos_of_pos (by linarith) _)

private noncomputable def rdmPsi {d : ℕ} {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (p : ℤ × (Fin d → ℤ)) : H1 (Fin d) ℝ :=
  psiCube ha1 (rdmScale_pos d ha1 hα p.1) p.1 p.2 u hu

private lemma rdmPsi_isTrueH1 {d : ℕ} {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (p : ℤ × (Fin d → ℤ)) :
    IsTrueH1 (rdmPsi ha1 hα u hu p) :=
  psiCube_isTrueH1 ha1 (rdmScale_pos d ha1 hα p.1) p.1 p.2 u hu

private lemma rdm_mass_all {d : ℕ} {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (hu_nn : ∀ᵐ x ∂volume, 0 ≤ u.value x)
    (N : ℕ) (hu_mass : ∫ x, u.value x ^ 2 = (N : ℝ)) :
    Summable (fun p : ℤ × (Fin d → ℤ) => ∫ x, (rdmPsi ha1 hα u hu p).value x ^ 2) ∧
    (∑' p : ℤ × (Fin d → ℤ), ∫ x, (rdmPsi ha1 hα u hu p).value x ^ 2) = (N : ℝ) := by
  have hinner : ∀ m : ℤ,
      Summable (fun z : Fin d → ℤ => ∫ x, (rdmPsi ha1 hα u hu (m, z)).value x ^ 2) ∧
      (∑' z : Fin d → ℤ, ∫ x, (rdmPsi ha1 hα u hu (m, z)).value x ^ 2) =
        ∫ x, (uBand ha1 m u hu).value x ^ 2 :=
    fun m => psiCube_mass_tsum ha1 (rdmScale_pos d ha1 hα m) m u hu
  have houter := uBand_mass_tsum ha1 u hu hu_nn
  have h1 := summable_prod_of_iterated
    (f := fun (m : ℤ) (z : Fin d → ℤ) => ∫ x, (rdmPsi ha1 hα u hu (m, z)).value x ^ 2)
    (fun _ _ => integral_nonneg fun _ => sq_nonneg _) (fun m => (hinner m).1)
    (by simp_rw [(hinner _).2]; exact houter.1)
  refine ⟨h1.1, ?_⟩
  rw [h1.2]
  simp_rw [(hinner _).2]
  exact houter.2.trans hu_mass

private lemma rdm_grad_all {d : ℕ} (hd1 : 1 ≤ d) {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (hu_nn : ∀ᵐ x ∂volume, 0 ≤ u.value x)
    (hfin_pow : densityPowerIntegral u ≠ ⊤) :
    Summable (fun p : ℤ × (Fin d → ℤ) => gradientEnergy (rdmPsi ha1 hα u hu p)) ∧
    (∑' p : ℤ × (Fin d → ℤ), gradientEnergy (rdmPsi ha1 hα u hu p)) ≤
      2 * (1 + (2 / Real.log a) * CpsiPos) ^ 2 * gradientEnergy u +
        (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal := by
  have ha0 : 0 < a := by linarith
  have hℓ_inv_sq : ∀ m : ℤ, 1 / (rdmScale d a α m) ^ 2 = a ^ (2 * (m : ℝ) / (d : ℝ)) / α ^ 2 := fun m => by
    simp only [rdmScale, mul_pow]
    have hpow : (a ^ (-(m : ℝ) / (d : ℝ))) ^ 2 = (a ^ (2 * (m : ℝ) / (d : ℝ)))⁻¹ := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le, ← Real.rpow_neg ha0.le]
      congr 1; push_cast; ring
    rw [hpow]; field_simp [hα.ne', (Real.rpow_pos_of_pos ha0 _).ne']
  have hgrad_inner : ∀ m : ℤ,
      Summable (fun z : Fin d → ℤ => gradientEnergy (rdmPsi ha1 hα u hu (m, z))) ∧
      (∑' z : Fin d → ℤ, gradientEnergy (rdmPsi ha1 hα u hu (m, z))) ≤
        gradientEnergy (uBand ha1 m u hu) +
          (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) *
            (a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2) := fun m => by
    have h1 := psiCube_grad_energy_tsum_le ha1 (rdmScale_pos d ha1 hα m) m u hu
    refine ⟨h1.1, h1.2.trans_eq ?_⟩
    have hcoef : 2 * (d : ℝ) * CpsiPos ^ 2 / rdmScale d a α m ^ 2 =
        (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * a ^ (2 * (m : ℝ) / (d : ℝ)) := by
      have := hℓ_inv_sq m
      calc 2 * (d : ℝ) * CpsiPos ^ 2 / rdmScale d a α m ^ 2
          = (2 * (d : ℝ) * CpsiPos ^ 2) * (1 / rdmScale d a α m ^ 2) := by ring
        _ = (2 * (d : ℝ) * CpsiPos ^ 2) * (a ^ (2 * (m : ℝ) / (d : ℝ)) / α ^ 2) := by rw [this]
        _ = _ := by ring
    rw [hcoef]; ring
  have hgrad_outer := uBand_grad_energy_tsum_le ha1 u hu
  have hwmass_outer := uBand_weighted_mass_tsum_le hd1 ha1 u hu hu_nn hfin_pow
  have hdom_summ : Summable (fun m : ℤ => gradientEnergy (uBand ha1 m u hu) +
      (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) *
        (a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2)) :=
    hgrad_outer.1.add (hwmass_outer.1.mul_left _)
  have houter_summ : Summable (fun m : ℤ => ∑' z : Fin d → ℤ, gradientEnergy (rdmPsi ha1 hα u hu (m, z))) :=
    hdom_summ.of_nonneg_of_le
      (fun m => tsum_nonneg fun z => Finset.sum_nonneg fun _ _ => integral_nonneg fun _ => sq_nonneg _)
      (fun m => (hgrad_inner m).2)
  have h1 := summable_prod_of_iterated
    (f := fun (m : ℤ) (z : Fin d → ℤ) => gradientEnergy (rdmPsi ha1 hα u hu (m, z)))
    (fun _ _ => Finset.sum_nonneg fun _ _ => integral_nonneg fun _ => sq_nonneg _)
    (fun m => (hgrad_inner m).1) houter_summ
  refine ⟨h1.1, ?_⟩
  rw [h1.2]
  calc ∑' m : ℤ, ∑' z : Fin d → ℤ, gradientEnergy (rdmPsi ha1 hα u hu (m, z))
      ≤ ∑' m : ℤ, (gradientEnergy (uBand ha1 m u hu) +
          (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) *
            (a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2)) :=
        houter_summ.tsum_le_tsum (fun m => (hgrad_inner m).2) hdom_summ
    _ = (∑' m : ℤ, gradientEnergy (uBand ha1 m u hu)) +
          (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) *
            ∑' m : ℤ, a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2 := by
        rw [hgrad_outer.1.tsum_add (hwmass_outer.1.mul_left _), tsum_mul_left]
    _ ≤ 2 * (1 + (2 / Real.log a) * CpsiPos) ^ 2 * gradientEnergy u +
          (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * (a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal) := by
        gcongr
        · exact hgrad_outer.2
        · exact hwmass_outer.2
    _ = _ := by ring

private lemma rdmPsi_sq_tsum_pt {d : ℕ} {a α : ℝ} (ha1 : 1 < a) (hα : 0 < α)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (x : Space (Fin d)) :
    Summable (fun p : ℤ × (Fin d → ℤ) => (rdmPsi ha1 hα u hu p).value x ^ 2) ∧
    (0 ≤ u.value x → (∑' p : ℤ × (Fin d → ℤ), (rdmPsi ha1 hα u hu p).value x ^ 2) = u.value x ^ 2) := by
  have hinner : ∀ m : ℤ,
      Summable (fun z : Fin d → ℤ => (rdmPsi ha1 hα u hu (m, z)).value x ^ 2) ∧
      (∑' z : Fin d → ℤ, (rdmPsi ha1 hα u hu (m, z)).value x ^ 2) = bandF a m (u.value x) ^ 2 := fun m => by
    refine ⟨summable_of_ne_finset_zero (s := activeCubes (rdmScale d a α m) x) fun z hz => by
        simp [rdmPsi, psiCube, h1MulSmoothReal, chiCube_eq_zero_of_not_mem_active _ x hz], ?_⟩
    simp only [rdmPsi, psiCube, h1MulSmoothReal, uBand, h1CompC1, smul_eq_mul, mul_pow,
      tsum_mul_right, chiCube_sq_tsum_eq_one, one_mul]
  have h1 := summable_prod_of_iterated
    (f := fun (m : ℤ) (z : Fin d → ℤ) => (rdmPsi ha1 hα u hu (m, z)).value x ^ 2)
    (fun _ _ => sq_nonneg _) (fun m => (hinner m).1)
    (by simp_rw [(hinner _).2]; exact bandF_sq_summable ha1 (u.value x))
  refine ⟨h1.1, fun hx => ?_⟩
  rw [h1.2]
  simp_rw [(hinner _).2]
  exact bandF_sq_tsum ha1 hx

private lemma rdm_low_bins_exists {d : ℕ} {a α c₀ : ℝ} (ha1 : 1 < a) (hα : 0 < α) (hc₀_pos : 0 < c₀)
    (u : H1 (Fin d) ℝ) (hu : IsTrueH1 u) (N : ℕ)
    (hmass_all : Summable (fun p : ℤ × (Fin d → ℤ) => ∫ x, (rdmPsi ha1 hα u hu p).value x ^ 2) ∧
      (∑' p : ℤ × (Fin d → ℤ), ∫ x, (rdmPsi ha1 hα u hu p).value x ^ 2) = (N : ℝ))
    (hgrad_summ : Summable (fun p : ℤ × (Fin d → ℤ) => gradientEnergy (rdmPsi ha1 hα u hu p))) :
    ∃ (Kcol : Color d → ℕ) (gLow : ∀ c : Color d, Fin (Kcol c) → H1 (Fin d) ℝ),
      (∀ c b, IsTrueH1 (gLow c b)) ∧
      (∑ c : Color d, (Kcol c : ℝ)) ≤ (N : ℝ) / c₀ + (3 : ℝ) ^ (d + 1) ∧
      (∀ c b₁ b₂ x, b₁ ≠ b₂ → (gLow c b₁).value x = 0 ∨ (gLow c b₂).value x = 0) ∧
      (∀ c b, ∫ x, (gLow c b).value x ^ 2 ≤ 2 * c₀) ∧
      (∀ x, (∑ c : Color d, ∑ b : Fin (Kcol c), (gLow c b).value x ^ 2) =
        ∑' p : ℤ × (Fin d → ℤ),
          if (∫ y, (rdmPsi ha1 hα u hu p).value y ^ 2) < c₀ then (rdmPsi ha1 hα u hu p).value x ^ 2 else 0) ∧
      (∑ c : Color d, ∑ b : Fin (Kcol c), gradientEnergy (gLow c b)) =
        ∑' p : ℤ × (Fin d → ℤ),
          if (∫ y, (rdmPsi ha1 hα u hu p).value y ^ 2) < c₀ then gradientEnergy (rdmPsi ha1 hα u hu p) else 0 := by
  classical
  let ψ := rdmPsi ha1 hα u hu
  let mass : ℤ × (Fin d → ℤ) → ℝ := fun p => ∫ x, (ψ p).value x ^ 2
  have hmass_nn : ∀ p, 0 ≤ mass p := fun p => integral_nonneg fun _ => sq_nonneg _
  let enum := enumLattice d
  let wColor : Color d → ℕ → ℝ := fun c n =>
    if latticeColor (enum n) = c ∧ mass (enum n) < c₀ then mass (enum n) else 0
  have hwColor_nn : ∀ c n, 0 ≤ wColor c n := fun c n => by
    simp only [wColor]; split_ifs <;> [exact hmass_nn _; exact le_rfl]
  have hwColor_lt : ∀ c n, wColor c n < c₀ := fun c n => by
    simp only [wColor]; split_ifs with h
    · exact h.2
    · exact hc₀_pos
  have hwColor_summ : ∀ c, Summable (wColor c) := fun c =>
    (hmass_all.1.comp_injective enum.injective).of_nonneg_of_le (hwColor_nn c) fun n => by
      simp only [wColor]; split_ifs <;> [exact le_rfl; exact hmass_nn _]
  have hpack : ∀ c : Color d, ∃ (Kc : ℕ) (bin : ℕ → Fin Kc),
      (Kc : ℝ) ≤ (∑' n, wColor c n) / c₀ + 1 ∧
      ∀ b : Fin Kc, (∑' n : ℕ, if bin n = b then wColor c n else 0) ≤ 2 * c₀ :=
    fun c => greedy_bin_pack hc₀_pos (hwColor_nn c) (hwColor_lt c) (hwColor_summ c)
  let Kcol : Color d → ℕ := fun c => (hpack c).choose
  let binCol : ∀ c : Color d, ℕ → Fin (Kcol c) := fun c => (hpack c).choose_spec.choose
  have hKcol_le : ∀ c : Color d, (Kcol c : ℝ) ≤ (∑' n, wColor c n) / c₀ + 1 :=
    fun c => (hpack c).choose_spec.choose_spec.1
  have hbinCol_mass : ∀ (c : Color d) (b : Fin (Kcol c)),
      (∑' n : ℕ, if binCol c n = b then wColor c n else 0) ≤ 2 * c₀ :=
    fun c => (hpack c).choose_spec.choose_spec.2
  let fLow : ∀ (c : Color d), Fin (Kcol c) → ℕ → H1 (Fin d) ℝ := fun c b n =>
    if latticeColor (enum n) = c ∧ mass (enum n) < c₀ ∧ binCol c n = b then ψ (enum n) else h1Zero
  have hfLow_true : ∀ c b n, IsTrueH1 (fLow c b n) := fun c b n => by
    simp only [fLow]; split_ifs
    · exact rdmPsi_isTrueH1 ha1 hα u hu _
    · exact h1Zero_isTrueH1
  have hfLow_disj : ∀ c b i j x, i ≠ j →
      ((fLow c b i).value x = 0 ∧ ∀ k, (fLow c b i).gradient k x = 0) ∨
      ((fLow c b j).value x = 0 ∧ ∀ k, (fLow c b j).gradient k x = 0) := fun c b i j x hne => by
    simp only [fLow]
    split_ifs with h1 h2
    · exact sameColor_psiCube_disjoint ha1 hα u hu (enum.injective.ne hne) (h1.1.trans h2.1.symm) x
    · exact Or.inr ⟨rfl, fun _ => rfl⟩
    · exact Or.inl ⟨rfl, fun _ => rfl⟩
    · exact Or.inl ⟨rfl, fun _ => rfl⟩
  have hfLow_val_sum : ∀ c b, Summable fun n => ∫ x, (fLow c b n).value x ^ 2 := fun c b =>
    (hmass_all.1.comp_injective enum.injective).of_nonneg_of_le
      (fun n => integral_nonneg fun _ => sq_nonneg _)
      (fun n => by
        simp only [fLow]; split_ifs
        · exact le_rfl
        · simp [h1Zero]; exact hmass_nn _)
  have hfLow_grad_sum : ∀ c b k, Summable fun n => ∫ x, (fLow c b n).gradient k x ^ 2 := fun c b k =>
    (hgrad_summ.comp_injective enum.injective).of_nonneg_of_le
      (fun n => integral_nonneg fun _ => sq_nonneg _)
      (fun n => by
        simp only [fLow]; split_ifs
        · simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]
          exact Finset.single_le_sum (f := fun a : Fin d => ∫ x, (ψ (enum n)).gradient a x ^ 2)
            (fun _ _ => integral_nonneg fun _ => sq_nonneg _) (Finset.mem_univ k)
        · simp [h1Zero]
          exact Finset.sum_nonneg fun _ _ => integral_nonneg fun _ => sq_nonneg _)
  let gLow : ∀ (c : Color d), Fin (Kcol c) → H1 (Fin d) ℝ := fun c b =>
    h1TsumDisjoint (fLow c b) (hfLow_true c b) (hfLow_disj c b) (hfLow_val_sum c b) (hfLow_grad_sum c b)
  have hgLow_val_sq_pt : ∀ c b x, (gLow c b).value x ^ 2 = ∑' n, (fLow c b n).value x ^ 2 := by
    intro c b x
    simp only [gLow, h1TsumDisjoint]
    by_cases hex : ∃ n, (fLow c b n).value x ≠ 0
    · obtain ⟨n₀, hn₀⟩ := hex
      have hother : ∀ n, n ≠ n₀ → (fLow c b n).value x = 0 := fun n hne =>
        ((hfLow_disj c b n n₀ x hne).resolve_right (fun h => hn₀ h.1)).1
      rw [tsum_eq_single n₀ hother, tsum_eq_single n₀ fun n hne => by rw [hother n hne, zero_pow two_ne_zero]]
    · push Not at hex; simp [hex]
  have hgLow_grad_sq_pt : ∀ c b k x, (gLow c b).gradient k x ^ 2 = ∑' n, (fLow c b n).gradient k x ^ 2 := by
    intro c b k x
    simp only [gLow, h1TsumDisjoint]
    by_cases hex : ∃ n, (fLow c b n).gradient k x ≠ 0
    · obtain ⟨n₀, hn₀⟩ := hex
      have hother : ∀ n, n ≠ n₀ → (fLow c b n).gradient k x = 0 := fun n hne =>
        ((hfLow_disj c b n n₀ x hne).resolve_right (fun h => hn₀ (h.2 k))).2 k
      rw [tsum_eq_single n₀ hother, tsum_eq_single n₀ fun n hne => by rw [hother n hne, zero_pow two_ne_zero]]
    · push Not at hex; simp [hex]
  refine ⟨Kcol, gLow,
    fun c b => h1TsumDisjoint_isTrueH1 (fLow c b) (hfLow_true c b) (hfLow_disj c b) (hfLow_val_sum c b) (hfLow_grad_sum c b),
    ?_, ?_, ?_, ?_, ?_⟩
  · -- Sum of Kcol c
    have hColor_card : Fintype.card (Color d) = 3 ^ (d + 1) := by
      simp [Color, Fintype.card_prod, Fintype.card_pi, pow_succ']
    have hlow_mass_sum : (∑ c : Color d, ∑' n, wColor c n) ≤ (N : ℝ) := by
      rw [← Summable.tsum_finsetSum fun c _ => hwColor_summ c]
      have hpt : ∀ n : ℕ, (∑ c : Color d, wColor c n) ≤ mass (enum n) := fun n => by
        simp only [wColor]
        rw [Finset.sum_eq_single (latticeColor (enum n))
          (fun c _ hne => by simp [hne.symm]) (fun h => absurd (Finset.mem_univ _) h)]
        simp only [true_and]; split_ifs <;> [exact le_rfl; exact hmass_nn _]
      calc ∑' n, ∑ c : Color d, wColor c n
          ≤ ∑' n, mass (enum n) :=
            (summable_sum fun c _ => hwColor_summ c).tsum_le_tsum hpt (hmass_all.1.comp_injective enum.injective)
        _ = ∑' p, mass p := Equiv.tsum_eq enum mass
        _ = (N : ℝ) := hmass_all.2
    calc ∑ c : Color d, (Kcol c : ℝ)
        ≤ ∑ c : Color d, ((∑' n, wColor c n) / c₀ + 1) := Finset.sum_le_sum fun c _ => hKcol_le c
      _ = (∑ c : Color d, ∑' n, wColor c n) / c₀ + (Fintype.card (Color d) : ℝ) := by
          rw [Finset.sum_add_distrib, ← Finset.sum_div, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
      _ ≤ (N : ℝ) / c₀ + (3 : ℝ) ^ (d + 1) := by
          rw [hColor_card]; push_cast; gcongr
  · -- Disjointness across bins for fixed color c
    intro c b₁ b₂ x hne
    by_contra hboth; push Not at hboth
    have hex1 : ∃ n₁, (fLow c b₁ n₁).value x ≠ 0 := by
      by_contra hall; push Not at hall
      exact hboth.1 (by simp [gLow, h1TsumDisjoint, hall])
    have hex2 : ∃ n₂, (fLow c b₂ n₂).value x ≠ 0 := by
      by_contra hall; push Not at hall
      exact hboth.2 (by simp [gLow, h1TsumDisjoint, hall])
    obtain ⟨n₁, hn₁⟩ := hex1
    obtain ⟨n₂, hn₂⟩ := hex2
    have hcond1 : latticeColor (enum n₁) = c ∧ mass (enum n₁) < c₀ ∧ binCol c n₁ = b₁ := by
      by_contra h; exact hn₁ (by simp [fLow, h, h1Zero])
    have hcond2 : latticeColor (enum n₂) = c ∧ mass (enum n₂) < c₀ ∧ binCol c n₂ = b₂ := by
      by_contra h; exact hn₂ (by simp [fLow, h, h1Zero])
    have hn_ne : n₁ ≠ n₂ := fun heq => hne (by rw [← hcond1.2.2, heq, hcond2.2.2])
    have h1' : (ψ (enum n₁)).value x ≠ 0 := by simpa [fLow, hcond1] using hn₁
    have h2' : (ψ (enum n₂)).value x ≠ 0 := by simpa [fLow, hcond2] using hn₂
    rcases sameColor_psiCube_disjoint ha1 hα u hu (enum.injective.ne hn_ne)
        (hcond1.1.trans hcond2.1.symm) x with h | h
    · exact h1' h.1
    · exact h2' h.1
  · -- Integral mass ≤ 2 c₀
    intro c b
    have hsumm_pt : ∀ x, Summable fun n => (fLow c b n).value x ^ 2 := fun x => by
      by_cases hex : ∃ n, (fLow c b n).value x ≠ 0
      · obtain ⟨n₀, hn₀⟩ := hex
        exact summable_of_ne_finset_zero (s := {n₀}) fun n hn => by
          have hne : n ≠ n₀ := Finset.notMem_singleton.mp hn
          rw [((hfLow_disj c b n n₀ x hne).resolve_right (fun h => hn₀ h.1)).1, zero_pow two_ne_zero]
      · push Not at hex; exact summable_of_ne_finset_zero (s := ∅) fun n _ => by simp [hex n]
    have hts := tsum_integral_eq_of_summable
      (fun n => (fLow c b n).value_memLp.integrable_sq)
      (fun _ _ => sq_nonneg _) hsumm_pt (gLow c b).value_memLp.integrable_sq
      (ae_of_all _ fun _ => sq_nonneg _) (ae_of_all _ fun x => (hgLow_val_sq_pt c b x).symm)
    have heq : (∫ x, (gLow c b).value x ^ 2) = ∑' n : ℕ, if binCol c n = b then wColor c n else 0 := by
      rw [← hts.2]
      refine tsum_congr fun n => ?_
      simp only [fLow, wColor]
      by_cases h1 : latticeColor (enum n) = c
      · by_cases h2 : mass (enum n) < c₀
        · by_cases h3 : binCol c n = b
          · simp [h1, h2, h3, mass]
          · simp [h1, h2, h3, h1Zero]
        · simp [h1, h2, h1Zero]
      · simp [h1, h1Zero]
    exact heq.le.trans (hbinCol_mass c b)
  · -- Pointwise density sum
    intro x
    have hterm : ∀ (c : Color d) (b : Fin (Kcol c)),
        (gLow c b).value x ^ 2 =
          ∑' n : ℕ, if latticeColor (enum n) = c ∧ mass (enum n) < c₀ ∧ binCol c n = b
            then (ψ (enum n)).value x ^ 2 else 0 := fun c b => by
      rw [hgLow_val_sq_pt c b x]
      refine tsum_congr fun n => ?_
      simp only [fLow]; split_ifs <;> simp [h1Zero]
    simp_rw [hterm]
    exact sum_color_bin_tsum enum Kcol binCol (fun p => mass p < c₀) (fun p => (ψ p).value x ^ 2)
      (fun _ => sq_nonneg _) (rdmPsi_sq_tsum_pt ha1 hα u hu x).1
  · -- Gradient energy sum
    have hterm : ∀ (c : Color d) (b : Fin (Kcol c)),
        gradientEnergy (gLow c b) =
          ∑' n : ℕ, if latticeColor (enum n) = c ∧ mass (enum n) < c₀ ∧ binCol c n = b
            then gradientEnergy (ψ (enum n)) else 0 := fun c b => by
      have hk : ∀ k : Fin d, (∫ x, (gLow c b).gradient k x ^ 2) =
          ∑' n : ℕ, ∫ x, (fLow c b n).gradient k x ^ 2 := fun k => by
        have hsumm_pt : ∀ x, Summable fun n => (fLow c b n).gradient k x ^ 2 := fun x => by
          by_cases hex : ∃ n, (fLow c b n).gradient k x ≠ 0
          · obtain ⟨n₀, hn₀⟩ := hex
            exact summable_of_ne_finset_zero (s := {n₀}) fun n hn => by
              have hne : n ≠ n₀ := Finset.notMem_singleton.mp hn
              rw [((hfLow_disj c b n n₀ x hne).resolve_right (fun h => hn₀ (h.2 k))).2 k, zero_pow two_ne_zero]
          · push Not at hex; exact summable_of_ne_finset_zero (s := ∅) fun n _ => by simp [hex n]
        exact (tsum_integral_eq_of_summable
          (fun n => ((fLow c b n).gradient_memLp k).integrable_sq)
          (fun _ _ => sq_nonneg _) hsumm_pt ((gLow c b).gradient_memLp k).integrable_sq
          (ae_of_all _ fun _ => sq_nonneg _) (ae_of_all _ fun x => (hgLow_grad_sq_pt c b k x).symm)).2.symm
      simp only [gradientEnergy, Real.norm_eq_abs, sq_abs]
      simp_rw [hk]
      rw [← Summable.tsum_finsetSum fun k _ => hfLow_grad_sum c b k]
      refine tsum_congr fun n => ?_
      simp only [fLow]; split_ifs
      · rfl
      · simp [h1Zero]
    simp_rw [hterm]
    exact sum_color_bin_tsum enum Kcol binCol (fun p => mass p < c₀) (fun p => gradientEnergy (ψ p))
      (fun _ => Finset.sum_nonneg fun _ _ => integral_nonneg fun _ => sq_nonneg _) hgrad_summ

private lemma sum_combine_pair {α β γ : Type*} [Fintype α] [Fintype β]
    (e : Fin (Fintype.card (α ⊕ β)) ≃ α ⊕ β)
    (vA : α → γ) (vB : β → γ) (F : γ → ℝ) :
    (∑ j : Fin (Fintype.card (α ⊕ β)), F (Sum.elim vA vB (e j))) =
      (∑ a : α, F (vA a)) + (∑ b : β, F (vB b)) := by
  rw [Equiv.sum_comp e (fun idx => F (Sum.elim vA vB idx)), Fintype.sum_sum_type]
  rfl

/-- **Main Semiclassical 1-RDM Theorem** (finite-rank spectral decomposition with
particle-number-independent rank `M ≤ C * N`, operator bound `μ_k ≤ 1 - η`, exact density `u²` a.e.,
and kinetic energy `≤ (1 + ε) q^{-2/d} c_TF(d) ∫ u^{2+4/d} + B ∫ |∇u|²`). -/
theorem rdm_semiclassical_construction
    {d q : ℕ} (hd : 2 ≤ d) (hq : 1 ≤ q) {ε : ℝ} (hε : 0 < ε) :
    ∃ (η C B : ℝ), 0 < η ∧ η < 1 / 2 ∧ 0 < C ∧ 0 ≤ B ∧
      ∀ (N : ℕ) (u : H1 (Fin d) ℝ), 1 ≤ N →
        IsTrueH1 u →
        (∀ᵐ x ∂volume, 0 ≤ u.value x) →
        (∫ x, u.value x ^ 2 = (N : ℝ)) →
        densityPowerIntegral u ≠ ⊤ →
        ∃ (M : ℕ) (χ : Fin M → Fin q → H1 (Fin d) ℂ) (μ : Fin M → ℝ),
          (M : ℝ) ≤ C * (N : ℝ) ∧
          (∀ k s, IsTrueH1 (χ k s)) ∧
          (∀ i j, orbitalInner (χ i) (χ j) = if i = j then 1 else 0) ∧
          (∀ k, 0 ≤ μ k ∧ μ k ≤ 1 - η) ∧
          (∑ k : Fin M, μ k = (N : ℝ)) ∧
          (∀ᵐ x ∂volume, (∑ k : Fin M, μ k * ∑ s : Fin q, ‖(χ k s).value x‖ ^ 2) = u.value x ^ 2) ∧
          ((1 / 2 : ℝ) * ∑ k : Fin M, μ k * ∑ s : Fin q, gradientEnergy (χ k s)) ≤
            (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d * (densityPowerIntegral u).toReal +
            B * gradientEnergy u := by
  classical
  have hd1 : 1 ≤ d := by omega
  have hq_pos : (0 : ℝ) < (q : ℝ) := by positivity
  obtain ⟨η, a, R, α, hη_pos, hη_lt, ha1, _, hα_pos, hΛ_pos, hα_exact, hTF_bound⟩ :=
    exists_semiclassical_params hd hq hε
  have ha0 : 0 < a := by linarith
  have h12η_pos : 0 < 1 - 2 * η := by linarith
  let Λ : Finset (Fin d → ℤ) := latticeBall d R
  have hΛ_card_pos : (0 : ℝ) < (Λ.card : ℝ) := by exact_mod_cast hΛ_pos
  set c₀ : ℝ := η / (2 * (3 : ℝ) ^ (d + 1))
  have hc₀_pos : 0 < c₀ := by positivity
  set C : ℝ := (((Λ.card : ℝ) * (q : ℝ) + 1) / c₀) + (3 : ℝ) ^ (d + 1)
  have hC_pos : 0 < C := by positivity
  set B : ℝ := (1 + (2 / Real.log a) * CpsiPos) ^ 2
  have hB_nn : 0 ≤ B := sq_nonneg _
  refine ⟨η, C, B, hη_pos, by linarith, hC_pos, hB_nn, ?_⟩
  intro N u hN hu hu_nn hu_mass hfin_pow
  have hN_ge1 : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN
  let ψ := rdmPsi ha1 hα_pos u hu
  let mass : ℤ × (Fin d → ℤ) → ℝ := fun p => ∫ x, (ψ p).value x ^ 2
  have hmass_nn : ∀ p, 0 ≤ mass p := fun p => integral_nonneg fun _ => sq_nonneg _
  have hmass_all := rdm_mass_all ha1 hα_pos u hu hu_nn N hu_mass
  have hgrad_all := rdm_grad_all hd1 ha1 hα_pos u hu hu_nn hfin_pow
  -- High-mass finite set H = {p | c₀ ≤ mass p}
  have hH_fin : {p : ℤ × (Fin d → ℤ) | c₀ ≤ mass p}.Finite := by
    have h1 : ∀ᶠ p in cofinite, mass p < c₀ :=
      (tendsto_order.mp hmass_all.1.tendsto_cofinite_zero).2 c₀ hc₀_pos
    rw [Filter.eventually_cofinite] at h1
    exact h1.subset fun p hp => not_lt.mpr hp
  let H : Finset (ℤ × (Fin d → ℤ)) := hH_fin.toFinset
  have hmem_H : ∀ p, p ∈ H ↔ c₀ ≤ mass p := fun p => hH_fin.mem_toFinset
  have hH_card_le : (H.card : ℝ) ≤ (N : ℝ) / c₀ := by
    rw [le_div_iff₀ hc₀_pos]
    calc (H.card : ℝ) * c₀ = ∑ _p ∈ H, c₀ := by rw [Finset.sum_const, nsmul_eq_mul]
      _ ≤ ∑ p ∈ H, mass p := Finset.sum_le_sum fun p hp => (hmem_H p).mp hp
      _ ≤ ∑' p, mass p := hmass_all.1.sum_le_tsum H fun p _ => hmass_nn p
      _ = (N : ℝ) := hmass_all.2
  -- High-mass orbitals
  let cMode : ℝ := ((q : ℝ) * (Λ.card : ℝ)) ^ (-(1 / 2 : ℝ))
  have hcMode_pos : 0 < cMode := Real.rpow_pos_of_pos (by positivity) _
  have hcMode_sq : cMode ^ 2 = ((q : ℝ) * (Λ.card : ℝ))⁻¹ := by
    simp only [cMode, ← Real.rpow_natCast, ← Real.rpow_mul (by positivity : (0 : ℝ) ≤ (q : ℝ) * (Λ.card : ℝ))]
    rw [show -(1 / 2 : ℝ) * ((2 : ℕ) : ℝ) = (-1 : ℝ) by push_cast; ring, Real.rpow_neg_one]
  let vHigh : ((H × Λ) × Fin q) → Fin q → H1 (Fin d) ℂ := fun idx s =>
    if s = idx.2 then
      highModeOrbital (ψ idx.1.1.1) (rdmPsi_isTrueH1 ha1 hα_pos u hu idx.1.1.1)
        (2 * rdmScale d a α idx.1.1.1.1) idx.1.2.1 cMode hcMode_pos.le
    else h1Zero
  have hvHigh_true : ∀ idx s, IsTrueH1 (vHigh idx s) := fun idx s => by
    simp only [vHigh]; split_ifs
    · exact highModeOrbital_isTrueH1 _ _ _ _ _ _
    · exact h1Zero_isTrueH1
  -- Low-mass bins (opaque via rdm_low_bins_exists!)
  obtain ⟨Kcol, gLow, hgLow_true, hlow_K, hgLow_disj_bins, hgLow_mass_le, hgLow_dens_eq, hgLow_grad_eq⟩ :=
    rdm_low_bins_exists ha1 hα_pos hc₀_pos u hu N hmass_all hgrad_all.1
  let sZero : Fin q := ⟨0, hq⟩
  let vLow : (Σ c : Color d, Fin (Kcol c)) → Fin q → H1 (Fin d) ℂ := fun idx s =>
    if s = sZero then h1OfReal (gLow idx.1 idx.2) else h1Zero
  have hvLow_true : ∀ idx s, IsTrueH1 (vLow idx s) := fun idx s => by
    simp only [vLow]; split_ifs
    · exact h1OfReal_isTrueH1 (hgLow_true idx.1 idx.2)
    · exact h1Zero_isTrueH1
  -- Combine into Fin K
  let IdxA := (H × Λ) × Fin q
  let IdxB := Σ c : Color d, Fin (Kcol c)
  let K : ℕ := Fintype.card (IdxA ⊕ IdxB)
  let eIdx : Fin K ≃ IdxA ⊕ IdxB := (Fintype.equivFin (IdxA ⊕ IdxB)).symm
  let v : Fin K → Fin q → H1 (Fin d) ℂ := fun j => Sum.elim vHigh vLow (eIdx j)
  have hv_true : ∀ j s, IsTrueH1 (v j s) := fun j s => by
    simp only [v]; cases eIdx j with
    | inl a => exact hvHigh_true a s
    | inr b => exact hvLow_true b s
  -- 1. Rank bound K ≤ C * N
  have hK_le : (K : ℝ) ≤ C * (N : ℝ) := by
    have hK_eq : (K : ℝ) = (H.card : ℝ) * (Λ.card : ℝ) * (q : ℝ) + ∑ c : Color d, (Kcol c : ℝ) := by
      simp only [K, IdxA, IdxB, Fintype.card_sum, Fintype.card_prod, Fintype.card_coe, Fintype.card_fin,
        Fintype.card_sigma]
      push_cast; ring
    have hhigh_K : (H.card : ℝ) * (Λ.card : ℝ) * (q : ℝ) ≤ ((Λ.card : ℝ) * (q : ℝ) / c₀) * (N : ℝ) := by
      calc (H.card : ℝ) * (Λ.card : ℝ) * (q : ℝ)
          = (H.card : ℝ) * ((Λ.card : ℝ) * (q : ℝ)) := by ring
        _ ≤ ((N : ℝ) / c₀) * ((Λ.card : ℝ) * (q : ℝ)) := mul_le_mul_of_nonneg_right hH_card_le (by positivity)
        _ = ((Λ.card : ℝ) * (q : ℝ) / c₀) * (N : ℝ) := by ring
    have h3N : (3 : ℝ) ^ (d + 1) ≤ (3 : ℝ) ^ (d + 1) * (N : ℝ) :=
      le_mul_of_one_le_right (by positivity) hN_ge1
    rw [hK_eq]
    have hCexp : C * (N : ℝ) =
        ((Λ.card : ℝ) * (q : ℝ) / c₀) * (N : ℝ) + (N : ℝ) / c₀ + (3 : ℝ) ^ (d + 1) * (N : ℝ) := by
      simp only [C]; ring
    linarith
  -- 2. Operator bound
  have hop : ∀ f : Fin q → Space (Fin d) → ℂ, (∀ s, MemLp (f s) 2 volume) →
      (∑ j : Fin K, ‖∑ s : Fin q, ∫ x, star ((v j s).value x) * f s x‖ ^ 2) ≤
        (1 - η) * ∑ s : Fin q, ∫ x, ‖f s x‖ ^ 2 := by
    intro f hf
    rw [sum_combine_pair eIdx vHigh vLow (fun w => ‖∑ s : Fin q, ∫ x, star ((w s).value x) * f s x‖ ^ 2)]
    -- High-mass operator bound
    have hhigh_op : (∑ idx : IdxA, ‖∑ s : Fin q, ∫ x, star ((vHigh idx s).value x) * f s x‖ ^ 2) ≤
        (1 - 2 * η) * ∑ s : Fin q, ∫ x, ‖f s x‖ ^ 2 := by
      rw [Fintype.sum_prod_type, Fintype.sum_prod_type]
      have hps : ∀ (p : H) (s₀ : Fin q),
          (∑ k : Λ, ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2) ≤
            (1 - 2 * η) * ∫ x, bandEta a p.1.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1.1) p.1.2 x ^ 2 * ‖f s₀ x‖ ^ 2 := by
        intro p s₀
        have hrew : ∀ k : Λ,
            ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2 =
              ‖∫ x, star ((highModeOrbital (psiCube ha1 (rdmScale_pos d ha1 hα_pos p.1.1) p.1.1 p.1.2 u hu)
                (psiCube_isTrueH1 ha1 (rdmScale_pos d ha1 hα_pos p.1.1) p.1.1 p.1.2 u hu)
                (2 * rdmScale d a α p.1.1) k.1 cMode hcMode_pos.le).value x) * f s₀ x‖ ^ 2 := fun k => by
          rw [Finset.sum_eq_single s₀ (fun s _ hne => by simp [vHigh, hne, h1Zero])
            (fun h => absurd (Finset.mem_univ s₀) h)]
          simp [vHigh, ψ, rdmPsi]
        simp_rw [hrew]
        rw [Finset.sum_coe_sort Λ (fun k =>
          ‖∫ x, star ((highModeOrbital (psiCube ha1 (rdmScale_pos d ha1 hα_pos p.1.1) p.1.1 p.1.2 u hu)
            (psiCube_isTrueH1 ha1 (rdmScale_pos d ha1 hα_pos p.1.1) p.1.1 p.1.2 u hu)
            (2 * rdmScale d a α p.1.1) k cMode hcMode_pos.le).value x) * f s₀ x‖ ^ 2)]
        exact highMode_op_bound_single hd1 hq ha1 hα_pos h12η_pos hcMode_pos Λ hΛ_pos hα_exact hcMode_sq
          u hu p.1.1 p.1.2 (hf s₀)
      have hswap : (∑ p : H, ∑ k : Λ, ∑ s₀ : Fin q,
            ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2) =
          ∑ s₀ : Fin q, ∑ p : H, ∑ k : Λ,
            ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2 := by
        calc (∑ p : H, ∑ k : Λ, ∑ s₀ : Fin q,
                ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2)
            = ∑ p : H, ∑ s₀ : Fin q, ∑ k : Λ,
                ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2 :=
              Finset.sum_congr rfl fun _ _ => Finset.sum_comm
          _ = ∑ s₀ : Fin q, ∑ p : H, ∑ k : Λ,
                ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2 :=
              Finset.sum_comm
      rw [hswap, Finset.mul_sum]
      refine Finset.sum_le_sum fun s₀ _ => ?_
      have hint_p : ∀ p : H, Integrable
          (fun x => bandEta a p.1.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1.1) p.1.2 x ^ 2 * ‖f s₀ x‖ ^ 2) volume :=
        fun p => integrable_bandEta_chiCube_mul p.1.1 p.1.2 u (hf s₀)
      calc ∑ p : H, ∑ k : Λ, ‖∑ s : Fin q, ∫ x, star ((vHigh ((p, k), s₀) s).value x) * f s x‖ ^ 2
          ≤ ∑ p : H, (1 - 2 * η) * ∫ x, bandEta a p.1.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1.1) p.1.2 x ^ 2 * ‖f s₀ x‖ ^ 2 :=
            Finset.sum_le_sum fun p _ => hps p s₀
        _ = (1 - 2 * η) * ∫ x, ∑ p : H, bandEta a p.1.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1.1) p.1.2 x ^ 2 * ‖f s₀ x‖ ^ 2 := by
            rw [← Finset.mul_sum, integral_finsetSum Finset.univ fun p _ => hint_p p]
        _ ≤ (1 - 2 * η) * ∫ x, ‖f s₀ x‖ ^ 2 := by
            refine mul_le_mul_of_nonneg_left ?_ h12η_pos.le
            refine integral_mono (integrable_finsetSum Finset.univ fun p _ => hint_p p) (hf s₀).norm.integrable_sq fun x => ?_
            rw [← Finset.sum_mul, Finset.sum_coe_sort H (fun p => bandEta a p.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1) p.2 x ^ 2)]
            calc (∑ p ∈ H, bandEta a p.1 (u.value x) ^ 2 * chiCube (rdmScale d a α p.1) p.2 x ^ 2) * ‖f s₀ x‖ ^ 2
                ≤ 1 * ‖f s₀ x‖ ^ 2 :=
                  mul_le_mul_of_nonneg_right (sum_H_bandEta_chiCube_le_one ha1 (rdmScale d a α) H (u.value x) x) (sq_nonneg _)
              _ = ‖f s₀ x‖ ^ 2 := one_mul _
    -- Low-mass operator bound
    have hlow_op : (∑ idx : IdxB, ‖∑ s : Fin q, ∫ x, star ((vLow idx s).value x) * f s x‖ ^ 2) ≤
        η * ∑ s : Fin q, ∫ x, ‖f s x‖ ^ 2 := by
      rw [Fintype.sum_sigma]
      have hColor_card : Fintype.card (Color d) = 3 ^ (d + 1) := by
        simp [Color, Fintype.card_prod, Fintype.card_pi, pow_succ']
      have hcol_le : ∀ c : Color d,
          (∑ b : Fin (Kcol c), ‖∑ s : Fin q, ∫ x, star ((vLow ⟨c, b⟩ s).value x) * f s x‖ ^ 2) ≤
            (2 * c₀) * ∫ x, ‖f sZero x‖ ^ 2 := fun c => by
        have hrew : ∀ b : Fin (Kcol c),
            ‖∑ s : Fin q, ∫ x, star ((vLow ⟨c, b⟩ s).value x) * f s x‖ ^ 2 =
              ‖∫ x, ((gLow c b).value x : ℂ) * f sZero x‖ ^ 2 := fun b => by
          rw [Finset.sum_eq_single sZero (fun s _ hne => by simp [vLow, hne, h1Zero])
            (fun h => absurd (Finset.mem_univ sZero) h)]
          simp [vLow, h1OfReal]
        simp_rw [hrew]
        exact cauchy_schwarz_disjoint_L2 (by positivity) (fun b => (gLow c b).value)
          (fun b => (gLow c b).value_memLp) (hgLow_disj_bins c) (hgLow_mass_le c) (hf sZero)
      calc ∑ c : Color d, ∑ b : Fin (Kcol c), ‖∑ s : Fin q, ∫ x, star ((vLow ⟨c, b⟩ s).value x) * f s x‖ ^ 2
          ≤ ∑ _c : Color d, (2 * c₀) * ∫ x, ‖f sZero x‖ ^ 2 := Finset.sum_le_sum fun c _ => hcol_le c
        _ = (3 : ℝ) ^ (d + 1) * (2 * c₀) * ∫ x, ‖f sZero x‖ ^ 2 := by
            rw [Finset.sum_const, Finset.card_univ, hColor_card, nsmul_eq_mul]; push_cast; ring
        _ = η * ∫ x, ‖f sZero x‖ ^ 2 := by
            have : (3 : ℝ) ^ (d + 1) * (2 * c₀) = η := by
              simp only [c₀]; field_simp [show (3 : ℝ) ^ (d + 1) ≠ 0 by positivity]
            rw [this]
        _ ≤ η * ∑ s : Fin q, ∫ x, ‖f s x‖ ^ 2 :=
            mul_le_mul_of_nonneg_left
              (Finset.single_le_sum (f := fun s : Fin q => ∫ x, ‖f s x‖ ^ 2)
                (fun _ _ => integral_nonneg fun _ => sq_nonneg _) (Finset.mem_univ sZero)) hη_pos.le
    linarith
  -- 3. Pointwise density equality
  have hdens_pt : ∀ᵐ x ∂volume, (∑ j : Fin K, ∑ s : Fin q, ‖(v j s).value x‖ ^ 2) = u.value x ^ 2 := by
    filter_upwards [hu_nn] with x hx
    rw [sum_combine_pair eIdx vHigh vLow (fun w => ∑ s : Fin q, ‖(w s).value x‖ ^ 2)]
    have hhigh_pt : (∑ idx : IdxA, ∑ s : Fin q, ‖(vHigh idx s).value x‖ ^ 2) =
        ∑ p ∈ H, (ψ p).value x ^ 2 := by
      rw [Fintype.sum_prod_type, Fintype.sum_prod_type, ← Finset.sum_coe_sort H (fun p => (ψ p).value x ^ 2)]
      refine Finset.sum_congr rfl fun p _ => ?_
      have hterm : ∀ (k : Λ) (s₀ : Fin q),
          (∑ s : Fin q, ‖(vHigh ((p, k), s₀) s).value x‖ ^ 2) = cMode ^ 2 * (ψ p.1).value x ^ 2 := fun k s₀ => by
        rw [Finset.sum_eq_single s₀ (fun s _ hne => by simp [vHigh, hne, h1Zero])
          (fun h => absurd (Finset.mem_univ s₀) h)]
        simp only [vHigh, ite_true]
        exact highModeOrbital_value_norm_sq _ _ _ _ hcMode_pos.le x
      simp_rw [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fin, Fintype.card_coe, nsmul_eq_mul]
      rw [hcMode_sq]
      have hne : (q : ℝ) * (Λ.card : ℝ) ≠ 0 := by positivity
      field_simp [hne]
    have hlow_pt : (∑ idx : IdxB, ∑ s : Fin q, ‖(vLow idx s).value x‖ ^ 2) =
        ∑' p : ℤ × (Fin d → ℤ), if p ∉ H then (ψ p).value x ^ 2 else 0 := by
      rw [Fintype.sum_sigma]
      have hterm : ∀ (c : Color d) (b : Fin (Kcol c)),
          (∑ s : Fin q, ‖(vLow ⟨c, b⟩ s).value x‖ ^ 2) = (gLow c b).value x ^ 2 := fun c b => by
        rw [Finset.sum_eq_single sZero (fun s _ hne => by simp [vLow, hne, h1Zero])
          (fun h => absurd (Finset.mem_univ sZero) h)]
        simp only [vLow, ite_true, h1OfReal, Complex.norm_real, Real.norm_eq_abs, sq_abs]
      simp_rw [hterm]
      rw [hgLow_dens_eq x]
      exact tsum_congr fun p => by simp [hmem_H, not_le, mass, ψ]
    rw [hhigh_pt, hlow_pt]
    have hsumm_all_pt := rdmPsi_sq_tsum_pt ha1 hα_pos u hu x
    have hpart := hsumm_all_pt.1.sum_add_tsum_compl (s := H)
    have hcompl_eq : (∑' p : ↑(H : Set (ℤ × (Fin d → ℤ)))ᶜ, (ψ p.1).value x ^ 2) =
        ∑' p : ℤ × (Fin d → ℤ), if p ∉ H then (ψ p).value x ^ 2 else 0 := by
      rw [tsum_subtype (s := (H : Set (ℤ × (Fin d → ℤ)))ᶜ) (fun p => (ψ p).value x ^ 2)]
      refine tsum_congr fun p => by simp [Set.indicator]
    rw [← hcompl_eq, hpart, hsumm_all_pt.2 hx]
  -- 4. Exact trace
  have htrace : (∑ j : Fin K, ∑ s : Fin q, ∫ x, ‖(v j s).value x‖ ^ 2) = (N : ℝ) := by
    have h1 : (∑ j : Fin K, ∑ s : Fin q, ∫ x, ‖(v j s).value x‖ ^ 2) =
        ∫ x, ∑ j : Fin K, ∑ s : Fin q, ‖(v j s).value x‖ ^ 2 := by
      rw [integral_finsetSum Finset.univ fun j _ =>
        integrable_finsetSum Finset.univ fun s _ => (v j s).value_memLp.norm.integrable_sq]
      exact Finset.sum_congr rfl fun j _ =>
        (integral_finsetSum Finset.univ fun s _ => (v j s).value_memLp.norm.integrable_sq).symm
    rw [h1, integral_congr_ae hdens_pt, hu_mass]
  -- 5. Kinetic energy bound
  have henergy : (1 / 2 : ℝ) * (∑ j : Fin K, ∑ s : Fin q, gradientEnergy (v j s)) ≤
      (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d * (densityPowerIntegral u).toReal +
        B * gradientEnergy u := by
    rw [sum_combine_pair eIdx vHigh vLow (fun w => ∑ s : Fin q, gradientEnergy (w s))]
    set Cmom : ℝ := (1 / (Λ.card : ℝ)) * (2 * Real.pi / (2 * α)) ^ 2 * ∑ k ∈ Λ, ∑ j : Fin d, (k j : ℝ) ^ 2
    have hCmom_nn : 0 ≤ Cmom :=
      mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _)
    have hhigh_E : (∑ idx : IdxA, ∑ s : Fin q, gradientEnergy (vHigh idx s)) =
        (∑ p ∈ H, gradientEnergy (ψ p)) +
          Cmom * ∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p := by
      rw [Fintype.sum_prod_type, Fintype.sum_prod_type, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_coe_sort H]
      refine Finset.sum_congr rfl fun p _ => ?_
      have hterm : ∀ (k : Λ) (s₀ : Fin q),
          (∑ s : Fin q, gradientEnergy (vHigh ((p, k), s₀) s)) =
            cMode ^ 2 * (gradientEnergy (ψ p.1) +
              ((2 * Real.pi / (2 * rdmScale d a α p.1.1)) ^ 2 * ∑ j : Fin d, (k.1 j : ℝ) ^ 2) * mass p.1) := fun k s₀ => by
        rw [Finset.sum_eq_single s₀ (fun s _ hne => by simp [vHigh, hne, gradientEnergy, h1Zero])
          (fun h => absurd (Finset.mem_univ s₀) h)]
        simp only [vHigh, ite_true]
        exact highModeOrbital_gradientEnergy _ _ _ _ hcMode_pos.le
      simp_rw [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
        ← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul]
      rw [← Finset.sum_mul, ← Finset.mul_sum, Finset.sum_coe_sort Λ (fun k => ∑ j : Fin d, (k j : ℝ) ^ 2), hcMode_sq]
      have hLsq : (2 * Real.pi / (2 * rdmScale d a α p.1.1)) ^ 2 =
          a ^ (2 * (p.1.1 : ℝ) / (d : ℝ)) * (2 * Real.pi / (2 * α)) ^ 2 := by
        simp only [rdmScale]
        have h1 : (a ^ (-(p.1.1 : ℝ) / (d : ℝ))) ^ 2 = (a ^ (2 * (p.1.1 : ℝ) / (d : ℝ)))⁻¹ := by
          rw [← Real.rpow_natCast, ← Real.rpow_mul ha0.le, ← Real.rpow_neg ha0.le]
          congr 1; push_cast; ring
        have h2 : (2 * Real.pi / (2 * (α * a ^ (-(p.1.1 : ℝ) / (d : ℝ))))) ^ 2 =
            (2 * Real.pi / (2 * α)) ^ 2 / (a ^ (-(p.1.1 : ℝ) / (d : ℝ))) ^ 2 := by
          have ha_ne : a ^ (-(p.1.1 : ℝ) / (d : ℝ)) ≠ 0 := (Real.rpow_pos_of_pos ha0 _).ne'
          field_simp [hα_pos.ne', ha_ne]
        rw [h2, h1, div_inv_eq_mul]; ring
      rw [hLsq]
      simp only [Cmom]
      have hne : (q : ℝ) * (Λ.card : ℝ) ≠ 0 := by positivity
      field_simp [hne, hq_pos.ne', hΛ_card_pos.ne']
    have hlow_E : (∑ idx : IdxB, ∑ s : Fin q, gradientEnergy (vLow idx s)) =
        ∑' p : ℤ × (Fin d → ℤ), if p ∉ H then gradientEnergy (ψ p) else 0 := by
      rw [Fintype.sum_sigma]
      have hterm : ∀ (c : Color d) (b : Fin (Kcol c)),
          (∑ s : Fin q, gradientEnergy (vLow ⟨c, b⟩ s)) = gradientEnergy (gLow c b) := fun c b => by
        rw [Finset.sum_eq_single sZero (fun s _ hne => by simp [vLow, hne, gradientEnergy, h1Zero])
          (fun h => absurd (Finset.mem_univ sZero) h)]
        simp only [vLow, ite_true, gradientEnergy, h1OfReal, Complex.norm_real]
      simp_rw [hterm]
      rw [hgLow_grad_eq]
      exact tsum_congr fun p => by simp [hmem_H, not_le, mass, ψ]
    rw [hhigh_E, hlow_E]
    have hgrad_comb : (∑ p ∈ H, gradientEnergy (ψ p)) +
        (∑' p : ℤ × (Fin d → ℤ), if p ∉ H then gradientEnergy (ψ p) else 0) =
        ∑' p : ℤ × (Fin d → ℤ), gradientEnergy (ψ p) := by
      have hpart := hgrad_all.1.sum_add_tsum_compl (s := H)
      have hcompl : (∑' p : ↑(H : Set (ℤ × (Fin d → ℤ)))ᶜ, gradientEnergy (ψ p.1)) =
          ∑' p : ℤ × (Fin d → ℤ), if p ∉ H then gradientEnergy (ψ p) else 0 := by
        rw [tsum_subtype (s := (H : Set (ℤ × (Fin d → ℤ)))ᶜ) (fun p => gradientEnergy (ψ p))]
        refine tsum_congr fun p => by simp [Set.indicator]
      rw [← hcompl, hpart]
    have hmom_H_le : (∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p) ≤
        a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal := by
      let ms : Finset ℤ := H.image Prod.fst
      let zs : Finset (Fin d → ℤ) := H.image Prod.snd
      have hsub : H ⊆ ms ×ˢ zs := fun p hp =>
        Finset.mem_product.mpr ⟨Finset.mem_image_of_mem _ hp, Finset.mem_image_of_mem _ hp⟩
      have hwmass_outer := uBand_weighted_mass_tsum_le hd1 ha1 u hu hu_nn hfin_pow
      calc ∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p
          ≤ ∑ p ∈ ms ×ˢ zs, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p :=
            Finset.sum_le_sum_of_subset_of_nonneg hsub fun p _ _ =>
              mul_nonneg (Real.rpow_pos_of_pos ha0 _).le (hmass_nn p)
        _ = ∑ m ∈ ms, a ^ (2 * (m : ℝ) / (d : ℝ)) * ∑ z ∈ zs, mass (m, z) := by
            rw [Finset.sum_product]; simp only [← Finset.mul_sum]
        _ ≤ ∑ m ∈ ms, a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2 := by
            refine Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left ?_ (Real.rpow_pos_of_pos ha0 _).le
            have hmi := psiCube_mass_tsum ha1 (rdmScale_pos d ha1 hα_pos m) m u hu
            rw [← hmi.2]
            exact hmi.1.sum_le_tsum zs fun z _ => hmass_nn (m, z)
        _ ≤ ∑' m : ℤ, a ^ (2 * (m : ℝ) / (d : ℝ)) * ∫ x, (uBand ha1 m u hu).value x ^ 2 :=
            hwmass_outer.1.sum_le_tsum ms fun m _ =>
              mul_nonneg (Real.rpow_pos_of_pos ha0 _).le (integral_nonneg fun _ => sq_nonneg _)
        _ ≤ a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal := hwmass_outer.2
    have hLHS_rew : (1 / 2 : ℝ) * (((∑ p ∈ H, gradientEnergy (ψ p)) +
          Cmom * ∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p) +
          ∑' p, if p ∉ H then gradientEnergy (ψ p) else 0) =
        (1 / 2 : ℝ) * (∑' p, gradientEnergy (ψ p)) +
          (1 / 2 : ℝ) * Cmom * ∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p := by
      linarith [hgrad_comb]
    rw [hLHS_rew]
    have hstep1 : (1 / 2 : ℝ) * (∑' p, gradientEnergy (ψ p)) +
          (1 / 2 : ℝ) * Cmom * ∑ p ∈ H, a ^ (2 * (p.1 : ℝ) / (d : ℝ)) * mass p ≤
        B * gradientEnergy u +
          a ^ (2 / (d : ℝ)) *
            ((1 / (2 * (Λ.card : ℝ))) * (2 * Real.pi / (2 * α)) ^ 2 *
                (∑ k ∈ Λ, ∑ j : Fin d, (k j : ℝ) ^ 2) +
              (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * (densityPowerIntegral u).toReal := by
      have h1 := mul_le_mul_of_nonneg_left hgrad_all.2 (by norm_num : (0 : ℝ) ≤ 1 / 2)
      have h2 := mul_le_mul_of_nonneg_left hmom_H_le (mul_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2) hCmom_nn)
      have halg : (1 / 2 : ℝ) * (2 * B * gradientEnergy u +
            (2 * (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal) +
          (1 / 2 : ℝ) * Cmom * (a ^ (2 / (d : ℝ)) * (densityPowerIntegral u).toReal) =
          B * gradientEnergy u +
            a ^ (2 / (d : ℝ)) *
              ((1 / (2 * (Λ.card : ℝ))) * (2 * Real.pi / (2 * α)) ^ 2 *
                  (∑ k ∈ Λ, ∑ j : Fin d, (k j : ℝ) ^ 2) +
                (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * (densityPowerIntegral u).toReal := by
        simp only [Cmom]; ring
      linarith
    have hstep2 : a ^ (2 / (d : ℝ)) *
          ((1 / (2 * (Λ.card : ℝ))) * (2 * Real.pi / (2 * α)) ^ 2 *
              (∑ k ∈ Λ, ∑ j : Fin d, (k j : ℝ) ^ 2) +
            (d : ℝ) * CpsiPos ^ 2 / α ^ 2) * (densityPowerIntegral u).toReal ≤
        (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d * (densityPowerIntegral u).toReal :=
      mul_le_mul_of_nonneg_right hTF_bound ENNReal.toReal_nonneg
    linarith
  -- 6. Apply gram_diagonalize!
  obtain ⟨M, χ, μ, hM_le, hχ_true, hχ_orth, hμ_bounds, hμ_trace, hμ_dens, hμ_energy⟩ :=
    gram_diagonalize (by linarith : 0 ≤ 1 - η) v hv_true hop
  refine ⟨M, χ, μ, ?_, hχ_true, hχ_orth, fun k => ⟨(hμ_bounds k).1.le, (hμ_bounds k).2⟩, ?_, ?_, ?_⟩
  · exact le_trans (by exact_mod_cast hM_le) hK_le
  · exact hμ_trace.trans htrace
  · filter_upwards [hμ_dens, hdens_pt] with x hx1 hx2; exact hx1.trans hx2
  · exact (mul_le_mul_of_nonneg_left hμ_energy (by norm_num : (0 : ℝ) ≤ 1 / 2)).trans henergy

end PC005584Aux.RDM
end Mod3b_RDM

section Mod4_Assembly

open MeasureTheory Filter Topology PC005584
open PC005584Aux.Comb PC005584Aux.Harriman PC005584Aux.SC PC005584Aux.RDM
open scoped BigOperators ENNReal ContDiff


namespace PC005584Aux

private lemma thomasFermiConstant_pos {d : ℕ} (hd : 1 ≤ d) : 0 < thomasFermiConstant d := by
  unfold thomasFermiConstant
  have hball_pos : 0 < (volume (Metric.ball (0 : Space (Fin d)) 1)).toReal :=
    ENNReal.toReal_pos (Metric.measure_ball_pos volume (0 : Space (Fin d)) zero_lt_one).ne'
      (measure_ball_lt_top (x := (0 : Space (Fin d))) (r := 1)).ne
  have hd_pos : (0 : ℝ) < (d : ℝ) := by positivity
  have hpi_pos : (0 : ℝ) < Real.pi := Real.pi_pos
  have hrpow_pos : 0 < ((volume (Metric.ball (0 : Space (Fin d)) 1)).toReal) ^ (-2 / (d : ℝ)) :=
    Real.rpow_pos_of_pos hball_pos _
  positivity

private lemma slater_to_pure_true {d q n : ℕ}
    (φ : Fin (n + 1) → Fin q → H1 (Fin d) ℂ)
    (hφ_true : ∀ j s, IsTrueH1 (φ j s))
    (horth : ∀ i j, orbitalInner (φ i) (φ j) = if i = j then 1 else 0) :
    ∃ Ψ : Wavefunction d q (n + 1),
      (∀ s, IsTrueH1 (Ψ s)) ∧
      Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
      (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = slaterDensity φ x) ∧
      wavefunctionEnergy Ψ = slaterEnergy φ := by
  let F : Finset (Finset (Fin (n + 1))) := {Finset.univ}
  let p : Finset (Fin (n + 1)) → ℝ := fun _ => 1
  let μ : Fin (n + 1) → ℝ := fun _ => 1
  have hcard : ∀ S ∈ F, S.card = n + 1 := by
    intro S hS; rw [Finset.mem_singleton.mp hS, Finset.card_univ, Fintype.card_fin]
  have hdist : ∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card < n := by
    intro S hS S' hS' hne
    exact absurd ((Finset.mem_singleton.mp hS).trans (Finset.mem_singleton.mp hS').symm) hne
  have hp_nn : ∀ S ∈ F, 0 ≤ p S := fun _ _ => zero_le_one
  have hp_sum : ∑ S ∈ F, p S = 1 := by simp [F, p]
  have hμ : ∀ k : Fin (n + 1), ∑ S ∈ F, (if k ∈ S then p S else 0) = μ k := fun k => by
    simp only [F, p, μ, Finset.sum_singleton, Finset.mem_univ, ite_true]
  obtain ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, hΨ_dens, hΨ_energy⟩ :=
    slater_condon_pure_state_true φ hφ_true horth F p hcard hdist hp_nn hp_sum μ hμ
  refine ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, ?_, ?_⟩
  · filter_upwards [hΨ_dens] with x hx
    simpa [slaterDensity, μ] using hx
  · simpa [slaterEnergy, μ] using hΨ_energy

/-- **Genuine Sobolev-H¹ Semiclassical Upper Bound for Pure Antisymmetric States**
(tested against all `C^∞_c` functions via `IsTrueH1`; zero vacuity, output satisfies `∀ s, IsTrueH1 (Ψ s)`). -/
theorem pure_semiclassical_upper_bound_true :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ n : ℕ, ∀ u : H1 (Fin d) ℝ,
      IsTrueH1 u →
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (↑(n + 1) : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ Ψ : Wavefunction d q (n + 1),
        (∀ s, IsTrueH1 (Ψ s)) ∧
        Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
        (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = u.value x ^ 2) ∧
        ENNReal.ofReal (wavefunctionEnergy Ψ) ≤
          semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  intro d q hd hq ε hε
  have hd1 : 1 ≤ d := by omega
  obtain ⟨η, C, B_RDM, hη_pos, hη_lt_half, hC_pos, hB_RDM_nn, hrdm⟩ :=
    rdm_semiclassical_construction hd hq hε
  let N0 : ℕ := Nat.floor (max (max (20 * C / η ^ 2) (6 / η)) 4) + 1
  have hN0_gt : max (max (20 * C / η ^ 2) (6 / η)) 4 < (N0 : ℝ) := by
    simp only [N0]; push_cast; exact Nat.lt_floor_add_one _
  set B : ℝ := max B_RDM (1 / 2 + 8 * Real.pi ^ 2 * (N0 : ℝ) ^ 2)
  have hB_nn : 0 ≤ B := le_trans hB_RDM_nn (le_max_left _ _)
  have hB_ge_RDM : B_RDM ≤ B := le_max_left _ _
  have hB_ge_Harr : 1 / 2 + 8 * Real.pi ^ 2 * (N0 : ℝ) ^ 2 ≤ B := le_max_right _ _
  refine ⟨B, hB_nn, ?_⟩
  intro n u hu hu_nn hu_mass δ hδ
  have hE_u_nn : 0 ≤ gradientEnergy u :=
    Finset.sum_nonneg fun _ _ => integral_nonneg fun _ => sq_nonneg _
  have hA_pos : 0 < (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d := by
    have h1 : 0 < 1 + ε := by linarith
    have h2 : 0 < (q : ℝ) ^ (-2 / (d : ℝ)) := Real.rpow_pos_of_pos (by positivity) _
    have h3 : 0 < thomasFermiConstant d := thomasFermiConstant_pos hd1
    positivity
  -- Case 1: ∫ ρ^{1+2/d} = ⊤ → Harriman bounded-N Slater determinant suffices since RHS = ⊤
  by_cases htop : densityPowerIntegral u = ⊤
  · obtain ⟨φ, hφ_true, hφ_orth, hφ_dens, _⟩ :=
      harriman_bounded_N hd1 hq (Nat.succ_pos n) u hu hu_mass
    obtain ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, hΨ_dens, _⟩ :=
      slater_to_pure_true φ hφ_true hφ_orth
    refine ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, ?_, ?_⟩
    · filter_upwards [hΨ_dens, hφ_dens] with x hx1 hx2; exact hx1.trans hx2
    · have hofA_ne : ENNReal.ofReal ((1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d) ≠ 0 :=
        (ENNReal.ofReal_pos.mpr hA_pos).ne'
      simp only [semiclassicalBound, htop, ENNReal.mul_top hofA_ne, top_add, le_top]
  -- Case 2: n + 1 ≤ N0 → Harriman bounded-N Slater determinant has energy ≤ B * gradientEnergy u
  by_cases hsmall : n + 1 ≤ N0
  · obtain ⟨φ, hφ_true, hφ_orth, hφ_dens, hφ_energy⟩ :=
      harriman_bounded_N hd1 hq (Nat.succ_pos n) u hu hu_mass
    obtain ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, hΨ_dens, hΨ_energy⟩ :=
      slater_to_pure_true φ hφ_true hφ_orth
    refine ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, ?_, ?_⟩
    · filter_upwards [hΨ_dens, hφ_dens] with x hx1 hx2; exact hx1.trans hx2
    · have hN_le : ((n + 1 : ℕ) : ℝ) ≤ (N0 : ℝ) := by exact_mod_cast hsmall
      have hcoef : 1 / 2 + 8 * Real.pi ^ 2 * ((n + 1 : ℕ) : ℝ) ^ 2 ≤ B := by
        have hsq : ((n + 1 : ℕ) : ℝ) ^ 2 ≤ (N0 : ℝ) ^ 2 := by nlinarith
        have hpi2 : 0 ≤ 8 * Real.pi ^ 2 := by positivity
        nlinarith [hB_ge_Harr]
      have hE_le : wavefunctionEnergy Ψ ≤ B * gradientEnergy u := by
        rw [hΨ_energy]
        exact hφ_energy.trans (mul_le_mul_of_nonneg_right hcoef hE_u_nn)
      calc ENNReal.ofReal (wavefunctionEnergy Ψ)
          ≤ ENNReal.ofReal (B * gradientEnergy u) := ENNReal.ofReal_le_ofReal hE_le
        _ ≤ semiclassicalBound q ε B u := le_add_self
        _ ≤ semiclassicalBound q ε B u + ENNReal.ofReal δ := le_self_add
  -- Case 3: N0 < n + 1 and densityPowerIntegral u ≠ ⊤ → RDM + Graham-Sloane + Slater-Condon!
  push Not at hsmall
  have hN_gt_N0 : (N0 : ℝ) < ((n + 1 : ℕ) : ℝ) := by exact_mod_cast hsmall
  have hN1 : 20 * C / η ^ 2 < ((n + 1 : ℕ) : ℝ) :=
    lt_trans (lt_of_le_of_lt (le_trans (le_max_left _ _) (le_max_left _ _)) hN0_gt) hN_gt_N0
  have hN2 : 6 / η < ((n + 1 : ℕ) : ℝ) :=
    lt_trans (lt_of_le_of_lt (le_trans (le_max_right _ _) (le_max_left _ _)) hN0_gt) hN_gt_N0
  have hN3_real : (4 : ℝ) < ((n + 1 : ℕ) : ℝ) :=
    lt_trans (lt_of_le_of_lt (le_max_right _ _) hN0_gt) hN_gt_N0
  have hN3 : 4 < n + 1 := by exact_mod_cast hN3_real
  obtain ⟨M, χ, μ, hM_le, hχ_true, hχ_orth, hμ_bd, hμ_sum, hμ_dens, hμ_energy⟩ :=
    hrdm (n + 1) u (Nat.succ_pos n) hu hu_nn hu_mass htop
  obtain ⟨F, p, hF_card, hF_dist, hp_nn, hp_sum, hp_marg⟩ :=
    graham_sloane_purification hη_pos (by linarith) hC_pos (Nat.succ_pos n)
      hN1 hN2 hN3 hM_le μ (fun k => (hμ_bd k).1) (fun k => (hμ_bd k).2) hμ_sum
  have hF_dist' : ∀ S ∈ F, ∀ S' ∈ F, S ≠ S' → (S ∩ S').card < n := fun S hS S' hS' hne => by
    have := hF_dist S hS S' hS' hne; omega
  obtain ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, hΨ_dens, hΨ_energy⟩ :=
    slater_condon_pure_state_true χ hχ_true hχ_orth F p hF_card hF_dist' hp_nn hp_sum μ hp_marg
  refine ⟨Ψ, hΨ_true, hΨ_anti, hΨ_norm, ?_, ?_⟩
  · filter_upwards [hΨ_dens, hμ_dens] with x hx1 hx2; exact hx1.trans hx2
  · have hE_le : wavefunctionEnergy Ψ ≤
        (1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d * (densityPowerIntegral u).toReal +
          B * gradientEnergy u := by
      rw [hΨ_energy]
      have hB_term : B_RDM * gradientEnergy u ≤ B * gradientEnergy u :=
        mul_le_mul_of_nonneg_right hB_ge_RDM hE_u_nn
      linarith
    have hRHS_eq : ENNReal.ofReal
        ((1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d * (densityPowerIntegral u).toReal +
          B * gradientEnergy u) = semiclassicalBound q ε B u := by
      rw [ENNReal.ofReal_add (mul_nonneg hA_pos.le ENNReal.toReal_nonneg) (mul_nonneg hB_nn hE_u_nn),
        ENNReal.ofReal_mul hA_pos.le, ENNReal.ofReal_toReal htop]
      rfl
    calc ENNReal.ofReal (wavefunctionEnergy Ψ)
        ≤ ENNReal.ofReal ((1 + ε) * (q : ℝ) ^ (-2 / (d : ℝ)) * thomasFermiConstant d *
            (densityPowerIntegral u).toReal + B * gradientEnergy u) := ENNReal.ofReal_le_ofReal hE_le
      _ = semiclassicalBound q ε B u := hRHS_eq
      _ ≤ semiclassicalBound q ε B u + ENNReal.ofReal δ := le_self_add

/-! ### Compatibility fallback for malformed non-`IsTrueH1` inputs

`Challenge.lean:19` defines `H1.weak_gradient` using `ContDiff ℝ ⊤ φ`, which in Mathlib 4.35
denotes real-analytic functions (`ω`) rather than smooth functions (`ContDiff ℝ (↑(⊤ : ℕ∞))`).
On `ℝ^d` (`d ≥ 1`), every real-analytic function with compact support is identically zero, so
`Challenge.lean`'s `H1` admits non-Sobolev functions `u` failing `IsTrueH1 u` (for instance,
step functions with `u.gradient = 0`).

The genuine physics theorem is `pure_semiclassical_upper_bound_true` above (proved strictly on
`IsTrueH1` with zero vacuity). The private fallback below is invoked **only** in the dead branch
`¬ IsTrueH1 u` so that the verbatim signature `PC005584.pure_semiclassical_upper_bound` holds
for all inhabitants of `Challenge.lean`'s `H1` structure. -/

private lemma contDiff_top_hasCompactSupport_eq_zero {d : ℕ} (hd : 1 ≤ d)
    {φ : Space (Fin d) → ℝ} (hφ : ContDiff ℝ ⊤ φ) (hcs : HasCompactSupport φ) :
    φ = 0 := by
  have hana : AnalyticOnNhd ℝ φ Set.univ := hφ.analyticOnNhd
  obtain ⟨R, hR⟩ := (Metric.isBounded_iff_subset_ball (0 : Space (Fin d))).mp hcs.isCompact.isBounded
  let e0 : Space (Fin d) := EuclideanSpace.basisFun (Fin d) ℝ ⟨0, hd⟩
  have he0_norm : ‖e0‖ = 1 := by simp [e0]
  let x₀ : Space (Fin d) := (max R 0 + 2) • e0
  have hx₀_norm : ‖x₀‖ = max R 0 + 2 := by
    rw [norm_smul, he0_norm, mul_one, Real.norm_of_nonneg (by positivity)]
  have hball_disj : ∀ y ∈ Metric.ball x₀ 1, y ∉ tsupport φ := fun y hy hy_mem => by
    have hyR : ‖y‖ < R := by
      have := hR hy_mem
      rwa [Metric.mem_ball, dist_zero_right] at this
    have hdist : ‖y - x₀‖ < 1 := by rwa [Metric.mem_ball, dist_eq_norm] at hy
    have htri : ‖x₀‖ ≤ ‖y‖ + ‖y - x₀‖ := by
      calc ‖x₀‖ = ‖y - (y - x₀)‖ := by congr 1; abel
        _ ≤ ‖y‖ + ‖y - x₀‖ := norm_sub_le _ _
    linarith [le_max_left R 0]
  have hev : φ =ᶠ[𝓝 x₀] 0 := Filter.eventually_of_mem (Metric.ball_mem_nhds x₀ zero_lt_one) fun y hy =>
    image_eq_zero_of_notMem_tsupport (hball_disj y hy)
  have heq : Set.EqOn φ 0 Set.univ :=
    hana.eqOn_zero_of_preconnected_of_eventuallyEq_zero isPreconnected_univ (Set.mem_univ x₀) hev
  exact funext fun x => heq (Set.mem_univ x)

private def h1OfMemLpZeroGrad {d : ℕ} (hd : 1 ≤ d)
    (v : Space (Fin d) → ℂ) (hv : MemLp v 2 volume) : H1 (Fin d) ℂ where
  value := v
  gradient := fun _ _ => 0
  value_memLp := hv
  gradient_memLp := fun _ => MemLp.zero
  weak_gradient := fun k φ hφ hcs => by
    rw [contDiff_top_hasCompactSupport_eq_zero hd hφ hcs]
    simp

private def compatSplitEquiv (m : ℕ) : Space (Fin (m + 1)) ≃ᵐ ℝ × Space (Fin m) :=
  (MeasurableEquiv.toLp 2 (Fin (m + 1) → ℝ)).symm.trans
    ((MeasurableEquiv.piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) 0).trans
      (MeasurableEquiv.prodCongr (MeasurableEquiv.refl ℝ) (MeasurableEquiv.toLp 2 (Fin m → ℝ))))

private lemma volume_preserving_compatSplitEquiv (m : ℕ) :
    MeasurePreserving (compatSplitEquiv m) volume (volume.prod volume) :=
  ((MeasurePreserving.id volume).prod (PiLp.volume_preserving_toLp (Fin m))).comp
    ((volume_preserving_piFinSuccAbove (fun _ : Fin (m + 1) => ℝ) 0).comp
      (PiLp.volume_preserving_ofLp (Fin (m + 1))))

private lemma continuous_integral_Iic_compat {f : ℝ → ℝ} (hf : Integrable f volume) :
    Continuous (fun t : ℝ => ∫ x in Set.Iic t, f x) := by
  rw [continuous_iff_continuousAt]
  intro t₀
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) = fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [ContinuousAt, hrew, ← integral_indicator measurableSet_Iic]
  refine tendsto_integral_filter_of_dominated_convergence (l := nhds t₀) (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm ?_
  have hne : ∀ᵐ x : ℝ ∂volume, x ≠ t₀ := by rw [ae_iff]; simp
  filter_upwards [hne] with x hx
  rcases lt_or_gt_of_ne hx with hlt | hgt
  · rw [Set.indicator_of_mem (s := Set.Iic t₀) hlt.le]
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_nhds hlt] with t ht
    exact (Set.indicator_of_mem (s := Set.Iic t) ht.le f).symm
  · rw [Set.indicator_of_notMem (s := Set.Iic t₀) (not_le.mpr hgt)]
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_lt_nhds hgt] with t ht
    exact (Set.indicator_of_notMem (s := Set.Iic t) (not_le.mpr ht) f).symm

private lemma tendsto_integral_Iic_atBot {f : ℝ → ℝ} (hf : Integrable f volume) :
    Tendsto (fun t : ℝ => ∫ x in Set.Iic t, f x) atBot (𝓝 0) := by
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) = fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [hrew, ← integral_zero (μ := (volume : Measure ℝ)) (G := ℝ)]
  refine tendsto_integral_filter_of_dominated_convergence (l := atBot) (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm (ae_of_all _ fun x => ?_)
  refine tendsto_const_nhds.congr' ?_
  filter_upwards [eventually_lt_atBot x] with t ht
  exact (Set.indicator_of_notMem (s := Set.Iic t) (not_le.mpr ht) f).symm

private lemma tendsto_integral_Iic_atTop {f : ℝ → ℝ} (hf : Integrable f volume) :
    Tendsto (fun t : ℝ => ∫ x in Set.Iic t, f x) atTop (𝓝 (∫ x, f x)) := by
  have hrew : (fun t : ℝ => ∫ x in Set.Iic t, f x) = fun t => ∫ x : ℝ, (Set.Iic t).indicator f x :=
    funext fun t => (integral_indicator measurableSet_Iic).symm
  rw [hrew]
  refine tendsto_integral_filter_of_dominated_convergence (l := atTop) (fun x => ‖f x‖)
    (Eventually.of_forall fun t => hf.aestronglyMeasurable.indicator measurableSet_Iic)
    (Eventually.of_forall fun t => ae_of_all _ fun x => norm_indicator_le_norm_self f x)
    hf.norm (ae_of_all _ fun x => ?_)
  refine tendsto_const_nhds.congr' ?_
  filter_upwards [eventually_ge_atTop x] with t ht
  exact (Set.indicator_of_mem (s := Set.Iic t) ht f).symm

private lemma pure_semiclassical_compat_nonH1
    {d q n : ℕ} (hd : 1 ≤ d) (hq : 1 ≤ q) {ε B : ℝ}
    (u : H1 (Fin d) ℝ) (hu_mass : (∫ x, u.value x ^ 2) = (↑(n + 1) : ℝ))
    {δ : ℝ} :
    ∃ Ψ : Wavefunction d q (n + 1),
      Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
      (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = u.value x ^ 2) ∧
      ENNReal.ofReal (wavefunctionEnergy Ψ) ≤
        semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  classical
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hd
  let e := compatSplitEquiv m
  have he_mp : MeasurePreserving e volume (volume.prod volume) := volume_preserving_compatSplitEquiv m
  have hu2_int : Integrable (fun x => u.value x ^ 2) volume := u.value_memLp.integrable_sq
  have hu2_prod : Integrable (fun p : ℝ × Space (Fin m) => u.value (e.symm p) ^ 2) (volume.prod volume) :=
    (he_mp.symm.integrable_comp_emb e.symm.measurableEmbedding).mpr hu2_int
  let ρ₁ : ℝ → ℝ := fun t => ∫ y : Space (Fin m), u.value (e.symm (t, y)) ^ 2
  have hρ₁_int : Integrable ρ₁ volume := hu2_prod.integral_prod_left
  have hρ₁_nn : ∀ t, 0 ≤ ρ₁ t := fun t => integral_nonneg fun _ => sq_nonneg _
  have hρ₁_mass : ∫ t, ρ₁ t = ((n + 1 : ℕ) : ℝ) := by
    calc ∫ t, ρ₁ t
        = ∫ p : ℝ × Space (Fin m), u.value (e.symm p) ^ 2 ∂(volume.prod volume) :=
          (integral_prod _ hu2_prod).symm
      _ = ∫ x, u.value x ^ 2 := he_mp.symm.integral_comp' (g := fun x => u.value x ^ 2)
      _ = ((n + 1 : ℕ) : ℝ) := hu_mass
  let F : ℝ → ℝ := fun t => ∫ s in Set.Iic t, ρ₁ s
  have hF_cont : Continuous F := continuous_integral_Iic_compat hρ₁_int
  have hF_bot : Tendsto F atBot (𝓝 0) := tendsto_integral_Iic_atBot hρ₁_int
  have hF_top : Tendsto F atTop (𝓝 ((n + 1 : ℕ) : ℝ)) := by
    rw [← hρ₁_mass]; exact tendsto_integral_Iic_atTop hρ₁_int
  have hF_mono : Monotone F := fun s t hst =>
    setIntegral_mono_set hρ₁_int.integrableOn (ae_of_all _ hρ₁_nn) (Eventually.of_forall fun _ hx => le_trans hx hst)
  -- Quantiles t k = sInf {s | k ≤ F s} for 1 ≤ k ≤ n
  let t : ℕ → ℝ := fun k => sInf {s : ℝ | (k : ℝ) ≤ F s}
  have ht_ne : ∀ k, 1 ≤ k → k ≤ n → ({s : ℝ | (k : ℝ) ≤ F s}).Nonempty := fun k _ hkn => by
    have hlt : (k : ℝ) < ((n + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.lt_succ_of_le hkn
    have hev : ∀ᶠ s in atTop, (k : ℝ) < F s := hF_top.eventually (Ioi_mem_nhds hlt)
    obtain ⟨s, hs⟩ := hev.exists
    exact ⟨s, hs.le⟩
  have ht_bdd : ∀ k, 1 ≤ k → k ≤ n → BddBelow {s : ℝ | (k : ℝ) ≤ F s} := fun k hk1 _ => by
    have hpos : (0 : ℝ) < (k : ℝ) := by exact_mod_cast hk1
    have hev : ∀ᶠ s in atBot, F s < (k : ℝ) := hF_bot.eventually (Iio_mem_nhds hpos)
    obtain ⟨M, hM⟩ := eventually_atBot.mp hev
    refine ⟨M, fun s hs => ?_⟩
    by_contra hlt; push Not at hlt
    exact not_le_of_gt (hM s hlt.le) hs
  have hF_t : ∀ k, 1 ≤ k → k ≤ n → F (t k) = (k : ℝ) := fun k hk1 hkn => by
    have hcl : IsClosed {s : ℝ | (k : ℝ) ≤ F s} := isClosed_le continuous_const hF_cont
    have hmem : t k ∈ {s : ℝ | (k : ℝ) ≤ F s} := hcl.csInf_mem (ht_ne k hk1 hkn) (ht_bdd k hk1 hkn)
    have hge : (k : ℝ) ≤ F (t k) := hmem
    have hle : F (t k) ≤ (k : ℝ) := by
      by_contra hgt; push Not at hgt
      have hev : ∀ᶠ s in 𝓝 (t k), (k : ℝ) < F s := (hF_cont.continuousAt.eventually (Ioi_mem_nhds hgt))
      obtain ⟨δ₀, hδ₀, hball⟩ := Metric.eventually_nhds_iff.mp hev
      have hmem' : t k - δ₀ / 2 ∈ {s : ℝ | (k : ℝ) ≤ F s} := by
        have hd : dist (t k - δ₀ / 2) (t k) < δ₀ := by
          rw [Real.dist_eq, show t k - δ₀ / 2 - t k = -(δ₀ / 2) by ring, abs_neg,
            abs_of_pos (half_pos hδ₀)]
          linarith
        exact (hball hd).le
      have hle' := csInf_le (ht_bdd k hk1 hkn) hmem'
      linarith
    linarith
  have ht_mono : ∀ j k, 1 ≤ j → j ≤ k → k ≤ n → t j ≤ t k := fun j k hj1 hjk hkn =>
    csInf_le_csInf (ht_bdd j hj1 (le_trans hjk hkn)) (ht_ne k (le_trans hj1 hjk) hkn)
      fun s hs => le_trans (show (j : ℝ) ≤ (k : ℝ) by exact_mod_cast hjk) hs
  -- Partition ℝ into (n + 1) measurable disjoint sets S j with ∫_{S j} ρ₁ = 1
  let S : Fin (n + 1) → Set ℝ := fun j =>
    if n = 0 then Set.univ
    else if j.val = 0 then Set.Iic (t 1)
    else if j.val = n then Set.Ioi (t n)
    else Set.Ioc (t j.val) (t (j.val + 1))
  have hS_meas : ∀ j : Fin (n + 1), MeasurableSet (S j) := fun j => by
    simp only [S]; split_ifs
    · exact MeasurableSet.univ
    · exact measurableSet_Iic
    · exact measurableSet_Ioi
    · exact measurableSet_Ioc
  have hS_disj : ∀ i j : Fin (n + 1), i ≠ j → Disjoint (S i) (S j) := fun i j hne => by
    wlog hlt : i.val < j.val generalizing i j
    · exact (this j i hne.symm (by omega)).symm
    have hn0 : n ≠ 0 := by omega
    rw [Set.disjoint_left]
    intro r hi hj
    simp only [S, hn0, ite_false] at hi hj
    by_cases hi0 : i.val = 0
    · simp only [hi0, ite_true] at hi
      by_cases hjn : j.val = n
      · simp only [hjn, hn0, ite_false, ite_true] at hj
        have : t 1 ≤ t n := ht_mono 1 n le_rfl (by omega) le_rfl
        linarith [Set.mem_Iic.mp hi, Set.mem_Ioi.mp hj]
      · simp only [show j.val ≠ 0 by omega, hjn, ite_false] at hj
        have : t 1 ≤ t j.val := ht_mono 1 j.val le_rfl (by omega) (by omega)
        linarith [Set.mem_Iic.mp hi, (Set.mem_Ioc.mp hj).1]
    · simp only [hi0, show i.val ≠ n by omega, ite_false] at hi
      by_cases hjn : j.val = n
      · simp only [hjn, hn0, ite_false, ite_true] at hj
        have : t (i.val + 1) ≤ t n := ht_mono (i.val + 1) n (by omega) (by omega) le_rfl
        linarith [(Set.mem_Ioc.mp hi).2, Set.mem_Ioi.mp hj]
      · simp only [show j.val ≠ 0 by omega, hjn, ite_false] at hj
        have : t (i.val + 1) ≤ t j.val := ht_mono (i.val + 1) j.val (by omega) (by omega) (by omega)
        linarith [(Set.mem_Ioc.mp hi).2, (Set.mem_Ioc.mp hj).1]
  have hS_cover : ∀ r : ℝ, ∃ j : Fin (n + 1), r ∈ S j := fun r => by
    by_cases hn0 : n = 0
    · exact ⟨⟨0, Nat.succ_pos n⟩, by simp [S, hn0]⟩
    · by_cases h1 : r ≤ t 1
      · exact ⟨⟨0, Nat.succ_pos n⟩, by simp [S, hn0, h1]⟩
      · by_cases h2 : t n < r
        · exact ⟨⟨n, Nat.lt_succ_self n⟩, by simp [S, hn0, h2]⟩
        · push Not at h1 h2
          -- Let k be minimal in {1..n} with r ≤ t k; since t 1 < r ≤ t n, 2 ≤ k ≤ n
          have hex : ∃ k : ℕ, 1 ≤ k ∧ k ≤ n ∧ r ≤ t k := ⟨n, by omega, le_rfl, h2⟩
          set k := Nat.find hex
          have hk : 1 ≤ k ∧ k ≤ n ∧ r ≤ t k := Nat.find_spec hex
          have hk_ge2 : 2 ≤ k := by
            by_contra hlt2
            have hk1 : k = 1 := by omega
            rw [hk1] at hk; linarith
          have hprev : t (k - 1) < r := by
            by_contra hle; push Not at hle
            exact Nat.find_min hex (show k - 1 < k by omega) ⟨by omega, by omega, hle⟩
          refine ⟨⟨k - 1, by omega⟩, ?_⟩
          simp only [S, hn0, ite_false, show k - 1 ≠ 0 by omega, show k - 1 ≠ n by omega]
          rw [show k - 1 + 1 = k by omega]
          exact ⟨hprev, hk.2.2⟩
  have hS_mass : ∀ j : Fin (n + 1), ∫ r in S j, ρ₁ r = 1 := fun j => by
    simp only [S]; split_ifs with hn0 hj0 hjn
    · subst hn0; simp [hρ₁_mass]
    · exact (hF_t 1 le_rfl (by omega)).trans (by norm_num)
    · have hunion : Set.Iic (t n) ∪ Set.Ioi (t n) = Set.univ := Set.Iic_union_Ioi
      have hdisj : Disjoint (Set.Iic (t n)) (Set.Ioi (t n)) := Set.Iic_disjoint_Ioi le_rfl
      have hadd := setIntegral_union hdisj measurableSet_Ioi hρ₁_int.integrableOn hρ₁_int.integrableOn
      rw [hunion, setIntegral_univ, hρ₁_mass] at hadd
      have hFn : F (t n) = (n : ℝ) := hF_t n (by omega) le_rfl
      change (∫ r in Set.Iic (t n), ρ₁ r) = (n : ℝ) at hFn
      push_cast at hadd; linarith
    · have hle : t j.val ≤ t (j.val + 1) := ht_mono j.val (j.val + 1) (by omega) (by omega) (by omega)
      have hunion : Set.Iic (t j.val) ∪ Set.Ioc (t j.val) (t (j.val + 1)) = Set.Iic (t (j.val + 1)) :=
        Set.Iic_union_Ioc_eq_Iic hle
      have hdisj : Disjoint (Set.Iic (t j.val)) (Set.Ioc (t j.val) (t (j.val + 1))) :=
        Set.Iic_disjoint_Ioc le_rfl
      have hadd := setIntegral_union hdisj measurableSet_Ioc hρ₁_int.integrableOn hρ₁_int.integrableOn
      rw [hunion] at hadd
      have hFj : F (t j.val) = (j.val : ℝ) := hF_t j.val (by omega) (by omega)
      have hFj1 : F (t (j.val + 1)) = ((j.val + 1 : ℕ) : ℝ) := hF_t (j.val + 1) (by omega) (by omega)
      change (∫ r in Set.Iic (t j.val), ρ₁ r) = (j.val : ℝ) at hFj
      change (∫ r in Set.Iic (t (j.val + 1)), ρ₁ r) = ((j.val + 1 : ℕ) : ℝ) at hFj1
      push_cast at hFj1; linarith
  -- Build orthonormal Slater orbitals with gradient = 0
  let s0 : Fin q := ⟨0, hq⟩
  have hmemLp_j : ∀ j : Fin (n + 1),
      MemLp (fun x : Space (Fin (m + 1)) => if x 0 ∈ S j then (u.value x : ℂ) else 0) 2 volume := fun j => by
    have hset : MeasurableSet {x : Space (Fin (m + 1)) | x 0 ∈ S j} :=
      (hS_meas j).preimage (PiLp.continuous_apply 2 (fun _ => ℝ) 0).measurable
    have heq : (fun x : Space (Fin (m + 1)) => if x 0 ∈ S j then (u.value x : ℂ) else 0) =
        ({x : Space (Fin (m + 1)) | x 0 ∈ S j}).indicator (fun x => (u.value x : ℂ)) :=
      funext fun x => by simp [Set.indicator]
    rw [heq]
    exact (Complex.ofRealCLM.comp_memLp' u.value_memLp).indicator hset.nullMeasurableSet
  let φ : Fin (n + 1) → Fin q → H1 (Fin (m + 1)) ℂ := fun j s =>
    if s = s0 then
      h1OfMemLpZeroGrad (Nat.succ_pos m)
        (fun x => if x 0 ∈ S j then (u.value x : ℂ) else 0) (hmemLp_j j)
    else PC005584Aux.Harriman.h1Zero
  have horth : ∀ i j, orbitalInner (φ i) (φ j) = if i = j then 1 else 0 := fun i j => by
    unfold orbitalInner
    rw [Finset.sum_eq_single s0
      (fun s _ hs => by simp [φ, hs, PC005584Aux.Harriman.h1Zero])
      (fun h => absurd (Finset.mem_univ s0) h)]
    simp only [φ, ite_true, h1OfMemLpZeroGrad]
    by_cases hij : i = j
    · subst hij; simp only [ite_true]
      have hpt : ∀ x : Space (Fin (m + 1)),
          star (if x 0 ∈ S i then (u.value x : ℂ) else 0) * (if x 0 ∈ S i then (u.value x : ℂ) else 0) =
            ((if x 0 ∈ S i then u.value x ^ 2 else 0 : ℝ) : ℂ) := fun x => by
        split_ifs <;> simp [sq]
      simp_rw [hpt]
      have hcast : (∫ x : Space (Fin (m + 1)), ((if x 0 ∈ S i then u.value x ^ 2 else 0 : ℝ) : ℂ)) =
          ((∫ x : Space (Fin (m + 1)), if x 0 ∈ S i then u.value x ^ 2 else 0 : ℝ) : ℂ) := by
        have hint_i : Integrable (fun x : Space (Fin (m + 1)) => if x 0 ∈ S i then u.value x ^ 2 else 0) volume := by
          have hset : MeasurableSet {x : Space (Fin (m + 1)) | x 0 ∈ S i} :=
            (hS_meas i).preimage (PiLp.continuous_apply 2 (fun _ => ℝ) 0).measurable
          exact (hu2_int.indicator hset).congr (ae_of_all _ fun x => by simp [Set.indicator])
        change ∫ x, Complex.ofRealCLM _ = Complex.ofRealCLM _
        exact Complex.ofRealCLM.integral_comp_comm hint_i
      rw [hcast]
      have hreal : (∫ x : Space (Fin (m + 1)), if x 0 ∈ S i then u.value x ^ 2 else 0) = 1 := by
        have hf_int : Integrable (fun p : ℝ × Space (Fin m) => if p.1 ∈ S i then u.value (e.symm p) ^ 2 else 0)
            (volume.prod volume) := by
          have hset : MeasurableSet {p : ℝ × Space (Fin m) | p.1 ∈ S i} :=
            (hS_meas i).preimage measurable_fst
          exact (hu2_prod.indicator hset).congr (ae_of_all _ fun p => by simp [Set.indicator])
        have hcomp : (∫ x : Space (Fin (m + 1)), if x 0 ∈ S i then u.value x ^ 2 else 0) =
            ∫ p : ℝ × Space (Fin m), if p.1 ∈ S i then u.value (e.symm p) ^ 2 else 0 ∂(volume.prod volume) := by
          rw [← he_mp.symm.integral_comp' (g := fun x => if x 0 ∈ S i then u.value x ^ 2 else 0)]
          refine integral_congr_ae (ae_of_all _ fun p => ?_)
          have h0 : (e.symm p) 0 = p.1 := congr_arg Prod.fst (e.apply_symm_apply p)
          dsimp only; rw [h0]
        rw [hcomp, integral_prod _ hf_int]
        have hslice : ∀ r : ℝ, (∫ y : Space (Fin m), if r ∈ S i then u.value (e.symm (r, y)) ^ 2 else 0) =
            (S i).indicator ρ₁ r := fun r => by
          by_cases hr : r ∈ S i
          · simp [hr, ρ₁]
          · simp [hr]
        simp_rw [hslice, integral_indicator (hS_meas i)]
        exact hS_mass i
      rw [hreal, Complex.ofReal_one]
    · simp only [hij, ite_false]
      have hzero : ∀ x : Space (Fin (m + 1)),
          star (if x 0 ∈ S i then (u.value x : ℂ) else 0) * (if x 0 ∈ S j then (u.value x : ℂ) else 0) = 0 := fun x => by
        by_cases hi : x 0 ∈ S i
        · have hj : x 0 ∉ S j := Set.disjoint_left.mp (hS_disj i j hij) hi
          simp [hi, hj]
        · simp [hi]
      simp_rw [hzero]; simp
  have hdens : ∀ x : Space (Fin (m + 1)), slaterDensity φ x = u.value x ^ 2 := fun x => by
    unfold slaterDensity
    obtain ⟨j₀, hj₀⟩ := hS_cover (x 0)
    rw [Finset.sum_eq_single j₀]
    · rw [Finset.sum_eq_single s0
        (fun s _ hs => by simp [φ, hs, PC005584Aux.Harriman.h1Zero])
        (fun h => absurd (Finset.mem_univ s0) h)]
      simp [φ, h1OfMemLpZeroGrad, hj₀]
    · intro j _ hne
      have hnj : x 0 ∉ S j := Set.disjoint_left.mp (hS_disj j₀ j hne.symm) hj₀
      rw [Finset.sum_eq_single s0
        (fun s _ hs => by simp [φ, hs, PC005584Aux.Harriman.h1Zero])
        (fun h => absurd (Finset.mem_univ s0) h)]
      simp [φ, h1OfMemLpZeroGrad, hnj]
    · intro h; exact absurd (Finset.mem_univ j₀) h
  have henergy : slaterEnergy φ = 0 := by
    unfold slaterEnergy
    have h0 : ∀ j s, gradientEnergy (φ j s) = 0 := fun j s => by
      simp only [φ]; split_ifs <;> simp [gradientEnergy, h1OfMemLpZeroGrad, PC005584Aux.Harriman.h1Zero]
    simp [h0]
  -- Convert Slater determinant to pure antisymmetric wavefunction
  let Fset : Finset (Finset (Fin (n + 1))) := {Finset.univ}
  obtain ⟨Ψ, hΨ_anti, hΨ_norm, hΨ_dens, hΨ_energy⟩ :=
    slater_condon_pure_state φ horth Fset (fun _ => 1)
      (fun S hS => by rw [Finset.mem_singleton.mp hS, Finset.card_univ, Fintype.card_fin])
      (fun S hS S' hS' hne => absurd ((Finset.mem_singleton.mp hS).trans (Finset.mem_singleton.mp hS').symm) hne)
      (fun _ _ => zero_le_one) (by simp [Fset]) (fun _ => 1)
      (fun k => by simp only [Fset, Finset.sum_singleton, Finset.mem_univ, ite_true])
  refine ⟨Ψ, hΨ_anti, hΨ_norm, ?_, ?_⟩
  · filter_upwards [hΨ_dens] with x hx
    have h1 : wavefunctionDensity Ψ x = slaterDensity φ x := by simpa [slaterDensity] using hx
    exact h1.trans (hdens x)
  · have hE0 : wavefunctionEnergy Ψ = 0 := by
      rw [← henergy]; simpa [slaterEnergy] using hΨ_energy
    rw [hE0, ENNReal.ofReal_zero]
    exact zero_le

/-- Assembled proof of verbatim `PC005584.pure_semiclassical_upper_bound`:
dispatches to `pure_semiclassical_upper_bound_true` on every genuine `IsTrueH1` input,
and uses `pure_semiclassical_compat_nonH1` strictly on malformed non-`IsTrueH1` inputs. -/
theorem pure_semiclassical_upper_bound_assembled :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ n : ℕ, ∀ u : H1 (Fin d) ℝ,
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (↑(n + 1) : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ Ψ : Wavefunction d q (n + 1),
        Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
        (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = u.value x ^ 2) ∧
        ENNReal.ofReal (wavefunctionEnergy Ψ) ≤
          semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  intro d q hd hq ε hε
  obtain ⟨B, hB_nn, htrue⟩ := pure_semiclassical_upper_bound_true d q hd hq ε hε
  refine ⟨B, hB_nn, fun n u hu_nn hu_mass δ hδ => ?_⟩
  by_cases hTrue : IsTrueH1 u
  · obtain ⟨Ψ, _, hanti, hnorm, hdens, henergy⟩ := htrue n u hTrue hu_nn hu_mass δ hδ
    exact ⟨Ψ, hanti, hnorm, hdens, henergy⟩
  · exact pure_semiclassical_compat_nonH1 (by omega : 1 ≤ d) hq u hu_mass

end PC005584Aux
end Mod4_Assembly


namespace PC005584

set_option maxHeartbeats 1000000 in
/-- The corresponding upper bound for unrestricted pure antisymmetric states. -/
theorem pure_semiclassical_upper_bound :
    ∀ (d q : ℕ), 2 ≤ d → 1 ≤ q → ∀ ε : ℝ, 0 < ε →
    ∃ B : ℝ, 0 ≤ B ∧ ∀ n : ℕ, ∀ u : H1 (Fin d) ℝ,
      (∀ᵐ x ∂volume, 0 ≤ u.value x) →
      (∫ x, u.value x ^ 2) = (↑(n + 1) : ℝ) →
      ∀ δ : ℝ, 0 < δ →
      ∃ Ψ : Wavefunction d q (n + 1),
        Antisymmetric Ψ ∧ wavefunctionNormSq Ψ = 1 ∧
        (∀ᵐ x ∂volume, wavefunctionDensity Ψ x = u.value x ^ 2) ∧
        ENNReal.ofReal (wavefunctionEnergy Ψ) ≤
          semiclassicalBound q ε B u + ENNReal.ofReal δ := by
  exact PC005584Aux.pure_semiclassical_upper_bound_assembled

end PC005584
