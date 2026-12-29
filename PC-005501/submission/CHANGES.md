# Revision Changes Addressing Physics Commons Issue #11809 (`pc-intake:revision-1`)

This revision addresses all three reviewer requests raised on Physics Commons Issue `#11809` (2026-12-29), updates `SOLUTION.md` and `verify.py` throughout so every headline, table, derivation, verification check, and comparison aligns with the revised scope, and corrects citation metadata and prior Physics Commons issue tracking.

---

## Reviewer Request 1: Baryonic Feedback Alone & Assembly-Bias Dominance

> *"1. Please revise the claims that baryonic feedback alone fails and that assembly bias is the dominant term, because your joint fit with only the Illustris baryon template gives chi2 = 56.89 for 55 degrees of freedom (p about 0.40) and the kSZ template gives 66.70 (p about 0.13), so only the f_conc template is clearly rejected."*

### What Changed
- **Withdrawn claims:** Removed all statements claiming that "baryonic feedback alone fails at *Planck* 2018" and that "galaxy assembly bias is the dominant astrophysical term" from `Result`, `Derivation`, `Verification`, and `Comparison with known results`.
- **New complete single-mechanism template audit (`SOLUTION.md` Table 3; `verify.py` `run_single_template_suite`):** Reported exact $\chi^2$, $\mathrm{dof}$, and $p$-values for all 7 single templates (`TNG`, `f_conc`, `kSZ`, `Illustris`, `AbacusHOD`, `BOSS-TNG AB`, `BOSS-TNG GF`) across Joint ($N=56$), DECADE LOWZ ($N=36$), CMASS C2 HOD ($N=20$), CMASS C2 PAC ($N=20$), and SDSS LOWZ ($N=36$), at **both** fixed physical amplitude ($\alpha = 1$, $\mathrm{dof} = N$) and free amplitude ($\mathrm{dof} = N - 1$):

| Single Template (Joint $N=56$, *Planck* 2018) | Fixed $\alpha = 1$ ($\mathrm{dof}=56$) | Free $\alpha$ conditional ($\mathrm{dof}=55$) | Old Claim vs. New Finding |
|:---|:---:|:---:|:---|
| `TNG` (IllustrisTNG) | $113.52/56$ ($p=8.72\times 10^{-6}$) | $106.48/55$ ($p=3.89\times 10^{-5}$, $\alpha=2.68$) | Newly reported; **clearly rejected** |
| `f_conc` ($0.84$) | $104.58/56$ ($p=8.92\times 10^{-5}$) | $95.72/55$ ($p=5.54\times 10^{-4}$, $\alpha=2.25$) | **Clearly rejected** (only compact/weak baryons fail) |
| `kSZ` (ACT DR5) | $78.04/56$ ($p=0.0274$) | **$66.70/55$ ($p=0.134$, $\alpha=1.80$)** | Old: "fails" $\to$ New: **NOT rejected** in free-$\alpha$ goodness-of-fit ($p=0.134$); mild tension at $\alpha=1$ ($p=0.0274$) |
| `Illustris` (strong AGN) | **$67.57/56$ ($p=0.138$)** | **$56.89/55$ ($p=0.404$, $\alpha=1.66$)** | Old: omitted from failure verdict $\to$ New: **NOT rejected** even at fixed $\alpha=1$ ($p=0.138$) and acceptable free ($p=0.404$) |
| `AbacusHOD` AB | $79.69/56$ ($p=0.0205$) | $55.60/55$ ($p=0.452$, $\alpha=2.45$) | At fixed $\alpha=1$, *worse* than `Illustris` ($67.57$) and `kSZ` ($78.04$); matches `Illustris` only after unverified $2.45\times$ rescaling |
| `BOSS-TNG AB` | $51.79/56$ ($p=0.635$) | $44.18/55$ ($p=0.852$, $\alpha=1.45$) | Outperforms compact templates due to **extended radial reach** ($3\text{--}13\,h^{-1}\mathrm{Mpc}$) |
| `BOSS-TNG GF` | $46.97/56$ ($p=0.800$) | $42.92/55$ ($p=0.882$, $\alpha=1.29$) | Acceptable at both fixed $\alpha=1$ and free $\alpha$ |

- **Collinearity & non-dominance demonstrated explicitly:** Highlighted that in the two-template conditional fit `Illustris + AbacusHOD`, both templates contribute comparably ($\alpha_{\rm bar} = 0.78 \pm 0.50$, $\alpha_{\rm AB} = 1.41 \pm 0.73$, $\chi^2 = 53.16/54$, $p = 0.507$) with strong collinearity $r(\alpha_{\rm bar}, \alpha_{\rm AB}) = -0.91$ (and $-0.92$ for `kSZ + AbacusHOD`). Updated `verify.py` assertions to check `s1_joint['Illustris']['pf'] > 0.38`, `s1_joint['Illustris']['p1'] > 0.12`, `s1_joint['kSZ']['pf'] > 0.12`, `s1_joint['fconc']['pf'] < 0.001`, and `s1_joint['Illustris']['c1'] < s1_joint['kSZ']['c1'] < s1_joint['Abacus']['c1']`.

