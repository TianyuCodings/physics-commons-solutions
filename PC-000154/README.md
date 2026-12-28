# PC-154: Absolute mass scale of the three light neutrinos

## Result

We establish the first unified **December 2026** multi-probe determination of the absolute light-neutrino mass scale—combining all three post-JUNO 207.2-day global oscillation fits (NuFIT 7.0, Bari 2026, Valencia 2026), KATRIN KNM1–5 tritium $\beta$-decay spectroscopy, the complete 2025–Dec 2026 hierarchy of cosmological $\sum m_\nu$ likelihoods (including DESI DR2, Planck PR4, ACT DR6, Aug 2026 SPT-3G D1 quadratic-estimator lensing, and Jul 2026 dark-energy-independent bounds), and Majorana $0\nu\beta\beta$ constraints with Jun 2026 ab-initio VS-IMSRG nuclear matrix elements—together with three exact analytical theorems and a primary-literature errata audit.

### 1. Sharp Post-JUNO 207.2-day Physical Floors & Primary-Literature Errata

Across all three December 2026 post-JUNO oscillation fits (using NuFIT 7.0 ATM-tables as primary reference; full cross-fit spread across NuFIT 7.0 ATM-tables/ATM-IC23, Bari 2026, and Valencia 2026 in brackets):
- **Normal Ordering (NO, strongly favored at $\Delta\chi^2_{\rm IO-NO} = 14.1\text{--}15.3$, $B_{\rm osc} = 1{,}153\text{--}2{,}101$):**
  $$\Sigma_{\min}^{\rm NO} = 58.691 \pm 0.146\,\mathrm{meV}\;[58.674\text{--}58.772\,\mathrm{meV}], \qquad m_{\beta,\min}^{\rm NO} = 8.842 \pm 0.085\,\mathrm{meV}\;[8.800\text{--}8.857\,\mathrm{meV}],$$
  with NO Majorana cancellation funnel $m_1 \in [2.24, 6.33]\,\mathrm{meV}$ ($[2.24\text{--}2.28,\,6.28\text{--}6.34]\,\mathrm{meV}$). Relative to pre-JUNO NuFIT 6.0 ($58.784 \pm 0.227\,\mathrm{meV}$), JUNO 207.2d shrinks $\sigma(\Sigma_{\min}^{\rm NO})$ by **1.55×**.
- **Inverted Ordering (IO):**
  $$\Sigma_{\min}^{\rm IO} = 99.351 \pm 0.403\,\mathrm{meV}\;[99.351\text{--}99.773\,\mathrm{meV}], \qquad m_{\beta,\min}^{\rm IO} = 48.971 \pm 0.200\,\mathrm{meV}\;[48.971\text{--}49.180\,\mathrm{meV}],$$
  with exact Majorana minimum $m_{\beta\beta,\min}^{\rm IO} = 18.70\,\mathrm{meV}$ ($18.70\text{--}18.78\,\mathrm{meV}$), attained at **non-zero** $m_3^* = 2.85\,\mathrm{meV}$ rather than $m_3 = 0$ ($18.73\,\mathrm{meV}$). Post-JUNO $|\Delta m^2_{32}|$ shifts $\Sigma_{\min}^{\rm IO}$ **upward by $+0.43\text{ to }+0.85\,\mathrm{meV}$** over NuFIT 6.0 ($98.922\,\mathrm{meV}$), making the $0.42\,\mathrm{meV}$ inter-group spread now exceed intra-group $1\sigma$ precision ($0.32\text{--}0.35\,\mathrm{meV}$).
- **Primary-literature errata identified and corrected:**
  1. **NuFIT 7.0 (`arXiv:2612.27390`, Sec. 4):** Prints $0.00086\,\mathrm{eV} \le m_{\nu_e} \le 0.4\,\mathrm{eV}$ for NO—an exact **factor-of-10 decimal-point error** relative to the true 95% CL lower edge $0.00866\,\mathrm{eV}$ ($8.662\,\mathrm{meV}$; $3\sigma$ worst corner $8.435\,\mathrm{meV}$), visually confirmed against their own Fig. 10 (`fig-region-mbeta-K.pdf`)—alongside missing $\mathrm{eV}^2$ units on KATRIN $m_{\nu_e}^2$ and outdated GERDA citation.
  2. **Jimenez et al. (`arXiv:2606.18987`, Sec. 2):** States $\Delta\chi^2 = 9.4$ yields $e^{\Delta\chi^2/2} \simeq 21$ (true value: $e^{4.7} = 109.95$; $21.12 = e^{6.1/2}$ is NuFIT 6.0) and prints inverted-ordering splittings $|\Delta m^2_{31}| = 2.515\times 10^{-3} > |\Delta m^2_{32}| = 2.484\times 10^{-3}\,\mathrm{eV}^2$, violating $m_2 > m_1$ ($\Delta m^2_{31} - \Delta m^2_{32} = +\Delta m^2_{21} > 0$).

### 2. Three Exact Analytical Theorems

- **Theorem 1 (Exact Ferrari Quartic Inversion & $2.8\,\mu\mathrm{eV}$ IO Closed-Form Sandwich):** Solving $\Sigma = m_{\min} + \sqrt{m_{\min}^2 + a} + \sqrt{m_{\min}^2 + b}$ reduces identically to a quartic with closed-form Ferrari solution accurate to $< 10^{-14}\,\mathrm{eV}$ across $[0, 10]\,\mathrm{eV}$. Minkowski and Cauchy–Schwarz inequalities yield the elementary two-sided closed-form sandwich
  $$\max\!\left(0,\;\frac{\Sigma - \Sigma_{\min}}{3},\;\frac{-\Sigma + \sqrt{\max(0, 4\Sigma^2 - 6(a+b))}}{3}\right) \le m_{\min}(\Sigma) \le \frac{-\Sigma + \sqrt{4\Sigma^2 - 3\Sigma_{\min}^2}}{3},$$
  whose global width over all $\Sigma \ge \Sigma_{\min}$ is **$\le 2.8\,\mu\mathrm{eV}$ ($0.0028\,\mathrm{meV}$) in IO** and $\le 7.52\,\mathrm{meV}$ in NO.
- **Theorem 2 (Universal Mass-Ordering Separation & DE-Independent Falsification Corollary):** Across the entire $3\sigma$ Dec 2026 union of PMNS parameters, the line $\Sigma = 3 m_\beta$ globally separates the two orderings for **every** $m_{\min} \ge 0$:
  $$\Sigma_{\rm NO}(m_{\min}) > 3\,m_\beta^{\rm NO}(m_{\min}) \quad (\forall\,m_{\min}\ge 0), \qquad \Sigma_{\rm IO}(m_{\min}) < 3\,m_\beta^{\rm IO}(m_{\min}) \quad (\forall\,m_{\min}\ge 0).$$
  Combining this with Qu et al.'s late-Universe-free cosmological bound ($\Sigma < 0.41\,\mathrm{eV}$, `arXiv:2607.24742`) proves that any direct kinematic detection at **$m_\beta > 139.5\,\mathrm{meV}$ (IO, conservative) or $m_\beta > 133.8\,\mathrm{meV}$ (NO)**—including any positive detection at KATRIN's final 1000-day target ($0.30\,\mathrm{eV} \Rightarrow \Sigma \in [896.2, 903.9]\,\mathrm{meV} > 2.18\times 0.41\,\mathrm{eV}$)—strictly falsifies standard relic-neutrino cosmology **independently of dark energy**.
