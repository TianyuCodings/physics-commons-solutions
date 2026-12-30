# Summary of Revisions for PC-000073 (GitHub Issue #11477)

## Revision Round 2 — Response to Reviewer Request 1

### Reviewer Request 1 (Issue #11477, Revision Round 2)
> Thank you for the revision; please withdraw or rework the statement that the cool drag plateau is an active dynamo branch operating within the cooling time (Result 5, Sec. 6.2, and conclusion 1 of Sec. 6.3). It rests on closure at $k_{1/2}$, which is a half-maximum convention: your own closure rule is met at much lower fields by smaller-scale plateau modes, at the $k_{1/2}$ field your $6\times 6$ matrix has modes growing about $1.6$ to $65$ times faster, and thresholds of $0.1$ versus $0.9$ of $\Gamma_{\rm drag}$ change $B_r$ by up to about three orders of magnitude. Please either show what selects this scale, allowing for the e-folds needed ($9.4$ to $37.7\,{\rm s}$ leaves only about $0.3$ to $4$ in a $10$ to $40\,{\rm s}$ cooling time), or state that the plateau's saturated field is undetermined and remove the field values and magnetar conclusions drawn from it.

### How Addressed (Complete Withdrawal + Quantitative Proof of Scale-Degeneracy Obstruction)
1. **Explicit withdrawal of cool drag-plateau dynamo claims, field values, and magnetar conclusions:**
   - Removed the claim that the cool neutrino-drag plateau ($T < T_{\rm crit}$) is an active dynamo branch operating within the PNS cooling time $t_{\rm cool} \sim 10\text{--}40\,{\rm s}$ across `Result 5`, `Sec. 6.2`, `Sec. 6.3` (conclusions 1 & 2), `Verification` (`CHECK 8`), `Comparison with known results`, `README.md`, and the GitHub sync text below.
   - Removed all $k_{1/2}$-based saturated field values ($B_\phi = 3.7\times 10^{14}\text{--}3.2\times 10^{15}\,{\rm G}$, $B_r = 3.1\times 10^{10}\text{--}5.1\times 10^{12}\,{\rm G}$, $B_r/B_\phi = 4.3\times 10^{-5}\text{--}2.0\times 10^{-3}$), the $k_{1/2}$-based $q = 0.1$ timescales ($\tau = 45.3, 377\,{\rm s}$), and all low-field-magnetar conclusions previously drawn from the cool drag plateau.
