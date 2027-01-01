# Changes Addressing Reviewer Requests on Issue #12798 (PC-3316)

This revision addresses all three numbered reviewer requests on issue `#12798`, narrows/withdraws every overstated claim plainly, corrects the RPA matrix ordering and coupling/double-counting errors, and updates `verify.py` so every revised statement and counterexample is verified end-to-end.

---

## Request 1: Withdraw/narrow the claim that multi-orbital RPA strictly amplifies any bare Ising bias

- **What was withdrawn/narrowed:**
  - **Old claim:** Because the $36 \times 36$ $j=5/2$ on-site vertex is $SO(3)$-isotropic in the dipole channel ($I_x = I_y = I_z$), *"multi-orbital RPA therefore strictly amplifies any bare Ising bias"* (stated via the scalar approximation).
  - **New claim:** Narrowed strictly to the **dipole-only (scalar) RPA approximation** (neglecting coupling between $k = 1$ dipoles and higher magnetic multipoles $k = 3, 5$). We explicitly withdraw the universal no-go statement for full multi-orbital matrix RPA and derive the exact Schur-complement identity showing how an anisotropic bare bubble mixes $k = 1$ with $k = 3$ (magnetic octupole) and $k = 5$ (magnetic triakontadipole) within the hexagonal irreps ($A_2'/A_{2g}$ for $z$: $\{T_0^{(1)}, T_0^{(3)}, T_0^{(5)}\}$; and the 4-dimensional-per-partner $E''/E_{1g}$ block for $x, y$: $\{T_{\pm 1}^{(1)}, T_{\pm 1}^{(3)}, T_{\pm 1}^{(5)}, T_{\mp 5}^{(5)}\}$, reducing to 3D when hexagonal $\Delta m = \pm 3$ harmonics vanish).
- **Direct reproduction of the reviewer's counterexample & exact analytic reversal mechanism (Check 1 in `verify.py`, Sec. 1.1–1.2 in `SOLUTION.md`):**
  - Exact spherical-tensor decomposition of the $36\times 36$ Slater–Condon vertex confirms exact $F^6 \to 0$ projection on $j=5/2$ ($\max|V^{(5/2)}(F^6)| = 5.20\times 10^{-18}$), diagonal multipole eigenvalues ($U = 1, J/U = 0.15$: $I_0 = -4.4760$, $I_1 = +1.2530$, $I_2 = +0.4921$, $I_3 = +0.8818$, $I_4 = +0.7000$, $I_5 = +1.1491$, off-diagonal $9.17\times 10^{-16}$; Kanamori off-diagonal $5.48\times 10^{-16}$), and exact linear $J/U$ slopes ($I_1/U = 1 + 1.6869\,J/U$, $I_3/U = 1 - 0.7879\,J/U$, $I_5/U = 1 + 0.9940\,J/U$). Projecting elementary $j=5/2$ transitions onto $k=1,3,5$ proves the exact rank-1 reversal window $\chi_{31}/\chi_{55} \in (I_{\rm eff}^{(z,55)}/I_{\rm eff}^{(x,31)}, 25/16 = 1.5625)$, widening from $1.0000$ ($J/U=0$) to $0.9748$ ($J/U=0.15$) and $0.9562$ ($J/U=0.30$) because $I_3$ drops while $I_5$ grows with $J/U$.
  - For the reviewer's diagonal $D_{3h}$ $j=5/2$ flat-band model ($\varepsilon_{|1/2|,|3/2|,|5/2|} = 1.256, -1.290, -0.991\ \text{eV}$, half-width $1\ \text{eV}$, $T = 0.02\ \text{eV}$) at $U = 1.8301\ \text{eV}$ ($\max\mathrm{eig}(\hat{\Gamma}^{(0)}\hat{\chi}^{(0)}) = 0.850$, paramagnetically stable):
    - **Exact continuum integral:** bare $\chi_{zz}/\chi_{xx} = 1.1565 \to$ scalar-dipole RPA $= 1.3131$ (amplified) vs. **full $36\times 36$ matrix RPA $= 0.5080$ (reversed to easy-plane!)**, driven by exact Schur-complement $k=3, 5$ feedback of $+69.6\%$ in $x/y$ ($0.1886 \to 0.3198$, max block eig $= 0.848$) vs. $+16.5\%$ in $z$ ($0.2181 \to 0.2542$, max block eig $= 0.642$).
    - **800-point uniform grid check:** bare $\chi_{zz}/\chi_{xx} = 1.1809 \to$ full matrix RPA $= 0.5413$, directly matching the reviewer's `1.18 -> 0.54`.
  - **Systematic 12-band $P6_3/mmc$ multipole-mixed RPA phase diagram (Check 4 & Check 4B):** Pushing beyond a single parameter point, we scan the full $72\times 72$ Hermitian RPA in the 12-band $P6_3/mmc$ model across (i) $J/U \in [0.00, 0.30] \times \alpha_S \in [0.10, 0.90]$ plus symmetry-allowed $\Delta m = \pm 3$ hopping ($t_{\Delta m = \pm 3} = 0.25i\ \text{eV}$, explicitly verifying $\langle T_{+1}^{(1)}|\chi^{(0)}|T_{-5}^{(5)}\rangle = +0.0368$ and exact 4D $E_{1g}$ Schur convergence $< 10^{-12}$ vs. 3D error $3.04\times 10^{-3}$), (ii) smooth 1D and 2D crystal-field shifts $\varepsilon_{|5/2|,|3/2|,|1/2|}$ from UPt$_3$'s multi-sheet $E_F$ regime to the depleted-$|1/2|$/filled-$|3/2|$ limit (identifying reversal inside the 12-band lattice model itself: bare $1.029 \to$ scalar $1.042 \to$ full RPA **$0.787$** at $\varepsilon=(-0.54,-1.43,+1.10)\ \text{eV}, T=0.05\ \text{eV}, \alpha_S=0.85$, deepening with $J/U$ from $0.825$ to $0.637$ at $T=0.02\ \text{eV}, \alpha_S=0.90$, plus its $n_f=2.07$ particle-hole conjugate $1.105 \to 0.906$, while proving reversal occupies only a razor-thin boundary where both $|3/2|$ and $|1/2|$ are completely gapped away from $E_F$), and (iii) converged temperature $T \in [0.005, 0.50]\ \text{eV}$ ($24\times 24\times 16$: UPt$_3$ strictly Ising and RPA-amplified everywhere, $1.056\text{--}1.236 \to 1.308\text{--}1.759$ at $\alpha_S=0.90$; reversed pocket melts back to Ising above $T \approx 0.15\ \text{eV}$).
- **Additional technical fix in RPA:** Corrected the matrix multiplication order in `verify.py` from the non-Hermitian $(\hat{1} - \hat{\Gamma}^{(0)}\hat{\chi}^{(0)})^{-1}\hat{\chi}^{(0)}$ to the exact Hermitian Bethe–Salpeter order $(\hat{1} - \hat{\chi}^{(0)}\hat{\Gamma}^{(0)})^{-1}\hat{\chi}^{(0)}$ (Hermitian error reduced from $O(10^{-1})$ to $\le 2.22\times 10^{-16}$). Old vs. new 12-band RPA at $\alpha_S = 0.50$: $\mathbf{Q}=(0,0,0)$ ratio $1.188 \to 1.185$; $\mathbf{Q}_{\rm AF1}=(0,0,1)$ ratio $1.811 \to 1.782$.

---

## Request 2: Correct itinerant–local coupling, fix double counting, and describe the coupled model as parameter-adjusted

- **Correction of $\lambda_{\rm cf}$ attribution and unit conversion (Check 2 & Check 5 in `verify.py`, Sec. 4.2 in `SOLUTION.md`):**
  - **Old error:** Attributed $\lambda_{\rm cf} = 60\ \text{mol/emu}$ to Zwicknagl et al. (`cond-mat/0107378`) as "$M \approx 0.19\ \text{eV}$".
  - **Fixed:** Verified directly from `cond-mat/0107378` that it does **not** report $\lambda_{\rm cf} = 60\ \text{mol/emu}$; its Eq. (3) computes the bare $5f^3$ Coulomb matrix element $M = \langle f^1;\frac{5}{2},\frac{3}{2}|\otimes\langle\Gamma_4|U_{\rm Coul}|\Gamma_3\rangle\otimes|f^1;\frac{5}{2},\frac{3}{2}\rangle = 0.19\ \text{eV}$ (reproduced from the $U_J$ values of `cond-mat/0211706`/`0303414` as $M_{\rm bare} = 0.1911\ \text{eV}$, or $0.1242\ \text{eV}$ Cowan-screened). With exact conversion $1/\mathcal{C} = 30933.2\ \frac{\text{mol/emu}}{\text{eV}/\mu_B^2}$:
    - $60\ \text{mol/emu} = \mathbf{1.940\ \text{meV}/\mu_B^2}$ ($I_{\rm ex} = 1.376\ \text{meV}$);
    - $0.19\ \text{eV}/\mu_B^2 = \mathbf{5877\ \text{mol/emu}}$, and normalized bare dipole exchange $I_{\rm ex} = 2M/9 = 42.46\ \text{meV}$ ($27.60\ \text{meV}$ screened) gives $\lambda_{\rm cf}^{\rm bare} = \mathbf{1851\ \text{mol/emu}}$ ($\mathbf{1203\ \text{mol/emu}}$ screened)—far above the global-in-$T$ per-channel static two-channel stability ceiling $\lambda_{\rm cf}^{\rm crit} = \mathbf{325\ \text{mol/emu}}$ (Scenario II) / $\mathbf{219\ \text{mol/emu}}$ (Scenario I).
  - Because bare on-site Hund's exchange drives local multiplet formation and dynamical mass renormalization rather than a static molecular field, we set **$\lambda_{\rm cf} = 0$ as the baseline** and report explicit sensitivity to a residual phenomenological $|\lambda_{\rm cf}| \le 60\ \text{mol/emu}$ ($\le 1.94\ \text{meV}/\mu_B^2$, shifting $\chi_{ab}(1\ \text{K})$ by $3.4\text{--}3.8\%$).
- **Elimination of $f$-electron double counting & analysis of strict orbital blocking (Check 2, Check 4, Check 5):**
  - **Old error:** The 12-band itinerant model held $n_{5/2}^{\rm band} = 2.496$ $5f$ electrons/U and added a full $5f^2$ local multiplet on top ($4.50$ $5f$ electrons/U).
  - **New orbital-blocking proof (Sec. 2.2):** Directly testing Zwicknagl et al.'s strict orbital partition ($|j_z|=\pm 3/2$ itinerant with $n_{\rm itin} = 0.65$; 6-state $\{|\pm 5/2\rangle, |\pm 1/2\rangle\}^2$ localized with $n_{\rm loc} = 2.0$, total $n_f = 2.65$) reveals that $|\Gamma_4\rangle$ has $n_{|3/2|} = 0.0055$ whereas $|\Gamma_5^{(1)}\rangle_{\rm opt}$ requires $n_{|3/2|} = 0.5834$ (and $|\Gamma_1\rangle, |\Gamma_6\rangle$ require $1.2619, 0.9826$). Strict static blocking of $|j_z| = \pm 3/2$ therefore lifts $J_z = \pm 2$ to $0.382\ \text{eV}$ (bare) / $0.249\ \text{eV}$ (Shick) and eliminates $|\pm 4\rangle, |\pm 1\rangle$, leaving **both** sectors strongly Ising ($\chi^{\rm itin}_{ab} \equiv 0$; $\chi^{\rm loc}_{ab}/\chi^{\rm loc}_c = 0.013\text{--}0.020$). The other two strict 4-localized/2-itinerant partitions also fail.
  - **Two double-counting-free coupled formulations implemented (Sec. 4.2):**
    1. **Formulation B (spectral-weight-conserving two-fluid 12-band model):** enforces $w_{\rm itin} = 1 - w_{\rm loc}$ ($w_{\rm itin} + w_{\rm loc} = 1$), yielding $n_f^{\rm eff} = (1 - w_{\rm loc})n_{5/2}^{\rm band} + 2 w_{\rm loc} = 2.223$ (Scenario II) and $2.208$ (Scenario I) $\le 2.50$/U.
    2. **Formulation A (orbital-partitioned 4-band $|j_z| = \pm 3/2$ itinerant RPA, $n_{\rm itin} = 0.65$, + unblocked 91-state $5f^2$, $n_{\rm loc} = 2.00$, $n_f = 2.65$):** explicitly reported alongside Formulation B.
- **Reframing as parameter-adjusted & full disclosure of residual discrepancies (old vs. new numbers, $\times 10^{-3}\ \text{emu/mol}$):**
  - Removed all claims of a "quantitative reconciliation" and explicitly described the coupled models as **parameter-adjusted** with hand-chosen $(B_{20}^W, B_{40}^W, B_{60}^W, B_{66}^W)$, $w_{\rm loc}$, and $J_1$.
  - **Scenario II** ($B^W = [-52, -2, 40, 310]\ \text{meV}$, $w_{\rm loc} = 0.55, J_1 = -7.2$, old double-counted $\lambda_{\rm cf} = 60 \to$ new $\lambda_{\rm cf} = 0$):
    - $\chi_{ab}(1, 19, 300\ \text{K})$: old `[8.90, 8.88, 3.51]` $\to$ new Form. B `[7.91, 7.89, 2.98]` / Form. A `[7.65, 7.63, 2.72]` (exp: `[8.2, 10.7, 2.8]`).
    - $\chi_c(1, 19, 300\ \text{K})$: old `[5.18, 5.18, 3.00]` $\to$ new Form. B `[4.41, 4.41, 2.43]` / Form. A `[4.25, 4.25, 2.27]` (exp: `[4.4, 4.3, 1.9]`).
    - Explicitly disclosed: Scenario II has **no static peak at $T^*$** and still exceeds the measured $300\ \text{K}$ $\chi_c = 1.9$ by $20\text{--}28\%$ (down from $58\%$).
  - **Scenario I** ($B^W = [-195, -58, 75, 430]\ \text{meV}$, old $w_{\rm loc} = 0.52, J_1 = -9.0, \lambda_{\rm cf} = 60 \to$ new $w_{\rm loc} = 0.58, J_1 = -8.0, \lambda_{\rm cf} = 0$):
    - $\chi_{ab}(1, 19, 300\ \text{K})$: old `[7.15, 8.65, 3.51]` $\to$ new Form. B `[7.03, 8.55, 3.28]` (actual dense-$T$ static peak at $T_{\rm peak} = 30.0\ \text{K}$, $\chi_{ab} = 8.96$, global-in-$T$ 3D margin $0.370$) / Form. A `[6.79, 8.31, 3.04]` (exp: `[8.2, 10.7, 2.8]`).
    - $\chi_c(1, 19, 300\ \text{K})$: old `[3.81, 3.53, 2.01]` $\to$ new Form. B `[3.48, 3.20, 1.65]` / Form. A `[3.34, 3.05, 1.51]` (exp: `[4.4, 4.3, 1.9]`).
    - Explicitly disclosed: Scenario I places the static peak at $30.0\ \text{K}$ ($20.0\text{--}39.0\ \text{K}$ across the 5 Slater/SOC sets), slightly underpredicts $\chi_c(300\ \text{K})$, and relies on a fine-tuned $\Gamma_4 \to \Gamma_1$ gap ($0.97\text{--}4.98\ \text{meV}$ across $\zeta_{5f} \in [0.22, 0.26]\ \text{eV}$).

---

## Request 3: Restate the single-ion $\Pi$ bound and reduced-moment conclusion as a cutoff- and truncation-dependent numerical observation

- **What was withdrawn/narrowed:**
  - **Old claim:** Presented $\Pi \ge 1.944 = 3.21\,\Pi_{\rm exp} > 3.0\,\Pi_{\rm exp}$ as a *"strict scale-invariant bound"* proving that AF exchange alone cannot reconcile UPt$_3$ without moment reduction ($w_{\rm loc} < 1$).
  - **New claim:** Explicitly withdrawn as an unconditional bound or proof. Restated strictly as a **cutoff- and truncation-dependent numerical observation** for the truncated $J = 4$ model.
- **Explicit cutoff and 91-state scale checks added (Check 3 in `verify.py`, Sec. 3.2 in `SOLUTION.md`):**
  - **Truncated $J=4$ plateau-cutoff sensitivity table ($\Pi_{\rm exp} = 0.6062$, $3\,\Pi_{\rm exp} = 1.8185$):**
    - $c_{\rm flat} \ge 0.90$: $\min \Pi = 2.2495$ ($3.71\times$);
    - $c_{\rm flat} \ge 0.85$: $\min \Pi = 1.9438$ ($3.21\times$);
    - $c_{\rm flat} \ge 0.80$: $\min \Pi = 1.8686$ ($3.08\times$);
    - **$c_{\rm flat} \ge 0.75$: $\min \Pi = 1.7771$ ($2.93\times$, below the $3.0\times$ HCP exchange ceiling!)** — reproducing the reviewer's `1.78` (`2.9x`);
    - $c_{\rm flat} \ge 0.60$: $\min \Pi = 1.0906$ ($1.80\times$);
    - Unconstrained ($c_{\rm flat} \ge 0$): $\min \Pi = 0.6077$ ($1.00\times$).
  - **Full 91-state non-scale-invariance along $\hat{b}_{\rm opt}(0.85) = (-0.5247, -0.3699, +0.2864, +0.7112)$ (evaluated with exact $T=0$ Van Vleck $\chi_\alpha(0)$ and continuous $T^*$ refinement):**
    - $\|\mathbf{B}\| = 0.001\ \text{eV}$: $\Pi = 1.9298$, $c_{\rm flat} = 0.850$ (smoothly converging to truncated-$J=4$ $1.9438$);
    - $\|\mathbf{B}\| = 0.005\ \text{eV}$: $\Pi = 1.9062$, $c_{\rm flat} = 0.843$ (already below $0.85$);
    - $\|\mathbf{B}\| = 0.020\ \text{eV}$: $\Pi = 1.8147$, $c_{\rm flat} = 0.812$;
    - $\|\mathbf{B}\| = 0.050\ \text{eV}$: $\Pi = 1.6109$, $c_{\rm flat} = 0.739$;
    - $\|\mathbf{B}\| = 0.100\ \text{eV}$: $\Pi = 1.0659$, $c_{\rm flat} = 0.559$;
    - $\|\mathbf{B}\| = 0.200\ \text{eV}$: $\Gamma_1$ crosses below $\Gamma_4$ ($c_{\rm bump} = 323.760$).
  - Directly matches the reviewer's `1.81, 1.61, 1.07` (ours: `1.8147, 1.6109, 1.0659`, eliminating the earlier finite-$T$/grid rounding discrepancy) and confirms that $c_{\rm flat} \ge 0.85$ is no longer met for $\|\mathbf{B}\| \ge 0.005\ \text{eV}$. Moment reduction $w_{\rm loc} \approx 0.55\text{--}0.58$ is now presented as an empirically motivated phenomenological choice (matching UPt$_3$'s measured $\mu_{\rm eff} \approx 2.6\text{--}2.9\,\mu_B$ vs. bare $3.70\,\mu_B$), not a proven necessity.

