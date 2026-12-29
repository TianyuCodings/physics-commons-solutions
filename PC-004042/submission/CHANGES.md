# Changes Addressing Reviewer Requests on Issue #11766 (PC-004042)

This document details every revision made in `/workspace/submission/PC-004042/SOLUTION.md` and `/workspace/submission/PC-004042/verify.py` relative to the previous submission (`/workspace/files/PC-004042/previous/`) in response to all three numbered reviewer requests on `OpenRSI-Foundation/physics-commons` issue `#11766`.

---

## Request 1: Gate 1 Threshold Test at $\log\Sigma_{\rm crit} = 9.14$ vs $8.45$ and Cut-Sensitivity Analysis

> **Reviewer Request 1:** *"Please test Gate 1 at the threshold you state (`log Sigma_crit = 9.14`) or justify the `8.45` cut on stellar density independently of this sample: with your own density calculation no H I-depleted dwarf reaches `9.14` in stellar density at 1 kpc, and at that value total density inside 0.5 kpc gives 1/9 depleted against 1/15 normal (2/9 against 3/15 with gas); a difference does appear there with a cut of 8.84, the low end of your quoted band, so please report how the result depends on the cut and revise the conclusions accordingly."*

### What Was Wrong Before
- The previous submission stated the theoretical threshold $\log_{10}\Sigma_{\rm crit} = 9.137 \pm 0.30\,{\rm dex}$ (band $[8.84, 9.44]$; Byrne et al. 2023), then evaluated Fisher tests on Bradford et al. (2018)'s isolated sample ($N=9$ H I-depleted vs $N=15$ H I-normal) at a sample-tuned cut of $\log_{10}\Sigma_{*,1\,{\rm kpc}} \ge 8.45$ (`8/9` vs `3/15`, $p = 0.00223$, OR $= 32.0$; Comp/AGN `8/8` vs `3/7`, $p = 0.02564$) without testing the stated `9.14` threshold or deriving `8.45` independently of the sample.
- The previous text did not report that any dwarf with $\log(M_*/M_\odot) \le 9.5$ faces a hard mathematical ceiling $\log_{10}\Sigma_{*,1\,{\rm kpc}} \le \log_{10}(10^{9.5}/\pi) = 9.003 < 9.137$, making `9.14` unattainable in stellar surface density at $1\,{\rm kpc}$.

### What Changed (Before $\to$ After)
- **Withdrew sample-tuned `8.45` as a test of `9.14`:** Removed all claims that `8.45` tests or confirms `9.14` (`## Result`, `## Derivation` Sec. 1.3, `## Verification`, `## Comparison with known results`). Explicitly noted that `8.45` has no independent theoretical derivation from $\Sigma_{\rm crit}$ and showed the algebraic ceiling $\log_{10}\Sigma_{*,1\,{\rm kpc}} \le 9.003 < 9.137$ for all $M_* \le 10^{9.5}\,M_\odot$.
- **Added explicit Gate-1 tests at `9.14`, at band low `8.84` (`8.836`), and across a full threshold sensitivity grid (`8.45` to `9.44`) plus threshold-free rank/KS/AUC tests** (`SOLUTION.md` Sec. 1.3 table, `verify.py` Sec. 1.3):

