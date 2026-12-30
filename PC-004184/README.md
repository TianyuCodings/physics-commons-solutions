# PC-4184: All-orders high-χ quantum electrodynamics in a constant crossed field

## Result

Within the coupled bare-vertex Dyson–Schwinger (dressed-propagator rainbow + vacuum-polarization bubble-chain) sector of QED in a constant crossed electromagnetic field (CCF, $E=B$, $\mathbf{E}\perp\mathbf{B}$, $\hbar=c=1$, $\alpha = e^2/(4\pi) = 1/137.035999084$), we determine which radiative contributions control electron and probe-photon propagation across the entire high-$\chi$ plane ($\chi \gg 1$, $g = \alpha\chi^{2/3}$ from $g \ll 1$ through $g \gg \alpha^{-3}$), correct a qualitative cutoff artifact in the published electron bubble-chain resummation, refute Narozhny's conjectured $g = \alpha\chi^{2/3}$ perturbative expansion inside the 4-loop+ photon polarization operator, and obtain a closed coupled electron–photon resummation governing complex poles, radiative attenuation, and pair-conversion instability across four distinct physical regimes.

### Core Findings (Verified in `verify.py`)

1. **Cutoff-Free Double-Wick-Rotation Evaluation of $\delta\mathcal{M}^{(\rm III)}$ (Correcting Mironov–Meuren–Fedotov `2003.06909`):**
   Evaluating the $l^2$-weighted bubble-chain electron self-energy integral without the ad hoc sharp proper-time cutoff $\theta(\tau - \tau_{\rm eff}^{(1)})$ used in Ref. [5] (`arXiv:2003.06909`), exact contour deformation to the upper half-plane followed by a double Wick rotation $(\lambda = l^2/m^2 \to -Q^2,\; \chi_l \to +i\kappa)$ maps the leading $g \gg 1$ coefficient to a strictly positive Euclidean integral:
   $$\delta\mathcal{M}_{\rm BC}^{(\rm III)}(\chi)\Big|_{g\gg 1} = -i B^{(0)}(\alpha)\,\alpha^2\chi m^2, \qquad B^{(0)}(\alpha) = \frac{1}{2\pi}\sum_{i=1}^2 \int_0^\infty\frac{d\kappa}{\kappa^2}\int_0^\infty dQ^2\,\frac{[Z^{\rm E}(Q^2,\kappa)]^2\,\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}(Q^2,\kappa)\,\pi_i^{\rm E}(Q^2,\kappa)} > 0.$$
   - **Proved vanishing of the leading $\mathcal{O}(\alpha^2\chi m^2)$ real part:** $\operatorname{Re} C_{\rm tot, exact}^{(\rm III)}(\alpha) \equiv 0$ identically for all $\alpha > 0$ (both for $Z=1$ and with the exact field-dependent effective charge $Z^{\rm E} = [1 - \widehat{\Pi}(-Q^2, +i\kappa)]^{-1}$). The finite-$\chi$ real part is dynamically screened from Ritus's perturbative 2-loop value $\operatorname{Re}\mathcal{M}^{(1)}/(\alpha^2\chi m^2) = -\frac{13}{36\sqrt{3}} \approx -0.208488$ ($g \ll 1$) down to zero as $\propto -\chi^{-1/3}$ ($d\ln|\operatorname{Re} C|/d\ln\chi = -0.3344$ over $\chi \in [10^4, 10^8]$). Thus the negative real coefficient $-0.103\,\alpha^2\chi m^2$ of Ref. [5]—and its predicted tachyonic sign reversal of $\operatorname{Re}\mathcal{M}$ at $\chi \gg \alpha^{-3}$—is an artifact of the sharp proper-time cutoff. Instead, the leading real electron mass-squared shift stays strictly positive:
     $$\operatorname{Re}\mathcal{M}_{\rm DS}(\chi) \simeq \left(0.843220\,\alpha - 0.995012\,\alpha^{3/2}\right)\chi^{2/3} m^2 = +0.758222\,\alpha\chi^{2/3} m^2 > 0.$$
   - **Cutoff-free attenuation coefficient:** At $\alpha = 1/137.035999084$,
     $$B_1^{(0)} = 0.547620,\quad B_2^{(0)} = 0.817912,\quad B^{(0)} = 1.365531 \quad (Z=1),$$
     $$B_1^{(0)}(Z) = 0.548981,\quad B_2^{(0)}(Z) = 0.819842,\quad B^{(0)}(Z) = 1.368823 \quad (\text{exact } Z,\; +0.2411\%),$$
     exceeding the sharp-cutoff imaginary coefficient of Ref. [5] ($1.174953$, printed as $1.18$) by $+16.22\%$ ($+15.72\%$). As $\alpha \to 0$, $B^{(0)}(\alpha) = \frac{13}{12\pi\sqrt{3}}\ln(1/\alpha) + b_0 + \mathcal{O}(\alpha)$ with $b_0 \approx 0.3834$.

2. **Resolution of 4-Loop+ Photon Polarization Scaling (Refuting $g_l = \alpha\chi_l^{2/3}$ Inside $\Pi_{1,2}$):**
   Inside the 1PI photon polarization operator $\Pi_{1,2}(l^2,\chi_l)$, exact causal proper-time convolution $\theta(s_1 - \tilde s_{\rm in})$ truncates the proper time of any internal $r$-bubble electron self-energy insertion (and of $r$-bubble ladder exchanges across the $e^+e^-$ loop) at the outer pair-formation proper time $s_1 \lesssim m^{-2}\chi_1^{-2/3}$. This caps the inner bubble-chain parameter at
   $$g_\Pi \equiv \alpha\chi_l^{1/3} = \sqrt{\alpha g_l} \ll g_l,$$
   both on the bare shell ($l^2=0$) and at the dressed photon pole ($l^2 = Z\Pi_{1,2}(l^2,\chi_l)$, where $|l^2|/(m^2\chi_l^{2/3}) \le 0.0026 \ll 1$). For all $r \ge 2$ ($L = r+2 \ge 4$ loops),
   $$\delta\Pi_{1,2}^{(r+2)}(0,\chi_l) \sim \alpha^{r+2} m^2 \chi_l^{(r+2)/3} = \Pi_{1,2}^{(1)}(0,\chi_l)\cdot \alpha\, g_\Pi^r,$$
   yielding **$\alpha^4\chi_l^{4/3}$ at 4 loops** and **$\alpha^5\chi_l^{5/3}$ at 5 loops** (verified slopes $0.6730 \to 2/3$ and $1.0002 \to 1$), refuting Narozhny's 1980 conjecture that $g_l = \alpha\chi_l^{2/3}$ governs $\Pi_{1,2}$ from 4 loops onward ($\alpha^4\chi_l^{5/3}$). Consequently, throughout Regime II ($1 \lesssim g_l \ll \alpha^{-1}$, i.e., $1.60\times 10^3 \lesssim \chi_l \ll 2.57\times 10^6$), probe-photon propagation and pair conversion remain strictly perturbative in $g_\Pi \ll 1$ even after the electron bubble-chain series breaks down ($g \gtrsim 1$).

