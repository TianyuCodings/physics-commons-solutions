# Revision Summary for PC-001851 (Issue #11680)

This document summarizes every change made in Revision 1 of `SOLUTION.md` and `verify.py` in direct response to the three numbered reviewer requests on [Issue #11680](https://github.com/OpenRSI-Foundation/physics-commons/issues/11680).

---

## Reviewer Request 1
> *Please narrow the statement that the re-arrest result is settled for monotone spatially nonlocal bounded MCT in general. Your Section 2.2 allows leg correlation alpha in [-1, 1], but the results use only [0, 1]. For the kernel with v = -u (alpha = -1), which is non-negative, symmetric and normalized, a 1D planar front with F2 melts the whole glass, both on a lattice (the site next to the liquid has M = 0, and so on inductively) and in a numerical iteration with a Gaussian kernel at v = 4.3 to 20. Theorem 1 does not supply the positive sub-solution that re-arrest needs, so either derive from the hard-sphere dynamics which spatial kernel applies or state the result only for the kernels you computed.*

### How Addressed
1. **Withdrew the over-general claim** that re-arrest holds for all monotone spatially nonlocal bounded MCT kernels in general.
2. **Proved Theorem 1B (Exact First-Quadrant Dichotomy)** (`SOLUTION.md`, Derivation §2.2; verified in `verify.py` §2A–2B, §2E):
   - Defined the first-quadrant kernel mass $p_{++}^\ge[K] \equiv \iint_{u \ge 0, v \ge 0} K(u, v)\,du\,dv \in [0, 1]$.
   - **When $p_{++}^\ge[K] > 0$ (pinning proved analytically):** Constructed the explicit strictly positive step sub-solution $f^*(x) = f_+(v\,p_{++}^\ge)\mathbf{1}_{x > 0}$ for $F_2$ whenever $v \ge 4/p_{++}^\ge$ (and $f_k^*(x) = f_k^{\text{bulk}}(p_{++}^\ge W(\phi))\mathbf{1}_{x > 0}$ for $M$-mode hard spheres), supplying the exact positive sub-solution needed by Theorem 1A and proving $v_{\text{pin}}[K] \le 4/p_{++}^\ge < \infty$. For the bivariate Gaussian family $K_\alpha$, Sheppard's formula gives $p_{++}(\alpha) = \frac{1}{4} + \frac{1}{2\pi}\arcsin\alpha > 0$ for all $\alpha \in (-1, 1]$.
   - **When $p_{++}^\ge[K] = 0$ (total melting proved analytically and numerically, explicitly verifying the reviewer's $\alpha = -1$, $v = -u$ counterexample):**
     - *1D lattice* ($M_i = v f_{i-1} f_{i+1}, f_0 = 0$): inductive proof $f_i \equiv 0$ for all $v > 0$, verified at $v = 5, 20, 1000$.
     - *Continuum* ($K$ supported in $\{uv \le 0\}$ with $p_{++}^\ge = 0$ and bounded marginal $C_{\text{marg}}$): 4-line Volterra–Gronwall proof showing $f(x) \le (2 v C_{\text{marg}} x)^n / n! \to 0 \implies f(x) \equiv 0$ for all finite $v > 0$ (and identically $f_k(x) \equiv 0$ for all $\phi < 1$ in full $M$-mode hard spheres).
     - *Discrete-grid artifact resolved analytically:* proved that discretizing Gaussian $K_{-1}$ on spacing $\Delta x$ creates a $u = 0$ atom $k_0(\Delta x) \approx \Delta x/(\sqrt{2\pi}\ell)$ yielding an exact spurious self-pinning threshold $v_{\text{pin}}^{\text{grid}}(-1; \Delta x) = 4/k_0(\Delta x) = 4\sqrt{2\pi}\,\ell/\Delta x \to \infty$ as $\Delta x \to 0$, verified in `verify.py` §2B at $\ell/\Delta x = 4$ ($40.11$), $8$ ($80.21$), and $16$ ($160.42$), with total melting verified at $v = 4.3, 5, 10, 20, 50$ ($\ell/\Delta x = 8$).
3. **Mapped the complete $\alpha \in [-1, 1]$ phase diagram and reconciled the gradient ODE with nonlocal $K_\alpha$** (`SOLUTION.md`, Derivation §2.3; `verify.py` §2A, §2E):
   - Showed that the 2nd-order gradient ODE first integral $I_\alpha(v) = 0$ converges **iff $\alpha > -1/2$** ($v_{\text{coex}}^{\text{ODE}} = 4.20512, 4.36733, 4.91081, 6.05099, 14.82100$ at $\alpha = 1, 0.5, 0, -0.25, -0.45$, diverging as $(2\alpha+1)^{-1}$ at $\alpha \to -1/2^+$), whereas the exact nonlocal bivariate Gaussian $K_\alpha$ allows a jump $f(0^+) > 0$ and pins throughout $\alpha \in (-1, 1]$:
     - **$F_2$ (`verify.py` §2A):** $v_{\text{pin}}^{\text{Gauss}} = 4.20425$ ($+1.0$), $4.36581$ ($+0.5$), $4.72787$ ($0.0$), $5.09381$ ($-0.25$), $5.78390$ ($-0.50$), $7.52234$ ($-0.75$), $11.24487$ ($-0.90$), $\infty$ ($-1.0$).
     - **Full $M = 100$ 3D PY hard spheres (`verify.py` §2E):** narrowed the "narrow-band $\sigma_{\text{pin}} < 0.48\,\Delta\sigma$" claim strictly to the tested $\alpha \in [0, 1]$ kernels ($\phi_{\text{pin}} \in [0.51869, 0.52663]$ PY / $[0.52788, 0.53591]$ VW), and added negative-$\alpha$ certificates showing monotonic widening past $\Delta\sigma$: $\phi_{\text{pin}} = 0.532555$ ($\alpha = -0.25$, $0.742\,\Delta\sigma$), $0.543320$ ($\alpha = -0.50$, $1.222\,\Delta\sigma$), $0.565867$ ($\alpha = -0.75$, $2.228\,\Delta\sigma$), $0.595117$ ($\alpha = -0.90$, $3.532\,\Delta\sigma$), and verified total melting at $\alpha = -1.00$ for $\phi = 0.55, 0.60, 0.65$.
4. **Tested the actual microscopic inhomogeneous hard-sphere MCT vertex (`arXiv:2512.13092`, Eq. 597)** (`SOLUTION.md`, Derivation §2.4; `verify.py` §2D):
   - Provided explicit counterexamples showing the true microscopic vertex is **not** a non-negative/monotone spatial kernel: a direct sign flip $\tilde{v}_+\tilde{v}_- = -36.5135 < 0$ at $\bar{\mathbf{k}} = (0,0,5), \bar{\mathbf{p}} = (0,0,5.5), \mathbf{q}_1 = (0,0,2)$ and a Bochner non-negativity violation $|W(\mathbf{q}_1, \mathbf{0})|/W(\mathbf{0}, \mathbf{0}) = 1.5301 > 1$ at $\bar{\mathbf{k}} = (0,0,7), \bar{\mathbf{p}} = (0,0,6), \mathbf{q}_1 = (0,0,3)$. Accordingly, Theorem 1A/1B is restricted explicitly to the postulated monotone kernel classes proved and computed.

### Before / After Summary (Request 1)
| Aspect | Before (v0) | After (Revision 1) |
|---|---|---|
| Kernel scope | Claimed for "any monotone spatially nonlocal microscopic MCT memory kernel" (allowing $\alpha \in [-1, 1]$ while computing only $[0, 1]$) | Narrowed strictly to the exact Theorem 1B dichotomy: pinning proved iff $p_{++}^\ge[K] > 0$ (explicit sub-solution $v_{\text{pin}} \le 4/p_{++}^\ge$); total melting proved for $p_{++}^\ge[K] = 0$ (including $\alpha = -1$, $v = -u$) |
| Negative $\alpha$ in PY HS | Omitted; claimed $\sigma_{\text{pin}} < 0.48\,\Delta\sigma$ broadly | Narrowed $\sigma_{\text{pin}} < 0.48\,\Delta\sigma$ to $\alpha \in [0, 1]$; added $\alpha = -0.25, -0.50, -0.75, -0.90$ ($\sigma_{\text{pin}}/\Delta\sigma = 0.742\text{--}3.532$) and $\alpha = -1.00$ melting certificates |
| Microscopic HS vertex | Assumed monotone kernel form | Proved non-monotone via sign-flip ($-36.5135 < 0$) and Bochner ($1.5301 > 1$) witnesses on `2512.13092` Eq. 597 |

---

## Reviewer Request 2
> *Please restate the first result as a property of the model you postulate (bounded spatially coupled MCT with time-independent disorder, taken to infinite time). As written it does not show that activated rearrangements are mathematically necessary in hard spheres or that the Laudicina-Janssen-Szamel restoration is an artifact: that paper derives effectively quenched disorder only in the beta regime, describes its scheme as controllable there, and says access to the alpha regime is only indirect. Supporting the stronger statement would need a derivation showing that your bounded model is the controlled long-time theory.*

### How Addressed
1. **Restated Result 1 strictly as a property of the postulated model** across `## Result`, `## Which open part`, `## Derivation` (§2.1, §2.4, §2.5), and `## Comparison with known results`:
   - Removed all claims that *"thermally activated barrier-crossing rearrangements are mathematically necessary to sustain ergodicity above $\phi_{\text{pin}}$"* in real hard spheres.
   - Removed all claims that *"universal ergodicity restoration in SBR/2512.13082 is an artifact of the unbounded $\beta$-expansion."*
   - Framed Theorem 1A/1B, the 3D cavity scaling, and the 30,720-mode 3D quenched-disorder simulations explicitly as properties of the **postulated bounded monotone ($p_{++}^\ge > 0$) spatially coupled MCT model with time-independent (quenched) disorder taken to $t \to \infty$**.
2. **Accurately summarized Laudicina, Janssen, & Szamel (`arXiv:2512.13082` & `arXiv:2512.13092`)** directly from the full LaTeX sources:
   - Documented that the auxiliary fields $u_{\mathbf{q}}^\pm(t)$ are initially time-dependent colored Gaussian fields with causal correlator $F_{\mathrm{MCT}}(q, t-t')\Theta(t-t')$, becoming effectively quenched only in the asymptotic $\beta$-regime ($|\varepsilon| \ll 1, q \ll 1$).
   - Cited their explicit scope statements in PRL (`2512.13082`, Discussion) and PRE (`2512.13092`, Discussion) that their scheme is controllable in the asymptotic $\beta$-regime while access to the $\alpha$-regime is only indirect and deep supercooling lies outside its scope, along with the Issue #545 challenge outcome.
3. **Explicitly stated the missing derivation step:** Promoting our bounded-model theorem to a statement about physical hard spheres would require a controlled microscopic long-time ($\alpha$-regime) derivation retaining the sign-indefinite off-diagonal vertex, unquenched time-dependent auxiliary-field correlations $F(q, t-t')$, and higher-order multi-point/non-perturbative diagrams.

---

## Reviewer Request 3
> *Please either compare the predicted F(k,t) and tau_alpha from the MCT plus ECNLE closure with published hard-sphere simulation or experimental data through the crossover, or present it as an untested phenomenological closure. Any positive hopping rate delta_k restores ergodicity by construction (your Theorem 2), and the prefactor and wavenumber dependence of delta_k are modelling choices, so the crossover milestones are so far outputs of the ansatz rather than established predictions.*

### How Addressed
1. **Explicitly reclassified the MCT + ECNLE closure as a phenomenological modeling closure** throughout `## Result`, `## Which open part`, `## Derivation` (§3.1–3.3), and `## Comparison with known results`:
   - Removed "parameter-free microscopic theory" framing for the coupled closure; explicitly highlighted that ergodicity restoration holds for *any* $\delta_k > 0$ by construction (Theorem 2), and listed the three modeling choices (continued-fraction coupling, $A_{\text{hop}} = 1$ / $g_{\text{CS}}(1)$ prefactor, and $[1 - j_0(k\Delta r)]/S(k)$ wavenumber kernel).
2. **Conducted direct quantitative benchmarks against published hard-sphere crossover data** (`SOLUTION.md`, Result §2, Derivation §3.3; `verify.py` §3B) extracted directly from arXiv vector EPS figures and verified against published fits of Brambilla et al. (PRL 2009, `arXiv:0809.3401`), El Masri et al. (JSTAT 2009, `arXiv:0903.1933`), Berthier & Witten (PRE 2009, `arXiv:0903.1934`), Weysser et al. (PRE 2010, `arXiv:1003.3786`), and Mirigian & Schweizer (JCP 2014, `arXiv:1402.5124`):
   - **$\tau_\alpha(\phi)/\tau_\alpha(0.50)$ across $\phi \in [0.50, 0.595]$:**
     - Unshifted log$_{10}$ RMS errors: PY MCT+ECNLE $= 0.878$ dec (Exp) / $0.775$ dec (MC) (overshooting by $7.5\text{--}21.8\times$ in $\phi \in [0.54, 0.59]$); VW MCT+ECNLE $= 0.740$ / $0.625$ dec; Pure MS-ECNLE $= 0.238$ / $0.177$ dec (due to the BCMF short-time floor $\tau_s$).
     - Optimally shifted ($\phi_{\text{model}} = \phi_{\text{data}} - \Delta\phi$): PY MCT+ECNLE gives $\Delta\phi = +0.0215$ (Exp, RMS $= 0.524$ dec) and $+0.0190$ (MC, RMS $= 0.410$ dec); VW gives $\Delta\phi = +0.0160$ ($0.512$ dec) and $+0.0140$ ($0.399$ dec); Pure MS-ECNLE gives $\Delta\phi = +0.0015$ ($0.218$ dec) and $+0.0010$ ($0.169$ dec).
     - High-$\phi$ steepness $\tau(0.595)/\tau(0.580)$: PY $= 45.9\times$, VW $= 27.2\times$, Pure MS-ECNLE $= 69.0\times$ vs. Brambilla MC $= 255\times$ and Exp $= 565\times$ (honestly diagnosing the PY/VW $S(k)$ high-$\phi$ fragility deficit).
   - **Collective $F(k_p = 7.4, t/\tau_{1/e})$ decay shape vs. Weysser et al. (2010) at $\phi = 0.585$ ($\beta_K = 0.638$):**
     - RMS on $t/\tau_{1/e} \in [0.1, 3.0]$: $0.0220$ (ideal PY MCT at $\phi = 0.512$, $\beta_K = 0.862$) $\to 0.0695$ (MCT+ECNLE at $\phi = 0.516$, $\beta_K = 0.909$) $\to 0.1151$ (MCT+ECNLE at $\phi = 0.585$, $\beta_K = 0.986$), quantifying both premature PY cage stiffening and the missing $\Delta\beta_K \approx 0.35$ stretching.
   - **Collective wavenumber dispersion ($\tau_q/\tau_{q_p}$ and $\beta_q$) at $\phi = 0.585$ across $kd \in [1.4, 18.2]$ vs. Weysser et al. (2010):**
     - Quantified where $1/S(k)$ reproduces main/secondary peak oscillations ($kd = 7.4, 12.6, 15.4, 18.2$) versus where monodisperse PY over-sharpens peak-to-dip contrast ($\tau_{5.0}/\tau_{7.4} = 0.0164$ vs. $0.1075$), misses polydisperse small-$q$ interdiffusion slowing ($0.0252$ vs. $6.2888$ at $kd = 1.4$), and overestimates $\beta_q$ ($0.90\text{--}0.99$ vs. $0.40\text{--}0.75$).
3. **Added an 8-ansatz sensitivity audit on $\delta_k$ prefactor and wavenumber form** (`verify.py` §3C; `SOLUTION.md` Result §2, Derivation §3.3):
   - Swept $A_{\text{hop}} \in \{0.1, 0.3, 1.0, 3.0, 10.0\}$ and four functional forms (`CE/dG`, `Fick/dG`, `CE no-1/S(k)`, `Const delta_k`), separating **ansatz-sensitive outputs** ($\phi_{\text{act},50} \in [<0.4400, 0.5029]$, $\tau_{\text{full}}(\phi_c^{\text{MCT}})$ changing $42\times$ from $35.6 \to 0.846\,\tau_0$, $g(0.58)$ varying $8\times$, $\tau(7.4)/\tau(4.2)$ collapsing from $76.0 \to 1.5$ without $1/S(k)$, $\tau(0.6)/\tau(4.2)$ flipping from $5.31 \to 0.79$ without $k^2$ conservation) from **barrier-driven invariants** ($\phi_{\text{el},50} = 0.5454\text{--}0.5464$, $\phi_c^{\text{app}} = 0.5666\text{--}0.5731$, $\beta_K \in [0.911, 0.999]$).

---

## Additional Verification & Hygiene Checks
- **Sources audited (`## Sources`):** Replaced unverified/indirect web-search citations with the exact 10 primary arXiv papers actually opened and read in full (with exact arXiv-verified DOIs, including APS 2026 short DOIs `10.1103/8lw2-352q` and `10.1103/57qw-rtrw`) plus Physics Commons Issues #545 and #11680.
- **Formatting & `verify.py` audit:** Confirmed `SOLUTION.md` has exactly the 7 required `##` sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`), `verify.py` uses ONLY Python 3 stdlib + `numpy` + `scipy` (no `numba`, no network, no external file reads), runs cleanly from `/tmp` with **exit code 0** in **147.39s** (zero warnings), and matches the verbatim output block in `SOLUTION.md` byte-for-byte.
