# Revision Changelog — PC-4173 (Issue `#12886`)

This revision addresses all three reviewer requests from issue `#12886` (`pc-intake:revision-1`) in both `SOLUTION.md` and `verify.py`, plus verified bibliographic corrections in `## Sources`.

---

## Request 1: Consistent $\alpha_s$ Ratio in Heavy-Quark OPE Estimates (Section 3.4 & `verify.py`)

**Issue identified:** The previous `verify.py` (lines 3018–3021) computed `f2_mid = sqrt((r_as * r_ms) * r_os)` and `f3_mid = sqrt(((r_as**1.5) * r_ms) * r_os)`—including $r_{\alpha_s}$ only on the $\overline{\mathrm{MS}}$-mass factor and omitting it from the on-shell factor—and omitted $r_{\alpha_s}$ completely from the upper ends `r_os * 0.0090 * 1.3` and `r_os * 5.0e-4 * 1.3`.

**Resolution:**
- Applied $r_{\alpha_s} = \alpha_s^{(4)}(4.78)/\alpha_s^{(4)}(1.51) = 0.6162$ (evaluated along a single 4-loop 4F trajectory decoupled at $\mu_b = 4.78\text{ GeV}$) **consistently** across both $\overline{\mathrm{MS}}$-mass ($r_{\overline{\mathrm{MS}}} = (1.27/4.183)^2 = 0.09218$) and on-shell ($r_{\mathrm{OS}} = (1.51/4.78)^2 = 0.09979$) estimates and across both lower and upper ends of all ranges in `verify.py` (Suite 3, Section 6) and `SOLUTION.md` (Result, summary table, Claim, Which open part, Section 3.4, Verification, Comparison).
- Added explicit sensitivity checks in `verify.py` and Section 3.4 for both the subleading EOM/quark–gluon–gluon $\mathcal{Q}_2 \propto g_s^4 \propto \alpha_s^2$ channel ($8.01\times 10^{-6}$, upper end $2.46\times 10^{-5}$, $6.46\times$ perturbative at $m_b$) and evaluating $\alpha_s$ at pure $\overline{\mathrm{MS}}$ scales ($r_{\alpha_s}^{\overline{\mathrm{MS}}} = \alpha_s^{(4)}(4.183)/\alpha_s^{(4)}(1.27) = 0.5797 \implies 3.31\times 10^{-4}$ and $8.95\times 10^{-6}$).

| Quantity | Old Value (Inconsistent $r_{\alpha_s}$) | New Value (Consistent $r_{\alpha_s} = 0.6162$) |
| :--- | :---: | :---: |
| $\langle x\rangle_{B_+}^{\mathrm{OPE}}(m_b)$ central | $4.67\times 10^{-4}$ | **$3.66\times 10^{-4}$** ($\overline{\mathrm{MS}}$: $3.52\times 10^{-4}$, OS: $3.81\times 10^{-4}$) |
| $\langle x\rangle_{B_+}^{\mathrm{OPE}}(m_b)$ range | $[1.35\times 10^{-4},\, 1.17\times 10^{-3}]$ | **$[1.35\times 10^{-4},\, 7.19\times 10^{-4}]$** |
| $\langle x\rangle_{B_+}^{\mathrm{OPE}}(m_b)$ [Meson-Cloud row] | $\sim 5\times 10^{-4}$ | **$\sim (3.5\text{--}3.8)\times 10^{-4}$** |
| $\langle x\rangle_{B_-}^{\mathrm{OPE}}(m_b)$ [$N=2$, nonlocal] | $\sim (3\text{--}5)\times 10^{-5}$ | **$\sim (2\text{--}3.5)\times 10^{-5}$** |
| $\langle x^2\rangle_{B_-}^{\mathrm{OPE}}(m_b)$ central [$\mathcal{Q}_1 \propto \alpha_s^{3/2}$] | $1.47\times 10^{-5}$ | **$1.02\times 10^{-5}$** ($\overline{\mathrm{MS}}$: $9.81\times 10^{-6}$, OS: $1.06\times 10^{-5}$) |
| $\langle x^2\rangle_{B_-}^{\mathrm{OPE}}(m_b)$ upper end [$\mathcal{Q}_1 \propto \alpha_s^{3/2}$] | $6.49\times 10^{-5}$ | **$3.14\times 10^{-5}$** |
| Excess over N$^3$LO pert. at $m_b$ ($+1.240\times 10^{-6}$) | $>10\times$ ("an order of magnitude") | **$8.23\times$** ($\overline{\mathrm{MS}}$: $7.91\times$, OS: $8.57\times$; vs $|\text{pert}|$ at $M_Z$: $7.23\times$) |