3. **Exact Null-Shift Identity, On-Pole Electron Fixed Point, and Rainbow Suppression:**
   For the dominant $V^{(2)}$ CCF self-energy structure $\Sigma(q,F) = \frac{\mathcal{M}(\chi_q)}{2(kq)}(\gamma k)$ of Ref. [6] (`arXiv:2109.00634`), the extra numerator terms $\Delta\mathcal{V}^{(2)}$ in its proper-time representation cancel algebraically against $p^2$ integration-by-parts boundary terms, yielding a closed null-shift representation of $S^c(x'',x')$. For the leading linear-in-$\chi$ attenuation $\mathcal{M}_{\rm lin}(\chi) = -i B\alpha^2\chi m^2$ (constant light-cone decay rate $\Gamma_+ = B\alpha^2 |e|F/(2m)$ independent of $kp > 0$):
   - **Automatic electron Ward–Takahashi consistency:** For $e(p)\to e(q)+\gamma(l)$ ($kp>0, kq>0$), $\Sigma_{\rm lin}(p)-\Sigma_{\rm lin}(q) \equiv 0$, so the bare vertex $\gamma^\mu$ satisfies $l_\mu\gamma^\mu = S^{-1}(p)-S^{-1}(q)$ identically.
   - **Exact null-shift identity and on-pole fixed point:** $\Sigma_{\rm DS}[S_{\rm lin}, D^c](p^2,\chi) = \Sigma_{\rm BC}[S_0^c, D^c](p^2 - \mathcal{M}_{\rm lin}(\chi), \chi)$. At the **physical dressed electron pole** $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$, the linear self-energy cancels identically between the external mass shell and internal propagator (verified to $2.62\times 10^{-16}$), so the leading on-pole attenuation coefficient is **unshifted** by internal rainbow dressing ($B_{\rm DS}^{\rm (pole)} = B^{(0)} = 1.365531$ for $Z=1$, $1.368823$ for exact $Z$), the wave-function residue shift $|\partial\delta\mathcal{M}^{(\rm III)}/\partial p^2| = 0.02887 = \mathcal{O}(\alpha\ln(1/\alpha))$ is $\chi$-independent, and the residual nonlinear $\chi^{2/3}$ rainbow dressing shifts $\mathcal{M}^{(0)}(\chi)$ by only a $\chi$-independent $-0.1842\%$. By contrast, evaluating $\Sigma_{\rm DS}$ on the **bare** mass shell $p^2=m^2$ yields the shifted off-shell coefficient $B_{\rm DS}^{\rm (bare)} = 1.314712$ ($-3.722\%$ for $Z=1$; $1.317721$ for exact $Z$) and reproduces Narozhny's bare-shell 3-loop diagram `(3e)` ($\alpha^3\chi^{4/3}$), which cancels completely on the dressed mass shell.

4. **Coupled-DS Photon Polarization Operator, Ultra-High-$\chi$ Damping Quenching, and Ward–Takahashi Diagnosis:**
   For $g_\Pi = \alpha\chi_l^{1/3} \gg 1$ ($\chi_l \gg \alpha^{-3} = 2.57\times 10^6$), the inner trident formation proper time $\tilde s_{\rm in}^{(\rm III)} \sim (\alpha m^2\chi_q)^{-1}$ is parametrically shorter than both the electron damping proper time $s_{\rm damp} \sim (B^{(0)}\alpha^2 m^2\chi_q)^{-1}$ (ratio $\alpha B^{(0)} \approx 0.010 \ll 1$) and the outer pair-formation proper time $s_1 \sim (m^2\chi_q^{2/3})^{-1}$. Because the electron ($kp_1>0$) and positron ($kp_2<0$) carry opposite signs of $1/(kp)$ by charge conjugation, their decay rates **add**, giving the exact bare-vertex null-shift identity
   $$\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = \Pi_{\mu\nu}^{(1)}(\tilde l) = \widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu) + \sum_{i=1}^2 \Pi_i(\tilde l^2,\chi_l)\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l), \qquad \tilde l^2 = l^2 + 2i B^{(0)}\alpha^2\chi_l m^2.$$
   - **Transverse field-induced eigenvalues $\Pi_{1,2}^{\rm DS}(l^2,\chi_l) = \Pi_{1,2}(\tilde l^2,\chi_l)$:** Controlled by the damping-quenching parameter $\eta_q \equiv B^{(0)}\alpha^2\chi_l^{1/3}$, the photon polarization operator transitions at $\chi_3 = (B^{(0)}\alpha^2)^{-3} = 2.601\times 10^{12}$ ($g_3 = 1.38\times 10^6$) into **Regime IV (damping quenching)**, where pair-conversion attenuation saturates to a universal polarization-independent plateau (vanishing asymptotic dichroism $\operatorname{Im}\Pi_2^{\rm DS}/\operatorname{Im}\Pi_1^{\rm DS} \to 1$) while the real refractive part grows logarithmically with a universal constant vacuum-birefringence splitting:
     $$\operatorname{Im}\Pi_{1,2}^{\rm DS}(0,\chi_l) \xrightarrow{\eta_q\to\infty} -\frac{m^2}{6\alpha^3[B^{(0)}]^2} = -2.300115\times 10^5\, m^2 \quad (-2.289065\times 10^5\,m^2\text{ for exact }Z),$$
     $$\operatorname{Re}\Pi_i^{\rm DS}(0,\chi_l) \simeq \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}\left(\ln\eta_q + c_{\Pi,i}\right),\quad c_{\Pi,1} = \ln 2 + \frac{2}{3}\gamma_E + \frac{1}{3}\ln 3 - \frac{7}{6} = 0.277495,\quad c_{\Pi,2} = c_{\Pi,1} + \frac{1}{2} = 0.777495,$$
     $$\operatorname{Re}\!\left[\Pi_2^{\rm DS}(0,\chi_l) - \Pi_1^{\rm DS}(0,\chi_l)\right] \xrightarrow{\eta_q\to\infty} +\frac{m^2}{2\pi\alpha^3[B^{(0)}]^2} = +2.196448\times 10^5\, m^2.$$
     The self-consistent dressed photon dispersion pole $l^2 = \Pi_1^{\rm DS}(l^2,\chi_l)$ differs from $\Pi_1^{\rm DS}(0,\chi_l)$ by $\le 1.28\times 10^{-3}$ across $\chi_l \in [10^2, 10^{16}]$, and self-consistent photon-to-electron feedback onto $B^{(0)}$ preserves $\operatorname{Re} C^{(\rm III)} \equiv 0$ identically while shifting $B^{(0)}$ by at most $-0.0989\%$.
   - **Explicit Ward–Takahashi / vertex scope boundary:** The non-transverse piece $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l) \simeq -i\frac{2}{3\pi} B^{(0)}\alpha^3\chi_l m^2 \ln(2 B^{(0)}\alpha^2\chi_l)$ of $\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}$ is the all-order resummation of Narozhny's 3-loop diagram `(3c)` ($\alpha^3\chi_l\ln^2\chi_l \to \alpha^3\chi_l\ln\chi_l$) and violates $l^\mu\Pi_{\mu\nu}=0$. While negligible throughout Regimes I–II and early Regime III ($|\text{WTI}_{\rm res}|/|\Pi_1| = 2.2\times 10^{-2}$ at $\chi_l = 10^6$, $0.20$ at $\chi_l = 10^8$), it reaches $\mathcal{O}(1)$ around $\chi_l \sim 10^{10}$ ($\eta_q\ln\chi_l \sim 1$), pinpointing the crossover scale where multi-loop 1PI ladder/transverse-vertex resummation (Chudakov $e^+e^-$ dipole cancellation) becomes indispensable for photon propagation.

### Four-Regime Propagation & Attenuation Map ($\chi \gg 1$)

| Regime | Range of $\chi$ (and $g = \alpha\chi^{2/3}$) | Controlling parameter(s) | Electron complex mass shift $\mathcal{M}_e(\chi)/m^2$ (on dressed pole) | Probe-photon eigenvalue $\Pi_i^{\rm DS}(0,\chi_l)/m^2$ (transverse projection) |
|---|---|---|---|---|
| **I (Perturbative)** | $1 \ll \chi \ll 1.60\times 10^3$ ($g \ll 1$) | $g \ll 1$, $g_\Pi \ll 1$ | $\mathcal{M}^{(0)} + \mathcal{M}^{(1)}_{\rm Ritus}$ ($0.843\alpha\chi^{2/3}(1-i\sqrt{3})$ + 2-loop $\alpha^2\chi\ln\chi$) | $\Pi_i^{(1)} = \alpha K_i\chi_l^{2/3}$ ($K_2 = \frac{3}{2}K_1$, perturbative in $g_\Pi$) |
| **II (Electron bubble breakdown; perturbative photon)** | $1.60\times 10^3 \lesssim \chi \ll 2.57\times 10^6$ ($1 \lesssim g \ll 137$) | $g \gtrsim 1$, $g_\Pi = \alpha\chi^{1/3} \ll 1$ | $\operatorname{Re} \simeq +0.758\alpha\chi^{2/3}$; $-\operatorname{Im}$ transitions from $1.314\alpha\chi^{2/3}$ to $1.366\alpha^2\chi$ at $\chi_* = 2.29\times 10^6$ ($g_* = 126.8$) | Perturbative in $g_\Pi \ll 1$: $\Pi_i^{(1)}[1 + \mathcal{O}(\alpha g_\Pi\ln^2\chi_l)]$ |
| **III (Trident-dominated electron; coupled photon)** | $2.57\times 10^6 \lesssim \chi \ll 2.60\times 10^{12}$ ($137 \lesssim g \ll 1.38\times 10^6$) | $g_\Pi \gtrsim 1$, $\eta_q = B^{(0)}\alpha^2\chi^{1/3} \ll 1$ | $\operatorname{Re} \simeq +0.758\alpha\chi^{2/3} > 0$; $-\operatorname{Im} \simeq 1.366\alpha^2\chi$ (trident pair-conversion dominated) | $\Pi_i(2iB^{(0)}\alpha^2\chi_l m^2, \chi_l) \simeq \alpha K_i\chi_l^{2/3}[1 - \mathcal{O}(\eta_q)]$; WTI vertex residual $\mathcal{O}(1)$ near $\chi_l\sim 10^{10}$ |
| **IV (Damping quenching)** | $\chi \gtrsim 2.60\times 10^{12}$ ($g \gtrsim 1.38\times 10^6$) | $\eta_q \gtrsim 1$ | $\operatorname{Re} \simeq +0.758\alpha\chi^{2/3} > 0$; $-\operatorname{Im} \simeq 1.366\alpha^2\chi$ (unquenched: inner bubbles live at $\chi_l\sim 1$) | $-\operatorname{Im}\Pi_{1,2}^{\rm DS} \to 2.300\times 10^5$ (saturated, dichroism $\to 0$); $\operatorname{Re}\Pi_i^{\rm DS} \simeq 4.393\times 10^5(\ln\eta_q + c_{\Pi,i})$ (subject to unresummed 1PI ladder/vertex corrections for $\eta_q\ln\chi_l \gtrsim 1$) |

## Claim

partial result

## Which open part

Physics Commons problem PC-4184 (`PC-004184`) asks to determine which radiative contributions control electron and photon propagation at $\chi \gg 1$ with $g = \alpha\chi^{2/3} \gtrsim 1$, and to give a controlled resummation or nonperturbative calculation of their leading high-$\chi$ propagation and attenuation accounting simultaneously for electron photon-emission instability and probe-photon pair-conversion instability while recovering the perturbative $g \ll 1$ limit.

Published literature through December 2026 [1–6, 11–18] had only resummed 1-loop polarization bubbles on a single internal photon line inside the bare-propagator electron self-energy (using an ad hoc sharp proper-time cutoff in $\delta\mathcal{M}^{(\rm III)}$ [5]), leaving explicitly open: (i) eliminating the cutoff ambiguity in $\delta\mathcal{M}^{(\rm III)}$ and checking the claimed tachyonic turnover of $\operatorname{Re}\mathcal{M}$; (ii) determining the 4-loop+ ($r \ge 2$) scaling of the photon polarization operator $\Pi_{1,2}$ (explicitly noted as "yet to be accurately calculated" in Ref. [5] Sec. I and Ref. [2] Sec. 6); (iii) dressing the internal electron propagators in both $\Sigma$ and $\Pi_{\mu\nu}$ to close and solve the coupled Dyson–Schwinger (DS) equations (explicitly left open in Ref. [6] Sec. V); and (iv) assessing multi-loop 1PI vertex and non-planar corrections [2, 6, 8].