2. **Quantitative proof that the cool drag plateau's saturated field is undetermined within local linear/quasilinear theory (`Sec. 6.2`, `CHECK 1`, `CHECK 2`, `CHECK 8`):**
   - **Old (Rev. 1):** Evaluated closure at the half-maximum onset $k_{1/2}$ ($\gamma_v^{\rm rad}(k_{1/2}) = \frac{1}{2}\Gamma_{\rm drag}$) and claimed that the cool drag plateau acts as an active low-field-magnetar dynamo at $q = 1$ ($\tau = 1.13\text{--}4.53\,{\rm s}$ outer, $9.4\text{--}37.7\,{\rm s}$ inner) and replaces stalled Peak I at $q = 1, P = 5\text{--}20\,{\rm ms}$.
   - **New (Rev. 2):** Explicitly prove why local linear/quasilinear theory provides no viable scale-selection mechanism on the flat drag plateau, leaving its saturated field and dynamo viability undetermined without 3D nonlinear radiation-MHD simulations:
     - *Dynamical freeze-out of both distinguished linear/algebraic plateau scales:* Both the minimum-closure-field scale $k_{z,\min} = (q\Omega/(2\eta r))^{1/3}$ ($\ell_r = 0.54\text{--}0.91\,{\rm cm}$, $\tau_{\min} = 1468\text{--}4178\,{\rm s}$, $N_e[40\,{\rm s}] \le 0.027$) and the asymptotic coupled fastest-growing interior plateau mode $k_{z,{\rm pk}}^{\rm drag}$ (Eq. 19; $\ell_r = 1.86\text{--}6.16\,{\rm cm}$, $\tau_{\rm pk} = 273.5\text{--}1153.6\,{\rm s}$ at $q = 1$, $N_e[40\,{\rm s}] \le 0.15$, rising to $4184\text{--}6489\,{\rm s}$ at $q = 0.1$) satisfy the closure rule at $6.0\text{--}23.1\times$ and $9.2\text{--}49.2\times$ lower $B_\phi$ than at $k_{1/2}$, yet cannot grow even one e-fold during $t_{\rm cool} \sim 10\text{--}40\,{\rm s}$.
     - *Faster-growing modes at the $k_{1/2}$ formal closure field:* Direct $6\times 6$ spectral scans verify that strictly faster modes ALWAYS exist at the $k_{1/2}$ field—**$1.60\text{--}2.00\times$ faster** even restricted strictly to smaller-scale pure radiative neutrino-drag plateau modes ($k_z > k_{1/2}, \nu_{\rm mic} = 0$, matching the concavity bound $f(u_{\rm drag})/f(u_{\rm drag}/2) < 2$), and **$1.60\text{--}64.89\times$ faster** across the full $6\times 6$ spectrum (reaching $49.62\times$ outer and $64.89\times$ inner at $T = 3\,{\rm MeV}, P = 20\,{\rm ms}$).
     - *Three-order-of-magnitude sensitivity to arbitrary onset conventions:* The grey $10\%\text{--}90\%$ width of $\Phi_v(x)$ is $x_{0.9}/x_{0.1} = 28.14$ (`CHECK 1`), broadened by six-species non-grey $E^{-2}$ weak opacities to the $\rho, T$-independent wavenumber ratio $k_{0.9}/k_{0.1} = 76.37$ at $Y_e = 0.1, \eta_\nu = 0$ ($49.43$ pure NC; `CHECK 2`). Consequently, varying the onset threshold $\gamma_v^{\rm rad}(k_\epsilon) = \epsilon\,\Gamma_{\rm drag}$ from $\epsilon = 0.1$ to $\epsilon = 0.9$ shifts formal closure $B_\phi$ by $5.78\text{--}24.87\times$ and $B_r$ by **$442\text{--}1899\times$** (approaching the small-$u_{\rm drag}$ analytic scaling $(0.9/0.1)^{1/2}(k_{0.9}/k_{0.1})^{3/2} = 2002\times$, i.e., $\sim 3$ orders of magnitude; `CHECK 8`).
     - *E-folding deficit:* In the inner PNS ($q = 1$), $\tau(k_{1/2}) = 9.43\text{--}37.71\,{\rm s}$ leaves only $N_e = 0.27\text{--}4.24$ e-folds in $t_{\rm cool} = 10\text{--}40\,{\rm s}$; forcing $N_e \ge 10$ e-folds in $40\,{\rm s}$ requires $k_z \le k_{z,{\rm cool}} \equiv q\Omega t_{\rm cool}/(10 r)$, which falls below $k_{1/2}$ ($k_{z,{\rm cool}}/k_{1/2} = 0.11\text{--}0.42$) onto the optically-thick $\nu_\nu k^2$ tail where smaller-scale modes grow even faster.
3. **Global spectral-dominance checks added to Hot Peak II (`CHECK 8`, Sec. 6.1) and Cool Peak I (`CHECK 9`, Sec. 6.3):**
   - Verified that **Hot Peak II** ($T = 15\,{\rm MeV}, P = 5\,{\rm ms}, q = 1$) IS the unique global linear maximum of the full $6\times 6$ spectrum (`global_max/W = 1.0001` inner, `1.0011` outer; `k_max/kz_II = 0.9979–0.9998`), explicitly noting the faster outer-mantle growth ($\tau = 0.37\,{\rm s}$) vs. slower inner-PNS growth ($\tau = 3.07\,{\rm s}$).
   - Added a full-spectrum competing-mode check to every row of the **Cool Peak I** closure map (`CHECK 9`, Sec. 6.3 table): proved that in the strongly stratified outer mantle at reduced shear ($N = 4.0\times 10^3\,{\rm s}^{-1}$, $q = 0.06\text{--}0.1$, $P = 6\text{--}20\,{\rm ms}$), **Peak I is strictly the unique global $6\times 6$ maximum** (with rapid $\tau = 0.14\text{--}0.81\,{\rm s}$, $12\text{--}280$ e-folds in $10\text{--}40\,{\rm s}$), whereas at $q = 1$, $N = 1.41\times 10^3\,{\rm s}^{-1}$, or in the inner PNS, competing Peak II (for $P > 64.4\,{\rm ms}$ at $T = 5\,{\rm MeV}$), drag-plateau, or Peak III modes grow $1.12\text{--}2.82\times$ faster.
   - Rewrote `Sec. 6.3` conclusion 1 (no Peak I closure at $q = 1, P = 5\text{--}20\,{\rm ms}$, Peak III excluded, and cool drag-plateau saturation undetermined in local theory) and conclusion 2 (removed the $k_{1/2}$ timescale $\tau \ge 45.3\text{--}377\,{\rm s}$).

