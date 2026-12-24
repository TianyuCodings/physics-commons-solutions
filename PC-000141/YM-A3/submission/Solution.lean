import Mathlib

/-!
# YM-A3 · Gibbs subsequences at fixed spacing

Physics Commons, Yang–Mills roadmap, node YM-A3
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). At fixed spacing and coupling, for a compact matrix group and
finite-range Wilson specification, prove existence of local weak subsequential limits of
exhausting free boxes or periodically identified boxes with every period tending to infinity, and
that each limit satisfies the DLR specification.

Formal model used here.
* The lattice is `ℤ^d` (`Site d = Fin d → ℤ`). A link `(x, i)` goes from `x` to `x + e_i`; a
  plaquette `(x, i, j)` with `i < j` has boundary path `(x,i)`, `(x+e_i, j)`, `(x+e_j, i)⁻¹`,
  `(x, j)⁻¹`. Configurations are `Link d → G` with the product topology and product σ-algebra.
* The gauge group is any second-countable compact Hausdorff group `G` (this covers every compact
  matrix group) with Haar probability measure `μ` and a continuous unitary representation
  `ρ : G →* unitaryGroup (Fin n) ℂ`; the coupling `b` is any real number.
* Wilson specification: for a finite set of links `Λ` and boundary condition `ω`, `γ_Λ(ω, ·)`
  resamples the links in `Λ` from `Z_Λ(ω)⁻¹ exp(b ∑_{p touches Λ} Re tr ρ(U_p)) ∏_{e∈Λ} dμ(U_e)`
  and keeps `ω` off `Λ`. A measure `ν` is DLR if `∫ γ_Λ(ω, A) dν(ω) = ν(A)` for every finite `Λ`
  and measurable `A`.
* Free boxes: the links of `[-L, L]^d`, with the Wilson weight of the plaquettes inside the box
  and product Haar measure on the box links; links outside the box are set to `1` (they play no
  role in local limits).
* Periodic boxes: periods `N : Fin d → ℕ`; the torus links are the links based in the
  fundamental domain `∏_i [0, N_i)`, the configuration is extended periodically to `ℤ^d`, and the
  weight is the Wilson weight of the plaquettes based in the fundamental domain.
* "Local weak convergence": convergence of `∫ f` for every bounded continuous `f` on the
  configuration space. On this compact space it is equivalent to convergence for continuous local
  tests.

Targets: `free_gibbs_limits`, `periodic_gibbs_limits`.
-/

open MeasureTheory Filter Topology BoundedContinuousFunction

namespace YMA3

/-- Sites of `ℤ^d`. -/
abbrev Site (d : ℕ) := Fin d → ℤ

/-- Links `(x, i)`, from `x` to `x + e_i`. -/
abbrev Link (d : ℕ) := Site d × Fin d

/-- The unit vector `e_i`. -/
def unitVec {d : ℕ} (i : Fin d) : Site d := Pi.single i 1

