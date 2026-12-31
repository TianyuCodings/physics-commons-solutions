# Changes Made in Response to Review of Issue #12716 (PC-001630)

This revision addresses both review requests on issue #12716 in full, updating `SOLUTION.md` and `verify.py` accordingly.

---

## Request 1 — Withdraw/Redo Claimed Refutation of Nagib (2025, Sec. III)

**Reviewer comment:** The values $\kappa = 0.41$ ($S_o = 1.1$) and $\kappa = 0.44$ ($S_o = 2.7$) in Nagib (2025, `arXiv:2505.18718`) are reported as fits of Eq. (6), $\Xi_{\mathrm{OL}} = \kappa^{-1} + S_o Y$; evaluating $\kappa^{-1}$ alone at $Y_{\mathrm{in}}$ dropped $S_o Y_{\mathrm{in}}$. Retaining $S_o Y_{\mathrm{in}}$ gives $\Xi(0.12) = 2.57$ (channel) and $2.60$ (pipe), shrinking the claimed jumps of $-0.161$ and $-0.327$ against $2.60$ to about $-0.03$ and zero (Theorem 2 and Section 5 of `verify.py`).

**Changes made:**
- **Withdrawn claimed jump-discontinuity refutation** everywhere in `SOLUTION.md` (`Result`, `Which open part`, `Derivation` Theorem 2, `Verification` Section 4, `Comparison with known results`) and `verify.py` (Section 5).
- **Verified primary source (`arXiv:2505.18718`, `Reconsiderations.tex` & Figs. 2, 4, 6):** Confirmed that although Eq. (7) and the callout box in Fig. 6 write $\kappa_o^{-1} + S_o(Y - Y_{\mathrm{in}})$, the parameters $\kappa = 0.41, S_o = 1.1$ (channel, Fig. 2) and $\kappa = 0.44, S_o = 2.7$ (pipe, Fig. 4) are fitted via **Eq. (6)**, $\Xi_{\mathrm{OL}}(Y) = \kappa^{-1} + S_o Y$, which is also the exact line plotted in Fig. 6 (dotted continuation hitting $1/0.44 = 2.273$ at $Y = 0$, meeting $\Xi = 2.60$ continuously at $Y_{\mathrm{in}} = 0.12$, and reaching $4.973$ at $Y = 1$).
- **Corrected evaluation at $Y_{\mathrm{in}} = 0.12$ (old vs new):**

| Quantity | Old (dropped $S_o Y_{\mathrm{in}}$) | New (Eq. 6, $\kappa^{-1} + S_o Y_{\mathrm{in}}$ at $Y_{\mathrm{in}} = 0.12$) | Exact match to $\Xi = 2.60$ |
|---|---:|---:|---:|
| Channel ($\kappa = 0.41, S_o = 1.1$) | $\Xi = 2.4390$, $\Delta = -0.1610$ | $\Xi = 2.5710$, $\Delta = -0.0290$ ($\approx -0.03$) | $Y_{\mathrm{in}} = 0.1463 \in [0.11, 0.15]$ |
| Pipe ($\kappa = 0.44, S_o = 2.7$) | $\Xi = 2.2727$, $\Delta = -0.3273$ | $\Xi = 2.5967$, $\Delta = -0.0033$ ($\approx 0$) | $Y_{\mathrm{in}} = 0.1212 \in [0.11, 0.15]$ |

- **Updated Theorem 2 & Section 5 of `verify.py`:** Showed that Nagib's continuous piecewise delayed-ramp curve ($\Xi = \kappa_{\mathrm{in}}^{-1} = 2.60$ for $Y \le Y_{\mathrm{in}}$ and $\Xi = \kappa_{\mathrm{in}}^{-1} + S_o(Y - Y_{\mathrm{in}}) = \kappa_o^{-1} + S_o Y$ for $Y \ge Y_{\mathrm{in}}$ with $\kappa_o^{-1} \equiv \kappa_{\mathrm{in}}^{-1} - S_o Y_{\mathrm{in}}$) has **no $O(1)$ jump discontinuity** and is **asymptotically compatible** with Theorem 2's matching dichotomy (since the $Y \to 0^+$ limit is the universal $\kappa_{\mathrm{in}}^{-1} = 2.60$, while $\kappa_o^{-1}$ is the virtual $Y \to 0$ extrapolated intercept of an outer ramp switching on at finite $Y_{\mathrm{in}}$). Replaced the old jump assertions in Section 5 of `verify.py` with continuity assertions (`|diff_ch| < 0.035`, `|diff_pipe| < 0.005`, exact crossing points inside `[0.11, 0.15]`) and framed the remaining DNS comparison honestly as an empirical question about the ramp onset location ($Y_{\mathrm{in}} \approx 0.12$ vs $Y_c \approx 0.040$ in $Re_\tau \le 5200$ matched spectral DNS) and inner hump peak at $Re_\tau = 12{,}055$.

