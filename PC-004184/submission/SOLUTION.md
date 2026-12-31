## Result

Within the coupled bare-vertex Dyson–Schwinger (dressed-propagator rainbow + vacuum-polarization bubble-chain) truncation of QED in a constant crossed electromagnetic field (CCF, $E=B$, $\mathbf{E}\perp\mathbf{B}$, $\hbar=c=1$, $\alpha = e^2/(4\pi) = 1/137.035999084$), we determine the leading high-$\chi$ electron and probe-photon propagation and attenuation across the controlled bare-vertex domain ($\chi \ll \chi_{\rm WTI} = 3.92\times 10^9$, spanning $g = \alpha\chi^{2/3}$ from $g \ll 1$ up to $g \sim 10^4$), correct a qualitative cutoff artifact in the published electron bubble-chain resummation [5], prove without any hand-imposed cutoff that single-leg $r$-bubble self-energy insertions inside the photon polarization operator scale with $g_\Pi = \alpha\chi_l^{1/3}$ rather than $g_l = \alpha\chi_l^{2/3}$, close the coupled bare-vertex Dyson–Schwinger equations via an exact null-shift identity, and establish by direct evaluation of the Ward–Takahashi residual where the bare-vertex photon truncation breaks down ($\chi_{\rm WTI} = 3.9179\times 10^9$, $664\times$ below the bare-vertex quenching scale $\chi_3 = 2.601\times 10^{12}$).

### Core Findings (Verified in `verify.py`)

1. **Cutoff-Free Double-Wick-Rotation Evaluation of $\delta\mathcal{M}^{(\rm III)}$ (Correcting Mironov–Meuren–Fedotov `2003.06909`):**
   Evaluating the $l^2$-weighted bubble-chain electron self-energy integral without the ad hoc sharp proper-time cutoff $\theta(\tau - \tau_{\rm eff}^{(1)})$ used in Ref. [5] (`arXiv:2003.06909`), exact contour deformation to the upper half-plane followed by a double Wick rotation $(\lambda = l^2/m^2 \to -Q^2,\; \chi_l \to +i\kappa)$ maps the leading $g \gg 1$ coefficient to a strictly positive Euclidean integral:
   $$\delta\mathcal{M}_{\rm BC}^{(\rm III)}(\chi)\Big|_{g\gg 1} = -i B^{(0)}(\alpha)\,\alpha^2\chi m^2, \qquad B^{(0)}(\alpha) = \frac{1}{2\pi}\sum_{i=1}^2 \int_0^\infty\frac{d\kappa}{\kappa^2}\int_0^\infty dQ^2\,\frac{[Z^{\rm E}(Q^2,\kappa)]^2\,\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}(Q^2,\kappa)\,\pi_i^{\rm E}(Q^2,\kappa)} > 0.$$
   - **Vanishing of the leading $\mathcal{O}(\alpha^2\chi m^2)$ real part:** $\operatorname{Re} C_{\rm tot, exact}^{(\rm III)}(\alpha) \equiv 0$ identically for all $\alpha > 0$ (both for $Z=1$ and with the full 1-loop field-dependent effective charge $Z^{\rm E} = [1 - \widehat{\Pi}(-Q^2, +i\kappa)]^{-1}$). The finite-$\chi$ real part is dynamically screened from Ritus's perturbative 2-loop value $\operatorname{Re}\mathcal{M}^{(1)}/(\alpha^2\chi m^2) = -\frac{13}{36\sqrt{3}} \approx -0.208488$ ($g \ll 1$) down to zero as $\propto -\chi^{-1/3}$ ($d\ln|\operatorname{Re} C|/d\ln\chi = -0.3344$ over $\chi \in [10^4, 10^8]$). Thus the negative real coefficient $-0.103\,\alpha^2\chi m^2$ of Ref. [5]—and its predicted tachyonic sign reversal of $\operatorname{Re}\mathcal{M}$ at $\chi \gg \alpha^{-3}$—is an artifact of the sharp proper-time cutoff. Within the bubble-chain sector, the leading real electron mass-squared shift remains strictly positive:
     $$\operatorname{Re}\mathcal{M}_{\rm DS}(\chi) \simeq \left(0.843220\,\alpha - 0.995012\,\alpha^{3/2}\right)\chi^{2/3} m^2 = +0.758222\,\alpha\chi^{2/3} m^2 > 0.$$
   - **Cutoff-free attenuation coefficient:** At $\alpha = 1/137.035999084$,
     $$B_1^{(0)} = 0.547620,\quad B_2^{(0)} = 0.817912,\quad B^{(0)} = 1.365531 \quad (Z=1),$$
     $$B_1^{(0)}(Z) = 0.548981,\quad B_2^{(0)}(Z) = 0.819842,\quad B^{(0)}(Z) = 1.368823 \quad (\text{full 1-loop } Z,\; +0.2411\%),$$
     exceeding the sharp-cutoff imaginary coefficient of Ref. [5] ($1.174953$, printed as $1.18$) by $+16.22\%$ ($+15.72\%$). As $\alpha \to 0$, $B^{(0)}(\alpha) = \frac{13}{12\pi\sqrt{3}}\ln(1/\alpha) + b_0 + \mathcal{O}(\alpha)$ with $\frac{13}{12\pi\sqrt{3}} = 0.199091$ and $b_0 \approx 0.3834$.

2. **Zero-Cutoff 4-Loop+ Scaling of Single-Leg $r$-Bubble Insertions Inside $\Pi_{1,2}$ (Restricted Topology Class):**
   For the specific topology class consisting of a single-leg $r$-bubble electron self-energy insertion $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1)$ onto one internal fermion line of the 1-loop photon polarization operator $\Pi_{1,2}(l^2,\chi_l)$ (the direct $(r+2)$-loop generalization of Narozhny's 3-loop diagram `(3c)`), evaluating the unapproximated off-shell self-energy of Ref. [6] (`arXiv:2109.00634`, Eq. (26c)) directly in the upper half-plane $\operatorname{Im}\mu_1 > 0$ via double Wick rotation—with **no hand-imposed proper-time cutoff and no pole approximation**—yields for all $r \ge 2$ ($m^2\chi_1^{1/3} \ll |\mu_1| \ll m^2\chi_1$):
   $$\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1) \simeq i\,\frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)}\,\frac{\alpha^{r+1}\chi_1^r m^{2r}}{(-i\mu_1)^{r-1}}, \qquad \mathcal{I}_r \equiv \sum_{j=1}^2 \int_0^\infty \frac{d\kappa}{\kappa^{r+1}}\,[\pi_j^{\rm E}(0,\kappa)]^r,$$
   with strictly convergent Euclidean constants $\mathcal{I}_2 = 0.07567199$, $\mathcal{I}_3 = 0.00581180$, $\mathcal{I}_4 = 0.00049735$. Direct contour integration over the virtuality $\mu_1 = p_1^2 - m^2$ at the outer pair-formation proper time $s_1 = \hat S/(m^2\chi_1^{2/3})$ yields
   $$\delta K_e^{(r)}(s_1, \chi_1) \xrightarrow{\chi_1 \gg 1} \frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)\,r!}\,\alpha^{r+1}\chi_1^{r/3}\,\hat S^r \qquad (r \ge 2),$$
   which is verified directly by cutoff-free numerical $\mu_1$-contour integration in Suite 3 (ratios to analytic asymptote $0.9674$ for $r=2$ and $0.9828$ for $r=3$ at $\chi_1 = 10^{11}$; slopes $0.6788 \to 2/3$ and $1.0082 \to 1$ over $[10^9, 10^{11}]$, preserved at the dressed photon pole $l^2 = \Pi_1$ where the shift in $\hat S$ is $0.0026 \ll 1$). Integrating over the outer pair loop gives, for all $L = r+2 \ge 4$ loops within this single-leg $r$-bubble insertion subclass,
   $$\delta\Pi_{1,2}^{(r+2,\text{1-leg})}(0,\chi_l) \sim \alpha^{r+2} m^2 \chi_l^{(r+2)/3} = \Pi_{1,2}^{(1)}(0,\chi_l)\cdot \alpha\, g_\Pi^r, \qquad g_\Pi \equiv \alpha\chi_l^{1/3} = \sqrt{\alpha g_l} \ll g_l,$$
   i.e., **$\alpha^4\chi_l^{4/3}$ at 4 loops** and **$\alpha^5\chi_l^{5/3}$ at 5 loops**, showing that single-leg $r$-bubble insertions remain perturbative in $g_\Pi \ll 1$ throughout Regime II ($1 \lesssim g_l \ll 137$).
   - **Explicit scope restriction:** This calculation covers **only** single-leg $r$-bubble self-energy insertions on an internal fermion line of $\Pi_{1,2}$. Other 4-loop+ topologies—including $r$-bubble ladder exchanges across the $e^+e^-$ loop, crossed-photon (non-planar) exchanges, genuine 1PI vertex-correction topologies (whose 1-loop building block scales as $\alpha\chi^{2/3}$ [8]), 2-loop internal polarization bubbles, and field-induced 3-photon triangle/splitting subdiagrams [10]—are **not** estimated here. Accordingly, we do **not** claim to refute Narozhny's conjectured $g_l = \alpha\chi_l^{2/3}$ scaling for the full 4-loop+ photon polarization operator; determining the scaling of the remaining 4-loop+ topologies remains open.