/-- Plaquettes `(x, i, j)` with `i < j`. -/
abbrev Plaq (d : ℕ) := {p : Site d × Fin d × Fin d // p.2.1 < p.2.2}

/-- Boundary path of the plaquette `(x, i, j)`. -/
def plaqPath {d : ℕ} (p : Plaq d) : List (Link d × Bool) :=
  [((p.1.1, p.1.2.1), true), ((p.1.1 + unitVec p.1.2.1, p.1.2.2), true),
    ((p.1.1 + unitVec p.1.2.2, p.1.2.1), false), ((p.1.1, p.1.2.2), false)]

variable {d : ℕ} {G : Type*} [Group G] {n : ℕ}

/-- Parallel transport along a path: the ordered product of `U e` (along) or `(U e)⁻¹`
(against), first step on the left. -/
def holonomy (U : Link d → G) : List (Link d × Bool) → G
  | [] => 1
  | s :: l => (if s.2 then U s.1 else (U s.1)⁻¹) * holonomy U l

/-- `Re tr ρ(U_p)` for the plaquette `p`. -/
noncomputable def plaqTerm (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (U : Link d → G)
    (p : Plaq d) : ℝ :=
  (Matrix.trace ((ρ (holonomy U (plaqPath p)) : Matrix (Fin n) (Fin n) ℂ))).re

/-- Plaquettes having a link in `Λ`. -/
def Touches (Λ : Finset (Link d)) (p : Plaq d) : Prop := ∃ s ∈ plaqPath p, s.1 ∈ Λ

/-- The local Wilson energy `∑_{p touches Λ} Re tr ρ(U_p)` (a finite sum). -/
noncomputable def localEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (Λ : Finset (Link d))
    (U : Link d → G) : ℝ :=
  ∑ᶠ p ∈ {p : Plaq d | Touches Λ p}, plaqTerm ρ U p

/-- Replace the links in `Λ` of `ω` by `u`. -/
def glue (Λ : Finset (Link d)) (u : Λ → G) (ω : Link d → G) : Link d → G :=
  fun e => if h : e ∈ Λ then u ⟨e, h⟩ else ω e

variable [MeasurableSpace G]

/-- The local partition function `Z_Λ(ω)`. -/
noncomputable def localZ (μ : Measure G) (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ)
    (Λ : Finset (Link d)) (ω : Link d → G) : ℝ :=
  ∫ u, Real.exp (b * localEnergy ρ Λ (glue Λ u ω)) ∂(Measure.pi fun _ : Λ => μ)

/-- The Wilson specification kernel `γ_Λ(ω, ·)`. -/
noncomputable def wilsonSpec (μ : Measure G) (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ)
    (Λ : Finset (Link d)) (ω : Link d → G) : Measure (Link d → G) :=
  Measure.map (fun u => glue Λ u ω)
    ((Measure.pi fun _ : Λ => μ).withDensity fun u =>
      ENNReal.ofReal (Real.exp (b * localEnergy ρ Λ (glue Λ u ω)) / localZ μ ρ b Λ ω))

/-- The DLR equations for the Wilson specification. -/
def IsDLR (μ : Measure G) (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (b : ℝ)
    (ν : Measure (Link d → G)) : Prop :=
  ∀ (Λ : Finset (Link d)) (A : Set (Link d → G)), MeasurableSet A →
    ∫⁻ ω, wilsonSpec μ ρ b Λ ω A ∂ν = ν A

/-- The sites of the box `[-L, L]^d`. -/
def boxSites (d L : ℕ) : Finset (Site d) := Fintype.piFinset fun _ => Finset.Icc (-(L : ℤ)) L

/-- The links with both endpoints in `[-L, L]^d`. -/
def boxLinks (d L : ℕ) : Finset (Link d) :=
  (boxSites d L ×ˢ Finset.univ).filter fun e => e.1 + unitVec e.2 ∈ boxSites d L

/-- Extend a box configuration by `1` outside the box. -/
def extendOne {Λ : Finset (Link d)} (u : Λ → G) : Link d → G :=
  fun e => if h : e ∈ Λ then u ⟨e, h⟩ else 1

/-- Wilson energy of the plaquettes inside the box. -/
noncomputable def boxEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (L : ℕ) (U : Link d → G) :
    ℝ :=
  ∑ᶠ p ∈ {p : Plaq d | ∀ s ∈ plaqPath p, s.1 ∈ boxLinks d L}, plaqTerm ρ U p

/-- The free-box Wilson measure on `[-L, L]^d`, as a measure on configurations of `ℤ^d`. -/
noncomputable def freeMeasure (d : ℕ) (μ : Measure G) (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (b : ℝ) (L : ℕ) : Measure (Link d → G) :=
  Measure.map (fun u : boxLinks d L → G => extendOne u)
    ((Measure.pi fun _ : boxLinks d L => μ).withDensity fun u =>
      ENNReal.ofReal (Real.exp (b * boxEnergy ρ L (extendOne u)) /
        ∫ u', Real.exp (b * boxEnergy ρ L (extendOne u')) ∂(Measure.pi fun _ : boxLinks d L => μ)))

/-- The fundamental domain `∏_i [0, N_i)` of the periods `N`. -/
def torusSites (N : Fin d → ℕ) : Finset (Site d) :=
  Fintype.piFinset fun i => Finset.Ico (0 : ℤ) (N i)

/-- The torus links: links based in the fundamental domain. -/
def torusLinks (N : Fin d → ℕ) : Finset (Link d) := torusSites N ×ˢ Finset.univ

/-- Reduce a site modulo the periods. -/
def wrap (N : Fin d → ℕ) (x : Site d) : Site d := fun i => x i % (N i : ℤ)

/-- The periodic extension to `ℤ^d` of a torus configuration. -/
def periodicExtend {N : Fin d → ℕ} (u : torusLinks N → G) : Link d → G :=
  fun e => if h : (wrap N e.1, e.2) ∈ torusLinks N then u ⟨(wrap N e.1, e.2), h⟩ else 1

/-- Wilson energy of the plaquettes based in the fundamental domain. -/
noncomputable def torusEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (N : Fin d → ℕ)
    (U : Link d → G) : ℝ :=
  ∑ᶠ p ∈ {p : Plaq d | p.1.1 ∈ torusSites N}, plaqTerm ρ U p

/-- The periodic Wilson measure with periods `N`, extended periodically to `ℤ^d`. -/
noncomputable def periodicMeasure (μ : Measure G) (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (b : ℝ) (N : Fin d → ℕ) : Measure (Link d → G) :=
  Measure.map (fun u : torusLinks N → G => periodicExtend u)
    ((Measure.pi fun _ : torusLinks N => μ).withDensity fun u =>
      ENNReal.ofReal (Real.exp (b * torusEnergy ρ N (periodicExtend u)) /
        ∫ u', Real.exp (b * torusEnergy ρ N (periodicExtend u'))
          ∂(Measure.pi fun _ : torusLinks N => μ)))

/-- `ν` is a weak limit of the sequence `νs`. -/
def IsWeakLimit [TopologicalSpace G] (νs : ℕ → Measure (Link d → G)) (ν : Measure (Link d → G)) :
    Prop :=
  ∀ f : (Link d → G) →ᵇ ℝ, Tendsto (fun k => ∫ ω, f ω ∂(νs k)) atTop (𝓝 (∫ ω, f ω ∂ν))

variable [TopologicalSpace G] [IsTopologicalGroup G] [CompactSpace G] [T2Space G]
  [SecondCountableTopology G] [BorelSpace G]

section Helpers

set_option linter.unusedSectionVars false

/-! ### Part 1: Weak compactness on `Link d → G` -/

private lemma exists_weakLimit_subseq (νs : ℕ → Measure (Link d → G))
    (hprob : ∀ k, IsProbabilityMeasure (νs k)) :
    ∃ φ : ℕ → ℕ, StrictMono φ ∧ ∃ ν : Measure (Link d → G), IsProbabilityMeasure ν ∧
      IsWeakLimit (fun k => νs (φ k)) ν := by
  let ps : ℕ → ProbabilityMeasure (Link d → G) := fun k => ⟨νs k, hprob k⟩
  obtain ⟨p, -, φ, hφ, hlim⟩ :=
    (isCompact_univ : IsCompact (Set.univ : Set (ProbabilityMeasure (Link d → G)))).tendsto_subseq
      (fun k => Set.mem_univ (ps k))
  refine ⟨φ, hφ, (p : Measure (Link d → G)), p.prop, ?_⟩
  rw [ProbabilityMeasure.tendsto_iff_forall_integral_tendsto] at hlim
  exact hlim

/-! ### Part 2: Finiteness of plaquette sets and continuity -/

private lemma finite_plaq_of_site_finite {S : Set (Site d)} (hS : S.Finite) :
    {p : Plaq d | p.1.1 ∈ S}.Finite := by
  have hprod : (S ×ˢ (Set.univ : Set (Fin d × Fin d))).Finite :=
    hS.prod Set.finite_univ
  refine (hprod.preimage Subtype.val_injective.injOn).subset ?_
  intro p hp
  exact ⟨hp, trivial⟩

private lemma finite_plaq_touches (Λ : Finset (Link d)) :
    {p : Plaq d | Touches Λ p}.Finite := by
  let S0 : Finset (Site d) := Λ.image Prod.fst
  let S : Finset (Site d) := S0 ∪ S0.biUnion fun y => Finset.univ.image fun k => y - unitVec k
  refine (finite_plaq_of_site_finite S.finite_toSet).subset ?_
  rintro ⟨⟨x, i, j⟩, hij⟩ ⟨s, hs, hsΛ⟩
  simp only [plaqPath, List.mem_cons, List.not_mem_nil, or_false] at hs
  have hxS0 : ∀ y, (y, i) ∈ Λ ∨ (y, j) ∈ Λ → y ∈ S0 := by
    rintro y (h | h) <;> exact Finset.mem_image.mpr ⟨_, h, rfl⟩
  simp only [Set.mem_ofPred_eq, Finset.mem_coe, S, Finset.mem_union, Finset.mem_biUnion,
    Finset.mem_image, Finset.mem_univ, true_and]
  rcases hs with rfl | rfl | rfl | rfl
  · left; exact hxS0 x (Or.inl hsΛ)
  · right; refine ⟨x + unitVec i, hxS0 _ (Or.inr hsΛ), i, by simp⟩
  · right; refine ⟨x + unitVec j, hxS0 _ (Or.inl hsΛ), j, by simp⟩
  · left; exact hxS0 x (Or.inr hsΛ)

private lemma finite_plaq_box (L : ℕ) :
    {p : Plaq d | ∀ s ∈ plaqPath p, s.1 ∈ boxLinks d L}.Finite := by
  refine (finite_plaq_of_site_finite (boxSites d L).finite_toSet).subset ?_
  intro p hp
  have h1 : (p.1.1, p.1.2.1) ∈ boxLinks d L := hp ((p.1.1, p.1.2.1), true) (by simp [plaqPath])
  simp only [boxLinks, Finset.mem_filter, Finset.mem_product, Finset.mem_univ, and_true] at h1
  exact h1.1

private lemma finite_plaq_torus (N : Fin d → ℕ) :
    {p : Plaq d | p.1.1 ∈ torusSites N}.Finite :=
  finite_plaq_of_site_finite (torusSites N).finite_toSet

private lemma holonomy_congr {U₁ U₂ : Link d → G} {l : List (Link d × Bool)}
    (h : ∀ s ∈ l, U₁ s.1 = U₂ s.1) : holonomy U₁ l = holonomy U₂ l := by
  induction l with
  | nil => rfl
  | cons s tl ih =>
    simp only [holonomy]
    have hs : U₁ s.1 = U₂ s.1 := h s (List.mem_cons_self ..)
    have htl : holonomy U₁ tl = holonomy U₂ tl := ih fun t ht => h t (List.mem_cons_of_mem _ ht)
    rw [hs, htl]

private lemma plaqTerm_congr (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    {U₁ U₂ : Link d → G} {p : Plaq d}
    (h : ∀ s ∈ plaqPath p, U₁ s.1 = U₂ s.1) : plaqTerm ρ U₁ p = plaqTerm ρ U₂ p := by
  simp only [plaqTerm, holonomy_congr h]

private lemma continuous_holonomy (l : List (Link d × Bool)) :
    Continuous (fun U : Link d → G => holonomy U l) := by
  induction l with
  | nil => exact continuous_const
  | cons s tl ih =>
    simp only [holonomy]
    refine Continuous.mul ?_ ih
    cases s.2
    · exact continuous_inv.comp (continuous_apply s.1)
    · exact continuous_apply s.1

private lemma continuous_plaqTerm (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (p : Plaq d) :
    Continuous (fun U : Link d → G => plaqTerm ρ U p) := by
  unfold plaqTerm
  have h1 : Continuous fun U : Link d → G =>
      (ρ (holonomy U (plaqPath p)) : Matrix (Fin n) (Fin n) ℂ) :=
    hρ.comp (continuous_holonomy (plaqPath p))
  have h2 : Continuous fun M : Matrix (Fin n) (Fin n) ℂ => (Matrix.trace M).re := by
    unfold Matrix.trace Matrix.diag
    exact Complex.continuous_re.comp <| continuous_finsetSum _ fun i _ =>
      (continuous_apply i).comp (continuous_apply i)
  exact h2.comp h1

private lemma continuous_finsum_plaq (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ))
    {S : Set (Plaq d)} (hS : S.Finite) :
    Continuous (fun U : Link d → G => ∑ᶠ p ∈ S, plaqTerm ρ U p) := by
  have heq : (fun U : Link d → G => ∑ᶠ p ∈ S, plaqTerm ρ U p) =
      fun U => ∑ p ∈ hS.toFinset, plaqTerm ρ U p := by
    ext U
    rw [finsum_mem_eq_finite_toFinset_sum _ hS]
  rw [heq]
  exact continuous_finsetSum _ fun p _ => continuous_plaqTerm ρ hρ p

private lemma continuous_localEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (Λ : Finset (Link d)) :
    Continuous (localEnergy ρ Λ) :=
  continuous_finsum_plaq ρ hρ (finite_plaq_touches Λ)

private lemma continuous_boxEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (L : ℕ) :
    Continuous (boxEnergy (d := d) ρ L) :=
  continuous_finsum_plaq ρ hρ (finite_plaq_box L)

private lemma continuous_torusEnergy (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (N : Fin d → ℕ) :
    Continuous (torusEnergy ρ N) :=
  continuous_finsum_plaq ρ hρ (finite_plaq_torus N)

private lemma continuous_glue (Λ : Finset (Link d)) :
    Continuous (fun p : (Λ → G) × (Link d → G) => glue Λ p.1 p.2) := by
  refine continuous_pi fun e => ?_
  simp only [glue]
  split_ifs with h
  · exact (continuous_apply (⟨e, h⟩ : Λ)).comp continuous_fst
  · exact (continuous_apply e).comp continuous_snd

private lemma continuous_extendOne (Λ : Finset (Link d)) :
    Continuous (fun u : Λ → G => extendOne u) := by
  refine continuous_pi fun e => ?_
  simp only [extendOne]
  split_ifs with h
  · exact continuous_apply (⟨e, h⟩ : Λ)
  · exact continuous_const

private lemma continuous_periodicExtend (N : Fin d → ℕ) :
    Continuous (fun u : torusLinks N → G => periodicExtend u) := by
  refine continuous_pi fun e => ?_
  simp only [periodicExtend]
  split_ifs with h
  · exact continuous_apply (⟨(wrap N e.1, e.2), h⟩ : torusLinks N)
  · exact continuous_const

/-! ### Part 3: Generic Gibbs measures, probability normalization, and integrals -/

private lemma integral_exp_pos {α : Type*} [TopologicalSpace α] [CompactSpace α]
    [MeasurableSpace α] [BorelSpace α] [Nonempty α]
    (m : Measure α) [IsProbabilityMeasure m] {g : α → ℝ} (hg : Continuous g) :
    0 < ∫ x, Real.exp (g x) ∂m := by
  obtain ⟨x₀, -, hx₀⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty hg.continuousOn
  have hle : ∀ x, Real.exp (g x₀) ≤ Real.exp (g x) := fun x =>
    Real.exp_le_exp.mpr (hx₀ (Set.mem_univ x))
  have hint : Integrable (fun x => Real.exp (g x)) m :=
    (Real.continuous_exp.comp hg).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  calc
    0 < Real.exp (g x₀) := Real.exp_pos _
    _ = ∫ _, Real.exp (g x₀) ∂m := by simp
    _ ≤ ∫ x, Real.exp (g x) ∂m := integral_mono (integrable_const _) hint hle

private noncomputable def gibbsMeasure (μ : Measure G) (B : Finset (Link d))
    (ext : (B → G) → (Link d → G)) (E : (Link d → G) → ℝ) (b : ℝ) : Measure (Link d → G) :=
  Measure.map ext
    ((Measure.pi fun _ : B => μ).withDensity fun u =>
      ENNReal.ofReal (Real.exp (b * E (ext u)) /
        ∫ u', Real.exp (b * E (ext u')) ∂(Measure.pi fun _ : B => μ)))

private lemma isProbabilityMeasure_gibbs (μ : Measure G) [IsProbabilityMeasure μ]
    (B : Finset (Link d)) (ext : (B → G) → (Link d → G)) (hext : Continuous ext)
    (E : (Link d → G) → ℝ) (hE : Continuous E) (b : ℝ) :
    IsProbabilityMeasure (gibbsMeasure μ B ext E b) := by
  let m : Measure (B → G) := Measure.pi fun _ : B => μ
  have : Nonempty (B → G) := ⟨fun _ => 1⟩
  have hcont : Continuous fun u : B → G => Real.exp (b * E (ext u)) :=
    Real.continuous_exp.comp (continuous_const.mul (hE.comp hext))
  have hZpos : 0 < ∫ u', Real.exp (b * E (ext u')) ∂m :=
    integral_exp_pos m (continuous_const.mul (hE.comp hext))
  have hint : Integrable (fun u => Real.exp (b * E (ext u))) m :=
    hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hprob_wd : IsProbabilityMeasure
      (m.withDensity fun u => ENNReal.ofReal
        (Real.exp (b * E (ext u)) / ∫ u', Real.exp (b * E (ext u')) ∂m)) := by
    constructor
    rw [withDensity_apply _ MeasurableSet.univ, Measure.restrict_univ]
    have hnn : ∀ u, 0 ≤ Real.exp (b * E (ext u)) / ∫ u', Real.exp (b * E (ext u')) ∂m :=
      fun u => div_nonneg (Real.exp_nonneg _) hZpos.le
    rw [← ofReal_integral_eq_lintegral_ofReal (hint.div_const _) (Eventually.of_forall hnn)]
    rw [integral_div, div_self hZpos.ne', ENNReal.ofReal_one]
  constructor
  unfold gibbsMeasure
  rw [Measure.map_apply hext.measurable MeasurableSet.univ, Set.preimage_univ]
  exact hprob_wd.measure_univ

private lemma integral_gibbs (μ : Measure G) [IsProbabilityMeasure μ]
    (B : Finset (Link d)) (ext : (B → G) → (Link d → G)) (hext : Continuous ext)
    (E : (Link d → G) → ℝ) (hE : Continuous E) (b : ℝ) (f : (Link d → G) →ᵇ ℝ) :
    ∫ ω, f ω ∂(gibbsMeasure μ B ext E b) =
      (∫ u, Real.exp (b * E (ext u)) * f (ext u) ∂(Measure.pi fun _ : B => μ)) /
        ∫ u', Real.exp (b * E (ext u')) ∂(Measure.pi fun _ : B => μ) := by
  let m : Measure (B → G) := Measure.pi fun _ : B => μ
  have : Nonempty (B → G) := ⟨fun _ => 1⟩
  have hcont : Continuous fun u : B → G => Real.exp (b * E (ext u)) :=
    Real.continuous_exp.comp (continuous_const.mul (hE.comp hext))
  have hZpos : 0 < ∫ u', Real.exp (b * E (ext u')) ∂m :=
    integral_exp_pos m (continuous_const.mul (hE.comp hext))
  have hdens_meas : Measurable fun u : B → G =>
      ENNReal.ofReal (Real.exp (b * E (ext u)) / ∫ u', Real.exp (b * E (ext u')) ∂m) :=
    (ENNReal.continuous_ofReal.comp (hcont.div_const _)).measurable
  unfold gibbsMeasure
  rw [integral_map hext.measurable.aemeasurable f.continuous.aestronglyMeasurable]
  rw [integral_withDensity_eq_integral_toReal_smul hdens_meas
    (Eventually.of_forall fun _ => ENNReal.ofReal_lt_top)]
  have hpoint : (fun u => (ENNReal.ofReal
      (Real.exp (b * E (ext u)) / ∫ u', Real.exp (b * E (ext u')) ∂m)).toReal • f (ext u)) =
      fun u => (Real.exp (b * E (ext u)) * f (ext u)) / ∫ u', Real.exp (b * E (ext u')) ∂m := by
    ext u
    rw [ENNReal.toReal_ofReal (div_nonneg (Real.exp_nonneg _) hZpos.le), smul_eq_mul,
      div_mul_eq_mul_div]
  rw [hpoint, integral_div]

