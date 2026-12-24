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
  sorry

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
  sorry

end YMA3
