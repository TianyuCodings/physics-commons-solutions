# Changes Addressing Review on Issue #15174 (PC-008573 / PC-8573)

## Reviewer Request 1

> 1. Please redo the isotropy test of Theorem 3 (`verify.py` Section 3, where `R_mc` is built) with each pair's `v_r` and `v_sky` measurement errors included in the null, and revise the claim in `SOLUTION.md`. In a check with Gaussian errors and your data and orbit bank, `p` was about `0.013` for the 36 pairs and `0.13` without `#3` and `#59`, rather than `3e-5` and `0.0096`; the top-five probability needs the same treatment.

### How It Was Addressed

1. **Rebuilt the Theorem 3 null model in `verify.py` Section 3 (`isotropy_null_mc`)**:
   - Replaced the noiseless `R_mc` draw (`30,000` trials without measurement errors) with a `200,000`-trial Monte Carlo null that propagates every binary's individual measurement uncertainties $(\tilde{\sigma}_{r,i}, \tilde{\sigma}_{{\rm sky},i}) = (\sigma_{v_r,i}/v_{c,i}, \sigma_{v_{\rm sky},i}/v_{c,i})$ into every realization:
     - 1D Gaussian line-of-sight error: $v_{r,i,\rm sim} = \sqrt{\gamma_i}\,u_{r,i} + \epsilon_{r,i}$, $\epsilon_{r,i} \sim \mathcal{N}(0, \tilde{\sigma}_{r,i}^2)$.
     - 2D vector Gaussian sky-plane error (matching the Rice likelihood in Section 3): $v_{{\rm sky},i,\rm sim} = \sqrt{(\sqrt{\gamma_i}\,u_{{\rm sky},i} + \epsilon_{x,i})^2 + \epsilon_{y,i}^2}$, $\epsilon_{x,i}, \epsilon_{y,i} \stackrel{\rm i.i.d.}{\sim} \mathcal{N}(0, \tilde{\sigma}_{{\rm sky},i}^2)$.
   - Derived and asserted the closed-form error-asymmetry variance-ratio bias $\mathbb{E}[\sum \tilde{v}_{r,\rm obs}^2]/\mathbb{E}[\sum \tilde{v}_{\rm sky,obs}^2] = (\gamma\bar{u}_r^2 + \overline{\tilde{\sigma}_r^2})/(\gamma\bar{u}_{\rm sky}^2 + 2\overline{\tilde{\sigma}_{\rm sky}^2}) > \rho_0$ whenever $\sum \tilde{\sigma}_{r,i}^2 > 2\rho_0 \sum \tilde{\sigma}_{{\rm sky},i}^2$ (where $\rho_0 \equiv \mathbb{E}[u_r^2]/\mathbb{E}[u_{\rm sky}^2] = 0.500$ for thermal $\alpha_e=1$ and $0.495$ for $\alpha_e=1.2$ via $\sin\psi$ projection coupling), verified against MC to $<3\times 10^{-3}$ across all 6 samples.
   - Replaced the noiseless pairwise top-5 calculation (`P(|vr|/v3d > 0.831 | nu3d > 1)**5`) with the error-aware order-statistic Monte Carlo distribution on the full $N$-pair noisy sample: in each of the `200,000` trials, the $N$ noisy pairs are ranked by observed $\tilde{\nu}_{\rm 3D}$, and both $p_{\rm top5,min} = P(\min_{k\in\text{top }5} |v_{r,k}|/v_{{\rm 3D},k} \ge 0.8313)$ and $p_{\rm top5,mean} = P(\overline{|v_r|/v_{\rm 3D}}_{\rm top5} \ge 0.8871)$ are computed (along with the corresponding top-3 and top-5 probabilities for the 34-pair sample excluding `#3` and `#59`).
   - Added a full sensitivity suite for Chae 36 and Chae 34 testing: 1D scalar sky noise (`|u_sky + eps|`), individual Gaia `ev_sky` from `CHAE_ST36`, Hwang $\alpha_e(s)$ + BPL semi-major axis weights + $5\%$ mass error, thermal $\alpha_e = 1.0$, isotropic QUMOND ($\gamma = 1.44$), and Pflamm-Altenburg 2-body QUMOND McG08 (showing that higher $\gamma$ lowers fractional RV noise and lowers $\mathbb{E}[R_{\rm mc}]$).
   - Updated the excess RV RMS diagnostic to subtract known measurement variance $\sigma_{v_r}^2 - \sigma_{v_{\rm sky}}^2$ rather than reporting raw unsubtracted excess variance.

