# PC-2072: Origin of normal-state Fermi arcs in underdoped cuprates: true gap closure versus strong scattering

# PC-002072 (PC-2072): Origin of Normal-State Fermi Arcs in Underdoped Cuprates — True Gap Closure versus Strong Scattering

## Result

We establish five analytical theorems governing ARPES gap-versus-scattering identifiability across single-lifetime (1L), two-lifetime Norman (NF), and sum-rule-consistent two-lifetime Dynes / Momentum-Resolved Dynes Phenomenology (MRDP) self-energies under finite Gaussian energy resolution $\sigma_R = \Delta E_{\mathrm{FWHM}}/(2\sqrt{2\ln 2})$ and finite momentum resolution $\Gamma_k = v_F \delta k$, and apply them quantitatively to published Bi-2212, Bi-2201, and triple-layer Bi-2223 datasets to classify the normal-state pseudogap window ($T_c < T < T^*$) into **three distinct quantitative regimes**:

### 1. Five Core Analytical Results (Proved Under Stated Spectral Models)

1. **Theorem 1 — Unconvolved ($\sigma_R = 0$) Peak-Merging Criteria, Forward-Scattering Anti-Broadening Paradox, and Exact Momentum-Resolution Equivalence:**
   - For the two-lifetime Norman formula ($\Sigma = -i\Gamma_1 + \Delta^2/(\omega+\varepsilon_k+i\Gamma_0)$) at $k = k_F$, the zero-energy curvature $A_{\mathrm{NF}}''(k_F, 0) > 0$ (unique symmetric twin peaks at $\pm\omega_{\mathrm{peak}}^{\mathrm{NF}}$) holds if and only if
     $$\Delta > \Delta_c^{\mathrm{NF}}(\Gamma_0, \Gamma_1) = \frac{\Gamma_0^{3/2}}{\sqrt{2\Gamma_0 + \Gamma_1}},$$
     generalizing the 1L Norman/Chubukov criterion $\Delta_c^{\mathrm{1L}} = \Gamma/\sqrt{3}$ ($\Gamma_0 = \Gamma_1 = \Gamma$).
   - For the physically consistent two-lifetime Dynes / MRDP Green's function $G_{\mathrm{MRDP}}(k_F, \omega) = (\omega+i\Gamma)/[\Omega(\omega)(\Omega(\omega)+i\Gamma_s)]$ with $\Omega(\omega) = \sqrt{(\omega+i\Gamma)^2-\Delta^2}$ ($\operatorname{Im}\Omega > 0$), pair-breaking rate $\Gamma > 0$, and pair-conserving forward-scattering rate $\Gamma_s \ge 0$, the exact curvature is
     $$A_{\mathrm{MRDP}}''(k_F, 0) = \frac{\Gamma\left[3\Delta^2(\omega_*+\Gamma_s)(2\omega_*+\Gamma_s) - 2\Gamma^2\omega_*^2\right]}{\pi\omega_*^5(\omega_*+\Gamma_s)^3}, \qquad \omega_* = \sqrt{\Delta^2 + \Gamma^2}.$$
     The unique threshold $\Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s)$ is **strictly decreasing** in $\Gamma_s$, dropping from $\Gamma/\sqrt{3} = 0.577350\,\Gamma$ ($\Gamma_s = 0$) to $0.340937\,\Gamma$ ($\Gamma_s = \Gamma$), $0.239547\,\Gamma$ ($\Gamma_s = 2\Gamma$), $0.126767\,\Gamma$ ($\Gamma_s = 5\Gamma$), and obeying $\Delta_c^{\mathrm{MRDP}} \sim \sqrt{2/3}\,\Gamma^2/\Gamma_s$ for $\Gamma_s \gg \Gamma$. Pair-conserving forward scattering *broadens* normal-state EDCs ($\Gamma_{\mathrm{tot}} = \Gamma + \Gamma_s$) yet *protects* the zero-energy dip and *shrinks* the apparent Fermi arc.
   - **Exact momentum-resolution equivalence:** Convolving $A_{\mathrm{1L}}(\varepsilon, \omega)$ with a Lorentzian momentum-resolution kernel $L_{\Gamma_k}(\varepsilon - \varepsilon_0)$ yields identically $A_{\mathrm{MRDP}}(\varepsilon_0, \omega; \Delta, \Gamma, \Gamma_s = \Gamma_k)$ for all $(\varepsilon_0, \omega)$, so intrinsic $\Gamma_s$ and Lorentzian momentum broadening $\Gamma_k$ enter additively as $\Gamma_s^{\mathrm{eff}} = \Gamma_s + \Gamma_k$ (Gaussian momentum resolution $\sigma_k$ produces the same dip-protection effect: e.g., at $\sigma_k = \Gamma$, $\Delta_c$ falls from $0.5774\,\Gamma$ to $0.3314\,\Gamma$ vs $0.3409\,\Gamma$ for Lorentzian $\Gamma_k = \Gamma$).

2. **Theorem 2 — Finite Gaussian Energy Resolution ($\sigma_R > 0$) Exact Criteria and Dip Visibility:**
   - For both 1L Voigt and two-lifetime NF under Gaussian convolution $S_{\sigma_R} = A * R_{\sigma_R}$, exact closed-form Faddeeva criteria determine $S_{\sigma_R}''(0) = 0$. For 1L Voigt, $\Delta_c^{\mathrm{1L}}(\Gamma, \sigma_R)$ interpolates strictly monotonically between $\Delta_c^{\mathrm{1L}}(0, \sigma_R) = \sigma_R \approx 0.42466\,\Delta E_{\mathrm{FWHM}}$ and $\Gamma/\sqrt{3}$ (e.g., $\Delta_c/\sigma_R = 1.33435$ at $\Gamma = \sigma_R$; $1.73778$ at $\Gamma = 2\sigma_R$; $2.68571$ at $\Gamma = 4\sigma_R$).
   - For finite-resolution MRDP, $\Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s, \sigma_R)$ remains strictly decreasing in $\Gamma_s$ for every $\sigma_R > 0$ and vanishes with the **exact closed-form asymptotic law**
     $$\Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s, \sigma_R) \sim \frac{\sqrt{2 / I_2(\Gamma, \sigma_R)}}{\Gamma_s}, \qquad I_2(\Gamma, \sigma_R) = \frac{1}{\sigma_R^4}\left[(1+y^2) - \frac{\sqrt{\pi}}{2}y(3+2y^2)\operatorname{erfcx}(y)\right], \quad y = \frac{\Gamma}{\sqrt{2}\sigma_R},$$
     reducing to $\sqrt{2}\,\sigma_R^2/\Gamma_s$ as $\Gamma \to 0$ and $\sqrt{2/3}\,\Gamma^2/\Gamma_s$ as $\sigma_R \to 0$.
   - Including finite experimental dip visibility $L = 1 - S_{\sigma_R}(0)/S_{\max} \ge \epsilon_{\mathrm{dip}}$ and constant background fraction $b = B/(S_{\max}+B)$ separates the mathematical curvature threshold $\Delta_c$ from the practical observability threshold $\Delta_{\mathrm{vis}}$ (e.g., at $\sigma_R/\Gamma = 0.5, \Gamma_s/\Gamma = 2$: $\Delta_c = 0.436\,\Gamma$, $\Delta_{\mathrm{vis}}(5\%) = 0.694\,\Gamma$, $\Delta_{\mathrm{vis}}(5\%, b=0.3) = 0.753\,\Gamma$, $\Delta_{\mathrm{vis}}(10\%) = 0.824\,\Gamma$).

3. **Theorem 3 — Exact Non-Perturbative Fermi-Dirac-Division Shift-Symmetry & Slope Theorem:**
   - For *any* even (particle-hole symmetric) spectral function $A(k_F, \omega) = A(k_F, -\omega)$, Gaussian resolution $\sigma_R > 0$, and temperature $T > 0$, the resolution-convolved FD-divided EDC $g_{\mathrm{conv}}(\omega) = [(f_T A) * R_{\sigma_R}](\omega)/(f_T * R_{\sigma_R})(\omega)$ satisfies the **exact non-perturbative functional symmetry**
     $$g_{\mathrm{conv}}\!\left(\omega_s + \delta\right) \equiv g_{\mathrm{conv}}\!\left(\omega_s - \delta\right) \qquad \forall\,\delta \in \mathbb{R}, \qquad \omega_s \equiv \frac{\sigma_R^2}{2k_B T} = \frac{\Delta E_{\mathrm{FWHM}}^2}{16(\ln 2)\,k_B T}.$$
   - Consequently: (i) every gapless symmetric metal peaks strictly above $E_F$ at $\omega_{\mathrm{peak}}^{\mathrm{conv}} \equiv +\omega_s$ (e.g., $+5.232$ meV at $\Delta E = 20$ meV, $80$ K; $+0.251$ meV at $\Delta E = 6$ meV, $150$ K); (ii) every bimodal symmetric superconductor has **identical** occupied and unoccupied peak heights ($h_+ \equiv h_-$) in $g_{\mathrm{conv}}$, with dip minimum at $+\omega_s$ and rigid peak-position offset $\omega_+ - |\omega_-| \equiv 2\omega_s = \sigma_R^2/(k_B T)$; (iii) its effective resolution kernel $\propto \operatorname{sech}(u/2k_B T) e^{-u^2/2\sigma_R^2}$ is strictly sharper than $R_{\sigma_R}$ ($\Delta_c^{\mathrm{FD-conv}}(T) < \Delta_c^{\mathrm{sym}}$, e.g., $9.105$ vs $10.087$ meV for $\Gamma = 5$ meV, $\Delta E = 20$ meV, $80$ K); and (iv) dividing by the *bare* Fermi function $g_{\mathrm{bare}}(\omega) = [(f_T A) * R_{\sigma_R}](\omega)/f_T(\omega)$ multiplies $g_{\mathrm{conv}}$ by $\chi(\omega) \to \exp[\sigma_R^2/(2 k_B^2 T^2)] > 1$ at $\omega \gg k_B T$, artificially *amplifying* (never suppressing) the unoccupied peak height ($+19.1\%$ at $\Delta E = 6$ meV, $50$ K; $+2.0\%$ at $150$ K; $+1.1\%$ at $200$ K).

4. **Theorem 4 — Exact Thermal Invariance, Global Strict Dip Immunity, and Gaussian-Subordination Inversion of TDoS / $D_{\mathrm{MDC}}(E_F, T)$:**
   - Under locally linear dispersion and constant matrix element, the resolution-convolved MDC area at $E_F$ satisfies $D_{\mathrm{MDC}}^{\sigma_R, T}(E_F) \equiv (\rho_{\mathrm{Dynes}} * R_{\sigma_R})(0)$, identically independent of both temperature $T$ and pair-conserving forward scattering $\Gamma_s$ (and Lorentzian $\Gamma_k$).
   - By exact Fourier–Bessel transformation and Lévy Gaussian subordination, for **all** $\Delta > 0, \Gamma \ge 0, \sigma_R > 0$:
     $$\delta D(\Delta, \Gamma, \sigma_R) = 1 - D_{\mathrm{MDC}}^{\sigma_R}(E_F) = \frac{2}{\sqrt{\pi}}\int_0^\infty e^{-x^2}\left[1 - \exp\!\left(-\frac{\Delta^2}{2\sigma_R^2 + \Gamma^2/x^2}\right)\right]dx > 0,$$
     $$\left[\rho_{\mathrm{Dynes}} * R_{\sigma_R}\right]''(0) = \frac{2\Delta^2}{\sqrt{\pi}}\int_0^\infty \frac{e^{-x^2}}{\left(\sigma_R^2 + \frac{\Gamma^2}{2x^2}\right)^2}\exp\!\left(-\frac{\Delta^2}{2\sigma_R^2 + \Gamma^2/x^2}\right)dx > 0.$$
     Together with the spectral sum rule $\int_{-\infty}^\infty [\rho_{\mathrm{Dynes}}(\omega) - 1]\,d\omega = 0$, this proves **global dip immunity**: the smoothed TDoS possesses a strict zero-energy minimum and twin peaks strictly above $1$ for **every** $\Delta > 0$, regardless of how large $\Gamma/\Delta$ or $\sigma_R/\Delta$ is. Its detection limit is strictly noise-driven ($\delta D \le \epsilon \iff \Delta \le \Delta_{\max}(\Gamma, \sigma_R, \epsilon)$).

