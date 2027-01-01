# Revision Summary for PC-005335 (PC-5335) — Response to Review on Issue `#12923`

This revision addresses every point raised in the review of Issue `#12923` (`#issuecomment-8195316009`) and also corrects several equation/table/figure citation errors found during a full audit against the downloaded arXiv sources.

---

## Response to Reviewer Request 1
> *"Please withdraw or downgrade the statements that the data confirm or detect the 24x suppression, the 50/50 split and u_eff = 4 u_tot, because your preferred model is itself strongly rejected (chi2 = 74.1 for 10 dof and 162.9 for 4 dof), the four W_dis values (0.114, 0.155, 0.185, 0.059) disagree well beyond their errors, and your u_eff check gives about 2.8 rather than 4; otherwise, supply an analysis with an acceptable fit and a justified error budget."*

**Changes made (`SOLUTION.md` Result §3, Claim, Derivation §3.1 & §4.1, Verification Check 3, Comparison; `verify.py` Check 3):**
- **Withdrawn all claims of empirical confirmation/detection:** Removed every statement asserting that the $N_\tau = 4$ HISQ data of Cuteri et al. [arXiv:2205.12707] "confirm", "verify", or "detect" (previously claimed at "$>10\sigma$") the $24\times$ suppression, the 50/50 $\chi_{\text{dis}}/\chi_{\text{con}}$ split, or $u_{\text{eff}} = 4 u_{\text{tot}}$.
- **Separated analytical EFT predictions from the coarse $N_\tau = 4$ data comparison:**
  - *Analytical (kept, proved in Derivation §3.1):* One-loop rooted sChPT ($n_r = 1/4$, Bernard et al. [arXiv:0707.2402] Eqs. (53), (54), (59), (61)) reduced to 3D static zero-Matsubara modes predicts $W_{\text{con}}^{(P)} = W_{\text{dis}}^{(P)} = 1/8$, $W_{\text{tot}}^{(P)} = 1/4$ (vs continuum $W_{\text{con}}^{\text{cont}} = 0$, $W_{\text{dis}}^{\text{cont}} = 3$) in the asymptotic $p$-regime $m_\pi^2 \ll a^2 \Delta_{b \neq P}$, $u_{\text{tot}} \gg 1$, giving a theoretical $24\times$ suppression, 50/50 split, and leading $1/(8 u_{\text{tot}})$ zero-mode tail (explicitly noting that $I_1(4 u_{\text{tot}})/I_0(4 u_{\text{tot}})$ is only an asymptotic large-$u$ phenomenological regulator, not an exact finite-$u$ partition function for rooted staggered fermions).
  - *Empirical ($T = 178.29\text{ MeV}$ HISQ data, Derivation §4.1 & `verify.py` Check 3):* Explicitly state that **all minimal one-loop models are statistically rejected** and report full goodness-of-fit diagnostics:
    - Simultaneous 14-point fit (10 dof): $\chi^2 = 74.1$ ($p = 7.21 \times 10^{-12}$, even with ad hoc $2\%/3\%$ error floors; `m160 Ns=16` alone contributes $50.6$, and the remaining 12 points still give $\chi^2 = 23.5$).
    - Regulator-free 6-point $p$-regime fit (4 dof): $\chi^2_{\text{stat}} = 162.9$ ($p = 3.57 \times 10^{-34}$; `m320 Ns=24` misses by $-10.4\sigma$).
    - Four raw jump values $W_{\text{dis}}^{\text{eff}} = 0.1139(80), 0.1545(47), 0.1854(347), 0.0590(178)$: explicitly report individual pulls ($-1.38\sigma, +6.28\sigma, +1.74\sigma, -3.71\sigma$ vs $0.125$) and mutual inconsistency ($\chi^2 = 42.6$ for 3 dof vs weighted mean $0.1405$; $\chi^2 = 58.2$ for 4 dof vs $0.125$).
    - Empirical $u_{O(2)} / u_{\text{naive}}$ ratio on `m160 Ns=16`: explicitly report **$2.86$** ($T = 178.29\text{ MeV}$) and **$2.77$** ($T = 182.98\text{ MeV}$, also fixing the typo `183.00 -> 182.98` in `verify.py`), i.e., **$\approx 2.8$ rather than $4.00$**.
    - Finite-difference ratios on $N_\sigma = 32$: now report propagated statistical uncertainties ($0.52 \pm 0.03$, $0.45 \pm 0.03$, $0.56 \pm 0.07$) and explain why they mix regular $\chi_{\text{con}} + \chi_{\text{sub}}$ and carry nonlinear finite-difference bias without an independent $\chi_{\text{con}}$ measurement.
  - Conclude honestly that the $N_\tau = 4$ data only show a qualitative order-of-magnitude reduction relative to naive continuum $W_{\text{dis}} = 3$, and do not statistically confirm the one-loop rooted sChPT predictions.