---

## Additional Citation & Hygiene Fixes

- Corrected the source attribution of the LDA UPt$_3$ $(5/2)^2$ integrals $U_J = (21.00, 18.28, 17.21)\ \text{eV}$ from `cond-mat/0107378` (which does not print them) to `cond-mat/0211706` (Sec. 3) and `cond-mat/0303414` (Sec. II), where they are explicitly published.
- Clarified that `1807.01609` (Sundermann et al.) publishes the Cowan screening factor $g_{ff} = 0.60$ rather than printing explicit `(6.54, 4.30, 3.16) eV` digits, labeling that sensitivity variation accordingly as `Cowan*0.60 ref (cf. 1807.01609)`.
- Audited every single reference in `## Sources` against citations in the body of `SOLUTION.md`: cited `2410.01060` (UPt$_3$ $2\text{--}300\ \text{K}$ linear susceptibility fits and Curie–Weiss anisotropy) and `cond-mat/0409410` (hexagonal $f^2$-singlet multi-orbital decompositions and quasiparticle spin-susceptibility suppression) where directly used, and cleanly removed the unused peripheral references (`cond-mat/0110408`, `cond-mat/9608046`, plus the previously removed `cond-mat/9602029`, `cond-mat/0407453`) so 100% of listed sources are both directly opened/verified and cited in the text.