| Metric / Cut | Previous Submission | Revised Submission (All $N=24$ / Comp+AGN $N=15$) |
|---|---|---|
| Threshold-free compactness (MW / KS / AUC) | Reported MW only (`8.50` vs `7.90`, $p=0.0087$; $0.5\,{\rm kpc}$ `8.93` vs `8.34`, $p=0.0104$) | Full suite: $\Sigma_{*,1\,{\rm kpc}}$ MW $p=0.00870$ ($\log M_*\ge 9.2$: $0.03019$), KS $D=0.733$ ($p=0.00199$), AUC $=0.830$; $\Sigma_{\rm tot,0.5\,{\rm kpc}}$ MW $p=0.01035$ ($0.03604$), KS $D=0.800$ ($p=0.00050$), AUC $=0.822$; $\Sigma_{\rm tot+gas,0.5\,{\rm kpc}}$ MW $p=0.01227$ ($0.04283$), KS $D=0.733$ ($p=0.00199$), AUC $=0.815$ |
| **At fiducial `9.14` (`9.137`)** — $\Sigma_{*,1\,{\rm kpc}}$ | Not reported | **`0/9` vs `0/15`** ($p = 1.0000$) / `0/8` vs `0/7` ($p = 1.0000$) |
| **At fiducial `9.14` (`9.137`)** — $\Sigma_{\rm tot,1\,{\rm kpc}}$ | Not reported | **`0/9` vs `0/15`** ($p = 1.0000$) / `0/8` vs `0/7` ($p = 1.0000$) |
| **At fiducial `9.14` (`9.137`)** — $\Sigma_{\rm tot,0.5\,{\rm kpc}}$ | Not reported | **`1/9` vs `1/15`** ($p = 1.0000$, OR $= 1.75$) / `1/8` vs `1/7` ($p = 1.0000$) |
| **At fiducial `9.14` (`9.137`)** — $\Sigma_{\rm tot+gas,0.5\,{\rm kpc}}$ | Not reported | **`2/9` vs `3/15`** ($p = 1.0000$, OR $= 1.14$) / `2/8` vs `3/7` ($p = 0.6084$) |
| **At band low `8.84` (`8.836`)** — $\Sigma_{*,1\,{\rm kpc}}$ | Not reported | `0/9` vs `1/15` ($p = 1.0000$) / `0/8` vs `1/7` ($p = 0.4667$) |
| **At band low `8.84` (`8.836`)** — $\Sigma_{\rm tot,1\,{\rm kpc}}$ | Not reported | `0/9` vs `1/15` ($p = 1.0000$) / `0/8` vs `1/7` ($p = 0.4667$) |
| **At band low `8.84` (`8.836`)** — $\Sigma_{\rm tot,0.5\,{\rm kpc}}$ | Not reported | **`7/9` vs `3/15`** ($p = 0.01037$, OR $= 14.0$) / `7/8` vs `3/7` ($p = 0.1189$) |
| **At band low `8.84` (`8.836`)** — $\Sigma_{\rm tot+gas,0.5\,{\rm kpc}}$ | Not reported | **`8/9` vs `3/15`** ($p = 0.00223$, OR $= 32.0$) / `8/8` vs `3/7` ($p = 0.02564$) |
| Full sensitivity scan (`8.45`–`9.44`) | Only `8.45` in $\Sigma_{*,1\,{\rm kpc}}$ | Reported at `8.45, 8.60, 8.70, 8.84, 8.90, 9.00, 9.14, 9.44` across all 4 density definitions; significant separation inside $0.5\,{\rm kpc}$ occurs over $[8.60, 8.90]$ (`7/9`–`9/9` vs `3/15`–`4/15`) and disappears above $9.00$ (`4/9` vs `3/15` with gas, $p=0.356$; `2/9` vs `3/15` at `9.14`, $p=1.0$). |
| Forbes et al. (2026) `DFUWS 68`, `258` | Only $1\,{\rm kpc}$ reported (`7.97`, `7.90`) | Reported both $1\,{\rm kpc}$ (`7.97`, `7.90`) and $0.5\,{\rm kpc}$ (`8.04`, `7.96`): $-1.10$ to $-1.24\,{\rm dex}$ below `9.14` and $-0.80$ to $-0.88\,{\rm dex}$ below `8.84`; also corrected environment label to *"low-density environments"* per Forbes et al. (2026). |

