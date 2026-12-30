# Revision Round 2 Changes for PC-002294 (Issue #11699)

This revision directly addresses both reviewer requests from revision round 2 on GitHub issue #11699 (`<!-- pc-intake:revision-2 -->`), bringing **all** files (`SOLUTION.md`, `README.md`, `verify.py`, and ready-to-sync Issue #11699 fields) into 100% alignment and enforcing a uniform $P > 12\text{ s}$ period cut across both magnetars and XDINSs.

---

## Response to Reviewer Request 1
> *Please bring the issue title, the "Which open part" section of the issue and README.md into line with your revised SOLUTION.md: they still attribute the 53.8 excess to the braking law alone, claim an "outburst-free" refutation at p = 9.78e-7 and quote a 64-70% braking share, which the revision withdrew or changed.*

**How addressed:**
1. **Complete rewrite of `README.md`** (placed in `/workspace/submission/PC-002294/README.md` and copied to `/workspace/work/PC-002294/README.md`):
   - Replaced the stale Round 0 `README.md` (which had never been synced after Round 1) with an updated `README.md` 100% aligned with the revised `SOLUTION.md` and `verify.py`.
   - Removed all stale Round 0/1 text: zero attribution of the $53.8$ excess to the braking law alone, zero `"outburst-free"` claim for the 9-source flux-selected persistent channel, zero `$p = 9.78\times 10^{-7}$`, zero `$64\%\text{--}70\%$` braking share (now **$47\%\text{--}70\%$** across `M3b_DGP`/`M3b`/`M3a`), zero ad-hoc `$>13\text{ s}$` XDINS cut, and updated uniform-$12\text{ s}$ binomial/Poisson-binomial statistics (`0.0652` / `0.0381`).
