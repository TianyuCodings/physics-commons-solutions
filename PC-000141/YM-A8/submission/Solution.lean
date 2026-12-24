import Mathlib

/-!
# YM-A8 · Reflection positivity under moment limits

Physics Commons, Yang–Mills roadmap, node YM-A8
(https://openrsi.foundation/openrsi-physics/#yang-mills).

Informal statement (roadmap). Let `S⁽ⁿ⁾` be reflection-positive moment systems on a common
positive-time test algebra. If each reflected product moment converges to `S`, prove
`S(θF* F) ≥ 0` for each finite test vector `F`.

Formal model used here.
* Elementary positive-time tests form a type `ι`.
* A moment system enters only through its reflected product moments `K f g = S(θ(f)^* g)`
  for elementary tests `f g : ι`.
* A finite test vector is a finite linear combination `F = ∑_{f ∈ s} c f • f`. By sesquilinearity,
  `S(θ(F)^* F) = ∑_{f, g ∈ s} conj (c f) * c g * K f g` (`osForm` below).
* Reflection positivity of `S` means that this number is real and nonnegative for every finite
  test vector; on `ℂ`, `0 ≤ z` (scoped `ComplexOrder`) means exactly `z.im = 0 ∧ 0 ≤ z.re`.

Targets: `reflectionPositive_of_tendsto` (sequences) and `reflectionPositive_of_tendsto_filter`
(any nontrivial limit, e.g. nets of lattice spacings).
-/

open Filter Topology ComplexOrder

namespace YMA8

/-- The Osterwalder–Schrader quadratic form `S(θ(F)^* F)` of the finite test vector with support
`s` and coefficients `c`, written through the reflected product moments `K f g = S(θ(f)^* g)`. -/
def osForm {ι : Type*} (K : ι → ι → ℂ) (s : Finset ι) (c : ι → ℂ) : ℂ :=
  ∑ f ∈ s, ∑ g ∈ s, star (c f) * c g * K f g

/-- Reflection positivity of a moment system with reflected product moments `K`. -/
def ReflectionPositive {ι : Type*} (K : ι → ι → ℂ) : Prop :=
  ∀ (s : Finset ι) (c : ι → ℂ), 0 ≤ osForm K s c

private lemma tendsto_osForm {ι α : Type*} {l : Filter α}
    (K : α → ι → ι → ℂ) (L : ι → ι → ℂ) (s : Finset ι) (c : ι → ℂ)
    (hlim : ∀ f g, Tendsto (fun a => K a f g) l (𝓝 (L f g))) :
    Tendsto (fun a => osForm (K a) s c) l (𝓝 (osForm L s c)) := by
  unfold osForm
  refine tendsto_finsetSum s fun f _ => ?_
  refine tendsto_finsetSum s fun g _ => ?_
  exact (hlim f g).const_mul (star (c f) * c g)

private lemma complex_nonneg_of_tendsto {α : Type*} {l : Filter α} [l.NeBot]
    {u : α → ℂ} {z : ℂ} (hu : Tendsto u l (𝓝 z)) (h0 : ∀ᶠ a in l, (0 : ℂ) ≤ u a) :
    (0 : ℂ) ≤ z := by
  rw [Complex.le_def, Complex.zero_re, Complex.zero_im]
  have hre : Tendsto (fun a => (u a).re) l (𝓝 z.re) :=
    Complex.continuous_re.continuousAt.tendsto.comp hu
  have him : Tendsto (fun a => (u a).im) l (𝓝 z.im) :=
    Complex.continuous_im.continuousAt.tendsto.comp hu
  have h0' : ∀ᶠ a in l, (0 : ℝ) ≤ (u a).re ∧ (0 : ℝ) = (u a).im := by
    filter_upwards [h0] with a ha
    simpa [Complex.le_def] using ha
  refine ⟨?_, ?_⟩
  · exact ge_of_tendsto hre (h0'.mono fun a ha => ha.1)
  · exact tendsto_nhds_unique tendsto_const_nhds
      (him.congr' (h0'.mono fun a ha => ha.2.symm))

/-- **YM-A8.** A pointwise limit of reflected product moments of reflection-positive moment
systems is reflection positive. -/
theorem reflectionPositive_of_tendsto {ι : Type*} (K : ℕ → ι → ι → ℂ) (L : ι → ι → ℂ)
    (hRP : ∀ n, ReflectionPositive (K n))
    (hlim : ∀ f g, Tendsto (fun n => K n f g) atTop (𝓝 (L f g))) :
    ReflectionPositive L := fun s c =>
  complex_nonneg_of_tendsto (tendsto_osForm K L s c hlim) (Eventually.of_forall fun n => hRP n s c)

/-- **YM-A8** for an arbitrary nontrivial limit (filters, e.g. nets of lattice spacings), with
reflection positivity required only eventually. -/
theorem reflectionPositive_of_tendsto_filter {ι α : Type*} {l : Filter α} [l.NeBot]
    (K : α → ι → ι → ℂ) (L : ι → ι → ℂ)
    (hRP : ∀ᶠ a in l, ReflectionPositive (K a))
    (hlim : ∀ f g, Tendsto (fun a => K a f g) l (𝓝 (L f g))) :
    ReflectionPositive L := fun s c =>
  complex_nonneg_of_tendsto (tendsto_osForm K L s c hlim) (hRP.mono fun _ ha => ha s c)

end YMA8