- **Revised Gate 1 conclusions (`## Result`, `## Which open part`, `## Derivation` Sec. 1.3 & Sec. 7, `## Comparison with known results`):**
  - Bradford et al. (2018) supports **central compactness as a strong empirical prerequisite** ($+0.6\,{\rm dex}$ excess, AUC $= 0.82$–$0.83$, separation emerging at the lower band boundary `8.84` inside $0.5\,{\rm kpc}$), but **does not confirm a sharp universal threshold at $\log\Sigma_{\rm crit} = 9.14$ on $0.5$–$1\,{\rm kpc}$ SDSS scales**.
  - Explicitly outlined three physically open explanations consistent with the cut dependence: (i) an effective dwarf confinement threshold near the low end of Byrne et al.'s band ($\sim 8.84$, lower $\langle\dot{p}/m_*\rangle$), (ii) sub-$0.5\,{\rm kpc}$ / nuclear-star-cluster confinement unresolved by ground-based SDSS seeing ($\sim 1.4'' \approx 0.55$–$1.1\,{\rm kpc}$ at $D = 85$–$165\,{\rm Mpc}$), or (iii) Bradford et al. (2018)'s own alternative that compact starbursts/shocks rather than AGN drive the H I depletion.

---

## Request 2: Withdrawal/Reformulation of the Causal `M_BH - M_*` Shift from AURIGA Pairs

> **Reviewer Request 2:** *"Please withdraw or reformulate the causal `M_BH-M*` shift from the AURIGA pairs: Arjona-Galvez et al. ran the comparison simulations without black holes, so `M_BH` is not held fixed, and assigning the AGN-run black hole masses to the no-AGN stellar masses only re-expresses the stellar-mass difference (this also affects the later conclusions that use the `+0.13` to `0.30` dex shift)."*

### What Was Wrong Before
- The previous submission claimed that Arjona-Gálvez et al. (2024)'s 12 paired AURIGA dwarfs held *"initial conditions, isolation, SN feedback, and $M_{\rm BH}$ fixed"*, assigned the AGN-run $M_{\rm BH}$ values to the `no-AGN` stellar masses, fitted `no-AGN` vs `AGN` $M_{\rm BH}-M_*$ regressions, and reported a *"purely causal upward shift $\Delta\alpha = +0.1335\,{\rm dex}$ (95% CI $[+0.0900, +0.2000]$, $\Delta\beta = +0.0393$)"*.
- In fact, Arjona-Gálvez et al. (2024, Sec. 2.2) state verbatim that their `no-AGN` control runs were performed ***"without the inclusion of BHs and related AGN feedback"***. Because the control runs contain no BHs, $M_{\rm BH}$ is undefined in the `no-AGN` run, and assigning AGN-run $M_{\rm BH}$ to `no-AGN` $M_*$ does not hold $M_{\rm BH}$ fixed—it only re-expresses the horizontal stellar-mass suppression $\Delta\log M_* = \log(M_{*,\rm AGN}/M_{*,\rm noAGN})$ as a vertical offset along the AGN-run slope.
- That invalid `+0.13` to `+0.30 dex` causal shift was also propagated into `## Result` (items 2a and 2d), `## Which open part`, `## Derivation` (Sec. 5, Sec. 5 simulation table, Sec. 6.1, Sec. 7), `## Verification`, and `## Comparison with known results`.

### What Changed (Before $\to$ After)
- **Completely withdrew the invalid causal `M_BH - M_*` zero-point shift ($\Delta\alpha = +0.1335\,{\rm dex}$, 95% CI $[+0.0900, +0.2000]$, $\Delta\beta = +0.0393$)** everywhere in `SOLUTION.md` and removed the pseudo-paired `noAGN` regression / bootstrap from `verify.py`.
- **Formulated the counterfactual decomposition relative to a physical passive-BH control** (`SOLUTION.md` Sec. 5.1, `## Result`, `verify.py` Sec. 5.1):
  $$\Delta\log M_{\rm BH}\big|_{M_*} = \Delta\log M_{\rm BH} - \beta\,\Delta\log M_*,$$
  where $\Delta\log M_{\rm BH} = \log(M_{\rm BH,AGN}/M_{\rm BH,passive\text{-}BH})$ is BH self-regulation and $-\beta\,\Delta\log M_* > 0$ is host stellar-mass suppression. These two terms act in **opposite directions**.