5. **Theorem 5 — Line-Shape $L^2$ / Cramér–Rao Identifiability Inside the Single-Peaked Arc ($\Delta < \Delta_c$):**
   - Fitting a single-peaked gapped $k_F$-EDC ($\sigma_R = 0$) with a gapless Lorentzian inflates the width by $\Gamma_{\mathrm{eff}}/\Gamma = 1 + (\Delta/\Gamma)^2 + O(\Delta^4/\Gamma^4)$ (free amplitude) or $1 + \frac{3}{4}(\Delta/\Gamma)^2$ (unit area), absorbing $91.3\%$ (or $75\%$) of the $L^2$ variance and leaving exact Laguerre minimal residuals $\eta_{\mathrm{EDC}}^{\mathrm{free}} = \frac{1}{4}(\Delta/\Gamma)^2$ and $\eta_{\mathrm{EDC}}^{\mathrm{norm}} = \frac{\sqrt{6}}{8}(\Delta/\Gamma)^2$ (exact numerical $\eta_{\mathrm{EDC}}^{\mathrm{free}} = 7.62\%$ even at $\Delta = \Delta_c = \Gamma/\sqrt{3}$, vs TDoS $\delta D = 13.40\%$).
   - Under finite resolution $\sigma_R$, if $\sigma_{\mathrm{eff}}$ is treated as a free Gaussian fit width ($\Gamma \ll \sigma_R$), the entire $O(\Delta^2)$ signal is absorbed into $\sigma_{\mathrm{eff}}^2 = \sigma_R^2 + \Delta^2$, collapsing the residual to fourth order via the exact Hermite projection $\eta_{\mathrm{free}\text{-}\sigma} = \frac{1}{4\sqrt{6}}(\Delta/\sigma_R)^4 \approx 0.1021\,(\Delta/\sigma_R)^4$ (e.g., at $\Delta = 4$ meV, $\Gamma = 2$ meV, $\Delta E = 20$ meV: $\eta_{\mathrm{fix}} = 2.43\%$ requiring $\mathrm{SNR}_{\min}(3\sigma) = 28.6$, $\eta_{\mathrm{free}} = 0.258\%$ requiring $\mathrm{SNR}_{\min} = 269.2$, whereas TDoS depletion is $\delta D = 7.96\%$).

### 2. Quantitative Three-Regime Classification of Published Bi-Based Cuprates

| Regime | Physical Nature of Near-Nodal Arc | Published Bi-Cuprate Compositions & $T$ Windows | Key Quantitative Proof / Bounds (`verify.py`) |
|---|---|---|---|
| **Regime I** ($T_c < T < T_{\mathrm{pair}}$) | **Apparent arc / filled finite $d$-wave gap** ($\Delta(\theta) > 0$ up to point node; single $k_F$-EDC peak caused by $\Gamma$ and/or $\sigma_R$, mitigated by $\Gamma_s$) | **Bi-2212:** OP92 ($92\text{--}135$ K, Kondo 2015 / Herman 2026); UD85 ($85\text{--}119$ K) & OP91 ($91\text{--}114$ K, Reber 2013); UD65 ($65\text{--}75$ K) & UD67 ($67\text{--}150$ K, Reber 2012); UD80 ($80\text{--}115$ K, Kanigel 2007); OP93 ($93\text{--}155$ K, Kondo 2013). **Bi-2201:** OP32 ($32\text{--}120$ K, Kondo 2013). **Bi-2223:** UD64/UD70/UD75/UD80 IP ($T_c < T \le T_{\mathrm{pair}}^{\mathrm{IP}} \approx 100\text{--}150$ K, Ideta 2025). | • **Direct verification of Theorem 1 paradox (Bi-2212 OP92, Kondo 2015 / Herman 2026 Figs. 13–14, $\Delta E = 1.4$ meV):** At $\theta = 4.4^\circ, 92$ K ($\Delta = 1.6, \Gamma = 3.6, \Gamma_s = 8.0$ meV) and $\theta = 10^\circ, 94$ K ($\Delta = 3.1, \Gamma = 6.0, \Gamma_s = 10.5$ meV), 1L predicts $\Delta_c^{\mathrm{1L}}(\Gamma) = 2.24$ and $3.56$ meV $> \Delta$ ($L_{\mathrm{1L}} = 0\%$, single peak), whereas MRDP gives $\Delta_c^{\mathrm{MRDP}} = 0.91$ and $1.62$ meV $< \Delta$, predicting $L = 3.41\%$ ($\omega_p = \pm 2.68$ meV) and $5.47\%$ ($\omega_p = \pm 4.67$ meV), matching the observed double peaks.<br>• **Bi-2223 UD75 IP at $150$ K (Ideta 2025 Fig. 4a, S4c; $\mathrm{FWHM} \approx 55$ meV $\implies \Gamma_{\mathrm{tot}} = 27.02\text{--}27.25$ meV, $\Delta E = 5\text{--}7$ meV, $\Delta_0 = 70\text{--}80$ meV):** 1L predicts $\Delta_c^{\mathrm{1L}} = 16.02\text{--}16.15$ meV ($\phi_c = 6.2^\circ$, zero dip at $\phi = 1.7^\circ, 3.3^\circ, 5.0^\circ$), refuted by Fig. 4a. MRDP constrains clean-IP pair breaking to $\Gamma(150\text{ K}) \le 13.7\text{--}14.2$ meV ($L \ge 5\%$) and $\le 11.9\text{--}12.4$ meV ($L \ge 10\%$) at $\phi = 3.3^\circ$ ($\Gamma_s \ge 13\text{--}15$ meV, $\Gamma/\Gamma_{\mathrm{tot}} \le 0.45\text{--}0.52$; Planckian $\Gamma = 0.6 k_B T = 7.76$ meV gives $L = 29.4\text{--}32.8\%$ at $3.3^\circ$ and $4.9\text{--}7.2\%$ at $1.7^\circ$). Similarly, UD80 IP at $96$ K ($\Gamma_{\mathrm{tot}} = 12.26$ meV) refutes 1L ($\Delta_c^{\mathrm{1L}} = 7.91 > \Delta(2.7^\circ) = 7.06$ meV) while MRDP ($\Delta_c = 2.56 < \Delta(1.5^\circ) = 3.93$ meV) explains the point node.<br>• **Reber 2013 UD85 $\theta = 12^\circ$ ($\Delta E = 4$ meV):** At $90$ K ($\Delta = 8.3, \Gamma = 11.9, \Gamma_s \approx 14$ meV), MRDP gives $L = 10.5\%$ ($7.4\%$ at $b = 0.3$); at $100$ K ($\Delta = 6.8, \Gamma = 16.5, \Gamma_s \approx 16$ meV), $L$ collapses to $0.32\%$ (single peak in Fig. 2e) while TDoS retains $\delta D = 7.37\%$ (Fig. 2b). |
| **Regime II** ($T_{\mathrm{pair}} < T < T^*$) | **True near-nodal gap closure or strong non-$d$-wave suppression** (distinct from an isotropically damped $d$-wave pairing gap) | **Bi-2212:** OP93 ($155 < T < 245$ K, Kondo 2013); OP91 ($139$ K $> T_{\mathrm{close}} = 114$ K, Reber 2013 Fig. 3a). **Bi-2201:** OP32 ($120 < T < 185$ K, Kondo 2013). **Bi-2223:** UD75 IP ($T = 200$ K, Ideta 2025 Figs. 4a, S4b); OPT110/OD110 IP ($132$ K, Ideta 2025 Fig. 2b). | • **Kondo 2013 Bi-2212 OP93 at $165$ K ($\Delta E = 10$ meV, $\sigma_R = 3.90\text{--}4.25$ meV, $\Delta_0 = 38$ meV):** Antinodal $\delta D(0^\circ) = 0.20\text{--}0.22$ fixes $\Gamma_{\mathrm{AN}} = 47.0\text{--}50.4$ meV. An unmodified $d$-wave gap at the first arc point ($\phi = 25^\circ, \theta = 20^\circ, \Delta_d = 24.43$ meV) predicts $\delta D = 9.90\text{--}11.08\%$ (isotropic $\Gamma$) or $27.6\text{--}29.8\%$ ($\Gamma_{\mathrm{arc}} = 0.5\Gamma_{\mathrm{AN}}$), **refuted by $3.3\times\text{--}9.9\times$** against the flat observed $|\delta D| \le 3\%$ (strict upper bound $\Delta(20^\circ) \le 11.9\text{--}12.7$ meV, $\le 49\text{--}52\%$ of $\Delta_d$, at $\epsilon = 3\%$; saving $\Delta_d$ requires an inverted anisotropy $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.93\text{--}2.07$, opposite to cuprate measurements). At $180$ K: $\delta D_{\mathrm{iso}} = 6.71\%$ ($2.24\times$ above $3\%$), $\Delta(20^\circ) \le 15.86$ meV ($64.9\%$ of $\Delta_d$).<br>• **Kondo 2013 Bi-2201 OP32 at $140$ K ($\Delta_0 = 34$ meV):** Antinodal $\delta D(0^\circ) = 0.144\text{--}0.160$ fixes $\Gamma_{\mathrm{AN}} = 52.3\text{--}56.0$ meV; at the arc edge ($\phi = 21^\circ, \theta = 24^\circ, \Delta_d = 25.27$ meV), isotropic $\Gamma$ predicts $\delta D = 8.76\text{--}9.83\%$ ($2.9\times\text{--}3.3\times$ above $3\%$), giving $\Delta(24^\circ) \le 13.2\text{--}14.1$ meV ($52\text{--}56\%$ of $\Delta_d$; requires $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.80\text{--}1.92$).<br>• **Ideta 2025 Bi-2223 UD75 IP ($150 \to 200$ K):** Theorem 3 proves FD division at $200$ K ($\Delta E = 6$ meV) gives $0.00\%$ ($g_{\mathrm{conv}}$) or $-0.38\%$ opposite-sign ($g_{\mathrm{bare}}$) peak-height asymmetry and only $+0.19$ meV shift; therefore the pronounced unoccupied-peak suppression at $\phi = 9.6^\circ$ (Fig. S4b) is strictly intrinsic particle-hole symmetry breaking, while merging $\phi = 5.0^\circ$ ($\Delta = 13.02$ meV) by scattering alone would require a discontinuous jump to $\Gamma(200\text{ K}) \ge 21.3\text{--}28.2$ meV. |
| **Regime III** (Unidentifiable Zone) | **Resolution- or noise-limited unidentifiable window** (single $k_F$-EDC cannot separate $\Delta = 0$ from $\Delta > 0$ at available SNR; TDoS/$D_{\mathrm{MDC}}$ required) | Near-node sub-arc region $\Delta(\theta) < \Delta_{\mathrm{vis}}$ whenever $\mathrm{SNR} < \mathrm{SNR}_{\min}(3\sigma) = 3/(\sqrt{N_{\mathrm{eq}}}\,\eta_{\mathrm{EDC}})$, and below the TDoS noise floor $\Delta(\theta) \le \Delta_{\max}(\Gamma, \sigma_R, \epsilon)$ (e.g., the $\lesssim 20\%$ FS near-nodal uncertainty window in Kondo 2013 below $T_{\mathrm{arc}}$). | For Kanigel 2007 ($\Delta E = 20$ meV, $\Delta = 4$ meV, $\Gamma = 2$ meV), $\eta_{\mathrm{fix}} = 2.43\%$ ($\mathrm{SNR}_{\min} = 28.6$) and $\eta_{\mathrm{free}} = 0.258\%$ ($\mathrm{SNR}_{\min} = 269.2$), whereas TDoS gives $\delta D = 7.96\%$. |

---

## Claim

`partial result`

**Scope of what IS proved versus what is NOT proved:**
- **Strictly proved (mathematical theorems):** Theorems 1–5 are proved exactly within the stated spectral-function models (1L BCS/Chubukov/Norman, two-lifetime NF, consistent two-lifetime Dynes/MRDP, Gaussian instrumental energy resolution $R_{\sigma_R}$, Lorentzian/Gaussian momentum resolution, and locally linear dispersion with constant matrix element for TDoS/$D_{\mathrm{MDC}}$).
- **Quantitatively established from published data (conditional on the stated spectral models and published error bars):** (a) Refutation of the 1L Chubukov/Norman peak-merging model in both Bi-2212 OP92 (Kondo 2015 / Herman 2026) and triple-layer Bi-2223 UD75/UD80 IP (Ideta 2025), establishing forward-scattering dip protection (Regime I); (b) quantitative refutation of an isotropically damped ($\Gamma(\theta_{\mathrm{arc}}) \le \Gamma_{\mathrm{AN}}$) $d$-wave gap across the Fermi arc in Bi-2212 OP93 ($165\text{--}180$ K) and Bi-2201 OP32 ($140$ K) (Kondo 2013), and proof that the $150 \to 200$ K loss of electron-hole symmetry in Bi-2223 UD75 IP (Ideta 2025) cannot be an FD-division resolution artifact (Regime II); and (c) explicit identifiability boundaries (Regime III).
- **What is NOT proved:** We do not provide a microscopic first-principles derivation of the competing pseudogap order parameter in Regime II (e.g., distinguishing Yang–Rice–Zhang pockets, charge/pair density wave, or Mott physics), nor do we re-fit unpublished raw pixel-level ARPES spectra; in addition, inside Regime II our TDoS inversion proves $\Delta(\theta_{\mathrm{arc}}) \le \Delta_{\max} \approx 0.49\text{--}0.56\,\Delta_d(\theta_{\mathrm{arc}})$ (strongly suppressed below $d$-wave, consistent with $\Delta = 0$) rather than mathematically excluding a very small residual gap below the $\epsilon \approx 3\%$ $D_{\mathrm{MDC}}$ noise floor, and an extreme inverted pair-breaking anisotropy $\Gamma(\theta_{\mathrm{arc}})/\Gamma_{\mathrm{AN}} \gtrsim 1.8\text{--}2.1$ remains a logical (though empirically contradicted) loophole.

---

## Which open part

