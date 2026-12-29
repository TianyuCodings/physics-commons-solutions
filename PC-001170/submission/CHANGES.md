# Changes Addressing Reviewers' Requests on Issue #11645 (PC-001170)

This revision directly addresses both reviewer requests on Physics Commons issue `#11645` (`PC-1170`) while keeping all verified results in Theorems 1, 2, 3A, 3B, and 5 intact and tightening all attributions and citations against opened primary sources.

---

## Request 1: Conducting-Mantle Attribution, Insulating-Mantle Control, and Cause of the Difference from Buffett's $N/\Omega \approx 0.74\text{–}0.84$

### Reviewer Request
> Theorem 4 attributes the shift of the 60-year locus from $N/\Omega$ about $0.84$ to $2.46$ to conducting-mantle coupling, but your own `solve_mac_2d` with an insulating mantle (`sr=0`, all else unchanged: $H = 140\text{ km}$, $0.35\text{ mT}$) gives $57.6\text{ yr}$ at $N/\Omega = 2.46$ compared with $59.9\text{ yr}$ with coupling, and reaches $60\text{ yr}$ near $N/\Omega = 2.36$, so please correct this attribution wherever it appears, add the insulating control to `verify.py`, and either show what actually causes the difference from Buffett's $0.74$ to $0.84$ (for example by reproducing that case with your solver) or state that it is unexplained.

### What Was Changed
1. **Corrected the attribution everywhere in `SOLUTION.md`** (`## Result`, `## Which open part`, `## Derivation` Secs. 1 & 4, `## Verification`, and `## Comparison with known results`):
   - **Old claim:** Conducting-mantle Ohm–TLA coupling shifts the 60-yr MAC locus upward from Buffett et al. (2016)'s $N/\Omega \approx 0.84$ to $2.46$.
   - **New verified result:** Conducting-mantle coupling (`sr = 5e-5` vs insulating `sr = 0`, all else unchanged: $H = 140\text{ km}$, $\eta = 0.7\text{ m}^2\text{ s}^{-1}$, dipolar $B_{r,\text{rms}} = 0.35\text{ mT}$, linear $N^2(r)$, $b_\phi(r_b) = 0$, $\ell_{\text{dom}} = 2$) shifts the period at $N_0/\Omega = 2.46$ from **$57.62\text{ yr}$** (`(20,14)`) / **$57.44\text{ yr}$** (`(26,18)`, $\Delta P = 0.31\%$) to **$59.94\text{ yr}$** / **$59.79\text{ yr}$** ($\Delta P = 0.26\%$), and shifts the 60-yr locus by only **$+3.93\%$** ($1.039\times$), from **$N_0/\Omega = 2.364$** (`sr = 0`) to **$2.457$** (`sr = 5e-5`). Its real physical effect is strong equatorial trapping of CMB zonal flow (`eq_frac`: $0.24 \to 0.95$), modest extra damping ($Q: 1.87 \to 1.70$), and generating the finite electromagnetic torque $\Gamma_\eta$.
