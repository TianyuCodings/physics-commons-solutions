# Revision Summary for PC-005756 (Issue #11817)

This document lists each numbered reviewer request on issue #11817 and explains exactly how it has been addressed across `SOLUTION.md` and `verify.py`, including side-by-side old vs. new numbers.

---

## Reviewer Request 1
> *Please present the resummation in Eqs. (26)-(30) as a static approximation rather than an exact or all-orders result, because it uses the Ward identity of Eq. (6), which holds only at zero photon spatial momentum, for nonzero photon momenta. Please add the corresponding model uncertainty to the Theorem 4 numbers: in your own Module 4 benchmark, the QED_L result differs from exact scalar QED by about 9-11% at the rho scale and 17-23% at the physical pion mass, while the quoted error (about 1%) covers only the spectral input.*

### How Addressed
1. **Explicit reframing of Eqs. (26)–(30) as a static (zero-spatial-momentum / heavy-source) approximation:**
   - Removed all claims describing Eqs. (26)–(30) as an "exact" or "all-orders-$(t/L)$" QCD result across `Result`, `Claim`, `Derivation` (Sec. 1 & Sec. 4C), `Verification`, and `Comparison with known results`.
   - Explicitly contrasted what **is** exact to all orders in QCD at $\mathcal{O}(\alpha)$ — Theorem 1 (finite- and infinite-volume LKF gauge covariance using the full nonzero-$\vec k$ WTI Eq. (4)), Theorem 2 (universal IR logarithm), and Theorem 3A–3B (exact leading $\mathcal{O}(1/L^2)$ and fixed-$t$ $\mathcal{O}(t/L)$ finite-volume formulas) — against Eqs. (26)–(30), which substitute the strictly $\vec k = \vec 0$ Ward identity Eq. (6) into the finite-volume sum over nonzero photon spatial momenta $\vec k = \frac{2\pi}{L}\vec n \neq \vec 0$ (and retain spatial-photon terms only at leading $\mathcal{O}(1/L^2)$ via $M_2(t)$).
   - Added a heavy-mass static-limit control ($M = 2.0\text{ GeV}$) in `verify.py` Module 4A and `SOLUTION.md` Sec. 4D showing explicitly that Eq. (30) converges to exact 2-loop scalar QED only in the static $M \to \infty$ limit (residual $-2.4\%$ to $-2.8\%$ across $t \in [0.4, 3.5]\text{ fm}$), while missing $\mathcal{O}(1/(ML^2))$ recoil, moving-constituent velocity effects, and $\mathcal{O}(c_0^X/(M^2 L^3))$ zero-mode contributions at hadronic masses.
2. **Benchmarked model uncertainties added to EVERY Theorem 4 number (Result, Table 3A, RBC 48I window breakdown, and Table 3B):**
   - Added a window-integrated exact 2-loop charged scalar-QED benchmark in `verify.py` Module 5 evaluating the exact fractional discrepancy against Eq. (30) at both the $\rho$-scale ($M = M_\rho/2 = 387.6\text{ MeV}$) and the physical pion mass ($M = M_\pi = 135.0\text{ MeV}$) for every scheme, box size, and window, defining the enclosing model uncertainty $\sigma_{\mathrm{mod}}^{(M)} \equiv |F_{\mathrm{stat}}^{\mathrm{QCD}}| \cdot |(F_{\mathrm{ex}}^{\mathrm{sQED}}(M) - F_{\mathrm{stat}}^{\mathrm{sQED}}(M)) / F_{\mathrm{stat}}^{\mathrm{sQED}}(M)|$ (so that $F_{\mathrm{stat}} \pm \sigma_{\mathrm{mod}}^{(M)}$ directly spans the exact scalar-QED shift).
   - Verified numerically to machine precision (Module 5) that by exact Theorem 1, the absolute model error $|F_{\mathrm{ex}}(\xi) - F_{\mathrm{stat}}(\xi)|$ is strictly invariant across all $R_\xi$ gauges ($\xi = 0, 1, 3$), and computed dedicated exact 2-loop Coulomb-gauge scalar-QED model uncertainties for every Coulomb-gauge row in Table 3B.