private lemma isProbabilityMeasure_freeMeasure (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ) (L : ℕ) :
    IsProbabilityMeasure (freeMeasure d μ ρ b L) :=
  isProbabilityMeasure_gibbs μ (boxLinks d L) extendOne (continuous_extendOne _)
    (boxEnergy ρ L) (continuous_boxEnergy ρ hρ L) b

private lemma isProbabilityMeasure_periodicMeasure (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ) (N : Fin d → ℕ) :
    IsProbabilityMeasure (periodicMeasure μ ρ b N) :=
  isProbabilityMeasure_gibbs μ (torusLinks N) periodicExtend (continuous_periodicExtend N)
    (torusEnergy ρ N) (continuous_torusEnergy ρ hρ N) b

private lemma isProbabilityMeasure_wilsonSpec (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ω : Link d → G) :
    IsProbabilityMeasure (wilsonSpec μ ρ b Λ ω) :=
  isProbabilityMeasure_gibbs μ Λ (fun u => glue Λ u ω)
    ((continuous_glue Λ).comp (continuous_id.prodMk continuous_const))
    (localEnergy ρ Λ) (continuous_localEnergy ρ hρ Λ) b

private lemma integral_wilsonSpec (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ω : Link d → G) (f : (Link d → G) →ᵇ ℝ) :
    ∫ ω', f ω' ∂(wilsonSpec μ ρ b Λ ω) =
      (∫ u, Real.exp (b * localEnergy ρ Λ (glue Λ u ω)) * f (glue Λ u ω)
          ∂(Measure.pi fun _ : Λ => μ)) /
        localZ μ ρ b Λ ω :=
  integral_gibbs μ Λ (fun u => glue Λ u ω)
    ((continuous_glue Λ).comp (continuous_id.prodMk continuous_const))
    (localEnergy ρ Λ) (continuous_localEnergy ρ hρ Λ) b f

/-! ### Part 4: Feller property, measurability, and DLR criterion via local tests -/

private lemma continuous_parametric_integral {α β : Type*} [TopologicalSpace α]
    [FirstCountableTopology α] [TopologicalSpace β] [CompactSpace α] [CompactSpace β]
    [MeasurableSpace β] [BorelSpace β] (m : Measure β) [IsFiniteMeasure m]
    {F : α → β → ℝ} (hF : Continuous (Function.uncurry F)) :
    Continuous (fun a => ∫ b, F a b ∂m) := by
  obtain ⟨C, hC⟩ : ∃ C : ℝ, ∀ p : α × β, ‖F p.1 p.2‖ ≤ C := by
    have hcomp : IsCompact (Set.range (fun p : α × β => ‖F p.1 p.2‖)) := by
      rw [← Set.image_univ]
      exact isCompact_univ.image hF.norm
    obtain ⟨C, hC⟩ := hcomp.isBounded.subset_closedBall 0
    refine ⟨C, fun p => ?_⟩
    have hp := hC ⟨p, rfl⟩
    rw [Metric.mem_closedBall, dist_zero_right, Real.norm_of_nonneg (norm_nonneg _)] at hp
    exact hp
  refine continuous_of_dominated (bound := fun _ => C) ?_ ?_ (integrable_const C) ?_
  · intro a
    exact (hF.comp (continuous_const.prodMk continuous_id)).aestronglyMeasurable
  · intro a
    exact Eventually.of_forall fun b => hC (a, b)
  · exact Eventually.of_forall fun b => hF.comp (continuous_id.prodMk continuous_const)

private lemma continuous_localZ (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) : Continuous (localZ μ ρ b Λ) := by
  refine continuous_parametric_integral (Measure.pi fun _ : Λ => μ) ?_
  have h1 : Continuous fun p : (Link d → G) × (Λ → G) => glue Λ p.2 p.1 :=
    (continuous_glue Λ).comp continuous_swap
  exact Real.continuous_exp.comp (continuous_const.mul ((continuous_localEnergy ρ hρ Λ).comp h1))

private lemma localZ_pos (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ω : Link d → G) : 0 < localZ μ ρ b Λ ω := by
  have : Nonempty (Λ → G) := ⟨fun _ => 1⟩
  refine integral_exp_pos (Measure.pi fun _ : Λ => μ) ?_
  exact continuous_const.mul ((continuous_localEnergy ρ hρ Λ).comp
    ((continuous_glue Λ).comp (continuous_id.prodMk continuous_const)))

