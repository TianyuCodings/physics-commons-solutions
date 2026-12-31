# Revision Summary for PC-001335 (Issue #14842)

This revision addresses every point raised by the reviewer on [Issue #14842](https://github.com/OpenRSI-Foundation/physics-commons/issues/14842#issuecomment-8216734486). Every analytical check, saved ensemble/witness coordinate file (`witnesses.npz`), and live pure-NumPy/SciPy Stage-2 optimization has been independently re-verified via `cd /tmp && python3 -W error /workspace/submission/PC-001335/verify.py`.

---

## Point 1: Correction of "strictly lower distortion" & explicit $(a, b, c)$ tolerance boxes relative to the $\chi_2 = 0.24$ baseline

> **Reviewer request 1:** *"Please correct the statement of 'strictly lower distortion' than the chi_2=0.24 baseline (Claim section and Comparison with known results (ii)): your Table 1 and N=2000 figures show a higher bond-length CV at pi^2/32 (0.1540 vs 0.1423; 0.1563 vs 0.1411). Please also state explicit tolerances (a, b, c) relative to a chi_2=0.24 ensemble, as the problem statement asks, and say which construction meets them."*

### What was changed
1. **Removed every false claim of "strictly lower distortion" for purely amorphous Stage-1 ($\chi_1 = 0.37$) ensembles** across `## Result`, `## Claim`, `## Which open part`, `## Derivation`, and `## Comparison with known results (ii)`:
   - **Old (incorrect):** Claimed in `## Claim` that $\chi_2 = \pi^2/32$ is reached *"with strictly lower distortion than the $\chi_2 = 0.24$ baseline of `arXiv:2607.13199` in both purely amorphous and multi-grain ensembles up to $N = 2400$"* and in `## Comparison with known results (ii)` that *"purely amorphous $N = 2000$: $(0.1563, 10.03^\circ, 0)$"* had *"lower distortion than the $\chi_2 = 0.24$ baseline"* despite higher bond-length CV $a$ ($0.1540$ vs $0.1423$ at $N=800$; $0.1563$ vs $0.1411$ at $N=2000$).
   - **New (exact & honest):** Clearly distinguishes the two disordered topology classes relative to the exact `arXiv:2607.13199` Stage-2 ($\Phi_2^{\text{src}} = \sum \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$) $\chi_2 = 0.24$ baseline $(a_0, b_0, c_0)$:
     - **Purely amorphous Stage-1 ($\chi_1 = 0.37$) topologies + ALM at $\chi_2 = \pi^2/32$** do **not** simultaneously beat $(a_0, b_0)$ on both $a$ and $b$ in large-$N$ ($N = 800, 1600, 2000$) ensembles; instead, they trace a convex $(a, b)$ trade-off curve at $c = 0$ with 100% non-overlap:
       - At $N = 800$ (6 seeds; baseline $a_0 = 0.1418 \pm 0.0050$, $b_0 = 11.05 \pm 0.30^\circ$, $c_0 = 0$):
         - `ALM-bal` ($w_{\text{cv}} = 4.5, w_{\text{ang}} = 2.0$): $a = 0.1450 \pm 0.0045$ ($1.023\,a_0$, $+2.3\%$), $b = 10.72 \pm 0.52^\circ$ ($0.970\,b_0$, $-3.0\%$), $c = 0$, $100\%$ non-overlapping.
         - `ALM-ang` ($w_{\text{cv}} = 2.5, w_{\text{ang}} = 2.0$): $a = 0.1551 \pm 0.0062$ ($1.094\,a_0$), $b = 10.15 \pm 0.57^\circ$ ($0.919\,b_0$), $c = 0$, $100\%$ non-overlapping.
         - `ALM-len` ($w_{\text{cv}} = 8.0, w_{\text{ang}} = 1.5$): $a = 0.1317 \pm 0.0029$ ($0.929\,a_0$), $b = 12.56 \pm 0.69^\circ$ ($1.137\,b_0$), $c = 0$, $100\%$ non-overlapping.
       - At $N = 2000$ (3 seeds; baseline $a_0 = 0.1408 \pm 0.0039$, $b_0 = 10.89 \pm 0.33^\circ$, $c_0 = 0$):
         - `ALM-bal`: $a = 0.1499 \pm 0.0042$ ($1.065\,a_0$, $+6.5\%$), $b = 11.43 \pm 0.04^\circ$ ($1.050\,b_0$, $+5.0\%$), $c = 0$, $100\%$ non-overlapping (saved witness `N2000_s201_alm_bal_cell`: $(0.1453, 11.42^\circ, 0)$ vs `N2000_s201_unreg_src_024`: $(0.1375, 10.66^\circ, 0)$).
         - `ALM-ang`: $a = 0.1571 \pm 0.0042$ ($1.116\,a_0$), $b = 11.02 \pm 0.07^\circ$ ($1.012\,b_0$), $c = 0$, $100\%$ non-overlapping (saved witness `N2000_s201_alm_ang_cell`: $(0.1527, 10.97^\circ, 0)$).
     - **Frozen-interior isotropic multi-grain disordered mosaics (`N2400_mg`, $G = 9$, $g_6(r) \to 0$, zero Bragg peaks) + ALM at $\chi_2 = \pi^2/32$** **do** simultaneously achieve strictly lower $a$ and strictly lower $b$ (with $c = 0$, $100\%$ non-overlapping) than the $\chi_2 = 0.24$ baseline:
       - `N2400_mg_lowA_cell`: $(0.0964, 8.46^\circ, 0) = (0.685\,a_0,\, 0.777\,b_0,\, 0)$ ($-31.5\%$ in $a$, $-22.3\%$ in $b$ relative to the $N=2000$ baseline).
       - `N2400_mg_lowB_cell`: $(0.1194, 6.93^\circ, 0) = (0.848\,a_0,\, 0.636\,b_0,\, 0)$ ($-15.2\%$ in $a$, $-36.4\%$ in $b$).
2. **Added an explicit $(a, b, c)$ tolerance table relative to the $\chi_2 = 0.24$ baseline** (both relative ratios $(a/a_0, b/b_0, c)$ and concrete numerical upper limits) in `## Result` and `## Derivation` (Table 3), stating explicitly which construction meets each tolerance box (strict sub-baseline, matched baseline, $+7\%$ symmetric margin, angle-strict, length-strict, and extreme low-$a$ amorphous boxes).

---

## Point 2: Rerun with exact Stage-2 objective of `arXiv:2607.13199` ($\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2} \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$)

> **Reviewer request 2:** *"Please rerun the 'Unreg (source)' baseline and pi^2/32 comparison with the Stage-2 objective of arXiv:2607.13199 (sum of chi_V(k)^2/k over k <= K_2), or state that you used a different one and limit the 'optimization artifact' diagnosis accordingly. The unregularized run in verify.py (Part 3) minimizes the plain sum of chi_V(k), and SOLUTION.md does not state the objective behind the tabulated rows."*

### What was changed
1. **Implemented and ran the exact Stage-2 objective of `arXiv:2607.13199`** (`2D_stealthy_networks.tex`, lines 337–339):
   $$\Phi_2^{\text{src}}(\mathbf{r}) = \sum_{0 < |\mathbf{k}| \le K_2} \frac{\tilde{\chi}_V(\mathbf{k})^2}{|\mathbf{k}|}$$
   both via its exact strictly-monotone log transform $\log(\Phi_2^{\text{src}} + 10^{-36})$ (preventing L-BFGS-B floating-point underflow as $\tilde{\chi}_V^2 \to 10^{-32}$) and via direct un-transformed $\Phi_2^{\text{src}}$ with sequential constant scalar rescaling (`Unreg[src_raw]`), verifying exact numerical equivalence ($\Delta a \le 0.0002$, $\Delta b \le 0.01^\circ$) across all 6 seeds at $N = 800$, at $N = 2000$ (`seed 201`), and live in `verify.py` Part 3 ($N = 200$).
2. **Ran a direct head-to-head comparison** of `Unreg[src]`, `Unreg[src_raw]`, and `Unreg[plain]` ($\sum_{0<|\mathbf{k}|\le K_2} \tilde{\chi}_V(\mathbf{k})$) on identical Stage-1 ($\chi_1 = 0.37$, exact $\Phi_1 = \sum_{0<|\mathbf{k}|\le K_1} S(\mathbf{k})/|\mathbf{k}|$) topologies at $N = 800$ (6 seeds) and $N = 2000$ (3 seeds):
   - **$N = 800$ (6 seeds) at $\chi_2 = 0.24$**: `Unreg[src]` $(0.1418 \pm 0.0050,\, 11.05 \pm 0.30^\circ,\, 0,\, 100\%\text{ ov})$; `Unreg[src_raw]` $(0.1417,\, 11.06^\circ,\, 0,\, 100\%)$; `Unreg[plain]` $(0.1421,\, 11.03^\circ,\, 0,\, 100\%)$.
   - **$N = 800$ (6 seeds) at $\chi_2 = \pi^2/32$**: `Unreg[src]` $(0.1567 \pm 0.0061,\, 12.72 \pm 0.50^\circ,\, 0,\, \min\ell_e = 0.447,\, \mathbf{33.3\%\text{ ov}})$; `Unreg[src_raw]` $(0.1566,\, 12.73^\circ,\, 0,\, 33.3\%)$; `Unreg[plain]` $(0.1569,\, 12.72^\circ,\, 0,\, 33.3\%)$.
   - **$N = 2000$ (3 seeds) at $\chi_2 = 0.24$**: `Unreg[src]` $(0.1408 \pm 0.0039,\, 10.89 \pm 0.33^\circ,\, 0,\, 100\%\text{ ov})$; `Unreg[plain]` $(0.1408,\, 10.90^\circ,\, 0,\, 100\%)$.
   - **$N = 2000$ (3 seeds) at $\chi_2 = \pi^2/32$**: `Unreg[src]` $(0.1574 \pm 0.0038,\, 12.64 \pm 0.29^\circ,\, 0,\, \min\ell_e = 0.416,\, \mathbf{0\%\text{ ov — fails 3/3}})$; `Unreg[plain]` $(0.1576,\, 12.65^\circ,\, 0,\, 0\%)$.
3. **Explicitly stated the exact mathematical objective function behind EVERY tabulated row** in `SOLUTION.md` (Tables 1, 2, 4, 5) and added exact FD gradient validation plus live `Phi_2^src` (`src` and `src_raw`) vs `Phi_2^plain` runs in `verify.py` Parts 1D and 3.
4. **Calibrated the "optimization artifact" diagnosis precisely:** Under the exact source objective $\Phi_2^{\text{src}} = \sum \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$ (and identically under $\Phi_2^{\text{plain}}$), unregularized Stage-2 descent from Stage-1 ($\chi_1 = 0.37$) topologies suffers local disk-overlap collapse ($\min\ell_e < 2r = 0.48$) in $66.7\%$ of $N = 800$ and $100\%$ of tested $N \in \{400, 1600, 2000\}$ realizations at $\chi_2 = \pi^2/32$, while inflating $(a, b)$ by $+11\text{--}12\%$ in $a$ and $+15\text{--}16\%$ in $b$. Adding geometric regularization (ALM) on the same amorphous topologies eliminates overlap failure ($100\%$ non-overlapping) and cuts the $(a, b)$ inflation roughly in half (to $+2\text{--}7\%$ at $N = 800\text{--}2000$); eliminating the remaining distortion below the $\chi_2 = 0.24$ baseline additionally requires changing the Stage-1 topology (e.g., to frozen-interior multi-grain mosaics), directly resolving both halves of Steinegger et al.'s open question (*optimization protocol* vs *Stage-1 topology constraints*).

---

## Point 3: Reframing Maxwell $1/8$, ceiling $\chi_2 \le 1/2$, and $\chi_2^*$ as heuristic / linearized analyses

> **Reviewer request 3:** *"Please present the Maxwell value 1/8, the ceiling chi_2 <= 1/2 and the chi_2* 'intrinsic barrier' (Theorems 1b and 3) as heuristic or linearized results, or supply proofs. Counting constraints does not exclude solutions, and a rank drop of the linearized perfect honeycomb does not bound disordered networks (your own constructions exceed chi_2*)."*

### What was changed
1. **Removed "Theorem 1b" and "Theorem 3" and every claim calling Maxwell $1/8$, $\chi_2 \le 1/2$, or $\chi_2^*$ proved upper bounds or an "intrinsic barrier" for disordered networks.**
2. **Reclassified all analytical statements by exact proof scope:**
   - **Proved results (kept as Theorem/Propositions, tightly scoped):**
     - **Theorem 1** (Exact Gauss-Bonnet topological angle floor): $b^2 \ge \frac{720}{7}\,\mathrm{deg}^2\, p_{\neq 6}$ (exact elementary proof).
     - **Proposition 1** (Exact disjoint two-phase indicator decomposition & Fourier transform under the 4 non-overlap conditions).
     - **Proposition 2** (Exact $b = 0$ fixed-angle honeycomb geometry & analytical centroid-tilt disorder exclusion): upgraded from the previous Monte Carlo check ($\ell_{\max}/\ell_{\min} \le 3$, which we discovered missed the symmetric corner hitting $16.10^\circ$ at $R = 3$) to a **closed-form 5-line algebraic proof** via horizontal slicing, $6 D_{\text{tot}} d - 6 N_{\text{tot}}(2u + d) = d (t - u)^2 (s_0 + 2 s_3) \ge 0$, proving the exact sharp threshold $\ell_{\max}/\ell_{\min} < 1 + \sqrt{3} \approx 2.73205$ for uniform $|\theta_{\text{tilt}}| < 15^\circ \implies \lim_{r\to\infty} g_6(r) = |\Psi_6|^2 > 0$.
     - **Proposition 3** (*Linearized* $C_{2v}$ Bloch-Jacobian rank drop around the **perfect honeycomb crystal** at $\chi_2^* = \frac{3\pi}{16\sqrt{3}} \approx 0.340087$): explicitly scoped to **infinitesimal perturbations of the perfect honeycomb lattice only**. Explicitly states that this linearized crystal-perturbation result does **not** bound finite-distortion disordered networks (which bypass the linearized $C_{2v}$ obstruction via nonlinear couplings and non-hexagonal rings, as demonstrated by our own disordered non-overlapping witnesses at $\chi_2 = 0.36, 0.40, 0.44, 0.4535 > \chi_2^*$), and serves instead as a linearized perturbative crossover scale explaining the steepening angular distortion observed above $\chi_2 \approx 0.34$.
   - **Heuristic degree-of-freedom estimates (explicitly labeled as heuristics, NOT theorems or upper bounds):**
     - **Heuristic Maxwell equal-bond-length DOF estimate ($\chi_{2,\text{Maxwell}} = 1/8 = 0.125$):** Explicitly notes that constraint counting ($2N - 2 - (E - 1) = \frac{1}{2}N - 1$ vs $4\chi_2 N$) is a heuristic DOF balance and does **not** prove non-existence of $a = 0$ solutions above $1/8$ (since constraints can become dependent on special manifolds, e.g. the honeycomb crystal has $a = 0$ up to $\chi_2^{\text{hc}} \approx 0.4535$).
     - **Heuristic total vertex-coordinate DOF estimate ($\chi_{2,\text{DoF}} = 1/2$):** Explicitly notes that balancing $4\chi_2 N$ real stealthiness constraints against $2N - 2$ vertex coordinates is a naive DOF estimate and does **not** prove an upper bound excluding nonlinear solutions.
