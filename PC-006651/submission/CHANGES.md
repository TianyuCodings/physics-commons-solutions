# Changes Addressing Review Requests on Issue #15010 (PC-006651)

This revision addresses every point raised in the review of Issue `#15010` for **PC-006651** (`PC-6651`), with full quantitative verification in `/workspace/submission/PC-006651/verify.py` (all 10 checks pass with `python3 -W error` in `17.22 s`) and updated derivations/results in `/workspace/submission/PC-006651/SOLUTION.md`.

---

## Request 1: Reconcile Cooling Dependence with `arXiv:2406.10452` Sec. 5 (Runs 8 & 9)

> *"1. Please reconcile the cooling dependence with arXiv:2406.10452 Sec. 5, which reports that Runs 8 and 9 (C_1e4 = 400 and 100) show no clear difference in relative flare changes, while your CHECK 5A gives optical excess at R_w = 2 of 3.08 at C_1e4 = 100 and 0.27 at C_1e4 = 400 (a factor of about 11). Either show that the model agrees with those runs or withdraw the cooling-dependence conclusions."*

### Root-Cause Diagnosis
Vector extraction of Zhang et al. (2020) (`arXiv:2008.09444`) Fig. 11 (`cool.pdf`, pure synchrotron $Y_{\rm ext}=0$) for the same major merger across $C_{10^4} = 100, 200, 400$ shows that baseline optical flux scales as $F_0 \propto C_{10^4}^{+1.29}$ ($0.151 \to 0.899$) while peak excess scales as $\Delta F \propto C_{10^4}^{+0.83}$ ($1.054 \to 3.335$), leaving relative optical excess $\mathcal{A}_{\rm opt}$ varying by only **`1.89x`** (`7.00 -> 3.71`) and optical FWHM changing by only **`+14%`** (`0.395 -> 0.451 tau_lc`). Similarly, `2406.10452` Table 1 & Fig. 9 show Run 8 ($C_{10^4}=400$, `15` binary mergers) and Run 9 ($C_{10^4}=100$, `11` binary mergers) embedded in $\sim 0.88\,\mathrm{dex}$ intrinsic scatter at $R_w \in [1,2]$.

The previous submission produced the unphysical **`11.51x`** optical excess jump (`3.078` at $C_{10^4}=100$ vs `0.267` at $C_{10^4}=400$) because of two model flaws:
1. **Artificial Phase-1 two-stage step shutoff (`t_form_frac = 0.55`):** Injecting $95\%$ of pre-merger electrons in the first $55\%$ of $t_{\rm cap}$ and dropping to a $5\%$ trickle for the remaining $0.81\,\tau_{\rm lc}$ created an artificial hard passive-cooling exponential cliff $\gamma_{\rm cliff} \propto C_{10^4}$ that swept directly across $\gamma_{\rm opt} \approx 9\times 10^3$ between $C=400$ and $C=100$, causing pre-merger $L_0$ to jump by `16.6x`.
2. **Underestimated cooling normalization (`kappa_B0 = 160 / C_1e4`):** This was $6.67\times$ weaker than the directly derived PIC cooling rate from `2008.09444` Sec. 2.1, placing the merger pulse in the slow-cooling regime (so $\Delta L$ changed by only `1.44x` while $L_0$ jumped `16.6x`).

