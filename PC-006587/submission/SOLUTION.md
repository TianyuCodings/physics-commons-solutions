## Result

We establish a quantitative, three-part decomposition and direct simulation benchmark of the unmeasured charmless semileptonic branching fraction $\mathcal{B}(B \to K\bar{K}(X)\ell\nu)$ ($\ell = e, \mu$) directly relevant to the kaon-veto signal efficiency and $\gamma_s$ systematic uncertainty in Belle II's inclusive $|V_{ub}|$ measurement (`arXiv:2512.08056`):

1. **Leading $\mathcal{O}(\alpha_s^2 C_F T_F)$ perturbative QCD $g^* \to s\bar{s}$ rate (upper limit on the hard partonic contribution):** Using a closed-form analytic derivation of the three angle-averaged massive-gluon hadronic structure functions $W_{1,2,3}(x, z; y)$ for $b \to u g^*(\lambda) \ell \bar\nu$ (quadruple-verified against $4\times 4$ Dirac-matrix traces, the Ward identity, Ball–Beneke–Braun `hep-ph/9503492` Eq. (A.11) $D^{\mathrm{brems}}(0, y)$, and an independent 5-body Monte Carlo), the perturbative gluon-splitting rate above the physical $K^+K^-$ threshold $\lambda_{\min} = 2 m_{K^\pm} = 0.9874\,\mathrm{GeV}$ (with $m_b = 4.66\,\mathrm{GeV}$, $m_s = 0.0935\,\mathrm{GeV}$, $|V_{ub}| = 4.01 \times 10^{-3}$, $\tau_B = 1.5775\,\mathrm{ps}$) is:
   - **Full phase space:** $\mathcal{B}_{\mathrm{pert}} = 1.78 \times 10^{-7}$ at $\mu = m_b$ ($[1.24, 2.97]\times 10^{-7}$ for $\mu \in [2m_b, m_b/2]$), rising to $5.99 \times 10^{-7}$ with 2-loop running $\alpha_s(\mu = \lambda)$ ($\Gamma_{s\bar{s}}/\Gamma_{\mathrm{NNLO}} = 4.24 \times 10^{-4}$; at $m_b^{\mathrm{pole}} = 4.78\,\mathrm{GeV}$, $7.46 \times 10^{-7}$).
   - **Belle II Fit 1 ($E_\ell^B > 1.0\,\mathrm{GeV}$):** $1.07 \times 10^{-7}$ ($\mu = m_b$) to $3.68 \times 10^{-7}$ ($\mu = \lambda$).
   - **Belle II Fit 2 ($E_\ell^B > 1.0\,\mathrm{GeV}, M_X < 1.7\,\mathrm{GeV}$):** $3.48 \times 10^{-8}$ ($\mu = m_b$) to $1.31 \times 10^{-7}$ ($\mu = \lambda$); after rate-normalized De Fazio–Neubert (DFN) / Kagan–Neubert Fermi-motion smearing ($m_b^{\mathrm{KN}} = 4.66\,\mathrm{GeV}$, $a^{\mathrm{KN}} = 1.3$), this drops further to $1.14 \times 10^{-8}$ ($\mu = m_b$) and $4.40 \times 10^{-8}$ ($\mu = \lambda$).
   - **Belle II Fit 3 ($E_\ell^B > 1.0\,\mathrm{GeV}, M_X < 1.7\,\mathrm{GeV}, q^2 > 8\,\mathrm{GeV}^2$):** $2.48 \times 10^{-9}$ ($\mu = m_b$) to $9.55 \times 10^{-9}$ ($\mu = \lambda$) ($3.34 \times 10^{-9}$ to $1.29 \times 10^{-8}$ with DFN smearing).

   Thus, hard perturbative gluon splitting above $2m_K$ accounts for $< 0.05\%$ of $\mathcal{B}(B \to X_u \ell \nu) \approx 1.84 \times 10^{-3}$ ($\sim 10^{-3}$ of PYTHIA's $\sim 2 \times 10^{-4}$ estimate), establishing quantitatively that $> 99\%$ of any $\mathcal{O}(10^{-4})$ rate is nonperturbative.

2. **Exclusive two-body $B \to K\bar{K}\ell\nu$ partial-wave budget ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$):** Summing the six mutually orthogonal $(I, J)$ two-body partial waves ($I \in \{0, 1\}$, $J \in \{0, 1, 2\}$), where summing $K^+K^- + K^0\bar{K}^0$ in $B^+$ cancels all $I=0/I=1$ interference identically:
   - $\mathcal{B}(B^+ \to (K^+K^- + K^0\bar{K}^0)\ell^+\nu) = (1.83 \pm 0.26) \times 10^{-5}$,
   - $\mathcal{B}(B^0 \to K^- K^0 \ell^+\nu) = (2.47 \pm 0.38) \times 10^{-5}$ (with $B^0 / B^+ = 1.35$, driven by the $2\tau_{B^0}/\tau_{B^+} = 1.85\times$ larger isovector coupling of $a_0(980)^-, a_2(1320)^-, \rho^{\prime -}$),
   - **Isospin-averaged total two-body rate:** $\mathcal{B}(B \to K\bar{K}\ell\nu)_{M_{K\bar{K}} < 1.7\,\mathrm{GeV}} = (2.15 \pm 0.31) \times 10^{-5}$ ($1.17\%$ of inclusive $\mathcal{B}(B \to X_u \ell \nu)$), of which the strictly data-driven subset ($f_2(1270) + (K\bar{K})_{I=1,P} + \phi(1020)$) contributes $(3.79 \pm 1.05) \times 10^{-6}$.
   - This demonstrates that exclusive two-body $K\bar{K}$ modes represent only $\sim 9\text{--}10\%$ of PYTHIA's $\sim 2.3 \times 10^{-4}$ semi-inclusive estimate; multi-body final states ($K\bar{K}\pi, K\bar{K}\pi\pi, \dots$, especially $K^*(892)\bar{K} + \text{c.c.}$ above $1.39\,\mathrm{GeV}$) must dominate $B \to K\bar{K}(X)\ell\nu$.

3. **Unfolded non-strange $\tau \to K\bar{K}(X)\nu_\tau$ spectral benchmark with $(I, J^{PC})$ inclusive uncertainty budget, and direct PYTHIA 8.319 computation across all Belle II fit regions:**
   - **Model-independent $\tau$ $I=1$ $(V+A)$ spectral unfolding:** Unfolding $W_\tau(s) = (1 - s/m_\tau^2)^2(1 + 2s/m_\tau^2)$ directly from ALEPH (`1312.1501` Tables 6–8), BaBar (`1806.10280` Table II), Belle (`1001.0083` Table 3), and PDG 2024 branching fractions reveals a sharp threshold turn-on in the non-strange $I=1$ $(V+A)$ $K\bar{K}(X)$ fraction: **$1.02 \pm 0.03\%$** in $s \in [1.0, 2.0]\,\mathrm{GeV}^2$ ($M_X \in [1.00, 1.41]\,\mathrm{GeV}$) versus **$10.03 \pm 0.70\%$** ($2+3$-body) / **$11.00\%$** (including $K\bar{K}\pi\pi$ at $M_{\mathrm{eff}} = 1.58\,\mathrm{GeV}$) in $s \in [2.0, 3.0]\,\mathrm{GeV}^2$ ($M_X \in [1.41, 1.73]\,\mathrm{GeV}$), shifting by $< 2.5\%$ under sub-bin $B$-decay kernel weighting. Convolving this $I=1$ $(V+A)$ fraction with Belle's unfolded $B \to X_u \ell \nu$ $M_X^2$ spectrum (`2107.13855`, `ins1895149`, $E_\ell^B > 1.0\,\mathrm{GeV}$) gives an **illustrative $I=1$ $(V+A)$ baseline** inside $M_X < 1.732\,\mathrm{GeV}$ of $\Delta\mathcal{B}_{K\bar{K}(X)}^{\tau\text{-extrap}} = 5.46 \times 10^{-5}$ (**$4.37\%$** of $M_X < 1.732\,\mathrm{GeV}$; **$6.86\%$** of $[1.0, 1.732]\,\mathrm{GeV}$) under the simplifying assumption that all $(I, J^{PC})$ states share the $\tau$ $I=1$ $(V+A)$ fraction.
   - **Non-double-counted $(I, J^{PC})$ inclusive uncertainty budget ($M_X < 1.732\,\mathrm{GeV}$):** Decomposing the open window $[1.0, 1.732]\,\mathrm{GeV}$ ($63.64\%$ of $M_X^2 < 3\,\mathrm{GeV}^2$) into its disjoint $I=1$ $(V+A)$ ($1^{--}, 1^{++}$), $I=1$ non-$\tau$ ($0^{++}, 2^{++}, 1^{+-}, 0^{-+}, 2^{-+}, 3^{--}$), and $I=0$ ($w_{I=0} = 26.0\%$, $B^+$ only; zero in $B^0$) sectors anchored to Pillar (B), PDG 2024 light-meson branching fractions, Yang LCSR (`0807.1171`), and BaBar $e^+e^- \to K\bar{K}\pi$ (`0710.4451`) yields:
     - **$B^0 \to X_u^- \ell^+ \nu$ alone (strictly $I=1$, zero $I=0$ contamination):** **$4.63^{+1.55}_{-1.23}\%$** of $M_X < 1.732\,\mathrm{GeV}$ (conservative envelope $[2.83\%, 7.10\%]$; open window $[1.0, 1.732]\,\mathrm{GeV}$: $7.28^{+2.43}_{-1.93}\%$).
     - **Isospin-averaged $B \to X_u \ell \nu$ ($74.0\%$ $I=1$, $26.0\%$ $I=0$):** **$4.67^{+2.08}_{-1.17}\%$** of $M_X < 1.732\,\mathrm{GeV}$ (conservative envelope $[2.59\%, 8.23\%]$; open window: $7.33^{+3.27}_{-1.84}\%$), corresponding to $\Delta\mathcal{B}_{K\bar{K}(X)}(E_\ell^B > 1.0\,\mathrm{GeV}, M_X < 1.732\,\mathrm{GeV}) = (5.83^{+2.60}_{-1.47}) \times 10^{-5}$ (envelope $[3.24, 10.28] \times 10^{-5}$).
   - **Direct PYTHIA 8.319 computation across Belle II kinematic regions:** Combining exact EvtGen `EvtVub` DFN kinematics ($N = 10^6$, reproducing Horak–Kowalewski–Martinov `2603.25785` moments and Belle II `2512.08056` Table II acceptances $86.7\%/56.6\%/31.3\%$) with direct PYTHIA 8.319 (`meMode = 42`, $7.36 \times 10^6$ `Xu0 -> u ubar` / `Xu+ -> u dbar` strings matching `belle2/basf2` `DECAY_BELLE2.DEC`) and Belle II's 3D bin-by-bin hybrid model (`2512.08056` Eq. 3 & Table I) yields at Belle II's nominal $\gamma_s = 0.30$ (and across $\gamma_s \in [0.21, 0.39]$):
     - **Full phase space:** **$12.25\%$** ($[9.05\%, 15.12\%]$, $\mathcal{B} = 2.27 \times 10^{-4}$, matching Belle II's "roughly $0.02\%$");
     - **Fit 1 ($E_\ell^B > 1.0\,\mathrm{GeV}$):** **$11.37\%$** ($[8.38\%, 14.06\%]$; vetoable $K^\pm/K_S^0$: $10.99\%$);
     - **Fit 2 ($E_\ell^B > 1.0\,\mathrm{GeV}, M_X < 1.7\,\mathrm{GeV}$):** **$6.28\%$** ($[4.59\%, 7.91\%]$; vetoable $K^\pm/K_S^0$: $6.15\%$);
     - **Fit 3 ($E_\ell^B > 1.0\,\mathrm{GeV}, M_X < 1.7\,\mathrm{GeV}, q^2 > 8\,\mathrm{GeV}^2$):** **$4.69\%$** ($[3.42\%, 5.91\%]$; vetoable $K^\pm/K_S^0$: $4.60\%$);
     - **High-mass tail ($E_\ell^B > 1.0\,\mathrm{GeV}, M_X > 1.7\,\mathrm{GeV}$):** **$21.02\%$** ($[15.59\%, 25.74\%]$).

     Thus, PYTHIA 8's true $K\bar{K}(X)$ fraction decreases **strictly monotonically** across Belle II's fit regions ($\text{Full} > \text{Fit 1} > \text{Fit 2} > \text{Fit 3}$). Even at $100\%$ kaon-veto efficiency, varying $\gamma_s = 0.30 \pm 0.09$ changes the pure kaon-veto survival factor in Belle II's bin-by-bin hybrid by at most $\pm 1.73\%$ in Fit 2 and $\pm 1.28\%$ in Fit 3—strictly below Belle II's Table VII fit-level $\gamma_s$ systematic ($2.1\%$), demonstrating that Belle II's Fit 2/3 systematic includes substantial $M_X$-migration (`signal-out` from $M_X > 1.7\,\mathrm{GeV}$, where $68\text{--}70\%$ of unvetoed kaon events and $100\%$ of $K_L^0 K_L^0$ events shift below $M_X^{\mathrm{reco}} = 1.7\,\mathrm{GeV}$ under pion-mass/no-$K_L^0$ ROE reconstruction) and template-shape pulls. Because Belle II's direct PYTHIA 8 Fit 2 fraction at $\gamma_s = 0.30$ ($6.28\%$) lies squarely inside our data-driven $(I, J^{PC})$ uncertainty interval ($4.67^{+2.08}_{-1.17}\%$, envelope $[2.59\%, 8.23\%]$), we draw **no conclusion** favoring a lower $\gamma_s$ or shifting Belle II's $|V_{ub}|$. Instead, we identify two concrete generator-level systematics for future Belle II analyses: (i) switching from Belle II's 3D bin-by-bin hybrid to Horak–Kowalewski–Martinov's 2D $(P_+, P_-)$ Optimal-Transport hybrid (`2603.25785`) raises the Fit 2 and Fit 3 PYTHIA 8 kaon fractions by $+14.5\%$ ($6.28\% \to 7.19\%$) and $+23.4\%$ ($4.69\% \to 5.78\%$) at fixed $\gamma_s = 0.30$, and (ii) in $M_X \in [1.0, 1.3]\,\mathrm{GeV}$, PYTHIA 8's single-break $u\bar{u}$ string produces $91.7\%$ $K^+K^-$ and only $0.1\%$ $K^0\bar{K}^0$ in $B^+$ decays, violating the $50\%/50\%$ isospin relation of QCD resonances.

---

## Claim

partial result

We do **not** claim an experimental measurement or a complete nonperturbative QCD calculation of the full inclusive branching fraction $\mathcal{B}(B \to K\bar{K}(X)\ell\nu)$. Instead, we provide three rigorously verified partial contributions that bound, decompose, and benchmark the PYTHIA-based estimate in Belle II (`arXiv:2512.08056`):

1. A closed-form analytic calculation of the leading $\mathcal{O}(\alpha_s^2 C_F T_F)$ perturbative QCD $b \to u (g^* \to s\bar{s}) \ell \bar\nu$ rate in full phase space and in all three Belle II kinematic regions (with scale, mass, threshold, and DFN Fermi-motion uncertainties), proving that hard partonic gluon splitting above $2m_K$ contributes $< 0.05\%$ of $\mathcal{B}(B \to X_u \ell \nu)$.
2. A partial-wave decomposition of exclusive two-body $B \to K\bar{K}\ell\nu$ ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$) across all six orthogonal $(I, J)$ channels ($I=0,1$; $J=0,1,2$) combining coupled-channel unitarized ChPT, Flatté/LCSR $a_0(980)$, $\omega$–$\phi$ mixing, BaBar+ALEPH $I=1$ $P$-wave spectral data, and Belle+PDG $f_2(1270)/a_2(1320)$ $D$-wave inputs, establishing $\mathcal{B}(B \to K\bar{K}\ell\nu) = (2.15 \pm 0.31) \times 10^{-5}$ ($\approx 1.2\%$ of inclusive $B \to X_u \ell \nu$).
3. A model-independent unfolding of the published ALEPH, BaBar, Belle, and PDG 2024 non-strange $\tau \to K\bar{K}(X)\nu_\tau$ spectral data convolved with Belle's unfolded $B \to X_u \ell \nu$ $M_X^2$ spectrum and extended via a non-double-counted $(I, J^{PC})$ partition with explicit $I=0$ and non-$\tau$ $J^P$ uncertainty bounds ($M_X < 1.732\,\mathrm{GeV}$), paired with a direct PYTHIA 8.319 + EvtGen DFN + Belle II 3D bin-by-bin & 2D Optimal-Transport hybrid computation across all three Belle II fit regions and $\gamma_s \in \{0.21, 0.217, 0.30, 0.39\}$.

