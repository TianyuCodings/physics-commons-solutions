# Summary of Revisions for PC-001490 (Issue #11662)

Every numbered reviewer request on Issue `#11662` has been fully addressed, along with additional table and equation-number citation corrections discovered during our verbatim literature audit. All revised calculations are reproduced by `/workspace/submission/PC-001490/verify.py` (`python3 -W error`, exit code `0`, runtime `131.17 s`).

---

## Reviewer Request 1 — ETMC Module 3 Finite-Volume $\pi\Delta$ Self-Energy & Withdrawal of the $f_{\Delta\Delta\pi}$ Bound

**Reviewer concern:** Module 3 of the previous `verify.py` added the lattice sum to the infinite-volume integral (`IV - ref + FV sum`), weighted the lattice sum $4\pi\times$ larger than the integral, and had a rest-frame $L=64$ sum equal to zero to rounding over $1090\text{–}1360\text{ MeV}$; redoing the coupled fits, $f_{\Delta\Delta\pi}$ profile/bound, and related claims (or withdrawing them) was requested.

**Exact diagnosis & code fixes implemented in Module 3:**
1. **Eliminated double counting:** Replaced `sigma_piD_IV(E).real - SIG_REF + sigma_piD_FV(E, dv)` with the exact finite-volume replacement of the active IR piece:
   $$\Sigma_{\pi\Delta}^{\rm FV}(E^*,\bm P,L) = \Sigma_{\pi\Delta}^{\rm UV}(E^*) + \Sigma_{\pi\Delta,H}^{\rm FV}(E^*,\bm P,L),$$
   where $\Sigma_{\pi\Delta}^{\rm UV}(E^*) = \int_0^{\Lambda_{\pi\Delta}} \frac{4\pi p^2\,dp}{(2\pi)^3}\frac{1 - H_\pi(\sigma, E^*)}{2\omega_\pi(p)} v^2(p)\tau_\Delta'(\sigma)$ and $\Sigma_{\pi\Delta,H}^{\rm FV} = \frac{1}{L^3}\sum_{\bm k_{\rm lab}} \frac{H_\pi(\sigma, E^*)}{2\omega_\pi(\bm k_{\rm lab})} v^2(p_{\rm cm})\tau_\Delta^{\rm FV}(\sigma, \bm P - \bm k_{\rm lab})$.