---

## Request 2: Withdrawal of "Model-Independent" / "Globally Optimal" Claim on the 6-Basis Scan, Proof of Pointwise Unboundedness, and Certified Continuum Conic-Duality Bounds (Section 3.2 & `verify.py`)

**Issue identified:** Calling the 6-basis positive expansion (`0.636%` cor+$\mu$, `0.704%` quad+$\mu$) and its pointwise envelope (`x B_+^max(0.1) = 8.32e-3`) "model-independent" and "globally optimal" held only on the 6 chosen shapes; adding $x^8(1-x)^{72}$ raised $x B_+^{\max}(0.1)$ to $1.5\times 10^{-2}$, and adding $x^{12}(1-x)^4, x^{17}(1-x)^3, x^{23}(1-x)^2$ raised the momentum bound to $0.69\%$.

**Resolution:**
1. **Explicit withdrawal & reproduction of reviewer counterexamples:** Removed all "model-independent" and "globally optimal" claims for the 6-basis scan and its pointwise $x$-envelope. Relabeled the 6-basis result explicitly as a *basis-restricted 6-basis benchmark* and added both reviewer tests directly into `verify.py` (Suite 3, Section 4a):
   - Adding $x^8(1-x)^{72}$ raises $x B_+^{\max}(0.1, m_b)$ from `8.32e-3` to **`1.54e-2`**;
   - Adding $x^{12}(1-x)^4, x^{17}(1-x)^3, x^{23}(1-x)^2$ raises $\max\langle x\rangle_{B_+}$ from `0.636%` to **`0.686%`**.
2. **Proof of pointwise unboundedness (Section 3.2b & `verify.py` Section 4b):** Proved mathematically and verified numerically using $x^{0.1k}(1-x)^{0.9k}$ ($k = 10 \to 600$) that the pointwise value $x_0 B_+(x_0, \mu_b)$ diverges as $\sqrt{k} \to +\infty$ (`7.40e-3` $\to$ `1.81e-2` $\to$ `5.48e-2`) while $\langle x\rangle_{\max}^{(k)}$ converges to $0.171\%$, proving that **no finite basis-independent pointwise upper bound exists** over general $B_+ \ge 0$. Also proved causal kinematic invisibility for support strictly below $x < 2.64\times 10^{-4}$ ($\chi_{\min}^{\mathrm{HERA}} = 2.81\times 10^{-4}$, $x_{2,\min}^{\mathrm{LHCb}} = 2.64\times 10^{-4}$, $x_{\min}^{\mathrm{CMS}} = 1.50\times 10^{-3}$).
3. **True basis-independent continuum global bounds via exact semi-infinite conic Lagrange duality with interval certification (Section 3.2c & `verify.py` Section 4c):** Using the exact IBP cumulative DGLAP Green's function $F_{\mathrm{tail}}(z; Q,\mu_b) = z J_1(z) + \int_z^1 J_1(u)\,du$ and certifying the finite-dimensional conic dual $(L\mathbf{k}(x))^T \mathbf{y}^* \ge w(x)$ across **every real $x \in [0.051, 1]$** via exact summation-by-parts monotonicity (CMS/LHCb) plus exact contour second-derivative enclosures (HERA) over 4,203 contiguous subintervals (zero gap between grid points), established:
   - **Global supremum over ALL nonnegative Radon measures $\mathcal{M}_+([0.051, 1])$** (above all HERA $\chi_i \le 0.0504$, zero discrete overfitting, $\Delta\chi^2 \le 3.841$, $K_{\mathrm{IB}}=1.00$): **`0.834%` primal / `0.835%` continuum interval-certified dual upper bound** (true continuum duality gap `0.0018%`; $\Delta\chi^2 \le 2.706$: `0.647%`; Asimov: `1.890%`; $K_{\mathrm{IB}}=1.21$: `0.702%`; `quad+mu`: `0.946%`), achieved by a 2-spike measure at $x \approx 0.239$ ($0.339\%$) and $x = 1.000$ ($0.494\%$).
   - **Five interval-certified continuum bin-integrated momentum bounds** $\int_{x_a}^{x_b} x B_+(x, m_b)\,dx$ on $[0.051, 0.15]$ (`0.355%`), $[0.15, 0.30]$ (`0.789%`), $[0.30, 0.50]$ (`0.740%`), $[0.50, 0.75]$ (`0.618%`), and $[0.75, 1.00]$ (`0.811%`), replacing the ill-posed "model-independent pointwise envelope".
   - **Smooth $Q = M_Z$ (CMS + LHCb only) exact 2D continuum interval dual down to small $x$:** $\le 0.996\%$ on $[0.003, 1]$ (Asimov `1.947%`) and $\le 1.830\%$ on $[0.001, 1]$ (Asimov `2.977%`).
