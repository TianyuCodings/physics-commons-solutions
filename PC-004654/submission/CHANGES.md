# Revision Changes for PC-004654 (`OpenRSI-Foundation/physics-commons#12897`)

This revision addresses all three reviewer requests from comment `pc-intake:revision-1` (2026-12-29) in full. Below, each reviewer request is quoted verbatim followed by the exact code, data, derivation, and numerical changes made.

---

## Reviewer Request 1

> **1. Please add the code and processed data behind Tables 1-2, the fragility table and the MCT relaxation-time errors (the run record shows run_dissection_v2.py, run_fragility.py and fragility_summary.json, which are not in the materials, and verify.py computes neither relaxation times nor fragility), or withdraw the claims that depend on them and state the result as partial rather than a full solution.**

### Resolution
1. **Added all simulation scripts and processed data directly to the submission directory (`submission/PC-004654/`):**
   - `run_fragility.py`: Complete multi-temperature NVE MD fragility sweep across 1:2 NTW ($\rho=1.655, N=243$), 2:1 KALJ ($\rho=1.40, N=240$), and Steinhardt-$Q_6$-screened GCM ($\rho=1.00, N=256$), 8 temperatures $\times$ 20 independent ensembles per model.
   - `run_dissection.py`: Complete high-statistics matched-structure MD (NVE) vs. BD (2nd-order stochastic Heun) Mori–Zwanzig and MCT dissection script across all 10 state-wavevector points (`GCM_T1e3`, `GCM_T5e4`, `GCM_T44e5`, `WCA_T100`, `KALJ_T140`, `KALJ_T080`, `NTW_T080_k511`, `NTW_T080_k793`, `NTW_T045_k511`, `NTW_T045_k793`).
   - `data/fragility_summary.json`: Complete raw $(T, \tau_s, \tau_{s,\mathrm{SE}}, \tau_0, \tau_s/\tau_0, F_{s,\mathrm{end}}, Q_6, Z_{12})$ state arrays and VFT/Arrhenius fits for all 3 models.
   - `data/dissection_summary.json` and all 10 `data/kernels_<state>.npz` archives: Complete saved time grids, partial intermediate scattering functions $F^{\alpha\beta}(k,t)$, static structure $g^{\alpha\beta}(r)$, $S^{\alpha\beta}(k)$, $c^{(2),\alpha\beta}(k)$, $c^{(2)\prime}(r)$, bare forces, exact/unprojected/kinetic/potential/cross/off-diagonal kernels, Volterra kernels $W^{\mathrm{N}}, W^{\mathrm{B}}$, and non-self-consistent MCT$^{(2)}$ and unbiased split-half MCT$^{(3)}$ kernels for both MD and BD.
