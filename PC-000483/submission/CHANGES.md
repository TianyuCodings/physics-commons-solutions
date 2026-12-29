# Revision Summary for PC-000483 (Issue #11569)

This revision addresses every numbered reviewer request on Issue **#11569** (`OpenRSI-Foundation/physics-commons`, `<!-- pc-intake:revision-1 -->`) and updates both `/workspace/submission/PC-000483/SOLUTION.md` and `/workspace/submission/PC-000483/verify.py`. All numbers below are reproduced by `python3 -B -W error /workspace/submission/PC-000483/verify.py` (exit `0`, runtime `75.57 s`, zero warnings).

---

## Reviewer Request 1
> *Please narrow the claim that the open two-eigenphase Fermi-liquid formulation is resolved, or complete it: Theorem 3 gives four susceptibilities for seven first-order parameters, so $\phi_p$ and the invariants $\Lambda_{2+}$ and $\Lambda_{2-}$ (which control $c_T$, $c_V$ and noise) are not fixed by ground-state observables, as Mora et al. ask, and away from $T_0 = 1$ the second-order parameters are obtained only from specific model calculations.*

### How Addressed
1. **Narrowed headline claim and scope throughout `SOLUTION.md` (`## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Comparison with known results`):**
   - **Old claim:** *"We resolve the open low-energy Fermi-liquid (FL) formulation for a parity-symmetric ... QPC with two nontrivial scattering eigenphases $(\delta_e, \delta_o)$ (explicitly left open in Mora et al., PRB 92, 075120, 2015, Sec. V item 4) ... close the $O(U^2)$ three-body $(\gamma_T, \gamma_V)$ loophole away from $T_0 = 1$."*
   - **New narrowed claim:** We establish the exact **effective-Hamiltonian** 2-body current and shot-noise formulas in terms of $(\Lambda_1, \Lambda_{2+}, \Lambda_{2-})$ (Theorems 1–2) and close $c_B$ via $T=V=0$ ground-state phase-shift responses $(\chi_{s,-}, \Delta_2)$ (Theorem 3), while **explicitly proving the structural obstruction** showing that ground-state static susceptibilities alone do **not** fulfill Mora et al.'s Sec. V item 4 goal of fixing *all* two-eigenphase FL parameters from ground-state observables. We also state explicitly throughout that away from $T_0 = 1$, the second-order 3-body parameters $(\gamma_T, \gamma_V)$ are **not** fixed by model-independent ground-state FL identities and are obtained in Theorem 4 **only from perturbative $O(U) + O(U^2)$ SOPT calculations on specific 1D onsite-Hubbard tight-binding models**.