---

## Summary of Revision Round 1 Changes (Retained)

- Withdrew the pre-Rev-1 cool-phase Peak I fields ($B_r = 1.17\text{--}2.65\times 10^{14}\,{\rm G}$ at $P = 20\,{\rm ms}, q = 1$), strictly separating linear turnover $B_{\phi,{\rm ad}}$ from full $6\times 6$ Peak I closure roots and deriving the universal saddle-node threshold $\mathcal{D}_{\rm crit}^{\rm pk}(1) = 1.9614$ ($3.09\text{--}3.73$ in the full $6\times 6$ dual-stratification PNS model).
- Removed all pre-Rev-1 "extinction" and "sole dynamo-capable branch" claims, proving analytically and in the $6\times 6$ matrix that below $T_{\rm crit}$ only the Peak II local maximum vanishes (over the entire $p = 1$ polar cone $|\cos\theta| > 1/\sqrt{2}$ for $T \le 0.9439\,T_{\rm crit}$) while the optically-thin drag plateau remains linearly unstable ($87.2\%$ at $7\,{\rm MeV}, 5\,{\rm ms}$; $56.7\%$ at $5\,{\rm MeV}, 20\,{\rm ms}$).
- Verified all 30 arXiv IDs/titles (fixing Zhou et al. 2019 to `arXiv:1909.01922`, correcting SNR energies in `CHECK 10`, fixing Kaspi & Beloborodov 2017 title `"Magnetars"`, removing off-topic `arXiv:2603.07715`).

---

## Required GitHub Issue & Repository Sync

An audit of live GitHub issue #11477 (`OpenRSI-Foundation/physics-commons`) and `TianyuCodings/physics-commons-solutions/PC-000073/README.md` revealed that:
1. Top-level `PC-000073/README.md` in the repository is still the **pre-Revision-1 (v0)** file containing withdrawn "polar extinction", "sole dynamo-capable branch", and $B_{\phi,{\rm ad}}$ cool Peak I field claims. **Action:** Replace top-level `PC-000073/README.md` with `submission/README.md`.
2. In issue #11477, `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, and `### Sources used` were all truncated mid-sentence and/or still contained stale v0/Rev-1 text (including the stale automatic arXiv check notice under `### Sources used`). **Action:** Replace the issue Title and the four sections below with the exact, non-truncating drop-in text provided here, and sync `### Sources used` with `## Sources` in `submission/SOLUTION.md` (removing the obsolete arXiv title-mismatch notice).

### Drop-in Issue Title

```text
[PC-73] Partial result: Non-grey neutrino-drag cutoff of Peak II, drag-plateau scale degeneracy, buoyancy-diffusion ceiling, and Peak I saddle-node closure of the PNS Tayler instability
```

### Drop-in `### Which open part does this address?`

```markdown
PC-000073 asks what processes generate magnetar fields ($B_{\rm dip} \sim 10^{14}\text{--}10^{15}\,{\rm G}$) and diverse topologies—both classical magnetars in normal SNRs ($E_{\rm SN} \sim 10^{50}\text{--}2.1\times 10^{51}\,{\rm erg}$; Kaspi & Beloborodov 2017; Zhou et al. 2019, 2020) and low-field magnetars ($B_{\rm dip} \lesssim 10^{13}\,{\rm G}$, $B_{\rm local} \sim 10^{14}\text{--}10^{15}\,{\rm G}$; Igoshev et al. 2025).

This work addresses a core gap in the proto-neutron-star (PNS) Tayler–Spruit dynamo channel (Barrère et al. 2022–2026; Skoutnev & Beloborodov 2024–2026): how non-grey neutrino transport across arbitrary optical depth $k\lambda_\nu \in (0,\infty)$ governs linear Tayler branches (Peak II, drag plateau, Peak III, Peak I), cooling survival ($T \sim 20 \to 1\,{\rm MeV}$), and magnetostrophic closure existence and scale-selection obstructions.

Still open: (i) 3D nonlinear radiation-MHD simulations with neutrino drag and radiative buoyancy to determine drag-plateau saturation, shear regulation ($q \lesssim 0.1$), and dipole projection ($B_{\rm dip} \lesssim B_r$); and (ii) Galactic birth fractions across dynamo and fossil-field channels.
```