3. **Exact Null-Shift Identity, On-Pole Electron Fixed Point, and Rainbow Suppression (Bare-Vertex Sector):**
   For the dominant $V^{(2)}$ CCF self-energy structure $\Sigma(q,F) = \frac{\mathcal{M}(\chi_q)}{2(kq)}(\gamma k)$ of Ref. [6] (`arXiv:2109.00634`), the extra numerator terms $\Delta\mathcal{V}^{(2)}$ in its proper-time representation cancel algebraically against $p^2$ integration-by-parts boundary terms, yielding a closed null-shift representation of $S^c(x'',x')$. For the leading linear-in-$\chi$ attenuation $\mathcal{M}_{\rm lin}(\chi) = -i B\alpha^2\chi m^2$ (constant light-cone decay rate $\Gamma_+ = B\alpha^2 |e|F/(2m)$ independent of $kp > 0$):
   - **Automatic electron Ward–Takahashi consistency for $\mathcal{M}_{\rm lin}$:** For $e(p)\to e(q)+\gamma(l)$ ($kp>0, kq>0$), $\Sigma_{\rm lin}(p)-\Sigma_{\rm lin}(q) \equiv 0$, so the bare vertex $\gamma^\mu$ satisfies $l_\mu\gamma^\mu = D(p)-D(q)$ identically for the linear-in-$\chi$ part.
   - **Exact null-shift identity and on-pole fixed point:** $\Sigma_{\rm DS}[S_{\rm lin}, D^c](p^2,\chi) = \Sigma_{\rm BC}[S_0^c, D^c](p^2 - \mathcal{M}_{\rm lin}(\chi), \chi)$. At the **physical dressed electron pole** $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$, the linear self-energy cancels identically between the external mass shell and internal propagator (verified to $2.62\times 10^{-16}$), so the leading on-pole attenuation coefficient is **unshifted** by internal rainbow dressing ($B_{\rm DS}^{\rm (pole)} = B^{(0)} = 1.365531$ for $Z=1$, $1.368823$ for full 1-loop $Z$), and the residual nonlinear $\chi^{2/3}$ rainbow dressing shifts $\mathcal{M}^{(0)}(\chi)$ by only a $\chi$-independent $-0.1842\%$.
   - **Full MF21 Eq. (26c) off-shell profile and bare-shell comparison:** Retaining the $\mu$-linear $\mathcal{J}_{1,2}$ term of Ref. [6] Eq. (26c) introduces the factor $(1 - \omega\kappa/Q^2)$ in the off-shell Euclidean kernel $\mathcal{B}(\omega;\alpha)$ (vanishing identically on-pole at $\omega = 0$). It yields a $\chi$-independent width-scale residue slope $|\partial\delta\mathcal{M}^{(\rm III)}/\partial p^2| = 0.05402 = \mathcal{O}(\alpha\ln^2(1/\alpha))$ at $\omega = \alpha^2 B^{(0)}$, while evaluating $\Sigma_{\rm DS}$ on the **bare** external shell $p^2=m^2$ yields the shifted bare-shell iterated fixed point $B_{\rm DS}^{\rm (bare)} = 1.246082$ ($-8.747\%$ for $Z=1$; $1.248826$, $-8.766\%$ for full $Z$) and reproduces Narozhny's bare-shell 3-loop diagram `(3e)` ($\alpha^3\chi^{4/3}$), which cancels on the dressed mass shell.

4. **Coupled Bare-Vertex Photon Polarization, Ward–Takahashi Breakdown Scale, and Uncontrolled Truncation Extrapolation:**
   For $g_\Pi = \alpha\chi_l^{1/3} \gg 1$ ($\chi_l \gg \alpha^{-3} = 2.573\times 10^6$), within the bare-vertex dressed-propagator truncation, the electron ($kp_1>0$) and positron ($kp_2<0$) linear-in-$\chi$ decay rates **add** by charge conjugation, giving the bare-vertex null-shift identity
   $$\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = \Pi_{\mu\nu}^{(1)}(\tilde l) = \widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu) + \sum_{i=1}^2 \Pi_i(\tilde l^2,\chi_l)\,\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l), \qquad \tilde l^2 = l^2 + 2i B^{(0)}\alpha^2\chi_l m^2.$$
   - **Direct Ward–Takahashi breakdown diagnostic (controlling domain of the bare-vertex photon loop):** Because $\tilde l \neq l$, $\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l)$ violates $l^\mu\Pi_{\mu\nu} = 0$, with exact non-transverse projection $\text{WTI}_{\rm res}(\chi_l) = -\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ (the bubble-resummed generalization of Narozhny's bare-vertex 3-loop diagram `(3c)`). Evaluating $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ directly via the complex Ritus function $f_1(\zeta)$ (Suite 5) yields:
     - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 0.10$ at $\chi_{0.1} = 1.4346\times 10^7$ ($g = 4.308\times 10^2$, $\eta_q = 0.0177$),
     - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 1.00$ at **$\chi_{\rm WTI} = 3.9179\times 10^9$** ($g = 1.814\times 10^4$, $\eta_q = 0.1146$; full $Z$: $3.8931\times 10^9$; for mode 2, $|\text{WTI}_{\rm res}|/|\Pi_2^{\rm DS}| = 1$ at $\chi_{\rm WTI,\Pi_2} = 9.9518\times 10^9$).
     Within the controlled domain $\chi_l \ll \chi_{\rm WTI}$ (Regimes I, II, and IIIa), $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| \ll 1$ ($4.25\times 10^{-3}$ at $10^4$, $3.29\times 10^{-2}$ at $10^6$, $0.221$ at $10^8$), $\Pi_{1,2}^{\rm DS}(0,\chi_l)$ tracks $\alpha K_{1,2}\chi_l^{2/3} m^2$ with $\mathcal{O}(\eta_q)$ damping corrections ($\eta_q \equiv B^{(0)}\alpha^2\chi_l^{1/3} < 0.115$), and the self-consistent photon pole $l^2 = \Pi_1^{\rm DS}(l^2,\chi_l)$ shifts from $\Pi_1^{\rm DS}(0,\chi_l)$ by $\le 1.29\times 10^{-3}$. Moreover, the electron attenuation coefficient $B^{(0)}$ is insensitive to the photon WTI breakdown at $\chi_l \ge \chi_{\rm WTI}$ because the Euclidean integral defining $B^{(0)}$ is formed at $\kappa \sim 1 \ll \chi_{\rm WTI}$ (upper-bound photon-to-electron feedback $-0.0989\%$, preserving $\operatorname{Re} C^{(\rm III)} \equiv 0$).
   - **Uncontrolled asymptotic properties of the bare-vertex truncation ONLY ($\chi_l \ge \chi_{\rm WTI}$, NOT physical QED predictions):** Because $\chi_{\rm WTI} = 3.92\times 10^9$ lies **$664\times$ below** the onset scale $\chi_3 = (B^{(0)}\alpha^2)^{-3} = 2.601\times 10^{12}$ ($\eta_q = 1$)—where $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}|$ already reaches $13.8$ at $10^{12}$, $356$ at $10^{14}$, and $2.20\times 10^4$ at $10^{16}$—the bare-vertex transverse-projected photon truncation is **not controlled** in the $\eta_q \gtrsim 1$ regime. We therefore do **not** claim the $\eta_q \gg 1$ damping-quenching plateau or birefringence splitting as physical QED predictions. Solely as **mathematical asymptotic properties of the bare-vertex transverse-projected truncation itself** (for diagnostic reference when comparing against future vertex-corrected resummations), $\Pi_{1,2}(\tilde l^2,\chi_l)$ exhibits at $\eta_q \to \infty$ a saturation plateau $\operatorname{Im}\Pi_{1,2}^{\rm DS}(0,\chi_l) \to -\frac{m^2}{6\alpha^3[B^{(0)}]^2} = -2.300115\times 10^5\,m^2$ ($-2.289065\times 10^5\,m^2$ for full $Z$; vanishing bare-vertex dichroism $\operatorname{Im}\Pi_2^{\rm DS}/\operatorname{Im}\Pi_1^{\rm DS} \to 1$) and logarithmic real growth $\operatorname{Re}\Pi_i^{\rm DS}(0,\chi_l) \simeq \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}(\ln\eta_q + c_{\Pi,i})$ ($c_{\Pi,1} = 0.277495$, $c_{\Pi,2} = 0.777495$) with constant splitting $\operatorname{Re}[\Pi_2^{\rm DS}-\Pi_1^{\rm DS}] \to +2.196448\times 10^5\,m^2$. In physical QED, $\mathcal{O}(1)$–$\mathcal{O}(10^4)$ unresummed 1PI ladder and transverse-vertex corrections (required to cancel the WTI residual via $e^+e^-$ Chudakov dipole interference) are expected to substantially modify both the attenuation and refractive behavior for $\chi_l \gtrsim \chi_{\rm WTI}$.

### Bare-Vertex Coupled-DS Regime Map ($\chi \gg 1$) and Validity Boundary

The table below distinguishes the **controlled bare-vertex domain** ($\chi \ll \chi_{\rm WTI} = 3.92\times 10^9$, where $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| < 1$) from the **uncontrolled bare-vertex truncation extrapolation** ($\chi \ge \chi_{\rm WTI}$, marked with $*$). Across all regimes, 1PI multi-loop vertex corrections remain uncomputed.

| Regime & Validity Status | Range of $\chi$ (and $g = \alpha\chi^{2/3}$) | Controlling parameter(s) | Electron complex mass shift $\mathcal{M}_e(\chi)/m^2$ (on dressed pole, bare-vertex sector) | Probe-photon transverse eigenvalue $\Pi_i^{\rm DS}(0,\chi_l)/m^2$ & WTI diagnostic |
|---|---|---|---|---|
| **I — Perturbative** *(controlled)* | $1 \ll \chi \ll 1.60\times 10^3$ ($g \ll 1$) | $g \ll 1$, $g_\Pi \ll 1$ | $\mathcal{M}^{(0)} + \mathcal{M}^{(1)}_{\rm Ritus}$ ($0.843\alpha\chi^{2/3}(1-i\sqrt{3})$ + 2-loop $\alpha^2\chi\ln\chi$) | $\Pi_i^{(1)} = \alpha K_i\chi_l^{2/3}$ ($K_2 = \frac{3}{2}K_1$); $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert \ll 10^{-3}$ |
| **II — Electron bubble breakdown** *(controlled within bare-vertex / 1-leg insertion class)* | $1.60\times 10^3 \lesssim \chi \ll 2.57\times 10^6$ ($1 \lesssim g \ll 137$) | $g \gtrsim 1$, $g_\Pi = \alpha\chi^{1/3} \ll 1$ | $\operatorname{Re} \simeq +0.758\alpha\chi^{2/3} > 0$; $-\operatorname{Im}$ crosses from $1.313\alpha\chi^{2/3}$ to $1.366\alpha^2\chi$ at $\chi_* = 2.29\times 10^6$ ($g_* = 126.8$) | Single-leg $r$-bubble insertions perturbative in $g_\Pi \ll 1$: $\Pi_i^{(1)}[1 + \mathcal{O}(\alpha g_\Pi\ln^2\chi_l)]$; $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert \lesssim 0.05$ *(other 4-loop+ topologies open)* |
| **IIIa — Coupled bare-vertex DS** *(controlled for photon WTI: $\chi < \chi_{\rm WTI}$)* | $2.57\times 10^6 \lesssim \chi \ll 3.92\times 10^9$ ($137 \lesssim g \ll 1.81\times 10^4$) | $g_\Pi \gtrsim 1$, $\eta_q < 0.115$, $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert < 1$ | $\operatorname{Re} \simeq +0.758\alpha\chi^{2/3} > 0$; $-\operatorname{Im} \simeq 1.366\alpha^2\chi$ (trident-dominated; $B^{(0)}$ formed at $\kappa\sim 1 \ll \chi_{\rm WTI}$) | $\Pi_i(2iB^{(0)}\alpha^2\chi_l m^2, \chi_l) \simeq \alpha K_i\chi_l^{2/3}[1 - \mathcal{O}(\eta_q)]$; $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert$ reaches $0.10$ at $1.43\times 10^7$ and $1.00$ at $\chi_{\rm WTI} = 3.92\times 10^9$ |
| **IIIb$^*$ — Photon WTI breakdown** *(UNCONTROLLED for photon)* | $3.92\times 10^9 \lesssim \chi \lesssim 2.60\times 10^{12}$ ($1.81\times 10^4 \lesssim g \lesssim 1.38\times 10^6$) | $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert \in [1, 14]$, $\eta_q \in [0.115, 1]$ | Bare-vertex electron $B^{(0)} = 1.366$ insensitive to $\chi_l \ge \chi_{\rm WTI}$ photon modes (feedback $\le 0.10\%$), subject to uncomputed electron 1PI vertices | **Uncontrolled bare-vertex truncation:** $\lvert\text{WTI}_{\rm res}\rvert/\lvert\Pi_1^{\rm DS}\rvert \ge 1$; multi-loop 1PI ladder/vertex resummation mandatory |
| **IV$^*$ — Bare-vertex truncation asymptotics ONLY** *(UNCONTROLLED, NOT physical QED)* | $\chi \gtrsim 2.60\times 10^{12}$ ($g \gtrsim 1.38\times 10^6$) | $\eta_q \gtrsim 1$, $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert \gtrsim 14\text{–}10^6$ | Bare-vertex electron formula unchanged ($-i B^{(0)}\alpha^2\chi$), subject to uncomputed 1PI vertex resummation | **Truncation artifact / benchmark ONLY (not physical QED):** $-\operatorname{Im}\Pi_{1,2}^{\rm DS} \to 2.300\times 10^5$, $\operatorname{Re}[\Pi_2^{\rm DS}-\Pi_1^{\rm DS}] \to 2.196\times 10^5$ (invalidated by $\lvert\text{WTI}\rvert/\lvert\Pi_1\rvert \gg 1$) |

## Claim

partial result

## Which open part

Physics Commons problem PC-4184 (`PC-004184`) asks to determine which radiative contributions control electron and photon propagation at $\chi \gg 1$ with $g = \alpha\chi^{2/3} \gtrsim 1$, and to give a controlled resummation or nonperturbative calculation of their leading high-$\chi$ propagation and attenuation accounting simultaneously for electron photon-emission instability and probe-photon pair-conversion instability while recovering the perturbative $g \ll 1$ limit.

Published literature through December 2026 [1–6, 11–16] had only resummed 1-loop polarization bubbles on a single internal photon line inside the bare-propagator electron self-energy (using an ad hoc sharp proper-time cutoff in $\delta\mathcal{M}^{(\rm III)}$ [5]), leaving explicitly open: (i) eliminating the cutoff ambiguity in $\delta\mathcal{M}^{(\rm III)}$ and checking the claimed tachyonic turnover of $\operatorname{Re}\mathcal{M}$; (ii) determining the 4-loop+ scaling of radiative insertions inside the photon polarization operator $\Pi_{1,2}$ (noted as "yet to be accurately calculated" in Ref. [5] Sec. I and Ref. [2] Sec. 6); (iii) dressing the internal electron propagators in both $\Sigma$ and $\Pi_{\mu\nu}$ to close and solve the coupled bare-vertex Dyson–Schwinger (DS) equations (left open in Ref. [6] Sec. V); and (iv) computing and resumming multi-loop 1PI vertex, ladder, crossed-photon, and field-induced 3-photon corrections [2, 6, 8, 10].