2. **Added the insulating-mantle control (`sr = 0`) directly to `verify.py` (Part 3A)** with two-resolution convergence checks (`(20,14)` vs `(26,18)`) and explicit assertions verifying `P(sr=0, N=2.46) = 57.62 yr`, `P(sr=5e-5, N=2.46) = 59.94 yr`, `N60(sr=0) = 2.364`, `N60(sr=5e-5) = 2.457`, mantle shift $+3.93\%$, and equatorial trapping jump (`0.24 -> 0.95`).
3. **Identified and reproduced what actually causes the factor-of-$\sim 3$ gap from Buffett's $0.74\text{–}0.84$** (new Sec. 4B in `SOLUTION.md`, Parts 3C & 3D in `verify.py`):
   - Derived the separable 1D thin-layer MAC operator (Eqs. 20a–b, cross-checked against Nicolas & Buffett 2023's open-source `macmodes.py`), giving $N_{60}/\Omega \propto (B_{r,\text{rms}}\sqrt{\mu_{\text{lat}}}\,\alpha_{\text{prof}})^{-1}$ with exact horizontal eigenvalues $\mu_{\text{lat}} = 18.000$ ($\ell = 2$) vs $60.000$ ($\ell = 4$) for dipolar $B_r$ and $12.543$ (1st sym) vs $44.732$ (2nd sym) for uniform $B_r$. In 1D at $H = 140\text{ km}, B_{r,\text{rms}} = 0.62\text{ mT}$, dipole $\ell = 4$ with linear $N(r)$ yields **$N_{60}/\Omega = 0.779\text{–}0.792$** ($\eta = 0.7\text{–}0.8\text{ m}^2\text{ s}^{-1}$) and uniform-$B_r$ 2nd symmetric mode with linear $N^2$ yields **$0.791\text{–}0.802$**, directly inside Buffett et al. (2016)'s $0.74\text{–}0.84$ window.
   - Performed a controlled one-change-at-a-time 2D ablation directly inside `solve_mac_2d` ($H = 140\text{ km}$, dipolar $\mathbf{B}_0$, $\eta = 0.7$):
     - Step 0 (baseline conducting, $B_r = 0.35\text{ mT}, \ell = 2, \text{lin } N^2, b_\phi(r_b) = 0$): **$2.457$**
     - Step 1 (insulating control, `sr = 0`): **$2.364$** ($0.962\times$, $-3.8\%$)
     - Step 2 (raise $B_{r,\text{rms}}: 0.35 \to 0.62\text{ mT}$): **$1.290$** ($0.546\times$; $1.267$ at $0.63\text{ mT}$) — **largest single driver ($\sim 1.83\times$)**
     - Step 3 (switch mode degree $\ell = 2 \to \ell = 4$, labeled rigorously by `dom_l` of $\psi$): **$0.733$** ($0.568\times$; `(26,18)` converged to $0.08\%$, $Q = 1.82\text{–}1.85$) — **second major driver ($\sim 1.76\times$)**
     - Additional single-factor variations at $B_r = 0.62\text{ mT}, \text{sr} = 0$: linear $N(r)$ at $\ell = 4 \to \mathbf{0.923}$ ($Q = 1.48$); Neumann base $\partial_r b_\phi(r_b) = 0$ at $\ell = 4$, lin $N(r) \to \mathbf{0.626}$ ($Q = 4.22$); uniform $N$ at $\ell = 2 \to \mathbf{0.885}$ ($Q = 2.12$); Neumann base at $\ell = 2$, lin $N^2 \to \mathbf{0.993}$ ($Q = 3.39$).
   - Explicitly disclosed that Buffett (2014) and Buffett, Knezek & Holme (2016) full texts are paywalled/WAF-gated, so the reproduction is established within our own 1D/2D solvers via these documented parameter choices while any sub-10% residual from Buffett et al. (2016)'s specific non-dipolar $B_r(\theta)$ geometry is not audited line-by-line.

---

## Request 2: Withdrawal / Qualification of the Heat-Flux Fine-Tuning Removal at $Q_{\text{CMB}} \approx 12\text{–}14\text{ TW}$

### Reviewer Request
> Please withdraw or clearly qualify the conclusion that the heat-flux fine-tuning is removed at $Q_{\text{CMB}}$ of about $12$ to $14\text{ TW}$, because it depends on choosing a $0.35\text{ mT}$ field: at $0.63\text{ mT}$, the upper value you use in Theorem 3B, your insulating-mantle solver reaches $60\text{ yr}$ at $N/\Omega$ of about $1.3$, which by your Eq. (5) again requires $Q_{\text{CMB}}$ within about $5\%$ of the adiabatic heat flow.

### What Was Changed
1. **Withdrew the unqualified fine-tuning removal claim everywhere in `SOLUTION.md`** (`## Result`, `## Which open part`, `## Derivation` Secs. 1 & 4, `## Verification`, and `## Comparison with known results`):
   - **Old claim:** The Ohm–TLA 60-yr locus $N/\Omega = 2.46$ corresponds to $Q_{\text{CMB}} = 11.95\text{–}13.80\text{ TW}$, removing the high-$k$ fine-tuning paradox at $Q_{\text{CMB}} \approx 12\text{ TW}$.
   - **New qualified result:** Because $N_{60}/\Omega \propto B_{r,\text{rms}}^{-1}\mu_{\text{lat}}^{-1/2}$, Eq. (5) gives $1 - Q_{\text{CMB}}/Q_a \propto B_{r,\text{rms}}^{-2}\mu_{\text{lat}}^{-1}$. Consequently, the fine-tuning problem is **not** unconditionally removed—it depends strongly on the unresolved small-scale CMB radial field $B_{r,\text{rms}}$ and the excited horizontal MAC mode degree $\ell$.
2. **Added a full $(B_{r,\text{rms}}, H, \ell) \mapsto N_{60}/\Omega \mapsto Q_{\text{CMB}}$ sensitivity map** in `SOLUTION.md` (Sec. 4C & Theorem 1 table) and `verify.py` (Part 3E, 13 rows + high-resolution checks):
   - **Low-field regime ($B_{r,\text{rms}} = 0.30\text{–}0.35\text{ mT}$, $\ell = 2$, $H = 140\text{ km}$):** $N_{60}/\Omega = 2.774\text{–}2.888$ ($0.30\text{ mT}$) and $2.364\text{–}2.457$ ($0.35\text{ mT}$), giving $1 - Q_{\text{CMB}}/Q_a = 16.4\%\text{–}26.2\%$ ($Q_{\text{CMB}} = 10.89\text{–}14.02\text{ TW}$) — fine-tuning avoided.
   - **Intermediate field ($B_{r,\text{rms}} = 0.45\text{–}0.55\text{ mT}$, $\ell = 2$):** $N_{60}/\Omega = 1.823\text{–}1.895$ ($0.45\text{ mT}$, $9.7\%\text{–}11.3\%$) and $1.475$ ($0.55\text{ mT}$, $6.4\%\text{–}6.8\%$).
   - **High-field regime ($B_{r,\text{rms}} = 0.62\text{–}0.63\text{ mT}$, Theorem 3B upper value / Triana et al. 2022 FCN-damping lower bound):**
     - Insulating (`sr = 0`, $\ell = 2$, $H = 140\text{ km}$, `(26,18)` converged to $0.34\%$): **$N_{60}/\Omega = 1.267$** ($1.290$ at $0.62\text{ mT}$), giving $1 - Q_{\text{CMB}}/Q_a = \mathbf{4.71\%\text{–}5.05\%}$ (**$Q_{\text{CMB}} = 14.01\text{–}15.98\text{ TW}$**) — **reinstating $\sim 5\%$ fine-tuning**.
     - Thickness sweep at $B_{r,\text{rms}} = 0.63\text{ mT}, \text{sr} = 0$: $H = 100\text{ km} \to N_{60}/\Omega = 1.252$ ($4.6\%\text{–}4.9\%$, $Q = 0.93$); $H = 200\text{ km} \to N_{60}/\Omega = 1.291$ ($4.9\%\text{–}5.2\%$, $Q = 2.38$) — varying $H$ cannot remove fine-tuning.
     - Conducting (`sr = 5e-5`, $\ell = 2$, $H = 140\text{ km}$): multi-resolution check across `(20,14)`, `(24,18)`, and `(28,18)` yields $N_{60}/\Omega \in [1.32, 1.38]$ (disclosing $\sim 3\text{–}5\%$ equatorial shear-layer sensitivity of the inviscid Ohm–TLA BC at strong $B_r$), still requiring $1 - Q_{\text{CMB}}/Q_a \approx 5.1\%\text{–}6.0\%$ ($Q_{\text{CMB}} = 13.87\text{–}15.91\text{ TW}$).
   - **Higher horizontal mode ($\ell = 4$, `sr = 0`, $H = 140\text{ km}$):** Reinstates $\sim 5.3\%\text{–}5.7\%$ fine-tuning even at $B_{r,\text{rms}} = 0.35\text{ mT}$ ($N_{60}/\Omega = 1.351$, $Q_{\text{CMB}} = 13.91\text{–}15.87\text{ TW}$), and tightens to $1.6\%\text{–}1.7\%$ at $0.62\text{ mT}$ ($N_{60}/\Omega = 0.733$, $Q_{\text{CMB}} = 14.51\text{–}16.51\text{ TW}$).
3. **Updated Theorem 2's density-deficit bound** to also report the tighter bound at $B_{r,\text{rms}} = 0.63\text{ mT}, N_0/\Omega = 1.27$: $|\Delta\rho/\rho|_{\text{non-ad}} \le 0.0112\%$ (uniform) / $0.0056\%$ (linear), strengthening the near-isopycnal requirement to $\lesssim 1\%\text{–}6\%$.

---

## Additional Verification & Citation Improvements
- Verified exact titles, authors, and metadata from opened primary files and corrected minor bibliographic/locator inaccuracies from v1 (Hardy et al. 2020 exact title; Knibbe & Van Hoolst 2021 exact title; Naskar et al. 2025 exact title and 4th author `Andrew T. Clarke`; Monville et al. 2019 exact pages `S195–S218`; Triana et al. 2022 exact 7-author list `Triana, Dumberry, Cébron, Vidal, Trinh, Gerick & Rekier`; Seuren et al. 2025 printed PDF equation/section/figure locators `Eqs. 14, 20–25, 36–38, 40–41, 50–51, Sec. 4.2, Figs. 12 & A1(a)`; added opened Greenwood et al. 2021, Nicolas & Buffett 2023 code repo, Braginsky 1998 NASA report, and explicitly labeled paywalled abstracts for Buffett 2014 and Buffett et al. 2016).
- Verified `verify.py` offline from `/tmp` with `python3 -W error` (stdlib + `numpy` + `scipy` only); exits `0` with zero warnings and all assertions passing cleanly (`170.1 s`).