2. **Fixed the $4\pi$ measure mismatch:** Restored the spherical factor $4\pi$ in the infinite-volume 3D measure $\frac{4\pi p^2\,dp}{(2\pi)^3}$ (matching $L^{-3}\sum_{\bm k}$) and changed the $P_{33}$ K-matrix coupling prefactor from `(4*pi/3) / (C_pref * ainv^3)` to `(1/3) / (C_pref * ainv^3)` (and identically `(1/3)` in `extract_pole` and $1-\eta_{P_{33}}$). Added the subthreshold $L\to\infty$ subtraction $B_\infty = (-q^2)^{3/2}\theta(-q^2)$ in $\tau_\Delta^{\rm FV}$ so that the finite-volume shift vanishes exponentially below the $N\pi$ threshold.
3. **Fixed hidden negative-$\sigma$ spurious-pole bug:** Replaced the previous $p \in [0,\infty)$ quadrature (which crossed a spurious zero of $1/\tau_2'(\sigma)$ near $\sigma \approx -5.3\times 10^6\text{ MeV}^2$, $p \approx 2.6\text{ GeV}$) with $\Lambda_{\pi\Delta} = 1550\text{ MeV}$ (consistent with the rest of the paper).
4. **Verified $L \to \infty$ convergence & rest-frame $L=64$ kinematics:** At $E^* = 1200\text{ MeV}$, $\Sigma_H^{\rm IV} = -0.15202$ is matched smoothly at $L=14, 18\text{ fm}$ by $\Sigma_H^{\rm FV} = -0.16422, -0.13832$ in $\bm d=(0,0,0)$ and $-0.16262, -0.13997$ in $\bm d=(0,0,1)$. At ETMC's single volume $L/a=64$ ($L = 5.126\text{ fm}$, $2\pi/L = 241.85\text{ MeV}$), the rest-frame active IR sum vanishes identically over $1090\text{–}1360\text{ MeV}$ ($\max|\Sigma_H^{\rm FV}| = 2.34\times 10^{-15}$) because $\bm n = \bm 0$ has $p_{\rm cm}=0 \implies v^2=0$ and $|\bm n|\ge 1$ has $\sqrt{\sigma} \le 1053.4\text{ MeV} < \sqrt{\sigma_{\min}(E^*)}$, whereas moving frames $\bm d^2 = 1, 2, 3$ have $1\text{–}4$ active modes ($\Sigma_H^{\rm FV}(1350) = -1.224$ at $\bm d^2=1$ and $-2.149$ at $\bm d^2=3$).

**Old vs. new ETMC results & withdrawn claims:**
- **Withdrawn:** The previous submission's $|f_{\Delta\Delta\pi}| \lesssim 9.1$ ($95\%$ CL) and $1-\eta_{P_{33}}(1350) \le 0.17\%$ upper bounds are **withdrawn**. With the corrected 3D $\Sigma_{\pi\Delta}^{\rm FV}$ and unconstrained $\Gamma_R$, the 18-level profile likelihood is flat:

| $f_{\Delta\Delta\pi}$ | Old $\Delta\chi^2$ (buggy) | New $\Delta\chi^2$ (corrected) | Old pole [MeV] | New pole [MeV] | Old $1-\eta(1350)$ | New $1-\eta(1350)$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $0.0$ | $+0.00$ | $+0.00$ | $1274.8 - 53.1i$ | $1274.8 - 53.1i$ | $0.000\%$ | $0.000\%$ |
| $1.0$ | $+0.03$ | $+0.00$ | $1275.2 - 53.4i$ | $1274.8 - 52.9i$ | $0.04\%$ | $0.038\%$ |
| $2.0$ | $+0.12$ | $+0.01$ | $1276.5 - 54.4i$ | $1274.8 - 52.3i$ | $0.17\%$ | $0.153\%$ |
| $4.0$ | $+0.48$ | $+0.04$ | $1281.9 - 58.7i$ | $1274.9 - 49.8i$ | $0.07\%$ | $0.595\%$ |
| $6.0$ | $+1.13$ | $+0.10$ | $1291.6 - 67.4i$ | $1274.8 - 45.9i$ | $0.03\%$ | $1.278\%$ |
| $8.0$ | $+2.33$ | $+0.18$ | $1304.8 - 68.1i$ | $1274.6 - 40.4i$ | $0.02\%$ | $2.125\%$ |
| $10.0$ | $+5.26$ | $+0.28$ | $1314.1 - 54.6i$ | $1274.0 - 33.7i$ | $0.01\%$ | $3.038\%$ |
| $12.0$ | $+14.72$ | $+0.41$ | $1306.0 - 30.2i$ | $1273.0 - 25.8i$ | $0.01\%$ | $3.913\%$ |
| $16.0$ | — | $+0.75$ | — | $1269.7 - 8.1i$ | — | $5.227\%$ |

- **Retained & refined:** The Sheet-II $\Delta(1232)$ pole and PDG residue UQ across 14 levels ($1268.0 \pm 10.9_{\rm stat} \pm 0.2_{\rm mod} \pm 13.7_{t_{\min}} - i[50.6 \pm 13.2_{\rm stat} \pm 0.1_{\rm mod} \pm 5.6_{t_{\min}}]\text{ MeV}$) and 18 levels ($1274.6 \pm 6.8_{\rm stat} \pm 0.2_{\rm mod} \pm 10.8_{t_{\min}} - i[53.0 \pm 13.6_{\rm stat} \pm 0.1_{\rm mod} \pm 6.7_{t_{\min}}]\text{ MeV}$), the 12-level kinematic lever-arm collapse ($1237.2 - 8.9i\text{ MeV}$), and the quantitative chiral check ($f_{\Delta\Delta\pi}=2.0 \implies \Delta\chi^2 = +0.01$, pole shift $< 0.9\text{ MeV}$, $1-\eta(1350)=0.153\%$). Also corrected the ETMC table citation from "Table II" to **Table X** (`tab:energy_ratio`) and clarified that our 18 levels are the $(S_{31}, P_{33})$-accessible subset out of the 34 rows in Table X.

---

## Reviewer Request 2 — Verbatim Resolution of `arXiv:2509.24778` Eq. (2.5)

**Reviewer concern:** The previous write-up misquoted `arXiv:2509.24778` Eq. (2.5) and claimed a sign typo; the arXiv text actually prints $\widehat{F}_3 = \widehat{F}/3 + \widehat{F}(1 - \widehat{\mathcal{M}}_{2,L}\widehat{G})^{-1}\widehat{\mathcal{M}}_{2,L}\widehat{F}$ with $\widehat{\mathcal{M}}_{2,L} = (\widehat{\mathcal{K}}_{2,L}^{-1} - \widehat{F})^{-1}$, which transforms into our form under $\mathcal{K}_2 \to -\mathcal{K}_2$.

**Exact resolution implemented in `SOLUTION.md` and `verify.py` (Module 1a):**
1. **Misquotation acknowledged and headline typo claim withdrawn:** We removed all headline "sign typo discovered in `2509.24778`" claims, quoted `arXiv:2509.24778` Eq. (2.5) verbatim from `Npipi.tex` line 143, and explicitly confirmed the reviewer's algebraic mapping $\widehat{\mathcal{K}}_{2,L} \to -\widehat{\mathcal{K}}_{2,L}$.
2. **Demoted to a verified technical convention note:** We documented that Eq. (2.5) carries the $i$-absorbed boldface sign pattern of Draper et al. (`arXiv:2303.10219` Eq. (3.30)), whereas Eqs. (2.11), (2.26), (3.4)–(3.5) (which print $(1 + \widehat{G}\widehat{\mathcal{M}}_{2,L})^{-1}$ and $\frac{1}{3} - \widehat{F}(\widehat{\mathcal{M}}_{2,L} + \widehat{\mathcal{D}}_L^{(u,u)})$), Eqs. (5.3), (A.12), (A.15), and Sec. 5 Figs. 3–4 of `arXiv:2509.24778` use the real-valued `2105.12094`/`2401.06609` convention $\widehat{\mathcal{M}}_{2,L} = (\widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F})^{-1}$ and $\widehat{F}_3 = \widehat{F}/3 - \widehat{F}(\widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F} + \widehat{G})^{-1}\widehat{F}$. Verified numerically on `2509.24778` Sec. 5's $M_\Delta = 1335\text{ MeV}$ bound state ($|\mathcal{K}_2^{-1} + F_\infty| = 1.37\times 10^{-5}$ vs. $|\mathcal{K}_2^{-1} - F_\infty| = 1.01\times 10^{-2}$) and by reproducing Figs. 3–4 of `2509.24778` to 4 significant digits (including the sign of the $M_\pi^3 \mathcal{K}_0 = \pm 500$ shift!).