This work resolves part (i) without cutoff approximations within the bubble-chain sector, resolves part (ii) specifically for the single-leg $r$-bubble self-energy insertion topology without hand-imposed cutoffs, resolves part (iii) within the coupled bare-vertex (rainbow + bubble-chain) Dyson–Schwinger truncation, and sharply bounds the validity of that truncation for part (iv): it proves automatic bare-vertex Ward–Takahashi consistency for the leading linear-in-$\chi$ electron self-energy while showing by direct evaluation of $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ that the bare-vertex photon loop incurs an $\mathcal{O}(1)$ Ward–Takahashi violation at $\chi_{\rm WTI} = 3.92\times 10^9$—far below the bare-vertex quenching scale $\chi_3 = 2.60\times 10^{12}$. Because all non-single-leg 4-loop+ photon polarization topologies (ladders, crossed photons, 1PI vertex insertions, 2-loop internal bubbles, and 3-photon subdiagrams) as well as all multi-loop 1PI vertex resummations in both the electron and photon sectors (required for physical photon propagation at $\chi_l \gtrsim \chi_{\rm WTI}$ and to test potential vertex enhancements beyond 1 loop [2, 8]) remain uncomputed, this contribution is rigorously classified as a `partial result`.

## Derivation

### 1. Cutoff-Free Double-Wick-Rotation Evaluation of $\delta\mathcal{M}^{(\rm III)}$

In a CCF with field tensor $F_{\mu\nu} = k_\mu a_\nu - k_\nu a_\mu$ ($k^2 = 0$, $k\cdot a = 0$, $a^2 = -m^2\xi^2/e^2$, $\chi(p) = |e|\sqrt{-(F_{\mu\nu}p^\nu)^2}/m^3 = \kappa_0|kp|$ with $\kappa_0 = |e|\sqrt{-a^2}/m^3$), the 1-loop renormalized photon polarization tensor has the exact decomposition [5] (Eqs. (49)–(51), Appendix Eqs. (A1)–(A7)):
$$\Pi_{\mu\nu}(l) = \widehat{\Pi}(l^2,\chi_l)(l^2 g_{\mu\nu} - l_\mu l_\nu) + \sum_{i=1}^2 \Pi_i(l^2,\chi_l)\,\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l),$$
with $\epsilon_\mu^{(1)} = eF_{\mu\nu}l^\nu/(m^3\chi_l)$, $\epsilon_\mu^{(2)} = eF^*_{\mu\nu}l^\nu/(m^3\chi_l)$, $(\epsilon^{(i)})^2 = -1$, $\epsilon^{(i)}\cdot l = \epsilon^{(i)}\cdot k = 0$, and eigenvalues $\Pi_i(l^2,\chi_l) = \alpha m^2 \pi_i(\lambda,\chi_l)$ ($\lambda \equiv l^2/m^2$):
$$\pi_{1,2}(\lambda,\chi_l) = \frac{4\chi_l^{2/3}}{3\pi}\int_4^\infty \frac{dv}{v^{13/6}}\frac{v + \frac{1}{2} \mp \frac{3}{2}}{\sqrt{v-4}} f'(\zeta), \qquad \zeta = \left(\frac{v}{\chi_l}\right)^{2/3}\left(1 - \frac{\lambda}{v}\right),$$
$$\widehat{\Pi}(\lambda,\chi_l) = -\frac{4\alpha}{\pi}\int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\left[f_1(\zeta) - \ln\!\left(1 - \frac{\lambda}{v}\right)\right],$$
where $f(\zeta) = i\int_0^\infty ds\,e^{-i(\zeta s + s^3/3)}$, $f'(\zeta) = \int_0^\infty ds\,s\,e^{-i(\zeta s + s^3/3)}$, and $f_1(\zeta) = \int_\zeta^\infty dz\,[f(z) - 1/z] = \int_0^\infty \frac{ds}{s} e^{-i\zeta s}(e^{-is^3/3}-1)$. On the bare mass shell $\lambda = 0$, the exact sum rules
$$\int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_1(0,\chi_l) = -\frac{5i}{6\sqrt{3}}, \qquad \int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_2(0,\chi_l) = -\frac{4i}{3\sqrt{3}}, \qquad \sum_{i=1}^2 \int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_i(0,\chi_l) = -\frac{13i}{6\sqrt{3}}$$
follow directly from integrating $\chi_l$ before $s$ and $v$.

Starting from the unapproximated $l^2$-weighted $\mathrm{Ai}_1$-term of the bubble-chain electron self-energy in Ref. [5] Eq. (17) (before introducing the sharp proper-time cutoff $\theta(\tau - \tau_{\rm eff}^{(1)})$), performing the proper-time integration gives the unapproximated representation for $C_i^{(\rm III)}(\chi) \equiv \delta\mathcal{M}_i^{(\rm III)}(\chi)/(\alpha^2\chi m^2)$:
$$C_i^{(\rm III)}(\chi) = \frac{i}{4\pi^2}\int_0^\infty \frac{du}{\chi(1+u)^2}\frac{u^2+2u+2}{2u^2}\int_{-\infty}^\infty d\lambda\, \frac{[Z(\lambda,\chi_l)]^2\,\pi_i(\lambda,\chi_l)}{\lambda - \alpha Z(\lambda,\chi_l)\,\pi_i(\lambda,\chi_l)}\, K\!\left(z_0 + \tau_0\lambda\right),$$
where $\chi_l = u\chi/(1+u)$, $z_0 = (u/\chi)^{2/3}$, $\tau_0 = z_0(1+u)/u^2$, $Z = (1-\widehat{\Pi})^{-1}$, and by the Frullani identity (for $\operatorname{Im} w \le 0$):
$$K(w) = \int_0^\infty \frac{d\sigma}{\sigma}\left[e^{-i(\sigma^3/3 + w\sigma)} - e^{-\sigma}\right] = -\ln(iw) + f_1(w).$$
Because $f'(\zeta) \sim -\zeta^{-2} \propto \lambda^{-2}$ as $|\lambda|\to\infty$ and $\pi_i(\lambda,\chi_l)$ is analytic in the upper half-plane (UHP, $\operatorname{Im}\lambda > 0$, where $-i\zeta s$ acquires $+i\lambda s/(v^{1/3}\chi_l^{2/3})$ with negative real part), $\int_{-\infty}^\infty d\lambda\,\frac{Z^2\pi_i}{\lambda - \alpha Z\pi_i} = 0$ by UHP closure, so any $\lambda$-independent constant in $K(w)$ drops out identically.

Splitting $K(w) = -\ln(i(z_0+\tau_0\lambda)) + f_1(z_0+\tau_0\lambda)$ cleanly separates the perturbative and nonperturbative limits:
- **Perturbative limit ($g = \alpha\chi^{2/3} \ll 1$):** Expanding to first order in $\alpha$, the $\lambda$-contour wraps around the UHP branch cut of $-\ln(i(z_0+\tau_0\lambda))$ starting at $\lambda_0 = -u^2/(1+u) = -\chi_l^2/\chi^2$ (giving a logarithm $\ln(\chi_l^{2/3}/|\lambda_0|) = \frac{2}{3}\ln\chi + \mathcal{O}(1)$ with $\frac{1}{2\pi}\cdot\frac{2}{3}\cdot\frac{13}{6\sqrt{3}} = \frac{13}{18\pi\sqrt{3}}$), while the combined analyticity in $\chi e^{-i\pi/2}$ (with the $f_1(z_0)$ contribution at $\lambda = 0$) reproduces Ritus's 2-loop asymptotic result (Ref. [5] Eq. (76)):
  $$\mathcal{M}^{(1)}(\chi) \simeq -\frac{13}{18\pi\sqrt{3}}\,\alpha^2\chi m^2\left[\frac{\pi}{2} + i\left(\ln\frac{\chi}{2\sqrt{3}} - \gamma_E - \frac{142}{39}\right)\right],$$
  whose real part is $-\frac{13}{36\sqrt{3}}\alpha^2\chi m^2 \approx -0.208488\,\alpha^2\chi m^2$ and whose leading imaginary logarithm is $-\frac{13}{18\pi\sqrt{3}}\alpha^2\chi m^2\ln\chi$.
- **Nonperturbative limit ($g \gg 1$):** At $\chi_l \sim 1$ ($u \sim \chi^{-1}$) and $\lambda \sim \alpha$, $|z_0 + \tau_0\lambda| \sim g \gg 1$, so $f_1(z_0+\tau_0\lambda) \sim \frac{2}{3} g^{-3}$ vanishes while $-\ln(i(z_0+\tau_0\lambda))$ has its branch cut along $\lambda = -\frac{u^2}{1+u} + iy$ ($y > 0$) in the UHP. Wrapping the contour counterclockwise around this cut (giving $+2\pi\,dy$ from $d\lambda = i\,dy$ times the discontinuity $-2\pi i$ across the branch cut) gives the leading cutoff-free representation:
  $$C_{i,\rm exact}^{(\rm III)}(\alpha) = \frac{i}{2\pi}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\int_0^\infty dy\,\frac{[Z(iy,\chi_l)]^2\,\pi_i(iy,\chi_l)}{iy - \alpha Z(iy,\chi_l)\,\pi_i(iy,\chi_l)}.$$
  Now perform a **double Wick rotation**:
  1. Rotate virtuality counterclockwise from the positive imaginary axis to the negative real (spacelike) axis: $\lambda = iy \to -Q^2$ ($Q^2 > 0$, $dy = i\,dQ^2$); no poles or cuts exist in the second quadrant $\arg\lambda \in (\pi/2, \pi)$ by causality/analyticity of $\Pi_i(\lambda,\chi_l)$.
  2. Rotate $\chi_l$ into the first quadrant: $\chi_l \to +i\kappa$ ($\kappa > 0$, $d\chi_l/\chi_l^2 = -i\,d\kappa/\kappa^2$). Under $(\lambda,\chi_l) = (-Q^2, +i\kappa)$, the Ritus argument becomes $\zeta = e^{-i\pi/3} a(Q^2,\kappa)$ with $a(Q^2,\kappa) = (v/\kappa)^{2/3}(1 + Q^2/v) > 0$. Rotating the proper-time ray $s = t e^{-i\pi/6}$ yields $f'(e^{-i\pi/3} a) = e^{-i\pi/3}\int_0^\infty dt\,t\,e^{-at - t^3/3}$, whose phase cancels identically against $\chi_l^{2/3} = e^{+i\pi/3}\kappa^{2/3}$, making $\pi_i^{\rm E}(Q^2,\kappa) \equiv \pi_i(-Q^2,+i\kappa) > 0$ **strictly real and positive**. Similarly $f_1(e^{-i\pi/3} a) = \int_0^\infty \frac{dt}{t} e^{-at}(e^{-t^3/3}-1) < 0$ is strictly real, so $\widehat{\Pi}^{\rm E}(Q^2,\kappa) \equiv \widehat{\Pi}(-Q^2,+i\kappa) > 0$ and $Z^{\rm E}(Q^2,\kappa) = [1 - \widehat{\Pi}^{\rm E}(Q^2,\kappa)]^{-1} > 1$ are strictly real and positive.

  Combining the Jacobian factors $(i/2\pi)\cdot(-i)\cdot(+i)$ with the sign $(-1)$ from $iy - \alpha Z\pi_i \to -(Q^2 + \alpha Z\pi_i^{\rm E})$ yields $-i/(2\pi)$ (verified by direct contour agreement to $2.80\times 10^{-8}$ and $4.86\times 10^{-8}$ in Suite 2), proving:
  $$C_{i,\rm exact}^{(\rm III)}(\alpha) = -\frac{i}{2\pi}\int_0^\infty \frac{d\kappa}{\kappa^2}\int_0^\infty dQ^2\,\frac{[Z^{\rm E}(Q^2,\kappa)]^2\,\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}(Q^2,\kappa)\,\pi_i^{\rm E}(Q^2,\kappa)} \equiv -i B_i^{(0)}(\alpha) \in -i\,\mathbb{R}_{>0}.$$
  **Corollary:** $\operatorname{Re} C_{i,\rm exact}^{(\rm III)}(\alpha) \equiv 0$ identically for all $\alpha > 0$. As $\alpha \to 0$, the logarithmic region $\alpha\pi_i^{\rm E}(0,\kappa) \ll Q^2 \ll \kappa^{2/3}$ contributes $\frac{1}{2\pi}\ln(1/\alpha)\int_0^\infty \frac{d\kappa}{\kappa^2}\pi_i^{\rm E}(0,\kappa)$; since $\int_0^\infty \frac{d\kappa}{\kappa^2}\pi_{1+2}^{\rm E}(0,\kappa) = i\int_0^\infty\frac{d\chi_l}{\chi_l^2}\pi_{1+2}(0,\chi_l) = \frac{13}{6\sqrt{3}}$, we obtain the analytic small-$\alpha$ leading logarithm
  $$B^{(0)}(\alpha) = \frac{13}{12\pi\sqrt{3}}\ln\frac{1}{\alpha} + b_0 + \mathcal{O}(\alpha), \qquad \frac{13}{12\pi\sqrt{3}} = 0.199091, \quad b_0 \approx 0.3834.$$
  At finite $\chi$ ($g \gg 1$), keeping the unapproximated lower shift $\lambda_0 = -u^2/(1+u)$ produces a screened real part $\operatorname{Re} C_{\rm tot}^{(\rm III)}(\chi) \propto -\chi^{-1/3} \to 0$, giving only a subleading $\mathcal{O}(\alpha^2\chi^{2/3} m^2) = \mathcal{O}(\alpha)\cdot\mathcal{M}^{(0)}$ real shift.

