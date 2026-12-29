# Revision Summary for PC-003326 (Issue #11908)

This document details all changes made to `/workspace/submission/PC-003326/SOLUTION.md` and `/workspace/submission/PC-003326/verify.py` in direct response to the three reviewer requests on Physics Commons issue `#11908`, together with bibliographic corrections verified directly against the primary arXiv sources.

## Recommended Updated Issue Title

- **Previous title:** stated unconditionally that the CDW correlation lengths shrink by $1.58\text{–}1.79\times$.
- **Recommended revised title:** `[PC-3326] Non-divergence of CDW correlation length from m(x,T) fits, thermodynamic bounds on xi(p*,T) and damping gamma(T), and three-way classification of pseudogap criticality`
  *(Removes the unconditional shrinkage claim so the title accurately reflects Theorem 1's velocity-normalized bound $\xi/c \le 1/\sqrt{m^2+\Gamma^2} \le 1/\Gamma$.)*

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** Narrow the claims that every published finite-correlation-length channel is falsified and that only H1 and H2 survive, or prove them for temperature-dependent parameters: the previous tests held parameters fixed down to $0.5\text{ K}$ (Zhu et al. give the $4.6\text{ meV}$ rate only at $26\text{ K}$ and zero field, and Arpaia et al. write a temperature-dependent CDF energy), while Caprara et al. (`arXiv:2012.11697`) obtain, phenomenologically and after an overall rescaling of the specific heat, a nearly logarithmic $C/T$ at short, finite correlation length from damping that grows on cooling.

### What Was Changed

1. **Narrowed claims throughout `SOLUTION.md` (`## Result`, `## Claim`, `## Which open part`, `## Derivation` Sec. 2.2–2.3, `## Comparison with known results`):**
   - Removed the claims that *"every published finite-$\xi$ bosonic channel is falsified"* and that *"only two mathematically viable hypotheses survive (H1 and H2)"*.
   - Replaced the two-way dichotomy (**H1** vs **H2**) with an explicit **three-way classification of surviving hypotheses: H1, H2, and H3**, plus a three-way experimental discriminator in `## Comparison with known results`.
   - Explicitly stated the measurement conditions of every experimental input in Sec. 2.3 and the Synthesis Table: Zhu et al. (*Nat. Phys.* 2023, `arXiv:2201.11719`) measure $\hbar\Gamma_\delta = 4.6 \pm 0.3\text{ meV}$ only at $T = 26\text{ K}, B = 0$ (and did not fit $\Gamma_\delta$ at $2\text{ K}, 8.8\text{ T}$, let alone above $B_{c2} \approx 37\text{ T}$), while Arpaia et al. (*Nat. Commun.* 2023, `arXiv:2208.13918`) measure $B = 0, T \ge 20\text{ K}$ with a $T$-dependent CDF energy $\omega_0(T)$ and explicitly cite Caprara et al. (`arXiv:2012.11697`).

2. **Added explicit $T$-dependent $\omega_0(T)$ test for Arpaia et al. (2023) (`SOLUTION.md` Sec. 2.3; `verify.py` Sec. 3F):**
   - Derived and cross-checked the exact unit-normalized ($\int_0^\infty \rho_1(\omega)\,d\omega = 1$) 1-real-field BZ DHO phase-shift DOS $\rho_1(\omega)$ (Eq. 20; agrees with 2D $q$-quadrature to $1.88 \times 10^{-12}$).
   - Tested Arpaia et al.'s normal-state linear $\omega_0(T) = \omega_0(0) + c_1 T$ ($c_1 = 0.07317\text{ meV/K} = 0.849\,k_B$ for YBCO $p=0.185$; $c_1 = 0.075\text{ meV/K}$ for Bi2212 $p=0.19$) at constant $\gamma$ across **all three** thermodynamic prescriptions ($-\partial^2 F_{\rm th}/\partial T^2$, stationary Luttinger-Ward $dS_{\rm LW}/dT$, and fixed-parameter evaluation).
   - **Result:** For every nonzero intercept $\omega_0(0) > 0$ (consistent with Arpaia et al. Fig. 2h's linear FWHM extrapolation $\omega_0(0) \approx 4.5\text{ meV}$), $\gamma(T)$ stays smooth and linear in $T$ as $T \to 0$: the curvature ratio $R_{\rm curv} = \Delta\gamma(0.5\to 2\text{ K})/\Delta\gamma(2\to 10\text{ K})$ lies in $[0.139, 0.212]$ (matching exact linear $1.5/8 = 0.188$ vs exact logarithmic $\ln 4/\ln 5 = 0.861$). Only the critical intercept $\omega_0(0) = 0$ recovers logarithmic scaling ($R_{\rm curv} = 0.889\text{–}0.891$), where $\xi(T) \propto T^{-1/2}$ diverges (i.e., **H1**).

3. **Added Theorem 2C and direct quantitative audit of Caprara et al. (`arXiv:2012.11697`) and $T$-dependent spin damping (`SOLUTION.md` Sec. 2.5; `verify.py` Sec. 5):**
   - Proved **Theorem 2C**: for fixed-mass ($m = \bar\nu \xi^{-2} > 0$) 2D overdamped bosons whose damping $\gamma(T)$ grows slower than $1/T$, $F_{\rm th}(T) = -K_0 \gamma(T) T^2 + O(T^4 \gamma^3/m^2)$ with $K_0 = \frac{\pi^2 N_m n_Q R k_B}{6\bar\nu}\ln(1 + \bar\nu q_{\max}^2/m)$, giving $-\partial^2 F_{\rm th}/\partial T^2 = K_0[2\gamma + 4T\gamma' + T^2\gamma'']$ (verified to $4\times 10^{-4}$ at $0.02\text{ K}$). For Caprara et al.'s logarithmic ansatz $\gamma(p_c, T) = A^{-1}[C + \ln(1+T_0/T)]$, all four prescriptions ($-\partial^2 F/\partial T^2$, $dS_{\rm LW}/dT$, $(du_B/dT)/T$, fixed-$\gamma$) share the exact same leading logarithmic slope $B_{\rm diss} = 2K_0/A$.
   - Audited Caprara et al.'s parameters ($m = 10\text{ meV}, \bar\nu = 10^3\text{ meV}, \bar\Omega = 30\text{ meV}$) in full:
     - Their printed $\rho_B(\omega)$ (which, after removing an extraneous $\gamma$ typo in the $\arctan$ denominator affecting low-$T$ $C/T$ by $0.13\%$, integrates to $2.000000$—i.e., 1 complex field integrated over $q$ in radians with 4 pockets $q_{\max}^2 = \pi$ and $\xi = 10a$, $K_0^{\rm (printed)} = 1.374\text{ mJ mol}^{-1}\text{K}^{-2}$) gives $\gamma(0.5\text{ K}) = 124.78\text{–}139.93\text{ mJ mol}^{-1}\text{K}^{-2}$ at Nd-LSCO $p=0.24$, overshooting Michon et al.'s $\sim 18.3\text{ mJ mol}^{-1}\text{K}^{-2}$ by **$6.82\text{–}7.65\times$** and quantitatively reproducing their empirical Fig. 2 rescaling factor of **$6.9$**.
     - Exact unit-normalized 1-real-field BZ integration in their stated r.l.u. units ($\xi^{-1} = \sqrt{m/\bar\nu} = 0.1\text{ r.l.u.} \implies \xi = 1.59a$) yields $K_0 = 4.115$ ($n_Q=1$) and $10.336\text{ mJ mol}^{-1}\text{K}^{-2}$ ($n_Q=4$), overshooting experiment by **$20.11\text{–}22.54\times$** ($n_Q=1$) or **$49.37\text{–}55.33\times$** ($n_Q=4$) at $0.5\text{ K}$.
     - Derived the **unrescaled amplitude vs. $T_{\rm FL}$ tension** (Eq. 26): matching $B_{\rm exp} = 2.5\text{–}3.2\text{ mJ mol}^{-1}\text{K}^{-2}$ *without* an overall rescaling factor restricts $d\gamma/d\ln(1/T) = B_{\rm exp}/(2K_0) = 0.121\text{–}0.155$ ($n_Q=4$), $0.304\text{–}0.389$ ($n_Q=1$), or $0.910\text{–}1.165$ (printed radians formula), leaving $\omega_0(0.5\text{ K}) = m/\gamma(0.5\text{ K}) = 6.83\text{–}7.34\text{ meV}$ ($79\text{–}85\text{ K}$), $4.62\text{–}5.24\text{ meV}$ ($54\text{–}61\text{ K}$), or $2.23\text{–}2.68\text{ meV}$ ($26\text{–}31\text{ K}$) $\gg 0.5\text{ K}$—far too high to extend semiclassical $T$-linear resistivity down to $1\text{–}5\text{ K}$ without a microscopic origin for the $7\text{–}54\times$ spectral-weight suppression or a stiffer $\bar\nu$.
   - Applied Theorem 2C to **Zhu et al. (2023) LSCO $p=0.22$ spin fluctuations** at fixed $\xi = 19\,\text{\AA}$: showing that a mild logarithmic slowing down $1/(\hbar\Gamma_\delta(T)) = 1/4.6 + 0.02274\ln(26/T)$ ($\hbar\Gamma_\delta: 4.60 \to 3.26\text{ meV}$ over $26 \to 0.5\text{ K}$) reproduces Girod et al.'s $B = 2.0\text{ mJ mol}^{-1}\text{K}^{-2}$ **without rescaling** ($B_{\rm eff}(0.5\text{–}2\text{ K}) = 2.04$, $B_{\rm eff}(2\text{–}10\text{ K}) = 2.46$), though leaving $\hbar\Gamma_\delta(0.5\text{ K}) = 3.26\text{ meV} \approx 38\text{ K} \gg 0.5\text{ K}$ and lacking a microscopic derivation.

| Item | Previous Submission | Revised Submission |
|---|---|---|
| Scope of fixed-parameter channel tests | Claimed *"falsifies every published finite-$\xi$ bosonic channel"* | Restricted explicitly to fixed-$(T, B)$ extrapolations (plus constant-$\gamma$ $T$-dependent $\omega_0(T)$ for Arpaia et al.) |
| Surviving hypotheses | Two-way: **H1** vs **H2** only | Three-way: **H1** (clean $z=2$ diverging $\xi$), **H2** ($T$-independent flat $P(\Gamma)$), **H3** (growing damping $\gamma(T) \propto \ln(1/T)$ at fixed $\xi$, Theorem 2C) |
| Caprara et al. (`2012.11697`) | Not cited or analyzed | Cited (#8), proved analytically (Theorem 2C), audited across all 4 prescriptions (reproducing $6.9\times$ rescaling; $20\text{–}55\times$ r.l.u. overshoot; unrescaled $\omega_0(0.5\text{ K}) = 26\text{–}85\text{ K}$) |

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** Withdraw or rederive the exclusion of classical Arrhenius spin freezing in Theorem 2B: it inserts a temperature-dependent rate $\Gamma(T)$ into a heat-capacity formula for temperature-independent $\Gamma$, and it counts about half a $k_B$ per component from modes whose relaxation times at $0.5\text{ K}$ vastly exceed any measurement time, so the resulting $1/T$ behaviour is not an established prediction of those spin-glass fits.

### What Was Changed

1. **Withdrew the invalid equilibrium $1/T$ Arrhenius exclusion from Theorem 2B (`SOLUTION.md` `## Result`, `## Derivation` Sec. 2.1 & 2.4, `## Comparison with known results`; `verify.py` Sec. 4):**
   - Removed the old Arrhenius bullet from Theorem 2B and deleted the stale $\gamma(0.5\text{ K})/\gamma(10\text{ K}) = 20.3\text{–}28.4\times$ calculation from both `SOLUTION.md` and `verify.py`.
   - Restricted **Theorem 2B** strictly to **$T$-independent** quantum relaxation-rate distributions $P(\Gamma)$ (adding an explicit proof note that active modes in **H2** at $\hbar\Gamma \sim k_B T$ have $\tau \sim 1.53 \times 10^{-11}\text{ s}$ at $0.5\text{ K} \ll \tau_{\rm meas}$ and are fully equilibrated).
   - Added an explicit caveat in Lemma 2.1 (Sec. 2.1) that Eq. (10) holds strictly for $T$-independent $\Gamma$ and does **not** equal $-T d^2 F_{\rm th}/dT^2$ when $\Gamma = \Gamma(T)$.

2. **Replaced the withdrawn calculation with a physically valid non-equilibrium AC-calorimetric timescale audit (`SOLUTION.md` Sec. 2.4 Remark; `verify.py` Sec. 4C):**
   - Extracted the exact AC calorimetry measurement frequency directly from Michon et al. (2019, Methods p. 22): $f = 0.5\text{–}20\text{ Hz}$ (temperature oscillation at $2\omega = 4\pi f$), giving $\tau_{\rm meas} = (4\pi f)^{-1} = 4.0\text{ ms}\text{ to }0.16\text{ s}$ ($\ln(\tau_{\rm meas}/\tau_\infty) = 24.41\text{–}28.10$, barrier freezing cutoff $E_{\rm cut}(0.5\text{ K}) = 12.2\text{–}14.0\text{ K}$, or $16.1\text{ K}$ for a $10\text{ s}$ pulse).
   - Computed exact median relaxation times and dynamically frozen barrier fractions ($\tau > \tau_{\rm meas}$) for the published truncated-Gaussian barrier distributions:
     - **Missiaen et al. (2025, Eu-LSCO $p=0.21$, $E_0 = 70\text{ K}, \Delta E_0/E_0 = 0.3$):** median $\tau(0.5\text{ K}) = 6.33 \times 10^{47}\text{ s}$, **$99.7\%$** dynamically frozen at $0.5\text{ K}$ ($99.5\%$ at $10\text{ s}$); **$74.5\text{–}84.4\%$** frozen even at $2.0\text{ K}$ (median $\tau = 159\text{ s}$).
     - **Campbell et al. (2025, LSCO $p=0.168$, $E_0 = 19.9\text{ K}, \Delta E_0/E_0 = 0.8$):** median $\tau(0.5\text{ K}) = 1.93 \times 10^4\text{ s}$, **$71.9\text{–}76.7\%$** dynamically frozen at $0.5\text{ K}$ ($66.4\%$ at $10\text{ s}$).
     - Noted explicitly Campbell et al. Fig. S5's own warning that LSCO $p = 0.188$ shows no $\Delta v/v$ minimum and its formal $E_0 = 13.9\text{ K}$ fit is unreliable ($E_0 \approx 0$).
   - Stated honestly that frozen clusters drop out of the AC calorimetric response rather than producing $1/T$, so NMR/ultrasound Arrhenius barrier fits alone do not predict $C(T)/T$ without a microscopic level-splitting distribution $P(\Delta E)$ and non-equilibrium response model, while noting the empirical evidence that glassy freezing terminates at $p^*$ in La-214 (absent in LSCO $p=0.22\text{–}0.25$ and Bi2201) and suppresses strange-metal $T$-linear resistivity when induced at $p = 0.188$ (Campbell et al. 2025).

| Item | Previous Submission | Revised Submission |
|---|---|---|
| Theorem 2B scope | Applied constant-$\Gamma$ $\mathcal{K}(y)$ to $T$-dependent Arrhenius $\Gamma(T)$ | Restricted strictly to $T$-independent $P(\Gamma)$; invalid Arrhenius $1/T$ exclusion withdrawn |
| Arrhenius spin-glass numbers | $\gamma(0.5)/\gamma(10) = 20.3\text{–}28.4\times$ ($1/T$ divergence) — **withdrawn** | Dynamically frozen fractions at $0.5\text{ K}$: $99.7\%$ (Missiaen $p=0.21$, median $\tau = 6.33\times 10^{47}\text{ s}$) and $71.9\text{–}76.7\%$ (Campbell $p=0.168$, median $\tau = 1.93\times 10^4\text{ s}$) on Michon's $4.0\text{ ms}\text{–}0.16\text{ s}$ AC timescale |

---

## Response to Reviewer Request 3

> **Reviewer Request 3:** State that the $1.58$ to $1.79$ times shrinkage of the correlation lengths (stated in the title and Theorem 1 discussion) assumes the velocity $c$ is the same at all dopings compared, which the momentum-integrated fits at the ordering wavevector do not determine, and either justify this or claim only that $m$ alone does not show a diverging length.

### What Was Changed

1. **Reframed Theorem 1 unconditionally in velocity-scaled form (`SOLUTION.md` `## Result`, `## Claim`, `## Derivation` Sec. 1.1–1.3, `## Comparison with known results`; `verify.py` Sec. 1):**
   - Explicitly stated in Sec. 1.1 that because all 14 fits in `arXiv:2602.11011` (`Fig_s8`) are momentum-integrated at $q \equiv |\mathbf{q}_\| - \mathbf{Q}| = 0$, the term $c^2 q^2$ vanishes identically (confirmed also by Huang et al., *PRX* 2021, line 196), so the fits determine $(m, \Gamma)$ alone and **do not measure or constrain $c(x, T)$**.
   - Stated **Theorem 1** unconditionally in terms of velocity-scaled quantities: $\kappa c = \sqrt{m^2+\Gamma^2} \ge \Gamma$ and $\xi_2/c < \xi_{\text{stat}}/c = 1/\sqrt{m^2+\Gamma^2} \le 1/\Gamma$ ($c/\xi_2(0,\Gamma,0) = \sqrt{3}\Gamma$), proving that **$m$ alone does not determine or show a diverging spatial correlation length** (vanishing $m \to 0$ at finite $\Gamma > 0$ never yields a diverging $\xi$ unless $c \to \infty$).
   - Relabeled Table 1B in both `SOLUTION.md` and `verify.py` as velocity-normalized ratios $(\xi_{\text{stat}}/c)$, $(\xi_2/c)$, and $(\xi_{\text{HW}}/c)$, stating explicitly that the **$1.582\times$, $1.708\times$, and $1.792\times$** shrinkage applies unconditionally to $\xi/c$, and applies to the **physical** correlation lengths $\xi$ **under the assumption of a doping-independent velocity $c$**—the same implicit assumption required to interpret Huang et al.'s $m(0.120)/m(0.182) = 2.381$ as a $2.381\times$ growth of $\xi$.

2. **Added explicit velocity-dependence sensitivity bounds (`SOLUTION.md` Sec. 1.3; `verify.py` Sec. 1B):**
   - Quantified the doping increase in $c(x)$ required between $x = 0.120$ and $x = 0.182$ ($T = 24\text{ K}$) to overturn the constant-$c$ shrinkage:
     - Keeping physical $\xi$ merely **constant** requires $c(0.182)/c(0.120) = 1.582\times$ ($\xi_{\text{stat}}$), $1.708\times$ ($\xi_2$), or $1.792\times$ ($\xi_{\text{HWHM}}$).
     - Recovering Huang et al.'s claimed **$2.381\times$ growth** requires $c(0.182)/c(0.120) = 3.767\times$ ($\xi_{\text{stat}}$), $4.066\times$ ($\xi_2$), or $4.265\times$ ($\xi_{\text{HWHM}}$).
     - Achieving a **diverging** $\xi$ at finite $\Gamma \approx 26\text{ meV}$ requires $c(x \to x_c) \to \infty$.
   - Noted qualitatively that Fig. 3(f) of `arXiv:2602.11011` shows the momentum peak near $q_\| = 0.235$ broadening and flattening from $x = 0.12$ to $0.18$ (while Fig. S1 intensity drops $\sim 5\times$), consistent with no rapid surge in $c(x)$, while emphasizing that $c(x)$ is not quantitatively fitted there.

| Item | Previous Submission | Revised Submission |
|---|---|---|
| Theorem 1 / Title claim | Unconditional $1.58\text{–}1.79\times$ shrinkage of $\xi$ | Unconditional: $c/\xi$ increases $1.582\text{–}1.792\times$ and $m$ alone does not show diverging $\xi$; physical $\xi$ shrinks $1.58\text{–}1.79\times$ **under constant $c$** |
| Sensitivity to $c(x)$ | Not quantified | Quantified: $c(0.182)/c(0.120) = 1.582\text{–}1.792\times$ for constant $\xi$, $3.767\text{–}4.265\times$ for claimed $2.381\times$ growth, $c \to \infty$ for divergence |

---

## Bibliographic Corrections

Direct verification of all 15 primary sources against arXiv metadata and source files caught and corrected three inaccurate citations in the previous `SOLUTION.md` and added Caprara et al. (`2012.11697`):
- **Added Source #8:** S. Caprara, C. Di Castro, G. Mirarchi, G. Seibold & M. Grilli, *Dissipation-driven strange metal behavior*, *Commun. Phys.* **5**, 10 (2022), `https://arxiv.org/abs/2012.11697`.
- **Corrected Source #9 (was #8):** Full author list for H. Y. Huang et al., *Phys. Rev. X* **11**, 041038 (2021), `https://arxiv.org/abs/2108.11425`.
- **Corrected Source #11 (was #10):** A. Missiaen, H. Mayaffre, S. Krämer, D. Zhao, Y. B. Zhou, T. Wu, X. H. Chen, S. Pyon, T. Takayama, H. Takagi, D. LeBoeuf & M.-H. Julien, *Spin-stripe order tied to the pseudogap phase in $\text{La}_{1.8-x}\text{Eu}_{0.2}\text{Sr}_x\text{CuO}_4$*, *Phys. Rev. X* **15**, 021010 (2025), `https://arxiv.org/abs/2411.01907` (previous submission had an erroneous author list and title).
- **Corrected Source #12 (was #11):** D. J. Campbell, M. Frachet, V. Oliviero, T. Kurosawa, N. Momono, M. Oda, J. Chang, D. Vignolles, C. Proust & D. LeBoeuf, *Strange metal from spin fluctuations in a cuprate superconductor*, *Nat. Phys.* (2025), `https://arxiv.org/abs/2412.03720` (previous submission had an inaccurate title and truncated author list).
- **Corrected Source #14 (was #13):** K. Ishida, S. Hosoi, Y. Teramoto, T. Usui, Y. Mizukami, K. Itaka, Y. Matsuda, T. Watanabe & T. Shibauchi, *Divergent nematic susceptibility near the pseudogap critical point in a cuprate superconductor*, *J. Phys. Soc. Jpn.* **89**, 064707 (2020), `https://arxiv.org/abs/1908.07167` (previous submission had an incorrect author list).

## Verification Check

Every numerical value reported in `SOLUTION.md` and `CHANGES.md` is reproduced and asserted by `/workspace/submission/PC-003326/verify.py` (Python 3 + stdlib, `numpy`, `scipy` only; zero network calls; runtime $\approx 45\text{ s}$; exit code `0`, zero warnings).