PC-002072 (posed in Fradkin, Kivelson, and Tranquada, Rev. Mod. Phys. **87**, 457 (2015), Sec. VI.1; restated as open in Proust and Taillefer, Annu. Rev. Condens. Matter Phys. **10**, 409 (2019), Future Issues item 3, and Sobota, He, and Shen, Rev. Mod. Phys. **93**, 025006 (2021), Sec. IV.D.1; advanced experimentally by Ideta et al., Nature Communications **16**, 9470 (2025), Fig. 4) asks:

> For specified compositions and temperatures in the window $T_c < T < T^*$ of underdoped Bi-based cuprates, determine whether the underlying near-nodal gap vanishes along a finite segment or remains finite away from the node with the spectral dip filled by scattering or pair breaking; use the measured line shape and instrumental energy resolution to distinguish gap size from lifetime effects and identify the regimes in which each interpretation applies.

Specifically, four concrete gaps remained open in the published record through November 2026:
1. **No exact peak-merging or dip-visibility theory beyond the unconvolved single-lifetime ($\Gamma_0 = \Gamma_1, \sigma_R = 0$) threshold $\Delta_c^{\mathrm{1L}} = \Gamma/\sqrt{3}$** of Norman et al. (PRB 2007) and Chubukov et al. (PRB 2007). Neither the two-lifetime NF, nor the consistent two-lifetime MRDP model (Herman & Hlubina 2017, 2026), nor finite energy/momentum resolution $(\sigma_R, \Gamma_k)$ had exact peak-merging criteria; in particular, the opposite dip-protecting role of forward scattering $\Gamma_s$ had not been derived.
2. **No exact theory of resolution-induced bias in Fermi-Dirac-divided EDCs** ($g_{\mathrm{conv}}$ and $g_{\mathrm{bare}}$) used by Lee et al. (2007), He et al. (2021), and Ideta et al. (2025) to diagnose Fermi arcs and electron-hole symmetry/asymmetry.
3. **No global mathematical proof of dip immunity and thermal invariance for TDoS / $D_{\mathrm{MDC}}(E_F, T)$** across all $(\Delta > 0, \Gamma \ge 0, \sigma_R > 0)$, nor an exact inversion formula yielding noise-limited upper bounds $\Delta_{\max}(\Gamma, \sigma_R, \epsilon)$ in Regime II.
4. **No unified quantitative reconciliation** explaining simultaneously why Bi-2212 OP92 (Kondo 2015) and Bi-2223 UD75/UD80 IP (Ideta 2025) preserve point nodes despite large total EDC widths, why Reber (2012/2013) and Kanigel (2007) observe apparent arcs right above $T_c$, and why Kondo (2013) and Ideta (2025, $200$ K) demonstrate genuine departure from an isotropically damped $d$-wave gap above $T_{\mathrm{pair}}$.

We directly resolve all four parts within the phenomenological ARPES line-shape framework.

---

## Derivation

Throughout, energy $\omega$ is measured from the chemical potential $E_F$, $\beta = 1/(k_B T)$, $R_{\sigma_R}(\omega) = (2\pi\sigma_R^2)^{-1/2} e^{-\omega^2/(2\sigma_R^2)}$ is the Gaussian instrumental energy resolution with $\sigma_R = \Delta E_{\mathrm{FWHM}}/(2\sqrt{2\ln 2})$, and $S_{\sigma_R}(\omega) = (A * R_{\sigma_R})(\omega)$.

### Proof of Theorem 1 (Unconvolved Criteria, Forward-Scattering Paradox, and Momentum-Resolution Identity)

**1a. Two-lifetime Norman Formula (NF).** At $k = k_F$ ($\varepsilon_k = 0$),
$$G_{\mathrm{NF}}(k_F, \omega) = \frac{\omega + i\Gamma_0}{(\omega + i\Gamma_0)(\omega + i\Gamma_1) - \Delta^2}, \qquad \Gamma_0, \Gamma_1 > 0.$$
Taking $A_{\mathrm{NF}}(k_F, \omega) = -\frac{1}{\pi}\operatorname{Im} G_{\mathrm{NF}}(k_F, \omega)$ and setting $u = \omega^2$, $c = \Delta^2 + \Gamma_0\Gamma_1 > 0$, $B = (\Gamma_0 + \Gamma_1)^2 - 2c$, we obtain
$$\pi A_{\mathrm{NF}}(k_F, \omega) = \frac{\Gamma_0 c + \Gamma_1 u}{c^2 + B u + u^2}.$$
Differentiating with respect to $u$:
$$\pi \frac{d A_{\mathrm{NF}}}{du} = \frac{-\Gamma_1 u^2 - 2\Gamma_0 c\, u + (\Gamma_1 c^2 - \Gamma_0 c B)}{(c^2 + B u + u^2)^2}.$$
Evaluating $\Gamma_1 c - \Gamma_0 B = c(2\Gamma_0 + \Gamma_1) - \Gamma_0(\Gamma_0 + \Gamma_1)^2 = (\Delta^2 + \Gamma_0\Gamma_1)(2\Gamma_0 + \Gamma_1) - \Gamma_0(\Gamma_0^2 + 2\Gamma_0\Gamma_1 + \Gamma_1^2) = \Delta^2(2\Gamma_0 + \Gamma_1) - \Gamma_0^3$, both cross terms cancel identically. Since $A_{\mathrm{NF}}''(k_F, 0) = 2 \left.\frac{d A_{\mathrm{NF}}}{du}\right|_{u=0}$:
$$A_{\mathrm{NF}}''(k_F, 0) = \frac{2}{\pi}\frac{\Delta^2(2\Gamma_0 + \Gamma_1) - \Gamma_0^3}{(\Delta^2 + \Gamma_0\Gamma_1)^3}.$$
Moreover, the numerator of $dA_{\mathrm{NF}}/du$ is a quadratic in $u > 0$ with leading coefficient $-\Gamma_1 < 0$, linear coefficient $-2\Gamma_0 c < 0$, and constant term $c[\Delta^2(2\Gamma_0+\Gamma_1) - \Gamma_0^3]$. By Descartes' rule of signs, $A_{\mathrm{NF}}(k_F, \omega)$ is strictly unimodal for $\Delta \le \Delta_c^{\mathrm{NF}}$ and strictly bimodal for $\Delta > \Delta_c^{\mathrm{NF}}$, where
$$\Delta_c^{\mathrm{NF}}(\Gamma_0, \Gamma_1) = \frac{\Gamma_0^{3/2}}{\sqrt{2\Gamma_0 + \Gamma_1}}, \qquad \omega_{\mathrm{peak}}^{\mathrm{NF}} = \pm\sqrt{\frac{\sqrt{\Gamma_0^2 c^2 + \Gamma_1 c\left[\Delta^2(2\Gamma_0+\Gamma_1) - \Gamma_0^3\right]} - \Gamma_0 c}{\Gamma_1}}.$$
Setting $\Gamma_0 = \Gamma_1 = \Gamma$ recovers $\Delta_c^{\mathrm{1L}} = \Gamma/\sqrt{3}$ and $\omega_{\mathrm{peak}}^{\mathrm{1L}} = \pm\sqrt{2\Delta\sqrt{\Delta^2+\Gamma^2}-\Delta^2-\Gamma^2}$ (Chubukov et al. PRB 2007).

**1b. Consistent Two-Lifetime Dynes / MRDP Model.** From Herman & Hlubina (PRB 2017; PRB 2026, Eqs. 1 and 6),
$$G_{\mathrm{MRDP}}(\mathbf{k}, \omega) = \frac{U^2(\omega)}{\Omega(\omega) + i\Gamma_s - \varepsilon_{\mathbf{k}}} + \frac{V^2(\omega)}{\Omega(\omega) + i\Gamma_s + \varepsilon_{\mathbf{k}}}, \qquad U^2(\omega) + V^2(\omega) = \frac{\omega + i\Gamma}{\Omega(\omega)},$$
with $\Omega(\omega) = \sqrt{(\omega + i\Gamma)^2 - \Delta^2} = \Omega_1(\omega) + i\Omega_2(\omega)$, $\Omega_1$ odd, $\Omega_2 > 0$ even. At $\varepsilon_{\mathbf{k}} = 0$:
$$G_{\mathrm{MRDP}}(k_F, \omega) = \frac{\omega + i\Gamma}{\Omega(\omega)\,[\Omega(\omega) + i\Gamma_s]}.$$
Let $a \equiv \omega_* = \sqrt{\Delta^2 + \Gamma^2} > 0$ and $b \equiv a + \Gamma_s > 0$. Expanding $\Omega(\omega) = i a \sqrt{1 - (2i\Gamma\omega + \omega^2)/a^2}$ for $|\omega| < a$:
$$\Omega(\omega) = i a + \frac{\Gamma}{a}\omega - i\frac{\Delta^2}{2a^3}\omega^2 + O(\omega^3).$$
Expanding both factors in $G_{\mathrm{MRDP}}(k_F, \omega)$ to $O(\omega^2)$:
$$\frac{\omega + i\Gamma}{\Omega(\omega)} = \frac{\Gamma}{a} - i\frac{\Delta^2}{a^3}\omega + \frac{3\Gamma\Delta^2}{2a^5}\omega^2 + O(\omega^3),$$
$$\frac{1}{\Omega(\omega) + i\Gamma_s} = -\frac{i}{b}\left[1 + \frac{i\Gamma}{ab}\omega + \left(\frac{\Delta^2}{2a^3 b} - \frac{\Gamma^2}{a^2 b^2}\right)\omega^2 + O(\omega^3)\right].$$
Multiplying and extracting $-\frac{1}{\pi}\operatorname{Im} G_{\mathrm{MRDP}}(k_F, \omega)$ gives $A_{\mathrm{MRDP}}(k_F, 0) = \frac{\Gamma}{\pi ab}$ and
$$A_{\mathrm{MRDP}}''(k_F, 0) = \frac{2\Gamma}{\pi ab}\left(\frac{3\Delta^2}{2a^4} + \frac{3\Delta^2}{2a^3 b} - \frac{\Gamma^2}{a^2 b^2}\right) = \frac{\Gamma\left[3\Delta^2(a+\Gamma_s)(2a+\Gamma_s) - 2\Gamma^2 a^2\right]}{\pi a^5(a+\Gamma_s)^3}.$$
In dimensionless variables $x = \Delta/\Gamma \ge 0$, $s = \Gamma_s/\Gamma \ge 0$, $r = \sqrt{1 + x^2} \ge 1$, the sign of $A_{\mathrm{MRDP}}''(k_F, 0)$ equals the sign of
$$h_s(r) \equiv 3\left(1 - \frac{1}{r^2}\right)(r + s)(2r + s) - 2.$$
Because $1 - r^{-2}$, $r + s$, and $2r + s$ are strictly positive and strictly increasing on $r \in (1, \infty)$ for all $s \ge 0$, $h_s(r)$ increases strictly from $-2$ at $r = 1$ to $+\infty$ as $r \to \infty$, guaranteeing a **unique** threshold $r_c(s) > 1$ ($\Delta_c^{\mathrm{MRDP}} = \Gamma\sqrt{r_c^2 - 1}$). Since $h_s(r)$ is strictly increasing in $s$ for every fixed $r > 1$, $\Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s)$ is **strictly decreasing** in $\Gamma_s$. At $s = 0$, $6(r^2 - 1) = 2 \implies x_c = 1/\sqrt{3}$. For $s \gg 1$, $r_c \to 1$ yields $3 x_c^2 (1+s)(2+s) = 2(1+x_c^2) \implies x_c = \sqrt{2/3}\,s^{-1}(1 - \frac{3}{2}s^{-1} + O(s^{-2}))$.

**1c. Exact Momentum-Resolution Contour Identity.** Consider $G_{\mathrm{MRDP}}(\varepsilon, \omega; \Delta, \Gamma, \Gamma_s)$ convolved in band energy $\varepsilon$ with a Lorentzian momentum-resolution kernel $L_{\Gamma_k}(\varepsilon - \varepsilon_0) = \frac{1}{\pi}\frac{\Gamma_k}{(\varepsilon-\varepsilon_0)^2 + \Gamma_k^2}$ ($\Gamma_k = v_F\delta k > 0$). Decompose $L_{\Gamma_k}(\varepsilon - \varepsilon_0) = \frac{1}{2\pi i}\left(\frac{1}{\varepsilon - \varepsilon_0 - i\Gamma_k} - \frac{1}{\varepsilon - \varepsilon_0 + i\Gamma_k}\right)$. Because $\operatorname{Im}(\Omega(\omega) + i\Gamma_s) = \Omega_2(\omega) + \Gamma_s > 0$:
- The pole of $\frac{U^2(\omega)}{\Omega + i\Gamma_s - \varepsilon}$ lies in the upper half $\varepsilon$-plane; closing the contour in the lower half-plane picks up only the residue at $\varepsilon = \varepsilon_0 - i\Gamma_k$, giving $\frac{U^2(\omega)}{\Omega + i(\Gamma_s + \Gamma_k) - \varepsilon_0}$.
- The pole of $\frac{V^2(\omega)}{\Omega + i\Gamma_s + \varepsilon}$ lies in the lower half $\varepsilon$-plane; closing in the upper half-plane picks up only $\varepsilon = \varepsilon_0 + i\Gamma_k$, giving $\frac{V^2(\omega)}{\Omega + i(\Gamma_s + \Gamma_k) + \varepsilon_0}$.