- **Explicitly stated what AURIGA pairs DO and DO NOT constrain:**
  - **What AURIGA constrains:** Host stellar-mass suppression relative to BH-free runs: mean $\Delta\log M_* = -0.1227\,{\rm dex}$ across $N=12$ (paired mean; $-0.1587\,{\rm dex}$ for the $8$ halos with $M_{\rm BH} > 10^6\,M_\odot$; $-0.0507\,{\rm dex}$ for $M_{\rm BH} < 10^6\,M_\odot$; range $-0.0110$ to $-0.2919\,{\rm dex}$, peaking in `H4`).
  - **Conditional horizontal-only upper bound (strictly IF $\Delta\log M_{\rm BH} = 0$):** Translating $-\Delta\log M_*$ vertically via $-\beta\,\Delta\log M_*$ yields $+0.140\,{\rm dex}$ mean ($+0.181\,{\rm dex}$ for $M_{\rm BH} > 10^6\,M_\odot$, max $+0.332\,{\rm dex}$ in `H4`) along the AGN-run slope $\beta_{\rm AGN} = 1.1384$, or $+0.185\,{\rm dex}$ mean ($+0.240\,{\rm dex}$ for $M_{\rm BH} > 10^6\,M_\odot$, max $+0.441\,{\rm dex}$) along the empirical stripped-controlled Early-type slope $\beta_* = 1.51$. Because BH self-regulation ($\Delta\log M_{\rm BH} \le 0$) is unmeasured in AURIGA, these are **conditional upper bounds on the stellar-suppression term alone, not net causal shifts**.
- **Incorporated true passive-BH control simulations from primary literature (`SOLUTION.md` Sec. 5.1 & simulation table, `literature.md`):**
  - **Koudmani, Sijacki & Smith (2022, Appendix A, `arXiv:2206.11274`):** Directly compared `BondiZ4AccOnly` (accreting BH with AGN feedback turned off) against `BondiZ4` (with AGN feedback on) and found AGN feedback strongly self-regulates the BH (suppressing Eddington ratios from $f_{\rm Edd} \sim 1$ at $t = 5.2\,{\rm Gyr}$ to $\sim 10^{-2}$, i.e., $\Delta\log M_{\rm BH} < 0$) while causing almost no change in host $M_*$ up to $z = 1$.
  - **Shin, Sijacki & Bourne (2026, Sec. 3.4 & Appendix B, `arXiv:2612.26735`):** Directly compared `NoJet` (accreting $10^4\,M_\odot$ IMBH without jet feedback) against `Jet` (Blandford–Znajek jet on) and found jet feedback lowers peak accretion from $f_{\rm Edd} \sim 2\times 10^{-2}$ to a few $\times 10^{-3}$ and reduces circumnuclear-disc gas mass by $\sim 10\times$ ($\Delta\log M_{\rm BH} < 0$) while leaving central stellar mass essentially unchanged over $100\,{\rm Myr}$.
- **Propagated the correction to all downstream sections:**
  - `## Result` (item 2a, 2d), `## Which open part` (item 2), `## Derivation` Sec. 5.1, Sec. 5 comparison table, Sec. 6.1 (item 3 comparing the $+1.21\,{\rm dex}$ empirical Early–Late offset against the *conditional* horizontal-only bound $+0.14$–$+0.44\,{\rm dex}$, i.e., $3$–$7\times$ smaller even if $\Delta\log M_{\rm BH} = 0$, and even smaller when $\Delta\log M_{\rm BH} < 0$), Sec. 7 limitations, `## Verification`, and `## Comparison with known results`.

