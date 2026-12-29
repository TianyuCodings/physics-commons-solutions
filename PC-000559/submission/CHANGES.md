# Point-by-Point Revision Summary (Issue #11874)

Every reviewer request from Issue `#11874` has been independently reproduced, quantitatively corrected, and verified in `verify.py` (which exits `0` in ~8 s with zero external files or network calls).

---

## Reviewer Request 1: Withdraw/restate the claim that Samples C, D, and Crystal #1 require zero $\kappa_0/T$ (including title)

- **Reproduction of reviewer findings**:
  - Fitting the unconstrained free-exponent model $M_4: \kappa/T = a + b T^c$ ($k=3$) directly against the zero-intercept model $M_3: \kappa/T = b T^c$ ($k=2$) confirms every reviewer figure on our exact EPS datasets:
    - **Sample C** ($n=68$): $a_{M4} = -0.01552\pm 0.01160$ (unweighted), $-0.00807\pm 0.01286\text{ W K}^{-2}\text{ m}^{-1}$ (relative errors); $\Delta\mathrm{BIC}(M_4 \to M_3) = +1.97$ (unw.) and $+3.75$ (rel.) — only marginal preference for $a=0$.
    - **Sample D** ($n=20$): $a_{M4} = -0.02859\pm 0.05571$ (unw.), $+0.01557\pm 0.03164\text{ W K}^{-2}\text{ m}^{-1}$ (rel.); $\Delta\mathrm{BIC}(M_4 \to M_3) = +2.54$ (unw.) and $+2.75$ (rel.); does **not** exclude the published $+0.050\text{ W K}^{-2}\text{ m}^{-1}$ (rel. 95% profile CI $[-0.1033, +0.0592]$; unw. Wald CI $[-0.138, +0.081]$).
    - **Full-range Crystal #1** ($n=97$, $T\in[0.201, 0.677]\text{ K}$): $a_{M4} = +0.00618\pm 0.00203$ (unw.), $+0.00568\pm 0.00232\text{ W K}^{-2}\text{ m}^{-1}$ (rel.); $\Delta\mathrm{BIC}(M_4 \to M_3) = -3.24$ (unw., finite intercept wins by $3.24$ BIC units) and $-0.57$ (rel., statistical tie).
  - Exact additive BIC decomposition confirms that the large BIC gains reported earlier ($+46.3$ [C], $+6.0$ [D], $+56.8$ [#1]) came predominantly from freeing the exponent ($\Delta\mathrm{BIC}(M_{\mathrm{pub}}\to M_4) = +44.32, +3.49, +60.01$ unw.), not from setting $a=0$.
- **Changes made**:
  - **Title and Result withdrawn/rewritten**: Removed the claim (including from the title and summary) that Samples C, D, and Crystal #1 *require* zero $\kappa_0/T$.
  - **New quantitative presentation**: Replaced the single $M_3$-vs-$M_{\mathrm{pub}}$ table with the full two-step BIC decomposition ($\Delta\mathrm{BIC}_{p\to 4}$ and $\Delta\mathrm{BIC}_{4\to 3}$) under both unweighted and relative-error likelihoods, nested $F$-test $p$-values, exact 95% profile-likelihood CIs for $a$, and a Crystal #1 sub-range scan ($T \le 0.35, 0.40, 0.50, 0.60, 0.68\text{ K}$).
  - **What survives rigorously**: (i) Lemma 1 (exact OLS curvature bias), (ii) Sample C's 95% profile CI ($[-0.0422,+0.0048]$ unw.; $[-0.0388,+0.0136]$ rel.) excludes Yamashita's published $+0.0448$ by $>3\text{--}9\times$, (iii) Sample D is genuinely underconstrained, (iv) even over its full range, freeing $c$ reduces Crystal #1's intercept $3.4\times$ below the linear extrapolation ($+0.02127$) and makes it $2.29\times$ smaller than faster-cooled Crystal #2 ($+0.01414\pm 0.00028$), inverting the claimed monotonic cooling-rate trend, and (v) only A, B, and Crystal #2 decisively reject $a=0$ inside $M_4$ ($\Delta\mathrm{BIC}_{4\to 3} = -36.98, -7.46, -107.79$ unw.).

---

## Reviewer Request 2: Correct Theorem 2's phonon ceiling and withdraw the unestablished 2.0–2.8x excess

- **Reproduction of reviewer findings**:
  - Removing the unphysical diffuse end-wall cutoff at $x=0, L=20t$ along the heat-flow direction in our Christoffel code immediately reproduces the reviewer's exact numbers:
    - **Isotropic ($\nu=0.25$, $w/t=20$)**: rises from **$9{,}920$** (previous `L=20t` box; `9,946` refined) to **$14{,}259\text{ W K}^{-4}\text{ m}^{-2}$** (exact closed form $14{,}258.76$).
    - **Layered anisotropic cases** within our exact previous elastic range ($v_{ab}/v_c \in [1, 3]$, $c_{44}/c_{33}\in[0.1,0.5]$, $c_{66}/c_{11}\in[0.2,0.4]$, $c_{13}/\sqrt{c_{11}c_{33}}\in[0.1,0.4]$): rises from **$14{,}283$** (`L=20t` box) to **$18{,}681$** (typical layered), **$23{,}664$** (max strongly layered $v_{ab}/v_c\ge 1.5$), and **$28{,}170\text{ W K}^{-4}\text{ m}^{-2}$** (full elastic-box phonon-focusing maximum), evaluated to $10^{-10}$ precision via a newly derived closed-form azimuthal Casimir integral eliminating 2D caustic noise.
- **Changes made**:
  - **Withdrew the 2.0–2.8x exceedance claim**: Explicitly report that Samples B–D ($29{,}078\text{--}31{,}324\text{ W K}^{-4}\text{ m}^{-2}$, with $\pm 30\%$ geometric error bars extending down to $18{,}292\text{--}19{,}701$) are only **$1.23\text{--}1.32\times$** above the strongly layered diffuse benchmark ($23{,}664$) and **$1.03\text{--}1.11\times$** above the full-box focusing maximum ($28{,}170$) — overlapping diffuse anisotropic boundary scattering within geometric uncertainty (and Sample A at $40{,}569$, $1\sigma$ lower edge $25{,}527$, is $1.44\text{--}1.71\times$ above these benchmarks, overlapping the focusing bound at $1\sigma$).
  - **Upgraded Soffer specularity & exact curvature bound**: Replaced the $L=1\text{ mm}$ Matthiessen approximation with the exact discrete-bounce Soffer ray-survival integral across physical crystal lengths $L_{\mathrm{tot}} = 1.0\text{--}3.0\text{ mm}$ (matching C and D at $L_{\mathrm{tot}} = 1.5\text{ mm}, \eta = 10\text{--}15\text{ nm}$ with $a_{\mathrm{fake}} = 0.035\text{--}0.041$, $c=1.50\text{--}1.52$, $\beta_\kappa/R_{\mathrm{eff}} = 25{,}500\text{--}31{,}500$), and proved **Lemma 2 (Monotone Specularity Curvature Bound)**: for any frequency-decreasing specularity law $p(\omega,\hat{\mathbf{v}})$, $d\ln(\kappa_{\mathrm{ph}}/T)/d\ln T < 2$ strictly for every geometry and every $L_{\mathrm{tot}}$ (including $L_{\mathrm{tot}}=\infty$), ruling out specular phonons for Sample A ($c=2.55$) and Sample B ($c=2.18$).

---

## Reviewer Request 3: Drop or qualify the claim that Theorem 4A mathematically refutes Kenny et al.'s series-transport explanation

- **Acknowledgment of modeling flaw**:
  - The previous Theorem 4A used a single-temperature anisotropic Laplace PDE ($T_s = T_p$, implicitly assuming $g_{sp}\to\infty$) for AB-coupled bulk crystals and imposed $T_s = 1, 0$ directly on spinons at $x=0, L$ ($f_s = 1$) in the uncoupled single-layer bound. As Kenny et al. (`arXiv:1909.10222`, Sec. III.B) specifically argue that **only phonons transfer heat between chains** (and realistic contacts heat only phonons, $f_s = 0$), the previous model assumed away the spinon–phonon transfer step in dispute.
- **Changes made**:
  - **Dropped the unqualified "mathematical refutation" claim** throughout `SOLUTION.md` and `verify.py`.
  - **Replaced with a full two-temperature (and explicit 4-field) 2D coupled oblique-chain PDE model** with **phonon-only contacts ($f_s = 0$, homogeneous Neumann $\hat{\mathbf{n}}\cdot\mathbf{J}_s = 0$ on all four crystal walls)** and **zero direct interchain/interlayer spinon transport ($J_\perp = J_z = 0$)**, solved via boundary-graded Q1 bilinear FEM in both 4-probe and 2-probe geometries (and cross-checked by an explicit 4-field $(T_{p,A}, T_{p,B}, T_{s,A}, T_{s,B})$ interlayer phonon solver showing $<2.6\times 10^{-4}$ difference down to $\kappa_{p,c}/\kappa_p = 10^{-6}$).
  - **New model-complete quantitative partition**:
    1. *Where $a$-axis series suppression fails*: Under unbroken chains and universal intrinsic $g_{sp} \ge g_{\min}$ (even giving Kenny et al. the best case where Sample A is perfectly chain-aligned, $\kappa_\parallel/T = 0.192$), the full two-temperature PDE still predicts a **$11.1\text{--}31.2\times$ excess** on Bourgeois-Hope's $a$-axis crystals C1, D2, and G1 in AB-layer 4-probe geometry (and **$4.7\text{--}18.7\times$** in single-layer or 2-probe geometry).
    2. *Where Kenny et al.'s series suppression does succeed (explicitly quantified)*: (i) **non-universal/weak $g_{sp}$** ($\le 1.55\times 10^4\text{ W K}^{-1}\text{ m}^{-3}$, $16\times$ below Sample A's $g_{\min}$, or $f_s > 0$ exclusively in Sample A — though weak $g_{sp}$ suppresses chain-aligned BH crystals nearly equally); (ii) **broken chain segments $\ell_{\mathrm{seg}} \le 50\text{--}100\,\mu\text{m}$** bridged only by phonons (exact periodic-break Sanders–Walton law giving $\kappa_{\mathrm{eff}} \le 1.07\text{--}1.26\kappa_p$, equally suppressing chain-aligned and $a$-axis transport); and (iii) **long single-orientation bars ($L/w \gg \cot\theta_0$) lacking AB glide symmetry** (such as $\text{Cs}_2\text{CuCl}_4$), where our single-layer FEM directly recovers Kenny et al.'s exact analytical series resistance $1/\kappa_{\mathrm{bar}} = \sin^2\theta_0/\kappa_p + \cos^2\theta_0/(\kappa_p+\kappa_\parallel) \implies \kappa_{\mathrm{bar}} \le \kappa_p/\sin^2\theta_0 \to 0$.
