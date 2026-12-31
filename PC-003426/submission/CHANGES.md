# Changes in Revision 1 of PC-003426 (Issue #14929)

This revision directly addresses both reviewer requests from issue #14929 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py` accordingly, and adds full coordinate-frame invariance and cubic-anisotropic Stroh checks.

---

## Reviewer Request 1
> *1. Please redo the screw-dislocation shear coupling (Result section 4, Derivation section 2, verify.py Part 4) in the `<111>` dislocation frame: alpha44 and C44 are cube-axis constants, and contracting the full rotated tensors at the same strain and 1 GPa shear at r=2b gives an amplitude of about 3.2 meV rather than 7.53 meV.*

### How it was addressed
- **Root cause fixed in Derivation Sec. 2, Result Sec. 4, Verification Sec. 4, and `verify.py` Part 4:**
  - Constructed the exact right-handed orthonormal rotation matrix $\mathbf{Q}$ mapping the cubic crystal axes $\{[100],[010],[001]\}$ to the $\langle 111\rangle$ screw-dislocation frame $\hat{\mathbf{e}}_1 = \frac{1}{\sqrt{2}}[1\bar{1}0]$, $\hat{\mathbf{e}}_2 = \frac{1}{\sqrt{6}}[11\bar{2}]$, $\hat{\mathbf{e}}_3 = \frac{1}{\sqrt{3}}[111]$ ($\det\mathbf{Q} = +1$).
  - Transformed **both** full 4th-rank tensors $C_{ijkl}$ and $\alpha_{ijkl}$ via $T'_{pqrs} = Q_{pi}Q_{qj}Q_{rk}Q_{sl}T_{ijkl}$ and inverted $\mathbf{C}'$ to obtain the full trigonal compliance $\mathbf{S}'$, yielding $C'_{44} = C'_{55} = 81.6667\text{ GPa}$, $C'_{14} = -C'_{24} = C'_{56} = -10.1352\text{ GPa}$, $\alpha'_{44} = \alpha'_{55} = -3.7033\text{ eV}$, $\alpha'_{14} = -\alpha'_{24} = \alpha'_{56} = +3.8019\text{ eV}$, $S'_{44} = 0.012421\text{ GPa}^{-1}$, and $S'_{14} = +0.000709\text{ GPa}^{-1}$.
  - Derived and verified the exact rotationally invariant $\langle 111\rangle$ shear diaelastic coupling constant:
    $$\kappa_{\langle 111\rangle} \equiv \alpha'_{44}S'_{44} + 2\alpha'_{14}S'_{14} = \alpha'_{55}S'_{55} + \alpha'_{56}S'_{65} = \frac{2}{3}\frac{\alpha_{11}-\alpha_{12}}{C_{11}-C_{12}} + \frac{1}{3}\frac{\alpha_{44}}{C_{44}} = -0.040611\text{ eV/GPa}.$$
    This accounts for both the $\frac{2}{3}E_g + \frac{1}{3}T_{2g}$ projection of $\langle 111\rangle$-zone shear onto cubic irreps and the nonzero trigonal shear-normal cross-term $2\alpha'_{14}S'_{14}$ (which an incomplete diagonal-only $\alpha'_{44}/C'_{44} = -0.045347\text{ eV/GPa}$ omits by $+11.66\%$).
  - Added strict coordinate-frame invariance assertions in `verify.py` Parts 1 and 4 verifying that contracting in the $\langle 111\rangle$ frame, rotating back to the cubic crystal frame, rotating by an arbitrary $37^\circ$ angle about $[111]$, and reflecting $\hat{\mathbf{e}}_2 \to -\hat{\mathbf{e}}_2$ all agree to $4.337\times 10^{-18}\text{ eV}$ ($< 10^{-14}\text{ eV}$).
  - Added a full cubic-anisotropic Stroh sextic elasticity solver in `verify.py` Part 4 (independently verified for equilibrium $\nabla\cdot\boldsymbol{\sigma} = 0$, Burgers circuit integral, and zero net force) for both the $\frac{1}{2}[111]$ screw dislocation and the $\frac{1}{2}[111](\bar{1}10)$ edge dislocation.