### 2. Zero-Cutoff Off-Shell Scaling of Single-Leg $r$-Bubble Insertions Inside $\Pi_{1,2}(l^2,\chi_l)$

We now analyze the **specific $(r+2)$-loop topology class** obtained by inserting an $r$-bubble electron self-energy $\Sigma^{(r)}(p_1, F)$ onto **one internal fermion leg** of the 1-loop photon polarization operator $\Pi_{\mu\nu}(l)$ (the direct $(r+2)$-loop generalization of Narozhny's 3-loop diagram `(3c)`). All other 4-loop+ topologies—$r$-bubble ladder exchanges across the $e^+e^-$ loop, crossed-photon exchanges, genuine 1PI vertex-correction topologies, 2-loop internal polarization bubbles, and field-induced 3-photon splitting/triangle subdiagrams—are excluded from this derivation and remain open.

In the Ritus $E_p$-representation (Ref. [6] Eqs. (28)–(32) and Appendix A), inserting $\Sigma^{(r)}(p_1, F)$ onto the bare fermion propagator $i/(\mu_1 + i0)$ (where $\mu_1 \equiv p_1^2 - m^2$) modifies its proper-time kernel $I_0^{\rm bare}(s_1) = \int_{-\infty}^\infty \frac{d\mu_1}{2\pi} e^{-i\mu_1 s_1}\frac{i}{\mu_1 + i0} = \theta(s_1)$ by the exact virtuality convolution
$$\delta K_e^{(r)}(s_1, \chi_1) = i\int_{-\infty+i\eta}^{\infty+i\eta} \frac{d\mu_1}{2\pi}\,\frac{e^{-i\mu_1 s_1}}{\mu_1^2}\,\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1) \qquad (\eta > 0),$$
where the outer pair-formation proper time is $s_1 = \hat S/(m^2\chi_1^{2/3})$ with $\hat S = \mathcal{O}(1)$ and $\chi_1 = x\chi_l$. Rather than imposing any hand-inserted proper-time cutoff $\theta(s_1 - \tilde s_{\rm in})$ or pole approximation on $\Pi_j$, we compute $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1)$ directly from the unapproximated off-shell expression of Mironov & Fedotov [6] Eq. (26c) (`arXiv:2109.00634`, with $s = \frac{1+u}{m^2\chi_1^{2/3}u^{1/3}}\sigma$, $t = s/u$, and inner phase variable $\omega_{\rm in} = s/(1+u) = \frac{\sigma}{m^2 u^{1/3}\chi_1^{2/3}}$). Writing $p_1^2/m^2 = 1 + \mu_1/m^2$, the leading $1/\sigma$ bracket in Ref. [6] Eq. (26c) contains both the $\tilde{\mathcal{J}}_{1,2}$ ($\propto \lambda$) term and an explicit off-shell $\mu_1$-linear $\mathcal{J}_{1,2}$ term:
$$\frac{\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1,\chi_1)}{\alpha^{r+1} m^2} = \frac{i}{4\pi^2}\int_0^\infty \frac{du}{(1+u)^2}\int_{-\infty}^\infty d\lambda\,\left[\frac{u^2+2u+2}{2u^2}\lambda - \frac{u^2+u+2}{2u(1+u)}\frac{\mu_1}{m^2}\right]\frac{\pi_1(\lambda,\chi_l)^r + \pi_2(\lambda,\chi_l)^r}{\lambda^{r+1}}\,K\!\left(\tau_0(\lambda - \lambda_*)\right),$$
where $\chi_l = u\chi_1/(1+u)$, $\tau_0 = u^{-4/3}(1+u)\chi_1^{-2/3}$, and the exact UHP branch point of $K(\tau_0(\lambda-\lambda_*)) = -\ln(i\tau_0(\lambda-\lambda_*)) + f_1(\tau_0(\lambda-\lambda_*))$ is
$$\lambda_*(\mu_1, u) = -\frac{u^2}{1+u} + \frac{u}{1+u}\frac{\mu_1}{m^2}.$$
(The remaining terms of Ref. [6] Eq. (26c)—namely the $\frac{2}{1+u}\mathcal{J}_{1,2}$ piece, the $\sigma\mathcal{J}_{1,2}$ piece, and $f_1(\tau_0(\lambda-\lambda_*))$—are parametrically suppressed at $|\mu_1| \sim m^2\chi_1^{2/3}$ by at least $\chi_1^{-1/3}$ for $r=1$ and $\chi_1^{-2/3}$ for all $r\ge 2$.)

Now evaluate $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1,\chi_1)$ for $\operatorname{Im}\mu_1 > 0$ with **zero cutoffs**:
1. Wrapping the $\lambda$-contour counterclockwise around the UHP branch cut $\lambda = \lambda_*(\mu_1,u) + iy$ ($y > 0$) gives an absolutely convergent integral for every $r \ge 1$ and $\operatorname{Im}\mu_1 > 0$:
   $$\frac{\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1,\chi_1)}{\alpha^{r+1} m^2} = \frac{i}{2\pi}\int_0^\infty \frac{du}{(1+u)^2}\int_0^\infty dy\,\left[\frac{u^2+2u+2}{2u^2}\lambda - \frac{u^2+u+2}{2u(1+u)}\frac{\mu_1}{m^2}\right]\frac{\pi_1(\lambda,\chi_l)^r + \pi_2(\lambda,\chi_l)^r}{\lambda^{r+1}}.$$
2. For $\mu_1 = +i\omega\chi_1 m^2$ ($\omega > 0$) with $m^2\chi_1^{1/3} \ll |\mu_1| \ll m^2\chi_1$ (covering the outer pair-formation virtuality $|\mu_1| \sim 1/s_1 \sim m^2\chi_1^{2/3}$, i.e., $\omega \sim \chi_1^{-1/3} \ll 1$), the integral is dominated by $u \sim \chi_1^{-1}$ ($\chi_l \sim 1$), where $\lambda_* \simeq +i\omega\chi_l$ and the numerator reduces to $\frac{1}{u^2}(\lambda - u\mu_1/m^2)$. Applying the same double Wick rotation $(\lambda \to -Q^2,\; \chi_l \to +i\kappa)$ rotates the branch point $\lambda_* = +i\omega\chi_l$ directly onto $-\omega\kappa$ on the negative real axis, yielding the asymptotic cutoff-free Euclidean integral (cross-checked against the direct Minkowski UHP integral at $\mu_1 = +i\chi_1^{2/3} m^2$, $\chi_1 = 10^7$ to relative error $4.95\times 10^{-6}$ in Suite 3):
   $$\mathcal{M}_{V^{(2)}}^{(r)}(+i\omega\chi_1 m^2, \chi_1) \simeq i\,\frac{(-1)^r}{2\pi}\,\alpha^{r+1}\chi_1 m^2 \sum_{j=1}^2 \int_0^\infty \frac{d\kappa}{\kappa^2}\int_{\omega\kappa}^\infty \frac{dQ^2}{(Q^2)^r}\left(1 - \frac{\omega\kappa}{Q^2}\right)[\pi_j^{\rm E}(Q^2,\kappa)]^r.$$
3. For all **$r \ge 2$** ($L = r+2 \ge 4$ loops), the $Q^2$-integral converges at its lower endpoint $Q^2 \sim \omega\kappa \ll \kappa^{2/3}$ (where $\pi_j^{\rm E}(Q^2,\kappa) \simeq \pi_j^{\rm E}(0,\kappa)$), giving $\int_{\omega\kappa}^\infty \frac{dQ^2}{(Q^2)^r}(1 - \frac{\omega\kappa}{Q^2}) = \frac{(\omega\kappa)^{1-r}}{r(r-1)}$. Substituting $\omega = (-i\mu_1)/(\chi_1 m^2)$ yields the closed-form analytic continuation for all $\operatorname{Im}\mu_1 > 0$:
   $$\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1) \simeq i\,\frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)}\,\frac{\alpha^{r+1}\chi_1^r m^{2r}}{(-i\mu_1)^{r-1}}, \qquad \mathcal{I}_r \equiv \sum_{j=1}^2 \int_0^\infty \frac{d\kappa}{\kappa^{r+1}}\,[\pi_j^{\rm E}(0,\kappa)]^r < \infty.$$
   Because $\pi_j^{\rm E}(0,\kappa) \propto \kappa^2$ as $\kappa \to 0$ and $\propto \kappa^{2/3}$ as $\kappa \to \infty$, the integrand behaves as $\kappa^{r-1}$ at $\kappa \to 0$ and $\kappa^{-r/3 - 1}$ at $\kappa \to \infty$, making $\mathcal{I}_r$ strictly convergent for every $r \ge 2$ ($\mathcal{I}_2 = 0.07567199$, $\mathcal{I}_3 = 0.00581180$, $\mathcal{I}_4 = 0.00049735$).
4. Performing the exact Bromwich contour integral over $\mu_1$ ($z = -i\mu_1 s_1$, $\int_{c-i\infty}^{c+i\infty} \frac{dz}{2\pi i} \frac{e^z}{z^{r+1}} = \frac{1}{r!}$) directly derives the causal power-law scaling without imposing any cutoff by hand:
   $$\delta K_e^{(r)}(s_1, \chi_1) \xrightarrow{\chi_1 \gg 1} \frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)\,r!}\,\alpha^{r+1}\chi_1^r (m^2 s_1)^r = \frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)\,r!}\,\alpha^{r+1}\chi_1^{r/3}\,\hat S^r \qquad (r \ge 2).$$
   Notice that the alternating sign $(-1)^r$ reflects the geometric expansion of the positive-denominator Euclidean bubble chain $(Q^2 + \alpha\pi_j^{\rm E})^{-1}$. In Suite 3 of `verify.py`, we evaluate the **unapproximated** $\mu_1$-contour integral directly along $\mu_1 = (\chi_1^{2/3}/\hat S)(\xi + i)$ using the unapproximated Minkowskian UHP $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1)$ (zero cutoffs, zero $\theta$-function truncation, zero pole approximation on $\Pi_j$), confirming convergence directly to the analytic asymptote (ratio $0.9674$ for $r=2$ and $0.9828$ for $r=3$ at $\chi_1 = 10^{11}$; slopes $0.6788 \to 2/3$ and $1.0082 \to 1$, with the same $0.6787$ slope at the dressed photon pole $l^2 = \Pi_1$ where the shift in $\hat S$ is $0.0026 \ll 1$).
5. Finally, integrating $\delta K_e^{(r)}$ over the outer 1-loop photon polarization integral (with outer Airy phase $e^{-i\sigma_{\rm out}^3/3}$ and momentum fraction $x = \chi_1/\chi_l \in (0,1)$, where $\hat S \propto \sigma_{\rm out}$):
   - At **$L = 3$ loops ($r=1$)**: the $Q^2$-integral is logarithmic ($\int_{\omega\kappa}^{\kappa^{2/3}} dQ^2/Q^2 \sim \frac{1}{3}\ln\chi_1$), giving $\delta K_e^{(1)} \sim -\alpha^2\chi_1^{1/3}\ln\chi_1\,\hat S^1$, and the outer $\sigma_{\rm out}^{-2} d\sigma_{\rm out}\cdot \hat S^1$ ($\widehat{\Pi}$) piece generates a second UV logarithm $\ln\chi_l$, reproducing Narozhny's 3-loop diagram `(3c)` scaling $\alpha^3\chi_l\ln^2\chi_l$.
   - For **all $L = r+2 \ge 4$ loops ($r \ge 2$)**: the extra powers $\hat S^r \propto \sigma_{\rm out}^r$ make the outer UV $\sigma_{\rm out}$-integral strictly convergent at $\sigma_{\rm out} \sim 1$ without any UV logarithm, yielding for single-leg $r$-bubble insertions:
     $$\delta\Pi_{1,2}^{(r+2,\text{1-leg})}(0,\chi_l) \sim \alpha\chi_l^{2/3} m^2 \cdot \alpha(\alpha\chi_l^{1/3})^r = \alpha^{r+2} m^2 \chi_l^{(r+2)/3} = \Pi_{1,2}^{(1)}(0,\chi_l)\cdot \alpha\, g_\Pi^r.$$

