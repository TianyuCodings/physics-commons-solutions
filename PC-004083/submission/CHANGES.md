# Revision Summary for PC-004083 (Issue #12880)

This revision addresses all three reviewer requests on issue `#12880`, rebuilds the offline summary bundle [`cortical_summary.npz`](./cortical_summary.npz) end-to-end from all 21 SHA-256-verified public recordings using the newly included [`build_cortical_summary.py`](./build_cortical_summary.py), and updates [`SOLUTION.md`](./SOLUTION.md) and [`verify.py`](./verify.py) so every analytical formula, empirical quantity, and citation is strictly verified.

**Suggested Revised Issue Title** (removing the withdrawn measured-MI $N^{1/\alpha_2}$ claim):
> `[PC-004083] Population-size scaling of sensory information in cortex: finite-N Gaussian-channel phases, finite-K bounds, shared variability, and fine spike timing`

---

## Response to Reviewer Request 1
> *Withdraw the claim, including in the title, that the measured mutual information grows as $N^{1/\alpha_2}$: for $K = 1{,}779\text{–}2{,}800$ images $I(S; R_N) \le \log_2 K$ ($10.8\text{–}11.5$ bits), yet `natimg2800` values are $53\text{–}107$ bits at $N = 800$ and every point of the raw fit ($N = 160\text{–}800$) exceeds $\log_2 K$; present those numbers as Gaussian-channel model quantities, base any claim about the image set on estimates/bounds respecting $\log_2 K$ (noting a growth rate fitted to decoder lower bounds describes those bounds only), and include the scripts that produce `cortical_summary.npz` from the recordings.*

### Changes Made
1. **Withdrawn overclaim:** Completely withdrew (from the suggested title, `## Result`, `## Which open part`, `## Verification`, and `## Comparison with known results`) any claim that *measured* mutual information $I(S; R_N)$ on `natimg2800` grows as $N^{1/\alpha_2}$ or exceeds $\log_2 K$.
2. **Strict separation of continuous Gaussian-channel model capacity vs. finite-$K$ MI bounds:**
   - The debiased Bartlett/Wishart and Richardson–Radau quantities (`Table A` in `SOLUTION.md`, `Section 1B` in `verify.py`) are now explicitly labeled **continuous-stimulus Gaussian-channel model capacities** $I_{\mathrm{Gauss}}(N)$ (second-order spectral functionals of $(\Sigma_{S,N}, \Sigma_{\eta,N})$), explicitly noting that every point of the raw fit $N \in [160, 800]$ (`12.64–106.45` bits) already exceeds $\log_2 K \in \{10.797, 11.451\}$ bits and cannot be the mutual information of the finite $K$-image ensemble.
   - Replaced the old 50,000-mode Pospisil–Pillow comparison in `verify.py` with a strictly **$N$-mode folded random-submatrix pool model** ($M = 10{,}000$, preserving exact trace $N\cdot\mathrm{SNR}$ across $k = 1, \dots, N$ only).
3. **New finite-$K$-respecting MI estimates and bounds (`Table B` in `SOLUTION.md`, `Section 1B` in `verify.py`, all asserted to obey $0 \le I \le \log_2 K$):**
   - **Matched finite-$K$ Gaussian-mixture mutual information** $I_{\mathrm{GM}}^{(K)}(N) \le \min(\log_2 K, I_{\mathrm{Gauss}}(N))$ and its **1-shot noisy-template counterpart** $I_{\mathrm{GM,1shot}}^{(K)}(N) \le I_{\mathrm{GM}}^{(K)}(N)$: tracks $I_{\mathrm{Gauss}}(N)$ for $N = 20\text{–}80$ ($1.45\text{–}9.73$ bits) and saturates smoothly at $\log_2 K$ by $N = 320\text{–}640$, while $I_{\mathrm{GM,1shot}}^{(K)}(N)$ reaches $10.61\text{–}11.43$ bits at $N = 800$.
   - **Strictly non-leaky out-of-sample $K$-way identification variational MI lower bounds** $I_{\mathrm{id,whiten}}(N)$ and $I_{\mathrm{id,iso}}(N)$ (both `raw` and `log1p`, fitting noise covariance strictly on 75% of the training fold and tuning shrinkage/temperature strictly on the held-out 25% validation split before outer test evaluation), plus **distribution-free Fano's inequality lower bounds** from held-out top-1 accuracy.
   - Explicitly stated that any fitted log-log slope on $I_{\mathrm{id,whiten}}(N)$ ($0.756\text{–}0.839$ raw, $0.925\text{–}1.001$ `log1p` over $N = 40\text{–}1{,}280$) describes **the growth rate of that 1-shot decoder lower bound only**, not necessarily the true $I(S; R_N)$.