private noncomputable def wilsonOp (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ) : (Link d → G) →ᵇ ℝ :=
  BoundedContinuousFunction.mkOfCompact
    ⟨fun ω => ∫ ω', f ω' ∂(wilsonSpec μ ρ b Λ ω), by
      have heq : (fun ω => ∫ ω', f ω' ∂(wilsonSpec μ ρ b Λ ω)) =
          fun ω => (∫ u, Real.exp (b * localEnergy ρ Λ (glue Λ u ω)) * f (glue Λ u ω)
            ∂(Measure.pi fun _ : Λ => μ)) / localZ μ ρ b Λ ω := by
        ext ω
        exact integral_wilsonSpec μ ρ hρ b Λ ω f
      rw [heq]
      refine Continuous.div ?_ (continuous_localZ μ ρ hρ b Λ)
        (fun ω => (localZ_pos μ ρ hρ b Λ ω).ne')
      refine continuous_parametric_integral (Measure.pi fun _ : Λ => μ) ?_
      have h1 : Continuous fun p : (Link d → G) × (Λ → G) => glue Λ p.2 p.1 :=
        (continuous_glue Λ).comp continuous_swap
      exact (Real.continuous_exp.comp
        (continuous_const.mul ((continuous_localEnergy ρ hρ Λ).comp h1))).mul (f.continuous.comp h1)⟩

private lemma wilsonOp_apply (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ) (ω : Link d → G) :
    wilsonOp μ ρ hρ b Λ f ω = ∫ ω', f ω' ∂(wilsonSpec μ ρ b Λ ω) := rfl

private lemma measurable_wilsonSpec (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) : Measurable (wilsonSpec μ ρ b Λ) := by
  refine Measure.measurable_of_measurable_coe _ fun s hs => ?_
  let m : Measure (Λ → G) := Measure.pi fun _ : Λ => μ
  have heq : (fun ω => wilsonSpec μ ρ b Λ ω s) = fun ω =>
      ∫⁻ u, (s.indicator (fun _ => (1 : ENNReal)) (glue Λ u ω)) *
        ENNReal.ofReal (Real.exp (b * localEnergy ρ Λ (glue Λ u ω)) / localZ μ ρ b Λ ω) ∂m := by
    ext ω
    unfold wilsonSpec
    have hglue : Measurable fun u : Λ → G => glue Λ u ω :=
      ((continuous_glue Λ).comp (continuous_id.prodMk continuous_const)).measurable
    rw [Measure.map_apply hglue hs, withDensity_apply _ (hglue hs)]
    rw [← lintegral_indicator (hglue hs)]
    congr 1; ext u
    by_cases hu : glue Λ u ω ∈ s <;> simp [Set.indicator, hu]
  rw [heq]
  have h1 : Measurable fun p : (Link d → G) × (Λ → G) => glue Λ p.2 p.1 :=
    ((continuous_glue Λ).comp continuous_swap).measurable
  have h2 : Measurable fun p : (Link d → G) × (Λ → G) =>
      s.indicator (fun _ => (1 : ENNReal)) (glue Λ p.2 p.1) :=
    (measurable_const.indicator hs).comp h1
  have h3 : Continuous fun p : (Link d → G) × (Λ → G) =>
      Real.exp (b * localEnergy ρ Λ (glue Λ p.2 p.1)) / localZ μ ρ b Λ p.1 :=
    (Real.continuous_exp.comp
      (continuous_const.mul ((continuous_localEnergy ρ hρ Λ).comp
        ((continuous_glue Λ).comp continuous_swap)))).div
      ((continuous_localZ μ ρ hρ b Λ).comp continuous_fst)
      (fun p => (localZ_pos μ ρ hρ b Λ p.1).ne')
  have hjoint : Measurable fun p : (Link d → G) × (Λ → G) =>
      s.indicator (fun _ => (1 : ENNReal)) (glue Λ p.2 p.1) *
        ENNReal.ofReal (Real.exp (b * localEnergy ρ Λ (glue Λ p.2 p.1)) / localZ μ ρ b Λ p.1) :=
    h2.mul (ENNReal.continuous_ofReal.comp h3).measurable
  exact hjoint.lintegral_prod_right'

private lemma isProbabilityMeasure_bind_wilsonSpec (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ν : Measure (Link d → G)) [IsProbabilityMeasure ν] :
    IsProbabilityMeasure (ν.bind (wilsonSpec μ ρ b Λ)) := by
  constructor
  rw [Measure.bind_apply MeasurableSet.univ (measurable_wilsonSpec μ ρ hρ b Λ).aemeasurable]
  have h1 : ∀ ω, wilsonSpec μ ρ b Λ ω Set.univ = 1 := fun ω => by
    have := isProbabilityMeasure_wilsonSpec μ ρ hρ b Λ ω
    exact measure_univ
  simp [h1]

private lemma integral_bind_wilsonSpec_nonneg (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ν : Measure (Link d → G)) [IsProbabilityMeasure ν]
    (g : (Link d → G) →ᵇ ℝ) (hg : ∀ ω, 0 ≤ g ω) :
    ∫ ω, g ω ∂(ν.bind (wilsonSpec μ ρ b Λ)) = ∫ ω, wilsonOp μ ρ hρ b Λ g ω ∂ν := by
  have := isProbabilityMeasure_bind_wilsonSpec μ ρ hρ b Λ ν
  have hmeas := (measurable_wilsonSpec μ ρ hρ b Λ).aemeasurable (μ := ν)
  have hOp_nn : ∀ ω, 0 ≤ wilsonOp μ ρ hρ b Λ g ω := fun ω =>
    integral_nonneg hg
  have hgm : AEMeasurable (fun a => ENNReal.ofReal (g a)) (ν.bind (wilsonSpec μ ρ b Λ)) :=
    (ENNReal.continuous_ofReal.comp g.continuous).measurable.aemeasurable
  rw [integral_eq_lintegral_of_nonneg_ae (Eventually.of_forall hg)
    g.continuous.aestronglyMeasurable]
  rw [Measure.lintegral_bind hmeas hgm]
  have hinner : (fun ω => ∫⁻ ω', ENNReal.ofReal (g ω') ∂(wilsonSpec μ ρ b Λ ω)) =
      fun ω => ENNReal.ofReal (wilsonOp μ ρ hρ b Λ g ω) := by
    ext ω
    have := isProbabilityMeasure_wilsonSpec μ ρ hρ b Λ ω
    have hg_int : Integrable g (wilsonSpec μ ρ b Λ ω) :=
      g.continuous.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
    rw [← ofReal_integral_eq_lintegral_ofReal hg_int (Eventually.of_forall hg)]
    rfl
  rw [hinner, ← integral_eq_lintegral_of_nonneg_ae (Eventually.of_forall hOp_nn)
    (wilsonOp μ ρ hρ b Λ g).continuous.aestronglyMeasurable]

private lemma integral_bind_wilsonSpec (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (ν : Measure (Link d → G)) [IsProbabilityMeasure ν]
    (f : (Link d → G) →ᵇ ℝ) :
    ∫ ω, f ω ∂(ν.bind (wilsonSpec μ ρ b Λ)) = ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂ν := by
  have := isProbabilityMeasure_bind_wilsonSpec μ ρ hρ b Λ ν
  let c : (Link d → G) →ᵇ ℝ := BoundedContinuousFunction.const _ ‖f‖
  let g : (Link d → G) →ᵇ ℝ := f + c
  have hg : ∀ ω, 0 ≤ g ω := fun ω => by
    change 0 ≤ f ω + ‖f‖
    linarith [neg_le_of_abs_le (f.norm_coe_le_norm ω)]
  have h1 := integral_bind_wilsonSpec_nonneg μ ρ hρ b Λ ν g hg
  have hf_int : Integrable f (ν.bind (wilsonSpec μ ρ b Λ)) :=
    f.continuous.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have hLHS : ∫ ω, g ω ∂(ν.bind (wilsonSpec μ ρ b Λ)) =
      (∫ ω, f ω ∂(ν.bind (wilsonSpec μ ρ b Λ))) + ‖f‖ := by
    change ∫ ω, (f ω + ‖f‖) ∂(ν.bind (wilsonSpec μ ρ b Λ)) = _
    rw [integral_add hf_int (integrable_const _)]
    simp
  have hOp_eq : ∀ ω, wilsonOp μ ρ hρ b Λ g ω = wilsonOp μ ρ hρ b Λ f ω + ‖f‖ := fun ω => by
    have := isProbabilityMeasure_wilsonSpec μ ρ hρ b Λ ω
    simp only [wilsonOp_apply]
    change ∫ ω', (f ω' + ‖f‖) ∂(wilsonSpec μ ρ b Λ ω) = _
    rw [integral_add
      (f.continuous.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))
      (integrable_const _)]
    simp
  have hRHS : ∫ ω, wilsonOp μ ρ hρ b Λ g ω ∂ν = (∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂ν) + ‖f‖ := by
    simp_rw [hOp_eq]
    rw [integral_add
      ((wilsonOp μ ρ hρ b Λ f).continuous.integrable_of_hasCompactSupport
        (HasCompactSupport.of_compactSpace _))
      (integrable_const _)]
    simp
  linarith

/-- A bounded continuous function is local on `Δ` if it depends only on links in `Δ`. -/
private def IsLocal (Δ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ) : Prop :=
  ∀ ω₁ ω₂ : Link d → G, (∀ e ∈ Δ, ω₁ e = ω₂ e) → f ω₁ = f ω₂

private def localSubalgebra : StarSubalgebra ℝ ((Link d → G) →ᵇ ℝ) where
  carrier := {f | ∃ Δ : Finset (Link d), IsLocal Δ f}
  mul_mem' := by
    rintro f g ⟨Δ₁, h₁⟩ ⟨Δ₂, h₂⟩
    refine ⟨Δ₁ ∪ Δ₂, fun ω₁ ω₂ h => ?_⟩
    simp only [BoundedContinuousFunction.coe_mul, Pi.mul_apply]
    rw [h₁ ω₁ ω₂ (fun e he => h e (Finset.mem_union_left _ he)),
      h₂ ω₁ ω₂ (fun e he => h e (Finset.mem_union_right _ he))]
  add_mem' := by
    rintro f g ⟨Δ₁, h₁⟩ ⟨Δ₂, h₂⟩
    refine ⟨Δ₁ ∪ Δ₂, fun ω₁ ω₂ h => ?_⟩
    simp only [BoundedContinuousFunction.coe_add, Pi.add_apply]
    rw [h₁ ω₁ ω₂ (fun e he => h e (Finset.mem_union_left _ he)),
      h₂ ω₁ ω₂ (fun e he => h e (Finset.mem_union_right _ he))]
  algebraMap_mem' r := ⟨∅, fun _ _ _ => rfl⟩
  star_mem' := by
    rintro f ⟨Δ, h⟩
    exact ⟨Δ, h⟩

private lemma localSubalgebra_separatesPoints :
    ((localSubalgebra (d := d) (G := G)).map (toContinuousMapStarₐ ℝ)).SeparatesPoints := by
  let _ : MetricSpace G := TopologicalSpace.metrizableSpaceMetric G
  intro ω₁ ω₂ hne
  have hex : ∃ e : Link d, ω₁ e ≠ ω₂ e := by
    by_contra h
    push Not at h
    exact hne (funext h)
  obtain ⟨e, he⟩ := hex
  let f : (Link d → G) →ᵇ ℝ :=
    BoundedContinuousFunction.mkOfCompact
      ⟨fun ω => dist (ω e) (ω₁ e),
        (continuous_apply e).dist continuous_const⟩
  refine ⟨f, ?_, ?_⟩
  · refine ⟨f.toContinuousMap, ?_, rfl⟩
    refine ⟨f, ⟨({e} : Finset (Link d)), fun u₁ u₂ h => ?_⟩, rfl⟩
    have hu : u₁ e = u₂ e := h e (Finset.mem_singleton_self e)
    simp [f, hu]
  · change dist (ω₁ e) (ω₁ e) ≠ dist (ω₂ e) (ω₁ e)
    rw [dist_self]
    exact (dist_pos.mpr he.symm).ne