### Fixes Implemented & Withdrawn Claims
1. **Direct PIC cooling normalization (`verify.py` line 35; `SOLUTION.md` Derivation §1):** Derived $\kappa_{B0}$ directly from `2008.09444` Sec. 2.1 ($\alpha_{\rm acc}=0.1\,\omega_{pe0}$, $C_{10^4}=\alpha_{\rm acc}\tau_{\rm cool,0}(10^4)$, $\tau_{\rm lc}=2L/c=16000\,t_0$, $\langle\sin^2\theta\rangle=2/3$) with no free normalization fudge factor: $\kappa_{B0} = 3200/(3 C_{10^4}) \approx 1066.67/C_{10^4}$.
2. **Smooth continuous Phase-1 pre-merger accretion (`verify.py` lines 413–456; `SOLUTION.md` Derivation §1 & §3):** Replaced the artificial step-shutoff with smooth continuous pre-merger accretion ($t_{\rm cap}=0.70\,\tau_{\rm lc}$, $p_{\rm pre}=2.0$, aged pre-merger cutoff $\gamma_{\max,\rm pre}=0.375\,\sigma_e$ vs active merger $p_{\rm merge}=1.7, \gamma_{\max,\rm merge}=\sigma_e$, anchored to `2406.10452` Sec. 5 & Fig. 4 and `2111.02578` Fig. 3), recovering the pre-merger cooled peak $\gamma_{\rm pk} \approx 438\text{–}1270$ (`2406.10452` Fig. 7: $\approx 1100$).
3. **Closed-form cooling-reconciliation law (`SOLUTION.md` Derivation §3):** Derived $\mathcal{A}_{\rm opt}(C_{10^4}, w_2) \propto [1 + \xi\,t_{\rm cool}(\gamma_{\rm opt})/t_{\rm pulse}(w_2)]^{-1}$, showing why $t_{\rm cool} \propto C_{10^4}$ cancels between $\Delta L$ and $L_0$ in fast cooling.
4. **Explicit withdrawal of unsupported cooling claims (`SOLUTION.md` Result §3):** Explicitly withdrew the earlier claims of an $\sim 11.5\times$ optical excess swing and $4\text{–}8\times$ optical duration compression on the capped plateau across $C_{10^4} \in [50, 800]$, retaining only the verified cooling-dependent effects (mild capped-plateau SSC steepening $q_{\rm SSC,1}: 2.01 \to 2.42$; Open-Layer Fast-Cooling Collapse in Check 5B; and $Y_{\rm ext}=10$ KN cooling feedback in Check 4).
5. **Direct Runs 8 vs 9 Monte Carlo reconciliation (Check 8):** Added dedicated 200-merger ensembles for Run 9 ($C_{10^4}=100$) and Run 8 ($C_{10^4}=400$) with 500-draw Mann–Whitney $U$ tests at `2406.10452` Table 1 sample sizes (`11` vs `15`).

### Old vs. New Numbers (Request 1)

| Metric | Previous Submission | Revised Submission | PIC Benchmark (`2008.09444` / `2406.10452`) |
| :--- | :---: | :---: | :---: |
| $\mathcal{A}_{\rm opt}(R_w=2)$ at $C_{10^4}=100$ vs $400$ ($w_2=0.06L, Y=1$) | `3.078` vs `0.267` (**`11.51x`**) | `1.576` vs `0.754` (**`2.09x`**) | No clear difference in `2406.10452` Sec. 5 |
| $\mathcal{A}_{\rm opt}(R_w=2)$ at $C_{10^4}=100$ vs $400$ ($w_2=0.20L, Y=1$) | Not tested | `0.520` vs `0.432` (**`1.20x`**) | — |
| $\mathcal{A}_{\rm opt}(R_w=2)$ at $C_{10^4}=100$ vs $400$ ($w_2=0.20L, Y=0$, `cool.pdf` setup) | Not tested | `0.541` vs `0.407` (**`1.33x`**) | **`1.89x`** (`cool.pdf`: `7.00 -> 3.71`) |
| $\Delta t_{\rm opt}$ shift $C=100 \to 400$ ($w_2=0.20L, Y=0$) | `0.247 -> 0.672` (`+172%` at $w_2=0.06$) | `0.194 -> 0.248` (`+28%`) | **`+14%`** (`cool.pdf`: `0.395 -> 0.451`) |
| $\Delta\alpha_{\rm opt}(R_w=2)$ at $C=100, 200, 400$ ($w_2=0.06L, Y=1$) | `+0.209, +0.599, +0.214` (sharp artificial peak) | **`+0.293, +0.336, +0.313`** (nearly flat) | Weakly varying across Runs 1, 8, 9 |
| MC Ensemble Run 9 vs Run 8 mean bin-by-bin median ratio (`5` bins) | Not computed (`11.51x` at $R_w=2$) | **`2.11x`** (`[2.50, 1.72, 1.88, 2.20, 2.25]`) | Overlaps within `~0.88 dex` scatter |
| MC Ensemble Run 9 vs Run 8 $R_w \in [1,2]$ median $\Delta\alpha_{\rm opt}$ | Not computed | **`+0.34` vs `+0.34`** (identical) | No clear difference |
| Mann–Whitney $p > 0.05$ rate at `11 vs 15` mergers (500 draws) | Not computed | **`62.8%`** ($\mathcal{A}_{\rm opt}$), **`96.2%`** ($\Delta\alpha_{\rm opt}$) | Consistent with non-detection |