2. **Exact rank/nullity proof added to Theorem 3 (`SOLUTION.md` Sec. 1 & Derivation Sec. 4) and verified numerically in `verify.py` (new Suites `[3B]` and `[3C]`):**
   - For the **7** first-order FL parameters $p = (\alpha_{1,e}, \alpha_{1,o}, \phi_{ee}, \phi_{oo}, \phi_p, \phi_s, \phi_t)^T$:
     - **4 uniform-field susceptibilities** $(\chi_{s,e}, \chi_{s,o}, \chi_{c,e}, \chi_{c,o})$ ($M_4$): exact **rank 4, nullity 3**. Uniquely fixes only $\alpha_{1-} = \pi\chi_{s,-} + \frac{\pi}{4}\chi_{c,-}$ and $\Lambda_1 = \pi\chi_{s,-} - \frac{\pi}{4}\chi_{c,-}$; leaves $\alpha_{1+}$, $\phi_t$, $\Lambda_{2,0}$, $\phi_p$, and hence **both $\Lambda_{2+}$ and $\Lambda_{2-}$** undetermined (least-squares residuals $1.10, 0.55, 2.45, 1.00, 3.16, 3.16$).
     - **+ Linear specific heat** $\gamma_{\rm imp} = \frac{2\pi k_B^2}{3}(\alpha_{1,e}+\alpha_{1,o})$ ($M_5$): exact **rank 5, nullity 2**. Fixes $\alpha_{1+}$ and $\phi_t$, while the explicit two-parameter kernel shift $(\delta\phi_{ee}, \delta\phi_{oo}, \delta\phi_s, \delta\phi_p) = (\eta, \eta, -2\eta, \zeta)$ leaves $M_5\delta p = 0$ identically ($\max|M_5\delta p| = 0.0$) and shifts $(\Lambda_{2+}, \Lambda_{2-}) \to (\Lambda_{2+}+6\eta+2\zeta,\; \Lambda_{2-}+6\eta-2\zeta)$ across all of $\mathbb{R}^2$ ($\det J = -24 \neq 0$).
     - **+ Nonlocal parity-staggered fields** $\mu_P(n_e - n_o)$ and $B_P(m_e - m_o)$ ($M_7$): exact **rank 6, nullity 1**. Fixes $\Lambda_{2,0}$, while $\phi_p$ (and therefore $\Lambda_{2+} - \Lambda_{2-} = 4\phi_p$) remains strictly in the 1D kernel (residual $1.00$ for $\phi_p$, $2.00$ for $\Lambda_{2\pm}$).
   - **Standing-wave Hartree-Fock response proof (`[3C]`):** Verified $\max|\partial h_{\rm diag}/\partial\phi_p| = 0.0$ on all four parity-diagonal operators $(\tau_0, \tau_z)\otimes(\sigma_0, \sigma_z)$, while $\phi_p$ couples strictly to parity-mixing bilinears $(\tilde\tau_x, \tilde\tau_y)\otimes(\sigma_0, \sigma_z)$ (verified to $2.2\times 10^{-16}$), entering physical 1D QPC transport via the nonequilibrium bias dipole $b_L^\dagger b_L - b_R^\dagger b_R = \cos\Delta_0\,\tilde\tau_x\sigma_0 - \sin\Delta_0\,\tilde\tau_y\sigma_0$ (err $0.0$).

---

## Reviewer Request 2
> *Please correct the three-body percentages in Theorem 4: `verify.py` (Suite 6) computes them as the three-body term divided by the total including it, not as a suppression of $c_V$, so for example the quoted $-118.5\%$ at $T_0 = 0.608$ corresponds to a reduction of about $54\%$ and $-48.1\%$ to about $32\%$.*

### How Addressed
1. **Fixed denominator in `verify.py` Suite `[6C]`:**
   - **Old buggy code (`verify.py` line 1310):** `fT = 100.0 * cT_3b / cT_all`, `fV = 100.0 * cV_3b / cV_all` (share of the total *including* the 3-body term).
   - **Corrected code (`verify.py` Suite `[6C]`):** `relT_pct = 100.0 * cT_3b / cT_no3`, `relV_pct = 100.0 * cV_3b / cV_no3` (true fractional change $(c^{\rm all} - c^{\rm no3})/c^{\rm no3}$ relative to the without-3-body baseline $c^{\rm no3} = c^{\rm el} + c^{\rm 2b}$), now printed alongside raw $(c_T^{\rm no3}, c_T^{\rm all}, c_V^{\rm no3}, c_V^{\rm all})$ and explicitly asserted at $V_c = -0.05$ (`-54.2%`) and $V_c = -0.10$ (`-32.5%`).
2. **Updated every single three-body percentage in `SOLUTION.md` (`## Result`, `## Verification`, `## Comparison with known results`):**

#### Complete Old vs. Corrected Three-Body Percentages (Suite 6)

**Smooth Parabolic QPC ($N=41, \Omega_x=0.35\tau, w_U=12, U_0=0.70\tau$):**

