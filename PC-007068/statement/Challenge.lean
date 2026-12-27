import Mathlib

open scoped BigOperators

namespace PC007068

/-- The `none` coordinate gives the unit effect. The other coordinates give the Bloch vector. -/
abbrev BallIndex (d : ℕ) := Option (Fin d)

abbrev JointIndex (m n : ℕ) := BallIndex m × BallIndex n
abbrev Reversible (ι : Type*) := (ι → ℝ) ≃ₗ[ℝ] (ι → ℝ)

def blochNormSq {d : ℕ} (x : BallIndex d → ℝ) : ℝ :=
  ∑ i : Fin d, (x (some i)) ^ 2

def ballStates (d : ℕ) : Set (BallIndex d → ℝ) :=
  {x | x none = 1 ∧ blochNormSq x ≤ 1}

def pureBallStates (d : ℕ) : Set (BallIndex d → ℝ) :=
  {x | x none = 1 ∧ blochNormSq x = 1}

/-- All linear effects whose values on normalized local states are probabilities. -/
def ballEffects (d : ℕ) : Set (BallIndex d → ℝ) :=
  {e | ∀ x ∈ ballStates d, (∑ i : BallIndex d, e i * x i) ∈ Set.Icc 0 1}

def product {m n : ℕ} (x : BallIndex m → ℝ) (y : BallIndex n → ℝ) :
    JointIndex m n → ℝ :=
  fun ij => x ij.1 * y ij.2

def productStates (m n : ℕ) : Set (JointIndex m n → ℝ) :=
  {z | ∃ x ∈ ballStates m, ∃ y ∈ ballStates n, z = product x y}

def productProbability {m n : ℕ} (e : BallIndex m → ℝ) (f : BallIndex n → ℝ)
    (z : JointIndex m n → ℝ) : ℝ :=
  ∑ ij : JointIndex m n, product e f ij * z ij

/-- Matrix coefficients give the finite-dimensional topology on the group. -/
def matrices {ι : Type*} [Fintype ι] [DecidableEq ι] (H : Subgroup (Reversible ι)) :
    Set (Matrix ι ι ℝ) :=
  (fun T : Reversible ι => LinearMap.toMatrix' T.toLinearMap) '' (H : Set (Reversible ι))

def PreservesUnit {ι : Type*} (H : Subgroup (Reversible ι)) (unitIndex : ι) : Prop :=
  ∀ T ∈ H, ∀ x, T x unitIndex = x unitIndex

structure BallDynamics (d : ℕ) (H : Subgroup (Reversible (BallIndex d))) : Prop where
  compact : IsCompact (matrices H)
  connected : IsConnected (matrices H)
  preservesUnit : PreservesUnit H none
  preservesStates : ∀ T ∈ H, Set.MapsTo T (ballStates d) (ballStates d)
  transitiveOnPureStates :
    ∀ x ∈ pureBallStates d, ∀ y ∈ pureBallStates d, ∃ T ∈ H, T x = y

/-- The action on elementary tensors determines the tensor product of the two local maps. -/
def ContainsLocalDynamics {m n : ℕ}
    (HA : Subgroup (Reversible (BallIndex m))) (HB : Subgroup (Reversible (BallIndex n)))
    (G : Subgroup (Reversible (JointIndex m n))) : Prop :=
  ∀ A ∈ HA, ∀ B ∈ HB, ∃ T ∈ G, ∀ x y, T (product x y) = product (A x) (B y)

structure AdmissibleComposite {m n : ℕ} (G : Subgroup (Reversible (JointIndex m n)))
    (states : Set (JointIndex m n → ℝ)) : Prop where
  compact : IsCompact states
  convex : Convex ℝ states
  normalized : ∀ z ∈ states, z (none, none) = 1
  containsProducts : productStates m n ⊆ states
  preservesUnit : PreservesUnit G (none, none)
  invariant : ∀ T ∈ G, Set.MapsTo T states states
  validProbabilities : ∀ z ∈ states, ∀ e ∈ ballEffects m, ∀ f ∈ ballEffects n,
    productProbability e f z ∈ Set.Icc 0 1

end PC007068

open PC007068

/-- No-interaction conjecture for locally tomographic composites of unequal-dimensional balls. -/
theorem pc007068_unequal_ball_dynamics_preserve_products
    {m n : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hne : m ≠ n)
    (HA : Subgroup (Reversible (BallIndex m))) (HB : Subgroup (Reversible (BallIndex n)))
    (hA : BallDynamics m HA) (hB : BallDynamics n HB)
    (G : Subgroup (Reversible (JointIndex m n)))
    (hGCompact : IsCompact (matrices G)) (hGConnected : IsConnected (matrices G))
    (hLocal : ContainsLocalDynamics HA HB G)
    (states : Set (JointIndex m n → ℝ)) (hStates : AdmissibleComposite G states) :
    ∀ T ∈ G, Set.MapsTo T (productStates m n) (productStates m n) := by
  sorry