---

## Request 2: Correct Summary Findings 1 & 2 with Explicit SSC Excess Decomposition & Duration Ablation

> *"2. Please correct Summary findings 1 and 2: your own CHECK 3 gives a self-to-cross SSC peak ratio of 0.19 already at R_w = 1.5 (0.05 at 9.5), so there is no crossover and contact-self SSC does not explain the large comparable-width SSC excess. Identify with a decomposition or ablation what actually produces that excess and the shorter SSC duration."*

### Root-Cause Diagnosis
The previous `verify.py` only decomposed contact-only self-SSC ($c \times c$) against contact–ambient cross-SSC, omitting the **post-merger outflow halo $s$** where newly accelerated electrons spend most of their radiative lifetime ($t_{\rm res,c} \ll t_{\rm pulse}$). As a result, `cc/cr1 = 0.19 -> 0.05` contradicted the prose in Summary Findings 1 and 2, which erroneously attributed the entire comparable-width SSC boost and shorter SSC duration to $c \times c$ dominance and a $c \times c$-to-cross crossover.

### Fixes Implemented
1. **Complete 16-channel `(e_zone x ph_zone)` SSC decomposition (`verify.py` Check 3B; `SOLUTION.md` Result §1 & Derivation §4):** Computed all 16 zone-pair light curves $L_{k \leftarrow a}(t)$ ($k, a \in \{1, 2, c, s\}$) cleanly partitioned into baseline $(1+2)\times(1+2)$, linear fresh-ambient cross-SSC $(c+s)\leftrightarrow(1+2)$ (split into $c\leftrightarrow\mathrm{amb}$ and $s\leftrightarrow\mathrm{amb}$), and quadratic total fresh-on-fresh self-SSC $(c+s)\times(c+s)$ (split into $c\times c$, $s\times s$, and $c\times s + s\times c$).
2. **Corrected Summary Finding 1 (two mechanisms for the large SSC excess):**
   - Contact-only $c \times c$ is **never** dominant by itself (`22.0%` at $1\,\mathrm{GeV}$ and `41.5%` at $10\,\mathrm{GeV}$ at $R_w=1.5$).
   - **Mechanism A (high-$\gamma$ spectral contrast in pure linear fresh-ambient cross-SSC):** Pure linear cross-SSC $(c+s)\leftrightarrow(1+2)$ **alone** already produces $\mathcal{A}_{\rm cr} = 8.45$ at $1\,\mathrm{GeV}$ ($5.0\times$ optical `1.71`) and $\mathcal{A}_{\rm cr} = 20.25$ at $10\,\mathrm{GeV}$ ($11.9\times$ optical) at $R_w = 1.5$, because GeV SSC requires higher-$\gamma$ electrons ($\gamma \sim 2\text{–}3\times 10^4$) and harder UV seed photons that are more depleted in pre-merger islands than $2\,\mathrm{eV}$ optical.
   - **Mechanism B (quadratic total fresh-on-fresh self-SSC $(c+s)\times(c+s)$):** Including halo-self $s\times s$ and contact–halo cross terms $c\times s + s\times c$ raises total fresh-self to **`60.1%`** of peak excess at $1\,\mathrm{GeV}$ ($\mathcal{A}_{\rm fs} = 12.72$) and **`82.3%`** at $10\,\mathrm{GeV}$ ($\mathcal{A}_{\rm fs} = 92.33$) at $R_w = 1.5$, and produces a **genuine crossover** from fresh-self dominance to fresh-ambient cross-SSC dominance near $R_w \approx 2.4$ at $1\,\mathrm{GeV}$ (`fs/cr = 1.51 -> 0.96 -> 0.42 -> 0.24`) and near $R_w \approx 8$ at $10\,\mathrm{GeV}$ (`fs/cr = 4.56 -> 3.01 -> 1.43 -> 0.84`).
