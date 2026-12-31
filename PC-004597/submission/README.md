# PC-4597: Folded-Field Mixing-Arrest Bound, Two-Branch FKPP Cutoff-Migration Law, Front-Depletion Identity, and Low-Pm Spheroidal Joule-Cone Closure

> **Revision Notice (Round 2):** This `README.md` is fully synchronized with Revision Round 2 of `SOLUTION.md`, `verify.py`, and `CHANGES.md` for Physics Commons Issue `#11938`, and **explicitly supersedes all earlier `README.md` versions** (including the unrevised Round-0 `README.md` at commit `11956da37a9a6b0f9cfa0b70982e48b7430ee38e`). All retracted Round-0/1 claims (claiming Schekochihin et al. 2004 Sec. 4.3.2's $\gamma=0$ threshold $R_{\rm crit}\approx 0.117$ as newly discovered, the off-by-1 bound `1 + 7.5497/f_mix`, erroneous `Eq. 25` citation, "exact phase diagram", coupled-PDE transition confirmation, Sahoo et al. Table 4 fixed-$\mathrm{Rm}$ fit, tight quantitative DNS agreement, and 3D DNS confirmation of $q$ or the Gaussian angular profile) have been removed or corrected.

## Result

Anisotropic study of nonhelical incompressible small-scale dynamos ($Re,Rm,Pm=\nu/\eta$), beyond isotropic EDQNM (`#10573`; Irshad+2026):

1. **Large-$Pm$ nonlinear growth ($Rm\gg Re\gg 1$):**
   - **Folded-field $f_{\rm mix}$ & $E_M/W_d$ arrest bound (Theorem A1.1, revised):** In the anisotropic Fokker–Planck PDE (Schekochihin+2004, `arXiv:astro-ph/0312046`, Sec. 4.3.1, Eq. 47; PRL 92, 084504, `0308252`, Eq. 8), the $\gamma=0$ threshold for $\sigma_\perp=4\sigma_\parallel$ ($\sigma_\perp\simeq 0.078$, $s\simeq 0.23$, i.e. $R_{\rm crit}=\frac{3}{2}\sigma_{\perp,\rm crit}=6\sigma_{\parallel,\rm crit}\approx 0.117$) **is already in Schekochihin+2004 (Sec. 4.3.2; `0308252`, Eq. 9)**. New here: closed-form $R_{\rm crit}=(13-4\sqrt{10})/3\approx 0.116963$; sub-$k_s$ shear-rate mixing fraction $f_{\rm mix}\in[0,1]$ giving $E_{M,\max}/W_d\le\frac{10+4\sqrt{10}}{3f_{\rm mix}}\approx 7.5497/f_{\rm mix}$ (and $\sqrt{1+57.68/r_{\rm 2D}}-1$ for PRL's $r_{\rm 2D}$, equal at $r_{\rm 2D}=4/5$); and $f_{\rm mix}\lesssim 7.55\,Re^{-1/2}$ ($r_{\rm 2D}\lesssim 57.7\,Re^{-1}$), PDE-verified.
   - **Two-branch FKPP cutoff-migration law (Theorem A1.2, new):** For $k_c\propto t^{-\beta}$ during $E_M\propto t$ ($f_{\rm mix}=0$), $\frac{1}{2\alpha}=\frac{\sigma^2-3\sigma+6}{10[1+\beta(\sigma+1)]}$ ($p_k$-independent): swept-tail $\frac{3}{8+20\beta}$ (Xu & Lazarian 2016: $3/38$) vs marginal $\frac{1}{2\alpha_+(\beta)}$ (Schekochihin+2002: $0.15959$; $0.11427$ [$n=1$], $0.10810$ [$n=2$], $0.07269$ [$\beta=3/2$]; 10 PDE runs match $0.13\text{--}0.42\%$).
   - **Rankine–Hugoniot front identity (Theorem A2.1, new):** $C_E=\frac{\Delta\Pi/\varepsilon}{1-(1-r_K)/(\lambda_{\rm IR}r_M)}$, $-dE_K/(\varepsilon dt)=\frac{1-r_K}{\lambda_{\rm IR}r_M}C_E$ (Beresnyak iff $r_K=1$; reconciles `#10573`: $0.0453+0.0246=0.0699$).
   - **Scaling regimes:** $Pm_{\rm res}\sim Re^{1/2}$ (Schekochihin+2002) & $n=1$ boundary $Re\gg Pm^{6/5}$ (**Schekochihin 2022, Sec. 13.3.3, Eq. 216**, `arXiv:2010.00699`), extended via Galishnikova+2022 to $Pm_{\rm tear}\sim Re^{(4n+1)/(4n+2)}$ ($Re^{9/10}$, $n=2$) & $E_{M,\rm cross}/E_K\sim(Pm/Pm_{\rm tear})^{(2n+1)/(4n+1)}$; 1D PDE: $81\text{--}86\%$ tearing, smooth $\zeta$ (no transition).

2. **Low-$Pm$ saturation ($Re\gg Rm\gg 1$):**
   - **Spheroidal Joule-cone closure (untested):** $-\partial_\mu[(1-\mu^2)\partial_\mu\psi]+\Lambda\mu^2\psi=\lambda_0\psi$ ($\lambda_0=\Lambda\langle\mu^2\rangle=2N/c_\mu$, err $9.36\times 10^{-8}$) caps $g_J\to\sigma=c_\mu$, predicting $\Pi_K\propto(k/k_\eta)^{-\sigma}$, $E\propto k^{-(5+2\sigma)/3}$, $M\propto k^{-(3+\sigma)}$, $\epsilon_K/\epsilon_M\propto Pm^q$ ($q=\frac{3\sigma}{4+\sigma}\in[0.333,0.500]$; $0.366$ at $0.555$), and a $Pm<Pm_J(Rm)$ plateau restoring $k^{-11/3}$.
   - **Benchmarks ($\sim 2\times$ gaps) & 3D test:** Avoids $4\text{--}9\times$ collapse ($c_\mu\in[0.555,0.80]$), **but DNS gaps reach $\sim 2\times$** (Sahoo+11 T3 `R2D` $0.1074$ vs $0.182\text{--}0.207$, `R1D` $0.0525$ vs $0.096\text{--}0.123$, B14 `Y7` $0.120$ vs $0.227\text{--}0.244$; Sahoo fit dropped: T1 $\eta_{\rm R1D}=10\eta_{\rm R2D,R3D}$). $E_M/E_K\simeq\chi_\infty[1-(Rm_0/Rm)^{1/2}]$ fits 11 DNS runs ($\chi_\infty=0.548\pm 0.039$, $Rm_0=118.5\pm 11.5$, RMS $0.0399$). $32^3\text{--}48^3$ Hermitian-fixed 3D DNS shows **only weaker braking than isotropic drag** ($6.84\times$ tangled, $12.78\times$ uniform; $q=0.575, 0.400$ vs $0.992$), **not** $q$ or Gaussian shape ($>2\times$ off at $|\mu|=0.25$, heavy tail $|\mu|\ge 0.35$).

## Claim

partial result

## Which open part

Addresses both open parts of PC-4597 (Rincon 2019, Sec. 3.5.3) beyond isotropic EDQNM (`#10573`; Irshad, Subramanian & Bhat 2026):
1. **Large-$\mathrm{Pm}$ nonlinear growth ($\mathrm{Rm}\gg\mathrm{Re}\gg 1$):** Quantitative $f_{\rm mix}$ arrest bound on folded-field mixing suppression (extending Schekochihin et al. 2004 Sec. 4.3.2's $\gamma=0$ threshold), two-branch FKPP cutoff-migration law across resistive/tearing/reconnection sinks, Rankine–Hugoniot front kinetic-depletion identity, and general-$n$ scaling estimates extending Schekochihin (2022, Eq. 216).
2. **Low-$\mathrm{Pm}$ saturation ($\mathrm{Re}\gg\mathrm{Rm}\gg 1$):** Spheroidal $(k,\mu)$ Joule-cone closure yielding untested asymptotic predictions for sub-resistive spectra, $q=3c_\mu/(4+c_\mu)$, and ultra-low-$\mathrm{Pm}$ plateau; 4-band spectrum and $E_M/E_K(\mathrm{Rm})$ scaling; and moderate-$\mathrm{Re}$ 3D quasistatic-MHD DNS showing weaker-than-isotropic braking in uniform and tangled fields.

**What remains open:** (i) Asymptotic 3D MHD DNS at $\mathrm{Rm}\gg\mathrm{Re}\gg 10^4$ ($\mathrm{Pm}\gg\mathrm{Re}^{9/10}$) and $\mathrm{Pm}\lesssim 10^{-4}$ ($\mathrm{Re}\gg\mathrm{Rm}\gg 10^3$); (ii) high-$\mathrm{Re}$ 3D MHD tests of the closure predictions ($q$, sub-resistive slopes, plateau; our 3D quasistatic DNS already shows non-Gaussian tails from nonlocal angular transfer); (iii) $\mathcal{O}(1)$ prefactors of the $(\mathrm{Re},\mathrm{Pm})$ scaling boundaries.

## Key Verified Summary (`verify.py`)

- **Section A1 (Theorem A1.1):** Exact correspondence with Schekochihin et al. (2004, `arXiv:astro-ph/0312046`, Sec. 4.3.2, Eqs. 47–56) verified to $<10^{-15}$: $\sigma_{\perp,\rm crit} = 4\sigma_{\parallel,\rm crit} = \frac{2(13-4\sqrt{10})}{9} = 0.07797541$ ($\simeq 0.078$), $s_{\rm crit} = 0.225148$ ($\simeq 0.23$), $R_{\rm crit} = 0.11696312$ ($\simeq 0.117$), $|\gamma(R_{\rm crit})| = 2.22\times 10^{-16}$. New arrest bound $E_{M,\max}/W_d \le 7.5497/f_{\rm mix}$ verified by Chang–Cooper PDEs at $\mathrm{Re}=10^4, \mathrm{Pm}=10^8$ ($E_{M,\max}/W_d = 7.13, 13.93, 30.47, 64.16, 87.85$ at $f_{\rm mix}=1.0, 0.5, 0.2, 0.05, 0.0$) and deep-asymptotic tightness at $\mathrm{Re}=10^6, \mathrm{Pm}=10^{16}$ ($7.4372$ vs $7.5497$, $1.49\%$ finite-$\mathrm{Pm}$ gap; $14.8675$ vs $15.0994$, $1.54\%$). PRL 92, 084504 $r_{\rm 2D}$ arrest bound $\sqrt{1 + 57.6779/r_{\rm 2D}} - 1$ verified to coincide identically with $7.549704$ at $r_{\rm 2D}=4/5$.
- **Section A2 (Theorem A1.2):** All 10 cases ($5$ cutoff mechanisms $\times$ $2$ FKPP branches) match time-dependent Fokker–Planck PDEs to $0.13\text{--}0.42\%$, verifying $p_k$-invariance to $<3\times 10^{-4}$.
- **Section A3 & A4 (Theorem A2.1 & Coupled 1D PDE):** Rankine–Hugoniot conservation holds to $<10^{-14}$, reconciling `#10573` ($0.0453+0.0246=0.0699$) and Beresnyak ($0.0493+0.0013=0.0506$). Coupled resistive+Porcelli-tearing ($n=2$) 1D PDE verifies tearing sink dominance ($81\text{--}86\%$) with smooth $\zeta$ (not a PDE-confirmed phase transition).
- **Section B1 & B2 (Spheroidal Solver & Low-$\mathrm{Pm}$ Benchmarks):** Legendre–Galerkin identity error $9.36\times 10^{-8}$ over $\Lambda\in[10^{-6},10^8]$. Complete 9-row DNS benchmark across $c_\mu\in\{0.555,0.65,0.80\}$ reports all `ANISO/DNS` ratios explicitly (up to $\sim 2\times$ on Sahoo `R2D`/`R1D` and Brandenburg 2014 `Y7`). 11-run $E_M/E_K$ fit gives $\chi_\infty=0.5477\pm 0.0392$, $\mathrm{Rm}_0=118.5\pm 11.5$ (RMS $0.0399$).
- **Section B3 (3D Quasistatic-MHD DNS):** Hermitian-fixed $32^3\text{--}48^3$ steady-state runs (Parseval error $<10^{-12}$) show weaker-than-isotropic braking ($6.84\times$ tangled, $12.78\times$ uniform over isotropic drag at $\nu=0.012$; $q_{\rm tangled}=0.575$, $q_{\rm uniform}=0.400$ vs $q_{\rm iso}=0.992$), while explicitly reporting non-confirmation of $q=3c_\mu/(4+c_\mu)$ and the $>2\times$/heavy-tail deviation from the Gaussian angular profile.

## Files in This Submission

- `SOLUTION.md` — Full derivation, attribution, complete tables, verified bibliography, comparison table, and verbatim `verify.py` stdout.
- `verify.py` — Deterministic offline verification script (Python 3 stdlib + `numpy` + `scipy` only).
- `CHANGES.md` — Detailed Round-2 revision log quoting Reviewer Request 1 verbatim, documenting all fixes, and supplying complete non-truncated replacement fields for GitHub Issue `#11938`.
- `README.md` — This synchronized summary (superseding earlier README versions).

## Reproduce

Run offline from any directory (no network, stdlib + `numpy` + `scipy` only):

```bash
(cd /tmp && python3 -W error -u /workspace/submission/PC-004597/verify.py)
```

Passes with exit code `0`, zero warnings, and bit-for-bit deterministic output in `36.92 s` on 10 CPU workers (parallelizing the 10 independent 3D DNS runs in Section B3 via `spawn`-safe `ProcessPoolExecutor`; identical to serial execution).