### 3. Exact Null-Shift Identity and Coupled Bare-Vertex Dyson–Schwinger Solution

In the Ritus $E_p$-representation (Ref. [6] Eqs. (24)–(32)), the leading high-$\chi$ bubble-chain electron mass operator is dominated by $V^{(2)}(p^2,\chi) = -\mathcal{M}(p^2,\chi)/(2m^2)$ ($S = -1 + \mathcal{O}(\alpha)$, $V^{(1)} = 1 + \mathcal{O}(\alpha)$, $T, A = \mathcal{O}(\alpha\chi^{1/3})$). Since $e^2(\gamma F^2 p)/(m^4\chi^2) = \frac{m^2}{kp}(\gamma k)$ in a CCF, the dressed inverse propagator takes the form
$$D(p,F) = (\gamma p) - m - \Sigma(p,F), \qquad \Sigma(p,F) = \frac{\mathcal{M}(p^2,\chi_p)}{2(kp)}(\gamma k), \qquad D_\pm(p^2,\chi_p) = m^2 - p^2 + \mathcal{M}(p^2,\chi_p).$$
Because $k^2 = 0$, $F_{\mu\nu}k^\nu = 0$, and $k\cdot A(\phi) = 0$, defining the null-shifted momentum
$$\tilde p^\mu \equiv p^\mu - \frac{\mathcal{M}(p^2,\chi_p)}{2(kp)}\, k^\mu$$
leaves $(k\tilde p) = (kp)$, $\chi(\tilde p) = \chi(p)$, $(F\tilde p) = (Fp)$, and $(A\tilde p) = (Ap)$ strictly invariant, while $\tilde p^2 = p^2 - \mathcal{M}(p^2,\chi_p)$ and $(\gamma\tilde p + m)/(\tilde p^2 - m^2) = [(\gamma p) - \Sigma(p,F) + m]/[p^2 - m^2 - \mathcal{M}(p^2,\chi_p)]$. In the proper-time representation of Ref. [6] Appendix A (Eqs. (A2)–(A7)), this proves algebraically that the extra numerator terms $-2s V^{(2)}$ ($= +\frac{s}{m^2}\mathcal{M}$) and $-\frac{i\xi\varphi}{2m^4 s} D(1/D)'_\chi$ ($= -\frac{s}{m^2}\chi\partial_\chi\mathcal{M}$) in $\mathcal{V}^{(2)}(s,\varphi)$ cancel identically against the $p^2$ integration-by-parts boundary shift $-(m^2 + \mathcal{M} - \chi\partial_\chi\mathcal{M})$, leaving $-m^2$ unchanged. For a pole-dominated $\mathcal{M} = \mathcal{M}(\chi_p)$, changing integration variable $p_+ \to \tilde p_+$ in $S^c(x'',x') = \int \frac{d^4p}{(2\pi)^4} E_p(x'') S^c(p,F)\bar E_p(x')$ yields the **Exact Null-Shift Identity**:
$$S^c(x'',x') = \int\frac{d^4\tilde p}{(2\pi)^4}\, E_{\tilde p}(x'')\,\frac{i(\gamma\tilde p + m)}{\tilde p^2 - m^2 + i0}\,\bar E_{\tilde p}(x')\,\exp\!\left(-i\frac{\mathcal{M}(\chi_{\tilde p})}{2(k\tilde p)}\, k\cdot(x''-x')\right).$$

Now apply this identity to both coupled bare-vertex DS equations with $\mathcal{M}_{\rm lin}(\chi) = -i B\alpha^2\chi m^2$ ($\chi = \kappa_0|kp|$):

#### (a) Coupled Bare-Vertex Electron DS Equation ($e(p)\to e(q)+\gamma(l)$, $kp > 0$, $kq > 0$)
Since $kq = kp/(1+u) > 0$ throughout $u\in(0,\infty)$, the null shift $\delta_0 \equiv \frac{\mathcal{M}_{\rm lin}(\chi_q)}{2(kq)} = -\frac{i}{2} B\alpha^2 m^2\kappa_0$ is a **momentum-independent constant** (reflecting the boost-invariant light-cone trident decay rate $\Gamma_+ = B\alpha^2|e|F/(2m)$). Consequently:
1. **Automatic bare-vertex Ward–Takahashi identity for $\mathcal{M}_{\rm lin}$:** $D(p) - D(q) = (\gamma l) - (\delta_0 - \delta_0)(\gamma k) = (\gamma l)$ identically.
2. **Exact self-energy null-shift relation:** Pulling $e^{-i\delta_0 (kx)}$ out of $S^c(x,0)$ and combining it with $\bar E_p(x) \propto e^{+ip\cdot x}$ shifts $p^\mu \to \tilde p^\mu = p^\mu - \delta_0 k^\mu$, proving
   $$\Sigma_{\rm DS}[S_{\rm lin}, D^c](p^2,\chi) = \Sigma_{\rm BC}[S_0^c, D^c]\!\left(p^2 - \mathcal{M}_{\rm lin}(\chi),\; \chi\right).$$
3. **Fixed point on the physical dressed electron pole:** At the complex mass-shell pole $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$ (the root of $D_\pm(p^2,\chi)=0$), $\tilde p^2 - m^2 = \mathcal{M}_{\rm DS}(\chi) - \mathcal{M}_{\rm lin}(\chi)$ cancels the leading linear term identically! Equivalently, in the proper-time phase bracket,
   $$m^2 + \frac{1+u}{u}\mathcal{M}_{\rm lin}\!\left(\frac{\chi}{1+u}\right) - \frac{\mathcal{M}_{\rm lin}(\chi)}{u} = m^2 + 0 = m^2.$$
   Therefore:
   - The leading on-pole attenuation coefficient is **unshifted** by internal rainbow dressing: $B_{\rm DS}^{\rm (pole)} = B^{(0)}(\alpha) = 1.365531$ ($Z=1$) and $1.368823$ (full 1-loop $Z$).
   - The residual non-linear $\chi^{2/3}$ term $\Delta\mathcal{M}_{2/3}(\chi) = (C_{M0} + \sqrt{\alpha} C_{M2})\alpha\chi^{2/3} m^2$ contributes only a **$\chi$-independent $\mathcal{O}(\alpha)$** shift to the Ritus argument:
     $$\delta z_{2/3}(u) = \left(\frac{u}{\chi}\right)^{2/3}\left[\frac{1+u}{u}\Delta\mathcal{M}_{2/3}\!\left(\frac{\chi}{1+u}\right) - \frac{\Delta\mathcal{M}_{2/3}(\chi)}{u}\right] = (C_{M0} + \sqrt{\alpha}C_{M2})\,\alpha\,\frac{(1+u)^{1/3}-1}{u^{1/3}},$$
     uniformly bounded by $\le 0.012$ for all $u\in(0,\infty)$ and $\chi \to \infty$, producing a $\chi$-independent $-0.1842\%$ shift in $\mathcal{M}^{(0)}(\chi)$ (Suite 4).
   - Off-shell, retaining the $\mu$-linear $\mathcal{J}_{1,2}$ term of Ref. [6] Eq. (26c) via double Wick rotation yields the scale-invariant law $\delta\mathcal{M}_{\rm off}^{(\rm III)}(\mu = +i\omega\chi m^2,\chi) = -i\alpha^2\mathcal{B}(\omega;\alpha)\chi m^2$, where
     $$\mathcal{B}(\omega;\alpha) = \frac{1}{2\pi}\sum_{i=1}^2\int_0^\infty\frac{d\kappa}{\kappa^2}\int_{\omega\kappa}^\infty dQ^2\,\left(1 - \frac{\omega\kappa}{Q^2}\right)\frac{[Z^{\rm E}]^2\pi_i^{\rm E}(Q^2,\kappa)}{Q^2 + \alpha Z^{\rm E}\pi_i^{\rm E}(Q^2,\kappa)}.$$
     At $\omega = 0$ (on-pole), the $(1-\omega\kappa/Q^2)$ factor reduces to $1$ and $B^{(0)}$ is strictly unchanged. At the width scale $\omega = \alpha^2 B^{(0)}$, its derivative yields a $\chi$-independent residue slope $|\partial\delta\mathcal{M}^{(\rm III)}/\partial p^2| = \alpha^2|\mathcal{B}'(\alpha^2 B^{(0)})| = 0.05402 = \mathcal{O}(\alpha\ln^2(1/\alpha)) \ll 1$ (reflecting the standard soft-photon mass-shell IR logarithm regulated by the electron width), validating the single-pole representation to $\sim 5\%$ within the bare-vertex sector. Evaluating $\Sigma_{\rm DS}$ on the **bare** external shell $p^2=m^2$ instead of the dressed pole omits the external subtraction $-\mathcal{M}(\chi)/u$, yielding the bare-shell iterated fixed point $B_{\rm DS}^{\rm (bare)} = \mathcal{B}(\alpha^2 B_{\rm DS}^{\rm (bare)}) = 1.246082$ ($-8.747\%$ for $Z=1$; $1.248826$, $-8.766\%$ for full $Z$) and reproducing Narozhny's bare-shell 3-loop diagram `(3e)` ($\alpha^3\chi^{4/3}$), which cancels identically on the dressed pole.

#### (b) Coupled Bare-Vertex Photon DS Equation ($\gamma(l) \to e^-(p_1) + e^+(p_2)$, $kp_1 > 0$, $kp_2 < 0$)
For $g_\Pi = \alpha\chi_l^{1/3} \gg 1$ ($\chi_l \gg \alpha^{-3} = 2.573\times 10^6$), the inner trident proper time $\tilde s_{\rm in}^{(\rm III)} \sim (\alpha m^2\chi_q)^{-1}$ satisfies the three-scale hierarchy
$$\tilde s_{\rm in}^{(\rm III)} \sim \frac{1}{\alpha m^2\chi_q} \;\ll\; s_{\rm damp} \sim \frac{1}{B^{(0)}\alpha^2 m^2\chi_q} \;\lesssim\; s_1 \sim \frac{1}{m^2\chi_q^{2/3}},$$
with $\tilde s_{\rm in}^{(\rm III)}/s_{\rm damp} = \alpha B^{(0)} = 0.00996 \ll 1$, so within the bare-vertex truncation the internal electron and positron propagators both acquire their on-pole attenuation $\mathcal{M}_{\rm lin}(\chi_{1,2}) = -i B^{(0)}\alpha^2\chi_{1,2} m^2$. By charge conjugation, $\chi(p_2) = \kappa_0|kp_2| = -\kappa_0(kp_2) > 0$, so the null shift flips sign on the positron line ($kp_2 < 0$), and the two exponents **add** in $\operatorname{Tr}[\gamma_\mu S^c(x,0)\gamma_\nu S^c(0,x)]$:
$$\Delta_k^{\rm ph} \equiv \frac{\mathcal{M}_{\rm lin}(\chi_1)}{2(kp_1)} - \frac{\mathcal{M}_{\rm lin}(\chi_2)}{2(kp_2)} = 2\delta_0 = -i B^{(0)}\alpha^2 m^2\kappa_0.$$
Absorbing $e^{-i\Delta_k^{\rm ph}(kx)}$ into $e^{il\cdot x} = e^{i\tilde l\cdot x}$ with $\tilde l^\mu = l^\mu - \Delta_k^{\rm ph} k^\mu$ gives $(k\tilde l)=(kl)$, $\epsilon^{(i)}\cdot\tilde l = 0$, and the $x$- and $v$-independent complex virtuality shift
$$\tilde l^2 = l^2 - 2(kl)\Delta_k^{\rm ph} = l^2 + 2i B^{(0)}\alpha^2\chi_l m^2,$$
yielding the **Bare-Vertex Photon Null-Shift Identity** for $g_\Pi \gg 1$:
$$\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = \Pi_{\mu\nu}^{(1)}(\tilde l) = \widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu) + \sum_{i=1}^2 \Pi_i(\tilde l^2,\chi_l)\,\epsilon_\mu^{(i)}(l)\epsilon_\nu^{(i)}(l).$$

1. **Direct Ward–Takahashi breakdown diagnostic (delimiting the physical scope):**
   Because $l^\mu - \tilde l^\mu = +\Delta_k^{\rm ph} k^\mu \neq 0$ and $\tilde l^\mu(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu) = 0$, the bare-vertex polarization tensor violates $l^\mu\Pi_{\mu\nu} = 0$:
   $$l^\mu\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l) = +\Delta_k^{\rm ph}\widehat{\Pi}(\tilde l^2,\chi_l)\left(\tilde l^2 k_\nu - (kl)\tilde l_\nu\right) \neq 0.$$
   Projecting the non-transverse tensor $\widehat{\Pi}(\tilde l^2,\chi_l)(\tilde l^2 g_{\mu\nu} - \tilde l_\mu\tilde l_\nu)$ onto $\epsilon^{(i)\mu}\epsilon^{(i)\nu}$ gives the exact residual
   $$\text{WTI}_{\rm res}(\chi_l) \equiv -\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l) = \frac{8i\alpha^3 B^{(0)}\chi_l m^2}{\pi}\int_4^\infty \frac{dv}{v^{5/2}\sqrt{v-4}}\left[f_1(\zeta) - \ln\!\left(1 - \frac{2i B^{(0)}\alpha^2\chi_l}{v}\right)\right],$$
   which is the all-order bubble-resummed generalization of Narozhny's bare-vertex 3-loop diagram `(3c)` ($\alpha^3\chi_l\ln^2\chi_l$, with the inner $\ln\chi_l$ screened to $\ln(1/\alpha)$). Its UV logarithm arises from compact $e^+e^-$ dipoles of transverse size $r_\perp \sim p_\perp^{-1} \ll m^{-1}$ where destructive $e^-/e^+$ (Chudakov) interference from companion 1PI ladder/vertex diagrams is required to restore $l^\mu\Pi_{\mu\nu}=0$ at $l^2=0$. Evaluating this complex integral directly in Suite 5 establishes:
   - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 0.10$ at $\chi_{0.1} = 1.4346\times 10^7$ ($\eta_q = 0.0177$),
   - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 1.00$ at **$\chi_{\rm WTI} = 3.9179\times 10^9$** ($\eta_q = 0.1146$; full $Z$: $3.8931\times 10^9$; for mode 2, $\chi_{\rm WTI,\Pi_2} = 9.9518\times 10^9$).
   Therefore, the bare-vertex photon truncation is quantitatively controlled only for $\chi_l \ll \chi_{\rm WTI}$ (Regimes I, II, and IIIa), where $\eta_q \equiv B^{(0)}\alpha^2\chi_l^{1/3} < 0.115$, $\Pi_i^{\rm DS}(0,\chi_l) \simeq \alpha K_i\chi_l^{2/3} m^2 [1 - \mathcal{O}(\eta_q)]$, and the self-consistent photon pole $l^2 = \Pi_1^{\rm DS}(l^2,\chi_l)$ differs from $\Pi_1^{\rm DS}(0,\chi_l)$ by $\le 1.29\times 10^{-3}$.
   - **Self-consistent photon-to-electron feedback:** Under the double Wick rotation $(\lambda,\chi_l) \to (-Q^2, +i\kappa)$, $\tilde l^2 = -Q^2 + 2i B^{(0)}\alpha^2(i\kappa) = -(Q^2 + 2 B^{(0)}\alpha^2\kappa) < 0$ remains strictly spacelike and positive-definite, so $\operatorname{Re} C_{\rm exact}^{(\rm III)} \equiv 0$ holds identically even with coupled dressed photon bubbles. Because $B^{(0)}$ is dominated by $\kappa \sim 1 \ll \chi_{\rm WTI}$, it is completely insensitive to photon WTI breakdown at $\chi_l \ge \chi_{\rm WTI}$, with an upper-bound shift of only $-0.0989\%$ (Suite 5).