3. **Corrected Summary Finding 2 (quantitative duration ablation, Check 3B):** Isolated FWHM durations for optical $2\,\mathrm{eV}$ (`0.085`), linear $25\,\mathrm{eV}$ EUV synchrotron (`0.058`), pure linear cross-SSC (`0.063` at $1\,\mathrm{GeV}$; `0.058` at $10\,\mathrm{GeV}$), full SSC (`0.057`; `0.047`), total fresh-self (`0.052`; `0.045`), and contact-only $c\times c$ (`0.043`; `0.042`). This proves that **linear high-$\gamma$ radiative cooling alone accounts for `78.8%` of the duration shortening at $1\,\mathrm{GeV}$ and `71.0%` at $10\,\mathrm{GeV}$**, while quadratic fresh-self + contact-sheet sharpening supplies the remaining **`21.2%` and `29.0%`**.

### Old vs. New Numbers (Request 2, at $R_w = 1.5, w_2 = 0.06L, C_{10^4}=200, Y_{\rm ext}=1$)

| Quantity | Previous Submission | Revised Submission (Check 3B) |
| :--- | :--- | :--- |
| Claimed dominant SSC excess mechanism | Contact-only $c \times c$ (contradicted by `cc/cr1 = 0.19`) | **Dual:** linear high-$\gamma$ cross-SSC contrast (`A_cr = 8.45` at $1\,\mathrm{GeV}$, `20.25` at $10\,\mathrm{GeV}$) + total fresh-self $(c+s)\times(c+s)$ (`A_fs = 12.72` [`60.1%`] at $1\,\mathrm{GeV}$, `92.33` [`82.3%`] at $10\,\mathrm{GeV}$) |
| Contact-only $c\times c$ share of peak excess | `~16%` (`cc/cr1 = 0.19`, misdescribed as dominant) | **`22.0%`** ($1\,\mathrm{GeV}$), **`41.5%`** ($10\,\mathrm{GeV}$) — explicitly stated subdominant alone |
| Self-to-cross peak ratio across $R_w = 1.5, 2.5, 5.5, 9.5$ | `cc/cr1 = 0.19, 0.15, 0.08, 0.05` (no crossover) | Total `fs/cr` = **`1.51, 0.96, 0.42, 0.24`** ($1\,\mathrm{GeV}$, crossover $R_w \approx 2.4$); **`4.56, 3.01, 1.43, 0.84`** ($10\,\mathrm{GeV}$, crossover $R_w \approx 8$) |
| Attribution of shorter SSC FWHM (`dt_S < dt_opt`) | Qualitative claim: quadratic $c\times c$ + contact confinement | Exact ablation: **`78.8%`** ($1\,\mathrm{GeV}$) / **`71.0%`** ($10\,\mathrm{GeV}$) from **linear high-$\gamma$ radiative cooling** (`dt_cr = 0.063/0.058` matching EUV `dt_25eV = 0.058` vs `dt_opt = 0.085`); **`21.2%` / `29.0%`** from quadratic fresh-self + contact-sheet sharpening (`dt_S = 0.057/0.047`) |

