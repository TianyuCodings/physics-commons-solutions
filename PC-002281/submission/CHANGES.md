# Revision Summary for PC-002281 (Issue #11696 — Revision Round 2)

This revision addresses all three reviewer requests from Revision Round 2 on Issue `#11696`, synchronizes every deliverable (`SOLUTION.md`, `README.md`, `verify.py`, `CHANGES.md`), and provides drop-in updated GitHub issue text so that zero stale claims remain anywhere in the issue or linked materials folder.

---

## Round 2 Reviewer Requests (Quoted Verbatim from Issue #11696)

> 1. Please update the "Which open part" text of the issue to match your revised SOLUTION.md: it still lists a "parametric and volume-complete Local Volume exclusion" of Pacucci et al. (2018) among the resolved points, which you have withdrawn.
> 2. Please withdraw the claim to have obtained the unbiased low-mass slope and to have eliminated the low-sigma break (or support it with data that constrain the low-sigma slope): beta_E and beta_S are fits over the whole sigma range, only 6 detections lie below 50 km/s, and your break test there gives slope shifts of -2.28 +/- 1.62 (fiducial) and +1.38 +/- 1.64 (NWbest, f_occ = 1), so the non-significant break shows only that these data do not determine it.
> 3. Please limit the claim that stratification removes low-sigma heteroscedasticity to the treatments where it holds, and report the others: your own verify.py output gives p = 0.028, 0.047 and 0.007 at 50, 65 and 100 km/s for NWbest with f_occ = 1, p = 0.027 at 100 km/s for NWbest with Zou et al. (2025), and p = 0.031 at 100 km/s for NWmax with f_occ = 1.

---

## How Each Request Was Addressed

### Request 1 — Synchronizing `"Which open part"` (Issue #11696, `SOLUTION.md`, and Linked `README.md`)
1. **Audited Issue `#11696` and the linked materials folder:** Fetching Issue `#11696` and its linked materials commit (`TianyuCodings/physics-commons-solutions/PC-002281`) revealed two stale artifacts from before Round 1:
   - The GitHub issue body's `### Which open part does this address?` section was still the Round 0 text (including `(ii) parametric and volume-complete Local Volume exclusion of Pacucci et al. (2018)'s steep ...`) and was truncated at 1,500 characters (`includin`).
   - The linked folder's `README.md` had not been updated in Round 1 and still contained Round 0 `### 5. Rejection of the Pacucci et al. (2018) Steep Downturn & SOI Control`, the withdrawn `5/10` / `4/13` / `4/21` binomial tests, and the unused Karachentsev et al. (2013) citation.
2. **Full synchronization:**
   - Rewrote `## Which open part` in `SOLUTION.md` to remove every trace of a Pacucci et al. (2018) exclusion from resolved points, align with the narrowed claims of Requests 2 and 3, and stay cleanly under 1,500 characters (**1,492 characters**) so that even automated issue-body synchronization never truncates it mid-word.
   - Generated a fully synchronized `submission/PC-002281/README.md` directly from the revised `SOLUTION.md` with zero stale Round 0/Round 1 claims.
   - Provided an explicit **Drop-In Updated GitHub Issue #11696 Text** section below (covering the title, `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Result`).

