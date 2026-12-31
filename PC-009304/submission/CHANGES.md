# Revision Log for PC-009304 (Issue #15203)

This document details every change made to `SOLUTION.md` and `verify.py` in response to both reviewer requests on Issue `#15203`.

---

## Reviewer Request 1

> **Verbatim request:** *"1. Please restate the rejection of flat persistence (Result items 2-3 and Comparison item 1) with the uncertainties of the bright-sample anchor, UV luminosity function and emissivity propagated, or withdraw it: your own bound `R_fb <= 1.20` (`+2 sigma`, `z = 6.0`) allows flat persistence, the `0.10-0.19 dex` anchor shift that restores it is comparable to the `0.09 dex` `1 sigma` error on `n_ion(6)` in Giovinazzo et al. Table 2, and that table gives `x_HI(6) = 0.00 (+0.14)` for their flat model, above your `0.05` floor."*

### Resolution: **Withdrawn the rejection of flat persistence and added full joint error propagation**

We explicitly **withdraw** the previous claim that observations reject flat persistence ($\gamma = 0$, $\mathcal{R}_{\rm fb} = 1$) across Result items 2–3, Derivation Sections 1–3 & 5, Verification, and Comparison item 1, and replace it with full joint propagation of bright-sample anchor, UVLF, Ly$\alpha$-forest emissivity, and reionization-history uncertainties.

### Old vs. New Results (Point-by-Point)

1. **Giovinazzo et al. (2026b) Table 2 Error-Band Replication (Derivation Sec. 1 & `verify.py` Sec. 1):**
   - *Old:* Replicated central values $x_{\rm HI}(6\text{--}10) = (0.00, 0.51, 0.76, 0.88, 0.94)$ only, ignoring Table 2's $\pm 0.09\,\mathrm{dex}$ ($z=5\text{--}8$) to $\pm 0.35\,\mathrm{dex}$ ($z=15$) error bars.
   - *New:* Replicates both central values AND Table 2 $\pm 1\sigma$ uncertainty bands ($M_{\rm lim} = -13$, $C = 3$): $x_{\rm HI}(6) = 0.00^{+0.12}_{-0.00}$ (Planck 2018) / $0.00^{+0.11}_{-0.00}$ (G26 cosmo) vs. published $0.00^{+0.14}_{-0.00}$, confirming that Giovinazzo et al.'s flat model already exceeds $x_{\rm HI}(6) = 0.05$ within $1\sigma$ ($P(x_{\rm HI}(6) \ge 0.05) = 27.5\%$ at `C3`, $20.1\text{--}30.0\%$ across all four RHD clumping models).

2. **Pillar 1A Clumping-Independent Ly$\alpha$-Forest Bounds (`Result` item 2, `Table 1A-1`, `Table 1A-2`, `verify.py` Sec. 2):**
   - *Old:* Fixed $\log_{10}\Xi_{\rm bright} = 24.63$ and fixed UVLF ($\sigma_{\rm mod} = 0$); reported `G23` $z=6.0$ (`none`, $M_{\rm lim}=-12$) $\mathcal{R}_{\rm fb} \le 0.33$ (med), $\le 0.76$ ($+1\sigma$), $\le 1.20$ ($+2\sigma$), and overclaimed violation of Gaikwad et al. (2023) in Comparison item 1.
   - *New:* Deterministic $N = 200{,}000$ Monte Carlo + analytic log-space quadrature propagating emissivity errors jointly with bright-anchor + UVLF errors (`0.09 dex` Giovinazzo+26b Table 2; `0.103 dex` adding $0.05\,\mathrm{dex}$ H$\alpha$/SED systematic; `0.135 dex` adding $0.10\,\mathrm{dex}$ systematic; plus explicit decomposed $\sigma_\alpha = 0.08$, $\sigma_{\rm br} = 0.04$, $\sigma_{\rm anc} = 0.03\,\mathrm{dex}$):

   | Quantity (`G23` $z=6.0$, `none`, $M_{\rm lim}=-12$) | Old (fixed $\rho_{\rm UV}, \Xi_{\rm br}$) | New (`G26 Tab2 0.09 dex`) | New (`+0.05 dex Ha/SED`) | New (Decomposed $\alpha$+norm+anc) |
   |:---|---:|---:|---:|---:|
   | $\mathcal{R}_{\rm fb}$ median / $84\%$ ($+1\sigma$) | $+0.33 / +0.76$ | $+0.35 / +0.82$ | $+0.35 / +0.84$ | $+0.34 / +0.81$ |
   | $\mathcal{R}_{\rm fb}$ $95\%$ UL / $97.7\%$ ($+2\sigma$) | $+1.04 / +1.20$ | $+1.20 / +1.44$ | $+1.25 / +1.51$ | $+1.24 / +1.52$ |
   | $P(\mathcal{R}_{\rm fb} \ge 1)$ / $Z_{\rm flat}$ | $6.14\%$ ($1.54\sigma$) | $9.45\%$ ($1.31\sigma$) | $10.29\%$ ($1.27\sigma$) | $9.53\%$ ($1.31\sigma$) |

   - Analytic log-space cross-check at $z=6.0$: $Z = 1.02\sigma$ ($M_{\rm lim}=-13$) and $1.26\sigma$ ($M_{\rm lim}=-12$). Flat persistence is **not rejected**; instead, **strong faint-end brightening ($\mathcal{R}_{\rm fb} \gtrsim 1.5\text{--}1.8$)** is ruled out at $> 2\sigma$ independently of clumping.