---

## Request 3: Fix Duration Calibration vs `arXiv:2406.10452` Fig. 10 and State Imposed vs Derived $R_w$-Dependence

> *"3. Please fix the duration calibration: verify.py uses t_merge = w2/(4*0.10) = 2.5 w2, which does not match the slope 2.00 you quote, and the paper's duration figure (Fig. 10 in the arXiv HTML) is plotted against the secondary-sheet length with a 0.1c fit, not against w2. State that the lack of R_w dependence of duration at fixed w2 is imposed by this prescription, or derive it."*

### Root-Cause Diagnosis
1. **Figure numbering mismatch:** The previous submission labeled `paper_fig8.pdf` as "Fig. 8" and `paper_fig9.pdf` as "Fig. 9"; in the compiled arXiv HTML/PDF of `2406.10452`, they are **Fig. 9** and **Fig. 10**.
2. **Slope & pulse-duration mismatch:** Direct vector extraction of `2406.10452` Fig. 10 (`paper_fig9.pdf`) gives the exact red dashed line $\Delta t_{\rm dur}/\tau_{\rm lc} = 2.000\,(x/L) - 0.050$ plotted against the characteristic secondary-sheet length $x$ (caption) / $\Delta w = w_{\rm post} - w_1$ (Sec. 5 text), OLS all 97 points $= 1.847$, OLS resolved mergers ($x > 0.05 L$) $= 2.428$. Meanwhile, the previous `verify.py` used `t_merge = w2/(4*0.10) = 2.50 w2` **and** multiplied it by an uncalibrated `t_pulse = 1.8 * t_merge = 4.50 w2`, matching neither the `2.00` slope nor the secondary-sheet abscissa $\ell_c$, and silently imposing $R_w$-invariance at fixed $w_2$.

### Fixes Implemented
1. **Corrected compiled figure numbering throughout `SOLUTION.md` and `verify.py`** (Fig. 9 for binary-merger statistics; Fig. 10 for merger duration).
2. **Removed the ad-hoc `1.8` pulse multiplier (`t_pulse = t_merge`) and calibrated baseline `dur_mode = "sheet20"` directly to Fig. 10 (`verify.py` lines 462–473; `SOLUTION.md` Result §2 & Derivation §5):**
   $$t_{\rm pulse} = t_{\rm merge} = 2.00\,\frac{\ell_c(R_w)}{L}\,\frac{0.10}{\beta_{\rm rec}}\,\tau_{\rm lc}, \qquad \ell_c(R_w) = w_2\sqrt{\frac{R_w}{1+R_w}},$$
   directly matching Fig. 10's plotted slope `2.00` against the Hertzian secondary-sheet length $\ell_c(R_w)$ and deriving a mild `+10%` optical (`0.085 -> 0.094`) and `+25%` SSC1 (`0.057 -> 0.071`) duration growth across $R_w = 1.5 \to 9.5$ at fixed $w_2 = 0.06 L$.
