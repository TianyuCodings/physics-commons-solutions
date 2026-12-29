# Partial Assessment of Chiral Convergence with Explicit $\Delta(1232)$ Isobars through Fourth Order: Converged Minimal-Basis 2NF Benchmarks, Exact Coordinate-Space N$^3$LO 2PE 3NF, and Six-Topology Finite-$\Delta$ Ring 3NFs in $^3$H

## Result

We withdraw any overall convergence verdict on **PC-5353** because complete fourth-order ($\mathcal{O}(\epsilon^4)$) $\Delta$-full chiral nuclear forces remain unavailable in the published literature: finite-$\Delta$ two-loop two-pion-exchange (2PE) 2NFs, consistent renormalized heavy-baryon/SSE $1/M_N$ $\Delta$ 2PE 2NFs, finite-$\Delta$ $3\pi$-exchange 2NFs, and N$^3$LO $\Delta$-full $2\pi$-$1\pi$ and short-range ($1\pi$-contact, $2\pi$-contact, purely short-range) 3NFs have not yet been derived or fitted non-perturbatively in 3N observables. Instead, we establish a verified **partial result** separating (i) complete LO–NNLO 2NF comparisons and exact analytic N$^3$LO 3NF structures from (ii) converged, incomplete fourth-order 2NF benchmarks and first-order perturbative $^3$H 3NF expectations:

1. **Complete LO–NNLO consistent-regulator 2NF comparison & exact NNLO SFR $1/\tilde\Lambda$ theorem**:
   - Using consistent regulators ($\Lambda \in \{450, 500, 550\}\text{ MeV}$, $\tilde\Lambda = 700\text{ MeV}$) and Roy–Steiner HBChPT $\pi N$ LECs (`2402.14032` Tables 1–2), explicit $\Delta(1232)$ accelerates 2N convergence through **complete NNLO**: the BUQEYE Bayesian breakdown scale (`1904.10581` App. A) increases from $\Lambda_b = 550\,[524, 577]\text{ MeV}$ ($\Delta$-less, $\bar c = 3.64$) to $\Lambda_b = 713\,[675, 755]\text{ MeV}$ ($\Delta$-full, $\bar c = 2.28$) across all 18 partial waves, and from $633\,[589, 680]\text{ MeV}$ to $871\,[807, 939]\text{ MeV}$ in peripheral $F+G$ waves.
   - Simultaneously, we prove an exact 6-amplitude NNLO spectral-function-regularization (SFR) $1/\tilde\Lambda$ theorem: finite-$\Delta$ loop integrals amplify unabsorbed $q^4/\tilde\Lambda$ and $q^2/\tilde\Lambda$ residuals in $V_C$ by $1.811\times$ ($+4493.65$ vs $+2480.76\text{ GeV}^{-5}$) and $W_T$ by $1.288\times$ ($+359.99$ vs $+279.46\text{ GeV}^{-3}$), and generate nonvanishing $1/\tilde\Lambda$ residuals in $W_C$ ($+502.63\text{ GeV}^{-5}$) and $V_T$ ($+376.98\text{ GeV}^{-3}$) where $\Delta$-less NNLO vanishes identically. Consequently, realistic NNLO SFR spreads ($\tilde\Lambda \in [650, 1000]\text{ MeV}$) in $D+F+G$ waves reach $\Delta_{\tilde\Lambda}/\mathrm{EKM} = 4.523$ ($\Delta$-full) vs $1.975$ ($\Delta$-less).

2. **Converged minimal-basis N$^3$LO 2NF benchmarks & resolution of $^3$H cutoff-spread instability**:
   - Eliminating the 3 unitarily redundant off-shell $Q^4$ contact operators proved by Reinert, Krebs & Epelbaum (`1711.08821` Sec. 2, Eqs. (2.11)–(2.12)) yields the minimal 21-contact N$^3$LO basis (`RKE18`), with zero artificial ridge and no 160-evaluation cap. All 48 fitted RKE18 models converge strictly (`status > 0` on every channel, zero spurious $^1S_0$ bound states, exactly one $^3S_1$–$^3D_1$ bound state, soft Weinberg eigenvalues). Multi-start audits (5 starts per channel on all 6 N$^3$LO models) confirm unique global physical minima with relative LEC agreement $1.1\times 10^{-8}$ to $2.0\times 10^{-4}$ (any outlier start lies in a high-cost basin $\ge 9.5\times$ worse).
   - For the incomplete $\Delta$-full N$^3$LO$^*$ 2NF (published LO–NNLO $\Delta$-full 2PE + N$^3$LO nucleonic 2PE with exact $\Delta$-full Roy–Steiner LECs, with no ad-hoc `eta_sat` interpolation) vs complete $\Delta$-less N$^3$LO, converged 5-channel Faddeev 2NF-only $^3$H binding energies give **nearly identical cutoff spreads**:
     - Canonical RKE18 basis: $\Delta$-less $B(^3\text{H}) = 8.5656, 8.3418, 7.9922\text{ MeV}$ ($\Delta_\Lambda = 0.5735\text{ MeV}$); $\Delta$-full$^*$ $8.8306, 8.5884, 8.2796\text{ MeV}$ ($\Delta_\Lambda = 0.5510\text{ MeV}$).
     - Alternative RKE18 minimal basis (`1711.08821` Sec. 7): $\Delta$-less $8.7037, 8.5172, 8.3410\text{ MeV}$ ($\Delta_\Lambda = 0.3627\text{ MeV}$); $\Delta$-full$^*$ $8.6366, 8.4766, 8.2816\text{ MeV}$ ($\Delta_\Lambda = 0.3550\text{ MeV}$).
     - The previously reported contrast ($0.131$ vs $0.891\text{ MeV}$ in issue `#11803`) was an artifact of unconverged (`status = 0`, `max_nfev = 160`) fits in the redundant 8-parameter $^3S_1$–$^3D_1$ basis.

3. **Exact coordinate-space momentum-dependent N$^3$LO 2PE 3NF in $^3$H**:
   - Replacing the fixed-LEC NNLO-form approximation of `#11803`, we implement the exact coordinate-space momentum-dependent N$^3$LO 2PE 3NF ($\Delta$-less $Q^4$ from `1203.0067` Eq. (3.7) and $\Delta$-full $\epsilon^4$ from `1803.09613` Eq. (5.4)) and validate all 8 nonvanishing coordinate-space profile functions ($\mathcal{F}_{4,6,15,16,17,18,19,20}$) in the exact 20-operator basis of Epelbaum et al. (`1411.3612` Table I; projection residual $\le 2.04\times 10^{-15}$) against Figs. 4–5 of `1803.09613`.
   - In first-order 5-channel $^3$H perturbation theory ($10\times 10\times 5$ spatial grid, local `exp4` regulator $f_{\rm loc}(R_0)=\prod_{i<j}(1-e^{-(r_{ij}/R_0)^4})$, $R_0 \in [0.9, 1.2]\text{ fm}$), the exact $Q^4$ nucleonic 2PE loop is strongly repulsive ($+1.0472$ to $+0.3066\text{ MeV}$ on `dfull_N3LO*(500)`, $+0.5369$ to $+0.2153\text{ MeV}$ on `dless_N3LO(500)`), while the exact $\Delta$-full $\epsilon^4$ loop is modest ($-0.0305$ to $-0.1133\text{ MeV}$ on `dfull*`; $-0.1706$ to $-0.1205\text{ MeV}$ on `dless`). Total exact N$^3$LO 2PE expectations agree between $\Delta$-full and $\Delta$-less within $1.4\%$ at $R_0=1.0\text{ fm}$ on `dfull*` ($-1.1119$ vs $-1.0969\text{ MeV}$) and $12.4\%$ on `dless` ($-0.9664$ vs $-0.8599\text{ MeV}$), whereas the old fixed-LEC NNLO-form approximation misses the distinct $R_0$-scaling by up to $0.209\text{ MeV}$ ($R_0=0.9\text{ fm}$) and overstates the $R_0$ spread by up to $47\%$.