This work resolves parts (i), (ii), and (iii) completely within the coupled bare-vertex / transverse-projected dressed-propagator Dyson–Schwinger sector (rainbow + bubble-chain resummation), establishes a quantitative four-regime phase diagram recovering the perturbative $g \ll 1$ limit, and quantitatively diagnoses part (iv): it proves automatic bare-vertex Ward–Takahashi consistency for the leading linear-in-$\chi$ electron self-energy while proving that the bare-vertex photon loop incurs a non-transverse Ward–Takahashi residual $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ that becomes $\mathcal{O}(1)$ at $\chi_l \sim 10^{10}$. Because full multi-loop 1PI vertex and non-planar ladder resummations (needed to resolve the Ward–Takahashi residual in $\Pi_{\mu\nu}$ at $\chi_l \gtrsim 10^{10}$ and to test potential non-bubble vertex enhancements beyond 1 loop [8]) remain uncomputed, this contribution is rigorously classified as a `partial result`.

## Derivation

### 1. Exact Double-Wick-Rotation Evaluation of $\delta\mathcal{M}^{(\rm III)}$

In a CCF with field tensor $F_{\mu\nu} = k_\mu a_\nu - k_\nu a_\mu$ ($k^2 = 0$, $k\cdot a = 0$, $a^2 = -m^2\xi^2/e^2$, $\chi(p) = |e|\sqrt{-(F_{\mu\nu}p^\nu)^2}/m^3 = \kappa_0|kp|$ with $\kappa_0 = |e|\sqrt{-a^2}/m^3$), the 1-loop renormalized photon polarization tensor has exact decomposition [5] (Eqs. (49)–(51), Appendix Eqs. (A1)–(A7)):
$$\Pi_{\mu\nu}(l) = \widehat{\Pi}(l^2,\chi_l)(l^2 g_{\mu\nu} - l_\mu l_\nu) + \sum_{i=1}^2 \Pi_i(l^2,\chi_l)\,\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l),$$
with $\epsilon_\mu^{(1)} = eF_{\mu\nu}l^\nu/(m^3\chi_l)$, $\epsilon_\mu^{(2)} = eF^*_{\mu\nu}l^\nu/(m^3\chi_l)$, $(\epsilon^{(i)})^2 = -1$, $\epsilon^{(i)}\cdot l = \epsilon^{(i)}\cdot k = 0$, and eigenvalues $\Pi_i(l^2,\chi_l) = \alpha m^2 \pi_i(\lambda,\chi_l)$ ($\lambda \equiv l^2/m^2$):
$$\pi_{1,2}(\lambda,\chi_l) = \frac{4\chi_l^{2/3}}{3\pi}\int_4^\infty \frac{dv}{v^{13/6}}\frac{v + \frac{1}{2} \mp \frac{3}{2}}{\sqrt{v-4}} f'(\zeta), \qquad \zeta = \left(\frac{v}{\chi_l}\right)^{2/3}\left(1 - \frac{\lambda}{v}\right),$$
$$\widehat{\Pi}(\lambda,\chi_l) = -\frac{4\alpha}{\pi}\int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\left[f_1(\zeta) - \ln\!\left(1 - \frac{\lambda}{v}\right)\right],$$
where $f(\zeta) = i\int_0^\infty ds\,e^{-i(\zeta s + s^3/3)}$, $f'(\zeta) = \int_0^\infty ds\,s\,e^{-i(\zeta s + s^3/3)}$, and $f_1(\zeta) = \int_\zeta^\infty dz\,[f(z) - 1/z] = \int_0^\infty \frac{ds}{s} e^{-i\zeta s}(e^{-is^3/3}-1)$. On the bare mass shell $\lambda = 0$, the exact sum rules
$$\int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_1(0,\chi_l) = -\frac{5i}{6\sqrt{3}}, \qquad \int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_2(0,\chi_l) = -\frac{4i}{3\sqrt{3}}, \qquad \sum_{i=1}^2 \int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_i(0,\chi_l) = -\frac{13i}{6\sqrt{3}}$$
follow directly from integrating $\chi_l$ before $s$ and $v$.

Starting from the exact unapproximated $l^2$-weighted $\mathrm{Ai}_1$-term of the bubble-chain electron self-energy in Ref. [5] Eq. (17) (before introducing the sharp proper-time cutoff $\theta(\tau - \tau_{\rm eff}^{(1)})$), performing the $\mu$-integral via $\int_{-\infty}^\infty \frac{d\mu}{\mu+i0} e^{-i\mu s} = -2\pi i\,\theta(s)$ gives the exact unapproximated representation for $C_i^{(\rm III)}(\chi) \equiv \delta\mathcal{M}_i^{(\rm III)}(\chi)/(\alpha^2\chi m^2)$:
$$C_i^{(\rm III)}(\chi) = \frac{i}{4\pi^2}\int_0^\infty \frac{du}{\chi(1+u)^2}\frac{u^2+2u+2}{2u^2}\int_{-\infty}^\infty d\lambda\, \frac{[Z(\lambda,\chi_l)]^2\,\pi_i(\lambda,\chi_l)}{\lambda - \alpha Z(\lambda,\chi_l)\,\pi_i(\lambda,\chi_l)}\, K\!\left(z_0 + \tau_0\lambda\right),$$
where $\chi_l = u\chi/(1+u)$, $z_0 = (u/\chi)^{2/3}$, $\tau_0 = z_0(1+u)/u^2$, $Z = (1-\widehat{\Pi})^{-1}$, and
$$K(w) = \int_0^\infty \frac{d\sigma}{\sigma}\left[e^{-i(\sigma^3/3 + w\sigma)} - e^{-\sigma}\right] = -\ln(iw) - \gamma_E + f_1(w).$$
Because $f'(\zeta) \sim -\zeta^{-2} \propto \lambda^{-2}$ as $|\lambda|\to\infty$ and $\pi_i(\lambda,\chi_l)$ is analytic in the upper half-plane (UHP, $\operatorname{Im}\lambda > 0$, where $-i\zeta s$ acquires $+i\lambda s/(v^{1/3}\chi_l^{2/3})$ with negative real part), $\int_{-\infty}^\infty d\lambda\,\frac{Z^2\pi_i}{\lambda - \alpha Z\pi_i} = 0$ by UHP closure, so any $\lambda$-independent constant in $K(w)$ drops out identically.

Splitting $K(w) = [-\ln(i(z_0+\tau_0\lambda)) - \gamma_E] + f_1(z_0+\tau_0\lambda)$ separates the two limits cleanly:
- **Perturbative limit ($g = \alpha\chi^{2/3} \ll 1$):** Expanding to first order in $\alpha$, the $f_1(z_0+\tau_0\lambda)$ term picks up the $\lambda = -i0$ pole, yielding $\frac{1}{2\pi}\int \frac{d\chi_l}{\chi_l^2}\pi_i(0,\chi_l)\, f_1(z_0)$ with $\operatorname{Im} f_1(0^+) = +\pi/3$ and combining with the $-\ln(iw)$ cut ($\operatorname{Im} = -\pi/2$) to reproduce Ritus's exact 2-loop real part $\operatorname{Re}\mathcal{M}^{(1)} = -\frac{13}{36\sqrt{3}}\alpha^2\chi m^2 \approx -0.208488\,\alpha^2\chi m^2$ and logarithmic imaginary part $-\frac{13}{12\pi\sqrt{3}}\alpha^2\chi m^2\ln\chi$.
- **Nonperturbative limit ($g \gg 1$):** At $\chi_l \sim 1$ ($u \sim \chi^{-1}$) and $\lambda \sim \alpha$, $|z_0 + \tau_0\lambda| \sim g \gg 1$, so $f_1(z_0+\tau_0\lambda) \sim \frac{2}{3} g^{-3}$ vanishes while $-\ln(i(z_0+\tau_0\lambda))$ has its branch cut along $\lambda = -\frac{u^2}{1+u} + iy$ ($y > 0$) in the UHP. Wrapping the contour counterclockwise around this cut (discontinuity $+2\pi i$ across $dy$) gives the exact cutoff-free representation:
  $$C_{i,\rm exact}^{(\rm III)}(\alpha) = \frac{i}{2\pi}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\int_0^\infty dy\,\frac{[Z(iy,\chi_l)]^2\,\pi_i(iy,\chi_l)}{iy - \alpha Z(iy,\chi_l)\,\pi_i(iy,\chi_l)}.$$
  Now perform a **double Wick rotation**:
  1. Rotate virtuality counterclockwise from the positive imaginary axis to the negative real (spacelike) axis: $\lambda = iy \to -Q^2$ ($Q^2 > 0$, $dy = i\,dQ^2$); no poles or cuts exist in the second quadrant $\arg\lambda \in (\pi/2, \pi)$ by causality/analyticity of $\Pi_i(\lambda,\chi_l)$.
  2. Rotate $\chi_l$ into the first quadrant: $\chi_l \to +i\kappa$ ($\kappa > 0$, $d\chi_l/\chi_l^2 = -i\,d\kappa/\kappa^2$). Under $(\lambda,\chi_l) = (-Q^2, +i\kappa)$, the Ritus argument becomes $\zeta = e^{-i\pi/3} a(Q^2,\kappa)$ with $a(Q^2,\kappa) = (v/\kappa)^{2/3}(1 + Q^2/v) > 0$. Rotating the proper-time ray $s = t e^{-i\pi/6}$ yields $f'(e^{-i\pi/3} a) = e^{-i\pi/3}\int_0^\infty dt\,t\,e^{-at - t^3/3}$, whose phase cancels identically against $\chi_l^{2/3} = e^{+i\pi/3}\kappa^{2/3}$, making $\pi_i^{\rm E}(Q^2,\kappa) \equiv \pi_i(-Q^2,+i\kappa) > 0$ **strictly real and positive**! Similarly $f_1(e^{-i\pi/3} a) = \int_0^\infty \frac{dt}{t} e^{-at}(e^{-t^3/3}-1) < 0$ is strictly real, so $\widehat{\Pi}^{\rm E}(Q^2,\kappa) \equiv \widehat{\Pi}(-Q^2,+i\kappa) > 0$ and $Z^{\rm E}(Q^2,\kappa) = [1 - \widehat{\Pi}^{\rm E}(Q^2,\kappa)]^{-1} > 1$ are strictly real and positive.

  Combining the Jacobian factors $(i/2\pi)\cdot(-i)\cdot(+i) \to -i/(2\pi)$ (checked by direct contour agreement to $2.8\times 10^{-8}$ in Suite 2) proves:
  $$C_{i,\rm exact}^{(\rm III)}(\alpha) = -\frac{i}{2\pi}\int_0^\infty \frac{d\kappa}{\kappa^2}\int_0^\infty dQ^2\,\frac{[Z^{\rm E}(Q^2,\kappa)]^2\,\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}(Q^2,\kappa)\,\pi_i^{\rm E}(Q^2,\kappa)} \equiv -i B_i^{(0)}(\alpha) \in -i\,\mathbb{R}_{>0}.$$
  **Corollary:** $\operatorname{Re} C_{i,\rm exact}^{(\rm III)}(\alpha) \equiv 0$ identically for all $\alpha > 0$. As $\alpha \to 0$, the logarithmic region $\alpha\pi_i^{\rm E}(0,\kappa) \ll Q^2 \ll \kappa^{2/3}$ contributes $\frac{1}{2\pi}\ln(1/\alpha)\int_0^\infty \frac{d\kappa}{\kappa^2}\pi_i^{\rm E}(0,\kappa)$, and since $\int_0^\infty \frac{d\kappa}{\kappa^2}\pi_{1+2}^{\rm E}(0,\kappa) = i\int_0^\infty\frac{d\chi_l}{\chi_l^2}\pi_{1+2}(0,\chi_l) = \frac{13}{6\sqrt{3}}$, we obtain the exact small-$\alpha$ leading logarithm
  $$B^{(0)}(\alpha) = \frac{13}{12\pi\sqrt{3}}\ln\frac{1}{\alpha} + b_0 + \mathcal{O}(\alpha), \qquad \frac{13}{12\pi\sqrt{3}} = 0.199091, \quad b_0 \approx 0.3834.$$
  At finite $\chi$ ($g \gg 1$), keeping the exact lower shift $\lambda_0 = -u^2/(1+u)$ produces a screened real part $\operatorname{Re} C_{\rm tot}^{(\rm III)}(\chi) \propto -\chi^{-1/3} \to 0$, giving only a subleading $\mathcal{O}(\alpha^2\chi^{2/3} m^2) = \mathcal{O}(\alpha)\cdot\mathcal{M}^{(0)}$ real shift.