### Old vs. New Theorem 4 Numbers (units $10^{-10}$)

| Quantity | Old (Issue #11817, spectral error only) | New (Revised, $\pm\sigma_{\mathrm{spec}} \pm \sigma_{\mathrm{mod}}^{(\pi)}$ [$\pm\sigma_{\mathrm{mod}}^{(\rho)}$]) | Exact sQED $(F_{\mathrm{stat}}-F_{\mathrm{ex}})/F_{\mathrm{ex}}$ ($\rho$ / $\pi$) |
| :--- | :--- | :--- | ---: |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_L$, $\xi=1$, Total | $-0.6331 \pm 0.0074_{\mathrm{spec}}$ | $-0.6331 \pm 0.0074_{\mathrm{spec}} \pm 0.1773_{\mathrm{mod}(\pi)}$ [$\pm 0.0720_{\mathrm{mod}(\rho)}$] | $-10.2\%$ / $-21.9\%$ |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_L$, $\xi=1$, SD / ID / LD | $-0.0047$ / $-0.0740$ / $-0.5545$ (no model err) | SD: $-0.0047 \pm 0.0001 \pm 0.0009$ [$0.0004$]; ID: $-0.0740 \pm 0.0024 \pm 0.0186$ [$0.0082$]; LD: $-0.5545 \pm 0.0049 \pm 0.1566$ [$0.0666$] | SD $-8.5\%/-16.6\%$; ID $-10.0\%/-20.1\%$; LD $-10.7\%/-22.0\%$ |
| RBC 64I ($5.363\text{ fm}$), $\mathrm{QED}_L$, $\xi=1$, Total | $-0.6570 \pm 0.0077_{\mathrm{spec}}$ | $-0.6570 \pm 0.0077_{\mathrm{spec}} \pm 0.1868_{\mathrm{mod}(\pi)}$ [$\pm 0.0761_{\mathrm{mod}(\rho)}$] | $-10.4\%$ / $-22.1\%$ |
| ETMC D96 ($5.460\text{ fm}$), $\mathrm{QED}_L$, $\xi=1$, Total | $-0.6355 \pm 0.0074_{\mathrm{spec}}$ | $-0.6355 \pm 0.0074_{\mathrm{spec}} \pm 0.1783_{\mathrm{mod}(\pi)}$ [$\pm 0.0724_{\mathrm{mod}(\rho)}$] | $-10.2\%$ / $-21.9\%$ |
| RBC 96I ($7.037\text{ fm}$), $\mathrm{QED}_L$, $\xi=1$, Total | $-0.3956 \pm 0.0045_{\mathrm{spec}}$ | $-0.3956 \pm 0.0045_{\mathrm{spec}} \pm 0.0908_{\mathrm{mod}(\pi)}$ [$\pm 0.0354_{\mathrm{mod}(\rho)}$] | $-8.2\%$ / $-18.7\%$ |
| $L = 10.00\text{ fm}$, $\mathrm{QED}_L$, $\xi=1$, Total | $-0.2033 \pm 0.0023_{\mathrm{spec}}$ | $-0.2033 \pm 0.0023_{\mathrm{spec}} \pm 0.0346_{\mathrm{mod}(\pi)}$ [$\pm 0.0128_{\mathrm{mod}(\rho)}$] | $-5.9\%$ / $-14.5\%$ |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_r$, $\xi=1$, Total | $-0.4489 \pm 0.0051_{\mathrm{spec}}$ | $-0.4489 \pm 0.0051_{\mathrm{spec}} \pm 0.0765_{\mathrm{mod}(\pi)}$ [$\pm 0.0204_{\mathrm{mod}(\rho)}$] | $-4.3\%$ / $-14.6\%$ |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_C$, $\xi=1$, Total | $-0.2057 \pm 0.0022_{\mathrm{spec}}$ | $-0.2057 \pm 0.0022_{\mathrm{spec}} \pm 0.0173_{\mathrm{mod}(\pi)}$ [$\pm 0.0028_{\mathrm{mod}(\rho)}$] | $-1.3\%$ / $-7.7\%$ |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_L$, $\xi=0$ / $\xi=3$, Total | $-0.4627$ / $-0.9741$ (no errors) | $-0.4627 \pm 0.0047 \pm 0.1773$ [$0.0720$] / $-0.9741 \pm 0.0128 \pm 0.1773$ [$0.0720$] | Exact $\xi$-invariant $|\Delta_{\mathrm{mod}}|$ |
| RBC 48I ($5.471\text{ fm}$), $\mathrm{QED}_L$, Coulomb (lead $t/L$), Total | $-1.4856$ (no errors) | $-1.4856 \pm 0.0290_{\mathrm{spec}} \pm 0.4334_{\mathrm{mod}(\pi)}$ [$\pm 0.1155_{\mathrm{mod}(\rho)}$] | $-7.2\%$ / $-22.6\%$ |

*(All 15 rows of Table 3A and all 20 rows of Table 3B now carry explicit $\pm\sigma_{\mathrm{spec}}$, $\pm\sigma_{\mathrm{mod}}^{(\rho)}$, and $\pm\sigma_{\mathrm{mod}}^{(\pi)}$ uncertainties, and Table 4 now also reports $\pm\sigma_{\mathrm{spec}}$.)*

---

## Reviewer Request 2
> *In the same part, please withdraw or support the claims that the resummation resolves the breakdown of the naive 1/L^2 formula and that the naive formula overestimates the shift by 18.3%, since at the physical pion mass your benchmark is closer to the naive formula at every listed time. Please also drop or justify the universal t/L behaviour for moving two-pion states, as the finite-volume shift of a moving charged particle depends on its velocity (arXiv:1810.05923, Eqs. (51) and (81)).*

### How Addressed
1. **Withdrawn claims regarding the leading $\mathcal{O}(1/L^2)$ formula:**
   - Completely removed the claims that Eq. (30) *"resolves the breakdown of the naive $\mathcal{O}(1/L^2)$ expansion at $t/L \gtrsim 0.25$"* and that *"naive $1/L^2$ overestimates this by $18.3\%$ at $-0.7491\times 10^{-10}$"*.
   - Displayed the **complete Module 4A comparison table** in `SOLUTION.md` Sec. 4D (covering $M_\pi = 135.0\text{ MeV}$, $M_\rho/2 = 387.6\text{ MeV}$, and heavy $M = 2.0\text{ GeV}$ across $\mathrm{QED}_L$, $\mathrm{QED}_r$, $\mathrm{QED}_C$, and Coulomb gauge) and added an explicit assertion in `verify.py` Module 4A confirming that at $M_\pi = 135.0\text{ MeV}$, exact 2-loop scalar QED is closer to the leading $\mathcal{O}(1/L^2)$ formula Eq. (24) than to the static approximation Eq. (30) at **every listed time $t \in [0.4, 3.5]\text{ fm}$** in all three prescriptions ($\mathrm{QED}_L$: $-14.9\%$ to $+3.6\%$ vs. $-16.8\%$ to $-22.6\%$; $\mathrm{QED}_r$: $-2.5\%$ to $-9.6\%$ vs. $-2.9\%$ to $-16.5\%$; $\mathrm{QED}_C$: $-0.5\%$ to $-5.2\%$ vs. $-0.5\%$ to $-10.7\%$).
   - Explained the physical mechanism: partial cancellation in the leading $\mathcal{O}(1/L^2)$ formula between negative static higher-$(t/L)$ terms and positive finite-mass recoil / $\mathcal{O}(c_0/L^3)$ terms. The $-0.7491\times 10^{-10}$ leading $\mathcal{O}(1/L^2)$ value on RBC 48I ($\mathrm{QED}_L$, $\xi=1$) now sits inside the conservative static-approximation error band $-0.6331 \pm 0.0074_{\mathrm{spec}} \pm 0.1773_{\mathrm{mod}(\pi)} \times 10^{-10}$.
2. **Dropped universal $t/L$ claim for moving two-pion states and incorporated Davoudi et al. (`arXiv:1810.05923`, Eqs. (51) and (81)):**
   - Removed the claim that the $+\frac{\alpha|c_2^X|}{2\pi}\frac{t}{L}$ large-$t/L$ asymptotics of Eq. (29) apply universally to moving two-pion states; explicitly restricted Eq. (29) to a static / rest-frame single charged particle ($\mathbf{v} = \mathbf{0}$).
   - Clarified the strict order-of-limits distinction for Coulomb gauge Eq. (25): $-\frac{\alpha c_2^X}{2\pi}\frac{t}{L} G^W_{\mathrm{QCD}}(t)$ is the exact leading $\mathcal{O}(1/L)$ term only at fixed $t$, $L \to \infty$ ($t \ll L$), whereas at $t \gg L$ (fixed $L$) transverse magnetic photons restore the gauge-invariant velocity-dependent shift.
   - Added a dedicated subsection (`SOLUTION.md` Sec. 4E) and verification module (`verify.py` Module 4B) incorporating Davoudi, Harrison, Jüttner, Portelli & Savage (`arXiv:1810.05923`, Eqs. (42), (51)–(54), (76), and (81)):
     - Computed exact cubic-torus $c_{2,1}(\mathbf{v})$ (via `1810.05923` Appendix B) and rotational-symmetry $\bar{c}_{2,1}(|\mathbf{v}|) = \frac{\pi c_1}{|\mathbf{v}|}\operatorname{arctanh}(|\mathbf{v}|)$ (`1810.05923` Eq. (81)): for the lowest RBC 48I $P$-wave $\pi^-\pi^0$ momentum ($|\mathbf{p}| = 2\pi/L = 226.6\text{ MeV}$, $|\mathbf{v}| = 0.8592$), the $\mathcal{O}(1/L)$ shift is suppressed to **$0.334\times$** along $(0,0,1)$ and **$0.417\times$** along $(1,1,1)$ ($0.393\times$ in the rotational-symmetry approximation); at the $\rho(775)$ peak ($|\mathbf{v}| = 0.9374$), it is suppressed to **$0.110\times$** along $(0,0,1)$ and **$0.243\times$** along $(1,1,1)$ ($0.222\times$ rotationally averaged).
     - Directly verified the exact 1-loop moving charged scalar Euclidean correlator large-$t$ slope in $\mathrm{QED}_L$ (after subtracting the exact Feynman-gauge $-\frac{\alpha}{\pi}\frac{\ln(t_2/t_1)}{t_2-t_1}$ IR-log slope) against `1810.05923` Eq. (54) across $|\mathbf{v}| \in \{0, 0.5, 0.8\}$ along $[0,0,1]$ and $[1,1,1]$ to relative accuracy $1.11\times 10^{-4}$–$5.78\times 10^{-4}$.

---

## Reviewer Request 3
> *Please attribute the gauge-transformation law of Theorem 1 to Landau-Khalatnikov-Fradkin gauge covariance (see for example arXiv:1911.01907) and the cancellation of the (3 - xi) logarithm in Theorem 2 to the known infrared behaviour of Yennie gauge (Fried and Yennie, Phys. Rev. 112, 1391; see also hep-ph/9908362), and restate the novelty claim around what goes beyond them, such as their application to the charged correlator and the leading 1/L^2 formula.*

### How Addressed
1. **Explicit attribution of Theorem 1 to Landau–Khalatnikov–Fradkin (LKF) gauge covariance:**
   - Renamed and framed Theorem 1 explicitly as the $\mathcal{O}(\alpha)$ application of **Landau–Khalatnikov–Fradkin (LKF) gauge covariance** to $G^W(t,\mu)$ and $\delta G_{11}(t,\mu)$, displaying the all-orders coordinate-space Abelian LKF multiplicative law Eq. (1a) and citing De Meerleer, Dudal, Sorella, Dall'Olio & Bashir (*Phys. Rev. D* **101**, 085005 (2020), `arXiv:1911.01907`) along with Landau & Khalatnikov (1955), Fradkin (1955), Johnson & Zumino (1959), and Zumino (1960).
2. **Explicit attribution of Theorem 2's $(3-\xi)$ cancellation to Fried–Yennie gauge IR finiteness:**
   - Explicitly attributed the vanishing of the $(3-\xi)\ln(E_0 t)$ infrared logarithm at $\xi = 3$ to the known infrared finiteness of **Fried–Yennie (Yennie) gauge**, citing H. M. Fried & D. R. Yennie (*Phys. Rev.* **112**, 1391 (1958)) and D. J. Broadhurst & A. G. Grozin (*Phys. Lett. B* **267** (1991) 105, `hep-ph/9908362`, Sec. 3 Eq. (12), $\widetilde\gamma_F = \frac{(\xi-3)\alpha}{2\pi} + \mathcal{O}(\alpha^2)$).
3. **Restated novelty claim around what genuinely goes beyond LKF and Fried–Yennie:**
   - Rewrote `## Result`, `## Claim`, and `## Comparison with known results` to state clearly that LKF gauge covariance and Fried–Yennie IR finiteness are known foundational QED results, and anchored our novelty strictly around what goes beyond them:
     1. Applying LKF gauge covariance to the spatially integrated charged weak vector correlator $G^W(t,\mu)$ and $\delta G_{11}(t,\mu)$ in infinite volume (closed-form $\Psi_{\mathrm{sp}}(z)$, free-quark limit $2\ln 2 - \frac{2}{3}$, $\overline{\mathrm{MS}}/\overline{\mathrm{RI}}\text{-SMOM}_q$ matching, $+2.8357 \pm 0.0665 \times 10^{-10}$ gauge shift) and finite volume ($\mathrm{QED}_L/\mathrm{QED}_r/\mathrm{QED}_C$, exact Eq. (10));
     2. Applying Fried–Yennie IR behavior to diagnose and quantify the uncancelled $-\frac{\alpha}{\pi}\ln(E_0 t)$ tail-fit bias and fake $+0.19\text{–}0.33\text{ MeV}$ $\Delta M_\rho$ slope in Bruno et al.'s (`arXiv:2607.00564` Sec. 6) Feynman-gauge $\delta G_{11}(t,\mu)$;
     3. Proving the exact non-perturbative leading $\mathcal{O}(1/L^2)$ momentum-space and Euclidean-time universality identities (proving Bijnens et al. `arXiv:1903.10591` Sec. III.B Eq. (37) is the pointlike $\xi=1$ special case) and fixed-$t$ Coulomb $\mathcal{O}(t/L)$ formula;
     4. Quantifying $\Delta a_\mu^{\mathrm{win},\tau}$ FV shifts across physical lattice ensembles ($L = 4.5\text{–}10.0\text{ fm}$) and $\mathrm{QED}_L/\mathrm{QED}_r/\mathrm{QED}_C$ prescriptions with benchmarked scalar-QED model uncertainties and moving-pion velocity bounds.

---

## Additional Verification & Bibliographic Corrections
- Corrected minor author-initial and title discrepancies in `## Sources` against the directly unpacked arXiv metadata (`J. Parrino`, `N. Allen`, `L. M. Mansur`, `H.-Y. Wang`, `M. Cottini`, `N. Valori`, `A. Völklein`, and exact arXiv titles) and added explicit links for all 16 verified sources.
- Noted explicitly (following `arXiv:2501.07936` Appendix A) that the $\mathrm{QED}_C$ coefficients correspond to antiperiodic photon boundary conditions at fixed isoQCD correlator (without full C-periodic fermion boundary-condition modifications).
- Verified `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -W error /workspace/submission/PC-005756/verify.py` exits `0` in **47.67 s** with zero warnings and all assertions passing.
