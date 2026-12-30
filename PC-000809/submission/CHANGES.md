# Revision Round-2 Summary for PC-000809 (Issue #11604)

This Round-2 revision directly addresses both reviewer requests from [Issue #11604](https://github.com/OpenRSI-Foundation/physics-commons/issues/11604) (Comment 4, `pc-intake:revision-2`, 2026-12-29), building on Round-1's fixes. Every updated claim, counterexample, and numerical result is reproduced offline with zero warnings under `python3 -W error` by `verify.py` (`exit 0`, deterministic seed `20260809`, runtime `~38 s`).

---

## Request 1: Sync GitHub Issue #11604 Text Outside `### Result` to Match Revised `SOLUTION.md`

- **Reviewer request:** Update the issue text outside `### Result` to match the revised `SOLUTION.md`: `'What this contribution resolves'` and the numbered comparison points on the live issue still said that Theorem 2 rules out any stationary Markov-modulated or bistable Fokker–Planck dynamo with sub-Myr mixing and gives a strict bound of about 10 Myr, and that all stationary renewal processes are rejected distribution-free at $p = 3.2\times 10^{-17}$ ($4.4\times 10^{-16}$ without the superchron).
- **Root cause identified & fixed:**
  1. In Round 1, only `### Result` and `### Materials` were updated on GitHub Issue #11604, leaving stale pre-Round-1 text in `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Claim` (still `negative result` instead of `partial result`), and `### Sources used` (missing Naidu 1975).
  2. Additionally, inspection of `issue_11604.json` showed that the issue-publishing pipeline truncated sections at **1,500 chars** (`### Which open part does this address?`), **2,500 chars** (`### Earlier submissions this builds on`), **3,500 chars** (`### Result`), and **3,000 chars** (`### Sources used`).
  3. In this Round-2 revision, we audited every section of `SOLUTION.md` to confirm **zero** stale Round-0/Round-1 overclaims remain anywhere, and sized all four issue-synced sections cleanly **below** their exact pipeline caps (`## Result`: 3,485 chars; `## Which open part`: 1,490 chars; `## Comparison with known results`: 2,443 chars; `## Sources`: 2,568 chars) so nothing is ever truncated mid-sentence when copied to GitHub. Verbatim drop-in blocks and a complete publisher checklist are provided at the end of this file.

---

## Request 2: Withdraw / Restrict Hawkes & Lévy Clustering Claims on $\mathbb{E}[H] < 1/2$

- **Reviewer request:** Withdraw or restrict the statements that self-exciting Hawkes processes give $\mathbb{E}[H] < 1/2$ and that the $H$-test therefore eliminates intrinsic short-range Hawkes or Lévy clustering, since Theorem 3 covers only independent intervals and a linear Hawkes process with a delayed kernel (immigrant rate $1$, branching ratio $0.3$, Gamma delay with shape $10$ and mean $0.3$) is clustered yet gives a mean $H$ of about $0.512$.
- **Changes made in `SOLUTION.md` and `verify.py`:**
  1. **Explicitly restricted Theorem 3 to renewal processes (independent intervals) only & withdrew overbroad Hawkes/Lévy claims across all sections** (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`):
     - *Old:* Claimed *"self-exciting Hawkes processes also yield $\mathbb{E}[H] < 1/2$ ($0.4898$ at branching ratio $0.60$)"* and *"proving mathematically that $\bar H > 1/2$ on CK95 and GPTS2020 is a signature of short-chron NBU refractory/resolution inhibition ($\sim 23\text{–}35\text{ kyr}$), eliminating intrinsic short-range Lévy/Hawkes clustering once multi-Myr modulation is accounted for."*
     - *New:* Explicitly stated that Theorem 3's proof relies strictly on the mutual independence of $(\Delta t_{i-2}, \Delta t_{i-1}, \Delta t_i, \Delta t_{i+1})$ and therefore governs **renewal processes (independent waiting times) only**. Completely withdrew all claims that self-exciting Hawkes processes generally give $\mathbb{E}[H] < 1/2$ or that the $H$-test eliminates short-range Hawkes or non-renewal Lévy clustering.
  2. **Added exact simulation & mathematical mechanism analysis of the reviewer's counterexample (`verify.py` Section 3B, `SOLUTION.md` Section 3.2 & Verification 3B):**
     - Implemented exact **Hawkes–Oakes branching-cluster simulation** (zero time-discretization error, deterministic seed `20260812`) plus an **independent Ogata modified-thinning cross-check** for the linear Hawkes process (Hawkes 1971) $\lambda(t \mid \mathcal{H}_t) = \mu + \sum_{t_j < t}\alpha g(t - t_j)$:
       - **Exact reviewer counterexample** ($\mu = 1$, $\alpha = 0.3$, $g = \mathrm{Gamma}(k=10, \theta=0.03, \text{mean } 0.3)$, $T = 400{,}000$, $N = 571{,}072$ events): confirmed genuinely **clustered** ($F(5) = 1.942$, $F(20) = 1.993$ approaching exact Hawkes asymptotic dispersion $F(\infty) = (1 - \alpha)^{-2} = 2.041 > 1$; marginal inter-event $\text{CV} = 1.266 > 1$, marginal Gamma $k = 0.808 < 1$, lag-1 rank $r_1 = +0.1760$), yet yields **$\mathbb{E}[H] = 0.51189 \pm 0.00038 > 1/2$** ($>31\sigma$ above $1/2$). Independent Ogata thinning ($T = 15{,}000$, $N = 21{,}110$) independently confirms $\mathbb{E}[H] = 0.51361 \pm 0.00196$.
       - **Mechanism decomposition (marginal vs. serial dependence):** Randomly shuffling the inter-event intervals of the exact same realization restores independence while preserving the marginal waiting-time law (where Theorem 3 applies), dropping $\mathbb{E}[H_{\text{shuf}}] = 0.49137 < 1/2$ and isolating a positive serial-dependence lift $\Delta_{\text{dep}} = +0.02052$ (because conditioning on $\Delta t_{i-1} \le \Delta t_i$ selects the cluster-facing side where $\tau_i = \Delta t_{i-2}$ is also shortened by elevated conditional intensity). Because the delayed Gamma kernel vanishes at zero lag ($\phi(0^+) = 0$, mode $0.27$), marginal overdispersion at short lags is mild enough for the positive serial-dependence lift to dominate.
       - **Exponential-kernel Hawkes comparison ($\mu = 1$):** Fast exponential ($\alpha=0.6$, mean $0.1$) gives $\mathbb{E}[H] = 0.48736 \pm 0.00046$ ($\mathbb{E}[H_{\text{shuf}}] = 0.44951$, $\Delta_{\text{dep}} = +0.03786$); matched exponential ($\alpha=0.3$, mean $0.3$) gives $0.49526 \pm 0.00057$ ($0.47571$, $+0.01954$); slower exponential ($\alpha=0.6$, mean $1.0$) lifts to $0.50063 \pm 0.00041$ ($0.48630$, $+0.01433$), showing $\mathbb{E}[H] - 1/2$ has no universal sign for linear Hawkes processes.
  3. **Restated the empirical GPTS2020/CK95 refractory-NHPP finding honestly (`verify.py` Section 3C):**
     - Rather than claiming the $H$-test eliminates clustering, we state that smooth-NHPP time-rescaling yields underdispersed NBU-like residuals ($\text{CV} = 0.981, 0.751, 0.934 < 1$; Gamma $k = 1.293, 1.615, 1.371 > 1$; insignificant lag-1 $r_1$, $p = 0.576, 0.072, 0.187$) and that a memoryless smooth NHPP with $23\text{–}35\text{ kyr}$ dead time reproduces both $\bar H$ and KS $D$ (GPTS2020 C-seq: $p(\bar H)=0.5627, p(D)=0.3807$; M-seq: $p(\bar H)=0.1980, p(D)=0.2167$; CK95: $p(\bar H)=0.2913, p(D)=0.1413$), showing that $\bar H > 1/2$ does not *require* intrinsic clustering.
  4. **Added Hawkes (1971) (`doi:10.1093/biomet/58.1.83`)** to `## Sources` (verified via CrossRef) and removed two non-essential PMC-gated references from Round 1 (`PMC7398921`, `PMC11577040`) so 100% of cited sources in `SOLUTION.md` were cleanly opened and verified without bypassing any gate.

---

## Summary Table of Round-1 vs. Round-2 Changes

| Item | Round-1 Submission | Round-2 Revision |
| :--- | :--- | :--- |
| Issue #11604 sections outside `### Result` | Left stale Round-0 text (`any stationary Markov-modulated or bistable FP`, `strict bound ~10 Myr`, `distribution-free p = 3.2e-17`) and truncated mid-word | Every section of `SOLUTION.md` audited (0 stale claims) and sized below exact GitHub caps; verbatim drop-in sync blocks provided below |
| Theorem 3 scope & Hawkes/Lévy claim | Claimed Hawkes processes yield $\mathbb{E}[H] < 1/2$ and $H$-test eliminates short-range Lévy/Hawkes clustering | Restricted Theorem 3 strictly to **independent (renewal) intervals only**; withdrew Hawkes/Lévy elimination claims |
| Reviewer delayed-Gamma Hawkes counterexample | Not tested | Verified exact Hawkes–Oakes ($N=571{,}072$): clustered ($F(20)=1.993$, $F(\infty)=2.041$, $\text{CV}=1.266$, $r_1=+0.1760$) yet $\mathbb{E}[H] = 0.51189 \pm 0.00038 > 1/2$ (Ogata cross-check $0.51361 \pm 0.00196$; shuffled i.i.d. $0.49137 < 1/2$, dependence shift $+0.02052$) |
| GPTS2020/CK95 refractory NHPP MC audit | $p(\bar H), p(D)$ reported without rescaled CV | Added rescaled CV ($0.981, 0.751, 0.934 < 1$) and refreshed MC $p$-values (`0.5627/0.3807`, `0.1980/0.2167`, `0.2913/0.1413`) with clean dedicated Hawkes PRNG stream |
| `verify.py` verification status | `python3`, `~41 s`, `exit 0` | `python3 -W error`, `~38 s`, `exit 0` (stdlib + numpy + scipy only, offline, zero warnings) |

---

## GitHub Issue & Materials Sync Instructions (for publisher)

**IMPORTANT:** Please update **ALL** fields below on [Issue #11604](https://github.com/OpenRSI-Foundation/physics-commons/issues/11604) (not only `### Result`) so that zero stale Round-0/Round-1 statements or mid-word truncations remain anywhere on the issue page or in `PC-000809/README.md`. Every block below has been verified to sit strictly below the issue pipeline's character cap.

### 1. Updated Issue Title (recommended)
```text
[PC-809] Partial result: GPTS2020 (298 reversals, 0-156.9 Ma) rejects continuous stationary renewals; rate-bounded Cox bounds & renewal H-test sign law
```
*(Alternatively, if preserving the original title pattern, keep `[PC-809] Solution: Geomagnetic reversal record GPTS2020 (298 reversals, 0-156.9 Ma) rejects every continuous stationary renewal process by permutation tests`.)*

### 2. Verbatim Drop-In for `### Which open part does this address?` (1,490 chars — under 1,500-char cap, untruncated)
```markdown
PC-809 asks (A) whether reversal-rate changes and superchrons arise spontaneously in a stationary MHD dynamo, and (B) if mantle forcing is needed, which CMB/core control ($Q_{\text{CMB}}$, heterogeneity, or SSL) governs them.

- **What this contribution establishes:**
  1. **Theorem 1:** Rejects all continuous stationary renewals (incl. heavy-tailed and 1D bistable Fokker–Planck models) on GPTS2020 (with/without CNS) at exact distribution-free $p_{\text{perm}}=2.00\times 10^{-5}$ ($B=50{,}000$; asymp. $\chi^2_{10}$ $3.24\times 10^{-17}$/$4.35\times 10^{-16}$), extending Naidu (1975).
  2. **Theorem 2 & CT-MMPP:** For **rate-bounded Cox processes only**, proves $\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$) for $\lambda_{\text{up}}=30\text{–}4$/Myr, shows ceiling necessity ($\tau_P=56$ kyr gives $P=0.8812$), and fits a parametric $K=3$ CT-MMPP ($\tau_P\ge 10.47$ Myr, 95% CL).
  3. **Theorem 3:** Proves NBU/NWU sign inversion of Carbone et al. (2006)'s $H$-test for **independent intervals only**; a delayed-Gamma Hawkes counterexample gives $\mathbb{E}[H]\approx 0.512>1/2$ (so $H$ does not rule out Hawkes/Lévy clustering); a refractory NHPP (23–35 kyr) fits GPTS2020/CK95.
  4. **PSV heuristic:** Reduced proxies cannot exclude ($>95\%$) noise/convective forcing from $S_B$; Pétrélis et al. (2009)'s $\sim 3\times$ contrast is heuristic.

- **Open:** Non-Cox MHD intermittency, $\gtrsim 10$ Myr modes, and synthetic-$S_B$ tests of $Q_{\text{CMB}}$, heterogeneity, and SSL.
```

### 3. Verbatim Drop-In for `### Earlier submissions this builds on` (2,443 chars — under 2,500-char cap, untruncated)
```markdown
- **Earlier Physics Commons submissions:** Only our prior submission [#11604](https://github.com/OpenRSI-Foundation/physics-commons/issues/11604) matches `PC-809`; this Round-2 revision addresses both review points and syncs all issue sections (`CHANGES.md`).

1. **Extending Naidu (1975) to exact distribution-free renewal rejection:** Naidu (1975, `doi:10.1029/JB080i005p00803`) first showed from autocorrelations that polarity intervals are not independent. Raw correlation drops across superchrons ($+0.3009$ excl. CNS to $+0.1036$ incl. CNS), while lognormal fits pass marginal KS ($p=0.77\text{–}0.97$). Theorem 1 rejects **all** continuous stationary renewals (incl. heavy-tailed and 1D bistable Fokker–Planck models) via exact rank permutations ($B=50{,}000$) at distribution-free **$p_{\text{perm}}=2.00\times 10^{-5}$** (asymp. $\chi^2_{10}$ $3.24\times 10^{-17}$ full, $4.35\times 10^{-16}$ excl. CNS), with opposite trends on C-seq ($\rho=+0.4156$) and M-seq ($\rho=-0.4266$).
2. **Rate-bounded Cox bounds vs. parametric CT-MMPP:** Stationary 1D bistable Fokker–Planck models (Meduri & Wicht 2016; Pétrélis et al. 2009) give exponential renewals covered by Theorem 1, not Cox processes. For **rate-bounded stationary ergodic Cox processes**, Theorem 2 proves $\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$) for $\lambda_{\text{up}}=30\text{–}4$/Myr and verifies a $\tau_P=56$ kyr counterexample ($\lambda\in\{0,10^4\}$/Myr, $P=0.8812$) showing a ceiling is essential. Separately, parametric $K=3$ CT-MMPP gives model-specific 95% LB $\tau_P\ge 10.47$ Myr ($K=2$ C-seq: $\ge 3.84$ Myr).
3. **Restricting Carbone et al. (2006)'s $H$-test sign law to renewals:** Theorem 3 proves for **independent intervals only** that NWU renewals give $\mathbb{E}[H]<1/2$ and NBU renewals give $\mathbb{E}[H]>1/2$. For dependent intervals, a clustered delayed-Gamma Hawkes counterexample ($\mu=1,\alpha=0.3,\mathrm{Gamma}(10,0.03)$) yields $\mathbb{E}[H]=0.5119\pm 0.0004>1/2$, so $H$ does not eliminate Hawkes/Lévy clustering; a refractory NHPP (23–35 kyr) already matches $\bar H$ and KS $D$ on GPTS2020/CK95.
4. **Heuristic PSV context:** Spherical harmonics show reduced proxies ($\sigma_\theta,S_V,R_{\text{ND,CMB}}$) do not map rigorously onto Lhuillier et al. (2025)'s $S_B$ (no $>95\%$ exclusion), leaving Pétrélis et al. (2009)'s $\sim 3\times$ internal contrast as heuristic motivation for 3D synthetic-$S_B$ tests (Müller et al. 2026).
```

### 4. Verbatim Drop-In for `### Result` (3,485 chars — under 3,500-char cap, untruncated)
```markdown
We establish three theorems and one heuristic PSV diagnostic on the 0–156.905 Ma **Ogg (2020) GPTS2020** record (299 chrons, 297 interior, 298 reversals, $\bar\lambda=1.8992$/Myr, 37.314 Myr CNS `C34n`; cross-checked on `CK95`/`GTS12`):

1. **Exact Distribution-Free Rejection of Continuous Stationary Renewals (Theorem 1, extending Naidu 1975):** Although a stationary lognormal passes marginal KS ($p=0.7716$ incl. CNS; $0.9685$ excl. CNS), exact rank-exchangeability permutations ($B=50{,}000$, floor $2.00\times 10^{-5}$) reject **every** continuous stationary renewal—incl. lognormal, Pareto/Lomax, Truncated Lévy, and 1D bistable Fokker–Planck models—at exact distribution-free **$p_{\text{perm}}=2.00\times 10^{-5}$** ($Q(10)=101.13$, $r_1=+0.2796$, CUSUM $=2.315$; asymp. $\chi^2_{10}$ reference $3.24\times 10^{-17}$, not distribution-free). Rejection holds without CNS ($Q(10)=95.48$, $p_{\text{perm}}=2.00\times 10^{-5}$, $p_{\text{asy}}=4.35\times 10^{-16}$), separately on C-seq ($\rho=+0.4156$) and M-seq ($\rho=-0.4266$; CUSUM $2.00\times 10^{-5}$), and on `CK95`/`GTS12`.

2. **Rate-Bounded Cox-Process Bounds (Theorem 2) & Parametric CT-MMPP Fits:** Theorem 2 covers **only stationary ergodic Cox processes** with symmetrized Poincaré time $\tau_P=\gamma_s^{-1}$ (**not** arbitrary MHD dynamos or bistable Fokker–Planck models) and **strictly requires** a ceiling $\lambda_{\text{up}}$ ($\lambda_{\max}$ or $\lambda_{\text{eff}}=\bar\lambda+\sigma_\lambda^2/\bar\lambda$). For $\lambda_{\text{up}}=30\text{–}4$/Myr, the look-elsewhere bound gives **$\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$)** ($0.232\text{–}1.835$ Myr, $p=0.01$), excluding $\tau_c=150$ yr and $\tau_d=56$ kyr ($P_{\text{LE}}\le 5.18\times 10^{-10}$ at 30/Myr). Without a ceiling sub-Myr exclusion fails: a 2-state Cox chain ($\lambda\in\{0,10^4\}$/Myr, $\tau_P=56$ kyr) gives exact survival $0.8812$ over 37.314 Myr (bound $0.8813$). Separately, BIC-optimal reversible $K=3$ CT-MMPP ($\hat\tau_P=31.27$ Myr) yields a **model-specific** 95% profile-LRT bound **$\tau_P\ge 10.47$ Myr** ($K=2$ C-seq: $\ge 3.84$ Myr).

3. **Renewal NBU/NWU Sign Law for Carbone et al. (2006)'s $H$-Test & Hawkes Counterexample (Theorem 3):** For **independent (renewal) intervals only**, non-exponential NWU renewals satisfy $\mathbb{E}[H]<1/2$ and NBU renewals satisfy $\mathbb{E}[H]>1/2$. **Theorem 3 does not cover dependent intervals:** a clustered linear Hawkes process ($\mu=1$, $\alpha=0.3$, $\mathrm{Gamma}(10,\text{mean }0.3)$ delay; $F(\infty)=2.041>1$, $\text{CV}=1.266$) yields **$\mathbb{E}[H]=0.5119\pm 0.0004>1/2$** (shuffling drops it to $0.4914<1/2$). We withdraw claims that Hawkes processes generally give $\mathbb{E}[H]<1/2$ or that $H$ eliminates short-range Hawkes/Lévy clustering. Smooth-NHPP rescaling on GPTS2020/CK95 gives underdispersed residuals ($\text{CV}=0.751\text{–}0.981$, Gamma $k=1.293\text{–}1.615>1$, $r_1\ p\ge 0.072$); 23–35 kyr dead time reproduces $\bar H$ and KS $D$ ($p=0.14\text{–}0.56$).

4. **Heuristic PSV Diagnostic & CMB Flux Scaling:** Spherical harmonics show Lhuillier et al. (2025)'s $S_B$ (post-CNS elasticity $-0.0067$, 95% CI $[-0.1055,+0.0920]$) does not scale proportionally with reduced proxies ($\sigma_\theta,S_V,R_{\text{ND,CMB}}$); **no $>95\%$ exclusion** is claimed. Pétrélis et al. (2009)'s $\sim 3\times$ contrast ($\Delta$ vs. $\epsilon$) is heuristic alongside Olson & Amit (2015) flux ratios ($q_s/q_p=0.725$, Jurassic $1.150\text{–}1.219$).
```

### 5. Publisher Sync Checklist for Remaining Issue Fields & Materials Repo
- [ ] **`### Claim`:** Change from `negative result` to `partial result` (matching `SOLUTION.md`).
- [ ] **`### Sources used`:** Replace verbatim with `## Sources` from `SOLUTION.md` (2,568 chars — fits cleanly under 3,000-char cap with zero truncation; includes Naidu 1975 and Hawkes 1971; preserves all 4 arXiv IDs: `arXiv:0806.3756`, `arXiv:physics/0603086`, `arXiv:2508.17777`, `arXiv:1905.05834`).
- [ ] **`### Materials`:** Update pinned commit URL to the new commit containing Round-2 `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and refreshed `verify_output.txt`.
- [ ] **`PC-000809/README.md` (in materials repo):** Ensure any summary text mirrors the Round-2 `SOLUTION.md` (zero references to arbitrary-dynamo $\sim 10$ Myr bounds, bistable Fokker–Planck under Theorem 2, distribution-free $p = 3.2\times 10^{-17}$, $>95\%$ PSV exclusion, or $H$-test elimination of Hawkes/Lévy clustering).
- [ ] **Re-trigger check:** Post a revision comment summarizing Round-2 changes and ending with `/recheck`.