Taking $-\frac{1}{\pi}\operatorname{Im}$ proves the exact semigroup identity
$$(L_{\Gamma_k} *_\varepsilon A_{\mathrm{MRDP}})(\varepsilon_0, \omega; \Delta, \Gamma, \Gamma_s) \equiv A_{\mathrm{MRDP}}(\varepsilon_0, \omega; \Delta, \Gamma, \Gamma_s + \Gamma_k),$$
and in particular $(L_{\Gamma_k} *_\varepsilon A_{\mathrm{1L}})(\varepsilon_0, \omega) \equiv A_{\mathrm{MRDP}}(\varepsilon_0, \omega; \Delta, \Gamma, \Gamma_k)$. Physically, this explains the forward-scattering anti-broadening paradox: as $\Gamma_s \to \infty$, $G_{\mathrm{MRDP}}(k_F, \omega) \to \frac{-i}{\Gamma_s}\frac{\omega+i\Gamma}{\Omega(\omega)}$, so $A_{\mathrm{MRDP}}(k_F, \omega) \to \frac{1}{\pi\Gamma_s}\rho_{\mathrm{Dynes}}(\omega; \Delta, \Gamma)$, transforming the $k_F$-EDC into the dip-immune Dynes density of states.

### Proof of Theorem 2 (Finite Gaussian Energy Resolution $\sigma_R > 0$)

**2a. Exact Faddeeva Criteria for 1L Voigt and Two-Lifetime NF.** Setting $\bar{\Gamma} = (\Gamma_0 + \Gamma_1)/2$, $\delta\Gamma = (\Gamma_0 - \Gamma_1)/2$, and $\tilde{\Delta} = \sqrt{\Delta^2 - \delta\Gamma^2}$ (either real or purely imaginary $i\kappa$ with $|\kappa| < |\delta\Gamma| < \bar{\Gamma}$), partial fractions give
$$G_{\mathrm{NF}}(k_F, \omega) = \frac{1}{2}\left[\frac{1 + i\delta\Gamma/\tilde{\Delta}}{\omega - \tilde{\Delta} + i\bar{\Gamma}} + \frac{1 - i\delta\Gamma/\tilde{\Delta}}{\omega + \tilde{\Delta} + i\bar{\Gamma}}\right].$$
Both poles $z_p = \pm\tilde{\Delta} - i\bar{\Gamma}$ satisfy $\operatorname{Im}(z_p) < 0$ for all $\Gamma_0, \Gamma_1 > 0$. Using the Hilbert–Gaussian convolution identity $\int_{-\infty}^\infty \frac{R_{\sigma_R}(\omega-u)}{u - z_p}\,du = -\frac{i\sqrt{\pi}}{\sqrt{2}\sigma_R} w\!\left(\frac{\omega - z_p}{\sqrt{2}\sigma_R}\right)$, where $w(z) = e^{-z^2}\operatorname{erfc}(-iz)$ satisfies $w''(z) = (4z^2 - 2)w(z) - \frac{4i}{\sqrt{\pi}}z$:
$$S_{\sigma_R}^{\mathrm{NF}}(\omega) = \frac{1}{2\sqrt{2\pi}\sigma_R}\operatorname{Re}\!\left[\left(1 + \frac{i\delta\Gamma}{\tilde{\Delta}}\right)w\!\left(\frac{\omega-\tilde{\Delta}+i\bar{\Gamma}}{\sqrt{2}\sigma_R}\right) + \left(1 - \frac{i\delta\Gamma}{\tilde{\Delta}}\right)w\!\left(\frac{\omega+\tilde{\Delta}+i\bar{\Gamma}}{\sqrt{2}\sigma_R}\right)\right],$$
$$S_{\sigma_R}^{\mathrm{NF}\,\prime\prime}(0) = \frac{1}{4\sqrt{2\pi}\sigma_R^3}\operatorname{Re}\!\left[\left(1 + \frac{i\delta\Gamma}{\tilde{\Delta}}\right)w''(z_-) + \left(1 - \frac{i\delta\Gamma}{\tilde{\Delta}}\right)w''(z_+)\right], \qquad z_\pm = \frac{\pm\tilde{\Delta} + i\bar{\Gamma}}{\sqrt{2}\sigma_R}.$$
At $\Gamma_0 = \Gamma_1 = \Gamma$ ($\delta\Gamma = 0, \tilde{\Delta} = \Delta$), $w''(-\bar{z}) = \overline{w''(z)}$ simplifies this to
$$S_{\sigma_R}^{\mathrm{1L}\,\prime\prime}(0) = \frac{1}{2\sqrt{2\pi}\sigma_R^3}\operatorname{Re}\!\left[(4z^2 - 2)w(z) - \frac{4i}{\sqrt{\pi}}z\right], \qquad z = \frac{\Delta + i\Gamma}{\sqrt{2}\sigma_R},$$
which reduces at $\Gamma = 0$ ($w(x) = e^{-x^2} + i\frac{2}{\sqrt{\pi}}F(x)$) to $\frac{2x^2 - 1}{\sqrt{2\pi}\sigma_R^3}e^{-x^2} = 0 \iff \Delta_c^{\mathrm{1L}}(0, \sigma_R) = \sigma_R$.