2. **Before / After Numbers (Theorem 3, `N_sim = 200,000` after vs. `30,000` noiseless before)**:

| Metric / Sample | Before (noiseless null) | After (error-aware null, baseline `bk12`, 2D sky, $\gamma=1$) | Sensitivity range (Newtonian variants: 1D sky / ST36 `ev_sky` / thermal / Hwang+BPL+5% $M$) | Sensitivity (isotropic QUMOND: $\gamma=1.44$ / 2-body McG08) |
| :--- | :---: | :---: | :---: | :---: |
| **Chae 36 ($N=36$, $R=1.249$)** — $p_R$ | `3.3e-5` *(200k noiseless: `0.00018`)* | **`0.01229 ± 0.00025`** ($\mathbb{E}[R]=0.681$) | `0.01214` – `0.01383` ($\mathbb{E}[R]=0.683\text{--}0.689$) | `0.00483` / `0.00844` ($\mathbb{E}[R]=0.628\text{ / }0.657$) |
| **Chae 34 excl. #3, #59 ($N=34$, $R=0.926$)** — $p_R$ | `0.00963` *(200k noiseless: `0.01069`)* | **`0.12203 ± 0.00073`** ($\mathbb{E}[R]=0.684$, **consistent with isotropy**) | `0.12395` – `0.13017` ($\mathbb{E}[R]=0.686\text{--}0.691$) | `0.07080` / `0.09892` ($\mathbb{E}[R]=0.631\text{ / }0.660$) |
| **Chae 36 Top-5 fastest** ($\min \lvert v_r\rvert/v_{\rm 3D} \ge 0.8313$) — $p_{\rm top5,min}$ | `1.34e-4` *(pairwise $0.1681^5$; 200k noiseless MC: `0.00018`)* | **`0.00271`** ($P(\ge 0.831 \mid \tilde{\nu}>1) = 0.2690$) | `0.00260` – `0.00292` | `0.00130` / `0.00194` |
| **Chae 36 Top-5 fastest** (mean $\ge 0.8871$) — $p_{\rm top5,mean}$ | *(not reported)* | **`0.00821`** | `0.00808` – `0.00915` | `0.00418` / `0.00629` |
| **Chae 34 excl. #3, #59 Top-5** ($\min \ge 0.5015$, mean $\ge 0.7612$) | *(not reported)* | **`0.11303`** (min) / **`0.11525`** (mean); Top-3 ($\ge 0.8313$): **`0.04344`** | Top-3: `0.04311` – `0.04749` | Top-3: `0.02645` / `0.03653` |
| **Chae Unique 27 ($N=27$, $R=1.248$, deduped)** — $p_R$ | `0.00120` *(N=28)* | **`0.03743 ± 0.00042`** ($\mathbb{E}[R]=0.728$) | — | — |
| **Core ALL Low-acc ($N=48$, $R=0.917$, deduped)** — $p_R$ | `0.00247` *(N=49)* | **`0.14756 ± 0.00079`** ($\mathbb{E}[R]=0.719$, **consistent with isotropy**) | — | — |
| **Pasquini Low-acc ($N=23$, $R=0.648$)** — $p_R$ | `0.16143` | **`0.51616 ± 0.00112`** ($\mathbb{E}[R]=0.721$) | — | — |
| **Core High-acc ($N=47$, $R=0.421$)** — $p_R$ | `0.74533` | **`0.85859 ± 0.00078`** ($\mathbb{E}[R]=0.564$) | — | — |
| **Excess RV RMS** (Chae 36 / Unique 27 / Chae 34) | `235` / `196` / `165 m/s` *(unsubtracted)* | **`211`** / **`165`** / **`127 m/s`** *(known $\sigma_{v_r,\rm rms} = 105/116/107\,\mathrm{m\,s^{-1}}$ subtracted)* | — | — |

