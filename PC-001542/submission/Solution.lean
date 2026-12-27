import Mathlib

open scoped BigOperators Classical

namespace PC001542

noncomputable def availableColors {n q : ℕ} (G : SimpleGraph (Fin n))
    (σ : G.Coloring (Fin q)) (v : Fin n) : Finset (Fin q) :=
  Finset.univ.filter fun c => ∀ w : Fin n, G.Adj v w → c ≠ σ w

/-- Rows are initial colorings and columns are final colorings. Each vertex
contributes its conditional update probability, averaged over the vertex choice. -/
noncomputable def heatBath {n q : ℕ} (G : SimpleGraph (Fin n)) :
    Matrix (G.Coloring (Fin q)) (G.Coloring (Fin q)) ℝ :=
  fun σ τ =>
    (∑ v : Fin n,
      if (∀ w : Fin n, w ≠ v → σ w = τ w) ∧ τ v ∈ availableColors G σ v then
        1 / ((availableColors G σ v).card : ℝ)
      else 0) / (n : ℝ)

noncomputable def uniformMass {n q : ℕ} (G : SimpleGraph (Fin n)) : ℝ :=
  1 / (Fintype.card (G.Coloring (Fin q)) : ℝ)

noncomputable def distanceFromUniform {n q : ℕ} (G : SimpleGraph (Fin n))
    (t : ℕ) (σ : G.Coloring (Fin q)) : ℝ :=
  (∑ τ : G.Coloring (Fin q), |((heatBath G) ^ t) σ τ - uniformMass (q := q) G|) / 2

end PC001542

section Mod_SpectralMixing

open scoped BigOperators Classical Matrix

namespace SpectralMixing

noncomputable def avg {α : Type*} [Fintype α] (f : α → ℝ) : ℝ :=
  (∑ x : α, f x) / (Fintype.card α : ℝ)

noncomputable def var {α : Type*} [Fintype α] (f : α → ℝ) : ℝ :=
  (∑ x : α, (f x - avg f) ^ 2) / (Fintype.card α : ℝ)

lemma sum_sub_avg {α : Type*} [Fintype α] [Nonempty α] (f : α → ℝ) :
    ∑ x : α, (f x - avg f) = 0 := by
  have hcard : (Fintype.card α : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, avg]
  field_simp
  ring

lemma var_eq_sq_of_sum_zero {α : Type*} [Fintype α] (f : α → ℝ) (hf : ∑ x : α, f x = 0) :
    var f = (∑ x : α, f x ^ 2) / (Fintype.card α : ℝ) := by
  simp [var, avg, hf]

lemma var_sub_const {α : Type*} [Fintype α] [Nonempty α] (f : α → ℝ) (c : ℝ) :
    var (fun x => f x - c) = var f := by
  have hcard : (Fintype.card α : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have havg : avg (fun x => f x - c) = avg f - c := by
    simp only [avg, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    field_simp
  simp only [var, havg]
  congr 1
  apply Finset.sum_congr rfl
  intro x _
  ring

section HeatBath

variable {n q : ℕ} (G : SimpleGraph (Fin n))

lemma self_mem_availableColors (σ : G.Coloring (Fin q)) (v : Fin n) :
    σ v ∈ PC001542.availableColors G σ v := by
  simp only [PC001542.availableColors, Finset.mem_filter, Finset.mem_univ, true_and]
  intro w hvw
  exact σ.valid hvw

lemma availableColors_card_pos (σ : G.Coloring (Fin q)) (v : Fin n) :
    0 < (PC001542.availableColors G σ v).card :=
  Finset.card_pos.mpr ⟨σ v, self_mem_availableColors G σ v⟩

lemma availableColors_eq_of_eq_off (v : Fin n) {σ τ : G.Coloring (Fin q)}
    (h : ∀ w : Fin n, w ≠ v → σ w = τ w) :
    PC001542.availableColors G σ v = PC001542.availableColors G τ v := by
  ext c
  simp only [PC001542.availableColors, Finset.mem_filter, Finset.mem_univ, true_and]
  constructor <;> intro hc w hvw
  · rw [← h w (G.ne_of_adj hvw).symm]
    exact hc w hvw
  · rw [h w (G.ne_of_adj hvw).symm]
    exact hc w hvw

lemma mem_availableColors_of_eq_off (v : Fin n) {σ τ : G.Coloring (Fin q)}
    (h : ∀ w : Fin n, w ≠ v → σ w = τ w) :
    τ v ∈ PC001542.availableColors G σ v := by
  rw [availableColors_eq_of_eq_off G v h]
  exact self_mem_availableColors G τ v

noncomputable def recolor (σ : G.Coloring (Fin q)) (v : Fin n)
    (c : Fin q) (hc : c ∈ PC001542.availableColors G σ v) : G.Coloring (Fin q) :=
  SimpleGraph.Coloring.mk (Function.update σ v c) (by
    intro u w huw
    by_cases huv : u = v
    · subst huv
      have hwu : w ≠ u := (G.ne_of_adj huw).symm
      simp only [Function.update_self, Function.update_of_ne hwu]
      exact (Finset.mem_filter.mp hc).2 w huw
    · by_cases hwv : w = v
      · subst hwv
        simp only [Function.update_self, Function.update_of_ne huv]
        exact ((Finset.mem_filter.mp hc).2 u huw.symm).symm
      · simp only [Function.update_of_ne huv, Function.update_of_ne hwv]
        exact σ.valid huw)

@[simp] lemma recolor_apply_self (σ : G.Coloring (Fin q)) (v : Fin n)
    (c : Fin q) (hc : c ∈ PC001542.availableColors G σ v) :
    recolor G σ v c hc v = c := by
  change Function.update (⇑σ) v c v = c
  simp

@[simp] lemma recolor_apply_ne (σ : G.Coloring (Fin q)) (v : Fin n)
    (c : Fin q) (hc : c ∈ PC001542.availableColors G σ v) {w : Fin n} (hw : w ≠ v) :
    recolor G σ v c hc w = σ w := by
  change Function.update (⇑σ) v c w = σ w
  simp [hw]

noncomputable def siteProj (v : Fin n) :
    Matrix (G.Coloring (Fin q)) (G.Coloring (Fin q)) ℝ :=
  fun σ τ =>
    if (∀ w : Fin n, w ≠ v → σ w = τ w) ∧ τ v ∈ PC001542.availableColors G σ v then
      1 / ((PC001542.availableColors G σ v).card : ℝ)
    else 0

lemma siteProj_eq_simple (v : Fin n) (σ τ : G.Coloring (Fin q)) :
    siteProj G v σ τ =
      if ∀ w : Fin n, w ≠ v → σ w = τ w then
        1 / ((PC001542.availableColors G σ v).card : ℝ)
      else 0 := by
  unfold siteProj
  by_cases h : ∀ w : Fin n, w ≠ v → σ w = τ w
  · simp [mem_availableColors_of_eq_off G v h]
  · simp [h]

lemma siteProj_symm (v : Fin n) (σ τ : G.Coloring (Fin q)) :
    siteProj G v σ τ = siteProj G v τ σ := by
  rw [siteProj_eq_simple, siteProj_eq_simple]
  split_ifs with h1 h2 h2
  · rw [availableColors_eq_of_eq_off G v h1]
  · exact (h2 fun w hw => (h1 w hw).symm).elim
  · exact (h1 fun w hw => (h2 w hw).symm).elim
  · rfl

lemma siteProj_isHermitian (v : Fin n) : (siteProj (q := q) G v).IsHermitian := by
  ext σ τ
  simp [Matrix.conjTranspose_apply, siteProj_symm]

lemma card_fiber_eq_availableColors (σ : G.Coloring (Fin q)) (v : Fin n) :
    (Finset.univ.filter (fun τ : G.Coloring (Fin q) => ∀ w : Fin n, w ≠ v → σ w = τ w)).card =
      (PC001542.availableColors G σ v).card := by
  apply Finset.card_bij (fun τ _ => τ v)
  · intro τ hτ
    exact mem_availableColors_of_eq_off G v (Finset.mem_filter.mp hτ).2
  · intro τ₁ hτ₁ τ₂ hτ₂ hveq
    apply RelHom.ext
    intro w
    by_cases hw : w = v
    · subst hw; exact hveq
    · rw [← (Finset.mem_filter.mp hτ₁).2 w hw, (Finset.mem_filter.mp hτ₂).2 w hw]
  · intro c hc
    refine ⟨recolor G σ v c hc, ?_, recolor_apply_self G σ v c hc⟩
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    intro w hw
    exact (recolor_apply_ne G σ v c hc hw).symm

lemma siteProj_row_sum (v : Fin n) (σ : G.Coloring (Fin q)) :
    ∑ τ : G.Coloring (Fin q), siteProj G v σ τ = 1 := by
  simp_rw [siteProj_eq_simple]
  rw [← Finset.sum_filter]
  rw [Finset.sum_const, nsmul_eq_mul, card_fiber_eq_availableColors]
  have hpos : ((PC001542.availableColors G σ v).card : ℝ) ≠ 0 :=
    Nat.cast_ne_zero.mpr (availableColors_card_pos G σ v).ne'
  field_simp

lemma siteProj_mul_self (v : Fin n) :
    siteProj (q := q) G v * siteProj (q := q) G v = siteProj (q := q) G v := by
  ext σ τ
  rw [Matrix.mul_apply, siteProj_eq_simple]
  split_ifs with hστ
  · have hsum : ∑ ρ : G.Coloring (Fin q), siteProj G v σ ρ * siteProj G v ρ τ =
        ∑ ρ : G.Coloring (Fin q),
          if ∀ w : Fin n, w ≠ v → σ w = ρ w then
            (1 / ((PC001542.availableColors G σ v).card : ℝ)) ^ 2
          else 0 := by
      apply Finset.sum_congr rfl
      intro ρ _
      rw [siteProj_eq_simple, siteProj_eq_simple]
      split_ifs with hσρ hρτ hρτ
      · rw [availableColors_eq_of_eq_off G v hσρ, sq]
      · exact (hρτ fun w hw => (hσρ w hw).symm.trans (hστ w hw)).elim
      · ring
      · ring
    rw [hsum, ← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, card_fiber_eq_availableColors]
    have hpos : ((PC001542.availableColors G σ v).card : ℝ) ≠ 0 :=
      Nat.cast_ne_zero.mpr (availableColors_card_pos G σ v).ne'
    field_simp
  · apply Finset.sum_eq_zero
    intro ρ _
    rw [siteProj_eq_simple, siteProj_eq_simple]
    split_ifs with hσρ hρτ hρτ
    · exact (hστ fun w hw => (hσρ w hw).trans (hρτ w hw)).elim
    · ring
    · ring
    · ring

lemma siteProj_mulVec_one (v : Fin n) :
    (siteProj (q := q) G v).mulVec (fun _ => 1) = fun _ => 1 := by
  ext σ
  simp [Matrix.mulVec, dotProduct, siteProj_row_sum]

lemma heatBath_eq_avg_siteProj :
    PC001542.heatBath (q := q) G = (1 / (n : ℝ)) • ∑ v : Fin n, siteProj G v := by
  ext σ τ
  simp only [PC001542.heatBath, siteProj, Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul]
  ring

lemma heatBath_isHermitian : (PC001542.heatBath (q := q) G).IsHermitian := by
  rw [heatBath_eq_avg_siteProj]
  ext σ τ
  simp only [Matrix.conjTranspose_apply, Matrix.smul_apply, Matrix.sum_apply, star_trivial,
    smul_eq_mul]
  congr 1
  apply Finset.sum_congr rfl
  intro v _
  exact siteProj_symm G v τ σ

lemma heatBath_mulVec_one (hn : 0 < n) :
    (PC001542.heatBath (q := q) G).mulVec (fun _ => 1) = fun _ => 1 := by
  rw [heatBath_eq_avg_siteProj]
  ext σ
  simp only [Matrix.smul_mulVec, Pi.smul_apply, smul_eq_mul]
  have hsum : (∑ v : Fin n, siteProj (q := q) G v).mulVec (fun _ => 1) σ = (n : ℝ) := by
    rw [Matrix.sum_mulVec]
    simp [siteProj_mulVec_one]
  rw [hsum]
  have hn' : (n : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hn.ne'
  field_simp

noncomputable def siteDirichlet (v : Fin n) (f : G.Coloring (Fin q) → ℝ) : ℝ :=
  (∑ σ, f σ * (f σ - (siteProj G v).mulVec f σ)) / (Fintype.card (G.Coloring (Fin q)) : ℝ)

noncomputable def totalDirichlet (f : G.Coloring (Fin q) → ℝ) : ℝ :=
  ∑ v : Fin n, siteDirichlet G v f

lemma dot_siteProj_mulVec (v : Fin n) (f g : G.Coloring (Fin q) → ℝ) :
    ∑ σ, f σ * (siteProj G v).mulVec g σ = ∑ σ, (siteProj G v).mulVec f σ * g σ := by
  simp only [Matrix.mulVec, dotProduct, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro σ _
  apply Finset.sum_congr rfl
  intro τ _
  rw [siteProj_symm G v τ σ]
  ring

lemma siteProj_quad_eq_sq (v : Fin n) (f : G.Coloring (Fin q) → ℝ) :
    ∑ σ, f σ * (siteProj G v).mulVec f σ = ∑ σ, ((siteProj G v).mulVec f σ) ^ 2 := by
  have h1 : (siteProj G v).mulVec ((siteProj G v).mulVec f) = (siteProj G v).mulVec f := by
    rw [Matrix.mulVec_mulVec, siteProj_mul_self]
  calc ∑ σ, f σ * (siteProj G v).mulVec f σ
      = ∑ σ, f σ * (siteProj G v).mulVec ((siteProj G v).mulVec f) σ := by rw [h1]
    _ = ∑ σ, (siteProj G v).mulVec f σ * (siteProj G v).mulVec f σ := dot_siteProj_mulVec G v f _
    _ = ∑ σ, ((siteProj G v).mulVec f σ) ^ 2 := by simp [sq]

lemma siteDirichlet_eq_sq (v : Fin n) (f : G.Coloring (Fin q) → ℝ) :
    siteDirichlet G v f =
      (∑ σ, (f σ - (siteProj G v).mulVec f σ) ^ 2) / (Fintype.card (G.Coloring (Fin q)) : ℝ) := by
  unfold siteDirichlet
  congr 1
  have hproj := siteProj_quad_eq_sq G v f
  have hsym := dot_siteProj_mulVec G v f f
  have hexp : ∑ σ, (f σ - (siteProj G v).mulVec f σ) ^ 2 =
      ∑ σ, f σ ^ 2 - 2 * ∑ σ, f σ * (siteProj G v).mulVec f σ +
        ∑ σ, ((siteProj G v).mulVec f σ) ^ 2 := by
    have : ∀ σ, (f σ - (siteProj G v).mulVec f σ) ^ 2 =
        f σ ^ 2 - 2 * (f σ * (siteProj G v).mulVec f σ) + ((siteProj G v).mulVec f σ) ^ 2 :=
      fun σ => by ring
    simp_rw [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
  have hlhs : ∑ σ, f σ * (f σ - (siteProj G v).mulVec f σ) =
      ∑ σ, f σ ^ 2 - ∑ σ, f σ * (siteProj G v).mulVec f σ := by
    have : ∀ σ, f σ * (f σ - (siteProj G v).mulVec f σ) =
        f σ ^ 2 - f σ * (siteProj G v).mulVec f σ := fun σ => by ring
    simp_rw [this, Finset.sum_sub_distrib]
  linarith

lemma heatBath_quad_nonneg (hn : 0 < n) (f : G.Coloring (Fin q) → ℝ) :
    0 ≤ ∑ σ, f σ * (PC001542.heatBath G).mulVec f σ := by
  rw [heatBath_eq_avg_siteProj]
  have h1 : ∀ σ, f σ * ((1 / (n : ℝ)) • ∑ v : Fin n, siteProj G v).mulVec f σ =
      (1 / (n : ℝ)) * ∑ v : Fin n, f σ * (siteProj G v).mulVec f σ := by
    intro σ
    simp only [Matrix.smul_mulVec, Matrix.sum_mulVec, Pi.smul_apply, Finset.sum_apply,
      smul_eq_mul, Finset.mul_sum]
    ring
  rw [Finset.sum_congr rfl (fun σ _ => h1 σ), ← Finset.mul_sum, Finset.sum_comm]
  apply mul_nonneg (by positivity)
  apply Finset.sum_nonneg
  intro v _
  rw [siteProj_quad_eq_sq]
  exact Finset.sum_nonneg fun σ _ => sq_nonneg _

lemma heatBath_dirichlet_eq (hn : 0 < n) (f : G.Coloring (Fin q) → ℝ) :
    (∑ σ, f σ * (f σ - (PC001542.heatBath G).mulVec f σ)) /
        (Fintype.card (G.Coloring (Fin q)) : ℝ) =
      totalDirichlet G f / (n : ℝ) := by
  have hn' : (n : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hn.ne'
  rw [heatBath_eq_avg_siteProj]
  have hterm : ∀ σ, f σ * (f σ - ((1 / (n : ℝ)) • ∑ v : Fin n, siteProj G v).mulVec f σ) =
      (1 / (n : ℝ)) * ∑ v : Fin n, f σ * (f σ - (siteProj G v).mulVec f σ) := by
    intro σ
    simp only [Matrix.smul_mulVec, Matrix.sum_mulVec, Pi.smul_apply, Finset.sum_apply,
      smul_eq_mul, mul_sub, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul, ← Finset.mul_sum]
    field_simp
  rw [Finset.sum_congr rfl (fun σ _ => hterm σ), ← Finset.mul_sum, Finset.sum_comm]
  unfold totalDirichlet siteDirichlet
  rw [← Finset.sum_div]
  ring

end HeatBath

section SpectralBound

/-- For any real symmetric matrix `P` with `0 ≤ ⟨f, Pf⟩`, `P 1 = 1`, and spectral gap `γ` on
`1^⊥`, iterating `P` contracts the L2 norm of any zero-sum vector by `(1 - γ)^t`. -/
lemma norm_sq_pow_mulVec_le {α : Type*} [Fintype α] [DecidableEq α]
    (P : Matrix α α ℝ) (hH : P.IsHermitian)
    (hPSD : ∀ f : α → ℝ, 0 ≤ ∑ x, f x * P.mulVec f x)
    (hOne : P.mulVec (fun _ => 1) = fun _ => 1)
    (γ : ℝ) (hγ0 : 0 ≤ γ) (_hγ1 : γ ≤ 1)
    (hGap : ∀ f : α → ℝ, ∑ x, f x = 0 →
      γ * (∑ x, f x ^ 2) ≤ ∑ x, f x * (f x - P.mulVec f x))
    (t : ℕ) (v : α → ℝ) (hv : ∑ x, v x = 0) :
    ∑ x, ((P ^ t).mulVec v x) ^ 2 ≤ (1 - γ) ^ (2 * t) * ∑ x, v x ^ 2 := by
  let b := hH.eigenvectorBasis
  let ev := hH.eigenvalues
  let vE : EuclideanSpace ℝ α := WithLp.toLp 2 v
  have hmulVec_eq : ∀ (k : ℕ) (w : α → ℝ) (i : α),
      (b.repr (WithLp.toLp 2 ((P ^ k).mulVec w))) i = (ev i) ^ k * (b.repr (WithLp.toLp 2 w)) i := by
    intro k
    induction k with
    | zero =>
      intro w i
      simp
    | succ k ih =>
      intro w i
      have hpow : (P ^ (k + 1)).mulVec w = P.mulVec ((P ^ k).mulVec w) := by
        rw [pow_succ', Matrix.mulVec_mulVec]
      rw [hpow]
      have hstep : ∀ u : α → ℝ,
          (b.repr (WithLp.toLp 2 (P.mulVec u))) i = ev i * (b.repr (WithLp.toLp 2 u)) i := by
        intro u
        have heig : P.mulVec (b i) = ev i • (b i : α → ℝ) := hH.mulVec_eigenvectorBasis i
        rw [b.repr_apply_apply]
        calc @inner ℝ _ _ (b i) (WithLp.toLp 2 (P.mulVec u))
            = ∑ x, P.mulVec u x * b i x := by
                simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct]
          _ = ∑ x, u x * P.mulVec (b i) x := by
                simp only [Matrix.mulVec, dotProduct, Finset.sum_mul, Finset.mul_sum]
                rw [Finset.sum_comm]
                apply Finset.sum_congr rfl
                intro x _
                apply Finset.sum_congr rfl
                intro y _
                have hsym : P y x = P x y := by
                  have := congr_fun (congr_fun hH.eq x) y
                  simpa [Matrix.conjTranspose_apply] using this
                rw [hsym]
                ring
          _ = ∑ x, u x * (ev i * b i x) := by
                apply Finset.sum_congr rfl
                intro x _
                have := congr_fun heig x
                simp only [Pi.smul_apply, smul_eq_mul] at this
                rw [this]
          _ = ev i * ∑ x, u x * b i x := by
                rw [Finset.mul_sum]
                apply Finset.sum_congr rfl
                intro x _
                ring
          _ = ev i * (b.repr (WithLp.toLp 2 u)) i := by
                rw [b.repr_apply_apply]
                simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct]
      rw [hstep, ih, pow_succ']
      ring
  have hnorm_eq : ∀ w : α → ℝ, ∑ x, w x ^ 2 = ∑ i, ((b.repr (WithLp.toLp 2 w)) i) ^ 2 := by
    intro w
    have h1 := b.repr.norm_map (WithLp.toLp 2 w)
    have h2 : ‖b.repr (WithLp.toLp 2 w)‖ ^ 2 = ‖WithLp.toLp 2 w‖ ^ 2 := by rw [h1]
    simp only [EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs] at h2
    exact h2.symm
  rw [hnorm_eq ((P ^ t).mulVec v), hnorm_eq v]
  simp_rw [hmulVec_eq t v]
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i _
  rw [mul_pow, ← pow_mul, mul_comm t 2]
  by_cases hci : (b.repr (WithLp.toLp 2 v)) i = 0
  · simp [hci]
  · -- Show `0 ≤ ev i` and `ev i ≤ 1 - γ` for any mode with nonzero projection of `v`.
    have hev_nonneg : 0 ≤ ev i := by
      have hbi_norm : ∑ x, (b i x) ^ 2 = 1 := by
        have h := b.orthonormal.1 i
        have hsq : ‖b i‖ ^ 2 = 1 := by rw [h, one_pow]
        rw [EuclideanSpace.norm_sq_eq] at hsq
        simpa [Real.norm_eq_abs, sq_abs] using hsq
      have heig := hH.mulVec_eigenvectorBasis i
      have hq : ∑ x, b i x * P.mulVec (b i) x = ev i := by
        have : ∀ x, b i x * P.mulVec (b i) x = ev i * (b i x) ^ 2 := by
          intro x
          have hx := congr_fun heig x
          simp only [Pi.smul_apply, smul_eq_mul] at hx
          rw [hx]; ring
        simp_rw [this, ← Finset.mul_sum, hbi_norm, mul_one]
      rw [← hq]
      exact hPSD (b i)
    -- If `∑ x, b i x ≠ 0`, then `ev i = 1`? Not necessarily if `ev i` has multiplicity,
    -- instead project `b i` orthogonal to `1`! Actually simpler:
    -- Wait: if `ev i ≠ 1`, then `∑ x, b i x = 0` directly from `P 1 = 1`!
    -- Wait: what if `ev i = 1`? We only need `ev i ≤ 1 - γ` when `b.repr v i ≠ 0`!
    -- Even cleaner: let `u = b i - avg (b i) • 1`? Wait: `P u = ev i • b i - avg (b i) • 1`,
    -- only an eigenvector if `ev i = 1` or `avg (b i) = 0`.
    -- Check: `∑ x, b i x = ∑ x, 1 * b i x = ∑ x, (P 1) x * b i x = ∑ x, 1 * (P (b i)) x = ev i * ∑ x, b i x`!
    -- So either `ev i = 1` OR `∑ x, b i x = 0`!
    -- And if `ev i = 1`, we can test `hGap` on `u = b i - (avg (b i)) • 1`!
    -- If `u = 0`, then `b i` is constant, so `b.repr v i = c * ∑ v = 0`, contradicting `hci`!
    -- If `u ≠ 0`, then `P u = u` AND `∑ u = 0`, so `hGap u` gives `γ * ∑ u^2 ≤ 0`, hence `γ = 0`, so `ev i = 1 = 1 - γ`!
    have hev_le : ev i ≤ 1 - γ := by
      have hbi_sum : (1 - ev i) * ∑ x, b i x = 0 := by
        have heig := hH.mulVec_eigenvectorBasis i
        have h1 : ∑ x, P.mulVec (b i) x = ev i * ∑ x, b i x := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro x _
          have hx := congr_fun heig x
          simpa [Pi.smul_apply, smul_eq_mul] using hx
        have h2 : ∑ x, P.mulVec (b i) x = ∑ x, b i x := by
          calc ∑ x, P.mulVec (b i) x
              = ∑ x, (1 : ℝ) * P.mulVec (b i) x := by simp
            _ = ∑ x, P.mulVec (fun _ => 1) x * b i x := by
                  simp only [Matrix.mulVec, dotProduct, Finset.mul_sum, Finset.sum_mul]
                  rw [Finset.sum_comm]
                  apply Finset.sum_congr rfl
                  intro x _
                  apply Finset.sum_congr rfl
                  intro y _
                  have hsym : P y x = P x y := by
                    have := congr_fun (congr_fun hH.eq x) y
                    simpa [Matrix.conjTranspose_apply] using this
                  rw [hsym]; ring
            _ = ∑ x, b i x := by simp [hOne]
        linarith
      rcases mul_eq_zero.mp hbi_sum with h1 | hsum0
      · -- Case `ev i = 1`: show `γ = 0` using `u = b i - avg (b i)`.
        have hev1 : ev i = 1 := by linarith
        by_cases hα : Nonempty α
        · let c := avg (b i : α → ℝ)
          let u : α → ℝ := fun x => b i x - c
          have hu_sum : ∑ x, u x = 0 := sum_sub_avg (b i : α → ℝ)
          have hu_P : P.mulVec u = u := by
            have heig : P.mulVec (b i : α → ℝ) = ev i • (b i : α → ℝ) :=
              hH.mulVec_eigenvectorBasis i
            ext x
            have hsub : u = (b i : α → ℝ) - c • (fun _ => (1 : ℝ)) := by
              ext y; simp [u]
            rw [hsub, Matrix.mulVec_sub, Matrix.mulVec_smul, heig, hev1, one_smul, hOne]
          have hgap_u := hGap u hu_sum
          have hrhs : ∑ x, u x * (u x - P.mulVec u x) = 0 := by simp [hu_P]
          rw [hrhs] at hgap_u
          have hu_pos : 0 < ∑ x, u x ^ 2 := by
            by_contra hle
            push Not at hle
            have hzero : ∑ x, u x ^ 2 = 0 :=
              le_antisymm hle (Finset.sum_nonneg fun x _ => sq_nonneg _)
            have hu0 : ∀ x, u x = 0 := fun x => by
              have hmem : x ∈ (Finset.univ : Finset α) := Finset.mem_univ x
              have := (Finset.sum_eq_zero_iff_of_nonneg (fun y _ => sq_nonneg (u y))).mp hzero x hmem
              exact sq_eq_zero_iff.mp this
            have hbi_const : ∀ x, b i x = c := fun x => sub_eq_zero.mp (hu0 x)
            apply hci
            rw [b.repr_apply_apply]
            simp only [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, star_trivial]
            simp_rw [hbi_const, ← Finset.sum_mul, hv, zero_mul]
          have hγ_zero : γ = 0 := by nlinarith
          linarith
        · exfalso
          apply hci
          rw [b.repr_apply_apply]
          simp only [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, star_trivial]
          exact Finset.sum_eq_zero fun x _ => (hα ⟨x⟩).elim
      · -- Case `∑ x, b i x = 0`: apply `hGap` directly to `b i`!
        have hgap_bi := hGap (b i) hsum0
        have hbi_norm : ∑ x, (b i x) ^ 2 = 1 := by
          have h := b.orthonormal.1 i
          have hsq : ‖b i‖ ^ 2 = 1 := by rw [h, one_pow]
          rw [EuclideanSpace.norm_sq_eq] at hsq
          simpa [Real.norm_eq_abs, sq_abs] using hsq
        have heig := hH.mulVec_eigenvectorBasis i
        have hrhs : ∑ x, b i x * (b i x - P.mulVec (b i) x) = 1 - ev i := by
          have : ∀ x, b i x * (b i x - P.mulVec (b i) x) = (1 - ev i) * (b i x) ^ 2 := by
            intro x
            have hx := congr_fun heig x
            simp only [Pi.smul_apply, smul_eq_mul] at hx
            rw [hx]; ring
          simp_rw [this, ← Finset.mul_sum, hbi_norm, mul_one]
        rw [hbi_norm, mul_one, hrhs] at hgap_bi
        linarith
    have hpow_le : ev i ^ (2 * t) ≤ (1 - γ) ^ (2 * t) :=
      pow_le_pow_left₀ hev_nonneg hev_le (2 * t)
    exact mul_le_mul_of_nonneg_right hpow_le (sq_nonneg _)

theorem distanceFromUniform_le_of_poincare {n q : ℕ} (hn : 0 < n)
    (G : SimpleGraph (Fin n)) [Nonempty (G.Coloring (Fin q))]
    (K : ℝ) (hKpos : 0 < K) (hK1 : 1 ≤ (n : ℝ) * K)
    (hP : ∀ f : G.Coloring (Fin q) → ℝ, var f ≤ K * totalDirichlet G f)
    (t : ℕ) (σ : G.Coloring (Fin q)) :
    PC001542.distanceFromUniform G t σ ≤
      (1 / 2 : ℝ) * Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ) *
        (1 - 1 / ((n : ℝ) * K)) ^ t := by
  let P := PC001542.heatBath (q := q) G
  let N : ℝ := (Fintype.card (G.Coloring (Fin q)) : ℝ)
  have hNpos : 0 < N := Nat.cast_pos.mpr Fintype.card_pos
  have hNne : N ≠ 0 := hNpos.ne'
  have hn_pos : (0 : ℝ) < (n : ℝ) := Nat.cast_pos.mpr hn
  let γ : ℝ := 1 / ((n : ℝ) * K)
  have hγ0 : 0 ≤ γ := by positivity
  have hγ1 : γ ≤ 1 := div_le_one_of_le₀ hK1 (by positivity)
  have hGap : ∀ f : G.Coloring (Fin q) → ℝ, ∑ x, f x = 0 →
      γ * (∑ x, f x ^ 2) ≤ ∑ x, f x * (f x - P.mulVec f x) := by
    intro f hf
    have hp := hP f
    rw [var_eq_sq_of_sum_zero f hf] at hp
    have hdir := heatBath_dirichlet_eq G hn f
    -- `hp`: `(∑ f^2) / N ≤ K * totalDirichlet G f`
    -- `hdir`: `(∑ f * (f - P f)) / N = totalDirichlet G f / n`
    have h1 : (∑ x, f x ^ 2) / N ≤ ((n : ℝ) * K) * ((∑ x, f x * (f x - P.mulVec f x)) / N) := by
      rw [hdir]
      have hn_ne : (n : ℝ) ≠ 0 := hn_pos.ne'
      calc (∑ x, f x ^ 2) / N ≤ K * totalDirichlet G f := hp
        _ = ((n : ℝ) * K) * (totalDirichlet G f / (n : ℝ)) := by field_simp
    have h2 : ∑ x, f x ^ 2 ≤ ((n : ℝ) * K) * ∑ x, f x * (f x - P.mulVec f x) := by
      have := mul_le_mul_of_nonneg_right h1 hNpos.le
      have hmul : ((n : ℝ) * K) * ((∑ x, f x * (f x - P.mulVec f x)) / N) * N =
          ((n : ℝ) * K) * ∑ x, f x * (f x - P.mulVec f x) := by field_simp
      rw [div_mul_cancel₀ _ hNne, hmul] at this
      exact this
    have hdiv := div_le_div_of_nonneg_right h2 (by positivity : (0 : ℝ) ≤ (n : ℝ) * K)
    rw [mul_div_cancel_left₀ _ (by positivity : (n : ℝ) * K ≠ 0)] at hdiv
    simpa [γ, div_eq_mul_inv, mul_comm] using hdiv
  let v : G.Coloring (Fin q) → ℝ := fun τ => (if τ = σ then 1 else 0) - 1 / N
  have hv_sum : ∑ τ, v τ = 0 := by
    simp only [v, Finset.sum_sub_distrib, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    dsimp only [N]
    field_simp
    ring
  have hv_norm : ∑ τ, v τ ^ 2 ≤ 1 := by
    have hexp : ∑ τ, v τ ^ 2 = 1 - 1 / N := by
      have hsq : ∀ τ, v τ ^ 2 = (if τ = σ then 1 else 0) - 2 / N * (if τ = σ then 1 else 0) +
          (1 / N) ^ 2 := by
        intro τ
        by_cases h : τ = σ
        · simp [v, h]; ring
        · simp [v, h]
      simp_rw [hsq]
      rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
      simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, Finset.sum_const,
        Finset.card_univ, nsmul_eq_mul]
      dsimp only [N]
      field_simp
      ring
    rw [hexp]
    have : 0 ≤ 1 / N := by positivity
    linarith
  have hPpow_symm : ∀ (k : ℕ) (x y : G.Coloring (Fin q)), (P ^ k) x y = (P ^ k) y x := by
    intro k x y
    have hH : (P ^ k).IsHermitian := (heatBath_isHermitian G).pow k
    have := congr_fun (congr_fun hH.eq y) x
    simpa [Matrix.conjTranspose_apply] using this
  have hPpow_one : ∀ k : ℕ, (P ^ k).mulVec (fun _ => 1) = fun _ => 1 := by
    intro k
    induction k with
    | zero => simp
    | succ k ih => rw [pow_succ', ← Matrix.mulVec_mulVec, ih, heatBath_mulVec_one G hn]
  have hPtv : ∀ τ, (P ^ t).mulVec v τ = (P ^ t) σ τ - PC001542.uniformMass (q := q) G := by
    intro τ
    have hv_eq : v = Pi.single σ 1 - (1 / N) • (fun _ => (1 : ℝ)) := by
      ext x
      by_cases h : x = σ <;> simp [v, h]
    rw [hv_eq, Matrix.mulVec_sub, Matrix.mulVec_smul, hPpow_one t]
    simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, mul_one, PC001542.uniformMass]
    have hsingle : (P ^ t).mulVec (Pi.single σ 1) τ = (P ^ t) σ τ := by
      rw [Matrix.mulVec, dotProduct]
      rw [Finset.sum_eq_single σ]
      · simp [hPpow_symm t τ σ]
      · intro x _ hx; simp [Pi.single_eq_of_ne hx]
      · intro h; exact (h (Finset.mem_univ σ)).elim
    rw [hsingle]
  have hL2 := norm_sq_pow_mulVec_le P (heatBath_isHermitian G) (heatBath_quad_nonneg G hn)
    (heatBath_mulVec_one G hn) γ hγ0 hγ1 hGap t v hv_sum
  have hL2' : ∑ τ, ((P ^ t).mulVec v τ) ^ 2 ≤ ((1 - γ) ^ t) ^ 2 := by
    calc ∑ τ, ((P ^ t).mulVec v τ) ^ 2
        ≤ (1 - γ) ^ (2 * t) * ∑ τ, v τ ^ 2 := hL2
      _ ≤ (1 - γ) ^ (2 * t) * 1 := by
          apply mul_le_mul_of_nonneg_left hv_norm (pow_nonneg (by linarith) _)
      _ = ((1 - γ) ^ t) ^ 2 := by rw [mul_one, mul_comm 2 t, pow_mul]
  -- Cauchy-Schwarz: `(∑ |u|)^2 ≤ N * ∑ u^2`
  have hCS : (∑ τ, |(P ^ t).mulVec v τ|) ^ 2 ≤ N * ∑ τ, ((P ^ t).mulVec v τ) ^ 2 := by
    have h := sq_sum_le_card_mul_sum_sq (s := Finset.univ)
      (f := fun τ => |(P ^ t).mulVec v τ|)
    simpa [Finset.card_univ, N, sq_abs] using h
  have hL1_sq : (∑ τ, |(P ^ t).mulVec v τ|) ^ 2 ≤ (Real.sqrt N * (1 - γ) ^ t) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt hNpos.le]
    exact hCS.trans (mul_le_mul_of_nonneg_left hL2' hNpos.le)
  have hL1 : ∑ τ, |(P ^ t).mulVec v τ| ≤ Real.sqrt N * (1 - γ) ^ t := by
    have hrhs_nonneg : 0 ≤ Real.sqrt N * (1 - γ) ^ t :=
      mul_nonneg (Real.sqrt_nonneg _) (pow_nonneg (by linarith) _)
    nlinarith [sq_nonneg (∑ τ, |(P ^ t).mulVec v τ| - Real.sqrt N * (1 - γ) ^ t)]
  unfold PC001542.distanceFromUniform
  have hsum_eq : ∑ τ, |((PC001542.heatBath G) ^ t) σ τ - PC001542.uniformMass (q := q) G| =
      ∑ τ, |(P ^ t).mulVec v τ| := by
    apply Finset.sum_congr rfl
    intro τ _
    rw [hPtv τ]
  rw [hsum_eq]
  linarith

lemma card_coloring_le {n q : ℕ} (G : SimpleGraph (Fin n)) :
    Fintype.card (G.Coloring (Fin q)) ≤ q ^ n := by
  have hinj : Function.Injective (fun σ : G.Coloring (Fin q) => (σ : Fin n → Fin q)) :=
    fun σ τ h => RelHom.ext fun v => congr_fun h v
  calc Fintype.card (G.Coloring (Fin q))
      ≤ Fintype.card (Fin n → Fin q) := Fintype.card_le_of_injective _ hinj
    _ = q ^ n := by simp

theorem glauberColoring_rapid_mixing_of_poincare (Δ q : ℕ) (_hΔ : 2 ≤ Δ) (_hq : Δ + 2 ≤ q)
    (hPoincare : ∀ n : ℕ, 0 < n → ∀ G : SimpleGraph (Fin n), G.maxDegree ≤ Δ →
      ∀ f : G.Coloring (Fin q) → ℝ,
        var f ≤ (n : ℝ) * (2 : ℝ) ^ Δ * totalDirichlet G f) :
    ∃ C k : ℕ, 0 < C ∧
      ∀ n : ℕ, 0 < n → ∀ G : SimpleGraph (Fin n), G.maxDegree ≤ Δ →
        ∀ σ : G.Coloring (Fin q),
          PC001542.distanceFromUniform G (C * n ^ k) σ ≤ (1 : ℝ) / 4 := by
  refine ⟨2 ^ Δ * (q + 1), 3, by positivity, ?_⟩
  intro n hn G hdeg σ
  have : Nonempty (G.Coloring (Fin q)) := ⟨σ⟩
  let K : ℝ := (n : ℝ) * (2 : ℝ) ^ Δ
  have hn1 : (1 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn
  have h2Δ : (1 : ℝ) ≤ (2 : ℝ) ^ Δ := one_le_pow₀ (by norm_num)
  have hKpos : 0 < K := by positivity
  have hK1 : 1 ≤ (n : ℝ) * K := by
    have : 1 ≤ (n : ℝ) * ((n : ℝ) * (2 : ℝ) ^ Δ) := by nlinarith
    exact this
  have hdist := distanceFromUniform_le_of_poincare hn G K hKpos hK1 (hPoincare n hn G hdeg)
    (2 ^ Δ * (q + 1) * n ^ 3) σ
  let γ : ℝ := 1 / ((n : ℝ) * K)
  have hγ_nonneg : 0 ≤ γ := by positivity
  have hγ_le : γ ≤ 1 := div_le_one_of_le₀ hK1 (by positivity)
  have h1mγ : (1 - γ) ^ (2 ^ Δ * (q + 1) * n ^ 3) ≤
      Real.exp (-((2 ^ Δ * (q + 1) * n ^ 3 : ℕ) : ℝ) * γ) := by
    calc (1 - γ) ^ (2 ^ Δ * (q + 1) * n ^ 3)
        ≤ (Real.exp (-γ)) ^ (2 ^ Δ * (q + 1) * n ^ 3) := by
          apply pow_le_pow_left₀ (by linarith)
          linarith [Real.add_one_le_exp (-γ)]
      _ = Real.exp (-((2 ^ Δ * (q + 1) * n ^ 3 : ℕ) : ℝ) * γ) := by
          rw [← Real.exp_nat_mul]; ring_nf
  have hexp_val : ((2 ^ Δ * (q + 1) * n ^ 3 : ℕ) : ℝ) * γ = ((q : ℝ) + 1) * (n : ℝ) := by
    simp only [γ, K, Nat.cast_mul, Nat.cast_pow, Nat.cast_ofNat, Nat.cast_add, Nat.cast_one]
    have hn0 : (n : ℝ) ≠ 0 := by positivity
    have h20 : ((2 : ℝ) ^ Δ) ≠ 0 := by positivity
    field_simp
  have hcard_le : Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ) ≤
      Real.exp (((q : ℝ) * (n : ℝ)) / 2) := by
    have h1 : (Fintype.card (G.Coloring (Fin q)) : ℝ) ≤ (q : ℝ) ^ n := by
      exact_mod_cast card_coloring_le G
    have hq_exp : (q : ℝ) ≤ Real.exp (q : ℝ) := by linarith [Real.add_one_le_exp (q : ℝ)]
    have h2 : (q : ℝ) ^ n ≤ Real.exp ((q : ℝ) * (n : ℝ)) := by
      calc (q : ℝ) ^ n ≤ (Real.exp (q : ℝ)) ^ n := pow_le_pow_left₀ (Nat.cast_nonneg q) hq_exp n
        _ = Real.exp ((n : ℝ) * (q : ℝ)) := (Real.exp_nat_mul _ _).symm
        _ = Real.exp ((q : ℝ) * (n : ℝ)) := by ring_nf
    have h3 : (Fintype.card (G.Coloring (Fin q)) : ℝ) ≤ (Real.exp (((q : ℝ) * (n : ℝ)) / 2)) ^ 2 := by
      rw [← Real.exp_nat_mul]
      convert h1.trans h2 using 2
      ring
    calc Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ)
        ≤ Real.sqrt ((Real.exp (((q : ℝ) * (n : ℝ)) / 2)) ^ 2) := Real.sqrt_le_sqrt h3
      _ = Real.exp (((q : ℝ) * (n : ℝ)) / 2) := Real.sqrt_sq (Real.exp_pos _).le
  have hprod : Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ) *
      (1 - γ) ^ (2 ^ Δ * (q + 1) * n ^ 3) ≤ Real.exp (-1) := by
    calc Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ) * (1 - γ) ^ (2 ^ Δ * (q + 1) * n ^ 3)
        ≤ Real.exp (((q : ℝ) * (n : ℝ)) / 2) *
            Real.exp (-((2 ^ Δ * (q + 1) * n ^ 3 : ℕ) : ℝ) * γ) := by
          apply mul_le_mul hcard_le h1mγ (pow_nonneg (by linarith) _) (Real.exp_pos _).le
      _ = Real.exp (((q : ℝ) * (n : ℝ)) / 2 - ((q : ℝ) + 1) * (n : ℝ)) := by
          rw [← Real.exp_add]
          congr 1
          have : -((2 ^ Δ * (q + 1) * n ^ 3 : ℕ) : ℝ) * γ = -(((q : ℝ) + 1) * (n : ℝ)) := by
            rw [neg_mul, hexp_val]
          linarith
      _ ≤ Real.exp (-1) := by
          apply Real.exp_le_exp.mpr
          have hq0 : (0 : ℝ) ≤ (q : ℝ) := Nat.cast_nonneg q
          nlinarith
  have hexp_neg1 : Real.exp (-1) ≤ (1 : ℝ) / 2 := by
    rw [Real.exp_neg, inv_eq_one_div]
    rw [div_le_div_iff₀ (Real.exp_pos 1) (by norm_num : (0 : ℝ) < 2)]
    linarith [Real.add_one_le_exp (1 : ℝ)]
  calc PC001542.distanceFromUniform G (2 ^ Δ * (q + 1) * n ^ 3) σ
      ≤ (1 / 2 : ℝ) * (Real.sqrt (Fintype.card (G.Coloring (Fin q)) : ℝ) *
          (1 - γ) ^ (2 ^ Δ * (q + 1) * n ^ 3)) := by
        simpa [mul_assoc, γ] using hdist
    _ ≤ (1 / 2 : ℝ) * Real.exp (-1) := by linarith
    _ ≤ (1 / 2 : ℝ) * ((1 : ℝ) / 2) := by linarith
    _ = (1 : ℝ) / 4 := by norm_num

end SpectralBound

end SpectralMixing
end Mod_SpectralMixing

section Mod_BooleanCube

open scoped BigOperators Classical

namespace BooleanCube

/-! ### 1. Walsh basis on `ι → Bool` -/

def sign (b : Bool) : ℝ := if b then 1 else -1

@[simp] lemma sign_true : sign true = 1 := rfl
@[simp] lemma sign_false : sign false = -1 := rfl

lemma sign_sq (b : Bool) : sign b ^ 2 = 1 := by cases b <;> norm_num
lemma sign_mul_self (b : Bool) : sign b * sign b = 1 := by cases b <;> norm_num
def flipSign (c : Bool) : ℝ := if c then -1 else 1

@[simp] lemma flipSign_false : flipSign false = 1 := rfl
@[simp] lemma flipSign_true : flipSign true = -1 := rfl

lemma flipSign_sq (c : Bool) : flipSign c ^ 2 = 1 := by cases c <;> simp
lemma sign_xor (a c : Bool) : sign (xor a c) = flipSign c * sign a := by cases a <;> cases c <;> simp
lemma sum_sign : ∑ b : Bool, sign b = 0 := by simp

def walsh {ι : Type*} (I : Finset ι) (x : ι → Bool) : ℝ :=
  ∏ i ∈ I, sign (x i)

@[simp] lemma walsh_empty {ι : Type*} (x : ι → Bool) : walsh (∅ : Finset ι) x = 1 := by
  simp [walsh]

lemma walsh_insert {ι : Type*} [DecidableEq ι] {i : ι} {I : Finset ι} (hi : i ∉ I)
    (x : ι → Bool) : walsh (insert i I) x = sign (x i) * walsh I x := by
  simp [walsh, Finset.prod_insert hi]

lemma walsh_mul {ι : Type*} [DecidableEq ι] (I J : Finset ι) (x : ι → Bool) :
    walsh I x * walsh J x = walsh (symmDiff I J) x := by
  unfold walsh
  have hI : I = (I \ J) ∪ (I ∩ J) := (Finset.sdiff_union_inter I J).symm
  have hJ : J = (J \ I) ∪ (I ∩ J) := by rw [Finset.inter_comm]; exact (Finset.sdiff_union_inter J I).symm
  have hdI : Disjoint (I \ J) (I ∩ J) := Finset.disjoint_sdiff_inter I J
  have hdJ : Disjoint (J \ I) (I ∩ J) := by rw [Finset.inter_comm]; exact Finset.disjoint_sdiff_inter J I
  have hdSD : Disjoint (I \ J) (J \ I) :=
    Finset.disjoint_left.mpr fun a ha hb => (Finset.mem_sdiff.mp ha).2 (Finset.mem_sdiff.mp hb).1
  have hSD : symmDiff I J = (I \ J) ∪ (J \ I) := by
    ext a; simp [symmDiff, Finset.mem_union, Finset.mem_sdiff]
  conv_lhs =>
    arg 1; rw [hI]
  conv_lhs =>
    arg 2; rw [hJ]
  rw [Finset.prod_union hdI, Finset.prod_union hdJ, hSD, Finset.prod_union hdSD]
  have hsq : (∏ i ∈ I ∩ J, sign (x i)) * (∏ i ∈ I ∩ J, sign (x i)) = 1 := by
    rw [← Finset.prod_mul_distrib]
    exact Finset.prod_eq_one fun i _ => sign_mul_self (x i)
  calc ((∏ i ∈ I \ J, sign (x i)) * (∏ i ∈ I ∩ J, sign (x i))) *
        ((∏ i ∈ J \ I, sign (x i)) * (∏ i ∈ I ∩ J, sign (x i)))
      = ((∏ i ∈ I \ J, sign (x i)) * (∏ i ∈ J \ I, sign (x i))) *
        ((∏ i ∈ I ∩ J, sign (x i)) * (∏ i ∈ I ∩ J, sign (x i))) := by ring
    _ = (∏ i ∈ I \ J, sign (x i)) * (∏ i ∈ J \ I, sign (x i)) := by rw [hsq, mul_one]

lemma walsh_sq {ι : Type*} [DecidableEq ι] (I : Finset ι) (x : ι → Bool) :
    walsh I x ^ 2 = 1 := by
  rw [sq, walsh_mul, symmDiff_self, Finset.bot_eq_empty, walsh_empty]

lemma walsh_xor {ι : Type*} (I : Finset ι) (x c : ι → Bool) :
    walsh I (fun i => xor (x i) (c i)) = (∏ i ∈ I, flipSign (c i)) * walsh I x := by
  unfold walsh
  simp_rw [sign_xor, Finset.prod_mul_distrib]

lemma prod_flipSign_sq {ι : Type*} (I : Finset ι) (c : ι → Bool) :
    (∏ i ∈ I, flipSign (c i)) ^ 2 = 1 := by
  rw [← Finset.prod_pow]
  exact Finset.prod_eq_one fun i _ => flipSign_sq (c i)

lemma sum_walsh {ι : Type*} [Fintype ι] [DecidableEq ι] (I : Finset ι) :
    ∑ x : ι → Bool, walsh I x = if I = ∅ then (2 : ℝ) ^ Fintype.card ι else 0 := by
  split_ifs with hI
  · subst hI
    simp [walsh]
  · obtain ⟨i₀, hi₀⟩ := Finset.nonempty_iff_ne_empty.mpr hI
    let flip : (ι → Bool) → (ι → Bool) := fun x j => if j = i₀ then !(x j) else x j
    have hinv : Function.Involutive flip := by
      intro x; ext j; by_cases hj : j = i₀ <;> simp [flip, hj]
    have hneg : ∀ x, walsh I (flip x) = -walsh I x := by
      intro x
      have hsplit : I = insert i₀ (I.erase i₀) := (Finset.insert_erase hi₀).symm
      rw [hsplit, walsh_insert (Finset.notMem_erase i₀ I), walsh_insert (Finset.notMem_erase i₀ I)]
      have hrest : walsh (I.erase i₀) (flip x) = walsh (I.erase i₀) x := by
        apply Finset.prod_congr rfl
        intro j hj
        simp [flip, Finset.ne_of_mem_erase hj]
      rw [hrest]
      have hflip : sign (flip x i₀) = -sign (x i₀) := by
        simp only [flip, ↓reduceIte]; cases x i₀ <;> norm_num
      rw [hflip]; ring
    have hsum_eq : ∑ x : ι → Bool, walsh I (flip x) = ∑ x : ι → Bool, walsh I x :=
      Fintype.sum_equiv hinv.toPerm _ _ fun _ => rfl
    have hsum_neg : ∑ x : ι → Bool, walsh I (flip x) = -∑ x : ι → Bool, walsh I x := by
      simp_rw [hneg, Finset.sum_neg_distrib]
    linarith

noncomputable def walshNorm {ι : Type*} [Fintype ι] (I : Finset ι) (x : ι → Bool) : ℝ :=
  walsh I x / Real.sqrt ((2 : ℝ) ^ Fintype.card ι)

lemma walshNorm_orthonormal {ι : Type*} [Fintype ι] [DecidableEq ι] (I J : Finset ι) :
    ∑ x : ι → Bool, walshNorm I x * walshNorm J x = if I = J then 1 else 0 := by
  have hpos : (0 : ℝ) < (2 : ℝ) ^ Fintype.card ι := by positivity
  have hne : ((2 : ℝ) ^ Fintype.card ι) ≠ 0 := hpos.ne'
  have hmul : ∀ x, walshNorm I x * walshNorm J x =
      walsh (symmDiff I J) x / (2 : ℝ) ^ Fintype.card ι := by
    intro x
    unfold walshNorm
    rw [div_mul_div_comm, walsh_mul, Real.mul_self_sqrt hpos.le]
  simp_rw [hmul, ← Finset.sum_div, sum_walsh]
  by_cases hIJ : I = J
  · subst hIJ
    simp [symmDiff_self]
  · have hsd : symmDiff I J ≠ ∅ := by
      intro h
      exact hIJ (symmDiff_eq_bot.mp (by simpa using h))
    simp [hIJ, hsd]

lemma sum_walsh_dual {ι : Type*} [Fintype ι] [DecidableEq ι] (x y : ι → Bool) :
    ∑ I : Finset ι, walshNorm I x * walshNorm I y = if x = y then 1 else 0 := by
  have hpos : (0 : ℝ) < (2 : ℝ) ^ Fintype.card ι := by positivity
  have hne : ((2 : ℝ) ^ Fintype.card ι) ≠ 0 := hpos.ne'
  have hmul : ∀ I : Finset ι, walshNorm I x * walshNorm I y =
      (∏ i ∈ I, (sign (x i) * sign (y i))) / (2 : ℝ) ^ Fintype.card ι := by
    intro I
    unfold walshNorm walsh
    rw [div_mul_div_comm, Real.mul_self_sqrt hpos.le, Finset.prod_mul_distrib]
  simp_rw [hmul, ← Finset.sum_div]
  have hprod : ∑ I : Finset ι, ∏ i ∈ I, (sign (x i) * sign (y i)) =
      ∏ i : ι, (1 + sign (x i) * sign (y i)) := by
    rw [Fintype.prod_add]
    have h1 : ∀ s : Finset ι, (∏ i ∈ s, (1 : ℝ)) * (∏ i ∈ sᶜ, sign (x i) * sign (y i)) =
        ∏ i ∈ sᶜ, sign (x i) * sign (y i) := fun s => by simp
    simp_rw [h1]
    let eCompl : Finset ι ≃ Finset ι :=
      { toFun := fun s => sᶜ
        invFun := fun s => sᶜ
        left_inv := compl_compl
        right_inv := compl_compl }
    exact Fintype.sum_equiv eCompl _ _ fun s => by simp [eCompl]
  rw [hprod]
  by_cases hxy : x = y
  · subst hxy
    have : ∀ i : ι, 1 + sign (x i) * sign (x i) = 2 := fun i => by rw [sign_mul_self]; norm_num
    simp_rw [this, Finset.prod_const, Finset.card_univ]
    simp
  · simp only [hxy, ↓reduceIte]
    have hex : ∃ i : ι, x i ≠ y i := by
      by_contra h; push Not at h; exact hxy (funext h)
    obtain ⟨i₀, hi₀⟩ := hex
    have hzero : 1 + sign (x i₀) * sign (y i₀) = 0 := by
      cases hx : x i₀ <;> cases hy : y i₀ <;> simp_all
    rw [Finset.prod_eq_zero (Finset.mem_univ i₀) hzero, zero_div]

lemma walshNorm_expansion {ι : Type*} [Fintype ι] [DecidableEq ι]
    (f : (ι → Bool) → ℝ) (x : ι → Bool) :
    f x = ∑ I : Finset ι, (∑ y, f y * walshNorm I y) * walshNorm I x := by
  simp_rw [Finset.sum_mul, mul_assoc]
  rw [Finset.sum_comm]
  have : ∀ y, ∑ I : Finset ι, f y * (walshNorm I y * walshNorm I x) =
      f y * if y = x then 1 else 0 := by
    intro y
    rw [← Finset.mul_sum, sum_walsh_dual]
  simp_rw [this]
  simp

lemma walshNorm_inner {ι : Type*} [Fintype ι] [DecidableEq ι]
    (f g : (ι → Bool) → ℝ) :
    ∑ x : ι → Bool, f x * g x =
      ∑ I : Finset ι, (∑ y, f y * walshNorm I y) * (∑ y, g y * walshNorm I y) := by
  have h1 : ∀ x : ι → Bool, f x * g x =
      ∑ I : Finset ι, (∑ y, f y * walshNorm I y) * (g x * walshNorm I x) := by
    intro x
    conv_lhs => rw [walshNorm_expansion f x]
    rw [Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro I _
    ring
  rw [Finset.sum_congr rfl (fun x _ => h1 x), Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro I _
  rw [← Finset.mul_sum]

lemma walshNorm_parseval {ι : Type*} [Fintype ι] [DecidableEq ι]
    (f : (ι → Bool) → ℝ) :
    ∑ x : ι → Bool, f x ^ 2 = ∑ I : Finset ι, (∑ y, f y * walshNorm I y) ^ 2 := by
  simpa [sq] using walshNorm_inner f f

/-! ### 2. Cube operator and currents -/

noncomputable def cubeOp {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (f : (ι → Bool) → ℝ) (x : ι → Bool) : ℝ :=
  ∑ I : Finset ι,
    if hI : I.Nonempty then ((∑ y, f y * walshNorm I y) / I.inf' hI w) * walshNorm I x else 0

noncomputable def cubeCurrent {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (f : (ι → Bool) → ℝ) (i : ι) : ℝ :=
  ∑ I : Finset ι,
    if hI : I.Nonempty then
      if i ∈ I ∧ w i = I.inf' hI w then ((∑ y, f y * walshNorm I y) / w i) ^ 2 else 0
    else 0

lemma exists_unique_min_of_injective {ι : Type*} {w : ι → ℝ} (hw : Function.Injective w)
    (I : Finset ι) (hI : I.Nonempty) :
    ∃! i, i ∈ I ∧ w i = I.inf' hI w := by
  obtain ⟨i, hi, hmin⟩ := Finset.exists_mem_eq_inf' hI w
  refine ⟨i, ⟨hi, hmin.symm⟩, ?_⟩
  intro j ⟨_, hj⟩
  exact hw (hj.trans hmin)

lemma cubeOp_walsh_coeff {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (f : (ι → Bool) → ℝ) (I : Finset ι) :
    ∑ x, cubeOp w f x * walshNorm I x =
      if hI : I.Nonempty then (∑ y, f y * walshNorm I y) / I.inf' hI w else 0 := by
  unfold cubeOp
  simp_rw [Finset.sum_mul]
  rw [Finset.sum_comm]
  have hterm : ∀ J : Finset ι,
      ∑ x, (if hJ : J.Nonempty then ((∑ y, f y * walshNorm J y) / J.inf' hJ w) * walshNorm J x else 0) *
          walshNorm I x =
        if J = I then (if hJ : J.Nonempty then (∑ y, f y * walshNorm J y) / J.inf' hJ w else 0) else 0 := by
    intro J
    by_cases hJ : J.Nonempty
    · simp only [hJ, ↓reduceDIte, mul_assoc]
      rw [← Finset.mul_sum, walshNorm_orthonormal]
      split_ifs <;> ring
    · simp [hJ]
  simp_rw [hterm]
  rw [Finset.sum_ite_eq']
  simp only [Finset.mem_univ, ↓reduceIte]

lemma cubeOp_inner {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (hw : Function.Injective w) (f : (ι → Bool) → ℝ) :
    ∑ x, f x * cubeOp w f x = ∑ i : ι, w i * cubeCurrent w f i := by
  rw [walshNorm_inner]
  simp_rw [cubeOp_walsh_coeff]
  unfold cubeCurrent
  simp_rw [Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro I _
  by_cases hI : I.Nonempty
  · simp only [hI, ↓reduceDIte]
    obtain ⟨i₀, ⟨hi₀I, hi₀w⟩, huniq⟩ := exists_unique_min_of_injective hw I hI
    rw [Finset.sum_eq_single i₀]
    · simp only [hi₀I, hi₀w, and_self, ↓reduceIte]
      by_cases hwi : w i₀ = 0
      · rw [hi₀w] at hwi; simp [hwi]
      · rw [← hi₀w]; field_simp
    · intro j _ hj
      have hnot : ¬ (j ∈ I ∧ w j = I.inf' hI w) := fun h => hj (huniq j h)
      simp [hnot]
    · intro h; exact (h (Finset.mem_univ i₀)).elim
  · simp [hI]

lemma cubeOp_norm_sq {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (hw : Function.Injective w) (f : (ι → Bool) → ℝ) :
    ∑ x, cubeOp w f x ^ 2 = ∑ i : ι, cubeCurrent w f i := by
  rw [walshNorm_parseval]
  simp_rw [cubeOp_walsh_coeff]
  unfold cubeCurrent
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro I _
  by_cases hI : I.Nonempty
  · simp only [hI, ↓reduceDIte]
    obtain ⟨i₀, ⟨hi₀I, hi₀w⟩, huniq⟩ := exists_unique_min_of_injective hw I hI
    rw [Finset.sum_eq_single i₀]
    · simp only [hi₀I, hi₀w, and_self, ↓reduceIte]
    · intro j _ hj
      have hnot : ¬ (j ∈ I ∧ w j = I.inf' hI w) := fun h => hj (huniq j h)
      simp [hnot]
    · intro h; exact (h (Finset.mem_univ i₀)).elim
  · simp [hI]

lemma cubeOp_xor_invariance {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (c : ι → Bool) (f : (ι → Bool) → ℝ) (x : ι → Bool) :
    cubeOp w (fun y => f (fun i => xor (y i) (c i))) x =
      cubeOp w f (fun i => xor (x i) (c i)) := by
  unfold cubeOp
  apply Finset.sum_congr rfl
  intro I _
  by_cases hI : I.Nonempty
  · simp only [hI, ↓reduceDIte]
    let sI := ∏ i ∈ I, flipSign (c i)
    have hcoeff : ∑ y, f (fun i => xor (y i) (c i)) * walshNorm I y =
        sI * ∑ y, f y * walshNorm I y := by
      let e : (ι → Bool) ≃ (ι → Bool) :=
        { toFun := fun y i => xor (y i) (c i)
          invFun := fun y i => xor (y i) (c i)
          left_inv := fun y => funext fun i => by dsimp; cases y i <;> cases c i <;> rfl
          right_inv := fun y => funext fun i => by dsimp; cases y i <;> cases c i <;> rfl }
      have hsum1 : ∑ y, f (fun i => xor (y i) (c i)) * walshNorm I y =
          ∑ z, f z * walshNorm I (e z) := by
        refine (Fintype.sum_equiv e (fun y => f (e y) * walshNorm I y)
          (fun z => f z * walshNorm I (e z)) (fun y => ?_))
        have : e (e y) = y := e.left_inv y
        rw [this]
      rw [hsum1, Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro z _
      unfold walshNorm
      rw [show walsh I (e z) = sI * walsh I z from walsh_xor I z c]
      ring
    have hwx : walshNorm I (fun i => xor (x i) (c i)) = sI * walshNorm I x := by
      unfold walshNorm; rw [walsh_xor]; ring
    rw [hwx]
    change (∑ y, f (fun i => xor (y i) (c i)) * walshNorm I y) / I.inf' hI w * walshNorm I x = _
    rw [hcoeff]
    ring
  · simp [hI]

lemma cubeCurrent_xor_invariance {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (c : ι → Bool) (f : (ι → Bool) → ℝ) (i : ι) :
    cubeCurrent w (fun y => f (fun j => xor (y j) (c j))) i = cubeCurrent w f i := by
  unfold cubeCurrent
  apply Finset.sum_congr rfl
  intro I _
  by_cases hI : I.Nonempty
  · simp only [hI, ↓reduceDIte]
    split_ifs
    · let sI := ∏ j ∈ I, flipSign (c j)
      have hcoeff : ∑ y, f (fun j => xor (y j) (c j)) * walshNorm I y =
          sI * ∑ y, f y * walshNorm I y := by
        let e : (ι → Bool) ≃ (ι → Bool) :=
          { toFun := fun y j => xor (y j) (c j)
            invFun := fun y j => xor (y j) (c j)
            left_inv := fun y => funext fun j => by dsimp; cases y j <;> cases c j <;> rfl
            right_inv := fun y => funext fun j => by dsimp; cases y j <;> cases c j <;> rfl }
        have hsum1 : ∑ y, f (fun j => xor (y j) (c j)) * walshNorm I y =
            ∑ z, f z * walshNorm I (e z) := by
          refine Fintype.sum_equiv e (fun y => f (e y) * walshNorm I y)
            (fun z => f z * walshNorm I (e z)) (fun y => ?_)
          have : e (e y) = y := e.left_inv y
          rw [this]
        rw [hsum1, Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro z _
        unfold walshNorm
        rw [show walsh I (e z) = sI * walsh I z from walsh_xor I z c]
        ring
      change ((∑ y, f (fun j => xor (y j) (c j)) * walshNorm I y) / w i) ^ 2 = _
      rw [hcoeff, mul_div_assoc, mul_pow, prod_flipSign_sq, one_mul]
    · rfl
  · simp [hI]

lemma cubeOp_reindex {ι₁ ι₂ : Type*} [Fintype ι₁] [DecidableEq ι₁] [Fintype ι₂] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (w : ι₂ → ℝ) (f : (ι₂ → Bool) → ℝ) (x : ι₁ → Bool) :
    cubeOp (w ∘ e) (fun y => f (y ∘ e.symm)) x = cubeOp w f (x ∘ e.symm) := by
  unfold cubeOp
  have hcard : Fintype.card ι₁ = Fintype.card ι₂ := Fintype.card_congr e
  let eFin : Finset ι₁ ≃ Finset ι₂ :=
    { toFun := fun I => I.map e.toEmbedding
      invFun := fun J => J.map e.symm.toEmbedding
      left_inv := fun I => by ext a; simp
      right_inv := fun J => by ext b; simp }
  let eFun : (ι₁ → Bool) ≃ (ι₂ → Bool) :=
    { toFun := fun y => y ∘ e.symm
      invFun := fun z => z ∘ e
      left_inv := fun y => funext fun a => by simp
      right_inv := fun z => funext fun b => by simp }
  rw [Fintype.sum_equiv eFin]
  intro I
  have hwalsh : ∀ y : ι₁ → Bool, walshNorm I y = walshNorm (eFin I) (eFun y) := by
    intro y
    unfold walshNorm walsh
    rw [hcard, show eFin I = I.map e.toEmbedding from rfl, Finset.prod_map]
    simp [eFun]
  have hne : I.Nonempty ↔ (eFin I).Nonempty := by simp [eFin]
  by_cases hI : I.Nonempty
  · have hI' : (eFin I).Nonempty := hne.mp hI
    simp only [hI, hI', ↓reduceDIte]
    have hinf : I.inf' hI (w ∘ e) = (eFin I).inf' hI' w := by simp [eFin]
    have hsum : ∑ y : ι₁ → Bool, f (y ∘ e.symm) * walshNorm I y =
        ∑ z : ι₂ → Bool, f z * walshNorm (eFin I) z := by
      rw [Fintype.sum_equiv eFun]
      intro y
      rw [hwalsh y]; rfl
    rw [hinf, hsum, hwalsh x]; rfl
  · have hI' : ¬(eFin I).Nonempty := mt hne.mpr hI
    simp [hI, hI']

lemma cubeCurrent_reindex {ι₁ ι₂ : Type*} [Fintype ι₁] [DecidableEq ι₁]
    [Fintype ι₂] [DecidableEq ι₂]
    (e : ι₁ ≃ ι₂) (w : ι₂ → ℝ) (f : (ι₂ → Bool) → ℝ) (i : ι₁) :
    cubeCurrent (w ∘ e) (fun y => f (y ∘ e.symm)) i = cubeCurrent w f (e i) := by
  unfold cubeCurrent
  have hcard : Fintype.card ι₁ = Fintype.card ι₂ := Fintype.card_congr e
  let eFin : Finset ι₁ ≃ Finset ι₂ :=
    { toFun := fun I => I.map e.toEmbedding
      invFun := fun J => J.map e.symm.toEmbedding
      left_inv := fun I => by ext a; simp
      right_inv := fun J => by ext b; simp }
  let eFun : (ι₁ → Bool) ≃ (ι₂ → Bool) :=
    { toFun := fun y => y ∘ e.symm
      invFun := fun z => z ∘ e
      left_inv := fun y => funext fun a => by simp
      right_inv := fun z => funext fun b => by simp }
  rw [Fintype.sum_equiv eFin]
  intro I
  have hwalsh : ∀ y : ι₁ → Bool, walshNorm I y = walshNorm (eFin I) (eFun y) := by
    intro y
    unfold walshNorm walsh
    rw [hcard, show eFin I = I.map e.toEmbedding from rfl, Finset.prod_map]
    simp [eFun]
  have hne : I.Nonempty ↔ (eFin I).Nonempty := by simp [eFin]
  by_cases hI : I.Nonempty
  · have hI' : (eFin I).Nonempty := hne.mp hI
    simp only [hI, hI', ↓reduceDIte]
    have hinf : I.inf' hI (w ∘ e) = (eFin I).inf' hI' w := by simp [eFin]
    have hmem : i ∈ I ↔ e i ∈ eFin I := by simp [eFin]
    have hsum : ∑ y : ι₁ → Bool, f (y ∘ e.symm) * walshNorm I y =
        ∑ z : ι₂ → Bool, f z * walshNorm (eFin I) z := by
      rw [Fintype.sum_equiv eFun]
      intro y; rw [hwalsh y]; rfl
    rw [hinf, hsum]
    simp only [Function.comp_apply, hmem]
  · have hI' : ¬(eFin I).Nonempty := mt hne.mpr hI
    simp [hI, hI']

/-! ### 3. Lemma 5.2: Restriction of orientations (freeze and merge) -/

/-- Helper: Walsh coefficient on `Option ι` split into `none ∉ I` and `none ∈ I`. -/
private lemma option_walsh_coeff_split {ι : Type*} [Fintype ι] [DecidableEq ι]
    (f : (Option ι → Bool) → ℝ) (b₀ : Bool) (J : Finset ι) :
    let J' : Finset (Option ι) := J.map ⟨some, Option.some_injective ι⟩
    let c₀ := ∑ x : Option ι → Bool, f x * walshNorm J' x
    let c₁ := ∑ x : Option ι → Bool, f x * walshNorm (insert none J') x
    ∑ y : ι → Bool, f (Option.elim' b₀ y) * walshNorm J y =
      (c₀ + sign b₀ * c₁) / Real.sqrt 2 := by
  intro J' c₀ c₁
  have hcard : Fintype.card (Option ι) = Fintype.card ι + 1 := Fintype.card_option
  have hsqrt : Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)) =
      Real.sqrt 2 * Real.sqrt ((2 : ℝ) ^ Fintype.card ι) := by
    rw [hcard, pow_succ', Real.sqrt_mul (by norm_num)]
  have hnotmem : none ∉ J' := by simp [J']
  have hsum_opt : ∀ g : (Option ι → Bool) → ℝ,
      ∑ x : Option ι → Bool, g x =
        ∑ b : Bool, ∑ y : ι → Bool, g (Option.elim' b y) := by
    intro g
    let e : (Bool × (ι → Bool)) ≃ (Option ι → Bool) :=
      { toFun := fun p => Option.elim' p.1 p.2
        invFun := fun x => (x none, fun j => x (some j))
        left_inv := fun ⟨b, y⟩ => Prod.ext rfl (funext fun _ => rfl)
        right_inv := fun x => funext fun o => by cases o <;> rfl }
    rw [← Fintype.sum_equiv e (fun p => g (e p)) g (fun _ => rfl), Fintype.sum_prod_type]
    rfl
  have hJ'_val : ∀ b y, walsh J' (Option.elim' b y) = walsh J y := by
    intro b y; simp [J', walsh]
  have hJ'1_val : ∀ b y, walsh (insert none J') (Option.elim' b y) = sign b * walsh J y := by
    intro b y; rw [walsh_insert hnotmem, hJ'_val]; rfl
  have hc0_eq : c₀ = (∑ b : Bool, ∑ y : ι → Bool, f (Option.elim' b y) * walshNorm J y) /
      Real.sqrt 2 := by
    dsimp only [c₀]
    rw [hsum_opt]
    have hterm : ∀ b y, f (Option.elim' b y) * walshNorm J' (Option.elim' b y) =
        (f (Option.elim' b y) * walshNorm J y) / Real.sqrt 2 := by
      intro b y
      unfold walshNorm
      rw [hJ'_val, hsqrt]
      ring
    simp_rw [hterm, ← Finset.sum_div]
  have hc1_eq : c₁ = (∑ b : Bool, sign b * ∑ y : ι → Bool, f (Option.elim' b y) * walshNorm J y) /
      Real.sqrt 2 := by
    dsimp only [c₁]
    rw [hsum_opt]
    have hterm : ∀ b y, f (Option.elim' b y) * walshNorm (insert none J') (Option.elim' b y) =
        (sign b * (f (Option.elim' b y) * walshNorm J y)) / Real.sqrt 2 := by
      intro b y
      unfold walshNorm
      rw [hJ'1_val, hsqrt]
      ring
    simp_rw [hterm, ← Finset.sum_div, ← Finset.mul_sum]
  rw [hc0_eq, hc1_eq]
  simp only [Fintype.sum_bool, sign_true, sign_false, one_mul, neg_one_mul]
  have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
  cases b₀
  · simp only [sign_false, neg_one_mul]
    field_simp
    ring_nf
    rw [hs2]
  · simp only [sign_true, one_mul]
    field_simp
    ring_nf
    rw [hs2]

/-- Scalar inequality for freezing a sign of mass `s` with unaffected min mass `r`. -/
private lemma freeze_scalar_ineq {s r c : ℝ} (hs : 0 < s) (hr : 0 < r) :
    c ^ 2 * (1 / min s r - 1 / r) ^ 2 ≤ if s < r then (c / s) ^ 2 else 0 := by
  by_cases hsr : s < r
  · simp only [hsr, ↓reduceIte, min_eq_left hsr.le]
    have h1 : 0 ≤ 1 / s - 1 / r := by
      have : 1 / r ≤ 1 / s := one_div_le_one_div_of_le hs hsr.le
      linarith
    have h2 : 1 / s - 1 / r ≤ 1 / s := by
      have : 0 < 1 / r := by positivity
      linarith
    have hsq : (1 / s - 1 / r) ^ 2 ≤ (1 / s) ^ 2 := by nlinarith
    have := mul_le_mul_of_nonneg_left hsq (sq_nonneg c)
    calc c ^ 2 * (1 / s - 1 / r) ^ 2 ≤ c ^ 2 * (1 / s) ^ 2 := this
      _ = (c / s) ^ 2 := by ring
  · simp only [hsr, ↓reduceIte, min_eq_right (le_of_not_gt hsr)]
    simp

/-- Lemma 5.2(i): Freezing one coordinate `none` in `Option ι` on one retained half `b₀`. -/
theorem cube_freeze_one_half {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : Option ι → ℝ) (hwpos : ∀ i, 0 < w i) (hwinj : Function.Injective w)
    (b₀ : Bool) (f : (Option ι → Bool) → ℝ) :
    let w' : ι → ℝ := fun j => w (some j)
    let f' : (ι → Bool) → ℝ := fun y => f (Option.elim' b₀ y)
    2 * ∑ y : ι → Bool, (cubeOp w f (Option.elim' b₀ y) - cubeOp w' f' y) ^ 2 ≤
      cubeCurrent w f none := by
  intro w' f'
  rw [walshNorm_parseval]
  -- Compute the `J`-th Walsh coefficient of `y ↦ cubeOp w f (Option.elim' b₀ y) - cubeOp w' f' y`.
  have hcoeff : ∀ J : Finset ι,
      let J' : Finset (Option ι) := J.map ⟨some, Option.some_injective ι⟩
      let c₁ := ∑ x : Option ι → Bool, f x * walshNorm (insert none J') x
      2 * (∑ y : ι → Bool, (cubeOp w f (Option.elim' b₀ y) - cubeOp w' f' y) * walshNorm J y) ^ 2 ≤
        if hne : (insert none J').Nonempty then
          if none ∈ insert none J' ∧ w none = (insert none J').inf' hne w then
            (c₁ / w none) ^ 2
          else 0
        else 0 := by
    intro J
    set J' : Finset (Option ι) := J.map ⟨some, Option.some_injective ι⟩
    set c₁ := ∑ x : Option ι → Bool, f x * walshNorm (insert none J') x
    have hnotmem : none ∉ J' := by simp [J']
    have hsplit_op := option_walsh_coeff_split (cubeOp w f) b₀ J
    have hsplit_f := option_walsh_coeff_split f b₀ J
    dsimp only at hsplit_op hsplit_f
    rw [show J.map ⟨some, Option.some_injective ι⟩ = J' from rfl] at hsplit_op hsplit_f
    simp only [cubeOp_walsh_coeff] at hsplit_op
    have hcoeff_sub : ∑ y, (cubeOp w f (Option.elim' b₀ y) - cubeOp w' f' y) * walshNorm J y =
        (∑ y, cubeOp w f (Option.elim' b₀ y) * walshNorm J y) -
          (∑ y, cubeOp w' f' y * walshNorm J y) := by
      simp_rw [sub_mul, Finset.sum_sub_distrib]
    rw [hcoeff_sub, hsplit_op, cubeOp_walsh_coeff]
    have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
    by_cases hJ : J.Nonempty
    · have hJ' : J'.Nonempty := by simp [J', hJ]
      have hins : (insert none J').Nonempty := Finset.insert_nonempty none J'
      have hinf_J' : J'.inf' hJ' w = J.inf' hJ w' := by simp [J', w']
      have hinf_ins : (insert none J').inf' hins w = min (w none) (J.inf' hJ w') := by
        rw [Finset.inf'_insert hJ', hinf_J']
      simp only [hJ, hJ', hins, ↓reduceDIte, hinf_J', hinf_ins, Finset.mem_insert_self, true_and]
      set r := J.inf' hJ w'
      set s := w none
      set c₀ := ∑ x : Option ι → Bool, f x * walshNorm J' x
      have hr : 0 < r := by
        obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ w'
        rw [show r = w' j from hj]; exact hwpos (some j)
      have hs : 0 < s := hwpos none
      have hf'J : ∑ y, f' y * walshNorm J y = (c₀ + sign b₀ * c₁) / Real.sqrt 2 := hsplit_f
      rw [hf'J]
      have hdiff : (c₀ / r + sign b₀ * (c₁ / min s r)) / Real.sqrt 2 -
          (c₀ + sign b₀ * c₁) / Real.sqrt 2 / r =
          sign b₀ * c₁ * (1 / min s r - 1 / r) / Real.sqrt 2 := by
        have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
        field_simp
        ring
      rw [hdiff, div_pow, hs2]
      have hsign2 : (sign b₀ * c₁ * (1 / min s r - 1 / r)) ^ 2 =
          c₁ ^ 2 * (1 / min s r - 1 / r) ^ 2 := by
        have := sign_sq b₀
        calc (sign b₀ * c₁ * (1 / min s r - 1 / r)) ^ 2
            = sign b₀ ^ 2 * (c₁ ^ 2 * (1 / min s r - 1 / r) ^ 2) := by ring
          _ = c₁ ^ 2 * (1 / min s r - 1 / r) ^ 2 := by rw [this, one_mul]
      rw [mul_div_cancel₀ _ (by norm_num : (2 : ℝ) ≠ 0), hsign2]
      have hmin_eq : (s = min s r) ↔ s < r := by
        constructor
        · intro h
          have hle : s ≤ r := by rw [h]; exact min_le_right s r
          rcases lt_or_eq_of_le hle with hlt | heq
          · exact hlt
          · obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ w'
            have : w none = w (some j) := heq.trans hj
            exact absurd (hwinj this) (by simp)
        · intro hlt; exact (min_eq_left hlt.le).symm
      simp only [hmin_eq]
      exact freeze_scalar_ineq hs hr
    · have hJempty : J = ∅ := Finset.not_nonempty_iff_eq_empty.mp hJ
      subst hJempty
      have hJ'empty : J' = ∅ := by simp [J']
      have hsing : insert (none : Option ι) J' = {none} := by simp [hJ'empty]
      have hnotJ' : ¬ J'.Nonempty := by simp [hJ'empty]
      simp only [Finset.not_nonempty_empty, hnotJ', hsing,
        Finset.singleton_nonempty, ↓reduceDIte, sub_zero,
        Finset.mem_singleton, true_and, Finset.inf'_singleton]
      have hc1_eq : ∑ y, f y * walshNorm {none} y = c₁ := by simp [c₁, hsing]
      rw [hc1_eq]
      have hzero_add : (0 + sign b₀ * (c₁ / w none)) / Real.sqrt 2 =
          sign b₀ * (c₁ / w none) / Real.sqrt 2 := by ring
      rw [hzero_add, div_pow, hs2, mul_div_cancel₀ _ (by norm_num : (2 : ℝ) ≠ 0)]
      have : (sign b₀ * (c₁ / w none)) ^ 2 = (c₁ / w none) ^ 2 := by
        rw [mul_pow, sign_sq, one_mul]
      rw [this]; simp
  rw [Finset.mul_sum]
  let emb : Finset ι ↪ Finset (Option ι) :=
    ⟨fun J => insert none (J.map ⟨some, Option.some_injective ι⟩), by
      intro J₁ J₂ h
      ext j
      have := Finset.ext_iff.mp h (some j)
      simpa using this⟩
  let g : Finset (Option ι) → ℝ := fun I =>
    if hI : I.Nonempty then
      if none ∈ I ∧ w none = I.inf' hI w then ((∑ y, f y * walshNorm I y) / w none) ^ 2 else 0
    else 0
  calc ∑ J : Finset ι, 2 * (∑ y, (cubeOp w f (Option.elim' b₀ y) - cubeOp w' f' y) * walshNorm J y) ^ 2
      ≤ ∑ J : Finset ι, g (emb J) := Finset.sum_le_sum fun J _ => hcoeff J
    _ = ∑ I ∈ Finset.univ.map emb, g I := (Finset.sum_map Finset.univ emb g).symm
    _ ≤ ∑ I : Finset (Option ι), g I := by
        apply Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
        intro I _ _
        dsimp only [g]
        split_ifs <;> positivity

/-- Scalar inequality for merging two signs of masses `s, t` with unaffected min mass `r`. -/
private lemma merge_linear_ineq {s t r b c : ℝ} (hs : 0 < s) (ht : 0 < t) (hr : 0 < r) :
    (b * (1 / min s r - 1 / min (s + t) r) + c * (1 / min t r - 1 / min (s + t) r)) ^ 2 +
      (if s + t < r then ((b + c) / (s + t)) ^ 2 else 0) ≤
      (if s < r then (b / s) ^ 2 else 0) + (if t < r then (c / t) ^ 2 else 0) := by
  set S := s + t
  have hS : 0 < S := by linarith
  set B : ℝ := if s < r then |b| / s else 0
  set C : ℝ := if t < r then |c| / t else 0
  have hB0 : 0 ≤ B := by dsimp [B]; split_ifs <;> positivity
  have hC0 : 0 ≤ C := by dsimp [C]; split_ifs <;> positivity
  have hBsq : B ^ 2 = if s < r then (b / s) ^ 2 else 0 := by
    dsimp [B]; split_ifs <;> simp [div_pow, sq_abs]
  have hCsq : C ^ 2 = if t < r then (c / t) ^ 2 else 0 := by
    dsimp [C]; split_ifs <;> simp [div_pow, sq_abs]
  have hdrop_s : |1 / min s r - 1 / min S r| ≤ if s < r then t / (s * S) else 0 := by
    by_cases hsr : s < r
    · simp only [hsr, ↓reduceIte, min_eq_left hsr.le]
      have h1 : 0 ≤ 1 / s - 1 / min S r := by
        have hmin : s ≤ min S r := le_min (by linarith) hsr.le
        have : 1 / min S r ≤ 1 / s := one_div_le_one_div_of_le hs hmin
        linarith
      rw [abs_of_nonneg h1]
      have h2 : 1 / S ≤ 1 / min S r :=
        one_div_le_one_div_of_le (lt_min hS hr) (min_le_left S r)
      have h3 : 1 / s - 1 / S = t / (s * S) := by dsimp [S]; field_simp; ring
      linarith
    · simp only [hsr, ↓reduceIte]
      have hle : r ≤ s := le_of_not_gt hsr
      rw [min_eq_right hle, min_eq_right (by linarith : r ≤ S), sub_self, abs_zero]
  have hdrop_t : |1 / min t r - 1 / min S r| ≤ if t < r then s / (t * S) else 0 := by
    by_cases htr : t < r
    · simp only [htr, ↓reduceIte, min_eq_left htr.le]
      have h1 : 0 ≤ 1 / t - 1 / min S r := by
        have hmin : t ≤ min S r := le_min (by linarith) htr.le
        have : 1 / min S r ≤ 1 / t := one_div_le_one_div_of_le ht hmin
        linarith
      rw [abs_of_nonneg h1]
      have h2 : 1 / S ≤ 1 / min S r :=
        one_div_le_one_div_of_le (lt_min hS hr) (min_le_left S r)
      have h3 : 1 / t - 1 / S = s / (t * S) := by dsimp [S]; field_simp; ring
      linarith
    · simp only [htr, ↓reduceIte]
      have hle : r ≤ t := le_of_not_gt htr
      rw [min_eq_right hle, min_eq_right (by linarith : r ≤ S), sub_self, abs_zero]
  have hterm1 : (b * (1 / min s r - 1 / min S r) + c * (1 / min t r - 1 / min S r)) ^ 2 ≤
      ((t * B + s * C) / S) ^ 2 := by
    have habs : |b * (1 / min s r - 1 / min S r) + c * (1 / min t r - 1 / min S r)| ≤
        (t * B + s * C) / S := by
      have h1 : |b| * |1 / min s r - 1 / min S r| ≤ t * B / S := by
        calc |b| * |1 / min s r - 1 / min S r|
            ≤ |b| * (if s < r then t / (s * S) else 0) :=
              mul_le_mul_of_nonneg_left hdrop_s (abs_nonneg b)
          _ = t * B / S := by dsimp [B]; split_ifs <;> ring
      have h2 : |c| * |1 / min t r - 1 / min S r| ≤ s * C / S := by
        calc |c| * |1 / min t r - 1 / min S r|
            ≤ |c| * (if t < r then s / (t * S) else 0) :=
              mul_le_mul_of_nonneg_left hdrop_t (abs_nonneg c)
          _ = s * C / S := by dsimp [C]; split_ifs <;> ring
      calc |b * (1 / min s r - 1 / min S r) + c * (1 / min t r - 1 / min S r)|
          ≤ |b * (1 / min s r - 1 / min S r)| + |c * (1 / min t r - 1 / min S r)| := abs_add_le _ _
        _ = |b| * |1 / min s r - 1 / min S r| + |c| * |1 / min t r - 1 / min S r| := by
            rw [abs_mul, abs_mul]
        _ ≤ t * B / S + s * C / S := add_le_add h1 h2
        _ = (t * B + s * C) / S := by ring
    have hnn : 0 ≤ (t * B + s * C) / S := by positivity
    rw [← sq_abs (b * _ + c * _)]
    exact pow_le_pow_left₀ (abs_nonneg _) habs 2
  have hterm2 : (if S < r then ((b + c) / S) ^ 2 else 0) ≤ ((s * B + t * C) / S) ^ 2 := by
    by_cases hSr : S < r
    · simp only [hSr, ↓reduceIte]
      have hsr : s < r := by linarith
      have htr : t < r := by linarith
      have hBval : s * B = |b| := by dsimp [B]; rw [if_pos hsr]; field_simp
      have hCval : t * C = |c| := by dsimp [C]; rw [if_pos htr]; field_simp
      have habs : |(b + c) / S| ≤ (s * B + t * C) / S := by
        rw [abs_div, abs_of_pos hS, hBval, hCval]
        exact div_le_div_of_nonneg_right (abs_add_le b c) hS.le
      rw [← sq_abs ((b + c) / S)]
      exact pow_le_pow_left₀ (abs_nonneg _) habs 2
    · simp only [hSr, ↓reduceIte]
      positivity
  have hconv : ((t * B + s * C) / S) ^ 2 + ((s * B + t * C) / S) ^ 2 ≤ B ^ 2 + C ^ 2 := by
    have hdiff : B ^ 2 + C ^ 2 - (((t * B + s * C) / S) ^ 2 + ((s * B + t * C) / S) ^ 2) =
        2 * s * t * (B - C) ^ 2 / S ^ 2 := by
      dsimp [S]; field_simp; ring
    have hnn : 0 ≤ 2 * s * t * (B - C) ^ 2 / S ^ 2 := by positivity
    linarith
  rw [← hBsq, ← hCsq]
  linarith

/-- Same scalar inequality when `r = ∞` (i.e. `J = ∅`, no unaffected coords). -/
private lemma merge_linear_ineq_empty {s t b c : ℝ} (hs : 0 < s) (ht : 0 < t) :
    (b * (1 / s - 1 / (s + t)) + c * (1 / t - 1 / (s + t))) ^ 2 + ((b + c) / (s + t)) ^ 2 ≤
      (b / s) ^ 2 + (c / t) ^ 2 := by
  have hdiff : (b / s) ^ 2 + (c / t) ^ 2 -
      ((b * (1 / s - 1 / (s + t)) + c * (1 / t - 1 / (s + t))) ^ 2 + ((b + c) / (s + t)) ^ 2) =
      2 * (t * b - s * c) ^ 2 / (s * t * (s + t) ^ 2) := by
    have hS : s + t ≠ 0 := by linarith
    field_simp; ring
  have hnn : 0 ≤ 2 * (t * b - s * c) ^ 2 / (s * t * (s + t) ^ 2) := by positivity
  linarith

/-- Lemma 5.2(ii): Merging `Sum.inl false` and `Sum.inl true` in `Bool ⊕ ι` into `none`
in `Option ι` with mass `w (inl false) + w (inl true)`. -/
theorem cube_merge_two {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : Bool ⊕ ι → ℝ) (hwpos : ∀ i, 0 < w i) (hwinj : Function.Injective w)
    (flip : Bool) (f : (Bool ⊕ ι → Bool) → ℝ) :
    let emb : (Option ι → Bool) → (Bool ⊕ ι → Bool) :=
      fun y => Sum.elim (fun b => if b then xor (y none) flip else y none) (fun j => y (some j))
    let f' : (Option ι → Bool) → ℝ := fun y => f (emb y)
    let w' : Option ι → ℝ :=
      Option.elim' (w (Sum.inl false) + w (Sum.inl true)) (fun j => w (Sum.inr j))
    Function.Injective w' →
    2 * ∑ y : Option ι → Bool, (cubeOp w f (emb y) - cubeOp w' f' y) ^ 2 +
      2 * cubeCurrent w' f' none ≤
      cubeCurrent w f (Sum.inl false) + cubeCurrent w f (Sum.inl true) := by
  -- First reduce `flip = true` to `flip = false` using `cubeOp_xor_invariance` and `cubeCurrent_xor_invariance`!
  intro emb f' w' hw'inj
  let cflip : Bool ⊕ ι → Bool := Sum.elim (fun b => if b then flip else false) (fun _ => false)
  let ftilde : (Bool ⊕ ι → Bool) → ℝ := fun x => f (fun i => xor (x i) (cflip i))
  let emb0 : (Option ι → Bool) → (Bool ⊕ ι → Bool) :=
    fun y => Sum.elim (fun _ => y none) (fun j => y (some j))
  have hemb_eq : ∀ y, emb y = fun i => xor (emb0 y i) (cflip i) := by
    intro y; ext i
    cases i with
    | inl b => dsimp [emb, emb0, cflip]; cases b <;> cases y none <;> cases flip <;> rfl
    | inr j => dsimp [emb, emb0, cflip]; cases y (some j) <;> rfl
  have hf'_eq : f' = fun y => ftilde (emb0 y) := by
    ext y; simp [f', ftilde, hemb_eq]
  have hop_eq : ∀ y, cubeOp w f (emb y) = cubeOp w ftilde (emb0 y) := by
    intro y; rw [hemb_eq y, ← cubeOp_xor_invariance]
  have hcur0 : cubeCurrent w f (Sum.inl false) = cubeCurrent w ftilde (Sum.inl false) :=
    (cubeCurrent_xor_invariance w cflip f (Sum.inl false)).symm
  have hcur1 : cubeCurrent w f (Sum.inl true) = cubeCurrent w ftilde (Sum.inl true) :=
    (cubeCurrent_xor_invariance w cflip f (Sum.inl true)).symm
  simp_rw [hop_eq, hf'_eq, hcur0, hcur1]
  suffices hmain : ∀ g : (Bool ⊕ ι → Bool) → ℝ,
      2 * ∑ y : Option ι → Bool, (cubeOp w g (emb0 y) - cubeOp w' (fun z => g (emb0 z)) y) ^ 2 +
        2 * cubeCurrent w' (fun z => g (emb0 z)) none ≤
        cubeCurrent w g (Sum.inl false) + cubeCurrent w g (Sum.inl true) by
    exact hmain ftilde
  intro f
  let f' : (Option ι → Bool) → ℝ := fun y => f (emb0 y)
  -- Express LHS as a sum over `J : Finset ι` via Parseval on `Option ι → Bool`,
  -- pairing `J_opt = J.map some` (constant in `none`) and `insert none J_opt` (linear in `none`).
  rw [walshNorm_parseval]
  -- Helper to split `Option ι` Walsh sums into `none ∉ K` and `none ∈ K`.
  have hsum_opt_finset : ∀ g : Finset (Option ι) → ℝ,
      ∑ K : Finset (Option ι), g K =
        ∑ J : Finset ι, (g (J.map ⟨some, Option.some_injective ι⟩) +
          g (insert none (J.map ⟨some, Option.some_injective ι⟩))) := by
    intro g
    let e : (Bool × Finset ι) ≃ Finset (Option ι) :=
      { toFun := fun p => if p.1 then insert none (p.2.map ⟨some, Option.some_injective ι⟩)
            else p.2.map ⟨some, Option.some_injective ι⟩
        invFun := fun K => (none ∈ K, K.preimage some (Option.some_injective ι).injOn)
        left_inv := fun ⟨b, J⟩ => by
          cases b
          · ext
            · simp
            · simp
          · ext
            · simp
            · simp
        right_inv := fun K => by
          by_cases h : none ∈ K
          · simp only [h, ↓reduceIte]
            ext o; cases o <;> simp [h]
          · simp only [h, ↓reduceIte]
            ext o; cases o <;> simp [h] }
    rw [← Fintype.sum_equiv e _ _ (fun _ => rfl), Fintype.sum_prod_type, Fintype.sum_bool,
      ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro J _; dsimp [e]; ring
  -- Helper: Walsh coefficients of `y ↦ h (emb0 y)` on `Option ι` in terms of `Bool ⊕ ι` Walsh coeffs!
  have hcoeff_emb0 : ∀ (h : (Bool ⊕ ι → Bool) → ℝ) (J : Finset ι),
      let J_in : Finset (Bool ⊕ ι) := J.map ⟨Sum.inr, Sum.inr_injective⟩
      let J_opt : Finset (Option ι) := J.map ⟨some, Option.some_injective ι⟩
      let a := ∑ x, h x * walshNorm J_in x
      let b := ∑ x, h x * walshNorm (insert (Sum.inl false) J_in) x
      let c := ∑ x, h x * walshNorm (insert (Sum.inl true) J_in) x
      let d := ∑ x, h x * walshNorm (insert (Sum.inl false) (insert (Sum.inl true) J_in)) x
      (∑ y : Option ι → Bool, h (emb0 y) * walshNorm J_opt y = (a + d) / Real.sqrt 2) ∧
      (∑ y : Option ι → Bool, h (emb0 y) * walshNorm (insert none J_opt) y =
        (b + c) / Real.sqrt 2) := by
    intro h J J_in J_opt a b c d
    have hcard_sum : Fintype.card (Bool ⊕ ι) = Fintype.card (Option ι) + 1 := by
      simp [Fintype.card_sum, Fintype.card_option]; ring
    have hsqrt : Real.sqrt ((2 : ℝ) ^ Fintype.card (Bool ⊕ ι)) =
        Real.sqrt 2 * Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)) := by
      rw [hcard_sum, pow_succ', Real.sqrt_mul (by norm_num)]
    let eB : (Bool × Bool × (ι → Bool)) ≃ (Bool ⊕ ι → Bool) :=
      { toFun := fun ⟨b₁, b₂, z⟩ => Sum.elim (fun b => if b then b₂ else b₁) z
        invFun := fun x => (x (Sum.inl false), x (Sum.inl true), fun j => x (Sum.inr j))
        left_inv := fun ⟨b₁, b₂, z⟩ => Prod.ext rfl (Prod.ext rfl (funext fun _ => rfl))
        right_inv := fun x => funext fun i => by cases i with | inl b => cases b <;> rfl | inr j => rfl }
    have hsum_x : ∀ g : (Bool ⊕ ι → Bool) → ℝ,
        ∑ x : Bool ⊕ ι → Bool, g x =
          ∑ b₁ : Bool, ∑ b₂ : Bool, ∑ z : ι → Bool, g (eB (b₁, b₂, z)) := by
      intro g
      rw [← Fintype.sum_equiv eB (fun p => g (eB p)) g (fun _ => rfl), Fintype.sum_prod_type]
      simp_rw [Fintype.sum_prod_type]
    have hsum_y : ∀ g : (Option ι → Bool) → ℝ,
        ∑ y : Option ι → Bool, g y = ∑ b₀ : Bool, ∑ z : ι → Bool, g (Option.elim' b₀ z) := by
      intro g
      let eO : (Bool × (ι → Bool)) ≃ (Option ι → Bool) :=
        { toFun := fun ⟨b₀, z⟩ => Option.elim' b₀ z
          invFun := fun y => (y none, fun j => y (some j))
          left_inv := fun ⟨_, _⟩ => Prod.ext rfl (funext fun _ => rfl)
          right_inv := fun y => funext fun o => by cases o <;> rfl }
      rw [← Fintype.sum_equiv eO (fun p => g (eO p)) g (fun _ => rfl), Fintype.sum_prod_type]
      rfl
    have hnm0 : Sum.inl false ∉ J_in := by simp [J_in]
    have hnm1 : Sum.inl true ∉ J_in := by simp [J_in]
    have hnm01 : Sum.inl false ∉ insert (Sum.inl true) J_in := by simp [J_in]
    have hnm_opt : none ∉ J_opt := by simp [J_opt]
    have hw_in : ∀ b₁ b₂ z, walsh J_in (eB (b₁, b₂, z)) = walsh J z := fun _ _ _ => by
      simp [J_in, walsh, eB]
    have hw_opt : ∀ b₀ z, walsh J_opt (Option.elim' b₀ z) = walsh J z := fun _ _ => by
      simp [J_opt, walsh]
    let S : Bool → Bool → ℝ := fun b₁ b₂ =>
      ∑ z : ι → Bool, h (eB (b₁, b₂, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι))
    have ha_eq : a = (S false false + S false true + S true false + S true true) / Real.sqrt 2 := by
      dsimp only [a]; rw [hsum_x]
      have hinner : ∀ b₁ b₂, ∑ z : ι → Bool, h (eB (b₁, b₂, z)) * walshNorm J_in (eB (b₁, b₂, z)) =
          S b₁ b₂ / Real.sqrt 2 := by
        intro b₁ b₂
        rw [Finset.sum_div]
        apply Finset.sum_congr rfl
        intro z _; unfold walshNorm; rw [hw_in, hsqrt]; ring
      simp_rw [hinner, Fintype.sum_bool]
      ring
    have hb_eq : b = (-S false false - S false true + S true false + S true true) / Real.sqrt 2 := by
      dsimp only [b]; rw [hsum_x]
      have : ∀ b₁ b₂ z, h (eB (b₁, b₂, z)) * walshNorm (insert (Sum.inl false) J_in) (eB (b₁, b₂, z)) =
          (sign b₁ * (h (eB (b₁, b₂, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)))) / Real.sqrt 2 := by
        intro b₁ b₂ z; unfold walshNorm; rw [walsh_insert hnm0, hw_in, hsqrt]; simp [eB]; ring
      simp_rw [this, ← Finset.sum_div, ← Finset.mul_sum]
      simp only [Fintype.sum_bool, sign_true, sign_false, S]; ring
    have hc_eq : c = (-S false false + S false true - S true false + S true true) / Real.sqrt 2 := by
      dsimp only [c]; rw [hsum_x]
      have : ∀ b₁ b₂ z, h (eB (b₁, b₂, z)) * walshNorm (insert (Sum.inl true) J_in) (eB (b₁, b₂, z)) =
          (sign b₂ * (h (eB (b₁, b₂, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)))) / Real.sqrt 2 := by
        intro b₁ b₂ z; unfold walshNorm; rw [walsh_insert hnm1, hw_in, hsqrt]; simp [eB]; ring
      simp_rw [this, ← Finset.sum_div, ← Finset.mul_sum]
      simp only [Fintype.sum_bool, sign_true, sign_false, S]; ring
    have hd_eq : d = (S false false - S false true - S true false + S true true) / Real.sqrt 2 := by
      dsimp only [d]; rw [hsum_x]
      have : ∀ b₁ b₂ z, h (eB (b₁, b₂, z)) *
          walshNorm (insert (Sum.inl false) (insert (Sum.inl true) J_in)) (eB (b₁, b₂, z)) =
          (sign b₁ * sign b₂ * (h (eB (b₁, b₂, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)))) / Real.sqrt 2 := by
        intro b₁ b₂ z; unfold walshNorm
        rw [walsh_insert hnm01, walsh_insert hnm1, hw_in, hsqrt]; simp [eB]; ring
      simp_rw [this, ← Finset.sum_div, ← Finset.mul_sum]
      simp only [Fintype.sum_bool, sign_true, sign_false, S]; ring
    have hemb_eB : ∀ b₀ z, emb0 (Option.elim' b₀ z) = eB (b₀, b₀, z) := by
      intro b₀ z; ext i; cases i with | inl b => cases b <;> rfl | inr j => rfl
    have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
    have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
    constructor
    · rw [hsum_y, ha_eq, hd_eq]
      have : ∀ b₀ z, h (emb0 (Option.elim' b₀ z)) * walshNorm J_opt (Option.elim' b₀ z) =
          h (eB (b₀, b₀, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι)) := by
        intro b₀ z; rw [hemb_eB]; unfold walshNorm; rw [hw_opt]; ring
      simp_rw [this]
      change ∑ b₀ : Bool, S b₀ b₀ = _
      simp only [Fintype.sum_bool]
      field_simp; ring_nf; rw [hs2]
    · rw [hsum_y, hb_eq, hc_eq]
      have : ∀ b₀ z, h (emb0 (Option.elim' b₀ z)) * walshNorm (insert none J_opt) (Option.elim' b₀ z) =
          sign b₀ * (h (eB (b₀, b₀, z)) * walsh J z / Real.sqrt ((2 : ℝ) ^ Fintype.card (Option ι))) := by
        intro b₀ z; rw [hemb_eB]; unfold walshNorm; rw [walsh_insert hnm_opt, hw_opt]; simp; ring
      simp_rw [this, ← Finset.mul_sum]
      change ∑ b₀ : Bool, sign b₀ * S b₀ b₀ = _
      simp only [Fintype.sum_bool, sign_true, sign_false]
      field_simp; ring_nf; rw [hs2]
  -- Now prove the per-`J` inequality!
  rw [hsum_opt_finset]
  unfold cubeCurrent
  rw [hsum_opt_finset]
  -- Rewrite the RHS sum over `K : Finset (Bool ⊕ ι)` grouped by `J : Finset ι`!
  have hsum_sum_finset : ∀ g : Finset (Bool ⊕ ι) → ℝ,
      ∑ K : Finset (Bool ⊕ ι), g K =
        ∑ J : Finset ι,
          let J_in : Finset (Bool ⊕ ι) := J.map ⟨Sum.inr, Sum.inr_injective⟩
          g J_in + g (insert (Sum.inl false) J_in) + g (insert (Sum.inl true) J_in) +
            g (insert (Sum.inl false) (insert (Sum.inl true) J_in)) := by
    intro g
    let e : (Bool × Bool × Finset ι) ≃ Finset (Bool ⊕ ι) :=
      { toFun := fun ⟨b₀, b₁, J⟩ =>
          let J_in := J.map ⟨Sum.inr, Sum.inr_injective⟩
          let K₁ := if b₁ then insert (Sum.inl true) J_in else J_in
          if b₀ then insert (Sum.inl false) K₁ else K₁
        invFun := fun K =>
          (Sum.inl false ∈ K, Sum.inl true ∈ K, K.preimage Sum.inr Sum.inr_injective.injOn)
        left_inv := fun ⟨b₀, b₁, J⟩ => by
          cases b₀ <;> cases b₁ <;> ext <;> simp
        right_inv := fun K => by
          by_cases h0 : Sum.inl false ∈ K <;> by_cases h1 : Sum.inl true ∈ K <;>
          · simp only [h0, h1, ↓reduceIte]
            ext i; cases i with
            | inl b => cases b <;> simp [h0, h1]
            | inr j => simp }
    rw [← Fintype.sum_equiv e (fun p => g (e p)) g (fun _ => rfl), Fintype.sum_prod_type]
    simp_rw [Fintype.sum_prod_type, Fintype.sum_bool]
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro J _; dsimp [e]; ring
  rw [hsum_sum_finset, hsum_sum_finset, Finset.mul_sum, Finset.mul_sum,
    ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro J _
  -- Fix `J : Finset ι`; compare the 4 terms on RHS with the 2+2 terms on LHS!
  set J_in : Finset (Bool ⊕ ι) := J.map ⟨Sum.inr, Sum.inr_injective⟩
  set J_opt : Finset (Option ι) := J.map ⟨some, Option.some_injective ι⟩
  set s := w (Sum.inl false)
  set t := w (Sum.inl true)
  set S := s + t
  have hs : 0 < s := hwpos (Sum.inl false)
  have ht : 0 < t := hwpos (Sum.inl true)
  have hS : 0 < S := by linarith
  have hst_ne : s ≠ t := fun h => absurd (hwinj h) (by simp)
  have hnotmem_opt : none ∉ J_opt := by simp [J_opt]
  have hnotmem_in0 : Sum.inl false ∉ J_in := by simp [J_in]
  have hnotmem_in1 : Sum.inl true ∉ J_in := by simp [J_in]
  have hnotmem_in01 : Sum.inl false ∉ insert (Sum.inl true) J_in := by simp [J_in]
  set a := ∑ x, f x * walshNorm J_in x
  set b := ∑ x, f x * walshNorm (insert (Sum.inl false) J_in) x
  set c := ∑ x, f x * walshNorm (insert (Sum.inl true) J_in) x
  set d := ∑ x, f x * walshNorm (insert (Sum.inl false) (insert (Sum.inl true) J_in)) x
  obtain ⟨hop0, hop1⟩ := hcoeff_emb0 (cubeOp w f) J
  obtain ⟨hf'0, hf'1⟩ := hcoeff_emb0 f J
  rw [show J.map ⟨Sum.inr, Sum.inr_injective⟩ = J_in from rfl,
    show J.map ⟨some, Option.some_injective ι⟩ = J_opt from rfl] at hop0 hop1 hf'0 hf'1
  simp only [cubeOp_walsh_coeff] at hop0 hop1
  have hsub0 : ∑ y, (cubeOp w f (emb0 y) - cubeOp w' f' y) * walshNorm J_opt y =
      (∑ y, cubeOp w f (emb0 y) * walshNorm J_opt y) - (∑ y, cubeOp w' f' y * walshNorm J_opt y) := by
    simp_rw [sub_mul, Finset.sum_sub_distrib]
  have hsub1 : ∑ y, (cubeOp w f (emb0 y) - cubeOp w' f' y) * walshNorm (insert none J_opt) y =
      (∑ y, cubeOp w f (emb0 y) * walshNorm (insert none J_opt) y) -
        (∑ y, cubeOp w' f' y * walshNorm (insert none J_opt) y) := by
    simp_rw [sub_mul, Finset.sum_sub_distrib]
  rw [hsub0, hsub1, hop0, hop1, cubeOp_walsh_coeff, cubeOp_walsh_coeff]
  have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
  by_cases hJ : J.Nonempty
  · have hJ_in : J_in.Nonempty := by simp [J_in, hJ]
    have hJ_opt : J_opt.Nonempty := by simp [J_opt, hJ]
    have hK0 : (insert (Sum.inl false) J_in).Nonempty := Finset.insert_nonempty _ _
    have hK1 : (insert (Sum.inl true) J_in).Nonempty := Finset.insert_nonempty _ _
    have hK01 : (insert (Sum.inl false) (insert (Sum.inl true) J_in)).Nonempty :=
      Finset.insert_nonempty _ _
    have hKopt : (insert none J_opt).Nonempty := Finset.insert_nonempty _ _
    set r := J.inf' hJ (fun j => w (Sum.inr j))
    have hr : 0 < r := by
      obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ (fun j => w (Sum.inr j))
      rw [show r = w (Sum.inr j) from hj]; exact hwpos (Sum.inr j)
    have hinf_in : J_in.inf' hJ_in w = r := by
      simp only [J_in, Finset.inf'_map]; rfl
    have hinf_opt : J_opt.inf' hJ_opt w' = r := by
      simp only [J_opt, w', Finset.inf'_map]; rfl
    have hinf_K0 : (insert (Sum.inl false) J_in).inf' hK0 w = min s r := by
      rw [Finset.inf'_insert hJ_in, hinf_in]
    have hinf_K1 : (insert (Sum.inl true) J_in).inf' hK1 w = min t r := by
      rw [Finset.inf'_insert hJ_in, hinf_in]
    have hinf_K01 : (insert (Sum.inl false) (insert (Sum.inl true) J_in)).inf' hK01 w =
        min (min s t) r := by
      rw [Finset.inf'_insert hK1, hinf_K1, min_assoc]
    have hinf_Kopt : (insert none J_opt).inf' hKopt w' = min S r := by
      rw [Finset.inf'_insert hJ_opt, hinf_opt]; rfl
    have hnot_in1_0 : Sum.inl true ∉ insert (Sum.inl false) J_in := by simp [J_in]
    have hnot_in0_1 : Sum.inl false ∉ insert (Sum.inl true) J_in := by simp [J_in]
    have hmem_in0_01 : Sum.inl false ∈ insert (Sum.inl false) (insert (Sum.inl true) J_in) := by simp
    have hmem_in1_01 : Sum.inl true ∈ insert (Sum.inl false) (insert (Sum.inl true) J_in) := by simp
    rw [hf'0, hf'1]
    simp only [hJ_in, hJ_opt, hK0, hK1, hK01, hKopt, ↓reduceDIte, hinf_in, hinf_opt,
      hinf_K0, hinf_K1, hinf_K01, hinf_Kopt, hnotmem_opt, hnotmem_in0, hnotmem_in1,
      hnot_in1_0, hnot_in0_1, hmem_in0_01, hmem_in1_01,
      Finset.mem_insert_self, true_and, false_and, ↓reduceIte, zero_add, add_zero]
    change 2 * (((a / r + d / min (min s t) r) / Real.sqrt 2 - (a + d) / Real.sqrt 2 / r) ^ 2 +
        ((b / min s r + c / min t r) / Real.sqrt 2 - (b + c) / Real.sqrt 2 / min S r) ^ 2) +
      2 * (if w' none = min S r then ((b + c) / Real.sqrt 2 / w' none) ^ 2 else 0) ≤
      ((if s = min s r then (b / s) ^ 2 else 0) +
        if s = min (min s t) r then (d / s) ^ 2 else 0) +
      ((if t = min t r then (c / t) ^ 2 else 0) +
        if t = min (min s t) r then (d / t) ^ 2 else 0)
    have hdiff0 : (a / r + d / min (min s t) r) / Real.sqrt 2 - (a + d) / Real.sqrt 2 / r =
        d * (1 / min (min s t) r - 1 / r) / Real.sqrt 2 := by
      field_simp; ring
    have hdiff1 : (b / min s r + c / min t r) / Real.sqrt 2 - (b + c) / Real.sqrt 2 / min S r =
        (b * (1 / min s r - 1 / min S r) + c * (1 / min t r - 1 / min S r)) / Real.sqrt 2 := by
      field_simp; ring
    rw [hdiff0, hdiff1]
    have hmul2_div : ∀ x : ℝ, 2 * (x / Real.sqrt 2) ^ 2 = x ^ 2 := fun x => by
      rw [div_pow, hs2]; ring
    have hcur_opt : 2 * (if w' none = min S r then (((b + c) / Real.sqrt 2) / w' none) ^ 2 else 0) =
        if S < r then ((b + c) / S) ^ 2 else 0 := by
      have hSr_iff : (w' none = min S r) ↔ S < r := by
        change S = min S r ↔ S < r
        constructor
        · intro h
          have hle : S ≤ r := by rw [h]; exact min_le_right S r
          rcases lt_or_eq_of_le hle with hlt | heq
          · exact hlt
          · obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ (fun j => w (Sum.inr j))
            have : w' none = w' (some j) := heq.trans hj
            exact absurd (hw'inj this) (by simp)
        · intro hlt; exact (min_eq_left hlt.le).symm
      simp only [hSr_iff]
      split_ifs
      · change 2 * ((b + c) / Real.sqrt 2 / S) ^ 2 = ((b + c) / S) ^ 2
        rw [div_pow, div_pow, hs2]; field_simp
      · ring
    have hs_iff : (s = min s r) ↔ s < r := by
      constructor
      · intro h
        have hle : s ≤ r := by rw [h]; exact min_le_right s r
        rcases lt_or_eq_of_le hle with hlt | heq
        · exact hlt
        · obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ (fun j => w (Sum.inr j))
          have : w (Sum.inl false) = w (Sum.inr j) := heq.trans hj
          exact absurd (hwinj this) (by simp)
      · intro hlt; exact (min_eq_left hlt.le).symm
    have ht_iff : (t = min t r) ↔ t < r := by
      constructor
      · intro h
        have hle : t ≤ r := by rw [h]; exact min_le_right t r
        rcases lt_or_eq_of_le hle with hlt | heq
        · exact hlt
        · obtain ⟨j, _, hj⟩ := Finset.exists_mem_eq_inf' hJ (fun j => w (Sum.inr j))
          have : w (Sum.inl true) = w (Sum.inr j) := heq.trans hj
          exact absurd (hwinj this) (by simp)
      · intro hlt; exact (min_eq_left hlt.le).symm
    have h01_eq : (if s = min (min s t) r then (d / s) ^ 2 else 0) +
        (if t = min (min s t) r then (d / t) ^ 2 else 0) =
        if min s t < r then (d / min s t) ^ 2 else 0 := by
      rcases lt_or_gt_of_ne hst_ne with hst | hts
      · have hmin : min s t = s := min_eq_left hst.le
        rw [hmin]
        have hnot_t : t ≠ min s r := fun h => by
          have : t ≤ s := h ▸ min_le_left s r; linarith
        simp only [hnot_t, ↓reduceIte, add_zero, hs_iff]
      · have hmin : min s t = t := min_eq_right hts.le
        rw [hmin]
        have hnot_s : s ≠ min t r := fun h => by
          have : s ≤ t := h ▸ min_le_left t r; linarith
        simp only [hnot_s, ↓reduceIte, zero_add, ht_iff]
    rw [mul_add, hmul2_div, hmul2_div, hcur_opt]
    simp only [hs_iff, ht_iff]
    have hquad := freeze_scalar_ineq (lt_min hs ht) hr (c := d)
    have hlin := merge_linear_ineq hs ht hr (b := b) (c := c)
    linarith [h01_eq]
  · -- Case `J = ∅`!
    have hJempty : J = ∅ := Finset.not_nonempty_iff_eq_empty.mp hJ
    subst hJempty
    have hJ_in : J_in = ∅ := by simp [J_in]
    have hJ_opt : J_opt = ∅ := by simp [J_opt]
    rw [hf'1]
    have hnot_in : ¬ J_in.Nonempty := by simp [hJ_in]
    have hnot_opt : ¬ J_opt.Nonempty := by simp [hJ_opt]
    have hK0 : (insert (Sum.inl false) J_in).Nonempty := Finset.insert_nonempty _ _
    have hK1 : (insert (Sum.inl true) J_in).Nonempty := Finset.insert_nonempty _ _
    have hK01 : (insert (Sum.inl false) (insert (Sum.inl true) J_in)).Nonempty :=
      Finset.insert_nonempty _ _
    have hKopt : (insert none J_opt).Nonempty := Finset.insert_nonempty _ _
    have hinf_K0 : (insert (Sum.inl false) J_in).inf' hK0 w = s := by simp [hJ_in, s]
    have hinf_K1 : (insert (Sum.inl true) J_in).inf' hK1 w = t := by simp [hJ_in, t]
    have hinf_K01 : (insert (Sum.inl false) (insert (Sum.inl true) J_in)).inf' hK01 w = min s t := by
      rw [Finset.inf'_insert hK1, hinf_K1]
    have hinf_Kopt : (insert none J_opt).inf' hKopt w' = w' none := by simp [hJ_opt]
    have hnot_in1_0 : Sum.inl true ∉ insert (Sum.inl false) J_in := by simp [J_in]
    have hnot_in0_1 : Sum.inl false ∉ insert (Sum.inl true) J_in := by simp [J_in]
    have hmem_in0_01 : Sum.inl false ∈ insert (Sum.inl false) (insert (Sum.inl true) J_in) := by simp
    have hmem_in1_01 : Sum.inl true ∈ insert (Sum.inl false) (insert (Sum.inl true) J_in) := by simp
    simp only [hnot_in, hnot_opt, hK0, hK1, hK01, hKopt, ↓reduceDIte,
      hinf_K0, hinf_K1, hinf_K01, hinf_Kopt, hnot_in1_0, hnot_in0_1, hmem_in0_01, hmem_in1_01,
      Finset.mem_insert_self, hnotmem_opt, hnotmem_in0, hnotmem_in1,
      true_and, false_and, ↓reduceIte, zero_add, sub_zero, add_zero]
    change 2 * ((d / min s t / Real.sqrt 2) ^ 2 +
        ((b / s + c / t) / Real.sqrt 2 - (b + c) / Real.sqrt 2 / w' none) ^ 2) +
      2 * ((b + c) / Real.sqrt 2 / w' none) ^ 2 ≤
      ((b / s) ^ 2 + if s = min s t then (d / s) ^ 2 else 0) +
      ((c / t) ^ 2 + if t = min s t then (d / t) ^ 2 else 0)
    have hdiff1 : (b / s + c / t) / Real.sqrt 2 - (b + c) / Real.sqrt 2 / w' none =
        (b * (1 / s - 1 / S) + c * (1 / t - 1 / S)) / Real.sqrt 2 := by
      change (b / s + c / t) / Real.sqrt 2 - (b + c) / Real.sqrt 2 / S = _
      field_simp; ring
    rw [hdiff1]
    have hmul2_div : ∀ x : ℝ, 2 * (x / Real.sqrt 2) ^ 2 = x ^ 2 := fun x => by
      rw [div_pow, hs2]; ring
    have hcur_opt : 2 * (((b + c) / Real.sqrt 2) / w' none) ^ 2 = ((b + c) / S) ^ 2 := by
      change 2 * ((b + c) / Real.sqrt 2 / S) ^ 2 = ((b + c) / S) ^ 2
      rw [div_pow, div_pow, hs2]; field_simp
    have h01_eq : (if s = min s t then (d / s) ^ 2 else 0) +
        (if t = min s t then (d / t) ^ 2 else 0) = (d / min s t) ^ 2 := by
      rcases lt_or_gt_of_ne hst_ne with hst | hts
      · rw [min_eq_left hst.le, if_pos rfl, if_neg hst.ne', add_zero]
      · rw [min_eq_right hts.le, if_neg hts.ne', if_pos rfl, zero_add]
    rw [mul_add, hmul2_div, hmul2_div, hcur_opt]
    have hlin := merge_linear_ineq_empty hs ht (b := b) (c := c)
    linarith [h01_eq]

/-! ### 4. Disjoint pairs PSD on product of two Boolean cubes -/

theorem product_walsh_diag_inner_nonneg
    {ι₁ ι₂ : Type*} [Fintype ι₁] [DecidableEq ι₁] [Fintype ι₂] [DecidableEq ι₂]
    (lam₁ : Finset ι₁ → ℝ) (h1 : ∀ I, 0 ≤ lam₁ I)
    (lam₂ : Finset ι₂ → ℝ) (h2 : ∀ J, 0 ≤ lam₂ J)
    (f : (ι₁ → Bool) × (ι₂ → Bool) → ℝ) :
    let op1 : ((ι₁ → Bool) × (ι₂ → Bool) → ℝ) → (ι₁ → Bool) × (ι₂ → Bool) → ℝ :=
      fun g p => ∑ I : Finset ι₁, lam₁ I * (∑ x', g (x', p.2) * walshNorm I x') * walshNorm I p.1
    let op2 : ((ι₁ → Bool) × (ι₂ → Bool) → ℝ) → (ι₁ → Bool) × (ι₂ → Bool) → ℝ :=
      fun g p => ∑ J : Finset ι₂, lam₂ J * (∑ y', g (p.1, y') * walshNorm J y') * walshNorm J p.2
    0 ≤ ∑ p : (ι₁ → Bool) × (ι₂ → Bool), op1 f p * op2 f p := by
  intro op1 op2
  -- Expand in the product orthonormal basis `walshNorm I x * walshNorm J y`!
  let c : Finset ι₁ → Finset ι₂ → ℝ :=
    fun I J => ∑ x : ι₁ → Bool, ∑ y : ι₂ → Bool, f (x, y) * walshNorm I x * walshNorm J y
  have hsum : ∑ p : (ι₁ → Bool) × (ι₂ → Bool), op1 f p * op2 f p =
      ∑ I : Finset ι₁, ∑ J : Finset ι₂, lam₁ I * lam₂ J * c I J ^ 2 := by
    rw [Fintype.sum_prod_type]
    -- Fix `x`, apply `walshNorm_inner` in `y`!
    have hstep1 : ∀ x : ι₁ → Bool,
        ∑ y : ι₂ → Bool, op1 f (x, y) * op2 f (x, y) =
          ∑ J : Finset ι₂,
            (∑ y, op1 f (x, y) * walshNorm J y) * (∑ y, op2 f (x, y) * walshNorm J y) :=
      fun x => walshNorm_inner (fun y => op1 f (x, y)) (fun y => op2 f (x, y))
    simp_rw [hstep1]
    rw [Finset.sum_comm]
    -- Compute the `J`-th `y`-coefficient of `op2 f (x, ·)` and `op1 f (x, ·)`!
    have hop2_J : ∀ x J, ∑ y, op2 f (x, y) * walshNorm J y =
        lam₂ J * ∑ y', f (x, y') * walshNorm J y' := by
      intro x J
      dsimp only [op2]
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
      have hterm : ∀ J', ∑ y, lam₂ J' * (∑ y', f (x, y') * walshNorm J' y') * walshNorm J' y *
          walshNorm J y = if J' = J then lam₂ J' * ∑ y', f (x, y') * walshNorm J' y' else 0 := by
        intro J'
        simp_rw [mul_assoc]
        rw [← Finset.mul_sum, ← Finset.mul_sum, walshNorm_orthonormal]
        split_ifs <;> ring
      simp_rw [hterm]
      simp
    have hop1_J : ∀ x J, ∑ y, op1 f (x, y) * walshNorm J y =
        ∑ I : Finset ι₁, lam₁ I * c I J * walshNorm I x := by
      intro x J
      dsimp only [op1, c]
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro I _
      have : ∀ y, lam₁ I * (∑ x', f (x', y) * walshNorm I x') * walshNorm I x * walshNorm J y =
          (lam₁ I * walshNorm I x) * ∑ x', f (x', y) * walshNorm I x' * walshNorm J y := by
        intro y
        rw [Finset.mul_sum, Finset.sum_mul, Finset.sum_mul, Finset.mul_sum]
        apply Finset.sum_congr rfl; intro x' _; ring
      simp_rw [this, ← Finset.mul_sum]
      rw [Finset.sum_comm]
      ring
    simp_rw [hop1_J, hop2_J]
    conv_rhs => rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro J _
    -- Now apply `walshNorm_inner` in `x`!
    have hstep2 := walshNorm_inner (fun x => ∑ I, lam₁ I * c I J * walshNorm I x)
      (fun x => lam₂ J * ∑ y', f (x, y') * walshNorm J y')
    rw [hstep2]
    apply Finset.sum_congr rfl
    intro I _
    have hleft : ∑ x, (∑ I', lam₁ I' * c I' J * walshNorm I' x) * walshNorm I x =
        lam₁ I * c I J := by
      simp_rw [Finset.sum_mul]
      rw [Finset.sum_comm]
      have : ∀ I', ∑ x, lam₁ I' * c I' J * walshNorm I' x * walshNorm I x =
          if I' = I then lam₁ I' * c I' J else 0 := by
        intro I'
        simp_rw [mul_assoc]
        rw [← Finset.mul_sum, ← Finset.mul_sum, walshNorm_orthonormal]
        split_ifs <;> ring
      simp_rw [this]; simp
    have hright : ∑ x, (lam₂ J * ∑ y', f (x, y') * walshNorm J y') * walshNorm I x =
        lam₂ J * c I J := by
      dsimp only [c]
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro x _
      rw [Finset.mul_sum, Finset.sum_mul, Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro y' _
      ring
    rw [hleft, hright]; ring
  rw [hsum]
  exact Finset.sum_nonneg fun I _ => Finset.sum_nonneg fun J _ =>
    mul_nonneg (mul_nonneg (h1 I) (h2 J)) (sq_nonneg _)

/-! ### 5. Zero-mode odd subspace on `Option ι → Bool` -/

lemma odd_walsh_coeff_zero {ι : Type*} [Fintype ι] [DecidableEq ι]
    (h : (Option ι → Bool) → ℝ)
    (hodd : ∀ y : ι → Bool, h (Option.elim' true y) = -h (Option.elim' false y))
    (I : Finset (Option ι)) (hI : none ∉ I) :
    ∑ x : Option ι → Bool, h x * walshNorm I x = 0 := by
  let e : (Bool × (ι → Bool)) ≃ (Option ι → Bool) :=
    { toFun := fun ⟨b, y⟩ => Option.elim' b y
      invFun := fun x => (x none, fun j => x (some j))
      left_inv := fun ⟨_, _⟩ => by simp
      right_inv := fun x => funext fun o => by cases o <;> rfl }
  rw [← Fintype.sum_equiv e _ _ (fun _ => rfl), Fintype.sum_prod_type, Fintype.sum_bool]
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_eq_zero
  intro y _
  have hw_eq : walshNorm I (Option.elim' true y) = walshNorm I (Option.elim' false y) := by
    unfold walshNorm walsh
    congr 1
    apply Finset.prod_congr rfl
    intro o ho
    cases o with
    | none => exact (hI ho).elim
    | some j => rfl
  simp only [e, Equiv.coe_fn_mk]
  rw [hodd y, hw_eq]
  ring

lemma odd_walsh_expansion {ι : Type*} [Fintype ι] [DecidableEq ι]
    (h : (Option ι → Bool) → ℝ)
    (hodd : ∀ y : ι → Bool, h (Option.elim' true y) = -h (Option.elim' false y))
    (x : Option ι → Bool) :
    h x = ∑ I : Finset (Option ι),
      if none ∈ I then (∑ z, h z * walshNorm I z) * walshNorm I x else 0 := by
  conv_lhs => rw [walshNorm_expansion h x]
  apply Finset.sum_congr rfl
  intro I _
  split_ifs with hI
  · rfl
  · rw [odd_walsh_coeff_zero h hodd I hI, zero_mul]

lemma odd_walsh_parseval {ι : Type*} [Fintype ι] [DecidableEq ι]
    (h : (Option ι → Bool) → ℝ)
    (hodd : ∀ y : ι → Bool, h (Option.elim' true y) = -h (Option.elim' false y)) :
    ∑ x : Option ι → Bool, h x ^ 2 =
      ∑ I : Finset (Option ι), if none ∈ I then (∑ z, h z * walshNorm I z) ^ 2 else 0 := by
  rw [walshNorm_parseval]
  apply Finset.sum_congr rfl
  intro I _
  split_ifs with hI
  · rfl
  · rw [odd_walsh_coeff_zero h hodd I hI, zero_pow two_ne_zero]

lemma even_of_ortho_odd_walsh {ι : Type*} [Fintype ι] [DecidableEq ι]
    (f₀ : (Option ι → Bool) → ℝ)
    (hortho : ∀ I : Finset (Option ι), none ∈ I → ∑ x, f₀ x * walshNorm I x = 0)
    (y : ι → Bool) :
    f₀ (Option.elim' true y) = f₀ (Option.elim' false y) := by
  rw [walshNorm_expansion f₀ (Option.elim' true y), walshNorm_expansion f₀ (Option.elim' false y)]
  apply Finset.sum_congr rfl
  intro I _
  by_cases hI : none ∈ I
  · rw [hortho I hI, zero_mul, zero_mul]
  · congr 1
    unfold walshNorm walsh
    congr 1
    apply Finset.prod_congr rfl
    intro o ho
    cases o with
    | none => exact (hI ho).elim
    | some j => rfl

/-! ### 6. Finite-dimensional quadratic minimization (Holding the action fixed) -/

theorem min_weighted_sq_exists {M Ω : Type*} [Fintype M] [DecidableEq M] [Fintype Ω]
    (ψ : M → Ω → ℝ) (x : M → ℝ) (a : M → ℝ) (ha : ∀ k, 0 ≤ a k) :
    ∃ (y : M → ℝ) (f₀ : Ω → ℝ),
      (∀ ω, ∑ k, y k * ψ k ω = ∑ k, x k * ψ k ω) ∧
      (∀ k, a k * y k = ∑ ω, f₀ ω * ψ k ω) ∧
      (∑ k, a k * y k ^ 2 ≤ ∑ k, a k * x k ^ 2) := by
  -- Define linear maps `B : (M → ℝ) →ₗ[ℝ] (Ω → ℝ)` and `D : (M → ℝ) →ₗ[ℝ] EuclideanSpace ℝ M`.
  let B : (M → ℝ) →ₗ[ℝ] (Ω → ℝ) :=
    { toFun := fun u ω => ∑ k, u k * ψ k ω
      map_add' := fun u v => funext fun ω => by simp [add_mul, Finset.sum_add_distrib]
      map_smul' := fun r u => funext fun ω => by
        simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, Finset.mul_sum]
        apply Finset.sum_congr rfl; intro k _; ring }
  let D : (M → ℝ) →ₗ[ℝ] EuclideanSpace ℝ M :=
    { toFun := fun u => WithLp.toLp 2 (fun k => Real.sqrt (a k) * u k)
      map_add' := fun u v => by
        ext k; simp [mul_add]
      map_smul' := fun r u => by
        ext k; change Real.sqrt (a k) * (r * u k) = r * (Real.sqrt (a k) * u k); ring }
  let W : Submodule ℝ (EuclideanSpace ℝ M) := Submodule.map D (LinearMap.ker B)
  have : W.HasOrthogonalProjection := Submodule.HasOrthogonalProjection.ofCompleteSpace W
  let p : W := W.orthogonalProjectionOnto (D x)
  obtain ⟨u, hu_ker, hu_eq⟩ := p.2
  let y : M → ℝ := x - u
  have hBy : ∀ ω, ∑ k, y k * ψ k ω = ∑ k, x k * ψ k ω := by
    intro ω
    have hBu : B u = 0 := LinearMap.mem_ker.mp hu_ker
    have h := congr_fun (show B y = B x by rw [show y = x - u from rfl, map_sub, hBu, sub_zero]) ω
    exact h
  have hDy : D y = D x - (p : EuclideanSpace ℝ M) := by
    dsimp only [y]; rw [map_sub, hu_eq]
  have hortho : ∀ v ∈ LinearMap.ker B, ∑ k, a k * y k * v k = 0 := by
    intro v hv
    have hmem : D v ∈ W := ⟨v, hv, rfl⟩
    have hinner : @inner ℝ _ _ (D y) (D v) = 0 := by
      rw [hDy, real_inner_comm]
      exact Submodule.sub_starProjection_mem_orthogonal (D x) (D v) hmem
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct] at hinner
    have hterm : ∀ k, (D v).ofLp k * (D y).ofLp k = a k * y k * v k := by
      intro k
      change (Real.sqrt (a k) * v k) * (Real.sqrt (a k) * y k) = a k * y k * v k
      have hsq : Real.sqrt (a k) * Real.sqrt (a k) = a k := Real.mul_self_sqrt (ha k)
      calc (Real.sqrt (a k) * v k) * (Real.sqrt (a k) * y k)
          = (Real.sqrt (a k) * Real.sqrt (a k)) * y k * v k := by ring
        _ = a k * y k * v k := by rw [hsq]
    simpa [star_trivial, hterm] using hinner
  -- Now deduce `fun k => a k * y k` lies in `range Bᵀ` using finite-dimensional duality!
  let BT : (Ω → ℝ) →ₗ[ℝ] (M → ℝ) :=
    { toFun := fun f k => ∑ ω, f ω * ψ k ω
      map_add' := fun f g => funext fun k => by simp [add_mul, Finset.sum_add_distrib]
      map_smul' := fun r f => funext fun k => by
        simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply, Finset.mul_sum]
        apply Finset.sum_congr rfl; intro ω _; ring }
  -- Use Euclidean orthogonal complement: `w ∈ (range BT)ᗮ → w ∈ ker B`, hence `(a * y) ∈ ((range BT)ᗮ)ᗮ = range BT`!
  let eM : (M → ℝ) ≃ₗ[ℝ] EuclideanSpace ℝ M := (EuclideanSpace.equiv M ℝ).symm
  let R : Submodule ℝ (EuclideanSpace ℝ M) := Submodule.map (eM.toLinearMap ∘ₗ BT) ⊤
  have hmemR : eM (fun k => a k * y k) ∈ R := by
    rw [← Submodule.orthogonal_orthogonal R]
    intro z hz
    have hz_ker : eM.symm z ∈ LinearMap.ker B := by
      rw [LinearMap.mem_ker]
      ext ω
      -- Test `z ⊥ eM (BT (Pi.single ω 1))`!
      have hmem : eM (BT (Pi.single ω 1)) ∈ R := ⟨Pi.single ω 1, trivial, rfl⟩
      have h0 := hz _ hmem
      rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct] at h0
      have hterm : ∀ k, (eM (BT (Pi.single ω (1 : ℝ)))).ofLp k = ψ k ω := by
        intro k
        change ∑ ω', Pi.single (M := fun _ => ℝ) ω (1 : ℝ) ω' * ψ k ω' = ψ k ω
        rw [Finset.sum_eq_single ω]
        · simp
        · intro ω' _ hne; simp [Pi.single_eq_of_ne hne]
        · intro h; exact (h (Finset.mem_univ ω)).elim
      have : ∑ k, z.ofLp k * ψ k ω = 0 := by
        simpa [star_trivial, hterm, mul_comm] using h0
      exact this
    have hdot := hortho (eM.symm z) hz_ker
    rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct]
    simpa [star_trivial, eM, mul_comm] using hdot
  obtain ⟨f₀, _, hf₀⟩ := hmemR
  have hf₀' : ∀ k, a k * y k = ∑ ω, f₀ ω * ψ k ω := by
    intro k
    have := congr_arg (fun v : EuclideanSpace ℝ M => v.ofLp k) hf₀
    exact this.symm
  -- Finally, `∑ a k * y k ^ 2 ≤ ∑ a k * x k ^ 2` since `‖D y‖ ≤ ‖D x‖`!
  have hle : ∑ k, a k * y k ^ 2 ≤ ∑ k, a k * x k ^ 2 := by
    have hnorm_sq : ∀ w : M → ℝ, ‖D w‖ ^ 2 = ∑ k, a k * w k ^ 2 := by
      intro w
      rw [EuclideanSpace.norm_sq_eq]
      apply Finset.sum_congr rfl
      intro k _
      change ‖Real.sqrt (a k) * w k‖ ^ 2 = a k * w k ^ 2
      rw [Real.norm_eq_abs, sq_abs, mul_pow, Real.sq_sqrt (ha k)]
    rw [← hnorm_sq y, ← hnorm_sq x]
    have hpyth : ‖D x‖ ^ 2 = ‖D y‖ ^ 2 + ‖(p : EuclideanSpace ℝ M)‖ ^ 2 := by
      have horth : @inner ℝ _ _ (D y) (p : EuclideanSpace ℝ M) = 0 := by
        rw [hDy, real_inner_comm]
        exact Submodule.sub_starProjection_mem_orthogonal (D x) p p.2
      have hsum : D x = D y + (p : EuclideanSpace ℝ M) := by rw [hDy]; abel
      rw [hsum, norm_add_sq_real, horth]; ring
    linarith [sq_nonneg ‖(p : EuclideanSpace ℝ M)‖]
  exact ⟨y, f₀, hBy, hf₀', hle⟩

/-! ### 7. Summation-by-parts inequality (for Theorem 7.1 singleton case) -/

theorem sum_min_sq_diff_le {α : Type*} [Fintype α] (m : α → ℝ) (hm : ∀ a, 0 ≤ m a) (u : α → ℝ) :
    (1 / 2 : ℝ) * ∑ a : α, ∑ b : α, min (m a) (m b) * (u a - u b) ^ 2 ≤
      (Fintype.card α : ℝ) * ∑ a : α, m a * u a ^ 2 := by
  -- Induct on `n = S.card` with `m` universally quantified!
  suffices ∀ (n : ℕ) (S : Finset α) (m : α → ℝ), S.card = n → (∀ a ∈ S, 0 ≤ m a) →
      (1 / 2 : ℝ) * ∑ a ∈ S, ∑ b ∈ S, min (m a) (m b) * (u a - u b) ^ 2 ≤
        (S.card : ℝ) * ∑ a ∈ S, m a * u a ^ 2 by
    simpa [Finset.card_univ] using this (Fintype.card α) Finset.univ m rfl (fun a _ => hm a)
  intro n
  induction n with
  | zero =>
    intro S m hS _
    rw [Finset.card_eq_zero.mp hS]
    simp
  | succ n ih =>
    intro S m hS hmS
    have hSne : S.Nonempty := Finset.card_pos.mp (by omega)
    obtain ⟨a₀, ha₀, hmin⟩ := Finset.exists_min_image S m hSne
    let c := m a₀
    have hc : 0 ≤ c := hmS a₀ ha₀
    let m' : α → ℝ := fun a => m a - c
    have hm' : ∀ a ∈ S, 0 ≤ m' a := fun a ha => sub_nonneg.mpr (hmin a ha)
    have hsplit_lhs : ∑ a ∈ S, ∑ b ∈ S, min (m a) (m b) * (u a - u b) ^ 2 =
        c * ∑ a ∈ S, ∑ b ∈ S, (u a - u b) ^ 2 +
          ∑ a ∈ S, ∑ b ∈ S, min (m' a) (m' b) * (u a - u b) ^ 2 := by
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro a _
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro b _
      have hmin_eq : min (m a) (m b) = c + min (m' a) (m' b) := by
        dsimp only [m', c]
        rw [min_sub_sub_right]; ring
      rw [hmin_eq]; ring
    have hsplit_rhs : ∑ a ∈ S, m a * u a ^ 2 =
        c * ∑ a ∈ S, u a ^ 2 + ∑ a ∈ S, m' a * u a ^ 2 := by
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro a _; dsimp only [m']; ring
    have hlayer : (1 / 2 : ℝ) * ∑ a ∈ S, ∑ b ∈ S, (u a - u b) ^ 2 ≤
        (S.card : ℝ) * ∑ a ∈ S, u a ^ 2 := by
      have hid : ∑ a ∈ S, ∑ b ∈ S, (u a - u b) ^ 2 =
          2 * (S.card : ℝ) * ∑ a ∈ S, u a ^ 2 - 2 * (∑ a ∈ S, u a) ^ 2 := by
        have h1 : ∀ a ∈ S, ∑ b ∈ S, (u a - u b) ^ 2 =
            (S.card : ℝ) * u a ^ 2 - 2 * u a * (∑ b ∈ S, u b) + ∑ b ∈ S, u b ^ 2 := by
          intro a _
          have : ∀ b, (u a - u b) ^ 2 = u a ^ 2 - 2 * u a * u b + u b ^ 2 := fun b => by ring
          simp_rw [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_const,
            nsmul_eq_mul, ← Finset.mul_sum]
        rw [Finset.sum_congr rfl h1, Finset.sum_add_distrib, Finset.sum_sub_distrib,
          ← Finset.mul_sum, Finset.sum_const, nsmul_eq_mul]
        have hcross : ∑ a ∈ S, 2 * u a * ∑ b ∈ S, u b = 2 * (∑ a ∈ S, u a) ^ 2 := by
          rw [← Finset.sum_mul, ← Finset.mul_sum]; ring
        rw [hcross]; ring
      rw [hid]
      nlinarith [sq_nonneg (∑ a ∈ S, u a)]
    let S' := S.erase a₀
    have hS'card : S'.card = n := by
      have := Finset.card_erase_of_mem ha₀; dsimp only [S']; omega
    have hrem_lhs : ∑ a ∈ S, ∑ b ∈ S, min (m' a) (m' b) * (u a - u b) ^ 2 =
        ∑ a ∈ S', ∑ b ∈ S', min (m' a) (m' b) * (u a - u b) ^ 2 := by
      have hma0 : m' a₀ = 0 := sub_self c
      have houter : ∀ a ∈ S, ∑ b ∈ S, min (m' a) (m' b) * (u a - u b) ^ 2 =
          ∑ b ∈ S', min (m' a) (m' b) * (u a - u b) ^ 2 := by
        intro a ha
        rw [← Finset.add_sum_erase S _ ha₀]
        rw [hma0, min_eq_right (hm' a ha), zero_mul, zero_add]
      rw [Finset.sum_congr rfl houter, ← Finset.add_sum_erase S _ ha₀]
      have hzero : ∑ b ∈ S', min (m' a₀) (m' b) * (u a₀ - u b) ^ 2 = 0 := by
        apply Finset.sum_eq_zero
        intro b hb
        rw [hma0, min_eq_left (hm' b (Finset.mem_of_mem_erase hb)), zero_mul]
      rw [hzero, zero_add]
    have hrem_rhs : ∑ a ∈ S, m' a * u a ^ 2 = ∑ a ∈ S', m' a * u a ^ 2 := by
      rw [← Finset.add_sum_erase S _ ha₀]
      simp [m', c, S']
    have hih := ih S' m' hS'card (fun a ha => hm' a (Finset.mem_of_mem_erase ha))
    have hS'le : (S'.card : ℝ) ≤ (S.card : ℝ) := by
      exact_mod_cast (by omega : S'.card ≤ S.card)
    have hrem_nonneg : 0 ≤ ∑ a ∈ S', m' a * u a ^ 2 :=
      Finset.sum_nonneg fun a ha => mul_nonneg (hm' a (Finset.mem_of_mem_erase ha)) (sq_nonneg _)
    have h1 : (1 / 2 : ℝ) * (c * ∑ a ∈ S, ∑ b ∈ S, (u a - u b) ^ 2) ≤
        (S.card : ℝ) * (c * ∑ a ∈ S, u a ^ 2) := by
      have := mul_le_mul_of_nonneg_left hlayer hc
      linarith
    have h2 : (1 / 2 : ℝ) * ∑ a ∈ S', ∑ b ∈ S', min (m' a) (m' b) * (u a - u b) ^ 2 ≤
        (S.card : ℝ) * ∑ a ∈ S', m' a * u a ^ 2 :=
      hih.trans (mul_le_mul_of_nonneg_right hS'le hrem_nonneg)
    rw [hsplit_lhs, hsplit_rhs, hrem_lhs, hrem_rhs]
    linarith

/-! ### 8. ℚ-linearly independent reals in arbitrary open intervals -/

theorem exists_linearIndependent_rat_Ioo {V : Type*} [Fintype V]
    (lo hi : V → ℝ) (h : ∀ i, lo i < hi i) :
    ∃ w : V → ℝ, (∀ i, lo i < w i ∧ w i < hi i) ∧ LinearIndependent ℚ w := by
  -- Reduce to `V = Fin n` via `Fintype.equivFin V`.
  suffices ∀ (n : ℕ) (lo hi : Fin n → ℝ), (∀ i, lo i < hi i) →
      ∃ w : Fin n → ℝ, (∀ i, lo i < w i ∧ w i < hi i) ∧ LinearIndependent ℚ w by
    let e := Fintype.equivFin V
    obtain ⟨w, hw_mem, hw_li⟩ := this (Fintype.card V) (lo ∘ e.symm) (hi ∘ e.symm) (fun i => h (e.symm i))
    refine ⟨w ∘ e, fun i => ?_, hw_li.comp e e.injective⟩
    simpa using hw_mem (e i)
  intro n
  induction n with
  | zero =>
    intro lo hi _
    exact ⟨Fin.elim0, fun i => i.elim0, linearIndependent_empty_type⟩
  | succ n ih =>
    intro lo hi h
    obtain ⟨w₀, hw₀_mem, hw₀_li⟩ := ih (fun i => lo i.castSucc) (fun i => hi i.castSucc)
      (fun i => h i.castSucc)
    let spanS : Set ℝ := (Submodule.span ℚ (Set.range w₀) : Set ℝ)
    have hcount : spanS.Countable := by
      let f : (Fin n → ℚ) →ₗ[ℚ] ℝ := Fintype.linearCombination ℚ w₀
      have hsub : spanS ⊆ Set.range f := by
        intro x hx
        dsimp only [spanS] at hx
        rw [SetLike.mem_coe, Submodule.mem_span_range_iff_exists_fun] at hx
        obtain ⟨c, rfl⟩ := hx
        exact ⟨c, rfl⟩
      exact (Set.countable_range f).mono hsub
    have huncount : ¬ (Set.Ioo (lo (Fin.last n)) (hi (Fin.last n))).Countable := by
      intro hc
      exact not_le.mpr (by
        rw [Cardinal.mk_Ioo_real (h (Fin.last n))]
        exact Cardinal.aleph0_lt_continuum) (Cardinal.le_aleph0_iff_set_countable.mpr hc)
    have hex : ∃ r ∈ Set.Ioo (lo (Fin.last n)) (hi (Fin.last n)), r ∉ spanS := by
      by_contra hsub
      push Not at hsub
      exact huncount (hcount.mono hsub)
    obtain ⟨r, hr_mem, hr_not⟩ := hex
    refine ⟨Fin.snoc w₀ r, ?_, ?_⟩
    · intro i
      refine Fin.lastCases ?_ ?_ i
      · simpa using hr_mem
      · intro j; simpa using hw₀_mem j
    · rw [Fintype.linearIndependent_iff]
      intro c hc
      have hsplit : ∑ i : Fin (n + 1), c i • Fin.snoc w₀ r i =
          (∑ j : Fin n, c j.castSucc • w₀ j) + c (Fin.last n) • r := by
        rw [Fin.sum_univ_castSucc]
        simp
      rw [hsplit] at hc
      have hclast : c (Fin.last n) = 0 := by
        by_contra hne
        have hr_eq : r = ∑ j : Fin n, (-(c (Fin.last n))⁻¹ * c j.castSucc) • w₀ j := by
          have h1 : (c (Fin.last n) : ℝ) * r = -(∑ j : Fin n, (c j.castSucc : ℝ) * w₀ j) := by
            have hc' : (∑ j : Fin n, (c j.castSucc : ℝ) * w₀ j) + (c (Fin.last n) : ℝ) * r = 0 := by
              simpa [Rat.smul_def] using hc
            linarith
          have hneR : (c (Fin.last n) : ℝ) ≠ 0 := Rat.cast_ne_zero.mpr hne
          calc r = (c (Fin.last n) : ℝ)⁻¹ * ((c (Fin.last n) : ℝ) * r) := by field_simp
            _ = (c (Fin.last n) : ℝ)⁻¹ * -(∑ j : Fin n, (c j.castSucc : ℝ) * w₀ j) := by rw [h1]
            _ = ∑ j : Fin n, (-(c (Fin.last n))⁻¹ * c j.castSucc) • w₀ j := by
                simp only [Rat.smul_def, Rat.cast_mul, Rat.cast_neg, Rat.cast_inv]
                rw [mul_neg, Finset.mul_sum, ← Finset.sum_neg_distrib]
                apply Finset.sum_congr rfl; intro j _; ring
        apply hr_not
        rw [hr_eq]
        exact Submodule.sum_mem _ fun j _ =>
          Submodule.smul_mem _ _ (Submodule.subset_span ⟨j, rfl⟩)
      rw [hclast, zero_smul, add_zero] at hc
      have hcj := (Fintype.linearIndependent_iff.mp hw₀_li) (fun j => c j.castSucc) hc
      intro i
      refine Fin.lastCases ?_ ?_ i
      · exact hclast
      · intro j; exact hcj j

end BooleanCube
end Mod_BooleanCube

section Mod_MultigraphColoring

open scoped BigOperators Classical

namespace MultigraphColoring

/-! ### 1. Finite loopless multigraphs and proper list colorings -/

structure MultiGraph (V : Type*) where
  edgeMult : V → V → ℕ
  symm : ∀ u v, edgeMult u v = edgeMult v u
  loopless : ∀ v, edgeMult v v = 0

namespace MultiGraph

variable {V : Type*} (H : MultiGraph V)

def adj (u v : V) : Prop := 0 < H.edgeMult u v

lemma adj_symm {u v : V} (h : H.adj u v) : H.adj v u := by
  unfold adj at *; rwa [H.symm]

lemma adj_irrefl (v : V) : ¬ H.adj v v := by
  simp [adj, H.loopless]

lemma ne_of_adj {u v : V} (h : H.adj u v) : u ≠ v := by
  intro heq; subst heq; exact H.adj_irrefl u h

def toSimpleGraph : SimpleGraph V where
  Adj := H.adj
  symm := ⟨fun _ _ h => H.adj_symm h⟩
  loopless := ⟨H.adj_irrefl⟩

def deg [Fintype V] (v : V) : ℕ := ∑ u : V, H.edgeMult v u

def edgeSum (S : Finset V) : ℕ := ∑ u ∈ S, ∑ v ∈ S, H.edgeMult u v

noncomputable def ofSimpleGraph (G : SimpleGraph V) : MultiGraph V where
  edgeMult := fun u v => if G.Adj u v then 1 else 0
  symm := fun u v => by simp [G.adj_comm]
  loopless := fun v => by simp

lemma ofSimpleGraph_adj (G : SimpleGraph V) (u v : V) :
    (ofSimpleGraph G).adj u v ↔ G.Adj u v := by
  by_cases h : G.Adj u v <;> simp [ofSimpleGraph, adj, h]

lemma ofSimpleGraph_deg [Fintype V] (G : SimpleGraph V) (v : V) :
    (ofSimpleGraph G).deg v = G.degree v := by
  unfold deg ofSimpleGraph
  simp only [SimpleGraph.degree, SimpleGraph.neighborFinset_def]
  rw [Finset.sum_boole, Nat.cast_id]
  congr 1
  ext u
  simp

end MultiGraph

structure ListColoring {V : Type*} {q : ℕ} (H : MultiGraph V) (L : V → Finset (Fin q)) where
  val : V → Fin q
  mem_list : ∀ v, val v ∈ L v
  proper : ∀ u v, H.adj u v → val u ≠ val v

@[ext] lemma ListColoring.ext {V : Type*} {q : ℕ} {H : MultiGraph V} {L : V → Finset (Fin q)}
    {x y : ListColoring H L} (h : ∀ v, x.val v = y.val v) : x = y := by
  cases x; cases y; congr; exact funext h

noncomputable instance {V : Type*} [Fintype V] {q : ℕ} (H : MultiGraph V) (L : V → Finset (Fin q)) :
    Fintype (ListColoring H L) :=
  Fintype.ofEquiv
    { x : V → Fin q // (∀ v, x v ∈ L v) ∧ (∀ u v, H.adj u v → x u ≠ x v) }
    { toFun := fun s => ⟨s.1, s.2.1, s.2.2⟩
      invFun := fun x => ⟨x.val, x.mem_list, x.proper⟩
      left_inv := fun ⟨_, _, _⟩ => rfl
      right_inv := fun ⟨_, _, _⟩ => rfl }

def spare {V : Type*} [Fintype V] {q : ℕ} (H : MultiGraph V) (L : V → Finset (Fin q)) (v : V) : ℤ :=
  ((L v).card : ℤ) - (H.deg v : ℤ)

/-! ### 2. Ordered color pairs -/

abbrev ColorPair (q : ℕ) := { p : Fin q × Fin q // p.1 < p.2 }

namespace ColorPair

def mem {q : ℕ} (p : ColorPair q) (c : Fin q) : Prop :=
  c = p.1.1 ∨ c = p.1.2

def swap {q : ℕ} (p : ColorPair q) (c : Fin q) : Fin q :=
  if c = p.1.1 then p.1.2 else if c = p.1.2 then p.1.1 else c

lemma ne {q : ℕ} (p : ColorPair q) : p.1.1 ≠ p.1.2 := ne_of_lt p.2

@[simp] lemma swap_fst {q : ℕ} (p : ColorPair q) : p.swap p.1.1 = p.1.2 := by
  simp [swap]

@[simp] lemma swap_snd {q : ℕ} (p : ColorPair q) : p.swap p.1.2 = p.1.1 := by
  simp [swap, p.ne.symm]

lemma swap_of_not_mem {q : ℕ} (p : ColorPair q) {c : Fin q} (hc : ¬ p.mem c) :
    p.swap c = c := by
  simp only [mem, not_or] at hc
  simp [swap, hc.1, hc.2]

@[simp] lemma swap_swap {q : ℕ} (p : ColorPair q) (c : Fin q) : p.swap (p.swap c) = c := by
  by_cases h1 : c = p.1.1
  · subst h1; simp
  · by_cases h2 : c = p.1.2
    · subst h2; simp
    · simp [swap, h1, h2]

lemma mem_swap_iff {q : ℕ} (p : ColorPair q) (c : Fin q) : p.mem (p.swap c) ↔ p.mem c := by
  by_cases h1 : c = p.1.1
  · subst h1; simp [mem]
  · by_cases h2 : c = p.1.2
    · subst h2; simp [mem]
    · simp [mem, swap, h1, h2]

lemma swap_ne_self {q : ℕ} (p : ColorPair q) {c : Fin q} (hc : p.mem c) : p.swap c ≠ c := by
  rcases hc with rfl | rfl
  · simp [p.ne.symm]
  · simp [p.ne]

lemma swap_injective {q : ℕ} (p : ColorPair q) : Function.Injective p.swap :=
  Function.Involutive.injective p.swap_swap

end ColorPair

/-! ### 3. Two-color components, active trees, and flipping -/

section Components

variable {V : Type*} [Fintype V] [DecidableEq V] {q : ℕ}
variable (H : MultiGraph V) (L : V → Finset (Fin q))

def pairGraph (p : ColorPair q) (x : ListColoring H L) : SimpleGraph V where
  Adj := fun u v => H.adj u v ∧ p.mem (x.val u) ∧ p.mem (x.val v)
  symm := ⟨fun _ _ ⟨h1, h2, h3⟩ => ⟨H.adj_symm h1, h3, h2⟩⟩
  loopless := ⟨fun v ⟨h, _, _⟩ => H.adj_irrefl v h⟩

noncomputable def compOf (p : ColorPair q) (x : ListColoring H L) (u : V) : Finset V :=
  Finset.univ.filter fun v => (pairGraph H L p x).Reachable u v

lemma mem_compOf_self (p : ColorPair q) (x : ListColoring H L) (u : V) :
    u ∈ compOf H L p x u := by
  simp [compOf]

lemma compOf_nonempty (p : ColorPair q) (x : ListColoring H L) (u : V) :
    (compOf H L p x u).Nonempty := ⟨u, mem_compOf_self H L p x u⟩

lemma compOf_eq_of_mem {p : ColorPair q} {x : ListColoring H L} {u v : V}
    (hv : v ∈ compOf H L p x u) : compOf H L p x v = compOf H L p x u := by
  simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hv
  ext w
  simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
  exact ⟨fun h => hv.trans h, fun h => hv.symm.trans h⟩

lemma mem_compOf_mem_pair {p : ColorPair q} {x : ListColoring H L} {u v : V}
    (hu : p.mem (x.val u)) (hv : v ∈ compOf H L p x u) : p.mem (x.val v) := by
  simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hv
  obtain ⟨w⟩ := hv
  induction w with
  | nil => exact hu
  | cons hadj _ ih => exact ih hadj.2.2

noncomputable def pairComponents (p : ColorPair q) (x : ListColoring H L) : Finset (Finset V) :=
  (Finset.univ.filter fun u => p.mem (x.val u)).image (compOf H L p x)

lemma mem_pairComponents_nonempty {p : ColorPair q} {x : ListColoring H L} {C : Finset V}
    (hC : C ∈ pairComponents H L p x) : C.Nonempty := by
  obtain ⟨u, _, rfl⟩ := Finset.mem_image.mp hC
  exact compOf_nonempty H L p x u

lemma mem_pairComponents_mem_pair {p : ColorPair q} {x : ListColoring H L} {C : Finset V}
    (hC : C ∈ pairComponents H L p x) {v : V} (hv : v ∈ C) : p.mem (x.val v) := by
  obtain ⟨u, hu, rfl⟩ := Finset.mem_image.mp hC
  exact mem_compOf_mem_pair H L (Finset.mem_filter.mp hu).2 hv

lemma mem_pairComponents_closed {p : ColorPair q} {x : ListColoring H L} {C : Finset V}
    (hC : C ∈ pairComponents H L p x) {u v : V} (hu : u ∈ C) (hadj : H.adj u v)
    (hv : p.mem (x.val v)) : v ∈ C := by
  obtain ⟨u₀, hu₀, rfl⟩ := Finset.mem_image.mp hC
  have hu_mem : p.mem (x.val u) := mem_compOf_mem_pair H L (Finset.mem_filter.mp hu₀).2 hu
  simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hu ⊢
  exact hu.trans (SimpleGraph.Adj.reachable ⟨hadj, hu_mem, hv⟩)

lemma pairComponents_disjoint {p : ColorPair q} {x : ListColoring H L} {C₁ C₂ : Finset V}
    (h₁ : C₁ ∈ pairComponents H L p x) (h₂ : C₂ ∈ pairComponents H L p x) (hne : C₁ ≠ C₂) :
    Disjoint C₁ C₂ := by
  rw [Finset.disjoint_left]
  intro v hv₁ hv₂
  obtain ⟨u₁, _, rfl⟩ := Finset.mem_image.mp h₁
  obtain ⟨u₂, _, rfl⟩ := Finset.mem_image.mp h₂
  apply hne
  rw [← compOf_eq_of_mem H L hv₁, ← compOf_eq_of_mem H L hv₂]

def isActiveTree (p : ColorPair q) (C : Finset V) : Prop :=
  H.edgeSum C = 2 * (C.card - 1) ∧ ∀ u ∈ C, p.1.1 ∈ L u ∧ p.1.2 ∈ L u

noncomputable def activeTrees (p : ColorPair q) (x : ListColoring H L) : Finset (Finset V) :=
  (pairComponents H L p x).filter (isActiveTree H L p)

lemma activeTrees_subset_pairComponents (p : ColorPair q) (x : ListColoring H L) :
    activeTrees H L p x ⊆ pairComponents H L p x :=
  Finset.filter_subset _ _

lemma activeTrees_disjoint {p : ColorPair q} {x : ListColoring H L} {T₁ T₂ : Finset V}
    (h₁ : T₁ ∈ activeTrees H L p x) (h₂ : T₂ ∈ activeTrees H L p x) (hne : T₁ ≠ T₂) :
    Disjoint T₁ T₂ :=
  pairComponents_disjoint H L (activeTrees_subset_pairComponents H L p x h₁)
    (activeTrees_subset_pairComponents H L p x h₂) hne

lemma activeTrees_nonempty {p : ColorPair q} {x : ListColoring H L} {T : Finset V}
    (hT : T ∈ activeTrees H L p x) : T.Nonempty :=
  mem_pairComponents_nonempty H L (activeTrees_subset_pairComponents H L p x hT)

lemma activeTrees_mem_pair {p : ColorPair q} {x : ListColoring H L} {T : Finset V}
    (hT : T ∈ activeTrees H L p x) {v : V} (hv : v ∈ T) : p.mem (x.val v) :=
  mem_pairComponents_mem_pair H L (activeTrees_subset_pairComponents H L p x hT) hv

/-- Flip the two colors of `p` on all trees in `S ⊆ activeTrees H L p x`. -/
noncomputable def flipTrees (p : ColorPair q) (x : ListColoring H L)
    (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x) : ListColoring H L where
  val := fun u => if ∃ T ∈ S, u ∈ T then p.swap (x.val u) else x.val u
  mem_list := fun u => by
    split_ifs with h
    · obtain ⟨T, hTS, huT⟩ := h
      have hT := (Finset.mem_filter.mp (hS hTS)).2.2 u huT
      have hmem := activeTrees_mem_pair H L (hS hTS) huT
      rcases hmem with heq | heq
      · rw [heq, p.swap_fst]; exact hT.2
      · rw [heq, p.swap_snd]; exact hT.1
    · exact x.mem_list u
  proper := fun u v hadj => by
    split_ifs with hu hv hv
    · exact fun heq => x.proper u v hadj (p.swap_injective heq)
    · obtain ⟨T, hTS, huT⟩ := hu
      have hTact := hS hTS
      have hTcomp := activeTrees_subset_pairComponents H L p x hTact
      have hvn : ¬ p.mem (x.val v) := fun hvmem =>
        hv ⟨T, hTS, mem_pairComponents_closed H L hTcomp huT hadj hvmem⟩
      intro heq
      have hmem_u : p.mem (p.swap (x.val u)) :=
        (p.mem_swap_iff _).mpr (activeTrees_mem_pair H L hTact huT)
      rw [heq] at hmem_u
      exact hvn hmem_u
    · obtain ⟨T, hTS, hvT⟩ := hv
      have hTact := hS hTS
      have hTcomp := activeTrees_subset_pairComponents H L p x hTact
      have hun : ¬ p.mem (x.val u) := fun humem =>
        hu ⟨T, hTS, mem_pairComponents_closed H L hTcomp hvT (H.adj_symm hadj) humem⟩
      intro heq
      have hmem_v : p.mem (p.swap (x.val v)) :=
        (p.mem_swap_iff _).mpr (activeTrees_mem_pair H L hTact hvT)
      rw [← heq] at hmem_v
      exact hun hmem_v
    · exact x.proper u v hadj

lemma flipTrees_mem_pair (p : ColorPair q) (x : ListColoring H L)
    (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x) (u : V) :
    p.mem ((flipTrees H L p x S hS).val u) ↔ p.mem (x.val u) := by
  dsimp only [flipTrees]
  split_ifs
  · exact p.mem_swap_iff _
  · rfl

lemma pairGraph_flipTrees (p : ColorPair q) (x : ListColoring H L)
    (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x) :
    pairGraph H L p (flipTrees H L p x S hS) = pairGraph H L p x := by
  ext u v
  simp [pairGraph, flipTrees_mem_pair]

lemma pairComponents_flipTrees (p : ColorPair q) (x : ListColoring H L)
    (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x) :
    pairComponents H L p (flipTrees H L p x S hS) = pairComponents H L p x := by
  unfold pairComponents compOf
  simp_rw [pairGraph_flipTrees, flipTrees_mem_pair]

lemma activeTrees_flipTrees (p : ColorPair q) (x : ListColoring H L)
    (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x) :
    activeTrees H L p (flipTrees H L p x S hS) = activeTrees H L p x := by
  unfold activeTrees
  rw [pairComponents_flipTrees]

lemma flipTrees_congr (p : ColorPair q) (x : ListColoring H L)
    {S₁ S₂ : Finset (Finset V)} (hS₁ : S₁ ⊆ activeTrees H L p x) (hS₂ : S₂ ⊆ activeTrees H L p x)
    (heq : S₁ = S₂) : flipTrees H L p x S₁ hS₁ = flipTrees H L p x S₂ hS₂ := by
  subst heq; rfl

lemma flipTrees_empty (p : ColorPair q) (x : ListColoring H L) :
    flipTrees H L p x ∅ (Finset.empty_subset _) = x := by
  ext u; simp [flipTrees]

lemma flipTrees_flipTrees (p : ColorPair q) (x : ListColoring H L)
    (S₁ S₂ : Finset (Finset V))
    (hS₁ : S₁ ⊆ activeTrees H L p x)
    (hS₂ : S₂ ⊆ activeTrees H L p (flipTrees H L p x S₁ hS₁)) :
    flipTrees H L p (flipTrees H L p x S₁ hS₁) S₂ hS₂ =
      flipTrees H L p x (symmDiff S₁ S₂) (by
        rw [activeTrees_flipTrees] at hS₂
        intro T hT
        rcases Finset.mem_symmDiff.mp hT with ⟨h1, _⟩ | ⟨h2, _⟩
        · exact hS₁ h1
        · exact hS₂ h2) := by
  rw [activeTrees_flipTrees] at hS₂
  ext u
  dsimp only [flipTrees]
  -- Since trees in `activeTrees H L p x` are pairwise disjoint, `u` lies in at most ONE active tree!
  have huniq : ∀ T₁ T₂, T₁ ∈ activeTrees H L p x → T₂ ∈ activeTrees H L p x →
      u ∈ T₁ → u ∈ T₂ → T₁ = T₂ := by
    intro T₁ T₂ h1 h2 hu1 hu2
    by_contra hne
    exact Finset.disjoint_left.mp (activeTrees_disjoint H L h1 h2 hne) hu1 hu2
  by_cases h1 : ∃ T ∈ S₁, u ∈ T <;> by_cases h2 : ∃ T ∈ S₂, u ∈ T
  · obtain ⟨T₁, hT₁, hu₁⟩ := h1
    obtain ⟨T₂, hT₂, hu₂⟩ := h2
    have hTeq : T₁ = T₂ := huniq T₁ T₂ (hS₁ hT₁) (hS₂ hT₂) hu₁ hu₂
    subst hTeq
    have hnotSD : ¬ ∃ T ∈ symmDiff S₁ S₂, u ∈ T := by
      rintro ⟨T, hTSD, huT⟩
      have hTact : T ∈ activeTrees H L p x := by
        rcases Finset.mem_symmDiff.mp hTSD with ⟨h, _⟩ | ⟨h, _⟩
        · exact hS₁ h
        · exact hS₂ h
      have hTeq' : T = T₁ := huniq T T₁ hTact (hS₁ hT₁) huT hu₁
      subst hTeq'
      rcases Finset.mem_symmDiff.mp hTSD with ⟨_, hn⟩ | ⟨_, hn⟩ <;> exact hn (by assumption)
    simp [hnotSD, show ∃ T ∈ S₁, u ∈ T from ⟨T₁, hT₁, hu₁⟩,
      show ∃ T ∈ S₂, u ∈ T from ⟨T₁, hT₂, hu₂⟩]
  · obtain ⟨T₁, hT₁, hu₁⟩ := h1
    have hT₁_not2 : T₁ ∉ S₂ := fun h => h2 ⟨T₁, h, hu₁⟩
    have hSD : ∃ T ∈ symmDiff S₁ S₂, u ∈ T :=
      ⟨T₁, Finset.mem_symmDiff.mpr (Or.inl ⟨hT₁, hT₁_not2⟩), hu₁⟩
    simp [h2, hSD, show ∃ T ∈ S₁, u ∈ T from ⟨T₁, hT₁, hu₁⟩]
  · obtain ⟨T₂, hT₂, hu₂⟩ := h2
    have hT₂_not1 : T₂ ∉ S₁ := fun h => h1 ⟨T₂, h, hu₂⟩
    have hSD : ∃ T ∈ symmDiff S₁ S₂, u ∈ T :=
      ⟨T₂, Finset.mem_symmDiff.mpr (Or.inr ⟨hT₂, hT₂_not1⟩), hu₂⟩
    simp [h1, hSD, show ∃ T ∈ S₂, u ∈ T from ⟨T₂, hT₂, hu₂⟩]
  · have hnotSD : ¬ ∃ T ∈ symmDiff S₁ S₂, u ∈ T := by
      rintro ⟨T, hTSD, huT⟩
      rcases Finset.mem_symmDiff.mp hTSD with ⟨h, _⟩ | ⟨h, _⟩
      · exact h1 ⟨T, h, huT⟩
      · exact h2 ⟨T, h, huT⟩
    simp [h1, h2, hnotSD]

lemma flipTrees_injective (p : ColorPair q) (x : ListColoring H L)
    {S₁ S₂ : Finset (Finset V)} (hS₁ : S₁ ⊆ activeTrees H L p x) (hS₂ : S₂ ⊆ activeTrees H L p x)
    (heq : flipTrees H L p x S₁ hS₁ = flipTrees H L p x S₂ hS₂) : S₁ = S₂ := by
  ext T
  constructor <;> intro hT
  · by_contra hnot
    obtain ⟨u, huT⟩ := activeTrees_nonempty H L (hS₁ hT)
    have hv := congr_arg (fun y : ListColoring H L => y.val u) heq
    dsimp only [flipTrees] at hv
    have h1 : ∃ T' ∈ S₁, u ∈ T' := ⟨T, hT, huT⟩
    have h2 : ¬ ∃ T' ∈ S₂, u ∈ T' := by
      rintro ⟨T', hT'S₂, huT'⟩
      have hTeq : T' = T := by
        by_contra hne
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hS₂ hT'S₂) (hS₁ hT) hne) huT' huT
      exact hnot (hTeq ▸ hT'S₂)
    simp only [h1, h2, ↓reduceIte] at hv
    exact p.swap_ne_self (activeTrees_mem_pair H L (hS₁ hT) huT) hv
  · by_contra hnot
    obtain ⟨u, huT⟩ := activeTrees_nonempty H L (hS₂ hT)
    have hv := congr_arg (fun y : ListColoring H L => y.val u) heq
    dsimp only [flipTrees] at hv
    have h2 : ∃ T' ∈ S₂, u ∈ T' := ⟨T, hT, huT⟩
    have h1 : ¬ ∃ T' ∈ S₁, u ∈ T' := by
      rintro ⟨T', hT'S₁, huT'⟩
      have hTeq : T' = T := by
        by_contra hne
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hS₁ hT'S₁) (hS₂ hT) hne) huT' huT
      exact hnot (hTeq ▸ hT'S₁)
    simp only [h1, h2, ↓reduceIte] at hv
    exact p.swap_ne_self (activeTrees_mem_pair H L (hS₂ hT) huT) hv.symm

/-! ### 4. Cube partition, canonical cube map, and forest operators -/

def CubeRel (p : ColorPair q) (x y : ListColoring H L) : Prop :=
  ∃ (S : Finset (Finset V)) (hS : S ⊆ activeTrees H L p x), y = flipTrees H L p x S hS

lemma cubeRel_refl (p : ColorPair q) (x : ListColoring H L) : CubeRel H L p x x :=
  ⟨∅, Finset.empty_subset _, (flipTrees_empty H L p x).symm⟩

lemma cubeRel_symm {p : ColorPair q} {x y : ListColoring H L} (h : CubeRel H L p x y) :
    CubeRel H L p y x := by
  obtain ⟨S, hS, rfl⟩ := h
  refine ⟨S, by rw [activeTrees_flipTrees]; exact hS, ?_⟩
  rw [flipTrees_flipTrees]
  exact ((flipTrees_congr H L p x _ (Finset.empty_subset _) (by simp)).trans
    (flipTrees_empty H L p x)).symm

lemma cubeRel_trans {p : ColorPair q} {x y z : ListColoring H L}
    (h1 : CubeRel H L p x y) (h2 : CubeRel H L p y z) : CubeRel H L p x z := by
  obtain ⟨S₁, hS₁, rfl⟩ := h1
  obtain ⟨S₂, hS₂, rfl⟩ := h2
  refine ⟨symmDiff S₁ S₂, ?_, ?_⟩
  · rw [activeTrees_flipTrees] at hS₂
    intro T hT
    rcases Finset.mem_symmDiff.mp hT with ⟨h, _⟩ | ⟨h, _⟩
    · exact hS₁ h
    · exact hS₂ h
  · exact flipTrees_flipTrees H L p x S₁ S₂ hS₁ hS₂

lemma activeTrees_eq_of_cubeRel {p : ColorPair q} {x y : ListColoring H L}
    (h : CubeRel H L p x y) : activeTrees H L p y = activeTrees H L p x := by
  obtain ⟨S, hS, rfl⟩ := h
  exact activeTrees_flipTrees H L p x S hS

noncomputable def cubeOf (p : ColorPair q) (x : ListColoring H L) : Finset (ListColoring H L) :=
  Finset.univ.filter (CubeRel H L p x)

lemma mem_cubeOf_self (p : ColorPair q) (x : ListColoring H L) : x ∈ cubeOf H L p x := by
  simp [cubeOf, cubeRel_refl]

lemma cubeOf_eq_of_mem {p : ColorPair q} {x y : ListColoring H L} (hy : y ∈ cubeOf H L p x) :
    cubeOf H L p y = cubeOf H L p x := by
  simp only [cubeOf, Finset.mem_filter, Finset.mem_univ, true_and] at hy
  ext z
  simp only [cubeOf, Finset.mem_filter, Finset.mem_univ, true_and]
  exact ⟨fun h => cubeRel_trans H L hy h, fun h => cubeRel_trans H L (cubeRel_symm H L hy) h⟩

noncomputable def cubes (p : ColorPair q) : Finset (Finset (ListColoring H L)) :=
  Finset.univ.image (cubeOf H L p)

lemma cubes_pairwiseDisjoint (p : ColorPair q) :
    (cubes H L p : Set (Finset (ListColoring H L))).PairwiseDisjoint id := by
  intro O₁ hO₁ O₂ hO₂ hne
  change Disjoint O₁ O₂
  rw [Finset.disjoint_left]
  intro z hz₁ hz₂
  obtain ⟨x₁, _, rfl⟩ := Finset.mem_image.mp hO₁
  obtain ⟨x₂, _, rfl⟩ := Finset.mem_image.mp hO₂
  apply hne
  rw [← cubeOf_eq_of_mem H L hz₁, ← cubeOf_eq_of_mem H L hz₂]

lemma biUnion_cubes (p : ColorPair q) :
    (cubes H L p).biUnion id = Finset.univ := by
  ext x
  simp only [Finset.mem_biUnion, id_eq, Finset.mem_univ, iff_true]
  exact ⟨cubeOf H L p x, Finset.mem_image_of_mem _ (Finset.mem_univ x), mem_cubeOf_self H L p x⟩

lemma sum_eq_sum_cubes (p : ColorPair q) (g : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, g x = ∑ O ∈ cubes H L p, ∑ x ∈ O, g x := by
  conv_lhs => rw [← biUnion_cubes H L p]
  rw [Finset.sum_biUnion (cubes_pairwiseDisjoint H L p)]
  rfl

/-- Canonical bijection from `({T // T ∈ activeTrees H L p x} → Bool)` onto `cubeOf H L p x`. -/
noncomputable def cubeMap (p : ColorPair q) (x : ListColoring H L)
    (b : {T : Finset V // T ∈ activeTrees H L p x} → Bool) : ListColoring H L :=
  flipTrees H L p x
    ((Finset.univ.filter fun T : {T // T ∈ activeTrees H L p x} => b T = true).map
      ⟨Subtype.val, Subtype.val_injective⟩)
    (by
      intro T hT
      simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
        Function.Embedding.coeFn_mk] at hT
      obtain ⟨⟨T', hT'⟩, _, rfl⟩ := hT
      exact hT')

lemma cubeMap_false (p : ColorPair q) (x : ListColoring H L) :
    cubeMap H L p x (fun _ => false) = x := by
  unfold cubeMap
  exact (flipTrees_congr H L p x _ (Finset.empty_subset _) (by simp)).trans
    (flipTrees_empty H L p x)

lemma activeTrees_cubeMap (p : ColorPair q) (x : ListColoring H L)
    (b : {T // T ∈ activeTrees H L p x} → Bool) :
    activeTrees H L p (cubeMap H L p x b) = activeTrees H L p x :=
  activeTrees_flipTrees H L p x _ _

lemma cubeMap_mem_cubeOf (p : ColorPair q) (x : ListColoring H L)
    (b : {T // T ∈ activeTrees H L p x} → Bool) :
    cubeMap H L p x b ∈ cubeOf H L p x := by
  simp only [cubeOf, Finset.mem_filter, Finset.mem_univ, true_and]
  exact ⟨_, _, rfl⟩

lemma cubeMap_injective (p : ColorPair q) (x : ListColoring H L) :
    Function.Injective (cubeMap H L p x) := by
  intro b₁ b₂ heq
  have hS := flipTrees_injective H L p x _ _ heq
  ext T
  have hmem := Finset.ext_iff.mp hS T.1
  simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
    Function.Embedding.coeFn_mk, Subtype.exists, exists_and_right, exists_eq_right] at hmem
  cases hb1 : b₁ T <;> cases hb2 : b₂ T
  · rfl
  · exfalso; have := hmem.mpr ⟨T.2, hb2⟩; simp [hb1] at this
  · exfalso; have := hmem.mp ⟨T.2, hb1⟩; simp [hb2] at this
  · rfl

lemma cubeMap_surjective (p : ColorPair q) (x : ListColoring H L)
    {y : ListColoring H L} (hy : y ∈ cubeOf H L p x) :
    ∃ b : {T // T ∈ activeTrees H L p x} → Bool, cubeMap H L p x b = y := by
  simp only [cubeOf, Finset.mem_filter, Finset.mem_univ, true_and] at hy
  obtain ⟨S, hS, rfl⟩ := hy
  refine ⟨fun T => decide (T.1 ∈ S), ?_⟩
  unfold cubeMap
  congr 1
  ext T
  simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
    Function.Embedding.coeFn_mk, decide_eq_true_eq, Subtype.exists, exists_and_right,
    exists_eq_right]
  exact ⟨fun ⟨_, h⟩ => h, fun h => ⟨hS h, h⟩⟩

lemma sum_cubeOf_eq_sum_bool (p : ColorPair q) (x : ListColoring H L)
    (g : ListColoring H L → ℝ) :
    ∑ y ∈ cubeOf H L p x, g y =
      ∑ b : {T // T ∈ activeTrees H L p x} → Bool, g (cubeMap H L p x b) := by
  symm
  refine Finset.sum_bij (fun b _ => cubeMap H L p x b) ?_ ?_ ?_ ?_
  · intro b _; exact cubeMap_mem_cubeOf H L p x b
  · intro b₁ _ b₂ _ h; exact cubeMap_injective H L p x h
  · intro y hy
    obtain ⟨b, rfl⟩ := cubeMap_surjective H L p x hy
    exact ⟨b, Finset.mem_univ b, rfl⟩
  · intro b _; rfl

lemma cubeOf_card (p : ColorPair q) (x : ListColoring H L) :
    (cubeOf H L p x).card = 2 ^ (activeTrees H L p x).card := by
  have h1 : ((cubeOf H L p x).card : ℝ) = ((2 ^ (activeTrees H L p x).card : ℕ) : ℝ) := by
    have hsum := sum_cubeOf_eq_sum_bool H L p x (fun _ => (1 : ℝ))
    simp only [Finset.sum_const, nsmul_eq_mul, mul_one, Finset.card_univ, Fintype.card_fun,
      Fintype.card_bool, Fintype.card_coe] at hsum
    exact hsum
  exact_mod_cast h1

lemma cubeMap_val_mem (p : ColorPair q) (x : ListColoring H L)
    (b : {T // T ∈ activeTrees H L p x} → Bool) {T : Finset V} (hT : T ∈ activeTrees H L p x)
    {u : V} (hu : u ∈ T) :
    (cubeMap H L p x b).val u = if b ⟨T, hT⟩ then p.swap (x.val u) else x.val u := by
  unfold cubeMap flipTrees
  dsimp only
  have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T // T ∈ activeTrees H L p x} => b T' = true).map
      ⟨Subtype.val, Subtype.val_injective⟩, u ∈ T') ↔ b ⟨T, hT⟩ = true := by
    constructor
    · rintro ⟨T', hT'mem, huT'⟩
      simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
        Function.Embedding.coeFn_mk] at hT'mem
      obtain ⟨⟨T'', hT''⟩, hb'', rfl⟩ := hT'mem
      have hTeq : T'' = T := by
        by_contra hne
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L hT'' hT hne) huT' hu
      subst hTeq
      exact hb''
    · intro hb
      refine ⟨T, ?_, hu⟩
      simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
        Function.Embedding.coeFn_mk]
      exact ⟨⟨T, hT⟩, hb, rfl⟩
  by_cases hb : b ⟨T, hT⟩ = true
  · rw [if_pos (hiff.mpr hb), if_pos hb]
  · rw [if_neg (mt hiff.mp hb), if_neg hb]

lemma cubeMap_val_not_mem (p : ColorPair q) (x : ListColoring H L)
    (b : {T // T ∈ activeTrees H L p x} → Bool) {u : V}
    (hu : ∀ T ∈ activeTrees H L p x, u ∉ T) :
    (cubeMap H L p x b).val u = x.val u := by
  unfold cubeMap flipTrees
  dsimp only
  rw [if_neg]
  rintro ⟨T', hT'mem, huT'⟩
  simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
    Function.Embedding.coeFn_mk] at hT'mem
  obtain ⟨⟨T'', hT''⟩, _, rfl⟩ := hT'mem
  exact hu T'' hT'' huT'

lemma cubeMap_shift_aux (p : ColorPair q) (x y : ListColoring H L)
    (c b' : {T // T ∈ activeTrees H L p x} → Bool)
    (b : {T // T ∈ activeTrees H L p y} → Bool)
    (hy : y = cubeMap H L p x c)
    (hact : activeTrees H L p y = activeTrees H L p x)
    (hb : ∀ T (h1 : T ∈ activeTrees H L p y) (h2 : T ∈ activeTrees H L p x), b ⟨T, h1⟩ = b' ⟨T, h2⟩) :
    cubeMap H L p y b = cubeMap H L p x (fun T => xor (b' T) (c T)) := by
  apply ListColoring.ext
  intro u
  have hy_val : y.val u = (cubeMap H L p x c).val u := congr_arg (fun z => z.val u) hy
  by_cases hu : ∃ T ∈ activeTrees H L p x, u ∈ T
  · obtain ⟨T, hT, huT⟩ := hu
    have hT' : T ∈ activeTrees H L p y := hact.symm ▸ hT
    rw [cubeMap_val_mem H L p y b hT' huT, hy_val,
      cubeMap_val_mem H L p x c hT huT,
      cubeMap_val_mem H L p x _ hT huT, hb T hT' hT]
    cases b' ⟨T, hT⟩ <;> cases c ⟨T, hT⟩ <;> simp
  · push Not at hu
    have hu' : ∀ T ∈ activeTrees H L p y, u ∉ T := fun T hT => hu T (hact ▸ hT)
    rw [cubeMap_val_not_mem H L p y b hu', hy_val,
      cubeMap_val_not_mem H L p x c hu,
      cubeMap_val_not_mem H L p x _ hu]

/-! ### 5. Pair operators `pairOp`, full generator `forestOp`, currents, and `phi` -/

def treeMass (w : V → ℝ) (T : Finset V) : ℝ := ∑ i ∈ T, w i

def treeSpare (H : MultiGraph V) (L : V → Finset (Fin q)) (T : Finset V) : ℤ :=
  ∑ i ∈ T, spare H L i

noncomputable def pairOp (w : V → ℝ) (p : ColorPair q)
    (f : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
    (fun b => f (cubeMap H L p x b)) (fun _ => false)

noncomputable def forestOp (w : V → ℝ) (f : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  ∑ p : ColorPair q, pairOp H L w p f x

private def subtypeCastEquiv {α : Type*} {s t : Finset α} (h : s = t) :
    {a // a ∈ s} ≃ {a // a ∈ t} where
  toFun a := ⟨a.1, h ▸ a.2⟩
  invFun b := ⟨b.1, h.symm ▸ b.2⟩
  left_inv := fun ⟨_, _⟩ => rfl
  right_inv := fun ⟨_, _⟩ => rfl

private lemma subtypeCastEquiv_val {α : Type*} {s t : Finset α} (h : s = t) (a : {a // a ∈ s}) :
    (subtypeCastEquiv h a).1 = a.1 := rfl

private lemma subtypeCastEquiv_symm_val {α : Type*} {s t : Finset α} (h : s = t) (b : {a // a ∈ t}) :
    ((subtypeCastEquiv h).symm b).1 = b.1 := rfl

/-- `pairOp` evaluated at `cubeMap H L p x b` equals `BooleanCube.cubeOp` at `b`! -/
lemma pairOp_cubeMap (w : V → ℝ) (p : ColorPair q) (f : ListColoring H L → ℝ)
    (x : ListColoring H L) (b : {T // T ∈ activeTrees H L p x} → Bool) :
    pairOp H L w p f (cubeMap H L p x b) =
      BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
        (fun y => f (cubeMap H L p x y)) b := by
  unfold pairOp
  set y₀ := cubeMap H L p x b with hy₀
  have hact : activeTrees H L p y₀ = activeTrees H L p x := activeTrees_cubeMap H L p x b
  let e := subtypeCastEquiv hact
  have hfunc : (fun y => f (cubeMap H L p y₀ y)) =
      (fun y => (fun z => f (cubeMap H L p x (fun T => xor (z T) (b T)))) (y ∘ e.symm)) := by
    ext y
    apply congr_arg f
    exact cubeMap_shift_aux H L p x y₀ b (y ∘ e.symm) y hy₀ hact (fun T h1 h2 =>
      congr_arg y (Subtype.ext (subtypeCastEquiv_symm_val hact ⟨T, h2⟩).symm))
  have hmass : (fun T : {T // T ∈ activeTrees H L p y₀} => treeMass w T.1) =
      (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1) ∘ e :=
    funext fun T => congr_arg (treeMass w) (subtypeCastEquiv_val hact T).symm
  rw [hfunc, hmass]
  have hreind := BooleanCube.cubeOp_reindex e
    (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
    (fun z => f (cubeMap H L p x (fun T => xor (z T) (b T)))) (fun _ => false)
  have hxor := BooleanCube.cubeOp_xor_invariance
    (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1) b
    (fun y => f (cubeMap H L p x y)) (fun _ => false)
  rw [hreind]
  have hfalse : ((fun _ : {T // T ∈ activeTrees H L p y₀} => false) ∘ e.symm) = (fun _ => false) :=
    rfl
  rw [hfalse, hxor]
  congr 1; ext T; simp

/-- Pointwise tree-current weighted sum on the cube of `x` (invariant under `CubeRel`!). -/
noncomputable def cubeWeightedCurrent (w : V → ℝ) (p : ColorPair q)
    (weight : Finset V → ℝ) (f : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  ∑ T : {T // T ∈ activeTrees H L p x},
    weight T.1 * BooleanCube.cubeCurrent
      (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
      (fun b => f (cubeMap H L p x b)) T

lemma cubeWeightedCurrent_cubeMap (w : V → ℝ) (p : ColorPair q)
    (weight : Finset V → ℝ) (f : ListColoring H L → ℝ)
    (x : ListColoring H L) (b : {T // T ∈ activeTrees H L p x} → Bool) :
    cubeWeightedCurrent H L w p weight f (cubeMap H L p x b) =
      cubeWeightedCurrent H L w p weight f x := by
  unfold cubeWeightedCurrent
  set y₀ := cubeMap H L p x b with hy₀
  have hact : activeTrees H L p y₀ = activeTrees H L p x := activeTrees_cubeMap H L p x b
  let e := subtypeCastEquiv hact
  have hfunc : (fun y => f (cubeMap H L p y₀ y)) =
      (fun y => (fun z => f (cubeMap H L p x (fun T' => xor (z T') (b T')))) (y ∘ e.symm)) := by
    ext y
    apply congr_arg f
    exact cubeMap_shift_aux H L p x y₀ b (y ∘ e.symm) y hy₀ hact (fun T h1 h2 =>
      congr_arg y (Subtype.ext (subtypeCastEquiv_symm_val hact ⟨T, h2⟩).symm))
  have hmass : (fun T' : {T // T ∈ activeTrees H L p y₀} => treeMass w T'.1) =
      (fun T' : {T // T ∈ activeTrees H L p x} => treeMass w T'.1) ∘ e :=
    funext fun T' => congr_arg (treeMass w) (subtypeCastEquiv_val hact T').symm
  refine Fintype.sum_equiv e _ _ (fun T => ?_)
  rw [congr_arg weight (subtypeCastEquiv_val hact T).symm]
  congr 1
  rw [hfunc, hmass]
  have hreind := BooleanCube.cubeCurrent_reindex e
    (fun T' : {T // T ∈ activeTrees H L p x} => treeMass w T'.1)
    (fun z => f (cubeMap H L p x (fun T' => xor (z T') (b T')))) T
  have hxor := BooleanCube.cubeCurrent_xor_invariance
    (fun T' : {T // T ∈ activeTrees H L p x} => treeMass w T'.1) b
    (fun y => f (cubeMap H L p x y)) (e T)
  exact hreind.trans hxor

/-- Global weighted current sum for a single pair `p`, summed over all cubes (divided by cube size). -/
noncomputable def pairWeightedSum (w : V → ℝ) (p : ColorPair q)
    (weight : Finset V → ℝ) (f : ListColoring H L → ℝ) : ℝ :=
  ∑ x : ListColoring H L,
    cubeWeightedCurrent H L w p weight f x / ((2 : ℝ) ^ (activeTrees H L p x).card)

lemma pairWeightedSum_eq_sum_cubes (w : V → ℝ) (p : ColorPair q)
    (weight : Finset V → ℝ) (f : ListColoring H L → ℝ) :
    pairWeightedSum H L w p weight f =
      ∑ O ∈ cubes H L p,
        if hO : O.Nonempty then cubeWeightedCurrent H L w p weight f hO.choose else 0 := by
  unfold pairWeightedSum
  rw [sum_eq_sum_cubes H L p]
  apply Finset.sum_congr rfl
  intro O hO
  obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
  have hne : (cubeOf H L p x₀).Nonempty := ⟨x₀, mem_cubeOf_self H L p x₀⟩
  rw [dif_pos hne]
  let x₁ := hne.choose
  have hx₁ : x₁ ∈ cubeOf H L p x₀ := hne.choose_spec
  have hcube_eq : cubeOf H L p x₀ = cubeOf H L p x₁ := (cubeOf_eq_of_mem H L hx₁).symm
  conv_lhs => rw [hcube_eq]
  rw [sum_cubeOf_eq_sum_bool]
  have hconst : ∀ b : {T // T ∈ activeTrees H L p x₁} → Bool,
      cubeWeightedCurrent H L w p weight f (cubeMap H L p x₁ b) /
          ((2 : ℝ) ^ (activeTrees H L p (cubeMap H L p x₁ b)).card) =
        cubeWeightedCurrent H L w p weight f x₁ / ((2 : ℝ) ^ (activeTrees H L p x₁).card) := by
    intro b
    rw [cubeWeightedCurrent_cubeMap, activeTrees_cubeMap]
  simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_fun, Fintype.card_bool,
    Fintype.card_coe, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
  have hpos : ((2 : ℝ) ^ (activeTrees H L p x₁).card) ≠ 0 := by positivity
  field_simp
  rfl

lemma sum_cube_pairWeighted (w : V → ℝ) (p : ColorPair q)
    (weight : Finset V → ℝ) (f : ListColoring H L → ℝ) (x₀ : ListColoring H L) :
    ∑ x ∈ cubeOf H L p x₀,
        cubeWeightedCurrent H L w p weight f x / ((2 : ℝ) ^ (activeTrees H L p x).card) =
      cubeWeightedCurrent H L w p weight f x₀ := by
  rw [sum_cubeOf_eq_sum_bool]
  have hconst : ∀ b : {T // T ∈ activeTrees H L p x₀} → Bool,
      cubeWeightedCurrent H L w p weight f (cubeMap H L p x₀ b) /
          ((2 : ℝ) ^ (activeTrees H L p (cubeMap H L p x₀ b)).card) =
        cubeWeightedCurrent H L w p weight f x₀ / ((2 : ℝ) ^ (activeTrees H L p x₀).card) := by
    intro b
    rw [cubeWeightedCurrent_cubeMap, activeTrees_cubeMap]
  simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_fun, Fintype.card_bool,
    Fintype.card_coe, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat]
  have hpos : ((2 : ℝ) ^ (activeTrees H L p x₀).card) ≠ 0 := by positivity
  field_simp

noncomputable def pairCurrent (w : V → ℝ) (p : ColorPair q)
    (f : ListColoring H L → ℝ) (i : V) : ℝ :=
  pairWeightedSum H L w p (fun T => if i ∈ T then 1 else 0) f

noncomputable def totalCurrent (w : V → ℝ) (f : ListColoring H L → ℝ) (i : V) : ℝ :=
  ∑ p : ColorPair q, pairCurrent H L w p f i

noncomputable def pairPhi (w : V → ℝ) (p : ColorPair q) (f : ListColoring H L → ℝ) : ℝ :=
  pairWeightedSum H L w p (fun T => (treeSpare H L T : ℝ)) f

noncomputable def phi (w : V → ℝ) (f : ListColoring H L → ℝ) : ℝ :=
  ∑ p : ColorPair q, pairPhi H L w p f

/-! ### 6. Fundamental identities: distinct subset sums, inner product, norm², spare formula -/

lemma treeMass_injective_of_linearIndependent {w : V → ℝ} (hw : LinearIndependent ℚ w)
    {T₁ T₂ : Finset V} (h : treeMass w T₁ = treeMass w T₂) : T₁ = T₂ := by
  have hlin : ∑ v : V, ((if v ∈ T₁ then (1 : ℚ) else 0) - (if v ∈ T₂ then 1 else 0)) • w v = 0 := by
    simp only [sub_smul, Finset.sum_sub_distrib]
    have hsum : ∀ T : Finset V, ∑ v : V, (if v ∈ T then (1 : ℚ) else 0) • w v = treeMass w T := by
      intro T
      unfold treeMass
      simp only [ite_smul, one_smul, zero_smul, Finset.sum_ite_mem, Finset.univ_inter]
    rw [hsum T₁, hsum T₂, h, sub_self]
  have h0 := (Fintype.linearIndependent_iff.mp hw) _ hlin
  ext v
  have hv := h0 v
  by_cases h1 : v ∈ T₁ <;> by_cases h2 : v ∈ T₂ <;> simp_all

lemma treeMass_injective_on_activeTrees {w : V → ℝ}
    (hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂)
    (p : ColorPair q) (x : ListColoring H L) :
    Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1) := by
  intro T₁ T₂ h
  ext1
  exact hw_inj (activeTrees_nonempty H L T₁.2) (activeTrees_nonempty H L T₂.2) h

lemma pairWeightedSum_add (w : V → ℝ) (p : ColorPair q) (g₁ g₂ : Finset V → ℝ)
    (f : ListColoring H L → ℝ) :
    pairWeightedSum H L w p (fun T => g₁ T + g₂ T) f =
      pairWeightedSum H L w p g₁ f + pairWeightedSum H L w p g₂ f := by
  unfold pairWeightedSum cubeWeightedCurrent
  simp_rw [add_mul, Finset.sum_add_distrib, add_div, Finset.sum_add_distrib]

lemma pairWeightedSum_sub (w : V → ℝ) (p : ColorPair q) (g₁ g₂ : Finset V → ℝ)
    (f : ListColoring H L → ℝ) :
    pairWeightedSum H L w p (fun T => g₁ T - g₂ T) f =
      pairWeightedSum H L w p g₁ f - pairWeightedSum H L w p g₂ f := by
  unfold pairWeightedSum cubeWeightedCurrent
  simp_rw [sub_mul, Finset.sum_sub_distrib, sub_div, Finset.sum_sub_distrib]

lemma pairWeightedSum_smul (w : V → ℝ) (p : ColorPair q) (c : ℝ) (g : Finset V → ℝ)
    (f : ListColoring H L → ℝ) :
    pairWeightedSum H L w p (fun T => c * g T) f = c * pairWeightedSum H L w p g f := by
  unfold pairWeightedSum cubeWeightedCurrent
  simp_rw [mul_assoc, ← Finset.mul_sum, mul_div_assoc, ← Finset.mul_sum]

lemma pairWeightedSum_linear_vertex (w : V → ℝ) (p : ColorPair q) (a : V → ℝ)
    (f : ListColoring H L → ℝ) :
    pairWeightedSum H L w p (fun T => ∑ i ∈ T, a i) f =
      ∑ i : V, a i * pairCurrent H L w p f i := by
  unfold pairCurrent
  unfold pairWeightedSum cubeWeightedCurrent
  have hrhs : ∀ i : V, a i * ∑ x : ListColoring H L,
      (∑ T : {T // T ∈ activeTrees H L p x},
        (if i ∈ T.1 then (1 : ℝ) else 0) * BooleanCube.cubeCurrent
          (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
          (fun b => f (cubeMap H L p x b)) T) / ((2 : ℝ) ^ (activeTrees H L p x).card) =
      ∑ x : ListColoring H L,
        (∑ T : {T // T ∈ activeTrees H L p x},
          (if i ∈ T.1 then a i else 0) * BooleanCube.cubeCurrent
            (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
            (fun b => f (cubeMap H L p x b)) T) / ((2 : ℝ) ^ (activeTrees H L p x).card) := by
    intro i
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro x _
    rw [← mul_div_assoc, Finset.mul_sum]
    congr 1
    apply Finset.sum_congr rfl
    intro T _
    split_ifs <;> ring
  rw [Finset.sum_congr rfl (fun i _ => hrhs i), Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro x _
  rw [← Finset.sum_div]
  congr 1
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro T _
  rw [← Finset.sum_mul]
  congr 1
  simp [Finset.sum_ite_mem]

lemma pairPhi_eq_sum_spare_current (w : V → ℝ) (p : ColorPair q) (f : ListColoring H L → ℝ) :
    pairPhi H L w p f = ∑ i : V, (spare H L i : ℝ) * pairCurrent H L w p f i := by
  unfold pairPhi treeSpare
  have : (fun T : Finset V => ((∑ i ∈ T, spare H L i : ℤ) : ℝ)) =
      fun T => ∑ i ∈ T, (spare H L i : ℝ) := by
    ext T; simp
  rw [this]
  exact pairWeightedSum_linear_vertex H L w p (fun i => (spare H L i : ℝ)) f

lemma phi_eq_sum_spare_totalCurrent (w : V → ℝ) (f : ListColoring H L → ℝ) :
    phi H L w f = ∑ i : V, (spare H L i : ℝ) * totalCurrent H L w f i := by
  unfold phi totalCurrent
  simp_rw [pairPhi_eq_sum_spare_current, Finset.mul_sum]
  exact Finset.sum_comm

lemma pairOp_inner (w : V → ℝ)
    (hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂)
    (p : ColorPair q) (f : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, f x * pairOp H L w p f x =
      ∑ i : V, w i * pairCurrent H L w p f i := by
  rw [← pairWeightedSum_linear_vertex H L w p w f]
  rw [sum_eq_sum_cubes H L p, pairWeightedSum_eq_sum_cubes]
  apply Finset.sum_congr rfl
  intro O hO
  obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
  have hne : (cubeOf H L p x₀).Nonempty := ⟨x₀, mem_cubeOf_self H L p x₀⟩
  rw [dif_pos hne]
  let x₁ := hne.choose
  have hx₁ : x₁ ∈ cubeOf H L p x₀ := hne.choose_spec
  conv_lhs => rw [(cubeOf_eq_of_mem H L hx₁).symm]
  rw [sum_cubeOf_eq_sum_bool]
  simp_rw [pairOp_cubeMap]
  exact BooleanCube.cubeOp_inner _ (treeMass_injective_on_activeTrees H L hw_inj p x₁) _

lemma forestOp_inner (w : V → ℝ)
    (hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂)
    (f : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, f x * forestOp H L w f x =
      ∑ i : V, w i * totalCurrent H L w f i := by
  unfold forestOp totalCurrent
  simp_rw [Finset.mul_sum]
  rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro p _
  exact pairOp_inner H L w hw_inj p f

lemma pairOp_norm_sq (w : V → ℝ)
    (hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂)
    (p : ColorPair q) (f : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, pairOp H L w p f x ^ 2 =
      pairWeightedSum H L w p (fun _ => 1) f := by
  rw [sum_eq_sum_cubes H L p, pairWeightedSum_eq_sum_cubes]
  apply Finset.sum_congr rfl
  intro O hO
  obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
  have hne : (cubeOf H L p x₀).Nonempty := ⟨x₀, mem_cubeOf_self H L p x₀⟩
  rw [dif_pos hne]
  let x₁ := hne.choose
  have hx₁ : x₁ ∈ cubeOf H L p x₀ := hne.choose_spec
  conv_lhs => rw [(cubeOf_eq_of_mem H L hx₁).symm]
  rw [sum_cubeOf_eq_sum_bool]
  simp_rw [pairOp_cubeMap]
  unfold cubeWeightedCurrent
  simp only [one_mul]
  exact BooleanCube.cubeOp_norm_sq _ (treeMass_injective_on_activeTrees H L hw_inj p x₁) _

lemma pairCurrent_nonneg (w : V → ℝ) (p : ColorPair q) (f : ListColoring H L → ℝ) (i : V) :
    0 ≤ pairCurrent H L w p f i := by
  unfold pairCurrent pairWeightedSum cubeWeightedCurrent BooleanCube.cubeCurrent
  apply Finset.sum_nonneg; intro x _
  apply div_nonneg _ (by positivity)
  apply Finset.sum_nonneg; intro T _
  apply mul_nonneg (by dsimp only; split_ifs <;> norm_num)
  apply Finset.sum_nonneg; intro I _
  split_ifs <;> positivity

lemma totalCurrent_nonneg (w : V → ℝ) (f : ListColoring H L → ℝ) (i : V) :
    0 ≤ totalCurrent H L w f i :=
  Finset.sum_nonneg fun p _ => pairCurrent_nonneg H L w p f i

lemma pairCurrent_eq_zero_of_card_le_one (w : V → ℝ) (p : ColorPair q)
    (f : ListColoring H L → ℝ) {i : V} (hi : (L i).card ≤ 1) :
    pairCurrent H L w p f i = 0 := by
  unfold pairCurrent pairWeightedSum cubeWeightedCurrent
  apply Finset.sum_eq_zero; intro x _
  rw [div_eq_zero_iff]; left
  apply Finset.sum_eq_zero; intro T _
  by_cases hiT : i ∈ T.1
  · exfalso
    have hact := (Finset.mem_filter.mp T.2).2.2 i hiT
    have hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ L i := by
      intro c hc
      simp only [Finset.mem_insert, Finset.mem_singleton] at hc
      rcases hc with rfl | rfl
      · exact hact.1
      · exact hact.2
    have hcard : 2 ≤ (L i).card := by
      calc 2 = ({p.1.1, p.1.2} : Finset (Fin q)).card := by
              rw [Finset.card_pair p.ne]
        _ ≤ (L i).card := Finset.card_le_card hsub
    omega
  · simp [hiT]

lemma totalCurrent_eq_zero_of_card_le_one (w : V → ℝ) (f : ListColoring H L → ℝ)
    {i : V} (hi : (L i).card ≤ 1) :
    totalCurrent H L w f i = 0 :=
  Finset.sum_eq_zero fun p _ => pairCurrent_eq_zero_of_card_le_one H L w p f hi

/-- Key tree identity: for any active `p`-tree `T`,
`σ_T - 2 = ∑_{i ∈ T} |L_i \ p| - |∂T|`. -/
lemma activeTree_spare_sub_two {p : ColorPair q} {x : ListColoring H L} {T : Finset V}
    (hT : T ∈ activeTrees H L p x) :
    treeSpare H L T - 2 =
      ((∑ i ∈ T, ((L i).filter fun c => ¬ p.mem c).card : ℕ) : ℤ) -
        ((∑ i ∈ T, ∑ j ∈ Tᶜ, H.edgeMult i j : ℕ) : ℤ) := by
  have hne : T.Nonempty := activeTrees_nonempty H L hT
  have hact := (Finset.mem_filter.mp hT).2
  have hlist : ∀ i ∈ T, (L i).card = ((L i).filter fun c => ¬ p.mem c).card + 2 := by
    intro i hi
    have hp := hact.2 i hi
    have hpart := Finset.card_filter_add_card_filter_not (s := L i) (p := fun c => p.mem c)
    have hfilt : (L i).filter (fun c => p.mem c) = {p.1.1, p.1.2} := by
      ext c
      rw [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
      exact ⟨fun ⟨_, h⟩ => h, fun h => ⟨by rcases h with rfl | rfl <;> [exact hp.1; exact hp.2], h⟩⟩
    rw [hfilt, Finset.card_pair p.ne] at hpart
    omega
  have hdeg : ∀ i ∈ T, H.deg i = (∑ j ∈ T, H.edgeMult i j) + ∑ j ∈ Tᶜ, H.edgeMult i j := by
    intro i _
    unfold MultiGraph.deg
    rw [← Finset.sum_union disjoint_compl_right, Finset.union_compl]
  have hsum_list : ∑ i ∈ T, (L i).card =
      (∑ i ∈ T, ((L i).filter fun c => ¬ p.mem c).card) + 2 * T.card := by
    rw [Finset.sum_congr rfl hlist, Finset.sum_add_distrib, Finset.sum_const, smul_eq_mul]
    ring
  have hsum_deg : ∑ i ∈ T, H.deg i =
      2 * (T.card - 1) + ∑ i ∈ T, ∑ j ∈ Tᶜ, H.edgeMult i j := by
    rw [Finset.sum_congr rfl hdeg, Finset.sum_add_distrib]
    congr 1
    exact hact.1
  have hcard1 : 1 ≤ T.card := Finset.card_pos.mpr hne
  unfold treeSpare spare
  simp only [Finset.sum_sub_distrib, ← Nat.cast_sum]
  rw [hsum_list, hsum_deg]
  omega

end Components

end MultigraphColoring
end Mod_MultigraphColoring

section Mod_ForestCurvature3A

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature3

/-! ### 1. Eliminating size-2 lists by attaching pinned leaves -/

section ElimSizeTwo

variable {V : Type} [Fintype V]

/-- Pick a positive real outside the ℚ-span of `w` so `Option.elim' r w` is ℚ-linearly independent. -/
lemma exists_pos_not_in_span_rat (w : V → ℝ) (hwli : LinearIndependent ℚ w) :
    ∃ r : ℝ, 0 < r ∧ LinearIndependent ℚ (Option.elim' r w) := by
  let spanS : Set ℝ := (Submodule.span ℚ (Set.range w) : Set ℝ)
  have hcount : spanS.Countable := by
    let f : (V → ℚ) →ₗ[ℚ] ℝ := Fintype.linearCombination ℚ w
    have hsub : spanS ⊆ Set.range f := by
      intro x hx
      dsimp only [spanS] at hx
      rw [SetLike.mem_coe, Submodule.mem_span_range_iff_exists_fun] at hx
      obtain ⟨c, rfl⟩ := hx
      exact ⟨c, rfl⟩
    exact (Set.countable_range f).mono hsub
  have huncount : ¬ (Set.Ioo (0 : ℝ) 1).Countable := by
    intro hc
    exact not_le.mpr (by
      rw [Cardinal.mk_Ioo_real (by norm_num : (0 : ℝ) < 1)]
      exact Cardinal.aleph0_lt_continuum) (Cardinal.le_aleph0_iff_set_countable.mpr hc)
  have hex : ∃ r ∈ Set.Ioo (0 : ℝ) 1, r ∉ spanS := by
    by_contra hsub; push Not at hsub; exact huncount (hcount.mono hsub)
  obtain ⟨r, ⟨hr0, _⟩, hrnot⟩ := hex
  refine ⟨r, hr0, ?_⟩
  rw [Fintype.linearIndependent_iff]
  intro c hc
  rw [Fintype.sum_option] at hc
  have hcn : c none = 0 := by
    by_contra hne
    have hneR : (c none : ℝ) ≠ 0 := Rat.cast_ne_zero.mpr hne
    have hr_eq : r = ∑ v : V, (-(c none)⁻¹ * c (some v)) • w v := by
      have hc' : (c none : ℝ) * r + ∑ v : V, (c (some v) : ℝ) * w v = 0 := by
        simpa [Rat.smul_def] using hc
      have h1 : (c none : ℝ) * r = -(∑ v : V, (c (some v) : ℝ) * w v) := by linarith
      calc r = (c none : ℝ)⁻¹ * ((c none : ℝ) * r) := by field_simp
        _ = (c none : ℝ)⁻¹ * -(∑ v : V, (c (some v) : ℝ) * w v) := by rw [h1]
        _ = ∑ v : V, (-(c none)⁻¹ * c (some v)) • w v := by
            simp only [Rat.smul_def, Rat.cast_mul, Rat.cast_neg, Rat.cast_inv]
            rw [mul_neg, Finset.mul_sum, ← Finset.sum_neg_distrib]
            apply Finset.sum_congr rfl; intro v _; ring
    apply hrnot
    rw [hr_eq]
    exact Submodule.sum_mem _ fun v _ => Submodule.smul_mem _ _ (Submodule.subset_span ⟨v, rfl⟩)
  rw [hcn, zero_smul, zero_add] at hc
  have hcs := (Fintype.linearIndependent_iff.mp hwli) (fun v => c (some v)) hc
  intro o
  cases o with
  | none => exact hcn
  | some v => exact hcs v

variable [DecidableEq V]

/-- Attach a single pinned leaf `none` of color `c₀` to vertex `v₀`, making `v₀`'s list full. -/
def attachLeafGraph (H : MultiGraph V) (v₀ : V) : MultiGraph (Option V) where
  edgeMult := fun a b =>
    match a, b with
    | some u, some v => H.edgeMult u v
    | none, some v => if v = v₀ then 1 else 0
    | some u, none => if u = v₀ then 1 else 0
    | none, none => 0
  symm := fun a b => by
    cases a <;> cases b <;> simp [H.symm]
  loopless := fun a => by
    cases a <;> simp [H.loopless]

def attachLeafList (L : V → Finset (Fin 3)) (v₀ : V) (c₀ : Fin 3) : Option V → Finset (Fin 3)
  | none => {c₀}
  | some v => if v = v₀ then Finset.univ else L v

lemma attachLeaf_card_eq_two_lt (L : V → Finset (Fin 3)) (v₀ : V) (c₀ : Fin 3)
    (hv₀ : (L v₀).card = 2) :
    (Finset.univ.filter fun u : Option V => (attachLeafList L v₀ c₀ u).card = 2).card <
      (Finset.univ.filter fun v : V => (L v).card = 2).card := by
  have hfilt : Finset.univ.filter (fun u : Option V => (attachLeafList L v₀ c₀ u).card = 2) =
      ((Finset.univ.filter fun v : V => (L v).card = 2).erase v₀).map
        ⟨some, Option.some_injective V⟩ := by
    ext u
    cases u with
    | none =>
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map,
        Function.Embedding.coeFn_mk, reduceCtorEq, and_false, exists_false, iff_false]
      simp [attachLeafList]
    | some v =>
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map, Finset.mem_erase,
        Function.Embedding.coeFn_mk, Option.some.injEq, exists_eq_right]
      by_cases hv : v = v₀
      · subst hv; simp [attachLeafList]
      · simp [attachLeafList, hv]
  rw [hfilt, Finset.card_map, Finset.card_erase_of_mem (by simp [hv₀])]
  have hpos : 0 < (Finset.univ.filter fun v : V => (L v).card = 2).card :=
    Finset.card_pos.mpr ⟨v₀, by simp [hv₀]⟩
  omega

/-- Bijection between colorings before and after attaching a pinned leaf for a missing color. -/
def attachLeafColoringEquiv (H : MultiGraph V) (L : V → Finset (Fin 3))
    (v₀ : V) (c₀ : Fin 3) (hc₀ : c₀ ∉ L v₀) (hv₀ : (L v₀).card = 2) :
    ListColoring H L ≃ ListColoring (attachLeafGraph H v₀) (attachLeafList L v₀ c₀) where
  toFun x :=
    { val := Option.elim' c₀ x.val
      mem_list := fun u => by
        cases u with
        | none => simp [attachLeafList]
        | some v =>
          by_cases hv : v = v₀
          · subst hv; simp [attachLeafList]
          · simp [attachLeafList, hv, x.mem_list v]
      proper := fun a b hadj => by
        cases a with
        | none =>
          cases b with
          | none => exact absurd hadj (by simp [MultiGraph.adj, attachLeafGraph])
          | some v =>
            have hvv₀ : v = v₀ := by
              by_contra hne; simp [MultiGraph.adj, attachLeafGraph, hne] at hadj
            subst hvv₀
            intro heq
            change c₀ = x.val v at heq
            exact hc₀ (heq ▸ x.mem_list v)
        | some u =>
          cases b with
          | none =>
            have huv₀ : u = v₀ := by
              by_contra hne; simp [MultiGraph.adj, attachLeafGraph, hne] at hadj
            subst huv₀
            intro heq
            change x.val u = c₀ at heq
            exact hc₀ (heq ▸ x.mem_list u)
          | some v => exact x.proper u v hadj }
  invFun y :=
    { val := fun v => y.val (some v)
      mem_list := fun v => by
        by_cases hv : v = v₀
        · subst hv
          have hyn : y.val none = c₀ := Finset.mem_singleton.mp (y.mem_list none)
          have hadj : (attachLeafGraph H v).adj none (some v) := by
            simp [MultiGraph.adj, attachLeafGraph]
          have hne : y.val (some v) ≠ c₀ := fun heq =>
            y.proper none (some v) hadj (hyn.trans heq.symm)
          have hfull : insert c₀ (L v) = Finset.univ := by
            apply Finset.eq_of_subset_of_card_le (Finset.subset_univ _)
            rw [Finset.card_insert_of_notMem hc₀, hv₀]
            simp
          have hmem : y.val (some v) ∈ insert c₀ (L v) := hfull.symm ▸ Finset.mem_univ _
          exact (Finset.mem_insert.mp hmem).resolve_left hne
        · have := y.mem_list (some v)
          simpa [attachLeafList, hv] using this
      proper := fun u v hadj => y.proper (some u) (some v) hadj }
  left_inv x := by apply ListColoring.ext; intro v; rfl
  right_inv y := by
    apply ListColoring.ext
    intro u
    cases u with
    | none => exact (Finset.mem_singleton.mp (y.mem_list none)).symm
    | some v => rfl

lemma attachLeaf_spare_some (H : MultiGraph V) (L : V → Finset (Fin 3))
    (v₀ : V) (c₀ : Fin 3) (hv₀ : (L v₀).card = 2) (v : V) :
    spare (attachLeafGraph H v₀) (attachLeafList L v₀ c₀) (some v) = spare H L v := by
  unfold spare MultiGraph.deg
  rw [Fintype.sum_option]
  by_cases hv : v = v₀
  · subst hv
    simp [attachLeafGraph, attachLeafList, hv₀]
    omega
  · simp [attachLeafGraph, attachLeafList, hv]

lemma attachLeaf_activeTrees (H : MultiGraph V) (L : V → Finset (Fin 3))
    (v₀ : V) (c₀ : Fin 3) (hc₀ : c₀ ∉ L v₀) (hv₀ : (L v₀).card = 2)
    (p : ColorPair 3) (x : ListColoring H L) :
    let H' := attachLeafGraph H v₀
    let L' := attachLeafList L v₀ c₀
    let e := attachLeafColoringEquiv H L v₀ c₀ hc₀ hv₀
    activeTrees H' L' p (e x) =
      (activeTrees H L p x).map ⟨Finset.map ⟨some, Option.some_injective V⟩,
        Finset.map_injective _⟩ := by
  intro H' L' e
  have hL_v0_iff : ∀ c : Fin 3, c ∈ L v₀ ↔ c ≠ c₀ := by
    intro c
    have hfull : insert c₀ (L v₀) = Finset.univ := by
      apply Finset.eq_of_subset_of_card_le (Finset.subset_univ _)
      rw [Finset.card_insert_of_notMem hc₀, hv₀]; simp
    constructor
    · intro hc heq; exact hc₀ (heq ▸ hc)
    · intro hne
      have hmem : c ∈ insert c₀ (L v₀) := hfull.symm ▸ Finset.mem_univ _
      exact (Finset.mem_insert.mp hmem).resolve_left hne
  have hp_v0 : (p.1.1 ∈ L v₀ ∧ p.1.2 ∈ L v₀) ↔ ¬ p.mem c₀ := by
    rw [hL_v0_iff, hL_v0_iff]
    simp only [ColorPair.mem, not_or, ne_comm]
  have hnone_not_mem : ∀ T' ∈ activeTrees H' L' p (e x), none ∉ T' := by
    intro T' hT' hmem
    have hact := (Finset.mem_filter.mp hT').2.2 none hmem
    simp only [L', attachLeafList, Finset.mem_singleton] at hact
    exact p.ne (hact.1.trans hact.2.symm)
  have hedgeSum_map : ∀ T : Finset V, H'.edgeSum (T.map ⟨some, Option.some_injective V⟩) = H.edgeSum T := by
    intro T
    unfold MultiGraph.edgeSum
    simp [H', attachLeafGraph]
  have hreach_some : ∀ u v : V,
      (pairGraph H L p x).Reachable u v → (pairGraph H' L' p (e x)).Reachable (some u) (some v) := by
    intro u v ⟨w⟩
    induction w with
    | nil => exact SimpleGraph.Reachable.refl _
    | cons hadj _ ih =>
      have hadj' : (pairGraph H' L' p (e x)).Adj (some _) (some _) := ⟨hadj.1, hadj.2.1, hadj.2.2⟩
      exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hreach_back : ∀ u v : V,
      (∀ w, (pairGraph H' L' p (e x)).Reachable (some u) w → w ≠ none) →
      (pairGraph H' L' p (e x)).Reachable (some u) (some v) → (pairGraph H L p x).Reachable u v := by
    intro u v hno_none ⟨w⟩
    have hwalk : ∀ {a b : Option V} (wk : (pairGraph H' L' p (e x)).Walk a b),
        (∀ z ∈ wk.support, z ≠ none) →
        ∀ (u' v' : V), a = some u' → b = some v' → (pairGraph H L p x).Reachable u' v' := by
      intro a b wk
      induction wk with
      | nil =>
        intro _ u' v' ha hb
        have : u' = v' := Option.some.inj (ha.symm.trans hb)
        subst this; exact SimpleGraph.Reachable.refl _
      | @cons a b c hadj wk' ih =>
        intro hsupp u' v' ha hc
        have hbne : b ≠ none := hsupp b (by simp)
        cases b with
        | none => exact (hbne rfl).elim
        | some wv =>
          subst ha
          have hadj' : (pairGraph H L p x).Adj u' wv := hadj
          have hrest : (pairGraph H L p x).Reachable wv v' :=
            ih (fun z hz => hsupp z (List.mem_cons_of_mem _ hz)) wv v' rfl hc
          exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') hrest
    refine hwalk w (fun z hz => hno_none z ⟨w.takeUntil z hz⟩) u v rfl rfl
  ext T'
  simp only [Finset.mem_map, Function.Embedding.coeFn_mk]
  constructor
  · intro hT'
    have hnn := hnone_not_mem T' hT'
    have hcomp' := activeTrees_subset_pairComponents H' L' p (e x) hT'
    have hact' := (Finset.mem_filter.mp hT').2
    obtain ⟨u', hu'filt, rfl⟩ := Finset.mem_image.mp hcomp'
    have hu'ne : u' ≠ none := fun h => hnn (h ▸ mem_compOf_self H' L' p (e x) u')
    cases u' with
    | none => exact (hu'ne rfl).elim
    | some u =>
      have hume : p.mem (x.val u) := (Finset.mem_filter.mp hu'filt).2
      have hcomp_eq : compOf H' L' p (e x) (some u) =
          (compOf H L p x u).map ⟨some, Option.some_injective V⟩ := by
        ext z
        cases z with
        | none =>
          simp only [Finset.mem_map, Function.Embedding.coeFn_mk, reduceCtorEq, and_false,
            exists_false, iff_false]
          exact hnn
        | some v =>
          simp only [Finset.mem_map, Function.Embedding.coeFn_mk, Option.some.injEq, exists_eq_right]
          simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
          constructor
          · intro hr
            refine hreach_back u v (fun w hw hwn => hnn ?_) hr
            simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
            exact hwn ▸ hw
          · exact hreach_some u v
      refine ⟨compOf H L p x u, ?_, hcomp_eq.symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨u, Finset.mem_filter.mpr ⟨Finset.mem_univ u, hume⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact'.1
        rw [hcomp_eq, hedgeSum_map, Finset.card_map] at h1
        exact h1
      · intro v hv
        have hvsome : some v ∈ compOf H' L' p (e x) (some u) := by
          rw [hcomp_eq]; exact Finset.mem_map_of_mem _ hv
        have hlist := hact'.2 (some v) hvsome
        by_cases hvv₀ : v = v₀
        · subst hvv₀
          rw [hp_v0]
          intro hpc0
          apply hnn
          have hadj_n : (pairGraph H' L' p (e x)).Adj (some v) none :=
            ⟨by simp [H', MultiGraph.adj, attachLeafGraph],
              mem_compOf_mem_pair H L hume hv, hpc0⟩
          have hr_u : (pairGraph H' L' p (e x)).Reachable (some u) (some v) :=
            (Finset.mem_filter.mp hvsome).2
          exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hr_u.trans (SimpleGraph.Adj.reachable hadj_n)⟩
        · simpa [L', attachLeafList, hvv₀] using hlist
  · rintro ⟨T, hT, rfl⟩
    have hcomp := activeTrees_subset_pairComponents H L p x hT
    have hact := (Finset.mem_filter.mp hT).2
    obtain ⟨u, hufilt, rfl⟩ := Finset.mem_image.mp hcomp
    have hume : p.mem (x.val u) := (Finset.mem_filter.mp hufilt).2
    have hno_none : ∀ w, (pairGraph H' L' p (e x)).Reachable (some u) w → w ≠ none := by
      intro w ⟨walk⟩ hwn
      subst hwn
      have hfirst : ∀ {a b : Option V} (wk : (pairGraph H' L' p (e x)).Walk a b),
          a ≠ none → b = none →
          ∃ v : V, a = some v ∧ (pairGraph H L p x).Reachable v v₀ ∧ p.mem c₀ := by
        intro a b wk
        induction wk with
        | nil => intro ha hb; exact (ha hb).elim
        | @cons a b c hadj wk' ih =>
          intro hane hceq
          cases a with
          | none => exact (hane rfl).elim
          | some av =>
            cases b with
            | none =>
              have hav : av = v₀ := by
                by_contra hne; simp [pairGraph, H', MultiGraph.adj, attachLeafGraph, hne] at hadj
              subst hav
              exact ⟨av, rfl, SimpleGraph.Reachable.refl _, hadj.2.2⟩
            | some bv =>
              obtain ⟨bv', hbv, hreach, hpc0⟩ := ih (by simp) hceq
              have hbveq : bv = bv' := Option.some.inj hbv
              subst hbveq
              have hadj' : (pairGraph H L p x).Adj av bv := hadj
              exact ⟨av, rfl, SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') hreach, hpc0⟩
      obtain ⟨u', hu', hreach_v0, hpc0⟩ := hfirst walk (by simp) rfl
      have hueq : u = u' := Option.some.inj hu'
      subst hueq
      have hv0_mem : v₀ ∈ compOf H L p x u := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hreach_v0⟩
      exact (hp_v0.mp (hact.2 v₀ hv0_mem)) hpc0
    have hcomp_eq : (compOf H L p x u).map ⟨some, Option.some_injective V⟩ =
        compOf H' L' p (e x) (some u) := by
      ext z
      cases z with
      | none =>
        simp only [Finset.mem_map, Function.Embedding.coeFn_mk, reduceCtorEq, and_false,
          exists_false, false_iff]
        intro hmem
        exact hno_none none (Finset.mem_filter.mp hmem).2 rfl
      | some v =>
        simp only [Finset.mem_map, Function.Embedding.coeFn_mk, Option.some.injEq, exists_eq_right]
        simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨hreach_some u v, hreach_back u v hno_none⟩
    rw [activeTrees, Finset.mem_filter]
    refine ⟨?_, ?_, ?_⟩
    · rw [hcomp_eq]
      exact Finset.mem_image.mpr ⟨some u, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hume⟩, rfl⟩
    · rw [hedgeSum_map, Finset.card_map]; exact hact.1
    · intro z hz
      obtain ⟨v, hv, rfl⟩ := Finset.mem_map.mp hz
      by_cases hvv₀ : v = v₀
      · subst hvv₀; simp [L', attachLeafList]
      · simp [L', attachLeafList, hvv₀, hact.2 v hv]

lemma elim_one_size_two_list (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w : V → ℝ) (hwpos : ∀ v, 0 < w v) (hwli : LinearIndependent ℚ w)
    (v₀ : V) (hv₀ : (L v₀).card = 2)
    (hnext : ∀ (H' : MultiGraph (Option V)) (L' : Option V → Finset (Fin 3))
      (w' : Option V → ℝ), (∀ u, 0 < w' u) → LinearIndependent ℚ w' →
      (Finset.univ.filter fun u => (L' u).card = 2).card <
        (Finset.univ.filter fun v => (L v).card = 2).card →
      ∀ f' : ListColoring H' L' → ℝ,
        phi H' L' w' f' ≤ 2 * ∑ y, forestOp H' L' w' f' y ^ 2)
    (f : ListColoring H L → ℝ) :
    phi H L w f ≤ 2 * ∑ x, forestOp H L w f x ^ 2 := by
  have hex_c0 : ∃ c₀ : Fin 3, c₀ ∉ L v₀ := by
    by_contra hall; push Not at hall
    have hfull : L v₀ = Finset.univ := Finset.eq_univ_iff_forall.mpr hall
    rw [hfull] at hv₀; simp at hv₀
  obtain ⟨c₀, hc₀⟩ := hex_c0
  obtain ⟨r, hrpos, hw'li⟩ := exists_pos_not_in_span_rat w hwli
  let H' := attachLeafGraph H v₀
  let L' := attachLeafList L v₀ c₀
  let w' : Option V → ℝ := Option.elim' r w
  have hw'pos : ∀ u, 0 < w' u := fun u => by cases u with | none => exact hrpos | some v => exact hwpos v
  let eCol := attachLeafColoringEquiv H L v₀ c₀ hc₀ hv₀
  let f' : ListColoring H' L' → ℝ := fun y => f (eCol.symm y)
  have hlt := attachLeaf_card_eq_two_lt L v₀ c₀ hv₀
  have hbound := hnext H' L' w' hw'pos hw'li hlt f'
  let treeEquiv : (p : ColorPair 3) → (x : ListColoring H L) →
      {T // T ∈ activeTrees H L p x} ≃ {T' // T' ∈ activeTrees H' L' p (eCol x)} := fun p x =>
    { toFun := fun T => ⟨T.1.map ⟨some, Option.some_injective V⟩, by
        have hact := attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x
        dsimp only at hact; rw [hact]; exact Finset.mem_map_of_mem _ T.2⟩
      invFun := fun T' => ⟨T'.1.preimage some (Option.some_injective V).injOn, by
        have hact := attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x
        dsimp only at hact
        have hmem : T'.1 ∈ (activeTrees H L p x).map
            ⟨Finset.map ⟨some, Option.some_injective V⟩, Finset.map_injective _⟩ :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hact) T'.2
        obtain ⟨T, hT, hTeq⟩ := Finset.mem_map.mp hmem
        dsimp only [Function.Embedding.coeFn_mk] at hTeq
        have : T'.1.preimage some (Option.some_injective V).injOn = T := by
          ext v; rw [Finset.mem_preimage, ← hTeq]; simp
        rw [this]; exact hT⟩
      left_inv := fun T => by apply Subtype.ext; ext v; simp
      right_inv := fun T' => by
        apply Subtype.ext
        have hact := attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x
        dsimp only at hact
        have hmem : T'.1 ∈ (activeTrees H L p x).map
            ⟨Finset.map ⟨some, Option.some_injective V⟩, Finset.map_injective _⟩ :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hact) T'.2
        obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
        dsimp only [Function.Embedding.coeFn_mk] at hTeq
        change (T'.1.preimage some (Option.some_injective V).injOn).map ⟨some, Option.some_injective V⟩ = T'.1
        rw [← hTeq]; ext o; cases o <;> simp }
  have hcube_compat : ∀ (p : ColorPair 3) (x : ListColoring H L)
      (b : {T // T ∈ activeTrees H L p x} → Bool),
      eCol (cubeMap H L p x b) =
        cubeMap H' L' p (eCol x) (b ∘ (treeEquiv p x).symm) := by
    intro p x b
    apply ListColoring.ext
    intro u
    cases u with
    | none =>
      have hno : ∀ T' ∈ activeTrees H' L' p (eCol x), none ∉ T' := by
        intro T' hT'
        rw [attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x] at hT'
        obtain ⟨T, _, rfl⟩ := Finset.mem_map.mp hT'
        simp
      rw [cubeMap_val_not_mem H' L' p (eCol x) _ hno]
      rfl
    | some v =>
      by_cases hv : ∃ T ∈ activeTrees H L p x, v ∈ T
      · obtain ⟨T, hT, hvT⟩ := hv
        let eT := treeEquiv p x
        have hT' : (eT ⟨T, hT⟩).1 ∈ activeTrees H' L' p (eCol x) := (eT ⟨T, hT⟩).2
        have hvT' : some v ∈ (eT ⟨T, hT⟩).1 := Finset.mem_map_of_mem _ hvT
        change (cubeMap H L p x b).val v = _
        rw [cubeMap_val_mem H L p x b hT hvT,
          cubeMap_val_mem H' L' p (eCol x) _ hT' hvT']
        have hidx : (b ∘ eT.symm) ⟨(eT ⟨T, hT⟩).1, hT'⟩ = b ⟨T, hT⟩ := by
          change b (eT.symm (eT ⟨T, hT⟩)) = b ⟨T, hT⟩
          rw [eT.symm_apply_apply]
        rw [hidx]; rfl
      · push Not at hv
        have hv' : ∀ T' ∈ activeTrees H' L' p (eCol x), some v ∉ T' := by
          intro T' hT'
          rw [attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x] at hT'
          obtain ⟨T, hT, rfl⟩ := Finset.mem_map.mp hT'
          simp [hv T hT]
        change (cubeMap H L p x b).val v = _
        rw [cubeMap_val_not_mem H L p x b hv, cubeMap_val_not_mem H' L' p (eCol x) _ hv']
        rfl
  have hpairOp_eq : ∀ (p : ColorPair 3) (x : ListColoring H L),
      pairOp H' L' w' p f' (eCol x) = pairOp H L w p f x := by
    intro p x
    unfold pairOp
    let eT := treeEquiv p x
    have hmass : (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1) =
        (fun T' : {T' // T' ∈ activeTrees H' L' p (eCol x)} => treeMass w' T'.1) ∘ eT := by
      ext T; simp [eT, treeEquiv, treeMass, w']
    have hfunc : (fun b : {T // T ∈ activeTrees H L p x} → Bool => f (cubeMap H L p x b)) =
        fun b => (fun b' => f' (cubeMap H' L' p (eCol x) b')) (b ∘ eT.symm) := by
      ext b
      change f (cubeMap H L p x b) = f (eCol.symm (cubeMap H' L' p (eCol x) (b ∘ eT.symm)))
      rw [← hcube_compat p x b, eCol.symm_apply_apply]
    rw [hmass, hfunc]
    have hreind := BooleanCube.cubeOp_reindex eT
      (fun T' : {T' // T' ∈ activeTrees H' L' p (eCol x)} => treeMass w' T'.1)
      (fun b' => f' (cubeMap H' L' p (eCol x) b')) (fun _ => false)
    rw [hreind]
    rfl
  have hforest_eq : ∀ x, forestOp H' L' w' f' (eCol x) = forestOp H L w f x := fun x =>
    Finset.sum_congr rfl fun p _ => hpairOp_eq p x
  have hnorm_eq : ∑ y : ListColoring H' L', forestOp H' L' w' f' y ^ 2 =
      ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
    rw [← Fintype.sum_equiv eCol (fun x => forestOp H' L' w' f' (eCol x) ^ 2) _ (fun _ => rfl)]
    exact Finset.sum_congr rfl fun x _ => by rw [hforest_eq x]
  have hphi_eq : phi H' L' w' f' = phi H L w f := by
    unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
    apply Finset.sum_congr rfl
    intro p _
    rw [← Fintype.sum_equiv eCol
      (fun x => (∑ T' : {T' // T' ∈ activeTrees H' L' p (eCol x)},
          (treeSpare H' L' T'.1 : ℝ) * BooleanCube.cubeCurrent
            (fun T' => treeMass w' T'.1) (fun b' => f' (cubeMap H' L' p (eCol x) b')) T') /
        ((2 : ℝ) ^ (activeTrees H' L' p (eCol x)).card)) _ (fun _ => rfl)]
    apply Finset.sum_congr rfl
    intro x _
    have hcard : (activeTrees H' L' p (eCol x)).card = (activeTrees H L p x).card := by
      rw [attachLeaf_activeTrees H L v₀ c₀ hc₀ hv₀ p x, Finset.card_map]
    rw [hcard]
    congr 1
    let eT := treeEquiv p x
    have hmass : (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1) =
        (fun T' : {T' // T' ∈ activeTrees H' L' p (eCol x)} => treeMass w' T'.1) ∘ eT := by
      ext T; simp [eT, treeEquiv, treeMass, w']
    have hfunc : (fun b : {T // T ∈ activeTrees H L p x} → Bool => f (cubeMap H L p x b)) =
        fun b => (fun b' => f' (cubeMap H' L' p (eCol x) b')) (b ∘ eT.symm) := by
      ext b
      change f (cubeMap H L p x b) = f (eCol.symm (cubeMap H' L' p (eCol x) (b ∘ eT.symm)))
      rw [← hcube_compat p x b, eCol.symm_apply_apply]
    symm
    refine Fintype.sum_equiv eT _ _ (fun T => ?_)
    have hspare : treeSpare H' L' (eT T).1 = treeSpare H L T.1 := by
      unfold treeSpare
      change ∑ u ∈ T.1.map ⟨some, Option.some_injective V⟩, spare H' L' u = ∑ v ∈ T.1, spare H L v
      rw [Finset.sum_map]
      exact Finset.sum_congr rfl fun v _ => attachLeaf_spare_some H L v₀ c₀ hv₀ v
    rw [hspare, hmass, hfunc]
    have hreind := BooleanCube.cubeCurrent_reindex eT
      (fun T' : {T' // T' ∈ activeTrees H' L' p (eCol x)} => treeMass w' T'.1)
      (fun b' => f' (cubeMap H' L' p (eCol x) b')) T
    rw [hreind]
  rw [← hphi_eq, ← hnorm_eq]
  exact hbound

end ElimSizeTwo

/-! ### 2. Deleting a vertex, fibers, and positive-mode operators -/

section DeletionAndFibers

variable {V : Type} [Fintype V] [DecidableEq V]

def delGraph (H : MultiGraph V) (v : V) : MultiGraph {i : V // i ≠ v} where
  edgeMult a b := H.edgeMult a.1 b.1
  symm a b := H.symm a.1 b.1
  loopless a := H.loopless a.1

def delList (L : V → Finset (Fin 3)) (v : V) : {i : V // i ≠ v} → Finset (Fin 3) :=
  fun a => L a.1

def restrictColoring (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (x : ListColoring H L) : ListColoring (delGraph H v) (delList L v) where
  val a := x.val a.1
  mem_list a := x.mem_list a.1
  proper a b hadj := x.proper a.1 b.1 hadj

noncomputable def availColors (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (η : ListColoring (delGraph H v) (delList L v)) : Finset (Fin 3) :=
  (L v).filter fun c => ∀ u : {i : V // i ≠ v}, H.adj v u.1 → c ≠ η.val u

def extendColoring (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (η : ListColoring (delGraph H v) (delList L v))
    (c : Fin 3) (hc : c ∈ availColors H L v η) : ListColoring H L where
  val u := if h : u = v then c else η.val ⟨u, h⟩
  mem_list u := by
    split_ifs with h
    · subst h; exact (Finset.mem_filter.mp hc).1
    · exact η.mem_list ⟨u, h⟩
  proper u w hadj := by
    split_ifs with hu hw hw
    · subst hu; subst hw; exact (H.adj_irrefl _ hadj).elim
    · subst hu; exact (Finset.mem_filter.mp hc).2 ⟨w, hw⟩ hadj
    · subst hw; exact ((Finset.mem_filter.mp hc).2 ⟨u, hu⟩ (H.adj_symm hadj)).symm
    · exact η.proper ⟨u, hu⟩ ⟨w, hw⟩ hadj

@[simp] lemma extendColoring_self (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (η : ListColoring (delGraph H v) (delList L v)) (c : Fin 3) (hc : c ∈ availColors H L v η) :
    (extendColoring H L v η c hc).val v = c := by simp [extendColoring]

@[simp] lemma extendColoring_ne (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (η : ListColoring (delGraph H v) (delList L v)) (c : Fin 3) (hc : c ∈ availColors H L v η)
    {u : V} (hu : u ≠ v) :
    (extendColoring H L v η c hc).val u = η.val ⟨u, hu⟩ := by simp [extendColoring, hu]

@[simp] lemma restrict_extend (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (η : ListColoring (delGraph H v) (delList L v)) (c : Fin 3) (hc : c ∈ availColors H L v η) :
    restrictColoring H L v (extendColoring H L v η c hc) = η := by
  apply ListColoring.ext; intro a; simp [restrictColoring, extendColoring, a.2]

lemma val_mem_availColors (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (x : ListColoring H L) :
    x.val v ∈ availColors H L v (restrictColoring H L v x) := by
  unfold availColors; rw [Finset.mem_filter]
  exact ⟨x.mem_list v, fun u hadj => x.proper v u.1 hadj⟩

lemma extend_restrict (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (x : ListColoring H L) :
    extendColoring H L v (restrictColoring H L v x) (x.val v) (val_mem_availColors H L v x) = x := by
  apply ListColoring.ext
  intro u
  by_cases hu : u = v
  · subst hu; simp
  · simp [hu, restrictColoring]

lemma sum_over_fibers (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (g : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, g x =
      ∑ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η}, g (extendColoring H L v η c.1 c.2) := by
  rw [← Finset.sum_fiberwise Finset.univ (restrictColoring H L v) g]
  apply Finset.sum_congr rfl
  intro η _
  symm
  refine Finset.sum_bij (fun c _ => extendColoring H L v η c.1 c.2) ?_ ?_ ?_ (fun _ _ => rfl)
  · intro c _
    rw [Finset.mem_filter]
    exact ⟨Finset.mem_univ _, restrict_extend H L v η c.1 c.2⟩
  · intro c₁ _ c₂ _ heq
    apply Subtype.ext
    have := congr_arg (fun x : ListColoring H L => x.val v) heq
    simpa using this
  · intro x hx
    have hres : restrictColoring H L v x = η := (Finset.mem_filter.mp hx).2
    have hc : x.val v ∈ availColors H L v η := hres ▸ val_mem_availColors H L v x
    refine ⟨⟨x.val v, hc⟩, Finset.mem_univ _, ?_⟩
    apply ListColoring.ext; intro u
    by_cases hu : u = v
    · subst hu; simp
    · simp only [extendColoring_ne H L v η _ _ hu]
      exact congr_arg (fun y : ListColoring (delGraph H v) (delList L v) => y.val ⟨u, hu⟩) hres.symm

noncomputable def posActiveTrees (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (p : ColorPair 3) (x : ListColoring H L) : Finset (Finset V) :=
  (activeTrees H L p x).erase {v}

noncomputable def posCubeMap (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (p : ColorPair 3) (x : ListColoring H L)
    (b : {T // T ∈ posActiveTrees H L v p x} → Bool) : ListColoring H L :=
  flipTrees H L p x
    ((Finset.univ.filter fun T : {T // T ∈ posActiveTrees H L v p x} => b T = true).map
      ⟨Subtype.val, Subtype.val_injective⟩)
    (by
      intro T hT
      simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
        Function.Embedding.coeFn_mk] at hT
      obtain ⟨⟨T', hT'⟩, _, rfl⟩ := hT
      exact Finset.mem_of_mem_erase hT')

noncomputable def pairOpPos (H : MultiGraph V) (L : V → Finset (Fin 3)) (w' : V → ℝ) (v : V)
    (p : ColorPair 3) (f₀ : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  BooleanCube.cubeOp (fun T : {T // T ∈ posActiveTrees H L v p x} => treeMass w' T.1)
    (fun b => f₀ (posCubeMap H L v p x b)) (fun _ => false)

noncomputable def forestOpPos (H : MultiGraph V) (L : V → Finset (Fin 3)) (w' : V → ℝ) (v : V)
    (f₀ : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  ∑ p : ColorPair 3, pairOpPos H L w' v p f₀ x

noncomputable def pairPhiPos (H : MultiGraph V) (L : V → Finset (Fin 3)) (w' : V → ℝ) (v : V)
    (p : ColorPair 3) (f₀ : ListColoring H L → ℝ) : ℝ :=
  ∑ x : ListColoring H L,
    (∑ T : {T // T ∈ posActiveTrees H L v p x},
      (treeSpare H L T.1 : ℝ) *
        BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
          (fun b => f₀ (posCubeMap H L v p x b)) T) /
    ((2 : ℝ) ^ (posActiveTrees H L v p x).card)

noncomputable def phiPos (H : MultiGraph V) (L : V → Finset (Fin 3)) (w' : V → ℝ) (v : V)
    (f₀ : ListColoring H L → ℝ) : ℝ :=
  ∑ p : ColorPair 3, pairPhiPos H L w' v p f₀

lemma singleton_v_active_iff (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (hv_full : L v = Finset.univ) (p : ColorPair 3) (x : ListColoring H L) :
    {v} ∈ activeTrees H L p x ↔
      p.mem (x.val v) ∧ p.1.1 ∈ availColors H L v (restrictColoring H L v x) ∧
        p.1.2 ∈ availColors H L v (restrictColoring H L v x) := by
  constructor
  · intro hact
    have hcomp := activeTrees_subset_pairComponents H L p x hact
    have hmem_v : p.mem (x.val v) := mem_pairComponents_mem_pair H L hcomp (Finset.mem_singleton_self v)
    refine ⟨hmem_v, ?_, ?_⟩
    · unfold availColors; rw [Finset.mem_filter]
      refine ⟨by rw [hv_full]; exact Finset.mem_univ _, fun u hadj heq => ?_⟩
      have hu_mem : p.mem (x.val u.1) := by
        change p.1.1 = x.val u.1 at heq; rw [← heq]; exact Or.inl rfl
      have hu_in : u.1 ∈ ({v} : Finset V) :=
        mem_pairComponents_closed H L hcomp (Finset.mem_singleton_self v) hadj hu_mem
      exact u.2 (Finset.mem_singleton.mp hu_in)
    · unfold availColors; rw [Finset.mem_filter]
      refine ⟨by rw [hv_full]; exact Finset.mem_univ _, fun u hadj heq => ?_⟩
      have hu_mem : p.mem (x.val u.1) := by
        change p.1.2 = x.val u.1 at heq; rw [← heq]; exact Or.inr rfl
      have hu_in : u.1 ∈ ({v} : Finset V) :=
        mem_pairComponents_closed H L hcomp (Finset.mem_singleton_self v) hadj hu_mem
      exact u.2 (Finset.mem_singleton.mp hu_in)
  · rintro ⟨hmem_v, h1, h2⟩
    rw [activeTrees, Finset.mem_filter]
    refine ⟨?_, ?_, ?_⟩
    · rw [pairComponents, Finset.mem_image]
      refine ⟨v, Finset.mem_filter.mpr ⟨Finset.mem_univ v, hmem_v⟩, ?_⟩
      ext u
      simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
      constructor
      · rintro ⟨w⟩
        cases w with
        | nil => rfl
        | @cons _ b _ hadj _ =>
          have hbv : b ≠ v := (H.ne_of_adj hadj.1).symm
          rcases hadj.2.2 with hb1 | hb2
          · exact ((Finset.mem_filter.mp h1).2 ⟨b, hbv⟩ hadj.1 hb1.symm).elim
          · exact ((Finset.mem_filter.mp h2).2 ⟨b, hbv⟩ hadj.1 hb2.symm).elim
      · rintro rfl; exact SimpleGraph.Reachable.refl _
    · simp [MultiGraph.edgeSum, H.loopless]
    · intro u hu
      rw [Finset.mem_singleton.mp hu, hv_full]
      exact ⟨Finset.mem_univ _, Finset.mem_univ _⟩

/-! ### 3. Top-level Mode space and modular helpers for Section 5.3 -/

lemma cube_nonempty (H : MultiGraph V) (L : V → Finset (Fin 3))
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) : O.1.Nonempty := by
  obtain ⟨x₀, _, hx₀⟩ := Finset.mem_image.mp O.2
  exact ⟨x₀, hx₀ ▸ mem_cubeOf_self H L p x₀⟩

noncomputable def modeRep (H : MultiGraph V) (L : V → Finset (Fin 3))
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) : ListColoring H L :=
  (cube_nonempty H L p O).choose

lemma modeRep_mem (H : MultiGraph V) (L : V → Finset (Fin 3))
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) : modeRep H L p O ∈ O.1 :=
  (cube_nonempty H L p O).choose_spec

lemma cube_eq_modeRep (H : MultiGraph V) (L : V → Finset (Fin 3))
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) :
    O.1 = cubeOf H L p (modeRep H L p O) := by
  obtain ⟨x₀, _, hx₀⟩ := Finset.mem_image.mp O.2
  have hm : modeRep H L p O ∈ cubeOf H L p x₀ := hx₀ ▸ modeRep_mem H L p O
  rw [← hx₀, cubeOf_eq_of_mem H L hm]

noncomputable def modeCubeEquiv (H : MultiGraph V) (L : V → Finset (Fin 3))
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) :
    ({T // T ∈ activeTrees H L p (modeRep H L p O)} → Bool) ≃ {ω // ω ∈ O.1} :=
  Equiv.ofBijective
    (fun b => ⟨cubeMap H L p (modeRep H L p O) b, by
      rw [cube_eq_modeRep]; exact cubeMap_mem_cubeOf H L p _ b⟩)
    ⟨fun _ _ h => cubeMap_injective H L p (modeRep H L p O) (congr_arg Subtype.val h),
     fun ⟨ω, hω⟩ => by
       rw [cube_eq_modeRep] at hω
       obtain ⟨b, hb⟩ := cubeMap_surjective H L p (modeRep H L p O) hω
       exact ⟨b, Subtype.ext hb⟩⟩

abbrev Mode (H : MultiGraph V) (L : V → Finset (Fin 3)) :=
  (p : ColorPair 3) × (O : {O // O ∈ cubes H L p}) ×
    {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty}

noncomputable def modePsi (H : MultiGraph V) (L : V → Finset (Fin 3))
    (k : Mode H L) (ω : ListColoring H L) : ℝ :=
  if hω : ω ∈ k.2.1.1 then
    BooleanCube.walshNorm k.2.2.1 ((modeCubeEquiv H L k.1 k.2.1).symm ⟨ω, hω⟩)
  else 0

noncomputable def modeMinMass (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w : V → ℝ) (k : Mode H L) : ℝ :=
  k.2.2.1.inf' k.2.2.2 (fun T => treeMass w T.1)

lemma modePsi_dot (H : MultiGraph V) (L : V → Finset (Fin 3))
    (h : ListColoring H L → ℝ) (p : ColorPair 3) (O : {O // O ∈ cubes H L p})
    (I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty}) :
    ∑ ω : ListColoring H L, h ω * modePsi H L ⟨p, O, I⟩ ω =
      ∑ b : {T // T ∈ activeTrees H L p (modeRep H L p O)} → Bool,
        h (cubeMap H L p (modeRep H L p O) b) * BooleanCube.walshNorm I.1 b := by
  have h1 : ∑ ω : ListColoring H L, h ω * modePsi H L ⟨p, O, I⟩ ω =
      ∑ ω ∈ O.1, h ω * modePsi H L ⟨p, O, I⟩ ω := by
    symm; apply Finset.sum_subset (Finset.subset_univ _); intro ω _ hnot; simp [modePsi, hnot]
  rw [h1, cube_eq_modeRep H L p O, sum_cubeOf_eq_sum_bool]
  apply Finset.sum_congr rfl; intro b _
  have hmem : cubeMap H L p (modeRep H L p O) b ∈ O.1 := by
    rw [cube_eq_modeRep]; exact cubeMap_mem_cubeOf H L p _ b
  simp only [modePsi, hmem, ↓reduceDIte]
  have hinv : (modeCubeEquiv H L p O).symm ⟨cubeMap H L p (modeRep H L p O) b, hmem⟩ = b :=
    (modeCubeEquiv H L p O).symm_apply_apply b
  rw [hinv]

/-- Properties of the deformed mass vector `w'` at the first zero mass `v`. -/
lemma deformed_mass_props (H : MultiGraph V) (L : V → Finset (Fin 3))
    (hno2 : ∀ u, (L u).card ≠ 2)
    (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
    (v : V) (hv_full : (L v).card = 3) (hv_sp : 0 < spare H L v)
    (hv_min : ∀ u, (L u).card = 3 → 0 < spare H L u →
      w v / (spare H L v : ℝ) ≤ w u / (spare H L u : ℝ)) :
    let t := w v / (spare H L v : ℝ)
    let w' : V → ℝ := fun u => if (L u).card = 3 then w u - t * (spare H L u : ℝ) else w u
    (w' v = 0) ∧
    (∀ u, u ≠ v → 0 < w' u) ∧
    LinearIndependent ℚ (fun u : {u : V // u ≠ v} => w' u.1) ∧
    (∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → treeMass w' T = treeMass w T - t * (treeSpare H L T : ℝ)) ∧
    (∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T) ∧
    (∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v})) ∧
    (∀ (p : ColorPair 3) (x : ListColoring H L),
      Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w' T.1)) := by
  intro t w'
  have hσpos : (0 : ℝ) < (spare H L v : ℝ) := Int.cast_pos.mpr hv_sp
  have htpos : 0 < t := div_pos (hwpos v) hσpos
  have hw'v : w' v = 0 := by simp only [w', hv_full, ↓reduceIte, t]; field_simp; ring
  have hw'pos_ne : ∀ u, u ≠ v → 0 < w' u := by
    intro u huv; dsimp only [w']
    split_ifs with hu3
    · by_cases hus : 0 < spare H L u
      · have hle := hv_min u hu3 hus
        have hlt : t < w u / (spare H L u : ℝ) := by
          rcases lt_or_eq_of_le hle with hlt | heq
          · exact hlt
          · exfalso
            have hlin : ∑ i : V,
                ((if i = v then (spare H L u : ℚ) else 0) -
                  (if i = u then (spare H L v : ℚ) else 0)) • w i = 0 := by
              simp only [sub_smul, Finset.sum_sub_distrib, ite_smul, zero_smul,
                Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, Rat.smul_def, Rat.cast_intCast]
              have hsu : (spare H L u : ℝ) ≠ 0 := ne_of_gt (Int.cast_pos.mpr hus)
              have hsv : (spare H L v : ℝ) ≠ 0 := ne_of_gt hσpos
              have hmul : w v * (spare H L u : ℝ) = w u * (spare H L v : ℝ) := by
                have := heq; rw [div_eq_div_iff hsv hsu] at this; exact this
              linarith
            have h0 := (Fintype.linearIndependent_iff.mp hwli) _ hlin v
            simp [huv.symm] at h0; omega
        have hsu : (0 : ℝ) < (spare H L u : ℝ) := Int.cast_pos.mpr hus
        have := (lt_div_iff₀ hsu).mp hlt; linarith
      · have hle0 : (spare H L u : ℝ) ≤ 0 := by exact_mod_cast (not_lt.mp hus)
        have : t * (spare H L u : ℝ) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos htpos.le hle0
        linarith [hwpos u]
    · exact hwpos u
  have hw'li_ne : LinearIndependent ℚ (fun u : {u : V // u ≠ v} => w' u.1) := by
    rw [Fintype.linearIndependent_iff]; intro c hc
    let d : V → ℚ := fun i =>
      if h : i = v then
        -(∑ u : {u : V // u ≠ v},
          if (L u.1).card = 3 then c u * ((spare H L u.1 : ℚ) / (spare H L v : ℚ)) else 0)
      else c ⟨i, h⟩
    have hd_sum : ∑ i : V, d i • w i = 0 := by
      have hsplit : ∑ i : V, d i • w i =
          d v • w v + ∑ u : {u : V // u ≠ v}, d u.1 • w u.1 := by
        rw [← Finset.add_sum_erase _ _ (Finset.mem_univ v)]; congr 1
        refine Finset.sum_bij (fun (u : V) hu => (⟨u, (Finset.mem_erase.mp hu).1⟩ : {u : V // u ≠ v}))
          (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
          (fun u _ => ⟨u.1, Finset.mem_erase.mpr ⟨u.2, Finset.mem_univ _⟩, rfl⟩) (fun _ _ => rfl)
      rw [hsplit]
      have hsub_eq : d v • w v + ∑ u : {u : V // u ≠ v}, d u.1 • w u.1 =
          ∑ u : {u : V // u ≠ v}, c u • w' u.1 := by
        simp only [d, ↓reduceDIte, Rat.smul_def, Rat.cast_neg, Rat.cast_sum]
        rw [neg_mul, Finset.sum_mul, ← Finset.sum_neg_distrib, ← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl; intro u _
        simp only [u.2, ↓reduceDIte, w', t]
        split_ifs
        · simp only [Rat.cast_mul, Rat.cast_div, Rat.cast_intCast]; ring
        · simp
      rw [hsub_eq, hc]
    have hd0 := (Fintype.linearIndependent_iff.mp hwli) d hd_sum
    intro u; simpa [d, u.2] using hd0 u.1
  have htree_full : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → ∀ u ∈ T, (L u).card = 3 := by
    intro p x T hT u hu
    have hact := (Finset.mem_filter.mp hT).2.2 u hu
    have hle : 2 ≤ (L u).card := by
      have hsub : ({p.1.1, p.1.2} : Finset (Fin 3)) ⊆ L u := by
        intro c hc; rcases Finset.mem_insert.mp hc with rfl | hc'
        · exact hact.1
        · rw [Finset.mem_singleton.mp hc']; exact hact.2
      calc 2 = ({p.1.1, p.1.2} : Finset (Fin 3)).card := by rw [Finset.card_pair p.ne]
        _ ≤ (L u).card := Finset.card_le_card hsub
    have hle3 : (L u).card ≤ 3 := by
      calc (L u).card ≤ (Finset.univ : Finset (Fin 3)).card := Finset.card_le_univ _
        _ = 3 := by simp
    have hne2 := hno2 u; omega
  have hmass_w' : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → treeMass w' T = treeMass w T - t * (treeSpare H L T : ℝ) := by
    intro p x T hT; unfold treeMass treeSpare
    have : ∀ u ∈ T, w' u = w u - t * (spare H L u : ℝ) := fun u hu => by
      simp [w', htree_full p x hT u hu]
    rw [Finset.sum_congr rfl this, Finset.sum_sub_distrib, ← Finset.mul_sum]; simp
  have hnn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T := by
    intro p x T _; apply Finset.sum_nonneg; intro u _
    by_cases huv : u = v
    · subst huv; rw [hw'v]
    · exact (hw'pos_ne u huv).le
  have hzero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}) := by
    intro p x T hT; constructor
    · intro h0
      have hall : ∀ u ∈ T, w' u = 0 := fun u hu =>
        (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => by
          by_cases h : i = v
          · subst h; rw [hw'v]
          · exact (hw'pos_ne i h).le)).mp h0 u hu
      have hsub : T ⊆ {v} := fun u hu => by
        rw [Finset.mem_singleton]; by_contra hne; exact (hw'pos_ne u hne).ne' (hall u hu)
      obtain ⟨u₀, hu₀⟩ := activeTrees_nonempty H L hT
      have hu0v : u₀ = v := Finset.mem_singleton.mp (hsub hu₀); subst hu0v
      exact Finset.Subset.antisymm hsub (Finset.singleton_subset_iff.mpr hu₀)
    · rintro rfl; simp [treeMass, hw'v]
  have hinj : ∀ (p : ColorPair 3) (x : ListColoring H L),
      Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w' T.1) := by
    intro p x T₁ T₂ heq; by_contra hne
    have hdisj : Disjoint T₁.1 T₂.1 :=
      activeTrees_disjoint H L T₁.2 T₂.2 (fun h => hne (Subtype.ext h))
    have hsum_er : ∀ T : Finset V,
        treeMass w' T = ∑ u : {u : V // u ≠ v}, if u.1 ∈ T then w' u.1 else 0 := by
      intro T; unfold treeMass
      have : ∑ u ∈ T, w' u = ∑ u : V, if u ∈ T then w' u else 0 := by simp [Finset.sum_ite_mem]
      rw [this, ← Finset.add_sum_erase _ _ (Finset.mem_univ v)]
      have hv0 : (if v ∈ T then w' v else 0) = 0 := by simp [hw'v]
      rw [hv0, zero_add]
      refine Finset.sum_bij (fun (u : V) hu => (⟨u, (Finset.mem_erase.mp hu).1⟩ : {u : V // u ≠ v}))
        (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
        (fun u _ => ⟨u.1, Finset.mem_erase.mpr ⟨u.2, Finset.mem_univ _⟩, rfl⟩) (fun _ _ => rfl)
    have hlin : ∑ u : {u : V // u ≠ v},
        ((if u.1 ∈ T₁.1 then (1 : ℚ) else 0) - (if u.1 ∈ T₂.1 then 1 else 0)) • w' u.1 = 0 := by
      simp only [sub_smul, Finset.sum_sub_distrib, ite_smul, one_smul, zero_smul]
      dsimp only at heq
      rw [← hsum_er T₁.1, ← hsum_er T₂.1, heq, sub_self]
    have h0 := (Fintype.linearIndependent_iff.mp hw'li_ne) _ hlin
    have hsub1 : T₁.1 ⊆ {v} := fun u hu => by
      rw [Finset.mem_singleton]; by_contra huv
      have hu0 := h0 ⟨u, huv⟩; have hu2 : u ∉ T₂.1 := Finset.disjoint_left.mp hdisj hu
      simp [hu, hu2] at hu0
    have hsub2 : T₂.1 ⊆ {v} := fun u hu => by
      rw [Finset.mem_singleton]; by_contra huv
      have hu0 := h0 ⟨u, huv⟩; have hu1 : u ∉ T₁.1 := Finset.disjoint_right.mp hdisj hu
      simp [hu, hu1] at hu0
    obtain ⟨u₁, hu₁⟩ := activeTrees_nonempty H L T₁.2
    obtain ⟨u₂, hu₂⟩ := activeTrees_nonempty H L T₂.2
    exact Finset.disjoint_left.mp hdisj ((Finset.mem_singleton.mp (hsub1 hu₁)) ▸ hu₁)
      ((Finset.mem_singleton.mp (hsub2 hu₂)) ▸ hu₂)
  exact ⟨hw'v, hw'pos_ne, hw'li_ne, hmass_w', hnn, hzero, hinj⟩

/-- Helper 1: If `f₀` is orthogonal to all zero modes (`modeMinMass w' k = 0`),
then `f₀` is constant on fibers over `Y = H - v`. -/
lemma fiber_constant_of_ortho_zero_modes (H : MultiGraph V) (L : V → Finset (Fin 3))
    (v : V) (hv_full : L v = Finset.univ)
    (w' : V → ℝ) (hw'v : w' v = 0)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (f₀ : ListColoring H L → ℝ)
    (hortho : ∀ k : Mode H L, modeMinMass H L w' k = 0 → ∑ ω, f₀ ω * modePsi H L k ω = 0) :
    ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂ := by
  intro x₁ x₂ hres
  by_cases hv_eq : x₁.val v = x₂.val v
  · have : x₁ = x₂ := by
      apply ListColoring.ext; intro u
      by_cases hu : u = v
      · subst hu; exact hv_eq
      · exact congr_arg (fun η => η.val ⟨u, hu⟩) hres
    rw [this]
  · let a := min (x₁.val v) (x₂.val v)
    let b := max (x₁.val v) (x₂.val v)
    have hab : a < b := lt_of_le_of_ne min_le_max (by
      intro heq
      dsimp only [a, b] at heq
      rcases le_total (x₁.val v) (x₂.val v) with hle | hle
      · rw [min_eq_left hle, max_eq_right hle] at heq; exact hv_eq heq
      · rw [min_eq_right hle, max_eq_left hle] at heq; exact hv_eq heq.symm)
    let p : ColorPair 3 := ⟨(a, b), hab⟩
    have hmem1 : p.mem (x₁.val v) := by
      rcases le_total (x₁.val v) (x₂.val v) with hle | hle
      · exact Or.inl (min_eq_left hle).symm
      · exact Or.inr (max_eq_left hle).symm
    have hsing1 : {v} ∈ activeTrees H L p x₁ := by
      rw [singleton_v_active_iff H L v hv_full p x₁]
      have ha1 := val_mem_availColors H L v x₁
      have ha2 := val_mem_availColors H L v x₂
      rw [← hres] at ha2
      refine ⟨hmem1, ?_, ?_⟩
      · rcases le_total (x₁.val v) (x₂.val v) with hle | hle
        · simpa [p, a, min_eq_left hle] using ha1
        · simpa [p, a, min_eq_right hle] using ha2
      · rcases le_total (x₁.val v) (x₂.val v) with hle | hle
        · simpa [p, b, max_eq_right hle] using ha2
        · simpa [p, b, max_eq_left hle] using ha1
    have hx2_eq : x₂ = flipTrees H L p x₁ {{v}} (Finset.singleton_subset_iff.mpr hsing1) := by
      apply ListColoring.ext; intro u
      by_cases hu : u = v
      · subst hu
        dsimp only [flipTrees]
        have hex : ∃ T ∈ ({{u}} : Finset (Finset V)), u ∈ T :=
          ⟨{u}, Finset.mem_singleton_self _, Finset.mem_singleton_self _⟩
        simp only [hex, ↓reduceIte]
        rcases le_total (x₁.val u) (x₂.val u) with hle | hle
        · have h1 : x₁.val u = p.1.1 := (min_eq_left hle).symm
          have h2 : x₂.val u = p.1.2 := (max_eq_right hle).symm
          rw [h1, h2, p.swap_fst]
        · have h1 : x₁.val u = p.1.2 := (max_eq_left hle).symm
          have h2 : x₂.val u = p.1.1 := (min_eq_right hle).symm
          rw [h1, h2, p.swap_snd]
      · dsimp only [flipTrees]
        have hnot : ¬ ∃ T ∈ ({{v}} : Finset (Finset V)), u ∈ T := by
          rintro ⟨T, hT, huT⟩; exact hu (Finset.mem_singleton.mp (Finset.mem_singleton.mp hT ▸ huT))
        simp only [hnot, ↓reduceIte]
        exact (congr_arg (fun η => η.val ⟨u, hu⟩) hres).symm
    let O₀ : {O // O ∈ cubes H L p} := ⟨cubeOf H L p x₁, Finset.mem_image_of_mem _ (Finset.mem_univ x₁)⟩
    have hx1_O : x₁ ∈ O₀.1 := mem_cubeOf_self H L p x₁
    have hx2_O : x₂ ∈ O₀.1 := by
      change x₂ ∈ cubeOf H L p x₁; rw [cubeOf, Finset.mem_filter]
      exact ⟨Finset.mem_univ _, {{v}}, Finset.singleton_subset_iff.mpr hsing1, hx2_eq⟩
    have hsing_rep : {v} ∈ activeTrees H L p (modeRep H L p O₀) := by
      have hrel : CubeRel H L p x₁ (modeRep H L p O₀) := (Finset.mem_filter.mp (modeRep_mem H L p O₀)).2
      rw [activeTrees_eq_of_cubeRel H L hrel]; exact hsing1
    let ι_full := {T // T ∈ activeTrees H L p (modeRep H L p O₀)}
    let ι_pos := {T // T ∈ posActiveTrees H L v p (modeRep H L p O₀)}
    let eOpt : Option ι_pos ≃ ι_full :=
      { toFun := Option.elim' ⟨{v}, hsing_rep⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
        invFun := fun T => if h : T.1 = {v} then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
        left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
        right_inv := fun T => by
          by_cases h : T.1 = {v}
          · simp only [h, ↓reduceDIte]; apply Subtype.ext; exact h.symm
          · simp [h] }
    let gOpt : (Option ι_pos → Bool) → ℝ :=
      fun b => f₀ (cubeMap H L p (modeRep H L p O₀) (b ∘ eOpt.symm))
    have hortho_opt : ∀ I : Finset (Option ι_pos), none ∈ I →
        ∑ b : Option ι_pos → Bool, gOpt b * BooleanCube.walshNorm I b = 0 := by
      intro I hnoneI
      let I' : Finset ι_full := I.map eOpt.toEmbedding
      have hI'ne : I'.Nonempty := ⟨eOpt none, Finset.mem_map_of_mem _ hnoneI⟩
      let k : Mode H L := ⟨p, O₀, ⟨I', hI'ne⟩⟩
      have ha'0 : modeMinMass H L w' k = 0 := by
        apply le_antisymm
        · have hmem : (⟨{v}, hsing_rep⟩ : ι_full) ∈ I' := Finset.mem_map_of_mem _ hnoneI
          have hle := Finset.inf'_le (fun T : ι_full => treeMass w' T.1) hmem
          have h0 : treeMass w' {v} = 0 := by simp [treeMass, hw'v]
          exact hle.trans h0.le
        · obtain ⟨T, _, hTm⟩ := Finset.exists_mem_eq_inf' hI'ne (fun T : ι_full => treeMass w' T.1)
          change 0 ≤ I'.inf' hI'ne (fun T => treeMass w' T.1)
          rw [hTm]; exact hw'nn p (modeRep H L p O₀) T.2
      have hdot0 := hortho k ha'0
      rw [modePsi_dot H L f₀ p O₀ ⟨I', hI'ne⟩] at hdot0
      let eFun : (Option ι_pos → Bool) ≃ (ι_full → Bool) :=
        { toFun := fun b => b ∘ eOpt.symm
          invFun := fun b => b ∘ eOpt
          left_inv := fun b => funext fun o => by simp
          right_inv := fun b => funext fun T => by simp }
      have hcard : Fintype.card (Option ι_pos) = Fintype.card ι_full := Fintype.card_congr eOpt
      have hsum_eq : ∑ b : Option ι_pos → Bool, gOpt b * BooleanCube.walshNorm I b =
          ∑ b' : ι_full → Bool, f₀ (cubeMap H L p (modeRep H L p O₀) b') * BooleanCube.walshNorm I' b' := by
        refine Fintype.sum_equiv eFun _ _ (fun b => ?_)
        congr 1; unfold BooleanCube.walshNorm BooleanCube.walsh
        rw [hcard, show I' = I.map eOpt.toEmbedding from rfl, Finset.prod_map]; simp [eFun]
      rw [hsum_eq, hdot0]
    let b₁ : Option ι_pos → Bool := ((modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩) ∘ eOpt
    let b₂ : Option ι_pos → Bool := ((modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩) ∘ eOpt
    have hb1_val : gOpt b₁ = f₀ x₁ := by
      dsimp only [gOpt, b₁]
      have : ((((modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩) ∘ eOpt) ∘ eOpt.symm) =
          (modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩ := by ext T; simp
      rw [this]
      exact congr_arg f₀ (congr_arg Subtype.val ((modeCubeEquiv H L p O₀).apply_symm_apply ⟨x₁, hx1_O⟩))
    have hb2_val : gOpt b₂ = f₀ x₂ := by
      dsimp only [gOpt, b₂]
      have : ((((modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩) ∘ eOpt) ∘ eOpt.symm) =
          (modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩ := by ext T; simp
      rw [this]
      exact congr_arg f₀ (congr_arg Subtype.val ((modeCubeEquiv H L p O₀).apply_symm_apply ⟨x₂, hx2_O⟩))
    have hsame_some : ∀ j : ι_pos, b₁ (some j) = b₂ (some j) := by
      intro j
      obtain ⟨u, hu⟩ := activeTrees_nonempty H L (Finset.mem_of_mem_erase j.2)
      have huv : u ≠ v := by
        intro heq; subst heq
        exact Finset.disjoint_left.mp
          (activeTrees_disjoint H L (Finset.mem_of_mem_erase j.2) hsing_rep (Finset.mem_erase.mp j.2).1)
          hu (Finset.mem_singleton_self u)
      have hx12_u : x₁.val u = x₂.val u := congr_arg (fun η => η.val ⟨u, huv⟩) hres
      have hx1_eq : cubeMap H L p (modeRep H L p O₀) ((modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩) = x₁ :=
        congr_arg Subtype.val ((modeCubeEquiv H L p O₀).apply_symm_apply ⟨x₁, hx1_O⟩)
      have hx2_eq' : cubeMap H L p (modeRep H L p O₀) ((modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩) = x₂ :=
        congr_arg Subtype.val ((modeCubeEquiv H L p O₀).apply_symm_apply ⟨x₂, hx2_O⟩)
      rw [← hx1_eq, ← hx2_eq'] at hx12_u
      have hT := Finset.mem_of_mem_erase j.2
      rw [cubeMap_val_mem H L p (modeRep H L p O₀) _ hT hu,
        cubeMap_val_mem H L p (modeRep H L p O₀) _ hT hu] at hx12_u
      have hne_swap := p.swap_ne_self (activeTrees_mem_pair H L hT hu)
      change ((modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩) ⟨j.1, hT⟩ =
        ((modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩) ⟨j.1, hT⟩
      cases h1 : ((modeCubeEquiv H L p O₀).symm ⟨x₁, hx1_O⟩) ⟨j.1, hT⟩ <;>
        cases h2 : ((modeCubeEquiv H L p O₀).symm ⟨x₂, hx2_O⟩) ⟨j.1, hT⟩
      · rfl
      · rw [h1, h2] at hx12_u; simp only [Bool.false_eq_true, ↓reduceIte] at hx12_u
        exact (hne_swap hx12_u.symm).elim
      · rw [h1, h2] at hx12_u; simp only [Bool.false_eq_true, ↓reduceIte] at hx12_u
        exact (hne_swap hx12_u).elim
      · rfl
    have heven := BooleanCube.even_of_ortho_odd_walsh gOpt hortho_opt (fun j => b₁ (some j))
    have hb1_eq : b₁ = Option.elim' (b₁ none) (fun j => b₁ (some j)) := by ext o; cases o <;> rfl
    have hb2_eq : b₂ = Option.elim' (b₂ none) (fun j => b₁ (some j)) := by
      ext o; cases o with | none => rfl | some j => exact (hsame_some j).symm
    rw [← hb1_val, ← hb2_val, hb1_eq, hb2_eq]
    cases b₁ none <;> cases b₂ none <;> simp [heven]

private def subtypeEqEquiv {α : Type*} {s t : Finset α} (h : s = t) :
    {a // a ∈ s} ≃ {a // a ∈ t} where
  toFun a := ⟨a.1, h ▸ a.2⟩
  invFun b := ⟨b.1, h.symm ▸ b.2⟩
  left_inv := fun ⟨_, _⟩ => rfl
  right_inv := fun ⟨_, _⟩ => rfl

private lemma subtypeEqEquiv_val {α : Type*} {s t : Finset α} (h : s = t) (a : {a // a ∈ s}) :
    (subtypeEqEquiv h a).1 = a.1 := rfl

private lemma subtypeEqEquiv_symm_val {α : Type*} {s t : Finset α} (h : s = t) (b : {a // a ∈ t}) :
    ((subtypeEqEquiv h).symm b).1 = b.1 := rfl

private lemma pos_activeTrees_eq_on_cube (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) {ω : ListColoring H L} (hω : ω ∈ O.1) :
    posActiveTrees H L v p ω = posActiveTrees H L v p (modeRep H L p O) := by
  rw [cube_eq_modeRep H L p O] at hω
  unfold posActiveTrees
  rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hω).2]

private lemma posCubeMap_eq_cubeMap (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p}) (ω : ListColoring H L) (hω : ω ∈ O.1)
    (b : {T // T ∈ posActiveTrees H L v p ω} → Bool)
    (b' : {T // T ∈ posActiveTrees H L v p (modeRep H L p O)} → Bool)
    (hb : ∀ T h1 h2, b ⟨T, h1⟩ = b' ⟨T, h2⟩) :
    let x₀ := modeRep H L p O
    let bω := (modeCubeEquiv H L p O).symm ⟨ω, hω⟩
    posCubeMap H L v p ω b =
      cubeMap H L p x₀ (fun T =>
        if hne : T.1 = {v} then bω T else xor (b' ⟨T.1, Finset.mem_erase.mpr ⟨hne, T.2⟩⟩) (bω T)) := by
  intro x₀ bω
  have hω_eq : ω = cubeMap H L p x₀ bω :=
    congr_arg Subtype.val ((modeCubeEquiv H L p O).apply_symm_apply ⟨ω, hω⟩).symm
  have hact_ω : activeTrees H L p ω = activeTrees H L p x₀ := by
    rw [cube_eq_modeRep H L p O] at hω; exact activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hω).2
  have hpos_eq : posActiveTrees H L v p ω = posActiveTrees H L v p x₀ :=
    pos_activeTrees_eq_on_cube H L v p O hω
  apply ListColoring.ext; intro u
  have hω_val : ω.val u = (cubeMap H L p x₀ bω).val u := congr_arg (fun z => z.val u) hω_eq
  by_cases hu : ∃ T ∈ activeTrees H L p x₀, u ∈ T
  · obtain ⟨T, hT, huT⟩ := hu
    rw [cubeMap_val_mem H L p x₀ _ hT huT]
    by_cases hTv : T = {v}
    · subst hTv; simp only [↓reduceDIte]
      have hu_not_pos : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T // T ∈ posActiveTrees H L v p ω} => b T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u ∈ T' := by
        rintro ⟨T', hT'mem, huT'⟩
        simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Function.Embedding.coeFn_mk] at hT'mem
        obtain ⟨⟨T'', hT''⟩, _, rfl⟩ := hT'mem
        have hT''_act : T'' ∈ activeTrees H L p x₀ := hact_ω ▸ Finset.mem_of_mem_erase hT''
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L hT''_act hT (Finset.mem_erase.mp hT'').1) huT' huT
      change (if ∃ T' ∈ _, u ∈ T' then p.swap (ω.val u) else ω.val u) = _
      simp only [hu_not_pos, ↓reduceIte]
      rw [hω_val, cubeMap_val_mem H L p x₀ bω hT huT]
    · simp only [hTv, ↓reduceDIte]
      have hTpos₀ : T ∈ posActiveTrees H L v p x₀ := Finset.mem_erase.mpr ⟨hTv, hT⟩
      have hTpos : T ∈ posActiveTrees H L v p ω := hpos_eq.symm ▸ hTpos₀
      have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T // T ∈ posActiveTrees H L v p ω} => b T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u ∈ T') ↔ b ⟨T, hTpos⟩ = true := by
        constructor
        · rintro ⟨T', hT'mem, huT'⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hT'mem
          obtain ⟨⟨T'', hT''⟩, hb'', rfl⟩ := hT'mem
          have hTeq : T'' = T := by
            by_contra hne
            exact Finset.disjoint_left.mp
              (activeTrees_disjoint H L (hact_ω ▸ Finset.mem_of_mem_erase hT'') hT hne) huT' huT
          subst hTeq; exact hb''
        · intro hb1
          exact ⟨T, Finset.mem_map.mpr ⟨⟨T, hTpos⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hb1⟩, rfl⟩, huT⟩
      change (if ∃ T' ∈ _, u ∈ T' then p.swap (ω.val u) else ω.val u) = _
      have hbeq : b ⟨T, hTpos⟩ = b' ⟨T, hTpos₀⟩ := hb T hTpos hTpos₀
      rw [hω_val, cubeMap_val_mem H L p x₀ bω hT huT]
      by_cases hb1 : b ⟨T, hTpos⟩ = true
      · simp only [hiff.mpr hb1, ↓reduceIte]; rw [← hbeq, hb1]; cases bω ⟨T, hT⟩ <;> simp
      · simp only [mt hiff.mp hb1, ↓reduceIte]; rw [← hbeq]
        have hbf : b ⟨T, hTpos⟩ = false := Bool.eq_false_iff.mpr hb1
        rw [hbf]; cases bω ⟨T, hT⟩ <;> simp
  · push Not at hu
    have hu_not_pos : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T // T ∈ posActiveTrees H L v p ω} => b T' = true).map
        ⟨Subtype.val, Subtype.val_injective⟩, u ∈ T' := by
      rintro ⟨T', hT'mem, huT'⟩
      simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
        Function.Embedding.coeFn_mk] at hT'mem
      obtain ⟨⟨T'', hT''⟩, _, rfl⟩ := hT'mem
      exact hu T'' (hact_ω ▸ Finset.mem_of_mem_erase hT'') huT'
    change (if ∃ T' ∈ _, u ∈ T' then p.swap (ω.val u) else ω.val u) = _
    simp only [hu_not_pos, ↓reduceIte]
    rw [hω_val, cubeMap_val_not_mem H L p x₀ bω hu, cubeMap_val_not_mem H L p x₀ _ hu]

private lemma sum_dite_nonempty {α : Type*} [Fintype α] [DecidableEq α]
    (g : (I : Finset α) → I.Nonempty → ℝ) :
    (∑ I : Finset α, if hI : I.Nonempty then g I hI else 0) =
      ∑ I : {I : Finset α // I.Nonempty}, g I.1 I.2 := by
  rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun I : Finset α => I.Nonempty)]
  have h0 : ∑ I ∈ Finset.univ.filter (fun I : Finset α => ¬ I.Nonempty),
      (if hI : I.Nonempty then g I hI else 0) = 0 :=
    Finset.sum_eq_zero fun I hI => by simp [(Finset.mem_filter.mp hI).2]
  rw [h0, add_zero]
  refine Finset.sum_bij (fun I hI => (⟨I, (Finset.mem_filter.mp hI).2⟩ : {I // I.Nonempty}))
    (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
    (fun I _ => ⟨I.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, I.2⟩, rfl⟩)
    (fun I hI => by simp [(Finset.mem_filter.mp hI).2])

/-- Case 1 of `pos_modes_match_cube`: `{v} ∈ activeTrees H L p (modeRep H L p O)`. -/
private lemma pos_modes_match_cube_sing (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (w' : V → ℝ) (hw'v : w' v = 0)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (hw'zero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}))
    (hw'inj : ∀ (p : ColorPair 3) (x : ListColoring H L),
      Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w' T.1))
    (f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (y : Mode H L → ℝ)
    (hy_opt : ∀ k : Mode H L, modeMinMass H L w' k * y k = ∑ ω, f₀ ω * modePsi H L k ω)
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p})
    (modeC' : Mode H L → Finset V)
    (hC'_mem : ∀ k : Mode H L, ∃ h : modeC' k ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1),
      ⟨modeC' k, h⟩ ∈ k.2.2.1 ∧ treeMass w' (modeC' k) = modeMinMass H L w' k)
    (hsing : {v} ∈ activeTrees H L p (modeRep H L p O)) :
    (∀ ω ∈ O.1, (∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then y ⟨p, O, I⟩ * modePsi H L ⟨p, O, I⟩ ω else 0) =
      pairOpPos H L w' v p f₀ ω) ∧
    ((∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then
          (treeSpare H L (modeC' ⟨p, O, I⟩) : ℝ) * y ⟨p, O, I⟩ ^ 2 else 0) =
      ∑ ω ∈ O.1,
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) /
        ((2 : ℝ) ^ (posActiveTrees H L v p ω).card)) := by
  let x₀ := modeRep H L p O
  let ι_full := {T // T ∈ activeTrees H L p x₀}
  let ι_pos := {T // T ∈ posActiveTrees H L v p x₀}
  have hisPos_iff : ∀ I : {I : Finset ι_full // I.Nonempty},
      0 < modeMinMass H L w' ⟨p, O, I⟩ ↔ (⟨{v}, hsing⟩ : ι_full) ∉ I.1 := by
    intro I; constructor
    · intro hpos hmem
      have hle := Finset.inf'_le (fun T : ι_full => treeMass w' T.1) hmem
      have h0 : treeMass w' {v} = 0 := by simp [treeMass, hw'v]
      have : modeMinMass H L w' ⟨p, O, I⟩ ≤ 0 := hle.trans h0.le; linarith
    · intro hno
      obtain ⟨T, hTI, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T : ι_full => treeMass w' T.1)
      have hTne : T.1 ≠ {v} := fun heq => hno (by convert hTI; exact heq.symm)
      have hpos : 0 < treeMass w' T.1 := by
        rcases lt_or_eq_of_le (hw'nn p x₀ T.2) with hlt | heq
        · exact hlt
        · exact absurd ((hw'zero p x₀ T.2).mp heq.symm) hTne
      change 0 < I.1.inf' I.2 (fun T : ι_full => treeMass w' T.1); rw [hTm]; exact hpos
  let eOpt : Option ι_pos ≃ ι_full :=
    { toFun := Option.elim' ⟨{v}, hsing⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
      invFun := fun T => if h : T.1 = {v} then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
      left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
      right_inv := fun T => by
        by_cases h : T.1 = {v}
        · simp only [h, ↓reduceDIte]; apply Subtype.ext; exact h.symm
        · simp [h] }
  let fPos : (ι_pos → Bool) → ℝ := fun b => f₀ (cubeMap H L p x₀ ((Option.elim' false b) ∘ eOpt.symm))
  have hf_indep : ∀ (bv : Bool) (b : ι_pos → Bool),
      f₀ (cubeMap H L p x₀ ((Option.elim' bv b) ∘ eOpt.symm)) = fPos b := by
    intro bv b; apply hf₀_fiber; apply ListColoring.ext; intro u
    change (cubeMap H L p x₀ ((Option.elim' bv b) ∘ eOpt.symm)).val u.1 =
      (cubeMap H L p x₀ ((Option.elim' false b) ∘ eOpt.symm)).val u.1
    by_cases hu : ∃ T ∈ activeTrees H L p x₀, u.1 ∈ T
    · obtain ⟨T, hT, huT⟩ := hu
      rw [cubeMap_val_mem H L p x₀ _ hT huT, cubeMap_val_mem H L p x₀ _ hT huT]
      have hTv : T ≠ {v} := fun heq => u.2 (Finset.mem_singleton.mp (heq ▸ huT))
      simp [eOpt, hTv]
    · push Not at hu
      rw [cubeMap_val_not_mem H L p x₀ _ hu, cubeMap_val_not_mem H L p x₀ _ hu]
  let embSome : ι_pos ↪ ι_full := ⟨fun T => eOpt (some T), fun _ _ h => Option.some.inj (eOpt.injective h)⟩
  have hcard_opt : Fintype.card ι_full = Fintype.card ι_pos + 1 := by
    rw [← Fintype.card_congr eOpt, Fintype.card_option]
  have hsqrt_opt : Real.sqrt ((2 : ℝ) ^ Fintype.card ι_full) =
      Real.sqrt 2 * Real.sqrt ((2 : ℝ) ^ Fintype.card ι_pos) := by
    rw [hcard_opt, pow_succ', Real.sqrt_mul (by norm_num)]
  have hwalsh_emb : ∀ (J : Finset ι_pos) (bv : Bool) (b : ι_pos → Bool),
      BooleanCube.walshNorm (J.map embSome) ((Option.elim' bv b) ∘ eOpt.symm) =
        BooleanCube.walshNorm J b / Real.sqrt 2 := by
    intro J bv b; unfold BooleanCube.walshNorm BooleanCube.walsh
    rw [Finset.prod_map, hsqrt_opt]
    have : ∀ T ∈ J, BooleanCube.sign (((Option.elim' bv b) ∘ eOpt.symm) (embSome T)) =
        BooleanCube.sign (b T) := fun T _ => by
      change BooleanCube.sign (Option.elim' bv b (eOpt.symm (eOpt (some T)))) = BooleanCube.sign (b T)
      rw [eOpt.symm_apply_apply]; rfl
    rw [Finset.prod_congr rfl this]; ring
  have hdot_emb : ∀ (J : Finset ι_pos) (hJ : J.Nonempty),
      ∑ ω, f₀ ω * modePsi H L ⟨p, O, ⟨J.map embSome, by simp [hJ]⟩⟩ ω =
        Real.sqrt 2 * ∑ b : ι_pos → Bool, fPos b * BooleanCube.walshNorm J b := by
    intro J hJ
    rw [modePsi_dot H L f₀ p O ⟨J.map embSome, by simp [hJ]⟩]
    let eB : (Bool × (ι_pos → Bool)) ≃ (ι_full → Bool) :=
      { toFun := fun q => (Option.elim' q.1 q.2) ∘ eOpt.symm
        invFun := fun bf => (bf (eOpt none), fun j => bf (eOpt (some j)))
        left_inv := fun q => Prod.ext (by simp) (funext fun j => by simp)
        right_inv := fun bf => funext fun T => by
          cases h : eOpt.symm T with
          | none =>
            have hT : T = eOpt none := by rw [← h, eOpt.apply_symm_apply]
            dsimp only [Function.comp_apply]; rw [h]; simp [hT]
          | some j =>
            have hT : T = eOpt (some j) := by rw [← h, eOpt.apply_symm_apply]
            dsimp only [Function.comp_apply]; rw [h]; simp [hT] }
    rw [← Fintype.sum_equiv eB (fun q => f₀ (cubeMap H L p x₀ (eB q)) *
        BooleanCube.walshNorm (J.map embSome) (eB q)) _ (fun _ => rfl), Fintype.sum_prod_type]
    have hterm : ∀ bv b, f₀ (cubeMap H L p x₀ (eB (bv, b))) *
        BooleanCube.walshNorm (J.map embSome) (eB (bv, b)) =
        (fPos b * BooleanCube.walshNorm J b) / Real.sqrt 2 := by
      intro bv b
      change f₀ (cubeMap H L p x₀ ((Option.elim' bv b) ∘ eOpt.symm)) *
        BooleanCube.walshNorm (J.map embSome) ((Option.elim' bv b) ∘ eOpt.symm) = _
      rw [hf_indep bv b, hwalsh_emb J bv b]; ring
    simp_rw [hterm, ← Finset.sum_div, Fintype.sum_bool]
    have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
    have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
    field_simp; ring_nf; rw [hs2]
  have hfunc_pos : ∀ (ω : ListColoring H L) (hω : ω ∈ O.1),
      let bω := (modeCubeEquiv H L p O).symm ⟨ω, hω⟩
      let bω_pos : ι_pos → Bool := fun j => bω (eOpt (some j))
      let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_pos :=
        subtypeEqEquiv (pos_activeTrees_eq_on_cube H L v p O hω)
      (fun b : {T // T ∈ posActiveTrees H L v p ω} → Bool => f₀ (posCubeMap H L v p ω b)) =
        fun b => (fun z => fPos (fun j => xor (z j) (bω_pos j))) (b ∘ ePos.symm) := by
    intro ω hω bω bω_pos ePos
    ext b
    have hcm := posCubeMap_eq_cubeMap H L v p O ω hω b (b ∘ ePos.symm) (fun T h1 h2 =>
      congr_arg b (Subtype.ext (subtypeEqEquiv_symm_val _ ⟨T, h2⟩).symm))
    rw [hcm]
    have heq_f : f₀ (cubeMap H L p x₀ (fun T =>
          if hne : T.1 = {v} then bω T
          else xor ((b ∘ ePos.symm) ⟨T.1, Finset.mem_erase.mpr ⟨hne, T.2⟩⟩) (bω T))) =
        f₀ (cubeMap H L p x₀ ((Option.elim' (bω ⟨{v}, hsing⟩)
          (fun j => xor ((b ∘ ePos.symm) j) (bω_pos j))) ∘ eOpt.symm)) := by
      congr 1; congr 1; ext T
      by_cases hTv : T.1 = {v}
      · simp only [hTv, ↓reduceDIte, Function.comp_apply, eOpt, Equiv.coe_fn_symm_mk]
        congr 1; apply Subtype.ext; exact hTv
      · simp only [hTv, ↓reduceDIte, Function.comp_apply, eOpt, Equiv.coe_fn_symm_mk,
          Option.elim'_some, bω_pos]; rfl
    rw [heq_f, hf_indep]
  have hsum_pos_modes : ∀ (F : {I : Finset ι_full // I.Nonempty} → ℝ),
      (∑ I : {I : Finset ι_full // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then F I else 0) =
        ∑ J : {J : Finset ι_pos // J.Nonempty}, F ⟨J.1.map embSome, by simp [J.2]⟩ := by
    intro F
    rw [← Finset.sum_filter]; symm
    refine Finset.sum_bij (fun J _ => ⟨J.1.map embSome, by simp [J.2]⟩) ?_ ?_ ?_ (fun _ _ => rfl)
    · intro J _; rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, (hisPos_iff _).mpr fun hmem => ?_⟩
      obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
      exact (Finset.mem_erase.mp T.2).1 (congr_arg Subtype.val hTeq)
    · intro _ _ _ _ h; exact Subtype.ext (Finset.map_injective embSome (congr_arg Subtype.val h))
    · intro I hI
      have hpos := (hisPos_iff I).mp (Finset.mem_filter.mp hI).2
      let J : Finset ι_pos := I.1.preimage embSome embSome.injective.injOn
      have hmap : J.map embSome = I.1 := by
        ext T; simp only [J, Finset.mem_map, Finset.mem_preimage]
        constructor
        · rintro ⟨T', hT', rfl⟩; exact hT'
        · intro hTI
          have hTne : T.1 ≠ {v} := fun heq => hpos (by convert hTI; exact heq.symm)
          have hemb : embSome ⟨T.1, Finset.mem_erase.mpr ⟨hTne, T.2⟩⟩ = T := Subtype.ext rfl
          exact ⟨⟨T.1, Finset.mem_erase.mpr ⟨hTne, T.2⟩⟩, hemb.symm ▸ hTI, hemb⟩
      have hJne : J.Nonempty := by
        obtain ⟨T, hTI⟩ := I.2
        have hTne : T.1 ≠ {v} := fun heq => hpos (by convert hTI; exact heq.symm)
        have hemb : embSome ⟨T.1, Finset.mem_erase.mpr ⟨hTne, T.2⟩⟩ = T := Subtype.ext rfl
        exact ⟨⟨T.1, Finset.mem_erase.mpr ⟨hTne, T.2⟩⟩, Finset.mem_preimage.mpr (hemb.symm ▸ hTI)⟩
      exact ⟨⟨J, hJne⟩, Finset.mem_univ _, Subtype.ext hmap⟩
  constructor
  · intro ω hω
    let bω := (modeCubeEquiv H L p O).symm ⟨ω, hω⟩
    let bω_pos : ι_pos → Bool := fun j => bω (eOpt (some j))
    let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_pos :=
      subtypeEqEquiv (pos_activeTrees_eq_on_cube H L v p O hω)
    have hpairOpPos : pairOpPos H L w' v p f₀ ω =
        BooleanCube.cubeOp (fun T : ι_pos => treeMass w' T.1) fPos bω_pos := by
      unfold pairOpPos
      have hmass : (fun T : {T // T ∈ posActiveTrees H L v p ω} => treeMass w' T.1) =
          (fun T : ι_pos => treeMass w' T.1) ∘ ePos :=
        funext fun T => congr_arg (treeMass w') (subtypeEqEquiv_val _ T).symm
      rw [hfunc_pos ω hω, hmass]
      have hreind := BooleanCube.cubeOp_reindex ePos (fun T : ι_pos => treeMass w' T.1)
        (fun z => fPos (fun j => xor (z j) (bω_pos j))) (fun _ => false)
      rw [hreind]
      have hfalse : ((fun _ : {T // T ∈ posActiveTrees H L v p ω} => false) ∘ ePos.symm) = (fun _ => false) :=
        funext fun _ => rfl
      rw [hfalse, BooleanCube.cubeOp_xor_invariance]; congr 1; ext j; simp
    rw [hsum_pos_modes, hpairOpPos]
    unfold BooleanCube.cubeOp
    rw [sum_dite_nonempty]
    apply Finset.sum_congr rfl; intro J _
    let k : Mode H L := ⟨p, O, ⟨J.1.map embSome, by simp [J.2]⟩⟩
    have hpos_k : 0 < modeMinMass H L w' k := (hisPos_iff _).mpr fun hmem => by
      obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
      exact (Finset.mem_erase.mp T.2).1 (congr_arg Subtype.val hTeq)
    have hy_val : y k = (∑ ω', f₀ ω' * modePsi H L k ω') / modeMinMass H L w' k :=
      eq_div_of_mul_eq hpos_k.ne' (by rw [mul_comm]; exact hy_opt k)
    have hinf : modeMinMass H L w' k = J.1.inf' J.2 (fun T : ι_pos => treeMass w' T.1) := by
      dsimp only [modeMinMass, k]; rw [Finset.inf'_map]; rfl
    rw [hy_val, hdot_emb J.1 J.2, hinf]
    simp only [modePsi, hω, ↓reduceDIte]
    have hbω_eq : bω = (Option.elim' (bω (eOpt none)) bω_pos) ∘ eOpt.symm := by
      ext T
      cases h : eOpt.symm T with
      | none =>
        have hT : T = eOpt none := by rw [← h, eOpt.apply_symm_apply]
        dsimp only [Function.comp_apply]; rw [h]; simp [hT]
      | some j =>
        have hT : T = eOpt (some j) := by rw [← h, eOpt.apply_symm_apply]
        dsimp only [Function.comp_apply]; rw [h]; simp [hT, bω_pos]
    have hwn := hwalsh_emb J.1 (bω (eOpt none)) bω_pos
    rw [← hbω_eq] at hwn; rw [hwn]
    have hs2ne : Real.sqrt 2 ≠ 0 := by positivity
    field_simp
  · rw [hsum_pos_modes]
    have hcurPos : ∀ (ω : ListColoring H L) (hω : ω ∈ O.1),
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) =
        ∑ T : ι_pos, (treeSpare H L T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T : ι_pos => treeMass w' T.1) fPos T := by
      intro ω hω
      let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_pos :=
        subtypeEqEquiv (pos_activeTrees_eq_on_cube H L v p O hω)
      have hmass : (fun T : {T // T ∈ posActiveTrees H L v p ω} => treeMass w' T.1) =
          (fun T : ι_pos => treeMass w' T.1) ∘ ePos :=
        funext fun T => congr_arg (treeMass w') (subtypeEqEquiv_val _ T).symm
      refine Fintype.sum_equiv ePos _ _ (fun T => ?_)
      rw [hfunc_pos ω hω, hmass]
      have hreind := BooleanCube.cubeCurrent_reindex ePos (fun T : ι_pos => treeMass w' T.1)
        (fun z => fPos (fun j => xor (z j) (((modeCubeEquiv H L p O).symm ⟨ω, hω⟩) (eOpt (some j))))) T
      rw [hreind, BooleanCube.cubeCurrent_xor_invariance, subtypeEqEquiv_val]
    have hcard_O : O.1.card = 2 * 2 ^ Fintype.card ι_pos := by
      rw [cube_eq_modeRep H L p O, cubeOf_card]
      have : (activeTrees H L p x₀).card = Fintype.card ι_pos + 1 := by
        rw [← Fintype.card_coe]; exact hcard_opt
      rw [this, pow_succ']
    have hrhs : ∑ ω ∈ O.1,
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) /
        ((2 : ℝ) ^ (posActiveTrees H L v p ω).card) =
        2 * ∑ T : ι_pos, (treeSpare H L T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T : ι_pos => treeMass w' T.1) fPos T := by
      have hconst : ∀ ω ∈ O.1,
          (∑ T : {T // T ∈ posActiveTrees H L v p ω},
            (treeSpare H L T.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
                (fun b => f₀ (posCubeMap H L v p ω b)) T) /
          ((2 : ℝ) ^ (posActiveTrees H L v p ω).card) =
          (∑ T : ι_pos, (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T : ι_pos => treeMass w' T.1) fPos T) /
          ((2 : ℝ) ^ Fintype.card ι_pos) := by
        intro ω hω; rw [hcurPos ω hω, pos_activeTrees_eq_on_cube H L v p O hω, Fintype.card_coe]
      rw [Finset.sum_congr rfl hconst, Finset.sum_const, nsmul_eq_mul, hcard_O]
      push_cast
      have h2ne : ((2 : ℝ) ^ Fintype.card ι_pos) ≠ 0 := by positivity
      field_simp
    rw [hrhs]
    unfold BooleanCube.cubeCurrent
    conv_rhs => arg 2; arg 2; ext T; rw [Finset.mul_sum]
    rw [Finset.sum_comm, Finset.mul_sum]
    rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun J : Finset ι_pos => J.Nonempty)]
    conv_rhs =>
      arg 2
      rw [Finset.sum_eq_zero (fun J hJ => by
        rw [mul_eq_zero]; right
        exact Finset.sum_eq_zero fun T _ => by simp [(Finset.mem_filter.mp hJ).2])]
    rw [add_zero]; symm
    refine Finset.sum_bij (fun J hJ => (⟨J, (Finset.mem_filter.mp hJ).2⟩ : {J // J.Nonempty}))
      (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun J _ => ⟨J.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, J.2⟩, rfl⟩) (fun J hJ => ?_)
    have hJne : J.Nonempty := (Finset.mem_filter.mp hJ).2
    let k : Mode H L := ⟨p, O, ⟨J.map embSome, by simp [hJne]⟩⟩
    have hpos_k : 0 < modeMinMass H L w' k := (hisPos_iff _).mpr fun hmem => by
      obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
      exact (Finset.mem_erase.mp T.2).1 (congr_arg Subtype.val hTeq)
    have hy_val : y k = (∑ ω', f₀ ω' * modePsi H L k ω') / modeMinMass H L w' k :=
      eq_div_of_mul_eq hpos_k.ne' (by rw [mul_comm]; exact hy_opt k)
    have hinf : modeMinMass H L w' k = J.inf' hJne (fun T : ι_pos => treeMass w' T.1) := by
      dsimp only [modeMinMass, k]; rw [Finset.inf'_map]; rfl
    obtain ⟨T₀, hT₀J, hT₀m⟩ := Finset.exists_mem_eq_inf' hJne (fun T : ι_pos => treeMass w' T.1)
    obtain ⟨hCk_act, _, hCk_mass⟩ := hC'_mem k
    have hC'eq : modeC' k = T₀.1 := by
      have h1 : treeMass w' (⟨modeC' k, hCk_act⟩ : ι_full).1 = treeMass w' (embSome T₀).1 := by
        change treeMass w' (modeC' k) = treeMass w' T₀.1
        rw [hCk_mass, hinf, ← hT₀m]
      exact congr_arg Subtype.val (hw'inj p x₀ h1)
    rw [Finset.sum_eq_single T₀]
    · simp only [hJne, ↓reduceDIte, hT₀J, hT₀m, and_self, ↓reduceIte]
      rw [hy_val, hdot_emb J hJne, hinf, hC'eq, ← hT₀m]
      have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
      rw [mul_div_assoc, mul_pow, hs2]; ring
    · intro T _ hTne
      simp only [hJne, ↓reduceDIte]
      have hnot : ¬ (T ∈ J ∧ treeMass w' T.1 = J.inf' hJne (fun T => treeMass w' T.1)) := by
        rintro ⟨_, heq⟩
        have h1 : treeMass w' (embSome T).1 = treeMass w' (embSome T₀).1 := heq.trans hT₀m
        exact hTne (embSome.injective (hw'inj p x₀ h1))
      simp [hnot]
    · intro h; exact (h (Finset.mem_univ T₀)).elim

/-- Case 2 of `pos_modes_match_cube`: `{v} ∉ activeTrees H L p (modeRep H L p O)`. -/
private lemma pos_modes_match_cube_nosing (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (w' : V → ℝ)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (hw'zero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}))
    (hw'inj : ∀ (p : ColorPair 3) (x : ListColoring H L),
      Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w' T.1))
    (f₀ : ListColoring H L → ℝ)
    (y : Mode H L → ℝ)
    (hy_opt : ∀ k : Mode H L, modeMinMass H L w' k * y k = ∑ ω, f₀ ω * modePsi H L k ω)
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p})
    (modeC' : Mode H L → Finset V)
    (hC'_mem : ∀ k : Mode H L, ∃ h : modeC' k ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1),
      ⟨modeC' k, h⟩ ∈ k.2.2.1 ∧ treeMass w' (modeC' k) = modeMinMass H L w' k)
    (hsing : {v} ∉ activeTrees H L p (modeRep H L p O)) :
    (∀ ω ∈ O.1, (∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then y ⟨p, O, I⟩ * modePsi H L ⟨p, O, I⟩ ω else 0) =
      pairOpPos H L w' v p f₀ ω) ∧
    ((∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then
          (treeSpare H L (modeC' ⟨p, O, I⟩) : ℝ) * y ⟨p, O, I⟩ ^ 2 else 0) =
      ∑ ω ∈ O.1,
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) /
        ((2 : ℝ) ^ (posActiveTrees H L v p ω).card)) := by
  let x₀ := modeRep H L p O
  let ι_full := {T // T ∈ activeTrees H L p x₀}
  have hpos_eq : posActiveTrees H L v p x₀ = activeTrees H L p x₀ := Finset.erase_eq_of_notMem hsing
  have hall_pos : ∀ I : {I : Finset ι_full // I.Nonempty}, 0 < modeMinMass H L w' ⟨p, O, I⟩ := by
    intro I
    obtain ⟨T, _, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T : ι_full => treeMass w' T.1)
    have hTne : T.1 ≠ {v} := fun heq => hsing (heq ▸ T.2)
    have hpos : 0 < treeMass w' T.1 := by
      rcases lt_or_eq_of_le (hw'nn p x₀ T.2) with hlt | heq
      · exact hlt
      · exact absurd ((hw'zero p x₀ T.2).mp heq.symm) hTne
    change 0 < I.1.inf' I.2 (fun T : ι_full => treeMass w' T.1); rw [hTm]; exact hpos
  let fFull : (ι_full → Bool) → ℝ := fun b => f₀ (cubeMap H L p x₀ b)
  have hfunc_full : ∀ (ω : ListColoring H L) (hω : ω ∈ O.1),
      let bω := (modeCubeEquiv H L p O).symm ⟨ω, hω⟩
      let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_full :=
        subtypeEqEquiv ((pos_activeTrees_eq_on_cube H L v p O hω).trans hpos_eq)
      (fun b : {T // T ∈ posActiveTrees H L v p ω} → Bool => f₀ (posCubeMap H L v p ω b)) =
        fun b => (fun z => fFull (fun T => xor (z T) (bω T))) (b ∘ ePos.symm) := by
    intro ω hω bω ePos; ext b
    have hcm := posCubeMap_eq_cubeMap H L v p O ω hω b
      (fun T => (b ∘ ePos.symm) ⟨T.1, hpos_eq ▸ T.2⟩)
      (fun T h1 h2 => congr_arg b (Subtype.ext
        (subtypeEqEquiv_symm_val ((pos_activeTrees_eq_on_cube H L v p O hω).trans hpos_eq) ⟨T, hpos_eq ▸ h2⟩).symm))
    rw [hcm]; congr 1; congr 1; ext T
    have hTne : T.1 ≠ {v} := fun heq => hsing (heq ▸ T.2)
    simp only [hTne, ↓reduceDIte]; rfl
  constructor
  · intro ω hω
    let bω := (modeCubeEquiv H L p O).symm ⟨ω, hω⟩
    let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_full :=
      subtypeEqEquiv ((pos_activeTrees_eq_on_cube H L v p O hω).trans hpos_eq)
    have hpairOpPos : pairOpPos H L w' v p f₀ ω =
        BooleanCube.cubeOp (fun T : ι_full => treeMass w' T.1) fFull bω := by
      unfold pairOpPos
      have hmass : (fun T : {T // T ∈ posActiveTrees H L v p ω} => treeMass w' T.1) =
          (fun T : ι_full => treeMass w' T.1) ∘ ePos :=
        funext fun T => congr_arg (treeMass w') (subtypeEqEquiv_val _ T).symm
      rw [hfunc_full ω hω, hmass]
      have hreind := BooleanCube.cubeOp_reindex ePos (fun T : ι_full => treeMass w' T.1)
        (fun z => fFull (fun T => xor (z T) (bω T))) (fun _ => false)
      rw [hreind]
      have hfalse : ((fun _ : {T // T ∈ posActiveTrees H L v p ω} => false) ∘ ePos.symm) = (fun _ => false) :=
        funext fun _ => rfl
      rw [hfalse, BooleanCube.cubeOp_xor_invariance]; congr 1; ext T; simp
    rw [hpairOpPos]; unfold BooleanCube.cubeOp
    rw [sum_dite_nonempty]
    apply Finset.sum_congr rfl; intro I _
    simp only [hall_pos I, ↓reduceIte]
    let k : Mode H L := ⟨p, O, I⟩
    have hy_val : y k = (∑ ω', f₀ ω' * modePsi H L k ω') / modeMinMass H L w' k :=
      eq_div_of_mul_eq (hall_pos I).ne' (by rw [mul_comm]; exact hy_opt k)
    rw [hy_val, modePsi_dot H L f₀ p O I]; simp only [modePsi, hω, ↓reduceDIte]; rfl
  · have hcurPos : ∀ (ω : ListColoring H L) (hω : ω ∈ O.1),
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) =
        ∑ T : ι_full, (treeSpare H L T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T : ι_full => treeMass w' T.1) fFull T := by
      intro ω hω
      let ePos : {T // T ∈ posActiveTrees H L v p ω} ≃ ι_full :=
        subtypeEqEquiv ((pos_activeTrees_eq_on_cube H L v p O hω).trans hpos_eq)
      have hmass : (fun T : {T // T ∈ posActiveTrees H L v p ω} => treeMass w' T.1) =
          (fun T : ι_full => treeMass w' T.1) ∘ ePos :=
        funext fun T => congr_arg (treeMass w') (subtypeEqEquiv_val _ T).symm
      refine Fintype.sum_equiv ePos _ _ (fun T => ?_)
      rw [hfunc_full ω hω, hmass]
      have hreind := BooleanCube.cubeCurrent_reindex ePos (fun T : ι_full => treeMass w' T.1)
        (fun z => fFull (fun T => xor (z T) (((modeCubeEquiv H L p O).symm ⟨ω, hω⟩) T))) T
      rw [hreind, BooleanCube.cubeCurrent_xor_invariance, subtypeEqEquiv_val]
    have hcard_O : O.1.card = 2 ^ Fintype.card ι_full := by
      rw [cube_eq_modeRep H L p O, cubeOf_card, Fintype.card_coe]
    have hrhs : ∑ ω ∈ O.1,
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) /
        ((2 : ℝ) ^ (posActiveTrees H L v p ω).card) =
        ∑ T : ι_full, (treeSpare H L T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T : ι_full => treeMass w' T.1) fFull T := by
      have hconst : ∀ ω ∈ O.1,
          (∑ T : {T // T ∈ posActiveTrees H L v p ω},
            (treeSpare H L T.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
                (fun b => f₀ (posCubeMap H L v p ω b)) T) /
          ((2 : ℝ) ^ (posActiveTrees H L v p ω).card) =
          (∑ T : ι_full, (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T : ι_full => treeMass w' T.1) fFull T) /
          ((2 : ℝ) ^ Fintype.card ι_full) := by
        intro ω hω; rw [hcurPos ω hω, pos_activeTrees_eq_on_cube H L v p O hω, hpos_eq, Fintype.card_coe]
      rw [Finset.sum_congr rfl hconst, Finset.sum_const, nsmul_eq_mul, hcard_O]
      push_cast
      have h2ne : ((2 : ℝ) ^ Fintype.card ι_full) ≠ 0 := by positivity
      field_simp
    rw [hrhs]
    unfold BooleanCube.cubeCurrent; simp_rw [Finset.mul_sum]; rw [Finset.sum_comm]
    rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun I : Finset ι_full => I.Nonempty)]
    conv_rhs =>
      arg 2
      rw [Finset.sum_eq_zero (fun I hI =>
        Finset.sum_eq_zero fun T _ => by simp [(Finset.mem_filter.mp hI).2])]
    rw [add_zero]; symm
    refine Finset.sum_bij (fun I hI => (⟨I, (Finset.mem_filter.mp hI).2⟩ : {I // I.Nonempty}))
      (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun I _ => ⟨I.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, I.2⟩, rfl⟩) (fun I hI => ?_)
    have hIne : I.Nonempty := (Finset.mem_filter.mp hI).2
    simp only [hall_pos ⟨I, hIne⟩, ↓reduceIte]
    let k : Mode H L := ⟨p, O, ⟨I, hIne⟩⟩
    have hy_val : y k = (∑ ω', f₀ ω' * modePsi H L k ω') / modeMinMass H L w' k :=
      eq_div_of_mul_eq (hall_pos ⟨I, hIne⟩).ne' (by rw [mul_comm]; exact hy_opt k)
    obtain ⟨hCk_act, hCk_I, hCk_m⟩ := hC'_mem k
    let T₀ : ι_full := ⟨modeC' k, hCk_act⟩
    have hT₀I : T₀ ∈ I := hCk_I
    have hT₀m : treeMass w' T₀.1 = I.inf' hIne (fun T => treeMass w' T.1) := hCk_m
    rw [Finset.sum_eq_single T₀]
    · simp only [hIne, ↓reduceDIte, hT₀I, hT₀m, and_self, ↓reduceIte]
      rw [hy_val, modePsi_dot H L f₀ p O ⟨I, hIne⟩]
      change (treeSpare H L (modeC' k) : ℝ) * ((∑ b, fFull b * BooleanCube.walshNorm I b) / (I.inf' hIne fun T => treeMass w' T.1)) ^ 2 =
        (treeSpare H L (modeC' k) : ℝ) * ((∑ b, fFull b * BooleanCube.walshNorm I b) / modeMinMass H L w' k) ^ 2
      rfl
    · intro T _ hTne; simp only [hIne, ↓reduceDIte]
      have hnot : ¬ (T ∈ I ∧ treeMass w' T.1 = I.inf' hIne (fun T => treeMass w' T.1)) := by
        rintro ⟨_, heq⟩; exact hTne (hw'inj p x₀ (heq.trans hCk_m.symm))
      simp [hnot]
    · intro h; exact (h (Finset.mem_univ T₀)).elim

/-- Helper 2: On any cube `O` of pair `p`, positive-mass modes reproduce `pairOpPos` and `pairPhiPos`. -/
lemma pos_modes_match_cube (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (w' : V → ℝ) (hw'v : w' v = 0)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (hw'zero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}))
    (hw'inj : ∀ (p : ColorPair 3) (x : ListColoring H L),
      Function.Injective (fun T : {T // T ∈ activeTrees H L p x} => treeMass w' T.1))
    (f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (y : Mode H L → ℝ)
    (hy_opt : ∀ k : Mode H L, modeMinMass H L w' k * y k = ∑ ω, f₀ ω * modePsi H L k ω)
    (p : ColorPair 3) (O : {O // O ∈ cubes H L p})
    (modeC' : Mode H L → Finset V)
    (hC'_mem : ∀ k : Mode H L, ∃ h : modeC' k ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1),
      ⟨modeC' k, h⟩ ∈ k.2.2.1 ∧ treeMass w' (modeC' k) = modeMinMass H L w' k) :
    (∀ ω ∈ O.1, (∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then y ⟨p, O, I⟩ * modePsi H L ⟨p, O, I⟩ ω else 0) =
      pairOpPos H L w' v p f₀ ω) ∧
    ((∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
        if 0 < modeMinMass H L w' ⟨p, O, I⟩ then
          (treeSpare H L (modeC' ⟨p, O, I⟩) : ℝ) * y ⟨p, O, I⟩ ^ 2 else 0) =
      ∑ ω ∈ O.1,
        (∑ T : {T // T ∈ posActiveTrees H L v p ω},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w' T.1)
              (fun b => f₀ (posCubeMap H L v p ω b)) T) /
        ((2 : ℝ) ^ (posActiveTrees H L v p ω).card)) := by
  by_cases hsing : {v} ∈ activeTrees H L p (modeRep H L p O)
  · exact pos_modes_match_cube_sing H L v w' hw'v hw'nn hw'zero hw'inj f₀ hf₀_fiber y hy_opt p O modeC' hC'_mem hsing
  · exact pos_modes_match_cube_nosing H L v w' hw'nn hw'zero hw'inj f₀ y hy_opt p O modeC' hC'_mem hsing

/-- Helper 3: Any zero-mode `k` (`¬ 0 < modeMinMass w' k`) has zero sum on every `v`-fiber. -/
lemma zero_mode_fiber_sum (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (hv_full : L v = Finset.univ)
    (w' : V → ℝ)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (hw'zero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}))
    (k : Mode H L) (hnotpos : ¬ 0 < modeMinMass H L w' k)
    (η : ListColoring (delGraph H v) (delList L v)) :
    ∑ c : {c // c ∈ availColors H L v η},
      modePsi H L k (extendColoring H L v η c.1 c.2) = 0 := by
  rcases k with ⟨p, O, I⟩
  have hsing_I : ∃ h : {v} ∈ activeTrees H L p (modeRep H L p O), (⟨{v}, h⟩ : _) ∈ I.1 := by
    obtain ⟨T, hTI, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w' T.1)
    have h0 : treeMass w' T.1 = 0 := by
      have hle : modeMinMass H L w' ⟨p, O, I⟩ ≤ 0 := not_lt.mp hnotpos
      change I.1.inf' I.2 (fun T => treeMass w' T.1) ≤ 0 at hle
      rw [hTm] at hle
      exact le_antisymm hle (hw'nn p (modeRep H L p O) T.2)
    have hTv : T.1 = {v} := (hw'zero p (modeRep H L p O) T.2).mp h0
    exact ⟨hTv ▸ T.2, by convert hTI; exact hTv.symm⟩
  obtain ⟨hsing, hmemI⟩ := hsing_I
  by_cases hex : ∃ c : {c // c ∈ availColors H L v η}, extendColoring H L v η c.1 c.2 ∈ O.1
  · obtain ⟨c₁, hc1O⟩ := hex
    have hsing1 : {v} ∈ activeTrees H L p (extendColoring H L v η c₁.1 c₁.2) := by
      rw [cube_eq_modeRep H L p O] at hc1O
      rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hc1O).2]; exact hsing
    have hpair_avail := (singleton_v_active_iff H L v hv_full p _).mp hsing1
    rw [restrict_extend] at hpair_avail
    let ca : {c // c ∈ availColors H L v η} := ⟨p.1.1, hpair_avail.2.1⟩
    let cb : {c // c ∈ availColors H L v η} := ⟨p.1.2, hpair_avail.2.2⟩
    have hca_ne_cb : ca ≠ cb := fun h => p.ne (congr_arg Subtype.val h)
    have hother : ∀ c : {c // c ∈ availColors H L v η}, c ≠ ca → c ≠ cb →
        extendColoring H L v η c.1 c.2 ∉ O.1 := by
      intro c hne1 hne2 hmemO
      have hsing_c : {v} ∈ activeTrees H L p (extendColoring H L v η c.1 c.2) := by
        rw [cube_eq_modeRep H L p O] at hmemO
        rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hmemO).2]; exact hsing
      have hpm := ((singleton_v_active_iff H L v hv_full p _).mp hsing_c).1
      simp only [extendColoring_self] at hpm
      rcases hpm with h | h
      · exact hne1 (Subtype.ext h)
      · exact hne2 (Subtype.ext h)
    have hsum2 : ∑ c : {c // c ∈ availColors H L v η},
        modePsi H L ⟨p, O, I⟩ (extendColoring H L v η c.1 c.2) =
        modePsi H L ⟨p, O, I⟩ (extendColoring H L v η ca.1 ca.2) +
          modePsi H L ⟨p, O, I⟩ (extendColoring H L v η cb.1 cb.2) := by
      rw [← Finset.sum_subset (Finset.subset_univ ({ca, cb} : Finset _))]
      · rw [Finset.sum_pair hca_ne_cb]
      · intro c _ hcnot
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hcnot
        simp [modePsi, hother c hcnot.1 hcnot.2]
    rw [hsum2]
    have hca_O : extendColoring H L v η ca.1 ca.2 ∈ O.1 := by
      have h1 : c₁ = ca ∨ c₁ = cb := by
        rcases hpair_avail.1 with h | h
        · simp only [extendColoring_self] at h; exact Or.inl (Subtype.ext h)
        · simp only [extendColoring_self] at h; exact Or.inr (Subtype.ext h)
      rcases h1 with heq | heq
      · exact heq ▸ hc1O
      · have hcb_O' : extendColoring H L v η cb.1 cb.2 ∈ O.1 := heq ▸ hc1O
        have hsing_b : {v} ∈ activeTrees H L p (extendColoring H L v η cb.1 cb.2) := heq ▸ hsing1
        have hflip : extendColoring H L v η ca.1 ca.2 =
            flipTrees H L p (extendColoring H L v η cb.1 cb.2) {{v}}
              (Finset.singleton_subset_iff.mpr hsing_b) := by
          apply ListColoring.ext; intro u
          by_cases hu : u = v
          · subst hu; simp [ca, cb, flipTrees]
          · simp [hu, flipTrees]
        rw [cube_eq_modeRep H L p O] at hcb_O' ⊢; rw [cubeOf, Finset.mem_filter] at hcb_O' ⊢
        exact ⟨Finset.mem_univ _, cubeRel_trans H L hcb_O'.2 ⟨_, _, hflip⟩⟩
    have hcb_O : extendColoring H L v η cb.1 cb.2 ∈ O.1 := by
      have hsing_a : {v} ∈ activeTrees H L p (extendColoring H L v η ca.1 ca.2) := by
        rw [cube_eq_modeRep H L p O] at hca_O
        rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hca_O).2]; exact hsing
      have hflip : extendColoring H L v η cb.1 cb.2 =
          flipTrees H L p (extendColoring H L v η ca.1 ca.2) {{v}}
            (Finset.singleton_subset_iff.mpr hsing_a) := by
        apply ListColoring.ext; intro u
        by_cases hu : u = v
        · subst hu; simp [ca, cb, flipTrees]
        · simp [hu, flipTrees]
      rw [cube_eq_modeRep H L p O] at hca_O ⊢; rw [cubeOf, Finset.mem_filter] at hca_O ⊢
      exact ⟨Finset.mem_univ _, cubeRel_trans H L hca_O.2 ⟨_, _, hflip⟩⟩
    simp only [modePsi, hca_O, hcb_O, ↓reduceDIte]
    let ba := (modeCubeEquiv H L p O).symm ⟨extendColoring H L v η ca.1 ca.2, hca_O⟩
    let bb := (modeCubeEquiv H L p O).symm ⟨extendColoring H L v η cb.1 cb.2, hcb_O⟩
    have hba_eq : cubeMap H L p (modeRep H L p O) ba = extendColoring H L v η ca.1 ca.2 :=
      congr_arg Subtype.val ((modeCubeEquiv H L p O).apply_symm_apply _)
    have hbb_eq : cubeMap H L p (modeRep H L p O) bb = extendColoring H L v η cb.1 cb.2 :=
      congr_arg Subtype.val ((modeCubeEquiv H L p O).apply_symm_apply _)
    have hbb_rel : ∀ T : {T // T ∈ activeTrees H L p (modeRep H L p O)},
        bb T = if T.1 = {v} then !(ba T) else ba T := by
      intro T
      by_cases hTv : T.1 = {v}
      · have hTeq : T = ⟨{v}, hsing⟩ := Subtype.ext hTv
        subst hTeq
        have hvT : v ∈ ({v} : Finset V) := Finset.mem_singleton_self v
        have h1 := congr_arg (fun x => x.val v) hba_eq
        have h2 := congr_arg (fun x => x.val v) hbb_eq
        rw [cubeMap_val_mem H L p (modeRep H L p O) ba hsing hvT, extendColoring_self] at h1
        rw [cubeMap_val_mem H L p (modeRep H L p O) bb hsing hvT, extendColoring_self] at h2
        simp only [↓reduceIte]
        have hne_ab : ca.1 ≠ cb.1 := p.ne
        cases hbaT : ba ⟨{v}, hsing⟩ <;> cases hbbT : bb ⟨{v}, hsing⟩ <;> simp_all
      · obtain ⟨u, huT⟩ := activeTrees_nonempty H L T.2
        have huv : u ≠ v := by
          intro heq; subst heq
          exact Finset.disjoint_left.mp (activeTrees_disjoint H L T.2 hsing hTv) huT
            (Finset.mem_singleton_self u)
        have h1 := congr_arg (fun x => x.val u) hba_eq
        have h2 := congr_arg (fun x => x.val u) hbb_eq
        rw [cubeMap_val_mem H L p (modeRep H L p O) ba T.2 huT, extendColoring_ne _ _ _ _ _ _ huv] at h1
        rw [cubeMap_val_mem H L p (modeRep H L p O) bb T.2 huT, extendColoring_ne _ _ _ _ _ _ huv] at h2
        simp only [hTv, ↓reduceIte]
        have hswap_ne := p.swap_ne_self (activeTrees_mem_pair H L T.2 huT)
        cases hbaT : ba T <;> cases hbbT : bb T <;> simp_all
    have hneg : BooleanCube.walshNorm I.1 bb = -BooleanCube.walshNorm I.1 ba := by
      unfold BooleanCube.walshNorm; rw [← neg_div]; congr 1
      have hsplit : I.1 = insert ⟨{v}, hsing⟩ (I.1.erase ⟨{v}, hsing⟩) := (Finset.insert_erase hmemI).symm
      rw [hsplit, BooleanCube.walsh_insert (Finset.notMem_erase _ _),
        BooleanCube.walsh_insert (Finset.notMem_erase _ _)]
      have hrest : BooleanCube.walsh (I.1.erase ⟨{v}, hsing⟩) bb =
          BooleanCube.walsh (I.1.erase ⟨{v}, hsing⟩) ba := by
        apply Finset.prod_congr rfl; intro T hT
        have hTne : T.1 ≠ {v} := fun heq => (Finset.ne_of_mem_erase hT) (Subtype.ext heq)
        rw [hbb_rel T]; simp only [hTne, ↓reduceIte]
      rw [hrest, hbb_rel ⟨{v}, hsing⟩]; simp only [↓reduceIte]
      cases ba ⟨{v}, hsing⟩ <;> simp
    rw [hneg]; ring
  · push Not at hex
    apply Finset.sum_eq_zero; intro c _; simp [modePsi, hex c]

/-- Helper 4: Given `z` with zero `v`-fiber sums, construct zero-mode coefficients `yZ` with
`∑_{zero} yZ k * modePsi k = z` and `∑_{zero} yZ k ^ 2 = ∑ η, (2 / b η) * ‖z‖_η^2`. -/
lemma zero_modes_fiber_opt (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V)
    (hv_full : L v = Finset.univ)
    (w' : V → ℝ) (hw'v : w' v = 0)
    (hw'nn : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → 0 ≤ treeMass w' T)
    (hw'zero : ∀ (p : ColorPair 3) (x : ListColoring H L) {T : Finset V},
      T ∈ activeTrees H L p x → (treeMass w' T = 0 ↔ T = {v}))
    (z : ListColoring H L → ℝ)
    (hz_sum : ∀ η : ListColoring (delGraph H v) (delList L v),
      ∑ c : {c // c ∈ availColors H L v η}, z (extendColoring H L v η c.1 c.2) = 0) :
    ∃ yZ : Mode H L → ℝ,
      (∀ ω, ∑ k : Mode H L, (if ¬ 0 < modeMinMass H L w' k then yZ k * modePsi H L k ω else 0) = z ω) ∧
      (∑ k : Mode H L, if ¬ 0 < modeMinMass H L w' k then yZ k ^ 2 else 0) =
        ∑ η : ListColoring (delGraph H v) (delList L v),
          (2 / ((availColors H L v η).card : ℝ)) *
            ∑ c : {c // c ∈ availColors H L v η}, z (extendColoring H L v η c.1 c.2) ^ 2 := by
  have hisPos_iff : ∀ (p : ColorPair 3) (O : {O // O ∈ cubes H L p})
      (I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty}),
      0 < modeMinMass H L w' ⟨p, O, I⟩ ↔
        ∀ h : {v} ∈ activeTrees H L p (modeRep H L p O), (⟨{v}, h⟩ : _) ∉ I.1 := by
    intro p O I; constructor
    · intro hpos hsing hmem
      have hle := Finset.inf'_le (fun T => treeMass w' T.1) hmem
      have h0 : treeMass w' {v} = 0 := by simp [treeMass, hw'v]
      have : modeMinMass H L w' ⟨p, O, I⟩ ≤ 0 := hle.trans h0.le; linarith
    · intro hno
      obtain ⟨T, hTI, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w' T.1)
      have hTne : T.1 ≠ {v} := fun heq => hno (heq ▸ T.2) (by convert hTI; exact heq.symm)
      have hpos : 0 < treeMass w' T.1 := by
        rcases lt_or_eq_of_le (hw'nn p (modeRep H L p O) T.2) with hlt | heq
        · exact hlt
        · exact absurd ((hw'zero p (modeRep H L p O) T.2).mp heq.symm) hTne
      change 0 < I.1.inf' I.2 (fun T => treeMass w' T.1); rw [hTm]; exact hpos
  let zPair : ColorPair 3 → ListColoring H L → ℝ := fun p ω =>
    let η := restrictColoring H L v ω
    if h1 : p.1.1 ∈ availColors H L v η then
      if h2 : p.1.2 ∈ availColors H L v η then
        if ω.val v = p.1.1 then
          (z (extendColoring H L v η p.1.1 h1) - z (extendColoring H L v η p.1.2 h2)) /
            ((availColors H L v η).card : ℝ)
        else if ω.val v = p.1.2 then
          -(z (extendColoring H L v η p.1.1 h1) - z (extendColoring H L v η p.1.2 h2)) /
            ((availColors H L v η).card : ℝ)
        else 0
      else 0
    else 0
  -- Helper for summing over `ColorPair 3` by pairing `c₀` with every `d ∈ Fin 3`!
  have hpair_bijection : ∀ (c₀ : Fin 3) (F : ColorPair 3 → ℝ),
      (∀ p : ColorPair 3, ¬ p.mem c₀ → F p = 0) →
      ∑ p : ColorPair 3, F p =
        ∑ d : Fin 3, if hne : d ≠ c₀ then
          if hlt : c₀ < d then F ⟨(c₀, d), hlt⟩
          else F ⟨(d, c₀), lt_of_le_of_ne (not_lt.mp hlt) hne⟩
        else 0 := by
    intro c₀ F hF0
    rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun p : ColorPair 3 => p.mem c₀)]
    have h0 : ∑ p ∈ Finset.univ.filter (fun p : ColorPair 3 => ¬ p.mem c₀), F p = 0 :=
      Finset.sum_eq_zero fun p hp => hF0 p (Finset.mem_filter.mp hp).2
    rw [h0, add_zero, ← Finset.sum_filter_add_sum_filter_not Finset.univ (fun d : Fin 3 => d ≠ c₀)]
    have h0' : ∑ d ∈ Finset.univ.filter (fun d : Fin 3 => ¬ d ≠ c₀),
        (if hne : d ≠ c₀ then
          if hlt : c₀ < d then F ⟨(c₀, d), hlt⟩
          else F ⟨(d, c₀), lt_of_le_of_ne (not_lt.mp hlt) hne⟩
        else 0) = 0 :=
      Finset.sum_eq_zero fun d hd => by simp [(Finset.mem_filter.mp hd).2]
    rw [h0', add_zero]
    symm
    refine Finset.sum_bij (fun d hd =>
      let hne : d ≠ c₀ := (Finset.mem_filter.mp hd).2
      if hlt : c₀ < d then ⟨(c₀, d), hlt⟩ else ⟨(d, c₀), lt_of_le_of_ne (not_lt.mp hlt) hne⟩)
      ?_ ?_ ?_ ?_
    · intro d hd
      have hne : d ≠ c₀ := (Finset.mem_filter.mp hd).2
      rw [Finset.mem_filter]; refine ⟨Finset.mem_univ _, ?_⟩
      split_ifs <;> [exact Or.inl rfl; exact Or.inr rfl]
    · intro d₁ hd₁ d₂ hd₂ heq
      have hne1 : d₁ ≠ c₀ := (Finset.mem_filter.mp hd₁).2
      have hne2 : d₂ ≠ c₀ := (Finset.mem_filter.mp hd₂).2
      split_ifs at heq with h1 h2 h2
      · exact congr_arg (fun p : ColorPair 3 => p.1.2) heq
      · exfalso; have := congr_arg (fun p : ColorPair 3 => p.1.1) heq; exact hne2 this.symm
      · exfalso; have := congr_arg (fun p : ColorPair 3 => p.1.1) heq; exact hne1 this
      · exact congr_arg (fun p : ColorPair 3 => p.1.1) heq
    · intro p hp
      have hmem : p.mem c₀ := (Finset.mem_filter.mp hp).2
      rcases hmem with h1 | h2
      · refine ⟨p.1.2, Finset.mem_filter.mpr ⟨Finset.mem_univ _, (h1 ▸ p.ne).symm⟩, ?_⟩
        have hlt : c₀ < p.1.2 := h1 ▸ p.2
        simp only [hlt, ↓reduceDIte]; apply Subtype.ext; exact Prod.ext h1 rfl
      · refine ⟨p.1.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, h2 ▸ p.ne⟩, ?_⟩
        have hgt : p.1.1 < c₀ := h2 ▸ p.2
        have hnot : ¬ c₀ < p.1.1 := not_lt.mpr hgt.le
        simp only [hnot, ↓reduceDIte]; apply Subtype.ext; exact Prod.ext rfl h2
    · intro d hd
      have hne : d ≠ c₀ := (Finset.mem_filter.mp hd).2
      split_ifs <;> rfl
  have hzPair_sum : ∀ ω, ∑ p : ColorPair 3, zPair p ω = z ω := by
    intro ω
    let η := restrictColoring H L v ω
    let c₀ := ω.val v
    have hc₀ : c₀ ∈ availColors H L v η := val_mem_availColors H L v ω
    have hcard_pos : ((availColors H L v η).card : ℝ) ≠ 0 :=
      Nat.cast_ne_zero.mpr (Finset.card_pos.mpr ⟨c₀, hc₀⟩).ne'
    rw [hpair_bijection c₀ (fun p => zPair p ω) (fun p hnot => by
      simp only [ColorPair.mem, not_or] at hnot
      simp [zPair, c₀, hnot.1, hnot.2])]
    have hterm : ∀ d : Fin 3,
        (if hne : d ≠ c₀ then
          if hlt : c₀ < d then zPair ⟨(c₀, d), hlt⟩ ω
          else zPair ⟨(d, c₀), lt_of_le_of_ne (not_lt.mp hlt) hne⟩ ω
        else 0) =
        if hd : d ∈ availColors H L v η then
          (z (extendColoring H L v η c₀ hc₀) - z (extendColoring H L v η d hd)) /
            ((availColors H L v η).card : ℝ)
        else 0 := by
      intro d
      by_cases hne : d = c₀
      · subst hne; simp [hc₀]
      · simp only [ne_eq, hne, not_false_eq_true, ↓reduceDIte]
        by_cases hlt : c₀ < d
        · simp only [hlt, ↓reduceDIte, zPair]
          by_cases hd : d ∈ availColors H L v η
          · simp [η, c₀, hc₀, hd]
          · simp [η, c₀, hc₀, hd]
        · simp only [hlt, ↓reduceDIte, zPair]
          by_cases hd : d ∈ availColors H L v η
          · have hne' : c₀ ≠ d := Ne.symm hne
            simp only [η, c₀, hc₀, hd, ↓reduceDIte, hne', ↓reduceIte]; ring
          · simp [η, hd]
    simp_rw [hterm]
    have hsum_A : (∑ d : Fin 3, if hd : d ∈ availColors H L v η then
          (z (extendColoring H L v η c₀ hc₀) - z (extendColoring H L v η d hd)) /
            ((availColors H L v η).card : ℝ) else 0) =
        (∑ d : {d // d ∈ availColors H L v η},
          (z (extendColoring H L v η c₀ hc₀) - z (extendColoring H L v η d.1 d.2))) /
          ((availColors H L v η).card : ℝ) := by
      rw [Finset.sum_div, ← Finset.sum_filter_add_sum_filter_not Finset.univ (fun d : Fin 3 => d ∈ availColors H L v η)]
      conv_lhs => arg 2; rw [Finset.sum_eq_zero (fun d hd => by simp [(Finset.mem_filter.mp hd).2])]
      rw [add_zero]
      refine Finset.sum_bij (fun d hd => (⟨d, (Finset.mem_filter.mp hd).2⟩ : {d // d ∈ availColors H L v η}))
        (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
        (fun d _ => ⟨d.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, d.2⟩, rfl⟩)
        (fun d hd => by simp [(Finset.mem_filter.mp hd).2])
    rw [hsum_A, Finset.sum_sub_distrib, hz_sum η, sub_zero, Finset.sum_const,
      Finset.card_univ, Fintype.card_coe, nsmul_eq_mul, mul_div_cancel_left₀ _ hcard_pos]
    exact congr_arg z (extend_restrict H L v ω)
  -- Per-cube odd Walsh expansion & Parseval for `zPair p`!
  let yZ : Mode H L → ℝ := fun k => ∑ ω, zPair k.1 ω * modePsi H L k ω
  have hcube_odd : ∀ (p : ColorPair 3) (O : {O // O ∈ cubes H L p}),
      (∀ ω ∈ O.1, (∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
          if ¬ 0 < modeMinMass H L w' ⟨p, O, I⟩ then yZ ⟨p, O, I⟩ * modePsi H L ⟨p, O, I⟩ ω else 0) =
        zPair p ω) ∧
      ((∑ I : {I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} // I.Nonempty},
          if ¬ 0 < modeMinMass H L w' ⟨p, O, I⟩ then yZ ⟨p, O, I⟩ ^ 2 else 0) =
        ∑ ω ∈ O.1, zPair p ω ^ 2) := by
    intro p O
    let x₀ := modeRep H L p O
    let ι_full := {T // T ∈ activeTrees H L p x₀}
    let ι_pos := {T // T ∈ posActiveTrees H L v p x₀}
    by_cases hsing : {v} ∈ activeTrees H L p x₀
    · let eOpt : Option ι_pos ≃ ι_full :=
        { toFun := Option.elim' ⟨{v}, hsing⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
          invFun := fun T => if h : T.1 = {v} then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
          left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
          right_inv := fun T => by
            by_cases h : T.1 = {v}
            · simp only [h, ↓reduceDIte]; apply Subtype.ext; exact h.symm
            · simp [h] }
      let hOpt : (Option ι_pos → Bool) → ℝ := fun b => zPair p (cubeMap H L p x₀ (b ∘ eOpt.symm))
      have hodd : ∀ b : ι_pos → Bool, hOpt (Option.elim' true b) = -hOpt (Option.elim' false b) := by
        intro b
        let ωT := cubeMap H L p x₀ ((Option.elim' true b) ∘ eOpt.symm)
        let ωF := cubeMap H L p x₀ ((Option.elim' false b) ∘ eOpt.symm)
        have hres : restrictColoring H L v ωT = restrictColoring H L v ωF := by
          apply ListColoring.ext; intro u; change ωT.val u.1 = ωF.val u.1
          by_cases hu : ∃ T ∈ activeTrees H L p x₀, u.1 ∈ T
          · obtain ⟨T, hT, huT⟩ := hu
            rw [cubeMap_val_mem H L p x₀ _ hT huT, cubeMap_val_mem H L p x₀ _ hT huT]
            have hTv : T ≠ {v} := fun heq => u.2 (Finset.mem_singleton.mp (heq ▸ huT))
            simp [eOpt, hTv]
          · push Not at hu
            rw [cubeMap_val_not_mem H L p x₀ _ hu, cubeMap_val_not_mem H L p x₀ _ hu]
        have hvT : ωT.val v = p.swap (x₀.val v) := by
          rw [cubeMap_val_mem H L p x₀ _ hsing (Finset.mem_singleton_self v)]; simp [eOpt]
        have hvF : ωF.val v = x₀.val v := by
          rw [cubeMap_val_mem H L p x₀ _ hsing (Finset.mem_singleton_self v)]; simp [eOpt]
        have hpm := ((singleton_v_active_iff H L v hv_full p x₀).mp hsing).1
        have h21 : p.1.2 ≠ p.1.1 := p.ne.symm
        change zPair p ωT = -zPair p ωF
        dsimp only [zPair]; rw [hres, hvT, hvF]
        rcases hpm with hx0 | hx0
        · rw [hx0, p.swap_fst]; simp only [h21, ↓reduceIte]; split_ifs <;> ring
        · rw [hx0, p.swap_snd]; simp only [h21, ↓reduceIte]; split_ifs <;> ring
      let eFin : Finset (Option ι_pos) ≃ Finset ι_full :=
        { toFun := fun I => I.map eOpt.toEmbedding
          invFun := fun J => J.map eOpt.symm.toEmbedding
          left_inv := fun I => by ext a; simp
          right_inv := fun J => by ext b; simp }
      let eFun : (Option ι_pos → Bool) ≃ (ι_full → Bool) :=
        { toFun := fun b => b ∘ eOpt.symm
          invFun := fun b => b ∘ eOpt
          left_inv := fun b => funext fun a => by simp
          right_inv := fun b => funext fun T => by simp }
      have hcard := Fintype.card_congr eOpt
      have hwn_eq : ∀ (I : Finset (Option ι_pos)) (b : Option ι_pos → Bool),
          BooleanCube.walshNorm I b = BooleanCube.walshNorm (eFin I) (eFun b) := by
        intro I b; unfold BooleanCube.walshNorm BooleanCube.walsh
        rw [hcard, show eFin I = I.map eOpt.toEmbedding from rfl, Finset.prod_map]; simp [eFun]
      constructor
      · intro ω hω
        let bω : Option ι_pos → Bool := ((modeCubeEquiv H L p O).symm ⟨ω, hω⟩) ∘ eOpt
        have hbω_val : hOpt bω = zPair p ω := by
          dsimp only [hOpt, bω]
          have : ((((modeCubeEquiv H L p O).symm ⟨ω, hω⟩) ∘ eOpt) ∘ eOpt.symm) =
              (modeCubeEquiv H L p O).symm ⟨ω, hω⟩ := by ext T; simp
          rw [this]
          exact congr_arg (zPair p) (congr_arg Subtype.val ((modeCubeEquiv H L p O).apply_symm_apply ⟨ω, hω⟩))
        rw [← hbω_val, BooleanCube.odd_walsh_expansion hOpt hodd bω, ← Finset.sum_filter, ← Finset.sum_filter]
        symm
        refine Finset.sum_bij (fun I hI => ⟨eFin I, ⟨eOpt none, Finset.mem_map_of_mem _ (Finset.mem_filter.mp hI).2⟩⟩)
          ?_ ?_ ?_ ?_
        · intro I hI; rw [Finset.mem_filter]
          exact ⟨Finset.mem_univ _, fun hpos =>
            (hisPos_iff p O _).mp hpos hsing (Finset.mem_map_of_mem _ (Finset.mem_filter.mp hI).2)⟩
        · intro _ _ _ _ h; exact eFin.injective (congr_arg Subtype.val h)
        · intro J hJ
          have hmem_v : (⟨{v}, hsing⟩ : ι_full) ∈ J.1 := by
            by_contra hnot; exact (Finset.mem_filter.mp hJ).2 ((hisPos_iff p O J).mpr (fun _ => hnot))
          refine ⟨eFin.symm J.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, Subtype.ext (eFin.apply_symm_apply J.1)⟩
          simp only [eFin, Equiv.coe_fn_symm_mk, Finset.mem_map, Function.Embedding.coeFn_mk]
          exact ⟨⟨{v}, hsing⟩, hmem_v, by simp [eOpt]⟩
        · intro I _
          dsimp only [yZ]
          rw [modePsi_dot H L (zPair p) p O]
          simp only [modePsi, hω, ↓reduceDIte]
          have hsum_eq : ∑ b : Option ι_pos → Bool, hOpt b * BooleanCube.walshNorm I b =
              ∑ b' : ι_full → Bool, zPair p (cubeMap H L p x₀ b') * BooleanCube.walshNorm (eFin I) b' :=
            Fintype.sum_equiv eFun _ _ fun b => by rw [hwn_eq I b]; rfl
          have hwn_bω : BooleanCube.walshNorm I bω =
              BooleanCube.walshNorm (eFin I) ((modeCubeEquiv H L p O).symm ⟨ω, hω⟩) := by
            rw [hwn_eq I bω]; congr 1; ext T; simp [eFun, bω]
          rw [hsum_eq, hwn_bω]
      · have hrhs_O : ∑ ω ∈ O.1, zPair p ω ^ 2 = ∑ b : Option ι_pos → Bool, hOpt b ^ 2 := by
          rw [cube_eq_modeRep H L p O, sum_cubeOf_eq_sum_bool]
          exact (Fintype.sum_equiv eFun _ _ (fun _ => rfl)).symm
        rw [hrhs_O, BooleanCube.odd_walsh_parseval hOpt hodd, ← Finset.sum_filter, ← Finset.sum_filter]
        symm
        refine Finset.sum_bij (fun I hI => ⟨eFin I, ⟨eOpt none, Finset.mem_map_of_mem _ (Finset.mem_filter.mp hI).2⟩⟩)
          ?_ ?_ ?_ ?_
        · intro I hI; rw [Finset.mem_filter]
          exact ⟨Finset.mem_univ _, fun hpos =>
            (hisPos_iff p O _).mp hpos hsing (Finset.mem_map_of_mem _ (Finset.mem_filter.mp hI).2)⟩
        · intro _ _ _ _ h; exact eFin.injective (congr_arg Subtype.val h)
        · intro J hJ
          have hmem_v : (⟨{v}, hsing⟩ : ι_full) ∈ J.1 := by
            by_contra hnot; exact (Finset.mem_filter.mp hJ).2 ((hisPos_iff p O J).mpr (fun _ => hnot))
          refine ⟨eFin.symm J.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, Subtype.ext (eFin.apply_symm_apply J.1)⟩
          simp only [eFin, Equiv.coe_fn_symm_mk, Finset.mem_map, Function.Embedding.coeFn_mk]
          exact ⟨⟨{v}, hsing⟩, hmem_v, by simp [eOpt]⟩
        · intro I _
          dsimp only [yZ]
          rw [modePsi_dot H L (zPair p) p O]
          congr 1
          exact Fintype.sum_equiv eFun _ _ fun b => by rw [hwn_eq I b]; rfl
    · have hz0 : ∀ ω ∈ O.1, zPair p ω = 0 := by
        intro ω hω
        have hnot_sing : {v} ∉ activeTrees H L p ω := by
          rw [cube_eq_modeRep H L p O] at hω
          rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hω).2]; exact hsing
        dsimp only [zPair]
        split_ifs with h1 h2 ha hb
        · exact (hnot_sing ((singleton_v_active_iff H L v hv_full p ω).mpr ⟨Or.inl ha, h1, h2⟩)).elim
        · exact (hnot_sing ((singleton_v_active_iff H L v hv_full p ω).mpr ⟨Or.inr hb, h1, h2⟩)).elim
        · rfl
        · rfl
        · rfl
      constructor
      · intro ω hω; rw [hz0 ω hω]
        apply Finset.sum_eq_zero; intro I _
        have hpos : 0 < modeMinMass H L w' ⟨p, O, I⟩ := (hisPos_iff p O I).mpr (fun h => (hsing h).elim)
        simp [hpos]
      · have hlhs : ∑ I : {I : Finset ι_full // I.Nonempty},
            (if ¬ 0 < modeMinMass H L w' ⟨p, O, I⟩ then yZ ⟨p, O, I⟩ ^ 2 else 0) = 0 := by
          apply Finset.sum_eq_zero; intro I _
          have hpos : 0 < modeMinMass H L w' ⟨p, O, I⟩ := (hisPos_iff p O I).mpr (fun h => (hsing h).elim)
          simp [hpos]
        have hrhs : ∑ ω ∈ O.1, zPair p ω ^ 2 = 0 :=
          Finset.sum_eq_zero fun ω hω => by rw [hz0 ω hω, zero_pow two_ne_zero]
        rw [hlhs, hrhs]
  refine ⟨yZ, ?_, ?_⟩
  · intro ω
    rw [← hzPair_sum ω, Fintype.sum_sigma]
    apply Finset.sum_congr rfl; intro p _
    rw [Fintype.sum_sigma]
    let O₀ : {O // O ∈ cubes H L p} := ⟨cubeOf H L p ω, Finset.mem_image_of_mem _ (Finset.mem_univ ω)⟩
    rw [Finset.sum_eq_single O₀]
    · exact (hcube_odd p O₀).1 ω (mem_cubeOf_self H L p ω)
    · intro O _ hOne
      apply Finset.sum_eq_zero; intro I _
      have hnot : ω ∉ O.1 := by
        intro hmem; apply hOne; apply Subtype.ext
        obtain ⟨x₁, _, hx₁⟩ := Finset.mem_image.mp O.2
        rw [← hx₁, ← cubeOf_eq_of_mem H L (hx₁ ▸ hmem)]
      simp [modePsi, hnot]
    · intro h; exact (h (Finset.mem_univ O₀)).elim
  · have hstep1 : (∑ k : Mode H L, if ¬ 0 < modeMinMass H L w' k then yZ k ^ 2 else 0) =
        ∑ p : ColorPair 3, ∑ ω : ListColoring H L, zPair p ω ^ 2 := by
      rw [Fintype.sum_sigma]
      apply Finset.sum_congr rfl; intro p _
      rw [Fintype.sum_sigma, sum_eq_sum_cubes H L p, ← Finset.sum_attach (cubes H L p)]
      refine Finset.sum_bij (fun O _ => O) (fun _ _ => Finset.mem_univ _)
        (fun _ _ _ _ h => h) (fun O _ => ⟨O, Finset.mem_attach _ _, rfl⟩) (fun O _ => (hcube_odd p O).2)
    rw [hstep1, Finset.sum_comm, sum_over_fibers H L v]
    apply Finset.sum_congr rfl; intro η _
    let A := availColors H L v η
    let zf : {c // c ∈ A} → ℝ := fun c => z (extendColoring H L v η c.1 c.2)
    have hzf_sum : ∑ c : {c // c ∈ A}, zf c = 0 := hz_sum η
    have hfiber_calc : ∑ c : {c // c ∈ A}, ∑ p : ColorPair 3,
        zPair p (extendColoring H L v η c.1 c.2) ^ 2 =
        (∑ a : {c // c ∈ A}, ∑ b : {c // c ∈ A}, (zf a - zf b) ^ 2) / ((A.card : ℝ) ^ 2) := by
      rw [Finset.sum_div]
      apply Finset.sum_congr rfl; intro a _
      rw [Finset.sum_div]
      rw [hpair_bijection a.1 (fun p => zPair p (extendColoring H L v η a.1 a.2) ^ 2) (fun p hnot => by
        simp only [ColorPair.mem, not_or] at hnot
        simp [zPair, hnot.1, hnot.2])]
      have hterm : ∀ d : Fin 3,
          (if hne : d ≠ a.1 then
            if hlt : a.1 < d then zPair ⟨(a.1, d), hlt⟩ (extendColoring H L v η a.1 a.2) ^ 2
            else zPair ⟨(d, a.1), lt_of_le_of_ne (not_lt.mp hlt) hne⟩ (extendColoring H L v η a.1 a.2) ^ 2
          else 0) =
          if hd : d ∈ A then (zf a - zf ⟨d, hd⟩) ^ 2 / (A.card : ℝ) ^ 2 else 0 := by
        intro d
        by_cases hne : d = a.1
        · subst hne; simp [a.2]
        · simp only [ne_eq, hne, not_false_eq_true, ↓reduceDIte]
          by_cases hlt : a.1 < d
          · simp only [hlt, ↓reduceDIte, zPair, restrict_extend, extendColoring_self]
            by_cases hd : d ∈ A
            · simp [A, zf, a.2, hd, div_pow]
            · simp [A, a.2, hd]
          · simp only [hlt, ↓reduceDIte, zPair, restrict_extend, extendColoring_self]
            by_cases hd : d ∈ A
            · have hne' : a.1 ≠ d := Ne.symm hne
              simp only [A, zf, a.2, hd, ↓reduceDIte, hne', ↓reduceIte]; ring
            · simp [A, hd]
      simp_rw [hterm]
      rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun d : Fin 3 => d ∈ A)]
      conv_lhs => arg 2; rw [Finset.sum_eq_zero (fun d hd => by simp [(Finset.mem_filter.mp hd).2])]
      rw [add_zero]
      refine Finset.sum_bij (fun d hd => (⟨d, (Finset.mem_filter.mp hd).2⟩ : {c // c ∈ A}))
        (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
        (fun d _ => ⟨d.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, d.2⟩, rfl⟩)
        (fun d hd => by simp [(Finset.mem_filter.mp hd).2])
    rw [hfiber_calc]
    have hdiff_id : ∑ a : {c // c ∈ A}, ∑ b : {c // c ∈ A}, (zf a - zf b) ^ 2 =
        2 * (A.card : ℝ) * ∑ a : {c // c ∈ A}, zf a ^ 2 := by
      have h1 : ∀ a : {c // c ∈ A}, ∑ b : {c // c ∈ A}, (zf a - zf b) ^ 2 =
          (A.card : ℝ) * zf a ^ 2 + ∑ b : {c // c ∈ A}, zf b ^ 2 := by
        intro a
        have : ∀ b, (zf a - zf b) ^ 2 = zf a ^ 2 - 2 * zf a * zf b + zf b ^ 2 := fun b => by ring
        simp_rw [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
          hzf_sum, mul_zero, sub_zero, Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul]
      simp_rw [h1, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ,
        Fintype.card_coe, nsmul_eq_mul]; ring
    rw [hdiff_id]
    by_cases hA0 : A.card = 0
    · change 2 * (A.card : ℝ) * (∑ a : {c // c ∈ A}, zf a ^ 2) / (A.card : ℝ) ^ 2 =
        (2 / (A.card : ℝ)) * ∑ c : {c // c ∈ A}, zf c ^ 2
      simp [hA0]
    · have hAne : (A.card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hA0
      change 2 * (A.card : ℝ) * (∑ a : {c // c ∈ A}, zf a ^ 2) / (A.card : ℝ) ^ 2 =
        (2 / (A.card : ℝ)) * ∑ c : {c // c ∈ A}, zf c ^ 2
      field_simp

/-- Main theorem of Section 5.3 (equation 5.4, `forest:fibers`). -/
theorem forest_fibers_bound (H : MultiGraph V) (L : V → Finset (Fin 3))
    (hno2 : ∀ u, (L u).card ≠ 2)
    (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
    (v : V) (hv_full : (L v).card = 3) (hv_sp : 0 < spare H L v)
    (hv_min : ∀ u, (L u).card = 3 → 0 < spare H L u →
      w v / (spare H L v : ℝ) ≤ w u / (spare H L u : ℝ))
    (f : ListColoring H L → ℝ) :
    let t := w v / (spare H L v : ℝ)
    let w' : V → ℝ := fun u => if (L u).card = 3 then w u - t * (spare H L u : ℝ) else w u
    ∃ (f₀ : ListColoring H L → ℝ),
      (∀ x y, restrictColoring H L v x = restrictColoring H L v y → f₀ x = f₀ y) ∧
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2 := by
  intro t w'
  have hv_full_eq : L v = Finset.univ := Finset.eq_univ_of_card (L v) (by simpa using hv_full)
  have htpos : 0 < t := div_pos (hwpos v) (Int.cast_pos.mpr hv_sp)
  obtain ⟨hw'v, _, _, hmass_w', hw'nn, hw'zero, hw'inj⟩ :=
    deformed_mass_props H L hno2 w hwpos hwli v hv_full hv_sp hv_min
  let modeA := modeMinMass H L w
  let modeA' := modeMinMass H L w'
  have hmodeA_pos : ∀ k : Mode H L, 0 < modeA k := by
    rintro ⟨p, O, I⟩
    obtain ⟨T, _, hT⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w T.1)
    change 0 < I.1.inf' I.2 (fun T => treeMass w T.1); rw [hT]
    obtain ⟨u, hu⟩ := activeTrees_nonempty H L T.2
    exact Finset.sum_pos (fun i _ => hwpos i) ⟨u, hu⟩
  have hmodeA'_nn : ∀ k : Mode H L, 0 ≤ modeA' k := by
    rintro ⟨p, O, I⟩
    obtain ⟨T, _, hT⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w' T.1)
    change 0 ≤ I.1.inf' I.2 (fun T => treeMass w' T.1); rw [hT]
    exact hw'nn p (modeRep H L p O) T.2
  have hC_ex : ∀ k : Mode H L, ∃ T ∈ k.2.2.1, treeMass w T.1 = modeA k := fun ⟨_, _, I⟩ =>
    let ⟨T, hTI, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w T.1)
    ⟨T, hTI, hTm.symm⟩
  have hC'_ex : ∀ k : Mode H L, ∃ T ∈ k.2.2.1, treeMass w' T.1 = modeA' k := fun ⟨_, _, I⟩ =>
    let ⟨T, hTI, hTm⟩ := Finset.exists_mem_eq_inf' I.2 (fun T => treeMass w' T.1)
    ⟨T, hTI, hTm.symm⟩
  let modeC : Mode H L → Finset V := fun k => (hC_ex k).choose.1
  let modeC' : Mode H L → Finset V := fun k => (hC'_ex k).choose.1
  let xInit : Mode H L → ℝ := fun k => (∑ ω, f ω * modePsi H L k ω) / modeA k
  have hBxInit : ∀ ω, ∑ k : Mode H L, xInit k * modePsi H L k ω = forestOp H L w f ω := by
    intro ω; unfold forestOp; rw [Fintype.sum_sigma]
    apply Finset.sum_congr rfl; intro p _; rw [Fintype.sum_sigma]
    let O₀ : {O // O ∈ cubes H L p} := ⟨cubeOf H L p ω, Finset.mem_image_of_mem _ (Finset.mem_univ ω)⟩
    rw [Finset.sum_eq_single O₀]
    · have hωO : ω ∈ O₀.1 := mem_cubeOf_self H L p ω
      let bω := (modeCubeEquiv H L p O₀).symm ⟨ω, hωO⟩
      have hω_eq : ω = cubeMap H L p (modeRep H L p O₀) bω :=
        congr_arg Subtype.val ((modeCubeEquiv H L p O₀).apply_symm_apply ⟨ω, hωO⟩).symm
      conv_rhs => rw [hω_eq, pairOp_cubeMap]
      unfold BooleanCube.cubeOp
      rw [sum_dite_nonempty]
      apply Finset.sum_congr rfl; intro I _
      dsimp only [xInit, modeA, modeMinMass]
      rw [modePsi_dot H L f p O₀ I]; simp only [modePsi, hωO, ↓reduceDIte]; rfl
    · intro O _ hOne; apply Finset.sum_eq_zero; intro I _
      have hnot : ω ∉ O.1 := by
        intro hmem; apply hOne; apply Subtype.ext
        obtain ⟨x₁, _, hx₁⟩ := Finset.mem_image.mp O.2
        rw [← hx₁, ← cubeOf_eq_of_mem H L (hx₁ ▸ hmem)]
      simp [modePsi, hnot]
    · intro h; exact (h (Finset.mem_univ O₀)).elim
  have hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂ :=
    fun _ _ h => treeMass_injective_of_linearIndependent hwli h
  have hphi_eq_modes : phi H L w f = ∑ k : Mode H L, (treeSpare H L (modeC k) : ℝ) * xInit k ^ 2 := by
    unfold phi pairPhi; rw [Fintype.sum_sigma]
    apply Finset.sum_congr rfl; intro p _
    rw [pairWeightedSum_eq_sum_cubes, Fintype.sum_sigma, ← Finset.sum_attach (cubes H L p)]
    refine Finset.sum_bij (fun O _ => O) (fun _ _ => Finset.mem_univ _)
      (fun _ _ _ _ h => h) (fun O _ => ⟨O, Finset.mem_attach _ _, rfl⟩) (fun O _ => ?_)
    have hne := cube_nonempty H L p O
    have hrep_eq : (if h : O.1.Nonempty then
        cubeWeightedCurrent H L w p (fun T => (treeSpare H L T : ℝ)) f h.choose else 0) =
        cubeWeightedCurrent H L w p (fun T => (treeSpare H L T : ℝ)) f (modeRep H L p O) := by
      unfold modeRep; split_ifs; rfl
    rw [hrep_eq]
    unfold cubeWeightedCurrent BooleanCube.cubeCurrent; simp_rw [Finset.mul_sum]; rw [Finset.sum_comm]
    rw [← Finset.sum_filter_add_sum_filter_not Finset.univ
      (fun I : Finset {T // T ∈ activeTrees H L p (modeRep H L p O)} => I.Nonempty)]
    conv_lhs =>
      arg 2
      rw [Finset.sum_eq_zero (fun I hI =>
        Finset.sum_eq_zero fun T _ => by simp [(Finset.mem_filter.mp hI).2])]
    rw [add_zero]
    refine Finset.sum_bij (fun I hI => (⟨I, (Finset.mem_filter.mp hI).2⟩ : {I // I.Nonempty}))
      (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun I _ => ⟨I.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, I.2⟩, rfl⟩) (fun I hI => ?_)
    have hIne : I.Nonempty := (Finset.mem_filter.mp hI).2
    let k : Mode H L := ⟨p, O, ⟨I, hIne⟩⟩
    let T₀ := (hC_ex k).choose
    have hT₀I : T₀ ∈ I := (hC_ex k).choose_spec.1
    have hT₀w : treeMass w T₀.1 = I.inf' hIne (fun T => treeMass w T.1) := (hC_ex k).choose_spec.2
    rw [Finset.sum_eq_single T₀]
    · simp only [hIne, ↓reduceDIte, hT₀I, hT₀w, and_self, ↓reduceIte]
      dsimp only [xInit, modeC, modeA, modeMinMass]
      rw [modePsi_dot H L f p O ⟨I, hIne⟩]; rfl
    · intro T _ hTne; simp only [hIne, ↓reduceDIte]
      have hnot : ¬ (T ∈ I ∧ treeMass w T.1 = I.inf' hIne (fun T => treeMass w T.1)) := by
        rintro ⟨_, heq⟩
        exact hTne (treeMass_injective_on_activeTrees H L hw_inj p (modeRep H L p O) (heq.trans hT₀w.symm))
      simp [hnot]
    · intro h; exact (h (Finset.mem_univ T₀)).elim
  obtain ⟨y, f₀, hBy, hf₀_opt, hy_le⟩ :=
    BooleanCube.min_weighted_sq_exists (modePsi H L) xInit modeA' hmodeA'_nn
  have hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂ :=
    fiber_constant_of_ortho_zero_modes H L v hv_full_eq w' hw'v hw'nn f₀
      (fun k hk0 => by rw [← hf₀_opt k, show modeA' k = 0 from hk0, zero_mul])
  have hC'_spec : ∀ k : Mode H L, ∃ h : modeC' k ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1),
      ⟨modeC' k, h⟩ ∈ k.2.2.1 ∧ treeMass w' (modeC' k) = modeMinMass H L w' k := fun k =>
    ⟨(hC'_ex k).choose.2, (hC'_ex k).choose_spec.1, (hC'_ex k).choose_spec.2⟩
  let g₀ : ListColoring H L → ℝ := fun ω => ∑ k : Mode H L, if 0 < modeA' k then y k * modePsi H L k ω else 0
  let Psi : ℝ := ∑ k : Mode H L, if 0 < modeA' k then (treeSpare H L (modeC' k) : ℝ) * y k ^ 2 else 0
  have hg₀_eq : ∀ ω, g₀ ω = forestOpPos H L w' v f₀ ω := by
    intro ω; dsimp only [g₀]; unfold forestOpPos; rw [Fintype.sum_sigma]
    apply Finset.sum_congr rfl; intro p _; rw [Fintype.sum_sigma]
    let O₀ : {O // O ∈ cubes H L p} := ⟨cubeOf H L p ω, Finset.mem_image_of_mem _ (Finset.mem_univ ω)⟩
    rw [Finset.sum_eq_single O₀]
    · exact (pos_modes_match_cube H L v w' hw'v hw'nn hw'zero hw'inj f₀ hf₀_fiber y hf₀_opt p O₀ modeC' hC'_spec).1
        ω (mem_cubeOf_self H L p ω)
    · intro O _ hOne; apply Finset.sum_eq_zero; intro I _
      have hnot : ω ∉ O.1 := by
        intro hmem; apply hOne; apply Subtype.ext
        obtain ⟨x₁, _, hx₁⟩ := Finset.mem_image.mp O.2; rw [← hx₁, ← cubeOf_eq_of_mem H L (hx₁ ▸ hmem)]
      simp [modePsi, hnot]
    · intro h; exact (h (Finset.mem_univ O₀)).elim
  have hPsi_eq : Psi = phiPos H L w' v f₀ := by
    dsimp only [Psi]; unfold phiPos pairPhiPos; rw [Fintype.sum_sigma]
    apply Finset.sum_congr rfl; intro p _
    rw [Fintype.sum_sigma, sum_eq_sum_cubes H L p, ← Finset.sum_attach (cubes H L p)]
    refine Finset.sum_bij (fun O _ => O) (fun _ _ => Finset.mem_univ _)
      (fun _ _ _ _ h => h) (fun O _ => ⟨O, Finset.mem_attach _ _, rfl⟩) (fun O _ =>
        (pos_modes_match_cube H L v w' hw'v hw'nn hw'zero hw'inj f₀ hf₀_fiber y hf₀_opt p O modeC' hC'_spec).2)
  let z : ListColoring H L → ℝ := fun ω => forestOp H L w f ω - g₀ ω
  have hz_zero_modes : ∀ ω, z ω = ∑ k : Mode H L, if ¬ 0 < modeA' k then y k * modePsi H L k ω else 0 := by
    intro ω; dsimp only [z, g₀]; rw [← hBxInit ω, ← hBy ω, ← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl; intro k _; split_ifs <;> ring
  have hz_fiber_sum : ∀ η : ListColoring (delGraph H v) (delList L v),
      ∑ c : {c // c ∈ availColors H L v η}, z (extendColoring H L v η c.1 c.2) = 0 := by
    intro η; simp_rw [hz_zero_modes]; rw [Finset.sum_comm]
    apply Finset.sum_eq_zero; intro k _
    by_cases hp : 0 < modeA' k
    · simp [hp]
    · simp only [hp, not_false_eq_true, ↓reduceIte, ← Finset.mul_sum,
        zero_mode_fiber_sum H L v hv_full_eq w' hw'nn hw'zero k hp η, mul_zero]
  obtain ⟨yZ, hyZ_rep, hyZ_sq⟩ := zero_modes_fiber_opt H L v hv_full_eq w' hw'v hw'nn hw'zero z hz_fiber_sum
  let yOpt : Mode H L → ℝ := fun k => if 0 < modeA' k then y k else yZ k
  have hByOpt : ∀ ω, ∑ k : Mode H L, yOpt k * modePsi H L k ω = forestOp H L w f ω := by
    intro ω
    have hsplit : ∑ k : Mode H L, yOpt k * modePsi H L k ω =
        g₀ ω + ∑ k : Mode H L, if ¬ 0 < modeA' k then yZ k * modePsi H L k ω else 0 := by
      dsimp only [g₀, yOpt]; rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro k _; split_ifs <;> ring
    rw [hsplit, hyZ_rep ω]; dsimp only [z]; ring
  -- Two-line slope inequality!
  have hline0 : ∑ k : Mode H L, modeA k * xInit k ^ 2 ≤ ∑ k : Mode H L, modeA k * yOpt k ^ 2 := by
    have hdiff : ∑ k : Mode H L, modeA k * yOpt k ^ 2 - ∑ k : Mode H L, modeA k * xInit k ^ 2 =
        ∑ k : Mode H L, modeA k * (yOpt k - xInit k) ^ 2 := by
      have hcross : ∑ k : Mode H L, (modeA k * xInit k) * (yOpt k - xInit k) = 0 := by
        have hax : ∀ k : Mode H L, modeA k * xInit k = ∑ ω, f ω * modePsi H L k ω :=
          fun k => mul_div_cancel₀ _ (hmodeA_pos k).ne'
        simp_rw [hax, Finset.sum_mul]; rw [Finset.sum_comm]
        apply Finset.sum_eq_zero; intro ω _
        have : ∑ k : Mode H L, f ω * modePsi H L k ω * (yOpt k - xInit k) =
            f ω * (∑ k : Mode H L, yOpt k * modePsi H L k ω - ∑ k : Mode H L, xInit k * modePsi H L k ω) := by
          rw [← Finset.sum_sub_distrib, Finset.mul_sum]
          apply Finset.sum_congr rfl; intro k _; ring
        rw [this, hByOpt ω, hBxInit ω, sub_self, mul_zero]
      have hexp : ∀ k : Mode H L, modeA k * yOpt k ^ 2 - modeA k * xInit k ^ 2 =
          modeA k * (yOpt k - xInit k) ^ 2 + 2 * ((modeA k * xInit k) * (yOpt k - xInit k)) :=
        fun k => by ring
      rw [← Finset.sum_sub_distrib, Finset.sum_congr rfl (fun k _ => hexp k),
        Finset.sum_add_distrib, ← Finset.mul_sum, hcross, mul_zero, add_zero]
    have hnn : 0 ≤ ∑ k : Mode H L, modeA k * (yOpt k - xInit k) ^ 2 :=
      Finset.sum_nonneg fun k _ => mul_nonneg (hmodeA_pos k).le (sq_nonneg _)
    linarith
  have hlinet : ∑ k : Mode H L, modeA' k * yOpt k ^ 2 ≤ ∑ k : Mode H L, modeA' k * xInit k ^ 2 := by
    have heq : ∑ k : Mode H L, modeA' k * yOpt k ^ 2 = ∑ k : Mode H L, modeA' k * y k ^ 2 := by
      apply Finset.sum_congr rfl; intro k _
      by_cases hp : 0 < modeA' k
      · simp [yOpt, hp]
      · have h0 : modeA' k = 0 := le_antisymm (not_lt.mp hp) (hmodeA'_nn k); simp [h0]
    rw [heq]; exact hy_le
  have hL1_t : ∑ k : Mode H L, modeA' k * xInit k ^ 2 ≤
      ∑ k : Mode H L, (modeA k - t * (treeSpare H L (modeC k) : ℝ)) * xInit k ^ 2 := by
    apply Finset.sum_le_sum; intro k _
    apply mul_le_mul_of_nonneg_right _ (sq_nonneg _)
    have hle : modeA' k ≤ treeMass w' (modeC k) :=
      Finset.inf'_le (fun T : {T // T ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1)} => treeMass w' T.1)
        (hC_ex k).choose_spec.1
    rw [hmass_w' k.1 (modeRep H L k.1 k.2.1) (hC_ex k).choose.2, (hC_ex k).choose_spec.2] at hle
    exact hle
  have hL2_0 : ∑ k : Mode H L, modeA k * yOpt k ^ 2 ≤
      ∑ k : Mode H L, (modeA' k + t * (treeSpare H L (modeC' k) : ℝ)) * yOpt k ^ 2 := by
    apply Finset.sum_le_sum; intro k _
    apply mul_le_mul_of_nonneg_right _ (sq_nonneg _)
    have hle : modeA k ≤ treeMass w (modeC' k) :=
      Finset.inf'_le (fun T : {T // T ∈ activeTrees H L k.1 (modeRep H L k.1 k.2.1)} => treeMass w T.1)
        (hC'_ex k).choose_spec.1
    have hm := hmass_w' k.1 (modeRep H L k.1 k.2.1) (hC'_ex k).choose.2
    rw [(hC'_ex k).choose_spec.2] at hm; linarith
  have hslope : t * ∑ k : Mode H L, (treeSpare H L (modeC k) : ℝ) * xInit k ^ 2 ≤
      t * ∑ k : Mode H L, (treeSpare H L (modeC' k) : ℝ) * yOpt k ^ 2 := by
    have h1 : ∑ k : Mode H L, (modeA k - t * (treeSpare H L (modeC k) : ℝ)) * xInit k ^ 2 =
        ∑ k : Mode H L, modeA k * xInit k ^ 2 -
          t * ∑ k : Mode H L, (treeSpare H L (modeC k) : ℝ) * xInit k ^ 2 := by
      simp_rw [sub_mul, Finset.sum_sub_distrib, mul_assoc, ← Finset.mul_sum]
    have h2 : ∑ k : Mode H L, (modeA' k + t * (treeSpare H L (modeC' k) : ℝ)) * yOpt k ^ 2 =
        ∑ k : Mode H L, modeA' k * yOpt k ^ 2 +
          t * ∑ k : Mode H L, (treeSpare H L (modeC' k) : ℝ) * yOpt k ^ 2 := by
      simp_rw [add_mul, Finset.sum_add_distrib, mul_assoc, ← Finset.mul_sum]
    linarith
  have hphi_le : phi H L w f ≤ ∑ k : Mode H L, (treeSpare H L (modeC' k) : ℝ) * yOpt k ^ 2 := by
    rw [hphi_eq_modes]; exact le_of_mul_le_mul_left hslope htpos
  have hrhs_split : ∑ k : Mode H L, (treeSpare H L (modeC' k) : ℝ) * yOpt k ^ 2 =
      Psi + (spare H L v : ℝ) * ∑ k : Mode H L, if ¬ 0 < modeA' k then yZ k ^ 2 else 0 := by
    dsimp only [Psi]
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro k _
    by_cases hp : 0 < modeA' k
    · simp [yOpt, hp]
    · have ha'0 : modeA' k = 0 := le_antisymm (not_lt.mp hp) (hmodeA'_nn k)
      have hC'v : modeC' k = {v} :=
        (hw'zero k.1 (modeRep H L k.1 k.2.1) (hC'_ex k).choose.2).mp
          ((hC'_ex k).choose_spec.2.trans ha'0)
      simp only [hp, not_false_eq_true, ↓reduceIte, zero_add, hC'v, treeSpare, Finset.sum_singleton, yOpt]
  refine ⟨f₀, hf₀_fiber, ?_, ?_⟩
  · intro η; simpa only [← hg₀_eq] using hz_fiber_sum η
  · rw [hrhs_split, hPsi_eq, hyZ_sq, Finset.mul_sum] at hphi_le
    refine hphi_le.trans (le_of_eq ?_)
    congr 1; apply Finset.sum_congr rfl; intro η _
    simp only [← hg₀_eq]; ring

end DeletionAndFibers

end ForestCurvature3
end Mod_ForestCurvature3A

section Mod_ForestCurvature3B1

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature3

/-! ### 1. Connected component edge-sum lower bound -/

/-- In any simple graph `G`, a nonempty vertex subset `S` connected inside `S` satisfies
`2 * (S.card - 1) ≤ ∑ u ∈ S, ∑ v ∈ S, if G.Adj u v then 1 else 0`. -/
lemma simpleGraph_connected_edgeSum_ge {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) (S : Finset V) (hSne : S.Nonempty)
    (hconn : ∀ u ∈ S, ∀ v ∈ S, ∃ w : G.Walk u v, ∀ z ∈ w.support, z ∈ S) :
    2 * (S.card - 1) ≤ ∑ u ∈ S, ∑ v ∈ S, if G.Adj u v then 1 else 0 := by
  let P : Finset V → Prop := fun R =>
    R ⊆ S ∧ R.Nonempty ∧ 2 * (R.card - 1) ≤ ∑ u ∈ R, ∑ v ∈ R, if G.Adj u v then 1 else 0
  let valid : Finset (Finset V) := Finset.univ.filter P
  obtain ⟨a₀, ha₀⟩ := hSne
  have ha₀_mem : ({a₀} : Finset V) ∈ valid := by
    rw [Finset.mem_filter]
    refine ⟨Finset.mem_univ _, Finset.singleton_subset_iff.mpr ha₀, Finset.singleton_nonempty a₀, ?_⟩
    simp
  obtain ⟨R, hRmem, hRmax⟩ := Finset.exists_max_image valid Finset.card ⟨{a₀}, ha₀_mem⟩
  have hRP : P R := (Finset.mem_filter.mp hRmem).2
  rcases hRP with ⟨hRsub, ⟨r₀, hr₀⟩, hRbound⟩
  have hReq : R = S := by
    by_contra hne
    have hssub : R ⊂ S := ssubset_iff_subset_ne.mpr ⟨hRsub, hne⟩
    obtain ⟨b₀, hb₀S, hb₀R⟩ := Finset.exists_of_ssubset hssub
    obtain ⟨w, hwS⟩ := hconn r₀ (hRsub hr₀) b₀ hb₀S
    -- Find an edge `(x, y)` along `w` crossing from `R` to `S \ R`.
    have hcross : ∀ {u v : V} (wk : G.Walk u v),
        u ∈ R → v ∉ R → (∀ z ∈ wk.support, z ∈ S) →
        ∃ x ∈ R, ∃ y ∈ S, y ∉ R ∧ G.Adj x y := by
      intro u v wk
      induction wk with
      | nil => intro hu hv _; exact (hv hu).elim
      | @cons u m v hadj wk' ih =>
        intro hu hv hsupp
        by_cases hm : m ∈ R
        · exact ih hm hv (fun z hz => hsupp z (List.mem_cons_of_mem _ hz))
        · exact ⟨u, hu, m, hsupp m (by simp), hm, hadj⟩
    obtain ⟨x, hxR, y, hyS, hyR, hxy⟩ := hcross w hr₀ hb₀R hwS
    let R' := insert y R
    have hR'sub : R' ⊆ S := Finset.insert_subset hyS hRsub
    have hR'card : R'.card = R.card + 1 := Finset.card_insert_of_notMem hyR
    have hR'edge : (∑ u ∈ R, ∑ v ∈ R, if G.Adj u v then 1 else 0) + 2 ≤
        ∑ u ∈ R', ∑ v ∈ R', if G.Adj u v then 1 else 0 := by
      dsimp only [R']
      rw [Finset.sum_insert hyR]
      simp_rw [Finset.sum_insert hyR]
      rw [Finset.sum_add_distrib]
      have hyy : (if G.Adj y y then 1 else 0) = 0 := by simp
      have h1 : 1 ≤ ∑ v ∈ R, if G.Adj y v then 1 else 0 :=
        calc 1 = if G.Adj y x then 1 else 0 := by simp [hxy.symm]
          _ ≤ ∑ v ∈ R, if G.Adj y v then 1 else 0 :=
            Finset.single_le_sum (f := fun v => if G.Adj y v then 1 else 0) (fun _ _ => by positivity) hxR
      have h2 : 1 ≤ ∑ u ∈ R, if G.Adj u y then 1 else 0 :=
        calc 1 = if G.Adj x y then 1 else 0 := by simp [hxy]
          _ ≤ ∑ u ∈ R, if G.Adj u y then 1 else 0 :=
            Finset.single_le_sum (f := fun u => if G.Adj u y then 1 else 0) (fun _ _ => by positivity) hxR
      omega
    have hR'mem : R' ∈ valid := by
      rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, hR'sub, Finset.insert_nonempty y R, ?_⟩
      have hRpos : 1 ≤ R.card := Finset.card_pos.mpr ⟨r₀, hr₀⟩
      omega
    have hle := hRmax R' hR'mem
    omega
  rw [← hReq]
  exact hRbound

/-- Every `p`-component `compOf H L p x u` satisfies `2 * (card - 1) ≤ H.edgeSum`. -/
lemma compOf_edgeSum_ge {V : Type*} [Fintype V] [DecidableEq V] {q : ℕ}
    (H : MultiGraph V) (L : V → Finset (Fin q)) (p : ColorPair q)
    (x : ListColoring H L) (u : V) :
    2 * ((compOf H L p x u).card - 1) ≤ H.edgeSum (compOf H L p x u) := by
  let S := compOf H L p x u
  have hSne : S.Nonempty := ⟨u, mem_compOf_self H L p x u⟩
  have hconn : ∀ a ∈ S, ∀ b ∈ S,
      ∃ w : (pairGraph H L p x).Walk a b, ∀ z ∈ w.support, z ∈ S := by
    intro a ha b hb
    have hra : (pairGraph H L p x).Reachable u a := (Finset.mem_filter.mp ha).2
    have hrb : (pairGraph H L p x).Reachable u b := (Finset.mem_filter.mp hb).2
    obtain ⟨w⟩ := hra.symm.trans hrb
    refine ⟨w, fun z hz => ?_⟩
    dsimp only [S, compOf]; rw [Finset.mem_filter]
    exact ⟨Finset.mem_univ z, hra.trans ⟨w.takeUntil z hz⟩⟩
  have h1 := simpleGraph_connected_edgeSum_ge (pairGraph H L p x) S hSne hconn
  refine h1.trans ?_
  unfold MultiGraph.edgeSum
  apply Finset.sum_le_sum; intro a _
  apply Finset.sum_le_sum; intro b _
  split_ifs with h
  · exact Nat.succ_le_of_lt h.1
  · exact Nat.zero_le _

/-! ### 2. `Fin 3` color-pair helpers and degree `≤ 2` classification -/

/-- The unique color in `Fin 3` not belonging to `p : ColorPair 3`. -/
def thirdColor (p : ColorPair 3) : Fin 3 :=
  if p.1.1 = 0 then (if p.1.2 = 1 then 2 else 1) else 0

lemma thirdColor_not_mem (p : ColorPair 3) : ¬ p.mem (thirdColor p) := by
  rcases p with ⟨⟨a, b⟩, hab⟩
  fin_cases a <;> fin_cases b <;> dsimp at hab <;> simp_all [thirdColor, ColorPair.mem] <;> omega

lemma eq_thirdColor_of_not_mem (p : ColorPair 3) {c : Fin 3} (hc : ¬ p.mem c) :
    c = thirdColor p := by
  rcases p with ⟨⟨a, b⟩, hab⟩
  fin_cases a <;> fin_cases b <;> fin_cases c <;> dsimp at hab <;> simp_all [thirdColor, ColorPair.mem] <;> omega

lemma mem_pair_of_ne_third (p : ColorPair 3) {c : Fin 3} (hc : c ≠ thirdColor p) :
    p.mem c := by
  by_contra hnot
  exact hc (eq_thirdColor_of_not_mem p hnot)

lemma eq_of_not_mem_pair (p : ColorPair 3) {a b : Fin 3} (ha : ¬ p.mem a) (hb : ¬ p.mem b) :
    a = b :=
  (eq_thirdColor_of_not_mem p ha).trans (eq_thirdColor_of_not_mem p hb).symm

/-- Construct the unique `ColorPair 3` containing two distinct colors `a ≠ b`. -/
def pairOfNe {a b : Fin 3} (h : a ≠ b) : ColorPair 3 :=
  if hlt : a < b then ⟨(a, b), hlt⟩ else ⟨(b, a), lt_of_le_of_ne (not_lt.mp hlt) h.symm⟩

lemma pairOfNe_mem_left {a b : Fin 3} (h : a ≠ b) : (pairOfNe h).mem a := by
  unfold pairOfNe; split_ifs <;> [exact Or.inl rfl; exact Or.inr rfl]

lemma pairOfNe_mem_right {a b : Fin 3} (h : a ≠ b) : (pairOfNe h).mem b := by
  unfold pairOfNe; split_ifs <;> [exact Or.inr rfl; exact Or.inl rfl]

lemma pairOfNe_swap_left {a b : Fin 3} (h : a ≠ b) : (pairOfNe h).swap a = b := by
  unfold pairOfNe; split_ifs with hlt
  · exact ColorPair.swap_fst ⟨(a, b), hlt⟩
  · exact ColorPair.swap_snd ⟨(b, a), lt_of_le_of_ne (not_lt.mp hlt) h.symm⟩

lemma pairOfNe_swap_right {a b : Fin 3} (h : a ≠ b) : (pairOfNe h).swap b = a := by
  unfold pairOfNe; split_ifs with hlt
  · exact ColorPair.swap_snd ⟨(a, b), hlt⟩
  · exact ColorPair.swap_fst ⟨(b, a), lt_of_le_of_ne (not_lt.mp hlt) h.symm⟩

lemma eq_pairOfNe_of_mem {p : ColorPair 3} {a b : Fin 3} (h : a ≠ b)
    (ha : p.mem a) (hb : p.mem b) : p = pairOfNe h := by
  rcases p with ⟨⟨c, d⟩, hcd⟩
  fin_cases c <;> fin_cases d <;> fin_cases a <;> fin_cases b <;>
    dsimp at hcd h ha hb <;> simp_all [pairOfNe, ColorPair.mem] <;> omega

lemma sum_colorPair3_split (a : Fin 3) (F : ColorPair 3 → ℝ)
    (hF0 : ∀ p : ColorPair 3, ¬ p.mem a → F p = 0) :
    ∑ p : ColorPair 3, F p =
      ∑ c : {c : Fin 3 // c ∈ Finset.univ.erase a},
        F (pairOfNe (Finset.mem_erase.mp c.2).1.symm) := by
  have h1 : ∀ p : ColorPair 3, p.mem a → ∃ c : {c : Fin 3 // c ∈ Finset.univ.erase a},
      p = pairOfNe (Finset.mem_erase.mp c.2).1.symm := by
    intro p hpa
    have hne : p.swap a ≠ a := p.swap_ne_self hpa
    refine ⟨⟨p.swap a, Finset.mem_erase.mpr ⟨hne, Finset.mem_univ _⟩⟩, ?_⟩
    exact eq_pairOfNe_of_mem hne.symm hpa ((p.mem_swap_iff a).mpr hpa)
  rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun p : ColorPair 3 => p.mem a)]
  have h0 : ∑ p ∈ Finset.univ.filter (fun p : ColorPair 3 => ¬ p.mem a), F p = 0 :=
    Finset.sum_eq_zero fun p hp => hF0 p (Finset.mem_filter.mp hp).2
  rw [h0, add_zero]; symm
  refine Finset.sum_bij (fun c _ => pairOfNe (Finset.mem_erase.mp c.2).1.symm) ?_ ?_ ?_ (fun _ _ => rfl)
  · intro c _; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, pairOfNe_mem_left _⟩
  · intro c₁ _ c₂ _ heq
    apply Subtype.ext
    have hsw : (pairOfNe (Finset.mem_erase.mp c₁.2).1.symm).swap a =
        (pairOfNe (Finset.mem_erase.mp c₂.2).1.symm).swap a := by rw [heq]
    rwa [pairOfNe_swap_left, pairOfNe_swap_left] at hsw
  · intro p hp
    obtain ⟨c, rfl⟩ := h1 p (Finset.mem_filter.mp hp).2
    exact ⟨c, Finset.mem_univ _, rfl⟩

lemma deg_eq_sum_del {V : Type} [Fintype V] [DecidableEq V] (H : MultiGraph V) (v : V) :
    H.deg v = ∑ u : {i : V // i ≠ v}, H.edgeMult v u.1 := by
  unfold MultiGraph.deg
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ v), H.loopless v, zero_add]
  refine Finset.sum_bij (fun (u : V) hu => (⟨u, (Finset.mem_erase.mp hu).1⟩ : {i : V // i ≠ v}))
    (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
    (fun u _ => ⟨u.1, Finset.mem_erase.mpr ⟨u.2, Finset.mem_univ _⟩, rfl⟩) (fun _ _ => rfl)

/-- Classification of a vertex `v` of degree at most 2 in a loopless multigraph `H`. -/
lemma deg_le_two_cases {V : Type} [Fintype V] [DecidableEq V]
    (H : MultiGraph V) (v : V) (hdeg : H.deg v ≤ 2) :
    (H.deg v = 0 ∧ ∀ u : {i : V // i ≠ v}, H.edgeMult v u.1 = 0) ∨
    (H.deg v = 1 ∧ ∃ x : {i : V // i ≠ v}, H.edgeMult v x.1 = 1 ∧
      ∀ u : {i : V // i ≠ v}, u ≠ x → H.edgeMult v u.1 = 0) ∨
    (H.deg v = 2 ∧ ∃ x : {i : V // i ≠ v}, H.edgeMult v x.1 = 2 ∧
      ∀ u : {i : V // i ≠ v}, u ≠ x → H.edgeMult v u.1 = 0) ∨
    (H.deg v = 2 ∧ ∃ x y : {i : V // i ≠ v}, x ≠ y ∧ H.edgeMult v x.1 = 1 ∧ H.edgeMult v y.1 = 1 ∧
      ∀ u : {i : V // i ≠ v}, u ≠ x → u ≠ y → H.edgeMult v u.1 = 0) := by
  have hsum := deg_eq_sum_del H v
  by_cases hd0 : H.deg v = 0
  · left; refine ⟨hd0, fun u => ?_⟩
    have h0 : ∑ w : {i : V // i ≠ v}, H.edgeMult v w.1 = 0 := by omega
    exact Finset.sum_eq_zero_iff.mp h0 u (Finset.mem_univ u)
  · by_cases hd1 : H.deg v = 1
    · right; left; refine ⟨hd1, ?_⟩
      have hex : ∃ x : {i : V // i ≠ v}, 0 < H.edgeMult v x.1 := by
        by_contra hno; push Not at hno
        have h0 : ∑ w : {i : V // i ≠ v}, H.edgeMult v w.1 = 0 :=
          Finset.sum_eq_zero fun w _ => Nat.le_zero.mp (hno w)
        omega
      obtain ⟨x, hxpos⟩ := hex
      have hxsplit := Finset.add_sum_erase Finset.univ (fun w : {i : V // i ≠ v} => H.edgeMult v w.1) (Finset.mem_univ x)
      have hx1 : H.edgeMult v x.1 = 1 := by omega
      have hrest0 : ∑ w ∈ Finset.univ.erase x, H.edgeMult v w.1 = 0 := by omega
      refine ⟨x, hx1, fun u hne => Finset.sum_eq_zero_iff.mp hrest0 u (Finset.mem_erase.mpr ⟨hne, Finset.mem_univ u⟩)⟩
    · have hd2 : H.deg v = 2 := by omega
      have hex : ∃ x : {i : V // i ≠ v}, 0 < H.edgeMult v x.1 := by
        by_contra hno; push Not at hno
        have h0 : ∑ w : {i : V // i ≠ v}, H.edgeMult v w.1 = 0 :=
          Finset.sum_eq_zero fun w _ => Nat.le_zero.mp (hno w)
        omega
      obtain ⟨x, hxpos⟩ := hex
      have hxsplit := Finset.add_sum_erase Finset.univ (fun w : {i : V // i ≠ v} => H.edgeMult v w.1) (Finset.mem_univ x)
      by_cases hx2 : H.edgeMult v x.1 = 2
      · right; right; left; refine ⟨hd2, x, hx2, ?_⟩
        have hrest0 : ∑ w ∈ Finset.univ.erase x, H.edgeMult v w.1 = 0 := by omega
        exact fun u hne => Finset.sum_eq_zero_iff.mp hrest0 u (Finset.mem_erase.mpr ⟨hne, Finset.mem_univ u⟩)
      · right; right; right
        have hx1 : H.edgeMult v x.1 = 1 := by omega
        have hrest1 : ∑ w ∈ Finset.univ.erase x, H.edgeMult v w.1 = 1 := by omega
        have hey : ∃ y ∈ Finset.univ.erase x, 0 < H.edgeMult v y.1 := by
          by_contra hno; push Not at hno
          have h0 : ∑ w ∈ Finset.univ.erase x, H.edgeMult v w.1 = 0 :=
            Finset.sum_eq_zero fun w hw => Nat.le_zero.mp (hno w hw)
          omega
        obtain ⟨y, hyer, hypos⟩ := hey
        have hxy : x ≠ y := (Finset.mem_erase.mp hyer).1.symm
        have hysplit := Finset.add_sum_erase (Finset.univ.erase x) (fun w : {i : V // i ≠ v} => H.edgeMult v w.1) hyer
        have hy1 : H.edgeMult v y.1 = 1 := by omega
        have hrest0 : ∑ w ∈ (Finset.univ.erase x).erase y, H.edgeMult v w.1 = 0 := by omega
        refine ⟨hd2, x, y, hxy, hx1, hy1, fun u hux huy =>
          Finset.sum_eq_zero_iff.mp hrest0 u
            (Finset.mem_erase.mpr ⟨huy, Finset.mem_erase.mpr ⟨hux, Finset.mem_univ u⟩⟩)⟩

/-! ### 3. Generic combining-the-fibers lemmas (end of Section 5.4) -/

section CombineFibers

variable {V : Type} [Fintype V] [DecidableEq V]

/-- Combining fibers when `Y'` is empty (covers `deg v = 0`, `deg v = 1`, and `deg v = 2` with adjacent neighbors). -/
lemma combine_fibers_no_Y' (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (f f₀ : ListColoring H L → ℝ)
    (hσpos : 0 < spare H L v)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hcard : ∀ η, ((availColors H L v η).card : ℝ) = (spare H L v : ℝ))
    (hg0 : ∀ η c hc, forestOpPos H L w' v f₀ (extendColoring H L v η c hc) =
      forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η)
    (hphiPos : phiPos H L w' v f₀ ≤
      (spare H L v : ℝ) * phi (delGraph H v) (delList L v) (fun u => w' u.1) fY)
    (hIH_Y : phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
      2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let g := forestOp H L w f
  let g₀ := forestOpPos H L w' v f₀
  let gY := forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY
  have hσR : (0 : ℝ) < (spare H L v : ℝ) := Int.cast_pos.mpr hσpos
  have hstep1 : phi H L w f ≤
      (spare H L v : ℝ) * (2 * ∑ η, gY η ^ 2) +
        ∑ η, 2 * ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) ^ 2 := by
    refine hfibers.2.trans ?_
    have hphi1 : phiPos H L w' v f₀ ≤ (spare H L v : ℝ) * (2 * ∑ η, gY η ^ 2) :=
      hphiPos.trans (mul_le_mul_of_nonneg_left hIH_Y hσR.le)
    have hres_eq : (∑ η : ListColoring (delGraph H v) (delList L v),
          (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
            ∑ c : {c // c ∈ availColors H L v η},
              (g (extendColoring H L v η c.1 c.2) - g₀ (extendColoring H L v η c.1 c.2)) ^ 2) =
        ∑ η, 2 * ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) ^ 2 := by
      apply Finset.sum_congr rfl; intro η _
      rw [hcard η, mul_div_cancel_right₀ _ hσR.ne']
      apply congr_arg (2 * ·)
      apply Finset.sum_congr rfl; intro c _
      rw [show g₀ (extendColoring H L v η c.1 c.2) = gY η from hg0 η c.1 c.2]
    linarith
  have hnorm_eq : 2 * ∑ x : ListColoring H L, g x ^ 2 =
      (spare H L v : ℝ) * (2 * ∑ η, gY η ^ 2) +
        ∑ η, 2 * ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) ^ 2 := by
    rw [sum_over_fibers H L v, Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro η _
    have hzsum : ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) = 0 := by
      have heq : ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) =
          ∑ c : {c // c ∈ availColors H L v η},
            (g (extendColoring H L v η c.1 c.2) - g₀ (extendColoring H L v η c.1 c.2)) :=
        Finset.sum_congr rfl fun c _ => by rw [show g₀ (extendColoring H L v η c.1 c.2) = gY η from hg0 η c.1 c.2]
      rw [heq]; exact hfibers.1 η
    have hexp : ∑ c : {c // c ∈ availColors H L v η}, g (extendColoring H L v η c.1 c.2) ^ 2 =
        ((availColors H L v η).card : ℝ) * gY η ^ 2 +
          ∑ c : {c // c ∈ availColors H L v η}, (g (extendColoring H L v η c.1 c.2) - gY η) ^ 2 := by
      have hpt : ∀ c : {c // c ∈ availColors H L v η},
          g (extendColoring H L v η c.1 c.2) ^ 2 =
            gY η ^ 2 + 2 * gY η * (g (extendColoring H L v η c.1 c.2) - gY η) +
              (g (extendColoring H L v η c.1 c.2) - gY η) ^ 2 := fun c => by ring
      simp_rw [hpt, Finset.sum_add_distrib, ← Finset.mul_sum, hzsum, mul_zero, add_zero,
        Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul]
    rw [hexp, hcard η]; ring
  linarith

/-- Combining fibers when `σ = 1` and `Y'` is supported on equal states `inY'`
(covers both `deg v = 2` double edge and `deg v = 2` distinct non-adjacent neighbors). -/
lemma combine_fibers_with_Y' (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (f f₀ : ListColoring H L → ℝ)
    (hσ1 : spare H L v = 1)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (inY' : ListColoring (delGraph H v) (delList L v) → Prop)
    (gY' : ListColoring (delGraph H v) (delList L v) → ℝ)
    (dp : ColorPair 3 → ListColoring (delGraph H v) (delList L v) → ℝ)
    (phiY' : ℝ)
    (hoff : ∀ η, ¬ inY' η → (availColors H L v η).card = 1 ∧
      ∀ c hc, forestOpPos H L w' v f₀ (extendColoring H L v η c hc) =
        forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η)
    (hon : ∀ η, inY' η → ∃ a : Fin 3,
      availColors H L v η = Finset.univ.erase a ∧
      (∀ p : ColorPair 3, ¬ p.mem a → dp p η = 0) ∧
      gY' η = forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η + ∑ p : ColorPair 3, dp p η ∧
      ∀ c (hc : c ∈ availColors H L v η) (hne : a ≠ c),
        forestOpPos H L w' v f₀ (extendColoring H L v η c hc) =
          forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η +
            dp (pairOfNe hne) η)
    (hspares : phiPos H L w' v f₀ + 2 * ∑ p : ColorPair 3, ∑ η, (if inY' η then dp p η ^ 2 else 0) ≤
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY + phiY')
    (hIH_Y : phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
      2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2)
    (hIH_Y' : phiY' ≤ 2 * ∑ η, if inY' η then gY' η ^ 2 else 0) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let g := forestOp H L w f
  let g₀ := forestOpPos H L w' v f₀
  let gY := forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY
  -- Per-fiber bound: `2 * ‖g‖_η^2 - (2 / b η) * ‖z‖_η^2 ≥ 2 * gY η^2 + [inY'] * (2 * gY' η^2 - 2 * ∑_p dp p η^2)`.
  have hfiber_ineq : ∀ η : ListColoring (delGraph H v) (delList L v),
      2 * gY η ^ 2 + (if inY' η then 2 * gY' η ^ 2 - 2 * ∑ p : ColorPair 3, dp p η ^ 2 else 0) ≤
        2 * (∑ c : {c // c ∈ availColors H L v η}, g (extendColoring H L v η c.1 c.2) ^ 2) -
          (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
            ∑ c : {c // c ∈ availColors H L v η},
              (g (extendColoring H L v η c.1 c.2) - g₀ (extendColoring H L v η c.1 c.2)) ^ 2 := by
    intro η
    by_cases hin : inY' η
    · simp only [hin, ↓reduceIte, hσ1, Int.cast_one, mul_one]
      obtain ⟨a, havail, hdp0, hgY'_eq, hg0_eq⟩ := hon η hin
      have hcard2 : (availColors H L v η).card = 2 := by
        rw [havail, Finset.card_erase_of_mem (Finset.mem_univ a)]; simp
      -- Enumerate the two elements of `Finset.univ.erase a`.
      have hex2 : ∃ c₁ c₂ : Fin 3, c₁ ≠ c₂ ∧ c₁ ≠ a ∧ c₂ ≠ a ∧ Finset.univ.erase a = {c₁, c₂} := by
        fin_cases a
        · exact ⟨1, 2, by decide, by decide, by decide, by decide⟩
        · exact ⟨0, 2, by decide, by decide, by decide, by decide⟩
        · exact ⟨0, 1, by decide, by decide, by decide, by decide⟩
      obtain ⟨c₁, c₂, hc12, hc1a, hc2a, her_eq⟩ := hex2
      have hc1_mem : c₁ ∈ availColors H L v η := by rw [havail, her_eq]; simp
      have hc2_mem : c₂ ∈ availColors H L v η := by rw [havail, her_eq]; simp
      let x₁ : {c // c ∈ availColors H L v η} := ⟨c₁, hc1_mem⟩
      let x₂ : {c // c ∈ availColors H L v η} := ⟨c₂, hc2_mem⟩
      have hx12 : x₁ ≠ x₂ := fun h => hc12 (congr_arg Subtype.val h)
      have huniv2 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) = {x₁, x₂} := by
        ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
        have hx : x.1 ∈ ({c₁, c₂} : Finset (Fin 3)) := by rw [← her_eq, ← havail]; exact x.2
        rcases Finset.mem_insert.mp hx with h | h
        · exact Or.inl (Subtype.ext h)
        · exact Or.inr (Subtype.ext (Finset.mem_singleton.mp h))
      have hsum_avail : ∀ F : {c // c ∈ availColors H L v η} → ℝ,
          ∑ c : {c // c ∈ availColors H L v η}, F c = F x₁ + F x₂ := by
        intro F; rw [huniv2, Finset.sum_pair hx12]
      have hsum_er : ∀ F : {c // c ∈ Finset.univ.erase a} → ℝ,
          ∑ c : {c // c ∈ Finset.univ.erase a}, F c =
            F ⟨c₁, Finset.mem_erase.mpr ⟨hc1a, Finset.mem_univ _⟩⟩ +
              F ⟨c₂, Finset.mem_erase.mpr ⟨hc2a, Finset.mem_univ _⟩⟩ := by
        intro F
        have hu : (Finset.univ : Finset {c // c ∈ Finset.univ.erase a}) =
            {⟨c₁, Finset.mem_erase.mpr ⟨hc1a, Finset.mem_univ _⟩⟩,
             ⟨c₂, Finset.mem_erase.mpr ⟨hc2a, Finset.mem_univ _⟩⟩} := by
          ext x; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
          have hx : x.1 ∈ ({c₁, c₂} : Finset (Fin 3)) := by rw [← her_eq]; exact x.2
          rcases Finset.mem_insert.mp hx with h | h
          · exact Or.inl (Subtype.ext h)
          · exact Or.inr (Subtype.ext (Finset.mem_singleton.mp h))
        rw [hu, Finset.sum_pair (fun h => hc12 (congr_arg Subtype.val h))]
      let d₁ := dp (pairOfNe hc1a.symm) η
      let d₂ := dp (pairOfNe hc2a.symm) η
      have hsum_dp : ∑ p : ColorPair 3, dp p η = d₁ + d₂ := by
        rw [sum_colorPair3_split a (fun p => dp p η) hdp0, hsum_er]
      have hsum_dp2 : ∑ p : ColorPair 3, dp p η ^ 2 = d₁ ^ 2 + d₂ ^ 2 := by
        rw [sum_colorPair3_split a (fun p => dp p η ^ 2) (fun p hp => by rw [hdp0 p hp]; ring), hsum_er]
      have hg0_1 : g₀ (extendColoring H L v η x₁.1 x₁.2) = gY η + d₁ := hg0_eq c₁ hc1_mem hc1a.symm
      have hg0_2 : g₀ (extendColoring H L v η x₂.1 x₂.2) = gY η + d₂ := hg0_eq c₂ hc2_mem hc2a.symm
      have hzsum := hfibers.1 η
      rw [hsum_avail] at hzsum
      set s := g (extendColoring H L v η x₁.1 x₁.2) - g₀ (extendColoring H L v η x₁.1 x₁.2) with hs_def
      have hz2 : g (extendColoring H L v η x₂.1 x₂.2) - g₀ (extendColoring H L v η x₂.1 x₂.2) = -s := by
        change s + (g (extendColoring H L v η x₂.1 x₂.2) - g₀ (extendColoring H L v η x₂.1 x₂.2)) = 0 at hzsum
        linarith
      have hg1 : g (extendColoring H L v η x₁.1 x₁.2) = gY η + d₁ + s := by linarith
      have hg2 : g (extendColoring H L v η x₂.1 x₂.2) = gY η + d₂ - s := by linarith
      change 2 * gY η ^ 2 + (2 * gY' η ^ 2 - 2 * ∑ p : ColorPair 3, dp p η ^ 2) ≤
        2 * (∑ c : {c // c ∈ availColors H L v η}, g (extendColoring H L v η c.1 c.2) ^ 2) -
          (2 / ((availColors H L v η).card : ℝ)) *
            ∑ c : {c // c ∈ availColors H L v η},
              (g (extendColoring H L v η c.1 c.2) - g₀ (extendColoring H L v η c.1 c.2)) ^ 2
      rw [hcard2, hsum_avail, hsum_avail, hsum_dp2, hgY'_eq, hsum_dp, ← hs_def, hz2, hg1, hg2]
      change 2 * gY η ^ 2 + (2 * (gY η + (d₁ + d₂)) ^ 2 - 2 * (d₁ ^ 2 + d₂ ^ 2)) ≤ _
      norm_num
      have hsq : 0 ≤ 2 * (s + d₁ - d₂) ^ 2 := by positivity
      linarith
    · simp only [hin, ↓reduceIte, add_zero, hσ1, Int.cast_one, mul_one]
      obtain ⟨hcard1, hg0_eq⟩ := hoff η hin
      obtain ⟨c₀, hc₀⟩ := Finset.card_eq_one.mp hcard1
      have hc₀_mem : c₀ ∈ availColors H L v η := by rw [hc₀]; exact Finset.mem_singleton_self c₀
      have huniv1 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) = {⟨c₀, hc₀_mem⟩} := by
        ext x; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
        apply Subtype.ext; exact Finset.mem_singleton.mp (hc₀ ▸ x.2)
      have hzsum := hfibers.1 η
      rw [huniv1, Finset.sum_singleton] at hzsum
      rw [hcard1, huniv1, Finset.sum_singleton, Finset.sum_singleton, hzsum]
      have hg_eq : g (extendColoring H L v η c₀ hc₀_mem) = gY η := by
        have hg0c := hg0_eq c₀ hc₀_mem
        change g (extendColoring H L v η c₀ hc₀_mem) - g₀ (extendColoring H L v η c₀ hc₀_mem) = 0 at hzsum
        linarith
      rw [hg_eq]; norm_num
  have hsum_fibers := Finset.sum_le_sum fun η (_ : η ∈ Finset.univ) => hfiber_ineq η
  simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum] at hsum_fibers
  have hsplit_Y' : (∑ η : ListColoring (delGraph H v) (delList L v),
        if inY' η then 2 * gY' η ^ 2 - 2 * ∑ p : ColorPair 3, dp p η ^ 2 else 0) =
      2 * (∑ η, if inY' η then gY' η ^ 2 else 0) -
        2 * ∑ p : ColorPair 3, ∑ η, if inY' η then dp p η ^ 2 else 0 := by
    have hpt : ∀ η, (if inY' η then 2 * gY' η ^ 2 - 2 * ∑ p : ColorPair 3, dp p η ^ 2 else 0) =
        2 * (if inY' η then gY' η ^ 2 else 0) - 2 * ∑ p : ColorPair 3, if inY' η then dp p η ^ 2 else 0 := by
      intro η; split_ifs <;> simp
    simp_rw [hpt, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [Finset.sum_comm]
  rw [hsplit_Y', ← sum_over_fibers H L v (fun x => g x ^ 2)] at hsum_fibers
  have hbound := hfibers.2
  linarith

/-! ### 4. Generic cube-transfer lemma and the 3 elementary `v`-configurations -/

/-- If `eT` bijects `activeTrees H₁ L₁ p η` with `posActiveTrees H L v p x` preserving masses
and pulling back `f₀ ∘ posCubeMap` to `f₁ ∘ cubeMap`, then `pairOpPos` and all `cubeCurrent`s match! -/
lemma pos_cube_transfer {V₁ : Type} [Fintype V₁] [DecidableEq V₁]
    (H : MultiGraph V) (L : V → Finset (Fin 3)) (w' : V → ℝ) (v : V)
    (p : ColorPair 3) (f₀ : ListColoring H L → ℝ) (x : ListColoring H L)
    (H₁ : MultiGraph V₁) (L₁ : V₁ → Finset (Fin 3)) (w₁ : V₁ → ℝ)
    (f₁ : ListColoring H₁ L₁ → ℝ) (η : ListColoring H₁ L₁)
    (eT : {T // T ∈ activeTrees H₁ L₁ p η} ≃ {T' // T' ∈ posActiveTrees H L v p x})
    (hmass : ∀ T : {T // T ∈ activeTrees H₁ L₁ p η}, treeMass w' (eT T).1 = treeMass w₁ T.1)
    (hfunc : ∀ b : {T // T ∈ activeTrees H₁ L₁ p η} → Bool,
      f₀ (posCubeMap H L v p x (b ∘ eT.symm)) = f₁ (cubeMap H₁ L₁ p η b)) :
    pairOpPos H L w' v p f₀ x = pairOp H₁ L₁ w₁ p f₁ η ∧
    ∀ T : {T // T ∈ activeTrees H₁ L₁ p η},
      BooleanCube.cubeCurrent (fun T' : {T' // T' ∈ posActiveTrees H L v p x} => treeMass w' T'.1)
        (fun b => f₀ (posCubeMap H L v p x b)) (eT T) =
      BooleanCube.cubeCurrent (fun T : {T // T ∈ activeTrees H₁ L₁ p η} => treeMass w₁ T.1)
        (fun b => f₁ (cubeMap H₁ L₁ p η b)) T := by
  have hmass_eq : (fun T : {T // T ∈ activeTrees H₁ L₁ p η} => treeMass w₁ T.1) =
      (fun T' : {T' // T' ∈ posActiveTrees H L v p x} => treeMass w' T'.1) ∘ eT :=
    funext fun T => (hmass T).symm
  have hfunc_eq : (fun b : {T // T ∈ activeTrees H₁ L₁ p η} → Bool => f₁ (cubeMap H₁ L₁ p η b)) =
      fun b => (fun b' => f₀ (posCubeMap H L v p x b')) (b ∘ eT.symm) :=
    funext fun b => (hfunc b).symm
  constructor
  · unfold pairOpPos pairOp
    rw [hmass_eq, hfunc_eq]
    have hreind := BooleanCube.cubeOp_reindex eT
      (fun T' : {T' // T' ∈ posActiveTrees H L v p x} => treeMass w' T'.1)
      (fun b' => f₀ (posCubeMap H L v p x b')) (fun _ => false)
    rw [hreind]; rfl
  · intro T
    rw [hmass_eq, hfunc_eq]
    have hreind := BooleanCube.cubeCurrent_reindex eT
      (fun T' : {T' // T' ∈ posActiveTrees H L v p x} => treeMass w' T'.1)
      (fun b' => f₀ (posCubeMap H L v p x b')) T
    rw [hreind]

/-- Embedding of vertex sets in `VY = {i : V // i ≠ v}` into `V`. -/
def valFinsetEmb (v : V) : Finset {i : V // i ≠ v} ↪ Finset V :=
  ⟨Finset.map ⟨Subtype.val, Subtype.val_injective⟩, Finset.map_injective _⟩

omit [Fintype V] [DecidableEq V] in
/-- Helper: `edgeSum` on `V` equals `edgeSum` on `delGraph H v` for mapped sets. -/
lemma delGraph_edgeSum_map (H : MultiGraph V) (v : V) (T : Finset {i : V // i ≠ v}) :
    H.edgeSum (valFinsetEmb v T) = (delGraph H v).edgeSum T := by
  unfold MultiGraph.edgeSum valFinsetEmb
  simp [delGraph]

omit [Fintype V] [DecidableEq V] in
/-- Helper: `treeMass` on `V` equals `treeMass` on `VY` for mapped sets. -/
lemma delGraph_treeMass_map (w' : V → ℝ) (v : V) (T : Finset {i : V // i ≠ v}) :
    treeMass w' (valFinsetEmb v T) = treeMass (fun u : {i : V // i ≠ v} => w' u.1) T := by
  unfold treeMass valFinsetEmb
  simp

/-- Configuration 1: `v` has color outside `p` (`¬ p.mem c`).
Then `posActiveTrees H L v p (ext η c) = (activeTrees Y LY p η).map (valFinsetEmb v)`,
and `pairOpPos` and every `cubeCurrent` match `Y` identically! -/
lemma v_outside_pair (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w' : V → ℝ) (v : V) (p : ColorPair 3)
    (f₀ : ListColoring H L → ℝ) (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hf₀ : ∀ x, f₀ x = fY (restrictColoring H L v x))
    (η : ListColoring (delGraph H v) (delList L v))
    (c : Fin 3) (hc : c ∈ availColors H L v η) (hnot : ¬ p.mem c) :
    let x := extendColoring H L v η c hc
    posActiveTrees H L v p x = (activeTrees (delGraph H v) (delList L v) p η).map (valFinsetEmb v) ∧
    pairOpPos H L w' v p f₀ x = pairOp (delGraph H v) (delList L v) (fun u => w' u.1) p fY η ∧
    (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
        (treeSpare H L T'.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
            (fun b => f₀ (posCubeMap H L v p x b)) T') =
      ∑ T : {T // T ∈ activeTrees (delGraph H v) (delList L v) p η},
        (treeSpare H L (valFinsetEmb v T.1) : ℝ) *
          BooleanCube.cubeCurrent (fun T => treeMass (fun u => w' u.1) T.1)
            (fun b => fY (cubeMap (delGraph H v) (delList L v) p η b)) T := by
  intro x
  let Y := delGraph H v
  let LY := delList L v
  have hxv : ¬ p.mem (x.val v) := by simpa [x] using hnot
  have hreach_iff : ∀ a b : {i : V // i ≠ v},
      (pairGraph H L p x).Reachable a.1 b.1 ↔ (pairGraph Y LY p η).Reachable a b := by
    intro a b; constructor
    · rintro ⟨wk⟩
      have hwalk : ∀ {u w : V} (wk : (pairGraph H L p x).Walk u w),
          ∀ (a' b' : {i : V // i ≠ v}), u = a'.1 → w = b'.1 → (pairGraph Y LY p η).Reachable a' b' := by
        intro u w wk
        induction wk with
        | nil =>
          intro a' b' ha hb
          have : a' = b' := Subtype.ext (ha.symm.trans hb)
          subst this; exact SimpleGraph.Reachable.refl _
        | @cons u m w hadj wk' ih =>
          intro a' b' hu hw
          have hmne : m ≠ v := fun heq => hxv (heq ▸ hadj.2.2)
          subst hu
          have hadj' : (pairGraph Y LY p η).Adj a' ⟨m, hmne⟩ := by
            refine ⟨hadj.1, ?_, ?_⟩
            · simpa [x, a'.2] using hadj.2.1
            · simpa [x, hmne] using hadj.2.2
          exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') (ih ⟨m, hmne⟩ b' rfl hw)
      exact hwalk wk a b rfl rfl
    · rintro ⟨wk⟩
      induction wk with
      | nil => exact SimpleGraph.Reachable.refl _
      | @cons a m b hadj _ ih =>
        have hadj' : (pairGraph H L p x).Adj a.1 m.1 := by
          refine ⟨hadj.1, ?_, ?_⟩
          · simpa [x, a.2] using hadj.2.1
          · simpa [x, m.2] using hadj.2.2
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hcomp_eq : ∀ a : {i : V // i ≠ v}, compOf H L p x a.1 = valFinsetEmb v (compOf Y LY p η a) := by
    intro a; ext u
    simp only [valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map, compOf,
      Finset.mem_filter, Finset.mem_univ, true_and]
    by_cases hu : u = v
    · subst hu
      constructor
      · intro hr
        exfalso
        have hstep : ∀ {w₁ w₂ : V} (wk : (pairGraph H L p x).Walk w₁ w₂),
            w₁ = u → w₂ ≠ u → p.mem (x.val u) := by
          intro w₁ w₂ wk hw1 hw2
          cases wk with
          | nil => exact (hw2 hw1).elim
          | cons hadj _ => exact hw1 ▸ hadj.2.1
        obtain ⟨wk⟩ := hr.symm
        exact hxv (hstep wk rfl a.2)
      · rintro ⟨b, _, hb⟩; exact (b.2 hb).elim
    · constructor
      · intro hr
        exact ⟨⟨u, hu⟩, (hreach_iff a ⟨u, hu⟩).mp hr, rfl⟩
      · rintro ⟨b, hr, rfl⟩
        exact (hreach_iff a b).mpr hr
  have hact_eq : activeTrees H L p x = (activeTrees Y LY p η).map (valFinsetEmb v) := by
    ext T'
    simp only [Finset.mem_map]
    constructor
    · intro hT'
      have hcomp := activeTrees_subset_pairComponents H L p x hT'
      have hact := (Finset.mem_filter.mp hT').2
      obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
      have humem : p.mem (x.val u) := (Finset.mem_filter.mp huf).2
      have hune : u ≠ v := fun heq => hxv (heq ▸ humem)
      let a : {i : V // i ≠ v} := ⟨u, hune⟩
      refine ⟨compOf Y LY p η a, ?_, (hcomp_eq a).symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨a, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, hune] using humem⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        rw [hcomp_eq a, delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η a)).card = (compOf Y LY p η a).card from Finset.card_map _] at h1
        exact h1
      · intro b hb
        exact hact.2 b.1 (by rw [hcomp_eq a]; exact Finset.mem_map_of_mem _ hb)
    · rintro ⟨T, hT, rfl⟩
      have hcomp := activeTrees_subset_pairComponents Y LY p η hT
      have hact := (Finset.mem_filter.mp hT).2
      obtain ⟨a, haf, rfl⟩ := Finset.mem_image.mp hcomp
      have hamem : p.mem (η.val a) := (Finset.mem_filter.mp haf).2
      rw [activeTrees, Finset.mem_filter]
      refine ⟨?_, ?_, ?_⟩
      · rw [← hcomp_eq a]
        exact Finset.mem_image.mpr ⟨a.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, a.2] using hamem⟩, rfl⟩
      · rw [delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η a)).card = (compOf Y LY p η a).card from Finset.card_map _]
        exact hact.1
      · intro u hu
        obtain ⟨b, hb, rfl⟩ := Finset.mem_map.mp hu
        exact hact.2 b hb
  have hnot_sing : {v} ∉ activeTrees H L p x := by
    intro hmem
    rw [hact_eq] at hmem
    obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
    have hv : v ∈ valFinsetEmb v T := hTeq.symm ▸ Finset.mem_singleton_self v
    obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hv
    exact b.2 hb
  have hpos_eq : posActiveTrees H L v p x = (activeTrees Y LY p η).map (valFinsetEmb v) := by
    unfold posActiveTrees; rw [Finset.erase_eq_of_notMem hnot_sing, hact_eq]
  let eT : {T // T ∈ activeTrees Y LY p η} ≃ {T' // T' ∈ posActiveTrees H L v p x} :=
    { toFun := fun T => ⟨valFinsetEmb v T.1, hpos_eq.symm ▸ Finset.mem_map_of_mem _ T.2⟩
      invFun := fun T' => ⟨T'.1.preimage Subtype.val Subtype.val_injective.injOn, by
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, hT, hTeq⟩ := Finset.mem_map.mp hmem
        have : T'.1.preimage Subtype.val Subtype.val_injective.injOn = T := by
          ext b; rw [Finset.mem_preimage, ← hTeq]; simp [valFinsetEmb]
        rw [this]; exact hT⟩
      left_inv := fun T => by apply Subtype.ext; ext b; simp [valFinsetEmb]
      right_inv := fun T' => by
        apply Subtype.ext
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
        change valFinsetEmb v (T'.1.preimage Subtype.val Subtype.val_injective.injOn) = T'.1
        rw [← hTeq]; ext u
        by_cases hu : u = v
        · subst hu; simp [valFinsetEmb]
        · simp [valFinsetEmb, hu] }
  have hres_compat : ∀ b : {T // T ∈ activeTrees Y LY p η} → Bool,
      restrictColoring H L v (posCubeMap H L v p x (b ∘ eT.symm)) = cubeMap Y LY p η b := by
    intro b; apply ListColoring.ext; intro u
    change (posCubeMap H L v p x (b ∘ eT.symm)).val u.1 = (cubeMap Y LY p η b).val u
    unfold posCubeMap flipTrees
    dsimp only
    by_cases hu : ∃ T ∈ activeTrees Y LY p η, u ∈ T
    · obtain ⟨T, hT, huT⟩ := hu
      rw [cubeMap_val_mem Y LY p η b hT huT]
      have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T') ↔ b ⟨T, hT⟩ = true := by
        constructor
        · rintro ⟨T', hT'm, huT'⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hT'm
          obtain ⟨T'', hb'', rfl⟩ := hT'm
          have hT''_eq : eT.symm T'' = ⟨T, hT⟩ := by
            have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 := by
              have := eT.apply_symm_apply T''
              exact (congr_arg Subtype.val this).symm
            rw [hT''_map] at huT'
            obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
            have hu'u : u' = u := Subtype.ext hu'eq
            subst hu'u
            apply Subtype.ext
            by_contra hne
            exact Finset.disjoint_left.mp (activeTrees_disjoint Y LY (eT.symm T'').2 hT hne) hu' huT
          simpa [hT''_eq] using hb''
        · intro hb
          refine ⟨(eT ⟨T, hT⟩).1, Finset.mem_map.mpr ⟨eT ⟨T, hT⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, rfl⟩,
            Finset.mem_map_of_mem _ huT⟩
          change b (eT.symm (eT ⟨T, hT⟩)) = true
          rwa [eT.symm_apply_apply]
      have hxv_u : x.val u.1 = η.val u := extendColoring_ne H L v η c hc u.2
      by_cases hb : b ⟨T, hT⟩ = true
      · simp only [hiff.mpr hb, hb, ↓reduceIte, hxv_u]
      · simp only [mt hiff.mp hb, hb, Bool.false_eq_true, ↓reduceIte, hxv_u]
    · push Not at hu
      rw [cubeMap_val_not_mem Y LY p η b hu]
      have hnot_ex : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T' := by
        rintro ⟨T', hT'm, huT'⟩
        simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Function.Embedding.coeFn_mk] at hT'm
        obtain ⟨T'', _, rfl⟩ := hT'm
        have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 :=
          (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
        rw [hT''_map] at huT'
        obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
        exact hu (eT.symm T'').1 (eT.symm T'').2 ((Subtype.ext hu'eq : u' = u) ▸ hu')
      simp only [hnot_ex, ↓reduceIte]
      exact extendColoring_ne H L v η c hc u.2
  have htr := pos_cube_transfer H L w' v p f₀ x Y LY (fun u => w' u.1) fY η eT
    (fun T => delGraph_treeMass_map w' v T.1)
    (fun b => by rw [hf₀, hres_compat b])
  refine ⟨hpos_eq, htr.1, ?_⟩
  symm
  refine Fintype.sum_equiv eT _ _ (fun T => ?_)
  rw [htr.2 T]; rfl

/-- Configuration 2: `v` has color inside `p` (`p.mem c`) and NO neighbor of `v` has color in `p`.
Then `{v}` is an isolated active singleton (erased by `posActiveTrees`), so
`posActiveTrees H L v p (ext η c) = (activeTrees Y LY p η).map (valFinsetEmb v)`,
and `pairOpPos` and every `cubeCurrent` match `Y` identically! -/
lemma v_isolated_in_pair (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (p : ColorPair 3)
    (f₀ : ListColoring H L → ℝ) (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hf₀ : ∀ x, f₀ x = fY (restrictColoring H L v x))
    (η : ListColoring (delGraph H v) (delList L v))
    (c : Fin 3) (hc : c ∈ availColors H L v η) (_hmem : p.mem c)
    (hno_nbr : ∀ u : {i : V // i ≠ v}, H.adj v u.1 → ¬ p.mem (η.val u)) :
    let x := extendColoring H L v η c hc
    posActiveTrees H L v p x = (activeTrees (delGraph H v) (delList L v) p η).map (valFinsetEmb v) ∧
    pairOpPos H L w' v p f₀ x = pairOp (delGraph H v) (delList L v) (fun u => w' u.1) p fY η ∧
    (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
        (treeSpare H L T'.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
            (fun b => f₀ (posCubeMap H L v p x b)) T') =
      ∑ T : {T // T ∈ activeTrees (delGraph H v) (delList L v) p η},
        (treeSpare H L (valFinsetEmb v T.1) : ℝ) *
          BooleanCube.cubeCurrent (fun T => treeMass (fun u => w' u.1) T.1)
            (fun b => fY (cubeMap (delGraph H v) (delList L v) p η b)) T := by
  intro x
  let Y := delGraph H v
  let LY := delList L v
  have hno_pair_edge : ∀ u : V, ¬ (pairGraph H L p x).Adj v u := by
    intro u hadj
    have huv : u ≠ v := (H.ne_of_adj hadj.1).symm
    have hpu : p.mem (η.val ⟨u, huv⟩) := by simpa [x, huv] using hadj.2.2
    exact hno_nbr ⟨u, huv⟩ hadj.1 hpu
  have hreach_iff : ∀ a b : {i : V // i ≠ v},
      (pairGraph H L p x).Reachable a.1 b.1 ↔ (pairGraph Y LY p η).Reachable a b := by
    intro a b; constructor
    · rintro ⟨wk⟩
      have hwalk : ∀ {u w : V} (wk : (pairGraph H L p x).Walk u w),
          ∀ (a' b' : {i : V // i ≠ v}), u = a'.1 → w = b'.1 → (pairGraph Y LY p η).Reachable a' b' := by
        intro u w wk
        induction wk with
        | nil =>
          intro a' b' ha hb
          have : a' = b' := Subtype.ext (ha.symm.trans hb)
          subst this; exact SimpleGraph.Reachable.refl _
        | @cons u m w hadj wk' ih =>
          intro a' b' hu hw
          have hmne : m ≠ v := fun heq => hno_pair_edge u ((heq ▸ hadj).symm)
          subst hu
          have hadj' : (pairGraph Y LY p η).Adj a' ⟨m, hmne⟩ := by
            refine ⟨hadj.1, ?_, ?_⟩
            · simpa [x, a'.2] using hadj.2.1
            · simpa [x, hmne] using hadj.2.2
          exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') (ih ⟨m, hmne⟩ b' rfl hw)
      exact hwalk wk a b rfl rfl
    · rintro ⟨wk⟩
      induction wk with
      | nil => exact SimpleGraph.Reachable.refl _
      | @cons a m b hadj _ ih =>
        have hadj' : (pairGraph H L p x).Adj a.1 m.1 := by
          refine ⟨hadj.1, ?_, ?_⟩
          · simpa [x, a.2] using hadj.2.1
          · simpa [x, m.2] using hadj.2.2
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hcomp_v : compOf H L p x v = {v} := by
    ext u; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
    constructor
    · rintro ⟨wk⟩
      cases wk with
      | nil => rfl
      | cons hadj _ => exact (hno_pair_edge _ hadj).elim
    · rintro rfl; exact SimpleGraph.Reachable.refl _
  have hcomp_eq : ∀ a : {i : V // i ≠ v}, compOf H L p x a.1 = valFinsetEmb v (compOf Y LY p η a) := by
    intro a; ext u
    simp only [valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map, compOf,
      Finset.mem_filter, Finset.mem_univ, true_and]
    by_cases hu : u = v
    · subst hu
      constructor
      · intro hr
        exfalso
        have : a.1 ∈ compOf H L p x u := Finset.mem_filter.mpr ⟨Finset.mem_univ _, hr.symm⟩
        rw [hcomp_v] at this
        exact a.2 (Finset.mem_singleton.mp this)
      · rintro ⟨b, _, hb⟩; exact (b.2 hb).elim
    · constructor
      · intro hr; exact ⟨⟨u, hu⟩, (hreach_iff a ⟨u, hu⟩).mp hr, rfl⟩
      · rintro ⟨b, hr, rfl⟩; exact (hreach_iff a b).mpr hr
  have hpos_eq : posActiveTrees H L v p x = (activeTrees Y LY p η).map (valFinsetEmb v) := by
    ext T'
    simp only [posActiveTrees, Finset.mem_erase, Finset.mem_map]
    constructor
    · rintro ⟨hT'ne, hT'⟩
      have hcomp := activeTrees_subset_pairComponents H L p x hT'
      have hact := (Finset.mem_filter.mp hT').2
      obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
      have humem : p.mem (x.val u) := (Finset.mem_filter.mp huf).2
      have hune : u ≠ v := fun heq => hT'ne (heq ▸ hcomp_v)
      let a : {i : V // i ≠ v} := ⟨u, hune⟩
      refine ⟨compOf Y LY p η a, ?_, (hcomp_eq a).symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨a, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, hune] using humem⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        rw [hcomp_eq a, delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η a)).card = (compOf Y LY p η a).card from Finset.card_map _] at h1
        exact h1
      · intro b hb
        exact hact.2 b.1 (by rw [hcomp_eq a]; exact Finset.mem_map_of_mem _ hb)
    · rintro ⟨T, hT, rfl⟩
      refine ⟨?_, ?_⟩
      · intro heq
        have hv : v ∈ valFinsetEmb v T := heq.symm ▸ Finset.mem_singleton_self v
        obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hv
        exact b.2 hb
      · have hcomp := activeTrees_subset_pairComponents Y LY p η hT
        have hact := (Finset.mem_filter.mp hT).2
        obtain ⟨a, haf, rfl⟩ := Finset.mem_image.mp hcomp
        have hamem : p.mem (η.val a) := (Finset.mem_filter.mp haf).2
        rw [activeTrees, Finset.mem_filter]
        refine ⟨?_, ?_, ?_⟩
        · rw [← hcomp_eq a]
          exact Finset.mem_image.mpr ⟨a.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, a.2] using hamem⟩, rfl⟩
        · rw [delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η a)).card = (compOf Y LY p η a).card from Finset.card_map _]
          exact hact.1
        · intro u hu
          obtain ⟨b, hb, rfl⟩ := Finset.mem_map.mp hu
          exact hact.2 b hb
  let eT : {T // T ∈ activeTrees Y LY p η} ≃ {T' // T' ∈ posActiveTrees H L v p x} :=
    { toFun := fun T => ⟨valFinsetEmb v T.1, hpos_eq.symm ▸ Finset.mem_map_of_mem _ T.2⟩
      invFun := fun T' => ⟨T'.1.preimage Subtype.val Subtype.val_injective.injOn, by
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, hT, hTeq⟩ := Finset.mem_map.mp hmem
        have : T'.1.preimage Subtype.val Subtype.val_injective.injOn = T := by
          ext b; rw [Finset.mem_preimage, ← hTeq]; simp [valFinsetEmb]
        rw [this]; exact hT⟩
      left_inv := fun T => by apply Subtype.ext; ext b; simp [valFinsetEmb]
      right_inv := fun T' => by
        apply Subtype.ext
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
        change valFinsetEmb v (T'.1.preimage Subtype.val Subtype.val_injective.injOn) = T'.1
        rw [← hTeq]; ext u
        by_cases hu : u = v
        · subst hu; simp [valFinsetEmb]
        · simp [valFinsetEmb, hu] }
  have hres_compat : ∀ b : {T // T ∈ activeTrees Y LY p η} → Bool,
      restrictColoring H L v (posCubeMap H L v p x (b ∘ eT.symm)) = cubeMap Y LY p η b := by
    intro b; apply ListColoring.ext; intro u
    change (posCubeMap H L v p x (b ∘ eT.symm)).val u.1 = (cubeMap Y LY p η b).val u
    unfold posCubeMap flipTrees
    dsimp only
    by_cases hu : ∃ T ∈ activeTrees Y LY p η, u ∈ T
    · obtain ⟨T, hT, huT⟩ := hu
      rw [cubeMap_val_mem Y LY p η b hT huT]
      have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T') ↔ b ⟨T, hT⟩ = true := by
        constructor
        · rintro ⟨T', hT'm, huT'⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hT'm
          obtain ⟨T'', hb'', rfl⟩ := hT'm
          have hT''_eq : eT.symm T'' = ⟨T, hT⟩ := by
            have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 :=
              (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
            rw [hT''_map] at huT'
            obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
            have hu'u : u' = u := Subtype.ext hu'eq
            subst hu'u
            apply Subtype.ext
            by_contra hne
            exact Finset.disjoint_left.mp (activeTrees_disjoint Y LY (eT.symm T'').2 hT hne) hu' huT
          simpa [hT''_eq] using hb''
        · intro hb
          refine ⟨(eT ⟨T, hT⟩).1, Finset.mem_map.mpr ⟨eT ⟨T, hT⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, rfl⟩,
            Finset.mem_map_of_mem _ huT⟩
          change b (eT.symm (eT ⟨T, hT⟩)) = true
          rwa [eT.symm_apply_apply]
      have hxv_u : x.val u.1 = η.val u := extendColoring_ne H L v η c hc u.2
      by_cases hb : b ⟨T, hT⟩ = true
      · simp only [hiff.mpr hb, hb, ↓reduceIte, hxv_u]
      · simp only [mt hiff.mp hb, hb, Bool.false_eq_true, ↓reduceIte, hxv_u]
    · push Not at hu
      rw [cubeMap_val_not_mem Y LY p η b hu]
      have hnot_ex : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T' := by
        rintro ⟨T', hT'm, huT'⟩
        simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Function.Embedding.coeFn_mk] at hT'm
        obtain ⟨T'', _, rfl⟩ := hT'm
        have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 :=
          (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
        rw [hT''_map] at huT'
        obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
        exact hu (eT.symm T'').1 (eT.symm T'').2 ((Subtype.ext hu'eq : u' = u) ▸ hu')
      simp only [hnot_ex, ↓reduceIte]
      exact extendColoring_ne H L v η c hc u.2
  have htr := pos_cube_transfer H L w' v p f₀ x Y LY (fun u => w' u.1) fY η eT
    (fun T => delGraph_treeMass_map w' v T.1)
    (fun b => by rw [hf₀, hres_compat b])
  refine ⟨hpos_eq, htr.1, ?_⟩
  symm
  refine Fintype.sum_equiv eT _ _ (fun T => ?_)
  rw [htr.2 T]; rfl

/-- Embedding that attaches leaf `v` to the unique set containing `x₀ : VY`. -/
def leafEmb (v : V) (x₀ : {i : V // i ≠ v}) : Finset {i : V // i ≠ v} ↪ Finset V where
  toFun T := if x₀ ∈ T then insert v (valFinsetEmb v T) else valFinsetEmb v T
  inj' := fun T₁ T₂ h => by
    ext u
    have hu := Finset.ext_iff.mp h u.1
    dsimp only at hu
    split_ifs at hu <;> simp [valFinsetEmb, u.2] at hu ⊢ <;> exact hu

omit [Fintype V] in
@[simp] lemma leafEmb_apply (v : V) (x₀ : {i : V // i ≠ v}) (T : Finset {i : V // i ≠ v}) :
    leafEmb v x₀ T = if x₀ ∈ T then insert v (valFinsetEmb v T) else valFinsetEmb v T := rfl

/-- Configuration 3: `v` has color inside `p` (`p.mem c`), `w' v = 0`, `L v = univ`,
and `v` has a UNIQUE `p`-neighbor `x₀ : VY` connected by a simple edge (`H.edgeMult v x₀.1 = 1`).
Then `v` attaches as a zero-mass leaf to `K_{x₀}`, preserving all active trees, `pairOpPos`, and `cubeCurrent`s! -/
lemma v_leaf_in_pair (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (hw'v : w' v = 0) (p : ColorPair 3)
    (f₀ : ListColoring H L → ℝ) (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hf₀ : ∀ x, f₀ x = fY (restrictColoring H L v x))
    (η : ListColoring (delGraph H v) (delList L v))
    (c : Fin 3) (hc : c ∈ availColors H L v η) (hmem : p.mem c)
    (x₀ : {i : V // i ≠ v}) (hx₀_edge : H.edgeMult v x₀.1 = 1) (hx₀_mem : p.mem (η.val x₀))
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → H.adj v u.1 → ¬ p.mem (η.val u)) :
    let x := extendColoring H L v η c hc
    posActiveTrees H L v p x = (activeTrees (delGraph H v) (delList L v) p η).map (leafEmb v x₀) ∧
    pairOpPos H L w' v p f₀ x = pairOp (delGraph H v) (delList L v) (fun u => w' u.1) p fY η ∧
    (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
        (treeSpare H L T'.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
            (fun b => f₀ (posCubeMap H L v p x b)) T') =
      ∑ T : {T // T ∈ activeTrees (delGraph H v) (delList L v) p η},
        (treeSpare H L (leafEmb v x₀ T.1) : ℝ) *
          BooleanCube.cubeCurrent (fun T => treeMass (fun u => w' u.1) T.1)
            (fun b => fY (cubeMap (delGraph H v) (delList L v) p η b)) T := by
  intro x
  let Y := delGraph H v
  let LY := delList L v
  have hv_adj_only : ∀ u : V, (pairGraph H L p x).Adj v u ↔ u = x₀.1 := by
    intro u; constructor
    · intro hadj
      have huv : u ≠ v := (H.ne_of_adj hadj.1).symm
      by_contra hne
      have hpu : p.mem (η.val ⟨u, huv⟩) := by simpa [x, huv] using hadj.2.2
      exact hother ⟨u, huv⟩ (fun h => hne (congr_arg Subtype.val h)) hadj.1 hpu
    · rintro rfl
      refine ⟨by unfold MultiGraph.adj; omega, ?_, ?_⟩
      · simpa [x] using hmem
      · simpa [x, x₀.2] using hx₀_mem
  have hreach_iff : ∀ a b : {i : V // i ≠ v},
      (pairGraph H L p x).Reachable a.1 b.1 ↔ (pairGraph Y LY p η).Reachable a b := by
    intro a b; constructor
    · rintro ⟨wk⟩
      have hwalk : ∀ n : ℕ, ∀ {u w : V} (wk : (pairGraph H L p x).Walk u w), wk.length ≤ n →
          ∀ (a' b' : {i : V // i ≠ v}), u = a'.1 → w = b'.1 → (pairGraph Y LY p η).Reachable a' b' := by
        intro n
        induction n with
        | zero =>
          intro u w wk hlen a' b' hu hw
          cases wk with
          | nil =>
            have : a' = b' := Subtype.ext (hu.symm.trans hw)
            subst this; exact SimpleGraph.Reachable.refl _
          | cons _ _ => simp at hlen
        | succ n ih =>
          intro u w wk hlen a' b' hu hw
          cases wk with
          | nil =>
            have : a' = b' := Subtype.ext (hu.symm.trans hw)
            subst this; exact SimpleGraph.Reachable.refl _
          | @cons _ m _ hadj wk' =>
            subst hu
            simp only [SimpleGraph.Walk.length_cons, Nat.succ_le_succ_iff] at hlen
            by_cases hm : m = v
            · subst hm
              have ha'x0 : a' = x₀ := Subtype.ext ((hv_adj_only a'.1).mp hadj.symm)
              rw [ha'x0]
              cases wk' with
              | nil => exact (b'.2 hw.symm).elim
              | @cons _ m₂ _ hadj2 wk'' =>
                have hm2x0 : m₂ = x₀.1 := (hv_adj_only m₂).mp hadj2
                have hlen'' : wk''.length ≤ n := by
                  simp only [SimpleGraph.Walk.length_cons] at hlen; omega
                exact ih wk'' hlen'' x₀ b' hm2x0 hw
            · have hadj' : (pairGraph Y LY p η).Adj a' ⟨m, hm⟩ := by
                refine ⟨hadj.1, ?_, ?_⟩
                · simpa [x, a'.2] using hadj.2.1
                · simpa [x, hm] using hadj.2.2
              exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj')
                (ih wk' hlen ⟨m, hm⟩ b' rfl hw)
      exact hwalk wk.length wk le_rfl a b rfl rfl
    · rintro ⟨wk⟩
      induction wk with
      | nil => exact SimpleGraph.Reachable.refl _
      | @cons a m b hadj _ ih =>
        have hadj' : (pairGraph H L p x).Adj a.1 m.1 := by
          refine ⟨hadj.1, ?_, ?_⟩
          · simpa [x, a.2] using hadj.2.1
          · simpa [x, m.2] using hadj.2.2
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hv_reach_x0 : (pairGraph H L p x).Reachable v x₀.1 :=
    SimpleGraph.Adj.reachable ((hv_adj_only x₀.1).mpr rfl)
  have hcomp_v : compOf H L p x v = compOf H L p x x₀.1 := by
    ext u; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun hr => hv_reach_x0.symm.trans hr, fun hr => hv_reach_x0.trans hr⟩
  have hcomp_eq : ∀ a : {i : V // i ≠ v}, compOf H L p x a.1 = leafEmb v x₀ (compOf Y LY p η a) := by
    intro a; ext u
    dsimp only [leafEmb, Function.Embedding.coeFn_mk]
    by_cases hx0_in : x₀ ∈ compOf Y LY p η a
    · simp only [hx0_in, ↓reduceIte, Finset.mem_insert, valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map]
      simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hx0_in ⊢
      by_cases hu : u = v
      · subst hu; simp only [true_or, iff_true]
        exact ((hreach_iff a x₀).mpr hx0_in).trans hv_reach_x0.symm
      · simp only [hu, false_or]
        constructor
        · intro hr; exact ⟨⟨u, hu⟩, (hreach_iff a ⟨u, hu⟩).mp hr, rfl⟩
        · rintro ⟨b, hr, rfl⟩; exact (hreach_iff a b).mpr hr
    · simp only [hx0_in, ↓reduceIte, valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map]
      simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hx0_in ⊢
      by_cases hu : u = v
      · subst hu
        constructor
        · intro hr; exact (hx0_in ((hreach_iff a x₀).mp (hr.trans hv_reach_x0))).elim
        · rintro ⟨b, _, hb⟩; exact (b.2 hb).elim
      · constructor
        · intro hr; exact ⟨⟨u, hu⟩, (hreach_iff a ⟨u, hu⟩).mp hr, rfl⟩
        · rintro ⟨b, hr, rfl⟩; exact (hreach_iff a b).mpr hr
  have hedgeSum_leaf : ∀ T : Finset {i : V // i ≠ v},
      (∀ b ∈ T, p.mem (η.val b)) →
      H.edgeSum (leafEmb v x₀ T) = if x₀ ∈ T then Y.edgeSum T + 2 else Y.edgeSum T := by
    intro T hTmem
    rw [leafEmb_apply]
    by_cases hx0T : x₀ ∈ T
    · simp only [hx0T, ↓reduceIte]
      have hv_not : v ∉ valFinsetEmb v T := by
        intro hmem; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hmem; exact b.2 hb
      unfold MultiGraph.edgeSum
      rw [Finset.sum_insert hv_not]
      simp_rw [Finset.sum_insert hv_not]
      rw [Finset.sum_add_distrib, H.loopless v, zero_add]
      have hsum_v1 : ∑ b ∈ valFinsetEmb v T, H.edgeMult v b = 1 := by
        simp only [valFinsetEmb, Function.Embedding.coeFn_mk, Finset.sum_map]
        rw [Finset.sum_eq_single x₀]
        · exact hx₀_edge
        · intro b hbT hne
          by_contra hpos
          have hadj : H.adj v b.1 := Nat.pos_of_ne_zero hpos
          exact hother b hne hadj (hTmem b hbT)
        · intro h; exact (h hx0T).elim
      have hsum_v2 : ∑ b ∈ valFinsetEmb v T, H.edgeMult b v = 1 := by
        have : ∑ b ∈ valFinsetEmb v T, H.edgeMult b v = ∑ b ∈ valFinsetEmb v T, H.edgeMult v b :=
          Finset.sum_congr rfl fun b _ => H.symm b v
        rw [this, hsum_v1]
      have hbody : ∑ a ∈ valFinsetEmb v T, ∑ b ∈ valFinsetEmb v T, H.edgeMult a b =
          ∑ a ∈ T, ∑ b ∈ T, Y.edgeMult a b := delGraph_edgeSum_map H v T
      omega
    · simp only [hx0T, ↓reduceIte]
      exact delGraph_edgeSum_map H v T
  have hcard_leaf : ∀ T : Finset {i : V // i ≠ v},
      (leafEmb v x₀ T).card = if x₀ ∈ T then T.card + 1 else T.card := by
    intro T; rw [leafEmb_apply]
    by_cases hx0T : x₀ ∈ T
    · simp only [hx0T, ↓reduceIte]
      have hv_not : v ∉ valFinsetEmb v T := by
        intro hmem; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hmem; exact b.2 hb
      rw [Finset.card_insert_of_notMem hv_not]; congr 1; exact Finset.card_map _
    · simp only [hx0T, ↓reduceIte]; exact Finset.card_map _
  have hact_eq : activeTrees H L p x = (activeTrees Y LY p η).map (leafEmb v x₀) := by
    ext T'
    simp only [Finset.mem_map]
    constructor
    · intro hT'
      have hcomp := activeTrees_subset_pairComponents H L p x hT'
      have hact := (Finset.mem_filter.mp hT').2
      obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
      have humem : p.mem (x.val u) := (Finset.mem_filter.mp huf).2
      let a : {i : V // i ≠ v} := if h : u = v then x₀ else ⟨u, h⟩
      have hcomp_u : compOf H L p x u = leafEmb v x₀ (compOf Y LY p η a) := by
        by_cases hu : u = v
        · subst hu; simp only [a, ↓reduceDIte, hcomp_v]; exact hcomp_eq x₀
        · simp only [a, hu, ↓reduceDIte]; exact hcomp_eq ⟨u, hu⟩
      have hamem : p.mem (η.val a) := by
        by_cases hu : u = v
        · simp only [a, hu, ↓reduceDIte]; exact hx₀_mem
        · simp only [a, hu, ↓reduceDIte]; simpa [x, hu] using humem
      refine ⟨compOf Y LY p η a, ?_, hcomp_u.symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨a, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hamem⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        have hTmem : ∀ b ∈ compOf Y LY p η a, p.mem (η.val b) := fun b hb => mem_compOf_mem_pair Y LY hamem hb
        rw [hcomp_u, hedgeSum_leaf _ hTmem, hcard_leaf] at h1
        have hpos_card : 1 ≤ (compOf Y LY p η a).card := Finset.card_pos.mpr ⟨a, mem_compOf_self Y LY p η a⟩
        split_ifs at h1 <;> omega
      · intro b hb
        have hb' : b.1 ∈ leafEmb v x₀ (compOf Y LY p η a) := by
          rw [leafEmb_apply]
          split_ifs
          · exact Finset.mem_insert_of_mem (Finset.mem_map_of_mem _ hb)
          · exact Finset.mem_map_of_mem _ hb
        exact hact.2 b.1 (hcomp_u ▸ hb')
    · rintro ⟨T, hT, rfl⟩
      have hcomp := activeTrees_subset_pairComponents Y LY p η hT
      have hact := (Finset.mem_filter.mp hT).2
      obtain ⟨a, haf, rfl⟩ := Finset.mem_image.mp hcomp
      have hamem : p.mem (η.val a) := (Finset.mem_filter.mp haf).2
      have hTmem : ∀ b ∈ compOf Y LY p η a, p.mem (η.val b) := fun b hb => mem_compOf_mem_pair Y LY hamem hb
      rw [activeTrees, Finset.mem_filter]
      refine ⟨?_, ?_, ?_⟩
      · rw [← hcomp_eq a]
        exact Finset.mem_image.mpr ⟨a.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, a.2] using hamem⟩, rfl⟩
      · rw [hedgeSum_leaf _ hTmem, hcard_leaf]
        have h1 : Y.edgeSum (compOf Y LY p η a) = 2 * ((compOf Y LY p η a).card - 1) := hact.1
        have hpos_card : 1 ≤ (compOf Y LY p η a).card := Finset.card_pos.mpr ⟨a, mem_compOf_self Y LY p η a⟩
        split_ifs <;> omega
      · intro u hu
        rw [leafEmb_apply] at hu
        split_ifs at hu with hx0T
        · rcases Finset.mem_insert.mp hu with rfl | hu'
          · rw [hv_full]; exact ⟨Finset.mem_univ _, Finset.mem_univ _⟩
          · obtain ⟨b, hb, rfl⟩ := Finset.mem_map.mp hu'; exact hact.2 b hb
        · obtain ⟨b, hb, rfl⟩ := Finset.mem_map.mp hu; exact hact.2 b hb
  have hnot_sing : {v} ∉ activeTrees H L p x := by
    intro hmem
    have hcomp := activeTrees_subset_pairComponents H L p x hmem
    have hx0_in : x₀.1 ∈ ({v} : Finset V) :=
      mem_pairComponents_closed H L hcomp (Finset.mem_singleton_self v)
        (by unfold MultiGraph.adj; omega) (by simpa [x, x₀.2] using hx₀_mem)
    exact x₀.2 (Finset.mem_singleton.mp hx0_in)
  have hpos_eq : posActiveTrees H L v p x = (activeTrees Y LY p η).map (leafEmb v x₀) := by
    unfold posActiveTrees; rw [Finset.erase_eq_of_notMem hnot_sing, hact_eq]
  let eT : {T // T ∈ activeTrees Y LY p η} ≃ {T' // T' ∈ posActiveTrees H L v p x} :=
    { toFun := fun T => ⟨leafEmb v x₀ T.1, hpos_eq.symm ▸ Finset.mem_map_of_mem _ T.2⟩
      invFun := fun T' => ⟨T'.1.preimage Subtype.val Subtype.val_injective.injOn, by
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (leafEmb v x₀) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, hT, hTeq⟩ := Finset.mem_map.mp hmem
        have : T'.1.preimage Subtype.val Subtype.val_injective.injOn = T := by
          ext b; rw [Finset.mem_preimage, ← hTeq, leafEmb_apply]
          split_ifs <;> simp [valFinsetEmb, b.2]
        rw [this]; exact hT⟩
      left_inv := fun T => by
        apply Subtype.ext; ext b; dsimp only; rw [Finset.mem_preimage, leafEmb_apply]
        split_ifs <;> simp [valFinsetEmb, b.2]
      right_inv := fun T' => by
        apply Subtype.ext
        have hmem : T'.1 ∈ (activeTrees Y LY p η).map (leafEmb v x₀) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
        have hpre : T'.1.preimage Subtype.val Subtype.val_injective.injOn = T := by
          ext b; rw [Finset.mem_preimage, ← hTeq, leafEmb_apply]
          split_ifs <;> simp [valFinsetEmb, b.2]
        change leafEmb v x₀ (T'.1.preimage Subtype.val Subtype.val_injective.injOn) = T'.1
        rw [hpre, hTeq] }
  have hmass_eq : ∀ T : {T // T ∈ activeTrees Y LY p η},
      treeMass w' (eT T).1 = treeMass (fun u => w' u.1) T.1 := by
    intro T
    change treeMass w' (leafEmb v x₀ T.1) = _
    rw [leafEmb_apply]
    by_cases hx0T : x₀ ∈ T.1
    · simp only [hx0T, ↓reduceIte]
      have hv_not : v ∉ valFinsetEmb v T.1 := by
        intro hmem; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hmem; exact b.2 hb
      unfold treeMass
      rw [Finset.sum_insert hv_not, hw'v, zero_add]
      exact delGraph_treeMass_map w' v T.1
    · simp only [hx0T, ↓reduceIte]; exact delGraph_treeMass_map w' v T.1
  have hres_compat : ∀ b : {T // T ∈ activeTrees Y LY p η} → Bool,
      restrictColoring H L v (posCubeMap H L v p x (b ∘ eT.symm)) = cubeMap Y LY p η b := by
    intro b; apply ListColoring.ext; intro u
    change (posCubeMap H L v p x (b ∘ eT.symm)).val u.1 = (cubeMap Y LY p η b).val u
    unfold posCubeMap flipTrees; dsimp only
    have hu_in_leaf : ∀ (T : Finset {i : V // i ≠ v}), u.1 ∈ leafEmb v x₀ T ↔ u ∈ T := by
      intro T; rw [leafEmb_apply]
      split_ifs <;> simp [valFinsetEmb, u.2]
    by_cases hu : ∃ T ∈ activeTrees Y LY p η, u ∈ T
    · obtain ⟨T, hT, huT⟩ := hu
      rw [cubeMap_val_mem Y LY p η b hT huT]
      have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T') ↔ b ⟨T, hT⟩ = true := by
        constructor
        · rintro ⟨T', hT'm, huT'⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hT'm
          obtain ⟨T'', hb'', rfl⟩ := hT'm
          have hT''_eq : eT.symm T'' = ⟨T, hT⟩ := by
            have hT''_map : T''.1 = leafEmb v x₀ (eT.symm T'').1 :=
              (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
            rw [hT''_map, hu_in_leaf] at huT'
            apply Subtype.ext
            by_contra hne
            exact Finset.disjoint_left.mp (activeTrees_disjoint Y LY (eT.symm T'').2 hT hne) huT' huT
          simpa [hT''_eq] using hb''
        · intro hb
          refine ⟨(eT ⟨T, hT⟩).1, Finset.mem_map.mpr ⟨eT ⟨T, hT⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, rfl⟩,
            (hu_in_leaf T).mpr huT⟩
          change b (eT.symm (eT ⟨T, hT⟩)) = true
          rwa [eT.symm_apply_apply]
      have hxv_u : x.val u.1 = η.val u := extendColoring_ne H L v η c hc u.2
      by_cases hb : b ⟨T, hT⟩ = true
      · simp only [hiff.mpr hb, hb, ↓reduceIte, hxv_u]
      · simp only [mt hiff.mp hb, hb, Bool.false_eq_true, ↓reduceIte, hxv_u]
    · push Not at hu
      rw [cubeMap_val_not_mem Y LY p η b hu]
      have hnot_ex : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T' := by
        rintro ⟨T', hT'm, huT'⟩
        simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Function.Embedding.coeFn_mk] at hT'm
        obtain ⟨T'', _, rfl⟩ := hT'm
        have hT''_map : T''.1 = leafEmb v x₀ (eT.symm T'').1 :=
          (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
        rw [hT''_map, hu_in_leaf] at huT'
        exact hu (eT.symm T'').1 (eT.symm T'').2 huT'
      simp only [hnot_ex, ↓reduceIte]
      exact extendColoring_ne H L v η c hc u.2
  have htr := pos_cube_transfer H L w' v p f₀ x Y LY (fun u => w' u.1) fY η eT
    hmass_eq (fun b => by rw [hf₀, hres_compat b])
  refine ⟨hpos_eq, htr.1, ?_⟩
  symm
  refine Fintype.sum_equiv eT _ _ (fun T => ?_)
  rw [htr.2 T]; rfl

/-! ### 5. Degree 0 and Degree 1 cases of Section 5.4 -/

/-- Spare change when deleting `v`: `spare H L u.1 = spare (delGraph H v) (delList L v) u - H.edgeMult v u.1`. -/
lemma spare_del_eq (H : MultiGraph V) (L : V → Finset (Fin 3)) (v : V) (u : {i : V // i ≠ v}) :
    spare H L u.1 = spare (delGraph H v) (delList L v) u - (H.edgeMult v u.1 : ℤ) := by
  unfold spare delList MultiGraph.deg
  have hdeg : ∑ w : V, H.edgeMult u.1 w = H.edgeMult v u.1 + ∑ w : {i : V // i ≠ v}, (delGraph H v).edgeMult u w := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ v), H.symm u.1 v]
    congr 1
    refine Finset.sum_bij (fun (w : V) hw => (⟨w, (Finset.mem_erase.mp hw).1⟩ : {i : V // i ≠ v}))
      (fun _ _ => Finset.mem_univ _) (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun w _ => ⟨w.1, Finset.mem_erase.mpr ⟨w.2, Finset.mem_univ _⟩, rfl⟩) (fun _ _ => rfl)
  rw [hdeg]; push_cast; ring

/-- Case `deg v = 0`: `σ = 3`, `Y'` empty, exact equality `pairPhiPos = 3 * pairPhi Y`! -/
lemma case_deg_zero (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ)
    (hdeg0 : H.deg v = 0) (hedge0 : ∀ u : {i : V // i ≠ v}, H.edgeMult v u.1 = 0)
    (f f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
        2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let Y := delGraph H v
  let LY := delList L v
  let wY : {i : V // i ≠ v} → ℝ := fun u => w' u.1
  have hσ3 : spare H L v = 3 := by unfold spare; rw [hv_full, hdeg0]; simp
  have havail_univ : ∀ η : ListColoring Y LY, availColors H L v η = Finset.univ := by
    intro η; ext c; simp only [availColors, hv_full, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
    intro u hadj; unfold MultiGraph.adj at hadj; rw [hedge0 u] at hadj; omega
  have hcard : ∀ η : ListColoring Y LY, ((availColors H L v η).card : ℝ) = (spare H L v : ℝ) := by
    intro η; rw [havail_univ η, hσ3]; simp
  let fY : ListColoring Y LY → ℝ := fun η =>
    f₀ (extendColoring H L v η 0 (by rw [havail_univ η]; exact Finset.mem_univ 0))
  have hf₀_eq : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x) := by
    intro x; apply hf₀_fiber; simp
  have hspare_eq : ∀ T : Finset {i : V // i ≠ v}, treeSpare H L (valFinsetEmb v T) = treeSpare Y LY T := by
    intro T; unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    apply Finset.sum_congr rfl; intro u _
    rw [spare_del_eq H L v u, hedge0 u]; simp; rfl
  have hpair_match : ∀ (p : ColorPair 3) (η : ListColoring Y LY) (c : Fin 3) (hc : c ∈ availColors H L v η),
      let x := extendColoring H L v η c hc
      pairOpPos H L w' v p f₀ x = pairOp Y LY wY p fY η ∧
      (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
          (treeSpare H L T'.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
              (fun b => f₀ (posCubeMap H L v p x b)) T') / ((2 : ℝ) ^ (posActiveTrees H L v p x).card) =
        (∑ T : {T // T ∈ activeTrees Y LY p η},
          (treeSpare Y LY T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
              (fun b => fY (cubeMap Y LY p η b)) T) / ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
    intro p η c hc x
    by_cases hpc : p.mem c
    · have h := v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c hc hpc
        (fun u hadj => by unfold MultiGraph.adj at hadj; rw [hedge0 u] at hadj; omega)
      refine ⟨h.2.1, ?_⟩
      rw [h.2.2, h.1, Finset.card_map]
      congr 1; apply Finset.sum_congr rfl; intro T _; rw [hspare_eq T.1]
    · have h := v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hpc
      refine ⟨h.2.1, ?_⟩
      rw [h.2.2, h.1, Finset.card_map]
      congr 1; apply Finset.sum_congr rfl; intro T _; rw [hspare_eq T.1]
  refine combine_fibers_no_Y' H L w w' v f f₀ (by omega) hfibers fY hcard
    (fun η c hc => Finset.sum_congr rfl fun p _ => (hpair_match p η c hc).1) ?_ (hIH_Y fY)
  have hphi_eq : phiPos H L w' v f₀ = (spare H L v : ℝ) * phi Y LY wY fY := by
    unfold phiPos phi pairPhiPos pairPhi pairWeightedSum cubeWeightedCurrent
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl; intro p _
    rw [sum_over_fibers H L v, Finset.mul_sum]
    apply Finset.sum_congr rfl; intro η _
    have hconst : ∀ c : {c // c ∈ availColors H L v η},
        (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
            (treeSpare H L T'.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
          ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card) =
        (∑ T : {T // T ∈ activeTrees Y LY p η},
            (treeSpare Y LY T.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
                (fun b => fY (cubeMap Y LY p η b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η).card) := fun c => (hpair_match p η c.1 c.2).2
    simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul, hcard η]
  exact hphi_eq.le

/-- Case `deg v = 1`: `σ = 2`, `Y'` empty, exact equality `pairPhiPos = 2 * pairPhi Y`! -/
lemma case_deg_one (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (hw'v : w' v = 0)
    (hdeg1 : H.deg v = 1) (x₀ : {i : V // i ≠ v}) (hx₀_edge : H.edgeMult v x₀.1 = 1)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → H.edgeMult v u.1 = 0)
    (f f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
        2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let Y := delGraph H v
  let LY := delList L v
  let wY : {i : V // i ≠ v} → ℝ := fun u => w' u.1
  have hσ2 : spare H L v = 2 := by unfold spare; rw [hv_full, hdeg1]; simp
  have havail_eq : ∀ η : ListColoring Y LY, availColors H L v η = Finset.univ.erase (η.val x₀) := by
    intro η; ext c
    simp only [availColors, hv_full, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_erase, and_true]
    constructor
    · intro h; exact h x₀ (by unfold MultiGraph.adj; omega)
    · intro hne u hadj
      have hux : u = x₀ := by
        by_contra hu; unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega
      subst hux; exact hne
  have hcard : ∀ η : ListColoring Y LY, ((availColors H L v η).card : ℝ) = (spare H L v : ℝ) := by
    intro η; rw [havail_eq η, Finset.card_erase_of_mem (Finset.mem_univ _), hσ2]; simp
  have havail_ne : ∀ η : ListColoring Y LY, (availColors H L v η).Nonempty := by
    intro η; rw [← Finset.card_pos]
    have h2 : (availColors H L v η).card = 2 := by
      rw [havail_eq η, Finset.card_erase_of_mem (Finset.mem_univ _)]; simp
    omega
  let fY : ListColoring Y LY → ℝ := fun η =>
    f₀ (extendColoring H L v η (havail_ne η).choose (havail_ne η).choose_spec)
  have hf₀_eq : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x) := by
    intro x; apply hf₀_fiber; simp
  have hspare_val : ∀ T : Finset {i : V // i ≠ v},
      treeSpare H L (valFinsetEmb v T) = treeSpare Y LY T - if x₀ ∈ T then 1 else 0 := by
    intro T; unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    have hpt : ∀ u ∈ T, spare H L u.1 = spare Y LY u - if u = x₀ then 1 else 0 := by
      intro u _; rw [spare_del_eq H L v u]
      by_cases hu : u = x₀
      · subst hu; simp [hx₀_edge]; rfl
      · simp [hu, hother u hu]; rfl
    rw [Finset.sum_congr rfl hpt, Finset.sum_sub_distrib]; simp
  have hspare_leaf : ∀ T : Finset {i : V // i ≠ v},
      treeSpare H L (leafEmb v x₀ T) = treeSpare Y LY T + if x₀ ∈ T then 1 else 0 := by
    intro T; rw [leafEmb_apply]
    by_cases hx0T : x₀ ∈ T
    · simp only [hx0T, ↓reduceIte]
      have hv_not : v ∉ valFinsetEmb v T := by
        intro hmem; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hmem; exact b.2 hb
      unfold treeSpare at *; rw [Finset.sum_insert hv_not, hσ2]
      have h1 := hspare_val T; simp only [hx0T, ↓reduceIte] at h1
      linarith
    · simp only [hx0T, ↓reduceIte, add_zero]
      have h1 := hspare_val T; simp only [hx0T, ↓reduceIte, sub_zero] at h1; exact h1
  have hpair_op : ∀ (p : ColorPair 3) (η : ListColoring Y LY) (c : Fin 3) (hc : c ∈ availColors H L v η),
      pairOpPos H L w' v p f₀ (extendColoring H L v η c hc) = pairOp Y LY wY p fY η := by
    intro p η c hc
    by_cases hpc : p.mem c
    · by_cases hx0p : p.mem (η.val x₀)
      · exact (v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c hc hpc x₀ hx₀_edge hx0p
          (fun u hne hadj => by unfold MultiGraph.adj at hadj; rw [hother u hne] at hadj; omega)).2.1
      · exact (v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c hc hpc
          (fun u hadj => by
            by_cases hu : u = x₀
            · subst hu; exact hx0p
            · unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega)).2.1
    · exact (v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hpc).2.1
  refine combine_fibers_no_Y' H L w w' v f f₀ (by omega) hfibers fY hcard
    (fun η c hc => Finset.sum_congr rfl fun p _ => hpair_op p η c hc) ?_ (hIH_Y fY)
  have hphi_eq : phiPos H L w' v f₀ = (spare H L v : ℝ) * phi Y LY wY fY := by
    unfold phiPos phi pairPhiPos pairPhi pairWeightedSum cubeWeightedCurrent
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl; intro p _
    rw [sum_over_fibers H L v, Finset.mul_sum]
    apply Finset.sum_congr rfl; intro η _
    by_cases hx0p : p.mem (η.val x₀)
    · -- `m = 1`: `availColors = {thirdColor p, p.swap (η.val x₀)}`.
      let c_out := thirdColor p
      let c_in := p.swap (η.val x₀)
      have hcout_ne : c_out ≠ η.val x₀ := by
        intro heq; dsimp only [c_out] at heq; exact thirdColor_not_mem p (heq ▸ hx0p)
      have hcin_ne : c_in ≠ η.val x₀ := p.swap_ne_self hx0p
      have hcout_mem : c_out ∈ availColors H L v η := by rw [havail_eq η]; exact Finset.mem_erase.mpr ⟨hcout_ne, Finset.mem_univ _⟩
      have hcin_mem : c_in ∈ availColors H L v η := by rw [havail_eq η]; exact Finset.mem_erase.mpr ⟨hcin_ne, Finset.mem_univ _⟩
      have hne_oi : (⟨c_out, hcout_mem⟩ : {c // c ∈ availColors H L v η}) ≠ ⟨c_in, hcin_mem⟩ := by
        intro h
        have hval : thirdColor p = c_in := congr_arg Subtype.val h
        exact thirdColor_not_mem p (hval ▸ (p.mem_swap_iff _).mpr hx0p)
      have huniv2 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) =
          {⟨c_out, hcout_mem⟩, ⟨c_in, hcin_mem⟩} := by
        ext c; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
        have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp (Eq.mp (congr_arg (c.1 ∈ ·) (havail_eq η)) c.2)).1
        by_cases hpc : p.mem c.1
        · right; apply Subtype.ext
          rcases hx0p with h1 | h2 <;> rcases hpc with h3 | h4
          · exact (hcne (h3.trans h1.symm)).elim
          · change c.1 = p.swap (η.val x₀); rw [h4, h1, p.swap_fst]
          · change c.1 = p.swap (η.val x₀); rw [h3, h2, p.swap_snd]
          · exact (hcne (h4.trans h2.symm)).elim
        · left; exact Subtype.ext (eq_thirdColor_of_not_mem p hpc)
      rw [huniv2, Finset.sum_pair hne_oi]
      have hout := v_outside_pair H L w' v p f₀ fY hf₀_eq η c_out hcout_mem (thirdColor_not_mem p)
      have hin := v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c_in hcin_mem ((p.mem_swap_iff _).mpr hx0p)
        x₀ hx₀_edge hx0p (fun u hne hadj => by unfold MultiGraph.adj at hadj; rw [hother u hne] at hadj; omega)
      rw [hout.2.2, hout.1, Finset.card_map, hin.2.2, hin.1, Finset.card_map, ← add_div,
        ← Finset.sum_add_distrib, hσ2]
      rw [mul_div_assoc', Finset.mul_sum]; congr 1
      apply Finset.sum_congr rfl; intro T _
      rw [hspare_val T.1, hspare_leaf T.1]; push_cast; ring
    · -- `m = 0`: both available colors are in `p`, and `x₀` is in NO active tree of `Y`!
      have hx0_not_in : ∀ T ∈ activeTrees Y LY p η, x₀ ∉ T := fun T hT hx0T =>
        hx0p (activeTrees_mem_pair Y LY hT hx0T)
      have hconst : ∀ c : {c // c ∈ availColors H L v η},
          (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
              (treeSpare H L T'.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                  (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
            ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card) =
          (∑ T : {T // T ∈ activeTrees Y LY p η},
              (treeSpare Y LY T.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
                  (fun b => fY (cubeMap Y LY p η b)) T) /
            ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
        intro c
        have hpc : p.mem c.1 := by
          have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp (Eq.mp (congr_arg (c.1 ∈ ·) (havail_eq η)) c.2)).1
          exact mem_pair_of_ne_third p (by rwa [← eq_thirdColor_of_not_mem p hx0p])
        have h := v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c.1 c.2 hpc
          (fun u hadj => by
            by_cases hu : u = x₀
            · subst hu; exact hx0p
            · unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega)
        rw [h.2.2, h.1, Finset.card_map]
        congr 1; apply Finset.sum_congr rfl; intro T _
        rw [hspare_val T.1]; simp only [hx0_not_in T.1 T.2, ↓reduceIte, sub_zero]; rfl
      simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_coe, nsmul_eq_mul, hcard η]
  exact hphi_eq.le

end CombineFibers

end ForestCurvature3
end Mod_ForestCurvature3B1

section Mod_ForestCurvature3B2

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature3

/-! ### Double-edge case (`deg v = 2`, `H.edgeMult v x₀.1 = 2`) -/

section DoubleEdge

variable {V : Type} [Fintype V] [DecidableEq V]

lemma compOf_eq_of_cubeRel {VY : Type*} [Fintype VY] [DecidableEq VY] {q : ℕ}
    (Y : MultiGraph VY) (LY : VY → Finset (Fin q)) {p : ColorPair q}
    {η₁ η₂ : ListColoring Y LY} (h : CubeRel Y LY p η₁ η₂) (u : VY) :
    compOf Y LY p η₂ u = compOf Y LY p η₁ u := by
  obtain ⟨S, hS, rfl⟩ := h
  unfold compOf; rw [pairGraph_flipTrees]

/-- Pinning vertex `x₀` to color `a` (empty list if `a ∉ LY x₀`). -/
def pinList {VY : Type} [DecidableEq VY] (LY : VY → Finset (Fin 3)) (x₀ : VY) (a : Fin 3) :
    VY → Finset (Fin 3) :=
  fun u => if u = x₀ then (if a ∈ LY x₀ then {a} else ∅) else LY u

lemma pinList_no2 {VY : Type} [DecidableEq VY] (LY : VY → Finset (Fin 3))
    (hno2 : ∀ u, (LY u).card ≠ 2) (x₀ : VY) (a : Fin 3) :
    ∀ u, (pinList LY x₀ a u).card ≠ 2 := by
  intro u; unfold pinList
  split_ifs <;> simp [hno2 u]

lemma pinList_full_le {VY : Type} [Fintype VY] [DecidableEq VY]
    (LY : VY → Finset (Fin 3)) (x₀ : VY) (a : Fin 3) :
    (Finset.univ.filter fun u => (pinList LY x₀ a u).card = 3).card ≤
      (Finset.univ.filter fun u => (LY u).card = 3).card := by
  apply Finset.card_le_card
  intro u hu
  have hu' : (pinList LY x₀ a u).card = 3 := (Finset.mem_filter.mp hu).2
  rw [Finset.mem_filter]; refine ⟨Finset.mem_univ _, ?_⟩
  unfold pinList at hu'
  by_cases h : u = x₀
  · subst h
    by_cases ha : a ∈ LY u
    · simp [ha] at hu'
    · simp [ha] at hu'
  · simpa [h] using hu'

/-- Restrict a coloring `η` of `(Y, LY)` to the pinned problem `(Y, pinList LY x₀ (η.val x₀))`. -/
def pinColoring {VY : Type} [DecidableEq VY] {Y : MultiGraph VY} {LY : VY → Finset (Fin 3)}
    (x₀ : VY) (η : ListColoring Y LY) : ListColoring Y (pinList LY x₀ (η.val x₀)) where
  val := η.val
  mem_list u := by
    unfold pinList
    by_cases hu : u = x₀
    · subst hu; simp [η.mem_list u]
    · simp [hu, η.mem_list u]
  proper := η.proper

/-- Lift a coloring of `(Y, pinList LY x₀ a)` back to `(Y, LY)`. -/
def unpinColoring {VY : Type} [DecidableEq VY] {Y : MultiGraph VY} {LY : VY → Finset (Fin 3)}
    (x₀ : VY) (a : Fin 3) (ζ : ListColoring Y (pinList LY x₀ a)) : ListColoring Y LY where
  val := ζ.val
  mem_list u := by
    have h := ζ.mem_list u
    unfold pinList at h
    by_cases hu : u = x₀
    · subst hu; simp only [↓reduceIte] at h
      split_ifs at h with ha
      · rw [Finset.mem_singleton.mp h]; exact ha
      · simp at h
    · simpa [hu] using h
  proper := ζ.proper

lemma unpinColoring_val_x0 {VY : Type} [DecidableEq VY] {Y : MultiGraph VY} {LY : VY → Finset (Fin 3)}
    (x₀ : VY) (a : Fin 3) (ζ : ListColoring Y (pinList LY x₀ a)) :
    ζ.val x₀ = a := by
  have h := ζ.mem_list x₀
  unfold pinList at h; simp only [↓reduceIte] at h
  split_ifs at h with ha
  · exact Finset.mem_singleton.mp h
  · simp at h

/-- Bijection between `ListColoring Y LY` and `Σ a : Fin 3, ListColoring Y (pinList LY x₀ a)`. -/
def pinSigmaEquiv {VY : Type} [DecidableEq VY] (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (x₀ : VY) : (Σ a : Fin 3, ListColoring Y (pinList LY x₀ a)) ≃ ListColoring Y LY where
  toFun s := unpinColoring x₀ s.1 s.2
  invFun η := ⟨η.val x₀, pinColoring x₀ η⟩
  left_inv s := by
    rcases s with ⟨a, ζ⟩
    have ha : (unpinColoring x₀ a ζ).val x₀ = a := unpinColoring_val_x0 x₀ a ζ
    refine Sigma.ext ha ?_
    have hheq : ∀ (b : Fin 3) (h : b = a) (z : ListColoring Y (pinList LY x₀ b)),
        (∀ u, z.val u = ζ.val u) → HEq z ζ := by
      rintro b rfl z hz; exact heq_of_eq (ListColoring.ext hz)
    exact hheq _ ha _ (fun _ => rfl)
  right_inv η := by apply ListColoring.ext; intro u; rfl

/-- Active trees of the pinned problem `(Y, pinList LY x₀ a)` at `ζ`:
identical to `activeTrees Y LY p (unpin ζ)` if `¬ p.mem a`, and with `compOf ... x₀` erased if `p.mem a`! -/
lemma pin_activeTrees {VY : Type} [Fintype VY] [DecidableEq VY]
    (Y : MultiGraph VY) (LY : VY → Finset (Fin 3)) (x₀ : VY) (a : Fin 3)
    (p : ColorPair 3) (ζ : ListColoring Y (pinList LY x₀ a)) :
    let η := unpinColoring x₀ a ζ
    activeTrees Y (pinList LY x₀ a) p ζ =
      if p.mem a then (activeTrees Y LY p η).erase (compOf Y LY p η x₀)
      else activeTrees Y LY p η := by
  intro η
  have hpg : pairGraph Y (pinList LY x₀ a) p ζ = pairGraph Y LY p η := rfl
  have hcomp_eq : ∀ u, compOf Y (pinList LY x₀ a) p ζ u = compOf Y LY p η u := fun _ => rfl
  have hpc_eq : pairComponents Y (pinList LY x₀ a) p ζ = pairComponents Y LY p η := rfl
  have hζx0 : ζ.val x₀ = a := unpinColoring_val_x0 x₀ a ζ
  have hnot_list_x0 : ¬ (p.1.1 ∈ pinList LY x₀ a x₀ ∧ p.1.2 ∈ pinList LY x₀ a x₀) := by
    rintro ⟨h1, h2⟩
    unfold pinList at h1 h2; simp only [↓reduceIte] at h1 h2
    split_ifs at h1 h2
    · exact p.ne ((Finset.mem_singleton.mp h1).trans (Finset.mem_singleton.mp h2).symm)
    · simp at h1
  ext T
  by_cases hpa : p.mem a
  · simp only [hpa, ↓reduceIte, Finset.mem_erase]
    simp only [activeTrees, Finset.mem_filter, hpc_eq]
    constructor
    · rintro ⟨hTpc, hTedge, hTlist⟩
      have hx0_not : x₀ ∉ T := fun hx0 => hnot_list_x0 (hTlist x₀ hx0)
      refine ⟨fun heq => hx0_not (heq ▸ mem_compOf_self Y LY p η x₀), hTpc, hTedge, fun u hu => ?_⟩
      have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
      simpa [pinList, hne] using hTlist u hu
    · rintro ⟨hTne, hTpc, hTedge, hTlist⟩
      have hx0_not : x₀ ∉ T := by
        intro hx0
        have hcomp_x0 : compOf Y LY p η x₀ ∈ pairComponents Y LY p η :=
          Finset.mem_image.mpr ⟨x₀, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hζx0.symm ▸ hpa⟩, rfl⟩
        exact Finset.disjoint_left.mp (pairComponents_disjoint Y LY hTpc hcomp_x0 hTne)
          hx0 (mem_compOf_self Y LY p η x₀)
      refine ⟨hTpc, hTedge, fun u hu => ?_⟩
      have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
      simpa [pinList, hne] using hTlist u hu
  · simp only [hpa, ↓reduceIte]
    simp only [activeTrees, Finset.mem_filter, hpc_eq]
    constructor
    · rintro ⟨hTpc, hTedge, hTlist⟩
      have hx0_not : x₀ ∉ T := fun hx0 => hpa (hζx0 ▸ mem_pairComponents_mem_pair Y LY hTpc hx0)
      refine ⟨hTpc, hTedge, fun u hu => ?_⟩
      have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
      simpa [pinList, hne] using hTlist u hu
    · rintro ⟨hTpc, hTedge, hTlist⟩
      have hx0_not : x₀ ∉ T := fun hx0 => hpa (hζx0 ▸ mem_pairComponents_mem_pair Y LY hTpc hx0)
      refine ⟨hTpc, hTedge, fun u hu => ?_⟩
      have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
      simpa [pinList, hne] using hTlist u hu

/-- `unpinColoring` commutes with `cubeMap` when `activeTrees` match via `hsub`. -/
lemma unpin_cubeMap_eq {VY : Type} [Fintype VY] [DecidableEq VY]
    (Y : MultiGraph VY) (LY : VY → Finset (Fin 3)) (x₀ : VY) (a : Fin 3)
    (p : ColorPair 3) (ζ : ListColoring Y (pinList LY x₀ a))
    (b : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} → Bool)
    (b' : {T // T ∈ activeTrees Y LY p (unpinColoring x₀ a ζ)} → Bool)
    (hb : ∀ T (h1 : T ∈ activeTrees Y (pinList LY x₀ a) p ζ)
        (h2 : T ∈ activeTrees Y LY p (unpinColoring x₀ a ζ)), b ⟨T, h1⟩ = b' ⟨T, h2⟩)
    (hb0 : ∀ T (h2 : T ∈ activeTrees Y LY p (unpinColoring x₀ a ζ)),
        T ∉ activeTrees Y (pinList LY x₀ a) p ζ → b' ⟨T, h2⟩ = false) :
    unpinColoring x₀ a (cubeMap Y (pinList LY x₀ a) p ζ b) =
      cubeMap Y LY p (unpinColoring x₀ a ζ) b' := by
  let η := unpinColoring x₀ a ζ
  have hsub : activeTrees Y (pinList LY x₀ a) p ζ ⊆ activeTrees Y LY p η := by
    rw [pin_activeTrees]; split_ifs
    · exact Finset.erase_subset _ _
    · exact Finset.Subset.refl _
  apply ListColoring.ext; intro u
  change (cubeMap Y (pinList LY x₀ a) p ζ b).val u = (cubeMap Y LY p η b').val u
  by_cases hu : ∃ T ∈ activeTrees Y (pinList LY x₀ a) p ζ, u ∈ T
  · obtain ⟨T, hT, huT⟩ := hu
    have hT' : T ∈ activeTrees Y LY p η := hsub hT
    rw [cubeMap_val_mem Y (pinList LY x₀ a) p ζ b hT huT,
      cubeMap_val_mem Y LY p η b' hT' huT, hb T hT hT']; rfl
  · push Not at hu
    rw [cubeMap_val_not_mem Y (pinList LY x₀ a) p ζ b hu]
    by_cases hu' : ∃ T ∈ activeTrees Y LY p η, u ∈ T
    · obtain ⟨T, hT', huT'⟩ := hu'
      rw [cubeMap_val_mem Y LY p η b' hT' huT']
      have hnot : T ∉ activeTrees Y (pinList LY x₀ a) p ζ := fun h => hu T h huT'
      rw [hb0 T hT' hnot]; rfl
    · push Not at hu'
      rw [cubeMap_val_not_mem Y LY p η b' hu']; rfl

/-- When `¬ p.mem a`, the pinned problem `(Y, pinList LY x₀ a)` has the exact same `pairOp` and
`cubeWeightedCurrent` as `(Y, LY)` at `ζ`! -/
lemma pin_match_outside {VY : Type} [Fintype VY] [DecidableEq VY]
    (Y : MultiGraph VY) (LY : VY → Finset (Fin 3)) (wY : VY → ℝ)
    (x₀ : VY) (a : Fin 3) (p : ColorPair 3) (hpa : ¬ p.mem a)
    (fY : ListColoring Y LY → ℝ) (ζ : ListColoring Y (pinList LY x₀ a)) :
    let η := unpinColoring x₀ a ζ
    let fPin : ListColoring Y (pinList LY x₀ a) → ℝ := fun z => fY (unpinColoring x₀ a z)
    pairOp Y (pinList LY x₀ a) wY p fPin ζ = pairOp Y LY wY p fY η ∧
    cubeWeightedCurrent Y (pinList LY x₀ a) wY p (fun T => (treeSpare Y (pinList LY x₀ a) T : ℝ)) fPin ζ =
      cubeWeightedCurrent Y LY wY p (fun T => (treeSpare Y LY T : ℝ)) fY η := by
  intro η fPin
  have hact : activeTrees Y (pinList LY x₀ a) p ζ = activeTrees Y LY p η := by
    rw [pin_activeTrees]; simp [hpa]; rfl
  let e : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} ≃ {T // T ∈ activeTrees Y LY p η} :=
    { toFun := fun T => ⟨T.1, hact ▸ T.2⟩
      invFun := fun T => ⟨T.1, hact.symm ▸ T.2⟩
      left_inv := fun ⟨_, _⟩ => rfl
      right_inv := fun ⟨_, _⟩ => rfl }
  have he_val : ∀ T, (e T).1 = T.1 := fun _ => rfl
  have he_symm_val : ∀ T, (e.symm T).1 = T.1 := fun _ => rfl
  have hmass : (fun T : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} => treeMass wY T.1) =
      (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1) ∘ e :=
    funext fun T => congr_arg (treeMass wY) (he_val T).symm
  have hfunc : (fun b : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} → Bool =>
        fPin (cubeMap Y (pinList LY x₀ a) p ζ b)) =
      fun b => (fun b' => fY (cubeMap Y LY p η b')) (b ∘ e.symm) := by
    ext b
    apply congr_arg fY
    exact unpin_cubeMap_eq Y LY x₀ a p ζ b (b ∘ e.symm)
      (fun T h1 h2 => congr_arg b (Subtype.ext (he_symm_val ⟨T, h2⟩).symm))
      (fun T h2 hnot => (hnot (hact.symm ▸ h2)).elim)
  have hζx0 : ζ.val x₀ = a := unpinColoring_val_x0 x₀ a ζ
  constructor
  · unfold pairOp; rw [hmass, hfunc]
    have hreind := BooleanCube.cubeOp_reindex e
      (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1)
      (fun b' => fY (cubeMap Y LY p η b')) (fun _ => false)
    rw [hreind]; rfl
  · unfold cubeWeightedCurrent
    refine Fintype.sum_equiv e _ _ (fun T => ?_)
    have hx0_not : x₀ ∉ T.1 := fun hx0 => hpa (hζx0 ▸ activeTrees_mem_pair Y (pinList LY x₀ a) T.2 hx0)
    have hsp : treeSpare Y (pinList LY x₀ a) T.1 = treeSpare Y LY (e T).1 := by
      rw [he_val T]; unfold treeSpare
      apply Finset.sum_congr rfl; intro u hu
      have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
      unfold spare pinList; simp [hne]
    dsimp only; rw [hsp, hmass, hfunc]
    have hreind := BooleanCube.cubeCurrent_reindex e
      (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1)
      (fun b' => fY (cubeMap Y LY p η b')) T
    rw [hreind]

/-- Configuration 4a (double edge): `v` has color inside `p` (`p.mem c`),
`H.edgeMult v x₀.1 = 2`, `p.mem (η.val x₀)`, and `v` has no other neighbor.
Then the 2-cycle `(v, x₀)` freezes `K_{x₀}`, so `posActiveTrees H L v p (ext η c)` matches
`activeTrees Y (pinList LY x₀ (η.val x₀)) p (pin η)` identically! -/
lemma v_double_edge_in_pair (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w' : V → ℝ) (v : V) (p : ColorPair 3)
    (f₀ : ListColoring H L → ℝ) (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hf₀ : ∀ x, f₀ x = fY (restrictColoring H L v x))
    (η : ListColoring (delGraph H v) (delList L v))
    (c : Fin 3) (hc : c ∈ availColors H L v η) (hmem : p.mem c)
    (x₀ : {i : V // i ≠ v}) (hx₀_edge : H.edgeMult v x₀.1 = 2)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → H.edgeMult v u.1 = 0)
    (hx₀_mem : p.mem (η.val x₀)) :
    let Y := delGraph H v
    let LY := delList L v
    let a := η.val x₀
    let ζ := pinColoring x₀ η
    let fPin : ListColoring Y (pinList LY x₀ a) → ℝ := fun z => fY (unpinColoring x₀ a z)
    let x := extendColoring H L v η c hc
    posActiveTrees H L v p x = (activeTrees Y (pinList LY x₀ a) p ζ).map (valFinsetEmb v) ∧
    pairOpPos H L w' v p f₀ x = pairOp Y (pinList LY x₀ a) (fun u => w' u.1) p fPin ζ ∧
    (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
        (treeSpare H L T'.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
            (fun b => f₀ (posCubeMap H L v p x b)) T') =
      ∑ T : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ},
        (treeSpare Y (pinList LY x₀ a) T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T => treeMass (fun u => w' u.1) T.1)
            (fun b => fPin (cubeMap Y (pinList LY x₀ a) p ζ b)) T := by
  intro Y LY a ζ fPin x
  have hv_adj_only : ∀ u : V, (pairGraph H L p x).Adj v u ↔ u = x₀.1 := by
    intro u; constructor
    · intro hadj
      have huv : u ≠ v := (H.ne_of_adj hadj.1).symm
      by_contra hne
      have h0 : H.edgeMult v u = 0 := hother ⟨u, huv⟩ (fun h => hne (congr_arg Subtype.val h))
      have hpos : 0 < H.edgeMult v u := hadj.1
      omega
    · rintro rfl
      refine ⟨by unfold MultiGraph.adj; omega, ?_, ?_⟩
      · simpa [x] using hmem
      · simpa [x, x₀.2] using hx₀_mem
  have hv_reach_x0 : (pairGraph H L p x).Reachable v x₀.1 :=
    SimpleGraph.Adj.reachable ((hv_adj_only x₀.1).mpr rfl)
  have hreach_iff : ∀ u₁ u₂ : {i : V // i ≠ v},
      (pairGraph H L p x).Reachable u₁.1 u₂.1 ↔ (pairGraph Y LY p η).Reachable u₁ u₂ := by
    intro u₁ u₂; constructor
    · rintro ⟨wk⟩
      have hwalk : ∀ n : ℕ, ∀ {s t : V} (wk : (pairGraph H L p x).Walk s t), wk.length ≤ n →
          ∀ (a' b' : {i : V // i ≠ v}), s = a'.1 → t = b'.1 → (pairGraph Y LY p η).Reachable a' b' := by
        intro n; induction n with
        | zero =>
          intro s t wk hlen a' b' hs ht
          cases wk with
          | nil => have : a' = b' := Subtype.ext (hs.symm.trans ht); subst this; exact SimpleGraph.Reachable.refl _
          | cons _ _ => simp at hlen
        | succ n ih =>
          intro s t wk hlen a' b' hs ht
          cases wk with
          | nil => have : a' = b' := Subtype.ext (hs.symm.trans ht); subst this; exact SimpleGraph.Reachable.refl _
          | @cons _ m _ hadj wk' =>
            subst hs; simp only [SimpleGraph.Walk.length_cons, Nat.succ_le_succ_iff] at hlen
            by_cases hm : m = v
            · subst hm
              have ha'x0 : a' = x₀ := Subtype.ext ((hv_adj_only a'.1).mp hadj.symm)
              rw [ha'x0]
              cases wk' with
              | nil => exact (b'.2 ht.symm).elim
              | @cons _ m₂ _ hadj2 wk'' =>
                have hm2x0 : m₂ = x₀.1 := (hv_adj_only m₂).mp hadj2
                have hlen'' : wk''.length ≤ n := by simp only [SimpleGraph.Walk.length_cons] at hlen; omega
                exact ih wk'' hlen'' x₀ b' hm2x0 ht
            · have hadj' : (pairGraph Y LY p η).Adj a' ⟨m, hm⟩ := by
                refine ⟨hadj.1, ?_, ?_⟩
                · simpa [x, a'.2] using hadj.2.1
                · simpa [x, hm] using hadj.2.2
              exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj')
                (ih wk' hlen ⟨m, hm⟩ b' rfl ht)
      exact hwalk wk.length wk le_rfl u₁ u₂ rfl rfl
    · rintro ⟨wk⟩
      induction wk with
      | nil => exact SimpleGraph.Reachable.refl _
      | @cons s m t hadj _ ih =>
        have hadj' : (pairGraph H L p x).Adj s.1 m.1 := by
          refine ⟨hadj.1, ?_, ?_⟩
          · simpa [x, s.2] using hadj.2.1
          · simpa [x, m.2] using hadj.2.2
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hcomp_v : compOf H L p x v = compOf H L p x x₀.1 := by
    ext u; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun hr => hv_reach_x0.symm.trans hr, fun hr => hv_reach_x0.trans hr⟩
  have hcomp_eq : ∀ u : {i : V // i ≠ v}, compOf H L p x u.1 = leafEmb v x₀ (compOf Y LY p η u) := by
    intro u; ext w
    rw [leafEmb_apply]
    by_cases hx0_in : x₀ ∈ compOf Y LY p η u
    · simp only [hx0_in, ↓reduceIte, Finset.mem_insert, valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map]
      simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hx0_in ⊢
      by_cases hw : w = v
      · subst hw; simp only [true_or, iff_true]
        exact ((hreach_iff u x₀).mpr hx0_in).trans hv_reach_x0.symm
      · simp only [hw, false_or]
        constructor
        · intro hr; exact ⟨⟨w, hw⟩, (hreach_iff u ⟨w, hw⟩).mp hr, rfl⟩
        · rintro ⟨b, hr, rfl⟩; exact (hreach_iff u b).mpr hr
    · simp only [hx0_in, ↓reduceIte, valFinsetEmb, Function.Embedding.coeFn_mk, Finset.mem_map]
      simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and] at hx0_in ⊢
      by_cases hw : w = v
      · subst hw
        constructor
        · intro hr; exact (hx0_in ((hreach_iff u x₀).mp (hr.trans hv_reach_x0))).elim
        · rintro ⟨b, _, hb⟩; exact (b.2 hb).elim
      · constructor
        · intro hr; exact ⟨⟨w, hw⟩, (hreach_iff u ⟨w, hw⟩).mp hr, rfl⟩
        · rintro ⟨b, hr, rfl⟩; exact (hreach_iff u b).mpr hr
  -- The component of `x₀` in `H` has a double edge `(v, x₀)`, so `edgeSum > 2 * (card - 1)` (NOT a tree!).
  have hx0_comp_not_tree : H.edgeSum (compOf H L p x x₀.1) ≠ 2 * ((compOf H L p x x₀.1).card - 1) := by
    let K := compOf Y LY p η x₀
    have hx0K : x₀ ∈ K := mem_compOf_self Y LY p η x₀
    have hKx0_eq : compOf H L p x x₀.1 = insert v (valFinsetEmb v K) := by
      rw [hcomp_eq x₀, leafEmb_apply]; change (if x₀ ∈ K then _ else _) = _; simp [hx0K]; rfl
    have hv_not : v ∉ valFinsetEmb v K := by
      intro hmem; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hmem; exact b.2 hb
    have hcard_eq : (compOf H L p x x₀.1).card = K.card + 1 := by
      rw [hKx0_eq, Finset.card_insert_of_notMem hv_not]; congr 1; exact Finset.card_map _
    have hedge_eq : H.edgeSum (compOf H L p x x₀.1) = Y.edgeSum K + 4 := by
      rw [hKx0_eq]; unfold MultiGraph.edgeSum
      rw [Finset.sum_insert hv_not]
      simp_rw [Finset.sum_insert hv_not]
      rw [Finset.sum_add_distrib, H.loopless v, zero_add]
      have hs1 : ∑ b ∈ valFinsetEmb v K, H.edgeMult v b = 2 := by
        simp only [valFinsetEmb, Function.Embedding.coeFn_mk, Finset.sum_map]
        rw [Finset.sum_eq_single x₀]
        · exact hx₀_edge
        · intro b _ hne; exact hother b hne
        · intro h; exact (h hx0K).elim
      have hs2 : ∑ b ∈ valFinsetEmb v K, H.edgeMult b v = 2 := by
        have : ∑ b ∈ valFinsetEmb v K, H.edgeMult b v = ∑ b ∈ valFinsetEmb v K, H.edgeMult v b :=
          Finset.sum_congr rfl fun b _ => H.symm b v
        rw [this, hs1]
      have hbody : ∑ s ∈ valFinsetEmb v K, ∑ t ∈ valFinsetEmb v K, H.edgeMult s t =
          ∑ s ∈ K, ∑ t ∈ K, Y.edgeMult s t := delGraph_edgeSum_map H v K
      omega
    have hge : 2 * (K.card - 1) ≤ Y.edgeSum K := compOf_edgeSum_ge Y LY p η x₀
    have hKpos : 1 ≤ K.card := Finset.card_pos.mpr ⟨x₀, hx0K⟩
    omega
  have hpin_act : activeTrees Y (pinList LY x₀ a) p ζ = (activeTrees Y LY p η).erase (compOf Y LY p η x₀) := by
    have h := pin_activeTrees Y LY x₀ a p ζ
    dsimp only at h
    have hunpin : unpinColoring x₀ a ζ = η := by apply ListColoring.ext; intro u; rfl
    rw [hunpin] at h
    simpa [a, hx₀_mem] using h
  have hact_eq : activeTrees H L p x = (activeTrees Y (pinList LY x₀ a) p ζ).map (valFinsetEmb v) := by
    rw [hpin_act]; ext T'
    simp only [Finset.mem_map, Finset.mem_erase]
    constructor
    · intro hT'
      have hcomp := activeTrees_subset_pairComponents H L p x hT'
      have hact := (Finset.mem_filter.mp hT').2
      obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
      have humem : p.mem (x.val u) := (Finset.mem_filter.mp huf).2
      have hune : u ≠ v := fun heq => hx0_comp_not_tree (by rw [← hcomp_v, ← heq]; exact hact.1)
      let b : {i : V // i ≠ v} := ⟨u, hune⟩
      have hb_not_x0 : x₀ ∉ compOf Y LY p η b := by
        intro hx0in
        have hce : compOf H L p x b.1 = compOf H L p x x₀.1 := by
          ext w; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
          have hr : (pairGraph H L p x).Reachable b.1 x₀.1 :=
            (hreach_iff b x₀).mpr (Finset.mem_filter.mp hx0in).2
          exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
        exact hx0_comp_not_tree (hce ▸ hact.1)
      have hcomp_b : compOf H L p x u = valFinsetEmb v (compOf Y LY p η b) := by
        change compOf H L p x b.1 = _; rw [hcomp_eq b, leafEmb_apply]; simp [hb_not_x0]
      refine ⟨compOf Y LY p η b, ⟨fun heq => hb_not_x0 (heq ▸ mem_compOf_self Y LY p η x₀), ?_⟩, hcomp_b.symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨b, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, hune] using humem⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        rw [hcomp_b, delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η b)).card = (compOf Y LY p η b).card from Finset.card_map _] at h1
        exact h1
      · intro w hw; exact hact.2 w.1 (by rw [hcomp_b]; exact Finset.mem_map_of_mem _ hw)
    · rintro ⟨T, ⟨hTne, hT⟩, rfl⟩
      have hcomp := activeTrees_subset_pairComponents Y LY p η hT
      have hact := (Finset.mem_filter.mp hT).2
      obtain ⟨b, hbf, rfl⟩ := Finset.mem_image.mp hcomp
      have hbmem : p.mem (η.val b) := (Finset.mem_filter.mp hbf).2
      have hx0_not : x₀ ∉ compOf Y LY p η b := by
        intro hx0in
        have hcomp_x0 : compOf Y LY p η x₀ ∈ pairComponents Y LY p η :=
          Finset.mem_image.mpr ⟨x₀, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hx₀_mem⟩, rfl⟩
        exact Finset.disjoint_left.mp (pairComponents_disjoint Y LY hcomp hcomp_x0 hTne)
          hx0in (mem_compOf_self Y LY p η x₀)
      have hcomp_b : compOf H L p x b.1 = valFinsetEmb v (compOf Y LY p η b) := by
        rw [hcomp_eq b, leafEmb_apply]; simp [hx0_not]
      rw [activeTrees, Finset.mem_filter]
      refine ⟨?_, ?_, ?_⟩
      · rw [← hcomp_b]
        exact Finset.mem_image.mpr ⟨b.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa [x, b.2] using hbmem⟩, rfl⟩
      · rw [delGraph_edgeSum_map, show (valFinsetEmb v (compOf Y LY p η b)).card = (compOf Y LY p η b).card from Finset.card_map _]
        exact hact.1
      · intro u hu; obtain ⟨w, hw, rfl⟩ := Finset.mem_map.mp hu; exact hact.2 w hw
  have hnot_sing : {v} ∉ activeTrees H L p x := by
    intro hmem
    rw [hact_eq] at hmem
    obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
    have hv : v ∈ valFinsetEmb v T := hTeq.symm ▸ Finset.mem_singleton_self v
    obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hv
    exact b.2 hb
  have hpos_eq : posActiveTrees H L v p x = (activeTrees Y (pinList LY x₀ a) p ζ).map (valFinsetEmb v) := by
    unfold posActiveTrees; rw [Finset.erase_eq_of_notMem hnot_sing, hact_eq]
  let eT : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} ≃ {T' // T' ∈ posActiveTrees H L v p x} :=
    { toFun := fun T => ⟨valFinsetEmb v T.1, hpos_eq.symm ▸ Finset.mem_map_of_mem _ T.2⟩
      invFun := fun T' => ⟨T'.1.preimage Subtype.val Subtype.val_injective.injOn, by
        have hmem : T'.1 ∈ (activeTrees Y (pinList LY x₀ a) p ζ).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, hT, hTeq⟩ := Finset.mem_map.mp hmem
        have : T'.1.preimage Subtype.val Subtype.val_injective.injOn = T := by
          ext b; rw [Finset.mem_preimage, ← hTeq]; simp [valFinsetEmb]
        rw [this]; exact hT⟩
      left_inv := fun T => by apply Subtype.ext; ext b; simp [valFinsetEmb]
      right_inv := fun T' => by
        apply Subtype.ext
        have hmem : T'.1 ∈ (activeTrees Y (pinList LY x₀ a) p ζ).map (valFinsetEmb v) :=
          Eq.mp (congr_arg (T'.1 ∈ ·) hpos_eq) T'.2
        obtain ⟨T, _, hTeq⟩ := Finset.mem_map.mp hmem
        change valFinsetEmb v (T'.1.preimage Subtype.val Subtype.val_injective.injOn) = T'.1
        rw [← hTeq]; ext u
        by_cases hu : u = v
        · subst hu; simp [valFinsetEmb]
        · simp [valFinsetEmb, hu] }
  have hres_compat : ∀ b : {T // T ∈ activeTrees Y (pinList LY x₀ a) p ζ} → Bool,
      restrictColoring H L v (posCubeMap H L v p x (b ∘ eT.symm)) =
        unpinColoring x₀ a (cubeMap Y (pinList LY x₀ a) p ζ b) := by
    intro b; apply ListColoring.ext; intro u
    change (posCubeMap H L v p x (b ∘ eT.symm)).val u.1 = (cubeMap Y (pinList LY x₀ a) p ζ b).val u
    unfold posCubeMap flipTrees; dsimp only
    by_cases hu : ∃ T ∈ activeTrees Y (pinList LY x₀ a) p ζ, u ∈ T
    · obtain ⟨T, hT, huT⟩ := hu
      rw [cubeMap_val_mem Y (pinList LY x₀ a) p ζ b hT huT]
      have hiff : (∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T') ↔ b ⟨T, hT⟩ = true := by
        constructor
        · rintro ⟨T', hT'm, huT'⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hT'm
          obtain ⟨T'', hb'', rfl⟩ := hT'm
          have hT''_eq : eT.symm T'' = ⟨T, hT⟩ := by
            have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 :=
              (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
            rw [hT''_map] at huT'
            obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
            have hu'u : u' = u := Subtype.ext hu'eq
            subst hu'u
            apply Subtype.ext
            by_contra hne
            exact Finset.disjoint_left.mp
              (activeTrees_disjoint Y (pinList LY x₀ a) (eT.symm T'').2 hT hne) hu' huT
          simpa [hT''_eq] using hb''
        · intro hb
          refine ⟨(eT ⟨T, hT⟩).1, Finset.mem_map.mpr ⟨eT ⟨T, hT⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, rfl⟩,
            Finset.mem_map_of_mem _ huT⟩
          change b (eT.symm (eT ⟨T, hT⟩)) = true
          rwa [eT.symm_apply_apply]
      have hxv_u : x.val u.1 = ζ.val u := extendColoring_ne H L v η c hc u.2
      by_cases hb : b ⟨T, hT⟩ = true
      · simp only [hiff.mpr hb, hb, ↓reduceIte, hxv_u]
      · simp only [mt hiff.mp hb, hb, Bool.false_eq_true, ↓reduceIte, hxv_u]
    · push Not at hu
      rw [cubeMap_val_not_mem Y (pinList LY x₀ a) p ζ b hu]
      have hnot_ex : ¬ ∃ T' ∈ (Finset.univ.filter fun T' : {T' // T' ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T' = true).map
          ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T' := by
        rintro ⟨T', hT'm, huT'⟩
        simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Function.Embedding.coeFn_mk] at hT'm
        obtain ⟨T'', _, rfl⟩ := hT'm
        have hT''_map : T''.1 = valFinsetEmb v (eT.symm T'').1 :=
          (congr_arg Subtype.val (eT.apply_symm_apply T'')).symm
        rw [hT''_map] at huT'
        obtain ⟨u', hu', hu'eq⟩ := Finset.mem_map.mp huT'
        exact hu (eT.symm T'').1 (eT.symm T'').2 ((Subtype.ext hu'eq : u' = u) ▸ hu')
      simp only [hnot_ex, ↓reduceIte]
      exact extendColoring_ne H L v η c hc u.2
  have htr := pos_cube_transfer H L w' v p f₀ x Y (pinList LY x₀ a) (fun u => w' u.1) fPin ζ eT
    (fun T => delGraph_treeMass_map w' v T.1)
    (fun b => by rw [hf₀, hres_compat b])
  refine ⟨hpos_eq, htr.1, ?_⟩
  symm
  refine Fintype.sum_equiv eT _ _ (fun T => ?_)
  rw [htr.2 T]
  -- Since `T ∈ activeTrees Y (pinList LY x₀ a) p ζ`, `x₀ ∉ T`, so `treeSpare H L (valFinsetEmb v T) = treeSpare Y (pinList ...) T`!
  have hx0_not : x₀ ∉ T.1 := by
    intro hx0
    have hact_T := (Finset.mem_filter.mp T.2).2.2 x₀ hx0
    unfold pinList at hact_T; simp only [↓reduceIte] at hact_T
    split_ifs at hact_T
    · exact p.ne ((Finset.mem_singleton.mp hact_T.1).trans (Finset.mem_singleton.mp hact_T.2).symm)
    · simp at hact_T
  have hsp : treeSpare H L (eT T).1 = treeSpare Y (pinList LY x₀ a) T.1 := by
    change treeSpare H L (valFinsetEmb v T.1) = _
    unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    apply Finset.sum_congr rfl; intro u hu
    have hne : u ≠ x₀ := fun h => hx0_not (h ▸ hu)
    rw [spare_del_eq H L v u, hother u hne]
    unfold spare pinList; simp [hne]; rfl
  rw [hsp]

/-- Cube-level Lemma 5.2(i) freeze bound for pinning vertex `x₀` to its color on a `p`-cube `O` of `Y`. -/
lemma pin_cube_freeze_bound {VY : Type} [Fintype VY] [DecidableEq VY]
    (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (wY : VY → ℝ) (hwYpos : ∀ u, 0 < wY u) (hwYli : LinearIndependent ℚ wY)
    (x₀ : VY) (p : ColorPair 3) (fY : ListColoring Y LY → ℝ)
    (O : {O // O ∈ cubes Y LY p}) :
    let dp : ListColoring Y LY → ℝ := fun η =>
      pairOp Y (pinList LY x₀ (η.val x₀)) wY p (fun z => fY (unpinColoring x₀ (η.val x₀) z)) (pinColoring x₀ η) -
        pairOp Y LY wY p fY η
    2 * ∑ η ∈ O.1, dp η ^ 2 ≤
      ∑ η ∈ O.1,
        (∑ T : {T // T ∈ activeTrees Y LY p η},
          (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
  intro dp
  let η₀ := modeRep Y LY p O
  have hO_eq : O.1 = cubeOf Y LY p η₀ := cube_eq_modeRep Y LY p O
  let K := compOf Y LY p η₀ x₀
  -- Helper: RHS equals `if K ∈ activeTrees Y LY p η₀ then 2 * cubeCurrent Y η₀ K else 0`.
  have hrhs_val : (∑ η ∈ O.1,
        (∑ T : {T // T ∈ activeTrees Y LY p η},
          (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card)) =
      ∑ T : {T // T ∈ activeTrees Y LY p η₀},
        (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T := by
    have hconst : ∀ η ∈ O.1,
        (∑ T : {T // T ∈ activeTrees Y LY p η},
          (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card) =
        (∑ T : {T // T ∈ activeTrees Y LY p η₀},
          (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η₀).card) := by
      intro η hη
      rw [hO_eq] at hη
      have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp hη).2
      have hact : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
      obtain ⟨b, hb⟩ := cubeMap_surjective Y LY p η₀ hη
      have hcw := cubeWeightedCurrent_cubeMap Y LY wY p (fun T => if x₀ ∈ T then (2 : ℝ) else 0) fY η₀ b
      rw [hb] at hcw
      unfold cubeWeightedCurrent at hcw
      rw [hcw, hact]
    rw [Finset.sum_congr rfl hconst, Finset.sum_const, nsmul_eq_mul, hO_eq, cubeOf_card]
    have h2ne : ((2 : ℝ) ^ (activeTrees Y LY p η₀).card) ≠ 0 := by positivity
    push_cast; field_simp
  rw [hrhs_val]
  by_cases hK : K ∈ activeTrees Y LY p η₀
  · -- `K` is an active tree of `Y`! Split `O` into two halves (`b_K = false` and `b_K = true`) and apply `cube_freeze_one_half` to each!
    have hrhs_2 : (∑ T : {T // T ∈ activeTrees Y LY p η₀},
          (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T) =
        2 * BooleanCube.cubeCurrent (fun T : {T // T ∈ activeTrees Y LY p η₀} => treeMass wY T.1)
          (fun b => fY (cubeMap Y LY p η₀ b)) ⟨K, hK⟩ := by
      rw [Finset.sum_eq_single ⟨K, hK⟩]
      · simp [K, mem_compOf_self]
      · intro T _ hTne
        have hx0_not : x₀ ∉ T.1 := fun hx0 =>
          Finset.disjoint_left.mp (activeTrees_disjoint Y LY T.2 hK (fun h => hTne (Subtype.ext h)))
            hx0 (mem_compOf_self Y LY p η₀ x₀)
        simp [hx0_not]
      · intro h; exact (h (Finset.mem_univ _)).elim
    rw [hrhs_2]
    let ι_full := {T // T ∈ activeTrees Y LY p η₀}
    let ι_er := {T // T ∈ (activeTrees Y LY p η₀).erase K}
    let eOpt : Option ι_er ≃ ι_full :=
      { toFun := Option.elim' ⟨K, hK⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
        invFun := fun T => if h : T.1 = K then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
        left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
        right_inv := fun T => by
          by_cases h : T.1 = K
          · simp only [h, ↓reduceDIte]; apply Subtype.ext; exact h.symm
          · simp [h] }
    let wOpt : Option ι_er → ℝ := fun o => treeMass wY (eOpt o).1
    let fOpt : (Option ι_er → Bool) → ℝ := fun b => fY (cubeMap Y LY p η₀ (b ∘ eOpt.symm))
    have hwOpt_pos : ∀ o : Option ι_er, 0 < wOpt o := by
      intro o; obtain ⟨u, hu⟩ := activeTrees_nonempty Y LY (eOpt o).2
      exact Finset.sum_pos (fun i _ => hwYpos i) ⟨u, hu⟩
    have hwOpt_inj : Function.Injective wOpt := by
      intro o₁ o₂ h
      have h1 := treeMass_injective_of_linearIndependent hwYli h
      exact eOpt.injective (Subtype.ext h1)
    have hcur_eq : BooleanCube.cubeCurrent (fun T : ι_full => treeMass wY T.1)
          (fun b => fY (cubeMap Y LY p η₀ b)) ⟨K, hK⟩ =
        BooleanCube.cubeCurrent wOpt fOpt none := by
      have hmass : wOpt = (fun T : ι_full => treeMass wY T.1) ∘ eOpt := rfl
      have hfunc : fOpt = fun b => (fun b' => fY (cubeMap Y LY p η₀ b')) (b ∘ eOpt.symm) := rfl
      have hreind := BooleanCube.cubeCurrent_reindex eOpt
        (fun T : ι_full => treeMass wY T.1) (fun b' => fY (cubeMap Y LY p η₀ b')) none
      exact hreind.symm
    rw [hcur_eq]
    -- Reindex `∑ η ∈ O.1` as `∑ b₀ : Bool, ∑ y : ι_er → Bool`!
    let eB : (Bool × (ι_er → Bool)) ≃ (ι_full → Bool) :=
      { toFun := fun q => (Option.elim' q.1 q.2) ∘ eOpt.symm
        invFun := fun bf => (bf (eOpt none), fun j => bf (eOpt (some j)))
        left_inv := fun q => Prod.ext (by simp) (funext fun j => by simp)
        right_inv := fun bf => funext fun T => by
          cases h : eOpt.symm T with
          | none =>
            have hT : T = eOpt none := by rw [← h, eOpt.apply_symm_apply]
            dsimp only [Function.comp_apply]; rw [h]; simp [hT]
          | some j =>
            have hT : T = eOpt (some j) := by rw [← h, eOpt.apply_symm_apply]
            dsimp only [Function.comp_apply]; rw [h]; simp [hT] }
    have hsum_O : ∑ η ∈ O.1, dp η ^ 2 =
        ∑ b₀ : Bool, ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 := by
      rw [hO_eq, sum_cubeOf_eq_sum_bool,
        ← Fintype.sum_equiv eB (fun q => dp (cubeMap Y LY p η₀ (eB q)) ^ 2) _ (fun _ => rfl),
        Fintype.sum_prod_type]; rfl
    rw [hsum_O, Finset.mul_sum, Fintype.sum_bool]
    have hhalf : ∀ b₀ : Bool,
        2 * ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 ≤
          BooleanCube.cubeCurrent wOpt fOpt none := by
      intro b₀
      have hterm_eq : ∀ y : ι_er → Bool,
          dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 =
            (BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) -
              BooleanCube.cubeOp (fun j => wOpt (some j)) (fun z => fOpt (Option.elim' b₀ z)) y) ^ 2 := by
        intro y
        let η := cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)
        -- 1) `pairOp Y LY wY p fY η = cubeOp wOpt fOpt (Option.elim' b₀ y)`
        have h1 : pairOp Y LY wY p fY η = BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) := by
          rw [pairOp_cubeMap]
          have hreind := BooleanCube.cubeOp_reindex eOpt
            (fun T : ι_full => treeMass wY T.1) (fun b' => fY (cubeMap Y LY p η₀ b')) (Option.elim' b₀ y)
          exact hreind.symm
        -- 2) `pairOp Y (pinList ...) = cubeOp (wOpt ∘ some) (fOpt ∘ Option.elim' b₀) y`
        have h2 : pairOp Y (pinList LY x₀ (η.val x₀)) wY p
              (fun z => fY (unpinColoring x₀ (η.val x₀) z)) (pinColoring x₀ η) =
            BooleanCube.cubeOp (fun j => wOpt (some j)) (fun z => fOpt (Option.elim' b₀ z)) y := by
          have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_cubeMap Y LY p η₀ _
          have hcomp_η : compOf Y LY p η x₀ = K := by
            have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (cubeMap_mem_cubeOf Y LY p η₀ _)).2
            exact compOf_eq_of_cubeRel Y LY hrel x₀
          have hηx0_mem : p.mem (η.val x₀) := by
            have hKmem := activeTrees_mem_pair Y LY hK (mem_compOf_self Y LY p η₀ x₀)
            rw [cubeMap_val_mem Y LY p η₀ _ hK (mem_compOf_self Y LY p η₀ x₀)]
            split_ifs
            · exact (p.mem_swap_iff _).mpr hKmem
            · exact hKmem
          have hpin_act : activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) =
              (activeTrees Y LY p η₀).erase K := by
            have h := pin_activeTrees Y LY x₀ (η.val x₀) p (pinColoring x₀ η)
            dsimp only at h
            have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
              apply ListColoring.ext; intro u; rfl
            rw [hunpin] at h; rw [h]
            simp only [hηx0_mem, ↓reduceIte, hact_η, hcomp_η]
          let eEr : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} ≃ ι_er :=
            { toFun := fun T => ⟨T.1, hpin_act ▸ T.2⟩
              invFun := fun T => ⟨T.1, hpin_act.symm ▸ T.2⟩
              left_inv := fun ⟨_, _⟩ => rfl
              right_inv := fun ⟨_, _⟩ => rfl }
          have heEr_val : ∀ T, (eEr T).1 = T.1 := fun _ => rfl
          have heEr_symm_val : ∀ T, (eEr.symm T).1 = T.1 := fun _ => rfl
          have hmass : (fun T : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} => treeMass wY T.1) =
              (fun j : ι_er => wOpt (some j)) ∘ eEr :=
            funext fun T => congr_arg (treeMass wY) (heEr_val T).symm
          have hfunc : (fun b : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} → Bool =>
                fY (unpinColoring x₀ (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b))) =
              fun b => (fun z => fOpt (Option.elim' b₀ (fun j => xor (z j) (y j)))) (b ∘ eEr.symm) := by
            ext b
            apply congr_arg fY
            have hη_unpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
              apply ListColoring.ext; intro u; rfl
            let bMid : {T // T ∈ activeTrees Y LY p η} → Bool := fun T =>
              if h : T.1 ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) then b ⟨T.1, h⟩ else false
            have hshift1 : unpinColoring x₀ (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b) =
                cubeMap Y LY p η bMid := by
              have h1 := unpin_cubeMap_eq Y LY x₀ (η.val x₀) p (pinColoring x₀ η) b
                (fun T => if h : T.1 ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) then b ⟨T.1, h⟩ else false)
                (fun T h1 _ => by simp [h1]) (fun T _ hnot => by simp [hnot])
              have hcast : ∀ (η' : ListColoring Y LY) (hη' : η' = η),
                  cubeMap Y LY p η' (fun T =>
                    if h : T.1 ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) then b ⟨T.1, h⟩ else false) =
                  cubeMap Y LY p η bMid := by
                rintro _ rfl; rfl
              exact h1.trans (hcast _ hη_unpin)
            rw [hshift1]
            let b' : ι_full → Bool := fun T =>
              if h : T.1 = K then false else (b ∘ eEr.symm) ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
            have hshift2 := cubeMap_shift_aux Y LY p η₀ η (Option.elim' b₀ y ∘ eOpt.symm) b' bMid rfl hact_η
              (fun T h1 h2 => by
                dsimp only [bMid, b']
                by_cases hTK : T = K
                · subst hTK
                  have hnot : K ∉ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) := by
                    rw [hpin_act]; simp
                  simp [hnot]
                · have hmem : T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) := by
                    rw [hpin_act]; exact Finset.mem_erase.mpr ⟨hTK, h2⟩
                  simp only [hmem, ↓reduceDIte, hTK]
                  exact congr_arg b (Subtype.ext (heEr_symm_val ⟨T, Finset.mem_erase.mpr ⟨hTK, h2⟩⟩).symm))
            rw [hshift2]
            congr 1; ext T
            by_cases hTK : T.1 = K
            · have hTeq : eOpt.symm T = none := by simp [eOpt, hTK]
              simp only [b', hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_none, Bool.false_xor]
            · have hTeq : eOpt.symm T = some ⟨T.1, Finset.mem_erase.mpr ⟨hTK, T.2⟩⟩ := by simp [eOpt, hTK]
              simp only [b', hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_some]
          unfold pairOp
          rw [hmass, hfunc]
          have hreind := BooleanCube.cubeOp_reindex eEr (fun j : ι_er => wOpt (some j))
            (fun z => fOpt (Option.elim' b₀ (fun j => xor (z j) (y j)))) (fun _ => false)
          rw [hreind]
          have hfalse : ((fun _ : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} => false) ∘ eEr.symm) = (fun _ => false) :=
            funext fun _ => rfl
          have hxor := BooleanCube.cubeOp_xor_invariance (fun j : ι_er => wOpt (some j)) y
            (fun z => fOpt (Option.elim' b₀ z)) (fun _ => false)
          rw [hfalse, hxor]; congr 1; ext j; simp
        change (pairOp Y (pinList LY x₀ (η.val x₀)) wY p
          (fun z => fY (unpinColoring x₀ (η.val x₀) z)) (pinColoring x₀ η) - pairOp Y LY wY p fY η) ^ 2 = _
        rw [h1, h2]; ring
      simp_rw [hterm_eq]
      exact BooleanCube.cube_freeze_one_half wOpt hwOpt_pos hwOpt_inj b₀ fOpt
    calc 2 * ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' true y ∘ eOpt.symm)) ^ 2 +
          2 * ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' false y ∘ eOpt.symm)) ^ 2
        ≤ BooleanCube.cubeCurrent wOpt fOpt none + BooleanCube.cubeCurrent wOpt fOpt none :=
          add_le_add (hhalf true) (hhalf false)
      _ = 2 * BooleanCube.cubeCurrent wOpt fOpt none := by ring
  · -- `K ∉ activeTrees Y LY p η₀`: `activeTrees` in `Y'` equals `activeTrees` in `Y`, so `dp = 0` on `O`!
    have hdp0 : ∀ η ∈ O.1, dp η = 0 := by
      intro η hη
      rw [hO_eq] at hη
      have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp hη).2
      have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
      have hcomp_η : compOf Y LY p η x₀ = K := compOf_eq_of_cubeRel Y LY hrel x₀
      have hpin_act : activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) = activeTrees Y LY p η := by
        have h := pin_activeTrees Y LY x₀ (η.val x₀) p (pinColoring x₀ η)
        dsimp only at h
        have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
          apply ListColoring.ext; intro u; rfl
        rw [hunpin] at h; rw [h]
        split_ifs
        · exact Finset.erase_eq_of_notMem (by rw [hact_η, hcomp_η]; exact hK)
        · rfl
      let e : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} ≃
          {T // T ∈ activeTrees Y LY p η} :=
        { toFun := fun T => ⟨T.1, hpin_act ▸ T.2⟩
          invFun := fun T => ⟨T.1, hpin_act.symm ▸ T.2⟩
          left_inv := fun ⟨_, _⟩ => rfl
          right_inv := fun ⟨_, _⟩ => rfl }
      have he_val : ∀ T, (e T).1 = T.1 := fun _ => rfl
      have he_symm_val : ∀ T, (e.symm T).1 = T.1 := fun _ => rfl
      have hmass : (fun T : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} => treeMass wY T.1) =
          (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1) ∘ e :=
        funext fun T => congr_arg (treeMass wY) (he_val T).symm
      have hfunc : (fun b : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)} → Bool =>
            fY (unpinColoring x₀ (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b))) =
          fun b => (fun b' => fY (cubeMap Y LY p η b')) (b ∘ e.symm) := by
        ext b; apply congr_arg fY
        have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
          apply ListColoring.ext; intro u; rfl
        have hact_unpin : activeTrees Y LY p (unpinColoring x₀ (η.val x₀) (pinColoring x₀ η)) =
            activeTrees Y LY p η := congr_arg (activeTrees Y LY p) hunpin
        let b1 : {T // T ∈ activeTrees Y LY p (unpinColoring x₀ (η.val x₀) (pinColoring x₀ η))} → Bool :=
          fun T => (b ∘ e.symm) ⟨T.1, Eq.mp (congr_arg (T.1 ∈ ·) hact_unpin) T.2⟩
        have h1 := unpin_cubeMap_eq Y LY x₀ (η.val x₀) p (pinColoring x₀ η) b b1
          (fun T h1 h2 => congr_arg b (Subtype.ext (he_symm_val ⟨T, Eq.mp (congr_arg (T ∈ ·) hact_unpin) h2⟩).symm))
          (fun T h2 hnot => (hnot (hpin_act.symm ▸ Eq.mp (congr_arg (T ∈ ·) hact_unpin) h2)).elim)
        have hcast : ∀ (η' : ListColoring Y LY) (hη' : η' = η)
            (b' : {T // T ∈ activeTrees Y LY p η'} → Bool),
            (∀ T h1 h2, b' ⟨T, h1⟩ = (b ∘ e.symm) ⟨T, h2⟩) →
            cubeMap Y LY p η' b' = cubeMap Y LY p η (b ∘ e.symm) := by
          rintro _ rfl b' hb'; congr 1; ext T; exact hb' T.1 T.2 T.2
        exact h1.trans (hcast _ hunpin b1 (fun _ _ _ => rfl))
      dsimp only [dp]; unfold pairOp
      rw [hmass, hfunc]
      have hreind := BooleanCube.cubeOp_reindex e
        (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1)
        (fun b' => fY (cubeMap Y LY p η b')) (fun _ => false)
      rw [hreind]; simp
    have hlhs : 2 * ∑ η ∈ O.1, dp η ^ 2 = 0 := by
      rw [Finset.sum_eq_zero (fun η hη => by rw [hdp0 η hη]; ring), mul_zero]
    rw [hlhs]
    refine Finset.sum_nonneg fun T _ => mul_nonneg (by split_ifs <;> norm_num) ?_
    unfold BooleanCube.cubeCurrent
    exact Finset.sum_nonneg fun I _ => by split_ifs <;> positivity

/-- Complete double-edge case (`H.deg v = 2`, `H.edgeMult v x₀.1 = 2`, `σ = 1`). -/
lemma case_deg_two_double (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ)
    (hw'pos : ∀ u : {i : V // i ≠ v}, 0 < w' u.1)
    (hw'li : LinearIndependent ℚ (fun u : {i : V // i ≠ v} => w' u.1))
    (hdeg2 : H.deg v = 2) (x₀ : {i : V // i ≠ v}) (hx₀_edge : H.edgeMult v x₀.1 = 2)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → H.edgeMult v u.1 = 0)
    (f f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂, restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
        2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2)
    (hIH_pin : ∀ (a : Fin 3) (fPin : ListColoring (delGraph H v) (pinList (delList L v) x₀ a) → ℝ),
      phi (delGraph H v) (pinList (delList L v) x₀ a) (fun u => w' u.1) fPin ≤
        2 * ∑ ζ, forestOp (delGraph H v) (pinList (delList L v) x₀ a) (fun u => w' u.1) fPin ζ ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let Y := delGraph H v
  let LY := delList L v
  let wY : {i : V // i ≠ v} → ℝ := fun u => w' u.1
  have hσ1 : spare H L v = 1 := by unfold spare; rw [hv_full, hdeg2]; simp
  have havail_eq : ∀ η : ListColoring Y LY, availColors H L v η = Finset.univ.erase (η.val x₀) := by
    intro η; ext c
    simp only [availColors, hv_full, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_erase, and_true]
    constructor
    · intro h; exact h x₀ (by unfold MultiGraph.adj; omega)
    · intro hne u hadj
      have hux : u = x₀ := by
        by_contra hu; unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega
      subst hux; exact hne
  have havail_ne : ∀ η : ListColoring Y LY, (availColors H L v η).Nonempty := by
    intro η; rw [← Finset.card_pos, havail_eq η, Finset.card_erase_of_mem (Finset.mem_univ _)]; simp
  let fY : ListColoring Y LY → ℝ := fun η =>
    f₀ (extendColoring H L v η (havail_ne η).choose (havail_ne η).choose_spec)
  have hf₀_eq : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x) := by
    intro x; apply hf₀_fiber; simp
  let fPin : (a : Fin 3) → ListColoring Y (pinList LY x₀ a) → ℝ := fun a ζ => fY (unpinColoring x₀ a ζ)
  let pairOpY' : ColorPair 3 → ListColoring Y LY → ℝ := fun p η =>
    pairOp Y (pinList LY x₀ (η.val x₀)) wY p (fPin (η.val x₀)) (pinColoring x₀ η)
  let gY' : ListColoring Y LY → ℝ := fun η => ∑ p : ColorPair 3, pairOpY' p η
  let dp : ColorPair 3 → ListColoring Y LY → ℝ := fun p η => pairOpY' p η - pairOp Y LY wY p fY η
  let phiY' : ℝ := ∑ a : Fin 3, phi Y (pinList LY x₀ a) wY (fPin a)
  have hspare_val : ∀ T : Finset {i : V // i ≠ v},
      treeSpare H L (valFinsetEmb v T) = treeSpare Y LY T - if x₀ ∈ T then 2 else 0 := by
    intro T; unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    have hpt : ∀ u ∈ T, spare H L u.1 = spare Y LY u - if u = x₀ then 2 else 0 := by
      intro u _; rw [spare_del_eq H L v u]
      by_cases hu : u = x₀
      · subst hu; simp [hx₀_edge]; rfl
      · simp [hu, hother u hu]; rfl
    rw [Finset.sum_congr rfl hpt, Finset.sum_sub_distrib]; simp
  have hdp_zero_outside : ∀ (p : ColorPair 3) (η : ListColoring Y LY), ¬ p.mem (η.val x₀) → dp p η = 0 := by
    intro p η hnot
    dsimp only [dp, pairOpY']
    have hm := (pin_match_outside Y LY wY x₀ (η.val x₀) p hnot fY (pinColoring x₀ η)).1
    have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
      apply ListColoring.ext; intro u; rfl
    rw [hunpin] at hm
    change pairOp Y (pinList LY x₀ (η.val x₀)) wY p (fPin (η.val x₀)) (pinColoring x₀ η) - pairOp Y LY wY p fY η = 0
    rw [hm, sub_self]
  -- Pointwise pairOpPos identity for every `η`, `c ∈ availColors H L v η`, and `p`:
  have hpairOp_val : ∀ (p : ColorPair 3) (η : ListColoring Y LY) (c : Fin 3) (hc : c ∈ availColors H L v η),
      pairOpPos H L w' v p f₀ (extendColoring H L v η c hc) =
        if p.mem (η.val x₀) ∧ p.mem c then pairOpY' p η else pairOp Y LY wY p fY η := by
    intro p η c hc
    by_cases hpc : p.mem c
    · by_cases hx0p : p.mem (η.val x₀)
      · simp only [hx0p, hpc, and_self, ↓reduceIte]
        exact (v_double_edge_in_pair H L w' v p f₀ fY hf₀_eq η c hc hpc x₀ hx₀_edge hother hx0p).2.1
      · simp only [hx0p, false_and, ↓reduceIte]
        exact (v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c hc hpc
          (fun u hadj => by
            by_cases hu : u = x₀
            · subst hu; exact hx0p
            · unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega)).2.1
    · simp only [hpc, and_false, ↓reduceIte]
      exact (v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hpc).2.1
  -- Apply `combine_fibers_with_Y'` with `inY' := fun _ => True`!
  refine combine_fibers_with_Y' H L w w' v f f₀ hσ1 hfibers fY (fun _ => True) gY' dp phiY'
    (fun _ h => (h trivial).elim) ?_ ?_ (hIH_Y fY) ?_
  · intro η _
    refine ⟨η.val x₀, havail_eq η, fun p hnot => hdp_zero_outside p η hnot, ?_, ?_⟩
    · dsimp only [gY', dp]; unfold forestOp
      rw [Finset.sum_sub_distrib]; ring
    · intro c hc hne
      unfold forestOpPos forestOp
      have hsum_dp : ∑ p : ColorPair 3, (if p = pairOfNe hne then dp p η else 0) = dp (pairOfNe hne) η := by
        simp
      rw [← hsum_dp, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro p _
      rw [hpairOp_val p η c hc]
      by_cases hp : p = pairOfNe hne
      · subst hp
        simp only [pairOfNe_mem_left hne, pairOfNe_mem_right hne, and_self, ↓reduceIte, dp]; ring
      · have hnotboth : ¬ (p.mem (η.val x₀) ∧ p.mem c) := by
          rintro ⟨h1, h2⟩; exact hp (eq_pairOfNe_of_mem hne h1 h2)
        simp [hp, hnotboth]; rfl
  · -- Prove eq. (5.5): `phiPos + 2 * ∑ p, ∑ η, dp p η ^ 2 ≤ phi Y + phiY'`!
    have hphiY'_rewrite : phiY' = ∑ p : ColorPair 3, ∑ η : ListColoring Y LY,
        (∑ T : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)},
          (treeSpare Y (pinList LY x₀ (η.val x₀)) T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
              (fun b => fPin (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b)) T) /
        ((2 : ℝ) ^ (activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)).card) := by
      dsimp only [phiY']; unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl; intro p _
      let G : (Σ a : Fin 3, ListColoring Y (pinList LY x₀ a)) → ℝ := fun s =>
        (∑ T : {T // T ∈ activeTrees Y (pinList LY x₀ s.1) p s.2},
          (treeSpare Y (pinList LY x₀ s.1) T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
              (fun b => fPin s.1 (cubeMap Y (pinList LY x₀ s.1) p s.2 b)) T) /
        ((2 : ℝ) ^ (activeTrees Y (pinList LY x₀ s.1) p s.2).card)
      change ∑ a : Fin 3, ∑ ζ : ListColoring Y (pinList LY x₀ a), G ⟨a, ζ⟩ = _
      rw [← Fintype.sum_sigma (f := G)]
      exact (Fintype.sum_equiv (pinSigmaEquiv Y LY x₀).symm _ G (fun _ => rfl)).symm
    unfold phiPos phi pairPhiPos pairPhi pairWeightedSum cubeWeightedCurrent
    rw [hphiY'_rewrite, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_le_sum; intro p _
    -- Compare per-pair: `pairPhiPos_p + 2 * ∑ η, dp p η ^ 2 ≤ pairPhi_Y_p + pairPhi_Y'_p`!
    -- First compute `pairPhiPos_p` pointwise over `η`:
    have hpos_per_η : ∀ η : ListColoring Y LY,
        (∑ c : {c // c ∈ availColors H L v η},
          (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
            (treeSpare H L T'.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
          ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card)) =
        (∑ T : {T // T ∈ activeTrees Y LY p η},
            (treeSpare Y LY T.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η).card) +
        (∑ T : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)},
            (treeSpare Y (pinList LY x₀ (η.val x₀)) T.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
                (fun b => fPin (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b)) T) /
          ((2 : ℝ) ^ (activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)).card) -
        (∑ T : {T // T ∈ activeTrees Y LY p η},
            (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
      intro η
      by_cases hx0p : p.mem (η.val x₀)
      · -- `m = 2`: `availColors = {thirdColor p, p.swap (η.val x₀)}`!
        let c_out := thirdColor p
        let c_in := p.swap (η.val x₀)
        have hcout_ne : c_out ≠ η.val x₀ := by
          intro heq; dsimp only [c_out] at heq; exact thirdColor_not_mem p (heq ▸ hx0p)
        have hcin_ne : c_in ≠ η.val x₀ := p.swap_ne_self hx0p
        have hcout_mem : c_out ∈ availColors H L v η := by
          rw [havail_eq η]; exact Finset.mem_erase.mpr ⟨hcout_ne, Finset.mem_univ _⟩
        have hcin_mem : c_in ∈ availColors H L v η := by
          rw [havail_eq η]; exact Finset.mem_erase.mpr ⟨hcin_ne, Finset.mem_univ _⟩
        have hne_oi : (⟨c_out, hcout_mem⟩ : {c // c ∈ availColors H L v η}) ≠ ⟨c_in, hcin_mem⟩ := by
          intro h; have hval : thirdColor p = c_in := congr_arg Subtype.val h
          exact thirdColor_not_mem p (hval ▸ (p.mem_swap_iff _).mpr hx0p)
        have huniv2 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) =
            {⟨c_out, hcout_mem⟩, ⟨c_in, hcin_mem⟩} := by
          ext c; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
          have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp (Eq.mp (congr_arg (c.1 ∈ ·) (havail_eq η)) c.2)).1
          by_cases hpc : p.mem c.1
          · right; apply Subtype.ext
            rcases hx0p with h1 | h2 <;> rcases hpc with h3 | h4
            · exact (hcne (h3.trans h1.symm)).elim
            · change c.1 = p.swap (η.val x₀); rw [h4, h1, p.swap_fst]
            · change c.1 = p.swap (η.val x₀); rw [h3, h2, p.swap_snd]
            · exact (hcne (h4.trans h2.symm)).elim
          · left; exact Subtype.ext (eq_thirdColor_of_not_mem p hpc)
        rw [huniv2, Finset.sum_pair hne_oi]
        have hout := v_outside_pair H L w' v p f₀ fY hf₀_eq η c_out hcout_mem (thirdColor_not_mem p)
        have hin := v_double_edge_in_pair H L w' v p f₀ fY hf₀_eq η c_in hcin_mem
          ((p.mem_swap_iff _).mpr hx0p) x₀ hx₀_edge hother hx0p
        rw [hout.2.2, hout.1, Finset.card_map, hin.2.2, hin.1, Finset.card_map]
        have hout_diff : (∑ T : {T // T ∈ activeTrees Y LY p η},
              (treeSpare H L (valFinsetEmb v T.1) : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) =
            (∑ T : {T // T ∈ activeTrees Y LY p η},
              (treeSpare Y LY T.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) -
            (∑ T : {T // T ∈ activeTrees Y LY p η},
              (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) := by
          rw [← Finset.sum_sub_distrib]
          apply Finset.sum_congr rfl; intro T _
          rw [hspare_val T.1]; split_ifs <;> push_cast <;> ring
        rw [hout_diff, sub_div]; ring
      · -- `m = 0`: both colors are in `p`, `x₀` is in NO active tree of `Y`, and `Y'` matches `Y`!
        have hx0_not_in : ∀ T ∈ activeTrees Y LY p η, x₀ ∉ T := fun T hT hx0T =>
          hx0p (activeTrees_mem_pair Y LY hT hx0T)
        have hU0 : (∑ T : {T // T ∈ activeTrees Y LY p η},
              (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) = 0 :=
          Finset.sum_eq_zero fun T _ => by simp [hx0_not_in T.1 T.2]
        have hY'_eq_Y : (∑ T : {T // T ∈ activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)},
              (treeSpare Y (pinList LY x₀ (η.val x₀)) T.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
                  (fun b => fPin (η.val x₀) (cubeMap Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) b)) T) /
            ((2 : ℝ) ^ (activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η)).card) =
            (∑ T : {T // T ∈ activeTrees Y LY p η},
              (treeSpare Y LY T.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
            ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
          have hm := (pin_match_outside Y LY wY x₀ (η.val x₀) p hx0p fY (pinColoring x₀ η)).2
          have hact : activeTrees Y (pinList LY x₀ (η.val x₀)) p (pinColoring x₀ η) = activeTrees Y LY p η := by
            have h := pin_activeTrees Y LY x₀ (η.val x₀) p (pinColoring x₀ η)
            dsimp only at h
            have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
              apply ListColoring.ext; intro u; rfl
            rw [hunpin] at h; rw [h]; simp [hx0p]
          have hunpin : unpinColoring x₀ (η.val x₀) (pinColoring x₀ η) = η := by
            apply ListColoring.ext; intro u; rfl
          rw [hunpin] at hm
          unfold cubeWeightedCurrent at hm
          rw [hm, hact]
        have hconst : ∀ c : {c // c ∈ availColors H L v η},
            (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
              (treeSpare H L T'.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                  (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
            ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card) =
            (∑ T : {T // T ∈ activeTrees Y LY p η},
              (treeSpare Y LY T.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
            ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
          intro c
          have hpc : p.mem c.1 := by
            have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp (Eq.mp (congr_arg (c.1 ∈ ·) (havail_eq η)) c.2)).1
            exact mem_pair_of_ne_third p (by rwa [← eq_thirdColor_of_not_mem p hx0p])
          have h := v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c.1 c.2 hpc
            (fun u hadj => by
              by_cases hu : u = x₀
              · subst hu; exact hx0p
              · unfold MultiGraph.adj at hadj; rw [hother u hu] at hadj; omega)
          rw [h.2.2, h.1, Finset.card_map]
          congr 1; apply Finset.sum_congr rfl; intro T _
          rw [hspare_val T.1]; simp only [hx0_not_in T.1 T.2, ↓reduceIte, sub_zero]; rfl
        have hcard2 : (availColors H L v η).card = 2 := by
          rw [havail_eq η, Finset.card_erase_of_mem (Finset.mem_univ _)]; simp
        simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_coe, hcard2, nsmul_eq_mul,
          hU0, zero_div, sub_zero, hY'_eq_Y]
        norm_num; ring
    rw [sum_over_fibers H L v]
    simp_rw [hpos_per_η, Finset.sum_sub_distrib, Finset.sum_add_distrib]
    simp only [↓reduceIte]
    -- Need: `2 * ∑ η, dp p η ^ 2 ≤ ∑ η, U_p(η)`! Sum `pin_cube_freeze_bound` over cubes `O ∈ cubes Y LY p`!
    have hfreeze : 2 * ∑ η : ListColoring Y LY, dp p η ^ 2 ≤
        ∑ η : ListColoring Y LY,
          (∑ T : {T // T ∈ activeTrees Y LY p η},
            (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
      rw [sum_eq_sum_cubes Y LY p (fun η => dp p η ^ 2),
        sum_eq_sum_cubes Y LY p (fun η =>
          (∑ T : {T // T ∈ activeTrees Y LY p η},
            (if x₀ ∈ T.1 then (2 : ℝ) else 0) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η).card)),
        Finset.mul_sum, ← Finset.sum_attach (cubes Y LY p), ← Finset.sum_attach (cubes Y LY p)]
      exact Finset.sum_le_sum fun O _ => pin_cube_freeze_bound Y LY wY hw'pos hw'li x₀ p fY O
    linarith
  · -- IH on `Y' = ⨆_a Y'(a)`:
    dsimp only [phiY']
    have hsum_ih : ∑ a : Fin 3, phi Y (pinList LY x₀ a) wY (fPin a) ≤
        ∑ a : Fin 3, 2 * ∑ ζ : ListColoring Y (pinList LY x₀ a),
          forestOp Y (pinList LY x₀ a) wY (fPin a) ζ ^ 2 :=
      Finset.sum_le_sum fun a _ => hIH_pin a (fPin a)
    refine hsum_ih.trans (le_of_eq ?_)
    rw [← Finset.mul_sum]
    congr 1
    let H_sq : (Σ a : Fin 3, ListColoring Y (pinList LY x₀ a)) → ℝ := fun s =>
      forestOp Y (pinList LY x₀ s.1) wY (fPin s.1) s.2 ^ 2
    change ∑ a : Fin 3, ∑ ζ : ListColoring Y (pinList LY x₀ a), H_sq ⟨a, ζ⟩ = _
    rw [← Fintype.sum_sigma (f := H_sq)]
    exact (Fintype.sum_equiv (pinSigmaEquiv Y LY x₀).symm _ H_sq (fun _ => by
      simp [H_sq, gY', pairOpY', forestOp]; rfl)).symm

end DoubleEdge

end ForestCurvature3
end Mod_ForestCurvature3B2

section Mod_ForestCurvature3B3

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature3

lemma cubeCurrent_nonneg {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w : ι → ℝ) (f : (ι → Bool) → ℝ) (i : ι) : 0 ≤ BooleanCube.cubeCurrent w f i := by
  unfold BooleanCube.cubeCurrent
  apply Finset.sum_nonneg; intro I _
  split_ifs <;> positivity

/-! ### 1. Degree 2 with two distinct adjacent neighbors (`Y'` empty) -/

section DegTwoAdj

variable {V : Type} [Fintype V] [DecidableEq V]

lemma case_deg_two_adj (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (hw'v : w' v = 0)
    (hdeg2 : H.deg v = 2) (x₀ y₀ : {i : V // i ≠ v}) (hxy : x₀ ≠ y₀)
    (hx₀_edge : H.edgeMult v x₀.1 = 1) (hy₀_edge : H.edgeMult v y₀.1 = 1)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → u ≠ y₀ → H.edgeMult v u.1 = 0)
    (hadj_xy : (delGraph H v).adj x₀ y₀)
    (f f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂ : ListColoring H L,
      restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
        2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let Y := delGraph H v
  let LY := delList L v
  let wY : {i : V // i ≠ v} → ℝ := fun u => w' u.1
  have hσ1 : spare H L v = 1 := by unfold spare; rw [hv_full, hdeg2]; simp
  have hxy_ne : ∀ η : ListColoring Y LY, η.val x₀ ≠ η.val y₀ := fun η => η.proper x₀ y₀ hadj_xy
  have havail_eq : ∀ η : ListColoring Y LY,
      availColors H L v η = {thirdColor (pairOfNe (hxy_ne η))} := by
    intro η; ext c
    simp only [availColors, hv_full, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
    constructor
    · intro h
      have hcx : c ≠ η.val x₀ := h x₀ (by unfold MultiGraph.adj; omega)
      have hcy : c ≠ η.val y₀ := h y₀ (by unfold MultiGraph.adj; omega)
      have hnot : ¬ (pairOfNe (hxy_ne η)).mem c := by
        intro hmem
        have : c = η.val x₀ ∨ c = η.val y₀ := by
          unfold pairOfNe ColorPair.mem at hmem
          split_ifs at hmem <;> tauto
        rcases this with rfl | rfl <;> contradiction
      exact eq_thirdColor_of_not_mem (pairOfNe (hxy_ne η)) hnot
    · rintro rfl u hadj
      by_cases hux : u = x₀
      · subst hux; intro heq
        exact thirdColor_not_mem (pairOfNe (hxy_ne η)) (by rw [heq]; exact pairOfNe_mem_left (hxy_ne η))
      · by_cases huy : u = y₀
        · subst huy; intro heq
          exact thirdColor_not_mem (pairOfNe (hxy_ne η)) (by rw [heq]; exact pairOfNe_mem_right (hxy_ne η))
        · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega
  have hcard : ∀ η : ListColoring Y LY, ((availColors H L v η).card : ℝ) = (spare H L v : ℝ) := by
    intro η; rw [havail_eq η, hσ1]; simp
  let cOf : ListColoring Y LY → Fin 3 := fun η => thirdColor (pairOfNe (hxy_ne η))
  have hcOf_mem : ∀ η, cOf η ∈ availColors H L v η := fun η => by rw [havail_eq η]; simp [cOf]
  let fY : ListColoring Y LY → ℝ := fun η => f₀ (extendColoring H L v η (cOf η) (hcOf_mem η))
  have hf₀_eq : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x) := fun x =>
    hf₀_fiber _ _ (by simp)
  have hspare_val : ∀ T : Finset {i : V // i ≠ v},
      treeSpare H L (valFinsetEmb v T) =
        treeSpare Y LY T - (if x₀ ∈ T then 1 else 0) - (if y₀ ∈ T then 1 else 0) := by
    intro T; unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    have hpt : ∀ u ∈ T, spare H L u.1 =
        spare Y LY u - (if u = x₀ then 1 else 0) - (if u = y₀ then 1 else 0) := by
      intro u _; rw [spare_del_eq H L v u]
      by_cases hux : u = x₀
      · subst hux; simp [hxy, hx₀_edge]; rfl
      · by_cases huy : u = y₀
        · subst huy; simp [hux, hy₀_edge]; rfl
        · simp [hux, huy, hother u hux huy]; rfl
    rw [Finset.sum_congr rfl hpt, Finset.sum_sub_distrib, Finset.sum_sub_distrib,
      Finset.sum_boole, Finset.sum_boole]
    have hfx : (T.filter (· = x₀)).card = if x₀ ∈ T then 1 else 0 := by
      by_cases h : x₀ ∈ T
      · simp [h, Finset.filter_eq']
      · simp [h, Finset.filter_eq']
    have hfy : (T.filter (· = y₀)).card = if y₀ ∈ T then 1 else 0 := by
      by_cases h : y₀ ∈ T
      · simp [h, Finset.filter_eq']
      · simp [h, Finset.filter_eq']
    rw [hfx, hfy]; split_ifs <;> simp
  have hpair_match : ∀ (p : ColorPair 3) (η : ListColoring Y LY) (c : Fin 3) (hc : c ∈ availColors H L v η),
      let x := extendColoring H L v η c hc
      pairOpPos H L w' v p f₀ x = pairOp Y LY wY p fY η ∧
      (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
          (treeSpare H L T'.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
              (fun b => f₀ (posCubeMap H L v p x b)) T') /
        ((2 : ℝ) ^ (posActiveTrees H L v p x).card) ≤
        (∑ T : {T // T ∈ activeTrees Y LY p η},
          (treeSpare Y LY T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
              (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card) := by
    intro p η c hc x
    have hceq : c = cOf η := Finset.mem_singleton.mp (havail_eq η ▸ hc)
    by_cases hpc : p.mem c
    · -- `c ∈ p`, so `p` contains exactly one of `η.val x₀`, `η.val y₀`!
      have hne_cx : c ≠ η.val x₀ := by
        rw [hceq]; intro heq
        have hp := pairOfNe_mem_left (hxy_ne η)
        change thirdColor (pairOfNe (hxy_ne η)) = η.val x₀ at heq
        generalize pairOfNe (hxy_ne η) = q at hp heq
        exact thirdColor_not_mem q (heq.symm ▸ hp)
      have hne_cy : c ≠ η.val y₀ := by
        rw [hceq]; intro heq
        have hp := pairOfNe_mem_right (hxy_ne η)
        change thirdColor (pairOfNe (hxy_ne η)) = η.val y₀ at heq
        generalize pairOfNe (hxy_ne η) = q at hp heq
        exact thirdColor_not_mem q (heq.symm ▸ hp)
      have hnotboth : ¬ (p.mem (η.val x₀) ∧ p.mem (η.val y₀)) := by
        rintro ⟨hx, hy⟩
        have hpeq : p = pairOfNe (hxy_ne η) := eq_pairOfNe_of_mem (hxy_ne η) hx hy
        rw [hpeq, hceq] at hpc
        exact thirdColor_not_mem _ hpc
      have hor : p.mem (η.val x₀) ∨ p.mem (η.val y₀) := by
        by_contra hneither; push Not at hneither
        have h1 := eq_thirdColor_of_not_mem p hneither.1
        have h2 := eq_thirdColor_of_not_mem p hneither.2
        exact hxy_ne η (h1.trans h2.symm)
      rcases hor with hxp | hyp
      · have hy_not : ¬ p.mem (η.val y₀) := fun hy => hnotboth ⟨hxp, hy⟩
        have hleaf := v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c hc hpc x₀ hx₀_edge hxp
          (fun u hux hadj hpu => by
            by_cases huy : u = y₀
            · subst huy; exact hy_not hpu
            · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)
        refine ⟨hleaf.2.1, le_of_eq ?_⟩
        rw [hleaf.2.2, hleaf.1, Finset.card_map]
        congr 1; apply Finset.sum_congr rfl; intro T _
        have hy_not_T : y₀ ∉ T.1 := fun hyT => hy_not (activeTrees_mem_pair Y LY T.2 hyT)
        have hsp : treeSpare H L (leafEmb v x₀ T.1) = treeSpare Y LY T.1 := by
          rw [leafEmb_apply]
          by_cases hxT : x₀ ∈ T.1
          · simp only [hxT, ↓reduceIte]
            have hv_not : v ∉ valFinsetEmb v T.1 := by
              intro hm; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hm; exact b.2 hb
            unfold treeSpare
            rw [Finset.sum_insert hv_not]
            have h1 : treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1 - 1 := by
              rw [hspare_val T.1]; simp [hxT, hy_not_T]
            change spare H L v + treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1
            rw [hσ1, h1]; omega
          · simp only [hxT, ↓reduceIte]
            rw [hspare_val T.1]; simp [hxT, hy_not_T]
        rw [hsp]
      · have hx_not : ¬ p.mem (η.val x₀) := fun hx => hnotboth ⟨hx, hyp⟩
        have hleaf := v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c hc hpc y₀ hy₀_edge hyp
          (fun u huy hadj hpu => by
            by_cases hux : u = x₀
            · subst hux; exact hx_not hpu
            · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)
        refine ⟨hleaf.2.1, le_of_eq ?_⟩
        rw [hleaf.2.2, hleaf.1, Finset.card_map]
        congr 1; apply Finset.sum_congr rfl; intro T _
        have hx_not_T : x₀ ∉ T.1 := fun hxT => hx_not (activeTrees_mem_pair Y LY T.2 hxT)
        have hsp : treeSpare H L (leafEmb v y₀ T.1) = treeSpare Y LY T.1 := by
          rw [leafEmb_apply]
          by_cases hyT : y₀ ∈ T.1
          · simp only [hyT, ↓reduceIte]
            have hv_not : v ∉ valFinsetEmb v T.1 := by
              intro hm; obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hm; exact b.2 hb
            unfold treeSpare
            rw [Finset.sum_insert hv_not]
            have h1 : treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1 - 1 := by
              rw [hspare_val T.1]; simp [hx_not_T, hyT]
            change spare H L v + treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1
            rw [hσ1, h1]; omega
          · simp only [hyT, ↓reduceIte]
            rw [hspare_val T.1]; simp [hx_not_T, hyT]
        rw [hsp]
    · -- `c ∉ p`: `v` is outside `p`, `treeSpare H L ≤ treeSpare Y LY`, and `cubeCurrent ≥ 0`!
      have hout := v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hpc
      refine ⟨hout.2.1, ?_⟩
      rw [hout.2.2, hout.1, Finset.card_map]
      apply div_le_div_of_nonneg_right _ (by positivity)
      apply Finset.sum_le_sum; intro T _
      apply mul_le_mul_of_nonneg_right _ (cubeCurrent_nonneg _ _ _)
      have hle : treeSpare H L (valFinsetEmb v T.1) ≤ treeSpare Y LY T.1 := by
        rw [hspare_val T.1]; split_ifs <;> omega
      exact_mod_cast hle
  refine combine_fibers_no_Y' H L w w' v f f₀ (by omega) hfibers fY hcard ?_ ?_ (hIH_Y fY)
  · intro η c hc; unfold forestOpPos forestOp
    exact Finset.sum_congr rfl fun p _ => (hpair_match p η c hc).1
  · rw [hσ1, Int.cast_one, one_mul]
    unfold phiPos phi pairPhiPos pairPhi pairWeightedSum cubeWeightedCurrent
    apply Finset.sum_le_sum; intro p _
    rw [sum_over_fibers H L v]
    apply Finset.sum_le_sum; intro η _
    have huniv1 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) = {⟨cOf η, hcOf_mem η⟩} := by
      ext c; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
      exact Subtype.ext (Finset.mem_singleton.mp (havail_eq η ▸ c.2))
    rw [huniv1, Finset.sum_singleton]
    exact (hpair_match p η (cOf η) (hcOf_mem η)).2

end DegTwoAdj

/-! ### 2. Merging two distinct non-adjacent vertices `x₀ ≠ y₀` -/

section MergeTwo

variable {VY : Type} [Fintype VY] [DecidableEq VY]

/-- Vertex set after identifying `x₀` and `y₀` into `none`. -/
abbrev MergeVert (VY : Type) (x₀ y₀ : VY) := Option {u : VY // u ≠ x₀ ∧ u ≠ y₀}

/-- Quotient map `VY → MergeVert VY x₀ y₀` sending `x₀, y₀ ↦ none`. -/
def projY (x₀ y₀ : VY) (u : VY) : MergeVert VY x₀ y₀ :=
  if h : u = x₀ ∨ u = y₀ then none else some ⟨u, not_or.mp h⟩

@[simp] lemma projY_x₀ (x₀ y₀ : VY) : projY x₀ y₀ x₀ = none := by simp [projY]
@[simp] lemma projY_y₀ (x₀ y₀ : VY) : projY x₀ y₀ y₀ = none := by simp [projY]
@[simp] lemma projY_other (x₀ y₀ : VY) (z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}) :
    projY x₀ y₀ z.1 = some z := by
  unfold projY; have h : ¬ (z.1 = x₀ ∨ z.1 = y₀) := not_or.mpr z.2; simp [h]

/-- Embedding of vertices other than `x₀, y₀` into `MergeVert VY x₀ y₀`. -/
def someEmb (x₀ y₀ : VY) : {u : VY // u ≠ x₀ ∧ u ≠ y₀} ↪ MergeVert VY x₀ y₀ :=
  ⟨some, Option.some_injective _⟩

/-- Merged multigraph `Y'` obtained by identifying non-adjacent vertices `x₀ ≠ y₀` into `none`. -/
def mergeGraph (Y : MultiGraph VY) (x₀ y₀ : VY) : MultiGraph (MergeVert VY x₀ y₀) where
  edgeMult a b :=
    match a, b with
    | none, none => 0
    | none, some z => Y.edgeMult x₀ z.1 + Y.edgeMult y₀ z.1
    | some z, none => Y.edgeMult z.1 x₀ + Y.edgeMult z.1 y₀
    | some z₁, some z₂ => Y.edgeMult z₁.1 z₂.1
  symm a b := by cases a <;> cases b <;> simp [Y.symm]
  loopless a := by cases a <;> simp [Y.loopless]

def mergeList (LY : VY → Finset (Fin 3)) (x₀ y₀ : VY) : MergeVert VY x₀ y₀ → Finset (Fin 3)
  | none => LY x₀ ∩ LY y₀
  | some z => LY z.1

def mergeWeight (wY : VY → ℝ) (x₀ y₀ : VY) : MergeVert VY x₀ y₀ → ℝ
  | none => wY x₀ + wY y₀
  | some z => wY z.1

lemma mergeList_no2 (LY : VY → Finset (Fin 3)) (hno2 : ∀ u, (LY u).card ≠ 2) (x₀ y₀ : VY) :
    ∀ o, (mergeList LY x₀ y₀ o).card ≠ 2 := by
  intro o
  cases o with
  | some z => exact hno2 z.1
  | none =>
    simp only [mergeList]
    have hx := hno2 x₀
    have hy := hno2 y₀
    have hle_x : (LY x₀ ∩ LY y₀).card ≤ (LY x₀).card := Finset.card_le_card Finset.inter_subset_left
    have hle_y : (LY x₀ ∩ LY y₀).card ≤ (LY y₀).card := Finset.card_le_card Finset.inter_subset_right
    have hx3 : (LY x₀).card ≤ 3 := by simpa using Finset.card_le_univ (LY x₀)
    have hy3 : (LY y₀).card ≤ 3 := by simpa using Finset.card_le_univ (LY y₀)
    by_cases h3 : (LY x₀).card = 3 ∧ (LY y₀).card = 3
    · have hux : LY x₀ = Finset.univ := Finset.eq_univ_of_card _ (by simpa using h3.1)
      have huy : LY y₀ = Finset.univ := Finset.eq_univ_of_card _ (by simpa using h3.2)
      rw [hux, huy]; simp
    · omega

lemma mergeList_full_le (LY : VY → Finset (Fin 3)) (x₀ y₀ : VY) :
    (Finset.univ.filter fun o : MergeVert VY x₀ y₀ => (mergeList LY x₀ y₀ o).card = 3).card ≤
      (Finset.univ.filter fun u : VY => (LY u).card = 3).card := by
  let emb : MergeVert VY x₀ y₀ ↪ VY :=
    ⟨Option.elim' x₀ Subtype.val, fun a b hab => by
      cases a with
      | none =>
        cases b with
        | none => rfl
        | some z => exact (z.2.1 hab.symm).elim
      | some z =>
        cases b with
        | none => exact (z.2.1 hab).elim
        | some z' => exact congr_arg some (Subtype.ext hab)⟩
  rw [← Finset.card_map emb]
  apply Finset.card_le_card
  intro u hu
  obtain ⟨o, ho, rfl⟩ := Finset.mem_map.mp hu
  have ho3 : (mergeList LY x₀ y₀ o).card = 3 := (Finset.mem_filter.mp ho).2
  rw [Finset.mem_filter]; refine ⟨Finset.mem_univ _, ?_⟩
  cases o with
  | none =>
    simp only [mergeList] at ho3
    have hle1 : (LY x₀ ∩ LY y₀).card ≤ (LY x₀).card := Finset.card_le_card Finset.inter_subset_left
    have hle2 : (LY x₀).card ≤ 3 := by simpa using Finset.card_le_univ (LY x₀)
    change (LY x₀).card = 3; omega
  | some z => exact ho3

lemma mergeWeight_pos (wY : VY → ℝ) (hwYpos : ∀ u, 0 < wY u) (x₀ y₀ : VY) :
    ∀ o, 0 < mergeWeight wY x₀ y₀ o := by
  intro o; cases o with
  | none => exact add_pos (hwYpos x₀) (hwYpos y₀)
  | some z => exact hwYpos z.1

lemma mergeWeight_li (wY : VY → ℝ) (hwYli : LinearIndependent ℚ wY) (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) :
    LinearIndependent ℚ (mergeWeight wY x₀ y₀) := by
  rw [Fintype.linearIndependent_iff]; intro c hc
  let d : VY → ℚ := fun u => c (projY x₀ y₀ u)
  have hd : ∑ u : VY, d u • wY u = 0 := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ x₀)]
    have hy_er : y₀ ∈ Finset.univ.erase x₀ := Finset.mem_erase.mpr ⟨hxy.symm, Finset.mem_univ y₀⟩
    rw [← Finset.add_sum_erase _ _ hy_er]
    have hrest : ∑ u ∈ (Finset.univ.erase x₀).erase y₀, d u • wY u =
        ∑ z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}, c (some z) • wY z.1 := by
      refine Finset.sum_bij (fun u hu => ⟨u, ⟨(Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1,
        (Finset.mem_erase.mp hu).1⟩⟩) (fun _ _ => Finset.mem_univ _)
        (fun _ _ _ _ h => congr_arg Subtype.val h)
        (fun z _ => ⟨z.1, Finset.mem_erase.mpr ⟨z.2.2, Finset.mem_erase.mpr ⟨z.2.1, Finset.mem_univ _⟩⟩, rfl⟩)
        (fun u hu => by
          dsimp only [d]
          have h1 : u ≠ x₀ := (Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1
          have h2 : u ≠ y₀ := (Finset.mem_erase.mp hu).1
          have hproj : projY x₀ y₀ u = some ⟨u, ⟨h1, h2⟩⟩ := by unfold projY; simp [not_or.mpr ⟨h1, h2⟩]
          rw [hproj])
    rw [hrest]
    rw [Fintype.sum_option] at hc
    simp only [d, projY_x₀, projY_y₀, mergeWeight, smul_add] at hc ⊢
    linarith
  have hd0 := Fintype.linearIndependent_iff.mp hwYli d hd
  intro o
  cases o with
  | none => simpa [d] using hd0 x₀
  | some z => simpa [d] using hd0 z.1

/-- Bijection between colorings of `Y` with `η.val x₀ = η.val y₀` and colorings of `mergeGraph Y x₀ y₀`. -/
def mergeColoringEquiv (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (x₀ y₀ : VY) (hnotadj : ¬ Y.adj x₀ y₀) :
    {η : ListColoring Y LY // η.val x₀ = η.val y₀} ≃
      ListColoring (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) where
  toFun η :=
    { val := fun o => match o with | none => η.1.val x₀ | some z => η.1.val z.1
      mem_list := fun o => by
        cases o with
        | none =>
          simp only [mergeList, Finset.mem_inter]
          exact ⟨η.1.mem_list x₀, η.2 ▸ η.1.mem_list y₀⟩
        | some z => exact η.1.mem_list z.1
      proper := fun a b hadj => by
        cases a with
        | none =>
          cases b with
          | none => unfold MultiGraph.adj mergeGraph at hadj; simp at hadj
          | some z =>
            unfold MultiGraph.adj mergeGraph at hadj; dsimp at hadj
            by_cases h1 : 0 < Y.edgeMult x₀ z.1
            · exact η.1.proper x₀ z.1 h1
            · have h2 : 0 < Y.edgeMult y₀ z.1 := by omega
              exact η.2 ▸ η.1.proper y₀ z.1 h2
        | some z₁ =>
          cases b with
          | none =>
            unfold MultiGraph.adj mergeGraph at hadj; dsimp at hadj
            by_cases h1 : 0 < Y.edgeMult z₁.1 x₀
            · exact η.1.proper z₁.1 x₀ h1
            · have h2 : 0 < Y.edgeMult z₁.1 y₀ := by omega
              exact η.2 ▸ η.1.proper z₁.1 y₀ h2
          | some z₂ => exact η.1.proper z₁.1 z₂.1 hadj }
  invFun ζ :=
    ⟨{ val := fun u => ζ.val (projY x₀ y₀ u)
       mem_list := fun u => by
         unfold projY
         split_ifs with h
         · rcases h with rfl | rfl
           · exact (Finset.mem_inter.mp (ζ.mem_list none)).1
           · exact (Finset.mem_inter.mp (ζ.mem_list none)).2
         · exact ζ.mem_list (some ⟨u, not_or.mp h⟩)
       proper := fun a b hadj => by
         unfold projY
         split_ifs with ha hb hb
         · rcases ha with ha | ha <;> rcases hb with hb | hb
           · rw [ha, hb] at hadj; unfold MultiGraph.adj at hadj; rw [Y.loopless x₀] at hadj; omega
           · rw [ha, hb] at hadj; exact (hnotadj hadj).elim
           · rw [ha, hb] at hadj; exact (hnotadj (by unfold MultiGraph.adj at hadj ⊢; rwa [Y.symm])).elim
           · rw [ha, hb] at hadj; unfold MultiGraph.adj at hadj; rw [Y.loopless y₀] at hadj; omega
         · apply ζ.proper none (some ⟨b, not_or.mp hb⟩)
           unfold MultiGraph.adj mergeGraph; dsimp
           rcases ha with ha | ha <;> rw [ha] at hadj <;> unfold MultiGraph.adj at hadj <;> omega
         · apply ζ.proper (some ⟨a, not_or.mp ha⟩) none
           unfold MultiGraph.adj mergeGraph; dsimp
           rcases hb with hb | hb <;> rw [hb] at hadj <;> unfold MultiGraph.adj at hadj <;> omega
         · exact ζ.proper (some ⟨a, not_or.mp ha⟩) (some ⟨b, not_or.mp hb⟩) hadj },
     by simp⟩
  left_inv η := by
    apply Subtype.ext; apply ListColoring.ext; intro u
    change (match projY x₀ y₀ u with | none => η.1.val x₀ | some z => η.1.val z.1) = η.1.val u
    unfold projY
    split_ifs with h
    · rcases h with hu | hu
      · rw [hu]
      · rw [hu]; exact η.2
    · rfl
  right_inv ζ := by
    apply ListColoring.ext; intro o
    cases o with
    | none => simp
    | some z => simp

lemma mergeGraph_deg_some (Y : MultiGraph VY) (x₀ y₀ : VY) (hxy : x₀ ≠ y₀)
    (z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}) :
    (mergeGraph Y x₀ y₀).deg (some z) = Y.deg z.1 := by
  unfold MultiGraph.deg
  rw [Fintype.sum_option]
  simp only [mergeGraph]
  symm
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ x₀)]
  have hy_er : y₀ ∈ Finset.univ.erase x₀ := Finset.mem_erase.mpr ⟨hxy.symm, Finset.mem_univ y₀⟩
  rw [← Finset.add_sum_erase _ _ hy_er]
  have hrest : ∑ u ∈ (Finset.univ.erase x₀).erase y₀, Y.edgeMult z.1 u =
      ∑ z' : {u : VY // u ≠ x₀ ∧ u ≠ y₀}, Y.edgeMult z.1 z'.1 := by
    refine Finset.sum_bij (fun u hu => ⟨u, ⟨(Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1,
      (Finset.mem_erase.mp hu).1⟩⟩) (fun _ _ => Finset.mem_univ _)
      (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun z' _ => ⟨z'.1, Finset.mem_erase.mpr ⟨z'.2.2, Finset.mem_erase.mpr ⟨z'.2.1, Finset.mem_univ _⟩⟩, rfl⟩)
      (fun _ _ => rfl)
  rw [hrest]; omega

lemma mergeGraph_deg_none (Y : MultiGraph VY) (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀) :
    (mergeGraph Y x₀ y₀).deg none = Y.deg x₀ + Y.deg y₀ := by
  have hxy0 : Y.edgeMult x₀ y₀ = 0 := by unfold MultiGraph.adj at hnotadj; omega
  have hyx0 : Y.edgeMult y₀ x₀ = 0 := by rw [Y.symm]; exact hxy0
  unfold MultiGraph.deg
  rw [Fintype.sum_option]
  simp only [mergeGraph, zero_add, Finset.sum_add_distrib]
  have hsum : ∀ a : VY, (a = x₀ ∨ a = y₀) →
      ∑ z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}, Y.edgeMult a z.1 = ∑ u : VY, Y.edgeMult a u := by
    intro a ha
    symm
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ x₀)]
    have hy_er : y₀ ∈ Finset.univ.erase x₀ := Finset.mem_erase.mpr ⟨hxy.symm, Finset.mem_univ y₀⟩
    rw [← Finset.add_sum_erase _ _ hy_er]
    have h0 : Y.edgeMult a x₀ = 0 ∧ Y.edgeMult a y₀ = 0 := by
      rcases ha with ha | ha
      · rw [ha]; exact ⟨Y.loopless x₀, hxy0⟩
      · rw [ha]; exact ⟨hyx0, Y.loopless y₀⟩
    rw [h0.1, h0.2, zero_add, zero_add]
    refine Finset.sum_bij (fun u hu => ⟨u, ⟨(Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1,
      (Finset.mem_erase.mp hu).1⟩⟩) (fun _ _ => Finset.mem_univ _)
      (fun _ _ _ _ h => congr_arg Subtype.val h)
      (fun z' _ => ⟨z'.1, Finset.mem_erase.mpr ⟨z'.2.2, Finset.mem_erase.mpr ⟨z'.2.1, Finset.mem_univ _⟩⟩, rfl⟩)
      (fun _ _ => rfl)
  rw [hsum x₀ (Or.inl rfl), hsum y₀ (Or.inr rfl)]

lemma spare_merge_some (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}) :
    spare (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) (some z) = spare Y LY z.1 := by
  unfold spare; rw [mergeGraph_deg_some Y x₀ y₀ hxy z]; rfl

/-- Embedding of `Finset VY` avoiding `x₀, y₀` into `Finset (MergeVert VY x₀ y₀)` via `projY`. -/
def projYSet (x₀ y₀ : VY) (T : Finset VY) : Finset (MergeVert VY x₀ y₀) :=
  T.image (projY x₀ y₀)

lemma projYSet_mem_some {x₀ y₀ : VY} {T : Finset VY} {z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}} :
    some z ∈ projYSet x₀ y₀ T ↔ z.1 ∈ T := by
  simp only [projYSet, Finset.mem_image]
  constructor
  · rintro ⟨u, hu, hpu⟩
    unfold projY at hpu
    by_cases h : u = x₀ ∨ u = y₀
    · simp [h] at hpu
    · simp only [h, ↓reduceDIte, Option.some.injEq] at hpu
      have : u = z.1 := congr_arg Subtype.val hpu
      exact this ▸ hu
  · intro hz; exact ⟨z.1, hz, projY_other x₀ y₀ z⟩

lemma projYSet_mem_none {x₀ y₀ : VY} {T : Finset VY} :
    none ∈ projYSet x₀ y₀ T ↔ x₀ ∈ T ∨ y₀ ∈ T := by
  simp only [projYSet, Finset.mem_image]
  constructor
  · rintro ⟨u, hu, hpu⟩
    unfold projY at hpu
    by_cases h : u = x₀ ∨ u = y₀
    · rcases h with rfl | rfl <;> [exact Or.inl hu; exact Or.inr hu]
    · simp [h] at hpu
  · rintro (hx | hy)
    · exact ⟨x₀, hx, projY_x₀ x₀ y₀⟩
    · exact ⟨y₀, hy, projY_y₀ x₀ y₀⟩

lemma projYSet_card_of_not_mem {x₀ y₀ : VY} {T : Finset VY} (hx : x₀ ∉ T) (hy : y₀ ∉ T) :
    (projYSet x₀ y₀ T).card = T.card := by
  unfold projYSet
  apply Finset.card_image_of_injOn
  intro a ha b hb hab
  have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
  have hb' : ¬ (b = x₀ ∨ b = y₀) := by rintro (rfl | rfl) <;> contradiction
  simp only [projY, ha', hb', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hab
  exact hab

lemma projYSet_edgeSum_of_not_mem (Y : MultiGraph VY) {x₀ y₀ : VY} {T : Finset VY}
    (hx : x₀ ∉ T) (hy : y₀ ∉ T) :
    (mergeGraph Y x₀ y₀).edgeSum (projYSet x₀ y₀ T) = Y.edgeSum T := by
  unfold MultiGraph.edgeSum projYSet
  have hinj : Set.InjOn (projY x₀ y₀) (T : Set VY) := by
    intro a ha b hb hab
    have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
    have hb' : ¬ (b = x₀ ∨ b = y₀) := by rintro (rfl | rfl) <;> contradiction
    simp only [projY, ha', hb', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hab
    exact hab
  rw [Finset.sum_image hinj]
  apply Finset.sum_congr rfl; intro a ha
  rw [Finset.sum_image hinj]
  apply Finset.sum_congr rfl; intro b hb
  have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
  have hb' : ¬ (b = x₀ ∨ b = y₀) := by rintro (rfl | rfl) <;> contradiction
  simp [projY, ha', hb', mergeGraph]

lemma projYSet_treeMass_of_not_mem (wY : VY → ℝ) {x₀ y₀ : VY} {T : Finset VY}
    (hx : x₀ ∉ T) (hy : y₀ ∉ T) :
    treeMass (mergeWeight wY x₀ y₀) (projYSet x₀ y₀ T) = treeMass wY T := by
  unfold treeMass projYSet
  rw [Finset.sum_image]
  · apply Finset.sum_congr rfl; intro a ha
    have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
    simp [projY, ha', mergeWeight]
  · intro a ha b hb hab
    have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
    have hb' : ¬ (b = x₀ ∨ b = y₀) := by rintro (rfl | rfl) <;> contradiction
    simp only [projY, ha', hb', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hab
    exact hab

lemma projYSet_treeSpare_of_not_mem (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    {x₀ y₀ : VY} (hxy : x₀ ≠ y₀) {T : Finset VY} (hx : x₀ ∉ T) (hy : y₀ ∉ T) :
    treeSpare (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) (projYSet x₀ y₀ T) = treeSpare Y LY T := by
  unfold treeSpare projYSet
  rw [Finset.sum_image]
  · apply Finset.sum_congr rfl; intro a ha
    have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
    have hproj : projY x₀ y₀ a = some ⟨a, not_or.mp ha'⟩ := by simp [projY, ha']
    rw [hproj, spare_merge_some Y LY x₀ y₀ hxy]
  · intro a ha b hb hab
    have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
    have hb' : ¬ (b = x₀ ∨ b = y₀) := by rintro (rfl | rfl) <;> contradiction
    simp only [projY, ha', hb', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hab
    exact hab

/-- Structure of `pairGraph` components and `activeTrees` in `mergeGraph Y x₀ y₀` vs `Y`
when `η.val x₀ = η.val y₀`. -/
lemma merge_comp_and_activeTrees (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀)
    (p : ColorPair 3) (η : ListColoring Y LY) (heq : η.val x₀ = η.val y₀) :
    let Y' := mergeGraph Y x₀ y₀
    let L' := mergeList LY x₀ y₀
    let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
    (∀ u : VY,
      let K := compOf Y LY p η u
      if x₀ ∈ K ∨ y₀ ∈ K then
        compOf Y' L' p ζ (projY x₀ y₀ u) = projYSet x₀ y₀ (compOf Y LY p η x₀ ∪ compOf Y LY p η y₀)
      else
        compOf Y' L' p ζ (projY x₀ y₀ u) = projYSet x₀ y₀ K) ∧
    (¬ p.mem (η.val x₀) →
      activeTrees Y' L' p ζ =
        (activeTrees Y LY p η).image (projYSet x₀ y₀)) ∧
    (p.mem (η.val x₀) →
      let Kx := compOf Y LY p η x₀
      let Ky := compOf Y LY p η y₀
      let Kn := compOf Y' L' p ζ none
      (Kn ∈ activeTrees Y' L' p ζ ↔ Kx ≠ Ky ∧ Kx ∈ activeTrees Y LY p η ∧ Ky ∈ activeTrees Y LY p η) ∧
      (∀ T' : Finset (MergeVert VY x₀ y₀), T' ∈ activeTrees Y' L' p ζ →
        T' = Kn ∨ ∃ T ∈ activeTrees Y LY p η, x₀ ∉ T ∧ y₀ ∉ T ∧ T' = projYSet x₀ y₀ T) ∧
      (∀ T ∈ activeTrees Y LY p η, x₀ ∉ T → y₀ ∉ T → projYSet x₀ y₀ T ∈ activeTrees Y' L' p ζ)) := by
  intro Y' L' ζ
  have hζ_val : ∀ u : VY, ζ.val (projY x₀ y₀ u) = η.val u := by
    intro u; unfold projY; split_ifs with h
    · rcases h with rfl | rfl <;> [rfl; exact heq]
    · rfl
  have hadj_fwd : ∀ a b : VY, (pairGraph Y LY p η).Adj a b →
      (pairGraph Y' L' p ζ).Adj (projY x₀ y₀ a) (projY x₀ y₀ b) := by
    intro a b hadj
    refine ⟨?_, by rw [hζ_val a]; exact hadj.2.1, by rw [hζ_val b]; exact hadj.2.2⟩
    unfold projY; split_ifs with ha hb hb
    · rcases ha with ha | ha <;> rcases hb with hb | hb
      · have h1 := hadj.1; rw [ha, hb] at h1; unfold MultiGraph.adj at h1; rw [Y.loopless x₀] at h1; omega
      · have h1 := hadj.1; rw [ha, hb] at h1; exact (hnotadj h1).elim
      · have h1 := hadj.1; rw [ha, hb] at h1; exact (hnotadj (by unfold MultiGraph.adj at h1 ⊢; rwa [Y.symm])).elim
      · have h1 := hadj.1; rw [ha, hb] at h1; unfold MultiGraph.adj at h1; rw [Y.loopless y₀] at h1; omega
    · unfold MultiGraph.adj Y' mergeGraph; dsimp
      rcases ha with ha | ha <;> have h1 := hadj.1 <;> rw [ha] at h1 <;> unfold MultiGraph.adj at h1 <;> omega
    · unfold MultiGraph.adj Y' mergeGraph; dsimp
      rcases hb with hb | hb <;> have h1 := hadj.1 <;> rw [hb] at h1 <;> unfold MultiGraph.adj at h1 <;> omega
    · exact hadj.1
  have hreach_fwd : ∀ a b : VY, (pairGraph Y LY p η).Reachable a b →
      (pairGraph Y' L' p ζ).Reachable (projY x₀ y₀ a) (projY x₀ y₀ b) := by
    intro a b ⟨wk⟩
    induction wk with
    | nil => exact SimpleGraph.Reachable.refl _
    | cons hadj _ ih => exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable (hadj_fwd _ _ hadj)) ih
  -- Backward reachability: a walk in `pairGraph Y'` avoiding `none` lifts to `pairGraph Y`;
  -- a walk touching `none` gives reachability to `{x₀, y₀}` in `pairGraph Y`.
  have hwalk_avoid : ∀ {o₁ o₂ : MergeVert VY x₀ y₀} (wk : (pairGraph Y' L' p ζ).Walk o₁ o₂),
      none ∉ wk.support →
      ∀ (z₁ z₂ : {u : VY // u ≠ x₀ ∧ u ≠ y₀}), o₁ = some z₁ → o₂ = some z₂ →
        (pairGraph Y LY p η).Reachable z₁.1 z₂.1 := by
    intro o₁ o₂ wk
    induction wk with
    | nil =>
      intro _ z₁ z₂ h1 h2
      have : z₁ = z₂ := Option.some.inj (h1.symm.trans h2)
      subst this; exact SimpleGraph.Reachable.refl _
    | @cons o₁ om o₂ hadj wk' ih =>
      intro hno z₁ z₂ h1 h2
      have hne_m : om ≠ none := fun hm => hno (hm ▸ (by simp : om ∈ (SimpleGraph.Walk.cons hadj wk').support))
      cases om with
      | none => exact (hne_m rfl).elim
      | some zm =>
        subst h1
        have hadjY : (pairGraph Y LY p η).Adj z₁.1 zm.1 := hadj
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadjY)
          (ih (fun hm => hno (List.mem_cons_of_mem _ hm)) zm z₂ rfl h2)
  have hadj_none_lift : ∀ z : {u : VY // u ≠ x₀ ∧ u ≠ y₀},
      (pairGraph Y' L' p ζ).Adj (some z) none →
      (pairGraph Y LY p η).Adj z.1 x₀ ∨ (pairGraph Y LY p η).Adj z.1 y₀ := by
    intro z hadj
    have hm := hadj.1; unfold MultiGraph.adj Y' mergeGraph at hm; dsimp at hm
    have hpz : p.mem (η.val z.1) := hadj.2.1
    have hpx : p.mem (η.val x₀) := hadj.2.2
    have hpy : p.mem (η.val y₀) := heq ▸ hpx
    by_cases h1 : 0 < Y.edgeMult z.1 x₀
    · exact Or.inl ⟨h1, hpz, hpx⟩
    · exact Or.inr ⟨by unfold MultiGraph.adj; omega, hpz, hpy⟩
  have hreach_none_iff : ∀ u : VY,
      (pairGraph Y' L' p ζ).Reachable (projY x₀ y₀ u) none ↔
        (pairGraph Y LY p η).Reachable u x₀ ∨ (pairGraph Y LY p η).Reachable u y₀ := by
    intro u; constructor
    · rintro ⟨wk⟩
      by_cases hu : u = x₀ ∨ u = y₀
      · rcases hu with rfl | rfl
        · exact Or.inl (SimpleGraph.Reachable.refl _)
        · exact Or.inr (SimpleGraph.Reachable.refl _)
      · have hstep : ∀ {o₁ o₂ : MergeVert VY x₀ y₀} (w : (pairGraph Y' L' p ζ).Walk o₁ o₂),
            o₂ = none → ∀ z : {u : VY // u ≠ x₀ ∧ u ≠ y₀}, o₁ = some z →
              (pairGraph Y LY p η).Reachable z.1 x₀ ∨ (pairGraph Y LY p η).Reachable z.1 y₀ := by
          intro o₁ o₂ w
          induction w with
          | nil => intro h2 z h1; exact absurd (h1.symm.trans h2) (by simp)
          | @cons o₁ om o₂ hadj w' ih =>
            intro h2 z h1; subst h1
            cases om with
            | none =>
              rcases hadj_none_lift z hadj with h | h
              · exact Or.inl (SimpleGraph.Adj.reachable h)
              · exact Or.inr (SimpleGraph.Adj.reachable h)
            | some zm =>
              have hadjY : (pairGraph Y LY p η).Adj z.1 zm.1 := hadj
              rcases ih h2 zm rfl with h | h
              · exact Or.inl (SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadjY) h)
              · exact Or.inr (SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadjY) h)
        exact hstep wk rfl ⟨u, not_or.mp hu⟩ (by unfold projY; simp [hu])
    · rintro (hr | hr)
      · simpa only [projY_x₀] using hreach_fwd u x₀ hr
      · simpa only [projY_y₀] using hreach_fwd u y₀ hr
  have hcomp_eq : ∀ u : VY,
      let K := compOf Y LY p η u
      if x₀ ∈ K ∨ y₀ ∈ K then
        compOf Y' L' p ζ (projY x₀ y₀ u) = projYSet x₀ y₀ (compOf Y LY p η x₀ ∪ compOf Y LY p η y₀)
      else
        compOf Y' L' p ζ (projY x₀ y₀ u) = projYSet x₀ y₀ K := by
    intro u K
    split_ifs with hxyK
    · have hu_none : (pairGraph Y' L' p ζ).Reachable (projY x₀ y₀ u) none := by
        rw [hreach_none_iff]; simpa only [K, compOf, Finset.mem_filter, Finset.mem_univ, true_and] using hxyK
      ext o
      cases o with
      | none =>
        rw [compOf, Finset.mem_filter, projYSet_mem_none, Finset.mem_union]
        simp only [Finset.mem_univ, true_and, mem_compOf_self, true_or, iff_true]
        exact hu_none
      | some z =>
        simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, projYSet_mem_some, Finset.mem_union]
        constructor
        · intro hr
          have hz_none : (pairGraph Y' L' p ζ).Reachable (projY x₀ y₀ z.1) none := by
            rw [projY_other]; exact hr.symm.trans hu_none
          rcases (hreach_none_iff z.1).mp hz_none with h | h
          · exact Or.inl h.symm
          · exact Or.inr h.symm
        · rintro (h | h)
          · exact hu_none.trans (by simpa only [projY_x₀, projY_other] using hreach_fwd x₀ z.1 h)
          · exact hu_none.trans (by simpa only [projY_y₀, projY_other] using hreach_fwd y₀ z.1 h)
    · have hu_not_none : ¬ (pairGraph Y' L' p ζ).Reachable (projY x₀ y₀ u) none := by
        rw [hreach_none_iff]; simpa only [K, compOf, Finset.mem_filter, Finset.mem_univ, true_and] using hxyK
      have hu_ne : ¬ (u = x₀ ∨ u = y₀) := by
        rintro (h | h)
        · exact hxyK (Or.inl (h ▸ mem_compOf_self Y LY p η u))
        · exact hxyK (Or.inr (h ▸ mem_compOf_self Y LY p η u))
      ext o
      cases o with
      | none =>
        simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, projYSet_mem_none]
        exact ⟨fun hr => (hu_not_none hr).elim, fun h => (hxyK h).elim⟩
      | some z =>
        dsimp only [K]
        simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, projYSet_mem_some]
        constructor
        · rintro ⟨wk⟩
          have hno : none ∉ wk.support := fun hm => hu_not_none ⟨wk.takeUntil none hm⟩
          exact hwalk_avoid wk hno ⟨u, not_or.mp hu_ne⟩ z (by unfold projY; simp [hu_ne]) rfl
        · intro hr
          simpa only [projY_other] using hreach_fwd u z.1 hr
  -- Helper: for any `T ∈ activeTrees Y LY p η` with `x₀ ∉ T, y₀ ∉ T`, `projYSet T ∈ activeTrees Y' L' p ζ`.
  have hT_to_Y' : ∀ T ∈ activeTrees Y LY p η, x₀ ∉ T → y₀ ∉ T →
      projYSet x₀ y₀ T ∈ activeTrees Y' L' p ζ := by
    intro T hT hxT hyT
    have hcomp := activeTrees_subset_pairComponents Y LY p η hT
    have hact := (Finset.mem_filter.mp hT).2
    obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
    have hup : p.mem (η.val u) := (Finset.mem_filter.mp huf).2
    have hc := hcomp_eq u; dsimp only at hc
    have hno : ¬ (x₀ ∈ compOf Y LY p η u ∨ y₀ ∈ compOf Y LY p η u) := not_or.mpr ⟨hxT, hyT⟩
    simp only [hno, ↓reduceIte] at hc
    rw [activeTrees, Finset.mem_filter]
    refine ⟨?_, ?_, ?_⟩
    · rw [← hc]
      exact Finset.mem_image.mpr ⟨projY x₀ y₀ u, Finset.mem_filter.mpr ⟨Finset.mem_univ _, by rwa [hζ_val]⟩, rfl⟩
    · rw [projYSet_edgeSum_of_not_mem Y hxT hyT, projYSet_card_of_not_mem hxT hyT]; exact hact.1
    · intro o ho
      cases o with
      | none => exact (hno (projYSet_mem_none.mp ho)).elim
      | some z => exact hact.2 z.1 (projYSet_mem_some.mp ho)
  -- Helper: any `T' ∈ activeTrees Y' L' p ζ` with `none ∉ T'` comes from `T ∈ activeTrees Y LY p η` avoiding `x₀, y₀`.
  have hT'_from_Y : ∀ T' ∈ activeTrees Y' L' p ζ, none ∉ T' →
      ∃ T ∈ activeTrees Y LY p η, x₀ ∉ T ∧ y₀ ∉ T ∧ T' = projYSet x₀ y₀ T := by
    intro T' hT' hnn
    have hcomp := activeTrees_subset_pairComponents Y' L' p ζ hT'
    have hact := (Finset.mem_filter.mp hT').2
    obtain ⟨o, hof, rfl⟩ := Finset.mem_image.mp hcomp
    have hop : p.mem (ζ.val o) := (Finset.mem_filter.mp hof).2
    cases o with
    | none => exact (hnn (mem_compOf_self Y' L' p ζ none)).elim
    | some z =>
      have hc := hcomp_eq z.1; dsimp only at hc
      rw [projY_other] at hc
      have hno : ¬ (x₀ ∈ compOf Y LY p η z.1 ∨ y₀ ∈ compOf Y LY p η z.1) := by
        intro hor; simp only [hor, ↓reduceIte] at hc
        apply hnn; rw [hc, projYSet_mem_none]
        exact Or.inl (Finset.mem_union_left _ (mem_compOf_self Y LY p η x₀))
      simp only [hno, ↓reduceIte] at hc
      have hxT : x₀ ∉ compOf Y LY p η z.1 := fun h => hno (Or.inl h)
      have hyT : y₀ ∉ compOf Y LY p η z.1 := fun h => hno (Or.inr h)
      refine ⟨compOf Y LY p η z.1, ?_, hxT, hyT, hc⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨z.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hop⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        rw [hc, projYSet_edgeSum_of_not_mem Y hxT hyT, projYSet_card_of_not_mem hxT hyT] at h1
        exact h1
      · intro a ha
        have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
        have hmem : some ⟨a, not_or.mp ha'⟩ ∈ compOf Y' L' p ζ (some z) := by
          rw [hc]; exact projYSet_mem_some.mpr ha
        exact hact.2 (some ⟨a, not_or.mp ha'⟩) hmem
  refine ⟨hcomp_eq, ?_, ?_⟩
  · -- `¬ p.mem (η.val x₀)`: `none` is never in any active tree of `Y'`, and `x₀, y₀` are never in any active tree of `Y`.
    intro hnp
    ext T'; simp only [Finset.mem_image]; constructor
    · intro hT'
      have hnn : none ∉ T' := fun hmem => hnp (activeTrees_mem_pair Y' L' hT' hmem)
      obtain ⟨T, hT, _, _, rfl⟩ := hT'_from_Y T' hT' hnn
      exact ⟨T, hT, rfl⟩
    · rintro ⟨T, hT, rfl⟩
      have hxT : x₀ ∉ T := fun h => hnp (activeTrees_mem_pair Y LY hT h)
      have hyT : y₀ ∉ T := fun h => hnp (heq ▸ activeTrees_mem_pair Y LY hT h)
      exact hT_to_Y' T hT hxT hyT
  · -- `p.mem (η.val x₀)`: analyze `Kn = compOf Y' L' p ζ none`!
    intro hxp Kx Ky Kn
    have hyp : p.mem (η.val y₀) := heq ▸ hxp
    have hKn_eq : Kn = projYSet x₀ y₀ (Kx ∪ Ky) := by
      have hc := hcomp_eq x₀; dsimp only at hc
      rw [projY_x₀] at hc
      have hmem : x₀ ∈ compOf Y LY p η x₀ ∨ y₀ ∈ compOf Y LY p η x₀ :=
        Or.inl (mem_compOf_self Y LY p η x₀)
      simpa [hmem, Kn, Kx, Ky] using hc
    have hKn_comp : Kn ∈ pairComponents Y' L' p ζ :=
      Finset.mem_image.mpr ⟨none, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hxp⟩, rfl⟩
    refine ⟨?_, ?_, hT_to_Y'⟩
    · -- `Kn ∈ activeTrees Y' L' p ζ ↔ Kx ≠ Ky ∧ Kx ∈ activeTrees Y ∧ Ky ∈ activeTrees Y`
      have hKx_mem : ∀ u ∈ Kx, p.mem (η.val u) := fun u hu => mem_compOf_mem_pair Y LY hxp hu
      have hKy_mem : ∀ u ∈ Ky, p.mem (η.val u) := fun u hu => mem_compOf_mem_pair Y LY hyp hu
      have hKx_ge := compOf_edgeSum_ge Y LY p η x₀
      have hKy_ge := compOf_edgeSum_ge Y LY p η y₀
      have hKx_pos : 1 ≤ Kx.card := Finset.card_pos.mpr ⟨x₀, mem_compOf_self Y LY p η x₀⟩
      have hKy_pos : 1 ≤ Ky.card := Finset.card_pos.mpr ⟨y₀, mem_compOf_self Y LY p η y₀⟩
      by_cases hKeq : Kx = Ky
      · -- Case `Kx = Ky`: `Kn` merges two vertices of `Kx`, so `edgeSum Kn = edgeSum Kx ≥ 2 * Kn.card > 2 * (Kn.card - 1)`!
        simp only [hKeq, ne_eq, not_true_eq_false, false_and, iff_false]
        intro hKn_act
        have htree := (Finset.mem_filter.mp hKn_act).2.1
        have hx0_in : x₀ ∈ Ky := hKeq ▸ mem_compOf_self Y LY p η x₀
        have hy0_in : y₀ ∈ Ky := mem_compOf_self Y LY p η y₀
        have hKn_Ky : Kn = projYSet x₀ y₀ Ky := by rw [hKn_eq, hKeq, Finset.union_idempotent]
        have hcard_Kn : Kn.card + 1 = Ky.card := by
          have hsub : Ky = insert x₀ (insert y₀ ((Ky.erase x₀).erase y₀)) := by
            ext u
            by_cases h1 : u = x₀
            · subst u; simp [hx0_in]
            · by_cases h2 : u = y₀
              · subst u; simp [h1, hy0_in]
              · simp [h1, h2]
          have hKn_ins : Kn = insert none (((Ky.erase x₀).erase y₀).image (projY x₀ y₀)) := by
            conv_lhs => rw [hKn_Ky, hsub]
            unfold projYSet
            rw [Finset.image_insert, Finset.image_insert, projY_x₀, projY_y₀, Finset.insert_idem]
          have hnone_not : none ∉ ((Ky.erase x₀).erase y₀).image (projY x₀ y₀) := by
            intro hm; rcases Finset.mem_image.mp hm with ⟨u, hu, hpu⟩
            have hne : ¬ (u = x₀ ∨ u = y₀) := by
              rintro (rfl | rfl)
              · exact (Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1 rfl
              · exact (Finset.mem_erase.mp hu).1 rfl
            simp [projY, hne] at hpu
          have hcard_rest : (((Ky.erase x₀).erase y₀).image (projY x₀ y₀)).card = ((Ky.erase x₀).erase y₀).card :=
            projYSet_card_of_not_mem (by simp) (by simp)
          have hcard_Ky : Ky.card = ((Ky.erase x₀).erase y₀).card + 2 := by
            rw [Finset.card_erase_of_mem (Finset.mem_erase.mpr ⟨hxy.symm, hy0_in⟩),
              Finset.card_erase_of_mem hx0_in]
            have h2 : 2 ≤ Ky.card := by
              have hsub2 : ({x₀, y₀} : Finset VY) ⊆ Ky := by
                intro u hu; rcases Finset.mem_insert.mp hu with rfl | hu'
                · exact hx0_in
                · exact Finset.mem_singleton.mp hu' ▸ hy0_in
              have := Finset.card_le_card hsub2
              rwa [Finset.card_pair hxy] at this
            omega
          rw [hKn_ins, Finset.card_insert_of_notMem hnone_not, hcard_rest]; omega
        have hedge_Kn : Y'.edgeSum Kn = Y.edgeSum Ky := by
          let R := (Ky.erase x₀).erase y₀
          have hxR : x₀ ∉ R := by simp [R]
          have hyR : y₀ ∉ R := by simp [R]
          have hKn_ins : Kn = insert none (projYSet x₀ y₀ R) := by
            rw [hKn_Ky]
            have hsub : Ky = insert x₀ (insert y₀ R) := by
              ext u
              by_cases h1 : u = x₀
              · subst u; simp [hx0_in]
              · by_cases h2 : u = y₀
                · subst u; simp [h1, hy0_in]
                · simp [h1, h2, R]
            rw [hsub]; unfold projYSet
            rw [Finset.image_insert, Finset.image_insert, projY_x₀, projY_y₀, Finset.insert_idem]
          have hnone_not : none ∉ projYSet x₀ y₀ R := by
            rw [projYSet_mem_none]; exact not_or.mpr ⟨hxR, hyR⟩
          have hKy_ins : Ky = insert x₀ (insert y₀ R) := by
            ext u
            by_cases h1 : u = x₀
            · subst u; simp [hx0_in]
            · by_cases h2 : u = y₀
              · subst u; simp [h1, hy0_in]
              · simp [h1, h2, R]
          have hx_not_yR : x₀ ∉ insert y₀ R := by simp [hxy, hxR]
          have hxy0 : Y.edgeMult x₀ y₀ = 0 := by unfold MultiGraph.adj at hnotadj; omega
          have hyx0 : Y.edgeMult y₀ x₀ = 0 := by rw [Y.symm]; exact hxy0
          have hR_ne : ∀ u ∈ R, ¬ (u = x₀ ∨ u = y₀) := fun u hu hor => by
            rcases hor with rfl | rfl; exact hxR hu; exact hyR hu
          have hR_inj : Set.InjOn (projY x₀ y₀) (R : Set VY) := by
            intro u₁ hu₁ u₂ hu₂ h
            have h1 := hR_ne u₁ hu₁; have h2 := hR_ne u₂ hu₂
            simp only [projY, h1, h2, ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at h; exact h
          have hlhs : Y'.edgeSum Kn =
              (∑ u ∈ R, Y.edgeMult x₀ u + ∑ u ∈ R, Y.edgeMult y₀ u) +
              (∑ u ∈ R, Y.edgeMult u x₀ + ∑ u ∈ R, Y.edgeMult u y₀) + Y.edgeSum R := by
            rw [hKn_ins]; unfold MultiGraph.edgeSum
            rw [Finset.sum_insert hnone_not]
            simp_rw [Finset.sum_insert hnone_not]
            rw [Finset.sum_add_distrib, Y'.loopless none, zero_add]
            have h1 : ∑ b ∈ projYSet x₀ y₀ R, Y'.edgeMult none b =
                ∑ u ∈ R, Y.edgeMult x₀ u + ∑ u ∈ R, Y.edgeMult y₀ u := by
              rw [← Finset.sum_add_distrib]; unfold projYSet
              rw [Finset.sum_image hR_inj]
              apply Finset.sum_congr rfl; intro u hu
              have hu' := hR_ne u hu
              simp [projY, hu', Y', mergeGraph]
            have h2 : ∑ a ∈ projYSet x₀ y₀ R, Y'.edgeMult a none =
                ∑ u ∈ R, Y.edgeMult u x₀ + ∑ u ∈ R, Y.edgeMult u y₀ := by
              rw [← Finset.sum_add_distrib]; unfold projYSet
              rw [Finset.sum_image hR_inj]
              apply Finset.sum_congr rfl; intro u hu
              have hu' := hR_ne u hu
              simp [projY, hu', Y', mergeGraph]
            have h3 : ∑ a ∈ projYSet x₀ y₀ R, ∑ b ∈ projYSet x₀ y₀ R, Y'.edgeMult a b = Y.edgeSum R :=
              projYSet_edgeSum_of_not_mem Y hxR hyR
            rw [h1, h2, h3]; unfold MultiGraph.edgeSum; omega
          have hrhs : Y.edgeSum Ky =
              (∑ u ∈ R, Y.edgeMult x₀ u + ∑ u ∈ R, Y.edgeMult y₀ u) +
              (∑ u ∈ R, Y.edgeMult u x₀ + ∑ u ∈ R, Y.edgeMult u y₀) + Y.edgeSum R := by
            conv_lhs => rw [hKy_ins]
            unfold MultiGraph.edgeSum
            rw [Finset.sum_insert hx_not_yR, Finset.sum_insert hyR]
            simp_rw [Finset.sum_insert hx_not_yR, Finset.sum_insert hyR]
            rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Y.loopless x₀, Y.loopless y₀, hxy0, hyx0]
            omega
          rw [hlhs, hrhs]
        have hKn_pos : 1 ≤ Kn.card := Finset.card_pos.mpr ⟨none, mem_compOf_self Y' L' p ζ none⟩
        have hKy_ge' : 2 * (Ky.card - 1) ≤ Y.edgeSum Ky := hKy_ge
        change Y'.edgeSum Kn = 2 * (Kn.card - 1) at htree
        omega
      · -- Case `Kx ≠ Ky`: `Kx` and `Ky` are disjoint components!
        have hdisj : Disjoint Kx Ky := by
          rw [Finset.disjoint_left]; intro u hu1 hu2
          apply hKeq
          have hr1 : (pairGraph Y LY p η).Reachable x₀ u := (Finset.mem_filter.mp hu1).2
          have hr2 : (pairGraph Y LY p η).Reachable y₀ u := (Finset.mem_filter.mp hu2).2
          ext w; simp only [Kx, Ky, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
          exact ⟨fun h => (hr2.trans hr1.symm).trans h, fun h => (hr1.trans hr2.symm).trans h⟩
        have hy_not_Kx : y₀ ∉ Kx := Finset.disjoint_right.mp hdisj (mem_compOf_self Y LY p η y₀)
        have hx_not_Ky : x₀ ∉ Ky := Finset.disjoint_left.mp hdisj (mem_compOf_self Y LY p η x₀)
        let Rx := Kx.erase x₀
        let Ry := Ky.erase y₀
        have hdisj_R : Disjoint Rx Ry := hdisj.mono (Finset.erase_subset _ _) (Finset.erase_subset _ _)
        have hno_cross : ∀ a ∈ Kx, ∀ b ∈ Ky, Y.edgeMult a b = 0 := by
          intro a ha b hb; by_contra hne
          have hadj : (pairGraph Y LY p η).Adj a b := ⟨Nat.pos_of_ne_zero hne, hKx_mem a ha, hKy_mem b hb⟩
          have hr : (pairGraph Y LY p η).Reachable x₀ b :=
            ((Finset.mem_filter.mp ha).2).trans (SimpleGraph.Adj.reachable hadj)
          exact Finset.disjoint_left.mp hdisj (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hr⟩) hb
        have hx_not_R : x₀ ∉ Rx ∪ Ry := by simp [Rx, Ry, hx_not_Ky]
        have hy_not_R : y₀ ∉ Rx ∪ Ry := by simp [Rx, Ry, hy_not_Kx]
        have hKn_ins : Kn = insert none (projYSet x₀ y₀ (Rx ∪ Ry)) := by
          rw [hKn_eq]
          have hunion : Kx ∪ Ky = insert x₀ (insert y₀ (Rx ∪ Ry)) := by
            ext u
            by_cases h1 : u = x₀
            · subst u; simp [Kx, mem_compOf_self]
            · by_cases h2 : u = y₀
              · subst u; simp [Ky, h1, mem_compOf_self]
              · simp [Rx, Ry, h1, h2]
          rw [hunion]; unfold projYSet
          rw [Finset.image_insert, Finset.image_insert, projY_x₀, projY_y₀, Finset.insert_idem]
        have hnone_not : none ∉ projYSet x₀ y₀ (Rx ∪ Ry) := by
          rw [projYSet_mem_none]; exact not_or.mpr ⟨hx_not_R, hy_not_R⟩
        have hcard_Kn : Kn.card + 1 = Kx.card + Ky.card := by
          rw [hKn_ins, Finset.card_insert_of_notMem hnone_not,
            projYSet_card_of_not_mem hx_not_R hy_not_R, Finset.card_union_of_disjoint hdisj_R]
          have hcx : Rx.card = Kx.card - 1 := Finset.card_erase_of_mem (mem_compOf_self Y LY p η x₀)
          have hcy : Ry.card = Ky.card - 1 := Finset.card_erase_of_mem (mem_compOf_self Y LY p η y₀)
          omega
        have hedge_Kn : Y'.edgeSum Kn = Y.edgeSum Kx + Y.edgeSum Ky := by
          have hKx_ins : Kx = insert x₀ Rx := (Finset.insert_erase (mem_compOf_self Y LY p η x₀)).symm
          have hKy_ins : Ky = insert y₀ Ry := (Finset.insert_erase (mem_compOf_self Y LY p η y₀)).symm
          have hxRx : x₀ ∉ Rx := Finset.notMem_erase x₀ Kx
          have hyRy : y₀ ∉ Ry := Finset.notMem_erase y₀ Ky
          have h1 : ∑ a ∈ projYSet x₀ y₀ (Rx ∪ Ry), Y'.edgeMult none a =
              ∑ u ∈ Rx, Y.edgeMult x₀ u + ∑ u ∈ Ry, Y.edgeMult y₀ u := by
            unfold projYSet; rw [Finset.sum_image]
            · rw [Finset.sum_union hdisj_R]
              have hRx : ∑ u ∈ Rx, Y'.edgeMult none (projY x₀ y₀ u) = ∑ u ∈ Rx, Y.edgeMult x₀ u := by
                apply Finset.sum_congr rfl; intro u hu
                have hu' : ¬ (u = x₀ ∨ u = y₀) := by
                  rintro (h | h); exact hxRx (h ▸ hu); exact hy_not_Kx (Finset.mem_of_mem_erase (h ▸ hu))
                have hyu0 : Y.edgeMult y₀ u = 0 := by
                  rw [Y.symm]; exact hno_cross u (Finset.mem_of_mem_erase hu) y₀ (mem_compOf_self Y LY p η y₀)
                simp [projY, hu', Y', mergeGraph, hyu0]
              have hRy : ∑ u ∈ Ry, Y'.edgeMult none (projY x₀ y₀ u) = ∑ u ∈ Ry, Y.edgeMult y₀ u := by
                apply Finset.sum_congr rfl; intro u hu
                have hu' : ¬ (u = x₀ ∨ u = y₀) := by
                  rintro (h | h); exact hx_not_Ky (Finset.mem_of_mem_erase (h ▸ hu)); exact hyRy (h ▸ hu)
                have hxu0 : Y.edgeMult x₀ u = 0 :=
                  hno_cross x₀ (mem_compOf_self Y LY p η x₀) u (Finset.mem_of_mem_erase hu)
                simp [projY, hu', Y', mergeGraph, hxu0]
              rw [hRx, hRy]
            · intro u₁ hu₁ u₂ hu₂ h
              have h1 : ¬ (u₁ = x₀ ∨ u₁ = y₀) := fun hor => by
                rcases hor with rfl | rfl; exact hx_not_R hu₁; exact hy_not_R hu₁
              have h2 : ¬ (u₂ = x₀ ∨ u₂ = y₀) := fun hor => by
                rcases hor with rfl | rfl; exact hx_not_R hu₂; exact hy_not_R hu₂
              simp only [projY, h1, h2, ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at h; exact h
          have h2 : ∑ a ∈ projYSet x₀ y₀ (Rx ∪ Ry), Y'.edgeMult a none =
              ∑ u ∈ Rx, Y.edgeMult u x₀ + ∑ u ∈ Ry, Y.edgeMult u y₀ := by
            have : ∑ a ∈ projYSet x₀ y₀ (Rx ∪ Ry), Y'.edgeMult a none =
                ∑ a ∈ projYSet x₀ y₀ (Rx ∪ Ry), Y'.edgeMult none a :=
              Finset.sum_congr rfl fun a _ => Y'.symm a none
            rw [this, h1]; congr 1 <;> exact Finset.sum_congr rfl fun u _ => Y.symm _ _
          have h3 : Y.edgeSum (Rx ∪ Ry) = Y.edgeSum Rx + Y.edgeSum Ry := by
            unfold MultiGraph.edgeSum
            rw [Finset.sum_union hdisj_R]
            have hA : ∑ a ∈ Rx, ∑ b ∈ Rx ∪ Ry, Y.edgeMult a b = ∑ a ∈ Rx, ∑ b ∈ Rx, Y.edgeMult a b := by
              apply Finset.sum_congr rfl; intro a ha
              rw [Finset.sum_union hdisj_R, Finset.sum_eq_zero (fun b hb =>
                hno_cross a (Finset.mem_of_mem_erase ha) b (Finset.mem_of_mem_erase hb)), add_zero]
            have hB : ∑ a ∈ Ry, ∑ b ∈ Rx ∪ Ry, Y.edgeMult a b = ∑ a ∈ Ry, ∑ b ∈ Ry, Y.edgeMult a b := by
              apply Finset.sum_congr rfl; intro a ha
              rw [Finset.sum_union hdisj_R, Finset.sum_eq_zero (fun b hb => by
                rw [Y.symm]; exact hno_cross b (Finset.mem_of_mem_erase hb) a (Finset.mem_of_mem_erase ha)), zero_add]
            rw [hA, hB]
          have hKn_sum : Y'.edgeSum Kn =
              (∑ u ∈ Rx, Y.edgeMult x₀ u + ∑ u ∈ Ry, Y.edgeMult y₀ u) +
              (∑ u ∈ Rx, Y.edgeMult u x₀ + ∑ u ∈ Ry, Y.edgeMult u y₀) + (Y.edgeSum Rx + Y.edgeSum Ry) := by
            rw [hKn_ins]; unfold MultiGraph.edgeSum
            rw [Finset.sum_insert hnone_not]
            simp_rw [Finset.sum_insert hnone_not]
            rw [Finset.sum_add_distrib, Y'.loopless none, zero_add, h1, h2]
            have h4 : ∑ a ∈ projYSet x₀ y₀ (Rx ∪ Ry), ∑ b ∈ projYSet x₀ y₀ (Rx ∪ Ry), Y'.edgeMult a b =
                Y.edgeSum (Rx ∪ Ry) := projYSet_edgeSum_of_not_mem Y hx_not_R hy_not_R
            rw [h4, h3]; unfold MultiGraph.edgeSum; omega
          have hKx_sum : Y.edgeSum Kx = ∑ u ∈ Rx, Y.edgeMult x₀ u + ∑ u ∈ Rx, Y.edgeMult u x₀ + Y.edgeSum Rx := by
            conv_lhs => rw [hKx_ins]
            unfold MultiGraph.edgeSum
            rw [Finset.sum_insert hxRx]
            simp_rw [Finset.sum_insert hxRx]
            rw [Finset.sum_add_distrib, Y.loopless x₀, zero_add]; omega
          have hKy_sum : Y.edgeSum Ky = ∑ u ∈ Ry, Y.edgeMult y₀ u + ∑ u ∈ Ry, Y.edgeMult u y₀ + Y.edgeSum Ry := by
            conv_lhs => rw [hKy_ins]
            unfold MultiGraph.edgeSum
            rw [Finset.sum_insert hyRy]
            simp_rw [Finset.sum_insert hyRy]
            rw [Finset.sum_add_distrib, Y.loopless y₀, zero_add]; omega
          omega
        simp only [hKeq, ne_eq, not_false_eq_true, true_and]
        unfold activeTrees
        have hKx_comp : Kx ∈ pairComponents Y LY p η :=
          Finset.mem_image.mpr ⟨x₀, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hxp⟩, rfl⟩
        have hKy_comp : Ky ∈ pairComponents Y LY p η :=
          Finset.mem_image.mpr ⟨y₀, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hyp⟩, rfl⟩
        simp only [Finset.mem_filter, hKn_comp, hKx_comp, hKy_comp, true_and]
        constructor
        · rintro ⟨htree, hlists⟩
          have hKx_ge' : 2 * (Kx.card - 1) ≤ Y.edgeSum Kx := hKx_ge
          have hKy_ge' : 2 * (Ky.card - 1) ≤ Y.edgeSum Ky := hKy_ge
          have htx : Y.edgeSum Kx = 2 * (Kx.card - 1) := by omega
          have hty : Y.edgeSum Ky = 2 * (Ky.card - 1) := by omega
          refine ⟨⟨htx, fun u hu => ?_⟩, ⟨hty, fun u hu => ?_⟩⟩
          · by_cases hux : u = x₀
            · subst hux
              have := hlists none (mem_compOf_self Y' L' p ζ none)
              exact ⟨(Finset.mem_inter.mp this.1).1, (Finset.mem_inter.mp this.2).1⟩
            · have huy : u ≠ y₀ := fun h => hy_not_Kx (h ▸ hu)
              have hmem : some ⟨u, ⟨hux, huy⟩⟩ ∈ Kn := by
                rw [hKn_eq]; exact projYSet_mem_some.mpr (Finset.mem_union_left _ hu)
              exact hlists _ hmem
          · by_cases huy : u = y₀
            · subst huy
              have := hlists none (mem_compOf_self Y' L' p ζ none)
              exact ⟨(Finset.mem_inter.mp this.1).2, (Finset.mem_inter.mp this.2).2⟩
            · have hux : u ≠ x₀ := fun h => hx_not_Ky (h ▸ hu)
              have hmem : some ⟨u, ⟨hux, huy⟩⟩ ∈ Kn := by
                rw [hKn_eq]; exact projYSet_mem_some.mpr (Finset.mem_union_right _ hu)
              exact hlists _ hmem
        · rintro ⟨⟨htx, hlx⟩, ⟨hty, hly⟩⟩
          refine ⟨by omega, fun o ho => ?_⟩
          cases o with
          | none =>
            have h1 := hlx x₀ (mem_compOf_self Y LY p η x₀)
            have h2 := hly y₀ (mem_compOf_self Y LY p η y₀)
            exact ⟨Finset.mem_inter.mpr ⟨h1.1, h2.1⟩, Finset.mem_inter.mpr ⟨h1.2, h2.2⟩⟩
          | some z =>
            rw [hKn_eq, projYSet_mem_some, Finset.mem_union] at ho
            rcases ho with h | h
            · exact hlx z.1 h
            · exact hly z.1 h
    · intro T' hT'
      by_cases hnone : none ∈ T'
      · left
        have hcomp := activeTrees_subset_pairComponents Y' L' p ζ hT'
        obtain ⟨o, _, rfl⟩ := Finset.mem_image.mp hcomp
        have hr : (pairGraph Y' L' p ζ).Reachable o none := (Finset.mem_filter.mp hnone).2
        ext w; simp only [Kn, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
      · right; exact hT'_from_Y T' hT' hnone

/-- Unmerging `cubeMap` on `Y'` into `cubeMap` on `Y` when `η.val x₀ = η.val y₀`. -/
lemma unmerge_cubeMap_eq (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀) (p : ColorPair 3)
    (η : ListColoring Y LY) (heq : η.val x₀ = η.val y₀)
    (b' : {T' // T' ∈ activeTrees (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
      (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)} → Bool)
    (b : {T // T ∈ activeTrees Y LY p η} → Bool)
    (hmatch_other : ∀ (T : Finset VY) (hT : T ∈ activeTrees Y LY p η)
      (hT' : projYSet x₀ y₀ T ∈ activeTrees (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
        (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)),
      x₀ ∉ T → y₀ ∉ T → b ⟨T, hT⟩ = b' ⟨projYSet x₀ y₀ T, hT'⟩)
    (hmatch_x : ∀ (T : Finset VY) (hT : T ∈ activeTrees Y LY p η), x₀ ∈ T →
      b ⟨T, hT⟩ = if h : compOf (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
          (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) none ∈
          activeTrees (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
            (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)
        then b' ⟨_, h⟩ else false)
    (hmatch_y : ∀ (T : Finset VY) (hT : T ∈ activeTrees Y LY p η), y₀ ∈ T →
      b ⟨T, hT⟩ = if h : compOf (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
          (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) none ∈
          activeTrees (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
            (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)
        then b' ⟨_, h⟩ else false) :
    ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm
      (cubeMap (mergeGraph Y x₀ y₀) (mergeList LY x₀ y₀) p
        (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) b')).1 =
      cubeMap Y LY p η b := by
  let Y' := mergeGraph Y x₀ y₀
  let L' := mergeList LY x₀ y₀
  let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
  have hm := merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq
  have hζ_val : ∀ u : VY, ζ.val (projY x₀ y₀ u) = η.val u := by
    intro u; unfold projY; split_ifs with h
    · rcases h with rfl | rfl <;> [rfl; exact heq]
    · rfl
  apply ListColoring.ext; intro u
  change (cubeMap Y' L' p ζ b').val (projY x₀ y₀ u) = (cubeMap Y LY p η b).val u
  by_cases hu : ∃ T ∈ activeTrees Y LY p η, u ∈ T
  · obtain ⟨T, hT, huT⟩ := hu
    rw [cubeMap_val_mem Y LY p η b hT huT]
    by_cases hxyT : x₀ ∈ T ∨ y₀ ∈ T
    · -- `T` contains `x₀` or `y₀`, so `p.mem (η.val x₀)` and `projY u ∈ Kn`!
      have hxp : p.mem (η.val x₀) := by
        rcases hxyT with hx | hy
        · exact activeTrees_mem_pair Y LY hT hx
        · exact heq.symm ▸ activeTrees_mem_pair Y LY hT hy
      have hm2 := hm.2.2 hxp
      have hTeq : T = compOf Y LY p η u := by
        have hcomp := activeTrees_subset_pairComponents Y LY p η hT
        obtain ⟨a, _, rfl⟩ := Finset.mem_image.mp hcomp
        have hr : (pairGraph Y LY p η).Reachable a u := (Finset.mem_filter.mp huT).2
        ext w; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
      have hproj_in_Kn : projY x₀ y₀ u ∈ compOf Y' L' p ζ none := by
        have hc := hm.1 u; dsimp only at hc
        have hxyKu : x₀ ∈ compOf Y LY p η u ∨ y₀ ∈ compOf Y LY p η u := hTeq ▸ hxyT
        simp only [hxyKu, ↓reduceIte] at hc
        have hself : projY x₀ y₀ u ∈ compOf Y' L' p ζ (projY x₀ y₀ u) := mem_compOf_self Y' L' p ζ _
        have hc0 := hm.1 x₀; dsimp only at hc0
        have hxyKx : x₀ ∈ compOf Y LY p η x₀ ∨ y₀ ∈ compOf Y LY p η x₀ := Or.inl (mem_compOf_self _ _ _ _ _)
        simp only [hxyKx, projY_x₀, ↓reduceIte] at hc0
        rw [hc0, ← hc]; exact hself
      have hbT : b ⟨T, hT⟩ = if h : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ then b' ⟨_, h⟩ else false := by
        rcases hxyT with hx | hy
        · exact hmatch_x T hT hx
        · exact hmatch_y T hT hy
      by_cases hKn : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ
      · rw [cubeMap_val_mem Y' L' p ζ b' hKn hproj_in_Kn, hbT, dif_pos hKn, hζ_val u]
      · have hnot : ∀ T' ∈ activeTrees Y' L' p ζ, projY x₀ y₀ u ∉ T' := by
          intro T' hT' hmem
          rcases hm2.2.1 T' hT' with rfl | ⟨T₀, hT₀, hx0, hy0, rfl⟩
          · exact hKn hT'
          · -- `projY u ∈ projYSet T₀` with `x₀, y₀ ∉ T₀` implies `u ∈ T₀`, contradicting disjointness of `T` and `T₀`!
            have huT0 : u ∈ T₀ := by
              rcases Finset.mem_image.mp hmem with ⟨a, ha, hap⟩
              have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
              have hu' : ¬ (u = x₀ ∨ u = y₀) := by
                rintro (rfl | rfl)
                · simp [projY, ha'] at hap
                · simp [projY, ha'] at hap
              simp only [projY, ha', hu', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hap
              exact hap ▸ ha
            have hT_eq : T = T₀ := by
              by_contra hne
              exact Finset.disjoint_left.mp (activeTrees_disjoint Y LY hT hT₀ hne) huT huT0
            subst hT_eq; rcases hxyT with hx | hy <;> contradiction
        rw [cubeMap_val_not_mem Y' L' p ζ b' hnot, hbT, dif_neg hKn, hζ_val u]; rfl
    · -- `x₀ ∉ T ∧ y₀ ∉ T`: `projYSet T` is active in `Y'`!
      have hxT : x₀ ∉ T := fun h => hxyT (Or.inl h)
      have hyT : y₀ ∉ T := fun h => hxyT (Or.inr h)
      have hT' : projYSet x₀ y₀ T ∈ activeTrees Y' L' p ζ := by
        by_cases hxp : p.mem (η.val x₀)
        · exact (hm.2.2 hxp).2.2 T hT hxT hyT
        · rw [hm.2.1 hxp]; exact Finset.mem_image_of_mem _ hT
      have huT' : projY x₀ y₀ u ∈ projYSet x₀ y₀ T := Finset.mem_image_of_mem _ huT
      rw [cubeMap_val_mem Y' L' p ζ b' hT' huT', hmatch_other T hT hT' hxT hyT, hζ_val u]
  · push Not at hu
    rw [cubeMap_val_not_mem Y LY p η b hu]
    have hnot' : ∀ T' ∈ activeTrees Y' L' p ζ, projY x₀ y₀ u ∉ T' := by
      intro T' hT' hmem
      by_cases hxp : p.mem (η.val x₀)
      · rcases (hm.2.2 hxp).2.1 T' hT' with rfl | ⟨T, hT, hxT, hyT, rfl⟩
        · have ⟨hKneq, hKx_act, hKy_act⟩ := (hm.2.2 hxp).1.mp hT'
          have hKn_eq : compOf Y' L' p ζ none = projYSet x₀ y₀ (compOf Y LY p η x₀ ∪ compOf Y LY p η y₀) := by
            have hc0 := hm.1 x₀; dsimp only at hc0
            have hxyKx : x₀ ∈ compOf Y LY p η x₀ ∨ y₀ ∈ compOf Y LY p η x₀ := Or.inl (mem_compOf_self _ _ _ _ _)
            simpa [hxyKx, projY_x₀] using hc0
          rw [hKn_eq] at hmem
          rcases Finset.mem_image.mp hmem with ⟨a, ha, hap⟩
          by_cases hu' : u = x₀ ∨ u = y₀
          · rcases hu' with rfl | rfl
            · exact hu _ hKx_act (mem_compOf_self _ _ _ _ _)
            · exact hu _ hKy_act (mem_compOf_self _ _ _ _ _)
          · have ha' : ¬ (a = x₀ ∨ a = y₀) := by
              rintro (rfl | rfl) <;> simp [projY, hu'] at hap
            simp only [projY, ha', hu', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hap
            subst hap
            rcases Finset.mem_union.mp ha with h | h
            · exact hu _ hKx_act h
            · exact hu _ hKy_act h
        · rcases Finset.mem_image.mp hmem with ⟨a, ha, hap⟩
          have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
          have hu' : ¬ (u = x₀ ∨ u = y₀) := by rintro (rfl | rfl) <;> simp [projY, ha'] at hap
          simp only [projY, ha', hu', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hap
          exact hu T hT (hap ▸ ha)
      · rw [hm.2.1 hxp] at hT'
        obtain ⟨T, hT, rfl⟩ := Finset.mem_image.mp hT'
        have hxT : x₀ ∉ T := fun h => hxp (activeTrees_mem_pair Y LY hT h)
        have hyT : y₀ ∉ T := fun h => hxp (heq ▸ activeTrees_mem_pair Y LY hT h)
        rcases Finset.mem_image.mp hmem with ⟨a, ha, hap⟩
        have ha' : ¬ (a = x₀ ∨ a = y₀) := by rintro (rfl | rfl) <;> contradiction
        have hu' : ¬ (u = x₀ ∨ u = y₀) := by rintro (rfl | rfl) <;> simp [projY, ha'] at hap
        simp only [projY, ha', hu', ↓reduceDIte, Option.some.injEq, Subtype.mk.injEq] at hap
        exact hu T hT (hap ▸ ha)
    rw [cubeMap_val_not_mem Y' L' p ζ b' hnot', hζ_val u]

/-- When `η.val x₀ = η.val y₀ ∉ p`, `Y'` matches `Y` on `pairOp` and `cubeWeightedCurrent`! -/
lemma merge_match_outside (Y : MultiGraph VY) (LY : VY → Finset (Fin 3)) (wY : VY → ℝ)
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀)
    (p : ColorPair 3) (fY : ListColoring Y LY → ℝ)
    (η : ListColoring Y LY) (heq : η.val x₀ = η.val y₀) (hnotp : ¬ p.mem (η.val x₀)) :
    let Y' := mergeGraph Y x₀ y₀
    let L' := mergeList LY x₀ y₀
    let w'M := mergeWeight wY x₀ y₀
    let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
    let fY' : ListColoring Y' L' → ℝ := fun z => fY ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm z).1
    (activeTrees Y' L' p ζ).card = (activeTrees Y LY p η).card ∧
    pairOp Y' L' w'M p fY' ζ = pairOp Y LY wY p fY η ∧
    cubeWeightedCurrent Y' L' w'M p (fun T' => (treeSpare Y' L' T' : ℝ)) fY' ζ =
      cubeWeightedCurrent Y LY wY p (fun T => (treeSpare Y LY T : ℝ)) fY η := by
  intro Y' L' w'M ζ fY'
  have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.1 hnotp
  have hx_not : ∀ T ∈ activeTrees Y LY p η, x₀ ∉ T := fun T hT hx => hnotp (activeTrees_mem_pair Y LY hT hx)
  have hy_not : ∀ T ∈ activeTrees Y LY p η, y₀ ∉ T := fun T hT hy => hnotp (heq ▸ activeTrees_mem_pair Y LY hT hy)
  have hinj_on : Set.InjOn (projYSet x₀ y₀) (activeTrees Y LY p η : Set (Finset VY)) := by
    intro T₁ hT₁ T₂ hT₂ hpeq
    ext u
    have h1 : x₀ ∉ T₁ ∧ y₀ ∉ T₁ := ⟨hx_not T₁ hT₁, hy_not T₁ hT₁⟩
    have h2 : x₀ ∉ T₂ ∧ y₀ ∉ T₂ := ⟨hx_not T₂ hT₂, hy_not T₂ hT₂⟩
    by_cases hu : u = x₀ ∨ u = y₀
    · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
    · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hpeq
      simpa only [projYSet_mem_some, eq_iff_iff] using this
  have hcard : (activeTrees Y' L' p ζ).card = (activeTrees Y LY p η).card := by
    rw [hm, Finset.card_image_of_injOn hinj_on]
  let e : {T // T ∈ activeTrees Y LY p η} ≃ {T' // T' ∈ activeTrees Y' L' p ζ} :=
    Equiv.ofBijective (fun T => ⟨projYSet x₀ y₀ T.1, hm ▸ Finset.mem_image_of_mem _ T.2⟩)
      ⟨fun T₁ T₂ h => Subtype.ext (hinj_on T₁.2 T₂.2 (congr_arg Subtype.val h)),
       fun T' => by
         have hmem : T'.1 ∈ (activeTrees Y LY p η).image (projYSet x₀ y₀) := hm ▸ T'.2
         obtain ⟨T, hT, hTeq⟩ := Finset.mem_image.mp hmem
         exact ⟨⟨T, hT⟩, Subtype.ext hTeq⟩⟩
  have he_val : ∀ T, (e T).1 = projYSet x₀ y₀ T.1 := fun _ => rfl
  have hmass : (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1) =
      (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1) ∘ e := by
    ext T; simp only [Function.comp_apply, he_val]
    exact (projYSet_treeMass_of_not_mem wY (hx_not T.1 T.2) (hy_not T.1 T.2)).symm
  have hfunc : (fun b : {T // T ∈ activeTrees Y LY p η} → Bool => fY (cubeMap Y LY p η b)) =
      fun b => (fun b' => fY' (cubeMap Y' L' p ζ b')) (b ∘ e.symm) := by
    ext b; dsimp only [fY']; apply congr_arg fY; symm
    refine unmerge_cubeMap_eq Y LY x₀ y₀ hxy hnotadj p η heq (b ∘ e.symm) b
      (fun T hT hT' _ _ => ?_)
      (fun T hT hx => (hx_not T hT hx).elim)
      (fun T hT hy => (hy_not T hT hy).elim)
    have hTe : e ⟨T, hT⟩ = ⟨projYSet x₀ y₀ T, hT'⟩ := Subtype.ext rfl
    change b ⟨T, hT⟩ = b (e.symm ⟨projYSet x₀ y₀ T, hT'⟩)
    rw [← hTe, e.symm_apply_apply]
  refine ⟨hcard, ?_, ?_⟩
  · unfold pairOp; symm; rw [hmass, hfunc]
    have hreind := BooleanCube.cubeOp_reindex e
      (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1)
      (fun b' => fY' (cubeMap Y' L' p ζ b')) (fun _ => false)
    rw [hreind]; rfl
  · unfold cubeWeightedCurrent; symm
    refine Fintype.sum_equiv e _ _ (fun T => ?_)
    dsimp only
    rw [he_val, projYSet_treeSpare_of_not_mem Y LY hxy (hx_not T.1 T.2) (hy_not T.1 T.2), hmass, hfunc]
    have hreind := BooleanCube.cubeCurrent_reindex e
      (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1)
      (fun b' => fY' (cubeMap Y' L' p ζ b')) T
    rw [hreind]

end MergeTwo

/-! ### 3. Expanding a merged vertex back into `{v, x₀, y₀}` in `H` (`v_two_neighbors_in_pair`) -/

section ExpandTwo

variable {V : Type} [Fintype V] [DecidableEq V]

/-- Expand a subset of `MergeVert {i // i ≠ v} x₀ y₀` into `V` by replacing `none ↦ {v, x₀.1, y₀.1}`. -/
def expandSet (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) : Finset V :=
  T'.biUnion fun o => match o with
    | none => {v, x₀.1, y₀.1}
    | some z => {z.1.1}

lemma expandSet_mem_v (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) :
    v ∈ expandSet v x₀ y₀ T' ↔ none ∈ T' := by
  simp only [expandSet, Finset.mem_biUnion]
  constructor
  · rintro ⟨o, ho, hvo⟩
    cases o with
    | none => exact ho
    | some z =>
      have : v = z.1.1 := Finset.mem_singleton.mp hvo
      exact (z.1.2 this.symm).elim
  · intro h; exact ⟨none, h, by simp⟩

lemma expandSet_mem_x₀ (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) :
    x₀.1 ∈ expandSet v x₀ y₀ T' ↔ none ∈ T' := by
  simp only [expandSet, Finset.mem_biUnion]
  constructor
  · rintro ⟨o, ho, hxo⟩
    cases o with
    | none => exact ho
    | some z =>
      have : x₀.1 = z.1.1 := Finset.mem_singleton.mp hxo
      exact (z.2.1 (Subtype.ext this.symm)).elim
  · intro h; exact ⟨none, h, by simp⟩

lemma expandSet_mem_y₀ (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) :
    y₀.1 ∈ expandSet v x₀ y₀ T' ↔ none ∈ T' := by
  simp only [expandSet, Finset.mem_biUnion]
  constructor
  · rintro ⟨o, ho, hyo⟩
    cases o with
    | none => exact ho
    | some z =>
      have : y₀.1 = z.1.1 := Finset.mem_singleton.mp hyo
      exact (z.2.2 (Subtype.ext this.symm)).elim
  · intro h; exact ⟨none, h, by simp⟩

lemma expandSet_mem_some (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀))
    (z : {u : {i : V // i ≠ v} // u ≠ x₀ ∧ u ≠ y₀}) :
    z.1.1 ∈ expandSet v x₀ y₀ T' ↔ some z ∈ T' := by
  simp only [expandSet, Finset.mem_biUnion]
  constructor
  · rintro ⟨o, ho, hzo⟩
    cases o with
    | none =>
      simp only [Finset.mem_insert, Finset.mem_singleton] at hzo
      rcases hzo with h | h | h
      · exact (z.1.2 h).elim
      · exact (z.2.1 (Subtype.ext h)).elim
      · exact (z.2.2 (Subtype.ext h)).elim
    | some z' =>
      have h1 : z.1.1 = z'.1.1 := Finset.mem_singleton.mp hzo
      have h2 : z = z' := Subtype.ext (Subtype.ext h1)
      exact h2 ▸ ho
  · intro h; exact ⟨some z, h, Finset.mem_singleton_self _⟩

def expandEmb (v : V) (x₀ y₀ : {i : V // i ≠ v}) :
    Finset (MergeVert {i : V // i ≠ v} x₀ y₀) ↪ Finset V :=
  ⟨expandSet v x₀ y₀, fun T₁ T₂ h => by
    ext o
    cases o with
    | none => rw [← expandSet_mem_v v x₀ y₀ T₁, ← expandSet_mem_v v x₀ y₀ T₂, h]
    | some z => rw [← expandSet_mem_some v x₀ y₀ T₁ z, ← expandSet_mem_some v x₀ y₀ T₂ z, h]⟩

@[simp] lemma expandEmb_apply (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) :
    expandEmb v x₀ y₀ T' = expandSet v x₀ y₀ T' := rfl

def projH (v : V) (x₀ y₀ : {i : V // i ≠ v}) (u : V) : MergeVert {i : V // i ≠ v} x₀ y₀ :=
  if h : u = v then none else projY x₀ y₀ ⟨u, h⟩

@[simp] lemma projH_v (v : V) (x₀ y₀ : {i : V // i ≠ v}) : projH v x₀ y₀ v = none := by simp [projH]
@[simp] lemma projH_x₀ (v : V) (x₀ y₀ : {i : V // i ≠ v}) : projH v x₀ y₀ x₀.1 = none := by
  simp [projH, x₀.2]
@[simp] lemma projH_y₀ (v : V) (x₀ y₀ : {i : V // i ≠ v}) : projH v x₀ y₀ y₀.1 = none := by
  simp [projH, y₀.2]
@[simp] lemma projH_some (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (z : {u : {i : V // i ≠ v} // u ≠ x₀ ∧ u ≠ y₀}) : projH v x₀ y₀ z.1.1 = some z := by
  simp [projH, z.1.2]

lemma mem_expandSet_iff_projH (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) (u : V) :
    u ∈ expandSet v x₀ y₀ T' ↔ projH v x₀ y₀ u ∈ T' := by
  by_cases hv : u = v
  · subst hv; rw [projH_v, expandSet_mem_v]
  · by_cases hx : (⟨u, hv⟩ : {i : V // i ≠ v}) = x₀
    · have : u = x₀.1 := congr_arg Subtype.val hx
      subst this; rw [projH_x₀, expandSet_mem_x₀]
    · by_cases hy : (⟨u, hv⟩ : {i : V // i ≠ v}) = y₀
      · have : u = y₀.1 := congr_arg Subtype.val hy
        subst this; rw [projH_y₀, expandSet_mem_y₀]
      · let z : {a : {i : V // i ≠ v} // a ≠ x₀ ∧ a ≠ y₀} := ⟨⟨u, hv⟩, ⟨hx, hy⟩⟩
        change z.1.1 ∈ expandSet v x₀ y₀ T' ↔ projH v x₀ y₀ z.1.1 ∈ T'
        rw [projH_some, expandSet_mem_some]

lemma sum_expandSet {α : Type*} [AddCommMonoid α] (v : V) (x₀ y₀ : {i : V // i ≠ v})
    (hxy : x₀ ≠ y₀) (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) (g : V → α) :
    ∑ u ∈ expandSet v x₀ y₀ T', g u =
      ∑ o ∈ T', match o with | none => g v + g x₀.1 + g y₀.1 | some z => g z.1.1 := by
  unfold expandSet
  rw [Finset.sum_biUnion]
  · apply Finset.sum_congr rfl; intro o _
    cases o with
    | none =>
      have h1 : v ∉ ({x₀.1, y₀.1} : Finset V) := by
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
        exact ⟨x₀.2.symm, y₀.2.symm⟩
      have h2 : x₀.1 ∉ ({y₀.1} : Finset V) := by
        simp only [Finset.mem_singleton]; exact fun h => hxy (Subtype.ext h)
      rw [Finset.sum_insert h1, Finset.sum_insert h2, Finset.sum_singleton, add_assoc]
    | some z => exact Finset.sum_singleton _ _
  · intro o₁ _ o₂ _ hne
    dsimp only [Function.onFun]
    rw [Finset.disjoint_left]; intro u hu₁ hu₂
    cases o₁ with
    | none =>
      cases o₂ with
      | none => exact hne rfl
      | some z =>
        have hz : u = z.1.1 := Finset.mem_singleton.mp hu₂
        subst hz
        simp only [Finset.mem_insert, Finset.mem_singleton] at hu₁
        rcases hu₁ with h | h | h
        · exact z.1.2 h
        · exact z.2.1 (Subtype.ext h)
        · exact z.2.2 (Subtype.ext h)
    | some z₁ =>
      cases o₂ with
      | none =>
        have hz : u = z₁.1.1 := Finset.mem_singleton.mp hu₁
        subst hz
        simp only [Finset.mem_insert, Finset.mem_singleton] at hu₂
        rcases hu₂ with h | h | h
        · exact z₁.1.2 h
        · exact z₁.2.1 (Subtype.ext h)
        · exact z₁.2.2 (Subtype.ext h)
      | some z₂ =>
        have h1 : u = z₁.1.1 := Finset.mem_singleton.mp hu₁
        have h2 : u = z₂.1.1 := Finset.mem_singleton.mp hu₂
        exact hne (congr_arg some (Subtype.ext (Subtype.ext (h1.symm.trans h2))))

lemma expandSet_card (v : V) (x₀ y₀ : {i : V // i ≠ v}) (hxy : x₀ ≠ y₀)
    (T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀)) :
    (expandSet v x₀ y₀ T').card = if none ∈ T' then T'.card + 2 else T'.card := by
  have h := sum_expandSet v x₀ y₀ hxy T' (fun _ => (1 : ℕ))
  simp only [Finset.sum_const, smul_eq_mul, mul_one] at h
  rw [h]
  by_cases hn : none ∈ T'
  · simp only [hn, ↓reduceIte]
    rw [← Finset.add_sum_erase _ _ hn]
    have hrest : ∑ o ∈ T'.erase none, (match o with | none => 1 + 1 + 1 | some _ => 1) = (T'.erase none).card := by
      have : ∑ o ∈ T'.erase none, (match o with | none => 1 + 1 + 1 | some _ => 1) = ∑ _o ∈ T'.erase none, 1 := by
        apply Finset.sum_congr rfl; intro o ho
        cases o with | none => exact ((Finset.notMem_erase none T') ho).elim | some _ => rfl
      rw [this]; simp
    rw [hrest, Finset.card_erase_of_mem hn]
    have hpos : 1 ≤ T'.card := Finset.card_pos.mpr ⟨none, hn⟩
    dsimp only; omega
  · simp only [hn, ↓reduceIte]
    have : ∑ o ∈ T', (match o with | none => 1 + 1 + 1 | some _ => 1) = ∑ _o ∈ T', 1 := by
      apply Finset.sum_congr rfl; intro o ho
      cases o with | none => exact (hn ho).elim | some _ => rfl
    rw [this]; simp

/-- When `η.val x₀ = η.val y₀ ∈ p` and `c = p.swap (η.val x₀)`, `v` bridges `x₀` and `y₀`,
so `posActiveTrees H L v p x` corresponds via `expandEmb` to `activeTrees Y' L' p ζ`,
`pairOpPos = pairOp Y'`, and `treeSpare H L (expandSet T') = treeSpare Y' L' T' + [none ∈ T'] * 2`! -/
lemma v_two_neighbors_in_pair (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (hw'v : w' v = 0)
    (hno2 : ∀ u, (L u).card ≠ 2) (p : ColorPair 3)
    (f₀ : ListColoring H L → ℝ) (fY : ListColoring (delGraph H v) (delList L v) → ℝ)
    (hf₀ : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x))
    (η : ListColoring (delGraph H v) (delList L v)) (c : Fin 3) (hc : c ∈ availColors H L v η)
    (hmem : p.mem c)
    (x₀ y₀ : {i : V // i ≠ v}) (hxy : x₀ ≠ y₀)
    (hx₀_edge : H.edgeMult v x₀.1 = 1) (hy₀_edge : H.edgeMult v y₀.1 = 1)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → u ≠ y₀ → H.edgeMult v u.1 = 0)
    (hnotadj : ¬ (delGraph H v).adj x₀ y₀)
    (heq_xy : η.val x₀ = η.val y₀) (hx₀_mem : p.mem (η.val x₀)) :
    let Y := delGraph H v
    let LY := delList L v
    let Y' := mergeGraph Y x₀ y₀
    let L' := mergeList LY x₀ y₀
    let w'M := mergeWeight (fun u => w' u.1) x₀ y₀
    let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq_xy⟩
    let fY' : ListColoring Y' L' → ℝ := fun z => fY ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm z).1
    let x := extendColoring H L v η c hc
    posActiveTrees H L v p x = (activeTrees Y' L' p ζ).map (expandEmb v x₀ y₀) ∧
    pairOpPos H L w' v p f₀ x = pairOp Y' L' w'M p fY' ζ ∧
    (∑ T' : {T' // T' ∈ posActiveTrees H L v p x},
        (treeSpare H L T'.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
            (fun b => f₀ (posCubeMap H L v p x b)) T') =
      ∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
        ((treeSpare Y' L' T'.1 : ℝ) + if none ∈ T'.1 then 2 else 0) *
          BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
            (fun b => fY' (cubeMap Y' L' p ζ b)) T' := by
  intro Y LY Y' L' w'M ζ fY' x
  have hdeg2 : H.deg v = 2 := by
    rw [deg_eq_sum_del H v, ← Finset.add_sum_erase _ _ (Finset.mem_univ x₀)]
    have hy_er : y₀ ∈ Finset.univ.erase x₀ := Finset.mem_erase.mpr ⟨hxy.symm, Finset.mem_univ y₀⟩
    rw [← Finset.add_sum_erase _ _ hy_er]
    have hrest : ∑ u ∈ (Finset.univ.erase x₀).erase y₀, H.edgeMult v u.1 = 0 :=
      Finset.sum_eq_zero fun u hu => hother u (Finset.mem_erase.mp (Finset.mem_erase.mp hu).2).1 (Finset.mem_erase.mp hu).1
    omega
  have hσ1 : spare H L v = 1 := by unfold spare; rw [hv_full, hdeg2]; simp
  have hxy0 : H.edgeMult x₀.1 y₀.1 = 0 := by
    have h : ¬ (0 < H.edgeMult x₀.1 y₀.1) := hnotadj
    omega
  have hyx0 : H.edgeMult y₀.1 x₀.1 = 0 := by rw [H.symm]; exact hxy0
  have hy₀_mem : p.mem (η.val y₀) := heq_xy ▸ hx₀_mem
  have hv_adj_x0 : (pairGraph H L p x).Adj v x₀.1 :=
    ⟨by unfold MultiGraph.adj; omega, by simpa [x] using hmem, by simpa [x, x₀.2] using hx₀_mem⟩
  have hv_adj_y0 : (pairGraph H L p x).Adj v y₀.1 :=
    ⟨by unfold MultiGraph.adj; omega, by simpa [x] using hmem, by simpa [x, y₀.2] using hy₀_mem⟩
  have hx_mem_iff : ∀ u : V, p.mem (x.val u) ↔ p.mem (ζ.val (projH v x₀ y₀ u)) := by
    intro u
    by_cases hv : u = v
    · subst hv; simp only [x, extendColoring_self, projH_v]; exact ⟨fun _ => hx₀_mem, fun _ => hmem⟩
    · by_cases hx : (⟨u, hv⟩ : {i : V // i ≠ v}) = x₀
      · have : u = x₀.1 := congr_arg Subtype.val hx; subst this
        simp only [x, extendColoring_ne _ _ _ _ _ _ x₀.2, projH_x₀]; rfl
      · by_cases hy : (⟨u, hv⟩ : {i : V // i ≠ v}) = y₀
        · have : u = y₀.1 := congr_arg Subtype.val hy; subst this
          simp only [x, extendColoring_ne _ _ _ _ _ _ y₀.2, projH_y₀]; exact ⟨fun h => heq_xy.symm ▸ h, fun h => heq_xy ▸ h⟩
        · let z : {a : {i : V // i ≠ v} // a ≠ x₀ ∧ a ≠ y₀} := ⟨⟨u, hv⟩, ⟨hx, hy⟩⟩
          change p.mem (x.val z.1.1) ↔ p.mem (ζ.val (projH v x₀ y₀ z.1.1))
          rw [projH_some]; simp only [x, extendColoring_ne _ _ _ _ _ _ z.1.2]; rfl
  -- Reachability equivalence via `projH`:
  have hreach_fwd : ∀ a b : V, (pairGraph H L p x).Reachable a b →
      (pairGraph Y' L' p ζ).Reachable (projH v x₀ y₀ a) (projH v x₀ y₀ b) := by
    intro a b ⟨wk⟩
    induction wk with
    | nil => exact SimpleGraph.Reachable.refl _
    | @cons a b _ hadj _ ih =>
      by_cases hsame : projH v x₀ y₀ a = projH v x₀ y₀ b
      · rwa [hsame]
      · have hadj' : (pairGraph Y' L' p ζ).Adj (projH v x₀ y₀ a) (projH v x₀ y₀ b) := by
          refine ⟨?_, (hx_mem_iff a).mp hadj.2.1, (hx_mem_iff b).mp hadj.2.2⟩
          -- Case split on whether `a`, `b` map to `none` or `some`.
          have hne_v : a ≠ v ∧ b ≠ v := by
            constructor
            · intro hav; subst a
              have hbv : b ≠ v := (H.ne_of_adj hadj.1).symm
              by_cases hbx : (⟨b, hbv⟩ : {i : V // i ≠ v}) = x₀
              · exact hsame (by rw [projH_v, show b = x₀.1 from congr_arg Subtype.val hbx, projH_x₀])
              · by_cases hby : (⟨b, hbv⟩ : {i : V // i ≠ v}) = y₀
                · exact hsame (by rw [projH_v, show b = y₀.1 from congr_arg Subtype.val hby, projH_y₀])
                · have h0 : H.edgeMult v b = 0 := hother ⟨b, hbv⟩ hbx hby
                  have h1 : 0 < H.edgeMult v b := hadj.1; omega
            · intro hbv; subst b
              have hav : a ≠ v := H.ne_of_adj hadj.1
              by_cases hax : (⟨a, hav⟩ : {i : V // i ≠ v}) = x₀
              · exact hsame (by rw [projH_v, show a = x₀.1 from congr_arg Subtype.val hax, projH_x₀])
              · by_cases hay : (⟨a, hav⟩ : {i : V // i ≠ v}) = y₀
                · exact hsame (by rw [projH_v, show a = y₀.1 from congr_arg Subtype.val hay, projH_y₀])
                · have h0 : H.edgeMult v a = 0 := hother ⟨a, hav⟩ hax hay
                  have h1 : 0 < H.edgeMult a v := hadj.1; rw [H.symm] at h1; omega
          have hpa : projH v x₀ y₀ a = projY x₀ y₀ ⟨a, hne_v.1⟩ := by simp [projH, hne_v.1]
          have hpb : projH v x₀ y₀ b = projY x₀ y₀ ⟨b, hne_v.2⟩ := by simp [projH, hne_v.2]
          rw [hpa, hpb] at hsame ⊢
          unfold projY at hsame ⊢; split_ifs at hsame ⊢ with ha hb hb
          · exact (hsame rfl).elim
          · unfold MultiGraph.adj Y' mergeGraph; dsimp
            rcases ha with ha | ha
            · have : a = x₀.1 := congr_arg Subtype.val ha; subst this
              have h1 := hadj.1; unfold MultiGraph.adj at h1; change 0 < H.edgeMult x₀.1 b + _; omega
            · have : a = y₀.1 := congr_arg Subtype.val ha; subst this
              have h1 := hadj.1; unfold MultiGraph.adj at h1; change 0 < _ + H.edgeMult y₀.1 b; omega
          · unfold MultiGraph.adj Y' mergeGraph; dsimp
            rcases hb with hb | hb
            · have : b = x₀.1 := congr_arg Subtype.val hb; subst this
              have h1 := hadj.1; unfold MultiGraph.adj at h1; change 0 < H.edgeMult a x₀.1 + _; omega
            · have : b = y₀.1 := congr_arg Subtype.val hb; subst this
              have h1 := hadj.1; unfold MultiGraph.adj at h1; change 0 < _ + H.edgeMult a y₀.1; omega
          · exact hadj.1
        exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
  have hfiber_reach : ∀ a b : V, projH v x₀ y₀ a = projH v x₀ y₀ b → (pairGraph H L p x).Reachable a b := by
    intro a b hab
    have hnone_v : ∀ u : V, projH v x₀ y₀ u = none → (pairGraph H L p x).Reachable u v := by
      intro u hu
      by_cases hv : u = v
      · subst u; exact SimpleGraph.Reachable.refl _
      · simp only [projH, hv, ↓reduceDIte, projY] at hu
        by_cases hxyu : (⟨u, hv⟩ : {i : V // i ≠ v}) = x₀ ∨ (⟨u, hv⟩ : {i : V // i ≠ v}) = y₀
        · rcases hxyu with h | h
          · rw [show u = x₀.1 from congr_arg Subtype.val h]; exact SimpleGraph.Adj.reachable hv_adj_x0.symm
          · rw [show u = y₀.1 from congr_arg Subtype.val h]; exact SimpleGraph.Adj.reachable hv_adj_y0.symm
        · simp [hxyu] at hu
    cases ho : projH v x₀ y₀ a with
    | none => exact (hnone_v a ho).trans (hnone_v b (hab.symm.trans ho)).symm
    | some z =>
      have ha_eq : a = z.1.1 := by
        by_cases hv : a = v
        · subst a; simp at ho
        · simp only [projH, hv, ↓reduceDIte, projY] at ho
          by_cases h : (⟨a, hv⟩ : {i : V // i ≠ v}) = x₀ ∨ (⟨a, hv⟩ : {i : V // i ≠ v}) = y₀
          · simp [h] at ho
          · simp only [h, ↓reduceDIte, Option.some.injEq] at ho
            exact congr_arg Subtype.val (congr_arg Subtype.val ho)
      have hb_eq : b = z.1.1 := by
        have hbo : projH v x₀ y₀ b = some z := hab.symm.trans ho
        by_cases hv : b = v
        · subst b; simp at hbo
        · simp only [projH, hv, ↓reduceDIte, projY] at hbo
          by_cases h : (⟨b, hv⟩ : {i : V // i ≠ v}) = x₀ ∨ (⟨b, hv⟩ : {i : V // i ≠ v}) = y₀
          · simp [h] at hbo
          · simp only [h, ↓reduceDIte, Option.some.injEq] at hbo
            exact congr_arg Subtype.val (congr_arg Subtype.val hbo)
      rw [ha_eq, hb_eq]
  have hreach_bwd : ∀ a b : V, (pairGraph Y' L' p ζ).Reachable (projH v x₀ y₀ a) (projH v x₀ y₀ b) →
      (pairGraph H L p x).Reachable a b := by
    intro a b ⟨wk⟩
    have hwalk : ∀ {o₁ o₂ : MergeVert {i : V // i ≠ v} x₀ y₀} (w : (pairGraph Y' L' p ζ).Walk o₁ o₂),
        ∀ a' b' : V, projH v x₀ y₀ a' = o₁ → projH v x₀ y₀ b' = o₂ → (pairGraph H L p x).Reachable a' b' := by
      intro o₁ o₂ w
      induction w with
      | nil => intro a' b' h1 h2; exact hfiber_reach a' b' (h1.trans h2.symm)
      | @cons o₁ o₂ _ hadj w' ih =>
        intro a' b' h1 h2
        let rep : MergeVert {i : V // i ≠ v} x₀ y₀ → V := Option.elim' v (fun z => z.1.1)
        have hrep_proj : ∀ o, projH v x₀ y₀ (rep o) = o := fun o => by cases o <;> simp [rep]
        have hstep : (pairGraph H L p x).Reachable (rep o₁) (rep o₂) := by
          cases o₁ with
          | none =>
            cases o₂ with
            | none => exact SimpleGraph.Reachable.refl _
            | some z =>
              have hm := hadj.1; unfold MultiGraph.adj Y' mergeGraph at hm; dsimp at hm
              have hpz : p.mem (x.val z.1.1) := (hx_mem_iff z.1.1).mpr (by simpa [projH_some] using hadj.2.2)
              by_cases h1 : 0 < Y.edgeMult x₀ z.1
              · exact (SimpleGraph.Adj.reachable hv_adj_x0).trans
                  (SimpleGraph.Adj.reachable (G := pairGraph H L p x)
                    ⟨h1, by simpa [x, x₀.2] using hx₀_mem, hpz⟩)
              · exact (SimpleGraph.Adj.reachable hv_adj_y0).trans
                  (SimpleGraph.Adj.reachable (G := pairGraph H L p x)
                    ⟨by unfold MultiGraph.adj; change 0 < Y.edgeMult y₀ z.1; omega,
                     by simpa [x, y₀.2] using hy₀_mem, hpz⟩)
          | some z₁ =>
            cases o₂ with
            | none =>
              have hm := hadj.1; unfold MultiGraph.adj Y' mergeGraph at hm; dsimp at hm
              have hpz : p.mem (x.val z₁.1.1) := (hx_mem_iff z₁.1.1).mpr (by simpa [projH_some] using hadj.2.1)
              by_cases h1 : 0 < Y.edgeMult z₁.1 x₀
              · exact (SimpleGraph.Adj.reachable (G := pairGraph H L p x)
                    ⟨h1, hpz, by simpa [x, x₀.2] using hx₀_mem⟩).trans
                  (SimpleGraph.Adj.reachable hv_adj_x0.symm)
              · exact (SimpleGraph.Adj.reachable (G := pairGraph H L p x)
                    ⟨by unfold MultiGraph.adj; change 0 < Y.edgeMult z₁.1 y₀; omega,
                     hpz, by simpa [x, y₀.2] using hy₀_mem⟩).trans
                  (SimpleGraph.Adj.reachable hv_adj_y0.symm)
            | some z₂ =>
              have hp1 : p.mem (x.val z₁.1.1) := (hx_mem_iff z₁.1.1).mpr (by simpa [projH_some] using hadj.2.1)
              have hp2 : p.mem (x.val z₂.1.1) := (hx_mem_iff z₂.1.1).mpr (by simpa [projH_some] using hadj.2.2)
              exact SimpleGraph.Adj.reachable ⟨hadj.1, hp1, hp2⟩
        exact ((hfiber_reach a' (rep o₁) (h1.trans (hrep_proj o₁).symm)).trans hstep).trans
          (ih (rep o₂) b' (hrep_proj o₂) h2)
    exact hwalk wk a b rfl rfl
  have hcomp_eq : ∀ u : V, compOf H L p x u = expandSet v x₀ y₀ (compOf Y' L' p ζ (projH v x₀ y₀ u)) := by
    intro u; ext w
    rw [mem_expandSet_iff_projH]
    simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨hreach_fwd u w, hreach_bwd u w⟩
  have hedgeSum_exp : ∀ T' : Finset (MergeVert {i : V // i ≠ v} x₀ y₀),
      H.edgeSum (expandSet v x₀ y₀ T') = if none ∈ T' then Y'.edgeSum T' + 4 else Y'.edgeSum T' := by
    intro T'; unfold MultiGraph.edgeSum
    rw [sum_expandSet v x₀ y₀ hxy T']
    have hinner : ∀ u : V, ∑ b ∈ expandSet v x₀ y₀ T', H.edgeMult u b =
        ∑ o ∈ T', match o with | none => H.edgeMult u v + H.edgeMult u x₀.1 + H.edgeMult u y₀.1 | some z => H.edgeMult u z.1.1 :=
      fun u => sum_expandSet v x₀ y₀ hxy T' (fun b => H.edgeMult u b)
    simp_rw [hinner]
    have hterm : ∀ o ∈ T',
        (match o with
          | none =>
            (∑ o' ∈ T', match o' with | none => H.edgeMult v v + H.edgeMult v x₀.1 + H.edgeMult v y₀.1 | some z => H.edgeMult v z.1.1) +
            (∑ o' ∈ T', match o' with | none => H.edgeMult x₀.1 v + H.edgeMult x₀.1 x₀.1 + H.edgeMult x₀.1 y₀.1 | some z => H.edgeMult x₀.1 z.1.1) +
            (∑ o' ∈ T', match o' with | none => H.edgeMult y₀.1 v + H.edgeMult y₀.1 x₀.1 + H.edgeMult y₀.1 y₀.1 | some z => H.edgeMult y₀.1 z.1.1)
          | some z =>
            ∑ o' ∈ T', match o' with | none => H.edgeMult z.1.1 v + H.edgeMult z.1.1 x₀.1 + H.edgeMult z.1.1 y₀.1 | some z' => H.edgeMult z.1.1 z'.1.1) =
        (∑ o' ∈ T', Y'.edgeMult o o') + if o = none then 4 else 0 := by
      intro o ho
      cases o with
      | none =>
        simp only [↓reduceIte, ← Finset.sum_add_distrib]
        rw [← Finset.add_sum_erase _ _ ho, ← Finset.add_sum_erase _ (fun o' => Y'.edgeMult none o') ho,
          Y'.loopless none, zero_add]
        have hdiag : (H.edgeMult v v + H.edgeMult v x₀.1 + H.edgeMult v y₀.1) +
            (H.edgeMult x₀.1 v + H.edgeMult x₀.1 x₀.1 + H.edgeMult x₀.1 y₀.1) +
            (H.edgeMult y₀.1 v + H.edgeMult y₀.1 x₀.1 + H.edgeMult y₀.1 y₀.1) = 4 := by
          rw [H.loopless v, H.loopless x₀.1, H.loopless y₀.1, H.symm x₀.1 v, H.symm y₀.1 v,
            hx₀_edge, hy₀_edge, hxy0, hyx0]
        rw [hdiag]
        have hrest : ∑ o' ∈ T'.erase none,
            ((match o' with | none => H.edgeMult v v + H.edgeMult v x₀.1 + H.edgeMult v y₀.1 | some z => H.edgeMult v z.1.1) +
             (match o' with | none => H.edgeMult x₀.1 v + H.edgeMult x₀.1 x₀.1 + H.edgeMult x₀.1 y₀.1 | some z => H.edgeMult x₀.1 z.1.1) +
             (match o' with | none => H.edgeMult y₀.1 v + H.edgeMult y₀.1 x₀.1 + H.edgeMult y₀.1 y₀.1 | some z => H.edgeMult y₀.1 z.1.1)) =
            ∑ o' ∈ T'.erase none, Y'.edgeMult none o' := by
          apply Finset.sum_congr rfl; intro o' ho'
          cases o' with
          | none => exact ((Finset.notMem_erase none T') ho').elim
          | some z =>
            have h0 := hother z.1 z.2.1 z.2.2
            simp only [h0, zero_add]; rfl
        rw [hrest]; omega
      | some z =>
        simp only [reduceCtorEq, ↓reduceIte, add_zero]
        apply Finset.sum_congr rfl; intro o' _
        cases o' with
        | none =>
          have h0 : H.edgeMult z.1.1 v = 0 := by rw [H.symm]; exact hother z.1 z.2.1 z.2.2
          simp only [h0, zero_add]; rfl
        | some z' => rfl
    rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib]
    by_cases hn : none ∈ T'
    · simp [hn]
    · simp [hn]
  have hact_eq : activeTrees H L p x = (activeTrees Y' L' p ζ).map (expandEmb v x₀ y₀) := by
    ext T; simp only [Finset.mem_map, expandEmb_apply]; constructor
    · intro hT
      have hcomp := activeTrees_subset_pairComponents H L p x hT
      have hact := (Finset.mem_filter.mp hT).2
      obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
      have hup : p.mem (x.val u) := (Finset.mem_filter.mp huf).2
      refine ⟨compOf Y' L' p ζ (projH v x₀ y₀ u), ?_, (hcomp_eq u).symm⟩
      rw [activeTrees, Finset.mem_filter]
      refine ⟨Finset.mem_image.mpr ⟨projH v x₀ y₀ u,
        Finset.mem_filter.mpr ⟨Finset.mem_univ _, (hx_mem_iff u).mp hup⟩, rfl⟩, ?_, ?_⟩
      · have h1 := hact.1
        rw [hcomp_eq u, hedgeSum_exp, expandSet_card v x₀ y₀ hxy] at h1
        have hpos : 1 ≤ (compOf Y' L' p ζ (projH v x₀ y₀ u)).card :=
          Finset.card_pos.mpr ⟨_, mem_compOf_self _ _ _ _ _⟩
        split_ifs at h1 <;> omega
      · intro o ho
        cases o with
        | none =>
          have hx_in : x₀.1 ∈ compOf H L p x u := by rw [hcomp_eq u, expandSet_mem_x₀]; exact ho
          have hy_in : y₀.1 ∈ compOf H L p x u := by rw [hcomp_eq u, expandSet_mem_y₀]; exact ho
          have h1 := hact.2 x₀.1 hx_in; have h2 := hact.2 y₀.1 hy_in
          exact ⟨Finset.mem_inter.mpr ⟨h1.1, h2.1⟩, Finset.mem_inter.mpr ⟨h1.2, h2.2⟩⟩
        | some z =>
          have hz_in : z.1.1 ∈ compOf H L p x u := by rw [hcomp_eq u, expandSet_mem_some]; exact ho
          exact hact.2 z.1.1 hz_in
    · rintro ⟨T', hT', rfl⟩
      have hcomp := activeTrees_subset_pairComponents Y' L' p ζ hT'
      have hact := (Finset.mem_filter.mp hT').2
      obtain ⟨o, hof, rfl⟩ := Finset.mem_image.mp hcomp
      have hop : p.mem (ζ.val o) := (Finset.mem_filter.mp hof).2
      let rep : V := Option.elim' v (fun z => z.1.1) o
      have hrep_p : projH v x₀ y₀ rep = o := by cases o <;> simp [rep]
      rw [activeTrees, Finset.mem_filter]
      refine ⟨?_, ?_, ?_⟩
      · rw [← hrep_p, ← hcomp_eq rep]
        exact Finset.mem_image.mpr ⟨rep, Finset.mem_filter.mpr ⟨Finset.mem_univ _, (hx_mem_iff rep).mpr (by rwa [hrep_p])⟩, rfl⟩
      · rw [hedgeSum_exp, expandSet_card v x₀ y₀ hxy]
        have h1 : Y'.edgeSum (compOf Y' L' p ζ o) = 2 * ((compOf Y' L' p ζ o).card - 1) := hact.1
        have hpos : 1 ≤ (compOf Y' L' p ζ o).card := Finset.card_pos.mpr ⟨o, mem_compOf_self _ _ _ _ _⟩
        split_ifs <;> omega
      · intro u hu
        rw [mem_expandSet_iff_projH] at hu
        have hl := hact.2 (projH v x₀ y₀ u) hu
        by_cases hv : u = v
        · subst hv; rw [hv_full]; exact ⟨Finset.mem_univ _, Finset.mem_univ _⟩
        · by_cases hx : (⟨u, hv⟩ : {i : V // i ≠ v}) = x₀
          · have : u = x₀.1 := congr_arg Subtype.val hx; subst this
            rw [projH_x₀] at hl; exact ⟨(Finset.mem_inter.mp hl.1).1, (Finset.mem_inter.mp hl.2).1⟩
          · by_cases hy : (⟨u, hv⟩ : {i : V // i ≠ v}) = y₀
            · have : u = y₀.1 := congr_arg Subtype.val hy; subst this
              rw [projH_y₀] at hl; exact ⟨(Finset.mem_inter.mp hl.1).2, (Finset.mem_inter.mp hl.2).2⟩
            · let z : {a : {i : V // i ≠ v} // a ≠ x₀ ∧ a ≠ y₀} := ⟨⟨u, hv⟩, ⟨hx, hy⟩⟩
              change p.1.1 ∈ L z.1.1 ∧ p.1.2 ∈ L z.1.1
              have : projH v x₀ y₀ z.1.1 = some z := projH_some v x₀ y₀ z
              rw [this] at hl; exact hl
  have hnot_sing : {v} ∉ activeTrees H L p x := by
    intro hmem
    have hcomp := activeTrees_subset_pairComponents H L p x hmem
    have hx0_in : x₀.1 ∈ ({v} : Finset V) :=
      mem_pairComponents_closed H L hcomp (Finset.mem_singleton_self v)
        (by unfold MultiGraph.adj; omega) (by simpa [x, x₀.2] using hx₀_mem)
    exact x₀.2 (Finset.mem_singleton.mp hx0_in)
  have hpos_eq : posActiveTrees H L v p x = (activeTrees Y' L' p ζ).map (expandEmb v x₀ y₀) := by
    rw [posActiveTrees, Finset.erase_eq_of_notMem hnot_sing, hact_eq]
  have hmass_exp : ∀ T' ∈ activeTrees Y' L' p ζ, treeMass w' (expandEmb v x₀ y₀ T') = treeMass w'M T' := by
    intro T' _
    rw [expandEmb_apply]; unfold treeMass
    rw [sum_expandSet v x₀ y₀ hxy T' w']
    apply Finset.sum_congr rfl; intro o _
    cases o with
    | none => simp [hw'v, w'M, mergeWeight]
    | some z => rfl
  have hspare_exp : ∀ T' ∈ activeTrees Y' L' p ζ,
      treeSpare H L (expandEmb v x₀ y₀ T') = treeSpare Y' L' T' + if none ∈ T' then 2 else 0 := by
    intro T' hT'
    rw [expandEmb_apply]; unfold treeSpare
    rw [sum_expandSet v x₀ y₀ hxy T' (spare H L)]
    have hpt : ∀ o ∈ T', (match o with
          | none => spare H L v + spare H L x₀.1 + spare H L y₀.1
          | some z => spare H L z.1.1) =
        spare Y' L' o + if o = none then 2 else 0 := by
      intro o ho
      cases o with
      | none =>
        simp only [↓reduceIte]
        have hact := (Finset.mem_filter.mp hT').2.2 none ho
        have h2 : 2 ≤ (L' none).card := by
          have hsub : ({p.1.1, p.1.2} : Finset (Fin 3)) ⊆ L' none := by
            intro a ha; rcases Finset.mem_insert.mp ha with rfl | ha'
            · exact hact.1
            · exact Finset.mem_singleton.mp ha' ▸ hact.2
          have := Finset.card_le_card hsub; rwa [Finset.card_pair p.ne] at this
        have hle_x : (L' none).card ≤ (L x₀.1).card := Finset.card_le_card Finset.inter_subset_left
        have hle_y : (L' none).card ≤ (L y₀.1).card := Finset.card_le_card Finset.inter_subset_right
        have hx3 : (L x₀.1).card = 3 := by
          have := hno2 x₀.1; have : (L x₀.1).card ≤ 3 := by simpa using Finset.card_le_univ (L x₀.1)
          omega
        have hy3 : (L y₀.1).card = 3 := by
          have := hno2 y₀.1; have : (L y₀.1).card ≤ 3 := by simpa using Finset.card_le_univ (L y₀.1)
          omega
        have hux : L x₀.1 = Finset.univ := Finset.eq_univ_of_card _ (by simpa using hx3)
        have huy : L y₀.1 = Finset.univ := Finset.eq_univ_of_card _ (by simpa using hy3)
        have hn3 : (L' none).card = 3 := by change (L x₀.1 ∩ L y₀.1).card = 3; rw [hux, huy]; simp
        have hsp_x : spare H L x₀.1 = (3 : ℤ) - (Y.deg x₀ : ℤ) - 1 := by
          rw [spare_del_eq H L v x₀, hx₀_edge]; unfold spare delList; rw [hx3]; simp; rfl
        have hsp_y : spare H L y₀.1 = (3 : ℤ) - (Y.deg y₀ : ℤ) - 1 := by
          rw [spare_del_eq H L v y₀, hy₀_edge]; unfold spare delList; rw [hy3]; simp; rfl
        have hsp_n : spare Y' L' none = (3 : ℤ) - ((Y.deg x₀ + Y.deg y₀ : ℕ) : ℤ) := by
          unfold spare; rw [hn3, mergeGraph_deg_none Y x₀ y₀ hxy hnotadj]; simp
        rw [hσ1, hsp_x, hsp_y, hsp_n]; push_cast; omega
      | some z =>
        simp only [reduceCtorEq, ↓reduceIte, add_zero]
        rw [spare_del_eq H L v z.1, hother z.1 z.2.1 z.2.2, spare_merge_some Y LY x₀ y₀ hxy z]; simp; rfl
    rw [Finset.sum_congr rfl hpt, Finset.sum_add_distrib]
    by_cases hn : none ∈ T' <;> simp [hn]
  let eT : {T' // T' ∈ activeTrees Y' L' p ζ} ≃ {T // T ∈ posActiveTrees H L v p x} :=
    Equiv.ofBijective (fun T' => ⟨expandEmb v x₀ y₀ T'.1, hpos_eq ▸ Finset.mem_map_of_mem _ T'.2⟩)
      ⟨fun a b h => Subtype.ext ((expandEmb v x₀ y₀).injective (congr_arg Subtype.val h)),
       fun T => by
         have hmem : T.1 ∈ (activeTrees Y' L' p ζ).map (expandEmb v x₀ y₀) := hpos_eq ▸ T.2
         obtain ⟨T', hT', hTeq⟩ := Finset.mem_map.mp hmem
         exact ⟨⟨T', hT'⟩, Subtype.ext hTeq⟩⟩
  have heT_val : ∀ T', (eT T').1 = expandEmb v x₀ y₀ T'.1 := fun _ => rfl
  have htr := pos_cube_transfer H L w' v p f₀ x Y' L' w'M fY' ζ eT
    (fun T' => by rw [heT_val]; exact hmass_exp T'.1 T'.2) (fun b => by
      rw [hf₀]; dsimp only [fY']; apply congr_arg fY
      apply ListColoring.ext; intro u
      dsimp only [restrictColoring, mergeColoringEquiv, Equiv.coe_fn_symm_mk]
      have hproj_eq : projH v x₀ y₀ u.1 = projY x₀ y₀ u := by simp [projH, u.2]
      have hx_val : x.val u.1 = ζ.val (projY x₀ y₀ u) := by
        simp only [x, extendColoring_ne _ _ _ _ _ _ u.2]
        unfold projY; split_ifs with h
        · rcases h with h | h <;> rw [h]
          · rfl
          · exact heq_xy.symm
        · rfl
      unfold posCubeMap flipTrees
      dsimp only
      by_cases hu : ∃ T' ∈ activeTrees Y' L' p ζ, projY x₀ y₀ u ∈ T'
      · obtain ⟨T', hT', huT'⟩ := hu
        rw [cubeMap_val_mem Y' L' p ζ b hT' huT']
        have hiff : (∃ T ∈ (Finset.univ.filter fun T : {T // T ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T = true).map
            ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T) ↔ b ⟨T', hT'⟩ = true := by
          constructor
          · rintro ⟨T, hTm, huT⟩
            simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
              Function.Embedding.coeFn_mk] at hTm
            obtain ⟨T₁, hb₁, rfl⟩ := hTm
            have hT₁_eq : eT.symm T₁ = ⟨T', hT'⟩ := by
              have hT₁_map : T₁.1 = expandEmb v x₀ y₀ (eT.symm T₁).1 :=
                (congr_arg Subtype.val (eT.apply_symm_apply T₁)).symm
              rw [hT₁_map, expandEmb_apply, mem_expandSet_iff_projH, hproj_eq] at huT
              apply Subtype.ext; by_contra hne
              exact Finset.disjoint_left.mp (activeTrees_disjoint Y' L' (eT.symm T₁).2 hT' hne) huT huT'
            simpa [hT₁_eq] using hb₁
          · intro hb
            refine ⟨(eT ⟨T', hT'⟩).1, Finset.mem_map.mpr ⟨eT ⟨T', hT'⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, rfl⟩, ?_⟩
            · simp only [Function.comp_apply, eT.symm_apply_apply]; exact hb
            · rw [heT_val, expandEmb_apply, mem_expandSet_iff_projH, hproj_eq]; exact huT'
        rw [hx_val]
        by_cases hbt : b ⟨T', hT'⟩ = true
        · rw [if_pos (hiff.mpr hbt), hbt]; rfl
        · have hbf : b ⟨T', hT'⟩ = false := Bool.eq_false_iff.mpr hbt
          rw [if_neg (mt hiff.mp hbt), hbf]; rfl
      · push Not at hu
        rw [cubeMap_val_not_mem Y' L' p ζ b hu, hx_val]
        have hno : ¬ ∃ T ∈ (Finset.univ.filter fun T : {T // T ∈ posActiveTrees H L v p x} => (b ∘ eT.symm) T = true).map
            ⟨Subtype.val, Subtype.val_injective⟩, u.1 ∈ T := by
          rintro ⟨T, hTm, huT⟩
          simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Function.Embedding.coeFn_mk] at hTm
          obtain ⟨T₁, _, rfl⟩ := hTm
          have hT₁_map : T₁.1 = expandEmb v x₀ y₀ (eT.symm T₁).1 :=
            (congr_arg Subtype.val (eT.apply_symm_apply T₁)).symm
          rw [hT₁_map, expandEmb_apply, mem_expandSet_iff_projH, hproj_eq] at huT
          exact hu (eT.symm T₁).1 (eT.symm T₁).2 huT
        rw [if_neg hno])
  refine ⟨hpos_eq, htr.1, ?_⟩
  symm
  refine Fintype.sum_equiv eT _ _ (fun T' => ?_)
  rw [heT_val, hspare_exp T'.1 T'.2, htr.2 T']
  split_ifs <;> push_cast <;> rfl

end ExpandTwo

end ForestCurvature3

end Mod_ForestCurvature3B3

section Mod_ForestCurvature3B4

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature3

section MergeCubeBound

variable {VY : Type} [Fintype VY] [DecidableEq VY]

/-- Helper: if `x₀ ∈ Kx`, `y₀ ∈ Ky`, `Kx` and `Ky` are disjoint, then
`treeMass (mergeWeight wY x₀ y₀) (projYSet x₀ y₀ (Kx ∪ Ky)) = treeMass wY Kx + treeMass wY Ky`. -/
private lemma treeMass_merge_disjoint (wY : VY → ℝ) (x₀ y₀ : VY)
    {Kx Ky : Finset VY} (hx : x₀ ∈ Kx) (hy : y₀ ∈ Ky) (hdisj : Disjoint Kx Ky) :
    treeMass (mergeWeight wY x₀ y₀) (projYSet x₀ y₀ (Kx ∪ Ky)) =
      treeMass wY Kx + treeMass wY Ky := by
  let Rx := Kx.erase x₀
  let Ry := Ky.erase y₀
  have hy_not_Kx : y₀ ∉ Kx := Finset.disjoint_right.mp hdisj hy
  have hx_not_Ky : x₀ ∉ Ky := Finset.disjoint_left.mp hdisj hx
  have hdisj_R : Disjoint Rx Ry := hdisj.mono (Finset.erase_subset _ _) (Finset.erase_subset _ _)
  have hx_not_R : x₀ ∉ Rx ∪ Ry := by simp [Rx, Ry, hx_not_Ky]
  have hy_not_R : y₀ ∉ Rx ∪ Ry := by simp [Rx, Ry, hy_not_Kx]
  have hunion : Kx ∪ Ky = insert x₀ (insert y₀ (Rx ∪ Ry)) := by
    ext u
    by_cases h1 : u = x₀
    · subst u; simp [hx]
    · by_cases h2 : u = y₀
      · subst u; simp [h1, hy]
      · simp [Rx, Ry, h1, h2]
  have hproj : projYSet x₀ y₀ (Kx ∪ Ky) = insert none (projYSet x₀ y₀ (Rx ∪ Ry)) := by
    rw [hunion]; unfold projYSet
    rw [Finset.image_insert, Finset.image_insert, projY_x₀, projY_y₀, Finset.insert_idem]
  have hnone_not : none ∉ projYSet x₀ y₀ (Rx ∪ Ry) := by
    rw [projYSet_mem_none]; exact not_or.mpr ⟨hx_not_R, hy_not_R⟩
  rw [hproj]; unfold treeMass
  rw [Finset.sum_insert hnone_not]
  have hrest : ∑ o ∈ projYSet x₀ y₀ (Rx ∪ Ry), mergeWeight wY x₀ y₀ o =
      ∑ u ∈ Rx, wY u + ∑ u ∈ Ry, wY u := by
    have := projYSet_treeMass_of_not_mem wY hx_not_R hy_not_R
    unfold treeMass at this
    rw [this, Finset.sum_union hdisj_R]
  rw [hrest, mergeWeight, ← Finset.add_sum_erase Kx wY hx, ← Finset.add_sum_erase Ky wY hy]
  change (wY x₀ + wY y₀) + (∑ u ∈ Rx, wY u + ∑ u ∈ Ry, wY u) =
    (wY x₀ + ∑ u ∈ Rx, wY u) + (wY y₀ + ∑ u ∈ Ry, wY u)
  ring

private lemma treeMass_pos (wY : VY → ℝ) (hwYpos : ∀ u, 0 < wY u) {T : Finset VY} (hT : T.Nonempty) :
    0 < treeMass wY T :=
  Finset.sum_pos (fun u _ => hwYpos u) hT

private lemma sum_subtype_eq_sum_dite {α : Type*} [Fintype α] [DecidableEq α]
    (P : α → Prop) [DecidablePred P] (G : {a : α // P a} → ℝ) :
    ∑ a : {a : α // P a}, G a = ∑ a : α, if h : P a then G ⟨a, h⟩ else 0 := by
  rw [← Finset.sum_filter_add_sum_filter_not Finset.univ P]
  have h0 : ∑ a ∈ Finset.univ.filter (fun a => ¬ P a), (if h : P a then G ⟨a, h⟩ else 0) = 0 :=
    Finset.sum_eq_zero fun a ha => dif_neg (Finset.mem_filter.mp ha).2
  rw [h0, add_zero]
  refine Finset.sum_bij (fun a _ => a.1)
    (fun a _ => Finset.mem_filter.mpr ⟨Finset.mem_univ _, a.2⟩)
    (fun _ _ _ _ h => Subtype.ext h)
    (fun a ha => ⟨⟨a, (Finset.mem_filter.mp ha).2⟩, Finset.mem_univ _, rfl⟩)
    (fun a _ => by rw [dif_pos a.2])

/-- Helper: color of `u` under `cubeMap` when flipping by `c : Bool`. -/
private lemma cubeMap_val_eq_iff_bool {p : ColorPair 3} {a b : Fin 3} (ha : p.mem a) (hb : p.mem b) (c : Bool) :
    ((if c = true then p.swap a else a) = b) ↔ c = decide (a ≠ b) := by
  cases c
  · simp
  · simp only [↓reduceIte, Bool.true_eq, decide_eq_true_eq]
    constructor
    · intro h heq; exact p.swap_ne_self ha (h.trans heq.symm)
    · intro hne
      rcases ha with h1 | h2 <;> rcases hb with h3 | h4
      · exact (hne (h1.trans h3.symm)).elim
      · rw [h1, h4, p.swap_fst]
      · rw [h2, h3, p.swap_snd]
      · exact (hne (h2.trans h4.symm)).elim

/-- Helper for Case 3 of `merge_cube_restriction_bound`: when `Kx ≠ Ky` and exactly one of `Kx, Ky`
is active (`Kact`), equality `η.val x₀ = η.val y₀` freezes `Kact` on a single half of the cube `O`! -/
private lemma merge_cube_one_active (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (wY : VY → ℝ) (hwYpos : ∀ u, 0 < wY u) (hwYli : LinearIndependent ℚ wY)
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀)
    (p : ColorPair 3) (fY : ListColoring Y LY → ℝ) (O : {O // O ∈ cubes Y LY p})
    (hboth : p.mem ((modeRep Y LY p O).val x₀) ∧ p.mem ((modeRep Y LY p O).val y₀))
    (hKneq : compOf Y LY p (modeRep Y LY p O) x₀ ≠ compOf Y LY p (modeRep Y LY p O) y₀)
    (Kact : Finset VY) (hKact : Kact ∈ activeTrees Y LY p (modeRep Y LY p O))
    (hKact_xy : (Kact = compOf Y LY p (modeRep Y LY p O) x₀ ∧
        compOf Y LY p (modeRep Y LY p O) y₀ ∉ activeTrees Y LY p (modeRep Y LY p O)) ∨
      (Kact = compOf Y LY p (modeRep Y LY p O) y₀ ∧
        compOf Y LY p (modeRep Y LY p O) x₀ ∉ activeTrees Y LY p (modeRep Y LY p O))) :
    let Y' := mergeGraph Y x₀ y₀
    let L' := mergeList LY x₀ y₀
    let w'M := mergeWeight wY x₀ y₀
    let fY' : ListColoring Y' L' → ℝ := fun z => fY ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm z).1
    let dp : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        pairOp Y' L' w'M p fY' (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, h⟩) - pairOp Y LY wY p fY η
      else 0
    let U' : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, h⟩
        (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
          (if none ∈ T'.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
          ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card)
      else 0
    2 * ∑ η ∈ O.1, dp η ^ 2 + ∑ η ∈ O.1, U' η ≤
      BooleanCube.cubeCurrent (fun T : {T // T ∈ activeTrees Y LY p (modeRep Y LY p O)} => treeMass wY T.1)
        (fun b => fY (cubeMap Y LY p (modeRep Y LY p O) b)) ⟨Kact, hKact⟩ := by
  intro Y' L' w'M fY' dp U'
  let η₀ := modeRep Y LY p O
  have hO_eq : O.1 = cubeOf Y LY p η₀ := cube_eq_modeRep Y LY p O
  let Kx := compOf Y LY p η₀ x₀
  let Ky := compOf Y LY p η₀ y₀
  have hnot_both_act : ¬ (Kx ∈ activeTrees Y LY p η₀ ∧ Ky ∈ activeTrees Y LY p η₀) := by
    rcases hKact_xy with ⟨_, hno⟩ | ⟨_, hno⟩ <;> tauto
  have hother_avoid : ∀ T ∈ (activeTrees Y LY p η₀).erase Kact, x₀ ∉ T ∧ y₀ ∉ T := by
    intro T hT
    have hTne : T ≠ Kact := (Finset.mem_erase.mp hT).1
    have hTin : T ∈ activeTrees Y LY p η₀ := Finset.mem_of_mem_erase hT
    have hcomp := activeTrees_subset_pairComponents Y LY p η₀ hTin
    obtain ⟨u, _, rfl⟩ := Finset.mem_image.mp hcomp
    constructor
    · intro hxT
      have hEq : compOf Y LY p η₀ u = Kx := by
        have hr : (pairGraph Y LY p η₀).Reachable u x₀ := (Finset.mem_filter.mp hxT).2
        ext w; simp only [Kx, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
      rcases hKact_xy with ⟨h1, _⟩ | ⟨_, hno⟩
      · exact hTne (hEq.trans h1.symm)
      · exact hno (by change Kx ∈ activeTrees Y LY p η₀; rw [← hEq]; exact hTin)
    · intro hyT
      have hEq : compOf Y LY p η₀ u = Ky := by
        have hr : (pairGraph Y LY p η₀).Reachable u y₀ := (Finset.mem_filter.mp hyT).2
        ext w; simp only [Ky, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
      rcases hKact_xy with ⟨_, hno⟩ | ⟨h1, _⟩
      · exact hno (by change Ky ∈ activeTrees Y LY p η₀; rw [← hEq]; exact hTin)
      · exact hTne (hEq.trans h1.symm)
  -- `U' η = 0` for every `η ∈ O.1`!
  have hU'0 : ∑ η ∈ O.1, U' η = 0 := by
    apply Finset.sum_eq_zero; intro η hη
    dsimp only [U']
    split_ifs with heq
    · have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
      have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
      have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
      have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
      have hxp : p.mem (η.val x₀) := by
        obtain ⟨S, _, rfl⟩ := hrel
        by_cases h : ∃ T ∈ S, x₀ ∈ T
        · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
        · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
      have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
      have hKn_not : compOf Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) none ∉
          activeTrees Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) := by
        rw [hm.1, hact_η, hcx, hcy]; rintro ⟨_, h1, h2⟩; exact hnot_both_act ⟨h1, h2⟩
      have hnum0 : ∑ T' : {T' // T' ∈ activeTrees Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)},
          (if none ∈ T'.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
              (fun b => fY' (cubeMap Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) b)) T' = 0 := by
        apply Finset.sum_eq_zero; intro T' _
        have hnn : none ∉ T'.1 := by
          intro hmem
          rcases hm.2.1 T'.1 T'.2 with hEq | ⟨T, _, hxT, hyT, hEq⟩
          · exact hKn_not (hEq ▸ T'.2)
          · rw [hEq, projYSet_mem_none] at hmem; rcases hmem with h | h <;> contradiction
        simp [hnn]
      rw [hnum0, zero_div]
    · rfl
  rw [hU'0, add_zero]
  -- Reindex `activeTrees Y LY p η₀` as `Option ι_er` with `none ↦ Kact`!
  let ι_full := {T // T ∈ activeTrees Y LY p η₀}
  let ι_er := {T // T ∈ (activeTrees Y LY p η₀).erase Kact}
  let eOpt : Option ι_er ≃ ι_full :=
    { toFun := Option.elim' ⟨Kact, hKact⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
      invFun := fun T => if h : T.1 = Kact then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
      left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
      right_inv := fun T => by
        by_cases h : T.1 = Kact
        · simp only [h, ↓reduceDIte]; exact Subtype.ext h.symm
        · simp [h] }
  let wOpt : Option ι_er → ℝ := fun o => treeMass wY (eOpt o).1
  let fOpt : (Option ι_er → Bool) → ℝ := fun b => fY (cubeMap Y LY p η₀ (b ∘ eOpt.symm))
  have hwOpt_pos : ∀ o, 0 < wOpt o := fun o =>
    treeMass_pos wY hwYpos (activeTrees_nonempty Y LY (eOpt o).2)
  have hwOpt_inj : Function.Injective wOpt := fun o₁ o₂ h =>
    eOpt.injective (Subtype.ext (treeMass_injective_of_linearIndependent hwYli h))
  have hcur_eq : BooleanCube.cubeCurrent (fun T : ι_full => treeMass wY T.1)
      (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kact, hKact⟩ =
      BooleanCube.cubeCurrent wOpt fOpt none := by
    have hreind := BooleanCube.cubeCurrent_reindex eOpt
      (fun T : ι_full => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) none
    exact hreind.symm
  let b₀ : Bool := decide (η₀.val x₀ ≠ η₀.val y₀)
  -- Characterize equality `η.val x₀ = η.val y₀` on `O`: happens iff `b none = b₀`!
  have heq_iff : ∀ (c : Bool) (y : ι_er → Bool),
      let η := cubeMap Y LY p η₀ (Option.elim' c y ∘ eOpt.symm)
      (η.val x₀ = η.val y₀) ↔ c = b₀ := by
    intro c y η
    rcases hKact_xy with ⟨hKx_eq, hKy_not⟩ | ⟨hKy_eq, hKx_not⟩
    · have hx_in : x₀ ∈ Kact := hKx_eq ▸ mem_compOf_self Y LY p η₀ x₀
      have hy_not_all : ∀ T ∈ activeTrees Y LY p η₀, y₀ ∉ T := by
        intro T hT hyT
        by_cases hTK : T = Kact
        · subst hTK; apply hKneq
          have hr : (pairGraph Y LY p η₀).Reachable x₀ y₀ := (Finset.mem_filter.mp (hKx_eq ▸ hyT)).2
          ext w; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
          exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
        · exact (hother_avoid T (Finset.mem_erase.mpr ⟨hTK, hT⟩)).2 hyT
      have hvx : η.val x₀ = if c = true then p.swap (η₀.val x₀) else η₀.val x₀ := by
        dsimp only [η]; rw [cubeMap_val_mem Y LY p η₀ _ hKact hx_in]
        have he : eOpt.symm ⟨Kact, hKact⟩ = none := by simp [eOpt]
        simp only [Function.comp_apply, he, Option.elim'_none]
      have hvy : η.val y₀ = η₀.val y₀ := cubeMap_val_not_mem Y LY p η₀ _ hy_not_all
      rw [hvx, hvy]
      exact cubeMap_val_eq_iff_bool hboth.1 hboth.2 c
    · have hy_in : y₀ ∈ Kact := hKy_eq ▸ mem_compOf_self Y LY p η₀ y₀
      have hx_not_all : ∀ T ∈ activeTrees Y LY p η₀, x₀ ∉ T := by
        intro T hT hxT
        by_cases hTK : T = Kact
        · subst hTK; apply hKneq
          have hr : (pairGraph Y LY p η₀).Reachable y₀ x₀ := (Finset.mem_filter.mp (hKy_eq ▸ hxT)).2
          ext w; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and]
          exact ⟨fun h => hr.trans h, fun h => hr.symm.trans h⟩
        · exact (hother_avoid T (Finset.mem_erase.mpr ⟨hTK, hT⟩)).1 hxT
      have hvx : η.val x₀ = η₀.val x₀ := cubeMap_val_not_mem Y LY p η₀ _ hx_not_all
      have hvy : η.val y₀ = if c = true then p.swap (η₀.val y₀) else η₀.val y₀ := by
        dsimp only [η]; rw [cubeMap_val_mem Y LY p η₀ _ hKact hy_in]
        have he : eOpt.symm ⟨Kact, hKact⟩ = none := by simp [eOpt]
        simp only [Function.comp_apply, he, Option.elim'_none]
      rw [hvx, hvy, eq_comm]
      have h1 := cubeMap_val_eq_iff_bool hboth.2 hboth.1 c
      have hne_sym : decide (η₀.val y₀ ≠ η₀.val x₀) = b₀ := by
        dsimp only [b₀]; simp [ne_comm]
      rwa [hne_sym] at h1
  -- Rewrite `∑ η ∈ O.1, dp η ^ 2` as `∑ y : ι_er → Bool, dp (η (b₀, y)) ^ 2`:
  let eB : Bool × (ι_er → Bool) ≃ (ι_full → Bool) :=
    { toFun := fun q => Option.elim' q.1 q.2 ∘ eOpt.symm
      invFun := fun bf => (bf (eOpt none), fun j => bf (eOpt (some j)))
      left_inv := fun ⟨c, y⟩ => by ext <;> simp
      right_inv := fun bf => by
        ext T; dsimp only [Function.comp_apply]
        cases h : eOpt.symm T with
        | none => rw [eOpt.symm_apply_eq.mp h]; simp
        | some j => rw [eOpt.symm_apply_eq.mp h]; simp }
  have hsum_O : ∑ η ∈ O.1, dp η ^ 2 =
      ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 := by
    rw [← Finset.sum_coe_sort O.1]
    have h1 : ∑ η : {η // η ∈ O.1}, dp η.1 ^ 2 =
        ∑ q : Bool × (ι_er → Bool), dp (cubeMap Y LY p η₀ (Option.elim' q.1 q.2 ∘ eOpt.symm)) ^ 2 := by
      refine (Fintype.sum_equiv (eB.trans (modeCubeEquiv Y LY p O)) _ _ (fun q => ?_)).symm
      rfl
    rw [h1, Fintype.sum_prod_type]
    rw [Finset.sum_eq_single b₀]
    · intro c _ hcb
      apply Finset.sum_eq_zero; intro y _
      have hne : (cubeMap Y LY p η₀ (Option.elim' c y ∘ eOpt.symm)).val x₀ ≠
          (cubeMap Y LY p η₀ (Option.elim' c y ∘ eOpt.symm)).val y₀ := fun h => hcb ((heq_iff c y).mp h)
      simp [dp, hne]
    · intro h; exact (h (Finset.mem_univ _)).elim
  -- For each `y`, match `dp (η (b₀, y))` with `cubeOp wEr fEr y - cubeOp wOpt fOpt (Option.elim' b₀ y)`!
  have hdp_match : ∀ y : ι_er → Bool,
      dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) =
        BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y -
          BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) := by
    intro y
    let η := cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)
    have hη_mem : η ∈ O.1 := (modeCubeEquiv Y LY p O (Option.elim' b₀ y ∘ eOpt.symm)).2
    have heq : η.val x₀ = η.val y₀ := (heq_iff b₀ y).mpr rfl
    have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη_mem)).2
    have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
    have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
    have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
    have hxp : p.mem (η.val x₀) := by
      obtain ⟨S, _, hS⟩ := hrel; rw [hS]
      by_cases h : ∃ T ∈ S, x₀ ∈ T
      · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
      · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
    let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
    have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
    have hKn_not : compOf Y' L' p ζ none ∉ activeTrees Y' L' p ζ := by
      rw [hm.1, hact_η, hcx, hcy]; rintro ⟨_, h1, h2⟩; exact hnot_both_act ⟨h1, h2⟩
    -- Build `eEr : {T' // T' ∈ activeTrees Y' L' p ζ} ≃ ι_er`!
    have hY'_eq : activeTrees Y' L' p ζ = ((activeTrees Y LY p η₀).erase Kact).image (projYSet x₀ y₀) := by
      ext T'; simp only [Finset.mem_image]; constructor
      · intro hT'
        rcases hm.2.1 T' hT' with rfl | ⟨T, hT, hxT, hyT, rfl⟩
        · exact (hKn_not hT').elim
        · have hT0 : T ∈ activeTrees Y LY p η₀ := hact_η ▸ hT
          have hTne : T ≠ Kact := by
            rintro rfl
            rcases hKact_xy with ⟨h1, _⟩ | ⟨h1, _⟩
            · exact hxT (h1 ▸ mem_compOf_self Y LY p η₀ x₀)
            · exact hyT (h1 ▸ mem_compOf_self Y LY p η₀ y₀)
          exact ⟨T, Finset.mem_erase.mpr ⟨hTne, hT0⟩, rfl⟩
      · rintro ⟨T, hT, rfl⟩
        have hav := hother_avoid T hT
        exact hm.2.2 T (hact_η.symm ▸ Finset.mem_of_mem_erase hT) hav.1 hav.2
    have hinj_er : Set.InjOn (projYSet x₀ y₀) (((activeTrees Y LY p η₀).erase Kact) : Set (Finset VY)) := by
      intro T₁ hT₁ T₂ hT₂ hpeq
      have h1 := hother_avoid T₁ hT₁; have h2 := hother_avoid T₂ hT₂
      ext u; by_cases hu : u = x₀ ∨ u = y₀
      · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
      · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hpeq
        simpa only [projYSet_mem_some, eq_iff_iff] using this
    let eEr_inv : ι_er ≃ {T' // T' ∈ activeTrees Y' L' p ζ} :=
      Equiv.ofBijective (fun T => ⟨projYSet x₀ y₀ T.1, hY'_eq ▸ Finset.mem_image_of_mem _ T.2⟩)
        ⟨fun a b h => Subtype.ext (hinj_er a.2 b.2 (congr_arg Subtype.val h)),
         fun T' => by
           have hmem : T'.1 ∈ ((activeTrees Y LY p η₀).erase Kact).image (projYSet x₀ y₀) := hY'_eq ▸ T'.2
           obtain ⟨T, hT, hTeq⟩ := Finset.mem_image.mp hmem
           exact ⟨⟨T, hT⟩, Subtype.ext hTeq⟩⟩
    let eEr := eEr_inv.symm
    have heEr_symm_val : ∀ j : ι_er, (eEr.symm j).1 = projYSet x₀ y₀ j.1 := fun _ => rfl
    have hY_op : pairOp Y LY wY p fY η = BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) := by
      have h1 := pairOp_cubeMap Y LY wY p fY η₀ (Option.elim' b₀ y ∘ eOpt.symm)
      have h2 := BooleanCube.cubeOp_reindex eOpt (fun T : ι_full => treeMass wY T.1)
        (fun b => fY (cubeMap Y LY p η₀ b)) (Option.elim' b₀ y)
      exact h1.trans h2.symm
    have hY'_op : pairOp Y' L' w'M p fY' ζ =
        BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y := by
      unfold pairOp
      have hmass : (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1) =
          (fun j : ι_er => wOpt (some j)) ∘ eEr := by
        ext T'
        have hT'eq : T' = eEr.symm (eEr T') := (eEr.symm_apply_apply T').symm
        have hval : T'.1 = projYSet x₀ y₀ (eEr T').1 := congr_arg Subtype.val hT'eq
        have hav := hother_avoid (eEr T').1 (eEr T').2
        rw [hval, projYSet_treeMass_of_not_mem wY hav.1 hav.2]; rfl
      have hfunc : (fun b' : {T' // T' ∈ activeTrees Y' L' p ζ} → Bool => fY' (cubeMap Y' L' p ζ b')) =
          fun b' => (fun y' => fOpt (Option.elim' b₀ (fun j => xor (y' j) (y j)))) (b' ∘ eEr.symm) := by
        ext b'; dsimp only [fY', fOpt]; apply congr_arg fY
        let bMid : {T // T ∈ activeTrees Y LY p η} → Bool := fun T =>
          if h : T.1 = Kact then false else (b' ∘ eEr.symm) ⟨T.1, Finset.mem_erase.mpr ⟨h, hact_η ▸ T.2⟩⟩
        have h1 : ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm (cubeMap Y' L' p ζ b')).1 =
            cubeMap Y LY p η bMid := by
          refine unmerge_cubeMap_eq Y LY x₀ y₀ hxy hnotadj p η heq b' bMid
            (fun T hT hT' hxT hyT => ?_)
            (fun T hT hxT => ?_)
            (fun T hT hyT => ?_)
          · have hTne : T ≠ Kact := by
              rintro rfl
              rcases hKact_xy with ⟨h1, _⟩ | ⟨h1, _⟩
              · exact hxT (h1 ▸ mem_compOf_self Y LY p η₀ x₀)
              · exact hyT (h1 ▸ mem_compOf_self Y LY p η₀ y₀)
            simp only [bMid, hTne, ↓reduceDIte, Function.comp_apply]
            have hT'eq : eEr.symm ⟨T, Finset.mem_erase.mpr ⟨hTne, hact_η ▸ hT⟩⟩ = ⟨projYSet x₀ y₀ T, hT'⟩ :=
              Subtype.ext rfl
            rw [hT'eq]
          · have hTK : T = Kact := by
              by_contra hne
              exact (hother_avoid T (Finset.mem_erase.mpr ⟨hne, hact_η ▸ hT⟩)).1 hxT
            change (if h : T = Kact then false else _) =
              (if h : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ then _ else false)
            simp [hTK, hKn_not]
          · have hTK : T = Kact := by
              by_contra hne
              exact (hother_avoid T (Finset.mem_erase.mpr ⟨hne, hact_η ▸ hT⟩)).2 hyT
            change (if h : T = Kact then false else _) =
              (if h : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ then _ else false)
            simp [hTK, hKn_not]
        rw [h1]
        let b2 : ι_full → Bool := fun T =>
          if h : T.1 = Kact then false else (b' ∘ eEr.symm) ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
        have hshift := cubeMap_shift_aux Y LY p η₀ η (Option.elim' b₀ y ∘ eOpt.symm) b2 bMid rfl hact_η
          (fun _ _ _ => rfl)
        rw [hshift]; congr 1; ext T
        by_cases hTK : T.1 = Kact
        · have hTeq : eOpt.symm T = none := by simp [eOpt, hTK]
          simp only [b2, hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_none, Bool.false_xor]
        · have hTeq : eOpt.symm T = some ⟨T.1, Finset.mem_erase.mpr ⟨hTK, T.2⟩⟩ := by simp [eOpt, hTK]
          simp only [b2, hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_some]
      rw [hmass, hfunc]
      have hreind := BooleanCube.cubeOp_reindex eEr (fun j : ι_er => wOpt (some j))
        (fun y' => fOpt (Option.elim' b₀ (fun j => xor (y' j) (y j)))) (fun _ => false)
      rw [hreind]
      have hxor := BooleanCube.cubeOp_xor_invariance (fun j : ι_er => wOpt (some j)) y
        (fun y' => fOpt (Option.elim' b₀ y')) (fun _ => false)
      have harg : ((fun _ : {T' // T' ∈ activeTrees Y' L' p ζ} => false) ∘ eEr.symm) = (fun _ : ι_er => false) := rfl
      rw [harg, hxor]
      congr 1; ext j; simp
    dsimp only [dp]; rw [dif_pos heq, hY_op, hY'_op]
  rw [hsum_O, hcur_eq]
  have hsq_eq : ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 =
      ∑ y : ι_er → Bool,
        (BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) -
          BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y) ^ 2 := by
    apply Finset.sum_congr rfl; intro y _; rw [hdp_match y]; ring
  rw [hsq_eq]
  exact BooleanCube.cube_freeze_one_half wOpt hwOpt_pos hwOpt_inj b₀ fOpt

set_option maxHeartbeats 400000 in
/-- Core cube restriction bound for merging two distinct non-adjacent neighbors `x₀ ≠ y₀`
when both lie in `p` on a cube `O ∈ cubes Y LY p`. -/
lemma merge_cube_restriction_bound (Y : MultiGraph VY) (LY : VY → Finset (Fin 3))
    (wY : VY → ℝ) (hwYpos : ∀ u, 0 < wY u) (hwYli : LinearIndependent ℚ wY)
    (x₀ y₀ : VY) (hxy : x₀ ≠ y₀) (hnotadj : ¬ Y.adj x₀ y₀)
    (p : ColorPair 3) (fY : ListColoring Y LY → ℝ) (O : {O // O ∈ cubes Y LY p})
    (hboth : p.mem ((modeRep Y LY p O).val x₀) ∧ p.mem ((modeRep Y LY p O).val y₀)) :
    let Y' := mergeGraph Y x₀ y₀
    let L' := mergeList LY x₀ y₀
    let w'M := mergeWeight wY x₀ y₀
    let fY' : ListColoring Y' L' → ℝ := fun z => fY ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm z).1
    let dp : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        pairOp Y' L' w'M p fY' (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, h⟩) - pairOp Y LY wY p fY η
      else 0
    let U' : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, h⟩
        (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
          (if none ∈ T'.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
          ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card)
      else 0
    let U : ListColoring Y LY → ℝ := fun η =>
      (∑ T : {T // T ∈ activeTrees Y LY p η},
        ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card)
    2 * ∑ η ∈ O.1, dp η ^ 2 + ∑ η ∈ O.1, U' η ≤ ∑ η ∈ O.1, U η := by
  intro Y' L' w'M fY' dp U' U
  let η₀ := modeRep Y LY p O
  have hO_eq : O.1 = cubeOf Y LY p η₀ := cube_eq_modeRep Y LY p O
  let Kx := compOf Y LY p η₀ x₀
  let Ky := compOf Y LY p η₀ y₀
  -- Evaluate RHS `∑ η ∈ O.1, U η` as a single sum over `activeTrees Y LY p η₀`!
  have hrhs_val : ∑ η ∈ O.1, U η =
      ∑ T : {T // T ∈ activeTrees Y LY p η₀},
        ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T := by
    have hconst : ∀ η ∈ O.1, U η =
        (∑ T : {T // T ∈ activeTrees Y LY p η₀},
          ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T) /
          ((2 : ℝ) ^ (activeTrees Y LY p η₀).card) := by
      intro η hη
      obtain ⟨b, rfl⟩ := cubeMap_surjective Y LY p η₀ (hO_eq ▸ hη)
      have hcard : (activeTrees Y LY p (cubeMap Y LY p η₀ b)).card = (activeTrees Y LY p η₀).card :=
        congr_arg Finset.card (activeTrees_cubeMap Y LY p η₀ b)
      dsimp only [U]; rw [hcard]; congr 1
      have hcw := cubeWeightedCurrent_cubeMap Y LY wY p
        (fun T => (if x₀ ∈ T then (1 : ℝ) else 0) + (if y₀ ∈ T then (1 : ℝ) else 0)) fY η₀ b
      unfold cubeWeightedCurrent at hcw; exact hcw
    rw [Finset.sum_congr rfl hconst, Finset.sum_const, nsmul_eq_mul,
      hO_eq, cubeOf_card Y LY p η₀]
    have hpow : ((2 : ℝ) ^ (activeTrees Y LY p η₀).card) ≠ 0 := by positivity
    push_cast; field_simp
  rw [hrhs_val]
  -- Helper: any `T ∈ activeTrees Y LY p η₀` containing `x₀` is `Kx`; containing `y₀` is `Ky`.
  have hmem_x_eq : ∀ T ∈ activeTrees Y LY p η₀, x₀ ∈ T → T = Kx := by
    intro T hT hxT
    have hcomp := activeTrees_subset_pairComponents Y LY p η₀ hT
    obtain ⟨u, _, rfl⟩ := Finset.mem_image.mp hcomp
    have hr : (pairGraph Y LY p η₀).Reachable u x₀ := (Finset.mem_filter.mp hxT).2
    ext w; simp only [Kx, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
  have hmem_y_eq : ∀ T ∈ activeTrees Y LY p η₀, y₀ ∈ T → T = Ky := by
    intro T hT hyT
    have hcomp := activeTrees_subset_pairComponents Y LY p η₀ hT
    obtain ⟨u, _, rfl⟩ := Finset.mem_image.mp hcomp
    have hr : (pairGraph Y LY p η₀).Reachable u y₀ := (Finset.mem_filter.mp hyT).2
    ext w; simp only [Ky, compOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun h => hr.symm.trans h, fun h => hr.trans h⟩
  -- Split into the 4 cases of `(Kx = Ky, Kx ∈ activeTrees, Ky ∈ activeTrees)`!
  by_cases hKx : Kx ∈ activeTrees Y LY p η₀
  · by_cases hKy : Ky ∈ activeTrees Y LY p η₀
    · by_cases hKeq : Kx = Ky
      · -- **Case 2**: `Kx = Ky ∈ activeTrees Y LY p η₀`!
        have hrhs_2 : ∑ T : {T // T ∈ activeTrees Y LY p η₀},
            ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T =
            2 * BooleanCube.cubeCurrent (fun T => treeMass wY T.1)
              (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kx, hKx⟩ := by
          rw [Finset.sum_eq_single ⟨Kx, hKx⟩]
          · have hx : x₀ ∈ Kx := mem_compOf_self Y LY p η₀ x₀
            have hy : y₀ ∈ Kx := hKeq ▸ mem_compOf_self Y LY p η₀ y₀
            simp only [hx, hy, ↓reduceIte]; ring
          · intro T _ hne
            have h1 : x₀ ∉ T.1 := fun hx => hne (Subtype.ext (hmem_x_eq T.1 T.2 hx))
            have h2 : y₀ ∉ T.1 := fun hy => hne (Subtype.ext ((hmem_y_eq T.1 T.2 hy).trans hKeq.symm))
            simp [h1, h2]
          · intro h; exact (h (Finset.mem_univ _)).elim
        rw [hrhs_2]
        -- Since `x₀, y₀ ∈ Kx`, `η.val x₀ = η.val y₀` is CONSTANT on `O`!
        have hconst_eq : ∀ η ∈ O.1, (η.val x₀ = η.val y₀) ↔ (η₀.val x₀ = η₀.val y₀) := by
          intro η hη
          have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
          obtain ⟨S, hSsub, rfl⟩ := hrel
          have hx_in : x₀ ∈ Kx := mem_compOf_self Y LY p η₀ x₀
          have hy_in : y₀ ∈ Kx := hKeq ▸ mem_compOf_self Y LY p η₀ y₀
          have hiff_S : (∃ T ∈ S, x₀ ∈ T) ↔ (∃ T ∈ S, y₀ ∈ T) := by
            constructor
            · rintro ⟨T, hTS, hxT⟩; exact ⟨T, hTS, (hmem_x_eq T (hSsub hTS) hxT) ▸ hy_in⟩
            · rintro ⟨T, hTS, hyT⟩; exact ⟨T, hTS, ((hmem_y_eq T (hSsub hTS) hyT).trans hKeq.symm) ▸ hx_in⟩
          by_cases hflip : ∃ T ∈ S, x₀ ∈ T
          · have hflipy : ∃ T ∈ S, y₀ ∈ T := hiff_S.mp hflip
            simp only [flipTrees, hflip, hflipy, ↓reduceIte]
            exact ⟨fun h => by simpa [p.swap_swap] using congr_arg p.swap h, fun h => by rw [h]⟩
          · have hflipy : ¬ ∃ T ∈ S, y₀ ∈ T := mt hiff_S.mpr hflip
            simp only [flipTrees, hflip, hflipy, ↓reduceIte]
        by_cases heq0 : η₀.val x₀ = η₀.val y₀
        · -- Every `η ∈ O.1` has `η.val x₀ = η.val y₀`, `Kn ∉ activeTrees Y'` (so `U' = 0`),
          -- and `activeTrees Y'` removes `Kx`! Apply `cube_freeze_one_half` to both `b₀ ∈ Bool`!
          have hU'0 : ∑ η ∈ O.1, U' η = 0 := by
            apply Finset.sum_eq_zero; intro η hη
            have heq : η.val x₀ = η.val y₀ := (hconst_eq η hη).mpr heq0
            have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
            have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
            have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
            have hxp : p.mem (η.val x₀) := by
              obtain ⟨S, _, rfl⟩ := hrel
              by_cases h : ∃ T ∈ S, x₀ ∈ T
              · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
              · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
            have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
            have hKn_not : compOf Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) none ∉
                activeTrees Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) := by
              rw [hm.1]; rintro ⟨hne, _, _⟩; exact hne (hcx.trans (hKeq.trans hcy.symm))
            dsimp only [U']; rw [dif_pos heq]
            have hnum0 : ∑ T' : {T' // T' ∈ activeTrees Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩)},
                (if none ∈ T'.1 then (2 : ℝ) else 0) *
                  BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
                    (fun b => fY' (cubeMap Y' L' p (mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩) b)) T' = 0 := by
              apply Finset.sum_eq_zero; intro T' _
              have hnn : none ∉ T'.1 := by
                intro hmem
                rcases hm.2.1 T'.1 T'.2 with hEq | ⟨T, _, hxT, hyT, hEq⟩
                · exact hKn_not (hEq ▸ T'.2)
                · rw [hEq, projYSet_mem_none] at hmem
                  rcases hmem with h | h
                  · exact hxT h
                  · exact hyT h
              simp [hnn]
            rw [hnum0, zero_div]
          rw [hU'0, add_zero]
          let ι_full := {T // T ∈ activeTrees Y LY p η₀}
          let ι_er := {T // T ∈ (activeTrees Y LY p η₀).erase Kx}
          let eOpt : Option ι_er ≃ ι_full :=
            { toFun := Option.elim' ⟨Kx, hKx⟩ (fun T => ⟨T.1, Finset.mem_of_mem_erase T.2⟩)
              invFun := fun T => if h : T.1 = Kx then none else some ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
              left_inv := fun o => by cases o with | none => simp | some T => simp [(Finset.mem_erase.mp T.2).1]
              right_inv := fun T => by
                by_cases h : T.1 = Kx
                · simp only [h, ↓reduceDIte]; exact Subtype.ext h.symm
                · simp [h] }
          let wOpt : Option ι_er → ℝ := fun o => treeMass wY (eOpt o).1
          let fOpt : (Option ι_er → Bool) → ℝ := fun b => fY (cubeMap Y LY p η₀ (b ∘ eOpt.symm))
          have hwOpt_pos : ∀ o, 0 < wOpt o := fun o =>
            treeMass_pos wY hwYpos (activeTrees_nonempty Y LY (eOpt o).2)
          have hwOpt_inj : Function.Injective wOpt := fun o₁ o₂ h =>
            eOpt.injective (Subtype.ext (treeMass_injective_of_linearIndependent hwYli h))
          have hcur_eq : BooleanCube.cubeCurrent (fun T : ι_full => treeMass wY T.1)
              (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kx, hKx⟩ =
              BooleanCube.cubeCurrent wOpt fOpt none :=
            (BooleanCube.cubeCurrent_reindex eOpt (fun T : ι_full => treeMass wY T.1)
              (fun b => fY (cubeMap Y LY p η₀ b)) none).symm
          let eB : Bool × (ι_er → Bool) ≃ (ι_full → Bool) :=
            { toFun := fun q => Option.elim' q.1 q.2 ∘ eOpt.symm
              invFun := fun bf => (bf (eOpt none), fun j => bf (eOpt (some j)))
              left_inv := fun ⟨c, y⟩ => by ext <;> simp
              right_inv := fun bf => by
                ext T; dsimp only [Function.comp_apply]
                cases h : eOpt.symm T with
                | none => rw [eOpt.symm_apply_eq.mp h]; simp
                | some j => rw [eOpt.symm_apply_eq.mp h]; simp }
          have hsum_O : ∑ η ∈ O.1, dp η ^ 2 =
              ∑ b₀ : Bool, ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 := by
            rw [← Finset.sum_coe_sort O.1]
            have h1 : ∑ η : {η // η ∈ O.1}, dp η.1 ^ 2 =
                ∑ q : Bool × (ι_er → Bool), dp (cubeMap Y LY p η₀ (Option.elim' q.1 q.2 ∘ eOpt.symm)) ^ 2 :=
              (Fintype.sum_equiv (eB.trans (modeCubeEquiv Y LY p O)) _ _ (fun _ => rfl)).symm
            rw [h1, Fintype.sum_prod_type]
          have hdp_match : ∀ (b₀ : Bool) (y : ι_er → Bool),
              dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) =
                BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y -
                  BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) := by
            intro b₀ y
            let η := cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)
            have hη_mem : η ∈ O.1 := (modeCubeEquiv Y LY p O (Option.elim' b₀ y ∘ eOpt.symm)).2
            have heq : η.val x₀ = η.val y₀ := (hconst_eq η hη_mem).mpr heq0
            have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη_mem)).2
            have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
            have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
            have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
            have hxp : p.mem (η.val x₀) := by
              obtain ⟨S, _, hS⟩ := hrel; rw [hS]
              by_cases h : ∃ T ∈ S, x₀ ∈ T
              · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
              · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
            let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
            have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
            have hKn_not : compOf Y' L' p ζ none ∉ activeTrees Y' L' p ζ := by
              rw [hm.1]; rintro ⟨hne, _, _⟩; exact hne (hcx.trans (hKeq.trans hcy.symm))
            have hother_avoid : ∀ T ∈ (activeTrees Y LY p η₀).erase Kx, x₀ ∉ T ∧ y₀ ∉ T := fun T hT =>
              ⟨fun hx => (Finset.mem_erase.mp hT).1 (hmem_x_eq T (Finset.mem_of_mem_erase hT) hx),
               fun hy => (Finset.mem_erase.mp hT).1 ((hmem_y_eq T (Finset.mem_of_mem_erase hT) hy).trans hKeq.symm)⟩
            have hY'_eq : activeTrees Y' L' p ζ = ((activeTrees Y LY p η₀).erase Kx).image (projYSet x₀ y₀) := by
              ext T'; simp only [Finset.mem_image]; constructor
              · intro hT'
                rcases hm.2.1 T' hT' with rfl | ⟨T, hT, hxT, _, rfl⟩
                · exact (hKn_not hT').elim
                · exact ⟨T, Finset.mem_erase.mpr ⟨fun h => hxT (h ▸ mem_compOf_self Y LY p η₀ x₀), hact_η ▸ hT⟩, rfl⟩
              · rintro ⟨T, hT, rfl⟩
                have hav := hother_avoid T hT
                exact hm.2.2 T (hact_η.symm ▸ Finset.mem_of_mem_erase hT) hav.1 hav.2
            have hinj_er : Set.InjOn (projYSet x₀ y₀) (((activeTrees Y LY p η₀).erase Kx) : Set (Finset VY)) := by
              intro T₁ hT₁ T₂ hT₂ hpeq
              have h1 := hother_avoid T₁ hT₁; have h2 := hother_avoid T₂ hT₂
              ext u; by_cases hu : u = x₀ ∨ u = y₀
              · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
              · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hpeq
                simpa only [projYSet_mem_some, eq_iff_iff] using this
            let eEr : {T' // T' ∈ activeTrees Y' L' p ζ} ≃ ι_er :=
              (Equiv.ofBijective (fun T : ι_er => ⟨projYSet x₀ y₀ T.1, hY'_eq ▸ Finset.mem_image_of_mem _ T.2⟩)
                ⟨fun a b h => Subtype.ext (hinj_er a.2 b.2 (congr_arg Subtype.val h)),
                 fun T' => by
                   have hmem : T'.1 ∈ ((activeTrees Y LY p η₀).erase Kx).image (projYSet x₀ y₀) := hY'_eq ▸ T'.2
                   obtain ⟨T, hT, hTeq⟩ := Finset.mem_image.mp hmem
                   exact ⟨⟨T, hT⟩, Subtype.ext hTeq⟩⟩).symm
            have hY_op : pairOp Y LY wY p fY η = BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) :=
              (pairOp_cubeMap Y LY wY p fY η₀ (Option.elim' b₀ y ∘ eOpt.symm)).trans
                (BooleanCube.cubeOp_reindex eOpt (fun T : ι_full => treeMass wY T.1)
                  (fun b => fY (cubeMap Y LY p η₀ b)) (Option.elim' b₀ y)).symm
            have hY'_op : pairOp Y' L' w'M p fY' ζ =
                BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y := by
              unfold pairOp
              have hmass : (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1) =
                  (fun j : ι_er => wOpt (some j)) ∘ eEr := by
                ext T'
                have hval : T'.1 = projYSet x₀ y₀ (eEr T').1 :=
                  congr_arg Subtype.val (eEr.symm_apply_apply T').symm
                have hav := hother_avoid (eEr T').1 (eEr T').2
                rw [hval, projYSet_treeMass_of_not_mem wY hav.1 hav.2]; rfl
              have hfunc : (fun b' : {T' // T' ∈ activeTrees Y' L' p ζ} → Bool => fY' (cubeMap Y' L' p ζ b')) =
                  fun b' => (fun y' => fOpt (Option.elim' b₀ (fun j => xor (y' j) (y j)))) (b' ∘ eEr.symm) := by
                ext b'; dsimp only [fY', fOpt]; apply congr_arg fY
                let bMid : {T // T ∈ activeTrees Y LY p η} → Bool := fun T =>
                  if h : T.1 = Kx then false else (b' ∘ eEr.symm) ⟨T.1, Finset.mem_erase.mpr ⟨h, hact_η ▸ T.2⟩⟩
                have h1 : ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm (cubeMap Y' L' p ζ b')).1 =
                    cubeMap Y LY p η bMid := by
                  refine unmerge_cubeMap_eq Y LY x₀ y₀ hxy hnotadj p η heq b' bMid
                    (fun T hT hT' hxT _ => ?_)
                    (fun T hT hxT => ?_)
                    (fun T hT hyT => ?_)
                  · have hTne : T ≠ Kx := fun h => hxT (h ▸ mem_compOf_self Y LY p η₀ x₀)
                    simp only [bMid, hTne, ↓reduceDIte, Function.comp_apply]
                    have hT'eq : eEr.symm ⟨T, Finset.mem_erase.mpr ⟨hTne, hact_η ▸ hT⟩⟩ = ⟨projYSet x₀ y₀ T, hT'⟩ :=
                      Subtype.ext rfl
                    rw [hT'eq]
                  · have hTK : T = Kx := hmem_x_eq T (hact_η ▸ hT) hxT
                    change (if h : T = Kx then false else _) =
                      (if h : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ then _ else false)
                    simp [hTK, hKn_not]
                  · have hTK : T = Kx := (hmem_y_eq T (hact_η ▸ hT) hyT).trans hKeq.symm
                    change (if h : T = Kx then false else _) =
                      (if h : compOf Y' L' p ζ none ∈ activeTrees Y' L' p ζ then _ else false)
                    simp [hTK, hKn_not]
                rw [h1]
                let b2 : ι_full → Bool := fun T =>
                  if h : T.1 = Kx then false else (b' ∘ eEr.symm) ⟨T.1, Finset.mem_erase.mpr ⟨h, T.2⟩⟩
                have hshift := cubeMap_shift_aux Y LY p η₀ η (Option.elim' b₀ y ∘ eOpt.symm) b2 bMid rfl hact_η
                  (fun _ _ _ => rfl)
                rw [hshift]; congr 1; ext T
                by_cases hTK : T.1 = Kx
                · have hTeq : eOpt.symm T = none := by simp [eOpt, hTK]
                  simp only [b2, hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_none, Bool.false_xor]
                · have hTeq : eOpt.symm T = some ⟨T.1, Finset.mem_erase.mpr ⟨hTK, T.2⟩⟩ := by simp [eOpt, hTK]
                  simp only [b2, hTK, ↓reduceDIte, Function.comp_apply, hTeq, Option.elim'_some]
              rw [hmass, hfunc]
              have hreind := BooleanCube.cubeOp_reindex eEr (fun j : ι_er => wOpt (some j))
                (fun y' => fOpt (Option.elim' b₀ (fun j => xor (y' j) (y j)))) (fun _ => false)
              rw [hreind]
              have hxor := BooleanCube.cubeOp_xor_invariance (fun j : ι_er => wOpt (some j)) y
                (fun y' => fOpt (Option.elim' b₀ y')) (fun _ => false)
              have harg : ((fun _ : {T' // T' ∈ activeTrees Y' L' p ζ} => false) ∘ eEr.symm) = (fun _ : ι_er => false) := rfl
              rw [harg, hxor]
              congr 1; ext j; simp
            dsimp only [dp]; rw [dif_pos heq, hY_op, hY'_op]
          rw [hsum_O, hcur_eq, Finset.mul_sum]
          have hbf := BooleanCube.cube_freeze_one_half wOpt hwOpt_pos hwOpt_inj false fOpt
          have hbt := BooleanCube.cube_freeze_one_half wOpt hwOpt_pos hwOpt_inj true fOpt
          rw [Fintype.sum_bool]
          have hsq : ∀ b₀ : Bool,
              ∑ y : ι_er → Bool, dp (cubeMap Y LY p η₀ (Option.elim' b₀ y ∘ eOpt.symm)) ^ 2 =
                ∑ y : ι_er → Bool,
                  (BooleanCube.cubeOp wOpt fOpt (Option.elim' b₀ y) -
                    BooleanCube.cubeOp (fun j => wOpt (some j)) (fun y' => fOpt (Option.elim' b₀ y')) y) ^ 2 :=
            fun b₀ => Finset.sum_congr rfl fun y _ => by rw [hdp_match b₀ y]; ring
          rw [hsq false, hsq true]; linarith
        · -- `η₀.val x₀ ≠ η₀.val y₀`: NO `η ∈ O.1` has `η.val x₀ = η.val y₀`, so LHS = 0 ≤ RHS!
          have hdp0 : ∑ η ∈ O.1, dp η ^ 2 = 0 := Finset.sum_eq_zero fun η hη => by
            have hne : η.val x₀ ≠ η.val y₀ := fun h => heq0 ((hconst_eq η hη).mp h)
            simp [dp, hne]
          have hU'0 : ∑ η ∈ O.1, U' η = 0 := Finset.sum_eq_zero fun η hη => by
            have hne : η.val x₀ ≠ η.val y₀ := fun h => heq0 ((hconst_eq η hη).mp h)
            simp [U', hne]
          rw [hdp0, hU'0]; simp only [mul_zero, add_zero]
          exact mul_nonneg (by norm_num) (cubeCurrent_nonneg _ _ _)
      · -- **Case 4**: `Kx ≠ Ky`, BOTH `Kx` and `Ky` are active! Apply `BooleanCube.cube_merge_two`!
        have hdisj : Disjoint Kx Ky := activeTrees_disjoint Y LY hKx hKy hKeq
        have hrhs_4 : ∑ T : {T // T ∈ activeTrees Y LY p η₀},
            ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
              BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T =
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kx, hKx⟩ +
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Ky, hKy⟩ := by
          have hne_sub : (⟨Kx, hKx⟩ : {T // T ∈ activeTrees Y LY p η₀}) ≠ ⟨Ky, hKy⟩ := fun h =>
            hKeq (congr_arg Subtype.val h)
          rw [← Finset.add_sum_erase _ _ (Finset.mem_univ (⟨Kx, hKx⟩ : {T // T ∈ activeTrees Y LY p η₀}))]
          have hKy_er : (⟨Ky, hKy⟩ : {T // T ∈ activeTrees Y LY p η₀}) ∈ Finset.univ.erase ⟨Kx, hKx⟩ :=
            Finset.mem_erase.mpr ⟨hne_sub.symm, Finset.mem_univ _⟩
          rw [← Finset.add_sum_erase _ _ hKy_er]
          have hx_in : x₀ ∈ Kx := mem_compOf_self Y LY p η₀ x₀
          have hy_in : y₀ ∈ Ky := mem_compOf_self Y LY p η₀ y₀
          have hy_not_x : y₀ ∉ Kx := Finset.disjoint_right.mp hdisj hy_in
          have hx_not_y : x₀ ∉ Ky := Finset.disjoint_left.mp hdisj hx_in
          have hrest0 : ∑ T ∈ (Finset.univ.erase (⟨Kx, hKx⟩ : {T // T ∈ activeTrees Y LY p η₀})).erase ⟨Ky, hKy⟩,
              ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
                BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T = 0 := by
            apply Finset.sum_eq_zero; intro T hT
            have h1 : T.1 ≠ Ky := fun h => (Finset.mem_erase.mp hT).1 (Subtype.ext h)
            have h2 : T.1 ≠ Kx := fun h => (Finset.mem_erase.mp (Finset.mem_erase.mp hT).2).1 (Subtype.ext h)
            have hnx : x₀ ∉ T.1 := fun hx => h2 (hmem_x_eq T.1 T.2 hx)
            have hny : y₀ ∉ T.1 := fun hy => h1 (hmem_y_eq T.1 T.2 hy)
            simp [hnx, hny]
          rw [hrest0, add_zero]
          simp only [hx_in, hy_in, hy_not_x, hx_not_y, ↓reduceIte]; ring
        rw [hrhs_4]
        let ι_full := {T // T ∈ activeTrees Y LY p η₀}
        let ι_rest := {T // T ∈ ((activeTrees Y LY p η₀).erase Kx).erase Ky}
        have hrest_avoid : ∀ T ∈ ((activeTrees Y LY p η₀).erase Kx).erase Ky, x₀ ∉ T ∧ y₀ ∉ T := by
          intro T hT
          have hne_y : T ≠ Ky := (Finset.mem_erase.mp hT).1
          have hne_x : T ≠ Kx := (Finset.mem_erase.mp (Finset.mem_erase.mp hT).2).1
          have hTin : T ∈ activeTrees Y LY p η₀ := Finset.mem_of_mem_erase (Finset.mem_of_mem_erase hT)
          exact ⟨fun hx => hne_x (hmem_x_eq T hTin hx), fun hy => hne_y (hmem_y_eq T hTin hy)⟩
        let eSum : Bool ⊕ ι_rest ≃ ι_full :=
          { toFun := Sum.elim (fun b => if b then ⟨Ky, hKy⟩ else ⟨Kx, hKx⟩)
              (fun T => ⟨T.1, Finset.mem_of_mem_erase (Finset.mem_of_mem_erase T.2)⟩)
            invFun := fun T =>
              if hx : T.1 = Kx then Sum.inl false
              else if hy : T.1 = Ky then Sum.inl true
              else Sum.inr ⟨T.1, Finset.mem_erase.mpr ⟨hy, Finset.mem_erase.mpr ⟨hx, T.2⟩⟩⟩
            left_inv := fun s => by
              rcases s with b | T
              · cases b <;> simp [hKeq, Ne.symm hKeq]
              · have hne_y := (Finset.mem_erase.mp T.2).1
                have hne_x := (Finset.mem_erase.mp (Finset.mem_erase.mp T.2).2).1
                simp [hne_x, hne_y]
            right_inv := fun T => by
              by_cases hx : T.1 = Kx
              · simp [hx]; exact Subtype.ext hx.symm
              · by_cases hy : T.1 = Ky
                · simp [hx, hy, Ne.symm hKeq]; exact Subtype.ext hy.symm
                · simp [hx, hy] }
        let wSum : Bool ⊕ ι_rest → ℝ := fun s => treeMass wY (eSum s).1
        let fSum : (Bool ⊕ ι_rest → Bool) → ℝ := fun bf => fY (cubeMap Y LY p η₀ (bf ∘ eSum.symm))
        have hwSum_pos : ∀ s, 0 < wSum s := fun s =>
          treeMass_pos wY hwYpos (activeTrees_nonempty Y LY (eSum s).2)
        have hwSum_inj : Function.Injective wSum := fun s₁ s₂ h =>
          eSum.injective (Subtype.ext (treeMass_injective_of_linearIndependent hwYli h))
        let flip : Bool := decide (η₀.val x₀ ≠ η₀.val y₀)
        let emb : (Option ι_rest → Bool) → (Bool ⊕ ι_rest → Bool) :=
          fun y => Sum.elim (fun b => if b then xor (y none) flip else y none) (fun j => y (some j))
        let f'Opt : (Option ι_rest → Bool) → ℝ := fun y => fSum (emb y)
        let w'Opt : Option ι_rest → ℝ :=
          Option.elim' (wSum (Sum.inl false) + wSum (Sum.inl true)) (fun j => wSum (Sum.inr j))
        have hcur_x : BooleanCube.cubeCurrent (fun T : ι_full => treeMass wY T.1)
            (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kx, hKx⟩ =
            BooleanCube.cubeCurrent wSum fSum (Sum.inl false) :=
          (BooleanCube.cubeCurrent_reindex eSum (fun T : ι_full => treeMass wY T.1)
            (fun b => fY (cubeMap Y LY p η₀ b)) (Sum.inl false)).symm
        have hcur_y : BooleanCube.cubeCurrent (fun T : ι_full => treeMass wY T.1)
            (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Ky, hKy⟩ =
            BooleanCube.cubeCurrent wSum fSum (Sum.inl true) :=
          (BooleanCube.cubeCurrent_reindex eSum (fun T : ι_full => treeMass wY T.1)
            (fun b => fY (cubeMap Y LY p η₀ b)) (Sum.inl true)).symm
        -- Characterize `η.val x₀ = η.val y₀` on `Bool ⊕ ι_rest → Bool`!
        have heq_iff : ∀ bf : Bool ⊕ ι_rest → Bool,
            let η := cubeMap Y LY p η₀ (bf ∘ eSum.symm)
            (η.val x₀ = η.val y₀) ↔ bf (Sum.inl true) = xor (bf (Sum.inl false)) flip := by
          intro bf η
          have hvx : η.val x₀ = if bf (Sum.inl false) = true then p.swap (η₀.val x₀) else η₀.val x₀ := by
            dsimp only [η]; rw [cubeMap_val_mem Y LY p η₀ _ hKx (mem_compOf_self Y LY p η₀ x₀)]
            have he : eSum.symm ⟨Kx, hKx⟩ = Sum.inl false := by simp [eSum]
            simp only [Function.comp_apply, he]
          have hvy : η.val y₀ = if bf (Sum.inl true) = true then p.swap (η₀.val y₀) else η₀.val y₀ := by
            dsimp only [η]; rw [cubeMap_val_mem Y LY p η₀ _ hKy (mem_compOf_self Y LY p η₀ y₀)]
            have he : eSum.symm ⟨Ky, hKy⟩ = Sum.inl true := by simp [eSum, Ne.symm hKeq]
            simp only [Function.comp_apply, he]
          rw [hvx, hvy]
          cases bf (Sum.inl false) <;> cases bf (Sum.inl true)
          · simp [flip]
          · simp only [Bool.false_eq_true, ↓reduceIte, Bool.false_xor, Bool.true_eq]
            rw [eq_comm]
            have h1 := cubeMap_val_eq_iff_bool hboth.2 hboth.1 true
            simp only [↓reduceIte, Bool.true_eq, decide_eq_true_eq] at h1
            exact h1.trans (by simp [flip, ne_comm]; rfl)
          · simp only [↓reduceIte, Bool.false_eq_true, Bool.true_xor, Bool.false_eq]
            have h1 := cubeMap_val_eq_iff_bool hboth.1 hboth.2 true
            simp only [↓reduceIte, Bool.true_eq, decide_eq_true_eq] at h1
            exact h1.trans (by simp [flip]; rfl)
          · simp only [↓reduceIte, Bool.true_xor, Bool.true_eq, Bool.not_eq_true', flip,
              decide_eq_false_iff_not, not_not]
            exact ⟨fun h => by simpa [p.swap_swap] using congr_arg p.swap h, fun h => by rw [h]⟩
        -- Bijection `(Bool × (Option ι_rest → Bool)) ≃ (ι_full → Bool)` isolating the diagonal `d = false`!
        let eDiag : Bool × (Option ι_rest → Bool) ≃ (ι_full → Bool) :=
          { toFun := fun q =>
              (Sum.elim (fun b => if b then xor (xor (q.2 none) flip) q.1 else q.2 none)
                (fun j => q.2 (some j))) ∘ eSum.symm
            invFun := fun bf =>
              (xor (bf (eSum (Sum.inl true))) (xor (bf (eSum (Sum.inl false))) flip),
               Option.elim' (bf (eSum (Sum.inl false))) (fun j => bf (eSum (Sum.inr j))))
            left_inv := fun ⟨d, y⟩ => by
              apply Prod.ext
              · simp only [Function.comp_apply, Equiv.symm_apply_apply, Sum.elim_inl, ↓reduceIte,
                  Bool.false_eq_true]
                cases y none <;> cases flip <;> cases d <;> rfl
              · ext o; cases o <;> simp
            right_inv := fun bf => by
              ext T; dsimp only [Function.comp_apply]
              cases h : eSum.symm T with
              | inl b =>
                cases b
                · have hT : T = eSum (Sum.inl false) := eSum.symm_apply_eq.mp h
                  rw [hT]; simp only [Equiv.symm_apply_apply, Sum.elim_inl, Bool.false_eq_true, ↓reduceIte,
                    Option.elim'_none]
                · have hT : T = eSum (Sum.inl true) := eSum.symm_apply_eq.mp h
                  rw [hT]; simp only [Equiv.symm_apply_apply, Sum.elim_inl, ↓reduceIte, Option.elim'_none]
                  cases bf (eSum (Sum.inl true)) <;> cases bf (eSum (Sum.inl false)) <;> cases flip <;> rfl
              | inr j =>
                have hT : T = eSum (Sum.inr j) := eSum.symm_apply_eq.mp h
                rw [hT]; simp only [Equiv.symm_apply_apply, Sum.elim_inr, Option.elim'_some] }
        have hsum_diag : ∀ G : ListColoring Y LY → ℝ,
            (∀ η ∈ O.1, η.val x₀ ≠ η.val y₀ → G η = 0) →
            ∑ η ∈ O.1, G η = ∑ y : Option ι_rest → Bool, G (cubeMap Y LY p η₀ (emb y ∘ eSum.symm)) := by
          intro G hG0
          rw [← Finset.sum_coe_sort O.1]
          have h1 : ∑ η : {η // η ∈ O.1}, G η.1 =
              ∑ q : Bool × (Option ι_rest → Bool), G (cubeMap Y LY p η₀ (eDiag q)) :=
            (Fintype.sum_equiv (eDiag.trans (modeCubeEquiv Y LY p O)) _ _ (fun _ => rfl)).symm
          rw [h1, Fintype.sum_prod_type, Fintype.sum_bool]
          have htrue0 : ∑ y : Option ι_rest → Bool, G (cubeMap Y LY p η₀ (eDiag (true, y))) = 0 := by
            apply Finset.sum_eq_zero; intro y _
            apply hG0 _ (modeCubeEquiv Y LY p O (eDiag (true, y))).2
            intro heq
            have h := (heq_iff (Sum.elim (fun b => if b then xor (xor (y none) flip) true else y none)
              (fun j => y (some j)))).mp heq
            simp only [Sum.elim_inl, ↓reduceIte, Bool.false_eq_true] at h
            cases y none <;> cases flip <;> simp at h
          rw [htrue0, zero_add]
          apply Finset.sum_congr rfl; intro y _
          congr 2; ext T; dsimp only [eDiag, Equiv.coe_fn_mk, emb, Function.comp_apply]
          cases eSum.symm T with
          | inl b => cases b <;> simp
          | inr j => simp
        -- For every `y : Option ι_rest → Bool`, match `Y'`-cube with `(w'Opt, f'Opt)`!
        have hmatch_y : ∀ y : Option ι_rest → Bool,
            let η := cubeMap Y LY p η₀ (emb y ∘ eSum.symm)
            dp η = BooleanCube.cubeOp w'Opt f'Opt y - BooleanCube.cubeOp wSum fSum (emb y) ∧
            U' η = (2 * BooleanCube.cubeCurrent w'Opt f'Opt none) / ((2 : ℝ) ^ (Fintype.card (Option ι_rest))) := by
          intro y η
          have heq : η.val x₀ = η.val y₀ := (heq_iff (emb y)).mpr (by simp [emb])
          have hη_mem : η ∈ O.1 := (modeCubeEquiv Y LY p O (emb y ∘ eSum.symm)).2
          have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη_mem)).2
          have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
          have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
          have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
          have hxp : p.mem (η.val x₀) := by
            obtain ⟨S, _, hS⟩ := hrel; rw [hS]
            by_cases h : ∃ T ∈ S, x₀ ∈ T
            · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
            · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
          let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
          have hm := merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq
          have hm2 := hm.2.2 hxp
          let Kn := compOf Y' L' p ζ none
          have hKn_act : Kn ∈ activeTrees Y' L' p ζ := by
            rw [hm2.1, hact_η, hcx, hcy]; exact ⟨hKeq, hKx, hKy⟩
          have hKn_eq : Kn = projYSet x₀ y₀ (Kx ∪ Ky) := by
            have hc := hm.1 x₀; dsimp only at hc
            have hmem : x₀ ∈ compOf Y LY p η x₀ ∨ y₀ ∈ compOf Y LY p η x₀ := Or.inl (mem_compOf_self _ _ _ _ _)
            rw [if_pos hmem, projY_x₀, hcx, hcy] at hc
            exact hc
          have hKn_mass : treeMass w'M Kn = wSum (Sum.inl false) + wSum (Sum.inl true) := by
            rw [hKn_eq]
            exact treeMass_merge_disjoint wY x₀ y₀ (mem_compOf_self Y LY p η₀ x₀) (mem_compOf_self Y LY p η₀ y₀) hdisj
          -- Build `eOpt' : Option ι_rest ≃ {T' // T' ∈ activeTrees Y' L' p ζ}`!
          have hinj_rest : Set.InjOn (projYSet x₀ y₀) ((((activeTrees Y LY p η₀).erase Kx).erase Ky) : Set (Finset VY)) := by
            intro T₁ hT₁ T₂ hT₂ hpeq
            have h1 := hrest_avoid T₁ hT₁; have h2 := hrest_avoid T₂ hT₂
            ext u; by_cases hu : u = x₀ ∨ u = y₀
            · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
            · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hpeq
              simpa only [projYSet_mem_some, eq_iff_iff] using this
          let eOpt'_inv : Option ι_rest ≃ {T' // T' ∈ activeTrees Y' L' p ζ} :=
            Equiv.ofBijective
              (Option.elim' ⟨Kn, hKn_act⟩ (fun T => ⟨projYSet x₀ y₀ T.1,
                hm2.2.2 T.1 (hact_η.symm ▸ Finset.mem_of_mem_erase (Finset.mem_of_mem_erase T.2))
                  (hrest_avoid T.1 T.2).1 (hrest_avoid T.1 T.2).2⟩))
              ⟨fun a b hab => by
                have hv := congr_arg Subtype.val hab
                cases a with
                | none =>
                  cases b with
                  | none => rfl
                  | some Tb =>
                    have hnone : none ∈ projYSet x₀ y₀ Tb.1 := by
                      change Kn = projYSet x₀ y₀ Tb.1 at hv
                      rw [← hv]; exact mem_compOf_self Y' L' p ζ none
                    rw [projYSet_mem_none] at hnone
                    rcases hnone with h | h
                    · exact ((hrest_avoid Tb.1 Tb.2).1 h).elim
                    · exact ((hrest_avoid Tb.1 Tb.2).2 h).elim
                | some Ta =>
                  cases b with
                  | none =>
                    have hnone : none ∈ projYSet x₀ y₀ Ta.1 := by
                      change projYSet x₀ y₀ Ta.1 = Kn at hv
                      rw [hv]; exact mem_compOf_self Y' L' p ζ none
                    rw [projYSet_mem_none] at hnone
                    rcases hnone with h | h
                    · exact ((hrest_avoid Ta.1 Ta.2).1 h).elim
                    · exact ((hrest_avoid Ta.1 Ta.2).2 h).elim
                  | some Tb => exact congr_arg some (Subtype.ext (hinj_rest Ta.2 Tb.2 hv)),
               fun T' => by
                 rcases hm2.2.1 T'.1 T'.2 with hEq | ⟨T, hT, hxT, hyT, hEq⟩
                 · exact ⟨none, Subtype.ext hEq.symm⟩
                 · have hT0 : T ∈ activeTrees Y LY p η₀ := hact_η ▸ hT
                   have hne_x : T ≠ Kx := fun h => hxT (h ▸ mem_compOf_self Y LY p η₀ x₀)
                   have hne_y : T ≠ Ky := fun h => hyT (h ▸ mem_compOf_self Y LY p η₀ y₀)
                   exact ⟨some ⟨T, Finset.mem_erase.mpr ⟨hne_y, Finset.mem_erase.mpr ⟨hne_x, hT0⟩⟩⟩,
                     Subtype.ext hEq.symm⟩⟩
          let eOpt' := eOpt'_inv.symm
          have hmass' : (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1) = w'Opt ∘ eOpt' := by
            ext T'
            have hT'eq : T' = eOpt'.symm (eOpt' T') := (eOpt'.symm_apply_apply T').symm
            cases ho : eOpt' T' with
            | none =>
              have hv : T'.1 = Kn := by rw [hT'eq, ho]; rfl
              simp only [Function.comp_apply, ho]; rw [hv, hKn_mass]; rfl
            | some j =>
              have hv : T'.1 = projYSet x₀ y₀ j.1 := by rw [hT'eq, ho]; rfl
              have hav := hrest_avoid j.1 j.2
              simp only [Function.comp_apply, ho]; rw [hv, projYSet_treeMass_of_not_mem wY hav.1 hav.2]; rfl
          have hfunc' : (fun b' : {T' // T' ∈ activeTrees Y' L' p ζ} → Bool => fY' (cubeMap Y' L' p ζ b')) =
              fun b' => (fun y' => f'Opt (fun o => xor (y' o) (y o))) (b' ∘ eOpt'.symm) := by
            ext b'; dsimp only [fY', f'Opt, fSum]; apply congr_arg fY
            let bMid : {T // T ∈ activeTrees Y LY p η} → Bool := fun T =>
              if hx : T.1 = Kx then (b' ∘ eOpt'.symm) none
              else if hy : T.1 = Ky then (b' ∘ eOpt'.symm) none
              else (b' ∘ eOpt'.symm) (some ⟨T.1, Finset.mem_erase.mpr ⟨hy, Finset.mem_erase.mpr ⟨hx, hact_η ▸ T.2⟩⟩⟩)
            have h1 : ((mergeColoringEquiv Y LY x₀ y₀ hnotadj).symm (cubeMap Y' L' p ζ b')).1 =
                cubeMap Y LY p η bMid := by
              refine unmerge_cubeMap_eq Y LY x₀ y₀ hxy hnotadj p η heq b' bMid
                (fun T hT hT' hxT hyT => ?_)
                (fun T hT hxT => ?_)
                (fun T hT hyT => ?_)
              · have hne_x : T ≠ Kx := fun h => hxT (h ▸ mem_compOf_self Y LY p η₀ x₀)
                have hne_y : T ≠ Ky := fun h => hyT (h ▸ mem_compOf_self Y LY p η₀ y₀)
                simp only [bMid, hne_x, hne_y, ↓reduceDIte, Function.comp_apply]
                have hT'eq : eOpt'.symm (some ⟨T, Finset.mem_erase.mpr ⟨hne_y, Finset.mem_erase.mpr ⟨hne_x, hact_η ▸ hT⟩⟩⟩) =
                    ⟨projYSet x₀ y₀ T, hT'⟩ := Subtype.ext rfl
                rw [hT'eq]
              · have hTK : T = Kx := hmem_x_eq T (hact_η ▸ hT) hxT
                change (if hx : T = Kx then (b' ∘ eOpt'.symm) none else _) =
                  (if h : Kn ∈ activeTrees Y' L' p ζ then b' ⟨Kn, h⟩ else false)
                rw [dif_pos hTK, dif_pos hKn_act]
                exact congr_arg b' (Subtype.ext rfl)
              · have hTK : T = Ky := hmem_y_eq T (hact_η ▸ hT) hyT
                change (if hx : T = Kx then (b' ∘ eOpt'.symm) none else if hy : T = Ky then (b' ∘ eOpt'.symm) none else _) =
                  (if h : Kn ∈ activeTrees Y' L' p ζ then b' ⟨Kn, h⟩ else false)
                have hne_x : T ≠ Kx := by rw [hTK]; exact Ne.symm hKeq
                rw [dif_neg hne_x, dif_pos hTK, dif_pos hKn_act]
                exact congr_arg b' (Subtype.ext rfl)
            rw [h1]
            let b2 : ι_full → Bool := fun T =>
              if hx : T.1 = Kx then (b' ∘ eOpt'.symm) none
              else if hy : T.1 = Ky then (b' ∘ eOpt'.symm) none
              else (b' ∘ eOpt'.symm) (some ⟨T.1, Finset.mem_erase.mpr ⟨hy, Finset.mem_erase.mpr ⟨hx, T.2⟩⟩⟩)
            have hshift := cubeMap_shift_aux Y LY p η₀ η (emb y ∘ eSum.symm) b2 bMid rfl hact_η
              (fun _ _ _ => rfl)
            rw [hshift]; congr 1; ext T
            by_cases hx : T.1 = Kx
            · have hTeq : eSum.symm T = Sum.inl false := by dsimp only [eSum, Equiv.coe_fn_symm_mk]; simp [hx]
              simp only [b2, hx, ↓reduceDIte, Function.comp_apply, hTeq, emb, Sum.elim_inl, Bool.false_eq_true, ↓reduceIte]
            · by_cases hy : T.1 = Ky
              · have hTeq : eSum.symm T = Sum.inl true := by
                  dsimp only [eSum, Equiv.coe_fn_symm_mk]; simp [hx, hy, Ne.symm hKeq]
                simp only [b2, hx, hy, Ne.symm hKeq, ↓reduceDIte, Function.comp_apply, hTeq, emb, Sum.elim_inl, ↓reduceIte]
                exact (Bool.xor_assoc _ _ _).symm
              · have hTeq : eSum.symm T = Sum.inr ⟨T.1, Finset.mem_erase.mpr ⟨hy, Finset.mem_erase.mpr ⟨hx, T.2⟩⟩⟩ := by
                  dsimp only [eSum, Equiv.coe_fn_symm_mk]; simp [hx, hy]
                simp only [b2, hx, hy, ↓reduceDIte, Function.comp_apply, hTeq, emb, Sum.elim_inr]
          have hY_op : pairOp Y LY wY p fY η = BooleanCube.cubeOp wSum fSum (emb y) :=
            (pairOp_cubeMap Y LY wY p fY η₀ (emb y ∘ eSum.symm)).trans
              (BooleanCube.cubeOp_reindex eSum (fun T : ι_full => treeMass wY T.1)
                (fun b => fY (cubeMap Y LY p η₀ b)) (emb y)).symm
          have hY'_op : pairOp Y' L' w'M p fY' ζ = BooleanCube.cubeOp w'Opt f'Opt y := by
            unfold pairOp; rw [hmass', hfunc']
            have hreind := BooleanCube.cubeOp_reindex eOpt' w'Opt
              (fun y' => f'Opt (fun o => xor (y' o) (y o))) (fun _ => false)
            rw [hreind]
            have hxor := BooleanCube.cubeOp_xor_invariance w'Opt y f'Opt (fun _ => false)
            have harg : ((fun _ : {T' // T' ∈ activeTrees Y' L' p ζ} => false) ∘ eOpt'.symm) = (fun _ : Option ι_rest => false) := rfl
            rw [harg, hxor]
            congr 1; ext o; simp
          have hU'_val : U' η =
              (2 * BooleanCube.cubeCurrent w'Opt f'Opt none) / ((2 : ℝ) ^ (Fintype.card (Option ι_rest))) := by
            dsimp only [U']; rw [dif_pos heq]
            have hcard_eq : (activeTrees Y' L' p ζ).card = Fintype.card (Option ι_rest) := by
              rw [← Fintype.card_coe]; exact Fintype.card_congr eOpt'
            rw [hcard_eq]; congr 1
            rw [Finset.sum_eq_single ⟨Kn, hKn_act⟩]
            · have hnone_in : none ∈ Kn := mem_compOf_self Y' L' p ζ none
              simp only [hnone_in, ↓reduceIte]
              apply congr_arg (2 * ·)
              rw [hmass', hfunc']
              have hreind := BooleanCube.cubeCurrent_reindex eOpt' w'Opt
                (fun y' => f'Opt (fun o => xor (y' o) (y o))) ⟨Kn, hKn_act⟩
              have hne_none : eOpt' ⟨Kn, hKn_act⟩ = none := eOpt'_inv.symm_apply_apply none
              rw [hreind, hne_none]
              exact BooleanCube.cubeCurrent_xor_invariance w'Opt y f'Opt none
            · intro T' _ hne
              have hnn : none ∉ T'.1 := by
                intro hmem
                rcases hm2.2.1 T'.1 T'.2 with hEq | ⟨T, _, hxT, hyT, hEq⟩
                · exact hne (Subtype.ext hEq)
                · rw [hEq, projYSet_mem_none] at hmem
                  rcases hmem with h | h
                  · exact hxT h
                  · exact hyT h
              simp [hnn]
            · intro h; exact (h (Finset.mem_univ _)).elim
          refine ⟨?_, hU'_val⟩
          dsimp only [dp]; rw [dif_pos heq, hY_op, hY'_op]
        -- Injectivity of `w'Opt` via `mergeWeight_li`!
        have hw'Opt_inj : Function.Injective w'Opt := by
          have hw'M_li := mergeWeight_li wY hwYli x₀ y₀ hxy
          -- `w'Opt` sends `none ↦ treeMass w'M (projYSet (Kx ∪ Ky))` and `some j ↦ treeMass w'M (projYSet j.1)`.
          let toSet : Option ι_rest → Finset (MergeVert VY x₀ y₀) :=
            Option.elim' (projYSet x₀ y₀ (Kx ∪ Ky)) (fun j => projYSet x₀ y₀ j.1)
          have htoSet_mass : ∀ o, w'Opt o = treeMass w'M (toSet o) := by
            intro o; cases o with
            | none =>
              exact (treeMass_merge_disjoint wY x₀ y₀ (mem_compOf_self Y LY p η₀ x₀)
                (mem_compOf_self Y LY p η₀ y₀) hdisj).symm
            | some j =>
              exact (projYSet_treeMass_of_not_mem wY (hrest_avoid j.1 j.2).1 (hrest_avoid j.1 j.2).2).symm
          intro o₁ o₂ h
          have hs := treeMass_injective_of_linearIndependent hw'M_li
            ((htoSet_mass o₁).symm.trans (h.trans (htoSet_mass o₂)))
          cases o₁ with
          | none =>
            cases o₂ with
            | none => rfl
            | some j =>
              dsimp only [toSet, Option.elim'] at hs
              have hnn : none ∈ projYSet x₀ y₀ j.1 := by
                rw [← hs, projYSet_mem_none]; exact Or.inl (Finset.mem_union_left _ (mem_compOf_self _ _ _ _ _))
              rw [projYSet_mem_none] at hnn
              rcases hnn with h1 | h2
              · exact ((hrest_avoid j.1 j.2).1 h1).elim
              · exact ((hrest_avoid j.1 j.2).2 h2).elim
          | some j₁ =>
            cases o₂ with
            | none =>
              dsimp only [toSet, Option.elim'] at hs
              have hnn : none ∈ projYSet x₀ y₀ j₁.1 := by
                rw [hs, projYSet_mem_none]; exact Or.inl (Finset.mem_union_left _ (mem_compOf_self _ _ _ _ _))
              rw [projYSet_mem_none] at hnn
              rcases hnn with h1 | h2
              · exact ((hrest_avoid j₁.1 j₁.2).1 h1).elim
              · exact ((hrest_avoid j₁.1 j₁.2).2 h2).elim
            | some j₂ =>
              dsimp only [toSet, Option.elim'] at hs
              apply congr_arg some; apply Subtype.ext; ext u
              have h1 := hrest_avoid j₁.1 j₁.2; have h2 := hrest_avoid j₂.1 j₂.2
              by_cases hu : u = x₀ ∨ u = y₀
              · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
              · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hs
                simpa only [projYSet_mem_some, eq_iff_iff] using this
        rw [hsum_diag (fun η => dp η ^ 2) (fun η _ hne => by simp [dp, hne]),
          hsum_diag U' (fun η _ hne => by simp [U', hne]), hcur_x, hcur_y]
        have hsq_sum : ∑ y : Option ι_rest → Bool, dp (cubeMap Y LY p η₀ (emb y ∘ eSum.symm)) ^ 2 =
            ∑ y : Option ι_rest → Bool, (BooleanCube.cubeOp wSum fSum (emb y) - BooleanCube.cubeOp w'Opt f'Opt y) ^ 2 :=
          Finset.sum_congr rfl fun y _ => by rw [(hmatch_y y).1]; ring
        have hU'_sum : ∑ y : Option ι_rest → Bool, U' (cubeMap Y LY p η₀ (emb y ∘ eSum.symm)) =
            2 * BooleanCube.cubeCurrent w'Opt f'Opt none := by
          simp_rw [(hmatch_y _).2, Finset.sum_const, Finset.card_univ, Fintype.card_fun, Fintype.card_bool, nsmul_eq_mul]
          have hpow : ((2 : ℝ) ^ Fintype.card (Option ι_rest)) ≠ 0 := by positivity
          push_cast; field_simp
        rw [hsq_sum, hU'_sum]
        exact BooleanCube.cube_merge_two wSum hwSum_pos hwSum_inj flip fSum hw'Opt_inj
    · -- **Case 3a**: `Kx ∈ activeTrees`, `Ky ∉ activeTrees`!
      have hKneq : Kx ≠ Ky := fun h => hKy (h ▸ hKx)
      have hrhs_3a : ∑ T : {T // T ∈ activeTrees Y LY p η₀},
          ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T =
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Kx, hKx⟩ := by
        rw [Finset.sum_eq_single ⟨Kx, hKx⟩]
        · have hx : x₀ ∈ Kx := mem_compOf_self Y LY p η₀ x₀
          have hy : y₀ ∉ Kx := fun h => hKneq (hmem_y_eq Kx hKx h)
          simp [hx, hy]
        · intro T _ hne
          have h1 : x₀ ∉ T.1 := fun hx => hne (Subtype.ext (hmem_x_eq T.1 T.2 hx))
          have h2 : y₀ ∉ T.1 := fun hy => hKy (hmem_y_eq T.1 T.2 hy ▸ T.2)
          simp [h1, h2]
        · intro h; exact (h (Finset.mem_univ _)).elim
      rw [hrhs_3a]
      exact merge_cube_one_active Y LY wY hwYpos hwYli x₀ y₀ hxy hnotadj p fY O hboth hKneq Kx hKx (Or.inl ⟨rfl, hKy⟩)
  · by_cases hKy : Ky ∈ activeTrees Y LY p η₀
    · -- **Case 3b**: `Kx ∉ activeTrees`, `Ky ∈ activeTrees`!
      have hKneq : Kx ≠ Ky := fun h => hKx (h.symm ▸ hKy)
      have hrhs_3b : ∑ T : {T // T ∈ activeTrees Y LY p η₀},
          ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
            BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) T =
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η₀ b)) ⟨Ky, hKy⟩ := by
        rw [Finset.sum_eq_single ⟨Ky, hKy⟩]
        · have hy : y₀ ∈ Ky := mem_compOf_self Y LY p η₀ y₀
          have hx : x₀ ∉ Ky := fun h => hKneq (hmem_x_eq Ky hKy h).symm
          simp [hx, hy]
        · intro T _ hne
          have h1 : x₀ ∉ T.1 := fun hx => hKx (hmem_x_eq T.1 T.2 hx ▸ T.2)
          have h2 : y₀ ∉ T.1 := fun hy => hne (Subtype.ext (hmem_y_eq T.1 T.2 hy))
          simp [h1, h2]
        · intro h; exact (h (Finset.mem_univ _)).elim
      rw [hrhs_3b]
      exact merge_cube_one_active Y LY wY hwYpos hwYli x₀ y₀ hxy hnotadj p fY O hboth hKneq Ky hKy (Or.inr ⟨rfl, hKx⟩)
    · -- **Case 1**: NEITHER `Kx` NOR `Ky` is active! `dp = 0` and `U' = 0` on `O`!
      have hdp0 : ∑ η ∈ O.1, dp η ^ 2 = 0 := by
        apply Finset.sum_eq_zero; intro η hη
        dsimp only [dp]; split_ifs with heq
        · have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
          have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
          have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
          have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
          have hxp : p.mem (η.val x₀) := by
            obtain ⟨S, _, rfl⟩ := hrel
            by_cases h : ∃ T ∈ S, x₀ ∈ T
            · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
            · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
          let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
          have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
          have hKn_not : compOf Y' L' p ζ none ∉ activeTrees Y' L' p ζ := by
            rw [hm.1, hact_η, hcx, hcy]; rintro ⟨_, h1, _⟩; exact hKx h1
          have hav : ∀ T ∈ activeTrees Y LY p η, x₀ ∉ T ∧ y₀ ∉ T := fun T hT =>
            ⟨fun hx => hKx (hmem_x_eq T (hact_η ▸ hT) hx ▸ (hact_η ▸ hT)),
             fun hy => hKy (hmem_y_eq T (hact_η ▸ hT) hy ▸ (hact_η ▸ hT))⟩
          have hY'_eq : activeTrees Y' L' p ζ = (activeTrees Y LY p η).image (projYSet x₀ y₀) := by
            ext T'; simp only [Finset.mem_image]; constructor
            · intro hT'
              rcases hm.2.1 T' hT' with rfl | ⟨T, hT, _, _, rfl⟩
              · exact (hKn_not hT').elim
              · exact ⟨T, hT, rfl⟩
            · rintro ⟨T, hT, rfl⟩; exact hm.2.2 T hT (hav T hT).1 (hav T hT).2
          have hinj : Set.InjOn (projYSet x₀ y₀) (activeTrees Y LY p η : Set (Finset VY)) := by
            intro T₁ hT₁ T₂ hT₂ hpeq
            have h1 := hav T₁ hT₁; have h2 := hav T₂ hT₂
            ext u; by_cases hu : u = x₀ ∨ u = y₀
            · rcases hu with rfl | rfl <;> simp [h1.1, h1.2, h2.1, h2.2]
            · have := congr_arg (some ⟨u, not_or.mp hu⟩ ∈ ·) hpeq
              simpa only [projYSet_mem_some, eq_iff_iff] using this
          let e : {T // T ∈ activeTrees Y LY p η} ≃ {T' // T' ∈ activeTrees Y' L' p ζ} :=
            Equiv.ofBijective (fun T => ⟨projYSet x₀ y₀ T.1, hY'_eq ▸ Finset.mem_image_of_mem _ T.2⟩)
              ⟨fun a b h => Subtype.ext (hinj a.2 b.2 (congr_arg Subtype.val h)),
               fun T' => by
                 have hmem : T'.1 ∈ (activeTrees Y LY p η).image (projYSet x₀ y₀) := hY'_eq ▸ T'.2
                 obtain ⟨T, hT, hTeq⟩ := Finset.mem_image.mp hmem
                 exact ⟨⟨T, hT⟩, Subtype.ext hTeq⟩⟩
          have hmass : (fun T : {T // T ∈ activeTrees Y LY p η} => treeMass wY T.1) =
              (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1) ∘ e := by
            ext T; exact (projYSet_treeMass_of_not_mem wY (hav T.1 T.2).1 (hav T.1 T.2).2).symm
          have hfunc : (fun b : {T // T ∈ activeTrees Y LY p η} → Bool => fY (cubeMap Y LY p η b)) =
              fun b => (fun b' => fY' (cubeMap Y' L' p ζ b')) (b ∘ e.symm) := by
            ext b; dsimp only [fY']; apply congr_arg fY; symm
            refine unmerge_cubeMap_eq Y LY x₀ y₀ hxy hnotadj p η heq (b ∘ e.symm) b
              (fun T hT hT' _ _ => ?_)
              (fun T hT hx => ((hav T hT).1 hx).elim)
              (fun T hT hy => ((hav T hT).2 hy).elim)
            have hTe : e ⟨T, hT⟩ = ⟨projYSet x₀ y₀ T, hT'⟩ := Subtype.ext rfl
            change b ⟨T, hT⟩ = b (e.symm ⟨projYSet x₀ y₀ T, hT'⟩)
            rw [← hTe, e.symm_apply_apply]
          have hop : pairOp Y' L' w'M p fY' ζ = pairOp Y LY wY p fY η := by
            unfold pairOp; symm; rw [hmass, hfunc]
            have hreind := BooleanCube.cubeOp_reindex e
              (fun T' : {T' // T' ∈ activeTrees Y' L' p ζ} => treeMass w'M T'.1)
              (fun b' => fY' (cubeMap Y' L' p ζ b')) (fun _ => false)
            rw [hreind]; rfl
          rw [hop, sub_self, sq]; ring
        · ring
      have hU'0 : ∑ η ∈ O.1, U' η = 0 := by
        apply Finset.sum_eq_zero; intro η hη
        dsimp only [U']
        by_cases heq : η.val x₀ = η.val y₀
        · rw [dif_pos heq]
          have hrel : CubeRel Y LY p η₀ η := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
          have hact_η : activeTrees Y LY p η = activeTrees Y LY p η₀ := activeTrees_eq_of_cubeRel Y LY hrel
          have hcx := compOf_eq_of_cubeRel Y LY hrel x₀
          have hcy := compOf_eq_of_cubeRel Y LY hrel y₀
          have hxp : p.mem (η.val x₀) := by
            obtain ⟨S, _, rfl⟩ := hrel
            by_cases h : ∃ T ∈ S, x₀ ∈ T
            · simp only [flipTrees, h, ↓reduceIte]; exact (p.mem_swap_iff _).mpr hboth.1
            · simp only [flipTrees, h, ↓reduceIte]; exact hboth.1
          let ζ := mergeColoringEquiv Y LY x₀ y₀ hnotadj ⟨η, heq⟩
          have hm := (merge_comp_and_activeTrees Y LY x₀ y₀ hxy hnotadj p η heq).2.2 hxp
          have hKn_not : compOf Y' L' p ζ none ∉ activeTrees Y' L' p ζ := by
            rw [hm.1, hact_η, hcx, hcy]; rintro ⟨_, h1, _⟩; exact hKx h1
          have hnum0 : ∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
              (if none ∈ T'.1 then (2 : ℝ) else 0) *
                BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T' = 0 := by
            apply Finset.sum_eq_zero; intro T' _
            have hnn : none ∉ T'.1 := by
              intro hmem
              rcases hm.2.1 T'.1 T'.2 with hEq | ⟨T, _, hxT, hyT, hEq⟩
              · exact hKn_not (hEq ▸ T'.2)
              · rw [hEq, projYSet_mem_none] at hmem
                rcases hmem with h | h
                · exact hxT h
                · exact hyT h
            simp [hnn]
          rw [hnum0, zero_div]
        · rw [dif_neg heq]
      rw [hdp0, hU'0, mul_zero, add_zero]
      apply Finset.sum_nonneg; intro T _
      exact mul_nonneg (by split_ifs <;> norm_num) (cubeCurrent_nonneg _ _ _)

end MergeCubeBound

/-! ### 2. Degree 2 with two distinct non-adjacent neighbors (`case_deg_two_nonadj`) -/

section DegTwoNonAdj

variable {V : Type} [Fintype V] [DecidableEq V]

lemma case_deg_two_nonadj (H : MultiGraph V) (L : V → Finset (Fin 3))
    (hno2 : ∀ u, (L u).card ≠ 2)
    (w w' : V → ℝ) (v : V) (hv_full : L v = Finset.univ) (hw'v : w' v = 0)
    (hw'pos : ∀ u : {i : V // i ≠ v}, 0 < w' u.1)
    (hw'li : LinearIndependent ℚ (fun u : {i : V // i ≠ v} => w' u.1))
    (hdeg2 : H.deg v = 2) (x₀ y₀ : {i : V // i ≠ v}) (hxy : x₀ ≠ y₀)
    (hx₀_edge : H.edgeMult v x₀.1 = 1) (hy₀_edge : H.edgeMult v y₀.1 = 1)
    (hother : ∀ u : {i : V // i ≠ v}, u ≠ x₀ → u ≠ y₀ → H.edgeMult v u.1 = 0)
    (hnotadj : ¬ (delGraph H v).adj x₀ y₀)
    (f f₀ : ListColoring H L → ℝ)
    (hf₀_fiber : ∀ x₁ x₂ : ListColoring H L,
      restrictColoring H L v x₁ = restrictColoring H L v x₂ → f₀ x₁ = f₀ x₂)
    (hfibers :
      (∀ η : ListColoring (delGraph H v) (delList L v),
        ∑ c : {c // c ∈ availColors H L v η},
          (forestOp H L w f (extendColoring H L v η c.1 c.2) -
            forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) = 0) ∧
      phi H L w f ≤
        phiPos H L w' v f₀ +
          ∑ η : ListColoring (delGraph H v) (delList L v),
            (2 * (spare H L v : ℝ) / ((availColors H L v η).card : ℝ)) *
              ∑ c : {c // c ∈ availColors H L v η},
                (forestOp H L w f (extendColoring H L v η c.1 c.2) -
                  forestOpPos H L w' v f₀ (extendColoring H L v η c.1 c.2)) ^ 2)
    (hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
      phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
        2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2)
    (hIH_Y' : ∀ fY' : ListColoring (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀) → ℝ,
      phi (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀)
        (mergeWeight (fun u => w' u.1) x₀ y₀) fY' ≤
        2 * ∑ ζ, forestOp (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀)
          (mergeWeight (fun u => w' u.1) x₀ y₀) fY' ζ ^ 2) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  let Y := delGraph H v
  let LY := delList L v
  let wY : {i : V // i ≠ v} → ℝ := fun u => w' u.1
  let Y' := mergeGraph Y x₀ y₀
  let L' := mergeList LY x₀ y₀
  let w'M := mergeWeight wY x₀ y₀
  let eM := mergeColoringEquiv Y LY x₀ y₀ hnotadj
  have hσ1 : spare H L v = 1 := by unfold spare; rw [hv_full, hdeg2]; simp
  have havail_eq : ∀ η : ListColoring Y LY,
      availColors H L v η = (Finset.univ.erase (η.val x₀)).erase (η.val y₀) := by
    intro η; ext c
    simp only [availColors, hv_full, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_erase, and_true]
    constructor
    · intro h; exact ⟨h y₀ (by unfold MultiGraph.adj; omega), h x₀ (by unfold MultiGraph.adj; omega)⟩
    · rintro ⟨hcy, hcx⟩ u hadj
      by_cases hux : u = x₀
      · subst hux; exact hcx
      · by_cases huy : u = y₀
        · subst huy; exact hcy
        · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega
  have havail_eq_on : ∀ η : ListColoring Y LY, η.val x₀ = η.val y₀ →
      availColors H L v η = Finset.univ.erase (η.val x₀) := by
    intro η heq; rw [havail_eq η, ← heq]; ext c; simp
  have havail_eq_off : ∀ η : ListColoring Y LY, (hne : η.val x₀ ≠ η.val y₀) →
      availColors H L v η = {thirdColor (pairOfNe hne)} := by
    intro η hne; rw [havail_eq η]; ext c
    simp only [Finset.mem_erase, Finset.mem_univ, and_true, Finset.mem_singleton]
    constructor
    · rintro ⟨hcy, hcx⟩
      apply eq_thirdColor_of_not_mem (pairOfNe hne)
      intro hm; unfold pairOfNe ColorPair.mem at hm; split_ifs at hm <;> tauto
    · rintro rfl; constructor
      · intro heq; have hp := pairOfNe_mem_right hne; generalize pairOfNe hne = q at hp heq
        exact thirdColor_not_mem q (heq.symm ▸ hp)
      · intro heq; have hp := pairOfNe_mem_left hne; generalize pairOfNe hne = q at hp heq
        exact thirdColor_not_mem q (heq.symm ▸ hp)
  have havail_ne : ∀ η : ListColoring Y LY, (availColors H L v η).Nonempty := by
    intro η; by_cases heq : η.val x₀ = η.val y₀
    · rw [← Finset.card_pos, havail_eq_on η heq, Finset.card_erase_of_mem (Finset.mem_univ _)]; simp
    · rw [havail_eq_off η heq]; exact Finset.singleton_nonempty _
  let fY : ListColoring Y LY → ℝ := fun η =>
    f₀ (extendColoring H L v η (havail_ne η).choose (havail_ne η).choose_spec)
  have hf₀_eq : ∀ x : ListColoring H L, f₀ x = fY (restrictColoring H L v x) := fun x =>
    hf₀_fiber _ _ (by simp)
  let fY' : ListColoring Y' L' → ℝ := fun ζ => fY (eM.symm ζ).1
  let inY' : ListColoring Y LY → Prop := fun η => η.val x₀ = η.val y₀
  let gY' : ListColoring Y LY → ℝ := fun η =>
    if h : η.val x₀ = η.val y₀ then forestOp Y' L' w'M fY' (eM ⟨η, h⟩) else 0
  let dp : ColorPair 3 → ListColoring Y LY → ℝ := fun p η =>
    if h : η.val x₀ = η.val y₀ then
      pairOp Y' L' w'M p fY' (eM ⟨η, h⟩) - pairOp Y LY wY p fY η
    else 0
  let phiY' : ℝ := phi Y' L' w'M fY'
  have hspare_val : ∀ T : Finset {i : V // i ≠ v},
      treeSpare H L (valFinsetEmb v T) =
        treeSpare Y LY T - (if x₀ ∈ T then 1 else 0) - (if y₀ ∈ T then 1 else 0) := by
    intro T; unfold treeSpare valFinsetEmb
    simp only [Function.Embedding.coeFn_mk, Finset.sum_map]
    have hpt : ∀ u ∈ T, spare H L u.1 =
        spare Y LY u - (if u = x₀ then 1 else 0) - (if u = y₀ then 1 else 0) := by
      intro u _; rw [spare_del_eq H L v u]
      by_cases hux : u = x₀
      · subst hux; simp [hxy, hx₀_edge]; rfl
      · by_cases huy : u = y₀
        · subst huy; simp [hux, hy₀_edge]; rfl
        · simp [hux, huy, hother u hux huy]; rfl
    rw [Finset.sum_congr rfl hpt, Finset.sum_sub_distrib, Finset.sum_sub_distrib,
      Finset.sum_boole, Finset.sum_boole]
    have hfx : (T.filter (· = x₀)).card = if x₀ ∈ T then 1 else 0 := by
      by_cases h : x₀ ∈ T <;> simp [h, Finset.filter_eq']
    have hfy : (T.filter (· = y₀)).card = if y₀ ∈ T then 1 else 0 := by
      by_cases h : y₀ ∈ T <;> simp [h, Finset.filter_eq']
    rw [hfx, hfy]; split_ifs <;> simp
  -- Per-pair action formula on `extendColoring H L v η c hc`:
  have hpairOp_val : ∀ (p : ColorPair 3) (η : ListColoring Y LY) (c : Fin 3) (hc : c ∈ availColors H L v η),
      pairOpPos H L w' v p f₀ (extendColoring H L v η c hc) =
        if h : η.val x₀ = η.val y₀ ∧ p.mem (η.val x₀) ∧ p.mem c then
          pairOp Y' L' w'M p fY' (eM ⟨η, h.1⟩)
        else pairOp Y LY wY p fY η := by
    intro p η c hc
    by_cases hpc : p.mem c
    · by_cases heq : η.val x₀ = η.val y₀
      · by_cases hxp : p.mem (η.val x₀)
        · rw [dif_pos ⟨heq, hxp, hpc⟩]
          exact (v_two_neighbors_in_pair H L w' v hv_full hw'v hno2 p f₀ fY hf₀_eq η c hc hpc
            x₀ y₀ hxy hx₀_edge hy₀_edge hother hnotadj heq hxp).2.1
        · simp only [hxp, false_and, and_false, ↓reduceDIte]
          exact (v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c hc hpc (fun u hadj => by
            by_cases hux : u = x₀
            · subst hux; exact hxp
            · by_cases huy : u = y₀
              · subst huy; exact heq ▸ hxp
              · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)).2.1
      · simp only [heq, false_and, ↓reduceDIte]
        have hceq : c = thirdColor (pairOfNe heq) := Finset.mem_singleton.mp (havail_eq_off η heq ▸ hc)
        have hnotboth : ¬ (p.mem (η.val x₀) ∧ p.mem (η.val y₀)) := by
          rintro ⟨hx, hy⟩; rw [eq_pairOfNe_of_mem heq hx hy, hceq] at hpc; exact thirdColor_not_mem _ hpc
        have hor : p.mem (η.val x₀) ∨ p.mem (η.val y₀) := by
          by_contra h; push Not at h
          exact heq ((eq_thirdColor_of_not_mem p h.1).trans (eq_thirdColor_of_not_mem p h.2).symm)
        rcases hor with hxp | hyp
        · have hy_not : ¬ p.mem (η.val y₀) := fun hy => hnotboth ⟨hxp, hy⟩
          exact (v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c hc hpc x₀ hx₀_edge hxp
            (fun u hux hadj hpu => by
              by_cases huy : u = y₀
              · subst huy; exact hy_not hpu
              · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)).2.1
        · have hx_not : ¬ p.mem (η.val x₀) := fun hx => hnotboth ⟨hx, hyp⟩
          exact (v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c hc hpc y₀ hy₀_edge hyp
            (fun u huy hadj hpu => by
              by_cases hux : u = x₀
              · subst hux; exact hx_not hpu
              · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)).2.1
    · simp only [hpc, and_false, ↓reduceDIte]
      exact (v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hpc).2.1
  refine combine_fibers_with_Y' H L w w' v f f₀ hσ1 hfibers fY inY' gY' dp phiY' ?_ ?_ ?_ (hIH_Y fY) ?_
  · -- Off `inY'` (`η.val x₀ ≠ η.val y₀`)
    intro η hne
    refine ⟨by rw [havail_eq_off η hne]; simp, fun c hc => ?_⟩
    unfold forestOpPos forestOp
    apply Finset.sum_congr rfl; intro p _
    rw [hpairOp_val p η c hc, dif_neg (fun h => hne h.1)]
  · -- On `inY'` (`η.val x₀ = η.val y₀`)
    intro η heq
    refine ⟨η.val x₀, havail_eq_on η heq, ?_, ?_, ?_⟩
    · intro p hnotp
      dsimp only [dp]; rw [dif_pos heq]
      rw [(merge_match_outside Y LY wY x₀ y₀ hxy hnotadj p fY η heq hnotp).2.1, sub_self]
    · dsimp only [gY', dp]; rw [dif_pos heq]; unfold forestOp
      have : ∑ p : ColorPair 3, (if h : η.val x₀ = η.val y₀ then pairOp Y' L' w'M p fY' (eM ⟨η, h⟩) - pairOp Y LY wY p fY η else 0) =
          ∑ p : ColorPair 3, (pairOp Y' L' w'M p fY' (eM ⟨η, heq⟩) - pairOp Y LY wY p fY η) :=
        Finset.sum_congr rfl fun p _ => by rw [dif_pos heq]
      rw [this, Finset.sum_sub_distrib]; ring
    · intro c hc hne
      unfold forestOpPos forestOp
      have hsum_dp : ∑ p : ColorPair 3, (if p = pairOfNe hne then dp p η else 0) = dp (pairOfNe hne) η := by simp
      rw [← hsum_dp, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro p _
      rw [hpairOp_val p η c hc]
      by_cases hp : p = pairOfNe hne
      · subst hp
        have hcond : η.val x₀ = η.val y₀ ∧ (pairOfNe hne).mem (η.val x₀) ∧ (pairOfNe hne).mem c :=
          ⟨heq, pairOfNe_mem_left hne, pairOfNe_mem_right hne⟩
        rw [dif_pos hcond]; dsimp only [dp]; rw [dif_pos heq]; simp only [↓reduceIte]; ring
      · have hnotcond : ¬ (η.val x₀ = η.val y₀ ∧ p.mem (η.val x₀) ∧ p.mem c) := by
          rintro ⟨_, h1, h2⟩; exact hp (eq_pairOfNe_of_mem hne h1 h2)
        rw [dif_neg hnotcond, if_neg hp, add_zero]
  · -- Eq. (5.5): `phiPos + 2 * ∑ p, ∑ η, (if inY' η then dp p η ^ 2 else 0) ≤ phi Y + phiY'`!
    have hphiY'_rewrite : phiY' = ∑ p : ColorPair 3, ∑ η : ListColoring Y LY,
        if h : η.val x₀ = η.val y₀ then
          let ζ := eM ⟨η, h⟩
          (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
            (treeSpare Y' L' T'.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
            ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card)
        else 0 := by
      dsimp only [phiY']; unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
      apply Finset.sum_congr rfl; intro p _
      have h1 : ∑ ζ : ListColoring Y' L',
          (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
            (treeSpare Y' L' T'.1 : ℝ) *
              BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
            ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card) =
          ∑ η : {η : ListColoring Y LY // η.val x₀ = η.val y₀},
            (∑ T' : {T' // T' ∈ activeTrees Y' L' p (eM η)},
              (treeSpare Y' L' T'.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p (eM η) b)) T') /
              ((2 : ℝ) ^ (activeTrees Y' L' p (eM η)).card) :=
        (Fintype.sum_equiv eM _ _ (fun _ => rfl)).symm
      rw [h1]
      exact sum_subtype_eq_sum_dite (fun η : ListColoring Y LY => η.val x₀ = η.val y₀) _
    unfold phiPos phi pairPhiPos pairPhi pairWeightedSum cubeWeightedCurrent
    rw [hphiY'_rewrite, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_le_sum; intro p _
    rw [sum_over_fibers H L v]
    let termPos : ListColoring Y LY → ℝ := fun η =>
      ∑ c : {c // c ∈ availColors H L v η},
        (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
          (treeSpare H L T'.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
              (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
          ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card)
    let termY : ListColoring Y LY → ℝ := fun η =>
      (∑ T : {T // T ∈ activeTrees Y LY p η},
        (treeSpare Y LY T.1 : ℝ) *
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card)
    let termY' : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        let ζ := eM ⟨η, h⟩
        (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
          (treeSpare Y' L' T'.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
          ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card)
      else 0
    let U : ListColoring Y LY → ℝ := fun η =>
      (∑ T : {T // T ∈ activeTrees Y LY p η},
        ((if x₀ ∈ T.1 then (1 : ℝ) else 0) + (if y₀ ∈ T.1 then (1 : ℝ) else 0)) *
          BooleanCube.cubeCurrent (fun T => treeMass wY T.1) (fun b => fY (cubeMap Y LY p η b)) T) /
        ((2 : ℝ) ^ (activeTrees Y LY p η).card)
    let U' : ListColoring Y LY → ℝ := fun η =>
      if h : η.val x₀ = η.val y₀ then
        let ζ := eM ⟨η, h⟩
        (∑ T' : {T' // T' ∈ activeTrees Y' L' p ζ},
          (if none ∈ T'.1 then (2 : ℝ) else 0) *
            BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1) (fun b => fY' (cubeMap Y' L' p ζ b)) T') /
          ((2 : ℝ) ^ (activeTrees Y' L' p ζ).card)
      else 0
    have hdp_sum : ∑ η : ListColoring Y LY, @ite ℝ (inY' η) (Classical.propDecidable _) (dp p η ^ 2) 0 =
        ∑ η : ListColoring Y LY, dp p η ^ 2 := by
      apply Finset.sum_congr rfl; intro η _
      by_cases h : inY' η
      · rw [if_pos h]
      · rw [if_neg h]; dsimp only [dp]; rw [dif_neg h]; ring
    rw [hdp_sum]
    suffices hgoal : ∑ η, termPos η + 2 * ∑ η, dp p η ^ 2 ≤ ∑ η, termY η + ∑ η, termY' η by
      exact hgoal
    rw [sum_eq_sum_cubes Y LY p termPos, sum_eq_sum_cubes Y LY p (fun η => dp p η ^ 2),
      sum_eq_sum_cubes Y LY p termY, sum_eq_sum_cubes Y LY p termY',
      Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib,
      ← Finset.sum_attach (cubes Y LY p), ← Finset.sum_attach (cubes Y LY p)]
    apply Finset.sum_le_sum; intro O _
    let η₀ := modeRep Y LY p O
    have hO_eq : O.1 = cubeOf Y LY p η₀ := cube_eq_modeRep Y LY p O
    have hmem_inv : ∀ η ∈ O.1, (p.mem (η.val x₀) ↔ p.mem (η₀.val x₀)) ∧ (p.mem (η.val y₀) ↔ p.mem (η₀.val y₀)) := by
      intro η hη
      obtain ⟨S, _, rfl⟩ := (Finset.mem_filter.mp (hO_eq ▸ hη)).2
      constructor
      · by_cases h : ∃ T ∈ S, x₀ ∈ T
        · simp only [flipTrees, h, ↓reduceIte]; exact p.mem_swap_iff _
        · simp only [flipTrees, h, ↓reduceIte]
      · by_cases h : ∃ T ∈ S, y₀ ∈ T
        · simp only [flipTrees, h, ↓reduceIte]; exact p.mem_swap_iff _
        · simp only [flipTrees, h, ↓reduceIte]
    by_cases hboth : p.mem (η₀.val x₀) ∧ p.mem (η₀.val y₀)
    · -- Both `x₀, y₀` are in `p` throughout `O`!
      have hper_η : ∀ η ∈ O.1, termPos η = termY η - U η + termY' η + U' η := by
        intro η hη
        have hxp : p.mem (η.val x₀) := (hmem_inv η hη).1.mpr hboth.1
        have hyp : p.mem (η.val y₀) := (hmem_inv η hη).2.mpr hboth.2
        have hout_eq : ∀ (c : Fin 3) (hc : c ∈ availColors H L v η), ¬ p.mem c →
            (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c hc)},
              (treeSpare H L T'.1 : ℝ) *
                BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                  (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c hc) b)) T') /
              ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c hc)).card) =
            termY η - U η := by
          intro c hc hnotp
          have hout := v_outside_pair H L w' v p f₀ fY hf₀_eq η c hc hnotp
          rw [hout.2.2, hout.1, Finset.card_map]
          dsimp only [termY, U]; rw [← sub_div, ← Finset.sum_sub_distrib]
          congr 1; apply Finset.sum_congr rfl; intro T _
          rw [hspare_val T.1]; split_ifs <;> push_cast <;> ring
        by_cases heq : η.val x₀ = η.val y₀
        · -- `availColors = {c_out, c_in}`!
          let c_out := thirdColor p
          let c_in := p.swap (η.val x₀)
          have hcout_ne : c_out ≠ η.val x₀ := fun h => thirdColor_not_mem p (by change thirdColor p = η.val x₀ at h; rwa [h])
          have hcin_ne : c_in ≠ η.val x₀ := p.swap_ne_self hxp
          have hcout_mem : c_out ∈ availColors H L v η := by
            rw [havail_eq_on η heq]; exact Finset.mem_erase.mpr ⟨hcout_ne, Finset.mem_univ _⟩
          have hcin_mem : c_in ∈ availColors H L v η := by
            rw [havail_eq_on η heq]; exact Finset.mem_erase.mpr ⟨hcin_ne, Finset.mem_univ _⟩
          have hne_oi : (⟨c_out, hcout_mem⟩ : {c // c ∈ availColors H L v η}) ≠ ⟨c_in, hcin_mem⟩ := by
            intro h
            have hv : thirdColor p = p.swap (η.val x₀) := congr_arg Subtype.val h
            exact thirdColor_not_mem p (by rw [hv]; exact (p.mem_swap_iff _).mpr hxp)
          have huniv2 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) =
              {⟨c_out, hcout_mem⟩, ⟨c_in, hcin_mem⟩} := by
            ext c; simp only [Finset.mem_univ, Finset.mem_insert, Finset.mem_singleton, true_iff]
            have hc2 : c.1 ∈ Finset.univ.erase (η.val x₀) := by rw [← havail_eq_on η heq]; exact c.2
            have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp hc2).1
            by_cases hpc : p.mem c.1
            · right; apply Subtype.ext
              rcases hxp with h1 | h2 <;> rcases hpc with h3 | h4
              · exact (hcne (h3.trans h1.symm)).elim
              · change c.1 = p.swap (η.val x₀); rw [h4, h1, p.swap_fst]
              · change c.1 = p.swap (η.val x₀); rw [h3, h2, p.swap_snd]
              · exact (hcne (h4.trans h2.symm)).elim
            · left; exact Subtype.ext (eq_thirdColor_of_not_mem p hpc)
          dsimp only [termPos]; rw [huniv2, Finset.sum_pair hne_oi,
            hout_eq c_out hcout_mem (thirdColor_not_mem p)]
          have hin := v_two_neighbors_in_pair H L w' v hv_full hw'v hno2 p f₀ fY hf₀_eq η c_in hcin_mem
            ((p.mem_swap_iff _).mpr hxp) x₀ y₀ hxy hx₀_edge hy₀_edge hother hnotadj heq hxp
          rw [hin.2.2, hin.1, Finset.card_map]
          dsimp only [termY', U']; rw [dif_pos heq, dif_pos heq]
          have hsplit : (∑ T' : {T' // T' ∈ activeTrees Y' L' p (eM ⟨η, heq⟩)},
                ((treeSpare Y' L' T'.1 : ℝ) + if none ∈ T'.1 then 2 else 0) *
                  BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
                    (fun b => fY' (cubeMap Y' L' p (eM ⟨η, heq⟩) b)) T') =
              (∑ T' : {T' // T' ∈ activeTrees Y' L' p (eM ⟨η, heq⟩)},
                (treeSpare Y' L' T'.1 : ℝ) *
                  BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
                    (fun b => fY' (cubeMap Y' L' p (eM ⟨η, heq⟩) b)) T') +
              (∑ T' : {T' // T' ∈ activeTrees Y' L' p (eM ⟨η, heq⟩)},
                (if none ∈ T'.1 then (2 : ℝ) else 0) *
                  BooleanCube.cubeCurrent (fun T' => treeMass w'M T'.1)
                    (fun b => fY' (cubeMap Y' L' p (eM ⟨η, heq⟩) b)) T') := by
            rw [← Finset.sum_add_distrib]; apply Finset.sum_congr rfl; intro T' _; ring
          rw [hsplit, add_div]; ring
        · -- `η.val x₀ ≠ η.val y₀`: `availColors = {thirdColor p}`!
          have hpeq : p = pairOfNe heq := eq_pairOfNe_of_mem heq hxp hyp
          have hcout_mem : thirdColor p ∈ availColors H L v η := by
            rw [havail_eq_off η heq, hpeq]; exact Finset.mem_singleton_self _
          have huniv1 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) = {⟨thirdColor p, hcout_mem⟩} := by
            ext c; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
            have hc2 : c.1 ∈ ({thirdColor p} : Finset (Fin 3)) := by
              rw [hpeq, ← havail_eq_off η heq]; exact c.2
            exact Subtype.ext (Finset.mem_singleton.mp hc2)
          dsimp only [termPos, termY', U']; rw [huniv1, Finset.sum_singleton,
            hout_eq (thirdColor p) hcout_mem (thirdColor_not_mem p), dif_neg heq, dif_neg heq]; ring
      rw [Finset.sum_congr rfl hper_η]
      simp_rw [Finset.sum_add_distrib, Finset.sum_sub_distrib]
      have hbound := merge_cube_restriction_bound Y LY wY hw'pos hw'li x₀ y₀ hxy hnotadj p fY O hboth
      linarith
    · -- At least one of `x₀, y₀` is outside `p` throughout `O`: exact equality per `η ∈ O`!
      have hper_η : ∀ η ∈ O.1, termPos η + 2 * dp p η ^ 2 = termY η + termY' η := by
        intro η hη
        have hnotboth : ¬ (p.mem (η.val x₀) ∧ p.mem (η.val y₀)) := fun ⟨h1, h2⟩ =>
          hboth ⟨(hmem_inv η hη).1.mp h1, (hmem_inv η hη).2.mp h2⟩
        by_cases heq : η.val x₀ = η.val y₀
        · -- `m = 0`: `η.val x₀ = η.val y₀ = thirdColor p`!
          have hnotp : ¬ p.mem (η.val x₀) := fun h => hnotboth ⟨h, heq ▸ h⟩
          have hm_out := merge_match_outside Y LY wY x₀ y₀ hxy hnotadj p fY η heq hnotp
          have hdp0 : dp p η = 0 := by dsimp only [dp]; rw [dif_pos heq, hm_out.2.1, sub_self]
          have hY'_eq : termY' η = termY η := by
            dsimp only [termY', termY]; rw [dif_pos heq, hm_out.1]
            unfold cubeWeightedCurrent at hm_out; rw [hm_out.2.2]
          have hconst : ∀ c : {c // c ∈ availColors H L v η},
              (∑ T' : {T' // T' ∈ posActiveTrees H L v p (extendColoring H L v η c.1 c.2)},
                (treeSpare H L T'.1 : ℝ) *
                  BooleanCube.cubeCurrent (fun T' => treeMass w' T'.1)
                    (fun b => f₀ (posCubeMap H L v p (extendColoring H L v η c.1 c.2) b)) T') /
                ((2 : ℝ) ^ (posActiveTrees H L v p (extendColoring H L v η c.1 c.2)).card) = termY η := by
            intro c
            have hc2 : c.1 ∈ Finset.univ.erase (η.val x₀) := by rw [← havail_eq_on η heq]; exact c.2
            have hcne : c.1 ≠ η.val x₀ := (Finset.mem_erase.mp hc2).1
            have hpc : p.mem c.1 := mem_pair_of_ne_third p (by rwa [← eq_thirdColor_of_not_mem p hnotp])
            have hiso := v_isolated_in_pair H L w' v hv_full p f₀ fY hf₀_eq η c.1 c.2 hpc (fun u hadj => by
              by_cases hux : u = x₀
              · subst hux; exact hnotp
              · by_cases huy : u = y₀
                · subst huy; exact heq ▸ hnotp
                · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)
            rw [hiso.2.2, hiso.1, Finset.card_map]
            dsimp only [termY]; congr 1; apply Finset.sum_congr rfl; intro T _
            have hnx : x₀ ∉ T.1 := fun hx => hnotp (activeTrees_mem_pair Y LY T.2 hx)
            have hny : y₀ ∉ T.1 := fun hy => hnotp (heq ▸ activeTrees_mem_pair Y LY T.2 hy)
            rw [hspare_val T.1]; simp only [hnx, hny, ↓reduceIte, sub_zero]; rfl
          have hcard2 : (availColors H L v η).card = 2 := by
            rw [havail_eq_on η heq, Finset.card_erase_of_mem (Finset.mem_univ _)]; simp
          dsimp only [termPos]
          simp_rw [hconst, Finset.sum_const, Finset.card_univ, Fintype.card_coe, hcard2, nsmul_eq_mul,
            hdp0, hY'_eq]
          norm_num; ring
        · -- `m = 1`: `η.val x₀ ≠ η.val y₀`, exactly one is in `p`, `c ∈ p` (`v_leaf_in_pair`)!
          have hdp0 : dp p η = 0 := by dsimp only [dp]; rw [dif_neg heq]
          have hY'0 : termY' η = 0 := by dsimp only [termY']; rw [dif_neg heq]
          let c₀ := thirdColor (pairOfNe heq)
          have hc₀_mem : c₀ ∈ availColors H L v η := by rw [havail_eq_off η heq]; exact Finset.mem_singleton_self _
          have huniv1 : (Finset.univ : Finset {c // c ∈ availColors H L v η}) = {⟨c₀, hc₀_mem⟩} := by
            ext c; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
            exact Subtype.ext (Finset.mem_singleton.mp (havail_eq_off η heq ▸ c.2))
          have hor : p.mem (η.val x₀) ∨ p.mem (η.val y₀) := by
            by_contra h; push Not at h
            exact heq ((eq_thirdColor_of_not_mem p h.1).trans (eq_thirdColor_of_not_mem p h.2).symm)
          have hpc : p.mem c₀ := by
            by_contra hnc
            have h3 : c₀ = thirdColor p := eq_thirdColor_of_not_mem p hnc
            have hpeq : p = pairOfNe heq := by
              -- Both `p` and `pairOfNe heq` omit `c₀`, so they are equal!
              have h1 : p.mem (η.val x₀) := by
                apply mem_pair_of_ne_third p; rw [← h3]
                intro h; have hp := pairOfNe_mem_left heq
                change η.val x₀ = thirdColor (pairOfNe heq) at h
                generalize pairOfNe heq = q at hp h
                exact thirdColor_not_mem q (h ▸ hp)
              have h2 : p.mem (η.val y₀) := by
                apply mem_pair_of_ne_third p; rw [← h3]
                intro h; have hp := pairOfNe_mem_right heq
                change η.val y₀ = thirdColor (pairOfNe heq) at h
                generalize pairOfNe heq = q at hp h
                exact thirdColor_not_mem q (h ▸ hp)
              exact eq_pairOfNe_of_mem heq h1 h2
            exact hnotboth ⟨hpeq ▸ pairOfNe_mem_left heq, hpeq ▸ pairOfNe_mem_right heq⟩
          dsimp only [termPos]; rw [huniv1, Finset.sum_singleton, hdp0, hY'0]
          rcases hor with hxp | hyp
          · have hy_not : ¬ p.mem (η.val y₀) := fun hy => hnotboth ⟨hxp, hy⟩
            have hleaf := v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c₀ hc₀_mem hpc x₀ hx₀_edge hxp
              (fun u hux hadj hpu => by
                by_cases huy : u = y₀
                · subst huy; exact hy_not hpu
                · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)
            rw [hleaf.2.2, hleaf.1, Finset.card_map]; simp only [sq, mul_zero, add_zero]
            dsimp only [termY]; congr 1; apply Finset.sum_congr rfl; intro T _
            have hny : y₀ ∉ T.1 := fun hy => hy_not (activeTrees_mem_pair Y LY T.2 hy)
            have hsp : treeSpare H L (leafEmb v x₀ T.1) = treeSpare Y LY T.1 := by
              rw [leafEmb_apply]; by_cases hxT : x₀ ∈ T.1
              · simp only [hxT, ↓reduceIte]
                have hv_not : v ∉ valFinsetEmb v T.1 := fun hm => by
                  obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hm; exact b.2 hb
                unfold treeSpare; rw [Finset.sum_insert hv_not]
                have h1 : treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1 - 1 := by
                  rw [hspare_val T.1]; simp [hxT, hny]
                change spare H L v + treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1
                rw [hσ1, h1]; omega
              · simp only [hxT, ↓reduceIte]; rw [hspare_val T.1]; simp [hxT, hny]
            rw [hsp]
          · have hx_not : ¬ p.mem (η.val x₀) := fun hx => hnotboth ⟨hx, hyp⟩
            have hleaf := v_leaf_in_pair H L w' v hv_full hw'v p f₀ fY hf₀_eq η c₀ hc₀_mem hpc y₀ hy₀_edge hyp
              (fun u huy hadj hpu => by
                by_cases hux : u = x₀
                · subst hux; exact hx_not hpu
                · unfold MultiGraph.adj at hadj; rw [hother u hux huy] at hadj; omega)
            rw [hleaf.2.2, hleaf.1, Finset.card_map]; simp only [sq, mul_zero, add_zero]
            dsimp only [termY]; congr 1; apply Finset.sum_congr rfl; intro T _
            have hnx : x₀ ∉ T.1 := fun hx => hx_not (activeTrees_mem_pair Y LY T.2 hx)
            have hsp : treeSpare H L (leafEmb v y₀ T.1) = treeSpare Y LY T.1 := by
              rw [leafEmb_apply]; by_cases hyT : y₀ ∈ T.1
              · simp only [hyT, ↓reduceIte]
                have hv_not : v ∉ valFinsetEmb v T.1 := fun hm => by
                  obtain ⟨b, _, hb⟩ := Finset.mem_map.mp hm; exact b.2 hb
                unfold treeSpare; rw [Finset.sum_insert hv_not]
                have h1 : treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1 - 1 := by
                  rw [hspare_val T.1]; simp [hnx, hyT]
                change spare H L v + treeSpare H L (valFinsetEmb v T.1) = treeSpare Y LY T.1
                rw [hσ1, h1]; omega
              · simp only [hyT, ↓reduceIte]; rw [hspare_val T.1]; simp [hnx, hyT]
            rw [hsp]
      apply le_of_eq
      rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl hper_η
  · -- IH on `Y'`:
    dsimp only [phiY']
    refine (hIH_Y' fY').trans (le_of_eq ?_)
    apply congr_arg (2 * ·)
    have h1 : ∑ ζ : ListColoring Y' L', forestOp Y' L' w'M fY' ζ ^ 2 =
        ∑ η : {η : ListColoring Y LY // η.val x₀ = η.val y₀}, forestOp Y' L' w'M fY' (eM η) ^ 2 :=
      (Fintype.sum_equiv eM _ _ (fun _ => rfl)).symm
    rw [h1]
    rw [sum_subtype_eq_sum_dite (fun η : ListColoring Y LY => η.val x₀ = η.val y₀)
      (fun η => forestOp Y' L' w'M fY' (eM η) ^ 2)]
    apply Finset.sum_congr rfl; intro η _
    dsimp only [inY', gY']
    by_cases h : η.val x₀ = η.val y₀
    · rw [dif_pos h, if_pos h, dif_pos h]
    · rw [dif_neg h, if_neg h]

end DegTwoNonAdj

/-! ### 3. Main inductions: `signed_forest_curvature_three_no2` and `signed_forest_curvature_three` -/

/-- Lemma 5.1 for 3 colors when no list has size 2, proved by induction on the number of full lists. -/
theorem signed_forest_curvature_three_no2 :
    ∀ (n : ℕ) {V : Type} [Fintype V] [DecidableEq V]
      (H : MultiGraph V) (L : V → Finset (Fin 3))
      (hno2 : ∀ u, (L u).card ≠ 2)
      (hn : (Finset.univ.filter fun u : V => (L u).card = 3).card ≤ n)
      (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
      (f : ListColoring H L → ℝ),
      phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  intro n
  induction n with
  | zero =>
    intro V _ _ H L hno2 hn w _ _ f
    have hno3 : ∀ u : V, (L u).card ≠ 3 := by
      intro u hu
      have hpos : 0 < (Finset.univ.filter fun u : V => (L u).card = 3).card :=
        Finset.card_pos.mpr ⟨u, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hu⟩⟩
      omega
    -- No active tree can exist (every vertex in an active tree has list size ≥ 2, hence 3)!
    have hphi0 : phi H L w f = 0 := by
      unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
      apply Finset.sum_eq_zero; intro p _
      apply Finset.sum_eq_zero; intro x _
      have hempty : activeTrees H L p x = ∅ := by
        rw [Finset.eq_empty_iff_forall_notMem]; intro T hT
        obtain ⟨u, huT⟩ := activeTrees_nonempty H L hT
        have hact := (Finset.mem_filter.mp hT).2.2 u huT
        have h2 : 2 ≤ (L u).card := by
          have hsub : ({p.1.1, p.1.2} : Finset (Fin 3)) ⊆ L u := by
            intro c hc; rcases Finset.mem_insert.mp hc with rfl | hc'
            · exact hact.1
            · exact Finset.mem_singleton.mp hc' ▸ hact.2
          have := Finset.card_le_card hsub; rwa [Finset.card_pair p.ne] at this
        have h3 : (L u).card ≤ 3 := by simpa using Finset.card_le_univ (L u)
        have := hno2 u; have := hno3 u; omega
      have hnum : ∑ T : {T // T ∈ activeTrees H L p x},
          (treeSpare H L T.1 : ℝ) *
            BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p x b)) T = 0 :=
        Finset.sum_eq_zero fun T _ => (Finset.notMem_empty T.1 (hempty ▸ T.2)).elim
      rw [hnum, zero_div]
    rw [hphi0]; exact mul_nonneg (by norm_num) (Finset.sum_nonneg fun _ _ => sq_nonneg _)
  | succ k ih =>
    intro V _ _ H L hno2 hn w hwpos hwli f
    let S := Finset.univ.filter fun u : V => (L u).card = 3 ∧ 0 < spare H L u
    by_cases hS : S.Nonempty
    · -- Pick `v ∈ S` minimizing `w u / spare H L u`!
      obtain ⟨v, hvS, hvmin⟩ := Finset.exists_min_image S (fun u => w u / (spare H L u : ℝ)) hS
      have hv_card : (L v).card = 3 := (Finset.mem_filter.mp hvS).2.1
      have hv_full : L v = Finset.univ := Finset.eq_univ_of_card _ (by simpa using hv_card)
      have hv_sp : 0 < spare H L v := (Finset.mem_filter.mp hvS).2.2
      have hdeg_le : H.deg v ≤ 2 := by unfold spare at hv_sp; rw [hv_card] at hv_sp; omega
      have hv_min : ∀ u, (L u).card = 3 → 0 < spare H L u →
          w v / (spare H L v : ℝ) ≤ w u / (spare H L u : ℝ) := fun u h1 h2 =>
        hvmin u (Finset.mem_filter.mpr ⟨Finset.mem_univ _, h1, h2⟩)
      -- Count of full lists in `delList L v` is `≤ k`!
      have hfull_del : (Finset.univ.filter fun u : {i : V // i ≠ v} => (delList L v u).card = 3).card ≤ k := by
        let emb : {i : V // i ≠ v} ↪ V := ⟨Subtype.val, Subtype.val_injective⟩
        have hmap : (Finset.univ.filter fun u : {i : V // i ≠ v} => (delList L v u).card = 3).map emb =
            (Finset.univ.filter fun u : V => (L u).card = 3).erase v := by
          ext u; simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
            Finset.mem_erase, emb, Function.Embedding.coeFn_mk]
          constructor
          · rintro ⟨a, ha, rfl⟩; exact ⟨a.2, ha⟩
          · rintro ⟨huv, hu3⟩; exact ⟨⟨u, huv⟩, hu3, rfl⟩
        have hcard : (Finset.univ.filter fun u : {i : V // i ≠ v} => (delList L v u).card = 3).card =
            (Finset.univ.filter fun u : V => (L u).card = 3).card - 1 := by
          have hv_mem : v ∈ Finset.univ.filter (fun u : V => (L u).card = 3) :=
            Finset.mem_filter.mpr ⟨Finset.mem_univ _, hv_card⟩
          rw [← Finset.card_map emb, hmap, Finset.card_erase_of_mem hv_mem]
        have hpos : 1 ≤ (Finset.univ.filter fun u : V => (L u).card = 3).card :=
          Finset.card_pos.mpr ⟨v, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hv_card⟩⟩
        omega
      have hno2_del : ∀ u : {i : V // i ≠ v}, (delList L v u).card ≠ 2 := fun u => hno2 u.1
      -- Deform masses to `w'` and apply `forest_fibers_bound`!
      have hdef := deformed_mass_props H L hno2 w hwpos hwli v hv_card hv_sp hv_min
      let t := w v / (spare H L v : ℝ)
      let w' : V → ℝ := fun u => if (L u).card = 3 then w u - t * (spare H L u : ℝ) else w u
      have hw'v : w' v = 0 := hdef.1
      have hw'pos_ne : ∀ u : {i : V // i ≠ v}, 0 < w' u.1 := fun u => hdef.2.1 u.1 u.2
      have hw'li_ne : LinearIndependent ℚ (fun u : {i : V // i ≠ v} => w' u.1) := hdef.2.2.1
      have hfib_ex := forest_fibers_bound H L hno2 w hwpos hwli v hv_card hv_sp hv_min f
      obtain ⟨f₀, hf₀_fiber, hfib1, hfib2⟩ := hfib_ex
      have hIH_Y : ∀ fY : ListColoring (delGraph H v) (delList L v) → ℝ,
          phi (delGraph H v) (delList L v) (fun u => w' u.1) fY ≤
            2 * ∑ η, forestOp (delGraph H v) (delList L v) (fun u => w' u.1) fY η ^ 2 :=
        fun fY => ih (delGraph H v) (delList L v) hno2_del hfull_del (fun u => w' u.1) hw'pos_ne hw'li_ne fY
      -- Case split on `deg v ≤ 2`!
      rcases deg_le_two_cases H v hdeg_le with
        ⟨hd0, h0⟩ | ⟨hd1, x₀, hx1, hoth⟩ | ⟨hd2, x₀, hx2, hoth⟩ | ⟨hd2, x₀, y₀, hxy, hx1, hy1, hoth⟩
      · exact case_deg_zero H L w w' v hv_full hd0 h0 f f₀ hf₀_fiber ⟨hfib1, hfib2⟩ hIH_Y
      · exact case_deg_one H L w w' v hv_full hw'v hd1 x₀ hx1 hoth f f₀ hf₀_fiber ⟨hfib1, hfib2⟩ hIH_Y
      · exact case_deg_two_double H L w w' v hv_full hw'pos_ne hw'li_ne hd2 x₀ hx2 hoth
          f f₀ hf₀_fiber ⟨hfib1, hfib2⟩ hIH_Y (fun a fPin =>
            ih (delGraph H v) (pinList (delList L v) x₀ a) (pinList_no2 _ hno2_del x₀ a)
              ((pinList_full_le _ x₀ a).trans hfull_del) (fun u => w' u.1) hw'pos_ne hw'li_ne fPin)
      · by_cases hadj : (delGraph H v).adj x₀ y₀
        · exact case_deg_two_adj H L w w' v hv_full hw'v hd2 x₀ y₀ hxy hx1 hy1 hoth hadj
            f f₀ hf₀_fiber ⟨hfib1, hfib2⟩ hIH_Y
        · have hno2_M : ∀ o, (mergeList (delList L v) x₀ y₀ o).card ≠ 2 :=
            mergeList_no2 (delList L v) hno2_del x₀ y₀
          have hfull_M : (Finset.univ.filter fun o : MergeVert {i : V // i ≠ v} x₀ y₀ =>
              (mergeList (delList L v) x₀ y₀ o).card = 3).card ≤ k :=
            (mergeList_full_le (delList L v) x₀ y₀).trans hfull_del
          have hpos_M : ∀ o, 0 < mergeWeight (fun u : {i : V // i ≠ v} => w' u.1) x₀ y₀ o :=
            mergeWeight_pos (fun u : {i : V // i ≠ v} => w' u.1) hw'pos_ne x₀ y₀
          have hli_M : LinearIndependent ℚ (mergeWeight (fun u : {i : V // i ≠ v} => w' u.1) x₀ y₀) :=
            mergeWeight_li (fun u : {i : V // i ≠ v} => w' u.1) hw'li_ne x₀ y₀ hxy
          have hIH_Y' : ∀ fY' : ListColoring (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀) → ℝ,
              phi (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀)
                (mergeWeight (fun u => w' u.1) x₀ y₀) fY' ≤
                2 * ∑ ζ, forestOp (mergeGraph (delGraph H v) x₀ y₀) (mergeList (delList L v) x₀ y₀)
                  (mergeWeight (fun u => w' u.1) x₀ y₀) fY' ζ ^ 2 := by
            intro fY'
            apply ih
            · exact hno2_M
            · convert hfull_M
            · exact hpos_M
            · exact hli_M
          exact case_deg_two_nonadj H L hno2 w w' v hv_full hw'v hw'pos_ne hw'li_ne hd2
            x₀ y₀ hxy hx1 hy1 hoth hadj f f₀ hf₀_fiber ⟨hfib1, hfib2⟩ hIH_Y hIH_Y'
    · -- No full-list vertex has positive spare: every active tree has `treeSpare ≤ 0`, so `phi ≤ 0`!
      have hphi_le0 : phi H L w f ≤ 0 := by
        unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
        apply Finset.sum_nonpos; intro p _
        apply Finset.sum_nonpos; intro x _
        apply div_nonpos_of_nonpos_of_nonneg _ (by positivity)
        apply Finset.sum_nonpos; intro T _
        apply mul_nonpos_of_nonpos_of_nonneg _ (cubeCurrent_nonneg _ _ _)
        have hts : treeSpare H L T.1 ≤ 0 := by
          unfold treeSpare
          apply Finset.sum_nonpos; intro u hu
          have hact := (Finset.mem_filter.mp T.2).2.2 u hu
          have h2 : 2 ≤ (L u).card := by
            have hsub : ({p.1.1, p.1.2} : Finset (Fin 3)) ⊆ L u := by
              intro c hc; rcases Finset.mem_insert.mp hc with rfl | hc'
              · exact hact.1
              · exact Finset.mem_singleton.mp hc' ▸ hact.2
            have := Finset.card_le_card hsub; rwa [Finset.card_pair p.ne] at this
          have h3 : (L u).card ≤ 3 := by simpa using Finset.card_le_univ (L u)
          have hu3 : (L u).card = 3 := by have := hno2 u; omega
          by_contra hpos; push Not at hpos
          exact hS ⟨u, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hu3, hpos⟩⟩
        exact Int.cast_nonpos.mpr hts
      exact hphi_le0.trans (mul_nonneg (by norm_num) (Finset.sum_nonneg fun _ _ => sq_nonneg _))

/-- **Lemma 5.1 for 3 colors**: signed forest curvature inequality on any finite loopless multigraph
with arbitrary color lists `L : V → Finset (Fin 3)` and positive `ℚ`-linearly independent masses `w`. -/
theorem signed_forest_curvature_three {V : Type} [Fintype V] [DecidableEq V]
    (H : MultiGraph V) (L : V → Finset (Fin 3))
    (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
    (f : ListColoring H L → ℝ) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  have hgen : ∀ (m : ℕ) {V : Type} [Fintype V] [DecidableEq V]
      (H : MultiGraph V) (L : V → Finset (Fin 3))
      (hm : (Finset.univ.filter fun u : V => (L u).card = 2).card ≤ m)
      (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
      (f : ListColoring H L → ℝ),
      phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
    intro m
    induction m with
    | zero =>
      intro V _ _ H L hm w hwpos hwli f
      have hno2 : ∀ u : V, (L u).card ≠ 2 := fun u hu => by
        have hpos : 0 < (Finset.univ.filter fun u : V => (L u).card = 2).card :=
          Finset.card_pos.mpr ⟨u, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hu⟩⟩
        omega
      exact signed_forest_curvature_three_no2 _ H L hno2 le_rfl w hwpos hwli f
    | succ k ih =>
      intro V _ _ H L hm w hwpos hwli f
      by_cases h2 : ∃ v₀ : V, (L v₀).card = 2
      · obtain ⟨v₀, hv₀⟩ := h2
        exact elim_one_size_two_list H L w hwpos hwli v₀ hv₀
          (fun H' L' w' hw'p hw'l hlt f' => ih H' L' (by omega) w' hw'p hw'l f') f
      · push Not at h2
        exact signed_forest_curvature_three_no2 _ H L h2 le_rfl w hwpos hwli f
  exact hgen _ H L le_rfl w hwpos hwli f

end ForestCurvature3
end Mod_ForestCurvature3B4

section Mod_ForestCurvature

open scoped BigOperators Classical
open MultigraphColoring

namespace ForestCurvature

/-! ### 1. Disjoint color pairs have nonnegative operator inner product -/

section DisjointPairs

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

def pairsDisjoint (p₁ p₂ : ColorPair q) : Prop :=
  ¬ p₁.mem p₂.1.1 ∧ ¬ p₁.mem p₂.1.2

lemma pairsDisjoint_symm {p₁ p₂ : ColorPair q} (h : pairsDisjoint p₁ p₂) : pairsDisjoint p₂ p₁ := by
  constructor
  · intro hm; rcases hm with h1 | h2
    · exact h.1 (Or.inl h1.symm)
    · exact h.2 (Or.inl h2.symm)
  · intro hm; rcases hm with h1 | h2
    · exact h.1 (Or.inr h1.symm)
    · exact h.2 (Or.inr h2.symm)

lemma pairsDisjoint_not_mem_both {p₁ p₂ : ColorPair q} (h : pairsDisjoint p₁ p₂) {c : Fin q}
    (h1 : p₁.mem c) (h2 : p₂.mem c) : False := by
  rcases h2 with rfl | rfl
  · exact h.1 h1
  · exact h.2 h1

lemma pairsDisjoint_ne {p₁ p₂ : ColorPair q} (h : pairsDisjoint p₁ p₂) : p₁ ≠ p₂ := by
  intro heq; subst heq; exact h.1 (Or.inl rfl)

variable (H : MultiGraph V) (L : V → Finset (Fin q))

private lemma flipTrees_preserves_disjoint_activeTrees {p₁ p₂ : ColorPair q}
    (hdisj : pairsDisjoint p₁ p₂) (x : ListColoring H L) (S₁ : Finset (Finset V))
    (hS₁ : S₁ ⊆ activeTrees H L p₁ x) :
    (∀ u : V, p₂.mem ((flipTrees H L p₁ x S₁ hS₁).val u) ↔ p₂.mem (x.val u)) ∧
    pairGraph H L p₂ (flipTrees H L p₁ x S₁ hS₁) = pairGraph H L p₂ x ∧
    activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) = activeTrees H L p₂ x := by
  have hmem_iff : ∀ u : V, p₂.mem ((flipTrees H L p₁ x S₁ hS₁).val u) ↔ p₂.mem (x.val u) := by
    intro u; dsimp only [flipTrees]
    by_cases h : ∃ T ∈ S₁, u ∈ T
    · simp only [h, ↓reduceIte]
      obtain ⟨T, hTS, huT⟩ := h
      have hp1 : p₁.mem (x.val u) := activeTrees_mem_pair H L (hS₁ hTS) huT
      have h1 : ¬ p₂.mem (x.val u) := fun h2 => pairsDisjoint_not_mem_both hdisj hp1 h2
      have h2 : ¬ p₂.mem (p₁.swap (x.val u)) := fun h2 =>
        pairsDisjoint_not_mem_both hdisj ((p₁.mem_swap_iff _).mpr hp1) h2
      simp [h1, h2]
    · simp [h]
  have hgraph : pairGraph H L p₂ (flipTrees H L p₁ x S₁ hS₁) = pairGraph H L p₂ x := by
    ext u v; unfold pairGraph; simp only [hmem_iff]
  have hcomp : pairComponents H L p₂ (flipTrees H L p₁ x S₁ hS₁) = pairComponents H L p₂ x := by
    unfold pairComponents compOf; simp only [hgraph, hmem_iff]
  have hact : activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) = activeTrees H L p₂ x := by
    unfold activeTrees; rw [hcomp]
  exact ⟨hmem_iff, hgraph, hact⟩

private lemma flipTrees_comm_disjoint {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (x : ListColoring H L) (S₁ S₂ : Finset (Finset V))
    (hS₁ : S₁ ⊆ activeTrees H L p₁ x) (hS₂ : S₂ ⊆ activeTrees H L p₂ x)
    (hS₂' : S₂ ⊆ activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁))
    (hS₁' : S₁ ⊆ activeTrees H L p₁ (flipTrees H L p₂ x S₂ hS₂)) :
    flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂' =
      flipTrees H L p₁ (flipTrees H L p₂ x S₂ hS₂) S₁ hS₁' := by
  apply ListColoring.ext; intro u
  dsimp only [flipTrees]
  by_cases h1 : ∃ T ∈ S₁, u ∈ T
  · obtain ⟨T₁, hT₁S, huT₁⟩ := h1
    have h1' : ∃ T ∈ S₁, u ∈ T := ⟨T₁, hT₁S, huT₁⟩
    have hp1 : p₁.mem (x.val u) := activeTrees_mem_pair H L (hS₁ hT₁S) huT₁
    have h2 : ¬ ∃ T ∈ S₂, u ∈ T := by
      rintro ⟨T₂, hT₂S, huT₂⟩
      exact pairsDisjoint_not_mem_both hdisj hp1 (activeTrees_mem_pair H L (hS₂ hT₂S) huT₂)
    simp [h1', h2]
  · by_cases h2 : ∃ T ∈ S₂, u ∈ T <;> simp [h1, h2]

private def ProdRel (p₁ p₂ : ColorPair q) (x y : ListColoring H L) : Prop :=
  ∃ (S₁ : Finset (Finset V)) (hS₁ : S₁ ⊆ activeTrees H L p₁ x)
    (S₂ : Finset (Finset V)) (hS₂ : S₂ ⊆ activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁)),
    y = flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂

private lemma prodRel_refl (p₁ p₂ : ColorPair q) (x : ListColoring H L) :
    ProdRel H L p₁ p₂ x x :=
  ⟨∅, Finset.empty_subset _, ∅, Finset.empty_subset _, by
    apply ListColoring.ext; intro u; simp [flipTrees]⟩

private lemma prodRel_symm {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    {x y : ListColoring H L} (h : ProdRel H L p₁ p₂ x y) : ProdRel H L p₁ p₂ y x := by
  obtain ⟨S₁, hS₁, S₂, hS₂', rfl⟩ := h
  have ha2_1 : activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) = activeTrees H L p₂ x :=
    (flipTrees_preserves_disjoint_activeTrees H L hdisj x S₁ hS₁).2.2
  have hS₂ : S₂ ⊆ activeTrees H L p₂ x := ha2_1 ▸ hS₂'
  have ha1_y : activeTrees H L p₁ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') = activeTrees H L p₁ x := by
    rw [(flipTrees_preserves_disjoint_activeTrees H L (pairsDisjoint_symm hdisj) (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂').2.2,
      activeTrees_flipTrees H L p₁ x S₁ hS₁]
  have ha2_y : activeTrees H L p₂ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') = activeTrees H L p₂ x := by
    rw [activeTrees_flipTrees H L p₂ _ S₂ hS₂', ha2_1]
  have hS₁y : S₁ ⊆ activeTrees H L p₁ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') := ha1_y.symm ▸ hS₁
  have hS₂y : S₂ ⊆ activeTrees H L p₂ (flipTrees H L p₁ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') S₁ hS₁y) := by
    rw [(flipTrees_preserves_disjoint_activeTrees H L hdisj _ S₁ hS₁y).2.2, ha2_y]; exact hS₂
  refine ⟨S₁, hS₁y, S₂, hS₂y, ?_⟩
  apply ListColoring.ext; intro u
  dsimp only [flipTrees]
  by_cases h1 : ∃ T ∈ S₁, u ∈ T
  · obtain ⟨T₁, hT₁, huT₁⟩ := h1
    have h1' : ∃ T ∈ S₁, u ∈ T := ⟨T₁, hT₁, huT₁⟩
    have h2 : ¬ ∃ T ∈ S₂, u ∈ T := fun ⟨T₂, hT₂, huT₂⟩ =>
      pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L (hS₁ hT₁) huT₁) (activeTrees_mem_pair H L (hS₂ hT₂) huT₂)
    simp [h1', h2, p₁.swap_swap]
  · by_cases h2 : ∃ T ∈ S₂, u ∈ T <;> simp [h1, h2, p₂.swap_swap]

private lemma prodRel_trans {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    {x y z : ListColoring H L} (hxy : ProdRel H L p₁ p₂ x y) (hyz : ProdRel H L p₁ p₂ y z) :
    ProdRel H L p₁ p₂ x z := by
  obtain ⟨S₁, hS₁, S₂, hS₂', rfl⟩ := hxy
  have ha2_1 : activeTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) = activeTrees H L p₂ x :=
    (flipTrees_preserves_disjoint_activeTrees H L hdisj x S₁ hS₁).2.2
  have hS₂ : S₂ ⊆ activeTrees H L p₂ x := ha2_1 ▸ hS₂'
  have ha1_y : activeTrees H L p₁ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') = activeTrees H L p₁ x := by
    rw [(flipTrees_preserves_disjoint_activeTrees H L (pairsDisjoint_symm hdisj) (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂').2.2,
      activeTrees_flipTrees H L p₁ x S₁ hS₁]
  have ha2_y : activeTrees H L p₂ (flipTrees H L p₂ (flipTrees H L p₁ x S₁ hS₁) S₂ hS₂') = activeTrees H L p₂ x := by
    rw [activeTrees_flipTrees H L p₂ _ S₂ hS₂', ha2_1]
  obtain ⟨T₁, hT₁, T₂, hT₂', rfl⟩ := hyz
  have hT₁' : T₁ ⊆ activeTrees H L p₁ x := ha1_y ▸ hT₁
  have hT₂ : T₂ ⊆ activeTrees H L p₂ x := by
    rw [(flipTrees_preserves_disjoint_activeTrees H L hdisj _ T₁ hT₁).2.2, ha2_y] at hT₂'; exact hT₂'
  have hST₁ : symmDiff S₁ T₁ ⊆ activeTrees H L p₁ x := fun T hT => by
    rcases Finset.mem_symmDiff.mp hT with ⟨h, _⟩ | ⟨h, _⟩; exact hS₁ h; exact hT₁' h
  have hST₂ : symmDiff S₂ T₂ ⊆ activeTrees H L p₂ (flipTrees H L p₁ x (symmDiff S₁ T₁) hST₁) := by
    rw [(flipTrees_preserves_disjoint_activeTrees H L hdisj x _ hST₁).2.2]
    intro T hT; rcases Finset.mem_symmDiff.mp hT with ⟨h, _⟩ | ⟨h, _⟩; exact hS₂ h; exact hT₂ h
  refine ⟨symmDiff S₁ T₁, hST₁, symmDiff S₂ T₂, hST₂, ?_⟩
  apply ListColoring.ext; intro u
  dsimp only [flipTrees]
  have h1_iff : ∀ A ⊆ activeTrees H L p₁ x, ∀ B ⊆ activeTrees H L p₁ x,
      (∃ T ∈ symmDiff A B, u ∈ T) ↔ Xor (∃ T ∈ A, u ∈ T) (∃ T ∈ B, u ∈ T) := by
    intro A hA B hB; constructor
    · rintro ⟨T, hTm, huT⟩
      rcases Finset.mem_symmDiff.mp hTm with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · left; refine ⟨⟨T, h1, huT⟩, fun ⟨T', hT'B, huT'⟩ => ?_⟩
        have hne : T ≠ T' := fun heq => h2 (heq ▸ hT'B)
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hA h1) (hB hT'B) hne) huT huT'
      · right; refine ⟨⟨T, h1, huT⟩, fun ⟨T', hT'A, huT'⟩ => ?_⟩
        have hne : T ≠ T' := fun heq => h2 (heq ▸ hT'A)
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hB h1) (hA hT'A) hne) huT huT'
    · rintro (⟨⟨T, hTA, huT⟩, hnotB⟩ | ⟨⟨T, hTB, huT⟩, hnotA⟩)
      · exact ⟨T, Finset.mem_symmDiff.mpr (Or.inl ⟨hTA, fun hTB => hnotB ⟨T, hTB, huT⟩⟩), huT⟩
      · exact ⟨T, Finset.mem_symmDiff.mpr (Or.inr ⟨hTB, fun hTA => hnotA ⟨T, hTA, huT⟩⟩), huT⟩
  have h2_iff : ∀ A ⊆ activeTrees H L p₂ x, ∀ B ⊆ activeTrees H L p₂ x,
      (∃ T ∈ symmDiff A B, u ∈ T) ↔ Xor (∃ T ∈ A, u ∈ T) (∃ T ∈ B, u ∈ T) := by
    intro A hA B hB; constructor
    · rintro ⟨T, hTm, huT⟩
      rcases Finset.mem_symmDiff.mp hTm with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · left; refine ⟨⟨T, h1, huT⟩, fun ⟨T', hT'B, huT'⟩ => ?_⟩
        have hne : T ≠ T' := fun heq => h2 (heq ▸ hT'B)
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hA h1) (hB hT'B) hne) huT huT'
      · right; refine ⟨⟨T, h1, huT⟩, fun ⟨T', hT'A, huT'⟩ => ?_⟩
        have hne : T ≠ T' := fun heq => h2 (heq ▸ hT'A)
        exact Finset.disjoint_left.mp (activeTrees_disjoint H L (hB h1) (hA hT'A) hne) huT huT'
    · rintro (⟨⟨T, hTA, huT⟩, hnotB⟩ | ⟨⟨T, hTB, huT⟩, hnotA⟩)
      · exact ⟨T, Finset.mem_symmDiff.mpr (Or.inl ⟨hTA, fun hTB => hnotB ⟨T, hTB, huT⟩⟩), huT⟩
      · exact ⟨T, Finset.mem_symmDiff.mpr (Or.inr ⟨hTB, fun hTA => hnotA ⟨T, hTA, huT⟩⟩), huT⟩
  have hno_both : ∀ A ⊆ activeTrees H L p₁ x, ∀ B ⊆ activeTrees H L p₂ x,
      (∃ T ∈ A, u ∈ T) → ¬ ∃ T ∈ B, u ∈ T := fun A hA B hB ⟨T₁, h1, hu1⟩ ⟨T₂, h2, hu2⟩ =>
    pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L (hA h1) hu1) (activeTrees_mem_pair H L (hB h2) hu2)
  have hsym1 := h1_iff S₁ hS₁ T₁ hT₁'
  have hsym2 := h2_iff S₂ hS₂ T₂ hT₂
  by_cases hs1 : ∃ T ∈ S₁, u ∈ T
  · have hs2 := hno_both S₁ hS₁ S₂ hS₂ hs1
    have ht2 := hno_both S₁ hS₁ T₂ hT₂ hs1
    by_cases ht1 : ∃ T ∈ T₁, u ∈ T <;> simp [hs1, hs2, ht1, ht2, hsym1, hsym2, Xor, p₁.swap_swap]
  · by_cases ht1 : ∃ T ∈ T₁, u ∈ T
    · have hs2 := hno_both T₁ hT₁' S₂ hS₂ ht1
      have ht2 := hno_both T₁ hT₁' T₂ hT₂ ht1
      simp [hs1, hs2, ht1, ht2, hsym1, hsym2, Xor]
    · by_cases hs2 : ∃ T ∈ S₂, u ∈ T <;> by_cases ht2 : ∃ T ∈ T₂, u ∈ T <;>
        simp [hs1, hs2, ht1, ht2, hsym1, hsym2, Xor, p₂.swap_swap]

private noncomputable def prodCubeOf (p₁ p₂ : ColorPair q) (x : ListColoring H L) :
    Finset (ListColoring H L) :=
  Finset.univ.filter (ProdRel H L p₁ p₂ x)

private noncomputable def prodCubes (p₁ p₂ : ColorPair q) : Finset (Finset (ListColoring H L)) :=
  Finset.univ.image (prodCubeOf H L p₁ p₂)

private lemma sum_eq_sum_prodCubes {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (g : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, g x = ∑ O ∈ prodCubes H L p₁ p₂, ∑ x ∈ O, g x := by
  have hunion : (prodCubes H L p₁ p₂).biUnion id = Finset.univ := by
    ext x; simp only [Finset.mem_biUnion, prodCubes, Finset.mem_image, Finset.mem_univ,
      true_and, id_eq, iff_true]
    exact ⟨prodCubeOf H L p₁ p₂ x, ⟨x, rfl⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, prodRel_refl H L p₁ p₂ x⟩⟩
  have hpw : (prodCubes H L p₁ p₂ : Set (Finset (ListColoring H L))).PairwiseDisjoint id := by
    intro O₁ hO₁ O₂ hO₂ hne
    obtain ⟨x₁, _, rfl⟩ := Finset.mem_image.mp hO₁
    obtain ⟨x₂, _, rfl⟩ := Finset.mem_image.mp hO₂
    dsimp only [Function.onFun, id_eq]
    rw [Finset.disjoint_left]; intro y hy₁ hy₂
    apply hne
    have hr1 : ProdRel H L p₁ p₂ x₁ y := (Finset.mem_filter.mp hy₁).2
    have hr2 : ProdRel H L p₁ p₂ x₂ y := (Finset.mem_filter.mp hy₂).2
    ext z; simp only [prodCubeOf, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun h => prodRel_trans H L hdisj hr2 (prodRel_trans H L hdisj (prodRel_symm H L hdisj hr1) h),
           fun h => prodRel_trans H L hdisj hr1 (prodRel_trans H L hdisj (prodRel_symm H L hdisj hr2) h)⟩
  conv_lhs => rw [← hunion]
  exact Finset.sum_biUnion hpw

private noncomputable def boolToSet {p : ColorPair q} {x : ListColoring H L}
    (b : {T // T ∈ activeTrees H L p x} → Bool) : Finset (Finset V) :=
  (Finset.univ.filter fun T : {T // T ∈ activeTrees H L p x} => b T = true).map
    ⟨Subtype.val, Subtype.val_injective⟩

private lemma boolToSet_subset {p : ColorPair q} {x : ListColoring H L}
    (b : {T // T ∈ activeTrees H L p x} → Bool) :
    boolToSet H L b ⊆ activeTrees H L p x := by
  intro T hT
  obtain ⟨T', _, rfl⟩ := Finset.mem_map.mp hT
  exact T'.2

private lemma mem_boolToSet_iff {p : ColorPair q} {x : ListColoring H L}
    (b : {T // T ∈ activeTrees H L p x} → Bool) {T : Finset V} (hT : T ∈ activeTrees H L p x) :
    T ∈ boolToSet H L b ↔ b ⟨T, hT⟩ = true := by
  simp only [boolToSet, Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
    Function.Embedding.coeFn_mk]
  exact ⟨fun ⟨T', h1, h2⟩ => by rwa [show T' = ⟨T, hT⟩ from Subtype.ext h2] at h1,
         fun h => ⟨⟨T, hT⟩, h, rfl⟩⟩

private noncomputable def prodMap {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (x₀ : ListColoring H L)
    (b : ({T // T ∈ activeTrees H L p₁ x₀} → Bool) × ({T // T ∈ activeTrees H L p₂ x₀} → Bool)) :
    ListColoring H L :=
  flipTrees H L p₂ (flipTrees H L p₁ x₀ (boolToSet H L b.1) (boolToSet_subset H L b.1))
    (boolToSet H L b.2) (by
      rw [(flipTrees_preserves_disjoint_activeTrees H L hdisj x₀ (boolToSet H L b.1)
        (boolToSet_subset H L b.1)).2.2]
      exact boolToSet_subset H L b.2)

private lemma prodMap_mem {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (x₀ : ListColoring H L)
    (b : ({T // T ∈ activeTrees H L p₁ x₀} → Bool) × ({T // T ∈ activeTrees H L p₂ x₀} → Bool)) :
    prodMap H L hdisj x₀ b ∈ prodCubeOf H L p₁ p₂ x₀ :=
  Finset.mem_filter.mpr ⟨Finset.mem_univ _, boolToSet H L b.1, boolToSet_subset H L b.1,
    boolToSet H L b.2, _, rfl⟩

private lemma prodMap_val {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (x₀ : ListColoring H L)
    (b : ({T // T ∈ activeTrees H L p₁ x₀} → Bool) × ({T // T ∈ activeTrees H L p₂ x₀} → Bool))
    (u : V) :
    (prodMap H L hdisj x₀ b).val u =
      if h1 : ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T then
        if b.1 ⟨h1.choose, h1.choose_spec.1⟩ = true then p₁.swap (x₀.val u) else x₀.val u
      else if h2 : ∃ T ∈ activeTrees H L p₂ x₀, u ∈ T then
        if b.2 ⟨h2.choose, h2.choose_spec.1⟩ = true then p₂.swap (x₀.val u) else x₀.val u
      else x₀.val u := by
  dsimp only [prodMap, flipTrees]
  have h1_iff : ∀ T (hT : T ∈ activeTrees H L p₁ x₀), u ∈ T →
      ((∃ T' ∈ boolToSet H L b.1, u ∈ T') ↔ b.1 ⟨T, hT⟩ = true) := by
    intro T hT huT; constructor
    · rintro ⟨T', hT', huT'⟩
      have hT'a := boolToSet_subset H L b.1 hT'
      have hEq : T' = T := by
        by_contra hne; exact Finset.disjoint_left.mp (activeTrees_disjoint H L hT'a hT hne) huT' huT
      exact (mem_boolToSet_iff H L b.1 hT).mp (hEq ▸ hT')
    · intro h; exact ⟨T, (mem_boolToSet_iff H L b.1 hT).mpr h, huT⟩
  have h2_iff : ∀ T (hT : T ∈ activeTrees H L p₂ x₀), u ∈ T →
      ((∃ T' ∈ boolToSet H L b.2, u ∈ T') ↔ b.2 ⟨T, hT⟩ = true) := by
    intro T hT huT; constructor
    · rintro ⟨T', hT', huT'⟩
      have hT'a := boolToSet_subset H L b.2 hT'
      have hEq : T' = T := by
        by_contra hne; exact Finset.disjoint_left.mp (activeTrees_disjoint H L hT'a hT hne) huT' huT
      exact (mem_boolToSet_iff H L b.2 hT).mp (hEq ▸ hT')
    · intro h; exact ⟨T, (mem_boolToSet_iff H L b.2 hT).mpr h, huT⟩
  by_cases h1 : ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T
  · simp only [h1, ↓reduceDIte]
    have hno2 : ¬ ∃ T ∈ boolToSet H L b.2, u ∈ T := fun ⟨T₂, hT₂, hu₂⟩ =>
      pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L h1.choose_spec.1 h1.choose_spec.2)
        (activeTrees_mem_pair H L (boolToSet_subset H L b.2 hT₂) hu₂)
    simp only [hno2, ↓reduceIte]
    by_cases hb : b.1 ⟨h1.choose, h1.choose_spec.1⟩ = true
    · simp only [hb, (h1_iff _ h1.choose_spec.1 h1.choose_spec.2).mpr hb, ↓reduceIte]
    · have hnb : ¬ ∃ T' ∈ boolToSet H L b.1, u ∈ T' := mt (h1_iff _ h1.choose_spec.1 h1.choose_spec.2).mp hb
      simp only [hb, hnb, Bool.false_eq_true, ↓reduceIte]
  · simp only [h1, ↓reduceDIte]
    have hno1 : ¬ ∃ T ∈ boolToSet H L b.1, u ∈ T := fun ⟨T₁, hT₁, hu₁⟩ =>
      h1 ⟨T₁, boolToSet_subset H L b.1 hT₁, hu₁⟩
    simp only [hno1, ↓reduceIte]
    by_cases h2 : ∃ T ∈ activeTrees H L p₂ x₀, u ∈ T
    · simp only [h2, ↓reduceDIte]
      by_cases hb : b.2 ⟨h2.choose, h2.choose_spec.1⟩ = true
      · simp only [hb, (h2_iff _ h2.choose_spec.1 h2.choose_spec.2).mpr hb, ↓reduceIte]
      · have hnb : ¬ ∃ T' ∈ boolToSet H L b.2, u ∈ T' := mt (h2_iff _ h2.choose_spec.1 h2.choose_spec.2).mp hb
        simp only [hb, hnb, Bool.false_eq_true, ↓reduceIte]
    · simp only [h2, ↓reduceDIte]
      have hno2 : ¬ ∃ T ∈ boolToSet H L b.2, u ∈ T := fun ⟨T₂, hT₂, hu₂⟩ =>
        h2 ⟨T₂, boolToSet_subset H L b.2 hT₂, hu₂⟩
      simp only [hno2, ↓reduceIte]

private noncomputable def prodCubeEquiv {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (x₀ : ListColoring H L) :
    (({T // T ∈ activeTrees H L p₁ x₀} → Bool) × ({T // T ∈ activeTrees H L p₂ x₀} → Bool)) ≃
      {y // y ∈ prodCubeOf H L p₁ p₂ x₀} :=
  Equiv.ofBijective (fun b => ⟨prodMap H L hdisj x₀ b, prodMap_mem H L hdisj x₀ b⟩)
    ⟨fun ⟨a₁, a₂⟩ ⟨b₁, b₂⟩ h => by
      have hv : prodMap H L hdisj x₀ (a₁, a₂) = prodMap H L hdisj x₀ (b₁, b₂) := congr_arg Subtype.val h
      apply Prod.ext
      · ext T
        obtain ⟨u, huT⟩ := activeTrees_nonempty H L T.2
        have h1 : ∃ T' ∈ activeTrees H L p₁ x₀, u ∈ T' := ⟨T.1, T.2, huT⟩
        have hch : h1.choose = T.1 := by
          by_contra hne
          exact Finset.disjoint_left.mp (activeTrees_disjoint H L h1.choose_spec.1 T.2 hne)
            h1.choose_spec.2 huT
        have heq : (prodMap H L hdisj x₀ (a₁, a₂)).val u = (prodMap H L hdisj x₀ (b₁, b₂)).val u :=
          congr_arg (fun z : ListColoring H L => z.val u) hv
        rw [prodMap_val H L hdisj x₀ (a₁, a₂) u, prodMap_val H L hdisj x₀ (b₁, b₂) u] at heq
        simp only [h1, ↓reduceDIte] at heq
        have hsub : (⟨h1.choose, h1.choose_spec.1⟩ : {T // T ∈ activeTrees H L p₁ x₀}) = T := Subtype.ext hch
        rw [hsub] at heq
        have hne_sw := p₁.swap_ne_self (activeTrees_mem_pair H L T.2 huT)
        cases ha : a₁ T <;> cases hb : b₁ T <;> simp [ha, hb, hne_sw, Ne.symm hne_sw] at heq ⊢
      · ext T
        obtain ⟨u, huT⟩ := activeTrees_nonempty H L T.2
        have h2 : ∃ T' ∈ activeTrees H L p₂ x₀, u ∈ T' := ⟨T.1, T.2, huT⟩
        have h1 : ¬ ∃ T' ∈ activeTrees H L p₁ x₀, u ∈ T' := fun ⟨T₁, hT₁, hu₁⟩ =>
          pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L hT₁ hu₁) (activeTrees_mem_pair H L T.2 huT)
        have hch : h2.choose = T.1 := by
          by_contra hne
          exact Finset.disjoint_left.mp (activeTrees_disjoint H L h2.choose_spec.1 T.2 hne)
            h2.choose_spec.2 huT
        have heq : (prodMap H L hdisj x₀ (a₁, a₂)).val u = (prodMap H L hdisj x₀ (b₁, b₂)).val u :=
          congr_arg (fun z : ListColoring H L => z.val u) hv
        rw [prodMap_val H L hdisj x₀ (a₁, a₂) u, prodMap_val H L hdisj x₀ (b₁, b₂) u] at heq
        simp only [h1, h2, ↓reduceDIte] at heq
        have hsub : (⟨h2.choose, h2.choose_spec.1⟩ : {T // T ∈ activeTrees H L p₂ x₀}) = T := Subtype.ext hch
        rw [hsub] at heq
        have hne_sw := p₂.swap_ne_self (activeTrees_mem_pair H L T.2 huT)
        cases ha : a₂ T <;> cases hb : b₂ T <;> simp [ha, hb, hne_sw, Ne.symm hne_sw] at heq ⊢,
     fun ⟨y, hy⟩ => by
       obtain ⟨S₁, hS₁, S₂, hS₂', rfl⟩ := (Finset.mem_filter.mp hy).2
       have hS₂ : S₂ ⊆ activeTrees H L p₂ x₀ :=
         (flipTrees_preserves_disjoint_activeTrees H L hdisj x₀ S₁ hS₁).2.2 ▸ hS₂'
       refine ⟨(fun T => decide (T.1 ∈ S₁), fun T => decide (T.1 ∈ S₂)), Subtype.ext ?_⟩
       have hS1_eq : boolToSet H L (fun T : {T // T ∈ activeTrees H L p₁ x₀} => decide (T.1 ∈ S₁)) = S₁ := by
         ext T; simp only [boolToSet, Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
           decide_eq_true_eq, Function.Embedding.coeFn_mk]
         exact ⟨fun ⟨T', h1, h2⟩ => h2 ▸ h1, fun h => ⟨⟨T, hS₁ h⟩, h, rfl⟩⟩
       have hS2_eq : boolToSet H L (fun T : {T // T ∈ activeTrees H L p₂ x₀} => decide (T.1 ∈ S₂)) = S₂ := by
         ext T; simp only [boolToSet, Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
           decide_eq_true_eq, Function.Embedding.coeFn_mk]
         exact ⟨fun ⟨T', h1, h2⟩ => h2 ▸ h1, fun h => ⟨⟨T, hS₂ h⟩, h, rfl⟩⟩
       apply ListColoring.ext; intro u; dsimp only [prodMap, flipTrees]
       simp only [hS1_eq, hS2_eq]⟩

private def eqSubEquiv {α : Type*} {s t : Finset α} (h : s = t) : {a // a ∈ s} ≃ {a // a ∈ t} where
  toFun a := ⟨a.1, h ▸ a.2⟩
  invFun b := ⟨b.1, h.symm ▸ b.2⟩
  left_inv := fun ⟨_, _⟩ => rfl
  right_inv := fun ⟨_, _⟩ => rfl

private lemma pairOp_eq_cubeOp_of_cubeMap (w : V → ℝ) (p : ColorPair q) (f : ListColoring H L → ℝ)
    (x₀ x₂ : ListColoring H L) (hact : activeTrees H L p x₂ = activeTrees H L p x₀)
    (g : ({T // T ∈ activeTrees H L p x₀} → Bool) → ListColoring H L)
    (hg : ∀ a, g a = cubeMap H L p x₂ (a ∘ eqSubEquiv hact))
    (b : {T // T ∈ activeTrees H L p x₀} → Bool) :
    pairOp H L w p f (g b) =
      BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p x₀} => treeMass w T.1)
        (fun a => f (g a)) b := by
  let e := eqSubEquiv hact
  rw [hg b, pairOp_cubeMap H L w p f x₂ (b ∘ e)]
  have h1 : (fun T : {T // T ∈ activeTrees H L p x₂} => treeMass w T.1) =
      (fun T : {T // T ∈ activeTrees H L p x₀} => treeMass w T.1) ∘ e :=
    funext fun T => by simp [e, eqSubEquiv]
  have h2 : (fun a : {T // T ∈ activeTrees H L p x₂} → Bool => f (cubeMap H L p x₂ a)) =
      fun a => (fun a' => f (g a')) (a ∘ e.symm) := by
    ext a; apply congr_arg f
    rw [hg (a ∘ e.symm)]
    have hcomp : (a ∘ e.symm) ∘ e = a := by ext T; simp
    rw [hcomp]
  have hreind := BooleanCube.cubeOp_reindex e
    (fun T : {T // T ∈ activeTrees H L p x₀} => treeMass w T.1)
    (fun a' => f (g a')) (b ∘ e)
  have hcomp : (b ∘ e) ∘ e.symm = b := by ext T; simp
  rw [hcomp] at hreind
  rw [← hreind, h1, h2]

private lemma pairOp_prodMap_left (w : V → ℝ) {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (f : ListColoring H L → ℝ) (x₀ : ListColoring H L)
    (b₁ : {T // T ∈ activeTrees H L p₁ x₀} → Bool)
    (b₂ : {T // T ∈ activeTrees H L p₂ x₀} → Bool) :
    pairOp H L w p₁ f (prodMap H L hdisj x₀ (b₁, b₂)) =
      BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p₁ x₀} => treeMass w T.1)
        (fun a => f (prodMap H L hdisj x₀ (a, b₂))) b₁ := by
  let x₂ := flipTrees H L p₂ x₀ (boolToSet H L b₂) (boolToSet_subset H L b₂)
  have hact1 : activeTrees H L p₁ x₂ = activeTrees H L p₁ x₀ :=
    (flipTrees_preserves_disjoint_activeTrees H L (pairsDisjoint_symm hdisj) x₀ (boolToSet H L b₂)
      (boolToSet_subset H L b₂)).2.2
  refine pairOp_eq_cubeOp_of_cubeMap H L w p₁ f x₀ x₂ hact1 (fun a => prodMap H L hdisj x₀ (a, b₂)) ?_ b₁
  intro a
  apply ListColoring.ext; intro u
  rw [prodMap_val H L hdisj x₀ (a, b₂) u]
  by_cases h1 : ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T
  · simp only [h1, ↓reduceDIte]
    have hT0 : h1.choose ∈ activeTrees H L p₁ x₀ := h1.choose_spec.1
    have huT : u ∈ h1.choose := h1.choose_spec.2
    have hT2 : h1.choose ∈ activeTrees H L p₁ x₂ := hact1.symm ▸ hT0
    rw [cubeMap_val_mem H L p₁ x₂ (a ∘ eqSubEquiv hact1) hT2 huT]
    have hx2 : x₂.val u = x₀.val u := by
      dsimp only [x₂, flipTrees]
      have hno2 : ¬ ∃ T ∈ boolToSet H L b₂, u ∈ T := fun ⟨T₂, hT₂, hu₂⟩ =>
        pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L hT0 huT)
          (activeTrees_mem_pair H L (boolToSet_subset H L b₂ hT₂) hu₂)
      simp only [hno2, ↓reduceIte]
    have hidx : (a ∘ eqSubEquiv hact1) ⟨h1.choose, hT2⟩ = a ⟨h1.choose, hT0⟩ := rfl
    rw [hx2, hidx]
  · simp only [h1, ↓reduceDIte]
    have hno1 : ∀ T ∈ activeTrees H L p₁ x₂, u ∉ T := fun T hT huT => h1 ⟨T, hact1 ▸ hT, huT⟩
    rw [cubeMap_val_not_mem H L p₁ x₂ (a ∘ eqSubEquiv hact1) hno1]
    have hx2_val : x₂.val u =
        if h2 : ∃ T ∈ activeTrees H L p₂ x₀, u ∈ T then
          if b₂ ⟨h2.choose, h2.choose_spec.1⟩ = true then p₂.swap (x₀.val u) else x₀.val u
        else x₀.val u := by
      have hpv := prodMap_val H L hdisj x₀ (fun _ => false, b₂) u
      simp only [h1, ↓reduceDIte] at hpv
      rw [← hpv]; dsimp only [prodMap, x₂, flipTrees]
      have hemp : ¬ ∃ T ∈ boolToSet H L (fun _ : {T // T ∈ activeTrees H L p₁ x₀} => false), u ∈ T := by
        rintro ⟨T, hT, _⟩
        simp only [boolToSet, Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Bool.false_eq_true, false_and, exists_false] at hT
      simp only [hemp, ↓reduceIte]
    exact hx2_val.symm

private lemma pairOp_prodMap_right (w : V → ℝ) {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂)
    (f : ListColoring H L → ℝ) (x₀ : ListColoring H L)
    (b₁ : {T // T ∈ activeTrees H L p₁ x₀} → Bool)
    (b₂ : {T // T ∈ activeTrees H L p₂ x₀} → Bool) :
    pairOp H L w p₂ f (prodMap H L hdisj x₀ (b₁, b₂)) =
      BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p₂ x₀} => treeMass w T.1)
        (fun b => f (prodMap H L hdisj x₀ (b₁, b))) b₂ := by
  let x₁ := flipTrees H L p₁ x₀ (boolToSet H L b₁) (boolToSet_subset H L b₁)
  have hact2 : activeTrees H L p₂ x₁ = activeTrees H L p₂ x₀ :=
    (flipTrees_preserves_disjoint_activeTrees H L hdisj x₀ (boolToSet H L b₁)
      (boolToSet_subset H L b₁)).2.2
  refine pairOp_eq_cubeOp_of_cubeMap H L w p₂ f x₀ x₁ hact2 (fun b => prodMap H L hdisj x₀ (b₁, b)) ?_ b₂
  intro b
  apply ListColoring.ext; intro u
  rw [prodMap_val H L hdisj x₀ (b₁, b) u]
  by_cases h2 : ∃ T ∈ activeTrees H L p₂ x₀, u ∈ T
  · have hno1 : ¬ ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T := fun ⟨T₁, hT₁, hu₁⟩ =>
      pairsDisjoint_not_mem_both hdisj (activeTrees_mem_pair H L hT₁ hu₁)
        (activeTrees_mem_pair H L h2.choose_spec.1 h2.choose_spec.2)
    simp only [hno1, h2, ↓reduceDIte]
    have hT0 : h2.choose ∈ activeTrees H L p₂ x₀ := h2.choose_spec.1
    have huT : u ∈ h2.choose := h2.choose_spec.2
    have hT1 : h2.choose ∈ activeTrees H L p₂ x₁ := hact2.symm ▸ hT0
    rw [cubeMap_val_mem H L p₂ x₁ (b ∘ eqSubEquiv hact2) hT1 huT]
    have hx1 : x₁.val u = x₀.val u := by
      dsimp only [x₁, flipTrees]
      have hno1' : ¬ ∃ T ∈ boolToSet H L b₁, u ∈ T := fun ⟨T₁, hT₁, hu₁⟩ =>
        hno1 ⟨T₁, boolToSet_subset H L b₁ hT₁, hu₁⟩
      simp only [hno1', ↓reduceIte]
    have hidx : (b ∘ eqSubEquiv hact2) ⟨h2.choose, hT1⟩ = b ⟨h2.choose, hT0⟩ := rfl
    rw [hx1, hidx]
  · have hno2 : ∀ T ∈ activeTrees H L p₂ x₁, u ∉ T := fun T hT huT => h2 ⟨T, hact2 ▸ hT, huT⟩
    rw [cubeMap_val_not_mem H L p₂ x₁ (b ∘ eqSubEquiv hact2) hno2]
    have hx1_val : x₁.val u =
        if h1 : ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T then
          if b₁ ⟨h1.choose, h1.choose_spec.1⟩ = true then p₁.swap (x₀.val u) else x₀.val u
        else x₀.val u := by
      have hpv := prodMap_val H L hdisj x₀ (b₁, fun _ => false) u
      simp only [h2, ↓reduceDIte] at hpv
      rw [← hpv]; dsimp only [prodMap, x₁, flipTrees]
      have hemp : ¬ ∃ T ∈ boolToSet H L (fun _ : {T // T ∈ activeTrees H L p₂ x₀} => false), u ∈ T := by
        rintro ⟨T, hT, _⟩
        simp only [boolToSet, Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
          Bool.false_eq_true, false_and, exists_false] at hT
      simp only [hemp, ↓reduceIte]
    by_cases h1 : ∃ T ∈ activeTrees H L p₁ x₀, u ∈ T
    · simp only [h1, ↓reduceDIte] at hx1_val ⊢; exact hx1_val.symm
    · simp only [h1, h2, ↓reduceDIte] at hx1_val ⊢; exact hx1_val.symm

private lemma cubeOp_prod_inner_nonneg {ι₁ ι₂ : Type*} [Fintype ι₁] [DecidableEq ι₁]
    [Fintype ι₂] [DecidableEq ι₂]
    (w₁ : ι₁ → ℝ) (hw₁ : ∀ i, 0 < w₁ i) (w₂ : ι₂ → ℝ) (hw₂ : ∀ j, 0 < w₂ j)
    (g : (ι₁ → Bool) × (ι₂ → Bool) → ℝ) :
    0 ≤ ∑ q : (ι₁ → Bool) × (ι₂ → Bool),
      BooleanCube.cubeOp w₁ (fun a => g (a, q.2)) q.1 *
        BooleanCube.cubeOp w₂ (fun b => g (q.1, b)) q.2 := by
  let lam₁ : Finset ι₁ → ℝ := fun I => if hI : I.Nonempty then 1 / I.inf' hI w₁ else 0
  let lam₂ : Finset ι₂ → ℝ := fun J => if hJ : J.Nonempty then 1 / J.inf' hJ w₂ else 0
  have hlam1 : ∀ I, 0 ≤ lam₁ I := fun I => by
    dsimp only [lam₁]; split_ifs with hI
    · obtain ⟨T, _, hmin⟩ := Finset.exists_mem_eq_inf' hI w₁
      have hpos : 0 < I.inf' hI w₁ := hmin ▸ hw₁ T
      positivity
    · rfl
  have hlam2 : ∀ J, 0 ≤ lam₂ J := fun J => by
    dsimp only [lam₂]; split_ifs with hJ
    · obtain ⟨T, _, hmin⟩ := Finset.exists_mem_eq_inf' hJ w₂
      have hpos : 0 < J.inf' hJ w₂ := hmin ▸ hw₂ T
      positivity
    · rfl
  have hpsd := BooleanCube.product_walsh_diag_inner_nonneg lam₁ hlam1 lam₂ hlam2 g
  refine hpsd.trans (le_of_eq ?_)
  apply Finset.sum_congr rfl; intro q _
  have hc1 : ∑ I : Finset ι₁, lam₁ I * (∑ a, g (a, q.2) * BooleanCube.walshNorm I a) * BooleanCube.walshNorm I q.1 =
      BooleanCube.cubeOp w₁ (fun a => g (a, q.2)) q.1 := by
    unfold BooleanCube.cubeOp; apply Finset.sum_congr rfl; intro I _
    dsimp only [lam₁]; split_ifs <;> ring
  have hc2 : ∑ J : Finset ι₂, lam₂ J * (∑ b, g (q.1, b) * BooleanCube.walshNorm J b) * BooleanCube.walshNorm J q.2 =
      BooleanCube.cubeOp w₂ (fun b => g (q.1, b)) q.2 := by
    unfold BooleanCube.cubeOp; apply Finset.sum_congr rfl; intro J _
    dsimp only [lam₂]; split_ifs <;> ring
  dsimp only; rw [hc1, hc2]

/-- Inner product of pair operators for disjoint color pairs is nonnegative! -/
theorem disjoint_pairOp_inner_nonneg (w : V → ℝ) (hwpos : ∀ u, 0 < w u)
    {p₁ p₂ : ColorPair q} (hdisj : pairsDisjoint p₁ p₂) (f : ListColoring H L → ℝ) :
    0 ≤ ∑ x : ListColoring H L, pairOp H L w p₁ f x * pairOp H L w p₂ f x := by
  rw [sum_eq_sum_prodCubes H L hdisj]
  apply Finset.sum_nonneg; intro O hO
  obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
  rw [← Finset.sum_coe_sort (prodCubeOf H L p₁ p₂ x₀)]
  have hsum_eq : ∑ x : {y // y ∈ prodCubeOf H L p₁ p₂ x₀}, pairOp H L w p₁ f x.1 * pairOp H L w p₂ f x.1 =
      ∑ b : ({T // T ∈ activeTrees H L p₁ x₀} → Bool) × ({T // T ∈ activeTrees H L p₂ x₀} → Bool),
        BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p₁ x₀} => treeMass w T.1)
          (fun a => f (prodMap H L hdisj x₀ (a, b.2))) b.1 *
        BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p₂ x₀} => treeMass w T.1)
          (fun b' => f (prodMap H L hdisj x₀ (b.1, b'))) b.2 := by
    refine (Fintype.sum_equiv (prodCubeEquiv H L hdisj x₀) _ _ (fun ⟨b₁, b₂⟩ => ?_)).symm
    change _ = pairOp H L w p₁ f (prodMap H L hdisj x₀ (b₁, b₂)) *
        pairOp H L w p₂ f (prodMap H L hdisj x₀ (b₁, b₂))
    rw [pairOp_prodMap_left H L w hdisj f x₀ b₁ b₂, pairOp_prodMap_right H L w hdisj f x₀ b₁ b₂]
  rw [hsum_eq]
  exact cubeOp_prod_inner_nonneg
    (fun T : {T // T ∈ activeTrees H L p₁ x₀} => treeMass w T.1)
    (fun T => Finset.sum_pos (fun u _ => hwpos u) (activeTrees_nonempty H L T.2))
    (fun T : {T // T ∈ activeTrees H L p₂ x₀} => treeMass w T.1)
    (fun T => Finset.sum_pos (fun u _ => hwpos u) (activeTrees_nonempty H L T.2))
    (fun b => f (prodMap H L hdisj x₀ b))

end DisjointPairs

/-! ### 2. Reduction from `Fin q` to `Fin 3` via color triples -/

section TripleReduction

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

/-- A 3-element subset of `Fin q`. -/
abbrev ColorTriple (q : ℕ) := {t : Finset (Fin q) // t.card = 3}

/-- Canonical bijection `{c : Fin q // c ∈ t.1} ≃ Fin 3` for a color triple `t`. -/
noncomputable def tripleEquiv (t : ColorTriple q) : {c : Fin q // c ∈ t.1} ≃ Fin 3 :=
  Fintype.equivFinOfCardEq (by simp [t.2])

/-- Whether a color pair `p` lies inside a color triple `t`. -/
def pairInTriple (t : ColorTriple q) (p : ColorPair q) : Prop :=
  p.1.1 ∈ t.1 ∧ p.1.2 ∈ t.1

/-- Canonical bijection between pairs inside `t` and `ColorPair 3`. -/
noncomputable def triplePairEquiv (t : ColorTriple q) :
    {p : ColorPair q // pairInTriple t p} ≃ ColorPair 3 where
  toFun p :=
    let a := tripleEquiv t ⟨p.1.1.1, p.2.1⟩
    let b := tripleEquiv t ⟨p.1.1.2, p.2.2⟩
    have hab : a ≠ b := fun h => p.1.ne (congr_arg Subtype.val ((tripleEquiv t).injective h))
    ForestCurvature3.pairOfNe hab
  invFun p3 :=
    let a := ((tripleEquiv t).symm p3.1.1).1
    let b := ((tripleEquiv t).symm p3.1.2).1
    have hab : a ≠ b := fun h => p3.ne ((tripleEquiv t).symm.injective (Subtype.ext h))
    if hlt : a < b then
      ⟨⟨(a, b), hlt⟩, ((tripleEquiv t).symm p3.1.1).2, ((tripleEquiv t).symm p3.1.2).2⟩
    else
      ⟨⟨(b, a), lt_of_le_of_ne (not_lt.mp hlt) hab.symm⟩,
        ((tripleEquiv t).symm p3.1.2).2, ((tripleEquiv t).symm p3.1.1).2⟩
  left_inv p := by
    apply Subtype.ext; apply Subtype.ext
    dsimp only [ForestCurvature3.pairOfNe]
    by_cases h1 : tripleEquiv t ⟨p.1.1.1, p.2.1⟩ < tripleEquiv t ⟨p.1.1.2, p.2.2⟩
    · simp only [h1, ↓reduceDIte, Equiv.symm_apply_apply, p.1.2]
    · simp only [h1, ↓reduceDIte, Equiv.symm_apply_apply, not_lt_of_gt p.1.2]
  right_inv p3 := by
    apply Subtype.ext
    dsimp only [ForestCurvature3.pairOfNe]
    by_cases h1 : ((tripleEquiv t).symm p3.1.1).1 < ((tripleEquiv t).symm p3.1.2).1
    · simp only [h1, ↓reduceDIte, Subtype.coe_eta, Equiv.apply_symm_apply, p3.2]
    · simp only [h1, ↓reduceDIte, Subtype.coe_eta, Equiv.apply_symm_apply, not_lt_of_gt p3.2]

lemma triplePairEquiv_mem (t : ColorTriple q) (p : {p : ColorPair q // pairInTriple t p})
    (c : {c : Fin q // c ∈ t.1}) :
    (triplePairEquiv t p).mem (tripleEquiv t c) ↔ p.1.mem c.1 := by
  simp only [triplePairEquiv, Equiv.coe_fn_mk, ForestCurvature3.pairOfNe, ColorPair.mem]
  split_ifs <;> simp [(tripleEquiv t).injective.eq_iff, Subtype.ext_iff, or_comm]

lemma triplePairEquiv_swap (t : ColorTriple q) (p : {p : ColorPair q // pairInTriple t p})
    (c : {c : Fin q // c ∈ t.1}) (hm : p.1.mem c.1) :
    ((tripleEquiv t).symm ((triplePairEquiv t p).swap (tripleEquiv t c))).1 = p.1.swap c.1 := by
  have h1 : (triplePairEquiv t p).mem (tripleEquiv t c) := (triplePairEquiv_mem t p c).mpr hm
  have h2 : (triplePairEquiv t p).swap (tripleEquiv t c) ≠ tripleEquiv t c :=
    (triplePairEquiv t p).swap_ne_self h1
  have h3 : (triplePairEquiv t p).mem ((triplePairEquiv t p).swap (tripleEquiv t c)) :=
    ((triplePairEquiv t p).mem_swap_iff _).mpr h1
  set d := (tripleEquiv t).symm ((triplePairEquiv t p).swap (tripleEquiv t c)) with hd
  have hdm : p.1.mem d.1 := by
    rw [← triplePairEquiv_mem t p d]; simpa [hd] using h3
  have hdne : d.1 ≠ c.1 := fun heq => h2 (by
    have : d = c := Subtype.ext heq
    rw [hd] at this
    simpa using congr_arg (tripleEquiv t) this)
  rcases hm with h | h <;> rcases hdm with h' | h'
  · exact (hdne (h'.trans h.symm)).elim
  · rw [h, h', p.1.swap_fst]
  · rw [h, h', p.1.swap_snd]
  · exact (hdne (h'.trans h.symm)).elim

/-- Exterior coloring key for a color triple `t`: `none` on vertices colored in `t`, `some c` outside `t`. -/
def extKey (H : MultiGraph V) (L : V → Finset (Fin q)) (t : ColorTriple q)
    (x : ListColoring H L) (v : V) : Option (Fin q) :=
  if x.val v ∈ t.1 then none else some (x.val v)

/-- Induced multigraph on `{v : V // k v = none}`. -/
def inducedGraph (H : MultiGraph V) (k : V → Option (Fin q)) : MultiGraph {v : V // k v = none} where
  edgeMult a b := H.edgeMult a.1 b.1
  symm a b := H.symm a.1 b.1
  loopless a := H.loopless a.1

/-- Induced 3-color lists on `{v : V // k v = none}`. -/
noncomputable def inducedList (L : V → Finset (Fin q)) (t : ColorTriple q)
    (k : V → Option (Fin q)) (u : {v : V // k v = none}) : Finset (Fin 3) :=
  Finset.univ.filter fun a : Fin 3 => ((tripleEquiv t).symm a).1 ∈ L u.1

/-- Embedding `Finset {v : V // k v = none} ↪ Finset V`. -/
def subFinsetEmb (k : V → Option (Fin q)) : Finset {v : V // k v = none} ↪ Finset V :=
  ⟨Finset.map ⟨Subtype.val, Subtype.val_injective⟩, Finset.map_injective _⟩

/-- For a valid exterior key `k = extKey H L t x₀`, colorings with exterior key `k` biject with
3-colorings of `(inducedGraph H k, inducedList L t k)`! -/
noncomputable def tripleFiberEquiv (H : MultiGraph V) (L : V → Finset (Fin q))
    (t : ColorTriple q) (x₀ : ListColoring H L) :
    let k := extKey H L t x₀
    {x : ListColoring H L // extKey H L t x = k} ≃
      ListColoring (inducedGraph H k) (inducedList L t k) := by
  intro k
  have hk_none : ∀ (x : ListColoring H L), extKey H L t x = k →
      ∀ v : V, k v = none → x.val v ∈ t.1 := by
    intro x hx v hv
    have h1 : extKey H L t x v = none := by rw [hx, hv]
    unfold extKey at h1; by_contra hnot; simp [hnot] at h1
  have hk_some : ∀ (x : ListColoring H L), extKey H L t x = k →
      ∀ v : V, k v ≠ none → x.val v = x₀.val v := by
    intro x hx v hv
    have h1 : extKey H L t x v = extKey H L t x₀ v := congr_fun hx v
    have hnot0 : x₀.val v ∉ t.1 := fun hm => hv (by unfold k extKey; simp [hm])
    have hnotx : x.val v ∉ t.1 := fun hm => by
      have : extKey H L t x v = none := by unfold extKey; simp [hm]
      exact hv (h1.symm.trans this)
    unfold extKey at h1; simp only [hnotx, hnot0, ↓reduceIte, Option.some.injEq] at h1; exact h1
  exact
    { toFun := fun x =>
        { val := fun u => tripleEquiv t ⟨x.1.val u.1, hk_none x.1 x.2 u.1 u.2⟩
          mem_list := fun u => by
            simp only [inducedList, Finset.mem_filter, Finset.mem_univ, true_and,
              Equiv.symm_apply_apply]
            exact x.1.mem_list u.1
          proper := fun a b hadj heq =>
            x.1.proper a.1 b.1 hadj (congr_arg Subtype.val ((tripleEquiv t).injective heq)) }
      invFun := fun ζ =>
        ⟨{ val := fun v => if h : k v = none then ((tripleEquiv t).symm (ζ.val ⟨v, h⟩)).1 else x₀.val v
           mem_list := fun v => by
             split_ifs with hv
             · exact (Finset.mem_filter.mp (ζ.mem_list ⟨v, hv⟩)).2
             · exact x₀.mem_list v
           proper := fun a b hadj => by
             split_ifs with ha hb hb
             · intro heq
               exact ζ.proper ⟨a, ha⟩ ⟨b, hb⟩ hadj
                 ((tripleEquiv t).symm.injective (Subtype.ext heq))
             · intro heq
               have hnotb : x₀.val b ∉ t.1 := fun hm => hb (by unfold k extKey; simp [hm])
               exact hnotb (heq ▸ ((tripleEquiv t).symm (ζ.val ⟨a, ha⟩)).2)
             · intro heq
               have hnota : x₀.val a ∉ t.1 := fun hm => ha (by unfold k extKey; simp [hm])
               exact hnota (heq.symm ▸ ((tripleEquiv t).symm (ζ.val ⟨b, hb⟩)).2)
             · exact x₀.proper a b hadj },
         funext fun v => by
           unfold extKey
           by_cases hv : k v = none
           · simp only [hv, ↓reduceDIte, ((tripleEquiv t).symm (ζ.val ⟨v, hv⟩)).2, ↓reduceIte]
           · have hnot : x₀.val v ∉ t.1 := fun hm => hv (by unfold k extKey; simp [hm])
             simp only [hv, ↓reduceDIte, hnot, ↓reduceIte]
             change some (x₀.val v) = if x₀.val v ∈ t.1 then none else some (x₀.val v)
             simp [hnot]⟩
      left_inv := fun x => by
        apply Subtype.ext; apply ListColoring.ext; intro v
        by_cases hv : k v = none
        · simp [hv]
        · simp [hv, hk_some x.1 x.2 v hv]
      right_inv := fun ζ => by
        apply ListColoring.ext; intro u
        simp [u.2] }

/-- For a triple `t` and a coloring `x₀`, the 3-color inequality on the fiber `extKey = extKey x₀`
transfers back to `pairOp` and `cubeCurrent` on `H`! -/
private lemma triple_fiber_ineq (H : MultiGraph V) (L : V → Finset (Fin q))
    (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
    (f : ListColoring H L → ℝ) (t : ColorTriple q) (x₀ : ListColoring H L) :
    let k := extKey H L t x₀
    let Hk := inducedGraph H k
    let Lk := inducedList L t k
    let eF := tripleFiberEquiv H L t x₀
    ∑ p : {p : ColorPair q // pairInTriple t p},
      ∑ x : {x : ListColoring H L // extKey H L t x = k},
        (∑ T : {T // T ∈ activeTrees H L p.1 x.1},
          ((treeSpare Hk Lk (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
            BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x.1 b)) T) /
          ((2 : ℝ) ^ (activeTrees H L p.1 x.1).card) ≤
    2 * ∑ p : {p : ColorPair q // pairInTriple t p},
      ∑ p' ∈ Finset.univ.erase p,
        ∑ x : {x : ListColoring H L // extKey H L t x = k},
          pairOp H L w p.1 f x.1 * pairOp H L w p'.1 f x.1 := by
  intro k Hk Lk eF
  let wk : {v : V // k v = none} → ℝ := fun u => w u.1
  have hwk_pos : ∀ u, 0 < wk u := fun u => hwpos u.1
  have hwk_li : LinearIndependent ℚ wk := hwli.comp Subtype.val Subtype.val_injective
  let fk : ListColoring Hk Lk → ℝ := fun ζ => f (eF.symm ζ).1
  -- Apply the 3-color signed forest curvature theorem to `(Hk, Lk, wk, fk)`!
  have h3 := ForestCurvature3.signed_forest_curvature_three Hk Lk wk hwk_pos hwk_li fk
  -- Expand `2 * ∑ ζ, forestOp Hk Lk wk fk ζ ^ 2` into diagonal + off-diagonal!
  have hwk_inj : ∀ {T₁ T₂ : Finset {v : V // k v = none}}, T₁.Nonempty → T₂.Nonempty →
      treeMass wk T₁ = treeMass wk T₂ → T₁ = T₂ :=
    fun _ _ h => treeMass_injective_of_linearIndependent hwk_li h
  have hexpand : 2 * ∑ ζ : ListColoring Hk Lk, forestOp Hk Lk wk fk ζ ^ 2 =
      2 * ∑ p3 : ColorPair 3, pairWeightedSum Hk Lk wk p3 (fun _ => 1) fk +
      2 * ∑ p3 : ColorPair 3, ∑ p3' ∈ Finset.univ.erase p3,
        ∑ ζ : ListColoring Hk Lk, pairOp Hk Lk wk p3 fk ζ * pairOp Hk Lk wk p3' fk ζ := by
    have hsq : ∀ ζ : ListColoring Hk Lk, forestOp Hk Lk wk fk ζ ^ 2 =
        (∑ p3 : ColorPair 3, pairOp Hk Lk wk p3 fk ζ ^ 2) +
        ∑ p3 : ColorPair 3, ∑ p3' ∈ Finset.univ.erase p3,
          pairOp Hk Lk wk p3 fk ζ * pairOp Hk Lk wk p3' fk ζ := by
      intro ζ; unfold forestOp; rw [sq, Finset.sum_mul]
      have hsplit : ∀ p3 : ColorPair 3,
          pairOp Hk Lk wk p3 fk ζ * (∑ p3' : ColorPair 3, pairOp Hk Lk wk p3' fk ζ) =
            pairOp Hk Lk wk p3 fk ζ ^ 2 +
              ∑ p3' ∈ Finset.univ.erase p3, pairOp Hk Lk wk p3 fk ζ * pairOp Hk Lk wk p3' fk ζ := by
        intro p3
        rw [Finset.mul_sum, ← Finset.add_sum_erase _ _ (Finset.mem_univ p3), sq]
      rw [Finset.sum_congr rfl (fun p3 _ => hsplit p3), Finset.sum_add_distrib]
    simp_rw [hsq, Finset.sum_add_distrib, mul_add]
    congr 1
    · congr 1; rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun p3 _ => pairOp_norm_sq Hk Lk wk hwk_inj p3 fk
    · congr 1; rw [Finset.sum_comm]
      apply Finset.sum_congr rfl; intro p3 _
      rw [Finset.sum_comm]
  have hsub3 : ∑ p3 : ColorPair 3, pairWeightedSum Hk Lk wk p3 (fun T => (treeSpare Hk Lk T : ℝ) - 2) fk ≤
      2 * ∑ p3 : ColorPair 3, ∑ p3' ∈ Finset.univ.erase p3,
        ∑ ζ : ListColoring Hk Lk, pairOp Hk Lk wk p3 fk ζ * pairOp Hk Lk wk p3' fk ζ := by
    have hdiff : ∑ p3 : ColorPair 3, pairWeightedSum Hk Lk wk p3 (fun T => (treeSpare Hk Lk T : ℝ) - 2) fk =
        phi Hk Lk wk fk - 2 * ∑ p3 : ColorPair 3, pairWeightedSum Hk Lk wk p3 (fun _ => 1) fk := by
      unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl; intro p3 _
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl; intro ζ _
      rw [← mul_div_assoc, ← sub_div, Finset.mul_sum, ← Finset.sum_sub_distrib]
      congr 1; apply Finset.sum_congr rfl; intro T _; ring
    linarith
  -- Now relate each pair `p : {p // pairInTriple t p}` and `x : {x // extKey = k}` to `(p3, eF x)`!
  have hmatch : ∀ (p : {p : ColorPair q // pairInTriple t p})
      (x : {x : ListColoring H L // extKey H L t x = k}),
      let p3 := triplePairEquiv t p
      let ζ := eF x
      activeTrees H L p.1 x.1 = (activeTrees Hk Lk p3 ζ).map (subFinsetEmb k) ∧
      pairOp H L w p.1 f x.1 = pairOp Hk Lk wk p3 fk ζ ∧
      (∑ T : {T // T ∈ activeTrees H L p.1 x.1},
        ((treeSpare Hk Lk (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
          BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x.1 b)) T) /
        ((2 : ℝ) ^ (activeTrees H L p.1 x.1).card) =
      (∑ T' : {T' // T' ∈ activeTrees Hk Lk p3 ζ},
        ((treeSpare Hk Lk T'.1 : ℝ) - 2) *
          BooleanCube.cubeCurrent (fun T' => treeMass wk T'.1) (fun b => fk (cubeMap Hk Lk p3 ζ b)) T') /
        ((2 : ℝ) ^ (activeTrees Hk Lk p3 ζ).card) := by
    intro p x p3 ζ
    have hx_in_t : ∀ v : V, p.1.mem (x.1.val v) → k v = none := by
      intro v hpm
      have hvt : x.1.val v ∈ t.1 := by rcases hpm with h | h <;> rw [h] <;> [exact p.2.1; exact p.2.2]
      rw [← x.2]; unfold extKey; simp [hvt]
    have hmem_iff : ∀ u : {v : V // k v = none}, p3.mem (ζ.val u) ↔ p.1.mem (x.1.val u.1) := fun u =>
      triplePairEquiv_mem t p ⟨x.1.val u.1, by
        have h1 : extKey H L t x.1 u.1 = none := by rw [x.2, u.2]
        unfold extKey at h1; by_contra hnot; simp [hnot] at h1⟩
    have hreach_iff : ∀ a b : {v : V // k v = none},
        (pairGraph H L p.1 x.1).Reachable a.1 b.1 ↔ (pairGraph Hk Lk p3 ζ).Reachable a b := by
      intro a b; constructor
      · rintro ⟨wk_p⟩
        have hwalk : ∀ {u₁ u₂ : V} (w : (pairGraph H L p.1 x.1).Walk u₁ u₂),
            ∀ (a' b' : {v : V // k v = none}), u₁ = a'.1 → u₂ = b'.1 →
              (pairGraph Hk Lk p3 ζ).Reachable a' b' := by
          intro u₁ u₂ w
          induction w with
          | nil =>
            intro a' b' h1 h2; have : a' = b' := Subtype.ext (h1.symm.trans h2)
            subst this; exact SimpleGraph.Reachable.refl _
          | @cons u₁ um u₂ hadj w' ih =>
            intro a' b' h1 h2; subst h1
            have hm_k : k um = none := hx_in_t um hadj.2.2
            have hadj' : (pairGraph Hk Lk p3 ζ).Adj a' ⟨um, hm_k⟩ :=
              ⟨hadj.1, (hmem_iff a').mpr hadj.2.1, (hmem_iff ⟨um, hm_k⟩).mpr hadj.2.2⟩
            exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') (ih ⟨um, hm_k⟩ b' rfl h2)
        exact hwalk wk_p a b rfl rfl
      · rintro ⟨wk_p⟩
        induction wk_p with
        | nil => exact SimpleGraph.Reachable.refl _
        | @cons a' b' _ hadj _ ih =>
          have hadj' : (pairGraph H L p.1 x.1).Adj a'.1 b'.1 :=
            ⟨hadj.1, (hmem_iff a').mp hadj.2.1, (hmem_iff b').mp hadj.2.2⟩
          exact SimpleGraph.Reachable.trans (SimpleGraph.Adj.reachable hadj') ih
    have hcomp_eq : ∀ u : {v : V // k v = none}, p.1.mem (x.1.val u.1) →
        compOf H L p.1 x.1 u.1 = subFinsetEmb k (compOf Hk Lk p3 ζ u) := by
      intro u hup; ext v
      simp only [compOf, subFinsetEmb, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map,
        Function.Embedding.coeFn_mk]
      constructor
      · intro hr
        have hvp : p.1.mem (x.1.val v) := mem_compOf_mem_pair H L hup (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hr⟩)
        exact ⟨⟨v, hx_in_t v hvp⟩, (hreach_iff u ⟨v, hx_in_t v hvp⟩).mp hr, rfl⟩
      · rintro ⟨b, hr, rfl⟩; exact (hreach_iff u b).mpr hr
    have hedge_map : ∀ T' : Finset {v : V // k v = none}, H.edgeSum (subFinsetEmb k T') = Hk.edgeSum T' := by
      intro T'; unfold MultiGraph.edgeSum subFinsetEmb; simp [Hk, inducedGraph]
    have hlist_iff : ∀ u : {v : V // k v = none},
        (p3.1.1 ∈ Lk u ∧ p3.1.2 ∈ Lk u) ↔ (p.1.1.1 ∈ L u.1 ∧ p.1.1.2 ∈ L u.1) := by
      intro u
      simp only [Lk, inducedList, Finset.mem_filter, Finset.mem_univ, true_and]
      have h1 : ∀ a : Fin 3, p3.mem a ↔ p.1.mem ((tripleEquiv t).symm a).1 := by
        intro a; have := triplePairEquiv_mem t p ((tripleEquiv t).symm a); simpa using this
      constructor
      · rintro ⟨ha, hb⟩
        have hmem_a : p.1.mem ((tripleEquiv t).symm p3.1.1).1 := (h1 p3.1.1).mp (Or.inl rfl)
        have hmem_b : p.1.mem ((tripleEquiv t).symm p3.1.2).1 := (h1 p3.1.2).mp (Or.inr rfl)
        have hne : ((tripleEquiv t).symm p3.1.1).1 ≠ ((tripleEquiv t).symm p3.1.2).1 := fun heq =>
          p3.ne ((tripleEquiv t).symm.injective (Subtype.ext heq))
        rcases hmem_a with h | h <;> rcases hmem_b with h' | h'
        · exact (hne (h.trans h'.symm)).elim
        · exact ⟨h ▸ ha, h' ▸ hb⟩
        · exact ⟨h' ▸ hb, h ▸ ha⟩
        · exact (hne (h.trans h'.symm)).elim
      · rintro ⟨h1L, h2L⟩
        have hmem_a : p.1.mem ((tripleEquiv t).symm p3.1.1).1 := (h1 p3.1.1).mp (Or.inl rfl)
        have hmem_b : p.1.mem ((tripleEquiv t).symm p3.1.2).1 := (h1 p3.1.2).mp (Or.inr rfl)
        constructor
        · rcases hmem_a with h | h <;> rw [h] <;> assumption
        · rcases hmem_b with h | h <;> rw [h] <;> assumption
    have hcard_map : ∀ T' : Finset {v : V // k v = none}, (subFinsetEmb k T').card = T'.card :=
      fun T' => Finset.card_map _
    have hact_eq : activeTrees H L p.1 x.1 = (activeTrees Hk Lk p3 ζ).map (subFinsetEmb k) := by
      ext T; simp only [Finset.mem_map]; constructor
      · intro hT
        have hcomp := activeTrees_subset_pairComponents H L p.1 x.1 hT
        have hact := (Finset.mem_filter.mp hT).2
        obtain ⟨u, huf, rfl⟩ := Finset.mem_image.mp hcomp
        have hup : p.1.mem (x.1.val u) := (Finset.mem_filter.mp huf).2
        let u' : {v : V // k v = none} := ⟨u, hx_in_t u hup⟩
        refine ⟨compOf Hk Lk p3 ζ u', ?_, (hcomp_eq u' hup).symm⟩
        rw [activeTrees, Finset.mem_filter]
        refine ⟨Finset.mem_image.mpr ⟨u', Finset.mem_filter.mpr ⟨Finset.mem_univ _, (hmem_iff u').mpr hup⟩, rfl⟩, ?_, ?_⟩
        · have h1 := hact.1
          rw [hcomp_eq u' hup, hedge_map, hcard_map] at h1; exact h1
        · intro a ha
          have ha' : a.1 ∈ compOf H L p.1 x.1 u := by
            rw [hcomp_eq u' hup]; exact Finset.mem_map_of_mem _ ha
          exact (hlist_iff a).mpr (hact.2 a.1 ha')
      · rintro ⟨T', hT', rfl⟩
        have hcomp := activeTrees_subset_pairComponents Hk Lk p3 ζ hT'
        have hact := (Finset.mem_filter.mp hT').2
        obtain ⟨u', huf, rfl⟩ := Finset.mem_image.mp hcomp
        have hup : p.1.mem (x.1.val u'.1) := (hmem_iff u').mp (Finset.mem_filter.mp huf).2
        rw [activeTrees, Finset.mem_filter]
        refine ⟨?_, ?_, ?_⟩
        · rw [← hcomp_eq u' hup]
          exact Finset.mem_image.mpr ⟨u'.1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hup⟩, rfl⟩
        · rw [hedge_map, hcard_map]; exact hact.1
        · intro v hv
          obtain ⟨a, ha, rfl⟩ := Finset.mem_map.mp hv
          exact (hlist_iff a).mp (hact.2 a ha)
    let eT : {T' // T' ∈ activeTrees Hk Lk p3 ζ} ≃ {T // T ∈ activeTrees H L p.1 x.1} :=
      Equiv.ofBijective (fun T' => ⟨subFinsetEmb k T'.1, hact_eq ▸ Finset.mem_map_of_mem _ T'.2⟩)
        ⟨fun a b h => Subtype.ext ((subFinsetEmb k).injective (congr_arg Subtype.val h)),
         fun T => by
           have hT_map : T.1 ∈ (activeTrees Hk Lk p3 ζ).map (subFinsetEmb k) := by rw [← hact_eq]; exact T.2
           obtain ⟨T', hT', hEq⟩ := Finset.mem_map.mp hT_map
           exact ⟨⟨T', hT'⟩, Subtype.ext hEq⟩⟩
    have hmass : (fun T' : {T' // T' ∈ activeTrees Hk Lk p3 ζ} => treeMass wk T'.1) =
        (fun T : {T // T ∈ activeTrees H L p.1 x.1} => treeMass w T.1) ∘ eT := by
      ext T'; dsimp only [Function.comp_apply, eT, Equiv.ofBijective_apply]
      unfold treeMass subFinsetEmb; simp [wk]
    have hfunc : (fun b' : {T' // T' ∈ activeTrees Hk Lk p3 ζ} → Bool => fk (cubeMap Hk Lk p3 ζ b')) =
        fun b' => (fun b => f (cubeMap H L p.1 x.1 b)) (b' ∘ eT.symm) := by
      ext b'; dsimp only [fk]; apply congr_arg f
      apply ListColoring.ext; intro v
      dsimp only [eF, tripleFiberEquiv, Equiv.coe_fn_symm_mk]
      by_cases hv : k v = none
      · rw [dif_pos hv]
        let u : {v : V // k v = none} := ⟨v, hv⟩
        by_cases hu : ∃ T' ∈ activeTrees Hk Lk p3 ζ, u ∈ T'
        · obtain ⟨T', hT', huT'⟩ := hu
          have hT_mem : subFinsetEmb k T' ∈ activeTrees H L p.1 x.1 := hact_eq ▸ Finset.mem_map_of_mem _ hT'
          have hv_mem : v ∈ subFinsetEmb k T' := Finset.mem_map_of_mem _ huT'
          rw [cubeMap_val_mem Hk Lk p3 ζ b' hT' huT', cubeMap_val_mem H L p.1 x.1 (b' ∘ eT.symm) hT_mem hv_mem]
          have hidx : (b' ∘ eT.symm) ⟨subFinsetEmb k T', hT_mem⟩ = b' ⟨T', hT'⟩ := by
            have hTe : eT ⟨T', hT'⟩ = ⟨subFinsetEmb k T', hT_mem⟩ := Subtype.ext rfl
            change b' (eT.symm ⟨subFinsetEmb k T', hT_mem⟩) = b' ⟨T', hT'⟩
            rw [← hTe, eT.symm_apply_apply]
          rw [hidx]
          by_cases hb : b' ⟨T', hT'⟩ = true
          · simp only [hb, ↓reduceIte]
            have hpm : p.1.mem (x.1.val u.1) := (hmem_iff u).mp (activeTrees_mem_pair Hk Lk hT' huT')
            exact triplePairEquiv_swap t p ⟨x.1.val u.1, _⟩ hpm
          · rw [if_neg hb, if_neg hb]; simp [ζ, eF, tripleFiberEquiv]; rfl
        · push Not at hu
          have hv_not : ∀ T ∈ activeTrees H L p.1 x.1, v ∉ T := by
            intro T hT hvT
            have hT_map : T ∈ (activeTrees Hk Lk p3 ζ).map (subFinsetEmb k) := by rw [← hact_eq]; exact hT
            obtain ⟨T', hT', rfl⟩ := Finset.mem_map.mp hT_map
            obtain ⟨a, ha, hav⟩ := Finset.mem_map.mp hvT
            have hEq : u = a := Subtype.ext hav.symm
            exact hu T' hT' (hEq ▸ ha)
          rw [cubeMap_val_not_mem Hk Lk p3 ζ b' hu, cubeMap_val_not_mem H L p.1 x.1 (b' ∘ eT.symm) hv_not]
          simp [ζ, eF, tripleFiberEquiv]; rfl
      · rw [dif_neg hv]
        have hv_not : ∀ T ∈ activeTrees H L p.1 x.1, v ∉ T := fun T hT hvT =>
          hv (hx_in_t v (activeTrees_mem_pair H L hT hvT))
        rw [cubeMap_val_not_mem H L p.1 x.1 (b' ∘ eT.symm) hv_not]
        have h1 : extKey H L t x.1 v = extKey H L t x₀ v := congr_fun x.2 v
        have hnot0 : x₀.val v ∉ t.1 := fun hm => hv (by unfold k extKey; simp [hm])
        have hnotx : x.1.val v ∉ t.1 := fun hm => hv (by change extKey H L t x₀ v = none; rw [← h1]; unfold extKey; simp [hm])
        unfold extKey at h1; simp only [hnotx, hnot0, ↓reduceIte, Option.some.injEq] at h1
        exact h1.symm
    refine ⟨hact_eq, ?_, ?_⟩
    · unfold pairOp; symm; rw [hmass, hfunc]
      have hreind := BooleanCube.cubeOp_reindex eT
        (fun T : {T // T ∈ activeTrees H L p.1 x.1} => treeMass w T.1)
        (fun b => f (cubeMap H L p.1 x.1 b)) (fun _ => false)
      rw [hreind]; rfl
    · have hcard_eq : (activeTrees H L p.1 x.1).card = (activeTrees Hk Lk p3 ζ).card := by
        rw [hact_eq, Finset.card_map]
      rw [hcard_eq]; congr 1
      refine (Fintype.sum_equiv eT _ _ (fun T' => ?_)).symm
      have hpre : (eT T').1.preimage Subtype.val Subtype.val_injective.injOn = T'.1 := by
        ext u; simp [eT, subFinsetEmb]
      rw [hpre, hmass, hfunc]
      have hreind := BooleanCube.cubeCurrent_reindex eT
        (fun T : {T // T ∈ activeTrees H L p.1 x.1} => treeMass w T.1)
        (fun b => f (cubeMap H L p.1 x.1 b)) T'
      rw [hreind]
  -- Transfer `hsub3` from `(ColorPair 3, ListColoring Hk Lk)` to `({p // pairInTriple t p}, {x // extKey = k})`!
  have hlhs_eq : ∑ p : {p : ColorPair q // pairInTriple t p},
      ∑ x : {x : ListColoring H L // extKey H L t x = k},
        (∑ T : {T // T ∈ activeTrees H L p.1 x.1},
          ((treeSpare Hk Lk (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
            BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x.1 b)) T) /
          ((2 : ℝ) ^ (activeTrees H L p.1 x.1).card) =
      ∑ p3 : ColorPair 3, pairWeightedSum Hk Lk wk p3 (fun T => (treeSpare Hk Lk T : ℝ) - 2) fk := by
    unfold pairWeightedSum cubeWeightedCurrent
    refine Fintype.sum_equiv (triplePairEquiv t) _ _ (fun p => ?_)
    refine Fintype.sum_equiv eF _ _ (fun x => (hmatch p x).2.2)
  have hrhs_eq : ∑ p : {p : ColorPair q // pairInTriple t p},
      ∑ p' ∈ Finset.univ.erase p,
        ∑ x : {x : ListColoring H L // extKey H L t x = k},
          pairOp H L w p.1 f x.1 * pairOp H L w p'.1 f x.1 =
      ∑ p3 : ColorPair 3, ∑ p3' ∈ Finset.univ.erase p3,
        ∑ ζ : ListColoring Hk Lk, pairOp Hk Lk wk p3 fk ζ * pairOp Hk Lk wk p3' fk ζ := by
    refine Fintype.sum_equiv (triplePairEquiv t) _ _ (fun p => ?_)
    refine Finset.sum_bij (fun p' _ => triplePairEquiv t p')
      (fun p' hp' => Finset.mem_erase.mpr ⟨fun h => (Finset.mem_erase.mp hp').1 ((triplePairEquiv t).injective h),
        Finset.mem_univ _⟩)
      (fun _ _ _ _ h => (triplePairEquiv t).injective h)
      (fun p3' hp3' => ⟨(triplePairEquiv t).symm p3',
        Finset.mem_erase.mpr ⟨fun h => (Finset.mem_erase.mp hp3').1 (by rw [← h, Equiv.apply_symm_apply]),
          Finset.mem_univ _⟩, Equiv.apply_symm_apply _ _⟩)
      (fun p' _ => Fintype.sum_equiv eF _ _ (fun x => by rw [(hmatch p x).2.1, (hmatch p' x).2.1]))
  rw [hlhs_eq, hrhs_eq]; exact hsub3

/-- **Lemma 5.1 (Signed Forest Curvature)** for arbitrary number of colors `q : ℕ`, finite loopless
multigraph `H`, arbitrary color lists `L`, and positive `ℚ`-linearly independent site masses `w`! -/
theorem signed_forest_curvature (H : MultiGraph V) (L : V → Finset (Fin q))
    (w : V → ℝ) (hwpos : ∀ u, 0 < w u) (hwli : LinearIndependent ℚ w)
    (f : ListColoring H L → ℝ) :
    phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 := by
  have hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂ :=
    fun _ _ h => treeMass_injective_of_linearIndependent hwli h
  -- Step 1: Expand `2 * ‖forestOp f‖^2` and reduce to `∑ p, pairWeightedSum (treeSpare - 2) ≤ 2 * ∑_{p ≠ p'} ⟨G_p f, G_{p'} f⟩`.
  have hgoal_iff : phi H L w f ≤ 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 ↔
      ∑ p : ColorPair q, pairWeightedSum H L w p (fun T => (treeSpare H L T : ℝ) - 2) f ≤
        2 * ∑ p : ColorPair q, ∑ p' ∈ Finset.univ.erase p,
          ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x := by
    have hexpand : 2 * ∑ x : ListColoring H L, forestOp H L w f x ^ 2 =
        2 * ∑ p : ColorPair q, pairWeightedSum H L w p (fun _ => 1) f +
        2 * ∑ p : ColorPair q, ∑ p' ∈ Finset.univ.erase p,
          ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x := by
      have hsq : ∀ x : ListColoring H L, forestOp H L w f x ^ 2 =
          (∑ p : ColorPair q, pairOp H L w p f x ^ 2) +
          ∑ p : ColorPair q, ∑ p' ∈ Finset.univ.erase p, pairOp H L w p f x * pairOp H L w p' f x := by
        intro x; unfold forestOp; rw [sq, Finset.sum_mul]
        have hsplit : ∀ p : ColorPair q,
            pairOp H L w p f x * (∑ p' : ColorPair q, pairOp H L w p' f x) =
              pairOp H L w p f x ^ 2 +
                ∑ p' ∈ Finset.univ.erase p, pairOp H L w p f x * pairOp H L w p' f x := by
          intro p; rw [Finset.mul_sum, ← Finset.add_sum_erase _ _ (Finset.mem_univ p), sq]
        rw [Finset.sum_congr rfl (fun p _ => hsplit p), Finset.sum_add_distrib]
      simp_rw [hsq, Finset.sum_add_distrib, mul_add]
      congr 1
      · congr 1; rw [Finset.sum_comm]
        exact Finset.sum_congr rfl fun p _ => pairOp_norm_sq H L w hw_inj p f
      · congr 1; rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro p _; rw [Finset.sum_comm]
    have hdiff : ∑ p : ColorPair q, pairWeightedSum H L w p (fun T => (treeSpare H L T : ℝ) - 2) f =
        phi H L w f - 2 * ∑ p : ColorPair q, pairWeightedSum H L w p (fun _ => 1) f := by
      unfold phi pairPhi pairWeightedSum cubeWeightedCurrent
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl; intro p _
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl; intro x _
      rw [← mul_div_assoc, ← sub_div, Finset.mul_sum, ← Finset.sum_sub_distrib]
      congr 1; apply Finset.sum_congr rfl; intro T _; ring
    rw [hexpand, hdiff]; constructor <;> intro h <;> linarith
  rw [hgoal_iff]
  -- Step 2: Sum `triple_fiber_ineq` over all color triples `t : ColorTriple q` and all exterior keys `k`!
  have htriple_sum :
      ∑ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p}, ∑ x : ListColoring H L,
        (∑ T : {T // T ∈ activeTrees H L p.1 x},
          ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
            (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
            BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x b)) T) /
          ((2 : ℝ) ^ (activeTrees H L p.1 x).card) ≤
      2 * ∑ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p},
        ∑ p' ∈ Finset.univ.erase p, ∑ x : ListColoring H L,
          pairOp H L w p.1 f x * pairOp H L w p'.1 f x := by
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum; intro t _
    let K := Finset.univ.image (extKey H L t)
    have hfib : ∀ G : ListColoring H L → ℝ,
        ∑ x : ListColoring H L, G x =
          ∑ k ∈ K, ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => extKey H L t x = k), G x :=
      fun G => (Finset.sum_fiberwise_of_maps_to (fun x _ => Finset.mem_image_of_mem _ (Finset.mem_univ x)) G).symm
    have hlhs_k : ∑ p : {p : ColorPair q // pairInTriple t p}, ∑ x : ListColoring H L,
          (∑ T : {T // T ∈ activeTrees H L p.1 x},
            ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
              (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
              BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x b)) T) /
            ((2 : ℝ) ^ (activeTrees H L p.1 x).card) =
        ∑ k ∈ K, ∑ p : {p : ColorPair q // pairInTriple t p},
          ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => extKey H L t x = k),
            (∑ T : {T // T ∈ activeTrees H L p.1 x},
              ((treeSpare (inducedGraph H k) (inducedList L t k)
                (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
                BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x b)) T) /
              ((2 : ℝ) ^ (activeTrees H L p.1 x).card) := by
      conv_lhs => arg 2; ext p; rw [hfib]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl; intro k _
      apply Finset.sum_congr rfl; intro p _
      apply Finset.sum_congr rfl; intro x hx
      have hkx : extKey H L t x = k := (Finset.mem_filter.mp hx).2
      subst hkx; rfl
    have hrhs_k : ∑ p : {p : ColorPair q // pairInTriple t p},
          ∑ p' ∈ Finset.univ.erase p, ∑ x : ListColoring H L,
            pairOp H L w p.1 f x * pairOp H L w p'.1 f x =
        ∑ k ∈ K, ∑ p : {p : ColorPair q // pairInTriple t p},
          ∑ p' ∈ Finset.univ.erase p,
            ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => extKey H L t x = k),
              pairOp H L w p.1 f x * pairOp H L w p'.1 f x := by
      conv_lhs => arg 2; ext p; arg 2; ext p'; rw [hfib]
      conv_lhs => arg 2; ext p; rw [Finset.sum_comm]
      rw [Finset.sum_comm]
    rw [hlhs_k, hrhs_k, Finset.mul_sum]
    apply Finset.sum_le_sum; intro k hk
    obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hk
    have hfi := triple_fiber_ineq H L w hwpos hwli f t x₀
    have hsub_eq : ∀ G : ListColoring H L → ℝ,
        ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => extKey H L t x = extKey H L t x₀), G x =
          ∑ x : {x : ListColoring H L // extKey H L t x = extKey H L t x₀}, G x.1 := fun G => by
      rw [← Finset.sum_subtype (Finset.univ.filter (fun x : ListColoring H L => extKey H L t x = extKey H L t x₀))
        (fun _ => by simp)]
    simp_rw [hsub_eq]; exact hfi
  -- Step 3: Identify LHS of `htriple_sum` with `∑ p, pairWeightedSum H L w p (treeSpare - 2) f`!
  have hlhs_ident :
      ∑ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p}, ∑ x : ListColoring H L,
        (∑ T : {T // T ∈ activeTrees H L p.1 x},
          ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
            (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
            BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p.1 x b)) T) /
          ((2 : ℝ) ^ (activeTrees H L p.1 x).card) =
      ∑ p : ColorPair q, pairWeightedSum H L w p (fun T => (treeSpare H L T : ℝ) - 2) f := by
    -- Reorder `∑ t, ∑ p ⊆ t, ∑ x` to `∑ p, ∑ x, ∑ c ∉ p`!
    have hpair_triples : ∀ (p : ColorPair q) (x : ListColoring H L) (T : Finset V),
        T ∈ activeTrees H L p x →
        ∑ t ∈ Finset.univ.filter (fun t : ColorTriple q => pairInTriple t p),
          ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
            (T.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) =
          (treeSpare H L T : ℝ) - 2 := by
      intro p x T hT
      have hne_T : T.Nonempty := activeTrees_nonempty H L hT
      have hact := (Finset.mem_filter.mp hT).2
      -- Biject `{t : ColorTriple q // pairInTriple t p}` with `{c : Fin q // ¬ p.mem c}` via `c ↦ insert c {p.1.1, p.1.2}`!
      have hcard_ins : ∀ c : Fin q, ¬ p.mem c → (insert c ({p.1.1, p.1.2} : Finset (Fin q))).card = 3 := by
        intro c hnc
        have hnot : c ∉ ({p.1.1, p.1.2} : Finset (Fin q)) := by
          simp only [Finset.mem_insert, Finset.mem_singleton]; exact hnc
        rw [Finset.card_insert_of_notMem hnot, Finset.card_pair p.ne]
      have hbij : ∑ t ∈ Finset.univ.filter (fun t : ColorTriple q => pairInTriple t p),
            ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
              (T.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) =
          ∑ c ∈ Finset.univ.filter (fun c : Fin q => ¬ p.mem c),
            (((∑ i ∈ T, if c ∈ L i then (1 : ℕ) else 0 : ℕ) : ℝ) -
             ((∑ i ∈ T, ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult i j else 0 : ℕ) : ℝ)) := by
        refine Finset.sum_bij (fun t ht => by
            -- The unique third color in `t.1 \ {p.1.1, p.1.2}`!
            have hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ t.1 := by
              have hp := (Finset.mem_filter.mp ht).2
              intro a ha; rcases Finset.mem_insert.mp ha with rfl | ha'
              · exact hp.1
              · exact Finset.mem_singleton.mp ha' ▸ hp.2
            have hcard1 : (t.1 \ {p.1.1, p.1.2}).card = 1 := by
              rw [Finset.card_sdiff_of_subset hsub, t.2, Finset.card_pair p.ne]
            exact (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose)
          ?_ ?_ ?_ ?_
        · intro t ht
          have hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ t.1 := by
            have hp := (Finset.mem_filter.mp ht).2
            intro a ha; rcases Finset.mem_insert.mp ha with rfl | ha'
            · exact hp.1
            · exact Finset.mem_singleton.mp ha' ▸ hp.2
          have hcard1 : (t.1 \ {p.1.1, p.1.2}).card = 1 := by
            rw [Finset.card_sdiff_of_subset hsub, t.2, Finset.card_pair p.ne]
          have hmem := (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose_spec
          rw [Finset.mem_filter]; refine ⟨Finset.mem_univ _, ?_⟩
          have hnot := (Finset.mem_sdiff.mp hmem).2
          unfold ColorPair.mem; simpa only [Finset.mem_insert, Finset.mem_singleton] using hnot
        · intro t₁ ht₁ t₂ ht₂ hceq
          have hteq : ∀ (t : ColorTriple q) (ht : t ∈ Finset.univ.filter (fun t : ColorTriple q => pairInTriple t p)),
              let hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ t.1 := by
                have hp := (Finset.mem_filter.mp ht).2
                intro a ha; rcases Finset.mem_insert.mp ha with rfl | ha'
                · exact hp.1
                · exact Finset.mem_singleton.mp ha' ▸ hp.2
              let hcard1 : (t.1 \ {p.1.1, p.1.2}).card = 1 := by
                rw [Finset.card_sdiff_of_subset hsub, t.2, Finset.card_pair p.ne]
              t.1 = insert ((Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose) {p.1.1, p.1.2} := by
            intro t ht hsub hcard1
            have hmem := (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose_spec
            have hsin : t.1 \ {p.1.1, p.1.2} = {(Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose} :=
              Finset.eq_singleton_iff_unique_mem.mpr ⟨hmem, fun a ha => by
                obtain ⟨b, hb⟩ := Finset.card_eq_one.mp hcard1
                have hb1 : (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose = b :=
                  Finset.mem_singleton.mp (by rw [← hb]; exact hmem)
                have hb2 : a = b := Finset.mem_singleton.mp (by rw [← hb]; exact ha)
                exact hb2.trans hb1.symm⟩
            ext a; by_cases ha : a ∈ ({p.1.1, p.1.2} : Finset (Fin q))
            · simp [ha, hsub ha]
            · simp only [Finset.mem_insert, ha, or_false]
              rw [← Finset.mem_singleton, ← hsin, Finset.mem_sdiff]; simp [ha]
          apply Subtype.ext; rw [hteq t₁ ht₁, hteq t₂ ht₂, hceq]
        · intro c hc
          have hnc : ¬ p.mem c := (Finset.mem_filter.mp hc).2
          let t : ColorTriple q := ⟨insert c {p.1.1, p.1.2}, hcard_ins c hnc⟩
          have ht : t ∈ Finset.univ.filter (fun t : ColorTriple q => pairInTriple t p) :=
            Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simp [t, pairInTriple]⟩
          refine ⟨t, ht, ?_⟩
          have hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ t.1 := fun a ha => Finset.mem_insert_of_mem ha
          have hcard1 : (t.1 \ {p.1.1, p.1.2}).card = 1 := by
            rw [Finset.card_sdiff_of_subset hsub, t.2, Finset.card_pair p.ne]
          have hmem := (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose_spec
          have h1 := (Finset.mem_sdiff.mp hmem).1
          have h2 := (Finset.mem_sdiff.mp hmem).2
          exact (Finset.mem_insert.mp h1).resolve_right h2
        · intro t ht
          have hp_in : pairInTriple t p := (Finset.mem_filter.mp ht).2
          have hsub : ({p.1.1, p.1.2} : Finset (Fin q)) ⊆ t.1 := fun a ha => by
            rcases Finset.mem_insert.mp ha with rfl | ha'
            · exact hp_in.1
            · exact Finset.mem_singleton.mp ha' ▸ hp_in.2
          have hcard1 : (t.1 \ {p.1.1, p.1.2}).card = 1 := by
            rw [Finset.card_sdiff_of_subset hsub, t.2, Finset.card_pair p.ne]
          set c := (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose with hc_def
          have hc_mem : c ∈ t.1 \ {p.1.1, p.1.2} :=
            (Finset.card_pos.mp (by omega : 0 < (t.1 \ {p.1.1, p.1.2}).card)).choose_spec
          have hct : c ∈ t.1 := (Finset.mem_sdiff.mp hc_mem).1
          have hcnot : ¬ p.mem c := by
            have := (Finset.mem_sdiff.mp hc_mem).2
            unfold ColorPair.mem; simpa only [Finset.mem_insert, Finset.mem_singleton] using this
          have ht_eq : t.1 = insert c {p.1.1, p.1.2} := by
            have hsin : t.1 \ {p.1.1, p.1.2} = {c} := Finset.eq_singleton_iff_unique_mem.mpr ⟨hc_mem, fun a ha => by
              obtain ⟨b, hb⟩ := Finset.card_eq_one.mp hcard1
              have hb1 := Finset.mem_singleton.mp (hb ▸ hc_mem)
              have hb2 := Finset.mem_singleton.mp (hb ▸ ha)
              exact hb2.trans hb1.symm⟩
            ext a; by_cases ha : a ∈ ({p.1.1, p.1.2} : Finset (Fin q))
            · simp [ha, hsub ha]
            · simp only [Finset.mem_insert, ha, or_false]
              rw [← Finset.mem_singleton, ← hsin, Finset.mem_sdiff]; simp [ha]
          -- Compute `treeSpare (inducedGraph H k) (inducedList L t k) T_k - 2` directly!
          let k := extKey H L t x
          let Hk := inducedGraph H k
          let Lk := inducedList L t k
          let Tk : Finset {v : V // k v = none} := T.preimage Subtype.val Subtype.val_injective.injOn
          have hT_sub_k : ∀ i ∈ T, k i = none := fun i hi => by
            have hpm : p.mem (x.val i) := activeTrees_mem_pair H L hT hi
            have hit : x.val i ∈ t.1 := by rcases hpm with h | h <;> rw [h] <;> [exact hp_in.1; exact hp_in.2]
            unfold k extKey; simp [hit]
          have hTk_map : Tk.map ⟨Subtype.val, Subtype.val_injective⟩ = T := by
            ext i; simp only [Tk, Finset.mem_map, Finset.mem_preimage, Function.Embedding.coeFn_mk]
            exact ⟨fun ⟨a, ha, h⟩ => h ▸ ha, fun hi => ⟨⟨i, hT_sub_k i hi⟩, hi, rfl⟩⟩
          have hTk_card : Tk.card = T.card := by rw [← Finset.card_map ⟨Subtype.val, Subtype.val_injective⟩, hTk_map]
          have hTk_edge : Hk.edgeSum Tk = 2 * (Tk.card - 1) := by
            have he : Hk.edgeSum Tk = H.edgeSum T := by
              rw [← hTk_map]; unfold MultiGraph.edgeSum; simp [Hk, inducedGraph]
            rw [he, hTk_card]; exact hact.1
          have hTk_list : ∀ u ∈ Tk, (Lk u).card = 2 + if c ∈ L u.1 then 1 else 0 := by
            intro u hu
            have huT : u.1 ∈ T := Finset.mem_preimage.mp hu
            have hL12 := hact.2 u.1 huT
            have hcard_eq : (Lk u).card = ((L u.1) ∩ t.1).card := by
              unfold Lk inducedList
              refine Finset.card_bij (fun a _ => ((tripleEquiv t).symm a).1)
                (fun a ha => Finset.mem_inter.mpr ⟨(Finset.mem_filter.mp ha).2, ((tripleEquiv t).symm a).2⟩)
                (fun _ _ _ _ h => (tripleEquiv t).symm.injective (Subtype.ext h))
                (fun a ha => ⟨tripleEquiv t ⟨a, (Finset.mem_inter.mp ha).2⟩,
                  Finset.mem_filter.mpr ⟨Finset.mem_univ _, by simpa using (Finset.mem_inter.mp ha).1⟩, by simp⟩)
            rw [hcard_eq, ht_eq]
            have hinter : L u.1 ∩ insert c {p.1.1, p.1.2} =
                if c ∈ L u.1 then insert c {p.1.1, p.1.2} else {p.1.1, p.1.2} := by
              ext a; by_cases hcu : c ∈ L u.1 <;> simp only [hcu, ↓reduceIte, Finset.mem_inter,
                Finset.mem_insert, Finset.mem_singleton]
              · refine ⟨fun h => h.2, fun h => ⟨?_, h⟩⟩
                rcases h with rfl | rfl | rfl
                · exact hcu
                · exact hL12.1
                · exact hL12.2
              · constructor
                · rintro ⟨haL, rfl | h1 | h2⟩
                  · exact (hcu haL).elim
                  · exact Or.inl h1
                  · exact Or.inr h2
                · rintro (rfl | rfl)
                  · exact ⟨hL12.1, Or.inr (Or.inl rfl)⟩
                  · exact ⟨hL12.2, Or.inr (Or.inr rfl)⟩
            rw [hinter]; split_ifs
            · rw [hcard_ins c hcnot]
            · rw [Finset.card_pair p.ne]
          have hTk_deg : ∀ u ∈ Tk, Hk.deg u = (∑ u' ∈ Tk, Hk.edgeMult u u') + ∑ u' ∈ Tkᶜ, Hk.edgeMult u u' := by
            intro u _; unfold MultiGraph.deg
            rw [← Finset.sum_union disjoint_compl_right, Finset.union_compl]
          have hsum_list : ∑ u ∈ Tk, (Lk u).card = 2 * Tk.card + ∑ i ∈ T, if c ∈ L i then 1 else 0 := by
            rw [Finset.sum_congr rfl hTk_list, Finset.sum_add_distrib, Finset.sum_const, smul_eq_mul, mul_comm]
            congr 1; rw [← hTk_map, Finset.sum_map]; rfl
          have hsum_bdry : ∑ u ∈ Tk, ∑ u' ∈ Tkᶜ, Hk.edgeMult u u' =
              ∑ i ∈ T, ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult i j else 0 := by
            conv_rhs => arg 1; rw [← hTk_map]
            rw [Finset.sum_map]; apply Finset.sum_congr rfl; intro u hu
            have huT : u.1 ∈ T := Finset.mem_preimage.mp hu
            -- Every `j ∈ Tᶜ` with `H.edgeMult u.1 j > 0` has `¬ p.mem (x.val j)` (by closure of `T`)!
            have hT_closed : ∀ j ∈ Tᶜ, H.edgeMult u.1 j ≠ 0 → ¬ p.mem (x.val j) := by
              intro j hj hpos hjp
              have hcomp := activeTrees_subset_pairComponents H L p x hT
              have hjT := mem_pairComponents_closed H L hcomp huT (Nat.pos_of_ne_zero hpos) hjp
              exact (Finset.mem_compl.mp hj) hjT
            -- `u' ∈ Tkᶜ` corresponds to `j ∈ Tᶜ` with `x.val j ∈ t.1` (hence `x.val j = c` if `H.edgeMult u.1 j > 0`)!
            have hfilt_eq : ∑ j ∈ Tᶜ, (if x.val j = c then H.edgeMult u.1 j else 0) =
                ∑ j ∈ Tᶜ.filter (fun j => x.val j ∈ t.1), H.edgeMult u.1 j := by
              rw [Finset.sum_filter]; apply Finset.sum_congr rfl; intro j hj
              by_cases he : H.edgeMult u.1 j = 0
              · simp [he]
              · have hnotp := hT_closed j hj he
                have hiff : x.val j ∈ t.1 ↔ x.val j = c := by
                  rw [ht_eq, Finset.mem_insert]; simp only [Finset.mem_insert, Finset.mem_singleton]
                  exact ⟨fun h => h.resolve_right hnotp, Or.inl⟩
                simp [hiff]
            change ∑ u' ∈ Tkᶜ, Hk.edgeMult u u' = ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult u.1 j else 0
            rw [hfilt_eq]
            refine Finset.sum_bij (fun u' _ => u'.1)
              (fun u' hu' => Finset.mem_filter.mpr ⟨Finset.mem_compl.mpr fun hm => (Finset.mem_compl.mp hu') (Finset.mem_preimage.mpr hm),
                by have h1 := u'.2; unfold k extKey at h1; by_contra hn; simp [hn] at h1⟩)
              (fun _ _ _ _ h => Subtype.ext h)
              (fun j hj => by
                have hjT : j ∉ T := Finset.mem_compl.mp (Finset.mem_filter.mp hj).1
                have hjt : x.val j ∈ t.1 := (Finset.mem_filter.mp hj).2
                have hkj : k j = none := by unfold k extKey; simp [hjt]
                exact ⟨⟨j, hkj⟩, Finset.mem_compl.mpr fun hm => hjT (Finset.mem_preimage.mp hm), rfl⟩)
              (fun _ _ => rfl)
          have hsum_deg : ∑ u ∈ Tk, Hk.deg u =
              2 * (Tk.card - 1) + ∑ i ∈ T, ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult i j else 0 := by
            rw [Finset.sum_congr rfl hTk_deg, Finset.sum_add_distrib, hsum_bdry]
            exact congrArg (· + _) hTk_edge
          have hcard1 : 1 ≤ Tk.card := by rw [hTk_card]; exact Finset.card_pos.mpr hne_T
          have hint : treeSpare Hk Lk Tk - 2 =
              ((∑ i ∈ T, if c ∈ L i then (1 : ℕ) else 0 : ℕ) : ℤ) -
              ((∑ i ∈ T, ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult i j else 0 : ℕ) : ℤ) := by
            unfold treeSpare spare
            simp only [Finset.sum_sub_distrib, ← Nat.cast_sum]
            rw [hsum_list, hsum_deg]; omega
          have hcast : ((treeSpare Hk Lk Tk : ℝ) - 2) = ((treeSpare Hk Lk Tk - 2 : ℤ) : ℝ) := by push_cast; ring
          rw [hcast, hint]; push_cast; rfl
      rw [hbij, Finset.sum_sub_distrib]
      have h1 : ∑ c ∈ Finset.univ.filter (fun c : Fin q => ¬ p.mem c),
            ((∑ i ∈ T, if c ∈ L i then (1 : ℕ) else 0 : ℕ) : ℝ) =
          ((∑ i ∈ T, ((L i).filter fun c => ¬ p.mem c).card : ℕ) : ℝ) := by
        norm_cast; rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro i _
        rw [← Finset.card_filter, Finset.filter_filter]
        congr 1; ext c; simp [and_comm]
      have h2 : ∑ c ∈ Finset.univ.filter (fun c : Fin q => ¬ p.mem c),
            ((∑ i ∈ T, ∑ j ∈ Tᶜ, if x.val j = c then H.edgeMult i j else 0 : ℕ) : ℝ) =
          ((∑ i ∈ T, ∑ j ∈ Tᶜ, H.edgeMult i j : ℕ) : ℝ) := by
        norm_cast; rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro i hi
        rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro j hj
        by_cases he : H.edgeMult i j = 0
        · simp [he]
        · have hnotp : ¬ p.mem (x.val j) := by
            intro hjp
            have hcomp := activeTrees_subset_pairComponents H L p x hT
            exact (Finset.mem_compl.mp hj) (mem_pairComponents_closed H L hcomp hi (Nat.pos_of_ne_zero he) hjp)
          rw [Finset.sum_eq_single (x.val j)]
          · simp
          · intro c _ hne; simp [hne.symm]
          · intro h; exact (h (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hnotp⟩)).elim
      rw [h1, h2]
      have hsp := activeTree_spare_sub_two H L hT
      have hcast : (treeSpare H L T : ℝ) - 2 = ((treeSpare H L T - 2 : ℤ) : ℝ) := by push_cast; ring
      rw [hcast, hsp]; push_cast; rfl
    -- Now reindex `∑ t, ∑ p ⊆ t` to `∑ p, ∑ t ⊇ p`!
    have hreord : ∀ F : ColorTriple q → ColorPair q → ℝ,
        ∑ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p}, F t p.1 =
          ∑ p : ColorPair q, ∑ t ∈ Finset.univ.filter (fun t : ColorTriple q => pairInTriple t p), F t p := by
      intro F
      have h1 : ∀ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p}, F t p.1 =
          ∑ p : ColorPair q, if pairInTriple t p then F t p else 0 := fun t => by
        rw [← Finset.sum_subtype (Finset.univ.filter (pairInTriple t)) (fun _ => by simp), Finset.sum_filter]
      simp_rw [h1]; rw [Finset.sum_comm]
      apply Finset.sum_congr rfl; intro p _
      rw [Finset.sum_filter]
    rw [hreord (fun t p => ∑ x : ListColoring H L,
      (∑ T : {T // T ∈ activeTrees H L p x},
        ((treeSpare (inducedGraph H (extKey H L t x)) (inducedList L t (extKey H L t x))
          (T.1.preimage Subtype.val Subtype.val_injective.injOn) : ℝ) - 2) *
          BooleanCube.cubeCurrent (fun T => treeMass w T.1) (fun b => f (cubeMap H L p x b)) T) /
        ((2 : ℝ) ^ (activeTrees H L p x).card))]
    unfold pairWeightedSum cubeWeightedCurrent
    apply Finset.sum_congr rfl; intro p _
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro x _
    rw [← Finset.sum_div]; congr 1
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro T _
    rw [← Finset.sum_mul, hpair_triples p x T.1 T.2]
  -- Step 4: Identify RHS of `htriple_sum` with `2 * ∑_{p, p' intersecting} ⟨G_p f, G_{p'} f⟩`!
  have hrhs_ident :
      ∑ t : ColorTriple q, ∑ p : {p : ColorPair q // pairInTriple t p},
        ∑ p' ∈ Finset.univ.erase p, ∑ x : ListColoring H L,
          pairOp H L w p.1 f x * pairOp H L w p'.1 f x =
      ∑ p : ColorPair q, ∑ p' ∈ (Finset.univ.erase p).filter (fun p' => ¬ pairsDisjoint p p'),
        ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x := by
    have h1 : ∀ t : ColorTriple q,
        ∑ p : {p : ColorPair q // pairInTriple t p}, ∑ p' ∈ Finset.univ.erase p,
          ∑ x : ListColoring H L, pairOp H L w p.1 f x * pairOp H L w p'.1 f x =
        ∑ p : ColorPair q, ∑ p' ∈ Finset.univ.erase p,
          if pairInTriple t p ∧ pairInTriple t p' then
            ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x
          else 0 := by
      intro t
      have ha : ∀ p : {p : ColorPair q // pairInTriple t p},
          ∑ p' ∈ Finset.univ.erase p, ∑ x : ListColoring H L, pairOp H L w p.1 f x * pairOp H L w p'.1 f x =
          ∑ p' ∈ Finset.univ.erase p.1,
            if pairInTriple t p' then ∑ x : ListColoring H L, pairOp H L w p.1 f x * pairOp H L w p' f x else 0 := by
        intro p; rw [← Finset.sum_filter]
        refine Finset.sum_bij (fun p' _ => p'.1)
          (fun p' hp' => Finset.mem_filter.mpr ⟨Finset.mem_erase.mpr ⟨fun h => (Finset.mem_erase.mp hp').1 (Subtype.ext h),
            Finset.mem_univ _⟩, p'.2⟩)
          (fun _ _ _ _ h => Subtype.ext h)
          (fun p' hp' => ⟨⟨p', (Finset.mem_filter.mp hp').2⟩,
            Finset.mem_erase.mpr ⟨fun h => (Finset.mem_erase.mp (Finset.mem_filter.mp hp').1).1 (congr_arg Subtype.val h),
              Finset.mem_univ _⟩, rfl⟩)
          (fun _ _ => rfl)
      simp_rw [ha]
      rw [← Finset.sum_subtype (Finset.univ.filter (pairInTriple t)) (fun _ => by simp)
        (fun p => ∑ p' ∈ Finset.univ.erase p, if pairInTriple t p' then ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x else 0),
        Finset.sum_filter]
      apply Finset.sum_congr rfl; intro p _
      by_cases hp : pairInTriple t p
      · simp [hp]
      · simp [hp]
    simp_rw [h1]; rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro p _
    rw [Finset.sum_comm, Finset.sum_filter]
    apply Finset.sum_congr rfl; intro p' hp'
    have hne : p' ≠ p := (Finset.mem_erase.mp hp').1
    by_cases hdisj : pairsDisjoint p p'
    · -- Disjoint pairs cannot both lie in a 3-element set `t`!
      rw [if_neg (not_not.mpr hdisj)]
      apply Finset.sum_eq_zero; intro t _
      have hnot : ¬ (pairInTriple t p ∧ pairInTriple t p') := by
        rintro ⟨hp1, hp2⟩
        have hsub : ({p.1.1, p.1.2} ∪ {p'.1.1, p'.1.2} : Finset (Fin q)) ⊆ t.1 := by
          intro a ha; rcases Finset.mem_union.mp ha with h | h
          · rcases Finset.mem_insert.mp h with rfl | h'; exact hp1.1; exact Finset.mem_singleton.mp h' ▸ hp1.2
          · rcases Finset.mem_insert.mp h with rfl | h'; exact hp2.1; exact Finset.mem_singleton.mp h' ▸ hp2.2
        have hdj : Disjoint ({p.1.1, p.1.2} : Finset (Fin q)) {p'.1.1, p'.1.2} := by
          rw [Finset.disjoint_left]; intro a ha1 ha2
          exact pairsDisjoint_not_mem_both hdisj (by simpa [ColorPair.mem] using ha1) (by simpa [ColorPair.mem] using ha2)
        have hc := Finset.card_le_card hsub
        rw [Finset.card_union_of_disjoint hdj, Finset.card_pair p.ne, Finset.card_pair p'.ne, t.2] at hc
        omega
      simp [hnot]
    · -- Intersecting distinct pairs `p ≠ p'` lie in a UNIQUE 3-element set `t₀ = {p.1.1, p.1.2} ∪ {p'.1.1, p'.1.2}`!
      rw [if_pos hdisj]
      have hcard3 : ({p.1.1, p.1.2} ∪ {p'.1.1, p'.1.2} : Finset (Fin q)).card = 3 := by
        have hnotall : ¬ ({p'.1.1, p'.1.2} : Finset (Fin q)) ⊆ {p.1.1, p.1.2} := by
          intro hsub; apply hne
          have h1 : p.mem p'.1.1 := by simpa [ColorPair.mem] using hsub (Finset.mem_insert_self _ _)
          have h2 : p.mem p'.1.2 := by simpa [ColorPair.mem] using hsub (Finset.mem_insert_of_mem (Finset.mem_singleton_self _))
          apply Subtype.ext; apply Prod.ext
          · rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2
            · exact (p'.ne (h1.trans h2.symm)).elim
            · exact h1
            · exfalso; have := p.2; have := p'.2; rw [h1, h2] at this; exact lt_asymm this ‹_›
            · exact (p'.ne (h1.trans h2.symm)).elim
          · rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2
            · exact (p'.ne (h1.trans h2.symm)).elim
            · exact h2
            · exfalso; have := p.2; have := p'.2; rw [h1, h2] at this; exact lt_asymm this ‹_›
            · exact (p'.ne (h1.trans h2.symm)).elim
        have hlt2 : (({p.1.1, p.1.2} : Finset (Fin q)) ∩ {p'.1.1, p'.1.2}).card < 2 := by
          by_contra hge; push Not at hge
          have heq : ({p.1.1, p.1.2} : Finset (Fin q)) ∩ {p'.1.1, p'.1.2} = {p'.1.1, p'.1.2} :=
            Finset.eq_of_subset_of_card_le Finset.inter_subset_right (by rw [Finset.card_pair p'.ne]; exact hge)
          exact hnotall (heq ▸ Finset.inter_subset_left)
        have hpos : 0 < (({p.1.1, p.1.2} : Finset (Fin q)) ∩ {p'.1.1, p'.1.2}).card := by
          rw [Finset.card_pos]
          unfold pairsDisjoint at hdisj; push Not at hdisj
          by_cases h1 : p.mem p'.1.1
          · exact ⟨p'.1.1, Finset.mem_inter.mpr ⟨by simpa [ColorPair.mem] using h1, Finset.mem_insert_self _ _⟩⟩
          · exact ⟨p'.1.2, Finset.mem_inter.mpr ⟨by simpa [ColorPair.mem] using hdisj h1,
              Finset.mem_insert_of_mem (Finset.mem_singleton_self _)⟩⟩
        have hadd := Finset.card_union_add_card_inter ({p.1.1, p.1.2} : Finset (Fin q)) {p'.1.1, p'.1.2}
        rw [Finset.card_pair p.ne, Finset.card_pair p'.ne] at hadd; omega
      let t₀ : ColorTriple q := ⟨{p.1.1, p.1.2} ∪ {p'.1.1, p'.1.2}, hcard3⟩
      rw [Finset.sum_eq_single t₀]
      · have hcond : pairInTriple t₀ p ∧ pairInTriple t₀ p' := by simp [t₀, pairInTriple]
        simp [hcond]
      · intro t _ htne
        have hnot : ¬ (pairInTriple t p ∧ pairInTriple t p') := by
          rintro ⟨hp1, hp2⟩; apply htne; apply Subtype.ext
          have hsub : t₀.1 ⊆ t.1 := by
            intro a ha; rcases Finset.mem_union.mp ha with h | h
            · rcases Finset.mem_insert.mp h with rfl | h'; exact hp1.1; exact Finset.mem_singleton.mp h' ▸ hp1.2
            · rcases Finset.mem_insert.mp h with rfl | h'; exact hp2.1; exact Finset.mem_singleton.mp h' ▸ hp2.2
          exact (Finset.eq_of_subset_of_card_le hsub (by rw [t₀.2, t.2])).symm
        simp [hnot]
      · intro h; exact (h (Finset.mem_univ _)).elim
  -- Step 5: Combine `htriple_sum` with `disjoint_pairOp_inner_nonneg`!
  rw [hlhs_ident, hrhs_ident] at htriple_sum
  refine htriple_sum.trans (mul_le_mul_of_nonneg_left ?_ (by norm_num))
  apply Finset.sum_le_sum; intro p _
  rw [← Finset.sum_filter_add_sum_filter_not (Finset.univ.erase p) (fun p' => ¬ pairsDisjoint p p')]
  have hdisj_nn : 0 ≤ ∑ p' ∈ (Finset.univ.erase p).filter (fun p' => ¬ ¬ pairsDisjoint p p'),
      ∑ x : ListColoring H L, pairOp H L w p f x * pairOp H L w p' f x :=
    Finset.sum_nonneg fun p' hp' =>
      disjoint_pairOp_inner_nonneg H L w hwpos (not_not.mp (Finset.mem_filter.mp hp').2) f
  linarith

end TripleReduction

end ForestCurvature
end Mod_ForestCurvature

section Mod_OneSiteAndInduction

open scoped BigOperators Classical
open MultigraphColoring

namespace OneSiteAndInduction

/-! ### 1. SimpleGraph to MultiGraph bridge, Nonemptiness, and Single-Site Connectivity -/

section SimpleGraphBridge

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

/-- Convert a `SimpleGraph V` to a loopless `MultiGraph V` with edge multiplicities in `{0, 1}`. -/
noncomputable def ofSimpleGraph (G : SimpleGraph V) : MultiGraph V where
  edgeMult u v := if G.Adj u v then 1 else 0
  symm u v := by simp [G.adj_comm]
  loopless u := by simp [G.loopless.irrefl u]

lemma ofSimpleGraph_adj (G : SimpleGraph V) (u v : V) :
    (ofSimpleGraph G).adj u v ↔ G.Adj u v := by
  unfold MultiGraph.adj ofSimpleGraph
  by_cases h : G.Adj u v <;> simp [h]

lemma ofSimpleGraph_deg (G : SimpleGraph V) (v : V) :
    (ofSimpleGraph G).deg v = G.degree v := by
  unfold MultiGraph.deg ofSimpleGraph
  rw [SimpleGraph.degree, SimpleGraph.neighborFinset_def]
  have h1 : ∑ w : V, (if G.Adj v w then (1 : ℕ) else 0) = (Finset.univ.filter (G.Adj v)).card := by
    rw [Finset.card_filter]
  rw [h1]
  congr 1
  ext w
  simp [SimpleGraph.mem_neighborSet]

lemma spare_ofSimpleGraph (G : SimpleGraph V) (L : V → Finset (Fin q)) (v : V) :
    spare (ofSimpleGraph G) L v = ((L v).card : ℤ) - (G.degree v : ℤ) := by
  unfold spare; rw [ofSimpleGraph_deg]

lemma degree_add_two_le_of_two_le_spare {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (h : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v) (v : V) :
    G.degree v + 2 ≤ (L v).card := by
  have hv := h v
  rw [spare_ofSimpleGraph] at hv
  omega

/-- Induced simple graph on `V \ {v}`. -/
def delSG (G : SimpleGraph V) (v : V) : SimpleGraph {u : V // u ≠ v} where
  Adj a b := G.Adj a.1 b.1
  symm := ⟨fun _ _ h => h.symm⟩
  loopless := ⟨fun a => G.loopless.irrefl a.1⟩

lemma delSG_degree_add (G : SimpleGraph V) (v : V) (a : {u : V // u ≠ v}) :
    (delSG G v).degree a + (if G.Adj a.1 v then 1 else 0) = G.degree a.1 := by
  rw [← ofSimpleGraph_deg (delSG G v) a, ← ofSimpleGraph_deg G a.1]
  unfold MultiGraph.deg ofSimpleGraph
  dsimp only [delSG]
  rw [← Finset.add_sum_erase Finset.univ (fun w => if G.Adj a.1 w then (1 : ℕ) else 0) (Finset.mem_univ v),
    add_comm]
  congr 1
  refine Finset.sum_bij (fun b _ => b.1)
    (fun b _ => Finset.mem_erase.mpr ⟨b.2, Finset.mem_univ _⟩)
    (fun _ _ _ _ h => Subtype.ext h)
    (fun w hw => ⟨⟨w, (Finset.mem_erase.mp hw).1⟩, Finset.mem_univ _, rfl⟩)
    (fun _ _ => rfl)

lemma delSG_degree_le (G : SimpleGraph V) (v : V) (a : {u : V // u ≠ v}) :
    (delSG G v).degree a ≤ G.degree a.1 := by
  have := delSG_degree_add G v a; omega

/-- Pinned color lists on `V \ {v}` after fixing vertex `v` to color `c`. -/
noncomputable def pinListSG (G : SimpleGraph V) (L : V → Finset (Fin q)) (v : V) (c : Fin q)
    (a : {u : V // u ≠ v}) : Finset (Fin q) :=
  if G.Adj a.1 v then (L a.1).erase c else L a.1

lemma spare_pinListSG_ge {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (h : ∀ u, 2 ≤ spare (ofSimpleGraph G) L u) (v : V) (c : Fin q) (a : {u : V // u ≠ v}) :
    2 ≤ spare (ofSimpleGraph (delSG G v)) (pinListSG G L v c) a := by
  rw [spare_ofSimpleGraph]
  have hdeg := delSG_degree_add G v a
  have hsp := degree_add_two_le_of_two_le_spare h a.1
  unfold pinListSG
  by_cases hadj : G.Adj a.1 v
  · simp only [hadj, ↓reduceIte] at hdeg ⊢
    have her : (L a.1).card ≤ ((L a.1).erase c).card + 1 := by
      by_cases hm : c ∈ L a.1
      · rw [Finset.card_erase_of_mem hm]; have := Finset.card_pos.mpr ⟨c, hm⟩; omega
      · rw [Finset.erase_eq_of_notMem hm]; omega
    omega
  · simp only [hadj, ↓reduceIte] at hdeg ⊢
    omega

lemma spare_delSG_unpinned_ge {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (h : ∀ u, 2 ≤ spare (ofSimpleGraph G) L u) (v : V) (a : {u : V // u ≠ v}) :
    2 ≤ spare (ofSimpleGraph (delSG G v)) (fun u => L u.1) a := by
  rw [spare_ofSimpleGraph]
  have hle := delSG_degree_le G v a
  have hsp := degree_add_two_le_of_two_le_spare h a.1
  omega

/-- Every simple graph with `≥ 2` spare colors at every vertex admits a proper list coloring. -/
lemma listColoring_nonempty {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (h : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v) :
    Nonempty (ListColoring (ofSimpleGraph G) L) := by
  suffices ∀ (n : ℕ) (W : Type) [Fintype W] [DecidableEq W]
      (G : SimpleGraph W) (L : W → Finset (Fin q)),
      Fintype.card W = n → (∀ v, 2 ≤ spare (ofSimpleGraph G) L v) →
      Nonempty (ListColoring (ofSimpleGraph G) L) by
    exact this (Fintype.card V) V G L rfl h
  intro n
  induction n with
  | zero =>
    intro W _ _ G L hcard _
    haveI : IsEmpty W := Fintype.card_eq_zero_iff.mp hcard
    exact ⟨{ val := fun v => (IsEmpty.false v).elim
             mem_list := fun v => (IsEmpty.false v).elim
             proper := fun u => (IsEmpty.false u).elim }⟩
  | succ n ih =>
    intro W _ _ G L hcard hsp
    have hpos : 0 < Fintype.card W := by omega
    obtain ⟨v⟩ := Fintype.card_pos_iff.mp hpos
    have hcard' : Fintype.card {u : W // u ≠ v} = n := by
      rw [Fintype.card_subtype_compl, Fintype.card_subtype_eq]; omega
    obtain ⟨y⟩ := ih {u : W // u ≠ v} (delSG G v) (fun u => L u.1) hcard' (spare_delSG_unpinned_ge hsp v)
    let forb : Finset (Fin q) :=
      (Finset.univ.filter fun u : {u : W // u ≠ v} => G.Adj v u.1).image y.val
    have hforb_le : forb.card ≤ G.degree v := by
      calc forb.card
          ≤ (Finset.univ.filter fun u : {u : W // u ≠ v} => G.Adj v u.1).card := Finset.card_image_le
        _ ≤ (G.neighborFinset v).card := by
            refine Finset.card_le_card_of_injOn Subtype.val ?_ Subtype.val_injective.injOn
            intro u hu
            simp only [Finset.mem_coe, Finset.mem_filter, Finset.mem_univ, true_and] at hu
            simp only [Finset.mem_coe, SimpleGraph.mem_neighborFinset]
            exact hu
        _ = G.degree v := rfl
    have hlt : forb.card < (L v).card := by
      have := degree_add_two_le_of_two_le_spare hsp v; omega
    obtain ⟨c, hcL, hc_not⟩ := Finset.exists_mem_notMem_of_card_lt_card hlt
    refine ⟨{
      val := fun u => if hu : u = v then c else y.val ⟨u, hu⟩
      mem_list := fun u => by
        by_cases hu : u = v
        · subst hu; simpa using hcL
        · simp only [hu, ↓reduceDIte]; exact y.mem_list ⟨u, hu⟩
      proper := fun a b hadj => by
        rw [ofSimpleGraph_adj] at hadj
        by_cases ha : a = v
        · subst ha
          have hb : b ≠ a := hadj.ne.symm
          simp only [↓reduceDIte, hb]
          intro heq
          apply hc_not
          refine Finset.mem_image.mpr ⟨⟨b, hb⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hadj⟩, heq.symm⟩
        · by_cases hb : b = v
          · subst hb
            simp only [ha, ↓reduceDIte]
            intro heq
            apply hc_not
            refine Finset.mem_image.mpr ⟨⟨a, ha⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hadj.symm⟩, heq⟩
          · simp only [ha, hb, ↓reduceDIte]
            exact y.proper ⟨a, ha⟩ ⟨b, hb⟩ ((ofSimpleGraph_adj (delSG G v) ⟨a, ha⟩ ⟨b, hb⟩).mpr hadj)
    }⟩

/-- Single-site recoloring step: two list colorings agree off a single vertex. -/
def SingleSiteStep (H : MultiGraph V) (L : V → Finset (Fin q)) (x y : ListColoring H L) : Prop :=
  ∃ v : V, ∀ u : V, u ≠ v → x.val u = y.val u

/-- Connectivity via single-site recoloring steps. -/
def SingleSiteReach (H : MultiGraph V) (L : V → Finset (Fin q)) :
    ListColoring H L → ListColoring H L → Prop :=
  Relation.ReflTransGen (SingleSiteStep H L)

/-- Update a single vertex `v` to color `c` in a list coloring of `ofSimpleGraph G`. -/
def updateColoring {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (x : ListColoring (ofSimpleGraph G) L) (v : V) (c : Fin q)
    (hcL : c ∈ L v) (hcN : ∀ w : V, G.Adj v w → c ≠ x.val w) :
    ListColoring (ofSimpleGraph G) L where
  val := Function.update x.val v c
  mem_list := fun u => by
    by_cases hu : u = v
    · subst hu; simp [hcL]
    · simp [hu, x.mem_list u]
  proper := fun a b hadj => by
    rw [ofSimpleGraph_adj] at hadj
    by_cases ha : a = v
    · subst ha
      have hb : b ≠ a := hadj.ne.symm
      simp only [Function.update_self, Function.update_of_ne hb]
      exact hcN b hadj
    · by_cases hb : b = v
      · subst hb
        simp only [Function.update_self, Function.update_of_ne ha]
        exact (hcN a hadj.symm).symm
      · simp only [Function.update_of_ne ha, Function.update_of_ne hb]
        exact x.proper a b ((ofSimpleGraph_adj G a b).mpr hadj)

/-- At `≥ 2` spare colors per vertex on a simple graph, any two proper list colorings are
connected by a sequence of single-site recolorings! -/
lemma singleSite_connected {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (h : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (x y : ListColoring (ofSimpleGraph G) L) :
    SingleSiteReach (ofSimpleGraph G) L x y := by
  suffices ∀ (n : ℕ) (W : Type) [Fintype W] [DecidableEq W]
      (G : SimpleGraph W) (L : W → Finset (Fin q)),
      Fintype.card W = n → (∀ v, 2 ≤ spare (ofSimpleGraph G) L v) →
      ∀ x y : ListColoring (ofSimpleGraph G) L, SingleSiteReach (ofSimpleGraph G) L x y by
    exact this (Fintype.card V) V G L rfl h x y
  intro n
  induction n with
  | zero =>
    intro W _ _ G L hcard _ x y
    haveI : IsEmpty W := Fintype.card_eq_zero_iff.mp hcard
    have : x = y := ListColoring.ext fun v => (IsEmpty.false v).elim
    subst this; exact Relation.ReflTransGen.refl
  | succ n ih =>
    intro W _ _ G L hcard hsp x y
    have hpos : 0 < Fintype.card W := by omega
    obtain ⟨v⟩ := Fintype.card_pos_iff.mp hpos
    have hcard' : Fintype.card {u : W // u ≠ v} = n := by
      rw [Fintype.card_subtype_compl, Fintype.card_subtype_eq]; omega
    let restrict : ListColoring (ofSimpleGraph G) L →
        ListColoring (ofSimpleGraph (delSG G v)) (fun u => L u.1) := fun z =>
      { val := fun u => z.val u.1
        mem_list := fun u => z.mem_list u.1
        proper := fun a b hadj =>
          z.proper a.1 b.1 ((ofSimpleGraph_adj G a.1 b.1).mpr ((ofSimpleGraph_adj (delSG G v) a b).mp hadj)) }
    have hreach' : SingleSiteReach (ofSimpleGraph (delSG G v)) (fun u => L u.1) (restrict x) (restrict y) :=
      ih {u : W // u ≠ v} (delSG G v) (fun u => L u.1) hcard' (spare_delSG_unpinned_ge hsp v)
        (restrict x) (restrict y)
    -- Lift any `SingleSiteReach` path on `G - v` starting at `restrict x` to a path on `G`!
    have hlift : ∀ w' : ListColoring (ofSimpleGraph (delSG G v)) (fun u => L u.1),
        SingleSiteReach (ofSimpleGraph (delSG G v)) (fun u => L u.1) (restrict x) w' →
        ∃ z : ListColoring (ofSimpleGraph G) L,
          SingleSiteReach (ofSimpleGraph G) L x z ∧ restrict z = w' := by
      intro w' hr
      induction hr with
      | refl => exact ⟨x, Relation.ReflTransGen.refl, rfl⟩
      | @tail a' b' _ hstep ih_lift =>
        obtain ⟨z₁, hxz₁, hz₁_eq⟩ := ih_lift
        obtain ⟨u₀, hu₀⟩ := hstep
        let c_new : Fin q := b'.val u₀
        have hc_new_L : c_new ∈ L u₀.1 := b'.mem_list u₀
        -- First ensure `z₁.val v ≠ c_new` (or recolor `v` to a color `c₃ ∈ L v` avoiding `c_new` and `N(v)`).
        have hstep_v : ∃ z₂ : ListColoring (ofSimpleGraph G) L,
            SingleSiteReach (ofSimpleGraph G) L x z₂ ∧ restrict z₂ = a' ∧
            (G.Adj v u₀.1 → z₂.val v ≠ c_new) := by
          by_cases hconf : G.Adj v u₀.1 → z₁.val v ≠ c_new
          · exact ⟨z₁, hxz₁, hz₁_eq, hconf⟩
          · -- Need a fresh color `c₃ ∈ L v` outside `insert c_new ((G.neighborFinset v).image z₁.val)`!
            let forb : Finset (Fin q) := insert c_new ((G.neighborFinset v).image z₁.val)
            have hforb_le : forb.card ≤ G.degree v + 1 := by
              calc forb.card
                  ≤ ((G.neighborFinset v).image z₁.val).card + 1 := Finset.card_insert_le _ _
                _ ≤ (G.neighborFinset v).card + 1 := Nat.add_le_add_right Finset.card_image_le 1
                _ = G.degree v + 1 := rfl
            have hlt : forb.card < (L v).card := by
              have := degree_add_two_le_of_two_le_spare hsp v; omega
            obtain ⟨c₃, hc₃L, hc₃_not⟩ := Finset.exists_mem_notMem_of_card_lt_card hlt
            have hc₃_ne : c₃ ≠ c_new := fun heq => hc₃_not (heq ▸ Finset.mem_insert_self _ _)
            have hc₃_N : ∀ w : W, G.Adj v w → c₃ ≠ z₁.val w := fun w hadj heq =>
              hc₃_not (Finset.mem_insert_of_mem (Finset.mem_image.mpr
                ⟨w, (SimpleGraph.mem_neighborFinset G v w).mpr hadj, heq.symm⟩))
            let z₂ := updateColoring z₁ v c₃ hc₃L hc₃_N
            have h12 : SingleSiteStep (ofSimpleGraph G) L z₁ z₂ :=
              ⟨v, fun u hu => by simp [z₂, updateColoring, hu]⟩
            have hz₂_rest : restrict z₂ = a' := by
              rw [← hz₁_eq]; apply ListColoring.ext; intro u
              simp [restrict, z₂, updateColoring, u.2]
            exact ⟨z₂, Relation.ReflTransGen.tail hxz₁ h12, hz₂_rest, fun _ => by simp [z₂, updateColoring, hc₃_ne]⟩
        obtain ⟨z₂, hxz₂, hz₂_eq, hv_ok⟩ := hstep_v
        -- Now recolor `u₀.1` to `c_new`!
        have hc_new_N : ∀ w : W, G.Adj u₀.1 w → c_new ≠ z₂.val w := by
          intro w hadj
          by_cases hw : w = v
          · subst hw; exact (hv_ok hadj.symm).symm
          · have hw_ne : (⟨w, hw⟩ : {u : W // u ≠ v}) ≠ u₀ := fun h => hadj.ne (congr_arg Subtype.val h).symm
            have hval : z₂.val w = b'.val ⟨w, hw⟩ := by
              have h1 : z₂.val w = a'.val ⟨w, hw⟩ := congr_arg (fun ζ => ζ.val ⟨w, hw⟩) hz₂_eq
              rw [h1, hu₀ ⟨w, hw⟩ hw_ne]
            rw [hval]
            exact b'.proper u₀ ⟨w, hw⟩ ((ofSimpleGraph_adj (delSG G v) u₀ ⟨w, hw⟩).mpr hadj)
        let z₃ := updateColoring z₂ u₀.1 c_new hc_new_L hc_new_N
        have h23 : SingleSiteStep (ofSimpleGraph G) L z₂ z₃ :=
          ⟨u₀.1, fun u hu => by simp [z₃, updateColoring, hu]⟩
        have hz₃_rest : restrict z₃ = b' := by
          apply ListColoring.ext; intro u
          by_cases hu : u = u₀
          · subst hu; simp [restrict, z₃, updateColoring, c_new]
          · have hne : u.1 ≠ u₀.1 := fun h => hu (Subtype.ext h)
            have h1 : z₂.val u.1 = a'.val u := congr_arg (fun ζ => ζ.val u) hz₂_eq
            simp [restrict, z₃, updateColoring, hne, h1, hu₀ u hu]
        exact ⟨z₃, Relation.ReflTransGen.tail hxz₂ h23, hz₃_rest⟩
    obtain ⟨z, hxz, hz_eq⟩ := hlift (restrict y) hreach'
    have hzy : SingleSiteStep (ofSimpleGraph G) L z y :=
      ⟨v, fun u hu => congr_arg (fun ζ => ζ.val ⟨u, hu⟩) hz_eq⟩
    exact Relation.ReflTransGen.tail hxz hzy

private def pairOfNe {q : ℕ} {a b : Fin q} (h : a ≠ b) : ColorPair q :=
  if hlt : a < b then ⟨(a, b), hlt⟩
  else ⟨(b, a), lt_of_le_of_ne (not_lt.mp hlt) h.symm⟩

/-- A function with zero `forestOp` quadratic form on a simple graph with `≥ 2` spare colors per
vertex must be constant! -/
lemma const_of_forestOp_inner_eq_zero {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (hsp : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (w : V → ℝ) (hwpos : ∀ v, 0 < w v) (hwli : LinearIndependent ℚ w)
    (f : ListColoring (ofSimpleGraph G) L → ℝ)
    (hzero : ∑ x, f x * forestOp (ofSimpleGraph G) L w f x = 0) :
    ∀ x y, f x = f y := by
  let H := ofSimpleGraph G
  have hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂ :=
    fun _ _ h => treeMass_injective_of_linearIndependent hwli h
  have hcur_zero : ∀ p : ColorPair q, ∀ i : V, pairCurrent H L w p f i = 0 := by
    have h1 : ∑ i : V, w i * totalCurrent H L w f i = 0 := by
      rw [← forestOp_inner H L w hw_inj f]; exact hzero
    have htot : ∀ i : V, totalCurrent H L w f i = 0 := fun i => by
      have hnn : ∀ j ∈ Finset.univ, 0 ≤ w j * totalCurrent H L w f j := fun j _ =>
        mul_nonneg (hwpos j).le (totalCurrent_nonneg H L w f j)
      have hi := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp h1 i (Finset.mem_univ i)
      exact (mul_eq_zero.mp hi).resolve_left (hwpos i).ne'
    intro p i
    have h2 : ∑ p' : ColorPair q, pairCurrent H L w p' f i = 0 := htot i
    exact (Finset.sum_eq_zero_iff_of_nonneg fun p' _ => pairCurrent_nonneg H L w p' f i).mp h2 p (Finset.mem_univ p)
  -- First show `SingleSiteStep H L x y → f x = f y`.
  have hstep : ∀ x y : ListColoring H L, SingleSiteStep H L x y → f x = f y := by
    intro x y ⟨v, hv⟩
    by_cases heq : x.val v = y.val v
    · have hxy : x = y := ListColoring.ext fun u => by
        by_cases hu : u = v; subst hu; exact heq; exact hv u hu
      rw [hxy]
    · let p : ColorPair q := pairOfNe heq
      have hxv : p.mem (x.val v) := by
        unfold p pairOfNe ColorPair.mem; split_ifs <;> simp
      have hyv : p.mem (y.val v) := by
        unfold p pairOfNe ColorPair.mem; split_ifs <;> simp
      have hswap : p.swap (x.val v) = y.val v := by
        unfold p pairOfNe ColorPair.swap
        by_cases hlt : x.val v < y.val v <;> simp [hlt, heq, Ne.symm heq]
      -- `{v}` is an active singleton tree in `activeTrees H L p x`!
      have hcomp_v : compOf H L p x v = {v} := by
        ext u; simp only [compOf, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
        constructor
        · rintro ⟨wk⟩
          cases wk with
          | nil => rfl
          | @cons _ w _ hadj _ =>
            exfalso
            have hne_wv : w ≠ v := fun h => by
              subst h; exact Nat.ne_of_gt hadj.1 (H.loopless w)
            rcases hadj.2.2 with h1 | h2
            · unfold p pairOfNe at h1; split_ifs at h1
              · exact x.proper v w hadj.1 h1.symm
              · exact y.proper v w hadj.1 (by rw [hv w hne_wv] at h1; exact h1.symm)
            · unfold p pairOfNe at h2; split_ifs at h2
              · exact y.proper v w hadj.1 (by rw [hv w hne_wv] at h2; exact h2.symm)
              · exact x.proper v w hadj.1 h2.symm
        · rintro rfl; exact SimpleGraph.Reachable.refl _
      have hv_act : ({v} : Finset V) ∈ activeTrees H L p x := by
        rw [activeTrees, Finset.mem_filter]
        refine ⟨Finset.mem_image.mpr ⟨v, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hxv⟩, hcomp_v⟩, ?_, ?_⟩
        · unfold MultiGraph.edgeSum; simp [H.loopless v]
        · intro u hu; rw [Finset.mem_singleton.mp hu]
          unfold p pairOfNe
          split_ifs
          · exact ⟨x.mem_list v, y.mem_list v⟩
          · exact ⟨y.mem_list v, x.mem_list v⟩
      -- Since `∑ x', f x' * pairOp H L w p f x' = ∑ i, w i * pairCurrent H L w p f i = 0`,
      -- the quadratic form of `cubeOp` on the cube `cubeOf H L p x` is 0!
      have hpair_zero : ∑ x' : ListColoring H L, f x' * pairOp H L w p f x' = 0 := by
        rw [pairOp_inner H L w hw_inj p f]
        exact Finset.sum_eq_zero fun i _ => by rw [hcur_zero p i, mul_zero]
      have hcube_zero : ∑ b : {T // T ∈ activeTrees H L p x} → Bool,
          f (cubeMap H L p x b) *
            BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p x} => treeMass w T.1)
              (fun b' => f (cubeMap H L p x b')) b = 0 := by
        have hcube_nn : ∀ O ∈ cubes H L p, 0 ≤ ∑ z ∈ O, f z * pairOp H L w p f z := by
          intro O hO
          obtain ⟨z₀, _, rfl⟩ := Finset.mem_image.mp hO
          rw [sum_cubeOf_eq_sum_bool H L p z₀]
          have heq_s : ∑ b : {T // T ∈ activeTrees H L p z₀} → Bool,
              f (cubeMap H L p z₀ b) * pairOp H L w p f (cubeMap H L p z₀ b) =
              ∑ b : {T // T ∈ activeTrees H L p z₀} → Bool,
                f (cubeMap H L p z₀ b) *
                  BooleanCube.cubeOp (fun T : {T // T ∈ activeTrees H L p z₀} => treeMass w T.1)
                    (fun b' => f (cubeMap H L p z₀ b')) b :=
            Finset.sum_congr rfl fun b _ => by rw [pairOp_cubeMap]
          rw [heq_s, BooleanCube.cubeOp_inner (fun T => treeMass w T.1)
            (fun T₁ T₂ h => Subtype.ext (hw_inj (activeTrees_nonempty H L T₁.2) (activeTrees_nonempty H L T₂.2) h))]
          refine Finset.sum_nonneg fun T _ => mul_nonneg (Finset.sum_nonneg fun u _ => (hwpos u).le) ?_
          unfold BooleanCube.cubeCurrent
          exact Finset.sum_nonneg fun I _ => by split_ifs <;> positivity
        rw [sum_eq_sum_cubes H L p] at hpair_zero
        have hOx := (Finset.sum_eq_zero_iff_of_nonneg hcube_nn).mp hpair_zero
          (cubeOf H L p x) (Finset.mem_image_of_mem _ (Finset.mem_univ x))
        rw [sum_cubeOf_eq_sum_bool H L p x] at hOx
        simpa only [pairOp_cubeMap] using hOx
      -- All nonempty Walsh coefficients of `g := f ∘ cubeMap H L p x` vanish, so `g` is constant!
      let ι := {T // T ∈ activeTrees H L p x}
      let W : ι → ℝ := fun T => treeMass w T.1
      let g : (ι → Bool) → ℝ := fun b => f (cubeMap H L p x b)
      have hquad : ∑ b : ι → Bool, g b * BooleanCube.cubeOp W g b =
          ∑ I : Finset ι, if hI : I.Nonempty then
            (1 / I.inf' hI W) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) ^ 2 else 0 := by
        have hpush : ∀ b : ι → Bool, g b * BooleanCube.cubeOp W g b =
            ∑ I : Finset ι, g b * (if hI : I.Nonempty then
              (∑ a : ι → Bool, g a * BooleanCube.walshNorm I a) / I.inf' hI W * BooleanCube.walshNorm I b else 0) :=
          fun b => Finset.mul_sum _ _ _
        simp_rw [hpush]
        rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro I _
        split_ifs with hI
        · have h1 : ∑ b : ι → Bool, g b * ((∑ a : ι → Bool, g a * BooleanCube.walshNorm I a) /
              I.inf' hI W * BooleanCube.walshNorm I b) =
              ((∑ a : ι → Bool, g a * BooleanCube.walshNorm I a) / I.inf' hI W) *
                (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) := by
            rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro b _; ring
          rw [h1]; ring
        · simp
      rw [hquad] at hcube_zero
      have hwalsh_zero : ∀ I : Finset ι, I.Nonempty → ∑ b : ι → Bool, g b * BooleanCube.walshNorm I b = 0 := by
        intro I hI
        have hnn : ∀ J : Finset ι, J ∈ Finset.univ → 0 ≤ if hJ : J.Nonempty then
            (1 / J.inf' hJ W) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm J b) ^ 2 else 0 := by
          intro J _; split_ifs with hJ
          · obtain ⟨T, _, hmin⟩ := Finset.exists_mem_eq_inf' hJ W
            have hpos : 0 < J.inf' hJ W := hmin ▸ Finset.sum_pos (fun u _ => hwpos u) (activeTrees_nonempty H L T.2)
            positivity
          · rfl
        have hterm := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hcube_zero I (Finset.mem_univ I)
        simp only [hI, ↓reduceDIte] at hterm
        obtain ⟨T, _, hmin⟩ := Finset.exists_mem_eq_inf' hI W
        have hpos : 0 < I.inf' hI W := hmin ▸ Finset.sum_pos (fun u _ => hwpos u) (activeTrees_nonempty H L T.2)
        have hsq : (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) ^ 2 = 0 :=
          (mul_eq_zero.mp hterm).resolve_left (by positivity)
        exact sq_eq_zero_iff.mp hsq
      have hg_const : ∀ b₁ b₂ : ι → Bool, g b₁ = g b₂ := fun b₁ b₂ => by
        have hexp : ∀ b : ι → Bool, g b = (∑ a : ι → Bool, g a * BooleanCube.walshNorm ∅ a) *
            BooleanCube.walshNorm ∅ b := fun b => by
          rw [BooleanCube.walshNorm_expansion g b]
          rw [Finset.sum_eq_single ∅]
          · intro I _ hne; rw [hwalsh_zero I (Finset.nonempty_iff_ne_empty.mpr hne), zero_mul]
          · intro h; exact (h (Finset.mem_univ _)).elim
        rw [hexp b₁, hexp b₂]
        unfold BooleanCube.walshNorm BooleanCube.walsh; simp
      have hx_eq : cubeMap H L p x (fun _ => false) = x := by
        apply ListColoring.ext; intro u
        by_cases hu : ∃ T ∈ activeTrees H L p x, u ∈ T
        · obtain ⟨T, hT, huT⟩ := hu
          rw [cubeMap_val_mem H L p x (fun _ => false) hT huT]; simp
        · push Not at hu; rw [cubeMap_val_not_mem H L p x (fun _ => false) hu]
      let b_y : ι → Bool := fun T => decide (T.1 = {v})
      have hy_eq : cubeMap H L p x b_y = y := by
        apply ListColoring.ext; intro u
        by_cases huv : u = v
        · subst huv
          rw [cubeMap_val_mem H L p x b_y hv_act (Finset.mem_singleton_self u)]
          simp [b_y, hswap]
        · rw [← hv u huv]
          by_cases hu : ∃ T ∈ activeTrees H L p x, u ∈ T
          · obtain ⟨T, hT, huT⟩ := hu
            rw [cubeMap_val_mem H L p x b_y hT huT]
            have hne_T : T ≠ {v} := fun heq => huv (Finset.mem_singleton.mp (heq ▸ huT))
            simp [b_y, hne_T]
          · push Not at hu; rw [cubeMap_val_not_mem H L p x b_y hu]
      calc f x = g (fun _ => false) := by dsimp only [g]; rw [hx_eq]
        _ = g b_y := hg_const _ _
        _ = f y := by dsimp only [g]; rw [hy_eq]
  intro x y
  induction singleSite_connected hsp x y with
  | refl => rfl
  | tail _ hs ih => exact ih.trans (hstep _ _ hs)

end SimpleGraphBridge

/-! ### 2. Symmetry and Spectral Gap of `forestOp` -/

section ForestSpectralGap

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

/-- Matrix of `forestOp H L w` in the standard basis of `ListColoring H L`. -/
noncomputable def forestMatrix (H : MultiGraph V) (L : V → Finset (Fin q)) (w : V → ℝ) :
    Matrix (ListColoring H L) (ListColoring H L) ℝ :=
  fun x y => forestOp H L w (fun z => if z = y then 1 else 0) x

lemma cubeOp_linear_sum {ι α : Type*} [Fintype ι] [DecidableEq ι] [Fintype α]
    (W : ι → ℝ) (c : α → ℝ) (g : α → (ι → Bool) → ℝ) (b : ι → Bool) :
    BooleanCube.cubeOp W (fun a => ∑ y : α, c y * g y a) b =
      ∑ y : α, c y * BooleanCube.cubeOp W (g y) b := by
  unfold BooleanCube.cubeOp
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl; intro I _
  split_ifs with hI
  · simp only [Finset.sum_mul]
    rw [Finset.sum_comm]
    rw [Finset.sum_div, Finset.sum_mul]
    apply Finset.sum_congr rfl; intro y _
    have h1 : ∑ x : ι → Bool, c y * g y x * BooleanCube.walshNorm I x =
        c y * ∑ x : ι → Bool, g y x * BooleanCube.walshNorm I x := by
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; ring
    rw [h1]; ring
  · simp

lemma forestMatrix_mulVec (H : MultiGraph V) (L : V → Finset (Fin q)) (w : V → ℝ)
    (f : ListColoring H L → ℝ) :
    (forestMatrix H L w).mulVec f = forestOp H L w f := by
  ext x
  unfold Matrix.mulVec dotProduct forestMatrix forestOp
  simp only [Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl; intro p _
  unfold pairOp
  have hf : (fun b => f (cubeMap H L p x b)) =
      fun b => ∑ y : ListColoring H L, f y * (if cubeMap H L p x b = y then (1 : ℝ) else 0) := by
    ext b; simp
  rw [hf, cubeOp_linear_sum]
  apply Finset.sum_congr rfl; intro y _; ring

lemma cubeOp_symm {ι : Type*} [Fintype ι] [DecidableEq ι] (W : ι → ℝ)
    (f g : (ι → Bool) → ℝ) :
    ∑ b : ι → Bool, g b * BooleanCube.cubeOp W f b =
      ∑ b : ι → Bool, f b * BooleanCube.cubeOp W g b := by
  have hform : ∀ f₁ f₂ : (ι → Bool) → ℝ,
      ∑ b : ι → Bool, f₂ b * BooleanCube.cubeOp W f₁ b =
        ∑ I : Finset ι, if hI : I.Nonempty then
          (1 / I.inf' hI W) * (∑ a, f₁ a * BooleanCube.walshNorm I a) *
            (∑ b, f₂ b * BooleanCube.walshNorm I b) else 0 := fun f₁ f₂ => by
    have hpush : ∀ b : ι → Bool, f₂ b * BooleanCube.cubeOp W f₁ b =
        ∑ I : Finset ι, f₂ b * (if hI : I.Nonempty then
          (∑ a : ι → Bool, f₁ a * BooleanCube.walshNorm I a) / I.inf' hI W * BooleanCube.walshNorm I b else 0) :=
      fun b => Finset.mul_sum _ _ _
    simp_rw [hpush]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro I _
    split_ifs with hI
    · have h1 : ∑ b : ι → Bool, f₂ b * ((∑ a, f₁ a * BooleanCube.walshNorm I a) /
          I.inf' hI W * BooleanCube.walshNorm I b) =
          ((∑ a, f₁ a * BooleanCube.walshNorm I a) / I.inf' hI W) *
            (∑ b, f₂ b * BooleanCube.walshNorm I b) := by
        rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro b _; ring
      rw [h1]; ring
    · simp
  rw [hform f g, hform g f]
  apply Finset.sum_congr rfl; intro I _; split_ifs <;> ring

lemma forestOp_symm (H : MultiGraph V) (L : V → Finset (Fin q)) (w : V → ℝ)
    (f g : ListColoring H L → ℝ) :
    ∑ x : ListColoring H L, g x * forestOp H L w f x =
      ∑ x : ListColoring H L, f x * forestOp H L w g x := by
  unfold forestOp
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  apply Finset.sum_congr rfl; intro p _
  rw [sum_eq_sum_cubes H L p, sum_eq_sum_cubes H L p]
  apply Finset.sum_congr rfl; intro O hO
  obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
  rw [sum_cubeOf_eq_sum_bool H L p x₀, sum_cubeOf_eq_sum_bool H L p x₀]
  simp only [pairOp_cubeMap]
  exact cubeOp_symm _ _ _

lemma forestMatrix_isHermitian (H : MultiGraph V) (L : V → Finset (Fin q)) (w : V → ℝ) :
    (forestMatrix H L w).IsHermitian := by
  ext x y
  simp only [Matrix.conjTranspose_apply, star_trivial, forestMatrix]
  have h := forestOp_symm H L w (fun z => if z = y then 1 else 0) (fun z => if z = x then 1 else 0)
  simpa using h.symm

/-- Spectral gap of `forestOp` from signed forest curvature (`Lemma 5.1`) + single-site connectivity:
if `∀ v, 2 ≤ spare (ofSimpleGraph G) L v` and `α * w v ≤ spare (ofSimpleGraph G) L v` with `α > 0`,
then for every centered `f`, `α * ∑ x, f x ^ 2 ≤ 2 * ∑ x, f x * forestOp (ofSimpleGraph G) L w f x`! -/
theorem forestOp_spectral_gap {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (hsp : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (w : V → ℝ) (hwpos : ∀ v, 0 < w v) (hwli : LinearIndependent ℚ w)
    (α : ℝ) (hα : 0 < α) (hwle : ∀ v, α * w v ≤ (spare (ofSimpleGraph G) L v : ℝ))
    (f : ListColoring (ofSimpleGraph G) L → ℝ) (hf0 : ∑ x, f x = 0) :
    α * (∑ x, f x ^ 2) ≤ 2 * ∑ x, f x * forestOp (ofSimpleGraph G) L w f x := by
  let H := ofSimpleGraph G
  let A := forestMatrix H L w
  have hH : A.IsHermitian := forestMatrix_isHermitian H L w
  let b := hH.eigenvectorBasis
  let ev := hH.eigenvalues
  have hw_inj : ∀ {T₁ T₂ : Finset V}, T₁.Nonempty → T₂.Nonempty → treeMass w T₁ = treeMass w T₂ → T₁ = T₂ :=
    fun _ _ h => treeMass_injective_of_linearIndependent hwli h
  have hnorm_eq : ∀ g : ListColoring H L → ℝ,
      ∑ x, g x ^ 2 = ∑ k, ((b.repr (WithLp.toLp 2 g)) k) ^ 2 := fun g => by
    have h1 := b.repr.norm_map (WithLp.toLp 2 g)
    have h2 : ‖b.repr (WithLp.toLp 2 g)‖ ^ 2 = ‖WithLp.toLp 2 g‖ ^ 2 := by rw [h1]
    simp only [EuclideanSpace.norm_sq_eq, Real.norm_eq_abs, sq_abs] at h2
    exact h2.symm
  have hstep : ∀ (g : ListColoring H L → ℝ) (k : ListColoring H L),
      (b.repr (WithLp.toLp 2 (forestOp H L w g))) k = ev k * (b.repr (WithLp.toLp 2 g)) k := by
    intro g k
    have heig : A.mulVec (b k) = ev k • (b k : ListColoring H L → ℝ) := hH.mulVec_eigenvectorBasis k
    rw [b.repr_apply_apply]
    calc @inner ℝ _ _ (b k) (WithLp.toLp 2 (forestOp H L w g))
        = ∑ x, forestOp H L w g x * b k x := by
            simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct]
      _ = ∑ x, g x * forestOp H L w (b k) x := by
            have := forestOp_symm H L w g (b k)
            simpa [mul_comm] using this
      _ = ∑ x, g x * (ev k * b k x) := by
            apply Finset.sum_congr rfl; intro x _
            have h1 : forestOp H L w (b k) x = ev k * b k x := by
              rw [← forestMatrix_mulVec]
              have := congr_fun heig x
              simpa [A, Pi.smul_apply, smul_eq_mul] using this
            rw [h1]
      _ = ev k * ∑ x, g x * b k x := by
            rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; ring
      _ = ev k * (b.repr (WithLp.toLp 2 g)) k := by
            rw [b.repr_apply_apply]
            simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct]
  have hquad_eq : ∑ x, f x * forestOp H L w f x =
      ∑ k, ev k * ((b.repr (WithLp.toLp 2 f)) k) ^ 2 := by
    have h1 := b.repr.inner_map_map (WithLp.toLp 2 f) (WithLp.toLp 2 (forestOp H L w f))
    have hlhs : @inner ℝ _ _ (WithLp.toLp 2 f) (WithLp.toLp 2 (forestOp H L w f)) =
        ∑ x, f x * forestOp H L w f x := by
      simp [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, mul_comm]
    have hrhs : @inner ℝ _ _ (b.repr (WithLp.toLp 2 f)) (b.repr (WithLp.toLp 2 (forestOp H L w f))) =
        ∑ k, ev k * ((b.repr (WithLp.toLp 2 f)) k) ^ 2 := by
      simp only [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, star_trivial]
      apply Finset.sum_congr rfl; intro k _
      rw [hstep f k]; ring
    rw [← hlhs, ← h1, hrhs]
  rw [hnorm_eq f, hquad_eq, Finset.mul_sum, Finset.mul_sum]
  apply Finset.sum_le_sum; intro k _
  let u : ListColoring H L → ℝ := b k
  have hu_eig : ∀ x, forestOp H L w u x = ev k * u x := fun x => by
    rw [← forestMatrix_mulVec]
    have := congr_fun (hH.mulVec_eigenvectorBasis k) x
    simpa [A, u, Pi.smul_apply, smul_eq_mul] using this
  have hu_norm : ∑ x, u x ^ 2 = 1 := by
    have h1 : ‖b k‖ ^ 2 = 1 := by rw [b.orthonormal.1 k, one_pow]
    rw [EuclideanSpace.norm_sq_eq] at h1
    simpa [u, Real.norm_eq_abs, sq_abs] using h1
  have hu_inner : ∑ x, u x * forestOp H L w u x = ev k := by
    have : ∑ x, u x * forestOp H L w u x = ev k * ∑ x, u x ^ 2 := by
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; rw [hu_eig x]; ring
    rw [this, hu_norm, mul_one]
  have hu_op_sq : ∑ x, forestOp H L w u x ^ 2 = ev k ^ 2 := by
    have : ∑ x, forestOp H L w u x ^ 2 = ev k ^ 2 * ∑ x, u x ^ 2 := by
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; rw [hu_eig x]; ring
    rw [this, hu_norm, mul_one]
  by_cases hev : ev k = 0
  · have hu_const : ∀ x y, u x = u y :=
      const_of_forestOp_inner_eq_zero hsp w hwpos hwli u (hu_inner.trans hev)
    have hcoeff : (b.repr (WithLp.toLp 2 f)) k = 0 := by
      obtain ⟨x₀⟩ := listColoring_nonempty hsp
      rw [b.repr_apply_apply]
      simp only [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, star_trivial]
      have : ∑ x, f x * b k x = u x₀ * ∑ x, f x := by
        rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _
        change f x * u x = u x₀ * f x; rw [hu_const x x₀]; ring
      rw [this, hf0, mul_zero]
    rw [hcoeff]; simp
  · have hev_nn : 0 ≤ ev k := by
      rw [← hu_inner, forestOp_inner H L w hw_inj u]
      exact Finset.sum_nonneg fun i _ => mul_nonneg (hwpos i).le (totalCurrent_nonneg H L w u i)
    have hev_pos : 0 < ev k := lt_of_le_of_ne hev_nn (Ne.symm hev)
    have hcurv : α * ev k ≤ 2 * ev k ^ 2 := by
      calc α * ev k
          = α * ∑ i : V, w i * totalCurrent H L w u i := by
              rw [← hu_inner, forestOp_inner H L w hw_inj u]
        _ = ∑ i : V, (α * w i) * totalCurrent H L w u i := by
              rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro i _; ring
        _ ≤ ∑ i : V, (spare H L i : ℝ) * totalCurrent H L w u i :=
              Finset.sum_le_sum fun i _ =>
                mul_le_mul_of_nonneg_right (hwle i) (totalCurrent_nonneg H L w u i)
        _ = phi H L w u := (phi_eq_sum_spare_totalCurrent H L w u).symm
        _ ≤ 2 * ∑ x, forestOp H L w u x ^ 2 :=
              ForestCurvature.signed_forest_curvature H L w hwpos hwli u
        _ = 2 * ev k ^ 2 := by rw [hu_op_sq]
    have hα_le : α ≤ 2 * ev k := by nlinarith
    have hsq_nn : 0 ≤ ((b.repr (WithLp.toLp 2 f)) k) ^ 2 := sq_nonneg _
    nlinarith

end ForestSpectralGap

/-! ### 3. Theorem 7.1 (Singleton Local Observation Inequality) -/

section SingletonLocalObs

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

/-- Explicit Walsh coefficient of a single-coordinate function on `{0, 1}^ι`:
vanishes unless `I = {j₀}`! -/
private lemma walshNorm_coeff_single_coord {ι : Type*} [Fintype ι] [DecidableEq ι]
    (h : (ι → Bool) → ℝ) (j₀ : ι) (hdep : ∀ b₁ b₂ : ι → Bool, b₁ j₀ = b₂ j₀ → h b₁ = h b₂)
    (I : Finset ι) (hne : I ≠ {j₀}) (hI : I.Nonempty) :
    ∑ b : ι → Bool, h b * BooleanCube.walshNorm I b = 0 := by
  have hex : ∃ j ∈ I, j ≠ j₀ := by
    by_contra hall; push Not at hall
    apply hne
    ext j; simp only [Finset.mem_singleton]
    exact ⟨hall j, fun h => by
      obtain ⟨j', hj'⟩ := hI
      rwa [h, ← hall j' hj']⟩
  obtain ⟨j, hjI, hj_ne⟩ := hex
  let flip : (ι → Bool) ≃ (ι → Bool) :=
    { toFun := fun b => Function.update b j (!b j)
      invFun := fun b => Function.update b j (!b j)
      left_inv := fun b => funext fun i => by by_cases hi : i = j <;> simp [hi]
      right_inv := fun b => funext fun i => by by_cases hi : i = j <;> simp [hi] }
  have hneg : ∑ b : ι → Bool, h b * BooleanCube.walshNorm I b =
      -(∑ b : ι → Bool, h b * BooleanCube.walshNorm I b) := by
    conv_lhs => rw [← Fintype.sum_equiv flip _ _ (fun _ => rfl)]
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro b _
    have hh : h (flip b) = h b := hdep (flip b) b (by simp [flip, hj_ne.symm])
    have hw : BooleanCube.walshNorm I (flip b) = -BooleanCube.walshNorm I b := by
      unfold BooleanCube.walshNorm BooleanCube.walsh
      rw [← neg_div]; congr 1
      rw [← Finset.mul_prod_erase I _ hjI, ← Finset.mul_prod_erase I _ hjI]
      have hprod : ∏ i ∈ I.erase j, BooleanCube.sign ((flip b) i) =
          ∏ i ∈ I.erase j, BooleanCube.sign (b i) :=
        Finset.prod_congr rfl fun i hi => by simp [flip, (Finset.mem_erase.mp hi).1]
      rw [hprod]
      have hs : BooleanCube.sign ((flip b) j) = -BooleanCube.sign (b j) := by
        change BooleanCube.sign (Function.update b j (!b j) j) = -BooleanCube.sign (b j)
        rw [Function.update_self]; cases hbj : b j <;> simp [BooleanCube.sign] <;> norm_num
      rw [hs]; ring
    rw [hh, hw]; ring
  linarith

/-- Explicit Walsh coefficient of a constant function for any nonempty `I` is 0. -/
private lemma walshNorm_coeff_const {ι : Type*} [Fintype ι] [DecidableEq ι]
    (c : ℝ) (I : Finset ι) (hI : I.Nonempty) :
    ∑ b : ι → Bool, c * BooleanCube.walshNorm I b = 0 := by
  unfold BooleanCube.walshNorm
  have : ∑ b : ι → Bool, c * (BooleanCube.walsh I b / Real.sqrt (2 ^ Fintype.card ι)) =
      (c / Real.sqrt (2 ^ Fintype.card ι)) * ∑ b : ι → Bool, BooleanCube.walsh I b := by
    rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro b _; ring
  rw [this, BooleanCube.sum_walsh I, if_neg (Finset.nonempty_iff_ne_empty.mp hI), mul_zero]

/-- Explicit square of the singleton Walsh coefficient `{j₀}` of a function depending only on `b j₀`! -/
private lemma walshNorm_coeff_singleton_sq {ι : Type*} [Fintype ι] [DecidableEq ι]
    (j₀ : ι) (c₀ c₁ : ℝ) :
    (∑ b : ι → Bool, (if b j₀ = true then c₁ else c₀) * BooleanCube.walshNorm {j₀} b) ^ 2 =
      ((2 : ℝ) ^ Fintype.card ι / 4) * (c₁ - c₀) ^ 2 := by
  let e : (Bool × ({i : ι // i ≠ j₀} → Bool)) ≃ (ι → Bool) :=
    { toFun := fun ⟨a, r⟩ i => if hi : i = j₀ then a else r ⟨i, hi⟩
      invFun := fun b => (b j₀, fun i => b i.1)
      left_inv := fun ⟨a, r⟩ => Prod.ext (by simp) (funext fun i => by simp [i.2])
      right_inv := fun b => funext fun i => by by_cases hi : i = j₀ <;> simp [hi] }
  have hsum : ∑ b : ι → Bool, (if b j₀ = true then c₁ else c₀) * BooleanCube.walshNorm {j₀} b =
      (2 : ℝ) ^ (Fintype.card ι - 1) / Real.sqrt ((2 : ℝ) ^ Fintype.card ι) * (c₁ - c₀) := by
    rw [← Fintype.sum_equiv e _ _ (fun _ => rfl), Fintype.sum_prod_type, Fintype.sum_bool]
    have hcard : Fintype.card {i : ι // i ≠ j₀} = Fintype.card ι - 1 := by
      rw [Fintype.card_subtype_compl, Fintype.card_subtype_eq]
    have h1 : ∀ a : Bool, ∑ r : {i : ι // i ≠ j₀} → Bool,
        (if (e (a, r)) j₀ = true then c₁ else c₀) * BooleanCube.walshNorm {j₀} (e (a, r)) =
        ((2 : ℝ) ^ (Fintype.card ι - 1)) *
          ((if a = true then c₁ else c₀) * (BooleanCube.sign a / Real.sqrt ((2 : ℝ) ^ Fintype.card ι))) := by
      intro a
      have hterm : ∀ r : {i : ι // i ≠ j₀} → Bool,
          (if (e (a, r)) j₀ = true then c₁ else c₀) * BooleanCube.walshNorm {j₀} (e (a, r)) =
          (if a = true then c₁ else c₀) * (BooleanCube.sign a / Real.sqrt ((2 : ℝ) ^ Fintype.card ι)) := by
        intro r; unfold BooleanCube.walshNorm BooleanCube.walsh; simp [e]
      simp_rw [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fun, Fintype.card_bool, hcard, nsmul_eq_mul]
      push_cast; rfl
    rw [h1 true, h1 false]
    simp only [BooleanCube.sign, ↓reduceIte, Bool.false_eq_true]
    ring
  rw [hsum, mul_pow, div_pow, Real.sq_sqrt (by positivity : (0 : ℝ) ≤ (2 : ℝ) ^ Fintype.card ι)]
  have hpos : 1 ≤ Fintype.card ι := Fintype.card_pos_iff.mpr ⟨j₀⟩
  have hpow : ((2 : ℝ) ^ (Fintype.card ι - 1)) ^ 2 * 4 = (2 : ℝ) ^ Fintype.card ι * (2 : ℝ) ^ Fintype.card ι := by
    rw [← pow_mul, ← pow_add]
    have h2 : (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
    rw [h2, ← pow_add]
    congr 1; omega
  have hne : (2 : ℝ) ^ Fintype.card ι ≠ 0 := by positivity
  field_simp [hne]
  nlinarith [hpow]

/-- **Theorem 7.1 (Singleton Local Observation Inequality)** for proper list colorings of a simple
graph `G` with `≥ 2` spare colors at every vertex! -/
theorem singleton_local_observation {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (hsp : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (u : V → Fin q → ℝ)
    (hu0 : ∀ i : V, ∑ x : ListColoring (ofSimpleGraph G) L, u i (x.val i) = 0) :
    ∑ x : ListColoring (ofSimpleGraph G) L, (∑ i : V, u i (x.val i)) ^ 2 ≤
      ∑ i : V, (((L i).card : ℝ) / (spare (ofSimpleGraph G) L i : ℝ)) *
        ∑ x : ListColoring (ofSimpleGraph G) L, u i (x.val i) ^ 2 := by
  let H := ofSimpleGraph G
  let f : ListColoring H L → ℝ := fun x => ∑ i : V, u i (x.val i)
  have hf0 : ∑ x : ListColoring H L, f x = 0 := by
    dsimp only [f]; rw [Finset.sum_comm]; exact Finset.sum_eq_zero fun i _ => hu0 i
  -- First prove the bound with an extra factor `(1 - ε)⁻¹` for every `ε ∈ (0, 1)`!
  have heps_bound : ∀ ε : ℝ, 0 < ε → ε < 1 →
      (1 - ε) * ∑ x : ListColoring H L, f x ^ 2 ≤
        ∑ i : V, (((L i).card : ℝ) / (spare H L i : ℝ)) *
          ∑ x : ListColoring H L, u i (x.val i) ^ 2 := by
    intro ε hε0 hε1
    have hsp_pos : ∀ i : V, (0 : ℝ) < (spare H L i : ℝ) := fun i => by
      have hi : 2 ≤ spare H L i := hsp i
      exact_mod_cast (by omega : (0 : ℤ) < spare H L i)
    obtain ⟨w, hw_mem, hwli⟩ := BooleanCube.exists_linearIndependent_rat_Ioo
      (fun i : V => (1 - ε) * (spare H L i : ℝ)) (fun i : V => (spare H L i : ℝ))
      (fun i => by nlinarith [hsp_pos i])
    have hwpos : ∀ i : V, 0 < w i := fun i => lt_trans (mul_pos (by linarith) (hsp_pos i)) (hw_mem i).1
    have hwle : ∀ i : V, 1 * w i ≤ (spare H L i : ℝ) := fun i => by linarith [(hw_mem i).2]
    have hgap : ∑ x : ListColoring H L, f x ^ 2 ≤ 2 * ∑ x : ListColoring H L, f x * forestOp H L w f x := by
      simpa using forestOp_spectral_gap hsp w hwpos hwli 1 one_pos hwle f hf0
    -- Bound `2 * ∑ x, f x * forestOp H L w f x` cube-by-cube!
    have hdir_bound : 2 * ∑ x : ListColoring H L, f x * forestOp H L w f x ≤
        ∑ i : V, (1 / w i) * ((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2 := by
      -- Expand `forestOp` as sum over `p : ColorPair q` and `O ∈ cubes H L p`!
      have hcube_bound : ∀ (p : ColorPair q) (x₀ : ListColoring H L),
          2 * ∑ x ∈ cubeOf H L p x₀, f x * pairOp H L w p f x ≤
            ∑ i : V, (1 / w i) *
              ((1 / 2 : ℝ) * ∑ x ∈ cubeOf H L p x₀,
                (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
              (u i p.1.1 - u i p.1.2) ^ 2 := by
        intro p x₀
        let ι := {T // T ∈ activeTrees H L p x₀}
        let W : ι → ℝ := fun T => treeMass w T.1
        let g : (ι → Bool) → ℝ := fun b => f (cubeMap H L p x₀ b)
        rw [sum_cubeOf_eq_sum_bool H L p x₀]
        simp only [pairOp_cubeMap]
        have hquad : ∑ b : ι → Bool, g b * BooleanCube.cubeOp W g b =
            ∑ I : Finset ι, if hI : I.Nonempty then
              (1 / I.inf' hI W) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) ^ 2 else 0 := by
          simp only [BooleanCube.cubeOp, Finset.mul_sum]
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro I _
          split_ifs with hI
          · have h1 : ∑ b : ι → Bool, g b * ((∑ a : ι → Bool, g a * BooleanCube.walshNorm I a) /
                I.inf' hI W * BooleanCube.walshNorm I b) =
                ((∑ a : ι → Bool, g a * BooleanCube.walshNorm I a) / I.inf' hI W) *
                  (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) := by
              rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro b _; ring
            rw [h1]; ring
          · simp
        -- Every Walsh coefficient of `g` vanishes unless `I = {T}` is a singleton!
        have hwalsh_vanish : ∀ I : Finset ι, I.Nonempty → (∀ T : ι, I ≠ {T}) →
            ∑ b : ι → Bool, g b * BooleanCube.walshNorm I b = 0 := by
          intro I hI hnot_sing
          have hdecomp : ∑ b : ι → Bool, g b * BooleanCube.walshNorm I b =
              ∑ i : V, ∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm I b := by
            simp only [g, f, Finset.sum_mul]; rw [Finset.sum_comm]
          rw [hdecomp]
          apply Finset.sum_eq_zero; intro i _
          by_cases hi : ∃ T ∈ activeTrees H L p x₀, i ∈ T
          · obtain ⟨T, hT, hiT⟩ := hi
            refine walshNorm_coeff_single_coord _ ⟨T, hT⟩ ?_ I (hnot_sing ⟨T, hT⟩) hI
            intro b₁ b₂ heq
            rw [cubeMap_val_mem H L p x₀ b₁ hT hiT, cubeMap_val_mem H L p x₀ b₂ hT hiT, heq]
          · push Not at hi
            have hconst : ∀ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) = u i (x₀.val i) := fun b => by
              rw [cubeMap_val_not_mem H L p x₀ b hi]
            simp_rw [hconst]
            exact walshNorm_coeff_const _ I hI
        -- Reduce sum over `I : Finset ι` to sum over singletons `{T}`!
        have hquad_sing : ∑ b : ι → Bool, g b * BooleanCube.cubeOp W g b =
            ∑ T : ι, (1 / W T) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm {T} b) ^ 2 := by
          rw [hquad]
          have hfilt : ∑ I : Finset ι, (if hI : I.Nonempty then
                (1 / I.inf' hI W) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) ^ 2 else 0) =
              ∑ I ∈ Finset.univ.image (fun T : ι => ({T} : Finset ι)),
                (if hI : I.Nonempty then
                  (1 / I.inf' hI W) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm I b) ^ 2 else 0) := by
            symm; refine Finset.sum_subset (Finset.subset_univ _) fun I _ hnot => ?_
            split_ifs with hI
            · have hns : ∀ T : ι, I ≠ {T} := fun T heq =>
                hnot (Finset.mem_image.mpr ⟨T, Finset.mem_univ T, heq.symm⟩)
              rw [hwalsh_vanish I hI hns]; ring
            · rfl
          rw [hfilt, Finset.sum_image (fun _ _ _ _ h => Finset.singleton_injective h)]
          apply Finset.sum_congr rfl; intro T _
          simp only [Finset.singleton_nonempty, ↓reduceDIte, Finset.inf'_singleton]
        change 2 * ∑ b : ι → Bool, g b * BooleanCube.cubeOp W g b ≤ _
        rw [hquad_sing, Finset.mul_sum]
        -- For each active tree `T : ι`, bound `2 * (1 / W T) * ⟨g, walshNorm {T}⟩^2` by Cauchy-Schwarz!
        have hT_bound : ∀ T : ι,
            2 * ((1 / W T) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm {T} b) ^ 2) ≤
              ∑ i ∈ T.1, (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2 := by
          intro T
          have hcoeff_T : ∑ b : ι → Bool, g b * BooleanCube.walshNorm {T} b =
              ∑ i ∈ T.1, ∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b := by
            have hdecomp : ∑ b : ι → Bool, g b * BooleanCube.walshNorm {T} b =
                ∑ i : V, ∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b := by
              simp only [g, f, Finset.sum_mul]; rw [Finset.sum_comm]
            rw [hdecomp]
            symm; refine Finset.sum_subset (Finset.subset_univ _) fun i _ hi_not => ?_
            by_cases hi : ∃ T' ∈ activeTrees H L p x₀, i ∈ T'
            · obtain ⟨T', hT', hiT'⟩ := hi
              have hne : ({T} : Finset ι) ≠ {⟨T', hT'⟩} := fun h => by
                have hEq : T = ⟨T', hT'⟩ := Finset.singleton_injective h
                exact hi_not (hEq ▸ hiT')
              refine walshNorm_coeff_single_coord _ ⟨T', hT'⟩ ?_ {T} hne (Finset.singleton_nonempty T)
              intro b₁ b₂ heq
              rw [cubeMap_val_mem H L p x₀ b₁ hT' hiT', cubeMap_val_mem H L p x₀ b₂ hT' hiT', heq]
            · push Not at hi
              have hconst : ∀ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) = u i (x₀.val i) := fun b => by
                rw [cubeMap_val_not_mem H L p x₀ b hi]
              simp_rw [hconst]
              exact walshNorm_coeff_const _ {T} (Finset.singleton_nonempty T)
          -- Cauchy-Schwarz: `(∑_{i ∈ T} a_i)^2 ≤ (∑_{i ∈ T} w_i) * (∑_{i ∈ T} a_i^2 / w_i)`!
          have hCS : (∑ i ∈ T.1, ∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 ≤
              W T * ∑ i ∈ T.1, (1 / w i) *
                (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 := by
            have h := Finset.sum_mul_sq_le_sq_mul_sq T.1
              (fun i => Real.sqrt (w i))
              (fun i => (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) / Real.sqrt (w i))
            have h1 : ∀ i ∈ T.1, Real.sqrt (w i) *
                ((∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) / Real.sqrt (w i)) =
                ∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b := fun i _ => by
              have hne : Real.sqrt (w i) ≠ 0 := (Real.sqrt_pos.mpr (hwpos i)).ne'
              field_simp [hne]
            have h2 : ∑ i ∈ T.1, Real.sqrt (w i) ^ 2 = W T := by
              unfold W treeMass; apply Finset.sum_congr rfl; intro i _; exact Real.sq_sqrt (hwpos i).le
            have h3 : ∑ i ∈ T.1, ((∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) /
                  Real.sqrt (w i)) ^ 2 =
                ∑ i ∈ T.1, (1 / w i) *
                  (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 := by
              apply Finset.sum_congr rfl; intro i _
              rw [div_pow, Real.sq_sqrt (hwpos i).le]; ring
            rw [Finset.sum_congr rfl h1, h2, h3] at h; exact h
          have hWT_pos : 0 < W T := Finset.sum_pos (fun i _ => hwpos i) (activeTrees_nonempty H L T.2)
          have hdiv : 2 * ((1 / W T) * (∑ b : ι → Bool, g b * BooleanCube.walshNorm {T} b) ^ 2) ≤
              2 * ∑ i ∈ T.1, (1 / w i) *
                (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 := by
            rw [hcoeff_T]
            have : (1 / W T) * (∑ i ∈ T.1, ∑ b : ι → Bool,
                u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 ≤
                ∑ i ∈ T.1, (1 / w i) *
                  (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 := by
              have h1 := mul_le_mul_of_nonneg_left hCS (by positivity : 0 ≤ 1 / W T)
              have hcancel : (1 / W T) * (W T * ∑ i ∈ T.1, (1 / w i) *
                  (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2) =
                  ∑ i ∈ T.1, (1 / w i) *
                    (∑ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) * BooleanCube.walshNorm {T} b) ^ 2 := by
                field_simp [hWT_pos.ne']
              linarith
            linarith
          refine hdiv.trans (le_of_eq ?_)
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl; intro i hi
          have hval : ∀ b : ι → Bool, u i ((cubeMap H L p x₀ b).val i) =
              if b T = true then u i (p.swap (x₀.val i)) else u i (x₀.val i) := fun b => by
            rw [cubeMap_val_mem H L p x₀ b T.2 hi]; split_ifs <;> rfl
          simp_rw [hval]
          rw [walshNorm_coeff_singleton_sq T (u i (x₀.val i)) (u i (p.swap (x₀.val i)))]
          have hpm : p.mem (x₀.val i) := activeTrees_mem_pair H L T.2 hi
          have hsq_eq : (u i (p.swap (x₀.val i)) - u i (x₀.val i)) ^ 2 = (u i p.1.1 - u i p.1.2) ^ 2 := by
            rcases hpm with h | h
            · rw [h, p.swap_fst]; ring
            · rw [h, p.swap_snd]
          rw [hsq_eq]; ring
        refine (Finset.sum_le_sum fun T _ => hT_bound T).trans (le_of_eq ?_)
        -- Reindex `∑ T : ι, ∑ i ∈ T.1` as `∑ i : V`!
        have hdisj : (activeTrees H L p x₀ : Set (Finset V)).PairwiseDisjoint id :=
          fun T₁ hT₁ T₂ hT₂ hne => activeTrees_disjoint H L hT₁ hT₂ hne
        have hsum_biU : ∑ T : ι, ∑ i ∈ T.1, (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2 =
            ∑ i ∈ (activeTrees H L p x₀).biUnion id,
              (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2 := by
          rw [Finset.sum_biUnion hdisj]
          exact Finset.sum_coe_sort (activeTrees H L p x₀)
            (fun T => ∑ i ∈ T, (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2)
        rw [hsum_biU]
        have hbiU_eq : ∑ i ∈ (activeTrees H L p x₀).biUnion id,
              (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2 =
            ∑ i : V, (if ∃ T ∈ activeTrees H L p x₀, i ∈ T then (1 : ℝ) else 0) *
              ((1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2) := by
          have hite : ∀ i : V, (if ∃ T ∈ activeTrees H L p x₀, i ∈ T then (1 : ℝ) else 0) *
              ((1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2) =
              if ∃ T ∈ activeTrees H L p x₀, i ∈ T then
                (1 / w i) * ((2 : ℝ) ^ Fintype.card ι / 2) * (u i p.1.1 - u i p.1.2) ^ 2 else 0 :=
            fun i => by split_ifs <;> ring
          simp_rw [hite]
          rw [← Finset.sum_filter]
          refine Finset.sum_congr ?_ (fun _ _ => rfl)
          ext i; simp [Finset.mem_biUnion]
        rw [hbiU_eq]
        apply Finset.sum_congr rfl; intro i _
        have hcard_O : ((cubeOf H L p x₀).card : ℝ) = (2 : ℝ) ^ Fintype.card ι := by
          rw [cubeOf_card H L p x₀]; simp [ι]
        have hconst_O : ∀ x ∈ cubeOf H L p x₀,
            (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0) =
            (if ∃ T ∈ activeTrees H L p x₀, i ∈ T then (1 : ℝ) else 0) := fun x hx => by
          rw [activeTrees_eq_of_cubeRel H L (Finset.mem_filter.mp hx).2]
        rw [Finset.sum_congr rfl hconst_O, Finset.sum_const, nsmul_eq_mul, hcard_O]
        ring
      -- Sum `hcube_bound` over `O ∈ cubes H L p` and `p : ColorPair q`!
      have hsum_all : 2 * ∑ x : ListColoring H L, f x * forestOp H L w f x ≤
          ∑ i : V, (1 / w i) * ∑ p : ColorPair q,
            ((1 / 2 : ℝ) * ∑ x : ListColoring H L,
              (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
            (u i p.1.1 - u i p.1.2) ^ 2 := by
        have h1 : 2 * ∑ x : ListColoring H L, f x * forestOp H L w f x =
            ∑ p : ColorPair q, ∑ O ∈ cubes H L p, 2 * ∑ x ∈ O, f x * pairOp H L w p f x := by
          unfold forestOp; simp only [Finset.mul_sum]
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro p _
          rw [sum_eq_sum_cubes H L p]
        rw [h1]
        have h2 : ∑ p : ColorPair q, ∑ O ∈ cubes H L p, 2 * ∑ x ∈ O, f x * pairOp H L w p f x ≤
            ∑ p : ColorPair q, ∑ O ∈ cubes H L p, ∑ i : V, (1 / w i) *
              ((1 / 2 : ℝ) * ∑ x ∈ O, (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
              (u i p.1.1 - u i p.1.2) ^ 2 := by
          apply Finset.sum_le_sum; intro p _
          apply Finset.sum_le_sum; intro O hO
          obtain ⟨x₀, _, rfl⟩ := Finset.mem_image.mp hO
          exact hcube_bound p x₀
        refine h2.trans (le_of_eq ?_)
        conv_lhs => arg 2; ext p; rw [Finset.sum_comm]
        rw [Finset.sum_comm]
        apply Finset.sum_congr rfl; intro i _
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl; intro p _
        have h3 : ∑ O ∈ cubes H L p, (1 / w i) *
              ((1 / 2 : ℝ) * ∑ x ∈ O, (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
              (u i p.1.1 - u i p.1.2) ^ 2 =
            (1 / w i) * ((1 / 2 : ℝ) * ∑ O ∈ cubes H L p,
              ∑ x ∈ O, (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
              (u i p.1.1 - u i p.1.2) ^ 2 := by
          rw [Finset.mul_sum, Finset.mul_sum, Finset.sum_mul]
        rw [h3, ← sum_eq_sum_cubes H L p]
        ring
      refine hsum_all.trans ?_
      apply Finset.sum_le_sum; intro i _
      rw [mul_assoc]
      have hwi_pos : 0 < w i := hwpos i
      apply mul_le_mul_of_nonneg_left _ (by positivity : 0 ≤ 1 / w i)
      -- For fixed site `i`, bound `∑ p, (1/2) * N(i, p) * (u i a - u i b)^2 ≤ |L i| * ∑ x, u i (x.val i)^2`!
      let m : Fin q → ℝ := fun c => ((Finset.univ.filter fun x : ListColoring H L => x.val i = c).card : ℝ)
      have hNp_le : ∀ p : ColorPair q,
          (1 / 2 : ℝ) * ∑ x : ListColoring H L, (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0) ≤
            if p.1.1 ∈ L i ∧ p.1.2 ∈ L i then min (m p.1.1) (m p.1.2) else 0 := by
        intro p
        by_cases hL : p.1.1 ∈ L i ∧ p.1.2 ∈ L i
        · rw [if_pos hL]
          let S : Finset (ListColoring H L) :=
            Finset.univ.filter fun x => ∃ T ∈ activeTrees H L p x, i ∈ T
          let S₁ : Finset (ListColoring H L) := S.filter fun x => x.val i = p.1.1
          let S₂ : Finset (ListColoring H L) := S.filter fun x => x.val i = p.1.2
          have hS_split : S.card = S₁.card + S₂.card := by
            have hunion : S = S₁ ∪ S₂ := by
              ext x; simp only [S₁, S₂, Finset.mem_union, Finset.mem_filter]
              constructor
              · intro hx
                obtain ⟨T, hT, hiT⟩ := (Finset.mem_filter.mp hx).2
                rcases activeTrees_mem_pair H L hT hiT with h1 | h2
                · exact Or.inl ⟨hx, h1⟩
                · exact Or.inr ⟨hx, h2⟩
              · rintro (⟨hx, _⟩ | ⟨hx, _⟩) <;> exact hx
            have hdj : Disjoint S₁ S₂ := by
              rw [Finset.disjoint_left]; intro x hx1 hx2
              exact p.ne ((Finset.mem_filter.mp hx1).2.symm.trans (Finset.mem_filter.mp hx2).2)
            rw [hunion, Finset.card_union_of_disjoint hdj]
          -- Flipping the unique active `p`-tree containing `i` bijects `S₁` with `S₂`!
          have hcard_eq : S₁.card = S₂.card := by
            let flipOne : ∀ x ∈ S, ListColoring H L := fun x hx =>
              let h := (Finset.mem_filter.mp hx).2
              flipTrees H L p x {h.choose} (Finset.singleton_subset_iff.mpr h.choose_spec.1)
            have hflip_act : ∀ x (hx : x ∈ S), activeTrees H L p (flipOne x hx) = activeTrees H L p x :=
              fun x hx => activeTrees_flipTrees H L p x _ _
            have hflip_mem : ∀ x (hx : x ∈ S), flipOne x hx ∈ S := fun x hx => by
              refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
              rw [hflip_act x hx]; exact (Finset.mem_filter.mp hx).2
            have hflip_val : ∀ x (hx : x ∈ S), (flipOne x hx).val i = p.swap (x.val i) := fun x hx => by
              dsimp only [flipOne, flipTrees]
              simp only [Finset.mem_singleton, exists_eq_left, (Finset.mem_filter.mp hx).2.choose_spec.2, ↓reduceIte]
            have hflip_invol : ∀ x (hx : x ∈ S), flipOne (flipOne x hx) (hflip_mem x hx) = x := fun x hx => by
              have hT_eq : (Finset.mem_filter.mp (hflip_mem x hx)).2.choose =
                  (Finset.mem_filter.mp hx).2.choose := by
                have hT2 : (Finset.mem_filter.mp (hflip_mem x hx)).2.choose ∈ activeTrees H L p x :=
                  hflip_act x hx ▸ (Finset.mem_filter.mp (hflip_mem x hx)).2.choose_spec.1
                by_contra hne
                exact Finset.disjoint_left.mp
                  (activeTrees_disjoint H L hT2 (Finset.mem_filter.mp hx).2.choose_spec.1 hne)
                  (Finset.mem_filter.mp (hflip_mem x hx)).2.choose_spec.2
                  (Finset.mem_filter.mp hx).2.choose_spec.2
              apply ListColoring.ext; intro u
              have hval1 : ∀ y (hy : y ∈ S), (flipOne y hy).val u =
                  if u ∈ (Finset.mem_filter.mp hy).2.choose then p.swap (y.val u) else y.val u := fun y hy => by
                dsimp only [flipOne, flipTrees]
                simp only [Finset.mem_singleton, exists_eq_left]
              rw [hval1 _ (hflip_mem x hx), hT_eq, hval1 x hx]
              by_cases hu : u ∈ (Finset.mem_filter.mp hx).2.choose
              · simp [hu, p.swap_swap]
              · simp [hu]
            refine Finset.card_bij (fun x hx => flipOne x (Finset.mem_filter.mp hx).1) ?_ ?_ ?_
            · intro x hx
              have hxS := (Finset.mem_filter.mp hx).1
              have hxv := (Finset.mem_filter.mp hx).2
              exact Finset.mem_filter.mpr ⟨hflip_mem x hxS, by rw [hflip_val x hxS, hxv, p.swap_fst]⟩
            · intro x₁ hx₁ x₂ hx₂ heq
              have h1 := hflip_invol x₁ (Finset.mem_filter.mp hx₁).1
              have h2 := hflip_invol x₂ (Finset.mem_filter.mp hx₂).1
              have hsub : ∀ a b (ha : a ∈ S) (hb : b ∈ S), a = b → flipOne a ha = flipOne b hb := by
                intro a b ha hb hab; subst hab; rfl
              rw [← h1, ← h2]
              exact hsub _ _ (hflip_mem x₁ (Finset.mem_filter.mp hx₁).1)
                (hflip_mem x₂ (Finset.mem_filter.mp hx₂).1) heq
            · intro y hy
              have hyS := (Finset.mem_filter.mp hy).1
              have hyv := (Finset.mem_filter.mp hy).2
              refine ⟨flipOne y hyS, Finset.mem_filter.mpr ⟨hflip_mem y hyS, by
                rw [hflip_val y hyS, hyv, p.swap_snd]⟩, hflip_invol y hyS⟩
          have hS1_le : (S₁.card : ℝ) ≤ m p.1.1 := by
            change (S₁.card : ℝ) ≤ ((Finset.univ.filter fun x : ListColoring H L => x.val i = p.1.1).card : ℝ)
            exact_mod_cast Finset.card_le_card (fun x hx => Finset.mem_filter.mpr
              ⟨Finset.mem_univ _, (Finset.mem_filter.mp hx).2⟩)
          have hS2_le : (S₂.card : ℝ) ≤ m p.1.2 := by
            change (S₂.card : ℝ) ≤ ((Finset.univ.filter fun x : ListColoring H L => x.val i = p.1.2).card : ℝ)
            exact_mod_cast Finset.card_le_card (fun x hx => Finset.mem_filter.mpr
              ⟨Finset.mem_univ _, (Finset.mem_filter.mp hx).2⟩)
          have hsum_S : ∑ x : ListColoring H L, (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0) =
              (S.card : ℝ) := by
            rw [← Finset.sum_filter]; simp [S]
          rw [hsum_S, hS_split, ← hcard_eq]
          push_cast
          have : (1 / 2 : ℝ) * ((S₁.card : ℝ) + (S₁.card : ℝ)) = (S₁.card : ℝ) := by ring
          rw [this]
          exact le_min hS1_le (by rwa [hcard_eq])
        · rw [if_neg hL]
          have hzero : ∀ x : ListColoring H L, ¬ ∃ T ∈ activeTrees H L p x, i ∈ T := by
            rintro x ⟨T, hT, hiT⟩
            exact hL ((Finset.mem_filter.mp hT).2.2 i hiT)
          simp [hzero]
      have hpair_le : ∑ p : ColorPair q,
            ((1 / 2 : ℝ) * ∑ x : ListColoring H L,
              (if ∃ T ∈ activeTrees H L p x, i ∈ T then (1 : ℝ) else 0)) *
            (u i p.1.1 - u i p.1.2) ^ 2 ≤
          ∑ p : ColorPair q, (if p.1.1 ∈ L i ∧ p.1.2 ∈ L i then min (m p.1.1) (m p.1.2) else 0) *
            (u i p.1.1 - u i p.1.2) ^ 2 :=
        Finset.sum_le_sum fun p _ => mul_le_mul_of_nonneg_right (hNp_le p) (sq_nonneg _)
      refine hpair_le.trans ?_
      -- Relate `∑ p : ColorPair q` with `p.1.1, p.1.2 ∈ L i` to `(1/2) * ∑ a ∈ L i, ∑ b ∈ L i`!
      have hsym_sum : ∑ p : ColorPair q,
            (if p.1.1 ∈ L i ∧ p.1.2 ∈ L i then min (m p.1.1) (m p.1.2) else 0) *
              (u i p.1.1 - u i p.1.2) ^ 2 =
          (1 / 2 : ℝ) * ∑ a : {c : Fin q // c ∈ L i}, ∑ b : {c : Fin q // c ∈ L i},
            min (m a.1) (m b.1) * (u i a.1 - u i b.1) ^ 2 := by
        let g2 : Fin q → Fin q → ℝ := fun a b => min (m a) (m b) * (u i a - u i b) ^ 2
        have hg2_symm : ∀ a b, g2 a b = g2 b a := fun a b => by
          dsimp only [g2]; rw [min_comm]; ring
        have hg2_diag : ∀ a, g2 a a = 0 := fun a => by simp [g2]
        have hlt : ∑ a : {c : Fin q // c ∈ L i}, ∑ b : {c : Fin q // c ∈ L i}, g2 a.1 b.1 =
            ∑ a : {c : Fin q // c ∈ L i},
              ((∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => a.1 < b.1), g2 a.1 b.1) +
               (∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => b.1 < a.1), g2 a.1 b.1)) := by
          apply Finset.sum_congr rfl; intro a _
          rw [← Finset.sum_union]
          · symm; refine Finset.sum_subset (Finset.subset_univ _) fun b _ hnot => ?_
            simp only [Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, not_or] at hnot
            have : a.1 = b.1 := le_antisymm (not_lt.mp hnot.2) (not_lt.mp hnot.1)
            rw [this, hg2_diag]
          · rw [Finset.disjoint_left]; intro b h1 h2
            exact lt_asymm (Finset.mem_filter.mp h1).2 (Finset.mem_filter.mp h2).2
        have hgt_eq : ∑ a : {c : Fin q // c ∈ L i},
              ∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => b.1 < a.1), g2 a.1 b.1 =
            ∑ a : {c : Fin q // c ∈ L i},
              ∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => a.1 < b.1), g2 a.1 b.1 := by
          simp_rw [Finset.sum_filter]
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro a _
          apply Finset.sum_congr rfl; intro b _
          rw [hg2_symm b.1 a.1]
        have h2x : ∑ a : {c : Fin q // c ∈ L i}, ∑ b : {c : Fin q // c ∈ L i}, g2 a.1 b.1 =
            2 * ∑ a : {c : Fin q // c ∈ L i},
              ∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => a.1 < b.1), g2 a.1 b.1 := by
          rw [hlt, Finset.sum_add_distrib, hgt_eq, two_mul]
        have hpairs : ∑ p : ColorPair q,
              (if p.1.1 ∈ L i ∧ p.1.2 ∈ L i then min (m p.1.1) (m p.1.2) else 0) *
                (u i p.1.1 - u i p.1.2) ^ 2 =
            ∑ a : {c : Fin q // c ∈ L i},
              ∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => a.1 < b.1), g2 a.1 b.1 := by
          have hfilt_p : ∑ p : ColorPair q,
                (if p.1.1 ∈ L i ∧ p.1.2 ∈ L i then min (m p.1.1) (m p.1.2) else 0) *
                  (u i p.1.1 - u i p.1.2) ^ 2 =
              ∑ p ∈ Finset.univ.filter (fun p : ColorPair q => p.1.1 ∈ L i ∧ p.1.2 ∈ L i), g2 p.1.1 p.1.2 := by
            rw [Finset.sum_filter]; apply Finset.sum_congr rfl; intro p _
            split_ifs <;> simp [g2]
          rw [hfilt_p]
          have hsigma : ∑ a : {c : Fin q // c ∈ L i},
                ∑ b ∈ Finset.univ.filter (fun b : {c : Fin q // c ∈ L i} => a.1 < b.1), g2 a.1 b.1 =
              ∑ ab ∈ (Finset.univ : Finset ({c : Fin q // c ∈ L i} × {c : Fin q // c ∈ L i})).filter
                (fun ab => ab.1.1 < ab.2.1), g2 ab.1.1 ab.2.1 := by
            simp_rw [Finset.sum_filter]; rw [Fintype.sum_prod_type]
          rw [hsigma]
          refine Finset.sum_bij
            (fun p hp => (⟨p.1.1, (Finset.mem_filter.mp hp).2.1⟩, ⟨p.1.2, (Finset.mem_filter.mp hp).2.2⟩))
            (fun p hp => Finset.mem_filter.mpr ⟨Finset.mem_univ _, p.2⟩)
            (fun p₁ _ p₂ _ h => by
              have h1 := congr_arg (fun z => z.1.1) h
              have h2 := congr_arg (fun z => z.2.1) h
              exact Subtype.ext (Prod.ext h1 h2))
            (fun ab hab => ⟨⟨(ab.1.1, ab.2.1), (Finset.mem_filter.mp hab).2⟩,
              Finset.mem_filter.mpr ⟨Finset.mem_univ _, ab.1.2, ab.2.2⟩, rfl⟩)
            (fun _ _ => rfl)
        rw [hpairs, h2x]; ring
      rw [hsym_sum]
      have hsbp := BooleanCube.sum_min_sq_diff_le (fun a : {c : Fin q // c ∈ L i} => m a.1)
        (fun a => Nat.cast_nonneg _) (fun a => u i a.1)
      refine hsbp.trans (le_of_eq ?_)
      rw [Fintype.card_coe]
      congr 1
      -- `∑ a ∈ L i, m a * u i a ^ 2 = ∑ x, u i (x.val i) ^ 2`!
      rw [Finset.sum_coe_sort (L i) (fun c => m c * u i c ^ 2)]
      have hfib : ∑ x : ListColoring H L, u i (x.val i) ^ 2 =
          ∑ c ∈ L i, ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c), u i (x.val i) ^ 2 :=
        (Finset.sum_fiberwise_of_maps_to (fun x _ => x.mem_list i) _).symm
      rw [hfib]
      apply Finset.sum_congr rfl; intro c _
      have hconst : ∀ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c),
          u i (x.val i) ^ 2 = u i c ^ 2 := fun x hx => by rw [(Finset.mem_filter.mp hx).2]
      rw [Finset.sum_congr rfl hconst, Finset.sum_const, nsmul_eq_mul]
    -- Combine `hgap`, `hdir_bound`, and `(1 - ε) * spare i < w i`!
    have hcomb : ∑ x : ListColoring H L, f x ^ 2 ≤
        ∑ i : V, (1 / w i) * ((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2 :=
      hgap.trans hdir_bound
    have hmul : (1 - ε) * ∑ x : ListColoring H L, f x ^ 2 ≤
        ∑ i : V, ((1 - ε) / w i) * ((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2 := by
      have h1 := mul_le_mul_of_nonneg_left hcomb (by linarith : 0 ≤ 1 - ε)
      refine h1.trans (le_of_eq ?_)
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro i _; ring
    refine hmul.trans ?_
    apply Finset.sum_le_sum; intro i _
    have hfrac : (1 - ε) / w i ≤ 1 / (spare H L i : ℝ) := by
      rw [div_le_div_iff₀ (hwpos i) (hsp_pos i)]
      linarith [(hw_mem i).1]
    have hnn : 0 ≤ ((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2 :=
      mul_nonneg (Nat.cast_nonneg _) (Finset.sum_nonneg fun _ _ => sq_nonneg _)
    calc ((1 - ε) / w i) * ((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2
        = ((1 - ε) / w i) * (((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2) := by ring
      _ ≤ (1 / (spare H L i : ℝ)) * (((L i).card : ℝ) * ∑ x : ListColoring H L, u i (x.val i) ^ 2) :=
          mul_le_mul_of_nonneg_right hfrac hnn
      _ = (((L i).card : ℝ) / (spare H L i : ℝ)) * ∑ x : ListColoring H L, u i (x.val i) ^ 2 := by ring
  -- Take `ε → 0⁺`!
  set LHS := ∑ x : ListColoring H L, f x ^ 2
  set RHS := ∑ i : V, (((L i).card : ℝ) / (spare H L i : ℝ)) *
    ∑ x : ListColoring H L, u i (x.val i) ^ 2
  by_contra hlt; push Not at hlt
  have hLHS_pos : 0 < LHS := lt_of_le_of_lt (by
    apply Finset.sum_nonneg; intro i _
    have hsp_pos : (0 : ℝ) < (spare H L i : ℝ) := by
      have hi : 2 ≤ spare H L i := hsp i
      exact_mod_cast (by omega : (0 : ℤ) < spare H L i)
    exact mul_nonneg (div_nonneg (Nat.cast_nonneg _) hsp_pos.le) (Finset.sum_nonneg fun _ _ => sq_nonneg _)) hlt
  let ε : ℝ := min (1 / 2) ((LHS - RHS) / (2 * LHS))
  have hε0 : 0 < ε := lt_min (by norm_num) (div_pos (by linarith) (by linarith))
  have hε1 : ε < 1 := lt_of_le_of_lt (min_le_left _ _) (by norm_num)
  have hε_le : ε ≤ (LHS - RHS) / (2 * LHS) := min_le_right _ _
  have hbound := heps_bound ε hε0 hε1
  have hεLHS : ε * LHS ≤ (LHS - RHS) / 2 := by
    have := mul_le_mul_of_nonneg_right hε_le hLHS_pos.le
    have hcancel : (LHS - RHS) / (2 * LHS) * LHS = (LHS - RHS) / 2 := by field_simp [hLHS_pos.ne']
    linarith
  linarith

end SingletonLocalObs

/-! ### 4. Duality (One-Site Variance Inequality, eq. 7.6) -/

section Duality

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

noncomputable def listAvg (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) : ℝ :=
  (∑ x : ListColoring H L, g x) / (Fintype.card (ListColoring H L) : ℝ)

noncomputable def listVar (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) : ℝ :=
  (∑ x : ListColoring H L, (g x - listAvg H L g) ^ 2) / (Fintype.card (ListColoring H L) : ℝ)

noncomputable def condExpSite (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) (i : V) (c : Fin q) : ℝ :=
  (∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c), g x) /
    ((Finset.univ.filter (fun x : ListColoring H L => x.val i = c)).card : ℝ)

lemma sum_condExpSite (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) (i : V) :
    ∑ x : ListColoring H L, condExpSite H L g i (x.val i) = ∑ x : ListColoring H L, g x := by
  rw [← Finset.sum_fiberwise (s := Finset.univ) (g := fun x : ListColoring H L => x.val i)
      (f := fun x => condExpSite H L g i (x.val i)),
      ← Finset.sum_fiberwise (s := Finset.univ) (g := fun x : ListColoring H L => x.val i) (f := g)]
  apply Finset.sum_congr rfl; intro c _
  let Fc := Finset.univ.filter fun x : ListColoring H L => x.val i = c
  have hconst : ∑ x ∈ Fc, condExpSite H L g i (x.val i) = (Fc.card : ℝ) * condExpSite H L g i c := by
    have : ∀ x ∈ Fc, condExpSite H L g i (x.val i) = condExpSite H L g i c := fun x hx => by
      rw [(Finset.mem_filter.mp hx).2]
    rw [Finset.sum_congr rfl this, Finset.sum_const, nsmul_eq_mul]
  change ∑ x ∈ Fc, condExpSite H L g i (x.val i) = ∑ x ∈ Fc, g x
  rw [hconst]
  by_cases h0 : Fc.card = 0
  · rw [Finset.card_eq_zero.mp h0]; simp
  · unfold condExpSite
    have hne : (Fc.card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr h0
    change (Fc.card : ℝ) * ((∑ x ∈ Fc, g x) / (Fc.card : ℝ)) = ∑ x ∈ Fc, g x
    field_simp [hne]

lemma sum_mul_condExpSite (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) (i : V) :
    ∑ x : ListColoring H L, g x * condExpSite H L g i (x.val i) =
      ∑ x : ListColoring H L, condExpSite H L g i (x.val i) ^ 2 := by
  rw [← Finset.sum_fiberwise (s := Finset.univ) (g := fun x : ListColoring H L => x.val i)
      (f := fun x => g x * condExpSite H L g i (x.val i)),
      ← Finset.sum_fiberwise (s := Finset.univ) (g := fun x : ListColoring H L => x.val i)
      (f := fun x => condExpSite H L g i (x.val i) ^ 2)]
  apply Finset.sum_congr rfl; intro c _
  let Fc := Finset.univ.filter fun x : ListColoring H L => x.val i = c
  change ∑ x ∈ Fc, g x * condExpSite H L g i (x.val i) =
    ∑ x ∈ Fc, condExpSite H L g i (x.val i) ^ 2
  have hl : ∑ x ∈ Fc, g x * condExpSite H L g i (x.val i) =
      (∑ x ∈ Fc, g x) * condExpSite H L g i c := by
    have : ∀ x ∈ Fc, g x * condExpSite H L g i (x.val i) = g x * condExpSite H L g i c := fun x hx => by
      rw [(Finset.mem_filter.mp hx).2]
    rw [Finset.sum_congr rfl this, ← Finset.sum_mul]
  have hr : ∑ x ∈ Fc, condExpSite H L g i (x.val i) ^ 2 = (Fc.card : ℝ) * condExpSite H L g i c ^ 2 := by
    have : ∀ x ∈ Fc, condExpSite H L g i (x.val i) ^ 2 = condExpSite H L g i c ^ 2 := fun x hx => by
      rw [(Finset.mem_filter.mp hx).2]
    rw [Finset.sum_congr rfl this, Finset.sum_const, nsmul_eq_mul]
  rw [hl, hr]
  by_cases h0 : Fc.card = 0
  · rw [Finset.card_eq_zero.mp h0]; simp
  · unfold condExpSite
    have hne : (Fc.card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr h0
    change (∑ x ∈ Fc, g x) * ((∑ x ∈ Fc, g x) / (Fc.card : ℝ)) =
      (Fc.card : ℝ) * ((∑ x ∈ Fc, g x) / (Fc.card : ℝ)) ^ 2
    field_simp [hne]

/-- **One-Site Variance Inequality (eq. 7.6)** by duality from Theorem 7.1! -/
theorem one_site_variance_ineq {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (hsp : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (g : ListColoring (ofSimpleGraph G) L → ℝ) :
    ∑ i : V, ((spare (ofSimpleGraph G) L i : ℝ) / ((L i).card : ℝ)) *
        listVar (ofSimpleGraph G) L (fun x => condExpSite (ofSimpleGraph G) L g i (x.val i)) ≤
      listVar (ofSimpleGraph G) L g := by
  let H := ofSimpleGraph G
  haveI : Nonempty (ListColoring H L) := listColoring_nonempty hsp
  let N : ℝ := (Fintype.card (ListColoring H L) : ℝ)
  have hNpos : 0 < N := Nat.cast_pos.mpr Fintype.card_pos
  let μ : ℝ := listAvg H L g
  let g₀ : ListColoring H L → ℝ := fun x => g x - μ
  have hg₀_sum : ∑ x : ListColoring H L, g₀ x = 0 := by
    simp only [g₀, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    unfold μ listAvg
    have hne : (Fintype.card (ListColoring H L) : ℝ) ≠ 0 := hNpos.ne'
    field_simp [hne]; ring
  have hcond_sub : ∀ (i : V) (x : ListColoring H L),
      condExpSite H L g₀ i (x.val i) = condExpSite H L g i (x.val i) - μ := fun i x => by
    unfold condExpSite
    let Fc := Finset.univ.filter fun y : ListColoring H L => y.val i = x.val i
    have hmem : x ∈ Fc := Finset.mem_filter.mpr ⟨Finset.mem_univ _, rfl⟩
    have hne : (Fc.card : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Finset.card_pos.mpr ⟨x, hmem⟩).ne'
    change (∑ y ∈ Fc, (g y - μ)) / (Fc.card : ℝ) = (∑ y ∈ Fc, g y) / (Fc.card : ℝ) - μ
    rw [Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul]
    field_simp [hne]
  have hvar_eq : ∀ i : V,
      listVar H L (fun x => condExpSite H L g i (x.val i)) =
        (∑ x : ListColoring H L, condExpSite H L g₀ i (x.val i) ^ 2) / N := fun i => by
    unfold listVar
    have havg : listAvg H L (fun x => condExpSite H L g i (x.val i)) = μ := by
      unfold listAvg μ; rw [sum_condExpSite]; rfl
    rw [havg]
    congr 1; apply Finset.sum_congr rfl; intro x _; rw [hcond_sub i x]
  -- Define dual test functions `u i c := (spare i / |L i|) * condExpSite g₀ i c`!
  let α : V → ℝ := fun i => (spare H L i : ℝ) / ((L i).card : ℝ)
  have hα_pos : ∀ i : V, 0 < α i := fun i => by
    have h1 : (0 : ℝ) < (spare H L i : ℝ) := by
      have hi : 2 ≤ spare H L i := hsp i
      exact_mod_cast (by omega : (0 : ℤ) < spare H L i)
    have h2 : (0 : ℝ) < ((L i).card : ℝ) := by
      have := degree_add_two_le_of_two_le_spare hsp i; exact_mod_cast (by omega : 0 < (L i).card)
    exact div_pos h1 h2
  let u : V → Fin q → ℝ := fun i c => α i * condExpSite H L g₀ i c
  have hu0 : ∀ i : V, ∑ x : ListColoring H L, u i (x.val i) = 0 := fun i => by
    dsimp only [u]; rw [← Finset.mul_sum, sum_condExpSite, hg₀_sum, mul_zero]
  let f : ListColoring H L → ℝ := fun x => ∑ i : V, u i (x.val i)
  let S : ℝ := ∑ i : V, α i * ∑ x : ListColoring H L, condExpSite H L g₀ i (x.val i) ^ 2
  have hS_nn : 0 ≤ S := Finset.sum_nonneg fun i _ =>
    mul_nonneg (hα_pos i).le (Finset.sum_nonneg fun _ _ => sq_nonneg _)
  have hinner : ∑ x : ListColoring H L, g₀ x * f x = S := by
    simp only [f, u, Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro i _
    have : ∑ x : ListColoring H L, g₀ x * (α i * condExpSite H L g₀ i (x.val i)) =
        α i * ∑ x : ListColoring H L, g₀ x * condExpSite H L g₀ i (x.val i) := by
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; ring
    rw [this, sum_mul_condExpSite]
  have hf_le : ∑ x : ListColoring H L, f x ^ 2 ≤ S := by
    have hobs := singleton_local_observation hsp u hu0
    refine hobs.trans (le_of_eq ?_)
    apply Finset.sum_congr rfl; intro i _
    have h1 : ∑ x : ListColoring H L, u i (x.val i) ^ 2 =
        α i ^ 2 * ∑ x : ListColoring H L, condExpSite H L g₀ i (x.val i) ^ 2 := by
      dsimp only [u]; rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro x _; ring
    rw [h1]
    have hsp_ne : (spare H L i : ℝ) ≠ 0 := by
      have hi : 2 ≤ spare H L i := hsp i
      exact_mod_cast (by omega : spare H L i ≠ 0)
    have hL_ne : ((L i).card : ℝ) ≠ 0 := by
      have := degree_add_two_le_of_two_le_spare hsp i; exact_mod_cast (by omega : (L i).card ≠ 0)
    dsimp only [α]
    change (((L i).card : ℝ) / (spare H L i : ℝ)) * (((spare H L i : ℝ) / ((L i).card : ℝ)) ^ 2 * _) =
      ((spare H L i : ℝ) / ((L i).card : ℝ)) * _
    field_simp [hsp_ne, hL_ne]
  have hCS : S ^ 2 ≤ (∑ x : ListColoring H L, g₀ x ^ 2) * S := by
    calc S ^ 2 = (∑ x : ListColoring H L, g₀ x * f x) ^ 2 := by rw [hinner]
      _ ≤ (∑ x : ListColoring H L, g₀ x ^ 2) * (∑ x : ListColoring H L, f x ^ 2) :=
          Finset.sum_mul_sq_le_sq_mul_sq Finset.univ g₀ f
      _ ≤ (∑ x : ListColoring H L, g₀ x ^ 2) * S :=
          mul_le_mul_of_nonneg_left hf_le (Finset.sum_nonneg fun _ _ => sq_nonneg _)
  have hS_le : S ≤ ∑ x : ListColoring H L, g₀ x ^ 2 := by
    rcases eq_or_lt_of_le hS_nn with h0 | hpos
    · rw [← h0]; exact Finset.sum_nonneg fun _ _ => sq_nonneg _
    · nlinarith
  have hfinal : S / N ≤ listVar H L g := by
    unfold listVar
    exact div_le_div_of_nonneg_right hS_le hNpos.le
  refine (le_of_eq ?_).trans hfinal
  dsimp only [S, α]
  rw [Finset.sum_div]
  apply Finset.sum_congr rfl; intro i _
  rw [hvar_eq i]; ring

end Duality

/-! ### 5. Corollary 7.3: Induction on `|V|` (`Var g ≤ (∑_i 2^{d_i}) D(g)`) -/

section PoincareInduction

variable {V : Type} [Fintype V] [DecidableEq V] {q : ℕ}

noncomputable def siteFiber (H : MultiGraph V) (L : V → Finset (Fin q))
    (i : V) (x : ListColoring H L) : Finset (ListColoring H L) :=
  Finset.univ.filter fun y => ∀ u : V, u ≠ i → y.val u = x.val u

noncomputable def siteMean (H : MultiGraph V) (L : V → Finset (Fin q))
    (i : V) (g : ListColoring H L → ℝ) (x : ListColoring H L) : ℝ :=
  (∑ y ∈ siteFiber H L i x, g y) / ((siteFiber H L i x).card : ℝ)

noncomputable def listSiteDirichlet (H : MultiGraph V) (L : V → Finset (Fin q))
    (i : V) (g : ListColoring H L → ℝ) : ℝ :=
  (∑ x : ListColoring H L, (g x - siteMean H L i g x) ^ 2) / (Fintype.card (ListColoring H L) : ℝ)

noncomputable def listTotalDirichlet (H : MultiGraph V) (L : V → Finset (Fin q))
    (g : ListColoring H L → ℝ) : ℝ :=
  ∑ i : V, listSiteDirichlet H L i g

/-- The weight `F(G) = ∑_i 2^{d_i}` from Corollary 7.3 of Shi–Shao. -/
noncomputable def poincareConst (G : SimpleGraph V) : ℝ :=
  ∑ i : V, (2 : ℝ) ^ G.degree i

/-- Key combinatorial inequality of Corollary 7.3:
for `r_i = 2 / (d_i + 2)`, `∑_i r_i * (F(G) - F(G - i)) ≥ F(G)`! -/
lemma poincareConst_deletion_ineq (G : SimpleGraph V) :
    poincareConst G ≤
      ∑ i : V, (2 / ((G.degree i : ℝ) + 2)) * (poincareConst G - poincareConst (delSG G i)) := by
  let a : V → ℝ := fun i => (2 : ℝ) ^ G.degree i
  let r : V → ℝ := fun i => 2 / ((G.degree i : ℝ) + 2)
  -- Step 1: For each `i : V`, `F(G) - F(G - i) = a i + ∑_{j ~ i} a j / 2`!
  have hdiff : ∀ i : V, poincareConst G - poincareConst (delSG G i) =
      a i + ∑ j : V, if G.Adj i j then a j / 2 else 0 := by
    intro i
    unfold poincareConst
    rw [← Finset.add_sum_erase Finset.univ (fun j => (2 : ℝ) ^ G.degree j) (Finset.mem_univ i)]
    have hdel : ∑ u : {u : V // u ≠ i}, (2 : ℝ) ^ (delSG G i).degree u =
        ∑ j ∈ Finset.univ.erase i, (2 : ℝ) ^ (G.degree j - if G.Adj j i then 1 else 0) := by
      refine Finset.sum_bij (fun u _ => u.1)
        (fun u _ => Finset.mem_erase.mpr ⟨u.2, Finset.mem_univ _⟩)
        (fun _ _ _ _ h => Subtype.ext h)
        (fun j hj => ⟨⟨j, (Finset.mem_erase.mp hj).1⟩, Finset.mem_univ _, rfl⟩)
        (fun u _ => by have := delSG_degree_add G i u; congr 1; omega)
    rw [hdel, add_sub_assoc, ← Finset.sum_sub_distrib]
    congr 1
    have hzero_i : (if G.Adj i i then a i / 2 else 0) = 0 := by simp [G.loopless.irrefl i]
    rw [← Finset.add_sum_erase Finset.univ (fun j => if G.Adj i j then a j / 2 else 0) (Finset.mem_univ i),
      hzero_i, zero_add]
    apply Finset.sum_congr rfl; intro j _
    by_cases hadj : G.Adj i j
    · have hadj' : G.Adj j i := hadj.symm
      have hdpos : 1 ≤ G.degree j := by
        have hmem : i ∈ G.neighborFinset j := (SimpleGraph.mem_neighborFinset G j i).mpr hadj'
        exact Finset.card_pos.mpr ⟨i, hmem⟩
      simp only [hadj, hadj', ↓reduceIte, a]
      have hpow : (2 : ℝ) ^ G.degree j = (2 : ℝ) ^ (G.degree j - 1) * 2 := by
        conv_lhs => rw [← Nat.sub_add_cancel hdpos, pow_succ]
      linarith
    · have hadj' : ¬ G.Adj j i := fun h => hadj h.symm
      simp [hadj, hadj']
  -- Step 2: Notice `r i * (1 + d_i / 2) = 1`!
  have hr_id : ∀ i : V, r i * (1 + (G.degree i : ℝ) / 2) = 1 := fun i => by
    dsimp only [r]; have hpos : (G.degree i : ℝ) + 2 ≠ 0 := by positivity
    field_simp [hpos]; ring
  have hr_sum_deg : ∀ i : V, ∑ j : V, (if G.Adj i j then r i * a i / 2 else 0) =
      r i * ((G.degree i : ℝ) / 2) * a i := fun i => by
    rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    have hcard : (Finset.univ.filter (G.Adj i)).card = G.degree i := by
      rw [SimpleGraph.degree, SimpleGraph.neighborFinset_def]; congr 1; ext j; simp [SimpleGraph.mem_neighborSet]
    rw [hcard]; ring
  -- Compute `(∑_i r_i (F(G) - F(G - i))) - F(G) = (1/4) ∑_i ∑_{j ~ i} (r_i - r_j) (a_j - a_i) ≥ 0`!
  have hident : (∑ i : V, r i * (poincareConst G - poincareConst (delSG G i))) - poincareConst G =
      (1 / 4 : ℝ) * ∑ i : V, ∑ j : V, if G.Adj i j then (r i - r j) * (a j - a i) else 0 := by
    have h1 : ∑ i : V, r i * (poincareConst G - poincareConst (delSG G i)) =
        (∑ i : V, r i * a i) + ∑ i : V, ∑ j : V, if G.Adj i j then r i * a j / 2 else 0 := by
      simp_rw [hdiff, mul_add, Finset.sum_add_distrib]
      congr 1; apply Finset.sum_congr rfl; intro i _
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro j _
      split_ifs <;> ring
    have h2 : poincareConst G =
        (∑ i : V, r i * a i) + ∑ i : V, ∑ j : V, if G.Adj i j then r i * a i / 2 else 0 := by
      unfold poincareConst
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro i _
      rw [hr_sum_deg i]
      calc (2 : ℝ) ^ G.degree i = 1 * a i := by dsimp only [a]; ring
        _ = (r i * (1 + (G.degree i : ℝ) / 2)) * a i := by rw [hr_id i]
        _ = r i * a i + r i * ((G.degree i : ℝ) / 2) * a i := by ring
    rw [h1, h2]
    have hsub : ((∑ i : V, r i * a i) + ∑ i : V, ∑ j : V, if G.Adj i j then r i * a j / 2 else 0) -
        ((∑ i : V, r i * a i) + ∑ i : V, ∑ j : V, if G.Adj i j then r i * a i / 2 else 0) =
        ∑ i : V, ∑ j : V, if G.Adj i j then (1 / 2 : ℝ) * r i * (a j - a i) else 0 := by
      have : ∀ f₁ f₂ : V → ℝ, ((∑ i, r i * a i) + ∑ i, f₁ i) - ((∑ i, r i * a i) + ∑ i, f₂ i) =
          ∑ i, (f₁ i - f₂ i) := fun f₁ f₂ => by rw [Finset.sum_sub_distrib]; ring
      rw [this]; apply Finset.sum_congr rfl; intro i _
      rw [← Finset.sum_sub_distrib]; apply Finset.sum_congr rfl; intro j _
      split_ifs <;> ring
    rw [hsub]
    have hswap : ∑ i : V, ∑ j : V, (if G.Adj i j then (1 / 2 : ℝ) * r i * (a j - a i) else 0) =
        ∑ i : V, ∑ j : V, (if G.Adj i j then (1 / 2 : ℝ) * r j * (a i - a j) else 0) := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl; intro i _
      apply Finset.sum_congr rfl; intro j _
      simp [G.adj_comm]
    have havg : 2 * ∑ i : V, ∑ j : V, (if G.Adj i j then (1 / 2 : ℝ) * r i * (a j - a i) else 0) =
        ∑ i : V, ∑ j : V, if G.Adj i j then (1 / 2 : ℝ) * (r i - r j) * (a j - a i) else 0 := by
      rw [two_mul]
      conv_lhs => rhs; rw [hswap]
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro i _
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro j _
      split_ifs <;> ring
    have hpull : (1 / 4 : ℝ) * ∑ i : V, ∑ j : V, (if G.Adj i j then (r i - r j) * (a j - a i) else 0) =
        (1 / 2 : ℝ) * ∑ i : V, ∑ j : V, if G.Adj i j then (1 / 2 : ℝ) * (r i - r j) * (a j - a i) else 0 := by
      rw [Finset.mul_sum, Finset.mul_sum]
      apply Finset.sum_congr rfl; intro i _
      rw [Finset.mul_sum, Finset.mul_sum]
      apply Finset.sum_congr rfl; intro j _
      split_ifs <;> ring
    linarith
  have hnn : 0 ≤ (1 / 4 : ℝ) * ∑ i : V, ∑ j : V, if G.Adj i j then (r i - r j) * (a j - a i) else 0 := by
    apply mul_nonneg (by norm_num)
    apply Finset.sum_nonneg; intro i _
    apply Finset.sum_nonneg; intro j _
    split_ifs
    · -- `(r i - r j) * (a j - a i) ≥ 0` since `r` is decreasing in degree and `a` is increasing!
      rcases le_total (G.degree i) (G.degree j) with hle | hle
      · have hr : r j ≤ r i := by
          dsimp only [r]
          have h1 : (0 : ℝ) < (G.degree i : ℝ) + 2 := by positivity
          have h2 : (G.degree i : ℝ) + 2 ≤ (G.degree j : ℝ) + 2 := by exact_mod_cast Nat.add_le_add_right hle 2
          exact div_le_div_of_nonneg_left (by norm_num) h1 h2
        have ha : a i ≤ a j := pow_le_pow_right₀ (by norm_num) hle
        exact mul_nonneg (sub_nonneg.mpr hr) (sub_nonneg.mpr ha)
      · have hr : r i ≤ r j := by
          dsimp only [r]
          have h1 : (0 : ℝ) < (G.degree j : ℝ) + 2 := by positivity
          have h2 : (G.degree j : ℝ) + 2 ≤ (G.degree i : ℝ) + 2 := by exact_mod_cast Nat.add_le_add_right hle 2
          exact div_le_div_of_nonneg_left (by norm_num) h1 h2
        have ha : a j ≤ a i := pow_le_pow_right₀ (by norm_num) hle
        exact mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.mpr hr) (sub_nonpos.mpr ha)
    · rfl
  linarith

/-- Canonical bijection between `{x : ListColoring G L // x.val i = c}` and
`ListColoring (delSG G i) (pinListSG G L i c)` for `c ∈ L i`! -/
noncomputable def pinFiberEquiv (G : SimpleGraph V) (L : V → Finset (Fin q))
    (i : V) (c : Fin q) (hc : c ∈ L i) :
    {x : ListColoring (ofSimpleGraph G) L // x.val i = c} ≃
      ListColoring (ofSimpleGraph (delSG G i)) (pinListSG G L i c) where
  toFun x :=
    { val := fun u => x.1.val u.1
      mem_list := fun u => by
        unfold pinListSG
        by_cases hadj : G.Adj u.1 i
        · simp only [hadj, ↓reduceIte]
          refine Finset.mem_erase.mpr ⟨fun heq => x.1.proper u.1 i ((ofSimpleGraph_adj G u.1 i).mpr hadj)
            (heq.trans x.2.symm), x.1.mem_list u.1⟩
        · simp only [hadj, ↓reduceIte]; exact x.1.mem_list u.1
      proper := fun a b hadj =>
        x.1.proper a.1 b.1 ((ofSimpleGraph_adj G a.1 b.1).mpr ((ofSimpleGraph_adj (delSG G i) a b).mp hadj)) }
  invFun ζ :=
    ⟨{ val := fun u => if hu : u = i then c else ζ.val ⟨u, hu⟩
       mem_list := fun u => by
         by_cases hu : u = i
         · subst hu; simpa using hc
         · simp only [hu, ↓reduceDIte]
           have hm := ζ.mem_list ⟨u, hu⟩
           unfold pinListSG at hm
           by_cases hadj : G.Adj u i
           · simp only [hadj, ↓reduceIte] at hm; exact Finset.mem_of_mem_erase hm
           · simp only [hadj, ↓reduceIte] at hm; exact hm
       proper := fun a b hadj => by
         rw [ofSimpleGraph_adj] at hadj
         by_cases ha : a = i
         · subst ha
           have hb : b ≠ a := hadj.ne.symm
           simp only [↓reduceDIte, hb]
           have hm := ζ.mem_list ⟨b, hb⟩
           unfold pinListSG at hm
           simp only [hadj.symm, ↓reduceIte] at hm
           exact (Finset.ne_of_mem_erase hm).symm
         · by_cases hb : b = i
           · subst hb
             simp only [ha, ↓reduceDIte]
             have hm := ζ.mem_list ⟨a, ha⟩
             unfold pinListSG at hm
             simp only [hadj, ↓reduceIte] at hm
             exact Finset.ne_of_mem_erase hm
           · simp only [ha, hb, ↓reduceDIte]
             exact ζ.proper ⟨a, ha⟩ ⟨b, hb⟩ ((ofSimpleGraph_adj (delSG G i) ⟨a, ha⟩ ⟨b, hb⟩).mpr hadj) },
     by simp⟩
  left_inv x := by
    apply Subtype.ext; apply ListColoring.ext; intro u
    by_cases hu : u = i
    · subst hu; simp [x.2]
    · simp [hu]
  right_inv ζ := by
    apply ListColoring.ext; intro u; simp [u.2]

/-- **Corollary 7.3 (Poincaré Inequality for `≥ 2` spare colors)** by induction on `|V|`! -/
theorem listColoring_poincare {G : SimpleGraph V} {L : V → Finset (Fin q)}
    (hsp : ∀ v, 2 ≤ spare (ofSimpleGraph G) L v)
    (g : ListColoring (ofSimpleGraph G) L → ℝ) :
    listVar (ofSimpleGraph G) L g ≤
      poincareConst G * listTotalDirichlet (ofSimpleGraph G) L g := by
  suffices ∀ (n : ℕ) (W : Type) [Fintype W] [DecidableEq W]
      (G : SimpleGraph W) (L : W → Finset (Fin q)),
      Fintype.card W = n → (∀ v, 2 ≤ spare (ofSimpleGraph G) L v) →
      ∀ g : ListColoring (ofSimpleGraph G) L → ℝ,
        listVar (ofSimpleGraph G) L g ≤
          poincareConst G * listTotalDirichlet (ofSimpleGraph G) L g by
    exact this (Fintype.card V) V G L rfl hsp g
  intro n
  induction n with
  | zero =>
    intro W _ _ G L hcard hsp g
    haveI : IsEmpty W := Fintype.card_eq_zero_iff.mp hcard
    have huniq : ∀ x y : ListColoring (ofSimpleGraph G) L, x = y := fun x y =>
      ListColoring.ext fun v => (IsEmpty.false v).elim
    obtain ⟨x₀⟩ := listColoring_nonempty hsp
    haveI : Unique (ListColoring (ofSimpleGraph G) L) := ⟨⟨x₀⟩, fun x => huniq x x₀⟩
    have hvar0 : listVar (ofSimpleGraph G) L g = 0 := by
      unfold listVar listAvg; simp
    rw [hvar0]; unfold poincareConst listTotalDirichlet; simp
  | succ n ih =>
    intro W _ _ G L hcard hsp g
    let H := ofSimpleGraph G
    haveI : Nonempty (ListColoring H L) := listColoring_nonempty hsp
    let N : ℝ := (Fintype.card (ListColoring H L) : ℝ)
    have hNpos : 0 < N := Nat.cast_pos.mpr Fintype.card_pos
    rcases Nat.eq_zero_or_pos n with rfl | hn_pos
    · -- Base case `|W| = 1`: `poincareConst G = 1` and `listTotalDirichlet = listVar`!
      obtain ⟨v₀⟩ := Fintype.card_pos_iff.mp (by omega : 0 < Fintype.card W)
      have hsub : Subsingleton W := Fintype.card_le_one_iff_subsingleton.mp (by omega)
      haveI : Unique W := ⟨⟨v₀⟩, fun w => Subsingleton.elim w v₀⟩
      have hdeg0 : G.degree v₀ = 0 := by
        rw [SimpleGraph.degree, Finset.card_eq_zero]; ext w
        simp only [SimpleGraph.mem_neighborFinset, Finset.notMem_empty, iff_false]
        rw [Subsingleton.elim w v₀]; exact G.loopless.irrefl v₀
      have hF1 : poincareConst G = 1 := by
        unfold poincareConst; rw [Fintype.sum_unique, Subsingleton.elim default v₀, hdeg0]; simp
      have hsf : ∀ x : ListColoring H L, siteFiber H L v₀ x = Finset.univ := fun x => by
        ext y; simp only [siteFiber, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
        intro u hu; exact (hu (Subsingleton.elim u v₀)).elim
      have hsm : ∀ x : ListColoring H L, siteMean H L v₀ g x = listAvg H L g := fun x => by
        unfold siteMean listAvg; rw [hsf x, Finset.card_univ]
      have hdir : listTotalDirichlet H L g = listVar H L g := by
        unfold listTotalDirichlet listSiteDirichlet listVar
        rw [Fintype.sum_unique, Subsingleton.elim default v₀]
        congr 1; apply Finset.sum_congr rfl; intro x _
        rw [hsm x]
      rw [hF1, hdir, one_mul]
    · -- Inductive step `|W| = n + 1 ≥ 2`!
      let r : W → ℝ := fun i => 2 / ((G.degree i : ℝ) + 2)
      let R : ℝ := ∑ i : W, r i
      -- `r i ≤ spare i / |L i|` for every `i : W`!
      have hr_le : ∀ i : W, r i ≤ (spare H L i : ℝ) / ((L i).card : ℝ) := fun i => by
        dsimp only [r]
        have h1 : (0 : ℝ) < (G.degree i : ℝ) + 2 := by positivity
        have hsp_nat := degree_add_two_le_of_two_le_spare hsp i
        have h2 : (0 : ℝ) < ((L i).card : ℝ) := by exact_mod_cast (by omega : 0 < (L i).card)
        rw [div_le_div_iff₀ h1 h2, spare_ofSimpleGraph]
        push_cast
        have hsp_r : (G.degree i : ℝ) + 2 ≤ ((L i).card : ℝ) := by exact_mod_cast hsp_nat
        have hd_r : (0 : ℝ) ≤ (G.degree i : ℝ) := Nat.cast_nonneg _
        nlinarith
      -- `R > 1` since `|W| ≥ 2` and `G.degree i ≤ |W| - 1`!
      have hR_gt : 1 < R := by
        have hdeg_le : ∀ i : W, G.degree i ≤ n := fun i => by
          have h1 : (G.neighborFinset i).card ≤ (Finset.univ.erase i).card :=
            Finset.card_le_card (fun j hj => Finset.mem_erase.mpr
              ⟨((SimpleGraph.mem_neighborFinset G i j).mp hj).ne.symm, Finset.mem_univ j⟩)
          rw [Finset.card_erase_of_mem (Finset.mem_univ i), Finset.card_univ, hcard] at h1
          exact h1
        have hri_ge : ∀ i : W, 2 / ((n : ℝ) + 2) ≤ r i := fun i => by
          dsimp only [r]
          have h1 : (0 : ℝ) < (G.degree i : ℝ) + 2 := by positivity
          have h2 : (G.degree i : ℝ) + 2 ≤ (n : ℝ) + 2 := by exact_mod_cast Nat.add_le_add_right (hdeg_le i) 2
          exact div_le_div_of_nonneg_left (by norm_num) h1 h2
        have hsum_ge : ((n + 1 : ℕ) : ℝ) * (2 / ((n : ℝ) + 2)) ≤ R := by
          calc ((n + 1 : ℕ) : ℝ) * (2 / ((n : ℝ) + 2))
              = ∑ _i : W, (2 / ((n : ℝ) + 2)) := by
                  rw [Finset.sum_const, Finset.card_univ, hcard, nsmul_eq_mul]
            _ ≤ ∑ i : W, r i := Finset.sum_le_sum fun i _ => hri_ge i
        have hgt : 1 < ((n + 1 : ℕ) : ℝ) * (2 / ((n : ℝ) + 2)) := by
          have hpos : (0 : ℝ) < (n : ℝ) + 2 := by positivity
          have hn1 : (1 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn_pos
          rw [← mul_div_assoc, one_lt_div hpos]
          push_cast; linarith
        linarith
      -- Step A: One-site inequality gives `(R - 1) * listVar g ≤ ∑ i, r i * (listVar g - listVar (condExp i))`!
      have h1site : ∑ i : W, r i * listVar H L (fun x => condExpSite H L g i (x.val i)) ≤ listVar H L g := by
        refine (Finset.sum_le_sum fun i _ => ?_).trans (one_site_variance_ineq hsp g)
        exact mul_le_mul_of_nonneg_right (hr_le i)
          (div_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _) hNpos.le)
      have hR_sub : (R - 1) * listVar H L g ≤
          ∑ i : W, r i * (listVar H L g - listVar H L (fun x => condExpSite H L g i (x.val i))) := by
        have : ∑ i : W, r i * (listVar H L g - listVar H L (fun x => condExpSite H L g i (x.val i))) =
            R * listVar H L g - ∑ i : W, r i * listVar H L (fun x => condExpSite H L g i (x.val i)) := by
          simp_rw [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul]; rfl
        linarith
      -- Step B: For each `i : W`, bound `listVar g - listVar (condExp i)` by IH on `delSG G i`!
      have hcond_bound : ∀ i : W,
          listVar H L g - listVar H L (fun x => condExpSite H L g i (x.val i)) ≤
            poincareConst (delSG G i) * listTotalDirichlet H L g := by
        intro i
        -- Law of Total Variance: `listVar g - listVar (condExp i) = (∑ x, (g x - condExp i (x.val i))^2) / N`!
        have hLTV : listVar H L g - listVar H L (fun x => condExpSite H L g i (x.val i)) =
            (∑ x : ListColoring H L, (g x - condExpSite H L g i (x.val i)) ^ 2) / N := by
          unfold listVar
          have havg : listAvg H L (fun x => condExpSite H L g i (x.val i)) = listAvg H L g := by
            unfold listAvg; rw [sum_condExpSite]
          rw [havg, ← sub_div]; congr 1
          have hcross : ∑ x : ListColoring H L,
              (g x - condExpSite H L g i (x.val i)) * (condExpSite H L g i (x.val i) - listAvg H L g) = 0 := by
            have h1 : ∀ x : ListColoring H L,
                (g x - condExpSite H L g i (x.val i)) * (condExpSite H L g i (x.val i) - listAvg H L g) =
                (g x * condExpSite H L g i (x.val i) - condExpSite H L g i (x.val i) ^ 2) -
                  listAvg H L g * (g x - condExpSite H L g i (x.val i)) := fun x => by ring
            simp_rw [h1, Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
            rw [sum_mul_condExpSite, sum_condExpSite]; ring
          have hexp : ∑ x : ListColoring H L, (g x - listAvg H L g) ^ 2 =
              (∑ x : ListColoring H L, (g x - condExpSite H L g i (x.val i)) ^ 2) +
              (∑ x : ListColoring H L, (condExpSite H L g i (x.val i) - listAvg H L g) ^ 2) +
              2 * ∑ x : ListColoring H L,
                (g x - condExpSite H L g i (x.val i)) * (condExpSite H L g i (x.val i) - listAvg H L g) := by
            have : ∀ x : ListColoring H L, (g x - listAvg H L g) ^ 2 =
                (g x - condExpSite H L g i (x.val i)) ^ 2 +
                (condExpSite H L g i (x.val i) - listAvg H L g) ^ 2 +
                2 * ((g x - condExpSite H L g i (x.val i)) * (condExpSite H L g i (x.val i) - listAvg H L g)) :=
              fun x => by ring
            simp_rw [this, Finset.sum_add_distrib, ← Finset.mul_sum]
          linarith
        rw [hLTV]
        -- Partition by `c = x.val i ∈ L i` and apply IH to each fiber!
        have hfib_sum : ∑ x : ListColoring H L, (g x - condExpSite H L g i (x.val i)) ^ 2 =
            ∑ c ∈ L i, ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c),
              (g x - condExpSite H L g i c) ^ 2 := by
          rw [← Finset.sum_fiberwise_of_maps_to (fun x _ => x.mem_list i)]
          apply Finset.sum_congr rfl; intro c _
          apply Finset.sum_congr rfl; intro x hx; rw [(Finset.mem_filter.mp hx).2]
        have hfib_le : ∀ c ∈ L i,
            ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c),
              (g x - condExpSite H L g i c) ^ 2 ≤
            poincareConst (delSG G i) * ∑ j ∈ Finset.univ.erase i,
              ∑ x ∈ Finset.univ.filter (fun x : ListColoring H L => x.val i = c),
                (g x - siteMean H L j g x) ^ 2 := by
          intro c hc
          let Gi := delSG G i
          let Li := pinListSG G L i c
          let Hi := ofSimpleGraph Gi
          let e := pinFiberEquiv G L i c hc
          let gc : ListColoring Hi Li → ℝ := fun ζ => g (e.symm ζ).1
          have hcard_i : Fintype.card {u : W // u ≠ i} = n := by
            rw [Fintype.card_subtype_compl, Fintype.card_subtype_eq]; omega
          have hIH := ih {u : W // u ≠ i} Gi Li hcard_i (spare_pinListSG_ge hsp i c) gc
          let Fc := Finset.univ.filter fun x : ListColoring H L => x.val i = c
          have hFc_card : Fc.card = Fintype.card (ListColoring Hi Li) := by
            rw [← Fintype.card_congr e, Fintype.card_subtype]
          have hsum_Fc : ∀ F : ListColoring H L → ℝ,
              ∑ x ∈ Fc, F x = ∑ ζ : ListColoring Hi Li, F (e.symm ζ).1 := fun F => by
            rw [Finset.sum_subtype Fc (p := fun x : ListColoring H L => x.val i = c) (fun _ => by simp [Fc]) F]
            exact (Fintype.sum_equiv e.symm _ _ (fun _ => rfl)).symm
          have havg_eq : condExpSite H L g i c = listAvg Hi Li gc := by
            unfold condExpSite listAvg
            change (∑ x ∈ Fc, g x) / (Fc.card : ℝ) = _
            rw [hsum_Fc g, hFc_card]
          have hlhs_c : ∑ x ∈ Fc, (g x - condExpSite H L g i c) ^ 2 =
              (Fintype.card (ListColoring Hi Li) : ℝ) * listVar Hi Li gc := by
            haveI : Nonempty (ListColoring Hi Li) := listColoring_nonempty (spare_pinListSG_ge hsp i c)
            have hne : (Fintype.card (ListColoring Hi Li) : ℝ) ≠ 0 :=
              Nat.cast_ne_zero.mpr Fintype.card_pos.ne'
            rw [hsum_Fc (fun x => (g x - condExpSite H L g i c) ^ 2), havg_eq]
            unfold listVar; field_simp [hne]; rfl
          -- Match `siteMean H L j.1 g (e.symm ζ).1 = siteMean Hi Li j gc ζ` for every `j : {u // u ≠ i}`!
          have hmean_eq : ∀ (j : {u : W // u ≠ i}) (ζ : ListColoring Hi Li),
              siteMean H L j.1 g (e.symm ζ).1 = siteMean Hi Li j gc ζ := by
            intro j ζ
            unfold siteMean
            let x := e.symm ζ
            have hsub_fib : ∀ y ∈ siteFiber H L j.1 x.1, y.val i = c := fun y hy => by
              rw [(Finset.mem_filter.mp hy).2 i j.2.symm, x.2]
            have hbij_card : (siteFiber H L j.1 x.1).card = (siteFiber Hi Li j ζ).card := by
              refine Finset.card_bij (fun y hy => e ⟨y, hsub_fib y hy⟩) ?_ ?_ ?_
              · intro y hy
                refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun u hu => ?_⟩
                have hu' : u.1 ≠ j.1 := fun h => hu (Subtype.ext h)
                have hy' := (Finset.mem_filter.mp hy).2 u.1 hu'
                change y.val u.1 = ζ.val u
                rw [hy']
                have hx_eq : e x = ζ := e.apply_symm_apply ζ
                exact congr_arg (fun z => z.val u) hx_eq
              · intro y₁ hy₁ y₂ hy₂ heq
                exact congr_arg Subtype.val (e.injective heq)
              · intro η hη
                refine ⟨(e.symm η).1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun u hu => ?_⟩, ?_⟩
                · by_cases hui : u = i
                  · subst hui; rw [(e.symm η).2, x.2]
                  · have h1 := (Finset.mem_filter.mp hη).2 ⟨u, hui⟩ (fun h => hu (congr_arg Subtype.val h))
                    have h2 : (e.symm η).1.val u = η.val ⟨u, hui⟩ := by simp [e, pinFiberEquiv, hui]
                    have h3 : x.1.val u = ζ.val ⟨u, hui⟩ := by simp [x, e, pinFiberEquiv, hui]
                    rw [h2, h3, h1]
                · simp
            have hbij_sum : ∑ y ∈ siteFiber H L j.1 x.1, g y =
                ∑ η ∈ siteFiber Hi Li j ζ, gc η := by
              refine Finset.sum_bij (fun y hy => e ⟨y, hsub_fib y hy⟩) ?_ ?_ ?_ ?_
              · intro y hy
                refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun u hu => ?_⟩
                have hu' : u.1 ≠ j.1 := fun h => hu (Subtype.ext h)
                have hy' := (Finset.mem_filter.mp hy).2 u.1 hu'
                change y.val u.1 = ζ.val u
                rw [hy']
                exact congr_arg (fun z => z.val u) (e.apply_symm_apply ζ)
              · intro y₁ hy₁ y₂ hy₂ heq
                exact congr_arg Subtype.val (e.injective heq)
              · intro η hη
                refine ⟨(e.symm η).1, Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun u hu => ?_⟩, ?_⟩
                · by_cases hui : u = i
                  · subst hui; rw [(e.symm η).2, x.2]
                  · have h1 := (Finset.mem_filter.mp hη).2 ⟨u, hui⟩ (fun h => hu (congr_arg Subtype.val h))
                    have h2 : (e.symm η).1.val u = η.val ⟨u, hui⟩ := by simp [e, pinFiberEquiv, hui]
                    have h3 : x.1.val u = ζ.val ⟨u, hui⟩ := by simp [x, e, pinFiberEquiv, hui]
                    rw [h2, h3, h1]
                · simp
              · intro y hy; simp [gc]
            rw [hbij_card, hbij_sum]
          have hrhs_c : ∑ j ∈ Finset.univ.erase i, ∑ x ∈ Fc, (g x - siteMean H L j g x) ^ 2 =
              (Fintype.card (ListColoring Hi Li) : ℝ) * listTotalDirichlet Hi Li gc := by
            haveI : Nonempty (ListColoring Hi Li) := listColoring_nonempty (spare_pinListSG_ge hsp i c)
            have hne : (Fintype.card (ListColoring Hi Li) : ℝ) ≠ 0 :=
              Nat.cast_ne_zero.mpr Fintype.card_pos.ne'
            unfold listTotalDirichlet listSiteDirichlet
            rw [Finset.mul_sum]
            symm
            refine Finset.sum_bij (fun j _ => j.1)
              (fun j _ => Finset.mem_erase.mpr ⟨j.2, Finset.mem_univ _⟩)
              (fun _ _ _ _ h => Subtype.ext h)
              (fun j hj => ⟨⟨j, (Finset.mem_erase.mp hj).1⟩, Finset.mem_univ _, rfl⟩)
              (fun j _ => ?_)
            rw [hsum_Fc (fun x => (g x - siteMean H L j.1 g x) ^ 2)]
            have heq_s : ∑ ζ : ListColoring Hi Li, (gc ζ - siteMean Hi Li j gc ζ) ^ 2 =
                ∑ ζ : ListColoring Hi Li, (g (e.symm ζ).1 - siteMean H L j.1 g (e.symm ζ).1) ^ 2 :=
              Finset.sum_congr rfl fun ζ _ => by rw [hmean_eq j ζ]
            rw [← heq_s]; field_simp [hne]
          change ∑ x ∈ Fc, (g x - condExpSite H L g i c) ^ 2 ≤ _
          rw [hlhs_c, hrhs_c]
          have hcard_nn : (0 : ℝ) ≤ (Fintype.card (ListColoring Hi Li) : ℝ) := Nat.cast_nonneg _
          have := mul_le_mul_of_nonneg_left hIH hcard_nn
          linarith
        -- Sum `hfib_le` over `c ∈ L i` and divide by `N > 0`!
        have hsum_c : ∑ x : ListColoring H L, (g x - condExpSite H L g i (x.val i)) ^ 2 ≤
            poincareConst (delSG G i) * ∑ j ∈ Finset.univ.erase i,
              ∑ x : ListColoring H L, (g x - siteMean H L j g x) ^ 2 := by
          rw [hfib_sum]
          refine (Finset.sum_le_sum hfib_le).trans (le_of_eq ?_)
          rw [← Finset.mul_sum, Finset.sum_comm]
          congr 1; apply Finset.sum_congr rfl; intro j _
          exact Finset.sum_fiberwise_of_maps_to (fun x _ => x.mem_list i) _
        have hF_nn : 0 ≤ poincareConst (delSG G i) := Finset.sum_nonneg fun _ _ => by positivity
        have hdrop : ∑ j ∈ Finset.univ.erase i, ∑ x : ListColoring H L, (g x - siteMean H L j g x) ^ 2 ≤
            ∑ j : W, ∑ x : ListColoring H L, (g x - siteMean H L j g x) ^ 2 :=
          Finset.sum_le_sum_of_subset_of_nonneg (Finset.erase_subset _ _) fun _ _ _ =>
            Finset.sum_nonneg fun _ _ => sq_nonneg _
        have htot_sum : (∑ x : ListColoring H L, (g x - condExpSite H L g i (x.val i)) ^ 2) / N ≤
            poincareConst (delSG G i) *
              ((∑ j : W, ∑ x : ListColoring H L, (g x - siteMean H L j g x) ^ 2) / N) := by
          rw [← mul_div_assoc]
          exact div_le_div_of_nonneg_right (hsum_c.trans (mul_le_mul_of_nonneg_left hdrop hF_nn)) hNpos.le
        refine htot_sum.trans (le_of_eq ?_)
        congr 1; unfold listTotalDirichlet listSiteDirichlet; rw [Finset.sum_div]
      -- Step C: Combine Step A, Step B, and `poincareConst_deletion_ineq`!
      have hdir_nn : 0 ≤ listTotalDirichlet H L g :=
        Finset.sum_nonneg fun i _ => div_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _) hNpos.le
      have hsum_Fdel : ∑ i : W, r i * poincareConst (delSG G i) ≤ (R - 1) * poincareConst G := by
        have hdel := poincareConst_deletion_ineq G
        have hexp : ∑ i : W, r i * (poincareConst G - poincareConst (delSG G i)) =
            R * poincareConst G - ∑ i : W, r i * poincareConst (delSG G i) := by
          simp_rw [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul]; rfl
        linarith
      have hfinal : (R - 1) * listVar H L g ≤ (R - 1) * (poincareConst G * listTotalDirichlet H L g) := by
        calc (R - 1) * listVar H L g
            ≤ ∑ i : W, r i * (listVar H L g - listVar H L (fun x => condExpSite H L g i (x.val i))) := hR_sub
          _ ≤ ∑ i : W, r i * (poincareConst (delSG G i) * listTotalDirichlet H L g) :=
              Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hcond_bound i) (by dsimp only [r]; positivity)
          _ = (∑ i : W, r i * poincareConst (delSG G i)) * listTotalDirichlet H L g := by
              rw [Finset.sum_mul]; apply Finset.sum_congr rfl; intro i _; ring
          _ ≤ ((R - 1) * poincareConst G) * listTotalDirichlet H L g :=
              mul_le_mul_of_nonneg_right hsum_Fdel hdir_nn
          _ = (R - 1) * (poincareConst G * listTotalDirichlet H L g) := by ring
      have hRm1 : 0 < R - 1 := by linarith
      nlinarith

end PoincareInduction

/-! ### 6. Bridge to `PC001542` and Proof of `glauberColoring_rapid_mixing` -/

section MainTheorem

/-- Canonical bijection between ordinary `q`-colorings `G.Coloring (Fin q)` and full-list
`ListColoring (ofSimpleGraph G) (fun _ => Finset.univ)`. -/
def fullListColoringEquiv {n q : ℕ} (G : SimpleGraph (Fin n)) :
    G.Coloring (Fin q) ≃ ListColoring (ofSimpleGraph G) (fun _ => (Finset.univ : Finset (Fin q))) where
  toFun σ :=
    { val := fun v => σ v
      mem_list := fun _ => Finset.mem_univ _
      proper := fun u v hadj => σ.valid ((ofSimpleGraph_adj G u v).mp hadj) }
  invFun x := SimpleGraph.Coloring.mk x.val fun hadj =>
    x.proper _ _ ((ofSimpleGraph_adj G _ _).mpr hadj)
  left_inv σ := RelHom.ext fun _ => rfl
  right_inv _ := ListColoring.ext fun _ => rfl

/-- Poincaré inequality for ordinary `q`-colorings of a graph with `G.maxDegree ≤ Δ` and `Δ + 2 ≤ q`! -/
theorem graphColoring_poincare {Δ q n : ℕ} (hq : Δ + 2 ≤ q)
    (G : SimpleGraph (Fin n)) (hdeg : G.maxDegree ≤ Δ)
    (f : G.Coloring (Fin q) → ℝ) :
    SpectralMixing.var f ≤ (n : ℝ) * (2 : ℝ) ^ Δ * SpectralMixing.totalDirichlet G f := by
  let H := ofSimpleGraph G
  let L : Fin n → Finset (Fin q) := fun _ => Finset.univ
  have hsp : ∀ v : Fin n, 2 ≤ spare H L v := fun v => by
    rw [spare_ofSimpleGraph]
    have hdv : G.degree v ≤ Δ := (G.degree_le_maxDegree v).trans hdeg
    have hcard : (L v).card = q := by simp [L]
    omega
  let e := fullListColoringEquiv (q := q) G
  let g : ListColoring H L → ℝ := fun x => f (e.symm x)
  have hpoinc := listColoring_poincare hsp g
  have hcard : Fintype.card (G.Coloring (Fin q)) = Fintype.card (ListColoring H L) :=
    Fintype.card_congr e
  have havg : SpectralMixing.avg f = listAvg H L g := by
    unfold SpectralMixing.avg listAvg
    rw [hcard]
    congr 1
    exact Fintype.sum_equiv e _ _ (fun σ => by simp [g])
  have hvar : SpectralMixing.var f = listVar H L g := by
    unfold SpectralMixing.var listVar
    rw [hcard, havg]
    congr 1
    exact Fintype.sum_equiv e _ _ (fun σ => by simp [g])
  have hdir : SpectralMixing.totalDirichlet G f = listTotalDirichlet H L g := by
    unfold SpectralMixing.totalDirichlet listTotalDirichlet
    apply Finset.sum_congr rfl; intro v _
    rw [SpectralMixing.siteDirichlet_eq_sq]
    unfold listSiteDirichlet
    rw [hcard]; congr 1
    refine Fintype.sum_equiv e _ _ (fun σ => ?_)
    have hmean : (SpectralMixing.siteProj G v).mulVec f σ = siteMean H L v g (e σ) := by
      unfold siteMean Matrix.mulVec dotProduct
      have hcard_fib : (siteFiber H L v (e σ)).card = (PC001542.availableColors G σ v).card := by
        rw [← SpectralMixing.card_fiber_eq_availableColors G σ v]
        refine Finset.card_bij (fun y _ => e.symm y)
          (fun y hy => by
            have hy' : ∀ w : Fin n, w ≠ v → y.val w = (e σ).val w := by simpa [siteFiber] using hy
            exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun w hw => (hy' w hw).symm⟩)
          (fun _ _ _ _ h => e.symm.injective h)
          (fun τ hτ => by
            have hτ' : ∀ w : Fin n, w ≠ v → σ w = τ w := (Finset.mem_filter.mp hτ).2
            refine ⟨e τ, ?_, e.symm_apply_apply τ⟩
            simpa [siteFiber, e, fullListColoringEquiv] using fun w hw => (hτ' w hw).symm)
      have hsum_fib : ∑ y ∈ siteFiber H L v (e σ), g y =
          ∑ τ ∈ Finset.univ.filter (fun τ : G.Coloring (Fin q) => ∀ w : Fin n, w ≠ v → σ w = τ w), f τ := by
        refine Finset.sum_bij (fun y _ => e.symm y)
          (fun y hy => by
            have hy' : ∀ w : Fin n, w ≠ v → y.val w = (e σ).val w := by simpa [siteFiber] using hy
            exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun w hw => (hy' w hw).symm⟩)
          (fun _ _ _ _ h => e.symm.injective h)
          (fun τ hτ => by
            have hτ' : ∀ w : Fin n, w ≠ v → σ w = τ w := (Finset.mem_filter.mp hτ).2
            refine ⟨e τ, ?_, e.symm_apply_apply τ⟩
            simpa [siteFiber, e, fullListColoringEquiv] using fun w hw => (hτ' w hw).symm)
          (fun _ _ => rfl)
      rw [hcard_fib, hsum_fib]
      simp_rw [SpectralMixing.siteProj_eq_simple]
      rw [Finset.sum_filter, Finset.sum_div]
      apply Finset.sum_congr rfl; intro τ _
      split_ifs <;> ring
    simp only [g, e.symm_apply_apply, hmean]
  have hF_le : poincareConst G ≤ (n : ℝ) * (2 : ℝ) ^ Δ := by
    unfold poincareConst
    calc ∑ i : Fin n, (2 : ℝ) ^ G.degree i
        ≤ ∑ _i : Fin n, (2 : ℝ) ^ Δ := Finset.sum_le_sum fun i _ =>
            pow_le_pow_right₀ (by norm_num) ((G.degree_le_maxDegree i).trans hdeg)
      _ = (n : ℝ) * (2 : ℝ) ^ Δ := by simp
  have hdir_nn : 0 ≤ listTotalDirichlet H L g :=
    Finset.sum_nonneg fun v _ => div_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _) (Nat.cast_nonneg _)
  rw [hvar, hdir]
  exact hpoinc.trans (mul_le_mul_of_nonneg_right hF_le hdir_nn)

/-- **Main Theorem (PC-001542)**: Rapid mixing of Glauber dynamics for proper `q`-colorings
at `q ≥ Δ + 2` on all bounded-degree graphs! -/
theorem glauberColoring_rapid_mixing_proved (Δ q : ℕ) (hΔ : 2 ≤ Δ) (hq : Δ + 2 ≤ q) :
    ∃ C k : ℕ, 0 < C ∧
      ∀ n : ℕ, 0 < n → ∀ G : SimpleGraph (Fin n), G.maxDegree ≤ Δ →
        ∀ σ : G.Coloring (Fin q),
          PC001542.distanceFromUniform G (C * n ^ k) σ ≤ (1 : ℝ) / 4 :=
  SpectralMixing.glauberColoring_rapid_mixing_of_poincare Δ q hΔ hq
    (fun _ _ G hdeg f => graphColoring_poincare hq G hdeg f)

end MainTheorem

end OneSiteAndInduction
end Mod_OneSiteAndInduction

theorem glauberColoring_rapid_mixing (Δ q : ℕ) (hΔ : 2 ≤ Δ) (hq : Δ + 2 ≤ q) :
    ∃ C k : ℕ, 0 < C ∧
      ∀ n : ℕ, 0 < n → ∀ G : SimpleGraph (Fin n), G.maxDegree ≤ Δ →
        ∀ σ : G.Coloring (Fin q),
          PC001542.distanceFromUniform G (C * n ^ k) σ ≤ (1 : ℝ) / 4 :=
  OneSiteAndInduction.glauberColoring_rapid_mixing_proved Δ q hΔ hq

