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

namespace PC002110

noncomputable section

open scoped BigOperators Matrix ComplexOrder

/-! ### Section 1: Linear Algebra, Unitary Extension, Polar Decomposition, & Contractions -/

section LinearAlgebra

lemma toEuclideanLin_apply_ofLp {m n : Type} [Fintype n] [DecidableEq n]
    (A : Matrix m n ℂ) (x : EuclideanSpace ℂ n) :
    (Matrix.toEuclideanLin A x).ofLp = A *ᵥ x.ofLp := by
  rfl

lemma toEuclideanLin_mul_eq_comp {l m n : Type}
    [Fintype m] [DecidableEq m] [Fintype n] [DecidableEq n]
    (A : Matrix l m ℂ) (B : Matrix m n ℂ) :
    Matrix.toEuclideanLin (A * B) =
      (Matrix.toEuclideanLin A).comp (Matrix.toEuclideanLin B) := by
  ext x i
  simp [toEuclideanLin_apply_ofLp, Matrix.mulVec_mulVec]

lemma toEuclideanLin_one_eq_id {n : Type} [Fintype n] [DecidableEq n] :
    Matrix.toEuclideanLin (1 : Matrix n n ℂ) = LinearMap.id := by
  ext x i
  simp [toEuclideanLin_apply_ofLp]

lemma star_dotProduct_eq_sum_norm_sq {n : Type} [Fintype n] (x : n → ℂ) :
    (star x ⬝ᵥ x).re = ∑ i, ‖x i‖ ^ 2 := by
  simp only [dotProduct, Pi.star_apply, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  have h : (starRingEnd ℂ) (x i) * x i = (Complex.normSq (x i) : ℂ) := by
    rw [mul_comm]; exact Complex.mul_conj (x i)
  rw [Complex.star_def, h, Complex.ofReal_re, Complex.normSq_eq_norm_sq]

lemma inner_toEuclideanLin_eq {m n : Type} [Fintype m] [Fintype n] [DecidableEq m] [DecidableEq n]
    (A : Matrix m n ℂ) (x y : EuclideanSpace ℂ n) :
    inner ℂ (Matrix.toEuclideanLin A x) (Matrix.toEuclideanLin A y) =
      inner ℂ (Matrix.toEuclideanLin (Aᴴ * A) x) y := by
  rw [toEuclideanLin_mul_eq_comp, LinearMap.comp_apply,
    Matrix.toEuclideanLin_conjTranspose_eq_adjoint, LinearMap.adjoint_inner_left]

/-- Fundamental unitary extension lemma: if `Xᴴ * X = Yᴴ * Y`, there exists a unitary `W`
with `W * Y = X`. Gives both polar decomposition (`Y = |X|`) and Stinespring unitary extension
(`V₀ᴴ * V₀ = 1 = V₁ᴴ * V₁`). -/
lemma exists_unitary_mul_eq_of_conjTranspose_mul_eq
    {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    (X Y : Matrix B A ℂ) (h : Xᴴ * X = Yᴴ * Y) :
    ∃ W : Matrix B B ℂ, Wᴴ * W = 1 ∧ W * Wᴴ = 1 ∧ W * Y = X := by
  let fX := Matrix.toEuclideanLin X
  let fY := Matrix.toEuclideanLin Y
  have hinner : ∀ u v : EuclideanSpace ℂ A, inner ℂ (fX u) (fX v) = inner ℂ (fY u) (fY v) := by
    intro u v
    rw [inner_toEuclideanLin_eq, inner_toEuclideanLin_eq, h]
  have hnorm : ∀ u : EuclideanSpace ℂ A, ‖fX u‖ = ‖fY u‖ := by
    intro u
    have hsq : ‖fX u‖ ^ 2 = ‖fY u‖ ^ 2 := by
      have h1 : (‖fX u‖ : ℂ) ^ 2 = inner ℂ (fX u) (fX u) := by
        simpa [sq] using (inner_self_eq_norm_sq_to_K (𝕜 := ℂ) (fX u)).symm
      have h2 : (‖fY u‖ : ℂ) ^ 2 = inner ℂ (fY u) (fY u) := by
        simpa [sq] using (inner_self_eq_norm_sq_to_K (𝕜 := ℂ) (fY u)).symm
      have h3 : ((‖fX u‖ ^ 2 : ℝ) : ℂ) = ((‖fY u‖ ^ 2 : ℝ) : ℂ) := by
        push_cast; rw [h1, h2, hinner]
      exact Complex.ofReal_injective h3
    nlinarith [norm_nonneg (fX u), norm_nonneg (fY u)]
  have hwell : ∀ u v : EuclideanSpace ℂ A, fY u = fY v → fX u = fX v := by
    intro u v huv
    have h0 : ‖fX (u - v)‖ = 0 := by
      rw [hnorm, map_sub, huv, sub_self, norm_zero]
    rw [norm_eq_zero, map_sub, sub_eq_zero] at h0
    exact h0
  let φFun : LinearMap.range fY → LinearMap.range fX := fun y =>
    ⟨fX (Classical.choose y.2), ⟨Classical.choose y.2, rfl⟩⟩
  have hφ_apply : ∀ u : EuclideanSpace ℂ A,
      (φFun ⟨fY u, ⟨u, rfl⟩⟩ : EuclideanSpace ℂ B) = fX u := by
    intro u
    exact hwell _ u (Classical.choose_spec (⟨u, rfl⟩ : fY u ∈ LinearMap.range fY))
  let φLin : LinearMap.range fY →ₗ[ℂ] LinearMap.range fX :=
    { toFun := φFun
      map_add' := by
        rintro ⟨_, u, rfl⟩ ⟨_, v, rfl⟩
        apply Subtype.ext
        have hsum : (⟨fY u, ⟨u, rfl⟩⟩ : LinearMap.range fY) + ⟨fY v, ⟨v, rfl⟩⟩ =
            ⟨fY (u + v), ⟨u + v, rfl⟩⟩ := by
          apply Subtype.ext; simp [map_add]
        rw [hsum, hφ_apply, Submodule.coe_add, hφ_apply, hφ_apply, map_add]
      map_smul' := by
        rintro c ⟨_, u, rfl⟩
        apply Subtype.ext
        have hsm : c • (⟨fY u, ⟨u, rfl⟩⟩ : LinearMap.range fY) =
            ⟨fY (c • u), ⟨c • u, rfl⟩⟩ := by
          apply Subtype.ext; simp [map_smul]
        rw [hsm, hφ_apply, RingHom.id_apply, Submodule.coe_smul, hφ_apply, map_smul] }
  let φIso : LinearMap.range fY →ₗᵢ[ℂ] LinearMap.range fX :=
    { toLinearMap := φLin
      norm_map' := by
        rintro ⟨_, u, rfl⟩
        change ‖(φFun ⟨fY u, ⟨u, rfl⟩⟩ : EuclideanSpace ℂ B)‖ = ‖fY u‖
        rw [hφ_apply, hnorm] }
  have hφSurj : Function.Surjective φIso := by
    rintro ⟨_, u, rfl⟩
    refine ⟨⟨fY u, ⟨u, rfl⟩⟩, ?_⟩
    apply Subtype.ext
    exact hφ_apply u
  let φ : LinearMap.range fY ≃ₗᵢ[ℂ] LinearMap.range fX :=
    LinearIsometryEquiv.ofSurjective φIso hφSurj
  have hrank : Module.finrank ℂ (LinearMap.range fY) = Module.finrank ℂ (LinearMap.range fX) :=
    φ.toLinearEquiv.finrank_eq
  have hrankOrth : Module.finrank ℂ (LinearMap.range fY)ᗮ =
      Module.finrank ℂ (LinearMap.range fX)ᗮ := by
    have h1 := Submodule.finrank_add_finrank_orthogonal (LinearMap.range fY)
    have h2 := Submodule.finrank_add_finrank_orthogonal (LinearMap.range fX)
    omega
  let bY := stdOrthonormalBasis ℂ (LinearMap.range fY)ᗮ
  let bX := stdOrthonormalBasis ℂ (LinearMap.range fX)ᗮ
  let ψ : (LinearMap.range fY)ᗮ ≃ₗᵢ[ℂ] (LinearMap.range fX)ᗮ :=
    bY.equiv bX (finCongr hrankOrth)
  let pY := (LinearMap.range fY).orthogonalProjectionOnto
  let qY := (LinearMap.range fY)ᗮ.orthogonalProjectionOnto
  let Ulin : EuclideanSpace ℂ B →ₗ[ℂ] EuclideanSpace ℂ B :=
    (LinearMap.range fX).subtype.comp (φ.toLinearMap.comp pY.toLinearMap) +
    (LinearMap.range fX)ᗮ.subtype.comp (ψ.toLinearMap.comp qY.toLinearMap)
  have hU_norm : ∀ z : EuclideanSpace ℂ B, ‖Ulin z‖ = ‖z‖ := by
    intro z
    have horth1 : inner ℂ ((φ (pY z) : LinearMap.range fX) : EuclideanSpace ℂ B)
        ((ψ (qY z) : (LinearMap.range fX)ᗮ) : EuclideanSpace ℂ B) = 0 := by
      have hmem := (ψ (qY z)).2
      rw [Submodule.mem_orthogonal] at hmem
      exact hmem _ (φ (pY z)).2
    have horth2 : inner ℂ ((pY z : LinearMap.range fY) : EuclideanSpace ℂ B)
        ((qY z : (LinearMap.range fY)ᗮ) : EuclideanSpace ℂ B) = 0 := by
      have hmem := (qY z).2
      rw [Submodule.mem_orthogonal] at hmem
      exact hmem _ (pY z).2
    have hdecomp : (pY z : EuclideanSpace ℂ B) + (qY z : EuclideanSpace ℂ B) = z :=
      Submodule.starProjection_add_starProjection_orthogonal (K := LinearMap.range fY) z
    have hsq1 : ‖Ulin z‖ ^ 2 = ‖(φ (pY z) : EuclideanSpace ℂ B)‖ ^ 2 +
        ‖(ψ (qY z) : EuclideanSpace ℂ B)‖ ^ 2 := by
      change ‖(φ (pY z) : EuclideanSpace ℂ B) + (ψ (qY z) : EuclideanSpace ℂ B)‖ ^ 2 = _
      rw [@norm_add_sq ℂ, horth1, RCLike.zero_re, mul_zero, add_zero]
    have hsq2 : ‖z‖ ^ 2 = ‖(pY z : EuclideanSpace ℂ B)‖ ^ 2 +
        ‖(qY z : EuclideanSpace ℂ B)‖ ^ 2 := by
      conv_lhs => rw [← hdecomp]
      rw [@norm_add_sq ℂ, horth2, RCLike.zero_re, mul_zero, add_zero]
    have hsq : ‖Ulin z‖ ^ 2 = ‖z‖ ^ 2 := by
      rw [hsq1, hsq2]
      have h1 : ‖(φ (pY z) : EuclideanSpace ℂ B)‖ = ‖(pY z : EuclideanSpace ℂ B)‖ := φ.norm_map _
      have h2 : ‖(ψ (qY z) : EuclideanSpace ℂ B)‖ = ‖(qY z : EuclideanSpace ℂ B)‖ := ψ.norm_map _
      rw [h1, h2]
    nlinarith [norm_nonneg (Ulin z), norm_nonneg z]
  let UIso : EuclideanSpace ℂ B →ₗᵢ[ℂ] EuclideanSpace ℂ B :=
    { toLinearMap := Ulin, norm_map' := hU_norm }
  let W : Matrix B B ℂ := Matrix.toEuclideanLin.symm Ulin
  have hW_lin : Matrix.toEuclideanLin W = Ulin := Matrix.toEuclideanLin.apply_symm_apply Ulin
  have hWhW : Wᴴ * W = 1 := by
    apply Matrix.toEuclideanLin.injective
    rw [toEuclideanLin_mul_eq_comp, toEuclideanLin_one_eq_id]
    apply LinearMap.ext
    intro z
    apply ext_inner_left ℂ
    intro w
    rw [LinearMap.comp_apply, Matrix.toEuclideanLin_conjTranspose_eq_adjoint,
      LinearMap.adjoint_inner_right, hW_lin, LinearMap.id_apply]
    exact UIso.inner_map_map w z
  have hWWh : W * Wᴴ = 1 := mul_eq_one_comm.mp hWhW
  have hWY : W * Y = X := by
    apply Matrix.toEuclideanLin.injective
    rw [toEuclideanLin_mul_eq_comp, hW_lin]
    apply LinearMap.ext
    intro u
    have hmem : fY u ∈ LinearMap.range fY := ⟨u, rfl⟩
    have hp : pY (fY u) = ⟨fY u, hmem⟩ :=
      Submodule.orthogonalProjectionOnto_mem_subspace_eq_self ⟨fY u, hmem⟩
    have hq : qY (fY u) = 0 := by
      apply Subtype.ext
      have hdec : (pY (fY u) : EuclideanSpace ℂ B) + (qY (fY u) : EuclideanSpace ℂ B) = fY u :=
        Submodule.starProjection_add_starProjection_orthogonal (K := LinearMap.range fY) (fY u)
      have hp' : (pY (fY u) : EuclideanSpace ℂ B) = fY u := by rw [hp]
      rw [hp'] at hdec
      have hsub := eq_sub_of_add_eq' hdec
      simpa using hsub
    change (φ (pY (fY u)) : EuclideanSpace ℂ B) + (ψ (qY (fY u)) : EuclideanSpace ℂ B) = fX u
    rw [hp, hq, map_zero, Submodule.coe_zero, add_zero]
    exact hφ_apply u
  exact ⟨W, hWhW, hWWh, hWY⟩

/-- Square root of a positive semidefinite matrix, defined via its spectral decomposition. -/
def psdSqrt {A : Type} [Fintype A] [DecidableEq A] {M : Square A} (hM : M.PosSemidef) : Square A :=
  let hH := hM.isHermitian
  let U : Square A := hH.eigenvectorUnitary.1
  U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ

lemma psdSqrt_isHermitian {A : Type} [Fintype A] [DecidableEq A] {M : Square A}
    (hM : M.PosSemidef) : (psdSqrt hM).IsHermitian := by
  unfold psdSqrt
  set U : Square A := hM.isHermitian.eigenvectorUnitary.1
  set D : Square A := Matrix.diagonal (fun i => (Real.sqrt (hM.isHermitian.eigenvalues i) : ℂ))
  have hD : Dᴴ = D := by
    rw [Matrix.diagonal_conjTranspose]
    congr 1; ext i; simp
  change (U * D * Uᴴ)ᴴ = U * D * Uᴴ
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
    hD, Matrix.mul_assoc]

lemma psdSqrt_posSemidef {A : Type} [Fintype A] [DecidableEq A] {M : Square A}
    (hM : M.PosSemidef) : (psdSqrt hM).PosSemidef := by
  unfold psdSqrt
  have hD : (Matrix.diagonal (fun i => (Real.sqrt (hM.isHermitian.eigenvalues i) : ℂ))).PosSemidef := by
    rw [Matrix.posSemidef_diagonal_iff]
    intro i
    exact Complex.zero_le_real.mpr (Real.sqrt_nonneg _)
  exact hD.mul_mul_conjTranspose_same _

lemma psdSqrt_mul_self {A : Type} [Fintype A] [DecidableEq A] {M : Square A}
    (hM : M.PosSemidef) : psdSqrt hM * psdSqrt hM = M := by
  unfold psdSqrt
  set hH := hM.isHermitian
  set U : Square A := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hspec : M = U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  calc
    (U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ) *
        (U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ)
      = U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) *
        (Uᴴ * U) * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ := by
          simp only [Matrix.mul_assoc]
    _ = U * (Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) *
        Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))) * Uᴴ := by
          rw [hUhU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
    _ = U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ := by
          rw [Matrix.diagonal_mul_diagonal]
          have hdiag : (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ) * (Real.sqrt (hH.eigenvalues i) : ℂ)) =
              fun i => (hH.eigenvalues i : ℂ) := by
            ext i
            rw [← Complex.ofReal_mul, Real.mul_self_sqrt (hM.eigenvalues_nonneg i)]
          rw [hdiag]
    _ = M := hspec.symm

lemma psdSqrt_trace {A : Type} [Fintype A] [DecidableEq A] {M : Square A}
    (hM : M.PosSemidef) :
    (psdSqrt hM).trace = ∑ i, (Real.sqrt (hM.isHermitian.eigenvalues i) : ℂ) := by
  unfold psdSqrt
  set hH := hM.isHermitian
  set U : Square A := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  rw [Matrix.trace_mul_cycle, hUhU, Matrix.one_mul, Matrix.trace_diagonal]

/-- Absolute value matrix `|X| = √(Xᴴ X)`. -/
def absMat {A : Type} [Fintype A] [DecidableEq A] (X : Square A) : Square A :=
  psdSqrt (Matrix.posSemidef_conjTranspose_mul_self X)

lemma absMat_trace {A : Type} [Fintype A] [DecidableEq A] (X : Square A) :
    (absMat X).trace = (traceNorm X : ℂ) := by
  rw [absMat, psdSqrt_trace, traceNorm, Complex.ofReal_sum]

lemma polar_decomposition {A : Type} [Fintype A] [DecidableEq A] (X : Square A) :
    ∃ V : Square A, Vᴴ * V = 1 ∧ V * Vᴴ = 1 ∧ X = V * absMat X := by
  have h : Xᴴ * X = (absMat X)ᴴ * absMat X := by
    unfold absMat
    rw [(psdSqrt_isHermitian _).eq, psdSqrt_mul_self]
  obtain ⟨V, h1, h2, h3⟩ := exists_unitary_mul_eq_of_conjTranspose_mul_eq X (absMat X) h
  exact ⟨V, h1, h2, h3.symm⟩

/-- Operator-norm contraction predicate: `‖W x‖₂ ≤ ‖x‖₂` for all `x`. -/
def IsContraction {A B : Type} [Fintype A] [Fintype B] (W : Matrix B A ℂ) : Prop :=
  ∀ x : A → ℂ, ∑ b, ‖(W *ᵥ x) b‖ ^ 2 ≤ ∑ a, ‖x a‖ ^ 2

lemma isContraction_of_isometry {A B : Type} [Fintype A] [Fintype B] [DecidableEq A]
    {V : Matrix B A ℂ} (hV : Vᴴ * V = 1) : IsContraction V := by
  intro x
  have h1 : star (V *ᵥ x) ⬝ᵥ (V *ᵥ x) = star x ⬝ᵥ x := by
    rw [Matrix.dotProduct_mulVec, Matrix.star_mulVec, Matrix.vecMul_vecMul, hV, Matrix.vecMul_one]
  have h2 := congrArg Complex.re h1
  rw [star_dotProduct_eq_sum_norm_sq, star_dotProduct_eq_sum_norm_sq] at h2
  exact le_of_eq h2

lemma isContraction_conjTranspose_of_isometry {A B : Type} [Fintype A] [Fintype B] [DecidableEq A]
    {V : Matrix B A ℂ} (hV : Vᴴ * V = 1) : IsContraction Vᴴ := by
  intro z
  set y : A → ℂ := Vᴴ *ᵥ z
  have hvy : ∑ b, ‖(V *ᵥ y) b‖ ^ 2 = ∑ a, ‖y a‖ ^ 2 := by
    have h1 : star (V *ᵥ y) ⬝ᵥ (V *ᵥ y) = star y ⬝ᵥ y := by
      rw [Matrix.dotProduct_mulVec, Matrix.star_mulVec, Matrix.vecMul_vecMul, hV, Matrix.vecMul_one]
    have h2 := congrArg Complex.re h1
    rw [star_dotProduct_eq_sum_norm_sq, star_dotProduct_eq_sum_norm_sq] at h2
    exact h2
  have hinner : ∑ a, ‖y a‖ ^ 2 = (star (V *ᵥ y) ⬝ᵥ z).re := by
    rw [← star_dotProduct_eq_sum_norm_sq]
    congr 1
    change star y ⬝ᵥ (Vᴴ *ᵥ z) = star (V *ᵥ y) ⬝ᵥ z
    simp only [dotProduct, Matrix.mulVec, Pi.star_apply, Matrix.conjTranspose_apply,
      Finset.mul_sum, Finset.sum_mul, star_sum, star_mul']
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by ring
  have hcs : (∑ a, ‖y a‖ ^ 2) ^ 2 ≤ (∑ b, ‖(V *ᵥ y) b‖ ^ 2) * (∑ b, ‖z b‖ ^ 2) := by
    have hle1 : ∑ a, ‖y a‖ ^ 2 ≤ ∑ b, ‖(V *ᵥ y) b‖ * ‖z b‖ := by
      rw [hinner, dotProduct, Complex.re_sum]
      refine Finset.sum_le_sum fun b _ => ?_
      calc
        (star (V *ᵥ y) b * z b).re ≤ ‖star (V *ᵥ y) b * z b‖ := Complex.re_le_norm _
        _ = ‖(V *ᵥ y) b‖ * ‖z b‖ := by simp [norm_mul]
    have hnn : 0 ≤ ∑ a, ‖y a‖ ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
    calc
      (∑ a, ‖y a‖ ^ 2) ^ 2 ≤ (∑ b, ‖(V *ᵥ y) b‖ * ‖z b‖) ^ 2 :=
        pow_le_pow_left₀ hnn hle1 2
      _ ≤ (∑ b, ‖(V *ᵥ y) b‖ ^ 2) * (∑ b, ‖z b‖ ^ 2) :=
        Finset.sum_mul_sq_le_sq_mul_sq Finset.univ _ _
  rw [hvy] at hcs
  by_cases hy : ∑ a, ‖y a‖ ^ 2 = 0
  · rw [hy]; exact Finset.sum_nonneg fun _ _ => sq_nonneg _
  · have hypos : 0 < ∑ a, ‖y a‖ ^ 2 :=
      lt_of_le_of_ne (Finset.sum_nonneg fun _ _ => sq_nonneg _) (Ne.symm hy)
    nlinarith

lemma isContraction_mul {A B C : Type} [Fintype A] [Fintype B] [Fintype C]
    {W₁ : Matrix C B ℂ} {W₂ : Matrix B A ℂ}
    (h₁ : IsContraction W₁) (h₂ : IsContraction W₂) : IsContraction (W₁ * W₂) := by
  intro x
  rw [← Matrix.mulVec_mulVec]
  exact (h₁ (W₂ *ᵥ x)).trans (h₂ x)

lemma isContraction_diag_norm_le_one {A : Type} [Fintype A] [DecidableEq A]
    {W : Square A} (hW : IsContraction W) (i : A) : ‖W i i‖ ≤ 1 := by
  have hx := hW (Pi.single i 1)
  have hrhs : ∑ a, ‖(Pi.single i (1 : ℂ) : A → ℂ) a‖ ^ 2 = 1 := by
    rw [Finset.sum_eq_single i]
    · simp
    · intro a _ ha; simp [Pi.single_eq_of_ne ha]
    · intro h; exact absurd (Finset.mem_univ i) h
  have hlhs : ‖W i i‖ ^ 2 ≤ ∑ b, ‖(W *ᵥ Pi.single i (1 : ℂ)) b‖ ^ 2 := by
    have hsingle : (W *ᵥ Pi.single i (1 : ℂ)) i = W i i := by
      simp [Matrix.mulVec_single]
    rw [← hsingle]
    exact Finset.single_le_sum (fun b _ => sq_nonneg (‖(W *ᵥ Pi.single i (1 : ℂ)) b‖))
      (Finset.mem_univ i)
  have hsq : ‖W i i‖ ^ 2 ≤ 1 := hlhs.trans (hx.trans hrhs.le)
  nlinarith [norm_nonneg (W i i)]

lemma isContraction_diag_re_le_one {A : Type} [Fintype A] [DecidableEq A]
    {W : Square A} (hW : IsContraction W) (i : A) : (W i i).re ≤ 1 :=
  (Complex.re_le_norm _).trans (isContraction_diag_norm_le_one hW i)

lemma isContraction_one {A : Type} [Fintype A] [DecidableEq A] :
    IsContraction (1 : Square A) := by
  intro x; simp

lemma isContraction_smul {A B : Type} [Fintype A] [Fintype B]
    {W : Matrix B A ℂ} (hW : IsContraction W) {c : ℂ} (hc : ‖c‖ ≤ 1) :
    IsContraction (c • W) := by
  intro x
  have hmul : (c • W) *ᵥ x = c • (W *ᵥ x) := Matrix.smul_mulVec c W x
  rw [hmul]
  calc
    ∑ b, ‖(c • (W *ᵥ x)) b‖ ^ 2 = ‖c‖ ^ 2 * ∑ b, ‖(W *ᵥ x) b‖ ^ 2 := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun b _ => ?_
      simp [Pi.smul_apply, norm_mul, mul_pow]
    _ ≤ 1 * ∑ b, ‖(W *ᵥ x) b‖ ^ 2 := by
      have hc2 : ‖c‖ ^ 2 ≤ 1 := by nlinarith [norm_nonneg c]
      exact mul_le_mul_of_nonneg_right hc2 (Finset.sum_nonneg fun _ _ => sq_nonneg _)
    _ ≤ ∑ a, ‖x a‖ ^ 2 := by simpa using hW x

lemma isContraction_neg {A B : Type} [Fintype A] [Fintype B]
    {W : Matrix B A ℂ} (hW : IsContraction W) : IsContraction (-W) := by
  simpa using isContraction_smul hW (c := -1) (by simp)

end LinearAlgebra

/-! ### Section 2: Trace Norm Variational Characterization & Inequalities -/

section TraceNorm

lemma traceNorm_nonneg {A : Type} [Fintype A] [DecidableEq A] (X : Square A) :
    0 ≤ traceNorm X :=
  Finset.sum_nonneg fun _ _ => Real.sqrt_nonneg _

/-- Fundamental upper bound: for every contraction `W`, `Re Tr(W * X) ≤ traceNorm X`. -/
lemma re_trace_mul_le_traceNorm {A : Type} [Fintype A] [DecidableEq A]
    {W : Square A} (hW : IsContraction W) (X : Square A) :
    ((W * X).trace).re ≤ traceNorm X := by
  obtain ⟨V, hVhV, _, hX⟩ := polar_decomposition X
  set hH := Matrix.isHermitian_conjTranspose_mul_self X
  set U : Square A := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hUUh : U * Uᴴ = 1 := (Matrix.mem_unitaryGroup_iff).mp hH.eigenvectorUnitary.2
  let M : Square A := Uᴴ * W * V * U
  have hM : IsContraction M :=
    isContraction_mul
      (isContraction_mul
        (isContraction_mul (isContraction_of_isometry (by simpa using hUUh)) hW)
        (isContraction_of_isometry hVhV))
      (isContraction_of_isometry hUhU)
  have htr : (W * X).trace =
      (M * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))).trace := by
    conv_lhs => rw [hX]
    unfold absMat psdSqrt
    calc
      (W * (V * (U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ))).trace
        = ((W * V * U) * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ).trace := by
            simp only [Matrix.mul_assoc]
      _ = (Uᴴ * (W * V * U) * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))).trace := by
            rw [Matrix.trace_mul_cycle]
      _ = (M * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))).trace := by
            simp only [M, Matrix.mul_assoc]
  rw [htr, Matrix.trace, Complex.re_sum, traceNorm]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [Matrix.diag_apply]
  have hentry : (M * Matrix.diagonal (fun j => (Real.sqrt (hH.eigenvalues j) : ℂ))) i i =
      M i i * (Real.sqrt (hH.eigenvalues i) : ℂ) := by
    simp [Matrix.mul_diagonal]
  rw [hentry, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, mul_zero, sub_zero]
  have hle := isContraction_diag_re_le_one hM i
  nlinarith [Real.sqrt_nonneg (hH.eigenvalues i)]

/-- Attainment of the variational characterization by a unitary matrix `Vᴴ`. -/
lemma exists_unitary_re_trace_eq_traceNorm {A : Type} [Fintype A] [DecidableEq A] (X : Square A) :
    ∃ W : Square A, Wᴴ * W = 1 ∧ W * Wᴴ = 1 ∧ ((W * X).trace).re = traceNorm X := by
  obtain ⟨V, hVhV, hVVh, hX⟩ := polar_decomposition X
  refine ⟨Vᴴ, by simpa using hVVh, by simpa using hVhV, ?_⟩
  conv_lhs => rw [hX]
  rw [← Matrix.mul_assoc, hVhV, Matrix.one_mul, absMat_trace, Complex.ofReal_re]

lemma traceNorm_zero {A : Type} [Fintype A] [DecidableEq A] :
    traceNorm (0 : Square A) = 0 := by
  obtain ⟨W, _, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (0 : Square A)
  simp at hW
  exact hW.symm

lemma traceNorm_add_le {A : Type} [Fintype A] [DecidableEq A] (X Y : Square A) :
    traceNorm (X + Y) ≤ traceNorm X + traceNorm Y := by
  obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (X + Y)
  have hc := isContraction_of_isometry hWhW
  rw [← hW, Matrix.mul_add, Matrix.trace_add, Complex.add_re]
  exact add_le_add (re_trace_mul_le_traceNorm hc X) (re_trace_mul_le_traceNorm hc Y)

lemma traceNorm_sum_le {ι A : Type} [Fintype A] [DecidableEq A]
    (s : Finset ι) (f : ι → Square A) :
    traceNorm (∑ i ∈ s, f i) ≤ ∑ i ∈ s, traceNorm (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [traceNorm_zero]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    exact (traceNorm_add_le (f a) (∑ x ∈ s, f x)).trans (add_le_add le_rfl ih)

lemma traceNorm_neg {A : Type} [Fintype A] [DecidableEq A] (X : Square A) :
    traceNorm (-X) = traceNorm X := by
  apply le_antisymm
  · obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (-X)
    rw [← hW]
    have : W * (-X) = (-W) * X := by simp
    rw [this]
    exact re_trace_mul_le_traceNorm (isContraction_neg (isContraction_of_isometry hWhW)) X
  · obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm X
    rw [← hW]
    have : W * X = (-W) * (-X) := by simp
    rw [this]
    exact re_trace_mul_le_traceNorm (isContraction_neg (isContraction_of_isometry hWhW)) (-X)

lemma traceNorm_sub_comm {A : Type} [Fintype A] [DecidableEq A] (X Y : Square A) :
    traceNorm (X - Y) = traceNorm (Y - X) := by
  rw [← neg_sub, traceNorm_neg]

lemma traceNorm_smul {A : Type} [Fintype A] [DecidableEq A] (c : ℂ) (X : Square A) :
    traceNorm (c • X) = ‖c‖ * traceNorm X := by
  by_cases hc : c = 0
  · simp [hc, traceNorm_zero]
  · have hpos : 0 < ‖c‖ := norm_pos_iff.mpr hc
    let u : ℂ := c / (‖c‖ : ℂ)
    have hu : ‖u‖ = 1 := by
      simp [u, norm_div, Complex.norm_real, abs_of_pos hpos, div_self hpos.ne']
    have hcu : c = (‖c‖ : ℂ) * u := by
      simp [u, mul_div_cancel₀ _ (Complex.ofReal_ne_zero.mpr hpos.ne')]
    apply le_antisymm
    · obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (c • X)
      rw [← hW]
      have h1 : W * (c • X) = (‖c‖ : ℂ) • ((u • W) * X) := by
        rw [Matrix.mul_smul, Matrix.smul_mul, smul_smul]
        congr 1
      rw [h1, Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero]
      exact mul_le_mul_of_nonneg_left
        (re_trace_mul_le_traceNorm (isContraction_smul (isContraction_of_isometry hWhW) hu.le) X)
        hpos.le
    · obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm X
      have huinv : ‖u⁻¹‖ = 1 := by simp [hu]
      have h1 : (u⁻¹ • W) * (c • X) = (‖c‖ : ℂ) • (W * X) := by
        rw [Matrix.mul_smul, Matrix.smul_mul, smul_smul]
        have hunz : u ≠ 0 := by intro h; simp [h] at hu
        have hcu' : c * u⁻¹ = (‖c‖ : ℂ) := by
          calc
            c * u⁻¹ = ((‖c‖ : ℂ) * u) * u⁻¹ := by rw [← hcu]
            _ = (‖c‖ : ℂ) * (u * u⁻¹) := by ring
            _ = (‖c‖ : ℂ) := by rw [mul_inv_cancel₀ hunz, mul_one]
        rw [hcu']
      have hle := re_trace_mul_le_traceNorm
        (isContraction_smul (isContraction_of_isometry hWhW) huinv.le) (c • X)
      rw [h1, Matrix.trace_smul, smul_eq_mul, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, zero_mul, sub_zero, hW] at hle
      exact hle

lemma traceNorm_mul_contraction_le {A B : Type} [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B]
    {L : Matrix B A ℂ} {R : Matrix A B ℂ}
    (hL : IsContraction L) (hR : IsContraction R) (X : Square A) :
    traceNorm (L * X * R) ≤ traceNorm X := by
  obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (L * X * R)
  rw [← hW]
  have htr : (W * (L * X * R)).trace = ((R * W * L) * X).trace := by
    calc
      (W * (L * X * R)).trace = ((W * L) * X * R).trace := by simp only [Matrix.mul_assoc]
      _ = (R * (W * L) * X).trace := Matrix.trace_mul_cycle _ _ _
      _ = ((R * W * L) * X).trace := by simp only [Matrix.mul_assoc]
  rw [htr]
  exact re_trace_mul_le_traceNorm
    (isContraction_mul (isContraction_mul hR (isContraction_of_isometry hWhW)) hL) X

lemma traceNorm_isometry_conj {A B : Type} [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B]
    {V : Matrix B A ℂ} (hV : Vᴴ * V = 1) (X : Square A) :
    traceNorm (V * X * Vᴴ) = traceNorm X := by
  apply le_antisymm
  · exact traceNorm_mul_contraction_le (isContraction_of_isometry hV)
      (isContraction_conjTranspose_of_isometry hV) X
  · have h : Vᴴ * (V * X * Vᴴ) * V = X := by
      calc
        Vᴴ * (V * X * Vᴴ) * V = (Vᴴ * V) * X * (Vᴴ * V) := by simp only [Matrix.mul_assoc]
        _ = X := by rw [hV, Matrix.one_mul, Matrix.mul_one]
    conv_lhs => rw [← h]
    exact traceNorm_mul_contraction_le (isContraction_conjTranspose_of_isometry hV)
      (isContraction_of_isometry hV) (V * X * Vᴴ)

/-- Permutation matrix associated to an equivalence `e : A ≃ B`. -/
def equivMatrix {A B : Type} [DecidableEq B] (e : A ≃ B) : Matrix B A ℂ :=
  fun b a => if b = e a then 1 else 0

lemma equivMatrix_conjTranspose_mul_self {A B : Type} [Fintype B] [DecidableEq A] [DecidableEq B]
    (e : A ≃ B) : (equivMatrix e)ᴴ * equivMatrix e = 1 := by
  ext a₁ a₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, equivMatrix, Matrix.one_apply]
  rw [Finset.sum_eq_single (e a₁)]
  · by_cases h : a₁ = a₂
    · subst h; simp
    · have hne : e a₁ ≠ e a₂ := fun heq => h (e.injective heq)
      simp [h, hne]
  · intro b _ hb
    have : ¬ b = e a₁ := hb
    simp [this]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma equivMatrix_mul_conjTranspose_self {A B : Type} [Fintype A] [DecidableEq A] [DecidableEq B]
    (e : A ≃ B) : equivMatrix e * (equivMatrix e)ᴴ = 1 := by
  ext b₁ b₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, equivMatrix, Matrix.one_apply]
  rw [Finset.sum_eq_single (e.symm b₁)]
  · by_cases h : b₁ = b₂
    · subst h; simp
    · simp [h, Ne.symm h]
  · intro a _ ha
    have hne : b₁ ≠ e a := fun heq => ha (by rw [heq, e.symm_apply_apply])
    simp [hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma equivMatrix_conj_eq_submatrix {A B : Type} [Fintype A] [DecidableEq B]
    (e : A ≃ B) (X : Square A) :
    equivMatrix e * X * (equivMatrix e)ᴴ = X.submatrix e.symm e.symm := by
  ext b₁ b₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, equivMatrix, Matrix.submatrix_apply]
  rw [Finset.sum_eq_single (e.symm b₂)]
  · rw [Finset.sum_eq_single (e.symm b₁)]
    · simp
    · intro a _ ha
      have hne : b₁ ≠ e a := fun h => ha (by rw [h, e.symm_apply_apply])
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro a _ ha
    have hne : b₂ ≠ e a := fun h => ha (by rw [h, e.symm_apply_apply])
    simp [hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma traceNorm_submatrix_equiv {A B : Type} [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B] (e : B ≃ A) (X : Square A) :
    traceNorm (X.submatrix e e) = traceNorm X := by
  have h := equivMatrix_conj_eq_submatrix e.symm X
  simp only [Equiv.symm_symm] at h
  rw [← h]
  exact traceNorm_isometry_conj (equivMatrix_conjTranspose_mul_self e.symm) X

/-- CPTP contractivity (data processing inequality for trace norm). -/
lemma traceNorm_channel_apply_le {A B : Type} [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B]
    (Φ : Channel A B) (X : Square A) :
    traceNorm (Φ.apply X) ≤ traceNorm X := by
  obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm (Φ.apply X)
  rw [← hW]
  -- Stinespring isometry V : (B × Fin Φ.count) × A
  let V : Matrix (B × Fin Φ.count) A ℂ := Matrix.of fun p a => Φ.kraus p.2 p.1 a
  have hVhV : Vᴴ * V = 1 := by
    ext a₁ a₂
    rw [Matrix.mul_apply]
    simp only [Matrix.conjTranspose_apply, V, Matrix.of_apply]
    rw [Fintype.sum_prod_type_right]
    have htp := congrFun (congrFun Φ.tracePreserving a₁) a₂
    simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply] using htp
  let WI : Square (B × Fin Φ.count) := Matrix.kronecker W (1 : Square (Fin Φ.count))
  have hWI : WIᴴ * WI = 1 := by
    show (Matrix.kroneckerMap (· * ·) W (1 : Square (Fin Φ.count)))ᴴ *
      Matrix.kroneckerMap (· * ·) W (1 : Square (Fin Φ.count)) = 1
    rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul, hWhW,
      Matrix.conjTranspose_one, Matrix.mul_one, Matrix.one_kronecker_one]
  let M : Square A := Vᴴ * WI * V
  have hM : IsContraction M :=
    isContraction_mul (isContraction_mul (isContraction_conjTranspose_of_isometry hVhV)
      (isContraction_of_isometry hWI)) (isContraction_of_isometry hVhV)
  have hM_eq : M = ∑ i, (Φ.kraus i)ᴴ * W * Φ.kraus i := by
    ext a₁ a₂
    show (Vᴴ * WI * V) a₁ a₂ = (∑ i, (Φ.kraus i)ᴴ * W * Φ.kraus i) a₁ a₂
    rw [Matrix.mul_apply, Matrix.sum_apply]
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, WI, V, Matrix.of_apply,
      Matrix.kronecker_apply, Matrix.one_apply]
    rw [Fintype.sum_prod_type_right]
    refine Finset.sum_congr rfl fun i _ => ?_
    refine Finset.sum_congr rfl fun b₂ _ => ?_
    congr 1
    rw [Fintype.sum_prod_type_right, Finset.sum_eq_single i]
    · simp
    · intro j _ hji; simp [hji]
    · intro h; exact absurd (Finset.mem_univ _) h
  have htr : (W * Φ.apply X).trace = (M * X).trace := by
    rw [Channel.apply, Matrix.mul_sum, Matrix.trace_sum, hM_eq, Matrix.sum_mul, Matrix.trace_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    calc
      (W * (Φ.kraus i * X * (Φ.kraus i)ᴴ)).trace
        = ((W * Φ.kraus i) * X * (Φ.kraus i)ᴴ).trace := by simp only [Matrix.mul_assoc]
      _ = ((Φ.kraus i)ᴴ * (W * Φ.kraus i) * X).trace := Matrix.trace_mul_cycle _ _ _
      _ = (((Φ.kraus i)ᴴ * W * Φ.kraus i) * X).trace := by simp only [Matrix.mul_assoc]
  rw [htr]
  exact re_trace_mul_le_traceNorm hM X

lemma traceNorm_posSemidef {A : Type} [Fintype A] [DecidableEq A]
    {X : Square A} (hX : X.PosSemidef) :
    traceNorm X = (X.trace).re := by
  apply le_antisymm
  · obtain ⟨W, hWhW, _, hW⟩ := exists_unitary_re_trace_eq_traceNorm X
    set hH := hX.isHermitian
    set U : Square A := hH.eigenvectorUnitary.1
    have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
    have hUUh : U * Uᴴ = 1 := (Matrix.mem_unitaryGroup_iff).mp hH.eigenvectorUnitary.2
    have hspec : X = U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ := by
      simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
        hH.spectral_theorem
    let M : Square A := Uᴴ * W * U
    have hM : IsContraction M :=
      isContraction_mul
        (isContraction_mul (isContraction_of_isometry (by simpa using hUUh))
          (isContraction_of_isometry hWhW))
        (isContraction_of_isometry hUhU)
    rw [← hW]
    have htr1 : (W * X).trace = (M * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ))).trace := by
      conv_lhs => rw [hspec]
      calc
        (W * (U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ)).trace
          = ((W * U) * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ).trace := by
              simp only [Matrix.mul_assoc]
        _ = (Uᴴ * (W * U) * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ))).trace :=
              Matrix.trace_mul_cycle _ _ _
        _ = (M * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ))).trace := by
              simp only [M, Matrix.mul_assoc]
    have htr2 : (X.trace).re = ∑ i, hH.eigenvalues i := by
      rw [hH.trace_eq_sum_eigenvalues, Complex.re_sum]
      simp
    rw [htr1, htr2, Matrix.trace, Complex.re_sum]
    refine Finset.sum_le_sum fun i _ => ?_
    rw [Matrix.diag_apply]
    have hentry : (M * Matrix.diagonal (fun j => (hH.eigenvalues j : ℂ))) i i =
        M i i * (hH.eigenvalues i : ℂ) := by simp [Matrix.mul_diagonal]
    rw [hentry, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, mul_zero, sub_zero]
    nlinarith [isContraction_diag_re_le_one hM i, hX.eigenvalues_nonneg i]
  · have h := re_trace_mul_le_traceNorm (isContraction_one (A := A)) X
    simpa using h

/-- Cauchy-Schwarz bound: `traceNorm M ≤ √(card A) * √(Re Tr(Mᴴ * M))`. -/
lemma traceNorm_le_sqrt_card_mul_frobenius {A : Type} [Fintype A] [DecidableEq A] (M : Square A) :
    traceNorm M ≤ Real.sqrt (Fintype.card A) * Real.sqrt (((Mᴴ * M).trace).re) := by
  set hH := Matrix.isHermitian_conjTranspose_mul_self M
  have hpos : (Mᴴ * M).PosSemidef := Matrix.posSemidef_conjTranspose_mul_self M
  have htr : ((Mᴴ * M).trace).re = ∑ i, hH.eigenvalues i := by
    rw [hH.trace_eq_sum_eigenvalues, Complex.re_sum]; simp
  have hcs : (traceNorm M) ^ 2 ≤ (Fintype.card A : ℝ) * ∑ i, hH.eigenvalues i := by
    have h1 := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset A)
      (fun _ => (1 : ℝ)) (fun i => Real.sqrt (hH.eigenvalues i))
    simp only [one_mul, one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at h1
    have hsq : ∑ i, Real.sqrt (hH.eigenvalues i) ^ 2 = ∑ i, hH.eigenvalues i :=
      Finset.sum_congr rfl fun i _ => Real.sq_sqrt (hpos.eigenvalues_nonneg i)
    rw [hsq] at h1
    exact h1
  rw [← htr] at hcs
  have htr_nn : 0 ≤ ((Mᴴ * M).trace).re := by
    rw [htr]; exact Finset.sum_nonneg fun i _ => hpos.eigenvalues_nonneg i
  have hrhs_nn : 0 ≤ Real.sqrt (Fintype.card A) * Real.sqrt (((Mᴴ * M).trace).re) :=
    mul_nonneg (Real.sqrt_nonneg _) (Real.sqrt_nonneg _)
  have hrhs : (Real.sqrt (Fintype.card A) * Real.sqrt (((Mᴴ * M).trace).re)) ^ 2 =
      (Fintype.card A : ℝ) * ((Mᴴ * M).trace).re := by
    rw [mul_pow, Real.sq_sqrt (Nat.cast_nonneg _), Real.sq_sqrt htr_nn]
  nlinarith [traceNorm_nonneg M, hrhs_nn]

/-- Submultiplicativity of trace norm under Kronecker product. -/
lemma traceNorm_kronecker_le {A B : Type} [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B] (X : Square A) (Y : Square B) :
    traceNorm (Matrix.kronecker X Y) ≤ traceNorm X * traceNorm Y := by
  obtain ⟨V, hVhV, _, hX⟩ := polar_decomposition X
  set hH := Matrix.isHermitian_conjTranspose_mul_self X
  set U : Square A := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hXsum : X = ∑ i : A, (Real.sqrt (hH.eigenvalues i) : ℂ) •
      (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i) *
       Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) := by
    conv_lhs => rw [hX]
    unfold absMat psdSqrt
    ext a₁ a₂
    simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    have h1 : (V * (U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ)) a₁ a₂ =
        (((V * U) * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))) * Uᴴ) a₁ a₂ := by
      have hm : V * (U * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ)) * Uᴴ) =
          ((V * U) * Matrix.diagonal (fun i => (Real.sqrt (hH.eigenvalues i) : ℂ))) * Uᴴ := by
        rw [← Matrix.mul_assoc, ← Matrix.mul_assoc]
      rw [hm]
    rw [h1, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.mul_diagonal]
    have hmat : ((Matrix.of fun a₁ (_ : Fin 1) => (V * U) a₁ i) *
        Matrix.of fun (_ : Fin 1) a₂ => Uᴴ i a₂) a₁ a₂ = (V * U) a₁ i * Uᴴ i a₂ := by
      simp [Matrix.mul_apply, Finset.univ_unique]
    rw [hmat]
    ring
  have hKron : Matrix.kronecker X Y = ∑ i : A, (Real.sqrt (hH.eigenvalues i) : ℂ) •
      (Matrix.kronecker (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B) *
       (Matrix.kronecker (1 : Square (Fin 1)) Y) *
       Matrix.kronecker (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B)) := by
    have hterm : ∀ i : A,
        Matrix.kronecker (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B) *
        Matrix.kronecker (1 : Square (Fin 1)) Y *
        Matrix.kronecker (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B) =
        Matrix.kronecker
          (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i) *
           Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) Y := by
      intro i
      change (Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _) *
        Matrix.kroneckerMap (· * ·) _ _ = Matrix.kroneckerMap (· * ·) _ _
      rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul,
        Matrix.mul_one, Matrix.one_mul, Matrix.mul_one]
    simp_rw [hterm]
    conv_lhs => rw [hXsum]
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    change Matrix.kroneckerMap (· * ·) _ Y (a₁, b₁) (a₂, b₂) = _
    simp only [Matrix.kroneckerMap_apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul,
      Finset.sum_mul, Matrix.kronecker]
    refine Finset.sum_congr rfl fun i _ => by ring
  rw [hKron]
  calc
    traceNorm _ ≤ ∑ i : A, traceNorm ((Real.sqrt (hH.eigenvalues i) : ℂ) •
        (Matrix.kronecker (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B) *
         Matrix.kronecker (1 : Square (Fin 1)) Y *
         Matrix.kronecker (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B))) :=
      traceNorm_sum_le _ _
    _ ≤ ∑ i : A, Real.sqrt (hH.eigenvalues i) * traceNorm Y := by
      refine Finset.sum_le_sum fun i _ => ?_
      rw [traceNorm_smul, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _)]
      refine mul_le_mul_of_nonneg_left ?_ (Real.sqrt_nonneg _)
      let L : Matrix (A × B) (Fin 1 × B) ℂ :=
        Matrix.kronecker (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B)
      let R : Matrix (Fin 1 × B) (A × B) ℂ :=
        Matrix.kronecker (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B)
      have hL : Lᴴ * L = 1 := by
        show (Matrix.kroneckerMap (· * ·) (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B))ᴴ *
          Matrix.kroneckerMap (· * ·) (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i)) (1 : Square B) = 1
        rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul,
          Matrix.conjTranspose_one, Matrix.mul_one]
        have hcol : (Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i))ᴴ *
            Matrix.of (fun a₁ (_ : Fin 1) => (V * U) a₁ i) = 1 := by
          ext p q
          have hpq : p = 0 ∧ q = 0 := ⟨Fin.eq_zero p, Fin.eq_zero q⟩
          rcases hpq with ⟨rfl, rfl⟩
          have hvu : (V * U)ᴴ * (V * U) = 1 := by
            rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Vᴴ, hVhV,
              Matrix.one_mul, hUhU]
          have hdiag := congrFun (congrFun hvu i) i
          rw [Matrix.mul_apply, Matrix.one_apply_eq i] at hdiag
          rw [Matrix.mul_apply, Matrix.one_apply_eq (0 : Fin 1)]
          simpa [Matrix.conjTranspose_apply] using hdiag
        rw [hcol, Matrix.one_kronecker_one]
      have hR : R * Rᴴ = 1 := by
        show Matrix.kroneckerMap (· * ·) (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B) *
          (Matrix.kroneckerMap (· * ·) (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂)) (1 : Square B))ᴴ = 1
        rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul,
          Matrix.conjTranspose_one, Matrix.mul_one]
        have hrow : Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂) *
            (Matrix.of (fun (_ : Fin 1) a₂ => Uᴴ i a₂))ᴴ = 1 := by
          ext p q
          have hpq : p = 0 ∧ q = 0 := ⟨Fin.eq_zero p, Fin.eq_zero q⟩
          rcases hpq with ⟨rfl, rfl⟩
          have hdiag := congrFun (congrFun hUhU i) i
          rw [Matrix.mul_apply, Matrix.one_apply_eq i] at hdiag
          rw [Matrix.mul_apply, Matrix.one_apply_eq (0 : Fin 1)]
          simpa [Matrix.conjTranspose_apply] using hdiag
        rw [hrow, Matrix.one_kronecker_one]
      have hR' : IsContraction R := by
        have hRh : (Rᴴ)ᴴ * Rᴴ = 1 := by simpa using hR
        simpa using isContraction_conjTranspose_of_isometry hRh
      have hle := traceNorm_mul_contraction_le (isContraction_of_isometry hL) hR'
        (Matrix.kronecker (1 : Square (Fin 1)) Y)
      have heqY : traceNorm (Matrix.kronecker (1 : Square (Fin 1)) Y) = traceNorm Y := by
        let e : Fin 1 × B ≃ B := Equiv.uniqueProd B (Fin 1)
        have hm : Matrix.kronecker (1 : Square (Fin 1)) Y = Y.submatrix e e := by
          ext ⟨p₁, b₁⟩ ⟨p₂, b₂⟩
          simp [e, Fin.eq_zero p₁, Fin.eq_zero p₂]
        rw [hm, traceNorm_submatrix_equiv]
      exact hle.trans_eq heqY
    _ = traceNorm X * traceNorm Y := by
      rw [← Finset.sum_mul]; rfl

/-- Extracting an `(a, a')`-block of a bipartite matrix does not increase trace norm. -/
lemma traceNorm_block_le {A Ref : Type} [Fintype A] [Fintype Ref]
    [DecidableEq A] [DecidableEq Ref] (X : Square (A × Ref)) (a a' : A) :
    traceNorm (fun r₁ r₂ => X (a, r₁) (a', r₂)) ≤ traceNorm X := by
  let L : Matrix Ref (A × Ref) ℂ := Matrix.of fun r p => if p = (a, r) then 1 else 0
  let R : Matrix (A × Ref) Ref ℂ := Matrix.of fun p r => if p = (a', r) then 1 else 0
  have hL : L * Lᴴ = 1 := by
    ext r₁ r₂
    rw [Matrix.mul_apply]
    simp only [Matrix.conjTranspose_apply, L, Matrix.of_apply, Matrix.one_apply]
    rw [Finset.sum_eq_single (a, r₁)]
    · by_cases h : r₁ = r₂ <;> simp [h]
    · intro p _ hp; simp [hp]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hR : Rᴴ * R = 1 := by
    ext r₁ r₂
    rw [Matrix.mul_apply]
    simp only [Matrix.conjTranspose_apply, R, Matrix.of_apply, Matrix.one_apply]
    rw [Finset.sum_eq_single (a', r₁)]
    · by_cases h : r₁ = r₂ <;> simp [h]
    · intro p _ hp; simp [hp]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hblock : Matrix.of (fun r₁ r₂ => X (a, r₁) (a', r₂)) = L * X * R := by
    ext r₁ r₂
    rw [Matrix.of_apply, Matrix.mul_apply]
    simp only [Matrix.mul_apply, L, R, Matrix.of_apply]
    rw [Finset.sum_eq_single (a', r₂)]
    · rw [Finset.sum_eq_single (a, r₁)]
      · simp
      · intro p _ hp; simp [hp]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro p _ hp; simp [hp]
    · intro h; exact absurd (Finset.mem_univ _) h
  change traceNorm (Matrix.of fun r₁ r₂ => X (a, r₁) (a', r₂)) ≤ traceNorm X
  rw [hblock]
  have hLc : IsContraction L := by
    have : (Lᴴ)ᴴ * Lᴴ = 1 := by simpa using hL
    simpa using isContraction_conjTranspose_of_isometry this
  exact traceNorm_mul_contraction_le hLc (isContraction_of_isometry hR) X

end TraceNorm

/-! ### Section 3: States and Channel Algebra -/

section ChannelAlgebra

lemma posSemidef_sum {ι A : Type} [Fintype A] (s : Finset ι) (f : ι → Square A)
    (hf : ∀ i ∈ s, (f i).PosSemidef) : (∑ i ∈ s, f i).PosSemidef := by
  classical
  induction s using Finset.induction_on with
  | empty => simpa using Matrix.PosSemidef.zero
  | insert a s ha ih =>
    rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add
      (ih fun i hi => hf i (Finset.mem_insert_of_mem hi))

lemma isState_one_fin1 : IsState (1 : Square (Fin 1)) := by
  refine ⟨Matrix.PosSemidef.one, ?_⟩
  simp [Matrix.trace]

lemma isState_kronecker {A B : Type} [Fintype A] [Fintype B]
    {ρ : Square A} {σ : Square B} (hρ : IsState ρ) (hσ : IsState σ) :
    IsState (Matrix.kronecker ρ σ) := by
  refine ⟨hρ.1.kronecker hσ.1, ?_⟩
  change (Matrix.kroneckerMap (· * ·) ρ σ).trace = 1
  rw [Matrix.trace_kronecker, hρ.2, hσ.2, mul_one]

lemma isState_submatrix_equiv {A B : Type} [Fintype A] [Fintype B]
    (e : B ≃ A) {ρ : Square A} (hρ : IsState ρ) :
    IsState (ρ.submatrix e e) := by
  refine ⟨hρ.1.submatrix e, ?_⟩
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.submatrix_apply]
  rw [Equiv.sum_comp e (fun a => ρ a a)]
  exact hρ.2

lemma isState_pure {A : Type} [Fintype A] (ψ : A → ℂ) (hψ : ∑ a, ‖ψ a‖ ^ 2 = 1) :
    IsState (Matrix.of fun a b => ψ a * star (ψ b)) := by
  let M : Matrix A (Fin 1) ℂ := Matrix.of fun a _ => ψ a
  have hEq : Matrix.of (fun a b => ψ a * star (ψ b)) = M * Mᴴ := by
    ext a b
    simp [M, Matrix.mul_apply, Matrix.conjTranspose_apply, Finset.univ_unique]
  refine ⟨?_, ?_⟩
  · rw [hEq]
    simpa using Matrix.posSemidef_conjTranspose_mul_self Mᴴ
  · simp only [Matrix.trace, Matrix.diag_apply, Matrix.of_apply]
    have hterm : ∀ a, ψ a * star (ψ a) = ((‖ψ a‖ ^ 2 : ℝ) : ℂ) := by
      intro a
      rw [Complex.star_def, Complex.mul_conj, Complex.normSq_eq_norm_sq]
    simp_rw [hterm]
    rw [← Complex.ofReal_sum, hψ, Complex.ofReal_one]

/-- `m`-fold tensor power of a bipartite state, grouped party by party. -/
def tensorPowState {L R : Type} (ρ : Square (L × R)) (m : ℕ) :
    Square ((Fin m → L) × (Fin m → R)) :=
  Matrix.of fun i j => ∏ t : Fin m, ρ (i.1 t, i.2 t) (j.1 t, j.2 t)

lemma isState_tensorPowState {L R : Type} [Fintype L] [Fintype R]
    {ρ : Square (L × R)} (hρ : IsState ρ) (m : ℕ) :
    IsState (tensorPowState ρ m) := by
  induction m with
  | zero =>
    have hEq : tensorPowState ρ 0 = 1 := by
      ext i j
      have hi : i = j := by ext t <;> exact Fin.elim0 t
      subst hi
      simp [tensorPowState]
    rw [hEq]
    refine ⟨Matrix.PosSemidef.one, ?_⟩
    simp [Matrix.trace]
  | succ m ih =>
    let e : ((Fin (m + 1) → L) × (Fin (m + 1) → R)) ≃
        ((L × R) × ((Fin m → L) × (Fin m → R))) :=
      { toFun := fun p => ((p.1 0, p.2 0), (fun t => p.1 t.succ, fun t => p.2 t.succ))
        invFun := fun q => (Fin.cons q.1.1 q.2.1, Fin.cons q.1.2 q.2.2)
        left_inv := fun ⟨f, g⟩ => Prod.ext (Fin.cons_self_tail f) (Fin.cons_self_tail g)
        right_inv := fun ⟨⟨l, r⟩, ⟨f, g⟩⟩ => by ext <;> simp }
    have hsub : tensorPowState ρ (m + 1) =
        (Matrix.kronecker ρ (tensorPowState ρ m)).submatrix e e := by
      ext i j
      simp only [tensorPowState, Matrix.of_apply, Matrix.submatrix_apply,
        Matrix.kronecker, Matrix.kroneckerMap_apply, e, Equiv.coe_fn_mk]
      exact Fin.prod_univ_succ (fun t => ρ (i.1 t, i.2 t) (j.1 t, j.2 t))
    rw [hsub]
    exact isState_submatrix_equiv e (isState_kronecker hρ ih)

lemma channel_apply_add {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (X Y : Square A) :
    Φ.apply (X + Y) = Φ.apply X + Φ.apply Y := by
  simp only [Channel.apply, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]

lemma channel_apply_sub {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (X Y : Square A) :
    Φ.apply (X - Y) = Φ.apply X - Φ.apply Y := by
  simp only [Channel.apply, Matrix.mul_sub, Matrix.sub_mul, Finset.sum_sub_distrib]

lemma channel_apply_smul {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (c : ℂ) (X : Square A) :
    Φ.apply (c • X) = c • Φ.apply X := by
  simp only [Channel.apply, Matrix.mul_smul, Matrix.smul_mul, Finset.smul_sum]

lemma channel_apply_sum {ι A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (s : Finset ι) (f : ι → Square A) :
    Φ.apply (∑ i ∈ s, f i) = ∑ i ∈ s, Φ.apply (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Channel.apply]
  | insert a s ha ih =>
    rw [Finset.sum_insert ha, channel_apply_add, ih, Finset.sum_insert ha]

lemma channel_apply_trace {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (X : Square A) :
    (Φ.apply X).trace = X.trace := by
  rw [Channel.apply, Matrix.trace_sum]
  have hstep : ∀ i, (Φ.kraus i * X * (Φ.kraus i)ᴴ).trace = ((Φ.kraus i)ᴴ * Φ.kraus i * X).trace :=
    fun i => Matrix.trace_mul_cycle _ _ _
  simp_rw [hstep]
  rw [← Matrix.trace_sum, ← Matrix.sum_mul, Φ.tracePreserving, Matrix.one_mul]

lemma isState_channel_apply {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) {ρ : Square A} (hρ : IsState ρ) :
    IsState (Φ.apply ρ) := by
  refine ⟨posSemidef_sum _ _ fun i _ => hρ.1.mul_mul_conjTranspose_same _, ?_⟩
  rw [channel_apply_trace, hρ.2]

/-- Identity channel. -/
def Channel.id (A : Type) [DecidableEq A] [Fintype A] : Channel A A where
  count := 1
  kraus := fun _ => 1
  tracePreserving := by simp

@[simp]
lemma Channel.id_apply {A : Type} [DecidableEq A] [Fintype A] (X : Square A) :
    (Channel.id A).apply X = X := by
  unfold Channel.apply Channel.id
  dsimp only
  simp

/-- Composition of channels: `(Ψ.comp Φ).apply X = Ψ.apply (Φ.apply X)`. -/
def Channel.comp {A B C : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] [Fintype C]
    (Ψ : Channel B C) (Φ : Channel A B) : Channel A C where
  count := Ψ.count * Φ.count
  kraus := fun k =>
    let p := finProdFinEquiv.symm k
    Ψ.kraus p.1 * Φ.kraus p.2
  tracePreserving := by
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply]
    rw [Fintype.sum_prod_type]
    have h1 : ∀ i : Fin Ψ.count,
        ∑ j : Fin Φ.count, (Ψ.kraus i * Φ.kraus j)ᴴ * (Ψ.kraus i * Φ.kraus j) =
        ∑ j : Fin Φ.count, (Φ.kraus j)ᴴ * ((Ψ.kraus i)ᴴ * Ψ.kraus i) * Φ.kraus j := by
      intro i; refine Finset.sum_congr rfl fun j _ => ?_
      rw [Matrix.conjTranspose_mul]; simp only [Matrix.mul_assoc]
    simp_rw [h1]
    rw [Finset.sum_comm]
    have h2 : ∀ j : Fin Φ.count,
        ∑ i : Fin Ψ.count, (Φ.kraus j)ᴴ * ((Ψ.kraus i)ᴴ * Ψ.kraus i) * Φ.kraus j =
        (Φ.kraus j)ᴴ * Φ.kraus j := by
      intro j
      rw [← Matrix.sum_mul, ← Matrix.mul_sum, Ψ.tracePreserving, Matrix.mul_one]
    simp_rw [h2]
    exact Φ.tracePreserving

lemma Channel.comp_apply {A B C : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] [Fintype C]
    (Ψ : Channel B C) (Φ : Channel A B) (X : Square A) :
    (Ψ.comp Φ).apply X = Ψ.apply (Φ.apply X) := by
  unfold Channel.comp Channel.apply
  dsimp only
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Matrix.mul_sum, Matrix.sum_mul]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Matrix.conjTranspose_mul]; simp only [Matrix.mul_assoc]

/-- Tensor product of two channels as a `Channel`. -/
def Channel.tensor {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (Φ : Channel A C) (Ψ : Channel B D) : Channel (A × B) (C × D) where
  count := Φ.count * Ψ.count
  kraus := fun k =>
    let p := finProdFinEquiv.symm k
    Matrix.kronecker (Φ.kraus p.1) (Ψ.kraus p.2)
  tracePreserving := by
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply]
    rw [Fintype.sum_prod_type]
    have h1 : ∀ i j,
        (Matrix.kronecker (Φ.kraus i) (Ψ.kraus j))ᴴ *
          Matrix.kronecker (Φ.kraus i) (Ψ.kraus j) =
        Matrix.kronecker ((Φ.kraus i)ᴴ * Φ.kraus i) ((Ψ.kraus j)ᴴ * Ψ.kraus j) := by
      intro i j
      change (Matrix.kroneckerMap (· * ·) (Φ.kraus i) (Ψ.kraus j))ᴴ *
        Matrix.kroneckerMap (· * ·) (Φ.kraus i) (Ψ.kraus j) =
        Matrix.kroneckerMap (· * ·) ((Φ.kraus i)ᴴ * Φ.kraus i) ((Ψ.kraus j)ᴴ * Ψ.kraus j)
      rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul]
    simp_rw [h1]
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    simp only [Matrix.sum_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
    rw [← Finset.sum_mul_sum]
    have hΦ := congrFun (congrFun Φ.tracePreserving a₁) a₂
    have hΨ := congrFun (congrFun Ψ.tracePreserving b₁) b₂
    simp only [Matrix.sum_apply, Matrix.one_apply] at hΦ hΨ
    rw [hΦ, hΨ]
    by_cases ha : a₁ = a₂ <;> by_cases hb : b₁ = b₂ <;> simp [ha, hb]

lemma Channel.tensor_apply {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (Φ : Channel A C) (Ψ : Channel B D) (X : Square (A × B)) :
    (Φ.tensor Ψ).apply X = Φ.applyPair Ψ X := by
  unfold Channel.tensor Channel.apply Channel.applyPair
  dsimp only
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_prod_type]

lemma Channel.tensor_apply_kronecker {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (Φ : Channel A C) (Ψ : Channel B D) (X : Square A) (Y : Square B) :
    (Φ.tensor Ψ).apply (Matrix.kronecker X Y) = Matrix.kronecker (Φ.apply X) (Ψ.apply Y) := by
  rw [Channel.tensor_apply, Channel.applyPair]
  have h1 : ∀ i j,
      Matrix.kronecker (Φ.kraus i) (Ψ.kraus j) * Matrix.kronecker X Y *
        (Matrix.kronecker (Φ.kraus i) (Ψ.kraus j))ᴴ =
      Matrix.kronecker (Φ.kraus i * X * (Φ.kraus i)ᴴ) (Ψ.kraus j * Y * (Ψ.kraus j)ᴴ) := by
    intro i j
    change Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _ *
      (Matrix.kroneckerMap (· * ·) _ _)ᴴ = Matrix.kroneckerMap (· * ·) _ _
    rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
  simp_rw [h1]
  ext ⟨c₁, d₁⟩ ⟨c₂, d₂⟩
  simp only [Channel.apply, Matrix.sum_apply, Matrix.kronecker, Matrix.kroneckerMap_apply]
  rw [Finset.sum_mul_sum]

lemma Channel.tensor_eq_comp {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq C] [DecidableEq D]
    [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (Φ : Channel A C) (Ψ : Channel B D) (X : Square (A × B)) :
    (Φ.tensor Ψ).apply X =
      (Φ.tensor (Channel.id D)).apply (((Channel.id A).tensor Ψ).apply X) := by
  rw [Channel.tensor_apply, Channel.tensor_apply, Channel.tensor_apply]
  unfold Channel.applyPair Channel.id
  change ∑ i : Fin Φ.count, ∑ j : Fin Ψ.count,
      Matrix.kronecker (Φ.kraus i) (Ψ.kraus j) * X *
        (Matrix.kronecker (Φ.kraus i) (Ψ.kraus j))ᴴ =
    ∑ i : Fin Φ.count, ∑ _ : Fin 1,
      Matrix.kronecker (Φ.kraus i) (1 : Square D) *
        (∑ _ : Fin 1, ∑ j : Fin Ψ.count,
          Matrix.kronecker (1 : Square A) (Ψ.kraus j) * X *
            (Matrix.kronecker (1 : Square A) (Ψ.kraus j))ᴴ) *
        (Matrix.kronecker (Φ.kraus i) (1 : Square D))ᴴ
  simp only [Fin.sum_univ_one]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Matrix.mul_sum, Matrix.sum_mul]
  refine Finset.sum_congr rfl fun j _ => ?_
  have hK : Matrix.kronecker (Φ.kraus i) (1 : Square D) *
      Matrix.kronecker (1 : Square A) (Ψ.kraus j) =
      Matrix.kronecker (Φ.kraus i) (Ψ.kraus j) := by
    change Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _ =
      Matrix.kroneckerMap (· * ·) _ _
    rw [← Matrix.mul_kronecker_mul, Matrix.mul_one, Matrix.one_mul]
  have hKh : (Matrix.kronecker (1 : Square A) (Ψ.kraus j))ᴴ *
      (Matrix.kronecker (Φ.kraus i) (1 : Square D))ᴴ =
      (Matrix.kronecker (Φ.kraus i) (Ψ.kraus j))ᴴ := by
    rw [← Matrix.conjTranspose_mul, hK]
  calc
    Matrix.kronecker (Φ.kraus i) (Ψ.kraus j) * X *
        (Matrix.kronecker (Φ.kraus i) (Ψ.kraus j))ᴴ
      = (Matrix.kronecker (Φ.kraus i) (1 : Square D) * Matrix.kronecker (1 : Square A) (Ψ.kraus j)) * X *
        ((Matrix.kronecker (1 : Square A) (Ψ.kraus j))ᴴ * (Matrix.kronecker (Φ.kraus i) (1 : Square D))ᴴ) := by
          rw [hK, hKh]
    _ = Matrix.kronecker (Φ.kraus i) (1 : Square D) *
        (Matrix.kronecker (1 : Square A) (Ψ.kraus j) * X * (Matrix.kronecker (1 : Square A) (Ψ.kraus j))ᴴ) *
        (Matrix.kronecker (Φ.kraus i) (1 : Square D))ᴴ := by
          simp only [Matrix.mul_assoc]

/-- Isometric channel `X ↦ V * X * Vᴴ`. -/
def Channel.ofIsometry {A B : Type} [DecidableEq A] [Fintype B]
    (V : Matrix B A ℂ) (hV : Vᴴ * V = 1) : Channel A B where
  count := 1
  kraus := fun _ => V
  tracePreserving := by simpa using hV

@[simp]
lemma Channel.ofIsometry_apply {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (V : Matrix B A ℂ) (hV : Vᴴ * V = 1) (X : Square A) :
    (Channel.ofIsometry V hV).apply X = V * X * Vᴴ := by
  unfold Channel.apply Channel.ofIsometry
  dsimp only
  simp

/-- Unitary reindexing channel induced by an equivalence `e : A ≃ B`. -/
def Channel.ofEquiv {A B : Type} [DecidableEq A] [DecidableEq B] [Fintype B]
    (e : A ≃ B) : Channel A B :=
  Channel.ofIsometry (equivMatrix e) (equivMatrix_conjTranspose_mul_self e)

lemma Channel.ofEquiv_apply {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (e : A ≃ B) (X : Square A) :
    (Channel.ofEquiv e).apply X = X.submatrix e.symm e.symm := by
  rw [Channel.ofEquiv, Channel.ofIsometry_apply, equivMatrix_conj_eq_submatrix]

/-- Partial trace of the right subsystem as a `Channel`. -/
def Channel.traceOutRightChan (A B : Type) [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] : Channel (A × B) A where
  count := Fintype.card B
  kraus := fun k =>
    let b := (Fintype.equivFin B).symm k
    Matrix.of fun a p => if p = (a, b) then 1 else 0
  tracePreserving := by
    rw [← Equiv.sum_comp (Fintype.equivFin B)]
    simp only [Equiv.symm_apply_apply]
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.one_apply]
    rw [Finset.sum_eq_single b₁]
    · rw [Finset.sum_eq_single a₁]
      · by_cases h : (a₁, b₁) = (a₂, b₂)
        · cases h; simp
        · simp [h, Ne.symm h]
      · intro a _ ha
        have : (a₁, b₁) ≠ (a, b₁) := fun h => ha (Prod.mk.inj h).1.symm
        simp [this]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro b _ hb
      refine Finset.sum_eq_zero fun a _ => ?_
      have : (a₁, b₁) ≠ (a, b) := fun h => hb (Prod.mk.inj h).2.symm
      simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h

lemma Channel.traceOutRightChan_apply {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (X : Square (A × B)) :
    (Channel.traceOutRightChan A B).apply X = traceOutRight X := by
  unfold Channel.traceOutRightChan Channel.apply traceOutRight
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin B)]
  simp only [Equiv.symm_apply_apply]
  ext a₁ a₂
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [Finset.sum_eq_single (a₂, b)]
  · rw [Finset.sum_eq_single (a₁, b)]
    · simp
    · intro p _ hp; simp [hp]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro p _ hp; simp [hp]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Partial trace of the left subsystem as a `Channel`. -/
def Channel.traceOutLeftChan (A B : Type) [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] : Channel (A × B) B :=
  (Channel.traceOutRightChan B A).comp (Channel.ofEquiv (Equiv.prodComm A B))

lemma Channel.traceOutLeftChan_apply {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (X : Square (A × B)) :
    (Channel.traceOutLeftChan A B).apply X = traceOutLeft X := by
  rw [Channel.traceOutLeftChan, Channel.comp_apply, Channel.traceOutRightChan_apply,
    Channel.ofEquiv_apply]
  rfl

/-- Appending an independent state `ρ` on system `S` as a `Channel`. -/
def Channel.prepareState (A : Type) {S : Type} [DecidableEq A] [DecidableEq S]
    [Fintype A] [Fintype S] (ρ : Square S) (hρ : IsState ρ) : Channel A (A × S) where
  count := Fintype.card S
  kraus := fun k =>
    let s := (Fintype.equivFin S).symm k
    let hH := hρ.1.isHermitian
    let U : Square S := hH.eigenvectorUnitary.1
    Matrix.of fun p a =>
      if p.1 = a then (Real.sqrt (hH.eigenvalues s) : ℂ) * U p.2 s else 0
  tracePreserving := by
    rw [← Equiv.sum_comp (Fintype.equivFin S)]
    simp only [Equiv.symm_apply_apply]
    set hH := hρ.1.isHermitian
    set U : Square S := hH.eigenvectorUnitary.1
    have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
    ext a₁ a₂
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.one_apply]
    by_cases ha : a₁ = a₂
    · subst ha
      have hterm : ∀ s : S,
          ∑ p : A × S,
            star (if p.1 = a₁ then (Real.sqrt (hH.eigenvalues s) : ℂ) * U p.2 s else 0) *
              (if p.1 = a₁ then (Real.sqrt (hH.eigenvalues s) : ℂ) * U p.2 s else 0) =
          (hH.eigenvalues s : ℂ) := by
        intro s
        rw [Fintype.sum_prod_type, Finset.sum_eq_single a₁]
        · simp only [↓reduceIte, Complex.star_def, map_mul, Complex.conj_ofReal]
          have hu : ∑ s' : S, (starRingEnd ℂ) (U s' s) * U s' s = 1 := by
            have hd := congrFun (congrFun hUhU s) s
            rw [Matrix.mul_apply, Matrix.one_apply_eq s] at hd
            simpa [Matrix.conjTranspose_apply] using hd
          calc
            ∑ s' : S, (Real.sqrt (hH.eigenvalues s) : ℂ) * (starRingEnd ℂ) (U s' s) *
                ((Real.sqrt (hH.eigenvalues s) : ℂ) * U s' s)
              = ((Real.sqrt (hH.eigenvalues s) : ℂ) * (Real.sqrt (hH.eigenvalues s) : ℂ)) *
                  ∑ s' : S, (starRingEnd ℂ) (U s' s) * U s' s := by
                    rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
            _ = (hH.eigenvalues s : ℂ) := by
                  rw [hu, mul_one, ← Complex.ofReal_mul, Real.mul_self_sqrt (hρ.1.eigenvalues_nonneg s)]
        · intro a _ hne; simp [hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hterm]
      have htr : ∑ s : S, (hH.eigenvalues s : ℂ) = 1 := by
        simpa [hρ.2] using hH.trace_eq_sum_eigenvalues.symm
      simpa using htr
    · rw [ite_eq_right_iff.mpr (fun h => absurd h ha)]
      refine Finset.sum_eq_zero fun s _ => Finset.sum_eq_zero fun p _ => ?_
      by_cases hp : p.1 = a₁
      · simp [hp, ha]
      · simp [hp]

lemma Channel.prepareState_apply {A S : Type} [DecidableEq A] [DecidableEq S]
    [Fintype A] [Fintype S] (ρ : Square S) (hρ : IsState ρ) (X : Square A) :
    (Channel.prepareState A ρ hρ).apply X = Matrix.kronecker X ρ := by
  unfold Channel.prepareState Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin S)]
  simp only [Equiv.symm_apply_apply]
  set hH := hρ.1.isHermitian
  set U : Square S := hH.eigenvectorUnitary.1
  have hspec : ρ = U * Matrix.diagonal (fun s => (hH.eigenvalues s : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  ext ⟨a₁, s₁⟩ ⟨a₂, s₂⟩
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Matrix.kronecker, Matrix.kroneckerMap_apply]
  have hterm : ∀ s : S,
      ∑ j : A, (∑ k : A, (if a₁ = k then (Real.sqrt (hH.eigenvalues s) : ℂ) * U s₁ s else 0) * X k j) *
        star (if a₂ = j then (Real.sqrt (hH.eigenvalues s) : ℂ) * U s₂ s else 0) =
      X a₁ a₂ * (U s₁ s * (hH.eigenvalues s : ℂ) * Uᴴ s s₂) := by
    intro s
    rw [Finset.sum_eq_single a₂]
    · rw [Finset.sum_eq_single a₁]
      · simp only [↓reduceIte, Complex.star_def, map_mul, Complex.conj_ofReal,
          Matrix.conjTranspose_apply]
        have hsq : (Real.sqrt (hH.eigenvalues s) : ℂ) * (Real.sqrt (hH.eigenvalues s) : ℂ) =
            (hH.eigenvalues s : ℂ) := by
          rw [← Complex.ofReal_mul, Real.mul_self_sqrt (hρ.1.eigenvalues_nonneg s)]
        calc
          (Real.sqrt (hH.eigenvalues s) : ℂ) * U s₁ s * X a₁ a₂ *
              ((Real.sqrt (hH.eigenvalues s) : ℂ) * (starRingEnd ℂ) (U s₂ s))
            = X a₁ a₂ * (U s₁ s * ((Real.sqrt (hH.eigenvalues s) : ℂ) *
                (Real.sqrt (hH.eigenvalues s) : ℂ)) * (starRingEnd ℂ) (U s₂ s)) := by ring
          _ = X a₁ a₂ * (U s₁ s * (hH.eigenvalues s : ℂ) * (starRingEnd ℂ) (U s₂ s)) := by rw [hsq]
      · intro k _ hka; simp [Ne.symm hka]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro j _ hja; simp [Ne.symm hja]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [hterm]
  rw [← Finset.mul_sum]
  congr 1
  conv_rhs => rw [hspec]
  rw [Matrix.mul_apply]
  refine Finset.sum_congr rfl fun s _ => ?_
  rw [Matrix.mul_diagonal]

/-- CPTP left-inverse of an isometry `V : Matrix B A ℂ` (`Vᴴ * V = 1`). -/
def Channel.leftInverseOfIsometry {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] [Nonempty A]
    (V : Matrix B A ℂ) (hV : Vᴴ * V = 1) : Channel B A where
  count := Fintype.card B + 1
  kraus := fun k =>
    if hk : k.val = 0 then Vᴴ
    else
      let b := (Fintype.equivFin B).symm ⟨k.val - 1, by omega⟩
      let a0 : A := Classical.arbitrary A
      let P : Square B := 1 - V * Vᴴ
      Matrix.of fun a b' => if a = a0 then P b b' else 0
  tracePreserving := by
    let P : Square B := 1 - V * Vᴴ
    have hPh : Pᴴ = P := by
      simp [P, Matrix.conjTranspose_sub, Matrix.conjTranspose_mul]
    have hP2 : P * P = P := by
      simp only [P, Matrix.sub_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one]
      have hVV : (V * Vᴴ) * (V * Vᴴ) = V * Vᴴ := by
        calc
          (V * Vᴴ) * (V * Vᴴ) = V * (Vᴴ * V) * Vᴴ := by simp only [Matrix.mul_assoc]
          _ = V * Vᴴ := by rw [hV, Matrix.mul_one]
      rw [hVV]; abel
    rw [Fin.sum_univ_succ]
    simp only [Fin.val_zero, ↓reduceDIte, Fin.val_succ, Nat.add_eq_zero_iff, one_ne_zero, and_false,
      Nat.add_sub_cancel, Matrix.conjTranspose_conjTranspose]
    have htail :
        ∑ x : Fin (Fintype.card B),
          (Matrix.of fun a b' => if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0)ᴴ *
          Matrix.of (fun a b' => if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0) =
        P := by
      rw [← Equiv.sum_comp (Fintype.equivFin B)]
      simp only [Equiv.symm_apply_apply]
      ext b₁ b₂
      simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
      have hterm : ∀ b : B,
          ∑ a : A, star (if a = Classical.arbitrary A then P b b₁ else 0) *
            (if a = Classical.arbitrary A then P b b₂ else 0) =
          Pᴴ b₁ b * P b b₂ := by
        intro b
        rw [Finset.sum_eq_single (Classical.arbitrary A)]
        · simp [Matrix.conjTranspose_apply]
        · intro a _ ha; simp [ha]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hterm]
      change (Pᴴ * P) b₁ b₂ = P b₁ b₂
      rw [hPh, hP2]
    rw [htail]
    simp [P]

lemma Channel.leftInverseOfIsometry_apply_conj {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] [Nonempty A]
    (V : Matrix B A ℂ) (hV : Vᴴ * V = 1) (X : Square A) :
    (Channel.leftInverseOfIsometry V hV).apply (V * X * Vᴴ) = X := by
  unfold Channel.leftInverseOfIsometry Channel.apply
  dsimp only
  rw [Fin.sum_univ_succ]
  simp only [Fin.val_zero, ↓reduceDIte, Fin.val_succ, Nat.add_eq_zero_iff, one_ne_zero, and_false,
    Nat.add_sub_cancel, Matrix.conjTranspose_conjTranspose]
  have hfirst : Vᴴ * (V * X * Vᴴ) * V = X := by
    calc
      Vᴴ * (V * X * Vᴴ) * V = (Vᴴ * V) * X * (Vᴴ * V) := by simp only [Matrix.mul_assoc]
      _ = X := by rw [hV, Matrix.one_mul, Matrix.mul_one]
  let P : Square B := 1 - V * Vᴴ
  have hPV : P * V = 0 := by
    rw [show P = 1 - V * Vᴴ from rfl, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc,
      hV, Matrix.mul_one, sub_self]
  have htail : ∀ x : Fin (Fintype.card B),
      (Matrix.of fun a b' =>
        if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0) *
      (V * X * Vᴴ) *
      (Matrix.of fun a b' =>
        if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0)ᴴ = 0 := by
    intro x
    set b := (Fintype.equivFin B).symm x
    let K : Matrix A B ℂ := Matrix.of fun a b' => if a = Classical.arbitrary A then P b b' else 0
    have hmulV : K * V = 0 := by
      ext a₁ a₂
      simp only [K, Matrix.mul_apply, Matrix.of_apply, Matrix.zero_apply]
      by_cases ha : a₁ = Classical.arbitrary A
      · simp only [ha, ↓reduceIte]
        have := congrFun (congrFun hPV b) a₂
        simpa [Matrix.mul_apply] using this
      · simp [ha]
    change K * (V * X * Vᴴ) * Kᴴ = 0
    calc
      K * (V * X * Vᴴ) * Kᴴ = (K * V) * (X * Vᴴ * Kᴴ) := by simp only [Matrix.mul_assoc]
      _ = 0 := by rw [hmulV, Matrix.zero_mul]
  change Vᴴ * (V * X * Vᴴ) * V + ∑ x : Fin (Fintype.card B),
      (Matrix.of fun a b' =>
        if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0) *
      (V * X * Vᴴ) *
      (Matrix.of fun a b' =>
        if a = Classical.arbitrary A then P ((Fintype.equivFin B).symm x) b' else 0)ᴴ = X
  rw [hfirst, Finset.sum_eq_zero (fun x _ => htail x), add_zero]

/-- POVM measurement channel outputting classical index `Fin k`. -/
def Channel.ofPOVM {A : Type} {k : ℕ} [DecidableEq A] [Fintype A]
    (E : Fin k → Square A) (hE_psd : ∀ i, (E i).PosSemidef) (hE_sum : ∑ i, E i = 1) :
    Channel A (Fin k) where
  count := k * Fintype.card A
  kraus := fun idx =>
    let p := finProdFinEquiv.symm idx
    let i := p.1
    let z := (Fintype.equivFin A).symm p.2
    let K := psdSqrt (hE_psd i)
    Matrix.of fun j a => if j = i then K z a else 0
  tracePreserving := by
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply]
    rw [Fintype.sum_prod_type]
    have hinner : ∀ i : Fin k,
        ∑ idx : Fin (Fintype.card A),
          (Matrix.of fun j a => if j = i then psdSqrt (hE_psd i) ((Fintype.equivFin A).symm idx) a else 0)ᴴ *
          Matrix.of (fun j a => if j = i then psdSqrt (hE_psd i) ((Fintype.equivFin A).symm idx) a else 0) =
        E i := by
      intro i
      rw [← Equiv.sum_comp (Fintype.equivFin A)]
      simp only [Equiv.symm_apply_apply]
      ext a₁ a₂
      simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
      have h1 : ∀ z : A,
          ∑ j : Fin k, star (if j = i then psdSqrt (hE_psd i) z a₁ else 0) *
            (if j = i then psdSqrt (hE_psd i) z a₂ else 0) =
          (psdSqrt (hE_psd i))ᴴ a₁ z * psdSqrt (hE_psd i) z a₂ := by
        intro z
        rw [Finset.sum_eq_single i]
        · simp [Matrix.conjTranspose_apply]
        · intro j _ hj; simp [hj]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [h1]
      change ((psdSqrt (hE_psd i))ᴴ * psdSqrt (hE_psd i)) a₁ a₂ = E i a₁ a₂
      rw [(psdSqrt_isHermitian (hE_psd i)).eq, psdSqrt_mul_self]
    simp_rw [hinner]
    exact hE_sum

lemma Channel.ofPOVM_apply {A : Type} {k : ℕ} [DecidableEq A] [Fintype A]
    (E : Fin k → Square A) (hE_psd : ∀ i, (E i).PosSemidef) (hE_sum : ∑ i, E i = 1)
    (X : Square A) (j₁ j₂ : Fin k) :
    (Channel.ofPOVM E hE_psd hE_sum).apply X j₁ j₂ =
      if j₁ = j₂ then (E j₁ * X).trace else 0 := by
  unfold Channel.ofPOVM Channel.apply
  dsimp only
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_prod_type]
  simp only [Matrix.sum_apply]
  by_cases hj : j₁ = j₂
  · subst hj
    rw [if_pos rfl, Finset.sum_eq_single j₁]
    · rw [← Equiv.sum_comp (Fintype.equivFin A)]
      simp only [Equiv.symm_apply_apply]
      have hterm : ∀ z : A,
          ((Matrix.of fun j a => if j = j₁ then psdSqrt (hE_psd j₁) z a else 0) * X *
           (Matrix.of fun j a => if j = j₁ then psdSqrt (hE_psd j₁) z a else 0)ᴴ) j₁ j₁ =
          (psdSqrt (hE_psd j₁) * X * (psdSqrt (hE_psd j₁))ᴴ) z z := by
        intro z
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, ↓reduceIte]
      simp_rw [hterm]
      change (psdSqrt (hE_psd j₁) * X * (psdSqrt (hE_psd j₁))ᴴ).trace = (E j₁ * X).trace
      rw [Matrix.trace_mul_cycle, (psdSqrt_isHermitian (hE_psd j₁)).eq, psdSqrt_mul_self]
    · intro i _ hij
      refine Finset.sum_eq_zero fun idx _ => ?_
      simp [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, Ne.symm hij]
    · intro h; exact absurd (Finset.mem_univ _) h
  · rw [if_neg hj]
    refine Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun idx _ => ?_
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
    refine Finset.sum_eq_zero fun a _ => ?_
    by_cases h1 : j₁ = i
    · have h2 : j₂ ≠ i := fun h => hj (h1.trans h.symm)
      simp [h2]
    · simp [h1]

/-- Copying a classical basis state `|i⟩ ↦ |i, i⟩`. -/
def Channel.copyClassical (I : Type) [DecidableEq I] [Fintype I] : Channel I (I × I) :=
  Channel.ofIsometry (Matrix.of fun p i => if p = (i, i) then 1 else 0) (by
    ext i₁ i₂
    rw [Matrix.mul_apply]
    simp only [Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.one_apply]
    rw [Finset.sum_eq_single (i₁, i₁)]
    · by_cases h : i₁ = i₂ <;> simp [h]
    · intro p _ hp; simp [hp]
    · intro h; exact absurd (Finset.mem_univ _) h)

/-- Helper Kraus operator for `Channel.classicalControl`. -/
def classicalControlKraus {I A B : Type} [DecidableEq I] [DecidableEq A] [Fintype B]
    (F : I → Channel A B) (p : Σ i : I, Fin (F i).count) : Matrix B (I × A) ℂ :=
  Matrix.of fun b q => if q.1 = p.1 then (F p.1).kraus p.2 b q.2 else 0

/-- Classically controlled channel: reads classical index `i : I` and applies `F i` to `A`. -/
def Channel.classicalControl {I A B : Type}
    [DecidableEq I] [DecidableEq A] [Fintype I] [Fintype A] [Fintype B]
    (F : I → Channel A B) : Channel (I × A) B where
  count := Fintype.card (Σ i : I, Fin (F i).count)
  kraus := fun idx =>
    classicalControlKraus F ((Fintype.equivFin (Σ i : I, Fin (F i).count)).symm idx)
  tracePreserving := by
    rw [← Equiv.sum_comp (Fintype.equivFin (Σ i : I, Fin (F i).count))]
    simp only [Equiv.symm_apply_apply]
    rw [Fintype.sum_sigma]
    ext ⟨i₁, a₁⟩ ⟨i₂, a₂⟩
    simp only [classicalControlKraus, Matrix.sum_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.one_apply]
    by_cases hi : i₁ = i₂
    · subst hi
      rw [Finset.sum_eq_single i₁]
      · simp only [↓reduceIte, Prod.mk.injEq, true_and]
        have htp := congrFun (congrFun (F i₁).tracePreserving a₁) a₂
        simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
          Matrix.one_apply] using htp
      · intro i _ hne
        refine Finset.sum_eq_zero fun r _ => Finset.sum_eq_zero fun b _ => ?_
        simp [Ne.symm hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    · rw [ite_eq_right_iff.mpr (fun h => absurd (Prod.mk.inj h).1 hi)]
      refine Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun r _ =>
        Finset.sum_eq_zero fun b _ => ?_
      by_cases h1 : i₁ = i
      · have h2 : i₂ ≠ i := fun h => hi (h1.trans h.symm)
        simp [h2]
      · simp [h1]

lemma Channel.classicalControl_apply {I A B : Type}
    [DecidableEq I] [DecidableEq A] [Fintype I] [Fintype A] [Fintype B]
    (F : I → Channel A B) (X : Square (I × A)) :
    (Channel.classicalControl F).apply X =
      ∑ i : I, (F i).apply (Matrix.of fun a₁ a₂ => X (i, a₁) (i, a₂)) := by
  unfold Channel.classicalControl Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Σ i : I, Fin (F i).count))]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun r _ => ?_
  ext b₁ b₂
  simp only [classicalControlKraus, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
  rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
  · simp only [↓reduceIte]
    refine Finset.sum_congr rfl fun a₂ _ => ?_
    congr 1
    rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
    · simp
    · intro i' _ hne; simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro i' _ hne
    refine Finset.sum_eq_zero fun a₂ _ => by simp [hne]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- `m`-fold parallel tensor power of a channel `Φ`. -/
def Channel.tensorPow {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (m : ℕ) : Channel (Fin m → A) (Fin m → B) where
  count := Fintype.card (Fin m → Fin Φ.count)
  kraus := fun idx =>
    let g := (Fintype.equivFin (Fin m → Fin Φ.count)).symm idx
    Matrix.of fun b a => ∏ t : Fin m, Φ.kraus (g t) (b t) (a t)
  tracePreserving := by
    rw [← Equiv.sum_comp (Fintype.equivFin (Fin m → Fin Φ.count))]
    simp only [Equiv.symm_apply_apply]
    ext a₁ a₂
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.one_apply]
    have h1 : ∀ g : Fin m → Fin Φ.count,
        ∑ b : Fin m → B,
          star (∏ t : Fin m, Φ.kraus (g t) (b t) (a₁ t)) *
            ∏ t : Fin m, Φ.kraus (g t) (b t) (a₂ t) =
        ∏ t : Fin m, ∑ b : B, star (Φ.kraus (g t) b (a₁ t)) * Φ.kraus (g t) b (a₂ t) := by
      intro g
      simp_rw [star_prod, ← Finset.prod_mul_distrib]
      exact (Fintype.prod_sum fun t b => star (Φ.kraus (g t) b (a₁ t)) * Φ.kraus (g t) b (a₂ t)).symm
    simp_rw [h1]
    have hprod := (Fintype.prod_sum fun (t : Fin m) (r : Fin Φ.count) =>
      ∑ b : B, star (Φ.kraus r b (a₁ t)) * Φ.kraus r b (a₂ t)).symm
    rw [hprod]
    have htp : ∀ t : Fin m,
        ∑ r : Fin Φ.count, ∑ b : B, star (Φ.kraus r b (a₁ t)) * Φ.kraus r b (a₂ t) =
        if a₁ t = a₂ t then 1 else 0 := by
      intro t
      have h := congrFun (congrFun Φ.tracePreserving (a₁ t)) (a₂ t)
      simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
    simp_rw [htp]
    by_cases h : a₁ = a₂
    · subst h; simp
    · rw [if_neg h]
      obtain ⟨t, ht⟩ : ∃ t, a₁ t ≠ a₂ t := by
        by_contra hall; push_neg at hall; exact h (funext hall)
      exact Finset.prod_eq_zero (Finset.mem_univ t) (if_neg ht)

lemma Channel.tensorPow_zero_apply {A B : Type} [DecidableEq A] [Fintype A] [Fintype B]
    (Φ : Channel A B) (X : Square (Fin 0 → A)) :
    (Φ.tensorPow 0).apply X = Matrix.of fun _ _ => X Fin.elim0 Fin.elim0 := by
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin 0 → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply]
  ext b₁ b₂
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Finset.univ_eq_empty, Finset.prod_empty, star_one, one_mul, mul_one]
  have hcard1 : (Finset.univ : Finset (Fin 0 → Fin Φ.count)) = {Fin.elim0} := by
    ext g; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
    exact Subsingleton.elim g Fin.elim0
  have hcard2 : (Finset.univ : Finset (Fin 0 → A)) = {Fin.elim0} := by
    ext a; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
    exact Subsingleton.elim a Fin.elim0
  rw [hcard1, hcard2]
  simp

/-- Equivalence `(Fin (m + 1) → T) ≃ T × (Fin m → T)`. -/
def finSuccFunEquiv (T : Type) (m : ℕ) : (Fin (m + 1) → T) ≃ T × (Fin m → T) where
  toFun := fun f => (f 0, fun t => f t.succ)
  invFun := fun p => Fin.cons p.1 p.2
  left_inv := fun f => Fin.cons_self_tail f
  right_inv := fun ⟨x, f⟩ => by ext <;> simp

@[simp]
lemma finSuccFunEquiv_apply {T : Type} {m : ℕ} (f : Fin (m + 1) → T) :
    finSuccFunEquiv T m f = (f 0, fun t => f t.succ) := rfl

@[simp]
lemma finSuccFunEquiv_symm_apply {T : Type} {m : ℕ} (p : T × (Fin m → T)) :
    (finSuccFunEquiv T m).symm p = Fin.cons p.1 p.2 := rfl

lemma Channel.tensorPow_succ_apply {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (Φ : Channel A B) (m : ℕ) (X : Square (Fin (m + 1) → A)) :
    (Φ.tensorPow (m + 1)).apply X =
      ((Φ.tensor (Φ.tensorPow m)).apply
        (X.submatrix (finSuccFunEquiv A m).symm (finSuccFunEquiv A m).symm)).submatrix
        (finSuccFunEquiv B m) (finSuccFunEquiv B m) := by
  rw [Channel.tensor_apply, Channel.applyPair]
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin (m + 1) → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply]
  rw [← Equiv.sum_comp (finSuccFunEquiv (Fin Φ.count) m).symm]
  rw [Fintype.sum_prod_type]
  ext b₁ b₂
  simp only [Matrix.submatrix_apply, Matrix.sum_apply]
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin m → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply]
  refine Finset.sum_congr rfl fun g _ => ?_
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.submatrix_apply]
  rw [← Equiv.sum_comp (finSuccFunEquiv A m).symm]
  simp_rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun a₂₀ _ => Finset.sum_congr rfl fun a₂s _ => ?_
  congr 1
  · rw [← Equiv.sum_comp (finSuccFunEquiv A m).symm]
    simp_rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun a₁₀ _ => Finset.sum_congr rfl fun a₁s _ => ?_
    congr 1
    simp only [finSuccFunEquiv_apply, finSuccFunEquiv_symm_apply]
    rw [Fin.prod_univ_succ]
    simp
  · simp only [finSuccFunEquiv_apply, finSuccFunEquiv_symm_apply]
    rw [Fin.prod_univ_succ]
    simp only [Fin.cons_zero, Fin.cons_succ, star_mul']

end ChannelAlgebra

/-! ### Section 4: `DiamondAtMost` Algebra & Choi-Fidelity Bound -/

section DiamondAlgebra

lemma amplify_comp {A B C Ref : Type} (F : Square B → Square C) (G : Square A → Square B)
    (X : Square (A × Ref)) :
    amplify (F ∘ G) X = amplify F (amplify G X) := rfl

lemma amplify_id {A Ref : Type} (X : Square (A × Ref)) :
    amplify id X = X := rfl

lemma amplify_channel_eq_tensor {A B Ref : Type}
    [DecidableEq A] [DecidableEq Ref] [Fintype A] [Fintype B] [Fintype Ref]
    (Φ : Channel A B) (X : Square (A × Ref)) :
    amplify Φ.apply X = (Φ.tensor (Channel.id Ref)).apply X := by
  rw [Channel.tensor_apply]
  unfold Channel.applyPair Channel.id
  change amplify Φ.apply X = ∑ k : Fin Φ.count, ∑ _ : Fin 1,
    Matrix.kronecker (Φ.kraus k) (1 : Square Ref) * X *
      (Matrix.kronecker (Φ.kraus k) (1 : Square Ref))ᴴ
  simp only [Fin.sum_univ_one]
  ext ⟨b₁, r₁⟩ ⟨b₂, r₂⟩
  simp only [amplify, Channel.apply, Matrix.sum_apply,
    Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply,
    Matrix.one_apply]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Fintype.sum_prod_type_right, Finset.sum_eq_single r₂]
  · simp only [↓reduceIte, star_one, mul_one]
    refine Finset.sum_congr rfl fun a₂ _ => ?_
    congr 1
    rw [Fintype.sum_prod_type_right, Finset.sum_eq_single r₁]
    · simp only [↓reduceIte, mul_one]; rfl
    · intro r _ hr; refine Finset.sum_eq_zero fun a₁ _ => by simp [Ne.symm hr]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro r _ hr
    refine Finset.sum_eq_zero fun a₂ _ => by simp [Ne.symm hr]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma amplify_submatrix_right {A B Ref₁ Ref₂ : Type}
    (T : Square A → Square B) (e : Ref₂ ≃ Ref₁) (X : Square (A × Ref₁)) :
    amplify T (X.submatrix (Prod.map id e) (Prod.map id e)) =
      (amplify T X).submatrix (Prod.map id e) (Prod.map id e) := by
  ext ⟨b₁, r₁⟩ ⟨b₂, r₂⟩
  rfl

/-- `DiamondAtMost` holds at EVERY finite reference type `Ref`, not just `Basis k`. -/
lemma diamondAtMost_any_ref {A B Ref : Type}
    [Fintype A] [Fintype B] [Fintype Ref] [DecidableEq A] [DecidableEq B] [DecidableEq Ref]
    {F G : Square A → Square B} {ε : ℝ} (h : DiamondAtMost F G ε)
    (X : Square (A × Ref)) :
    traceNorm (amplify F X - amplify G X) ≤ ε * traceNorm X := by
  by_cases hne : Nonempty Ref
  · have hpos : 0 < Fintype.card Ref := Fintype.card_pos
    let k := Fintype.card Ref - 1
    have hk : k + 1 = Fintype.card Ref := Nat.sub_add_cancel hpos
    let e : Basis k ≃ Ref := (finCongr hk).trans (Fintype.equivFin Ref).symm
    let eA : A × Basis k ≃ A × Ref := Equiv.prodCongr (Equiv.refl A) e
    let eB : B × Basis k ≃ B × Ref := Equiv.prodCongr (Equiv.refl B) e
    have hX := h k (X.submatrix eA eA)
    have hdiff : amplify F (X.submatrix eA eA) - amplify G (X.submatrix eA eA) =
        (amplify F X - amplify G X).submatrix eB eB := by
      ext ⟨b₁, r₁⟩ ⟨b₂, r₂⟩; rfl
    rw [hdiff, traceNorm_submatrix_equiv eB, traceNorm_submatrix_equiv eA] at hX
    exact hX
  · haveI : IsEmpty Ref := not_nonempty_iff.mp hne
    have h0 : amplify F X - amplify G X = 0 := by ext ⟨_, r⟩; exact isEmptyElim r
    have hX0 : X = 0 := by ext ⟨_, r⟩; exact isEmptyElim r
    rw [h0, hX0, traceNorm_zero, traceNorm_zero, mul_zero]

lemma diamondAtMost_refl {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    (F : Square A → Square B) : DiamondAtMost F F 0 := by
  intro k X; simp [traceNorm_zero]

lemma diamondAtMost_symm {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    {F G : Square A → Square B} {ε : ℝ} (h : DiamondAtMost F G ε) :
    DiamondAtMost G F ε := by
  intro k X
  rw [traceNorm_sub_comm]
  exact h k X

lemma diamondAtMost_mono {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    {F G : Square A → Square B} {ε₁ ε₂ : ℝ} (h : DiamondAtMost F G ε₁) (hle : ε₁ ≤ ε₂) :
    DiamondAtMost F G ε₂ := by
  intro k X
  exact (h k X).trans (mul_le_mul_of_nonneg_right hle (traceNorm_nonneg X))

lemma diamondAtMost_trans {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    {F G H : Square A → Square B} {ε₁ ε₂ : ℝ}
    (h₁ : DiamondAtMost F G ε₁) (h₂ : DiamondAtMost G H ε₂) :
    DiamondAtMost F H (ε₁ + ε₂) := by
  intro k X
  have hsplit : amplify F X - amplify H X =
      (amplify F X - amplify G X) + (amplify G X - amplify H X) := by abel
  rw [hsplit]
  calc
    traceNorm ((amplify F X - amplify G X) + (amplify G X - amplify H X))
      ≤ traceNorm (amplify F X - amplify G X) + traceNorm (amplify G X - amplify H X) :=
        traceNorm_add_le _ _
    _ ≤ ε₁ * traceNorm X + ε₂ * traceNorm X := add_le_add (h₁ k X) (h₂ k X)
    _ = (ε₁ + ε₂) * traceNorm X := by ring

lemma diamondAtMost_comp_left {A B C : Type}
    [Fintype A] [Fintype B] [Fintype C] [DecidableEq A] [DecidableEq B] [DecidableEq C]
    (Ψ : Channel B C) {F G : Square A → Square B} {ε : ℝ}
    (h : DiamondAtMost F G ε) :
    DiamondAtMost (Ψ.apply ∘ F) (Ψ.apply ∘ G) ε := by
  intro k X
  rw [amplify_comp, amplify_comp, amplify_channel_eq_tensor, amplify_channel_eq_tensor,
    ← channel_apply_sub]
  exact (traceNorm_channel_apply_le _ _).trans (h k X)

lemma diamondAtMost_comp_right {A₀ A B : Type}
    [Fintype A₀] [Fintype A] [Fintype B] [DecidableEq A₀] [DecidableEq A] [DecidableEq B]
    (Φ : Channel A₀ A) {F G : Square A → Square B} {ε : ℝ} (hε : 0 ≤ ε)
    (h : DiamondAtMost F G ε) :
    DiamondAtMost (F ∘ Φ.apply) (G ∘ Φ.apply) ε := by
  intro k X
  rw [amplify_comp, amplify_comp]
  calc
    traceNorm (amplify F (amplify Φ.apply X) - amplify G (amplify Φ.apply X))
      ≤ ε * traceNorm (amplify Φ.apply X) := h k (amplify Φ.apply X)
    _ = ε * traceNorm ((Φ.tensor (Channel.id (Basis k))).apply X) := by
        rw [amplify_channel_eq_tensor]
    _ ≤ ε * traceNorm X :=
        mul_le_mul_of_nonneg_left (traceNorm_channel_apply_le _ X) hε

lemma diamondAtMost_nonneg {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    [Nonempty A] {F G : Square A → Square B} {ε : ℝ} (h : DiamondAtMost F G ε) : 0 ≤ ε := by
  have h1 := h 0 (1 : Square (A × Basis 0))
  have htr : traceNorm (1 : Square (A × Basis 0)) = (Fintype.card A : ℝ) := by
    rw [traceNorm_posSemidef Matrix.PosSemidef.one]
    simp [Matrix.trace]
  rw [htr] at h1
  have hpos : (0 : ℝ) < Fintype.card A := Nat.cast_pos.mpr Fintype.card_pos
  nlinarith [traceNorm_nonneg (amplify F (1 : Square (A × Basis 0)) - amplify G 1)]

lemma diamondAtMost_tensor_id_right {A B C : Type}
    [Fintype A] [Fintype B] [Fintype C] [DecidableEq A] [DecidableEq B] [DecidableEq C]
    {Φ Ψ : Channel A B} {ε : ℝ} (h : DiamondAtMost Φ.apply Ψ.apply ε) :
    DiamondAtMost (Φ.tensor (Channel.id C)).apply (Ψ.tensor (Channel.id C)).apply ε := by
  intro k X
  let eA : (A × C) × Basis k ≃ A × (C × Basis k) := Equiv.prodAssoc A C (Basis k)
  let eB : (B × C) × Basis k ≃ B × (C × Basis k) := Equiv.prodAssoc B C (Basis k)
  have h1 : ∀ (Θ : Channel A B),
      amplify (Θ.tensor (Channel.id C)).apply X =
        (amplify Θ.apply (X.submatrix eA.symm eA.symm)).submatrix eB eB := by
    intro Θ
    ext ⟨⟨b₁, c₁⟩, r₁⟩ ⟨⟨b₂, c₂⟩, r₂⟩
    let Y : Square (A × C) := fun p q => X (p, r₁) (q, r₂)
    change (Θ.tensor (Channel.id C)).apply Y (b₁, c₁) (b₂, c₂) = _
    rw [← amplify_channel_eq_tensor Θ Y]
    rfl
  have hsub : (amplify Φ.apply (X.submatrix eA.symm eA.symm)).submatrix eB eB -
      (amplify Ψ.apply (X.submatrix eA.symm eA.symm)).submatrix eB eB =
      (amplify Φ.apply (X.submatrix eA.symm eA.symm) -
        amplify Ψ.apply (X.submatrix eA.symm eA.symm)).submatrix eB eB := rfl
  rw [h1 Φ, h1 Ψ, hsub, traceNorm_submatrix_equiv eB]
  calc
    traceNorm (amplify Φ.apply (X.submatrix eA.symm eA.symm) -
        amplify Ψ.apply (X.submatrix eA.symm eA.symm))
      ≤ ε * traceNorm (X.submatrix eA.symm eA.symm) :=
        diamondAtMost_any_ref h (X.submatrix eA.symm eA.symm)
    _ = ε * traceNorm X := by rw [traceNorm_submatrix_equiv eA.symm]

lemma diamondAtMost_tensor_id_left {A B C : Type}
    [Fintype A] [Fintype B] [Fintype C] [DecidableEq A] [DecidableEq B] [DecidableEq C]
    {Φ Ψ : Channel A B} {ε : ℝ} (h : DiamondAtMost Φ.apply Ψ.apply ε) :
    DiamondAtMost ((Channel.id C).tensor Φ).apply ((Channel.id C).tensor Ψ).apply ε := by
  have h1 : ∀ (Θ : Channel A B) (X : Square (C × A)),
      ((Channel.id C).tensor Θ).apply X =
        ((Channel.ofEquiv (Equiv.prodComm B C)).apply ∘
          ((Θ.tensor (Channel.id C)).apply ∘
            (Channel.ofEquiv (Equiv.prodComm C A)).apply)) X := by
    intro Θ X
    simp only [Function.comp_apply, Channel.ofEquiv_apply, Equiv.prodComm_symm,
      Channel.tensor_apply, Channel.applyPair, Channel.id, Finset.univ_unique,
      Fin.default_eq_zero, Finset.sum_singleton]
    ext ⟨c₁, b₁⟩ ⟨c₂, b₂⟩
    simp only [Matrix.submatrix_apply, Equiv.prodComm_apply, Prod.swap_prod_mk,
      Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Equiv.sum_comp (Equiv.prodComm A C)]
    refine Finset.sum_congr rfl fun ⟨a₂, c₂'⟩ _ => ?_
    simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
    congr 1
    · rw [← Equiv.sum_comp (Equiv.prodComm A C)]
      refine Finset.sum_congr rfl fun ⟨a₁, c₁'⟩ _ => ?_
      by_cases hc : c₁ = c₁' <;> simp [hc, mul_comm, mul_left_comm]
    · by_cases hc : c₂ = c₂' <;> simp [hc, mul_comm]
  have hfunΦ : ((Channel.id C).tensor Φ).apply =
      (Channel.ofEquiv (Equiv.prodComm B C)).apply ∘
        ((Φ.tensor (Channel.id C)).apply ∘ (Channel.ofEquiv (Equiv.prodComm C A)).apply) :=
    funext (h1 Φ)
  have hfunΨ : ((Channel.id C).tensor Ψ).apply =
      (Channel.ofEquiv (Equiv.prodComm B C)).apply ∘
        ((Ψ.tensor (Channel.id C)).apply ∘ (Channel.ofEquiv (Equiv.prodComm C A)).apply) :=
    funext (h1 Ψ)
  rw [hfunΦ, hfunΨ]
  by_cases hA : Nonempty A
  · exact diamondAtMost_comp_left _
      (diamondAtMost_comp_right _ (diamondAtMost_nonneg h) (diamondAtMost_tensor_id_right h))
  · haveI : IsEmpty A := not_nonempty_iff.mp hA
    intro k X
    have hX0 : X = 0 := by ext ⟨⟨_, a⟩, _⟩; exact isEmptyElim a
    rw [hX0]
    have hchan0 : ∀ {U V : Type} [DecidableEq U] [Fintype U] [Fintype V] (Θ : Channel U V),
        Θ.apply 0 = 0 := fun Θ => by simp [Channel.apply]
    have h0 : amplify ((Channel.ofEquiv (Equiv.prodComm B C)).apply ∘
        (Φ.tensor (Channel.id C)).apply ∘ (Channel.ofEquiv (Equiv.prodComm C A)).apply)
        (0 : Square ((C × A) × Basis k)) = 0 := by
      ext ⟨⟨c₁, b₁⟩, r₁⟩ ⟨⟨c₂, b₂⟩, r₂⟩
      change ((Channel.ofEquiv (Equiv.prodComm B C)).apply
        ((Φ.tensor (Channel.id C)).apply
          ((Channel.ofEquiv (Equiv.prodComm C A)).apply 0))) (c₁, b₁) (c₂, b₂) = 0
      rw [hchan0, hchan0, hchan0]; rfl
    have h0' : amplify ((Channel.ofEquiv (Equiv.prodComm B C)).apply ∘
        (Ψ.tensor (Channel.id C)).apply ∘ (Channel.ofEquiv (Equiv.prodComm C A)).apply)
        (0 : Square ((C × A) × Basis k)) = 0 := by
      ext ⟨⟨c₁, b₁⟩, r₁⟩ ⟨⟨c₂, b₂⟩, r₂⟩
      change ((Channel.ofEquiv (Equiv.prodComm B C)).apply
        ((Ψ.tensor (Channel.id C)).apply
          ((Channel.ofEquiv (Equiv.prodComm C A)).apply 0))) (c₁, b₁) (c₂, b₂) = 0
      rw [hchan0, hchan0, hchan0]; rfl
    rw [h0, h0', sub_self, traceNorm_zero, traceNorm_zero, mul_zero]

lemma diamondAtMost_tensor {A B C D : Type}
    [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    [DecidableEq A] [DecidableEq B] [DecidableEq C] [DecidableEq D]
    {Φ₁ Ψ₁ : Channel A C} {Φ₂ Ψ₂ : Channel B D} {ε₁ ε₂ : ℝ}
    (hε₁ : 0 ≤ ε₁)
    (h₁ : DiamondAtMost Φ₁.apply Ψ₁.apply ε₁) (h₂ : DiamondAtMost Φ₂.apply Ψ₂.apply ε₂) :
    DiamondAtMost (Φ₁.tensor Φ₂).apply (Ψ₁.tensor Ψ₂).apply (ε₁ + ε₂) := by
  have hL : (Φ₁.tensor Φ₂).apply =
      (Φ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Φ₂).apply :=
    funext (Channel.tensor_eq_comp Φ₁ Φ₂)
  have hR : (Ψ₁.tensor Ψ₂).apply =
      (Ψ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Ψ₂).apply :=
    funext (Channel.tensor_eq_comp Ψ₁ Ψ₂)
  rw [hL, hR]
  have hstep1 : DiamondAtMost
      ((Φ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Φ₂).apply)
      ((Ψ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Φ₂).apply) ε₁ :=
    diamondAtMost_comp_right ((Channel.id A).tensor Φ₂) hε₁ (diamondAtMost_tensor_id_right h₁)
  have hstep2 : DiamondAtMost
      ((Ψ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Φ₂).apply)
      ((Ψ₁.tensor (Channel.id D)).apply ∘ ((Channel.id A).tensor Ψ₂).apply) ε₂ :=
    diamondAtMost_comp_left (Ψ₁.tensor (Channel.id D)) (diamondAtMost_tensor_id_left h₂)
  exact diamondAtMost_trans hstep1 hstep2

lemma diamondAtMost_tensorPow {A B : Type}
    [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    {Φ Ψ : Channel A B} {ε : ℝ} (hε : 0 ≤ ε) (h : DiamondAtMost Φ.apply Ψ.apply ε) (m : ℕ) :
    DiamondAtMost (Φ.tensorPow m).apply (Ψ.tensorPow m).apply ((m : ℝ) * ε) := by
  induction m with
  | zero =>
    have heq : (Φ.tensorPow 0).apply = (Ψ.tensorPow 0).apply := by
      funext X
      rw [Channel.tensorPow_zero_apply, Channel.tensorPow_zero_apply]
    rw [heq]; simpa using diamondAtMost_refl (Ψ.tensorPow 0).apply
  | succ m ih =>
    have hL : (Φ.tensorPow (m + 1)).apply =
        (Channel.ofEquiv (finSuccFunEquiv B m).symm).apply ∘
          ((Φ.tensor (Φ.tensorPow m)).apply ∘ (Channel.ofEquiv (finSuccFunEquiv A m)).apply) := by
      funext X
      simp only [Function.comp_apply, Channel.ofEquiv_apply, Equiv.symm_symm]
      exact Channel.tensorPow_succ_apply Φ m X
    have hR : (Ψ.tensorPow (m + 1)).apply =
        (Channel.ofEquiv (finSuccFunEquiv B m).symm).apply ∘
          ((Ψ.tensor (Ψ.tensorPow m)).apply ∘ (Channel.ofEquiv (finSuccFunEquiv A m)).apply) := by
      funext X
      simp only [Function.comp_apply, Channel.ofEquiv_apply, Equiv.symm_symm]
      exact Channel.tensorPow_succ_apply Ψ m X
    rw [hL, hR]
    have hten := diamondAtMost_tensor hε h ih
    have hadd : ε + (m : ℝ) * ε = ((m + 1 : ℕ) : ℝ) * ε := by push_cast; ring
    rw [hadd] at hten
    exact diamondAtMost_comp_left _ (diamondAtMost_comp_right _ (by positivity) hten)

lemma diamondAtMost_avg {I A B : Type}
    [Fintype I] [Nonempty I] [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    {F G : I → Square A → Square B} {ε : ℝ}
    (h : ∀ i, DiamondAtMost (F i) (G i) ε) :
    DiamondAtMost
      (fun X => ((Fintype.card I : ℂ)⁻¹) • ∑ i : I, F i X)
      (fun X => ((Fintype.card I : ℂ)⁻¹) • ∑ i : I, G i X) ε := by
  intro k X
  have hamp :
      amplify (fun X => ((Fintype.card I : ℂ)⁻¹) • ∑ i : I, F i X) X -
      amplify (fun X => ((Fintype.card I : ℂ)⁻¹) • ∑ i : I, G i X) X =
      ((Fintype.card I : ℂ)⁻¹) • ∑ i : I, (amplify (F i) X - amplify (G i) X) := by
    ext ⟨b₁, r₁⟩ ⟨b₂, r₂⟩
    simp only [amplify, Matrix.sub_apply, Matrix.smul_apply, Matrix.sum_apply, smul_eq_mul,
      Finset.sum_sub_distrib, mul_sub]
  rw [hamp, traceNorm_smul]
  have hcardpos : (0 : ℝ) < Fintype.card I := Nat.cast_pos.mpr Fintype.card_pos
  have hnorm : ‖((Fintype.card I : ℂ)⁻¹)‖ = (Fintype.card I : ℝ)⁻¹ := by
    simp [Complex.norm_real, abs_of_pos hcardpos]
  rw [hnorm]
  calc
    (Fintype.card I : ℝ)⁻¹ * traceNorm (∑ i : I, (amplify (F i) X - amplify (G i) X))
      ≤ (Fintype.card I : ℝ)⁻¹ * ∑ i : I, traceNorm (amplify (F i) X - amplify (G i) X) :=
        mul_le_mul_of_nonneg_left (traceNorm_sum_le _ _) (by positivity)
    _ ≤ (Fintype.card I : ℝ)⁻¹ * ∑ _i : I, (ε * traceNorm X) :=
        mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun i _ => h i k X) (by positivity)
    _ = ε * traceNorm X := by
        simp [Finset.sum_const, nsmul_eq_mul, inv_mul_cancel_left₀ hcardpos.ne']

/-- The canonical maximally entangled pure state `|Ω⟩⟨Ω|` on `A × A`. -/
def maxEntState (A : Type) [Fintype A] [DecidableEq A] : Square (A × A) :=
  Matrix.of fun p q => if p.1 = p.2 ∧ q.1 = q.2 then ((Fintype.card A : ℂ)⁻¹) else 0

lemma isState_maxEntState (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] :
    IsState (maxEntState A) := by
  let d := Fintype.card A
  have hdpos : (0 : ℝ) < d := Nat.cast_pos.mpr Fintype.card_pos
  let ψ : A × A → ℂ := fun p => if p.1 = p.2 then ((Real.sqrt d : ℂ)⁻¹) else 0
  have hψ : ∑ p : A × A, ‖ψ p‖ ^ 2 = 1 := by
    rw [Fintype.sum_prod_type]
    have h1 : ∀ a : A, ∑ b : A, ‖ψ (a, b)‖ ^ 2 = (d : ℝ)⁻¹ := by
      intro a
      rw [Finset.sum_eq_single a]
      · simp [ψ, Complex.norm_real, abs_of_pos (Real.sqrt_pos.mpr hdpos),
          Real.sq_sqrt hdpos.le]
      · intro b _ hba; simp [ψ, Ne.symm hba]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [h1]
    simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    exact mul_inv_cancel₀ hdpos.ne'
  have heq : maxEntState A = Matrix.of fun p q => ψ p * star (ψ q) := by
    ext ⟨a₁, a₂⟩ ⟨b₁, b₂⟩
    simp only [maxEntState, Matrix.of_apply, ψ]
    by_cases h1 : a₁ = a₂ <;> by_cases h2 : b₁ = b₂ <;> simp [d, h1, h2]
    rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt hdpos.le, Complex.ofReal_natCast]
  rw [heq]
  exact isState_pure ψ hψ

lemma maxEntState_isHermitian (A : Type) [Fintype A] [DecidableEq A] :
    (maxEntState A).IsHermitian := by
  ext ⟨a₁, a₂⟩ ⟨b₁, b₂⟩
  simp only [Matrix.conjTranspose_apply, maxEntState, Matrix.of_apply]
  by_cases h1 : b₁ = b₂ <;> by_cases h2 : a₁ = a₂ <;> simp [h1, h2]

lemma maxEntState_mul_self (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] :
    maxEntState A * maxEntState A = maxEntState A := by
  have hd : (Fintype.card A : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  ext ⟨a₁, a₂⟩ ⟨b₁, b₂⟩
  simp only [Matrix.mul_apply, maxEntState, Matrix.of_apply]
  by_cases h1 : a₁ = a₂
  · by_cases h2 : b₁ = b₂
    · simp only [h1, h2, true_and, and_true, ↓reduceIte]
      rw [Fintype.sum_prod_type]
      have hinner : ∀ c : A, ∑ c' : A,
          (if c = c' then (Fintype.card A : ℂ)⁻¹ else 0) *
          (if c = c' then (Fintype.card A : ℂ)⁻¹ else 0) =
          (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ := by
        intro c
        rw [Finset.sum_eq_single c]
        · simp
        · intro c' _ hne; simp [Ne.symm hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hinner]
      simp [Finset.sum_const, nsmul_eq_mul, mul_inv_cancel_left₀ hd]
    · simp only [h1, h2, and_false, ↓reduceIte, mul_zero, Finset.sum_const_zero]
  · simp only [h1, false_and, ↓reduceIte, zero_mul, Finset.sum_const_zero]

/-- Entanglement fidelity `F(Φ) = Re ⟨Ω | (Φ ⊗ id)(|Ω⟩⟨Ω|) | Ω⟩`. -/
def entanglementFidelity {A : Type} [Fintype A] [DecidableEq A] (Φ : Channel A A) : ℝ :=
  ((maxEntState A * amplify Φ.apply (maxEntState A)).trace).re

lemma trace_sq_le_one_of_isState {A : Type} [Fintype A] [DecidableEq A]
    {ρ : Square A} (hρ : IsState ρ) :
    ((ρ * ρ).trace).re ≤ 1 := by
  set hH := hρ.1.isHermitian
  set U : Square A := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hspec : ρ = U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  have htr : ((ρ * ρ).trace).re = ∑ i, (hH.eigenvalues i) ^ 2 := by
    have hmul : (ρ * ρ).trace =
        (Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ) * (hH.eigenvalues i : ℂ))).trace := by
      conv_lhs => rw [hspec]
      calc
        (U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ *
          (U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ)).trace
          = (U * Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * (Uᴴ * U) *
              Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) * Uᴴ).trace := by
              simp only [Matrix.mul_assoc]
        _ = (U * (Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) *
              Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ))) * Uᴴ).trace := by
              rw [hUhU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = (Uᴴ * U * (Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)) *
              Matrix.diagonal (fun i => (hH.eigenvalues i : ℂ)))).trace := by
              rw [Matrix.trace_mul_cycle]
        _ = _ := by rw [hUhU, Matrix.one_mul, Matrix.diagonal_mul_diagonal]
    rw [hmul, Matrix.trace_diagonal, Complex.re_sum]
    refine Finset.sum_congr rfl fun i _ => by simp [sq]
  have hsum : ∑ i, hH.eigenvalues i = 1 := by
    have h1 := congrArg Complex.re hρ.2
    rw [hH.trace_eq_sum_eigenvalues, Complex.re_sum] at h1
    simpa using h1
  rw [htr, ← hsum]
  refine Finset.sum_le_sum fun i _ => ?_
  have hnn := hρ.1.eigenvalues_nonneg i
  have hle1 : hH.eigenvalues i ≤ 1 := by
    rw [← hsum]
    exact Finset.single_le_sum (fun j _ => hρ.1.eigenvalues_nonneg j) (Finset.mem_univ i)
  nlinarith

/-- Choi-fidelity to diamond-norm bound:
`DiamondAtMost Φ.apply id (d⁴ * √(2 * (1 - entanglementFidelity Φ)))`. -/
lemma diamondAtMost_id_of_entanglementFidelity {A : Type}
    [Fintype A] [DecidableEq A] [Nonempty A] (Φ : Channel A A) :
    DiamondAtMost Φ.apply id
      ((Fintype.card A : ℝ) ^ 4 * Real.sqrt (2 * (1 - entanglementFidelity Φ))) := by
  set d := Fintype.card A
  have hdpos : (0 : ℝ) < d := Nat.cast_pos.mpr Fintype.card_pos
  have hdc : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  let Ω := maxEntState A
  have hΩ : IsState Ω := isState_maxEntState A
  let J := amplify Φ.apply Ω
  have hJ : IsState J := by
    rw [show J = (Φ.tensor (Channel.id A)).apply Ω from amplify_channel_eq_tensor Φ Ω]
    exact isState_channel_apply _ hΩ
  let M := J - Ω
  have hMh : Mᴴ = M := by
    simp [M, Matrix.conjTranspose_sub, hJ.1.isHermitian.eq, hΩ.1.isHermitian.eq]
  have hfrob : ((Mᴴ * M).trace).re ≤ 2 * (1 - entanglementFidelity Φ) := by
    rw [hMh]
    have hMM : (M * M).trace =
        (J * J).trace - 2 * (Ω * J).trace + (Ω * Ω).trace := by
      have hexp : M * M = J * J - J * Ω - Ω * J + Ω * Ω := by
        simp only [M, Matrix.sub_mul, Matrix.mul_sub]; abel
      rw [hexp, Matrix.trace_add, Matrix.trace_sub, Matrix.trace_sub,
        Matrix.trace_mul_comm J Ω]
      ring
    rw [hMM, maxEntState_mul_self A, hΩ.2]
    simp only [Complex.add_re, Complex.sub_re, Complex.mul_re, Complex.re_ofNat, Complex.im_ofNat,
      zero_mul, sub_zero, Complex.one_re]
    have hJ2 := trace_sq_le_one_of_isState hJ
    unfold entanglementFidelity
    linarith
  have hMnorm : traceNorm M ≤ (d : ℝ) * Real.sqrt (2 * (1 - entanglementFidelity Φ)) := by
    have h1 := traceNorm_le_sqrt_card_mul_frobenius M
    have hcard : (Fintype.card (A × A) : ℝ) = (d : ℝ) * (d : ℝ) := by
      simp [d, Fintype.card_prod]
    rw [hcard, Real.sqrt_mul_self hdpos.le] at h1
    exact h1.trans (mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt hfrob) hdpos.le)
  -- Express Δ(E_{a₁, a₂}) as d * block of M
  let E : A → A → Square A := fun a₁ a₂ => Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0
  have hblockM : ∀ a₁ a₂ : A,
      Φ.apply (E a₁ a₂) - E a₁ a₂ =
        (d : ℂ) • Matrix.of (fun b₁ b₂ => M (b₁, a₁) (b₂, a₂)) := by
    intro a₁ a₂
    have hΩslice : (fun x y => Ω (x, a₁) (y, a₂)) = ((d : ℂ)⁻¹) • E a₁ a₂ := by
      ext x y
      simp only [Ω, maxEntState, E, d, Matrix.of_apply, Matrix.smul_apply, smul_eq_mul]
      by_cases h : x = a₁ ∧ y = a₂ <;> simp [h]
    ext b₁ b₂
    simp only [Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul, Matrix.of_apply, M, J, amplify]
    rw [hΩslice, channel_apply_smul]
    simp only [Matrix.smul_apply, smul_eq_mul]
    have hΩentry : Ω (b₁, a₁) (b₂, a₂) = (d : ℂ)⁻¹ * E a₁ a₂ b₁ b₂ := by
      simpa using congrFun (congrFun hΩslice b₁) b₂
    rw [hΩentry]
    field_simp [hdc]
  have hEnorm : ∀ a₁ a₂ : A, traceNorm (Φ.apply (E a₁ a₂) - E a₁ a₂) ≤ (d : ℝ) * traceNorm M := by
    intro a₁ a₂
    rw [hblockM a₁ a₂, traceNorm_smul, Complex.norm_natCast]
    refine mul_le_mul_of_nonneg_left ?_ hdpos.le
    have hswap : traceNorm (Matrix.of fun b₁ b₂ => M (b₁, a₁) (b₂, a₂)) =
        traceNorm (fun b₁ b₂ => (M.submatrix (Equiv.prodComm A A) (Equiv.prodComm A A)) (a₁, b₁) (a₂, b₂)) := rfl
    rw [hswap]
    have hle := traceNorm_block_le (M.submatrix (Equiv.prodComm A A) (Equiv.prodComm A A)) a₁ a₂
    rw [traceNorm_submatrix_equiv (Equiv.prodComm A A)] at hle
    exact hle
  -- Decompose amplify (Φ - id) X using matrix units E a₁ a₂
  intro k X
  have hdecomp : amplify Φ.apply X - amplify id X =
      ∑ a₁ : A, ∑ a₂ : A,
        Matrix.kronecker (Φ.apply (E a₁ a₂) - E a₁ a₂)
          (Matrix.of fun r₁ r₂ => X (a₁, r₁) (a₂, r₂)) := by
    ext ⟨b₁, r₁⟩ ⟨b₂, r₂⟩
    simp only [Matrix.sub_apply, amplify, Matrix.sum_apply, Matrix.kronecker,
      Matrix.kroneckerMap_apply, Matrix.of_apply]
    have hslice : (fun x y => X (x, r₁) (y, r₂)) =
        ∑ a₁ : A, ∑ a₂ : A, X (a₁, r₁) (a₂, r₂) • E a₁ a₂ := by
      ext x y
      simp only [Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, E, Matrix.of_apply]
      rw [Finset.sum_eq_single x]
      · rw [Finset.sum_eq_single y]
        · simp
        · intro a₂ _ ha₂; simp [Ne.symm ha₂]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro a₁ _ ha₁
        refine Finset.sum_eq_zero fun a₂ _ => by simp [Ne.symm ha₁]
      · intro h; exact absurd (Finset.mem_univ _) h
    conv_lhs => rw [hslice]
    rw [channel_apply_sum]
    simp_rw [channel_apply_sum, channel_apply_smul]
    simp only [id_eq, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun a₁ _ => ?_
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun a₂ _ => by ring
  rw [hdecomp]
  calc
    traceNorm (∑ a₁ : A, ∑ a₂ : A,
        Matrix.kronecker (Φ.apply (E a₁ a₂) - E a₁ a₂)
          (Matrix.of fun r₁ r₂ => X (a₁, r₁) (a₂, r₂)))
      ≤ ∑ a₁ : A, traceNorm (∑ a₂ : A,
          Matrix.kronecker (Φ.apply (E a₁ a₂) - E a₁ a₂)
            (Matrix.of fun r₁ r₂ => X (a₁, r₁) (a₂, r₂))) := traceNorm_sum_le _ _
    _ ≤ ∑ a₁ : A, ∑ a₂ : A,
          traceNorm (Matrix.kronecker (Φ.apply (E a₁ a₂) - E a₁ a₂)
            (Matrix.of fun r₁ r₂ => X (a₁, r₁) (a₂, r₂))) :=
        Finset.sum_le_sum fun _ _ => traceNorm_sum_le _ _
    _ ≤ ∑ a₁ : A, ∑ a₂ : A,
          ((d : ℝ) * traceNorm M) * traceNorm X := by
        refine Finset.sum_le_sum fun a₁ _ => Finset.sum_le_sum fun a₂ _ => ?_
        calc
          traceNorm _ ≤ traceNorm (Φ.apply (E a₁ a₂) - E a₁ a₂) *
              traceNorm (Matrix.of fun r₁ r₂ => X (a₁, r₁) (a₂, r₂)) := traceNorm_kronecker_le _ _
          _ ≤ ((d : ℝ) * traceNorm M) * traceNorm X :=
              mul_le_mul (hEnorm a₁ a₂) (traceNorm_block_le X a₁ a₂)
                (traceNorm_nonneg _) (mul_nonneg hdpos.le (traceNorm_nonneg _))
    _ = (d : ℝ) ^ 3 * traceNorm M * traceNorm X := by
        simp [d, Finset.sum_const, nsmul_eq_mul]; ring
    _ ≤ (d : ℝ) ^ 3 * ((d : ℝ) * Real.sqrt (2 * (1 - entanglementFidelity Φ))) * traceNorm X := by
        exact mul_le_mul_of_nonneg_right
          (mul_le_mul_of_nonneg_left hMnorm (by positivity)) (traceNorm_nonneg X)
    _ = (d : ℝ) ^ 4 * Real.sqrt (2 * (1 - entanglementFidelity Φ)) * traceNorm X := by ring

end DiamondAlgebra

/-! ### Section 5: Generalized Protocols (`GenProtocol`) & Channel Conversion -/

section GenProtocolSection

/-- A 1-round simultaneous-exchange protocol with arbitrary finite nonempty keep/send types. -/
structure GenProtocol (n : ℕ) (A B AOut BOut L R : Type)
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype AOut] [Fintype BOut] where
  KA : Type
  SA : Type
  KB : Type
  SB : Type
  [finKA : Fintype KA]
  [finSA : Fintype SA]
  [finKB : Fintype KB]
  [finSB : Fintype SB]
  [decKA : DecidableEq KA]
  [decSA : DecidableEq SA]
  [decKB : DecidableEq KB]
  [decSB : DecidableEq SB]
  [neKA : Nonempty KA]
  [neSA : Nonempty SA]
  [neKB : Nonempty KB]
  [neSB : Nonempty SB]
  firstAlice : Bits n → Channel (A × L) (KA × SA)
  firstBob : Bits n → Channel (B × R) (SB × KB)
  lastAlice : Bits n → Bits n → Channel (KA × SB) AOut
  lastBob : Bits n → Bits n → Channel (SA × KB) BOut

attribute [instance] GenProtocol.finKA GenProtocol.finSA GenProtocol.finKB GenProtocol.finSB
  GenProtocol.decKA GenProtocol.decSA GenProtocol.decKB GenProtocol.decSB
  GenProtocol.neKA GenProtocol.neSA GenProtocol.neKB GenProtocol.neSB

def swapMiddleEquiv (A B C D : Type) : (A × B) × (C × D) ≃ (A × C) × (B × D) where
  toFun := swapMiddle
  invFun := swapMiddle
  left_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl

def GenProtocol.apply {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R) (ρ : Square (L × R))
    (x y : Bits n) (X : Square (A × B)) : Square (AOut × BOut) :=
  let localInputs := (Matrix.kronecker X ρ).submatrix swapMiddle swapMiddle
  let beforeExchange := (p.firstAlice x).applyPair (p.firstBob y) localInputs
  let afterExchange := beforeExchange.submatrix swapMiddle swapMiddle
  (p.lastAlice x y).applyPair (p.lastBob x y) afterExchange

/-- Every `GenProtocol` applied to a valid resource state `ρ` is a `Channel`. -/
def GenProtocol.toChannel {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [DecidableEq AOut] [DecidableEq BOut]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R) (ρ : Square (L × R)) (hρ : IsState ρ)
    (x y : Bits n) : Channel (A × B) (AOut × BOut) :=
  ((p.lastAlice x y).tensor (p.lastBob x y)).comp <|
    (Channel.ofEquiv (swapMiddleEquiv p.KA p.SA p.SB p.KB)).comp <|
      ((p.firstAlice x).tensor (p.firstBob y)).comp <|
        (Channel.ofEquiv (swapMiddleEquiv A B L R)).comp <|
          Channel.prepareState (A × B) ρ hρ

lemma GenProtocol.toChannel_apply {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [DecidableEq AOut] [DecidableEq BOut]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R) (ρ : Square (L × R)) (hρ : IsState ρ)
    (x y : Bits n) (X : Square (A × B)) :
    (p.toChannel ρ hρ x y).apply X = p.apply ρ x y X := by
  simp only [GenProtocol.toChannel, GenProtocol.apply, Channel.comp_apply, Channel.tensor_apply,
    Channel.ofEquiv_apply, Channel.prepareState_apply]
  rfl

/-- Equivalence from any finite nonempty type `T` to `Basis (Fintype.card T - 1)`. -/
def equivBasis (T : Type) [Fintype T] [Nonempty T] : T ≃ Basis (Fintype.card T - 1) :=
  (Fintype.equivFin T).trans (finCongr (Nat.sub_add_cancel Fintype.card_pos).symm)

/-- Convert any `GenProtocol` to a `Protocol` with identical `.apply`. -/
def GenProtocol.toProtocol {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R) : Protocol n A B AOut BOut L R where
  keepAlice := Fintype.card p.KA - 1
  sendAlice := Fintype.card p.SA - 1
  keepBob := Fintype.card p.KB - 1
  sendBob := Fintype.card p.SB - 1
  firstAlice := fun x =>
    (Channel.ofEquiv (Equiv.prodCongr (equivBasis p.KA) (equivBasis p.SA))).comp (p.firstAlice x)
  firstBob := fun y =>
    (Channel.ofEquiv (Equiv.prodCongr (equivBasis p.SB) (equivBasis p.KB))).comp (p.firstBob y)
  lastAlice := fun x y =>
    (p.lastAlice x y).comp
      (Channel.ofEquiv (Equiv.prodCongr (equivBasis p.KA).symm (equivBasis p.SB).symm))
  lastBob := fun x y =>
    (p.lastBob x y).comp
      (Channel.ofEquiv (Equiv.prodCongr (equivBasis p.SA).symm (equivBasis p.KB).symm))

/-- Functoriality of `Channel.tensor` with respect to composition. -/
lemma Channel.tensor_comp_apply {A₁ B₁ C₁ A₂ B₂ C₂ : Type}
    [DecidableEq A₁] [DecidableEq B₁] [DecidableEq A₂] [DecidableEq B₂]
    [Fintype A₁] [Fintype B₁] [Fintype C₁] [Fintype A₂] [Fintype B₂] [Fintype C₂]
    (Φ₁ : Channel B₁ C₁) (Ψ₁ : Channel A₁ B₁) (Φ₂ : Channel B₂ C₂) (Ψ₂ : Channel A₂ B₂)
    (X : Square (A₁ × A₂)) :
    ((Φ₁.comp Ψ₁).tensor (Φ₂.comp Ψ₂)).apply X =
      ((Φ₁.tensor Φ₂).comp (Ψ₁.tensor Ψ₂)).apply X := by
  rw [Channel.comp_apply, Channel.tensor_apply, Channel.tensor_apply, Channel.tensor_apply]
  unfold Channel.applyPair Channel.comp
  dsimp only
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_prod_type]
  have hinner : ∀ i₁ : Fin Φ₁.count,
      ∑ j₁ : Fin Ψ₁.count, ∑ k₂ : Fin (Φ₂.count * Ψ₂.count),
        Matrix.kronecker (Φ₁.kraus i₁ * Ψ₁.kraus j₁)
          (Φ₂.kraus (finProdFinEquiv.symm k₂).1 * Ψ₂.kraus (finProdFinEquiv.symm k₂).2) * X *
        (Matrix.kronecker (Φ₁.kraus i₁ * Ψ₁.kraus j₁)
          (Φ₂.kraus (finProdFinEquiv.symm k₂).1 * Ψ₂.kraus (finProdFinEquiv.symm k₂).2))ᴴ =
      ∑ i₂ : Fin Φ₂.count,
        Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂) *
          (∑ j₁ : Fin Ψ₁.count, ∑ j₂ : Fin Ψ₂.count,
            Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂) * X *
              (Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂))ᴴ) *
        (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))ᴴ := by
    intro i₁
    have hsplit : ∀ j₁ : Fin Ψ₁.count,
        ∑ k₂ : Fin (Φ₂.count * Ψ₂.count),
          Matrix.kronecker (Φ₁.kraus i₁ * Ψ₁.kraus j₁)
            (Φ₂.kraus (finProdFinEquiv.symm k₂).1 * Ψ₂.kraus (finProdFinEquiv.symm k₂).2) * X *
          (Matrix.kronecker (Φ₁.kraus i₁ * Ψ₁.kraus j₁)
            (Φ₂.kraus (finProdFinEquiv.symm k₂).1 * Ψ₂.kraus (finProdFinEquiv.symm k₂).2))ᴴ =
        ∑ i₂ : Fin Φ₂.count, ∑ j₂ : Fin Ψ₂.count,
          Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂) *
            (Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂) * X *
              (Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂))ᴴ) *
          (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))ᴴ := by
      intro j₁
      rw [← Equiv.sum_comp finProdFinEquiv]
      simp only [Equiv.symm_apply_apply]
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun i₂ _ => Finset.sum_congr rfl fun j₂ _ => ?_
      have hK : Matrix.kronecker (Φ₁.kraus i₁ * Ψ₁.kraus j₁) (Φ₂.kraus i₂ * Ψ₂.kraus j₂) =
          Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂) *
            Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂) := by
        change Matrix.kroneckerMap (· * ·) _ _ =
          Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _
        rw [← Matrix.mul_kronecker_mul]
      rw [hK, Matrix.conjTranspose_mul]
      simp only [Matrix.mul_assoc]
    simp_rw [hsplit]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i₂ _ => ?_
    rw [Matrix.mul_sum, Matrix.sum_mul]
    refine Finset.sum_congr rfl fun j₁ _ => ?_
    rw [Matrix.mul_sum, Matrix.sum_mul]
  simp_rw [hinner]

lemma Channel.tensor_ofEquiv_apply {A₁ B₁ A₂ B₂ : Type}
    [DecidableEq A₁] [DecidableEq B₁] [DecidableEq A₂] [DecidableEq B₂]
    [Fintype A₁] [Fintype B₁] [Fintype A₂] [Fintype B₂]
    (e₁ : A₁ ≃ B₁) (e₂ : A₂ ≃ B₂) (X : Square (A₁ × A₂)) :
    ((Channel.ofEquiv e₁).tensor (Channel.ofEquiv e₂)).apply X =
      (Channel.ofEquiv (Equiv.prodCongr e₁ e₂)).apply X := by
  rw [Channel.tensor_apply, Channel.ofEquiv_apply]
  unfold Channel.applyPair Channel.ofEquiv Channel.ofIsometry
  change ∑ _ : Fin 1, ∑ _ : Fin 1,
      Matrix.kronecker (equivMatrix e₁) (equivMatrix e₂) * X *
        (Matrix.kronecker (equivMatrix e₁) (equivMatrix e₂))ᴴ = _
  simp only [Fin.sum_univ_one]
  have hM : Matrix.kronecker (equivMatrix e₁) (equivMatrix e₂) =
      equivMatrix (Equiv.prodCongr e₁ e₂) := by
    ext ⟨b₁, b₂⟩ ⟨a₁, a₂⟩
    simp only [equivMatrix, Matrix.kronecker, Matrix.kroneckerMap_apply,
      Equiv.prodCongr_apply, Prod.map_apply]
    by_cases h1 : b₁ = e₁ a₁ <;> by_cases h2 : b₂ = e₂ a₂ <;> simp [h1, h2]
  rw [hM, equivMatrix_conj_eq_submatrix]

lemma GenProtocol.toProtocol_apply {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R) (ρ : Square (L × R))
    (x y : Bits n) (X : Square (A × B)) :
    p.toProtocol.apply ρ x y X = p.apply ρ x y X := by
  unfold Protocol.apply GenProtocol.toProtocol GenProtocol.apply
  dsimp only
  set localInputs := (Matrix.kronecker X ρ).submatrix swapMiddle swapMiddle
  let eKA := equivBasis p.KA
  let eSA := equivBasis p.SA
  let eKB := equivBasis p.KB
  let eSB := equivBasis p.SB
  let eBefore := Equiv.prodCongr (Equiv.prodCongr eKA eSA) (Equiv.prodCongr eSB eKB)
  let eAfter := Equiv.prodCongr (Equiv.prodCongr eKA eSB) (Equiv.prodCongr eSA eKB)
  have hpre :
      ((Channel.ofEquiv (Equiv.prodCongr eKA eSA)).comp (p.firstAlice x)).applyPair
        ((Channel.ofEquiv (Equiv.prodCongr eSB eKB)).comp (p.firstBob y)) localInputs =
      ((p.firstAlice x).applyPair (p.firstBob y) localInputs).submatrix eBefore.symm eBefore.symm := by
    rw [← Channel.tensor_apply, Channel.tensor_comp_apply, Channel.comp_apply,
      Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply]
  rw [hpre]
  set Y := (p.firstAlice x).applyPair (p.firstBob y) localInputs
  have hmid : (Y.submatrix eBefore.symm eBefore.symm).submatrix swapMiddle swapMiddle =
      (Y.submatrix swapMiddle swapMiddle).submatrix eAfter.symm eAfter.symm := by
    ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
  rw [hmid]
  set Z := Y.submatrix swapMiddle swapMiddle
  rw [← Channel.tensor_apply, Channel.tensor_comp_apply, Channel.comp_apply,
    Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply]
  congr 1
  ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩
  simp [eAfter, eKA, eSA, eKB, eSB]

/-- Convert a `Protocol` to a `GenProtocol` with identical `.apply`. -/
def Protocol.toGenProtocol {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype AOut] [Fintype BOut]
    (p : Protocol n A B AOut BOut L R) : GenProtocol n A B AOut BOut L R where
  KA := Basis p.keepAlice
  SA := Basis p.sendAlice
  KB := Basis p.keepBob
  SB := Basis p.sendBob
  firstAlice := p.firstAlice
  firstBob := p.firstBob
  lastAlice := p.lastAlice
  lastBob := p.lastBob

lemma Protocol.toGenProtocol_apply {n : ℕ} {A B AOut BOut L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L] [Fintype R]
    (p : Protocol n A B AOut BOut L R) (ρ : Square (L × R))
    (x y : Bits n) (X : Square (A × B)) :
    p.toGenProtocol.apply ρ x y X = p.apply ρ x y X := rfl

end GenProtocolSection

/-! ### Section 6: Selected-Port Port-Based Teleportation (PBT) -/

section PortBasedTeleportation

/-- Equivalence splitting `Fin N → A` into port `i` and the remaining `N - 1` ports. -/
def restEquiv (A : Type) (N : ℕ) (i : Fin N) :
    (Fin N → A) ≃ A × ({j : Fin N // j ≠ i} → A) where
  toFun := fun f => (f i, fun j => f j.1)
  invFun := fun p j => if h : j = i then p.1 else p.2 ⟨j, h⟩
  left_inv := fun f => by
    funext j
    by_cases h : j = i
    · subst h; simp
    · simp [h]
  right_inv := fun ⟨a, g⟩ => by
    apply Prod.ext
    · simp
    · funext ⟨j, hj⟩; simp [hj]

@[simp]
lemma restEquiv_apply_fst {A : Type} {N : ℕ} {i : Fin N} (f : Fin N → A) :
    (restEquiv A N i f).1 = f i := rfl

@[simp]
lemma restEquiv_symm_apply_self {A : Type} {N : ℕ} {i : Fin N}
    (a : A) (g : {j : Fin N // j ≠ i} → A) :
    (restEquiv A N i).symm (a, g) i = a := by
  simp [restEquiv]

@[simp]
lemma restEquiv_symm_apply_ne {A : Type} {N : ℕ} {i j : Fin N} (h : j ≠ i)
    (a : A) (g : {k : Fin N // k ≠ i} → A) :
    (restEquiv A N i).symm (a, g) j = g ⟨j, h⟩ := by
  simp [restEquiv, h]

lemma card_ne_subtype {N : ℕ} (i : Fin N) :
    Fintype.card {j : Fin N // j ≠ i} = N - 1 := by
  have h1 := Fintype.card_subtype_compl (fun j : Fin N => j = i)
  have h2 : Fintype.card {j : Fin N // j = i} = 1 := Fintype.card_unique
  simpa [Fintype.card_fin, h2] using h1

/-- Alice's port-selection channel for a fixed port `i : Fin N`. -/
def selectPort (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) (i : Fin N) :
    Channel (Fin N → A) A :=
  (Channel.traceOutRightChan A ({j : Fin N // j ≠ i} → A)).comp
    (Channel.ofEquiv (restEquiv A N i))

lemma selectPort_apply {A : Type} [Fintype A] [DecidableEq A] (N : ℕ) (i : Fin N)
    (Z : Square (Fin N → A)) (a₁ a₂ : A) :
    (selectPort A N i).apply Z a₁ a₂ =
      ∑ g : {j : Fin N // j ≠ i} → A,
        Z ((restEquiv A N i).symm (a₁, g)) ((restEquiv A N i).symm (a₂, g)) := by
  rw [selectPort, Channel.comp_apply, Channel.traceOutRightChan_apply, Channel.ofEquiv_apply]
  rfl

/-- Alice's PBT decoder controlled by classical port index `i : Fin N`. -/
def pbtAliceChannel (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) :
    Channel (Fin N × (Fin N → A)) A :=
  Channel.classicalControl (selectPort A N)

/-- Orthogonal projection `P_i = |Φ⁺⟩⟨Φ⁺|_{X, B_i} ⊗ I_{B_{≠i}}` on `A × (Fin N → A)`. -/
def pbtProj (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) (i : Fin N) :
    Square (A × (Fin N → A)) :=
  Matrix.of fun u v =>
    if u.1 = u.2 i ∧ v.1 = v.2 i ∧ (∀ j : Fin N, j ≠ i → u.2 j = v.2 j)
    then ((Fintype.card A : ℂ)⁻¹) else 0

lemma pbtProj_isHermitian (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) (i : Fin N) :
    (pbtProj A N i).IsHermitian := by
  ext ⟨x₁, p₁⟩ ⟨x₂, p₂⟩
  simp only [Matrix.conjTranspose_apply, pbtProj, Matrix.of_apply]
  have hiff : (x₂ = p₂ i ∧ x₁ = p₁ i ∧ ∀ j : Fin N, j ≠ i → p₂ j = p₁ j) ↔
      (x₁ = p₁ i ∧ x₂ = p₂ i ∧ ∀ j : Fin N, j ≠ i → p₁ j = p₂ j) := by
    constructor <;> rintro ⟨h1, h2, h3⟩ <;> exact ⟨h2, h1, fun j hj => (h3 j hj).symm⟩
  by_cases h : x₁ = p₁ i ∧ x₂ = p₂ i ∧ ∀ j : Fin N, j ≠ i → p₁ j = p₂ j
  · have h' : x₂ = p₂ i ∧ x₁ = p₁ i ∧ ∀ j : Fin N, j ≠ i → p₂ j = p₁ j := hiff.mpr h
    rw [ite_eq_left_iff.mpr (fun hn => absurd h' hn), ite_eq_left_iff.mpr (fun hn => absurd h hn)]
    simp
  · have h' : ¬ (x₂ = p₂ i ∧ x₁ = p₁ i ∧ ∀ j : Fin N, j ≠ i → p₂ j = p₁ j) := fun hc => h (hiff.mp hc)
    rw [ite_eq_right_iff.mpr (fun hc => absurd hc h'), ite_eq_right_iff.mpr (fun hc => absurd hc h)]
    simp

lemma pbtProj_mul_self (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) (i : Fin N) :
    pbtProj A N i * pbtProj A N i = pbtProj A N i := by
  have hd : (Fintype.card A : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  ext ⟨x₁, p₁⟩ ⟨x₂, p₂⟩
  simp only [Matrix.mul_apply, pbtProj, Matrix.of_apply]
  by_cases h : x₁ = p₁ i ∧ x₂ = p₂ i ∧ ∀ j : Fin N, j ≠ i → p₁ j = p₂ j
  · rw [ite_eq_left_iff.mpr (fun hn => absurd h hn)]
    rcases h with ⟨hx₁, hx₂, hrest⟩
    rw [Fintype.sum_prod_type]
    have hinner : ∀ y : A,
        ∑ q : Fin N → A,
          (if x₁ = p₁ i ∧ y = q i ∧ ∀ j, j ≠ i → p₁ j = q j then (Fintype.card A : ℂ)⁻¹ else 0) *
          (if y = q i ∧ x₂ = p₂ i ∧ ∀ j, j ≠ i → q j = p₂ j then (Fintype.card A : ℂ)⁻¹ else 0) =
        (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ := by
      intro y
      let q0 : Fin N → A := (restEquiv A N i).symm (y, fun j => p₁ j.1)
      rw [Finset.sum_eq_single q0]
      · have hq0i : q0 i = y := restEquiv_symm_apply_self y _
        have hq0ne1 : ∀ j, j ≠ i → p₁ j = q0 j := fun j hj => by
          simp only [q0, restEquiv_symm_apply_ne hj]
        have hq0ne2 : ∀ j, j ≠ i → q0 j = p₂ j := fun j hj => by
          rw [← hq0ne1 j hj]; exact hrest j hj
        have hc1 : x₁ = p₁ i ∧ y = q0 i ∧ ∀ j, j ≠ i → p₁ j = q0 j := ⟨hx₁, hq0i.symm, hq0ne1⟩
        have hc2 : y = q0 i ∧ x₂ = p₂ i ∧ ∀ j, j ≠ i → q0 j = p₂ j := ⟨hq0i.symm, hx₂, hq0ne2⟩
        rw [ite_eq_left_iff.mpr (fun hn => absurd hc1 hn), ite_eq_left_iff.mpr (fun hn => absurd hc2 hn)]
      · intro q _ hqne
        by_cases hc : y = q i ∧ ∀ j, j ≠ i → p₁ j = q j
        · exfalso; apply hqne; funext j
          by_cases hj : j = i
          · subst hj; simp [q0, hc.1]
          · simp [q0, hj, hc.2 j hj]
        · have hfalse : ¬ (x₁ = p₁ i ∧ y = q i ∧ ∀ j, j ≠ i → p₁ j = q j) := fun h1 =>
            hc ⟨h1.2.1, h1.2.2⟩
          simp [hfalse]
      · intro hm; exact absurd (Finset.mem_univ _) hm
    simp_rw [hinner]
    simp [Finset.sum_const, nsmul_eq_mul, mul_inv_cancel_left₀ hd]
  · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h)]
    refine Finset.sum_eq_zero fun ⟨y, q⟩ _ => ?_
    by_cases h1 : x₁ = p₁ i ∧ y = q i ∧ ∀ j, j ≠ i → p₁ j = q j
    · have h2 : ¬ (y = q i ∧ x₂ = p₂ i ∧ ∀ j, j ≠ i → q j = p₂ j) := by
        intro hc; apply h
        exact ⟨h1.1, hc.2.1, fun j hj => (h1.2.2 j hj).trans (hc.2.2 j hj)⟩
      simp [h2]
    · simp [h1]

lemma pbtProj_posSemidef (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) (i : Fin N) :
    (pbtProj A N i).PosSemidef := by
  have h := Matrix.posSemidef_conjTranspose_mul_self (pbtProj A N i)
  rwa [(pbtProj_isHermitian A N i).eq, pbtProj_mul_self] at h

lemma pbtProj_trace (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN : 0 < N) (i : Fin N) :
    (pbtProj A N i).trace = (Fintype.card A : ℂ) ^ (N - 1) := by
  have hd : (Fintype.card A : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  simp only [Matrix.trace, Matrix.diag_apply, pbtProj, Matrix.of_apply]
  rw [Fintype.sum_prod_type_right]
  simp only [and_self, implies_true, and_true]
  have hinner : ∀ p : Fin N → A,
      ∑ x : A, (if x = p i then (Fintype.card A : ℂ)⁻¹ else 0) =
      (Fintype.card A : ℂ)⁻¹ := by
    intro p
    rw [Finset.sum_eq_single (p i)]
    · simp
    · intro x _ hx; simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [Finset.sum_congr rfl fun p _ => hinner p]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fun, Fintype.card_fin, nsmul_eq_mul,
    Nat.cast_pow]
  have hpow : (Fintype.card A : ℂ) ^ N = (Fintype.card A : ℂ) ^ (N - 1) * (Fintype.card A : ℂ) := by
    rw [← pow_succ, Nat.sub_add_cancel hN]
  rw [hpow, mul_assoc, mul_inv_cancel₀ hd, mul_one]

lemma pbtProj_mul_trace_ne (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (i j : Fin N) (hij : i ≠ j) :
    (pbtProj A N i * pbtProj A N j).trace * (Fintype.card A : ℂ) ^ 3 =
      (Fintype.card A : ℂ) ^ N := by
  have hN : 0 < N := Fin.pos i
  have hd : (Fintype.card A : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have htr : (pbtProj A N i * pbtProj A N j).trace =
      ∑ p : Fin N → A, if p i = p j then (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ else 0 := by
    simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, pbtProj, Matrix.of_apply]
    rw [Fintype.sum_prod_type_right]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single (p i)]
    · rw [Finset.sum_eq_single ((p i, p) : A × (Fin N → A))]
      · by_cases hp : p i = p j <;> simp [hp]
      · rintro ⟨y, q⟩ _ hne
        by_cases h1 : p i = p i ∧ y = q i ∧ ∀ k, k ≠ i → p k = q k
        · by_cases h2 : y = q j ∧ p i = p j ∧ ∀ k, k ≠ j → q k = p k
          · exfalso; apply hne
            have hqp : q = p := by
              funext k
              by_cases hki : k = i
              · rw [hki]; exact h2.2.2 i hij
              · exact (h1.2.2 k hki).symm
            subst hqp
            exact Prod.ext h1.2.1 rfl
          · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h2), mul_zero]
        · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h1), zero_mul]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro x _ hx
      refine Finset.sum_eq_zero fun _ _ => by simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [htr, ← Equiv.sum_comp (restEquiv A N i).symm, Fintype.sum_prod_type_right]
  have hinner : ∀ g : {k : Fin N // k ≠ i} → A,
      ∑ a : A, (if (restEquiv A N i).symm (a, g) i = (restEquiv A N i).symm (a, g) j
        then (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ else 0) =
      (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ := by
    intro g
    have hji : j ≠ i := hij.symm
    rw [Finset.sum_eq_single (g ⟨j, hji⟩)]
    · simp [hji]
    · intro a _ ha; simp [hji, ha]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [hinner]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fun, card_ne_subtype, nsmul_eq_mul,
    Nat.cast_pow]
  have hpow : (Fintype.card A : ℂ) ^ N = (Fintype.card A : ℂ) ^ (N - 1) * (Fintype.card A : ℂ) := by
    rw [← pow_succ, Nat.sub_add_cancel hN]
  rw [hpow]
  field_simp [hd]

/-- Sum of PBT projectors `S = ∑_i P_i`. -/
def pbtSum (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) : Square (A × (Fin N → A)) :=
  ∑ i : Fin N, pbtProj A N i

lemma pbtSum_posSemidef (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    (pbtSum A N).PosSemidef :=
  posSemidef_sum _ _ fun i _ => pbtProj_posSemidef A N i

/-- Spectral operators `S^{-1/2}`, `S^{1/2}`, `Π_ker`, `Π_supp` for `S = pbtSum A N`. -/
def pbtSInvHalf (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    Square (A × (Fin N → A)) :=
  let hH := (pbtSum_posSemidef A N).isHermitian
  let U := hH.eigenvectorUnitary.1
  U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then 0 else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹)) * Uᴴ

def pbtSHalf (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    Square (A × (Fin N → A)) :=
  let hH := (pbtSum_posSemidef A N).isHermitian
  let U := hH.eigenvectorUnitary.1
  U * Matrix.diagonal (fun k => (Real.sqrt (hH.eigenvalues k) : ℂ)) * Uᴴ

def pbtKerProj (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    Square (A × (Fin N → A)) :=
  let hH := (pbtSum_posSemidef A N).isHermitian
  let U := hH.eigenvectorUnitary.1
  U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then 1 else 0) * Uᴴ

lemma pbtSInvHalf_isHermitian (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    (pbtSInvHalf A N).IsHermitian := by
  unfold pbtSInvHalf
  set hH := (pbtSum_posSemidef A N).isHermitian
  set U := hH.eigenvectorUnitary.1
  set D := Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹))
  have hD : Dᴴ = D := by
    rw [Matrix.diagonal_conjTranspose]
    congr 1; ext k; by_cases h : hH.eigenvalues k = 0 <;> simp [h]
  change (U * D * Uᴴ)ᴴ = U * D * Uᴴ
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
    hD, Matrix.mul_assoc]

lemma pbtKerProj_isHermitian (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    (pbtKerProj A N).IsHermitian := by
  unfold pbtKerProj
  set hH := (pbtSum_posSemidef A N).isHermitian
  set U := hH.eigenvectorUnitary.1
  set D := Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0)
  have hD : Dᴴ = D := by
    rw [Matrix.diagonal_conjTranspose]
    congr 1; ext k; by_cases h : hH.eigenvalues k = 0 <;> simp [h]
  change (U * D * Uᴴ)ᴴ = U * D * Uᴴ
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
    hD, Matrix.mul_assoc]

lemma pbtKerProj_posSemidef (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    (pbtKerProj A N).PosSemidef := by
  unfold pbtKerProj
  have hD : (Matrix.diagonal (fun k =>
      if (pbtSum_posSemidef A N).isHermitian.eigenvalues k = 0 then (1 : ℂ) else 0)).PosSemidef := by
    rw [Matrix.posSemidef_diagonal_iff]
    intro k; by_cases h : (pbtSum_posSemidef A N).isHermitian.eigenvalues k = 0 <;> simp [h]
  exact hD.mul_mul_conjTranspose_same _

lemma pbtSInvHalf_mul_sum_mul_self_add_ker (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    pbtSInvHalf A N * pbtSum A N * pbtSInvHalf A N + pbtKerProj A N = 1 := by
  set hS := pbtSum_posSemidef A N
  set hH := hS.isHermitian
  set U := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hUUh : U * Uᴴ = 1 := (Matrix.mem_unitaryGroup_iff).mp hH.eigenvectorUnitary.2
  have hspec : pbtSum A N = U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  let Dinv := Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹))
  let Dlam := Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ))
  let Dker := Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0)
  have hprod : pbtSInvHalf A N * pbtSum A N * pbtSInvHalf A N = U * (Dinv * Dlam * Dinv) * Uᴴ := by
    have hstep : pbtSInvHalf A N * pbtSum A N * pbtSInvHalf A N =
        (U * Dinv * Uᴴ) * (U * Dlam * Uᴴ) * (U * Dinv * Uᴴ) := by
      calc
        pbtSInvHalf A N * pbtSum A N * pbtSInvHalf A N
          = (U * Dinv * Uᴴ) * pbtSum A N * (U * Dinv * Uᴴ) := rfl
        _ = (U * Dinv * Uᴴ) * (U * Dlam * Uᴴ) * (U * Dinv * Uᴴ) := by
              congr 1; congr 1
    rw [hstep]
    calc
      (U * Dinv * Uᴴ) * (U * Dlam * Uᴴ) * (U * Dinv * Uᴴ)
        = U * Dinv * (Uᴴ * U) * Dlam * (Uᴴ * U) * Dinv * Uᴴ := by simp only [Matrix.mul_assoc]
      _ = U * (Dinv * Dlam * Dinv) * Uᴴ := by rw [hUhU, Matrix.mul_one, Matrix.mul_one]; simp only [Matrix.mul_assoc]
  have hsumD : Dinv * Dlam * Dinv + Dker = 1 := by
    simp only [Dinv, Dlam, Dker, Matrix.diagonal_mul_diagonal]
    ext k₁ k₂
    simp only [Matrix.add_apply, Matrix.diagonal_apply, Matrix.one_apply]
    by_cases h12 : k₁ = k₂
    · subst h12
      simp only [↓reduceIte]
      by_cases hk : hH.eigenvalues k₁ = 0
      · simp [hk]
      · have hpos : 0 < hH.eigenvalues k₁ := lt_of_le_of_ne (hS.eigenvalues_nonneg k₁) (Ne.symm hk)
        have hsq : Real.sqrt (hH.eigenvalues k₁) ≠ 0 := (Real.sqrt_pos.mpr hpos).ne'
        have hsqc : (Real.sqrt (hH.eigenvalues k₁) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hsq
        simp only [hk, ↓reduceIte, add_zero]
        have hmul : (Real.sqrt (hH.eigenvalues k₁) : ℂ) * (Real.sqrt (hH.eigenvalues k₁) : ℂ) =
            (hH.eigenvalues k₁ : ℂ) := by
          rw [← Complex.ofReal_mul, Real.mul_self_sqrt hpos.le]
        rw [← hmul]; field_simp [hsqc]
    · simp [h12]
  rw [hprod]
  change U * (Dinv * Dlam * Dinv) * Uᴴ + U * Dker * Uᴴ = 1
  rw [← Matrix.add_mul, ← Matrix.mul_add, hsumD, Matrix.mul_one, hUUh]

lemma pbtSum_mul_SInvHalf (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) :
    pbtSum A N * pbtSInvHalf A N = pbtSHalf A N := by
  set hS := pbtSum_posSemidef A N
  set hH := hS.isHermitian
  set U := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hspec : pbtSum A N = U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  have hstep : pbtSum A N * pbtSInvHalf A N =
      (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ) *
        (U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹)) * Uᴴ) := by
    calc
      pbtSum A N * pbtSInvHalf A N
        = pbtSum A N * (U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹)) * Uᴴ) := rfl
      _ = _ := by congr 1
  rw [hstep]
  change _ = U * Matrix.diagonal (fun k => (Real.sqrt (hH.eigenvalues k) : ℂ)) * Uᴴ
  calc
    (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ) *
        (U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹)) * Uᴴ)
      = U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * (Uᴴ * U) *
          Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹)) * Uᴴ := by
        simp only [Matrix.mul_assoc]
    _ = U * (Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) *
          Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (0 : ℂ) else ((Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹))) * Uᴴ := by
        rw [hUhU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
    _ = U * Matrix.diagonal (fun k => (Real.sqrt (hH.eigenvalues k) : ℂ)) * Uᴴ := by
        rw [Matrix.diagonal_mul_diagonal]
        have hdiag : (fun k => (hH.eigenvalues k : ℂ) *
            if hH.eigenvalues k = 0 then (0 : ℂ) else (Real.sqrt (hH.eigenvalues k) : ℂ)⁻¹) =
            fun k => (Real.sqrt (hH.eigenvalues k) : ℂ) := by
          ext k
          by_cases hk : hH.eigenvalues k = 0
          · simp [hk]
          · have hpos : 0 < hH.eigenvalues k := lt_of_le_of_ne (hS.eigenvalues_nonneg k) (Ne.symm hk)
            have hsqc : (Real.sqrt (hH.eigenvalues k) : ℂ) ≠ 0 :=
              Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr hpos).ne'
            simp only [hk, ↓reduceIte]
            have hmul : (Real.sqrt (hH.eigenvalues k) : ℂ) * (Real.sqrt (hH.eigenvalues k) : ℂ) =
                (hH.eigenvalues k : ℂ) := by
              rw [← Complex.ofReal_mul, Real.mul_self_sqrt hpos.le]
            rw [← hmul]; field_simp [hsqc]
        rw [hdiag]

lemma pbtKerProj_mul_proj_eq_zero (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (i : Fin N) :
    pbtKerProj A N * pbtProj A N i = 0 := by
  set hS := pbtSum_posSemidef A N
  set hH := hS.isHermitian
  set U := hH.eigenvectorUnitary.1
  have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
  have hspec : pbtSum A N = U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ := by
    simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
      hH.spectral_theorem
  have hKS : pbtKerProj A N * pbtSum A N * (pbtKerProj A N)ᴴ = 0 := by
    rw [(pbtKerProj_isHermitian A N).eq]
    have hmul0 : pbtKerProj A N * pbtSum A N =
        (U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0) * Uᴴ) *
          (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ) := by
      calc
        pbtKerProj A N * pbtSum A N
          = (U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0) * Uᴴ) * pbtSum A N := rfl
        _ = _ := by congr 1
    have hmul : pbtKerProj A N * pbtSum A N = 0 := by
      rw [hmul0]
      calc
        _ = U * Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0) *
            (Uᴴ * U) * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ := by
              simp only [Matrix.mul_assoc]
        _ = U * (Matrix.diagonal (fun k => if hH.eigenvalues k = 0 then (1 : ℂ) else 0) *
            Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ))) * Uᴴ := by
              rw [hUhU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = U * 0 * Uᴴ := by
              rw [Matrix.diagonal_mul_diagonal]
              have hz : Matrix.diagonal (fun k =>
                  (if hH.eigenvalues k = 0 then (1 : ℂ) else 0) * (hH.eigenvalues k : ℂ)) = 0 := by
                ext k₁ k₂; by_cases h12 : k₁ = k₂
                · subst h12; by_cases hk : hH.eigenvalues k₁ = 0 <;> simp [hk]
                · simp [h12]
              rw [hz]
        _ = 0 := by simp
    rw [hmul, Matrix.zero_mul]
  have hsum_zero : ∑ j : Fin N, (pbtKerProj A N * pbtProj A N j * (pbtKerProj A N)ᴴ).trace = 0 := by
    rw [← Matrix.trace_sum, ← Matrix.sum_mul, ← Matrix.mul_sum]
    change (pbtKerProj A N * pbtSum A N * (pbtKerProj A N)ᴴ).trace = 0
    rw [hKS, Matrix.trace_zero]
  have hnn : ∀ j : Fin N, 0 ≤ ((pbtKerProj A N * pbtProj A N j * (pbtKerProj A N)ᴴ).trace).re := by
    intro j
    have hpsd := (pbtProj_posSemidef A N j).mul_mul_conjTranspose_same (pbtKerProj A N)
    exact (Complex.le_def.mp hpsd.trace_nonneg).1
  have hre0 : ((pbtKerProj A N * pbtProj A N i * (pbtKerProj A N)ᴴ).trace).re = 0 := by
    have hsumre : ∑ j : Fin N, ((pbtKerProj A N * pbtProj A N j * (pbtKerProj A N)ᴴ).trace).re = 0 := by
      have h := congrArg Complex.re hsum_zero
      rwa [Complex.re_sum, Complex.zero_re] at h
    exact (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hnn j)).mp hsumre i (Finset.mem_univ i)
  have htr0 : (pbtKerProj A N * pbtProj A N i * (pbtKerProj A N)ᴴ).trace = 0 := by
    have hpsd := (pbtProj_posSemidef A N i).mul_mul_conjTranspose_same (pbtKerProj A N)
    have him := (Complex.le_def.mp hpsd.trace_nonneg).2
    exact Complex.ext hre0 him.symm
  have hzero : pbtKerProj A N * pbtProj A N i * (pbtKerProj A N)ᴴ = 0 :=
    ((pbtProj_posSemidef A N i).mul_mul_conjTranspose_same (pbtKerProj A N)).trace_eq_zero_iff.mp htr0
  have hprod0 : (pbtKerProj A N * pbtProj A N i) * (pbtKerProj A N * pbtProj A N i)ᴴ = 0 := by
    rw [Matrix.conjTranspose_mul, (pbtProj_isHermitian A N i).eq]
    calc
      (pbtKerProj A N * pbtProj A N i) * (pbtProj A N i * (pbtKerProj A N)ᴴ)
        = pbtKerProj A N * (pbtProj A N i * pbtProj A N i) * (pbtKerProj A N)ᴴ := by
            simp only [Matrix.mul_assoc]
      _ = pbtKerProj A N * pbtProj A N i * (pbtKerProj A N)ᴴ := by rw [pbtProj_mul_self]
      _ = 0 := hzero
  ext u v
  have hdiag := congrFun (congrFun hprod0 u) u
  rw [Matrix.mul_apply, Matrix.zero_apply] at hdiag
  have hsqsum : ∑ w, ‖(pbtKerProj A N * pbtProj A N i) u w‖ ^ 2 = 0 := by
    have hre := congrArg Complex.re hdiag
    rw [Complex.re_sum, Complex.zero_re] at hre
    rw [← hre]
    refine Finset.sum_congr rfl fun w _ => ?_
    simp only [Matrix.conjTranspose_apply, Complex.star_def, Complex.mul_conj,
      Complex.ofReal_re, Complex.normSq_eq_norm_sq]
  have hv0 : ‖(pbtKerProj A N * pbtProj A N i) u v‖ ^ 2 = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg (fun w _ => sq_nonneg _)).mp hsqsum v (Finset.mem_univ v)
  have hnorm0 : ‖(pbtKerProj A N * pbtProj A N i) u v‖ = 0 := sq_eq_zero_iff.mp hv0
  exact norm_eq_zero.mp hnorm0

/-- Bob's Pretty-Good-Measurement POVM for Port-Based Teleportation. -/
def pbtBobPOVM (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) (_hN : 0 < N) :
    Fin N → Square (A × (Fin N → A)) :=
  fun i => pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N + ((N : ℂ)⁻¹) • pbtKerProj A N

lemma pbtBobPOVM_posSemidef (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN : 0 < N) (i : Fin N) :
    (pbtBobPOVM A N hN i).PosSemidef := by
  unfold pbtBobPOVM
  have h1 : (pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N).PosSemidef := by
    have h := (pbtProj_posSemidef A N i).mul_mul_conjTranspose_same (pbtSInvHalf A N)
    rwa [(pbtSInvHalf_isHermitian A N).eq] at h
  have h2 : (((N : ℂ)⁻¹) • pbtKerProj A N).PosSemidef :=
    (pbtKerProj_posSemidef A N).smul (by
      have hpos : (0 : ℝ) ≤ (N : ℝ)⁻¹ := inv_nonneg.mpr (Nat.cast_nonneg N)
      simpa using Complex.zero_le_real.mpr hpos)
  exact h1.add h2

lemma pbtBobPOVM_sum (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN : 0 < N) :
    ∑ i : Fin N, pbtBobPOVM A N hN i = 1 := by
  have hNc : (N : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  unfold pbtBobPOVM
  rw [Finset.sum_add_distrib, ← Matrix.sum_mul, ← Matrix.mul_sum]
  have hker : ∑ _i : Fin N, ((N : ℂ)⁻¹) • pbtKerProj A N = pbtKerProj A N := by
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin]
    ext u v
    simp only [Matrix.smul_apply, nsmul_eq_mul, smul_eq_mul]
    rw [← mul_assoc, mul_inv_cancel₀ hNc, one_mul]
  rw [hker]
  exact pbtSInvHalf_mul_sum_mul_self_add_ker A N

/-- Bob's PBT POVM measurement channel. -/
def pbtBobChannel (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) (hN : 0 < N) :
    Channel (A × (Fin N → A)) (Fin N) :=
  Channel.ofPOVM (pbtBobPOVM A N hN) (pbtBobPOVM_posSemidef A N hN) (pbtBobPOVM_sum A N hN)

/-- Reindexing equivalence routing `X` and `P_B` to Bob, `P_A` to Alice. -/
def pbtReindex (A : Type) (N : ℕ) :
    A × ((Fin N → A) × (Fin N → A)) ≃ (A × (Fin N → A)) × (Fin N → A) where
  toFun := fun p => ((p.1, p.2.2), p.2.1)
  invFun := fun q => (q.1.1, (q.2, q.1.2))
  left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨⟨_, _⟩, _⟩ => rfl

/-- The effective selected-port Port-Based Teleportation channel `A → A`. -/
def pbtChannel (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] (N : ℕ) (hN : 0 < N) :
    Channel A A :=
  (pbtAliceChannel A N).comp <|
    ((pbtBobChannel A N hN).tensor (Channel.id (Fin N → A))).comp <|
      (Channel.ofEquiv (pbtReindex A N)).comp <|
        Channel.prepareState A (maxEntState (Fin N → A)) (isState_maxEntState (Fin N → A))

lemma apply_ofPOVM_tensor_id {U R : Type} {k : ℕ}
    [DecidableEq U] [DecidableEq R] [Fintype U] [Fintype R]
    (E : Fin k → Square U) (hE_psd : ∀ i, (E i).PosSemidef) (hE_sum : ∑ i, E i = 1)
    (Z : Square (U × R)) (i₁ i₂ : Fin k) (r₁ r₂ : R) :
    ((Channel.ofPOVM E hE_psd hE_sum).tensor (Channel.id R)).apply Z (i₁, r₁) (i₂, r₂) =
      if i₁ = i₂ then (E i₁ * Matrix.of fun u₁ u₂ => Z (u₁, r₁) (u₂, r₂)).trace else 0 := by
  rw [← amplify_channel_eq_tensor]
  let M : Square U := Matrix.of fun u₁ u₂ => Z (u₁, r₁) (u₂, r₂)
  change (Channel.ofPOVM E hE_psd hE_sum).apply M i₁ i₂ = _
  exact Channel.ofPOVM_apply E hE_psd hE_sum M i₁ i₂

lemma pbtChannel_apply_entry (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN : 0 < N) (X : Square A) (a₁ a₂ : A) :
    (pbtChannel A N hN).apply X a₁ a₂ =
      ((Fintype.card A : ℂ) ^ N)⁻¹ *
        ∑ i : Fin N, ∑ g : {j : Fin N // j ≠ i} → A,
          ∑ x₁ : A, ∑ x₂ : A,
            pbtBobPOVM A N hN i (x₁, (restEquiv A N i).symm (a₂, g))
              (x₂, (restEquiv A N i).symm (a₁, g)) * X x₂ x₁ := by
  unfold pbtChannel pbtAliceChannel pbtBobChannel
  rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply,
    Channel.prepareState_apply, Channel.ofEquiv_apply, Channel.classicalControl_apply]
  simp only [Matrix.sum_apply, selectPort_apply, Matrix.of_apply]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun g _ => ?_
  set p₁ := (restEquiv A N i).symm (a₁, g)
  set p₂ := (restEquiv A N i).symm (a₂, g)
  rw [apply_ofPOVM_tensor_id]
  simp only [↓reduceIte, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.of_apply,
    Matrix.submatrix_apply, pbtReindex, Equiv.coe_fn_symm_mk, Matrix.kronecker,
    Matrix.kroneckerMap_apply, maxEntState]
  rw [Fintype.sum_prod_type_right]
  rw [Finset.sum_eq_single p₂]
  · simp only [Fintype.sum_prod_type_right, and_true]
    have hinner : ∀ x₁ : A,
        ∑ pB₂ : Fin N → A, ∑ x₂ : A,
          pbtBobPOVM A N hN i (x₁, p₂) (x₂, pB₂) *
            (X x₂ x₁ * (if p₁ = pB₂ then ((Fintype.card (Fin N → A) : ℂ)⁻¹) else 0)) =
        ((Fintype.card A : ℂ) ^ N)⁻¹ *
          ∑ x₂ : A, pbtBobPOVM A N hN i (x₁, p₂) (x₂, p₁) * X x₂ x₁ := by
      intro x₁
      rw [Finset.sum_eq_single p₁]
      · simp only [↓reduceIte, Fintype.card_fun, Fintype.card_fin, Nat.cast_pow,
          Finset.mul_sum]
        refine Finset.sum_congr rfl fun x₂ _ => by ring
      · intro pB₂ _ hne
        refine Finset.sum_eq_zero fun x₂ _ => ?_
        rw [ite_eq_right_iff.mpr (fun hc => absurd hc.symm hne), mul_zero, mul_zero]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [Finset.sum_congr rfl fun x₁ _ => hinner x₁, ← Finset.mul_sum]
  · intro pB₁ _ hne
    refine Finset.sum_eq_zero fun x₁ _ => Finset.sum_eq_zero fun ⟨x₂, pB₂⟩ _ => ?_
    simp [Ne.symm hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma entanglementFidelity_eq_sum_units {A : Type} [Fintype A] [DecidableEq A] (Φ : Channel A A) :
    entanglementFidelity Φ =
      (((Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹) *
        ∑ a₁ : A, ∑ a₂ : A,
          Φ.apply (Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0) a₁ a₂).re := by
  unfold entanglementFidelity
  congr 1
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, maxEntState, Matrix.of_apply,
    amplify]
  rw [Fintype.sum_prod_type]
  have h1 : ∀ a₂ : A,
      ∑ b₂ : A, ∑ p : A × A,
        (if a₂ = b₂ ∧ p.1 = p.2 then ((Fintype.card A : ℂ)⁻¹) else 0) *
          Φ.apply (fun x y => if x = p.2 ∧ y = b₂ then ((Fintype.card A : ℂ)⁻¹) else 0) p.1 a₂ =
      ((Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹) *
        ∑ a₁ : A, Φ.apply (Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0) a₁ a₂ := by
    intro a₂
    rw [Finset.sum_eq_single a₂]
    · rw [Fintype.sum_prod_type]
      have h2 : ∀ a₁ : A,
          ∑ b₁ : A,
            (if a₂ = a₂ ∧ a₁ = b₁ then ((Fintype.card A : ℂ)⁻¹) else 0) *
              Φ.apply (fun x y => if x = b₁ ∧ y = a₂ then ((Fintype.card A : ℂ)⁻¹) else 0) a₁ a₂ =
          ((Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹) *
            Φ.apply (Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0) a₁ a₂ := by
        intro a₁
        rw [Finset.sum_eq_single a₁]
        · simp only [and_self, ↓reduceIte]
          have hsm : (fun x y => if x = a₁ ∧ y = a₂ then ((Fintype.card A : ℂ)⁻¹) else 0) =
              ((Fintype.card A : ℂ)⁻¹) •
                Matrix.of (fun x y => if x = a₁ ∧ y = a₂ then (1 : ℂ) else 0) := by
            ext x y; by_cases h : x = a₁ ∧ y = a₂ <;> simp [h]
          rw [hsm, channel_apply_smul, Matrix.smul_apply, smul_eq_mul]
          ring
        · intro b₁ _ hne
          rw [ite_eq_right_iff.mpr (fun hc => absurd hc.2.symm hne), zero_mul]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [Finset.sum_congr rfl fun a₁ _ => h2 a₁, ← Finset.mul_sum]
    · intro b₂ _ hne
      refine Finset.sum_eq_zero fun p _ => ?_
      rw [ite_eq_right_iff.mpr (fun hc => absurd hc.1.symm hne), zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [h1]
  rw [← Finset.mul_sum, Finset.sum_comm]

lemma trace_mul_pbtProj (A : Type) [Fintype A] [DecidableEq A] (N : ℕ) (i : Fin N)
    (M : Square (A × (Fin N → A))) :
    (M * pbtProj A N i).trace =
      (Fintype.card A : ℂ)⁻¹ *
        ∑ a₁ : A, ∑ a₂ : A, ∑ g : {j : Fin N // j ≠ i} → A,
          M (a₂, (restEquiv A N i).symm (a₂, g)) (a₁, (restEquiv A N i).symm (a₁, g)) := by
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, pbtProj, Matrix.of_apply]
  rw [Fintype.sum_prod_type_right]
  rw [← Equiv.sum_comp (restEquiv A N i).symm, Fintype.sum_prod_type]
  have h1 : ∀ a₂ : A,
      ∑ g : {j : Fin N // j ≠ i} → A, ∑ x : A, ∑ v : A × (Fin N → A),
        M (x, (restEquiv A N i).symm (a₂, g)) v *
          (if v.1 = v.2 i ∧ x = (restEquiv A N i).symm (a₂, g) i ∧
              ∀ j, j ≠ i → v.2 j = (restEquiv A N i).symm (a₂, g) j
            then (Fintype.card A : ℂ)⁻¹ else 0) =
      (Fintype.card A : ℂ)⁻¹ *
        ∑ g : {j : Fin N // j ≠ i} → A, ∑ a₁ : A,
          M (a₂, (restEquiv A N i).symm (a₂, g)) (a₁, (restEquiv A N i).symm (a₁, g)) := by
    intro a₂
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun g _ => ?_
    rw [Finset.sum_eq_single a₂]
    · rw [Fintype.sum_prod_type_right, ← Equiv.sum_comp (restEquiv A N i).symm,
        Fintype.sum_prod_type]
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun a₁ _ => ?_
      rw [Finset.sum_eq_single g]
      · rw [Finset.sum_eq_single a₁]
        · have hrest : ∀ j : Fin N, j ≠ i →
              (restEquiv A N i).symm (a₁, g) j = (restEquiv A N i).symm (a₂, g) j :=
            fun j hj => by simp [hj]
          simp [mul_comm]
          intro j hj hne; exact absurd (hrest j hj) hne
        · intro y _ hy; simp [hy]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro g' _ hg'
        refine Finset.sum_eq_zero fun y _ => ?_
        have hne : ¬ (∀ j, j ≠ i → (restEquiv A N i).symm (a₁, g') j = (restEquiv A N i).symm (a₂, g) j) := by
          intro hall; apply hg'; funext ⟨j, hj⟩
          have := hall j hj
          simpa [hj] using this
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro x _ hx
      refine Finset.sum_eq_zero fun v _ => by simp [hx]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [h1]
  rw [← Finset.mul_sum]
  congr 1
  calc
    ∑ a₂ : A, ∑ g : {j : Fin N // j ≠ i} → A, ∑ a₁ : A,
        M (a₂, (restEquiv A N i).symm (a₂, g)) (a₁, (restEquiv A N i).symm (a₁, g))
      = ∑ a₂ : A, ∑ a₁ : A, ∑ g : {j : Fin N // j ≠ i} → A,
          M (a₂, (restEquiv A N i).symm (a₂, g)) (a₁, (restEquiv A N i).symm (a₁, g)) :=
        Finset.sum_congr rfl fun a₂ _ => Finset.sum_comm
    _ = ∑ a₁ : A, ∑ a₂ : A, ∑ g : {j : Fin N // j ≠ i} → A,
          M (a₂, (restEquiv A N i).symm (a₂, g)) (a₁, (restEquiv A N i).symm (a₁, g)) :=
        Finset.sum_comm

lemma pbt_entanglementFidelity_eq (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN : 0 < N) :
    entanglementFidelity (pbtChannel A N hN) =
      ((Fintype.card A : ℝ) ^ (N + 1))⁻¹ *
        ∑ i : Fin N, ((pbtBobPOVM A N hN i * pbtProj A N i).trace).re := by
  rw [entanglementFidelity_eq_sum_units]
  have hsum :
      ((Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹) *
        ∑ a₁ : A, ∑ a₂ : A,
          (pbtChannel A N hN).apply (Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0) a₁ a₂ =
      ((Fintype.card A : ℂ) ^ (N + 1))⁻¹ *
        ∑ i : Fin N, (pbtBobPOVM A N hN i * pbtProj A N i).trace := by
    have hunit : ∀ a₁ a₂ : A,
        (pbtChannel A N hN).apply (Matrix.of fun x y => if x = a₁ ∧ y = a₂ then 1 else 0) a₁ a₂ =
        ((Fintype.card A : ℂ) ^ N)⁻¹ *
          ∑ i : Fin N, ∑ g : {j : Fin N // j ≠ i} → A,
            pbtBobPOVM A N hN i (a₂, (restEquiv A N i).symm (a₂, g))
              (a₁, (restEquiv A N i).symm (a₁, g)) := by
      intro a₁ a₂
      rw [pbtChannel_apply_entry]
      congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun g _ => ?_
      rw [Finset.sum_eq_single a₂]
      · rw [Finset.sum_eq_single a₁]
        · simp
        · intro x₂ _ hx₂; simp [hx₂]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro x₁ _ hx₁
        refine Finset.sum_eq_zero fun x₂ _ => by simp [hx₁]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hunit, ← Finset.mul_sum, trace_mul_pbtProj]
    rw [← Finset.mul_sum]
    have hpow : ((Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹) * ((Fintype.card A : ℂ) ^ N)⁻¹ =
        ((Fintype.card A : ℂ) ^ (N + 1))⁻¹ * (Fintype.card A : ℂ)⁻¹ := by
      rw [pow_succ, mul_inv]; ring
    rw [← mul_assoc, hpow, mul_assoc]
    congr 1
    congr 1
    -- Swap sums: ∑ a₁, ∑ a₂, ∑ i, ∑ g  =  ∑ i, ∑ a₁, ∑ a₂, ∑ g
    calc
      ∑ a₁ : A, ∑ a₂ : A, ∑ i : Fin N, ∑ g : {j : Fin N // j ≠ i} → A,
          pbtBobPOVM A N hN i (a₂, (restEquiv A N i).symm (a₂, g))
            (a₁, (restEquiv A N i).symm (a₁, g))
        = ∑ a₁ : A, ∑ i : Fin N, ∑ a₂ : A, ∑ g : {j : Fin N // j ≠ i} → A,
            pbtBobPOVM A N hN i (a₂, (restEquiv A N i).symm (a₂, g))
              (a₁, (restEquiv A N i).symm (a₁, g)) :=
          Finset.sum_congr rfl fun a₁ _ => Finset.sum_comm
      _ = ∑ i : Fin N, ∑ a₁ : A, ∑ a₂ : A, ∑ g : {j : Fin N // j ≠ i} → A,
            pbtBobPOVM A N hN i (a₂, (restEquiv A N i).symm (a₂, g))
              (a₁, (restEquiv A N i).symm (a₁, g)) := Finset.sum_comm
  rw [hsum]
  have hcast : ((Fintype.card A : ℂ) ^ (N + 1))⁻¹ = ((((Fintype.card A : ℝ) ^ (N + 1))⁻¹ : ℝ) : ℂ) := by
    push_cast; rfl
  rw [hcast, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, Complex.re_sum]

/-- Elementary Frobenius Cauchy-Schwarz for Hermitian matrices: `(Re Tr(P A))² ≤ Tr(P²) Tr(A²)`. -/
lemma re_trace_mul_sq_le_frobenius {U : Type} [Fintype U] [DecidableEq U]
    {P A : Square U} (hP : P.IsHermitian) (hA : A.IsHermitian) :
    (((P * A).trace).re) ^ 2 ≤ ((P * P).trace).re * ((A * A).trace).re := by
  have htr : ((P * A).trace).re = ∑ u : U, ∑ v : U, (star (P v u) * A v u).re := by
    conv_lhs => rw [← hP.eq]
    simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Complex.re_sum]
  have habs : |((P * A).trace).re| ≤ ∑ p : U × U, ‖P p.2 p.1‖ * ‖A p.2 p.1‖ := by
    rw [htr, Fintype.sum_prod_type]
    calc
      |∑ u : U, ∑ v : U, (star (P v u) * A v u).re|
        ≤ ∑ u : U, |∑ v : U, (star (P v u) * A v u).re| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ u : U, ∑ v : U, |(star (P v u) * A v u).re| :=
          Finset.sum_le_sum fun u _ => Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ u : U, ∑ v : U, ‖P v u‖ * ‖A v u‖ := by
          refine Finset.sum_le_sum fun u _ => Finset.sum_le_sum fun v _ => ?_
          calc
            |(star (P v u) * A v u).re| ≤ ‖star (P v u) * A v u‖ := Complex.abs_re_le_norm _
            _ = ‖P v u‖ * ‖A v u‖ := by simp
  have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (U × U))
    (fun p => ‖P p.2 p.1‖) (fun p => ‖A p.2 p.1‖)
  have hP2 : ∑ p : U × U, ‖P p.2 p.1‖ ^ 2 = ((P * P).trace).re := by
    conv_rhs => rw [show P * P = Pᴴ * P by rw [hP.eq]]
    rw [Fintype.sum_prod_type]
    simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Complex.re_sum]
    refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => ?_
    have hmul : (starRingEnd ℂ) (P v u) * P v u = (Complex.normSq (P v u) : ℂ) := by
      rw [mul_comm]; exact Complex.mul_conj (P v u)
    rw [Complex.star_def, hmul, Complex.ofReal_re, Complex.normSq_eq_norm_sq]
  have hA2 : ∑ p : U × U, ‖A p.2 p.1‖ ^ 2 = ((A * A).trace).re := by
    conv_rhs => rw [show A * A = Aᴴ * A by rw [hA.eq]]
    rw [Fintype.sum_prod_type]
    simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
      Complex.re_sum]
    refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => ?_
    have hmul : (starRingEnd ℂ) (A v u) * A v u = (Complex.normSq (A v u) : ℂ) := by
      rw [mul_comm]; exact Complex.mul_conj (A v u)
    rw [Complex.star_def, hmul, Complex.ofReal_re, Complex.normSq_eq_norm_sq]
  rw [hP2, hA2] at hcs
  have hsq : (((P * A).trace).re) ^ 2 ≤ (∑ p : U × U, ‖P p.2 p.1‖ * ‖A p.2 p.1‖) ^ 2 := by
    rw [← sq_abs]
    exact pow_le_pow_left₀ (abs_nonneg _) habs 2
  exact hsq.trans hcs

/-- Elementary quadratic lower bound on `√x` around `μ > 0`:
`√x ≥ √μ + (x - μ) / (2√μ) - (x - μ)² / (2 (√μ)³)` for all `x ≥ 0`. -/
lemma sqrt_ge_quadratic {x μ : ℝ} (hx : 0 ≤ x) (hμ : 0 < μ) :
    Real.sqrt μ + (x - μ) / (2 * Real.sqrt μ) - (x - μ) ^ 2 / (2 * (Real.sqrt μ) ^ 3) ≤
      Real.sqrt x := by
  set s := Real.sqrt x
  set m := Real.sqrt μ
  have hs : 0 ≤ s := Real.sqrt_nonneg x
  have hm : 0 < m := Real.sqrt_pos.mpr hμ
  have hs2 : s ^ 2 = x := Real.sq_sqrt hx
  have hm2 : m ^ 2 = μ := Real.sq_sqrt hμ.le
  have hden : 0 < 2 * m ^ 3 := by positivity
  rw [← sub_nonneg]
  have hid :
      s - (m + (x - μ) / (2 * m) - (x - μ) ^ 2 / (2 * m ^ 3)) =
        (s - m) ^ 2 * s * (s + 2 * m) / (2 * m ^ 3) := by
    rw [← hs2, ← hm2]
    field_simp [hm.ne']
    ring
  rw [hid]
  positivity

/-- Core PBT entanglement fidelity lower bound: `F(pbtChannel A N) ≥ 1 - d² / N` for `N ≥ d²`. -/
theorem pbt_entanglementFidelity_ge (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (N : ℕ) (hN_ge : (Fintype.card A) ^ 2 ≤ N) :
    1 - ((Fintype.card A : ℝ) ^ 2) / (N : ℝ) ≤
      entanglementFidelity (pbtChannel A N (lt_of_lt_of_le (by positivity) hN_ge)) := by
  have hN : 0 < N := lt_of_lt_of_le (by positivity) hN_ge
  set d := Fintype.card A
  have hdpos : (0 : ℝ) < d := Nat.cast_pos.mpr Fintype.card_pos
  have hNpos : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  rw [pbt_entanglementFidelity_eq A N hN]
  -- Define A_i = P_i S^{-1/2} P_i
  let Ai : Fin N → Square (A × (Fin N → A)) := fun i =>
    pbtProj A N i * pbtSInvHalf A N * pbtProj A N i
  have hAi_herm : ∀ i, (Ai i).IsHermitian := by
    intro i
    change (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i)ᴴ = _
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
      (pbtProj_isHermitian A N i).eq, (pbtSInvHalf_isHermitian A N).eq, ← Matrix.mul_assoc]
  have htr_term : ∀ i : Fin N,
      (pbtBobPOVM A N hN i * pbtProj A N i).trace = (Ai i * Ai i).trace := by
    intro i
    unfold pbtBobPOVM
    rw [Matrix.add_mul, Matrix.smul_mul, pbtKerProj_mul_proj_eq_zero, smul_zero, add_zero]
    calc
      (pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N * pbtProj A N i).trace
        = (pbtProj A N i * (pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N)).trace :=
            Matrix.trace_mul_comm _ _
      _ = ((pbtProj A N i * pbtProj A N i) * pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N).trace := by
            rw [pbtProj_mul_self]; simp only [Matrix.mul_assoc]
      _ = (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N * pbtProj A N i).trace := by
            have := Matrix.trace_mul_comm (pbtProj A N i)
              (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N)
            simpa only [Matrix.mul_assoc] using this
      _ = (Ai i * Ai i).trace := by
            simp only [Ai]
            have hmid : pbtProj A N i * pbtSInvHalf A N * pbtProj A N i *
                (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i) =
                pbtProj A N i * pbtSInvHalf A N * pbtProj A N i * pbtSInvHalf A N * pbtProj A N i := by
              calc
                pbtProj A N i * pbtSInvHalf A N * pbtProj A N i *
                    (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i)
                  = pbtProj A N i * pbtSInvHalf A N * (pbtProj A N i * pbtProj A N i) *
                      pbtSInvHalf A N * pbtProj A N i := by simp only [Matrix.mul_assoc]
                _ = _ := by rw [pbtProj_mul_self]
            rw [hmid]
  simp_rw [htr_term]
  -- Bound each ((Ai i).trace.re)^2 ≤ d^(N-1) * ((Ai i * Ai i).trace).re
  have hAi_cs : ∀ i : Fin N,
      (((Ai i).trace).re) ^ 2 ≤ (d : ℝ) ^ (N - 1) * ((Ai i * Ai i).trace).re := by
    intro i
    have hPA : pbtProj A N i * Ai i = Ai i := by
      calc
        pbtProj A N i * Ai i
          = (pbtProj A N i * pbtProj A N i) * pbtSInvHalf A N * pbtProj A N i := by
              simp only [Ai, Matrix.mul_assoc]
        _ = Ai i := by rw [pbtProj_mul_self]
    have hle := re_trace_mul_sq_le_frobenius (pbtProj_isHermitian A N i) (hAi_herm i)
    rw [hPA, pbtProj_mul_self, pbtProj_trace A N hN i] at hle
    have hcast : ((d : ℂ) ^ (N - 1)).re = (d : ℝ) ^ (N - 1) := by
      rw [show (d : ℂ) ^ (N - 1) = (((d : ℝ) ^ (N - 1) : ℝ) : ℂ) by push_cast; rfl,
        Complex.ofReal_re]
    simpa [d, hcast] using hle
  -- Sum of traces of Ai equals Tr(S^{1/2}) = ∑ k, √(λ_k)
  set hS := pbtSum_posSemidef A N
  set hH := hS.isHermitian
  have hsum_Ai : ∑ i : Fin N, ((Ai i).trace).re = ∑ k, Real.sqrt (hH.eigenvalues k) := by
    have h1 : ∀ i : Fin N, (Ai i).trace = (pbtProj A N i * pbtSInvHalf A N).trace := by
      intro i
      change (pbtProj A N i * pbtSInvHalf A N * pbtProj A N i).trace = _
      rw [Matrix.trace_mul_cycle, pbtProj_mul_self]
    have h2 : ∑ i : Fin N, (Ai i).trace = (pbtSHalf A N).trace := by
      simp_rw [h1]
      rw [← Matrix.trace_sum, ← Matrix.sum_mul]
      change (pbtSum A N * pbtSInvHalf A N).trace = _
      rw [pbtSum_mul_SInvHalf]
    have h3 : (pbtSHalf A N).trace = ∑ k, (Real.sqrt (hH.eigenvalues k) : ℂ) := by
      unfold pbtSHalf
      set U := hH.eigenvectorUnitary.1
      have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
      rw [Matrix.trace_mul_cycle, hUhU, Matrix.one_mul, Matrix.trace_diagonal]
    have hre := congrArg Complex.re (h2.trans h3)
    simp only [Complex.re_sum, Complex.ofReal_re] at hre
    exact hre
  -- Cauchy-Schwarz over i : Fin N
  have hsum_sq_le :
      (∑ k, Real.sqrt (hH.eigenvalues k)) ^ 2 ≤
        (N : ℝ) * (d : ℝ) ^ (N - 1) * ∑ i : Fin N, ((Ai i * Ai i).trace).re := by
    rw [← hsum_Ai]
    have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Fin N))
      (fun _ => (1 : ℝ)) (fun i => ((Ai i).trace).re)
    simp only [one_mul, one_pow, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul, mul_one] at hcs
    calc
      (∑ i : Fin N, ((Ai i).trace).re) ^ 2
        ≤ (N : ℝ) * ∑ i : Fin N, (((Ai i).trace).re) ^ 2 := hcs
      _ ≤ (N : ℝ) * ∑ i : Fin N, ((d : ℝ) ^ (N - 1) * ((Ai i * Ai i).trace).re) :=
          mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun i _ => hAi_cs i) hNpos.le
      _ = (N : ℝ) * (d : ℝ) ^ (N - 1) * ∑ i : Fin N, ((Ai i * Ai i).trace).re := by
          rw [← Finset.mul_sum, mul_assoc]
  -- Eigenvalue moments of S = pbtSum A N
  set D : ℝ := (d : ℝ) ^ (N + 1)
  have hcardD : (Fintype.card (A × (Fin N → A)) : ℝ) = D := by
    simp [D, d, Fintype.card_prod, Fintype.card_fun, Fintype.card_fin, pow_succ, mul_comm]
  set μ : ℝ := (N : ℝ) / (d : ℝ) ^ 2
  have hμpos : 0 < μ := by positivity
  have hμ_ge_one : 1 ≤ μ := by
    rw [show μ = (N : ℝ) / (d : ℝ) ^ 2 from rfl, one_le_div (by positivity)]
    exact_mod_cast hN_ge
  have hsum_lam : ∑ k, hH.eigenvalues k = D * μ := by
    have htr1 : (pbtSum A N).trace = ∑ k, (hH.eigenvalues k : ℂ) := hH.trace_eq_sum_eigenvalues
    have htr2 : (pbtSum A N).trace = (N : ℂ) * (d : ℂ) ^ (N - 1) := by
      unfold pbtSum
      rw [Matrix.trace_sum]
      simp_rw [pbtProj_trace A N hN]
      simp [d, Finset.sum_const, nsmul_eq_mul]
    have hre := congrArg Complex.re (htr1.symm.trans htr2)
    have hrc : ((N : ℂ) * (d : ℂ) ^ (N - 1)).re = (N : ℝ) * (d : ℝ) ^ (N - 1) := by
      rw [show (N : ℂ) * (d : ℂ) ^ (N - 1) = (((N : ℝ) * (d : ℝ) ^ (N - 1) : ℝ) : ℂ) by
        push_cast; rfl, Complex.ofReal_re]
    simp only [Complex.re_sum, Complex.ofReal_re, hrc] at hre
    rw [hre]
    have hpow : (d : ℝ) ^ (N + 1) = (d : ℝ) ^ (N - 1) * (d : ℝ) ^ 2 := by
      rw [← pow_add]; congr 1; omega
    simp only [D, μ, hpow]
    field_simp [hdpos.ne']
  have hsum_lam_sq : ∑ k, (hH.eigenvalues k) ^ 2 =
      D * (μ ^ 2 + μ * (1 - ((d : ℝ) ^ 2)⁻¹)) := by
    have htr_spec : (pbtSum A N * pbtSum A N).trace =
        ∑ k, ((hH.eigenvalues k : ℂ) * (hH.eigenvalues k : ℂ)) := by
      set U := hH.eigenvectorUnitary.1
      have hUhU : Uᴴ * U = 1 := (Matrix.mem_unitaryGroup_iff').mp hH.eigenvectorUnitary.2
      have hspec : pbtSum A N = U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ := by
        simpa [U, Unitary.conjStarAlgAut_apply, Function.comp_def, Matrix.star_eq_conjTranspose] using
          hH.spectral_theorem
      conv_lhs => rw [hspec]
      calc
        (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ *
            (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ)).trace
          = (U * Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * (Uᴴ * U) *
              Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) * Uᴴ).trace := by
              simp only [Matrix.mul_assoc]
        _ = (U * (Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) *
              Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ))) * Uᴴ).trace := by
              rw [hUhU, Matrix.mul_one]; simp only [Matrix.mul_assoc]
        _ = (Uᴴ * U * (Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)) *
              Matrix.diagonal (fun k => (hH.eigenvalues k : ℂ)))).trace := Matrix.trace_mul_cycle _ _ _
        _ = _ := by rw [hUhU, Matrix.one_mul, Matrix.diagonal_mul_diagonal, Matrix.trace_diagonal]
    have htr_expand : (pbtSum A N * pbtSum A N).trace * (d : ℂ) ^ 3 =
        (N : ℂ) * (d : ℂ) ^ (N - 1) * (d : ℂ) ^ 3 + (N : ℂ) * ((N - 1 : ℕ) : ℂ) * (d : ℂ) ^ N := by
      unfold pbtSum
      rw [Matrix.sum_mul, Matrix.trace_sum, Finset.sum_mul]
      have hrow : ∀ i : Fin N,
          (pbtProj A N i * ∑ j : Fin N, pbtProj A N j).trace * (d : ℂ) ^ 3 =
          (d : ℂ) ^ (N - 1) * (d : ℂ) ^ 3 + ((N - 1 : ℕ) : ℂ) * (d : ℂ) ^ N := by
        intro i
        rw [Matrix.mul_sum, Matrix.trace_sum, Finset.sum_mul]
        rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i)]
        rw [pbtProj_mul_self, pbtProj_trace A N hN i]
        have hoff : ∀ j ∈ Finset.univ.erase i,
            (pbtProj A N i * pbtProj A N j).trace * (d : ℂ) ^ 3 = (d : ℂ) ^ N := fun j hj =>
          pbtProj_mul_trace_ne A N i j (Finset.ne_of_mem_erase hj).symm
        rw [Finset.sum_congr rfl hoff, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ i),
          Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
      simp_rw [hrow]
      rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
      ring
    have hre := congrArg Complex.re (by
      have := congrArg (· * (d : ℂ) ^ 3) htr_spec
      exact this.symm.trans htr_expand)
    have hreL : ((∑ k, (hH.eigenvalues k : ℂ) * (hH.eigenvalues k : ℂ)) * (d : ℂ) ^ 3).re =
        (∑ k, (hH.eigenvalues k) ^ 2) * (d : ℝ) ^ 3 := by
      have h1 : (∑ k, (hH.eigenvalues k : ℂ) * (hH.eigenvalues k : ℂ)) * (d : ℂ) ^ 3 =
          (((∑ k, (hH.eigenvalues k) ^ 2) * (d : ℝ) ^ 3 : ℝ) : ℂ) := by
        push_cast; simp [sq]
      rw [h1, Complex.ofReal_re]
    have hreR : ((N : ℂ) * (d : ℂ) ^ (N - 1) * (d : ℂ) ^ 3 +
        (N : ℂ) * ((N - 1 : ℕ) : ℂ) * (d : ℂ) ^ N).re =
        (N : ℝ) * (d : ℝ) ^ (N - 1) * (d : ℝ) ^ 3 + (N : ℝ) * ((N : ℝ) - 1) * (d : ℝ) ^ N := by
      have hNm1 : ((N - 1 : ℕ) : ℂ) = (N : ℂ) - 1 := by
        rw [Nat.cast_sub hN]; simp
      rw [hNm1]
      have h2 : (N : ℂ) * (d : ℂ) ^ (N - 1) * (d : ℂ) ^ 3 +
          (N : ℂ) * ((N : ℂ) - 1) * (d : ℂ) ^ N =
          (((N : ℝ) * (d : ℝ) ^ (N - 1) * (d : ℝ) ^ 3 +
            (N : ℝ) * ((N : ℝ) - 1) * (d : ℝ) ^ N : ℝ) : ℂ) := by
        push_cast; rfl
      rw [h2, Complex.ofReal_re]
    rw [hreL, hreR] at hre
    have hd3 : (d : ℝ) ^ 3 ≠ 0 := pow_ne_zero 3 hdpos.ne'
    have hpow1 : (d : ℝ) ^ (N + 1) = (d : ℝ) ^ (N - 1) * (d : ℝ) ^ 2 := by
      rw [← pow_add]; congr 1; omega
    have hpow2 : (d : ℝ) ^ N = (d : ℝ) ^ (N - 1) * (d : ℝ) := by
      rw [← pow_succ, Nat.sub_add_cancel hN]
    apply mul_right_cancel₀ hd3
    rw [hre]
    simp only [D, μ, hpow1, hpow2]
    field_simp [hdpos.ne']
    ring
  -- Variance of eigenvalues: ∑ (λ_k - μ)² ≤ D * μ
  have hvar : ∑ k, (hH.eigenvalues k - μ) ^ 2 ≤ D * μ := by
    have hexp : ∑ k, (hH.eigenvalues k - μ) ^ 2 =
        (∑ k, (hH.eigenvalues k) ^ 2) - 2 * μ * (∑ k, hH.eigenvalues k) + D * μ ^ 2 := by
      have h1 : ∀ k, (hH.eigenvalues k - μ) ^ 2 =
          (hH.eigenvalues k) ^ 2 - 2 * μ * hH.eigenvalues k + μ ^ 2 := fun k => by ring
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
      simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcardD]
    rw [hexp, hsum_lam_sq, hsum_lam]
    have hnn : 0 ≤ D * μ * ((d : ℝ) ^ 2)⁻¹ := by positivity
    linarith
  -- Apply quadratic lower bound to every eigenvalue
  have hsum_sqrt : D * Real.sqrt μ * (1 - 1 / (2 * μ)) ≤ ∑ k, Real.sqrt (hH.eigenvalues k) := by
    have hpt : ∀ k,
        Real.sqrt μ + (hH.eigenvalues k - μ) / (2 * Real.sqrt μ) -
          (hH.eigenvalues k - μ) ^ 2 / (2 * (Real.sqrt μ) ^ 3) ≤
        Real.sqrt (hH.eigenvalues k) :=
      fun k => sqrt_ge_quadratic (hS.eigenvalues_nonneg k) hμpos
    have hsum1 := Finset.sum_le_sum (s := (Finset.univ : Finset (A × (Fin N → A))))
      fun k _ => hpt k
    simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.sum_div,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, hcardD] at hsum1
    rw [hsum_lam, sub_self, zero_div, add_zero] at hsum1
    have hvar_div : (∑ k, (hH.eigenvalues k - μ) ^ 2) / (2 * Real.sqrt μ ^ 3) ≤
        (D * μ) / (2 * Real.sqrt μ ^ 3) :=
      div_le_div_of_nonneg_right hvar (by positivity)
    have hsimp : D * Real.sqrt μ - (D * μ) / (2 * Real.sqrt μ ^ 3) =
        D * Real.sqrt μ * (1 - 1 / (2 * μ)) := by
      have hm : Real.sqrt μ ≠ 0 := (Real.sqrt_pos.mpr hμpos).ne'
      have hm2 : Real.sqrt μ ^ 2 = μ := Real.sq_sqrt hμpos.le
      have hm3 : Real.sqrt μ ^ 3 = μ * Real.sqrt μ := by
        rw [pow_succ, hm2]
      rw [hm3]
      field_simp [hm, hμpos.ne']
      rw [hm2]
    linarith
  -- Square and conclude!
  have h1m_nn : 0 ≤ 1 - 1 / (2 * μ) := by
    have : 1 / (2 * μ) ≤ 1 := by
      rw [div_le_one (by positivity)]; linarith
    linarith
  have hsq_sqrt : D ^ 2 * μ * (1 - 1 / (2 * μ)) ^ 2 ≤
      (∑ k, Real.sqrt (hH.eigenvalues k)) ^ 2 := by
    have h := pow_le_pow_left₀ (by positivity) hsum_sqrt 2
    calc
      D ^ 2 * μ * (1 - 1 / (2 * μ)) ^ 2
        = (D * Real.sqrt μ * (1 - 1 / (2 * μ))) ^ 2 := by
            rw [mul_pow, mul_pow, Real.sq_sqrt hμpos.le]
      _ ≤ (∑ k, Real.sqrt (hH.eigenvalues k)) ^ 2 := h
  have hcomb : D ^ 2 * μ * (1 - 1 / (2 * μ)) ^ 2 ≤
      (N : ℝ) * (d : ℝ) ^ (N - 1) * ∑ i : Fin N, ((Ai i * Ai i).trace).re :=
    hsq_sqrt.trans hsum_sq_le
  have hden_eq : D * ((N : ℝ) * (d : ℝ) ^ (N - 1)) = D ^ 2 * μ := by
    have hpow : (d : ℝ) ^ (N + 1) = (d : ℝ) ^ (N - 1) * (d : ℝ) ^ 2 := by
      rw [← pow_add]; congr 1; omega
    simp only [D, μ, hpow]
    field_simp [hdpos.ne']
  have hDμ_pos : 0 < D ^ 2 * μ := by positivity
  have hstep : (1 - 1 / (2 * μ)) ^ 2 ≤
      D⁻¹ * ∑ i : Fin N, ((Ai i * Ai i).trace).re := by
    have hmul : (D ^ 2 * μ) * (1 - 1 / (2 * μ)) ^ 2 ≤
        (D ^ 2 * μ) * (D⁻¹ * ∑ i : Fin N, ((Ai i * Ai i).trace).re) := by
      have hrhs : (D ^ 2 * μ) * (D⁻¹ * ∑ i : Fin N, ((Ai i * Ai i).trace).re) =
          (N : ℝ) * (d : ℝ) ^ (N - 1) * ∑ i : Fin N, ((Ai i * Ai i).trace).re := by
        rw [← hden_eq]
        have hDne : D ≠ 0 := by positivity
        field_simp [hDne]
      rw [hrhs]
      exact hcomb
    exact le_of_mul_le_mul_left hmul hDμ_pos
  have hquad : 1 - (d : ℝ) ^ 2 / (N : ℝ) ≤ (1 - 1 / (2 * μ)) ^ 2 := by
    have hinv : (d : ℝ) ^ 2 / (N : ℝ) = 1 / μ := by
      simp only [μ]; field_simp [hdpos.ne', hNpos.ne']
    rw [hinv]
    have : (1 - 1 / (2 * μ)) ^ 2 - (1 - 1 / μ) = (1 / (2 * μ)) ^ 2 := by ring
    linarith [sq_nonneg (1 / (2 * μ))]
  exact hquad.trans hstep

/-- Main PBT diamond-norm convergence theorem: for any `ε > 0`, choosing `N` large enough
makes the selected-port PBT channel within diamond distance `ε` of `id`. -/
theorem pbt_diamondAtMost (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (ε : ℝ) (hε : 0 < ε) :
    ∃ (N : ℕ) (hN : 0 < N),
      DiamondAtMost (pbtChannel A N hN).apply id ε := by
  set d := Fintype.card A
  have hdpos : (0 : ℝ) < d := Nat.cast_pos.mpr Fintype.card_pos
  obtain ⟨M, hM⟩ := exists_nat_gt ((2 * (d : ℝ) ^ 10) / ε ^ 2)
  let N := max (d ^ 2) (max 1 M)
  have hN_ge : d ^ 2 ≤ N := le_max_left _ _
  have hN : 0 < N := lt_of_lt_of_le (by positivity) hN_ge
  have hNM : (M : ℝ) ≤ (N : ℝ) := by exact_mod_cast (le_max_right 1 M).trans (le_max_right _ _)
  have hNgt : (2 * (d : ℝ) ^ 10) / ε ^ 2 < (N : ℝ) := hM.trans_le hNM
  refine ⟨N, hN, ?_⟩
  apply diamondAtMost_mono (diamondAtMost_id_of_entanglementFidelity (pbtChannel A N hN))
  have hF := pbt_entanglementFidelity_ge A N hN_ge
  have h1mF : 2 * (1 - entanglementFidelity (pbtChannel A N hN)) ≤
      2 * ((d : ℝ) ^ 2 / (N : ℝ)) := by linarith
  have hNpos : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  have hsq : ((d : ℝ) ^ 4 * Real.sqrt (2 * (1 - entanglementFidelity (pbtChannel A N hN)))) ^ 2 ≤
      ε ^ 2 := by
    rw [mul_pow]
    have hsqrt_le : Real.sqrt (2 * (1 - entanglementFidelity (pbtChannel A N hN))) ^ 2 ≤
        2 * ((d : ℝ) ^ 2 / (N : ℝ)) := by
      by_cases hnn : 0 ≤ 2 * (1 - entanglementFidelity (pbtChannel A N hN))
      · rw [Real.sq_sqrt hnn]; exact h1mF
      · push Not at hnn
        rw [Real.sqrt_eq_zero_of_nonpos hnn.le, zero_pow (by norm_num : 2 ≠ 0)]
        positivity
    calc
      ((d : ℝ) ^ 4) ^ 2 * Real.sqrt (2 * (1 - entanglementFidelity (pbtChannel A N hN))) ^ 2
        ≤ ((d : ℝ) ^ 4) ^ 2 * (2 * ((d : ℝ) ^ 2 / (N : ℝ))) :=
            mul_le_mul_of_nonneg_left hsqrt_le (by positivity)
      _ = (2 * (d : ℝ) ^ 10) / (N : ℝ) := by ring
      _ ≤ ε ^ 2 := by
            rw [div_le_iff₀ hNpos]
            have hmul := (div_lt_iff₀ (sq_pos_of_pos hε)).mp hNgt
            linarith
  have hlhs_nn : 0 ≤ (d : ℝ) ^ 4 * Real.sqrt (2 * (1 - entanglementFidelity (pbtChannel A N hN))) :=
    by positivity
  nlinarith

end PortBasedTeleportation

/-! ### Section 7: Weyl-Heisenberg Teleportation, Unified `liftAliceOnlyToBipartite`, & Beigi-König NLQC -/

section LiftAliceOnly

set_option synthInstance.maxSize 4096

/-- Primitive `d`-th root of unity `ω = exp(2πi / d)`. -/
def weylOmega (d : ℕ) : ℂ :=
  Complex.exp (2 * Real.pi * Complex.I / (d : ℂ))

lemma weylOmega_norm (d : ℕ) : ‖weylOmega d‖ = 1 := by
  unfold weylOmega
  have harg : (2 * Real.pi * Complex.I / (d : ℂ)) = ((2 * Real.pi / (d : ℝ) : ℝ) : ℂ) * Complex.I := by
    push_cast; ring
  rw [harg]
  exact Complex.norm_exp_ofReal_mul_I _

lemma weylOmega_pow_norm (d k : ℕ) : ‖weylOmega d ^ k‖ = 1 := by
  rw [norm_pow, weylOmega_norm, one_pow]

lemma weylOmega_pow_star_mul (d k : ℕ) : star (weylOmega d ^ k) * weylOmega d ^ k = 1 := by
  have h := Complex.mul_conj (weylOmega d ^ k)
  rw [mul_comm, Complex.normSq_eq_norm_sq, weylOmega_pow_norm, one_pow, Complex.ofReal_one] at h
  simpa [Complex.star_def] using h

lemma weylOmega_pow_mul_star (d k : ℕ) : weylOmega d ^ k * star (weylOmega d ^ k) = 1 := by
  rw [mul_comm]; exact weylOmega_pow_star_mul d k

lemma weylOmega_pow_card {d : ℕ} (hd : 0 < d) : weylOmega d ^ d = 1 := by
  have hdc : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  unfold weylOmega
  rw [← Complex.exp_nat_mul]
  have harg : (d : ℂ) * (2 * Real.pi * Complex.I / (d : ℂ)) = 2 * Real.pi * Complex.I := by
    field_simp [hdc]
  rw [harg, Complex.exp_two_pi_mul_I]

lemma weylOmega_pow_ne_one {d k : ℕ} (hk0 : 0 < k) (hkd : k < d) : weylOmega d ^ k ≠ 1 := by
  have hd : 0 < d := lt_trans hk0 hkd
  have hdc : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  unfold weylOmega
  rw [← Complex.exp_nat_mul]
  intro heq
  rw [Complex.exp_eq_one_iff] at heq
  obtain ⟨m, hm⟩ := heq
  have hpi : (2 * Real.pi * Complex.I : ℂ) ≠ 0 := by
    simp [Real.pi_ne_zero, Complex.I_ne_zero]
  have heq1 : ((k : ℂ) / (d : ℂ)) * (2 * Real.pi * Complex.I) = (m : ℂ) * (2 * Real.pi * Complex.I) := by
    calc
      ((k : ℂ) / (d : ℂ)) * (2 * Real.pi * Complex.I)
        = (k : ℂ) * (2 * Real.pi * Complex.I / (d : ℂ)) := by ring
      _ = (m : ℂ) * (2 * Real.pi * Complex.I) := hm
  have hkd_eq : (k : ℂ) / (d : ℂ) = (m : ℂ) := mul_right_cancel₀ hpi heq1
  have hre : (k : ℝ) / (d : ℝ) = (m : ℝ) := by
    have h := congrArg Complex.re hkd_eq
    have hL : ((k : ℂ) / (d : ℂ)).re = (k : ℝ) / (d : ℝ) := by
      rw [show (k : ℂ) / (d : ℂ) = (((k : ℝ) / (d : ℝ) : ℝ) : ℂ) by push_cast; rfl,
        Complex.ofReal_re]
    simpa [hL] using h
  have hpos : (0 : ℝ) < (m : ℝ) := by rw [← hre]; positivity
  have hlt : (m : ℝ) < 1 := by
    rw [← hre, div_lt_one (by positivity)]; exact_mod_cast hkd
  have hm1 : (0 : ℤ) < m := by exact_mod_cast hpos
  have hm2 : m < 1 := by exact_mod_cast hlt
  omega

lemma weylOmega_sum_orthog {d : ℕ} (hd : 0 < d) (y₁ y₂ : Fin d) :
    ∑ v : Fin d, star (weylOmega d ^ (v.val * y₁.val)) * weylOmega d ^ (v.val * y₂.val) =
      if y₁ = y₂ then (d : ℂ) else 0 := by
  by_cases h : y₁ = y₂
  · subst h
    simp only [↓reduceIte, weylOmega_pow_star_mul, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul, mul_one]
  · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h)]
    have hlt_case : ∀ (a b : Fin d), a.val < b.val →
        ∑ v : Fin d, star (weylOmega d ^ (v.val * a.val)) * weylOmega d ^ (v.val * b.val) = 0 := by
      intro a b hab
      set k := b.val - a.val
      have hk0 : 0 < k := Nat.sub_pos_of_lt hab
      have hkd : k < d := lt_of_le_of_lt (Nat.sub_le _ _) b.isLt
      have hterm : ∀ v : Fin d,
          star (weylOmega d ^ (v.val * a.val)) * weylOmega d ^ (v.val * b.val) =
          (weylOmega d ^ k) ^ v.val := by
        intro v
        have hb : v.val * b.val = v.val * a.val + k * v.val := by
          have : b.val = a.val + k := (Nat.add_sub_cancel' hab.le).symm
          rw [this, mul_add, mul_comm v.val k]
        rw [hb, pow_add, ← mul_assoc, weylOmega_pow_star_mul, one_mul, pow_mul]
      simp_rw [hterm]
      have hgeom : (∑ v : Fin d, (weylOmega d ^ k) ^ v.val) * (weylOmega d ^ k - 1) = 0 := by
        rw [Fin.sum_univ_eq_sum_range (fun n => (weylOmega d ^ k) ^ n) d, geom_sum_mul,
          ← pow_mul, mul_comm k d, pow_mul, weylOmega_pow_card hd, one_pow, sub_self]
      have hne : weylOmega d ^ k - 1 ≠ 0 := sub_ne_zero.mpr (weylOmega_pow_ne_one hk0 hkd)
      exact (mul_eq_zero.mp hgeom).resolve_right hne
    rcases lt_or_gt_of_ne (Fin.val_ne_of_ne h) with hab | hba
    · exact hlt_case y₁ y₂ hab
    · have h0 := hlt_case y₂ y₁ hba
      have hstar := congrArg star h0
      simp only [star_sum, star_mul', star_star, star_zero] at hstar
      rw [← hstar]
      refine Finset.sum_congr rfl fun v _ => mul_comm _ _

/-- Generalized Weyl-Heisenberg Pauli unitary `P_{u, v}` on `Fin d`. -/
def weylPauliFin (d : ℕ) (_hd : 0 < d) (k : Fin d × Fin d) : Square (Fin d) :=
  Matrix.of fun x y =>
    if x.val = (y.val + k.1.val) % d then weylOmega d ^ (k.2.val * y.val) else 0

lemma mod_add_cancel_fin {d : ℕ} (u y₁ y₂ : Fin d)
    (h : (y₁.val + u.val) % d = (y₂.val + u.val) % d) : y₁ = y₂ := by
  have hd : 0 < d := Fin.pos u
  have h1 : (y₁.val + u.val) ≡ (y₂.val + u.val) [MOD d] := h
  have h2 : y₁.val ≡ y₂.val [MOD d] := Nat.ModEq.add_right_cancel' u.val h1
  apply Fin.ext
  have hy1 : y₁.val % d = y₁.val := Nat.mod_eq_of_lt y₁.isLt
  have hy2 : y₂.val % d = y₂.val := Nat.mod_eq_of_lt y₂.isLt
  change y₁.val % d = y₂.val % d at h2
  omega

lemma weylPauliFin_conjTranspose_mul_self (d : ℕ) (hd : 0 < d) (k : Fin d × Fin d) :
    (weylPauliFin d hd k)ᴴ * weylPauliFin d hd k = 1 := by
  ext y₁ y₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, weylPauliFin, Matrix.of_apply,
    Matrix.one_apply]
  let x0 : Fin d := ⟨(y₁.val + k.1.val) % d, Nat.mod_lt _ hd⟩
  rw [Finset.sum_eq_single x0]
  · by_cases hy : y₁ = y₂
    · subst hy
      simp only [x0, ↓reduceIte]
      exact weylOmega_pow_star_mul d (k.2.val * y₁.val)
    · have hne : x0.val ≠ (y₂.val + k.1.val) % d := fun heq => hy (mod_add_cancel_fin k.1 y₁ y₂ heq)
      simp [x0, hy, hne]
  · intro x _ hx
    have hne : x.val ≠ (y₁.val + k.1.val) % d := fun heq => hx (Fin.ext heq)
    simp [hne]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma weylPauliFin_mul_conjTranspose_self (d : ℕ) (hd : 0 < d) (k : Fin d × Fin d) :
    weylPauliFin d hd k * (weylPauliFin d hd k)ᴴ = 1 :=
  mul_eq_one_comm.mp (weylPauliFin_conjTranspose_mul_self d hd k)

/-- Generalized Weyl-Heisenberg Pauli unitary on an arbitrary finite nonempty type `A`. -/
def weylPauli (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (k : Fin (Fintype.card A) × Fin (Fintype.card A)) : Square A :=
  (weylPauliFin (Fintype.card A) Fintype.card_pos k).submatrix
    (Fintype.equivFin A) (Fintype.equivFin A)

lemma weylPauli_conjTranspose_mul_self (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (k : Fin (Fintype.card A) × Fin (Fintype.card A)) :
    (weylPauli A k)ᴴ * weylPauli A k = 1 := by
  have heq : weylPauli A k =
      equivMatrix (Fintype.equivFin A).symm *
        weylPauliFin (Fintype.card A) Fintype.card_pos k *
        (equivMatrix (Fintype.equivFin A).symm)ᴴ := by
    rw [equivMatrix_conj_eq_submatrix]; rfl
  rw [heq, Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose]
  set E := equivMatrix (Fintype.equivFin A).symm
  have hEhE : Eᴴ * E = 1 := equivMatrix_conjTranspose_mul_self _
  have hEEh : E * Eᴴ = 1 := equivMatrix_mul_conjTranspose_self _
  calc
    E * ((weylPauliFin (Fintype.card A) Fintype.card_pos k)ᴴ * Eᴴ) *
        (E * weylPauliFin (Fintype.card A) Fintype.card_pos k * Eᴴ)
      = E * (weylPauliFin (Fintype.card A) Fintype.card_pos k)ᴴ * (Eᴴ * E) *
          weylPauliFin (Fintype.card A) Fintype.card_pos k * Eᴴ := by simp only [Matrix.mul_assoc]
    _ = E * ((weylPauliFin (Fintype.card A) Fintype.card_pos k)ᴴ *
          weylPauliFin (Fintype.card A) Fintype.card_pos k) * Eᴴ := by
          rw [hEhE, Matrix.mul_one]; simp only [Matrix.mul_assoc]
    _ = 1 := by rw [weylPauliFin_conjTranspose_mul_self, Matrix.mul_one, hEEh]

lemma weylPauli_mul_conjTranspose_self (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (k : Fin (Fintype.card A) × Fin (Fintype.card A)) :
    weylPauli A k * (weylPauli A k)ᴴ = 1 :=
  mul_eq_one_comm.mp (weylPauli_conjTranspose_mul_self A k)

/-- Completeness of the generalized Bell basis: `∑ k, P_k x₁ y₁ * star (P_k x₂ y₂) = d * δ`. -/
lemma weylPauli_completeness (A : Type) [Fintype A] [DecidableEq A] [Nonempty A]
    (x₁ y₁ x₂ y₂ : A) :
    ∑ k : Fin (Fintype.card A) × Fin (Fintype.card A),
        weylPauli A k x₁ y₁ * star (weylPauli A k x₂ y₂) =
      if x₁ = x₂ ∧ y₁ = y₂ then (Fintype.card A : ℂ) else 0 := by
  set d := Fintype.card A
  have hd : 0 < d := Fintype.card_pos
  set e := Fintype.equivFin A
  set a₁ := e x₁
  set b₁ := e y₁
  set a₂ := e x₂
  set b₂ := e y₂
  rw [Fintype.sum_prod_type]
  have hinner : ∀ u : Fin d,
      ∑ v : Fin d,
        weylPauliFin d hd (u, v) a₁ b₁ * star (weylPauliFin d hd (u, v) a₂ b₂) =
      if a₁.val = (b₁.val + u.val) % d ∧ a₂.val = (b₂.val + u.val) % d ∧ b₁ = b₂
      then (d : ℂ) else 0 := by
    intro u
    by_cases h1 : a₁.val = (b₁.val + u.val) % d
    · by_cases h2 : a₂.val = (b₂.val + u.val) % d
      · have hterm : ∀ v : Fin d,
            weylPauliFin d hd (u, v) a₁ b₁ * star (weylPauliFin d hd (u, v) a₂ b₂) =
            star (weylOmega d ^ (v.val * b₂.val)) * weylOmega d ^ (v.val * b₁.val) := by
          intro v
          simp only [weylPauliFin, Matrix.of_apply, h1, h2, ↓reduceIte, mul_comm]
        simp_rw [hterm]
        rw [weylOmega_sum_orthog hd b₂ b₁]
        by_cases hb : b₁ = b₂ <;> simp [h1, h2, hb, eq_comm]
      · have hzero : ∀ v : Fin d,
            weylPauliFin d hd (u, v) a₁ b₁ * star (weylPauliFin d hd (u, v) a₂ b₂) = 0 := by
          intro v; simp [weylPauliFin, h2]
        simp_rw [hzero]; simp [h2]
    · have hzero : ∀ v : Fin d,
          weylPauliFin d hd (u, v) a₁ b₁ * star (weylPauliFin d hd (u, v) a₂ b₂) = 0 := by
        intro v; simp [weylPauliFin, h1]
      simp_rw [hzero]; simp [h1]
  change ∑ u : Fin d, ∑ v : Fin d,
      weylPauliFin d hd (u, v) a₁ b₁ * star (weylPauliFin d hd (u, v) a₂ b₂) = _
  simp_rw [hinner]
  let u0 : Fin d := ⟨(a₁.val + d - b₁.val) % d, Nat.mod_lt _ hd⟩
  have hu0 : a₁.val = (b₁.val + u0.val) % d := by
    have hlt1 : a₁.val < d := a₁.isLt
    have hlt2 : b₁.val < d := b₁.isLt
    have hmod : (b₁.val + (a₁.val + d - b₁.val) % d) % d = (b₁.val + (a₁.val + d - b₁.val)) % d :=
      Nat.add_mod_right _ _ ▸ (by simp [Nat.add_mod])
    rw [show u0.val = (a₁.val + d - b₁.val) % d from rfl, hmod]
    have hsum : b₁.val + (a₁.val + d - b₁.val) = a₁.val + d := by omega
    rw [hsum, Nat.add_mod_right, Nat.mod_eq_of_lt hlt1]
  rw [Finset.sum_eq_single u0]
  · by_cases hxy : x₁ = x₂ ∧ y₁ = y₂
    · rcases hxy with ⟨rfl, rfl⟩
      simp [a₁, b₁, a₂, b₂, hu0, d]
    · rw [ite_eq_right_iff.mpr (fun hc => absurd hc hxy)]
      have hfalse : ¬ (a₁.val = (b₁.val + u0.val) % d ∧ a₂.val = (b₂.val + u0.val) % d ∧ b₁ = b₂) := by
        rintro ⟨hc1, hc2, hbeq⟩
        apply hxy
        have hy : y₁ = y₂ := e.injective hbeq
        have ha : a₁ = a₂ := Fin.ext (by rw [hc1, hc2, hbeq])
        exact ⟨e.injective ha, hy⟩
      exact ite_eq_right_iff.mpr fun hc => absurd hc hfalse
  · intro u _ hune
    have hfalse : ¬ (a₁.val = (b₁.val + u.val) % d ∧ a₂.val = (b₂.val + u.val) % d ∧ b₁ = b₂) := by
      rintro ⟨hc1, _, _⟩
      apply hune
      have heqmod : (u.val + b₁.val) % d = (u0.val + b₁.val) % d := by
        rw [Nat.add_comm u.val, Nat.add_comm u0.val, ← hc1, ← hu0]
      exact mod_add_cancel_fin b₁ u u0 heqmod
    exact ite_eq_right_iff.mpr fun hc => absurd hc hfalse
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Generalized Bell-basis measurement channel `A × A → Key(A)`. -/
def bellMeasure (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] :
    Channel (A × A) (Fin (Fintype.card A) × Fin (Fintype.card A)) where
  count := Fintype.card A * Fintype.card A
  kraus := fun idx =>
    let k := finProdFinEquiv.symm idx
    Matrix.of fun k' p =>
      if k' = k then ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * star (weylPauli A k p.1 p.2) else 0
  tracePreserving := by
    have hdpos : (0 : ℝ) < Fintype.card A := Nat.cast_pos.mpr Fintype.card_pos
    have hdc : (Fintype.card A : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply]
    ext ⟨x₁, y₁⟩ ⟨x₂, y₂⟩
    simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
      Matrix.one_apply]
    have hterm : ∀ k : Fin (Fintype.card A) × Fin (Fintype.card A),
        ∑ k' : Fin (Fintype.card A) × Fin (Fintype.card A),
          star (if k' = k then ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * star (weylPauli A k x₁ y₁) else 0) *
            (if k' = k then ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * star (weylPauli A k x₂ y₂) else 0) =
        ((Fintype.card A : ℂ)⁻¹) * (weylPauli A k x₁ y₁ * star (weylPauli A k x₂ y₂)) := by
      intro k
      rw [Finset.sum_eq_single k]
      · simp only [↓reduceIte, star_mul', star_inv₀, Complex.star_def,
          Complex.conj_ofReal, Complex.conj_conj]
        have hsq : ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) =
            (Fintype.card A : ℂ)⁻¹ := by
          rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt hdpos.le, Complex.ofReal_natCast]
        calc
          (Real.sqrt (Fintype.card A) : ℂ)⁻¹ * weylPauli A k x₁ y₁ *
              ((Real.sqrt (Fintype.card A) : ℂ)⁻¹ * (starRingEnd ℂ) (weylPauli A k x₂ y₂))
            = (((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * ((Real.sqrt (Fintype.card A) : ℂ)⁻¹)) *
                (weylPauli A k x₁ y₁ * (starRingEnd ℂ) (weylPauli A k x₂ y₂)) := by ring
          _ = _ := by rw [hsq]
      · intro k' _ hk'; simp [hk']
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hterm]
    rw [← Finset.mul_sum, weylPauli_completeness]
    by_cases h : x₁ = x₂ ∧ y₁ = y₂
    · rcases h with ⟨rfl, rfl⟩
      simp [hdc]
    · have hp : (x₁, y₁) ≠ (x₂, y₂) := fun heq => h (Prod.mk.inj heq)
      simp [h, hp]

/-- Reindexing for Bell teleportation: `((A, Ref), (E_A, E_B)) ≃ ((A, E_A), (E_B, Ref))`. -/
def bellReindex (A Ref : Type) : (A × Ref) × (A × A) ≃ (A × A) × (A × Ref) where
  toFun := fun p => ((p.1.1, p.2.1), (p.2.2, p.1.2))
  invFun := fun q => ((q.1.1, q.2.2), (q.1.2, q.2.1))
  left_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl

/-- Exact generalized Bell teleportation identity: outcome `k` yields `(1/d²) (P_kᴴ ⊗ I) X (P_k ⊗ I)`. -/
lemma bellTeleport_block {A Ref : Type} [Fintype A] [DecidableEq A] [Nonempty A]
    [Fintype Ref] [DecidableEq Ref]
    (X : Square (A × Ref)) (k : Fin (Fintype.card A) × Fin (Fintype.card A)) :
    Matrix.of (fun p₁ p₂ =>
      (((bellMeasure A).tensor (Channel.id (A × Ref))).apply
        ((Matrix.kronecker X (maxEntState A)).submatrix
          (bellReindex A Ref).symm (bellReindex A Ref).symm)) (k, p₁) (k, p₂)) =
    (((Fintype.card A : ℂ) ^ 2)⁻¹) •
      (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square Ref) * X *
       Matrix.kronecker (weylPauli A k) (1 : Square Ref)) := by
  have hdpos : (0 : ℝ) < Fintype.card A := Nat.cast_pos.mpr Fintype.card_pos
  have hsq : ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) * ((Real.sqrt (Fintype.card A) : ℂ)⁻¹) =
      (Fintype.card A : ℂ)⁻¹ := by
    rw [← mul_inv, ← Complex.ofReal_mul, Real.mul_self_sqrt hdpos.le, Complex.ofReal_natCast]
  ext ⟨eB₁, r₁⟩ ⟨eB₂, r₂⟩
  rw [← amplify_channel_eq_tensor, Matrix.of_apply, amplify]
  change (bellMeasure A).apply
    (Matrix.of fun a b =>
      ((Matrix.kronecker X (maxEntState A)).submatrix
        (bellReindex A Ref).symm (bellReindex A Ref).symm)
        (a, (eB₁, r₁)) (b, (eB₂, r₂))) k k = _
  simp only [bellMeasure, Channel.apply, Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul]
  change ∑ c : Fin (Fintype.card A * Fintype.card A), _ = _
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply]
  rw [Finset.sum_eq_single k]
  · simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, ↓reduceIte,
      Matrix.submatrix_apply, bellReindex, Equiv.coe_fn_symm_mk, Matrix.kronecker,
      Matrix.kroneckerMap_apply, maxEntState, Matrix.one_apply]
    rw [Fintype.sum_prod_type_right, Finset.sum_eq_single eB₂]
    · simp only [Fintype.sum_prod_type_right]
      have hinner : ∀ a₂ : A,
          (∑ eA₁ : A, ∑ a₁ : A,
            ((Real.sqrt (Fintype.card A) : ℂ)⁻¹ * star (weylPauli A k a₁ eA₁)) *
              (X (a₁, r₁) (a₂, r₂) * (if eA₁ = eB₁ ∧ True then (Fintype.card A : ℂ)⁻¹ else 0))) *
            star ((Real.sqrt (Fintype.card A) : ℂ)⁻¹ * star (weylPauli A k a₂ eB₂)) =
          ((Fintype.card A : ℂ) ^ 2)⁻¹ *
            ((∑ a₁ : A, (weylPauli A k)ᴴ eB₁ a₁ * X (a₁, r₁) (a₂, r₂)) * weylPauli A k a₂ eB₂) := by
        intro a₂
        rw [Finset.sum_eq_single eB₁]
        · simp only [and_true, ↓reduceIte, star_mul', star_inv₀, Complex.star_def,
            Complex.conj_ofReal, Complex.conj_conj, Matrix.conjTranspose_apply,
            Finset.sum_mul, Finset.mul_sum]
          refine Finset.sum_congr rfl fun a₁ _ => ?_
          have hpow : ((Fintype.card A : ℂ) ^ 2)⁻¹ = (Fintype.card A : ℂ)⁻¹ * (Fintype.card A : ℂ)⁻¹ := by
            rw [sq, mul_inv]
          rw [hpow, ← hsq]
          ring
        · intro eA₁ _ hne
          refine Finset.sum_eq_zero fun a₁ _ => ?_
          rw [ite_eq_right_iff.mpr (fun hc => absurd hc.1 hne), mul_zero, mul_zero]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [Finset.sum_congr rfl fun a₂ _ => hinner a₂, ← Finset.mul_sum]
      congr 1
      rw [Finset.sum_eq_single r₂]
      · simp only [↓reduceIte, mul_one]
        refine Finset.sum_congr rfl fun a₂ _ => ?_
        congr 1
        rw [Finset.sum_eq_single r₁]
        · simp [Matrix.conjTranspose_apply]
        · intro r _ hr; refine Finset.sum_eq_zero fun a₁ _ => by simp [Ne.symm hr]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro r _ hr; refine Finset.sum_eq_zero fun a₂ _ => by simp [hr]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro eA₂ _ hne
      refine Finset.sum_eq_zero fun a₂ _ => ?_
      have hz : ∑ p : A × A,
          ((Real.sqrt (Fintype.card A) : ℂ)⁻¹ * star (weylPauli A k p.1 p.2)) *
            (X (p.1, r₁) (a₂, r₂) * (if p.2 = eB₁ ∧ eA₂ = eB₂ then (Fintype.card A : ℂ)⁻¹ else 0)) = 0 := by
        refine Finset.sum_eq_zero fun p _ => ?_
        rw [ite_eq_right_iff.mpr (fun hc => absurd hc.2 hne), mul_zero, mul_zero]
      rw [hz, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro k' _ hk'
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
    refine Finset.sum_eq_zero fun p _ => by simp [Ne.symm hk']
  · intro h; exact absurd (Finset.mem_univ _) h

/-! #### Parallel Channel Functoriality & Port-Selection Commutation -/

/-- Zip/unzip equivalence `(Fin N → U) × (Fin N → V) ≃ (Fin N → U × V)`. -/
def piProdEquiv (N : ℕ) (U V : Type) : (Fin N → U) × (Fin N → V) ≃ (Fin N → U × V) where
  toFun := fun p t => (p.1 t, p.2 t)
  invFun := fun f => (fun t => (f t).1, fun t => (f t).2)
  left_inv := fun ⟨_, _⟩ => rfl
  right_inv := fun _ => rfl

lemma Channel.tensorPow_comp_apply {A B C : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Fintype C]
    (Ψ : Channel B C) (Φ : Channel A B) (N : ℕ) (Z : Square (Fin N → A)) :
    ((Ψ.comp Φ).tensorPow N).apply Z = ((Ψ.tensorPow N).comp (Φ.tensorPow N)).apply Z := by
  rw [Channel.comp_apply]
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin (Ψ.comp Φ).count))]
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin Ψ.count))]
  simp only [Equiv.symm_apply_apply]
  let e : (Fin N → Fin Ψ.count) × (Fin N → Fin Φ.count) ≃ (Fin N → Fin (Ψ.count * Φ.count)) :=
    (piProdEquiv N (Fin Ψ.count) (Fin Φ.count)).trans
      (Equiv.arrowCongr (Equiv.refl (Fin N)) finProdFinEquiv)
  change ∑ g : Fin N → Fin (Ψ.count * Φ.count), _ = _
  rw [← Equiv.sum_comp e, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun gΨ _ => ?_
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply, Matrix.mul_sum, Matrix.sum_mul]
  refine Finset.sum_congr rfl fun gΦ _ => ?_
  have hK : Matrix.of (fun (c : Fin N → C) (a : Fin N → A) =>
      ∏ t : Fin N, (Ψ.comp Φ).kraus (e (gΨ, gΦ) t) (c t) (a t)) =
      Matrix.of (fun (c : Fin N → C) (b : Fin N → B) => ∏ t : Fin N, Ψ.kraus (gΨ t) (c t) (b t)) *
      Matrix.of (fun (b : Fin N → B) (a : Fin N → A) => ∏ t : Fin N, Φ.kraus (gΦ t) (b t) (a t)) := by
    ext c a
    simp only [Matrix.of_apply, Matrix.mul_apply, e, Channel.comp, Equiv.trans_apply,
      piProdEquiv, Equiv.coe_fn_mk, Equiv.arrowCongr_apply, Function.comp_apply,
      Equiv.refl_symm, Equiv.refl_apply, Equiv.symm_apply_apply]
    simp_rw [← Finset.prod_mul_distrib]
    exact Fintype.prod_sum fun t b => Ψ.kraus (gΨ t) (c t) b * Φ.kraus (gΦ t) b (a t)
  rw [hK, Matrix.conjTranspose_mul]
  simp only [Matrix.mul_assoc]

lemma Channel.tensorPow_ofEquiv_apply {A B : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B]
    (e : A ≃ B) (N : ℕ) (Z : Square (Fin N → A)) :
    ((Channel.ofEquiv e).tensorPow N).apply Z =
      (Channel.ofEquiv (Equiv.arrowCongr (Equiv.refl (Fin N)) e)).apply Z := by
  rw [Channel.ofEquiv_apply]
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin (Channel.ofEquiv e).count))]
  simp only [Equiv.symm_apply_apply]
  change ∑ g : Fin N → Fin 1, _ = _
  have hsing : (Finset.univ : Finset (Fin N → Fin 1)) = {fun _ => 0} := by
    ext g; simp only [Finset.mem_univ, Finset.mem_singleton, true_iff]
    funext t; exact Fin.eq_zero (g t)
  rw [hsing, Finset.sum_singleton]
  have hK : Matrix.of (fun (b : Fin N → B) (a : Fin N → A) =>
      ∏ t : Fin N, (Channel.ofEquiv e).kraus (0 : Fin 1) (b t) (a t)) =
      equivMatrix (Equiv.arrowCongr (Equiv.refl (Fin N)) e) := by
    ext b a
    have happ : (Equiv.arrowCongr (Equiv.refl (Fin N)) e) a = fun t => e (a t) := rfl
    simp only [Matrix.of_apply, Channel.ofEquiv, Channel.ofIsometry, equivMatrix, happ]
    by_cases h : b = fun t => e (a t)
    · subst h; simp
    · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h)]
      obtain ⟨t, ht⟩ : ∃ t, b t ≠ e (a t) := by
        by_contra hall; push Not at hall; exact h (funext hall)
      exact Finset.prod_eq_zero (Finset.mem_univ t) (ite_eq_right_iff.mpr (fun hc => absurd hc ht))
  rw [hK, equivMatrix_conj_eq_submatrix]

lemma Channel.tensorPow_tensor_apply {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq C] [DecidableEq D]
    [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    (Φ : Channel A C) (Ψ : Channel B D) (N : ℕ) (Z : Square ((Fin N → A) × (Fin N → B))) :
    ((Φ.tensorPow N).tensor (Ψ.tensorPow N)).apply Z =
      (((Channel.ofEquiv (piProdEquiv N C D).symm).comp
        (((Φ.tensor Ψ).tensorPow N).comp (Channel.ofEquiv (piProdEquiv N A B)))).apply Z) := by
  rw [Channel.comp_apply, Channel.comp_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply,
    Channel.tensor_apply, Channel.applyPair]
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply]
  have hinner : ∀ gΦ : Fin N → Fin Φ.count,
      ∑ idxΨ : Fin (Fintype.card (Fin N → Fin Ψ.count)),
        Matrix.kronecker
          (Matrix.of fun (c : Fin N → C) (a : Fin N → A) => ∏ t : Fin N, Φ.kraus (gΦ t) (c t) (a t))
          (Matrix.of fun (d : Fin N → D) (b : Fin N → B) =>
            ∏ t : Fin N, Ψ.kraus (((Fintype.equivFin (Fin N → Fin Ψ.count)).symm idxΨ) t) (d t) (b t)) * Z *
        (Matrix.kronecker
          (Matrix.of fun (c : Fin N → C) (a : Fin N → A) => ∏ t : Fin N, Φ.kraus (gΦ t) (c t) (a t))
          (Matrix.of fun (d : Fin N → D) (b : Fin N → B) =>
            ∏ t : Fin N, Ψ.kraus (((Fintype.equivFin (Fin N → Fin Ψ.count)).symm idxΨ) t) (d t) (b t)))ᴴ =
      ∑ gΨ : Fin N → Fin Ψ.count,
        Matrix.kronecker
          (Matrix.of fun (c : Fin N → C) (a : Fin N → A) => ∏ t : Fin N, Φ.kraus (gΦ t) (c t) (a t))
          (Matrix.of fun (d : Fin N → D) (b : Fin N → B) => ∏ t : Fin N, Ψ.kraus (gΨ t) (d t) (b t)) * Z *
        (Matrix.kronecker
          (Matrix.of fun (c : Fin N → C) (a : Fin N → A) => ∏ t : Fin N, Φ.kraus (gΦ t) (c t) (a t))
          (Matrix.of fun (d : Fin N → D) (b : Fin N → B) => ∏ t : Fin N, Ψ.kraus (gΨ t) (d t) (b t)))ᴴ := fun gΦ => by
    rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin Ψ.count))]
    simp only [Equiv.symm_apply_apply]
  rw [Finset.sum_congr rfl fun gΦ _ => hinner gΦ]
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin (Φ.tensor Ψ).count))]
  simp only [Equiv.symm_apply_apply]
  let e : (Fin N → Fin Φ.count) × (Fin N → Fin Ψ.count) ≃ (Fin N → Fin (Φ.count * Ψ.count)) :=
    (piProdEquiv N (Fin Φ.count) (Fin Ψ.count)).trans
      (Equiv.arrowCongr (Equiv.refl (Fin N)) finProdFinEquiv)
  change _ = Matrix.submatrix (∑ g : Fin N → Fin (Φ.count * Ψ.count), _)
    (piProdEquiv N C D) (piProdEquiv N C D)
  rw [← Equiv.sum_comp e, Fintype.sum_prod_type]
  ext ⟨c₁, d₁⟩ ⟨c₂, d₂⟩
  simp only [Matrix.submatrix_apply, Matrix.sum_apply]
  refine Finset.sum_congr rfl fun gΦ _ => Finset.sum_congr rfl fun gΨ _ => ?_
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.kronecker,
    Matrix.kroneckerMap_apply, Matrix.submatrix_apply, Equiv.symm_symm]
  rw [← Equiv.sum_comp (piProdEquiv N A B)]
  refine Finset.sum_congr rfl fun ⟨a₂, b₂⟩ _ => ?_
  congr 1
  · rw [← Equiv.sum_comp (piProdEquiv N A B)]
    refine Finset.sum_congr rfl fun ⟨a₁, b₁⟩ _ => ?_
    congr 1
    simp only [e, Channel.tensor, Equiv.trans_apply, piProdEquiv, Equiv.coe_fn_mk,
      Equiv.arrowCongr_apply, Function.comp_apply, Equiv.refl_symm, Equiv.refl_apply,
      Equiv.symm_apply_apply, Matrix.kronecker, Matrix.kroneckerMap_apply]
    exact (Finset.prod_mul_distrib).symm
  · simp only [e, Channel.tensor, Equiv.trans_apply, piProdEquiv, Equiv.coe_fn_mk,
      Equiv.arrowCongr_apply, Function.comp_apply, Equiv.refl_symm, Equiv.refl_apply,
      Equiv.symm_apply_apply, Matrix.kronecker, Matrix.kroneckerMap_apply]
    rw [Finset.prod_mul_distrib, star_mul']

lemma Channel.tensorPow_prepareState_apply {U L R : Type}
    [DecidableEq U] [DecidableEq L] [DecidableEq R]
    [Fintype U] [Fintype L] [Fintype R]
    (σ : Square (L × R)) (hσ : IsState σ) (N : ℕ) (Z : Square (Fin N → U)) :
    ((Channel.prepareState U σ hσ).tensorPow N).apply Z =
      ((Matrix.kronecker Z (tensorPowState σ N)).submatrix
        (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))
        (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))) := by
  -- Prove by induction on N using Channel.tensorPow_succ_apply!
  induction N with
  | zero =>
    rw [Channel.tensorPow_zero_apply]
    ext f₁ f₂
    have hf1 : (fun t : Fin 0 => (f₁ t).1) = Fin.elim0 := funext fun t => Fin.elim0 t
    have hf2 : (fun t : Fin 0 => (f₂ t).1) = Fin.elim0 := funext fun t => Fin.elim0 t
    simp [Matrix.kronecker, Matrix.kroneckerMap_apply, tensorPowState, hf1, hf2]
  | succ m ih =>
    rw [Channel.tensorPow_succ_apply, Channel.tensor_eq_comp]
    -- Direct entry-by-entry comparison using `Channel.prepareState_apply` via spectral decomposition?
    -- Even easier: prove directly from `tensorPow_succ_apply` + `ih`!
    set Z' := Z.submatrix (finSuccFunEquiv U m).symm (finSuccFunEquiv U m).symm
    have hstep1 : (((Channel.id U).tensor ((Channel.prepareState U σ hσ).tensorPow m)).apply Z') =
        Matrix.of (fun p q =>
          Z' (p.1, fun t => (p.2 t).1) (q.1, fun t => (q.2 t).1) *
            tensorPowState σ m (fun t => (p.2 t).2.1, fun t => (p.2 t).2.2)
              (fun t => (q.2 t).2.1, fun t => (q.2 t).2.2)) := by
      -- ((id ⊗ Φ)(Z')) ((u₁, v₁), (u₂, v₂)) = Φ (block_{u₁, u₂} Z') v₁ v₂
      have hcomm : ∀ (Θ : Channel (Fin m → U) (Fin m → U × (L × R))) (W : Square (U × (Fin m → U))),
          ((Channel.id U).tensor Θ).apply W =
            Matrix.of (fun p q => Θ.apply (Matrix.of fun x y => W (p.1, x) (q.1, y)) p.2 q.2) := by
        intro Θ W
        rw [Channel.tensor_apply]
        unfold Channel.applyPair Channel.id
        change ∑ _ : Fin 1, ∑ j : Fin Θ.count,
            Matrix.kronecker (1 : Square U) (Θ.kraus j) * W *
              (Matrix.kronecker (1 : Square U) (Θ.kraus j))ᴴ = _
        simp only [Fin.sum_univ_one]
        ext ⟨u₁, v₁⟩ ⟨u₂, v₂⟩
        simp only [Channel.apply, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
          Matrix.of_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Fintype.sum_prod_type, Finset.sum_eq_single u₂]
        · simp only [↓reduceIte, star_mul', star_one, one_mul]
          refine Finset.sum_congr rfl fun x₂ _ => ?_
          congr 1
          rw [Fintype.sum_prod_type, Finset.sum_eq_single u₁]
          · simp
          · intro u _ hu; refine Finset.sum_eq_zero fun x₁ _ => by simp [Ne.symm hu]
          · intro h; exact absurd (Finset.mem_univ _) h
        · intro u _ hu; refine Finset.sum_eq_zero fun x₂ _ => by simp [Ne.symm hu]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [hcomm]
      ext ⟨u₁, v₁⟩ ⟨u₂, v₂⟩
      simp only [Matrix.of_apply]
      rw [ih]
      simp [Matrix.kronecker, Matrix.kroneckerMap_apply]
    rw [hstep1, ← amplify_channel_eq_tensor]
    ext f₁ f₂
    rw [Matrix.submatrix_apply, amplify]
    change (Channel.prepareState U σ hσ).apply
      (Matrix.of fun a b =>
        Z' (a, fun t => (f₁ t.succ).1) (b, fun t => (f₂ t.succ).1) *
          tensorPowState σ m (fun t => (f₁ t.succ).2.1, fun t => (f₁ t.succ).2.2)
            (fun t => (f₂ t.succ).2.1, fun t => (f₂ t.succ).2.2))
      (f₁ 0) (f₂ 0) = _
    rw [Channel.prepareState_apply]
    simp only [Matrix.submatrix_apply, Matrix.kronecker, Matrix.kroneckerMap_apply,
      Matrix.of_apply, finSuccFunEquiv_apply, finSuccFunEquiv_symm_apply, Z', tensorPowState]
    rw [Fin.prod_univ_succ]
    have hc1 : Fin.cons (f₁ 0).1 (fun t => (f₁ t.succ).1) = fun t => (f₁ t).1 := by
      funext t; refine Fin.cases ?_ ?_ t <;> simp
    have hc2 : Fin.cons (f₂ 0).1 (fun t => (f₂ t.succ).1) = fun t => (f₂ t).1 := by
      funext t; refine Fin.cases ?_ ?_ t <;> simp
    rw [hc1, hc2]
    ring

/-- Crucial commutation: tracing out all ports `j ≠ i` commutes with applying `Φ^{⊗ N}`! -/
lemma selectPort_comp_tensorPow {U V : Type}
    [DecidableEq U] [DecidableEq V] [Fintype U] [Fintype V]
    (Φ : Channel U V) (N : ℕ) (i : Fin N) (Z : Square (Fin N → U)) :
    ((selectPort V N i).comp (Φ.tensorPow N)).apply Z =
      (Φ.comp (selectPort U N i)).apply Z := by
  rw [Channel.comp_apply, Channel.comp_apply]
  set S : Square U := (selectPort U N i).apply Z
  ext v₁ v₂
  rw [selectPort_apply]
  unfold Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin N → Fin Φ.count))]
  simp only [Equiv.symm_apply_apply]
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply]
  rw [Finset.sum_comm]
  rw [← Equiv.sum_comp (restEquiv (Fin Φ.count) N i).symm, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun r_i _ => ?_
  have hbody : ∀ r_rest : {j : Fin N // j ≠ i} → Fin Φ.count,
      ∑ g : {j : Fin N // j ≠ i} → V,
        ∑ u₂ : Fin N → U,
          (∑ u₁ : Fin N → U,
            (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
              ((restEquiv V N i).symm (v₁, g) t) (u₁ t)) * Z u₁ u₂) *
          star (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
            ((restEquiv V N i).symm (v₂, g) t) (u₂ t)) =
      ∑ u₂_i : U, ∑ u₁_i : U,
        Φ.kraus r_i v₁ u₁_i *
          (∑ u₂_rest : {j : Fin N // j ≠ i} → U, ∑ u₁_rest : {j : Fin N // j ≠ i} → U,
            Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest)) *
              (∏ j : {j : Fin N // j ≠ i}, ∑ v_j : V,
                star (Φ.kraus (r_rest j) v_j (u₂_rest j)) * Φ.kraus (r_rest j) v_j (u₁_rest j))) *
        star (Φ.kraus r_i v₂ u₂_i) := by
    intro r_rest
    have hsplit : ∀ g : {j : Fin N // j ≠ i} → V,
        ∑ u₂ : Fin N → U,
          (∑ u₁ : Fin N → U,
            (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
              ((restEquiv V N i).symm (v₁, g) t) (u₁ t)) * Z u₁ u₂) *
          star (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
            ((restEquiv V N i).symm (v₂, g) t) (u₂ t)) =
        ∑ u₂_i : U, ∑ u₁_i : U, ∑ u₂_rest : {j : Fin N // j ≠ i} → U, ∑ u₁_rest : {j : Fin N // j ≠ i} → U,
          (Φ.kraus r_i v₁ u₁_i * Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest)) *
            star (Φ.kraus r_i v₂ u₂_i)) *
          (∏ j : {j : Fin N // j ≠ i},
            star (Φ.kraus (r_rest j) (g j) (u₂_rest j)) * Φ.kraus (r_rest j) (g j) (u₁_rest j)) := by
      intro g
      rw [← Equiv.sum_comp (restEquiv U N i).symm, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun u₂_i _ => ?_
      have h1 : ∀ u₂_rest : {j : Fin N // j ≠ i} → U,
          (∑ u₁ : Fin N → U,
            (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
              ((restEquiv V N i).symm (v₁, g) t) (u₁ t)) *
              Z u₁ ((restEquiv U N i).symm (u₂_i, u₂_rest))) *
            star (∏ t : Fin N, Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) t)
              ((restEquiv V N i).symm (v₂, g) t) ((restEquiv U N i).symm (u₂_i, u₂_rest) t)) =
          ∑ u₁_i : U, ∑ u₁_rest : {j : Fin N // j ≠ i} → U,
            (Φ.kraus r_i v₁ u₁_i * Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest)) *
              star (Φ.kraus r_i v₂ u₂_i)) *
            (∏ j : {j : Fin N // j ≠ i},
              star (Φ.kraus (r_rest j) (g j) (u₂_rest j)) * Φ.kraus (r_rest j) (g j) (u₁_rest j)) := by
        intro u₂_rest
        rw [← Equiv.sum_comp (restEquiv U N i).symm, Fintype.sum_prod_type, Finset.sum_mul]
        refine Finset.sum_congr rfl fun u₁_i _ => ?_
        rw [Finset.sum_mul]
        refine Finset.sum_congr rfl fun u₁_rest _ => ?_
        have hprod_split : ∀ (f : Fin N → ℂ),
            ∏ t : Fin N, f t = f i * ∏ j : {j : Fin N // j ≠ i}, f j.1 := by
          intro f
          rw [← Finset.mul_prod_erase Finset.univ f (Finset.mem_univ i)]
          congr 1
          rw [← Finset.prod_coe_sort (Finset.univ.erase i)]
          let eSub : {x // x ∈ Finset.univ.erase i} ≃ {j : Fin N // j ≠ i} :=
            Equiv.subtypeEquivRight fun x => by simp
          exact Fintype.prod_equiv eSub _ _ (fun _ => rfl)
        rw [hprod_split, hprod_split]
        simp only [restEquiv_symm_apply_self, star_mul', star_prod]
        have hne : ∀ j : {j : Fin N // j ≠ i},
            star (Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
              ((restEquiv V N i).symm (v₂, g) j.1) ((restEquiv U N i).symm (u₂_i, u₂_rest) j.1)) *
            Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
              ((restEquiv V N i).symm (v₁, g) j.1) ((restEquiv U N i).symm (u₁_i, u₁_rest) j.1) =
            star (Φ.kraus (r_rest j) (g j) (u₂_rest j)) * Φ.kraus (r_rest j) (g j) (u₁_rest j) := by
          intro ⟨j, hj⟩; simp [hj]
        have hne' :
            (∏ j : {j : Fin N // j ≠ i},
              Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
                ((restEquiv V N i).symm (v₁, g) j.1) ((restEquiv U N i).symm (u₁_i, u₁_rest) j.1)) *
            (∏ j : {j : Fin N // j ≠ i},
              star (Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
                ((restEquiv V N i).symm (v₂, g) j.1) ((restEquiv U N i).symm (u₂_i, u₂_rest) j.1))) =
            ∏ j : {j : Fin N // j ≠ i},
              star (Φ.kraus (r_rest j) (g j) (u₂_rest j)) * Φ.kraus (r_rest j) (g j) (u₁_rest j) := by
          rw [← Finset.prod_mul_distrib]
          refine Finset.prod_congr rfl fun j _ => ?_
          rw [mul_comm, hne j]
        calc
          _ = (Φ.kraus r_i v₁ u₁_i *
                Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest)) *
                star (Φ.kraus r_i v₂ u₂_i)) *
              ((∏ j : {j : Fin N // j ≠ i},
                Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
                  ((restEquiv V N i).symm (v₁, g) j.1) ((restEquiv U N i).symm (u₁_i, u₁_rest) j.1)) *
               (∏ j : {j : Fin N // j ≠ i},
                star (Φ.kraus ((restEquiv (Fin Φ.count) N i).symm (r_i, r_rest) j.1)
                  ((restEquiv V N i).symm (v₂, g) j.1) ((restEquiv U N i).symm (u₂_i, u₂_rest) j.1)))) := by ring
          _ = _ := by rw [hne']
      simp_rw [h1]
      rw [Finset.sum_comm]
    simp_rw [hsplit]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun u₂_i _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun u₁_i _ => ?_
    rw [Finset.sum_comm, Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun u₂_rest _ => ?_
    rw [Finset.sum_comm, Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun u₁_rest _ => ?_
    rw [← Finset.mul_sum]
    have hps := (Fintype.prod_sum fun (j : {j : Fin N // j ≠ i}) (v_j : V) =>
      star (Φ.kraus (r_rest j) v_j (u₂_rest j)) * Φ.kraus (r_rest j) v_j (u₁_rest j)).symm
    rw [hps]
    ring
  rw [Finset.sum_congr rfl fun r_rest _ => hbody r_rest]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun u₂_i _ => ?_
  rw [Finset.sum_comm]
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun u₁_i _ => ?_
  rw [← Finset.sum_mul, ← Finset.mul_sum]
  congr 1; congr 1
  dsimp only [S]
  rw [selectPort_apply]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun u₂_rest _ => ?_
  rw [Finset.sum_comm]
  have hinner_u : ∀ u₁_rest : {j : Fin N // j ≠ i} → U,
      ∑ r_rest : {j : Fin N // j ≠ i} → Fin Φ.count,
        Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest)) *
          ∏ j : {j : Fin N // j ≠ i}, ∑ v_j : V,
            star (Φ.kraus (r_rest j) v_j (u₂_rest j)) * Φ.kraus (r_rest j) v_j (u₁_rest j) =
      if u₂_rest = u₁_rest
      then Z ((restEquiv U N i).symm (u₁_i, u₁_rest)) ((restEquiv U N i).symm (u₂_i, u₂_rest))
      else 0 := by
    intro u₁_rest
    rw [← Finset.mul_sum]
    have hps := (Fintype.prod_sum fun (j : {j : Fin N // j ≠ i}) (r_j : Fin Φ.count) =>
      ∑ v_j : V, star (Φ.kraus r_j v_j (u₂_rest j)) * Φ.kraus r_j v_j (u₁_rest j)).symm
    rw [hps]
    have htp : ∀ j : {j : Fin N // j ≠ i},
        ∑ r_j : Fin Φ.count, ∑ v_j : V,
          star (Φ.kraus r_j v_j (u₂_rest j)) * Φ.kraus r_j v_j (u₁_rest j) =
        if u₂_rest j = u₁_rest j then 1 else 0 := by
      intro j
      have h := congrFun (congrFun Φ.tracePreserving (u₂_rest j)) (u₁_rest j)
      simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
    simp_rw [htp]
    by_cases h : u₂_rest = u₁_rest
    · subst h; simp
    · rw [ite_eq_right_iff.mpr (fun hc => absurd hc h)]
      obtain ⟨j, hj⟩ : ∃ j, u₂_rest j ≠ u₁_rest j := by
        by_contra hall; push Not at hall; exact h (funext hall)
      rw [Finset.prod_eq_zero (Finset.mem_univ j) (ite_eq_right_iff.mpr (fun hc => absurd hc hj)),
        mul_zero]
  rw [Finset.sum_congr rfl fun u₁_rest _ => hinner_u u₁_rest]
  rw [Finset.sum_eq_single u₂_rest]
  · simp
  · intro u₁_rest _ hne; simp [Ne.symm hne]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Tensoring `selectPort U N i` and `selectPort V N i` equals `selectPort (U × V) N i` (zipped). -/
lemma selectPort_tensor_selectPort {U V : Type}
    [DecidableEq U] [DecidableEq V] [Fintype U] [Fintype V]
    (N : ℕ) (i : Fin N) (Z : Square ((Fin N → U) × (Fin N → V))) :
    ((selectPort U N i).tensor (selectPort V N i)).apply Z =
      ((selectPort (U × V) N i).comp (Channel.ofEquiv (piProdEquiv N U V))).apply Z := by
  rw [Channel.comp_apply, Channel.ofEquiv_apply, Channel.tensor_eq_comp]
  have hleft : ∀ (W : Square ((Fin N → U) × V)),
      ((selectPort U N i).tensor (Channel.id V)).apply W =
        Matrix.of fun p q =>
          ∑ gU : {j : Fin N // j ≠ i} → U,
            W ((restEquiv U N i).symm (p.1, gU), p.2) ((restEquiv U N i).symm (q.1, gU), q.2) := by
    intro W
    rw [← amplify_channel_eq_tensor]
    ext ⟨u₁, v₁⟩ ⟨u₂, v₂⟩
    simp only [amplify, Matrix.of_apply]
    exact selectPort_apply N i _ u₁ u₂
  have hright : ∀ (W : Square ((Fin N → U) × (Fin N → V))),
      ((Channel.id (Fin N → U)).tensor (selectPort V N i)).apply W =
        Matrix.of fun p q =>
          ∑ gV : {j : Fin N // j ≠ i} → V,
            W (p.1, (restEquiv V N i).symm (p.2, gV)) (q.1, (restEquiv V N i).symm (q.2, gV)) := by
    intro W
    have hswap : ((Channel.id (Fin N → U)).tensor (selectPort V N i)).apply W =
        (((selectPort V N i).tensor (Channel.id (Fin N → U))).apply
          (W.submatrix Prod.swap Prod.swap)).submatrix Prod.swap Prod.swap := by
      rw [Channel.tensor_apply, Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ j : Fin (selectPort V N i).count, _ =
        Matrix.submatrix (∑ j : Fin (selectPort V N i).count, ∑ _ : Fin 1, _) Prod.swap Prod.swap
      simp only [Fin.sum_univ_one]
      ext ⟨f₁, v₁⟩ ⟨f₂, v₂⟩
      simp only [Matrix.submatrix_apply, Matrix.sum_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← Equiv.sum_comp (Equiv.prodComm (Fin N → V) (Fin N → U))]
      refine Finset.sum_congr rfl fun ⟨g₂, f₂'⟩ _ => ?_
      simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
      congr 1
      · rw [← Equiv.sum_comp (Equiv.prodComm (Fin N → V) (Fin N → U))]
        refine Finset.sum_congr rfl fun ⟨g₁, f₁'⟩ _ => ?_
        by_cases hf : f₁ = f₁' <;> simp [hf, mul_comm]
      · by_cases hf : f₂ = f₂' <;> simp [hf, mul_comm]
    rw [hswap, ← amplify_channel_eq_tensor]
    ext ⟨f₁, v₁⟩ ⟨f₂, v₂⟩
    simp only [Matrix.submatrix_apply, Prod.swap_prod_mk, amplify, Matrix.of_apply]
    exact selectPort_apply N i _ v₁ v₂
  rw [hleft, hright]
  ext ⟨u₁, v₁⟩ ⟨u₂, v₂⟩
  rw [selectPort_apply]
  simp only [Matrix.of_apply, Matrix.submatrix_apply]
  let e : ({j : Fin N // j ≠ i} → U) × ({j : Fin N // j ≠ i} → V) ≃ ({j : Fin N // j ≠ i} → U × V) :=
    { toFun := fun p j => (p.1 j, p.2 j)
      invFun := fun g => (fun j => (g j).1, fun j => (g j).2)
      left_inv := fun ⟨_, _⟩ => rfl
      right_inv := fun _ => rfl }
  rw [← Equiv.sum_comp e, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun gU _ => Finset.sum_congr rfl fun gV _ => ?_
  have hEq : ∀ (u : U) (v : V),
      (piProdEquiv N U V).symm ((restEquiv (U × V) N i).symm ((u, v), e (gU, gV))) =
        ((restEquiv U N i).symm (u, gU), (restEquiv V N i).symm (v, gV)) := by
    intro u v
    apply Prod.ext <;> funext j <;> (by_cases hj : j = i <;> simp [piProdEquiv, restEquiv, e, hj])
  rw [hEq u₁ v₁, hEq u₂ v₂]

/-- Copying a classical index `I` to both Alice and Bob synchronizes their classically controlled channels. -/
lemma classicalControl_tensor_copyClassical {I A₁ B₁ A₂ B₂ : Type}
    [DecidableEq I] [DecidableEq A₁] [DecidableEq A₂]
    [Fintype I] [Fintype A₁] [Fintype A₂] [Fintype B₁] [Fintype B₂]
    (F₁ : I → Channel A₁ B₁) (F₂ : I → Channel A₂ B₂)
    (Z : Square (I × (A₁ × A₂))) :
    ((Channel.classicalControl F₁).tensor (Channel.classicalControl F₂)).apply
      ((((Channel.copyClassical I).tensor (Channel.id (A₁ × A₂))).apply Z).submatrix
        swapMiddle swapMiddle) =
    (Channel.classicalControl (fun i => (F₁ i).tensor (F₂ i))).apply Z := by
  have hcopy : (((Channel.copyClassical I).tensor (Channel.id (A₁ × A₂))).apply Z) =
      Matrix.of fun p q =>
        if p.1.1 = p.1.2 ∧ q.1.1 = q.1.2 then Z (p.1.1, p.2) (q.1.1, q.2) else 0 := by
    rw [← amplify_channel_eq_tensor]
    ext ⟨⟨i₁, j₁⟩, a₁⟩ ⟨⟨i₂, j₂⟩, a₂⟩
    rw [amplify, Matrix.of_apply]
    change (Channel.copyClassical I).apply (Matrix.of fun a b => Z (a, a₁) (b, a₂)) (i₁, j₁) (i₂, j₂) = _
    simp only [Channel.copyClassical, Channel.ofIsometry_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.of_apply]
    rw [Finset.sum_eq_single i₂]
    · rw [Finset.sum_eq_single i₁]
      · by_cases h1 : i₁ = j₁ <;> by_cases h2 : i₂ = j₂ <;> simp [h1, h2, eq_comm]
      · intro i _ hi
        have hne : (i₁, j₁) ≠ (i, i) := fun hc => hi (Prod.mk.inj hc).1.symm
        simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro i _ hi
      have hne : (i₂, j₂) ≠ (i, i) := fun hc => hi (Prod.mk.inj hc).1.symm
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hcopy, Channel.tensor_apply, Channel.applyPair, Channel.classicalControl_apply]
  unfold Channel.classicalControl
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Σ i : I, Fin (F₁ i).count))]
  simp only [Equiv.symm_apply_apply]
  rw [Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hinner : ∀ r₁ : Fin (F₁ i).count,
      ∑ idx₂ : Fin (Fintype.card (Σ j : I, Fin (F₂ j).count)),
        Matrix.kronecker (classicalControlKraus F₁ ⟨i, r₁⟩)
          (classicalControlKraus F₂ ((Fintype.equivFin (Σ j : I, Fin (F₂ j).count)).symm idx₂)) *
          (Matrix.of fun p q =>
            if p.1.1 = p.1.2 ∧ q.1.1 = q.1.2 then Z (p.1.1, p.2) (q.1.1, q.2) else 0).submatrix
            swapMiddle swapMiddle *
        (Matrix.kronecker (classicalControlKraus F₁ ⟨i, r₁⟩)
          (classicalControlKraus F₂ ((Fintype.equivFin (Σ j : I, Fin (F₂ j).count)).symm idx₂)))ᴴ =
      ∑ r₂ : Fin (F₂ i).count,
        Matrix.kronecker ((F₁ i).kraus r₁) ((F₂ i).kraus r₂) *
          (Matrix.of fun a₁ a₂ => Z (i, a₁) (i, a₂)) *
        (Matrix.kronecker ((F₁ i).kraus r₁) ((F₂ i).kraus r₂))ᴴ := by
    intro r₁
    rw [← Equiv.sum_comp (Fintype.equivFin (Σ j : I, Fin (F₂ j).count))]
    simp only [Equiv.symm_apply_apply]
    rw [Fintype.sum_sigma, Finset.sum_eq_single i]
    · refine Finset.sum_congr rfl fun r₂ _ => ?_
      ext ⟨b₁, c₁⟩ ⟨b₂, c₂⟩
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
        Matrix.kroneckerMap_apply, classicalControlKraus, Matrix.of_apply,
        Matrix.submatrix_apply, swapMiddle]
      rw [Fintype.sum_prod_type]
      simp_rw [Fintype.sum_prod_type]
      rw [Finset.sum_eq_single i]
      · refine Finset.sum_congr rfl fun a₂₁ _ => ?_
        rw [Finset.sum_eq_single i]
        · refine Finset.sum_congr rfl fun a₂₂ _ => ?_
          congr 1
          · rw [Finset.sum_eq_single i]
            · refine Finset.sum_congr rfl fun a₁₁ _ => ?_
              rw [Finset.sum_eq_single i]
              · simp
              · intro j _ hj; refine Finset.sum_eq_zero fun a₁₂ _ => by simp [hj]
              · intro h; exact absurd (Finset.mem_univ _) h
            · intro j _ hj
              refine Finset.sum_eq_zero fun a₁₁ _ => Finset.sum_eq_zero fun j' _ =>
                Finset.sum_eq_zero fun a₁₂ _ => by simp [hj]
            · intro h; exact absurd (Finset.mem_univ _) h
          · simp
        · intro j _ hj; refine Finset.sum_eq_zero fun a₂₂ _ => by simp [hj]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro j _ hj
        refine Finset.sum_eq_zero fun a₂₁ _ => Finset.sum_eq_zero fun j' _ =>
          Finset.sum_eq_zero fun a₂₂ _ => by simp [hj]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro j _ hji
      refine Finset.sum_eq_zero fun r₂ _ => ?_
      ext ⟨b₁, c₁⟩ ⟨b₂, c₂⟩
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
        Matrix.kroneckerMap_apply, classicalControlKraus, Matrix.of_apply,
        Matrix.submatrix_apply, swapMiddle, Matrix.zero_apply]
      refine Finset.sum_eq_zero fun ⟨⟨i₂, a₂₁⟩, ⟨j₂, a₂₂⟩⟩ _ => ?_
      by_cases h2 : i₂ = i ∧ j₂ = j
      · rcases h2 with ⟨hi2, hj2⟩
        have hne : i₂ ≠ j₂ := by rw [hi2, hj2]; exact hji.symm
        have hz : ∑ p : (I × A₁) × (I × A₂),
            (if p.1.1 = i then (F₁ i).kraus r₁ b₁ p.1.2 else 0) *
              (if p.2.1 = j then (F₂ j).kraus r₂ c₁ p.2.2 else 0) *
              (if p.1.1 = p.2.1 ∧ i₂ = j₂ then Z (p.1.1, (p.1.2, p.2.2)) (i₂, (a₂₁, a₂₂)) else 0) = 0 := by
          refine Finset.sum_eq_zero fun p _ => by simp [hne]
        rw [hz, zero_mul]
      · have hzero : (if i₂ = i then (F₁ i).kraus r₁ b₂ a₂₁ else 0) *
            (if j₂ = j then (F₂ j).kraus r₂ c₂ a₂₂ else 0) = 0 := by
          by_cases hi2 : i₂ = i
          · have hj2 : j₂ ≠ j := fun hc => h2 ⟨hi2, hc⟩
            simp [hj2]
          · simp [hi2]
        rw [hzero, star_zero, mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [Finset.sum_congr rfl fun r₁ _ => hinner r₁, Channel.tensor_apply, Channel.applyPair]

/-! #### Unified Lifting Theorem: Alice-Only Protocol → Bipartite Protocol -/

/-- Helper: `Channel.tensor` respects extensional equality of `.apply`. -/
lemma Channel.tensor_congr {A B C D : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq C] [DecidableEq D]
    [Fintype A] [Fintype B] [Fintype C] [Fintype D]
    {Φ₁ Φ₂ : Channel A C} {Ψ₁ Ψ₂ : Channel B D}
    (hΦ : ∀ X, Φ₁.apply X = Φ₂.apply X) (hΨ : ∀ Y, Ψ₁.apply Y = Ψ₂.apply Y)
    (Z : Square (A × B)) :
    (Φ₁.tensor Ψ₁).apply Z = (Φ₂.tensor Ψ₂).apply Z := by
  rw [Channel.tensor_eq_comp Φ₁ Ψ₁, Channel.tensor_eq_comp Φ₂ Ψ₂]
  have hL : ∀ W : Square (A × D), (Φ₁.tensor (Channel.id D)).apply W = (Φ₂.tensor (Channel.id D)).apply W := by
    intro W
    rw [← amplify_channel_eq_tensor, ← amplify_channel_eq_tensor]
    ext ⟨c₁, d₁⟩ ⟨c₂, d₂⟩
    simp only [amplify]
    change Φ₁.apply (Matrix.of fun a b => W (a, d₁) (b, d₂)) c₁ c₂ =
      Φ₂.apply (Matrix.of fun a b => W (a, d₁) (b, d₂)) c₁ c₂
    rw [hΦ]
  have hR : ((Channel.id A).tensor Ψ₁).apply Z = ((Channel.id A).tensor Ψ₂).apply Z := by
    have hcomm : ∀ (Θ : Channel B D),
        ((Channel.id A).tensor Θ).apply Z =
          ((Channel.ofEquiv (Equiv.prodComm D A)).apply
            ((Θ.tensor (Channel.id A)).apply
              ((Channel.ofEquiv (Equiv.prodComm A B)).apply Z))) := by
      intro Θ
      rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ j : Fin Θ.count, _ =
        Matrix.submatrix (∑ j : Fin Θ.count, ∑ _ : Fin 1, _)
          (Equiv.prodComm D A).symm (Equiv.prodComm D A).symm
      simp only [Fin.sum_univ_one]
      ext ⟨a₁, d₁⟩ ⟨a₂, d₂⟩
      simp only [Matrix.submatrix_apply, Equiv.prodComm_symm, Equiv.prodComm_apply,
        Prod.swap_prod_mk, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
        Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← Equiv.sum_comp (Equiv.prodComm B A)]
      refine Finset.sum_congr rfl fun ⟨b₂, a₂'⟩ _ => ?_
      simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
      congr 1
      · rw [← Equiv.sum_comp (Equiv.prodComm B A)]
        refine Finset.sum_congr rfl fun ⟨b₁, a₁'⟩ _ => ?_
        by_cases ha : a₁ = a₁' <;> simp [ha, mul_comm]
      · by_cases ha : a₂ = a₂' <;> simp [ha, mul_comm]
    rw [hcomm Ψ₁, hcomm Ψ₂]
    congr 1
    rw [← amplify_channel_eq_tensor, ← amplify_channel_eq_tensor]
    ext ⟨d₁, a₁⟩ ⟨d₂, a₂⟩
    simp only [amplify]
    change Ψ₁.apply (Matrix.of fun a b => (Channel.ofEquiv (Equiv.prodComm A B)).apply Z (a, a₁) (b, a₂)) d₁ d₂ =
      Ψ₂.apply (Matrix.of fun a b => (Channel.ofEquiv (Equiv.prodComm A B)).apply Z (a, a₁) (b, a₂)) d₁ d₂
    rw [hΨ]
  rw [hR, hL]

/-- Helper: `(Φ₁ ⊗ id) ⊗ (Φ₂ ⊗ id)` equals `(Φ₁ ⊗ Φ₂) ⊗ (id ⊗ id)` under `swapMiddle`. -/
lemma Channel.tensor_swapMiddle_apply {A₁ A₂ B₁ B₂ C₁ C₂ D₁ D₂ : Type}
    [DecidableEq A₁] [DecidableEq A₂] [DecidableEq B₁] [DecidableEq B₂]
    [DecidableEq C₁] [DecidableEq C₂] [DecidableEq D₁] [DecidableEq D₂]
    [Fintype A₁] [Fintype A₂] [Fintype B₁] [Fintype B₂]
    [Fintype C₁] [Fintype C₂] [Fintype D₁] [Fintype D₂]
    (Φ₁ : Channel A₁ C₁) (Φ₂ : Channel A₂ C₂) (Ψ₁ : Channel B₁ D₁) (Ψ₂ : Channel B₂ D₂)
    (Z : Square ((A₁ × B₁) × (A₂ × B₂))) :
    ((Φ₁.tensor Ψ₁).tensor (Φ₂.tensor Ψ₂)).apply Z =
      (((Φ₁.tensor Φ₂).tensor (Ψ₁.tensor Ψ₂)).apply
        (Z.submatrix swapMiddle swapMiddle)).submatrix swapMiddle swapMiddle := by
  rw [Channel.tensor_apply, Channel.tensor_apply]
  unfold Channel.applyPair Channel.tensor
  dsimp only
  change ∑ k₁ : Fin (Φ₁.count * Ψ₁.count), ∑ k₂ : Fin (Φ₂.count * Ψ₂.count), _ =
    Matrix.submatrix (∑ k₁ : Fin (Φ₁.count * Φ₂.count), ∑ k₂ : Fin (Ψ₁.count * Ψ₂.count), _)
      swapMiddle swapMiddle
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type]
  have h1 : ∀ i₁ : Fin Φ₁.count, ∀ j₁ : Fin Ψ₁.count,
      ∑ k₂ : Fin (Φ₂.count * Ψ₂.count),
        Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Ψ₁.kraus j₁))
          (Matrix.kronecker (Φ₂.kraus (finProdFinEquiv.symm k₂).1) (Ψ₂.kraus (finProdFinEquiv.symm k₂).2)) * Z *
        (Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Ψ₁.kraus j₁))
          (Matrix.kronecker (Φ₂.kraus (finProdFinEquiv.symm k₂).1) (Ψ₂.kraus (finProdFinEquiv.symm k₂).2)))ᴴ =
      ∑ i₂ : Fin Φ₂.count, ∑ j₂ : Fin Ψ₂.count,
        Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Ψ₁.kraus j₁))
          (Matrix.kronecker (Φ₂.kraus i₂) (Ψ₂.kraus j₂)) * Z *
        (Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Ψ₁.kraus j₁))
          (Matrix.kronecker (Φ₂.kraus i₂) (Ψ₂.kraus j₂)))ᴴ := by
    intro i₁ j₁
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type]
  simp_rw [h1]
  rw [← Equiv.sum_comp finProdFinEquiv]
  simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type]
  have h2 : ∀ i₁ : Fin Φ₁.count, ∀ i₂ : Fin Φ₂.count,
      ∑ k₂ : Fin (Ψ₁.count * Ψ₂.count),
        Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))
          (Matrix.kronecker (Ψ₁.kraus (finProdFinEquiv.symm k₂).1) (Ψ₂.kraus (finProdFinEquiv.symm k₂).2)) *
          Z.submatrix swapMiddle swapMiddle *
        (Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))
          (Matrix.kronecker (Ψ₁.kraus (finProdFinEquiv.symm k₂).1) (Ψ₂.kraus (finProdFinEquiv.symm k₂).2)))ᴴ =
      ∑ j₁ : Fin Ψ₁.count, ∑ j₂ : Fin Ψ₂.count,
        Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))
          (Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂)) *
          Z.submatrix swapMiddle swapMiddle *
        (Matrix.kronecker (Matrix.kronecker (Φ₁.kraus i₁) (Φ₂.kraus i₂))
          (Matrix.kronecker (Ψ₁.kraus j₁) (Ψ₂.kraus j₂)))ᴴ := by
    intro i₁ i₂
    rw [← Equiv.sum_comp finProdFinEquiv]
    simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type]
  simp_rw [h2]
  ext ⟨⟨c₁, d₁⟩, ⟨c₂, d₂⟩⟩ ⟨⟨c₁', d₁'⟩, ⟨c₂', d₂'⟩⟩
  simp only [Matrix.submatrix_apply, Matrix.sum_apply, swapMiddle]
  refine Finset.sum_congr rfl fun i₁ _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i₂ _ => Finset.sum_congr rfl fun j₁ _ =>
    Finset.sum_congr rfl fun j₂ _ => ?_
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
    Matrix.kroneckerMap_apply, Matrix.submatrix_apply, swapMiddle]
  rw [← Equiv.sum_comp (swapMiddleEquiv A₁ A₂ B₁ B₂)]
  refine Finset.sum_congr rfl fun ⟨⟨a₁', a₂'⟩, ⟨b₁', b₂'⟩⟩ _ => ?_
  simp only [swapMiddleEquiv, Equiv.coe_fn_mk, swapMiddle]
  have hL :
      ∑ x : (A₁ × B₁) × A₂ × B₂,
        Φ₁.kraus i₁ c₁ x.1.1 * Ψ₁.kraus j₁ d₁ x.1.2 * (Φ₂.kraus i₂ c₂ x.2.1 * Ψ₂.kraus j₂ d₂ x.2.2) *
          Z x ((a₁', b₁'), (a₂', b₂')) =
      ∑ x : (A₁ × A₂) × B₁ × B₂,
        Φ₁.kraus i₁ c₁ x.1.1 * Φ₂.kraus i₂ c₂ x.1.2 * (Ψ₁.kraus j₁ d₁ x.2.1 * Ψ₂.kraus j₂ d₂ x.2.2) *
          Z ((x.1.1, x.2.1), (x.1.2, x.2.2)) ((a₁', b₁'), (a₂', b₂')) := by
    rw [← Equiv.sum_comp (swapMiddleEquiv A₁ A₂ B₁ B₂)]
    refine Finset.sum_congr rfl fun ⟨⟨a₁, a₂⟩, ⟨b₁, b₂⟩⟩ _ => by
      simp only [swapMiddleEquiv, Equiv.coe_fn_mk, swapMiddle]; ring
  rw [hL]
  simp only [star_mul']
  ring

/-! #### Unified Lifting Theorem: Alice-Only Protocol → Bipartite Protocol -/

/-- Extra bipartite entangled resource for lifting an Alice-only protocol to bipartite inputs:
1 Bell pair of dim `|A|` + `N` PBT Bell pairs of dim `|A × B|`. -/
def liftExtraState (A B : Type) [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B] (N : ℕ) :
    Square ((A × (Fin N → A × B)) × (A × (Fin N → A × B))) :=
  (Matrix.kronecker (maxEntState A) (maxEntState (Fin N → A × B))).submatrix swapMiddle swapMiddle

lemma isState_liftExtraState (A B : Type) [Fintype A] [Fintype B]
    [DecidableEq A] [DecidableEq B] [Nonempty A] [Nonempty B] (N : ℕ) :
    IsState (liftExtraState A B N) :=
  isState_submatrix_equiv (swapMiddleEquiv A (Fin N → A × B) A (Fin N → A × B))
    (isState_kronecker (isState_maxEntState A) (isState_maxEntState (Fin N → A × B)))

/-- Pauli correction unitary `P_k ⊗ I_B` as a `Channel (A × B) (A × B)`. -/
def pauliCorrChannel (A B : Type) [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    [Nonempty A] (k : Fin (Fintype.card A) × Fin (Fintype.card A)) : Channel (A × B) (A × B) :=
  Channel.ofIsometry (Matrix.kronecker (weylPauli A k) (1 : Square B)) (by
    show (Matrix.kroneckerMap (· * ·) (weylPauli A k) (1 : Square B))ᴴ *
      Matrix.kroneckerMap (· * ·) (weylPauli A k) (1 : Square B) = 1
    rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul,
      weylPauli_conjTranspose_mul_self, Matrix.conjTranspose_one, Matrix.mul_one,
      Matrix.one_kronecker_one])

/-- Core Alice Bell-measurement + Pauli-correction channel (independent of `L₀, p_alice`). -/
def liftAliceCore (A B : Type) [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    [Nonempty A] (N : ℕ) :
    Channel (A × (A × (Fin N → A × B))) (Fin N → A × B) :=
  (Channel.classicalControl fun k => (pauliCorrChannel A B k).tensorPow N).comp <|
    ((bellMeasure A).tensor (Channel.id (Fin N → A × B))).comp <|
      Channel.ofEquiv (Equiv.prodAssoc A A (Fin N → A × B)).symm

def liftBobCoreEquiv (A B : Type) (N : ℕ) :
    B × (A × (Fin N → A × B)) ≃ (A × B) × (Fin N → A × B) where
  toFun := fun p => ((p.2.1, p.1), p.2.2)
  invFun := fun q => (q.1.2, (q.1.1, q.2))
  left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨⟨_, _⟩, _⟩ => rfl

/-- Core Bob PBT-measurement channel (independent of `R₀, p_alice`). -/
def liftBobCore (A B : Type) [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    [Nonempty A] [Nonempty B] (N : ℕ) (hN : 0 < N) :
    Channel (B × (A × (Fin N → A × B))) (Fin N) :=
  (pbtBobChannel (A × B) N hN).comp (Channel.ofEquiv (liftBobCoreEquiv A B N))

/-- Exact action of `liftAliceCore ⊗ liftBobCore` on `X` and `liftExtraState A B N`:
produces the uniform average over `k` of `(id_{Fin N} ⊗ (P_k ⊗ I)^{⊗ N})` applied to the
pre-port-selection PBT state on `(P_kᴴ ⊗ I) X (P_k ⊗ I)`. -/
lemma liftCore_apply (A B : Type) [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    [Nonempty A] [Nonempty B] (N : ℕ) (hN : 0 < N) (X : Square (A × B)) :
    (((liftAliceCore A B N).tensor (liftBobCore A B N hN)).apply
      ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)).submatrix
      Prod.swap Prod.swap =
    (((Fintype.card A : ℂ) ^ 2)⁻¹) •
      ∑ k : Fin (Fintype.card A) × Fin (Fintype.card A),
        ((Channel.id (Fin N)).tensor ((pauliCorrChannel A B k).tensorPow N)).apply
          (((pbtBobChannel (A × B) N hN).tensor (Channel.id (Fin N → A × B))).apply
            ((Matrix.kronecker
                (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) * X *
                  Matrix.kronecker (weylPauli A k) (1 : Square B))
                (maxEntState (Fin N → A × B))).submatrix
              (pbtReindex (A × B) N).symm (pbtReindex (A × B) N).symm)) := by
  -- Factor `liftAliceCore = (classicalControl P_k^{⊗N}) ∘ ((bellMeasure A ⊗ id) ∘ assoc⁻¹)`
  -- and `liftBobCore = (pbtBobChannel ∘ ofEquiv) ∘ id`!
  let bellStep : Channel (A × (A × (Fin N → A × B)))
      ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B)) :=
    ((bellMeasure A).tensor (Channel.id (Fin N → A × B))).comp
      (Channel.ofEquiv (Equiv.prodAssoc A A (Fin N → A × B)).symm)
  let corrStep : Channel ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B))
      (Fin N → A × B) :=
    Channel.classicalControl fun k => (pauliCorrChannel A B k).tensorPow N
  have hSplit :
      ((liftAliceCore A B N).tensor (liftBobCore A B N hN)).apply
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle) =
      (corrStep.tensor (Channel.id (Fin N))).apply
        (((Channel.id ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B))).tensor
            (liftBobCore A B N hN)).apply
          ((bellStep.tensor (Channel.id (B × (A × (Fin N → A × B))))).apply
            ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle))) := by
    have h1 : ((liftAliceCore A B N).tensor (liftBobCore A B N hN)).apply
          ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle) =
        ((corrStep.comp bellStep).tensor ((Channel.id (Fin N)).comp (liftBobCore A B N hN))).apply
          ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle) :=
      Channel.tensor_congr (fun _ => rfl) (fun Y => by rw [Channel.comp_apply, Channel.id_apply]) _
    rw [h1, Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_eq_comp bellStep]
    have h2 : ((bellStep.tensor (liftBobCore A B N hN)).apply
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)) =
      (((Channel.id _).tensor (liftBobCore A B N hN)).apply
        ((bellStep.tensor (Channel.id _)).apply
          ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle))) := by
      have hc1 := Channel.tensor_comp_apply
        (Channel.id ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B))) bellStep
        (liftBobCore A B N hN) (Channel.id (B × (A × (Fin N → A × B))))
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)
      rw [Channel.comp_apply] at hc1
      rw [← hc1]
      exact Channel.tensor_congr
        (fun Y => ((Channel.comp_apply _ _ Y).trans (Channel.id_apply _)).symm)
        (fun Y => ((Channel.comp_apply _ _ Y).trans (by rw [Channel.id_apply])).symm) _
    rw [← Channel.tensor_eq_comp bellStep, h2]
  rw [hSplit]
  -- Evaluate `corrStep ⊗ id_{Fin N}` on any matrix `M` as `∑ k, ((P_k^{⊗ N}) ⊗ id) (block_k M)`!
  set M_bob := ((Channel.id ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B))).tensor
      (liftBobCore A B N hN)).apply
    ((bellStep.tensor (Channel.id (B × (A × (Fin N → A × B))))).apply
      ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle))
  have hcorr : ((corrStep.tensor (Channel.id (Fin N))).apply M_bob).submatrix Prod.swap Prod.swap =
      ∑ k : Fin (Fintype.card A) × Fin (Fintype.card A),
        ((Channel.id (Fin N)).tensor ((pauliCorrChannel A B k).tensorPow N)).apply
          (Matrix.of fun q₁ q₂ => M_bob ((k, q₁.2), q₁.1) ((k, q₂.2), q₂.1)) := by
    rw [← amplify_channel_eq_tensor]
    ext ⟨i₁, p₁⟩ ⟨i₂, p₂⟩
    simp only [Matrix.submatrix_apply, Prod.swap_prod_mk, amplify, corrStep, Matrix.sum_apply]
    change (Channel.classicalControl fun k => (pauliCorrChannel A B k).tensorPow N).apply
      (Matrix.of fun a b => M_bob (a, i₁) (b, i₂)) p₁ p₂ = _
    rw [Channel.classicalControl_apply, Matrix.sum_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    have hswap_id : ∀ (Θ : Channel (Fin N → A × B) (Fin N → A × B))
        (W : Square (Fin N × (Fin N → A × B))),
        ((Channel.id (Fin N)).tensor Θ).apply W (i₁, p₁) (i₂, p₂) =
        Θ.apply (Matrix.of fun u v => W (i₁, u) (i₂, v)) p₁ p₂ := by
      intro Θ W
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change (∑ _ : Fin 1, ∑ r : Fin Θ.count,
        Matrix.kronecker (1 : Square (Fin N)) (Θ.kraus r) * W *
          (Matrix.kronecker (1 : Square (Fin N)) (Θ.kraus r))ᴴ) (i₁, p₁) (i₂, p₂) = _
      simp only [Fin.sum_univ_one, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Matrix.of_apply]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [Fintype.sum_prod_type, Finset.sum_eq_single i₂]
      · simp only [↓reduceIte, one_mul]
        refine Finset.sum_congr rfl fun u₂ _ => ?_
        congr 1
        rw [Fintype.sum_prod_type, Finset.sum_eq_single i₁]
        · simp
        · intro j _ hj; refine Finset.sum_eq_zero fun u₁ _ => by simp [Ne.symm hj]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro j _ hj; refine Finset.sum_eq_zero fun u₂ _ => by simp [Ne.symm hj]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hswap_id]
    rfl
  rw [hcorr, Finset.smul_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [← channel_apply_smul]
  congr 1
  -- Now show `Matrix.of fun q₁ q₂ => M_bob ((k, q₁.2), q₁.1) ((k, q₂.2), q₂.1)` equals
  -- `((card A)^2)⁻¹ • ((pbtBobChannel ⊗ id) (X_k ⊗ maxEntState reindexed))`!
  -- First compute the `k`-block after `bellStep ⊗ id`!
  set M_bell := (bellStep.tensor (Channel.id (B × (A × (Fin N → A × B))))).apply
    ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)
  have hM_bob_entry :
      Matrix.of (fun q₁ q₂ : Fin N × (Fin N → A × B) => M_bob ((k, q₁.2), q₁.1) ((k, q₂.2), q₂.1)) =
      ((pbtBobChannel (A × B) N hN).tensor (Channel.id (Fin N → A × B))).apply
        (Matrix.of fun r₁ r₂ : ((A × B) × (Fin N → A × B)) × (Fin N → A × B) =>
          M_bell ((k, r₁.2), (liftBobCoreEquiv A B N).symm r₁.1)
            ((k, r₂.2), (liftBobCoreEquiv A B N).symm r₂.1)) := by
    have hM_bob_slice : ∀ (p₁ p₂ : Fin N → A × B) (i₁ i₂ : Fin N),
        M_bob ((k, p₁), i₁) ((k, p₂), i₂) =
        (liftBobCore A B N hN).apply
          (Matrix.of fun b₁ b₂ => M_bell ((k, p₁), b₁) ((k, p₂), b₂)) i₁ i₂ := by
      intro p₁ p₂ i₁ i₂
      change ((Channel.id _).tensor (liftBobCore A B N hN)).apply M_bell ((k, p₁), i₁) ((k, p₂), i₂) = _
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change (∑ _ : Fin 1, ∑ r : Fin (liftBobCore A B N hN).count,
        Matrix.kronecker (1 : Square ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B)))
          ((liftBobCore A B N hN).kraus r) * M_bell *
          (Matrix.kronecker (1 : Square ((Fin (Fintype.card A) × Fin (Fintype.card A)) × (Fin N → A × B)))
            ((liftBobCore A B N hN).kraus r))ᴴ) ((k, p₁), i₁) ((k, p₂), i₂) = _
      simp only [Fin.sum_univ_one, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Matrix.of_apply]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [Fintype.sum_prod_type, Finset.sum_eq_single (k, p₂)]
      · simp only [↓reduceIte, one_mul]
        refine Finset.sum_congr rfl fun b₂ _ => ?_
        congr 1
        rw [Fintype.sum_prod_type, Finset.sum_eq_single (k, p₁)]
        · simp
        · intro u _ hu; refine Finset.sum_eq_zero fun b₁ _ => by simp [Ne.symm hu]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro u _ hu; refine Finset.sum_eq_zero fun b₂ _ => by simp [Ne.symm hu]
      · intro h; exact absurd (Finset.mem_univ _) h
    ext ⟨i₁, p₁⟩ ⟨i₂, p₂⟩
    rw [Matrix.of_apply, hM_bob_slice, ← amplify_channel_eq_tensor]
    simp only [amplify, liftBobCore, Channel.comp_apply, Channel.ofEquiv_apply]
    rfl
  rw [hM_bob_entry, ← channel_apply_smul]
  congr 1
  -- Finally, evaluate the `k`-block of `M_bell` directly via `bellTeleport_block`!
  let e_ref : ((Fin N → A × B) × (B × (A × (Fin N → A × B)))) ≃
      A × (B × ((Fin N → A × B) × (Fin N → A × B))) :=
    { toFun := fun p => (p.2.2.1, (p.2.1, (p.1, p.2.2.2)))
      invFun := fun q => (q.2.2.1, (q.2.1, (q.1, q.2.2.2)))
      left_inv := fun ⟨_, ⟨_, ⟨_, _⟩⟩⟩ => rfl
      right_inv := fun ⟨_, ⟨_, ⟨_, _⟩⟩⟩ => rfl }
  have hbell_entry : ∀ (r₁ r₂ : ((A × B) × (Fin N → A × B)) × (Fin N → A × B)),
      M_bell ((k, r₁.2), (liftBobCoreEquiv A B N).symm r₁.1)
        ((k, r₂.2), (liftBobCoreEquiv A B N).symm r₂.1) =
      (((bellMeasure A).tensor (Channel.id (A × (B × ((Fin N → A × B) × (Fin N → A × B)))))).apply
        ((Matrix.kronecker
            ((Matrix.kronecker X (maxEntState (Fin N → A × B))).submatrix
              (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm
              (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm)
            (maxEntState A)).submatrix
          (bellReindex A (B × ((Fin N → A × B) × (Fin N → A × B)))).symm
          (bellReindex A (B × ((Fin N → A × B) × (Fin N → A × B)))).symm))
        (k, (r₁.1.1.1, (r₁.1.1.2, (r₁.2, r₁.1.2))))
        (k, (r₂.1.1.1, (r₂.1.1.2, (r₂.2, r₂.1.2)))) := by
    intro ⟨⟨⟨eB₁, b₁⟩, pB₁⟩, pA₁⟩ ⟨⟨⟨eB₂, b₂⟩, pB₂⟩, pA₂⟩
    dsimp only [M_bell]
    rw [← amplify_channel_eq_tensor, ← amplify_channel_eq_tensor]
    simp only [amplify]
    change bellStep.apply
      (Matrix.of fun a b =>
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)
          (a, (liftBobCoreEquiv A B N).symm ((eB₁, b₁), pB₁))
          (b, (liftBobCoreEquiv A B N).symm ((eB₂, b₂), pB₂))) (k, pA₁) (k, pA₂) =
      (bellMeasure A).apply
        (Matrix.of fun a b =>
          ((Matrix.kronecker
              ((Matrix.kronecker X (maxEntState (Fin N → A × B))).submatrix
                (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm
                (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm)
              (maxEntState A)).submatrix
            (bellReindex A (B × ((Fin N → A × B) × (Fin N → A × B)))).symm
            (bellReindex A (B × ((Fin N → A × B) × (Fin N → A × B)))).symm)
            (a, (eB₁, (b₁, (pA₁, pB₁)))) (b, (eB₂, (b₂, (pA₂, pB₂))))) k k
    dsimp only [bellStep]
    rw [Channel.comp_apply, Channel.ofEquiv_apply, ← amplify_channel_eq_tensor]
    simp only [amplify]
    change (bellMeasure A).apply (Matrix.of fun a b => _) k k = (bellMeasure A).apply (Matrix.of fun a b => _) k k
    congr 1
    ext ⟨a₁, eA₁⟩ ⟨a₂, eA₂⟩
    simp only [Matrix.of_apply, Matrix.submatrix_apply, Equiv.prodAssoc_symm_apply, Equiv.symm_symm,
      Equiv.prodAssoc_apply, swapMiddle, liftExtraState, liftBobCoreEquiv, Equiv.coe_fn_symm_mk,
      bellReindex, Matrix.kronecker, Matrix.kroneckerMap_apply]
    ring
  ext ⟨⟨⟨eB₁, b₁⟩, pB₁⟩, pA₁⟩ ⟨⟨⟨eB₂, b₂⟩, pB₂⟩, pA₂⟩
  rw [Matrix.of_apply, hbell_entry]
  have hbt := congrFun (congrFun (bellTeleport_block
    ((Matrix.kronecker X (maxEntState (Fin N → A × B))).submatrix
      (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm
      (Equiv.prodAssoc A B ((Fin N → A × B) × (Fin N → A × B))).symm) k)
    (eB₁, (b₁, (pA₁, pB₁)))) (eB₂, (b₂, (pA₂, pB₂)))
  simp only [Matrix.of_apply] at hbt
  rw [hbt]
  simp only [Matrix.smul_apply, smul_eq_mul, Matrix.submatrix_apply, pbtReindex,
    Equiv.coe_fn_symm_mk, Equiv.prodAssoc_symm_apply, Matrix.kronecker, Matrix.kroneckerMap_apply,
    Matrix.mul_apply, Matrix.one_apply]
  congr 1
  -- Evaluate `(P_kᴴ ⊗ 1_{B × (P_A × P_B)}) * (X ⊗ Ω_P) * (P_k ⊗ 1)` = `((P_kᴴ ⊗ 1_B) * X * (P_k ⊗ 1_B)) ⊗ Ω_P`!
  rw [Fintype.sum_prod_type_right, Finset.sum_eq_single (b₂, (pA₂, pB₂))]
  · simp only [↓reduceIte, mul_one]
    have hL :
        ∑ a₂ : A,
          (∑ p : A × (B × ((Fin N → A × B) × (Fin N → A × B))),
            (weylPauli A k)ᴴ eB₁ p.1 * (if (b₁, (pA₁, pB₁)) = p.2 then 1 else 0) *
              (X (p.1, p.2.1) (a₂, b₂) * maxEntState (Fin N → A × B) p.2.2 (pA₂, pB₂))) *
          weylPauli A k a₂ eB₂ =
        (∑ a₂ : A, (∑ a₁ : A, (weylPauli A k)ᴴ eB₁ a₁ * X (a₁, b₁) (a₂, b₂)) * weylPauli A k a₂ eB₂) *
          maxEntState (Fin N → A × B) (pA₁, pB₁) (pA₂, pB₂) := by
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun a₂ _ => ?_
      rw [Fintype.sum_prod_type_right, Finset.sum_eq_single (b₁, (pA₁, pB₁))]
      · simp only [↓reduceIte, mul_one, Finset.sum_mul]
        refine Finset.sum_congr rfl fun a₁ _ => by ring
      · intro q _ hq; refine Finset.sum_eq_zero fun a₁ _ => by simp [Ne.symm hq]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hL]
    congr 1
    rw [Fintype.sum_prod_type_right, Finset.sum_eq_single b₂]
    · simp only [↓reduceIte, mul_one]
      refine Finset.sum_congr rfl fun a₂ _ => ?_
      congr 1
      rw [Fintype.sum_prod_type_right, Finset.sum_eq_single b₁]
      · simp
      · intro b _ hb; refine Finset.sum_eq_zero fun a₁ _ => by simp [Ne.symm hb]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro b _ hb; refine Finset.sum_eq_zero fun a₂ _ => by simp [hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro q _ hq; refine Finset.sum_eq_zero fun a₂ _ => by simp [hq]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Reindexing equivalences for `liftAliceOnlyToBipartite`. -/
def liftAliceSplitEquiv (A B L₀ : Type) (N : ℕ) :
    A × ((Fin N → L₀) × (A × (Fin N → A × B))) ≃
      (A × (A × (Fin N → A × B))) × (Fin N → L₀) where
  toFun := fun p => ((p.1, p.2.2), p.2.1)
  invFun := fun q => (q.1.1, (q.2, q.1.2))
  left_inv := fun ⟨_, ⟨_, ⟨_, _⟩⟩⟩ => rfl
  right_inv := fun ⟨⟨_, ⟨_, _⟩⟩, _⟩ => rfl

def liftBobSplitEquiv (A B R₀ : Type) (N : ℕ) :
    B × ((Fin N → R₀) × (A × (Fin N → A × B))) ≃
      (B × (A × (Fin N → A × B))) × (Fin N → R₀) where
  toFun := fun p => ((p.1, p.2.2), p.2.1)
  invFun := fun q => (q.1.1, (q.2, q.1.2))
  left_inv := fun ⟨_, ⟨_, ⟨_, _⟩⟩⟩ => rfl
  right_inv := fun ⟨⟨_, ⟨_, _⟩⟩, _⟩ => rfl

def liftLastAliceEquiv (KA SB : Type) (N : ℕ) :
    (Fin N → KA) × (Fin N × (Fin N → SB)) ≃ Fin N × (Fin N → KA × SB) where
  toFun := fun p => (p.2.1, fun t => (p.1 t, p.2.2 t))
  invFun := fun q => (fun t => (q.2 t).1, (q.1, fun t => (q.2 t).2))
  left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨_, _⟩ => rfl

def liftLastBobEquiv (SA KB : Type) (N : ℕ) :
    (Fin N → SA) × (Fin N × (Fin N → KB)) ≃ Fin N × (Fin N → SA × KB) where
  toFun := fun p => (p.2.1, fun t => (p.1 t, p.2.2 t))
  invFun := fun q => (fun t => (q.2 t).1, (q.1, fun t => (q.2 t).2))
  left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨_, _⟩ => rfl

def liftAliceHead (A B L₀ : Type) [Fintype A] [Fintype B] [Fintype L₀]
    [DecidableEq A] [DecidableEq B] [DecidableEq L₀] [Nonempty A] (N : ℕ) :
    Channel (A × ((Fin N → L₀) × (A × (Fin N → A × B)))) ((Fin N → A × B) × (Fin N → L₀)) :=
  ((liftAliceCore A B N).tensor (Channel.id (Fin N → L₀))).comp
    (Channel.ofEquiv (liftAliceSplitEquiv A B L₀ N))

def liftAliceTail {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀) (N : ℕ) (x : Bits n) :
    Channel ((Fin N → A × B) × (Fin N → L₀)) ((Fin N → p_alice.KA) × (Fin N → p_alice.SA)) :=
  (Channel.ofEquiv (piProdEquiv N p_alice.KA p_alice.SA).symm).comp <|
    ((p_alice.firstAlice x).tensorPow N).comp <|
      Channel.ofEquiv (piProdEquiv N (A × B) L₀)

def liftBobSingle {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀) (y : Bits n) :
    Channel R₀ (p_alice.SB × p_alice.KB) :=
  (p_alice.firstBob y).comp (Channel.ofEquiv (Equiv.uniqueProd R₀ (Fin 1)).symm)

def liftBobHead (A B R₀ : Type) [Fintype A] [Fintype B] [Fintype R₀]
    [DecidableEq A] [DecidableEq B] [DecidableEq R₀] [Nonempty A] [Nonempty B]
    (N : ℕ) (hN : 0 < N) :
    Channel (B × ((Fin N → R₀) × (A × (Fin N → A × B)))) (Fin N × (Fin N → R₀)) :=
  ((liftBobCore A B N hN).tensor (Channel.id (Fin N → R₀))).comp
    (Channel.ofEquiv (liftBobSplitEquiv A B R₀ N))

def liftBobTail {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀) (N : ℕ) (y : Bits n) :
    Channel (Fin N × (Fin N → R₀))
      ((Fin N × (Fin N → p_alice.SB)) × (Fin N × (Fin N → p_alice.KB))) :=
  (Channel.ofEquiv (swapMiddleEquiv (Fin N) (Fin N) (Fin N → p_alice.SB) (Fin N → p_alice.KB))).comp <|
    ((Channel.copyClassical (Fin N)).tensor
      ((Channel.ofEquiv (piProdEquiv N p_alice.SB p_alice.KB).symm).comp ((liftBobSingle p_alice y).tensorPow N)))

def liftLastAlice {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀) (N : ℕ) (x y : Bits n) :
    Channel ((Fin N → p_alice.KA) × (Fin N × (Fin N → p_alice.SB))) AOut :=
  (Channel.classicalControl fun i =>
    (p_alice.lastAlice x y).comp (selectPort (p_alice.KA × p_alice.SB) N i)).comp <|
    Channel.ofEquiv (liftLastAliceEquiv p_alice.KA p_alice.SB N)

def liftLastBob {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀) (N : ℕ) (x y : Bits n) :
    Channel ((Fin N → p_alice.SA) × (Fin N × (Fin N → p_alice.KB))) BOut :=
  (Channel.classicalControl fun i =>
    (p_alice.lastBob x y).comp (selectPort (p_alice.SA × p_alice.KB) N i)).comp <|
    Channel.ofEquiv (liftLastBobEquiv p_alice.SA p_alice.KB N)

/-- Unified lifting construction: converts ANY 1-round Alice-only protocol `p_alice`
(taking `(A × B, Fin 1)` with resource `σ` on `L₀ × R₀`) into a 1-round bipartite protocol
(taking `(A, B)` with `N` copies of `σ` plus `liftExtraState A B N`).
Used BOTH to construct Beigi-König NLQC for unitaries AND for Step 5! -/
def liftAliceOnlyToBipartite {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    [Nonempty A] [Nonempty B] [Nonempty L₀] [Nonempty R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (N : ℕ) (hN : 0 < N) :
    GenProtocol n A B AOut BOut
      ((Fin N → L₀) × (A × (Fin N → A × B)))
      ((Fin N → R₀) × (A × (Fin N → A × B))) where
  KA := Fin N → p_alice.KA
  SA := Fin N → p_alice.SA
  KB := Fin N × (Fin N → p_alice.KB)
  SB := Fin N × (Fin N → p_alice.SB)
  neKB := ⟨(⟨0, hN⟩, fun _ => Classical.arbitrary _)⟩
  neSB := ⟨(⟨0, hN⟩, fun _ => Classical.arbitrary _)⟩
  firstAlice := fun x => (liftAliceTail p_alice N x).comp (liftAliceHead A B L₀ N)
  firstBob := fun y => (liftBobTail p_alice N y).comp (liftBobHead A B R₀ N hN)
  lastAlice := fun x y => liftLastAlice p_alice N x y
  lastBob := fun x y => liftLastBob p_alice N x y

/-- Effective channel of an Alice-only `GenProtocol` on input `Q = A × B`. -/
def aliceOnlyChannel {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (σ : Square (L₀ × R₀)) (hσ : IsState σ) (x y : Bits n) :
    Channel (A × B) (AOut × BOut) :=
  (p_alice.toChannel σ hσ x y).comp (Channel.ofEquiv (Equiv.prodUnique (A × B) (Fin 1)).symm)

lemma aliceOnlyChannel_apply {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (σ : Square (L₀ × R₀)) (hσ : IsState σ) (x y : Bits n) (Q : Square (A × B)) :
    (aliceOnlyChannel p_alice σ hσ x y).apply Q =
      p_alice.apply σ x y (Matrix.kronecker Q (1 : Square (Fin 1))) := by
  rw [aliceOnlyChannel, Channel.comp_apply, GenProtocol.toChannel_apply, Channel.ofEquiv_apply]
  congr 1
  ext ⟨q₁, u₁⟩ ⟨q₂, u₂⟩
  simp [Fin.eq_zero u₁, Fin.eq_zero u₂, Matrix.kronecker, Matrix.kroneckerMap_apply]

/-- Combined resource state for `liftAliceOnlyToBipartite`. -/
def liftResource {A B L₀ R₀ : Type}
    [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B]
    (σ : Square (L₀ × R₀)) (N : ℕ) :
    Square (((Fin N → L₀) × (A × (Fin N → A × B))) × ((Fin N → R₀) × (A × (Fin N → A × B)))) :=
  (Matrix.kronecker (tensorPowState σ N) (liftExtraState A B N)).submatrix swapMiddle swapMiddle

private lemma liftHead_apply {A B L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype L₀] [Fintype R₀]
    [Nonempty A] [Nonempty B]
    (σ : Square (L₀ × R₀)) (N : ℕ) (hN : 0 < N) (X : Square (A × B)) :
    ((liftAliceHead A B L₀ N).tensor (liftBobHead A B R₀ N hN)).apply
      ((Matrix.kronecker X (liftResource σ N)).submatrix swapMiddle swapMiddle) =
    (Matrix.kronecker
      (((liftAliceCore A B N).tensor (liftBobCore A B N hN)).apply
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle))
      (tensorPowState σ N)).submatrix swapMiddle swapMiddle := by
  dsimp only [liftAliceHead, liftBobHead]
  rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply,
    Channel.ofEquiv_apply, Channel.tensor_swapMiddle_apply]
  congr 1
  have hInp :
      (((Matrix.kronecker X (liftResource σ N)).submatrix swapMiddle swapMiddle).submatrix
        (Equiv.prodCongr (liftAliceSplitEquiv A B L₀ N) (liftBobSplitEquiv A B R₀ N)).symm
        (Equiv.prodCongr (liftAliceSplitEquiv A B L₀ N) (liftBobSplitEquiv A B R₀ N)).symm).submatrix
        swapMiddle swapMiddle =
      Matrix.kronecker
        ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)
        (tensorPowState σ N) := by
    ext ⟨⟨⟨a₁, eA₁⟩, ⟨b₁, eB₁⟩⟩, ⟨l₁, r₁⟩⟩ ⟨⟨⟨a₂, eA₂⟩, ⟨b₂, eB₂⟩⟩, ⟨l₂, r₂⟩⟩
    simp only [Matrix.submatrix_apply, swapMiddle, Equiv.prodCongr_symm, Equiv.prodCongr_apply,
      Prod.map_apply, liftAliceSplitEquiv, liftBobSplitEquiv, Equiv.coe_fn_symm_mk, liftResource,
      Matrix.kronecker, Matrix.kroneckerMap_apply]
    ring
  rw [hInp, Channel.tensor_apply_kronecker]
  have hidLR : ((Channel.id (Fin N → L₀)).tensor (Channel.id (Fin N → R₀))).apply (tensorPowState σ N) =
      tensorPowState σ N := by
    rw [Channel.tensor_apply]
    unfold Channel.applyPair Channel.id
    change ∑ _ : Fin 1, ∑ _ : Fin 1,
      Matrix.kronecker (1 : Square (Fin N → L₀)) (1 : Square (Fin N → R₀)) * tensorPowState σ N *
        (Matrix.kronecker (1 : Square (Fin N → L₀)) (1 : Square (Fin N → R₀)))ᴴ = _
    simp
  rw [hidLR]

private lemma liftPush_pbtAlice {A B : Type}
    [DecidableEq A] [DecidableEq B] [Fintype A] [Fintype B] [Nonempty A]
    (N : ℕ) (k : Fin (Fintype.card A) × Fin (Fintype.card A))
    (Wk : Square (Fin N × (Fin N → A × B))) :
    (pbtAliceChannel (A × B) N).apply
      (((Channel.id (Fin N)).tensor ((pauliCorrChannel A B k).tensorPow N)).apply Wk) =
    (pauliCorrChannel A B k).apply ((pbtAliceChannel (A × B) N).apply Wk) := by
  rw [pbtAliceChannel, Channel.classicalControl_apply, Channel.classicalControl_apply,
    channel_apply_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hslice : Matrix.of (fun u v =>
      (((Channel.id (Fin N)).tensor ((pauliCorrChannel A B k).tensorPow N)).apply Wk) (i, u) (i, v)) =
      ((pauliCorrChannel A B k).tensorPow N).apply (Matrix.of fun u v => Wk (i, u) (i, v)) := by
    rw [Channel.tensor_apply]
    unfold Channel.applyPair Channel.id
    ext u₁ u₂
    change (∑ _ : Fin 1, ∑ r : Fin ((pauliCorrChannel A B k).tensorPow N).count,
      Matrix.kronecker (1 : Square (Fin N)) (((pauliCorrChannel A B k).tensorPow N).kraus r) * Wk *
        (Matrix.kronecker (1 : Square (Fin N)) (((pauliCorrChannel A B k).tensorPow N).kraus r))ᴴ)
        (i, u₁) (i, u₂) = _
    simp only [Fin.sum_univ_one, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply,
      Matrix.of_apply]
    refine Finset.sum_congr rfl fun r _ => ?_
    rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
    · simp only [↓reduceIte, one_mul]
      refine Finset.sum_congr rfl fun x₂ _ => ?_
      congr 1
      rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
      · simp
      · intro j _ hj; refine Finset.sum_eq_zero fun x₁ _ => by simp [Ne.symm hj]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro j _ hj; refine Finset.sum_eq_zero fun x₂ _ => by simp [Ne.symm hj]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hslice, ← Channel.comp_apply, selectPort_comp_tensorPow, Channel.comp_apply]

private lemma liftTail_apply {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (σ : Square (L₀ × R₀)) (hσ : IsState σ)
    (N : ℕ) (x y : Bits n) (Y : Square (Fin N × (Fin N → A × B))) :
    ((liftLastAlice p_alice N x y).tensor (liftLastBob p_alice N x y)).apply
      ((((liftAliceTail p_alice N x).tensor (liftBobTail p_alice N y)).apply
        ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
          swapMiddle swapMiddle)).submatrix swapMiddle swapMiddle) =
    (aliceOnlyChannel p_alice σ hσ x y).apply ((pbtAliceChannel (A × B) N).apply Y) := by
  set Φ := aliceOnlyChannel p_alice σ hσ x y
  let bobSingle := liftBobSingle p_alice y
  let round12Single : Channel ((A × B) × (L₀ × R₀)) (AOut × BOut) :=
    ((p_alice.lastAlice x y).tensor (p_alice.lastBob x y)).comp <|
      (Channel.ofEquiv (swapMiddleEquiv p_alice.KA p_alice.SA p_alice.SB p_alice.KB)).comp <|
        ((p_alice.firstAlice x).tensor bobSingle).comp <|
          Channel.ofEquiv (Equiv.prodAssoc (A × B) L₀ R₀).symm
  have hΦ_eq : ∀ Q : Square (A × B),
      Φ.apply Q = (round12Single.comp (Channel.prepareState (A × B) σ hσ)).apply Q := by
    intro Q
    rw [aliceOnlyChannel_apply, Channel.comp_apply, Channel.prepareState_apply]
    unfold round12Single GenProtocol.apply bobSingle liftBobSingle
    rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply, Channel.ofEquiv_apply,
      Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
    have hpre :
        (p_alice.firstAlice x).applyPair ((p_alice.firstBob y).comp
          (Channel.ofEquiv (Equiv.uniqueProd R₀ (Fin 1)).symm))
          ((Matrix.kronecker Q σ).submatrix (Equiv.prodAssoc (A × B) L₀ R₀)
            (Equiv.prodAssoc (A × B) L₀ R₀)) =
        (p_alice.firstAlice x).applyPair (p_alice.firstBob y)
          ((Matrix.kronecker (Matrix.kronecker Q (1 : Square (Fin 1))) σ).submatrix
            swapMiddle swapMiddle) := by
      rw [← Channel.tensor_apply]
      have hc :
          (((p_alice.firstAlice x).comp (Channel.ofEquiv (Equiv.refl ((A × B) × L₀)))).tensor
            ((p_alice.firstBob y).comp (Channel.ofEquiv (Equiv.uniqueProd R₀ (Fin 1)).symm))).apply
            ((Matrix.kronecker Q σ).submatrix (Equiv.prodAssoc (A × B) L₀ R₀)
              (Equiv.prodAssoc (A × B) L₀ R₀)) =
          ((p_alice.firstAlice x).tensor ((p_alice.firstBob y).comp
            (Channel.ofEquiv (Equiv.uniqueProd R₀ (Fin 1)).symm))).apply
            ((Matrix.kronecker Q σ).submatrix (Equiv.prodAssoc (A × B) L₀ R₀)
              (Equiv.prodAssoc (A × B) L₀ R₀)) :=
        Channel.tensor_congr (fun W => by rw [Channel.comp_apply, Channel.ofEquiv_apply]; rfl)
          (fun _ => rfl) _
      rw [← hc, Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply,
        Channel.ofEquiv_apply, Channel.tensor_apply]
      congr 1
      ext ⟨⟨q₁, l₁⟩, ⟨u₁, r₁⟩⟩ ⟨⟨q₂, l₂⟩, ⟨u₂, r₂⟩⟩
      simp [Fin.eq_zero u₁, Fin.eq_zero u₂, swapMiddle, Matrix.kronecker, Matrix.kroneckerMap_apply]
    simp only [Equiv.symm_symm]
    rw [hpre]; rfl
  let fA := (p_alice.firstAlice x).tensorPow N
  let fB := bobSingle.tensorPow N
  let eOut : (Fin N × Fin N) × ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB)) ≃
      ((Fin N → p_alice.KA) × (Fin N → p_alice.SA)) ×
      ((Fin N × (Fin N → p_alice.SB)) × (Fin N × (Fin N → p_alice.KB))) :=
    { toFun := fun q =>
        ((fun t => (q.2.1 t).1, fun t => (q.2.1 t).2),
         ((q.1.1, fun t => (q.2.2 t).1), (q.1.2, fun t => (q.2.2 t).2)))
      invFun := fun p =>
        ((p.2.1.1, p.2.2.1),
         (fun t => (p.1.1 t, p.1.2 t), fun t => (p.2.1.2 t, p.2.2.2 t)))
      left_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl
      right_inv := fun ⟨⟨_, _⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl }
  let eIn : Fin N × ((Fin N → (A × B) × L₀) × (Fin N → R₀)) ≃
      ((Fin N → A × B) × (Fin N → L₀)) × (Fin N × (Fin N → R₀)) :=
    { toFun := fun q => ((fun t => (q.2.1 t).1, fun t => (q.2.1 t).2), (q.1, q.2.2))
      invFun := fun p => (p.2.1, (fun t => (p.1.1 t, p.1.2 t), p.2.2))
      left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
      right_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl }
  have hTailMid :
      ((liftAliceTail p_alice N x).tensor (liftBobTail p_alice N y)).apply
        ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
          swapMiddle swapMiddle) =
      ((Channel.ofEquiv eOut).apply
        (((Channel.copyClassical (Fin N)).tensor (fA.tensor fB)).apply
          ((Channel.ofEquiv eIn.symm).apply
            ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
              swapMiddle swapMiddle)))) := by
    have h1 : ∀ W : Square (((Fin N → A × B) × (Fin N → L₀)) × (Fin N × (Fin N → R₀))),
        ((liftAliceTail p_alice N x).tensor (liftBobTail p_alice N y)).apply W =
        (Channel.ofEquiv eOut).apply
          (((Channel.copyClassical (Fin N)).tensor (fA.tensor fB)).apply
            ((Channel.ofEquiv eIn.symm).apply W)) := by
      intro W
      let eA1 := piProdEquiv N (A × B) L₀
      let eA2 := (piProdEquiv N p_alice.KA p_alice.SA).symm
      let eB2 := (piProdEquiv N p_alice.SB p_alice.KB).symm
      let eB3 := swapMiddleEquiv (Fin N) (Fin N) (Fin N → p_alice.SB) (Fin N → p_alice.KB)
      have htailB_eq : ∀ Z : Square (Fin N × (Fin N → R₀)),
          (liftBobTail p_alice N y).apply Z =
          ((Channel.ofEquiv eB3).comp ((Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2)).comp
            ((Channel.copyClassical (Fin N)).tensor fB))).apply Z := by
        intro Z
        dsimp only [liftBobTail]
        rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply]
        congr 1
        have hc : ((Channel.copyClassical (Fin N)).tensor ((Channel.ofEquiv eB2).comp fB)).apply Z =
            (((Channel.ofEquiv (Equiv.refl (Fin N × Fin N))).comp (Channel.copyClassical (Fin N))).tensor
              ((Channel.ofEquiv eB2).comp fB)).apply Z :=
          Channel.tensor_congr (fun U => by rw [Channel.comp_apply, Channel.ofEquiv_apply]; rfl)
            (fun _ => rfl) Z
        rw [hc, Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply]
      have hstepA : ((liftAliceTail p_alice N x).tensor (liftBobTail p_alice N y)).apply W =
          (((Channel.ofEquiv eA2).tensor
              ((Channel.ofEquiv eB3).comp (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2)))).apply
            ((fA.tensor ((Channel.copyClassical (Fin N)).tensor fB)).apply
              (((Channel.ofEquiv eA1).tensor (Channel.id (Fin N × (Fin N → R₀)))).apply W))) := by
        have hc1 : ((liftAliceTail p_alice N x).tensor (liftBobTail p_alice N y)).apply W =
            (((Channel.ofEquiv eA2).comp (fA.comp (Channel.ofEquiv eA1))).tensor
              (((Channel.ofEquiv eB3).comp (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2))).comp
                (((Channel.copyClassical (Fin N)).tensor fB).comp (Channel.id (Fin N × (Fin N → R₀)))))).apply W :=
          Channel.tensor_congr (fun _ => rfl)
            (fun Z => by simp only [htailB_eq Z, Channel.comp_apply, Channel.id_apply]) W
        rw [hc1, Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_comp_apply, Channel.comp_apply]
      rw [hstepA]
      let eMidIn : ((Fin N → (A × B) × L₀) × (Fin N × (Fin N → R₀))) ≃
          (Fin N × ((Fin N → (A × B) × L₀) × (Fin N → R₀))) :=
        { toFun := fun p => (p.2.1, (p.1, p.2.2))
          invFun := fun q => (q.2.1, (q.1, q.2.2))
          left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
          right_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl }
      let eMidOut : ((Fin N → p_alice.KA × p_alice.SA) × ((Fin N × Fin N) × (Fin N → p_alice.SB × p_alice.KB))) ≃
          ((Fin N × Fin N) × ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB))) :=
        { toFun := fun p => (p.2.1, (p.1, p.2.2))
          invFun := fun q => (q.2.1, (q.1, q.2.2))
          left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
          right_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl }
      have hAssoc : ∀ Z : Square ((Fin N → (A × B) × L₀) × (Fin N × (Fin N → R₀))),
          (fA.tensor ((Channel.copyClassical (Fin N)).tensor fB)).apply Z =
          (Channel.ofEquiv eMidOut.symm).apply
            (((Channel.copyClassical (Fin N)).tensor (fA.tensor fB)).apply
              ((Channel.ofEquiv eMidIn).apply Z)) := by
        intro Z
        rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
        unfold Channel.applyPair Channel.tensor Channel.copyClassical Channel.ofIsometry
        dsimp only
        change ∑ iA : Fin fA.count, ∑ idx : Fin (1 * fB.count), _ =
          Matrix.submatrix (∑ _ : Fin 1, ∑ idx : Fin (fA.count * fB.count), _) eMidOut eMidOut
        simp only [Fin.sum_univ_one]
        rw [← Equiv.sum_comp finProdFinEquiv]
        simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type]
        have hLsum : ∀ iA : Fin fA.count,
            ∑ idx : Fin (1 * fB.count),
              Matrix.kronecker (fA.kraus iA)
                (Matrix.kronecker
                  (Matrix.of fun (p : Fin N × Fin N) (i : Fin N) => if p = (i, i) then (1 : ℂ) else 0)
                  (fB.kraus (finProdFinEquiv.symm idx).2)) * Z *
              (Matrix.kronecker (fA.kraus iA)
                (Matrix.kronecker
                  (Matrix.of fun (p : Fin N × Fin N) (i : Fin N) => if p = (i, i) then (1 : ℂ) else 0)
                  (fB.kraus (finProdFinEquiv.symm idx).2)))ᴴ =
            ∑ iB : Fin fB.count,
              Matrix.kronecker (fA.kraus iA)
                (Matrix.kronecker
                  (Matrix.of fun (p : Fin N × Fin N) (i : Fin N) => if p = (i, i) then (1 : ℂ) else 0)
                  (fB.kraus iB)) * Z *
              (Matrix.kronecker (fA.kraus iA)
                (Matrix.kronecker
                  (Matrix.of fun (p : Fin N × Fin N) (i : Fin N) => if p = (i, i) then (1 : ℂ) else 0)
                  (fB.kraus iB)))ᴴ := by
          intro iA
          rw [← Equiv.sum_comp finProdFinEquiv]
          simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type, Fin.sum_univ_one]
        simp_rw [hLsum]
        ext ⟨u₁, ⟨ij₁, v₁⟩⟩ ⟨u₂, ⟨ij₂, v₂⟩⟩
        simp only [Matrix.submatrix_apply, Matrix.sum_apply, eMidOut, Equiv.coe_fn_mk]
        refine Finset.sum_congr rfl fun iA _ => Finset.sum_congr rfl fun iB _ => ?_
        simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
          Matrix.kroneckerMap_apply, Matrix.of_apply, Matrix.submatrix_apply, eMidIn,
          Equiv.coe_fn_symm_mk]
        rw [← Equiv.sum_comp eMidIn.symm]
        refine Finset.sum_congr rfl fun ⟨i₂, ⟨x₂, y₂⟩⟩ _ => ?_
        simp only [eMidIn, Equiv.coe_fn_symm_mk]
        have hL :
            ∑ p : (Fin N → (A × B) × L₀) × Fin N × (Fin N → R₀),
              fA.kraus iA u₁ p.1 * ((if ij₁ = (p.2.1, p.2.1) then (1 : ℂ) else 0) * fB.kraus iB v₁ p.2.2) *
                Z p (x₂, (i₂, y₂)) =
            ∑ q : Fin N × (Fin N → (A × B) × L₀) × (Fin N → R₀),
              (if ij₁ = (q.1, q.1) then (1 : ℂ) else 0) * (fA.kraus iA u₁ q.2.1 * fB.kraus iB v₁ q.2.2) *
                Z (q.2.1, (q.1, q.2.2)) (x₂, (i₂, y₂)) := by
          rw [← Equiv.sum_comp eMidIn.symm]
          refine Finset.sum_congr rfl fun ⟨i₁, ⟨x₁, y₁⟩⟩ _ => by
            simp only [eMidIn, Equiv.coe_fn_symm_mk]; ring
        rw [hL]
        simp only [star_mul']
        ring
      rw [hAssoc]
      have hOutEq : ∀ U : Square ((Fin N × Fin N) ×
          ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB))),
          ((Channel.ofEquiv eA2).tensor
            ((Channel.ofEquiv eB3).comp (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2)))).apply
            ((Channel.ofEquiv eMidOut.symm).apply U) =
          (Channel.ofEquiv eOut).apply U := by
        intro U
        have hc : ((Channel.ofEquiv eA2).tensor
            ((Channel.ofEquiv eB3).comp (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2)))).apply
            ((Channel.ofEquiv eMidOut.symm).apply U) =
          ((Channel.ofEquiv eA2).tensor
            (Channel.ofEquiv ((Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eB2).trans eB3))).apply
            ((Channel.ofEquiv eMidOut.symm).apply U) :=
          Channel.tensor_congr (fun _ => rfl)
            (fun V => by rw [Channel.comp_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply,
              Channel.ofEquiv_apply]; rfl) _
        rw [hc, Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply,
          Channel.ofEquiv_apply]
        ext ⟨⟨_, _⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ ⟨⟨_, _⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩; rfl
      have hInEq : (Channel.ofEquiv eMidIn).apply
          (((Channel.ofEquiv eA1).tensor (Channel.id (Fin N × (Fin N → R₀)))).apply W) =
          (Channel.ofEquiv eIn.symm).apply W := by
        have hc : ((Channel.ofEquiv eA1).tensor (Channel.id (Fin N × (Fin N → R₀)))).apply W =
            ((Channel.ofEquiv eA1).tensor (Channel.ofEquiv (Equiv.refl (Fin N × (Fin N → R₀))))).apply W :=
          Channel.tensor_congr (fun _ => rfl) (fun V => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl) W
        rw [hc, Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply,
          Channel.ofEquiv_apply]
        ext ⟨_, ⟨_, _⟩⟩ ⟨_, ⟨_, _⟩⟩; rfl
      rw [hOutEq, hInEq]
    exact h1 _
  rw [hTailMid]
  let eZip : ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB)) ≃
      ((Fin N → p_alice.KA × p_alice.SB) × (Fin N → p_alice.SA × p_alice.KB)) :=
    { toFun := fun p => (fun t => ((p.1 t).1, (p.2 t).1), fun t => ((p.1 t).2, (p.2 t).2))
      invFun := fun q => (fun t => ((q.1 t).1, (q.2 t).1), fun t => ((q.1 t).2, (q.2 t).2))
      left_inv := fun ⟨_, _⟩ => rfl
      right_inv := fun ⟨_, _⟩ => rfl }
  have hLastStep : ∀ Z : Square (Fin N × ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB))),
      ((liftLastAlice p_alice N x y).tensor (liftLastBob p_alice N x y)).apply
        ((((Channel.ofEquiv eOut).apply
          (((Channel.copyClassical (Fin N)).tensor
            (Channel.id ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB)))).apply Z))).submatrix
          swapMiddle swapMiddle) =
      (Channel.classicalControl fun i =>
        (((p_alice.lastAlice x y).comp (selectPort (p_alice.KA × p_alice.SB) N i)).tensor
         ((p_alice.lastBob x y).comp (selectPort (p_alice.SA × p_alice.KB) N i))).comp
          (Channel.ofEquiv eZip)).apply Z := by
    intro Z
    dsimp only [liftLastAlice, liftLastBob]
    rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply,
      Channel.ofEquiv_apply, Channel.ofEquiv_apply]
    have hsub :
        ((((((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply Z).submatrix
          eOut.symm eOut.symm).submatrix swapMiddle swapMiddle).submatrix
          (Equiv.prodCongr (liftLastAliceEquiv p_alice.KA p_alice.SB N)
            (liftLastBobEquiv p_alice.SA p_alice.KB N)).symm
          (Equiv.prodCongr (liftLastAliceEquiv p_alice.KA p_alice.SB N)
            (liftLastBobEquiv p_alice.SA p_alice.KB N)).symm) =
        (((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply
          (((Channel.id (Fin N)).tensor (Channel.ofEquiv eZip)).apply Z)).submatrix
          swapMiddle swapMiddle := by
      have hcomm :
          ((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply
            (((Channel.id (Fin N)).tensor (Channel.ofEquiv eZip)).apply Z) =
          ((Channel.id (Fin N × Fin N)).tensor (Channel.ofEquiv eZip)).apply
            (((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply Z) := by
        have hc1 := Channel.tensor_comp_apply (Channel.copyClassical (Fin N)) (Channel.id (Fin N))
          (Channel.id _) (Channel.ofEquiv eZip) Z
        have hc2 := Channel.tensor_comp_apply (Channel.id (Fin N × Fin N)) (Channel.copyClassical (Fin N))
          (Channel.ofEquiv eZip) (Channel.id _) Z
        rw [Channel.comp_apply] at hc1 hc2
        rw [← hc1, ← hc2]
        exact Channel.tensor_congr
          (fun U => by rw [Channel.comp_apply, Channel.comp_apply, Channel.id_apply, Channel.id_apply])
          (fun U => by rw [Channel.comp_apply, Channel.comp_apply, Channel.id_apply, Channel.id_apply]) Z
      rw [hcomm]
      have hof : ((Channel.id (Fin N × Fin N)).tensor (Channel.ofEquiv eZip)).apply
          (((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply Z) =
          (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N × Fin N)) eZip)).apply
            (((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply Z) := by
        rw [← Channel.tensor_ofEquiv_apply]
        exact Channel.tensor_congr (fun U => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl)
          (fun _ => rfl) _
      rw [hof, Channel.ofEquiv_apply]
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    rw [hsub, classicalControl_tensor_copyClassical]
    rw [Channel.classicalControl_apply, Channel.classicalControl_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Channel.comp_apply, Channel.ofEquiv_apply]
    congr 1
    have hof2 : ((Channel.id (Fin N)).tensor (Channel.ofEquiv eZip)).apply Z =
        (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (Fin N)) eZip)).apply Z := by
      rw [← Channel.tensor_ofEquiv_apply]
      exact Channel.tensor_congr (fun U => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl)
        (fun _ => rfl) Z
    rw [hof2, Channel.ofEquiv_apply]
    ext a b; rfl
  have hsplitCopy :
      ((Channel.copyClassical (Fin N)).tensor (fA.tensor fB)).apply
        ((Channel.ofEquiv eIn.symm).apply
          ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
            swapMiddle swapMiddle)) =
      ((Channel.copyClassical (Fin N)).tensor (Channel.id _)).apply
        (((Channel.id (Fin N)).tensor (fA.tensor fB)).apply
          ((Channel.ofEquiv eIn.symm).apply
            ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
              swapMiddle swapMiddle))) := by
    have hc := Channel.tensor_comp_apply (Channel.copyClassical (Fin N)) (Channel.id (Fin N))
      (Channel.id ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB)))
      (fA.tensor fB)
      ((Channel.ofEquiv eIn.symm).apply
        ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
          swapMiddle swapMiddle))
    rw [Channel.comp_apply] at hc
    rw [← hc]
    exact Channel.tensor_congr
      (fun U => by rw [Channel.comp_apply, Channel.id_apply])
      (fun U => by rw [Channel.comp_apply, Channel.id_apply]) _
  rw [hsplitCopy, hLastStep]
  rw [Channel.classicalControl_apply, pbtAliceChannel, Channel.classicalControl_apply, channel_apply_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hblock_i :
      Matrix.of (fun u v =>
        (((Channel.id (Fin N)).tensor (fA.tensor fB)).apply
          ((Channel.ofEquiv eIn.symm).apply
            ((Matrix.kronecker (Y.submatrix Prod.swap Prod.swap) (tensorPowState σ N)).submatrix
              swapMiddle swapMiddle))) (i, u) (i, v)) =
      (fA.tensor fB).apply
        (Matrix.of fun u v =>
          (Matrix.kronecker (Matrix.of fun a₁ a₂ => Y (i, a₁) (i, a₂)) (tensorPowState σ N))
            ((fun t => (u.1 t).1), (fun t => (u.1 t).2, u.2))
            ((fun t => (v.1 t).1), (fun t => (v.1 t).2, v.2))) := by
    have hslice_id : ∀ (Θ : Channel ((Fin N → (A × B) × L₀) × (Fin N → R₀))
        ((Fin N → p_alice.KA × p_alice.SA) × (Fin N → p_alice.SB × p_alice.KB)))
        (W : Square (Fin N × ((Fin N → (A × B) × L₀) × (Fin N → R₀)))),
        Matrix.of (fun u v => ((Channel.id (Fin N)).tensor Θ).apply W (i, u) (i, v)) =
        Θ.apply (Matrix.of fun u v => W (i, u) (i, v)) := by
      intro Θ W
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      ext u₁ u₂
      change (∑ _ : Fin 1, ∑ r : Fin Θ.count,
        Matrix.kronecker (1 : Square (Fin N)) (Θ.kraus r) * W *
          (Matrix.kronecker (1 : Square (Fin N)) (Θ.kraus r))ᴴ) (i, u₁) (i, u₂) = _
      simp only [Fin.sum_univ_one, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
        Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply,
        Matrix.of_apply]
      refine Finset.sum_congr rfl fun r _ => ?_
      rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
      · simp only [↓reduceIte, one_mul]
        refine Finset.sum_congr rfl fun x₂ _ => ?_
        congr 1
        rw [Fintype.sum_prod_type, Finset.sum_eq_single i]
        · simp
        · intro j _ hj; refine Finset.sum_eq_zero fun x₁ _ => by simp [Ne.symm hj]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro j _ hj; refine Finset.sum_eq_zero fun x₂ _ => by simp [Ne.symm hj]
      · intro h; exact absurd (Finset.mem_univ _) h
    rw [hslice_id]
    congr 1
    ext ⟨u₁, r₁⟩ ⟨u₂, r₂⟩
    simp [Channel.ofEquiv_apply, eIn, swapMiddle, Matrix.kronecker, Matrix.kroneckerMap_apply]
  rw [hblock_i]
  set Yi : Square (Fin N → A × B) := Matrix.of fun a₁ a₂ => Y (i, a₁) (i, a₂)
  have hChain :
      ((((p_alice.lastAlice x y).comp (selectPort (p_alice.KA × p_alice.SB) N i)).tensor
        ((p_alice.lastBob x y).comp (selectPort (p_alice.SA × p_alice.KB) N i))).comp
        (Channel.ofEquiv eZip)).apply
        ((fA.tensor fB).apply
          (Matrix.of fun u v =>
            (Matrix.kronecker Yi (tensorPowState σ N))
              ((fun t => (u.1 t).1), (fun t => (u.1 t).2, u.2))
              ((fun t => (v.1 t).1), (fun t => (v.1 t).2, v.2)))) =
      ((selectPort (AOut × BOut) N i).comp
        ((round12Single.comp (Channel.prepareState (A × B) σ hσ)).tensorPow N)).apply Yi := by
    rw [Channel.comp_apply, Channel.tensor_comp_apply, Channel.comp_apply,
      selectPort_tensor_selectPort, Channel.comp_apply, Channel.comp_apply,
      ← Channel.comp_apply ((p_alice.lastAlice x y).tensor (p_alice.lastBob x y)) (selectPort _ N i),
      ← selectPort_comp_tensorPow ((p_alice.lastAlice x y).tensor (p_alice.lastBob x y)) N i]
    rw [Channel.comp_apply, Channel.tensorPow_comp_apply, Channel.comp_apply]
    congr 1
    dsimp only [round12Single]
    rw [Channel.tensorPow_comp_apply, Channel.comp_apply]
    congr 1
    rw [Channel.tensorPow_comp_apply, Channel.comp_apply, Channel.tensorPow_comp_apply,
      Channel.comp_apply, Channel.tensorPow_ofEquiv_apply, Channel.tensorPow_ofEquiv_apply,
      Channel.tensorPow_prepareState_apply]
    rw [Channel.tensorPow_tensor_apply (p_alice.firstAlice x) bobSingle N]
    simp only [Channel.comp_apply, Channel.ofEquiv_apply]
    have hM :
        (Matrix.of fun (u v : (Fin N → (A × B) × L₀) × (Fin N → R₀)) =>
          (Matrix.kronecker Yi (tensorPowState σ N))
            ((fun t => (u.1 t).1), (fun t => (u.1 t).2, u.2))
            ((fun t => (v.1 t).1), (fun t => (v.1 t).2, v.2))).submatrix
          (piProdEquiv N ((A × B) × L₀) R₀).symm (piProdEquiv N ((A × B) × L₀) R₀).symm =
        ((Matrix.kronecker Yi (tensorPowState σ N)).submatrix
          (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))
          (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))).submatrix
          (Equiv.arrowCongr (Equiv.refl (Fin N)) (Equiv.prodAssoc (A × B) L₀ R₀).symm).symm
          (Equiv.arrowCongr (Equiv.refl (Fin N)) (Equiv.prodAssoc (A × B) L₀ R₀).symm).symm := by
      ext f₁ f₂; rfl
    rw [hM]
    ext f₁ f₂; rfl
  rw [hChain, selectPort_comp_tensorPow, Channel.comp_apply, ← hΦ_eq]

/-- Exact operational identity for `liftAliceOnlyToBipartite`:
it equals the uniform average over Weyl-Heisenberg keys `k` of
`aliceOnlyChannel ∘ Ad(P_k ⊗ I) ∘ pbtChannel ∘ Ad(P_kᴴ ⊗ I)`. -/
lemma liftAliceOnlyToBipartite_apply {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    [Nonempty A] [Nonempty B] [Nonempty L₀] [Nonempty R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (σ : Square (L₀ × R₀)) (hσ : IsState σ)
    (N : ℕ) (hN : 0 < N) (x y : Bits n) (X : Square (A × B)) :
    (liftAliceOnlyToBipartite p_alice N hN).apply (liftResource σ N) x y X =
      (((Fintype.card A : ℂ) ^ 2)⁻¹) •
        ∑ k : Fin (Fintype.card A) × Fin (Fintype.card A),
          (aliceOnlyChannel p_alice σ hσ x y).apply
            ((pauliCorrChannel A B k).apply
              ((pbtChannel (A × B) N hN).apply
                (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) * X *
                  Matrix.kronecker (weylPauli A k) (1 : Square B)))) := by
  have hprot :
      (liftAliceOnlyToBipartite p_alice N hN).apply (liftResource σ N) x y X =
      ((liftLastAlice p_alice N x y).tensor (liftLastBob p_alice N x y)).apply
        ((((((liftAliceTail p_alice N x).comp (liftAliceHead A B L₀ N)).tensor
            ((liftBobTail p_alice N y).comp (liftBobHead A B R₀ N hN))).apply
          ((Matrix.kronecker X (liftResource σ N)).submatrix swapMiddle swapMiddle))).submatrix
          swapMiddle swapMiddle) := by
    rw [Channel.tensor_apply, Channel.tensor_apply]
    unfold GenProtocol.apply Channel.applyPair
    rfl
  rw [hprot]
  rw [Channel.tensor_comp_apply (liftAliceTail p_alice N x) (liftAliceHead A B L₀ N)
    (liftBobTail p_alice N y) (liftBobHead A B R₀ N hN), Channel.comp_apply,
    liftHead_apply σ N hN X]
  set C := ((liftAliceCore A B N).tensor (liftBobCore A B N hN)).apply
    ((Matrix.kronecker X (liftExtraState A B N)).submatrix swapMiddle swapMiddle)
  have hCswap : C = (C.submatrix Prod.swap Prod.swap).submatrix Prod.swap Prod.swap := by
    ext ⟨_, _⟩ ⟨_, _⟩; rfl
  rw [hCswap, liftTail_apply p_alice σ hσ N x y (C.submatrix Prod.swap Prod.swap),
    liftCore_apply A B N hN X]
  rw [channel_apply_smul, channel_apply_smul, channel_apply_sum, channel_apply_sum]
  apply congrArg ((((Fintype.card A : ℂ) ^ 2)⁻¹) • ·)
  refine Finset.sum_congr rfl fun k _ => ?_
  apply congrArg (aliceOnlyChannel p_alice σ hσ x y).apply
  rw [liftPush_pbtAlice]
  apply congrArg (pauliCorrChannel A B k).apply
  unfold pbtChannel
  rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply,
    Channel.prepareState_apply, Channel.ofEquiv_apply]

/-- Diamond-norm error bound for `liftAliceOnlyToBipartite`: error ≤ `ε_alice + ε_pbt`! -/
theorem liftAliceOnlyToBipartite_diamondAtMost {n : ℕ} {A B AOut BOut L₀ R₀ : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut]
    [DecidableEq L₀] [DecidableEq R₀]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype L₀] [Fintype R₀]
    [Nonempty A] [Nonempty B] [Nonempty L₀] [Nonempty R₀]
    (p_alice : GenProtocol n (A × B) (Fin 1) AOut BOut L₀ R₀)
    (σ : Square (L₀ × R₀)) (hσ : IsState σ)
    (N : ℕ) (hN : 0 < N) (x y : Bits n)
    (T : Channel (A × B) (AOut × BOut)) {ε₁ ε₂ : ℝ}
    (h1 : DiamondAtMost (aliceOnlyChannel p_alice σ hσ x y).apply T.apply ε₁)
    (h2 : DiamondAtMost (pbtChannel (A × B) N hN).apply id ε₂) :
    DiamondAtMost
      ((liftAliceOnlyToBipartite p_alice N hN).apply (liftResource σ N) x y)
      T.apply (ε₁ + ε₂) := by
  have hε₁ : 0 ≤ ε₁ := diamondAtMost_nonneg h1
  have hε₂ : 0 ≤ ε₂ := diamondAtMost_nonneg h2
  let K := Fin (Fintype.card A) × Fin (Fintype.card A)
  have hcardK : (Fintype.card K : ℂ) = (Fintype.card A : ℂ) ^ 2 := by
    simp [K, Fintype.card_prod, sq]
  let pauliInv : K → Channel (A × B) (A × B) := fun k =>
    Channel.ofIsometry (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B)) (by
      show (Matrix.kroneckerMap (· * ·) (weylPauli A k)ᴴ (1 : Square B))ᴴ *
        Matrix.kroneckerMap (· * ·) (weylPauli A k)ᴴ (1 : Square B) = 1
      rw [Matrix.conjTranspose_kronecker, ← Matrix.mul_kronecker_mul,
        Matrix.conjTranspose_conjTranspose, weylPauli_mul_conjTranspose_self,
        Matrix.conjTranspose_one, Matrix.mul_one, Matrix.one_kronecker_one])
  have hF : (liftAliceOnlyToBipartite p_alice N hN).apply (liftResource σ N) x y =
      fun X => ((Fintype.card K : ℂ)⁻¹) • ∑ k : K,
        (((aliceOnlyChannel p_alice σ hσ x y).apply ∘ (pauliCorrChannel A B k).apply) ∘
          ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply)) X := by
    funext X
    rw [liftAliceOnlyToBipartite_apply p_alice σ hσ N hN x y X, hcardK]
    apply congrArg ((((Fintype.card A : ℂ) ^ 2)⁻¹) • ·)
    refine Finset.sum_congr rfl fun k _ => ?_
    apply congrArg (aliceOnlyChannel p_alice σ hσ x y).apply
    apply congrArg (pauliCorrChannel A B k).apply
    apply congrArg (pbtChannel (A × B) N hN).apply
    simp only [pauliInv, Channel.ofIsometry_apply]
    have hkh : (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B))ᴴ =
        Matrix.kronecker (weylPauli A k) (1 : Square B) := by
      change (Matrix.kroneckerMap (· * ·) (weylPauli A k)ᴴ (1 : Square B))ᴴ =
        Matrix.kroneckerMap (· * ·) (weylPauli A k) (1 : Square B)
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_conjTranspose, Matrix.conjTranspose_one]
    rw [hkh]
  have hG : T.apply = fun X => ((Fintype.card K : ℂ)⁻¹) • ∑ _k : K, T.apply X := by
    funext X
    have hKne : (Fintype.card K : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    ext a b
    rw [Matrix.smul_apply, Matrix.sum_apply, Finset.sum_const, Finset.card_univ,
      nsmul_eq_mul, smul_eq_mul]
    exact (inv_mul_cancel_left₀ hKne _).symm
  rw [hF, hG]
  apply diamondAtMost_avg
  intro k
  have hcancel : ∀ X : Square (A × B),
      ((pauliCorrChannel A B k).apply ((pauliInv k).apply X)) = X := by
    intro X
    simp only [pauliCorrChannel, pauliInv, Channel.ofIsometry_apply]
    have hkh : (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B))ᴴ =
        Matrix.kronecker (weylPauli A k) (1 : Square B) := by
      change (Matrix.kroneckerMap (· * ·) (weylPauli A k)ᴴ (1 : Square B))ᴴ =
        Matrix.kroneckerMap (· * ·) (weylPauli A k) (1 : Square B)
      rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_conjTranspose, Matrix.conjTranspose_one]
    have hprod : Matrix.kronecker (weylPauli A k) (1 : Square B) *
        Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) = 1 := by
      change Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _ = 1
      rw [← Matrix.mul_kronecker_mul, weylPauli_mul_conjTranspose_self, Matrix.mul_one,
        Matrix.one_kronecker_one]
    have hprodh : Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) *
        Matrix.kronecker (weylPauli A k) (1 : Square B) = 1 := by
      change Matrix.kroneckerMap (· * ·) _ _ * Matrix.kroneckerMap (· * ·) _ _ = 1
      rw [← Matrix.mul_kronecker_mul, weylPauli_conjTranspose_mul_self, Matrix.mul_one,
        Matrix.one_kronecker_one]
    rw [hkh]
    calc
      Matrix.kronecker (weylPauli A k) (1 : Square B) *
        (Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) * X *
          Matrix.kronecker (weylPauli A k) (1 : Square B)) *
        (Matrix.kronecker (weylPauli A k) (1 : Square B))ᴴ
        = (Matrix.kronecker (weylPauli A k) (1 : Square B) *
            Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B)) * X *
          (Matrix.kronecker (weylPauli A k) (1 : Square B) *
            (Matrix.kronecker (weylPauli A k) (1 : Square B))ᴴ) := by simp only [Matrix.mul_assoc]
      _ = X := by
          have h2 : (Matrix.kronecker (weylPauli A k) (1 : Square B))ᴴ =
              Matrix.kronecker (weylPauli A k)ᴴ (1 : Square B) := by
            change (Matrix.kroneckerMap (· * ·) _ _)ᴴ = Matrix.kroneckerMap (· * ·) _ _
            rw [Matrix.conjTranspose_kronecker, Matrix.conjTranspose_one]
          rw [h2, hprod, Matrix.one_mul, Matrix.mul_one]
  have hstep1 : DiamondAtMost
      (((aliceOnlyChannel p_alice σ hσ x y).apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply))
      ((T.apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply)) ε₁ := by
    let pre : Channel (A × B) (A × B) :=
      (pauliCorrChannel A B k).comp ((pbtChannel (A × B) N hN).comp (pauliInv k))
    have hL : (((aliceOnlyChannel p_alice σ hσ x y).apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply)) =
        (aliceOnlyChannel p_alice σ hσ x y).apply ∘ pre.apply := by
      funext X; simp [pre, Channel.comp_apply]
    have hR : ((T.apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply)) =
        T.apply ∘ pre.apply := by
      funext X; simp [pre, Channel.comp_apply]
    rw [hL, hR]
    exact diamondAtMost_comp_right pre hε₁ h1
  have hstep2 : DiamondAtMost
      ((T.apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply))
      T.apply ε₂ := by
    let post : Channel (A × B) (AOut × BOut) := T.comp (pauliCorrChannel A B k)
    have hL : ((T.apply ∘ (pauliCorrChannel A B k).apply) ∘
        ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply)) =
        post.apply ∘ ((pbtChannel (A × B) N hN).apply ∘ (pauliInv k).apply) := by
      funext X; simp [post, Channel.comp_apply]
    have hR : T.apply = post.apply ∘ (id ∘ (pauliInv k).apply) := by
      funext X; simp [post, Channel.comp_apply, hcancel]
    rw [hL, hR]
    exact diamondAtMost_comp_left post (diamondAtMost_comp_right (pauliInv k) hε₂ h2)
  exact diamondAtMost_trans hstep1 hstep2

/-- Corollary (Beigi-König 1-round NLQC): ANY bipartite channel `W : Channel (X_A × X_B) (X_A × X_B)`
(in particular any bipartite unitary) can be implemented in 1 simultaneous round to diamond accuracy `ε > 0`
using a constant-size shared state `η` on `S_A × S_B`. -/
theorem beigiKonig_nlqc {XA XB : Type}
    [Fintype XA] [Fintype XB] [DecidableEq XA] [DecidableEq XB] [Nonempty XA] [Nonempty XB]
    (W : Channel (XA × XB) (XA × XB)) (ε : ℝ) (hε : 0 < ε) :
    ∃ (SA SB : Type) (_ : Fintype SA) (_ : Fintype SB) (_ : DecidableEq SA) (_ : DecidableEq SB)
      (_ : Nonempty SA) (_ : Nonempty SB)
      (η : Square (SA × SB)), IsState η ∧
      ∃ aux : GenProtocol 0 XA XB XA XB SA SB,
        DiamondAtMost (aux.apply η Fin.elim0 Fin.elim0) W.apply ε := by
  obtain ⟨N, hN, hPBT⟩ := pbt_diamondAtMost (XA × XB) ε hε
  -- Trivial Alice-only protocol implementing `W` with 0 resource (`L₀ = R₀ = Fin 1`) and 0 error
  let p_triv : GenProtocol 0 (XA × XB) (Fin 1) XA XB (Fin 1) (Fin 1) :=
    { KA := XA
      SA := XB
      KB := Fin 1
      SB := Fin 1
      firstAlice := fun _ => W.comp (Channel.ofEquiv (Equiv.prodUnique (XA × XB) (Fin 1)))
      firstBob := fun _ => Channel.id (Fin 1 × Fin 1)
      lastAlice := fun _ _ => Channel.ofEquiv (Equiv.prodUnique XA (Fin 1))
      lastBob := fun _ _ => Channel.ofEquiv (Equiv.prodUnique XB (Fin 1)) }
  let σ0 : Square (Fin 1 × Fin 1) := 1
  have hσ0 : IsState σ0 := by
    refine ⟨Matrix.PosSemidef.one, ?_⟩
    simp [σ0, Matrix.trace]
  have htriv_eq : ∀ Q : Square (XA × XB),
      (aliceOnlyChannel p_triv σ0 hσ0 Fin.elim0 Fin.elim0).apply Q = W.apply Q := by
    intro Q
    rw [aliceOnlyChannel_apply]
    unfold GenProtocol.apply p_triv
    dsimp only
    have h1 :
        ((W.comp (Channel.ofEquiv (Equiv.prodUnique (XA × XB) (Fin 1)))).applyPair
          (Channel.id (Fin 1 × Fin 1))
          ((Matrix.kronecker (Matrix.kronecker Q (1 : Square (Fin 1))) σ0).submatrix
            swapMiddle swapMiddle)) =
        Matrix.kronecker (W.apply Q) (1 : Square (Fin 1 × Fin 1)) := by
      rw [← Channel.tensor_apply]
      have hin : ((Matrix.kronecker (Matrix.kronecker Q (1 : Square (Fin 1))) σ0).submatrix
          swapMiddle swapMiddle) =
          Matrix.kronecker (Matrix.kronecker Q (1 : Square (Fin 1))) (1 : Square (Fin 1 × Fin 1)) := by
        ext ⟨⟨q₁, u₁⟩, ⟨v₁, w₁⟩⟩ ⟨⟨q₂, u₂⟩, ⟨v₂, w₂⟩⟩
        simp [σ0, swapMiddle, Fin.eq_zero u₁, Fin.eq_zero u₂, Fin.eq_zero v₁, Fin.eq_zero v₂,
          Fin.eq_zero w₁, Fin.eq_zero w₂, Matrix.kronecker, Matrix.kroneckerMap_apply]
      rw [hin, Channel.tensor_apply_kronecker, Channel.id_apply, Channel.comp_apply,
        Channel.ofEquiv_apply]
      congr 1; congr 1
      ext q₁ q₂
      simp [Matrix.kronecker, Matrix.kroneckerMap_apply]
    rw [h1, ← Channel.tensor_apply, Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply]
    ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
    simp [swapMiddle, Matrix.kronecker, Matrix.kroneckerMap_apply]
  have htriv_diam : DiamondAtMost (aliceOnlyChannel p_triv σ0 hσ0 Fin.elim0 Fin.elim0).apply W.apply 0 := by
    have hf : (aliceOnlyChannel p_triv σ0 hσ0 Fin.elim0 Fin.elim0).apply = W.apply := funext htriv_eq
    rw [hf]; exact diamondAtMost_refl W.apply
  let aux := liftAliceOnlyToBipartite p_triv N hN
  let η := liftResource (A := XA) (B := XB) σ0 N
  have hη : IsState η :=
    isState_submatrix_equiv (swapMiddleEquiv _ _ _ _)
      (isState_kronecker (isState_tensorPowState hσ0 N) (isState_liftExtraState XA XB N))
  have hdiam := liftAliceOnlyToBipartite_diamondAtMost p_triv σ0 hσ0 N hN Fin.elim0 Fin.elim0 W
    htriv_diam hPBT
  rw [zero_add] at hdiam
  exact ⟨_, _, inferInstance, inferInstance, inferInstance, inferInstance,
    inferInstance, inferInstance, η, hη, aux, hdiam⟩

end LiftAliceOnly

/-! ### Section 8: Exact `¬f`-Routing, Parallel Register Routing, & Alice-Only Protocol (Step 4) -/

section RoutingAndStep4

set_option synthInstance.maxSize 4096

/-! #### 8.1 Exact `¬f`-Routing from `f`-Routing (0 extra copies, 0 extra error) -/

/-- Swapping Alice's keep/send outputs, Bob's send/keep outputs, and the Round-2 decoders
flips `f` to `¬f` with 0 extra resource copies and identical diamond-norm error. -/
def flipProtocol {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R) :
    Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R where
  keepAlice := p.sendAlice
  sendAlice := p.keepAlice
  keepBob := p.sendBob
  sendBob := p.keepBob
  firstAlice := fun x =>
    (Channel.ofEquiv (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))).comp (p.firstAlice x)
  firstBob := fun y =>
    (Channel.ofEquiv (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).comp (p.firstBob y)
  lastAlice := fun x y => p.lastBob x y
  lastBob := fun x y => p.lastAlice x y

lemma flipProtocol_apply {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (ρ : Square (L × R)) (x y : Bits n) (X : Square (Fin 2 × Fin 1)) :
    (flipProtocol p).apply ρ x y X = (p.apply ρ x y X).submatrix Prod.swap Prod.swap := by
  unfold Protocol.apply flipProtocol
  dsimp only
  set localInputs := (Matrix.kronecker X ρ).submatrix swapMiddle swapMiddle
  have h1 :
      ((Channel.ofEquiv (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))).comp
        (p.firstAlice x)).applyPair
        ((Channel.ofEquiv (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).comp
          (p.firstBob y)) localInputs =
      ((p.firstAlice x).applyPair (p.firstBob y) localInputs).submatrix
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).symm
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).symm := by
    rw [← Channel.tensor_apply, Channel.tensor_comp_apply, Channel.comp_apply,
      Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply]
  rw [h1]
  set Y := (p.firstAlice x).applyPair (p.firstBob y) localInputs
  have hmid :
      (Y.submatrix
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodCongr (Equiv.refl (Basis p.sendBob)) (Equiv.refl (Basis p.keepBob)))).symm
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodCongr (Equiv.refl (Basis p.sendBob)) (Equiv.refl (Basis p.keepBob)))).symm) =
      Y.submatrix _ _ := rfl
  have hswap :
      ((Y.submatrix
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).symm
        (Equiv.prodCongr (Equiv.prodComm (Basis p.keepAlice) (Basis p.sendAlice))
          (Equiv.prodComm (Basis p.sendBob) (Basis p.keepBob))).symm).submatrix
        swapMiddle swapMiddle) =
      (Y.submatrix swapMiddle swapMiddle).submatrix Prod.swap Prod.swap := by
    ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
  rw [hswap]
  set Z := Y.submatrix swapMiddle swapMiddle
  unfold Channel.applyPair
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  simp only [Matrix.submatrix_apply, Prod.swap_prod_mk, Matrix.sum_apply]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
    Matrix.kroneckerMap_apply, Matrix.submatrix_apply, Prod.swap_prod_mk]
  rw [← Equiv.sum_comp (Equiv.prodComm (Basis p.keepAlice × Basis p.sendBob)
    (Basis p.sendAlice × Basis p.keepBob))]
  refine Finset.sum_congr rfl fun ⟨u₂, v₂⟩ _ => ?_
  simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
  have hL :
      ∑ p₁ : (Basis p.sendAlice × Basis p.keepBob) × (Basis p.keepAlice × Basis p.sendBob),
        ((p.lastBob x y).kraus i a₁ p₁.1 * (p.lastAlice x y).kraus j b₁ p₁.2) *
          Z p₁.swap (u₂, v₂) =
      ∑ p₁ : (Basis p.keepAlice × Basis p.sendBob) × (Basis p.sendAlice × Basis p.keepBob),
        ((p.lastAlice x y).kraus j b₁ p₁.1 * (p.lastBob x y).kraus i a₁ p₁.2) *
          Z p₁ (u₂, v₂) := by
    rw [← Equiv.sum_comp (Equiv.prodComm (Basis p.keepAlice × Basis p.sendBob)
      (Basis p.sendAlice × Basis p.keepBob))]
    refine Finset.sum_congr rfl fun ⟨u₁, v₁⟩ _ => by
      simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]; ring
  rw [hL]
  simp only [star_mul']
  ring

lemma routes_not {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R] {f : Bits n → Bits n → Bool} {ρ : Square (L × R)} {ε : ℝ}
    (h : Routes f ρ ε) : Routes (fun x y => !(f x y)) ρ ε := by
  obtain ⟨p, hp⟩ := h
  refine ⟨flipProtocol p, fun x y => ?_⟩
  have hfun :
      (fun X =>
        let Y := (flipProtocol p).apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if !(f x y) then traceOutLeft Y else traceOutRight Y) =
      (fun X =>
        let Y := p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if f x y then traceOutLeft Y else traceOutRight Y) := by
    funext X
    dsimp only
    rw [flipProtocol_apply]
    cases f x y <;> rfl
  rw [hfun]
  exact hp x y

/-! #### 8.2 Qubit Embedding, Parallel Multi-Qubit Routing, & General Register Routing -/

/-- Canonical embedding of any finite type `T` into `Bits (Fintype.card T) = Fin |T| → Bool`. -/
def embedBitsInj (T : Type) [Fintype T] : T ↪ Bits (Fintype.card T) :=
  Classical.choice <| Function.Embedding.nonempty_of_card_le <| by
    have hlt : Fintype.card T < 2 ^ Fintype.card T := Nat.lt_two_pow_self
    simpa [Bits, Fintype.card_fun, Fintype.card_fin] using hlt.le

/-- Canonical embedding of any finite type `T` into `Fin (Fintype.card T) → Fin 2`. -/
def embedQubitsInj (T : Type) [Fintype T] : T ↪ (Fin (Fintype.card T) → Fin 2) :=
  Classical.choice <| Function.Embedding.nonempty_of_card_le <| by
    have hlt : Fintype.card T < 2 ^ Fintype.card T := Nat.lt_two_pow_self
    simpa [Fintype.card_fun, Fintype.card_fin] using hlt.le

def embedInjIso {T U : Type} [Fintype T] [Fintype U] [DecidableEq T] [DecidableEq U]
    (ι : T ↪ U) : Matrix U T ℂ :=
  Matrix.of fun u t => if u = ι t then 1 else 0

lemma embedInjIso_isometry {T U : Type} [Fintype T] [Fintype U] [DecidableEq T] [DecidableEq U]
    (ι : T ↪ U) : (embedInjIso ι)ᴴ * embedInjIso ι = 1 := by
  ext t₁ t₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, embedInjIso, Matrix.of_apply,
    Matrix.one_apply]
  rw [Finset.sum_eq_single (ι t₁)]
  · by_cases h : t₁ = t₂
    · subst h; simp
    · have hne : ι t₁ ≠ ι t₂ := fun hc => h (ι.injective hc)
      simp [h, hne]
  · intro u _ hu; simp [hu]
  · intro h; exact absurd (Finset.mem_univ _) h

def embedInjChan {T U : Type} [Fintype T] [Fintype U] [DecidableEq T] [DecidableEq U]
    (ι : T ↪ U) : Channel T U :=
  Channel.ofIsometry (embedInjIso ι) (embedInjIso_isometry ι)

def decodeInjChan {T U : Type} [Fintype T] [Fintype U] [DecidableEq T] [DecidableEq U]
    [Nonempty T] (ι : T ↪ U) : Channel U T :=
  Channel.leftInverseOfIsometry (embedInjIso ι) (embedInjIso_isometry ι)

lemma decodeInjChan_comp_embedInjChan {T U : Type}
    [Fintype T] [Fintype U] [DecidableEq T] [DecidableEq U] [Nonempty T]
    (ι : T ↪ U) (X : Square T) :
    ((decodeInjChan ι).comp (embedInjChan ι)).apply X = X := by
  rw [Channel.comp_apply, embedInjChan, Channel.ofIsometry_apply, decodeInjChan]
  exact Channel.leftInverseOfIsometry_apply_conj (embedInjIso ι) (embedInjIso_isometry ι) X

def embedQubitsChan (T : Type) [Fintype T] [DecidableEq T] :
    Channel T (Fin (Fintype.card T) → Fin 2) :=
  embedInjChan (embedQubitsInj T)

def decodeQubitsChan (T : Type) [Fintype T] [DecidableEq T] [Nonempty T] :
    Channel (Fin (Fintype.card T) → Fin 2) T :=
  decodeInjChan (embedQubitsInj T)

/-- Single-qubit channel of a 1-qubit routing protocol. -/
def singleRouteChannel {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (ρ : Square (L × R)) (hρ : IsState ρ) (x y : Bits n) :
    Channel (Fin 2) (Fin 2 × Fin 2) :=
  (p.toGenProtocol.toChannel ρ hρ x y).comp (Channel.ofEquiv (Equiv.prodUnique (Fin 2) (Fin 1)).symm)

lemma singleRouteChannel_apply {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (ρ : Square (L × R)) (hρ : IsState ρ) (x y : Bits n) (X : Square (Fin 2)) :
    (singleRouteChannel p ρ hρ x y).apply X =
      p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1))) := by
  rw [singleRouteChannel, Channel.comp_apply, GenProtocol.toChannel_apply,
    Protocol.toGenProtocol_apply, Channel.ofEquiv_apply]
  congr 1
  ext ⟨a₁, u₁⟩ ⟨a₂, u₂⟩
  simp [Fin.eq_zero u₁, Fin.eq_zero u₂, Matrix.kronecker, Matrix.kroneckerMap_apply]

/-- `m`-qubit parallel routing protocol from `m` independent copies of a 1-qubit protocol `p`. -/
def parallelRouteProtocol {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R) (m : ℕ) :
    GenProtocol n (Fin m → Fin 2) (Fin 1) (Fin m → Fin 2) (Fin m → Fin 2) (Fin m → L) (Fin m → R) where
  KA := Fin m → Basis p.keepAlice
  SA := Fin m → Basis p.sendAlice
  KB := Fin m → Basis p.keepBob
  SB := Fin m → Basis p.sendBob
  firstAlice := fun x =>
    (Channel.ofEquiv (piProdEquiv m (Basis p.keepAlice) (Basis p.sendAlice)).symm).comp <|
      ((p.firstAlice x).tensorPow m).comp (Channel.ofEquiv (piProdEquiv m (Fin 2) L))
  firstBob := fun y =>
    let bob1 : Channel R (Basis p.sendBob × Basis p.keepBob) :=
      (p.firstBob y).comp (Channel.ofEquiv (Equiv.uniqueProd R (Fin 1)).symm)
    (Channel.ofEquiv (piProdEquiv m (Basis p.sendBob) (Basis p.keepBob)).symm).comp <|
      (bob1.tensorPow m).comp (Channel.ofEquiv (Equiv.uniqueProd (Fin m → R) (Fin 1)))
  lastAlice := fun x y =>
    ((p.lastAlice x y).tensorPow m).comp
      (Channel.ofEquiv (piProdEquiv m (Basis p.keepAlice) (Basis p.sendBob)))
  lastBob := fun x y =>
    ((p.lastBob x y).tensorPow m).comp
      (Channel.ofEquiv (piProdEquiv m (Basis p.sendAlice) (Basis p.keepBob)))

lemma parallelRouteProtocol_apply {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (ρ : Square (L × R)) (hρ : IsState ρ) (m : ℕ) (x y : Bits n) (X : Square (Fin m → Fin 2)) :
    (parallelRouteProtocol p m).apply (tensorPowState ρ m) x y
      (Matrix.kronecker X (1 : Square (Fin 1))) =
    (Channel.ofEquiv (piProdEquiv m (Fin 2) (Fin 2)).symm).apply
      (((singleRouteChannel p ρ hρ x y).tensorPow m).apply X) := by
  let bob1 : Channel R (Basis p.sendBob × Basis p.keepBob) :=
    (p.firstBob y).comp (Channel.ofEquiv (Equiv.uniqueProd R (Fin 1)).symm)
  let r12 : Channel (Fin 2 × (L × R)) (Fin 2 × Fin 2) :=
    ((p.lastAlice x y).tensor (p.lastBob x y)).comp <|
      (Channel.ofEquiv (swapMiddleEquiv (Basis p.keepAlice) (Basis p.sendAlice)
        (Basis p.sendBob) (Basis p.keepBob))).comp <|
        ((p.firstAlice x).tensor bob1).comp <|
          Channel.ofEquiv (Equiv.prodAssoc (Fin 2) L R).symm
  have hsingle : ∀ Q : Square (Fin 2),
      (singleRouteChannel p ρ hρ x y).apply Q =
      (r12.comp (Channel.prepareState (Fin 2) ρ hρ)).apply Q := by
    intro Q
    rw [singleRouteChannel_apply, Channel.comp_apply, Channel.prepareState_apply]
    unfold r12 Protocol.apply bob1
    rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply, Channel.ofEquiv_apply,
      Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
    have hpre :
        (p.firstAlice x).applyPair ((p.firstBob y).comp
          (Channel.ofEquiv (Equiv.uniqueProd R (Fin 1)).symm))
          ((Matrix.kronecker Q ρ).submatrix (Equiv.prodAssoc (Fin 2) L R)
            (Equiv.prodAssoc (Fin 2) L R)) =
        (p.firstAlice x).applyPair (p.firstBob y)
          ((Matrix.kronecker (Matrix.kronecker Q (1 : Square (Fin 1))) ρ).submatrix
            swapMiddle swapMiddle) := by
      rw [← Channel.tensor_apply]
      have hc :
          (((p.firstAlice x).comp (Channel.ofEquiv (Equiv.refl (Fin 2 × L)))).tensor
            ((p.firstBob y).comp (Channel.ofEquiv (Equiv.uniqueProd R (Fin 1)).symm))).apply
            ((Matrix.kronecker Q ρ).submatrix (Equiv.prodAssoc (Fin 2) L R)
              (Equiv.prodAssoc (Fin 2) L R)) =
          ((p.firstAlice x).tensor ((p.firstBob y).comp
            (Channel.ofEquiv (Equiv.uniqueProd R (Fin 1)).symm))).apply
            ((Matrix.kronecker Q ρ).submatrix (Equiv.prodAssoc (Fin 2) L R)
              (Equiv.prodAssoc (Fin 2) L R)) :=
        Channel.tensor_congr (fun W => by rw [Channel.comp_apply, Channel.ofEquiv_apply]; rfl)
          (fun _ => rfl) _
      rw [← hc, Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply,
        Channel.ofEquiv_apply, Channel.tensor_apply]
      congr 1
      ext ⟨⟨q₁, l₁⟩, ⟨u₁, r₁⟩⟩ ⟨⟨q₂, l₂⟩, ⟨u₂, r₂⟩⟩
      simp [Fin.eq_zero u₁, Fin.eq_zero u₂, swapMiddle, Matrix.kronecker, Matrix.kroneckerMap_apply]
    simp only [Equiv.symm_symm]
    rw [hpre]; rfl
  have hpow_eq : ((singleRouteChannel p ρ hρ x y).tensorPow m).apply X =
      ((r12.comp (Channel.prepareState (Fin 2) ρ hρ)).tensorPow m).apply X := by
    have hcongr : ∀ (Φ Ψ : Channel (Fin 2) (Fin 2 × Fin 2)),
        (∀ Q, Φ.apply Q = Ψ.apply Q) → ∀ k (Z : Square (Fin k → Fin 2)),
        (Φ.tensorPow k).apply Z = (Ψ.tensorPow k).apply Z := by
      intro Φ Ψ hfg k
      induction k with
      | zero => intro Z; rw [Channel.tensorPow_zero_apply, Channel.tensorPow_zero_apply]
      | succ j ih =>
        intro Z
        rw [Channel.tensorPow_succ_apply, Channel.tensorPow_succ_apply]
        congr 1
        exact Channel.tensor_congr hfg ih _
    exact hcongr _ _ hsingle m X
  rw [hpow_eq, Channel.tensorPow_comp_apply, Channel.comp_apply]
  dsimp only [r12]
  rw [Channel.tensorPow_comp_apply, Channel.comp_apply, Channel.tensorPow_comp_apply,
    Channel.comp_apply, Channel.tensorPow_comp_apply, Channel.comp_apply,
    Channel.tensorPow_ofEquiv_apply, Channel.tensorPow_ofEquiv_apply,
    Channel.tensorPow_prepareState_apply]
  have hprot :
      (parallelRouteProtocol p m).apply (tensorPowState ρ m) x y
        (Matrix.kronecker X (1 : Square (Fin 1))) =
      ((((p.lastAlice x y).tensorPow m).comp
          (Channel.ofEquiv (piProdEquiv m (Basis p.keepAlice) (Basis p.sendBob)))).tensor
        (((p.lastBob x y).tensorPow m).comp
          (Channel.ofEquiv (piProdEquiv m (Basis p.sendAlice) (Basis p.keepBob))))).apply
        ((((((Channel.ofEquiv (piProdEquiv m (Basis p.keepAlice) (Basis p.sendAlice)).symm).comp
              (((p.firstAlice x).tensorPow m).comp (Channel.ofEquiv (piProdEquiv m (Fin 2) L)))).tensor
            ((Channel.ofEquiv (piProdEquiv m (Basis p.sendBob) (Basis p.keepBob)).symm).comp
              ((bob1.tensorPow m).comp (Channel.ofEquiv (Equiv.uniqueProd (Fin m → R) (Fin 1)))))).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
            swapMiddle swapMiddle))).submatrix swapMiddle swapMiddle) := by
    rw [Channel.tensor_apply, Channel.tensor_apply]
    unfold GenProtocol.apply parallelRouteProtocol Channel.applyPair
    rfl
  rw [hprot]
  rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_ofEquiv_apply,
    Channel.tensorPow_tensor_apply (p.lastAlice x y) (p.lastBob x y) m]
  rw [Channel.comp_apply, Channel.comp_apply]
  apply congrArg (Channel.ofEquiv (piProdEquiv m (Fin 2) (Fin 2)).symm).apply
  apply congrArg (((p.lastAlice x y).tensor (p.lastBob x y)).tensorPow m).apply
  rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_comp_apply,
    Channel.comp_apply, Channel.tensor_ofEquiv_apply, Channel.tensor_ofEquiv_apply,
    Channel.tensorPow_tensor_apply (p.firstAlice x) bob1 m]
  simp only [Channel.comp_apply, Channel.ofEquiv_apply]
  have hM :
      (((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
          swapMiddle swapMiddle).submatrix
        (Equiv.prodCongr (piProdEquiv m (Fin 2) L) (Equiv.uniqueProd (Fin m → R) (Fin 1))).symm
        (Equiv.prodCongr (piProdEquiv m (Fin 2) L) (Equiv.uniqueProd (Fin m → R) (Fin 1))).symm).submatrix
        (piProdEquiv m (Fin 2 × L) R).symm (piProdEquiv m (Fin 2 × L) R).symm =
      ((Matrix.kronecker X (tensorPowState ρ m)).submatrix
        (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))
        (fun f => (fun t => (f t).1, (fun t => (f t).2.1, fun t => (f t).2.2)))).submatrix
        (Equiv.arrowCongr (Equiv.refl (Fin m)) (Equiv.prodAssoc (Fin 2) L R).symm).symm
        (Equiv.arrowCongr (Equiv.refl (Fin m)) (Equiv.prodAssoc (Fin 2) L R).symm).symm := by
    ext f₁ f₂
    simp [swapMiddle, piProdEquiv, Matrix.kronecker, Matrix.kroneckerMap_apply]
  rw [hM]
  ext f₁ f₂; rfl

lemma traceOutRight_piProdEquiv_symm {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (m : ℕ) (Z : Square (Fin m → A × B)) :
    traceOutRight ((Channel.ofEquiv (piProdEquiv m A B).symm).apply Z) =
    ((Channel.traceOutRightChan A B).tensorPow m).apply Z := by
  rw [Channel.ofEquiv_apply]
  unfold traceOutRight Channel.tensorPow Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin m → Fin (Channel.traceOutRightChan A B).count))]
  simp only [Equiv.symm_apply_apply]
  change _ = ∑ g : Fin m → Fin (Fintype.card B), _
  rw [← Equiv.sum_comp (Equiv.arrowCongr (Equiv.refl (Fin m)) (Fintype.equivFin B))]
  ext a₁ a₂
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Matrix.submatrix_apply, Channel.traceOutRightChan, Equiv.arrowCongr_apply, Function.comp_apply,
    Equiv.refl_symm, Equiv.refl_apply, Equiv.symm_apply_apply, piProdEquiv, Equiv.symm_symm,
    Equiv.coe_fn_mk]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [Finset.sum_eq_single (fun t => (a₂ t, b t))]
  · rw [Finset.sum_eq_single (fun t => (a₁ t, b t))]
    · simp
    · intro f _ hf
      obtain ⟨t, ht⟩ : ∃ t, f t ≠ (a₁ t, b t) := by
        by_contra hall; push Not at hall; exact hf (funext hall)
      rw [Finset.prod_eq_zero (Finset.mem_univ t) (ite_eq_right_iff.mpr fun hc => absurd hc ht),
        zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro f _ hf
    obtain ⟨t, ht⟩ : ∃ t, f t ≠ (a₂ t, b t) := by
      by_contra hall; push Not at hall; exact hf (funext hall)
    rw [Finset.prod_eq_zero (Finset.mem_univ t) (ite_eq_right_iff.mpr fun hc => absurd hc ht),
      star_zero, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma traceOutLeft_piProdEquiv_symm {A B : Type} [DecidableEq A] [DecidableEq B]
    [Fintype A] [Fintype B] (m : ℕ) (Z : Square (Fin m → A × B)) :
    traceOutLeft ((Channel.ofEquiv (piProdEquiv m A B).symm).apply Z) =
    ((Channel.traceOutLeftChan A B).tensorPow m).apply Z := by
  have hswap : traceOutLeft ((Channel.ofEquiv (piProdEquiv m A B).symm).apply Z) =
      traceOutRight ((Channel.ofEquiv (piProdEquiv m B A).symm).apply
        (((Channel.ofEquiv (Equiv.prodComm A B)).tensorPow m).apply Z)) := by
    rw [Channel.tensorPow_ofEquiv_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply,
      Channel.ofEquiv_apply]
    ext b₁ b₂
    simp only [traceOutLeft, traceOutRight, Matrix.submatrix_apply]
    refine Finset.sum_congr rfl fun a _ => rfl
  rw [hswap, traceOutRight_piProdEquiv_symm, ← Channel.comp_apply, ← Channel.tensorPow_comp_apply]
  rfl

/-- General-register routing protocol for any finite nonempty type `M`, using `Fintype.card M` copies of `ρ`. -/
def routeRegProtocol {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (M : Type) [Fintype M] [DecidableEq M] [Nonempty M] :
    GenProtocol n M (Fin 1) M M (Fin (Fintype.card M) → L) (Fin (Fintype.card M) → R) where
  KA := (parallelRouteProtocol p (Fintype.card M)).KA
  SA := (parallelRouteProtocol p (Fintype.card M)).SA
  KB := (parallelRouteProtocol p (Fintype.card M)).KB
  SB := (parallelRouteProtocol p (Fintype.card M)).SB
  firstAlice := fun x =>
    ((parallelRouteProtocol p (Fintype.card M)).firstAlice x).comp
      ((embedQubitsChan M).tensor (Channel.id (Fin (Fintype.card M) → L)))
  firstBob := (parallelRouteProtocol p (Fintype.card M)).firstBob
  lastAlice := fun x y =>
    (decodeQubitsChan M).comp ((parallelRouteProtocol p (Fintype.card M)).lastAlice x y)
  lastBob := fun x y =>
    (decodeQubitsChan M).comp ((parallelRouteProtocol p (Fintype.card M)).lastBob x y)

lemma routeRegProtocol_apply {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R]
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (M : Type) [Fintype M] [DecidableEq M] [Nonempty M]
    (ρ : Square (L × R)) (hρ : IsState ρ) (x y : Bits n) (X : Square M) :
    (routeRegProtocol p M).apply (tensorPowState ρ (Fintype.card M)) x y
      (Matrix.kronecker X (1 : Square (Fin 1))) =
    ((decodeQubitsChan M).tensor (decodeQubitsChan M)).apply
      ((parallelRouteProtocol p (Fintype.card M)).apply (tensorPowState ρ (Fintype.card M)) x y
        (Matrix.kronecker ((embedQubitsChan M).apply X) (1 : Square (Fin 1)))) := by
  let m := Fintype.card M
  have h1 :
      (routeRegProtocol p M).apply (tensorPowState ρ m) x y
        (Matrix.kronecker X (1 : Square (Fin 1))) =
      (((decodeQubitsChan M).comp ((parallelRouteProtocol p m).lastAlice x y)).tensor
        ((decodeQubitsChan M).comp ((parallelRouteProtocol p m).lastBob x y))).apply
        ((((((parallelRouteProtocol p m).firstAlice x).comp
              ((embedQubitsChan M).tensor (Channel.id (Fin m → L)))).tensor
            ((parallelRouteProtocol p m).firstBob y)).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
            swapMiddle swapMiddle)).submatrix swapMiddle swapMiddle) := by
    rw [Channel.tensor_apply, Channel.tensor_apply]
    unfold GenProtocol.apply routeRegProtocol Channel.applyPair
    rfl
  rw [h1]
  rw [Channel.tensor_comp_apply (decodeQubitsChan M) _ (decodeQubitsChan M) _, Channel.comp_apply]
  apply congrArg ((decodeQubitsChan M).tensor (decodeQubitsChan M)).apply
  have hpre :
      (((((parallelRouteProtocol p m).firstAlice x).comp
          ((embedQubitsChan M).tensor (Channel.id (Fin m → L)))).tensor
        ((parallelRouteProtocol p m).firstBob y)).apply
        ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
          swapMiddle swapMiddle)) =
      (((parallelRouteProtocol p m).firstAlice x).tensor
        ((parallelRouteProtocol p m).firstBob y)).apply
        ((Matrix.kronecker (Matrix.kronecker ((embedQubitsChan M).apply X) (1 : Square (Fin 1)))
          (tensorPowState ρ m)).submatrix swapMiddle swapMiddle) := by
    have hc := Channel.tensor_comp_apply
      ((parallelRouteProtocol p m).firstAlice x) ((embedQubitsChan M).tensor (Channel.id (Fin m → L)))
      ((parallelRouteProtocol p m).firstBob y) ((Channel.id (Fin 1)).tensor (Channel.id (Fin m → R)))
      ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
        swapMiddle swapMiddle)
    have hcongr :
        (((((parallelRouteProtocol p m).firstAlice x).comp
            ((embedQubitsChan M).tensor (Channel.id (Fin m → L)))).tensor
          ((parallelRouteProtocol p m).firstBob y)).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
            swapMiddle swapMiddle)) =
        (((((parallelRouteProtocol p m).firstAlice x).comp
            ((embedQubitsChan M).tensor (Channel.id (Fin m → L)))).tensor
          (((parallelRouteProtocol p m).firstBob y).comp
            ((Channel.id (Fin 1)).tensor (Channel.id (Fin m → R))))).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
            swapMiddle swapMiddle)) := by
      refine Channel.tensor_congr (fun _ => rfl) (fun W => ?_) _
      rw [Channel.comp_apply]
      congr 1
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change W = ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square (Fin 1)) (1 : Square (Fin m → R)) * W *
          (Matrix.kronecker (1 : Square (Fin 1)) (1 : Square (Fin m → R)))ᴴ
      simp
    rw [hcongr, hc, Channel.comp_apply]
    congr 1
    rw [Channel.tensor_swapMiddle_apply]
    congr 1
    have hss : (((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m)).submatrix
        swapMiddle swapMiddle).submatrix swapMiddle swapMiddle) =
        Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) (tensorPowState ρ m) := by
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    rw [hss, Channel.tensor_apply_kronecker, Channel.tensor_apply_kronecker, Channel.id_apply]
    have hid2 : ((Channel.id (Fin m → L)).tensor (Channel.id (Fin m → R))).apply (tensorPowState ρ m) =
        tensorPowState ρ m := by
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square (Fin m → L)) (1 : Square (Fin m → R)) * tensorPowState ρ m *
          (Matrix.kronecker (1 : Square (Fin m → L)) (1 : Square (Fin m → R)))ᴴ = _
      simp
    rw [hid2]
  rw [hpre]
  unfold GenProtocol.apply
  rw [Channel.tensor_apply, Channel.tensor_apply]

lemma traceOutRight_tensor_channel {A₁ B₁ A₂ B₂ : Type}
    [DecidableEq A₁] [DecidableEq A₂] [Fintype A₁] [Fintype B₁] [Fintype A₂] [Fintype B₂]
    (Φ : Channel A₁ B₁) (Ψ : Channel A₂ B₂) (X : Square (A₁ × A₂)) :
    traceOutRight ((Φ.tensor Ψ).apply X) = Φ.apply (traceOutRight X) := by
  rw [Channel.tensor_apply, Channel.applyPair]
  ext b₁ b₂
  simp only [traceOutRight, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hswap :
      ∑ d : B₂, ∑ j : Fin Ψ.count,
        ∑ p₂ : A₁ × A₂,
          (∑ p₁ : A₁ × A₂, (Φ.kraus i b₁ p₁.1 * Ψ.kraus j d p₁.2) * X p₁ p₂) *
            star (Φ.kraus i b₂ p₂.1 * Ψ.kraus j d p₂.2) =
      ∑ a₂ : A₁, ∑ a₁ : A₁,
        (Φ.kraus i b₁ a₁ *
          (∑ c₂ : A₂, ∑ c₁ : A₂, X (a₁, c₁) (a₂, c₂) *
            (∑ j : Fin Ψ.count, ∑ d : B₂, star (Ψ.kraus j d c₂) * Ψ.kraus j d c₁))) *
          star (Φ.kraus i b₂ a₂) := by
    simp_rw [Finset.sum_mul, Fintype.sum_prod_type]
    rw [Finset.sum_comm]
    have hinner : ∀ j : Fin Ψ.count,
        ∑ d : B₂, ∑ a₂ : A₁, ∑ c₂ : A₂, ∑ a₁ : A₁, ∑ c₁ : A₂,
          ((Φ.kraus i b₁ a₁ * Ψ.kraus j d c₁) * X (a₁, c₁) (a₂, c₂)) *
            star (Φ.kraus i b₂ a₂ * Ψ.kraus j d c₂) =
        ∑ a₂ : A₁, ∑ a₁ : A₁, ∑ c₂ : A₂, ∑ c₁ : A₂,
          (Φ.kraus i b₁ a₁ * X (a₁, c₁) (a₂, c₂) * star (Φ.kraus i b₂ a₂)) *
            (∑ d : B₂, star (Ψ.kraus j d c₂) * Ψ.kraus j d c₁) := by
      intro j
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun a₂ _ => ?_
      rw [Finset.sum_comm]
      have h2 : ∀ c₂ : A₂,
          ∑ d : B₂, ∑ a₁ : A₁, ∑ c₁ : A₂,
            ((Φ.kraus i b₁ a₁ * Ψ.kraus j d c₁) * X (a₁, c₁) (a₂, c₂)) *
              star (Φ.kraus i b₂ a₂ * Ψ.kraus j d c₂) =
          ∑ a₁ : A₁, ∑ c₁ : A₂,
            (Φ.kraus i b₁ a₁ * X (a₁, c₁) (a₂, c₂) * star (Φ.kraus i b₂ a₂)) *
              (∑ d : B₂, star (Ψ.kraus j d c₂) * Ψ.kraus j d c₁) := by
        intro c₂
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun a₁ _ => ?_
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun c₁ _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun d _ => ?_
        simp only [star_mul']; ring
      rw [Finset.sum_congr rfl fun c₂ _ => h2 c₂, Finset.sum_comm]
    rw [Finset.sum_congr rfl fun j _ => hinner j, Finset.sum_comm]
    refine Finset.sum_congr rfl fun a₂ _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun a₁ _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun c₂ _ => ?_
    rw [Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun c₁ _ => ?_
    rw [Finset.mul_sum, Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun j _ => by ring
  rw [hswap]
  refine Finset.sum_congr rfl fun a₂ _ => ?_
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a₁ _ => ?_
  congr 1; congr 1
  have htp : ∀ c₂ c₁ : A₂,
      ∑ j : Fin Ψ.count, ∑ d : B₂, star (Ψ.kraus j d c₂) * Ψ.kraus j d c₁ =
        if c₂ = c₁ then 1 else 0 := by
    intro c₂ c₁
    have h := congrFun (congrFun Ψ.tracePreserving c₂) c₁
    simpa [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
  simp_rw [htp]
  refine Finset.sum_congr rfl fun c₂ _ => ?_
  rw [Finset.sum_eq_single c₂]
  · simp
  · intro c₁ _ hc₁; simp [Ne.symm hc₁]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma traceOutLeft_tensor_channel {A₁ B₁ A₂ B₂ : Type}
    [DecidableEq A₁] [DecidableEq A₂] [Fintype A₁] [Fintype B₁] [Fintype A₂] [Fintype B₂]
    (Φ : Channel A₁ B₁) (Ψ : Channel A₂ B₂) (X : Square (A₁ × A₂)) :
    traceOutLeft ((Φ.tensor Ψ).apply X) = Ψ.apply (traceOutLeft X) := by
  have hswap : traceOutLeft ((Φ.tensor Ψ).apply X) =
      traceOutRight ((Ψ.tensor Φ).apply (X.submatrix Prod.swap Prod.swap)) := by
    rw [Channel.tensor_apply, Channel.tensor_apply, Channel.applyPair, Channel.applyPair]
    ext d₁ d₂
    simp only [traceOutLeft, traceOutRight, Matrix.sum_apply]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
    simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
      Matrix.kroneckerMap_apply, Matrix.submatrix_apply, Prod.swap_prod_mk]
    rw [← Equiv.sum_comp (Equiv.prodComm A₂ A₁)]
    refine Finset.sum_congr rfl fun ⟨a₂, c₂⟩ _ => ?_
    simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
    have hL :
        ∑ p : A₁ × A₂, (Φ.kraus i b p.1 * Ψ.kraus j d₁ p.2) * X p (c₂, a₂) =
        ∑ p : A₂ × A₁, (Ψ.kraus j d₁ p.1 * Φ.kraus i b p.2) * X p.swap (c₂, a₂) := by
      rw [← Equiv.sum_comp (Equiv.prodComm A₂ A₁)]
      refine Finset.sum_congr rfl fun ⟨a₁, c₁⟩ _ => by
        simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]; ring
    rw [hL]
    simp only [star_mul']
    ring
  rw [hswap, traceOutRight_tensor_channel]
  rfl

lemma Channel.tensorPow_id_apply (A : Type) [DecidableEq A] [Fintype A]
    (m : ℕ) (W : Square (Fin m → A)) :
    ((Channel.id A).tensorPow m).apply W = W := by
  induction m with
  | zero =>
    rw [Channel.tensorPow_zero_apply]
    ext a b
    rw [Subsingleton.elim a Fin.elim0, Subsingleton.elim b Fin.elim0]
    rfl
  | succ j ih =>
    rw [Channel.tensorPow_succ_apply]
    have h2 : ((Channel.id A).tensor ((Channel.id A).tensorPow j)).apply
        (W.submatrix (finSuccFunEquiv A j).symm (finSuccFunEquiv A j).symm) =
        ((Channel.id A).tensor (Channel.id (Fin j → A))).apply
        (W.submatrix (finSuccFunEquiv A j).symm (finSuccFunEquiv A j).symm) :=
      Channel.tensor_congr (fun _ => rfl) (fun U => by rw [ih, Channel.id_apply]) _
    rw [h2, Channel.tensor_apply]
    unfold Channel.applyPair Channel.id
    change Matrix.submatrix (∑ _ : Fin 1, ∑ _ : Fin 1,
      Matrix.kronecker (1 : Square A) (1 : Square (Fin j → A)) *
        W.submatrix (finSuccFunEquiv A j).symm (finSuccFunEquiv A j).symm *
        (Matrix.kronecker (1 : Square A) (1 : Square (Fin j → A)))ᴴ)
      (finSuccFunEquiv A j) (finSuccFunEquiv A j) = W
    have h11 : Matrix.kronecker (1 : Square A) (1 : Square (Fin j → A)) = 1 :=
      Matrix.one_kronecker_one
    rw [Fin.sum_univ_one, Fin.sum_univ_one, h11, Matrix.one_mul, Matrix.conjTranspose_one,
      Matrix.mul_one]
    ext f₁ f₂
    simp only [Matrix.submatrix_apply, finSuccFunEquiv_apply, finSuccFunEquiv_symm_apply]
    have h1 : Fin.cons (f₁ 0) (fun t => f₁ t.succ) = f₁ := by
      funext t; refine Fin.cases ?_ ?_ t <;> simp
    have h2' : Fin.cons (f₂ 0) (fun t => f₂ t.succ) = f₂ := by
      funext t; refine Fin.cases ?_ ?_ t <;> simp
    rw [h1, h2']

/-- General-register routing diamond-norm bound: error ≤ `(Fintype.card M) * ε`. -/
lemma routeRegProtocol_diamondAtMost {n : ℕ} {L R : Type} [DecidableEq L] [DecidableEq R]
    [Fintype L] [Fintype R] {g : Bits n → Bits n → Bool}
    {ρ : Square (L × R)} (hρ : IsState ρ) {ε : ℝ}
    (p : Protocol n (Fin 2) (Fin 1) (Fin 2) (Fin 2) L R)
    (hp : ∀ x y, DiamondAtMost
      (fun X =>
        let Y := p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if g x y then traceOutLeft Y else traceOutRight Y)
      id ε)
    (M : Type) [Fintype M] [DecidableEq M] [Nonempty M] (x y : Bits n) :
    DiamondAtMost
      (fun X =>
        let Y := (routeRegProtocol p M).apply (tensorPowState ρ (Fintype.card M)) x y
          (Matrix.kronecker X (1 : Square (Fin 1)))
        if g x y then traceOutLeft Y else traceOutRight Y)
      id ((Fintype.card M : ℝ) * ε) := by
  have hε : 0 ≤ ε := diamondAtMost_nonneg (hp x y)
  let m := Fintype.card M
  have hmε : 0 ≤ (m : ℝ) * ε := by positivity
  have hidPow : ((Channel.id (Fin 2)).tensorPow m).apply = id :=
    funext (Channel.tensorPow_id_apply (Fin 2) m)
  by_cases hg : g x y = true
  · have hsingle : DiamondAtMost
        ((Channel.traceOutLeftChan (Fin 2) (Fin 2)).comp (singleRouteChannel p ρ hρ x y)).apply
        (Channel.id (Fin 2)).apply ε := by
      have hL : ((Channel.traceOutLeftChan (Fin 2) (Fin 2)).comp
          (singleRouteChannel p ρ hρ x y)).apply =
          (fun X =>
            let Y := p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
            if g x y then traceOutLeft Y else traceOutRight Y) := by
        funext X
        simp only [Channel.comp_apply, Channel.traceOutLeftChan_apply, singleRouteChannel_apply,
          hg, ↓reduceIte]
      have hR : (Channel.id (Fin 2)).apply = id := funext Channel.id_apply
      rw [hL, hR]; exact hp x y
    have hpow := diamondAtMost_tensorPow hε hsingle m
    rw [hidPow] at hpow
    have hL :
        (fun X =>
          let Y := (routeRegProtocol p M).apply (tensorPowState ρ m) x y
            (Matrix.kronecker X (1 : Square (Fin 1)))
          if g x y then traceOutLeft Y else traceOutRight Y) =
        (decodeQubitsChan M).apply ∘
          ((((Channel.traceOutLeftChan (Fin 2) (Fin 2)).comp
              (singleRouteChannel p ρ hρ x y)).tensorPow m).apply ∘
            (embedQubitsChan M).apply) := by
      funext X
      simp only [hg, ↓reduceIte, Function.comp_apply]
      rw [routeRegProtocol_apply p M ρ hρ x y X, traceOutLeft_tensor_channel,
        parallelRouteProtocol_apply p ρ hρ m x y, traceOutLeft_piProdEquiv_symm,
        Channel.tensorPow_comp_apply, Channel.comp_apply]
    have hR : (id : Square M → Square M) =
        (decodeQubitsChan M).apply ∘ (id ∘ (embedQubitsChan M).apply) := by
      funext X
      simp only [Function.comp_apply, id_eq, ← Channel.comp_apply,
        decodeQubitsChan, embedQubitsChan, decodeInjChan_comp_embedInjChan]
    rw [hL, hR]
    exact diamondAtMost_comp_left (decodeQubitsChan M)
      (diamondAtMost_comp_right (embedQubitsChan M) hmε hpow)
  · have hgf : g x y = false := Bool.eq_false_iff.mpr hg
    have hsingle : DiamondAtMost
        ((Channel.traceOutRightChan (Fin 2) (Fin 2)).comp (singleRouteChannel p ρ hρ x y)).apply
        (Channel.id (Fin 2)).apply ε := by
      have hL : ((Channel.traceOutRightChan (Fin 2) (Fin 2)).comp
          (singleRouteChannel p ρ hρ x y)).apply =
          (fun X =>
            let Y := p.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
            if g x y then traceOutLeft Y else traceOutRight Y) := by
        funext X
        simp only [Channel.comp_apply, Channel.traceOutRightChan_apply, singleRouteChannel_apply,
          hgf, Bool.false_eq_true, ↓reduceIte]
      have hR : (Channel.id (Fin 2)).apply = id := funext Channel.id_apply
      rw [hL, hR]; exact hp x y
    have hpow := diamondAtMost_tensorPow hε hsingle m
    rw [hidPow] at hpow
    have hL :
        (fun X =>
          let Y := (routeRegProtocol p M).apply (tensorPowState ρ m) x y
            (Matrix.kronecker X (1 : Square (Fin 1)))
          if g x y then traceOutLeft Y else traceOutRight Y) =
        (decodeQubitsChan M).apply ∘
          ((((Channel.traceOutRightChan (Fin 2) (Fin 2)).comp
              (singleRouteChannel p ρ hρ x y)).tensorPow m).apply ∘
            (embedQubitsChan M).apply) := by
      funext X
      simp only [hgf, Bool.false_eq_true, ↓reduceIte, Function.comp_apply]
      rw [routeRegProtocol_apply p M ρ hρ x y X, traceOutRight_tensor_channel,
        parallelRouteProtocol_apply p ρ hρ m x y, traceOutRight_piProdEquiv_symm,
        Channel.tensorPow_comp_apply, Channel.comp_apply]
    have hR : (id : Square M → Square M) =
        (decodeQubitsChan M).apply ∘ (id ∘ (embedQubitsChan M).apply) := by
      funext X
      simp only [Function.comp_apply, id_eq, ← Channel.comp_apply,
        decodeQubitsChan, embedQubitsChan, decodeInjChan_comp_embedInjChan]
    rw [hL, hR]
    exact diamondAtMost_comp_left (decodeQubitsChan M)
      (diamondAtMost_comp_right (embedQubitsChan M) hmε hpow)

/-! #### 8.3 Stinespring Dilations, Isometric Purifications, & Step 4 Alice-Only Protocol -/

lemma Channel.count_pos {A B : Type} [DecidableEq A] [Fintype A] [Fintype B] [Nonempty A]
    (Φ : Channel A B) : 0 < Φ.count := by
  by_contra h
  have h0 : Φ.count = 0 := by omega
  have hp := congrFun (congrFun Φ.tracePreserving (Classical.arbitrary A)) (Classical.arbitrary A)
  rw [Matrix.sum_apply, Matrix.one_apply_eq] at hp
  have hsum0 : ∑ k : Fin Φ.count, ((Φ.kraus k)ᴴ * Φ.kraus k) (Classical.arbitrary A) (Classical.arbitrary A) = 0 := by
    refine Finset.sum_eq_zero fun k _ => ?_
    have hk := k.isLt; omega
  rw [hsum0] at hp
  exact zero_ne_one hp

/-- Stinespring dilation isometry `Q → AOut × (BOut × Fin c)` for any channel `T : Q → AOut × BOut`
with `T.count ≤ c`. -/
def stinespringIso {Q AOut BOut : Type} [DecidableEq Q] [Fintype Q] [Fintype AOut] [Fintype BOut]
    (T : Channel Q (AOut × BOut)) (c : ℕ) : Matrix (AOut × (BOut × Fin c)) Q ℂ :=
  Matrix.of fun p q =>
    if hk : p.2.2.val < T.count then T.kraus ⟨p.2.2.val, hk⟩ (p.1, p.2.1) q else 0

lemma stinespringIso_isometry {Q AOut BOut : Type}
    [DecidableEq Q] [Fintype Q] [Fintype AOut] [Fintype BOut]
    (T : Channel Q (AOut × BOut)) (c : ℕ) (hc : T.count ≤ c) :
    (stinespringIso T c)ᴴ * stinespringIso T c = 1 := by
  ext q₁ q₂
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, stinespringIso, Matrix.of_apply]
  have htp := congrFun (congrFun T.tracePreserving q₁) q₂
  rw [Matrix.sum_apply] at htp
  rw [← htp]
  let e : (AOut × (BOut × Fin c)) ≃ (Fin c × (AOut × BOut)) :=
    { toFun := fun p => (p.2.2, (p.1, p.2.1))
      invFun := fun q => (q.2.1, (q.2.2, q.1))
      left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
      right_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl }
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  dsimp only [e, Equiv.coe_fn_symm_mk]
  have hterm : ∀ k : Fin c,
      ∑ p : AOut × BOut,
        star (if hk : k.val < T.count then T.kraus ⟨k.val, hk⟩ p q₁ else 0) *
          (if hk : k.val < T.count then T.kraus ⟨k.val, hk⟩ p q₂ else 0) =
      if hk : k.val < T.count then ((T.kraus ⟨k.val, hk⟩)ᴴ * T.kraus ⟨k.val, hk⟩) q₁ q₂ else 0 := by
    intro k
    by_cases hk : k.val < T.count
    · simp only [hk, ↓reduceDIte, Matrix.mul_apply, Matrix.conjTranspose_apply]
    · simp [hk]
  rw [Finset.sum_congr rfl fun k _ => hterm k]
  let g : ℕ → ℂ := fun j => if hj : j < T.count then ((T.kraus ⟨j, hj⟩)ᴴ * T.kraus ⟨j, hj⟩) q₁ q₂ else 0
  have hL : (∑ k : Fin c, if hk : k.val < T.count then
      ((T.kraus ⟨k.val, hk⟩)ᴴ * T.kraus ⟨k.val, hk⟩) q₁ q₂ else 0) =
      ∑ j ∈ Finset.range c, g j := by
    rw [Fin.sum_univ_eq_sum_range g c]
  have hR : (∑ k : Fin T.count, ((T.kraus k)ᴴ * T.kraus k) q₁ q₂) =
      ∑ j ∈ Finset.range T.count, g j := by
    rw [← Fin.sum_univ_eq_sum_range g T.count]
    refine Finset.sum_congr rfl fun k _ => by simp [g, k.isLt]
  rw [hL, hR]
  symm
  refine Finset.sum_subset (Finset.range_mono hc) fun j hj hjnot => ?_
  rw [Finset.mem_range] at hj hjnot
  simp [g, hjnot]

lemma traceOutE_stinespring {Q AOut BOut : Type}
    [DecidableEq Q] [DecidableEq AOut] [DecidableEq BOut]
    [Fintype Q] [Fintype AOut] [Fintype BOut]
    (T : Channel Q (AOut × BOut)) (c : ℕ) (hc : T.count ≤ c) (X : Square Q) :
    ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut (Fin c))).apply
      ((Channel.ofIsometry (stinespringIso T c) (stinespringIso_isometry T c hc)).apply X) =
    T.apply X := by
  rw [Channel.ofIsometry_apply, Channel.tensor_apply]
  set M := stinespringIso T c * X * (stinespringIso T c)ᴴ
  unfold Channel.applyPair Channel.id
  change (∑ _ : Fin 1, ∑ k : Fin (Channel.traceOutRightChan BOut (Fin c)).count, _) = _
  simp only [Fin.sum_univ_one]
  unfold Channel.traceOutRightChan Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin c))]
  simp only [Equiv.symm_apply_apply]
  ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
  have hterm : ∀ k : Fin c,
      ∑ p₂ : AOut × (BOut × Fin c),
        (∑ p₁ : AOut × (BOut × Fin c),
          ((if a₁ = p₁.1 then (1 : ℂ) else 0) * (if p₁.2 = (b₁, k) then 1 else 0)) * M p₁ p₂) *
          star ((if a₂ = p₂.1 then (1 : ℂ) else 0) * (if p₂.2 = (b₂, k) then 1 else 0)) =
      if hk : k.val < T.count then
        (T.kraus ⟨k.val, hk⟩ * X * (T.kraus ⟨k.val, hk⟩)ᴴ) (a₁, b₁) (a₂, b₂)
      else 0 := by
    intro k
    rw [Finset.sum_eq_single (a₂, (b₂, k))]
    · rw [Finset.sum_eq_single (a₁, (b₁, k))]
      · simp only [↓reduceIte, mul_one, one_mul, star_one, M, Matrix.mul_apply,
          Matrix.conjTranspose_apply, stinespringIso, Matrix.of_apply]
        by_cases hk : k.val < T.count
        · simp only [hk, ↓reduceDIte]
        · simp [hk]
      · intro p₁ _ hp₁
        have hzero : (if a₁ = p₁.1 then (1 : ℂ) else 0) * (if p₁.2 = (b₁, k) then 1 else 0) = 0 := by
          by_cases h1 : a₁ = p₁.1
          · have h2 : p₁.2 ≠ (b₁, k) := fun hc2 => hp₁ (Prod.ext h1.symm hc2)
            simp [h2]
          · simp [h1]
        rw [hzero, zero_mul]
      · intro h; exact absurd (Finset.mem_univ _) h
    · intro p₂ _ hp₂
      have hzero : (if a₂ = p₂.1 then (1 : ℂ) else 0) * (if p₂.2 = (b₂, k) then 1 else 0) = 0 := by
        by_cases h1 : a₂ = p₂.1
        · have h2 : p₂.2 ≠ (b₂, k) := fun hc2 => hp₂ (Prod.ext h1.symm hc2)
          simp [h2]
        · simp [h1]
      rw [hzero, star_zero, mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [Finset.sum_congr rfl fun k _ => hterm k]
  change _ = ∑ k : Fin T.count, (T.kraus k * X * (T.kraus k)ᴴ) (a₁, b₁) (a₂, b₂)
  let g : ℕ → ℂ := fun j => if hj : j < T.count then
    (T.kraus ⟨j, hj⟩ * X * (T.kraus ⟨j, hj⟩)ᴴ) (a₁, b₁) (a₂, b₂) else 0
  have hL : (∑ k : Fin c, if hk : k.val < T.count then
      (T.kraus ⟨k.val, hk⟩ * X * (T.kraus ⟨k.val, hk⟩)ᴴ) (a₁, b₁) (a₂, b₂) else 0) =
      ∑ j ∈ Finset.range c, g j := Fin.sum_univ_eq_sum_range g c
  have hR : (∑ k : Fin T.count, (T.kraus k * X * (T.kraus k)ᴴ) (a₁, b₁) (a₂, b₂)) =
      ∑ j ∈ Finset.range T.count, g j := by
    rw [← Fin.sum_univ_eq_sum_range g T.count]
    refine Finset.sum_congr rfl fun k _ => by simp [g, k.isLt]
  rw [hL, hR]
  symm
  refine Finset.sum_subset (Finset.range_mono hc) fun j hj hjnot => ?_
  rw [Finset.mem_range] at hj hjnot
  simp [g, hjnot]

/-- Purify Alice's Round-1 channel `F : XA × SA → KA × MA` into an isometry `(KA × Fin F.count) × MA`. -/
def purifyAliceIso {XA SA KA MA : Type} [DecidableEq XA] [DecidableEq SA]
    [Fintype XA] [Fintype SA] [Fintype KA] [Fintype MA]
    (F : Channel (XA × SA) (KA × MA)) :
    Matrix ((KA × Fin F.count) × MA) (XA × SA) ℂ :=
  Matrix.of fun p x => F.kraus p.1.2 (p.1.1, p.2) x

lemma purifyAliceIso_isometry {XA SA KA MA : Type} [DecidableEq XA] [DecidableEq SA]
    [Fintype XA] [Fintype SA] [Fintype KA] [Fintype MA]
    (F : Channel (XA × SA) (KA × MA)) :
    (purifyAliceIso F)ᴴ * purifyAliceIso F = 1 := by
  ext x₁ x₂
  have htp := congrFun (congrFun F.tracePreserving x₁) x₂
  rw [Matrix.sum_apply] at htp
  rw [← htp]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, purifyAliceIso, Matrix.of_apply]
  let e : ((KA × Fin F.count) × MA) ≃ (Fin F.count × (KA × MA)) :=
    { toFun := fun p => (p.1.2, (p.1.1, p.2))
      invFun := fun q => ((q.2.1, q.1), q.2.2)
      left_inv := fun ⟨⟨_, _⟩, _⟩ => rfl
      right_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl }
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  rfl

lemma traceOutEnv_purifyAlice {XA SA KA MA : Type}
    [DecidableEq XA] [DecidableEq SA] [DecidableEq KA] [DecidableEq MA]
    [Fintype XA] [Fintype SA] [Fintype KA] [Fintype MA]
    (F : Channel (XA × SA) (KA × MA)) (X : Square (XA × SA)) :
    ((Channel.traceOutRightChan KA (Fin F.count)).tensor (Channel.id MA)).apply
      ((Channel.ofIsometry (purifyAliceIso F) (purifyAliceIso_isometry F)).apply X) =
    F.apply X := by
  rw [Channel.ofIsometry_apply, ← amplify_channel_eq_tensor]
  ext ⟨k₁, m₁⟩ ⟨k₂, m₂⟩
  rw [amplify]
  change (Channel.traceOutRightChan KA (Fin F.count)).apply
    (Matrix.of fun a b => (purifyAliceIso F * X * (purifyAliceIso F)ᴴ) (a, m₁) (b, m₂)) k₁ k₂ = _
  rw [Channel.traceOutRightChan_apply, traceOutRight]
  simp only [Channel.apply, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
    purifyAliceIso, Matrix.of_apply]

/-- Purify Bob's Round-1 channel `F : XB × SB → MB × KB` into an isometry `MB × (KB × Fin F.count)`. -/
def purifyBobIso {XB SB MB KB : Type} [DecidableEq XB] [DecidableEq SB]
    [Fintype XB] [Fintype SB] [Fintype MB] [Fintype KB]
    (F : Channel (XB × SB) (MB × KB)) :
    Matrix (MB × (KB × Fin F.count)) (XB × SB) ℂ :=
  Matrix.of fun p x => F.kraus p.2.2 (p.1, p.2.1) x

lemma purifyBobIso_isometry {XB SB MB KB : Type} [DecidableEq XB] [DecidableEq SB]
    [Fintype XB] [Fintype SB] [Fintype MB] [Fintype KB]
    (F : Channel (XB × SB) (MB × KB)) :
    (purifyBobIso F)ᴴ * purifyBobIso F = 1 := by
  ext x₁ x₂
  have htp := congrFun (congrFun F.tracePreserving x₁) x₂
  rw [Matrix.sum_apply] at htp
  rw [← htp]
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, purifyBobIso, Matrix.of_apply]
  let e : (MB × (KB × Fin F.count)) ≃ (Fin F.count × (MB × KB)) :=
    { toFun := fun p => (p.2.2, (p.1, p.2.1))
      invFun := fun q => (q.2.1, (q.2.2, q.1))
      left_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl
      right_inv := fun ⟨_, ⟨_, _⟩⟩ => rfl }
  rw [← Equiv.sum_comp e.symm, Fintype.sum_prod_type]
  rfl

lemma traceOutEnv_purifyBob {XB SB MB KB : Type}
    [DecidableEq XB] [DecidableEq SB] [DecidableEq MB] [DecidableEq KB]
    [Fintype XB] [Fintype SB] [Fintype MB] [Fintype KB]
    (F : Channel (XB × SB) (MB × KB)) (X : Square (XB × SB)) :
    ((Channel.id MB).tensor (Channel.traceOutRightChan KB (Fin F.count))).apply
      ((Channel.ofIsometry (purifyBobIso F) (purifyBobIso_isometry F)).apply X) =
    F.apply X := by
  rw [Channel.ofIsometry_apply, Channel.tensor_apply]
  unfold Channel.applyPair Channel.id
  change (∑ _ : Fin 1, ∑ c : Fin (Channel.traceOutRightChan KB (Fin F.count)).count, _) = _
  simp only [Fin.sum_univ_one]
  unfold Channel.traceOutRightChan Channel.apply
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin (Fin F.count))]
  simp only [Equiv.symm_apply_apply]
  ext ⟨m₁, k₁⟩ ⟨m₂, k₂⟩
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.of_apply,
    Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply, purifyBobIso]
  refine Finset.sum_congr rfl fun e _ => ?_
  rw [Finset.sum_eq_single (m₂, (k₂, e))]
  · rw [Finset.sum_eq_single (m₁, (k₁, e))]
    · simp
    · intro p₁ _ hp₁
      have hz : (if m₁ = p₁.1 then (1 : ℂ) else 0) * (if p₁.2 = (k₁, e) then 1 else 0) = 0 := by
        by_cases h1 : m₁ = p₁.1
        · have h2 : p₁.2 ≠ (k₁, e) := fun hc2 => hp₁ (Prod.ext h1.symm hc2)
          simp [h2]
        · simp [h1]
      rw [hz, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro p₂ _ hp₂
    have hz : (if m₂ = p₂.1 then (1 : ℂ) else 0) * (if p₂.2 = (k₂, e) then 1 else 0) = 0 := by
      by_cases h1 : m₂ = p₂.1
      · have h2 : p₂.2 ≠ (k₂, e) := fun hc2 => hp₂ (Prod.ext h1.symm hc2)
        simp [h2]
      · simp [h1]
    rw [hz, star_zero, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- Reindexing equivalences for Step 4 Alice-only protocol. -/
def step4EncOutEquiv (KA' MA MB KB' : Type) :
    (KA' × MA) × (MB × KB') ≃ (KA' × KB') × (MA × MB) where
  toFun := fun p => ((p.1.1, p.2.2), (p.1.2, p.2.1))
  invFun := fun q => ((q.1.1, q.2.1), (q.2.2, q.1.2))
  left_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨⟨_, _⟩, ⟨_, _⟩⟩ => rfl

def step4AliceInEquiv (K' MA MB LA LB : Type) :
    (K' × (MA × MB)) × (LA × LB) ≃ K' × ((MA × LA) × (MB × LB)) where
  toFun := fun p => (p.1.1, ((p.1.2.1, p.2.1), (p.1.2.2, p.2.2)))
  invFun := fun q => ((q.1, (q.2.1.1, q.2.2.1)), (q.2.1.2, q.2.2.2))
  left_inv := fun ⟨⟨_, ⟨_, _⟩⟩, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨_, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl

def step4AliceOutEquiv (KA' KB' KAp SAp KBp Sbp : Type) :
    (KA' × KB') × ((KAp × SAp) × (KBp × Sbp)) ≃ (KA' × (KAp × KBp)) × (KB' × (SAp × Sbp)) where
  toFun := fun p => ((p.1.1, (p.2.1.1, p.2.2.1)), (p.1.2, (p.2.1.2, p.2.2.2)))
  invFun := fun q => ((q.1.1, q.2.1), ((q.1.2.1, q.2.2.1), (q.1.2.2, q.2.2.2)))
  left_inv := fun ⟨⟨_, _⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl
  right_inv := fun ⟨⟨_, ⟨_, _⟩⟩, ⟨_, ⟨_, _⟩⟩⟩ => rfl

def step4BobInEquiv (RA RB : Type) :
    Fin 1 × (RA × RB) ≃ (Fin 1 × RA) × (Fin 1 × RB) where
  toFun := fun p => ((p.1, p.2.1), (p.1, p.2.2))
  invFun := fun q => (q.1.1, (q.1.2, q.2.2))
  left_inv := fun ⟨u, ⟨_, _⟩⟩ => by rw [Fin.eq_zero u]
  right_inv := fun ⟨⟨u, _⟩, ⟨v, _⟩⟩ => by rw [Fin.eq_zero u, Fin.eq_zero v]

def step4LastEquiv (K' X₁ X₂ Y₁ Y₂ : Type) :
    (K' × (X₁ × X₂)) × (Y₁ × Y₂) ≃ K' × ((X₁ × Y₁) × (X₂ × Y₂)) where
  toFun := fun p => (p.1.1, ((p.1.2.1, p.2.1), (p.1.2.2, p.2.2)))
  invFun := fun q => ((q.1, (q.2.1.1, q.2.2.1)), (q.2.1.2, q.2.2.2))
  left_inv := fun ⟨⟨_, ⟨_, _⟩⟩, ⟨_, _⟩⟩ => rfl
  right_inv := fun ⟨_, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl

def step4MidPostEquiv (KA' KB' MA MB : Type) :
    (KA' × KB') × ((MA × MA) × (MB × MB)) ≃ (KA' × (MA × MB)) × (KB' × (MA × MB)) where
  toFun := fun p => ((p.1.1, (p.2.1.1, p.2.2.1)), (p.1.2, (p.2.1.2, p.2.2.2)))
  invFun := fun q => ((q.1.1, q.2.1), ((q.1.2.1, q.2.2.1), (q.1.2.2, q.2.2.2)))
  left_inv := fun ⟨⟨_, _⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl
  right_inv := fun ⟨⟨_, ⟨_, _⟩⟩, ⟨_, ⟨_, _⟩⟩⟩ => rfl

/-- Step 4 Alice-only encoder `Q → (KA' × KB') × (MA × MB)`. -/
def step4Enc {Q AOut BOut E SA_aux SB_aux : Type}
    [DecidableEq Q] [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [Fintype Q] [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux]
    (V₀ : Matrix (AOut × (BOut × E)) Q ℂ) (hV₀ : V₀ᴴ * V₀ = 1)
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (η_aux : Square (SA_aux × SB_aux)) (hη_aux : IsState η_aux) :
    Channel Q
      (((aux.KA × Fin (aux.firstAlice Fin.elim0).count) ×
        (aux.KB × Fin (aux.firstBob Fin.elim0).count)) ×
       (aux.SA × aux.SB)) :=
  (Channel.ofEquiv (step4EncOutEquiv _ aux.SA aux.SB _)).comp <|
    (((Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0))
        (purifyAliceIso_isometry _)).tensor
      (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0))
        (purifyBobIso_isometry _))).comp <|
      (Channel.ofEquiv (swapMiddleEquiv AOut (BOut × E) SA_aux SB_aux)).comp <|
        (Channel.prepareState (AOut × (BOut × E)) η_aux hη_aux).comp <|
          Channel.ofIsometry V₀ hV₀)

/-- Step 4 Round-2 decoders on Alice and Bob for `f = false` and `f = true`. -/
def step4DecA {AOut BOut E SA_aux SB_aux : Type}
    [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux] [Nonempty AOut] [Nonempty SA_aux]
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (b : Bool) :
    Channel ((aux.KA × Fin (aux.firstAlice Fin.elim0).count) × (aux.SA × aux.SB)) AOut :=
  if b then
    (aux.lastAlice Fin.elim0 Fin.elim0).comp <|
      (Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor
        (Channel.traceOutLeftChan aux.SA aux.SB)
  else
    (Channel.traceOutRightChan AOut SA_aux).comp <|
      (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0))
        (purifyAliceIso_isometry _)).comp <|
        (Channel.id (aux.KA × Fin (aux.firstAlice Fin.elim0).count)).tensor
          (Channel.traceOutRightChan aux.SA aux.SB)

def step4DecB {AOut BOut E SA_aux SB_aux : Type}
    [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux] [Nonempty BOut] [Nonempty E] [Nonempty SB_aux]
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (b : Bool) :
    Channel ((aux.KB × Fin (aux.firstBob Fin.elim0).count) × (aux.SA × aux.SB)) BOut :=
  if b then
    (Channel.traceOutRightChan BOut E).comp <|
      (aux.lastBob Fin.elim0 Fin.elim0).comp <|
        (Channel.ofEquiv (Equiv.prodComm aux.KB aux.SA)).comp <|
          (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)).tensor
            (Channel.traceOutRightChan aux.SA aux.SB)
  else
    (Channel.traceOutRightChan BOut E).comp <|
      (Channel.traceOutRightChan (BOut × E) SB_aux).comp <|
        (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0))
          (purifyBobIso_isometry _)).comp <|
          (Channel.ofEquiv (Equiv.prodComm (aux.KB × Fin (aux.firstBob Fin.elim0).count) aux.SB)).comp <|
            (Channel.id (aux.KB × Fin (aux.firstBob Fin.elim0).count)).tensor
              (Channel.traceOutLeftChan aux.SA aux.SB)

/-- Step 4 Alice-only protocol combining `step4Enc`, `f`-routing of `M_A`, `¬f`-routing of `M_B`,
and conditional Round-2 decoding (`step4DecA`, `step4DecB`). -/
def step4Protocol {n : ℕ} {Q AOut BOut E SA_aux SB_aux LA RA LB RB : Type}
    [DecidableEq Q] [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [DecidableEq LA] [DecidableEq RA] [DecidableEq LB] [DecidableEq RB]
    [Fintype Q] [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux]
    [Fintype LA] [Fintype RA] [Fintype LB] [Fintype RB]
    [Nonempty AOut] [Nonempty BOut] [Nonempty E] [Nonempty SA_aux] [Nonempty SB_aux]
    (V₀ : Matrix (AOut × (BOut × E)) Q ℂ) (hV₀ : V₀ᴴ * V₀ = 1)
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (η_aux : Square (SA_aux × SB_aux)) (hη_aux : IsState η_aux)
    (f : Bits n → Bits n → Bool)
    (pA : GenProtocol n aux.SA (Fin 1) aux.SA aux.SA LA RA)
    (pB : GenProtocol n aux.SB (Fin 1) aux.SB aux.SB LB RB) :
    GenProtocol n Q (Fin 1) AOut BOut (LA × LB) (RA × RB) where
  KA := (aux.KA × Fin (aux.firstAlice Fin.elim0).count) × (pA.KA × pB.KA)
  SA := (aux.KB × Fin (aux.firstBob Fin.elim0).count) × (pA.SA × pB.SA)
  KB := pA.KB × pB.KB
  SB := pA.SB × pB.SB
  neKA := ⟨((Classical.arbitrary _, ⟨0, Channel.count_pos _⟩), (Classical.arbitrary _, Classical.arbitrary _))⟩
  neSA := ⟨((Classical.arbitrary _, ⟨0, Channel.count_pos _⟩), (Classical.arbitrary _, Classical.arbitrary _))⟩
  firstAlice := fun x =>
    ((Channel.ofEquiv (step4AliceOutEquiv _ _ pA.KA pA.SA pB.KA pB.SA)).comp <|
      ((Channel.id ((aux.KA × Fin (aux.firstAlice Fin.elim0).count) ×
          (aux.KB × Fin (aux.firstBob Fin.elim0).count))).tensor
        ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
        Channel.ofEquiv (step4AliceInEquiv _ aux.SA aux.SB LA LB)).comp <|
      (step4Enc V₀ hV₀ aux η_aux hη_aux).tensor (Channel.id (LA × LB))
  firstBob := fun y =>
    (Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
      ((pA.firstBob y).tensor (pB.firstBob y)).comp <|
        Channel.ofEquiv (step4BobInEquiv RA RB)
  lastAlice := fun x y =>
    (step4DecA aux (f x y)).comp <|
      ((Channel.id (aux.KA × Fin (aux.firstAlice Fin.elim0).count)).tensor
        ((pA.lastAlice x y).tensor (pB.lastAlice x y))).comp <|
        Channel.ofEquiv (step4LastEquiv _ pA.KA pB.KA pA.SB pB.SB)
  lastBob := fun x y =>
    (step4DecB aux (f x y)).comp <|
      ((Channel.id (aux.KB × Fin (aux.firstBob Fin.elim0).count)).tensor
        ((pA.lastBob x y).tensor (pB.lastBob x y))).comp <|
        Channel.ofEquiv (step4LastEquiv _ pA.SA pB.SA pA.KB pB.KB)

set_option maxHeartbeats 600000 in
/-- Exact operational factorization of `step4Protocol`: it equals
`(step4DecA ⊗ step4DecB) ∘ ofEquiv eMidPost ∘ (id_{KA' × KB'} ⊗ (chanA ⊗ chanB)) ∘ step4Enc`. -/
lemma step4Protocol_apply {n : ℕ} {Q AOut BOut E SA_aux SB_aux LA RA LB RB : Type}
    [DecidableEq Q] [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [DecidableEq LA] [DecidableEq RA] [DecidableEq LB] [DecidableEq RB]
    [Fintype Q] [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux]
    [Fintype LA] [Fintype RA] [Fintype LB] [Fintype RB]
    [Nonempty AOut] [Nonempty BOut] [Nonempty E] [Nonempty SA_aux] [Nonempty SB_aux]
    (V₀ : Matrix (AOut × (BOut × E)) Q ℂ) (hV₀ : V₀ᴴ * V₀ = 1)
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (η_aux : Square (SA_aux × SB_aux)) (hη_aux : IsState η_aux)
    (f : Bits n → Bits n → Bool)
    (pA : GenProtocol n aux.SA (Fin 1) aux.SA aux.SA LA RA)
    (pB : GenProtocol n aux.SB (Fin 1) aux.SB aux.SB LB RB)
    (σA : Square (LA × RA)) (hσA : IsState σA)
    (σB : Square (LB × RB)) (hσB : IsState σB)
    (x y : Bits n) (X : Square Q) :
    (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB).apply
      ((Matrix.kronecker σA σB).submatrix swapMiddle swapMiddle) x y
      (Matrix.kronecker X (1 : Square (Fin 1))) =
    ((step4DecA aux (f x y)).tensor (step4DecB aux (f x y))).apply
      ((Channel.ofEquiv (step4MidPostEquiv _ _ aux.SA aux.SB)).apply
        (((Channel.id ((aux.KA × Fin (aux.firstAlice Fin.elim0).count) ×
            (aux.KB × Fin (aux.firstBob Fin.elim0).count))).tensor
          (((pA.toChannel σA hσA x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SA (Fin 1)).symm)).tensor
           ((pB.toChannel σB hσB x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SB (Fin 1)).symm)))).apply
          ((step4Enc V₀ hV₀ aux η_aux hη_aux).apply X))) := by
  let KA' := aux.KA × Fin (aux.firstAlice Fin.elim0).count
  let KB' := aux.KB × Fin (aux.firstBob Fin.elim0).count
  let σ4 := (Matrix.kronecker σA σB).submatrix swapMiddle swapMiddle
  let chanA := (pA.toChannel σA hσA x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SA (Fin 1)).symm)
  let chanB := (pB.toChannel σB hσB x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SB (Fin 1)).symm)
  -- Step 1: Pull out `step4DecA ⊗ step4DecB` on the outside and `step4Enc` on the inside
  have hprot :
      (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB).apply σ4 x y
        (Matrix.kronecker X (1 : Square (Fin 1))) =
      (((step4DecA aux (f x y)).comp
          (((Channel.id KA').tensor ((pA.lastAlice x y).tensor (pB.lastAlice x y))).comp
            (Channel.ofEquiv (step4LastEquiv KA' pA.KA pB.KA pA.SB pB.SB)))).tensor
       ((step4DecB aux (f x y)).comp
          (((Channel.id KB').tensor ((pA.lastBob x y).tensor (pB.lastBob x y))).comp
            (Channel.ofEquiv (step4LastEquiv KB' pA.SA pB.SA pA.KB pB.KB))))).apply
        ((((((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
            (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
              Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).comp
              ((step4Enc V₀ hV₀ aux η_aux hη_aux).tensor (Channel.id (LA × LB)))).tensor
          ((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
            (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
              Channel.ofEquiv (step4BobInEquiv RA RB)))).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4).submatrix
            swapMiddle swapMiddle)).submatrix swapMiddle swapMiddle) := by
    rw [Channel.tensor_apply, Channel.tensor_apply]
    unfold GenProtocol.apply step4Protocol Channel.applyPair
    rfl
  rw [hprot]
  rw [Channel.tensor_comp_apply (step4DecA aux (f x y)) _ (step4DecB aux (f x y)) _,
    Channel.comp_apply]
  apply congrArg ((step4DecA aux (f x y)).tensor (step4DecB aux (f x y))).apply
  -- Pull `step4Enc` out from `firstAlice ⊗ firstBob`
  set Z := (step4Enc V₀ hV₀ aux η_aux hη_aux).apply X
  have hPullEnc :
      (((((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
          (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
            Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).comp
            ((step4Enc V₀ hV₀ aux η_aux hη_aux).tensor (Channel.id (LA × LB)))).tensor
        ((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
          (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
            Channel.ofEquiv (step4BobInEquiv RA RB)))).apply
        ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4).submatrix
          swapMiddle swapMiddle)) =
      (((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
          (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
            Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).tensor
        ((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
          (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
            Channel.ofEquiv (step4BobInEquiv RA RB)))).apply
        ((Matrix.kronecker (Matrix.kronecker Z (1 : Square (Fin 1))) σ4).submatrix
          swapMiddle swapMiddle) := by
    have hcongr :
        (((((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
            (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
              Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).comp
              ((step4Enc V₀ hV₀ aux η_aux hη_aux).tensor (Channel.id (LA × LB)))).tensor
          ((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
            (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
              Channel.ofEquiv (step4BobInEquiv RA RB)))).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4).submatrix
            swapMiddle swapMiddle)) =
        (((((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
            (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
              Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).comp
              ((step4Enc V₀ hV₀ aux η_aux hη_aux).tensor (Channel.id (LA × LB)))).tensor
          (((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
            (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
              Channel.ofEquiv (step4BobInEquiv RA RB))).comp
            ((Channel.id (Fin 1)).tensor (Channel.id (RA × RB))))).apply
          ((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4).submatrix
            swapMiddle swapMiddle)) := by
      refine Channel.tensor_congr (fun _ => rfl) (fun W => ?_) _
      symm
      rw [Channel.comp_apply]
      congr 1
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square (Fin 1)) (1 : Square (RA × RB)) * W *
          (Matrix.kronecker (1 : Square (Fin 1)) (1 : Square (RA × RB)))ᴴ = W
      simp
    rw [hcongr, Channel.tensor_comp_apply, Channel.comp_apply]
    congr 1
    rw [Channel.tensor_swapMiddle_apply]
    congr 1
    have hss : (((Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4).submatrix
        swapMiddle swapMiddle).submatrix swapMiddle swapMiddle) =
        Matrix.kronecker (Matrix.kronecker X (1 : Square (Fin 1))) σ4 := by
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    rw [hss, Channel.tensor_apply_kronecker, Channel.tensor_apply_kronecker, Channel.id_apply]
    have hid2 : ((Channel.id (LA × LB)).tensor (Channel.id (RA × RB))).apply σ4 = σ4 := by
      rw [Channel.tensor_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square (LA × LB)) (1 : Square (RA × RB)) * σ4 *
          (Matrix.kronecker (1 : Square (LA × LB)) (1 : Square (RA × RB)))ᴴ = _
      simp
    rw [hid2]
  rw [hPullEnc]
  -- Now prove the general identity for ANY `Z : Square ((KA' × KB') × (aux.SA × aux.SB))`!
  -- Factor Round 1 & Round 2 into `(id_{KA' × KB'} ⊗ (fA ⊗ fB))` and `(id_{KA' × KB'} ⊗ (lA ⊗ lB))`!
  -- Notice `id_{KA' × KB'}` passes straight through by tensoring `id_{KA'}` and `id_{KB'}`!
  have hMid :
      ((((Channel.id KA').tensor ((pA.lastAlice x y).tensor (pB.lastAlice x y))).comp
          (Channel.ofEquiv (step4LastEquiv KA' pA.KA pB.KA pA.SB pB.SB))).tensor
       (((Channel.id KB').tensor ((pA.lastBob x y).tensor (pB.lastBob x y))).comp
          (Channel.ofEquiv (step4LastEquiv KB' pA.SA pB.SA pA.KB pB.KB)))).apply
        ((((((Channel.ofEquiv (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)).comp <|
            (((Channel.id (KA' × KB')).tensor ((pA.firstAlice x).tensor (pB.firstAlice x))).comp <|
              Channel.ofEquiv (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB))).tensor
          ((Channel.ofEquiv (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).comp <|
            (((pA.firstBob y).tensor (pB.firstBob y)).comp <|
              Channel.ofEquiv (step4BobInEquiv RA RB)))).apply
          ((Matrix.kronecker (Matrix.kronecker Z (1 : Square (Fin 1))) σ4).submatrix
            swapMiddle swapMiddle)).submatrix swapMiddle swapMiddle)) =
      (Channel.ofEquiv (step4MidPostEquiv KA' KB' aux.SA aux.SB)).apply
        (((Channel.id (KA' × KB')).tensor (chanA.tensor chanB)).apply Z) := by
    -- Pull `Channel.id KA'` and `Channel.id KB'` out of the Kraus sums using `Channel.tensor_swapMiddle_apply`!
    rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_swapMiddle_apply,
      Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply]
    -- Similarly peel `step4AliceOutEquiv` & `swapMiddleEquiv` and `step4AliceInEquiv` & `step4BobInEquiv`
    rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_comp_apply, Channel.comp_apply,
      Channel.tensor_ofEquiv_apply, Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply,
      Channel.ofEquiv_apply]
    -- Now the middle is:
    -- `((id_{KA' × KB'} ⊗ ((lA_A ⊗ lB_A) ⊗ (lA_B ⊗ lB_B))) (submatrix (
    --   ((id_{KA' × KB'} ⊗ (fA_A ⊗ fB_A)) ⊗ (fA_B ⊗ fB_B)) (...))))`
    -- Reassociate `(id_{KA' × KB'} ⊗ Φ) ⊗ Ψ` into `id_{KA' × KB'} ⊗ (Φ ⊗ Ψ)` via `Equiv.prodAssoc`!
    let eR1In : ((KA' × KB') × ((aux.SA × LA) × (aux.SB × LB))) × ((Fin 1 × RA) × (Fin 1 × RB)) ≃
        (KA' × KB') × (((aux.SA × LA) × (aux.SB × LB)) × ((Fin 1 × RA) × (Fin 1 × RB))) :=
      Equiv.prodAssoc _ _ _
    let eR1Out : ((KA' × KB') × ((pA.KA × pA.SA) × (pB.KA × pB.SA))) × ((pA.SB × pA.KB) × (pB.SB × pB.KB)) ≃
        (KA' × KB') × (((pA.KA × pA.SA) × (pB.KA × pB.SA)) × ((pA.SB × pA.KB) × (pB.SB × pB.KB))) :=
      Equiv.prodAssoc _ _ _
    have hAssocId : ∀ {U₁ U₂ V₁ V₂ W : Type}
        [DecidableEq U₁] [DecidableEq U₂] [DecidableEq V₁] [DecidableEq V₂] [DecidableEq W]
        [Fintype U₁] [Fintype U₂] [Fintype V₁] [Fintype V₂] [Fintype W]
        (Φ : Channel U₁ V₁) (Ψ : Channel U₂ V₂) (M : Square ((W × U₁) × U₂)),
        (((Channel.id W).tensor Φ).tensor Ψ).apply M =
        (Channel.ofEquiv (Equiv.prodAssoc W V₁ V₂).symm).apply
          (((Channel.id W).tensor (Φ.tensor Ψ)).apply
            ((Channel.ofEquiv (Equiv.prodAssoc W U₁ U₂)).apply M)) := by
      intro U₁ U₂ V₁ V₂ W _ _ _ _ _ _ _ _ _ _ Φ Ψ M
      rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
      unfold Channel.applyPair Channel.tensor Channel.id
      dsimp only
      change ∑ idx₁ : Fin (1 * Φ.count), ∑ j : Fin Ψ.count, _ =
        Matrix.submatrix (∑ _ : Fin 1, ∑ idx : Fin (Φ.count * Ψ.count), _)
          (Equiv.prodAssoc W V₁ V₂) (Equiv.prodAssoc W V₁ V₂)
      simp only [Fin.sum_univ_one]
      rw [← Equiv.sum_comp finProdFinEquiv, ← Equiv.sum_comp finProdFinEquiv]
      simp only [Equiv.symm_apply_apply, Fintype.sum_prod_type, Fin.sum_univ_one]
      ext ⟨⟨w₁, v₁⟩, v₂⟩ ⟨⟨w₂, v₁'⟩, v₂'⟩
      simp only [Matrix.submatrix_apply, Equiv.prodAssoc_apply, Matrix.sum_apply]
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.kronecker,
        Matrix.kroneckerMap_apply, Matrix.one_apply, Matrix.submatrix_apply,
        Equiv.prodAssoc_symm_apply]
      rw [← Equiv.sum_comp (Equiv.prodAssoc W U₁ U₂).symm]
      refine Finset.sum_congr rfl fun ⟨w₂', ⟨u₁', u₂'⟩⟩ _ => ?_
      simp only [Equiv.prodAssoc_symm_apply]
      have hL :
          ∑ p : (W × U₁) × U₂,
            ((if w₁ = p.1.1 then (1 : ℂ) else 0) * Φ.kraus i v₁ p.1.2) * Ψ.kraus j v₂ p.2 *
              M p ((w₂', u₁'), u₂') =
          ∑ q : W × (U₁ × U₂),
            (if w₁ = q.1 then (1 : ℂ) else 0) * (Φ.kraus i v₁ q.2.1 * Ψ.kraus j v₂ q.2.2) *
              M ((q.1, q.2.1), q.2.2) ((w₂', u₁'), u₂') := by
        rw [← Equiv.sum_comp (Equiv.prodAssoc W U₁ U₂).symm]
        refine Finset.sum_congr rfl fun ⟨w₁', ⟨u₁, u₂⟩⟩ _ => by
          simp only [Equiv.prodAssoc_symm_apply]; ring
      rw [hL]; simp only [star_mul']; ring
    rw [hAssocId ((pA.firstAlice x).tensor (pB.firstAlice x)) ((pA.firstBob y).tensor (pB.firstBob y))]
    rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply]
    -- Merge `id_{KA'} ⊗ id_{KB'}` into `id_{KA' × KB'}`!
    have hidProd : ∀ (W : Square ((KA' × KB') × (((pA.KA × pA.SB) × (pB.KA × pB.SB)) ×
        ((pA.SA × pA.KB) × (pB.SA × pB.KB))))),
        (((Channel.id KA').tensor (Channel.id KB')).tensor
          (((pA.lastAlice x y).tensor (pB.lastAlice x y)).tensor
           ((pA.lastBob x y).tensor (pB.lastBob x y)))).apply W =
        ((Channel.id (KA' × KB')).tensor
          (((pA.lastAlice x y).tensor (pB.lastAlice x y)).tensor
           ((pA.lastBob x y).tensor (pB.lastBob x y)))).apply W := by
      intro W
      refine Channel.tensor_congr (fun U => ?_) (fun _ => rfl) W
      rw [Channel.tensor_apply, Channel.id_apply]
      unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square KA') (1 : Square KB') * U *
          (Matrix.kronecker (1 : Square KA') (1 : Square KB'))ᴴ = U
      simp
    rw [hidProd]
    -- Now BOTH outer and inner are `(id_{KA' × KB'} ⊗ ...)`! Use `Channel.tensor_ofEquiv_apply` for the middle submatrix!
    let eMidSwap :
        (((pA.KA × pA.SA) × (pB.KA × pB.SA)) × ((pA.SB × pA.KB) × (pB.SB × pB.KB))) ≃
        (((pA.KA × pA.SB) × (pB.KA × pB.SB)) × ((pA.SA × pA.KB) × (pB.SA × pB.KB))) :=
      { toFun := fun p => (((p.1.1.1, p.2.1.1), (p.1.2.1, p.2.2.1)), ((p.1.1.2, p.2.1.2), (p.1.2.2, p.2.2.2)))
        invFun := fun q => (((q.1.1.1, q.2.1.1), (q.1.2.1, q.2.2.1)), ((q.1.1.2, q.2.1.2), (q.1.2.2, q.2.2.2)))
        left_inv := fun ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl
        right_inv := fun ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩ => rfl }
    have hMidSub :
        ((((((((Channel.id (KA' × KB')).tensor
            (((pA.firstAlice x).tensor (pB.firstAlice x)).tensor
             ((pA.firstBob y).tensor (pB.firstBob y)))).apply
            ((((Matrix.kronecker (Matrix.kronecker Z (1 : Square (Fin 1))) σ4).submatrix
              swapMiddle swapMiddle).submatrix
                (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                  (step4BobInEquiv RA RB)).symm
                (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                  (step4BobInEquiv RA RB)).symm).submatrix
              (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm
              (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm)).submatrix
            (Equiv.prodAssoc (KA' × KB') ((pA.KA × pA.SA) × (pB.KA × pB.SA))
              ((pA.SB × pA.KB) × (pB.SB × pB.KB)))
            (Equiv.prodAssoc (KA' × KB') ((pA.KA × pA.SA) × (pB.KA × pB.SA))
              ((pA.SB × pA.KB) × (pB.SB × pB.KB)))).submatrix
          (Equiv.prodCongr (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)
            (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).symm
          (Equiv.prodCongr (step4AliceOutEquiv KA' KB' pA.KA pA.SA pB.KA pB.SA)
            (swapMiddleEquiv pA.SB pA.KB pB.SB pB.KB)).symm).submatrix
          swapMiddle swapMiddle).submatrix
        (Equiv.prodCongr (step4LastEquiv KA' pA.KA pB.KA pA.SB pB.SB)
          (step4LastEquiv KB' pA.SA pB.SA pA.KB pB.KB)).symm
        (Equiv.prodCongr (step4LastEquiv KA' pA.KA pB.KA pA.SB pB.SB)
          (step4LastEquiv KB' pA.SA pB.SA pA.KB pB.KB)).symm).submatrix
        swapMiddle swapMiddle) =
        ((Channel.id (KA' × KB')).tensor (Channel.ofEquiv eMidSwap)).apply
          (((Channel.id (KA' × KB')).tensor
            (((pA.firstAlice x).tensor (pB.firstAlice x)).tensor
             ((pA.firstBob y).tensor (pB.firstBob y)))).apply
            ((((Matrix.kronecker (Matrix.kronecker Z (1 : Square (Fin 1))) σ4).submatrix
              swapMiddle swapMiddle).submatrix
                (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                  (step4BobInEquiv RA RB)).symm
                (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                  (step4BobInEquiv RA RB)).symm).submatrix
              (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm
              (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm)) := by
      have hof : ((Channel.id (KA' × KB')).tensor (Channel.ofEquiv eMidSwap)).apply =
          (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (KA' × KB')) eMidSwap)).apply := by
        funext U
        rw [← Channel.tensor_ofEquiv_apply]
        exact Channel.tensor_congr (fun V => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl)
          (fun _ => rfl) U
      rw [hof, Channel.ofEquiv_apply]
      ext ⟨⟨_, _⟩, ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩⟩ ⟨⟨_, _⟩, ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨_, _⟩, ⟨_, _⟩⟩⟩⟩
      rfl
    simp only [Equiv.symm_symm]
    rw [hMidSub]
    -- Collapse the `id_{KA' × KB'} ⊗ (...)` chain into a single `id_{KA' × KB'} ⊗ big`!
    -- Also write the input matrix as `((id_{KA' × KB'} ⊗ prepare(σA ⊗ σB)) Z)`!
    have hσ4 : IsState σ4 :=
      isState_submatrix_equiv (swapMiddleEquiv LA LB RA RB) (isState_kronecker hσA hσB)
    let prepAB : Channel (aux.SA × aux.SB) (((aux.SA × LA) × (aux.SB × LB)) × ((Fin 1 × RA) × (Fin 1 × RB))) :=
      (Channel.ofEquiv (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
        (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm))).comp <|
        (Channel.ofEquiv (Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB)).symm).comp <|
          Channel.prepareState (aux.SA × aux.SB) σ4 hσ4
    have hInPrep :
        ((((Matrix.kronecker (Matrix.kronecker Z (1 : Square (Fin 1))) σ4).submatrix
            swapMiddle swapMiddle).submatrix
              (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                (step4BobInEquiv RA RB)).symm
              (Equiv.prodCongr (step4AliceInEquiv (KA' × KB') aux.SA aux.SB LA LB)
                (step4BobInEquiv RA RB)).symm).submatrix
            (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm
            (Equiv.prodAssoc (KA' × KB') ((aux.SA × LA) × (aux.SB × LB)) ((Fin 1 × RA) × (Fin 1 × RB))).symm) =
        ((Channel.id (KA' × KB')).tensor prepAB).apply Z := by
      dsimp only [prepAB]
      have hc : ((Channel.id (KA' × KB')).tensor
          ((Channel.ofEquiv (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
              (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm))).comp
            ((Channel.ofEquiv (Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB)).symm).comp
              (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4)))).apply Z =
        ((Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (KA' × KB'))
            ((Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB)).symm.trans
              (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
                (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm))))).apply
          (((Channel.id (KA' × KB')).tensor
            (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4)).apply Z)) := by
        have h1 : (((Channel.id (KA' × KB')).comp (Channel.id (KA' × KB'))).tensor
            ((Channel.ofEquiv ((Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB)).symm.trans
              (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
                (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm)))).comp
              (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4))).apply Z =
          ((Channel.id (KA' × KB')).tensor
            ((Channel.ofEquiv (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
                (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm))).comp
              ((Channel.ofEquiv (Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB)).symm).comp
                (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4)))).apply Z :=
          Channel.tensor_congr (fun U => by rw [Channel.comp_apply, Channel.id_apply])
            (fun U => by rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply,
              Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply]; rfl) Z
        rw [← h1, Channel.tensor_comp_apply, Channel.comp_apply, ← Channel.tensor_ofEquiv_apply]
        exact Channel.tensor_congr (fun U => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl)
          (fun _ => rfl) _
      rw [hc]
      have hprep : ((Channel.id (KA' × KB')).tensor
          (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4)).apply Z =
          (Matrix.kronecker Z σ4).submatrix
            (Equiv.prodAssoc (KA' × KB') (aux.SA × aux.SB) ((LA × LB) × (RA × RB))).symm
            (Equiv.prodAssoc (KA' × KB') (aux.SA × aux.SB) ((LA × LB) × (RA × RB))).symm := by
        have hswap : ((Channel.id (KA' × KB')).tensor
            (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4)).apply Z =
          ((Channel.ofEquiv (Equiv.prodComm _ (KA' × KB'))).apply
            (((Channel.prepareState (aux.SA × aux.SB) σ4 hσ4).tensor
              (Channel.id (KA' × KB'))).apply
              ((Channel.ofEquiv (Equiv.prodComm (KA' × KB') (aux.SA × aux.SB))).apply Z))) := by
          rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
          unfold Channel.applyPair Channel.id
          change ∑ _ : Fin 1, ∑ j : Fin (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4).count, _ =
            Matrix.submatrix (∑ j : Fin (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4).count, ∑ _ : Fin 1, _)
              (Equiv.prodComm _ _).symm (Equiv.prodComm _ _).symm
          simp only [Fin.sum_univ_one]
          ext ⟨k₁, ⟨m₁, s₁⟩⟩ ⟨k₂, ⟨m₂, s₂⟩⟩
          simp only [Matrix.submatrix_apply, Equiv.prodComm_symm, Equiv.prodComm_apply,
            Prod.swap_prod_mk, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
            Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [← Equiv.sum_comp (Equiv.prodComm (aux.SA × aux.SB) (KA' × KB'))]
          refine Finset.sum_congr rfl fun ⟨m₂', k₂'⟩ _ => ?_
          simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
          congr 1
          · rw [← Equiv.sum_comp (Equiv.prodComm (aux.SA × aux.SB) (KA' × KB'))]
            refine Finset.sum_congr rfl fun ⟨m₁', k₁'⟩ _ => by
              by_cases hk : k₁ = k₁' <;> simp [hk, mul_comm]
          · by_cases hk : k₂ = k₂' <;> simp [hk, mul_comm]
        rw [hswap, ← amplify_channel_eq_tensor, Channel.ofEquiv_apply, Channel.ofEquiv_apply]
        ext ⟨k₁, ⟨m₁, s₁⟩⟩ ⟨k₂, ⟨m₂, s₂⟩⟩
        rw [Matrix.submatrix_apply, amplify]
        change (Channel.prepareState (aux.SA × aux.SB) σ4 hσ4).apply
          (Matrix.of fun a b => Z (k₁, a) (k₂, b)) (m₁, s₁) (m₂, s₂) = _
        rw [Channel.prepareState_apply]
        simp [Matrix.kronecker, Matrix.kroneckerMap_apply]
      rw [hprep, Channel.ofEquiv_apply]
      ext ⟨⟨_, _⟩, ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨u₁, _⟩, ⟨v₁, _⟩⟩⟩⟩ ⟨⟨_, _⟩, ⟨⟨⟨_, _⟩, ⟨_, _⟩⟩, ⟨⟨u₂, _⟩, ⟨v₂, _⟩⟩⟩⟩
      simp [Fin.eq_zero u₁, Fin.eq_zero u₂, Fin.eq_zero v₁, Fin.eq_zero v₂,
        swapMiddle, swapMiddleEquiv, step4AliceInEquiv, step4BobInEquiv, Matrix.kronecker,
        Matrix.kroneckerMap_apply]
    rw [hInPrep]
    -- Collapse the 4 consecutive `(id_{KA' × KB'} ⊗ ...)` steps into `id_{KA' × KB'} ⊗ (big)`!
    let big : Channel (aux.SA × aux.SB) ((aux.SA × aux.SB) × (aux.SA × aux.SB)) :=
      (((((pA.lastAlice x y).tensor (pB.lastAlice x y)).tensor
          ((pA.lastBob x y).tensor (pB.lastBob x y))).comp
        (Channel.ofEquiv eMidSwap)).comp
          (((pA.firstAlice x).tensor (pB.firstAlice x)).tensor
            ((pA.firstBob y).tensor (pB.firstBob y)))).comp prepAB
    have hCollapse :
        (((Channel.id (KA' × KB')).tensor
            (((pA.lastAlice x y).tensor (pB.lastAlice x y)).tensor
             ((pA.lastBob x y).tensor (pB.lastBob x y)))).apply
          (((Channel.id (KA' × KB')).tensor (Channel.ofEquiv eMidSwap)).apply
            (((Channel.id (KA' × KB')).tensor
              (((pA.firstAlice x).tensor (pB.firstAlice x)).tensor
               ((pA.firstBob y).tensor (pB.firstBob y)))).apply
              (((Channel.id (KA' × KB')).tensor prepAB).apply Z)))) =
        ((Channel.id (KA' × KB')).tensor big).apply Z := by
      have hcompId : ∀ {U V W : Type} [DecidableEq U] [DecidableEq V] [DecidableEq W]
          [Fintype U] [Fintype V] [Fintype W] (Φ : Channel V W) (Ψ : Channel U V) (M : Square ((KA' × KB') × U)),
          ((Channel.id (KA' × KB')).tensor Φ).apply (((Channel.id (KA' × KB')).tensor Ψ).apply M) =
          ((Channel.id (KA' × KB')).tensor (Φ.comp Ψ)).apply M := by
        intro U V W _ _ _ _ _ _ Φ Ψ M
        rw [← Channel.comp_apply, ← Channel.tensor_comp_apply]
        exact Channel.tensor_congr (fun A => by rw [Channel.comp_apply, Channel.id_apply]) (fun _ => rfl) M
      rw [hcompId, hcompId, hcompId]
    rw [hCollapse]
    -- Show `big` = `ofEquiv swapMiddleEquiv ∘ (chanA ⊗ chanB)`!
    have hbig : ∀ M : Square (aux.SA × aux.SB),
        big.apply M = ((Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)).comp
          (chanA.tensor chanB)).apply M := by
      intro M
      have hL0 : big.apply M =
          (((pA.lastAlice x y).tensor (pB.lastAlice x y)).tensor
            ((pA.lastBob x y).tensor (pB.lastBob x y))).apply
            ((Channel.ofEquiv eMidSwap).apply
              ((((pA.firstAlice x).tensor (pB.firstAlice x)).tensor
                ((pA.firstBob y).tensor (pB.firstBob y))).apply
                (((Matrix.kronecker M σ4).submatrix
                  (Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB))
                  (Equiv.prodAssoc (aux.SA × aux.SB) (LA × LB) (RA × RB))).submatrix
                  (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
                    (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm)).symm
                  (Equiv.prodCongr (swapMiddleEquiv aux.SA aux.SB LA LB)
                    (Equiv.prodCongr (Equiv.uniqueProd RA (Fin 1)).symm (Equiv.uniqueProd RB (Fin 1)).symm)).symm))) := by
        dsimp only [big, prepAB]
        simp only [Channel.comp_apply, Channel.prepareState_apply]
        rw [Channel.ofEquiv_apply (Equiv.prodCongr _ _),
          Channel.ofEquiv_apply (Equiv.prodAssoc _ _ _).symm, Equiv.symm_symm]
      rw [hL0, Channel.comp_apply (Channel.ofEquiv _), Channel.ofEquiv_apply, Channel.ofEquiv_apply]
      rw [Channel.tensor_swapMiddle_apply (pA.lastAlice x y) (pA.lastBob x y)
        (pB.lastAlice x y) (pB.lastBob x y)]
      rw [Channel.tensor_swapMiddle_apply (pA.firstAlice x) (pA.firstBob y)
        (pB.firstAlice x) (pB.firstBob y)]
      have hR : (chanA.tensor chanB).apply M =
          (((pA.lastAlice x y).tensor (pA.lastBob x y)).tensor
            ((pB.lastAlice x y).tensor (pB.lastBob x y))).apply
          (((((Channel.ofEquiv (swapMiddleEquiv pA.KA pA.SA pA.SB pA.KB)).tensor
              (Channel.ofEquiv (swapMiddleEquiv pB.KA pB.SA pB.SB pB.KB))).apply
            ((((pA.firstAlice x).tensor (pA.firstBob y)).tensor
              ((pB.firstAlice x).tensor (pB.firstBob y))).apply
              ((((Channel.ofEquiv (swapMiddleEquiv aux.SA (Fin 1) LA RA)).tensor
                  (Channel.ofEquiv (swapMiddleEquiv aux.SB (Fin 1) LB RB))).apply
                (((Channel.prepareState (aux.SA × Fin 1) σA hσA).tensor
                  (Channel.prepareState (aux.SB × Fin 1) σB hσB)).apply
                  (((Channel.ofEquiv (Equiv.prodUnique aux.SA (Fin 1)).symm).tensor
                    (Channel.ofEquiv (Equiv.prodUnique aux.SB (Fin 1)).symm)).apply M))))))).submatrix
            id id) := by
        dsimp only [chanA, chanB, GenProtocol.toChannel]
        rw [Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_comp_apply, Channel.comp_apply,
          Channel.tensor_comp_apply, Channel.comp_apply, Channel.tensor_comp_apply, Channel.comp_apply,
          Channel.tensor_comp_apply, Channel.comp_apply]
        rfl
      rw [hR]
      have hswEq : ∀ U V : Square ((aux.SA × aux.SA) × (aux.SB × aux.SB)), U = V →
          U.submatrix swapMiddle swapMiddle =
          V.submatrix (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB).symm
            (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB).symm := by
        intro U V h; subst h; ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
      apply hswEq
      apply congrArg (((pA.lastAlice x y).tensor (pA.lastBob x y)).tensor
        ((pB.lastAlice x y).tensor (pB.lastBob x y))).apply
      rw [Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply]
      have hMidEq : ∀ W : Square (((pA.KA × pA.SA) × (pA.SB × pA.KB)) × ((pB.KA × pB.SA) × (pB.SB × pB.KB))),
          ((W.submatrix swapMiddle swapMiddle).submatrix eMidSwap.symm eMidSwap.symm).submatrix
            swapMiddle swapMiddle =
          (W.submatrix
            (Equiv.prodCongr (swapMiddleEquiv pA.KA pA.SA pA.SB pA.KB)
              (swapMiddleEquiv pB.KA pB.SA pB.SB pB.KB)).symm
            (Equiv.prodCongr (swapMiddleEquiv pA.KA pA.SA pA.SB pA.KB)
              (swapMiddleEquiv pB.KA pB.SA pB.SB pB.KB)).symm).submatrix id id := by
        intro W; ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
      rw [hMidEq]
      apply congrArg (fun W : Square (((pA.KA × pA.SA) × (pA.SB × pA.KB)) × ((pB.KA × pB.SA) × (pB.SB × pB.KB))) =>
        (W.submatrix
          (Equiv.prodCongr (swapMiddleEquiv pA.KA pA.SA pA.SB pA.KB)
            (swapMiddleEquiv pB.KA pB.SA pB.SB pB.KB)).symm
          (Equiv.prodCongr (swapMiddleEquiv pA.KA pA.SA pA.SB pA.KB)
            (swapMiddleEquiv pB.KA pB.SA pB.SB pB.KB)).symm).submatrix id id)
      apply congrArg (((pA.firstAlice x).tensor (pA.firstBob y)).tensor
        ((pB.firstAlice x).tensor (pB.firstBob y))).apply
      -- Finally match the two input matrices to `((fA_A ⊗ fA_B) ⊗ (fB_A ⊗ fB_B))`!
      rw [Channel.tensor_ofEquiv_apply, Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply,
        Channel.ofEquiv_apply]
      have hprep2 : ∀ (U : Square ((aux.SA × Fin 1) × (aux.SB × Fin 1))),
          ((Channel.prepareState (aux.SA × Fin 1) σA hσA).tensor
            (Channel.prepareState (aux.SB × Fin 1) σB hσB)).apply U =
          (Matrix.kronecker U (Matrix.kronecker σA σB)).submatrix swapMiddle swapMiddle := by
        intro U
        rw [Channel.tensor_eq_comp]
        have hL : ∀ W : Square ((aux.SA × Fin 1) × ((aux.SB × Fin 1) × (LB × RB))),
            ((Channel.prepareState (aux.SA × Fin 1) σA hσA).tensor
              (Channel.id ((aux.SB × Fin 1) × (LB × RB)))).apply W =
            Matrix.of fun p q => W (p.1.1, p.2) (q.1.1, q.2) * σA p.1.2 q.1.2 := by
          intro W
          rw [← amplify_channel_eq_tensor]
          ext ⟨⟨a₁, s₁⟩, r₁⟩ ⟨⟨a₂, s₂⟩, r₂⟩
          rw [amplify, Matrix.of_apply]
          change (Channel.prepareState (aux.SA × Fin 1) σA hσA).apply
            (Matrix.of fun u v => W (u, r₁) (v, r₂)) (a₁, s₁) (a₂, s₂) = _
          rw [Channel.prepareState_apply]
          simp [Matrix.kronecker, Matrix.kroneckerMap_apply]
        have hR' : ((Channel.id (aux.SA × Fin 1)).tensor
            (Channel.prepareState (aux.SB × Fin 1) σB hσB)).apply U =
            Matrix.of fun p q => U (p.1, p.2.1) (q.1, q.2.1) * σB p.2.2 q.2.2 := by
          have hswap : ((Channel.id (aux.SA × Fin 1)).tensor
              (Channel.prepareState (aux.SB × Fin 1) σB hσB)).apply U =
            ((Channel.ofEquiv (Equiv.prodComm _ (aux.SA × Fin 1))).apply
              (((Channel.prepareState (aux.SB × Fin 1) σB hσB).tensor
                (Channel.id (aux.SA × Fin 1))).apply
                ((Channel.ofEquiv (Equiv.prodComm (aux.SA × Fin 1) (aux.SB × Fin 1))).apply U))) := by
            rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, Channel.tensor_apply, Channel.tensor_apply]
            unfold Channel.applyPair Channel.id
            change ∑ _ : Fin 1, ∑ j : Fin (Channel.prepareState _ σB hσB).count, _ =
              Matrix.submatrix (∑ j : Fin (Channel.prepareState _ σB hσB).count, ∑ _ : Fin 1, _)
                (Equiv.prodComm _ _).symm (Equiv.prodComm _ _).symm
            simp only [Fin.sum_univ_one]
            ext ⟨a₁, ⟨b₁, s₁⟩⟩ ⟨a₂, ⟨b₂, s₂⟩⟩
            simp only [Matrix.submatrix_apply, Equiv.prodComm_symm, Equiv.prodComm_apply,
              Prod.swap_prod_mk, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
              Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
            refine Finset.sum_congr rfl fun j _ => ?_
            rw [← Equiv.sum_comp (Equiv.prodComm (aux.SB × Fin 1) (aux.SA × Fin 1))]
            refine Finset.sum_congr rfl fun ⟨b₂', a₂'⟩ _ => ?_
            simp only [Equiv.prodComm_apply, Prod.swap_prod_mk]
            congr 1
            · rw [← Equiv.sum_comp (Equiv.prodComm (aux.SB × Fin 1) (aux.SA × Fin 1))]
              refine Finset.sum_congr rfl fun ⟨b₁', a₁'⟩ _ => by
                by_cases ha : a₁ = a₁' <;> simp [ha, mul_comm]
            · by_cases ha : a₂ = a₂' <;> simp [ha, mul_comm]
          rw [hswap, ← amplify_channel_eq_tensor, Channel.ofEquiv_apply, Channel.ofEquiv_apply]
          ext ⟨a₁, ⟨b₁, s₁⟩⟩ ⟨a₂, ⟨b₂, s₂⟩⟩
          rw [Matrix.submatrix_apply, amplify, Matrix.of_apply]
          change (Channel.prepareState (aux.SB × Fin 1) σB hσB).apply
            (Matrix.of fun u v => U (a₁, u) (a₂, v)) (b₁, s₁) (b₂, s₂) = _
          rw [Channel.prepareState_apply]
          simp [Matrix.kronecker, Matrix.kroneckerMap_apply]
        rw [hL, hR']
        ext ⟨⟨a₁, sA₁⟩, ⟨b₁, sB₁⟩⟩ ⟨⟨a₂, sA₂⟩, ⟨b₂, sB₂⟩⟩
        simp only [Matrix.of_apply, Matrix.submatrix_apply, swapMiddle, Matrix.kronecker,
          Matrix.kroneckerMap_apply]
        ring
      rw [hprep2]
      ext ⟨⟨⟨a₁, lA₁⟩, ⟨u₁, rA₁⟩⟩, ⟨⟨b₁, lB₁⟩, ⟨v₁, rB₁⟩⟩⟩
          ⟨⟨⟨a₂, lA₂⟩, ⟨u₂, rA₂⟩⟩, ⟨⟨b₂, lB₂⟩, ⟨v₂, rB₂⟩⟩⟩
      simp only [Matrix.submatrix_apply, swapMiddle, Equiv.prodCongr_symm, Equiv.prodCongr_apply,
        Prod.map_apply, Equiv.prodAssoc_symm_apply, Equiv.symm_symm, Equiv.prodAssoc_apply,
        Equiv.uniqueProd_apply, Equiv.prodUnique_apply, swapMiddleEquiv, Equiv.coe_fn_symm_mk,
        σ4, Matrix.kronecker, Matrix.kroneckerMap_apply]
    have hbigT : ((Channel.id (KA' × KB')).tensor big).apply Z =
        ((Channel.id (KA' × KB')).tensor
          ((Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)).comp (chanA.tensor chanB))).apply Z :=
      Channel.tensor_congr (fun _ => rfl) hbig Z
    rw [hbigT]
    have hsplit : ((Channel.id (KA' × KB')).tensor
        ((Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)).comp (chanA.tensor chanB))).apply Z =
      ((Channel.ofEquiv (Equiv.prodCongr (Equiv.refl (KA' × KB'))
          (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB))).apply
        (((Channel.id (KA' × KB')).tensor (chanA.tensor chanB)).apply Z)) := by
      have hc := Channel.tensor_comp_apply (Channel.id (KA' × KB')) (Channel.id (KA' × KB'))
        (Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)) (chanA.tensor chanB) Z
      rw [Channel.comp_apply] at hc
      have h1 : ((Channel.id (KA' × KB')).tensor
          ((Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)).comp (chanA.tensor chanB))).apply Z =
        (((Channel.id (KA' × KB')).comp (Channel.id (KA' × KB'))).tensor
          ((Channel.ofEquiv (swapMiddleEquiv aux.SA aux.SA aux.SB aux.SB)).comp (chanA.tensor chanB))).apply Z :=
        Channel.tensor_congr (fun U => by rw [Channel.comp_apply, Channel.id_apply, Channel.id_apply]) (fun _ => rfl) Z
      rw [h1, hc, ← Channel.tensor_ofEquiv_apply]
      exact Channel.tensor_congr (fun U => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl) (fun _ => rfl) _
    rw [hsplit, Channel.ofEquiv_apply, Channel.ofEquiv_apply]
    ext ⟨⟨_, ⟨_, _⟩⟩, ⟨_, ⟨_, _⟩⟩⟩ ⟨⟨_, ⟨_, _⟩⟩, ⟨_, ⟨_, _⟩⟩⟩; rfl
  exact hMid

/-! #### 8.4 Partial-Trace Commutation & Step 4 Diamond-Norm Bound -/

lemma id_tensor_traceOutRight_apply {U V W : Type}
    [DecidableEq U] [DecidableEq V] [DecidableEq W]
    [Fintype U] [Fintype V] [Fintype W]
    (X : Square (U × (V × W))) (u₁ u₂ : U) (v₁ v₂ : V) :
    ((Channel.id U).tensor (Channel.traceOutRightChan V W)).apply X (u₁, v₁) (u₂, v₂) =
      ∑ w : W, X (u₁, (v₁, w)) (u₂, (v₂, w)) := by
  rw [Channel.tensor_apply]
  unfold Channel.applyPair Channel.id
  change (∑ _ : Fin 1, ∑ k : Fin (Channel.traceOutRightChan V W).count,
    Matrix.kronecker (1 : Square U) ((Channel.traceOutRightChan V W).kraus k) * X *
      (Matrix.kronecker (1 : Square U) ((Channel.traceOutRightChan V W).kraus k))ᴴ) (u₁, v₁) (u₂, v₂) = _
  simp only [Fin.sum_univ_one]
  unfold Channel.traceOutRightChan
  dsimp only
  rw [← Equiv.sum_comp (Fintype.equivFin W)]
  simp only [Equiv.symm_apply_apply, Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply,
    Matrix.of_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply]
  refine Finset.sum_congr rfl fun w _ => ?_
  rw [Finset.sum_eq_single (u₂, (v₂, w))]
  · rw [Finset.sum_eq_single (u₁, (v₁, w))]
    · simp
    · intro p₁ _ hp₁
      have hz : (if u₁ = p₁.1 then (1 : ℂ) else 0) * (if p₁.2 = (v₁, w) then 1 else 0) = 0 := by
        by_cases h1 : u₁ = p₁.1
        · have h2 : p₁.2 ≠ (v₁, w) := fun hc => hp₁ (Prod.ext h1.symm hc)
          simp [h2]
        · simp [h1]
      rw [hz, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro p₂ _ hp₂
    have hz : (if u₂ = p₂.1 then (1 : ℂ) else 0) * (if p₂.2 = (v₂, w) then 1 else 0) = 0 := by
      by_cases h1 : u₂ = p₂.1
      · have h2 : p₂.2 ≠ (v₂, w) := fun hc => hp₂ (Prod.ext h1.symm hc)
        simp [h2]
      · simp [h1]
    rw [hz, star_zero, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma id_tensor_traceOutLeft_apply {U V W : Type}
    [DecidableEq U] [DecidableEq V] [DecidableEq W]
    [Fintype U] [Fintype V] [Fintype W]
    (X : Square (U × (V × W))) (u₁ u₂ : U) (w₁ w₂ : W) :
    ((Channel.id U).tensor (Channel.traceOutLeftChan V W)).apply X (u₁, w₁) (u₂, w₂) =
      ∑ v : V, X (u₁, (v, w₁)) (u₂, (v, w₂)) := by
  have h1 : ((Channel.id U).tensor (Channel.traceOutLeftChan V W)).apply X =
      ((Channel.id U).tensor (Channel.traceOutRightChan W V)).apply
        (((Channel.id U).tensor (Channel.ofEquiv (Equiv.prodComm V W))).apply X) := by
    rw [← Channel.comp_apply, ← Channel.tensor_comp_apply]
    exact Channel.tensor_congr (fun A => by rw [Channel.comp_apply, Channel.id_apply, Channel.id_apply])
      (fun _ => rfl) X
  have h2 : ((Channel.id U).tensor (Channel.ofEquiv (Equiv.prodComm V W))).apply X =
      (Channel.ofEquiv (Equiv.prodCongr (Equiv.refl U) (Equiv.prodComm V W))).apply X := by
    rw [← Channel.tensor_ofEquiv_apply]
    exact Channel.tensor_congr (fun A => by rw [Channel.id_apply, Channel.ofEquiv_apply]; rfl) (fun _ => rfl) X
  rw [h1, h2, id_tensor_traceOutRight_apply, Channel.ofEquiv_apply]
  rfl

lemma traceOutRight_tensor_id_apply {U V W : Type}
    [DecidableEq U] [DecidableEq V] [DecidableEq W]
    [Fintype U] [Fintype V] [Fintype W]
    (X : Square ((U × V) × W)) (u₁ u₂ : U) (w₁ w₂ : W) :
    ((Channel.traceOutRightChan U V).tensor (Channel.id W)).apply X (u₁, w₁) (u₂, w₂) =
      ∑ v : V, X ((u₁, v), w₁) ((u₂, v), w₂) := by
  rw [← amplify_channel_eq_tensor, amplify]
  change (Channel.traceOutRightChan U V).apply
    (Matrix.of fun a b => X (a, w₁) (b, w₂)) u₁ u₂ = _
  rw [Channel.traceOutRightChan_apply, traceOutRight]
  rfl

lemma traceOutLeft_tensor_id_apply {U V W : Type}
    [DecidableEq U] [DecidableEq V] [DecidableEq W]
    [Fintype U] [Fintype V] [Fintype W]
    (X : Square ((U × V) × W)) (v₁ v₂ : V) (w₁ w₂ : W) :
    ((Channel.traceOutLeftChan U V).tensor (Channel.id W)).apply X (v₁, w₁) (v₂, w₂) =
      ∑ u : U, X ((u, v₁), w₁) ((u, v₂), w₂) := by
  rw [← amplify_channel_eq_tensor, amplify]
  change (Channel.traceOutLeftChan U V).apply
    (Matrix.of fun a b => X (a, w₁) (b, w₂)) v₁ v₂ = _
  rw [Channel.traceOutLeftChan_apply, traceOutLeft]
  rfl

lemma traceOutRight_tensor_traceOutRight_apply {U₁ V₁ U₂ V₂ : Type}
    [DecidableEq U₁] [DecidableEq V₁] [DecidableEq U₂] [DecidableEq V₂]
    [Fintype U₁] [Fintype V₁] [Fintype U₂] [Fintype V₂]
    (X : Square ((U₁ × V₁) × (U₂ × V₂))) (u₁ u₁' : U₁) (u₂ u₂' : U₂) :
    ((Channel.traceOutRightChan U₁ V₁).tensor (Channel.traceOutRightChan U₂ V₂)).apply X
      (u₁, u₂) (u₁', u₂') =
    ∑ v₁ : V₁, ∑ v₂ : V₂, X ((u₁, v₁), (u₂, v₂)) ((u₁', v₁), (u₂', v₂)) := by
  rw [Channel.tensor_eq_comp, traceOutRight_tensor_id_apply]
  refine Finset.sum_congr rfl fun v₁ _ => ?_
  exact id_tensor_traceOutRight_apply X (u₁, v₁) (u₁', v₁) u₂ u₂'

lemma traceOutRight_tensor_traceOutLeft_apply {U₁ V₁ U₂ V₂ : Type}
    [DecidableEq U₁] [DecidableEq V₁] [DecidableEq U₂] [DecidableEq V₂]
    [Fintype U₁] [Fintype V₁] [Fintype U₂] [Fintype V₂]
    (X : Square ((U₁ × V₁) × (U₂ × V₂))) (u₁ u₁' : U₁) (v₂ v₂' : V₂) :
    ((Channel.traceOutRightChan U₁ V₁).tensor (Channel.traceOutLeftChan U₂ V₂)).apply X
      (u₁, v₂) (u₁', v₂') =
    ∑ v₁ : V₁, ∑ u₂ : U₂, X ((u₁, v₁), (u₂, v₂)) ((u₁', v₁), (u₂, v₂')) := by
  rw [Channel.tensor_eq_comp, traceOutRight_tensor_id_apply]
  refine Finset.sum_congr rfl fun v₁ _ => ?_
  exact id_tensor_traceOutLeft_apply X (u₁, v₁) (u₁', v₁) v₂ v₂'

lemma traceOutLeft_tensor_traceOutRight_apply {U₁ V₁ U₂ V₂ : Type}
    [DecidableEq U₁] [DecidableEq V₁] [DecidableEq U₂] [DecidableEq V₂]
    [Fintype U₁] [Fintype V₁] [Fintype U₂] [Fintype V₂]
    (X : Square ((U₁ × V₁) × (U₂ × V₂))) (v₁ v₁' : V₁) (u₂ u₂' : U₂) :
    ((Channel.traceOutLeftChan U₁ V₁).tensor (Channel.traceOutRightChan U₂ V₂)).apply X
      (v₁, u₂) (v₁', u₂') =
    ∑ u₁ : U₁, ∑ v₂ : V₂, X ((u₁, v₁), (u₂, v₂)) ((u₁, v₁'), (u₂', v₂)) := by
  rw [Channel.tensor_eq_comp, traceOutLeft_tensor_id_apply]
  refine Finset.sum_congr rfl fun u₁ _ => ?_
  exact id_tensor_traceOutRight_apply X (u₁, v₁) (u₁, v₁') u₂ u₂'

lemma id_tensor_apply_entry {U V W : Type}
    [DecidableEq U] [DecidableEq V] [DecidableEq W]
    [Fintype U] [Fintype V] [Fintype W]
    (Θ : Channel V W) (M : Square (U × V)) (u₁ u₂ : U) (w₁ w₂ : W) :
    ((Channel.id U).tensor Θ).apply M (u₁, w₁) (u₂, w₂) =
      Θ.apply (Matrix.of fun a b => M (u₁, a) (u₂, b)) w₁ w₂ := by
  rw [Channel.tensor_apply]; unfold Channel.applyPair Channel.id
  change (∑ _ : Fin 1, ∑ r : Fin Θ.count,
    Matrix.kronecker (1 : Square U) (Θ.kraus r) * M *
      (Matrix.kronecker (1 : Square U) (Θ.kraus r))ᴴ) (u₁, w₁) (u₂, w₂) = _
  simp only [Fin.sum_univ_one, Channel.apply, Matrix.sum_apply, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.kronecker, Matrix.kroneckerMap_apply, Matrix.one_apply,
    Matrix.of_apply]
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [Fintype.sum_prod_type, Finset.sum_eq_single u₂]
  · simp only [↓reduceIte, one_mul]
    refine Finset.sum_congr rfl fun x₂ _ => ?_
    congr 1
    rw [Fintype.sum_prod_type, Finset.sum_eq_single u₁]
    · simp
    · intro u _ hu; refine Finset.sum_eq_zero fun x₁ _ => by simp [Ne.symm hu]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro u _ hu; refine Finset.sum_eq_zero fun x₂ _ => by simp [Ne.symm hu]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma tensor_apply_entry_via_comp {U₁ V₁ U₂ V₂ : Type}
    [DecidableEq U₁] [DecidableEq V₁] [DecidableEq U₂] [DecidableEq V₂]
    [Fintype U₁] [Fintype V₁] [Fintype U₂] [Fintype V₂]
    (Φ : Channel U₁ V₁) (Ψ : Channel U₂ V₂)
    (M : Square (U₁ × U₂)) (v₁ v₁' : V₁) (v₂ v₂' : V₂) :
    (Φ.tensor Ψ).apply M (v₁, v₂) (v₁', v₂') =
      Φ.apply (Matrix.of fun a b =>
        Ψ.apply (Matrix.of fun c d => M (a, c) (b, d)) v₂ v₂') v₁ v₁' := by
  rw [Channel.tensor_eq_comp, ← amplify_channel_eq_tensor, amplify]
  change Φ.apply (Matrix.of fun a b => ((Channel.id U₁).tensor Ψ).apply M (a, v₂) (b, v₂')) v₁ v₁' = _
  apply congrArg (fun X => Φ.apply X v₁ v₁')
  ext a b
  exact id_tensor_apply_entry Ψ M a b v₂ v₂'

/-- Entrywise action of `id_W ⊗ (traceOutRight ⊗ traceOutLeft)` and `id_W ⊗ (traceOutLeft ⊗ traceOutRight)`. -/
lemma step4Trace0 {KA' KB' MA MB : Type}
    [DecidableEq KA'] [DecidableEq KB'] [DecidableEq MA] [DecidableEq MB]
    [Fintype KA'] [Fintype KB'] [Fintype MA] [Fintype MB]
    (W : Square ((KA' × KB') × ((MA × MA) × (MB × MB)))) :
    (((Channel.id KA').tensor (Channel.traceOutRightChan MA MB)).tensor
      ((Channel.ofEquiv (Equiv.prodComm KB' MB)).comp
        ((Channel.id KB').tensor (Channel.traceOutLeftChan MA MB)))).apply
      ((Channel.ofEquiv (step4MidPostEquiv KA' KB' MA MB)).apply W) =
    (Channel.ofEquiv (step4EncOutEquiv KA' MA MB KB').symm).apply
      (((Channel.id (KA' × KB')).tensor
        ((Channel.traceOutRightChan MA MA).tensor (Channel.traceOutLeftChan MB MB))).apply W) := by
  ext ⟨⟨kA₁, mA₁⟩, ⟨mB₁, kB₁⟩⟩ ⟨⟨kA₂, mA₂⟩, ⟨mB₂, kB₂⟩⟩
  rw [tensor_apply_entry_via_comp, id_tensor_traceOutRight_apply,
    Channel.ofEquiv_apply (step4EncOutEquiv KA' MA MB KB').symm, Matrix.submatrix_apply]
  have hL : ∀ mB_A : MB,
      (Matrix.of fun a b =>
        ((Channel.ofEquiv (Equiv.prodComm KB' MB)).comp
          ((Channel.id KB').tensor (Channel.traceOutLeftChan MA MB))).apply
          (Matrix.of fun c d => ((Channel.ofEquiv (step4MidPostEquiv KA' KB' MA MB)).apply W) (a, c) (b, d))
          (mB₁, kB₁) (mB₂, kB₂))
        (kA₁, (mA₁, mB_A)) (kA₂, (mA₂, mB_A)) =
      ∑ mA_B : MA, W ((kA₁, kB₁), ((mA₁, mA_B), (mB_A, mB₁))) ((kA₂, kB₂), ((mA₂, mA_B), (mB_A, mB₂))) := by
    intro mB_A
    rw [Matrix.of_apply, Channel.comp_apply, Channel.ofEquiv_apply, Matrix.submatrix_apply]
    change ((Channel.id KB').tensor (Channel.traceOutLeftChan MA MB)).apply _ (kB₁, mB₁) (kB₂, mB₂) = _
    rw [id_tensor_traceOutLeft_apply]
    refine Finset.sum_congr rfl fun mA_B _ => ?_
    rw [Matrix.of_apply, Channel.ofEquiv_apply, Matrix.submatrix_apply]
    rfl
  rw [Finset.sum_congr rfl fun mB_A _ => hL mB_A]
  change _ = (((Channel.id (KA' × KB')).tensor
      ((Channel.traceOutRightChan MA MA).tensor (Channel.traceOutLeftChan MB MB))).apply W)
      ((kA₁, kB₁), (mA₁, mB₁)) ((kA₂, kB₂), (mA₂, mB₂))
  rw [id_tensor_apply_entry, traceOutRight_tensor_traceOutLeft_apply, Finset.sum_comm]
  rfl

lemma step4Trace1 {KA' KB' MA MB : Type}
    [DecidableEq KA'] [DecidableEq KB'] [DecidableEq MA] [DecidableEq MB]
    [Fintype KA'] [Fintype KB'] [Fintype MA] [Fintype MB]
    (W : Square ((KA' × KB') × ((MA × MA) × (MB × MB)))) :
    (((Channel.id KA').tensor (Channel.traceOutLeftChan MA MB)).tensor
      ((Channel.ofEquiv (Equiv.prodComm KB' MA)).comp
        ((Channel.id KB').tensor (Channel.traceOutRightChan MA MB)))).apply
      ((Channel.ofEquiv (step4MidPostEquiv KA' KB' MA MB)).apply W) =
    (Channel.ofEquiv ((step4EncOutEquiv KA' MA MB KB').symm.trans (swapMiddleEquiv KA' MA MB KB'))).apply
      (((Channel.id (KA' × KB')).tensor
        ((Channel.traceOutLeftChan MA MA).tensor (Channel.traceOutRightChan MB MB))).apply W) := by
  ext ⟨⟨kA₁, mB₁⟩, ⟨mA₁, kB₁⟩⟩ ⟨⟨kA₂, mB₂⟩, ⟨mA₂, kB₂⟩⟩
  rw [tensor_apply_entry_via_comp, id_tensor_traceOutLeft_apply,
    Channel.ofEquiv_apply ((step4EncOutEquiv KA' MA MB KB').symm.trans (swapMiddleEquiv KA' MA MB KB')),
    Matrix.submatrix_apply]
  have hL : ∀ mA_A : MA,
      (Matrix.of fun a b =>
        ((Channel.ofEquiv (Equiv.prodComm KB' MA)).comp
          ((Channel.id KB').tensor (Channel.traceOutRightChan MA MB))).apply
          (Matrix.of fun c d => ((Channel.ofEquiv (step4MidPostEquiv KA' KB' MA MB)).apply W) (a, c) (b, d))
          (mA₁, kB₁) (mA₂, kB₂))
        (kA₁, (mA_A, mB₁)) (kA₂, (mA_A, mB₂)) =
      ∑ mB_B : MB, W ((kA₁, kB₁), ((mA_A, mA₁), (mB₁, mB_B))) ((kA₂, kB₂), ((mA_A, mA₂), (mB₂, mB_B))) := by
    intro mA_A
    rw [Matrix.of_apply, Channel.comp_apply, Channel.ofEquiv_apply, Matrix.submatrix_apply]
    change ((Channel.id KB').tensor (Channel.traceOutRightChan MA MB)).apply _ (kB₁, mA₁) (kB₂, mA₂) = _
    rw [id_tensor_traceOutRight_apply]
    refine Finset.sum_congr rfl fun mB_B _ => ?_
    rw [Matrix.of_apply, Channel.ofEquiv_apply, Matrix.submatrix_apply]
    rfl
  rw [Finset.sum_congr rfl fun mA_A _ => hL mA_A]
  change _ = (((Channel.id (KA' × KB')).tensor
      ((Channel.traceOutLeftChan MA MA).tensor (Channel.traceOutRightChan MB MB))).apply W)
      ((kA₁, kB₁), (mA₁, mB₁)) ((kA₂, kB₂), (mA₂, mB₂))
  rw [id_tensor_apply_entry, traceOutLeft_tensor_traceOutRight_apply]
  rfl

/-- Step 4 diamond-norm bound: `aliceOnlyChannel (step4Protocol ...)` implements `target (f x y)`
to diamond accuracy `ε_aux + (εA + εB)`! -/
theorem step4Protocol_diamondAtMost {n : ℕ} {A B AOut BOut E SA_aux SB_aux LA RA LB RB : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq AOut] [DecidableEq BOut] [DecidableEq E]
    [DecidableEq SA_aux] [DecidableEq SB_aux]
    [DecidableEq LA] [DecidableEq RA] [DecidableEq LB] [DecidableEq RB]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut] [Fintype E]
    [Fintype SA_aux] [Fintype SB_aux]
    [Fintype LA] [Fintype RA] [Fintype LB] [Fintype RB]
    [Nonempty AOut] [Nonempty BOut] [Nonempty E] [Nonempty SA_aux] [Nonempty SB_aux]
    (T₀ T₁ : Channel (A × B) (AOut × BOut))
    (V₀ V₁ : Matrix (AOut × (BOut × E)) (A × B) ℂ) (hV₀ : V₀ᴴ * V₀ = 1) (hV₁ : V₁ᴴ * V₁ = 1)
    (hT₀ : ∀ X, ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply
      ((Channel.ofIsometry V₀ hV₀).apply X) = T₀.apply X)
    (hT₁ : ∀ X, ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply
      ((Channel.ofIsometry V₁ hV₁).apply X) = T₁.apply X)
    (W_mat : Square (AOut × (BOut × E))) (hW_unit : W_matᴴ * W_mat = 1) (hWV : W_mat * V₀ = V₁)
    (aux : GenProtocol 0 AOut (BOut × E) AOut (BOut × E) SA_aux SB_aux)
    (η_aux : Square (SA_aux × SB_aux)) (hη_aux : IsState η_aux)
    {ε_aux : ℝ}
    (hAux : DiamondAtMost (aux.apply η_aux Fin.elim0 Fin.elim0)
      (Channel.ofIsometry W_mat hW_unit).apply ε_aux)
    (f : Bits n → Bits n → Bool)
    (pA : GenProtocol n aux.SA (Fin 1) aux.SA aux.SA LA RA)
    (pB : GenProtocol n aux.SB (Fin 1) aux.SB aux.SB LB RB)
    (σA : Square (LA × RA)) (hσA : IsState σA)
    (σB : Square (LB × RB)) (hσB : IsState σB)
    {εA εB : ℝ} (x y : Bits n)
    (hpA : DiamondAtMost
      (fun X =>
        let Y := pA.apply σA x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if f x y then traceOutLeft Y else traceOutRight Y)
      id εA)
    (hpB : DiamondAtMost
      (fun X =>
        let Y := pB.apply σB x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if !(f x y) then traceOutLeft Y else traceOutRight Y)
      id εB) :
    DiamondAtMost
      (aliceOnlyChannel (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB)
        ((Matrix.kronecker σA σB).submatrix swapMiddle swapMiddle)
        (isState_submatrix_equiv (swapMiddleEquiv LA LB RA RB) (isState_kronecker hσA hσB)) x y).apply
      (if f x y then T₁.apply else T₀.apply)
      (ε_aux + (εA + εB)) := by
  have hε_aux : 0 ≤ ε_aux := diamondAtMost_nonneg hAux
  have hεA : 0 ≤ εA := diamondAtMost_nonneg hpA
  have hεB : 0 ≤ εB := diamondAtMost_nonneg hpB
  let KA' := aux.KA × Fin (aux.firstAlice Fin.elim0).count
  let KB' := aux.KB × Fin (aux.firstBob Fin.elim0).count
  let σ4 := (Matrix.kronecker σA σB).submatrix swapMiddle swapMiddle
  have hσ4 : IsState σ4 := isState_submatrix_equiv (swapMiddleEquiv LA LB RA RB) (isState_kronecker hσA hσB)
  let chanA := (pA.toChannel σA hσA x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SA (Fin 1)).symm)
  let chanB := (pB.toChannel σB hσB x y).comp (Channel.ofEquiv (Equiv.prodUnique aux.SB (Fin 1)).symm)
  have hchanA_eq : ∀ X, chanA.apply X = pA.apply σA x y (Matrix.kronecker X (1 : Square (Fin 1))) := by
    intro X
    rw [Channel.comp_apply, GenProtocol.toChannel_apply, Channel.ofEquiv_apply]
    congr 1; ext ⟨_, u₁⟩ ⟨_, u₂⟩
    simp [Fin.eq_zero u₁, Fin.eq_zero u₂, Matrix.kronecker, Matrix.kroneckerMap_apply]
  have hchanB_eq : ∀ X, chanB.apply X = pB.apply σB x y (Matrix.kronecker X (1 : Square (Fin 1))) := by
    intro X
    rw [Channel.comp_apply, GenProtocol.toChannel_apply, Channel.ofEquiv_apply]
    congr 1; ext ⟨_, u₁⟩ ⟨_, u₂⟩
    simp [Fin.eq_zero u₁, Fin.eq_zero u₂, Matrix.kronecker, Matrix.kroneckerMap_apply]
  by_cases hf : f x y = true
  · -- Case `f x y = true`: target is `T₁`!
    simp only [hf, ↓reduceIte]
    let routeA1 : Channel aux.SA aux.SA := (Channel.traceOutLeftChan aux.SA aux.SA).comp chanA
    let routeB1 : Channel aux.SB aux.SB := (Channel.traceOutRightChan aux.SB aux.SB).comp chanB
    have hdA : DiamondAtMost routeA1.apply (Channel.id aux.SA).apply εA := by
      have h1 : routeA1.apply = fun X =>
          let Y := pA.apply σA x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if f x y then traceOutLeft Y else traceOutRight Y := by
        funext X; simp only [routeA1, Channel.comp_apply, Channel.traceOutLeftChan_apply, hchanA_eq, hf, ↓reduceIte]
      have h2 : (Channel.id aux.SA).apply = id := funext Channel.id_apply
      rw [h1, h2]; exact hpA
    have hdB : DiamondAtMost routeB1.apply (Channel.id aux.SB).apply εB := by
      have h1 : routeB1.apply = fun X =>
          let Y := pB.apply σB x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if !(f x y) then traceOutLeft Y else traceOutRight Y := by
        funext X; simp only [routeB1, Channel.comp_apply, Channel.traceOutRightChan_apply, hchanB_eq, hf,
          Bool.not_true, Bool.false_eq_true, ↓reduceIte]
      have h2 : (Channel.id aux.SB).apply = id := funext Channel.id_apply
      rw [h1, h2]; exact hpB
    let post1 : Channel ((KA' × KB') × (aux.SA × aux.SB)) (AOut × BOut) :=
      (((aux.lastAlice Fin.elim0 Fin.elim0).comp
          ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB))).tensor
       ((Channel.traceOutRightChan BOut E).comp
          ((aux.lastBob Fin.elim0 Fin.elim0).comp
            ((Channel.id aux.SA).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)))))).comp
        (Channel.ofEquiv ((step4EncOutEquiv KA' aux.SA aux.SB KB').symm.trans (swapMiddleEquiv KA' aux.SA aux.SB KB')))
    -- Show actual channel equals `post1 ∘ (id_{KA' × KB'} ⊗ (routeA1 ⊗ routeB1)) ∘ step4Enc`
    have hActual :
        (aliceOnlyChannel (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB) σ4 hσ4 x y).apply =
        post1.apply ∘ ((((Channel.id (KA' × KB')).tensor (routeA1.tensor routeB1)).apply) ∘
          (step4Enc V₀ hV₀ aux η_aux hη_aux).apply) := by
      funext X
      rw [aliceOnlyChannel_apply, step4Protocol_apply, Function.comp_apply, Function.comp_apply]
      dsimp only [step4DecA, step4DecB, post1, routeA1, routeB1]
      simp only [hf, ↓reduceIte]
      -- Pull `traceOutLeft/Right` on `aux.SA × aux.SB` across `step4MidPostEquiv` via `step4Trace1`!
      have hsplitA : ∀ U,
          ((aux.lastAlice Fin.elim0 Fin.elim0).comp
            ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor
              (Channel.traceOutLeftChan aux.SA aux.SB))).apply U =
          (((aux.lastAlice Fin.elim0 Fin.elim0).comp
              ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB))).comp
            ((Channel.id KA').tensor (Channel.traceOutLeftChan aux.SA aux.SB))).apply U := by
        intro U
        rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply]
        congr 1
        rw [← Channel.comp_apply, ← Channel.tensor_comp_apply]
        exact Channel.tensor_congr (fun V => by rw [Channel.comp_apply, Channel.id_apply])
          (fun V => by rw [Channel.comp_apply, Channel.id_apply]) U
      have hsplitB : ∀ U,
          ((Channel.traceOutRightChan BOut E).comp
            ((aux.lastBob Fin.elim0 Fin.elim0).comp
              ((Channel.ofEquiv (Equiv.prodComm aux.KB aux.SA)).comp
                ((Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)).tensor
                  (Channel.traceOutRightChan aux.SA aux.SB))))).apply U =
          (((Channel.traceOutRightChan BOut E).comp
              ((aux.lastBob Fin.elim0 Fin.elim0).comp
                ((Channel.id aux.SA).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count))))).comp
            ((Channel.ofEquiv (Equiv.prodComm KB' aux.SA)).comp
              ((Channel.id KB').tensor (Channel.traceOutRightChan aux.SA aux.SB)))).apply U := by
        intro U
        simp only [Channel.comp_apply]
        apply congrArg (Channel.traceOutRightChan BOut E).apply
        apply congrArg (aux.lastBob Fin.elim0 Fin.elim0).apply
        ext ⟨m₁, k₁⟩ ⟨m₂, k₂⟩
        rw [Channel.ofEquiv_apply, Channel.ofEquiv_apply, id_tensor_traceOutRight_apply]
        have hL' : ((Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)).tensor
            (Channel.traceOutRightChan aux.SA aux.SB)).apply U (k₁, m₁) (k₂, m₂) =
            ∑ e : Fin (aux.firstBob Fin.elim0).count, ∑ mB : aux.SB,
              U ((k₁, e), (m₁, mB)) ((k₂, e), (m₂, mB)) :=
          traceOutRight_tensor_traceOutRight_apply U k₁ k₂ m₁ m₂
        simp only [Matrix.submatrix_apply, Equiv.prodComm_symm, Equiv.prodComm_apply, Prod.swap_prod_mk]
        rw [hL']
        refine Finset.sum_congr rfl fun e _ => ?_
        exact (id_tensor_traceOutRight_apply U (k₁, e) (k₂, e) m₁ m₂).symm
      rw [Channel.tensor_congr hsplitA hsplitB, Channel.tensor_comp_apply, Channel.comp_apply,
        step4Trace1, Channel.comp_apply]
      apply congrArg ((aux.lastAlice Fin.elim0 Fin.elim0).comp _ |>.tensor _).apply
      apply congrArg (Channel.ofEquiv _).apply
      rw [← Channel.comp_apply ((Channel.id (KA' × KB')).tensor _), ← Channel.tensor_comp_apply]
      refine Channel.tensor_congr (fun U => by rw [Channel.comp_apply, Channel.id_apply]) (fun U => ?_) _
      rw [Channel.tensor_comp_apply]
    -- Show ideal channel `post1 ∘ (id_{KA' × KB'} ⊗ (id ⊗ id)) ∘ step4Enc` equals `(id ⊗ traceOutE) ∘ aux ∘ V₀`!
    have hIdeal1 :
        post1.apply ∘ ((((Channel.id (KA' × KB')).tensor ((Channel.id aux.SA).tensor (Channel.id aux.SB))).apply) ∘
          (step4Enc V₀ hV₀ aux η_aux hη_aux).apply) =
        (((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply ∘
          (aux.apply η_aux Fin.elim0 Fin.elim0)) ∘ (Channel.ofIsometry V₀ hV₀).apply := by
      funext X
      simp only [Function.comp_apply]
      have hidAll : ((Channel.id (KA' × KB')).tensor ((Channel.id aux.SA).tensor (Channel.id aux.SB))).apply
          ((step4Enc V₀ hV₀ aux η_aux hη_aux).apply X) = (step4Enc V₀ hV₀ aux η_aux hη_aux).apply X := by
        have hid2 : ∀ U, ((Channel.id aux.SA).tensor (Channel.id aux.SB)).apply U = (Channel.id (aux.SA × aux.SB)).apply U := by
          intro U; rw [Channel.tensor_apply, Channel.id_apply]; unfold Channel.applyPair Channel.id
          change ∑ _ : Fin 1, ∑ _ : Fin 1,
            Matrix.kronecker (1 : Square aux.SA) (1 : Square aux.SB) * U *
              (Matrix.kronecker (1 : Square aux.SA) (1 : Square aux.SB))ᴴ = U
          simp
        rw [Channel.tensor_congr (fun _ => rfl) hid2]
        rw [Channel.tensor_apply]; unfold Channel.applyPair Channel.id
        change ∑ _ : Fin 1, ∑ _ : Fin 1,
          Matrix.kronecker (1 : Square (KA' × KB')) (1 : Square (aux.SA × aux.SB)) * _ *
            (Matrix.kronecker (1 : Square (KA' × KB')) (1 : Square (aux.SA × aux.SB)))ᴴ = _
        simp
      rw [hidAll]
      dsimp only [post1, step4Enc]
      rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply, Channel.comp_apply,
        Channel.comp_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply]
      set Y0 := ((Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) _).tensor
        (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0)) _)).apply
        ((Channel.ofEquiv (swapMiddleEquiv AOut (BOut × E) SA_aux SB_aux)).apply
          ((Channel.prepareState (AOut × (BOut × E)) η_aux hη_aux).apply
            ((Channel.ofIsometry V₀ hV₀).apply X)))
      have hsub : (Y0.submatrix (step4EncOutEquiv KA' aux.SA aux.SB KB').symm
          (step4EncOutEquiv KA' aux.SA aux.SB KB').symm).submatrix
          ((step4EncOutEquiv KA' aux.SA aux.SB KB').symm.trans (swapMiddleEquiv KA' aux.SA aux.SB KB')).symm
          ((step4EncOutEquiv KA' aux.SA aux.SB KB').symm.trans (swapMiddleEquiv KA' aux.SA aux.SB KB')).symm =
          Y0.submatrix swapMiddle swapMiddle := by
        ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
      rw [hsub]
      -- Commute `traceOutEnv` across `swapMiddle`!
      have htrSwap :
          (((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB)).tensor
           ((Channel.id aux.SA).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)))).apply
            (Y0.submatrix swapMiddle swapMiddle) =
          ((((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SA)).tensor
            ((Channel.id aux.SB).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)))).apply
            Y0).submatrix swapMiddle swapMiddle := by
        rw [Channel.tensor_swapMiddle_apply]
        rfl
      have h1 :
          (((aux.lastAlice Fin.elim0 Fin.elim0).comp
              ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB))).tensor
           ((Channel.traceOutRightChan BOut E).comp
              ((aux.lastBob Fin.elim0 Fin.elim0).comp
                ((Channel.id aux.SA).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)))))).apply
            (Y0.submatrix swapMiddle swapMiddle) =
          (((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply
            (((aux.lastAlice Fin.elim0 Fin.elim0).tensor (aux.lastBob Fin.elim0 Fin.elim0)).apply
              ((((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB)).tensor
                ((Channel.id aux.SA).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count)))).apply
                (Y0.submatrix swapMiddle swapMiddle)))) := by
        have hcA : ∀ U,
            ((aux.lastAlice Fin.elim0 Fin.elim0).comp
              ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB))).apply U =
            ((Channel.id AOut).comp ((aux.lastAlice Fin.elim0 Fin.elim0).comp
              ((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SB)))).apply U :=
          fun U => by symm; rw [Channel.comp_apply, Channel.id_apply]
        rw [Channel.tensor_congr hcA (fun _ => rfl), Channel.tensor_comp_apply, Channel.comp_apply,
          Channel.tensor_comp_apply, Channel.comp_apply]
      rw [h1, htrSwap]
      unfold GenProtocol.apply
      rw [← Channel.tensor_apply (aux.lastAlice Fin.elim0 Fin.elim0) (aux.lastBob Fin.elim0 Fin.elim0)]
      apply congrArg ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply
      apply congrArg ((aux.lastAlice Fin.elim0 Fin.elim0).tensor (aux.lastBob Fin.elim0 Fin.elim0)).apply
      apply congrArg (fun W : Square ((aux.KA × aux.SA) × (aux.SB × aux.KB)) =>
        Matrix.submatrix W swapMiddle swapMiddle)
      dsimp only [Y0]
      rw [← Channel.comp_apply (((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SA)).tensor _),
        ← Channel.tensor_comp_apply]
      have hpA' : ∀ U,
          (((Channel.traceOutRightChan aux.KA (Fin (aux.firstAlice Fin.elim0).count)).tensor (Channel.id aux.SA)).comp
            (Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).apply U =
          (aux.firstAlice Fin.elim0).apply U :=
        fun U => by rw [Channel.comp_apply]; exact traceOutEnv_purifyAlice (aux.firstAlice Fin.elim0) U
      have hpB' : ∀ U,
          (((Channel.id aux.SB).tensor (Channel.traceOutRightChan aux.KB (Fin (aux.firstBob Fin.elim0).count))).comp
            (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))).apply U =
          (aux.firstBob Fin.elim0).apply U :=
        fun U => by rw [Channel.comp_apply]; exact traceOutEnv_purifyBob (aux.firstBob Fin.elim0) U
      rw [Channel.tensor_congr hpA' hpB', Channel.ofEquiv_apply, Channel.prepareState_apply, Channel.tensor_apply]
      apply congrArg ((aux.firstAlice Fin.elim0).applyPair (aux.firstBob Fin.elim0))
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    -- Now combine `hActual`, `hIdeal1`, `hAux`, `hWV`, and `hT₁`!
    have hstep_route : DiamondAtMost
        (aliceOnlyChannel (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB) σ4 hσ4 x y).apply
        ((((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply ∘
          (aux.apply η_aux Fin.elim0 Fin.elim0)) ∘ (Channel.ofIsometry V₀ hV₀).apply)
        (εA + εB) := by
      rw [hActual, ← hIdeal1]
      exact diamondAtMost_comp_left post1
        (diamondAtMost_comp_right (step4Enc V₀ hV₀ aux η_aux hη_aux) (by positivity)
          (diamondAtMost_tensor_id_left (diamondAtMost_tensor hεA hdA hdB)))
    have hstep_aux : DiamondAtMost
        ((((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply ∘
          (aux.apply η_aux Fin.elim0 Fin.elim0)) ∘ (Channel.ofIsometry V₀ hV₀).apply)
        T₁.apply ε_aux := by
      have hR : T₁.apply =
          (((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply ∘
            (Channel.ofIsometry W_mat hW_unit).apply) ∘ (Channel.ofIsometry V₀ hV₀).apply := by
        funext X
        simp only [Function.comp_apply, ← hT₁ X, Channel.ofIsometry_apply]
        congr 1
        calc
          V₁ * X * V₁ᴴ = (W_mat * V₀) * X * (W_mat * V₀)ᴴ := by rw [hWV]
          _ = W_mat * (V₀ * X * V₀ᴴ) * W_matᴴ := by
                rw [Matrix.conjTranspose_mul]; simp only [Matrix.mul_assoc]
      rw [hR]
      exact diamondAtMost_comp_right (Channel.ofIsometry V₀ hV₀) hε_aux
        (diamondAtMost_comp_left ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)) hAux)
    have htr := diamondAtMost_trans hstep_route hstep_aux
    have hcomm : εA + εB + ε_aux = ε_aux + (εA + εB) := by ring
    rw [hcomm] at htr
    exact htr
  · -- Case `f x y = false`: target is `T₀`!
    have hff : f x y = false := Bool.eq_false_iff.mpr hf
    simp only [hff, Bool.false_eq_true, ↓reduceIte]
    let routeA0 : Channel aux.SA aux.SA := (Channel.traceOutRightChan aux.SA aux.SA).comp chanA
    let routeB0 : Channel aux.SB aux.SB := (Channel.traceOutLeftChan aux.SB aux.SB).comp chanB
    have hdA : DiamondAtMost routeA0.apply (Channel.id aux.SA).apply εA := by
      have h1 : routeA0.apply = fun X =>
          let Y := pA.apply σA x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if f x y then traceOutLeft Y else traceOutRight Y := by
        funext X; simp only [routeA0, Channel.comp_apply, Channel.traceOutRightChan_apply, hchanA_eq,
          hff, Bool.false_eq_true, ↓reduceIte]
      have h2 : (Channel.id aux.SA).apply = id := funext Channel.id_apply
      rw [h1, h2]; exact hpA
    have hdB : DiamondAtMost routeB0.apply (Channel.id aux.SB).apply εB := by
      have h1 : routeB0.apply = fun X =>
          let Y := pB.apply σB x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if !(f x y) then traceOutLeft Y else traceOutRight Y := by
        funext X; simp only [routeB0, Channel.comp_apply, Channel.traceOutLeftChan_apply, hchanB_eq,
          hff, Bool.not_false, ↓reduceIte]
      have h2 : (Channel.id aux.SB).apply = id := funext Channel.id_apply
      rw [h1, h2]; exact hpB
    let post0 : Channel ((KA' × KB') × (aux.SA × aux.SB)) (AOut × BOut) :=
      (((Channel.traceOutRightChan AOut SA_aux).comp
          (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0))
            (purifyAliceIso_isometry _))).tensor
       ((Channel.traceOutRightChan BOut E).comp
          ((Channel.traceOutRightChan (BOut × E) SB_aux).comp
            (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0))
              (purifyBobIso_isometry _))))).comp
        (Channel.ofEquiv (step4EncOutEquiv KA' aux.SA aux.SB KB').symm)
    have hActual :
        (aliceOnlyChannel (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB) σ4 hσ4 x y).apply =
        post0.apply ∘ ((((Channel.id (KA' × KB')).tensor (routeA0.tensor routeB0)).apply) ∘
          (step4Enc V₀ hV₀ aux η_aux hη_aux).apply) := by
      funext X
      rw [aliceOnlyChannel_apply, step4Protocol_apply, Function.comp_apply, Function.comp_apply]
      dsimp only [step4DecA, step4DecB, post0, routeA0, routeB0]
      simp only [hff, Bool.false_eq_true, ↓reduceIte]
      have hsplitA : ∀ U,
          ((Channel.traceOutRightChan AOut SA_aux).comp
            ((Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _)).comp
              ((Channel.id KA').tensor (Channel.traceOutRightChan aux.SA aux.SB)))).apply U =
          (((Channel.traceOutRightChan AOut SA_aux).comp
              (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).comp
            ((Channel.id KA').tensor (Channel.traceOutRightChan aux.SA aux.SB))).apply U := by
        intro U; simp only [Channel.comp_apply]
      have hsplitB : ∀ U,
          ((Channel.traceOutRightChan BOut E).comp
            ((Channel.traceOutRightChan (BOut × E) SB_aux).comp
              ((Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _)).comp
                ((Channel.ofEquiv (Equiv.prodComm KB' aux.SB)).comp
                  ((Channel.id KB').tensor (Channel.traceOutLeftChan aux.SA aux.SB)))))).apply U =
          (((Channel.traceOutRightChan BOut E).comp
              ((Channel.traceOutRightChan (BOut × E) SB_aux).comp
                (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _)))).comp
            ((Channel.ofEquiv (Equiv.prodComm KB' aux.SB)).comp
              ((Channel.id KB').tensor (Channel.traceOutLeftChan aux.SA aux.SB)))).apply U := by
        intro U; simp only [Channel.comp_apply]
      rw [Channel.tensor_congr hsplitA hsplitB, Channel.tensor_comp_apply, Channel.comp_apply,
        step4Trace0, Channel.comp_apply]
      apply congrArg (((Channel.traceOutRightChan AOut SA_aux).comp _).tensor _).apply
      apply congrArg (Channel.ofEquiv _).apply
      rw [← Channel.comp_apply ((Channel.id (KA' × KB')).tensor _), ← Channel.tensor_comp_apply]
      refine Channel.tensor_congr (fun U => by rw [Channel.comp_apply, Channel.id_apply]) (fun U => ?_) _
      rw [Channel.tensor_comp_apply]
    have hIdeal0 :
        post0.apply ∘ ((((Channel.id (KA' × KB')).tensor ((Channel.id aux.SA).tensor (Channel.id aux.SB))).apply) ∘
          (step4Enc V₀ hV₀ aux η_aux hη_aux).apply) = T₀.apply := by
      funext X
      simp only [Function.comp_apply]
      have hidAll : ((Channel.id (KA' × KB')).tensor ((Channel.id aux.SA).tensor (Channel.id aux.SB))).apply
          ((step4Enc V₀ hV₀ aux η_aux hη_aux).apply X) = (step4Enc V₀ hV₀ aux η_aux hη_aux).apply X := by
        have hid2 : ∀ U, ((Channel.id aux.SA).tensor (Channel.id aux.SB)).apply U = (Channel.id (aux.SA × aux.SB)).apply U := by
          intro U; rw [Channel.tensor_apply, Channel.id_apply]; unfold Channel.applyPair Channel.id
          change ∑ _ : Fin 1, ∑ _ : Fin 1,
            Matrix.kronecker (1 : Square aux.SA) (1 : Square aux.SB) * U *
              (Matrix.kronecker (1 : Square aux.SA) (1 : Square aux.SB))ᴴ = U
          simp
        rw [Channel.tensor_congr (fun _ => rfl) hid2, Channel.tensor_apply]
        unfold Channel.applyPair Channel.id
        change ∑ _ : Fin 1, ∑ _ : Fin 1,
          Matrix.kronecker (1 : Square (KA' × KB')) (1 : Square (aux.SA × aux.SB)) * _ *
            (Matrix.kronecker (1 : Square (KA' × KB')) (1 : Square (aux.SA × aux.SB)))ᴴ = _
        simp
      rw [hidAll]
      dsimp only [post0, step4Enc]
      rw [Channel.comp_apply, Channel.comp_apply, Channel.comp_apply, Channel.comp_apply,
        Channel.comp_apply, Channel.ofEquiv_apply, Channel.ofEquiv_apply]
      have hcancelE : ∀ W : Square ((KA' × aux.SA) × (aux.SB × KB')),
          (W.submatrix (step4EncOutEquiv KA' aux.SA aux.SB KB').symm
            (step4EncOutEquiv KA' aux.SA aux.SB KB').symm).submatrix
            (step4EncOutEquiv KA' aux.SA aux.SB KB').symm.symm
            (step4EncOutEquiv KA' aux.SA aux.SB KB').symm.symm = W := by
        intro W; ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
      rw [hcancelE]
      -- Pull `(traceOutRightChan AOut SA_aux) ⊗ (traceOutRightChan BOut E ∘ traceOutRightChan (BOut × E) SB_aux)`
      -- outside `(leftInverseOfIsometry ⊗ leftInverseOfIsometry) ∘ (ofIsometry ⊗ ofIsometry)`!
      have h1 :
          (((Channel.traceOutRightChan AOut SA_aux).comp
              (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).tensor
           ((Channel.traceOutRightChan BOut E).comp
              ((Channel.traceOutRightChan (BOut × E) SB_aux).comp
                (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))))).apply
            (((Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _)).tensor
              (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))).apply
              ((Channel.ofEquiv (swapMiddleEquiv AOut (BOut × E) SA_aux SB_aux)).apply
                ((Channel.prepareState (AOut × (BOut × E)) η_aux hη_aux).apply
                  ((Channel.ofIsometry V₀ hV₀).apply X)))) =
          ((Channel.id AOut).tensor (Channel.traceOutRightChan BOut E)).apply
            (((Channel.traceOutRightChan AOut SA_aux).tensor (Channel.traceOutRightChan (BOut × E) SB_aux)).apply
              ((Channel.ofEquiv (swapMiddleEquiv AOut (BOut × E) SA_aux SB_aux)).apply
                ((Channel.prepareState (AOut × (BOut × E)) η_aux hη_aux).apply
                  ((Channel.ofIsometry V₀ hV₀).apply X)))) := by
        have hcomp1 : ∀ U,
            (((Channel.traceOutRightChan AOut SA_aux).comp
                (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).tensor
             (((Channel.traceOutRightChan BOut E).comp (Channel.traceOutRightChan (BOut × E) SB_aux)).comp
                (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _)))).apply U =
            (((Channel.traceOutRightChan AOut SA_aux).comp
                (Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).tensor
             ((Channel.traceOutRightChan BOut E).comp
                ((Channel.traceOutRightChan (BOut × E) SB_aux).comp
                  (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))))).apply U :=
          Channel.tensor_congr (fun _ => rfl) (fun V => by simp only [Channel.comp_apply])
        rw [← hcomp1, Channel.tensor_comp_apply, Channel.comp_apply]
        have hcancelIso : ∀ M,
            (((Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _)).tensor
              (Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))).apply
              (((Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _)).tensor
                (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))).apply M)) = M := by
          intro M
          rw [← Channel.comp_apply, ← Channel.tensor_comp_apply]
          have hL' : ∀ U,
              ((Channel.leftInverseOfIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _)).comp
                (Channel.ofIsometry (purifyAliceIso (aux.firstAlice Fin.elim0)) (purifyAliceIso_isometry _))).apply U =
              (Channel.id (AOut × SA_aux)).apply U := by
            intro U
            rw [Channel.comp_apply, Channel.ofIsometry_apply, Channel.leftInverseOfIsometry_apply_conj,
              Channel.id_apply]
          have hR' : ∀ U,
              ((Channel.leftInverseOfIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _)).comp
                (Channel.ofIsometry (purifyBobIso (aux.firstBob Fin.elim0)) (purifyBobIso_isometry _))).apply U =
              (Channel.id ((BOut × E) × SB_aux)).apply U := by
            intro U
            rw [Channel.comp_apply, Channel.ofIsometry_apply, Channel.leftInverseOfIsometry_apply_conj,
              Channel.id_apply]
          rw [Channel.tensor_congr hL' hR', Channel.tensor_apply]
          unfold Channel.applyPair Channel.id
          change ∑ _ : Fin 1, ∑ _ : Fin 1,
            Matrix.kronecker (1 : Square (AOut × SA_aux)) (1 : Square ((BOut × E) × SB_aux)) * M *
              (Matrix.kronecker (1 : Square (AOut × SA_aux)) (1 : Square ((BOut × E) × SB_aux)))ᴴ = M
          simp
        rw [hcancelIso]
        have hcomp2 : ∀ U,
            (((Channel.id AOut).comp (Channel.traceOutRightChan AOut SA_aux)).tensor
              ((Channel.traceOutRightChan BOut E).comp (Channel.traceOutRightChan (BOut × E) SB_aux))).apply U =
            ((Channel.traceOutRightChan AOut SA_aux).tensor
              ((Channel.traceOutRightChan BOut E).comp (Channel.traceOutRightChan (BOut × E) SB_aux))).apply U :=
          Channel.tensor_congr (fun V => by rw [Channel.comp_apply, Channel.id_apply]) (fun _ => rfl)
        rw [← hcomp2, Channel.tensor_comp_apply, Channel.comp_apply]
      rw [h1]
      -- Trace out `η_aux` (since `η_aux.trace = 1`)!
      have htrEta : ∀ M : Square (AOut × (BOut × E)),
          ((Channel.traceOutRightChan AOut SA_aux).tensor (Channel.traceOutRightChan (BOut × E) SB_aux)).apply
            ((Channel.ofEquiv (swapMiddleEquiv AOut (BOut × E) SA_aux SB_aux)).apply
              ((Channel.prepareState (AOut × (BOut × E)) η_aux hη_aux).apply M)) = M := by
        intro M
        rw [Channel.ofEquiv_apply, Channel.prepareState_apply]
        ext ⟨a₁, b₁⟩ ⟨a₂, b₂⟩
        rw [traceOutRight_tensor_traceOutRight_apply]
        simp only [Matrix.submatrix_apply, swapMiddleEquiv, swapMiddle, Equiv.coe_fn_symm_mk,
          Matrix.kronecker, Matrix.kroneckerMap_apply]
        have hsum : ∑ sA : SA_aux, ∑ sB : SB_aux, M (a₁, b₁) (a₂, b₂) * η_aux (sA, sB) (sA, sB) =
            M (a₁, b₁) (a₂, b₂) * η_aux.trace := by
          rw [Matrix.trace, Fintype.sum_prod_type, Finset.mul_sum]
          refine Finset.sum_congr rfl fun sA _ => ?_
          rw [Finset.mul_sum]
          rfl
        rw [hsum, hη_aux.2, mul_one]
      rw [htrEta, hT₀]
    have hstep_route : DiamondAtMost
        (aliceOnlyChannel (step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB) σ4 hσ4 x y).apply
        T₀.apply (εA + εB) := by
      rw [hActual, ← hIdeal0]
      exact diamondAtMost_comp_left post0
        (diamondAtMost_comp_right (step4Enc V₀ hV₀ aux η_aux hη_aux) (by positivity)
          (diamondAtMost_tensor_id_left (diamondAtMost_tensor hεA hdA hdB)))
    exact diamondAtMost_mono hstep_route (by linarith)

end RoutingAndStep4

/-! ### Section 9: Final Assembly (`allClassicallyControlledChannelsReduce`) -/

section FinalAssembly

set_option synthInstance.maxSize 4096

/-- Reindex `Fin (N * (mA + mB)) → T` into `Fin N → (Fin mA → T) × (Fin mB → T)`. -/
def splitCopiesEquiv (N mA mB : ℕ) (T : Type) :
    (Fin (N * (mA + mB)) → T) ≃ (Fin N → (Fin mA → T) × (Fin mB → T)) where
  toFun := fun f t =>
    (fun i => f (finProdFinEquiv (t, Fin.castAdd mB i)),
     fun j => f (finProdFinEquiv (t, Fin.natAdd mA j)))
  invFun := fun g idx =>
    let p := finProdFinEquiv.symm idx
    Fin.addCases (fun i => (g p.1).1 i) (fun j => (g p.1).2 j) p.2
  left_inv := by
    intro f
    funext idx
    dsimp only
    have hidx : finProdFinEquiv (finProdFinEquiv.symm idx) = idx := Equiv.apply_symm_apply _ _
    generalize finProdFinEquiv.symm idx = p at hidx ⊢
    rcases p with ⟨t, u⟩
    revert hidx
    refine Fin.addCases (fun i h => ?_) (fun j h => ?_) u
    · simp only [Fin.addCases_left, h]
    · simp only [Fin.addCases_right, h]
  right_inv := by
    intro g
    funext t
    apply Prod.ext <;> (funext i; simp [Equiv.symm_apply_apply])

lemma splitCopies_tensorPowState {L R : Type} (ρ : Square (L × R)) (N mA mB : ℕ)
    (f₁ f₂ : Fin (N * (mA + mB)) → L) (g₁ g₂ : Fin (N * (mA + mB)) → R) :
    (∏ t : Fin (N * (mA + mB)), ρ (f₁ t, g₁ t) (f₂ t, g₂ t)) =
    tensorPowState
      ((Matrix.kronecker (tensorPowState ρ mA) (tensorPowState ρ mB)).submatrix swapMiddle swapMiddle) N
      (splitCopiesEquiv N mA mB L f₁, splitCopiesEquiv N mA mB R g₁)
      (splitCopiesEquiv N mA mB L f₂, splitCopiesEquiv N mA mB R g₂) := by
  rw [← Equiv.prod_comp finProdFinEquiv, Fintype.prod_prod_type]
  unfold tensorPowState
  refine Finset.prod_congr rfl fun t _ => ?_
  rw [Fin.prod_univ_add]
  rfl

/-- Pre-processing resource registers `(L_in, R_in)` via local channels `(decL, decR)` before a `GenProtocol`. -/
def preProcessResource {n : ℕ} {A B AOut BOut L_in R_in L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L_in] [DecidableEq R_in]
    [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut]
    [Fintype L_in] [Fintype R_in] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R)
    (decL : Channel L_in L) (decR : Channel R_in R) :
    GenProtocol n A B AOut BOut L_in R_in where
  KA := p.KA
  SA := p.SA
  KB := p.KB
  SB := p.SB
  firstAlice := fun x => (p.firstAlice x).comp ((Channel.id A).tensor decL)
  firstBob := fun y => (p.firstBob y).comp ((Channel.id B).tensor decR)
  lastAlice := p.lastAlice
  lastBob := p.lastBob

lemma preProcessResource_apply {n : ℕ} {A B AOut BOut L_in R_in L R : Type}
    [DecidableEq A] [DecidableEq B] [DecidableEq L_in] [DecidableEq R_in]
    [DecidableEq L] [DecidableEq R]
    [Fintype A] [Fintype B] [Fintype AOut] [Fintype BOut]
    [Fintype L_in] [Fintype R_in] [Fintype L] [Fintype R]
    (p : GenProtocol n A B AOut BOut L R)
    (decL : Channel L_in L) (decR : Channel R_in R)
    (σ_in : Square (L_in × R_in)) (x y : Bits n) (X : Square (A × B)) :
    (preProcessResource p decL decR).apply σ_in x y X =
    p.apply ((decL.tensor decR).apply σ_in) x y X := by
  unfold GenProtocol.apply preProcessResource
  dsimp only
  have h1 :
      (((p.firstAlice x).comp ((Channel.id A).tensor decL)).applyPair
        ((p.firstBob y).comp ((Channel.id B).tensor decR))
        ((Matrix.kronecker X σ_in).submatrix swapMiddle swapMiddle)) =
      (p.firstAlice x).applyPair (p.firstBob y)
        ((Matrix.kronecker X ((decL.tensor decR).apply σ_in)).submatrix swapMiddle swapMiddle) := by
    rw [← Channel.tensor_apply, Channel.tensor_comp_apply, Channel.comp_apply,
      Channel.tensor_swapMiddle_apply, Channel.tensor_apply]
    congr 1; congr 1
    have hss : (((Matrix.kronecker X σ_in).submatrix swapMiddle swapMiddle).submatrix
        swapMiddle swapMiddle) = Matrix.kronecker X σ_in := by
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    rw [hss, Channel.tensor_apply_kronecker]
    have hid2 : ((Channel.id A).tensor (Channel.id B)).apply X = X := by
      rw [Channel.tensor_apply]; unfold Channel.applyPair Channel.id
      change ∑ _ : Fin 1, ∑ _ : Fin 1,
        Matrix.kronecker (1 : Square A) (1 : Square B) * X *
          (Matrix.kronecker (1 : Square A) (1 : Square B))ᴴ = X
      simp
    rw [hid2]
  rw [h1]

lemma id_tensor_id_apply {U V : Type} [DecidableEq U] [DecidableEq V] [Fintype U] [Fintype V]
    (X : Square (U × V)) :
    ((Channel.id U).tensor (Channel.id V)).apply X = X := by
  rw [Channel.tensor_apply]; unfold Channel.applyPair Channel.id
  change ∑ _ : Fin 1, ∑ _ : Fin 1,
    Matrix.kronecker (1 : Square U) (1 : Square V) * X *
      (Matrix.kronecker (1 : Square U) (1 : Square V))ᴴ = X
  simp

end FinalAssembly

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
                (target (f x y)).apply δ := by
  set_option synthInstance.maxSize 4096 in
  -- Step A (Depends ONLY on `a, b, aOut, bOut, target, δ`):
  -- 1. Build Stinespring isometries `V₀, V₁` for `target false, target true` into `Basis aOut × (Basis bOut × Fin c)`.
  let c : ℕ := max (target false).count (target true).count
  have hc0 : (target false).count ≤ c := le_max_left _ _
  have hc1 : (target true).count ≤ c := le_max_right _ _
  have hc_pos : 0 < c := lt_of_lt_of_le (Channel.count_pos (target false)) hc0
  have : Nonempty (Fin c) := ⟨⟨0, hc_pos⟩⟩
  let V₀ : Matrix (Basis aOut × (Basis bOut × Fin c)) (Basis a × Basis b) ℂ :=
    stinespringIso (target false) c
  let V₁ : Matrix (Basis aOut × (Basis bOut × Fin c)) (Basis a × Basis b) ℂ :=
    stinespringIso (target true) c
  have hV₀ : V₀.conjTranspose * V₀ = 1 := stinespringIso_isometry (target false) c hc0
  have hV₁ : V₁.conjTranspose * V₁ = 1 := stinespringIso_isometry (target true) c hc1
  -- 2. Extend `V₀ ↦ V₁` to a bipartite unitary `W_mat` on `Basis aOut × (Basis bOut × Fin c)`.
  obtain ⟨W_mat, hW_unit, _, hWV⟩ := exists_unitary_mul_eq_of_conjTranspose_mul_eq V₁ V₀ (by rw [hV₁, hV₀])
  -- 3. Build 1-round Beigi-König auxiliary NLQC `aux` for `W_mat` to accuracy `δ / 4`.
  obtain ⟨SA_aux, SB_aux, hfinSA, hfinSB, hdecSA, hdecSB, hneSA, hneSB, η_aux, hη_aux, aux, hAux⟩ :=
    beigiKonig_nlqc (Channel.ofIsometry W_mat hW_unit) (δ / 4) (by linarith)
  letI := hfinSA; letI := hfinSB; letI := hdecSA; letI := hdecSB; letI := hneSA; letI := hneSB
  -- 4. Choose PBT port count `N` for lifting `(Basis a, Basis b)` to accuracy `δ / 4`.
  obtain ⟨N, hN, hPBT⟩ := pbt_diamondAtMost (Basis a × Basis b) (δ / 4) (by linarith)
  -- 5. Fix constant parameters `ε, copies, extraBudget` depending ONLY on `a, b, aOut, bOut, target, δ`!
  let mA : ℕ := Fintype.card aux.SA
  let mB : ℕ := Fintype.card aux.SB
  let copies : ℕ := N * (mA + mB)
  let E_type := Basis a × (Fin N → Basis a × Basis b)
  let aExtra : ℕ := Fintype.card E_type
  let extraBudget : ℕ := aExtra + aExtra
  let ε : ℝ := δ / (4 * ((mA + mB : ℕ) + 1 : ℝ))
  have hε_pos : 0 < ε := by positivity
  refine ⟨ε, copies, extraBudget, hε_pos, ?_⟩
  -- Step B: Given arbitrary `(n, f, l, r, ρ, hρ, hRoutes)`, construct `η` and `p`!
  intro n f l r ρ hρ hRoutes
  refine ⟨aExtra, aExtra, le_refl _, ?_⟩
  -- Construct `η : Square (Bits aExtra × Bits aExtra)` by embedding `liftExtraState` via `embedBitsInj E_type`.
  let ι : E_type ↪ Bits aExtra := embedBitsInj E_type
  let η : Square (Bits aExtra × Bits aExtra) :=
    ((embedInjChan ι).tensor (embedInjChan ι)).apply (liftExtraState (Basis a) (Basis b) N)
  have hη : IsState η :=
    isState_channel_apply _ (isState_liftExtraState (Basis a) (Basis b) N)
  refine ⟨η, hη, ?_⟩
  -- Extract 1-qubit `f`-routing protocol `p_f` and exact `¬f`-routing protocol `flipProtocol p_f`!
  obtain ⟨p_f, hp_f⟩ := hRoutes
  have hp_notf : ∀ x y, DiamondAtMost
      (fun X =>
        let Y := (flipProtocol p_f).apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
        if !(f x y) then traceOutLeft Y else traceOutRight Y)
      id ε := by
    intro x y
    have hfun :
        (fun X =>
          let Y := (flipProtocol p_f).apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if !(f x y) then traceOutLeft Y else traceOutRight Y) =
        (fun X =>
          let Y := p_f.apply ρ x y (Matrix.kronecker X (1 : Square (Fin 1)))
          if f x y then traceOutLeft Y else traceOutRight Y) := by
      funext X; dsimp only; rw [flipProtocol_apply]; cases f x y <;> rfl
    rw [hfun]; exact hp_f x y
  -- Build general-register routing protocols `pA` (`f`-routes `aux.SA`) and `pB` (`¬f`-routes `aux.SB`)!
  let pA := routeRegProtocol p_f aux.SA
  let pB := routeRegProtocol (flipProtocol p_f) aux.SB
  -- Build Step 4 Alice-only protocol `p4` and lift to bipartite inputs via `liftAliceOnlyToBipartite`!
  let p4 := step4Protocol V₀ hV₀ aux η_aux hη_aux f pA pB
  let pLift := liftAliceOnlyToBipartite p4 N hN
  -- Pre-process resource `(Fin copies → Basis l) × Bits aExtra` to `((Fin N → (Fin mA → Basis l) × (Fin mB → Basis l)) × E_type)`!
  let decResL : Channel ((Fin copies → Basis l) × Bits aExtra)
      ((Fin N → (Fin mA → Basis l) × (Fin mB → Basis l)) × E_type) :=
    (Channel.ofEquiv (splitCopiesEquiv N mA mB (Basis l))).tensor (decodeInjChan ι)
  let decResR : Channel ((Fin copies → Basis r) × Bits aExtra)
      ((Fin N → (Fin mA → Basis r) × (Fin mB → Basis r)) × E_type) :=
    (Channel.ofEquiv (splitCopiesEquiv N mA mB (Basis r))).tensor (decodeInjChan ι)
  let pGen := preProcessResource pLift decResL decResR
  refine ⟨pGen.toProtocol, fun x y => ?_⟩
  -- Prove `(decResL ⊗ decResR) (resourceWithCopies ρ copies η) = liftResource σ4 N`!
  let σ4 : Square (((Fin mA → Basis l) × (Fin mB → Basis l)) × ((Fin mA → Basis r) × (Fin mB → Basis r))) :=
    (Matrix.kronecker (tensorPowState ρ mA) (tensorPowState ρ mB)).submatrix swapMiddle swapMiddle
  have hσ4 : IsState σ4 :=
    isState_submatrix_equiv (swapMiddleEquiv _ _ _ _)
      (isState_kronecker (isState_tensorPowState hρ mA) (isState_tensorPowState hρ mB))
  have hRes : (decResL.tensor decResR).apply (resourceWithCopies ρ copies η) = liftResource σ4 N := by
    have hRWC : resourceWithCopies ρ copies η =
        (Matrix.kronecker (tensorPowState ρ copies) η).submatrix swapMiddle swapMiddle := by
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩
      simp [resourceWithCopies, tensorPowState, swapMiddle, Matrix.kronecker, Matrix.kroneckerMap_apply]
    rw [hRWC]
    dsimp only [decResL, decResR]
    rw [Channel.tensor_swapMiddle_apply]
    have hss : (((Matrix.kronecker (tensorPowState ρ copies) η).submatrix swapMiddle swapMiddle).submatrix
        swapMiddle swapMiddle) = Matrix.kronecker (tensorPowState ρ copies) η := by
      ext ⟨⟨_, _⟩, ⟨_, _⟩⟩ ⟨⟨_, _⟩, ⟨_, _⟩⟩; rfl
    rw [hss, Channel.tensor_apply_kronecker]
    have hCopies : ((Channel.ofEquiv (splitCopiesEquiv N mA mB (Basis l))).tensor
        (Channel.ofEquiv (splitCopiesEquiv N mA mB (Basis r)))).apply (tensorPowState ρ copies) =
        tensorPowState σ4 N := by
      rw [Channel.tensor_ofEquiv_apply, Channel.ofEquiv_apply]
      ext ⟨f₁, g₁⟩ ⟨f₂, g₂⟩
      simp only [Matrix.submatrix_apply, Equiv.prodCongr_symm, Equiv.prodCongr_apply, Prod.map_apply]
      have h := splitCopies_tensorPowState ρ N mA mB
        ((splitCopiesEquiv N mA mB (Basis l)).symm f₁) ((splitCopiesEquiv N mA mB (Basis l)).symm f₂)
        ((splitCopiesEquiv N mA mB (Basis r)).symm g₁) ((splitCopiesEquiv N mA mB (Basis r)).symm g₂)
      simpa [tensorPowState, Equiv.apply_symm_apply, σ4] using h
    have hEta : ((decodeInjChan ι).tensor (decodeInjChan ι)).apply η =
        liftExtraState (Basis a) (Basis b) N := by
      dsimp only [η]
      rw [← Channel.comp_apply, ← Channel.tensor_comp_apply]
      have hid : ∀ U, ((decodeInjChan ι).comp (embedInjChan ι)).apply U = (Channel.id E_type).apply U := by
        intro U; rw [decodeInjChan_comp_embedInjChan, Channel.id_apply]
      rw [Channel.tensor_congr hid hid, id_tensor_id_apply]
    rw [hCopies, hEta]
    rfl
  -- Reduce `pGen.toProtocol.apply` to `pLift.apply (liftResource σ4 N) x y`!
  have hApplyEq : pGen.toProtocol.apply (resourceWithCopies ρ copies η) x y =
      pLift.apply (liftResource σ4 N) x y := by
    funext X
    rw [GenProtocol.toProtocol_apply, preProcessResource_apply, hRes]
  rw [hApplyEq]
  -- Apply Step 4 diamond-norm bound!
  have hStep4 : DiamondAtMost (aliceOnlyChannel p4 σ4 hσ4 x y).apply
      (target (f x y)).apply (δ / 4 + ((mA : ℝ) * ε + (mB : ℝ) * ε)) := by
    have h4 := step4Protocol_diamondAtMost (target false) (target true) V₀ V₁ hV₀ hV₁
      (traceOutE_stinespring (target false) c hc0)
      (traceOutE_stinespring (target true) c hc1)
      W_mat hW_unit hWV aux η_aux hη_aux hAux f pA pB
      (tensorPowState ρ mA) (isState_tensorPowState hρ mA)
      (tensorPowState ρ mB) (isState_tensorPowState hρ mB) x y
      (routeRegProtocol_diamondAtMost hρ p_f hp_f aux.SA x y)
      (routeRegProtocol_diamondAtMost hρ (flipProtocol p_f) hp_notf aux.SB x y)
    have htar : (if f x y = true then (target true).apply else (target false).apply) =
        (target (f x y)).apply := by
      cases f x y <;> rfl
    rw [htar] at h4
    exact h4
  -- Apply Step 5 unified lifting diamond-norm bound!
  have hStep5 := liftAliceOnlyToBipartite_diamondAtMost p4 σ4 hσ4 N hN x y (target (f x y))
    hStep4 hPBT
  -- Bound total error `δ/4 + (mA * ε + mB * ε) + δ/4 ≤ δ`!
  refine diamondAtMost_mono hStep5 ?_
  have hden_pos : (0 : ℝ) < ((mA + mB : ℕ) + 1 : ℝ) := by positivity
  have hroute_le : (mA : ℝ) * ε + (mB : ℝ) * ε ≤ δ / 4 := by
    have hsum : (mA : ℝ) * ε + (mB : ℝ) * ε = ((mA + mB : ℕ) : ℝ) * ε := by push_cast; ring
    rw [hsum]
    dsimp only [ε]
    rw [mul_div_assoc', div_le_div_iff₀ (by positivity) (by positivity)]
    have hlt : ((mA + mB : ℕ) : ℝ) ≤ ((mA + mB : ℕ) + 1 : ℝ) := by linarith
    nlinarith
  linarith