3. **Pillar 1B Reionization-History Slope Bounds (`Result` item 3, `Tables 1B-1` to `1B-3`, `verify.py` Sec. 3):**
   - *Old:* Claimed *"Conditional rejection of flat persistence"*, quoting fixed-$u=0$ boundaries $\gamma_{\max}(x_6 \ge 0.05) = -0.074\text{ to }-0.055$ (`G26`) and $-0.115\text{ to }-0.092$ (`B21+A26+C26`) and unpropagated $\Delta\chi^2(\gamma=0) = 13.5\text{--}14.6$ under RHD clumping.
   - *New:* Joint 11-observable profile likelihood + Bayesian marginalization over Giovinazzo+26b Table 2 $\sigma(z)$ (cross-checked by an independent 2D $(\sigma_\alpha, \sigma_{\rm br+anc})$ nuisance sweep) and direct $N = 5{,}000$ Monte Carlo for $\gamma = 0$:

   | Model / Clumping (`G26` DPL, `none`) | Old $\gamma_{\max}(x_6, u=0)$ | New $\gamma_{\max}(x_6, u=-2\sigma)$ | Old $\Delta\chi^2(0\mid u=0)$ | New $\Delta\chi^2_{\rm prof}(0)$ [$Z$] (`+0.00`) | New $\Delta\chi^2_{\rm prof}(0)$ [$Z$] (`+0.05 Ha/SED`) | New $P(x_6 \ge 0.05 \mid \gamma=0)$ |
   |:---|---:|---:|---:|:---|:---|---:|
   | $M_{\rm lim}=-13$, `LUMINA` | $-0.052$ | — | $10.86$ | $2.39$ [$1.55\sigma$] | — | $20.1\%$ |
   | $M_{\rm lim}=-13$, `C3` | $-0.036$ | — | $10.07$ | $1.61$ [$1.27\sigma$] | — | $27.5\%$ |
   | $M_{\rm lim}=-12$, `LUMINA` | $-0.074$ | $+0.024$ | $14.55$ | $4.40$ [$2.10\sigma$] | $3.21$ [$1.79\sigma$] | $7.9\%$ |
   | $M_{\rm lim}=-12$, `Madau24` | $-0.067$ | $+0.029$ | $14.45$ | $3.78$ [$1.94\sigma$] | $2.68$ [$1.64\sigma$] | $9.7\%$ |
   | $M_{\rm lim}=-12$, `C3` | $-0.060$ | $+0.033$ | $13.51$ | $3.30$ [$1.82\sigma$] | $2.34$ [$1.53\sigma$] | $11.8\%$ |
   | $M_{\rm lim}=-12$, `THESAN1` | $-0.055$ | $+0.036$ | $13.84$ | $3.15$ [$1.77\sigma$] | $2.20$ [$1.48\sigma$] | $13.6\%$ |
   | $M_{\rm lim}=-12$, `C6.2` | $+0.008$ | $+0.081$ | $7.40$ | $0.10$ [$0.32\sigma$] | $0.00$ [$0.00\sigma$] | $56.9\%$ |
   | $M_{\rm lim}=-12$, `C12` | $+0.074$ | $+0.133$ | $8.93$ | $2.72$ [$1.65\sigma$] | $2.36$ [$1.53\sigma$] | $97.5\%$ |

   - Critical anchor shifts needed to restore flat persistence at $x_{\rm HI}(6) = 0.05$ (`G26` $0.10\text{--}0.13\,\mathrm{dex}$) are explicitly expressed as $1.14\text{--}1.48\sigma$ of Table 2's $0.09\,\mathrm{dex}$ error ($1.79\text{--}2.14\sigma$ for `B21+A26+C26`).
   - Propagated upper bounds still firmly rule out **steep faint-end brightening**: at $-2\sigma$, $\gamma \le +0.024\text{ to }+0.036$ under RHD clumping, $\le +0.081$ at `C6.2`, and $\le +0.133$ even at `C12` ($\tau_{\rm CMB} \le 0.0690$ gives $\le +0.205\text{ to }+0.220$ under RHD clumping and $\le +0.288$ at `C12`).
   - Propagated lower bounds at `C6.2` relax from $\gamma \ge -0.161$ ($u=0$) to $-0.969$ ($u=+2\sigma$), so we also temper the previous `C6.2` exclusion of `THESAN-ZOOM`/`JWST-RF` (now reporting $\chi^2_{\rm prof} = 26.9\text{--}31.8$ at `C6.2` vs. strong exclusion $\chi^2_{\rm prof} = 53.1\text{--}60.6$ and $\gamma_{\min} = -0.196$ at `C12`).