---

## Request 2 — Correct ZPG Boundary-Layer Stress Identity and $(y^+)^4$ Coefficient

**Reviewer comment:** Under the inner-similarity assumption $U^+ = U^+(y^+)$ and $\langle u'^2 \rangle^+ = f(y^+)$, the streamwise derivative $\partial_x \langle u'^2 \rangle$ adds $+\Lambda \int_0^{y^+}(2f + \tilde{y}^+ f')\,d\tilde{y}^+$ to $1 - \tau^+$, which enters at the same near-wall order ($f = A (y^+)^2$), giving $1 - \tau^+ = (1 + 4A)\Lambda (y^+)^3/3$ at leading order. In the public Schlatter & Örlü DNS profiles at $Re_\theta = 3030$ and $3270$ ($A \approx 0.18$), the old formula is $23\%\text{--}41\%$ below DNS at $y^+ = 5\text{--}10$, while including this term agrees within about $7\%$.

**Changes made:**
- **Corrected analytical derivation (Theorem 1, Sec. 1.3 of `SOLUTION.md` and Section 1 of `verify.py`):** Retained $\partial_x \langle u'^2 \rangle = u_\tau (du_\tau/dx)(2f + y^+ f') = -(u_\tau^3/\nu)\Lambda_{\mathrm{TBL}}(2f + y^+ f')$ in the exact 2D ZPG TBL streamwise RANS equation (and explicitly bounded higher-order terms: $-\nu\partial_x^2 U = O(\Lambda_{\mathrm{TBL}}^2 y^+)$, $-\partial_x \langle v'^2 \rangle = O(\Lambda_{\mathrm{TBL}}(y^+)^4)$, $\partial_x P_w/\rho = O(Re_\tau^{-1}(U_\infty^+)^{-4})$):
  - **Old (incomplete) total-stress identity:**
    $$1 - \tau^+_{\mathrm{TBL}}(y^+) = \Lambda_{\mathrm{TBL}}\int_0^{y^+} [U^+(\tilde{y}^+)]^2\,d\tilde{y}^+ = \frac{1}{3}\Lambda_{\mathrm{TBL}}(y^+)^3 + \dots, \qquad \Delta U^+_{\mathrm{TBL,growth}} = -\frac{1}{12}\Lambda_{\mathrm{TBL}}(y^+)^4 + \dots$$
  - **New (corrected exact inner-similarity) total-stress identity:**
    $$1 - \tau^+_{\mathrm{TBL}}(y^+) = \Lambda_{\mathrm{TBL}}\int_0^{y^+}\!\left([U^+(\tilde{y}^+)]^2 + 2f(\tilde{y}^+) + \tilde{y}^+ f'(\tilde{y}^+)\right) d\tilde{y}^+ = \Lambda_{\mathrm{TBL}}\!\left[\int_0^{y^+}\!\left([U^+(\tilde{y}^+)]^2 + f(\tilde{y}^+)\right) d\tilde{y}^+ + y^+ f(y^+)\right],$$
    yielding at leading order ($f(y^+) = A(y^+)^2 + B_3(y^+)^3 + O((y^+)^4)$ with $A = (\omega_{z,\mathrm{rms},w}^+)^2$):
    $$1 - \tau^+_{\mathrm{TBL}}(y^+) = \frac{1 + 4A}{3}\Lambda_{\mathrm{TBL}}(y^+)^3 + \frac{5}{4}B_3\Lambda_{\mathrm{TBL}}(y^+)^4 + O(\Lambda_{\mathrm{TBL}}(y^+)^5),$$
    $$\Delta U^+_{\mathrm{TBL,growth}}(y^+) = -\frac{1 + 4A}{12}\Lambda_{\mathrm{TBL}}(y^+)^4 - \frac{1}{4}B_3\Lambda_{\mathrm{TBL}}(y^+)^5 + O(\Lambda_{\mathrm{TBL}}(y^+)^6).$$
  - Explicitly incorporated $\tilde{c}_3^{\mathrm{TBL}} = c_3^{\mathrm{TBL}} + \frac{1+4A}{3}\Lambda_{\mathrm{TBL}}$ and $\tilde{c}_4^{\mathrm{TBL}} = c_4^{\mathrm{TBL}} + \frac{5}{4}B_3\Lambda_{\mathrm{TBL}}$ in Result 1 and Theorem 1, and added an explicit remark analyzing the finite-$Re_\tau$ non-similarity correction $-\frac{1}{U_\infty^+}\int_0^{y^+}(\partial f/\partial Re_\theta)\,d\tilde{y}^+$ (and its asymptotic scaling under both bounded dissipation and logarithmic wall-shear variance growth).
- **Direct 2D verification & Schlatter & Örlü (2010) DNS benchmark (Sections 1 and 2C of `verify.py`):**
  - Added exact complex-step 2D $(x,y)$ verification of $(U\partial_x U + V\partial_y U)^+ = -\Lambda U^{+2}$ (rel. err. $8.20 \times 10^{-16}$), $(\partial_x\langle u'^2 \rangle)^+ = -\Lambda(2f + y^+ f')$ ($3.55 \times 10^{-16}$), integration by parts ($3.52 \times 10^{-16}$), and the leading coefficient $1 + 4A$ ($1.00 \times 10^{-6}$ at $y^+ = 10^{-4}$).
  - Downloaded verbatim public Schlatter & Örlü (2010) DNS profiles (`vel_2000_dns.prof` through `vel_4060_dns.prof`) from `https://www.mech.kth.se/~pschlatt/DATA/` and embedded `uu` ($\langle u'^2 \rangle^+ = (u_{\mathrm{rms}}^+)^2$) and `omzrms_0` offline in `verify.py`.
  - **Old vs New DNS errors on $y^+ \in [5, 10]$ (using $\Lambda_V = \mathrm{mean}[V^+/(y^+ U^+)]$ on $[5, 50]$):**

| Station | $A = (\omega_{z,\mathrm{rms},w}^+)^2$ | $1 + 4A$ | Old error ($y^+ = 5\text{--}10$) | New similarity error ($y^+ = 5\text{--}10$) | With finite-$Re_\tau$ $\partial_{Re_\theta} f$ |
|---|---:|---:|---:|---:|---:|
| $Re_\theta = 3031.8$ ($Re_\tau = 974.18$) | $0.1782$ | $1.7126$ | $-41.56\%$ to $-31.51\%$ | **$-7.30\%$ to $-4.79\%$** | $-13.02\%$ to $-10.16\%$ |
| $Re_\theta = 3273.6$ ($Re_\tau = 1043.43$) | $0.1797$ | $1.7188$ | $-33.50\%$ to $-23.22\%$ | **$+5.91\%$ to $+6.97\%$** | **$-0.67\%$ to $+0.81\%$** |

  - Also documented $Re_\theta = 4061.4$ (where a small outflow-fringe linear wall-shear slope $2.033 \times 10^{-5} y^+$, $\alpha_{\mathrm{wall}} = +0.0259$, dominates $y^+ \lesssim 10$; subtracting it at $y^+ = 8$ improves agreement from $-39.8\%$ to $-11.2\%$) and confirmed improvement on $y^+ \in [30, 150]$ ($\Lambda_\tau$ vs $\Lambda_V$ improves from $+7.5\%$ to $+1.4\%$ at $Re_\theta = 3032$ and from $+17.6\%$ to $+10.4\%$ at $Re_\theta = 4061$).

---

## Additional Verification & Citation Cleanup

- Verified every cited arXiv paper and DNS repository URL directly; corrected minor bibliographic metadata from the prior draft (`V. Baxerres` instead of `M. Baxerres` for `arXiv:2311.11675`; exact title *"On the difficulty of determining Kármán 'constants' from direct numerical simulations"* for Monkewitz 2024 `arXiv:2402.14729`; exact title *"Uniform representation of the turbulent velocity profile in an open channel"* for Luchini 2023 `arXiv:2310.11542`; `W.-T. Bi` for `arXiv:2612.06983`), and updated `Comparison with known results` to record prior issue #12716.