---

## Request 3: Withdrawal of the Erroneous "96.5% Denominator Sharing" Claim and Direct Audit of Arjona-Gálvez et al. (2024) Fig. 6

> **Reviewer Request 3:** *"Please withdraw or redo the claim that the published correlation is 96.5% denominator sharing: Fig. 6 of Arjona-Galvez et al. relates the ratio of median star formation rates to `M_BH/M*`, whereas your calculation uses the stellar-mass statistic `S = 1 - M*_AGN/M*_noAGN`, which is not the quantity they correlated."*

### What Was Wrong Before
- The previous submission computed $S = 1 - M_{*,\rm AGN}/M_{*,\rm noAGN}$ from Table 1 of Arjona-Gálvez et al. (2024), found $r(S, \log(M_{\rm BH}/M_{*,\rm noAGN})) = +0.0257$ vs $r(S, \log(M_{\rm BH}/M_{*,\rm AGN})) = +0.5344$ with algebraic null $r_{\rm null} = +0.5158$, and erroneously attributed this to Arjona-Gálvez et al.'s published Fig. 6 correlation, claiming *"the published correlation ... is 96.5% algebraic denominator sharing"*.
- Verbatim inspection of Arjona-Gálvez et al. (2024, Sec. 3.3 and Fig. 6 caption) confirms that Fig. 6 actually correlates the **ratio of median star formation rates** $R_{\rm SFR} \equiv \langle\mathrm{SFR}\rangle_{\rm AGN}/\langle\mathrm{SFR}\rangle_{\rm noAGN}$ (median computed over the $t > t_{\rm peak}$ post-activation epoch, NOT $1 - M_{*,\rm AGN}/M_{*,\rm noAGN}$) against $\log_{10}(M_{\rm BH}/M_*)$ (right panel, linear fit `y = -0.58 x - 0.9`) and $\log_{10}(M_{\rm BH}/M_\odot)$ (left panel, linear fit `y = -0.11 x + 1.5`).

### What Changed (Before $\to$ After)
- **Completely withdrew the false "96.5% denominator sharing" claim about Arjona-Gálvez et al. (2024) Fig. 6** across `SOLUTION.md` and `verify.py`.
- **Directly extracted all 12 data points of Fig. 6 from Arjona-Gálvez et al. (2024)'s vector PDF** (`arXiv:2402.00929`, `IMG/SFR_rvir_W350_order.pdf`) and verified the extraction against both printed regression equations in `verify.py` Sec. 5.2:
  - Left panel ($R_{\rm SFR}$ vs $\log_{10}(M_{\rm BH}/M_\odot)$): reproduced `y = -0.1136 x + 1.4881` vs printed `y = -0.11 x + 1.5` ($r = -0.4899$, $p = 0.1060$, $\rho = -0.6084$, $p = 0.0358$).
  - Right panel ($R_{\rm SFR}$ vs $\log_{10}(M_{\rm BH}/M_*)_{\rm Fig6}$): reproduced `y = -0.5830 x - 0.8914` vs printed `y = -0.58 x - 0.9` ($r = -0.9162$, $p = 2.8\times 10^{-5}$, $\rho = -0.9301$, $p = 1.2\times 10^{-5}$).
- **Re-performed the correlation and denominator-sharing audit on the ACTUAL Fig. 6 variable $R_{\rm SFR}$** (`SOLUTION.md` Sec. 5.2, `verify.py` Sec. 5.2):