| $V_c$ | $T_0$ | $c_T^{\rm no3} \to c_T^{\rm all}$ | Old $c_T^{\rm 3b}/c_T^{\rm all}$ | **Corrected $\Delta c_T^{\rm 3b}/c_T^{\rm no3}$** | $c_V^{\rm no3} \to c_V^{\rm all}$ | Old $c_V^{\rm 3b}/c_V^{\rm all}$ | **Corrected $\Delta c_V^{\rm 3b}/c_V^{\rm no3}$** | $c_V^{\rm all}/c_T^{\rm all}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-0.38$ | $0.9954$ | $+0.317 \to +0.319$ | $+0.8\%$ | **$+0.8\%$** | $+0.233 \to +0.210$ | $-10.6\%$ | **$-9.6\%$** | $0.658$ |
| $-0.30$ | $0.9849$ | $+1.054 \to +1.053$ | $-0.2\%$ | **$-0.2\%$** | $+0.781 \to +0.668$ | $-17.0\%$ | **$-14.5\%$** | $0.635$ |
| $-0.22$ | $0.9521$ | $+3.174 \to +3.186$ | $+0.4\%$ | **$+0.4\%$** | $+2.271 \to +1.878$ | $-21.0\%$ | **$-17.3\%$** | $0.589$ |
| $-0.15$ | $0.8747$ | $+6.518 \to +6.628$ | $+1.7\%$ | **$+1.7\%$** | $+4.534 \to +3.520$ | $-28.8\%$ | **$-22.4\%$** | $0.531$ |
| $-0.10$ | $0.7672$ | $+7.741 \to +7.978$ | $+3.0\%$ | **$+3.1\%$** | $+5.363 \to +3.621$ | $-48.1\%$ | **$-32.5\%$** | $0.454$ |
| $-0.05$ | $0.6081$ | $+4.714 \to +5.231$ | $+9.9\%$ | **$+11.0\%$** | $+3.458 \to +1.583$ | $-118.5\%$ | **$-54.2\%$** | $0.303$ |
| $+0.02$ | $0.3436$ | $-3.912 \to -3.070$ | $-27.4\%$ | **$-21.5\%$** | $-1.557 \to -2.115$ | $+26.4\%$ | **$+35.8\%$** | $0.689$ |
| $+0.10$ | $0.1219$ | $-4.918 \to -4.610$ | $-6.7\%$ | **$-6.3\%$** | $-2.278 \to -2.474$ | $+7.9\%$ | **$+8.6\%$** | $0.537$ |

**Double-Barrier KQD ($N=41, V_s=0.05\tau, U_0=0.35\tau$):**

| $V_c$ | $T_0$ | $c_T^{\rm no3} \to c_T^{\rm all}$ | Old $c_T^{\rm 3b}/c_T^{\rm all}$ | **Corrected $\Delta c_T^{\rm 3b}/c_T^{\rm no3}$** | $c_V^{\rm no3} \to c_V^{\rm all}$ | Old $c_V^{\rm 3b}/c_V^{\rm all}$ | **Corrected $\Delta c_V^{\rm 3b}/c_V^{\rm no3}$** | $c_V^{\rm all}/c_T^{\rm all}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-1.150$ | $0.2189$ | $-91.80 \to -86.57$ | $-6.0\%$ | **$-5.7\%$** | $-70.72 \to -59.02$ | $-19.8\%$ | **$-16.6\%$** | $0.682$ |
| $-1.105$ | $0.8550$ | $+888.17 \to +960.81$ | $+7.6\%$ | **$+8.2\%$** | $+1316.97 \to +1482.89$ | $+11.2\%$ | **$+12.6\%$** | $1.543$ |
| $-1.095$ | $0.9829$ | $+2679.62 \to +2698.78$ | $+0.7\%$ | **$+0.7\%$** | $+3723.03 \to +3767.49$ | $+1.2\%$ | **$+1.2\%$** | $1.396$ |
| $-1.085$ | $0.9796$ | $+2891.58 \to +2898.31$ | $+0.2\%$ | **$+0.2\%$** | $+3975.69 \to +3989.62$ | $+0.3\%$ | **$+0.4\%$** | $1.377$ |
| $-1.075$ | $0.8413$ | $+1132.70 \to +1194.46$ | $+5.2\%$ | **$+5.5\%$** | $+1579.71 \to +1717.36$ | $+8.0\%$ | **$+8.7\%$** | $1.438$ |
| $-1.050$ | $0.3660$ | $-328.69 \to -298.95$ | $-9.9\%$ | **$-9.0\%$** | $-265.56 \to -198.43$ | $-33.8\%$ | **$-25.3\%$** | $0.664$ |