4. **Complete reproducible preprocessing script shipped (`build_cortical_summary.py`):**
   - Added [`build_cortical_summary.py`](./build_cortical_summary.py) (stdlib + NumPy + SciPy only) with exact public Figshare `6845348` and Zenodo `4710066` URLs (`--download` optional), SHA-256 verification of all 21 raw `.mat`/`.zip` files (21/21 hashes verified bit-for-bit against the original recordings), deterministic seeds, and exact preprocessing/estimator code for all 4 datasets (20 sessions).
   - Executed end-to-end (`python3 -W error build_cortical_summary.py`) to build the updated 192.9 KB [`cortical_summary.npz`](./cortical_summary.npz) (388 arrays).

### Exact Old vs. New `natimg2800` Numbers

| Quantity (`MP031 / MP032 / MP033 / MP034`) | Previous Submission | Revised Submission (built by `build_cortical_summary.py`) |
|---|---|---|
| Framing of $N = 800$ Bartlett/Radau values | Claimed as measured pre-ceiling MI | Strictly labeled **Gaussian-channel model capacity** $I_{\mathrm{Gauss}}(N)$ (exceeds $\log_2 K$ for $N \ge 160$) |
| Model $I_{\mathrm{Gauss,int}}(800)$ (raw, bits) | `61.34 / 53.19 / 106.53 / 81.67` | `60.27 / 50.98 / 106.45 / 81.94` |
| Model `int/CI` ratio at $N = 800$ (1r / 2r) | `0.907–0.949` / `0.910–0.960` | `0.907–0.950` / `0.912–0.966` |
| Wishart linear SNR trace ratio `Tr_int/Tr_ci` (raw) | `0.855 / 0.861 / 0.877 / 0.885` | `0.859 / 0.868 / 0.888 / 0.888` |
| Matched finite-$K$ $I_{\mathrm{GM}}^{(K)}(N=160 \to 800)$ (bits) | *(not computed)* | `10.65→11.45 / 10.04→11.45 / 10.76→10.80 / 11.22→11.45` (strictly $\le \log_2 K$) |
| $K$-way decoder LB raw $I_{\mathrm{id,wh}}(N_{\max})$ (top-1) | `6.084 / 4.116 / 9.609 / 7.838` (`29.3–83.2%`) | `6.140 / 4.423 / 9.567 / 8.096` (`30.9–83.6%`) |
| $K$-way decoder LB `log1p` $I_{\mathrm{id,wh}}(N_{\max})$ (top-1) | *(not computed)* | `6.675 / 4.695 / 9.938 / 8.078` (`31.6–88.0%`) |
| Distribution-free Fano LB at $N_{\max}$ (`raw` / `log1p`, bits) | *(not computed)* | `4.232 / 2.646 / 8.381 / 6.316` (`raw`); `4.642 / 2.720 / 8.968 / 6.129` (`log1p`) |
| Whitening gain over isotropic (`raw` / `log1p`) | `+0.799..+2.301` bits (`+9.1%..+126.8%`) | `+0.808..+2.560` bits (`+9.2%..+137.4%`) raw; `+0.874..+3.523` (`+9.6%..+300.8%`) `log1p` |

---

## Response to Reviewer Request 2
> *Withdraw the claim that shared variability refutes exponential saturation on `natimg32`, because $5$ bits minus a decoder lower bound on $I$ is only an upper bound on $H(S|R_N)$, so its slow decay may come from the decoder; for comparison, Theorem 2 with the stored minimum distance for `MP033` at $N = 2{,}000$ ($69.05$) gives $H(S|R_N) \le 0.008$ bits in the Gaussian model, while decoder residuals at $N = 2{,}560$ are $0.04\text{–}0.22$ bits.*