private lemma isDLR_of_forall_local_integral_eq (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (ν : Measure (Link d → G)) [IsProbabilityMeasure ν]
    (hloc : ∀ (Λ Δ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ), IsLocal Δ f →
      ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂ν = ∫ ω, f ω ∂ν) :
    IsDLR μ ρ b ν := by
  let _ : MetricSpace (Link d → G) := TopologicalSpace.metrizableSpaceMetric (Link d → G)
  intro Λ A hA
  have := isProbabilityMeasure_bind_wilsonSpec μ ρ hρ b Λ ν
  have hbind_eq : ν.bind (wilsonSpec μ ρ b Λ) = ν := by
    refine ext_of_forall_mem_subalgebra_integral_eq_of_pseudoEMetric_complete_countable
      (A := localSubalgebra) localSubalgebra_separatesPoints ?_
    rintro f ⟨Δ, hΔ⟩
    rw [integral_bind_wilsonSpec μ ρ hρ b Λ ν f]
    exact hloc Λ Δ f hΔ
  rw [← Measure.bind_apply hA (measurable_wilsonSpec μ ρ hρ b Λ).aemeasurable, hbind_eq]

private lemma isDLR_of_weakLimit_eventually_local (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (νs : ℕ → Measure (Link d → G)) (ν : Measure (Link d → G)) [IsProbabilityMeasure ν]
    (hlim : IsWeakLimit νs ν)
    (hev : ∀ (Λ Δ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ), IsLocal Δ f →
      ∀ᶠ k in atTop, ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(νs k) = ∫ ω, f ω ∂(νs k)) :
    IsDLR μ ρ b ν := by
  refine isDLR_of_forall_local_integral_eq μ ρ hρ b ν fun Λ Δ f hΔ => ?_
  have h1 := hlim (wilsonOp μ ρ hρ b Λ f)
  have h2 := hlim f
  exact tendsto_nhds_unique (h1.congr' (hev Λ Δ f hΔ)) h2

/-! ### Part 5: Unified finite-volume DLR identity -/

private def splitEquiv {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B) (eφ : Λ ≃ Λ_B) :
    Λ ⊕ ↥(B \ Λ_B) ≃ B where
  toFun
    | Sum.inl x => ⟨(eφ x).1, hsub (eφ x).2⟩
    | Sum.inr y => ⟨y.1, (Finset.mem_sdiff.mp y.2).1⟩
  invFun z :=
    if h : z.1 ∈ Λ_B then Sum.inl (eφ.symm ⟨z.1, h⟩)
    else Sum.inr ⟨z.1, Finset.mem_sdiff.mpr ⟨z.2, h⟩⟩
  left_inv
    | Sum.inl x => by simp
    | Sum.inr y => by
      have hnot : y.1 ∉ Λ_B := (Finset.mem_sdiff.mp y.2).2
      simp [hnot]
  right_inv z := by
    by_cases h : z.1 ∈ Λ_B
    · simp [h]
    · simp [h]

private def combineEquiv {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B) (eφ : Λ ≃ Λ_B) :
    (Λ → G) × (↥(B \ Λ_B) → G) ≃ᵐ (B → G) :=
  (MeasurableEquiv.sumPiEquivProdPi (fun _ : Λ ⊕ ↥(B \ Λ_B) => G)).symm.trans
    (MeasurableEquiv.piCongrLeft (fun _ : B => G) (splitEquiv hsub eφ))

private lemma combineEquiv_apply_mem {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B)
    (eφ : Λ ≃ Λ_B) (u : Λ → G) (v : ↥(B \ Λ_B) → G) (x : Λ) :
    combineEquiv hsub eφ (u, v) ⟨(eφ x).1, hsub (eφ x).2⟩ = u x := by
  change (Equiv.piCongrLeft (fun _ : B => G) (splitEquiv hsub eφ)
    ((MeasurableEquiv.sumPiEquivProdPi (fun _ : Λ ⊕ ↥(B \ Λ_B) => G)).symm (u, v)))
      (splitEquiv hsub eφ (Sum.inl x)) = u x
  rw [Equiv.piCongrLeft_apply_apply]
  rfl

private lemma combineEquiv_apply_not_mem {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B)
    (eφ : Λ ≃ Λ_B) (u : Λ → G) (v : ↥(B \ Λ_B) → G) (e : Link d) (heB : e ∈ B) (he : e ∉ Λ_B) :
    combineEquiv hsub eφ (u, v) ⟨e, heB⟩ = v ⟨e, Finset.mem_sdiff.mpr ⟨heB, he⟩⟩ := by
  change (Equiv.piCongrLeft (fun _ : B => G) (splitEquiv hsub eφ)
    ((MeasurableEquiv.sumPiEquivProdPi (fun _ : Λ ⊕ ↥(B \ Λ_B) => G)).symm (u, v)))
      (splitEquiv hsub eφ (Sum.inr ⟨e, Finset.mem_sdiff.mpr ⟨heB, he⟩⟩)) =
        v ⟨e, Finset.mem_sdiff.mpr ⟨heB, he⟩⟩
  rw [Equiv.piCongrLeft_apply_apply]
  rfl

private lemma continuous_combineEquiv {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B)
    (eφ : Λ ≃ Λ_B) : Continuous (combineEquiv (G := G) hsub eφ) := by
  refine continuous_pi fun ⟨e, heB⟩ => ?_
  by_cases he : e ∈ Λ_B
  · have : (fun p : (Λ → G) × (↥(B \ Λ_B) → G) => combineEquiv hsub eφ p ⟨e, heB⟩) =
        fun p => p.1 (eφ.symm ⟨e, he⟩) := by
      ext ⟨u, v⟩
      have h := combineEquiv_apply_mem hsub eφ u v (eφ.symm ⟨e, he⟩)
      simpa using h
    rw [this]
    exact (continuous_apply (eφ.symm ⟨e, he⟩)).comp continuous_fst
  · have : (fun p : (Λ → G) × (↥(B \ Λ_B) → G) => combineEquiv hsub eφ p ⟨e, heB⟩) =
        fun p => p.2 ⟨e, Finset.mem_sdiff.mpr ⟨heB, he⟩⟩ := by
      ext ⟨u, v⟩
      exact combineEquiv_apply_not_mem hsub eφ u v e heB he
    rw [this]
    exact (continuous_apply (⟨e, Finset.mem_sdiff.mpr ⟨heB, he⟩⟩ : ↥(B \ Λ_B))).comp continuous_snd

private lemma measurePreserving_combineEquiv (μ : Measure G) [IsProbabilityMeasure μ]
    {B Λ Λ_B : Finset (Link d)} (hsub : Λ_B ⊆ B) (eφ : Λ ≃ Λ_B) :
    MeasurePreserving (combineEquiv hsub eφ)
      ((Measure.pi fun _ : Λ => μ).prod (Measure.pi fun _ : ↥(B \ Λ_B) => μ))
      (Measure.pi fun _ : B => μ) :=
  (measurePreserving_piCongrLeft (fun _ : B => μ) (splitEquiv hsub eφ)).comp
    (measurePreserving_sumPiEquivProdPi_symm (fun _ : Λ ⊕ ↥(B \ Λ_B) => μ))

private lemma gibbs_dlr_eq (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (B : Finset (Link d)) (ext : (B → G) → (Link d → G)) (hext : Continuous ext)
    (E : (Link d → G) → ℝ) (hE : Continuous E)
    (Λ Λ_B : Finset (Link d)) (hsub : Λ_B ⊆ B) (eφ : Λ ≃ Λ_B)
    (f : (Link d → G) →ᵇ ℝ)
    (hf_eq : ∀ (u₁ u₂ : Λ → G) (v : ↥(B \ Λ_B) → G),
      f (glue Λ u₁ (ext (combineEquiv hsub eφ (u₂, v)))) =
        f (ext (combineEquiv hsub eφ (u₁, v))))
    (hE_split : ∃ E_rest : (↥(B \ Λ_B) → G) → ℝ, ∀ (u₁ u₂ : Λ → G) (v : ↥(B \ Λ_B) → G),
      E (ext (combineEquiv hsub eφ (u₁, v))) =
        localEnergy ρ Λ (glue Λ u₁ (ext (combineEquiv hsub eφ (u₂, v)))) + E_rest v) :
    ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(gibbsMeasure μ B ext E b) =
      ∫ ω, f ω ∂(gibbsMeasure μ B ext E b) := by
  obtain ⟨E_rest, hE_rest⟩ := hE_split
  let μ_Λ : Measure (Λ → G) := Measure.pi fun _ : Λ => μ
  let μ_R : Measure (↥(B \ Λ_B) → G) := Measure.pi fun _ : ↥(B \ Λ_B) => μ
  let μ_B : Measure (B → G) := Measure.pi fun _ : B => μ
  let comb := combineEquiv (G := G) hsub eφ
  have hcomb_cont : Continuous comb := continuous_combineEquiv hsub eφ
  have hmp : MeasurePreserving comb (μ_Λ.prod μ_R) μ_B :=
    measurePreserving_combineEquiv μ hsub eφ
  let W : (Λ → G) → (↥(B \ Λ_B) → G) → ℝ := fun u v => Real.exp (b * E (ext (comb (u, v))))
  have hW_cont : Continuous (fun p : (Λ → G) × (↥(B \ Λ_B) → G) => W p.1 p.2) :=
    Real.continuous_exp.comp (continuous_const.mul (hE.comp (hext.comp hcomb_cont)))
  let Zv : (↥(B \ Λ_B) → G) → ℝ := fun v => ∫ u, W u v ∂μ_Λ
  have hZv_pos : ∀ v, 0 < Zv v := fun v => by
    have : Nonempty (Λ → G) := ⟨fun _ => 1⟩
    exact integral_exp_pos μ_Λ
      (continuous_const.mul (hE.comp (hext.comp (hcomb_cont.comp (continuous_id.prodMk continuous_const)))))
  have hT_eval : ∀ (u₂ : Λ → G) (v : ↥(B \ Λ_B) → G),
      wilsonOp μ ρ hρ b Λ f (ext (comb (u₂, v))) =
        (∫ u₁, W u₁ v * f (ext (comb (u₁, v))) ∂μ_Λ) / Zv v := by
    intro u₂ v
    rw [wilsonOp_apply, integral_wilsonSpec μ ρ hρ b Λ _ f]
    have hlocE : ∀ u₁, Real.exp (b * localEnergy ρ Λ (glue Λ u₁ (ext (comb (u₂, v))))) =
        W u₁ v * Real.exp (-b * E_rest v) := by
      intro u₁
      have h1 : localEnergy ρ Λ (glue Λ u₁ (ext (comb (u₂, v)))) =
          E (ext (comb (u₁, v))) - E_rest v := by
        linarith [hE_rest u₁ u₂ v]
      rw [h1, mul_sub, sub_eq_add_neg, Real.exp_add, neg_mul]
    have hZeq : localZ μ ρ b Λ (ext (comb (u₂, v))) = Zv v * Real.exp (-b * E_rest v) := by
      unfold localZ
      simp_rw [hlocE]
      rw [integral_mul_const]
    have hNum : (∫ u₁, Real.exp (b * localEnergy ρ Λ (glue Λ u₁ (ext (comb (u₂, v))))) *
          f (glue Λ u₁ (ext (comb (u₂, v)))) ∂μ_Λ) =
        (∫ u₁, W u₁ v * f (ext (comb (u₁, v))) ∂μ_Λ) * Real.exp (-b * E_rest v) := by
      have hpoint : (fun u₁ => Real.exp (b * localEnergy ρ Λ (glue Λ u₁ (ext (comb (u₂, v))))) *
            f (glue Λ u₁ (ext (comb (u₂, v))))) =
          fun u₁ => (W u₁ v * f (ext (comb (u₁, v)))) * Real.exp (-b * E_rest v) := by
        ext u₁
        rw [hlocE u₁, hf_eq u₁ u₂ v]
        ring
      rw [hpoint, integral_mul_const]
    rw [hNum, hZeq, mul_div_mul_right _ _ (Real.exp_ne_zero _)]
  rw [integral_gibbs μ B ext hext E hE b (wilsonOp μ ρ hρ b Λ f),
    integral_gibbs μ B ext hext E hE b f]
  congr 1
  have hLHS_mp : ∫ u, Real.exp (b * E (ext u)) * wilsonOp μ ρ hρ b Λ f (ext u) ∂μ_B =
      ∫ p : (Λ → G) × (↥(B \ Λ_B) → G), W p.1 p.2 * wilsonOp μ ρ hρ b Λ f (ext (comb p))
        ∂(μ_Λ.prod μ_R) :=
    (hmp.integral_comp' (g := fun u => Real.exp (b * E (ext u)) *
      wilsonOp μ ρ hρ b Λ f (ext u))).symm
  have hRHS_mp : ∫ u, Real.exp (b * E (ext u)) * f (ext u) ∂μ_B =
      ∫ p : (Λ → G) × (↥(B \ Λ_B) → G), W p.1 p.2 * f (ext (comb p)) ∂(μ_Λ.prod μ_R) :=
    (hmp.integral_comp' (g := fun u => Real.exp (b * E (ext u)) * f (ext u))).symm
  rw [hLHS_mp, hRHS_mp]
  have hint1 : Integrable (fun p : (Λ → G) × (↥(B \ Λ_B) → G) =>
      W p.1 p.2 * wilsonOp μ ρ hρ b Λ f (ext (comb p))) (μ_Λ.prod μ_R) :=
    (hW_cont.mul ((wilsonOp μ ρ hρ b Λ f).continuous.comp (hext.comp hcomb_cont))).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  have hint2 : Integrable (fun p : (Λ → G) × (↥(B \ Λ_B) → G) =>
      W p.1 p.2 * f (ext (comb p))) (μ_Λ.prod μ_R) :=
    (hW_cont.mul (f.continuous.comp (hext.comp hcomb_cont))).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  rw [integral_prod_symm _ hint1, integral_prod_symm _ hint2]
  congr 1; ext v
  simp_rw [hT_eval]
  rw [integral_mul_const]
  change Zv v * ((∫ u₁, W u₁ v * f (ext (comb (u₁, v))) ∂μ_Λ) / Zv v) = _
  rw [mul_div_cancel₀ _ (hZv_pos v).ne']

/-! ### Part 6: Coordinate bounds and finite-volume DLR for free and periodic boxes -/

private def coordBound (S : Finset (Link d)) : ℕ :=
  (S.image Prod.fst).sup fun x => Finset.univ.sup fun i : Fin d => (x i).natAbs

private lemma natAbs_le_coordBound {S : Finset (Link d)} {e : Link d} (he : e ∈ S) (i : Fin d) :
    (e.1 i).natAbs ≤ coordBound S := by
  unfold coordBound
  exact le_trans (Finset.le_sup (f := fun j : Fin d => (e.1 j).natAbs) (Finset.mem_univ i))
    (Finset.le_sup (f := fun x : Site d => Finset.univ.sup fun j : Fin d => (x j).natAbs)
      (Finset.mem_image_of_mem Prod.fst he))

private lemma unitVec_natAbs_le_one (k i : Fin d) : (unitVec k i).natAbs ≤ 1 := by
  unfold unitVec
  by_cases h : i = k
  · subst h; simp
  · simp [Pi.single_eq_of_ne h]

private lemma plaq_touches_site_bound {Λ : Finset (Link d)} {p : Plaq d} (hp : Touches Λ p)
    (i : Fin d) : (p.1.1 i).natAbs ≤ coordBound Λ + 1 := by
  rcases p with ⟨⟨x, j₁, j₂⟩, hij⟩
  rcases hp with ⟨s, hs, hsΛ⟩
  simp only [plaqPath, List.mem_cons, List.not_mem_nil, or_false] at hs
  have hbound : (s.1.1 i).natAbs ≤ coordBound Λ := natAbs_le_coordBound hsΛ i
  dsimp only
  rcases hs with rfl | rfl | rfl | rfl
  · dsimp only at hbound; omega
  · dsimp only [Pi.add_apply] at hbound
    have h2 : (unitVec j₁ i).natAbs ≤ 1 := unitVec_natAbs_le_one j₁ i
    omega
  · dsimp only [Pi.add_apply] at hbound
    have h2 : (unitVec j₂ i).natAbs ≤ 1 := unitVec_natAbs_le_one j₂ i
    omega
  · dsimp only at hbound; omega

private lemma plaqPath_link_bound {p : Plaq d} {M : ℕ}
    (hp : ∀ i : Fin d, (p.1.1 i).natAbs ≤ M) {s : Link d × Bool} (hs : s ∈ plaqPath p)
    (i : Fin d) : (s.1.1 i).natAbs ≤ M + 1 := by
  rcases p with ⟨⟨x, j₁, j₂⟩, hij⟩
  simp only [plaqPath, List.mem_cons, List.not_mem_nil, or_false] at hs
  have hx : (x i).natAbs ≤ M := hp i
  rcases hs with rfl | rfl | rfl | rfl
  · dsimp only; omega
  · have h2 := unitVec_natAbs_le_one j₁ i; dsimp only [Pi.add_apply]; omega
  · have h2 := unitVec_natAbs_le_one j₂ i; dsimp only [Pi.add_apply]; omega
  · dsimp only; omega

private lemma mem_boxSites_of_natAbs_le {x : Site d} {L : ℕ}
    (hx : ∀ i : Fin d, (x i).natAbs ≤ L) : x ∈ boxSites d L := by
  unfold boxSites
  rw [Fintype.mem_piFinset]
  intro i
  rw [Finset.mem_Icc]
  have h := hx i
  omega

private lemma mem_boxLinks_of_natAbs_le {e : Link d} {L : ℕ}
    (he : ∀ i : Fin d, (e.1 i).natAbs + 1 ≤ L) : e ∈ boxLinks d L := by
  unfold boxLinks
  rw [Finset.mem_filter, Finset.mem_product]
  refine ⟨⟨mem_boxSites_of_natAbs_le fun i => by have := he i; omega, Finset.mem_univ _⟩,
    mem_boxSites_of_natAbs_le fun i => ?_⟩
  have h1 := he i
  have h2 := unitVec_natAbs_le_one e.2 i
  simp only [Pi.add_apply]
  omega

private lemma freeMeasure_dlr_eq (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ : Finset (Link d)) (L : ℕ) (hL : coordBound Λ + 3 ≤ L) (f : (Link d → G) →ᵇ ℝ) :
    ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(freeMeasure d μ ρ b L) =
      ∫ ω, f ω ∂(freeMeasure d μ ρ b L) := by
  have hsub : Λ ⊆ boxLinks d L := fun e he =>
    mem_boxLinks_of_natAbs_le fun i => by have := natAbs_le_coordBound he i; omega
  have hpt : ∀ p : Plaq d, Touches Λ p → ∀ s ∈ plaqPath p, s.1 ∈ boxLinks d L := by
    intro p hp s hs
    refine mem_boxLinks_of_natAbs_le fun i => ?_
    have h1 := plaqPath_link_bound (plaq_touches_site_bound hp) hs i
    omega
  change ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(gibbsMeasure μ (boxLinks d L) extendOne (boxEnergy ρ L) b) =
    ∫ ω, f ω ∂(gibbsMeasure μ (boxLinks d L) extendOne (boxEnergy ρ L) b)
  refine gibbs_dlr_eq μ ρ hρ b (boxLinks d L) extendOne (continuous_extendOne _)
    (boxEnergy ρ L) (continuous_boxEnergy ρ hρ L) Λ Λ hsub (Equiv.refl _) f ?_ ?_
  · intro u₁ u₂ v
    congr 1
    ext e
    simp only [glue, extendOne]
    by_cases heΛ : e ∈ Λ
    · have heB : e ∈ boxLinks d L := hsub heΛ
      simp only [heΛ, heB, dite_true]
      exact (combineEquiv_apply_mem hsub (Equiv.refl _) u₁ v ⟨e, heΛ⟩).symm
    · simp only [heΛ, dite_false]
      by_cases heB : e ∈ boxLinks d L
      · simp only [heB, dite_true]
        rw [combineEquiv_apply_not_mem hsub (Equiv.refl _) u₂ v e heB heΛ,
          combineEquiv_apply_not_mem hsub (Equiv.refl _) u₁ v e heB heΛ]
      · simp [heB]
  · let P_box := (finite_plaq_box (d := d) L).toFinset
    let P_touch := (finite_plaq_touches Λ).toFinset
    have hPsub : P_touch ⊆ P_box := by
      intro p hp
      rw [Set.Finite.mem_toFinset] at hp ⊢
      exact hpt p hp
    refine ⟨fun v => ∑ p ∈ P_box \ P_touch,
        plaqTerm ρ (extendOne (combineEquiv hsub (Equiv.refl _) (fun _ => 1, v))) p, ?_⟩
    intro u₁ u₂ v
    have hcfg : glue Λ u₁ (extendOne (combineEquiv hsub (Equiv.refl _) (u₂, v))) =
        extendOne (combineEquiv hsub (Equiv.refl _) (u₁, v)) := by
      ext e
      simp only [glue, extendOne]
      by_cases heΛ : e ∈ Λ
      · have heB : e ∈ boxLinks d L := hsub heΛ
        simp only [heΛ, heB, dite_true]
        exact (combineEquiv_apply_mem hsub (Equiv.refl _) u₁ v ⟨e, heΛ⟩).symm
      · simp only [heΛ, dite_false]
        by_cases heB : e ∈ boxLinks d L
        · simp only [heB, dite_true]
          rw [combineEquiv_apply_not_mem hsub (Equiv.refl _) u₂ v e heB heΛ,
            combineEquiv_apply_not_mem hsub (Equiv.refl _) u₁ v e heB heΛ]
        · simp [heB]
    rw [hcfg]
    unfold boxEnergy localEnergy
    rw [finsum_mem_eq_finite_toFinset_sum _ (finite_plaq_box L),
      finsum_mem_eq_finite_toFinset_sum _ (finite_plaq_touches Λ)]
    change ∑ p ∈ P_box, plaqTerm ρ (extendOne (combineEquiv hsub (Equiv.refl _) (u₁, v))) p =
      ∑ p ∈ P_touch, plaqTerm ρ (extendOne (combineEquiv hsub (Equiv.refl _) (u₁, v))) p +
        ∑ p ∈ P_box \ P_touch,
          plaqTerm ρ (extendOne (combineEquiv hsub (Equiv.refl _) (fun _ => 1, v))) p
    rw [← Finset.sum_sdiff hPsub, add_comm]
    congr 1
    refine Finset.sum_congr rfl fun p hp => ?_
    simp only [Finset.mem_sdiff, P_box, P_touch, Set.Finite.mem_toFinset, Set.mem_ofPred_eq] at hp
    refine plaqTerm_congr ρ fun s hs => ?_
    have hsnot : s.1 ∉ Λ := fun hmem => hp.2 ⟨s, hs, hmem⟩
    simp only [extendOne]
    by_cases hsB : s.1 ∈ boxLinks d L
    · simp only [hsB, dite_true]
      rw [combineEquiv_apply_not_mem hsub (Equiv.refl _) u₁ v s.1 hsB hsnot,
        combineEquiv_apply_not_mem hsub (Equiv.refl _) (fun _ => 1) v s.1 hsB hsnot]
    · simp [hsB]

/-! ### Part 7: Periodic box geometry and finite-volume DLR -/

private def wrapLink (N : Fin d → ℕ) (e : Link d) : Link d := (wrap N e.1, e.2)

private lemma wrap_mem_torusSites {N : Fin d → ℕ} (hN : ∀ i, 0 < N i) (x : Site d) :
    wrap N x ∈ torusSites N := by
  unfold torusSites wrap
  rw [Fintype.mem_piFinset]
  intro i
  rw [Finset.mem_Ico]
  have hpos : (0 : ℤ) < (N i : ℤ) := Nat.cast_pos.mpr (hN i)
  exact ⟨Int.emod_nonneg _ hpos.ne', Int.emod_lt_of_pos _ hpos⟩

private lemma wrapLink_mem_torusLinks {N : Fin d → ℕ} (hN : ∀ i, 0 < N i) (e : Link d) :
    wrapLink N e ∈ torusLinks N := by
  unfold torusLinks wrapLink
  exact Finset.mem_product.mpr ⟨wrap_mem_torusSites hN e.1, Finset.mem_univ e.2⟩

private lemma wrap_eq_self_of_mem {N : Fin d → ℕ} {x : Site d} (hx : x ∈ torusSites N) :
    wrap N x = x := by
  unfold torusSites at hx
  rw [Fintype.mem_piFinset] at hx
  ext i
  have hi := Finset.mem_Ico.mp (hx i)
  exact Int.emod_eq_of_lt hi.1 hi.2

private lemma wrap_wrap (N : Fin d → ℕ) (x : Site d) : wrap N (wrap N x) = wrap N x := by
  ext i
  exact Int.emod_emod (x i) (N i : ℤ)

private lemma wrap_add_congr {N : Fin d → ℕ} {x y : Site d} (h : wrap N x = wrap N y)
    (δ : Site d) : wrap N (x + δ) = wrap N (y + δ) := by
  ext i
  have hi : x i % (N i : ℤ) = y i % (N i : ℤ) := congrFun h i
  simp only [wrap, Pi.add_apply]
  rw [Int.add_emod, hi, ← Int.add_emod]

private lemma wrap_sub_congr {N : Fin d → ℕ} {x y : Site d} (h : wrap N x = wrap N y)
    (δ : Site d) : wrap N (x - δ) = wrap N (y - δ) := by
  ext i
  have hi : x i % (N i : ℤ) = y i % (N i : ℤ) := congrFun h i
  simp only [wrap, Pi.sub_apply]
  rw [Int.sub_emod, hi, ← Int.sub_emod]

private lemma wrap_inj_of_bound {N : Fin d → ℕ} {K : ℕ} (hN : ∀ i, 2 * K < N i)
    {x y : Site d} (hx : ∀ i, (x i).natAbs ≤ K) (hy : ∀ i, (y i).natAbs ≤ K)
    (h : wrap N x = wrap N y) : x = y := by
  ext i
  have hi : x i % (N i : ℤ) = y i % (N i : ℤ) := congrFun h i
  have hdvd : (N i : ℤ) ∣ (x i - y i) := by
    rw [Int.dvd_iff_emod_eq_zero, Int.sub_emod, hi, sub_self, Int.zero_emod]
  rcases hdvd with ⟨q, hq⟩
  have h1 : |x i| ≤ (K : ℤ) := by rw [Int.abs_eq_natAbs]; exact_mod_cast hx i
  have h2 : |y i| ≤ (K : ℤ) := by rw [Int.abs_eq_natAbs]; exact_mod_cast hy i
  have h3 : 2 * (K : ℤ) < (N i : ℤ) := by exact_mod_cast hN i
  have hlt : |x i - y i| < (N i : ℤ) := by linarith [abs_sub (x i) (y i)]
  rw [hq, abs_mul, Nat.abs_cast] at hlt
  have hNpos : (0 : ℤ) < (N i : ℤ) := by omega
  have hq_lt : |q| < 1 := by nlinarith
  have hq_nn : 0 ≤ |q| := abs_nonneg q
  have hq0 : |q| = 0 := by omega
  have : q = 0 := abs_eq_zero.mp hq0
  rw [this, mul_zero] at hq
  omega

private lemma periodicExtend_apply_of_pos {N : Fin d → ℕ} (hN : ∀ i, 0 < N i)
    (u : torusLinks N → G) (e : Link d) :
    periodicExtend u e = u ⟨wrapLink N e, wrapLink_mem_torusLinks hN e⟩ := by
  have hm : (wrap N e.1, e.2) ∈ torusLinks N := wrapLink_mem_torusLinks hN e
  simp only [periodicExtend, hm, dite_true, wrapLink]

private def wrapPlaq (N : Fin d → ℕ) (p : Plaq d) : Plaq d :=
  ⟨(wrap N p.1.1, p.1.2), p.2⟩

private lemma plaqTerm_periodicExtend_wrapPlaq {N : Fin d → ℕ} (hN : ∀ i, 0 < N i)
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ) (u : torusLinks N → G) (p : Plaq d) :
    plaqTerm ρ (periodicExtend u) (wrapPlaq N p) = plaqTerm ρ (periodicExtend u) p := by
  rcases p with ⟨⟨x, i, j⟩, hij⟩
  simp only [plaqTerm, wrapPlaq, plaqPath, holonomy, ite_true,
    periodicExtend_apply_of_pos hN, wrapLink, wrap_wrap,
    wrap_add_congr (wrap_wrap N x)]

private lemma periodicMeasure_dlr_eq (μ : Measure G) [IsProbabilityMeasure μ]
    (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (Λ Δ : Finset (Link d)) (f : (Link d → G) →ᵇ ℝ) (hfΔ : IsLocal Δ f)
    (N : Fin d → ℕ) (hN : ∀ i, 2 * (coordBound (Λ ∪ Δ) + 2) < N i) :
    ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(periodicMeasure μ ρ b N) =
      ∫ ω, f ω ∂(periodicMeasure μ ρ b N) := by
  let M := coordBound (Λ ∪ Δ)
  let K := M + 2
  have hNpos : ∀ i, 0 < N i := fun i => by have := hN i; omega
  have hboundΛ : coordBound Λ ≤ M := by
    unfold coordBound
    exact Finset.sup_mono (Finset.image_subset_image Finset.subset_union_left)
  let Λ_B : Finset (Link d) := Λ.image (wrapLink N)
  have hsub : Λ_B ⊆ torusLinks N := by
    intro e he
    rcases Finset.mem_image.mp he with ⟨e', -, rfl⟩
    exact wrapLink_mem_torusLinks hNpos e'
  have hinj_box : ∀ {e₁ e₂ : Link d},
      (∀ i, (e₁.1 i).natAbs ≤ K) → (∀ i, (e₂.1 i).natAbs ≤ K) →
      wrapLink N e₁ = wrapLink N e₂ → e₁ = e₂ := by
    intro e₁ e₂ h1 h2 heq
    have hfst : wrap N e₁.1 = wrap N e₂.1 := by simpa [wrapLink] using congrArg Prod.fst heq
    have hsnd : e₁.2 = e₂.2 := by simpa [wrapLink] using congrArg Prod.snd heq
    exact Prod.ext (wrap_inj_of_bound hN h1 h2 hfst) hsnd
  have heΛ_box : ∀ {e : Link d}, e ∈ Λ → ∀ i, (e.1 i).natAbs ≤ K := fun he i => by
    have := natAbs_le_coordBound (Finset.mem_union_left Δ he) i; omega
  have heΔ_box : ∀ {e : Link d}, e ∈ Δ → ∀ i, (e.1 i).natAbs ≤ K := fun he i => by
    have := natAbs_le_coordBound (Finset.mem_union_right Λ he) i; omega
  have hmem_iff_box : ∀ {e : Link d}, (∀ i, (e.1 i).natAbs ≤ K) →
      (wrapLink N e ∈ Λ_B ↔ e ∈ Λ) := by
    intro e he
    constructor
    · intro h
      rcases Finset.mem_image.mp h with ⟨e', he'Λ, heq⟩
      have : e' = e := hinj_box (heΛ_box he'Λ) he heq
      rwa [← this]
    · intro h
      exact Finset.mem_image_of_mem _ h
  have hφ_inj : Set.InjOn (wrapLink N) (Λ : Set (Link d)) := fun e₁ h₁ e₂ h₂ heq =>
    hinj_box (heΛ_box h₁) (heΛ_box h₂) heq
  let eφ : Λ ≃ Λ_B :=
    { toFun := fun x => ⟨wrapLink N x.1, Finset.mem_image_of_mem _ x.2⟩
      invFun := fun y =>
        ⟨Classical.choose (Finset.mem_image.mp y.2),
          (Classical.choose_spec (Finset.mem_image.mp y.2)).1⟩
      left_inv := fun x => by
        apply Subtype.ext
        have hspec := Classical.choose_spec
          (Finset.mem_image.mp (Finset.mem_image_of_mem (wrapLink N) x.2))
        exact hφ_inj hspec.1 x.2 hspec.2
      right_inv := fun y => by
        apply Subtype.ext
        exact (Classical.choose_spec (Finset.mem_image.mp y.2)).2 }
  have hagree_box : ∀ (u₁ u₂ : Λ → G) (v : ↥(torusLinks N \ Λ_B) → G) (e : Link d),
      (∀ i, (e.1 i).natAbs ≤ K) →
      glue Λ u₁ (periodicExtend (combineEquiv hsub eφ (u₂, v))) e =
        periodicExtend (combineEquiv hsub eφ (u₁, v)) e := by
    intro u₁ u₂ v e he
    simp only [glue, periodicExtend_apply_of_pos hNpos]
    by_cases heΛ : e ∈ Λ
    · simp only [heΛ, dite_true]
      exact (combineEquiv_apply_mem hsub eφ u₁ v ⟨e, heΛ⟩).symm
    · simp only [heΛ, dite_false]
      have hnot : wrapLink N e ∉ Λ_B := mt (hmem_iff_box he).mp heΛ
      rw [combineEquiv_apply_not_mem hsub eφ u₂ v _ (wrapLink_mem_torusLinks hNpos e) hnot,
        combineEquiv_apply_not_mem hsub eφ u₁ v _ (wrapLink_mem_torusLinks hNpos e) hnot]
  change ∫ ω, wilsonOp μ ρ hρ b Λ f ω ∂(gibbsMeasure μ (torusLinks N) periodicExtend (torusEnergy ρ N) b) =
    ∫ ω, f ω ∂(gibbsMeasure μ (torusLinks N) periodicExtend (torusEnergy ρ N) b)
  refine gibbs_dlr_eq μ ρ hρ b (torusLinks N) periodicExtend (continuous_periodicExtend N)
    (torusEnergy ρ N) (continuous_torusEnergy ρ hρ N) Λ Λ_B hsub eφ f ?_ ?_
  · intro u₁ u₂ v
    exact hfΔ _ _ fun e he => hagree_box u₁ u₂ v e (heΔ_box he)
  · classical
    let P_torus := (finite_plaq_torus (d := d) N).toFinset
    let P_touch := (finite_plaq_touches Λ).toFinset
    let TouchesTorus : Plaq d → Prop := fun p => ∃ s ∈ plaqPath p, wrapLink N s.1 ∈ Λ_B
    let P_1 := P_torus.filter TouchesTorus
    let P_2 := P_torus.filter fun p => ¬ TouchesTorus p
    refine ⟨fun v => ∑ p ∈ P_2,
        plaqTerm ρ (periodicExtend (combineEquiv hsub eφ (fun _ => 1, v))) p, ?_⟩
    intro u₁ u₂ v
    unfold torusEnergy localEnergy
    rw [finsum_mem_eq_finite_toFinset_sum _ (finite_plaq_torus N),
      finsum_mem_eq_finite_toFinset_sum _ (finite_plaq_touches Λ)]
    change ∑ p ∈ P_torus, plaqTerm ρ (periodicExtend (combineEquiv hsub eφ (u₁, v))) p =
      ∑ p ∈ P_touch, plaqTerm ρ (glue Λ u₁ (periodicExtend (combineEquiv hsub eφ (u₂, v)))) p +
        ∑ p ∈ P_2, plaqTerm ρ (periodicExtend (combineEquiv hsub eφ (fun _ => 1, v))) p
    rw [← Finset.sum_filter_add_sum_filter_not P_torus TouchesTorus]
    congr 1
    · refine (Finset.sum_bij (fun p' _ => wrapPlaq N p') ?_ ?_ ?_ ?_).symm
      · intro p' hp'
        rw [Set.Finite.mem_toFinset] at hp'
        simp only [Finset.mem_filter, P_torus, Set.Finite.mem_toFinset, Set.mem_ofPred_eq]
        refine ⟨wrap_mem_torusSites hNpos p'.1.1, ?_⟩
        rcases p' with ⟨⟨x, i, j⟩, hij⟩
        rcases hp' with ⟨s, hs, hsΛ⟩
        simp only [plaqPath, List.mem_cons, List.not_mem_nil, or_false] at hs
        rcases hs with rfl | rfl | rfl | rfl
        · refine ⟨((wrap N x, i), true), by simp [plaqPath, wrapPlaq], ?_⟩
          have hm : wrapLink N (x, i) ∈ Λ_B := Finset.mem_image_of_mem (wrapLink N) hsΛ
          simpa [wrapLink, wrap_wrap] using hm
        · refine ⟨((wrap N x + unitVec i, j), true), by simp [plaqPath, wrapPlaq], ?_⟩
          have hm : wrapLink N (x + unitVec i, j) ∈ Λ_B := Finset.mem_image_of_mem (wrapLink N) hsΛ
          have h1 := wrap_add_congr (wrap_wrap N x) (unitVec i)
          simpa [wrapLink, h1] using hm
        · refine ⟨((wrap N x + unitVec j, i), false), by simp [plaqPath, wrapPlaq], ?_⟩
          have hm : wrapLink N (x + unitVec j, i) ∈ Λ_B := Finset.mem_image_of_mem (wrapLink N) hsΛ
          have h1 := wrap_add_congr (wrap_wrap N x) (unitVec j)
          simpa [wrapLink, h1] using hm
        · refine ⟨((wrap N x, j), false), by simp [plaqPath, wrapPlaq], ?_⟩
          have hm : wrapLink N (x, j) ∈ Λ_B := Finset.mem_image_of_mem (wrapLink N) hsΛ
          simpa [wrapLink, wrap_wrap] using hm
      · intro p₁ hp₁ p₂ hp₂ heq
        rw [Set.Finite.mem_toFinset] at hp₁ hp₂
        have hfst : wrap N p₁.1.1 = wrap N p₂.1.1 := by
          simpa [wrapPlaq] using congrArg (fun p : Plaq d => p.1.1) heq
        have hsnd : p₁.1.2 = p₂.1.2 := by
          simpa [wrapPlaq] using congrArg (fun p : Plaq d => p.1.2) heq
        have hx1 : ∀ i, (p₁.1.1 i).natAbs ≤ K := fun i => by
          have := plaq_touches_site_bound hp₁ i; omega
        have hx2 : ∀ i, (p₂.1.1 i).natAbs ≤ K := fun i => by
          have := plaq_touches_site_bound hp₂ i; omega
        exact Subtype.ext (Prod.ext (wrap_inj_of_bound hN hx1 hx2 hfst) hsnd)
      · intro p hp
        simp only [Finset.mem_filter, P_torus, Set.Finite.mem_toFinset, Set.mem_ofPred_eq] at hp
        rcases hp with ⟨hy, s, hs, hsB⟩
        rcases Finset.mem_image.mp hsB with ⟨⟨x, k⟩, hxkΛ, hwrap_eq⟩
        rcases p with ⟨⟨y, i, j⟩, hij⟩
        have hwy : wrap N y = y := wrap_eq_self_of_mem hy
        simp only [plaqPath, List.mem_cons, List.not_mem_nil, or_false] at hs
        rcases hs with rfl | rfl | rfl | rfl
        · have hw : wrap N x = wrap N y := congrArg Prod.fst hwrap_eq
          have hk : k = i := congrArg Prod.snd hwrap_eq
          subst hk
          refine ⟨⟨(x, k, j), hij⟩, ?_, ?_⟩
          · rw [Set.Finite.mem_toFinset]
            exact ⟨((x, k), true), by simp [plaqPath], hxkΛ⟩
          · exact Subtype.ext (Prod.ext (hw.trans hwy) rfl)
        · have hw : wrap N x = wrap N (y + unitVec i) := congrArg Prod.fst hwrap_eq
          have hk : k = j := congrArg Prod.snd hwrap_eq
          subst hk
          refine ⟨⟨(x - unitVec i, i, k), hij⟩, ?_, ?_⟩
          · rw [Set.Finite.mem_toFinset]
            refine ⟨((x, k), true), ?_, hxkΛ⟩
            simp [plaqPath]
          · have hsubw : wrap N (x - unitVec i) = y := by
              rw [wrap_sub_congr hw (unitVec i), add_sub_cancel_right, hwy]
            exact Subtype.ext (Prod.ext hsubw rfl)
        · have hw : wrap N x = wrap N (y + unitVec j) := congrArg Prod.fst hwrap_eq
          have hk : k = i := congrArg Prod.snd hwrap_eq
          subst hk
          refine ⟨⟨(x - unitVec j, k, j), hij⟩, ?_, ?_⟩
          · rw [Set.Finite.mem_toFinset]
            refine ⟨((x, k), false), ?_, hxkΛ⟩
            simp [plaqPath]
          · have hsubw : wrap N (x - unitVec j) = y := by
              rw [wrap_sub_congr hw (unitVec j), add_sub_cancel_right, hwy]
            exact Subtype.ext (Prod.ext hsubw rfl)
        · have hw : wrap N x = wrap N y := congrArg Prod.fst hwrap_eq
          have hk : k = j := congrArg Prod.snd hwrap_eq
          subst hk
          refine ⟨⟨(x, i, k), hij⟩, ?_, ?_⟩
          · rw [Set.Finite.mem_toFinset]
            exact ⟨((x, k), false), by simp [plaqPath], hxkΛ⟩
          · exact Subtype.ext (Prod.ext (hw.trans hwy) rfl)
      · intro p' hp'
        rw [Set.Finite.mem_toFinset] at hp'
        rw [plaqTerm_periodicExtend_wrapPlaq hNpos]
        refine plaqTerm_congr ρ fun s hs => ?_
        refine hagree_box u₁ u₂ v s.1 fun i => ?_
        have := plaqPath_link_bound (plaq_touches_site_bound hp') hs i
        omega
    · refine Finset.sum_congr rfl fun p hp => ?_
      simp only [P_2, Finset.mem_filter] at hp
      refine plaqTerm_congr ρ fun s hs => ?_
      have hnot : wrapLink N s.1 ∉ Λ_B := fun hmem => hp.2 ⟨s, hs, hmem⟩
      simp only [periodicExtend_apply_of_pos hNpos]
      rw [combineEquiv_apply_not_mem hsub eφ u₁ v _ (wrapLink_mem_torusLinks hNpos s.1) hnot,
        combineEquiv_apply_not_mem hsub eφ (fun _ => 1) v _ (wrapLink_mem_torusLinks hNpos s.1) hnot]

end Helpers

/-- **YM-A3, free boxes.** The free-box Wilson measures on `[-L, L]^d` have a weakly convergent
subsequence, and every subsequential weak limit (a probability measure) satisfies the DLR
equations. -/
theorem free_gibbs_limits (μ : Measure G) [IsProbabilityMeasure μ] [μ.IsMulLeftInvariant]
    [μ.IsMulRightInvariant] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ) :
    (∃ φ : ℕ → ℕ, StrictMono φ ∧ ∃ ν : Measure (Link d → G), IsProbabilityMeasure ν ∧
        IsWeakLimit (fun k => freeMeasure d μ ρ b (φ k)) ν) ∧
      ∀ φ : ℕ → ℕ, StrictMono φ → ∀ ν : Measure (Link d → G), IsProbabilityMeasure ν →
        IsWeakLimit (fun k => freeMeasure d μ ρ b (φ k)) ν → IsDLR μ ρ b ν := by
  refine ⟨?_, ?_⟩
  · exact exists_weakLimit_subseq (fun L => freeMeasure d μ ρ b L)
      (fun L => isProbabilityMeasure_freeMeasure μ ρ hρ b L)
  · intro φ hφ ν hν hlim
    refine isDLR_of_weakLimit_eventually_local μ ρ hρ b
      (fun k => freeMeasure d μ ρ b (φ k)) ν hlim fun Λ _ f _ => ?_
    filter_upwards [Filter.eventually_ge_atTop (coordBound Λ + 3)] with k hk
    exact freeMeasure_dlr_eq μ ρ hρ b Λ (φ k) (hk.trans (hφ.id_le k)) f

/-- **YM-A3, periodic boxes.** For periods `N k` with every period tending to infinity, the
periodic Wilson measures have a weakly convergent subsequence, and every subsequential weak
limit (a probability measure) satisfies the DLR equations. -/
theorem periodic_gibbs_limits (μ : Measure G) [IsProbabilityMeasure μ] [μ.IsMulLeftInvariant]
    [μ.IsMulRightInvariant] (ρ : G →* Matrix.unitaryGroup (Fin n) ℂ)
    (hρ : Continuous fun g => (ρ g : Matrix (Fin n) (Fin n) ℂ)) (b : ℝ)
    (N : ℕ → Fin d → ℕ) (hN : ∀ i, Tendsto (fun k => N k i) atTop atTop) :
    (∃ φ : ℕ → ℕ, StrictMono φ ∧ ∃ ν : Measure (Link d → G), IsProbabilityMeasure ν ∧
        IsWeakLimit (fun k => periodicMeasure μ ρ b (N (φ k))) ν) ∧
      ∀ φ : ℕ → ℕ, StrictMono φ → ∀ ν : Measure (Link d → G), IsProbabilityMeasure ν →
        IsWeakLimit (fun k => periodicMeasure μ ρ b (N (φ k))) ν → IsDLR μ ρ b ν := by
  refine ⟨?_, ?_⟩
  · exact exists_weakLimit_subseq (fun k => periodicMeasure μ ρ b (N k))
      (fun k => isProbabilityMeasure_periodicMeasure μ ρ hρ b (N k))
  · intro φ hφ ν hν hlim
    refine isDLR_of_weakLimit_eventually_local μ ρ hρ b
      (fun k => periodicMeasure μ ρ b (N (φ k))) ν hlim fun Λ Δ f hfΔ => ?_
    have hbig : ∀ i : Fin d, ∀ᶠ k in atTop, 2 * (coordBound (Λ ∪ Δ) + 2) < N (φ k) i := by
      intro i
      exact ((hN i).comp hφ.tendsto_atTop).eventually
        (Filter.eventually_gt_atTop (2 * (coordBound (Λ ∪ Δ) + 2)))
    filter_upwards [Filter.eventually_all.mpr hbig] with k hk
    exact periodicMeasure_dlr_eq μ ρ hρ b Λ Δ f hfΔ (N (φ k)) hk

end YMA3