- **Theorem 3 (Goodness-of-Fit Blindness of Boundary Bayes Factors):** For a Gaussian cosmological likelihood $\mathcal{N}(\mu_0, \sigma^2)$ with negative-mass pull $\mu_0 < \Sigma_{\min}^{\rm NO}$, the pure cosmological Bayes factor $B_{\rm NO/IO}^{\rm cosmo}$ grows **exponentially** with $z_{\rm NO} = (\Sigma_{\min}^{\rm NO}-\mu_0)/\sigma$ (satisfying $\ln B_{\rm NO/IO}^{\rm cosmo}(\text{flat }\Sigma) > \frac{\Delta_{\rm floor}(\bar\Sigma_{\min}-\mu_0)}{\sigma^2}$) even as the physical goodness-of-fit $p_{\rm NO} = \Phi(-z_{\rm NO})$ collapses super-exponentially. Separating the 3 multiplicative factors $B_{\rm tot} = B_{\rm osc} \times B_{\rm prior\text{-}vol} \times B_{\rm cosmo\text{-}data}$ reveals that the SJPV hierarchical prior embeds a **$7.38\times$ ($\ln B_{\rm prior} = 1.9993$) prior-volume penalty against IO with zero cosmological data**, and that after JUNO 207.2d **terrestrial oscillations alone ($B_{\rm osc} = 1{,}153\text{--}2{,}101$) supply $73\text{--}99\%$ of $\ln B_{\rm tot}$**, rendering Normal Ordering decisive ($B_{\rm tot} = 1.3\times 10^3\text{--}2.8\times 10^4$) regardless of the $\Lambda$CDM neutrino-mass anomaly.

### 3. Assumption-Stratified Mass-Eigenstate Bounds (December 2026)

Consistent 95% CL (and 90% CL for KATRIN) physical eigenstate ranges $(m_1, m_2, m_3)$ and $(m_\beta, \Sigma)$ under NuFIT 7.0 (ATM-tables) combined with KATRIN KNM1–5 and each cosmological / Majorana assumption tier:

| Assumption Tier & Statistical Prescription | $\Sigma$ (NO) [meV] | $m_1$ (NO) [meV] | $m_2$ (NO) [meV] | $m_3$ (NO) [meV] | $m_\beta$ (NO) [meV] | $m_3$ (IO) [meV] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **T0: Lab-only KATRIN 90% LT** ($m_\beta<0.450$ eV) | $[58.7,\,1352.6]$ | $[0,\,449.9]$ | $[8.63,\,450.0]$ | $[50.1,\,452.7]$ | $[8.84,\,450.0]$ | $[0,\,447.3]$ |
| **T0: Lab-only KATRIN 90% FC** ($m_\beta<0.310$ eV) | $[58.7,\,933.8]$ | $[0,\,309.9]$ | $[8.63,\,310.0]$ | $[50.1,\,313.9]$ | $[8.84,\,310.0]$ | $[0,\,306.1]$ |
| **T0: Lab-only KATRIN 95% LT / FC** | $\le 1475.4\,/\,1062.3$ | $\le 490.9\,/\,352.9$ | $\le 491.0\,/\,353.0$ | $\le 493.5\,/\,356.4$ | $\le 491.0\,/\,353.0$ | $\le 488.6\,/\,349.6$ |
| **T1: Late-Universe-Free** (Qu 2026 + KATRIN, Bayes $m_0$) | $[58.7,\,401.2]$ | $[0,\,130.5]$ | $[8.63,\,130.8]$ | $[50.1,\,139.8]$ | $[8.84,\,130.8]$ | $[0,\,130.5]$ |
| **T2: Free-Streaming-Only** (DESI FS+BBN+$n_{s,10}$, Bayes $m_0$) | $[58.7,\,375.3]$ | $[0,\,121.7]$ | $[8.63,\,122.0]$ | $[50.1,\,131.6]$ | $[8.84,\,122.0]$ | $[0,\,121.8]$ |
| **T3A: $w_0 w_a$CDM** (DESI DR2+CMB, FC($O$) / Bayes $m_0$) | $\le 178.9\,/\,181.4$ | $\le 52.7\,/\,53.7$ | $[8.63,\,53.4\text{--}54.3]$ | $[50.1,\,72.7\text{--}73.4]$ | $[8.84,\,53.5\text{--}54.4]$ | $\le 48.4\,/\,52.8$ |
| **T3B: $\Lambda$CDM+$\Omega_k$** (`2603.13208`, Bayes $m_0$) | $[58.7,\,118.8]$ | $[0,\,29.7]$ | $[8.63,\,30.9]$ | $[50.1,\,58.2]$ | $[8.84,\,31.0]$ | $[0,\,29.8]$ |
| **T3C: $\Lambda$CDM+$A_{\rm lens}$** (`2511.01967`, Bayes $m_0$) | $[58.7,\,172.8]$ | $[0,\,50.5]$ | $[8.63,\,51.2]$ | $[50.1,\,71.1]$ | $[8.84,\,51.3]$ | $[0,\,50.8]$ |
| **T4A: $\Lambda$CDM SPT-3G D1 QE** (`2608.31136`, FC(0)) | $[58.7,\,63.0]$ | $[0,\,3.5]$ | $[8.63,\,9.3]$ | $[50.1,\,50.2]$ | $[8.84,\,9.5]$ | EMPTY |
| **T4A: $\Lambda$CDM SPT-3G D1 QE** (FC($O$) / Bayes $m_0$) | $\le 87.7\,/\,102.3$ | $\le 16.4\,/\,22.8$ | $[8.63,\,18.6\text{--}24.4]$ | $[50.1,\,52.7\text{--}55.0]$ | $[8.84,\,18.7\text{--}24.5]$ | $\le 15.4\,/\,23.3$ |
| **T4B: $\Lambda$CDM DESI+PR4 CamSpec** (FC(0) [breach]) | $\le 52.4$ (**EMPTY**) | EMPTY | EMPTY | EMPTY | EMPTY | EMPTY |
| **T4B: $\Lambda$CDM DESI+PR4 CamSpec** (FC($O$) / LT(0)) | $\le 82.9\,/\,84.3$ | $\le 14.2\,/\,14.9$ | $[8.63,\,16.6\text{--}17.2]$ | $[50.1,\,52.0\text{--}52.2]$ | $[8.84,\,16.8\text{--}17.3]$ | $\le 13.7\,/\,\text{EMPTY}$ |
| **T4B: $\Lambda$CDM DESI+PR4 CamSpec** (Bayes $m_0$ / LT($O$)) | $\le 97.1\,/\,143.0$ | $\le 20.6\,/\,39.2$ | $[8.63,\,22.3\text{--}40.2]$ | $[50.1,\,54.1\text{--}63.6]$ | $[8.84,\,22.4\text{--}40.2]$ | $\le 21.2\,/\,46.9$ |
| **TM: Majorana $0\nu\beta\beta$** (VS-IMSRG $77\text{--}132$ meV; 90%) | $\le 646.9\text{--}1100.6$ | $\le 213.6\text{--}365.7$ | $\le 213.8\text{--}365.8$ | $\le 219.4\text{--}369.1$ | $\le 213.8\text{--}365.8$ | $\le 206.7\text{--}361.2$ |