### Changes Made
1. **Withdrawn overclaim:** Completely withdrew every claim that shared variability "refutes" or "shatters" exponential saturation of true $H(S|R_N)$ on `natimg32`, and removed the corresponding assertion from `verify.py` (previously asserting `r2_pl > r2_ex + 0.20` as a refutation of exponential decay).
2. **Explicit inequality direction and quantitative Gaussian-vs-decoder comparison:**
   - Clearly stated throughout `SOLUTION.md` and `verify.py` that $H_{\mathrm{dec}}(N) := 5 - \hat{I}_{\mathrm{dec}}(N) \ge H(S|R_N)$ is an **upper bound** on conditional entropy only, so its slow decay reflects the finite-trial linear decoder (including finite-trial covariance estimation error at $N \gtrsim T$ and/or non-Gaussian/gain structure) and cannot rule out exponential saturation of Bayes-optimal $H(S|R_N)$.
   - Added Theorem 2 homoscedastic Gaussian-model bounds (`H_thm2_min`, tight pairwise `H_thm2_pair`, and lower bound `H_thm2_lb`) evaluated directly on Wishart-unbiased pairwise distances across all 4 `natimg32` sessions in `build_cortical_summary.py`, `cortical_summary.npz`, `verify.py` (`Section 2B`), and `SOLUTION.md` (`Table D`).
   - Added an explicit verification check in `verify.py` (`[Request 2 check, MP033]`) comparing the Theorem 2 Gaussian upper bound at $N = 2{,}000$ directly against the ridge-LDA decoder residuals at $N = 2{,}560$.
   - Retained the strictly supported `natimg32` findings: Theorem 2's analytical bounds and multiplicative-gain $\Omega(N^{-\nu/2})$ lower bound, Li et al. (`arXiv:2610.22206`) CI replication, Wishart-unbiased $\overline{\Delta^2}$ TILC suppression (`34%–70%`), signal-on-noise eigenvector alignment (`80.5%–91.7%` in top 10%), and intact-vs-shuffled decoder gaps.

### Exact Old vs. New `natimg32` Numbers

| Quantity | Previous Submission | Revised Submission |
|---|---|---|
| Claim on exponential saturation | Claimed real shared variability "refutes/shatters exponential saturation" | **Withdrawn**: explicitly shown that $5 - \hat{I}_{\mathrm{dec}}$ is an upper bound on $H(S \mid R_N)$ only |
| `MP033` Wishart $\overline{\Delta^2}_{\mathrm{int}}(2000)$ / `int/shf` | `223.92` / `0.408` | `224.01` / `0.403` |
| `MP033` Wishart $\Delta_{\min}^2(2000)$ intact (shf) | `69.05` (`150.48`) | `74.18` (`148.58`) |
| `MP033` Thm 2 Gaussian $H_{\mathrm{Gauss}}(2000)$ worst-pair UB (tight pair UB / LB) | `0.0080` bits *(not reported in text)* | **`0.0062` bits** subset-avg (`0.0042` at mean $\Delta_{\min}^2$; tight pair `0.00003` bits, LB `1.60e-6` bits) |
| `MP033` ridge-LDA $H_{\mathrm{dec}}(2560)$ across 4 modes (`binary_2sd`, `zscore`, `log1p`, `log1p_l2`) | `0.1357 / 0.2157 / 0.0752 / 0.0415` bits | `0.1605 / 0.1993 / 0.0684 / 0.0486` bits (**$7.8\times\text{–}32.0\times$ larger** than Gaussian UB at $N=2{,}000$) |
| `MP033` ridge-LDA $H_{\mathrm{dec}}(11523)$ across 4 modes | `0.0554 / 0.0929 / 0.0363 / 0.0169` bits | `0.0638 / 0.1238 / 0.0234 / 0.0149` bits |
| All 4 mice `MP019 / MP031 / MP032 / MP033` Thm 2 Gaussian tight-pair UB (worst-pair UB) at $N=2{,}000$ | *(not reported)* | `0.0004 (0.1236) / 0.0059 (0.5250) / 0.0118 (1.2797) / 0.00003 (0.0062)` bits |

---