---

## Reviewer Request 3
> *Please present the QPC versus Kondo-dot discriminators and the experimental comparisons as results of particular approximations and parameter choices rather than model-independent tests or confirmations; for example, DiCarlo et al. account for their noise reduction and asymmetry with energy-dependent transmission and spin splitting, so the residual cannot be assigned to your interaction term without including that splitting and computing the size of the correction.*

### How Addressed
1. **Reframed QPC vs. KQD discriminators as model- and approximation-dependent benchmarks + added 12-point $(U_0, \Omega_x)$ sensitivity scan (`verify.py` new Suite `[6E]`, `SOLUTION.md` Secs. 1–2):**
   - Removed all claims of *"model-free ratio test"*, *"universal discriminator bounds"*, *"falsifiable quantitative discriminators"* as model-independent results, and *"confirmations"*. Clearly separated exact single-channel unitary FL identities ($T_0 = 1, \delta_o = 0$) from model- and truncation-dependent benchmarks (1st-order continuum Weber, static $Z=1$ `sfRG2`, and perturbative $O(U^2)$ SOPT on specific 1D tight-binding chains).
   - Added Suite `[6E]` scanning $U_0 \in \{0.35, 0.50, 0.70, 0.90\}\tau$ and $\Omega_x \in \{0.25, 0.35, 0.50\}\tau$ on the $N=41$ smooth QPC at fixed $T_0 = 0.8750$, explicitly showing the parameter sensitivity:
     - $U_0 = 0.35\tau$: $\Delta c_V^{\rm 3b}/c_V^{\rm no3} = -3.5\%$ to $-6.8\%$, $c_V^{\rm all}/c_T^{\rm all} = 0.682$–$0.719$, $eV_*/(k_B T_*) = 3.71$–$3.80$.
     - $U_0 = 0.50\tau$: $-9.0\%$ to $-14.9\%$, $0.609$–$0.664$, $3.86$–$4.03$.
     - $U_0 = 0.70\tau$: $-18.7\%$ to $-29.8\%$, $0.480$–$0.564$, $4.18$–$4.54$.
     - $U_0 = 0.90\tau$: $-32.0\%$ to $-49.3\%$, $0.325$–$0.435$, $4.77$–$5.51$ (also flagging breakdown of $O(U^2)$ perturbation theory at large $U_0$).
