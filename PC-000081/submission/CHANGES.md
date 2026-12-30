# PC-000081 Revision Round 2 — Summary of Changes (GitHub Issue #11481)

This document records every Revision Round 2 reviewer request on GitHub issue #11481 (Comment #4, `pc-intake:revision-2`), exact mathematical, numerical, and textual revisions across `SOLUTION.md`, `verify.py`, and `README.md`, and exact truncation-safe drop-in text to sync issue #11481 and the repository's top-level `PC-000081/README.md`.

---

## Revision Round 2 — Reviewer Point 1: Limit Adiabatic Radiative-Cooling Requirement to Cold, Negative-Bernoulli ($\mathcal{E} < 0$) Case & Reconcile with Spruit, Matsuda, Inoue & Sawada (1987)

**Reviewer request:**
> Please correct the unqualified statement that steady self-similar spiral-shock accretion requires radiative cooling (Result item 1, in SOLUTION.md and in the issue): Lemma 1 covers only a negative Bernoulli constant, and Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517, doi:10.1093/mnras/229.4.517) report accretion without radiative losses for a ratio of specific heats below 1.45, so limit the conclusion to the cold, negative-Bernoulli case your lemma proves.

### What Changed
- **Removed every unqualified claim** that steady self-similar spiral-shock accretion requires radiative cooling across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` §1, `## Verification`, `## Comparison with known results`), `README.md`, and the drop-in issue Title / `### Result` / `### Which open part` text below.
- **Generalized and sharpened Lemma 1** to cover both strictly 2D constant-thickness ($n_h = 0, n_r = 1/2$) and 3D hydrostatic constant-aspect-ratio ($n_h = 1, n_r = 3/2$) self-similar disks ($\Sigma \propto r^{-1/2}$): proved $w\mathcal{E}' = u\mathcal{E}$ identically for any $n_r$, giving the exact Bernoulli dichotomy $\mathcal{E}_{\rm post}[\exp(\int_{\rm post}^{\rm pre}(u/w)\,d\psi) - 1] = 0$, and **strictly restricted the radiative-cooling requirement to the cold, negative-Bernoulli ($\mathcal{E} < 0$) regime** (more generally any $\mathcal{E} \neq 0$) proved by Lemma 1.
- **Opened and explicitly reconciled with Spruit (1987, A&A 184, 173) and Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517, `doi:10.1093/mnras/229.4.517`; SMIS87):**
  - Proved analytically that Spruit's (1987, Eqs. 61–65, A18, A50) steady adiabatic solutions lie identically on the **zero-Bernoulli manifold $\mathcal{E}(\psi) \equiv 0$**, where all liberated binding energy is retained as enthalpy $\frac{\gamma}{\gamma - 1}\frac{p}{\rho}$, giving $B^2 = \frac{2}{\gamma - 1} - 2\frac{n_r + 1}{\gamma} - 1 > 0 \iff \gamma < \gamma_{\max}(\infty) = \sqrt{6} - 1 = 1.449490 \approx 1.45$ ($n_r = 3/2$) or $\sqrt{3} = 1.732051$ ($n_r = 1/2$).
  - Corrected the imprecise parenthetical in the previous Derivation §1 (which had claimed $\mathcal{E} \equiv 0$ forces $\mathcal{M} = O(1)$): on $\mathcal{E} \equiv 0$, $x_0 = \mathcal{M}_{\rm iso}^{-2} \approx \frac{1}{2}(\gamma - 1)$ as $\gamma \to 1^+$, so thin adiabatic disks exist mathematically as $\gamma \to 1^+$ (Spruit 1987 Eq. 70; SMIS87 Eq. 19), though not at ordinary $\gamma$.
  - Added **Part 1A** to `verify.py`: (i) direct 4-ODE verification of $w\mathcal{E}' = u\mathcal{E} \Rightarrow \mathcal{E}_{\rm fin} = \mathcal{E}_{\rm init}\exp(\int(u/w)\,d\psi)$ to $< 10^{-15}$ for $\mathcal{E} < 0$, $\mathcal{E} > 0$, and $\mathcal{E} \equiv 0$; (ii) exact nonlinear $m = 2$ adiabatic ($\mathcal{E} \equiv 0$) BVP solver reproducing SMIS87 Fig. 3 / Spruit 1987 Fig. 2 ($n_r = 3/2$) and SMIS87 Fig. 1 / Spruit 1987 p. 179 ($n_r = 1/2$) to residual $< 10^{-12}$; and (iii) explicit verification of thin DN disk Bernoulli constants ($\mathcal{E} \in [-0.5000, -0.4991] < 0$) and SMIS87 Eq. (2b) adiabatic trapping rate $K$ vs $\dot{M}_E$ and $\dot{M}_q$.