## Response to Reviewer Request 3
> *Correct Theorem 1 for $\beta_\eta < 1$: $I_{\mathrm{co}}(N)$ is a sum over at most $N$ modes, but the Phase IIIb and critical-line formulas (and quadrature in `verify.py`) integrate over unlimited modes; summing up to $N$ with $\alpha_2 = 1.2$ gives exponent $\approx 0.40$ rather than $0.667$ at $\beta_\eta = 0.6$ and slope $dI/d\ln N \approx 1.44$ bits rather than $7.21$ at $\beta_\eta = 0.2$; restrict these statements to $\beta_\eta > 1$ or restate them for $N$ modes.*

### Changes Made
1. **Complete finite-$N$ ($k = 1, \dots, N$) restatement and proof of Theorem 1 across all $\beta_\eta > 0$:**
   - Explicitly partitioned the phase diagram at $\beta_\eta = 1$ (where $k_\eta(N) = (N c_\eta/\sigma_0^2)^{1/\beta_\eta}$ crosses the population rank cap $N$):
     - **Extensive-trace regime ($\beta_\eta > 1$, $k_\eta(N) = o(N)$):** Proved that $1 - (\alpha_2-1)/\beta_\eta > 2 - \alpha_2 \iff \beta_\eta > 1$, so the Euler–Beta Phase IIIb formula and $\frac{c_2}{2\ln 2\,c_\eta(\alpha_2-1)}\ln N$ critical-line formula (which requires $\alpha_2 > 2$ so that $\beta_\eta = \alpha_2 - 1 > 1$) hold strictly for $\beta_\eta > 1$. Added the exact finite-rank truncation correction $-\frac{c_2}{2\ln 2\,\sigma_0^2(\alpha_2-1)}N^{2-\alpha_2}$ in CI, Phase I, and Phase II.
     - **Marginal boundary ($\beta_\eta = 1$, $k_\eta(N) = \Theta(N)$):** Derived the exact hypergeometric scaling $\frac{c_2\,{}_2F_1(1, 2-\alpha_2; 3-\alpha_2; -\sigma_0^2/c_\eta)}{2\ln 2\,c_\eta(2-\alpha_2)} N^{2-\alpha_2}$ for $1 < \alpha_2 < 2$ and $\frac{c_2}{2\ln 2\,c_\eta}\ln N + O(1)$ at the triple point $(\alpha_2 = 2, \beta_\eta = 1)$.
     - **Rank-capped / super-extensive regime ($0 < \beta_\eta < 1$, $k_\eta(N) \gg N$):** Proved uniformly on $1 \le k \le N$ that private noise $\sigma_0^2$ drops out of the leading scaling, giving rank-capped Phase IIIb $I_{\mathrm{co}}(N) = \frac{c_2}{2\ln 2\,c_\eta(1+\beta_\eta-\alpha_2)} N^{1+\beta_\eta-\alpha_2}(1+o(1))$ for $\alpha_2 - 1 < \beta_\eta < 1$, rank-capped critical line $I_{\mathrm{co}}(N) = \frac{c_2}{2\ln 2\,c_\eta}\ln N + O(1)$ for $\beta_\eta = \alpha_2 - 1 < 1$ (unified slope $\frac{c_2}{2\ln 2\,c_\eta\max(1,\beta_\eta)}$), and exact finite-$N$ Phase IIIa remainder $\Theta(N^{-\min(1,\,\alpha_2-\beta_\eta-1)})$ for $0 < \beta_\eta < \min(1, \alpha_2 - 1)$ (pure tail truncation $\frac{c_2}{2\ln 2\,c_\eta(\alpha_2-\beta_\eta-1)}N^{-(\alpha_2-\beta_\eta-1)}$ for $1 < \alpha_2 - \beta_\eta < 2$, and $O(N^{-1})$ private-noise shift $C_{\mathrm{priv}} N^{-1}$ once $\alpha_2 - \beta_\eta \ge 2$).
   - Confirmed that the **No-Saturation Corollary** remains completely unaffected and rigorous because extensive trace $\frac{1}{N}\operatorname{Tr}\Sigma_{\eta,N} \le \bar{\sigma}_\eta^2 < \infty$ strictly forces $\beta_\eta > 1$.