### 2. Causal Proper-Time Truncation and 4-Loop+ Scaling of $\Pi_{1,2}(l^2,\chi_l)$

Consider inserting an $r$-bubble electron mass operator $\Sigma^{(r)}(p_1, F)$ ($L = r+2$ loops total) onto an internal fermion leg of the 1-loop photon polarization operator $\Pi_{\mu\nu}(l)$. In the $E_p$-representation (Ref. [6] Eqs. (28)–(32) and Appendix A Eqs. (A2)–(A7)), the bare outer fermion propagator has proper-time kernel $I_0^{\rm bare}(s_1) = 2\pi i\,\theta(s_1) e^{-im^2 s_1}$ with outer pair-formation proper time
$$s_1 \lesssim s_1^{\rm eff} = \frac{1}{m^2\chi_1^{2/3}}, \qquad \chi_1 = x\chi_l \sim \chi_l.$$
Inserting $\Sigma^{(r)}(p_1, F)$ replaces $(p_1^2 - m^2 + i0)^{-1}$ by $(p_1^2 - m^2 + i0)^{-2}\mathcal{M}^{(r)}(\mu_1,\chi_1)$ (with $\mu_1 = p_1^2 - m^2$). In its proper-time representation, $\mathcal{M}^{(r)}(\mu_1,\chi_1)$ is a causal integral over inner electron proper time $\tilde s_{\rm in} = \frac{\sigma_{\rm in}(1+u_{\rm in})}{m^2 u_{\rm in}^{1/3}\chi_1^{2/3}} > 0$ weighted by $e^{+i\mu_1\tilde s_{\rm in}}$ (analytic in the UHP of $\mu_1$). Performing the $\mu_1$-integral exactly by Cauchy's theorem yields
$$\int_{-\infty}^\infty \frac{d\mu_1}{2\pi i}\frac{e^{-i\mu_1(s_1 - \tilde s_{\rm in})}}{(\mu_1 + i0)^2} = i(s_1 - \tilde s_{\rm in})\,\theta(s_1 - \tilde s_{\rm in}), \qquad \int_{-\infty}^\infty \frac{d\mu_1}{2\pi i}\frac{e^{-i\mu_1(s_1 - \tilde s_{\rm in})}}{\mu_1 + i0} = -\theta(s_1 - \tilde s_{\rm in}).$$
Both the propagator-denominator convolution and any numerator $(\mu_1+i0)^{-1}$ term therefore enforce the **strict causal truncation** $\tilde s_{\rm in} \le s_1 \lesssim m^{-2}\chi_1^{-2/3}$, which caps the inner Airy phase variable at
$$\sigma_{\rm in} \le \hat S\, \frac{u_{\rm in}^{1/3}}{1 + u_{\rm in}}, \qquad \hat S \equiv s_1 m^2\chi_1^{2/3} = \mathcal{O}(1).$$
This contrasts sharply with an on-shell external electron ($\mu_1 = 0$), where $s_1 = \infty$ and $\sigma_{\rm in}$ extends up to $\mathcal{O}(1)$. For the dominant inner bubble kinematics $u_{\rm in} \sim \chi_1^{-1}$ ($\chi_{l,\rm in} = u_{\rm in}\chi_1 \sim 1$), the dimensionless bubble-insertion ratio $\Pi_i(0,\chi_{l,\rm in})\,\tau_{\rm in}$ is therefore capped at
$$\Pi_i(0,\chi_{l,\rm in})\,\tau_{\rm in} \sim \frac{\alpha\sigma_{\rm in}}{u_{\rm in}^{2/3}} \le \hat S\,\frac{\alpha}{u_{\rm in}^{1/3}} \sim \alpha\chi_1^{1/3} = g_\Pi \ll g_l = \alpha\chi_l^{2/3}.$$
The same causal bound applies to $r$-bubble photon ladder exchange across the $e^+e^-$ pair loop because the light-cone phase separation of the photon endpoints cannot exceed the outer pair-formation phase $|\varphi_{\rm in}| \le \Delta\varphi_\gamma \sim (2m/\xi)\chi_l^{1/3}$, capping the ladder photon proper time at $\tau_{\rm in} \lesssim \chi_l^{1/3}/m^2$ and $\Pi\cdot\tau_{\rm in} \lesssim \alpha\chi_l^{1/3} = g_\Pi$.