2. **Upgraded `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no `numba`, no network, working-directory independent):**
   - Added **Suite 3**, which loads `data/fragility_summary.json`, `data/dissection_summary.json`, and all 10 `data/kernels_*.npz` relative to `os.path.dirname(os.path.abspath(__file__))`, independently refits all VFT (all-8 and below-onset-5) and Arrhenius fragility metrics from the raw $(T,\tau_s,\tau_0)$ arrays, and independently recomputes every entry of Tables 1–2—including exact $t=0$ sum rules, $\mathcal{R}_F$, $R_{\mathrm{stat}}$, $C_0^{\mathrm{BD}}$, short-time matrix Volterra/GLE inversions, recoil dips, Nyquist-resolved Newtonian resonances, unbiased $c^{(3)}$ shifts, and full Newtonian & Brownian GLE integrations for all $\tau_\alpha^{\mathrm{sim}}$, $\tau_\alpha^{\mathrm{mct3}}$, $\tau_\alpha^{\mathrm{mct2}}$, and relative errors.
   - Verified `python3 -W error verify.py` (including from `/tmp`) exits `0` in **~29–54 s**.
3. **Updated Fragility Table numbers (old vs. new):**
   - **1:2 NTW:** old $K_{\mathrm{VFT}}=0.005$ (below-onset) / $0.099$ (all-7), $E_{\mathrm{low}}/E_{\mathrm{high}}=1.45$ $\to$ new **$K_{\mathrm{VFT}}=0.067$ (below-onset 5) / $0.113$ (all-8)**, $T_0/T_{50}=0.212/0.292$, $E_{\mathrm{low}}/E_{\mathrm{high}}=1.77$ (bracketing Coslovich & Pastore's $K=0.09$).
   - **2:1 KALJ:** old $K_{\mathrm{VFT}}=0.359$, $E_{\mathrm{low}}/E_{\mathrm{high}}=1.57$ $\to$ new **$K_{\mathrm{VFT}}=0.201$ (below-onset 5) / $0.220$ (all-8)**, $T_0/T_{50}=0.410/0.424$, $E_{\mathrm{low}}/E_{\mathrm{high}}=2.62$.
   - **GCM ($\rho=1.0$, $Q_6$-screened):** old $K_{\mathrm{VFT}}=0.617$ (below-onset) / $0.522$ (all-7), $E_{\mathrm{low}}/E_{\mathrm{high}}=2.40$ $\to$ new **$K_{\mathrm{VFT}}=0.590$ (below-onset 5) / $0.538$ (all-8)**, $T_0/T_{50}=0.659/0.633$, $E_{\mathrm{low}}/E_{\mathrm{high}}=2.06$ (noting transparently that homogeneous crystallization caps the accessible $\rho=1.0$ $\tau_s/\tau_0$ window at $12.3$).

---

## Reviewer Request 2

> **2. Please redo or withdraw the Gaussian-core MD/BD comparison and the trends built on it: the tabulated BD value 49.87 (which you attribute to the BD time step) violates your own sum rule, which implies about 69.16, and with 69.16 the BD t=0 cancellation factor would rise from about 5 to more than 100; no BD relaxation-time error is given for this state (and only 'arrest' for KALJ at T=0.80); and verify.py, at other temperatures, does not show the cancellation or triplet-correlation effect being weakest in the Gaussian-core model.**

### Resolution
We completely redid the Gaussian-core MD/BD comparison (across three strictly non-crystallizing liquid temperatures $T=1.0\times 10^{-3}$, $5.0\times 10^{-4}=T_m$, and $4.4\times 10^{-4}=0.88\,T_m$, all verified $Q_6\le 0.109<0.25$) and the full 10-state dissection with four root-cause fixes:
1. **Converged small BD time steps in GCM ($\Delta t_{\mathrm{BD}}=0.015\text{--}0.02$ vs. old $0.15$) eliminating the sum-rule violation:**
   - Old GCM ($T=3.2\times 10^{-4}$): $\tilde{\mathcal{M}}^{\mathrm{N}}(0)=71.16$ ($69.28+1.98$) vs. $\tilde{\mathcal{M}}^{\mathrm{B}}(0)=49.87$ (**$28\%$ sum-rule violation**; implied $69.16$).
   - New converged GCM (strictly non-crystallizing, $0/20, 0/24, 0/24$ crystal runs):
     - $T=1.0\times 10^{-3}$: $\tilde{\mathcal{M}}^{\mathrm{N}}(0)=28.84$ ($26.88+1.96$) vs. $\tilde{\mathcal{M}}^{\mathrm{B}}(0)=26.42$ (**$1.45\%$** sum-rule error).
     - $T=5.0\times 10^{-4}$: $\tilde{\mathcal{M}}^{\mathrm{N}}(0)=48.99$ ($47.08+1.93$) vs. $\tilde{\mathcal{M}}^{\mathrm{B}}(0)=46.46$ (**$1.09\%$** sum-rule error).
     - $T=4.4\times 10^{-4}$: $\tilde{\mathcal{M}}^{\mathrm{N}}(0)=54.99$ ($52.99+1.96$) vs. $\tilde{\mathcal{M}}^{\mathrm{B}}(0)=51.61$ (**$2.50\%$** sum-rule error).
   - Across all 10 dissected state-wavevector points (GCM, WCA, KALJ, NTW), the exact sum rule $\tilde{\mathcal{M}}^{\mathrm{N}}(0)=2+\tilde{\mathcal{M}}^{\mathrm{B}}(0)$ now holds to **$0.04\%\text{--}2.50\%$**.
2. **Gibbs-free 3D $\mathbf{q}$-space evaluation of $\tilde{\mathcal{M}}_{\mathrm{off,or}}^{(2)}$ for ultrasoft GCM (in both `run_dissection.py` and live `verify.py` Suite 4):**
   - Previously, inverse-FT ringing in real-space $c^{(2)\prime}(r)$ for ultrasoft GCM inflated $R_{\mathrm{stat}}$ to $1.57\times$ (and $1.74\times$ in `verify.py`) and created an artificial cancellation spike once $\tilde{\mathcal{M}}^{\mathrm{B}}(0)$ was fixed.
   - Using exact 3D $\mathbf{q}$-space evaluation ($c^{(2)}(q)\propto e^{-q^2/4}$ vanishes cleanly above $q\approx 11.5$) in both `run_dissection.py` and `verify.py`, GCM now shows **exact RPA behavior** ($c^{(2)\prime}/(-\beta u')=0.987\text{--}0.998$, $\mathcal{R}_F=0.97\text{--}0.99\times$), **$R_{\mathrm{stat}}=1.02\text{--}1.06\times$** ($1.01\times$ live in `verify.py`), small same-sign errors ($e_{\mathrm{stat}}^{\mathrm{BD}}=+3\text{--}7\%$, $e_{\mathrm{diag}}^{\mathrm{BD}}=+13\text{--}14\%$), and **literally zero $t=0$ cancellation: $C_0^{\mathrm{BD}}=1.0\times$ across all three GCM temperatures** (and **$1.0\times$ live in `verify.py`** vs. KALJ $8.6\times$, WCA $10.0\times$, NTW $51.4\times$). Thus both `run_dissection.py` and live `verify.py` now unambiguously show cancellation being weakest (absent) in GCM and exploding to $49\text{--}69\times$ ($68\text{--}153\times$ MD) in strong NTW.
3. **Full finite BD AND MD relaxation-time errors at ALL 10 states (zero missing BD errors, zero `"arrest"` gaps):**
   - **GCM:** Previously gave only MD $+10.8\%$ at $T=3.2\times 10^{-4}$ and no BD $\tau_\alpha$ (`phi_end=0.41`). We withdrew that unscreened/unfinished state and report complete converged MD and BD $\tau_\alpha$ errors across all three liquid GCM states:
     - $T=1.0\times 10^{-3}$: MD $19.87\to 32.48$ ($+63.5\%$), BD $124.00\to 187.02$ ($+50.8\%$).
     - $T=5.0\times 10^{-4}$: MD $57.55\to 122.12$ ($+112.2\%$), BD $611.05\to 1073.32$ ($+75.7\%$).
     - $T=4.4\times 10^{-4}$: MD $77.66\to 168.71$ ($+117.3\%$), BD $952.29\to 1891.75$ ($+98.7\%$).
   - **Revised GCM interpretation:** We withdrew the previous overclaim that $\rho=1.0$ GCM has only $+10.8\%$ non-self-consistent MCT $\tau_\alpha$ error. The converged data reveal a deeper, honest result: even though GCM's *individual* static and dynamic-diagonalization errors are 10–100× smaller than in NTW with zero $t=0$ cancellation ($C_0^{\mathrm{BD}}=1.0\times$), its uncompensated $+17\text{--}20\%$ initial kernel excess still yields $+51\text{--}117\%$ non-self-consistent $\tau_\alpha$ overestimation at $\rho=1.0$—proving that comparable net MCT accuracy across fragilities arises from completely different internal cancellation architectures.
   - **KALJ $T=0.80$:** Previously gave `"arrest (caging)"` in BD due to single-origin noise floor and short BD horizon. Using unbiased split-half dynamical products $\frac{1}{2}(F^{(A)}F^{(B)}+F^{(B)}F^{(A)})$ and full BD relaxation ($t_{\max}=11.0$, $\phi_{\mathrm{end}}=0.028$), **both MD and BD yield clean finite non-self-consistent MCT relaxation times**: MD $15.13\to 26.68$ (MCT3) $\to 26.13$ (MCT2, **$+72.7\%$**); BD $1.872\to 3.822$ (MCT3) $\to 3.661$ (MCT2, **$+95.5\%$**).
   - **Updated WCA, KALJ, NTW $\tau_\alpha$ numbers** (using fine 2D-trapezoidal continuum MCT quadrature with unbiased split-half $F^{(A)}F^{(B)}$):
     - WCA $T=1.00$: BD $0.217\to 0.289$ ($+33.2\%$, matching `2307.03443`'s $\approx 0.2\to 0.3$ even more closely than old $+21.5\%$); MD $1.018\to 2.027$ ($+99.1\%$ vs. old $+52.7\%$, verified to $0.7\%$ against exact zero-th moment conservation $\tau_F=S\int\tilde{\mathcal{M}}\,dt$).
     - KALJ $T=1.40$: MD $1.240\to 2.413$ ($+94.6\%$); BD $0.170\to 0.279$ ($+64.2\%$).
     - NTW $T=0.80$ ($k=5.11$ / $7.93$): MD $+150.3\%$ / $+163.1\%$; BD $+24.0\%$ / $+62.0\%$.
     - NTW $T=0.45$ ($k=5.11$ / $7.93$): MD $+54.6\%$ / $+98.7\%$; BD $+34.1\%$ / $+99.1\%$ (confirming strong MD/BD convergence upon supercooling).
4. **Triplet correlation ($c^{(3)}$) hierarchy consistent across `run_dissection.py` and `verify.py`:**
   - Using exact discrete cubic-shell unbiased split-half $c^{(3)}$ evaluated with actual simulated $F(q,t)F(p,t)$, GCM consistently exhibits the weakest $c^{(3)}$ impact across all three temperatures ($|\Delta\tau_\alpha^{(c^{(3)})}|\le 3.5\%$ in both MD and BD; integrated shifts $-3.5\%$ to $+3.3\%$), followed by WCA ($-6.3\%/-5.4\%$) and KALJ ($-5.6\%/-5.8\%$ at $T=1.40$, $-2.1\%/-4.2\%$ at $T=0.80$), with strong 1:2 NTW exhibiting the largest glass-stabilizing $c^{(3)}$ effect concentrated at the FSDP ($-16.5\%/-19.9\%$ integrated, $-12.8\%/-15.1\%$ in $\tau_\alpha$ at $T=0.45$).

---

## Reviewer Request 3

> **3. Please correct the sign of the density-projection term in the Brownian fluctuating force (Sec. 1) and the Newtonian potential force (Sec. 2): for one species the last two terms of R^B should be -k^2 D rho_k + k^2 D rho_k/S(k), since the printed form is not orthogonal to rho_k when S(k) differs from 1.**

### Resolution
1. **Corrected the sign in both single-species and multi-species expressions in `SOLUTION.md` (Derivation Secs. 1 and 2):**
   - **Sec. 1 (Brownian fluctuating force $R_{\mathbf{k}}^{\mathrm{B},\alpha}$):**
     - Old (wrong sign): $i k D^\alpha\sum_{j\in\alpha}(\hat{\mathbf{k}}\cdot\beta\mathbf{F}_j)e^{i\mathbf{k}\cdot\mathbf{r}_j} - k^2 D^\alpha x_\alpha\sum_\gamma (S^{-1})^{\alpha\gamma}\rho_{\mathbf{k}}^\gamma + k^2 D^\alpha\rho_{\mathbf{k}}^\alpha$.
     - New (corrected): $i k D^\alpha\sum_{j\in\alpha}(\hat{\mathbf{k}}\cdot\beta\mathbf{F}_j)e^{i\mathbf{k}\cdot\mathbf{r}_j} - k^2 D^\alpha\rho_{\mathbf{k}}^\alpha + k^2 D^\alpha x_\alpha\sum_\gamma (S^{-1})^{\alpha\gamma}\rho_{\mathbf{k}}^\gamma = i k D^\alpha\sum_{j\in\alpha}(\hat{\mathbf{k}}\cdot\beta\mathbf{F}_j)e^{i\mathbf{k}\cdot\mathbf{r}_j} - k^2 D^\alpha\sum_\gamma[\delta^{\alpha\gamma}-x_\alpha(S^{-1})^{\alpha\gamma}]\rho_{\mathbf{k}}^\gamma$.
     - Explicit one-species form printed in Sec. 1: $R_{\mathbf{k}}^{\mathrm{B}} = i k D\sum_j(\hat{\mathbf{k}}\cdot\beta\mathbf{F}_j)e^{i\mathbf{k}\cdot\mathbf{r}_j} - k^2 D\rho_{\mathbf{k}} + k^2 D\rho_{\mathbf{k}}/S(k)$, with an explicit two-line Yvon integration-by-parts proof of $\langle(\rho_{\mathbf{k}}^\delta)^* R_{\mathbf{k}}^{\mathrm{B},\alpha}\rangle = 0$.
   - **Sec. 2 (Newtonian potential fluctuating force $R_{\mathbf{k}}^{\mathrm{pot},\alpha}$):**
     - Old (wrong sign): $\sum_{j\in\alpha}(\hat{\mathbf{k}}\cdot\mathbf{F}_j/m_\alpha)e^{i\mathbf{k}\cdot\mathbf{r}_j} - i k (v_{\mathrm{th}}^\alpha)^2\sum_\gamma[\delta^{\alpha\gamma}-x_\alpha(S^{-1})^{\alpha\gamma}]\rho_{\mathbf{k}}^\gamma$.
     - New (corrected): $\sum_{j\in\alpha}(\hat{\mathbf{k}}\cdot\mathbf{F}_j/m_\alpha)e^{i\mathbf{k}\cdot\mathbf{r}_j} + i k (v_{\mathrm{th}}^\alpha)^2\sum_\gamma[\delta^{\alpha\gamma}-x_\alpha(S^{-1})^{\alpha\gamma}]\rho_{\mathbf{k}}^\gamma$ (one-species: $\sum_j(\hat{\mathbf{k}}\cdot\mathbf{F}_j/m)e^{i\mathbf{k}\cdot\mathbf{r}_j} + i k v_{\mathrm{th}}^2\rho_{\mathbf{k}} - i k v_{\mathrm{th}}^2\rho_{\mathbf{k}}/S(k)$), preserving exact proportionality $R_{\mathbf{k}}^{\mathrm{pot},\alpha} = \frac{(v_{\mathrm{th}}^\alpha)^2}{i k D^\alpha} R_{\mathbf{k}}^{\mathrm{B},\alpha}$ via $\frac{-k^2 D^\alpha}{i k D^\alpha} = +i k$.
2. **Added explicit numerical orthogonality checks in both `run_dissection.py` and `verify.py` (Suites 1c, 3b, and 4a):**
   - Algebraic Yvon test (`verify.py` Suite 1c): corrected sign gives $|\langle\rho^* R^{\mathrm{B}}\rangle|\le 1.4\times 10^{-14}$ and $|\langle\rho^* R^{\mathrm{pot}}\rangle|\le 1.8\times 10^{-15}$ (exact proportionality error $\le 4.4\times 10^{-16}$) for both single-species ($S=2.8$) and binary unequal-mass mixtures, vs. $29.7\text{--}182.5$ / $4.6\text{--}18.7$ for the old wrong sign.
   - Simulation trajectories across all 10 dissection states (`Table 1`, `verify.py` Suite 3b) and all 4 live models (`verify.py` Suite 4a): corrected analytical projection yields normalized overlap $0.0007\text{--}0.0043$ (MD) and $0.0027\text{--}0.0261$ (BD), whereas the old wrong sign produces $0.290\text{--}0.665$ (100–950× violation).

---

## Additional Cleanups
- Removed unretrieved citations (`0907.2343`, `1206.3915`) from `## Sources` so every cited paper in `SOLUTION.md` is directly present and verified in the study workspace, cited `arXiv:1806.01369` inline in Sec. 1 (all 12/12 sources actively cited), and corrected `arXiv:2408.11579` metadata to cite the arXiv preprint accurately.
- Corrected a spurious $\rho$ factor in Theorem 3's $\mathbf{q}$-space formula (`-i/V` rather than `-i\rho/V`), fixed two equation references in `arXiv:2307.03443` (`Eq. (24)` $\to$ `Eq. (7)` for $R_{\mathbf{k}}^{\mathrm{B}}$; `Eq. (260)` $\to$ `Eqs. (14)` and `(40)` for the $c^{(3)}$ vertex), and refined two summary ranges (`fact_50` `0.75–1.13`, MD Volterra recovery error `0.015–0.081`).
- Removed `__pycache__` from the submission directory before finalizing and verified `python3 -W error verify.py` exits `0` cleanly from `/tmp`.