**2b. Exact Closed-Form Large-$\Gamma_s$ Asymptotic Law for Finite-Resolution MRDP.** Expanding $G_{\mathrm{MRDP}}(k_F, \omega)$ for $\Delta \to 0$ with $z_1 = \omega + i\Gamma$ and $z_2 = \omega + i(\Gamma + \Gamma_s)$ gives $\Omega = z_1 - \frac{\Delta^2}{2z_1} + O(\Delta^4)$ and
$$G_{\mathrm{MRDP}}(k_F, \omega) = \frac{1}{z_2} + \frac{\Delta^2}{2z_2}\left(\frac{1}{z_1^2} + \frac{1}{z_1 z_2}\right) + O(\Delta^4).$$
For $\Gamma_s \gg \max(\Gamma, \sigma_R)$ and $|\omega| = O(\max(\Gamma, \sigma_R))$, the $\Delta = 0$ Voigt curvature is $-\frac{2}{\pi\Gamma_s^3}(1 + O(\sigma_R^2/\Gamma_s^2))$, while the leading $O(\Delta^2)$ spectral term is $-\frac{1}{\pi}\operatorname{Im}\frac{\Delta^2}{2i\Gamma_s z_1^2} = +\frac{\Delta^2}{2\pi\Gamma_s}\operatorname{Re}[(\omega+i\Gamma)^{-2}] = \frac{\Delta^2}{\pi\Gamma_s}\left.\frac{\partial}{\partial(\Delta^2)}\rho_{\mathrm{Dynes}}(\omega;\Delta,\Gamma)\right|_{\Delta=0}$. Convolving with $R_{\sigma_R}$ and applying Theorem 4 (below) gives
$$S_{\sigma_R}^{\mathrm{MRDP}\,\prime\prime}(0) = -\frac{2}{\pi\Gamma_s^3} + \frac{\Delta^2}{\pi\Gamma_s} I_2(\Gamma, \sigma_R) + O\!\left(\frac{\Delta^2}{\Gamma_s^2\sigma_{\mathrm{eff}}^3}\right),$$
where $I_2(\Gamma, \sigma_R) = \left.\frac{\partial}{\partial(\Delta^2)}[\rho_{\mathrm{Dynes}} * R_{\sigma_R}]''(0)\right|_{\Delta=0} = \frac{2}{\sqrt{\pi}}\int_0^\infty e^{-x^2}(\sigma_R^2 + \frac{\Gamma^2}{2x^2})^{-2} dx$. Evaluating the same quantity via $\operatorname{Re}[(\omega+i\Gamma)^{-2}] * R_{\sigma_R} = -\frac{d}{d\omega}\operatorname{Re}[(\omega+i\Gamma)^{-1} * R_{\sigma_R}] = -\frac{\sqrt{\pi}}{\sqrt{2}\sigma_R}\frac{d}{d\omega}\operatorname{Im} w\!\left(\frac{\omega+i\Gamma}{\sqrt{2}\sigma_R}\right)$, differentiating twice more at $\omega = 0$ with $w'''(z) = (-8z^3+12z)w(z) + (8z^2-8)i/\sqrt{\pi}$ and $w(iy) = \operatorname{erfcx}(y)$ ($y = \Gamma/(\sqrt{2}\sigma_R)$), yields the exact closed form
$$I_2(\Gamma, \sigma_R) = \frac{1}{\sigma_R^4}\left[(1+y^2) - \frac{\sqrt{\pi}}{2}y(3+2y^2)\operatorname{erfcx}(y)\right], \qquad \Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s, \sigma_R) \sim \frac{\sqrt{2 / I_2(\Gamma, \sigma_R)}}{\Gamma_s}.$$

### Proof of Theorem 3 (Exact FD-Division Shift-Symmetry & Slope Theorem)

Write the Fermi-Dirac distribution as $f_T(u) = \frac{1}{1 + e^{\beta u}} = \frac{1}{2}\operatorname{sech}\!\left(\frac{\beta u}{2}\right) e^{-\beta u/2}$. Multiplying by $R_{\sigma_R}(\omega - u)$ and completing the square in the exponent:
$$-\frac{\beta}{2}u - \frac{(\omega - u)^2}{2\sigma_R^2} = -\frac{\left(\omega - \omega_s - u\right)^2}{2\sigma_R^2} - \frac{\beta\omega}{2} + \frac{\beta^2\sigma_R^2}{8}, \qquad \omega_s \equiv \frac{\beta\sigma_R^2}{2} = \frac{\sigma_R^2}{2k_B T}.$$
The factor $\exp(-\frac{\beta\omega}{2} + \frac{\beta^2\sigma_R^2}{8})$ is independent of the integration variable $u$, so it cancels identically between the numerator $I(\omega) = [(f_T A) * R_{\sigma_R}](\omega)$ and the denominator $(f_T * R_{\sigma_R})(\omega)$:
$$g_{\mathrm{conv}}(\omega) = \frac{\int_{-\infty}^\infty \operatorname{sech}\!\left(\frac{u}{2k_B T}\right) A(u)\, R_{\sigma_R}(\omega - \omega_s - u)\,du}{\int_{-\infty}^\infty \operatorname{sech}\!\left(\frac{u}{2k_B T}\right) R_{\sigma_R}(\omega - \omega_s - u)\,du}.$$
When $A(u) = A(-u)$, both integrands are convolutions of even functions with the even kernel $R_{\sigma_R}$ evaluated at $\omega - \omega_s$. Hence $g_{\mathrm{conv}}(\omega_s + \delta) \equiv g_{\mathrm{conv}}(\omega_s - \delta)$ identically for all $\delta \in \mathbb{R}$, $T > 0$, $\sigma_R > 0$.

Immediate exact corollaries:
1. **Unimodal & bimodal extrema:** Every gapless unimodal symmetric $A(u)$ peaks at $\omega_{\mathrm{peak}}^{\mathrm{conv}} = +\omega_s$; every bimodal symmetric $A(u)$ has its dip minimum at $+\omega_s$, equal peak heights $h_+ \equiv h_-$, and peak positions $\omega_\pm = \omega_s \pm \Omega_p$ ($\omega_+ - |\omega_-| \equiv 2\omega_s = \sigma_R^2/(k_B T)$).
2. **Sharper effective resolution of $g_{\mathrm{conv}}$:** Evaluating $\frac{d^2 g_{\mathrm{conv}}}{d\omega^2}$ at $\omega = \omega_s$ gives $g_{\mathrm{conv}}''(\omega_s) = \frac{1}{\sigma_R^4}\operatorname{Cov}_{\tilde{p}}(u^2, A(u))$ under the normalized density $\tilde{p}(u) \propto \operatorname{sech}(u/2k_B T) e^{-u^2/(2\sigma_R^2)}$, whose variance $\sigma_{\mathrm{eff}}^2(T) < \sigma_R^2$, lowering $\Delta_c^{\mathrm{FD-conv}}(T) < \Delta_c^{\mathrm{sym}}$.
3. **Zero-energy slopes:** Using $f_T(u) = \frac{1}{2} - \frac{1}{2}\tanh(\beta u/2)$ and $\partial_\omega R_{\sigma_R}(\omega - u)|_{\omega=0} = \frac{u}{\sigma_R^2} R_{\sigma_R}(u)$, parity yields $g_{\mathrm{conv}}(0) = g_{\mathrm{bare}}(0) = S_{\sigma_R}(0)$,
   $$g_{\mathrm{conv}}'(0) = -\frac{1}{\sigma_R^2}\operatorname{Cov}_{R_{\sigma_R}}\!\left(u\tanh\frac{u}{2k_B T},\; A(u)\right), \qquad g_{\mathrm{bare}}'(0) = g_{\mathrm{conv}}'(0) + S_{\sigma_R}(0)\left[\frac{1}{2k_B T} - \frac{1}{\sigma_R^2}\mathbb{E}_{R_{\sigma_R}}\!\left(u\tanh\frac{u}{2k_B T}\right)\right].$$
   Since $\psi_T(u) = u\tanh(\beta u/2)$ is even, strictly increasing in $|u|$, and satisfies $\psi_T(u) < u^2/(2k_B T)$, Chebyshev's monotone association inequality gives $g_{\mathrm{bare}}'(0) > g_{\mathrm{conv}}'(0) > 0$ for any unimodal symmetric metal, and $g_{\mathrm{conv}}'(0) = -\frac{\sigma_R^2}{2k_B T} S_{\sigma_R}''(0) + O(\sigma_R^4/(k_B T)^3)$ for $\sigma_R \ll 2k_B T$.
4. **Bare FD-division tail amplification:** Writing $g_{\mathrm{bare}}(\omega) = g_{\mathrm{conv}}(\omega)\,\chi(\omega)$ with $\chi(\omega) = (f_T * R_{\sigma_R})(\omega)/f_T(\omega)$, for $\omega \gg \sigma_R^2/(k_B T)$ we replace $f_T(u) \approx e^{-\beta u}$, giving $\chi(\omega) \to \exp\!\left(+\frac{\sigma_R^2}{2(k_B T)^2}\right) > 1$.

### Proof of Theorem 4 (Thermal Invariance & Global Strict Dip Immunity of TDoS / $D_{\mathrm{MDC}}$)

**4a. Thermal & $\Gamma_s$ invariance.** Integrating $A_{\mathrm{MRDP}}(\varepsilon, \omega)$ over $\varepsilon \in (-\infty, \infty)$ by residues yields $\rho_{\mathrm{Dynes}}(\omega; \Delta, \Gamma) = \operatorname{Re}\!\left[\frac{\omega+i\Gamma}{\sqrt{(\omega+i\Gamma)^2-\Delta^2}}\right]$, independent of $\Gamma_s \ge 0$ (and $\Gamma_k$). At $\omega = 0$, $I_{\mathrm{MDC}}^{\sigma_R, T}(E_F) = \frac{1}{v_F}\int_{-\infty}^\infty f_T(u) R_{\sigma_R}(u)\rho_{\mathrm{Dynes}}(u)\,du$. Because $R_{\sigma_R}(u)\rho_{\mathrm{Dynes}}(u)$ is even and $f_T(u) - \frac{1}{2}$ is odd, the $T$-dependent part vanishes identically, leaving $D_{\mathrm{MDC}}^{\sigma_R, T}(E_F) = I_{\mathrm{MDC}}^{\sigma_R, T}(E_F)/I_{\mathrm{MDC}}^{\sigma_R, T}(E_F)|_{\Delta=0} = (\rho_{\mathrm{Dynes}} * R_{\sigma_R})(0)$.

**4b. Exact Fourier–Bessel transform & Gaussian subordination.** For $\Gamma > 0$, $h(z) = \frac{z}{\sqrt{z^2 - \Delta^2}} - 1$ is analytic in $\operatorname{Im} z > 0$ and decays as $\Delta^2/(2z^2)$ as $|z| \to \infty$, so $h(\omega + i\Gamma) \in L^1(\mathbb{R}) \cap L^2(\mathbb{R})$. Evaluating $\widehat{h_\Gamma}(t) = \int_{-\infty}^\infty e^{i\omega t} h(\omega+i\Gamma)\,d\omega$:
- For $t > 0$, closing in the upper half-plane gives $0$.
- For $t = -s < 0$, deforming the contour clockwise around the branch cut $[-\Delta, \Delta]$ (where $\sqrt{(x \pm i0^+)^2 - \Delta^2} = \pm i\sqrt{\Delta^2 - x^2}$) gives
  $$\widehat{h_\Gamma}(-s) = e^{-\Gamma s}\cdot 2\int_{-\Delta}^\Delta e^{-ixs}\frac{x}{i\sqrt{\Delta^2 - x^2}}\,dx = -2e^{-\Gamma s}\int_{-\Delta}^\Delta \frac{x\sin(xs)}{\sqrt{\Delta^2 - x^2}}\,dx = -2\pi\Delta\,e^{-\Gamma s} J_1(\Delta s).$$
Taking the real part $\rho_{\mathrm{Dynes}}(\omega) - 1 = \frac{1}{2}[h(\omega+i\Gamma) + \overline{h(\omega+i\Gamma)}]$ yields
$$\widehat{\rho_{\mathrm{Dynes}} - 1}(t) = -\pi\Delta\,e^{-\Gamma|t|} J_1(\Delta|t|).$$
Note $\widehat{\rho_{\mathrm{Dynes}} - 1}(0) = 0 \implies \int_{-\infty}^\infty [\rho_{\mathrm{Dynes}}(\omega) - 1]\,d\omega = 0$ (exact spectral sum rule). By Parseval's theorem with $\widehat{R_{\sigma_R}}(t) = e^{-\frac{1}{2}\sigma_R^2 t^2}$:
$$\delta D(\Delta, \Gamma, \sigma_R) = \Delta\int_0^\infty e^{-\Gamma t - \frac{1}{2}\sigma_R^2 t^2} J_1(\Delta t)\,dt, \qquad [\rho_{\mathrm{Dynes}} * R_{\sigma_R}]''(0) = \Delta\int_0^\infty t^2 e^{-\Gamma t - \frac{1}{2}\sigma_R^2 t^2} J_1(\Delta t)\,dt.$$
Inserting the exact Lévy 1/2-stable Gaussian-subordination identity $e^{-\Gamma t} = \frac{2}{\sqrt{\pi}}\int_0^\infty e^{-x^2 - \frac{\Gamma^2 t^2}{4x^2}}\,dx$ (valid for all $\Gamma \ge 0, t \ge 0$) and applying Fubini's theorem (justified because $t^k e^{-x^2 - \frac{1}{2}\sigma_R^2 t^2} \in L^1((0,\infty)^2)$ for all $\sigma_R > 0, k \ge 0$) with $v(x) = \sigma_R^2 + \frac{\Gamma^2}{2x^2} > 0$:
1. Integration by parts with $J_1(\Delta t) = -\Delta^{-1}\frac{d}{dt}J_0(\Delta t)$ and Weber's integral $\int_0^\infty t e^{-\frac{1}{2}v t^2} J_0(\Delta t)\,dt = v^{-1} e^{-\Delta^2/(2v)}$ gives
   $$\Delta\int_0^\infty e^{-\frac{1}{2}v t^2} J_1(\Delta t)\,dt = 1 - \exp\!\left(-\frac{\Delta^2}{2v}\right),$$
   proving the exact formula for $\delta D(\Delta, \Gamma, \sigma_R) > 0$.
2. Differentiating this identity with respect to $v$ multiplies the integrand by $-\frac{1}{2}t^2$, giving $\Delta\int_0^\infty t^2 e^{-\frac{1}{2}v t^2} J_1(\Delta t)\,dt = \frac{\Delta^2}{v^2}\exp\!\left(-\frac{\Delta^2}{2v}\right) > 0$, proving $[\rho_{\mathrm{Dynes}} * R_{\sigma_R}]''(0) > 0$ globally for **every** $\Delta > 0, \Gamma \ge 0, \sigma_R > 0$. Because $(\rho_{\mathrm{Dynes}} * R_{\sigma_R})(0) = 1 - \delta D < 1$ and $\int [(\rho_{\mathrm{Dynes}} * R_{\sigma_R})(\omega) - 1]\,d\omega = 0$, the smoothed TDoS necessarily achieves twin coherence maxima strictly above $1$ at finite $\pm\omega_{\mathrm{peak}} \neq 0$.

### Proof of Theorem 5 ($L^2$ / Cramér–Rao Identifiability Inside the Single-Peaked Arc)

By Parseval's theorem, the relative $L^2$ distance between $S_{\sigma_R}^{\mathrm{1L}}(\omega; \Delta, \Gamma)$ (Fourier transform $\cos(\Delta t) e^{-\Gamma|t| - \frac{1}{2}\sigma_R^2 t^2}$) and a gapless Voigt null model $c\,S_{\sigma_{\mathrm{eff}}}^{\mathrm{1L}}(\omega; 0, \Gamma_{\mathrm{eff}})$ (Fourier transform $c\,e^{-\Gamma_{\mathrm{eff}}|t| - \frac{1}{2}\sigma_{\mathrm{eff}}^2 t^2}$) is evaluated directly in $t$-space:
1. **Unconvolved ($\sigma_R = 0$, small $\Delta/\Gamma$):** Expanding $\cos(\Delta t) = 1 - \frac{1}{2}\Delta^2 t^2 + O(\Delta^4)$ and changing variables to $u = 2\Gamma t$ puts the $L^2$ inner product in $L^2((0,\infty), e^{-u}\,du)$ with orthonormal Laguerre basis $L_0(u) = 1, L_1(u) = 1-u, L_2(u) = 1 - 2u + \frac{1}{2}u^2$. Since the perturbation is $-\frac{\Delta^2}{8\Gamma^2} u^2 = -\frac{\Delta^2}{4\Gamma^2}[L_2(u) - 2L_1(u) + L_0(u)] = -\frac{\Delta^2}{4\Gamma^2}L_2(u) + \frac{\Delta^2}{4\Gamma^2}(1) - \frac{\Delta^2}{\Gamma^2}(\frac{u}{2})$, projecting orthogonal to $\operatorname{span}\{1, u\}$ (free amplitude $c$ and width $\Gamma_{\mathrm{eff}}$) yields $\Gamma_{\mathrm{eff}}/\Gamma = 1 + (\Delta/\Gamma)^2$, $c = 1 + \frac{1}{4}(\Delta/\Gamma)^2$, and $\eta_{\mathrm{EDC}}^{\mathrm{free}} = \frac{1}{4}(\Delta/\Gamma)^2 + O(\Delta^4/\Gamma^4)$. Projecting orthogonal to $\operatorname{span}\{u\}$ alone (unit area $c = 1$) yields $\Gamma_{\mathrm{eff}}/\Gamma = 1 + \frac{3}{4}(\Delta/\Gamma)^2$ and $\eta_{\mathrm{EDC}}^{\mathrm{norm}} = \frac{\sqrt{6}}{8}(\Delta/\Gamma)^2$.
2. **Resolution-dominated free-Gaussian null ($\Gamma = 0$, free $\sigma_{\mathrm{eff}}$):** Since $\cos(\Delta t) e^{-\frac{1}{2}\sigma_R^2 t^2} = e^{-\frac{1}{2}(\sigma_R^2+\Delta^2)t^2}[1 - \frac{1}{12}\Delta^4 t^4 + O(\Delta^6)]$, setting $\sigma_{\mathrm{eff}}^2 = \sigma_R^2 + \Delta^2$ cancels the entire $O(\Delta^2)$ term. In $s = \sigma_R t$ with $L^2$ weight $e^{-s^2}$ (moments $M_n = \frac{2}{\sqrt{\pi}}\int_0^\infty s^{2n} e^{-s^2}ds$: $M_0 = 1, M_1 = \frac{1}{2}, M_2 = \frac{3}{4}, M_3 = \frac{15}{8}, M_4 = \frac{105}{16}$), the monic polynomial orthogonal to $\{1, s^2\}$ is $p(s) = s^4 - 3s^2 + \frac{3}{4}$ with $\|p\|_2/\|1\|_2 = \sqrt{3/2}$. Thus
   $$\eta_{\mathrm{free}\text{-}\sigma}(\Delta, 0, \sigma_R) = \frac{1}{12}\sqrt{\frac{3}{2}}\left(\frac{\Delta}{\sigma_R}\right)^4 = \frac{1}{4\sqrt{6}}\left(\frac{\Delta}{\sigma_R}\right)^4 + O\!\left(\frac{\Delta^6}{\sigma_R^6}\right).$$
3. **Cramér–Rao / $\Delta\chi^2$ minimum SNR:** For uniform bin spacing $\delta\omega$ and per-bin Gaussian noise $\sigma_{\mathrm{noise}} = S_{\max}/\mathrm{SNR}$, the generalized likelihood-ratio statistic against the null $\Delta = 0$ is $\Delta\chi^2 = \mathrm{SNR}^2\, N_{\mathrm{eq}}\,\eta_{\mathrm{EDC}}^2$ where $N_{\mathrm{eq}} = \|S\|_2^2 / (\delta\omega\,S_{\max}^2)$, requiring $\mathrm{SNR}_{\min}(3\sigma) = 3/(\sqrt{N_{\mathrm{eq}}}\,\eta_{\mathrm{EDC}})$ for $3\sigma$ ($\Delta\chi^2 \ge 9$) rejection of $\Delta = 0$.

### Quantitative Application to Published Bi-Cuprate Datasets

- **Direct proof of forward-scattering dip protection in Bi-2212 OP92 (Kondo 2015, $\Delta E = 1.4$ meV; MRDP parameters from Herman et al. PRB 2026 Figs. 13–14):** At $\theta = 4.4^\circ, T = 92$ K ($T_c$), $\Delta \approx 1.6, \Gamma \approx 3.6, \Gamma_s \approx 8.0$ meV. Here $\Delta < \Delta_c^{\mathrm{1L}}(\Gamma = 3.6, \sigma_R = 0.595) = 2.24$ meV (so 1L gives $L = 0\%$, single peak), whereas MRDP gives $\Delta_c^{\mathrm{MRDP}} = 0.91$ meV $< \Delta$, yielding $L = 3.41\%$ with twin peaks at $\pm 2.68$ meV, directly matching the shallow double peak in Herman et al. (2026) Fig. 13. The same occurs at $\theta = 10^\circ, 94$ K ($\Delta = 3.1, \Gamma = 6.0, \Gamma_s = 10.5$ meV: $\Delta_c^{\mathrm{1L}} = 3.56 > \Delta$, $\Delta_c^{\mathrm{MRDP}} = 1.62 < \Delta$, $L = 5.47\%$).
- **Triple-layer Bi-2223 UD75 IP & UD80 IP (Ideta et al. Nat. Commun. 2025, $\Delta E = 5\text{--}7$ meV, $\Delta_0 = 70\text{--}80$ meV, $\Delta(\phi) = \Delta_0\sin 2\phi$):** At $T = 150$ K in UD75 IP, the measured nodal FWHM $\approx 55$ meV (Fig. S4c) deconvolves under a Voigt profile to $\Gamma_{\mathrm{tot}} = 27.02\text{--}27.25$ meV across $\Delta E = 5\text{--}7$ meV. The 1L model predicts $\Delta_c^{\mathrm{1L}} = 16.02\text{--}16.15$ meV ($\phi_c = 6.2^\circ$ for $\Delta_0 = 75$ meV), predicting zero dip at $\phi = 1.7^\circ, 3.3^\circ, 5.0^\circ$, refuted by Fig. 4a. Under MRDP ($\Gamma + \Gamma_s = \Gamma_{\mathrm{tot}}$), requiring a visible dip at $\phi = 3.3^\circ$ ($\Delta = 8.62$ meV, range $8.05\text{--}9.19$ meV) enforces $\Gamma(150\text{ K}) \le 13.7\text{--}14.2$ meV ($L \ge 5\%$) and $\le 11.9\text{--}12.4$ meV ($L \ge 10\%$; sensitivity over $\Delta_0 \in [70, 80]$ meV gives $11.5\text{--}12.8$ meV), hence $\Gamma_s \ge 13\text{--}15$ meV ($\gg$ low-$h\nu$ momentum resolution $\sigma_k \approx 3\text{--}6$ meV, confirming dominant intrinsic forward scattering in the clean IP). At $200$ K ($\mathrm{FWHM} \approx 80$ meV $\implies \Gamma_{\mathrm{tot}} = 39.7\text{--}39.8$ meV), merging $\phi = 5.0^\circ$ ($\Delta = 13.02$ meV) without gap closure would require a sudden doubling of pair breaking to $\Gamma(200\text{ K}) \ge 21.3\text{--}28.2$ meV; decisively, Theorem 3 proves that FD division at $200$ K cannot produce the unoccupied-peak suppression observed at $\phi = 9.6^\circ$ (Fig. S4b), confirming entry into the intrinsic particle-hole-asymmetric Regime II pseudogap.
- **Reconciliation of Bi-2212 UD85/UD65/UD80 (Reber 2012/2013, Kanigel 2007):** Using published TDoS parameters from Reber 2013 Fig. 2d ($\theta = 12^\circ$, $\Delta E = 4.0$ meV): at $80$ K ($\Delta = 9.8, \Gamma = 6.9, \Gamma_s \approx 14$ meV), $L = 45.9\%$; at $90$ K ($\Delta = 8.3, \Gamma = 11.9, \Gamma_s \approx 14$ meV), $L$ drops to $10.5\%$ ($7.4\%$ with $b = 0.3$), matching the shallow dip/near-merging in Fig. 2e; at $100$ K ($\Delta = 6.8, \Gamma = 16.5, \Gamma_s \approx 16$ meV), $L$ collapses to $0.32\%$ (unobservable single peak in Fig. 2e) while TDoS retains $\delta D = 7.37\%$ (Fig. 2b). In Kanigel 2007 UD80 ($\Delta E = 20$ meV, $\sigma_R = 8.49$ meV), the sharp rise of $\Gamma$ across $T_c$ ($\sim 5 \to 12 \to 18$ meV from $70 \to 90 \to 115$ K) drives $L(\theta = 10^\circ)$ from $26.2\%$ ($70$ K) down to $8.4\%$ ($5.9\%$ at $b = 0.3$) at $90$ K, while at $115$ K even $\theta = 15^\circ$ drops to $L = 14.7\%$ ($10.3\%$ at $b = 0.3$).
- **Regime II refutation of isotropically damped $d$-wave gap (Kondo 2013 $D_{\mathrm{MDC}}$, Figs. 2–3, $\Delta E = 10$ meV):** Using Theorem 4, we invert the measured antinodal depletion $\delta D(\phi = 0^\circ)$ (testing both raw ratios from Fig. 2 and $12$ K finite-depletion normalization correction, and both FWHM $\sigma_R = 4.25$ meV and 10%–90% Au Fermi-edge $\sigma_R = 3.90$ meV per Kondo 2013 SI) to obtain $\Gamma_{\mathrm{AN}}$, and evaluate the $d$-wave prediction $\Delta_d(\theta_{\mathrm{arc}}) = \Delta_0\sin(2\theta_{\mathrm{arc}})$ at the first arc cut:
  - Bi-2212 OP93 ($165$ K, $\Delta_0 = 38$ meV, $\delta D_{\mathrm{AN}} = 0.20\text{--}0.22$): $\Gamma_{\mathrm{AN}} = 47.0\text{--}50.4$ meV $\implies$ at $\phi = 25^\circ$ ($\theta = 20^\circ$, $\Delta_d = 24.43$ meV), isotropic $\Gamma$ predicts $\delta D = 9.90\text{--}11.08\%$ ($3.30\times\text{--}3.69\times$ above the flat $|\delta D| \le 3\%$ band), while realistic nodal-smaller $\Gamma_{\mathrm{arc}} = 0.5\Gamma_{\mathrm{AN}}$ (as in Herman 2026 Fig. 5b) predicts $27.6\text{--}29.8\%$ ($9.2\times\text{--}9.9\times$ above $3\%$). Inverting $\delta D \le 3\%$ gives $\Delta(20^\circ) \le 11.9\text{--}12.7$ meV ($48.8\text{--}52.1\%$ of $\Delta_d$; $15.6\text{--}16.7$ meV at $\epsilon = 5\%$). Hiding $\Delta_d$ would require inverted anisotropy $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.93\text{--}2.07$. At $180$ K ($\delta D_{\mathrm{AN}} = 0.143$): $\Gamma_{\mathrm{AN}} = 62.9$ meV, isotropic $\delta D = 6.71\%$ ($2.24\times$ above $3\%$), $\Delta(20^\circ) \le 15.86$ meV ($64.9\%$ of $\Delta_d$).
  - Bi-2201 OP32 ($140$ K, $\Delta_0 = 34$ meV, $\delta D_{\mathrm{AN}} = 0.144\text{--}0.160$): $\Gamma_{\mathrm{AN}} = 52.3\text{--}56.0$ meV $\implies$ at $\phi = 21^\circ$ ($\theta = 24^\circ$, $\Delta_d = 25.27$ meV), isotropic $\Gamma$ predicts $\delta D = 8.76\text{--}9.83\%$ ($2.92\times\text{--}3.28\times$ above $3\%$), giving $\Delta(24^\circ) \le 13.2\text{--}14.1$ meV ($52.3\text{--}55.9\%$ of $\Delta_d$; requires $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.80\text{--}1.92$).

---

## Verification

The self-contained Python 3 verification script `verify.py` (using only stdlib, `numpy`, and `scipy`; no network) independently checks all five analytical theorems, numerical identities, integration/grid convergence tests, and every experimental dataset number reported above. Executed with warnings promoted to errors (`python3 -W error verify.py`), it exits with code `0` in `23.79 s` with zero warnings:

```text
====================================================================================
PC-002072 VERIFICATION SUITE
====================================================================================

[SECTION 1] Theorem 1: Unconvolved (sig_R = 0) Criteria & Momentum-Resolution Identity
  1a. NF exact A''(0), Delta_c^NF, closed-form w_peak: PASS (max rel err = 1.76e-05)
  1b. MRDP dimensionless threshold x_c = Delta_c^MRDP / Gamma vs s = Gamma_s / Gamma:
      s=   0.0: x_c=0.577350  (large-s asym sqrt(2/3)/s = nan)
      s=   0.5: x_c=0.431031  (large-s asym sqrt(2/3)/s = 1.632993)
      s=   1.0: x_c=0.340937  (large-s asym sqrt(2/3)/s = 0.816497)
      s=   2.0: x_c=0.239547  (large-s asym sqrt(2/3)/s = 0.408248)
      s=   5.0: x_c=0.126767  (large-s asym sqrt(2/3)/s = 0.163299)
      s=  10.0: x_c=0.071224  (large-s asym sqrt(2/3)/s = 0.081650)
      s= 100.0: x_c=0.008045  (large-s asym sqrt(2/3)/s = 0.008165)
      MRDP A''(0) & global unimodality check: PASS (max rel err = 4.59e-05)
  1c. Exact Lorentzian momentum-convolution == MRDP identity (at & off k_F): PASS (max abs err = 1.04e-17)
  1d. Gaussian momentum resolution sig_k vs Lorentzian Gamma_k (Gamma = 10 meV, sig_R = 0):
      sig_k/G= 0.2: Dc(Lorentz Gk=sk)=5.0968 meV | Dc(Gauss sig_k)=5.4699 meV
      sig_k/G= 0.5: Dc(Lorentz Gk=sk)=4.3103 meV | Dc(Gauss sig_k)=4.5392 meV
      sig_k/G= 1.0: Dc(Lorentz Gk=sk)=3.4094 meV | Dc(Gauss sig_k)=3.3140 meV
      sig_k/G= 2.0: Dc(Lorentz Gk=sk)=2.3955 meV | Dc(Gauss sig_k)=2.1030 meV
      sig_k/G= 5.0: Dc(Lorentz Gk=sk)=1.2677 meV | Dc(Gauss sig_k)=1.0012 meV

[SECTION 2] Theorem 2: Finite Resolution (sig_R > 0) Exact Criteria & Dip Visibility
  2a. Exact Faddeeva S_NF & S_NF''(0) (includes 1L Voigt) vs quadrature: PASS (max err = 4.14e-16)
  2b. 1L Voigt universal threshold Dc_1L / sig_R vs G / sig_R:
      G/sig_R= 0.00: Dc/sig_R=1.00000  (quadrature sqrt(1+r^2/3)=1.00000, G/sqrt(3)=0.00000)
      G/sig_R= 0.25: Dc/sig_R=1.07640  (quadrature sqrt(1+r^2/3)=1.01036, G/sqrt(3)=0.14434)
      G/sig_R= 0.50: Dc/sig_R=1.15768  (quadrature sqrt(1+r^2/3)=1.04083, G/sqrt(3)=0.28868)
      G/sig_R= 1.00: Dc/sig_R=1.33435  (quadrature sqrt(1+r^2/3)=1.15470, G/sqrt(3)=0.57735)
      G/sig_R= 2.00: Dc/sig_R=1.73778  (quadrature sqrt(1+r^2/3)=1.52753, G/sqrt(3)=1.15470)
      G/sig_R= 4.00: Dc/sig_R=2.68571  (quadrature sqrt(1+r^2/3)=2.51661, G/sqrt(3)=2.30940)
      G/sig_R=10.00: Dc/sig_R=5.94233  (quadrature sqrt(1+r^2/3)=5.85947, G/sqrt(3)=5.77350)
  2c. Exact closed-form I_2(G, sig_R) via erfcx: PASS (max rel err = 1.08e-14; Gs=1000 ratio = 0.99255)
  2d. Universal MRDP thresholds (units of Gamma=1): Dc, D_vis(L=5%), D_vis(L=10%), D_vis(L=5%, b=0.3):
      sig/G=0.0, Gs/G=0.0: Dc=0.577, D_vis(5%)=0.773, D_vis(10%)=0.874, D_vis(5%,b=0.3)=0.819
      sig/G=0.0, Gs/G=1.0: Dc=0.341, D_vis(5%)=0.566, D_vis(10%)=0.679, D_vis(5%,b=0.3)=0.618
      sig/G=0.0, Gs/G=2.0: Dc=0.240, D_vis(5%)=0.476, D_vis(10%)=0.594, D_vis(5%,b=0.3)=0.530
      sig/G=0.0, Gs/G=5.0: Dc=0.127, D_vis(5%)=0.379, D_vis(10%)=0.505, D_vis(5%,b=0.3)=0.437
      sig/G=0.5, Gs/G=0.0: Dc=0.869, D_vis(5%)=1.079, D_vis(10%)=1.187, D_vis(5%,b=0.3)=1.128
      sig/G=0.5, Gs/G=1.0: Dc=0.589, D_vis(5%)=0.830, D_vis(10%)=0.952, D_vis(5%,b=0.3)=0.886
      sig/G=0.5, Gs/G=2.0: Dc=0.436, D_vis(5%)=0.694, D_vis(10%)=0.824, D_vis(5%,b=0.3)=0.753
      sig/G=0.5, Gs/G=5.0: Dc=0.241, D_vis(5%)=0.524, D_vis(10%)=0.666, D_vis(5%,b=0.3)=0.589
      sig/G=1.0, Gs/G=0.0: Dc=1.334, D_vis(5%)=1.598, D_vis(10%)=1.731, D_vis(5%,b=0.3)=1.659
      sig/G=1.0, Gs/G=1.0: Dc=1.017, D_vis(5%)=1.311, D_vis(10%)=1.459, D_vis(5%,b=0.3)=1.379
      sig/G=1.0, Gs/G=2.0: Dc=0.805, D_vis(5%)=1.121, D_vis(10%)=1.278, D_vis(5%,b=0.3)=1.192
      sig/G=1.0, Gs/G=5.0: Dc=0.479, D_vis(5%)=0.829, D_vis(10%)=1.004, D_vis(5%,b=0.3)=0.909

[SECTION 3] Theorem 3: Exact Non-Perturbative FD-Division Shift-Symmetry & Slope
  3a. Exact shift-symmetry g_conv(w_s + d) == g_conv(w_s - d): PASS (max rel err = 1.09e-15)
  3b. Exact zero-energy slope identities g_conv'(0) & g_bare'(0): PASS (max rel err = 9.38e-09)
  3c. Quantitative FD-division shift w_s = sig_R^2/(2 k_B T) & bare-FD tail factor exp(sig_R^2/(2 k_B^2 T^2)):
      Ideta25 Bi-2223 (dE=6.0 meV, T=50K)     : w_s= 0.753 meV, 2*w_s= 1.507 meV, chi_bare(+inf)=1.1911
      Ideta25 Bi-2223 (dE=6.0 meV, T=85K)     : w_s= 0.443 meV, 2*w_s= 0.886 meV, chi_bare(+inf)=1.0624
      Ideta25 Bi-2223 (dE=6.0 meV, T=150K)    : w_s= 0.251 meV, 2*w_s= 0.502 meV, chi_bare(+inf)=1.0196
      Ideta25 Bi-2223 (dE=6.0 meV, T=200K)    : w_s= 0.188 meV, 2*w_s= 0.377 meV, chi_bare(+inf)=1.0110
      Lee07 Bi-2212 (dE=3.2 meV, T=100K)      : w_s= 0.107 meV, 2*w_s= 0.214 meV, chi_bare(+inf)=1.0125
      Lee07 Bi-2212 (dE=5.0 meV, T=100K)      : w_s= 0.262 meV, 2*w_s= 0.523 meV, chi_bare(+inf)=1.0308
      He21 OD Bi-2212 (dE=8.0 meV, T=80K)     : w_s= 0.837 meV, 2*w_s= 1.674 meV, chi_bare(+inf)=1.1291
      Kanigel07 Bi-2212 (dE=20.0 meV, T=80K)  : w_s= 5.232 meV, 2*w_s=10.464 meV, chi_bare(+inf)=2.1359
      Kanigel07 Bi-2212 (dE=20.0 meV, T=115K) : w_s= 3.640 meV, 2*w_s= 7.279 meV, chi_bare(+inf)=1.4438
  3d. Kanigel07 (G=5, dE=20, 80K): sig_eff=7.434 < sig_R=8.493, Dc_FD=9.105 < Dc_sym=10.087 meV

[SECTION 4] Theorem 4: TDoS / D_MDC Thermal Invariance & Global Dip Immunity
  4a. Exact thermal invariance of D_MDC(E_F, T) across 10-300 K: PASS (max err = 1.11e-16)
  4b. Exact Gaussian-subordination dD & [rho_Dynes*R_sig]''(0) > 0 across G/D<=1000, sig/D<=1000: PASS (max rel err = 4.93e-10)
  4c. TDoS spectral sum rule int (rho_Dynes - 1) dw = -3.76e-13 (guarantees twin peaks > 1): PASS

[SECTION 5] Theorem 5: L2 / Cramér-Rao Identifiability Inside Single-Peaked Arc
  5a. Laguerre (sig=0, D/G=0.0200): free eta=0.000100 (asym=0.000100, ratio=0.9999, Geff=1.0004) | unit-area eta=0.000122 (asym=0.000122, ratio=0.9998)
  5a. Laguerre (sig=0, D/G=0.1000): free eta=0.002494 (asym=0.002500, ratio=0.9975, Geff=1.0100) | unit-area eta=0.003049 (asym=0.003062, ratio=0.9956)
  5a. Laguerre (sig=0, D/G=0.5774): free eta=0.076242 (asym=0.083333, ratio=0.9149, Geff=1.3081) | unit-area eta=0.089209 (asym=0.102062, ratio=0.8741)
  5b. Hermite (G=0, D/sig=0.10): free-sig eta=0.0010% (asym=0.0010%, ratio=1.0000) | fixed-sig eta=0.125% | TDoS dD= 0.50%
  5b. Hermite (G=0, D/sig=0.20): free-sig eta=0.0163% (asym=0.0163%, ratio=0.9996) | fixed-sig eta=0.504% | TDoS dD= 1.98%
  5b. Hermite (G=0, D/sig=0.50): free-sig eta=0.6288% (asym=0.6379%, ratio=0.9857) | fixed-sig eta=3.337% | TDoS dD=11.75%
  5c. Single-EDC L2 residuals & 3-sigma SNR_min (dw=1.0 meV) vs TDoS depletion dD:
      Kanigel07 Bi2212 (D=4.0, G=2.0, dE=20)         : eta_fix= 2.43% (Geff= 3.32, SNR= 28.6) | eta_free= 0.258% (SNR= 269.2) | dD= 7.96%
      Kanigel07 Bi2212 (D=8.0, G=5.0, dE=20)         : eta_fix= 7.82% (Geff= 9.52, SNR=  7.2) | eta_free= 2.602% (SNR=  21.8) | dD=19.57%
      Reber13 UD85 100K (D=6.8, G=16.5, dE=4)        : eta_fix= 3.91% (Geff=19.14, SNR= 13.4) | eta_free= 0.993% (SNR=  52.6) | dD= 7.37%
      Ideta25 UD75 150K phi=1.7 (D=4.45, G=8, dE=6)  : eta_fix= 5.40% (Geff=10.04, SNR= 12.7) | eta_free= 1.635% (SNR=  42.0) | dD=10.66%
      Kondo15 OP92 92K th=4.4 (D=1.6, G=3.6, dE=1.4) : eta_fix= 4.27% (Geff= 4.25, SNR= 25.6) | eta_free= 1.141% (SNR=  96.0) | dD= 8.14%

[SECTION 6] Unified Quantitative Re-Analysis of Published Bi-2212 / Bi-2201 / Bi-2223 Data
  6a. Bi-2212 OP92 (Kondo 2015, dE=1.4 meV; MRDP params from Herman et al. PRB 2026 Figs. 13-14):
      theta=4.4 deg, T=92K (Tc)   : D=1.6, G=3.6, Gs=8.0 | Dc_1L(G)=2.24, Dc_1L(Gtot)=6.75, Dc_MRDP=0.91 | L_1L=0.00%, L_MRDP=3.41% (wp=2.68 meV)
      theta=6.6 deg, T=92K (Tc)   : D=2.9, G=4.2, Gs=9.5 | Dc_1L(G)=2.56, Dc_1L(Gtot)=7.95, Dc_MRDP=1.02 | L_1L=0.98%, L_MRDP=14.24% (wp=4.59 meV)
      theta=10.0 deg, T=94K (>Tc) : D=3.1, G=6.0, Gs=10.5 | Dc_1L(G)=3.56, Dc_1L(Gtot)=9.56, Dc_MRDP=1.62 | L_1L=0.00%, L_MRDP=5.47% (wp=4.67 meV)
  6b. Bi-2212 Regime I Reconciliation (Reber 2012/2013 dE=4 meV & Kanigel 2007 dE=20 meV):
      Reber13 UD85 80K th=12d (Fig.2d-e)       : Dc= 2.04, L=45.85% (b=0.3: 32.10%), TDoS dD=41.25%
      Reber13 UD85 90K th=12d (Fig.2d-e)       : Dc= 4.09, L=10.54% (b=0.3:  7.38%), TDoS dD=17.44%
      Reber13 UD85 100K th=12d (Fig.2d-e)      : Dc= 5.94, L= 0.32% (b=0.3:  0.22%), TDoS dD= 7.37%
      Reber12 UD65 75K th=10d (D0=30.2)        : Dc= 3.79, L=19.13% (b=0.3: 13.39%), TDoS dD=22.81%
      Kanigel07 UD80 70K th=10d (G=5,Gs=15)    : Dc= 6.04, L=26.17% (b=0.3: 18.32%), TDoS dD=37.07%
      Kanigel07 UD80 90K th=10d (G=12,Gs=20)   : Dc= 7.56, L= 8.38% (b=0.3:  5.86%), TDoS dD=19.74%
      Kanigel07 UD80 90K th=15d (G=12,Gs=20)   : Dc= 7.56, L=28.44% (b=0.3: 19.91%), TDoS dD=34.38%
      Kanigel07 UD80 90K th=15d (1L,G=12,Gs=0) : Dc=12.68, L=12.58% (b=0.3:  8.81%), TDoS dD=34.38%
      Kanigel07 UD80 115K th=15d (G=18,Gs=25)  : Dc= 8.99, L=14.73% (b=0.3: 10.31%), TDoS dD=23.13%
  6c. Ideta 2025 Bi-2223 UD75 IP (150K & 200K) & UD80 IP (96K) Sensitivity (dE=5-7 meV, D0=70-80 meV):
      dE=5.0 (sig=2.12): 150K Gtot=27.25, 1L Dc=16.02 (phi_c=6.2d) | MRDP phi=3.3d bounds: G<=18.69(L>0), <=14.19(L>=5%), <=12.40(L>=10%)
        Planckian G=0.6kBT=7.76 meV -> L(3.3d)=32.8%, L(1.7d)=7.2% | 200K Gtot=39.83, merge phi=5.0d needs G>=21.64(L<5%), >=28.23(L=0)
      dE=6.0 (sig=2.55): 150K Gtot=27.15, 1L Dc=16.08 (phi_c=6.2d) | MRDP phi=3.3d bounds: G<=18.45(L>0), <=13.95(L>=5%), <=12.16(L>=10%)
        Planckian G=0.6kBT=7.76 meV -> L(3.3d)=31.2%, L(1.7d)=6.0% | 200K Gtot=39.76, merge phi=5.0d needs G>=21.48(L<5%), >=28.07(L=0)
      dE=7.0 (sig=2.97): 150K Gtot=27.02, 1L Dc=16.15 (phi_c=6.2d) | MRDP phi=3.3d bounds: G<=18.16(L>0), <=13.66(L>=5%), <=11.87(L>=10%)
        Planckian G=0.6kBT=7.76 meV -> L(3.3d)=29.4%, L(1.7d)=4.9% | 200K Gtot=39.67, merge phi=5.0d needs G>=21.28(L<5%), >=27.87(L=0)
      Sensitivity D0=70 meV (dE=6.0, phi=3.3d, D=8.05): G<=13.23(L>=5%), G<=11.48(L>=10%)
      Sensitivity D0=80 meV (dE=6.0, phi=3.3d, D=9.19): G<=14.65(L>=5%), G<=12.82(L>=10%)
      UD80 IP 96K (FWHM~26 -> Gtot=12.26): 1L Dc=7.91 (> D(2.7d)=7.06 -> fails!), MRDP(G=0.6kBT=4.96) Dc=2.56 (< D(1.5d)=3.93 -> point node!)
  6d. Regime II Quantitative Refutation (Kondo 2013 D_MDC, Figs. 2 & 3, dE=10 meV):
      Bi-2212 OP93 165K (raw dD_AN=0.22, FWHM sig=4.25):
        G_AN=47.02 meV, D_dwave(20d)=24.43 meV -> pred dD(iso)=11.08% (3.69x obs<=3%), dD(0.5*G_AN)=29.82%
        Strict upper bound D(20d) <= 11.92 meV (48.8% d-wave at eps=3%; 15.62 meV at eps=5%) | req G_arc/G_AN >= 2.07
      Bi-2212 OP93 165K (12K-corr dD_AN=0.20, 10-90% sig=3.90):
        G_AN=50.38 meV, D_dwave(20d)=24.43 meV -> pred dD(iso)=9.90% (3.30x obs<=3%), dD(0.5*G_AN)=27.57%
        Strict upper bound D(20d) <= 12.73 meV (52.1% d-wave at eps=3%; 16.69 meV at eps=5%) | req G_arc/G_AN >= 1.93
      Bi-2212 OP93 180K (12K-corr dD_AN=0.143, FWHM sig=4.25):
        G_AN=62.88 meV, D_dwave(20d)=24.43 meV -> pred dD(iso)=6.71% (2.24x obs<=3%), dD(0.5*G_AN)=20.53%
        Strict upper bound D(20d) <= 15.86 meV (64.9% d-wave at eps=3%; 20.79 meV at eps=5%) | req G_arc/G_AN >= 1.55
      Bi-2201 OP32 140K (raw dD_AN=0.16, FWHM sig=4.25):
        G_AN=52.27 meV, D_dwave(24d)=25.27 meV -> pred dD(iso)=9.83% (3.28x obs<=3%), dD(0.5*G_AN)=27.40%
        Strict upper bound D(24d) <= 13.22 meV (52.3% d-wave at eps=3%; 17.33 meV at eps=5%) | req G_arc/G_AN >= 1.92
      Bi-2201 OP32 140K (12K-corr dD_AN=0.144, 10-90% sig=3.90):
        G_AN=56.00 meV, D_dwave(24d)=25.27 meV -> pred dD(iso)=8.76% (2.92x obs<=3%), dD(0.5*G_AN)=25.23%
        Strict upper bound D(24d) <= 14.13 meV (55.9% d-wave at eps=3%; 18.53 meV at eps=5%) | req G_arc/G_AN >= 1.80

[SECTION 7] Numerical Convergence Checks
  7a. Integration window (8/12/16 sig_R) for Dc_MRDP: 2.3663147210, 2.3663147210, 2.3663147210 (diff 12-16 = 8.88e-15)
  7b. Parseval grid (N=5001/20001/40001) for eta_fix: 0.0243480958, 0.0243474352, 0.0243474022 (diff 20k-40k = 3.30e-08)

====================================================================================
ALL CHECKS PASSED CLEANLY in 23.79 s.
====================================================================================
```

---

## Sources

Every source listed below was downloaded and directly inspected during this investigation:

1. E. Fradkin, S. A. Kivelson, and J. M. Tranquada, *Colloquium: Theory of intertwined orders in high temperature superconductors*, Rev. Mod. Phys. **87**, 457 (2015), Sec. VI.1 — `arXiv:1407.4480`, https://arxiv.org/abs/1407.4480
2. S.-I. Ideta et al., *Proximity-induced nodal metal in an extremely underdoped CuO$_2$ plane in triple-layer cuprates*, Nature Communications **16**, 9470 (2025) — DOI `10.1038/s41467-025-64492-x`, `arXiv:2502.16013`, https://www.nature.com/articles/s41467-025-64492-x, https://arxiv.org/abs/2502.16013
3. C. Proust and L. Taillefer, *The remarkable underlying ground states of cuprate superconductors*, Annu. Rev. Condens. Matter Phys. **10**, 409 (2019), Future Issues item 3 — `arXiv:1807.05074`, https://arxiv.org/abs/1807.05074
4. J. A. Sobota, Y. He, and Z.-X. Shen, *Angle-resolved photoemission studies of quantum materials*, Rev. Mod. Phys. **93**, 025006 (2021), Sec. IV.B–IV.D — `arXiv:2008.02378`, https://arxiv.org/abs/2008.02378
5. M. R. Norman et al., *Destruction of the Fermi surface in underdoped high-$T_c$ superconductors*, Nature **392**, 157 (1998) — `cond-mat/9710163`, https://arxiv.org/abs/cond-mat/9710163
6. M. R. Norman, M. Randeria, H. Ding, and J. C. Campuzano, *Phenomenology of the low-energy spectral function in high-$T_c$ superconductors*, Phys. Rev. B **57**, R11093 (1998) — `cond-mat/9711232`, https://arxiv.org/abs/cond-mat/9711232
7. A. A. Kordyuk et al., *Measuring the gap with ARPES*, Phys. Rev. B **67**, 064504 (2003) — `cond-mat/0208418`, https://arxiv.org/abs/cond-mat/0208418
8. K.-Y. Yang, T. M. Rice, and F.-C. Zhang, *Phenomenological theory of the pseudogap state*, Phys. Rev. B **73**, 174501 (2006) — `cond-mat/0602164`, https://arxiv.org/abs/cond-mat/0602164
9. A. Kanigel et al., *Evolution of the pseudogap from Fermi arcs to the nodal liquid*, Nature Physics **2**, 447 (2006) — `cond-mat/0605499`, https://arxiv.org/abs/cond-mat/0605499
10. M. R. Norman, A. Kanigel, M. Randeria, U. Chatterjee, and J. C. Campuzano, *Modeling the Fermi arc in underdoped cuprates*, Phys. Rev. B **76**, 174501 (2007) — `arXiv:0708.1713`, https://arxiv.org/abs/0708.1713
11. A. Kanigel et al., *Protected nodes and the collapse of Fermi arcs in high-$T_c$ cuprate superconductors*, Phys. Rev. Lett. **99**, 157001 (2007) — `arXiv:0708.4099`, https://arxiv.org/abs/0708.4099
12. A. V. Chubukov, M. R. Norman, A. J. Millis, and E. Abrahams, *Gapless pairing and the Fermi arc in the cuprates*, Phys. Rev. B **76**, 180501(R) (2007) — `arXiv:0709.1650`, https://arxiv.org/abs/0709.1650
13. W. S. Lee et al., *Abrupt onset of a second energy gap at the superconducting transition of underdoped Bi2212*, Nature **450**, 81 (2007) — `arXiv:0801.2819`, https://arxiv.org/abs/0801.2819
14. T. Kondo et al., *Disentangling Cooper-pair formation above the transition temperature from the pseudogap state in the cuprates*, Nature Physics **7**, 21 (2011) — `arXiv:1005.5309`, https://arxiv.org/abs/1005.5309
15. T. J. Reber et al., *The origin and non-quasiparticle nature of Fermi arcs in Bi$_2$Sr$_2$CaCu$_2$O$_{8+\delta}$*, Nature Physics **8**, 606 (2012) — `arXiv:1408.0441`, https://arxiv.org/abs/1408.0441
16. T. J. Reber et al., *Prepairing and the "filling" gap in the cuprates from the tomographic density of states*, Phys. Rev. B **87**, 060506(R) (2013) — `arXiv:1408.6084`, https://arxiv.org/abs/1408.6084
17. T. Kondo et al., *Formation of gapless Fermi arcs and fingerprints of order in the pseudogap state of cuprate superconductors*, Phys. Rev. Lett. **111**, 157003 (2013) — `arXiv:1208.3448`, https://arxiv.org/abs/1208.3448
18. T. Kondo et al., *Point nodes persisting far beyond $T_c$ in Bi2212*, Nature Communications **6**, 7699 (2015) — DOI `10.1038/ncomms8699`, `PMC4510699`, https://www.nature.com/articles/ncomms8699
19. T. J. Reber et al., *A unified form of low-energy nodal electronic interactions in hole-doped cuprate superconductors*, `arXiv:1508.06252` (2015) — https://arxiv.org/abs/1508.06252
20. F. Herman and R. Hlubina, *Microscopic interpretation of the Dynes formula for the tunneling density of states*, Phys. Rev. B **94**, 144508 (2016) — `arXiv:1606.02983`, https://arxiv.org/abs/1606.02983
21. F. Herman and R. Hlubina, *Thermodynamic properties of Dynes superconductors*, Phys. Rev. B **95**, 094514 (2017) — `arXiv:1701.04430`, https://arxiv.org/abs/1701.04430
22. Y. He et al., *Superconducting fluctuations in overdoped Bi$_2$Sr$_2$CaCu$_2$O$_{8+\delta}$*, Phys. Rev. X **11**, 031068 (2021) — `arXiv:2009.10932`, https://arxiv.org/abs/2009.10932
23. M. Shah, H. Zhao, and U. Chatterjee, *Particle-hole symmetry of the pseudogap state in underdoped Bi$_2$Sr$_2$CaCu$_2$O$_{8+\delta}$*, `arXiv:2509.12568` (2025) — https://arxiv.org/abs/2509.12568
24. F. Herman, L. Gelenekyová, H. Havranová, and R. Hlubina, *Two-lifetime model for the cuprates revisited*, Phys. Rev. B **114**, 134512 (2026) — DOI `10.1103/zzhc-2n9f`, `arXiv:2602.02097`, https://arxiv.org/abs/2602.02097

---

## Comparison with known results

- **Earlier Physics Commons submissions:** Zero earlier GitHub submissions exist for PC-2072 / PC-002072.
- **Comparison with Norman et al. (PRB 2007) and Chubukov et al. (PRB 2007):** Those works derived only the unconvolved ($\sigma_R = 0$) single-lifetime ($\Gamma_0 = \Gamma_1 = \Gamma$) peak-merging criterion $\Delta_c^{\mathrm{1L}} = \Gamma/\sqrt{3}$. Our **Theorems 1–2** generalize this to exact two-lifetime NF ($\Delta_c^{\mathrm{NF}} = \Gamma_0^{3/2}/\sqrt{2\Gamma_0+\Gamma_1}$), exact consistent MRDP ($3\Delta^2(\omega_*+\Gamma_s)(2\omega_*+\Gamma_s) = 2\Gamma^2\omega_*^2$), finite Gaussian resolution $\sigma_R > 0$ (exact Faddeeva criteria and closed-form $I_2(\Gamma, \sigma_R)$ large-$\Gamma_s$ asymptotic), dip-visibility thresholds $\Delta_{\mathrm{vis}}(\epsilon_{\mathrm{dip}}, b)$, and the exact momentum-resolution equivalence $\Gamma_s^{\mathrm{eff}} = \Gamma_s + \Gamma_k$. Crucially, we prove that the 1L criterion fails in opposite directions when applied to real Bi-cuprates: it overpredicts apparent arc formation by $2.5\times\text{--}7\times$ whenever $\Gamma_s \gg \Gamma$ (refuted by both Kondo 2015 Bi-2212 OP92 at $\theta = 4.4^\circ, 92$ K and Ideta 2025 Bi-2223 UD75 IP at $150$ K).
- **Comparison with Herman & Hlubina (PRB 2016, 2017) and Herman et al. (PRB 2026, `arXiv:2602.02097`):** Herman & Hlubina introduced the consistent two-lifetime Dynes/MRDP Green's function and extracted $(\Delta, \Gamma, \Gamma_s)$ from Kondo 2015's Bi-2212 OP92 data ($\sigma_R = 0$ fits). They did not derive the peak-merging threshold $\Delta_c^{\mathrm{MRDP}}(\Gamma, \Gamma_s, \sigma_R)$, did not identify the forward-scattering anti-broadening paradox or the exact momentum-resolution contour equivalence, and did not notice that their own extracted parameters at $\theta = 4.4^\circ, 92$ K ($\Delta = 1.6 < \Gamma/\sqrt{3} = 2.08$ meV) and $\theta = 10^\circ, 94$ K ($\Delta = 3.1 < \Gamma/\sqrt{3} = 3.46$ meV) lie strictly inside the regime where only $\Gamma_s$ preserves the double peak.
- **Comparison with Reber et al. (Nat. Phys. 2012, PRB 2013, `1508.06252`) and Kondo et al. (PRL 2013, Nat. Commun. 2015):** Reber et al. empirically noted that symmetrized EDCs fail near $\Gamma \gtrsim \Delta$ while TDoS remains sensitive, and qualitatively described forward scattering as Lorentzian momentum convolution; Kondo et al. (2013) introduced $D_{\mathrm{MDC}}(E_F, T)$ empirically as thermally insensitive and observed a two-stage collapse at $T^*$ and $T_{\mathrm{arc}}$. Our **Theorems 1c, 4, and 5** supply the missing exact proofs: (i) Lorentzian momentum convolution reproduces MRDP identically; (ii) $D_{\mathrm{MDC}}^{\sigma_R, T}(E_F)$ is identically $T$- and $\Gamma_s$-independent and globally immune to peak merging ($[\rho_{\mathrm{Dynes}} * R_{\sigma_R}]''(0) > 0$ for all $\Delta > 0, \Gamma \ge 0, \sigma_R > 0$); (iii) exact Laguerre and Hermite $L^2$/Cramér–Rao bounds quantify the $2.5\times\text{--}30\times$ superior gap sensitivity of TDoS over single $k_F$-EDCs; and (iv) inverting Kondo 2013's $D_{\mathrm{MDC}}$ data yields explicit quantitative upper bounds $\Delta(\theta_{\mathrm{arc}}) \le 49\text{--}56\%$ of $\Delta_d(\theta_{\mathrm{arc}})$ and inverted-anisotropy refutation ($\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.80\text{--}2.07$) in Regime II.
- **Comparison with Ideta et al. (Nat. Commun. 16, 9470 (2025)):** Ideta et al. observed a robust point node up to $100\text{--}150$ K and an arc with lost electron-hole symmetry by $200$ K in UD75 Bi-2223 IP using FD-divided EDCs ($\Delta E = 5\text{--}7$ meV), without line-shape modeling of resolution or scattering. Our **Theorems 1–3** turn their observation into quantitative constraints: (i) ruling out the 1L scattering picture at $150$ K ($\Delta_c^{\mathrm{1L}} = 16.1$ meV vs resolved $\phi = 3.3^\circ$ gap $8.6$ meV) and bounding clean-IP pair breaking to $\Gamma(150\text{ K}) \le 11.9\text{--}14.2$ meV ($\Gamma_s \ge 13\text{--}15$ meV, consistent with Planckian $\Gamma \approx 0.6 k_B T = 7.76$ meV); and (ii) proving via the exact FD-division shift-symmetry theorem that the unoccupied-peak suppression at $200$ K cannot arise from finite-resolution FD division ($0.00\%$ peak-height asymmetry in $g_{\mathrm{conv}}$, opposite-sign $+1.1\%$ amplification in $g_{\mathrm{bare}}$), establishing genuine entry into Regime II.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-062 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
