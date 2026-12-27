# PC-000271: The PPT-squared conjecture for channels and entanglement swapping

## Mathematical Statement

Let $M_d(\mathbb{C})$ denote the algebra of $d \times d$ complex matrices equipped with the standard
computational basis.

1. **Quantum channels and PPT channels.** A complex-linear map
   $\Phi : M_{d_1}(\mathbb{C}) \to M_{d_2}(\mathbb{C})$ is:
   - *completely positive* (CP) if for every integer $r \ge 0$ and every positive semidefinite
     operator $X \in M_r(\mathbb{C}) \otimes M_{d_1}(\mathbb{C})$, the amplified operator
     $(\operatorname{id}_r \otimes \Phi)(X) \in M_r(\mathbb{C}) \otimes M_{d_2}(\mathbb{C})$ is
     positive semidefinite;
   - *trace-preserving* (TP) if $\operatorname{Tr}(\Phi(X)) = \operatorname{Tr}(X)$ for all
     $X \in M_{d_1}(\mathbb{C})$;
   - a *quantum channel* if it is both completely positive and trace-preserving (CPTP);
   - *PPT* (also called *completely copositive* as well as CP) if it is a quantum channel and
     $T_{d_2} \circ \Phi$ is also completely positive, where $T_{d_2}(Y) = Y^T$ is matrix
     transposition in the standard basis.
2. **Separable states and entanglement-breaking channels.** A *density operator* (quantum state) on
   $\mathbb{C}^d$ is a positive semidefinite matrix $\rho \in M_d(\mathbb{C})$ with
   $\operatorname{Tr}(\rho) = 1$. A bipartite state $\rho$ on
   $\mathbb{C}^{d_1} \otimes \mathbb{C}^{d_2}$ is *separable* if
   $$\rho = \sum_{i=1}^k p_i \, \sigma_i \otimes \tau_i$$
   for some $k \in \mathbb{N}$, probabilities $p_i \ge 0$ with $\sum_{i=1}^k p_i = 1$, and local
   density operators $\sigma_i \in M_{d_1}(\mathbb{C})$, $\tau_i \in M_{d_2}(\mathbb{C})$. A quantum
   channel $\Phi : M_{d_1}(\mathbb{C}) \to M_{d_2}(\mathbb{C})$ is *entanglement breaking* if for
   every ancilla dimension $r \ge 1$ and every bipartite state $\rho$ on
   $\mathbb{C}^r \otimes \mathbb{C}^{d_1}$, the output $(\operatorname{id}_r \otimes \Phi)(\rho)$ is
   a separable state on $\mathbb{C}^r \otimes \mathbb{C}^{d_2}$.
3. **Channel composition conjecture (`PPTSquaredChannelConjecture`).** For all finite dimensions
   $d_1, d_2, d_3 \ge 2$ and all PPT quantum channels
   $\Phi : M_{d_1}(\mathbb{C}) \to M_{d_2}(\mathbb{C})$ and
   $\Psi : M_{d_2}(\mathbb{C}) \to M_{d_3}(\mathbb{C})$, must the composition $\Psi \circ \Phi$ be
   entanglement breaking?
4. **Entanglement-swapping conjecture (`PPTSwappingConjecture`).** Let $d_A, d_B, d_C, d_D \ge 2$.
   Recall that a bipartite state $\rho$ is *PPT* if $(\operatorname{id} \otimes T)(\rho) \succeq 0$.
   Given two independently prepared PPT states $\rho_{AB}$ on $\mathbb{C}^{d_A} \otimes \mathbb{C}^{d_B}$
   and $\rho_{CD}$ on $\mathbb{C}^{d_C} \otimes \mathbb{C}^{d_D}$ and a two-outcome measurement
   effect $M_{BC}$ on $\mathbb{C}^{d_B} \otimes \mathbb{C}^{d_C}$ ($0 \preceq M_{BC} \preceq I_{BC}$),
   set
   $$W_{AD} = \operatorname{Tr}_{BC}\!\bigl[(I_A \otimes M_{BC} \otimes I_D)(\rho_{AB} \otimes \rho_{CD})\bigr]$$
   and suppose the outcome probability $p = \operatorname{Tr}(W_{AD})$ is strictly positive
   ($\operatorname{Re}\operatorname{Tr}(W_{AD}) > 0$). Must the normalized conditional outer state
   $\sigma_{AD} = p^{-1} W_{AD}$ on $\mathbb{C}^{d_A} \otimes \mathbb{C}^{d_D}$ always be separable?