3. **Explicit dynamical-prescription ablation (`verify.py` Check 3C; `SOLUTION.md` Result §2, Claim §3, Derivation §5):** Compared all three physically motivated prescriptions (`sheet20`, `flux25`, and `area`) at fixed $w_2 = 0.06L$ and at the Fig. 3 Run 1 idx 45 benchmark ($w_2 = 0.25 L, R_w = 2.0$; PIC total duration `0.60 tau_lc`, optical FWHM `0.37 tau_lc`), explicitly stating that `flux25` (`t_merge = 2.50 w2`) **imposes** $R_w$-independence (`1.00x`) at fixed $w_2$ (while matching Fig. 10's resolved-merger slope `2.428` and Fig. 3 idx 45 `t_m = 0.625, dt_opt = 0.366`), whereas `sheet20` yields `1.10x` and `area` yields `0.85x`, and confirming that the cross-band hierarchy $\Delta t_{\rm SSC} < \Delta t_{\rm opt} \le \Delta t_{\rm EC}$ persists under all three.

### Old vs. New Numbers (Request 3)

| Prescription / Metric | Previous Submission | Revised Submission (Check 3C) |
| :--- | :--- | :--- |
| Compiled figure citation | Mislabeled "Fig. 8" & "Fig. 9" | Corrected to **Fig. 9** & **Fig. 10** (`2406.10452` HTML/PDF) |
| Baseline $t_{\rm pulse}$ formula (2D) | `1.8 * w2 / (4*0.10) = 4.50 * w2` (mismatched `2.00` quote & imposed flat $R_w$) | `sheet20`: **`2.00 * l_c(Rw)`** $= 2.00\,w_2\sqrt{R_w/(1+R_w)}$ (matches Fig. 10 red-line slope `2.00` against $\ell_c$) |
| $w_2=0.06L$ duration across $R_w = 1.5 \to 9.5$ (`sheet20`) | — | $t_{\rm merge} = 0.093 \to 0.114$, $\Delta t_{\rm opt} = 0.085 \to 0.094$ (**`1.10x`**), $\Delta t_{\rm SSC,1} = 0.057 \to 0.071$ (**`1.25x`**) |
| $w_2=0.06L$ duration across $R_w = 1.5 \to 9.5$ (`flux25`, `2.50 w2`) | `0.384 -> 0.382` (with `1.8x` multiplier; unstated imposition) | $t_{\rm merge} = 0.150 \to 0.150$, $\Delta t_{\rm opt} = 0.109 \to 0.109$ (**`1.00x`**, explicitly stated as **imposed**); idx 45: `t_m=0.625, dt_o=0.366` (vs Fig. 3 `0.60 / 0.37`) |
| $w_2=0.06L$ duration across $R_w = 1.5 \to 9.5$ (`area`, $\propto w_2/g_{\rm chord}$) | Not tested | $t_{\rm merge} = 0.243 \to 0.198$, $\Delta t_{\rm opt} = 0.154 \to 0.132$ (**`0.85x`**), $\Delta t_{\rm SSC,1} = 0.131 \to 0.117$ (**`0.89x`**) |

---

## Additional Technical Improvements

- **Grid/timestep convergence tightened (Check 1):** Added adaptive Phase-1 substepping resolving $0.15\,t_{\rm cool}(\gamma_{\max,\rm pre})$, reducing $10\,\mathrm{GeV}$ SSC convergence error from `7.55%` to **`2.50%`** and $1\,\mathrm{GeV}$ SSC from `2.40%` to **`0.13%`**.
- **Eliminated spurious off-axis $\Delta\alpha_{\rm EC,10}$ kink (Check 6B):** Removing the artificial Phase-1 shutoff cliff eliminated the previous non-monotonic dip at $\theta_{\rm obs} > 1/\Gamma_j$ (`+0.30 -> +0.82 -> +0.26`); both $\mathcal{A}_{\rm EC,10}$ (`0.47 -> 5.13`, `10.9x`) and $\Delta\alpha_{\rm EC,10}$ (`+0.30 -> +0.76`) now increase smoothly off-axis as $\nu_{\rm EC,brk} \propto \delta_j^2$ shifts downward.
- **Prevented light-crossing truncation in `3D_aligned face_y` (Check 6A):** Extended simulation window `t_end` to $\ge t_{\rm pulse} + 1.5\,\Delta t_{\rm lt,c}$ so the $\Delta t_{\rm lt} = 1.000\,\tau_{\rm lc}$ boxcar smearing is resolved completely (`dt_opt = dt_SSC1 = dt_EC10 = 0.986 tau_lc`).
- **Expanded Monte Carlo suite (Check 8):** Expanded from $4 \times 200 = 800$ to **$5 \times 200 = 1000$ mergers** (`Run 1`, `Run 9`, `Run 8`, `3D_kink`, `3D_oblique`), verifying statistical overlap between Runs 8 and 9 directly.