### Drop-in `### Earlier submissions this builds on`

```markdown
None. Querying `OpenRSI-Foundation/physics-commons` via GitHub API (`[PC-73]` in title) returns only issue #11477 (earlier versions of this submission); no other submissions exist for PC-000073.

**Comparison with best published results (through December 2026):**
- **Guilet, Müller & Janka (2015)** established the neutrino viscosity-to-drag transition for the MRI (monotone damping) without deriving the non-grey weak-neutrino drag prefactor. *New:* closed-form Boltzmann transfer $\Phi_v(k\lambda_\nu)$ (prefactor $2/15$ reproducing $\nu_\nu$ to $+4.8\%$; drag prefactor $2$ vs. grey $4/3$; $k_1$; $k_{0.9}/k_{0.1}=76.37$) applied to the Tayler instability, giving Peak II cutoff $T_{\rm crit} = 7.65\text{--}8.65\,{\rm MeV}(P/5\,{\rm ms})^{-1/6}(u_{\rm opt}\cos\theta)^{1/6}$ and the surviving drag plateau.
- **Barrère et al. (2022–2026) & Igoshev et al. (2025)** simulated constant-diffusivity fallback PNS TS dynamos ($Pm\in[1,4], Pr=0.1$) and dropped neutrino viscosity below $\lambda_\nu$ in favor of microscopic viscosity. *New:* (a) no-go bound against Peak III ($q_{\min}^{\rm mic} \in [4.14\times 10^2, 3.64\times 10^6]$); (b) proof that the cool drag plateau's saturated field is undetermined in local theory; (c) proof that cool Peak I cannot close at $q=1, P=5\text{--}20\,{\rm ms}$, requiring $q\lesssim 0.1$ for globally dominant rapid-rotation closure.
- **Skoutnev & Beloborodov (2024–2026)** completed diffusive linear Tayler theory and proved $\delta B/B_\phi\sim 1$ MW saturation. *New:* non-grey radiation-MHD extension, general-$p$ Peak I cubic, $\chi_{T,Y}\gg\eta$ ceiling with $\nu_x$ decoupling ($90.8\%\to 42.8\%$), IW damping check, and universal Peak I saddle-node threshold $\mathcal{D}_{\rm crit}^{\rm pk}(1)=1.9614$ ($3.09\text{--}3.73$ in the full $6\times 6$ PNS model).
```

### Drop-in `### Result`