Evaluating the $r$-bubble integral directly gives:
- At **$L = 3$ loops ($r=1$)**: $\int_{\sigma_0}^{\sigma_{\max}} \frac{d\sigma_{\rm in}}{\sigma_{\rm in}} = \ln(\sigma_{\max}/\sigma_0) \sim \frac{1}{3}\ln\chi_1$, reproducing $\delta K_e^{(1)} \sim \alpha^2\chi_1^{1/3}\ln\chi_1$ (and with the outer $\widehat{\Pi}$ logarithm, Narozhny's 3-loop diagram `(3c)` $\sim \alpha^3\chi_l\ln^2\chi_l$).
- For **all $L = r+2 \ge 4$ loops ($r \ge 2$)**: the $\sigma_{\rm in}$-integral is power-dominated at its upper causal cutoff $\sigma_{\max} = \hat S u_{\rm in}^{1/3}$, giving $\delta K_e^{(r)} \propto \alpha^{r+1}\chi_1^{r/3}$ and hence
  $$\delta\Pi_{1,2}^{(r+2)}(0,\chi_l) \sim \alpha\chi_l^{2/3} m^2 \cdot \alpha(\alpha\chi_l^{1/3})^r = \alpha^{r+2} m^2 \chi_l^{(r+2)/3}.$$
  At the dressed photon pole $l^2 = Z\Pi_{1,2}(l^2,\chi_l)$, the shift in $\zeta$ is $|l^2|/(m^2\chi_l^{2/3}) \approx \alpha|K_1| = 0.0026 \ll 1$, shifting $\hat S$ by only $\mathcal{O}(\alpha)$ and preserving the exact $r/3$ scaling exponent (verified in Suite 3 for $r=1,2,3$ on both bare and dressed shells).

### 3. Exact Null-Shift Identity and Coupled Electron–Photon Dyson–Schwinger Solution

In the Ritus $E_p$-representation (Ref. [6] Eqs. (24)–(32)), the leading high-$\chi$ electron mass operator is dominated by $V^{(2)}(p^2,\chi) = -\mathcal{M}(p^2,\chi)/(2m^2)$ ($S = -1 + \mathcal{O}(\alpha)$, $V^{(1)} = 1 + \mathcal{O}(\alpha)$, $T, A = \mathcal{O}(\alpha\chi^{1/3})$). Since $e^2(\gamma F^2 p)/(m^4\chi^2) = \frac{m^2}{kp}(\gamma k)$ in a CCF, the dressed inverse propagator takes the form
$$D(p,F) = (\gamma p) - m - \Sigma(p,F), \qquad \Sigma(p,F) = \frac{\mathcal{M}(p^2,\chi_p)}{2(kp)}(\gamma k), \qquad D_\pm(p^2,\chi_p) = m^2 - p^2 + \mathcal{M}(p^2,\chi_p).$$
Because $k^2 = 0$, $F_{\mu\nu}k^\nu = 0$, and $k\cdot A(\phi) = 0$, defining the null-shifted momentum
$$\tilde p^\mu \equiv p^\mu - \frac{\mathcal{M}(p^2,\chi_p)}{2(kp)}\, k^\mu$$
leaves $(k\tilde p) = (kp)$, $\chi(\tilde p) = \chi(p)$, $(F\tilde p) = (Fp)$, and $(A\tilde p) = (Ap)$ strictly invariant, while $\tilde p^2 = p^2 - \mathcal{M}(p^2,\chi_p)$ and $(\gamma\tilde p + m)/(\tilde p^2 - m^2) = [(\gamma p) - \Sigma(p,F) + m]/[p^2 - m^2 - \mathcal{M}(p^2,\chi_p)]$. In the proper-time representation of Ref. [6] Appendix A (Eqs. (A2)–(A7)), this proves algebraically that the extra numerator terms $-2s V^{(2)}$ ($= +\frac{s}{m^2}\mathcal{M}$) and $-\frac{i\xi\varphi}{2m^4 s} D(1/D)'_\chi$ ($= -\frac{s}{m^2}\chi\partial_\chi\mathcal{M}$) in $\mathcal{V}^{(2)}(s,\varphi)$ cancel identically against the $p^2$ integration-by-parts boundary shift $-(m^2 + \mathcal{M} - \chi\partial_\chi\mathcal{M})$, leaving $-m^2$ unchanged! For a pole-dominated $\mathcal{M} = \mathcal{M}(\chi_p)$, changing integration variable $p_+ \to \tilde p_+$ in $S^c(x'',x') = \int \frac{d^4p}{(2\pi)^4} E_p(x'') S^c(p,F)\bar E_p(x')$ yields the **Exact Null-Shift Identity**:
$$S^c(x'',x') = \int\frac{d^4\tilde p}{(2\pi)^4}\, E_{\tilde p}(x'')\,\frac{i(\gamma\tilde p + m)}{\tilde p^2 - m^2 + i0}\,\bar E_{\tilde p}(x')\,\exp\!\left(-i\frac{\mathcal{M}(\chi_{\tilde p})}{2(k\tilde p)}\, k\cdot(x''-x')\right).$$

Now apply this identity to both coupled DS equations with $\mathcal{M}_{\rm lin}(\chi) = -i B\alpha^2\chi m^2$ ($\chi = \kappa_0|kp|$):

#### (a) Coupled Electron DS Equation ($e(p)\to e(q)+\gamma(l)$, $kp > 0$, $kq > 0$)
Since $kq = kp/(1+u) > 0$ throughout $u\in(0,\infty)$, the null shift $\delta_0 \equiv \frac{\mathcal{M}_{\rm lin}(\chi_q)}{2(kq)} = -\frac{i}{2} B\alpha^2 m^2\kappa_0$ is a **momentum-independent constant** (reflecting the boost-invariant light-cone trident decay rate $\Gamma_+ = B\alpha^2|e|F/(2m)$). Consequently:
1. **Exact bare-vertex Ward–Takahashi identity:** $D(p) - D(q) = (\gamma l) - (\delta_0 - \delta_0)(\gamma k) = (\gamma l)$ identically.
2. **Exact self-energy null-shift relation:** Pulling $e^{-i\delta_0 (kx)}$ out of $S^c(x,0)$ and combining it with $\bar E_p(x) \propto e^{+ip\cdot x}$ shifts $p^\mu \to \tilde p^\mu = p^\mu - \delta_0 k^\mu$, proving
   $$\Sigma_{\rm DS}[S_{\rm lin}, D^c](p^2,\chi) = \Sigma_{\rm BC}[S_0^c, D^c]\!\left(p^2 - \mathcal{M}_{\rm lin}(\chi),\; \chi\right).$$
3. **Exact fixed point on the physical dressed electron pole:** At the complex mass-shell pole $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$ (the root of $D_\pm(p^2,\chi)=0$), $\tilde p^2 - m^2 = \mathcal{M}_{\rm DS}(\chi) - \mathcal{M}_{\rm lin}(\chi)$ cancels the leading linear term identically! Equivalently, in the proper-time phase bracket,
   $$m^2 + \frac{1+u}{u}\mathcal{M}_{\rm lin}\!\left(\frac{\chi}{1+u}\right) - \frac{\mathcal{M}_{\rm lin}(\chi)}{u} = m^2 + 0 = m^2.$$
   Therefore:
   - The leading on-pole attenuation coefficient is **unshifted** by internal rainbow dressing: $B_{\rm DS}^{\rm (pole)} = B^{(0)}(\alpha) = 1.365531$ ($Z=1$) and $1.368823$ (exact $Z$).
   - The residual non-linear $\chi^{2/3}$ term $\Delta\mathcal{M}_{2/3}(\chi) = (C_{M0} + \sqrt{\alpha} C_{M2})\alpha\chi^{2/3} m^2$ contributes only a **$\chi$-independent $\mathcal{O}(\alpha)$** shift to the Ritus argument:
     $$\delta z_{2/3}(u) = \left(\frac{u}{\chi}\right)^{2/3}\left[\frac{1+u}{u}\Delta\mathcal{M}_{2/3}\!\left(\frac{\chi}{1+u}\right) - \frac{\Delta\mathcal{M}_{2/3}(\chi)}{u}\right] = (C_{M0} + \sqrt{\alpha}C_{M2})\,\alpha\,\frac{(1+u)^{1/3}-1}{u^{1/3}},$$
     uniformly bounded by $\le 0.012$ for all $u\in(0,\infty)$ and $\chi \to \infty$, producing a $\chi$-independent $-0.1842\%$ shift in $\mathcal{M}^{(0)}(\chi)$ (Suite 4).
   - Off-shell, the bubble-chain self-energy satisfies the exact scale-invariant law $\delta\mathcal{M}_{\rm off}^{(\rm III)}(\mu = +i\omega\chi m^2,\chi) = -i\alpha^2\mathcal{B}(\omega;\alpha)\chi m^2$, where
     $$\mathcal{B}(\omega;\alpha) = \frac{1}{2\pi}\sum_{i=1}^2\int_0^\infty\frac{d\kappa}{\kappa^2}\int_{\omega\kappa}^\infty dQ^2\,\frac{[Z^{\rm E}]^2\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}\pi_i^{\rm E}(Q^2,\kappa)}.$$
     Its derivative yields a $\chi$-independent wave-function renormalization shift $|\partial\delta\mathcal{M}^{(\rm III)}/\partial p^2| = \alpha^2|\mathcal{B}'(\alpha^2 B^{(0)})| = 0.02887 = \mathcal{O}(\alpha\ln(1/\alpha)) \ll 1$, validating the single-pole representation to $\sim 3\%$. Evaluating $\Sigma_{\rm DS}$ on the **bare** external shell $p^2=m^2$ instead of the dressed pole omits the external subtraction $-\mathcal{M}(\chi)/u$, producing both the bare-shell iterated fixed point $B_{\rm DS}^{\rm (bare)} = \mathcal{B}(\alpha^2 B_{\rm DS}^{\rm (bare)}) = 1.314712$ ($-3.722\%$) and Narozhny's bare-shell 3-loop diagram `(3e)` ($\alpha^3\chi^{4/3}$), which cancels on the dressed pole.

#### (b) Coupled Photon DS Equation ($\gamma(l) \to e^-(p_1) + e^+(p_2)$, $kp_1 > 0$, $kp_2 < 0$)
For $g_\Pi = \alpha\chi_l^{1/3} \gg 1$ ($\chi_l \gg \alpha^{-3} = 2.573\times 10^6$), the inner trident proper time $\tilde s_{\rm in}^{(\rm III)} \sim (\alpha m^2\chi_q)^{-1}$ satisfies the three-scale hierarchy
$$\tilde s_{\rm in}^{(\rm III)} \sim \frac{1}{\alpha m^2\chi_q} \;\ll\; s_{\rm damp} \sim \frac{1}{B^{(0)}\alpha^2 m^2\chi_q} \;\lesssim\; s_1 \sim \frac{1}{m^2\chi_q^{2/3}},$$
with $\tilde s_{\rm in}^{(\rm III)}/s_{\rm damp} = \alpha B^{(0)} = 0.00996 \ll 1$, so the internal electron and positron propagators both acquire their on-pole attenuation $\mathcal{M}_{\rm lin}(\chi_{1,2}) = -i B^{(0)}\alpha^2\chi_{1,2} m^2$. By charge conjugation, $\chi(p_2) = \kappa_0|kp_2| = -\kappa_0(kp_2) > 0$, so the null shift flips sign on the positron line ($kp_2 < 0$), and the two exponents **add** in $\operatorname{Tr}[\gamma_\mu S^c(x,0)\gamma_\nu S^c(0,x)]$:
$$\Delta_k^{\rm ph} \equiv \frac{\mathcal{M}_{\rm lin}(\chi_1)}{2(kp_1)} - \frac{\mathcal{M}_{\rm lin}(\chi_2)}{2(kp_2)} = 2\delta_0 = -i B^{(0)}\alpha^2 m^2\kappa_0.$$
Absorbing $e^{-i\Delta_k^{\rm ph}(kx)}$ into $e^{il\cdot x} = e^{i\tilde l\cdot x}$ with $\tilde l^\mu = l^\mu - \Delta_k^{\rm ph} k^\mu$ gives $(k\tilde l)=(kl)$, $\epsilon^{(i)}\cdot\tilde l = 0$, and the $x$- and $v$-independent complex virtuality shift
$$\tilde l^2 = l^2 - 2(kl)\Delta_k^{\rm ph} = l^2 + 2i B^{(0)}\alpha^2\chi_l m^2,$$
yielding the **Exact Bare-Vertex Photon Null-Shift Identity** for $g_\Pi \gg 1$:
$$\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = \Pi_{\mu\nu}^{(1)}(\tilde l) = \widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu) + \sum_{i=1}^2 \Pi_i(\tilde l^2,\chi_l)\,\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l).$$