- **Key physical resolution of the $\Lambda$CDM crisis:** (i) Applying KATRIN's own **Lokhov–Tkachov** sensitivity floor (`LT(0)`) to DESI DR2 CamSpec removes the artificial floor breach ($\Sigma < 84.3\,\mathrm{meV}$ vs FC(0) $52.4\,\mathrm{meV}$); (ii) **Aug 2026 SPT-3G D1 QE lensing** (`2608.31136`) restores a **non-empty** $\Lambda$CDM FC(0) physical window ($m_1 \le 3.5\,\mathrm{meV}$, $\Sigma \in [58.7, 63.0]\,\mathrm{meV}$, $z_{\rm NO} = 1.91\sigma$); and (iii) confronting the optical-depth solution ($\Sigma_{\rm eff}(\tau) = -0.2668 + 3.079\,\tau$, requiring $\tau \ge 0.0878$ for $1\sigma$ and $\tau \ge 0.0700$ for $2\sigma$ NO consistency) with **Dec 2026 ACT+SPT kSZ+Ly$\alpha$ bounds** ($\tau < 0.0686$ / $<0.0663$, `2612.07860`) reveals a **$2.21\text{--}2.34\sigma$ direct two-sided squeeze** on monotonic Pop II reionization, favoring late-time dark energy ($w_0 w_a$CDM, $z_{\rm NO} = 0.44\sigma$), lensing systematics ($A_{\rm lens}$, $z_{\rm NO} = 0.90\sigma$), or mild curvature ($\Omega_k$, $z_{\rm NO} = 1.34\sigma$) as the leading relief channels.

## Claim

partial result

## Which open part

PC-000154 (*Absolute mass scale of the three light neutrinos*) asks to determine an absolute mass scale $(m_1, m_2, m_3)$ consistent with neutrino oscillations, tritium $\beta$-decay kinematics ($m_\beta$), and cosmology ($\sum m_\nu$) under explicit model assumptions. Because no laboratory or cosmological experiment as of December 2026 has achieved a model-independent $5\sigma$ detection of $m_{\min} > 0$, an exact point determination remains experimentally open. This work advances the open problem on four concrete, previously unresolved fronts:

1. **First post-JUNO 207.2-day multi-probe synthesis (Dec 2026):** Unifies all three Dec 2026 oscillation global fits (`2612.27390`, `2612.34662`, `2612.18488`) with KATRIN KNM1–5 (`2406.13516`), Aug 2026 SPT-3G D1 QE lensing (`2608.31136`), Jul 2026 DE-independent cosmology (`2607.24742`), Dec 2026 kSZ+Ly$\alpha$ optical-depth bounds (`2612.07860`), and Jun 2026 ab-initio VS-IMSRG $0\nu\beta\beta$ NMEs (`2606.09288`), correcting primary-literature errata in `2612.27390` and `2606.18987`.
2. **Exact algebraic inversion & ordering-separation geometry:** Proves exact closed-form Ferrari inversion $m_{\min}(\Sigma)$, a $2.8\,\mu\mathrm{eV}$-accurate IO Minkowski–Cauchy–Schwarz sandwich, and the universal global separation $\Sigma_{\rm NO} > 3 m_\beta > \Sigma_{\rm IO}$ with its DE-independent falsification corollary.
3. **True physical-floor bounded frequentist & multi-prior Bayesian inference:** Computes exact Feldman–Cousins and Lokhov–Tkachov intervals bounded at the true oscillation floor $\Sigma \ge \Sigma_{\min}^{(O)}$ alongside five Bayesian priors across 18 cosmological likelihoods jointly with KATRIN.
4. **Statistical resolution of the cosmology–oscillation mass-ordering & optical-depth tensions:** Proves Goodness-of-Fit Blindness of boundary Bayes factors, isolates the hidden $7.38\times$ SJPV prior-volume odds, establishes post-JUNO oscillation dominance in $B_{\rm NO/IO}$, and quantifies the Dec 2026 $\tau$–$\Sigma$ no-go squeeze.

## Derivation

### 1. Post-JUNO 207.2-day Oscillation Floors, IO $m_{\beta\beta}$ Minimum, and Primary-Literature Errata

Given the mass-squared splittings $\Delta m^2_{21} = m_2^2 - m_1^2 > 0$ and $\Delta m^2_{3\ell}$ ($\ell = 1$ in NO with $\Delta m^2_{31} > 0$; $\ell = 2$ in IO with $\Delta m^2_{32} < 0$), the three mass eigenstates as functions of the lightest mass $m_0 \equiv m_{\min} \ge 0$ are
$$\text{NO: } (m_1, m_2, m_3) = \!\left(m_0,\,\sqrt{m_0^2+\Delta m^2_{21}},\,\sqrt{m_0^2+\Delta m^2_{31}}\right), \quad \text{IO: } (m_1, m_2, m_3) = \!\left(\sqrt{m_0^2+|\Delta m^2_{32}|-\Delta m^2_{21}},\,\sqrt{m_0^2+|\Delta m^2_{32}|},\,m_0\right).$$
With PMNS weights $w_1 = c_{13}^2 c_{12}^2$, $w_2 = c_{13}^2 s_{12}^2$, $w_3 = s_{13}^2$ ($\sum_{i=1}^3 w_i = 1$), the kinematic tritium $\beta$-decay observable $m_\beta^2 = \sum_{i=1}^3 w_i m_i^2$ is **strictly affine** in $m_0^2$:
$$m_\beta^2(m_0) = m_0^2 + \Delta_\beta^{(O)}, \qquad \Delta_\beta^{\rm NO} = c_{13}^2 s_{12}^2 \Delta m^2_{21} + s_{13}^2 \Delta m^2_{31}, \qquad \Delta_\beta^{\rm IO} = c_{13}^2\!\left(|\Delta m^2_{32}| - c_{12}^2 \Delta m^2_{21}\right).$$
Propagating split-normal $1\sigma$ distributions ($3\times 10^5$ draws) across all three Dec 2026 global fits (carefully accounting for Bari's $|\Delta m^2| = |\Delta m^2_{31}+\Delta m^2_{32}|/2$ and Valencia's $|\Delta m^2_{31}|$ IO convention via $|\Delta m^2_{32}| = |\Delta m^2_{31}| + \Delta m^2_{21}$) yields:

| Oscillation Global Fit (Dec 2026) | $\Delta\chi^2_{\rm IO-NO}$ | $\Sigma_{\min}^{\rm NO}$ [meV] | $\Sigma_{\min}^{\rm IO}$ [meV] | $m_{\beta,\min}^{\rm NO}$ [meV] | $m_{\beta,\min}^{\rm IO}$ [meV] | $m_{\beta\beta,\min}^{\rm IO}$ [meV] (@$m_3^*$) | NO Funnel [meV] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NuFIT 7.0 (ATM-tables)** [`2612.27390`] | $14.2$ | $58.691 \pm 0.146$ | $99.351 \pm 0.403$ | $8.842 \pm 0.085$ | $48.971 \pm 0.200$ | $18.70$ ($2.85$) | $[2.24,\,6.33]$ |
| **NuFIT 7.0 (ATM-IC23)** [`2612.27390`] | $5.0$ | $58.772 \pm 0.155$ | $99.773 \pm 0.350$ | $8.857 \pm 0.084$ | $49.180 \pm 0.174$ | $18.78$ ($2.86$) | $[2.24,\,6.34]$ |
| **Bari 2026** [`2612.34662`] | $15.3$ | $58.730 \pm 0.142$ | $99.613 \pm 0.322$ | $8.826 \pm 0.085$ | $49.104 \pm 0.160$ | $18.73$ ($2.84$) | $[2.28,\,6.34]$ |
| **Valencia 2026** [`2612.18488`] | $14.1$ | $58.674 \pm 0.155$ | $99.538 \pm 0.332$ | $8.800 \pm 0.084$ | $49.067 \pm 0.165$ | $18.75$ ($2.84$) | $[2.25,\,6.28]$ |
| *NuFIT 6.0 (pre-JUNO ref)* [`2410.05380`] | *$6.1$* | *$58.784 \pm 0.227$* | *$98.922 \pm 0.406$* | *$8.844 \pm 0.103$* | *$48.764 \pm 0.202$* | *$18.17$ ($2.89$)* | *$[2.35,\,6.46]$* |

