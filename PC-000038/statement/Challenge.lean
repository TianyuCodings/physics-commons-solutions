import Mathlib

/-!
# Five-region cyclic HRT entropy inequality for rotating three-boundary AdS₃ wormholes (PC-000038)

This module formalizes an open, citable sub-question of **PC-000038** (*Five-region holographic
entropy inequalities for time-dependent bulks*), studied in:
- Brianna Grado-White, Guglielmo Grimaldi, Matthew Headrick, and Veronika E. Hubeny,
  *Testing holographic entropy inequalities in 2+1 dimensions*, JHEP 01 (2025) 065,
  `arXiv:2407.07165`, Eqs. (2), (17)–(22), (58)–(60), Sec. 2.2, and Sec. 3.2;
- Henry Maxfield, *Entanglement entropy in three dimensional gravity*, JHEP 04 (2015) 031,
  `arXiv:1412.0687`, Eqs. (14)–(15) and Secs. 2.3–2.4, 3.3.

In 2+1 bulk dimensions, classical vacuum solutions with negative cosmological constant satisfy
Einstein's equations with vanishing stress tensor (hence obey the null energy condition) and are
quotients `M = AdS₃ / Γ` by discrete subgroups `Γ ⊂ SL(2, ℝ) × SL(2, ℝ)`. While static states obey
all Ryu–Takayanagi (RT) entropy cone inequalities and covariant Hubeny–Rangamani–Takayanagi (HRT)
entropies have been proved to obey them for simply connected 2+1D bulks (`arXiv:1905.03787`) and
`(2,0)` cylinder wormholes with `π₁(M) ≅ ℤ` (`arXiv:2407.07165`, Sec. 3.1), the covariant five-region
inequalities remain open for multiply connected spacetimes with non-abelian free fundamental group
`π₁(M) ≅ F₂`, beginning with the rotating three-boundary genus-zero `(3,0)` wormhole.

We formalize the exact group-theoretic HRT entanglement entropy on Boundary 1 of a general rotating
`(3,0)` wormhole with six positive horizon moduli `(l1L, l2L, l3L, l1R, l2R, l3R)` and state the
five-region cyclic (dihedral) HRT inequality
`S(ABC) + S(BCD) + S(CDE) + S(DEA) + S(EAB) ≥ S(AB) + S(BC) + S(CD) + S(DE) + S(EA) + S(ABCDE)`
for arbitrary five-interval spacelike Cauchy partitions of the first asymptotic boundary circle.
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
  sorry