### Old vs. New Numbers (Screw Dislocation at $r = 2b$, $\gamma_{\theta z} = 1/(4\pi) = 0.07958$)

| Quantity | Previous submission (cube-axis $\alpha_{44}/C_{44}$) | Revised submission (full rotated $\langle 111\rangle$ tensors) |
| :--- | :---: | :---: |
| Effective shear coupling constant | $-0.094583\text{ eV/GPa}$ | **$-0.040611\text{ eV/GPa}$** (DFT $C_{ij}$: $-0.038655\text{ eV/GPa}$) |
| Amplitude at $r=2b, \tau=1.0\text{ GPa}$ (Volterra shear) | $\pm 7.527\text{ meV}$ | **$\pm 3.232\text{ meV}$** (DFT $C_{ij}$: $\pm 3.076\text{ meV}$) |
| Amplitude at $r=2b, \tau=0.5\text{ GPa}$ (Volterra shear) | $\pm 3.763\text{ meV}$ | **$\pm 1.616\text{ meV}$** |
| Amplitude at $r=1.5b / 3.0b, \tau=1.0\text{ GPa}$ | $\pm 10.036 / \pm 5.018\text{ meV}$ | **$\pm 4.309 / \pm 2.154\text{ meV}$** |
| Full Stroh anisotropic $[111]$ screw ($r=2b, 1.0\text{ GPa}$) | *(not computed)* | **$\pm 3.119\text{ meV}$** on $(11\bar{2})$, **$\pm 2.900\text{ meV}$** on $(1\bar{1}0)$ |
| Full Stroh anisotropic $[111]$ screw ($r=2b, \sigma_h=3.0\text{ GPa}$) | $0\text{ meV}$ | **$\pm 0.342\text{ meV}$** (anisotropic 3-fold dilatation) |
| Full Stroh anisotropic $\frac{1}{2}[111](\bar{1}10)$ edge ($r=2b, \sigma_h=3\text{ GPa}$) | $+6.155\text{ meV}$ (iso $\nu=0.30$ only) | **$+5.984\text{ meV}$** ($+2.31\%$, $\eta_d^{\text{eff}}=1.069$; iso $\nu=0.30$: $+6.155\text{ meV}$) |

*(Diagnostic check: using diagonal-only $\alpha'_{44}/C'_{44}$ without the $2\alpha'_{14}S'_{14}$ trigonal term yields $\pm 3.609\text{ meV}$.)*

---

## Reviewer Request 2
> *2. Please either support the trap volume ratios used in Result section 5 with data for these Fe/steel traps, or present those results as hypothetical sensitivity cases without claiming a proven overestimate of damage. In particular, the -25.95% case in verify.py Part 5 gives the 35.2 kJ/mol dislocation trap eta=0.25, while another case there gives the same trap eta=1.0; this choice needs justification or correction.*

### How it was addressed
- **Direct literature audit (`/workspace/work/PC-003426/literature.md`):** Confirmed across all opened $\alpha$-Fe and steel sources (`2108.00856`, `2403.04741`, `2404.07736`, `2606.26782`, `1304.0602`, `2509.17364`, `2512.22934`, Kholtobina 2020, Azócar Guzmán 2020) that linear-elastic trap relaxation-volume ratios $\eta_{\text{gb}}$ and $\eta_d^{\text{core}}$ are **not yet tabulated** for the empirical AISI 4135 grain-boundary ($24.7\text{ kJ/mol}$) and dislocation ($35.2\text{ kJ/mol}$) traps of `arXiv:2108.00856` Table 1. Outside a dislocation core, linear elasticity (Derivation Sec. 2) proves $\eta_d^{\text{Cott}} = 1.00$ (with only a small diaelastic edge shift to $\eta_d^{\text{eff}} = 1.069$ at $r=2b, 3\text{ GPa}$).
- **Reframed Result Sec. 5, Claim, Which open part, Verification Sec. 5, and Comparison with known results explicitly as a hypothetical parametric sensitivity study:**
  - Removed all claims of a "proven $8.71\times$ overestimate of HEDE damage" or "order-of-magnitude embrittlement errors" for AISI 4135 steel.
  - Presented the open crack-tip sweep ($\eta_{\text{gb}} \in \{-0.25, 0.00, 0.25, 0.50, 0.75, 1.00, 1.25\}$) explicitly as hypothetical parametric sensitivity cases showing that standard constant-$E_b$ models ($\eta_{\text{gb}} \equiv 1$) can either overestimate (if $\eta_{\text{gb}} < 1$: $3.75\times$ smaller $G_c$ drop at $\eta_{\text{gb}}=0.50$, $8.71\times$ smaller at $\eta_{\text{gb}}=0.25$) or underestimate (if $\eta_{\text{gb}} > 1$: $1.45\times$ larger $G_c$ drop at $\eta_{\text{gb}}=1.25$) fracture-energy degradation depending on the unmeasured GB relaxation volume.
