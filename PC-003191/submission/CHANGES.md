# Revision Round 2 Changes for PC-003191 (GitHub Issue #11425)

Both reviewer revision requests from Round 2 (`<!-- pc-intake:revision-2 -->`)—plus subsequent adversarial self-audit fixes (exact cosmological AB $-2.5\log_{10}(1+z)$ bandwidth stretching in Part B2, Levan et al. 2026 Table 3 citation correction, explicit data-vs-assumption separation and SED/class-prior diagnostics, and length-checked Issue #11425 metadata)—have been addressed in full across `submission/SOLUTION.md`, `submission/verify.py`, and `README.md`, together with a full audit of live Issue #11425 and the pinned repository `PC-003191/README.md` (`0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`).

---

## Response to Reviewer Requests (Revision Round 2)

### Request 1 (verbatim)
> 1. Please withdraw or rework the claim that about 75-92% of Ic-BL SNe (and over 95% of normal Ic SNe) launch no relativistic jet at all: your radio model covers only successful jets, observed event rates do not count jets that give no detected high-energy emission, and the duration-plateau step depends on the chosen t_min (with your formula, T_B = 15.8 s, alpha = 1.7 and 3.5% successful jets, t_min = 0.5, 1 and 2-5 s give about 61%, 76% and 85-92%), while the '75-92%' string in verify.py is typed by hand beside a computed 91%; when editing, please also replace the pre-revision values (179 epochs, <10.9%, <16.9%) still shown in README.md and the issue title.

**How addressed:**
1. **Withdrew the ungrounded "no relativistic jet at all" claim:** Removed the claim that `~75–92%` of Type Ic-BL SNe (and `>95%` of normal Type Ic SNe) launch no relativistic jet at all from `submission/SOLUTION.md`, `README.md`, and `submission/verify.py`.
2. **Restricted radio and high-energy claims strictly to their observational scope:**
   - **Radio survey bounds (Half A1):** Explicitly stated that our 5-survey off-axis synchrotron model constrains only hidden **successful** classical relativistic jets ($f_{\rm jet,succ,hidden} < 10.8\%$ [$10.75\%$] for $k=0$ and $< 16.7\%$ for $k=1$ at ISM $\epsilon_B = 10^{-2}$; $< 6.5\%$ for normal Type Ib/c), and does **not** constrain deeply choked jets that dissipate energy inside the star or dense CSM without launching a classical relativistic blast wave. Also added the wider $\pm 1.0\,$dex radio flux-calibration systematic envelope ($8.5\text{--}16.5\%$ for $k=0$; $13.3\text{--}25.3\%$ for $k=1$) alongside $\pm 0.3\,$dex ($9.8\text{--}12.0\%$; $15.3\text{--}18.5\%$).
   - **High-energy volumetric rates (Half A2):** Computed directly in `submission/verify.py` (with zero hand-typed strings) that classical LGRBs ($134.2/3800 = 3.53\%$ at $\theta_j=7^\circ$; Ghirlanda & Salvaterra 2022 give $79/3800 = 2.08\%$) plus high-energy-detected llGRBs/Einstein Probe FXTs ($100\text{--}300/3800 = 2.6\text{--}7.9\%$) total **$6.2\text{--}11.4\%$** of local Ic-BL SNe, leaving **$88.6\text{--}93.8\%$** without a *detected* high-energy counterpart—explicitly noting that this complement combines *both* genuinely jetless explosions and high-energy-silent deeply choked jets.
3. **Computed full duration-plateau $t_{\min}$ and $\alpha$ sensitivity in `submission/verify.py` and `submission/SOLUTION.md`:**
   - Removed the hand-typed `"(75-92%)"` string from `verify.py` and replaced it with a full sensitivity table for $N_{\rm choked}/N_{\rm succ} = (T_B/t_{\min})^{\alpha-1} - 1$ and $f_{\rm launch} = \min[1, f_{\rm succ}(T_B/t_{\min})^{\alpha-1}]$ across $t_{\min} \in \{0.5, 1.0, 2.0, 5.0\}\,$s, $\alpha \in \{1.7, 2.0\}$, and the published $T_B = 15.8 \pm 6.6\,$s uncertainty (Lloyd-Ronning, Bromberg & Piran 2026, Table 1):
     - At $\alpha = 1.7$, $T_B = 15.8\,$s, $f_{\rm succ} = 3.53\%$: $t_{\min} = 5.0, 2.0, 1.0, 0.5\,$s yield $N_{\rm choked}/N_{\rm succ} = 1.24, 3.25, 5.90, 10.21$, $f_{\rm launch} = 7.9\%, 15.0\%, 24.4\%, 39.6\%$, and complements $1 - f_{\rm launch} = 92.1\%, 85.0\%, 75.6\%, 60.4\%$ (matching the reviewer's diagnostic check), saturating $f_{\rm launch} \to 100\%$ for $t_{\min} \le 0.133\,$s.
     - At $\alpha = 2.0$: $t_{\min} = 5.0, 2.0, 1.0\,$s give $1 - f_{\rm launch} = 88.8\%, 72.1\%, 44.2\%$, saturating $f_{\rm launch} \to 100\%$ for $t_{\min} \le 0.558\,$s.
   - Explicitly stated in `## Result`, `## Which open part`, and `## Derivation` that the partition between genuinely jetless SNe and deeply choked, high-energy-silent jets remains open.
4. **Replaced all stale pre-revision values (`179 epochs`, `<10.9%`, `<16.9%`, etc.):** Provided a complete replacement `README.md` synchronized 100% with `submission/SOLUTION.md` and `submission/verify.py`, and provided ready-to-paste, length-checked replacement blocks for the Issue #11425 title and body below.

---

### Request 2 (verbatim)
> 2. Please either derive the detection and false-alarm probabilities behind the SN and kilonova imaging mutual-information values (0.960, 0.610, 0.600 bits) from data or a stated model with uncertainties, or label them as assumed inputs and drop the rankings that rest on them, since they are currently fixed 2x2 tables typed into verify.py (for example, giving SN and kilonova imaging the same 1% miss rate makes them nearly equal, 0.96 and 0.95 bits).

**How addressed:**
1. **Removed all hardcoded imaging $2\times 2$ confusion matrices** (`[[1., 0.], [0.01, 0.99]]`, `[[1., 0.], [0.20, 0.80]]`, `[[0.80, 0.20], [0.002, 0.998]]`) that produced the fixed `0.960, 0.610, 0.600` bit values and the fixed NIR SN $>$ optical SN $>$ NIR KN ranking.
2. **Derived SN and KN imaging detection probabilities and mutual information $(I_2, I_4)$ with Monte Carlo 16–84% uncertainty intervals from an explicitly stated forward photometric model (`submission/verify.py` Part B2), separating data-anchored inputs from approximate SED and assumed nuisance/prior inputs:**
   - **Data-anchored inputs:**
     - *LGRB host dust $A_V$:* Vectorized bootstrap of all $52$ constrained collapsar LGRBs (excluding merger GRB 060614) plus $5$ bursts without $A_V$ fits from the complete unbiased *Swift* BAT6 catalog (Covino et al. 2013, `arXiv:1303.4743`, Table 1), propagating upper/lower-limit censoring, dark-tail exponential scale $\tau_{\rm dark} \in U[1.5, 4.0]\,$mag, unmeasured-burst dark fraction $\in U[0, 1]$, and SMC/MW extinction-law uncertainty.
     - *GRB-SN luminosity function:* Bootstrapped all $26$ confirmed GRB-SN luminosity ratios $f_{\rm 1998bw}$ from Levan et al. (2026, `arXiv:2607.26133`, Table 3, excl. 190114C per App. B.5) alongside the wider Half-B1 Levan+26/BTS distribution.
     - *AT2017gfo NIR KN anchor:* Anchored to the published AT2017gfo Bazin light-curve fit (Gompertz et al. 2018, `arXiv:1710.05442`, Table 1: $M_{K,\rm peak} = -15.69\,$AB mag at $3.68\,$d including $+2.5\log_{10}(1+z)$ at $z=0.009783$; $M_K(3\text{--}5\,\mathrm{d}) = -15.68$ to $-15.58\,$AB mag; $M_{J,\rm peak} = -15.68\,$AB mag), with empirical core scatter ($\mu_{\rm KN} \in U[-0.3, +0.3]$, $\sigma_{\rm KN} \in U[0.6, 1.0]\,$mag; Gompertz+18; Rastinejad+21, +22; Levan+24).
   - **Stated approximate photometric SED & cosmology model:** AB apparent magnitudes use $m_{\rm AB}(\lambda_{\rm obs}) = M_{\rm AB}(\lambda_{\rm rest}) + \mu(z) - 2.5\log_{10}(1+z) + A(\lambda_{\rm rest})$ (including exact cosmological AB $f_\nu$ bandwidth stretching $-2.5\log_{10}(1+z)$). SNe use an approximate Planck photosphere ($T_{\rm SN} \in U[6000, 7500]\,$K, normalized to $M_{r,\rm peak} = -19.36\,$mag) plus a linear UV line-blanketing ramp below $0.42\,\mu\mathrm{m}$ and piecewise power-law SMC/MW extinction; KNe use a flat-$f_\nu$ NIR continuum across $1.3\text{--}2.2\,\mu\mathrm{m}$. Sensitivity to $T_{\rm SN}$ ($5500\text{--}7500\,$K shifts $z=0.30$ Ground $K<23.5$ SN $P_{\rm det}$ across $96.8\%\text{--}89.8\%$, $I_2 = 0.874\text{--}0.732\,$bits) and extinction law (SMC-only vs MW-only shifts $r<25.0$ by $0.5\%$) is explicitly printed and reported.
   - **Assumed nuisance/prior inputs:** $p_{\rm FA,SN} \in U[0, 0.01]$, optional $1\text{--}5\%$ host/afterglow subtraction miss floor, poorly constrained faint-KN fraction $f_{\rm KN\text{-}faint}$ (swept over $U[0.01, 0.30]$ and $U[0, 0.02]$), $p_{\rm FA,KN}$ ($U[0.002, 0.02]$ vs $U[0.02, 0.05]$), merger dust $A_{V,M} \sim \mathrm{Exp}(0.15)$, binary 50/50 prior $\pi_{\rm bin}$ for $I_2$, and Half-B1 posterior prior $\pi_{\rm SN\text{-}less} = (0.395, 0.242, 0.135, 0.228)$ for $I_4$.
   - **Bootstrap CIs on empirical host/X-ray anchors:** Added 400-draw nonparametric bootstrap 68% CIs to `Group A` ($N=10$) vs `SGRBs` ($N=11$) $I_2$ and $I_4$ values ($\mathrm{sSFR}_L$: $I_2 = 0.511\,[0.398\text{--}0.638]\,$bits; $R_{\rm kpc}$: $0.272\,[0.171\text{--}0.400]\,$bits; $N_{H,z}$: $0.081\,[0.024\text{--}0.242]\,$bits).
3. **Dropped any fixed universal ranking between NIR SN and NIR KN imaging:**
   - **What is established across the BAT6 dust uncertainty band:** At matched unextinguished depth ($\Delta M_{\rm lim} = +3.0\,$mag, $z=0.30$), NIR $K$-band SN imaging ($P_{\rm det} = 99.8\%\,[99.5\text{--}100.0\%]$, $I_2 = 0.965\,[0.950\text{--}0.981]\,$bits; $I_2 = 0.865\,[0.831\text{--}0.904]\,$bits with a $1\text{--}5\%$ host/afterglow subtraction floor) consistently outperforms optical $r$-band SN imaging ($P_{\rm det} = 83.0\%\,[77.8\text{--}87.3\%]$, $I_2 = 0.628\,[0.561\text{--}0.693]\,$bits).
   - **Where relative SN vs KN ranking depends on observing regime, class priors, and uncertain $f_{\rm KN\text{-}faint}$:** At ground-based 8m depth ($K<23.5$, $z=0.30$), NIR SN imaging yields $P_{\rm det} = 93.0\%$ ($I_2 = 0.789\,[0.721\text{--}0.847]\,$bits) while $K<23.5$ KN imaging drops to $P_{\rm det} = 2.0\%$ ($I_2 = 0.002\,$bits). At JWST depth ($z=0.30$, F200W $<27.5$ vs F444W $<27.0$), KN imaging gives $I_2 = 0.660\,[0.539\text{--}0.812]\,$bits for $f_{\rm KN\text{-}faint} \in [1, 30]\%$ ($0.597\,$bits at $p_{\rm FA,KN} \in [2, 5]\%$), but rises to $P_{\rm det} = 98.9\%$, $I_2 = 0.942\,[0.919\text{--}0.966]\,$bits, and **$I_4 = 0.915\,[0.894\text{--}0.936]\,$bits** if $f_{\rm KN\text{-}faint} \le 2\%$—**exceeding F444W SN imaging ($I_4 = 0.769\,$bits)** under $\pi_{\rm SN\text{-}less}$ because isolating the larger $M$ channel ($H_2(0.395)=0.968\,$bits vs $H_2(0.242)=0.799\,$bits for $C_{\rm obs}$) breaks the $M$ vs $C_{\rm fail}$ vs $B_{\rm bg}$ degeneracy.
   - **Explicit equal-miss-rate & class-prior verification:** Confirmed in `submission/verify.py` that giving both SN and KN imaging a $1\%$ miss rate ($p_{\rm FA,KN} = 0.2\%$) makes binary $I_2$ nearly equal ($0.960$ vs $0.949\,$bits), uniform 4-channel prior $I_4(\frac{1}{4})$ nearly equal ($0.787$ vs $0.774\,$bits), and posterior-prior $I_4(\pi_{\rm SN\text{-}less})$ favor KN imaging ($0.922$ vs $0.775\,$bits).

---

## Summary of Old vs. New Claims and Numbers

| Item | Previous (Round 1 / Stale README) | Revised (Round 2 + Audit) |
|---|---|---|
| Radio Ic-BL epoch count & baseline 95% bound (`README.md` / Issue title) | Stale `179` epochs, `<10.9%` ($k=0$), `<16.9%` ($k=1$) | Synchronized **`171` unique epochs**, **`<10.8%` (`10.75%`)** ($k=0$), **`<16.7%`** ($k=1$), explicitly scoped to **successful** off-axis jets |
| Radio flux-calibration systematic envelope ($\epsilon_B = 10^{-2}$) | $\pm 0.3\,$dex only (`9.8–12.0%` / `15.3–18.5%`) | Both $\pm 0.3\,$dex (`9.8–12.0%` / `15.3–18.5%`) **and** $\pm 1.0\,$dex (`8.5–16.5%` / `13.3–25.3%`) |
| "No relativistic jet at all" fraction in Ic-BL / normal Ic | Claimed `~75–92%` of Ic-BL (and `>95%` of normal Ic) launch no jet (`'75-92%'` hand-typed in `verify.py`) | **Withdrawn.** Computed HE-detected fraction `6.2–11.4%` (`88.6–93.8%` without detected HE counterpart); plateau complement $1-f_{\rm launch}$ computed over $t_{\min} = 5, 2, 1, 0.5\,$s as **`92.1%, 85.0%, 75.6%, 60.4%`** ($\alpha=1.7$; saturates to `0%` at $t_{\min}\le 0.133\,$s). Choked-vs-jetless split explicitly stated as open. |
| SN & KN imaging MI (`0.960, 0.610, 0.600` bits) & ranking | Fixed hand-typed $2\times 2$ tables in `verify.py`; fixed ranking NIR SN $>$ Opt SN $>$ NIR KN | **Derived** from Covino+13 BAT6 $A_V$ ($N=52+5$) + Levan+26 Table 3 SN LF ($N=26$) + Gompertz+18 AT2017gfo $M_K=-15.69$ with stated approximate Planck/UV SED, exact AB $-2.5\log_{10}(1+z)$ bandwidth stretching, and 16–84% MC CIs. Universal SN-vs-KN ranking **dropped**; equal-1%-miss check verified ($I_2 = 0.960$ vs $0.949$; $I_4(\pi_{\rm SN\text{-}less}) = 0.775$ vs $0.922$; $I_4(\frac{1}{4}) = 0.787$ vs $0.774$). |
| Empirical host/X-ray anchor MI (`Group A` vs `SGRBs`) | Point estimates only (`0.511, 0.470, 0.272, 0.081` bits) | Added 68% bootstrap CIs (`[0.398-0.638]`, `[0.360-0.710]`, `[0.171-0.400]`, `[0.024-0.242]` bits) |
| SN depth thresholds ($r, K, \mathrm{F444W}$) | Flat-SED $M_{95} = -17.64$ across all bands; AT2017gfo $M_K = -15.5$ | $M_{r,95} = -17.90$ + $T=6500\,$K Planck color + UV ramp + exact $-2.5\log_{10}(1+z)$; AT2017gfo $M_K = -15.69$ (Gompertz+18 Table 1) |
| Literature citation accuracy (`Levan+26`, `Yang+26`, titles) | Quoted `~30–50%` for Levan+26, `17–40%` for Yang+26; OOS called "zero-leakage" | Corrected to Levan+26 **`~30–70%`** (`9/21` at $z<0.3$, `31% ± 9%` of all GRBs; Table 3 for $f_{\rm 1998bw}$) and Yang+26 **`4 Gold` / `9 Gold+Silver`** ($R_{\rm NC} = 0.5\pm 0.2\,f_b^{-1}\,\mathrm{Gpc^{-3}\,yr^{-1}}$); exact arXiv titles verified; OOS relabeled as **retrospective out-of-sample checks without retuning** |

---

## Ready-to-Paste Issue #11425 & Repository Metadata Replacements

Auditing live GitHub Issue #11425 and the pinned repository directory `TianyuCodings/physics-commons-solutions/tree/0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-003191` revealed stale Round-0/Round-1 figures (`179 epochs`, `<10.9%`, `<16.9%`) and mid-line truncation in `### Result` (at 3,501 chars) and `### Sources used` (at ~3,000 chars). Every replacement block below is pre-measured to stay comfortably under the GitHub intake limits:

### 1. Issue #11425 `Title`
```text
[PC-3191] Solution: Pooled radio bound on hidden successful off-axis jets in 49 Ic-BL SNe (<10.8% at 95%, ε_B = 0.01) and four-channel classification of 25 nearby SN-less LGRBs
```

### 2. Repository `PC-003191/README.md`
Replace the stale Round-0 `PC-003191/README.md` completely with the updated `README.md` in this submission directory (synchronized 100% with `submission/SOLUTION.md` and `submission/verify.py`).

### 3. Issue #11425 `### Which open part does this address?`
```markdown
Still open: (1) partitioning radio- and high-energy-undetected Type Ic/Ic-BL SNe between genuinely jetless explosions and deeply choked, high-energy-silent jets (unconstrained by off-axis successful-jet radio surveys, high-energy rates, or the t_min-dependent duration-plateau extrapolation); (2) the low-ε_B, low-density radio blind spot (35.7-74.3% of the Ic-BL sample) and the nature of PTF10tqv; (3) the intrinsic NIR faint-kilonova merger fraction f_KN-faint; and (4) narrowing the population-level merger/collapse split (π_M,all 95% CI 15.6-53.0%) with larger JWST/NIR-monitored samples of nearby SN-less LGRBs.
```

### 4. Issue #11425 `### Result` (3,342 chars; strictly < 3,500 chars)
```markdown
We establish quantitative, model-conditional bounds across both halves of PC-003191 from five deduplicated radio SN surveys (49 Type Ic-BL SNe, 171 unique epochs; 61 normal Type Ib/c SNe, 63 epochs), 50 Ic-BL SNe with ejecta fits, all 46 z <= 0.35 Swift GRBs (Yang+26 x Levan+26), and empirical BAT6 dust (Covino+13, N=52+5), GRB-SN (Levan+26 Table 3, N=26), and AT2017gfo KN (Gompertz+18 Table 1) datasets.

1. **Hidden off-axis *successful* classical GRB jets (Half A1):** A two-sided spreading-jet synchrotron model calibrated to FIREFLY (4-peak RMS 0.06 dex; 12-pt RMS 0.76 dex) constrains only hidden **successful** relativistic jets (not deeply choked jets). At ISM eps_B=1e-2 (eps_e=0.1), N_eff=26.2/49 (blind spot 46.5%; 35.7-74.3% for eps_B in [1e-4, 1e-1]), giving 95% bounds f_jet,succ,hidden < 10.8% (10.75%, k=0; <6.4% Jeffreys; <22.8% at 3sig; +/-0.3 dex: 9.8-12.0%; +/-1.0 dex: 8.5-16.5%) and < 16.7% (k=1 incl. PTF10tqv; +/-1.0 dex: 13.3-25.3%). Across ISM eps_B in [1e-4, 1e-1] and wind (k=2) [1e-3, 1e-1], k=0 (k=1) 95% bounds span 8.9-22.1% (14.0-33.7%) and 10.9-18.0% (17.0-27.7%). Normal Type Ib/c (61 SNe, 63 epochs): N_eff=44.1/61, f_jet,succ,hidden < 6.5% (95%, eps_B=1e-2).

2. **Jet breakout, HE rate scope & duration-plateau sensitivity (Half A2):** Mapping 50 Ic-BL SNe (med M_ej=2.40 Msun, E_K=4.20e51 erg) to WR progenitors via HGN18 (ODE ratio 1.042) gives t_B = 6.5 / 13.3 / 29.7 s (WC / 1.5 / 5.0 Rsun; L_j,tot=1e50 erg/s, th0=10deg; E_j,crit=(0.65-2.97)e51 erg); extended CSM yields t_b,ext = 141-1155 s (llGRBs/EP FXTs). Local classical LGRBs (3.53% at th_j=7deg; GS22 2.08%) plus HE-detected llGRBs/FXTs (2.6-7.9%) total 6.2-11.4% of Ic-BL SNe (88.6-93.8% without detected HE counterpart). Because HE rates miss HE-silent choked jets and N_choked/N_succ = (T_B/t_min)^(alpha-1) - 1 (T_B = 15.8 +/- 6.6 s) gives 1 - f_launch = 92.1%, 85.0%, 75.6%, 60.4% at t_min = 5, 2, 1, 0.5 s (alpha=1.7; saturating to 0% for t_min <= 0.133 s), current radio, HE-rate, and plateau data do not separate jetless SNe from deeply choked, HE-silent jets.

3. **Four-channel deconvolution of SN-less LGRBs (Half B1):** Jointly modeling all 35 z <= 0.35 Swift LGRBs (10 Group A + 25 SN-less) gives 25-burst composition M=39.5% [95% CI 26.7-51.8%], C_obs=24.6% [16.4-30.2%], C_fail=12.9% [5.1-24.4%], B_bg=22.9% [8.1-36.4%]; excluding B_bg gives f_M,phys=51.3% [40.8-59.1%] (48.4-55.7% across 9 sweeps). Population merger fraction among all physical z <= 0.35 LGRBs: pi_M,all=33.0% [15.6-53.0%]. Retrospective checks without retuning: GRB 240825A P(C_obs)=0.811; GRB 230307A P(M)=0.996 w/KN.

4. **Derived imaging MI & empirical anchors (Half B2):** Forward modeling (BAT6 A_V + Levan+26 Table 3 SN LF + AT2017gfo M_K=-15.69 + approx. Planck/UV SED & exact -2.5log10(1+z)) shows NIR K SN imaging beats optical r at matched depth (z=0.30, dM=+3: I_2=0.965 vs 0.628 bits; 0.865 w/1-5% subtraction floor). Relative NIR SN vs KN MI has no fixed ranking: Ground 8m K<23.5 (z=0.30) favors SN (I_2=0.789 vs 0.002 bits), while JWST KN spans I_2=0.660 (f_KN-faint in 1-30%) to I_2=0.942, I_4=0.915 bits (f_KN-faint <= 2%), exceeding F444W SN I_4=0.769 under pi_SN-less (1% miss: I_2=0.960 vs 0.949; uniform I_4=0.787 vs 0.774). Empirical anchors: host log(sSFR_L) I_2=0.511 [0.398-0.638], LOO AUC=0.943; combined fluence-indep AUC=0.873.
```

### 5. Issue #11425 `### Sources used` (2,113 chars; strictly < 3,000 chars)
```markdown
All 36 opened and locally verified sources (full titles & journals in submission/SOLUTION.md):
1. Panagia (2009) https://arxiv.org/abs/0903.3378
2. Soderberg+ (2006) https://arxiv.org/abs/astro-ph/0507147
3. Bromberg+ (2011) https://arxiv.org/abs/1107.1326
4. Bromberg+ (2012) https://arxiv.org/abs/1111.2990
5. Bromberg+ (2013) https://arxiv.org/abs/1210.0068
6. Perley+ (2013) https://arxiv.org/abs/1301.5903
7. Covino+ (2013) https://arxiv.org/abs/1303.4743
8. Nakar (2015) https://arxiv.org/abs/1503.00441
9. Modjaz+ (2016) https://arxiv.org/abs/1509.07124
10. Corsi+ (2016) https://arxiv.org/abs/1512.01303
11. Cano+ (2017) https://arxiv.org/abs/1604.03549
12. Harrison, Gottlieb & Nakar (2018) https://arxiv.org/abs/1707.06234
13. Barnes+ (2018) https://arxiv.org/abs/1708.02630
14. Gompertz+ (2018) https://arxiv.org/abs/1710.05442
15. Taddia+ (2019) https://arxiv.org/abs/1811.09544
16. Modjaz+ (2020) https://arxiv.org/abs/1901.00872
17. Modjaz, Gutierrez & Arcavi (2019) https://arxiv.org/abs/1908.02476
18. Perley+ (2020) https://arxiv.org/abs/2009.01242
19. Rastinejad+ (2021) https://arxiv.org/abs/2101.03175
20. Rastinejad+ (2022) https://arxiv.org/abs/2204.10864
21. Ghirlanda & Salvaterra (2022) https://arxiv.org/abs/2206.06390
22. Corsi+ (2023) https://arxiv.org/abs/2210.09536
23. Levan+ (2024) https://arxiv.org/abs/2307.02098
24. Srinivasaragavan+ (2024) https://arxiv.org/abs/2408.14586
25. Fryer+ (2024) https://arxiv.org/abs/2410.10378
26. Srinivasaragavan+ (2025, EP250108a) https://arxiv.org/abs/2504.17516
27. Dong+ (2025) https://arxiv.org/abs/2506.22914
28. Schroeder+ (2025) https://arxiv.org/abs/2507.15928
29. Gupta+ (2025) https://arxiv.org/abs/2508.00142
30. Gottlieb (2025) https://arxiv.org/abs/2509.04551
31. O'Dwyer+ (2025) https://arxiv.org/abs/2512.08822
32. Srinivasaragavan+ (2025, EP250827b) https://arxiv.org/abs/2512.10239
33. Lloyd-Ronning, Bromberg & Piran (2026) https://arxiv.org/abs/2601.07928
34. Levan+ (2026) https://arxiv.org/abs/2607.26133
35. Yang, Troja+ (2026) https://arxiv.org/abs/2609.20787
36. Schneider, Levan+ (2026) https://arxiv.org/abs/2609.35697
```

### 6. Issue #11425 `### Notes`
```markdown
All radio bounds apply strictly to hidden **successful** classical top-hat jets (θ_j = 7°, log E_jet ~ N(51.0, 0.5) on [50, 52], log n ~ N(-0.5, 1.5) or log A* ~ N(-0.5, 1.0), p = 2.133, CSM/host detections treated as F_jet <= 1.3 F_det) across the audited 171-epoch Ic-BL / 63-epoch Ib/c catalog, and do not constrain deeply choked jets. Against digitized FIREFLY curves (Schroeder+25 Fig. 1), the model matches 4 peak points to 0.06 dex RMS (12-point RMS 0.76 dex, with -1.0 to -1.73 dex early/90° offsets and -0.95/-0.52 dex vs afterglowpy); both ±0.3 dex (9.8-12.0% for k=0; 15.3-18.5% for k=1) and ±1.0 dex (8.5-16.5% for k=0; 13.3-25.3% for k=1) flux-shift envelopes are propagated around the <10.8% (10.75%) / <16.7% baseline.

Half B1 channel fractions use empirical anchors from 10 Group A SN-LGRBs and 11 SGRBs, Beta-shaped P_cc priors, and f_KN-faint = 0.2 (swept over [0, 0.5]); f_M moves across 32.9-53.2% across 9 sweeps while f_M,phys stays in 48.4-55.7%. The f_M,phys CI (40.8-59.1% at 95%) is a finite-sample composition interval for these 25 bursts conditional on the model, whereas the population merger parameter π_M,all has 95% CI [15.6, 53.0]%. Per-burst posteriors (e.g. GRB 111005A P(C_fail)=0.959, GRB 060505 P(M)=0.509) are model-conditional, and GRB 240825A / 230307A tests are retrospective out-of-sample checks without parameter retuning (not blind). Half B2 imaging MI separates data-anchored inputs (Covino+13 BAT6 A_V, Levan+26 Table 3 SN LF, Gompertz+18 Table 1 AT2017gfo) from the stated approximate Planck+UV SED model (with exact -2.5 log10(1+z) AB bandwidth stretching and disclosed T_SN / extinction sensitivity) and assumed nuisance/prior inputs (p_FA, f_KN-faint, subtraction floor, class priors). `submission/verify.py` (stdlib, numpy, scipy only; no network) reproduces all calculations under `python3 -I -B -W error submission/verify.py`; full derivations are in `submission/SOLUTION.md`.
```

### 7. Issue #11425 `### Materials`
Update the pinned commit URL from `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` to the new Round 2 commit SHA once `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, `README.md`, and refreshed `verify_output.txt` are pushed.