2. **Replaced unlimited-mode quadrature in `verify.py` with strictly finite-$N$ ($k = 1, \dots, N$) summation:**
   - Removed `I_improper` (which integrated $t \in [0, 200]$, i.e., $k \le e^{200} \gg N$) and replaced it with exact discrete summation `I_exact_sum` verified against bounded-$[1, N]$ Euler–Maclaurin quadrature `I_bounded_em` to maximum relative error `1.99e-12` at $N = 100{,}000$ across all 12 regimes.

### Exact Old vs. New Theorem 1 Verification Numbers (`c_2 = 0.10, c_\eta = 0.05, \sigma_0^2 = 1.0`)

| Regime $(\alpha_2, \beta_\eta)$ | Previous (unlimited modes) | Revised (strictly $k = 1 \dots N$) |
|---|---|---|
| Rank-capped Phase IIIb $(\alpha_2 = 1.2, \beta_\eta = 0.6)$ | Exponent `0.6667` (erroneous) | Exponent **`0.40019`** (exact `0.40000`, prefactor ratio `0.999834`) |
| Rank-capped critical line $(\alpha_2 = 1.2, \beta_\eta = 0.2)$ | $dI/d\ln N = $ `7.21347` bits (erroneous) | $dI/d\ln N = $ **`1.442695` bits** (exact $1/\ln 2 = $ `1.442695`) |
| Rank-capped Phase IIIa $(\alpha_2 = 1.2, \beta_\eta = 0.1)$ | `13.66254` (continuous integral) | $I(10^{12}) = $ `13.19081`, $+ \text{rem} = $ `14.10109` vs exact sum $I_\infty = $ `14.10109` |
| Marginal boundary $(\alpha_2 = 1.2, \beta_\eta = 1.0)$ | *(not separated)* | Exponent **`0.80196`** (exact `0.80000`, exact ${}_2F_1$ prefactor ratio `0.99642`) |
| Triple point $(\alpha_2 = 2.0, \beta_\eta = 1.0)$ | *(not separated)* | $dI/d\ln N = $ **`1.442695` bits** (exact `1.442695`) |
| Extensive-trace Phase IIIb $(\alpha_2 = 1.8, \beta_\eta = 1.2)$ | *(only tested $\beta_\eta < 1$)* | Exponent **`0.33487`** (exact `0.33333`, Euler–Beta prefactor ratio `0.99804`) |
| Extensive-trace Phase IIIb $(\alpha_2 = 2.5, \beta_\eta = 1.8)$ | *(only tested $\beta_\eta < 1$)* | Exponent **`0.16937`** (exact `0.16667`, Euler–Beta prefactor ratio `0.98935`) |
| Extensive-trace critical line $(\alpha_2 = 2.5, \beta_\eta = 1.5)$ | *(only tested $\beta_\eta < 1$)* | $dI/d\ln N = $ **`0.961795` bits** (exact `0.961797`) |
| Extensive-trace CI / Phase II $(\alpha_2 = 1.2)$ | 1-term infinite integral | Exact 2-term finite-rank formula (`lead - corr`): ratio `1.000008` (CI) & `1.000020` (Phase II) |

---

## Additional Cleanups & Literature Verification
- **Sources hygiene (`## Sources`):** Verified and retained only the 14 sources directly opened and read (removed 6 secondary citations from the previous submission that were not directly opened); corrected author initials for `arXiv:2610.22206` (`Z. Li, Y. Tian, M. P. Leighton, & C. W. Lynn`, previously written `Y. Li, J. Tian`) and Moosavi et al. (2026) (`S. S. R. Hindupur`, *Science Advances* **12**(39):eadz9632); corrected the description of Tatsukawa & Teramae (`arXiv:2407.16215`) from "isotropic-noise Gaussian MI" to LFI and energy–information trade-off for power-law codes.
- **Earlier submissions section:** Updated `## Comparison with known results` to reference issue `#12880` (`pc-intake:revision-2`) and confirm 0 other prior submissions for PC-4083 / PC-004083.
- **Offline verification:** `python3 -W error verify.py` runs offline (stdlib + NumPy + SciPy only, zero network calls) in ~2 s with exit code `0` and zero warnings.