3. **Revised all claims in `SOLUTION.md`** (Sections `Result`, `Which open part`, `Derivation §3`, `Verification`, and `Comparison with known results`):
   - Withdrew the overstated "$3.7\sigma$ 3D isotropy violation ($p = 3\times 10^{-5}$)" and the claim that anisotropy "persists without #3 & #59 ($p = 0.0096$)".
   - Restated Theorem 3 as an **Error-Aware 3D Velocity Isotropy Criterion & Audit**, reporting the error-aware numbers (`p_R = 0.0123`, top-5 `p_top5,min = 0.0027`, `p_top5,mean = 0.0082` on Chae 36, uncorrected for choosing $k=5$; and `p_R = 0.122`, top-5 `p = 0.113–0.115` on Chae 34) and clearly concluding that the moderate line-of-sight excess in Chae et al. (2026a) is concentrated in the two unbound flagship pairs `#3` and `#59`, while the remaining 34 pairs and the combined 48-pair deduplicated low-$a_N$ Core are statistically consistent with 3D isotropy.

## Additional Audit Fixes Caught During Revision

- **Cross-catalog deduplication fix (`Chae#38` == `Chan#9`)**: Exhaustive Gaia DR3 HEALPix and sky-coordinate cross-matching across all five catalogs proved that `Chae#38` (LCO, Gaia DR3 `3158926322836178816/3158878734598549376`, `TYC 752-1389-1/1649-1`, $s = 10{,}968\,\mathrm{AU}$) is the same binary as `Chan#9` (multi-epoch VLT/ESPRESSO, $s = 10{,}965\,\mathrm{AU}$). Retaining ESPRESSO `Chan#9` updates unique Chae pairs $28 \to 27$, Core $96 \to 95$ ($48$ low-$a_N$), and Full $140 \to 139$ ($55$ low-$a_N$).
- **Self-consistent Chanamé Table B.1 GR+CB propagation**: Propagated the revised `RV_gr` + `RV_con` shifts from Pasquini et al. (2026b, `2610.28220` Table B.1) alongside the 5 revised masses for Chanamé `#1, #2, #5, #6, #11`. Combined with removing `Chae#38`, low-$a_N$ Core shifts slightly from $\gamma = 1.15^{+0.18}_{-0.13}$ to $1.13^{+0.18}_{-0.12}$ (Full: $1.19 \to 1.18$), and global all-acceleration Bayes factors tighten to $|\ln\mathrm{BF}| \le 0.45$ (Core 95: $[-0.08, +0.39]$; Full 139: $[-0.20, +0.45]$).
- **Equation, table, and citation fixes (`SOLUTION.md` and `verify.py`)**:
  - Corrected `PSS25 Eq. (688)` (LaTeX source line 688) to **PSS25 Eqs. (8)–(13)** (Section 3.3).
  - Corrected `Saad & Ting (2026a) Table 2` to **Table 3** (`\label{tab:results}` in `2512.19652/main.tex`).
  - Corrected `Saad & Ting (2026b) Eq. 3` to **Eq. (12)** (`\label{eq:sma_prior}` in `2603.11015/main.tex`).
  - Embedded and directly verified the 3D angle-averaged `1 M_sun - 1 M_sun` curve from Pflamm-Altenburg (2025) `tb_angle_boost.pdf` at $9\,\mathrm{kAU}$ ($1.2598$ vs. PSS25 $1.2598$, $0.01\%$ difference), used closed-form deep-EFE integrals in Theorem 1 ($1.4402 / 1.0792$), normalized `PSS25_TABLE2[0]` in Cramér–Rao ($5.9\times$ per retained pair / $6.2\times$ per initial pair), and clarified that `2.05×` in Shepherd et al. Tables 7 & 9 is the $0.8 < \tilde{v} < 1.5$ triple survival ratio $S_{\rm trip}(\text{MOND})/S_{\rm trip}(\text{Newton})$.
  - Cited all 14 sources listed in `## Sources` (adding explicit text and table citations for Banik & Zhao 2022, Banik et al. 2024, Chae 2024, and Cookson et al. 2026) and replaced unescaped `|` inside Markdown table math with `\lvert ... \rvert`.
  - Quoted Chae et al. (2026a) v5's published $\Gamma = 0.042^{+0.027}_{-0.024}$ for $<10^{-9.1}\,\mathrm{m\,s^{-2}}$ without `#3` and `#59` alongside $\gamma = 10^{2\Gamma} = 1.21^{+0.16}_{-0.13}$, updated the prior-submission note to issue `#15174`, and removed loose uses of forbidden words.