4. **Pillar 3 Model Table (`Table 3-2` & `verify.py` Sec. 5):**
   - Added UVLF+anchor profile $\chi^2_{\rm prof}$ alongside fixed $\chi^2_0$: `G26 flat (24.63)` drops from $\chi^2_0 = 23.23/23.02$ to $\chi^2_{\rm prof} = 13.00/12.67$ under `LUMINA`/`C3` (viable within $\sim 2\sigma$), whereas `Wu+25 Model 2` remains strongly excluded ($\chi^2_{\rm prof} = 26.3\text{--}34.1$ even after a $-3.5\text{ to }-4.7\sigma$ normalization shift).

---

## Reviewer Request 2

> **Verbatim request:** *"2. Please withdraw or re-derive the covariance bound in Section 4A and the conclusions that use it: Summerfield et al.'s `0.829` and `0.628 dex` are mean 16th-84th percentile half-widths, not standard deviations, so the variance identity gives no distribution-free bound (independent `X = +/-0.5` and `Y = -1, 0, +1` with probabilities `0.2, 0.6, 0.2` give a smaller half-width for `X+Y` than for `Y` at zero covariance)."*

### Resolution: **Completely withdrawn the Section 4A covariance bound and all downstream conclusions**

1. **Section 4A (`SOLUTION.md` & `verify.py` Sec. 4A):**
   - *Old:* Treated Summerfield et al. (2026, Fig. 1 & Sec. 3.1) `0.829` and `0.628 dex` as conditional standard deviations to claim a distribution-free finite-variance bound $\mathrm{Cov}(\log_{10}\xi_{\rm ion}^{\rm obs}, \log_{10} f_{\rm esc} \mid M_{\rm UV,obs}) \le -0.1464\,\mathrm{dex}^2$ and bivariate lognormal suppression $\le 0.460\times$ ($-0.337\,\mathrm{dex}$; $0.288\text{--}0.362\times$ for $\sigma_\xi = 0.30\text{--}0.42\,\mathrm{dex}$), contrasted against Giovinazzo et al. (2026b)'s $+0.180\,\mathrm{dex}$ offset.
   - *New:* **Withdrawn completely.** Verified directly in `2606.14671/reionisation_paper.tex` (Fig. 1 caption & Sec. 3.1) that `0.829` and `0.628 dex` are bin-averaged 16th--84th percentile half-widths across heteroscedastic $M_{\rm UV}$ bins, not standard deviations. Verified in `verify.py` three exact counterexamples proving no distribution-free covariance bound follows from $h_{68}(X+Y) < h_{68}(Y)$:
     - *Discrete zero-covariance:* independent $X \in \{-0.5, +0.5\}$ ($0.5, 0.5$) and $Y \in \{-1, 0, +1\}$ ($0.2, 0.6, 0.2$) give $\mathrm{Cov}(X,Y) = 0$, $\mathrm{Var}(Y) = 0.40 < \mathrm{Var}(X+Y) = 0.65$, yet $h_{68}(X+Y) = 0.5000 < h_{68}(Y) = 1.0000$.
     - *Smooth continuous zero-covariance:* Gaussian-mixture smoothing ($\varepsilon = 0.02$, unique quantiles under all conventions) gives $\mathrm{Cov}(X,Y) = 0$ identically, yet $h_{68}(X+Y) = 0.5293 < h_{68}(Y) = 0.9832$.
     - *Smooth continuous strictly positive covariance:* adding a shared Gaussian component ($c = 0.10$) yields $\mathrm{Cov}(X,Y) = +0.0100 > 0$, yet $h_{68}(X+Y) = 0.6302 < h_{68}(Y) = 0.7578$.
   - Also notes the heteroscedastic bin-averaging obstruction ($(\frac{1}{K}\sum_k \sigma_k)^2 \le \frac{1}{K}\sum_k \sigma_k^2$), quarantines the Gaussian-only remark clearly as an untested parametric assumption (not a bound), and cites Summerfield et al.'s direct physical evidence of burst-delay decoupling (strict negative correlation of $f_{\rm esc}$ with $\mathrm{SFR}_{10}/\mathrm{SFR}_{100}$ and $\Delta\mathrm{MS}_{10}$ in Sec. 3.4.1–3.4.2).