---

## Reviewer Request 2: Conditional Template Test Framing & Fixed-Amplitude Benchmark

> *"2. The Question 2 fits rescale Delta Sigma templates by free amplitudes (up to 2.45 for AbacusHOD assembly bias in the joint fit and 3.15 for LOWZ alone) with no projected clustering or abundance data, so please either refit clustering, abundance and lensing jointly or present the chi2 values, Bayes factors and S8 results as a conditional template test that is not shown to remain consistent with clustering."*

### What Changed
- **Explicit scope narrowing across `Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, and `Comparison`:** Every Question 2 $\chi^2$ value, AICc/BIC score, marginalized $S_8$ posterior, and Bayes factor $\ln B_{S_8/{\rm P18}}$ is now explicitly presented as a **conditional lensing-only template test** holding the clustering-calibrated *Planck* 2018 baseline $\Delta\Sigma_{\rm pred}^{\rm P18}(r_p)$ fixed without refitting projected clustering $w_p(r_p)$ or galaxy abundance $n_g$.
- **Explicit caveat on unverified rescaling:** Flagged explicitly in text and `verify.py` output that rescaling template amplitudes away from unity (e.g., $\alpha_{\rm AB} = 2.45 \pm 0.30$ in the joint fit and $3.15 \pm 0.41$ in LOWZ alone for `AbacusHOD`, $\alpha_{\rm bar} = 1.66\text{--}2.68$, and $\sigma_\alpha = 1$ marginalization tails) is **not shown to remain consistent with projected clustering $w_p(r_p)$ or galaxy abundance $n_g$**, and contrasted this directly with Lange et al. (2023)'s 39-box Aemulus joint clustering+abundance+lensing analysis (Section 5.1) and Contreras et al. (2023)'s SHAMe joint fit.
- **Added fixed-amplitude ($\alpha = 1$, $\sigma_\alpha = 0$) and prior-width sweep ($\sigma_\alpha \in \{0.0, 0.3, 0.5, 1.0\}$) benchmarks (`SOLUTION.md` Tables 3–4; `verify.py` `eval_marg_prior_width`):**

| Joint ($N=56$) Template Pair | Fixed $(1,1)$ ($\sigma_\alpha = 0.0$): $S_8$, $p_{\rm P18}$, $\ln B$ | $\sigma_\alpha = 0.5$: $S_8$, $\ln B$ | Wide prior ($\sigma_\alpha = 1.0$, old): $S_8$, $\ln B$ |
|:---|:---:|:---:|:---:|
| `f_conc + AbacusHOD` | $0.757 \pm 0.015$, $p=0.078$, $\ln B = +11.82$ | $0.748 \pm 0.018$, $+8.38$ | $0.744 \pm 0.021$, $+6.56$ |
| `TNG + AbacusHOD` | $0.752 \pm 0.015$, $p=0.040$, $\ln B = +13.83$ | $0.747 \pm 0.019$, $+8.41$ | $0.746 \pm 0.022$, $+6.08$ |
| `kSZ + AbacusHOD` | $0.776 \pm 0.015$, $p=0.344$, $\ln B = +4.98$ | $0.756 \pm 0.019$, $+6.59$ | $0.747 \pm 0.021$, $+6.70$ |
| `Illustris + AbacusHOD` | $0.786 \pm 0.015$, $p=0.570$, $\ln B = +2.66$ | $0.762 \pm 0.019$, $+4.94$ | $0.753 \pm 0.021$, $+5.73$ |
| `kSZ + BOSS-TNG AB` | **$0.815 \pm 0.016$, $p=0.693$, $\ln B = -1.45$** | $0.772 \pm 0.026$, $+1.09$ | $0.759 \pm 0.032$, $+1.21$ |
| `Illustris + BOSS-TNG AB` | **$0.825 \pm 0.016$, $p=0.725$, $\ln B = -1.90$** | $0.774 \pm 0.025$, $+0.99$ | $0.755 \pm 0.030$, $+1.66$ |
| `f_conc + BOSS-TNG GF` | **$0.808 \pm 0.016$, $p=0.875$, $\ln B = -0.84$** | $0.785 \pm 0.029$, $-0.14$ | $0.780 \pm 0.033$, $-0.02$ |
| `kSZ + BOSS-TNG GF` | **$0.829 \pm 0.016$, $p=0.765$, $\ln B = -1.97$** | $0.781 \pm 0.028$, $+0.14$ | $0.769 \pm 0.034$, $+0.44$ |

- Even at $\alpha = 1$, transferring CMASS-derived `BOSS-TNG`, `kSZ`, and `Illustris` templates to LOWZ is explicitly noted as a conditional transfer approximation.

---

## Reviewer Request 3: DECADE vs. SDSS Footprint & Systematic-Included Tension

> *"3. Please withdraw the statement that differencing on identical LOWZ lenses proves SDSS is systematically low, because the DECADE sources cover only part of BOSS (Northern Galactic Cap, outside DES, Dec below about 33 degrees) and the large-scale difference is 2.3 sigma once your assumed systematics are included."*

### What Changed
- **Withdrawn claim:** Completely removed every assertion that differencing DECADE minus SDSS "on the same/identical LOWZ lenses proves SDSS is systematically low" from `Result`, `Derivation`, `Verification`, and `Comparison with known results`.
- **Exact DECADE footprint documented from primary source:** Directly opened and cited Anbajagane et al. (2025, `arXiv:2502.17674`), specifying that the DECADE NGC cosmology shape catalog covers **$5{,}412\,\mathrm{deg}^2$ in the Northern Galactic Cap ($b > 10^\circ$), outside the DES footprint, and truncated at $\mathrm{Dec.} \lesssim 33^\circ$** due to the Blanco telescope's southern-hemisphere latitude—hence covering only a **partial-footprint subset** of the full BOSS DR12 LOWZ NGC catalog ($\mathrm{Dec.}$ extending to $\sim 68^\circ$) lensed by SDSS in Lange et al. (2021).
- **Exact systematic-included large-scale tension reported and asserted (`verify.py` Section 1 & 5):**

| LOWZ Mass Estimator | Old Headline Framing | Revised Partial-Footprint Comparison ($[5, 63]\,h^{-1}\mathrm{Mpc}$) |
|:---|:---|:---|
| **Legacy** ($\rho_{\rm CV}=0$) | "proves SDSS is systematically low" ($+4.0\sigma$ stat; $+2.3\sigma$ tot) | $\Delta R_{\rm LS} = +0.184 \pm 0.046$ stat ($+4.02\sigma$) / **$+0.184 \pm 0.079$ tot ($+2.31\sigma$)** — moderate partial-footprint tension, **not proof of SDSS systematics** |
| **Legacy** ($\rho_{\rm CV}=0.5$) | Not reported for difference | $\Delta R_{\rm LS} = +0.179 \pm 0.059$ stat ($+3.03\sigma$) / **$+0.179 \pm 0.088$ tot ($+2.04\sigma$)** |
| **Wisconsin** ($\rho_{\rm CV}=0$) | "$+3.4\sigma$ stat" | $\Delta R_{\rm LS} = +0.154 \pm 0.045$ stat ($+3.42\sigma$) / **$+0.154 \pm 0.079$ tot ($+1.95\sigma$)** ($+1.78\sigma$ at $\rho_{\rm CV}=0.5$) |
| **Granada** ($\rho_{\rm CV}=0$) | "$+3.4\sigma$ stat" | $\Delta R_{\rm LS} = +0.156 \pm 0.045$ stat ($+3.45\sigma$) / **$+0.156 \pm 0.079$ tot ($+1.97\sigma$)** ($+1.72\sigma$ at $\rho_{\rm CV}=0.5$) |

- Explicitly noted that separating SDSS systematics from partial-footprint cosmic variance requires a footprint-matched lens catalog and overlap cross-covariance. Added exact Sherman–Morrison invariance check and assertions confirming $2.2 < z_{\rm tot}^{\rm legacy} < 2.4$ ($+2.31\sigma$) and $z_{\rm tot} < 2.15$ for $\rho_{\rm CV}=0.5$, Wisconsin, and Granada.

---

## Additional Cleanups & Hygiene Fixes
1. **Prior Physics Commons issues updated:** Replaced the stale statement "returned zero earlier submissions" in `Comparison with known results` with accurate documentation of both Issue `#8234` (closed challenge on `arXiv:2202.07440` and `arXiv:2203.11306`) and Issue `#11809` (initial version of this solution revised here).
2. **CMASS C2 HSC–DES/KiDS overlap caveat added:** Explicitly noted in `Derivation` Sec. 1 that HSC Y1 partially overlaps KiDS-1000 and DES Y3, so DES+KiDS (12 bins) and HSC (8 bins) are reported separately alongside the block-diagonal combined 20-bin fit.
3. **Exact verified bibliography:** Verified all 20 cited sources directly against downloaded arXiv metadata, adding Anbajagane et al. (2025, `arXiv:2502.17674`) and fixing exact arXiv titles/author orders for `2011.02377`, `2211.01744`, `2305.09637`, `2410.19905`, `2502.09404`, and `2508.05746`.
4. **Verification script:** `cd /tmp && python3 -W error verify.py` exits `0` in ~45 s with zero warnings and no external file or network dependencies.