For IO Majorana neutrinos, $m_{\beta\beta}^{\min,\rm IO}(m_3) = c_{13}^2(c_{12}^2 m_1(m_3) - s_{12}^2 m_2(m_3)) - s_{13}^2 m_3$ has negative slope $\left.\frac{d m_{\beta\beta}^{\min,\rm IO}}{dm_3}\right|_{m_3=0} = -s_{13}^2 < 0$, so the true minimum occurs at $m_3^* \approx \frac{s_{13}^2\sqrt{|\Delta m^2_{32}|}}{c_{13}^2\cos 2\theta_{12}} \approx 2.85\,\mathrm{meV}$ ($18.70\,\mathrm{meV}$ vs $18.73\,\mathrm{meV}$ at $m_3=0$).

**Audit of NuFIT 7.0 (`2612.27390`):** Direct evaluation of $\sqrt{c_{13}^2 s_{12}^2 \Delta m^2_{21} + s_{13}^2 \Delta m^2_{31}}$ gives $m_{\beta,\min}^{\rm NO} = 8.842 \pm 0.085\,\mathrm{meV}$, with 95% CL lower edge **$8.662\,\mathrm{meV}$ ($0.00866\,\mathrm{eV}$)** and $3\sigma$ corner $8.435\,\mathrm{meV}$. NuFIT 7.0 Sec. 4 prints $0.00086\,\mathrm{eV}$ (an exact $10.07\times$ decimal typo) despite plotting the true $\sim 8.7\,\mathrm{meV}$ plateau in their own Fig. 10.

### 2. Proof of Theorem 1 (Exact Ferrari Quartic Inversion & Minkowski–Cauchy–Schwarz Sandwich)

