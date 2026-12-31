# Revision Round 2 Summary for PC-004597 (Response to Review of Issue #11938)

This revision directly addresses Reviewer Round-2 Request 1 on Physics Commons Issue `#11938`, resolves two additional technical defects uncovered during our primary-source audit of `arXiv:astro-ph/0312046` and `arXiv:astro-ph/0308252`, accelerates `verify.py` with bit-for-bit identical output, replaces the stale Round-0 `README.md`, and supplies complete non-truncated replacement fields to synchronize GitHub Issue `#11938`. All numerical outputs are reproduced by `(cd /tmp && python3 -W error -u /workspace/submission/PC-004597/verify.py)` (offline, stdlib + `numpy` + `scipy` only, exit code `0`, zero warnings, runtime `36.92 s` on 10 workers).

---

## Response to Reviewer Request 1 (Revision Round 2)

> **Verbatim reviewer request (`#11938`, Comment 4):**
> 1. Please revise Theorem A1.1 (Result item 1, Derivation 1.1, the issue title and verify.py): Schekochihin et al. (2004, arXiv:astro-ph/0312046, Sec. 4.3.2) already give saturation (gamma = 0) of this model, with sigma_perp = 4 sigma_par, at sigma_perp ~ 0.078 with spectral exponent s ~ 0.23, which is your R_crit = 0.117. Attribute the threshold to that paper and present as new only what goes beyond it (for example the f_mix parametrisation and the resulting E_M/W_d bound).

### Exact Changes Made

