# PC-000012 (PC-12): How physical evolution emerges in canonical quantum gravity

**Claim:** `partial result` (Revision 2, addressing GitHub issue #11456)

## Overview of Files

- **`submission/SOLUTION.md`** — Full write-up, derivations, verification summary, opened primary sources, and comparison with known results.
- **`submission/verify.py`** — Self-contained verification script (Python 3 stdlib + `numpy` + `scipy` only, zero network, ~21 s) reproducing every formula, rational coefficient, 120-digit prefactor, PDE/ODE benchmark, and experimental threshold in `SOLUTION.md`.
- **`submission/CHANGES.md`** — Point-by-point summary of Revision 2 changes addressing both reviewer requests on issue #11456, plus drop-in synchronized replacement text for the issue body.

## Summary of Verified Results

1. **General Curved-Minisuperspace Reduction in Hamilton–Jacobi Action Coordinates & Formal All-Orders $\sigma_3$-FW Construction (Theorem 1):**
   - **Arbitrary $V(Q) > 0$ (Part A):** In Hamilton–Jacobi action coordinates $s := -W_0(Q)$, $G^{ab}(\partial_a W_0)(\partial_b x^i) = 0$, the metric is strictly block-diagonal ($\tilde G_{ss} = -\frac{1}{2V(s,x)}$, $\tilde G_{si} = 0$, $\tilde G_{ij} = g_{ij}(s,x)$) with no symmetry restriction on $V(Q)$; rescaling $\Phi = (2Vg)^{1/4}\Psi$ maps $\hat H\Psi = 0$ identically to $[\hbar^2\partial_s^2 + M^2 I + 2M(\hat h_0 + M^{-1}\hat h_1)]\Phi = 0$.
   - **Proper-time subclass $\partial_i V = 0$ (Part B):** WKB proper-time orthogonal coordinates ($\tilde G_{00} = -2V$, $\tilde G_{0i} = 0$, `2205.09147`) satisfy Schwarz's integrability condition $\partial_t\partial_i W_0 = \partial_i\partial_t W_0$ if and only if $\partial_i V = 0$.
   - **Formal asymptotic status & domain:** The all-orders $\sigma_3$-pseudo-unitary Foldy–Wouthuysen (FW) recursion is a **formal asymptotic $1/M$ construction** (diverging factorially as $k \to \infty$), with an explicit fixed-order Duhamel norm-drift bound $\Delta N_+ = \|\tilde\phi_{-,N}\|^2 \le \tilde C_N M^{-2N-2}$ for bounded smooth gap-separated operator families. For de Sitter perturbations, $\hat\Omega^2(\eta) > 0$ holds strictly on $L^2(\mathbb{R})$ only subhorizon ($|k\eta| > \sqrt{2}$) and **fails** for $|k\eta| < \sqrt{2}$. The finite-order $s$-dependent Faddeev–Popov metric $\widehat{|\Delta|}_N(s)$ quantifies the $O(M^{-1})$ superposition defect of flat-measure Born–Oppenheimer normalization, while leaving Mostafazadeh's exact nonstationary non-unitarity theorem (`gr-qc/0306003`) on the full two-branch space unresolved.

2. **Closed-Form Non-Commuting NNLO ($O(M^{-2})$) Effective Hamiltonians, Faddeev–Popov Measure, and Unitary Intertwiner (Theorem 2):**
   - Closed-form NNLO formulas for $\widehat{|\Delta|}_2$, $\hat H_{\rm eff}^{\rm FW}$, $\hat H_{\rm eff}^{\rm polar}$, and unitary intertwiner $\hat U_2$ in both action time $s$ (arbitrary $V(s,x) > 0$, verified against the exact 2D curved WDW PDE to $O(M^{-3})$) and proper time $t$ ($\partial_i V = 0$, reproducing $2V(t)\hat H_{{\rm eff},s}^{\rm polar} \equiv \hat H_{\rm eff}^{\rm polar}(t)$ to $1.29\times 10^{-16}$), featuring opposite-sign Hermitian commutators $\pm\frac{i\hbar}{8M^2}[\hat h_0,\partial_s\hat h_0]$ (resp. $\pm\frac{i\hbar}{32M^2V^2}[\hat H_m,\dot{\hat H}_m]$). Fixed physical observables transformed covariantly ($\hat O_{\rm FW} = \hat U_2\hat O_{\rm polar}\hat U_2^\dagger$) agree identically in both frames; bare configuration operators define distinct NNLO quantizations.

3. **Basis-Dependent Prefactors of Optimal-Truncation Adiabatic Remainders in Iterative $\sigma_3$-FW Frames vs. Known Asymptotics and the Exact Milne Linear Frame (Theorem 3):**
   - **Known results (cited, not claimed as new):** The squared optimal-truncation Hankel remainder $|R_\ell^-(\nu,z)|^2 \sim \cos^2(\nu\pi)\frac{1}{2\pi z}e^{-4z}$ ($|\ell-2z|$ bounded) follows from **DLMF §10.17(v)** (Eqs. 10.17.13, 10.17.16–10.17.18; §2.11(iii) Eq. 2.11.13); optimal truncation of the WKB series ($n_{\max} = \min|\int^{t_i}\omega\,dt|$, error $\sim n_{\max}^{-1/2}e^{-2n_{\max}}$) is treated in **Winitzki (`arXiv:gr-qc/0510001`)**; and superadiabatic bases, including in de Sitter space, are treated in **Dabrowski & Dunne (`arXiv:1405.0302`)**. In the global exact Milne linear frame ($W(a) = \frac{1}{2|\Phi_{\rm exact}|^2}$), $\psi_-^{\rm exact} \equiv 0$ ($< 10^{-228}$), confirming that nonvanishing remainders are specific to local truncated adiabatic bases and do **not** resolve Mostafazadeh's theorem (`gr-qc/0306003`).
   - **New computation claimed here (basis-dependent prefactors only):** Against 120-digit benchmarks confirming $C_{\rm Hankel} = 0.999963$ ($\ell_{\rm opt}=2z+1$) and $1.000028$ ($\ell=2z$, exact $1$, DLMF §10.17(v)) and $C_{\rm WKB} = 0.999891 \to 1$ ($z^{-2}$-ordered WKB / Dabrowski–Dunne basis, $j_{\rm opt} = z - 1$), our iterative $\sigma_3$-FW recursion on de Sitter $H_0^{(2)}(z)$ up to $z = 25$ ($\sim 10^{-46}$) yields distinct basis- and clock-dependent $O(1)$ prefactors: $C_{\rm FW}^{(a)} \approx 1.0416$ in scale-factor time $a$ ($k_{\rm opt} = 2z$, crossing $1.000$ at $z = 15$) vs. $C_{\rm FW}^{(z)} \approx 0.3669$ in Hamilton–Jacobi time $z$ ($k_{\rm opt} = 2z - 1$, $2.84\times$ smaller), plus $\nu$-dependent ratios at $z = 6$ for $\nu \in \{0, 1/6, 1/4, 1/2\}$.

4. **NNLO ($O(\kappa^2)$) De Sitter Mukhanov–Sasaki Dynamics, $C_2 = \frac{20}{3}$, Operator-Positivity Domain, and Gribov Tail (Theorem 4):**
   - Derives the unitary NNLO Hamiltonians (new squeezing term $\pm\frac{\kappa^2 H_0^4\eta^5}{4}\{\hat v_k,\hat\pi_k\}_+$) and norm-conserving Gaussian+quartic+sextic ODEs extending `2011.06426`.
   - Verifies exact covariant unitary equivalence ($\le 5.6\times 10^{-16}$) vs. the bare-$\hat v_k^2$ NNLO quantization shift $-\frac{3\kappa^2 H_0^4\eta^6}{1+k^2\eta^2}$ (decaying as $a^{-6}$).
   - Proves symbolically over $\mathbb{Q}[A,B,L,\pi]$ that $C_2 = \frac{20}{3}$ and $C_1 = -\frac{89}{3} + \frac{40}{3}\gamma_E + \frac{16}{3}\log 2$ ($\Delta C_1(\hat H_k^3) = -\frac{15}{4}$): this **rules out only simple exponentiation** $\exp(\kappa\delta_k^{(1)})$ ($C_2 = 2$), **not** general Dynamical Renormalization Group (DRG) resummation (e.g., $(1+\frac{14}{3}u)^{-3/7}$ matches through $O(\kappa^2)$), so full DRG resummability remains open.
   - Identifies the early-time $|\eta|^5$ cutoff ($|\eta_{\rm in}| < (\kappa H_0^2 k)^{-1/4}$), operator positivity failure for $|k\eta| < \sqrt{2}$, and frozen Gribov tail $P_{\rm Gribov}(k) = \operatorname{erfc}(\sqrt{(k/k_\star)^3/(2\kappa H_0^2)})$.

5. **Mathematical Audit & Experimental Thresholds for Barontini's Cold-Atom WDW Platform (*Phys. Rev. Research* 8, L022047 (2026), `doi:10.1103/1h9j-df4k`, `arXiv:2509.07745v3`) (Theorem 5):**
   - Proves Eq. (4) is elliptic ($E_{\min} = 12497.41\,\hbar\omega_x > 0$, no zero-energy propagating modes), Eq. (6) is strictly unitary for all $\partial_\tau\Lambda \neq 0$ (lapse reparametrization $d\tilde\tau = \Lambda\,d\tau$), and printed $\alpha \simeq 5\times 10^8\,\text{m}^{-1}\text{kg}$ omits $m_{\rm Rb}$ ($\alpha_{\rm phys} = 7.216\times 10^{-17}\,\text{kg\,m}^{-1}$). Derives exact hyperbolic-WDW NLO coefficients ($c_{\rm FW}^{\rm bare}=-1/2, c_{\rm pol}^{\rm bare}=+1, c_{\rm FW}^{\rm LB}=-21/32, c_{\rm pol}^{\rm LB}=+27/32$) and 5% observability thresholds ($N_{\rm crit} = 57.9\text{–}463.1$ atoms for NLO dispersion; $1.76\text{–}14.10$ atoms for FV branch mixing; Barontini's $N=2.4\times 10^4$ run has $\epsilon_{\rm NLO} \le 1.21\times 10^{-4}$).

## Scope Boundary (Not Claimed Solved Here)

- Infinite-dimensional $3+1$D gravitational superspace and the Dirac hypersurface-deformation algebra;
- Non-perturbative reconciliation with Mostafazadeh's exact nonstationary non-unitarity theorem (`gr-qc/0306003`) on the full two-branch solution space;
- General Dynamical Renormalization Group (DRG) resummability of de Sitter superhorizon secular logarithms at $O(\kappa^3)$ and beyond;
- Closed-form analytic derivation of the iterative $\sigma_3$-FW prefactors $C_{\rm FW}^{(a)}, C_{\rm FW}^{(z)}$ beyond 120-digit $z \le 25$ numerics;
- Multi-mode cross-interaction UV renormalization, cubic $O(v^3)$ perturbation vertices, and global non-perturbative dynamics across Gribov horizons / classical turning points.

## Reproduce

```bash
python3 -W error -I submission/verify.py
```

Requires only Python 3 standard library (`time`, `fractions`, `decimal`), `numpy`, and `scipy` (no network access; runtime ~21 s, exit code `0`).
