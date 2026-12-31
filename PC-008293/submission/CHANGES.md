# Changes in Response to Reviewer Requests on Issue #15160 (PC-008293)

This document lists each numbered reviewer request from GitHub issue `#15160` and summarizes exactly how the revised submission (`SOLUTION.md` and `verify.py`) addresses it, with before/after numbers.

---

## Reviewer Request 1: $\text{LaBeH}_8$ "Negative Theorem" (Former Result 4, `verify.py` Section 5b)

> *"1. Please either withdraw the LaBeH8 'negative theorem' (result 4, verify.py section 5b) or redo it with the actual anharmonic α²F, α²F^V and DOS: the script uses a single Gaussian α²F and a factorized vertex kernel in the FSR approximation, and its no-vertex and first-vertex values (134.8 K and 130.1 K) are far from the 163 K and 159 K full-bandwidth values of arXiv:2608.14949, Table 1."*

### Resolution: **Cleanly Withdrawn**
- **Data availability audit**: We downloaded and inspected the LaTeX source (`main.tex`, `supplementary.tex`, `pap.bib`) of `arXiv:2608.14949` and queried the Figshare API and web repositories. In `2608.14949/src/pap.bib` (lines 8–17), the authors explicitly comment `% TEMPORARY: Figshare DOI is a placeholder to be finalized when the dataset is published` and temporarily point to `doi:10.6084/m9.figshare.31136635.v1` (which contains only the $\text{H}_3\text{S}/\text{D}_3\text{S}$ dataset of `arXiv:2510.25902`). Actual ab initio anharmonic $\alpha^2 F(\omega)$, $\alpha^2 F^V(\omega,\omega')$, and electronic DOS for $\text{LaBeH}_8$ are not yet publicly available.
- **Action taken**:
  - Removed former Result 4 ("Quantitative Negative Theorem on $\text{LaBeH}_8$") from `SOLUTION.md` completely (the submission now presents four principal results).
  - Removed former Section 5b (the single-Gaussian, factorized-kernel FSR surrogate calculation producing `134.8 K / 130.1 K`) from `verify.py` completely.
  - Added an explicit entry in `SOLUTION.md` under `## Claim` (*Explicit boundaries of what remains open*) and `## Comparison with known results` stating plainly that no higher-order theorem or quantitative bound on $\text{LaBeH}_8$ is claimed without the actual ab initio spectral functions and DOS (noting only that published integrated parameters heuristically place $\text{LaBeH}_8$ in the moderate nonadiabatic regime, `w_V = 0.0128`, `S_lam * w_V = 0.0305`, published FBW shift `163 -> 159 K`, leaving the $49\text{ K}$ discrepancy open).

| Aspect | Before (Issue `#15160`) | After (Revised Submission) |
|---|---|---|
| Former Result 4 / `verify.py` Sec. 5b | Claimed "Quantitative Negative Theorem on $\text{LaBeH}_8$" using Gaussian $\alpha^2 F$ + factorized FSR (`134.8 -> 130.1 K`, `Hed+D3b` `< +0.2 K`) | **Withdrawn completely**; explicitly marked open pending public release of ab initio `arXiv:2608.14949` spectral functions & DOS |

---

## Reviewer Request 2: Rigor & Framing of Former Results 3 and 5 (`4/27` Bound, Assumed $\gamma_3$, and $\mathcal{F}_{\rm PS} = 1$ in Section 6)

> *"2. Please restate results 3 and 5 as model estimates and heuristics, or prove them: 4/27 is the radius of the scalar equation Γ = 1 + xΓ³, not shown to bound the frequency-dependent Eliashberg vertex series; the n=3 terms rest on an assumed γ3 (γ_g² or γ_g^1.5); and the validation in verify.py section 6 sets F_PS = 1 for every compound except H3S/D3S at 200 GPa, so it does not test the proposed invariant weight."*

### Resolution: **New Rigorous Banach-Space Proof for `4/27` on the Matrix Operator + Explicit Model-Estimate / Heuristic Reframing + Uniform $\mathcal{F}_{\rm PS}=1$ Section 6**

1. **Rigorous proof extending `4/27` directly to the frequency-dependent matrix Hedin–BS operator (New Theorem 2 & `verify.py` Section 4b)**:
   - Rather than invoking the scalar equation $\Gamma = 1 + x\Gamma^3$ by analogy with an ad-hoc match $x_{\rm eff} = \frac{3\pi}{4}\tilde{w}_V$, we prove **Theorem 2** directly on the frequency-dependent matrix Hedin–BS trilinear operator $(\mathcal{K}[A,B,C])(a,b) = \mathcal{F}_{\rm PS}\frac{k_B T}{N_F}\sum_m \tilde{\lambda}_{\rm ver}(m) I_G(a-m) I_G(b-m) A(a,a-m)B(a-m,b-m)C(b-m,b)$ in $(\mathbb{C}^{n_F\times n_F}, \|\cdot\|_\infty)$ at fixed normal-state propagator moments $\{I_G(j)\}$ (which holds unconditionally in linearized FSR for $Z(i\omega_j)>0$, and at each fixed-$(Z,\chi)$ step in FBW):
     - Exact $\ell_\infty$ trilinear operator norm (attained on $a=b$ by Cauchy–Schwarz): $\|\mathcal{K}\|_\infty = \sup_a \mathcal{F}_{\rm PS}\frac{k_B T}{N_F}\sum_m |\tilde{\lambda}_{\rm ver}(m)|\,|I_G(a-m)|^2$.
     - Whenever $\|\mathcal{K}\|_\infty < 4/27 \approx 0.14815$, the Banach Contraction Mapping Theorem proves existence and uniqueness in $B_{R_*}$ ($R_* \in [1,3/2)$), geometric Picard convergence with $L = 3(1-1/R_*) < 1$, simultaneous invertibility of the $\mathbb{C}$-linear anomalous (pairing) vertex operator $(\mathrm{Id} - \alpha\mathcal{L}_{\Gamma_N})$ with the same $L < 1$, termwise norm bounds $\|G_k\|_\infty \le C^{(3)}_k \|\mathcal{K}\|_\infty^k$, and the rigorous matrix Taylor series convergence radius **$\alpha_c^{\rm freq} \ge (4/27)/\|\mathcal{K}\|_\infty > 1$**.
     - Exact FSR closed form: $\|\mathcal{K}\|_\infty^{\rm FSR}(T) = \mathcal{F}_{\rm PS}\pi^2 N_F \kappa \int_0^\infty d\omega\,\alpha^2 F(\omega)\coth(\omega/2k_B T) \xrightarrow{T\to 0} \frac{\pi}{2}\tilde{w}_V^{(1)}$, yielding the exact $T\to 0$ sufficient condition $\tilde{w}_V^{(1)} < \frac{8}{27\pi} \approx 0.09431$ (correcting the previous submission's ad-hoc heuristic $\frac{3\pi}{4}\tilde{w}_V < 4/27 \iff \tilde{w}_V < \frac{16}{81\pi} \approx 0.06288$, which differed by the factor $3/2$).
   - **Direct numerical verification (`verify.py` Section 4b)**: Verified $\|G_k\|_\infty \le C^{(3)}_k \|\mathcal{K}\|_\infty^k$ for $k=1\dots 14$ and computed the exact 14th-order matrix Taylor convergence radius $\alpha_c^{\rm freq}$ across all 6 ab initio datasets in both FSR and FBW:
     - FSR (`F_PS=1, kappa=gam_g`): $\|\mathcal{K}\|_\infty \cdot \alpha_c^{\rm freq} \in [0.1538, 0.1597]$ — strictly $\ge 4/27 = 0.14815$ and tight within **$3.8\%\text{--}7.8\%$**! Specifically, `H3S-200-har` has $\|\mathcal{K}\|_\infty = 0.13317$ ($\alpha_c^{\rm Ban} = 1.112$, $\alpha_c^{\rm freq} = 1.180$, near the boundary; crosses outside when $\mathcal{F}_{\rm PS}=1.152$ gives $\|\mathcal{K}\|_\infty = 0.15342 > 4/27$, or under $\kappa=\gamma_g^{3/4}$ giving $\|\mathcal{K}\|_\infty = 0.17456$, $\alpha_c^{\rm freq} = 0.900 < 1$).
     - FBW: $\|\mathcal{K}\|_\infty^{\rm FBW} \in [0.01967, 0.06518] \ll 4/27$ ($\alpha_c^{\rm freq} \in [3.502, 12.075]$), proving all 6 datasets lie deep inside the FBW matrix Hedin–BS radius (including converged 10-band $\text{H}_3\text{S}$-200-anh at $\mathcal{F}_{\rm PS}=1.061$: $\|\mathcal{K}\|_\infty = 0.05396$, $\alpha_c^{\rm Ban} = 2.746$, $\alpha_c^{\rm freq} = 4.117$).
   - **Explicit scope boundary**: Stated plainly in `SOLUTION.md` that Theorem 2 bounds the *tree-resummed matrix Hedin–BS operator* ($C^{(3)}_{n-1}$ diagrams); the *full* 1PI skeleton series ($1, 1, 4, 27, \dots$) grows factorially and is expected to be asymptotic.

2. **Explicit restatement of $n=3$ & Hedin–BS $T_c$ calculations as separable-kernel model estimates**:
   - Restated Result 3 and `verify.py` Section 4c explicitly as **separable-kernel model estimates** anchored to verbatim ab initio $n=1$ ($\alpha^2 F$) and $n=2$ ($\alpha^2 F^V$) with an assumed positive 3-phonon kernel $\alpha^2 F^{(3)} = \gamma_3 \alpha^2 F(\omega_1)\alpha^2 F(\omega_2)\alpha^2 F(\omega_3)$ scanned over $\gamma_3 \in [\gamma_g^2, \gamma_g^{3/2}]$. Stated explicitly in `## Claim` (*Explicit boundaries*) that no DFT/DFPT code evaluates the 6-leg $\alpha^2 F^{(3)}$ and that uncomputed 6-leg phase interference could modify both magnitude and sign.

3. **Explicit restatement of Result 4 (former Result 5) & `verify.py` Section 6 as an empirical/heuristic scaling criterion using uniform $\mathcal{F}_{\rm PS} = 1$**:
   - Removed the selective insertion of $\mathcal{F}_{\rm PS} = 1.0614$ on 200 GPa $\text{H}_3\text{S}/\text{D}_3\text{S}$ in Section 6: published EPW `ver-FSR`/`ver-FBW` outputs were themselves computed by EPW with $P \to N_F$ ($\mathcal{F}_{\rm PS} = 1$), and band grids are unavailable for most compounds. Section 6 now uses **uniform $\mathcal{F}_{\rm PS} = 1.0$ across all 17 published records** and explicitly states that it validates the heuristic $S_\lambda w_V$ scaling (removing $1/Z_{\rm prim}$ and adding $S_\lambda$) rather than $\mathcal{F}_{\rm PS}$ (which is proved and verified independently in Result 1 / Section 2 via Theorem 1 and the $48^3$ $\text{H}_3\text{S}$ folding test).
   - Also removed observed `dTc/Tc` from the regime classification logic in Section 6b, making the 4-tier classification purely a-priori computable (`S_lam * w_V` and $\frac{\pi}{2}w_V$) with zero data leakage, and added Spearman rank correlations alongside Pearson $r$ and Einstein-FSR calibration of $c_{\rm FSR}$ in Section 5c.
   - Reframed the Chubukov et al. (`arXiv:2604.14294`) bipolaron check explicitly as a single-band Holstein/RPA order-of-magnitude heuristic and aligned it with the spin-$1/2$ bipolaron relation of Sec. III & Sec. V ($\mu_{\rm BP} = -g^2/\omega_0^2$, $\lambda_0 = \lambda_{\rm BP}(N_F W) \implies \lambda_{\rm BP} = \lambda_0/(N_F W)$ against $n\to 0$ threshold $0.5$, or equivalently single-polaron $\lambda_p = \lambda_0/(2 N_F W) = \lambda_{\rm BP}/2$ against spin-$1/2$ threshold $0.25$).

| Quantity | Before (Issue `#15160`) | After (Revised Submission) |
|---|---|---|
| Matrix Hedin–BS convergence criterion | Scalar analogy $x_{\rm eff} = \frac{3\pi}{4}\tilde{w}_V < 4/27$ ($\tilde{w}_V^{\rm crit} = 0.06288$); not proved for frequency-dependent operator | **Rigorous Theorem 2**: $\|\mathcal{K}\|_\infty < 4/27$ on matrix operator ($\alpha_c^{\rm freq} \ge (4/27)/\|\mathcal{K}\|_\infty$, verified to $4\text{--}8\%$ in FSR via 14th-order Taylor series); exact $T\to 0$ FSR bound $\frac{\pi}{2}\tilde{w}_V^{(1)} < 4/27 \iff \tilde{w}_V^{(1)} < 0.09431$ |
| `H3S-200-har` FSR status | Claimed $x_{\rm eff} = 0.192 > 4/27$ (strictly divergent) | Exact $\|\mathcal{K}\|_\infty = 0.13317$ ($\alpha_c^{\rm freq} = 1.180$ at $\mathcal{F}_{\rm PS}=1,\kappa=\gamma_g$: near boundary); crosses $4/27$ at $\mathcal{F}_{\rm PS}=1.152$ ($0.15342$) or $\kappa=\gamma_g^{3/4}$ ($0.17456$, $\alpha_c^{\rm freq} = 0.900 < 1$) |
| $n=3$ & Hedin–BS $T_c$ framing | Stated without prominent model-estimate qualifier in Result 3 | Explicitly stated as **separable-kernel model estimates** resting on assumed $\gamma_3 \in [\gamma_g^2, \gamma_g^{3/2}]$ |
| Section 6 $\mathcal{F}_{\rm PS}$ treatment | Mixed ($\mathcal{F}_{\rm PS} = 1.0614$ on 200 GPa $\text{H}_3\text{S}/\text{D}_3\text{S}$, $1.0$ elsewhere) | **Uniform $\mathcal{F}_{\rm PS} = 1.0$ everywhere**, matching published EPW convention; explicitly scoped as testing $S_\lambda w_V$ heuristic, not $\mathcal{F}_{\rm PS}$ |
| `ver-FBW` Pearson $r$ (`N=17` / `N=15` hyd+Pb) | `0.2967 -> 0.4880 -> 0.7036` / `0.6564 -> 0.8031 -> 0.8491` | `0.2967 -> 0.4888 -> 0.7161` (Spearman `0.2825 -> 0.6215 -> 0.7867`) / `0.6564 -> 0.8003 -> 0.8510` |
| Einstein-FSR $c_{\rm FSR}$ range | Quoted `0.96-1.31` without code check | Explicitly verified in `verify.py` Sec. 5c: `[0.94, 1.70]` for $\lambda\in[0.8,3.0]$ (`[0.94, 1.24]` for $\lambda\ge 1.5$) |

---

## Reviewer Request 3: Reconciling the Two $\pm 1\text{ eV}$ Baselines & Proving Widened-Window Convergence (`verify.py` Section 3)

> *"3. Please reconcile the two baselines in the energy-window study (verify.py section 3): at the same ±1 eV window the benchmark gives 188.55/177.89 K but the window table gives 194.17/183.02 K (different DOS arrays and N_F), and the values still move between ±10 and ±25 eV, so show which DOS reproduces the published numbers and that the widened-window result is converged."*

### Resolution: **Complete 4-Way Reconciliation, `0.01 K` Convergence on the 10-Band EPW Wannier Manifold, and Diagnosis of 16-Band UV $\chi$-Drift**

1. **Which DOS reproduces published numbers & why `194.17 / 183.02 K` occurred (`verify.py` Section 3a)**:
   - `EPW_anharmonic/fbw_na/H3S.dos` (`[-1.00, +0.95] eV`, $\Delta E = 0.05\text{ eV}$, $E_F = 17.620955\text{ eV}$, $N_F^{\rm EPW} = 0.29363\text{ eV}^{-1}/\text{spin}$, 10-band Wannier tetrahedron DOS) is the verbatim DOS used by EPW (`arXiv:2507.01897` & `2510.25902` Table 1: `189 / 178 K`). Our solver reproduces **`188.56 / 177.89 K` (`-10.68 K`, `-5.66%`)** within `0.45 K`.
   - Previous `verify.py` Section 3 obtained `194.17 / 183.02 K` at $\pm 1\text{ eV}$ because it switched to the separate 16-band QE `dos.x` file `band/H3S.dos` ($E_F = 17.619\text{ eV}$) **and** replaced the Eliashberg denominator $N_F$ by $N_F^{\rm DFT} = 0.27830$ ($5.22\%$ lower on the steep vHs flank) while keeping $\alpha^2 F$ and $\alpha^2 F^V$ normalized to $N_F^{\rm EPW} = 0.29363$—inconsistently rescaling the effective coupling upward by $N_F^{\rm EPW}/N_F^{\rm DFT} = 1.055$ and inflating `FBW` by $+5.61\text{ K}$.
   - Using `band/H3S.dos` on `[-1.00, +0.95] eV` with **consistent** $N_F^{\rm EPW} = 0.29363$ gives `186.36 / 175.80 K` (`-10.56 K`, `-5.67%`), isolating the pure $-2.20\text{ K}$ Wannier-vs-DFT DOS shape difference near the vHs peak.
   - Using a **spliced 10-band EPW Wannier DOS** (verbatim `EPW H3S.dos` inside `[-1.00, +0.95] eV`, extended outside on a uniform `0.05 eV` grid using bands 1–10 of the unfolded $48^3$ DFT grid with consistent $N_F^{\rm EPW} = 0.29363$) reproduces **`188.56 / 177.89 K` identically at $\pm 1\text{ eV}$**.

2. **Numerical demonstration of `0.01 K` convergence on the 10-band EPW Wannier manifold (`verify.py` Section 3b)**:
   - Bands 1–10 (`nbndsub = 10` in EPW, H-$s$/S-$s,p,d_{t_{2g}}$) span `[-25.24, +22.02] eV`. Extending the spliced 10-band DOS from $\pm 1\text{ eV}$ through $\pm 2, \pm 5, \pm 10, \pm 15, \pm 20, \pm 25, \pm 30\text{ eV}$ converges to **`0.01 K`** between $\pm 25\text{ eV}$ and $\pm 30\text{ eV}$ in **both** `FBW` (`182.55 -> 182.56 K`, `ver-FBW` `164.98 -> 164.99 K`, $\Delta T_c = -17.57\text{ K}$, `-9.62%`) and `FBW+mu` (`175.01 -> 175.02 K`, `ver-FBW+mu` `157.84 -> 157.85 K`, $\Delta T_c = -17.17\text{ K}$, `-9.81%`).
   - Doubling the Matsubara cutoff from `wscut = 2.5 eV` to `5.0 eV` leaves the converged fractional vertex shift invariant to `0.03` percentage points (`-9.65%` in `FBW`, `-9.81%` in `FBW+mu`).

3. **Diagnosis of why 16-band `band/H3S.dos` kept moving between $\pm 10$ and $\pm 25\text{ eV}$ (`verify.py` Section 3c)**:
   - Unoccupied free-electron-like bands 11–16 span `[+14.49, +41.64] eV` with no matching valence counterpart below `-25.24 eV`. In constant-$\alpha^2 F$ FBW theory, the energy-shift integral $I_\chi(\omega_j)$ has a $1/\varepsilon$ UV tail; integrating across asymmetric unoccupied bands 11–16 drives $\chi(i\omega_0)$ from `+38.08 meV` ($\pm 10\text{ eV}$) through `-12.00 meV` ($\pm 25\text{ eV}$) to `-61.73 meV` (Full 16-band), shifting $E_F$ off the vHs peak and pulling `FBW` down (`186.54 -> 177.65 -> 166.90 K`).
   - Isolating the strictly UV-convergent $1/\varepsilon^2$ integrals $I_Z, I_\phi$ by setting $I_\chi = 0$ on the 16-band DOS confirms monotonic convergence to `< 0.2 K` across `±20 -> ±25 -> ±30 -> Full16`: `FBW` `179.90 -> 179.85 -> 179.82 -> 179.79 K`, `ver-FBW` `161.79 -> 161.64 -> 161.54 -> 161.45 K` ($\Delta T_c = -18.11 \to -18.35\text{ K}$, `-10.07% -> -10.20%`).

4. **Updated combined audit (`verify.py` Section 4d)**:
   - Replaced the inconsistent `band/H3S.dos` (`NF_b`) $\pm 10\text{ eV}$ entry (`192.79 -> 174.30 -> 175.71 K` at $\mu^*=0.16$) with the converged 10-band full-bandwidth DOS (`NF_EPW = 0.29363`, $\mathcal{F}_{\rm PS} = 1.061$): `182.56 -> 163.83 -> 165.59 K` at $\mu^*=0.16$, and `192.87 -> 174.33 -> 176.04 K` at $\mu^*=0.13$ (the value adopted in `arXiv:2608.14949`, lying cleanly inside experiment `175-185 K`).

| Energy-window audit ($\text{H}_3\text{S}$ 200 anh, $\mu^*=0.16$) | Before (Issue `#15160`, mismatched `NF_DFT=0.27830`, 16-band) | After (Revised, consistent `NF_EPW=0.29363`, spliced 10-band Wannier) |
|---|---|---|
| $\pm 1\text{ eV}$ baseline (`FBW / ver-FBW`) | Benchmark `188.55/177.89 K` vs Table `194.17/183.02 K` (**discrepancy +5.6 K**) | **Both identically `188.56 / 177.89 K`** (`-10.68 K`, `-5.66%`; matches pub `189/178 K`) |
| $\pm 10\text{ eV}$ (`FBW / ver-FBW`) | `192.79 / 175.44 K` (`-17.35 K`, `-9.00%`) | `186.62 / 170.04 K` (`-16.59 K`, `-8.89%`) |
| $\pm 25\text{ eV}$ (`FBW / ver-FBW`) | `182.73 / 163.97 K` (`-18.76 K`, `-10.27%`, **not converged**) | `182.55 / 164.98 K` (`-17.57 K`, `-9.62%`) |
| $\pm 30\text{ eV}$ / Full 10-band (`FBW / ver-FBW`) | Not tested | **`182.56 / 164.99 K` (`-17.57 K`, `-9.62%`, converged to `0.01 K`)** |
| $\pm 25 \to \pm 30\text{ eV}$ (`FBW+mu / vFBW+mu`) | Not converged (`173.47/154.99` at $\pm 25\text{ eV}$) | **`175.01/157.84 -> 175.02/157.85 K` (`-17.17 K`, `-9.81%`, converged to `0.01 K`)** |
| Combined full-BW + $\mathcal{F}_{\rm PS}=1.061$ + `Hed+D3b` | `192.79 -> 174.30 -> 175.71 K` ($\pm 10\text{ eV}$, $\mu^*=0.16$, mismatched `NF`) | `182.56 -> 163.83 -> 165.59 K` ($\mu^*=0.16$); **`192.87 -> 174.33 -> 176.04 K`** ($\mu^*=0.13$, inside expt `175-185 K`) |

---

## Additional Primary-Source Corrections Caught During Revision Audit

While re-verifying every cited paper from its primary LaTeX/PDF source (`work/PC-008293/literature.md`), we caught and fixed five factual/citation errors:
1. **Chubukov et al. (`arXiv:2604.14294`) spin-$1/2$ bipolaron parameter**: Fixed from $\lambda_p = \lambda_0 / (4 N_F W)$ (previous submission) to the spin-$1/2$ bipolaron relation of `2604.14294` Sec. III & Sec. V ($\mu_{\rm BP} = -g^2/\omega_0^2$, rescaled mapping $\lambda_0 = \lambda_{\rm BP}(N_F W)$ $\implies$ **$\lambda_{\rm BP} = \lambda_0 / (N_F W) = 2\lambda_p$** against $n\to 0$ threshold $0.5$, or equivalently single-polaron $\lambda_p = \lambda_0/(2 N_F W)$ against spin-$1/2$ threshold $0.25$). Across all 22 records, $\lambda_{\rm BP}$ spans **`[0.0111, 0.1485]`** (`[0.0351, 0.0626]` across all high-pressure anharmonic hydrides; $\lambda_p = \lambda_{\rm BP}/2 \in [0.0055, 0.0743] < 0.25$).
2. **$Fm\bar{3}m$ $\text{YH}_{10}$ (250 GPa, `arXiv:2608.11428` Table 2)**: Fixed from `(NF=0.450, lam=2.66, wlog=114 meV, Tc=280 K, mu*=0.10)` to verbatim Table 2 values **`(NF=0.375, lam=2.17, wlog=109 meV, Tc=260 K, mu*=0.11)`**.
3. **$Im\bar{3}m$ $\text{CaH}_6$ soft-mode entry (`arXiv:2105.02296` Table 1)**: Fixed pressure and $\lambda$ from `(150 GPa, 5.80)` to verbatim Table 1 values **`(100 GPa, 5.81)`**.
4. **Equation & table numbers in primary LaTeX sources**: Verified and fixed `arXiv:2507.01897` (`Eqs. 18–20` $\to$ **`Eqs. 23–26`**, `Eqs. 28–29` $\to$ **`Eqs. 34–35`**, isotropic $P\to N_F$ in **`Eq. 31`**), `arXiv:1911.12872` (`Eq. 16` $\to$ **`Eq. 20`** for $P = C(0)/N_0^3$), and `arXiv:2609.30564` (`Tables 1–2` $\to$ **`Tables 1 & 3`**).
5. **Author/title metadata in `## Sources`**: Fixed `arXiv:2609.30564` author (`M. ElMeligy` $\to$ **`S. ElMeligy`**), `arXiv:2603.03492` authors & title (`R. Bianco, Đ. Dangić, I. Errea, Non-perturbative nonlinear...` $\to$ **`R. Bianco, I. Errea, Enhanced superconductivity in palladium hydrides by non-perturbative electron-phonon effects`**), `arXiv:2608.11428` (`P. P. Ferreira` $\to$ **`P. N. Ferreira`**), and verified all arXiv DOIs and journal references against opened `abs.html` pages.