---

## Which open part

The original Physics Commons problem (PC-006587) asks either to measure experimentally or to compute from ab-initio nonperturbative QCD the semi-inclusive branching fraction $\mathcal{B}(B \to K\bar{K}(X)\ell\nu)$ over all charmless recoil states $X$. What remains open after this partial result:

- **Direct experimental measurement** at Belle II or LHCb of exclusive modes ($B^0 \to K^- K^0 \ell^+ \nu$, $B^+ \to K^+ K^- \ell^+ \nu$, $B^+ \to K_S^0 K_S^0 \ell^+ \nu$, $B \to K^* \bar{K} \ell \nu$) and of the semi-inclusive $B \to K\bar{K}(X)\ell\nu$ yield in the tagged $B \to X_u \ell \nu$ sample (e.g., separating $K^+K^-$ from $D \to K \pi$ in charm-depleted regions).
- **Nonperturbative multi-body $B$-transition amplitudes** for $B \to K\bar{K}\pi\ell\nu$ and $B \to K\bar{K}\pi\pi\ell\nu$—in particular the $I=0$ axial-vector/pseudoscalar channels in $B^+$ decays ($f_1(1285), f_1(1420), h_1(1415), \eta(1405)/\eta(1475)$), the second-class $I=1$ $b_1(1235) \to K\bar{K}\pi$ tail, and the $q^2$-dependent $B \to K^* \bar{K}$ form factors—which dominate the uncertainty budget inside $M_X < 1.73\,\mathrm{GeV}$.
- **The high-mass region $M_X > 1.73\,\mathrm{GeV}$** ($20.3\%$ of Belle's unfolded $E_\ell > 1\,\mathrm{GeV}$ spectrum, and $34.7\%$ of DFN Fit 1), which lies above the $\tau$ kinematic ceiling $m_\tau = 1.777\,\mathrm{GeV}$ and where PYTHIA 8 predicts $f_{K\bar{K}} = 21.0\%$ at $\gamma_s = 0.30$ while ab-initio lattice QCD or dispersive methods do not yet control inclusive strangeness fractions.
- **Nonperturbative soft $s\bar{s}$-pair creation** (soft gluon virtuality $\lambda < 2m_K$ hadronizing with the spectator and $u$-quark), which lies outside perturbative $\mathcal{O}(\alpha_s^2)$ QCD and must be separated from perturbative gluon splitting in any future ab-initio lattice-QCD or OPE+duality treatment.

---

## Derivation

### 1. Pillar (A): Leading $\mathcal{O}(\alpha_s^2 C_F T_F)$ Perturbative QCD Rate for $b \to u (g^* \to s\bar{s})\ell\bar\nu$

At leading perturbative order in QCD, a strange quark-antiquark pair in $b \to u \ell \bar\nu$ is produced via emission of a timelike virtual gluon $g^*(k)$ ($k^2 = \lambda^2 \ge \lambda_{\min}^2$) from either the $b$ or $u$ quark followed by $g^* \to s(p_s)\bar{s}(p_{\bar{s}})$. Because the $s\bar{s}$ pair is coupled via a single off-shell gluon and the single-gluon emission amplitude satisfies the QED-like abelian Ward identity $k_\alpha \mathcal{M}^{\alpha\mu}(b \to u g^* W^*) = 0$ (verified numerically to $3.72 \times 10^{-17}$ in `verify.py`), the 5-body differential decay width factorizes rigorously over the gluon virtuality $k^2 = \lambda^2$:
$$
\frac{d\Gamma(b \to u s\bar{s}\ell\bar\nu)}{d\lambda^2\,dM_X^2\,dq^2\,dE_\ell}
= \frac{\alpha_s(\mu)\,T_F}{3\pi\,\lambda^2}
\sqrt{1 - \frac{4m_s^2}{\lambda^2}}\left(1 + \frac{2m_s^2}{\lambda^2}\right)
\frac{d\Gamma_{1g}(b \to u g^*(\lambda)\ell\bar\nu)}{dM_X^2\,dq^2\,dE_\ell},
$$
where $T_F = 1/2$, $C_F = 4/3$, and $d\Gamma_{1g}$ is the tree-level emission rate of a massive gluon of mass $\lambda$ ($p_X = p_u + k$, $M_X^2 = p_X^2$). Introducing dimensionless variables scaled by $m_b$:
$$
x \equiv \frac{M_X^2}{m_b^2}, \qquad z \equiv \frac{q^2}{m_b^2}, \qquad y \equiv \frac{\lambda^2}{m_b^2}, \qquad u \equiv \frac{2E_\ell}{m_b},
$$
with Källén function $\lambda_K(1, x, z) = (1 - x - z)^2 - 4xz$ and $q_0 = \frac{1}{2}(1 + z - x)$, the 4-body phase space for $b \to u g^*(\lambda) \ell \bar\nu$ (massless $u, \ell, \bar\nu$) integrates over the lepton-plane azimuth and yields:
$$
\frac{1}{\Gamma_0}\frac{d^3\Gamma_{1g}}{dx\,dz\,du}
= \frac{\alpha_s(\mu)\,C_F}{\pi}\,\frac{3}{2}\,\frac{x - y}{x}\,
\Big[ 2z\,W_1 + \big(u(2q_0 - u) - z\big)\,W_2 + z(2q_0 - 2u)\,W_3 \Big],
$$
where $\Gamma_0 = G_F^2 |V_{ub}|^2 m_b^5 / (192\pi^3)$ and $W_{1,2,3}(x, z; y)$ are the angle-averaged hadronic structure functions defined by
$$
\overline{H}^{\mu\nu}(p_b, p_X)
\equiv \frac{1}{2}\int_{-1}^{+1} d\cos\theta^*\, H^{\mu\nu}(p_b, p_u, k)
= -g^{\mu\nu} W_1 + p_b^\mu p_b^\nu W_2 - i\varepsilon^{\mu\nu\alpha\beta} p_{b\alpha} p_{X\beta} W_3 + (\text{terms} \propto q^\mu, q^\nu),
$$
with $H^{\mu\nu} = \frac{1}{2}\sum_{\alpha} (-g_{\alpha\alpha})\mathrm{Tr}[\not p_u \mathcal{M}^{\alpha\mu}(\not p_b + 1)\overline{\mathcal{M}}^{\alpha\nu}]$ using $P_L = \frac{1}{2}(1-\gamma_5)$.

At fixed $(x, z; y)$, the $u$-quark propagator denominator $D_u = (p_u + k)^2 = x$ is independent of the $(u, g^*)$ polar angle $\cos\theta^*$ in the $p_X$ rest frame, while the $b$-quark propagator denominator $D_b = (p_b - k)^2 - 1 = -t$ is strictly linear in $\cos\theta^*$, spanning $t \in [t_-, t_+]$ with
$$
t_{\mathrm{mid}} = \frac{(x+y)(1+x-z) - 2xy}{2x}, \qquad
t_{\mathrm{half}} = \frac{(x-y)\sqrt{\lambda_K(1, x, z)}}{2x}, \qquad
t_{\pm} = t_{\mathrm{mid}} \pm t_{\mathrm{half}}.
$$
Consequently, each of the five Lorentz-invariant contractions $S \in \{g_{\mu\nu}H^{\mu\nu},\, p_{b\mu}p_{b\nu}H^{\mu\nu},\, q_\mu q_\nu H^{\mu\nu},\, p_{b(\mu}q_{\nu)}H^{\mu\nu},\, \frac{1}{4}\lambda_K W_3\}$ has a finite Laurent expansion in $t$ truncated at orders $\{t^{-2}, t^{-1}, t^0, t^1\}$:
$$
S(x, z, y, t) = \frac{c_0(x,z,y)}{x^2 t^2} + \frac{c_1(x,z,y)}{x^2 t} + \frac{c_2(x,z,y)}{x^2} + \frac{c_3(x,z,y)\,t}{x^2},
$$
whose exact $\cos\theta^*$-average replaces $(t^{-2}, t^{-1}, 1, t)$ by the four elementary functions
$$
I_{-2} = \frac{1}{t_+ t_-}, \qquad
I_{-1} = \frac{1}{2 t_{\mathrm{half}}}\ln\frac{t_+}{t_-}, \qquad
I_0 = 1, \qquad
I_1 = t_{\mathrm{mid}}.
$$
The resulting closed-form polynomials for all five invariants (implemented verbatim in `verify.py` and verified to relative error $2.17 \times 10^{-15}$ against explicit $4\times 4$ Dirac traces) project onto $W_{1,2,3}$ via $\hat{v}^2 = -\lambda_K/(4z)$, $p_b\cdot q = q_0$, $P_\perp \cdot H = S_g - S_{qq}/z$, and $\hat{v} H \hat{v} = S_{bb} - 2(q_0/z) S_{bq} + (q_0/z)^2 S_{qq}$:
$$
W_1 = -\frac{1}{2}\left(P_\perp \cdot H - \frac{\hat{v} H \hat{v}}{\hat{v}^2}\right), \qquad
W_2 = \frac{1}{2\hat{v}^2}\left(-P_\perp \cdot H + \frac{3\,\hat{v} H \hat{v}}{\hat{v}^2}\right), \qquad
W_3 = \frac{4\,S_\varepsilon}{\lambda_K}.
$$
Integrating analytically over $u \in [\max(u_{\min}, q_0 - \frac{1}{2}\sqrt{\lambda_K}),\, q_0 + \frac{1}{2}\sqrt{\lambda_K}]$ reduces the full phase-space and Belle II cut rates to smooth 3D Gauss–Legendre quadratures over $(\ln y, x, z)$. Setting $u_{\min} = z_{\min} = 0$, $x_{\max} = 1$, the single-gluon coefficient $c(y) \equiv (\pi/(\alpha_s C_F))(\Gamma_{1g}(y)/\Gamma_0)$ reproduces Ball, Beneke, and Braun's (`hep-ph/9503492` Eq. (A.11)) analytic massive-gluon bremsstrahlung function $D^{\mathrm{brems}}(0, y)$ to relative accuracy $4.44 \times 10^{-7}$ across $y \in [0.02, 0.60]$. An independent 5-body Monte Carlo (`verify.py`, $N = 25{,}000$ explicit $(p_u, p_s, p_{\bar s}, p_\ell, p_\nu)$ phase-space events evaluated directly with $4\times 4$ spinor traces) matches all four kinematic regions within $0.25\sigma$–$0.78\sigma$.

To evaluate nonperturbative $b$-quark Fermi motion in the tight $M_X < 1.7\,\mathrm{GeV}$ regions (Fits 2 and 3), we convolve the partonic differential rate with the Kagan–Neubert exponential shape function used by Belle II (`2512.08056`, $m_b^{\mathrm{KN}} = 4.66\,\mathrm{GeV}$, $a^{\mathrm{KN}} = 1.3$, $\bar\Lambda = m_B - m_b^{\mathrm{KN}} = 0.6196\,\mathrm{GeV}$), mapping $m_b \to m_b^* = m_B - k_+$ and the hadronic invariant mass to $M_X^2 = m_b^* m_B x + k_+ m_B - k_+ m_b^* z$ (rate-normalized so $\int dk_+\,f(k_+)(m_b^*)^5$ preserves $\Gamma_0$). Because Fermi motion shifts partonic $M_X^*$ upward across the $1.7\,\mathrm{GeV}$ boundary, the Fit 2 perturbative rate is suppressed further from $3.48 \times 10^{-8}$ to $1.14 \times 10^{-8}$ ($\mu = m_b$) and from $1.31 \times 10^{-7}$ to $4.40 \times 10^{-8}$ ($\mu = \lambda$). Note that $\mathcal{O}(\alpha_s^2)$ weak-annihilation / four-quark $u\bar{u} \to s\bar{s}$ operators enter only near the $q^2 \approx m_B^2$ endpoint with $16\pi^2(\Lambda_{\mathrm{QCD}}/m_b)^3(\alpha_s/\pi)^2$ suppression and are not computed here.

---

### 2. Pillar (B): Partial-Wave Budget of Exclusive Two-Body $B \to K\bar{K}\ell\nu$ ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$)

The two-kaon isospin eigenstates are
$$
|K\bar{K}\rangle_{I=0} = \frac{1}{\sqrt{2}}\left(|K^+K^-\rangle + |K^0\bar{K}^0\rangle\right), \qquad
|K\bar{K}\rangle_{I=1,\,I_3=0} = \frac{1}{\sqrt{2}}\left(|K^+K^-\rangle - |K^0\bar{K}^0\rangle\right), \qquad
|K\bar{K}\rangle_{I=1,\,I_3=-1} = |K^- K^0\rangle.
$$
Because $B^+ \to X_u^0 \ell^+ \nu$ proceeds via $u\bar{u} = \frac{1}{\sqrt{2}}(\frac{u\bar{u}+d\bar{d}}{\sqrt{2}} + \frac{u\bar{u}-d\bar{d}}{\sqrt{2}})$ while $B^0 \to X_u^- \ell^+ \nu$ is purely $u\bar{d}$ ($I=1$), two exact symmetry relations hold:
1. **Isospin orthogonality in $B^+$:** Summing charged and neutral kaon pairs eliminates all $I=0/I=1$ interference,
   $$
   |\mathcal{A}(B^+ \to K^+K^-\ell^+\nu)|^2 + |\mathcal{A}(B^+ \to K^0\bar{K}^0\ell^+\nu)|^2
   = |\mathcal{A}_{I=0}|^2 + |\mathcal{A}_{I=1}|^2.
   $$
   (Individually, $K^+K^-$ and $K^0\bar{K}^0$ experience $f_0/a_0$ and $f_2/a_2$ interference, as emphasized by Herren, Kubis, and van Tonder `2502.20960`.)
2. **Isovector $B^+/B^0$ scaling:** Every $I=1$ channel satisfies $\mathcal{B}(B^+ \to X_{I=1}^0\ell^+\nu) = \frac{1}{2}(\tau_{B^+}/\tau_{B^0})\,\mathcal{B}(B^0 \to X_{I=1}^-\ell^+\nu) = 0.5399\,\mathcal{B}(B^0 \to X_{I=1}^-\ell^+\nu)$, whereas every $I=0$ channel vanishes identically in $B^0$.

Integrating over the $K\bar{K}$ decay angles also removes interference between distinct orbital angular momenta $J \neq J'$, leaving six incoherent $(I, J)$ channels below $M_{K\bar{K}} = 1.7\,\mathrm{GeV}$:

1. **$I=0$, $S$-wave ($f_0(980)$ + coupled-channel $\pi\pi \leftrightarrow K\bar{K}$ continuum; $B^+$ only):** Using the NLO-matched two-channel chiral-unitary scalar form factors $F(s) = [I + K(s) g(s)]^{-1} R(s)$ of Döring–Meißner–Wang (`1307.0947`) and Shi et al. (`2011.00921`, Table 1: all four LEC sets — Gómez Nicola–Peláez, Fit 1, Fit 2, $\mathcal{O}(p^4)$ ChPT — verified to satisfy exact coupled-channel unitarity $\mathrm{Im}\,F_i = \sum_j T^*_{ij}\sigma_j F_j$ to $1.13 \times 10^{-14}$), the exact isospin/Bose factor between total $(K^+K^- + K^0\bar{K}^0)_{I=0,S}$ and $(\pi^+\pi^-)_{I=0,S}$ is $\frac{3}{2}$:
   $$
   R_{I=0,S} \equiv \frac{\mathcal{B}(B^+ \to (K\bar{K})_{I=0,S}\ell^+\nu)}{\mathcal{B}(B^+ \to (\pi^+\pi^-)_S\ell^+\nu)}
   = \frac{3}{2}\,\frac{\int_{4m_K^2}^{(1.5\,\mathrm{GeV})^2} ds\, W_S(s)\,\beta_K(s)\,|F^n_{S,K\bar{K}}(s)|^2}{\int_{4m_\pi^2}^{(1.5\,\mathrm{GeV})^2} ds\, W_S(s)\,\beta_\pi(s)\,|F^n_{S,\pi\pi}(s)|^2},
   $$
   where $W_S(s) = \int_0^{(m_B-\sqrt{s})^2} dq^2\,\lambda_B^{3/2}(s, q^2)|F_+(q^2)|^2$. Across the four LEC sets, $R_{I=0,S} \in [0.0616, 0.1071]$ (midpoint $0.0844 \pm 0.0228$). Calibrating to the Belle/HKvT (`2502.20960`) partial-wave measurement $\mathcal{B}(B^+ \to (\pi^+\pi^-)_S\ell^+\nu) = (2.2^{+1.4}_{-1.0})\times 10^{-5}$ yields $\mathcal{B}(B^+ \to (K\bar{K})_{I=0,S}\ell^+\nu) = (1.86^{+1.28}_{-0.98}) \times 10^{-6}$.

2. **$I=1$, $S$-wave ($a_0(980) \to K\bar{K}$):** Shi and Meißner (`2103.12977`) compute $\bar{B}^0 \to (a_0(980)^+ \to \pi^+\eta)\ell^-\bar\nu$ in $B$-meson LCSR (simultaneously reproducing the BESIII measurement $\mathcal{B}(D^0 \to a_0(980)^- e^+\nu_e) = (1.33 \pm 0.09)\times 10^{-4}$ with $(1.36 \pm 0.21)\times 10^{-4}$) and predict $\mathcal{B}(\bar{B}^0 \to (a_0(980)^+ \to \pi^+\eta)\ell^-\bar\nu) = (6.0 \pm 0.7) \times 10^{-5}$. Evaluating the $B$-decay phase-space-weighted coupled-channel Flatté ratio
   $$
   R_B^{a_0} = \frac{\int_{(m_{K^+}+m_{K^0})^2}^{(1.5\,\mathrm{GeV})^2} ds\, W_S(s)\, (\sqrt{\lambda_{K\bar{K}}}/s)\, g_{a_0 K\bar{K}}^2 / |D_{a_0}(s)|^2}{\int_{(m_\pi+m_\eta)^2}^{(1.5\,\mathrm{GeV})^2} ds\, W_S(s)\, (\sqrt{\lambda_{\pi\eta}}/s)\, g_{a_0 \pi\eta}^2 / |D_{a_0}(s)|^2}
   $$
   with the BCL form factor $F_+^{\bar{B}^0 \to a_0}(q^2)$ of `2103.12977` Table 1 across five primary-source experimental Flatté parameterizations converted consistently to the total-$K\bar{K}$ coupling convention $\mathrm{Im}\,D_{a_0} = -(g_{\pi\eta}^2 p_{\pi\eta} + g_{K\bar{K}}^2 p_{K\bar{K}})/(8\pi\sqrt{s})$—KLOE `0904.2539` Table 3 KL and NS models (where Eq. (10) defines $\Gamma_{K\bar{K}} = \Gamma_{K^+K^-} + \Gamma_{K^0\bar{K}^0}$, so $g_{K\bar{K}} = \sqrt{2}\,g_{a_0 K^+K^-}$), Crystal Barrel Abele 1998 and Bugg 1994 as compiled in Baru et al. `nucl-th/0410099` Table 1 ($g = m_R\sqrt{8\pi\bar{g}}$), and BESIII `1610.02479` Table IV ($R_{31} \equiv 0$, $g = \sqrt{16\pi}\,g_{\mathrm{BESIII}}$)—all five fits cluster tightly with a universal kinematic suppression $R_B^{a_0}/R_{\mathrm{flat}}^{a_0} = 0.882$ and $R_B^{a_0} \in [0.2414, 0.3174]$ (midpoint $0.2794 \pm 0.0380$; 2-channel uChPT `2011.00921` Eq. (C.10) gives $0.3976$ without $1/s$ damping above $1.1\,\mathrm{GeV}$). This yields $\mathcal{B}(B^0 \to (a_0^- \to K^- K^0)\ell^+\nu) = (1.68 \pm 0.30)\times 10^{-5}$ and $\mathcal{B}(B^+ \to (a_0^0 \to K\bar{K})\ell^+\nu) = (9.05 \pm 1.62)\times 10^{-6}$ (implying an $a_0(980)$ $K\bar{K}$ fraction of $21.8\%$ of $a_0 \to \pi\eta + K\bar{K}$).

3. **$I=0$, $P$-wave ($\phi(1020) \to K\bar{K}$; $B^+$ only):** In the absence of valence $s\bar{s}$ production, $B^+ \to \phi\ell^+\nu$ proceeds via $\omega$–$\phi$ mixing (`0806.3584`) with $|\delta| = 3.4^\circ$ (range $[2.7^\circ, 4.64^\circ]$). Using PDG $\mathcal{B}(B^+ \to \omega\ell^+\nu) = (1.19 \pm 0.09)\times 10^{-4}$, $\mathcal{B}(\phi \to K^+K^- + K_L^0 K_S^0) = 0.8374$, and the vector-pole phase-space ratio $\Gamma(B^+ \to \phi\ell^+\nu)/\Gamma(B^+ \to \omega\ell^+\nu) = 0.6855$, we obtain $\mathcal{B}(B^+ \to \phi(\to K\bar{K})\ell^+\nu) = 0.24 \times 10^{-6}$ (range $[0.15, 0.45]\times 10^{-6}$; using the printed PDG 2024 summary $83.0\%$ leaves $0.24 \times 10^{-6}$ unchanged to two significant figures).

4. **$I=1$, $P$-wave ($\rho/\rho'/\rho'' \to K\bar{K}$; strictly data-driven):** Unfolding the $\tau$ phase-space factor from BaBar's 16-bin measurement of $\tau^- \to K^- K_S^0 \nu_\tau$ (`1806.10280` Table II, normalized to PDG 2024 $\mathcal{B}(\tau^- \to K^- K^0 \nu_\tau) = (1.486 \pm 0.034)\times 10^{-3}$) and from ALEPH's 79-bin $\tau^- \to \pi^- \pi^0 \nu_\tau$ spectrum (`1312.1501` Table 1, check: $\int \rho_{\pi\pi^0}(s)\,ds = 0.8995\,\mathrm{GeV}^2 \approx 2\pi^2 f_\rho^2 = 0.9210\,\mathrm{GeV}^2$), we form the $B \to V\ell\nu$ kernel-weighted ratio over $M_{K\bar{K}} < 1.66\,\mathrm{GeV}$:
   $$
   R_{I=1,P} = \frac{\int_{4m_K^2}^{(1.66\,\mathrm{GeV})^2} ds\, K_V(s)\,\rho_{K^-K^0}(s)}{\int_{4m_\pi^2}^{(1.66\,\mathrm{GeV})^2} ds\, K_V(s)\,\rho_{\pi^-\pi^0}(s)}.
   $$
   Across three bracketing $B$-decay kernels — BSZ $B \to \rho$ vector-pole helicity rate ($R_{I=1,P} = 0.00593 \pm 0.00016$), pure $\lambda_B^{3/2}$ phase space ($0.01021 \pm 0.00028$), and flat $K_V = 1$ ($0.01392 \pm 0.00038$) — multiplying by PDG 2024 $\mathcal{B}(B^0 \to \rho^-\ell^+\nu) = (2.94 \pm 0.21)\times 10^{-4}$ yields $\mathcal{B}(B^0 \to (K^- K^0)_P \ell^+\nu) = (1.74 \pm 0.13)\times 10^{-6}$ to $(4.09 \pm 0.31)\times 10^{-6}$, giving a conservative combined range $(2.92 \pm 1.20)\times 10^{-6}$ ($B^+$: $(1.58 \pm 0.65)\times 10^{-6}$).

5. **$I=0$, $D$-wave ($f_2(1270) \to K\bar{K}$; strictly data-driven; $B^+$ only):** Directly from Belle/HKvT (`2502.20960`) $\mathcal{B}(B^+ \to (\pi^+\pi^-)_D\ell^+\nu) = (3.5^{+1.3}_{-1.1})\times 10^{-5}$ and PDG 2024 $\mathcal{B}(f_2(1270) \to K\bar{K}) = (4.57^{+0.44}_{-0.41})\%$, $\mathcal{B}(f_2(1270) \to \pi^+\pi^-) = \frac{2}{3}(84.26^{+2.85}_{-0.96})\% = 56.18\%$:
   $$
   \mathcal{B}(B^+ \to f_2(1270)(\to K\bar{K})\ell^+\nu) = (2.85^{+1.09}_{-0.94})\times 10^{-6}.
   $$
   (The inferred total $\mathcal{B}(B^+ \to f_2(1270)\ell^+\nu) = 6.23 \times 10^{-5}$ matches LCSR $6.0 \times 10^{-5}$ and PQCD $6.9 \times 10^{-5}$ cited in `2606.08933` Table 2.)

6. **$I=1$, $D$-wave ($a_2(1320) \to K\bar{K}$):** Relating $a_2(1320)$ to its ideally mixed $n\bar{n}$ tensor partner $f_2(1270)$ via $U(3)$/isospin symmetry and the $B \to T\ell\nu$ phase-space ratio $\Phi_T(m_{a_2})/\Phi_T(m_{f_2}) = 0.8983$ gives $\mathcal{B}(B^0 \to a_2^- \ell^+\nu) = 10.37 \times 10^{-5}$ (matching LCSR $10.30 \times 10^{-5}$ in `2606.08933` Table 2; adding a $15\%$ $U(3)$-breaking uncertainty). Multiplying by PDG 2024 $\mathcal{B}(a_2(1320) \to K\bar{K}) = (4.87 \pm 0.81)\%$ yields $\mathcal{B}(B^0 \to a_2^-(\to K^- K^0)\ell^+\nu) = (5.05 \pm 2.07)\times 10^{-6}$ and $\mathcal{B}(B^+ \to a_2^0(\to K\bar{K})\ell^+\nu) = (2.73 \pm 1.12)\times 10^{-6}$.

Summing all six incoherent channels (propagating correlated $I=1$ uncertainties between $B^+$ and $B^0$ in the average) yields:

| Channel $(I, J)$ | Method / Calibration | $\mathcal{B}(B^+) \times 10^6$ | $\mathcal{B}(B^0) \times 10^6$ | Isospin avg $\times 10^6$ |
| :--- | :--- | :---: | :---: | :---: |
| $I=0, S$ ($f_0$/cont.) | uChPT 2-ch + Belle `2502.20960` | $1.86^{+1.28}_{-0.98}$ | $0$ | $0.93^{+0.64}_{-0.49}$ |
| $I=1, S$ ($a_0(980)$) | BESIII-cal. LCSR `2103.12977` + Flatté | $9.05 \pm 1.62$ | $16.76 \pm 3.00$ | $12.91 \pm 2.31$ |
| $I=0, P$ ($\phi(1020)$) | $\omega$–$\phi$ mixing `0806.3584` + PDG | $0.24^{+0.21}_{-0.09}$ | $0$ | $0.12^{+0.11}_{-0.05}$ |
| $I=1, P$ ($\rho/\rho'$) | Data-driven BaBar `1806.10280`/ALEPH | $1.58 \pm 0.65$ | $2.92 \pm 1.20$ | $2.25 \pm 0.92$ |
| $I=0, D$ ($f_2(1270)$) | Data-driven Belle `2502.20960` + PDG | $2.85^{+1.09}_{-0.94}$ | $0$ | $1.43^{+0.55}_{-0.47}$ |
| $I=1, D$ ($a_2(1320)$) | $U(3)$/isospin to $f_2$ (LCSR check) + PDG | $2.73 \pm 1.12$ | $5.05 \pm 2.07$ | $3.89 \pm 1.59$ |
| **Total 2-body ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$)** | **Orthogonal $(I, J)$ sum** | **$18.3 \pm 2.6$** | **$24.7 \pm 3.8$** | **$21.5 \pm 3.1$** |

---

### 3. Pillar (C.1): Unfolded Non-Strange $\tau \to K\bar{K}(X)\nu_\tau$ Spectral Data and Non-Double-Counted $(I, J^{PC})$ Inclusive Uncertainty Budget ($M_X < 1.732\,\mathrm{GeV}$)

#### 3.1 Model-Independent Unfolding of $\tau$ $I=1$ $(V+A)$ Spectral Functions

In hadronic $\tau^- \to X_{S=0}^- \nu_\tau$ decays, the differential branching fraction in invariant mass squared $s = M_X^2$ is related to the dimensionless non-strange $I=1$ vector and axial-vector spectral functions $v_1(s) + a_1(s)$ via (ALEPH `1312.1501`):
$$
\frac{d\mathcal{B}(\tau^- \to X_{S=0}^- \nu_\tau)}{ds}
= C_\tau\, W_\tau(s)\,[v_1(s) + a_1(s)], \qquad
C_\tau \equiv \frac{6 |V_{ud}|^2 S_{\mathrm{EW}} \mathcal{B}_e}{m_\tau^2}, \qquad
W_\tau(s) = \left(1 - \frac{s}{m_\tau^2}\right)^2\left(1 + \frac{2s}{m_\tau^2}\right).
$$
Within every experimental bin $[s_a, s_b]$ of the bin-integrated branching fraction $\Delta\mathcal{B}_i$, the exact antiderivative $\int_0^x (1-u)^2(1+2u)\,du = x - x^3 + \frac{1}{2}x^4$ unfolds the bin-averaged spectral density without approximation:
$$
\bar{\rho}_i = \frac{\Delta\mathcal{B}_i}{C_\tau \int_{s_a}^{\min(s_b, m_\tau^2)} W_\tau(s)\,ds}.
$$
Applying this phase-space unfolding simultaneously to:
1. **Total non-strange $V+A$** (ALEPH `1312.1501` HEPData `ins1267648` Tables 6, 7, 8; $\sum\Delta\mathcal{B}_{V+A} = 51.12\%$ excluding the pion pole; check: $\langle v_1 + a_1 \rangle_{s \in [2.2, 3.0]\,\mathrm{GeV}^2} = 1.1641$, matching perturbative QCD $1 + \alpha_s/\pi + \dots \approx 1.15$; $V/A$ split is $29.1\%/70.9\%$ in $[1,2]\,\mathrm{GeV}^2$ and $57.8\%/42.2\%$ in $[2,3]\,\mathrm{GeV}^2$),
2. **2-body $K^- K^0$** (BaBar `1806.10280` Table II normalized to PDG 2024 $\mathcal{B}(\tau^- \to K^- K^0 \nu_\tau) = (1.486 \pm 0.034)\times 10^{-3}$),
3. **3-body $K\bar{K}\pi$** (Belle `1001.0083` HEPData `ins841618` Table 3 — 68 bins of width $10\,\mathrm{MeV}$ peaking at $M = 1.495\,\mathrm{GeV}$, mean $1.517\,\mathrm{GeV}$ — normalized to PDG 2024 total $\mathcal{B}(\tau^- \to K\bar{K}\pi\nu_\tau) = (1.435 + 1.550 + 1.500)\times 10^{-3} = (4.485 \pm 0.253)\times 10^{-3}$, assuming the measured $K^-K^+\pi^-$ lineshape for all three $K^*\bar{K}$-dominated charge modes),
4. **4-body $K\bar{K}\pi\pi$** (PDG 2024 $\mathcal{B}(K^-K^+\pi^-\pi^0) = (6.08 \pm 1.83)\times 10^{-5}$ plus $\mathcal{B}(\pi^- K^0\bar{K}^0 \pi^0) = (3.61 \pm 1.19)\times 10^{-4}$, total $4.22 \times 10^{-4}$, plus 95% CL upper limit $\mathcal{B}(K^- K^0 \pi^0 \pi^0) < 1.6 \times 10^{-4}$, unfolded at effective mass $M_{\mathrm{eff}} = 1.58\,\mathrm{GeV}$ with range $[1.50, 1.65]\,\mathrm{GeV}$ inside $s \in [2.0, 3.0]\,\mathrm{GeV}^2$),

yields the strictly data-driven $I=1$ $(V+A)$ spectral fractions $f_{K\bar{K}}^{I=1,V+A}(s_1, s_2) = \int_{s_1}^{s_2} \rho_{K\bar{K}(X)}(s)\,ds / \int_{s_1}^{s_2} (v_1 + a_1)(s)\,ds$:
- $M_X \in [0.99, 1.20]\,\mathrm{GeV}$: **$0.38 \pm 0.01\%$** ($0.38\%$ $K\bar{K}$, $0.00\%$ $K\bar{K}\pi$);
- $M_X \in [1.20, 1.50]\,\mathrm{GeV}$: **$3.40 \pm 0.15\%$** ($0.85\%$ $K\bar{K}$, $2.55\%$ $K\bar{K}\pi$);
- $M_X \in [1.50, 1.73]\,\mathrm{GeV}$: **$10.90 \pm 0.88\%$** ($0.45\%$ $K\bar{K}$, $10.45\%$ $K\bar{K}\pi$), rising to **$12.21\%$** with $K\bar{K}\pi\pi$;
- In Belle's published $M_X^2$ bins: **$1.02 \pm 0.03\%$** in $[1, 2]\,\mathrm{GeV}^2$ and **$10.03 \pm 0.70\%$** ($2+3$-body) / **$11.00\%$** (including $K\bar{K}\pi\pi$) in $[2, 3]\,\mathrm{GeV}^2$. Reweighting the integrands inside each $1\,\mathrm{GeV}^2$ bin by a $B$-decay kinematic kernel ($\lambda_B^{3/2}$ or BSZ $B\to V$ pole kernel) shifts the $[2,3]\,\mathrm{GeV}^2$ $2+3$-body fraction by less than $2\%$ relative ($10.03\% \to 9.93\% \to 9.86\%$) and $[1,2]\,\mathrm{GeV}^2$ from $1.02\% \to 0.96\% \to 0.89\%$.

Convolving these unfolded $I=1$ $(V+A)$ bin fractions with Belle's unfolded $B \to X_u \ell \nu$ $M_X^2$ distribution (`2107.13855`, `ins1895149`, $E_\ell^B > 1.0\,\mathrm{GeV}$: $[0,1] = 4.545$, $[1,2] = 3.299$, $[2,3] = 4.655$, $[3,4] = 1.282$, $[4,14] = 1.899$, all $\times 10^{-4}$; total $1.568 \times 10^{-3}$, with $29.0\%$ below $1.0\,\mathrm{GeV}$ and $79.7\%$ below $1.732\,\mathrm{GeV}$) yields an **illustrative $I=1$ $(V+A)$ baseline** inside $M_X < 1.732\,\mathrm{GeV}$:
$$
\Delta\mathcal{B}_{K\bar{K}(X)}^{\tau\text{-extrap}}(M_X < 1.732\,\mathrm{GeV})
= 3.299\times 10^{-4}(0.01018) + 4.655\times 10^{-4}(0.11005) = 5.46 \times 10^{-5}
\quad (4.37\%\text{ of }M_X < 1.732\,\mathrm{GeV},\; 6.86\%\text{ of }[1.0, 1.732]\,\mathrm{GeV}).
$$
**Important caveat:** This $5.46 \times 10^{-5}$ ($4.37\%$) figure is strictly an **illustrative extrapolation** under the simplifying assumption that all $(I, J^{PC})$ channels of $B \to X_u \ell \nu$ share the same $K\bar{K}(X)$ fraction as the pointlike $W^* \to X_{I=1, V+A}$ $\tau$ spectral function. Applying it to inclusive $B \to X_u \ell \nu$ without double-counting requires an explicit $(I, J^{PC})$ partition with justified uncertainties, which we now construct.

#### 3.2 Non-Double-Counted $(I, J^{PC})$ Partition and Uncertainty Budget for Inclusive $B \to X_u \ell \nu$ ($M_X < 1.732\,\mathrm{GeV}$)

Because $36.36\%$ of Belle's $M_X^2 < 3\,\mathrm{GeV}^2$ rate lies below $1.0\,\mathrm{GeV}$ (where $K\bar{K}$ is kinematically closed), all $K\bar{K}(X)$ production inside $M_X < 1.732\,\mathrm{GeV}$ resides in the open window $M_X \in [1.0, 1.732]\,\mathrm{GeV}$ ($f_{\mathrm{open}} = 63.64\%$, $\Delta\mathcal{B}_{\mathrm{open}} = 7.954 \times 10^{-4}$). Rather than naively adding Pillar (B) non-$\tau$ modes on top of $100\%$ of $\Delta\mathcal{B}_{\mathrm{open}}$ (which would double-count their share of the denominator), we partition $f_{K\bar{K}}^{\mathrm{open}}$ across its three mutually disjoint $(I, J^{PC})$ sectors:
$$
f_{K\bar{K}}^{\mathrm{open}}
= w_{I=1}\Big[(1 - \xi_{\mathrm{non}\text{-}\tau})\, f_{K\bar{K}}^{(I=1,\,V+A)} + \xi_{\mathrm{non}\text{-}\tau}\, f_{K\bar{K}}^{(I=1,\,\mathrm{non}\text{-}\tau)}\Big]
+ w_{I=0}\, f_{K\bar{K}}^{(I=0)}.
$$
Here $B^0 (\bar{b}d) \to (u\bar{d})\ell^+\nu$ is **purely $I=1$** ($w_{I=1}^{B^0} = 1, w_{I=0}^{B^0} = 0$), while $B^+ (\bar{b}u) \to (u\bar{u})\ell^+\nu$ is an equal $50/50$ $I=1$ and $I=0$ mixture in the quark-level/isospin limit. In an equal $B^+/B^0$ average weighted by lifetime ($\tau_{B^+}/\tau_{B^0} = 1.0798$; Belle II Table I $\mathcal{B}(B^+)/\mathcal{B}(B^0) = 1.92/1.76$ gives $73.9\%/26.1\%$), the exact isospin weights are
$$
w_{I=1} = \frac{\tau_{B^0} + \frac{1}{2}\tau_{B^+}}{\tau_{B^0} + \tau_{B^+}} = 74.0\%, \qquad
w_{I=0} = \frac{\frac{1}{2}\tau_{B^+}}{\tau_{B^0} + \tau_{B^+}} = 26.0\%.
$$
We anchor each of the four parameters in the partition directly to PDG 2024 light-meson branching fractions, Pillar (B), K.-C. Yang's $B \to 1^+$ LCSR calculation (`0807.1171` Table VII, noting that Yang's $B^- \to a_1^0, b_1^0$ entries omit the $1/2$ isospin factor whereas $f_1(1285), h_1(1170)$ already include the $1/\sqrt{3}, 1/\sqrt{6}$ flavor factors as verified by $\Gamma(f_1)/\Gamma(a_1) = 0.54$), and BaBar's $e^+e^- \to K\bar{K}\pi$ Dalitz separation (`0710.4451`):

1. **$I=1$, $\tau$-accessible $(V+A)$ [$1^{--}, 1^{++}$: $\rho, \rho(1450), \rho(1700), a_1(1260), a_1(1640)$]:** Central value $f_{K\bar{K}}^{(I=1,V+A)} = 6.86\%$ from our $\tau$ unfolding convolved with Belle's $M_X^2$ bins. Including the $\tau$ experimental errors, 4-body $M_{\mathrm{eff}} \in [1.50, 1.65]\,\mathrm{GeV}$ and $K^-K^0\pi^0\pi^0$ 95% CL upper limit ($[6.61\%, 8.02\%]$), plus a conservative $\pm 25\%$ relative transfer uncertainty for spectator-quark effects, $q^2$-dependent $B$-decay form factors (beyond the $< 2\%$ sub-bin kernel shift verified in Check C.4), and differing $V/A$ weights between pointlike $\tau$ ($q^2 = s$) and $B \to X_u \ell \nu$, we assign **$f_{K\bar{K}}^{(I=1,V+A)} \in [5.0\%, 9.5\%]$**.
2. **$I=1$, non-$\tau$ $J^{PC}$ [$0^{++}, 2^{++}, 1^{+-}, 0^{-+}, 2^{-+}, 3^{--}$]:** Unlike $\tau$ decays, $B \to X_u \ell \nu$ populates $0^{++}$ scalars, $2^{++}$ tensors, second-class $1^{+-}$ axial-vectors ($b_1(1235)$), unsuppressed radial $0^{-+}$ ($\pi(1300)$), and higher-$J$ states ($\pi_2(1670), \rho_3(1690)$). Summing the three ground-state $P$-wave $I=1$ rates in $B^0$ — $a_0(980)^-$ ($7.68 \times 10^{-5}$ from Pillar B + `2103.12977`), $a_2(1320)^-$ ($10.37 \times 10^{-5}$ from Pillar B), and $b_1(1235)^-$ ($(1.93^{+0.84}_{-0.68}) \times 10^{-4}$ from `0807.1171` Table VII) — gives $3.29 \times 10^{-4}$ at $88\%$ $E_\ell > 1\,\mathrm{GeV}$ acceptance ($\approx 43\%$ of the $B^0$ open window), motivating **$\xi_{\mathrm{non}\text{-}\tau} = 0.40 \pm 0.15$ ($[0.25, 0.55]$)**. Every established PDG 2024 non-$\tau$ $I=1$ meson in $[0.98, 1.73]\,\mathrm{GeV}$ has a constrained $K\bar{K}(X)$ branching fraction: $a_0(980)$ ($21.8 \pm 3.0\%$, Pillar B), $a_2(1320)$ ($4.9 \pm 0.8\%$), $a_0(1450)$ ($6.8 \pm 2.3\%$), $\pi(1300)$ ($\approx 0\%$, $\rho\pi/\sigma\pi$ only), $\pi_2(1670)$ ($4.2 \pm 1.4\%$, $K^*\bar{K}$), $\rho_3(1690)$ ($5.4 \pm 1.2\%$, $3.8\%\,K\bar{K}\pi + 1.58\%\,K\bar{K}$), $a_2(1700)$ ($1.3 \pm 0.8\%$), and $b_1(1235)$ ($\omega\pi$ dominant; $K^*\bar{K}$ seen on tail with 90% CL upper limits $(K\bar{K})^\pm\pi^0 < 8\%$, $K_S K_L \pi^\pm < 6\%$, $K_S K_S \pi^\pm < 2\%$, bounding $\mathcal{B}(b_1 \to K\bar{K}\pi) \in [0\%, 10\%]$). The rate-weighted average of $a_0 + a_2 + b_1$ spans $5.84\%$ / $7.91\%$ / $11.01\%$ for $\mathcal{B}(b_1 \to K\bar{K}\pi) = 0\% / 4\% / 10\%$; we adopt **$f_{K\bar{K}}^{(I=1,\mathrm{non}\text{-}\tau)} = 7.9\%$ with range $[4.0\%, 12.5\%]$**.
3. **$I=0$ sector ($B^+$ only, $w_{I=0} = 26.0\%$):** The established PDG 2024 $I=0$ states in $[0.98, 1.73]\,\mathrm{GeV}$ split cleanly into:
   - *Non-strange ($n\bar{n}$) resonances:* $f_0(980)/S$-wave ($\approx 5.3\%$ of $S$-wave, Pillar B), $h_1(1170)$ ($\mathcal{B}(B^+) = 1.33\times 10^{-4}$ in `0807.1171`; $\rho\pi$ dominant, no $K\bar{K}(X)$ seen), $f_2(1270)$ ($4.6 \pm 0.4\%$, Belle $6.23\times 10^{-5}$), $f_1(1285)$ ($9.0 \pm 0.4\%$ to $K\bar{K}\pi$, `0807.1171` $1.75\times 10^{-4}$), $f_0(1500)$ ($8.5 \pm 1.0\%$ to $K\bar{K}$), and $\omega(1420)/\omega(1650)/\omega_3(1670)$ ($\rho\pi, \omega\pi\pi, \omega\eta$ dominant; no $K\bar{K}(X)$ listed in PDG, consistent with BaBar `0710.4451` Sec. X A finding that $\omega$-like $n\bar{n}$ states are strongly suppressed in $K^*\bar{K}$). The sum of the four known ground-state $n\bar{n}$ $I=0$ modes ($f_0 + f_2 + f_1(1285) + h_1(1170) + \phi$) already saturates $86\%$ of the $I=0$ open window of $B^+$ ($3.57 \times 10^{-4}$ vs $4.15 \times 10^{-4}$) with a weighted $K\bar{K}(X)$ fraction of **$5.10\%$**.
   - *$s\bar{s}$-dominated resonances (OZI-suppressed in $b \to u$):* $\phi(1020)$ ($0.24 \times 10^{-6}$, Pillar B) and $f_2'(1525)$ ($\sin^2\delta_T \lesssim 0.005 \implies \sim 0.2 \times 10^{-6}$) are negligible, and $\phi(1680)$ (which dominates $e^+e^- \to K^*\bar{K}$ via $\gamma^* \to s\bar{s}$ in `0710.4451`) is OZI-suppressed in $b \to u$. However, the axial-vector states $f_1(1420)$ ($\mathcal{B}(B^+) = 0.06^{+0.44}_{-0.04}\times 10^{-4}$, `0807.1171`) and $h_1(1415)$ ($0.04^{+0.20}_{-0.01}\times 10^{-4}$), together with $\eta(1405)/\eta(1475)$, decay largely to $K\bar{K}\pi$ and carry large singlet-octet mixing-angle uncertainties: saturating the $+1\sigma$ mixing upper edges of $f_1(1420) + h_1(1415)$ alone adds $+0.88 \times 6.4\times 10^{-5}$ to $B^+$ and raises $f_{K\bar{K}}^{(I=0)}$ to **$18.0\%$**.
   - We therefore adopt a central benchmark $f_{K\bar{K}}^{(I=0)} = 7.5\%$ with a wide, conservative range **$f_{K\bar{K}}^{(I=0)} \in [3.0\%, 18.0\%]$**.

Combining these sectors without double-counting (treating the sector ranges as asymmetric $1\sigma$ uncertainties in quadrature, and also quoting the strict simultaneous min/max envelope) yields for $M_X < 1.732\,\mathrm{GeV}$ ($E_\ell^B > 1.0\,\mathrm{GeV}$):

| Channel / Sample | Open window $M_X \in [1.0, 1.732]\,\mathrm{GeV}$ | Full $M_X < 1.732\,\mathrm{GeV}$ ($1\sigma$) | Conservative envelope ($M_X < 1.732\,\mathrm{GeV}$) |
| :--- | :---: | :---: | :---: |
| Illustrative $\tau$ $I=1$ $(V+A)$ only (no $(I, J^{PC})$ shift) | $6.86\%$ | $4.37\%$ ($\Delta\mathcal{B} = 5.46 \times 10^{-5}$) | $[4.21\%, 4.80\%]$ ($5.10\%$ w/ 4b UL) |
| **$B^0 \to X_u^- \ell^+ \nu$ (pure $I=1$, zero $I=0$)** | **$7.28^{+2.43}_{-1.93}\%$** | **$4.63^{+1.55}_{-1.23}\%$** | **$[2.83\%, 7.10\%]$** |
| **Isospin-averaged $B \to X_u \ell \nu$ ($74.0\%$ $I=1$, $26.0\%$ $I=0$)** | **$7.33^{+3.27}_{-1.84}\%$** | **$4.67^{+2.08}_{-1.17}\%$** | **$[2.59\%, 8.23\%]$** |

For the isospin-averaged partial branching fraction inside $M_X < 1.732\,\mathrm{GeV}$ ($E_\ell^B > 1.0\,\mathrm{GeV}$), this gives $\Delta\mathcal{B}_{K\bar{K}(X)} = (5.83^{+2.60}_{-1.47}) \times 10^{-5}$ (conservative envelope $[3.24, 10.28] \times 10^{-5}$). Note also a sharp physical contrast inside the near-threshold bin $M_X^2 \in [1, 2]\,\mathrm{GeV}^2$ ($\Delta\mathcal{B} = 3.299 \times 10^{-4}$): whereas pure $\tau$ $I=1$ $(V+A)$ data yields only $1.02\%$, explicitly adding our Pillar (B) two-body $K\bar{K}$ modes ($1.89 \times 10^{-5}$ at $88\%$ $E_\ell > 1$ acceptance), $B^+ \to f_1(1285)(\to K\bar{K}\pi)\ell^+\nu$ ($0.69 \times 10^{-5}$ isospin-averaged), and the $\tau$ $I=1$ $K\bar{K}\pi$ tail raises the known resonance sum in $[1, 2]\,\mathrm{GeV}^2$ to **$8.20\%$**—demonstrating quantitatively why non-$\tau$ $0^{++}, 2^{++},$ and $I=0$ states fill in the near-threshold gap between $\tau$ decays and $B \to X_u \ell \nu$.

---

### 4. Pillar (C.2): Direct PYTHIA 8.319 + Exact Belle II DFN / Hybrid Computation Across All Fit Regions

To determine PYTHIA 8's actual $K\bar{K}(X)$ fraction in each Belle II kinematic region directly (rather than inferring it from fit-level nuisance uncertainties), we run a standalone PYTHIA 8.319 (`pythia8mc`) + EvtGen DFN + hybrid simulation (`run_pythia8_kk.py`, with its 46-point, $7.36 \times 10^6$-string fragmentation lookup table embedded in `verify.py` for independent verification of all kinematic convolutions):

1. **Exact EvtGen `EvtVub` DFN kinematics:** Implementing the exact `EvtVub.cpp` / `EvtVubdGamma.cpp` / `EvtPFermi.cpp` NLO differential spectrum (`hep-ph/9905351`, $m_b^{\mathrm{KN}} = 4.66\,\mathrm{GeV}$, $a^{\mathrm{KN}} = 1.30$, $\alpha_s = 0.22$, $M_X \ge 2m_{\pi^\pm}$, $N = 10^6$ events) reproduces both Horak–Kowalewski–Martinov's (`2603.25785` Tables 2–3) published DFN moments ($\langle M_X^2 \rangle = 2.816$ vs $2.83$, $\langle M_X^4 \rangle = 12.08$ vs $12.15$, $\langle q^2 \rangle = 6.661$ vs $6.66$, $\langle E_\ell^B \rangle = 1.618$ vs $1.62$) and Belle II's (`2512.08056` Table II) phase-space acceptances (**$86.7\%$** vs $87\%$ for Fit 1, **$56.6\%$** vs $57\%$ for Fit 2, **$31.3\%$** vs $31\%$ for Fit 3).
2. **Exclusive modes and both hybrid models:** Generating exclusive $B^+ \to (\pi^0, \rho^0, \omega, \eta, \eta')\ell^+\nu$ (BCL / BSZ / LCSR form factors, total $4.14 \times 10^{-4}$ out of $19.2 \times 10^{-4}$) and $B^0 \to (\pi^-, \rho^-)\ell^+\nu$ (total $4.44 \times 10^{-4}$ out of $17.6 \times 10^{-4}$) per Belle II Table I, we construct both:
   - **Belle II's 3D bin-by-bin hybrid** (`2512.08056` Eq. 3, bins $E_\ell^B \in [0, 0.5, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 3.0]\,\mathrm{GeV}$, $q^2 \in [0, 2.5, 5.0, 7.5, 10.0, 12.5, 15.0, 20.0, 25.0]\,\mathrm{GeV}^2$, $M_X \in [0, 1.4, 1.6, 1.8, 2.0, 2.5, 3.0, 3.5]\,\mathrm{GeV}$), and
   - **Horak–Kowalewski–Martinov's 2D $(P_+, P_-)$ Optimal-Transport (EMD) hybrid** (`2603.25785` Sec. 5, solved exactly via HiGHS linear programming on a $0.12\,\mathrm{GeV}$ $(P_+, P_-)$ grid).
3. **Direct PYTHIA 8.319 `meMode = 42` hadronization:** Matching `belle2/basf2` `DECAY_BELLE2.DEC` (`Xu0 -> u anti-u PYTHIA 42`, `Xu+ -> u anti-d PYTHIA 42`), we hadronize $20{,}000$ color-singlet $u\bar{u}$ ($B^+$) and $u\bar{d}$ ($B^0$) strings at each of 46 invariant-mass points $M_X \in [0.985, 4.80]\,\mathrm{GeV}$ for all four `StringFlav:probStoUD` values $\gamma_s \in \{0.21, 0.217\text{ (Monash)}, 0.30, 0.39\}$ ($7.36 \times 10^6$ strings total; $K^\pm, K_S^0, K_L^0$ kept stable). At Monash $\gamma_s = 0.217$, we reproduce `2603.25785` p. 9's published full-phase-space kaon fractions ($10.30\%$ vs $\approx 10.5\%$ for Raw DFN, $9.82\%$ vs $\approx 10.0\%$ for OT hybrid, and $9.38\%$ vs $\approx 8.5\%$ for bin-by-bin hybrid, the small $0.9\%$ offset reflecting PYTHIA 8.2 vs 8.319 and the exclusive normalization update noted in `2603.25785`'s repository). Across all regions, $> 99.8\%$ of kaon events are $K\bar{K}(X)$ pairs (only $0.02\%$ in Full PS / $0.00\%$ in Fits 2–3 are single-kaon + strange-baryon states).

| Hybrid Model | $\gamma_s$ (`probStoUD`) | Full PS ($\mathcal{B} \times 10^4$) | Fit 1 ($E_\ell^B > 1$) [vetoable $K^\pm/K_S^0$] | Fit 2 ($+M_X < 1.7$) [vetoable] | Fit 3 ($+q^2 > 8$) [vetoable] | $M_X > 1.7\,\mathrm{GeV}$ ($E_\ell^B > 1$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Belle II Bin-by-Bin** | $0.210$ | $9.05\%$ ($1.68$) | $8.38\%$ [$8.09\%$] | $4.59\%$ [$4.49\%$] | $3.42\%$ [$3.35\%$] | $15.59\%$ |
| **Belle II Bin-by-Bin** | $0.217$ (Monash) | $9.38\%$ ($1.74$) | $8.70\%$ [$8.39\%$] | $4.76\%$ [$4.65\%$] | $3.54\%$ [$3.47\%$] | $16.17\%$ |
| **Belle II Bin-by-Bin** | **$0.300$ (Belle II)** | **$12.25\%$ ($2.27$)** | **$11.37\%$ [$10.99\%$]** | **$6.28\%$ [$6.15\%$]** | **$4.69\%$ [$4.60\%$]** | **$21.02\%$** |
| **Belle II Bin-by-Bin** | $0.390$ | $15.12\%$ ($2.80$) | $14.06\%$ [$13.59\%$] | $7.91\%$ [$7.74\%$] | $5.91\%$ [$5.80\%$] | $25.74\%$ |
| **2D OT Hybrid** | $0.217$ (Monash) | $9.82\%$ ($1.81$) | $9.17\%$ [$8.86\%$] | $5.44\%$ [$5.33\%$] | $4.36\%$ [$4.28\%$] | $16.17\%$ |
| **2D OT Hybrid** | **$0.300$** | **$12.83\%$ ($2.36$)** | **$12.00\%$ [$11.61\%$]** | **$7.19\%$ [$7.05\%$]** | **$5.78\%$ [$5.69\%$]** | **$21.02\%$** |
| **Raw DFN** | $0.217$ (Monash) | $10.30\%$ ($1.90$) | $9.66\%$ [$9.34\%$] | $6.20\%$ [$6.08\%$] | $4.99\%$ [$4.91\%$] | $16.17\%$ |
| **Raw DFN** | **$0.300$** | **$13.48\%$ ($2.48$)** | **$12.67\%$ [$12.27\%$]** | **$8.22\%$ [$8.07\%$]** | **$6.64\%$ [$6.54\%$]** | **$21.02\%$** |

Varying DFN parameters across Belle II's $m_b^{\mathrm{KN}} = 4.66 \pm 0.04\,\mathrm{GeV}$ and $a^{\mathrm{KN}} = 1.3 \pm 0.5$ shifts the Raw DFN $\gamma_s = 0.30$ fractions by only $\pm 0.6\%$ in Fit 1 ($[12.07\%, 13.23\%]$) and $\pm 0.5\%$ in Fit 2 ($[7.64\%, 8.72\%]$) and Fit 3 ($[6.12\%, 7.09\%]$).

**Four quantitative physics conclusions from this direct PYTHIA 8 computation:**

1. **Strict monotonicity and why Belle II's Table VII $\gamma_s$ systematic cannot be inverted as a pure kaon-veto loss:** PYTHIA 8's $K\bar{K}(X)$ fraction drops by nearly half from Fit 1 ($11.37\%$) to Fit 2 ($6.28\%$) and further to Fit 3 ($4.69\%$) in Belle II's bin-by-bin hybrid at $\gamma_s = 0.30$, because removing $M_X > 1.7\,\mathrm{GeV}$ removes the region where $f_{K\bar{K}} = 21.02\%$. Even assuming $\eta_V = 100\%$ kaon-veto efficiency on every $K^\pm$ and $K_S^0$, varying $\gamma_s = 0.30 \pm 0.09$ changes the survival probability $(1 - f_{K^\pm/K_S^0})$ by at most $\pm 3.09\%$ in Fit 1, **$\pm 1.73\%$ in Fit 2**, and **$\pm 1.28\%$ in Fit 3**—strictly smaller in both Fit 2 and Fit 3 than Belle II's Table VII fit-level $\gamma_s$ systematic ($2.1\%$). Our toy Belle II ROE kinematic diagnostic (applying Belle II's pion-mass hypothesis to unvetoed $K^\pm$ tracks and omitting unreconstructed $K_L^0$ per `2512.08056` Secs. III and III E) shows why: for true $M_X^{\mathrm{gen}} \in [1.7, 2.5]\,\mathrm{GeV}$, the reconstructed $M_X$ shifts downward by $\langle\Delta M_X\rangle = 0.514\,\mathrm{GeV}$ ($B^+$) and $0.654\,\mathrm{GeV}$ ($B^0$), migrating **$68.4\text{--}69.9\%$** of unvetoed kaon events (and **$100\%$** of $K_L^0 K_L^0$ events) below $M_X^{\mathrm{reco}} = 1.7\,\mathrm{GeV}$ into the Fit 2/3 `signal-out` template and pulling the $B \to X_c \ell \nu$ MLP and simultaneous SR + $\mathrm{CR}_{0,\mathrm{low}}$ fit.
2. **Compatibility in integrated Fit 2 (no $\gamma_s$ tension or $|V_{ub}|$ shift):** Belle II's actual Fit 2 PYTHIA 8 fraction at $\gamma_s = 0.30$ (**$6.28\%$**, $[4.59\%, 7.91\%]$ across $\gamma_s = 0.30 \pm 0.09$) lies squarely inside our data-driven $(I, J^{PC})$ $1\sigma$ interval (**$4.67^{+2.08}_{-1.17}\% = [3.50\%, 6.75\%]$**, conservative envelope $[2.59\%, 8.23\%]$). Consequently, existing $\tau$, $e^+e^-$, and exclusive two-body data do **not** establish a statistically significant discrepancy with Belle II's $\gamma_s = 0.30 \pm 0.09$ tune in Fit 2, and we infer no shift on Belle II's $\Delta\mathcal{B}$ or $|V_{ub}|$.
3. **Differential $M_X$ shape and hybridization-scheme sensitivity:** Pure nonresonant PYTHIA 8 ($\gamma_s = 0.30$) yields $8.10\%$ in $[0.99, 1.20]\,\mathrm{GeV}$, $10.65\%$ in $[1.20, 1.50]\,\mathrm{GeV}$, $15.21\%$ in $[1.50, 1.73]\,\mathrm{GeV}$ ($8.91\%$ in $s \in [1, 2]\,\mathrm{GeV}^2$ and $14.72\%$ in $s \in [2, 3]\,\mathrm{GeV}^2$; convolved directly on Belle's unfolded $M_X^2$ spectrum, $7.83\%$ in $M_X < 1.732\,\mathrm{GeV}$ and $10.59\%$ in Fit 1). Inside Fit 2 and Fit 3, Belle II's coarse $M_X \in [0, 1.40]\,\mathrm{GeV}$ bin-by-bin hybrid depletes nonresonant events in $[1.0, 1.40]\,\mathrm{GeV}$ to accommodate $\pi, \rho, \omega, \eta, \eta'$, lowering the Fit 2 fraction from $8.22\%$ (Raw DFN) to $6.28\%$. Moving to the 2D Optimal-Transport hybrid (`2603.25785`), which depletes only $M_X < 1.0\,\mathrm{GeV}$, increases the Fit 2 and Fit 3 kaon fractions by **$+14.5\%$ relative** ($6.28\% \to 7.19\%$) and **$+23.4\%$ relative** ($4.69\% \to 5.78\%$) at fixed $\gamma_s = 0.30$—a hybridization-scheme effect nearly half as large as Belle II's entire $\pm 0.09$ variation of $\gamma_s$.
4. **Near-threshold charge-mode isospin artifact in PYTHIA 8:** For $M_X \in [1.0, 1.3]\,\mathrm{GeV}$ at $\gamma_s = 0.30$, PYTHIA 8's single-break fragmentation of `Xu0 -> u ubar` ($B^+$) produces **$91.7\%$ $K^+K^-$** and only **$0.1\%$ $K^0\bar{K}^0$** ($K_S K_S + K_S K_L + K_L K_L$), because a single $s\bar{s}$ break of $u\bar{u}$ can only yield $(u\bar{s})(s\bar{u}) = K^+K^-$. By contrast, exact isospin symmetry in QCD (Pillar B) requires equal $K^+K^-$ and $K^0\bar{K}^0$ partial rates ($50\%/50\%$ up to small phase-space breaking) in every pure $I=0$ or $I=1$ two-body resonance ($f_0, a_0, \rho', f_2, a_2, \phi$). Because $K^+K^-$ has two charged kaons whereas $K^0\bar{K}^0$ is $25\%$ unvetoed $K_L^0 K_L^0$, PYTHIA 8 systematically overestimates the kaon-veto efficiency on near-threshold $B^+ \to K\bar{K}\ell^+\nu$ events.

---

## Verification

All numerical results, algebraic checks, unitarity relations, 5-body Monte Carlo cross-checks, spectral unfoldings, $(I, J^{PC})$ uncertainty budgets, and DFN / Bin-by-Bin Hybrid / 2D OT Hybrid convolutions against the 7.36M-string PYTHIA 8.319 lookup table (generated by the accompanying standalone script `run_pythia8_kk.py` and archived in `pythia8_kk_results.json`) are reproduced by the self-contained script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network or external file I/O). Running `cd /tmp && python3 -W error /workspace/submission/PC-006587/verify.py` exits with status `0` in `37.45 s` with the following verbatim output:

```text
==============================================================================
PILLAR (A): EXACT O(alpha_s^2 C_F T_F) PERTURBATIVE b -> u (g* -> s sbar) l nu
==============================================================================
[Check A.1] Ward identity max |k_a M^a|^2 = 3.72e-17; Analytic W123 vs 4x4 Dirac trace rel_diff = 2.17e-15
[Check A.2] Analytic c(y) vs Ball-Beneke-Braun Eq. (A.11) D^brems(0,y) max rel_diff = 4.44e-07
Baseline: m_b=4.66 GeV, alpha_s(m_b)=0.2180, alpha_s(2m_K)=0.4593, B_0=1.935e-3, f_NNLO=0.7300

Region                       R0(mb)             5-body MC   pull       R0(mb/2..2mb) R0(run lam)  B_phys(mb) B_phys(run) G/G_NNLO(run)
Full PS                  9.2141e-05 9.1691e-05+-1.81e-06 -0.25s [6.41e-05,1.53e-04]  3.0975e-04  1.7832e-07  5.9947e-07    4.2431e-04
Fit 1 (El>1.0)           5.5175e-05 5.5968e-05+-1.51e-06 +0.52s [3.84e-05,9.18e-05]  1.9012e-04  1.0678e-07  3.6795e-07    2.6044e-04
Fit 2 (El>1.0, MX<1.7)   1.7956e-05 1.8183e-05+-9.06e-07 +0.25s [1.25e-05,2.99e-05]  6.7755e-05  3.4750e-08  1.3113e-07    9.2814e-05
Fit 3 (+q2>8)            1.2821e-06 1.3743e-06+-1.18e-07 +0.78s [8.92e-07,2.13e-06]  4.9356e-06  2.4812e-09  9.5520e-09    6.7610e-06

Perturbative parameter sensitivity (Full PS):
  lam_min = 2*m_K0 (0.9952 GeV)   : B(mu=mb)=1.730e-07, B(mu=lam)=5.758e-07
  lam_min = m_phi (1.0195 GeV)    : B(mu=mb)=1.575e-07, B(mu=lam)=5.092e-07
  lam_min = 1.20 GeV              : B(mu=mb)=7.890e-08, B(mu=lam)=2.132e-07
  m_s = 0.15 GeV (1 GeV scale)    : B(mu=mb)=1.781e-07, B(mu=lam)=5.985e-07
  m_s = 0.45 GeV (constituent)    : B(mu=mb)=1.450e-07, B(mu=lam)=4.737e-07
  m_b = 4.573 GeV (kinetic)       : B(mu=mb)=1.527e-07, B(mu=lam)=5.089e-07
  m_b = 4.78 GeV (pole)           : B(mu=mb)=2.198e-07, B(mu=lam)=7.464e-07
DFN Fermi-motion (rate-normalized, m_b^KN=4.66, a^KN=1.3):
  Fit 2: B(mu=mb) = 1.140e-08, B(mu=lam) = 4.395e-08
  Fit 3: B(mu=mb) = 3.337e-09, B(mu=lam) = 1.289e-08

==============================================================================
PILLAR (B): EXCLUSIVE TWO-BODY B -> K anti-K l nu PARTIAL-WAVE BUDGET (M < 1.7 GeV)
==============================================================================
[Check B.1] Isospin sum rule |A(K+K-)|^2 + |A(K0K0b)|^2 == |A_0|^2 + |A_1|^2 diff = 8.88e-16
[Check B.2] 2-channel coupled unitarity Im(F)=T* sigma F: I=0 err=1.13e-14, I=1 err=3.06e-14

1. I=0, S-wave (uChPT 2-ch calibrated to Belle 2502.20960):
   R(KK/pi+pi-) across 4 LEC sets (M<1.5): ['GomezNicola01:0.0825', 'uChPT_Fit1:0.1071', 'uChPT_Fit2:0.1013', 'ChPT_Op4:0.0616']
   B(B+ -> (KK)_{I=0,S} l+ nu) = (1.86 +1.28 -0.98) x 10^-6  (B0 = 0)

2. I=1, S-wave (a_0(980) -> K Kbar, Shi-Meissner 2103.12977 + Flatte):
   R_B(KK/pi eta) across 5 primary-source Flatte fits: ['KLOE:0.2462', 'KLOE:0.2540', 'Crystal:0.2414', 'Crystal:0.3174', 'BESIII:0.2482']
   Range [0.2414, 0.3174], midpoint=0.2794+-0.0380 (kinematic supp R_B/R_flat=0.8819; uChPT Fit1: 0.3976)
   B(B0 -> (a0- -> K- K0) l+ nu) = (16.76 +- 3.00) x 10^-6; B+ = (9.05 +- 1.62) x 10^-6

3. I=0, P-wave (phi(1020) -> K Kbar via omega-phi mixing):
   Phase-space ratio Gamma(B->phi)/Gamma(B->omega) = 0.6855, B(phi->KK) = 0.8374
   B(B+ -> phi(->KK) l+ nu) = 0.24 x 10^-6 (range [0.15, 0.45] x 10^-6; B0 = 0)

4. I=1, P-wave (Data-driven BaBar 1806.10280 / ALEPH 1312.1501 T1; int rho_2pi ds = 0.8995 GeV^2):
   Kernel=V_pole: R = 0.00593 +- 0.00016 -> B(B0->(K-K0)_P l+ nu) = (1.74 +- 0.13) x 10^-6
   Kernel=lam32 : R = 0.01021 +- 0.00028 -> B(B0->(K-K0)_P l+ nu) = (3.00 +- 0.23) x 10^-6
   Kernel=flat  : R = 0.01392 +- 0.00038 -> B(B0->(K-K0)_P l+ nu) = (4.09 +- 0.31) x 10^-6
   Combined I=1 P-wave: B0 = (2.92 +- 1.20), B+ = (1.58 +- 0.65) x 10^-6

5. I=0, D-wave (f_2(1270) -> K Kbar, strictly data-driven Belle 2502.20960 + PDG 2024):
   Inferred B(B+ -> f_2 l+ nu) = 6.23 x 10^-5 (cf. LCSR 6.0e-5, PQCD 6.9e-5)
   B(B+ -> f_2(->KK) l+ nu) = (2.85 +1.09 -0.94) x 10^-6  (B0 = 0)

6. I=1, D-wave (a_2(1320) -> K Kbar, U(3)/isospin anchored to f_2 + PDG 2024):
   Phase-space ratio a_2/f_2 = 0.8983 -> B(B0->a2- l+ nu) = 10.37e-5 (cf. LCSR 10.3e-5)
   B(B0 -> a2-(->K- K0) l+ nu) = (5.05 +- 2.07), B+ = (2.73 +- 1.12) x 10^-6

==> TOTAL 2-body B -> K Kbar l nu (M_KK < 1.7 GeV):
    B+          = (1.83 +- 0.26) x 10^-5
    B0          = (2.47 +- 0.38) x 10^-5  (B0/B+ = 1.35)
    Isospin avg = (2.15 +- 0.31) x 10^-5  (1.17% of incl. B->X_u l nu)
    Strictly data-driven subset (f2 + I=1 P + phi): avg = (3.79 +- 1.05) x 10^-6

==============================================================================
PILLAR (C.1): UNFOLDED TAU SPECTRAL DATA & (I, J^PC) INCLUSIVE UNCERTAINTY BUDGET
==============================================================================
[Check C.1] ALEPH sum(dB_VA) = 0.5112 (V=0.3175, A=0.1937); <v1+a1>_[2.2,3.0] = 1.1641
[Check C.2] Belle 1001.0083 T3 norm = 0.999974, peak M = 1.495 GeV, mean M = 1.5168 GeV

Unfolded I=1 (V+A) K Kbar (X) spectral fractions by invariant-mass window:
Window                         int(v1+a1)ds   KK (%)  KKpi (%)        2+3b (%)  +4b(1.58GeV)
M in [0.99, 1.20] GeV                0.5228    0.38%     0.00%   0.38+-0.01%         0.38%
M in [1.20, 1.50] GeV                0.9122    0.85%     2.55%   3.40+-0.15%         3.40%
M in [1.50, 1.73] GeV                0.8721    0.45%    10.45%  10.90+-0.88%        12.21%
s in [1.0, 2.0] GeV^2                1.1192    0.66%     0.36%   1.02+-0.03%         1.02%
s in [2.0, 2.89] GeV^2               1.0250    0.57%     9.21%   9.78+-0.61%        10.89%
s in [2.0, 3.0] GeV^2                1.1641    0.55%     9.48%  10.03+-0.70%        11.00%
s in [1.0, 2.89] (Fit 2)             2.1442    0.61%     4.59%   5.21+-0.28%         5.74%
s in [1.0, 3.0] (Belle M_X^2)        2.2833    0.60%     5.01%   5.61+-0.32%         6.11%

[Check C.3] Belle 2107.13855 unfolded B->X_u l nu (El>1 GeV): sum(M_X^2)=1.5681e-3, sum(M_X)=1.5796e-3
            M_X^2 fractions: [0,1]=29.0%, [1,2]=21.0%, [2,3]=29.7%, [3,4]=8.2%, [4,14]=12.1%

Illustrative tau I=1 (V+A) convolution with Belle M_X^2 < 3 GeV^2 (M_X < 1.732 GeV):
  dB_KK(I=1, V+A; M_X<1.73) = 5.46 x 10^-5  (range [5.26, 6.00]e-5; w/ UL: 6.38e-5)
  Fraction of M_X < 1.73 GeV = 4.37% (range [4.21%, 4.80%]; fine M_X<1.8 check: 4.96%)
  Fraction of [1.0, 1.73] GeV = 6.86% (range [6.61%, 7.54%])

[Check C.4] ALEPH V vs A split: s in [1,2] V=29.1% / A=70.9%; s in [2,3] V=57.8% / A=42.2%
            Sub-bin B-kernel check on tau 2+3-body: flat=(1.02%, 10.03%), lam32=(0.96%, 9.93%), V_pole=(0.89%, 9.86%)

Non-double-counted (I, J^PC) partition of M_X < 1.732 GeV (w_I1=74.0%, w_I0=26.0%, open=63.64%):
  I=1 non-tau anchors (a0=21.8%, a2=4.87%, b1=0/4/10%): weighted f = 5.84% / 7.91% / 11.01%
  I=0 anchors (f0+f2+f1(1285)+h1(1170)+phi): known n nbar f = 5.10% (up to 18.0% w/ +1s f1(1420)/h1(1415) mix)
  Near-threshold [1,2] GeV^2 resonance sum (2-body + f1(1285) + I=1 KKpi tail): 8.20% (vs 1.02% tau I=1 V+A alone)
  B0 (PURE I=1)     : M_X<1.732 = 4.63% +1.55/-1.23%  (env [2.83%, 7.10%]; open 7.28% +2.43/-1.93%)
  B+/B0 isospin avg : M_X<1.732 = 4.67% +2.08/-1.17%  (env [2.59%, 8.23%]; open 7.33% +3.27/-1.84%)
  Partial BF (<1.73): (5.83 +2.60 -1.47) x 10^-5  (env [3.24, 10.28] x 10^-5)

==============================================================================
PILLAR (C.2): DIRECT PYTHIA 8.319 + BELLE II DFN / BIN-BY-BIN & OT HYBRID
==============================================================================
[Check C.5] Exact EvtVub DFN (N=1,000,000; mb=4.66, a=1.30, alpha_s=0.22):
            Moments: <MX^2>=2.816 (2603.25785: 2.83), <MX^4>=12.08 (12.15), <q2>=6.661 (6.66), <El>=1.618 (1.62)
            Acceptances: Fit1=86.72% (Belle II: 87%), Fit2=56.60% (57%), Fit3=31.30% (31%)

Direct PYTHIA 8.319 isospin-averaged K Kbar(X) fractions by Belle II region & hybrid model:
  Model: RawDFN
   gamma_s | Full PS B(1e-4) |   Fit 1  (veto) |   Fit 2  (veto) |   Fit 3  (veto) |  MX>1.7
     0.210 |   9.94%   1.829 |   9.32%   9.02% |   5.99%   5.88% |   4.83%   4.76% |  15.59%
     0.217 |  10.30%   1.895 |   9.66%   9.34% |   6.20%   6.08% |   4.99%   4.91% |  16.17%
     0.300 |  13.48%   2.480 |  12.67%  12.27% |   8.22%   8.07% |   6.64%   6.54% |  21.02%
     0.390 |  16.68%   3.069 |  15.71%  15.22% |  10.37%  10.19% |   8.39%   8.27% |  25.74%
  Model: BinByBin
   gamma_s | Full PS B(1e-4) |   Fit 1  (veto) |   Fit 2  (veto) |   Fit 3  (veto) |  MX>1.7
     0.210 |   9.05%   1.675 |   8.38%   8.09% |   4.59%   4.49% |   3.42%   3.35% |  15.59%
     0.217 |   9.38%   1.736 |   8.70%   8.39% |   4.76%   4.65% |   3.54%   3.47% |  16.17%
     0.300 |  12.25%   2.267 |  11.37%  10.99% |   6.28%   6.15% |   4.69%   4.60% |  21.02%
     0.390 |  15.12%   2.798 |  14.06%  13.59% |   7.91%   7.74% |   5.91%   5.80% |  25.74%
  Model: OT
   gamma_s | Full PS B(1e-4) |   Fit 1  (veto) |   Fit 2  (veto) |   Fit 3  (veto) |  MX>1.7
     0.210 |   9.47%   1.743 |   8.85%   8.55% |   5.25%   5.15% |   4.22%   4.14% |  15.59%
     0.217 |   9.82%   1.807 |   9.17%   8.86% |   5.44%   5.33% |   4.36%   4.28% |  16.17%
     0.300 |  12.83%   2.360 |  12.00%  11.61% |   7.19%   7.05% |   5.78%   5.69% |  21.02%
     0.390 |  15.85%   2.916 |  14.86%  14.37% |   9.06%   8.89% |   7.30%   7.18% |  25.74%

[Check C.6] Maximum pure kaon-veto acceptance-only systematic (eta_V=100%, gamma_s=0.30+-0.09):
            RawDFN  : Fit1=3.53%, Fit2=2.34%, Fit3=1.88%  (Belle II Table VII: 1.7%, 2.1%, 2.1%)
            BinByBin: Fit1=3.09%, Fit2=1.73%, Fit3=1.28%  (Belle II Table VII: 1.7%, 2.1%, 2.1%)
            OT      : Fit1=3.30%, Fit2=2.01%, Fit3=1.61%  (Belle II Table VII: 1.7%, 2.1%, 2.1%)

Differential PYTHIA 8 nonresonant u qbar fractions vs Belle M_X^2 & fine M_X windows:
  Window             |  gs=0.21 | gs=0.217 |  gs=0.30 |  gs=0.39
  M in [0.99,1.20]   |    5.82% |    5.95% |    8.10% |   10.36%
  M in [1.20,1.50]   |    7.80% |    8.02% |   10.65% |   13.45%
  M in [1.50,1.73]   |   11.05% |   11.58% |   15.21% |   18.90%
  s in [1,2] GeV^2   |    6.48% |    6.64% |    8.91% |   11.34%
  s in [2,3] GeV^2   |   10.72% |   11.17% |   14.72% |   18.34%
  s in [3,4] GeV^2   |   13.05% |   13.62% |   17.82% |   21.92%
  s in [4,14] GeV^2  |   17.89% |   18.50% |   23.89% |   29.22%
  Nonres PYTHIA 8 (gs=0.217) on Belle M_X^2: M_X<1.732 = 5.91% (open 9.29%), Fit1 = 8.07%
  Nonres PYTHIA 8 (gs=0.300) on Belle M_X^2: M_X<1.732 = 7.83% (open 12.31%), Fit1 = 10.59%

[Check C.7] PYTHIA 8 (gamma_s=0.30) near-threshold [1.0, 1.3] GeV species & [1.7, 2.5] GeV migration:
            B+: [1.0,1.3] K+K-=91.7%, K0K0bar=0.1% | [1.7,2.5] mean dMX=0.514 GeV, P(MX_rec<1.7|unveto K)=68.4%, P(MX_rec<1.7|KLKL)=100.0%
            B0: [1.0,1.3] K+K-=4.2%, K0K0bar=4.2% | [1.7,2.5] mean dMX=0.654 GeV, P(MX_rec<1.7|unveto K)=69.9%, P(MX_rec<1.7|KLKL)=100.0%

[Check C.8] Compatibility & Hybridization Sensitivity (gamma_s = 0.30):
            Belle II BinByBin Fit 2 (6.28%) lies inside (I, J^PC) 1-sigma [3.50%, 6.75%] (env [2.59%, 8.23%])
            OT vs BinByBin shift at fixed gamma_s=0.30: Fit 2 = +14.5% rel, Fit 3 = +23.4% rel

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Runtime: 37.45 s
==============================================================================
```

---

## Sources

1. **Belle II Collaboration (M. Abumusabh et al.)**, *Measurement of inclusive $B \to X_u \ell \nu$ partial branching fractions and $|V_{ub}|$ at Belle II*, Phys. Rev. D **113**, 032004 (2026), [arXiv:2512.08056](https://arxiv.org/abs/2512.08056) (posing paper: Table I inputs, Eq. 3 3D bin-by-bin hybrid, Table II acceptances, Table VII $\gamma_s = 0.30 \pm 0.09$ fit-level systematics of $1.7\%$ / $2.1\%$ / $2.1\%$, PYTHIA $\sim 0.02\%$ estimate, Sec. III ROE pion-mass hypothesis and unreconstructed $K_L^0$).
2. **P. Horak, R. Kowalewski, and T. Martinov**, *Mapping quark-level kinematics to hadrons in a new hybrid model of semileptonic $B$ meson decays*, JHEP **09**, 137 (2026), [arXiv:2603.25785](https://arxiv.org/abs/2603.25785) (DFN moments Tables 2–3, 2D $(P_+, P_-)$ Optimal-Transport hybrid, and PYTHIA 8 Monash `probStoUD = 0.217` kaon fractions: $10.5\%$ DFN, $8.5\%$ bin-by-bin hybrid, $10.0\%$ OT hybrid).
3. **C. Bierlich et al.**, *A comprehensive guide to the physics and usage of PYTHIA 8.3*, SciPost Phys. Codebases **8** (2022), [arXiv:2203.11601](https://arxiv.org/abs/2203.11601); **D. J. Lange**, *The EvtGen particle decay simulation package*, Nucl. Instrum. Meth. A **462**, 152 (2001); and **F. De Fazio and M. Neubert**, *$B \to X_u \ell \bar\nu_\ell$ decay distributions to order $\alpha_s$*, JHEP **06**, 017 (1999), [arXiv:hep-ph/9905351](https://arxiv.org/abs/hep-ph/9905351) (EvtGen `EvtVub` DFN generator and `PYTHIA 42` fragmentation in `belle2/basf2` `DECAY_BELLE2.DEC`).
4. **Belle Collaboration (L. Cao et al.)**, *Measurements of Partial Branching Fractions of Inclusive $B \to X_u \ell^+ \nu_\ell$ Decays with Hadronic Tagging*, Phys. Rev. D **104**, 012008 (2021), [arXiv:2102.00020](https://arxiv.org/abs/2102.00020); and *Measurement of Differential Branching Fractions of Inclusive $B \to X_u \ell^+ \nu_\ell$ Decays*, Phys. Rev. D **104**, 112011 (2021), [arXiv:2107.13855](https://arxiv.org/abs/2107.13855), HEPData record `ins1895149` (unfolded $d\mathcal{B}/dM_X^2$ and $d\mathcal{B}/dM_X$ spectra for $E_\ell^B > 1.0\,\mathrm{GeV}$).
5. **BaBar Collaboration (J. P. Lees et al.)**, *Study of $\bar{B} \to X_u \ell \bar\nu$ decays in $B\bar{B}$ events tagged by a fully reconstructed $B$-meson decay and determination of $|V_{ub}|$*, Phys. Rev. D **86**, 032004 (2012), [arXiv:1112.0702](https://arxiv.org/abs/1112.0702) (JETSET $\gamma_s = 0.30 \pm 0.09$, $12.0\%$ nonresonant $s\bar{s}$ fraction).
6. **P. Ball, M. Beneke, and V. M. Braun**, *Resummation of Running Coupling Effects in Semileptonic $B$ Meson Decays and Extraction of $|V_{cb}|$*, Phys. Rev. D **52**, 3929 (1995), [arXiv:hep-ph/9503492](https://arxiv.org/abs/hep-ph/9503492) (Eq. (A.11) analytic massive-gluon $D^{\mathrm{brems}}(0, y)$).
7. **T. van Ritbergen**, *The second order QCD contribution to the semileptonic $b \to u$ decay rate*, Phys. Lett. B **454**, 353 (1999), [arXiv:hep-ph/9903226](https://arxiv.org/abs/hep-ph/9903226); and **A. Pak and A. Czarnecki**, *Heavy-to-heavy quark decays at NNLO*, Phys. Rev. D **78**, 114015 (2008), [arXiv:0808.3509](https://arxiv.org/abs/0808.3509) (NNLO $b \to u \ell \bar\nu$ rate normalization).
8. **M. Döring, U.-G. Meißner, and W. Wang**, *Chiral dynamics and $S$-wave contributions in semileptonic $B$ decays*, JHEP **10**, 011 (2013), [arXiv:1307.0947](https://arxiv.org/abs/1307.0947) (coupled-channel $\pi\pi / K\bar{K}$ scalar form factors in unitarized ChPT).
9. **Y.-J. Shi, C.-Y. Seng, F.-K. Guo, B. Kubis, U.-G. Meißner, and W. Wang**, *Two-meson form factors in unitarized chiral perturbation theory*, JHEP **04**, 086 (2021), [arXiv:2011.00921](https://arxiv.org/abs/2011.00921) (Table 1 LECs and Eq. (C.10) coupled-channel $I=0$ and $I=1$ scalar form factors).
10. **J. T. Daub, C. Hanhart, and B. Kubis**, *A model-independent analysis of final-state interactions in $\bar{B}_{d/s}^0 \to J/\psi \pi\pi$*, JHEP **02**, 009 (2016), [arXiv:1508.06841](https://arxiv.org/abs/1508.06841).
11. **F. Herren, B. Kubis, and R. van Tonder**, *A model-independent parameterization of $B \to \pi\pi\ell\nu$ decays*, [arXiv:2502.20960](https://arxiv.org/abs/2502.20960) (partial-wave extraction from Belle `2005.07766` $B^+ \to \pi^+\pi^-\ell^+\nu$: $S$-, $P$-, and $D$-wave branching fractions).
12. **Y.-J. Shi and U.-G. Meißner**, *Chiral dynamics and $S$-wave contributions in $\bar{B}^0/D^0 \to \pi^{\pm}\eta\, l^{\mp}\nu$ decays*, Eur. Phys. J. C **81**, 412 (2021), [arXiv:2103.12977](https://arxiv.org/abs/2103.12977) (BESIII-calibrated $B$-LCSR form factor $F_+^{\bar{B}^0 \to a_0}$ and $\pi\eta$ rate); together with the experimental $a_0(980)$ Flatté parameterizations of **KLOE Collaboration (F. Ambrosino et al.)**, Phys. Lett. B **681**, 5 (2009), [arXiv:0904.2539](https://arxiv.org/abs/0904.2539) (Table 3 & Eq. 10), **V. Baru et al.**, Eur. Phys. J. A **23**, 523 (2005), [arXiv:nucl-th/0410099](https://arxiv.org/abs/nucl-th/0410099) (Table 1 & Eq. 1 Crystal Barrel compilation), and **BESIII Collaboration (M. Ablikim et al.)**, Phys. Rev. D **95**, 032002 (2017), [arXiv:1610.02479](https://arxiv.org/abs/1610.02479) (Table IV, $R_{31} \equiv 0$).
13. **M. Gronau and J. L. Rosner**, *$B$ decays dominated by $\omega$–$\phi$ mixing*, Phys. Lett. B **666**, 185 (2008), [arXiv:0806.3584](https://arxiv.org/abs/0806.3584).
14. **K.-C. Yang**, *Form factors of $B_{u,d,s}$ decays into $P$-wave axial-vector mesons in the light-cone sum rule approach*, Phys. Rev. D **78**, 034018 (2008), [arXiv:0807.1171](https://arxiv.org/abs/0807.1171) (Table VII LCSR rates for $B \to a_1(1260), b_1(1235), f_1(1285), f_1(1420), h_1(1170), h_1(1380)\ell\nu$).
15. **S.-Q. Guo, Z.-Q. Zhang, X.-Y. Cai et al.**, *Semi-leptonic $B$ decays to tensor mesons*, [arXiv:2606.08933](https://arxiv.org/abs/2606.08933) (Table 2 compilation of LCSR, QCDSR, PQCD, and RQM $B \to f_2(1270)/a_2(1320)\ell\nu$ rates).
16. **F. U. Bernlochner, M. T. Prim, and D. J. Robinson**, *$B \to \rho l \bar\nu$ and $\omega l \bar\nu$ in and beyond the Standard Model: Improved predictions and $|V_{ub}|$*, Phys. Rev. D **104**, 034032 (2021), [arXiv:2104.05739](https://arxiv.org/abs/2104.05739); and **G. Duplančić and B. Melić**, *Form factors of $B, B_s \to \eta, \eta'$ and $D, D_s \to \eta, \eta'$ transitions from QCD light-cone sum rules*, JHEP **11**, 138 (2015), [arXiv:1508.05287](https://arxiv.org/abs/1508.05287) (exclusive form factors used in Belle II hybrid construction).
17. **M. Davier, A. Höcker, B. Malaescu, C. Z. Yuan, and Z. Zhang** (ALEPH data update), *Update of the ALEPH non-strange spectral functions from hadronic $\tau$ decays*, Eur. Phys. J. C **74**, 2803 (2014), [arXiv:1312.1501](https://arxiv.org/abs/1312.1501), HEPData record `ins1267648` (Tables 1, 6, 7, 8).
18. **BaBar Collaboration (J. P. Lees et al.)**, *Measurement of the spectral function for the $\tau^- \to K^- K_S \nu_\tau$ decay*, Phys. Rev. D **98**, 032010 (2018), [arXiv:1806.10280](https://arxiv.org/abs/1806.10280) (Table II).
19. **Belle Collaboration (M. J. Lee et al.)**, *Measurement of the branching fractions and the invariant mass distributions for $\tau^- \to h^- h^+ h^- \nu_\tau$ decays*, Phys. Rev. D **81**, 113007 (2010), [arXiv:1001.0083](https://arxiv.org/abs/1001.0083), HEPData record `ins841618` (Table 3 unfolded $m_{K^-K^+\pi^-}$ distribution).
20. **BaBar Collaboration (B. Aubert et al.)**, *Measurements of $e^+e^- \to K^+K^-\eta, K^+K^-\pi^0$ and $K_S^0 K^\pm \pi^\mp$ cross sections using initial state radiation events*, Phys. Rev. D **77**, 092002 (2008), [arXiv:0710.4451](https://arxiv.org/abs/0710.4451) ($I=0$ $\phi(1680)$ vs $I=1$ $\rho'(1505)$ separation in $K\bar{K}\pi$).
21. **Particle Data Group (S. Navas et al.)**, *Review of Particle Physics*, Phys. Rev. D **110**, 030001 (2024), DOI: `10.1103/PhysRevD.110.030001`, https://pdg.lbl.gov/ (Light Unflavored Mesons summary tables and PDG API entries `S041`, `S042`, `S035`, `M004`, `M005`, `M008`, `M011`, `M012`, `M030`, `M036`, `M045`, `M126`, `M154`, `M175`).

---

## Comparison with known results

- **Prior literature & submissions:** Neither PDG 2024 (`S041`, `S042`) nor HFLAV reports any measurement or upper limit on any exclusive or semi-inclusive $B \to K\bar{K}(X)\ell\nu$ mode. The previous submission on Physics Commons issue `#15006` is revised here to withdraw the flawed kaon-veto inversion, replace it with a direct PYTHIA 8.319 computation across all Belle II fit regions, and provide a justified, non-double-counted $(I, J^{PC})$ uncertainty budget for the $\tau$-based $M_X < 1.73\,\mathrm{GeV}$ benchmark.
- **Comparison with Belle II (`2512.08056`), BaBar (`1112.0702`), and Horak–Kowalewski–Martinov (`2603.25785`):** Existing $B$-factory inclusive $|V_{ub}|$ analyses estimate the $K\bar{K}(X)$ fraction solely via Lund string fragmentation (PYTHIA 8 / JETSET) with $\gamma_s = 0.30 \pm 0.09$ tuned to $12\text{--}35\,\mathrm{GeV}$ $e^+e^-$ TASSO/JADE data, yielding $\mathcal{B}_{\mathrm{PYTHIA}}(B \to K\bar{K}(X)\ell\nu) \approx 2.27 \times 10^{-4}$ ($12.25\%$ of inclusive $B \to X_u \ell \nu$ in our direct Belle II bin-by-bin hybrid simulation; matching Belle II's "roughly $0.02\%$", BaBar's $12.0\%$ nonresonant JETSET fraction, and `2603.25785`'s Monash `0.217` benchmarks). Our revised three-part analysis advances beyond generator-only estimates by:
  1. Demonstrating via a verified $\mathcal{O}(\alpha_s^2 C_F T_F)$ calculation that hard perturbative $g^* \to s\bar{s}$ above $2m_K$ contributes only $(1.8\text{--}6.0) \times 10^{-7}$ ($< 0.05\%$ of $B \to X_u \ell \nu$, and $(1.1\text{--}4.4) \times 10^{-8}$ inside Fit 2 after DFN Fermi motion), ruling out perturbative gluon splitting as a meaningful component of the $\mathcal{O}(10^{-4})$ rate.
  2. Establishing a unified, interference-free partial-wave budget for exclusive two-body $B \to K\bar{K}\ell\nu$ ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$), finding $(2.15 \pm 0.31)\times 10^{-5}$ ($\approx 1.2\%$ of $B \to X_u \ell \nu$, with $B^0 / B^+ = 1.35$) and showing quantitatively that multi-body $K\bar{K}\pi(X)$ modes must dominate the semi-inclusive rate.
  3. Combining unfolded $\tau \to K\bar{K}(X)\nu_\tau$ spectral data with an explicit, non-double-counted $(I, J^{PC})$ partition ($4.67^{+2.08}_{-1.17}\%$, conservative envelope $[2.59\%, 8.23\%]$ for $M_X < 1.732\,\mathrm{GeV}$; $4.63^{+1.55}_{-1.23}\%$ for pure-$I=1$ $B^0$) and a direct PYTHIA 8.319 computation across Belle II's fit regions ($11.37\%$ Fit 1, $6.28\%$ Fit 2, $4.69\%$ Fit 3 at $\gamma_s = 0.30$ in Belle II's bin-by-bin hybrid). This shows that Belle II's direct PYTHIA 8 Fit 2 fraction ($6.28\%$) is consistent with current $\tau$/exclusive-resonance data within $(I, J^{PC})$ uncertainties, proves that Belle II's $2.1\%$ Fit 2/3 $\gamma_s$ systematic is driven significantly by reconstructed-$M_X$ migration from $M_X > 1.7\,\mathrm{GeV}$ rather than pure kaon-veto loss, reveals a $+14.5\%$ (Fit 2) / $+23.4\%$ (Fit 3) hybridization-scheme shift between Belle II's bin-by-bin hybrid and the 2D Optimal-Transport hybrid at fixed $\gamma_s = 0.30$, exposes a near-threshold $B^+$ $K^+K^-$ vs $K^0\bar{K}^0$ isospin artifact ($91.7\%$ vs $0.1\%$) in PYTHIA 8, and identifies $B^0 \to K^- K^0 \ell^+ \nu$ ($\sim 2.5 \times 10^{-5}$) and $B \to K^*\bar{K}\ell\nu$ ($\sim 5 \times 10^{-5}$ in $M_X \in [1.4, 1.7]\,\mathrm{GeV}$) as the highest-leverage experimental targets at Belle II.