2. **Downstream removals (`Result` item 4, `Pillar 3` Tables 3-1 & 3-2, `Verification`, `Comparison` items 3 & 4, `verify.py` Sec. 4A & 5):**
   - Removed the `Jecmen+26 SDPL + Cov (-0.337 dex)` model row from Tables 3-1 and 3-2 and from `verify.py` Section 5.
   - Removed Pillar 3 Diagnostic #2 and Comparison item 4's claim that Jecmen et al.'s model fails catastrophically ($\chi^2 > 308$) under `-0.337 dex` `THESAN-ZOOM` covariance suppression.
   - Removed the claimed covariance inequality and `-0.337 dex` suppression factor from Result item 4, Verification, and Comparison item 3.

---

## Minor Editorial / Citation Fixes Caught During Source Re-Audit

- Fixed Saxena et al. (2024, arXiv:2306.04536) table reference from "Tables 2--3" to **Tables 2 & 4** (Table 3 lists Ly$\alpha$ fluxes; Table 4 lists $\xi_{\rm ion}$ and $f_{\rm esc}$) and tightened the `verify.py` assertion on ID 13607's arithmetic-mean share to match the exact value `74.24%`.
- Fixed Bouwens et al. (2021, arXiv:2102.07775) Schechter parameter table reference from "Table 4" to **Table 5** (Table 4 lists stepwise SWML bins; Table 5 lists Schechter fits).
- Fixed seven section/table/figure label references verified directly against raw arXiv LaTeX sources during final referee audit: Giovinazzo et al. (2026b) `Fig. 6` $\to$ **`Fig. 7`** and `Fig. 7` $\to$ **`Fig. 8`**; Becker et al. (2021) `Sec. 5.3` $\to$ **`Sec. 4.2`**; Reddy et al. (2018) `Table 4` $\to$ **`Table 3`** (and standardized `Calzetti18` naming); Kageura et al. (2025) `Table 1` $\to$ **`Table 4`**; Jecmen et al. (2026) `Sec. 3.2` $\to$ **`Sec. 4.2`** and `Sec. 4.2–4.3, Fig. 7` $\to$ **`Sec. 5.3, Fig. 8`**; Summerfield et al. (2026) `Sec. 3.3.1` $\to$ **`Sec. 3.4.1–3.4.2`**; Korber et al. (2026) `Table 1` / `Appendix B` $\to$ **`Table D.1`** / **`Appendix C`**; and Qin et al. (2025) reported cleanly as MAP and 16th–84th percentiles (`0.11 [0.12–0.14]` at $z=6.05$, `0.33 [0.34–0.36]` at $z=6.94$, `0.01 [0.01–0.02]` at $z=5.51$).
- Updated the Physics Commons issue tracker comparison note to acknowledge our own earlier submission (`#15203`) superseded by this revision.