1. **Transverse gauge-invariant field-induced eigenvalues $\Pi_{1,2}^{\rm DS}(l^2,\chi_l) = \Pi_{1,2}(\tilde l^2,\chi_l)$:**
   At $l^2 = 0$, the Ritus argument is $\zeta = (v/\chi_l)^{2/3} - 2i\eta_q/v^{1/3}$ with $\eta_q \equiv B^{(0)}\alpha^2\chi_l^{1/3}$.
   - For $\eta_q \ll 1$ (Regime III): $\Pi_i^{\rm DS}(0,\chi_l) \simeq \alpha K_i\chi_l^{2/3} m^2 + \mathcal{O}(\alpha^3\chi_l m^2)$.
   - For $\eta_q \gg 1$ (Regime IV, $\chi_l \gg (B^{(0)}\alpha^2)^{-3} = 2.601\times 10^{12}$): the integral is dominated by $v \sim 8\eta_q^3 = 8[B^{(0)}]^3\alpha^6\chi_l \gg 4$ (where the softer pair lepton carries $\chi_1 \simeq \chi_l/v \sim (8[B^{(0)}]^3\alpha^6)^{-1} \approx 3.3\times 10^{11}$, independent of $\chi_l$, and $(v/\chi_l)^{2/3} \sim (B^{(0)}\alpha^2)^2 \ll 1$ is negligible!). Setting $w = 2\eta_q/v^{1/3}$ gives
     $$\Pi_{1,2}^{\rm DS}(0,\chi_l) \simeq \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}\left[\int_0^{w_0} dw\, w\, f'(-iw) + \frac{1}{3}\int_4^{v_0} dv\,\frac{v + \frac{1}{2}\mp\frac{3}{2}}{v^{3/2}\sqrt{v-4}}\right], \qquad w_0 = \frac{2\eta_q}{v_0^{1/3}} \gg 1.$$
     Using $\int_0^{w_0} dw\,w\,f'(-iw) = \int_0^\infty \frac{ds}{s}[1 - (1+w_0 s)e^{-w_0 s}] e^{-is^3/3} = \ln w_0 + \frac{2}{3}\gamma_E + \frac{1}{3}\ln 3 - 1 - i\frac{\pi}{6} + \mathcal{O}(w_0^{-3})$ and $\frac{1}{3}\int_4^{v_0} dv\,\frac{v+\frac{1}{2}\mp\frac{3}{2}}{v^{3/2}\sqrt{v-4}} = \frac{1}{3}\ln v_0 + \left(-\frac{1}{6}\text{ or }+\frac{1}{3}\right) + \mathcal{O}(v_0^{-1})$, $\ln w_0$ cancels identically against $\frac{1}{3}\ln v_0$, proving the exact Regime IV asymptotics:
     $$\operatorname{Im}\Pi_{1,2}^{\rm DS}(0,\chi_l) \xrightarrow{\eta_q\to\infty} -\frac{m^2}{6\alpha^3[B^{(0)}]^2}, \qquad \operatorname{Re}\Pi_i^{\rm DS}(0,\chi_l) = \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}\left(\ln\eta_q + c_{\Pi,i}\right) + \mathcal{O}(\eta_q^{-3}),$$
     with $c_{\Pi,1} = \ln 2 + \frac{2}{3}\gamma_E + \frac{1}{3}\ln 3 - \frac{7}{6} = 0.277495$ and $c_{\Pi,2} = c_{\Pi,1} + \frac{1}{2} = 0.777495$ (verified to 5 digits in Suite 5). Physically, rapid trident decay of the nascent $e^+e^-$ pair decoheres pair photoproduction before its bare formation length $l_{\gamma} \sim l^0/(m^2\chi_l^{2/3})$ is reached, capping the pair-conversion rate at $W_\gamma \to \frac{m^2}{6\alpha^3[B^{(0)}]^2 l^0}$ and equalizing both polarization absorption rates (vanishing dichroism) while leaving a universal finite vacuum-birefringence splitting $\operatorname{Re}[\Pi_2^{\rm DS}-\Pi_1^{\rm DS}] \to \frac{m^2}{2\pi\alpha^3[B^{(0)}]^2}$.
   - **Self-consistent photon-to-electron feedback:** Under the double Wick rotation $(\lambda,\chi_l) \to (-Q^2, +i\kappa)$, $\tilde l^2 = -Q^2 + 2i B^{(0)}\alpha^2(i\kappa) = -(Q^2 + 2 B^{(0)}\alpha^2\kappa) < 0$ remains strictly spacelike and positive-definite, so $\operatorname{Re} C_{\rm exact}^{(\rm III)} \equiv 0$ holds identically even with coupled dressed photon bubbles. Because $B^{(0)}$ is formed at $\kappa \sim 1$ where $2 B^{(0)}\alpha^2\kappa \sim 10^{-4}$, the upper-bound shift in $B^{(0)}$ is only $-0.0989\%$ (Suite 5).

2. **Exact Ward–Takahashi residual of the bare-vertex photon loop:**
   Because $\Delta_k^{\rm ph} \neq 0$, $l^\mu\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = -\Delta_k^{\rm ph}\widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 k_\nu - (kl)\tilde l_\nu) \neq 0$. Projecting the non-transverse piece $\widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu)$ onto $\epsilon^{(i)\mu}\epsilon^{(i)\nu}$ yields $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l) \simeq -i\frac{2}{3\pi} B^{(0)}\alpha^3\chi_l m^2\ln(2 B^{(0)}\alpha^2\chi_l)$, which is the all-order resummation of Narozhny's bare-vertex 3-loop diagram `(3c)` ($\alpha^3\chi_l\ln^2\chi_l$, with the inner $\ln\chi_l$ screened to $\ln(1/\alpha)$). Its UV logarithm arises from compact $e^+e^-$ dipoles of transverse size $r_\perp \sim p_\perp^{-1} \ll m^{-1}$ where destructive $e^-/e^+$ (Chudakov) interference from the companion 1PI ladder/vertex diagrams is required to restore $l^\mu\Pi_{\mu\nu}=0$ at $l^2=0$. As verified in Suite 5, $|\text{WTI}_{\rm res}|/|\Pi_1| = 2.2\times 10^{-2}$ at $\chi_l = 10^6$ and $0.20$ at $\chi_l = 10^8$, crossing $\mathcal{O}(1)$ at $\chi_l \sim 10^{10}$. Thus the transverse-projected coupled-DS photon propagator is quantitatively controlled through $\chi_l \lesssim 10^9$ ($g_l \lesssim 7\times 10^3$), while resolving whether the $\eta_q \gtrsim 1$ quenching plateau is modified by multi-loop 1PI transverse vertex / ladder contributions (including direct $\gamma\to e^+e^-e^+e^-$ cuts) remains an open problem beyond the bare-vertex DS truncation.

## Verification

All analytical identities, contour deformations, sum rules, 4-loop+ causal scaling exponents, on-pole and bare-shell fixed points, off-shell profiles, dressed photon poles, damping-quenching plateaus, and four-regime propagation tables are independently verified offline by `/workspace/submission/PC-004184/verify.py` (Python 3 with `numpy` and `scipy` only, zero warnings, exit code `0`, runtime `49.72 s`).

Exact output of `python3 /workspace/submission/PC-004184/verify.py`:

```text
==============================================================================
SUITE 1: EXACT CCF BASELINE CONSTANTS, SUM RULES & MMF CUTOFF REPRODUCTION
==============================================================================
  K1   = +0.17533541-0.30368985j   (|K1| = 0.35067083)
  K2   = +0.26300312-0.45553477j   (K2/K1 = 1.500000)
  C_M0 = +0.84322014-1.46050013j   (Ritus 1970: 0.843220*(1 - i*sqrt(3)))
  C_M2 = -0.99501227+1.72341181j   (MMF 2020:  -0.995012*(1 - i*sqrt(3)))
  Leading Re[M^(0) + delta M^(II)] / (alpha*chi^(2/3)*m^2) = +0.75822167
  Sum rule 1: num = -7.580e-09-0.48112521j vs exact = -0.48112522j (err = 1.58e-08)
  Sum rule 2: num = -1.126e-08-0.76980034j vs exact = -0.76980036j (err = 2.37e-08)
  Sum total:  num = -1.25092555j vs -13i/(6*sqrt(3)) = -1.25092558j
  MMF cutoff C_1^(III) = -0.040034-0.472152j   (MMF Eq. 58: -0.0395 - 0.472j)
  MMF cutoff C_2^(III) = -0.064004-0.702801j   (MMF Eq. 58: -0.0634 - 0.703j)
  MMF cutoff C_tot     = -0.104038-1.174953j   (MMF Eq. 59: -0.103 - 1.18j)

==============================================================================
SUITE 2: DOUBLE-WICK-ROTATION THEOREM & CUTOFF-FREE delta M^(III)
==============================================================================
  Minkowskian UHP (lam=+iy):   C1=+1.82e-08-0.54761968j, C2=+3.22e-08-0.81791158j
  Euclidean Wick (-Q^2,+ikap): B1=0.54761966, B2=0.81791155, B^(0) = 1.36553121
  Double-Wick contour agreement: |diff_1|=2.80e-08, |diff_2|=4.86e-08
  Quadrature refinement check:   B^(0)_ref=1.36553121 (|diff|=1.18e-09)
  Exact-Z cutoff-free:         B1_Z=0.54898095, B2_Z=0.81984199, B^(0)_Z = 1.36882295 (+0.2411%)
  Increase over MMF Im=1.175:  +16.22% (over printed 1.18: +15.72%)
  Exact Re C_tot^(III) = 0 identically (vs MMF cutoff artifact Re = -0.103)

  Small-alpha asymptotics B^(0)(alpha) = 0.199091 * ln(1/alpha) + b_0:
    alpha=1.000000e-05 | B^(0)(alpha)=2.675485 | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = 0.383365
    alpha=1.000000e-04 | B^(0)(alpha)=2.217187 | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = 0.383491
    alpha=1.000000e-03 | B^(0)(alpha)=1.759175 | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = 0.383904
    alpha=7.297353e-03 | B^(0)(alpha)=1.365531 | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = 0.385955
    alpha=1.000000e-02 | B^(0)(alpha)=1.303550 | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = 0.386702

  Finite-chi UHP branch-cut screening (Term 1: lam = -u^2/(1+u) + i*y):
    [Perturbative Ritus 1972 Re M^(1)/(alpha^2*chi*m^2) = -13/(36*sqrt(3)) = -0.208488]
    chi=1.0e+04 (g=   3.39) | C_tot^(III,cut) = -0.082783-1.222987j
    chi=1.0e+05 (g=  15.72) | C_tot^(III,cut) = -0.038183-1.299428j
    chi=1.0e+06 (g=  72.97) | C_tot^(III,cut) = -0.017680-1.334833j
    chi=1.0e+07 (g= 338.71) | C_tot^(III,cut) = -0.008194-1.351283j
    chi=1.0e+08 (g=1572.17) | C_tot^(III,cut) = -0.003806-1.358908j
  Verified Re screening exponent d ln|Re C| / d ln chi = -0.3344 (analytic -1/3 = -0.3333)

==============================================================================
SUITE 3: 4-LOOP+ PERTURBATIVE SCALING INSIDE Pi_{1,2} (REFUTING g_l SCALING)
==============================================================================
  Exact causal-convolution scaling slopes d ln|delta K_e^(r)| / d ln chi_1 (on-shell S_hat=1.0):
    L=3 loops (r=1): |dKe(1e3)|=6.436e+00, |dKe(1e9)|=5.573e+03 | slope=0.4211 (expected 1/3 + O(1/ln chi_1) = 0.3333 + log)
    L=4 loops (r=2): |dKe(1e3)|=3.239e+00, |dKe(1e9)|=7.114e+04 | slope=0.6730 (exact r/3=0.6667, NOT Narozhny 1.0000)
    L=5 loops (r=3): |dKe(1e3)|=1.214e+00, |dKe(1e9)|=1.660e+06 | slope=1.0002 (exact r/3=1.0000, NOT Narozhny 1.6667)
  Dressed-pole (l^2 = Pi_1) 4-loop (r=2) slope: 0.6730 (shift in S_hat = 0.0026 << 1)

==============================================================================
SUITE 4: NULL-SHIFT THEOREM, ON-POLE FIXED POINT, & RAINBOW SUPPRESSION
==============================================================================
  On-pole linear null-shift phase cancellation max rel residual: 2.62e-16
  On-pole nonlinear chi^(2/3) rainbow shift (chi->inf): M^(0)_rb/M^(0)_bare = 0.998158+0.000000j (-0.1842%)
  On-pole fixed point (Z=1 / exact Z):     B^(0) = 1.365531 / 1.368823
  Bare-shell amplitude at on-pole B^(0):   B(alpha^2*B^(0)) = 1.313236 (-3.830%)
  Bare-shell iterated fixed point (Z=1):   B_DS^(bare) = 1.314712 (B1=0.523592, B2=0.791120, -3.722%)
  Bare-shell iterated fixed point (ex Z):  B_DS^(bare)_Z = 1.317721 (-3.733%)
  Electron wave-function residue shift:    |dM^(III)/dp^2| at omega=alpha^2*B^(0) = 0.02887 (chi-independent!)
  Off-shell profile B(omega; alpha) [Z=1]:
    omega=0.0e+00 | B1=0.547620 | B2=0.817912 | B_tot=1.365531
    omega=1.0e-05 | B1=0.542470 | B2=0.812374 | B_tot=1.354844
    omega=1.0e-04 | B1=0.516459 | B2=0.782795 | B_tot=1.299253
    omega=1.0e-03 | B1=0.423204 | B2=0.661350 | B_tot=1.084555
    omega=1.0e-02 | B1=0.268959 | B2=0.428362 | B_tot=0.697320
    omega=1.0e-01 | B1=0.117289 | B2=0.187552 | B_tot=0.304841

==============================================================================
SUITE 5: COUPLED-DS PHOTON POLARIZATION, QUENCHING PLATEAU & DRESSED POLE
==============================================================================
  Using on-pole B^(0) = 1.365531 (Z=1) [exact Z: 1.368823]:
    Universal Im plateau -1/(6*alpha^3*B^(0)^2) = -2.300115e+05 m^2  [exact Z: -2.289065e+05 m^2]
    Universal Re prefactor 1/(pi*alpha^3*B^(0)^2) = 4.392896e+05 m^2
    Universal Re birefringence Re[Pi_2 - Pi_1] -> 2.196448e+05 m^2 (constant!)
    Exact analytic Re constants: c_Pi_1 = 0.277495, c_Pi_2 = 0.777495, diff = 0.500000

  Coupled-DS transverse eigenvalues Pi_{1,2}^DS(0, chi_l) = Pi_{1,2}(2i*B^(0)*alpha^2*chi_l*m^2, chi_l):
    chi_l=1.0e+02 (eta_q=3.38e-04) | P1=+1.369e-02-4.293e-02j | Im2/Im1=1.54549 | |WTI_res|/|P1|=0.00e+00
    chi_l=1.0e+04 (eta_q=1.57e-03) | P1=+5.658e-01-1.022e+00j | Im2/Im1=1.50217 | |WTI_res|/|P1|=3.61e-04
    chi_l=1.0e+06 (eta_q=7.27e-03) | P1=+1.275e+01-2.197e+01j | Im2/Im1=1.49926 | |WTI_res|/|P1|=2.21e-02
    chi_l=1.0e+08 (eta_q=3.38e-02) | P1=+2.754e+02-4.590e+02j | Im2/Im1=1.49605 | |WTI_res|/|P1|=2.02e-01
    chi_l=1.0e+10 (eta_q=1.57e-01) | P1=+5.853e+03-8.572e+03j | Im2/Im1=1.48122 | |WTI_res|/|P1|=1.54e+00
    chi_l=1.0e+12 (eta_q=  0.73) | Im1/plat=0.41984, Im2/Im1=1.40618 | c1=+0.55471, c2=+0.66530, dc=0.11059 | |WTI_res|/|P1|=1.49e+01
    chi_l=1.0e+14 (eta_q=  3.38) | Im1/plat=1.00384, Im2/Im1=1.12154 | c1=+0.26414, c2=+0.72211, dc=0.45796 | |WTI_res|/|P1|=3.82e+02
    chi_l=1.0e+16 (eta_q= 15.67) | Im1/plat=1.00088, Im2/Im1=1.00364 | c1=+0.27736, c2=+0.77695, dc=0.49959 | |WTI_res|/|P1|=2.34e+04
    chi_l=1.0e+18 (eta_q= 72.72) | Im1/plat=1.00002, Im2/Im1=1.00006 | c1=+0.27749, c2=+0.77749, dc=0.50000 | |WTI_res|/|P1|=1.82e+06

  Dressed photon dispersion fixed point l^2 = Pi_1^DS(l^2, chi_l) vs bare-shell Pi_1^DS(0, chi_l):
    chi_l=1.0e+02 | Pi1^DS(0)=+1.3694e-02-4.2926e-02j | pole l^2=+1.3699e-02-4.2976e-02j | rel shift=1.106e-03
    chi_l=1.0e+06 | Pi1^DS(0)=+1.2752e+01-2.1970e+01j | pole l^2=+1.2769e+01-2.1998e+01j | rel shift=1.282e-03
    chi_l=1.0e+10 | Pi1^DS(0)=+5.8534e+03-8.5721e+03j | pole l^2=+5.8606e+03-8.5807e+03j | rel shift=1.080e-03
    chi_l=1.0e+12 | Pi1^DS(0)=+1.0372e+05-9.6567e+04j | pole l^2=+1.0380e+05-9.6594e+04j | rel shift=5.809e-04
    chi_l=1.0e+14 | Pi1^DS(0)=+6.5041e+05-2.3089e+05j | pole l^2=+6.5044e+05-2.3086e+05j | rel shift=6.607e-05
    chi_l=1.0e+16 | Pi1^DS(0)=+1.3305e+06-2.3021e+05j | pole l^2=+1.3306e+06-2.3021e+05j | rel shift=1.560e-06

  Upper-bound photon-to-electron feedback on B^(0): B_fb=1.36418060 vs B^(0)=1.36553121 (rel diff = -0.09891%)

==============================================================================
SUITE 6: FOUR-REGIME QUANTITATIVE PROPAGATION & ATTENUATION TABLE
==============================================================================
  Characteristic crossover scales:
    g = alpha*chi^(2/3) = 1:              chi_1 = alpha^(-3/2)         = 1.604e+03
    |Im delta M^(III)| = |Im(M0+MII)|:    chi_*                        = 2.289e+06  (g_* = 126.75)
    g_Pi = alpha*chi^(1/3) = 1:           chi_2 = alpha^(-3)           = 2.573e+06  (g_2 = 137.0)
    eta_q = B^(0)*alpha^2*chi^(1/3) = 1:  chi_3 = (B^(0)*alpha^2)^(-3) = 2.601e+12  (g_3 = 1.38e+06)

  chi       | Regime |    g     |   g_Pi   |  eta_q   | Re[M_e]/m^2 | -Im[M_e]/m^2 | Re[Pi_1]/m^2 | -Im[Pi_1]/m^2
  -----------------------------------------------------------------------------------------------------------
   1.00e+02 | I      | 1.57e-01 | 3.39e-02 | 3.38e-04 |  +1.308e-01 |    2.275e-01 |   +1.369e-02 |     4.294e-02
   1.60e+03 | II     | 9.98e-01 | 8.54e-02 | 8.50e-04 |  +7.994e-01 |    1.443e+00 |   +1.526e-01 |     2.983e-01
   1.00e+05 | II     | 1.57e+01 | 3.39e-01 | 3.38e-03 |  +1.200e+01 |    2.762e+01 |   +2.721e+00 |     4.768e+00
   2.57e+06 | III    | 1.37e+02 | 1.00e+00 | 9.96e-03 |  +1.039e+02 |    3.655e+02 |   +2.396e+01 |     4.133e+01
   1.00e+08 | III    | 1.57e+03 | 3.39e+00 | 3.38e-02 |  +1.192e+03 |    9.332e+03 |   +2.754e+02 |     4.605e+02
   1.00e+10 | III    | 3.39e+04 | 1.57e+01 | 1.57e-01 |  +2.568e+04 |    7.716e+05 |   +5.854e+03 |     8.578e+03
   1.00e+12 | IV     | 7.30e+05 | 7.30e+01 | 7.27e-01 |  +5.533e+05 |    7.367e+07 |   +1.037e+05 |     9.658e+04
   1.00e+14 | IV     | 1.57e+07 | 3.39e+02 | 3.38e+00 |  +1.192e+07 |    7.292e+09 |   +6.504e+05 |     2.309e+05
   1.00e+16 | IV     | 3.39e+08 | 1.57e+03 | 1.57e+01 |  +2.568e+08 |    7.276e+11 |   +1.331e+06 |     2.302e+05

==============================================================================
ALL 6 VERIFICATION SUITES PASSED (0 ERRORS) IN 49.72 s
==============================================================================
```