2. **Asymptotic properties of the bare-vertex truncation beyond $\chi_{\rm WTI}$ ($\eta_q \gg 1$, uncontrolled mathematical benchmark ONLY):**
   At $\chi_l \gg \chi_3 = (B^{(0)}\alpha^2)^{-3} = 2.601\times 10^{12}$ ($\eta_q \gg 1$), $\chi_l$ exceeds $\chi_{\rm WTI}$ by more than $664\times$ and $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| \gg 1$ ($13.8$ at $10^{12}$, $356$ at $10^{14}$, $2.20\times 10^4$ at $10^{16}$), so the bare-vertex truncation is **no longer controlled as a prediction of physical QED**. For completeness as a mathematical asymptotic property of the bare-vertex transverse-projected integral $\Pi_{1,2}(2iB^{(0)}\alpha^2\chi_l m^2, \chi_l)$ itself (useful as a baseline against future vertex-corrected calculations), at $\eta_q \gg 1$ the $v$-integral is dominated by $v \sim 8\eta_q^3 \gg 4$. Setting $w = 2\eta_q/v^{1/3}$ gives
   $$\Pi_{1,2}^{\rm DS}(0,\chi_l) \simeq \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}\left[\int_0^{w_0} dw\, w\, f'(-iw) + \frac{1}{3}\int_4^{v_0} dv\,\frac{v + \frac{1}{2}\mp\frac{3}{2}}{v^{3/2}\sqrt{v-4}}\right], \qquad w_0 = \frac{2\eta_q}{v_0^{1/3}} \gg 1.$$
   Using $\int_0^{w_0} dw\,w\,f'(-iw) = \ln w_0 + \frac{2}{3}\gamma_E + \frac{1}{3}\ln 3 - 1 - i\frac{\pi}{6} + \mathcal{O}(w_0^{-3})$ and $\frac{1}{3}\int_4^{v_0} dv\,\frac{v+\frac{1}{2}\mp\frac{3}{2}}{v^{3/2}\sqrt{v-4}} = \frac{1}{3}\ln v_0 + (-\frac{1}{6}\text{ or }+\frac{1}{3}) + \mathcal{O}(v_0^{-1})$, $\ln w_0$ cancels identically against $\frac{1}{3}\ln v_0$, yielding the mathematical bare-vertex truncation asymptotics
   $$\operatorname{Im}\Pi_{1,2}^{\rm DS}(0,\chi_l) \xrightarrow{\eta_q\to\infty} -\frac{m^2}{6\alpha^3[B^{(0)}]^2}, \qquad \operatorname{Re}\Pi_i^{\rm DS}(0,\chi_l) = \frac{m^2}{\pi\alpha^3[B^{(0)}]^2}\left(\ln\eta_q + c_{\Pi,i}\right) + \mathcal{O}(\eta_q^{-3}),$$
   with $c_{\Pi,1} = \ln 2 + \frac{2}{3}\gamma_E + \frac{1}{3}\ln 3 - \frac{7}{6} = 0.277495$ and $c_{\Pi,2} = c_{\Pi,1} + \frac{1}{2} = 0.777495$ (verified to 5 digits in Suite 5). Because $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| \gg 1$ throughout $\eta_q \gtrsim 1$, whether any saturation plateau, vanishing dichroism, or constant birefringence survives once multi-loop 1PI transverse-vertex and ladder diagrams (including direct $\gamma \to e^+e^-e^+e^-$ cuts) are resummed remains an open problem.

## Verification

All analytical identities, contour deformations, sum rules, zero-cutoff direct $\mu_1$-contour scaling tests for single-leg $r$-bubble insertions, on-pole and full MF21 bare-shell fixed points, off-shell profiles, direct Ward–Takahashi breakdown scales, dressed photon poles, bare-vertex truncation asymptotic benchmarks, and regime tables are independently verified offline by `verify.py` (Python 3 using stdlib, `numpy`, and `scipy` only, single-threaded BLAS, zero network calls, zero warnings, exit code `0`, runtime `66.42 s`):
- **Suite 1:** Reproduces Ritus/MMF baseline constants ($K_{1,2}$, $C_{M0}$, $C_{M2}$), exact bare-shell polarization sum rules to $\le 2.37\times 10^{-8}$, and the sharp-cutoff MMF Eq. (58)–(59) benchmark ($-0.1040 - 1.1750i$).
- **Suite 2:** Verifies the double-Wick-rotation theorem by direct Minkowskian UHP ($\lambda = +iy$) vs Euclidean ($\lambda = -Q^2, \chi_l = +i\kappa$) contour agreement to $\le 4.86\times 10^{-8}$, quadrature refinement to $1.18\times 10^{-9}$, $\operatorname{Re} C_{\rm exact}^{(\rm III)} \equiv 0$, $B^{(0)} = 1.36553121$ ($Z=1$) and $1.36882295$ (full 1-loop $Z$), small-$\alpha$ leading log $\frac{13}{12\pi\sqrt{3}}\ln(1/\alpha) + 0.3834$, and finite-$\chi$ real-part screening exponent $-0.3344 \approx -1/3$.
- **Suite 3:** Computes the convergent zero-cutoff Euclidean constants $\mathcal{I}_{2,3,4}$, cross-checks the off-shell Minkowskian UHP vs Euclidean self-energy $\mathcal{M}_{V^{(2)}}^{(2)}(+i\chi_1^{2/3}, 10^7)$ to $4.95\times 10^{-6}$, and directly evaluates the **cutoff-free** $\mu_1$-contour integral $\delta K_e^{(r)}$ along $\mu_1 = (\chi_1^{2/3}/\hat S)(\xi+i)$ (with no hand-imposed $\sigma_{\max}$, $\sigma_{\min}$, $\theta$-function, or pole approximation), verifying convergence to the analytic asymptote and slopes $0.6788 \to 2/3$ ($r=2$) and $1.0082 \to 1$ ($r=3$) on both bare and dressed shells.
- **Suite 4:** Verifies exact linear null-shift phase cancellation to $2.62\times 10^{-16}$, $\chi$-independent nonlinear rainbow suppression ($-0.1842\%$), on-pole fixed-point invariance ($B^{(0)} = 1.365531 / 1.368823$), full MF21 Eq. (26c) bare-shell iterated fixed points ($1.246082 / 1.248826$), width-scale residue slope ($0.05402$), and the off-shell profile $\mathcal{B}(\omega;\alpha)$.
- **Suite 5:** Evaluates the full complex Ward–Takahashi residual $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ to find $\chi_{0.1} = 1.4346\times 10^7$ and $\chi_{\rm WTI} = 3.9179\times 10^9$ ($3.8931\times 10^9$ for full $Z$; $9.9518\times 10^9$ for $\Pi_2$), verifies that $\chi_3/\chi_{\rm WTI} = 663.8$, checks dressed photon pole shifts ($\le 1.29\times 10^{-3}$) and photon-to-electron feedback ($-0.09891\%$), and documents the uncontrolled $\eta_q \gg 1$ bare-vertex truncation asymptotics strictly as mathematical benchmarks.
- **Suite 6:** Generates the unified regime table across $\chi \in [10^2, 10^{16}]$ with direct $|\text{WTI}|/|\Pi_1|$ flags matching Suite 5 identically.

Verbatim output of `python3 -B -W error verify.py`:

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
SUITE 3: ZERO-CUTOFF 4-LOOP+ SCALING OF SINGLE-LEG r-BUBBLE INSERTIONS IN Pi_{1,2}
==============================================================================
  [Scope: single-leg r-bubble self-energy insertions onto one fermion leg of Pi_{1,2};
   ladder, 1PI vertex, crossed-photon, and 3-photon topologies are NOT tested here.]
  Exact zero-cutoff convergent Euclidean constants I_r = sum_j int (dkap/kap^(r+1)) [pi_j^E(0,kap)]^r:
    r=2 (L=4 loops): I1=0.02106064, I2=0.05461135, I_tot=0.07567199
    r=3 (L=5 loops): I1=0.00111521, I2=0.00469658, I_tot=0.00581180
    r=4 (L=6 loops): I1=0.00006340, I2=0.00043395, I_tot=0.00049735

  Off-shell M_V2^(2)(+i*chi1^(2/3), chi1=1e7)/(alpha^3*chi1*m^2) cross-check:
    Minkowski UHP = +4.287e-04+1.130645j vs Euclidean = +1.130651 (rel diff = 4.95e-06)

  Direct zero-cutoff mu_1-contour integral delta K_e^(r)(S_hat=1, chi_1) / alpha^(r+1):
    chi_1=1.0e+05 | r=1: -1.5092e+01 | r=2: +3.1044e+00 (ratio/asym=0.4786) | r=3: -1.1680e+00 (ratio/asym=0.4546)
    chi_1=1.0e+07 | r=1: -1.2624e+02 | r=2: +1.0782e+02 (ratio/asym=0.7715) | r=3: -2.0803e+02 (ratio/asym=0.8096)
    chi_1=1.0e+09 | r=1: -8.8248e+02 | r=2: +2.7549e+03 (ratio/asym=0.9150) | r=3: -2.4317e+04 (ratio/asym=0.9464)
    chi_1=1.0e+11 | r=1: -5.5372e+03 | r=2: +6.2754e+04 (ratio/asym=0.9674) | r=3: -2.5252e+06 (ratio/asym=0.9828)
  Direct zero-cutoff scaling slopes d ln|delta K_e^(r)| / d ln chi_1 over [1e9, 1e11] (on-shell S_hat=1.0):
    L=3 loops (r=1): |dKe(1e5)|=1.509e+01, |dKe(1e11)|=5.537e+03 | slope=0.3988 (expected 1/3 + O(1/ln chi_1))
    L=4 loops (r=2): |dKe(1e5)|=3.104e+00, |dKe(1e11)|=6.275e+04 | slope=0.6788 (exact r/3=0.6667)
    L=5 loops (r=3): |dKe(1e5)|=1.168e+00, |dKe(1e11)|=2.525e+06 | slope=1.0082 (exact r/3=1.0000)
  Dressed-pole (l^2 = Pi_1) 4-loop (r=2) direct zero-cutoff slope: 0.6787 (shift in S_hat = 0.0026 << 1)

==============================================================================
SUITE 4: NULL-SHIFT THEOREM, ON-POLE FIXED POINT, & RAINBOW SUPPRESSION
==============================================================================
  On-pole linear null-shift phase cancellation max rel residual: 2.62e-16
  On-pole nonlinear chi^(2/3) rainbow shift (chi->inf): M^(0)_rb/M^(0)_bare = 0.998158+0.000000j (-0.1842%)
  On-pole fixed point (Z=1 / exact Z):       B^(0) = 1.365531 / 1.368823 (unchanged: omega=0 on pole)
  Bare-shell amplitude at on-pole B^(0):     B(alpha^2*B^(0)) = 1.239472 (-9.232%)
  Bare-shell iterated FP (Z=1, exact MF21):  B_DS^(bare) = 1.246082 (B1=0.493424, B2=0.752658, -8.747%)
  Bare-shell iterated FP (ex Z, exact MF21): B_DS^(bare)_Z = 1.248826 (-8.766%)
  Width-scale residue slope |dM^(III)/dp^2| at omega=alpha^2*B^(0): 0.05402 (chi-independent, O(alpha*ln^2(1/alpha)))
  Exact MF21 Eq. (26c) off-shell profile B(omega; alpha) [Z=1]:
    omega=0.0e+00 | B1=0.547620 | B2=0.817912 | B_tot=1.365531
    omega=1.0e-05 | B1=0.531284 | B2=0.799170 | B_tot=1.330454
    omega=1.0e-04 | B1=0.479470 | B2=0.734719 | B_tot=1.214188
    omega=1.0e-03 | B1=0.358435 | B2=0.564735 | B_tot=0.923169
    omega=1.0e-02 | B1=0.203402 | B2=0.324518 | B_tot=0.527920
    omega=1.0e-01 | B1=0.074339 | B2=0.118901 | B_tot=0.193240

==============================================================================
SUITE 5: BARE-VERTEX PHOTON POLARIZATION, EXACT WTI DIAGNOSTIC & TRUNCATION ASYMPTOTICS
==============================================================================
  Exact Ward-Takahashi breakdown scales for bare-vertex photon loop:
    |WTI_res|/|Pi_1^DS| = 0.10 (Z=1):     chi_0.1    = 1.4346e+07 (g = 4.308e+02, eta_q = 0.0177)
    |WTI_res|/|Pi_1^DS| = 1.00 (Z=1):     chi_WTI    = 3.9179e+09 (g = 1.814e+04, eta_q = 0.1146)
    |WTI_res|/|Pi_1^DS| = 1.00 (exact Z): chi_WTI_Z  = 3.8931e+09
    |WTI_res|/|Pi_2^DS| = 1.00 (Z=1):     chi_WTI_P2 = 9.9518e+09 (chi_3 / chi_WTI_P2 = 261.3)
    Ratio chi_3 / chi_WTI = 663.8  (WTI breaks down 664x BEFORE bare-vertex Regime IV!)

  Mathematical asymptotics of bare-vertex truncation ONLY (UNCONTROLLED: |WTI_res|/|Pi_1| >> 1, NOT physical QED):
    Bare-vertex Im plateau -1/(6*alpha^3*B^(0)^2) = -2.300115e+05 m^2  [exact Z: -2.289065e+05 m^2]
    Bare-vertex Re prefactor 1/(pi*alpha^3*B^(0)^2) = 4.392896e+05 m^2
    Bare-vertex Re splitting Re[Pi_2 - Pi_1] -> 2.196448e+05 m^2
    Exact analytic bare-vertex constants: c_Pi_1 = 0.277495, c_Pi_2 = 0.777495, diff = 0.500000

  Bare-vertex Pi_{1,2}^DS(0, chi_l) and EXACT Ward-Takahashi residual ratio |WTI_res|/|Pi_1^DS|:
    chi_l=1.0e+02 (eta_q=3.38e-04) | P1=+1.369e-02-4.293e-02j | Im2/Im1=1.54549 | |WTI|/|P1|=3.96e-04 [CONTROLLED  ]
    chi_l=1.0e+04 (eta_q=1.57e-03) | P1=+5.658e-01-1.022e+00j | Im2/Im1=1.50217 | |WTI|/|P1|=4.25e-03 [CONTROLLED  ]
    chi_l=1.0e+06 (eta_q=7.27e-03) | P1=+1.275e+01-2.197e+01j | Im2/Im1=1.49926 | |WTI|/|P1|=3.29e-02 [CONTROLLED  ]
    chi_l=1.0e+08 (eta_q=3.38e-02) | P1=+2.754e+02-4.590e+02j | Im2/Im1=1.49605 | |WTI|/|P1|=2.21e-01 [CONTROLLED  ]
    chi_l=1.0e+09 (eta_q=7.27e-02) | P1=+1.275e+03-2.036e+03j | Im2/Im1=1.49141 | |WTI|/|P1|=5.67e-01 [CONTROLLED  ]
    chi_l=1.0e+10 (eta_q=1.57e-01) | P1=+5.853e+03-8.572e+03j | Im2/Im1=1.48122 | |WTI|/|P1|=1.49e+00 [UNCONTROLLED]
    chi_l=1.0e+12 (eta_q=  0.73) | Im1/plat=0.41984, Im2/Im1=1.40618 | c1=+0.55471, c2=+0.66530 | |WTI|/|P1|=1.38e+01 [UNCONTROLLED]
    chi_l=1.0e+14 (eta_q=  3.38) | Im1/plat=1.00384, Im2/Im1=1.12154 | c1=+0.26414, c2=+0.72211 | |WTI|/|P1|=3.56e+02 [UNCONTROLLED]
    chi_l=1.0e+16 (eta_q= 15.67) | Im1/plat=1.00088, Im2/Im1=1.00364 | c1=+0.27736, c2=+0.77695 | |WTI|/|P1|=2.20e+04 [UNCONTROLLED]
    chi_l=1.0e+18 (eta_q= 72.72) | Im1/plat=1.00002, Im2/Im1=1.00006 | c1=+0.27749, c2=+0.77749 | |WTI|/|P1|=1.73e+06 [UNCONTROLLED]

  Dressed photon dispersion fixed point l^2 = Pi_1^DS(l^2, chi_l) vs bare-shell Pi_1^DS(0, chi_l):
    chi_l=1.0e+02 | Pi1^DS(0)=+1.3694e-02-4.2926e-02j | pole l^2=+1.3699e-02-4.2976e-02j | rel shift=1.106e-03 (controlled)
    chi_l=1.0e+06 | Pi1^DS(0)=+1.2752e+01-2.1970e+01j | pole l^2=+1.2769e+01-2.1998e+01j | rel shift=1.282e-03 (controlled)
    chi_l=1.0e+08 | Pi1^DS(0)=+2.7539e+02-4.5904e+02j | pole l^2=+2.7575e+02-4.5961e+02j | rel shift=1.244e-03 (controlled)
    chi_l=1.0e+09 | Pi1^DS(0)=+1.2751e+03-2.0362e+03j | pole l^2=+1.2768e+03-2.0385e+03j | rel shift=1.189e-03 (controlled)
    chi_l=1.0e+10 | Pi1^DS(0)=+5.8534e+03-8.5721e+03j | pole l^2=+5.8606e+03-8.5807e+03j | rel shift=1.080e-03 (bare-vtx trunc only)
    chi_l=1.0e+12 | Pi1^DS(0)=+1.0372e+05-9.6567e+04j | pole l^2=+1.0380e+05-9.6594e+04j | rel shift=5.809e-04 (bare-vtx trunc only)
    chi_l=1.0e+14 | Pi1^DS(0)=+6.5041e+05-2.3089e+05j | pole l^2=+6.5044e+05-2.3086e+05j | rel shift=6.607e-05 (bare-vtx trunc only)
    chi_l=1.0e+16 | Pi1^DS(0)=+1.3305e+06-2.3021e+05j | pole l^2=+1.3306e+06-2.3021e+05j | rel shift=1.560e-06 (bare-vtx trunc only)

  Upper-bound photon-to-electron feedback on B^(0): B_fb=1.36418060 vs B^(0)=1.36553121 (rel diff = -0.09891%)
  [Note: B^(0) is formed at kappa ~ 1 << chi_WTI, so it is insensitive to photon WTI breakdown at chi_l >= chi_WTI.]

==============================================================================
SUITE 6: BARE-VERTEX COUPLED-DS REGIME TABLE WITH EXACT WTI DIAGNOSTIC
==============================================================================
  Characteristic crossover & validity scales:
    g = alpha*chi^(2/3) = 1:              chi_1   = alpha^(-3/2)         = 1.604e+03
    |Im delta M^(III)| = |Im(M0+MII)|:    chi_*                          = 2.289e+06  (g_*   = 126.75)
    g_Pi = alpha*chi^(1/3) = 1:           chi_2   = alpha^(-3)           = 2.573e+06  (g_2   = 137.0)
    |WTI_res|/|Pi_1^DS| = 0.10:           chi_0.1                        = 1.435e+07  (g_0.1 = 4.31e+02)
    |WTI_res|/|Pi_1^DS| = 1.00 (BREAKDOWN): chi_WTI                      = 3.918e+09  (g_WTI = 1.81e+04)
    eta_q = 1 (bare-vtx trunc ONLY):      chi_3   = (B^(0)*alpha^2)^(-3) = 2.601e+12  (g_3   = 1.38e+06)

  chi       | Regime / Status    |    g     |   g_Pi   | |WTI|/P1 | Re[M_e]/m^2 | -Im[M_e]/m^2 | Re[Pi_1]/m^2 | -Im[Pi_1]/m^2
  ----------------------------------------------------------------------------------------------------------------------------
   1.00e+02 | I   (pert)         | 1.57e-01 | 3.39e-02 | 3.96e-04 |  +1.308e-01 |    2.275e-01 |   +1.369e-02 |     4.293e-02
   1.60e+03 | II  (ok, b-vtx)    | 9.98e-01 | 8.54e-02 | 1.74e-03 |  +7.994e-01 |    1.443e+00 |   +1.526e-01 |     2.980e-01
   1.00e+05 | II  (ok, b-vtx)    | 1.57e+01 | 3.39e-01 | 1.22e-02 |  +1.200e+01 |    2.762e+01 |   +2.721e+00 |     4.751e+00
   2.57e+06 | IIIa(ok, b-vtx)    | 1.37e+02 | 1.00e+00 | 4.90e-02 |  +1.039e+02 |    3.655e+02 |   +2.396e+01 |     4.110e+01
   1.00e+08 | IIIa(ok, b-vtx)    | 1.57e+03 | 3.39e+00 | 2.21e-01 |  +1.192e+03 |    9.332e+03 |   +2.754e+02 |     4.590e+02
   1.00e+09 | IIIa(ok, b-vtx)    | 7.30e+03 | 7.30e+00 | 5.67e-01 |  +5.533e+03 |    8.229e+04 |   +1.275e+03 |     2.036e+03
   1.00e+10 | IIIb(WTI>=1*)      | 3.39e+04 | 1.57e+01 | 1.49e+00 |  +2.568e+04 |    7.716e+05 |   +5.853e+03 |     8.572e+03
   1.00e+12 | IIIb(WTI>=1*)      | 7.30e+05 | 7.30e+01 | 1.38e+01 |  +5.533e+05 |    7.367e+07 |   +1.037e+05 |     9.657e+04
   1.00e+14 | IV* (trunc-only)   | 1.57e+07 | 3.39e+02 | 3.56e+02 |  +1.192e+07 |    7.292e+09 |   +6.504e+05 |     2.309e+05
   1.00e+16 | IV* (trunc-only)   | 3.39e+08 | 1.57e+03 | 2.20e+04 |  +2.568e+08 |    7.276e+11 |   +1.331e+06 |     2.302e+05
  * Entries with |WTI|/P1 >= 1 (chi >= chi_WTI = 3.92e+09) are uncontrolled bare-vertex truncation
    extrapolations, NOT physical QED predictions. Electron columns use smooth g/(1+g) interpolation
    between exact g<<1 and g>>1 asymptotes; photon columns evaluate exact bare-vertex Pi^(1)(ltil).

==============================================================================
ALL 6 VERIFICATION SUITES PASSED (0 ERRORS) IN 66.42 s
==============================================================================
```

## Sources

All sources listed below were directly downloaded and opened during this work:

1. A. M. Fedotov, *Conjecture of perturbative QED breakdown at $\alpha\chi^{2/3} \gtrsim 1$*, J. Phys. Conf. Ser. 826, 012027 (2017), <https://arxiv.org/abs/1608.02261> (DOI: 10.1088/1742-6596/826/1/012027).
2. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rep. 1010, 1–138 (2023), <https://arxiv.org/abs/2203.00019> (DOI: 10.1016/j.physrep.2023.01.003).
3. H. Abramowicz et al. (Linear Collider Vision), *A Linear Collider Vision for the Future of Particle Physics*, Eur. Phys. J. Spec. Top. 235, 1641–1796 (2026), <https://arxiv.org/abs/2503.19983> (DOI: 10.1140/epjs/s11734-026-02153-w).
4. G. Sarri, B. King, T. Blackburn et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, arXiv preprint (2025), <https://arxiv.org/abs/2504.02608>.
5. A. A. Mironov, S. Meuren, and A. M. Fedotov, *Resummation of QED radiative corrections in a strong constant crossed field*, Phys. Rev. D 102, 053005 (2020), <https://arxiv.org/abs/2003.06909> (DOI: 10.1103/PhysRevD.102.053005).
6. A. A. Mironov and A. M. Fedotov, *Structure of radiative corrections in a strong constant crossed field in the bubble-chain approximation*, Phys. Rev. D 105, 033005 (2022), <https://arxiv.org/abs/2109.00634> (DOI: 10.1103/PhysRevD.105.033005).
7. T. Podszus and A. Di Piazza, *High-energy behavior of strong-field QED in an intense plane wave*, Phys. Rev. D 99, 076004 (2019), <https://arxiv.org/abs/1812.08673> (DOI: 10.1103/PhysRevD.99.076004); A. Ilderton, *Note on the conjectured breakdown of QED perturbation theory in strong fields*, Phys. Rev. D 99, 085002 (2019), <https://arxiv.org/abs/1901.00317> (DOI: 10.1103/PhysRevD.99.085002).
8. A. Di Piazza and M. A. Lopez-Lopez, *One-loop vertex correction in a plane wave*, Phys. Rev. D 102, 076018 (2020), <https://arxiv.org/abs/2006.15370> (DOI: 10.1103/PhysRevD.102.076018).
9. T. Heinzl, A. Ilderton, and B. King, *Classical resummation and breakdown of strong-field QED*, Phys. Rev. Lett. 127, 061601 (2021), <https://arxiv.org/abs/2101.12111> (DOI: 10.1103/PhysRevLett.127.061601).
10. A. V. Berezin, A. A. Mironov, E. S. Sozinov, and A. M. Fedotov, *Dyson–Schwinger equations in scalar electrodynamics*, arXiv preprint (2021), <https://arxiv.org/abs/2107.06320>.
11. T. Podszus and A. Di Piazza, *First-order strong-field QED processes including the damping of particle states*, Phys. Rev. D 104, 016014 (2021), <https://arxiv.org/abs/2103.14637> (DOI: 10.1103/PhysRevD.104.016014); T. Podszus, V. Dinu, and A. Di Piazza, *Nonlinear Compton scattering and nonlinear Breit–Wheeler pair production including the damping of particle states*, Phys. Rev. D 106, 056014 (2022), <https://arxiv.org/abs/2206.10345> (DOI: 10.1103/PhysRevD.106.056014).
12. I. Yu. Kostyukov, E. N. Nerush, A. A. Mironov, and A. M. Fedotov, *Short-term evolution of electron wave packet in a constant crossed field with radiative corrections*, arXiv preprint (2023), <https://arxiv.org/abs/2306.09932>.
13. J. P. Edwards and A. Ilderton, *Resummation of background-collinear corrections in strong field QED*, Phys. Rev. D 103, 016004 (2021), <https://arxiv.org/abs/2010.02085> (DOI: 10.1103/PhysRevD.103.016004); G. Torgrimsson, *Loops and polarization in strong-field QED*, New J. Phys. 23, 065001 (2021), <https://arxiv.org/abs/2012.12701> (DOI: 10.1088/1367-2630/abf274).
14. F. Karbstein, *An all-loop result for the strong magnetic field limit of the Heisenberg-Euler effective Lagrangian*, Phys. Rev. Lett. 122, 211602 (2019), <https://arxiv.org/abs/1903.06998> (DOI: 10.1103/PhysRevLett.122.211602).
15. Y. V. Selivanov, A. A. Mironov, A. I. Alexeenko, and A. M. Fedotov, *Cutting rules in strong field QED with application to trident pair production*, arXiv preprint (2026), <https://arxiv.org/abs/2605.12479>.
16. A. A. Mironov, *SFQED-Loops* repository, <https://github.com/ArsenyMironov/SFQED-Loops> (inspected 2026-12-31; contains notebooks for `2109.00634` and `2605.12479` only).

## Comparison with known results

- **Prior Physics Commons submissions:** Querying `OpenRSI-Foundation/physics-commons` via the GitHub Search API for `[PC-4184]` returns only the current submission thread (`#14949`) and **0 earlier submissions** for `PC-4184`/`PC-004184` (two distinct related problems—`PC-847` on two-loop Feynman-gauge IR divergence at fixed $\chi$ and `PC-1312` on finite-pulse valence-electron lightfront distributions—do not address the all-orders coupled CCF Dyson–Schwinger problem).
- **Mironov–Meuren–Fedotov (2020) [5] (`2003.06909`):** Ref. [5] resummed 1-loop polarization bubbles on a single bare-electron self-energy loop using $Z=1$ and an ad hoc sharp proper-time cutoff $\theta(\tau-\tau_{\rm eff}^{(1)})$, obtaining $C^{(\rm III)} = -(0.103 + 1.18i)$ (predicting a sign change of $\operatorname{Re}\mathcal{M}$ to negative values for $\chi \gg \alpha^{-3}$). Our cutoff-free double-Wick-rotation theorem proves $\operatorname{Re} C_{\rm exact}^{(\rm III)}(\alpha) \equiv 0$ identically (eliminating the spurious tachyonic real mass-shift turnover), raises the leading attenuation coefficient by $+15.72\%$ ($+16.22\%$ vs unrounded $1.175$) to $B^{(0)} = 1.365531$ ($1.368823$ with full 1-loop $Z$), and shows how Ritus's perturbative 2-loop real part $-0.2085\,\alpha^2\chi m^2$ dynamically screens as $-\chi^{-1/3} \to 0$.
- **Narozhny (1980) as reviewed in Refs. [1, 2, 5]:** Refs. [1, 2, 5] restated Narozhny's conjecture that the photon polarization operator $\Pi_{1,2}$ develops $g_l = \alpha\chi_l^{2/3}$ scaling starting at 4 loops ($\alpha^4\chi_l^{5/3}$), and left 4-loop+ photon polarization diagrams uncomputed. Our cutoff-free off-shell derivation and direct $\mu_1$-contour verification prove that **for the single-leg $r$-bubble electron self-energy insertion subclass** (generalizing Narozhny's `(3c)`), the loop expansion parameter is $g_\Pi = \alpha\chi_l^{1/3} = \sqrt{\alpha g_l}$, yielding $\alpha^4\chi_l^{4/3}$ at 4 loops and $\alpha^{r+2}\chi_l^{(r+2)/3}$ at $L = r+2 \ge 4$ loops. Because ladder, crossed-photon, 1PI vertex-correction, 2-loop-bubble, and field-induced 3-photon topologies are not computed here, whether the **full** 4-loop+ photon polarization operator follows $g_\Pi$ or $g_l$ scaling remains open.
- **Mironov–Fedotov (2021) [6] (`2109.00634`):** Ref. [6] derived the off-shell bubble-chain electron propagator $S^c(x'',x')$ and left substituting $S^c$ back into $\Sigma$ and $\Pi_{\mu\nu}$ to close the coupled DS equations open (Sec. V). We prove the exact algebraic cancellation of the extra $\Delta\mathcal{V}^{(2)}$ terms in Ref. [6] Appendix A, derive the Exact Null-Shift Identity for both $\Sigma_{\rm DS}$ and $\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}$, prove fixed-point stability of $B^{(0)}$ on the dressed electron mass shell alongside the cancellation of Narozhny's bare-shell `(3e)` ($\alpha^3\chi^{4/3}$) scaling, incorporate the full Eq. (26c) off-shell $\mu$-linear term (giving bare-shell fixed point $B_{\rm DS}^{\rm (bare)} = 1.246082$ for $Z=1$ and $1.248826$ for full $Z$), and determine both the controlled bare-vertex photon regime ($\chi_l \ll \chi_{\rm WTI} = 3.92\times 10^9$) and the analytic asymptotic benchmarks of the uncontrolled bare-vertex truncation beyond $\chi_{\rm WTI}$.
- **Podszus–Di Piazza [11] (`2103.14637`, `2206.10345`), Kostyukov et al. [12] (`2306.09932`), Heinzl–Ilderton–King [9] (`2101.12111`), Di Piazza–Lopez-Lopez [8] (`2006.15370`), Karbstein [14] (`1903.06998`), and Selivanov et al. [15] (`2605.12479`):** Refs. [11, 12] treated state damping in the 1-loop perturbative regime ($g \ll 1$); our coupled bare-vertex DS solution extends simultaneous electron and photon instability dressing across $1 \lesssim g \ll 1.8\times 10^4$ ($\chi \ll \chi_{\rm WTI} = 3.92\times 10^9$). Consistent with Refs. [4, 9, 14] and the open cutting-rule problem of Ref. [15] (Sec. VIII), the complex dressed poles $p^2 = m^2 + \mathcal{M}_{\rm DS}(\chi)$ and $l^2 = Z\Pi_{1,2}^{\rm DS}(l^2,\chi_l)$ govern exponential attenuation of unstable states rather than unbounded perturbative probabilities, while diagram dominance depends strongly on topology and field geometry [14]. Extending Ref. [8] and Ref. [6] Sec. V, we prove automatic bare-vertex Ward–Takahashi consistency for the leading linear-in-$\chi$ electron self-energy while pinpointing the breakdown scale $\chi_{\rm WTI} = 3.9179\times 10^9$ where the bare-vertex photon Ward–Takahashi residual $-\tilde l^2\widehat{\Pi}(\tilde l^2,\chi_l)$ reaches $\mathcal{O}(1)$—demonstrating quantitatively why multi-loop 1PI transverse-vertex and ladder resummation is required well before $\eta_q \sim 1$ ($\chi_3 = 2.601\times 10^{12}$).