**Target Theorems.** Both universal conjectures fail in finite dimensions:
- `ppt_squared_channels_disproved : ¬ PPTSquaredChannelConjecture`
- `ppt_swapping_disproved : ¬ PPTSwappingConjecture`

## Correspondence with `lean/Challenge.lean`

| Mathematical notion | Lean declaration in `Challenge.lean` |
|---|---|
| $d \times d$ complex matrices $M_d(\mathbb{C})$ | `Mat d := Matrix d d ℂ` |
| Density operator ($\rho \succeq 0$, $\operatorname{Tr}(\rho)=1$) | `IsDensityMatrix ρ` |
| Separable state $\sum_{i=1}^k p_i \sigma_i \otimes \tau_i$ | `IsSeparableState ρ` |
| Partial transpose $(\operatorname{id} \otimes T)(X)$ and PPT state | `partialTranspose₂ X`, `IsPPTState ρ` |
| Amplification $(\operatorname{id}_r \otimes \Phi)(X)$ | `amplify Φ X` |
| Completely positive, trace-preserving, quantum channel | `IsCompletelyPositive Φ`, `IsTracePreserving Φ`, `IsQuantumChannel Φ` |
| Output transposition $T_d$ and PPT channel | `transposeLinearMap d`, `IsPPTChannel Φ` |
| Entanglement-breaking channel | `IsEntanglementBreaking Φ` |
| Universal channel conjecture ($d_1, d_2, d_3 \ge 2$) | `PPTSquaredChannelConjecture` |
| Measurement effect $0 \preceq M_{BC} \preceq I_{BC}$ | `IsMeasurementEffect M_BC` |
| Lifted effect $I_A \otimes M_{BC} \otimes I_D$ and partial trace $\operatorname{Tr}_{BC}$ | `liftBC M_BC`, `partialTraceBC W` |
| Unnormalized swapped operator $W_{AD}$ | `swappedUnnormalized ρAB ρCD M_BC` |
| Universal swapping conjecture ($d_A, d_B, d_C, d_D \ge 2$) | `PPTSwappingConjecture` |
| Disproof of channel / swapping conjectures | `ppt_squared_channels_disproved`, `ppt_swapping_disproved` |

## Scope and Published Status (Record Line)

- **Origin and partial positive cases:** Posed by M. Christandl at the 2012 BIRS Banff workshop
  (IQOQI Vienna Open Quantum Problems, Problem 38,
  `https://oqp.iqoqi.oeaw.ac.at/the-ppt-squared-conjecture/`). Equivalent map formulations and
  affirmative proofs for qutrit maps ($d = 3$) and Gaussian channels were established by Christandl,
  Müller-Hermes, and Wolf, *Ann. Henri Poincaré* 20 (2019) (`arXiv:1807.01266`, Conjectures I.1 and
  IV.1, Corollary III.1).
- **Published resolution (Record):** Both universal conjectures were resolved negatively in
  OpenAI, *Entanglement with zero distillable secret key in local dimension ten* (preprint dated 27
  September 2026, Theorems 1.2 and 1.3; reviewed in AIM Problem 206): Theorem 1.2 constructs two
  explicit PPT maps on $M_{10}(\mathbb{C})$ whose composition has a nonzero nonseparable Choi matrix
  (refuting the swapping version via normalized Choi states and maximally entangled projection), and
  Theorem 1.3 constructs an explicit trace-preserving PPT channel $\Theta : M_{21}(\mathbb{C}) \to M_{21}(\mathbb{C})$
  whose square $\Theta \circ \Theta$ is not entanglement breaking (refuting both `PPTSquaredChannelConjecture`
  and `PPTSwappingConjecture`). Note that `Challenge.lean` states the dimension-free negations
  `¬ PPTSquaredChannelConjecture` and `¬ PPTSwappingConjecture` without hardcoding a specific
  counterexample dimension.

## Submission and Verification

Submit a single file `Solution.lean` proving `ppt_squared_channels_disproved` and
`ppt_swapping_disproved` with identical definitions. Verification runs `lake comparator` against
`Challenge.lean` permitting only `propext`, `Quot.sound`, and `Classical.choice` (`L3` for one
target proved, `L4` for both).