---

## Reviewer Request 3 — Genuine Implementation of All-Isospin/All-Frame Coupled $(2+3)$ RFT QC, Physical RFT $\leftrightarrow$ FVU Equivalence, Pure SAID WI08 Calibration (No Chosen Pole), & Honest Scoping

**Reviewer concern:** Either genuinely derive and implement the claimed spin- and isospin-complete coupled $(2+3)$ quantization condition across all stated isospins and frames, or restrict title/claims to the rest-frame $J=1/2$ Roper model tested on synthetic levels, with random-matrix equivalence and a Lang comparison calibrated to uncited SAID values + a chosen pole position.

**Exact upgrades & honest scoping implemented:**
1. **Genuinely derived, implemented, and numerically tested the full spin-$1/2$ coupled $(2+3)$ RFT quantization condition across ALL 3 isospins ($I = 5/2, 3/2, 1/2$) and ALL 4 frames ($\bm d^2 = 0, 1, 2, 3$) (new Modules 1 & 2):**
   - Implemented exact closed-form `arXiv:2509.24778` App. C Wigner rotation matrices $D(\bm p), \overline{D}(\bm p)$ (verified vs. 2D Gauss–Legendre quadrature to `1.46e-11`, $D = \overline{D}^\dagger$ to `1.12e-16`), `F_pair_block` (Eq. (A.15) pole residue verified to `1.35e-07` including $\ell=0\leftrightarrow 1$ parity mixing), $N\pi\pi\pi$ Landau-avoiding $H_\pi(\sigma, E^*)$, and Lorentz-covariant Dirac ($J^P = 1/2^+$) and Rarita–Schwinger ($J^P = 3/2^+$) $\overline{\mathcal{K}}_{23}^{I}$ couplings (Hermiticity & $\mathrm{LG}(\bm P)^D$ covariance verified across all 12 channels to $\le 4.04\times 10^{-15}$; rest-frame RS $P_{33}$ purity to `6.77e-16`).
   - Quantitatively reproduced `arXiv:2509.24778` Sec. 5 Figs. 3 & 4 ($I=5/2, G_{1g}(0)$): `L=4 -> 5.82598`, `L=5 -> 5.74332`, `L=6 -> 5.70949` ($N\pi\pi$), `L=7 -> 5.86981` ($\Delta\pi$); `M_pi^3 K_0 = [-500, 0, +500]` giving `[5.86854, 5.82598, 5.79108]` ($L=4$) and `[5.75288, 5.74332, 5.73513]` ($L=5$).
   - **Replaced random-matrix equivalence with physical spectrum equivalence:** Derived the exact Hermitian coupled $(2+3)$ dimer-spectator FVU matrix $\mathcal{M}_{\rm FVU}^{I}$ and independently solved for physical finite-volume energy levels from BOTH $\det[\widehat{\mathcal{F}}_{L,\Lambda}^{-1} + \widehat{\mathcal{K}}_{{\rm df},\Lambda}] = 0$ and $\det[\mathcal{M}_{{\rm FVU},\Lambda}] = 0$ across all 12 channels ($I \in \{5/2, 3/2, 1/2\} \times \bm d^2 \in \{0, 1, 2, 3\}$), matching to `max|dE| = 1.50e-12 M_pi` (`max|logdet| = 3.04e-12`), plus exact $g_{23}=0$ decoupling to independent QC2/QC3 levels (`<= 3.1e-14`) and physical $g_{23}\ne 0$ hybridization shifts (`+0.00509, +0.00358, -0.00065, +0.00199 M_pi`).