### Request 2 — Withdrawing the Unbiased Low-Mass Slope & Eliminated Low-$\sigma$ Break Claims
1. **Complete withdrawal across all deliverables:** Removed every claim to have measured the unbiased low-mass ($\sigma < 50\text{ km s}^{-1}$, $M_{\rm BH} < 10^6\,M_\odot$) slope or to have eliminated a low-$\sigma$ break from `SOLUTION.md` (title, `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`), `README.md`, and `verify.py` comments/assertions.
2. **New quantitative lever-arm & 95% profile-likelihood identifiability audit (`verify.py` Section 2B, `SOLUTION.md` Result #1 & Derivation Sec. 3.1–3.2):**
   - **Exact low-$\sigma$ detection counts:** Confirmed only **$6$ detections** lie below $50\text{ km s}^{-1}$ — $4$ Early-type (`NGC 5102`, `NGC 5206`, `NGC 404`, `NGC 205`) compressed into $\sigma \in [33.1, 42.3]\text{ km s}^{-1}$ ($\Delta\log_{10}\sigma = 0.107\text{ dex}$) and only **$2$ Late-type** (`NGC 4395` at $26.3\text{ km s}^{-1}$, `IC 342` at $33.0\text{ km s}^{-1}$) — alongside $14$ upper limits ($2$ E/S0, $12$ S); only $7$ detections lie below $65\text{ km s}^{-1}$ and $14$ below $100\text{ km s}^{-1}$.
   - **Full-range lever-arm check:** Explicitly reframed $\beta_E$ and $\beta_S$ as **full-$\sigma$-range** single-power-law fits dominated by the massive-galaxy lever arm ($\sigma \ge 50\text{ km s}^{-1}$ contains $120/126$ detections: $82$ E/S0 giving $\beta_{E,\ge 50} = 4.530 \pm 0.301$ and $38$ S giving $\beta_{S,\ge 50} = 4.495 \pm 0.878$; $\sigma \ge 100\text{ km s}^{-1}$ gives $\beta_{E,\ge 100} = 5.264 \pm 0.396$, $\beta_{S,\ge 100} = 5.691 \pm 0.920$). Fitting only $\sigma < 100\text{ km s}^{-1}$ yields $\beta_{E,<100} = 4.687 \pm 0.769$ and $\beta_{S,<100}$ ranging from $3.682 \pm 0.972$ (`NWmax_zou25`) to $7.118 \pm 1.560$ (`NWbest_unity`).
   - **Exact 95% profile-likelihood confidence intervals on `Morph M3` $\Delta\beta_{\rm low}$:** At $\sigma_b = 50\text{ km s}^{-1}$, every treatment admits a 95% profile CI of width $6.57\text{--}8.57$ in $\Delta\beta_{\rm low}$:
     - `NWmax_zou25`: $\Delta\beta_{\rm low} = -2.28 \pm 1.62$ ($p = 0.195$), 95% CI $[-5.37, +1.30]$ (width $6.67$; $\beta_{E,{\rm lo}} \in [-0.69, 5.46]$, $\beta_{S,{\rm lo}} \in [-0.29, 4.49]$).
     - `NWmax_unity`: $\Delta\beta_{\rm low} = -0.46 \pm 1.90$ ($p = 0.810$), 95% CI $[-3.52, +3.37]$ (width $6.89$; $\beta_{E,{\rm lo}} \in [1.11, 7.38]$, $\beta_{S,{\rm lo}} \in [1.61, 6.64]$).
     - `NWbest_zou25`: $\Delta\beta_{\rm low} = -1.44 \pm 2.17$ ($p = 0.559$), 95% CI $[-5.06, +3.51]$ (width $8.57$; $\beta_{E,{\rm lo}} \in [-0.40, 7.51]$, $\beta_{S,{\rm lo}} \in [0.25, 6.97]$).
     - `NWbest_unity`: $\Delta\beta_{\rm low} = +1.38 \pm 1.64$ ($p = 0.396$), 95% CI $[-1.79, +4.78]$ (width $6.57$; $\beta_{E,{\rm lo}} \in [2.61, 8.69]$, $\beta_{S,{\rm lo}} \in [3.69, 8.13]$).
     - Even at $\sigma_b = 65\text{ km s}^{-1}$, the 95% CI width is $4.26\text{--}4.74$; and at $\sigma_b = 100\text{ km s}^{-1}$, `NWmax_zou25` gives $\Delta\beta_{\rm low} = -1.76 \pm 0.72$ ($\Delta\ln\mathcal{L} = +2.80, p = 0.018$).
   - **Conclusion moved explicitly to `## Which open part` $\to$ Explicitly still open:** Current dynamical data lack statistical power to determine the $\sigma < 50\text{ km s}^{-1}$ slope or rule out a low-$\sigma$ break.

### Request 3 — Strictly Limiting the Heteroscedasticity-Removal Claim & Reporting All Treatments
1. **Complete $4\times 3$ joint + Early/Late heteroscedasticity (`Morph M2`) table reported transparently (`SOLUTION.md` Result #1 & Derivation Sec. 3.3, `verify.py` Section 2B & Section 9 assertions):**
   - **Where stratification removes statistically significant low-$\sigma$ heteroscedasticity ($p \ge 0.05$):**
     - **Early-type (E/S0) nuclei alone:** **all 12 cells** ($p_E = 0.578, 0.916, 0.579$ at $\sigma_s = 50, 65, 100\text{ km s}^{-1}$, invariant across all four treatments).
     - **Joint `Morph M2` (7 of 12 cells):** `NWmax` + Zou et al. (2025) at all three splits ($p = 0.631, 0.791, 0.260$ at $50, 65, 100\text{ km s}^{-1}$), `NWmax` + $f_{\rm occ} = 1$ at $50$ and $65\text{ km s}^{-1}$ ($p = 0.076, 0.119$), and `NWbest` + Zou et al. (2025) at $50$ and $65\text{ km s}^{-1}$ ($p = 0.086, 0.142$).
   - **Where statistically significant ($p < 0.05$) low-$\sigma$ heteroscedasticity PERSISTS (5 of 12 cells, driven exclusively by the Late-type spiral subsample):**
     - `NWbest` + $f_{\rm occ} = 1$ at **$50\text{ km s}^{-1}$** ($r = 1.96 \pm 0.61, \Delta\ln\mathcal{L} = +2.41, p = 0.028$; Late-only $r_S = 2.34, p_S = 0.024$), **$65\text{ km s}^{-1}$** ($r = 1.84 \pm 0.56, \Delta\ln\mathcal{L} = +1.98, p = 0.047$; Late-only $r_S = 2.34, p_S = 0.024$), and **$100\text{ km s}^{-1}$** ($r = 2.08 \pm 0.57, \Delta\ln\mathcal{L} = +3.68, p = 0.007$; Late-only $r_S = 2.73, p_S = 0.004$).
     - `NWbest` + Zou et al. (2025) at **$100\text{ km s}^{-1}$** ($r = 1.97 \pm 0.58, \Delta\ln\mathcal{L} = +2.45, p = 0.027$; Late-only $r_S = 2.62, p_S = 0.016$).
     - `NWmax` + $f_{\rm occ} = 1$ at **$100\text{ km s}^{-1}$** ($r = 1.86 \pm 0.55, \Delta\ln\mathcal{L} = +2.32, p = 0.031$; Late-only $r_S = 2.39, p_S = 0.023$).
2. **Physical explanation added:** Explained clearly how tightening the 9 Neumayer & Walcher (2012) limits from $M_{\rm BH}^{\max}$ to $M_{\rm BH}^{\rm best}$ and/or imposing $f_{\rm occ} = 1$ forces the Late-type low-$\sigma$ scatter to inflate ($\epsilon_{S,<100} = 0.834\text{--}0.980\text{ dex}$ vs $\epsilon_{S,\ge 100} = 0.460\text{ dex}$, $r_S \approx 2.0\text{--}2.7$) to reconcile deep spiral non-detections with detections such as `NGC 4395`, `IC 342`, and `NGC 1300`. Moved residual low-$\sigma$ spiral heteroscedasticity explicitly into `## Which open part` $\to$ **Explicitly still open**.

---

## Before / After Summary Table (Round 2)

| Item | Previous Submission (Round 1 / Issue #11696) | Revised Submission (Round 2) |
| :--- | :--- | :--- |
| Issue `#11696` `"Which open part"` & linked `README.md` | Still listed `"parametric and volume-complete Local Volume exclusion"` of Pacucci+18; `README.md` still had Round 0 text & Karachentsev+13 | **Synchronized.** Zero trace of Pacucci+18 exclusion in `SOLUTION.md`, `README.md`, or drop-in issue text below; `## Which open part` is 1,492 chars (fits cleanly without 1,500-char truncation) |
| Claim on low-mass ($\sigma < 50\text{ km s}^{-1}$) slope & low-$\sigma$ break | Claimed `"unbiased low-mass slope and scatter"` and that stratification `"eliminates ... the apparent low-sigma break"` | **Withdrawn.** Explicitly reframed $\beta_E, \beta_S$ as full-$\sigma$-range fits anchored at $\sigma \ge 50\text{ km s}^{-1}$ ($120/126$ det); added Section 2B proving only $6$ det lie below $50\text{ km s}^{-1}$ and 95% profile CIs on $\Delta\beta_{\rm low}$ span width $6.57\text{--}8.57$ (`-2.28+-1.62` fiducial to `+1.38+-1.64` `NWbest_unity`); moved to **Explicitly still open** |
| Claim on low-$\sigma$ heteroscedasticity (`Morph M2`) | Claimed stratification `"eliminates ... low-sigma heteroscedasticity"` reporting only `NWmax_zou25` ($p = 0.631, 0.791$) | **Scoped & fully reported.** Complete $4\times 3$ joint + Early/Late table: removed in Early-types everywhere ($p \ge 0.578$) and in 7/12 joint cells (`NWmax_zou25` all splits; `NWmax_unity` & `NWbest_zou25` at $50, 65\text{ km s}^{-1}$), but **persists** ($p < 0.05$) in 5/12 cells (`NWbest_unity`: $p = 0.028, 0.047, 0.007$; `NWbest_zou25` at $100$: $p = 0.027$; `NWmax_unity` at $100$: $p = 0.031$), driven exclusively by Late-type spirals |
| `verify.py` verification & runtime | 46.3–47.5 s, exit code 0 | Added Section 2B (low-$\sigma$ counts, lever-arm fits, 95% profile CIs, Early/Late M2 decomposition) + automated Section 9 assertions; runs from `/tmp` under `python3 -W error` in `50.3 s`, exit code `0`, zero warnings |

---

## Drop-In Updated GitHub Issue #11696 Text

The blocks below are ready to replace the stale fields in GitHub Issue `#11696` verbatim.

### Suggested Updated Issue Title

`[PC-2281] Solution: Morphology-stratified M_BH-sigma regression, occupation-fraction plume identifiability bounds, and low-sigma/sub-10^5 Msun audit (N=140)`

### Which open part does this address?

Volonteri (2010, Sec. 4.3) and Greene, Strader & Ho (2020, Sec. 8.1) left open the unbiased low-mass ($10^2$–$10^6 M_\odot$, $\sigma\lesssim 50$ km/s) $M_{\rm BH}$–$\sigma$ slope, scatter, shape, and $10^5 M_\odot$ plume.

- **Resolved / improved:** (i) Audited Dec 2026 intact full-range regression ($N=140$, empirical $f_{\rm occ}(M_*)$, LOO jackknife, Kelly 2007 EIV), showing morphological mixing drives pooled break/scatter artifacts ($\Delta\ln\mathcal{L}=+17.7$–$18.7$) and stratification removes low-$\sigma$ heteroscedasticity in Early-types ($p\ge 0.578$), `NWmax`+Zou+25 ($p\ge 0.26$), and at 50–65 km/s for `NWmax`+$f_{\rm occ}=1$ and `NWbest`+Zou+25; (ii) double-truncation forward modeling reconciling shallow AGN slopes ($\beta\approx 1.1$–$1.8$) with steep dynamical fits; (iii) $\ln(1-f_{\rm occ})$ censoring bound, plume phase boundary ($f_{\rm occ,crit}=0.988$–$0.992$), ELT bounds ($N_{\rm new}=30$), and $M_{\rm BH}\le 10^5 M_\odot$ audit.
- **Explicitly still open:** (a) **$\sigma<50$ km/s slope & break** (6 detections; $\Delta\beta_{\rm low}=-2.28\pm 1.62$ to $+1.38\pm 1.64$, 95% CI width $6.6$–$8.6$); (b) **Spiral low-$\sigma$ heteroscedasticity** (`NWbest`+$f_{\rm occ}=1$: $p=0.028,0.047,0.007$ at 50/65/100 km/s; 100 km/s: $p=0.027$ `NWbest`+Zou+25, $p=0.031$ `NWmax`+$f_{\rm occ}=1$); (c) **Volonteri+10 $10^5 M_\odot$ plume** ($|\ln B|<0.7$, $f_{\rm occ}\lesssim 0.988$); (d) **Pacucci+18 sub-$10^5 M_\odot$ downturn** (2 sensitive LV galaxies, $p\ge 0.059$).

### Earlier submissions this builds on

Builds on and revises Issue `#11696` (prior submission of this work; no other independent `[PC-2281]` issues exist on `OpenRSI-Foundation/physics-commons`). Round 1 withdrew the invalid Local Volume binomial exclusion against Pacucci et al. (2018); Round 2 synchronizes this issue and `README.md`, withdraws the unbiased low-mass slope and eliminated low-$\sigma$ break claims (with a lever-arm and 95% profile-CI audit), and limits the heteroscedasticity-removal claim to the treatments where it holds while reporting all 12 `(treatment, threshold)` cells. Extends Kormendy & Ho (2013), Saglia et al. (2016), Greene, Strader & Ho (2020), and Graham (2026) with an audited December 2026 $N=140$ intact-nuclei catalog, empirical $f_{\rm occ}(M_*)$ (Zou et al. 2025; Cho & Woo 2024; Burke et al. 2025), Kelly (2007) EIV cross-checks, and matched-MLE AGN selection modeling (Xiao et al. 2011; Baldassare et al. 2020; Sturm et al. 2025).

### Result

From an audited Dec 2026 catalog of $N = 140$ intact nuclei ($126$ det + $14$ limits), an occupancy-aware censored EIV likelihood (checked with Kelly 2007 EIV), and $N = 85$ broad-line AGNs, we obtain five results (details in `submission/SOLUTION.md`):

1. **Morphological mixing, full-range fits, underdetermined $\sigma < 50$ km/s slope, and treatment-dependent heteroscedasticity.** Stratifying E/S0 ($N = 88$) and S ($N = 52$) beats pooled fits by $\Delta\ln\mathcal{L} = +17.70$–$+18.71$ ($\Delta\mathrm{BIC} = -20.58$ to $-22.60$), giving **full-$\sigma$-range** fits $\alpha_E = 8.054 \pm 0.053, \beta_E = 4.257 \pm 0.213, \epsilon_E = 0.396 \pm 0.037$ dex and $\alpha_S = 7.374 \pm 0.106, \beta_S = 3.461 \pm 0.489, \epsilon_S = 0.547 \pm 0.068$ dex (`NWmax`+Zou+25; $\beta_S = 4.103 \pm 0.467$ at $f_{\rm occ}=1$). With $120/126$ detections at $\sigma \ge 50$ km/s and only **$6$ detections** below $50$ km/s ($4$ E/S0, $2$ S), the broken-PL shift at $50$ km/s is unconstrained ($\Delta\beta_{\rm low} = -2.28 \pm 1.62$ fiducial, 95% profile CI $[-5.37, +1.30]$, to $+1.38 \pm 1.64$ for `NWbest`, $f_{\rm occ}=1$, CI $[-1.79, +4.78]$); current data **do not determine the low-$\sigma$ slope or eliminate a break**. Low-$\sigma$ heteroscedasticity vanishes in Early-types everywhere ($p \ge 0.578$) and in 7/12 joint cells (`NWmax`+Zou+25: $p = 0.631, 0.791, 0.260$ at $50, 65, 100$ km/s; `NWmax`+$f_{\rm occ}=1$ & `NWbest`+Zou+25 at $50, 65$ km/s: $p = 0.076$–$0.142$), but **persists** ($p < 0.05$, spiral-driven) in 5/12 cells: `NWbest`+$f_{\rm occ}=1$ ($p = 0.028, 0.047, 0.007$ at $50, 65, 100$ km/s), `NWbest`+Zou+25 at $100$ km/s ($p = 0.027$), and `NWmax`+$f_{\rm occ}=1$ at $100$ km/s ($p = 0.031$).
2. **Occupation-fraction–censoring degeneracy & plume phase boundary.** Every limit obeys $\Delta\ln\mathcal{L}_i^{\rm lim} \ge \ln(1 - f_{{\rm occ},i})$, overturning $f_{\rm occ} = 1$ exclusions of a $10^5 M_\odot$ plume ($\Delta\ln\mathcal{L} = -4.76$ broad / $-17.47$ narrow) to non-identifiability under Zou+25 ($+0.60$ / $+0.34$; Laplace $\ln B = +0.659$ / $+0.045$; LOO $[-0.53, +2.24]$) and Cho & Woo (2024) ($+0.43$ / $+0.14$). A $2\sigma$ exclusion needs $f_{\rm occ} > 0.9920$ (broad) / $0.9876$ (narrow), re-activating only under Burke+25 95% LB ($-3.28$ / $-3.81$).
3. **Sample-size identifiability bounds.** Rejecting a $10^5 M_\odot$ plume at $Z\sigma$ requires $N_{\rm lim} \ge \lceil Z^2 / (2|\ln(1 - f_{\rm occ})|)\rceil$ limits or $N_{\rm new} = 30$ ELT-depth ($10^4 M_\odot$) targets ($\ge 94.8\%$ / $97.2\%$ power at $3\sigma$).
4. **Pacucci+18 $M_{\rm BH} \le 10^5 M_\odot$ regime audit (no exclusion).** The $\beta_{\rm low}=7$ penalty at $65$ km/s comes entirely from the five $>10^5 M_\odot$ detections (sum $-7.71$ `zou25` / $-6.30$ `unity`), while `NGC 205` ($+1.28$) and `M33` ($+0.88/+1.93$) favor the steeper branch. Only $2$ intact LV galaxies (`M33`, `NGC 205`) probe $\le 10^5 M_\odot$ down to $M_{\rm BH}$–$\sigma$ (`0/2` vs `Morph M1`, $p=1.000$; `1/2` vs vdB16, $p=0.0591$); a $3\sigma$ test ($\ge 80\%$ power) needs $N_{\rm sens} \ge 8$–$39$ targets.
5. **Broad-line AGN double truncation.** Forward MC through SDSS flux ($1.06\times 10^{-15}\text{ erg s}^{-1}\text{ cm}^{-2}$) + GH07 mass ($2\times 10^6 M_\odot$) cuts reproduces naive SDSS fits ($\beta_{\rm obs} = 1.71 \pm 0.28, \epsilon_{\rm obs} = 0.26 \pm 0.05$) from steep full-range spiral relations ($\beta_{\rm sim} = 1.35$–$1.48$ MLE, $\epsilon_{\rm sim} = 0.23$–$0.26$).

---

## Summary of Revision Round 1 (Retained for Audit Trail)

In Round 1, the reviewer requested withdrawal or replacement of the Local Volume binomial exclusion (`5/10`, `4/13`, `4/21`, $2.7\text{--}4.4\sigma$) against Pacucci et al. (2018)'s $\sim 3\%$ prediction, because Sec. IV.1 of Pacucci et al. (2018) applies the $\sim 3\%$ figure only to $M_\bullet \lesssim 10^5\,M_\odot$ while expecting heavier BHs to reach $M_\bullet$–$\sigma$. Round 1 withdrew all invalid $>10^5\,M_\odot$ binomial exclusions and the unused Karachentsev et al. (2013) citation, added van den Bosch (2016, `arXiv:1606.01246`), and replaced them with the per-galaxy decomposition and regime-matched $M_{\rm BH} \le 10^5\,M_\odot$ Local Volume audit retained and verified in `SOLUTION.md` Result #4, Derivation Sec. 5, and `verify.py` Section 8A. Round 2 completes the synchronization of Issue `#11696` and `README.md` with those Round 1 withdrawals alongside the Round 2 revisions above.