2. **Updated `SOLUTION.md` H1 title and tightened `## Which open part` ($\le 1400$ chars so the issue uploader never truncates it!):**
   - `## Which open part` is now strictly **1,365 characters** (well below the 1,400-character limit of the GitHub issue body template) and includes prior-work credit (Colpi et al. 2000; Dall'Osso et al. 2012; Ronchi et al. 2026), the refitted standard-pasta braking test (`6.8–7.0` expected $>12\text{ s}$, distinct from the fixed-median `53.8`), the uniform-$12\text{ s}$ burst-free `6+8` Poisson-binomial test (`p = 0.065 / 0.038`, modest `1.5–1.8 sigma` one-sided), the 2D likelihood results (`M3b_DGP` and `M3a`), the `$47\%\text{--}70\%$` braking share, and the open limitations justifying `partial result`.
3. **Provided explicit, copy-paste-ready Issue #11699 replacement blocks** at the bottom of this file for:
   - Issue Title
   - `### Which open part does this address?` (exact 1,365-char text matching `SOLUTION.md`)
   - `### Earlier submissions this builds on` (with the updated published-results comparison table including Colpi et al. 2000 and Dall'Osso et al. 2012, removing all stale Round 0 claims)
   - `### Result` (aligned 100% with revised `SOLUTION.md`)
   - `### Sources` (all 26 verified arXiv entries, adding Colpi et al. 2000, Dall'Osso et al. 2012, and Olausen & Kaspi 2014 which were missing from the Round 0 issue body).

---

## Response to Reviewer Request 2
> *In the binomial test, please use the same 12 s cut for XDINSs as for magnetars, or justify 13 s independently of the data: with 12 s, the observed 12.76 s source counts (1 of 8), and our rerun gives a probability of at most one long-period source of about 0.065 (M1 refit) and 0.038 (M2 refit) for the 6+8 sample, instead of 0.016 and 0.0085, so the stated 2.4-2.6 sigma evidence should be revised.*

**How addressed:**
- **Eliminated the ad-hoc `13 s` XDINS threshold everywhere** (`verify.py`, `SOLUTION.md`, `README.md`, and Issue #11699 replacement blocks) and adopted the **identical uniform $P > 12\text{ s}$ cut** for both magnetars (`0/6` persistent-X-ray-discovered, `0/9` flux-selected persistent, `0/4` ultra-bright) and XDINSs (**`1/8`**, counting eRASSU J131716.9$-$402647 at $P = 12.757\text{ s}$; Kurpas et al. 2026).
- **Exact recomputation in `verify.py` (`binomial_tail_stats_uniform12`, Part 2 & Part 3):**
  - Computed the **exact combined-count Poisson-binomial lower-tail probability** of observing at most one source above $12\text{ s}$ across the $n_m + 8$ sample,
    $$P(K_{\rm tot} \le 1) = P(K_{\rm mag} + K_{\rm XD} \le 1) = (1-f_m)^{n_m}(1-f_x)^8 + (1-f_m)^{n_m}\cdot 8 f_x(1-f_x)^7 + n_m f_m(1-f_m)^{n_m-1}(1-f_x)^8,$$
    which reproduces the reviewer's rerun **to 3 significant figures** (`0.0652` for `M1` refit, `0.0381` for `M2` refit on the burst-free `6+8` sample).
  - Also computed and transparently reported the separate-channel rectangular joint product $P(K_{\rm mag} = 0, K_{\rm XD} \le 1) = (1-f_m)^{n_m}[(1-f_x)^8 + 8 f_x(1-f_x)^7]$ (`0.0471` for `M1` refit, `0.0277` for `M2` refit), explaining why $P(K_{\rm tot} \le 1)$ is the primary combined-count p-value (it includes the equally extreme $(1,0)$ outcome).
  - Converted p-values using the standard **one-sided** Gaussian equivalent $Z_{1\rm s} = \Phi^{-1}(1-p)$ (and also reported two-sided $Z_{2\rm s} = \Phi^{-1}(1-p/2)$ for complete clarity).
- **Also updated Part 3 (`N_P2 (>12 s)` with Observed `8 (1)`) and Part 5 (`P_max(8 XDINS)` evaluated at the actual observed maximum $12.76\text{ s}$ and at $12\text{ s}$, replacing the ad-hoc `<= 13 s`).**

### Old (Round 1, ad-hoc 13 s XDINS cut) vs. New (Round 2, uniform 12 s cut) Comparison

| Model | Old `f_XD(>13s)` | New `f_XD(>12s)` | Old `6+8` (`0/6+0/8`) $p$ ($\sigma_{2\rm s}$) | **New `6+8` (`0/6+1/8`) $P(K_{\rm tot}\le 1)$ [$Z_{1\rm s}$ / $Z_{2\rm s}$]** | New `6+8` $P(0/6,\le 1/8)$ [$Z_{1\rm s}$] | New `9+8` $P(K_{\rm tot}\le 1)$ [$Z_{1\rm s}$] | New `4+8` $P(K_{\rm tot}\le 1)$ [$Z_{1\rm s}$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`M1` refit** | $27.5\%$ | $31.5\%$ | $0.0158$ ($2.41\sigma$) | **$0.0652$ [$1.51\sigma$ / $1.84\sigma$]** | $0.0471$ [$1.67\sigma$] | $0.0338$ [$1.83\sigma$] | $0.120$ [$1.17\sigma$] |
| **`M2` refit** | $31.4\%$ | $35.6\%$ | $8.51\times 10^{-3}$ ($2.63\sigma$) | **$0.0381$ [$1.77\sigma$ / $2.07\sigma$]** | $0.0277$ [$1.92\sigma$] | $0.0180$ [$2.10\sigma$] | $0.0756$ [$1.44\sigma$] |
| `M1_pub` (fixed) | $49.3\%$ | $52.5\%$ | $1.61\times 10^{-5}$ ($4.31\sigma$) | $1.84\times 10^{-4}$ [$3.56\sigma$ / $3.74\sigma$] | $9.47\times 10^{-5}$ [$3.73\sigma$] | $1.39\times 10^{-5}$ [$4.19\sigma$] | $1.17\times 10^{-3}$ [$3.04\sigma$] |
| `M1_allpop` (fixed) | $16.8\%$ | $19.6\%$ | $0.0757$ ($1.78\sigma$) | $0.239$ [$0.71\sigma$ / $1.18\sigma$] | $0.169$ [$0.96\sigma$] | $0.157$ [$1.01\sigma$] | $0.356$ [$0.37\sigma$] |
| **`M3b_DGP`** | $5.4\%$ | $9.7\%$ | $0.570$ | **$0.778$ (consistent)** | $0.732$ | $0.756$ | $0.791$ |
| `M3b` | $6.3\%$ | $11.0\%$ | $0.526$ | $0.734$ (consistent) | $0.690$ | $0.710$ | $0.743$ |
| **`M3a`** | $3.3\%$ | $3.9\%$ | $0.746$ | **$0.957$ (consistent)** | $0.941$ | $0.954$ | $0.955$ |

- **Revised statistical interpretation across `SOLUTION.md` and `README.md`:** Replaced all references to `"moderate 2.4–2.6 sigma evidence"` with the exact uniform-$12\text{ s}$ finding that the 1D burst-free tail test provides only **modest corroborating tension ($p = 0.065$ and $0.038$, i.e., $1.51\text{--}1.77\sigma$ one-sided / $1.84\text{--}2.07\sigma$ two-sided)** against refitted standard dipolar pasta (`M1`/`M2`), NOT a standalone $>2.5\sigma$ rejection. The **decisive rejection** of refitted `M1`/`M2` rests on the full unbinned 2D $(P, \dot{P}, \text{channel})$ likelihood ($\Delta\ln\mathcal{L} = +14.68$ for `M3a` vs. `M2`, $p = 4.20\times 10^{-7}$; $+12.21$ for `M3b_DGP` vs. `M2`, $p = 5.00\times 10^{-6}$), the strictly burst-free 14-source conditional 2D shape likelihood ($\Delta\ln\mathcal{L}_{\rm BF14,shape} = +4.94$ to $+6.58$, requiring no period cut), and posterior predictive $P_{\max}(24\text{ mag})$ ($31.56\text{ s}$ / $30.63\text{ s}$ with $P(\le 12\text{ s}) = 0.1\% / 0.0\%$, KS $p = 0.037 / 0.029$).

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11699

### 1. Issue #11699 Title

```text
[PC-2294] Partial result: Refitted 2D nuclear-pasta braking still overpredicts P > 12 s magnetars (6.8–7.0 expected); quantitative 4-factor decomposition of the P ~ 12–20 s drop
```

### 2. Issue #11699 Section: `### Which open part does this address?` (1,365 chars $\le 1,400$ chars)

```markdown
Addresses Kaspi & Beloborodov (2017, `1703.00068`, Sec. 2.1) and Ronchi et al. (2026, `2609.00962`, Sec. VI.1): quantifying braking/field decay vs. outburst fading and transient selection in the $P\approx 12\text{--}20\text{ s}$ magnetar drop.

**Prior work:** Colpi et al. (2000, `astro-ph/9912066`) and Dall'Osso et al. (2012, `1110.2498`, Eq. 11) derived $P_\infty\propto B_{\rm dip,i}^{(2-\alpha)/2}$ ($1.5\lesssim\alpha\lesssim 1.8$) from tracks; Ronchi et al. (2026) noted their 2D dipolar-pasta fit struggles above $\sim 20\text{ s}$.

**New here:** (1) 17-yr *Fermi*-GBM selection calibration (`2609.02809`); (2) refitted standard-pasta braking tests (`M1`/`M2` inside Ronchi+26 95% CIs: $6.8\text{--}7.0$ expected $>12\text{ s}$, vs. fixed-median $53.8$; uniform-$12\text{ s}$ burst-free `6+8` Poisson-binomial $p=0.065/0.038$, modest $1.5\text{--}1.8\sigma$ one-sided); (3) 2D $(P,\dot{P},\text{channel})$ synthesis confirming Dall'Osso+12 (`M3b_DGP`, $\alpha=1.745$, $\Delta\text{BIC}=-17.48$ vs. `M2`) and decoupled pasta (`M3a`, $\delta=2.26$, $\Delta\text{BIC}=-22.43$); (4) 4-factor Shapley split: braking gives $47\%\text{--}70\%$ of $>12\text{ s}$ shape steepening, fading $31\%\text{--}55\%$, GBM/BAT $-1.7\%\text{ to }-0.5\%$.

**Open (`partial result`):** 1D $B(t)$ vs. 3D MHD; uncalibrated persistent completeness; fallback/binary/ULP channels.
```

### 3. Issue #11699 Section: `### Earlier submissions this builds on`

```markdown
None. A search of `OpenRSI-Foundation/physics-commons` issues (`[PC-2294]`, `PC-002294`, and `2294`) returned only issue **#11699** (the prior version of this submission under revision here); no other submissions exist for PC-002294.

### Best Published Results and What Is New Here

| Published Study | Published Result & Numbers | What Is New / Resolved Here |
|---|---|---|
| **Colpi, Geppert & Page (2000, `astro-ph/9912066`)** | First explained the $6\text{--}12\text{ s}$ period clustering of the 5 AXPs via $\sim 10^4\text{ yr}$ dipole field decay ($\dot{B} = -a B^{1+\alpha}$, $P_\infty \propto B_0^{(2-\alpha)/2}$); preferred crustal Hall Avenue C ($\alpha = 1$, $P_\infty \sim 8\text{ s}$ at $10^{15}\text{ G}$) and predicted XDINS descendants. | Excluded SGRs/transients and used single tracks without population synthesis or survey selection. Testing $\alpha = 1$ inside our Galactic population-synthesis likelihood shows it still overpredicts $N(>12\text{ s}) = 2.95$ and is rejected vs. $\alpha = 1.745$ by $2\Delta\ln\text{post} = 9.24$ ($p = 2.36\times 10^{-3}$). |
| **Dall'Osso, Granot & Piran (2012, `1110.2498`)** | Derived $P_\infty \propto B_{\rm dip,i}^{(2-\alpha)/2}$ (Eq. 11) and $\log\Delta_P = \frac{2-\alpha}{2}\log\Delta_B$ (Eq. 17) across SGRs, AXPs, transients (incl. SGR 0418+5729), and 7 XDINSs; inferred $1.5 \lesssim \alpha \lesssim 1.8$ and $\tau_{d,i} \sim 10^3\,B_{i,15}^{-\alpha}\text{ yr}$ from visual tracks, noting (Sec. 5) a full population synthesis was still required. | We carry out that population-synthesis test with RCS+ISM radiative transfer, radio-pulsar birth-rate anchoring, and calibrated 17-yr GBM/BAT transient selection: confirming their single-exponent optimum ($\alpha = 1.745$, $\tau(10^{15}\text{ G}) = 1.22\text{ kyr}$, $\Delta\text{BIC} = -17.48$ vs. `M2`, KS $p = 0.79/0.87$), testing a decoupled $t^{-3}$ pasta knee (`M3a`, $\delta=2.26$, $\Delta\text{BIC} = -4.95$ over `M3b_DGP`), and delivering the 4-factor Shapley attribution of braking vs. cooling vs. outburst fading vs. survey selection. |
| **Pons, Viganò & Rea (2013, `1304.6546`)** | 2D nuclear pasta ($Q_{\rm imp}=100$) bends single tracks ($B_{p,0}=3\times 10^{14}\text{ G}$) vertically near $10\text{--}20\text{ s}$. | Tested single tracks without a population $B_0$ distribution or survey selection; we show even after refitting birth-field parameters (`M1`/`M2`), dipolar pasta leaves $6.8\text{--}7.0$ magnetars at $P > 12\text{ s}$ ($2.3\text{--}2.5$ at $P > 20\text{ s}$, $P_{\max} \approx 31\text{ s}$). |
| **Gullón et al. (2015, `1507.05452`)** | Population synthesis with pasta overpredicts $P > 12\text{ s}$ unless $B_0$ is truncated at $5\times 10^{14}\text{ G}$ ($<1\%$ above $10^{15}\text{ G}$), straining the bright high-$\dot{P}$ population. | Field-dependent decay (`M3b_DGP` $\alpha=1.745$; `M3a` $\delta=2.26$) resolves this tension without truncating $B_0$ ($\sigma_{\log B,2} = 0.44\text{--}0.56$), jointly matching young magnetars ($8.2\text{--}10.1$) and $N(>12\text{ s}) = 0.51\text{--}1.03$. |
| **Beniamini et al. (2019, `1903.06718`)** | $B_0$-independent ($\delta=0$) power-law decay without outburst selection or XDINSs gave $\tau_B \approx 10\text{ kyr}$, $\alpha \approx -0.9$, $P_{\max} \approx 13\text{ s}$, noting $\alpha$–selection degeneracy. | Including the 8 XDINSs and calibrated GBM/BAT selection rules out their $\delta=0, \alpha=-0.9$ model ($\ln\mathcal{L}=-294.5$ vs. $-8.04/-5.56$) and breaks the degeneracy in favor of field-dependent decay ($\alpha \approx 1.75$ or $\delta \approx 2.26$). |
| **Jawor & Tauris (2022, `2109.07484`)** | Monte Carlo spin synthesis with phenomenological fade-away found exponential/super-exponential decay ($\tau_B \approx 4\text{ kyr}$, $\beta \le 0$). | Replaces phenomenological fade-away with empirically calibrated GBM/BAT fluence floors, Tobit $E_{\max,\rm out}(B_p)$ horizons, Galactic $d, N_H$ radiative transfer, and burst-free persistent+XDINS diagnostics. |
| **Sautron et al. (2025, `2503.11875`)** | SBI with XMM Galactic-plane null + 50-yr bursts without burst fluence/distance thresholds gave $\delta = 0, \alpha_d = 1.9^{+0.9}_{-1.3}, \tau_d = 17.9^{+24.1}_{-14.5}\text{ kyr}$. | Adding GBM/BAT thresholds, $E_{\max}(B_p)$, and 8 XDINSs rejects their $\delta=0$ model by $\Delta\ln\mathcal{L} = -8.56$ vs. `M3a` ($-6.08$ vs. `M3b_DGP`; $N(>12\text{ s}) = 4.13$) and eliminates their $P > 20\text{ s}$ XMM tail ($0.0\%$ in `M3a`/`M3b_DGP`). |
| **Ronchi et al. (2026, `2609.00962`)** | Unified radio+X-ray SBI with 2D Viganò+21 pasta ($Q_{\rm imp}=100$) + naive 100% crust-failure detection; explicitly reported (Secs. V.2, VI.1, VII) that their best fit struggles to explain the lack of X-ray sources above $\sim 20\text{ s}$ and restated the cutoff mechanisms as open. | Separating the fixed-point median (`M1_pub`: $53.8$ at $>12\text{ s}$) from the refitted braking-law test (`M1`/`M2`: $6.8\text{--}7.0$ at $>12\text{ s}$; uniform-$12\text{ s}$ burst-free `6+8` Poisson-binomial $p = 0.065 / 0.038$, $1.51\text{--}1.77\sigma$ one-sided), we jointly test all three Sec. VI.1 hypotheses (`M2`, `M4`, `M3a`/`M3b_DGP`) with calibrated GBM/BAT selection: field-dependent decay (`M3a` / `M3b_DGP`) beats `M2` by $\Delta\ln\mathcal{L} = +14.68 / +12.21$ ($\Delta\text{BIC} = -22.43 / -17.48$) and `M4` by $+8.78 / +6.30$, restores radio–X-ray birth-rate consistency ($N_{\rm mag} = 25.6\text{--}26.0$ at $\text{BR}=3.2\text{ century}^{-1}$), and provides the first 4-factor Shapley attribution of braking ($47\%\text{--}70\%$ of $>12\text{ s}$ shape steepening) vs. fading ($31\%\text{--}55\%$) vs. transient selection ($-1.7\%\text{ to }-0.5\%$). |
| **Ekşi (2026, `2603.09608`)** | 1D period-only constant-$n$ point-likelihood gives empirical $P_f = 11.8\text{--}12.0\text{ s}$ (magnetars) and $12.8\text{--}14.9\text{ s}$ (XDINSs) with no $\dot{P}$, $B(t)$, or selection physics. | Explains physically *why* both populations share $P_{\max} \approx 12\text{--}13\text{ s}$ through the joint 2D $(P, \dot{P})$ likelihood and field-dependent decay ceiling ($P_{\max} = 11.46\text{--}12.46\text{ s}$ for 24 magnetars, $11.03\text{--}12.23\text{ s}$ for 8 XDINSs). |
```

### 4. Issue #11699 Section: `### Result`

Sync verbatim with the `## Result` section of `/workspace/submission/PC-002294/SOLUTION.md`.

### 5. Issue #11699 Section: `### Sources`

Sync verbatim with the `## Sources` section (all 26 verified arXiv entries) of `/workspace/submission/PC-002294/SOLUTION.md`.