```markdown
Linearized radiation-MHD theory of $m=1$ Tayler modes in rotating, stratified PNSs across $x=k\lambda_\nu\in(0,\infty)$ ($p\in(-1/2,3/2)$, $\omega_A\ll\Omega$; `verify.py`):

1. **Boltzmann transfer & drag bound.** $\gamma_v^{\rm rad}(k)<\Gamma_{\rm drag}(T)$ via $\Phi_v(x)=1+\frac{3}{2x^2}-\frac{3}{2}(1+x^{-2})\frac{\arctan x}{x}\in(0,1)$ ($x_{1/2}=3.258$; $k_{0.9}/k_{0.1}=76.37$ at $Y_e=0.1,\eta_\nu=0$). For $\lambda_i^{-1}\propto E^2$, exact prefactors are $2/15$ ($\nu_\nu=1.257\times10^{10}$ cm$^2$/s at 10 MeV, $10^{13}$ g/cm$^3$; $+4.8\%$ vs. GMJ15) and $2$ ($+50\%$ vs. grey $4/3$), yielding $\Gamma_{\rm drag}=\Gamma_{10}(T/10\,{\rm MeV})^6$ ($\Gamma_{10}=1.250\times10^4$ CC+NC, $7.602\times10^3$ NC, $6.000\times10^3$ s$^{-1}$ GMJ15). Buoyancy obeys Spiegel $\Phi_{\rm th}(x,\varpi)$, decoupling $\nu_x$ at $k\lambda_{\nu_x}\gtrsim1$.

2. **Peak II cutoff & plateau.** Peak II exists iff $\Gamma_{\rm drag}>2u_{\rm opt}\Omega\cos\theta$: $T_{\rm crit}=T_5(P/5\,{\rm ms})^{-1/6}(u_{\rm opt}\cos\theta)^{1/6}$ ($T_5=7.65$–$8.65$ MeV), vanishing over the $p=1$ cone ($|\cos\theta|>1/\sqrt{2}$) for $T\le0.9439\,T_{\rm crit}$. Below $T_{\rm crit}$, the plateau stays unstable ($87.2\%$ at 7 MeV, 5 ms; $56.7\%$ at 5 MeV, 20 ms); inertial waves stay damped ($\max\operatorname{Re}\sigma_{\rm IW}=-5.24\times10^{-5}$ s$^{-1}$).

3. **Peak III no-go.** Microscopic viscosity ($\ell_{r,{\rm III}}=28$–$916\,\mu$m) fails closure unless $q>q_{\min}^{\rm mic}=2\sqrt{2}r\eta\Omega^{1/2}/\nu_{\rm mic}^{3/2}\in[414,3.64\times10^6]\gg1$.

4. **Peak I cubic, ceiling & bifurcation.** Diffusive Peak I obeys the exact cubic $t^3+4t^2-16t-16(3-2p)=0$; above $B_{\phi,{\rm ad}}=2.19$–$3.34\times10^{15}$ G, growth caps at $\gamma_{\rm ceil}=\frac{1}{4}\sqrt{3-2p}\sqrt{(N_T^2\chi_T+N_Y^2\chi_Y)/\Omega}\,k_\perp$ ($90.8\%\to42.8\%$ over 5–0.5 MeV via $\nu_x$ decoupling). Cooling past $T_{\rm crit},T_{\rm jump}=0.9055\,T_{\rm crit}$ jumps the dominant $6\times6$ scale up $888\times$ ($10^{15}$ G) vs. down $6055\times$ ($3\times10^{15}$ G).

5. **Closure & plateau indeterminacy** ($\gamma_{\rm TI}=q\Omega/(k_zr)$, $B_r/B_\phi=(k_zr)^{-1}$):
   - *Hot Peak II ($T>T_{\rm crit}$):* Global $6\times6$ max (15 MeV, 5 ms, $q=1$): $B_\phi=1.57\times10^{15},B_r=3.39\times10^{12}$ G ($\tau=0.37$ s, outer); $1.43\times10^{15},3.71\times10^{11}$ G ($\tau=3.07$ s, inner).
   - *Cool Drag Plateau ($T<T_{\rm crit}$):* **Saturated field undetermined.** Scales $k_{z,\min},k_{z,{\rm pk}}^{\rm drag}$ freeze out ($\tau=274$–$4178$ s) yet close at $6.0$–$49.2\times$ lower $B_\phi$ than $k_{1/2}$; at $B(k_{1/2})$, $6\times6$ modes grow $1.60$–$64.9\times$ faster ($1.60$–$2.00\times$ pure drag), $\epsilon=0.1$–$0.9$ shifts $B_r$ by $442$–$1899\times$, and inner $k_{1/2}$ leaves $0.27$–$4.24$ e-folds. No plateau fields or magnetar claims drawn.
   - *Cool Peak I ($T<T_{\rm crit}$):* Needs $\mathcal{D}_{\rm buoy}\ge1.9614$ (thick), $3.09$–$3.73$ ($6\times6$); **no closure** at $q=1,P=5$–$20$ ms ($P_{\min}^{\rm I}=24.4$–$97.6$ ms). At $q=0.06$–$0.1$, SNR-allowed $P=6$–$30$ ms roots open—global $6\times6$ max in outer mantle ($N=4\times10^3$ s$^{-1},P=6$–$20$ ms), $B_r=0.38$–$3.55\times10^{14}$ G ($\tau=0.14$–$0.81$ s); fiducial closure ends at $T\le2$ MeV.
```