---

## Response to Reviewer Request 2
> *"Please present the two anomalies of Cuteri et al. as possible explanations rather than resolved, since the peak-growth result is a two-parameter fit to three points (the fitted amplitude 435.9 is 2.4 times your predicted 179.5 at T_RW, and the write-up does not compute that difference), and c_RW < 1/2 relies on choosing p = 0.708, while p = 0.670 or 0.600, also compatible with your T_RW(H) fits, give c_RW above 1/2; calling them resolved would need a prediction that fixes these choices independently of the data being explained."*

**Changes made (`SOLUTION.md` Result §4, Claim, Which open part, Derivation §4.3 & §4.4, Verification Check 4, Comparison; `verify.py` Check 4):**
- **Reframed both anomalies strictly as possible/plausible explanations, not resolved:** Replaced all "quantitatively resolve / resolution" language throughout `SOLUTION.md` and `verify.py`.
- **Anomaly #1 (steep peak growth at $H = 1/27$):**
  - Explicitly note that $\chi_{\text{dis}}^{\text{peak}}(N_\sigma) = C_{\text{bg}} + A_{\text{pk}} N_\sigma^{\alpha_I/\nu_I}$ is a **two-parameter fit to only three data points** ($N_\sigma = 16, 24, 32$, including $N_\sigma = 16$ outside Cuteri et al.'s $N_\sigma \ge 24$ FSS range) with extreme parameter correlation: $C_{\text{bg}} = -617.01 \pm 34.77$, $A_{\text{pk}} = 435.90 \pm 21.14$, $\rho = -0.99953$, $\chi^2 = 0.388$ (1 dof).
  - **Explicitly computed and reported the amplitude ratio** $A_{\text{pk}} / A_{\text{RW}}(T_{\text{RW}})$ in both `SOLUTION.md` and `verify.py`:
    - $435.90 / 179.5 = \mathbf{2.43}$ for $p = 0.7083$ (BFP),
    - $435.90 / 168.4 = \mathbf{2.59}$ for $p = 0.6698$ (DFP),
    - $435.90 / 149.4 = \mathbf{2.92}$ for $p = 0.6000$ ($O(2)$).
  - Explicitly state that because we have **not** independently computed the off-critical 3D Ising periodic-cube finite-size scaling function $-\Phi_I''(z_f^{\text{pk}})$ at $z_f^{\text{pk}} \approx -1.62$ nor predicted $C_{\text{bg}}$ from first principles, this factor-of-$2.4$–$2.9$ difference is not predicted and the negative-offset mechanism remains an unconfirmed hypothesis.
- **Anomaly #2 (sub-Goldstone mass exponent $c < 1/2$ at fixed $N_\sigma = 32$):**
  - Added a complete **$p$-sensitivity table** in `SOLUTION.md` (§4.4) and `verify.py` (Check 4) covering all seven exponents $p \in [0.5388, 0.8000]$ compatible with Table II ($\chi^2 \le 1.93$ for 1 dof), with propagated $z_{f,0}$ uncertainties:
    - $p = 0.7083$ (BFP, $\chi^2 = 0.58$): $c_{\text{RW}} = (0.428 \pm 0.041,\; 0.435 \pm 0.084) < 1/2$;
    - $p = 0.6698$ (DFP, $\chi^2 = 0.23$): $c_{\text{RW}} = (0.505 \pm 0.041,\; 0.512 \pm 0.084) > 1/2$;
    - $p = 0.6000$ ($O(2)$, $\chi^2 = 0.00$, best fit to Table II): $c_{\text{RW}} = (0.645 \pm 0.041,\; 0.651 \pm 0.084) > 1/2$.
  - Computed the exact crossing threshold $p_* = 0.6723$ ($1/27 \to 1/160$) and $p_* = 0.6757$ ($1/160 \to 1/320$) required for $c_{\text{RW}} < 1/2$, and explicitly stated that resolving Anomaly #2 requires independent data/theory fixing $p$, $z_{f,0}(H)$, and $C_{\text{bg}}(H)$.

---

## Response to Reviewer Request 3
> *"Please remove the claim of complete control of the lattice-spacing dependence and state that this part remains open, because only N_tau = 4 data are used and the N_tau thresholds are extrapolated estimates; also justify or drop the O(H^2) behaviour at fixed a > 0, since a nonzero smallest eigenvalue on each configuration does not by itself bound the ensemble average at that rate."*

**Changes made (`SOLUTION.md` Result §2–3, Claim, Which open part, Derivation §2 Table & §3.1–3.3, Verification Check 2 & 3, Comparison; `verify.py` Check 2c & Check 3e):**
- **Removed all claims of complete (or empirical) control of the lattice-spacing dependence:**
  - Deleted "control the four non-commuting lattice-spacing mechanisms" (Result) and "Complete control of the lattice-spacing dependence" (Which open part).
  - Stated plainly in `## Result`, `## Claim` (`partial result`), `## Which open part`, `## Derivation` (§3.1 & §3.3), and `## Comparison with known results` that **quantitative control of the lattice-spacing dependence remains OPEN**, because only $N_\tau = 4$ data exist for $\chi_{\text{dis}}(T, L, H)$ at the RW endpoint [arXiv:2205.12707] and our $N_\tau^*(H)$ taste-splitting thresholds are extrapolated phenomenological estimates anchored to $\mu = 0$ HotQCD $M_{\text{RMS}}$ values [arXiv:1903.04801].
- **Dropped the invalid $\mathcal{O}(H^2)$ behavior at fixed $a > 0$ everywhere:**
  - Removed all claims that $\chi_{\text{dis}}(L, H; a > 0) = \mathcal{O}(H^2)$ from Result, Scenario A, Iterated limits, the Summary Table, Derivation §3.2, and Comparison.
  - Added an explicit analytical explanation (Derivation §3.2) and numerical check (`verify.py` Check 2c) showing *why* pointwise $\lambda_{\min}[U] > 0$ almost surely does not bound the ensemble average at $\mathcal{O}(H^2)$: with quenched small-eigenvalue density $P_0(\lambda_1) \sim \lambda_1^p$ and rooted $N_f = 2$ determinant weight $(\det M_l)^{1/2} \propto (\lambda_1^2 + m_l^2)^{1/2}$, near-zero modes $\lambda_1 \sim m_l$ contribute $\sim m_l^{p}$ for $0 \le p < 2$ (yielding $\mathcal{O}(H)$ rather than $\mathcal{O}(H^2)$ for standard chGUE $p = 1$, $\mathcal{O}(H^2 \ln(1/H))$ for unrooted $N_f = 1$, and $\mathcal{O}(H^0)$ in the quenched limit). Retained only what is rigorously proved: the continuum Leutwyler–Smilga $|\nu|=1$ zero-mode plateau $\frac{1}{4}V_4 f_K^4 \Delta_0^2$ is absent at fixed $a > 0$ (non-commutativity of $a \to 0$ and $H \to 0$), while the exact fixed-$a$ small-$H$ rate depends on a nonperturbative bound on $P_0(\lambda_1)$.

---

## Additional Citation & Accuracy Fixes (Full Source Audit)
- Replaced raw LaTeX label names `Eqs. (eq:a0bubblemom)` and `(eq:f0bubblemom)` of arXiv:0707.2402 with the verified printed equation numbers **Eqs. (53) and (59)** (and **Eqs. (54) and (61)** for the continuum weights).
- Removed raw TeX line-number comments (`0209492 line 659`, `line 1215`) in `verify.py`, replacing them with verified printed equation numbers **Eqs. (4.4) and (6.14)** of cond-mat/0209492.
- Corrected figure and table references verified directly against downloaded arXiv sources:
  - arXiv:2205.12707 `pbp_m*.pdf` / `chidisc_m*.pdf`: **Fig. 7** (was Fig. 6).
  - arXiv:1806.03558 Kos et al. 3D Ising exponents: **Table X** (was Table VII).
  - cond-mat/9706003 $\xi_{\text{2nd}}$ compilation (quoting Caselle & Hasenbusch [hep-lat/9701007]): **Table 7** (was Table 5 in `verify.py`), and added propagated uncertainty $-\Phi_I''(0) = 0.3556 \pm 0.0169$.
  - cond-mat/0209580 BFP exponents: explicitly noted that $0.7112(5), 0.0375(5), 1.250(15)$ are the Heisenberg ($O(3)$) high-temperature estimates quoted in Sec. IV together with the five-loop BFP difference bounds ($|\nu_{\text{bi}}-\nu_H|\lesssim 0.001$, $|\eta_{\text{bi},2}-\eta_H|\lesssim 0.0001$, $|\phi_{\text{bi}}-\phi_H|\lesssim 0.005$).
- Added full arXiv URLs and DOIs to all 20 opened and verified references in `## Sources` (adding Caselle–Hasenbusch [hep-lat/9701007] and Bonati et al. [arXiv:1602.01426]).