| Test on Arjona-Gálvez et al. (2024) ($N=12$) | Previous Submission (wrong variable $S = 1 - M_{*,\rm AGN}/M_{*,\rm noAGN}$) | Revised Submission (actual Fig. 6 variable $R_{\rm SFR} = \langle{\rm SFR}\rangle_{\rm AGN}/\langle{\rm SFR}\rangle_{\rm noAGN}$) |
|---|---|---|
| Post-feedback $\log_{10}(M_{\rm BH}/M_{*,\rm AGN})$ (Table 1) | $r = +0.5344$ ($p = 0.0734$) | **$r = -0.8693$ ($p = 0.00024$)**, $\rho = -0.8951$ ($p = 8.4\times 10^{-5}$) |
| Post-feedback $\log_{10}(M_{\rm BH}/M_*)_{\rm Fig6}$ (plotted) | Not tested | **$r = -0.9162$ ($p = 2.8\times 10^{-5}$)**, $\rho = -0.9301$ ($p = 1.2\times 10^{-5}$) |
| **Pre-feedback $\log_{10}(M_{\rm BH}/M_{*,\rm noAGN})$ (Table 1)** | $r = +0.0257$ ($p = 0.9367$, null) | **$r = -0.6205$ ($p = 0.0313$)**, $\rho = -0.6014$ ($p = 0.0386$) — **physically real!** |
| Non-circular $\log_{10}(M_{\rm BH}/M_{200,\rm noAGN})$ | Not tested | **$r = -0.6617$ ($p = 0.0191$)**, $\rho = -0.7692$ ($p = 0.0035$) |
| Non-circular $\log_{10}\Psi = \log_{10}(E_{\rm AGN}/E_{\rm bind,noAGN})$ | $r(S,\Psi) = +0.4975$ | **$r = -0.7369$ ($p = 0.0063$)**, $\rho = -0.7832$ ($p = 0.0026$) |
| Exact covariance share ($\mathrm{Cov}(R_{\rm SFR}, u_1) = \mathrm{Cov}(R_{\rm SFR}, u_0) + \mathrm{Cov}(R_{\rm SFR}, \delta u)$) | Claimed `96.5%` denominator sharing on Fig. 6 | **60.7% genuine pre-feedback $u_0$** + **39.3% correlated post-feedback $M_*$ shrinkage** ($r(R_{\rm SFR}, \delta u) = -0.6639, p = 0.0186$, amplifying $|r|$ from $0.621$ to $0.869$) |

- **Clarified the separate diagnostic behavior of integrated $S$:** Kept $S = 1 - M_{*,\rm AGN}/M_{*,\rm noAGN}$ strictly as a separate, clearly labeled cumulative stellar-mass diagnostic (never attributed to Fig. 6), explaining *why* $S$ behaves differently from $R_{\rm SFR}$ ($r(S, u_0) = +0.0257$ vs $r(R_{\rm SFR}, u_0) = -0.6205$): in the most massive halos (`H0`–`H3`), central gas re-cools after early suppression, decoupling $z=0$ integrated $M_*$ ratios from the median post-activation SFR ratio $R_{\rm SFR}$.

---

## Additional Verification & Hygiene Updates

- **Source hygiene:** Removed 8 uncited entries from `## Sources` (`Reines & Volonteri 2015`, `Penny et al. 2018`, `Koudmani et al. 2019`, `Manzano-King et al. 2019`, `Dickey et al. 2021`, `Davis et al. 2022`, `Mezcua et al. 2024`, `Kaviraj et al. 2025`) and added the 3 newly cited primary sources inspected locally (`Dubois et al. 2015` `arXiv:1504.00018`, `Barai & de Gouveia Dal Pino 2019` `arXiv:1807.04768`, `Greene & Ho 2007` `arXiv:0707.2617`), giving a 1-to-1 match across all 32 opened and cited sources (`37 - 8 + 3 = 32`).
- **Tone & precision:** Softened overstated wording (removed `"unequivocally"`, `"prove"` / `"proving"` for empirical inferences, and `"strictly"` where empirical).
- **Offline verification:** Re-verified `/workspace/submission/PC-004042/verify.py` from `/tmp` with Python 3 stdlib + `numpy` + `scipy` only (zero network calls, runtime `~32 s`, exit code `0`, all assertions passing).