4. **Dense 247-shape unimodal Beta family scan (Section 3.2c & `verify.py` Section 4d):** Scanned $B_+(x) \propto x^a (1-x)^b$ ($a \in [-0.8, 30]$, $b \in [1, 72]$), obtaining worst single Beta `0.744%` ($\Delta\chi^2 = 3.841$, at $x^{30}(1-x)^1$) / `0.949%` ($\mathrm{CL}_s$, at $x^{23}(1-x)^{72}$) and dual-certified convex hull `0.784%` (Asimov `1.679%`), confirming the strict nesting $0.636\% < 0.686\% < 0.784\% < 0.835\% < 0.996\%$.

---

## Request 3: Narrow Perturbative-Order Claims for Items (2) and (3) (`SOLUTION.md` & `verify.py`)

**Issue identified:** The previous `## Which open part` stated that items (2) and (3) were "closed completely within the stated N$^3$LO $\overline{\mathrm{MS}}$ convention", even though the empirical bounds used an NLO FFNS baseline for HERA, a leading-order intrinsic signal for CMS, and an NLO baseline (plus LO intrinsic signal) for LHCb.

**Resolution:**
- Withdrew the claim that items (2) and (3) are closed completely at N$^3$LO across `## Result`, `## Claim`, `## Which open part`, Section 3.1, and `verify.py`.
- Clearly separated the perturbative orders everywhere:
  - **Item (2) (Pillar B):** N$^3$LO ($\mathcal{O}(\alpha_s^3)$) 4F$\to$5F perturbative matching coupled to 3-loop NNLO DGLAP evolution and NNLO 4F PDFs (explicitly noting that 4-loop splitting functions and N$^3$LO PDFs remain a future refinement).
  - **Item (3) & experimental half of Item (1) (Pillar C):** Explicitly presented as **mixed-order empirical bounds expressed at the chosen matching scale $\mu_b = 4.78\text{ GeV}$ (and $\bar{m}_b = 4.183\text{ GeV}$)**, specifying every component's exact order:
    - HERA $\sigma_{\mathrm{red}}^{b\bar{b}}$: **NLO ($\mathcal{O}(\alpha_s^2)$) FFNS** zero-IB baseline + **LO** massive quark-initiated IB DIS signal;
    - CMS 8 TeV $Z+b$-jet: published **NNLO+FONLL ($\mathcal{O}(\alpha_s^3)$)** zero-IB baseline + **LO** fiducial MC IB signal (`K_IB = 1.00`, plus `K_IB = 1.21` check);
    - LHCb 7 TeV $Z+b$-jet: published **MCFM NLO** zero-IB baseline + **LO** fiducial MC IB signal (`K_IB = 1.00`, plus `K_IB = 1.21` check);
    - HERA NC $xF_3^{\gamma Z}$: **NLO ($\mathcal{O}(\alpha_s)$)** DIS calculation.
  - Explicitly listed upgrading all hard cross sections and intrinsic-bottom signals uniformly to NNLO/N$^3$LO within a global PDF fit among the remaining open tasks in `## Which open part` and `## Claim`.

---

## Additional Verification & Citation Fixes
- Verified all arXiv citations against primary PDF/LaTeX sources and arXiv API:
  - Corrected Franz–Polyakov–Goeke (`hep-ph/0002240`) `.tex` line numbers masquerading as equation numbers (`Eqs. 1030–1066 & 1425`, `Eq. 1504`) to the compiled PDF equation numbers **Eqs. (48), (68), and (72)** in both `SOLUTION.md` and `verify.py`.
  - Corrected author/title mismatches in `## Sources`: `arXiv:2402.11344` (sole author **T. Boettcher**, PRD **109**, 092010 (2024)), `arXiv:2403.04619` (**Y. N. Lima, A. V. Giannini, V. P. Gonçalves**), `hep-ph/0404111` (**A. Vogt, S. Moch, J. A. M. Vermaseren**), `arXiv:2510.02175` and `arXiv:2512.13508` exact titles, separated `hep-ph/9805233` / `arXiv:1510.02491` / `arXiv:1510.00009`, and removed uncited Source 17 (`2211.01387`, `2403.15093`, `2607.21230`).
- Ran `python3 -B -W error /workspace/submission/PC-004173/verify.py` end-to-end: all assertions pass with exit code `0` and zero warnings (Python 3 + stdlib + `numpy` + `scipy` only, zero network).