2. **Completely reworked the DiCarlo et al. (2006) comparison (`verify.py` upgraded Suite `[7B]`, `SOLUTION.md` Sec. 3 & Derivation Sec. 6):**
   - **Old flawed claim (Issue #11569):** Subtracted noninteracting $\mathcal{N}_0(0.5) = 0.2352$ from measured $\mathcal{N} = 0.20$ and attributed the *"extra $-15.0\%$ interaction suppression"* (and $0.7$-side asymmetry) to Theorem 2's $\delta S_{\rm 2b}$ without including DiCarlo's spin splitting or computing the magnitude of $\delta\mathcal{N}_{\rm 2b}$.
   - **New quantitative audit in Suite `[7B]` ($\hbar\omega_x = 500\,\mu\text{eV}, T_e = 290\text{ mK}, |V_{\rm sd}| \le 150\,\mu\text{V}$):**
     - Energy-dependent saddle-point alone ($\Delta_s = 0$): $\mathcal{N}_0(0.5) = 0.2352$, $\mathcal{N}_0(0.3) = \mathcal{N}_0(0.7) = 0.1945$ (symmetric).
     - **DiCarlo's own phenomenological spin splitting:** A spin splitting $\Delta_s = 141.26\,\mu\text{eV}$ ($0.283\,\hbar\omega_x$) at $g_{\rm avg} = 0.5$ directly yields $\mathcal{N}(0.5) = 0.2000$ (the entire $-0.0352$ / $-15.0\%$ drop; adding $B_\parallel = 7.5\text{ T}$ Zeeman lowers $\mathcal{N}(0.5)$ to $0.1028$ at $g^*=0.44$ or $0.0737$ at $g^*=0.60$, vs. $0.1756$ / $0.1388$ for pure Zeeman). Solving DiCarlo's self-consistent density-dependent splitting $\Delta_s = \gamma_1 \rho_1$ (thermally broadened 1D density, GaAs $m^* = 0.067 m_e$) yields asymmetric $0.7$-side suppression: $\mathcal{N}(0.3)=0.1945, \mathcal{N}(0.5)=0.2319, \mathcal{N}(0.7)=0.1778$ (asymmetry $+0.0167$) for literal $\gamma_1 = 0.012\,e^2/(4\pi\epsilon_0)$, and $\mathcal{N}(0.3)=0.1945, \mathcal{N}(0.5)=0.2151, \mathcal{N}(0.7)=0.1421$ (asymmetry $+0.0524$) for $2\gamma_1$.
     - **Actual size of Theorem 2's $O(V^3)$ term in DiCarlo's fit window ($w_{V^2} = 0.10250$ at $T_e = 290\text{ mK}$, $0.05615$ at $T_e = 0$):**
       - Finite-range Weber ($\sigma_U = 1.5 l_x, T_0=0.5$): $\delta\mathcal{N}_{\rm 2b}(0.5) = -0.00098\,\tilde u^2$ ($-0.42\%$ at $\tilde u=1$, $-1.67\%$ at $\tilde u=2$) — **9–36$\times$ smaller** than the $-0.0352$ drop.
       - Onsite `sfRG2` QPC ($U_0=0.70\tau, \Omega_x=0.35\tau$): $\delta\mathcal{N}_{\rm 2b}(0.50) = +0.00801$ ($+3.40\%$) and $\delta\mathcal{N}_{\rm 2b}(0.615) = +0.00679$ ($+2.89\%$) — **opposite sign**.
       - Onsite SOPT QPC (`2b+3b`): $\delta\mathcal{N}_{\rm int}(0.50) = +0.01344$ ($+5.71\%$), $\delta\mathcal{N}_{\rm int}(0.767) = -0.00099$ ($-0.42\%$).
       - Scale check (`sfRG2` riser): $k_B T_* = 167$–$176\,\mu\text{eV} \implies eV_{\max}/(k_B T_*) \approx 0.85$–$0.90$, showing DiCarlo's data are not deep in the $k_B T \ll e|V| \ll k_B T_*$ asymptotic FL regime.
     - **Result:** Explicitly withdrew attribution of the $-0.0352$ residual to Theorem 2.
3. **Reframed all other experimental comparisons (`SOLUTION.md` Table 2):** Heyder et al. (2015), Cronenwett et al. (2002), Schimmel et al. (2017), Ma et al. (2024), Gerber et al. (2025), and Lo et al. (2026) are now explicitly qualified as conditional consistency checks, noting parameter dependence and finite-$T$/finite-$V$ regime boundaries (e.g., Cronenwett FWHM at $eV \sim k_B T_K$, Ma et al. at $1.4\text{ K}$, Gerber/Lo finite-$T$ features).

---

## Additional Bibliographic and Archive Corrections
- **Prior Physics Commons submissions:** Replaced the outdated claim of "zero prior submissions" in `## Comparison with known results` with an explicit summary of **Issue #11569** (the sole prior PC-483 submission on `OpenRSI-Foundation/physics-commons`) and the exact numerical and scope updates relative to it.
- **Sources accuracy:** Corrected the title and publication venue of Oguri (`cond-mat/9704050`) from the mismatched 2001 paper to the actual opened paper *"Fermi-liquid theory for a conductance through an interacting region attached to noninteracting leads"*, *J. Phys. Soc. Jpn.* 66, 1427 (1997), and added the directly opened reference Reilly (*Phys. Rev. B* 72, 033309, 2005, `cond-mat/0403262`) cited in DiCarlo et al. (2006). Every one of the 23 listed sources was directly opened and read during this session.
