# Revision Summary for PC-008603 (Issue #15181)

All three reviewer requests from issue #15181 have been addressed in `SOLUTION.md` and `verify.py`. Below is a point-by-point summary of the changes, including old vs. new numbers and withdrawn claims.

---

## Request 1: Revise the headline radiatively efficient scaling and EIV claims

**Reviewer request:** The previous headline RE scaling used EIV errors of $0.20$ dex despite empirical measurements of $0.279$–$0.346$ dex in mass and $0.304$ dex in luminosity; on the $N=306$ CGRaBS RE D sample the EIV routine yields $\gamma_D = -0.76$, $\beta_{\dot{M}} = 2.3$, $\beta_M = -2.1$ (with huge uncertainties) at $(0.279, 0.304, \rho=0.28)$, no positive-definite solution at $(0.346, 0.304, 0.28)$, and $\beta_M \approx -0.3 \pm 1.0$ already at $0.25$ dex. Either justify $0.20$ dex independently or present the uncorrected fit plus the full sensitivity range, and withdraw the claims that distance bias is eliminated and that the error-corrected fit pins the slopes and rejects $\beta_M = 1$.

**How addressed:**
- **Checked literature error budgets:** Opened Paliya et al. (2017, arXiv:1711.01292) and Ghisellini & Tavecchio (2015, arXiv:1501.03504), which report disk-fit uncertainties of a factor of $1.5$–$2$ ($0.18$–$0.30$ dex; Paliya et al. quote factor $\sim 2 \approx 0.30$ dex for both $M_{\rm BH}$ and $L_{\rm disk}$). Because no independent repeat-measurement calibration pins disk-fit errors to $0.20$ dex, we adopted the uncorrected baseline + full sensitivity range approach.
- **Replaced headline RE result with uncorrected Tobit baseline + full EIV sensitivity surface and exact Schur-complement identifiability ceiling:**
  - *Old headline:* CGRaBS RE D EIV(0.20, 0.20, 0.30) presented as the headline "distance-free" scaling: $\gamma_D^{\rm ext} = +0.006\pm 0.316$, $\beta_M = -0.12\pm 0.31$, $\beta_{\dot{M}} = +0.91\pm 0.21$, $\alpha_M = +0.79\pm 0.27$, claiming distance bias is "completely eliminated" and radiation-pressure SANE ($\beta_M=1$) is ruled out at $3.7\sigma$–$6.6\sigma$.
  - *New headline (`SOLUTION.md` §Result #1, §Derivation §2–3; `verify.py` Module 2):*
    - **Primary baseline (uncorrected Tobit TEX+UEX, CGRaBS RE D, $N=306$):** $\gamma_D^{\rm ext} = +0.309\pm 0.252$ (reduced from $+1.499\pm 0.146$ det-only OLS $\to +0.965\pm 0.244$ P21$\times$K21 Tobit $\to +0.462\pm 0.227$ CGRaBS D+O Tobit, compatible with zero at $1.2\sigma$ before EIV), $\beta_M = -0.05\pm 0.16$, $\beta_{\dot{M}} = +0.68\pm 0.14$, $\alpha_M = +0.63\pm 0.17$.
    - **Exact Schur-complement positive-definiteness ceiling:** Derived and computed $\sigma_{\rm PD}(\rho)$ explicitly. In CGRaBS RE D ($N=306$), the conditional SD of $\log M_{\rm BH}$ given $(\log L_{\rm disk}, \log d_L)$ is only $0.283$ dex and the Schur-complement $\sqrt{\lambda_i} = (0.260, 0.449)$ dex, yielding exact equal-error PD ceilings $\sigma_{\rm PD}(\rho=0) = 0.260$ dex and $\sigma_{\rm PD}(\rho=0.28) = 0.293$ dex (CGRaBS D+O: $0.261$ and $0.303$ dex; P21$\times$K21: $0.296$ and $0.343$ dex).
    - **Full EIV sensitivity table on CGRaBS RE D ($N=306$, $n_{\rm boot}=300$, reporting both SD and 16–84% bootstrap intervals):**
      - $(0.000, 0.000, 0.00)$: $\gamma_D = +0.31\pm 0.25$, $\beta_M = -0.05\pm 0.16$, $\beta_{\dot{M}} = +0.68\pm 0.14$, $\alpha_M = +0.63\pm 0.17$.
      - $(0.150, 0.150, 0.28)$: $\gamma_D = +0.16\pm 0.28$, $\beta_M = -0.08\pm 0.23$, $\beta_{\dot{M}} = +0.79\pm 0.17$, $\alpha_M = +0.71\pm 0.20$.
      - $(0.200, 0.200, 0.28)$: $\gamma_D = +0.01\pm 0.31$, $\beta_M = -0.14\pm 0.31$, $\beta_{\dot{M}} = +0.91\pm 0.21$, $\alpha_M = +0.78\pm 0.26$ (and at $\rho=0$: $\beta_M = -0.46\pm 0.44$, $\beta_{\dot{M}} = +1.07\pm 0.28$).
      - $(0.250, 0.250, 0.28)$: $\gamma_D = -0.24\pm 0.45$ ($[-0.66, +0.14]$), $\beta_M = -0.35\pm 0.84$ ($[-0.91, +0.32]$), $\beta_{\dot{M}} = +1.17\pm 0.35$ ($[+0.82, +1.45]$), $\alpha_M = +0.83\pm 0.62$ ($[+0.44, +1.36]$).
      - $(0.279, 0.304, 0.28)$: near-singular ($\lambda_{\min} = 0.0058$, $226/300$ PD bootstraps), $\gamma_D = -0.76\pm 2.11$, $\beta_{\dot{M}} = +2.33\pm 6.76$, $\beta_M = -2.07\pm 12.88$.
      - $(0.346, 0.304, 0.28)$: **no positive-definite solution** ($\lambda_{\min} = -0.0267 < 0$).
      - Also tabulated full sensitivity on CGRaBS RE D+O ($N=356$) and P21$\times$K21 RE ($N=492$).
    - **Withdrawn claims:** Explicitly withdrew the claims that EIV eliminates distance bias, that EIV pins the slopes, and that the error-corrected fit rejects $\beta_M = 1$ (noting that only the uncorrected raw Tobit fit lies $6.6\sigma$ below $\beta_M = 1$, while error-corrected uncertainties widen rapidly at $\sigma \ge 0.25$ dex). Updated `verify.py` assertions accordingly to verify the PD ceiling, the non-PD failure at $(0.346, 0.304, 0.28)$, the ill-conditioning at $(0.279, 0.304, 0.28)$, and the loss of $3\sigma$ rejection of $\beta_M = 1$ at $0.25$ dex.
    - Confirmed the spin–magnetic-flux scatter budget is insensitive to EIV ($\sigma_{\rm int}(\log P_W) = 0.77$ dex raw to $0.74$ dex at $0.25$ dex EIV $\implies$ $0.58$–$0.62$ dex residual dispersion).

---

## Request 2: Narrow the radiatively inefficient versus efficient conclusions

**Reviewer request:** (a) The beaming-free RI lobe slope $0.11\pm 0.47$ ($N=54$) differs from the core slope $0.64\pm 0.24$ ($N=31$) by only $\sim 1\sigma$ and cannot exclude a slope like the published $0.46$, so it does not overturn those correlations; (b) using the same $P_W$ proxy in both regimes, the $q=2$ RI efficiency lower bound lies $0.28$ dex below the efficient value, so the claim that the bounds already reach or exceed $\eta_{\rm RE}$ holds only for some proxy choices and must be stated that way.

**How addressed:**
- **RI lobe-vs-core and published-slope comparison (`SOLUTION.md` §Result #2, §Derivation §4.1, §Comparison; `verify.py` Module 3A):**
  - *Old claim:* Claimed that the RI $L_{\rm disk}^{\rm UL}$ correlation "vanishes against beaming-free 300 MHz extended lobes ($+0.111\pm 0.465$, Tobit $N=54$), overturning the claimed RI $P_{\rm jet}$–$L_{\rm disk}$ correlations in Xiong et al. (2026) and Chen et al. (2023)."
  - *New narrowed statement:* Explicitly computed and reported the statistical power limits:
    - Core ($+0.644\pm 0.235$, $N=31$) minus Tobit lobe ($+0.111\pm 0.465$, $N=54$: 34 det + 20 UL) $= +0.532\pm 0.521$, $z = 1.02$, $p = 0.307$ (against the matched $\lambda_{\rm Edd}^{\rm UL} < 5\times 10^{-3}$ Tobit lobe subset $N=47$ at $+0.500\pm 0.475$: $+0.144\pm 0.530$, $z = 0.27$, $p = 0.786$; and on the same $N=31$ objects, paired $L_{\rm core}-L_{\rm ext}$ slope $= +0.230\pm 0.371$, $z = 0.62$, $p = 0.536$).
    - Comparing the Tobit lobe slope against $0.46$ gives $z = -0.75$ ($p = 0.453$) in $L_{\rm ext}$, $z = -0.91$ scaled to $P_W$ ($+0.096\pm 0.399$), and $z = -1.31$ scaled to $P_{\rm cav}$ ($+0.071\pm 0.298$).
    - Withdrew the claim that the Keenan lobe regression overturns published RI correlations; clearly separated the statistically strong continuum-contamination finding in Paliya et al. (2021) ($N=342$, partial $r = +0.409$, $\rho = +0.432$, $p = 5.09\times 10^{-17}$) from the underpowered Keenan lobe test, concluding that true RI slopes remain unconstrained in current optical blazar catalogs.
- **Proxy-explicit RE vs. RI efficiency bounds (`SOLUTION.md` §Result #3, §Derivation §6, §Comparison; `verify.py` Module 5C):**
  - *Old claim:* Emphasized that at $q=2$ the strict lower bound at $L_{\rm disk}^{\rm UL}$ "already equals or exceeds $\eta_{\rm RE}$" on $P_{\rm cav}$ and the FR II/FR I pairing, without highlighting the matched-$P_W$ deficit in the text.
  - *New proxy-explicit table and narrowed conclusion:* Explicitly tabulated ALL matched-proxy and cross-proxy comparisons for $q = 1, 2, 3$:
    - Matched $P_W(f=10)$ and $P_W(f=20)$ at $q=2$: $\Delta\log\eta = \log\eta_{\rm RI,min} - \log\eta_{\rm RE} = \mathbf{-0.28\pm 0.14\text{ dex}}$ ($z = -1.97$, i.e. $0.28$ dex **below** $\eta_{\rm RE}$; $-0.50\pm 0.15$ dex below at $q=3$).
    - Cross-proxy RE $P_W(f=20)$ vs. RI $P_{\rm cav}$ / GS16 buoyant at $q=2$: $\mathbf{-0.46\pm 0.12}$ to $\mathbf{-0.47\pm 0.10}$ dex **below** $\eta_{\rm RE}$.
    - Matched $P_{\rm cav}$ at $q=2$: $+0.21\pm 0.11$ dex ($z = +1.83$; Nemmen+12 VLA check $+0.18$ dex).
    - Matched GS16 buoyant FR I at $q=2$: $+0.53\pm 0.10$ dex.
    - Cross-proxy RE $P_W(f=10)$ vs. RI $P_{\rm cav}$ / GS16 buoyant at $q=2$: $-0.00\pm 0.12$ to $-0.02\pm 0.10$ dex.
    - Explained the algebraic and censoring origin of the proxy shift: the linear slope shift $(6/7 - \beta_L)\times 2.00$ dex across the $2.00$ dex population $L_{\rm ext}$ offset ($+0.43$ dex for $P_{\rm cav}$, $+0.71$ dex for GS16 buoyant) plus $+0.05$/$+0.09$ dex from 1D left-censored Tobit weights in RE (yielding the table's total $+0.48$ and $+0.80$ dex shifts), and explicitly stated that reaching or exceeding $\eta_{\rm RE}$ at $L_{\rm disk}^{\rm UL}$ holds **only for shallower cavity/FR I calibrations or the $f=10$ cross-proxy pairing**, not under matched $P_W$.

---

## Request 3: Correct the proxy reconciliation arithmetic and claims

**Reviewer request:** The $P_{\rm SED} - P_{\rm cav}$ gap is $1.87$ dex for $\gamma$-loud and $1.96$ dex for $\gamma$-quiet blazars, so *Fermi* selection cannot be one of its components (and the three previously listed terms added to more than the gap); for $\gamma$-quiet objects $P(e+B+{\rm rad})$ is still $0.49$ dex above $P_{\rm cav}$, so the gap does not collapse to $\le 0.27$ dex (that figure is the difference from $P_W$).

**How addressed:**
- **Dropped *Fermi* selection as a component of $P_{\rm SED} - P_{\rm cav}$ and replaced the non-additive list with exact object-wise additive identities (`SOLUTION.md` §Result #4, §Derivation §5, §Comparison; `verify.py` Module 4A):**
  - *Old claim:* Decomposed the $+1.87$ to $+1.96$ dex $P_{\rm SED} - P_{\rm cav}$ gap into three non-additive terms that over-summed—proton loading ($+1.13$ to $+1.47$ dex, computed as differences of medians), *Fermi* selection ($+1.12$ dex in $P_{\rm rad}/\dot{M}c^2$), and $P_W - P_{\rm cav}$ ($+0.36$ to $+0.81$ dex)—and claimed that in $\gamma$-quiet blazars removing protons and *Fermi* selection "collapsed the $+1.96$ dex $P_{\rm SED}$–$P_{\rm cav}$ gap to $\le 0.27$ dex."
  - *New exact reconciliation:*
    - Explicitly noted that $P_{\rm SED} - P_{\rm cav}$ is $+1.87$ dex object-wise median ($+1.81$ dex mean) in GL ($N=206$) and $+1.96$ dex object-wise median ($+1.91$ dex mean) in GQ ($N=69$; Mann–Whitney $p = 0.38$), demonstrating that ***Fermi* selection is NOT a net component of $P_{\rm SED} - P_{\rm cav}$**.
    - Presented the exact algebraically closed decomposition (verified to $<10^{-12}$ on object-wise means, with object-wise medians alongside):
      - **GL ($N=206$):** $P_{\rm SED} - P_{\rm cav} = +1.806$ mean ($+1.872$ med) $= [P_{\rm SED}-P(e+B+{\rm rad})]\ (+0.888\text{ mean}, +0.906\text{ med}) + [P(e+B+{\rm rad})-P_{\rm cav}]\ (+0.918\text{ mean}, +0.884\text{ med})$, which further splits at $P_W(f=10)$ into $+0.646\ (+0.625)$ plus $+0.272\ (+0.317)$ (or at $f=20$: $+0.194\ (+0.174)$ plus $+0.724\ (+0.769)$).
      - **GQ ($N=69$):** $P_{\rm SED} - P_{\rm cav} = +1.905$ mean ($+1.959$ med) $= [P_{\rm SED}-P(e+B+{\rm rad})]\ (+1.373\text{ mean}, +1.364\text{ med}) + [P(e+B+{\rm rad})-P_{\rm cav}]\ (+0.533\text{ mean}, +0.489\text{ med})$, which further splits at $P_W(f=10)$ into $+0.229\ (+0.180)$ plus $+0.304\ (+0.310)$ (or at $f=20$: $-0.223\ (-0.271)$ plus $+0.756\ (+0.761)$).
      - **5-Way Overlap ($N=40$):** $P_{\rm SED} - P_{\rm cav} = +1.938$ mean ($+2.038$ med) $= +0.983\ (+1.028)$ protons $+ 0.609\ (+0.611)$ $[P(e+B+{\rm rad})-P_W(f=10)] + 0.346\ (+0.363)$ $[P_W(f=10)-P_{\rm cav}]$.
    - Clarified cleanly where *Fermi* selection **does** enter: at matched $L_{\rm ext}$ ($42.75$ vs. $42.72$, $p=0.56$), GL exceeds GQ in the non-proton/radiative proxies ($+0.40$ dex median in $P(e+B+{\rm rad})-P_{\rm cav}$, $+0.64$ dex in $P_{\rm rad}-P_{\rm cav}$, $+1.12$ dex in $P_{\rm rad}/\dot{M}c^2$, $1.47\times$ in $\delta_{\rm var}$), which is offset in total $P_{\rm SED}-P_{\rm cav}$ by the $-0.46$ dex smaller cold-proton excess in GL ($+0.91$ vs. $+1.36$ dex median).
    - Explicitly distinguished **$P(e+B+{\rm rad}) - P_{\rm cav} = +0.49$ dex** (median; $+0.53$ dex mean) in $\gamma$-quiet blazars from **$P(e+B+{\rm rad}) - P_W(f=10\text{–}20) = +0.18$ to $-0.27$ dex** (median), withdrawing the claim that the gap against $P_{\rm cav}$ collapses to $\le 0.27$ dex.

---

## Additional Verification & Source Hygiene

- Downloaded and verified all 25 arXiv papers cited in `## Sources` (plus GitHub issues #15181 and #6702), matching exact arXiv titles (including Chen et al. 2023, Zdziarski et al. 2015, Sbarrato et al. 2014, Paliya et al. 2021, and Daly 2019 *...Multiple GBH*), verifying strict 25/25 bijection between inline body citations and `## Sources`, and removing un-opened VizieR links from `## Sources`.
- Fixed second-round audit items across `SOLUTION.md` and `verify.py`: exact HC3 covariance-propagated `alpha_M` SE (`+0.21±0.06` vs. naive `±0.10`) for det-only OLS; predictor-standardized BFGS inside `fit_tobit_mle` (100% convergence, matching original estimates to $<3\times 10^{-7}$); exact OLS slope-inversion algebra (`1/0.836 = 1.196 = 0.395/r^2`, $3.0\times$ forward) and equation citations (Daly 2019 Eq. 8 / Xiong et al. 2026 Eq. 20; Paliya et al. 2017 §V and §VII.1 Fig. 12; Sbarrato et al. 2014 Eq. 5); explicit separation of Chen et al. (2023)'s pure Eq. (4) core-beaming inflation (`+0.26` dex median, max `+0.65`) from the total Table 1 excess over beaming-free Eq. (4) (`+0.49` dex median, max `+1.04`, including `+0.19` dex Table 1 vs. Eq. 4 offset on FIRST fluxes); exact linear-plus-Tobit slope-shift accounting in §6; and thin-MAD $H/R$ range up to $0.22$ for the highest detected FSRQs.
- Re-ran `python3 -W error verify.py` from `/tmp` (offline, stdlib + numpy + scipy only, single-threaded BLAS): completed in **~12 s** with zero warnings and all assertions passing.