Write $\Sigma = x + \sqrt{x^2+a} + \sqrt{x^2+b}$ with $x \equiv m_0 \ge 0$, $0 < a \le b$, and $\Sigma \ge \Sigma_{\min} \equiv \sqrt{a} + \sqrt{b}$. Isolating $\sqrt{x^2+a}+\sqrt{x^2+b} = \Sigma - x$ and squaring twice eliminates both radicals identically:
$$2\sqrt{(x^2+a)(x^2+b)} = (\Sigma^2 - a - b) - 2\Sigma x - x^2 \implies 3x^4 - 4\Sigma x^3 + 2(a+b-\Sigma^2)x^2 + 4\Sigma(\Sigma^2-a-b)x + \left[4ab - (\Sigma^2-a-b)^2\right] = 0.$$
Because $f(x) = x + \sqrt{x^2+a} + \sqrt{x^2+b}$ is strictly increasing ($f'(x) = 1 + \frac{x}{\sqrt{x^2+a}} + \frac{x}{\sqrt{x^2+b}} \ge 1$) and continuous on $[0,\infty)$ with $f(0)=\Sigma_{\min}$ and $f(\infty)=\infty$, there is a **unique** physical root $x \in [0,\infty)$ for every $\Sigma \ge \Sigma_{\min}$. Depressing via $x = y + \Sigma/3$ yields $y^4 + py^2 + qy + r = 0$ solvable in closed form by Ferrari's resolvent cubic $z^3 + 2pz^2 + (p^2-4r)z - q^2 = 0$; selecting the unique root $x \ge 0$ satisfying $f(x) = \Sigma$ achieves machine precision ($7.1\times 10^{-15}\,\mathrm{eV}$ in NO, $5.3\times 10^{-15}\,\mathrm{eV}$ in IO across $m_0 \in [0, 10]\,\mathrm{eV}$).

For the closed-form elementary sandwich, apply Minkowski's inequality to $(x, \sqrt{a})$ and $(x, \sqrt{b})$ in $\mathbb{R}^2$:
$$\sqrt{x^2+a} + \sqrt{x^2+b} \ge \sqrt{(2x)^2 + (\sqrt{a}+\sqrt{b})^2} = \sqrt{4x^2 + \Sigma_{\min}^2},$$
with equality at $x=0$, as $x\to\infty$, and identically whenever $a=b$. Thus $\Sigma - x \ge \sqrt{4x^2 + \Sigma_{\min}^2} \implies 3x^2 + 2\Sigma x + (\Sigma_{\min}^2 - \Sigma^2) \le 0$, yielding the sharp upper bound $x \le \frac{-\Sigma + \sqrt{4\Sigma^2 - 3\Sigma_{\min}^2}}{3}$. Conversely, Cauchy–Schwarz gives $\sqrt{x^2+a}+\sqrt{x^2+b} \le \sqrt{2(2x^2+a+b)} = \sqrt{4x^2+2(a+b)}$, yielding $x \ge \frac{-\Sigma + \sqrt{\max(0, 4\Sigma^2 - 6(a+b))}}{3}$, while subadditivity $\sqrt{x^2+a} \le x + \sqrt{a}$ gives $x \ge (\Sigma-\Sigma_{\min})/3$. Because $a/b = |\Delta m^2_{31}|/|\Delta m^2_{32}| = 0.9703 \approx 1$ in IO, the Minkowski and Cauchy–Schwarz bounds coincide to within **$2.8\,\mu\mathrm{eV}$ globally across all $\Sigma \ge \Sigma_{\min}^{\rm IO}$**.

### 3. Proof of Theorem 2 (Universal Mass-Ordering Separation by $\Sigma = 3 m_\beta$)

Using $\sum_{i=1}^3 w_i = 1$, expand $\Sigma^2 - 9 m_\beta^2 = (m_1+m_2+m_3)^2 - 9(w_1 m_1^2 + w_2 m_2^2 + w_3 m_3^2)$.

- **Case 1 (NO, $0 \le m_1 < m_2 < m_3$):** Set $m_2 = m_1 + \alpha$, $m_3 = m_1 + \beta$ with $0 < \alpha < \beta$. The $m_1^2$ term cancels identically by PMNS unitarity ($9 - 9\sum w_i = 0$), leaving
  $$\Sigma_{\rm NO}^2 - 9(m_\beta^{\rm NO})^2 = 2m_1\left[(3 - 9w_2)\alpha + (3 - 9w_3)\beta\right] + \left[(1 - 9w_2)\alpha^2 + 2\alpha\beta + (1 - 9w_3)\beta^2\right].$$
  Across the union of all $3\sigma$ Dec 2026 ranges ($s_{12}^2 \in [0.2866, 0.3217]$, $s_{13}^2 \in [0.02046, 0.02405]$), we have $w_1 \ge 0.6620 > 5/9$, $w_2 \in [0.2797, 0.3151] \subset (1/9, 1/3)$, and $w_3 \le 0.02405 < 1/9$. Hence $3 - 9w_2 > 0$, $3 - 9w_3 > 0$, $1 - 9w_3 > 0$, and since $\beta > \alpha > 0$,
  $$(1 - 9w_2)\alpha^2 + 2\alpha\beta + (1 - 9w_3)\beta^2 > \left[4 - 9(w_2+w_3)\right]\alpha^2 = (9w_1 - 5)\alpha^2 > 0.$$
  Thus $\Sigma_{\rm NO}(m_1) > 3 m_\beta^{\rm NO}(m_1)$ strictly for **every** $m_1 \ge 0$.

- **Case 2 (IO, $0 \le m_3 < m_1 < m_2$):** Set $m_1 = m_3 + \gamma$, $m_2 = m_3 + \eta$ with $0 < \gamma < \eta$. Unitarity cancels $m_3^2$ identically, leaving
  $$9(m_\beta^{\rm IO})^2 - \Sigma_{\rm IO}^2 = 2m_3\left[(9w_1 - 3)\gamma + (9w_2 - 3)\eta\right] + \left[(9w_1 - 1)\gamma^2 - 2\gamma\eta + (9w_2 - 1)\eta^2\right].$$
  For the linear bracket, since $w_1 + w_2 = c_{13}^2$ and $\eta/\gamma = \frac{m_2-m_3}{m_1-m_3} \le \sqrt{\frac{|\Delta m^2_{32}|}{|\Delta m^2_{31}|}} \le 1.0448$ (union of $3\sigma$ ranges), while $3c_{13}^2 - 1 \ge 1.9278$:
  $$(9w_1 - 3)\gamma + (9w_2 - 3)\eta > (9c_{13}^2 - 3)\gamma - 3\eta = 3\gamma\left[(3c_{13}^2 - 1) - \eta/\gamma\right] > 0.$$
  For the quadratic form, $9w_1 - 1 > 4.95 > 0$, $9w_2 - 1 > 1.51 > 0$, and its discriminant satisfies $(9w_1 - 1)(9w_2 - 1) - 1 \ge 6.52 > 0$, so it is strictly positive definite for all $(\gamma,\eta)\ne (0,0)$. Thus $\Sigma_{\rm IO}(m_3) < 3 m_\beta^{\rm IO}(m_3)$ strictly for **every** $m_3 \ge 0$. $\square$

**DE-Independent Falsification Corollary:** Because $m_\beta^2 = m_0^2 + \Delta_\beta^{(O)}$ is invertible in closed form, any kinematic measurement $m_\beta$ implies $\Sigma \ge \Sigma_{\rm IO}(m_\beta)$ (and $\Sigma > 3 m_\beta$ under NO). Setting $\Sigma_{\rm IO}(m_\beta) = U_{\rm DE\text{-}free} = 0.41\,\mathrm{eV}$ (`2607.24742`) yields **$m_\beta > 139.46\,\mathrm{meV}$** ($133.84\,\mathrm{meV}$ in NO) as the sharp model-independent threshold above which standard cosmic-neutrino-background cosmology is falsified regardless of $w(a)$. Future Simons Observatory ($0.31\,\mathrm{eV}$) and CMB cosmic-variance-limit ($0.28\,\mathrm{eV}$) bounds lower this threshold to $107.07\,\mathrm{meV}$ and $97.49\,\mathrm{meV}$, respectively.

### 4. Boundary-Aware Frequentist (FC & LT) and 5-Prior Bayesian Multi-Probe Synthesis

For a Gaussian/parabolic cosmological likelihood $\mathcal{L}_{\rm cosmo}(\Sigma) \propto \exp\!\left[-\frac{(\Sigma - \mu_0)^2}{2\sigma^2}\right]$ (or split-normal with $(\sigma_+, \sigma_-)$) and physical boundary $\Sigma \ge \Sigma_{\rm bound}$ (with $\Sigma_{\rm bound} = 0$ for unconstrained degenerate neutrinos, or $\Sigma_{\rm bound} = \Sigma_{\min}^{(O)}$ for the true oscillation floor), define the standardized pull $z_{\rm obs} = (\mu_0 - \Sigma_{\rm bound})/\sigma_+$ and $\theta = (\Sigma - \Sigma_{\rm bound})/\sigma_+ \ge 0$:
- **Exact Feldman–Cousins (FC):** The log-likelihood ratio $-2\ln R(z;\theta)$ equals $(z-\theta)^2$ for $z\ge 0$ and $\theta^2 - 2z\theta$ for $z < 0$, yielding unique acceptance bounds $z_2 = \theta + \sqrt{c}$, $z_1 = \theta - \sqrt{c}$ ($c\le\theta^2$) or $(\theta^2-c)/(2\theta)$ ($c>\theta^2$) solving $\Phi(\sqrt{c}) - \Phi(z_1-\theta) = \mathrm{CL}$, inverted to $\Sigma_{\rm CL}^{\rm FC} = \Sigma_{\rm bound} + \sigma_+\theta_{\rm up}(z_{\rm obs})$.
- **Exact Lokhov–Tkachov (LT):** Uses symmetric belt $[\theta - z_{\rm sym}, \theta + z_{\rm sym}]$ for $\theta \ge z_{\rm sym} \equiv \Phi^{-1}((1+\mathrm{CL})/2)$ and one-sided $(-\infty, \theta + \Phi^{-1}(\mathrm{CL})]$ for $0 \le \theta < z_{\rm sym}$, giving $\Sigma_{\rm CL}^{\rm LT} = \max(\Sigma_{\rm bound}, \mu_0) + z_{\rm sym}\sigma_+$—guaranteeing exact coverage while preventing downward fluctuations ($\mu_0 < \Sigma_{\rm bound}$) from shrinking limits below sensitivity.

Crucially, calibration against DESI DR2 (`2503.14744`) proves that the **physical-region profile Gaussian** $(\mu_0 = -0.036, \sigma = 0.043\,\mathrm{eV})$ simultaneously reproduces DESI DR2's MCMC Bayesian 95% bound ($0.0639\,\mathrm{eV}$ vs $0.0642\,\mathrm{eV}$), its NO bound ($101.5\,\mathrm{meV}$ vs $101\,\mathrm{meV}$), and its FC(0) bound ($0.0524\,\mathrm{eV}$ vs $0.053\,\mathrm{eV}$), whereas the negative-mass MCMC parameter $\Sigma_{\rm eff} = -0.101^{+0.047}_{-0.056}\,\mathrm{eV}$ probes the asymmetric unphysical continuation. Similarly, calibrating Aug 2026 SPT-3G D1 QE lensing (`2608.31136`, $\Sigma < 0.072\,\mathrm{eV}$, $\sigma = 0.045\,\mathrm{eV}$) yields $\mu_{\rm cal} = -0.0275\,\mathrm{eV}$, reducing NO tension to $z_{\rm NO} = 1.91\sigma$ and lifting FC(0) to $63.0\,\mathrm{meV} > \Sigma_{\min}^{\rm NO}$. Combining $\mathcal{L}_{\rm cosmo}(\Sigma^{(O)}(m_0)) \times \mathcal{L}_{\rm KATRIN}(m_0^2 + \Delta_\beta^{(O)})$ across five priors (P1: flat $m_0 \in [0, 0.5\,\mathrm{eV}]$; P2: flat $\Sigma$; P3: flat $m_\beta^2$; P4: log-uniform $m_0 \in [10^{-5}, 0.5\,\mathrm{eV}]$; P5: exchangeable hierarchical log-normal SJPV on $[10^{-13}, 0.5\,\mathrm{eV}]$ with oscillation Jacobian $J_{\rm NO} = 4m_2 m_3$, $J_{\rm IO} = 4m_1 m_2$):

| Cosmological Dataset (+ KATRIN + NuFIT 7.0) | $z_{\rm NO}$ | $z_{\rm IO}$ | FC(0) [meV] | FC(NO) [meV] | LT(0) [meV] | LT(NO) [meV] | $B_{m_0}$ [meV] | $B_\Sigma$ [meV] | $B_{\log}$ [meV] | $B_{\rm cosmo}$ ($m_0 / \Sigma / \text{SJPV}_d$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **T4A:** DESI DR2+PR4 CamSpec (prof, `2503.14744`) | $2.20$ | $3.15$ | $52.4$ | $82.9$ | $84.3$ | $143.0$ | $97.1$ | $101.5$ | $69.9$ | $13.25\,/\,16.65\,/\,55.46$ |
| **T4B:** DESI DR2+PR4 CamSpec (eff, `2503.14744`) | $3.40$ | $4.26$ | $27.1$ | $76.4$ | $92.1$ | $150.8$ | $89.8$ | $93.8$ | $67.5$ | $27.08\,/\,33.36\,/\,124.98$ |
| **T4C:** SPT-3G D1 QE+ACT+PR4+DESI (`2608.31136`) | $1.91$ | $2.82$ | $63.0$ | $87.7$ | $88.2$ | $146.9$ | $102.3$ | $107.1$ | $71.5$ | $9.02\,/\,11.40\,/\,35.86$ |
| **T4D:** SPT-3G D1 MUSE+ACT+PR4+DESI (`2608.31136`) | $2.51$ | $3.46$ | $43.2$ | $80.1$ | $84.3$ | $143.0$ | $94.0$ | $98.2$ | $68.9$ | $17.46\,/\,21.82\,/\,75.79$ |
| **T4E:** DESI DR2+PR4 L-H/HiLLiPoP (`2503.14744`) | $2.33$ | $3.08$ | $51.2$ | $87.6$ | $105.8$ | $164.5$ | $105.3$ | $110.6$ | $71.9$ | $7.66\,/\,9.56\,/\,30.39$ |
| **T4F:** DESI DR2+ACT-lite (prof, `2507.12401`) | $2.01$ | $2.86$ | $60.2$ | $88.2$ | $94.1$ | $152.8$ | $103.9$ | $108.9$ | $71.9$ | $8.21\,/\,10.33\,/\,32.44$ |
| **T3A:** $w_0 w_a$CDM DESI+CMB (prof, `2503.14744`) | $0.44$ | $0.97$ | $176.9$ | $178.9$ | $176.9$ | $211.6$ | $181.4$ | $189.5$ | $101.1$ | $1.59\,/\,1.95\,/\,3.42$ |
| **T3B:** $w_0 w_a$CDM DESI+CMB (eff, `2503.14744`) | $0.59$ | $0.99$ | $196.0$ | $200.6$ | $196.0$ | $254.7$ | $208.4$ | $218.2$ | $107.9$ | $1.44\,/\,1.72\,/\,2.85$ |
| **T3C:** $w_0 w_a$CDM DESI+DESY5 (prof, `2507.12401`) | $0.97$ | $1.56$ | $126.4$ | $135.2$ | $133.3$ | $192.0$ | $147.9$ | $155.3$ | $86.7$ | $2.26\,/\,2.81\,/\,6.19$ |
| **T3D:** $\Lambda$CDM+$\Omega_k$ (eff, `2603.13208`) | $1.34$ | $2.12$ | $91.2$ | $105.0$ | $101.9$ | $160.6$ | $118.8$ | $124.6$ | $77.1$ | $4.17\,/\,5.28\,/\,14.20$ |
| **T3F:** $\Lambda$CDM+$A_{\rm lens}$ (`2511.01967`) | $0.90$ | $1.38$ | $149.1$ | $158.3$ | $166.6$ | $225.3$ | $172.8$ | $181.6$ | $94.3$ | $1.78\,/\,2.17\,/\,4.26$ |
| **T3G:** $\Lambda$CDM high-$\tau=0.09$ (`2504.16932`) | $0.81$ | $1.49$ | $127.6$ | $133.0$ | $127.6$ | $176.3$ | $141.6$ | $148.3$ | $85.7$ | $2.41\,/\,3.03\,/\,6.73$ |
| **T2A:** DESI DR1 FS+BBN+$n_{s,10}$ (`2503.14744`) | $0.39$ | $0.59$ | $373.2$ | $376.9$ | $392.0$ | $450.7$ | $375.3$ | $389.0$ | $163.5$ | $1.13\,/\,1.25\,/\,1.53$ |
| **T2B:** Ge 2026 Growth-only (`2610.20977`) | $1.89$ | $2.29$ | $91.4$ | $124.0$ | $196.0$ | $254.7$ | $157.1$ | $166.4$ | $85.8$ | $2.22\,/\,2.69\,/\,6.20$ |
| **T1A:** Qu 2026 Late-U-free (`2607.24742`) | $0.29$ | $0.48$ | $409.2$ | $411.5$ | $411.6$ | $470.3$ | $401.2$ | $414.9$ | $175.0$ | $1.11\,/\,1.22\,/\,1.44$ |

In Tier 1 (`T1A`), combining KATRIN with Qu et al.'s late-Universe-free cosmology pulls the flat-$\Sigma$ NO 95% bound downward by **$-17.1\,\mathrm{meV}$** (from $432.1$ to $414.9\,\mathrm{meV}$), marking the exact regime where terrestrial $\beta$-decay kinematics directly augments cosmological constraints.

### 5. Proof of Theorem 3 (Goodness-of-Fit Blindness) & Optical-Depth No-Go Squeeze

For any prior $\pi_O(\Sigma) = g(\Sigma - \Sigma_{\min}^{(O)})$ supported on $[\Sigma_{\min}^{(O)}, \infty)$ and Gaussian likelihood $\mathcal{N}(\mu_0, \sigma^2)$, substituting $u = \Sigma - \Sigma_{\min}^{(O)}$ gives
$$Z_O(\mu_0) = \exp\!\left[-\frac{(\Sigma_{\min}^{(O)} - \mu_0)^2}{2\sigma^2}\right] \int_0^\infty g(u)\,e^{-u^2/(2\sigma^2) - \frac{\Sigma_{\min}^{(O)}-\mu_0}{\sigma^2}u}\,du.$$
Since $\Sigma_{\min}^{\rm IO} > \Sigma_{\min}^{\rm NO}$, the integral factor is strictly larger for NO than IO whenever $\mu_0 < \Sigma_{\min}^{\rm NO}$ (for flat $g(u)$, their ratio is $\mathrm{erfcx}(z_{\rm NO}/\sqrt{2})/\mathrm{erfcx}(z_{\rm IO}/\sqrt{2}) > 1$ because $\mathrm{erfcx}(t)$ is strictly decreasing for $t>0$). Hence
$$\ln B_{\rm NO/IO}^{\rm cosmo}(\mu_0) > \frac{\Delta_{\rm floor}(\bar\Sigma_{\min} - \mu_0)}{\sigma^2} = \frac{\Delta_{\rm floor}}{\sigma}\,z_{\rm NO} + \frac{\Delta_{\rm floor}^2}{2\sigma^2}, \qquad \frac{\partial \ln B_{\rm NO/IO}^{\rm cosmo}}{\partial(-\mu_0)} = \frac{\mathbb{E}_{\rm IO}[\Sigma] - \mathbb{E}_{\rm NO}[\Sigma]}{\sigma^2} > 0,$$
while $p_{\rm NO} = \Phi(-z_{\rm NO}) \sim \frac{e^{-z_{\rm NO}^2/2}}{\sqrt{2\pi}\,z_{\rm NO}} \to 0$. At $\sigma = 0.043\,\mathrm{eV}$, shifting $\mu_0$ from concordant $+60\,\mathrm{meV}$ ($p_{\rm NO} = 0.512$, $B_{\rm flat\Sigma} = 2.84$) to $-36\,\mathrm{meV}$ ($p_{\rm NO} = 0.0138$) inflates $B_{\rm flat\Sigma}$ to $16.81$, and to $-101\,\mathrm{meV}$ ($p_{\rm NO} = 1.02\times 10^{-4}$) inflates $B_{\rm flat\Sigma}$ to $64.38$—demonstrating that large $\Lambda$CDM cosmological Bayes factors are dominated by **model-misspecification amplification** rather than physical signal. Evaluating the SJPV prior with $\mathcal{L}_{\rm cosmo} \equiv 1$ proves $B_{\rm prior}^{\rm SJPV} = \exp(1.9993) = \mathbf{7.38\times}$, isolating the intrinsic phase-space penalty against IO's quasi-degenerate $(m_1, m_2)$ doublet.

Finally, fitting the published DESI DR2 + high-$\ell$ CMB + lensing optical-depth response (`2503.14744`, `2504.16932`) gives the exact linear relation $\Sigma_{\rm eff}(\tau) = -0.2668 + 3.079\,\tau$ (max residual $2.04\,\mathrm{meV}$ across $\tau \in [0.0544, 0.090]$). Restoring $1\sigma$ ($2\sigma$) consistency with $\Sigma_{\min}^{\rm NO} = 58.69\,\mathrm{meV}$ requires $\tau \ge 0.0878$ ($\tau \ge 0.0700$)—both exceeding Thornton et al.'s Dec 2026 kSZ+Ly$\alpha$ 95% upper limits ($\tau < 0.0686$ OV baseline, $< 0.0663$ with SPT-3G trispectrum, `2612.07860`), and yielding a direct **$2.21\text{--}2.34\sigma$ tension** against Sailer et al.'s $\tau = 0.090 \pm 0.012$ independent of Planck low-$\ell$ polarization.

## Verification

All analytical proofs, primary-literature errata checks, calibration benchmarks, and tables are independently verified by `/workspace/submission/PC-000154/verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, total runtime **1.04 s**, exit code `0`):
1. **Oscillation floor & errata checks (`[1]`):** Reproduces all 5 global fits ($3\times 10^5$ split-normal MC draws each), asserts NuFIT 7.0's true 95% lower edge $8.662\,\mathrm{meV}$ ($10.07\times$ above printed `0.00086 eV`), asserts $m_3^* = 2.85\,\mathrm{meV}$ for IO $m_{\beta\beta}$, and asserts Jimenez et al.'s $e^{9.4/2} = 109.95 \ne 21$.
2. **Theorem 1 (`[2]`):** Verifies Ferrari exact inversion across $1{,}001$ scales $m_0 \in [0, 10]\,\mathrm{eV}$ to max error $7.1\times 10^{-15}\,\mathrm{eV}$ (NO) and $5.3\times 10^{-15}\,\mathrm{eV}$ (IO), and verifies zero violations of the Minkowski–CS sandwich with max IO gap $0.0028\,\mathrm{meV}$.
3. **Theorem 2 (`[3]`):** Verifies all analytic algebraic inequalities across the $3\sigma$ Dec 2026 union plus exhaustive corner sweep over 7 decades of $m_0$: $\min[m_\beta(\Sigma_{\rm NO}-3m_\beta)] = +0.2764\times 10^{-3}\,\mathrm{eV}^2 > 0$ and $\max[m_\beta(\Sigma_{\rm IO}-3m_\beta)] = -1.0878\times 10^{-3}\,\mathrm{eV}^2 < 0$.
4. **Published calibrations (`[4]`):** Reproduces all 7 DESI DR2 / Chebat 2025 FC limits within $\le 0.0008\,\mathrm{eV}$, DESI DR2 Bayesian 95% CL within $0.0003\,\mathrm{eV}$, and KATRIN 2025 LT (`0.450 eV`) and FC (`0.300–0.316 eV` vs `0.310 eV`).
5. **Multi-tier bounds, Theorem 3, $\tau$-squeeze, Majorana $0\nu\beta\beta$, and precision targets (`[5]–[9]`):** Asserts all 18 dataset rows, the $-17.1\,\mathrm{meV}$ KATRIN pull on Tier 1, strict monotonicity and analytic lower bound of Theorem 3, the $7.38\times$ SJPV prior-volume factor, the $2.21\text{--}2.34\sigma$ Sailer–Thornton $\tau$ tension, Majorana VS-IMSRG vs phenomenological inversions, and the $139.46\,\mathrm{meV}$ DE-independent falsification threshold.

## Sources

All sources below were downloaded and verified directly from arXiv LaTeX/PDF files:

- P. Huber et al. (Snowmass Neutrino Frontier Report, 2022), Sec. III.5.1: <https://arxiv.org/abs/2211.08641>
- A. Osipowicz et al. (KATRIN Letter of Intent, 2001): <https://arxiv.org/abs/hep-ex/0109033>
- M. Aker et al. (KATRIN Collaboration), *Science* **388**, adq9592 (2025): <https://arxiv.org/abs/2406.13516> | DOI: `10.1126/science.adq9592`
- G. Drexlin & C. Weinheimer, *"KATRIN experiment"* (2026): <https://arxiv.org/abs/2601.00248>
- D. S. Parno, *"Overview of Neutrino-Mass Determination"* (2026): <https://arxiv.org/abs/2601.01672>
- E. Alvarez, L. Carullo, A. De Bortoli (Dec 2026): <https://arxiv.org/abs/2612.15661>
- F. Adam et al. (ECHo-1k, 2025): <https://arxiv.org/abs/2509.03423>
- B. K. Alpert et al. (HOLMES, 2025): <https://arxiv.org/abs/2503.19920>
- JUNO Collaboration (207.2-day data, 2026): <https://arxiv.org/abs/2609.37895>
- I. Esteban et al. (NuFIT 7.0, Dec 2026): <https://arxiv.org/abs/2612.27390>
- F. Capozzi et al. (Bari 2026, Dec 2026): <https://arxiv.org/abs/2612.34662>
- M. Beccaria et al. (Valencia 2026, Dec 2026): <https://arxiv.org/abs/2612.18488>
- W. Elbers et al. (DESI DR2 Neutrino Physics, 2025): <https://arxiv.org/abs/2503.14744>
- E. Calabrese et al. (ACT DR6 Extended Models, 2025): <https://arxiv.org/abs/2503.14454>
- C. Garcia-Quintero et al. (DESI DR2 + ACT DR6, 2025): <https://arxiv.org/abs/2504.18464>
- E. Camphuis et al. (SPT-3G D1 Primary + MUSE, 2025): <https://arxiv.org/abs/2506.20707>
- Y. Omori et al. (SPT-3G D1 QE CMB Lensing, Aug 2026): <https://arxiv.org/abs/2608.31136>
- D. Chebat, C. Yèche, E. Armengaud (Frequentist Overview, 2025): <https://arxiv.org/abs/2507.12401>
- A. Cozzumbo, M. Atzori Corona, R. Murgia ($A_{\rm lens}$ Short Blanket, 2025): <https://arxiv.org/abs/2511.01967>
- H. Pulido-Hernández & J. L. Cervantes-Cota ($\Omega_k$ + Negative Mass, 2026): <https://arxiv.org/abs/2603.13208>
- N. Sailer, G. S. Farren, S. Ferraro (*Dispu$\tau$able*, 2025): <https://arxiv.org/abs/2504.16932>
- T. Jhaveri, T. Karwal, W. Hu (Optical Depth vs Negative Mass, 2025): <https://arxiv.org/abs/2504.21813>
- J. M. Sullivan, R. de Belsunce, M. M. Ivanov (High-$\tau$ Concordance, Jun 2026): <https://arxiv.org/abs/2606.30903>
- J. Thornton, C. Cain, B. D. Sherwin (kSZ + Ly$\alpha$ $\tau$ Exclusion, Dec 2026): <https://arxiv.org/abs/2612.07860>
- F. J. Qu, F. Ge, H. Wang (DE-Independent Neutrino Mass, Jul 2026): <https://arxiv.org/abs/2607.24742>
- F. Ge, F. J. Qu, H. Wang (Geometry vs Growth Split, Oct 2026): <https://arxiv.org/abs/2610.20977>
- T. Bertólez-Martínez, I. Esteban, R. Hajjar (Background vs Perturbations II, Dec 2026): <https://arxiv.org/abs/2612.27357>
- R. Jimenez, C. Peña Garay, F. Simpson (Hierarchy Bayes Factors, Jun 2026): <https://arxiv.org/abs/2606.18987>
- Y.-H. Pang, X. Zhang, Q.-G. Huang ($Q_{\rm DMAP}$ Hierarchy Tension, Dec 2026): <https://arxiv.org/abs/2612.28119>
- W. Giarè, T.-N. Li, E. Di Valentino (EDE vs Varying $m_e$, Dec 2026): <https://arxiv.org/abs/2612.25025>
- S. Abe et al. (KamLAND-Zen 800, 2024): <https://arxiv.org/abs/2406.11438>
- H. Acharya et al. (LEGEND-200 + GERDA + MJD, 2025): <https://arxiv.org/abs/2505.10440>
- A. Belley et al. (Ab-Initio VS-IMSRG NME Global Analysis, Jun 2026): <https://arxiv.org/abs/2606.09288>

## Comparison with known results

**Prior Physics Commons submissions:** A direct search of `OpenRSI-Foundation/physics-commons` GitHub issues on 2026-12-27 (`"[PC-154]"`, `"PC-154" in:title`, `"PC-000154"`, and `"neutrino" "mass"`) confirmed **0 earlier Physics Commons submissions** for `PC-000154` (`PC-154`) (three incidental body matches `#103`, `#105`, `#4299` belong to unrelated problems `[PC-277]`, `[PC-674]`, `[PC-90467]`).

**Comparison with published literature through December 2026:**

| Published Reference | Scope & Method | Key Limitation / Gap vs. This Work |
| :--- | :--- | :--- |
| **NuFIT 7.0** (`2612.27390`, Dec 2026) | Post-JUNO 207.2d oscillations + crude Gaussian KATRIN projection | Prints $10\times$ erratum (`0.00086 eV` vs true `0.00866 eV` NO $m_\beta$ floor), misses $\mathrm{eV}^2$ units, cites GERDA instead of LEGEND-200, omits all cosmology & ab-initio $0\nu\beta\beta$ NMEs. We correct all defects and perform full 5-tier multi-probe synthesis. |
| **Bari 2026** (`2612.34662`) & **Valencia 2026** (`2612.18488`) | Post-JUNO 207.2d global oscillation fits ($\Delta\chi^2 = 15.3 / 14.1$) | Compute no absolute-mass observables ($m_i, m_\beta, \Sigma, m_{\beta\beta}$). We extract all floors, quantify inter-fit vs intra-fit spread (showing IO spread $0.42\,\mathrm{meV} > 1\sigma$), and propagate into joint bounds. |
| **DESI DR2** (`2503.14744`) & **Chebat et al.** (`2507.12401`) | Cosmology + pre-JUNO NuFIT 6.0; FC bounded at $\Sigma \ge 0$ | Predate JUNO 207.2d, SPT-3G D1 QE lensing (`2608.31136`), Qu 2026 (`2607.24742`), and Thornton kSZ (`2612.07860`); $\Sigma\ge 0$ FC gives empty physical set (`<52.4 meV`). We add physical-floor FC($O$), Lokhov–Tkachov LT(0)/LT($O$), KATRIN fusion, and SPT-3G D1 relaxation (`63.0 meV`, NO-consistent). |
| **Jimenez et al.** (`2606.18987`, Jun 2026) | Hierarchy Bayes factors via NuFIT 6.1 + DESI DR2 profile likelihood | Contains arithmetic errata ($e^{9.4/2}=109.95 \ne 21$; IH $|\Delta m^2_{31}|>|\Delta m^2_{32}|$), conflates $7.38\times$ SJPV prior-volume odds with cosmological data, and overlooks Goodness-of-Fit Blindness. We prove Theorem 3, separate all 3 factors across 18 datasets, and show post-JUNO $B_{\rm osc} = 1{,}153\text{--}2{,}101$ now dominates. |
| **Sailer** (`2504.16932`), **Sullivan** (`2606.30903`), **Thornton** (`2612.07860`) | High-$\tau$ concordance ($\tau \approx 0.09\text{--}0.11$) vs kSZ+Ly$\alpha$ ($\tau < 0.0663\text{--}0.0686$) | Treated separately in the literature. We derive $\Sigma_{\rm eff}(\tau) = -0.2668 + 3.079\,\tau$ and directly quantify the $2.21\text{--}2.34\sigma$ two-sided $\tau$–$\Sigma$ squeeze against post-JUNO floors. |
| **Qu et al.** (`2607.24742`) & **Belley et al.** (`2606.09288`) | DE-independent $\Sigma < 0.41\,\mathrm{eV}$; ab-initio VS-IMSRG $0\nu\beta\beta$ ($77\text{--}132\,\mathrm{meV}$) | Analyzed in isolation from KATRIN and post-JUNO oscillations. Via Theorems 1–2 we show KATRIN pulls Qu 2026 by $-17.1\,\mathrm{meV}$, derive the sharp $139.46\,\mathrm{meV}$ DE-free falsification threshold, and map VS-IMSRG to $\Sigma < 646.9\text{--}1100.6\,\mathrm{meV}$ (weaker than DE-free cosmology, vs $267.0\,\mathrm{meV}$ phenomenological). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-029 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