1. **Direct LaTeX + PDF audit of `arXiv:astro-ph/0312046` (and companion PRL `arXiv:astro-ph/0308252`):**
   - Verified directly from `sctmm_astro-ph.tex` and the typeset PDF of **Schekochihin, Cowley, Taylor, Maron & McWilliams (2004, ApJ 612, 276, `arXiv:astro-ph/0312046`)**:
     - **Sec. 4.3.1, Eq. (47)** (`\label{FPEq}`): Anisotropic folded-field Fokker–Planck PDE (**fixed Round-1's erroneous equation number `Eq. 25` $\to$ `Eq. 47`**!).
     - **Sec. 4.3.1, Eqs. (48)–(56)**: Definitions of $\gamma_\perp, \sigma_\perp, \sigma_\parallel$, eigenfunction $M(k) = (\mathrm{const})e^{\gamma t}k^s K_0(k/k_\eta)$, growth rate $\gamma$ (Eq. 55), and spectral slope $s$ (Eq. 56).
     - **Sec. 4.3.2 (*Solution of the Model*)**: Under $\sigma_\perp = 4\sigma_\parallel$ (isotropic $k<k_s$, purely 2D $k>k_s$), explicitly obtains saturation ($\gamma = 0$) at $\sigma_\perp = 4\sigma_\parallel \simeq 0.078$ with spectral exponent $s \simeq 0.23$.
   - Also inspected the companion Letter cited inside `astro-ph/0312046` Sec. 4.3.1–4.3.2: **Schekochihin, Cowley, Taylor, Hammett, Maron & McWilliams (2004, Phys. Rev. Lett. 92, 084504, `arXiv:astro-ph/0308252`)** (added to `## Sources` as item 3), which gives the same PDE (Eq. 8), the same saturation threshold $\sigma_\perp = 4\sigma_\parallel \simeq 0.078$, $s \simeq 0.23$ (Eq. 9), and a finite-correlation-time square-root closure with a 2D-mixing energy fraction $r_{\rm 2D}$ (Eqs. 11–14, without deriving an explicit closed-form $E_{M,\max}/W_d$ arrest bound or $\mathrm{Re}$-dependent upper bound on the mixing fraction).

2. **Explicit attribution & exact algebraic correspondence in `SOLUTION.md` (Result item 1, Derivation 1.1, Verification A1, Comparison table), `README.md`, and `verify.py`:**
   - Withdrew all claims that the $\gamma = 0$ saturation threshold ($R_{\rm crit} \approx 0.117$) is newly discovered. Explicitly attributed it to **Schekochihin et al. (2004, `arXiv:astro-ph/0312046`, Sec. 4.3.2, Eqs. 47–56; also PRL 92, 084504, `arXiv:astro-ph/0308252`, Eqs. 8–9)**.
   - Displayed and machine-verified to $<10^{-15}$ in both `Derivation` 1.1 and `verify.py` Section A1 the exact conversion:
     $$\sigma_\perp = 4\sigma_\parallel = \frac{2}{3}R \iff R = \frac{3}{2}\sigma_\perp = 6\sigma_\parallel = \sigma_\perp + 2\sigma_\parallel = \frac{6}{5}(\sigma_\perp+\sigma_\parallel),$$
     mapping $3R^2 - 26R + 3 = 0 \implies R_{\rm crit} = \frac{13 - 4\sqrt{10}}{3} \approx 0.11696312$ ($\simeq 0.117$) directly to Schekochihin et al. (2004, Sec. 4.3.2)'s $\sigma_{\perp,\rm crit} = \frac{2(13-4\sqrt{10})}{9} \approx 0.07797541$ ($\simeq 0.078$), $\sigma_{\parallel,\rm crit} = \frac{13-4\sqrt{10}}{18} \approx 0.01949385$, and $s_{\rm crit} = \frac{6R_{\rm crit}}{3+R_{\rm crit}} \approx 0.225148$ ($\simeq 0.23$).

3. **Isolated strictly what goes beyond Schekochihin et al. (2004) as new — and fixed an off-by-1 algebra error in Eq. (5):**
   - **What is new in Theorem A1.1:**
     1. Exact closed-form surds for Schekochihin et al. (2004)'s numerical threshold ($R_{\rm crit} = (13-4\sqrt{10})/3$ and arrest coefficient $(1-R_{\rm crit})/R_{\rm crit} = (10+4\sqrt{10})/3 \approx 7.549704$);
     2. Explicit sub-$k_s$ shear-rate 2D-mixing fraction parametrization $f_{\rm mix}\in[0,1]$ coupled dynamically to $k_s(t)$ and proof that for all finite $\mathrm{Re}$ and $\mathrm{Pm}$,
        $$\frac{E_{M,\max}}{W_d} \le \frac{1 - R_{\rm crit}}{R_{\rm crit}\,f_{\rm mix}} = \frac{10 + 4\sqrt{10}}{3\,f_{\rm mix}} \approx \frac{7.5497}{f_{\rm mix}};$$
     3. Extracting the analogous closed-form arrest bound from PRL 92, 084504 Eqs. (13)–(14)'s $r_{\rm 2D}$ energy-fraction closure,
        $$\frac{E_{M,\max}}{W_d} \le \sqrt{1 + \frac{4(1-R_{\rm crit}^2)}{5R_{\rm crit}^2\,r_{\rm 2D}}} - 1 \approx \sqrt{1 + \frac{57.6779}{r_{\rm 2D}}} - 1,$$
        which reduces **identically** to $7.549704$ at $r_{\rm 2D}=4/5$ (PRL's Stokes-regime fit value);
     4. Quantitative equipartition-survival bound $f_{\rm mix} \lesssim 7.55\,\mathrm{Re}^{-1/2}$ ($r_{\rm 2D} \lesssim 57.7\,\mathrm{Re}^{-1}$), verified by Chang–Cooper PDE integrations.
   - **Off-by-1 algebra bug caught & fixed (old vs new):**
     - **Old (Round 0/1 Eq. 5 & `verify.py`):** Erroneously wrote $E_{M,\max}/W_d \le 1 + \frac{1-R_{\rm crit}}{R_{\rm crit}\,f_{\rm mix}} \approx 1 + 7.5497/f_{\rm mix}$ (`8.55, 16.10, 38.75` at $f_{\rm mix}=1.0, 0.5, 0.2$), forgetting to subtract $1$ when converting $\gamma_\nu/\gamma_s \ge (k_\nu/k_s)^{2/3} = 1 + E_M/W_d$ into $E_M/W_d$.
     - **New (Round 2 Eq. 5c & `verify.py`):** Proved exact inequality $\gamma_\nu/\gamma_s - 1 \ge E_M/W_d$ for all $k_f < k_s \le k_\nu$, giving $E_{M,\max}/W_d \le \frac{1-R_{\rm crit}}{R_{\rm crit}\,f_{\rm mix}} = \frac{10+4\sqrt{10}}{3\,f_{\rm mix}} \approx 7.5497/f_{\rm mix}$ (`7.55, 15.10, 37.75` at $f_{\rm mix}=1.0, 0.5, 0.2$; finite-$\mathrm{Re}$ $R=R_{\rm crit}$ roots `7.52, 14.90, 35.13, 82.54` at $\mathrm{Re}=10^4$). Added deep-asymptotic PDE tightness check at $\mathrm{Re}=10^6, \mathrm{Pm}=10^{16}$ confirming convergence directly to `7.5497/f_mix` (`7.4372` vs `7.5497`, gap `1.49%`; `14.8675` vs `15.0994`, gap `1.54%`).

4. **Revised Issue Title, `README.md`, `verify.py`, Bibliography, and GitHub Issue Sync:**
   - **Old Title (`#11938`):** `[PC-4597] Solution: Anisotropic folded-field and tearing analysis of nonlinear small-scale dynamo growth: mixing-arrest threshold R_crit=0.117`
   - **New Title (synchronized across `SOLUTION.md`, `README.md`, and `## Updated GitHub Issue Fields` below):** `[PC-4597] Solution: Folded-field mixing-arrest bound, two-branch FKPP cutoff-migration law, front-depletion identity, and low-Pm Joule-cone closure`
   - **Updated `verify.py`:** Revised Section A1 headers, comments, assertions, and printed output to attribute the $\gamma=0$ threshold to Schekochihin et al. (2004, `astro-ph/0312046`, Sec. 4.3.2, Eqs. 47–56), verify $(\sigma_\perp, \sigma_\parallel, s) \leftrightarrow (R_{\rm crit}, s)$ and the PRL $r_{\rm 2D}$ correspondence to $<10^{-12}$, fix the off-by-1 bound and add deep-asymptotic tightness assertions, and parallelize the 10 independent Section B3 3D DNS runs via `spawn`-safe `ProcessPoolExecutor` (cutting wall time from `159–322 s` to **`36.92 s`** on 10 workers with **bit-for-bit identical** results across all 181 numerical output lines).
   - **Bibliography & stale Round-0/1 cleanup:** Verified all 17 arXiv sources via arXiv API + Crossref, added `arXiv:astro-ph/0308252` (Schekochihin et al. 2004, PRL 92, 084504), fixed McKay, Berera & Ho (2019)'s title to exact *Fully resolved array of simulations investigating the influence of the magnetic Prandtl number on magnetohydrodynamic turbulence*, wrote a fresh superseding `README.md`, and sized `Result` (`3496 < 3500`), `Which open part` (`1452 < 1500`), `Sources` (`2848 < 3000`), and `Comparison with known results` (`2259 + 24 = 2283 < 2500`) so automated GitHub syncing cannot truncate any field.
   - **All Round-1 revisions retained cleanly:** Hermitian-fixed $32^3\text{--}48^3$ 3D quasistatic-MHD DNS claiming only weaker-than-isotropic braking (`q` and Gaussian shape labeled untested), complete 9-row low-$\mathrm{Pm}$ DNS benchmark reporting $\sim 2\times$ gaps across $c_\mu\in\{0.555,0.65,0.80\}$ with Sahoo et al. (2011) Table 1/Table 3 audit and invalid fixed-$\mathrm{Rm}$ fit dropped, and scaling-estimate $(\mathrm{Re},\mathrm{Pm})$ regimes attributing $n=1$ to Schekochihin (2022, Sec. 13.3.3, Eq. 216, `arXiv:2010.00699`).

---

## Updated GitHub Issue Fields (Ready to Sync Issue `#11938`)

Audit of live GitHub Issue `#11938` revealed that Round 1 only updated `### Result` (which was truncated mid-equation at 3,500 chars) and `### Materials`, leaving **Title**, **`### Which open part does this address?`**, **`### Earlier submissions this builds on`**, and **`### Sources used`** truncated or stuck on stale Round-0 text. Below are complete, non-truncated replacement fields for all 6 editable fields of Issue `#11938`:

### Title
```text
[PC-4597] Solution: Folded-field mixing-arrest bound, two-branch FKPP cutoff-migration law, front-depletion identity, and low-Pm Joule-cone closure
```

### Which open part does this address?
Addresses both open parts of PC-4597 (Rincon 2019, Sec. 3.5.3) beyond isotropic EDQNM (`#10573`; Irshad, Subramanian & Bhat 2026):
1. **Large-$\mathrm{Pm}$ nonlinear growth ($\mathrm{Rm}\gg\mathrm{Re}\gg 1$):** Quantitative $f_{\rm mix}$ arrest bound on folded-field mixing suppression (extending Schekochihin et al. 2004 Sec. 4.3.2's $\gamma=0$ threshold), two-branch FKPP cutoff-migration law across resistive/tearing/reconnection sinks, Rankine–Hugoniot front kinetic-depletion identity, and general-$n$ scaling estimates extending Schekochihin (2022, Eq. 216).
2. **Low-$\mathrm{Pm}$ saturation ($\mathrm{Re}\gg\mathrm{Rm}\gg 1$):** Spheroidal $(k,\mu)$ Joule-cone closure yielding untested asymptotic predictions for sub-resistive spectra, $q=3c_\mu/(4+c_\mu)$, and ultra-low-$\mathrm{Pm}$ plateau; 4-band spectrum and $E_M/E_K(\mathrm{Rm})$ scaling; and moderate-$\mathrm{Re}$ 3D quasistatic-MHD DNS showing weaker-than-isotropic braking in uniform and tangled fields.

**What remains open:** (i) Asymptotic 3D MHD DNS at $\mathrm{Rm}\gg\mathrm{Re}\gg 10^4$ ($\mathrm{Pm}\gg\mathrm{Re}^{9/10}$) and $\mathrm{Pm}\lesssim 10^{-4}$ ($\mathrm{Re}\gg\mathrm{Rm}\gg 10^3$); (ii) high-$\mathrm{Re}$ 3D MHD tests of the closure predictions ($q$, sub-resistive slopes, plateau; our 3D quasistatic DNS already shows non-Gaussian tails from nonlocal angular transfer); (iii) $\mathcal{O}(1)$ prefactors of the $(\mathrm{Re},\mathrm{Pm})$ scaling boundaries.

### Earlier submissions this builds on
Earlier issues: `#10573`.

| Aspect | Literature | `#10573` | This Work (Revised & Attributed) |
|---|---|---|---|
| **Large-Pm folded arrest & efficiency** | **Schekochihin+ (2004, `astro-ph/0312046` Sec. 4.3.2; `0308252`):** $\gamma=0$ at $\sigma_\perp=4\sigma_\parallel\simeq 0.078$, $s\simeq 0.23$ ($R_{\rm crit}\approx 0.117$) & PRL $r_{\rm 2D}$; Schekochihin+ (2002): $0.1596$ ($\beta=1/2$); Xu & Lazarian (2016): $3/38$ ($\beta=3/2$) | Isotropic EDQNM only | **New beyond S04/S02/XL16:** $f_{\rm mix}$ bound $E_{M,\max}/W_d\le 7.5497/f_{\rm mix}$ ($f_{\rm mix}\lesssim 7.55\,Re^{-1/2}$; PRL $r_{\rm 2D}\lesssim 57.7\,Re^{-1}$); two-branch FKPP law $\frac{3}{8+20\beta}$ vs $\frac{1}{2\alpha_+(\beta)}$ ($\beta=1/2,5/6,9/10,3/2$; $0.13\text{--}0.42\%$ PDE) |
| **Flux diff. vs $C_E$** | Beresnyak (2012): $C_E=0.05\pm 0.005$ ($C_E=\Delta\Pi/\varepsilon$); Kriel+ (2025): $p_{\rm nl}=1$ at Pm=1 | $\zeta\to 0.086$ ($0.0456+0.0248$) | **Theorem A2.1 (new):** Rankine–Hugoniot split of $\Delta\Pi/\varepsilon$ and $-dE_K/(\varepsilon dt)$, reconciling `#10573` ($0.0453+0.0246=0.0699$) & Beresnyak ($0.0493+0.0013=0.0506$) |
| **Large-Pm regimes** | Schekochihin+ (2002): $Pm\sim Re^{1/2}$; **Schekochihin (2022, Sec. 13.3.3, Eq. 216): $Re\gg Pm^{6/5}$ ($n=1$)**; Galishnikova+ (2022): general-$n$ $\lambda_*$ | No folds/tearing | **Scaling estimates:** general-$n$ $Pm_{\rm tear}\sim Re^{(4n+1)/(4n+2)}$ ($Re^{9/10}$, $n=2$) & $E_{M,\rm cross}\sim Pm^{(2n+1)/(4n+1)}W_d$; 1D PDE: $81\text{--}86\%$ tearing, smooth $\zeta$ |
| **Low-Pm $\epsilon_K/\epsilon_T$** | Brandenburg (2011, 2014), Sahoo+ (2011, Table 3; `R1D` $\eta=10\times$ `R2D/R3D`), McKay+ (2019) | $(1+Pm)^{-1}$ ($4\text{--}5\times$ low) | **Spheroidal closure:** avoids $4\text{--}9\times$ collapse, **$\sim 2\times$ DNS gaps remain** ($c_\mu\in[0.555,0.80]$); Sahoo fit dropped. **3D DNS:** weaker braking ($6.8\text{--}12.8\times$); $q$, plateau **untested** |
| **Low-Pm $M(k), E_M/E_K$** | Schekochihin+ (2007): $k^{-11/3}$; Warnecke+ (2023): $Rm_c\sim 100\text{--}150$; Irshad+ (2026): $E_M/E_K\to 0.55$ | $0.591-3.39\,Rm^{-0.587}$ | 4-band $M(k)$ (untested $k^{-(3+\sigma)}$, $k^{-11/3}$) & $E_M/E_K\simeq\chi_\infty[1-(Rm_0/Rm)^{1/2}]$ fitting 11 DNS runs ($\chi_\infty=0.548\pm 0.039$, $Rm_0=118.5\pm 11.5$) |

### Result
Anisotropic study of nonhelical incompressible small-scale dynamos ($Re,Rm,Pm=\nu/\eta$), beyond isotropic EDQNM (`#10573`; Irshad+2026):

1. **Large-$Pm$ nonlinear growth ($Rm\gg Re\gg 1$):**
   - **Folded-field $f_{\rm mix}$ & $E_M/W_d$ arrest bound (Theorem A1.1, revised):** In the anisotropic Fokker–Planck PDE (Schekochihin+2004, `arXiv:astro-ph/0312046`, Sec. 4.3.1, Eq. 47; PRL 92, 084504, `0308252`, Eq. 8), the $\gamma=0$ threshold for $\sigma_\perp=4\sigma_\parallel$ ($\sigma_\perp\simeq 0.078$, $s\simeq 0.23$, i.e. $R_{\rm crit}=\frac{3}{2}\sigma_{\perp,\rm crit}=6\sigma_{\parallel,\rm crit}\approx 0.117$) **is already in Schekochihin+2004 (Sec. 4.3.2; `0308252`, Eq. 9)**. New here: closed-form $R_{\rm crit}=(13-4\sqrt{10})/3\approx 0.116963$; sub-$k_s$ shear-rate mixing fraction $f_{\rm mix}\in[0,1]$ giving $E_{M,\max}/W_d\le\frac{10+4\sqrt{10}}{3f_{\rm mix}}\approx 7.5497/f_{\rm mix}$ (and $\sqrt{1+57.68/r_{\rm 2D}}-1$ for PRL's $r_{\rm 2D}$, equal at $r_{\rm 2D}=4/5$); and $f_{\rm mix}\lesssim 7.55\,Re^{-1/2}$ ($r_{\rm 2D}\lesssim 57.7\,Re^{-1}$), PDE-verified.
   - **Two-branch FKPP cutoff-migration law (Theorem A1.2, new):** For $k_c\propto t^{-\beta}$ during $E_M\propto t$ ($f_{\rm mix}=0$), $\frac{1}{2\alpha}=\frac{\sigma^2-3\sigma+6}{10[1+\beta(\sigma+1)]}$ ($p_k$-independent): swept-tail $\frac{3}{8+20\beta}$ (Xu & Lazarian 2016: $3/38$) vs marginal $\frac{1}{2\alpha_+(\beta)}$ (Schekochihin+2002: $0.15959$; $0.11427$ [$n=1$], $0.10810$ [$n=2$], $0.07269$ [$\beta=3/2$]; 10 PDE runs match $0.13\text{--}0.42\%$).
   - **Rankine–Hugoniot front identity (Theorem A2.1, new):** $C_E=\frac{\Delta\Pi/\varepsilon}{1-(1-r_K)/(\lambda_{\rm IR}r_M)}$, $-dE_K/(\varepsilon dt)=\frac{1-r_K}{\lambda_{\rm IR}r_M}C_E$ (Beresnyak iff $r_K=1$; reconciles `#10573`: $0.0453+0.0246=0.0699$).
   - **Scaling regimes:** $Pm_{\rm res}\sim Re^{1/2}$ (Schekochihin+2002) & $n=1$ boundary $Re\gg Pm^{6/5}$ (**Schekochihin 2022, Sec. 13.3.3, Eq. 216**, `arXiv:2010.00699`), extended via Galishnikova+2022 to $Pm_{\rm tear}\sim Re^{(4n+1)/(4n+2)}$ ($Re^{9/10}$, $n=2$) & $E_{M,\rm cross}/E_K\sim(Pm/Pm_{\rm tear})^{(2n+1)/(4n+1)}$; 1D PDE: $81\text{--}86\%$ tearing, smooth $\zeta$ (no transition).

2. **Low-$Pm$ saturation ($Re\gg Rm\gg 1$):**
   - **Spheroidal Joule-cone closure (untested):** $-\partial_\mu[(1-\mu^2)\partial_\mu\psi]+\Lambda\mu^2\psi=\lambda_0\psi$ ($\lambda_0=\Lambda\langle\mu^2\rangle=2N/c_\mu$, err $9.36\times 10^{-8}$) caps $g_J\to\sigma=c_\mu$, predicting $\Pi_K\propto(k/k_\eta)^{-\sigma}$, $E\propto k^{-(5+2\sigma)/3}$, $M\propto k^{-(3+\sigma)}$, $\epsilon_K/\epsilon_M\propto Pm^q$ ($q=\frac{3\sigma}{4+\sigma}\in[0.333,0.500]$; $0.366$ at $0.555$), and a $Pm<Pm_J(Rm)$ plateau restoring $k^{-11/3}$.
   - **Benchmarks ($\sim 2\times$ gaps) & 3D test:** Avoids $4\text{--}9\times$ collapse ($c_\mu\in[0.555,0.80]$), **but DNS gaps reach $\sim 2\times$** (Sahoo+11 T3 `R2D` $0.1074$ vs $0.182\text{--}0.207$, `R1D` $0.0525$ vs $0.096\text{--}0.123$, B14 `Y7` $0.120$ vs $0.227\text{--}0.244$; Sahoo fit dropped: T1 $\eta_{\rm R1D}=10\eta_{\rm R2D,R3D}$). $E_M/E_K\simeq\chi_\infty[1-(Rm_0/Rm)^{1/2}]$ fits 11 DNS runs ($\chi_\infty=0.548\pm 0.039$, $Rm_0=118.5\pm 11.5$, RMS $0.0399$). $32^3\text{--}48^3$ Hermitian-fixed 3D DNS shows **only weaker braking than isotropic drag** ($6.84\times$ tangled, $12.78\times$ uniform; $q=0.575, 0.400$ vs $0.992$), **not** $q$ or Gaussian shape ($>2\times$ off at $|\mu|=0.25$, heavy tail $|\mu|\ge 0.35$).

### Claim
partial result

### Sources used
1. F. Rincon (2019), *Dynamo theories*, JPP 85, 205850401 — https://arxiv.org/abs/1903.07829
2. A. Schekochihin et al. (2002), *A model of nonlinear evolution and saturation of the turbulent MHD dynamo*, NJP 4, 84 — https://arxiv.org/abs/astro-ph/0207503
3. A. Schekochihin et al. (2004), *Saturated State of the Nonlinear Small-Scale Dynamo*, PRL 92, 084504 — https://arxiv.org/abs/astro-ph/0308252
4. A. Schekochihin et al. (2004), *Simulations of the Small-Scale Turbulent Dynamo*, ApJ 612, 276 — https://arxiv.org/abs/astro-ph/0312046
5. A. Iskakov et al. (2007), *Numerical demonstration of fluctuation dynamo at low magnetic Prandtl numbers*, PRL 98, 208501 — https://arxiv.org/abs/astro-ph/0702291
6. A. Schekochihin et al. (2007), *Fluctuation dynamo and turbulent induction at low magnetic Prandtl numbers*, NJP 9, 300 — https://arxiv.org/abs/0704.2002
7. G. Sahoo, P. Perlekar & R. Pandit (2011), *Systematics of the magnetic-Prandtl-number dependence of homogeneous, isotropic magnetohydrodynamic turbulence*, NJP 13, 013036 — https://arxiv.org/abs/1006.5585
8. A. Brandenburg (2011), *Nonlinear small-scale dynamos at low magnetic Prandtl numbers*, ApJ 741, 92 — https://arxiv.org/abs/1106.5777
9. A. Beresnyak (2012), *Universal nonlinear small-scale dynamo*, PRL 108, 035002 — https://arxiv.org/abs/1109.4644
10. A. Brandenburg (2014), *Magnetic Prandtl number dependence of the kinetic-to-magnetic dissipation ratio*, ApJ 791, 12 — https://arxiv.org/abs/1404.6964
11. S. Xu & A. Lazarian (2016), *Turbulent dynamo in a conducting fluid and partially ionized gas*, ApJ 833, 215 — https://arxiv.org/abs/1608.05161
12. M. McKay, A. Berera & R. Ho (2019), *Fully resolved array of simulations investigating the influence of the magnetic Prandtl number on magnetohydrodynamic turbulence*, PRE 99, 013101 — https://arxiv.org/abs/1806.10202
13. A. Schekochihin (2022), *MHD turbulence: a biased review*, JPP 88, 155880501 — https://arxiv.org/abs/2010.00699
14. A. Galishnikova, M. Kunz & A. Schekochihin (2022), *Tearing instability and current-sheet disruption in the turbulent dynamo*, PRX 12, 041027 — https://arxiv.org/abs/2201.07757
15. J. Warnecke et al. (2023), *Numerical evidence for a small-scale dynamo approaching solar magnetic Prandtl numbers*, Nat. Astron. 7, 662 — https://arxiv.org/abs/2306.03991
16. N. Kriel et al. (2025), *The universal growth of magnetic energy during the nonlinear phase of subsonic and supersonic small-scale dynamos* — https://arxiv.org/abs/2509.09949
17. M. Irshad, K. Subramanian & P. Bhat (2026), *Small-scale dynamo saturation across magnetic Prandtl numbers using the EDQNM closure* — https://arxiv.org/abs/2607.02743
18. Physics Commons `#10573`, `#11938` — https://github.com/OpenRSI-Foundation/physics-commons/issues/10573 , https://github.com/OpenRSI-Foundation/physics-commons/issues/11938