2. **Removed the chosen-pole constraint & uncited SAID values in Modules 4 & 5:**
   - Replaced the previous 9 uncited `SAID_A` points + artificial pole-pinning residual `det(M(1348 - 84i)) / 0.05` + `c_11 / 5` prior with the **26 official GWU/INS SAID WI08 $P_{11}$ single-energy solution (SES) data points** (`Workman et al., Phys. Rev. C 86, 035202 (2012), arXiv:1204.2277; https://gwdac.phys.gwu.edu`), fixed $m_R = 2000\text{ MeV}$ (`arXiv:2611.17139` Table 2 Fits 5–7), and **zero pole constraint**.
   - **Old vs. new Roper calibration, Lang comparison, and synthetic CLS-D200 closure:**
     - Physical Roper pole: old (pinned to `1348 - 84i`) $\to$ new (emergent, zero constraint): **$1351.75 - 97.72i\text{ MeV}$**, $|r_{N\pi}| = 35.89\text{ MeV}$, $\theta = -121.4^\circ$.
     - Zero-free-parameter Lang et al. (`1610.01422` Table III) $\chi^2$: old `5.03/3 (1.68)` $\to$ new **`4.77/3 (1.59)`** ($[970.5, 1266.2, 1430.0]\text{ MeV}$ vs. $[963(12), 1348(58), 1495(42)]\text{ MeV}$).
     - Synthetic CLS-D200 benchmark truth: old `1448.24 - 68.09i MeV` $\to$ new **`1448.91 - 71.56i MeV`** (`|r_Npi| = 39.64 MeV, th = -143.1 deg, |g_piD(100)| = 5.48, |g_sigN(100)| = 3.91e-3`).
     - Synthetic CLS-D200 5-model AIC + 50-bootstrap recovery: old `1447.9 +- 5.8 +- 3.7 - i(64.3 +- 6.0 +- 6.5)` $\to$ new **`1446.5 +- 5.9_stat +- 2.7_mod - i(65.6 +- 5.3_stat +- 3.5_mod) MeV`** (pulls `-0.37 sigma`, `+0.94 sigma`), `|r_Npi| = 37.4 +- 4.0_stat +- 3.7_mod MeV`, `th = -141.2 +- 10.9_stat +- 3.3_mod deg`.
3. **Explicitly scoped title, Result, and Which open part:** Clearly distinguishes the all-isospin, all-frame coupled $(2+3)$ RFT quantization condition (Modules 1–2) from the rest-frame $J^P = 1/2^+$ Roper IVU/FVU engine (Modules 4–5), and explicitly labels the CLS-D200 multi-volume pole/residue extraction as a **synthetic closure benchmark** (as distinct from real ETMC and Lang et al. lattice spectra).

---

## Additional Citation & Normalization Fixes Discovered in Audit
- Corrected three `.tex`-line-number citations in the previous write-up to their exact published arXiv equation numbers: `arXiv:2611.17139` **Eq. (46)** (not "Eq. 486") and **Eq. (124)** (not "Eqs. 421–423"), and `arXiv:2510.24596` **Eqs. (26)–(27)** (not "Eqs. 519–539").
- Added exact subthreshold $L \to \infty$ asymptotics subtraction ($B_\infty = (-q^2)^{3/2}\theta(-q^2)$ in $\Delta$, $f_{vs,\infty} = -\sqrt{-q^2}/(16\pi E_{\rm sub})\theta(-q^2)$ in $\pi\pi$) inside `build_volume_cache` (Modules 4–5) so that subthreshold finite-volume shifts vanish exponentially as $L \to \infty$.