4. **Exact six-topology finite-$\Delta$ N$^3$LO ring 3NFs & revised equal-order $^3$H analysis**:
   - We derive and verify all six finite-$\Delta$ N$^3$LO ($\epsilon^4$) ring 3NF topologies ($1\Delta$: `D_WT_WT`, `D_N_WT`, `D_N_N_even`, `D_N_N_odd`; $2\Delta$: `DD_WT`, `DD_N_even`, `DD_N_odd`; $3\Delta$), proving exact KGE18 unitary-transformation cancellation of the reducible $A_{DC}$ term, exact $1/\Delta$ decoupling, and an erratum in `1302.2872` Eq. (4.6) ($\nabla^2 U_2^s = (1+s^2)U_2^s - 2 U_1^s$).
   - At **equal chiral order (N$^3$LO vs N$^3$LO)** in first-order $^3$H perturbation theory ($h_A = 1.40$, `exp4` regulator, $R_0 \in [0.9, 1.2]\text{ fm}$), the $\Delta$-less N$^3$LO ($Q^4$) ring is tiny and repulsive ($+0.0467$ to $+0.0128\text{ MeV}$ on `dfull_N3LO*(500)`; $+0.0300$ to $+0.0108\text{ MeV}$ on `dless_N3LO(500)`), whereas the $\Delta$-full N$^3$LO ring is net **attractive** because the $\pi$-enhanced $2\Delta$ scalar-isoscalar `DD_N_even` ($-2.4600$ to $-0.4648\text{ MeV}$ on `dfull*`; $-1.0388$ to $-0.2981\text{ MeV}$ on `dless`) plus $3\Delta$ overwhelm the repulsive $1\Delta$ ring. The **equal-order N$^3$LO difference** $\langle V_{\rm ring}^{\Delta\text{-full}}(\text{N}^3\text{LO}) - V_{\rm ring}^{\Delta\text{-less}}(\text{N}^3\text{LO})\rangle$ is:
     - On `dfull_N3LO*(500)`: **$-0.6798\text{ MeV}$** at $R_0=1.0\text{ fm}$, ranging **$-1.1983$ to $-0.2222\text{ MeV}$** across $R_0 \in [0.9, 1.2]\text{ fm}$ ($h_A=1.34$: $-0.4958\text{ MeV}$, range $-0.8748$ to $-0.1617\text{ MeV}$).
     - On `dless_N3LO(500)`: **$-0.3439\text{ MeV}$** at $R_0=1.0\text{ fm}$, ranging **$-0.5082$ to $-0.1423\text{ MeV}$** across $R_0 \in [0.9, 1.2]\text{ fm}$ ($h_A=1.34$: $-0.2512\text{ MeV}$, range $-0.3717$ to $-0.1036\text{ MeV}$).
     - Under the softer UV-regular LENPIC `SCS6` regulator $\prod_{i<j}[1-e^{-(r_{ij}/R_0)^2}]^6$ ($R_0 \in [0.8, 1.0]\text{ fm}$), the equal-order ring shift is $-0.0983$ to $-0.0147\text{ MeV}$ (`dfull*`) and $-0.0794$ to $-0.0149\text{ MeV}$ (`dless`), showing both wave-function convergence at long distance and dramatic sensitivity to the short-range regulator.
   - Separately, the **cross-order resonance-saturation comparison** ($\Delta$-full N$^3$LO minus $\Delta$-less N$^4$LO $Q^4+Q^5_{\rm RS}$, where $Q^5_{\rm RS}$ is repulsive) spans $-2.2890$ to $-0.4669\text{ MeV}$ (`dfull*`, $-1.3470\text{ MeV}$ at $R_0=1.0\text{ fm}$) and $-1.0210$ to $-0.3110\text{ MeV}$ (`dless`, $-0.7116\text{ MeV}$ at $R_0=1.0\text{ fm}$). Because these are **first-order perturbative estimates** with strong $R_0$, regulator-form, and short-range wave-function sensitivity and exclude the unpublished $2\pi$-$1\pi$ and short-range ($c_D, c_E$, N$^3$LO) 3NFs and any 3N refit, they quantify the scale and sign structure of the finite-$\Delta$ ring topology rather than establishing an overall breakdown or convergence verdict.

---

## Claim

partial result

---

## Which open part

Problem **PC-5353** asks whether complete two- and three-nucleon forces through fourth order ($\mathcal{O}(Q^4)$ vs $\mathcal{O}(\epsilon^4)$) with explicit $\Delta(1232)$ degrees of freedom exhibit better convergence than $\Delta$-less chiral EFT under consistent regulators and comparable low-energy fits, tested via successive corrections, cutoff dependence, truncation errors, NN scattering phase shifts, and 3N benchmarks.

This submission addresses **strictly defined sub-parts** of PC-5353 while leaving the overall fourth-order convergence verdict open:
- **Addressed in full**:
  1. Complete consistent-regulator LO–NNLO 2NF convergence comparison (NN phase shifts, deuteron, 2NF-only $^3$H, EKM cutoff/SFR spreads, BUQEYE $\Lambda_b$ posteriors) and the exact 6-amplitude NNLO SFR $1/\tilde\Lambda$ theorem.
  2. Exact MUT/TOPT derivation and coordinate-space evaluation of all six finite-$\Delta$ N$^3$LO ($\epsilon^4$) ring 3NF topologies ($1\Delta, 2\Delta, 3\Delta$).
  3. Exact coordinate-space momentum-dependent N$^3$LO 2PE 3NF (`1203.0067` Eq. (3.7) + `1803.09613` Eq. (5.4)) and its first-order perturbative $^3$H expectation alongside the six ring 3NFs.
  4. Converged, multi-start-verified minimal-basis (`RKE18`) 21-contact N$^3$LO 2NF fits for complete $\Delta$-less N$^3$LO vs the published-terms-only incomplete $\Delta$-full N$^3$LO$^*$ benchmark, with explicit quantification of off-shell basis ambiguity in 2NF-only $^3$H.
- **Explicitly remaining open (preventing an overall fourth-order verdict)**:
  1. Derivation and inclusion of the unpublished finite-$\Delta$ two-loop 2PE, consistent renormalized HBChPT/SSE $1/M_N\Delta$ 2PE, and finite-$\Delta$ $3\pi$-exchange 2NF diagrams at $\mathcal{O}(\epsilon^4)$.
  2. Derivation and inclusion of the unpublished N$^3$LO $\Delta$-full $2\pi$-$1\pi$ and short-range ($1\pi$-contact including the four $NN\to N\Delta$ contacts of `2602.12879`, $2\pi$-contact, and purely short-range) 3NFs, plus relativistic $1/m_N$ 3NF terms (`1803.09613` Eq. (5.13), `1108.3816`).
  3. Non-perturbative 3N Faddeev/AGS calculations of $^3$H binding and $Nd$ scattering observables with consistent 2NF+3NF regularization and full refits of $c_D, c_E$ and N$^3$LO short-range 3NF LECs.

---

## Derivation

### 1. Exact MUT/TOPT Irreducibility, KGE18 UT Cancellation, and Six Finite-$\Delta$ Ring 3NF Topologies

Within the method of unitary transformation (MUT) in the small-scale expansion (SSE, $\epsilon \sim \{Q, M_\pi, \Delta\}/\Lambda_\chi$), the leading $\Delta$-full ring 3NFs arise at fourth order ($\mathcal{O}(\epsilon^4)$, N$^3$LO) from closed-loop three-nucleon diagrams with one, two, or three intermediate $\Delta(1232)$ propagators.

1. **Six-vertex Okubo TOPT decomposition (`Suite 1a–1b`)**: For the mixed $\Delta+N+N$ ring topology, explicit summation over all $6! = 720$ time-ordered perturbation theory (TOPT) orderings of the Okubo projection operator $\eta H_1 \frac{\lambda}{E} \cdots \eta$ separates cleanly into three structures: the strictly irreducible Hadamard-regularized even loop $J_{\rm even}$, the double-$\Delta$/direct-crossed pieces $A_{DD}$, and a reducible piece $A_{DC}$ proportional to a pure nucleon-energy denominator. Applying the antihermitian MUT generators $S_i^\Delta$ of Krebs, Gasparyan & Epelbaum (`1803.09613`, Appendix A) with their 23 renormalizability constraints cancels $A_{DC}$ identically (ratio $-1.000000000000$, independent of the remaining free parameters $\alpha_{11}, \alpha_{29}$), leaving an unambiguous static finite-$\Delta$ ring potential.
2. **KGE13 Eq. (4.6) erratum (`Suite 1c`)**: For the exponential-Yukawa helper functions $U_1^s(x) = e^{-x\sqrt{1+s^2}}/x$ and $U_2^s(x) = e^{-x\sqrt{1+s^2}}$ entering coordinate-space ring Fourier transforms, the exact Laplacian for $x > 0$ is
   $$\nabla^2 U_2^s(x) = (1 + s^2) U_2^s(x) - 2 U_1^s(x),$$
   verified to $5.55\times 10^{-17}$. Omitting the $-2 U_1^s(x)$ term (as in Eq. (4.6) of `1302.2872`) produces a $512.2\%$ local discrepancy at $x=1, s=0.5$.
