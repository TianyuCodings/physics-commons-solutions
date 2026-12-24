import Mathlib

/-!
# Five-region cyclic HRT entropy inequality for rotating three-boundary AdS₃ wormholes (PC-000038)

This module proves `five_region_cyclic_hrt_three_boundary_wormhole` from `Challenge.lean`.
-/

open scoped BigOperators Matrix

/-- Six positive chiral horizon-length parameters `(ℓ₁ᴸ, ℓ₂ᴸ, ℓ₃ᴸ, ℓ₁ᴿ, ℓ₂ᴿ, ℓ₃ᴿ)` specifying a
classical rotating `(3,0)` three-boundary genus-zero `AdS₃ / Γ` wormhole in units `4 G_N = 1` and
`ℓ_AdS = 1`. The three event horizon lengths are `hᵢ = lᵢL + lᵢR`; when `lᵢL ≠ lᵢR`, the spacetime
is rotating and lacks time-reflection symmetry. -/
structure ThreeBoundaryWormhole where
  l1L : ℝ
  l2L : ℝ
  l3L : ℝ
  l1R : ℝ
  l2R : ℝ
  l3R : ℝ
  hl1L : 0 < l1L
  hl2L : 0 < l2L
  hl3L : 0 < l3L
  hl1R : 0 < l1R
  hl2R : 0 < l2R
  hl3R : 0 < l3R

/-- Chiral boost parameter `α > 0` determined by the three chiral cuff parameters `(l1, l2, l3)` via
`cosh α = (cosh l3 + cosh l1 * cosh l2) / (sinh l1 * sinh l2)` (`arXiv:2407.07165`, Eq. (21)). -/
noncomputable def boostAlpha (l1 l2 l3 : ℝ) : ℝ :=
  Real.arcosh ((Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / (Real.sinh l1 * Real.sinh l2))

/-- First hyperbolic `SL(2, ℝ)` generator `g₁(l1) = [[cosh l1, sinh l1], [sinh l1, cosh l1]]`,
generating spatial/null translations along Boundary 1 (`arXiv:2407.07165`, Eq. (17);
`arXiv:1412.0687`, Eq. (39)). -/
noncomputable def wormholeGen1 (l1 : ℝ) : Matrix.SpecialLinearGroup (Fin 2) ℝ :=
  ⟨!![Real.cosh l1, Real.sinh l1; Real.sinh l1, Real.cosh l1], by
    rw [Matrix.det_fin_two_of]
    simpa [sq] using Real.cosh_sq_sub_sinh_sq l1⟩

/-- Second hyperbolic `SL(2, ℝ)` generator
`g₂(l1, l2, l3) = [[cosh l2, exp α * sinh l2], [exp (-α) * sinh l2, cosh l2]]` with
`α = boostAlpha l1 l2 l3`, so that `-g₁ g₂⁻¹` has trace `2 cosh l3` (`arXiv:2407.07165`,
Eqs. (17)–(21); `arXiv:1412.0687`, Eq. (39)). -/
noncomputable def wormholeGen2 (l1 l2 l3 : ℝ) : Matrix.SpecialLinearGroup (Fin 2) ℝ :=
  let α := boostAlpha l1 l2 l3
  ⟨!![Real.cosh l2, Real.exp α * Real.sinh l2; Real.exp (-α) * Real.sinh l2, Real.cosh l2], by
    rw [Matrix.det_fin_two_of]
    have hexp : Real.exp α * Real.exp (-α) = 1 := by
      rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
    calc
      Real.cosh l2 * Real.cosh l2 -
          Real.exp α * Real.sinh l2 * (Real.exp (-α) * Real.sinh l2)
        = Real.cosh l2 ^ 2 - (Real.exp α * Real.exp (-α)) * Real.sinh l2 ^ 2 := by ring
      _ = Real.cosh l2 ^ 2 - Real.sinh l2 ^ 2 := by rw [hexp, one_mul]
      _ = 1 := Real.cosh_sq_sub_sinh_sq l2⟩

/-- Left chiral representation `ρ_L : F₂ →* SL(2, ℝ)` of the quotient fundamental group
`Γ ≅ FreeGroup (Fin 2)` (`0` corresponds to `g₁`, `1` corresponds to `g₂`). -/
noncomputable def rhoL (W : ThreeBoundaryWormhole) :
    FreeGroup (Fin 2) →* Matrix.SpecialLinearGroup (Fin 2) ℝ :=
  FreeGroup.lift (Fin.cases (wormholeGen1 W.l1L) (fun _ => wormholeGen2 W.l1L W.l2L W.l3L))

/-- Right chiral representation `ρ_R : F₂ →* SL(2, ℝ)` of the quotient fundamental group
`Γ ≅ FreeGroup (Fin 2)`. -/
noncomputable def rhoR (W : ThreeBoundaryWormhole) :
    FreeGroup (Fin 2) →* Matrix.SpecialLinearGroup (Fin 2) ℝ :=
  FreeGroup.lift (Fin.cases (wormholeGen1 W.l1R) (fun _ => wormholeGen2 W.l1R W.l2R W.l3R))

/-- Abelianization map `ab : F₂ → ℤ × ℤ` identifying `H₁(M; ℤ) ≅ Γᵃᵇ ≅ ℤ × ℤ`, sending generator `g₁`
to `(1, 0)` and generator `g₂` to `(0, 1)` (`arXiv:1412.0687`, Sec. 2.4; `arXiv:2407.07165`, App. A). -/
def homologyClass (w : FreeGroup (Fin 2)) : ℤ × ℤ :=
  Multiplicative.toAdd <|
    FreeGroup.lift
      (fun i : Fin 2 =>
        Multiplicative.ofAdd (Fin.cases ((1 : ℤ), (0 : ℤ)) (fun _ => ((0 : ℤ), (1 : ℤ))) i))
      w

/-- Normalized chiral boundary spinor representative on Boundary 1 at null coordinate `u` (`u = φ + t`
for left-movers, `v = φ - t` for right-movers) in the flat cylinder UV regulator `ds² = -dt² + dφ²`
(`arXiv:1412.0687`, Eq. (41); `arXiv:2407.07165`, Eq. (22)). Advancing `u ↦ u + 2π` acts by `wormholeGen1 l1`. -/
noncomputable def boundaryVec (l1 u : ℝ) : Fin 2 → ℝ :=
  let s := Real.sqrt (2 * Real.pi / l1)
  ![s * Real.sinh (l1 * u / (2 * Real.pi)), s * Real.cosh (l1 * u / (2 * Real.pi))]

/-- Two-dimensional symplectic pairing `x₁ y₀ - x₀ y₁ = (R_⊥ x) · y` used in the regulated AdS₃
geodesic length formula (`arXiv:1412.0687`, Eq. (14); `arXiv:2407.07165`, Eq. (59)). -/
def symplecticPair (x y : Fin 2 → ℝ) : ℝ :=
  x 1 * y 0 - x 0 * y 1

/-- Regulated length (in units `4 G_N = 1`) of the unique bulk spacelike geodesic in endpoint
homotopy class `w ∈ F₂` anchored on the Boundary 1 interval from `(ua, va)` to `(ub, vb)`
(`arXiv:1412.0687`, Eq. (14); `arXiv:2407.07165`, Eq. (59)). -/
noncomputable def openGeodesicLength (W : ThreeBoundaryWormhole)
    (ua ub va vb : ℝ) (w : FreeGroup (Fin 2)) : ℝ :=
  let uA := boundaryVec W.l1L ua
  let uB := Matrix.mulVec (rhoL W w : Matrix (Fin 2) (Fin 2) ℝ) (boundaryVec W.l1L ub)
  let vA := boundaryVec W.l1R va
  let vB := Matrix.mulVec (rhoR W w : Matrix (Fin 2) (Fin 2) ℝ) (boundaryVec W.l1R vb)
  Real.log (|symplecticPair uA uB * symplecticPair vA vB|)

/-- Length of the closed bulk geodesic in the free homotopy (conjugacy) class of `z ∈ F₂`, given by
`arcosh (|Tr ρ_L(z)| / 2) + arcosh (|Tr ρ_R(z)| / 2)` (`arXiv:1412.0687`, Eq. (15);
`arXiv:2407.07165`, Eq. (60)). Taking `|Tr|` accounts for the `PSL(2, ℝ) = SL(2, ℝ) / {±I}` lift. -/
noncomputable def closedGeodesicLength (W : ThreeBoundaryWormhole) (z : FreeGroup (Fin 2)) : ℝ :=
  Real.arcosh (|Matrix.trace (rhoL W z : Matrix (Fin 2) (Fin 2) ℝ)| / 2) +
    Real.arcosh (|Matrix.trace (rhoR W z : Matrix (Fin 2) (Fin 2) ℝ)| / 2)

/-- An admissible homologous bulk geodesic configuration for a single connected interval on
Boundary 1 consists of a boundary-anchored open geodesic in homotopy class `openWord ∈ F₂`
augmented by a finite collection `closedLoops` of closed bulk geodesics whose net abelianized
homology in `H₁(M; ℤ) ≅ ℤ × ℤ` cancels `homologyClass openWord` (`arXiv:1412.0687`, Sec. 2.4;
`arXiv:2407.07165`, App. A). -/
structure IntervalCandidate where
  openWord : FreeGroup (Fin 2)
  closedLoops : List (FreeGroup (Fin 2))
  homologous : homologyClass openWord + (closedLoops.map homologyClass).sum = (0, 0)

/-- Total regulated length/entropy contribution of an `IntervalCandidate` on `[(ua, va), (ub, vb)]`. -/
noncomputable def intervalCandidateArea (W : ThreeBoundaryWormhole)
    (ua ub va vb : ℝ) (c : IntervalCandidate) : ℝ :=
  openGeodesicLength W ua ub va vb c.openWord +
    (c.closedLoops.map (closedGeodesicLength W)).sum

/-- An admissible homologous bulk geodesic configuration for the full first asymptotic boundary
circle `ABCDE` (which has no boundary endpoints and carries homology class `(1, 0)` in `H₁(M; ℤ)`)
is a finite collection of closed bulk geodesics with total homology `(1, 0)`. -/
structure BoundaryCircleCandidate where
  closedLoops : List (FreeGroup (Fin 2))
  homologous : (closedLoops.map homologyClass).sum = (1, 0)

/-- Total length/entropy contribution of a `BoundaryCircleCandidate` homologous to `ABCDE`. -/
noncomputable def circleCandidateArea (W : ThreeBoundaryWormhole)
    (c : BoundaryCircleCandidate) : ℝ :=
  (c.closedLoops.map (closedGeodesicLength W)).sum

/-- Five disjoint contiguous spatial intervals `A, B, C, D, E` partitioning a spacelike Cauchy
slice of the Boundary 1 cylinder `S¹ × ℝ` (`ds² = -dt² + dφ² = -du dv`), specified by the null
coordinates `uᵢ = φᵢ + tᵢ` and `vᵢ = φᵢ - tᵢ` (`i ∈ Fin 5`) of the five entangling points lifted to a
single `2π` period. Strict monotonicity of both `u` and `v` within `(u₀, u₀ + 2π)` and `(v₀, v₀ + 2π)`
is equivalent to every consecutive interval having `Δφᵢ > |Δtᵢ|` and closing around `S¹` with
`∑ Δφᵢ = 2π`, `∑ Δtᵢ = 0`. -/
structure FiveRegionCauchySlice where
  u : Fin 5 → ℝ
  v : Fin 5 → ℝ
  hu01 : u 0 < u 1
  hu12 : u 1 < u 2
  hu23 : u 2 < u 3
  hu34 : u 3 < u 4
  hu40 : u 4 < u 0 + 2 * Real.pi
  hv01 : v 0 < v 1
  hv12 : v 1 < v 2
  hv23 : v 2 < v 3
  hv34 : v 3 < v 4
  hv40 : v 4 < v 0 + 2 * Real.pi

/-- Periodic unwrapping `n ↦ u (n mod 5) + 2π * ⌊n / 5⌋` of the left-moving null coordinates around `S¹`. -/
noncomputable def unwrappedU (P : FiveRegionCauchySlice) (n : ℕ) : ℝ :=
  P.u ⟨n % 5, Nat.mod_lt n (by decide)⟩ + (n / 5 : ℕ) * (2 * Real.pi)

/-- Periodic unwrapping `n ↦ v (n mod 5) + 2π * ⌊n / 5⌋` of the right-moving null coordinates around `S¹`. -/
noncomputable def unwrappedV (P : FiveRegionCauchySlice) (n : ℕ) : ℝ :=
  P.v ⟨n % 5, Nat.mod_lt n (by decide)⟩ + (n / 5 : ℕ) * (2 * Real.pi)

/-- Regulated area of an HRT candidate for the `i`-th consecutive pair (`AB, BC, CD, DE, EA`). -/
noncomputable def consecutivePairArea (W : ThreeBoundaryWormhole)
    (P : FiveRegionCauchySlice) (i : Fin 5) (c : IntervalCandidate) : ℝ :=
  intervalCandidateArea W
    (unwrappedU P i.val) (unwrappedU P (i.val + 2))
    (unwrappedV P i.val) (unwrappedV P (i.val + 2)) c

/-- Regulated area of an HRT candidate for the `i`-th consecutive triple (`ABC, BCD, CDE, DEA, EAB`). -/
noncomputable def consecutiveTripleArea (W : ThreeBoundaryWormhole)
    (P : FiveRegionCauchySlice) (i : Fin 5) (c : IntervalCandidate) : ℝ :=
  intervalCandidateArea W
    (unwrappedU P i.val) (unwrappedU P (i.val + 3))
    (unwrappedV P i.val) (unwrappedV P (i.val + 3)) c

/-!
## Proof of `five_region_cyclic_hrt_three_boundary_wormhole`
-/

namespace PC38Proof

/-! ### Section 1: Chiral setup, generators, homology, and symplectic identities -/

def g1 : FreeGroup (Fin 2) := FreeGroup.of 0
def g2 : FreeGroup (Fin 2) := FreeGroup.of 1
def g3 : FreeGroup (Fin 2) := g1 * g2⁻¹

noncomputable def chiralRho (l1 l2 l3 : ℝ) :
    FreeGroup (Fin 2) →* Matrix.SpecialLinearGroup (Fin 2) ℝ :=
  FreeGroup.lift (Fin.cases (wormholeGen1 l1) (fun _ => wormholeGen2 l1 l2 l3))

lemma rhoL_eq_chiralRho (W : ThreeBoundaryWormhole) :
    rhoL W = chiralRho W.l1L W.l2L W.l3L := rfl

lemma rhoR_eq_chiralRho (W : ThreeBoundaryWormhole) :
    rhoR W = chiralRho W.l1R W.l2R W.l3R := rfl

lemma chiralRho_g1 (l1 l2 l3 : ℝ) : chiralRho l1 l2 l3 g1 = wormholeGen1 l1 := by
  simp [chiralRho, g1]

lemma chiralRho_g2 (l1 l2 l3 : ℝ) : chiralRho l1 l2 l3 g2 = wormholeGen2 l1 l2 l3 := by
  simp [chiralRho, g2]; rfl

lemma homologyClass_one : homologyClass 1 = (0, 0) := by
  simp [homologyClass]; rfl

lemma homologyClass_mul (x y : FreeGroup (Fin 2)) :
    homologyClass (x * y) = homologyClass x + homologyClass y := by
  simp [homologyClass]

lemma homologyClass_inv (x : FreeGroup (Fin 2)) :
    homologyClass x⁻¹ = -homologyClass x := by
  simp [homologyClass]

lemma homologyClass_zpow (x : FreeGroup (Fin 2)) (n : ℤ) :
    homologyClass (x ^ n) = n • homologyClass x := by
  simp [homologyClass]

lemma homologyClass_g1 : homologyClass g1 = (1, 0) := by
  simp [homologyClass, g1]

lemma homologyClass_g2 : homologyClass g2 = (0, 1) := by
  simp [homologyClass, g2]; rfl

lemma homologyClass_g3 : homologyClass g3 = (1, -1) := by
  simp [g3, homologyClass_mul, homologyClass_inv, homologyClass_g1, homologyClass_g2]

lemma boostAlpha_arg_gt_one {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    1 < (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / (Real.sinh l1 * Real.sinh l2) := by
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
  have hden : 0 < Real.sinh l1 * Real.sinh l2 := mul_pos hs1 hs2
  rw [one_lt_div hden]
  have hc3 : 1 < Real.cosh l3 := Real.one_lt_cosh.mpr (ne_of_gt h3)
  have hsub : Real.cosh (l1 - l2) = Real.cosh l1 * Real.cosh l2 - Real.sinh l1 * Real.sinh l2 :=
    Real.cosh_sub l1 l2
  have h1c : 1 ≤ Real.cosh (l1 - l2) := Real.one_le_cosh _
  linarith

lemma boostAlpha_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < boostAlpha l1 l2 l3 :=
  Real.arcosh_pos (boostAlpha_arg_gt_one h1 h2 h3)

lemma cosh_boostAlpha {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    Real.cosh (boostAlpha l1 l2 l3) =
      (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / (Real.sinh l1 * Real.sinh l2) :=
  Real.cosh_arcosh (le_of_lt (boostAlpha_arg_gt_one h1 h2 h3))

lemma sinh_boostAlpha_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < Real.sinh (boostAlpha l1 l2 l3) :=
  Real.sinh_pos_iff.mpr (boostAlpha_pos h1 h2 h3)

lemma sinh_mul_cosh_boostAlpha {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    Real.sinh l2 * Real.cosh (boostAlpha l1 l2 l3) =
      (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / Real.sinh l1 := by
  rw [cosh_boostAlpha h1 h2 h3]
  have hs2 : Real.sinh l2 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h2)
  field_simp [hs2]

lemma sinh_mul_sinh_boostAlpha_sq {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3)) ^ 2 =
      (Real.cosh l3 ^ 2 + 2 * Real.cosh l1 * Real.cosh l2 * Real.cosh l3 +
        Real.cosh l1 ^ 2 + Real.cosh l2 ^ 2 - 1) / Real.sinh l1 ^ 2 := by
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have h1sq : Real.sinh l1 ^ 2 = Real.cosh l1 ^ 2 - 1 := Real.sinh_sq l1
  have h2sq : Real.sinh l2 ^ 2 = Real.cosh l2 ^ 2 - 1 := Real.sinh_sq l2
  have ha : Real.sinh (boostAlpha l1 l2 l3) ^ 2 = Real.cosh (boostAlpha l1 l2 l3) ^ 2 - 1 :=
    Real.sinh_sq _
  have hsc : Real.sinh l2 * Real.cosh (boostAlpha l1 l2 l3) =
      (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / Real.sinh l1 :=
    sinh_mul_cosh_boostAlpha h1 h2 h3
  calc
    (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3)) ^ 2
      = (Real.sinh l2 * Real.cosh (boostAlpha l1 l2 l3)) ^ 2 - Real.sinh l2 ^ 2 := by
          rw [mul_pow, ha]; ring
    _ = ((Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / Real.sinh l1) ^ 2 -
          Real.sinh l2 ^ 2 := by rw [hsc]
    _ = ((Real.cosh l3 + Real.cosh l1 * Real.cosh l2) ^ 2 -
          Real.sinh l1 ^ 2 * Real.sinh l2 ^ 2) / Real.sinh l1 ^ 2 := by
          field_simp [hs1]
    _ = (Real.cosh l3 ^ 2 + 2 * Real.cosh l1 * Real.cosh l2 * Real.cosh l3 +
          Real.cosh l1 ^ 2 + Real.cosh l2 ^ 2 - 1) / Real.sinh l1 ^ 2 := by
          rw [h1sq, h2sq]; ring

lemma one_lt_sinh_mul_sinh_boostAlpha {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) := by
  have hpos : 0 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    mul_pos (Real.sinh_pos_iff.mpr h2) (sinh_boostAlpha_pos h1 h2 h3)
  have hsq : 1 < (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3)) ^ 2 := by
    rw [sinh_mul_sinh_boostAlpha_sq h1 h2 h3]
    have hs1sq : 0 < Real.sinh l1 ^ 2 := sq_pos_of_pos (Real.sinh_pos_iff.mpr h1)
    rw [one_lt_div hs1sq, Real.sinh_sq l1]
    have hc1 : 1 < Real.cosh l1 := Real.one_lt_cosh.mpr (ne_of_gt h1)
    have hc2 : 1 < Real.cosh l2 := Real.one_lt_cosh.mpr (ne_of_gt h2)
    have hc3 : 1 < Real.cosh l3 := Real.one_lt_cosh.mpr (ne_of_gt h3)
    have hprod : 0 < Real.cosh l1 * Real.cosh l2 * Real.cosh l3 := by positivity
    nlinarith
  nlinarith

lemma sl2_inv_val (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) :
    (M⁻¹ : Matrix.SpecialLinearGroup (Fin 2) ℝ).1 =
      !![M.1 1 1, -M.1 0 1; -M.1 1 0, M.1 0 0] := by
  have hinv := Matrix.SpecialLinearGroup.coe_inv M
  rw [hinv, Matrix.adjugate_fin_two]

lemma trace_sl2_inv (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) :
    Matrix.trace (M⁻¹ : Matrix.SpecialLinearGroup (Fin 2) ℝ).1 = Matrix.trace M.1 := by
  rw [sl2_inv_val]
  simp [Matrix.trace, Fin.sum_univ_two, add_comm]

lemma trace_chiralRho_g1 (l1 l2 l3 : ℝ) :
    Matrix.trace (chiralRho l1 l2 l3 g1 : Matrix (Fin 2) (Fin 2) ℝ) = 2 * Real.cosh l1 := by
  simp [chiralRho_g1, wormholeGen1, Matrix.trace, Fin.sum_univ_two]; ring

lemma trace_chiralRho_g2 (l1 l2 l3 : ℝ) :
    Matrix.trace (chiralRho l1 l2 l3 g2 : Matrix (Fin 2) (Fin 2) ℝ) = 2 * Real.cosh l2 := by
  simp [chiralRho_g2, wormholeGen2, Matrix.trace, Fin.sum_univ_two]; ring

lemma trace_chiralRho_g3 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    Matrix.trace (chiralRho l1 l2 l3 g3 : Matrix (Fin 2) (Fin 2) ℝ) = -(2 * Real.cosh l3) := by
  rw [g3, map_mul, map_inv]
  simp only [Matrix.SpecialLinearGroup.coe_mul, chiralRho_g1, chiralRho_g2]
  rw [sl2_inv_val]
  simp only [wormholeGen1, wormholeGen2, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply,
    Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one,
    Matrix.cons_val_fin_one]
  set α := boostAlpha l1 l2 l3
  have hsum : Real.exp α + Real.exp (-α) = 2 * Real.cosh α := by
    rw [Real.cosh_eq]; ring
  have hsc : Real.sinh l2 * Real.cosh α =
      (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / Real.sinh l1 :=
    sinh_mul_cosh_boostAlpha h1 h2 h3
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have hcalc : Real.cosh l1 * Real.cosh l2 + Real.sinh l1 * -(Real.exp (-α) * Real.sinh l2) +
      (Real.sinh l1 * -(Real.exp α * Real.sinh l2) + Real.cosh l1 * Real.cosh l2) =
      2 * Real.cosh l1 * Real.cosh l2 - Real.sinh l1 * (Real.exp α + Real.exp (-α)) * Real.sinh l2 := by
    ring
  rw [hcalc, hsum]
  have : Real.sinh l1 * (2 * Real.cosh α) * Real.sinh l2 =
      2 * Real.sinh l1 * (Real.sinh l2 * Real.cosh α) := by ring
  rw [this, hsc]
  field_simp [hs1]
  ring

lemma closedGeodesicLength_g1 (W : ThreeBoundaryWormhole) :
    closedGeodesicLength W g1 = W.l1L + W.l1R := by
  simp only [closedGeodesicLength, rhoL_eq_chiralRho, rhoR_eq_chiralRho, trace_chiralRho_g1]
  have hL : |2 * Real.cosh W.l1L| / 2 = Real.cosh W.l1L := by
    rw [abs_of_pos (by positivity)]; ring
  have hR : |2 * Real.cosh W.l1R| / 2 = Real.cosh W.l1R := by
    rw [abs_of_pos (by positivity)]; ring
  rw [hL, hR, Real.arcosh_cosh (le_of_lt W.hl1L), Real.arcosh_cosh (le_of_lt W.hl1R)]

lemma closedGeodesicLength_g2 (W : ThreeBoundaryWormhole) :
    closedGeodesicLength W g2 = W.l2L + W.l2R := by
  simp only [closedGeodesicLength, rhoL_eq_chiralRho, rhoR_eq_chiralRho, trace_chiralRho_g2]
  have hL : |2 * Real.cosh W.l2L| / 2 = Real.cosh W.l2L := by
    rw [abs_of_pos (by positivity)]; ring
  have hR : |2 * Real.cosh W.l2R| / 2 = Real.cosh W.l2R := by
    rw [abs_of_pos (by positivity)]; ring
  rw [hL, hR, Real.arcosh_cosh (le_of_lt W.hl2L), Real.arcosh_cosh (le_of_lt W.hl2R)]

lemma closedGeodesicLength_g3 (W : ThreeBoundaryWormhole) :
    closedGeodesicLength W g3 = W.l3L + W.l3R := by
  simp only [closedGeodesicLength, rhoL_eq_chiralRho, rhoR_eq_chiralRho,
    trace_chiralRho_g3 W.hl1L W.hl2L W.hl3L, trace_chiralRho_g3 W.hl1R W.hl2R W.hl3R]
  have hL : |-(2 * Real.cosh W.l3L)| / 2 = Real.cosh W.l3L := by
    rw [abs_neg, abs_of_pos (by positivity)]; ring
  have hR : |-(2 * Real.cosh W.l3R)| / 2 = Real.cosh W.l3R := by
    rw [abs_neg, abs_of_pos (by positivity)]; ring
  rw [hL, hR, Real.arcosh_cosh (le_of_lt W.hl3L), Real.arcosh_cosh (le_of_lt W.hl3R)]

lemma closedGeodesicLength_inv (W : ThreeBoundaryWormhole) (z : FreeGroup (Fin 2)) :
    closedGeodesicLength W z⁻¹ = closedGeodesicLength W z := by
  simp only [closedGeodesicLength, map_inv, trace_sl2_inv]

lemma symplecticPair_anticomm (x y : Fin 2 → ℝ) :
    symplecticPair x y = -symplecticPair y x := by
  simp [symplecticPair]; ring

lemma symplecticPair_mulVec (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) (x y : Fin 2 → ℝ) :
    symplecticPair (Matrix.mulVec M.1 x) (Matrix.mulVec M.1 y) = symplecticPair x y := by
  have hdet : M.1 0 0 * M.1 1 1 - M.1 0 1 * M.1 1 0 = 1 := by
    rw [← Matrix.det_fin_two]; exact M.2
  simp only [symplecticPair, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  calc
    (M.1 1 0 * x 0 + M.1 1 1 * x 1) * (M.1 0 0 * y 0 + M.1 0 1 * y 1) -
        (M.1 0 0 * x 0 + M.1 0 1 * x 1) * (M.1 1 0 * y 0 + M.1 1 1 * y 1)
      = (M.1 0 0 * M.1 1 1 - M.1 0 1 * M.1 1 0) * (x 1 * y 0 - x 0 * y 1) := by ring
    _ = x 1 * y 0 - x 0 * y 1 := by rw [hdet, one_mul]

lemma plucker_identity (a b c d : Fin 2 → ℝ) :
    symplecticPair a c * symplecticPair b d =
      symplecticPair a b * symplecticPair c d + symplecticPair a d * symplecticPair b c := by
  simp [symplecticPair]; ring

lemma boundaryVec_add_two_pi {l1 : ℝ} (u : ℝ) :
    boundaryVec l1 (u + 2 * Real.pi) =
      Matrix.mulVec (wormholeGen1 l1).1 (boundaryVec l1 u) := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  have harg : l1 * (u + 2 * Real.pi) / (2 * Real.pi) = l1 * u / (2 * Real.pi) + l1 := by
    field_simp [hpi]
  ext i
  fin_cases i
  · change (boundaryVec l1 (u + 2 * Real.pi)) 0 =
        (Matrix.mulVec (wormholeGen1 l1).1 (boundaryVec l1 u)) 0
    simp only [boundaryVec, wormholeGen1, Matrix.mulVec, dotProduct, Fin.sum_univ_two,
      Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one, harg, Real.sinh_add]
    ring
  · change (boundaryVec l1 (u + 2 * Real.pi)) 1 =
        (Matrix.mulVec (wormholeGen1 l1).1 (boundaryVec l1 u)) 1
    simp only [boundaryVec, wormholeGen1, Matrix.mulVec, dotProduct, Fin.sum_univ_two,
      Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one, harg, Real.cosh_add]
    ring

lemma boundaryVec_add_zpow_two_pi {l1 : ℝ} (u : ℝ) (k : ℤ) :
    boundaryVec l1 (u + (k : ℝ) * (2 * Real.pi)) =
      Matrix.mulVec ((wormholeGen1 l1) ^ k).1 (boundaryVec l1 u) := by
  induction k using Int.induction_on with
  | zero =>
    simp [Matrix.one_mulVec]
  | succ n ih =>
    have h1 : u + (((n : ℤ) + 1 : ℤ) : ℝ) * (2 * Real.pi) =
        (u + ((n : ℤ) : ℝ) * (2 * Real.pi)) + 2 * Real.pi := by
      rw [Int.cast_add, Int.cast_one]; ring
    have hpow : wormholeGen1 l1 * (wormholeGen1 l1) ^ (n : ℤ) =
        (wormholeGen1 l1) ^ ((n : ℤ) + 1) := by
      rw [← zpow_one_add, add_comm]
    rw [h1, boundaryVec_add_two_pi, ih, Matrix.mulVec_mulVec,
      ← Matrix.SpecialLinearGroup.coe_mul, hpow]
  | pred n ih =>
    have h1 : (u + ((-(n : ℤ) - 1 : ℤ) : ℝ) * (2 * Real.pi)) + 2 * Real.pi =
        u + ((-(n : ℤ) : ℤ) : ℝ) * (2 * Real.pi) := by
      rw [Int.cast_sub, Int.cast_one]; ring
    have h2 := boundaryVec_add_two_pi (l1 := l1) (u + ((-(n : ℤ) - 1 : ℤ) : ℝ) * (2 * Real.pi))
    rw [h1, ih] at h2
    have h3 : Matrix.mulVec ((wormholeGen1 l1)⁻¹).1
        (Matrix.mulVec (wormholeGen1 l1).1
          (boundaryVec l1 (u + ((-(n : ℤ) - 1 : ℤ) : ℝ) * (2 * Real.pi)))) =
        Matrix.mulVec ((wormholeGen1 l1)⁻¹).1
          (Matrix.mulVec ((wormholeGen1 l1) ^ (-(n : ℤ))).1 (boundaryVec l1 u)) :=
      congrArg (Matrix.mulVec ((wormholeGen1 l1)⁻¹).1) h2.symm
    rw [Matrix.mulVec_mulVec, ← Matrix.SpecialLinearGroup.coe_mul, inv_mul_cancel,
      Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec,
      Matrix.mulVec_mulVec, ← Matrix.SpecialLinearGroup.coe_mul] at h3
    have hpow : (wormholeGen1 l1)⁻¹ * (wormholeGen1 l1) ^ (-(n : ℤ)) =
        (wormholeGen1 l1) ^ (-(n : ℤ) - 1) := by
      rw [← zpow_neg_one, ← zpow_add, add_comm, ← sub_eq_add_neg]
    rw [hpow] at h3
    exact h3

/-! ### Section 2: Closed geodesic lower bound via the 3-seam reflection representation -/

/-- Edge lengths between the three seams `0 ↔ S₂₃`, `1 ↔ S₁₃`, `2 ↔ S₁₂` of the pair of pants:
`{1,2} ↦ l1`, `{0,2} ↦ l2`, `{0,1} ↦ l3`. -/
def edgeLen (l1 l2 l3 : ℝ) : Fin 3 → Fin 3 → ℝ
  | 0, 0 => 0
  | 0, 1 => l3
  | 0, 2 => l2
  | 1, 0 => l3
  | 1, 1 => 0
  | 1, 2 => l1
  | 2, 0 => l2
  | 2, 1 => l1
  | 2, 2 => 0

lemma edgeLen_symm (l1 l2 l3 : ℝ) (x y : Fin 3) :
    edgeLen l1 l2 l3 x y = edgeLen l1 l2 l3 y x := by
  fin_cases x <;> fin_cases y <;> rfl

lemma edgeLen_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {x y : Fin 3} (hxy : x ≠ y) : 0 < edgeLen l1 l2 l3 x y := by
  fin_cases x <;> fin_cases y <;> simp_all [edgeLen]

/-- 3×3 reflection matrices in the seam basis `(E₀, E₁, E₂)` of `𝔰𝔩₂(ℝ)`. -/
noncomputable def reflMat (l1 l2 l3 : ℝ) : Fin 3 → Matrix (Fin 3) (Fin 3) ℝ
  | 0 => !![-1, 2 * Real.cosh l3, 2 * Real.cosh l2; 0, 1, 0; 0, 0, 1]
  | 1 => !![1, 0, 0; 2 * Real.cosh l3, -1, 2 * Real.cosh l1; 0, 0, 1]
  | 2 => !![1, 0, 0; 0, 1, 0; 2 * Real.cosh l2, 2 * Real.cosh l1, -1]

lemma reflMat_sq (l1 l2 l3 : ℝ) (x : Fin 3) :
    reflMat l1 l2 l3 x * reflMat l1 l2 l3 x = 1 := by
  fin_cases x <;>
  · ext i j
    fin_cases i <;> fin_cases j <;>
    simp [reflMat, Matrix.mul_apply, Fin.sum_univ_three]

/-- Explicit basis `(E₀, E₁, E₂)` of `𝔰𝔩₂(ℝ)` given by the three seam reflections. -/
noncomputable def seamBasis (l1 l2 l3 : ℝ) : Fin 3 → Matrix (Fin 2) (Fin 2) ℝ
  | 0 => !![Real.cosh l2, -Real.exp (boostAlpha l1 l2 l3) * Real.sinh l2;
            Real.exp (-boostAlpha l1 l2 l3) * Real.sinh l2, -Real.cosh l2]
  | 1 => !![Real.cosh l1, -Real.sinh l1; Real.sinh l1, -Real.cosh l1]
  | 2 => !![-1, 0; 0, 1]

noncomputable def evalSeamBasis (l1 l2 l3 : ℝ) (v : Fin 3 → ℝ) : Matrix (Fin 2) (Fin 2) ℝ :=
  ∑ k : Fin 3, v k • seamBasis l1 l2 l3 k

lemma seamBasis_sq (l1 l2 l3 : ℝ) (x : Fin 3) :
    seamBasis l1 l2 l3 x * seamBasis l1 l2 l3 x = 1 := by
  fin_cases x
  · ext i j
    have hexp : Real.exp (boostAlpha l1 l2 l3) * Real.exp (-boostAlpha l1 l2 l3) = 1 := by
      rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
    have hcs : Real.cosh l2 ^ 2 - Real.sinh l2 ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq l2
    fin_cases i <;> fin_cases j <;>
      simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two] <;>
      nlinarith [hexp, hcs]
  · ext i j
    have hcs : Real.cosh l1 ^ 2 - Real.sinh l1 ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq l1
    fin_cases i <;> fin_cases j <;>
      simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two] <;>
      nlinarith [hcs]
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two]

lemma neg_mul_mul_of_trace_zero (A B : Matrix (Fin 2) (Fin 2) ℝ)
    (hA : A.trace = 0) (hB : B.trace = 0) (hAsq : A * A = 1) :
    -(A * B * A) = B - (A * B).trace • A := by
  have htrA : A 0 0 + A 1 1 = 0 := by simpa [Matrix.trace, Fin.sum_univ_two] using hA
  have htrB : B 0 0 + B 1 1 = 0 := by simpa [Matrix.trace, Fin.sum_univ_two] using hB
  have hdetA : A 0 0 * A 0 0 + A 0 1 * A 1 0 = 1 := by
    have := congrFun (congrFun hAsq 0) 0
    simpa [Matrix.mul_apply, Fin.sum_univ_two] using this
  have hA11 : A 1 1 = -A 0 0 := by linarith
  have hB11 : B 1 1 = -B 0 0 := by linarith
  ext i j
  match i, j with
  | 0, 0 =>
    simp only [Matrix.neg_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, hA11, hB11]
    linear_combination B 0 0 * hdetA
  | 0, 1 =>
    simp only [Matrix.neg_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, hA11, hB11]
    linear_combination B 0 1 * hdetA
  | 1, 0 =>
    simp only [Matrix.neg_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, hA11, hB11]
    linear_combination B 1 0 * hdetA
  | 1, 1 =>
    simp only [Matrix.neg_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, hA11, hB11]
    linear_combination -B 0 0 * hdetA

lemma seamBasis_trace_zero (l1 l2 l3 : ℝ) (x : Fin 3) :
    (seamBasis l1 l2 l3 x).trace = 0 := by
  fin_cases x <;> simp [seamBasis, Matrix.trace, Fin.sum_univ_two]

lemma seamBasis_mul_trace {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (x y : Fin 3) :
    (seamBasis l1 l2 l3 x * seamBasis l1 l2 l3 y).trace =
      if x = y then 2 else -(2 * Real.cosh (edgeLen l1 l2 l3 x y)) := by
  set α := boostAlpha l1 l2 l3
  have hexp : Real.exp α * Real.exp (-α) = 1 := by
    rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  have hsum : Real.exp α + Real.exp (-α) = 2 * Real.cosh α := by
    rw [Real.cosh_eq]; ring
  have hsc : Real.sinh l2 * Real.cosh α =
      (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) / Real.sinh l1 :=
    sinh_mul_cosh_boostAlpha h1 h2 h3
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have hrel : Real.sinh l1 * Real.sinh l2 * (Real.exp α + Real.exp (-α)) =
      2 * (Real.cosh l3 + Real.cosh l1 * Real.cosh l2) := by
    rw [hsum]
    have : Real.sinh l1 * Real.sinh l2 * (2 * Real.cosh α) =
        2 * Real.sinh l1 * (Real.sinh l2 * Real.cosh α) := by ring
    rw [this, hsc]
    field_simp [hs1]
  have hcs1 : Real.cosh l1 ^ 2 - Real.sinh l1 ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq l1
  have hcs2 : Real.cosh l2 ^ 2 - Real.sinh l2 ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq l2
  fin_cases x <;> fin_cases y <;>
  · simp [seamBasis, edgeLen, Matrix.trace, Fin.sum_univ_two]
    nlinarith [hexp, hrel, hcs1, hcs2]

lemma seamBasis_refl_conj {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (x y : Fin 3) :
    -(seamBasis l1 l2 l3 x * seamBasis l1 l2 l3 y * seamBasis l1 l2 l3 x) =
      evalSeamBasis l1 l2 l3 (Matrix.mulVec (reflMat l1 l2 l3 x) (Pi.single y 1)) := by
  rw [neg_mul_mul_of_trace_zero _ _ (seamBasis_trace_zero l1 l2 l3 x)
    (seamBasis_trace_zero l1 l2 l3 y) (seamBasis_sq l1 l2 l3 x)]
  rw [seamBasis_mul_trace h1 h2 h3 x y]
  fin_cases x <;> fin_cases y <;>
  · simp [evalSeamBasis, reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three,
      sub_eq_add_neg, add_comm, two_smul, neg_smul]

lemma evalSeamBasis_reflMat {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (x : Fin 3) (v : Fin 3 → ℝ) :
    -(seamBasis l1 l2 l3 x * evalSeamBasis l1 l2 l3 v * seamBasis l1 l2 l3 x) =
      evalSeamBasis l1 l2 l3 (Matrix.mulVec (reflMat l1 l2 l3 x) v) := by
  have hv : v = ∑ y : Fin 3, v y • Pi.single y (1 : ℝ) := by
    ext k; simp [Finset.sum_apply, Pi.single_apply]
  conv_lhs => rw [evalSeamBasis]
  simp only [Matrix.mul_sum, Matrix.sum_mul, Matrix.mul_smul, Matrix.smul_mul, ← Finset.sum_neg_distrib]
  have hterm : ∀ y : Fin 3,
      -(v y • (seamBasis l1 l2 l3 x * seamBasis l1 l2 l3 y * seamBasis l1 l2 l3 x)) =
        v y • evalSeamBasis l1 l2 l3 (Matrix.mulVec (reflMat l1 l2 l3 x) (Pi.single y 1)) := by
    intro y
    rw [← smul_neg, seamBasis_refl_conj h1 h2 h3 x y]
  simp_rw [hterm]
  conv_rhs => rw [hv, Matrix.mulVec_sum]
  simp only [Matrix.mulVec_smul]
  simp only [evalSeamBasis, Finset.smul_sum, smul_smul, Finset.sum_apply, Pi.smul_apply]
  rw [Finset.sum_comm]
  congr 1; ext k
  rw [Finset.sum_smul]
  simp only [smul_eq_mul]

lemma wormholeGen1_eq_neg_seamBasis (l1 l2 l3 : ℝ) :
    (wormholeGen1 l1).1 = -(seamBasis l1 l2 l3 1 * seamBasis l1 l2 l3 2) := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [wormholeGen1, seamBasis]

lemma wormholeGen2_eq_neg_seamBasis (l1 l2 l3 : ℝ) :
    (wormholeGen2 l1 l2 l3).1 = -(seamBasis l1 l2 l3 0 * seamBasis l1 l2 l3 2) := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [wormholeGen2, seamBasis]

lemma wormholeGen1_inv_eq_neg_seamBasis (l1 l2 l3 : ℝ) :
    ((wormholeGen1 l1)⁻¹ : Matrix.SpecialLinearGroup (Fin 2) ℝ).1 =
      -(seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 1) := by
  rw [sl2_inv_val]
  ext i j
  fin_cases i <;> fin_cases j <;> simp [wormholeGen1, seamBasis]

lemma wormholeGen2_inv_eq_neg_seamBasis (l1 l2 l3 : ℝ) :
    ((wormholeGen2 l1 l2 l3)⁻¹ : Matrix.SpecialLinearGroup (Fin 2) ℝ).1 =
      -(seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 0) := by
  rw [sl2_inv_val]
  ext i j
  fin_cases i <;> fin_cases j <;> simp [wormholeGen2, seamBasis]

/-- Evaluation of a list of reflection letters as a product of 3×3 reflection matrices. -/
noncomputable def evalRefl (l1 l2 l3 : ℝ) : List (Fin 3) → Matrix (Fin 3) (Fin 3) ℝ
  | [] => 1
  | x :: xs => reflMat l1 l2 l3 x * evalRefl l1 l2 l3 xs

lemma evalRefl_append (l1 l2 l3 : ℝ) (L₁ L₂ : List (Fin 3)) :
    evalRefl l1 l2 l3 (L₁ ++ L₂) = evalRefl l1 l2 l3 L₁ * evalRefl l1 l2 l3 L₂ := by
  induction L₁ with
  | nil => simp [evalRefl]
  | cons x xs ih => simp [evalRefl, ih, Matrix.mul_assoc]

/-- Converting a generator-sign pair `(Fin 2 × Bool)` into two seam reflections. -/
def reflStep : Fin 2 × Bool → List (Fin 3)
  | (0, true) => [1, 2]
  | (0, false) => [2, 1]
  | (1, true) => [0, 2]
  | (1, false) => [2, 0]

def toReflWord (z : FreeGroup (Fin 2)) : List (Fin 3) :=
  z.toWord.flatMap reflStep

lemma evalSeamBasis_chiralRho_step {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (a : Fin 2 × Bool) (v : Fin 3 → ℝ) :
    let g := chiralRho l1 l2 l3 (FreeGroup.mk [a])
    g.1 * evalSeamBasis l1 l2 l3 v * (g⁻¹).1 =
      evalSeamBasis l1 l2 l3 (Matrix.mulVec (evalRefl l1 l2 l3 (reflStep a)) v) := by
  rcases a with ⟨i, b⟩
  match i, b with
  | 0, false =>
    have hg : chiralRho l1 l2 l3 (FreeGroup.mk [(0, false)]) = (wormholeGen1 l1)⁻¹ := by
      have : FreeGroup.mk [(0, false)] = g1⁻¹ := rfl
      rw [this, map_inv, chiralRho_g1]
    dsimp only
    rw [hg, inv_inv, wormholeGen1_inv_eq_neg_seamBasis l1 l2 l3, wormholeGen1_eq_neg_seamBasis l1 l2 l3]
    simp only [reflStep, evalRefl, mul_one, Matrix.neg_mul, Matrix.mul_neg, neg_neg]
    calc
      seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 1 * evalSeamBasis l1 l2 l3 v *
          (seamBasis l1 l2 l3 1 * seamBasis l1 l2 l3 2)
        = -(seamBasis l1 l2 l3 2 *
            (-(seamBasis l1 l2 l3 1 * evalSeamBasis l1 l2 l3 v * seamBasis l1 l2 l3 1)) *
            seamBasis l1 l2 l3 2) := by simp [Matrix.mul_assoc]
      _ = evalSeamBasis l1 l2 l3
            (Matrix.mulVec (reflMat l1 l2 l3 2 * reflMat l1 l2 l3 1) v) := by
          rw [evalSeamBasis_reflMat h1 h2 h3 1, evalSeamBasis_reflMat h1 h2 h3 2,
            Matrix.mulVec_mulVec]
  | 0, true =>
    have hg : chiralRho l1 l2 l3 (FreeGroup.mk [(0, true)]) = wormholeGen1 l1 := by
      have : FreeGroup.mk [(0, true)] = g1 := rfl
      rw [this, chiralRho_g1]
    dsimp only
    rw [hg, wormholeGen1_eq_neg_seamBasis l1 l2 l3, wormholeGen1_inv_eq_neg_seamBasis l1 l2 l3]
    simp only [reflStep, evalRefl, mul_one, Matrix.neg_mul, Matrix.mul_neg, neg_neg]
    calc
      seamBasis l1 l2 l3 1 * seamBasis l1 l2 l3 2 * evalSeamBasis l1 l2 l3 v *
          (seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 1)
        = -(seamBasis l1 l2 l3 1 *
            (-(seamBasis l1 l2 l3 2 * evalSeamBasis l1 l2 l3 v * seamBasis l1 l2 l3 2)) *
            seamBasis l1 l2 l3 1) := by simp [Matrix.mul_assoc]
      _ = evalSeamBasis l1 l2 l3
            (Matrix.mulVec (reflMat l1 l2 l3 1 * reflMat l1 l2 l3 2) v) := by
          rw [evalSeamBasis_reflMat h1 h2 h3 2, evalSeamBasis_reflMat h1 h2 h3 1,
            Matrix.mulVec_mulVec]
  | 1, false =>
    have hg : chiralRho l1 l2 l3 (FreeGroup.mk [(1, false)]) = (wormholeGen2 l1 l2 l3)⁻¹ := by
      have : FreeGroup.mk [(1, false)] = g2⁻¹ := rfl
      rw [this, map_inv, chiralRho_g2]
    dsimp only
    rw [hg, inv_inv, wormholeGen2_inv_eq_neg_seamBasis l1 l2 l3, wormholeGen2_eq_neg_seamBasis l1 l2 l3]
    simp only [reflStep, evalRefl, mul_one, Matrix.neg_mul, Matrix.mul_neg, neg_neg]
    calc
      seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 0 * evalSeamBasis l1 l2 l3 v *
          (seamBasis l1 l2 l3 0 * seamBasis l1 l2 l3 2)
        = -(seamBasis l1 l2 l3 2 *
            (-(seamBasis l1 l2 l3 0 * evalSeamBasis l1 l2 l3 v * seamBasis l1 l2 l3 0)) *
            seamBasis l1 l2 l3 2) := by simp [Matrix.mul_assoc]
      _ = evalSeamBasis l1 l2 l3
            (Matrix.mulVec (reflMat l1 l2 l3 2 * reflMat l1 l2 l3 0) v) := by
          rw [evalSeamBasis_reflMat h1 h2 h3 0, evalSeamBasis_reflMat h1 h2 h3 2,
            Matrix.mulVec_mulVec]
  | 1, true =>
    have hg : chiralRho l1 l2 l3 (FreeGroup.mk [(1, true)]) = wormholeGen2 l1 l2 l3 := by
      have : FreeGroup.mk [(1, true)] = g2 := rfl
      rw [this, chiralRho_g2]
    dsimp only
    rw [hg, wormholeGen2_eq_neg_seamBasis l1 l2 l3, wormholeGen2_inv_eq_neg_seamBasis l1 l2 l3]
    simp only [reflStep, evalRefl, mul_one, Matrix.neg_mul, Matrix.mul_neg, neg_neg]
    calc
      seamBasis l1 l2 l3 0 * seamBasis l1 l2 l3 2 * evalSeamBasis l1 l2 l3 v *
          (seamBasis l1 l2 l3 2 * seamBasis l1 l2 l3 0)
        = -(seamBasis l1 l2 l3 0 *
            (-(seamBasis l1 l2 l3 2 * evalSeamBasis l1 l2 l3 v * seamBasis l1 l2 l3 2)) *
            seamBasis l1 l2 l3 0) := by simp [Matrix.mul_assoc]
      _ = evalSeamBasis l1 l2 l3
            (Matrix.mulVec (reflMat l1 l2 l3 0 * reflMat l1 l2 l3 2) v) := by
          rw [evalSeamBasis_reflMat h1 h2 h3 2, evalSeamBasis_reflMat h1 h2 h3 0,
            Matrix.mulVec_mulVec]

lemma evalSeamBasis_chiralRho_word {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (L : List (Fin 2 × Bool)) (v : Fin 3 → ℝ) :
    let g := chiralRho l1 l2 l3 (FreeGroup.mk L)
    g.1 * evalSeamBasis l1 l2 l3 v * (g⁻¹).1 =
      evalSeamBasis l1 l2 l3 (Matrix.mulVec (evalRefl l1 l2 l3 (L.flatMap reflStep)) v) := by
  induction L generalizing v with
  | nil =>
    have : FreeGroup.mk ([] : List (Fin 2 × Bool)) = 1 := rfl
    simp [this, evalRefl, Matrix.one_mulVec]
  | cons a L ih =>
    have hcons : FreeGroup.mk (a :: L) = FreeGroup.mk [a] * FreeGroup.mk L :=
      (FreeGroup.mul_mk (L₁ := [a]) (L₂ := L)).symm
    dsimp only
    rw [hcons, map_mul, mul_inv_rev, Matrix.SpecialLinearGroup.coe_mul,
      Matrix.SpecialLinearGroup.coe_mul]
    rw [List.flatMap_cons, evalRefl_append, ← Matrix.mulVec_mulVec]
    have h1' := ih v
    dsimp only at h1'
    have h2' := evalSeamBasis_chiralRho_step h1 h2 h3 a
      (Matrix.mulVec (evalRefl l1 l2 l3 (L.flatMap reflStep)) v)
    dsimp only at h2'
    calc
      (chiralRho l1 l2 l3 (FreeGroup.mk [a])).1 * (chiralRho l1 l2 l3 (FreeGroup.mk L)).1 *
          evalSeamBasis l1 l2 l3 v *
          ((chiralRho l1 l2 l3 (FreeGroup.mk L))⁻¹.1 * (chiralRho l1 l2 l3 (FreeGroup.mk [a]))⁻¹.1)
        = (chiralRho l1 l2 l3 (FreeGroup.mk [a])).1 *
            ((chiralRho l1 l2 l3 (FreeGroup.mk L)).1 * evalSeamBasis l1 l2 l3 v *
              (chiralRho l1 l2 l3 (FreeGroup.mk L))⁻¹.1) *
            (chiralRho l1 l2 l3 (FreeGroup.mk [a]))⁻¹.1 := by simp [Matrix.mul_assoc]
      _ = (chiralRho l1 l2 l3 (FreeGroup.mk [a])).1 *
            evalSeamBasis l1 l2 l3 (Matrix.mulVec (evalRefl l1 l2 l3 (L.flatMap reflStep)) v) *
            (chiralRho l1 l2 l3 (FreeGroup.mk [a]))⁻¹.1 := by rw [h1']
      _ = _ := h2'

lemma evalSeamBasis_chiralRho {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (z : FreeGroup (Fin 2)) (v : Fin 3 → ℝ) :
    (chiralRho l1 l2 l3 z).1 * evalSeamBasis l1 l2 l3 v * ((chiralRho l1 l2 l3 z)⁻¹).1 =
      evalSeamBasis l1 l2 l3 (Matrix.mulVec (evalRefl l1 l2 l3 (toReflWord z)) v) := by
  have h := evalSeamBasis_chiralRho_word h1 h2 h3 z.toWord v
  dsimp only at h
  rwa [FreeGroup.mk_toWord] at h

/-- Explicit coordinate bound recovering `|v k|` from the entries of `evalSeamBasis v`. -/
lemma seamBasis_coord_bound {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    ∃ C > 0, ∀ (v : Fin 3 → ℝ) (k : Fin 3),
      let X := evalSeamBasis l1 l2 l3 v
      |v k| ≤ C * (|X 0 0| + |X 0 1| + |X 1 0| + |X 1 1|) := by
  set α := boostAlpha l1 l2 l3
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
  have hsa : 0 < Real.sinh α := sinh_boostAlpha_pos h1 h2 h3
  have hden0 : 0 < 2 * Real.sinh α * Real.sinh l2 := by positivity
  set c0 := (2 * Real.sinh α * Real.sinh l2)⁻¹
  set c1 := (Real.sinh l1)⁻¹ * (1 + Real.exp (-α) * Real.sinh l2 * c0)
  set c2 := 1 + Real.cosh l2 * c0 + Real.cosh l1 * c1
  refine ⟨max c0 (max c1 c2), by positivity, ?_⟩
  intro v k
  set X := evalSeamBasis l1 l2 l3 v
  set S := |X 0 0| + |X 0 1| + |X 1 0| + |X 1 1|
  have hS : 0 ≤ S := by positivity
  have hX00 : X 0 0 = v 0 * Real.cosh l2 + v 1 * Real.cosh l1 - v 2 := by
    simp [X, evalSeamBasis, seamBasis, Fin.sum_univ_three]; ring
  have hX01 : X 0 1 = -v 0 * (Real.exp α * Real.sinh l2) - v 1 * Real.sinh l1 := by
    simp [X, evalSeamBasis, seamBasis, Fin.sum_univ_three, α]; ring
  have hX10 : X 1 0 = v 0 * (Real.exp (-α) * Real.sinh l2) + v 1 * Real.sinh l1 := by
    simp [X, evalSeamBasis, seamBasis, Fin.sum_univ_three, α]
  have hv0_eq : v 0 = -(X 0 1 + X 1 0) * c0 := by
    have hdiff : Real.exp α - Real.exp (-α) = 2 * Real.sinh α := by
      rw [Real.sinh_eq]; ring
    have hsum : X 0 1 + X 1 0 = -v 0 * (2 * Real.sinh α * Real.sinh l2) := by
      rw [hX01, hX10]
      calc
        -v 0 * (Real.exp α * Real.sinh l2) - v 1 * Real.sinh l1 +
            (v 0 * (Real.exp (-α) * Real.sinh l2) + v 1 * Real.sinh l1)
          = -v 0 * ((Real.exp α - Real.exp (-α)) * Real.sinh l2) := by ring
        _ = -v 0 * (2 * Real.sinh α * Real.sinh l2) := by rw [hdiff]
    rw [hsum]
    have hne : 2 * Real.sinh α * Real.sinh l2 ≠ 0 := ne_of_gt hden0
    dsimp only [c0]
    field_simp [hne]
  have hv0 : |v 0| ≤ c0 * S := by
    rw [hv0_eq, abs_mul, abs_neg, abs_of_pos (inv_pos.mpr hden0)]
    have htri : |X 0 1 + X 1 0| ≤ S := by
      calc |X 0 1 + X 1 0| ≤ |X 0 1| + |X 1 0| := abs_add_le _ _
        _ ≤ S := by linarith [abs_nonneg (X 0 0), abs_nonneg (X 1 1)]
    nlinarith [inv_pos.mpr hden0]
  have hv1_eq : v 1 = (Real.sinh l1)⁻¹ * (X 1 0 - v 0 * (Real.exp (-α) * Real.sinh l2)) := by
    rw [hX10]
    have hne : Real.sinh l1 ≠ 0 := ne_of_gt hs1
    field_simp [hne]; ring
  have hv1 : |v 1| ≤ c1 * S := by
    rw [hv1_eq, abs_mul, abs_of_pos (inv_pos.mpr hs1)]
    have hpos_ea : 0 < Real.exp (-α) * Real.sinh l2 := mul_pos (Real.exp_pos (-α)) hs2
    have htri : |X 1 0 - v 0 * (Real.exp (-α) * Real.sinh l2)| ≤
        |X 1 0| + |v 0| * (Real.exp (-α) * Real.sinh l2) := by
      calc |X 1 0 - v 0 * (Real.exp (-α) * Real.sinh l2)|
          ≤ |X 1 0| + |v 0 * (Real.exp (-α) * Real.sinh l2)| := abs_sub _ _
        _ = |X 1 0| + |v 0| * (Real.exp (-α) * Real.sinh l2) := by
            rw [abs_mul, abs_of_pos hpos_ea]
    have hX10le : |X 1 0| ≤ S := by
      linarith [abs_nonneg (X 0 0), abs_nonneg (X 0 1), abs_nonneg (X 1 1)]
    have hprod : |v 0| * (Real.exp (-α) * Real.sinh l2) ≤
        c0 * S * (Real.exp (-α) * Real.sinh l2) :=
      mul_le_mul_of_nonneg_right hv0 (le_of_lt hpos_ea)
    have hterm : |X 1 0| + |v 0| * (Real.exp (-α) * Real.sinh l2) ≤
        (1 + Real.exp (-α) * Real.sinh l2 * c0) * S := by
      linarith
    dsimp only [c1]
    have h1' := mul_le_mul_of_nonneg_left (le_trans htri hterm) (le_of_lt (inv_pos.mpr hs1))
    linarith
  have hv2_eq : v 2 = v 0 * Real.cosh l2 + v 1 * Real.cosh l1 - X 0 0 := by linarith [hX00]
  have hv2 : |v 2| ≤ c2 * S := by
    rw [hv2_eq]
    have htri : |v 0 * Real.cosh l2 + v 1 * Real.cosh l1 - X 0 0| ≤
        |v 0| * Real.cosh l2 + |v 1| * Real.cosh l1 + |X 0 0| := by
      calc |v 0 * Real.cosh l2 + v 1 * Real.cosh l1 - X 0 0|
          ≤ |v 0 * Real.cosh l2 + v 1 * Real.cosh l1| + |X 0 0| := abs_sub _ _
        _ ≤ |v 0 * Real.cosh l2| + |v 1 * Real.cosh l1| + |X 0 0| := by linarith [abs_add_le (v 0 * Real.cosh l2) (v 1 * Real.cosh l1)]
        _ = |v 0| * Real.cosh l2 + |v 1| * Real.cosh l1 + |X 0 0| := by
            rw [abs_mul, abs_mul, abs_of_pos (Real.cosh_pos l2), abs_of_pos (Real.cosh_pos l1)]
    have hX00le : |X 0 0| ≤ S := by
      linarith [abs_nonneg (X 0 1), abs_nonneg (X 1 0), abs_nonneg (X 1 1)]
    dsimp only [c2]
    nlinarith [hv0, hv1, htri, hX00le, Real.cosh_pos l1, Real.cosh_pos l2]
  fin_cases k
  · exact le_trans hv0 (mul_le_mul_of_nonneg_right (le_max_left _ _) hS)
  · exact le_trans hv1 (mul_le_mul_of_nonneg_right (le_trans (le_max_left _ _) (le_max_right _ _)) hS)
  · exact le_trans hv2 (mul_le_mul_of_nonneg_right (le_trans (le_max_right _ _) (le_max_right _ _)) hS)

/-- Cone invariant for a non-backtracking walk ending at `x : Fin 3`. -/
def inReflCone (l1 l2 l3 : ℝ) (x : Fin 3) (v : Fin 3 → ℝ) : Prop :=
  (∀ y : Fin 3, 0 ≤ v y) ∧ (∀ y : Fin 3, y ≠ x → Real.exp (edgeLen l1 l2 l3 x y) * v y ≤ v x)

lemma single_inReflCone {l1 l2 l3 : ℝ} (x : Fin 3) :
    inReflCone l1 l2 l3 x (Pi.single x 1) := by
  refine ⟨fun y => ?_, fun y hy => ?_⟩
  · by_cases h : y = x <;> simp [h]
  · simp [hy]

lemma reflMat_step_cone {l1 l2 l3 : ℝ} {x y : Fin 3} (hxy : y ≠ x) {v : Fin 3 → ℝ}
    (hv : inReflCone l1 l2 l3 x v) :
    let v' := Matrix.mulVec (reflMat l1 l2 l3 y) v
    inReflCone l1 l2 l3 y v' ∧ Real.exp (edgeLen l1 l2 l3 x y) * v x ≤ v' y := by
  have hcoord : ∀ z : Fin 3, z ≠ y → Matrix.mulVec (reflMat l1 l2 l3 y) v z = v z := by
    intro z hzy
    fin_cases y <;> fin_cases z <;> simp_all [reflMat, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
  -- Pick the third index `w` distinct from `x` and `y`
  have hy_val : ∃ w : Fin 3, w ≠ x ∧ w ≠ y ∧
      Matrix.mulVec (reflMat l1 l2 l3 y) v y =
        -v y + 2 * Real.cosh (edgeLen l1 l2 l3 x y) * v x +
          2 * Real.cosh (edgeLen l1 l2 l3 w y) * v w := by
    fin_cases x <;> fin_cases y
    all_goals try contradiction
    · refine ⟨2, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring
    · refine ⟨1, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring
    · refine ⟨2, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]
    · refine ⟨0, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring
    · refine ⟨1, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring
    · refine ⟨0, by decide, by decide, ?_⟩
      simp [reflMat, edgeLen, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring
  rcases hy_val with ⟨w, hwx, hwy, hvy⟩
  have hle_y : Real.exp (edgeLen l1 l2 l3 x y) * v y ≤ v x := hv.2 y hxy
  have hvy_le : v y ≤ Real.exp (-(edgeLen l1 l2 l3 x y)) * v x := by
    have hmul := mul_le_mul_of_nonneg_left hle_y (le_of_lt (Real.exp_pos (-(edgeLen l1 l2 l3 x y))))
    rw [← mul_assoc, ← Real.exp_add, neg_add_cancel, Real.exp_zero, one_mul] at hmul
    exact hmul
  have h2c_xy : 2 * Real.cosh (edgeLen l1 l2 l3 x y) =
      Real.exp (edgeLen l1 l2 l3 x y) + Real.exp (-(edgeLen l1 l2 l3 x y)) := by
    rw [Real.cosh_eq]; ring
  have h2c_wy : Real.exp (edgeLen l1 l2 l3 w y) ≤ 2 * Real.cosh (edgeLen l1 l2 l3 w y) := by
    rw [Real.cosh_eq]
    have : 0 < Real.exp (-(edgeLen l1 l2 l3 w y)) := Real.exp_pos _
    linarith
  have hgrow : Real.exp (edgeLen l1 l2 l3 x y) * v x + Real.exp (edgeLen l1 l2 l3 w y) * v w ≤
      Matrix.mulVec (reflMat l1 l2 l3 y) v y := by
    rw [hvy, h2c_xy]
    have hw_nn : 0 ≤ v w := hv.1 w
    have h1 : Real.exp (edgeLen l1 l2 l3 w y) * v w ≤ 2 * Real.cosh (edgeLen l1 l2 l3 w y) * v w :=
      mul_le_mul_of_nonneg_right h2c_wy hw_nn
    linarith
  have hvw_nn : 0 ≤ Real.exp (edgeLen l1 l2 l3 w y) * v w :=
    mul_nonneg (le_of_lt (Real.exp_pos _)) (hv.1 w)
  have hvx_nn : 0 ≤ Real.exp (edgeLen l1 l2 l3 x y) * v x :=
    mul_nonneg (le_of_lt (Real.exp_pos _)) (hv.1 x)
  refine ⟨⟨fun z => ?_, fun z hzy => ?_⟩, by linarith⟩
  · by_cases hzy : z = y
    · rw [hzy]; linarith
    · rw [hcoord z hzy]; exact hv.1 z
  · rw [hcoord z hzy]
    have hcases : z = x ∨ z = w := by
      fin_cases x <;> fin_cases y <;> fin_cases w <;> fin_cases z <;> simp_all
    rcases hcases with rfl | rfl
    · rw [edgeLen_symm]; linarith
    · rw [edgeLen_symm]; linarith

/-- Path length of applying a reflection list `L` (in matrix order: rightmost first!) starting from `x`. -/
def reflPathLen (l1 l2 l3 : ℝ) : List (Fin 3) → Fin 3 → ℝ
  | [], _ => 0
  | [y], x => edgeLen l1 l2 l3 x y
  | y :: z :: rest, x => edgeLen l1 l2 l3 z y + reflPathLen l1 l2 l3 (z :: rest) x

/-- Whether a list `L` is non-backtracking (no two adjacent equal elements) and its last element ≠ `x`. -/
def isNonBacktrackingFrom : List (Fin 3) → Fin 3 → Prop
  | [], _ => True
  | [y], x => y ≠ x
  | y :: z :: rest, x => y ≠ z ∧ isNonBacktrackingFrom (z :: rest) x

lemma evalRefl_cone_growth {l1 l2 l3 : ℝ} (L : List (Fin 3)) (x : Fin 3) (hL : L ≠ [])
    (hnb : isNonBacktrackingFrom L x) {v : Fin 3 → ℝ} (hv : inReflCone l1 l2 l3 x v) :
    let y := L.head hL
    let v' := Matrix.mulVec (evalRefl l1 l2 l3 L) v
    inReflCone l1 l2 l3 y v' ∧ Real.exp (reflPathLen l1 l2 l3 L x) * v x ≤ v' y := by
  induction L with
  | nil => exact absurd rfl hL
  | cons y rest ih =>
    cases rest with
    | nil =>
      simp only [List.head_cons, evalRefl, mul_one, reflPathLen]
      exact reflMat_step_cone hnb hv
    | cons z rest' =>
      rcases hnb with ⟨hyz, hnb'⟩
      have hne : (z :: rest') ≠ [] := List.cons_ne_nil _ _
      obtain ⟨hcone_mid, hgrow_mid⟩ := ih hne hnb'
      simp only [List.head_cons] at hcone_mid hgrow_mid
      have hstep := reflMat_step_cone (l1 := l1) (l2 := l2) (l3 := l3) hyz hcone_mid
      have heval : evalRefl l1 l2 l3 (y :: z :: rest') =
          reflMat l1 l2 l3 y * evalRefl l1 l2 l3 (z :: rest') := rfl
      have hplen : reflPathLen l1 l2 l3 (y :: z :: rest') x =
          edgeLen l1 l2 l3 z y + reflPathLen l1 l2 l3 (z :: rest') x := rfl
      dsimp only [List.head_cons]
      rw [heval, hplen, ← Matrix.mulVec_mulVec]
      refine ⟨hstep.1, ?_⟩
      rw [Real.exp_add, mul_assoc]
      calc
        Real.exp (edgeLen l1 l2 l3 z y) * (Real.exp (reflPathLen l1 l2 l3 (z :: rest') x) * v x)
          ≤ Real.exp (edgeLen l1 l2 l3 z y) *
              Matrix.mulVec (evalRefl l1 l2 l3 (z :: rest')) v z :=
            mul_le_mul_of_nonneg_left hgrow_mid (le_of_lt (Real.exp_pos _))
        _ ≤ Matrix.mulVec (reflMat l1 l2 l3 y)
              (Matrix.mulVec (evalRefl l1 l2 l3 (z :: rest')) v) y := hstep.2

lemma evalRefl_pow_cone_growth {l1 l2 l3 : ℝ} (L : List (Fin 3)) (hL : L ≠ [])
    (hnb : isNonBacktrackingFrom L (L.head hL)) (k : ℕ) :
    let y := L.head hL
    let v' := Matrix.mulVec (evalRefl l1 l2 l3 L ^ k) (Pi.single y 1)
    inReflCone l1 l2 l3 y v' ∧ Real.exp (reflPathLen l1 l2 l3 L y) ^ k ≤ v' y := by
  set y := L.head hL
  induction k with
  | zero =>
    dsimp only
    simp only [pow_zero, Matrix.one_mulVec, Pi.single_eq_same, le_refl, and_true]
    exact single_inReflCone y
  | succ k ih =>
    rcases ih with ⟨hcone, hgrow⟩
    have hstep := evalRefl_cone_growth (l1 := l1) (l2 := l2) (l3 := l3) L y hL hnb hcone
    have hpow : evalRefl l1 l2 l3 L ^ (k + 1) = evalRefl l1 l2 l3 L * evalRefl l1 l2 l3 L ^ k := by
      rw [pow_succ']
    dsimp only at hstep ⊢
    rw [hpow, ← Matrix.mulVec_mulVec]
    refine ⟨hstep.1, ?_⟩
    rw [pow_succ']
    calc
      Real.exp (reflPathLen l1 l2 l3 L y) * Real.exp (reflPathLen l1 l2 l3 L y) ^ k
        ≤ Real.exp (reflPathLen l1 l2 l3 L y) *
            Matrix.mulVec (evalRefl l1 l2 l3 L ^ k) (Pi.single y 1) y :=
          mul_le_mul_of_nonneg_left hgrow (le_of_lt (Real.exp_pos _))
      _ ≤ Matrix.mulVec (evalRefl l1 l2 l3 L)
            (Matrix.mulVec (evalRefl l1 l2 l3 L ^ k) (Pi.single y 1)) y := hstep.2

/-! #### Chebyshev growth bound for `SL(2, ℝ)` powers -/

def cheb : ℕ → ℝ → ℝ
  | 0, _ => 0
  | 1, _ => 1
  | k + 2, τ => τ * cheb (k + 1) τ - cheb k τ

lemma sl2_sq_eq_trace_mul_sub_one (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) :
    M.1 * M.1 = M.1.trace • M.1 - 1 := by
  have hdet : M.1 0 0 * M.1 1 1 - M.1 0 1 * M.1 1 0 = 1 := by
    rw [← Matrix.det_fin_two]; exact M.2
  ext i j
  match i, j with
  | 0, 0 =>
    simp only [Matrix.mul_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply_eq,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul]
    linarith
  | 0, 1 =>
    simp only [Matrix.mul_apply, Matrix.sub_apply, Matrix.smul_apply,
      Matrix.one_apply_ne (by decide : (0 : Fin 2) ≠ 1),
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, sub_zero]
    ring
  | 1, 0 =>
    simp only [Matrix.mul_apply, Matrix.sub_apply, Matrix.smul_apply,
      Matrix.one_apply_ne (by decide : (1 : Fin 2) ≠ 0),
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul, sub_zero]
    ring
  | 1, 1 =>
    simp only [Matrix.mul_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply_eq,
      Matrix.trace, Matrix.diag_apply, Fin.sum_univ_two, smul_eq_mul]
    linarith

lemma sl2_pow_eq_cheb (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) (k : ℕ) :
    (M ^ (k + 1)).1 = cheb (k + 1) M.1.trace • M.1 - cheb k M.1.trace • 1 := by
  induction k with
  | zero => simp [cheb]
  | succ k ih =>
    have hmul : (M ^ (k + 2)).1 = (M ^ (k + 1)).1 * M.1 := by
      rw [pow_succ, Matrix.SpecialLinearGroup.coe_mul]
    rw [hmul, ih, Matrix.sub_mul, Matrix.smul_mul, Matrix.smul_mul, one_mul,
      sl2_sq_eq_trace_mul_sub_one M]
    simp only [cheb, smul_sub, smul_smul, sub_smul]
    ext i j
    simp only [Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
    ring

noncomputable def geomCheb (μ : ℝ) (k : ℕ) : ℝ :=
  ∑ j ∈ Finset.range k, μ ^ (k - 1 - j) * (μ⁻¹) ^ j

lemma geomCheb_recurrence {μ : ℝ} (hμ : μ ≠ 0) (k : ℕ) :
    (μ + μ⁻¹) * geomCheb μ (k + 1) - geomCheb μ k = geomCheb μ (k + 2) := by
  have h1 : μ * geomCheb μ (k + 1) =
      ∑ j ∈ Finset.range (k + 1), μ ^ (k + 1 - j) * (μ⁻¹) ^ j := by
    rw [geomCheb, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hjle : j ≤ k := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
    have hexp : k + 1 - j = (k - j) + 1 := by omega
    rw [hexp, pow_succ']
    simp only [Nat.add_sub_cancel]; ring
  have h2 : μ⁻¹ * geomCheb μ (k + 1) =
      (μ⁻¹) ^ (k + 1) + geomCheb μ k := by
    rw [geomCheb, Finset.mul_sum, Finset.sum_range_succ]
    simp only [Nat.add_sub_cancel, Nat.sub_self, pow_zero, one_mul, ← pow_succ']
    rw [add_comm]
    congr 1
    rw [geomCheb]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hjlt : j < k := Finset.mem_range.mp hj
    have hexp : k - j = (k - 1 - j) + 1 := by omega
    rw [hexp, pow_succ]
    have : μ⁻¹ * (μ ^ (k - 1 - j) * μ * (μ⁻¹) ^ j) =
        (μ⁻¹ * μ) * (μ ^ (k - 1 - j) * (μ⁻¹) ^ j) := by ring
    rw [this, inv_mul_cancel₀ hμ, one_mul]
  have h3 : geomCheb μ (k + 2) =
      (∑ j ∈ Finset.range (k + 1), μ ^ (k + 1 - j) * (μ⁻¹) ^ j) + (μ⁻¹) ^ (k + 1) := by
    rw [geomCheb, Finset.sum_range_succ]
    have hz : k + 2 - 1 - (k + 1) = 0 := by omega
    rw [hz, pow_zero, one_mul]
    rfl
  linarith [add_mul μ μ⁻¹ (geomCheb μ (k + 1))]

lemma cheb_eq_geomCheb {μ ε : ℝ} (hμ : μ ≠ 0) (hε : ε ^ 2 = 1) (k : ℕ) :
    cheb k (ε * (μ + μ⁻¹)) = ε ^ (k + 1) * geomCheb μ k := by
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    match k with
    | 0 => simp [cheb, geomCheb]
    | 1 => simp [cheb, geomCheb, hε]
    | k + 2 =>
      rw [cheb, ih (k + 1) (by omega), ih k (by omega)]
      have hrec := geomCheb_recurrence hμ k
      have hpow1 : ε * (μ + μ⁻¹) * (ε ^ (k + 1 + 1) * geomCheb μ (k + 1)) =
          ε ^ (k + 3) * ((μ + μ⁻¹) * geomCheb μ (k + 1)) := by
        rw [show k + 3 = (k + 1 + 1) + 1 from rfl, pow_succ']; ring
      have hpow2 : ε ^ (k + 1) * geomCheb μ k = ε ^ (k + 3) * geomCheb μ k := by
        have : ε ^ (k + 3) = ε ^ (k + 1) := by
          rw [show k + 3 = (k + 1) + 2 from rfl, pow_add, hε, mul_one]
        rw [this]
      rw [hpow1, hpow2, ← mul_sub, hrec]

lemma abs_cheb_le_of_two_le {τ : ℝ} (hτ : 2 ≤ |τ|) (k : ℕ) :
    |cheb k τ| ≤ (k : ℝ) * Real.exp (Real.arcosh (|τ| / 2)) ^ k := by
  set μ := Real.exp (Real.arcosh (|τ| / 2))
  have hhalf : 1 ≤ |τ| / 2 := by linarith
  have hμ1 : 1 ≤ μ := Real.one_le_exp (Real.arcosh_nonneg hhalf)
  have hμ0 : μ ≠ 0 := ne_of_gt (lt_of_lt_of_le zero_lt_one hμ1)
  have hsum : μ + μ⁻¹ = |τ| := by
    have hcosh : Real.cosh (Real.arcosh (|τ| / 2)) = |τ| / 2 := Real.cosh_arcosh hhalf
    rw [Real.cosh_eq] at hcosh
    have hinv : μ⁻¹ = Real.exp (-Real.arcosh (|τ| / 2)) := (Real.exp_neg _).symm
    rw [hinv]; linarith
  have hsign : ∃ ε : ℝ, ε ^ 2 = 1 ∧ τ = ε * (μ + μ⁻¹) := by
    rcases le_or_gt 0 τ with h | h
    · refine ⟨1, by norm_num, ?_⟩; rw [one_mul, hsum, abs_of_nonneg h]
    · refine ⟨-1, by norm_num, ?_⟩; rw [hsum, abs_of_neg h]; ring
  rcases hsign with ⟨ε, hε, hτeq⟩
  rw [hτeq, cheb_eq_geomCheb hμ0 hε k, abs_mul, abs_pow]
  have habs_ε : |ε| = 1 := by
    have : |ε| ^ 2 = 1 := by rw [sq_abs, hε]
    nlinarith [abs_nonneg ε]
  rw [habs_ε, one_pow, one_mul]
  have hG_nn : 0 ≤ geomCheb μ k := by
    refine Finset.sum_nonneg fun j _ => ?_
    exact mul_nonneg (pow_nonneg (le_trans zero_le_one hμ1) _)
      (pow_nonneg (inv_nonneg.mpr (le_trans zero_le_one hμ1)) _)
  rw [abs_of_nonneg hG_nn, geomCheb]
  have hterm : ∀ j ∈ Finset.range k, μ ^ (k - 1 - j) * (μ⁻¹) ^ j ≤ μ ^ k := by
    intro j _
    have hinv1 : μ⁻¹ ≤ 1 := inv_le_one_of_one_le₀ hμ1
    have h1 : μ ^ (k - 1 - j) ≤ μ ^ k := pow_le_pow_right₀ hμ1 (by omega)
    have h2 : (μ⁻¹) ^ j ≤ 1 := pow_le_one₀ (inv_nonneg.mpr (le_trans zero_le_one hμ1)) hinv1
    calc
      μ ^ (k - 1 - j) * (μ⁻¹) ^ j ≤ μ ^ k * 1 :=
        mul_le_mul h1 h2 (pow_nonneg (inv_nonneg.mpr (le_trans zero_le_one hμ1)) _)
          (pow_nonneg (le_trans zero_le_one hμ1) _)
      _ = μ ^ k := mul_one _
  calc
    ∑ j ∈ Finset.range k, μ ^ (k - 1 - j) * (μ⁻¹) ^ j
      ≤ ∑ _j ∈ Finset.range k, μ ^ k := Finset.sum_le_sum hterm
    _ = (k : ℝ) * μ ^ k := by simp

lemma sin_mul_cheb_eq_sin (θ : ℝ) (k : ℕ) :
    Real.sin θ * cheb k (2 * Real.cos θ) = Real.sin ((k : ℝ) * θ) := by
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    match k with
    | 0 => simp [cheb]
    | 1 => simp [cheb]
    | k + 2 =>
      rw [cheb, mul_sub]
      have h1 : Real.sin θ * (2 * Real.cos θ * cheb (k + 1) (2 * Real.cos θ)) =
          2 * Real.cos θ * (Real.sin θ * cheb (k + 1) (2 * Real.cos θ)) := by ring
      rw [h1, ih (k + 1) (by omega), ih k (by omega)]
      have ha : ((k + 2 : ℕ) : ℝ) * θ = ((k + 1 : ℕ) : ℝ) * θ + θ := by push_cast; ring
      have hb : (k : ℝ) * θ = ((k + 1 : ℕ) : ℝ) * θ - θ := by push_cast; ring
      rw [ha, hb, Real.sin_add, Real.sin_sub]
      ring

lemma abs_cheb_le_of_lt_two {τ : ℝ} (hτ : |τ| < 2) :
    ∃ C > 0, ∀ k : ℕ, |cheb k τ| ≤ C := by
  have h1 : -1 < τ / 2 := by linarith [(abs_lt.mp hτ).1]
  have h2 : τ / 2 < 1 := by linarith [(abs_lt.mp hτ).2]
  set θ := Real.arccos (τ / 2)
  have hcos : 2 * Real.cos θ = τ := by
    rw [Real.cos_arccos (le_of_lt h1) (le_of_lt h2)]; ring
  have hsin_pos : 0 < Real.sin θ := by
    rw [Real.sin_arccos]
    exact Real.sqrt_pos.mpr (by nlinarith)
  refine ⟨(Real.sin θ)⁻¹, inv_pos.mpr hsin_pos, fun k => ?_⟩
  have hmul := sin_mul_cheb_eq_sin θ k
  rw [hcos] at hmul
  have habs : Real.sin θ * |cheb k τ| = |Real.sin ((k : ℝ) * θ)| := by
    rw [← abs_of_pos hsin_pos, ← abs_mul, hmul]
  have hle : Real.sin θ * |cheb k τ| ≤ 1 := by
    rw [habs]; exact Real.abs_sin_le_one _
  have := mul_le_mul_of_nonneg_left hle (le_of_lt (inv_pos.mpr hsin_pos))
  rw [← mul_assoc, inv_mul_cancel₀ (ne_of_gt hsin_pos), one_mul, mul_one] at this
  exact this

/-- Entry sum norm on 2×2 real matrices (submultiplicative up to constant). -/
def mat2Norm (A : Matrix (Fin 2) (Fin 2) ℝ) : ℝ :=
  |A 0 0| + |A 0 1| + |A 1 0| + |A 1 1|

lemma mat2Norm_nonneg (A : Matrix (Fin 2) (Fin 2) ℝ) : 0 ≤ mat2Norm A := by
  dsimp [mat2Norm]; positivity

lemma mat2Norm_mul_le (A B : Matrix (Fin 2) (Fin 2) ℝ) :
    mat2Norm (A * B) ≤ mat2Norm A * mat2Norm B := by
  dsimp [mat2Norm]
  have h00 : |(A * B) 0 0| ≤ |A 0 0| * |B 0 0| + |A 0 1| * |B 1 0| := by
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    exact le_trans (abs_add_le _ _) (by rw [abs_mul, abs_mul])
  have h01 : |(A * B) 0 1| ≤ |A 0 0| * |B 0 1| + |A 0 1| * |B 1 1| := by
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    exact le_trans (abs_add_le _ _) (by rw [abs_mul, abs_mul])
  have h10 : |(A * B) 1 0| ≤ |A 1 0| * |B 0 0| + |A 1 1| * |B 1 0| := by
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    exact le_trans (abs_add_le _ _) (by rw [abs_mul, abs_mul])
  have h11 : |(A * B) 1 1| ≤ |A 1 0| * |B 0 1| + |A 1 1| * |B 1 1| := by
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    exact le_trans (abs_add_le _ _) (by rw [abs_mul, abs_mul])
  have hnn : 0 ≤ (|A 0 0| + |A 1 0|) * (|B 1 0| + |B 1 1|) +
      (|A 0 1| + |A 1 1|) * (|B 0 0| + |B 0 1|) := by positivity
  linarith

lemma mat2Norm_sub_le (A B : Matrix (Fin 2) (Fin 2) ℝ) :
    mat2Norm (A - B) ≤ mat2Norm A + mat2Norm B := by
  dsimp [mat2Norm]
  linarith [abs_sub (A 0 0) (B 0 0), abs_sub (A 0 1) (B 0 1),
    abs_sub (A 1 0) (B 1 0), abs_sub (A 1 1) (B 1 1)]

lemma mat2Norm_smul (c : ℝ) (A : Matrix (Fin 2) (Fin 2) ℝ) :
    mat2Norm (c • A) = |c| * mat2Norm A := by
  dsimp [mat2Norm]
  simp only [abs_mul]
  ring

lemma mat2Norm_inv_eq (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) :
    mat2Norm (M⁻¹).1 = mat2Norm M.1 := by
  rw [sl2_inv_val]
  dsimp [mat2Norm]
  simp only [abs_neg]
  ring

lemma mat2Norm_one : mat2Norm (1 : Matrix (Fin 2) (Fin 2) ℝ) = 2 := by
  simp [mat2Norm]; norm_num

lemma sl2_pow_norm_bound (M : Matrix.SpecialLinearGroup (Fin 2) ℝ) :
    ∃ C > 0, ∀ k : ℕ,
      let R := if 2 ≤ |M.1.trace| then Real.exp (Real.arcosh (|M.1.trace| / 2)) else 1
      mat2Norm (M ^ k).1 ≤ C * ((k : ℝ) + 1) * R ^ k := by
  by_cases hτ : 2 ≤ |M.1.trace|
  · set R := Real.exp (Real.arcosh (|M.1.trace| / 2))
    have hR1 : 1 ≤ R := Real.one_le_exp (Real.arcosh_nonneg (by linarith))
    refine ⟨mat2Norm M.1 + 2, by linarith [mat2Norm_nonneg M.1], fun k => ?_⟩
    simp only [hτ, ↓reduceIte]
    cases k with
    | zero =>
      simp only [pow_zero, Matrix.SpecialLinearGroup.coe_one, Nat.cast_zero, zero_add, mul_one]
      rw [mat2Norm_one]; linarith [mat2Norm_nonneg M.1]
    | succ k =>
      rw [sl2_pow_eq_cheb M k]
      have h1 := mat2Norm_sub_le (cheb (k + 1) M.1.trace • M.1) (cheb k M.1.trace • 1)
      rw [mat2Norm_smul, mat2Norm_smul, mat2Norm_one] at h1
      have hc1 : |cheb (k + 1) M.1.trace| ≤ ((k + 1 : ℕ) : ℝ) * R ^ (k + 1) :=
        abs_cheb_le_of_two_le hτ (k + 1)
      have hc0 : |cheb k M.1.trace| ≤ (k : ℝ) * R ^ k := abs_cheb_le_of_two_le hτ k
      have hc0' : |cheb k M.1.trace| ≤ ((k + 1 : ℕ) : ℝ) * R ^ (k + 1) := by
        calc |cheb k M.1.trace| ≤ (k : ℝ) * R ^ k := hc0
          _ ≤ ((k + 1 : ℕ) : ℝ) * R ^ (k + 1) :=
            mul_le_mul (by push_cast; linarith) (pow_le_pow_right₀ hR1 (Nat.le_succ k))
              (pow_nonneg (le_trans zero_le_one hR1) k) (by positivity)
      have hMnn : 0 ≤ mat2Norm M.1 := mat2Norm_nonneg M.1
      calc
        mat2Norm (cheb (k + 1) M.1.trace • M.1 - cheb k M.1.trace • 1)
          ≤ |cheb (k + 1) M.1.trace| * mat2Norm M.1 + |cheb k M.1.trace| * 2 := h1
        _ ≤ (((k + 1 : ℕ) : ℝ) * R ^ (k + 1)) * mat2Norm M.1 +
              (((k + 1 : ℕ) : ℝ) * R ^ (k + 1)) * 2 := by
            gcongr
        _ ≤ (mat2Norm M.1 + 2) * (((k + 1 : ℕ) : ℝ) + 1) * R ^ (k + 1) := by
            have hRnn : 0 ≤ R ^ (k + 1) := pow_nonneg (le_trans zero_le_one hR1) _
            nlinarith
  · push Not at hτ
    obtain ⟨B, hBpos, hB⟩ := abs_cheb_le_of_lt_two hτ
    refine ⟨max 2 (B * (mat2Norm M.1 + 2)), by positivity, fun k => ?_⟩
    simp only [not_le.mpr hτ, ↓reduceIte, one_pow, mul_one]
    cases k with
    | zero =>
      simp only [pow_zero, Matrix.SpecialLinearGroup.coe_one, Nat.cast_zero, zero_add, mul_one]
      rw [mat2Norm_one]; exact le_max_left _ _
    | succ k =>
      rw [sl2_pow_eq_cheb M k]
      have h1 := mat2Norm_sub_le (cheb (k + 1) M.1.trace • M.1) (cheb k M.1.trace • 1)
      rw [mat2Norm_smul, mat2Norm_smul, mat2Norm_one] at h1
      have hMnn : 0 ≤ mat2Norm M.1 := mat2Norm_nonneg M.1
      have hbound : |cheb (k + 1) M.1.trace| * mat2Norm M.1 + |cheb k M.1.trace| * 2 ≤
          B * (mat2Norm M.1 + 2) := by
        have ha := hB (k + 1)
        have hb := hB k
        nlinarith
      have hle_max : B * (mat2Norm M.1 + 2) ≤ max 2 (B * (mat2Norm M.1 + 2)) := le_max_right _ _
      have hk1 : (1 : ℝ) ≤ ((k + 1 : ℕ) : ℝ) + 1 := by
        linarith [Nat.cast_nonneg (α := ℝ) (k + 1)]
      calc
        mat2Norm (cheb (k + 1) M.1.trace • M.1 - cheb k M.1.trace • 1)
          ≤ max 2 (B * (mat2Norm M.1 + 2)) := le_trans h1 (le_trans hbound hle_max)
        _ ≤ max 2 (B * (mat2Norm M.1 + 2)) * (((k + 1 : ℕ) : ℝ) + 1) := by
            nlinarith [le_max_left (2 : ℝ) (B * (mat2Norm M.1 + 2))]

/-- Elementary polynomial-vs-exponential comparison via Bernoulli cubed (no limits needed!). -/
lemma le_of_pow_le_quad_mul_pow {Λ R C : ℝ} (_hΛ : 0 < Λ) (hR : 0 < R) (hC : 0 < C)
    (h : ∀ k : ℕ, Λ ^ k ≤ C * ((k : ℝ) + 1) ^ 2 * R ^ k) : Λ ≤ R := by
  by_contra hgt
  push Not at hgt
  set δ := Λ / R - 1
  have hδ : 0 < δ := by
    dsimp [δ]; rw [sub_pos, one_lt_div hR]; exact hgt
  have hratio : ∀ k : ℕ, (1 + δ) ^ k ≤ C * ((k : ℝ) + 1) ^ 2 := by
    intro k
    have h1 : 1 + δ = Λ / R := by dsimp [δ]; ring
    rw [h1, div_pow, div_le_iff₀ (pow_pos hR k)]
    exact h k
  -- Pick m = ⌈16 * C / δ ^ 3⌉₊ + 1 and evaluate at k = 3 * m
  set m : ℕ := Nat.ceil (16 * C / δ ^ 3) + 1
  have hm_ge1 : (1 : ℝ) ≤ (m : ℝ) := by exact_mod_cast Nat.succ_le_succ (Nat.zero_le _)
  have hm_gt : 16 * C / δ ^ 3 < (m : ℝ) := by
    have hceil : 16 * C / δ ^ 3 ≤ (Nat.ceil (16 * C / δ ^ 3) : ℝ) := Nat.le_ceil _
    have : (m : ℝ) = (Nat.ceil (16 * C / δ ^ 3) : ℝ) + 1 := by simp [m]
    linarith
  have hbern : 1 + (m : ℝ) * δ ≤ (1 + δ) ^ m := one_add_mul_le_pow (by linarith) m
  have hcube : ((m : ℝ) * δ) ^ 3 ≤ (1 + δ) ^ (3 * m) := by
    have h1 : (m : ℝ) * δ ≤ (1 + δ) ^ m := by linarith
    have h2 : ((m : ℝ) * δ) ^ 3 ≤ ((1 + δ) ^ m) ^ 3 :=
      pow_le_pow_left₀ (by positivity) h1 3
    rwa [← pow_mul, mul_comm m 3] at h2
  have hupper := hratio (3 * m)
  have hquad : (((3 * m : ℕ) : ℝ) + 1) ^ 2 ≤ 16 * (m : ℝ) ^ 2 := by
    have : ((3 * m : ℕ) : ℝ) = 3 * (m : ℝ) := by push_cast; ring
    rw [this]; nlinarith
  have hcomb : (m : ℝ) ^ 3 * δ ^ 3 ≤ 16 * C * (m : ℝ) ^ 2 := by
    have : ((m : ℝ) * δ) ^ 3 = (m : ℝ) ^ 3 * δ ^ 3 := by ring
    nlinarith [hcube, hupper, hquad, hC]
  have hm2 : 0 < (m : ℝ) ^ 2 := by positivity
  have hcontra : (m : ℝ) * δ ^ 3 ≤ 16 * C := by
    nlinarith
  have hcontra2 : (m : ℝ) ≤ 16 * C / δ ^ 3 := (le_div_iff₀ (pow_pos hδ 3)).mpr hcontra
  linarith

/-! #### Cyclic reduction, homology, and red/blue degree equality for `List (Fin 3)` -/

def seamHomPoint : Fin 3 → ℤ × ℤ
  | 0 => (0, 1)
  | 1 => (1, 0)
  | 2 => (0, 0)

def reflHom : List (Fin 3) → ℤ × ℤ
  | [] => (0, 0)
  | [_] => (0, 0)
  | x :: y :: rest => (seamHomPoint x - seamHomPoint y) + reflHom rest

lemma reflHom_append_even (A B : List (Fin 3)) (hA : Even A.length) :
    reflHom (A ++ B) = reflHom A + reflHom B := by
  induction A using List.twoStepInduction with
  | nil => simp [reflHom]
  | singleton x =>
    simp at hA
  | cons_cons x y rest ih =>
    have hrest : Even rest.length := by
      simp only [List.length_cons] at hA
      rcases hA with ⟨k, hk⟩
      exact ⟨k - 1, by omega⟩
    simp only [List.cons_append, reflHom, ih hrest, add_assoc]

lemma reflHom_cancel_adj (A B : List (Fin 3)) (x : Fin 3) (hAB : Even (A ++ B).length) :
    reflHom (A ++ x :: x :: B) = reflHom (A ++ B) := by
  induction A using List.twoStepInduction with
  | nil =>
    simp only [reflHom, List.nil_append]
    ext <;> simp
  | singleton u =>
    cases B with
    | nil => simp at hAB
    | cons v rest =>
      change (seamHomPoint u - seamHomPoint x) + ((seamHomPoint x - seamHomPoint v) + reflHom rest) =
          (seamHomPoint u - seamHomPoint v) + reflHom rest
      ext <;> simp <;> ring
  | cons_cons u v rest ih =>
    have hAB' : Even (rest ++ B).length := by
      simp only [List.cons_append, List.length_cons] at hAB
      rcases hAB with ⟨k, hk⟩; exact ⟨k - 1, by omega⟩
    simp only [List.cons_append, reflHom, ih hAB']

lemma reflHom_wrap_aux (M : List (Fin 3)) (hM : Even M.length) (u v : Fin 3) :
    reflHom (u :: (M ++ [v])) = (seamHomPoint u - seamHomPoint v) - reflHom M := by
  induction M using List.twoStepInduction generalizing u with
  | nil =>
    simp only [reflHom, List.nil_append]
    ext <;> simp
  | singleton _ => simp at hM
  | cons_cons a b rest ih =>
    have hr : Even rest.length := by
      simp only [List.length_cons] at hM
      rcases hM with ⟨k, hk⟩; exact ⟨k - 1, by omega⟩
    change (seamHomPoint u - seamHomPoint a) + reflHom (b :: (rest ++ [v])) =
        (seamHomPoint u - seamHomPoint v) - ((seamHomPoint a - seamHomPoint b) + reflHom rest)
    rw [ih hr b]
    ext <;> simp <;> ring

lemma reflHom_wrap (x : Fin 3) (M : List (Fin 3)) (hM : Even M.length) :
    reflHom (x :: (M ++ [x])) = -reflHom M := by
  rw [reflHom_wrap_aux M hM x x]
  simp

lemma reflHom_toReflWord_aux (L : List (Fin 2 × Bool)) :
    reflHom (L.flatMap reflStep) = homologyClass (FreeGroup.mk L) := by
  induction L with
  | nil =>
    have : FreeGroup.mk ([] : List (Fin 2 × Bool)) = 1 := rfl
    rw [this, homologyClass_one]; rfl
  | cons a L ih =>
    have hcons : FreeGroup.mk (a :: L) = FreeGroup.mk [a] * FreeGroup.mk L :=
      (FreeGroup.mul_mk (L₁ := [a]) (L₂ := L)).symm
    rw [hcons, homologyClass_mul, List.flatMap_cons]
    have heven : Even (reflStep a).length := by
      rcases a with ⟨i, b⟩
      match i, b with
      | 0, true => exact ⟨1, rfl⟩
      | 0, false => exact ⟨1, rfl⟩
      | 1, true => exact ⟨1, rfl⟩
      | 1, false => exact ⟨1, rfl⟩
    rw [reflHom_append_even _ _ heven, ih]
    congr 1
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true =>
      have : FreeGroup.mk [(0, true)] = g1 := rfl
      rw [this, homologyClass_g1]; rfl
    | 0, false =>
      have : FreeGroup.mk [(0, false)] = g1⁻¹ := rfl
      rw [this, homologyClass_inv, homologyClass_g1]; rfl
    | 1, true =>
      have : FreeGroup.mk [(1, true)] = g2 := rfl
      rw [this, homologyClass_g2]; rfl
    | 1, false =>
      have : FreeGroup.mk [(1, false)] = g2⁻¹ := rfl
      rw [this, homologyClass_inv, homologyClass_g2]; rfl

lemma reflHom_toReflWord (z : FreeGroup (Fin 2)) :
    reflHom (toReflWord z) = homologyClass z := by
  rw [toReflWord, reflHom_toReflWord_aux, FreeGroup.mk_toWord]

lemma even_length_toReflWord (z : FreeGroup (Fin 2)) :
    Even (toReflWord z).length := by
  rw [toReflWord, List.length_flatMap]
  have hmap : (z.toWord.map (fun a => (reflStep a).length)) =
      z.toWord.map (fun _ => 2) := by
    refine List.map_congr_left fun a _ => ?_
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true => rfl
    | 0, false => rfl
    | 1, true => rfl
    | 1, false => rfl
  have hsum_two : ∀ L : List (Fin 2 × Bool), (L.map (fun _ => (2 : ℕ))).sum = 2 * L.length := by
    intro L; induction L with
    | nil => simp
    | cons _ t _ => simp; ring
  rw [hmap, hsum_two]
  exact ⟨z.toWord.length, by ring⟩

lemma evalRefl_mul_reverse (l1 l2 l3 : ℝ) (P : List (Fin 3)) :
    evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 P.reverse = 1 := by
  induction P with
  | nil => simp [evalRefl]
  | cons x xs ih =>
    rw [List.reverse_cons, evalRefl_append, evalRefl]
    calc
      reflMat l1 l2 l3 x * evalRefl l1 l2 l3 xs *
          (evalRefl l1 l2 l3 xs.reverse * evalRefl l1 l2 l3 [x])
        = reflMat l1 l2 l3 x * (evalRefl l1 l2 l3 xs * evalRefl l1 l2 l3 xs.reverse) *
            reflMat l1 l2 l3 x := by simp [evalRefl, Matrix.mul_assoc]
      _ = reflMat l1 l2 l3 x * reflMat l1 l2 l3 x := by rw [ih, mul_one]
      _ = 1 := reflMat_sq l1 l2 l3 x

lemma evalRefl_cancel_adj (l1 l2 l3 : ℝ) (A B : List (Fin 3)) (x : Fin 3) :
    evalRefl l1 l2 l3 (A ++ x :: x :: B) = evalRefl l1 l2 l3 (A ++ B) := by
  rw [evalRefl_append, evalRefl_append]
  congr 1
  simp only [evalRefl, ← Matrix.mul_assoc, reflMat_sq, one_mul]

/-- Check whether a list has no adjacent equal elements (`List.IsChain (· ≠ ·) L`). -/
lemma eq_append_adj_or_isChain (L : List (Fin 3)) :
    (∃ A B x, L = A ++ x :: x :: B) ∨ List.IsChain (· ≠ ·) L := by
  induction L with
  | nil => exact Or.inr List.IsChain.nil
  | cons x xs ih =>
    cases xs with
    | nil => exact Or.inr (List.isChain_singleton x)
    | cons y rest =>
      by_cases hxy : x = y
      · subst hxy
        exact Or.inl ⟨[], rest, x, rfl⟩
      · rcases ih with ⟨A, B, z, h⟩ | hch
        · exact Or.inl ⟨x :: A, B, z, by simp [h]⟩
        · exact Or.inr (List.IsChain.cons_cons hxy hch)

lemma isChain_to_isNonBacktrackingFrom_aux (L : List (Fin 3)) (hL : L ≠ []) (y : Fin 3)
    (hch : List.IsChain (· ≠ ·) L) (hlast : L.getLast hL ≠ y) :
    isNonBacktrackingFrom L y := by
  induction L with
  | nil => exact absurd rfl hL
  | cons a rest ih =>
    cases rest with
    | nil =>
      simp only [isNonBacktrackingFrom]
      simpa using hlast
    | cons b rest' =>
      rw [List.isChain_cons_cons] at hch
      refine ⟨hch.1, ih (List.cons_ne_nil _ _) hch.2 ?_⟩
      simpa using hlast

lemma isChain_to_isNonBacktrackingFrom (L : List (Fin 3)) (hL : L ≠ [])
    (hch : List.IsChain (· ≠ ·) L) (hwrap : L.head hL ≠ L.getLast hL) :
    isNonBacktrackingFrom L (L.head hL) :=
  isChain_to_isNonBacktrackingFrom_aux L hL (L.head hL) hch hwrap.symm

/-- Every even-length reflection word reduces (by free cancellations and cyclic conjugations)
to a cyclically reduced even-length reflection word `L'`. -/
lemma exists_cycRed_refl (L : List (Fin 3)) (heven : Even L.length) :
    ∃ (L' P : List (Fin 3)),
      Even L'.length ∧
      List.IsChain (· ≠ ·) L' ∧
      (∀ h : L' ≠ [], L'.head h ≠ L'.getLast h) ∧
      (∀ l1 l2 l3 : ℝ, evalRefl l1 l2 l3 L =
        evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' * evalRefl l1 l2 l3 P.reverse) ∧
      (reflHom L = if Even P.length then reflHom L' else -reflHom L') := by
  induction hn : L.length using Nat.strong_induction_on generalizing L with
  | _ n ih =>
    rcases eq_append_adj_or_isChain L with ⟨A, B, x, rfl⟩ | hch
    · have heven' : Even (A ++ B).length := by
        simp only [List.length_append, List.length_cons] at heven ⊢
        rcases heven with ⟨k, hk⟩; exact ⟨k - 1, by omega⟩
      have hlt : (A ++ B).length < n := by
        simp only [List.length_append, List.length_cons] at hn ⊢; omega
      obtain ⟨L', P, h1, h2, h3, h4, h5⟩ := ih _ hlt (A ++ B) heven' rfl
      refine ⟨L', P, h1, h2, h3, fun l1 l2 l3 => ?_, ?_⟩
      · rw [evalRefl_cancel_adj, h4]
      · rw [reflHom_cancel_adj A B x heven', h5]
    · cases L with
      | nil =>
        refine ⟨[], [], ⟨0, rfl⟩, List.IsChain.nil, fun h => absurd rfl h,
          fun _ _ _ => by simp [evalRefl], by simp⟩
      | cons x xs =>
        have hne : (x :: xs) ≠ [] := List.cons_ne_nil _ _
        by_cases hwrap : (x :: xs).head hne = (x :: xs).getLast hne
        · -- Since length is even ≥ 2, xs is nonempty and ends with x
          have hxs_ne : xs ≠ [] := by
            intro h; rw [h] at heven; simp at heven
          have hlast : xs.getLast hxs_ne = x := by
            simpa [List.getLast_cons hxs_ne] using hwrap.symm
          obtain ⟨M, hM_eq⟩ : ∃ M, xs = M ++ [x] := by
            refine ⟨xs.dropLast, ?_⟩
            rw [← hlast]; exact (List.dropLast_append_getLast hxs_ne).symm
          subst hM_eq
          have hevenM : Even M.length := by
            simp only [List.length_cons, List.length_append, List.length_nil] at heven
            rcases heven with ⟨k, hk⟩; exact ⟨k - 1, by omega⟩
          have hlt : M.length < n := by
            simp only [List.length_cons, List.length_append, List.length_nil] at hn; omega
          obtain ⟨L', P', h1, h2, h3, h4, h5⟩ := ih _ hlt M hevenM rfl
          refine ⟨L', x :: P', h1, h2, h3, fun l1 l2 l3 => ?_, ?_⟩
          · rw [List.reverse_cons, evalRefl, evalRefl_append, evalRefl_append,
              evalRefl, h4]
            simp [evalRefl, Matrix.mul_assoc]
          · rw [reflHom_wrap x M hevenM, h5]
            by_cases hp : Even P'.length
            · have hnp : ¬Even (x :: P').length := by
                simp only [List.length_cons, Nat.even_add_one]; exact not_not.mpr hp
              simp only [hp, hnp, ↓reduceIte]
            · have hp' : Even (x :: P').length := by
                simp only [List.length_cons, Nat.even_add_one]; exact hp
              simp only [hp, hp', ↓reduceIte, neg_neg]
        · refine ⟨x :: xs, [], heven, hch, fun _ => hwrap,
            fun _ _ _ => by simp [evalRefl], by simp⟩

/-- Signed cuff counts `(m1, m2, m3)` and total even-pair edge counts `(r1, r2, r3)`
for an even-length reflection word `L`. -/
def pairCuffVec : Fin 3 → Fin 3 → ℤ × ℤ × ℤ
  | 1, 2 => (1, 0, 0)
  | 2, 1 => (-1, 0, 0)
  | 0, 2 => (0, 1, 0)
  | 2, 0 => (0, -1, 0)
  | 1, 0 => (0, 0, 1)
  | 0, 1 => (0, 0, -1)
  | _, _ => (0, 0, 0)

def evenCuffVec : List (Fin 3) → ℤ × ℤ × ℤ
  | [] => (0, 0, 0)
  | [_] => (0, 0, 0)
  | x :: y :: rest => pairCuffVec x y + evenCuffVec rest

lemma evenCuffVec_hom (L : List (Fin 3)) :
    let m := evenCuffVec L
    reflHom L = (m.1 + m.2.2, m.2.1 - m.2.2) := by
  induction L using List.twoStepInduction with
  | nil => rfl
  | singleton _ => rfl
  | cons_cons x y rest ih =>
    dsimp only at ih ⊢
    simp only [reflHom, evenCuffVec, Prod.fst_add, Prod.snd_add, ih]
    fin_cases x <;> fin_cases y <;> simp [pairCuffVec, seamHomPoint] <;> omega

def evenEdgeSum (l1 l2 l3 : ℝ) : List (Fin 3) → ℝ
  | [] => 0
  | [_] => 0
  | x :: y :: rest => edgeLen l1 l2 l3 x y + evenEdgeSum l1 l2 l3 rest

lemma evenCuffVec_le_evenEdgeSum {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (L : List (Fin 3)) :
    let m := evenCuffVec L
    (|m.1| : ℝ) * l1 + (|m.2.1| : ℝ) * l2 + (|m.2.2| : ℝ) * l3 ≤ evenEdgeSum l1 l2 l3 L := by
  induction L using List.twoStepInduction with
  | nil => simp [evenCuffVec, evenEdgeSum]
  | singleton _ => simp [evenCuffVec, evenEdgeSum]
  | cons_cons x y rest ih =>
    dsimp only at ih ⊢
    simp only [evenCuffVec, evenEdgeSum, Prod.fst_add, Prod.snd_add]
    set p := pairCuffVec x y
    set m := evenCuffVec rest
    have htri1 : (|(p.1 + m.1 : ℤ)| : ℝ) ≤ (|p.1| : ℝ) + (|m.1| : ℝ) := by
      rw [Int.cast_add]; exact abs_add_le (p.1 : ℝ) (m.1 : ℝ)
    have htri2 : (|(p.2.1 + m.2.1 : ℤ)| : ℝ) ≤ (|p.2.1| : ℝ) + (|m.2.1| : ℝ) := by
      rw [Int.cast_add]; exact abs_add_le (p.2.1 : ℝ) (m.2.1 : ℝ)
    have htri3 : (|(p.2.2 + m.2.2 : ℤ)| : ℝ) ≤ (|p.2.2| : ℝ) + (|m.2.2| : ℝ) := by
      rw [Int.cast_add]; exact abs_add_le (p.2.2 : ℝ) (m.2.2 : ℝ)
    have hpair : (|p.1| : ℝ) * l1 + (|p.2.1| : ℝ) * l2 + (|p.2.2| : ℝ) * l3 ≤
        edgeLen l1 l2 l3 x y := by
      fin_cases x <;> fin_cases y <;> simp [p, pairCuffVec, edgeLen]
    nlinarith [htri1, htri2, htri3, hpair, ih, h1, h2, h3]

/-- Red/Blue degree identity: on any even-length cycle `L` in `K₃` (no adjacent equal elements
including wrap-around), the total cyclic path length equals `2 * evenEdgeSum`. -/
lemma reflPathLen_eq_two_mul_evenEdgeSum (l1 l2 l3 : ℝ) (L : List (Fin 3)) (hL : L ≠ [])
    (heven : Even L.length) (hch : List.IsChain (· ≠ ·) L) (hwrap : L.head hL ≠ L.getLast hL) :
    reflPathLen l1 l2 l3 L (L.head hL) = 2 * evenEdgeSum l1 l2 l3 L := by
  -- Express edgeLen x y for x ≠ y as f(x) + f(y) where f 0 = (l2+l3-l1)/2, f 1 = (l1+l3-l2)/2, f 2 = (l1+l2-l3)/2!!
  let f : Fin 3 → ℝ := fun
    | 0 => (l2 + l3 - l1) / 2
    | 1 => (l1 + l3 - l2) / 2
    | 2 => (l1 + l2 - l3) / 2
  have hedge : ∀ x y : Fin 3, x ≠ y → edgeLen l1 l2 l3 x y = f x + f y := by
    intro x y hxy
    fin_cases x <;> fin_cases y <;> simp_all [edgeLen, f] <;> ring
  have heven_eq : ∀ M : List (Fin 3), Even M.length → List.IsChain (· ≠ ·) M →
      evenEdgeSum l1 l2 l3 M = (M.map f).sum := by
    intro M hMe hMch
    induction M using List.twoStepInduction with
    | nil => simp [evenEdgeSum]
    | singleton _ => simp at hMe
    | cons_cons a b rest ih =>
      have hr : Even rest.length := by
        simp only [List.length_cons] at hMe
        rcases hMe with ⟨k, hk⟩; exact ⟨k - 1, by omega⟩
      rw [List.isChain_cons_cons] at hMch
      have hrest_ch : List.IsChain (· ≠ ·) rest := by
        cases rest with
        | nil => exact List.IsChain.nil
        | cons c rest' => exact (List.isChain_cons_cons.mp hMch.2).2
      simp only [evenEdgeSum, List.map_cons, List.sum_cons, hedge a b hMch.1, ih hr hrest_ch]
      ring
  have hpath_eq : ∀ M : List (Fin 3), ∀ hM : M ≠ [], ∀ x : Fin 3,
      List.IsChain (· ≠ ·) M → M.getLast hM ≠ x →
      reflPathLen l1 l2 l3 M x = 2 * (M.map f).sum + f x - f (M.head hM) := by
    intro M
    induction M with
    | nil => intro hM; exact absurd rfl hM
    | cons a rest ih =>
      intro _ x hMch hlast
      cases rest with
      | nil =>
        have hxa : x ≠ a := Ne.symm (by simpa using hlast)
        simp only [reflPathLen, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
          add_zero, List.head_cons, hedge x a hxa]
        ring
      | cons b rest' =>
        rw [List.isChain_cons_cons] at hMch
        have hlast' : (b :: rest').getLast (List.cons_ne_nil _ _) ≠ x := by
          simpa using hlast
        have hih := ih (List.cons_ne_nil _ _) x hMch.2 hlast'
        simp only [reflPathLen, hih, List.map_cons, List.sum_cons, List.head_cons,
          hedge b a (Ne.symm hMch.1)]
        ring
  rw [hpath_eq L hL (L.head hL) hch hwrap.symm, heven_eq L heven hch]
  ring

/-- **Main theorem of Section 2 (Closed Geodesic Lower Bound)**:
Every `z : FreeGroup (Fin 2)` admits a metric-independent cuff homology decomposition `(m1, m2, m3)`
with `homologyClass z = (m1 + m3, m2 - m3)` whose cuff length bounds `arcosh (|Tr ρ(z)| / 2)`
simultaneously in every chiral sector `(l1, l2, l3) ∈ (0, ∞)³`. -/
theorem exists_cuff_decomp (z : FreeGroup (Fin 2)) :
    ∃ (m1 m2 m3 : ℤ),
      homologyClass z = (m1 + m3, m2 - m3) ∧
      ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
        (|m1| : ℝ) * l1 + (|m2| : ℝ) * l2 + (|m3| : ℝ) * l3 ≤
          Real.arcosh (|Matrix.trace (chiralRho l1 l2 l3 z : Matrix (Fin 2) (Fin 2) ℝ)| / 2) := by
  obtain ⟨L', P, heven', hch', hwrap', heval, hhom⟩ :=
    exists_cycRed_refl (toReflWord z) (even_length_toReflWord z)
  set m := evenCuffVec L'
  have hm_hom : reflHom L' = (m.1 + m.2.2, m.2.1 - m.2.2) := evenCuffVec_hom L'
  by_cases hL' : L' = []
  · -- Empty cyclic reduction: m = (0, 0, 0) and z has |Tr| ≥ 2? Wait: L' = [] => evalRefl = 1!
    subst hL'
    refine ⟨0, 0, 0, ?_, ?_⟩
    · rw [← reflHom_toReflWord, hhom]
      simp [reflHom]
    · intro l1 l2 l3 h1 h2 h3
      -- evalRefl (toReflWord z) = evalRefl P * 1 * evalRefl P.reverse = 1
      -- Hence Ad(ρ(z)) = id on 𝔰𝔩₂(ℝ), so ρ(z) = ±I and |Tr ρ(z)| = 2!
      have hev1 : evalRefl l1 l2 l3 (toReflWord z) = 1 := by
        rw [heval l1 l2 l3, evalRefl, mul_one, evalRefl_mul_reverse]
      have hcomm : ∀ v : Fin 3 → ℝ,
          (chiralRho l1 l2 l3 z).1 * evalSeamBasis l1 l2 l3 v =
            evalSeamBasis l1 l2 l3 v * (chiralRho l1 l2 l3 z).1 := by
        intro v
        have h := evalSeamBasis_chiralRho h1 h2 h3 z v
        rw [hev1, Matrix.one_mulVec] at h
        have hmul := congrArg (· * (chiralRho l1 l2 l3 z).1) h
        simp only [Matrix.mul_assoc, ← Matrix.SpecialLinearGroup.coe_mul, inv_mul_cancel,
          Matrix.SpecialLinearGroup.coe_one, Matrix.mul_one] at hmul
        exact hmul
      -- Commuting with E₂ = diag(-1, 1) forces ρ(z) to be diagonal, and commuting with E₁ forces ρ(z) = ±I!
      set M := chiralRho l1 l2 l3 z
      have hE2 : evalSeamBasis l1 l2 l3 (Pi.single 2 1) = seamBasis l1 l2 l3 2 := by
        simp [evalSeamBasis]
      have hE1 : evalSeamBasis l1 l2 l3 (Pi.single 1 1) = seamBasis l1 l2 l3 1 := by
        simp [evalSeamBasis]
      have hc2 := hcomm (Pi.single 2 1); rw [hE2] at hc2
      have hc1 := hcomm (Pi.single 1 1); rw [hE1] at hc1
      have h01 : M.1 0 1 = 0 := by
        have := congrFun (congrFun hc2 0) 1
        simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two] at this
        linarith
      have h10 : M.1 1 0 = 0 := by
        have := congrFun (congrFun hc2 1) 0
        simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two] at this
        linarith
      have h00_11 : M.1 0 0 = M.1 1 1 := by
        have := congrFun (congrFun hc1 0) 1
        simp [seamBasis, Matrix.mul_apply, Fin.sum_univ_two, h01] at this
        have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
        exact mul_left_cancel₀ hs1 (by linarith)
      have hdet : M.1 0 0 * M.1 1 1 - M.1 0 1 * M.1 1 0 = 1 := by
        rw [← Matrix.det_fin_two]; exact M.2
      have hsq : M.1 0 0 ^ 2 = 1 := by rw [h01, h10, ← h00_11] at hdet; nlinarith
      have habs : |M.1 0 0| = 1 := by
        have : |M.1 0 0| ^ 2 = 1 := by rw [sq_abs, hsq]
        nlinarith [abs_nonneg (M.1 0 0)]
      have htr : |Matrix.trace M.1| / 2 = 1 := by
        have ht : Matrix.trace M.1 = 2 * M.1 0 0 := by
          simp [Matrix.trace, Fin.sum_univ_two, h00_11]; ring
        rw [ht, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2), habs]; ring
      simp [M, htr]
  · -- Non-empty cyclically reduced L': apply cone growth vs Chebyshev bound!
    set sign : ℤ := if Even P.length then 1 else -1
    refine ⟨sign * m.1, sign * m.2.1, sign * m.2.2, ?_, ?_⟩
    · rw [← reflHom_toReflWord, hhom, hm_hom]
      by_cases hp : Even P.length
      · simp [sign, hp]
      · simp only [sign, hp, ↓reduceIte, neg_mul, one_mul]
        ext <;> simp <;> ring
    · intro l1 l2 l3 h1 h2 h3
      have habs_sign : ∀ a : ℤ, (|(sign * a : ℤ)| : ℝ) = (|a| : ℝ) := by
        intro a; by_cases hp : Even P.length <;> simp [sign, hp]
      rw [habs_sign, habs_sign, habs_sign]
      have hle_even := evenCuffVec_le_evenEdgeSum h1 h2 h3 L'
      -- Now prove `evenEdgeSum l1 l2 l3 L' ≤ arcosh (|Tr ρ(z)| / 2)`!
      set M := chiralRho l1 l2 l3 z
      set y := L'.head hL'
      set S := evenEdgeSum l1 l2 l3 L'
      have hpath : reflPathLen l1 l2 l3 L' y = 2 * S :=
        reflPathLen_eq_two_mul_evenEdgeSum l1 l2 l3 L' hL' heven' hch' (hwrap' hL')
      have hS_pos : 0 < S := by
        cases L' with
        | nil => exact absurd rfl hL'
        | cons a rest =>
          cases rest with
          | nil => simp at heven'
          | cons b rest' =>
            rw [List.isChain_cons_cons] at hch'
            have hab : 0 < edgeLen l1 l2 l3 a b := edgeLen_pos h1 h2 h3 hch'.1
            have hrest_nn : 0 ≤ evenEdgeSum l1 l2 l3 rest' := by
              suffices ∀ r : List (Fin 3), 0 ≤ evenEdgeSum l1 l2 l3 r from this rest'
              intro r
              induction r using List.twoStepInduction with
              | nil => simp [evenEdgeSum]
              | singleton _ => simp [evenEdgeSum]
              | cons_cons u v r' ihr =>
                simp only [evenEdgeSum]
                have : 0 ≤ edgeLen l1 l2 l3 u v := by
                  fin_cases u <;> fin_cases v <;> simp [edgeLen] <;> linarith
                linarith
            simp only [S, evenEdgeSum]; linarith
      set R := if 2 ≤ |M.1.trace| then Real.exp (Real.arcosh (|M.1.trace| / 2)) else 1
      have hR_pos : 0 < R := by
        dsimp [R]; split_ifs
        · exact Real.exp_pos _
        · norm_num
      -- Upper bound `(evalRefl L' ^ k *ᵥ e_y) y ≤ C_tot * (k + 1)^2 * (R^2)^k`
      have hnb := isChain_to_isNonBacktrackingFrom L' hL' hch' (hwrap' hL')
      obtain ⟨C_coord, hCc_pos, hCc⟩ := seamBasis_coord_bound h1 h2 h3
      obtain ⟨C_pow, hCp_pos, hCp⟩ := sl2_pow_norm_bound M
      set v0 : Fin 3 → ℝ := Matrix.mulVec (evalRefl l1 l2 l3 P) (Pi.single y 1)
      set X0 : Matrix (Fin 2) (Fin 2) ℝ := evalSeamBasis l1 l2 l3 v0
      set Ainv : Matrix (Fin 3) (Fin 3) ℝ := evalRefl l1 l2 l3 P.reverse
      set B_inv : ℝ := |Ainv y 0| + |Ainv y 1| + |Ainv y 2|
      set C_tot : ℝ := (B_inv + 1) * C_coord * (C_pow ^ 2 * (mat2Norm X0 + 1))
      have hC_tot_pos : 0 < C_tot := by
        have h1' : 0 < B_inv + 1 := by dsimp [B_inv]; positivity
        have h2' : 0 < mat2Norm X0 + 1 := by linarith [mat2Norm_nonneg X0]
        positivity
      have hconj_pow : ∀ k : ℕ, evalRefl l1 l2 l3 (toReflWord z) ^ k =
          evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ k * Ainv := by
        intro k
        induction k with
        | zero => simp [Ainv, evalRefl_mul_reverse]
        | succ k ihk =>
          rw [pow_succ, ihk, heval l1 l2 l3]
          calc
            evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ k * Ainv *
                (evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' * Ainv)
              = evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ k *
                  (evalRefl l1 l2 l3 P.reverse * evalRefl l1 l2 l3 P) *
                  evalRefl l1 l2 l3 L' * Ainv := by simp [Ainv, Matrix.mul_assoc]
            _ = evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ (k + 1) * Ainv := by
                have hrev : evalRefl l1 l2 l3 P.reverse * evalRefl l1 l2 l3 P = 1 := by
                  simpa [List.reverse_reverse] using evalRefl_mul_reverse l1 l2 l3 P.reverse
                rw [hrev, mul_one, pow_succ]; simp [Matrix.mul_assoc]
      have hbasis_k_gen : ∀ k : ℕ,
          evalSeamBasis l1 l2 l3 (Matrix.mulVec (evalRefl l1 l2 l3 (toReflWord z) ^ k) v0) =
            (M ^ k).1 * X0 * ((M ^ k)⁻¹).1 := by
        intro k
        induction k with
        | zero => simp [X0, Matrix.one_mulVec]
        | succ k ihk =>
          rw [pow_succ', ← Matrix.mulVec_mulVec, ← evalSeamBasis_chiralRho h1 h2 h3 z, ihk]
          rw [pow_succ', mul_inv_rev, Matrix.SpecialLinearGroup.coe_mul,
            Matrix.SpecialLinearGroup.coe_mul]
          dsimp only [M]
          simp only [Matrix.mul_assoc]
      have hpow_le : ∀ k : ℕ, (Real.exp (2 * S)) ^ k ≤ C_tot * ((k : ℝ) + 1) ^ 2 * (R ^ 2) ^ k := by
        intro k
        have hcone := (evalRefl_pow_cone_growth (l1 := l1) (l2 := l2) (l3 := l3) L' hL' hnb k).2
        rw [hpath] at hcone
        set vk : Fin 3 → ℝ := Matrix.mulVec (evalRefl l1 l2 l3 (toReflWord z) ^ k) v0
        have hvk_eq : Matrix.mulVec Ainv vk = Matrix.mulVec (evalRefl l1 l2 l3 L' ^ k) (Pi.single y 1) := by
          dsimp [vk, v0, Ainv]
          rw [hconj_pow k, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
          have hrev : evalRefl l1 l2 l3 P.reverse * evalRefl l1 l2 l3 P = 1 := by
            simpa [List.reverse_reverse] using evalRefl_mul_reverse l1 l2 l3 P.reverse
          have h1' : evalRefl l1 l2 l3 P.reverse *
              (evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ k * evalRefl l1 l2 l3 P.reverse) *
              evalRefl l1 l2 l3 P = evalRefl l1 l2 l3 L' ^ k := by
            calc
              evalRefl l1 l2 l3 P.reverse *
                  (evalRefl l1 l2 l3 P * evalRefl l1 l2 l3 L' ^ k * evalRefl l1 l2 l3 P.reverse) *
                  evalRefl l1 l2 l3 P
                = (evalRefl l1 l2 l3 P.reverse * evalRefl l1 l2 l3 P) *
                    evalRefl l1 l2 l3 L' ^ k *
                    (evalRefl l1 l2 l3 P.reverse * evalRefl l1 l2 l3 P) := by simp [Matrix.mul_assoc]
              _ = evalRefl l1 l2 l3 L' ^ k := by rw [hrev, one_mul, mul_one]
          rw [h1']
        have hbasis_k : evalSeamBasis l1 l2 l3 vk = (M ^ k).1 * X0 * ((M ^ k)⁻¹).1 :=
          hbasis_k_gen k
        -- Bound `mat2Norm (evalSeamBasis vk)`
        have hnorm_k : mat2Norm (evalSeamBasis l1 l2 l3 vk) ≤
            (C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 * (mat2Norm X0 + 1) := by
          rw [hbasis_k]
          have h1' := mat2Norm_mul_le ((M ^ k).1 * X0) ((M ^ k)⁻¹).1
          have h2' := mat2Norm_mul_le (M ^ k).1 X0
          rw [mat2Norm_inv_eq (M ^ k)] at h1'
          have hMk := hCp k
          have hMnn := mat2Norm_nonneg (M ^ k).1
          have hXnn := mat2Norm_nonneg X0
          have hMk_le : mat2Norm (M ^ k).1 ≤ C_pow * ((k : ℝ) + 1) * R ^ k := hMk
          have hsq_le : mat2Norm (M ^ k).1 * mat2Norm (M ^ k).1 ≤
              (C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 := by
            rw [sq]; exact mul_le_mul hMk_le hMk_le hMnn (by positivity)
          calc
            mat2Norm ((M ^ k).1 * X0 * ((M ^ k)⁻¹).1)
              ≤ mat2Norm ((M ^ k).1 * X0) * mat2Norm (M ^ k).1 := h1'
            _ ≤ (mat2Norm (M ^ k).1 * mat2Norm X0) * mat2Norm (M ^ k).1 :=
                mul_le_mul_of_nonneg_right h2' hMnn
            _ = (mat2Norm (M ^ k).1 * mat2Norm (M ^ k).1) * mat2Norm X0 := by ring
            _ ≤ (C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 * (mat2Norm X0 + 1) := by
                have : 0 ≤ (C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 := by positivity
                nlinarith
        -- Bound each `|vk j|` via `seamBasis_coord_bound`, then `(Ainv *ᵥ vk) y`
        have hvk_coord : ∀ j : Fin 3, |vk j| ≤
            C_coord * ((C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 * (mat2Norm X0 + 1)) := by
          intro j
          exact le_trans (hCc vk j) (mul_le_mul_of_nonneg_left hnorm_k (le_of_lt hCc_pos))
        set U := C_coord * ((C_pow * ((k : ℝ) + 1) * R ^ k) ^ 2 * (mat2Norm X0 + 1))
        have hU_nn : 0 ≤ U := by
          dsimp [U]; have : 0 ≤ mat2Norm X0 := mat2Norm_nonneg X0; positivity
        have hAinv_y : Matrix.mulVec Ainv vk y ≤ B_inv * U := by
          calc
            Matrix.mulVec Ainv vk y ≤ |Matrix.mulVec Ainv vk y| := le_abs_self _
            _ = |Ainv y 0 * vk 0 + Ainv y 1 * vk 1 + Ainv y 2 * vk 2| := by
                simp [Matrix.mulVec, dotProduct, Fin.sum_univ_three]
            _ ≤ |Ainv y 0| * |vk 0| + |Ainv y 1| * |vk 1| + |Ainv y 2| * |vk 2| := by
                calc |Ainv y 0 * vk 0 + Ainv y 1 * vk 1 + Ainv y 2 * vk 2|
                    ≤ |Ainv y 0 * vk 0 + Ainv y 1 * vk 1| + |Ainv y 2 * vk 2| := abs_add_le _ _
                  _ ≤ |Ainv y 0 * vk 0| + |Ainv y 1 * vk 1| + |Ainv y 2 * vk 2| := by
                      linarith [abs_add_le (Ainv y 0 * vk 0) (Ainv y 1 * vk 1)]
                  _ = |Ainv y 0| * |vk 0| + |Ainv y 1| * |vk 1| + |Ainv y 2| * |vk 2| := by
                      rw [abs_mul, abs_mul, abs_mul]
            _ ≤ |Ainv y 0| * U + |Ainv y 1| * U + |Ainv y 2| * U := by
                gcongr
                · exact hvk_coord 0
                · exact hvk_coord 1
                · exact hvk_coord 2
            _ = B_inv * U := by dsimp [B_inv]; ring
        have hBU_le : B_inv * U ≤ C_tot * ((k : ℝ) + 1) ^ 2 * (R ^ 2) ^ k := by
          have h1' : B_inv * U ≤ (B_inv + 1) * U := by linarith
          have h2' : (B_inv + 1) * U = C_tot * ((k : ℝ) + 1) ^ 2 * (R ^ 2) ^ k := by
            dsimp [U, C_tot]
            rw [← pow_mul, mul_comm 2 k, pow_mul]
            ring
          linarith
        have hcone' : Real.exp (2 * S) ^ k ≤ Matrix.mulVec Ainv vk y := by
          rw [hvk_eq]; exact hcone
        exact le_trans hcone' (le_trans hAinv_y hBU_le)
      -- Deduce `Real.exp (2 * S) ≤ R ^ 2`, hence `2 ≤ |Tr M|` and `S ≤ arcosh (|Tr M| / 2)`!
      have hexp_le : Real.exp (2 * S) ≤ R ^ 2 :=
        le_of_pow_le_quad_mul_pow (Real.exp_pos _) (pow_pos hR_pos 2) hC_tot_pos hpow_le
      have hgt1 : 1 < Real.exp (2 * S) := Real.one_lt_exp_iff.mpr (by linarith)
      have htr2 : 2 ≤ |M.1.trace| := by
        by_contra hlt
        have hR1 : R = 1 := by simp [R, hlt]
        rw [hR1] at hexp_le
        norm_num at hexp_le
        linarith
      have hR_eq : R = Real.exp (Real.arcosh (|M.1.trace| / 2)) := by simp [R, htr2]
      rw [hR_eq, ← Real.exp_nat_mul] at hexp_le
      have h2S : 2 * S ≤ (2 : ℕ) * Real.arcosh (|M.1.trace| / 2) :=
        Real.exp_le_exp.mp hexp_le
      have hS_le : S ≤ Real.arcosh (|M.1.trace| / 2) := by
        norm_num at h2S; linarith
      exact le_trans hle_even hS_le

/-- Optimal closed-loop cost for the four basic homology classes `(0,0), (1,0), (0,1), (1,-1)`. -/
def cuffMin1 (W : ThreeBoundaryWormhole) : ℝ :=
  min (W.l1L + W.l1R) ((W.l2L + W.l2R) + (W.l3L + W.l3R))

def cuffMin2 (W : ThreeBoundaryWormhole) : ℝ :=
  min (W.l2L + W.l2R) ((W.l1L + W.l1R) + (W.l3L + W.l3R))

def cuffMin3 (W : ThreeBoundaryWormhole) : ℝ :=
  min (W.l3L + W.l3R) ((W.l1L + W.l1R) + (W.l2L + W.l2R))

lemma cuffMin1_pos (W : ThreeBoundaryWormhole) : 0 < cuffMin1 W := by
  dsimp [cuffMin1]; exact lt_min (by linarith [W.hl1L, W.hl1R]) (by linarith [W.hl2L, W.hl2R, W.hl3L, W.hl3R])

lemma cuffMin2_pos (W : ThreeBoundaryWormhole) : 0 < cuffMin2 W := by
  dsimp [cuffMin2]; exact lt_min (by linarith [W.hl2L, W.hl2R]) (by linarith [W.hl1L, W.hl1R, W.hl3L, W.hl3R])

lemma cuffMin3_pos (W : ThreeBoundaryWormhole) : 0 < cuffMin3 W := by
  dsimp [cuffMin3]; exact lt_min (by linarith [W.hl3L, W.hl3R]) (by linarith [W.hl1L, W.hl1R, W.hl2L, W.hl2R])

lemma cuffMin_tri1 (W : ThreeBoundaryWormhole) : cuffMin1 W ≤ cuffMin2 W + cuffMin3 W := by
  dsimp [cuffMin1, cuffMin2, cuffMin3]
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  rcases min_cases (W.l2L + W.l2R) ((W.l1L + W.l1R) + (W.l3L + W.l3R)) with ⟨hA, _⟩ | ⟨hA, _⟩ <;>
  rcases min_cases (W.l3L + W.l3R) ((W.l1L + W.l1R) + (W.l2L + W.l2R)) with ⟨hB, _⟩ | ⟨hB, _⟩ <;>
  rw [hA, hB] <;>
  first
  | exact le_trans (min_le_right _ _) (by linarith)
  | exact le_trans (min_le_left _ _) (by linarith)

lemma cuffMin_tri2 (W : ThreeBoundaryWormhole) : cuffMin2 W ≤ cuffMin1 W + cuffMin3 W := by
  dsimp [cuffMin1, cuffMin2, cuffMin3]
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  rcases min_cases (W.l1L + W.l1R) ((W.l2L + W.l2R) + (W.l3L + W.l3R)) with ⟨hA, _⟩ | ⟨hA, _⟩ <;>
  rcases min_cases (W.l3L + W.l3R) ((W.l1L + W.l1R) + (W.l2L + W.l2R)) with ⟨hB, _⟩ | ⟨hB, _⟩ <;>
  rw [hA, hB] <;>
  first
  | exact le_trans (min_le_right _ _) (by linarith)
  | exact le_trans (min_le_left _ _) (by linarith)

lemma cuffMin_tri3 (W : ThreeBoundaryWormhole) : cuffMin3 W ≤ cuffMin1 W + cuffMin2 W := by
  dsimp [cuffMin1, cuffMin2, cuffMin3]
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  rcases min_cases (W.l1L + W.l1R) ((W.l2L + W.l2R) + (W.l3L + W.l3R)) with ⟨hA, _⟩ | ⟨hA, _⟩ <;>
  rcases min_cases (W.l2L + W.l2R) ((W.l1L + W.l1R) + (W.l3L + W.l3R)) with ⟨hB, _⟩ | ⟨hB, _⟩ <;>
  rw [hA, hB] <;>
  first
  | exact le_trans (min_le_right _ _) (by linarith)
  | exact le_trans (min_le_left _ _) (by linarith)

lemma closedLoops_cuff_decomp (W : ThreeBoundaryWormhole) (L : List (FreeGroup (Fin 2))) :
    ∃ (m1 m2 m3 : ℤ),
      (L.map homologyClass).sum = (m1 + m3, m2 - m3) ∧
      (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
        (|m3| : ℝ) * (W.l3L + W.l3R) ≤ (L.map (closedGeodesicLength W)).sum := by
  induction L with
  | nil => exact ⟨0, 0, 0, by rfl, by simp⟩
  | cons z rest ih =>
    obtain ⟨a1, a2, a3, hhom_z, hlen_z⟩ := exists_cuff_decomp z
    obtain ⟨b1, b2, b3, hhom_r, hlen_r⟩ := ih
    refine ⟨a1 + b1, a2 + b2, a3 + b3, ?_, ?_⟩
    · simp only [List.map_cons, List.sum_cons, hhom_z, hhom_r]
      ext <;> simp <;> ring
    · simp only [List.map_cons, List.sum_cons]
      have hzL := hlen_z W.hl1L W.hl2L W.hl3L
      have hzR := hlen_z W.hl1R W.hl2R W.hl3R
      have hz : (|a1| : ℝ) * (W.l1L + W.l1R) + (|a2| : ℝ) * (W.l2L + W.l2R) +
          (|a3| : ℝ) * (W.l3L + W.l3R) ≤ closedGeodesicLength W z := by
        simp only [closedGeodesicLength, rhoL_eq_chiralRho, rhoR_eq_chiralRho]
        linarith
      have ht1 : (|(a1 + b1 : ℤ)| : ℝ) ≤ (|a1| : ℝ) + (|b1| : ℝ) := by
        rw [Int.cast_add]; exact abs_add_le (a1 : ℝ) (b1 : ℝ)
      have ht2 : (|(a2 + b2 : ℤ)| : ℝ) ≤ (|a2| : ℝ) + (|b2| : ℝ) := by
        rw [Int.cast_add]; exact abs_add_le (a2 : ℝ) (b2 : ℝ)
      have ht3 : (|(a3 + b3 : ℤ)| : ℝ) ≤ (|a3| : ℝ) + (|b3| : ℝ) := by
        rw [Int.cast_add]; exact abs_add_le (a3 : ℝ) (b3 : ℝ)
      have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
      have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
      have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
      nlinarith

lemma closedLoops_ge_zero (W : ThreeBoundaryWormhole) (L : List (FreeGroup (Fin 2))) :
    0 ≤ (L.map (closedGeodesicLength W)).sum := by
  obtain ⟨m1, m2, m3, _, hle⟩ := closedLoops_cuff_decomp W L
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  have hnn : 0 ≤ (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
      (|m3| : ℝ) * (W.l3L + W.l3R) := by positivity
  linarith

lemma closedLoops_ge_cuffMin1 (W : ThreeBoundaryWormhole) (L : List (FreeGroup (Fin 2)))
    (hhom : (L.map homologyClass).sum = (1, 0)) :
    cuffMin1 W ≤ (L.map (closedGeodesicLength W)).sum := by
  obtain ⟨m1, m2, m3, hm, hle⟩ := closedLoops_cuff_decomp W L
  rw [hhom] at hm
  have h1eq : m1 + m3 = 1 := (Prod.ext_iff.mp hm).1.symm
  have h2eq : m2 - m3 = 0 := (Prod.ext_iff.mp hm).2.symm
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  by_cases hm1 : m1 = 0
  · have hm3 : m3 = 1 := by omega
    have hm2 : m2 = 1 := by omega
    have hlow : (W.l2L + W.l2R) + (W.l3L + W.l3R) ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      simp [hm1, hm2, hm3]
    exact le_trans (min_le_right _ _) (le_trans hlow hle)
  · have hm1_ge : (1 : ℝ) ≤ (|m1| : ℝ) := by exact_mod_cast Int.one_le_abs hm1
    have hlow : W.l1L + W.l1R ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      have : 0 ≤ (|m2| : ℝ) * (W.l2L + W.l2R) + (|m3| : ℝ) * (W.l3L + W.l3R) := by positivity
      nlinarith
    exact le_trans (min_le_left _ _) (le_trans hlow hle)

lemma closedLoops_ge_cuffMin2 (W : ThreeBoundaryWormhole) (L : List (FreeGroup (Fin 2)))
    (hhom : (L.map homologyClass).sum = (0, 1)) :
    cuffMin2 W ≤ (L.map (closedGeodesicLength W)).sum := by
  obtain ⟨m1, m2, m3, hm, hle⟩ := closedLoops_cuff_decomp W L
  rw [hhom] at hm
  have h1eq : m1 + m3 = 0 := (Prod.ext_iff.mp hm).1.symm
  have h2eq : m2 - m3 = 1 := (Prod.ext_iff.mp hm).2.symm
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  by_cases hm2 : m2 = 0
  · have hm3 : m3 = -1 := by omega
    have hm1 : m1 = 1 := by omega
    have hlow : (W.l1L + W.l1R) + (W.l3L + W.l3R) ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      simp [hm1, hm2, hm3]
    exact le_trans (min_le_right _ _) (le_trans hlow hle)
  · have hm2_ge : (1 : ℝ) ≤ (|m2| : ℝ) := by exact_mod_cast Int.one_le_abs hm2
    have hlow : W.l2L + W.l2R ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      have : 0 ≤ (|m1| : ℝ) * (W.l1L + W.l1R) + (|m3| : ℝ) * (W.l3L + W.l3R) := by positivity
      nlinarith
    exact le_trans (min_le_left _ _) (le_trans hlow hle)

lemma closedLoops_ge_cuffMin3 (W : ThreeBoundaryWormhole) (L : List (FreeGroup (Fin 2)))
    (hhom : (L.map homologyClass).sum = (1, -1)) :
    cuffMin3 W ≤ (L.map (closedGeodesicLength W)).sum := by
  obtain ⟨m1, m2, m3, hm, hle⟩ := closedLoops_cuff_decomp W L
  rw [hhom] at hm
  have h1eq : m1 + m3 = 1 := (Prod.ext_iff.mp hm).1.symm
  have h2eq : m2 - m3 = -1 := (Prod.ext_iff.mp hm).2.symm
  have h1 : 0 < W.l1L + W.l1R := by linarith [W.hl1L, W.hl1R]
  have h2 : 0 < W.l2L + W.l2R := by linarith [W.hl2L, W.hl2R]
  have h3 : 0 < W.l3L + W.l3R := by linarith [W.hl3L, W.hl3R]
  by_cases hm3 : m3 = 0
  · have hm1 : m1 = 1 := by omega
    have hm2 : m2 = -1 := by omega
    have hlow : (W.l1L + W.l1R) + (W.l2L + W.l2R) ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      simp [hm1, hm2, hm3]
    exact le_trans (min_le_right _ _) (le_trans hlow hle)
  · have hm3_ge : (1 : ℝ) ≤ (|m3| : ℝ) := by exact_mod_cast Int.one_le_abs hm3
    have hlow : W.l3L + W.l3R ≤
        (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) +
          (|m3| : ℝ) * (W.l3L + W.l3R) := by
      have : 0 ≤ (|m1| : ℝ) * (W.l1L + W.l1R) + (|m2| : ℝ) * (W.l2L + W.l2R) := by positivity
      nlinarith
    exact le_trans (min_le_left _ _) (le_trans hlow hle)

/-! ### Section 3: Open geodesic reduction to simple candidates -/

/-- The four simple homotopy classes for a single Boundary 1 interval:
`type0` (`1`), `type1` (`g₁⁻¹`), `type2 n` (`g₁ⁿ g₂⁻¹ g₁⁻ⁿ`), `type3 n` (`g₁ⁿ g₂ g₁⁻¹⁻ⁿ`). -/
inductive SimpleCand
  | type0
  | type1
  | type2 (n : ℤ)
  | type3 (n : ℤ)
  deriving DecidableEq

def simpleWord : SimpleCand → FreeGroup (Fin 2)
  | .type0 => 1
  | .type1 => g1⁻¹
  | .type2 n => g1 ^ n * g2⁻¹ * g1 ^ (-n)
  | .type3 n => g1 ^ n * g2 * g1 ^ (-1 - n)

lemma homologyClass_simpleWord (s : SimpleCand) :
    homologyClass (simpleWord s) = match s with
      | .type0 => (0, 0)
      | .type1 => (-1, 0)
      | .type2 _ => (0, -1)
      | .type3 _ => (-1, 1) := by
  cases s with
  | type0 => exact homologyClass_one
  | type1 => simp [simpleWord, homologyClass_inv, homologyClass_g1]
  | type2 n =>
    simp only [simpleWord, homologyClass_mul, homologyClass_inv, homologyClass_zpow,
      homologyClass_g1, homologyClass_g2]
    ext <;> simp
  | type3 n =>
    simp only [simpleWord, homologyClass_mul, homologyClass_zpow,
      homologyClass_g1, homologyClass_g2]
    ext <;> simp

noncomputable def simpleClosedCost (W : ThreeBoundaryWormhole) : SimpleCand → ℝ
  | .type0 => 0
  | .type1 => cuffMin1 W
  | .type2 _ => cuffMin2 W
  | .type3 _ => cuffMin3 W

noncomputable def chiralPair (l1 l2 l3 ua ub : ℝ) (w : FreeGroup (Fin 2)) : ℝ :=
  symplecticPair (boundaryVec l1 ua)
    (Matrix.mulVec (chiralRho l1 l2 l3 w : Matrix (Fin 2) (Fin 2) ℝ) (boundaryVec l1 ub))

lemma openGeodesicLength_eq_log_chiralPair (W : ThreeBoundaryWormhole)
    (ua ub va vb : ℝ) (w : FreeGroup (Fin 2)) :
    openGeodesicLength W ua ub va vb w =
      Real.log (|chiralPair W.l1L W.l2L W.l3L ua ub w| *
        |chiralPair W.l1R W.l2R W.l3R va vb w|) := by
  simp only [openGeodesicLength, chiralPair, rhoL_eq_chiralRho, rhoR_eq_chiralRho, abs_mul]

lemma chiralPair_g1_zpow_left (l1 l2 l3 ua ub : ℝ) (k : ℤ) (w : FreeGroup (Fin 2)) :
    chiralPair l1 l2 l3 ua ub (g1 ^ k * w) =
      chiralPair l1 l2 l3 (ua + ((-k : ℤ) : ℝ) * (2 * Real.pi)) ub w := by
  unfold chiralPair
  rw [map_mul, map_zpow, chiralRho_g1, Matrix.SpecialLinearGroup.coe_mul, ← Matrix.mulVec_mulVec]
  have hinv := symplecticPair_mulVec ((wormholeGen1 l1) ^ (-k))
    (boundaryVec l1 ua)
    (Matrix.mulVec ((wormholeGen1 l1) ^ k).1
      (Matrix.mulVec (chiralRho l1 l2 l3 w).1 (boundaryVec l1 ub)))
  rw [← hinv, Matrix.mulVec_mulVec, ← Matrix.SpecialLinearGroup.coe_mul,
    ← zpow_add, neg_add_cancel, zpow_zero, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec,
    ← boundaryVec_add_zpow_two_pi]

lemma chiralPair_g1_zpow_right (l1 l2 l3 ua ub : ℝ) (k : ℤ) (w : FreeGroup (Fin 2)) :
    chiralPair l1 l2 l3 ua ub (w * g1 ^ k) =
      chiralPair l1 l2 l3 ua (ub + (k : ℝ) * (2 * Real.pi)) w := by
  unfold chiralPair
  rw [map_mul, map_zpow, chiralRho_g1, Matrix.SpecialLinearGroup.coe_mul, ← Matrix.mulVec_mulVec,
    ← boundaryVec_add_zpow_two_pi]

lemma chiralPair_one {l1 : ℝ} (h1 : 0 < l1) (l2 l3 ua ub : ℝ) :
    chiralPair l1 l2 l3 ua ub 1 =
      (2 * Real.pi / l1) * Real.sinh (l1 * (ub - ua) / (2 * Real.pi)) := by
  unfold chiralPair
  rw [map_one, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec]
  simp only [symplecticPair, boundaryVec, Matrix.cons_val_zero, Matrix.cons_val_one]
  set s := Real.sqrt (2 * Real.pi / l1)
  have hs2 : s * s = 2 * Real.pi / l1 := Real.mul_self_sqrt (by positivity)
  have harg : l1 * (ub - ua) / (2 * Real.pi) =
      l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by ring
  rw [harg, Real.sinh_sub]
  calc
    s * Real.cosh (l1 * ua / (2 * Real.pi)) * (s * Real.sinh (l1 * ub / (2 * Real.pi))) -
        s * Real.sinh (l1 * ua / (2 * Real.pi)) * (s * Real.cosh (l1 * ub / (2 * Real.pi)))
      = (s * s) * (Real.sinh (l1 * ub / (2 * Real.pi)) * Real.cosh (l1 * ua / (2 * Real.pi)) -
          Real.cosh (l1 * ub / (2 * Real.pi)) * Real.sinh (l1 * ua / (2 * Real.pi))) := by ring
    _ = (2 * Real.pi / l1) *
          (Real.sinh (l1 * ub / (2 * Real.pi)) * Real.cosh (l1 * ua / (2 * Real.pi)) -
           Real.cosh (l1 * ub / (2 * Real.pi)) * Real.sinh (l1 * ua / (2 * Real.pi))) := by rw [hs2]

lemma chiralPair_g2 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (ua ub : ℝ) :
    chiralPair l1 l2 l3 ua ub g2 =
      (2 * Real.pi / l1) *
        (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
            Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi)) +
          (Real.cosh l3 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) +
            Real.cosh l2 * Real.cosh (l1 + (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)))) /
              Real.sinh l1) := by
  unfold chiralPair
  rw [chiralRho_g2]
  set s := Real.sqrt (2 * Real.pi / l1)
  have hs2 : s * s = 2 * Real.pi / l1 := Real.mul_self_sqrt (by positivity)
  set θa := l1 * ua / (2 * Real.pi)
  set θb := l1 * ub / (2 * Real.pi)
  set α := boostAlpha l1 l2 l3
  have hexp_p : Real.exp α = Real.cosh α + Real.sinh α := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hexp_m : Real.exp (-α) = Real.cosh α - Real.sinh α := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hsc := sinh_mul_cosh_boostAlpha h1 h2 h3
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  simp only [symplecticPair, boundaryVec, wormholeGen2, Matrix.mulVec, dotProduct, Fin.sum_univ_two,
    Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
  change s * Real.cosh θa *
        (Real.cosh l2 * (s * Real.sinh θb) + Real.exp α * Real.sinh l2 * (s * Real.cosh θb)) -
      s * Real.sinh θa *
        (Real.exp (-α) * Real.sinh l2 * (s * Real.sinh θb) + Real.cosh l2 * (s * Real.cosh θb)) =
    (2 * Real.pi / l1) *
      (Real.sinh l2 * Real.sinh α * Real.cosh (θa + θb) +
        (Real.cosh l3 * Real.cosh (θb - θa) + Real.cosh l2 * Real.cosh (l1 + (θb - θa))) /
          Real.sinh l1)
  have hstep1 :
      s * Real.cosh θa *
          (Real.cosh l2 * (s * Real.sinh θb) + Real.exp α * Real.sinh l2 * (s * Real.cosh θb)) -
        s * Real.sinh θa *
          (Real.exp (-α) * Real.sinh l2 * (s * Real.sinh θb) + Real.cosh l2 * (s * Real.cosh θb)) =
      (s * s) *
        (Real.sinh l2 * Real.sinh α * (Real.cosh θa * Real.cosh θb + Real.sinh θa * Real.sinh θb) +
          (Real.sinh l2 * Real.cosh α) * (Real.cosh θa * Real.cosh θb - Real.sinh θa * Real.sinh θb) +
          Real.cosh l2 * (Real.sinh θb * Real.cosh θa - Real.cosh θb * Real.sinh θa)) := by
    rw [hexp_p, hexp_m]; ring
  rw [hstep1, hs2, ← Real.cosh_add, ← Real.cosh_sub, ← Real.sinh_sub, hsc]
  congr 1
  have hsub : Real.cosh (θa - θb) = Real.cosh (θb - θa) := by
    rw [show θa - θb = -(θb - θa) by ring, Real.cosh_neg]
  rw [hsub, Real.cosh_add l1 (θb - θa)]
  field_simp [hs1]
  ring

lemma chiralPair_g2_inv {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (ua ub : ℝ) :
    chiralPair l1 l2 l3 ua ub g2⁻¹ =
      -((2 * Real.pi / l1) *
        (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
            Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi)) +
          (Real.cosh l3 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) +
            Real.cosh l2 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)))) /
              Real.sinh l1)) := by
  unfold chiralPair
  rw [map_inv, chiralRho_g2, sl2_inv_val]
  set s := Real.sqrt (2 * Real.pi / l1)
  have hs2 : s * s = 2 * Real.pi / l1 := Real.mul_self_sqrt (by positivity)
  set θa := l1 * ua / (2 * Real.pi)
  set θb := l1 * ub / (2 * Real.pi)
  set α := boostAlpha l1 l2 l3
  have hexp_p : Real.exp α = Real.cosh α + Real.sinh α := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hexp_m : Real.exp (-α) = Real.cosh α - Real.sinh α := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hsc := sinh_mul_cosh_boostAlpha h1 h2 h3
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  simp only [symplecticPair, boundaryVec, wormholeGen2, Matrix.mulVec, dotProduct, Fin.sum_univ_two,
    Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
  change s * Real.cosh θa *
        (Real.cosh l2 * (s * Real.sinh θb) + -(Real.exp α * Real.sinh l2) * (s * Real.cosh θb)) -
      s * Real.sinh θa *
        (-(Real.exp (-α) * Real.sinh l2) * (s * Real.sinh θb) + Real.cosh l2 * (s * Real.cosh θb)) =
    -((2 * Real.pi / l1) *
      (Real.sinh l2 * Real.sinh α * Real.cosh (θa + θb) +
        (Real.cosh l3 * Real.cosh (θb - θa) + Real.cosh l2 * Real.cosh (l1 - (θb - θa))) /
          Real.sinh l1))
  have hstep1 :
      s * Real.cosh θa *
          (Real.cosh l2 * (s * Real.sinh θb) + -(Real.exp α * Real.sinh l2) * (s * Real.cosh θb)) -
        s * Real.sinh θa *
          (-(Real.exp (-α) * Real.sinh l2) * (s * Real.sinh θb) + Real.cosh l2 * (s * Real.cosh θb)) =
      -((s * s) *
        (Real.sinh l2 * Real.sinh α * (Real.cosh θa * Real.cosh θb + Real.sinh θa * Real.sinh θb) +
          (Real.sinh l2 * Real.cosh α) * (Real.cosh θa * Real.cosh θb - Real.sinh θa * Real.sinh θb) -
          Real.cosh l2 * (Real.sinh θb * Real.cosh θa - Real.cosh θb * Real.sinh θa))) := by
    rw [hexp_p, hexp_m]; ring
  rw [hstep1, hs2, ← Real.cosh_add, ← Real.cosh_sub, ← Real.sinh_sub, hsc]
  congr 2
  have hsub : Real.cosh (θa - θb) = Real.cosh (θb - θa) := by
    rw [show θa - θb = -(θb - θa) by ring, Real.cosh_neg]
  rw [hsub, Real.cosh_sub l1 (θb - θa)]
  field_simp [hs1]
  ring

/-- Normalized strictly positive chiral open-geodesic factor `Ω` for simple candidates, satisfying
`|chiralPair l1 l2 l3 ua ub (simpleWord s)| = (2π / l1) * chiralOmega l1 l2 l3 ua ub s`. -/
noncomputable def chiralOmega (l1 l2 l3 ua ub : ℝ) : SimpleCand → ℝ
  | .type0 =>
    let θa := l1 * ua / (2 * Real.pi)
    let θb := l1 * ub / (2 * Real.pi)
    Real.sinh (θb - θa)
  | .type1 =>
    let θa := l1 * ua / (2 * Real.pi)
    let θb := l1 * ub / (2 * Real.pi)
    Real.sinh (l1 - (θb - θa))
  | .type2 n =>
    let θa := l1 * ua / (2 * Real.pi)
    let θb := l1 * ub / (2 * Real.pi)
    let Δ := θb - θa
    Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) * Real.cosh (θa + θb - 2 * (n : ℝ) * l1) +
      (Real.cosh l3 * Real.cosh Δ + Real.cosh l2 * Real.cosh (l1 - Δ)) / Real.sinh l1
  | .type3 n =>
    let θa := l1 * ua / (2 * Real.pi)
    let θb := l1 * ub / (2 * Real.pi)
    let Δ := θb - θa
    Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
        Real.cosh (θa + θb - (2 * (n : ℝ) + 1) * l1) +
      (Real.cosh l3 * Real.cosh (l1 - Δ) + Real.cosh l2 * Real.cosh Δ) / Real.sinh l1

lemma chiralOmega_pos {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (hab : ua < ub) (hba : ub < ua + 2 * Real.pi) (s : SimpleCand) :
    0 < chiralOmega l1 l2 l3 ua ub s := by
  have hpi : 0 < 2 * Real.pi := by positivity
  have hΔ_pos : 0 < l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by
    have : l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) = l1 * (ub - ua) / (2 * Real.pi) := by
      ring
    rw [this]; positivity
  have hΔ_lt : l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) < l1 := by
    have : l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) =
        l1 * (ua + 2 * Real.pi - ub) / (2 * Real.pi) := by
      field_simp [ne_of_gt hpi]; ring
    have hpos : 0 < l1 * (ua + 2 * Real.pi - ub) / (2 * Real.pi) := by
      have : 0 < ua + 2 * Real.pi - ub := by linarith
      positivity
    linarith
  cases s with
  | type0 => exact Real.sinh_pos_iff.mpr hΔ_pos
  | type1 => exact Real.sinh_pos_iff.mpr (by linarith)
  | type2 n =>
    simp only [chiralOmega]
    have h1' : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
    have h2' : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
    have ha' : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
    positivity
  | type3 n =>
    simp only [chiralOmega]
    have h1' : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
    have h2' : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
    have ha' : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
    positivity

lemma abs_chiralPair_simpleWord {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (hab : ua < ub) (hba : ub < ua + 2 * Real.pi) (s : SimpleCand) :
    |chiralPair l1 l2 l3 ua ub (simpleWord s)| =
      (2 * Real.pi / l1) * chiralOmega l1 l2 l3 ua ub s := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  have hΩpos := chiralOmega_pos h1 h2 h3 hab hba s
  have hfac_pos : 0 < 2 * Real.pi / l1 := by positivity
  cases s with
  | type0 =>
    rw [simpleWord, chiralPair_one h1]
    have harg : l1 * (ub - ua) / (2 * Real.pi) =
        l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by ring
    rw [harg]
    exact abs_of_pos (mul_pos hfac_pos hΩpos)
  | type1 =>
    have hw : simpleWord .type1 = 1 * g1 ^ (-1 : ℤ) := by simp [simpleWord]
    rw [hw, chiralPair_g1_zpow_right, chiralPair_one h1]
    have harg : l1 * (ub + ((-1 : ℤ) : ℝ) * (2 * Real.pi) - ua) / (2 * Real.pi) =
        -(l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) := by
      simp only [Int.cast_neg, Int.cast_one]; field_simp [hpi]; ring
    rw [harg, Real.sinh_neg, mul_neg, abs_neg]
    exact abs_of_pos (mul_pos hfac_pos hΩpos)
  | type2 n =>
    simp only [simpleWord]
    rw [mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2_inv h1 h2 h3]
    have hsum : l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
        l1 * (ub + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1 := by
      simp only [Int.cast_neg]; field_simp [hpi]; ring
    have hdiff : l1 * (ub + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
        l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
        l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by
      simp only [Int.cast_neg]; field_simp [hpi]; ring
    rw [hsum, hdiff, abs_neg]
    exact abs_of_pos (mul_pos hfac_pos hΩpos)
  | type3 n =>
    simp only [simpleWord]
    rw [mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2 h1 h2 h3]
    have hsum : l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
        l1 * (ub + ((-1 - n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1 := by
      simp only [Int.cast_sub, Int.cast_neg, Int.cast_one]; field_simp [hpi]; ring
    have hdiff : l1 * (ub + ((-1 - n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
        l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
        -(l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) := by
      simp only [Int.cast_sub, Int.cast_neg, Int.cast_one]; field_simp [hpi]; ring
    have hadd : l1 + -(l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) =
        l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by ring
    rw [hsum, hdiff, Real.cosh_neg, hadd]
    exact abs_of_pos (mul_pos hfac_pos hΩpos)

noncomputable def simpleArea (W : ThreeBoundaryWormhole)
    (ua ub va vb : ℝ) (s : SimpleCand) : ℝ :=
  Real.log ((2 * Real.pi / W.l1L) * chiralOmega W.l1L W.l2L W.l3L ua ub s) +
    Real.log ((2 * Real.pi / W.l1R) * chiralOmega W.l1R W.l2R W.l3R va vb s) +
    simpleClosedCost W s

lemma openGeodesicLength_simpleWord (W : ThreeBoundaryWormhole)
    {ua ub va vb : ℝ} (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi) (s : SimpleCand) :
    openGeodesicLength W ua ub va vb (simpleWord s) =
      Real.log ((2 * Real.pi / W.l1L) * chiralOmega W.l1L W.l2L W.l3L ua ub s) +
        Real.log ((2 * Real.pi / W.l1R) * chiralOmega W.l1R W.l2R W.l3R va vb s) := by
  rw [openGeodesicLength_eq_log_chiralPair,
    abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba s,
    abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv s]
  have hL : 0 < (2 * Real.pi / W.l1L) * chiralOmega W.l1L W.l2L W.l3L ua ub s :=
    mul_pos (by have := W.hl1L; positivity) (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba s)
  have hR : 0 < (2 * Real.pi / W.l1R) * chiralOmega W.l1R W.l2R W.l3R va vb s :=
    mul_pos (by have := W.hl1R; positivity) (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv s)
  exact Real.log_mul (ne_of_gt hL) (ne_of_gt hR)

/-- Every `SimpleCand` is realized by an actual homologous `IntervalCandidate` of the exact same area. -/
lemma exists_intervalCand_of_simple (W : ThreeBoundaryWormhole)
    {ua ub va vb : ℝ} (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi) (s : SimpleCand) :
    ∃ c : IntervalCandidate,
      intervalCandidateArea W ua ub va vb c = simpleArea W ua ub va vb s := by
  cases s with
  | type0 =>
    refine ⟨⟨simpleWord .type0, [], ?_⟩, ?_⟩
    · simp [homologyClass_simpleWord]
    · simp [intervalCandidateArea, simpleArea, simpleClosedCost,
        openGeodesicLength_simpleWord W hab hba hvb hbv .type0]
  | type1 =>
    by_cases h : W.l1L + W.l1R ≤ (W.l2L + W.l2R) + (W.l3L + W.l3R)
    · refine ⟨⟨simpleWord .type1, [g1], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g1]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin1,
          openGeodesicLength_simpleWord W hab hba hvb hbv .type1, List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g1, min_eq_left h]
    · refine ⟨⟨simpleWord .type1, [g2, g3], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g2, homologyClass_g3]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin1,
          openGeodesicLength_simpleWord W hab hba hvb hbv .type1, List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g2, closedGeodesicLength_g3,
          min_eq_right (le_of_not_ge h)]
  | type2 n =>
    by_cases h : W.l2L + W.l2R ≤ (W.l1L + W.l1R) + (W.l3L + W.l3R)
    · refine ⟨⟨simpleWord (.type2 n), [g2], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g2]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin2,
          openGeodesicLength_simpleWord W hab hba hvb hbv (.type2 n), List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g2, min_eq_left h]
    · refine ⟨⟨simpleWord (.type2 n), [g1, g3⁻¹], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g1, homologyClass_inv, homologyClass_g3]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin2,
          openGeodesicLength_simpleWord W hab hba hvb hbv (.type2 n), List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g1, closedGeodesicLength_inv,
          closedGeodesicLength_g3, min_eq_right (le_of_not_ge h)]
  | type3 n =>
    by_cases h : W.l3L + W.l3R ≤ (W.l1L + W.l1R) + (W.l2L + W.l2R)
    · refine ⟨⟨simpleWord (.type3 n), [g3], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g3]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin3,
          openGeodesicLength_simpleWord W hab hba hvb hbv (.type3 n), List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g3, min_eq_left h]
    · refine ⟨⟨simpleWord (.type3 n), [g1, g2⁻¹], ?_⟩, ?_⟩
      · simp [homologyClass_simpleWord, homologyClass_g1, homologyClass_inv, homologyClass_g2]
      · simp only [intervalCandidateArea, simpleArea, simpleClosedCost, cuffMin3,
          openGeodesicLength_simpleWord W hab hba hvb hbv (.type3 n), List.map_cons, List.map_nil,
          List.sum_cons, List.sum_nil, add_zero, closedGeodesicLength_g1, closedGeodesicLength_inv,
          closedGeodesicLength_g2, min_eq_right (le_of_not_ge h)]

lemma simpleArea_le_of_simpleWord (W : ThreeBoundaryWormhole)
    {ua ub va vb : ℝ} (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi)
    (c : IntervalCandidate) (s : SimpleCand) (hw : c.openWord = simpleWord s) :
    simpleArea W ua ub va vb s ≤ intervalCandidateArea W ua ub va vb c := by
  unfold intervalCandidateArea simpleArea
  rw [hw, openGeodesicLength_simpleWord W hab hba hvb hbv s]
  have hhom := c.homologous
  rw [hw, homologyClass_simpleWord] at hhom
  have hcl : simpleClosedCost W s ≤ (c.closedLoops.map (closedGeodesicLength W)).sum := by
    cases s with
    | type0 => exact closedLoops_ge_zero W c.closedLoops
    | type1 =>
      apply closedLoops_ge_cuffMin1 W c.closedLoops
      have h1 := (Prod.ext_iff.mp hhom).1
      have h2 := (Prod.ext_iff.mp hhom).2
      ext <;> dsimp at h1 h2 ⊢ <;> omega
    | type2 n =>
      apply closedLoops_ge_cuffMin2 W c.closedLoops
      have h1 := (Prod.ext_iff.mp hhom).1
      have h2 := (Prod.ext_iff.mp hhom).2
      ext <;> dsimp at h1 h2 ⊢ <;> omega
    | type3 n =>
      apply closedLoops_ge_cuffMin3 W c.closedLoops
      have h1 := (Prod.ext_iff.mp hhom).1
      have h2 := (Prod.ext_iff.mp hhom).2
      ext <;> dsimp at h1 h2 ⊢ <;> omega
  linarith

/-! #### Wrapped-geodesic elementary inequalities and `r = 0, 1` reductions -/

lemma sinh_add_gt_exp_mul_sinh {x y : ℝ} (hy : 0 < y) :
    Real.exp y * Real.sinh x < Real.sinh (x + y) := by
  rw [Real.sinh_eq, Real.sinh_eq]
  have h1 : Real.exp y * Real.exp x = Real.exp (x + y) := by rw [← Real.exp_add, add_comm]
  have h2 : Real.exp (-(x + y)) < Real.exp (y - x) := by
    apply Real.exp_lt_exp.mpr; linarith
  have h3 : Real.exp y * Real.exp (-x) = Real.exp (y - x) := by rw [← Real.exp_add]; ring_nf
  have hmul : Real.exp y * ((Real.exp x - Real.exp (-x)) / 2) =
      (Real.exp (x + y) - Real.exp (y - x)) / 2 := by
    rw [← h1, ← h3]; ring
  rw [hmul]
  linarith

lemma cosh_mul_cosh_div_sinh_gt {l1 lc δ : ℝ} (h1 : 0 < l1) (p : ℕ) (_hp : 1 ≤ p) :
    Real.exp (lc + ((p : ℝ) - 1) * l1) * Real.sinh δ <
      Real.cosh lc * Real.cosh (δ + (p : ℝ) * l1) / Real.sinh l1 := by
  have hs1_pos : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hs1_lt : Real.sinh l1 < Real.exp l1 / 2 := by
    rw [Real.sinh_eq]; linarith [Real.exp_pos (-l1)]
  have hc_gt : Real.exp lc / 2 < Real.cosh lc := by
    rw [Real.cosh_eq]; linarith [Real.exp_pos (-lc)]
  have hd_gt : Real.exp (δ + (p : ℝ) * l1) / 2 < Real.cosh (δ + (p : ℝ) * l1) := by
    rw [Real.cosh_eq]; linarith [Real.exp_pos (-(δ + (p : ℝ) * l1))]
  have hsd_lt : Real.sinh δ < Real.exp δ / 2 := by
    rw [Real.sinh_eq]; linarith [Real.exp_pos (-δ)]
  have hnum : (Real.exp lc / 2) * (Real.exp (δ + (p : ℝ) * l1) / 2) <
      Real.cosh lc * Real.cosh (δ + (p : ℝ) * l1) :=
    mul_lt_mul'' hc_gt hd_gt (by positivity) (by positivity)
  have hfrac : (Real.exp lc / 2) * (Real.exp (δ + (p : ℝ) * l1) / 2) / (Real.exp l1 / 2) <
      Real.cosh lc * Real.cosh (δ + (p : ℝ) * l1) / Real.sinh l1 := by
    calc
      (Real.exp lc / 2) * (Real.exp (δ + (p : ℝ) * l1) / 2) / (Real.exp l1 / 2)
        < Real.cosh lc * Real.cosh (δ + (p : ℝ) * l1) / (Real.exp l1 / 2) :=
          div_lt_div_of_pos_right hnum (by positivity)
      _ < Real.cosh lc * Real.cosh (δ + (p : ℝ) * l1) / Real.sinh l1 :=
          div_lt_div_of_pos_left (by positivity) hs1_pos hs1_lt
  have hexp_eq :
      (Real.exp lc / 2) * (Real.exp (δ + (p : ℝ) * l1) / 2) / (Real.exp l1 / 2) =
        Real.exp (lc + ((p : ℝ) - 1) * l1) * (Real.exp δ / 2) := by
    have hre : Real.exp lc * Real.exp (δ + (p : ℝ) * l1) =
        Real.exp (lc + ((p : ℝ) - 1) * l1) * Real.exp δ * Real.exp l1 := by
      rw [← Real.exp_add, ← Real.exp_add, ← Real.exp_add]; congr 1; ring
    have he1 : Real.exp l1 ≠ 0 := ne_of_gt (Real.exp_pos l1)
    calc
      (Real.exp lc / 2) * (Real.exp (δ + (p : ℝ) * l1) / 2) / (Real.exp l1 / 2)
        = (Real.exp lc * Real.exp (δ + (p : ℝ) * l1)) / (2 * Real.exp l1) := by ring
      _ = (Real.exp (lc + ((p : ℝ) - 1) * l1) * Real.exp δ * Real.exp l1) / (2 * Real.exp l1) := by
          rw [hre]
      _ = Real.exp (lc + ((p : ℝ) - 1) * l1) * (Real.exp δ / 2) := by
          field_simp [he1]
  rw [hexp_eq] at hfrac
  have hlow : Real.exp (lc + ((p : ℝ) - 1) * l1) * Real.sinh δ <
      Real.exp (lc + ((p : ℝ) - 1) * l1) * (Real.exp δ / 2) :=
    mul_lt_mul_of_pos_left hsd_lt (Real.exp_pos _)
  linarith

/-- Helper: if `w` beats `w'` by `exp(costL)` in L and `exp(costR)` in R, and `extra` is a list of
closed loops compensating the homology difference with total length `costL + costR`, then we can
replace `c` by a strictly better `IntervalCandidate` with `openWord = w'`. -/
lemma peel_candidate (W : ThreeBoundaryWormhole) {ua ub va vb : ℝ}
    (c : IntervalCandidate) (w' : FreeGroup (Fin 2)) (extra : List (FreeGroup (Fin 2)))
    (costL costR : ℝ)
    (hhom : homologyClass w' + (extra.map homologyClass).sum = homologyClass c.openWord)
    (hclosed : (extra.map (closedGeodesicLength W)).sum = costL + costR)
    (hposL : 0 < |chiralPair W.l1L W.l2L W.l3L ua ub w'|)
    (hposR : 0 < |chiralPair W.l1R W.l2R W.l3R va vb w'|)
    (hL : Real.exp costL * |chiralPair W.l1L W.l2L W.l3L ua ub w'| ≤
            |chiralPair W.l1L W.l2L W.l3L ua ub c.openWord|)
    (hR : Real.exp costR * |chiralPair W.l1R W.l2R W.l3R va vb w'| ≤
            |chiralPair W.l1R W.l2R W.l3R va vb c.openWord|) :
    ∃ c' : IntervalCandidate,
      c'.openWord = w' ∧
      intervalCandidateArea W ua ub va vb c' ≤ intervalCandidateArea W ua ub va vb c := by
  refine ⟨⟨w', extra ++ c.closedLoops, ?_⟩, rfl, ?_⟩
  · rw [List.map_append, List.sum_append, ← add_assoc, hhom, c.homologous]
  · simp only [intervalCandidateArea, List.map_append, List.sum_append, hclosed,
      openGeodesicLength_eq_log_chiralPair]
    have hprod_pos :
        0 < (Real.exp costL * |chiralPair W.l1L W.l2L W.l3L ua ub w'|) *
            (Real.exp costR * |chiralPair W.l1R W.l2R W.l3R va vb w'|) := by positivity
    have hprod_le :
        (Real.exp costL * |chiralPair W.l1L W.l2L W.l3L ua ub w'|) *
          (Real.exp costR * |chiralPair W.l1R W.l2R W.l3R va vb w'|) ≤
        |chiralPair W.l1L W.l2L W.l3L ua ub c.openWord| *
          |chiralPair W.l1R W.l2R W.l3R va vb c.openWord| :=
      mul_le_mul hL hR (by positivity) (by positivity)
    have hlog := Real.log_le_log hprod_pos hprod_le
    have hsplit :
        Real.log ((Real.exp costL * |chiralPair W.l1L W.l2L W.l3L ua ub w'|) *
            (Real.exp costR * |chiralPair W.l1R W.l2R W.l3R va vb w'|)) =
          costL + costR +
            Real.log (|chiralPair W.l1L W.l2L W.l3L ua ub w'| *
              |chiralPair W.l1R W.l2R W.l3R va vb w'|) := by
      have hre : (Real.exp costL * |chiralPair W.l1L W.l2L W.l3L ua ub w'|) *
          (Real.exp costR * |chiralPair W.l1R W.l2R W.l3R va vb w'|) =
          Real.exp (costL + costR) *
            (|chiralPair W.l1L W.l2L W.l3L ua ub w'| *
              |chiralPair W.l1R W.l2R W.l3R va vb w'|) := by
        rw [Real.exp_add]; ring
      rw [hre, Real.log_mul (ne_of_gt (Real.exp_pos _)) (ne_of_gt (mul_pos hposL hposR)),
        Real.log_exp]
    linarith

lemma list_replicate_hom (z : FreeGroup (Fin 2)) (p : ℕ) :
    ((List.replicate p z).map homologyClass).sum = (p : ℤ) • homologyClass z := by
  induction p with
  | zero => simp
  | succ p ih =>
    simp only [List.replicate_succ, List.map_cons, List.sum_cons, ih, Nat.cast_add, Nat.cast_one,
      add_zsmul, one_zsmul, add_comm]

lemma list_replicate_closedLen (W : ThreeBoundaryWormhole) (z : FreeGroup (Fin 2)) (p : ℕ) :
    ((List.replicate p z).map (closedGeodesicLength W)).sum =
      (p : ℝ) * closedGeodesicLength W z := by
  induction p with
  | zero => simp
  | succ p ih =>
    simp only [List.replicate_succ, List.map_cons, List.sum_cons, ih, Nat.cast_add, Nat.cast_one]
    ring

/-- Reduction for `r = 0`: every `IntervalCandidate` with `openWord = g1^m` reduces to `type0` or `type1`. -/
lemma reduce_r0 (W : ThreeBoundaryWormhole) {ua ub va vb : ℝ}
    (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi)
    (c : IntervalCandidate) (m : ℤ) (hw : c.openWord = g1 ^ m) :
    ∃ s : SimpleCand, simpleArea W ua ub va vb s ≤ intervalCandidateArea W ua ub va vb c := by
  by_cases hm0 : m = 0
  · refine ⟨.type0, simpleArea_le_of_simpleWord W hab hba hvb hbv c .type0 ?_⟩
    rw [hw, hm0]; simp [simpleWord]
  · by_cases hm1 : m = -1
    · refine ⟨.type1, simpleArea_le_of_simpleWord W hab hba hvb hbv c .type1 ?_⟩
      rw [hw, hm1]; simp [simpleWord]
    · by_cases hpos : 0 < m
      · set p : ℕ := m.toNat
        have hp_eq : (p : ℤ) = m := Int.toNat_of_nonneg (le_of_lt hpos)
        have hp_pos : 0 < p := by omega
        have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
            a < b → b < a + 2 * Real.pi →
            Real.exp ((p : ℝ) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type0)| ≤
              |chiralPair l1 l2 l3 a b (g1 ^ m)| := by
          intro l1 l2 l3 a b h1 h2 h3 ha hb
          rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type0]
          have h1m : g1 ^ m = 1 * g1 ^ m := (one_mul _).symm
          rw [h1m, chiralPair_g1_zpow_right, chiralPair_one h1]
          have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
          have harg : l1 * (b + (m : ℝ) * (2 * Real.pi) - a) / (2 * Real.pi) =
              (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)) + (p : ℝ) * l1 := by
            have hmR : (m : ℝ) = (p : ℝ) := by exact_mod_cast hp_eq.symm
            rw [hmR]; field_simp [hpi]; ring
          rw [harg]
          have hΔ : 0 < l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi) := by
            have : l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi) =
                l1 * (b - a) / (2 * Real.pi) := by ring
            rw [this]; positivity
          have hpl : 0 < (p : ℝ) * l1 := by positivity
          have hsinh_pos : 0 < Real.sinh ((l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)) +
              (p : ℝ) * l1) := Real.sinh_pos_iff.mpr (by linarith)
          rw [abs_of_pos (mul_pos (by positivity) hsinh_pos)]
          have hgt := sinh_add_gt_exp_mul_sinh (x := l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)) hpl
          dsimp [chiralOmega]
          have hfac : 0 < 2 * Real.pi / l1 := by positivity
          have : Real.exp ((p : ℝ) * l1) * ((2 * Real.pi / l1) *
              Real.sinh (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi))) =
              (2 * Real.pi / l1) * (Real.exp ((p : ℝ) * l1) *
              Real.sinh (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi))) := by ring
          rw [this]
          exact mul_le_mul_of_nonneg_left (le_of_lt hgt) (le_of_lt hfac)
        obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type0) (List.replicate p g1)
          ((p : ℝ) * W.l1L) ((p : ℝ) * W.l1R)
          (by rw [hw, homologyClass_simpleWord, list_replicate_hom, homologyClass_zpow,
                homologyClass_g1, hp_eq]; ext <;> simp)
          (by rw [list_replicate_closedLen, closedGeodesicLength_g1]; ring)
          (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type0]
              exact mul_pos (by have := W.hl1L; positivity)
                (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type0))
          (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type0]
              exact mul_pos (by have := W.hl1R; positivity)
                (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type0))
          (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
          (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
        exact ⟨.type0, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type0 hc'w) hc'le⟩
      · -- m ≤ -2
        have hm_le : m ≤ -2 := by omega
        set p : ℕ := (-m - 1).toNat
        have hp_eq : (p : ℤ) = -m - 1 := Int.toNat_of_nonneg (by omega)
        have hp_pos : 0 < p := by omega
        have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
            a < b → b < a + 2 * Real.pi →
            Real.exp ((p : ℝ) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type1)| ≤
              |chiralPair l1 l2 l3 a b (g1 ^ m)| := by
          intro l1 l2 l3 a b h1 h2 h3 ha hb
          rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type1]
          have h1m : g1 ^ m = 1 * g1 ^ m := (one_mul _).symm
          rw [h1m, chiralPair_g1_zpow_right, chiralPair_one h1]
          have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
          have harg : l1 * (b + (m : ℝ) * (2 * Real.pi) - a) / (2 * Real.pi) =
              -((l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi))) + (p : ℝ) * l1) := by
            have hmR : (m : ℝ) = -((p : ℝ) + 1) := by
              have : m = -((p : ℤ) + 1) := by omega
              exact_mod_cast this
            rw [hmR]; field_simp [hpi]; ring
          rw [harg, Real.sinh_neg, mul_neg, abs_neg]
          have hΔ' : 0 < l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)) := by
            have : l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)) =
                l1 * (a + 2 * Real.pi - b) / (2 * Real.pi) := by field_simp [hpi]; ring
            rw [this]; have : 0 < a + 2 * Real.pi - b := by linarith
            positivity
          have hpl : 0 < (p : ℝ) * l1 := by positivity
          have hsinh_pos : 0 < Real.sinh ((l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi))) +
              (p : ℝ) * l1) := Real.sinh_pos_iff.mpr (by linarith)
          rw [abs_of_pos (mul_pos (by positivity) hsinh_pos)]
          have hgt := sinh_add_gt_exp_mul_sinh
            (x := l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi))) hpl
          dsimp [chiralOmega]
          have hfac : 0 < 2 * Real.pi / l1 := by positivity
          have : Real.exp ((p : ℝ) * l1) * ((2 * Real.pi / l1) *
              Real.sinh (l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)))) =
              (2 * Real.pi / l1) * (Real.exp ((p : ℝ) * l1) *
              Real.sinh (l1 - (l1 * b / (2 * Real.pi) - l1 * a / (2 * Real.pi)))) := by ring
          rw [this]
          exact mul_le_mul_of_nonneg_left (le_of_lt hgt) (le_of_lt hfac)
        obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type1) (List.replicate p g1⁻¹)
          ((p : ℝ) * W.l1L) ((p : ℝ) * W.l1R)
          (by rw [hw, homologyClass_simpleWord, list_replicate_hom, homologyClass_inv,
                homologyClass_zpow, homologyClass_g1]
              ext <;> (simp; try omega))
          (by rw [list_replicate_closedLen, closedGeodesicLength_inv, closedGeodesicLength_g1]; ring)
          (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type1]
              exact mul_pos (by have := W.hl1L; positivity)
                (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type1))
          (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type1]
              exact mul_pos (by have := W.hl1R; positivity)
                (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type1))
          (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
          (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
        exact ⟨.type1, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type1 hc'w) hc'le⟩

/-- Reduction for `r = 1` with `g₂⁻¹`: `openWord = g1^n * g2⁻¹ * g1^k` reduces to `type2 n`,
`type0`, or `type1`. -/
lemma reduce_r1_inv (W : ThreeBoundaryWormhole) {ua ub va vb : ℝ}
    (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi)
    (c : IntervalCandidate) (n k : ℤ) (hw : c.openWord = g1 ^ n * g2⁻¹ * g1 ^ k) :
    ∃ s : SimpleCand, simpleArea W ua ub va vb s ≤ intervalCandidateArea W ua ub va vb c := by
  by_cases hm0 : k + n = 0
  · refine ⟨.type2 n, simpleArea_le_of_simpleWord W hab hba hvb hbv c (.type2 n) ?_⟩
    rw [hw]; simp only [simpleWord]; congr 2; omega
  · by_cases hpos : 0 < k + n
    · set p : ℕ := (k + n).toNat
      have hp_eq : (p : ℤ) = k + n := Int.toNat_of_nonneg (le_of_lt hpos)
      have hp_ge : 1 ≤ p := by omega
      have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
          a < b → b < a + 2 * Real.pi →
          Real.exp (l3 + ((p : ℝ) - 1) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type0)| ≤
            |chiralPair l1 l2 l3 a b (g1 ^ n * g2⁻¹ * g1 ^ k)| := by
        intro l1 l2 l3 a b h1 h2 h3 ha hb
        rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type0,
          mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2_inv h1 h2 h3,
          abs_neg]
        have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
        set θa := l1 * a / (2 * Real.pi)
        set θb := l1 * b / (2 * Real.pi)
        set Δ := θb - θa
        have hdiff : l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
            l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
            Δ + (p : ℝ) * l1 := by
          have hpR : (p : ℝ) = (k : ℝ) + (n : ℝ) := by exact_mod_cast hp_eq
          rw [hpR]; simp only [Int.cast_neg]; dsimp [Δ, θa, θb]; field_simp [hpi]; ring
        rw [hdiff]
        have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
        have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
        have hsa : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
        have hinner_pos : 0 <
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 * Real.cosh (Δ + (p : ℝ) * l1) +
              Real.cosh l2 * Real.cosh (l1 - (Δ + (p : ℝ) * l1))) / Real.sinh l1 := by
          positivity
        rw [abs_of_pos (mul_pos (by positivity) hinner_pos)]
        have hgt := cosh_mul_cosh_div_sinh_gt (lc := l3) (δ := Δ) h1 p hp_ge
        have hdrop : Real.cosh l3 * Real.cosh (Δ + (p : ℝ) * l1) / Real.sinh l1 ≤
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 * Real.cosh (Δ + (p : ℝ) * l1) +
              Real.cosh l2 * Real.cosh (l1 - (Δ + (p : ℝ) * l1))) / Real.sinh l1 := by
          have h1' : 0 ≤ Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) := by positivity
          have h2' : 0 ≤ Real.cosh l2 * Real.cosh (l1 - (Δ + (p : ℝ) * l1)) / Real.sinh l1 := by
            positivity
          rw [add_div]; linarith
        dsimp [chiralOmega]
        have hfac : 0 < 2 * Real.pi / l1 := by positivity
        have : Real.exp (l3 + ((p : ℝ) - 1) * l1) * ((2 * Real.pi / l1) * Real.sinh Δ) =
            (2 * Real.pi / l1) * (Real.exp (l3 + ((p : ℝ) - 1) * l1) * Real.sinh Δ) := by ring
        rw [this]
        exact mul_le_mul_of_nonneg_left (le_trans (le_of_lt hgt) hdrop) (le_of_lt hfac)
      obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type0)
        (g3 :: List.replicate (p - 1) g1)
        (W.l3L + ((p : ℝ) - 1) * W.l1L) (W.l3R + ((p : ℝ) - 1) * W.l1R)
        (by rw [hw, homologyClass_simpleWord, List.map_cons, List.sum_cons, list_replicate_hom,
              homologyClass_g3, homologyClass_g1, homologyClass_mul, homologyClass_mul,
              homologyClass_inv, homologyClass_zpow, homologyClass_zpow,
              homologyClass_g1, homologyClass_g2]
            ext <;> (simp; try omega))
        (by rw [List.map_cons, List.sum_cons, list_replicate_closedLen,
              closedGeodesicLength_g3, closedGeodesicLength_g1, Nat.cast_sub hp_ge, Nat.cast_one]
            ring)
        (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type0]
            exact mul_pos (by have := W.hl1L; positivity)
              (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type0))
        (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type0]
            exact mul_pos (by have := W.hl1R; positivity)
              (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type0))
        (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
        (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
      exact ⟨.type0, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type0 hc'w) hc'le⟩
    · -- k + n ≤ -1
      set p : ℕ := (-(k + n)).toNat
      have hp_eq : (p : ℤ) = -(k + n) := Int.toNat_of_nonneg (by omega)
      have hp_ge : 1 ≤ p := by omega
      have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
          a < b → b < a + 2 * Real.pi →
          Real.exp (l2 + ((p : ℝ) - 1) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type1)| ≤
            |chiralPair l1 l2 l3 a b (g1 ^ n * g2⁻¹ * g1 ^ k)| := by
        intro l1 l2 l3 a b h1 h2 h3 ha hb
        rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type1,
          mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2_inv h1 h2 h3,
          abs_neg]
        have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
        set θa := l1 * a / (2 * Real.pi)
        set θb := l1 * b / (2 * Real.pi)
        set Δ := θb - θa
        have hdiff : l1 - (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
            l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) =
            (l1 - Δ) + (p : ℝ) * l1 := by
          have hpR : (p : ℝ) = -((k : ℝ) + (n : ℝ)) := by exact_mod_cast hp_eq
          rw [hpR]; simp only [Int.cast_neg]; dsimp [Δ, θa, θb]; field_simp [hpi]; ring
        rw [hdiff]
        have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
        have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
        have hsa : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
        have hinner_pos : 0 <
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 *
                Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                  l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
              Real.cosh l2 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1)) / Real.sinh l1 := by
          positivity
        rw [abs_of_pos (mul_pos (by positivity) hinner_pos)]
        have hgt := cosh_mul_cosh_div_sinh_gt (lc := l2) (δ := l1 - Δ) h1 p hp_ge
        have hdrop : Real.cosh l2 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1) / Real.sinh l1 ≤
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 *
                Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                  l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
              Real.cosh l2 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1)) / Real.sinh l1 := by
          have h1' : 0 ≤ Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) := by positivity
          have h2' : 0 ≤ Real.cosh l3 *
              Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) / Real.sinh l1 := by
            positivity
          rw [add_div]; linarith
        dsimp [chiralOmega]
        have hfac : 0 < 2 * Real.pi / l1 := by positivity
        have : Real.exp (l2 + ((p : ℝ) - 1) * l1) * ((2 * Real.pi / l1) * Real.sinh (l1 - Δ)) =
            (2 * Real.pi / l1) * (Real.exp (l2 + ((p : ℝ) - 1) * l1) * Real.sinh (l1 - Δ)) := by ring
        rw [this]
        exact mul_le_mul_of_nonneg_left (le_trans (le_of_lt hgt) hdrop) (le_of_lt hfac)
      obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type1)
        (g2⁻¹ :: List.replicate (p - 1) g1⁻¹)
        (W.l2L + ((p : ℝ) - 1) * W.l1L) (W.l2R + ((p : ℝ) - 1) * W.l1R)
        (by rw [hw, homologyClass_simpleWord, List.map_cons, List.sum_cons, list_replicate_hom,
              homologyClass_inv, homologyClass_inv, homologyClass_g1, homologyClass_g2,
              homologyClass_mul, homologyClass_mul, homologyClass_inv,
              homologyClass_zpow, homologyClass_zpow, homologyClass_g1, homologyClass_g2]
            ext <;> (simp; try omega))
        (by rw [List.map_cons, List.sum_cons, list_replicate_closedLen,
              closedGeodesicLength_inv, closedGeodesicLength_inv,
              closedGeodesicLength_g2, closedGeodesicLength_g1, Nat.cast_sub hp_ge, Nat.cast_one]
            ring)
        (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type1]
            exact mul_pos (by have := W.hl1L; positivity)
              (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type1))
        (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type1]
            exact mul_pos (by have := W.hl1R; positivity)
              (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type1))
        (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
        (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
      exact ⟨.type1, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type1 hc'w) hc'le⟩

/-- Reduction for `r = 1` with `g₂`: `openWord = g1^n * g2 * g1^k` reduces to `type3 n`,
`type0`, or `type1`. -/
lemma reduce_r1_pos (W : ThreeBoundaryWormhole) {ua ub va vb : ℝ}
    (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi)
    (c : IntervalCandidate) (n k : ℤ) (hw : c.openWord = g1 ^ n * g2 * g1 ^ k) :
    ∃ s : SimpleCand, simpleArea W ua ub va vb s ≤ intervalCandidateArea W ua ub va vb c := by
  by_cases hm1 : k + n = -1
  · refine ⟨.type3 n, simpleArea_le_of_simpleWord W hab hba hvb hbv c (.type3 n) ?_⟩
    rw [hw]; simp only [simpleWord]; congr 2; omega
  · by_cases hnn : 0 ≤ k + n
    · set p : ℕ := (k + n + 1).toNat
      have hp_eq : (p : ℤ) = k + n + 1 := Int.toNat_of_nonneg (by omega)
      have hp_ge : 1 ≤ p := by omega
      have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
          a < b → b < a + 2 * Real.pi →
          Real.exp (l2 + ((p : ℝ) - 1) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type0)| ≤
            |chiralPair l1 l2 l3 a b (g1 ^ n * g2 * g1 ^ k)| := by
        intro l1 l2 l3 a b h1 h2 h3 ha hb
        rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type0,
          mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2 h1 h2 h3]
        have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
        set θa := l1 * a / (2 * Real.pi)
        set θb := l1 * b / (2 * Real.pi)
        set Δ := θb - θa
        have hdiff : l1 + (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
            l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) =
            Δ + (p : ℝ) * l1 := by
          have hpR : (p : ℝ) = (k : ℝ) + (n : ℝ) + 1 := by exact_mod_cast hp_eq
          rw [hpR]; simp only [Int.cast_neg]; dsimp [Δ, θa, θb]; field_simp [hpi]; ring
        rw [hdiff]
        have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
        have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
        have hsa : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
        have hinner_pos : 0 <
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 *
                Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                  l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
              Real.cosh l2 * Real.cosh (Δ + (p : ℝ) * l1)) / Real.sinh l1 := by
          positivity
        rw [abs_of_pos (mul_pos (by positivity) hinner_pos)]
        have hgt := cosh_mul_cosh_div_sinh_gt (lc := l2) (δ := Δ) h1 p hp_ge
        have hdrop : Real.cosh l2 * Real.cosh (Δ + (p : ℝ) * l1) / Real.sinh l1 ≤
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 *
                Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                  l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
              Real.cosh l2 * Real.cosh (Δ + (p : ℝ) * l1)) / Real.sinh l1 := by
          have h1' : 0 ≤ Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) := by positivity
          have h2' : 0 ≤ Real.cosh l3 *
              Real.cosh (l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
                l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) / Real.sinh l1 := by
            positivity
          rw [add_div]; linarith
        dsimp [chiralOmega]
        have hfac : 0 < 2 * Real.pi / l1 := by positivity
        have : Real.exp (l2 + ((p : ℝ) - 1) * l1) * ((2 * Real.pi / l1) * Real.sinh Δ) =
            (2 * Real.pi / l1) * (Real.exp (l2 + ((p : ℝ) - 1) * l1) * Real.sinh Δ) := by ring
        rw [this]
        exact mul_le_mul_of_nonneg_left (le_trans (le_of_lt hgt) hdrop) (le_of_lt hfac)
      obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type0)
        (g2 :: List.replicate (p - 1) g1)
        (W.l2L + ((p : ℝ) - 1) * W.l1L) (W.l2R + ((p : ℝ) - 1) * W.l1R)
        (by rw [hw, homologyClass_simpleWord, List.map_cons, List.sum_cons, list_replicate_hom,
              homologyClass_g2, homologyClass_g1, homologyClass_mul, homologyClass_mul,
              homologyClass_zpow, homologyClass_zpow, homologyClass_g1, homologyClass_g2]
            ext <;> (simp; try omega))
        (by rw [List.map_cons, List.sum_cons, list_replicate_closedLen,
              closedGeodesicLength_g2, closedGeodesicLength_g1, Nat.cast_sub hp_ge, Nat.cast_one]
            ring)
        (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type0]
            exact mul_pos (by have := W.hl1L; positivity)
              (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type0))
        (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type0]
            exact mul_pos (by have := W.hl1R; positivity)
              (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type0))
        (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
        (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
      exact ⟨.type0, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type0 hc'w) hc'le⟩
    · -- k + n ≤ -2
      set p : ℕ := (-(k + n) - 1).toNat
      have hp_eq : (p : ℤ) = -(k + n) - 1 := Int.toNat_of_nonneg (by omega)
      have hp_ge : 1 ≤ p := by omega
      have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
          a < b → b < a + 2 * Real.pi →
          Real.exp (l3 + ((p : ℝ) - 1) * l1) * |chiralPair l1 l2 l3 a b (simpleWord .type1)| ≤
            |chiralPair l1 l2 l3 a b (g1 ^ n * g2 * g1 ^ k)| := by
        intro l1 l2 l3 a b h1 h2 h3 ha hb
        rw [abs_chiralPair_simpleWord h1 h2 h3 ha hb .type1,
          mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2 h1 h2 h3]
        have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
        set θa := l1 * a / (2 * Real.pi)
        set θb := l1 * b / (2 * Real.pi)
        set Δ := θb - θa
        have hdiff : l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
            l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
            -((l1 - Δ) + (p : ℝ) * l1) := by
          have hpR : (p : ℝ) = -((k : ℝ) + (n : ℝ)) - 1 := by exact_mod_cast hp_eq
          rw [hpR]; simp only [Int.cast_neg]; dsimp [Δ, θa, θb]; field_simp [hpi]; ring
        rw [hdiff, Real.cosh_neg]
        have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
        have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
        have hsa : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
        have hinner_pos : 0 <
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1) +
              Real.cosh l2 * Real.cosh (l1 + -((l1 - Δ) + (p : ℝ) * l1))) / Real.sinh l1 := by
          positivity
        rw [abs_of_pos (mul_pos (by positivity) hinner_pos)]
        have hgt := cosh_mul_cosh_div_sinh_gt (lc := l3) (δ := l1 - Δ) h1 p hp_ge
        have hdrop : Real.cosh l3 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1) / Real.sinh l1 ≤
            Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
            (Real.cosh l3 * Real.cosh ((l1 - Δ) + (p : ℝ) * l1) +
              Real.cosh l2 * Real.cosh (l1 + -((l1 - Δ) + (p : ℝ) * l1))) / Real.sinh l1 := by
          have h1' : 0 ≤ Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
              Real.cosh (l1 * (a + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
                l1 * (b + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) := by positivity
          have h2' : 0 ≤ Real.cosh l2 *
              Real.cosh (l1 + -((l1 - Δ) + (p : ℝ) * l1)) / Real.sinh l1 := by positivity
          rw [add_div]; linarith
        dsimp [chiralOmega]
        have hfac : 0 < 2 * Real.pi / l1 := by positivity
        have : Real.exp (l3 + ((p : ℝ) - 1) * l1) * ((2 * Real.pi / l1) * Real.sinh (l1 - Δ)) =
            (2 * Real.pi / l1) * (Real.exp (l3 + ((p : ℝ) - 1) * l1) * Real.sinh (l1 - Δ)) := by ring
        rw [this]
        exact mul_le_mul_of_nonneg_left (le_trans (le_of_lt hgt) hdrop) (le_of_lt hfac)
      obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c (simpleWord .type1)
        (g3⁻¹ :: List.replicate (p - 1) g1⁻¹)
        (W.l3L + ((p : ℝ) - 1) * W.l1L) (W.l3R + ((p : ℝ) - 1) * W.l1R)
        (by rw [hw, homologyClass_simpleWord, List.map_cons, List.sum_cons, list_replicate_hom,
              homologyClass_inv, homologyClass_inv, homologyClass_g3, homologyClass_g1,
              homologyClass_mul, homologyClass_mul,
              homologyClass_zpow, homologyClass_zpow, homologyClass_g1, homologyClass_g2]
            ext <;> (simp; try omega))
        (by rw [List.map_cons, List.sum_cons, list_replicate_closedLen,
              closedGeodesicLength_inv, closedGeodesicLength_inv,
              closedGeodesicLength_g3, closedGeodesicLength_g1, Nat.cast_sub hp_ge, Nat.cast_one]
            ring)
        (by rw [abs_chiralPair_simpleWord W.hl1L W.hl2L W.hl3L hab hba .type1]
            exact mul_pos (by have := W.hl1L; positivity)
              (chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type1))
        (by rw [abs_chiralPair_simpleWord W.hl1R W.hl2R W.hl3R hvb hbv .type1]
            exact mul_pos (by have := W.hl1R; positivity)
              (chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type1))
        (by rw [hw]; exact hchiral W.hl1L W.hl2L W.hl3L hab hba)
        (by rw [hw]; exact hchiral W.hl1R W.hl2R W.hl3R hvb hbv)
      exact ⟨.type1, le_trans (simpleArea_le_of_simpleWord W hab hba hvb hbv c' .type1 hc'w) hc'le⟩

/-! #### Section 3B: Q-basis Schottky ping-pong, componentwise peeling, and `r ≥ 2` reduction -/

/-- Null-cone change of coordinates `qVec v = ![v 1 + v 0, v 1 - v 0]`, sending `boundaryVec`
into the strictly positive quadrant `ℝ_{>0}²` and diagonalizing `wormholeGen1`. -/
def qVec (v : Fin 2 → ℝ) : Fin 2 → ℝ := ![v 1 + v 0, v 1 - v 0]

noncomputable def qMat (M : Matrix (Fin 2) (Fin 2) ℝ) : Matrix (Fin 2) (Fin 2) ℝ :=
  !![1, 1; -1, 1] * M * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2]

lemma qMat_change_inv_right :
    !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] * !![(1 : ℝ), 1; -1, 1] = 1 := by
  ext i j
  match i, j with
  | 0, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num
  | 0, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num
  | 1, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]
  | 1, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num

lemma qMat_change_inv_left :
    !![(1 : ℝ), 1; -1, 1] * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] = 1 := by
  ext i j
  match i, j with
  | 0, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num
  | 0, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num
  | 1, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]
  | 1, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]; norm_num

lemma qVec_eq_mulVec (v : Fin 2 → ℝ) :
    qVec v = Matrix.mulVec !![(1 : ℝ), 1; -1, 1] v := by
  ext i
  match i with
  | 0 => simp [qVec, Matrix.mulVec, dotProduct, Fin.sum_univ_two]; ring
  | 1 => simp [qVec, Matrix.mulVec, dotProduct, Fin.sum_univ_two]; ring

lemma qVec_mulVec (M : Matrix (Fin 2) (Fin 2) ℝ) (v : Fin 2 → ℝ) :
    qVec (Matrix.mulVec M v) = Matrix.mulVec (qMat M) (qVec v) := by
  rw [qVec_eq_mulVec, qVec_eq_mulVec, qMat, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
  congr 1
  calc
    !![(1 : ℝ), 1; -1, 1] * M
      = !![(1 : ℝ), 1; -1, 1] * M * 1 := by rw [Matrix.mul_one]
    _ = !![(1 : ℝ), 1; -1, 1] * M *
          (!![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] * !![(1 : ℝ), 1; -1, 1]) := by
        rw [qMat_change_inv_right]
    _ = !![(1 : ℝ), 1; -1, 1] * M * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] *
          !![(1 : ℝ), 1; -1, 1] := by simp [Matrix.mul_assoc]

lemma qMat_mul (A B : Matrix (Fin 2) (Fin 2) ℝ) :
    qMat (A * B) = qMat A * qMat B := by
  unfold qMat
  calc
    !![(1 : ℝ), 1; -1, 1] * (A * B) * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2]
      = !![(1 : ℝ), 1; -1, 1] * A * 1 * B *
          !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] := by
        simp [Matrix.mul_assoc]
    _ = !![(1 : ℝ), 1; -1, 1] * A *
          (!![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] * !![(1 : ℝ), 1; -1, 1]) *
          B * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2] := by
        rw [qMat_change_inv_right]
    _ = (!![(1 : ℝ), 1; -1, 1] * A * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2]) *
          (!![(1 : ℝ), 1; -1, 1] * B * !![(1 : ℝ) / 2, -(1 : ℝ) / 2; (1 : ℝ) / 2, (1 : ℝ) / 2]) := by
        simp only [Matrix.mul_assoc]

lemma qMat_one : qMat 1 = 1 := by
  unfold qMat
  rw [Matrix.mul_one]
  exact qMat_change_inv_left

lemma symplecticPair_qVec (x y : Fin 2 → ℝ) :
    symplecticPair (qVec x) (qVec y) = 2 * symplecticPair x y := by
  simp only [symplecticPair, qVec, Matrix.cons_val_zero, Matrix.cons_val_one]
  ring

lemma qVec_boundaryVec_pos {l1 : ℝ} (h1 : 0 < l1) (u : ℝ) :
    0 < qVec (boundaryVec l1 u) 0 ∧ 0 < qVec (boundaryVec l1 u) 1 := by
  set s := Real.sqrt (2 * Real.pi / l1)
  have hs : 0 < s := Real.sqrt_pos.mpr (by positivity)
  set θ := l1 * u / (2 * Real.pi)
  have hp : Real.cosh θ + Real.sinh θ = Real.exp θ := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hm : Real.cosh θ - Real.sinh θ = Real.exp (-θ) := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  constructor
  · change 0 < s * Real.cosh θ + s * Real.sinh θ
    rw [show s * Real.cosh θ + s * Real.sinh θ = s * (Real.cosh θ + Real.sinh θ) by ring, hp]
    exact mul_pos hs (Real.exp_pos θ)
  · change 0 < s * Real.cosh θ - s * Real.sinh θ
    rw [show s * Real.cosh θ - s * Real.sinh θ = s * (Real.cosh θ - Real.sinh θ) by ring, hm]
    exact mul_pos hs (Real.exp_pos (-θ))

/-- Q-basis parameters `(a', d', b)` and exact Schottky ping-pong landmarks `(s₂⁺, s₂⁻, x_rep, x_att)`. -/
noncomputable def qA (l1 l2 l3 : ℝ) : ℝ :=
  (Real.exp l1 * Real.cosh l2 + Real.cosh l3) / Real.sinh l1

noncomputable def qD (l1 l2 l3 : ℝ) : ℝ :=
  (Real.exp (-l1) * Real.cosh l2 + Real.cosh l3) / Real.sinh l1

noncomputable def qB (l1 l2 l3 : ℝ) : ℝ :=
  Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3)

noncomputable def qS2p (l1 l2 l3 : ℝ) : ℝ :=
  (qA l1 l2 l3 - Real.exp l2) / qB l1 l2 l3

noncomputable def qS2m (l1 l2 l3 : ℝ) : ℝ :=
  (qA l1 l2 l3 - Real.exp (-l2)) / qB l1 l2 l3

noncomputable def qXrep (l1 l2 l3 : ℝ) : ℝ :=
  (qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3) / (qB l1 l2 l3 * Real.exp l1)

noncomputable def qXatt (l1 l2 l3 : ℝ) : ℝ :=
  (qA l1 l2 l3 * Real.exp (-l1) + Real.exp (-l3)) / (qB l1 l2 l3 * Real.exp l1)

lemma qA_eq_cosh_add {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qA l1 l2 l3 = Real.cosh l2 + Real.sinh l2 * Real.cosh (boostAlpha l1 l2 l3) := by
  rw [qA, sinh_mul_cosh_boostAlpha h1 h2 h3]
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have he : Real.exp l1 = Real.cosh l1 + Real.sinh l1 := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  rw [he]; field_simp [hs1]; ring

lemma qD_eq_sub_cosh {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qD l1 l2 l3 = Real.sinh l2 * Real.cosh (boostAlpha l1 l2 l3) - Real.cosh l2 := by
  rw [qD, sinh_mul_cosh_boostAlpha h1 h2 h3]
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have he : Real.exp (-l1) = Real.cosh l1 - Real.sinh l1 := by
    rw [Real.cosh_eq, Real.sinh_eq]; ring
  rw [he]; field_simp [hs1]; ring

lemma qMat_g1 (l1 : ℝ) :
    qMat (wormholeGen1 l1).1 = !![Real.exp l1, 0; 0, Real.exp (-l1)] := by
  have hep : Real.cosh l1 + Real.sinh l1 = Real.exp l1 := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hem : Real.cosh l1 - Real.sinh l1 = Real.exp (-l1) := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  ext i j
  match i, j with
  | 0, 0 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith
  | 0, 1 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; ring
  | 1, 0 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; ring
  | 1, 1 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith

lemma qMat_g1_inv (l1 : ℝ) :
    qMat ((wormholeGen1 l1)⁻¹).1 = !![Real.exp (-l1), 0; 0, Real.exp l1] := by
  have hep : Real.cosh l1 + Real.sinh l1 = Real.exp l1 := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hem : Real.cosh l1 - Real.sinh l1 = Real.exp (-l1) := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  rw [sl2_inv_val]
  ext i j
  match i, j with
  | 0, 0 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith
  | 0, 1 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith
  | 1, 0 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith
  | 1, 1 =>
    simp [qMat, wormholeGen1, Matrix.mul_apply, Fin.sum_univ_two]; linarith

lemma qMat_g2 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qMat (wormholeGen2 l1 l2 l3).1 = !![qA l1 l2 l3, qB l1 l2 l3; -qB l1 l2 l3, -qD l1 l2 l3] := by
  set α := boostAlpha l1 l2 l3
  have hep : Real.exp α = Real.cosh α + Real.sinh α := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hem : Real.exp (-α) = Real.cosh α - Real.sinh α := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hA := qA_eq_cosh_add h1 h2 h3
  have hD := qD_eq_sub_cosh h1 h2 h3
  ext i j
  match i, j with
  | 0, 0 =>
    simp only [qMat, wormholeGen2, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hA, hep, hem]; ring
  | 0, 1 =>
    simp only [qMat, wormholeGen2, qB, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hep, hem]; ring
  | 1, 0 =>
    simp only [qMat, wormholeGen2, qB, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hep, hem]; ring
  | 1, 1 =>
    simp only [qMat, wormholeGen2, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hD, hep, hem]; ring

lemma qMat_g2_inv {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qMat ((wormholeGen2 l1 l2 l3)⁻¹).1 =
      !![-qD l1 l2 l3, -qB l1 l2 l3; qB l1 l2 l3, qA l1 l2 l3] := by
  set α := boostAlpha l1 l2 l3
  have hep : Real.exp α = Real.cosh α + Real.sinh α := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hem : Real.exp (-α) = Real.cosh α - Real.sinh α := by rw [Real.cosh_eq, Real.sinh_eq]; ring
  have hA := qA_eq_cosh_add h1 h2 h3
  have hD := qD_eq_sub_cosh h1 h2 h3
  rw [sl2_inv_val]
  ext i j
  match i, j with
  | 0, 0 =>
    simp only [qMat, wormholeGen2, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hD, hep, hem]; ring
  | 0, 1 =>
    simp only [qMat, wormholeGen2, qB, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hep, hem]; ring
  | 1, 0 =>
    simp only [qMat, wormholeGen2, qB, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hep, hem]; ring
  | 1, 1 =>
    simp only [qMat, wormholeGen2, Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply,
      Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [hA, hep, hem]; ring

lemma qA_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) : 0 < qA l1 l2 l3 := by
  unfold qA
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  positivity

lemma qD_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) : 0 < qD l1 l2 l3 := by
  unfold qD
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  positivity

lemma qB_gt_one {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    1 < qB l1 l2 l3 :=
  one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3

lemma qB_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < qB l1 l2 l3 :=
  lt_trans zero_lt_one (qB_gt_one h1 h2 h3)

lemma qB_sq_sub_qA_qD {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qB l1 l2 l3 ^ 2 - qA l1 l2 l3 * qD l1 l2 l3 = 1 := by
  rw [qA_eq_cosh_add h1 h2 h3, qD_eq_sub_cosh h1 h2 h3, qB]
  have h2sq : Real.cosh l2 ^ 2 - Real.sinh l2 ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq l2
  have hasq : Real.cosh (boostAlpha l1 l2 l3) ^ 2 - Real.sinh (boostAlpha l1 l2 l3) ^ 2 = 1 :=
    Real.cosh_sq_sub_sinh_sq _
  linear_combination h2sq - Real.sinh l2 ^ 2 * hasq

lemma qA_sub_qD {l1 l2 l3 : ℝ} (h1 : 0 < l1) :
    qA l1 l2 l3 - qD l1 l2 l3 = 2 * Real.cosh l2 := by
  unfold qA qD
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have hsh : Real.exp l1 - Real.exp (-l1) = 2 * Real.sinh l1 := by
    rw [Real.sinh_eq]; ring
  calc
    (Real.exp l1 * Real.cosh l2 + Real.cosh l3) / Real.sinh l1 -
        (Real.exp (-l1) * Real.cosh l2 + Real.cosh l3) / Real.sinh l1
      = ((Real.exp l1 - Real.exp (-l1)) * Real.cosh l2) / Real.sinh l1 := by ring
    _ = (2 * Real.sinh l1 * Real.cosh l2) / Real.sinh l1 := by rw [hsh]
    _ = 2 * Real.cosh l2 := by field_simp [hs1]

lemma qD_exp_sub_qA_exp {l1 l2 l3 : ℝ} (h1 : 0 < l1) :
    qD l1 l2 l3 * Real.exp l1 - qA l1 l2 l3 * Real.exp (-l1) = 2 * Real.cosh l3 := by
  unfold qA qD
  have hs1 : Real.sinh l1 ≠ 0 := ne_of_gt (Real.sinh_pos_iff.mpr h1)
  have he : Real.exp l1 * Real.exp (-l1) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  have hsh : Real.exp l1 - Real.exp (-l1) = 2 * Real.sinh l1 := by rw [Real.sinh_eq]; ring
  calc
    (Real.exp (-l1) * Real.cosh l2 + Real.cosh l3) / Real.sinh l1 * Real.exp l1 -
        (Real.exp l1 * Real.cosh l2 + Real.cosh l3) / Real.sinh l1 * Real.exp (-l1)
      = ((Real.exp l1 - Real.exp (-l1)) * Real.cosh l3 +
          (Real.exp l1 * Real.exp (-l1) - Real.exp l1 * Real.exp (-l1)) * Real.cosh l2) /
            Real.sinh l1 := by ring
    _ = (2 * Real.sinh l1 * Real.cosh l3) / Real.sinh l1 := by rw [hsh]; ring
    _ = 2 * Real.cosh l3 := by field_simp [hs1]

lemma qS2p_eq_alt {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qS2p l1 l2 l3 = qB l1 l2 l3 / (qD l1 l2 l3 + Real.exp l2) := by
  unfold qS2p
  have hB : qB l1 l2 l3 ≠ 0 := ne_of_gt (qB_pos h1 h2 h3)
  have hD : 0 < qD l1 l2 l3 + Real.exp l2 := by linarith [qD_pos (l2 := l2) (l3 := l3) h1, Real.exp_pos l2]
  rw [div_eq_div_iff hB (ne_of_gt hD)]
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hdet := qB_sq_sub_qA_qD h1 h2 h3
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  have he : Real.exp l2 * Real.exp (-l2) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  linear_combination -hdet + Real.exp l2 * (hsub.trans hch) + he

lemma qS2m_eq_alt {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qS2m l1 l2 l3 = qB l1 l2 l3 / (qD l1 l2 l3 + Real.exp (-l2)) := by
  unfold qS2m
  have hB : qB l1 l2 l3 ≠ 0 := ne_of_gt (qB_pos h1 h2 h3)
  have hD : 0 < qD l1 l2 l3 + Real.exp (-l2) := by
    linarith [qD_pos (l2 := l2) (l3 := l3) h1, Real.exp_pos (-l2)]
  rw [div_eq_div_iff hB (ne_of_gt hD)]
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hdet := qB_sq_sub_qA_qD h1 h2 h3
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  have he : Real.exp l2 * Real.exp (-l2) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  linear_combination -hdet + Real.exp (-l2) * (hsub.trans hch) + he

lemma qS2p_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < qS2p l1 l2 l3 := by
  rw [qS2p_eq_alt h1 h2 h3]
  exact div_pos (qB_pos h1 h2 h3) (add_pos (qD_pos h1) (Real.exp_pos l2))

lemma qS2p_mul_qS2m {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qS2p l1 l2 l3 * qS2m l1 l2 l3 = 1 := by
  rw [qS2p_eq_alt h1 h2 h3, qS2m]
  have hB : qB l1 l2 l3 ≠ 0 := ne_of_gt (qB_pos h1 h2 h3)
  have hD : qD l1 l2 l3 + Real.exp l2 ≠ 0 :=
    ne_of_gt (add_pos (qD_pos h1) (Real.exp_pos l2))
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  have heq : qA l1 l2 l3 - Real.exp (-l2) = qD l1 l2 l3 + Real.exp l2 := by linarith
  rw [heq]; field_simp [hB, hD]

lemma qS2p_lt_one {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qS2p l1 l2 l3 < 1 := by
  have hlt : qS2p l1 l2 l3 < qS2m l1 l2 l3 := by
    unfold qS2p qS2m
    apply div_lt_div_of_pos_right _ (qB_pos h1 h2 h3)
    have : Real.exp (-l2) < Real.exp l2 := Real.exp_lt_exp.mpr (by linarith)
    linarith
  have hprod := qS2p_mul_qS2m h1 h2 h3
  have hp := qS2p_pos h1 h2 h3
  nlinarith

lemma one_lt_qS2m {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    1 < qS2m l1 l2 l3 := by
  have hprod := qS2p_mul_qS2m h1 h2 h3
  have hlt := qS2p_lt_one h1 h2 h3
  have hp := qS2p_pos h1 h2 h3
  nlinarith

lemma qD_exp_sub_exp_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) :
    0 < qD l1 l2 l3 * Real.exp l1 - Real.exp l3 := by
  have h := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
  have hA : 0 < qA l1 l2 l3 * Real.exp (-l1) := mul_pos (qA_pos h1) (Real.exp_pos (-l1))
  have he : 0 < Real.exp (-l3) := Real.exp_pos (-l3)
  linarith

lemma qXrep_eq_alt {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qXrep l1 l2 l3 = qB l1 l2 l3 * Real.exp (-l1) / (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) := by
  unfold qXrep
  have hB : 0 < qB l1 l2 l3 := qB_pos h1 h2 h3
  have hden1 : qB l1 l2 l3 * Real.exp l1 ≠ 0 := ne_of_gt (mul_pos hB (Real.exp_pos l1))
  have hden2 : qD l1 l2 l3 * Real.exp l1 - Real.exp l3 ≠ 0 := ne_of_gt (qD_exp_sub_exp_pos h1)
  rw [div_eq_div_iff hden1 hden2]
  have hsub := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
  have hdet := qB_sq_sub_qA_qD h1 h2 h3
  have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
  have he1 : Real.exp l1 * Real.exp (-l1) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  have he3 : Real.exp l3 * Real.exp (-l3) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  linear_combination (qA l1 l2 l3 * qD l1 l2 l3 - qB l1 l2 l3 ^ 2) * he1 - hdet +
    Real.exp l3 * (hsub.trans hch) + he3

lemma qXrep_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < qXrep l1 l2 l3 := by
  unfold qXrep
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hB := qB_pos h1 h2 h3
  positivity

lemma qXatt_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    0 < qXatt l1 l2 l3 := by
  unfold qXatt
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hB := qB_pos h1 h2 h3
  positivity

lemma qXatt_mul_qXrep {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qXatt l1 l2 l3 * qXrep l1 l2 l3 = Real.exp (-2 * l1) := by
  rw [qXrep_eq_alt h1 h2 h3, qXatt]
  have hB : qB l1 l2 l3 ≠ 0 := ne_of_gt (qB_pos h1 h2 h3)
  have he1 : Real.exp l1 ≠ 0 := ne_of_gt (Real.exp_pos l1)
  have hden2 : qD l1 l2 l3 * Real.exp l1 - Real.exp l3 ≠ 0 := ne_of_gt (qD_exp_sub_exp_pos h1)
  have hsub := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
  have heq : qA l1 l2 l3 * Real.exp (-l1) + Real.exp (-l3) =
      qD l1 l2 l3 * Real.exp l1 - Real.exp l3 := by linarith
  have hexp : Real.exp (-l1) / Real.exp l1 = Real.exp (-2 * l1) := by
    rw [← Real.exp_sub]; congr 1; ring
  rw [heq]
  calc
    (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) / (qB l1 l2 l3 * Real.exp l1) *
        (qB l1 l2 l3 * Real.exp (-l1) / (qD l1 l2 l3 * Real.exp l1 - Real.exp l3))
      = Real.exp (-l1) / Real.exp l1 := by field_simp [hB, he1, hden2]
    _ = Real.exp (-2 * l1) := hexp

lemma qXatt_lt_qXrep {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qXatt l1 l2 l3 < qXrep l1 l2 l3 := by
  unfold qXatt qXrep
  apply div_lt_div_of_pos_right _ (mul_pos (qB_pos h1 h2 h3) (Real.exp_pos l1))
  have : Real.exp (-l3) < Real.exp l3 := Real.exp_lt_exp.mpr (by linarith)
  linarith

lemma qXrep_lt_qD_div_qB {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qXrep l1 l2 l3 < qD l1 l2 l3 / qB l1 l2 l3 := by
  unfold qXrep
  have hB := qB_pos h1 h2 h3
  have he := Real.exp_pos l1
  rw [div_lt_div_iff₀ (mul_pos hB he) hB]
  have hsub := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
  have hlt : qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3 < qD l1 l2 l3 * Real.exp l1 := by
    linarith [Real.exp_pos (-l3)]
  nlinarith

lemma qD_div_qB_lt_qB_div_qA {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qD l1 l2 l3 / qB l1 l2 l3 < qB l1 l2 l3 / qA l1 l2 l3 := by
  rw [div_lt_div_iff₀ (qB_pos h1 h2 h3) (qA_pos h1)]
  have hdet := qB_sq_sub_qA_qD h1 h2 h3
  nlinarith

lemma qB_div_qA_lt_qS2p {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qB l1 l2 l3 / qA l1 l2 l3 < qS2p l1 l2 l3 := by
  rw [qS2p_eq_alt h1 h2 h3]
  have hB := qB_pos h1 h2 h3
  have hD : 0 < qD l1 l2 l3 + Real.exp l2 := add_pos (qD_pos h1) (Real.exp_pos l2)
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  have hlt : qD l1 l2 l3 + Real.exp l2 < qA l1 l2 l3 := by linarith [Real.exp_pos (-l2)]
  exact div_lt_div_of_pos_left hB hD hlt

lemma qS2m_lt_qA_div_qB {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qS2m l1 l2 l3 < qA l1 l2 l3 / qB l1 l2 l3 := by
  unfold qS2m
  apply div_lt_div_of_pos_right _ (qB_pos h1 h2 h3)
  linarith [Real.exp_pos (-l2)]

lemma qA_div_qB_lt_qB_div_qD {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qA l1 l2 l3 / qB l1 l2 l3 < qB l1 l2 l3 / qD l1 l2 l3 := by
  rw [div_lt_div_iff₀ (qB_pos h1 h2 h3) (qD_pos h1)]
  have hdet := qB_sq_sub_qA_qD h1 h2 h3
  nlinarith

lemma qB_div_qD_lt_qXrep_inv {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    qB l1 l2 l3 / qD l1 l2 l3 < (qXrep l1 l2 l3)⁻¹ := by
  have h1' := qXrep_lt_qD_div_qB h1 h2 h3
  have h2' := qXrep_pos h1 h2 h3
  have h3' := inv_strictAnti₀ h2' h1'
  simpa [inv_div] using h3'

lemma qXrep_inv_lt_qXatt_inv {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    (qXrep l1 l2 l3)⁻¹ < (qXatt l1 l2 l3)⁻¹ :=
  inv_strictAnti₀ (qXatt_pos h1 h2 h3) (qXatt_lt_qXrep h1 h2 h3)

/-- A vector `v` in the Q-basis lies in the anti-diagonal cone `±(p, -q)` (`p, q > 0`) with
ratio `s = q / p` satisfying `P s`. -/
def InNegCone (v : Fin 2 → ℝ) (P : ℝ → Prop) : Prop :=
  ∃ (σ p q : ℝ), (σ = 1 ∨ σ = -1) ∧ 0 < p ∧ 0 < q ∧ v 0 = σ * p ∧ v 1 = -(σ * q) ∧ P (q / p)

lemma abs_symplecticPair_inNegCone {u v : Fin 2 → ℝ} {P : ℝ → Prop}
    (hu0 : 0 < u 0) (hu1 : 0 < u 1) (hv : InNegCone v P) :
    ∃ p q : ℝ, 0 < p ∧ 0 < q ∧ P (q / p) ∧ |symplecticPair u v| = u 1 * p + u 0 * q := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hP⟩
  refine ⟨p, q, hp, hq, hP, ?_⟩
  simp only [symplecticPair, hv0, hv1]
  have hpos : 0 < u 1 * p + u 0 * q := by positivity
  rcases hσ with rfl | rfl
  · rw [show u 1 * (1 * p) - u 0 * -(1 * q) = u 1 * p + u 0 * q by ring, abs_of_pos hpos]
  · rw [show u 1 * (-1 * p) - u 0 * -(-1 * q) = -(u 1 * p + u 0 * q) by ring, abs_neg,
      abs_of_pos hpos]

/-- The 4 disjoint Schottky ping-pong intervals `U_{+1}, U_{+2}, U_{-2}, U_{-1}` for the ratio `q / p`. -/
def conePred (l1 l2 l3 : ℝ) : Fin 2 × Bool → (ℝ → Prop)
  | (0, true) => fun s => 0 < s ∧ s < qXatt l1 l2 l3
  | (1, true) => fun s => qXrep l1 l2 l3 < s ∧ s < qS2p l1 l2 l3
  | (1, false) => fun s => qS2m l1 l2 l3 < s ∧ s < (qXrep l1 l2 l3)⁻¹
  | (0, false) => fun s => (qXatt l1 l2 l3)⁻¹ < s

lemma qMat_g1_posQuad {l1 : ℝ} {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    0 < Matrix.mulVec (qMat (wormholeGen1 l1).1) u 0 ∧
    0 < Matrix.mulVec (qMat (wormholeGen1 l1).1) u 1 := by
  rw [qMat_g1]
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, add_zero, zero_add]
  exact ⟨mul_pos (Real.exp_pos l1) hu0, mul_pos (Real.exp_pos (-l1)) hu1⟩

lemma qMat_g1_inv_posQuad {l1 : ℝ} {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    0 < Matrix.mulVec (qMat ((wormholeGen1 l1)⁻¹).1) u 0 ∧
    0 < Matrix.mulVec (qMat ((wormholeGen1 l1)⁻¹).1) u 1 := by
  rw [qMat_g1_inv]
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, add_zero, zero_add]
  exact ⟨mul_pos (Real.exp_pos (-l1)) hu0, mul_pos (Real.exp_pos l1) hu1⟩

lemma qMat_g2_of_posQuad {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    InNegCone (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) u) (conePred l1 l2 l3 (1, true)) := by
  rw [qMat_g2 h1 h2 h3]
  set p := qA l1 l2 l3 * u 0 + qB l1 l2 l3 * u 1
  set q := qB l1 l2 l3 * u 0 + qD l1 l2 l3 * u 1
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hB := qB_pos h1 h2 h3
  have hp : 0 < p := by positivity
  have hq : 0 < q := by positivity
  refine ⟨1, p, q, Or.inl rfl, hp, hq, ?_, ?_, ?_⟩
  · simp [p, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  · simp [q, Matrix.mulVec, dotProduct, Fin.sum_univ_two]; ring
  · have hdet := qB_sq_sub_qA_qD h1 h2 h3
    have hlow : qD l1 l2 l3 / qB l1 l2 l3 < q / p := by
      rw [div_lt_div_iff₀ hB hp]; dsimp [p, q]; nlinarith
    have hhi : q / p < qB l1 l2 l3 / qA l1 l2 l3 := by
      rw [div_lt_div_iff₀ hp hA]; dsimp [p, q]; nlinarith
    exact ⟨lt_trans (qXrep_lt_qD_div_qB h1 h2 h3) hlow, lt_trans hhi (qB_div_qA_lt_qS2p h1 h2 h3)⟩

lemma qMat_g2_inv_of_posQuad {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    InNegCone (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3)⁻¹).1) u)
      (conePred l1 l2 l3 (1, false)) := by
  rw [qMat_g2_inv h1 h2 h3]
  set p := qD l1 l2 l3 * u 0 + qB l1 l2 l3 * u 1
  set q := qB l1 l2 l3 * u 0 + qA l1 l2 l3 * u 1
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hB := qB_pos h1 h2 h3
  have hp : 0 < p := by positivity
  have hq : 0 < q := by positivity
  refine ⟨-1, p, q, Or.inr rfl, hp, hq, ?_, ?_, ?_⟩
  · simp [p, Matrix.mulVec, dotProduct, Fin.sum_univ_two]; ring
  · simp [q, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  · have hdet := qB_sq_sub_qA_qD h1 h2 h3
    have hlow : qA l1 l2 l3 / qB l1 l2 l3 < q / p := by
      rw [div_lt_div_iff₀ hB hp]; dsimp [p, q]; nlinarith
    have hhi : q / p < qB l1 l2 l3 / qD l1 l2 l3 := by
      rw [div_lt_div_iff₀ hp hD]; dsimp [p, q]; nlinarith
    exact ⟨lt_trans (qS2m_lt_qA_div_qB h1 h2 h3) hlow,
      lt_trans hhi (qB_div_qD_lt_qXrep_inv h1 h2 h3)⟩

lemma qMat_g1_negCone {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => s < (qXrep l1 l2 l3)⁻¹)) :
    InNegCone (Matrix.mulVec (qMat (wormholeGen1 l1).1) v) (conePred l1 l2 l3 (0, true)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g1]
  refine ⟨σ, Real.exp l1 * p, Real.exp (-l1) * q, hσ,
    mul_pos (Real.exp_pos l1) hp, mul_pos (Real.exp_pos (-l1)) hq, ?_, ?_, ?_⟩
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0]; ring
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv1]; ring
  · have hrat : Real.exp (-l1) * q / (Real.exp l1 * p) = Real.exp (-2 * l1) * (q / p) := by
      have : Real.exp (-l1) / Real.exp l1 = Real.exp (-2 * l1) := by
        rw [← Real.exp_sub]; congr 1; ring
      rw [← this]; ring
    rw [hrat]
    constructor
    · exact mul_pos (Real.exp_pos _) (div_pos hq hp)
    · have hx := qXatt_mul_qXrep h1 h2 h3
      have hxr := qXrep_pos h1 h2 h3
      have hmul : Real.exp (-2 * l1) * (q / p) < Real.exp (-2 * l1) * (qXrep l1 l2 l3)⁻¹ :=
        mul_lt_mul_of_pos_left hs (Real.exp_pos _)
      have hsimp : Real.exp (-2 * l1) * (qXrep l1 l2 l3)⁻¹ = qXatt l1 l2 l3 := by
        rw [← hx, mul_assoc, mul_inv_cancel₀ (ne_of_gt hxr), mul_one]
      linarith

lemma qMat_g1_inv_negCone {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => qXrep l1 l2 l3 < s)) :
    InNegCone (Matrix.mulVec (qMat ((wormholeGen1 l1)⁻¹).1) v) (conePred l1 l2 l3 (0, false)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g1_inv]
  refine ⟨σ, Real.exp (-l1) * p, Real.exp l1 * q, hσ,
    mul_pos (Real.exp_pos (-l1)) hp, mul_pos (Real.exp_pos l1) hq, ?_, ?_, ?_⟩
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0]; ring
  · simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv1]; ring
  · have hrat : Real.exp l1 * q / (Real.exp (-l1) * p) = Real.exp (2 * l1) * (q / p) := by
      have : Real.exp l1 / Real.exp (-l1) = Real.exp (2 * l1) := by
        rw [← Real.exp_sub]; congr 1; ring
      rw [← this]; ring
    rw [hrat]
    have hx := qXatt_mul_qXrep h1 h2 h3
    have hxa := qXatt_pos h1 h2 h3
    have hmul : Real.exp (2 * l1) * qXrep l1 l2 l3 < Real.exp (2 * l1) * (q / p) :=
      mul_lt_mul_of_pos_left hs (Real.exp_pos _)
    have hsimp : Real.exp (2 * l1) * qXrep l1 l2 l3 = (qXatt l1 l2 l3)⁻¹ := by
      have he : Real.exp (2 * l1) * Real.exp (-2 * l1) = 1 := by
        rw [← Real.exp_add]; simp
      have hmul1 : qXatt l1 l2 l3 * (Real.exp (2 * l1) * qXrep l1 l2 l3) = 1 := by
        calc
          qXatt l1 l2 l3 * (Real.exp (2 * l1) * qXrep l1 l2 l3)
            = Real.exp (2 * l1) * (qXatt l1 l2 l3 * qXrep l1 l2 l3) := by ring
          _ = Real.exp (2 * l1) * Real.exp (-2 * l1) := by rw [hx]
          _ = 1 := he
      exact eq_inv_of_mul_eq_one_right hmul1
    dsimp [conePred]
    linarith

lemma qMat_g2_negCone_low {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => s < qS2p l1 l2 l3)) :
    InNegCone (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) v) (conePred l1 l2 l3 (1, true)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g2 h1 h2 h3]
  have hB := qB_pos h1 h2 h3
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hs_pq : q < qS2p l1 l2 l3 * p := (div_lt_iff₀ hp).mp hs
  have hqB : qS2p l1 l2 l3 * qB l1 l2 l3 = qA l1 l2 l3 - Real.exp l2 := by
    unfold qS2p; exact div_mul_cancel₀ _ (ne_of_gt hB)
  have hqD : qS2p l1 l2 l3 * (qD l1 l2 l3 + Real.exp l2) = qB l1 l2 l3 := by
    rw [qS2p_eq_alt h1 h2 h3]; exact div_mul_cancel₀ _ (ne_of_gt (add_pos hD (Real.exp_pos l2)))
  set p' := qA l1 l2 l3 * p - qB l1 l2 l3 * q
  set q' := qB l1 l2 l3 * p - qD l1 l2 l3 * q
  have hp' : Real.exp l2 * p < p' := by
    dsimp [p']
    have : qB l1 l2 l3 * q < qB l1 l2 l3 * (qS2p l1 l2 l3 * p) := mul_lt_mul_of_pos_left hs_pq hB
    nlinarith [hqB]
  have hq' : Real.exp l2 * q < q' := by
    dsimp [q']
    have : (qD l1 l2 l3 + Real.exp l2) * q < (qD l1 l2 l3 + Real.exp l2) * (qS2p l1 l2 l3 * p) :=
      mul_lt_mul_of_pos_left hs_pq (add_pos hD (Real.exp_pos l2))
    nlinarith [hqD]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l2) hp) hp'
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l2) hq) hq'
  refine ⟨σ, p', q', hσ, hp'_pos, hq'_pos, ?_, ?_, ?_⟩
  · simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · constructor
    · have hlow : qB l1 l2 l3 / qA l1 l2 l3 < q' / p' := by
        rw [div_lt_div_iff₀ hA hp'_pos]; dsimp [p', q']
        have hdet := qB_sq_sub_qA_qD h1 h2 h3
        nlinarith
      exact lt_trans (lt_trans (qXrep_lt_qD_div_qB h1 h2 h3) (qD_div_qB_lt_qB_div_qA h1 h2 h3)) hlow
    · rw [div_lt_iff₀ hp'_pos]
      have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
      have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
      have hid : qS2p l1 l2 l3 * p' - q' = Real.exp (-l2) * (qS2p l1 l2 l3 * p - q) := by
        dsimp [p', q']
        linear_combination p * qS2p l1 l2 l3 * (hsub.trans hch) + p * hqD - q * hqB -
          q * (hsub.trans hch)
      have hpos : 0 < Real.exp (-l2) * (qS2p l1 l2 l3 * p - q) :=
        mul_pos (Real.exp_pos (-l2)) (by linarith)
      linarith

lemma qMat_g2_negCone_high {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => (qXatt l1 l2 l3)⁻¹ < s)) :
    InNegCone (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) v) (conePred l1 l2 l3 (1, true)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g2 h1 h2 h3]
  have hB := qB_pos h1 h2 h3
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have he1 : Real.exp l1 * Real.exp (-l1) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  set p0 := Real.exp l1 * p
  set q0 := Real.exp (-l1) * q
  have hp0 : 0 < p0 := mul_pos (Real.exp_pos l1) hp
  have hq0 : 0 < q0 := mul_pos (Real.exp_pos (-l1)) hq
  have hs0 : qXrep l1 l2 l3 * p0 < q0 := by
    have hx := qXatt_mul_qXrep h1 h2 h3
    have hxa := qXatt_pos h1 h2 h3
    have hlt : (qXatt l1 l2 l3)⁻¹ * p < q := (lt_div_iff₀ hp).mp hs
    have h1' : p < qXatt l1 l2 l3 * q := by
      have := mul_lt_mul_of_pos_left hlt hxa
      rwa [← mul_assoc, mul_inv_cancel₀ (ne_of_gt hxa), one_mul] at this
    have h2' : qXrep l1 l2 l3 * p < Real.exp (-2 * l1) * q := by
      have := mul_lt_mul_of_pos_left h1' (qXrep_pos h1 h2 h3)
      rw [show qXrep l1 l2 l3 * (qXatt l1 l2 l3 * q) =
        (qXatt l1 l2 l3 * qXrep l1 l2 l3) * q by ring, hx] at this
      exact this
    have h3' := mul_lt_mul_of_pos_left h2' (Real.exp_pos l1)
    have hre : Real.exp l1 * (Real.exp (-2 * l1) * q) = q0 := by
      dsimp [q0]; rw [← mul_assoc, ← Real.exp_add]; congr 2; ring
    have hle : Real.exp l1 * (qXrep l1 l2 l3 * p) = qXrep l1 l2 l3 * p0 := by dsimp [p0]; ring
    linarith
  have hxr_mul1 : qXrep l1 l2 l3 * (qB l1 l2 l3 * Real.exp l1) =
      qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3 := by
    unfold qXrep; exact div_mul_cancel₀ _ (ne_of_gt (mul_pos hB (Real.exp_pos l1)))
  have hxr_mul2 : qXrep l1 l2 l3 * (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) =
      qB l1 l2 l3 * Real.exp (-l1) := by
    rw [qXrep_eq_alt h1 h2 h3]
    exact div_mul_cancel₀ _ (ne_of_gt (qD_exp_sub_exp_pos h1))
  set p' := qB l1 l2 l3 * q - qA l1 l2 l3 * p
  set q' := qD l1 l2 l3 * q - qB l1 l2 l3 * p
  have hp'_eq : p' = qB l1 l2 l3 * Real.exp l1 * q0 - qA l1 l2 l3 * Real.exp (-l1) * p0 := by
    dsimp [p', p0, q0]; linear_combination -(qB l1 l2 l3 * q - qA l1 l2 l3 * p) * he1
  have hq'_eq : q' = qD l1 l2 l3 * Real.exp l1 * q0 - qB l1 l2 l3 * Real.exp (-l1) * p0 := by
    dsimp [q', p0, q0]; linear_combination -(qD l1 l2 l3 * q - qB l1 l2 l3 * p) * he1
  have hp'_gt : Real.exp l3 * p0 < p' := by
    rw [hp'_eq]
    have := mul_lt_mul_of_pos_left hs0 (mul_pos hB (Real.exp_pos l1))
    nlinarith [hxr_mul1]
  have hq'_gt : Real.exp l3 * q0 < q' := by
    rw [hq'_eq]
    have := mul_lt_mul_of_pos_left hs0 (qD_exp_sub_exp_pos (l2 := l2) (l3 := l3) h1)
    nlinarith [hxr_mul2]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l3) hp0) hp'_gt
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l3) hq0) hq'_gt
  refine ⟨-σ, p', q', by rcases hσ with rfl | rfl <;> simp, hp'_pos, hq'_pos, ?_, ?_, ?_⟩
  · simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · constructor
    · rw [lt_div_iff₀ hp'_pos]
      have hsub := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
      have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
      have hid : q' - qXrep l1 l2 l3 * p' = Real.exp (-l3) * (q0 - qXrep l1 l2 l3 * p0) := by
        rw [hp'_eq, hq'_eq]
        linear_combination q0 * (hsub.trans hch) - q0 * hxr_mul1 +
          p0 * hxr_mul2 - p0 * qXrep l1 l2 l3 * (hsub.trans hch)
      have hpos : 0 < Real.exp (-l3) * (q0 - qXrep l1 l2 l3 * p0) :=
        mul_pos (Real.exp_pos (-l3)) (by linarith)
      linarith
    · have hhi : q' / p' < qD l1 l2 l3 / qB l1 l2 l3 := by
        rw [div_lt_div_iff₀ hp'_pos hB]; dsimp [p', q']
        have hdet := qB_sq_sub_qA_qD h1 h2 h3
        nlinarith
      exact lt_trans hhi (lt_trans (qD_div_qB_lt_qB_div_qA h1 h2 h3) (qB_div_qA_lt_qS2p h1 h2 h3))

lemma qMat_g2_inv_negCone_high {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => qS2m l1 l2 l3 < s)) :
    InNegCone (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3)⁻¹).1) v)
      (conePred l1 l2 l3 (1, false)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g2_inv h1 h2 h3]
  have hB := qB_pos h1 h2 h3
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hs_pq : qS2m l1 l2 l3 * p < q := (lt_div_iff₀ hp).mp hs
  have hqB : qS2m l1 l2 l3 * qB l1 l2 l3 = qA l1 l2 l3 - Real.exp (-l2) := by
    unfold qS2m; exact div_mul_cancel₀ _ (ne_of_gt hB)
  have hqD : qS2m l1 l2 l3 * (qD l1 l2 l3 + Real.exp (-l2)) = qB l1 l2 l3 := by
    rw [qS2m_eq_alt h1 h2 h3]
    exact div_mul_cancel₀ _ (ne_of_gt (add_pos hD (Real.exp_pos (-l2))))
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  set p' := qB l1 l2 l3 * q - qD l1 l2 l3 * p
  set q' := qA l1 l2 l3 * q - qB l1 l2 l3 * p
  have hp'_gt : Real.exp l2 * p < p' := by
    dsimp [p']
    have := mul_lt_mul_of_pos_left hs_pq hB
    nlinarith [hqB, hsub, hch]
  have hq'_gt : Real.exp l2 * q < q' := by
    dsimp [q']
    have hpos_coef : 0 < qA l1 l2 l3 - Real.exp l2 := by linarith [hsub, hch, hD, Real.exp_pos (-l2)]
    have hmul : (qA l1 l2 l3 - Real.exp l2) * (qS2m l1 l2 l3 * p) < (qA l1 l2 l3 - Real.exp l2) * q :=
      mul_lt_mul_of_pos_left hs_pq hpos_coef
    have heq : (qA l1 l2 l3 - Real.exp l2) * qS2m l1 l2 l3 = qB l1 l2 l3 := by
      have := qS2p_mul_qS2m h1 h2 h3
      unfold qS2p at this
      have hBne : qB l1 l2 l3 ≠ 0 := ne_of_gt hB
      field_simp [hBne] at this
      linarith
    nlinarith
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l2) hp) hp'_gt
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l2) hq) hq'_gt
  refine ⟨σ, p', q', hσ, hp'_pos, hq'_pos, ?_, ?_, ?_⟩
  · simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · constructor
    · rw [lt_div_iff₀ hp'_pos]
      have hid : q' - qS2m l1 l2 l3 * p' = Real.exp (-l2) * (q - qS2m l1 l2 l3 * p) := by
        dsimp [p', q']
        linear_combination -q * hqB + p * hqD
      have hpos : 0 < Real.exp (-l2) * (q - qS2m l1 l2 l3 * p) :=
        mul_pos (Real.exp_pos (-l2)) (by linarith)
      linarith
    · have hhi : q' / p' < qA l1 l2 l3 / qB l1 l2 l3 := by
        rw [div_lt_div_iff₀ hp'_pos hB]; dsimp [p', q']
        have hdet := qB_sq_sub_qA_qD h1 h2 h3
        nlinarith
      exact lt_trans hhi (lt_trans (qA_div_qB_lt_qB_div_qD h1 h2 h3) (qB_div_qD_lt_qXrep_inv h1 h2 h3))

lemma qMat_g2_inv_negCone_low {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {v : Fin 2 → ℝ} (hv : InNegCone v (fun s => s < qXatt l1 l2 l3)) :
    InNegCone (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3)⁻¹).1) v)
      (conePred l1 l2 l3 (1, false)) := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  rw [qMat_g2_inv h1 h2 h3]
  have hB := qB_pos h1 h2 h3
  have hA := qA_pos (l2 := l2) (l3 := l3) h1
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have he1 : Real.exp l1 * Real.exp (-l1) = 1 := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
  set p0 := Real.exp (-l1) * p
  set q0 := Real.exp l1 * q
  have hp0 : 0 < p0 := mul_pos (Real.exp_pos (-l1)) hp
  have hq0 : 0 < q0 := mul_pos (Real.exp_pos l1) hq
  have hs0 : qXrep l1 l2 l3 * q0 < p0 := by
    have hx := qXatt_mul_qXrep h1 h2 h3
    have hlt : q < qXatt l1 l2 l3 * p := (div_lt_iff₀ hp).mp hs
    have h1' : qXrep l1 l2 l3 * q < Real.exp (-2 * l1) * p := by
      have := mul_lt_mul_of_pos_left hlt (qXrep_pos h1 h2 h3)
      rw [show qXrep l1 l2 l3 * (qXatt l1 l2 l3 * p) =
        (qXatt l1 l2 l3 * qXrep l1 l2 l3) * p by ring, hx] at this
      exact this
    have h2' := mul_lt_mul_of_pos_left h1' (Real.exp_pos l1)
    have hre : Real.exp l1 * (Real.exp (-2 * l1) * p) = p0 := by
      dsimp [p0]; rw [← mul_assoc, ← Real.exp_add]; congr 2; ring
    have hle : Real.exp l1 * (qXrep l1 l2 l3 * q) = qXrep l1 l2 l3 * q0 := by dsimp [q0]; ring
    linarith
  have hxr_mul1 : qXrep l1 l2 l3 * (qB l1 l2 l3 * Real.exp l1) =
      qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3 := by
    unfold qXrep; exact div_mul_cancel₀ _ (ne_of_gt (mul_pos hB (Real.exp_pos l1)))
  have hxr_mul2 : qXrep l1 l2 l3 * (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) =
      qB l1 l2 l3 * Real.exp (-l1) := by
    rw [qXrep_eq_alt h1 h2 h3]
    exact div_mul_cancel₀ _ (ne_of_gt (qD_exp_sub_exp_pos h1))
  set p' := qD l1 l2 l3 * p - qB l1 l2 l3 * q
  set q' := qB l1 l2 l3 * p - qA l1 l2 l3 * q
  have hp'_eq : p' = qD l1 l2 l3 * Real.exp l1 * p0 - qB l1 l2 l3 * Real.exp (-l1) * q0 := by
    dsimp [p', p0, q0]; linear_combination -(qD l1 l2 l3 * p - qB l1 l2 l3 * q) * he1
  have hq'_eq : q' = qB l1 l2 l3 * Real.exp l1 * p0 - qA l1 l2 l3 * Real.exp (-l1) * q0 := by
    dsimp [q', p0, q0]; linear_combination -(qB l1 l2 l3 * p - qA l1 l2 l3 * q) * he1
  have hp'_gt : Real.exp l3 * p0 < p' := by
    rw [hp'_eq]
    have := mul_lt_mul_of_pos_left hs0 (qD_exp_sub_exp_pos (l2 := l2) (l3 := l3) h1)
    nlinarith [hxr_mul2]
  have hq'_gt : Real.exp l3 * q0 < q' := by
    rw [hq'_eq]
    have := mul_lt_mul_of_pos_left hs0 (mul_pos hB (Real.exp_pos l1))
    nlinarith [hxr_mul1]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l3) hp0) hp'_gt
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l3) hq0) hq'_gt
  refine ⟨-σ, p', q', by rcases hσ with rfl | rfl <;> simp, hp'_pos, hq'_pos, ?_, ?_, ?_⟩
  · simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  · constructor
    · have hlow : qB l1 l2 l3 / qD l1 l2 l3 < q' / p' := by
        rw [div_lt_div_iff₀ hD hp'_pos]; dsimp [p', q']
        have hdet := qB_sq_sub_qA_qD h1 h2 h3
        nlinarith
      exact lt_trans (lt_trans (qS2m_lt_qA_div_qB h1 h2 h3) (qA_div_qB_lt_qB_div_qD h1 h2 h3)) hlow
    · rw [div_lt_iff₀ hp'_pos]
      have hxr := qXrep_pos h1 h2 h3
      have hsub := qD_exp_sub_qA_exp (l2 := l2) (l3 := l3) h1
      have hch : 2 * Real.cosh l3 = Real.exp l3 + Real.exp (-l3) := by rw [Real.cosh_eq]; ring
      have hid : p' - qXrep l1 l2 l3 * q' = Real.exp (-l3) * (p0 - qXrep l1 l2 l3 * q0) := by
        rw [hp'_eq, hq'_eq]
        linear_combination p0 * (hsub.trans hch) - p0 * hxr_mul1 +
          q0 * hxr_mul2 - q0 * qXrep l1 l2 l3 * (hsub.trans hch)
      have hpos : 0 < Real.exp (-l3) * (p0 - qXrep l1 l2 l3 * q0) :=
        mul_pos (Real.exp_pos (-l3)) (by linarith)
      have hlt' : qXrep l1 l2 l3 * q' < p' := by linarith
      have := mul_lt_mul_of_pos_left hlt' (inv_pos.mpr hxr)
      rw [← mul_assoc, inv_mul_cancel₀ (ne_of_gt hxr), one_mul] at this
      exact this

/-- Number of `g₂` or `g₂⁻¹` letters in a free-group word list. -/
def g2Count (L : List (Fin 2 × Bool)) : ℕ :=
  L.countP (fun p => p.1 == 1)

lemma g2Count_append (A B : List (Fin 2 × Bool)) :
    g2Count (A ++ B) = g2Count A + g2Count B := by
  simp [g2Count, List.countP_append]

lemma g2Count_red_step_le {L1 L2 : List (Fin 2 × Bool)} (h : FreeGroup.Red.Step L1 L2) :
    g2Count L2 ≤ g2Count L1 := by
  cases h
  simp only [g2Count, List.countP_append, List.countP_cons]
  omega

lemma g2Count_red_le {L1 L2 : List (Fin 2 × Bool)} (h : FreeGroup.Red L1 L2) :
    g2Count L2 ≤ g2Count L1 := by
  induction h with
  | refl => exact le_rfl
  | tail _ hstep ih => exact le_trans (g2Count_red_step_le hstep) ih

lemma g2Count_reduce_le (L : List (Fin 2 × Bool)) :
    g2Count (FreeGroup.reduce L) ≤ g2Count L :=
  g2Count_red_le FreeGroup.reduce.red

lemma freeGroup_mk_cons (a : Fin 2 × Bool) (rest : List (Fin 2 × Bool)) :
    FreeGroup.mk (a :: rest) =
      (if a.2 then FreeGroup.of a.1 else (FreeGroup.of a.1)⁻¹) * FreeGroup.mk rest := by
  have h1 : a :: rest = [a] ++ rest := rfl
  rw [h1, ← FreeGroup.mul_mk]
  congr 1
  rcases a with ⟨i, b⟩
  cases b
  · simp [FreeGroup.of, FreeGroup.inv_mk, FreeGroup.invRev]
  · simp [FreeGroup.of]

lemma chiralRho_mk_cons (l1 l2 l3 : ℝ) (a : Fin 2 × Bool) (rest : List (Fin 2 × Bool)) :
    (chiralRho l1 l2 l3 (FreeGroup.mk (a :: rest))).1 =
      (chiralRho l1 l2 l3 (if a.2 then FreeGroup.of a.1 else (FreeGroup.of a.1)⁻¹)).1 *
        (chiralRho l1 l2 l3 (FreeGroup.mk rest)).1 := by
  rw [freeGroup_mk_cons, map_mul, Matrix.SpecialLinearGroup.coe_mul]

lemma posQuad_of_g2Count_zero {l1 l2 l3 : ℝ} (L : List (Fin 2 × Bool)) (h0 : g2Count L = 0)
    {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    0 < Matrix.mulVec (qMat (chiralRho l1 l2 l3 (FreeGroup.mk L)).1) u 0 ∧
    0 < Matrix.mulVec (qMat (chiralRho l1 l2 l3 (FreeGroup.mk L)).1) u 1 := by
  induction L with
  | nil =>
    have h1 : FreeGroup.mk ([] : List (Fin 2 × Bool)) = 1 := rfl
    rw [h1, map_one, Matrix.SpecialLinearGroup.coe_one, qMat_one, Matrix.one_mulVec]
    exact ⟨hu0, hu1⟩
  | cons a rest ih =>
    have ha0 : a.1 = 0 := by
      simp only [g2Count, List.countP_cons] at h0
      match ha : a.1 with
      | 0 => rfl
      | 1 => simp [ha] at h0
    have hr0 : g2Count rest = 0 := by
      simp only [g2Count, List.countP_cons, ha0] at h0
      simpa [g2Count] using h0
    obtain ⟨hv0, hv1⟩ := ih hr0
    rw [chiralRho_mk_cons, qMat_mul, ← Matrix.mulVec_mulVec]
    cases hb : a.2
    · simp only [Bool.false_eq_true, ↓reduceIte, ha0, map_inv]
      change 0 < Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g1)⁻¹).1) _ 0 ∧
        0 < Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g1)⁻¹).1) _ 1
      rw [chiralRho_g1]
      exact qMat_g1_inv_posQuad hv0 hv1
    · simp only [↓reduceIte, ha0]
      change 0 < Matrix.mulVec (qMat (chiralRho l1 l2 l3 g1).1) _ 0 ∧
        0 < Matrix.mulVec (qMat (chiralRho l1 l2 l3 g1).1) _ 1
      rw [chiralRho_g1]
      exact qMat_g1_posQuad hv0 hv1

/-- 4-Cone Schottky Ping-Pong Theorem: any reduced word `h :: rest` containing at least one `g₂±¹`
maps the positive quadrant `ℝ_{>0}²` into the disjoint cone `conePred h`. -/
lemma pingPong_negCone {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (h : Fin 2 × Bool) (rest : List (Fin 2 × Bool))
    (hred : FreeGroup.IsReduced (h :: rest))
    (hg2 : 0 < g2Count (h :: rest))
    {u : Fin 2 → ℝ} (hu0 : 0 < u 0) (hu1 : 0 < u 1) :
    InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 (FreeGroup.mk (h :: rest))).1) u)
      (conePred l1 l2 l3 h) := by
  induction rest generalizing h with
  | nil =>
    have hh1 : h.1 = 1 := by
      simp only [g2Count, List.countP_cons, List.countP_nil] at hg2
      match hh : h.1 with
      | 0 => simp [hh] at hg2
      | 1 => rfl
    rw [chiralRho_mk_cons, qMat_mul, ← Matrix.mulVec_mulVec]
    have hnil : Matrix.mulVec (qMat (chiralRho l1 l2 l3 (FreeGroup.mk [])).1) u = u := by
      have : FreeGroup.mk ([] : List (Fin 2 × Bool)) = 1 := rfl
      rw [this, map_one, Matrix.SpecialLinearGroup.coe_one, qMat_one, Matrix.one_mulVec]
    rw [hnil]
    rcases h with ⟨i, b⟩
    dsimp at hh1; subst hh1
    cases b
    · simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
      change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g2)⁻¹).1) u) _
      rw [chiralRho_g2]
      exact qMat_g2_inv_of_posQuad h1 h2 h3 hu0 hu1
    · simp only [↓reduceIte]
      change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g2).1) u) _
      rw [chiralRho_g2]
      exact qMat_g2_of_posQuad h1 h2 h3 hu0 hu1
  | cons h' rest' ih =>
    by_cases hr0 : g2Count (h' :: rest') = 0
    · have hh1 : h.1 = 1 := by
        have hstep : g2Count (h :: h' :: rest') =
            (if (h.1 == 1) then 1 else 0) + g2Count (h' :: rest') := by
          simp only [g2Count, List.countP_cons, add_comm]
        rw [hr0, add_zero] at hstep
        match hh : h.1 with
        | 0 => simp [hh] at hstep; omega
        | 1 => rfl
      obtain ⟨hv0, hv1⟩ := posQuad_of_g2Count_zero (l1 := l1) (l2 := l2) (l3 := l3)
        (h' :: rest') hr0 hu0 hu1
      rw [chiralRho_mk_cons, qMat_mul, ← Matrix.mulVec_mulVec]
      rcases h with ⟨i, b⟩
      dsimp at hh1; subst hh1
      cases b
      · simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g2)⁻¹).1) _) _
        rw [chiralRho_g2]
        exact qMat_g2_inv_of_posQuad h1 h2 h3 hv0 hv1
      · simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g2).1) _) _
        rw [chiralRho_g2]
        exact qMat_g2_of_posQuad h1 h2 h3 hv0 hv1
    · have hr_pos : 0 < g2Count (h' :: rest') := Nat.pos_of_ne_zero hr0
      rw [FreeGroup.IsReduced, List.isChain_cons_cons] at hred
      have hcompat : h.1 = h'.1 → h.2 = h'.2 := hred.1
      have hred' : FreeGroup.IsReduced (h' :: rest') := hred.2
      have hv := ih h' hred' hr_pos
      rw [chiralRho_mk_cons, qMat_mul, ← Matrix.mulVec_mulVec]
      have hord1 := qXatt_lt_qXrep h1 h2 h3
      have hord2 := qXrep_lt_qD_div_qB h1 h2 h3
      have hord3 := qD_div_qB_lt_qB_div_qA h1 h2 h3
      have hord4 := qB_div_qA_lt_qS2p h1 h2 h3
      have hord5 := qS2p_lt_one h1 h2 h3
      have hord6 := one_lt_qS2m h1 h2 h3
      have hord7 := qS2m_lt_qA_div_qB h1 h2 h3
      have hord8 := qA_div_qB_lt_qB_div_qD h1 h2 h3
      have hord9 := qB_div_qD_lt_qXrep_inv h1 h2 h3
      have hord10 := qXrep_inv_lt_qXatt_inv h1 h2 h3
      rcases h with ⟨i, b⟩
      rcases h' with ⟨i', b'⟩
      match i, b, i', b' with
      | 0, true, 0, false => exact absurd (hcompat rfl) (by decide)
      | 0, false, 0, true => exact absurd (hcompat rfl) (by decide)
      | 1, true, 1, false => exact absurd (hcompat rfl) (by decide)
      | 1, false, 1, true => exact absurd (hcompat rfl) (by decide)
      | 0, true, 0, true =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g1).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 0, true, 1, true =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g1).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 0, true, 1, false =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g1).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; exact hP.2⟩
      | 0, false, 0, false =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g1)⁻¹).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_inv_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 0, false, 1, true =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g1)⁻¹).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_inv_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; exact hP.1⟩
      | 0, false, 1, false =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g1)⁻¹).1) _) _
        rw [chiralRho_g1]
        apply qMat_g1_inv_negCone h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 1, true, 0, true =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g2).1) _) _
        rw [chiralRho_g2]
        apply qMat_g2_negCone_low h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 1, true, 1, true =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g2).1) _) _
        rw [chiralRho_g2]
        apply qMat_g2_negCone_low h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; exact hP.2⟩
      | 1, true, 0, false =>
        simp only [↓reduceIte]
        change InNegCone (Matrix.mulVec (qMat (chiralRho l1 l2 l3 g2).1) _) _
        rw [chiralRho_g2]
        exact qMat_g2_negCone_high h1 h2 h3 hv
      | 1, false, 0, false =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g2)⁻¹).1) _) _
        rw [chiralRho_g2]
        apply qMat_g2_inv_negCone_high h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; linarith⟩
      | 1, false, 1, false =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g2)⁻¹).1) _) _
        rw [chiralRho_g2]
        apply qMat_g2_inv_negCone_high h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; exact hP.1⟩
      | 1, false, 0, true =>
        simp only [Bool.false_eq_true, ↓reduceIte, map_inv]
        change InNegCone (Matrix.mulVec (qMat ((chiralRho l1 l2 l3 g2)⁻¹).1) _) _
        rw [chiralRho_g2]
        apply qMat_g2_inv_negCone_low h1 h2 h3
        rcases hv with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
        exact ⟨σ, p, q, hσ, hp, hq, h0, h1', by dsimp [conePred] at hP; exact hP.2⟩

/-! #### The 4 Componentwise Peeling Lemmas -/

lemma peel_g2_qVec {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {uA v : Fin 2 → ℝ} (hu0 : 0 < uA 0) (hu1 : 0 < uA 1)
    (hv : InNegCone v (fun s => s < qS2p l1 l2 l3)) :
    Real.exp l2 * |symplecticPair uA v| <
      |symplecticPair uA (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) v)| := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  have hB := qB_pos h1 h2 h3
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hs_pq : q < qS2p l1 l2 l3 * p := (div_lt_iff₀ hp).mp hs
  have hqB : qS2p l1 l2 l3 * qB l1 l2 l3 = qA l1 l2 l3 - Real.exp l2 := by
    unfold qS2p; exact div_mul_cancel₀ _ (ne_of_gt hB)
  have hqD : qS2p l1 l2 l3 * (qD l1 l2 l3 + Real.exp l2) = qB l1 l2 l3 := by
    rw [qS2p_eq_alt h1 h2 h3]; exact div_mul_cancel₀ _ (ne_of_gt (add_pos hD (Real.exp_pos l2)))
  set p' := qA l1 l2 l3 * p - qB l1 l2 l3 * q
  set q' := qB l1 l2 l3 * p - qD l1 l2 l3 * q
  have hp' : Real.exp l2 * p < p' := by
    dsimp [p']
    have := mul_lt_mul_of_pos_left hs_pq hB; nlinarith [hqB]
  have hq' : Real.exp l2 * q < q' := by
    dsimp [q']
    have := mul_lt_mul_of_pos_left hs_pq (add_pos hD (Real.exp_pos l2)); nlinarith [hqD]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l2) hp) hp'
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l2) hq) hq'
  have hv_pair : |symplecticPair uA v| = uA 1 * p + uA 0 * q := by
    simp only [symplecticPair, hv0, hv1]
    have hpos : 0 < uA 1 * p + uA 0 * q := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p) - uA 0 * -(1 * q) = uA 1 * p + uA 0 * q by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p) - uA 0 * -(-1 * q) = -(uA 1 * p + uA 0 * q) by ring, abs_neg,
        abs_of_pos hpos]
  have hv'_cone : InNegCone (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) v) (fun _ => True) := by
    rw [qMat_g2 h1 h2 h3]
    refine ⟨σ, p', q', hσ, hp'_pos, hq'_pos, ?_, ?_, trivial⟩
    · simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    · simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
  have hv'_pair : |symplecticPair uA (Matrix.mulVec (qMat (wormholeGen2 l1 l2 l3).1) v)| =
      uA 1 * p' + uA 0 * q' := by
    rw [qMat_g2 h1 h2 h3]
    have hw0 : Matrix.mulVec !![qA l1 l2 l3, qB l1 l2 l3; -qB l1 l2 l3, -qD l1 l2 l3] v 0 = σ * p' := by
      simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    have hw1 : Matrix.mulVec !![qA l1 l2 l3, qB l1 l2 l3; -qB l1 l2 l3, -qD l1 l2 l3] v 1 = -(σ * q') := by
      simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    simp only [symplecticPair, hw0, hw1]
    have hpos : 0 < uA 1 * p' + uA 0 * q' := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p') - uA 0 * -(1 * q') = uA 1 * p' + uA 0 * q' by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p') - uA 0 * -(-1 * q') = -(uA 1 * p' + uA 0 * q') by ring, abs_neg,
        abs_of_pos hpos]
  rw [hv_pair, hv'_pair]
  nlinarith

lemma peel_g2_inv_qVec {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {uA v : Fin 2 → ℝ} (hu0 : 0 < uA 0) (hu1 : 0 < uA 1)
    (hv : InNegCone v (fun s => qS2m l1 l2 l3 < s)) :
    Real.exp l2 * |symplecticPair uA v| <
      |symplecticPair uA (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3)⁻¹).1) v)| := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  have hB := qB_pos h1 h2 h3
  have hD := qD_pos (l2 := l2) (l3 := l3) h1
  have hs_pq : qS2m l1 l2 l3 * p < q := (lt_div_iff₀ hp).mp hs
  have hqB : qS2m l1 l2 l3 * qB l1 l2 l3 = qA l1 l2 l3 - Real.exp (-l2) := by
    unfold qS2m; exact div_mul_cancel₀ _ (ne_of_gt hB)
  have hsub := qA_sub_qD (l2 := l2) (l3 := l3) h1
  have hch : 2 * Real.cosh l2 = Real.exp l2 + Real.exp (-l2) := by rw [Real.cosh_eq]; ring
  set p' := qB l1 l2 l3 * q - qD l1 l2 l3 * p
  set q' := qA l1 l2 l3 * q - qB l1 l2 l3 * p
  have hp' : Real.exp l2 * p < p' := by
    dsimp [p']; have := mul_lt_mul_of_pos_left hs_pq hB; nlinarith [hqB, hsub, hch]
  have hq' : Real.exp l2 * q < q' := by
    dsimp [q']
    have hpos_coef : 0 < qA l1 l2 l3 - Real.exp l2 := by linarith [hsub, hch, hD, Real.exp_pos (-l2)]
    have hmul : (qA l1 l2 l3 - Real.exp l2) * (qS2m l1 l2 l3 * p) < (qA l1 l2 l3 - Real.exp l2) * q :=
      mul_lt_mul_of_pos_left hs_pq hpos_coef
    have heq : (qA l1 l2 l3 - Real.exp l2) * qS2m l1 l2 l3 = qB l1 l2 l3 := by
      have := qS2p_mul_qS2m h1 h2 h3
      unfold qS2p at this
      have hBne : qB l1 l2 l3 ≠ 0 := ne_of_gt hB
      field_simp [hBne] at this; linarith
    nlinarith
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l2) hp) hp'
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l2) hq) hq'
  have hv_pair : |symplecticPair uA v| = uA 1 * p + uA 0 * q := by
    simp only [symplecticPair, hv0, hv1]
    have hpos : 0 < uA 1 * p + uA 0 * q := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p) - uA 0 * -(1 * q) = uA 1 * p + uA 0 * q by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p) - uA 0 * -(-1 * q) = -(uA 1 * p + uA 0 * q) by ring, abs_neg,
        abs_of_pos hpos]
  have hv'_pair : |symplecticPair uA (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3)⁻¹).1) v)| =
      uA 1 * p' + uA 0 * q' := by
    rw [qMat_g2_inv h1 h2 h3]
    have hw0 : Matrix.mulVec !![-qD l1 l2 l3, -qB l1 l2 l3; qB l1 l2 l3, qA l1 l2 l3] v 0 = σ * p' := by
      simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    have hw1 : Matrix.mulVec !![-qD l1 l2 l3, -qB l1 l2 l3; qB l1 l2 l3, qA l1 l2 l3] v 1 = -(σ * q') := by
      simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    simp only [symplecticPair, hw0, hw1]
    have hpos : 0 < uA 1 * p' + uA 0 * q' := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p') - uA 0 * -(1 * q') = uA 1 * p' + uA 0 * q' by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p') - uA 0 * -(-1 * q') = -(uA 1 * p' + uA 0 * q') by ring, abs_neg,
        abs_of_pos hpos]
  rw [hv_pair, hv'_pair]
  nlinarith

lemma peel_g2_g1_inv_qVec {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {uA v : Fin 2 → ℝ} (hu0 : 0 < uA 0) (hu1 : 0 < uA 1)
    (hv : InNegCone v (fun s => qXrep l1 l2 l3 < s)) :
    Real.exp l3 * |symplecticPair uA v| <
      |symplecticPair uA
        (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3).1 * ((wormholeGen1 l1)⁻¹).1)) v)| := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  have hB := qB_pos h1 h2 h3
  have hs_pq : qXrep l1 l2 l3 * p < q := (lt_div_iff₀ hp).mp hs
  have hxr1 : qXrep l1 l2 l3 * (qB l1 l2 l3 * Real.exp l1) =
      qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3 := by
    unfold qXrep; exact div_mul_cancel₀ _ (ne_of_gt (mul_pos hB (Real.exp_pos l1)))
  have hxr2 : qXrep l1 l2 l3 * (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) =
      qB l1 l2 l3 * Real.exp (-l1) := by
    rw [qXrep_eq_alt h1 h2 h3]; exact div_mul_cancel₀ _ (ne_of_gt (qD_exp_sub_exp_pos h1))
  set p' := qB l1 l2 l3 * Real.exp l1 * q - qA l1 l2 l3 * Real.exp (-l1) * p
  set q' := qD l1 l2 l3 * Real.exp l1 * q - qB l1 l2 l3 * Real.exp (-l1) * p
  have hp' : Real.exp l3 * p < p' := by
    dsimp [p']; have := mul_lt_mul_of_pos_left hs_pq (mul_pos hB (Real.exp_pos l1)); nlinarith [hxr1]
  have hq' : Real.exp l3 * q < q' := by
    dsimp [q']; have := mul_lt_mul_of_pos_left hs_pq (qD_exp_sub_exp_pos (l2 := l2) (l3 := l3) h1)
    nlinarith [hxr2]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l3) hp) hp'
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l3) hq) hq'
  have hv_pair : |symplecticPair uA v| = uA 1 * p + uA 0 * q := by
    simp only [symplecticPair, hv0, hv1]
    have hpos : 0 < uA 1 * p + uA 0 * q := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p) - uA 0 * -(1 * q) = uA 1 * p + uA 0 * q by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p) - uA 0 * -(-1 * q) = -(uA 1 * p + uA 0 * q) by ring, abs_neg,
        abs_of_pos hpos]
  have hv'_pair : |symplecticPair uA
      (Matrix.mulVec (qMat ((wormholeGen2 l1 l2 l3).1 * ((wormholeGen1 l1)⁻¹).1)) v)| =
      uA 1 * p' + uA 0 * q' := by
    rw [qMat_mul, qMat_g2 h1 h2 h3, qMat_g1_inv, ← Matrix.mulVec_mulVec]
    have hw0 : (Matrix.mulVec !![qA l1 l2 l3, qB l1 l2 l3; -qB l1 l2 l3, -qD l1 l2 l3]
        (Matrix.mulVec !![Real.exp (-l1), 0; 0, Real.exp l1] v)) 0 = (-σ) * p' := by
      simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    have hw1 : (Matrix.mulVec !![qA l1 l2 l3, qB l1 l2 l3; -qB l1 l2 l3, -qD l1 l2 l3]
        (Matrix.mulVec !![Real.exp (-l1), 0; 0, Real.exp l1] v)) 1 = -((-σ) * q') := by
      simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    simp only [symplecticPair, hw0, hw1]
    have hpos : 0 < uA 1 * p' + uA 0 * q' := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (-1 * p') - uA 0 * -(-1 * q') = -(uA 1 * p' + uA 0 * q') by ring, abs_neg,
        abs_of_pos hpos]
    · rw [show uA 1 * (- -1 * p') - uA 0 * -(- -1 * q') = uA 1 * p' + uA 0 * q' by ring,
        abs_of_pos hpos]
  rw [hv_pair, hv'_pair]
  nlinarith

lemma peel_g2_inv_g1_qVec {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    {uA v : Fin 2 → ℝ} (hu0 : 0 < uA 0) (hu1 : 0 < uA 1)
    (hv : InNegCone v (fun s => s < (qXrep l1 l2 l3)⁻¹)) :
    Real.exp l3 * |symplecticPair uA v| <
      |symplecticPair uA
        (Matrix.mulVec (qMat (((wormholeGen2 l1 l2 l3)⁻¹).1 * (wormholeGen1 l1).1)) v)| := by
  rcases hv with ⟨σ, p, q, hσ, hp, hq, hv0, hv1, hs⟩
  have hB := qB_pos h1 h2 h3
  have hxr := qXrep_pos h1 h2 h3
  have hs_pq : qXrep l1 l2 l3 * q < p := by
    have h1' : q < (qXrep l1 l2 l3)⁻¹ * p := (div_lt_iff₀ hp).mp hs
    have h2' := mul_lt_mul_of_pos_left h1' hxr
    rwa [← mul_assoc, mul_inv_cancel₀ (ne_of_gt hxr), one_mul] at h2'
  have hxr1 : qXrep l1 l2 l3 * (qB l1 l2 l3 * Real.exp l1) =
      qA l1 l2 l3 * Real.exp (-l1) + Real.exp l3 := by
    unfold qXrep; exact div_mul_cancel₀ _ (ne_of_gt (mul_pos hB (Real.exp_pos l1)))
  have hxr2 : qXrep l1 l2 l3 * (qD l1 l2 l3 * Real.exp l1 - Real.exp l3) =
      qB l1 l2 l3 * Real.exp (-l1) := by
    rw [qXrep_eq_alt h1 h2 h3]; exact div_mul_cancel₀ _ (ne_of_gt (qD_exp_sub_exp_pos h1))
  set p' := qD l1 l2 l3 * Real.exp l1 * p - qB l1 l2 l3 * Real.exp (-l1) * q
  set q' := qB l1 l2 l3 * Real.exp l1 * p - qA l1 l2 l3 * Real.exp (-l1) * q
  have hp' : Real.exp l3 * p < p' := by
    dsimp [p']; have := mul_lt_mul_of_pos_left hs_pq (qD_exp_sub_exp_pos (l2 := l2) (l3 := l3) h1)
    nlinarith [hxr2]
  have hq' : Real.exp l3 * q < q' := by
    dsimp [q']; have := mul_lt_mul_of_pos_left hs_pq (mul_pos hB (Real.exp_pos l1)); nlinarith [hxr1]
  have hp'_pos : 0 < p' := lt_trans (mul_pos (Real.exp_pos l3) hp) hp'
  have hq'_pos : 0 < q' := lt_trans (mul_pos (Real.exp_pos l3) hq) hq'
  have hv_pair : |symplecticPair uA v| = uA 1 * p + uA 0 * q := by
    simp only [symplecticPair, hv0, hv1]
    have hpos : 0 < uA 1 * p + uA 0 * q := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (1 * p) - uA 0 * -(1 * q) = uA 1 * p + uA 0 * q by ring, abs_of_pos hpos]
    · rw [show uA 1 * (-1 * p) - uA 0 * -(-1 * q) = -(uA 1 * p + uA 0 * q) by ring, abs_neg,
        abs_of_pos hpos]
  have hv'_pair : |symplecticPair uA
      (Matrix.mulVec (qMat (((wormholeGen2 l1 l2 l3)⁻¹).1 * (wormholeGen1 l1).1)) v)| =
      uA 1 * p' + uA 0 * q' := by
    rw [qMat_mul, qMat_g2_inv h1 h2 h3, qMat_g1, ← Matrix.mulVec_mulVec]
    have hw0 : (Matrix.mulVec !![-qD l1 l2 l3, -qB l1 l2 l3; qB l1 l2 l3, qA l1 l2 l3]
        (Matrix.mulVec !![Real.exp l1, 0; 0, Real.exp (-l1)] v)) 0 = (-σ) * p' := by
      simp [p', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    have hw1 : (Matrix.mulVec !![-qD l1 l2 l3, -qB l1 l2 l3; qB l1 l2 l3, qA l1 l2 l3]
        (Matrix.mulVec !![Real.exp l1, 0; 0, Real.exp (-l1)] v)) 1 = -((-σ) * q') := by
      simp [q', Matrix.mulVec, dotProduct, Fin.sum_univ_two, hv0, hv1]; ring
    simp only [symplecticPair, hw0, hw1]
    have hpos : 0 < uA 1 * p' + uA 0 * q' := by positivity
    rcases hσ with rfl | rfl
    · rw [show uA 1 * (-1 * p') - uA 0 * -(-1 * q') = -(uA 1 * p' + uA 0 * q') by ring, abs_neg,
        abs_of_pos hpos]
    · rw [show uA 1 * (- -1 * p') - uA 0 * -(- -1 * q') = uA 1 * p' + uA 0 * q' by ring,
        abs_of_pos hpos]
  rw [hv_pair, hv'_pair]
  nlinarith

/-! #### Word splitting and strong induction on `g2Count` -/

def splitLeadingG1 : List (Fin 2 × Bool) → ℤ × List (Fin 2 × Bool)
  | (0, true) :: rest =>
    let r := splitLeadingG1 rest
    (r.1 + 1, r.2)
  | (0, false) :: rest =>
    let r := splitLeadingG1 rest
    (r.1 - 1, r.2)
  | L => (0, L)

lemma splitLeadingG1_mk (L : List (Fin 2 × Bool)) :
    FreeGroup.mk L = g1 ^ (splitLeadingG1 L).1 * FreeGroup.mk (splitLeadingG1 L).2 := by
  induction L with
  | nil => simp [splitLeadingG1]
  | cons a rest ih =>
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true =>
      simp only [splitLeadingG1]
      rw [freeGroup_mk_cons, ih]
      simp only [↓reduceIte]
      change g1 * (g1 ^ (splitLeadingG1 rest).1 * FreeGroup.mk (splitLeadingG1 rest).2) =
        g1 ^ ((splitLeadingG1 rest).1 + 1) * FreeGroup.mk (splitLeadingG1 rest).2
      rw [← mul_assoc, ← zpow_one_add, add_comm (1 : ℤ)]
    | 0, false =>
      simp only [splitLeadingG1]
      rw [freeGroup_mk_cons, ih]
      simp only [Bool.false_eq_true, ↓reduceIte]
      change g1⁻¹ * (g1 ^ (splitLeadingG1 rest).1 * FreeGroup.mk (splitLeadingG1 rest).2) =
        g1 ^ ((splitLeadingG1 rest).1 - 1) * FreeGroup.mk (splitLeadingG1 rest).2
      rw [← mul_assoc, ← zpow_neg_one, ← zpow_add, add_comm (-1 : ℤ), ← sub_eq_add_neg]
    | 1, true => simp [splitLeadingG1]
    | 1, false => simp [splitLeadingG1]

lemma splitLeadingG1_g2Count (L : List (Fin 2 × Bool)) :
    g2Count (splitLeadingG1 L).2 = g2Count L := by
  induction L with
  | nil => rfl
  | cons a rest ih =>
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true => simpa [splitLeadingG1, g2Count] using ih
    | 0, false => simpa [splitLeadingG1, g2Count] using ih
    | 1, true => rfl
    | 1, false => rfl

lemma splitLeadingG1_isReduced {L : List (Fin 2 × Bool)} (hred : FreeGroup.IsReduced L) :
    FreeGroup.IsReduced (splitLeadingG1 L).2 := by
  induction L with
  | nil => exact hred
  | cons a rest ih =>
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true =>
      simp only [splitLeadingG1]
      exact ih (by cases rest with | nil => exact List.IsChain.nil | cons _ _ => exact (List.isChain_cons_cons.mp hred).2)
    | 0, false =>
      simp only [splitLeadingG1]
      exact ih (by cases rest with | nil => exact List.IsChain.nil | cons _ _ => exact (List.isChain_cons_cons.mp hred).2)
    | 1, true => exact hred
    | 1, false => exact hred

lemma splitLeadingG1_head {L : List (Fin 2 × Bool)} {h : Fin 2 × Bool} {rest : List (Fin 2 × Bool)}
    (heq : (splitLeadingG1 L).2 = h :: rest) : h.1 = 1 := by
  induction L with
  | nil => simp [splitLeadingG1] at heq
  | cons a t ih =>
    rcases a with ⟨i, b⟩
    match i, b with
    | 0, true => exact ih (by simpa [splitLeadingG1] using heq)
    | 0, false => exact ih (by simpa [splitLeadingG1] using heq)
    | 1, true =>
      simp only [splitLeadingG1] at heq
      have := (List.cons.inj heq).1; rw [← this]
    | 1, false =>
      simp only [splitLeadingG1] at heq
      have := (List.cons.inj heq).1; rw [← this]

lemma splitLeadingG1_nil_of_g2Count_zero {L : List (Fin 2 × Bool)} (h0 : g2Count L = 0) :
    (splitLeadingG1 L).2 = [] := by
  cases h : (splitLeadingG1 L).2 with
  | nil => rfl
  | cons a rest =>
    have ha1 := splitLeadingG1_head h
    have hc := splitLeadingG1_g2Count L
    rw [h, h0] at hc
    simp [g2Count, ha1] at hc

def g1PowList (k : ℤ) : List (Fin 2 × Bool) :=
  if 0 ≤ k then List.replicate k.toNat (0, true) else List.replicate (-k).toNat (0, false)

lemma freeGroup_mk_g1PowList (k : ℤ) : FreeGroup.mk (g1PowList k) = g1 ^ k := by
  unfold g1PowList
  have hrep : ∀ (p : ℕ) (b : Bool),
      FreeGroup.mk (List.replicate p (0, b)) = (if b then g1 else g1⁻¹) ^ p := by
    intro p b
    induction p with
    | zero => rfl
    | succ p ih =>
      rw [List.replicate_succ, freeGroup_mk_cons, ih, pow_succ']
      cases b <;> rfl
  split_ifs with hk
  · rw [hrep]; simp only [↓reduceIte]
    have : k = (k.toNat : ℤ) := (Int.toNat_of_nonneg hk).symm
    conv_rhs => rw [this]
    exact (zpow_natCast g1 k.toNat).symm
  · rw [hrep]; simp only [Bool.false_eq_true, ↓reduceIte]
    have : k = -((-k).toNat : ℤ) := by
      have := Int.toNat_of_nonneg (by omega : 0 ≤ -k); omega
    conv_rhs => rw [this]
    rw [zpow_neg, zpow_natCast, inv_pow]

lemma g2Count_g1PowList (k : ℤ) : g2Count (g1PowList k) = 0 := by
  unfold g1PowList g2Count
  split_ifs <;> simp [List.countP_replicate]

lemma g2Count_mul_g1Pow_le (k : ℤ) (L : List (Fin 2 × Bool)) :
    g2Count (g1 ^ k * FreeGroup.mk L).toWord ≤ g2Count L := by
  rw [← freeGroup_mk_g1PowList k, FreeGroup.mul_mk, FreeGroup.toWord_mk]
  calc
    g2Count (FreeGroup.reduce (g1PowList k ++ L))
      ≤ g2Count (g1PowList k ++ L) := g2Count_reduce_le _
    _ = g2Count (g1PowList k) + g2Count L := g2Count_append _ _
    _ = g2Count L := by rw [g2Count_g1PowList, zero_add]

/-- Every `IntervalCandidate` on a Boundary 1 interval `(ua, ub) × (va, vb)` reduces to one of
the four simple classes `SimpleCand` without increasing area. -/
theorem reduce_intervalCandidate_to_simple (W : ThreeBoundaryWormhole)
    {ua ub va vb : ℝ} (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi)
    (c : IntervalCandidate) :
    ∃ s : SimpleCand, simpleArea W ua ub va vb s ≤ intervalCandidateArea W ua ub va vb c := by
  induction hn : g2Count c.openWord.toWord using Nat.strong_induction_on generalizing c with
  | _ n ih =>
    set L := c.openWord.toWord
    have hL_mk : FreeGroup.mk L = c.openWord := FreeGroup.mk_toWord
    have hL_red : FreeGroup.IsReduced L := FreeGroup.isReduced_toWord
    set k0 := (splitLeadingG1 L).1
    set L1 := (splitLeadingG1 L).2
    have hsplit_mk : c.openWord = g1 ^ k0 * FreeGroup.mk L1 := by
      rw [← hL_mk]; exact splitLeadingG1_mk L
    have hL1_count : g2Count L1 = n := by rw [← hn]; exact splitLeadingG1_g2Count L
    have hL1_red : FreeGroup.IsReduced L1 := splitLeadingG1_isReduced hL_red
    by_cases hn0 : n = 0
    · have hL1_nil : L1 = [] := splitLeadingG1_nil_of_g2Count_zero (by rw [hn, hn0])
      have hw : c.openWord = g1 ^ k0 := by
        rw [hsplit_mk, hL1_nil]; change g1 ^ k0 * 1 = g1 ^ k0; rw [mul_one]
      exact reduce_r0 W hab hba hvb hbv c k0 hw
    · -- n ≥ 1, so L1 is nonempty and starts with (1, b1)
      cases hL1_eq : L1 with
      | nil => simp [hL1_eq, g2Count] at hL1_count; exact absurd hL1_count.symm hn0
      | cons a1 L2 =>
        have ha1 : a1.1 = 1 := splitLeadingG1_head hL1_eq
        rcases a1 with ⟨i1, b1⟩
        dsimp at ha1; subst ha1
        have hL2_count : g2Count L2 = n - 1 := by
          rw [hL1_eq] at hL1_count
          simp only [g2Count, List.countP_cons, beq_self_eq_true, ↓reduceIte] at hL1_count
          dsimp [g2Count]; omega
        have hL2_red : FreeGroup.IsReduced L2 := by
          rw [hL1_eq] at hL1_red
          cases L2 with
          | nil => exact List.IsChain.nil
          | cons _ _ => exact (List.isChain_cons_cons.mp hL1_red).2
        by_cases hn1 : n = 1
        · -- r = 1: L2 has g2Count = 0, so FreeGroup.mk L2 = g1 ^ k2
          have hL2_zero : g2Count L2 = 0 := by omega
          set k2 := (splitLeadingG1 L2).1
          have hL2_nil : (splitLeadingG1 L2).2 = [] := splitLeadingG1_nil_of_g2Count_zero hL2_zero
          have hL2_mk : FreeGroup.mk L2 = g1 ^ k2 := by
            have := splitLeadingG1_mk L2
            rw [hL2_nil] at this
            simpa [show FreeGroup.mk ([] : List (Fin 2 × Bool)) = 1 from rfl] using this
          rw [hL1_eq, freeGroup_mk_cons, hL2_mk] at hsplit_mk
          cases b1
          · simp only [Bool.false_eq_true, ↓reduceIte] at hsplit_mk
            have hw : c.openWord = g1 ^ k0 * g2⁻¹ * g1 ^ k2 := by
              rw [hsplit_mk, mul_assoc]; rfl
            exact reduce_r1_inv W hab hba hvb hbv c k0 k2 hw
          · simp only [↓reduceIte] at hsplit_mk
            have hw : c.openWord = g1 ^ k0 * g2 * g1 ^ k2 := by
              rw [hsplit_mk, mul_assoc]; rfl
            exact reduce_r1_pos W hab hba hvb hbv c k0 k2 hw
        · -- n ≥ 2: L2 has g2Count = n - 1 ≥ 1, so peel one cuff via Q-basis ping-pong!
          have hn2 : 2 ≤ n := by omega
          have hL2_pos : 0 < g2Count L2 := by omega
          cases hL2_eq : L2 with
          | nil => simp [hL2_eq, g2Count] at hL2_pos
          | cons a2 L3 =>
            rw [hL1_eq, hL2_eq, FreeGroup.IsReduced, List.isChain_cons_cons] at hL1_red
            have hcompat12 : (1 : Fin 2) = a2.1 → b1 = a2.2 := hL1_red.1
            have hL2_red' : FreeGroup.IsReduced (a2 :: L3) := hL1_red.2
            have hL2_pos' : 0 < g2Count (a2 :: L3) := by rwa [← hL2_eq]
            have hord1 : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                qXatt l1 l2 l3 < qS2p l1 l2 l3 := fun h1 h2 h3 =>
              lt_trans (qXatt_lt_qXrep h1 h2 h3)
                (lt_trans (qXrep_lt_qD_div_qB h1 h2 h3)
                  (lt_trans (qD_div_qB_lt_qB_div_qA h1 h2 h3) (qB_div_qA_lt_qS2p h1 h2 h3)))
            have hord2 : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                qS2m l1 l2 l3 < (qXatt l1 l2 l3)⁻¹ := fun h1 h2 h3 =>
              lt_trans (qS2m_lt_qA_div_qB h1 h2 h3)
                (lt_trans (qA_div_qB_lt_qB_div_qD h1 h2 h3)
                  (lt_trans (qB_div_qD_lt_qXrep_inv h1 h2 h3) (qXrep_inv_lt_qXatt_inv h1 h2 h3)))
            -- Helper: lift Q-basis symplectic inequality back to chiralPair after shifting g1^k0
            have lift_qVec : ∀ {l1 l2 l3 a b : ℝ} {w_peel w_tail : FreeGroup (Fin 2)} {cost : ℝ},
                0 < l1 →
                (∀ {uA : Fin 2 → ℝ}, 0 < uA 0 → 0 < uA 1 →
                  Real.exp cost *
                    |symplecticPair uA (qVec (Matrix.mulVec (chiralRho l1 l2 l3 w_tail).1
                      (boundaryVec l1 b)))| <
                  |symplecticPair uA (Matrix.mulVec (qMat (chiralRho l1 l2 l3 w_peel).1)
                    (qVec (Matrix.mulVec (chiralRho l1 l2 l3 w_tail).1 (boundaryVec l1 b))))|) →
                Real.exp cost * |chiralPair l1 l2 l3 a b (g1 ^ k0 * w_tail)| ≤
                  |chiralPair l1 l2 l3 a b (g1 ^ k0 * (w_peel * w_tail))| := by
              intro l1 l2 l3 a b w_peel w_tail cost h1 hq_lt
              rw [chiralPair_g1_zpow_left, chiralPair_g1_zpow_left]
              set a' := a + ((-k0 : ℤ) : ℝ) * (2 * Real.pi)
              obtain ⟨hu0, hu1⟩ := qVec_boundaryVec_pos h1 a'
              have hstep := hq_lt hu0 hu1
              have hlhs : |symplecticPair (qVec (boundaryVec l1 a'))
                  (qVec (Matrix.mulVec (chiralRho l1 l2 l3 w_tail).1 (boundaryVec l1 b)))| =
                  2 * |chiralPair l1 l2 l3 a' b w_tail| := by
                rw [symplecticPair_qVec, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
                rfl
              have hrhs : |symplecticPair (qVec (boundaryVec l1 a'))
                  (Matrix.mulVec (qMat (chiralRho l1 l2 l3 w_peel).1)
                    (qVec (Matrix.mulVec (chiralRho l1 l2 l3 w_tail).1 (boundaryVec l1 b))))| =
                  2 * |chiralPair l1 l2 l3 a' b (w_peel * w_tail)| := by
                rw [← qVec_mulVec, Matrix.mulVec_mulVec, ← Matrix.SpecialLinearGroup.coe_mul,
                  ← map_mul, symplecticPair_qVec, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
                rfl
              rw [hlhs, hrhs] at hstep
              linarith
            have pos_of_negCone : ∀ {l1 l2 l3 a b : ℝ} {L_tail : List (Fin 2 × Bool)},
                0 < l1 → 0 < l2 → 0 < l3 →
                FreeGroup.IsReduced L_tail → 0 < g2Count L_tail →
                0 < |chiralPair l1 l2 l3 a b (g1 ^ k0 * FreeGroup.mk L_tail)| := by
              intro l1 l2 l3 a b L_tail h1 h2 h3 hrL hgL
              cases L_tail with
              | nil => simp [g2Count] at hgL
              | cons h_t r_t =>
                rw [chiralPair_g1_zpow_left]
                set a' := a + ((-k0 : ℤ) : ℝ) * (2 * Real.pi)
                obtain ⟨hu0, hu1⟩ := qVec_boundaryVec_pos h1 a'
                obtain ⟨hb0, hb1⟩ := qVec_boundaryVec_pos h1 b
                have hcone := pingPong_negCone h1 h2 h3 h_t r_t hrL hgL hb0 hb1
                obtain ⟨p, q, hp, hq, _, hpair⟩ := abs_symplecticPair_inNegCone hu0 hu1 hcone
                have h2 : |symplecticPair (qVec (boundaryVec l1 a'))
                    (Matrix.mulVec (qMat (chiralRho l1 l2 l3 (FreeGroup.mk (h_t :: r_t))).1)
                      (qVec (boundaryVec l1 b)))| =
                    2 * |chiralPair l1 l2 l3 a' b (FreeGroup.mk (h_t :: r_t))| := by
                  rw [← qVec_mulVec, symplecticPair_qVec, abs_mul,
                    abs_of_pos (by norm_num : (0 : ℝ) < 2)]
                  rfl
                rw [h2] at hpair
                have hpos : 0 < qVec (boundaryVec l1 a') 1 * p + qVec (boundaryVec l1 a') 0 * q := by
                  positivity
                linarith
            rcases a2 with ⟨i2, b2⟩
            match b1, i2, b2 with
            | true, 1, false => exact absurd (hcompat12 rfl) (by decide)
            | false, 1, true => exact absurd (hcompat12 rfl) (by decide)
            | true, 0, true | true, 1, true =>
              -- Peel g2 from the left of L1 = (1, true) :: L2
              set w' := g1 ^ k0 * FreeGroup.mk L2
              have hw_eq : c.openWord = g1 ^ k0 * (g2 * FreeGroup.mk L2) := by
                rw [hsplit_mk, hL1_eq, freeGroup_mk_cons]; simp [g2]
              have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                  Real.exp l2 * |chiralPair l1 l2 l3 a b w'| ≤
                    |chiralPair l1 l2 l3 a b c.openWord| := by
                intro l1 l2 l3 a b h1 h2 h3
                rw [hw_eq]
                apply lift_qVec h1
                intro uA hu0 hu1
                rw [chiralRho_g2]
                obtain ⟨hb0, hb1⟩ := qVec_boundaryVec_pos h1 b
                have hcone := pingPong_negCone h1 h2 h3 _ L3 hL2_red' hL2_pos' hb0 hb1
                rw [← hL2_eq, ← qVec_mulVec] at hcone
                apply peel_g2_qVec h1 h2 h3 hu0 hu1
                rcases hcone with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
                refine ⟨σ, p, q, hσ, hp, hq, h0, h1', ?_⟩
                first | exact hP.2 | exact lt_trans hP.2 (hord1 h1 h2 h3)
              obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c w' [g2] W.l2L W.l2R
                (by rw [hw_eq]; simp [w', homologyClass_mul]; ext <;> simp <;> ring)
                (by simp [closedGeodesicLength_g2])
                (pos_of_negCone W.hl1L W.hl2L W.hl3L hL2_red hL2_pos)
                (pos_of_negCone W.hl1R W.hl2R W.hl3R hL2_red hL2_pos)
                (hchiral W.hl1L W.hl2L W.hl3L)
                (hchiral W.hl1R W.hl2R W.hl3R)
              have hlt : g2Count c'.openWord.toWord < n := by
                rw [hc'w]
                exact lt_of_le_of_lt (g2Count_mul_g1Pow_le k0 L2) (by omega)
              obtain ⟨s, hs⟩ := ih _ hlt c' rfl
              exact ⟨s, le_trans hs hc'le⟩
            | false, 0, false | false, 1, false =>
              -- Peel g2⁻¹ from the left of L1 = (1, false) :: L2
              set w' := g1 ^ k0 * FreeGroup.mk L2
              have hw_eq : c.openWord = g1 ^ k0 * (g2⁻¹ * FreeGroup.mk L2) := by
                rw [hsplit_mk, hL1_eq, freeGroup_mk_cons]; simp [g2]
              have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                  Real.exp l2 * |chiralPair l1 l2 l3 a b w'| ≤
                    |chiralPair l1 l2 l3 a b c.openWord| := by
                intro l1 l2 l3 a b h1 h2 h3
                rw [hw_eq]
                apply lift_qVec h1
                intro uA hu0 hu1
                rw [map_inv, chiralRho_g2]
                obtain ⟨hb0, hb1⟩ := qVec_boundaryVec_pos h1 b
                have hcone := pingPong_negCone h1 h2 h3 _ L3 hL2_red' hL2_pos' hb0 hb1
                rw [← hL2_eq, ← qVec_mulVec] at hcone
                apply peel_g2_inv_qVec h1 h2 h3 hu0 hu1
                rcases hcone with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
                refine ⟨σ, p, q, hσ, hp, hq, h0, h1', ?_⟩
                first | exact hP.1 | exact lt_trans (hord2 h1 h2 h3) hP
              obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c w' [g2⁻¹] W.l2L W.l2R
                (by rw [hw_eq]; simp [w', homologyClass_mul]; ext <;> simp <;> ring)
                (by simp [closedGeodesicLength_inv, closedGeodesicLength_g2])
                (pos_of_negCone W.hl1L W.hl2L W.hl3L hL2_red hL2_pos)
                (pos_of_negCone W.hl1R W.hl2R W.hl3R hL2_red hL2_pos)
                (hchiral W.hl1L W.hl2L W.hl3L)
                (hchiral W.hl1R W.hl2R W.hl3R)
              have hlt : g2Count c'.openWord.toWord < n := by
                rw [hc'w]
                exact lt_of_le_of_lt (g2Count_mul_g1Pow_le k0 L2) (by omega)
              obtain ⟨s, hs⟩ := ih _ hlt c' rfl
              exact ⟨s, le_trans hs hc'le⟩
            | true, 0, false =>
              -- Peel g3⁻¹ = g2 * g1⁻¹ from L1 = (1, true) :: (0, false) :: L3
              have hL3_count : g2Count L3 = n - 1 := by
                rw [hL2_eq] at hL2_count
                simpa [g2Count] using hL2_count
              have hL3_pos : 0 < g2Count L3 := by omega
              cases hL3_eq : L3 with
              | nil => simp [hL3_eq, g2Count] at hL3_pos
              | cons a3 L4 =>
                rw [hL3_eq, FreeGroup.IsReduced, List.isChain_cons_cons] at hL2_red'
                have hcompat23 : (0 : Fin 2) = a3.1 → false = a3.2 := hL2_red'.1
                have hL3_red : FreeGroup.IsReduced L3 := by rw [hL3_eq]; exact hL2_red'.2
                set w' := g1 ^ k0 * FreeGroup.mk L3
                have hw_eq : c.openWord = g1 ^ k0 * ((g2 * g1⁻¹) * FreeGroup.mk L3) := by
                  rw [hsplit_mk, hL1_eq, hL2_eq, freeGroup_mk_cons, freeGroup_mk_cons]
                  simp [g1, g2, mul_assoc]
                have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                    Real.exp l3 * |chiralPair l1 l2 l3 a b w'| ≤
                      |chiralPair l1 l2 l3 a b c.openWord| := by
                  intro l1 l2 l3 a b h1 h2 h3
                  rw [hw_eq]
                  apply lift_qVec h1
                  intro uA hu0 hu1
                  rw [map_mul, map_inv, chiralRho_g2, chiralRho_g1,
                    Matrix.SpecialLinearGroup.coe_mul]
                  obtain ⟨hb0, hb1⟩ := qVec_boundaryVec_pos h1 b
                  have hcone := pingPong_negCone h1 h2 h3 a3 L4 (by rwa [← hL3_eq])
                    (by rwa [← hL3_eq]) hb0 hb1
                  rw [← hL3_eq, ← qVec_mulVec] at hcone
                  apply peel_g2_g1_inv_qVec h1 h2 h3 hu0 hu1
                  rcases hcone with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
                  refine ⟨σ, p, q, hσ, hp, hq, h0, h1', ?_⟩
                  have ho := qXrep_lt_qD_div_qB h1 h2 h3
                  have ho2 := qD_div_qB_lt_qB_div_qA h1 h2 h3
                  have ho3 := qB_div_qA_lt_qS2p h1 h2 h3
                  have ho4 := qS2p_lt_one h1 h2 h3
                  have ho5 := one_lt_qS2m h1 h2 h3
                  have ho6 := hord2 h1 h2 h3
                  rcases a3 with ⟨i3, b3⟩
                  match i3, b3 with
                  | 0, true => exact absurd (hcompat23 rfl) (by decide)
                  | 0, false => dsimp [conePred] at hP; linarith
                  | 1, true => exact hP.1
                  | 1, false => dsimp [conePred] at hP; linarith
                obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c w' [g3⁻¹] W.l3L W.l3R
                  (by rw [hw_eq]; simp [w', g3, homologyClass_mul, homologyClass_inv]
                      ext <;> simp <;> ring)
                  (by simp [closedGeodesicLength_inv, closedGeodesicLength_g3])
                  (pos_of_negCone W.hl1L W.hl2L W.hl3L hL3_red hL3_pos)
                  (pos_of_negCone W.hl1R W.hl2R W.hl3R hL3_red hL3_pos)
                  (hchiral W.hl1L W.hl2L W.hl3L)
                  (hchiral W.hl1R W.hl2R W.hl3R)
                have hlt : g2Count c'.openWord.toWord < n := by
                  rw [hc'w]
                  exact lt_of_le_of_lt (g2Count_mul_g1Pow_le k0 L3) (by omega)
                obtain ⟨s, hs⟩ := ih _ hlt c' rfl
                exact ⟨s, le_trans hs hc'le⟩
            | false, 0, true =>
              -- Peel g2⁻¹ * g1 (same homology as g3!) from L1 = (1, false) :: (0, true) :: L3
              have hL3_count : g2Count L3 = n - 1 := by
                rw [hL2_eq] at hL2_count
                simpa [g2Count] using hL2_count
              have hL3_pos : 0 < g2Count L3 := by omega
              cases hL3_eq : L3 with
              | nil => simp [hL3_eq, g2Count] at hL3_pos
              | cons a3 L4 =>
                rw [hL3_eq, FreeGroup.IsReduced, List.isChain_cons_cons] at hL2_red'
                have hcompat23 : (0 : Fin 2) = a3.1 → true = a3.2 := hL2_red'.1
                have hL3_red : FreeGroup.IsReduced L3 := by rw [hL3_eq]; exact hL2_red'.2
                set w' := g1 ^ k0 * FreeGroup.mk L3
                have hw_eq : c.openWord = g1 ^ k0 * ((g2⁻¹ * g1) * FreeGroup.mk L3) := by
                  rw [hsplit_mk, hL1_eq, hL2_eq, freeGroup_mk_cons, freeGroup_mk_cons]
                  simp [g1, g2, mul_assoc]
                have hchiral : ∀ {l1 l2 l3 a b : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 →
                    Real.exp l3 * |chiralPair l1 l2 l3 a b w'| ≤
                      |chiralPair l1 l2 l3 a b c.openWord| := by
                  intro l1 l2 l3 a b h1 h2 h3
                  rw [hw_eq]
                  apply lift_qVec h1
                  intro uA hu0 hu1
                  rw [map_mul, map_inv, chiralRho_g2, chiralRho_g1,
                    Matrix.SpecialLinearGroup.coe_mul]
                  obtain ⟨hb0, hb1⟩ := qVec_boundaryVec_pos h1 b
                  have hcone := pingPong_negCone h1 h2 h3 a3 L4 (by rwa [← hL3_eq])
                    (by rwa [← hL3_eq]) hb0 hb1
                  rw [← hL3_eq, ← qVec_mulVec] at hcone
                  apply peel_g2_inv_g1_qVec h1 h2 h3 hu0 hu1
                  rcases hcone with ⟨σ, p, q, hσ, hp, hq, h0, h1', hP⟩
                  refine ⟨σ, p, q, hσ, hp, hq, h0, h1', ?_⟩
                  have ho1 := hord1 h1 h2 h3
                  have ho2 := qS2p_lt_one h1 h2 h3
                  have ho3 := one_lt_qS2m h1 h2 h3
                  have ho4 := qS2m_lt_qA_div_qB h1 h2 h3
                  have ho5 := qA_div_qB_lt_qB_div_qD h1 h2 h3
                  have ho6 := qB_div_qD_lt_qXrep_inv h1 h2 h3
                  rcases a3 with ⟨i3, b3⟩
                  match i3, b3 with
                  | 0, false => exact absurd (hcompat23 rfl) (by decide)
                  | 0, true => dsimp [conePred] at hP; linarith
                  | 1, true => dsimp [conePred] at hP; linarith
                  | 1, false => exact hP.2
                obtain ⟨c', hc'w, hc'le⟩ := peel_candidate W c w' [g3] W.l3L W.l3R
                  (by rw [hw_eq]; simp [w', g3, homologyClass_mul, homologyClass_inv]
                      ext <;> simp <;> ring)
                  (by simp [closedGeodesicLength_g3])
                  (pos_of_negCone W.hl1L W.hl2L W.hl3L hL3_red hL3_pos)
                  (pos_of_negCone W.hl1R W.hl2R W.hl3R hL3_red hL3_pos)
                  (hchiral W.hl1L W.hl2L W.hl3L)
                  (hchiral W.hl1R W.hl2R W.hl3R)
                have hlt : g2Count c'.openWord.toWord < n := by
                  rw [hc'w]
                  exact lt_of_le_of_lt (g2Count_mul_g1Pow_le k0 L3) (by omega)
                obtain ⟨s, hs⟩ := ih _ hlt c' rfl
                exact ⟨s, le_trans hs hc'le⟩

/-! ### Section 4: Existence of global minimizers for `ABCDE` and every Boundary 1 interval -/

/-- Optimal homologous candidate for the full Boundary 1 circle `ABCDE`. -/
noncomputable def bestCircleCand (W : ThreeBoundaryWormhole) : BoundaryCircleCandidate :=
  if W.l1L + W.l1R ≤ (W.l2L + W.l2R) + (W.l3L + W.l3R) then
    ⟨[g1], by simp [homologyClass_g1]⟩
  else
    ⟨[g2, g3], by simp [homologyClass_g2, homologyClass_g3]⟩

lemma circleCandidateArea_bestCircleCand (W : ThreeBoundaryWormhole) :
    circleCandidateArea W (bestCircleCand W) = cuffMin1 W := by
  unfold bestCircleCand circleCandidateArea cuffMin1
  split_ifs with h
  · simp [closedGeodesicLength_g1, min_eq_left h]
  · simp [closedGeodesicLength_g2, closedGeodesicLength_g3, min_eq_right (le_of_not_ge h)]

lemma cosh_ge_exp_abs_div_two (x : ℝ) : Real.exp |x| / 2 ≤ Real.cosh x := by
  rw [Real.cosh_eq]
  rcases le_or_gt 0 x with hx | hx
  · rw [abs_of_nonneg hx]; linarith [Real.exp_pos (-x)]
  · rw [abs_of_neg hx]; linarith [Real.exp_pos x]

lemma one_lt_chiralOmega_type2 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    1 < chiralOmega l1 l2 l3 ua ub (.type2 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc : 1 ≤ Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1) :=
    Real.one_le_cosh _
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) +
      Real.cosh l2 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)))) /
        Real.sinh l1 := by positivity
  nlinarith

lemma one_lt_chiralOmega_type3 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    1 < chiralOmega l1 l2 l3 ua ub (.type3 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc : 1 ≤ Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1) :=
    Real.one_le_cosh _
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) +
      Real.cosh l2 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) /
        Real.sinh l1 := by positivity
  nlinarith

lemma exp_abs_div_two_lt_chiralOmega_type2 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    Real.exp |l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1| / 2 <
      chiralOmega l1 l2 l3 ua ub (.type2 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc := cosh_ge_exp_abs_div_two
    (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1)
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) +
      Real.cosh l2 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)))) /
        Real.sinh l1 := by positivity
  have hexp : 0 < Real.exp |l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1| / 2 :=
    by positivity
  nlinarith

lemma exp_abs_div_two_lt_chiralOmega_type3 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    Real.exp |l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1| / 2 <
      chiralOmega l1 l2 l3 ua ub (.type3 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc := cosh_ge_exp_abs_div_two
    (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1)
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) +
      Real.cosh l2 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) /
        Real.sinh l1 := by positivity
  have hexp : 0 < Real.exp |l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1| / 2 :=
    by positivity
  nlinarith

/-- For every Boundary 1 interval, there is a finite cutoff `N` beyond which `type2 n` and `type3 n`
are strictly worse than `type0`, hence the global minimum over `SimpleCand` is attained. -/
lemma exists_min_intervalCand (W : ThreeBoundaryWormhole)
    {ua ub va vb : ℝ} (hab : ua < ub) (hba : ub < ua + 2 * Real.pi)
    (hvb : va < vb) (hbv : vb < va + 2 * Real.pi) :
    ∃ c_min : IntervalCandidate, ∀ s : SimpleCand,
      intervalCandidateArea W ua ub va vb c_min ≤ simpleArea W ua ub va vb s := by
  set Ω0L := chiralOmega W.l1L W.l2L W.l3L ua ub .type0
  set Ω0R := chiralOmega W.l1R W.l2R W.l3R va vb .type0
  have hΩ0L : 0 < Ω0L := chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba .type0
  have hΩ0R : 0 < Ω0R := chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv .type0
  set S_th := W.l1L * ua / (2 * Real.pi) + W.l1L * ub / (2 * Real.pi)
  obtain ⟨N, hN⟩ := exists_nat_gt ((|S_th| + W.l1L + 2 * (Ω0L * Ω0R + 1)) / (2 * W.l1L))
  have hN_mul : |S_th| + W.l1L + 2 * (Ω0L * Ω0R + 1) < 2 * W.l1L * (N : ℝ) := by
    have h2l : 0 < 2 * W.l1L := by linarith [W.hl1L]
    have := (div_lt_iff₀ h2l).mp hN
    linarith
  have hcoercive : ∀ n : ℤ, (N : ℤ) < |n| →
      simpleArea W ua ub va vb .type0 ≤ simpleArea W ua ub va vb (.type2 n) ∧
      simpleArea W ua ub va vb .type0 ≤ simpleArea W ua ub va vb (.type3 n) := by
    intro n hn
    have hnR : (N : ℝ) < (|n| : ℝ) := by exact_mod_cast hn
    have h2nl : |S_th| + W.l1L + 2 * (Ω0L * Ω0R + 1) < 2 * (|n| : ℝ) * W.l1L := by
      have : 2 * W.l1L * (N : ℝ) < 2 * W.l1L * (|n| : ℝ) :=
        mul_lt_mul_of_pos_left hnR (by linarith [W.hl1L])
      linarith
    have habs_cast : (|n| : ℝ) = |(n : ℝ)| := by exact_mod_cast Int.cast_abs.symm
    have hfacL : 0 < 2 * Real.pi / W.l1L := by have := W.hl1L; positivity
    have hfacR : 0 < 2 * Real.pi / W.l1R := by have := W.hl1R; positivity
    have hcmp : ∀ s : SimpleCand, 0 ≤ simpleClosedCost W s →
        Ω0L * Ω0R ≤ chiralOmega W.l1L W.l2L W.l3L ua ub s *
          chiralOmega W.l1R W.l2R W.l3R va vb s →
        simpleArea W ua ub va vb .type0 ≤ simpleArea W ua ub va vb s := by
      intro s hc_nn hprod
      unfold simpleArea
      simp only [simpleClosedCost] at hc_nn ⊢
      have hΩsL := chiralOmega_pos W.hl1L W.hl2L W.hl3L hab hba s
      have hΩsR := chiralOmega_pos W.hl1R W.hl2R W.hl3R hvb hbv s
      rw [← Real.log_mul (ne_of_gt (mul_pos hfacL hΩ0L)) (ne_of_gt (mul_pos hfacR hΩ0R)),
        ← Real.log_mul (ne_of_gt (mul_pos hfacL hΩsL)) (ne_of_gt (mul_pos hfacR hΩsR))]
      have hmul : (2 * Real.pi / W.l1L) * Ω0L * ((2 * Real.pi / W.l1R) * Ω0R) ≤
          (2 * Real.pi / W.l1L) * chiralOmega W.l1L W.l2L W.l3L ua ub s *
            ((2 * Real.pi / W.l1R) * chiralOmega W.l1R W.l2R W.l3R va vb s) := by
        have h1' : (2 * Real.pi / W.l1L) * Ω0L * ((2 * Real.pi / W.l1R) * Ω0R) =
            ((2 * Real.pi / W.l1L) * (2 * Real.pi / W.l1R)) * (Ω0L * Ω0R) := by ring
        have h2' : (2 * Real.pi / W.l1L) * chiralOmega W.l1L W.l2L W.l3L ua ub s *
              ((2 * Real.pi / W.l1R) * chiralOmega W.l1R W.l2R W.l3R va vb s) =
            ((2 * Real.pi / W.l1L) * (2 * Real.pi / W.l1R)) *
              (chiralOmega W.l1L W.l2L W.l3L ua ub s * chiralOmega W.l1R W.l2R W.l3R va vb s) := by
          ring
        rw [h1', h2']
        exact mul_le_mul_of_nonneg_left hprod (by positivity)
      have hlog := Real.log_le_log (by positivity) hmul
      linarith
    constructor
    · apply hcmp (.type2 n) (le_of_lt (cuffMin2_pos W))
      have harg2 : 2 * (Ω0L * Ω0R + 1) ≤ |S_th - 2 * (n : ℝ) * W.l1L| := by
        have htri : |2 * (n : ℝ) * W.l1L| - |S_th| ≤ |S_th - 2 * (n : ℝ) * W.l1L| := by
          rw [abs_sub_comm]; exact abs_sub_abs_le_abs_sub _ _
        have heq : |2 * (n : ℝ) * W.l1L| = 2 * (|n| : ℝ) * W.l1L := by
          rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2), abs_of_pos W.hl1L, habs_cast]
        linarith [W.hl1L]
      have hL2 : Ω0L * Ω0R ≤ chiralOmega W.l1L W.l2L W.l3L ua ub (.type2 n) := by
        have h1' := exp_abs_div_two_lt_chiralOmega_type2 (ua := ua) (ub := ub) W.hl1L W.hl2L W.hl3L n
        have h2' := Real.add_one_le_exp |S_th - 2 * (n : ℝ) * W.l1L|
        linarith
      have hR2 := one_lt_chiralOmega_type2 (ua := va) (ub := vb) W.hl1R W.hl2R W.hl3R n
      nlinarith [mul_pos hΩ0L hΩ0R]
    · apply hcmp (.type3 n) (le_of_lt (cuffMin3_pos W))
      have harg3 : 2 * (Ω0L * Ω0R + 1) ≤ |S_th - (2 * (n : ℝ) + 1) * W.l1L| := by
        have htri : |2 * (n : ℝ) * W.l1L| - |S_th - W.l1L| ≤ |S_th - (2 * (n : ℝ) + 1) * W.l1L| := by
          have : S_th - (2 * (n : ℝ) + 1) * W.l1L = (S_th - W.l1L) - 2 * (n : ℝ) * W.l1L := by ring
          rw [this, abs_sub_comm (S_th - W.l1L) (2 * (n : ℝ) * W.l1L)]
          exact abs_sub_abs_le_abs_sub _ _
        have htri2 : |S_th - W.l1L| ≤ |S_th| + W.l1L := by
          calc
            |S_th - W.l1L| ≤ |S_th| + |W.l1L| := abs_sub _ _
            _ = |S_th| + W.l1L := by rw [abs_of_pos W.hl1L]
        have heq : |2 * (n : ℝ) * W.l1L| = 2 * (|n| : ℝ) * W.l1L := by
          rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2), abs_of_pos W.hl1L, habs_cast]
        linarith
      have hL3 : Ω0L * Ω0R ≤ chiralOmega W.l1L W.l2L W.l3L ua ub (.type3 n) := by
        have h1' := exp_abs_div_two_lt_chiralOmega_type3 (ua := ua) (ub := ub) W.hl1L W.hl2L W.hl3L n
        have h2' := Real.add_one_le_exp |S_th - (2 * (n : ℝ) + 1) * W.l1L|
        linarith
      have hR3 := one_lt_chiralOmega_type3 (ua := va) (ub := vb) W.hl1R W.hl2R W.hl3R n
      nlinarith [mul_pos hΩ0L hΩ0R]
  set S : Finset SimpleCand :=
    {.type0, .type1} ∪
      (Finset.Icc (-(N : ℤ)) (N : ℤ)).image SimpleCand.type2 ∪
      (Finset.Icc (-(N : ℤ)) (N : ℤ)).image SimpleCand.type3
  have h0S : SimpleCand.type0 ∈ S := by simp [S]
  have hSne : S.Nonempty := ⟨.type0, h0S⟩
  obtain ⟨s_min, hs_mem, hs_min⟩ := Finset.exists_min_image S (simpleArea W ua ub va vb) hSne
  obtain ⟨c_min, hc_eq⟩ := exists_intervalCand_of_simple W hab hba hvb hbv s_min
  refine ⟨c_min, fun s => ?_⟩
  rw [hc_eq]
  by_cases hs : s ∈ S
  · exact hs_min s hs
  · have hmin0 : simpleArea W ua ub va vb s_min ≤ simpleArea W ua ub va vb .type0 :=
      hs_min .type0 h0S
    cases s with
    | type0 => exact hmin0
    | type1 => exact hs_min .type1 (by simp [S])
    | type2 n =>
      have hn_gt : (N : ℤ) < |n| := by
        by_contra hle
        push Not at hle
        have hmem : SimpleCand.type2 n ∈ S := by
          simp only [S, Finset.mem_union, Finset.mem_image, Finset.mem_Icc]
          left; right; exact ⟨n, abs_le.mp hle, rfl⟩
        exact hs hmem
      exact le_trans hmin0 (hcoercive n hn_gt).1
    | type3 n =>
      have hn_gt : (N : ℤ) < |n| := by
        by_contra hle
        push Not at hle
        have hmem : SimpleCand.type3 n ∈ S := by
          simp only [S, Finset.mem_union, Finset.mem_image, Finset.mem_Icc]
          right; exact ⟨n, abs_le.mp hle, rfl⟩
        exact hs hmem
      exact le_trans hmin0 (hcoercive n hn_gt).2

/-! ### Section 5: Chiral Lemmas 4.1–4.5, Symmetries, and All 1024 Patterns -/

/-- A single chiral five-point periodic slice on `S¹`. -/
structure ChiralSlice where
  u : Fin 5 → ℝ
  hu01 : u 0 < u 1
  hu12 : u 1 < u 2
  hu23 : u 2 < u 3
  hu34 : u 3 < u 4
  hu40 : u 4 < u 0 + 2 * Real.pi

noncomputable def unwrappedC (C : ChiralSlice) (n : ℕ) : ℝ :=
  C.u ⟨n % 5, Nat.mod_lt n (by decide)⟩ + (n / 5 : ℕ) * (2 * Real.pi)

def leftSlice (P : FiveRegionCauchySlice) : ChiralSlice :=
  ⟨P.u, P.hu01, P.hu12, P.hu23, P.hu34, P.hu40⟩

def rightSlice (P : FiveRegionCauchySlice) : ChiralSlice :=
  ⟨P.v, P.hv01, P.hv12, P.hv23, P.hv34, P.hv40⟩

lemma unwrappedC_left (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedC (leftSlice P) n = unwrappedU P n := rfl

lemma unwrappedC_right (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedC (rightSlice P) n = unwrappedV P n := rfl

lemma unwrappedC_add_five (C : ChiralSlice) (n : ℕ) :
    unwrappedC C (n + 5) = unwrappedC C n + 2 * Real.pi := by
  unfold unwrappedC
  have hmod : (n + 5) % 5 = n % 5 := Nat.add_mod_right n 5
  have hdiv : (n + 5) / 5 = n / 5 + 1 := by omega
  simp only [hmod, hdiv, Nat.cast_add, Nat.cast_one]
  ring

lemma unwrappedC_add_mul_five (C : ChiralSlice) (n q : ℕ) :
    unwrappedC C (n + 5 * q) = unwrappedC C n + (q : ℝ) * (2 * Real.pi) := by
  induction q with
  | zero => simp
  | succ q ih =>
    rw [show n + 5 * (q + 1) = (n + 5 * q) + 5 by omega, unwrappedC_add_five, ih,
      Nat.cast_add, Nat.cast_one]
    ring

lemma unwrappedC_step (C : ChiralSlice) (n : ℕ) :
    unwrappedC C n < unwrappedC C (n + 1) := by
  unfold unwrappedC
  have hr : n % 5 = 0 ∨ n % 5 = 1 ∨ n % 5 = 2 ∨ n % 5 = 3 ∨ n % 5 = 4 := by omega
  rcases hr with h | h | h | h | h
  · have h1 : (n + 1) % 5 = 1 := by omega
    have h2 : (n + 1) / 5 = n / 5 := by omega
    simp only [h, h1, h2]
    change C.u 0 + (n / 5 : ℕ) * (2 * Real.pi) < C.u 1 + (n / 5 : ℕ) * (2 * Real.pi)
    linarith [C.hu01]
  · have h1 : (n + 1) % 5 = 2 := by omega
    have h2 : (n + 1) / 5 = n / 5 := by omega
    simp only [h, h1, h2]
    change C.u 1 + (n / 5 : ℕ) * (2 * Real.pi) < C.u 2 + (n / 5 : ℕ) * (2 * Real.pi)
    linarith [C.hu12]
  · have h1 : (n + 1) % 5 = 3 := by omega
    have h2 : (n + 1) / 5 = n / 5 := by omega
    simp only [h, h1, h2]
    change C.u 2 + (n / 5 : ℕ) * (2 * Real.pi) < C.u 3 + (n / 5 : ℕ) * (2 * Real.pi)
    linarith [C.hu23]
  · have h1 : (n + 1) % 5 = 4 := by omega
    have h2 : (n + 1) / 5 = n / 5 := by omega
    simp only [h, h1, h2]
    change C.u 3 + (n / 5 : ℕ) * (2 * Real.pi) < C.u 4 + (n / 5 : ℕ) * (2 * Real.pi)
    linarith [C.hu34]
  · have h1 : (n + 1) % 5 = 0 := by omega
    have h2 : (n + 1) / 5 = n / 5 + 1 := by omega
    simp only [h, h1, h2, Nat.cast_add, Nat.cast_one]
    change C.u 4 + (n / 5 : ℕ) * (2 * Real.pi) < C.u 0 + ((n / 5 : ℕ) + 1) * (2 * Real.pi)
    linarith [C.hu40]

lemma unwrappedC_strictMono (C : ChiralSlice) : StrictMono (unwrappedC C) :=
  strictMono_nat_of_lt_succ (unwrappedC_step C)

lemma unwrappedC_interval (C : ChiralSlice) {a b : ℕ} (hab : a < b) (hba : b < a + 5) :
    unwrappedC C a < unwrappedC C b ∧ unwrappedC C b < unwrappedC C a + 2 * Real.pi := by
  refine ⟨unwrappedC_strictMono C hab, ?_⟩
  rw [← unwrappedC_add_five]
  exact unwrappedC_strictMono C hba

lemma unwrappedU_interval (P : FiveRegionCauchySlice) {a b : ℕ} (hab : a < b) (hba : b < a + 5) :
    unwrappedU P a < unwrappedU P b ∧ unwrappedU P b < unwrappedU P a + 2 * Real.pi :=
  unwrappedC_interval (leftSlice P) hab hba

lemma unwrappedV_interval (P : FiveRegionCauchySlice) {a b : ℕ} (hab : a < b) (hba : b < a + 5) :
    unwrappedV P a < unwrappedV P b ∧ unwrappedV P b < unwrappedV P a + 2 * Real.pi :=
  unwrappedC_interval (rightSlice P) hab hba

/-! #### Exact shift, cyclic rotation, and `2 ↔ 3` duality -/

def shiftCand (k : ℤ) : SimpleCand → SimpleCand
  | .type0 => .type0
  | .type1 => .type1
  | .type2 n => .type2 (n + k)
  | .type3 n => .type3 (n + k)

lemma simpleClosedCost_shiftCand (W : ThreeBoundaryWormhole) (k : ℤ) (s : SimpleCand) :
    simpleClosedCost W (shiftCand k s) = simpleClosedCost W s := by
  cases s <;> rfl

lemma chiralOmega_shift (l1 l2 l3 ua ub : ℝ) (k : ℤ) (s : SimpleCand) :
    chiralOmega l1 l2 l3 (ua + (k : ℝ) * (2 * Real.pi)) (ub + (k : ℝ) * (2 * Real.pi))
      (shiftCand k s) = chiralOmega l1 l2 l3 ua ub s := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  have hdiff : l1 * (ub + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
      l1 * (ua + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
      l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by
    field_simp [hpi]; ring
  cases s with
  | type0 => simp only [shiftCand, chiralOmega, hdiff]
  | type1 => simp only [shiftCand, chiralOmega, hdiff]
  | type2 n =>
    simp only [shiftCand, chiralOmega, hdiff]
    have hsum : l1 * (ua + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
        l1 * (ub + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) - 2 * ((n + k : ℤ) : ℝ) * l1 =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1 := by
      simp only [Int.cast_add]; field_simp [hpi]; ring
    rw [hsum]
  | type3 n =>
    simp only [shiftCand, chiralOmega, hdiff]
    have hsum : l1 * (ua + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
        l1 * (ub + (k : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
          (2 * ((n + k : ℤ) : ℝ) + 1) * l1 =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1 := by
      simp only [Int.cast_add]; field_simp [hpi]; ring
    rw [hsum]

lemma simpleArea_shift (W : ThreeBoundaryWormhole) (ua ub va vb : ℝ) (k : ℤ) (s : SimpleCand) :
    simpleArea W (ua + (k : ℝ) * (2 * Real.pi)) (ub + (k : ℝ) * (2 * Real.pi))
      (va + (k : ℝ) * (2 * Real.pi)) (vb + (k : ℝ) * (2 * Real.pi)) (shiftCand k s) =
    simpleArea W ua ub va vb s := by
  simp only [simpleArea, chiralOmega_shift, simpleClosedCost_shiftCand]

/-- Target inequality on simple candidates for a given wormhole `W`, slice `P`, and triple choices `T`. -/
def SimpleCyclicHolds (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) : Prop :=
  ∃ Q : Fin 5 → SimpleCand,
    (∑ i : Fin 5, simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 2))
      (unwrappedV P i.val) (unwrappedV P (i.val + 2)) (Q i)) + cuffMin1 W ≤
    ∑ i : Fin 5, simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 3))
      (unwrappedV P i.val) (unwrappedV P (i.val + 3)) (T i)

noncomputable def rotate1Slice (P : FiveRegionCauchySlice) :
    FiveRegionCauchySlice where
  u i := unwrappedU P (i.val + 1)
  v i := unwrappedV P (i.val + 1)
  hu01 := unwrappedC_strictMono (leftSlice P) (by decide : 1 < 2)
  hu12 := unwrappedC_strictMono (leftSlice P) (by decide : 2 < 3)
  hu23 := unwrappedC_strictMono (leftSlice P) (by decide : 3 < 4)
  hu34 := unwrappedC_strictMono (leftSlice P) (by decide : 4 < 5)
  hu40 := by
    change unwrappedC (leftSlice P) 5 < unwrappedC (leftSlice P) 1 + 2 * Real.pi
    rw [← unwrappedC_add_five]
    exact unwrappedC_strictMono (leftSlice P) (by decide : 5 < 6)
  hv01 := unwrappedC_strictMono (rightSlice P) (by decide : 1 < 2)
  hv12 := unwrappedC_strictMono (rightSlice P) (by decide : 2 < 3)
  hv23 := unwrappedC_strictMono (rightSlice P) (by decide : 3 < 4)
  hv34 := unwrappedC_strictMono (rightSlice P) (by decide : 4 < 5)
  hv40 := by
    change unwrappedC (rightSlice P) 5 < unwrappedC (rightSlice P) 1 + 2 * Real.pi
    rw [← unwrappedC_add_five]
    exact unwrappedC_strictMono (rightSlice P) (by decide : 5 < 6)

lemma unwrappedU_rotate1 (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedU (rotate1Slice P) n = unwrappedU P (n + 1) := by
  simp only [unwrappedU, rotate1Slice]
  have hmod : (n % 5 + 1) % 5 = (n + 1) % 5 := by omega
  have hdiv : (n % 5 + 1) / 5 + n / 5 = (n + 1) / 5 := by omega
  simp only [hmod]
  have hcast : (((n + 1) / 5 : ℕ) : ℝ) = (((n % 5 + 1) / 5 : ℕ) : ℝ) + ((n / 5 : ℕ) : ℝ) := by
    exact_mod_cast hdiv.symm
  rw [hcast]; ring

lemma unwrappedV_rotate1 (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedV (rotate1Slice P) n = unwrappedV P (n + 1) := by
  simp only [unwrappedV, rotate1Slice]
  have hmod : (n % 5 + 1) % 5 = (n + 1) % 5 := by omega
  have hdiv : (n % 5 + 1) / 5 + n / 5 = (n + 1) / 5 := by omega
  simp only [hmod]
  have hcast : (((n + 1) / 5 : ℕ) : ℝ) = (((n % 5 + 1) / 5 : ℕ) : ℝ) + ((n / 5 : ℕ) : ℝ) := by
    exact_mod_cast hdiv.symm
  rw [hcast]; ring

def rotCand1 (i : Fin 5) (s : SimpleCand) : SimpleCand :=
  if i.val = 4 then shiftCand 1 s else s

def unrotCand1 (i : Fin 5) (s : SimpleCand) : SimpleCand :=
  if i.val = 4 then shiftCand (-1) s else s

lemma rotCand1_unrotCand1 (i : Fin 5) (s : SimpleCand) :
    rotCand1 i (unrotCand1 i s) = s := by
  unfold rotCand1 unrotCand1
  split_ifs
  · cases s <;> simp [shiftCand]
  · rfl

lemma simpleArea_rotate1 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (i : Fin 5) (d : ℕ) (s : SimpleCand) :
    simpleArea W (unwrappedU (rotate1Slice P) i.val) (unwrappedU (rotate1Slice P) (i.val + d))
      (unwrappedV (rotate1Slice P) i.val) (unwrappedV (rotate1Slice P) (i.val + d)) (rotCand1 i s) =
    simpleArea W (unwrappedU P (i + 1).val) (unwrappedU P ((i + 1).val + d))
      (unwrappedV P (i + 1).val) (unwrappedV P ((i + 1).val + d)) s := by
  rw [unwrappedU_rotate1, unwrappedU_rotate1, unwrappedV_rotate1, unwrappedV_rotate1]
  match i with
  | 0 => simp [rotCand1, add_comm]
  | 1 => simp [rotCand1]; congr 1 <;> congr 1 <;> omega
  | 2 => simp [rotCand1]; congr 1 <;> congr 1 <;> omega
  | 3 => simp [rotCand1]; congr 1 <;> congr 1 <;> omega
  | 4 =>
    have h5u : unwrappedU P (4 + 1) = unwrappedU P 0 + ((1 : ℤ) : ℝ) * (2 * Real.pi) := by
      simpa [unwrappedC_left] using unwrappedC_add_five (leftSlice P) 0
    have h5ud : unwrappedU P (4 + d + 1) = unwrappedU P (0 + d) + ((1 : ℤ) : ℝ) * (2 * Real.pi) := by
      simpa [unwrappedC_left, show 4 + d + 1 = d + 5 by omega] using
        unwrappedC_add_five (leftSlice P) d
    have h5v : unwrappedV P (4 + 1) = unwrappedV P 0 + ((1 : ℤ) : ℝ) * (2 * Real.pi) := by
      simpa [unwrappedC_right] using unwrappedC_add_five (rightSlice P) 0
    have h5vd : unwrappedV P (4 + d + 1) = unwrappedV P (0 + d) + ((1 : ℤ) : ℝ) * (2 * Real.pi) := by
      simpa [unwrappedC_right, show 4 + d + 1 = d + 5 by omega] using
        unwrappedC_add_five (rightSlice P) d
    change simpleArea W (unwrappedU P (4 + 1)) (unwrappedU P (4 + d + 1))
      (unwrappedV P (4 + 1)) (unwrappedV P (4 + d + 1)) (shiftCand 1 s) =
      simpleArea W (unwrappedU P 0) (unwrappedU P (0 + d))
        (unwrappedV P 0) (unwrappedV P (0 + d)) s
    rw [h5u, h5ud, h5v, h5vd, simpleArea_shift]

lemma simpleCyclicHolds_of_rotate1 {W : ThreeBoundaryWormhole} {P : FiveRegionCauchySlice}
    {T : Fin 5 → SimpleCand}
    (h : SimpleCyclicHolds W (rotate1Slice P) (fun i => rotCand1 i (T (i + 1)))) :
    SimpleCyclicHolds W P T := by
  rcases h with ⟨Q', hQ'⟩
  refine ⟨fun j => unrotCand1 (j - 1) (Q' (j - 1)), ?_⟩
  have hL : (∑ i : Fin 5, simpleArea W (unwrappedU (rotate1Slice P) i.val)
        (unwrappedU (rotate1Slice P) (i.val + 2))
        (unwrappedV (rotate1Slice P) i.val) (unwrappedV (rotate1Slice P) (i.val + 2)) (Q' i)) =
      ∑ j : Fin 5, simpleArea W (unwrappedU P j.val) (unwrappedU P (j.val + 2))
        (unwrappedV P j.val) (unwrappedV P (j.val + 2)) (unrotCand1 (j - 1) (Q' (j - 1))) := by
    have hstep : ∀ i : Fin 5,
        simpleArea W (unwrappedU (rotate1Slice P) i.val) (unwrappedU (rotate1Slice P) (i.val + 2))
          (unwrappedV (rotate1Slice P) i.val) (unwrappedV (rotate1Slice P) (i.val + 2)) (Q' i) =
        simpleArea W (unwrappedU P (i + 1).val) (unwrappedU P ((i + 1).val + 2))
          (unwrappedV P (i + 1).val) (unwrappedV P ((i + 1).val + 2)) (unrotCand1 i (Q' i)) := by
      intro i
      rw [← simpleArea_rotate1 W P i 2 (unrotCand1 i (Q' i)), rotCand1_unrotCand1]
    simp_rw [hstep]
    rw [Fin.sum_univ_five, Fin.sum_univ_five]
    simp only [show (0 : Fin 5) + 1 = 1 by decide, show (1 : Fin 5) + 1 = 2 by decide,
      show (2 : Fin 5) + 1 = 3 by decide, show (3 : Fin 5) + 1 = 4 by decide,
      show (4 : Fin 5) + 1 = 0 by decide, show (0 : Fin 5) - 1 = 4 by decide,
      show (1 : Fin 5) - 1 = 0 by decide, show (2 : Fin 5) - 1 = 1 by decide,
      show (3 : Fin 5) - 1 = 2 by decide, show (4 : Fin 5) - 1 = 3 by decide]
    ring
  have hR : (∑ i : Fin 5, simpleArea W (unwrappedU (rotate1Slice P) i.val)
        (unwrappedU (rotate1Slice P) (i.val + 3))
        (unwrappedV (rotate1Slice P) i.val) (unwrappedV (rotate1Slice P) (i.val + 3))
        (rotCand1 i (T (i + 1)))) =
      ∑ j : Fin 5, simpleArea W (unwrappedU P j.val) (unwrappedU P (j.val + 3))
        (unwrappedV P j.val) (unwrappedV P (j.val + 3)) (T j) := by
    simp_rw [simpleArea_rotate1]
    rw [Fin.sum_univ_five, Fin.sum_univ_five]
    simp only [show (0 : Fin 5) + 1 = 1 by decide, show (1 : Fin 5) + 1 = 2 by decide,
      show (2 : Fin 5) + 1 = 3 by decide, show (3 : Fin 5) + 1 = 4 by decide,
      show (4 : Fin 5) + 1 = 0 by decide]
    ring
  linarith

/-- Exact `2 ↔ 3` duality: swapping `l2 ↔ l3` and shifting all coordinates by `+π`. -/
def swap23Wormhole (W : ThreeBoundaryWormhole) : ThreeBoundaryWormhole where
  l1L := W.l1L
  l2L := W.l3L
  l3L := W.l2L
  l1R := W.l1R
  l2R := W.l3R
  l3R := W.l2R
  hl1L := W.hl1L
  hl2L := W.hl3L
  hl3L := W.hl2L
  hl1R := W.hl1R
  hl2R := W.hl3R
  hl3R := W.hl2R

noncomputable def shiftPiSlice (P : FiveRegionCauchySlice) :
    FiveRegionCauchySlice where
  u i := P.u i + Real.pi
  v i := P.v i + Real.pi
  hu01 := by linarith [P.hu01]
  hu12 := by linarith [P.hu12]
  hu23 := by linarith [P.hu23]
  hu34 := by linarith [P.hu34]
  hu40 := by linarith [P.hu40]
  hv01 := by linarith [P.hv01]
  hv12 := by linarith [P.hv12]
  hv23 := by linarith [P.hv23]
  hv34 := by linarith [P.hv34]
  hv40 := by linarith [P.hv40]

lemma unwrappedU_shiftPi (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedU (shiftPiSlice P) n = unwrappedU P n + Real.pi := by
  simp only [unwrappedU, shiftPiSlice]; ring

lemma unwrappedV_shiftPi (P : FiveRegionCauchySlice) (n : ℕ) :
    unwrappedV (shiftPiSlice P) n = unwrappedV P n + Real.pi := by
  simp only [unwrappedV, shiftPiSlice]; ring

def dualCand : SimpleCand → SimpleCand
  | .type0 => .type0
  | .type1 => .type1
  | .type2 n => .type3 (n - 1)
  | .type3 n => .type2 n

def dualCandInv : SimpleCand → SimpleCand
  | .type0 => .type0
  | .type1 => .type1
  | .type2 n => .type3 n
  | .type3 n => .type2 (n + 1)

lemma dualCand_dualCandInv (s : SimpleCand) : dualCand (dualCandInv s) = s := by
  cases s <;> simp [dualCand, dualCandInv]

lemma dualCandInv_dualCand (s : SimpleCand) : dualCandInv (dualCand s) = s := by
  cases s <;> simp [dualCand, dualCandInv]

lemma qB_swap23 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) :
    Real.sinh l3 * Real.sinh (boostAlpha l1 l3 l2) =
      Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) := by
  have hp1 : 0 < Real.sinh l3 * Real.sinh (boostAlpha l1 l3 l2) :=
    mul_pos (Real.sinh_pos_iff.mpr h3) (sinh_boostAlpha_pos h1 h3 h2)
  have hp2 : 0 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    mul_pos (Real.sinh_pos_iff.mpr h2) (sinh_boostAlpha_pos h1 h2 h3)
  have hsq : (Real.sinh l3 * Real.sinh (boostAlpha l1 l3 l2)) ^ 2 =
      (Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3)) ^ 2 := by
    rw [sinh_mul_sinh_boostAlpha_sq h1 h3 h2, sinh_mul_sinh_boostAlpha_sq h1 h2 h3]
    congr 1; ring
  nlinarith

lemma chiralOmega_swap23 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ua ub : ℝ) (s : SimpleCand) :
    chiralOmega l1 l3 l2 (ua + Real.pi) (ub + Real.pi) s =
      chiralOmega l1 l2 l3 ua ub (dualCand s) := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  have hdiff : l1 * (ub + Real.pi) / (2 * Real.pi) - l1 * (ua + Real.pi) / (2 * Real.pi) =
      l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by field_simp [hpi]; ring
  have hsum : l1 * (ua + Real.pi) / (2 * Real.pi) + l1 * (ub + Real.pi) / (2 * Real.pi) =
      l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 := by field_simp [hpi]; ring
  cases s with
  | type0 => simp only [dualCand, chiralOmega, hdiff]
  | type1 => simp only [dualCand, chiralOmega, hdiff]
  | type2 n =>
    simp only [dualCand, chiralOmega, hdiff, hsum, qB_swap23 h1 h2 h3]
    have harg : l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 - 2 * (n : ℝ) * l1 =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * ((n - 1 : ℤ) : ℝ) + 1) * l1 := by
      simp only [Int.cast_sub, Int.cast_one]; ring
    rw [harg]; ring
  | type3 n =>
    simp only [dualCand, chiralOmega, hdiff, hsum, qB_swap23 h1 h2 h3]
    have harg : l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 - (2 * (n : ℝ) + 1) * l1 =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1 := by ring
    rw [harg]; ring

lemma cuffMin1_swap23 (W : ThreeBoundaryWormhole) : cuffMin1 (swap23Wormhole W) = cuffMin1 W := by
  simp only [cuffMin1, swap23Wormhole, add_comm (W.l3L + W.l3R)]

lemma simpleClosedCost_swap23 (W : ThreeBoundaryWormhole) (s : SimpleCand) :
    simpleClosedCost (swap23Wormhole W) s = simpleClosedCost W (dualCand s) := by
  cases s <;>
    simp [simpleClosedCost, dualCand, cuffMin1, cuffMin2, cuffMin3, swap23Wormhole,
      add_comm]

lemma simpleArea_swap23 (W : ThreeBoundaryWormhole) (ua ub va vb : ℝ) (s : SimpleCand) :
    simpleArea (swap23Wormhole W) (ua + Real.pi) (ub + Real.pi) (va + Real.pi) (vb + Real.pi) s =
      simpleArea W ua ub va vb (dualCand s) := by
  unfold simpleArea
  rw [simpleClosedCost_swap23]
  dsimp only [swap23Wormhole]
  rw [chiralOmega_swap23 W.hl1L W.hl2L W.hl3L, chiralOmega_swap23 W.hl1R W.hl2R W.hl3R]

lemma simpleCyclicHolds_of_swap23 {W : ThreeBoundaryWormhole} {P : FiveRegionCauchySlice}
    {T : Fin 5 → SimpleCand}
    (h : SimpleCyclicHolds (swap23Wormhole W) (shiftPiSlice P) (fun i => dualCandInv (T i))) :
    SimpleCyclicHolds W P T := by
  rcases h with ⟨Q', hQ'⟩
  refine ⟨fun i => dualCand (Q' i), ?_⟩
  simp only [unwrappedU_shiftPi, unwrappedV_shiftPi, simpleArea_swap23, dualCand_dualCandInv,
    cuffMin1_swap23] at hQ'
  exact hQ'

/-! #### Metric-cone surplus lemma and logarithmic product combiner -/

lemma nonneg_of_metric_cone (W : ThreeBoundaryWormhole) (a1 a2 a3 : ℤ)
    (h1 : 0 ≤ a2 + a3) (h2 : 0 ≤ a1 + a3) (h3 : 0 ≤ a1 + a2) :
    0 ≤ (a1 : ℝ) * cuffMin1 W + (a2 : ℝ) * cuffMin2 W + (a3 : ℝ) * cuffMin3 W := by
  have t1 : 0 ≤ cuffMin2 W + cuffMin3 W - cuffMin1 W := by linarith [cuffMin_tri1 W]
  have t2 : 0 ≤ cuffMin1 W + cuffMin3 W - cuffMin2 W := by linarith [cuffMin_tri2 W]
  have t3 : 0 ≤ cuffMin1 W + cuffMin2 W - cuffMin3 W := by linarith [cuffMin_tri3 W]
  have r1 : (0 : ℝ) ≤ (a2 : ℝ) + (a3 : ℝ) := by exact_mod_cast h1
  have r2 : (0 : ℝ) ≤ (a1 : ℝ) + (a3 : ℝ) := by exact_mod_cast h2
  have r3 : (0 : ℝ) ≤ (a1 : ℝ) + (a2 : ℝ) := by exact_mod_cast h3
  have hid : (a1 : ℝ) * cuffMin1 W + (a2 : ℝ) * cuffMin2 W + (a3 : ℝ) * cuffMin3 W =
      (((a2 : ℝ) + (a3 : ℝ)) * (cuffMin2 W + cuffMin3 W - cuffMin1 W) +
       ((a1 : ℝ) + (a3 : ℝ)) * (cuffMin1 W + cuffMin3 W - cuffMin2 W) +
       ((a1 : ℝ) + (a2 : ℝ)) * (cuffMin1 W + cuffMin2 W - cuffMin3 W)) / 2 := by ring
  rw [hid]
  have p1 : 0 ≤ ((a2 : ℝ) + (a3 : ℝ)) * (cuffMin2 W + cuffMin3 W - cuffMin1 W) := mul_nonneg r1 t1
  have p2 : 0 ≤ ((a1 : ℝ) + (a3 : ℝ)) * (cuffMin1 W + cuffMin3 W - cuffMin2 W) := mul_nonneg r2 t2
  have p3 : 0 ≤ ((a1 : ℝ) + (a2 : ℝ)) * (cuffMin1 W + cuffMin2 W - cuffMin3 W) := mul_nonneg r3 t3
  linarith

lemma sum_log_mul_le_of_prod_le {ι : Type*} (s : Finset ι) {c : ℝ} (hc : 0 < c)
    {f g : ι → ℝ} (hf : ∀ i ∈ s, 0 < f i) (hg : ∀ i ∈ s, 0 < g i)
    {cost : ℝ} (hprod : Real.exp cost * (∏ i ∈ s, f i) ≤ ∏ i ∈ s, g i) :
    (∑ i ∈ s, Real.log (c * f i)) + cost ≤ ∑ i ∈ s, Real.log (c * g i) := by
  have hlog_f : ∑ i ∈ s, Real.log (c * f i) = Real.log (∏ i ∈ s, (c * f i)) :=
    (Real.log_prod (fun i hi => ne_of_gt (mul_pos hc (hf i hi)))).symm
  have hlog_g : ∑ i ∈ s, Real.log (c * g i) = Real.log (∏ i ∈ s, (c * g i)) :=
    (Real.log_prod (fun i hi => ne_of_gt (mul_pos hc (hg i hi)))).symm
  rw [hlog_f, hlog_g, Finset.prod_mul_distrib, Finset.prod_mul_distrib]
  have hpf : 0 < ∏ i ∈ s, f i := Finset.prod_pos hf
  have hpc : 0 < ∏ _i ∈ s, c := Finset.prod_pos (fun _ _ => hc)
  have hmul : Real.exp cost * ((∏ _i ∈ s, c) * (∏ i ∈ s, f i)) ≤ (∏ _i ∈ s, c) * (∏ i ∈ s, g i) := by
    calc
      Real.exp cost * ((∏ _i ∈ s, c) * (∏ i ∈ s, f i))
        = (∏ _i ∈ s, c) * (Real.exp cost * (∏ i ∈ s, f i)) := by ring
      _ ≤ (∏ _i ∈ s, c) * (∏ i ∈ s, g i) := mul_le_mul_of_nonneg_left hprod (le_of_lt hpc)
  have hle := Real.log_le_log (by positivity) hmul
  rw [Real.log_mul (ne_of_gt (Real.exp_pos cost)) (ne_of_gt (mul_pos hpc hpf)), Real.log_exp] at hle
  linarith

lemma simpleCyclicHolds_of_chiral_prod (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T Q : Fin 5 → SimpleCand) (costL costR : ℝ)
    (hL : Real.exp costL *
        (∏ i : Fin 5, chiralOmega W.l1L W.l2L W.l3L (unwrappedU P i.val) (unwrappedU P (i.val + 2)) (Q i)) ≤
        ∏ i : Fin 5, chiralOmega W.l1L W.l2L W.l3L (unwrappedU P i.val) (unwrappedU P (i.val + 3)) (T i))
    (hR : Real.exp costR *
        (∏ i : Fin 5, chiralOmega W.l1R W.l2R W.l3R (unwrappedV P i.val) (unwrappedV P (i.val + 2)) (Q i)) ≤
        ∏ i : Fin 5, chiralOmega W.l1R W.l2R W.l3R (unwrappedV P i.val) (unwrappedV P (i.val + 3)) (T i))
    (hcl : (∑ i : Fin 5, simpleClosedCost W (Q i)) + cuffMin1 W ≤
        (∑ i : Fin 5, simpleClosedCost W (T i)) + costL + costR) :
    SimpleCyclicHolds W P T := by
  refine ⟨Q, ?_⟩
  have hlogL := sum_log_mul_le_of_prod_le Finset.univ (c := 2 * Real.pi / W.l1L)
    (by have := W.hl1L; positivity)
    (fun i _ => by
      have hi := unwrappedU_interval P (a := i.val) (b := i.val + 2) (by omega) (by omega)
      exact chiralOmega_pos W.hl1L W.hl2L W.hl3L hi.1 hi.2 (Q i))
    (fun i _ => by
      have hi := unwrappedU_interval P (a := i.val) (b := i.val + 3) (by omega) (by omega)
      exact chiralOmega_pos W.hl1L W.hl2L W.hl3L hi.1 hi.2 (T i))
    hL
  have hlogR := sum_log_mul_le_of_prod_le Finset.univ (c := 2 * Real.pi / W.l1R)
    (by have := W.hl1R; positivity)
    (fun i _ => by
      have hi := unwrappedV_interval P (a := i.val) (b := i.val + 2) (by omega) (by omega)
      exact chiralOmega_pos W.hl1R W.hl2R W.hl3R hi.1 hi.2 (Q i))
    (fun i _ => by
      have hi := unwrappedV_interval P (a := i.val) (b := i.val + 3) (by omega) (by omega)
      exact chiralOmega_pos W.hl1R W.hl2R W.hl3R hi.1 hi.2 (T i))
    hR
  simp only [simpleArea, Finset.sum_add_distrib]
  linarith

/-! #### Workhorse chiral inequalities (Plücker & `cosh X * cosh Y`) -/

/-- Exact sign-definite pairing for `type2 n` and `type3 n` on arbitrary real endpoints `ua, ub`. -/
lemma chiralPair_type2_neg {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ua ub : ℝ) (n : ℤ) :
    chiralPair l1 l2 l3 ua ub (simpleWord (.type2 n)) =
      -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 ua ub (.type2 n)) := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  simp only [simpleWord]
  rw [mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2_inv h1 h2 h3]
  have hsum : l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
      l1 * (ub + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
      l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1 := by
    simp only [Int.cast_neg]; field_simp [hpi]; ring
  have hdiff : l1 * (ub + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
      l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
      l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by
    simp only [Int.cast_neg]; field_simp [hpi]; ring
  rw [hsum, hdiff]; rfl

lemma chiralPair_type3_pos {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ua ub : ℝ) (n : ℤ) :
    chiralPair l1 l2 l3 ua ub (simpleWord (.type3 n)) =
      (2 * Real.pi / l1) * chiralOmega l1 l2 l3 ua ub (.type3 n) := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  simp only [simpleWord]
  rw [mul_assoc, chiralPair_g1_zpow_left, chiralPair_g1_zpow_right, chiralPair_g2 h1 h2 h3]
  have hsum : l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) +
      l1 * (ub + ((-1 - n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
      l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1 := by
    simp only [Int.cast_sub, Int.cast_neg, Int.cast_one]; field_simp [hpi]; ring
  have hdiff : l1 * (ub + ((-1 - n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) -
      l1 * (ua + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
      -(l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) := by
    simp only [Int.cast_sub, Int.cast_neg, Int.cast_one]; field_simp [hpi]; ring
  have hadd : l1 + -(l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) =
      l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by ring
  rw [hsum, hdiff, Real.cosh_neg, hadd]; rfl

lemma chiralOmega_type2_pos_any {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ua ub : ℝ) (n : ℤ) : 0 < chiralOmega l1 l2 l3 ua ub (.type2 n) :=
  lt_trans zero_lt_one (one_lt_chiralOmega_type2 h1 h2 h3 n)

lemma chiralOmega_type3_pos_any {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ua ub : ℝ) (n : ℤ) : 0 < chiralOmega l1 l2 l3 ua ub (.type3 n) :=
  lt_trans zero_lt_one (one_lt_chiralOmega_type3 h1 h2 h3 n)

/-- Chiral Plücker for two Type-0 curves: for `a < b < c < d`,
`Ω₀(a, c) * Ω₀(b, d) > Ω₀(a, b) * Ω₀(c, d)` and `> Ω₀(a, d) * Ω₀(b, c)`. -/
lemma chiral_plucker_00 {l1 l2 l3 a b c d : ℝ} (h1 : 0 < l1) :
    chiralOmega l1 l2 l3 a c .type0 * chiralOmega l1 l2 l3 b d .type0 =
      chiralOmega l1 l2 l3 a b .type0 * chiralOmega l1 l2 l3 c d .type0 +
      chiralOmega l1 l2 l3 a d .type0 * chiralOmega l1 l2 l3 b c .type0 := by
  have hp := plucker_identity (boundaryVec l1 a) (boundaryVec l1 b) (boundaryVec l1 c) (boundaryVec l1 d)
  have hpair : ∀ x y : ℝ, symplecticPair (boundaryVec l1 x) (boundaryVec l1 y) =
      (2 * Real.pi / l1) * chiralOmega l1 l2 l3 x y .type0 := by
    intro x y
    have h := chiralPair_one h1 l2 l3 x y
    unfold chiralPair at h
    rw [map_one, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec] at h
    rw [h]; dsimp [chiralOmega]; congr 2; ring
  simp only [hpair] at hp
  have hfac : (2 * Real.pi / l1) ^ 2 ≠ 0 := by positivity
  have h1' : (2 * Real.pi / l1) ^ 2 *
        (chiralOmega l1 l2 l3 a c .type0 * chiralOmega l1 l2 l3 b d .type0) =
      (2 * Real.pi / l1) ^ 2 *
        (chiralOmega l1 l2 l3 a b .type0 * chiralOmega l1 l2 l3 c d .type0 +
         chiralOmega l1 l2 l3 a d .type0 * chiralOmega l1 l2 l3 b c .type0) := by
    linear_combination hp
  exact mul_left_cancel₀ hfac h1'

/-- Left-side chiral Plücker for Type-0 + Type-2(n) (or Type-3(n)): for ANY `a < b < c` and ANY `d`,
`Ω₀(a, c) * Ωₜ(b, d) = Ω₀(a, b) * Ωₜ(c, d) + Ωₜ(a, d) * Ω₀(b, c)` (all terms positive!). -/
lemma chiral_plucker_0_left {l1 l2 l3 a b c d : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (s : SimpleCand) (hs : (∃ n, s = .type2 n) ∨ (∃ n, s = .type3 n)) :
    chiralOmega l1 l2 l3 a c .type0 * chiralOmega l1 l2 l3 b d s =
      chiralOmega l1 l2 l3 a b .type0 * chiralOmega l1 l2 l3 c d s +
      chiralOmega l1 l2 l3 a d s * chiralOmega l1 l2 l3 b c .type0 := by
  have hp := plucker_identity (boundaryVec l1 a) (boundaryVec l1 b) (boundaryVec l1 c)
    (Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord s)).1 (boundaryVec l1 d))
  have h0 : ∀ x y : ℝ, symplecticPair (boundaryVec l1 x) (boundaryVec l1 y) =
      (2 * Real.pi / l1) * chiralOmega l1 l2 l3 x y .type0 := by
    intro x y
    have h := chiralPair_one h1 l2 l3 x y
    unfold chiralPair at h
    rw [map_one, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec] at h
    rw [h]; dsimp [chiralOmega]; congr 2; ring
  have hfac : (2 * Real.pi / l1) ^ 2 ≠ 0 := by positivity
  rcases hs with ⟨n, rfl⟩ | ⟨n, rfl⟩
  · have ht : ∀ x : ℝ, symplecticPair (boundaryVec l1 x)
        (Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord (.type2 n))).1 (boundaryVec l1 d)) =
        -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 x d (.type2 n)) := fun x =>
      chiralPair_type2_neg h1 h2 h3 x d n
    simp only [h0, ht] at hp
    have h1' : (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a c .type0 * chiralOmega l1 l2 l3 b d (.type2 n)) =
        (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a b .type0 * chiralOmega l1 l2 l3 c d (.type2 n) +
           chiralOmega l1 l2 l3 a d (.type2 n) * chiralOmega l1 l2 l3 b c .type0) := by
      linear_combination -hp
    exact mul_left_cancel₀ hfac h1'
  · have ht : ∀ x : ℝ, symplecticPair (boundaryVec l1 x)
        (Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord (.type3 n))).1 (boundaryVec l1 d)) =
        (2 * Real.pi / l1) * chiralOmega l1 l2 l3 x d (.type3 n) := fun x =>
      chiralPair_type3_pos h1 h2 h3 x d n
    simp only [h0, ht] at hp
    have h1' : (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a c .type0 * chiralOmega l1 l2 l3 b d (.type3 n)) =
        (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a b .type0 * chiralOmega l1 l2 l3 c d (.type3 n) +
           chiralOmega l1 l2 l3 a d (.type3 n) * chiralOmega l1 l2 l3 b c .type0) := by
      linear_combination hp
    exact mul_left_cancel₀ hfac h1'

/-- Right-side chiral Plücker for Type-2(n)/Type-3(n) + Type-0: for ANY `a` and ANY `b < c < d`,
`Ωₜ(a, c) * Ω₀(b, d) = Ωₜ(a, b) * Ω₀(c, d) + Ωₜ(a, d) * Ω₀(b, c)` (all terms positive!). -/
lemma chiral_plucker_0_right {l1 l2 l3 a b c d : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (s : SimpleCand) (hs : (∃ n, s = .type2 n) ∨ (∃ n, s = .type3 n)) :
    chiralOmega l1 l2 l3 a c s * chiralOmega l1 l2 l3 b d .type0 =
      chiralOmega l1 l2 l3 a b s * chiralOmega l1 l2 l3 c d .type0 +
      chiralOmega l1 l2 l3 a d s * chiralOmega l1 l2 l3 b c .type0 := by
  set M := chiralRho l1 l2 l3 (simpleWord s)
  have hp := plucker_identity
    (Matrix.mulVec (M⁻¹).1 (boundaryVec l1 a))
    (boundaryVec l1 b) (boundaryVec l1 c) (boundaryVec l1 d)
  have hshift : ∀ y : ℝ,
      symplecticPair (Matrix.mulVec (M⁻¹).1 (boundaryVec l1 a)) (boundaryVec l1 y) =
        chiralPair l1 l2 l3 a y (simpleWord s) := by
    intro y
    have h := symplecticPair_mulVec M (Matrix.mulVec (M⁻¹).1 (boundaryVec l1 a)) (boundaryVec l1 y)
    rw [Matrix.mulVec_mulVec, ← Matrix.SpecialLinearGroup.coe_mul, mul_inv_cancel,
      Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec] at h
    exact h.symm
  have h0 : ∀ x y : ℝ, symplecticPair (boundaryVec l1 x) (boundaryVec l1 y) =
      (2 * Real.pi / l1) * chiralOmega l1 l2 l3 x y .type0 := by
    intro x y
    have h := chiralPair_one h1 l2 l3 x y
    unfold chiralPair at h
    rw [map_one, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec] at h
    rw [h]; dsimp [chiralOmega]; congr 2; ring
  have hfac : (2 * Real.pi / l1) ^ 2 ≠ 0 := by positivity
  simp only [hshift, h0] at hp
  rcases hs with ⟨n, rfl⟩ | ⟨n, rfl⟩
  · simp only [chiralPair_type2_neg h1 h2 h3] at hp
    have h1' : (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a c (.type2 n) * chiralOmega l1 l2 l3 b d .type0) =
        (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a b (.type2 n) * chiralOmega l1 l2 l3 c d .type0 +
           chiralOmega l1 l2 l3 a d (.type2 n) * chiralOmega l1 l2 l3 b c .type0) := by
      linear_combination -hp
    exact mul_left_cancel₀ hfac h1'
  · simp only [chiralPair_type3_pos h1 h2 h3] at hp
    have h1' : (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a c (.type3 n) * chiralOmega l1 l2 l3 b d .type0) =
        (2 * Real.pi / l1) ^ 2 *
          (chiralOmega l1 l2 l3 a b (.type3 n) * chiralOmega l1 l2 l3 c d .type0 +
           chiralOmega l1 l2 l3 a d (.type3 n) * chiralOmega l1 l2 l3 b c .type0) := by
      linear_combination hp
    exact mul_left_cancel₀ hfac h1'

/-- Master `cosh X * cosh Y` inequality: if `0 < δ < l1`, `a + b = δ`, and `|X - Y| = |δ - 2 k l1|`
for some `k : ℤ`, then `sinh a * sinh b < cosh X * cosh Y`. -/
lemma sinh_mul_sinh_lt_cosh_mul_cosh {X Y a b l1 : ℝ} (h1 : 0 < l1)
    (hsum_pos : 0 < a + b) (hsum_lt : a + b < l1)
    (k : ℤ) (hdiff : X - Y = (a + b) - 2 * (k : ℝ) * l1 ∨ Y - X = (a + b) - 2 * (k : ℝ) * l1) :
    Real.sinh a * Real.sinh b < Real.cosh X * Real.cosh Y := by
  have habs : a + b ≤ |X - Y| := by
    have hcore : a + b ≤ |(a + b) - 2 * (k : ℝ) * l1| := by
      by_cases hk0 : k = 0
      · simp [hk0, abs_of_pos hsum_pos]
      · by_cases hkpos : 0 < k
        · have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hkpos
          have hneg : (a + b) - 2 * (k : ℝ) * l1 < 0 := by nlinarith
          rw [abs_of_neg hneg]; nlinarith
        · have hk1 : (k : ℝ) ≤ -1 := by
            have : k ≤ -1 := by omega
            exact_mod_cast this
          have hpos : 0 < (a + b) - 2 * (k : ℝ) * l1 := by nlinarith
          rw [abs_of_pos hpos]; nlinarith
    rcases hdiff with h | h
    · rw [h]; exact hcore
    · rw [abs_sub_comm, h]; exact hcore
  have hcosh_le : Real.cosh (a + b) ≤ Real.cosh (X - Y) := by
    rw [← Real.cosh_abs (X - Y)]
    exact Real.cosh_le_cosh.mpr (by rw [abs_of_pos hsum_pos, abs_abs]; exact habs)
  have hprod_cosh : Real.cosh X * Real.cosh Y = (Real.cosh (X + Y) + Real.cosh (X - Y)) / 2 := by
    rw [Real.cosh_add, Real.cosh_sub]; ring
  have hprod_sinh : Real.sinh a * Real.sinh b = (Real.cosh (a + b) - Real.cosh (a - b)) / 2 := by
    rw [Real.cosh_add, Real.cosh_sub]; ring
  have hc1 : 1 ≤ Real.cosh (X + Y) := Real.one_le_cosh _
  have hc2 : 1 ≤ Real.cosh (a - b) := Real.one_le_cosh _
  rw [hprod_cosh, hprod_sinh]
  linarith

lemma cosh_lt_chiralOmega_type2 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1) <
      chiralOmega l1 l2 l3 ua ub (.type2 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc : 0 < Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1) :=
    Real.cosh_pos _
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) +
      Real.cosh l2 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)))) /
        Real.sinh l1 := by positivity
  nlinarith

lemma cosh_lt_chiralOmega_type3 {l1 l2 l3 ua ub : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3) (n : ℤ) :
    Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1) <
      chiralOmega l1 l2 l3 ua ub (.type3 n) := by
  simp only [chiralOmega]
  have hb : 1 < Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) :=
    one_lt_sinh_mul_sinh_boostAlpha h1 h2 h3
  have hc : 0 < Real.cosh (l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1) :=
    Real.cosh_pos _
  have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
  have hterm : 0 < (Real.cosh l3 * Real.cosh (l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) +
      Real.cosh l2 * Real.cosh (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi))) /
        Real.sinh l1 := by positivity
  nlinarith

/-! #### Lemma 4.1: Single Complement `T_i ↔ P_{i+3}` -/

def compCand (i : Fin 5) (s : SimpleCand) : SimpleCand :=
  if i.val < 2 then
    match s with
    | .type0 => .type1
    | .type1 => .type0
    | .type2 n => .type3 n
    | .type3 n => .type2 (n + 1)
  else
    match s with
    | .type0 => .type1
    | .type1 => .type0
    | .type2 n => .type3 (n - 1)
    | .type3 n => .type2 n

lemma chiralOmega_compCand (l1 l2 l3 : ℝ) (C : ChiralSlice) (i : Fin 5) (s : SimpleCand) :
    chiralOmega l1 l2 l3 (unwrappedC C (i + 3).val) (unwrappedC C ((i + 3).val + 2)) (compCand i s) =
      chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) s := by
  have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
  have hbase : ∀ (ua ub : ℝ) (t : SimpleCand),
      chiralOmega l1 l2 l3 ub (ua + 2 * Real.pi)
        (match t with | .type0 => .type1 | .type1 => .type0 | .type2 n => .type3 n | .type3 n => .type2 (n + 1)) =
        chiralOmega l1 l2 l3 ua ub t := by
    intro ua ub t
    have hdiff : l1 * (ua + 2 * Real.pi) / (2 * Real.pi) - l1 * ub / (2 * Real.pi) =
        l1 - (l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi)) := by field_simp [hpi]; ring
    have hdiff2 : l1 - (l1 * (ua + 2 * Real.pi) / (2 * Real.pi) - l1 * ub / (2 * Real.pi)) =
        l1 * ub / (2 * Real.pi) - l1 * ua / (2 * Real.pi) := by linarith
    have hsum : l1 * ub / (2 * Real.pi) + l1 * (ua + 2 * Real.pi) / (2 * Real.pi) =
        l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 := by field_simp [hpi]; ring
    cases t with
    | type0 => simp only [chiralOmega, hdiff2]
    | type1 => simp only [chiralOmega, hdiff]
    | type2 n =>
      simp only [chiralOmega]
      rw [hdiff2, hdiff, hsum]
      have harg : l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 - (2 * (n : ℝ) + 1) * l1 =
          l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - 2 * (n : ℝ) * l1 := by ring
      rw [harg]
    | type3 n =>
      simp only [chiralOmega]
      rw [hdiff2, hdiff, hsum]
      have harg : l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) + l1 - 2 * ((n + 1 : ℤ) : ℝ) * l1 =
          l1 * ua / (2 * Real.pi) + l1 * ub / (2 * Real.pi) - (2 * (n : ℝ) + 1) * l1 := by
        simp only [Int.cast_add, Int.cast_one]; ring
      rw [harg]
  have hshift_back : ∀ (ua ub : ℝ) (t : SimpleCand),
      chiralOmega l1 l2 l3 (ub - 2 * Real.pi) ua
        (match t with | .type0 => .type1 | .type1 => .type0 | .type2 n => .type3 (n - 1) | .type3 n => .type2 n) =
        chiralOmega l1 l2 l3 ua ub t := by
    intro ua ub t
    have h := chiralOmega_shift l1 l2 l3 ub (ua + 2 * Real.pi) (-1)
      (match t with | .type0 => .type1 | .type1 => .type0 | .type2 n => .type3 n | .type3 n => .type2 (n + 1))
    rw [hbase ua ub t] at h
    have hu1 : ub + ((-1 : ℤ) : ℝ) * (2 * Real.pi) = ub - 2 * Real.pi := by simp; ring
    have hu2 : (ua + 2 * Real.pi) + ((-1 : ℤ) : ℝ) * (2 * Real.pi) = ua := by simp
    rw [hu1, hu2] at h
    cases t <;> simpa [shiftCand, sub_eq_add_neg] using h
  fin_cases i
  · change chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) _ =
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) s
    have h5 : unwrappedC C 5 = unwrappedC C 0 + 2 * Real.pi := unwrappedC_add_five C 0
    rw [h5]
    exact hbase (unwrappedC C 0) (unwrappedC C 3) s
  · change chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) _ =
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) s
    have h6 : unwrappedC C 6 = unwrappedC C 1 + 2 * Real.pi := unwrappedC_add_five C 1
    rw [h6]
    exact hbase (unwrappedC C 1) (unwrappedC C 4) s
  · change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) _ =
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) s
    have h5 : unwrappedC C 0 = unwrappedC C 5 - 2 * Real.pi := by
      have := unwrappedC_add_five C 0; linarith
    rw [h5]; exact hshift_back (unwrappedC C 2) (unwrappedC C 5) s
  · change chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) _ =
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) s
    have h6 : unwrappedC C 1 = unwrappedC C 6 - 2 * Real.pi := by
      have := unwrappedC_add_five C 1; linarith
    rw [h6]; exact hshift_back (unwrappedC C 3) (unwrappedC C 6) s
  · change chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) _ =
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) s
    have h7 : unwrappedC C 2 = unwrappedC C 7 - 2 * Real.pi := by
      have := unwrappedC_add_five C 2; linarith
    rw [h7]; exact hshift_back (unwrappedC C 4) (unwrappedC C 7) s

/-! #### Lemma 4.2: Pairwise Reduction `(T_i, T_{i+2}) → (P_i, P_{i+3})` -/

/-- Exact chiral pairwise reduction for `i = 0`: `(T_0, T_2) → (P_0, P_3)` on valid type pairs. -/
lemma chiral_pair_red_0 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (C : ChiralSlice) (t0 t2 : SimpleCand) :
    match t0, t2 with
    | .type0, .type0 =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) .type0
    | .type0, .type2 n =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n) ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n)
    | .type2 n, .type0 =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) (.type2 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type2 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) .type0
    | .type0, .type3 n =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type3 n) ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type3 n)
    | .type3 n, .type0 =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) (.type3 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type3 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) .type0
    | .type2 n0, .type2 n2 =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type2 n0) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2)
    | .type3 n0, .type3 n2 =>
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type3 n0) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type3 n2)
    | _, _ => True := by
  have hm := unwrappedC_strictMono C
  have h02 : unwrappedC C 0 < unwrappedC C 2 := hm (by decide : 0 < 2)
  have h23 : unwrappedC C 2 < unwrappedC C 3 := hm (by decide : 2 < 3)
  have h35 : unwrappedC C 3 < unwrappedC C 5 := hm (by decide : 3 < 5)
  have h05 : unwrappedC C 5 = unwrappedC C 0 + 2 * Real.pi := unwrappedC_add_five C 0
  have hpi : 0 < 2 * Real.pi := by positivity
  have h0_pos : ∀ {a b : ℕ}, a < b → 0 < chiralOmega l1 l2 l3 (unwrappedC C a) (unwrappedC C b) .type0 := by
    intro a b hab
    dsimp [chiralOmega]
    apply Real.sinh_pos_iff.mpr
    have hlt := hm hab
    have : l1 * unwrappedC C b / (2 * Real.pi) - l1 * unwrappedC C a / (2 * Real.pi) =
        l1 * (unwrappedC C b - unwrappedC C a) / (2 * Real.pi) := by ring
    rw [this]; positivity
  cases t0 with
  | type1 => cases t2 <;> trivial
  | type0 =>
    cases t2 with
    | type1 => trivial
    | type0 =>
      have hp := chiral_plucker_00 (l2 := l2) (l3 := l3)
        (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 5) h1
      have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 5) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
        mul_pos (h0_pos (by decide)) (h0_pos (by decide))
      linarith
    | type2 n =>
      have hp := chiral_plucker_0_left
        (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 5)
        h1 h2 h3 (.type2 n) (Or.inl ⟨n, rfl⟩)
      have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 5) (.type2 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
        mul_pos (chiralOmega_type2_pos_any h1 h2 h3 _ _ n) (h0_pos (by decide))
      linarith
    | type3 n =>
      have hp := chiral_plucker_0_left
        (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 5)
        h1 h2 h3 (.type3 n) (Or.inr ⟨n, rfl⟩)
      have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 5) (.type3 n) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
        mul_pos (chiralOmega_type3_pos_any h1 h2 h3 _ _ n) (h0_pos (by decide))
      linarith
  | type2 n0 =>
    cases t2 with
    | type1 | type3 _ => trivial
    | type0 =>
      have hp := chiral_plucker_0_right
        (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 5)
        h1 h2 h3 (.type2 n0) (Or.inl ⟨n0, rfl⟩)
      have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 5) (.type2 n0) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
        mul_pos (chiralOmega_type2_pos_any h1 h2 h3 _ _ n0) (h0_pos (by decide))
      linarith
    | type2 n2 =>
      set a := l1 * unwrappedC C 2 / (2 * Real.pi) - l1 * unwrappedC C 0 / (2 * Real.pi)
      set b := l1 * unwrappedC C 5 / (2 * Real.pi) - l1 * unwrappedC C 3 / (2 * Real.pi)
      set X := l1 * unwrappedC C 0 / (2 * Real.pi) + l1 * unwrappedC C 3 / (2 * Real.pi) - 2 * (n0 : ℝ) * l1
      set Y := l1 * unwrappedC C 2 / (2 * Real.pi) + l1 * unwrappedC C 5 / (2 * Real.pi) - 2 * (n2 : ℝ) * l1
      have ha : 0 < a := by
        have : a = l1 * (unwrappedC C 2 - unwrappedC C 0) / (2 * Real.pi) := by dsimp [a]; ring
        rw [this]; positivity
      have hb : 0 < b := by
        have : b = l1 * (unwrappedC C 5 - unwrappedC C 3) / (2 * Real.pi) := by dsimp [b]; ring
        rw [this]; positivity
      have hab_lt : a + b < l1 := by
        have : l1 - (a + b) = l1 * (unwrappedC C 3 - unwrappedC C 2) / (2 * Real.pi) := by
          dsimp [a, b]; rw [h05]; field_simp [ne_of_gt hpi]; ring
        have hpos : 0 < l1 * (unwrappedC C 3 - unwrappedC C 2) / (2 * Real.pi) := by positivity
        linarith
      have hdiff : Y - X = (a + b) - 2 * ((n2 - n0 : ℤ) : ℝ) * l1 := by
        dsimp [X, Y, a, b]; simp only [Int.cast_sub]; ring
      have hcc := sinh_mul_sinh_lt_cosh_mul_cosh h1 (add_pos ha hb) hab_lt (n2 - n0) (Or.inr hdiff)
      have h1' := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 0) (ub := unwrappedC C 3) h1 h2 h3 n0
      have h2' := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 2) (ub := unwrappedC C 5) h1 h2 h3 n2
      have hmul : Real.cosh X * Real.cosh Y <
          chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type2 n0) *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) :=
        mul_lt_mul'' h1' h2' (le_of_lt (Real.cosh_pos X)) (le_of_lt (Real.cosh_pos Y))
      exact le_of_lt (lt_trans hcc hmul)
  | type3 n0 =>
    cases t2 with
    | type1 | type2 _ => trivial
    | type0 =>
      have hp := chiral_plucker_0_right
        (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 5)
        h1 h2 h3 (.type3 n0) (Or.inr ⟨n0, rfl⟩)
      have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 5) (.type3 n0) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
        mul_pos (chiralOmega_type3_pos_any h1 h2 h3 _ _ n0) (h0_pos (by decide))
      linarith
    | type3 n2 =>
      set a := l1 * unwrappedC C 2 / (2 * Real.pi) - l1 * unwrappedC C 0 / (2 * Real.pi)
      set b := l1 * unwrappedC C 5 / (2 * Real.pi) - l1 * unwrappedC C 3 / (2 * Real.pi)
      set X := l1 * unwrappedC C 0 / (2 * Real.pi) + l1 * unwrappedC C 3 / (2 * Real.pi) - (2 * (n0 : ℝ) + 1) * l1
      set Y := l1 * unwrappedC C 2 / (2 * Real.pi) + l1 * unwrappedC C 5 / (2 * Real.pi) - (2 * (n2 : ℝ) + 1) * l1
      have ha : 0 < a := by
        have : a = l1 * (unwrappedC C 2 - unwrappedC C 0) / (2 * Real.pi) := by dsimp [a]; ring
        rw [this]; positivity
      have hb : 0 < b := by
        have : b = l1 * (unwrappedC C 5 - unwrappedC C 3) / (2 * Real.pi) := by dsimp [b]; ring
        rw [this]; positivity
      have hab_lt : a + b < l1 := by
        have : l1 - (a + b) = l1 * (unwrappedC C 3 - unwrappedC C 2) / (2 * Real.pi) := by
          dsimp [a, b]; rw [h05]; field_simp [ne_of_gt hpi]; ring
        have hpos : 0 < l1 * (unwrappedC C 3 - unwrappedC C 2) / (2 * Real.pi) := by positivity
        linarith
      have hdiff : Y - X = (a + b) - 2 * ((n2 - n0 : ℤ) : ℝ) * l1 := by
        dsimp [X, Y, a, b]; simp only [Int.cast_sub]; ring
      have hcc := sinh_mul_sinh_lt_cosh_mul_cosh h1 (add_pos ha hb) hab_lt (n2 - n0) (Or.inr hdiff)
      have h1' := cosh_lt_chiralOmega_type3 (ua := unwrappedC C 0) (ub := unwrappedC C 3) h1 h2 h3 n0
      have h2' := cosh_lt_chiralOmega_type3 (ua := unwrappedC C 2) (ub := unwrappedC C 5) h1 h2 h3 n2
      have hmul : Real.cosh X * Real.cosh Y <
          chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (.type3 n0) *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type3 n2) :=
        mul_lt_mul'' h1' h2' (le_of_lt (Real.cosh_pos X)) (le_of_lt (Real.cosh_pos Y))
      exact le_of_lt (lt_trans hcc hmul)

/-- General chiral pairwise reduction at any starting index `i : Fin 5`!
Note the shift adjustment when `(i + 2).val < i.val` or `(i + 3).val < i.val`. -/
def pairRedOut (i : Fin 5) (t1 t2 : SimpleCand) : Option (SimpleCand × SimpleCand) :=
  let sh : ℤ := if i.val = 2 then -1 else 0
  match t1, t2 with
  | .type0, .type0 => some (.type0, .type0)
  | .type0, .type2 n => some (.type0, .type2 (n + sh))
  | .type2 n, .type0 => some (.type2 n, .type0)
  | .type0, .type3 n => some (.type0, .type3 (n + sh))
  | .type3 n, .type0 => some (.type3 n, .type0)
  | .type2 _, .type2 _ => some (.type0, .type0)
  | .type3 _, .type3 _ => some (.type0, .type0)
  | _, _ => none

lemma chiral_pair_red {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (C : ChiralSlice) (i : Fin 5) (t1 t2 q1 q2 : SimpleCand)
    (hres : pairRedOut i t1 t2 = some (q1, q2)) :
    chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) q1 *
      chiralOmega l1 l2 l3 (unwrappedC C (i + 3).val) (unwrappedC C ((i + 3).val + 2)) q2 ≤
    chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) t1 *
      chiralOmega l1 l2 l3 (unwrappedC C (i + 2).val) (unwrappedC C ((i + 2).val + 3)) t2 := by
  set C' : ChiralSlice :=
    ⟨fun k => unwrappedC C (i.val + k.val),
      unwrappedC_strictMono C (by omega),
      unwrappedC_strictMono C (by omega),
      unwrappedC_strictMono C (by omega),
      unwrappedC_strictMono C (by omega),
      by rw [← unwrappedC_add_five]; exact unwrappedC_strictMono C (by omega)⟩
  have hC' : ∀ k : ℕ, unwrappedC C' k = unwrappedC C (i.val + k) := by
    intro k
    conv_lhs => unfold unwrappedC; dsimp [C']
    have hsplit : i.val + k = (i.val + k % 5) + 5 * (k / 5) := by omega
    conv_rhs => rw [hsplit, unwrappedC_add_mul_five]
  have hshift_i2 : ∀ s : SimpleCand,
      chiralOmega l1 l2 l3 (unwrappedC C (i + 2).val) (unwrappedC C ((i + 2).val + 3)) s =
        chiralOmega l1 l2 l3 (unwrappedC C' 2) (unwrappedC C' 5)
          (if i.val ≥ 3 then shiftCand 1 s else s) := by
    intro s
    rw [hC' 2, hC' 5]
    fin_cases i
    · rfl
    · rfl
    · rfl
    · change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) s =
        chiralOmega l1 l2 l3 (unwrappedC C 5) (unwrappedC C 8) (shiftCand 1 s)
      have h5 := unwrappedC_add_five C 0
      have h8 := unwrappedC_add_five C 3
      rw [h5, h8]
      simpa using (chiralOmega_shift l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) 1 s).symm
    · change chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) s =
        chiralOmega l1 l2 l3 (unwrappedC C 6) (unwrappedC C 9) (shiftCand 1 s)
      have h6 := unwrappedC_add_five C 1
      have h9 := unwrappedC_add_five C 4
      rw [h6, h9]
      simpa using (chiralOmega_shift l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) 1 s).symm
  have hshift_i3 : ∀ s : SimpleCand,
      chiralOmega l1 l2 l3 (unwrappedC C (i + 3).val) (unwrappedC C ((i + 3).val + 2)) s =
        chiralOmega l1 l2 l3 (unwrappedC C' 3) (unwrappedC C' 5)
          (if i.val ≥ 2 then shiftCand 1 s else s) := by
    intro s
    rw [hC' 3, hC' 5]
    fin_cases i
    · rfl
    · rfl
    · change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) s =
        chiralOmega l1 l2 l3 (unwrappedC C 5) (unwrappedC C 7) (shiftCand 1 s)
      have h5 := unwrappedC_add_five C 0
      have h7 := unwrappedC_add_five C 2
      rw [h5, h7]
      simpa using (chiralOmega_shift l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) 1 s).symm
    · change chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) s =
        chiralOmega l1 l2 l3 (unwrappedC C 6) (unwrappedC C 8) (shiftCand 1 s)
      have h6 := unwrappedC_add_five C 1
      have h8 := unwrappedC_add_five C 3
      rw [h6, h8]
      simpa using (chiralOmega_shift l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) 1 s).symm
    · change chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) s =
        chiralOmega l1 l2 l3 (unwrappedC C 7) (unwrappedC C 9) (shiftCand 1 s)
      have h7 := unwrappedC_add_five C 2
      have h9 := unwrappedC_add_five C 4
      rw [h7, h9]
      simpa using (chiralOmega_shift l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) 1 s).symm
  have h0_eq : unwrappedC C i.val = unwrappedC C' 0 := by rw [hC' 0, add_zero]
  have h2_eq : unwrappedC C (i.val + 2) = unwrappedC C' 2 := (hC' 2).symm
  have h3_eq : unwrappedC C (i.val + 3) = unwrappedC C' 3 := (hC' 3).symm
  rw [h0_eq, h2_eq, h3_eq, hshift_i2, hshift_i3]
  set t2' := if i.val ≥ 3 then shiftCand 1 t2 else t2
  have hcore := chiral_pair_red_0 h1 h2 h3 C' t1 t2'
  cases t1 <;> cases t2 <;> simp only [pairRedOut, Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at hres
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore
  · rcases hres with ⟨rfl, rfl⟩; fin_cases i <;> simpa [t2', shiftCand] using hcore

/-! #### Lemma 4.4: Three-Triple Lemma `(T_0, T_2, T_3) = (0, 2(n_2), 3(n_3))` -/

lemma chiral_three_triple {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (C : ChiralSlice) (n2 n3 : ℤ) :
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) := by
  have hm := unwrappedC_strictMono C
  have hpi : 0 < 2 * Real.pi := by positivity
  -- Step 1: Plücker on T_0(0,3)[0] * T_2(2,5)[2(n2)] > P_0(0,2)[0] * (3,5)[2(n2)]
  have hstep1 :
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2) ≤
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) :=
    chiral_pair_red_0 h1 h2 h3 C .type0 (.type2 n2)
  -- Step 2: cosh(X)*cosh(Y) on (3,5)[2(n2)] * (3,6)[3(n3)] > P_1(1,3)[0] * P_3(3,5)[0]
  set a := l1 * unwrappedC C 3 / (2 * Real.pi) - l1 * unwrappedC C 1 / (2 * Real.pi)
  set b := l1 * unwrappedC C 5 / (2 * Real.pi) - l1 * unwrappedC C 3 / (2 * Real.pi)
  set X := l1 * unwrappedC C 3 / (2 * Real.pi) + l1 * unwrappedC C 5 / (2 * Real.pi) - 2 * (n2 : ℝ) * l1
  set Y := l1 * unwrappedC C 3 / (2 * Real.pi) + l1 * unwrappedC C 6 / (2 * Real.pi) - (2 * (n3 : ℝ) + 1) * l1
  have h05 := unwrappedC_add_five C 0
  have h16 := unwrappedC_add_five C 1
  have ha : 0 < a := by
    have : a = l1 * (unwrappedC C 3 - unwrappedC C 1) / (2 * Real.pi) := by dsimp [a]; ring
    rw [this]; have := hm (by decide : 1 < 3); positivity
  have hb : 0 < b := by
    have : b = l1 * (unwrappedC C 5 - unwrappedC C 3) / (2 * Real.pi) := by dsimp [b]; ring
    rw [this]; have := hm (by decide : 3 < 5); positivity
  have hab_lt : a + b < l1 := by
    have : l1 - (a + b) = l1 * (unwrappedC C 1 - unwrappedC C 0) / (2 * Real.pi) := by
      dsimp [a, b]; rw [h05]; field_simp [ne_of_gt hpi]; ring
    have := hm (by decide : 0 < 1)
    have hpos : 0 < l1 * (unwrappedC C 1 - unwrappedC C 0) / (2 * Real.pi) := by positivity
    linarith
  have hdiff : X - Y = (a + b) - 2 * ((n2 - n3 : ℤ) : ℝ) * l1 := by
    dsimp [X, Y, a, b]; rw [h16]; simp only [Int.cast_sub]; field_simp [ne_of_gt hpi]; ring
  have hcc := sinh_mul_sinh_lt_cosh_mul_cosh h1 (add_pos ha hb) hab_lt (n2 - n3) (Or.inl hdiff)
  have hc1 := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 3) (ub := unwrappedC C 5) h1 h2 h3 n2
  have hc2 := cosh_lt_chiralOmega_type3 (ua := unwrappedC C 3) (ub := unwrappedC C 6) h1 h2 h3 n3
  have hstep2 :
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) :=
    le_of_lt (lt_trans hcc (mul_lt_mul'' hc1 hc2 (le_of_lt (Real.cosh_pos X)) (le_of_lt (Real.cosh_pos Y))))
  have hP0_pos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 := by
    dsimp [chiralOmega]; apply Real.sinh_pos_iff.mpr
    have : l1 * unwrappedC C 2 / (2 * Real.pi) - l1 * unwrappedC C 0 / (2 * Real.pi) =
        l1 * (unwrappedC C 2 - unwrappedC C 0) / (2 * Real.pi) := by ring
    rw [this]; have := hm (by decide : 0 < 2); positivity
  have hT3_pos := chiralOmega_type3_pos_any h1 h2 h3 (unwrappedC C 3) (unwrappedC C 6) n3
  calc
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0
      = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) := by ring
    _ ≤ chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          (chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2) *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3)) :=
        mul_le_mul_of_nonneg_left hstep2 (le_of_lt hP0_pos)
    _ = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2)) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) := by ring
    _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2)) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) :=
        mul_le_mul_of_nonneg_right hstep1 (le_of_lt hT3_pos)

/-! #### Lemma 4.5: The Two Base Special Patterns `(0, 0, 2, 0, 3)` and `(0, 2, 2, 0, 3)` -/

lemma chiral_special1 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (C : ChiralSlice) (n2 n4 : ℤ) :
    (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) .type0) ≤
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by
  have hm := unwrappedC_strictMono C
  have hpi : 0 < 2 * Real.pi := by positivity
  have h0_pos : ∀ {a b : ℕ}, a < b → 0 < chiralOmega l1 l2 l3 (unwrappedC C a) (unwrappedC C b) .type0 := by
    intro a b hab
    dsimp [chiralOmega]; apply Real.sinh_pos_iff.mpr
    have : l1 * unwrappedC C b / (2 * Real.pi) - l1 * unwrappedC C a / (2 * Real.pi) =
        l1 * (unwrappedC C b - unwrappedC C a) / (2 * Real.pi) := by ring
    rw [this]; have := hm hab; positivity
  -- Step 1: T2(2,5)[2(n2)] * T3(3,6)[0] > (2,6)[2(n2)] * P3(3,5)[0]
  have hs1 : chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 6) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 := by
    have hp := chiral_plucker_0_right
      (a := unwrappedC C 2) (b := unwrappedC C 3) (c := unwrappedC C 5) (d := unwrappedC C 6)
      h1 h2 h3 (.type2 n2) (Or.inl ⟨n2, rfl⟩)
    have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 5) (unwrappedC C 6) .type0 :=
      mul_pos (chiralOmega_type2_pos_any h1 h2 h3 _ _ n2) (h0_pos (by decide))
    linarith
  -- Step 2: T0(0,3)[0] * (2,6)[2(n2)] > P0(0,2)[0] * (3,6)[2(n2)]
  have hs2 : chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type2 n2) ≤
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 6) (.type2 n2) := by
    have hp := chiral_plucker_0_left
      (a := unwrappedC C 0) (b := unwrappedC C 2) (c := unwrappedC C 3) (d := unwrappedC C 6)
      h1 h2 h3 (.type2 n2) (Or.inl ⟨n2, rfl⟩)
    have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 6) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 3) .type0 :=
      mul_pos (chiralOmega_type2_pos_any h1 h2 h3 _ _ n2) (h0_pos (by decide))
    linarith
  -- Step 3: T4(4,7)[3(n4)] * T1(6,9)[0] > (4,6)[3(n4)] * P2(7,9)[0]
  have hT1_eq : chiralOmega l1 l2 l3 (unwrappedC C 6) (unwrappedC C 9) .type0 =
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 := by
    have h6 := unwrappedC_add_five C 1
    have h9 := unwrappedC_add_five C 4
    rw [h6, h9]
    simpa [shiftCand] using chiralOmega_shift l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) 1 .type0
  have hP2_eq : chiralOmega l1 l2 l3 (unwrappedC C 7) (unwrappedC C 9) .type0 =
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0 := by
    have h7 := unwrappedC_add_five C 2
    have h9 := unwrappedC_add_five C 4
    rw [h7, h9]
    simpa [shiftCand] using chiralOmega_shift l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) 1 .type0
  have hs3 : chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (.type3 n4) *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) *
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 := by
    rw [← hT1_eq, ← hP2_eq]
    have hp := chiral_plucker_0_right
      (a := unwrappedC C 4) (b := unwrappedC C 6) (c := unwrappedC C 7) (d := unwrappedC C 9)
      h1 h2 h3 (.type3 n4) (Or.inr ⟨n4, rfl⟩)
    have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 9) (.type3 n4) *
        chiralOmega l1 l2 l3 (unwrappedC C 6) (unwrappedC C 7) .type0 :=
      mul_pos (chiralOmega_type3_pos_any h1 h2 h3 _ _ n4) (h0_pos (by decide))
    linarith
  -- Step 4: cosh(X)*cosh(Y) on (3,6)[2(n2)] * (4,6)[3(n4)] > P1(1,3)[0] * P4(4,6)[0]
  set a := l1 * unwrappedC C 3 / (2 * Real.pi) - l1 * unwrappedC C 1 / (2 * Real.pi)
  set b := l1 * unwrappedC C 6 / (2 * Real.pi) - l1 * unwrappedC C 4 / (2 * Real.pi)
  set X := l1 * unwrappedC C 3 / (2 * Real.pi) + l1 * unwrappedC C 6 / (2 * Real.pi) - 2 * (n2 : ℝ) * l1
  set Y := l1 * unwrappedC C 4 / (2 * Real.pi) + l1 * unwrappedC C 6 / (2 * Real.pi) - (2 * (n4 : ℝ) + 1) * l1
  have h16 := unwrappedC_add_five C 1
  have ha : 0 < a := by
    have : a = l1 * (unwrappedC C 3 - unwrappedC C 1) / (2 * Real.pi) := by dsimp [a]; ring
    rw [this]; have := hm (by decide : 1 < 3); positivity
  have hb : 0 < b := by
    have : b = l1 * (unwrappedC C 6 - unwrappedC C 4) / (2 * Real.pi) := by dsimp [b]; ring
    rw [this]; have := hm (by decide : 4 < 6); positivity
  have hab_lt : a + b < l1 := by
    have : l1 - (a + b) = l1 * (unwrappedC C 4 - unwrappedC C 3) / (2 * Real.pi) := by
      dsimp [a, b]; rw [h16]; field_simp [ne_of_gt hpi]; ring
    have := hm (by decide : 3 < 4)
    have hpos : 0 < l1 * (unwrappedC C 4 - unwrappedC C 3) / (2 * Real.pi) := by positivity
    linarith
  have hdiff : X - Y = (a + b) - 2 * ((n2 - n4 : ℤ) : ℝ) * l1 := by
    dsimp [X, Y, a, b]; rw [h16]; simp only [Int.cast_sub]; field_simp [ne_of_gt hpi]; ring
  have hcc := sinh_mul_sinh_lt_cosh_mul_cosh h1 (add_pos ha hb) hab_lt (n2 - n4) (Or.inl hdiff)
  have hc1 := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 3) (ub := unwrappedC C 6) h1 h2 h3 n2
  have hc2 := cosh_lt_chiralOmega_type3 (ua := unwrappedC C 4) (ub := unwrappedC C 6) h1 h2 h3 n4
  have hs4 : chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type2 n2) *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (.type3 n4) :=
    le_of_lt (lt_trans hcc (mul_lt_mul'' hc1 hc2 (le_of_lt (Real.cosh_pos X)) (le_of_lt (Real.cosh_pos Y))))
  -- Multiply the 4 inequalities!
  rw [Fin.prod_univ_five]
  have hp0 := h0_pos (by decide : 0 < 2)
  have hp2 := h0_pos (by decide : 2 < 4)
  have hp3 := h0_pos (by decide : 3 < 5)
  have hT0 := h0_pos (by decide : 0 < 3)
  have h26 := chiralOmega_type2_pos_any h1 h2 h3 (unwrappedC C 2) (unwrappedC C 6) n2
  have h46 := chiralOmega_type3_pos_any h1 h2 h3 (unwrappedC C 4) (unwrappedC C 6) n4
  have hT1 := h0_pos (by decide : 1 < 4)
  have hT4 := chiralOmega_type3_pos_any h1 h2 h3 (unwrappedC C 4) (unwrappedC C 7) n4
  calc
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0
      = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
           chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0) := by ring
    _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) *
          (chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type2 n2) *
           chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (.type3 n4)) :=
        mul_le_mul_of_nonneg_left hs4 (by positivity)
    _ = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type2 n2)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (.type3 n4) *
           chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 := by ring
    _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 6) (.type2 n2)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) *
           chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 := by
        refine mul_le_mul_of_nonneg_right ?_ (le_of_lt hp3)
        exact mul_le_mul hs2 hs3 (by positivity) (by positivity)
    _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 *
          (chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 6) (.type2 n2) *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by ring
    _ ≤ chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 *
          (chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by
        refine mul_le_mul_of_nonneg_right ?_ (le_of_lt hT4)
        exact mul_le_mul_of_nonneg_left hs1 (by positivity)
    _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by ring

lemma chiral_special2 {l1 l2 l3 : ℝ} (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (C : ChiralSlice) (n1 n2 n4 : ℤ) :
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) (.type2 n4) *
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0 ≤
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (.type2 n1) *
      chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
      chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 *
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by
  have hm := unwrappedC_strictMono C
  have hpi : 0 < 2 * Real.pi := by positivity
  have h0_pos : ∀ {a b : ℕ}, a < b → 0 < chiralOmega l1 l2 l3 (unwrappedC C a) (unwrappedC C b) .type0 := by
    intro a b hab
    dsimp [chiralOmega]; apply Real.sinh_pos_iff.mpr
    have : l1 * unwrappedC C b / (2 * Real.pi) - l1 * unwrappedC C a / (2 * Real.pi) =
        l1 * (unwrappedC C b - unwrappedC C a) / (2 * Real.pi) := by ring
    rw [this]; have := hm hab; positivity
  -- Step 1: Complement T4(4,7)[3(n4)] = P2(2,4)[2(n4)]
  have hcomp : chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) (.type2 n4) =
      chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by
    simpa [compCand] using chiralOmega_compCand l1 l2 l3 C 4 (.type3 n4)
  -- Step 2: Plücker T0(0,3)[0] * T2(2,5)[2(n2)] > P0(0,2)[0] * (3,5)[2(n2)]
  have hs2 : chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2) ≤
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) :=
    chiral_pair_red_0 h1 h2 h3 C .type0 (.type2 n2)
  -- Step 3: Plücker T1(1,4)[2(n1)] * T3(3,6)[0] > (1,3)[2(n1)] * P4(4,6)[0]
  have hs3 : chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) (.type2 n1) *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (.type2 n1) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 := by
    have hp := chiral_plucker_0_right
      (a := unwrappedC C 1) (b := unwrappedC C 3) (c := unwrappedC C 4) (d := unwrappedC C 6)
      h1 h2 h3 (.type2 n1) (Or.inl ⟨n1, rfl⟩)
    have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 6) (.type2 n1) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 4) .type0 :=
      mul_pos (chiralOmega_type2_pos_any h1 h2 h3 _ _ n1) (h0_pos (by decide))
    linarith
  -- Step 4: cosh(X)*cosh(Y) on (1,3)[2(n1)] * (3,5)[2(n2)] > P1(1,3)[0] * P3(3,5)[0]
  set a := l1 * unwrappedC C 3 / (2 * Real.pi) - l1 * unwrappedC C 1 / (2 * Real.pi)
  set b := l1 * unwrappedC C 5 / (2 * Real.pi) - l1 * unwrappedC C 3 / (2 * Real.pi)
  set X := l1 * unwrappedC C 1 / (2 * Real.pi) + l1 * unwrappedC C 3 / (2 * Real.pi) - 2 * (n1 : ℝ) * l1
  set Y := l1 * unwrappedC C 3 / (2 * Real.pi) + l1 * unwrappedC C 5 / (2 * Real.pi) - 2 * (n2 : ℝ) * l1
  have h05 := unwrappedC_add_five C 0
  have ha : 0 < a := by
    have : a = l1 * (unwrappedC C 3 - unwrappedC C 1) / (2 * Real.pi) := by dsimp [a]; ring
    rw [this]; have := hm (by decide : 1 < 3); positivity
  have hb : 0 < b := by
    have : b = l1 * (unwrappedC C 5 - unwrappedC C 3) / (2 * Real.pi) := by dsimp [b]; ring
    rw [this]; have := hm (by decide : 3 < 5); positivity
  have hab_lt : a + b < l1 := by
    have : l1 - (a + b) = l1 * (unwrappedC C 1 - unwrappedC C 0) / (2 * Real.pi) := by
      dsimp [a, b]; rw [h05]; field_simp [ne_of_gt hpi]; ring
    have := hm (by decide : 0 < 1)
    have hpos : 0 < l1 * (unwrappedC C 1 - unwrappedC C 0) / (2 * Real.pi) := by positivity
    linarith
  have hdiff : Y - X = (a + b) - 2 * ((n2 - n1 : ℤ) : ℝ) * l1 := by
    dsimp [X, Y, a, b]; simp only [Int.cast_sub]; ring
  have hcc := sinh_mul_sinh_lt_cosh_mul_cosh h1 (add_pos ha hb) hab_lt (n2 - n1) (Or.inr hdiff)
  have hc1 := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 1) (ub := unwrappedC C 3) h1 h2 h3 n1
  have hc2 := cosh_lt_chiralOmega_type2 (ua := unwrappedC C 3) (ub := unwrappedC C 5) h1 h2 h3 n2
  have hs4 : chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 ≤
      chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) (.type2 n1) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2) :=
    le_of_lt (lt_trans hcc (mul_lt_mul'' hc1 hc2 (le_of_lt (Real.cosh_pos X)) (le_of_lt (Real.cosh_pos Y))))
  rw [hcomp]
  have hp0 := h0_pos (by decide : 0 < 2)
  have hp4 := h0_pos (by decide : 4 < 6)
  have hT4 := chiralOmega_type3_pos_any h1 h2 h3 (unwrappedC C 4) (unwrappedC C 7) n4
  have h35 := chiralOmega_type2_pos_any h1 h2 h3 (unwrappedC C 3) (unwrappedC C 5) n2
  have h13 := chiralOmega_type2_pos_any h1 h2 h3 (unwrappedC C 1) (unwrappedC C 3) n1
  calc
    chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0
      = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) := by ring
    _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) (.type2 n1) *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2)) :=
        mul_le_mul_of_nonneg_left hs4 (by positivity)
    _ = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) (.type2 n2)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) (.type2 n1) *
           chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by ring
    _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (.type2 n1) *
           chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by
        have hT0 := h0_pos (by decide : 0 < 3)
        have hT2 := chiralOmega_type2_pos_any h1 h2 h3 (unwrappedC C 2) (unwrappedC C 5) n2
        refine mul_le_mul_of_nonneg_right ?_ (le_of_lt hT4)
        exact mul_le_mul hs2 hs3 (by positivity) (by positivity)
    _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (.type2 n1) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) .type0 *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (.type3 n4) := by ring

/-! #### Lemma 4.3: Universal Cyclic Merge on `{0, 2}⁵` (and `{0, 3}⁵` by duality) -/

lemma qMat_g1_zpow (l1 : ℝ) (k : ℤ) :
    qMat ((wormholeGen1 l1 ^ k).1) = !![Real.exp ((k : ℝ) * l1), 0; 0, Real.exp (-(k : ℝ) * l1)] := by
  induction k using Int.induction_on with
  | zero =>
    rw [zpow_zero, Matrix.SpecialLinearGroup.coe_one, qMat_one]
    ext i j; match i, j with
    | 0, 0 => simp
    | 0, 1 => simp
    | 1, 0 => simp
    | 1, 1 => simp
  | succ n ih =>
    rw [zpow_add_one, Matrix.SpecialLinearGroup.coe_mul, qMat_mul, ih, qMat_g1]
    ext i j; match i, j with
    | 0, 0 =>
      simp only [Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, add_zero,
        ← Real.exp_add, Int.cast_add, Int.cast_one]
      congr 1; ring
    | 0, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]
    | 1, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]
    | 1, 1 =>
      simp only [Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, zero_add,
        ← Real.exp_add, Int.cast_add, Int.cast_one]
      congr 1; ring
  | pred n ih =>
    rw [zpow_sub_one, Matrix.SpecialLinearGroup.coe_mul, qMat_mul, ih, qMat_g1_inv]
    ext i j; match i, j with
    | 0, 0 =>
      simp only [Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, add_zero,
        ← Real.exp_add, Int.cast_sub, Int.cast_neg, Int.cast_one]
      congr 1; ring
    | 0, 1 => simp [Matrix.mul_apply, Fin.sum_univ_two]
    | 1, 0 => simp [Matrix.mul_apply, Fin.sum_univ_two]
    | 1, 1 =>
      simp only [Matrix.mul_apply, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, zero_mul, zero_add,
        ← Real.exp_add, Int.cast_sub, Int.cast_neg, Int.cast_one]
      congr 1; ring

/-- Type-2 + Type-2 chiral Plücker merge: for `a1 < a2`, `b1 < b2`, and `n2 ≤ n1`,
`Ω₂(n2; a1, b2) * Ω₂(n1; a2, b1) ≤ Ω₂(n1; a1, b1) * Ω₂(n2; a2, b2)`. -/
lemma chiral_plucker_22 {l1 l2 l3 a1 a2 b1 b2 : ℝ}
    (h1 : 0 < l1) (h2 : 0 < l2) (h3 : 0 < l3)
    (ha : a1 < a2) (hb : b1 < b2) {n1 n2 : ℤ} (hn : n2 ≤ n1) :
    chiralOmega l1 l2 l3 a1 b2 (.type2 n2) * chiralOmega l1 l2 l3 a2 b1 (.type2 n1) ≤
      chiralOmega l1 l2 l3 a1 b1 (.type2 n1) * chiralOmega l1 l2 l3 a2 b2 (.type2 n2) := by
  set v1 := Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord (.type2 n1))).1 (boundaryVec l1 b1)
  set v2 := Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord (.type2 n2))).1 (boundaryVec l1 b2)
  have hp := plucker_identity (boundaryVec l1 a1) (boundaryVec l1 a2) v1 v2
  have h11 := chiralPair_type2_neg h1 h2 h3 a1 b1 n1
  have h22 := chiralPair_type2_neg h1 h2 h3 a2 b2 n2
  have h12 := chiralPair_type2_neg h1 h2 h3 a1 b2 n2
  have h21 := chiralPair_type2_neg h1 h2 h3 a2 b1 n1
  have ha12 : 0 < symplecticPair (boundaryVec l1 a1) (boundaryVec l1 a2) := by
    have h := chiralPair_one h1 l2 l3 a1 a2
    unfold chiralPair at h
    rw [map_one, Matrix.SpecialLinearGroup.coe_one, Matrix.one_mulVec] at h
    rw [h]
    have hsh : 0 < Real.sinh (l1 * (a2 - a1) / (2 * Real.pi)) := by
      apply Real.sinh_pos_iff.mpr
      have : 0 < a2 - a1 := by linarith
      positivity
    positivity
  -- Show `0 < symplecticPair v1 v2` in the Q-basis!
  have hv12 : 0 < symplecticPair v1 v2 := by
    have h2eq := symplecticPair_qVec v1 v2
    suffices hq : 0 < symplecticPair (qVec v1) (qVec v2) by linarith
    have hvec : ∀ (b : ℝ) (n : ℤ),
        let θ := l1 * b / (2 * Real.pi) - (n : ℝ) * l1
        let s0 := Real.sqrt (2 * Real.pi / l1)
        let p := s0 * Real.exp ((n : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ + qB l1 l2 l3 * Real.exp (-θ))
        let q := s0 * Real.exp (-(n : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ + qA l1 l2 l3 * Real.exp (-θ))
        qVec (Matrix.mulVec (chiralRho l1 l2 l3 (simpleWord (.type2 n))).1 (boundaryVec l1 b)) =
          ![-p, q] := by
      intro b n
      simp only [simpleWord, map_mul, map_inv, map_zpow, chiralRho_g1, chiralRho_g2,
        Matrix.SpecialLinearGroup.coe_mul, ← Matrix.mulVec_mulVec, ← boundaryVec_add_zpow_two_pi]
      rw [qVec_mulVec, qVec_mulVec, qMat_g1_zpow, qMat_g2_inv h1 h2 h3]
      have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
      have hθ : l1 * (b + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi) =
          l1 * b / (2 * Real.pi) - (n : ℝ) * l1 := by
        simp only [Int.cast_neg]; field_simp [hpi]; ring
      set θ := l1 * b / (2 * Real.pi) - (n : ℝ) * l1
      set s0 := Real.sqrt (2 * Real.pi / l1)
      have hqb0 : qVec (boundaryVec l1 (b + ((-n : ℤ) : ℝ) * (2 * Real.pi))) 0 = s0 * Real.exp θ := by
        change s0 * Real.cosh (l1 * (b + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) +
          s0 * Real.sinh (l1 * (b + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) = s0 * Real.exp θ
        rw [hθ, Real.cosh_eq, Real.sinh_eq]; ring
      have hqb1 : qVec (boundaryVec l1 (b + ((-n : ℤ) : ℝ) * (2 * Real.pi))) 1 = s0 * Real.exp (-θ) := by
        change s0 * Real.cosh (l1 * (b + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) -
          s0 * Real.sinh (l1 * (b + ((-n : ℤ) : ℝ) * (2 * Real.pi)) / (2 * Real.pi)) = s0 * Real.exp (-θ)
        rw [hθ, Real.cosh_eq, Real.sinh_eq]; ring
      ext i
      match i with
      | 0 =>
        simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
          Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, hqb0, hqb1,
          zero_mul, add_zero]
        ring
      | 1 =>
        simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_two, Matrix.of_apply, Matrix.cons_val',
          Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, hqb0, hqb1,
          zero_mul, zero_add]
        ring
    set θ1 := l1 * b1 / (2 * Real.pi) - (n1 : ℝ) * l1
    set θ2 := l1 * b2 / (2 * Real.pi) - (n2 : ℝ) * l1
    set s0 := Real.sqrt (2 * Real.pi / l1)
    have hs0 : 0 < s0 := Real.sqrt_pos.mpr (by positivity)
    have hA := qA_pos (l2 := l2) (l3 := l3) h1
    have hD := qD_pos (l2 := l2) (l3 := l3) h1
    have hB := qB_pos h1 h2 h3
    set p1 := s0 * Real.exp ((n1 : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1))
    set q1 := s0 * Real.exp (-(n1 : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1))
    set p2 := s0 * Real.exp ((n2 : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2))
    set q2 := s0 * Real.exp (-(n2 : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2))
    have hp1 : 0 < p1 := by positivity
    have hp2 : 0 < p2 := by positivity
    rw [show qVec v1 = ![-p1, q1] from hvec b1 n1, show qVec v2 = ![-p2, q2] from hvec b2 n2]
    simp only [symplecticPair, Matrix.cons_val_zero, Matrix.cons_val_one]
    have hsimp : q1 * -p2 - -p1 * q2 = p1 * q2 - q1 * p2 := by ring
    rw [hsimp, sub_pos]
    suffices hrat : q1 / p1 < q2 / p2 by
      rw [div_lt_div_iff₀ hp1 hp2] at hrat; linarith
    have hrat_eq : ∀ (θ : ℝ) (n : ℤ),
        (s0 * Real.exp (-(n : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ + qA l1 l2 l3 * Real.exp (-θ))) /
        (s0 * Real.exp ((n : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ + qB l1 l2 l3 * Real.exp (-θ))) =
        Real.exp (-2 * (n : ℝ) * l1) *
          ((qB l1 l2 l3 * Real.exp θ + qA l1 l2 l3 * Real.exp (-θ)) /
           (qD l1 l2 l3 * Real.exp θ + qB l1 l2 l3 * Real.exp (-θ))) := by
      intro θ n
      have hne1 : s0 ≠ 0 := ne_of_gt hs0
      have hne2 : Real.exp ((n : ℝ) * l1) ≠ 0 := ne_of_gt (Real.exp_pos _)
      have hne3 : qD l1 l2 l3 * Real.exp θ + qB l1 l2 l3 * Real.exp (-θ) ≠ 0 := by positivity
      have hexp : Real.exp (-(n : ℝ) * l1) / Real.exp ((n : ℝ) * l1) = Real.exp (-2 * (n : ℝ) * l1) := by
        rw [← Real.exp_sub]; congr 1; ring
      rw [← hexp]; field_simp [hne1, hne2, hne3]
    change (s0 * Real.exp (-(n1 : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1))) /
        (s0 * Real.exp ((n1 : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1))) <
      (s0 * Real.exp (-(n2 : ℝ) * l1) * (qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2))) /
        (s0 * Real.exp ((n2 : ℝ) * l1) * (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2)))
    rw [hrat_eq θ1 n1, hrat_eq θ2 n2]
    by_cases heq : n1 = n2
    · subst heq
      apply mul_lt_mul_of_pos_left _ (Real.exp_pos _)
      rw [div_lt_div_iff₀ (by positivity) (by positivity)]
      have hdet := qB_sq_sub_qA_qD h1 h2 h3
      have hθlt : θ1 < θ2 := by
        dsimp [θ1, θ2]
        have : l1 * b2 / (2 * Real.pi) - l1 * b1 / (2 * Real.pi) =
            l1 * (b2 - b1) / (2 * Real.pi) := by ring
        have hpos : 0 < l1 * (b2 - b1) / (2 * Real.pi) := by
          have : 0 < b2 - b1 := by linarith
          positivity
        linarith
      have hlt_exp : Real.exp (θ1 - θ2) < Real.exp (θ2 - θ1) := Real.exp_lt_exp.mpr (by linarith)
      have he12 : Real.exp θ1 * Real.exp (-θ2) = Real.exp (θ1 - θ2) := by
        rw [← Real.exp_add, sub_eq_add_neg]
      have he21 : Real.exp θ2 * Real.exp (-θ1) = Real.exp (θ2 - θ1) := by
        rw [← Real.exp_add, sub_eq_add_neg]
      have hid :
          (qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2)) *
              (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1)) -
          (qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1)) *
              (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2)) =
          (qB l1 l2 l3 ^ 2 - qA l1 l2 l3 * qD l1 l2 l3) *
            (Real.exp θ2 * Real.exp (-θ1) - Real.exp θ1 * Real.exp (-θ2)) := by ring
      rw [hdet, one_mul, he21, he12] at hid
      linarith
    · have hgt : n2 + 1 ≤ n1 := by omega
      have hgtR : (n2 : ℝ) + 1 ≤ (n1 : ℝ) := by exact_mod_cast hgt
      have hdet := qB_sq_sub_qA_qD h1 h2 h3
      have hhi1 : (qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1)) /
          (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1)) < (qXrep l1 l2 l3)⁻¹ := by
        have h1' : (qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1)) /
            (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1)) < qB l1 l2 l3 / qD l1 l2 l3 := by
          rw [div_lt_div_iff₀ (by positivity) hD]
          have : 0 < Real.exp (-θ1) := Real.exp_pos _
          nlinarith
        exact lt_trans h1' (qB_div_qD_lt_qXrep_inv h1 h2 h3)
      have hlo2 : qS2m l1 l2 l3 < (qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2)) /
          (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2)) := by
        have h1' : qA l1 l2 l3 / qB l1 l2 l3 <
            (qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2)) /
            (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2)) := by
          rw [div_lt_div_iff₀ hB (by positivity)]
          have : 0 < Real.exp θ2 := Real.exp_pos _
          nlinarith
        exact lt_trans (qS2m_lt_qA_div_qB h1 h2 h3) h1'
      have hexp_le : Real.exp (-2 * (n1 : ℝ) * l1) ≤ Real.exp (-2 * (n2 : ℝ) * l1) * Real.exp (-2 * l1) := by
        rw [← Real.exp_add]
        apply Real.exp_le_exp.mpr; nlinarith
      have hxr_pos := qXrep_pos h1 h2 h3
      have hxatt_eq : Real.exp (-2 * l1) * (qXrep l1 l2 l3)⁻¹ = qXatt l1 l2 l3 := by
        rw [← qXatt_mul_qXrep h1 h2 h3, mul_assoc, mul_inv_cancel₀ (ne_of_gt hxr_pos), mul_one]
      have hxatt_lt_s2m : qXatt l1 l2 l3 < qS2m l1 l2 l3 :=
        lt_trans (qXatt_lt_qXrep h1 h2 h3)
          (lt_trans (qXrep_lt_qD_div_qB h1 h2 h3)
            (lt_trans (qD_div_qB_lt_qB_div_qA h1 h2 h3)
              (lt_trans (qB_div_qA_lt_qS2p h1 h2 h3)
                (lt_trans (qS2p_lt_one h1 h2 h3) (one_lt_qS2m h1 h2 h3)))))
      calc
        Real.exp (-2 * (n1 : ℝ) * l1) *
            ((qB l1 l2 l3 * Real.exp θ1 + qA l1 l2 l3 * Real.exp (-θ1)) /
             (qD l1 l2 l3 * Real.exp θ1 + qB l1 l2 l3 * Real.exp (-θ1)))
          < Real.exp (-2 * (n1 : ℝ) * l1) * (qXrep l1 l2 l3)⁻¹ :=
            mul_lt_mul_of_pos_left hhi1 (Real.exp_pos _)
        _ ≤ (Real.exp (-2 * (n2 : ℝ) * l1) * Real.exp (-2 * l1)) * (qXrep l1 l2 l3)⁻¹ :=
            mul_le_mul_of_nonneg_right hexp_le (le_of_lt (inv_pos.mpr hxr_pos))
        _ = Real.exp (-2 * (n2 : ℝ) * l1) * qXatt l1 l2 l3 := by rw [mul_assoc, hxatt_eq]
        _ < Real.exp (-2 * (n2 : ℝ) * l1) * qS2m l1 l2 l3 :=
            mul_lt_mul_of_pos_left hxatt_lt_s2m (Real.exp_pos _)
        _ < Real.exp (-2 * (n2 : ℝ) * l1) *
            ((qB l1 l2 l3 * Real.exp θ2 + qA l1 l2 l3 * Real.exp (-θ2)) /
             (qD l1 l2 l3 * Real.exp θ2 + qB l1 l2 l3 * Real.exp (-θ2))) :=
            mul_lt_mul_of_pos_left hlo2 (Real.exp_pos _)
  have hterm : 0 < symplecticPair (boundaryVec l1 a1) (boundaryVec l1 a2) * symplecticPair v1 v2 :=
    mul_pos ha12 hv12
  have h11' : symplecticPair (boundaryVec l1 a1) v1 =
      -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 a1 b1 (.type2 n1)) := h11
  have h22' : symplecticPair (boundaryVec l1 a2) v2 =
      -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 a2 b2 (.type2 n2)) := h22
  have h12' : symplecticPair (boundaryVec l1 a1) v2 =
      -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 a1 b2 (.type2 n2)) := h12
  have h21' : symplecticPair (boundaryVec l1 a2) v1 =
      -((2 * Real.pi / l1) * chiralOmega l1 l2 l3 a2 b1 (.type2 n1)) := h21
  rw [h11', h22', h12', h21'] at hp
  have hfac : 0 < (2 * Real.pi / l1) ^ 2 := by positivity
  nlinarith

/-- Cyclic ring arc for Lemma 4.3 (`none` = Type 0, `some n` = Type 2(n)). -/
structure RingArc where
  a : ℕ
  b : ℕ
  t : Option ℤ

def arcToCand : Option ℤ → SimpleCand
  | none => .type0
  | some n => .type2 n

def shiftArc1 (r : RingArc) : RingArc :=
  ⟨r.a + 5, r.b + 5, r.t.map (· + 1)⟩

def shiftOpt (k : ℤ) : Option ℤ → Option ℤ
  | none => none
  | some n => some (n + k)

def RingValid (L : List RingArc) : Prop :=
  ∃ hne : L ≠ [],
    (∀ r ∈ L, r.a < r.b) ∧
    List.IsChain (fun r1 r2 => r1.a < r2.a ∧ r1.b = r2.a + 2 ∧ r1.b < r2.b) L ∧
    ((L.getLast hne).a < (L.head hne).a + 5 ∧
     (L.getLast hne).b = (L.head hne).a + 7 ∧
     (L.getLast hne).b < (L.head hne).b + 5)

def rotateRing : List RingArc → List RingArc
  | [] => []
  | r :: rest => rest ++ [shiftArc1 r]

lemma rotateRing_length (L : List RingArc) : (rotateRing L).length = L.length := by
  cases L with
  | nil => rfl
  | cons r rest => simp [rotateRing]

lemma rotateRing_valid {L : List RingArc} (h : RingValid L) : RingValid (rotateRing L) := by
  rcases h with ⟨hne, hab, hch, hwrap⟩
  cases L with
  | nil => exact absurd rfl hne
  | cons r0 rest =>
    cases rest with
    | nil =>
      refine ⟨by simp [rotateRing], ?_, List.IsChain.singleton _, ?_⟩
      · intro r hr; simp only [rotateRing, List.nil_append, List.mem_singleton] at hr
        subst hr; dsimp [shiftArc1]; have := hab r0 (by simp); omega
      · simp only [rotateRing, List.nil_append, List.getLast_singleton, List.head_cons, shiftArc1]
        simp only [List.getLast_singleton, List.head_cons] at hwrap
        omega
    | cons r1 rest' =>
      have hne' : (r1 :: rest') ++ [shiftArc1 r0] ≠ [] := by simp
      have hlast_old : (r0 :: r1 :: rest').getLast hne = (r1 :: rest').getLast (by simp) :=
        List.getLast_cons (by simp)
      rw [hlast_old, List.head_cons] at hwrap
      rw [List.isChain_cons_cons] at hch
      refine ⟨hne', ?_, ?_, ?_⟩
      · intro r hr
        simp only [rotateRing, List.mem_append, List.mem_singleton] at hr
        rcases hr with hr | rfl
        · exact hab r (List.mem_cons_of_mem r0 hr)
        · dsimp [shiftArc1]; have := hab r0 (by simp); omega
      · -- IsChain on (r1 :: rest') ++ [shiftArc1 r0]
        have hch_app : ∀ (M : List RingArc) (hM : M ≠ []) (x : RingArc),
            List.IsChain (fun r1 r2 => r1.a < r2.a ∧ r1.b = r2.a + 2 ∧ r1.b < r2.b) M →
            ((M.getLast hM).a < x.a ∧ (M.getLast hM).b = x.a + 2 ∧ (M.getLast hM).b < x.b) →
            List.IsChain (fun r1 r2 => r1.a < r2.a ∧ r1.b = r2.a + 2 ∧ r1.b < r2.b) (M ++ [x]) := by
          intro M hM x hMch hlink
          induction M with
          | nil => exact absurd rfl hM
          | cons u t iht =>
            cases t with
            | nil =>
              simp only [List.getLast_singleton] at hlink
              exact List.IsChain.cons_cons hlink (List.IsChain.singleton _)
            | cons v t' =>
              rw [List.isChain_cons_cons] at hMch
              rw [List.getLast_cons (by simp)] at hlink
              exact List.IsChain.cons_cons hMch.1 (iht (by simp) hMch.2 hlink)
        apply hch_app (r1 :: rest') (by simp) (shiftArc1 r0) hch.2
        dsimp [shiftArc1]; omega
      · dsimp only [rotateRing]
        have hlast_new : ((r1 :: rest') ++ [shiftArc1 r0]).getLast hne' = shiftArc1 r0 := by
          simp
        have hhead_new : ((r1 :: rest') ++ [shiftArc1 r0]).head hne' = r1 := rfl
        rw [hlast_new, hhead_new]
        dsimp [shiftArc1]; omega

lemma rotateRing_prod {l1 l2 l3 : ℝ} (C : ChiralSlice) (L : List RingArc) :
    ((rotateRing L).map fun r =>
        chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod =
      (L.map fun r =>
        chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod := by
  cases L with
  | nil => rfl
  | cons r rest =>
    simp only [rotateRing, List.map_append, List.map_cons, List.map_nil, List.prod_append,
      List.prod_cons, List.prod_nil, mul_one]
    rw [mul_comm]
    congr 1
    dsimp [shiftArc1]
    rw [unwrappedC_add_five, unwrappedC_add_five]
    have hsh : arcToCand (r.t.map (· + 1)) = shiftCand 1 (arcToCand r.t) := by
      cases r.t <;> rfl
    rw [hsh]
    simpa using chiralOmega_shift l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) 1 (arcToCand r.t)

lemma rotateRing_closedSum (W : ThreeBoundaryWormhole) (L : List RingArc) :
    ((rotateRing L).map fun r => simpleClosedCost W (arcToCand r.t)).sum =
      (L.map fun r => simpleClosedCost W (arcToCand r.t)).sum := by
  cases L with
  | nil => rfl
  | cons r rest =>
    simp only [rotateRing, List.map_append, List.map_cons, List.map_nil, List.sum_append,
      List.sum_cons, List.sum_nil, add_zero]
    rw [add_comm]
    congr 1
    dsimp [shiftArc1]
    cases r.t <;> rfl

lemma rotateRing_residues_perm (L : List RingArc) :
    ((rotateRing L).map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5)).Perm
      (L.map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5)) := by
  cases L with
  | nil => exact List.Perm.refl _
  | cons r rest =>
    simp only [rotateRing, List.map_append, List.map_cons, List.map_nil]
    have heq : (⟨(shiftArc1 r).a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5) =
        ⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ := by
      ext; dsimp [shiftArc1]; omega
    rw [heq]
    exact List.perm_append_singleton _ _

/-- Pigeonhole on a cyclic list of length ≥ 2: either some element is `none`, or after `k` rotations
the first two elements are `some n0`, `some n1` with `n1 ≤ n0`. -/
lemma ring_exists_rot_mergeable (L : List RingArc) (hlen : 2 ≤ L.length) :
    ∃ k : ℕ, ∃ r0 r1 rest,
      (rotateRing^[k] L = r0 :: r1 :: rest) ∧
      (r0.t = none ∨ ∃ n0 n1 : ℤ, r0.t = some n0 ∧ r1.t = some n1 ∧ n1 ≤ n0) := by
  -- Helper: rotating `k` times shifts element at index `k` to head!
  by_cases hnone : ∃ r ∈ L, r.t = none
  · have hfind : ∀ (idx : ℕ) (M : List RingArc) (hMlen : 2 ≤ M.length) (hlt : idx < M.length),
        (M[idx]'hlt).t = none →
        ∃ k : ℕ, ∃ r0 r1 rest, (rotateRing^[k] M = r0 :: r1 :: rest) ∧ r0.t = none := by
      intro idx
      induction idx with
      | zero =>
        intro M hMlen hlt hidx_none
        cases M with
        | nil => simp at hMlen
        | cons r0 t =>
          cases t with
          | nil => simp at hMlen
          | cons r1 rest =>
            exact ⟨0, r0, r1, rest, rfl, hidx_none⟩
      | succ j ih =>
        intro M hMlen hlt hidx_none
        cases M with
        | nil => simp at hMlen
        | cons a t =>
          have hrot_len : 2 ≤ (rotateRing (a :: t)).length := by
            rw [rotateRing_length]; exact hMlen
          have hj_lt : j < (rotateRing (a :: t)).length := by
            rw [rotateRing_length]; simp at hlt; omega
          have hj_none : ((rotateRing (a :: t))[j]'hj_lt).t = none := by
            simp only [rotateRing]
            have hlt_t : j < t.length := by simp at hlt; omega
            rw [List.getElem_append_left hlt_t]
            exact hidx_none
          obtain ⟨k, r0, r1, rest, heq, hr0⟩ := ih (rotateRing (a :: t)) hrot_len hj_lt hj_none
          refine ⟨k + 1, r0, r1, rest, ?_, hr0⟩
          rw [Function.iterate_succ_apply]; exact heq
    rcases hnone with ⟨r, hr, hrt⟩
    obtain ⟨idx, hlt, rfl⟩ := List.mem_iff_getElem.mp hr
    obtain ⟨k, r0, r1, rest, heq, hr0⟩ := hfind idx L hlen hlt hrt
    exact ⟨k, r0, r1, rest, heq, Or.inl hr0⟩
  · -- All elements are `some n`; suppose for contradiction no rotation k < L.length has n1 ≤ n0!
    push Not at hnone
    by_contra hno
    push Not at hno
    have hsome : ∀ (k : ℕ) (r : RingArc), r ∈ rotateRing^[k] L → ∃ n, r.t = some n := by
      intro k
      induction k with
      | zero =>
        intro r hr
        cases ht : r.t with
        | none => exact absurd ht (hnone r hr)
        | some n => exact ⟨n, rfl⟩
      | succ k ih =>
        intro r hr
        rw [Function.iterate_succ_apply'] at hr
        cases hL : rotateRing^[k] L with
        | nil => rw [hL] at hr; simp [rotateRing] at hr
        | cons a t =>
          rw [hL] at hr
          simp only [rotateRing, List.mem_append, List.mem_singleton] at hr
          rcases hr with hr | rfl
          · exact ih r (by rw [hL]; exact List.mem_cons_of_mem a hr)
          · obtain ⟨n, hn⟩ := ih a (by rw [hL]; simp)
            exact ⟨n + 1, by simp [shiftArc1, hn]⟩
    -- At every k, head and second element satisfy n0 < n1
    have hrot_len : ∀ k : ℕ, (rotateRing^[k] L).length = L.length := by
      intro k; induction k with
      | zero => rfl
      | succ k ih => rw [Function.iterate_succ_apply', rotateRing_length, ih]
    -- Define val k = integer of head of rotateRing^[k] L
    have hhead_ex : ∀ k : ℕ, ∃ r0 r1 rest, rotateRing^[k] L = r0 :: r1 :: rest := by
      intro k
      have hl : 2 ≤ (rotateRing^[k] L).length := by rw [hrot_len]; exact hlen
      cases h : rotateRing^[k] L with
      | nil => simp [h] at hl
      | cons r0 t =>
        cases t with
        | nil => simp [h] at hl
        | cons r1 rest => exact ⟨r0, r1, rest, rfl⟩
    let val (k : ℕ) : ℤ :=
      match (rotateRing^[k] L).head? with
      | some r => r.t.getD 0
      | none => 0
    have hstep : ∀ k : ℕ, val k < val (k + 1) := by
      intro k
      obtain ⟨r0, r1, rest, heq⟩ := hhead_ex k
      have heq1 : rotateRing^[k + 1] L = r1 :: (rest ++ [shiftArc1 r0]) := by
        rw [Function.iterate_succ_apply', heq]; rfl
      obtain ⟨n0, hn0⟩ := hsome k r0 (by rw [heq]; simp)
      obtain ⟨n1, hn1⟩ := hsome k r1 (by rw [heq]; simp)
      have hnot := (hno k r0 r1 rest heq).2 n0 n1 hn0 hn1
      have hv0 : val k = n0 := by simp [val, heq, hn0]
      have hv1 : val (k + 1) = n1 := by simp [val, heq1, hn1]
      omega
    have hgrow : ∀ k : ℕ, val 0 + (k : ℤ) ≤ val k := by
      intro k
      induction k with
      | zero => simp
      | succ k ih =>
        have hs := hstep k
        push_cast; omega
    -- Compute rotateRing^[L.length] L = L.map shiftArc1!
    have hfull : ∀ (A B : List RingArc),
        rotateRing^[A.length] (A ++ B) = B ++ A.map shiftArc1 := by
      intro A
      induction A with
      | nil => intro B; simp
      | cons a A' ih =>
        intro B
        simp only [List.length_cons, Function.iterate_succ_apply, List.cons_append, rotateRing]
        rw [show (A' ++ B) ++ [shiftArc1 a] = A' ++ (B ++ [shiftArc1 a]) by simp [List.append_assoc],
          ih (B ++ [shiftArc1 a])]
        simp [List.append_assoc]
    have hcycle : rotateRing^[L.length] L = L.map shiftArc1 := by
      simpa using hfull L []
    obtain ⟨r0, r1, rest, heq0⟩ := hhead_ex 0
    obtain ⟨n0, hn0⟩ := hsome 0 r0 (by rw [heq0]; simp)
    have hv0 : val 0 = n0 := by simp [val, heq0, hn0]
    have hvL : val L.length = n0 + 1 := by
      have hL0 : L = r0 :: r1 :: rest := heq0
      dsimp only [val]
      rw [hcycle, hL0]
      simp [shiftArc1, hn0]
    have hbound := hgrow L.length
    omega

/-- Strong induction on ring length `L.length`: merges any valid `{0, 2}` ring down to a single
wrapped pair, emitting one pair candidate per residue in `L` and a single global flag `isType2`. -/
lemma ring_merge_reduction (L : List RingArc) (hval : RingValid L) :
    ∃ (out : List (Fin 5 × SimpleCand)) (isType2 : Bool),
      (out.map Prod.fst).Perm (L.map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5)) ∧
      (∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 → ∀ C : ChiralSlice,
        Real.exp (if isType2 then l3 else l1) *
          (out.map fun p => chiralOmega l1 l2 l3 (unwrappedC C p.1.val) (unwrappedC C (p.1.val + 2)) p.2).prod ≤
          (L.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod) ∧
      (∀ W : ThreeBoundaryWormhole,
        (out.map fun p => simpleClosedCost W p.2).sum + (if isType2 then cuffMin2 W else 0) =
          (L.map fun r => simpleClosedCost W (arcToCand r.t)).sum) := by
  induction hn : L.length using Nat.strong_induction_on generalizing L with
  | _ m ih =>
    by_cases hm1 : m ≤ 1
    · rcases hval with ⟨hne, hab, _, hwrap⟩
      cases L with
      | nil => exact absurd rfl hne
      | cons r rest =>
        cases rest with
        | cons _ _ => simp at hn; omega
        | nil =>
          simp only [List.getLast_singleton, List.head_cons] at hwrap
          have hrb : r.b = r.a + 7 := hwrap.2.1
          set res : Fin 5 := ⟨r.a % 5, Nat.mod_lt _ (by decide)⟩
          have hres_eq : ∀ (l1 l2 l3 : ℝ) (C : ChiralSlice),
              chiralOmega l1 l2 l3 (unwrappedC C res.val) (unwrappedC C (res.val + 2)) .type0 =
                chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C (r.a + 2)) .type0 := by
            intro l1 l2 l3 C
            have h1 : unwrappedC C r.a = unwrappedC C res.val + ((r.a / 5 : ℕ) : ℝ) * (2 * Real.pi) := by
              conv_lhs => rw [show r.a = res.val + 5 * (r.a / 5) by dsimp [res]; omega, unwrappedC_add_mul_five]
            have h2 : unwrappedC C (r.a + 2) =
                unwrappedC C (res.val + 2) + ((r.a / 5 : ℕ) : ℝ) * (2 * Real.pi) := by
              conv_lhs => rw [show r.a + 2 = (res.val + 2) + 5 * (r.a / 5) by dsimp [res]; omega,
                unwrappedC_add_mul_five]
            rw [h1, h2]
            have hsh := chiralOmega_shift l1 l2 l3 (unwrappedC C res.val) (unwrappedC C (res.val + 2))
              ((r.a / 5 : ℕ) : ℤ) .type0
            simp only [Int.cast_natCast, shiftCand] at hsh
            exact hsh.symm
          cases ht : r.t with
          | none =>
            refine ⟨[(res, .type0)], false, by simp [res], ?_, ?_⟩
            · intro l1 l2 l3 h1 h2 h3 C
              simp only [Bool.false_eq_true, ↓reduceIte, List.map_cons, List.map_nil, List.prod_cons,
                List.prod_nil, mul_one, ht, arcToCand, hrb]
              rw [hres_eq l1 l2 l3 C]
              have h7 : unwrappedC C (r.a + 7) = unwrappedC C (r.a + 2) + 2 * Real.pi := by
                rw [show r.a + 7 = (r.a + 2) + 5 by omega, unwrappedC_add_five]
              rw [h7]
              have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
              have harg : l1 * (unwrappedC C (r.a + 2) + 2 * Real.pi) / (2 * Real.pi) -
                  l1 * unwrappedC C r.a / (2 * Real.pi) =
                  (l1 * unwrappedC C (r.a + 2) / (2 * Real.pi) - l1 * unwrappedC C r.a / (2 * Real.pi)) + l1 := by
                field_simp [hpi]; ring
              dsimp [chiralOmega]; rw [harg]
              exact le_of_lt (sinh_add_gt_exp_mul_sinh h1)
            · intro W; simp [ht, arcToCand, simpleClosedCost]
          | some n =>
            refine ⟨[(res, .type0)], true, by simp [res], ?_, ?_⟩
            · intro l1 l2 l3 h1 h2 h3 C
              simp only [↓reduceIte, List.map_cons, List.map_nil, List.prod_cons,
                List.prod_nil, mul_one, ht, arcToCand, hrb]
              rw [hres_eq l1 l2 l3 C]
              have h7 : unwrappedC C (r.a + 7) = unwrappedC C (r.a + 2) + 2 * Real.pi := by
                rw [show r.a + 7 = (r.a + 2) + 5 by omega, unwrappedC_add_five]
              rw [h7]
              have hpi : (2 * Real.pi : ℝ) ≠ 0 := by positivity
              set Δ := l1 * unwrappedC C (r.a + 2) / (2 * Real.pi) - l1 * unwrappedC C r.a / (2 * Real.pi)
              have harg : l1 * (unwrappedC C (r.a + 2) + 2 * Real.pi) / (2 * Real.pi) -
                  l1 * unwrappedC C r.a / (2 * Real.pi) = Δ + (1 : ℕ) * l1 := by
                dsimp [Δ]; field_simp [hpi]; ring
              have hgt := cosh_mul_cosh_div_sinh_gt (lc := l3) (δ := Δ) h1 1 le_rfl
              have hsimp_exp : l3 + (((1 : ℕ) : ℝ) - 1) * l1 = l3 := by simp
              rw [hsimp_exp] at hgt
              dsimp [chiralOmega]
              rw [harg]
              have hs1 : 0 < Real.sinh l1 := Real.sinh_pos_iff.mpr h1
              have hs2 : 0 < Real.sinh l2 := Real.sinh_pos_iff.mpr h2
              have hsa : 0 < Real.sinh (boostAlpha l1 l2 l3) := sinh_boostAlpha_pos h1 h2 h3
              have hdrop1 : 0 ≤ Real.sinh l2 * Real.sinh (boostAlpha l1 l2 l3) *
                  Real.cosh (l1 * unwrappedC C r.a / (2 * Real.pi) +
                    l1 * (unwrappedC C (r.a + 2) + 2 * Real.pi) / (2 * Real.pi) - 2 * (n : ℝ) * l1) := by
                positivity
              have hdrop2 : 0 ≤ Real.cosh l2 * Real.cosh (l1 - (Δ + (1 : ℕ) * l1)) / Real.sinh l1 := by
                positivity
              rw [add_div]
              linarith
            · intro W; simp [ht, arcToCand, simpleClosedCost]
    · -- m ≥ 2: rotate until head is mergeable, merge first two, apply IH!
      have hlen2 : 2 ≤ L.length := by omega
      obtain ⟨k, r0, r1, rest, hrot_eq, hmerge⟩ := ring_exists_rot_mergeable L hlen2
      -- Rotating k times preserves RingValid, prod, closedSum, residues Perm, and length
      have hrot_props : ∀ j : ℕ,
          RingValid (rotateRing^[j] L) ∧
          (rotateRing^[j] L).length = L.length ∧
          (∀ {l1 l2 l3 : ℝ} (C : ChiralSlice),
            ((rotateRing^[j] L).map fun r =>
              chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod =
            (L.map fun r =>
              chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod) ∧
          (∀ W : ThreeBoundaryWormhole,
            ((rotateRing^[j] L).map fun r => simpleClosedCost W (arcToCand r.t)).sum =
            (L.map fun r => simpleClosedCost W (arcToCand r.t)).sum) ∧
          (((rotateRing^[j] L).map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5)).Perm
            (L.map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5))) := by
        intro j
        induction j with
        | zero => exact ⟨hval, rfl, fun _ => rfl, fun _ => rfl, List.Perm.refl _⟩
        | succ j ihj =>
          rcases ihj with ⟨hv, hl, hp, hs, hpm⟩
          rw [Function.iterate_succ_apply']
          exact ⟨rotateRing_valid hv, by rw [rotateRing_length, hl],
            fun C => by rw [rotateRing_prod, hp],
            fun W => by rw [rotateRing_closedSum, hs],
            (rotateRing_residues_perm _).trans hpm⟩
      obtain ⟨hval_k, hlen_k, hprod_k, hsum_k, hperm_k⟩ := hrot_props k
      rw [hrot_eq] at hval_k hlen_k hprod_k hsum_k hperm_k
      -- Extract invariants on r0 :: r1 :: rest
      rcases hval_k with ⟨hne_k, hab_k, hch_k, hwrap_k⟩
      rw [List.isChain_cons_cons] at hch_k
      have h01 := hch_k.1
      set rNew : RingArc := ⟨r0.a, r1.b, r1.t⟩
      set L' : List RingArc := rNew :: rest
      have hL'_valid : RingValid L' := by
        refine ⟨by simp [L'], ?_, ?_, ?_⟩
        · intro r hr
          simp only [L', List.mem_cons] at hr
          rcases hr with rfl | hr
          · dsimp [rNew]; have := hab_k r0 (by simp); omega
          · exact hab_k r (List.mem_cons_of_mem r0 (List.mem_cons_of_mem r1 hr))
        · cases rest with
          | nil => exact List.IsChain.singleton _
          | cons r2 rest' =>
            rw [List.isChain_cons_cons] at hch_k
            have h12 := hch_k.2.1
            exact List.IsChain.cons_cons (by dsimp [rNew]; omega) hch_k.2.2
        · cases rest with
          | nil =>
            simp only [List.getLast_cons (by simp : ([r1] : List RingArc) ≠ []),
              List.getLast_singleton, List.head_cons] at hwrap_k
            simp only [L', List.getLast_singleton, List.head_cons, rNew]; omega
          | cons r2 rest' =>
            have hlast1 : (r0 :: r1 :: r2 :: rest').getLast hne_k = (r2 :: rest').getLast (by simp) := by
              rw [List.getLast_cons (by simp), List.getLast_cons (by simp)]
            have hlast2 : (rNew :: r2 :: rest').getLast (by simp) = (r2 :: rest').getLast (by simp) :=
              List.getLast_cons (by simp)
            rw [hlast1, List.head_cons] at hwrap_k
            rw [hlast2, List.head_cons]
            dsimp [rNew]; omega
      have hL'_lt : L'.length < m := by
        simp only [L', List.length_cons] at hlen_k ⊢; omega
      obtain ⟨out', isType2, hperm', hprod', hsum'⟩ := ih L'.length hL'_lt L' hL'_valid rfl
      -- Choose emitted pair candidate `qEmit` at residue `r1.a % 5`
      set res1 : Fin 5 := ⟨r1.a % 5, Nat.mod_lt _ (by decide)⟩
      set qEmit : SimpleCand := shiftCand (-(r1.a / 5 : ℕ)) (arcToCand r0.t)
      refine ⟨(res1, qEmit) :: out', isType2, ?_, ?_, ?_⟩
      · -- Permutation of residues: (res1 :: out'.map fst) ~ (r0 :: r1 :: rest).map ... ~ L.map ...
        have h1' : (res1 :: out'.map Prod.fst).Perm
            (res1 :: (L'.map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5))) :=
          hperm'.cons res1
        have h2' : (res1 :: (L'.map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5))).Perm
            ((r0 :: r1 :: rest).map fun r => (⟨r.a % 5, Nat.mod_lt _ (by decide)⟩ : Fin 5)) := by
          simp only [L', rNew, List.map_cons]
          exact List.Perm.swap _ _ _
        exact (h1'.trans h2').trans hperm_k
      · -- Chiral product inequality
        intro l1 l2 l3 h1 h2 h3 C
        rw [← hprod_k C]
        have hstep_out := hprod' h1 h2 h3 C
        simp only [L', List.map_cons, List.prod_cons] at hstep_out ⊢
        -- Shift qEmit from (res1, res1+2) to (r1.a, r0.b)
        have hq_shift : chiralOmega l1 l2 l3 (unwrappedC C res1.val) (unwrappedC C (res1.val + 2)) qEmit =
            chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) := by
          have ha_eq : unwrappedC C r1.a = unwrappedC C res1.val + ((r1.a / 5 : ℕ) : ℝ) * (2 * Real.pi) := by
            conv_lhs => rw [show r1.a = res1.val + 5 * (r1.a / 5) by dsimp [res1]; omega, unwrappedC_add_mul_five]
          have hb_eq : unwrappedC C r0.b =
              unwrappedC C (res1.val + 2) + ((r1.a / 5 : ℕ) : ℝ) * (2 * Real.pi) := by
            conv_lhs => rw [h01.2.1, show r1.a + 2 = (res1.val + 2) + 5 * (r1.a / 5) by dsimp [res1]; omega,
              unwrappedC_add_mul_five]
          rw [ha_eq, hb_eq]
          have hsh_cancel : shiftCand ((r1.a / 5 : ℕ) : ℤ) qEmit = arcToCand r0.t := by
            dsimp [qEmit]; cases arcToCand r0.t <;> simp [shiftCand]
          have hsh := chiralOmega_shift l1 l2 l3 (unwrappedC C res1.val) (unwrappedC C (res1.val + 2))
            ((r1.a / 5 : ℕ) : ℤ) qEmit
          rw [hsh_cancel] at hsh
          simp only [Int.cast_natCast] at hsh
          exact hsh.symm
        rw [hq_shift]
        -- Plücker step: Ω(r1.a, r0.b)[r0.t] * Ω(r0.a, r1.b)[r1.t] ≤ Ω(r0.a, r0.b)[r0.t] * Ω(r1.a, r1.b)[r1.t]
        have hmC := unwrappedC_strictMono C
        have h0_pos : ∀ {x y : ℕ}, x < y →
            0 < chiralOmega l1 l2 l3 (unwrappedC C x) (unwrappedC C y) .type0 := by
          intro x y hxy
          dsimp [chiralOmega]; apply Real.sinh_pos_iff.mpr
          have : l1 * unwrappedC C y / (2 * Real.pi) - l1 * unwrappedC C x / (2 * Real.pi) =
              l1 * (unwrappedC C y - unwrappedC C x) / (2 * Real.pi) := by ring
          rw [this]; have := hmC hxy; positivity
        have hplucker :
            chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) *
              chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r1.b) (arcToCand r1.t) ≤
            chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r0.b) (arcToCand r0.t) *
              chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r1.b) (arcToCand r1.t) := by
          rcases hmerge with hr0 | ⟨n0, n1, hr0, hr1, hn⟩
          · rw [hr0]; dsimp [arcToCand]
            cases ht1 : r1.t with
            | none =>
              dsimp [arcToCand]
              have hp := chiral_plucker_00 (l2 := l2) (l3 := l3)
                (a := unwrappedC C r0.a) (b := unwrappedC C r1.a)
                (c := unwrappedC C r0.b) (d := unwrappedC C r1.b) h1
              have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r1.a) .type0 *
                  chiralOmega l1 l2 l3 (unwrappedC C r0.b) (unwrappedC C r1.b) .type0 :=
                mul_pos (h0_pos h01.1) (h0_pos h01.2.2)
              linarith
            | some n1 =>
              dsimp [arcToCand]
              have hp := chiral_plucker_0_left
                (a := unwrappedC C r0.a) (b := unwrappedC C r1.a)
                (c := unwrappedC C r0.b) (d := unwrappedC C r1.b)
                h1 h2 h3 (.type2 n1) (Or.inl ⟨n1, rfl⟩)
              have hpos : 0 < chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r1.a) .type0 *
                  chiralOmega l1 l2 l3 (unwrappedC C r0.b) (unwrappedC C r1.b) (.type2 n1) :=
                mul_pos (h0_pos h01.1) (chiralOmega_type2_pos_any h1 h2 h3 _ _ n1)
              linarith
          · rw [hr0, hr1]; dsimp [arcToCand]
            have hlt := chiral_plucker_22 h1 h2 h3 (hmC h01.1) (hmC h01.2.2) hn
            linarith
        have hq_nn : 0 ≤ chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) := by
          cases r0.t with
          | none => exact le_of_lt (h0_pos (by omega))
          | some n => exact le_of_lt (chiralOmega_type2_pos_any h1 h2 h3 _ _ n)
        have hrest_nn : 0 ≤ (rest.map fun r =>
            chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod := by
          apply List.prod_nonneg
          intro x hx
          rcases List.mem_map.mp hx with ⟨r, hr, rfl⟩
          have hrab := hab_k r (List.mem_cons_of_mem r0 (List.mem_cons_of_mem r1 hr))
          cases r.t with
          | none => exact le_of_lt (h0_pos hrab)
          | some n => exact le_of_lt (chiralOmega_type2_pos_any h1 h2 h3 _ _ n)
        calc
          Real.exp (if isType2 then l3 else l1) *
              (chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                (out'.map fun p => chiralOmega l1 l2 l3 (unwrappedC C p.1.val) (unwrappedC C (p.1.val + 2)) p.2).prod)
            = chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                (Real.exp (if isType2 then l3 else l1) *
                  (out'.map fun p => chiralOmega l1 l2 l3 (unwrappedC C p.1.val) (unwrappedC C (p.1.val + 2)) p.2).prod) := by
              ring
          _ ≤ chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                (chiralOmega l1 l2 l3 (unwrappedC C rNew.a) (unwrappedC C rNew.b) (arcToCand rNew.t) *
                  (rest.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod) :=
              mul_le_mul_of_nonneg_left hstep_out hq_nn
          _ = (chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r1.b) (arcToCand r1.t)) *
                (rest.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod := by
              dsimp [rNew]; ring
          _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r1.b) (arcToCand r1.t)) *
                (rest.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod :=
              mul_le_mul_of_nonneg_right hplucker hrest_nn
          _ = chiralOmega l1 l2 l3 (unwrappedC C r0.a) (unwrappedC C r0.b) (arcToCand r0.t) *
                (chiralOmega l1 l2 l3 (unwrappedC C r1.a) (unwrappedC C r1.b) (arcToCand r1.t) *
                  (rest.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod) := by
              ring
      · -- Closed cost conservation
        intro W
        rw [← hsum_k W]
        have hstep_sum := hsum' W
        simp only [L', rNew, List.map_cons, List.sum_cons, qEmit, simpleClosedCost_shiftCand] at hstep_sum ⊢
        linarith

/-- Helper: extract a function `Q : Fin 5 → SimpleCand` from a list `out : List (Fin 5 × SimpleCand)`
whose first projections permute `[0, 1, 2, 3, 4]`. -/
lemma list_perm_fin5_to_fun (out : List (Fin 5 × SimpleCand))
    (hperm : (out.map Prod.fst).Perm [0, 1, 2, 3, 4]) :
    ∃ Q : Fin 5 → SimpleCand,
      (∀ f : Fin 5 → SimpleCand → ℝ,
        (out.map fun p => f p.1 p.2).prod = ∏ i : Fin 5, f i (Q i)) ∧
      (∀ f : Fin 5 → SimpleCand → ℝ,
        (out.map fun p => f p.1 p.2).sum = ∑ i : Fin 5, f i (Q i)) := by
  have hnodup : (out.map Prod.fst).Nodup :=
    hperm.nodup_iff.mpr (by decide : ([0, 1, 2, 3, 4] : List (Fin 5)).Nodup)
  have hmem : ∀ i : Fin 5, ∃ s : SimpleCand, (i, s) ∈ out := by
    intro i
    have hi : i ∈ out.map Prod.fst := hperm.mem_iff.mpr (by fin_cases i <;> decide)
    rcases List.mem_map.mp hi with ⟨⟨j, s⟩, hjs, rfl⟩
    exact ⟨s, hjs⟩
  let Q : Fin 5 → SimpleCand := fun i => Classical.choose (hmem i)
  have hQ_mem : ∀ i : Fin 5, (i, Q i) ∈ out := fun i => Classical.choose_spec (hmem i)
  have hperm_out : out.Perm ([0, 1, 2, 3, 4].map fun i => (i, Q i)) := by
    have hnd1 : out.Nodup := List.Nodup.of_map Prod.fst hnodup
    have hnd2 : (([0, 1, 2, 3, 4] : List (Fin 5)).map fun i => (i, Q i)).Nodup := by
      apply List.Nodup.map
      · intro a b hab; exact (Prod.mk.inj hab).1
      · decide
    rw [List.perm_ext_iff_of_nodup hnd1 hnd2]
    intro ⟨i, s⟩
    constructor
    · intro his
      have huniq : s = Q i := by
        have huniq_gen : ∀ (M : List (Fin 5 × SimpleCand)), (M.map Prod.fst).Nodup →
            ∀ {a : Fin 5} {x y : SimpleCand}, (a, x) ∈ M → (a, y) ∈ M → x = y := by
          intro M hM
          induction M with
          | nil => intro _ _ _ h1 _; simp at h1
          | cons p rest ih =>
            simp only [List.map_cons, List.nodup_cons] at hM
            intro a x y h1 h2
            simp only [List.mem_cons] at h1 h2
            rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2
            · rw [← h1] at h2; exact ((Prod.mk.inj h2).2).symm
            · have : p.1 ∈ rest.map Prod.fst := List.mem_map.mpr ⟨(a, y), h2, by rw [← h1]⟩
              exact absurd this hM.1
            · have : p.1 ∈ rest.map Prod.fst := List.mem_map.mpr ⟨(a, x), h1, by rw [← h2]⟩
              exact absurd this hM.1
            · exact ih hM.2 h1 h2
        exact huniq_gen out hnodup his (hQ_mem i)
      subst huniq
      simp only [List.mem_map]
      exact ⟨i, by fin_cases i <;> decide, rfl⟩
    · intro his
      rcases List.mem_map.mp his with ⟨j, _, heq⟩
      rcases Prod.mk.inj heq with ⟨rfl, rfl⟩
      exact hQ_mem j
  refine ⟨Q, ?_, ?_⟩
  · intro f
    have hp := (hperm_out.map (fun p : Fin 5 × SimpleCand => f p.1 p.2)).prod_eq
    rw [hp, List.map_map]
    simp only [Function.comp_def, List.map_cons, List.map_nil, List.prod_cons, List.prod_nil,
      mul_one, Fin.prod_univ_five]
    ring
  · intro f
    have hp := (hperm_out.map (fun p : Fin 5 × SimpleCand => f p.1 p.2)).sum_eq
    rw [hp, List.map_map]
    simp only [Function.comp_def, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
      add_zero, Fin.sum_univ_five]
    ring

/-- Lemma 4.3 for `{0, 2}⁵`: every triple pattern using only `type0` and `type2` satisfies the
cyclic inequality. -/
lemma sound_43_type02 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (hT : ∀ i : Fin 5, T i = .type0 ∨ ∃ n, T i = .type2 n) :
    SimpleCyclicHolds W P T := by
  let toOpt (i : Fin 5) : Option ℤ := match T i with | .type2 n => some n | _ => none
  have htoOpt : ∀ i : Fin 5, arcToCand (toOpt i) = T i := by
    intro i; rcases hT i with h | ⟨n, h⟩ <;> simp [toOpt, arcToCand, h]
  let L0 : List RingArc := [
    ⟨0, 3, toOpt 0⟩, ⟨1, 4, toOpt 1⟩, ⟨2, 5, toOpt 2⟩, ⟨3, 6, toOpt 3⟩, ⟨4, 7, toOpt 4⟩
  ]
  have hval : RingValid L0 := by
    refine ⟨by simp [L0], ?_, ?_, ?_⟩
    · intro r hr; simp only [L0, List.mem_cons, List.not_mem_nil, or_false] at hr
      rcases hr with rfl | rfl | rfl | rfl | rfl <;> (dsimp only; omega)
    · dsimp [L0]
      exact List.IsChain.cons_cons (by dsimp only; omega)
        (List.IsChain.cons_cons (by dsimp only; omega)
          (List.IsChain.cons_cons (by dsimp only; omega)
            (List.IsChain.cons_cons (by dsimp only; omega) (List.IsChain.singleton _))))
    · dsimp [L0]; omega
  obtain ⟨out, isType2, hperm, hprod, hsum⟩ := ring_merge_reduction L0 hval
  have hperm5 : (out.map Prod.fst).Perm [0, 1, 2, 3, 4] := by
    simpa [L0] using hperm
  obtain ⟨Q, hQprod, hQsum⟩ := list_perm_fin5_to_fun out hperm5
  have hL := hprod W.hl1L W.hl2L W.hl3L (leftSlice P)
  have hR := hprod W.hl1R W.hl2R W.hl3R (rightSlice P)
  have hcl := hsum W
  rw [hQprod (fun i s => chiralOmega W.l1L W.l2L W.l3L (unwrappedC (leftSlice P) i.val)
    (unwrappedC (leftSlice P) (i.val + 2)) s)] at hL
  rw [hQprod (fun i s => chiralOmega W.l1R W.l2R W.l3R (unwrappedC (rightSlice P) i.val)
    (unwrappedC (rightSlice P) (i.val + 2)) s)] at hR
  rw [hQsum (fun _ s => simpleClosedCost W s)] at hcl
  have hL0_prod : ∀ {l1 l2 l3 : ℝ} (C : ChiralSlice),
      (L0.map fun r => chiralOmega l1 l2 l3 (unwrappedC C r.a) (unwrappedC C r.b) (arcToCand r.t)).prod =
        ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
    intro l1 l2 l3 C
    simp only [L0, List.map_cons, List.map_nil, List.prod_cons, List.prod_nil, mul_one, htoOpt,
      Fin.prod_univ_five]
    dsimp only [Fin.val_zero, Fin.val_one, Fin.val_two]
    change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
        (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
          (chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) *
            (chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)))) =
      chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
        chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) *
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)
    ring
  have hL0_sum : (L0.map fun r => simpleClosedCost W (arcToCand r.t)).sum =
      ∑ i : Fin 5, simpleClosedCost W (T i) := by
    simp only [L0, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, add_zero, htoOpt,
      Fin.sum_univ_five]
    ring
  rw [hL0_prod (leftSlice P)] at hL
  rw [hL0_prod (rightSlice P)] at hR
  rw [hL0_sum] at hcl
  apply simpleCyclicHolds_of_chiral_prod W P T Q
    (if isType2 then W.l3L else W.l1L) (if isType2 then W.l3R else W.l1R) hL hR
  cases isType2
  · simp only [Bool.false_eq_true, ↓reduceIte, add_zero] at hcl ⊢
    have h1 : cuffMin1 W ≤ W.l1L + W.l1R := min_le_left _ _
    linarith
  · simp only [↓reduceIte] at hcl ⊢
    have h3 : cuffMin3 W ≤ W.l3L + W.l3R := min_le_left _ _
    have htri := cuffMin_tri1 W
    linarith

lemma sound_43_type03 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (hT : ∀ i : Fin 5, T i = .type0 ∨ ∃ n, T i = .type3 n) :
    SimpleCyclicHolds W P T := by
  apply simpleCyclicHolds_of_swap23
  apply sound_43_type02
  intro i
  rcases hT i with h | ⟨n, h⟩
  · left; simp [dualCandInv, h]
  · right; exact ⟨n + 1, by simp [dualCandInv, h]⟩

/-! #### 1024-Pattern Tag Classification & Pure Kernel `decide` Dispatch -/

def candTag : SimpleCand → Fin 4
  | .type0 => 0
  | .type1 => 1
  | .type2 _ => 2
  | .type3 _ => 3

lemma candTag_rotCand1 (i : Fin 5) (s : SimpleCand) : candTag (rotCand1 i s) = candTag s := by
  unfold rotCand1; split_ifs <;> cases s <;> rfl

def isNonnegMetric (a1 a2 a3 : ℤ) : Bool :=
  decide (0 ≤ a2 + a3 ∧ 0 ≤ a1 + a3 ∧ 0 ≤ a1 + a2)

def singleSurplus : Fin 4 → ℤ × ℤ × ℤ
  | 0 => (-1, 0, 0)
  | 1 => (1, 0, 0)
  | 2 => (0, 1, -1)
  | 3 => (0, -1, 1)

def pairSurplus : Fin 4 → Fin 4 → Option (ℤ × ℤ × ℤ)
  | 0, 0 => some (0, 0, 0)
  | 0, 2 => some (0, 0, 0)
  | 2, 0 => some (0, 0, 0)
  | 0, 3 => some (0, 0, 0)
  | 3, 0 => some (0, 0, 0)
  | 2, 2 => some (0, 2, 0)
  | 3, 3 => some (0, 0, 2)
  | _, _ => none

def add3 (u v : ℤ × ℤ × ℤ) : ℤ × ℤ × ℤ :=
  (u.1 + v.1, u.2.1 + v.2.1, u.2.2 + v.2.2)

def patGet (t0 t1 t2 t3 t4 : Fin 4) : Fin 5 → Fin 4
  | 0 => t0
  | 1 => t1
  | 2 => t2
  | 3 => t3
  | 4 => t4

def match0Valid (pat : Fin 5 → Fin 4) : Bool :=
  let s := add3 (-1, 0, 0)
    (add3 (singleSurplus (pat 0))
      (add3 (singleSurplus (pat 1))
        (add3 (singleSurplus (pat 2))
          (add3 (singleSurplus (pat 3)) (singleSurplus (pat 4))))))
  isNonnegMetric s.1 s.2.1 s.2.2

def match1At0Valid (pat : Fin 5 → Fin 4) : Bool :=
  match pairSurplus (pat 0) (pat 2) with
  | none => false
  | some p =>
    let s := add3 (-1, 0, 0)
      (add3 p (add3 (singleSurplus (pat 1))
        (add3 (singleSurplus (pat 3)) (singleSurplus (pat 4)))))
    isNonnegMetric s.1 s.2.1 s.2.2

def match2At01Valid (pat : Fin 5 → Fin 4) : Bool :=
  match pairSurplus (pat 0) (pat 2), pairSurplus (pat 1) (pat 3) with
  | some p1, some p2 =>
    let s := add3 (-1, 0, 0) (add3 p1 (add3 p2 (singleSurplus (pat 4))))
    isNonnegMetric s.1 s.2.1 s.2.2
  | _, _ => false

def allIn02 (t0 t1 t2 t3 t4 : Fin 4) : Bool :=
  (t0 == 0 || t0 == 2) && (t1 == 0 || t1 == 2) && (t2 == 0 || t2 == 2) &&
  (t3 == 0 || t3 == 2) && (t4 == 0 || t4 == 2)

def allIn03 (t0 t1 t2 t3 t4 : Fin 4) : Bool :=
  (t0 == 0 || t0 == 3) && (t1 == 0 || t1 == 3) && (t2 == 0 || t2 == 3) &&
  (t3 == 0 || t3 == 3) && (t4 == 0 || t4 == 3)

def rule44At0 (pat : Fin 5 → Fin 4) : Bool :=
  pat 0 == 0 &&
  ((pat 2 == 2 && pat 3 == 3) || (pat 2 == 3 && pat 3 == 2)) &&
  let base := (-1, 1, 1)
  let optA := match pairSurplus (pat 4) (pat 1) with
    | some p => let s := add3 base p; isNonnegMetric s.1 s.2.1 s.2.2
    | none => false
  let sB := add3 base (add3 (singleSurplus (pat 4)) (singleSurplus (pat 1)))
  let optB := isNonnegMetric sB.1 sB.2.1 sB.2.2
  optA || optB

def rule45At0 (pat : Fin 5 → Fin 4) : Bool :=
  (pat 0 == 0 && pat 1 == 0 && pat 2 == 2 && pat 3 == 0 && pat 4 == 3) ||
  (pat 0 == 0 && pat 1 == 0 && pat 2 == 3 && pat 3 == 0 && pat 4 == 2) ||
  (pat 0 == 0 && pat 1 == 2 && pat 2 == 2 && pat 3 == 0 && pat 4 == 3) ||
  (pat 0 == 0 && pat 1 == 3 && pat 2 == 3 && pat 3 == 0 && pat 4 == 2)

def rotPat (k : Fin 5) (t0 t1 t2 t3 t4 : Fin 4) : Fin 5 → Fin 4 :=
  fun i => patGet t0 t1 t2 t3 t4 (i + k)

/-- Exhaustive kernel-verified coverage of all `4⁵ = 1024` simple candidate type patterns. -/
theorem all_1024_covered :
    ∀ t0 t1 t2 t3 t4 : Fin 4,
      match0Valid (patGet t0 t1 t2 t3 t4) = true ∨
      (∃ k : Fin 5, match1At0Valid (rotPat k t0 t1 t2 t3 t4) = true) ∨
      (∃ k : Fin 5, match2At01Valid (rotPat k t0 t1 t2 t3 t4) = true) ∨
      allIn02 t0 t1 t2 t3 t4 = true ∨
      allIn03 t0 t1 t2 t3 t4 = true ∨
      (∃ k : Fin 5, rule44At0 (rotPat k t0 t1 t2 t3 t4) = true) ∨
      (∃ k : Fin 5, rule45At0 (rotPat k t0 t1 t2 t3 t4) = true) := by
  decide

/-! #### Soundness of the 5 Rules + Cyclic Rotation Lift -/

lemma evalSurplus_single (W : ThreeBoundaryWormhole) (i : Fin 5) (s : SimpleCand) :
    let v := singleSurplus (candTag s)
    simpleClosedCost W s - simpleClosedCost W (compCand i s) =
      (v.1 : ℝ) * cuffMin1 W + (v.2.1 : ℝ) * cuffMin2 W + (v.2.2 : ℝ) * cuffMin3 W := by
  cases s <;> (unfold compCand; split_ifs <;> simp [candTag, singleSurplus, simpleClosedCost] <;> ring)

lemma pairRedOut_of_pairSurplus (i : Fin 5) (t1 t2 : SimpleCand) (v : ℤ × ℤ × ℤ)
    (h : pairSurplus (candTag t1) (candTag t2) = some v) :
    ∃ q1 q2 : SimpleCand, pairRedOut i t1 t2 = some (q1, q2) ∧
      ∀ W : ThreeBoundaryWormhole,
        (simpleClosedCost W t1 + simpleClosedCost W t2) -
          (simpleClosedCost W q1 + simpleClosedCost W q2) =
          (v.1 : ℝ) * cuffMin1 W + (v.2.1 : ℝ) * cuffMin2 W + (v.2.2 : ℝ) * cuffMin3 W := by
  cases t1 <;> cases t2 <;> simp only [candTag, pairSurplus, Option.some.injEq, reduceCtorEq] at h
  · subst h; exact ⟨.type0, .type0, rfl, fun W => by simp [simpleClosedCost]⟩
  · subst h; exact ⟨.type0, .type2 _, rfl, fun W => by simp [simpleClosedCost]⟩
  · subst h; exact ⟨.type0, .type3 _, rfl, fun W => by simp [simpleClosedCost]⟩
  · subst h; exact ⟨.type2 _, .type0, rfl, fun W => by simp [simpleClosedCost]⟩
  · subst h; exact ⟨.type0, .type0, rfl, fun W => by simp [simpleClosedCost]; ring⟩
  · subst h; exact ⟨.type3 _, .type0, rfl, fun W => by simp [simpleClosedCost]⟩
  · subst h; exact ⟨.type0, .type0, rfl, fun W => by simp [simpleClosedCost]; ring⟩

lemma sound_match0 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (h : match0Valid (fun i => candTag (T i)) = true) :
    SimpleCyclicHolds W P T := by
  let Q : Fin 5 → SimpleCand := fun j => compCand (j + 2) (T (j + 2))
  have hprod : ∀ {l1 l2 l3 : ℝ} (C : ChiralSlice),
      Real.exp 0 * (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) (Q i)) ≤
        ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
    intro l1 l2 l3 C
    rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five]
    have c0 := chiralOmega_compCand l1 l2 l3 C 0 (T 0)
    have c1 := chiralOmega_compCand l1 l2 l3 C 1 (T 1)
    have c2 := chiralOmega_compCand l1 l2 l3 C 2 (T 2)
    have c3 := chiralOmega_compCand l1 l2 l3 C 3 (T 3)
    have c4 := chiralOmega_compCand l1 l2 l3 C 4 (T 4)
    dsimp [Q] at *
    rw [c0, c1, c2, c3, c4]
    exact le_of_eq (by ring)
  apply simpleCyclicHolds_of_chiral_prod W P T Q 0 0 (hprod (leftSlice P)) (hprod (rightSlice P))
  unfold match0Valid isNonnegMetric at h
  simp only [decide_eq_true_eq] at h
  have hnn := nonneg_of_metric_cone W _ _ _ h.1 h.2.1 h.2.2
  have s0 := evalSurplus_single W 0 (T 0)
  have s1 := evalSurplus_single W 1 (T 1)
  have s2 := evalSurplus_single W 2 (T 2)
  have s3 := evalSurplus_single W 3 (T 3)
  have s4 := evalSurplus_single W 4 (T 4)
  rw [Fin.sum_univ_five, Fin.sum_univ_five]
  dsimp [Q, add3] at hnn ⊢
  simp only [Int.cast_add, Int.cast_neg, Int.cast_one, Int.cast_zero] at hnn
  linarith

lemma sound_match1At0 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (h : match1At0Valid (fun i => candTag (T i)) = true) :
    SimpleCyclicHolds W P T := by
  unfold match1At0Valid at h
  cases hp : pairSurplus (candTag (T 0)) (candTag (T 2)) with
  | none => simp [hp] at h
  | some p =>
    simp only [hp, isNonnegMetric, decide_eq_true_eq] at h
    obtain ⟨q0, q3, hq03, hcost02⟩ := pairRedOut_of_pairSurplus 0 (T 0) (T 2) p hp
    let Q : Fin 5 → SimpleCand := fun i =>
      match i with
      | 0 => q0
      | 1 => compCand 3 (T 3)
      | 2 => compCand 4 (T 4)
      | 3 => q3
      | 4 => compCand 1 (T 1)
    have hprod : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 → ∀ C : ChiralSlice,
        Real.exp 0 * (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) (Q i)) ≤
          ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
      intro l1 l2 l3 h1 h2 h3 C
      rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five]
      have h02 := chiral_pair_red h1 h2 h3 C 0 (T 0) (T 2) q0 q3 hq03
      have c1 := chiralOmega_compCand l1 l2 l3 C 1 (T 1)
      have c3 := chiralOmega_compCand l1 l2 l3 C 3 (T 3)
      have c4 := chiralOmega_compCand l1 l2 l3 C 4 (T 4)
      change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3 ≤
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) at h02
      change chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (compCand 1 (T 1)) =
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) at c1
      change chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) (compCand 3 (T 3)) =
        chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) at c3
      change chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) (compCand 4 (T 4)) =
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) at c4
      dsimp [Q]
      rw [c1, c3, c4]
      have hpos : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 3)) (T j) := by
        intro j
        have hi := unwrappedC_interval C (a := j.val) (b := j.val + 3) (by omega) (by omega)
        exact chiralOmega_pos h1 h2 h3 hi.1 hi.2 (T j)
      have hp1 := hpos 1; have hp3 := hpos 3; have hp4 := hpos 4
      dsimp at hp1 hp3 hp4
      have hre1 : chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3 *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) =
          (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) := by ring
      have hre2 : chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
          chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) *
          chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) =
          (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2)) *
          (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) := by ring
      calc
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3 *
            chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1)
          = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3) *
            (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) := by ring
        _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
              chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2)) *
            (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) :=
            mul_le_mul_of_nonneg_right h02 (by positivity)
        _ = _ := hre2.symm
    apply simpleCyclicHolds_of_chiral_prod W P T Q 0 0
      (hprod W.hl1L W.hl2L W.hl3L (leftSlice P)) (hprod W.hl1R W.hl2R W.hl3R (rightSlice P))
    have hnn := nonneg_of_metric_cone W _ _ _ h.1 h.2.1 h.2.2
    have s1 := evalSurplus_single W 1 (T 1)
    have s3 := evalSurplus_single W 3 (T 3)
    have s4 := evalSurplus_single W 4 (T 4)
    have hc02 := hcost02 W
    rw [Fin.sum_univ_five, Fin.sum_univ_five]
    dsimp [Q, add3] at hnn ⊢
    simp only [Int.cast_add, Int.cast_neg, Int.cast_one, Int.cast_zero] at hnn
    linarith

lemma sound_match2At01 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (h : match2At01Valid (fun i => candTag (T i)) = true) :
    SimpleCyclicHolds W P T := by
  unfold match2At01Valid at h
  cases hp1 : pairSurplus (candTag (T 0)) (candTag (T 2)) with
  | none => simp [hp1] at h
  | some p1 =>
    cases hp2 : pairSurplus (candTag (T 1)) (candTag (T 3)) with
    | none => simp [hp1, hp2] at h
    | some p2 =>
      simp only [hp1, hp2, isNonnegMetric, decide_eq_true_eq] at h
      obtain ⟨q0, q3, hq03, hcost02⟩ := pairRedOut_of_pairSurplus 0 (T 0) (T 2) p1 hp1
      obtain ⟨q1, q4, hq14, hcost13⟩ := pairRedOut_of_pairSurplus 1 (T 1) (T 3) p2 hp2
      let Q : Fin 5 → SimpleCand := fun i =>
        match i with
        | 0 => q0
        | 1 => q1
        | 2 => compCand 4 (T 4)
        | 3 => q3
        | 4 => q4
      have hprod : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 → ∀ C : ChiralSlice,
          Real.exp 0 * (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) (Q i)) ≤
            ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
        intro l1 l2 l3 h1 h2 h3 C
        rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five]
        have h02 := chiral_pair_red h1 h2 h3 C 0 (T 0) (T 2) q0 q3 hq03
        have h13 := chiral_pair_red h1 h2 h3 C 1 (T 1) (T 3) q1 q4 hq14
        have c4 := chiralOmega_compCand l1 l2 l3 C 4 (T 4)
        change chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3 ≤
          chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) at h02
        change chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) q1 *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4 ≤
          chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) at h13
        change chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) (compCand 4 (T 4)) =
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) at c4
        dsimp [Q]
        rw [c4]
        have hposP : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 2)) (Q j) := by
          intro j
          have hi := unwrappedC_interval C (a := j.val) (b := j.val + 2) (by omega) (by omega)
          exact chiralOmega_pos h1 h2 h3 hi.1 hi.2 (Q j)
        have hposT : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 3)) (T j) := by
          intro j
          have hi := unwrappedC_interval C (a := j.val) (b := j.val + 3) (by omega) (by omega)
          exact chiralOmega_pos h1 h2 h3 hi.1 hi.2 (T j)
        have hq1p := hposP 1; have hq4p := hposP 4
        have hT0p := hposT 0; have hT2p := hposT 2; have hT4p := hposT 4
        dsimp [Q] at hq1p hq4p
        dsimp at hT0p hT2p hT4p
        calc
          chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
              chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) q1 *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3 *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4
            = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) q0 *
                chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) q3) *
              (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) q1 *
                chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) := by ring
          _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
                chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2)) *
              (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
                chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3)) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) := by
              refine mul_le_mul_of_nonneg_right ?_ (le_of_lt hT4p)
              exact mul_le_mul h02 h13 (by positivity) (by positivity)
          _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) (T 0) *
              chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (T 2) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (T 3) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) := by ring
      apply simpleCyclicHolds_of_chiral_prod W P T Q 0 0
        (hprod W.hl1L W.hl2L W.hl3L (leftSlice P)) (hprod W.hl1R W.hl2R W.hl3R (rightSlice P))
      have hnn := nonneg_of_metric_cone W _ _ _ h.1 h.2.1 h.2.2
      have s4 := evalSurplus_single W 4 (T 4)
      have hc02 := hcost02 W
      have hc13 := hcost13 W
      rw [Fin.sum_univ_five, Fin.sum_univ_five]
      dsimp [Q, add3] at hnn ⊢
      simp only [Int.cast_add, Int.cast_neg, Int.cast_one, Int.cast_zero] at hnn
      linarith

lemma sound_44_core (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (n2 n3 : ℤ)
    (h0 : T 0 = .type0) (h2 : T 2 = .type2 n2) (h3 : T 3 = .type3 n3)
    (hopt :
      (match pairSurplus (candTag (T 4)) (candTag (T 1)) with
       | some p => let s := add3 (-1, 1, 1) p; isNonnegMetric s.1 s.2.1 s.2.2
       | none => false) = true ∨
      (let s := add3 (-1, 1, 1) (add3 (singleSurplus (candTag (T 4))) (singleSurplus (candTag (T 1))))
       isNonnegMetric s.1 s.2.1 s.2.2) = true) :
    SimpleCyclicHolds W P T := by
  rcases hopt with hA | hB
  · cases hp : pairSurplus (candTag (T 4)) (candTag (T 1)) with
    | none => simp [hp] at hA
    | some p =>
      simp only [hp, isNonnegMetric, decide_eq_true_eq] at hA
      obtain ⟨q4, q2, hq42, hcost41⟩ := pairRedOut_of_pairSurplus 4 (T 4) (T 1) p hp
      let Q : Fin 5 → SimpleCand := fun i =>
        match i with | 0 => .type0 | 1 => .type0 | 2 => q2 | 3 => .type0 | 4 => q4
      have hprod : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 → ∀ C : ChiralSlice,
          Real.exp 0 * (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) (Q i)) ≤
            ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
        intro l1 l2 l3 hl1 hl2 hl3 C
        rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five, h0, h2, h3]
        have h3t := chiral_three_triple hl1 hl2 hl3 C n2 n3
        have h41 := chiral_pair_red hl1 hl2 hl3 C 4 (T 4) (T 1) q4 q2 hq42
        change chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4 *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) q2 ≤
          chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
            chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) at h41
        dsimp [Q]
        have hposP : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 2)) (Q j) := by
          intro j
          have hi := unwrappedC_interval C (a := j.val) (b := j.val + 2) (by omega) (by omega)
          exact chiralOmega_pos hl1 hl2 hl3 hi.1 hi.2 (Q j)
        have hposT : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 3)) (T j) := by
          intro j
          have hi := unwrappedC_interval C (a := j.val) (b := j.val + 3) (by omega) (by omega)
          exact chiralOmega_pos hl1 hl2 hl3 hi.1 hi.2 (T j)
        have hq4p := hposP 4; have hq2p := hposP 2
        have hT0p := hposT 0; have hT2p := hposT 2; have hT3p := hposT 3
        dsimp [Q] at hq4p hq2p
        dsimp at hT0p hT2p hT3p
        rw [h0] at hT0p; rw [h2] at hT2p; rw [h3] at hT3p
        calc
          chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) q2 *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4
            = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
                chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
                chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) *
              (chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) q4 *
                chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) q2) := by ring
          _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
                chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
                chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3)) *
              (chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
                chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1)) :=
              mul_le_mul h3t h41 (by positivity) (by positivity)
          _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) := by ring
      apply simpleCyclicHolds_of_chiral_prod W P T Q 0 0
        (hprod W.hl1L W.hl2L W.hl3L (leftSlice P)) (hprod W.hl1R W.hl2R W.hl3R (rightSlice P))
      have hnn := nonneg_of_metric_cone W _ _ _ hA.1 hA.2.1 hA.2.2
      have hc41 := hcost41 W
      have hsc0 : simpleClosedCost W .type0 = 0 := rfl
      have hsc2 : simpleClosedCost W (.type2 n2) = cuffMin2 W := rfl
      have hsc3 : simpleClosedCost W (.type3 n3) = cuffMin3 W := rfl
      rw [Fin.sum_univ_five, Fin.sum_univ_five, h0, h2, h3]
      dsimp [Q, add3] at hnn ⊢
      rw [hsc0, hsc2, hsc3]
      simp only [Int.cast_add, Int.cast_neg, Int.cast_one] at hnn
      linarith
  · simp only [isNonnegMetric, decide_eq_true_eq] at hB
    let Q : Fin 5 → SimpleCand := fun i =>
      match i with
      | 0 => .type0 | 1 => .type0 | 2 => compCand 4 (T 4) | 3 => .type0 | 4 => compCand 1 (T 1)
    have hprod : ∀ {l1 l2 l3 : ℝ}, 0 < l1 → 0 < l2 → 0 < l3 → ∀ C : ChiralSlice,
        Real.exp 0 * (∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 2)) (Q i)) ≤
          ∏ i : Fin 5, chiralOmega l1 l2 l3 (unwrappedC C i.val) (unwrappedC C (i.val + 3)) (T i) := by
      intro l1 l2 l3 hl1 hl2 hl3 C
      rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five, h0, h2, h3]
      have h3t := chiral_three_triple hl1 hl2 hl3 C n2 n3
      have c1 := chiralOmega_compCand l1 l2 l3 C 1 (T 1)
      have c4 := chiralOmega_compCand l1 l2 l3 C 4 (T 4)
      change chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 6) (compCand 1 (T 1)) =
        chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) at c1
      change chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 4) (compCand 4 (T 4)) =
        chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) at c4
      dsimp [Q]; rw [c1, c4]
      have hposT : ∀ j : Fin 5, 0 < chiralOmega l1 l2 l3 (unwrappedC C j.val) (unwrappedC C (j.val + 3)) (T j) := by
        intro j
        have hi := unwrappedC_interval C (a := j.val) (b := j.val + 3) (by omega) (by omega)
        exact chiralOmega_pos hl1 hl2 hl3 hi.1 hi.2 (T j)
      have hT1p := hposT 1; have hT4p := hposT 4
      dsimp at hT1p hT4p
      calc
        chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
            chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0 *
            chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1)
          = (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 2) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 3) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 5) .type0) *
            (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) := by ring
        _ ≤ (chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
              chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
              chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3)) *
            (chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
              chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4)) :=
            mul_le_mul_of_nonneg_right h3t (by positivity)
        _ = chiralOmega l1 l2 l3 (unwrappedC C 0) (unwrappedC C 3) .type0 *
            chiralOmega l1 l2 l3 (unwrappedC C 1) (unwrappedC C 4) (T 1) *
            chiralOmega l1 l2 l3 (unwrappedC C 2) (unwrappedC C 5) (.type2 n2) *
            chiralOmega l1 l2 l3 (unwrappedC C 3) (unwrappedC C 6) (.type3 n3) *
            chiralOmega l1 l2 l3 (unwrappedC C 4) (unwrappedC C 7) (T 4) := by ring
    apply simpleCyclicHolds_of_chiral_prod W P T Q 0 0
      (hprod W.hl1L W.hl2L W.hl3L (leftSlice P)) (hprod W.hl1R W.hl2R W.hl3R (rightSlice P))
    have hnn := nonneg_of_metric_cone W _ _ _ hB.1 hB.2.1 hB.2.2
    have s1 := evalSurplus_single W 1 (T 1)
    have s4 := evalSurplus_single W 4 (T 4)
    have hsc0 : simpleClosedCost W .type0 = 0 := rfl
    have hsc2 : simpleClosedCost W (.type2 n2) = cuffMin2 W := rfl
    have hsc3 : simpleClosedCost W (.type3 n3) = cuffMin3 W := rfl
    rw [Fin.sum_univ_five, Fin.sum_univ_five, h0, h2, h3]
    dsimp [Q, add3] at hnn ⊢
    rw [hsc0, hsc2, hsc3]
    simp only [Int.cast_add, Int.cast_neg, Int.cast_one] at hnn
    linarith

lemma sound_44At0 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (h : rule44At0 (fun i => candTag (T i)) = true) :
    SimpleCyclicHolds W P T := by
  unfold rule44At0 at h
  simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at h
  rcases h with ⟨⟨ht0, h23⟩, hopt⟩
  have hT0 : T 0 = .type0 := by cases h : T 0 <;> simp [h, candTag] at ht0 ⊢
  rcases h23 with ⟨ht2, ht3⟩ | ⟨ht2, ht3⟩
  · obtain ⟨n2, hT2⟩ : ∃ n2, T 2 = .type2 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    obtain ⟨n3, hT3⟩ : ∃ n3, T 3 = .type3 n3 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    exact sound_44_core W P T n2 n3 hT0 hT2 hT3 hopt
  · obtain ⟨n2, hT2⟩ : ∃ n2, T 2 = .type3 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    obtain ⟨n3, hT3⟩ : ∃ n3, T 3 = .type2 n3 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    apply simpleCyclicHolds_of_swap23
    apply sound_44_core (swap23Wormhole W) (shiftPiSlice P) (fun i => dualCandInv (T i)) (n2 + 1) n3
      (by simp [dualCandInv, hT0]) (by simp [dualCandInv, hT2]) (by simp [dualCandInv, hT3])
    -- Check that swapping 2 ↔ 3 preserves option A/B validity!
    have hswap_ok : ∀ t4 t1 : SimpleCand,
        (match pairSurplus (candTag t4) (candTag t1) with
         | some p => let s := add3 (-1, 1, 1) p; isNonnegMetric s.1 s.2.1 s.2.2
         | none => false) = true ∨
        (let s := add3 (-1, 1, 1) (add3 (singleSurplus (candTag t4)) (singleSurplus (candTag t1)))
         isNonnegMetric s.1 s.2.1 s.2.2) = true →
        (match pairSurplus (candTag (dualCandInv t4)) (candTag (dualCandInv t1)) with
         | some p => let s := add3 (-1, 1, 1) p; isNonnegMetric s.1 s.2.1 s.2.2
         | none => false) = true ∨
        (let s := add3 (-1, 1, 1)
          (add3 (singleSurplus (candTag (dualCandInv t4))) (singleSurplus (candTag (dualCandInv t1))))
         isNonnegMetric s.1 s.2.1 s.2.2) = true := by
      intro t4 t1
      cases t4 <;> cases t1 <;> simp only [candTag, dualCandInv] <;> decide
    exact hswap_ok (T 4) (T 1) hopt

lemma sound_45At0 (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) (h : rule45At0 (fun i => candTag (T i)) = true) :
    SimpleCyclicHolds W P T := by
  unfold rule45At0 at h
  simp only [Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  have hspec1 : ∀ (W' : ThreeBoundaryWormhole) (P' : FiveRegionCauchySlice) (T' : Fin 5 → SimpleCand)
      (n2 n4 : ℤ), T' 0 = .type0 → T' 1 = .type0 → T' 2 = .type2 n2 → T' 3 = .type0 → T' 4 = .type3 n4 →
      SimpleCyclicHolds W' P' T' := by
    intro W' P' T' n2 n4 h0 h1 h2 h3 h4
    apply simpleCyclicHolds_of_chiral_prod W' P' T' (fun _ => .type0) 0 0
    · rw [Real.exp_zero, one_mul]
      conv_rhs => rw [Fin.prod_univ_five, h0, h1, h2, h3, h4]
      exact chiral_special1 W'.hl1L W'.hl2L W'.hl3L (leftSlice P') n2 n4
    · rw [Real.exp_zero, one_mul]
      conv_rhs => rw [Fin.prod_univ_five, h0, h1, h2, h3, h4]
      exact chiral_special1 W'.hl1R W'.hl2R W'.hl3R (rightSlice P') n2 n4
    · rw [Fin.sum_univ_five, Fin.sum_univ_five, h0, h1, h2, h3, h4]
      simp only [simpleClosedCost]; linarith [cuffMin_tri1 W']
  have hspec2 : ∀ (W' : ThreeBoundaryWormhole) (P' : FiveRegionCauchySlice) (T' : Fin 5 → SimpleCand)
      (n1 n2 n4 : ℤ), T' 0 = .type0 → T' 1 = .type2 n1 → T' 2 = .type2 n2 → T' 3 = .type0 → T' 4 = .type3 n4 →
      SimpleCyclicHolds W' P' T' := by
    intro W' P' T' n1 n2 n4 h0 h1 h2 h3 h4
    let Q : Fin 5 → SimpleCand := fun i =>
      match i with | 0 => .type0 | 1 => .type0 | 2 => .type2 n4 | 3 => .type0 | 4 => .type0
    apply simpleCyclicHolds_of_chiral_prod W' P' T' Q 0 0
    · rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five, h0, h1, h2, h3, h4]
      exact chiral_special2 W'.hl1L W'.hl2L W'.hl3L (leftSlice P') n1 n2 n4
    · rw [Real.exp_zero, one_mul, Fin.prod_univ_five, Fin.prod_univ_five, h0, h1, h2, h3, h4]
      exact chiral_special2 W'.hl1R W'.hl2R W'.hl3R (rightSlice P') n1 n2 n4
    · rw [Fin.sum_univ_five, Fin.sum_univ_five, h0, h1, h2, h3, h4]
      simp only [Q, simpleClosedCost]; linarith [cuffMin_tri1 W']
  rcases h with ((⟨⟨⟨⟨ht0, ht1⟩, ht2⟩, ht3⟩, ht4⟩ | ⟨⟨⟨⟨ht0, ht1⟩, ht2⟩, ht3⟩, ht4⟩) |
      ⟨⟨⟨⟨ht0, ht1⟩, ht2⟩, ht3⟩, ht4⟩) | ⟨⟨⟨⟨ht0, ht1⟩, ht2⟩, ht3⟩, ht4⟩
  · have h0 : T 0 = .type0 := by cases h : T 0 <;> simp [h, candTag] at ht0 ⊢
    have h1 : T 1 = .type0 := by cases h : T 1 <;> simp [h, candTag] at ht1 ⊢
    obtain ⟨n2, h2⟩ : ∃ n2, T 2 = .type2 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    have h3 : T 3 = .type0 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    obtain ⟨n4, h4⟩ : ∃ n4, T 4 = .type3 n4 := by cases h : T 4 <;> simp [h, candTag] at ht4 ⊢
    exact hspec1 W P T n2 n4 h0 h1 h2 h3 h4
  · have h0 : T 0 = .type0 := by cases h : T 0 <;> simp [h, candTag] at ht0 ⊢
    have h1 : T 1 = .type0 := by cases h : T 1 <;> simp [h, candTag] at ht1 ⊢
    obtain ⟨n2, h2⟩ : ∃ n2, T 2 = .type3 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    have h3 : T 3 = .type0 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    obtain ⟨n4, h4⟩ : ∃ n4, T 4 = .type2 n4 := by cases h : T 4 <;> simp [h, candTag] at ht4 ⊢
    apply simpleCyclicHolds_of_swap23
    exact hspec1 _ _ _ (n2 + 1) n4 (by simp [dualCandInv, h0]) (by simp [dualCandInv, h1])
      (by simp [dualCandInv, h2]) (by simp [dualCandInv, h3]) (by simp [dualCandInv, h4])
  · have h0 : T 0 = .type0 := by cases h : T 0 <;> simp [h, candTag] at ht0 ⊢
    obtain ⟨n1, h1⟩ : ∃ n1, T 1 = .type2 n1 := by cases h : T 1 <;> simp [h, candTag] at ht1 ⊢
    obtain ⟨n2, h2⟩ : ∃ n2, T 2 = .type2 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    have h3 : T 3 = .type0 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    obtain ⟨n4, h4⟩ : ∃ n4, T 4 = .type3 n4 := by cases h : T 4 <;> simp [h, candTag] at ht4 ⊢
    exact hspec2 W P T n1 n2 n4 h0 h1 h2 h3 h4
  · have h0 : T 0 = .type0 := by cases h : T 0 <;> simp [h, candTag] at ht0 ⊢
    obtain ⟨n1, h1⟩ : ∃ n1, T 1 = .type3 n1 := by cases h : T 1 <;> simp [h, candTag] at ht1 ⊢
    obtain ⟨n2, h2⟩ : ∃ n2, T 2 = .type3 n2 := by cases h : T 2 <;> simp [h, candTag] at ht2 ⊢
    have h3 : T 3 = .type0 := by cases h : T 3 <;> simp [h, candTag] at ht3 ⊢
    obtain ⟨n4, h4⟩ : ∃ n4, T 4 = .type2 n4 := by cases h : T 4 <;> simp [h, candTag] at ht4 ⊢
    apply simpleCyclicHolds_of_swap23
    exact hspec2 _ _ _ (n1 + 1) (n2 + 1) n4 (by simp [dualCandInv, h0]) (by simp [dualCandInv, h1])
      (by simp [dualCandInv, h2]) (by simp [dualCandInv, h3]) (by simp [dualCandInv, h4])

/-- Lift any rotation-`k` rule to the original `(P, T)` by iterating `simpleCyclicHolds_of_rotate1`. -/
lemma simpleCyclicHolds_of_rot_rule (W : ThreeBoundaryWormhole)
    (R : (Fin 5 → Fin 4) → Bool)
    (hsound : ∀ (P' : FiveRegionCauchySlice) (T' : Fin 5 → SimpleCand),
      R (fun i => candTag (T' i)) = true → SimpleCyclicHolds W P' T')
    (k : ℕ) (P : FiveRegionCauchySlice) (T : Fin 5 → SimpleCand)
    (h : R (fun i => candTag (T (i + Fin.ofNat 5 k))) = true) :
    SimpleCyclicHolds W P T := by
  induction k generalizing P T with
  | zero =>
    have h0 : (fun i : Fin 5 => candTag (T (i + Fin.ofNat 5 0))) = fun i => candTag (T i) := by
      funext i; simp
    rw [h0] at h
    exact hsound P T h
  | succ k ih =>
    apply simpleCyclicHolds_of_rotate1
    apply ih (rotate1Slice P) (fun i => rotCand1 i (T (i + 1)))
    have hfun : (fun i : Fin 5 => candTag (rotCand1 (i + Fin.ofNat 5 k) (T (i + Fin.ofNat 5 k + 1)))) =
        fun i : Fin 5 => candTag (T (i + Fin.ofNat 5 (k + 1))) := by
      funext i
      rw [candTag_rotCand1]
      congr 2
      apply Fin.ext
      simp only [Fin.val_add, Fin.val_ofNat, Fin.val_one]
      omega
    rw [hfun]; exact h

/-- Master theorem on simple candidates: holds for ALL `T : Fin 5 → SimpleCand`. -/
theorem main_simple_ineq (W : ThreeBoundaryWormhole) (P : FiveRegionCauchySlice)
    (T : Fin 5 → SimpleCand) : SimpleCyclicHolds W P T := by
  have hpat : (fun i : Fin 5 => candTag (T i)) =
      patGet (candTag (T 0)) (candTag (T 1)) (candTag (T 2)) (candTag (T 3)) (candTag (T 4)) := by
    funext i; fin_cases i <;> rfl
  have hcov := all_1024_covered (candTag (T 0)) (candTag (T 1)) (candTag (T 2))
    (candTag (T 3)) (candTag (T 4))
  have hrot_eq : ∀ k : Fin 5,
      (fun i : Fin 5 => candTag (T (i + Fin.ofNat 5 k.val))) =
        rotPat k (candTag (T 0)) (candTag (T 1)) (candTag (T 2)) (candTag (T 3)) (candTag (T 4)) := by
    intro k; funext i; dsimp [rotPat]; rw [← hpat]
    congr 2; apply Fin.ext; simp
  rcases hcov with h0 | ⟨k, h1⟩ | ⟨k, h2⟩ | h02 | h03 | ⟨k, h44⟩ | ⟨k, h45⟩
  · exact sound_match0 W P T (by rwa [hpat])
  · exact simpleCyclicHolds_of_rot_rule W match1At0Valid (sound_match1At0 W) k.val P T (by rwa [hrot_eq k])
  · exact simpleCyclicHolds_of_rot_rule W match2At01Valid (sound_match2At01 W) k.val P T (by rwa [hrot_eq k])
  · apply sound_43_type02 W P T
    unfold allIn02 at h02
    simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at h02
    intro i
    fin_cases i
    · cases h : T 0 <;> simp [h, candTag] at h02 ⊢
    · cases h : T 1 <;> simp [h, candTag] at h02 ⊢
    · cases h : T 2 <;> simp [h, candTag] at h02 ⊢
    · cases h : T 3 <;> simp [h, candTag] at h02 ⊢
    · cases h : T 4 <;> simp [h, candTag] at h02 ⊢
  · apply sound_43_type03 W P T
    unfold allIn03 at h03
    simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at h03
    intro i
    fin_cases i
    · cases h : T 0 <;> simp [h, candTag] at h03 ⊢
    · cases h : T 1 <;> simp [h, candTag] at h03 ⊢
    · cases h : T 2 <;> simp [h, candTag] at h03 ⊢
    · cases h : T 3 <;> simp [h, candTag] at h03 ⊢
    · cases h : T 4 <;> simp [h, candTag] at h03 ⊢
  · exact simpleCyclicHolds_of_rot_rule W rule44At0 (sound_44At0 W) k.val P T (by rwa [hrot_eq k])
  · exact simpleCyclicHolds_of_rot_rule W rule45At0 (sound_45At0 W) k.val P T (by rwa [hrot_eq k])

end PC38Proof

/-- **Open target theorem (PC-000038, `(3,0)`-wormhole cyclic sub-question)**:
For every rotating `(3,0)` three-boundary `AdS₃ / Γ` wormhole `W` and every five-interval spacelike
Cauchy slice partition `P` of Boundary 1 into regions `A, B, C, D, E`, the covariant HRT
entanglement entropies obey the five-region cyclic inequality
`S(ABC) + S(BCD) + S(CDE) + S(DEA) + S(EAB) ≥ S(AB) + S(BC) + S(CD) + S(DE) + S(EA) + S(ABCDE)`
(`arXiv:2407.07165`, Eq. (2), Sec. 2.2.3, and Sec. 3.2). -/
theorem five_region_cyclic_hrt_three_boundary_wormhole
    (W : ThreeBoundaryWormhole)
    (P : FiveRegionCauchySlice) :
    ∃ (pairCand : Fin 5 → IntervalCandidate) (circleCand : BoundaryCircleCandidate),
      ∀ (tripleCand : Fin 5 → IntervalCandidate),
        (∑ i : Fin 5, consecutivePairArea W P i (pairCand i)) +
            circleCandidateArea W circleCand ≤
          ∑ i : Fin 5, consecutiveTripleArea W P i (tripleCand i) := by
  have hmin : ∀ i : Fin 5, ∃ c : IntervalCandidate, ∀ s : PC38Proof.SimpleCand,
      consecutivePairArea W P i c ≤
        PC38Proof.simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 2))
          (unwrappedV P i.val) (unwrappedV P (i.val + 2)) s := by
    intro i
    have hu := PC38Proof.unwrappedU_interval P (a := i.val) (b := i.val + 2) (by omega) (by omega)
    have hv := PC38Proof.unwrappedV_interval P (a := i.val) (b := i.val + 2) (by omega) (by omega)
    exact PC38Proof.exists_min_intervalCand W hu.1 hu.2 hv.1 hv.2
  refine ⟨fun i => Classical.choose (hmin i), PC38Proof.bestCircleCand W, fun tripleCand => ?_⟩
  have hred : ∀ i : Fin 5, ∃ t : PC38Proof.SimpleCand,
      PC38Proof.simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 3))
        (unwrappedV P i.val) (unwrappedV P (i.val + 3)) t ≤
        consecutiveTripleArea W P i (tripleCand i) := by
    intro i
    have hu := PC38Proof.unwrappedU_interval P (a := i.val) (b := i.val + 3) (by omega) (by omega)
    have hv := PC38Proof.unwrappedV_interval P (a := i.val) (b := i.val + 3) (by omega) (by omega)
    exact PC38Proof.reduce_intervalCandidate_to_simple W hu.1 hu.2 hv.1 hv.2 (tripleCand i)
  let T : Fin 5 → PC38Proof.SimpleCand := fun i => Classical.choose (hred i)
  have hT_le : ∀ i : Fin 5,
      PC38Proof.simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 3))
        (unwrappedV P i.val) (unwrappedV P (i.val + 3)) (T i) ≤
        consecutiveTripleArea W P i (tripleCand i) :=
    fun i => Classical.choose_spec (hred i)
  obtain ⟨Q, hQ⟩ := PC38Proof.main_simple_ineq W P T
  have hpair_le : ∑ i : Fin 5, consecutivePairArea W P i (Classical.choose (hmin i)) ≤
      ∑ i : Fin 5, PC38Proof.simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 2))
        (unwrappedV P i.val) (unwrappedV P (i.val + 2)) (Q i) :=
    Finset.sum_le_sum fun i _ => Classical.choose_spec (hmin i) (Q i)
  have htriple_le :
      ∑ i : Fin 5, PC38Proof.simpleArea W (unwrappedU P i.val) (unwrappedU P (i.val + 3))
        (unwrappedV P i.val) (unwrappedV P (i.val + 3)) (T i) ≤
      ∑ i : Fin 5, consecutiveTripleArea W P i (tripleCand i) :=
    Finset.sum_le_sum fun i _ => hT_le i
  rw [PC38Proof.circleCandidateArea_bestCircleCand]
  linarith