- **Resolved the `35.2 kJ/mol` dislocation trap $\eta_d$ inconsistency completely (`verify.py` Parts 5B–5C, Result Sec. 5, Verification Table 5B):**
  - **Primary closed-system sweep (Part 5B):** Holds the $35.2\text{ kJ/mol}$ dislocation trap **consistently fixed at its linear-elastic Cottrell baseline $\eta_d = 1.00$** across all $\eta_{\text{gb}} \in \{0.00, 0.25, 0.50, 0.75, 1.00, 1.25\}$. At $C_L(0) = 0.5\text{ wt ppm}$ ($G_c/G_c(0) = 0.9066$ unstressed), this yields $\Delta[G_c/G_c(0)] = +0.0809$ at hypothetical $\eta_{\text{gb}} = 0.25$ and $\Delta[G_c/G_c(0)] = -0.0529$ ($G_c/G_c(0) = 0.8537$) at hypothetical $\eta_{\text{gb}} = 1.25$—demonstrating closed-system GB enrichment even with a consistent $\eta_d = 1.00$ Cottrell dislocation.
  - **Systematic 2D parametric sensitivity grid (Part 5C):** Explicitly separates $\eta_d \in \{1.00, 0.50, 0.25\}$ as a second unmeasured sensitivity parameter (representing an open dislocation-core or competing open-volume deep-trap hypothesis, since `2108.00856` does not resolve the dislocation core volume). This transparently places the previously ad-hoc $\Delta[G_c/G_c(0)] = -0.2595$ case as the extreme $(\eta_d = 0.25, \eta_{\text{gb}} = 1.25)$ corner of the 2D sensitivity grid alongside $(\eta_d = 0.50, \eta_{\text{gb}} = 1.25)$ ($\Delta[G_c/G_c(0)] = -0.1791$) and $(\eta_d = 0.25, \eta_{\text{gb}} = 0.25)$ (both traps open, boosting mobile $C_L$ by $5.54\times$ and raising $G_c/G_c(0)$ to $0.9652$).
  - Clarified notation throughout from ambiguous `$\Delta G_c = -25.95\%$` to explicit $\Delta[G_c/G_c(0)] = -0.2595$ (change in normalized fracture energy $G_c/G_c(0)$).
  - Evaluated the linear-order crossover stress $\sigma_h^\times = [W_{B,1}(0)-W_{B,2}(0)]/[\bar{V}_H(\eta_2-\eta_1)]$ consistently across all three $\eta_d$ slices: $21.00\text{ GPa}$ ($\eta_d=1.00, \eta_{\text{gb}}=1.25$), $7.00\text{ GPa}$ ($\eta_d=0.50, \eta_{\text{gb}}=1.25$), and $5.25\text{ GPa}$ ($\eta_d=0.25, \eta_{\text{gb}}=1.25$).

---

## Additional Cleanups & Verification Improvements
- Capped BLAS/OpenMP threads (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`) before importing `numpy`/`scipy` in `verify.py` (runtime: $0.12\text{ s}$).
- Corrected author lists in `## Sources` (`arXiv:2305.10814`, `arXiv:1812.06874`, `arXiv:2509.22012`, `arXiv:2607.06122`, `arXiv:2509.17364`, `arXiv:2606.03298`) against the directly opened LaTeX/PDF headers, and added `arXiv:1304.0602` (Itakura et al. 2013) as an explicitly opened primary source for the $\alpha$-Fe screw-core DFT energies.
- Replaced the stale local-file search reference in `## Comparison with known results` with a clean statement citing issue #14929.