3. **Six finite-$\Delta$ N$^3$LO ring topologies (`Suite 2`)**: Evaluating the exact 3D Euclidean-energy / spectral integrals over all six topologies—$1\Delta$ (`D_WT_WT`, `D_N_WT`, `D_N_N_even`, `D_N_N_odd`), $2\Delta$ (`DD_WT`, `DD_N_even`, `DD_N_odd`), and $3\Delta$—in the full 64-dimensional 3N spin-isospin space satisfies exact Hermiticity ($0.00\text{ MeV}$), exact static-$\Delta$ decoupling ($5.05\times 10^{-14}\text{ MeV}$), exact analytic projection onto the 20-operator KGE13/EGKG15 basis on equilateral triangles (residual $1.01\times 10^{-13}$), and exact spin-isospin orthogonality $|\cos(\text{DD\_N\_even}, 1\Delta)| = 3.47\times 10^{-17}$. Notably, `DD_N_even` carries a $\pi$-enhanced scalar-isoscalar central operator $V_0(r)\,\mathbf{1}_{64}$ (analytic $-0.155785\text{ MeV}$ vs $\mathrm{Tr}/64 = -0.155785\text{ MeV}$ at $r=2.0\text{ fm}, h_A=1.34$) that is absent from $\Delta$-less $Q^4$ rings and generates strong attraction in $^3$H ($S=1/2, T=1/2$) and $3n$ ($S=1/2, T=3/2$). On equilateral triangles ($h_A = 1.40, F_\pi = 92.2\text{ MeV}$, `2402.14032` Table 1):

| $r\text{ [fm]}$ | $\|2\Delta\|/\|1\Delta\|$ | $\|3\Delta\|/\|1\Delta\|$ | $1\Delta/1\Delta_{\rm stat}$ | $3\Delta/3\Delta_{\rm stat}$ | $^3\text{H}$ ($\Delta$-less N$^3$LO) | $^3\text{H}$ ($\Delta$-less N$^4$LO) | $^3\text{H}$ ($\Delta$-full N$^3$LO) | $3n_{1/2}$ ($\Delta$-less N$^4$LO) | $3n_{1/2}$ ($\Delta$-full N$^3$LO) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1.0$ | $1.217$ | $0.235$ | $2.126$ | $0.492$ | $-0.900$ | $+109.125$ | $-115.081$ | $-143.392$ | $-471.899$ |
| $1.5$ | $1.068$ | $0.183$ | $1.710$ | $0.629$ | $+0.072$ | $+3.490$ | $-1.966$ | $-4.768$ | $-10.085$ |
| $2.0$ | $0.948$ | $0.144$ | $1.515$ | $0.719$ | $+0.014$ | $+0.261$ | $-0.078$ | $-0.369$ | $-0.582$ |
| $3.0$ | $0.766$ | $0.094$ | $1.332$ | $0.822$ | $+0.001$ | $+0.005$ | $-0.000$ | $-0.007$ | $-0.007$ |

*(For $h_A=1.34, F_\pi=92.4\text{ MeV}$ as in `1803.09613`, $\|2\Delta\|/\|1\Delta\| = 1.115, 0.978, 0.868, 0.702$ and $^3\text{H}(\Delta\text{-full N}^3\text{LO}) = -82.611, -1.343, -0.046, 0.000\text{ MeV}$ at $r = 1.0, 1.5, 2.0, 3.0\text{ fm}$.)*

---

### 2. Exact 6-Amplitude NNLO SFR $1/\tilde\Lambda$ Theorem

Under spectral function regularization (`nucl-th/0703087`), the asymptotic large-$\tilde\Lambda$ derivatives of the loop functions $(L^{\tilde\Lambda}, A^{\tilde\Lambda}, D^{\tilde\Lambda}, H^{\tilde\Lambda})$ satisfy
$$-\lim_{\tilde\Lambda\to\infty}\tilde\Lambda^2\frac{\partial}{\partial\tilde\Lambda}\Big(L^{\tilde\Lambda}(q),\,A^{\tilde\Lambda}(q),\,D^{\tilde\Lambda}(q),\,H^{\tilde\Lambda}(q)\Big) = \left(0,\,-\tfrac{1}{2},\,-\tfrac{\pi}{2\Delta},\,0\right).$$
Substituting into the complete NNLO $\Delta$-less and $\Delta$-full 2PE potentials and isolating the leading unabsorbed momentum powers ($q^4/\tilde\Lambda$ in $V_C, W_C$, since NNLO contacts absorb only $q^0, q^2$; $q^2/\tilde\Lambda$ in $V_T, W_T$, since NNLO tensor contacts absorb only $q^0$) gives exact closed-form coefficients:
- $C_{V_C}^{\rm dl} = -\frac{3 g_A^2 c_3^{\rm dl}}{32\pi F_\pi^4} = +2480.76\text{ GeV}^{-5}$, vs $C_{V_C}^{\rm df} = -\frac{3 g_A^2 c_3^{\rm df}}{32\pi F_\pi^4} + \frac{g_A^2 h_A^2}{24\pi\Delta F_\pi^4} + \frac{h_A^4}{54\pi\Delta F_\pi^4} - \frac{h_A^2 c_3^{\rm df}}{6\pi F_\pi^4} = +4493.65\text{ GeV}^{-5}$ (exact ratio **$1.811\times$**).
- $C_{W_C}^{\rm dl} = 0$, vs $C_{W_C}^{\rm df} = \frac{g_A^2 h_A^2}{72\pi\Delta F_\pi^4} - \frac{h_A^4}{324\pi\Delta F_\pi^4} = +502.63\text{ GeV}^{-5}$.
- $C_{V_T}^{\rm dl} = 0$, vs $C_{V_T}^{\rm df} = \frac{g_A^2 h_A^2}{96\pi\Delta F_\pi^4} - \frac{h_A^4}{432\pi\Delta F_\pi^4} = +376.98\text{ GeV}^{-3}$.
- $C_{W_T}^{\rm dl} = \frac{g_A^2 c_4^{\rm dl}}{64\pi F_\pi^4} = +279.46\text{ GeV}^{-3}$, vs $C_{W_T}^{\rm df} = \frac{g_A^2 c_4^{\rm df}}{64\pi F_\pi^4} + \frac{g_A^2 h_A^2}{288\pi\Delta F_\pi^4} + \frac{h_A^4}{2592\pi\Delta F_\pi^4} + \frac{h_A^2 c_4^{\rm df}}{144\pi F_\pi^4} = +359.99\text{ GeV}^{-3}$ (exact ratio **$1.288\times$**).

At realistic momentum transfer $q = 250\text{ MeV}$ across $\tilde\Lambda \in [600, 1000]\text{ MeV}$, the unabsorbed NNLO SFR spread ratios ($\Delta$-full/$\Delta$-less) are $V_C: 1.534\times$, $W_C: 2.257\times$, $V_T: 1.755\times$, $W_T: 1.145\times$. At N$^3$LO (where $q^4$ central and $q^2$ tensor contacts absorb those powers), the incomplete $\Delta$-full published-2PE-only ratios drop to $V_C: 0.872\times$, $W_C: 1.199\times$, $V_T: 1.561\times$, $W_T: 0.775\times$ (subject to revision once unpublished finite-$\Delta$ two-loop 2PE diagrams are added).

---

### 3. Exact Coordinate-Space Momentum-Dependent N$^3$LO 2PE 3NF

In momentum space (`1203.0067` Eq. (3.1); `1803.09613` Eq. (5.1)), the minimal static 2PE 3NF has the form
$$V_{2\pi}(\vec q_1, \vec q_3) = \frac{(\vec\sigma_1\cdot\vec q_1)(\vec\sigma_3\cdot\vec q_3)}{(q_1^2+M_\pi^2)(q_3^2+M_\pi^2)}\Big[\vec\tau_1\cdot\vec\tau_3\,\mathcal{A}(q_2) + (\vec\tau_1\times\vec\tau_3\cdot\vec\tau_2)(\vec q_1\times\vec q_3\cdot\vec\sigma_2)\,\mathcal{B}(q_2)\Big] + 5\text{ perms},$$
with $\vec q_2 = -(\vec q_1 + \vec q_3)$. At N$^3$LO, $\mathcal{A}^{(4)}_{\rm dl}(q_2), \mathcal{B}^{(4)}_{\rm dl}(q_2)$ (`1203.0067` Eq. (3.7)) involve polynomial terms plus $A(q_2)(2M_\pi^4 + 5M_\pi^2 q_2^2 + 2q_2^4)$ and $A(q_2)(4M_\pi^2 + q_2^2)$, while $\mathcal{A}^{(4)}_\Delta(q_2), \mathcal{B}^{(4)}_\Delta(q_2)$ (`1803.09613` Eq. (5.4)) involve polynomial + $\log(2\Delta/M_\pi)$ + $H(0)$ terms plus $D(q_2)(M_\pi^2 + 2q_2^2)(-2\Delta^2 + 2M_\pi^2 + q_2^2)$, $L(q_2)(M_\pi^2 + 2q_2^2)$, $D(q_2)(-4\Delta^2 + 4M_\pi^2 + q_2^2)$, and $L(q_2)$.