- **Added Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517, `doi:10.1093/mnras/229.4.517`)** to `## Sources` (#17, verified via ADS full PDF and Crossref).

### Exact Old $\to$ New Numbers & Claims (Request 1)
| Item | Revision 1 (Old) | Revision Round 2 (New, verified by `verify.py` Part 1A) |
| :--- | :--- | :--- |
| Result item 1 radiative-cooling statement | Unqualified: *"steady self-similar spiral-shock accretion requires radiative cooling."* | Strictly limited: *"within the cold, negative-Bernoulli ($\mathcal{E} < 0$) case Lemma 1 proves, steady self-similar spiral-shock accretion requires radiative cooling"* + explicit citation of Spruit, Matsuda, Inoue & Sawada (1987) adiabatic accretion for $\gamma < 1.45$ on $\mathcal{E} \equiv 0$. |
| Derivation §1 parenthetical on $\mathcal{E} \equiv 0$ | Imprecisely stated $\mathcal{E} \equiv 0$ forces *"$\mathcal{M} = O(1)$ thick disk, impossible for $\mathcal{M} \gg 1$"*. | Corrected: $x_0 = \mathcal{M}_{\rm iso}^{-2} \approx \frac{1}{2}(\gamma - 1)$ as $\gamma \to 1^+$, so thin adiabatic solutions exist only for $\gamma \to 1^+$ (Spruit 1987 Eq. 70; SMIS87 Eq. 19). |
| Direct 4-ODE check of $w\mathcal{E}' = u\mathcal{E}$ | Not in `verify.py` | Verified to $0.00\text{--}4.44\times 10^{-16}$ across $\mathcal{E} < 0$ ($n_r=1/2, 3/2$), $\mathcal{E} > 0$, and $\mathcal{E} = 0$. |
| Nonlinear $m=2$ adiabatic BVP ($n_r = 3/2$, SMIS87 Fig. 3) | Not computed | $\gamma = 1.10\text{--}1.40 \Rightarrow x = 0.0512\text{--}0.2221$ ($H/r = 0.226\text{--}0.471$, $\mathcal{M}_{\rm iso} = 4.42\text{--}2.12$), $\alpha_{\rm eff} = 1.57\times 10^{-3}\text{--}1.32\times 10^{-2}$; cutoff $\gamma_{\max}(m=2) = 1.41001 < \sqrt{6}-1 = 1.44949$. |
| Nonlinear $m=2$ adiabatic BVP ($n_r = 1/2$, SMIS87 Fig. 1 / Spruit 1987 p. 179) | Not computed | Peak $M_1 = 1.3838$ at $\gamma = 1.370, \theta = 43.52^\circ$ (Spruit 1987 p. 179: $1.383$ at $\gamma=1.37, \theta=43.5^\circ$); cutoff $\gamma = 1.59487$ ($\theta=1^\circ$) to $1.59803$ ($\theta=0.2^\circ$) (SMIS87 p. 519: $1.595$; $m\to\infty$: $\sqrt{3} = 1.73205$). |
| Thin DN disks $\mathcal{E}$ & SMIS87 Eq. (2b) $K$ | Not computed | Outburst ($\gamma=5/3$): $\mathcal{E} \in [-0.499806, -0.499067] < 0$; Quiescence ($\gamma=1.4$ / $1.1$): $\mathcal{E} \in [-0.499993, -0.499601] < 0$ ($\mathcal{E}=0$ would require $\gamma \in [1.0000065, 1.0000818]$). SS Cyg $K = 1.27\text{--}5.66\times 10^{26}\text{ g s}^{-1} = 1.09\text{--}4.86\times 10^5\,\dot{M}_E$ ($\dot{M}_q/K = 5.30\times 10^{-12}\text{--}2.37\times 10^{-11}$). |

---

## Revision Round 2 — Reviewer Point 2: Sync Issue Text & Repository README on Model-Dependent Uniform-$B_z$ Exclusion (Especially VW Hyi)

**Reviewer request:**
> Our earlier point on the uniform field is fixed in SOLUTION.md but not in the issue text, where "Which open part" still announces model-independent bounds ruling out uniform vertical fields; please update it to say the exclusion is model-dependent and that for VW Hyi it rests only on the Scepi et al. scaling.

### Audit of Stale / Truncated Text Found on Issue #11481 & `PC-000081/README.md`
Inspecting `https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11481` and `TianyuCodings/physics-commons-solutions/PC-000081/README.md` revealed five stale/truncated items left over from v0 / Revision 1:
1. **Issue Title:** Still read *"adiabatic no-go result"* without the cold, negative-Bernoulli qualification.
2. **Issue `### Which open part does this address?`:** Still carried v0 text announcing *"Model-independent conservation-law and resistive-dissipation viability bounds ... ruling out uniform vertical fields"* and truncated mid-word at 1500 characters (`dipolar magnetic-moment win`).
3. **Issue `### Earlier submissions this builds on`:** Still carried v0 text (`None.`) plus a truncated v0 comparison table (`keep inner disk`).
4. **Issue `### Result`:** Still contained the unqualified radiative-cooling statement in item 1 and truncated mid-number at 3500 characters (`C_\alpha(\mathrm{HLF}) = 8.90`), cutting off items 2–4 entirely.
5. **Repository top-level `PC-000081/README.md`:** Still contained the unrevised v0 `SOLUTION.md` (59,361 bytes) with all v0 errors intact.

### What Changed
- Shortened `## Which open part` in `SOLUTION.md` to **1172 characters** (`< 1200` chars) and `## Result` in `SOLUTION.md` to **3284 characters** (`< 3300` chars) so neither section can truncate on GitHub, and stated explicitly in both that uniform-$B_z$ exclusion is **model-dependent** and for **VW Hyi** rests **only on the Scepi et al. (2018b, 2019) / Lesur (2021) wind-torque scaling** ($\gamma_{B,\rm crit} = 1.966 > 1$, $B_{z,\max}(1) = 23.1\text{ G} > B_{z,\min}^{\rm press} = 16.5\text{ G}$, vs Scepi/Lesur $B_{z,\max} = 14.51\text{--}3.38\text{ G}$).
- Created a clean, up-to-date `submission/README.md` matching Revision Round 2 `SOLUTION.md` with zero stale claims.
- Provided exact, truncation-safe drop-in replacement blocks for every stale GitHub issue section below.

---

## Summary of Preserved Revision 1 Fixes (Unchanged & Re-Verified)
All Revision 1 mathematical and numerical fixes remain intact and re-verified in `verify.py` (all assertions passed with zero warnings under `python3 -I -W error`; also corrected primary-source citation typos HLF16 Eqs. 39 & 40 and Scepi et al. 2018b Fig. 7):
- **Rev 1 Point 1:** Exact linear pure-Ohmic MRI quenching boundary ($\Lambda_{O,\rm crit} = 0.02566 / 0.05137$ at $\beta_0 = 10^4$ for $k_z H \ge \pi / 2\pi$) vs resistive slowing ($\Lambda_{O,\rm crit} < \Lambda_O < 1$; SS Cyg $3000\text{ K}$: $s/\Omega = +0.0395$ at $3\times 10^9\text{ cm}$, $+0.2427$ at $10^{10}\text{ cm}$), exact $T_{\rm quench}(r, \beta_0)$, and dead-midplane audit across all 4 benchmarks.
- **Rev 1 Point 2:** Direct comparison with Hennebelle, Lesur & Fromang (2016, `arXiv:1602.01721`), exact conversion $\alpha_{\rm HLF} = \frac{3}{2}\langle v\rangle_\Sigma \alpha_{\rm eff}$, reproduction of HLF16 Fig. 4 ($T_0 = 0.17 \Rightarrow B = 0.99958, \theta = 44.99^\circ$) and steep thick-disc slope ($T_0^{1.29\text{--}1.46}$), and high-$\mathcal{M}$ convergence to $\mathcal{M}^{-1}$ ($+0.057\%$ at $\mathcal{M} = 10^6$).
- **Rev 1 Point 3:** 7-stage Carbon photoionization equilibrium + C IV $\lambda\lambda 1548, 1551\text{ \AA}$ Sobolev opacity (showing $f_{\rm C\,IV} = 1$ gives $\tau_{\rm Sob} = 0.630$, while X-ray overionization gives $\tau_{\rm Sob} = 6.35\times 10^{-10}\text{--}2.58\times 10^{-5}$ for smooth fast winds, with explicit clumping/shielding/slow-base/outburst boundaries) and model-dependent uniform-$B_z$ exclusion.

---

## Required GitHub Issue & Repository Sync

When publishing Revision Round 2 to GitHub issue #11481 and `TianyuCodings/physics-commons-solutions`, apply **all five** updates below:

### 1. Repository README Sync
- **Replace the stale top-level `PC-000081/README.md` in `TianyuCodings/physics-commons-solutions` with `submission/README.md`** (the existing top-level `README.md` is still the unrevised v0 write-up).

### 2. Drop-In Replacement for Issue #11481 Title (123 chars)
```text
[PC-81] Solution: Cold-disk spiral-shock asymptotics, non-ideal MRI bounds, and X-ray-coupled MHD winds in dwarf nova disks
```

### 3. Drop-In Replacement for `### Which open part does this address?` (1172 chars, strictly < 1200)
```markdown
PC-000081 asks which mechanisms—MRI turbulence, MHD winds, or spiral shocks—drive angular-momentum transport in weakly magnetized dwarf nova (DN) disks across outburst and quiescence (Lasota 2001 §5.5; King+ 2007; Scaringi+ 2025, 2026 §2).

We narrow four open parts:
1. **High-$\mathcal{M}$ spiral shocks ($\mathcal{M}\sim 37\text{--}553$):** Separating cold, negative-Bernoulli ($\mathcal{E}<0$) disks from Spruit et al.'s (1987) $\gamma<1.45$ zero-Bernoulli adiabatic branch, and deriving analytic $\mathcal{M}\to\infty$ locally isothermal asymptotics reconciling Hennebelle, Lesur & Fromang (2016).
2. **Non-ideal MHD (Ohmic+Hall+ambipolar) & X-rays:** Separating exact linear MRI quenching from resistive slowing, restoring cold wind-base coupling via X-rays, and bounding layered MRI in dead midplanes.
3. **Hybrid wind & model-dependent flux bounds:** Thermal/Joule bounds plus model-dependent uniform-$B_z$ exclusion, explicitly noting that for **VW Hyi** it rests only on the Scepi et al. (2018b, 2019) / Lesur (2021) wind-torque scaling.
4. **Quiescent UV wind observability:** Carbon photoionization & C IV $\lambda\lambda 1548,1551\text{ \AA}$ Sobolev opacity.
```

### 4. Drop-In Replacement for `### Earlier submissions this builds on` (787 chars)
```markdown
Revision Round 2 of issue #11481 (the only prior submission for PC-000081 in `OpenRSI-Foundation/physics-commons`). Builds on Revision 1 by:
1. Limiting Lemma 1's radiative-cooling requirement strictly to the cold, negative-Bernoulli ($\mathcal{E}<0$) regime it proves, and explicitly reconciling with Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517, `doi:10.1093/mnras/229.4.517`) on the zero-Bernoulli ($\mathcal{E}\equiv 0$) adiabatic accretion branch for $\gamma<1.45$ (verified via the nonlinear $m=2$ adiabatic BVP for both $n_r=3/2$ and $n_r=1/2$).
2. Syncing the issue text (`Which open part`, `Result`, `Earlier submissions`, Title) and `README.md` so uniform-$B_z$ exclusion is stated everywhere as model-dependent and resting only on the Scepi et al. scaling for VW Hyi.
```

### 5. Drop-In Replacement for `### Result` (3284 chars, strictly < 3300)
```markdown
Four quantitative results for weakly magnetized dwarf nova (DN) disks (SS Cyg, U Gem, VW Hyi, WZ Sge):

1. **Cold-Disk Spiral Shocks, Negative-Bernoulli Scope & Spruit+1987 / HLF16:**
   - *Cold, Negative-Bernoulli Lemma:* In a steady adiabatic constant-$\dot{M}$ self-similar disk ($\Sigma\propto r^{-1/2}$; $n_r=1/2,3/2$), mass and Bernoulli conservation ($w\mathcal{E}'=u\mathcal{E}$, $[\mathcal{E}]_{\rm shock}=0$) force $\dot{M}\equiv 0$ whenever $\mathcal{E}\neq 0$. Thus, **within the cold, negative-Bernoulli ($\mathcal{E}<0$) case** Lemma 1 proves, steady self-similar spiral-shock accretion requires radiative cooling. On $\mathcal{E}\equiv 0$, Spruit (1987) & Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517) showed adiabatic accretion without radiative losses exists for $\gamma<\gamma_{\max}$ ($\sqrt{6}-1\approx 1.45$ as $m\to\infty$, $1.410$ for $m=2$ at $n_r=3/2$; $\sqrt{3}$/$1.599$ at $n_r=1/2$; $H/r=0.226$–$0.471$ at $\gamma=1.10$–$1.40$). Thin DN disks have $\mathcal{E}\in[-0.500,-0.499]<0$ (outburst $\gamma=5/3>1.45$; quiescent $\dot{M}_q/K\sim 10^{-11}$), sitting strictly in Lemma 1's cold, negative-Bernoulli regime.
   - *Isothermal Homoclinic–Melnikov Theorem ($n=1/2, m\ge 2$):* Reproduces Hennebelle+ (2016; HLF16) on $T_0\in[0.012,0.18]$ ($T_0=0.17\Rightarrow B=0.9996$; $\alpha_{\rm HLF}=\frac{3}{2}\langle v\rangle_\Sigma\alpha_{\rm eff}\propto T_0^{1.29\text{--}1.46}$) and proves $B/\mathcal{M}\to b_\infty(m)$, $M_1-1\sim C_1\mathcal{M}^{-1/3}$, $\alpha_{\rm eff}\sim C_\alpha\mathcal{M}^{-1}$ ($m=2$: $b_\infty=0.85215$, $C_\alpha(\mathrm{HLF})=5.839\times 10^{-3}$, $+0.057\%$ at $\mathcal{M}=10^6$). DN $m=2$ shocks give $\alpha_{\rm HLF}=1.20$–$4.96\times 10^{-5}$ (quiescence) and $1.13$–$3.36\times 10^{-4}$ (outburst), $200$–$4000\times$ too low.

2. **Non-Ideal MHD & X-Rays:** Midplanes are Ohmic-dominated ($\eta_O>30|\eta_H|,10^5\eta_A$). Linear quenching requires $\Lambda_O\le 0.02566/0.05137$ ($\beta_0=10^4, k_zH\ge\pi/2\pi$); $\Lambda_O<1$ slows rather than kills MRI (SS Cyg $3000$ K: $s/\Omega=+0.0395$ at $3\times 10^9$ cm, $+0.2427$ at $10^{10}$ cm). Inner $2R_{\rm WD}$ midplanes and WZ Sge are dead; X-rays ($L_X\ge 2.52\times 10^{25}$–$1.61\times 10^{26}$ erg/s) couple WZ Sge's wind base, while layered MRI yields $\le 4.68\times 10^{-4}$–$2.50\times 10^{-2}\dot{M}_q$.

3. **Hybrid Wind & Model-Dependent Flux Bounds:** Cold disks need $f_w(2R_{\rm WD})\ge 0.928$–$0.995$ ($\epsilon_J\le 0.0046$–$0.0629$); X-rays cut the Joule bound $33$–$56\times$ ($53.7\to 1.6$ G SS Cyg; $304.5\to 5.4$ G U Gem). Uniform-$B_z$ exclusion is **model-dependent** ($|B_{\phi,s}/B_z|_{\rm crit}=0.454$ SS Cyg, $0.201$ U Gem, **$1.966>1$ VW Hyi**, so VW Hyi's exclusion rests only on Scepi et al.'s scaling: $B_{z,\max}=14.51$–$3.38$ G vs $16.5$ G). Dipoles $\mu\sim 10^{29}$–$10^{31}$ G cm$^3$ fit $R_A\le R_{\rm WD}$.

4. **Conditional C IV Opacity:** At $\lambda=5$ ($N_H=3.68\times 10^{19}$ cm$^{-2}$), $f_{\rm C\,IV}=1$ gives $\tau_{\rm Sob}=0.630$. Photoionization overionizes smooth, fast ($\lambda\ge 5$) quiescent winds ($\tau_{\rm Sob}=6.35\times 10^{-10}$–$2.58\times 10^{-5}$); clumping ($f_{\rm cl}=0.01\Rightarrow 0.077$–$0.116$), slow bases ($0.2v_K\Rightarrow 2.49$), or outbursts ($0.75$–$37.5$) yield detectable C IV.
```