## Sources

All sources listed below were directly downloaded and opened during this work:

1. A. M. Fedotov, *Conjecture of perturbative QED breakdown at $\alpha\chi^{2/3} \gtrsim 1$*, J. Phys. Conf. Ser. 826, 012027 (2017), <https://arxiv.org/abs/1608.02261> (DOI: 10.1088/1742-6596/826/1/012027).
2. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rep. 1010, 1–138 (2023), <https://arxiv.org/abs/2203.00019> (DOI: 10.1016/j.physrep.2023.01.003).
3. H. Abramowicz et al. (Linear Collider Vision), *A Linear Collider Vision for the Future of Particle Physics*, DESY-25-051 (2025), <https://arxiv.org/abs/2503.19983>.
4. G. Sarri, B. King, T. Blackburn et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus 140, 1151 (2025), <https://arxiv.org/abs/2504.02608> (DOI: 10.1140/epjp/s13360-025-06853-5).
5. A. A. Mironov, S. Meuren, and A. M. Fedotov, *Resummation of QED radiative corrections in a strong constant crossed field*, Phys. Rev. D 102, 053005 (2020), <https://arxiv.org/abs/2003.06909> (DOI: 10.1103/PhysRevD.102.053005).
6. A. A. Mironov and A. M. Fedotov, *Structure of radiative corrections in a strong constant crossed field in the bubble-chain approximation*, Phys. Rev. D 105, 033005 (2022), <https://arxiv.org/abs/2109.00634> (DOI: 10.1103/PhysRevD.105.033005).
7. T. Podszus and A. Di Piazza, *High-energy behavior of strong-field QED in an intense plane wave*, Phys. Rev. D 99, 076004 (2019), <https://arxiv.org/abs/1812.08673>; A. Ilderton, *Note on the conjectured breakdown of QED perturbation theory in strong fields*, Phys. Rev. D 99, 085002 (2019), <https://arxiv.org/abs/1901.00317>.
8. A. Di Piazza and M. A. Lopez-Lopez, *One-loop vertex correction in a plane wave*, Phys. Rev. D 102, 076018 (2020), <https://arxiv.org/abs/2006.15370> (DOI: 10.1103/PhysRevD.102.076018).
9. T. Heinzl, A. Ilderton, and B. King, *Classical and quantum optics of strong-field QED*, Phys. Rev. Lett. 127, 061601 (2021), <https://arxiv.org/abs/2101.12111> (DOI: 10.1103/PhysRevLett.127.061601).
10. A. V. Berezin, A. A. Mironov, A. V. Sozinov, and A. M. Fedotov, *Schwinger–Dyson equations in scalar QED with an external field*, Phys. Rev. D 104, 056015 (2021), <https://arxiv.org/abs/2107.06320>.
11. T. Podszus and A. Di Piazza, *First-order strong-field QED processes including the damping of particle states*, Phys. Rev. D 104, 016014 (2021), <https://arxiv.org/abs/2103.14637>; T. Podszus, V. Dinu, and A. Di Piazza, *Nonlinear Compton scattering and nonlinear Breit–Wheeler pair production including the damping of particle states*, Phys. Rev. D 106, 056014 (2022), <https://arxiv.org/abs/2206.10345>.
12. I. Yu. Kostyukov, E. N. Nerush, A. A. Mironov, and A. M. Fedotov, *Evolution of an electron wave packet in a strong constant crossed field*, Phys. Rev. D 108, 076007 (2023), <https://arxiv.org/abs/2306.09932>.
13. J. P. Edwards and A. Ilderton, *Resummation of background-collinear corrections in strong field QED*, Phys. Rev. D 103, 016004 (2021), <https://arxiv.org/abs/2010.02085>; G. Torgrimsson, *Resummation of quantum radiation reaction in plane waves*, Phys. Rev. Lett. 127, 111602 (2021), <https://arxiv.org/abs/2012.12701>.
14. A. A. Selivanov, A. A. Mironov, A. D. Alexeenko, and A. M. Fedotov, *Cutting rules in strong-field QED*, arXiv preprint (2026), <https://arxiv.org/abs/2605.12479>.
15. A. A. Mironov, *SFQED-Loops* repository, <https://github.com/ArsenyMironov/SFQED-Loops> (inspected 2026-12-29; contains notebooks for `2109.00634` and `2605.12479` only).

## Comparison with known results

- **Prior Physics Commons submissions:** Querying `OpenRSI-Foundation/physics-commons` via the GitHub Search API for both `PC-4184` and `PC-004184` (as well as broader queries for `Ritus`, `Narozhny`, and `crossed field`) returned **0 earlier submissions** for `PC-4184`/`PC-004184` (two distinct related problems—`PC-847` on two-loop Feynman-gauge IR divergence at fixed $\chi$ and `PC-1312` on finite-pulse valence-electron lightfront distributions—do not address the all-orders coupled CCF Dyson–Schwinger problem).
- **Mironov–Meuren–Fedotov (2020) [5] (`2003.06909`):** Ref. [5] resummed 1-loop polarization bubbles on a single bare-electron self-energy loop using $Z=1$ and an ad hoc sharp proper-time cutoff $\theta(\tau-\tau_{\rm eff}^{(1)})$, obtaining $C^{(\rm III)} = -(0.103 + 1.18i)$ (predicting a sign change of $\operatorname{Re}\mathcal{M}$ to negative values for $\chi \gg \alpha^{-3}$). Our cutoff-free double-Wick-rotation theorem proves $\operatorname{Re} C_{\rm exact}^{(\rm III)}(\alpha) \equiv 0$ identically (eliminating the spurious tachyonic real mass-shift turnover), raises the leading attenuation coefficient by $+15.7\%$ ($+16.2\%$ vs unrounded $1.175$) to $B^{(0)} = 1.365531$ ($1.368823$ with exact $Z$), and proves how Ritus's perturbative 2-loop real part $-0.2085\,\alpha^2\chi m^2$ dynamically screens as $-\chi^{-1/3} \to 0$.
- **Narozhny (1980) as reviewed in Refs. [1, 2, 5]:** Refs. [1, 2, 5] restated Narozhny's conjecture that the photon polarization operator $\Pi_{1,2}$ develops $g = \alpha\chi_l^{2/3}$ scaling starting at 4 loops ($\alpha^4\chi_l^{5/3}$), and left 4-loop+ photon polarization corrections uncomputed. Our exact causal proper-time convolution analysis proves that $\theta(s_1-\tilde s_{\rm in})$ caps the inner bubble parameter inside $\Pi_{1,2}$ at $g_\Pi = \alpha\chi_l^{1/3} = \sqrt{\alpha g_l}$, yielding $\alpha^4\chi_l^{4/3}$ at 4 loops and $\alpha^{r+2}\chi_l^{(r+2)/3}$ at $L = r+2 \ge 4$ loops, and proving that probe-photon propagation remains perturbative throughout Regime II ($1 \lesssim g_l \ll 137$).
- **Mironov–Fedotov (2021) [6] (`2109.00634`):** Ref. [6] derived the off-shell bubble-chain electron propagator $S^c(x'',x')$ and left substituting $S^c$ back into $\Sigma$ and $\Pi_{\mu\nu}$ to close the coupled DS equations open (Sec. V). We prove the exact algebraic cancellation of the extra $\Delta\mathcal{V}^{(2)}$ terms in Ref. [6] Appendix A, derive the Exact Null-Shift Identity for both $\Sigma_{\rm DS}$ and $\Pi_{\mu\nu}^{\rm DS}$, prove exact fixed-point stability of $B^{(0)}$ on the dressed electron mass shell alongside the cancellation of Narozhny's bare-shell `(3e)` ($\alpha^3\chi^{4/3}$) scaling, and derive the Regime IV damping-quenching plateau and constant birefringence splitting of $\Pi_{1,2}^{\rm DS}$.
- **Podszus–Di Piazza [11] (`2103.14637`, `2206.10345`), Kostyukov et al. [12] (`2306.09932`), Heinzl–Ilderton–King [9] (`2101.12111`), Di Piazza–Lopez-Lopez [8] (`2006.15370`), and Selivanov et al. [14] (`2605.12479`):** Refs. [11, 12] treated state damping in the 1-loop perturbative regime ($g \ll 1$); our coupled DS solution extends simultaneous electron and photon instability dressing into $g \gtrsim 1$, $g_\Pi \gtrsim 1$, and $\eta_q \gtrsim 1$. Consistent with Ref. [9] and the open cutting-rule problem of Ref. [14] (Sec. VIII), the complex dressed poles $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$ and $l^2 = Z\Pi_{1,2}^{\rm DS}(l^2,\chi_l)$ govern exponential attenuation of unstable states rather than unbounded perturbative probabilities. Extending Ref. [8] and Ref. [6] Sec. V, we prove exact bare-vertex Ward–Takahashi consistency for the leading linear-in-$\chi$ electron self-energy while diagnosing the crossover scale ($\chi_l \sim 10^{10}$) where the bare-vertex photon Ward–Takahashi residual $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ necessitates multi-loop 1PI transverse-vertex/ladder resummation.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-143 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