Using the exact Schwinger-parameter spectral representation $F(q_2) = \int_0^\infty dt_3\,e^{-t_3 q_2^2}\Phi_F(t_3)$ for $F \in \{A, D, L_{\rm sub}\}$ (with $L_{\rm sub}(q_2) = (L(q_2)-1)/q_2^2$, $t_3 = s^2$, and exact saddle-point-adapted Gauss quadrature in $t_1, t_2$), all 6D Fourier integrals
$$T_A^{(k)ab}(\vec x_1, \vec x_3) = \mathrm{FT}\!\left[\frac{q_1^a q_3^b (q_2^2)^k F(q_2)}{(q_1^2+1)(q_3^2+1)}\right], \qquad T_B^{(k)abc}(\vec x_1, \vec x_3) = \mathrm{FT}\!\left[\frac{q_1^a q_3^b (\vec q_1\times\vec q_3)^c (q_2^2)^k F(q_2)}{(q_1^2+1)(q_3^2+1)}\right]$$
are evaluated analytically in momentum space via Gaussian Wick contractions (exact to machine precision, using complex-step $-\partial_{t_3}$ for $T_B^{(1)}$). Projecting the resulting 64$\times$64 coordinate-space matrices onto the exact 20-operator basis $\tilde{\mathcal{G}}_1\dots\tilde{\mathcal{G}}_{20}$ of Epelbaum et al. (`1411.3612` Table I, where $\tilde{\mathcal{G}}_{20}$ is KGE13's $\tilde{\mathcal{G}}_{22}$) at equilateral $r = 1.0\text{ fm}$ yields residuals $2.04\times 10^{-15}$ ($\Delta$-less N$^3$LO) and $1.91\times 10^{-15}$ ($\Delta$-full N$^3$LO), activates **only** the exact 8 KGE18 operators $\{4, 6, 15, 16, 17, 18, 19, 20\}$, and reproduces all 8 profile functions in Figs. 4–5 of `1803.09613` (for KH LECs, $h_A=1.34, F_\pi=92.4\text{ MeV}$ at $r=1.0\text{ fm}$):
- $\mathcal{F}_4$: tree $-7.26$, $+Q^4$ $-6.25$, $+\epsilon^4$ $-7.71\text{ MeV}$;
- $\mathcal{F}_6$: tree $+9.41$, $+Q^4$ $-1.27$, $+\epsilon^4$ $-3.00\text{ MeV}$;
- $\mathcal{F}_{15}$: tree $+40.34$, $+Q^4$ $+21.90$, $+\epsilon^4$ $+13.76\text{ MeV}$;
- $\mathcal{F}_{16}$: tree $-32.96$, $+Q^4$ $+6.38$, $+\epsilon^4$ $+44.95\text{ MeV}$;
- $\mathcal{F}_{17}$: tree $-40.34$, $+Q^4$ $-13.33$, $+\epsilon^4$ $+6.00\text{ MeV}$;
- $\mathcal{F}_{18}$: tree $0.00$, $+Q^4$ $+1.23$, $+\epsilon^4$ $+1.58\text{ MeV}$;
- $\mathcal{F}_{19}$: tree $-16.71$, $+Q^4$ $+5.98$, $+\epsilon^4$ $+10.12\text{ MeV}$;
- $\mathcal{F}_{20}$: tree $-27.46$, $+Q^4$ $+0.44$, $+\epsilon^4$ $+4.64\text{ MeV}$.

---

### 4. Converged Minimal-Basis (`RKE18`) NN Potentials, Multi-Start Stability, and Fitted LECs

Reinert, Krebs & Epelbaum (`1711.08821`, Sec. 2 Eqs. (2.11)–(2.12)) proved that 3 of the 15 fourth-order ($Q^4$) NN contact operators—$D^{\rm off}_{^1S_0}(p'^2-p^2)^2$, $D^{\rm off}_{^3S_1}(p'^2-p^2)^2$, and $D^{\rm off}_{\epsilon_1}p^2(p'^2-p^2)$—are unitarily redundant on-shell and shift 2NF-only $^3$H binding via induced short-range 3NFs. In the previous submission (`#11803`), retaining these redundant operators in an 8-parameter $^3S_1$–$^3D_1$ fit with `max_nfev = 160` caused all six N$^3$LO fits to terminate unconverged (`status = 0`), and raising `max_nfev` to `2000` let the redundant off-shell parameters drift, shifting 2NF-only $B(^3\text{H})$ by up to $-1.27\text{ MeV}$ ($\Delta$-less at $500\text{ MeV}$: $7.8342 \to 6.5644\text{ MeV}$; $\Delta$-full at $550\text{ MeV}$: $8.7607 \to 8.1834\text{ MeV}$).

Adopting the **minimal non-redundant 21-contact RKE18 basis** ($D^{\rm off} = 0$, leaving 3 contacts in $^1S_0$, 6 in $^3S_1$–$^3D_1$, 3 in $^3P_2$–$^3F_2$, 2 in each uncoupled $P$ wave, and 1 in each $D$ wave), removing the artificial ridge penalty and evaluation cap (`max_nfev = 2000`, `xtol = ftol = gtol = 1e-11`), solving $\tilde C_{^1S_0}$ exactly on the zero-bound-state virtual-state branch, and enforcing exact $B_d = 2.224575\text{ MeV}$, all 48 consistent-regulator RKE18 fits (24 main LO–N$^3$LO models + 18 SFR variations + 6 alternative RKE18 Sec. 7 basis models) converge cleanly (`status > 0` on every channel, `nb_1S0 = 0`, `nb_3SD1 = 1`). For $\Delta$-full at N$^3$LO (denoted `dfull_N3LO*`), we include **strictly the published** LO–NNLO $\Delta$-full 2PE plus N$^3$LO nucleonic 2PE evaluated with exact $\Delta$-full Roy–Steiner LECs (`eta_sat = 0`, no ad-hoc interpolation).

#### Multi-Start Stability Audit (All 6 N$^3$LO RKE18 Models, 5 Distinct Starts per Channel)

| Model | $^1S_0$ Global (`max_rel`, sec/best) | $^3S_1$–$^3D_1$ Global (`max_rel`, `nfev`, cost) | $^3P_2$–$^3F_2$ Global (`max_rel`) | Weinberg $\eta_{\min}(^1S_0, ^3S_1\text{–}^3D_1)$ |
|---|---:|---:|---:|---:|
| `dless_N3LO(450)` | $5/5$ ($6.78\times 10^{-7}$, none) | $5/5$ ($1.67\times 10^{-7}$, 27, $1.447$) | $5/5$ ($1.09\times 10^{-8}$) | $(-0.16, -0.41)$ |
| `dless_N3LO(500)` | $5/5$ ($1.04\times 10^{-6}$, none) | $4/5$ ($1.15\times 10^{-6}$, 19, $1.472$) | $4/5$ ($3.49\times 10^{-8}$) | $(-0.51, -0.52)$ |
| `dless_N3LO(550)` | $4/5$ ($9.69\times 10^{-7}$, $9.5\times$) | $5/5$ ($3.45\times 10^{-6}$, 35, $2.125$) | $4/5$ ($1.75\times 10^{-8}$) | $(-1.50, -0.79)$ |
| `dfull_N3LO*(450)` | $4/5$ ($1.74\times 10^{-6}$, $216.6\times$) | $5/5$ ($4.29\times 10^{-6}$, 24, $3.689$) | $5/5$ ($2.75\times 10^{-8}$) | $(-0.12, -0.42)$ |
| `dfull_N3LO*(500)` | $5/5$ ($1.26\times 10^{-6}$, none) | $5/5$ ($1.13\times 10^{-6}$, 15, $2.415$) | $5/5$ ($4.21\times 10^{-8}$) | $(-0.29, -0.49)$ |
| `dfull_N3LO*(550)` | $5/5$ ($8.66\times 10^{-6}$, none) | $5/5$ ($2.04\times 10^{-4}$, 26, $2.216$) | $4/5$ ($2.59\times 10^{-8}$) | $(-0.69, -0.57)$ |

#### Fitted N$^3$LO RKE18 Canonical 21-Contact LECs ($\times 10^{-4}\text{ GeV}^{-2n}$, $\hat D_{^1S_0}=\hat D_{^3S_1}=\hat D_{^3SD_1}=0$, $\tilde\Lambda = 700\text{ MeV}$)

*(All LO–NNLO LECs for all 18 lower-order models are also printed verbatim by `verify.py` Table 4.1.)*

| Model | $\tilde C_{^1S_0}$ | $C_{^1S_0}$ | $D_{^1S_0}$ | $\tilde C_{^3S_1}$ | $C_{^3S_1}$ | $C_{^3SD_1}$ | $D_{^3S_1}$ | $D_{^3SD_1}$ | $D_{^3D_1}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dless_N3LO(450)` | $-0.1521$ | $+2.7348$ | $-10.369$ | $-0.1934$ | $+1.3435$ | $+0.5559$ | $-10.107$ | $-0.347$ | $+0.225$ |
| `dless_N3LO(500)` | $-0.1412$ | $+2.7357$ | $-9.837$ | $-0.1772$ | $+1.2715$ | $+0.5375$ | $-9.106$ | $-0.185$ | $-0.187$ |
| `dless_N3LO(550)` | $-0.1141$ | $+2.7796$ | $-8.632$ | $-0.1548$ | $+1.2069$ | $+0.5186$ | $-8.236$ | $-0.133$ | $-0.409$ |
| `dfull_N3LO*(450)` | $-0.2060$ | $+0.7850$ | $+8.744$ | $-0.1218$ | $-0.3008$ | $+0.4241$ | $+3.166$ | $-0.317$ | $+1.350$ |
| `dfull_N3LO*(500)` | $-0.2006$ | $+0.7386$ | $+9.421$ | $-0.1067$ | $-0.3813$ | $+0.4072$ | $+4.210$ | $-0.121$ | $+0.887$ |
| `dfull_N3LO*(550)` | $-0.1882$ | $+0.5970$ | $+11.242$ | $-0.0899$ | $-0.4730$ | $+0.3954$ | $+5.126$ | $-0.002$ | $+0.603$ |

| Model | $C_{^1P_1}$ | $D_{^1P_1}$ | $C_{^3P_0}$ | $D_{^3P_0}$ | $C_{^3P_1}$ | $D_{^3P_1}$ | $C_{^3P_2}$ | $D_{^3P_2}$ | $D_{^3PF_2}$ | $D_{^1D_2}$ | $D_{^3D_2}$ | $D_{^3D_3}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dless_N3LO(450)` | $+0.080$ | $+2.488$ | $+0.896$ | $+0.999$ | $-1.087$ | $+1.986$ | $-0.939$ | $+2.134$ | $+0.078$ | $-1.463$ | $-1.849$ | $-1.169$ |
| `dless_N3LO(500)` | $+0.092$ | $+2.149$ | $+0.904$ | $+1.018$ | $-1.076$ | $+1.681$ | $-0.952$ | $+2.457$ | $+0.007$ | $-1.332$ | $-1.351$ | $-1.046$ |
| `dless_N3LO(550)` | $+0.097$ | $+1.989$ | $+0.905$ | $+1.117$ | $-1.071$ | $+1.608$ | $-0.961$ | $+2.677$ | $-0.031$ | $-1.256$ | $-1.088$ | $-0.956$ |
| `dfull_N3LO*(450)` | $+0.864$ | $-0.408$ | $+1.681$ | $-2.756$ | $+0.065$ | $-2.329$ | $+0.068$ | $-1.975$ | $+0.157$ | $+0.364$ | $-0.618$ | $+0.110$ |
| `dfull_N3LO*(500)` | $+0.876$ | $-0.744$ | $+1.690$ | $-2.746$ | $+0.076$ | $-2.639$ | $+0.055$ | $-1.659$ | $+0.085$ | $+0.494$ | $-0.117$ | $+0.238$ |
| `dfull_N3LO*(550)` | $+0.881$ | $-0.896$ | $+1.692$ | $-2.664$ | $+0.081$ | $-2.722$ | $+0.047$ | $-1.448$ | $+0.047$ | $+0.570$ | $+0.148$ | $+0.331$ |

#### Phase-Shift RMS (deg), Deuteron Properties, EKM Spreads, and BUQEYE $\Lambda_b$ ($\Lambda=500, \tilde\Lambda=700\text{ MeV}$)

| Model | $S+P$ ($\le 200$) | $D$ ($\le 200$) | $F+G$ ($\le 250$) | All ($250$) | $A_S$ [fm$^{-1/2}$] | $\eta$ | $r_{\rm str}$ [fm] | $Q$ [fm$^2$] | $P_D$ [%] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dless_LO` | $12.129$ | $2.223$ | $0.529$ | $13.973$ | $0.8531$ | $0.0303$ | $1.913$ | $0.311$ | $7.33$ |
| `dless_NLO` | $3.091$ | $2.471$ | $0.496$ | $7.447$ | $0.8741$ | $0.0268$ | $1.953$ | $0.276$ | $3.69$ |
| `dless_NNLO` | $1.266$ | $1.277$ | $0.527$ | $4.084$ | $0.8794$ | $0.0265$ | $1.960$ | $0.277$ | $3.85$ |
| `dless_N3LO` | $0.400$ | $0.460$ | $0.732$ | $3.372$ | $0.8856$ | $0.0257$ | $1.973$ | $0.270$ | $3.45$ |
| `dfull_LO` | $12.129$ | $2.223$ | $0.529$ | $13.973$ | $0.8531$ | $0.0303$ | $1.913$ | $0.311$ | $7.33$ |
| `dfull_NLO` | $1.888$ | $1.537$ | $0.510$ | $5.266$ | $0.8784$ | $0.0266$ | $1.959$ | $0.276$ | $3.70$ |
| `dfull_NNLO` | $2.112$ | $1.153$ | $0.570$ | $6.370$ | $0.8807$ | $0.0266$ | $1.962$ | $0.278$ | $3.86$ |
| `dfull_N3LO*` (inc.) | $0.379$ | $0.436$ | $0.718$ | $3.210$ | $0.8851$ | $0.0258$ | $1.967$ | $0.271$ | $3.74$ |

- **Cutoff & SFR spreads vs EKM ($100$–$200\text{ MeV}$)**:
  - All 18 waves: `dless_NLO` ($\Delta_\Lambda/\text{EKM}=0.207, \Delta_{\tilde\Lambda}/\text{EKM}=0.077$), `dless_NNLO` ($0.411, 1.013$), `dless_N3LO` ($0.178, 0.854$); `dfull_NLO` ($0.220, 0.406$), `dfull_NNLO` ($0.491, 1.060$), `dfull_N3LO*` ($0.174, 0.321$).
  - $D+F+G$ waves: `dless_NLO` ($1.967, 0.465$), `dless_NNLO` ($2.372, 1.975$), `dless_N3LO` ($0.547, 0.843$); `dfull_NLO` ($1.773, 1.633$), `dfull_NNLO` ($3.706, 4.523$), `dfull_N3LO*` ($0.616, 0.800$).
- **BUQEYE Bayesian $\Lambda_b$ posteriors** ($\Lambda = 500\text{ MeV}$, `1904.10581` App. A):
  - **Complete NNLO `(2,3)`**: All 18 waves $\Delta$-less $550\,[524, 577]$ ($\bar c=3.64$) vs $\Delta$-full $713\,[675, 755]\text{ MeV}$ ($\bar c=2.28$); $S+P+D$ $486\,[458, 517]$ vs $587\,[547, 630]\text{ MeV}$; $F+G$ $633\,[589, 680]$ vs $871\,[807, 939]\text{ MeV}$.
  - **Conditional N$^3$LO$^*$ `(2,3,4)`** ($\Delta$-full incomplete): All 18 waves $499\,[482, 517]$ vs $520\,[503, 537]\text{ MeV}$; $S+P+D$ $500\,[479, 522]$ vs $497\,[477, 518]\text{ MeV}$; $F+G$ $497\,[471, 524]$ vs $572\,[540, 607]\text{ MeV}$.
- **Nucleonic two-loop $d_i$ sensitivity diagnostic** (swapping only the nucleonic two-loop integral between $d_i^{\rm df}$ and $d_i^{\rm dl}$ at $500\text{ MeV}$): $S+P$ RMS $0.3786$ vs $0.3899^\circ$, $D$ RMS $0.4358$ vs $0.4153^\circ$, $P_D$ $3.74\%$ vs $3.83\%$. We emphasize explicitly that this checks only the nucleonic $d_i$-dependent loop sensitivity and **cannot bound** the unpublished finite-$\Delta$ two-loop or $1/M_N\Delta$ diagrams.

---

### 5. Converged 5-Channel Faddeev $^3$H Benchmarks, EKM Truncation Errors, and First-Order 3NF Expectations

Using our 5-channel momentum-space Faddeev solver (validated against Malfliet–Tjon I–III: $B_d = 2.2299\text{ MeV}$ vs published $2.2307\text{ MeV}$, $B(^3\text{H}) = 8.5337\text{ MeV}$ vs published $8.536\text{ MeV}$, variational consistency $\langle H\rangle + B_t = +0.00046\text{ MeV}$), all 24 converged RKE18 2NF-only $^3$H binding energies satisfy $|\langle H\rangle + B_t| \le 0.0016\text{ MeV}$:

| Model | $\Lambda=450\text{ MeV}$ | $\Lambda=500\text{ MeV}$ | $\Lambda=550\text{ MeV}$ | $\Delta_\Lambda$ [MeV] | $\langle H\rangle + B_t(500)$ [MeV] |
|---|---:|---:|---:|---:|---:|
| `dless_LO` | $10.2258$ | $9.2381$ | $8.1478$ | $2.0780$ | $+0.00160$ |
| `dless_NLO` | $8.8134$ | $8.6312$ | $8.3649$ | $0.4484$ | $+0.00035$ |
| `dless_NNLO` | $8.7051$ | $8.5602$ | $8.4350$ | $0.2701$ | $+0.00102$ |
| `dless_N3LO` (RKE18) | $8.5656$ | $8.3418$ | $7.9922$ | $0.5735$ | $+0.00033$ |
| `dfull_LO` | $10.2258$ | $9.2381$ | $8.1478$ | $2.0780$ | $+0.00160$ |
| `dfull_NLO` | $8.7577$ | $8.6235$ | $8.5030$ | $0.2547$ | $+0.00096$ |
| `dfull_NNLO` | $8.5685$ | $8.4044$ | $8.2587$ | $0.3098$ | $+0.00119$ |
| `dfull_N3LO*` (RKE18, inc.) | $8.8306$ | $8.5884$ | $8.2796$ | $0.5510$ | $+0.00154$ |
| `dless_N3LO` (RKE18 alt.) | $8.7037$ | $8.5172$ | $8.3410$ | $0.3627$ | $< 0.004$ |
| `dfull_N3LO*` (RKE18 alt.) | $8.6366$ | $8.4766$ | $8.2816$ | $0.3550$ | $< 0.004$ |

**Explicit EKM 2NF-only $^3$H truncation-error derivation** (`Suite 5c`, $\Lambda=500\text{ MeV}$): Using the standard EKM prescription $\Delta B^{(n)} = \max(Q^{n+1}|B_{\rm LO}|, Q^{n-1}|B_{\rm NLO}-B_{\rm LO}|, \dots, Q|B^{(n)}-B^{(n-1)}|)$ with $Q = M_\pi^{\rm eff}/\Lambda_b$:
- $\Delta$-less ($B_{\rm LO}=9.238$, $\delta_2=0.607$, $\delta_3=0.071$, $\delta_4=0.218\text{ MeV}$): for $Q = 138/600 = 0.230$, $200/600 = 0.333$, and $200/500 = 0.400$, $\Delta B(\text{NNLO}) = 0.032, 0.114, 0.236\text{ MeV}$ and $\Delta B(\text{N}^3\text{LO}) = 0.050, 0.073, 0.095\text{ MeV}$.
- $\Delta$-full$^*$ ($B_{\rm LO}=9.238$, $\delta_2=0.615$, $\delta_3=0.219$, $\delta_4=0.184\text{ MeV}$): for the same three $Q$ values, $\Delta B(\text{NNLO}) = 0.050, 0.114, 0.236\text{ MeV}$ and $\Delta B(\text{N}^3\text{LO}^*) = 0.042, 0.061, 0.095\text{ MeV}$.

Note that these are **2NF-only** EKM truncation estimates (excluding 3NF contributions and 3N refits), and therefore should not be divided naively into unrefitted first-order perturbative 3NF expectations to claim a fixed multiple ("6 to 15$\times$", which we withdraw).

#### First-Order 5-Channel Coordinate-Space 3NF Expectations in $^3$H (`10x10x5` on $[0.15, 6.5]\text{ fm}$, MeV)

We evaluate exact momentum-dependent N$^3$LO 2PE and all six finite-$\Delta$ ring 3NFs simultaneously on **both** converged wave functions (`dfull_N3LO*(500)` with $B_t = 8.5884\text{ MeV}$ and `dless_N3LO(500)` with $B_t = 8.3418\text{ MeV}$) using `exp4` ($f_{\rm loc}(R_0)=\prod(1-e^{-(r_{ij}/R_0)^4})$) and LENPIC `SCS6` ($\prod[1-e^{-(r_{ij}/R_0)^2}]^6$):

**A. On converged `dfull_N3LO*(500)` wave function (`exp4` regulator, $R_0 \in [0.9, 1.2]\text{ fm}$)**:

| 3NF Component (1st-order pert.) | $R_0=0.9\text{ fm}$ | $R_0=1.0\text{ fm}$ | $R_0=1.1\text{ fm}$ | $R_0=1.2\text{ fm}$ | Spread |
|---|---:|---:|---:|---:|---:|
| 2PE: $\Delta$-full NLO (FM) | $-1.1922$ | $-0.8677$ | $-0.6177$ | $-0.4436$ | $0.7487$ |
| 2PE: $\Delta$-less NNLO (RS) | $-1.6619$ | $-1.2132$ | $-0.8672$ | $-0.6254$ | $1.0365$ |
| 2PE: $\Delta$-full NNLO (RS) | $-1.6667$ | $-1.2167$ | $-0.8697$ | $-0.6272$ | $1.0395$ |
| 2PE: $\Delta$-less N$^3$LO tree (RS $c_i$) | $-2.4373$ | $-1.7791$ | $-1.2716$ | $-0.9170$ | $1.5203$ |
| 2PE: $\Delta$-less N$^3$LO $Q^4$ loop (EXACT) | $+1.0472$ | $+0.6821$ | $+0.4455$ | $+0.3066$ | $0.7406$ |
| **2PE: $\Delta$-less N$^3$LO TOTAL (EXACT)** | **$-1.3901$** | **$-1.0969$** | **$-0.8261$** | **$-0.6104$** | **$0.7798$** |
| 2PE: $\Delta$-less N$^3$LO old fixed-LEC approx | $-1.5495$ | $-1.1303$ | $-0.8073$ | $-0.5819$ | $0.9676$ |
| 2PE: $\Delta$-full N$^3$LO tree (FM+RS $c_i$) | $-2.3204$ | $-1.6926$ | $-1.2091$ | $-0.8716$ | $1.4488$ |
| 2PE: $\Delta$-full N$^3$LO $\epsilon^4$ loop (EXACT) | $-0.0305$ | $-0.1014$ | $-0.1133$ | $-0.0952$ | $0.0828$ |
| **2PE: $\Delta$-full N$^3$LO TOTAL (EXACT)** | **$-1.3037$** | **$-1.1119$** | **$-0.8769$** | **$-0.6602$** | **$0.6436$** |
| 2PE: $\Delta$-full N$^3$LO old fixed-LEC approx | $-1.5127$ | $-1.1037$ | $-0.7885$ | $-0.5684$ | $0.9443$ |
| Ring: $\Delta$-less N$^3$LO ($Q^4$) | $+0.0467$ | $+0.0297$ | $+0.0194$ | $+0.0128$ | $0.0339$ |
| Ring: $\Delta$-less N$^4$LO ($Q^4+Q^5_{\rm RS}$) | $+1.1374$ | $+0.6969$ | $+0.4247$ | $+0.2575$ | $0.8799$ |
| Ring: $\Delta$-full $1\Delta$ ($h_A=1.40$) | $+1.2921$ | $+0.7432$ | $+0.4307$ | $+0.2495$ | $1.0426$ |
| Ring: $\Delta$-full $2\Delta$ ($h_A=1.40$) | $-2.0412$ | $-1.1722$ | $-0.6783$ | $-0.3918$ | $1.6494$ |
| $\quad\to$ `DD_N_even` ($\pi$-enhanced) | $-2.4600$ | $-1.4042$ | $-0.8084$ | $-0.4648$ | $1.9952$ |
| Ring: $\Delta$-full $3\Delta$ ($h_A=1.40$) | $-0.4492$ | $-0.2508$ | $-0.1417$ | $-0.0800$ | $0.3692$ |
| **Ring: TOTAL $\Delta$-full N$^3$LO ($h_A=1.40$)** | **$-1.1515$** | **$-0.6501$** | **$-0.3699$** | **$-0.2094$** | **$0.9421$** |
| Ring: TOTAL $\Delta$-full N$^3$LO ($h_A=1.34$) | $-0.8280$ | $-0.4661$ | $-0.2643$ | $-0.1489$ | $0.6792$ |
| **EQUAL-ORDER DIFF $\Delta$-full(N$^3$LO) $-$ $\Delta$-less(N$^3$LO)** | **$-1.1983$** | **$-0.6798$** | **$-0.3892$** | **$-0.2222$** | **$0.9760$** |
| EQUAL-ORDER DIFF ($h_A=1.34$) | $-0.8748$ | $-0.4958$ | $-0.2836$ | $-0.1617$ | $0.7130$ |
| CROSS-ORDER DIFF $\Delta$-full(N$^3$LO) $-$ $\Delta$-less(N$^4$LO) | $-2.2890$ | $-1.3470$ | $-0.7946$ | $-0.4669$ | $1.8221$ |

**B. On converged `dless_N3LO(500)` wave function (`exp4` regulator, $R_0 \in [0.9, 1.2]\text{ fm}$)**:
- Exact 2PE N$^3$LO: $\Delta$-less $-1.0043, -0.8599, -0.6930, -0.5444\text{ MeV}$ ($Q^4$ loop $+0.5369$ to $+0.2153\text{ MeV}$); $\Delta$-full $-1.0799, -0.9664, -0.7943, -0.6253\text{ MeV}$ ($\epsilon^4$ loop $-0.1544$ to $-0.1205\text{ MeV}$).
- Ring 3NFs ($h_A=1.40$): $\Delta$-less N$^3$LO $+0.0300, +0.0213, +0.0151, +0.0108\text{ MeV}$; $\Delta$-less N$^4$LO $+0.5429, +0.3890, +0.2675, +0.1795\text{ MeV}$; $\Delta$-full $1\Delta$ $+0.5472$ to $+0.1609$, $2\Delta$ $-0.8745$ to $-0.2538$, $3\Delta$ $-0.1809$ to $-0.0494\text{ MeV}$; total $\Delta$-full N$^3$LO ring $-0.4782, -0.3226, -0.2092, -0.1315\text{ MeV}$.
- **Equal-order ring diff $\Delta$-full(N$^3$LO) $-$ $\Delta$-less(N$^3$LO)**: **$-0.5082, -0.3439, -0.2244, -0.1423\text{ MeV}$** ($h_A=1.34$: $-0.3717$ to $-0.1036\text{ MeV}$). Cross-order diff $\Delta$-full(N$^3$LO) $-$ $\Delta$-less(N$^4$LO): $-1.0210, -0.7116, -0.4768, -0.3110\text{ MeV}$.

**C. LENPIC `SCS6` regulator cross-check ($\prod[1-e^{-(r_{ij}/R_0)^2}]^6$, $R_0 = 0.8, 0.9, 1.0\text{ fm}$)**:
- On `dfull_N3LO*(500)`: Exact 2PE $\Delta$-less $-0.4500, -0.2613, -0.1556\text{ MeV}$; Exact 2PE $\Delta$-full $-0.5127, -0.2924, -0.1711\text{ MeV}$; Equal-order ring diff $-0.0983, -0.0376, -0.0147\text{ MeV}$; Cross-order ring diff $-0.2221, -0.0906, -0.0383\text{ MeV}$.
- On `dless_N3LO(500)`: Exact 2PE $\Delta$-less $-0.4158, -0.2594, -0.1628\text{ MeV}$; Exact 2PE $\Delta$-full $-0.4869, -0.2981, -0.1843\text{ MeV}$; Equal-order ring diff $-0.0794, -0.0340, -0.0149\text{ MeV}$; Cross-order ring diff $-0.1824, -0.0832, -0.0392\text{ MeV}$.

The factor-of-2 difference between `dfull_N3LO*(500)` and `dless_N3LO(500)` under `exp4` (vs $1.3\%$ agreement under the softer `SCS6` regulator at $R_0 = 1.0\text{ fm}$) confirms that short-range ($r \lesssim 1.2\text{ fm}$) wave-function correlation differences strongly affect unrefitted first-order 3NF expectations; any definitive quantitative binding shift requires the missing $2\pi$-$1\pi$ and short-range 3NFs plus a full non-perturbative refit of $(c_D, c_E)$ and N$^3$LO 3NF contacts.

---

## Verification

All numerical and symbolic claims are verified end-to-end by the self-contained script `verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network calls), executed from `/tmp` via `python3 -W error -u verify.py`, which exits `0` with zero warnings in `216.8 s` (`< 5 min`):

- **Suite 1 (`0.02 s`)**: Exact 720-ordering Okubo TOPT vs Hadamard $J_{\rm even}$, $A_{DD}$, $A_{DC}$ ($\max|\text{err}| \le 3.23\times 10^{-15}$); exact KGE18 UT cancellation of $A_{DC}$ (ratio $-1.000000000000$); KGE13 Eq. (4.6) identity check ($5.55\times 10^{-17}$).
- **Suite 2 (`20.29 s`)**: All six finite-$\Delta$ N$^3$LO ring 3NFs: sparse vs dense $0.00$, static decoupling $5.05\times 10^{-14}\text{ MeV}$, Hermiticity $0.00$, exact `DD_N_even` scalar check ($0.00$), $|\cos(\text{DD\_N\_even}, 1\Delta)| = 3.47\times 10^{-17}$, KGE13 20-op projection residual $1.01\times 10^{-13}$, equilateral tables for both $h_A = 1.40$ and $1.34$.
- **Suite 3 (`0.17 s`)**: Exact 6-amplitude NNLO SFR $1/\tilde\Lambda$ theorem ($\max|\text{err}| < 10^{-5}$); realistic SFR spread ratios; KGE18 momentum-space $\mathcal{A}_\Delta^{(4)}, \mathcal{B}_\Delta^{(4)}$ decoupling and RS comparison; exact coordinate-space N$^3$LO 2PE 3NF projection onto the 20-operator `1411.3612` Table I basis (residuals $\le 2.04\times 10^{-15}$, exact 8 nonzero operators matching KGE18 Figs. 4–5).
- **Suite 4 (`20.69 s`)**: Exact reproduction of all four published potentials of Nosyk–Entem–Machleidt (`2107.06452`, $\max|\Delta B_d| = 3.0\text{ eV}$, $\max|\Delta\delta| = 0.0050^\circ$); subtracted N$^3$LO football dispersion sign test ($2.27\times 10^{-5}$); strict convergence (`status > 0` on every channel, `nb_1S0 = 0`, `nb_3SD1 = 1`) of all 48 RKE18 models; 5-start stability audit on all 6 N$^3$LO models; full printout of all fitted LECs; old redundant 8-param (`160` vs `2000` evals) diagnostic; EKM spreads and BUQEYE $\Lambda_b$ posteriors.
- **Suite 5 (`174.29 s`)**: Malfliet–Tjon I–III benchmark ($B_d = 2.2299$, $B_t = 8.5337\text{ MeV}$, $\langle H\rangle + B_t = +0.00046\text{ MeV}$); all 24 converged RKE18 LO–N$^3$LO 2NF-only $^3$H binding energies ($|\langle H\rangle + B_t| \le 0.0016\text{ MeV}$); alternative RKE18 minimal basis and old 8-param (`160` vs `2000` evals) $^3$H diagnostics; explicit EKM $^3$H truncation-error table; shared-pass `10x10x5` exact momentum-dependent N$^3$LO 2PE + 6-topology ring $^3$H expectations on both `dfull_N3LO*(500)` and `dless_N3LO(500)` for `exp4` and `SCS6`, plus `8x8x4` vs `10x10x5` spatial quadrature convergence audit (`2PE_Q4_loop` diff $+0.0059\text{ MeV}$, `Q5_dless` diff $-0.0048\text{ MeV}$, `1Delta`/`2Delta`/`3Delta` within $6\text{–}8\%$).

---

## Sources

Only primary sources directly opened and verified during this work are cited:

1. R. Machleidt & F. Sammarruca, *Recent advances in chiral EFT based nuclear forces and their applications*, Prog. Part. Nucl. Phys. **137**, 104117 (2024), [`arXiv:2402.14032`](https://arxiv.org/abs/2402.14032) (Sec. 2.4, Tables 1–2).
2. H. Krebs, A. M. Gasparyan & E. Epelbaum, *Three-nucleon force in chiral EFT with explicit $\Delta(1232)$ degrees of freedom: Longest-range contributions at fourth order*, Phys. Rev. C **98**, 014003 (2018), [`arXiv:1803.09613`](https://arxiv.org/abs/1803.09613) (Sec. V–VII, Figs. 4–5, Appendix A).
3. J.-X. Wang, X.-L. Ren, L.-S. Geng & J. Meng, *Enhancement of deltaful two-pion exchange nuclear forces*, Commun. Theor. Phys. **76**, 085301 (2024), DOI [`10.1088/1572-9494/ad5716`](https://doi.org/10.1088/1572-9494/ad5716), [`arXiv:2407.17069`](https://arxiv.org/abs/2407.17069).
4. P. Reinert, H. Krebs & E. Epelbaum, *Semilocal momentum-space regularized chiral two-nucleon potentials up to fifth order*, Eur. Phys. J. A **54**, 86 (2018), [`arXiv:1711.08821`](https://arxiv.org/abs/1711.08821) (Sec. 2 Eqs. (2.11)–(2.12), Sec. 7).
5. H. Krebs, E. Epelbaum & U.-G. Meißner, *Nuclear forces with $\Delta$-excitations up to next-to-next-to-leading order I: peripheral nucleon-nucleon waves*, Eur. Phys. J. A **32**, 127 (2007), [`arXiv:nucl-th/0703087`](https://arxiv.org/abs/nucl-th/0703087).
6. E. Epelbaum, H. Krebs & U.-G. Meißner, *$\Delta$-excitations and the three-nucleon force*, Nucl. Phys. A **806**, 65 (2008), [`arXiv:0712.1969`](https://arxiv.org/abs/0712.1969).
7. V. Bernard, E. Epelbaum, H. Krebs & U.-G. Meißner, *Subleading contributions to the chiral three-nucleon force I: long-range terms*, Phys. Rev. C **77**, 064004 (2008), [`arXiv:0712.1967`](https://arxiv.org/abs/0712.1967); *II: short-range terms and relativistic corrections*, Phys. Rev. C **84**, 054001 (2011), [`arXiv:1108.3816`](https://arxiv.org/abs/1108.3816).
8. H. Krebs, A. Gasparyan & E. Epelbaum, *Chiral three-nucleon force at N$^4$LO I: Longest-range contributions*, Phys. Rev. C **85**, 054006 (2012), [`arXiv:1203.0067`](https://arxiv.org/abs/1203.0067); *II: Intermediate-range contributions*, Phys. Rev. C **87**, 054007 (2013), [`arXiv:1302.2872`](https://arxiv.org/abs/1302.2872).
9. E. Epelbaum, A. M. Gasparyan, H. Krebs & W. Glöckle, *Three-nucleon force at large distances: Insights from chiral effective field theory and the large-$N_c$ expansion*, Phys. Rev. C **91**, 024001 (2015), [`arXiv:1411.3612`](https://arxiv.org/abs/1411.3612) (Table I).
10. D. R. Entem, N. Kaiser, R. Machleidt & Y. Nosyk, *Peripheral nucleon-nucleon scattering at fifth order of chiral perturbation theory*, Phys. Rev. C **91**, 014002 (2015), [`arXiv:1411.5335`](https://arxiv.org/abs/1411.5335) (Appendix D); D. R. Entem, R. Machleidt & Y. Nosyk, *High-quality two-nucleon potentials up to fifth order of the chiral expansion*, Phys. Rev. C **96**, 024004 (2017), [`arXiv:1703.05454`](https://arxiv.org/abs/1703.05454) (Tables 10, 12–13).
11. Y. Nosyk, D. R. Entem & R. Machleidt, *Nucleon-nucleon potentials from $\Delta$-full chiral EFT and implications*, Phys. Rev. C **104**, 054001 (2021), [`arXiv:2107.06452`](https://arxiv.org/abs/2107.06452).
12. M. Piarulli et al., *Minimally nonlocal nucleon-nucleon potentials with chiral two-pion exchange including $\Delta$ resonances*, Phys. Rev. C **91**, 024003 (2015), [`arXiv:1412.6446`](https://arxiv.org/abs/1412.6446).
13. N. Kaiser, S. Gerstendörfer & W. Weise, *Peripheral NN-scattering: role of delta-excitation, correlated two-pion and vector meson exchange*, Nucl. Phys. A **637**, 395 (1998), [`arXiv:nucl-th/9802071`](https://arxiv.org/abs/nucl-th/9802071); N. Kaiser, *Three-pion exchange nucleon-nucleon potential with $\Delta$-isobar excitations*, Phys. Rev. C **92**, 014002 (2015), [`arXiv:1504.05131`](https://arxiv.org/abs/1504.05131).
14. A. Ekström et al., *$\Delta$ isobars and nuclear saturation*, Phys. Rev. C **97**, 024332 (2018), [`arXiv:1707.09028`](https://arxiv.org/abs/1707.09028); W. G. Jiang et al., *Accurate bulk properties of nuclei from $A=2$ to $\infty$ from potentials with $\Delta$ isobars*, Phys. Rev. C **102**, 054001 (2020), [`arXiv:2006.16774`](https://arxiv.org/abs/2006.16774); I. Svensson, A. Ekström & C. Forssén, *Inference of the low-energy constants in $\Delta$-full chiral effective field theory including a correlated truncation error*, Phys. Rev. C **108**, 054001 (2023), [`arXiv:2304.02004`](https://arxiv.org/abs/2304.02004).
15. J. A. Melendez, S. Wesolowski & R. J. Furnstahl, *Bayesian truncation errors in chiral effective field theory: nucleon-nucleon observables*, Phys. Rev. C **96**, 024003 (2017), [`arXiv:1704.03308`](https://arxiv.org/abs/1704.03308); J. A. Melendez, R. J. Furnstahl, D. R. Phillips, M. T. Pratola & S. Wesolowski, *Quantifying correlated truncation errors in effective field theory*, Phys. Rev. C **100**, 044001 (2019), [`arXiv:1904.10581`](https://arxiv.org/abs/1904.10581) (Appendix A).
16. C. Huesmann, H. Krebs & E. Epelbaum, *Subleading $D$-like three-nucleon forces in $\Delta$-full chiral effective field theory* (2026), [`arXiv:2602.12879`](https://arxiv.org/abs/2602.12879).

---

## Comparison with known results

- **Published $\Delta$-full 2NF benchmarks (`2107.06452`, `2006.16774`, `2304.02004`)**: Our NN solver reproduces all four published $\Delta$NNLO potentials of Nosyk–Entem–Machleidt (`2107.06452`) to $\le 3.0\text{ eV}$ in $B_d$ and $\le 0.0050^\circ$ in phase shifts. Our complete LO–NNLO BUQEYE breakdown scale $\Lambda_b = 713\,[675, 755]\text{ MeV}$ ($\Delta$-full) vs $550\,[524, 577]\text{ MeV}$ ($\Delta$-less) aligns quantitatively with the Bayesian NNLO $\Delta$-full inference of Svensson et al. (`2304.02004`, $\Lambda_b \approx 600\text{–}700\text{ MeV}$).
- **Published N$^3$LO 2NF contact structure (`1711.08821`, `1703.05454`)**: Removing the 3 unitarily redundant $Q^4$ NN contacts identified by Reinert, Krebs & Epelbaum (`1711.08821` Sec. 2) resolves the off-shell degeneracy that caused the previous 8-parameter $^3S_1$–$^3D_1$ fits to drift. Our converged 2NF-only $^3$H cutoff spread at N$^3$LO ($0.5735\text{ MeV}$ canonical / $0.3627\text{ MeV}$ alternative for $\Delta$-less) and off-shell shift ($0.11\text{–}0.35\text{ MeV}$) are fully consistent with the known EMN17 (`1703.05454` Tables 12–13: $B(^3\text{H}) = 8.09, 7.85, 7.77\text{ MeV}$, $\Delta_\Lambda = 0.32\text{ MeV}$) and RKE18 off-shell scale.
- **Published N$^3$LO $\Delta$-full 2PE 3NF (`1803.09613`, `1411.3612`, `1203.0067`)**: Our exact coordinate-space momentum-dependent N$^3$LO 2PE 3NF reproduces all 8 nonvanishing coordinate-space profile functions of Krebs, Gasparyan & Epelbaum (`1803.09613` Figs. 4–5) in the 20-operator basis of `1411.3612`, confirming KGE18's conclusion that $\Delta$-full 2PE 3NF is well approximated by resonance saturation in $^3$H ($-1.1119$ vs $-1.0969\text{ MeV}$ at $R_0=1.0\text{ fm}$ on `dfull*`), while extending KGE18 by evaluating the exact 5-channel $^3$H expectation values of both the momentum-dependent N$^3$LO 2PE 3NF and the previously uncomputed six finite-$\Delta$ N$^3$LO ring 3NF topologies.
- **Unpublished fourth-order pieces (`2402.14032`, `1803.09613` Sec. VII, `2602.12879`)**: Huesmann, Krebs & Epelbaum (`2602.12879`, Feb 2026) confirm that intermediate-range ($2\pi$-$1\pi$, ring) and short-range N$^3$LO $\Delta$-full 3NFs (along with finite-$\Delta$ two-loop and $1/M_N\Delta$ 2PE 2NFs) remain incomplete in the published literature; our partial result is strictly aligned with this state of the field.
- **Prior Physics Commons submission (`#11803`)**: This revision resolves all three reviewer critiques on issue `#11803` (detailed item-by-item in `CHANGES.md`), withdrawing the unconverged 2NF $^3$H cutoff-spread contrast, the invalid `eta_sat` two-loop bound, the overall convergence verdict, the fixed-LEC NNLO-form N$^3$LO 2PE approximation, the cross-order `-1.03 MeV` ring headline, and the unsubstantiated "6–15$\times$ truncation error" claim.
