## Result

We construct and numerically solve a unified two-sector quasiclassical transport model for the in-plane thermal conductivity $\kappa(T,H,\theta)/T$ of $\mathrm{CeCoIn_5}$ along both heat-current orientations $\mathbf{J}\parallel[100]$ and $\mathbf{J}\parallel[110]$ with in-plane magnetic field $\mathbf{H}\parallel ab$, strictly outside the spin-density-wave $Q$ phase ($H \le 9\text{ T}$ for $T < 0.30\text{ K}$, and full superconducting-through-normal temperature sweeps for $T \ge 0.30\text{ K}$, together with the high-field normal state $H = 13\text{--}17\text{ T}$). The calculation treats all five required microscopic mechanisms together within one intrinsic parameter set:

1. **Doppler shift of $d_{x^2-y^2}$ nodal quasiparticles** by vortex supercurrents, treated microscopically via spin-resolved Eilenberger–Brandt–Pesch–Tewordt (BPT) Green's functions on a corrugated cylindrical Fermi surface ($r = s = 0.5$);
2. **Vortex Andreev scattering and self-consistent impurity $t$-matrix scattering** (Keldysh transport lifetime $\tau_H$ in BPT with mixed Born + trace unitary elastic scattering $\Gamma_B = 6.75\times 10^{-4}$, $\Gamma_u = 5.5\times 10^{-5}$, where the anomalous Keldysh vertex $D^a = 0$ identically);
3. **Pauli paramagnetic limiting**, including both the Zeeman shift $\pm\mu_{ab} H$ ($Z_{ab} = 0.415$, $B_0 = 28.5\text{ T}$, corresponding to $g_{ab} = 0.627$) and the self-consistent order parameter $\Delta(T,H,\phi_0)$ obtained by minimizing the condensation free energy, reproducing $H_{c2}^{[100]}(0.10\text{ K}) = 11.74\text{ T}$, $H_{c2}^{[110]}(0.10\text{ K}) = 11.84\text{ T}$, the strong first-order transition jump $\Delta(H_{c2}^-)/\Delta(0) = 0.556$ at $0.10\text{ K}$, and the high-temperature slope $H_{c2}^{[100]}(2.00\text{ K}) = 4.58\text{ T}$;
4. **Quantum-critical (QCP) inelastic spin-fluctuation scattering** growing toward $H^* = 12.0\text{ T}$, constrained by the normal-state ($13\text{--}17\text{ T}$) and sub-$H_{c2}$ Fermi-liquid thermal resistivity of Paglione *et al.* (PRL 2016), with heavy-band spin fluctuations gapped below $T_c$ by the softening antiferromagnetic spin resonance $\Omega_s(T,H) = c_{\text{res}}\Delta_{\max}(T,H)\max(0, 1 - H/H_{\text{soft}})$ ($c_{\text{res}} = 1.148$) and ungapping via the vortex-induced zero-energy density of states $N_0(T,H)$ ($p_{\text{sf}} = 2.527$);
5. **Uncondensed (unpaired) light 3D Fermi-surface carriers** (conductivity weight $\eta = 0.1268$ of $\kappa_{0N}/T = L_0/w_{0N}$ with $w_{0N} = 0.21\ \mu\Omega\,\text{cm}$), experiencing weaker QCP inelastic scattering and saturating Kohler transverse orbital magnetoresistance (MR) with $D_{4h}$-allowed fourfold cyclotron-mobility anisotropy $\mu_u(\phi_0) = \mu_u[1 + \delta_4\cos(4\phi_0)]$ ($\mu_u = 0.2190\text{ T}^{-1}$, $\delta_4 = 0.746$, $s_{\text{MR}} = 1.307$).

### Quantitative agreement across 505 verified non-$Q$-phase data points

Using a single intrinsic $\mathrm{CeCoIn_5}$ parameter set plus one **fitted inter-sample normalization factor** $G_{\text{Kim}} = 0.725$ aligning the LANL $[110]$ crystal (Kim *et al.*, PRX 2016 & PRL 2017) with the Sherbrooke $[100]$ crystal (Paglione *et al.*, PRL 2016), the model reproduces all four verified experimental datasets simultaneously with combined RMS $J_{\text{all}} = 8.82\%$ across all six groups and $J_{\text{sc}} = 8.41\%$ across the five superconducting-state groups:

| Experimental dataset | Orientation / non-$Q$-phase regime | Points | RMS rel. error | Key non-$Q$-phase anomaly reproduced |
|---|---|---:|---:|---|
| Paglione *et al.* (PRL 2016) Non-$Q$ | $\mathbf{J}\parallel\mathbf{H}\parallel[100]$, $H=0\text{--}8\text{ T}$ (all $T$); $10, 11.5\text{ T}$ ($T \ge 0.30\text{ K}$) | 294 | **9.9%** | $H=0$ peak ($15.3\%$ RMS), vortex collapse at $1\text{--}2\text{ T}$ ($4.7\text{--}7.6\%$), $4\text{--}9\text{ T}$ shallow rise ($9.9\%$ span at $0.10\text{ K}$; obs. $4\text{--}8\text{ T}$: $12.3\%$), metallic cooling rise $1.30\times$ at $8\text{ T}$ (obs. $1.35\times$) and $1.21\times$ at $11.5\text{ T}, T \ge 0.30\text{ K}$ (obs. $1.28\times$); strictly $\Delta>0$ subset (264 pts): $10.07\%$ |
| Paglione *et al.* (PRL 2016) Normal | $\mathbf{J}\parallel\mathbf{H}\parallel[100]$, $H=13, 15, 17\text{ T}$ | 76 | **10.6%** | Normal-state QCP $T$-dependence and $H$-scaling above $H^*$ |
| Lee *et al.* (PRL 2024 Fig. S1) | $\mathbf{J}\parallel[100]$, $T=90\text{ mK}$, $H=1,3,4,5,7\text{ T}$, $\theta=0^\circ,45^\circ,90^\circ$ | 15 | **9.5%** | Rising $\theta=0^\circ$, flat $\theta=45^\circ$, falling $\theta=90^\circ$, $\kappa(0^\circ)/\kappa(90^\circ)=1.50$ at $7\text{ T}$ (obs. $2.05$) |
| Kim *et al.* (PRX 2016 Fig. 2b) | $\mathbf{J}\parallel[110]$, $\mathbf{H}\parallel[100]$ ($\theta=45^\circ$), $105\text{--}251\text{ mK}$ ($H \le 9\text{ T}$) & $330\text{ mK}$ ($H \le 10.6\text{ T}$) | 86 | **6.2%** | Flat $4\text{--}9\text{ T}$ plateau at $105\text{ mK}$ (**$5.1\%$** total span; obs. $2.8\%$), downward tilt at $149\text{--}330\text{ mK}$ |
| Kim *et al.* (PRX 2016 Fig. 2a) | $\mathbf{J}\parallel[110]$, $H=11.0\text{ T}\parallel[100]$, $T=0.320\text{--}0.797\text{ K}$ ($T \ge 0.30\text{ K}$) | 23 | **9.9%** | Metallic cooling rise $1.28\times$ ($0.56 \to 0.32\text{ K}$; obs. $1.15\times$) |
| Kim *et al.* (PRL 2017 Fig. 4) | $\mathbf{J}\parallel[110]$, $T=110\text{ mK}$, $H=1,3,5,7\text{ T}$ at measured angles ($\theta=0^\circ,45^\circ,80\text{--}86.5^\circ$) | 11 | **5.5%** | Resolves single-band BPT failure: $\kappa(0^\circ) > \kappa(80\text{--}83^\circ) > \kappa(45^\circ)$ at $5$ and $7\text{ T}$ |

**Separated out-of-scope $Q$-phase / $H > 9\text{ T}$ ($T < 0.30\text{ K}$) diagnostics (30 points, never fitted):**
The model does not include the spin-density-wave $Q$ phase ($H_Q \approx 9.9\text{ T}$ at $0.10\text{ K}$, terminating near $T \approx 0.30\text{ K}$). Evaluating the non-$Q$-phase model purely as an out-of-scope diagnostic on the 30 excluded points yields:
- Paglione *et al.* (2016) $10\text{ T}$ ($T < 0.30\text{ K}$, 13 pts near/above $H_Q$ onset): RMS $9.51\%$ (mean signed error $-9.48\%$);
- Paglione *et al.* (2016) $11.5\text{ T}$ ($T < 0.30\text{ K}$, 14 pts inside the $Q$ phase): RMS $4.97\%$ (mean signed error $-4.75\%$);
- Lee *et al.* (2025, arXiv:2507.16173 Fig. 2a) $11\text{ T}, 90\text{ mK}$ (3 pts inside the $Q$ phase): RMS **$30.83\%$**, with $\theta=0^\circ$: $1.926$ vs. $2.237$ ($-13.9\%$), $\theta=45^\circ$: $1.878$ vs. $1.868$ ($+0.5\%$), and $\theta=90^\circ$: $1.326$ vs. $0.875$ (**$+51.6\%$** overestimate, directly reflecting the unmodeled $Q$-phase suppression of transverse heat transport when $\mathbf{Q}\perp\mathbf{H}$).

### Heat-transport decomposition: nodal quasiparticles vs. unpaired electrons (strictly non-$Q$-phase)

On the intrinsic clean-crystal scale ($w_{0N} = 0.21\ \mu\Omega\,\text{cm}$, $\kappa/T$ in $\mathrm{W\,K^{-2}\,m^{-1}}$), heat transport splits quantitatively between condensed $d_{x^2-y^2}$ nodal quasiparticles ($f_{\text{node}} = \kappa_{\text{node}}/\kappa_{\text{tot}}$) and unpaired light-band electrons ($f_{\text{unp}} = \kappa_{\text{unp}}/\kappa_{\text{tot}}$) strictly within the non-$Q$-phase domain ($H \le 9\text{ T}$ at $T = 0.10\text{ K}$; up to $H = 11\text{ T}$ for $T \ge 0.30\text{ K}$):

| Configuration | $T$ (K) | $H=0\text{ T}$ ($f_{\text{node}}/f_{\text{unp}}$) | $H=1\text{ T}$ | $H=4\text{ T}$ | $H=6\text{ T}$ | $H=8\text{ T}$ | $H=9\text{ T}$ | $H=11\text{ T}$ |
|---|---:|---|---|---|---|---|---|---|
| $\mathbf{J}\parallel[100],\,\theta=0^\circ$ ($\mathbf{H}\parallel[100]$) | 0.10 | $2.648$ (**44.4% / 55.6%**) | $1.567$ (**6.1% / 93.9%**) | $1.674$ (**12.3% / 87.7%**) | $1.745$ (**16.0% / 84.0%**) | $1.814$ (**19.6% / 80.4%**) | $1.848$ (**21.4% / 78.6%**) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[100],\,\theta=45^\circ$ ($\mathbf{H}\parallel[110]$) | 0.10 | $2.648$ (44.4% / 55.6%) | $1.601$ (8.3% / 91.7%) | $1.699$ (15.6% / 84.4%) | $1.757$ (20.6% / 79.4%) | $1.801$ (25.4% / 74.6%) | $1.819$ (27.7% / 72.3%) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[100],\,\theta=90^\circ$ ($\mathbf{H}\parallel[010]$) | 0.10 | $2.648$ (44.4% / 55.6%) | $1.408$ (6.9% / 93.1%) | $1.140$ (18.2% / 81.8%) | $1.162$ (24.3% / 75.7%) | $1.214$ (29.6% / 70.4%) | $1.246$ (32.1% / 67.9%) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[110],\,\theta=0^\circ$ ($\mathbf{H}\parallel[110]$) | 0.10 | $2.648$ (44.4% / 55.6%) | $1.638$ (10.2% / 89.8%) | $1.783$ (17.6% / 82.4%) | $1.927$ (23.9% / 76.1%) | $2.066$ (29.4% / 70.6%) | $2.126$ (31.7% / 68.3%) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[110],\,\theta=45^\circ$ ($\mathbf{H}\parallel[100]$) | 0.10 | $2.648$ (44.4% / 55.6%) | $1.476$ (**6.5% / 93.5%**) | $1.212$ (**17.0% / 83.0%**) | $1.202$ (**23.4% / 76.6%**) | $1.238$ (**28.8% / 71.2%**) | $1.265$ (**31.5% / 68.5%**) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[110],\,\theta=90^\circ$ ($\mathbf{H}\parallel[\bar{1}10]$) | 0.10 | $2.648$ (44.4% / 55.6%) | $1.576$ (7.0% / 93.0%) | $1.632$ (14.0% / 86.0%) | $1.636$ (18.3% / 81.7%) | $1.630$ (22.5% / 77.5%) | $1.630$ (24.7% / 75.3%) | — *(in $Q$ phase)* |
| $\mathbf{J}\parallel[100],\,\theta=0^\circ$ | 0.33 | $4.714$ (69.4% / 30.6%) | $1.879$ (23.4% / 76.6%) | $1.648$ (14.1% / 85.9%) | $1.616$ (14.3% / 85.7%) | $1.560$ (14.7% / 85.3%) | $1.514$ (15.0% / 85.0%) | $1.370$ (15.9% / 84.1%) |
| $\mathbf{J}\parallel[110],\,\theta=45^\circ$ | 0.33 | $4.714$ (69.4% / 30.6%) | $1.785$ (24.2% / 75.8%) | $1.208$ (19.1% / 80.9%) | $1.108$ (20.6% / 79.4%) | $1.039$ (21.7% / 78.3%) | $1.000$ (22.1% / 77.9%) | $0.894$ (22.8% / 77.2%) |
| $\mathbf{J}\parallel[100],\,\theta=0^\circ$ | 0.50 | $5.190$ (**72.9% / 27.1%**) | $2.161$ (35.4% / 64.6%) | $1.603$ (15.9% / 84.1%) | $1.503$ (14.1% / 85.9%) | $1.386$ (13.4% / 86.6%) | $1.311$ (13.1% / 86.9%) | $1.137$ (13.6% / 86.4%) |
| $\mathbf{J}\parallel[110],\,\theta=45^\circ$ | 0.50 | $5.190$ (72.9% / 27.1%) | $2.063$ (36.2% / 63.8%) | $1.188$ (20.6% / 79.4%) | $1.033$ (19.6% / 80.4%) | $0.920$ (19.1% / 80.9%) | $0.861$ (18.8% / 81.2%) | $0.746$ (19.7% / 80.3%) |

**Physical origin of the two main non-$Q$-phase anomalies:**
- **$4\text{--}9\text{ T}$ plateau at $T \approx 0.10\text{ K}$:** At $\theta = 45^\circ$ ($\mathbf{J}\parallel[110], \mathbf{H}\parallel[100]$), the plateau ($5.1\%$ total span at $105\text{ mK}$) is a **dynamic handoff** between two opposing channels of comparable magnitude: the Doppler + Pauli-enhanced $d$-wave nodal channel rises from $0.206$ ($17.0\%$) at $4\text{ T}$ to $0.398\ \mathrm{W\,K^{-2}\,m^{-1}}$ ($31.5\%$) at $9\text{ T}$ (moderated by ungapping QCP inelastic scattering), while the uncondensed light-band channel is suppressed by transverse orbital MR and growing $B_u(H)T^2$ from $1.005$ ($83.0\%$) to $0.867\ \mathrm{W\,K^{-2}\,m^{-1}}$ ($68.5\%$). At $\theta = 0^\circ$ ($\mathbf{J}\parallel\mathbf{H}\parallel[100]$), where transverse orbital MR vanishes, $\kappa/T$ rises mildly across $4\text{--}9\text{ T}$ ($1.674 \to 1.848$, $9.9\%$ span) as the nodal channel increases from $12.3\%$ to $21.4\%$ while unpaired electrons stay nearly flat ($1.469 \to 1.453$, $87.7\% \to 78.6\%$).
- **Metallic rise on cooling near $H_{c2}$ (strictly outside the $Q$ phase):** At $H = 8\text{ T}$ ($\mathbf{J}\parallel\mathbf{H}\parallel[100]$, cooling $0.50 \to 0.11\text{ K}$, ratio $1.30\times$ vs. obs. $1.35\times$) and at $H = 11.0\text{--}11.5\text{ T}$ strictly for $T \ge 0.30\text{ K}$ ($0.56 \to 0.32\text{ K}$ at $11.0\text{ T}, \theta=45^\circ$: $1.28\times$ vs. obs. $1.15\times$; $0.481 \to 0.316\text{ K}$ at $11.5\text{ T}, \theta=0^\circ$: $1.21\times$ vs. obs. $1.28\times$), cooling freezes out the $T^2/T^{2-\alpha}$ QCP inelastic scattering on both sectors. Unpaired electrons carry the dominant share ($84\text{--}87\%$ at $\theta=0^\circ$ and $77\text{--}81\%$ at $\theta=45^\circ$ for $T = 0.33\text{--}0.50\text{ K}, H = 8\text{--}11\text{ T}$), while nodal quasiparticles contribute $13\text{--}16\%$ ($\theta=0^\circ$) and $19\text{--}23\%$ ($\theta=45^\circ$) and also rise on cooling as inelastic scattering freezes out (extending down to $0.10\text{ K}$ at $H = 8\text{ T}, \theta=0^\circ$ raises the nodal share to $19.6\%$ and lowers the unpaired share to $80.4\%$).

## Claim

partial result

This work provides a unified microscopic quasiclassical (Pauli-limited BPT) plus two-sector QCP-inelastic and orbital-MR calculation that reproduces $\kappa(T,H,\theta)/T$ for both $\mathbf{J}\parallel[100]$ and $\mathbf{J}\parallel[110]$ across 505 verified non-$Q$-phase experimental points ($J_{\text{all}} = 8.82\%$, $J_{\text{sc}} = 8.41\%$) with one intrinsic parameter set, delivers the nodal-vs-unpaired decomposition strictly within the non-$Q$-phase scope ($H \le 9\text{ T}$ at $0.10\text{ K}$), and quantifies via both fixed-parameter and fully refitted ablations which mechanisms are forced directly by the non-$Q$-phase $\kappa/T$ data versus by independent $H_{c2}^{ab}(T)$ phase-diagram constraints. We classify it as a `partial result` because:
1. The QCP inelastic scattering rates and light-sheet orbital MR use experimentally constrained semi-phenomenological forms rather than an ab initio multi-band Eliashberg + DFT Boltzmann calculation.
2. The weak-coupling $d_{x^2-y^2}$ BCS gap ratio $\Delta_{\max}(0)/T_c = 2.141$ underestimates the $H=0$ peak height around $T = 0.5\text{ K}$ ($5.19$ vs. $7.39\ \mathrm{W\,K^{-2}\,m^{-1}}$, giving $15.33\%$ RMS on the $0\text{ T}$ curve versus $4.4\text{--}10.7\%$ on finite-field curves) because strong-coupling gap enhancement in $\mathrm{CeCoIn_5}$ is not included.
3. Fine-structure Landau-level / crystallographic DOS resonances ($\pm 12^\circ, \pm 33^\circ$, addressed in Lee *et al.* 2024/2025) lie outside the smooth $D_{4h}$ harmonic mobility model, causing the smooth model to underpredict the $7\text{ T}$ peak-to-trough ratio $\kappa(0^\circ)/\kappa(90^\circ)$ ($1.50$ vs. $2.05$).
4. Aligning the LANL $[110]$ crystal (Kim *et al.* 2016/2017) with the Sherbrooke $[100]$ crystal (Paglione *et al.* 2016) uses a single **fitted inter-sample normalization factor** $G_{\text{Kim}} = 0.725$, which matches the empirical finite-field longitudinal Kim/Paglione ratio ($0.691\text{--}0.712$ at $1\text{--}6\text{ T}$) but exceeds the zero-field ratio ($0.548\text{--}0.591$ between $0.105$ and $0.330\text{ K}$), indicating sample-dependent residual disorder in addition to geometric-factor differences.
5. As our fully refitted ablations demonstrate, four ingredients (uncondensed carriers, QCP inelastic scattering, vortex Andreev scattering, and transverse orbital MR) are each strongly required by the non-$Q$-phase $\kappa/T$ data alone even after full refitting, whereas Pauli limiting is **not** uniquely forced by the restricted $H \le 9\text{ T}$ superconducting $\kappa/T$ RMS alone (a refitted purely orbital model with unphysically small $B_0 = 8.70\text{ T}$ reaches $J_{\text{all}} = 9.31\%, J_{\text{sc}} = 8.67\%$); rather, Pauli limiting is required to reconcile transport with the physical orbital scale $B_0 \approx 28.5\text{ T}$ (without which `PagN` degrades to $43.5\%$), the measured $H_{c2}^{ab}(T)$ slope near $T_c$, the first-order transition jump, and the near-isotropic in-plane $H_{c2}$.

## Which open part

The problem statement (posed in Kim *et al.*, PRX **6**, 041059, 2016, Sec. II.B) leaves open a unified quantitative calculation of $\kappa(T,H)/T$ for heat flow along $[100]$ and $[110]$ outside the $Q$ phase that combines all five mechanisms together — Doppler shift of nodal quasiparticles, vortex and impurity scattering, Pauli paramagnetic limiting, QCP inelastic scattering growing toward $H_{c2}$, and uncondensed Fermi-surface carriers — to reproduce the $4\text{--}9\text{ T}$ low-temperature plateau and the metallic rise on cooling near $H_{c2}$ with one parameter set, and to determine the quantitative share of heat carried by nodal quasiparticles versus unpaired electrons. Existing published works address subsets of these ingredients: Vorontsov & Vekhter (PRB 2010) treat Pauli-limited BPT for a single condensed $d$-wave band without inelastic scattering or uncondensed carriers; Paglione *et al.* (PRL 2016) fit high-field $\mathbf{J}\parallel\mathbf{H}\parallel[100]$ data phenomenologically to a Fermi-liquid form without a microscopic $d$-wave vortex calculation or $[110]$/angular modeling; Kim *et al.* (PRL 2017) show that single-band BPT fails to reproduce the $[110]$ angular field evolution; and Lee *et al.* (PRL 2024; 2025) model the angular DOS resonances of uncondensed sheets without computing the full $(T,H)$ thermal conductivity curves. This work addresses that unified synthesis outside the $Q$ phase.

## Derivation

### 1. Two-sector parallel heat-transport architecture

Consistent with La-doping thermal conductivity and specific heat (Tanatar *et al.*, PRL 2005), field-dependent thermal resistivity (Paglione *et al.*, PRL 2016), and angular thermal-conductivity resonances (Lee *et al.*, PRL 2024; 2025), the Fermi surface of $\mathrm{CeCoIn_5}$ separates into two weakly coupled conducting sectors in parallel:
$$\frac{\kappa_{\text{tot}}(T,H,\phi_J,\theta)}{T} = \frac{\kappa_{\text{node}}(T,H,\phi_J,\theta)}{T} + \frac{\kappa_{\text{unp}}(T,H,\phi_J,\theta)}{T},$$
where $\phi_J \in \{0, \pi/4\}$ is the heat-current angle from $[100]$ ($[100]$ or $[110]$), $\theta$ is the angle between $\mathbf{H}$ and $\mathbf{J}$, and $\phi_0 = \phi_J + \theta$ is the crystallographic field angle from $[100]$. From the clean normal-state elastic thermal resistivity $w_{0N} = \rho_0 = 0.21\ \mu\Omega\,\text{cm}$ (Paglione *et al.*, 2016; Wiedemann–Franz law at $T \to 0$, Paglione *et al.*, 2006) and the Lorenz number $L_0 = 2.443\times 10^{-8}\ \mathrm{W\,\Omega\,K^{-2}}$, the total elastic normal-state conductivity is $\kappa_{0N}/T = L_0/w_{0N} = 11.63\ \mathrm{W\,K^{-2}\,m^{-1}}$. Partitioning with uncondensed weight $\eta$ gives $\kappa_{0N,\text{sc}}/T = (1-\eta)\kappa_{0N}/T$ for the condensed heavy $\alpha,\beta$ sheets and $\kappa_{0u}/T = \eta\,\kappa_{0N}/T = L_0/w_{0u}$ ($w_{0u} = w_{0N}/\eta$) for the light 3D uncondensed sheets (whose tiny induced gap, if any, is suppressed well below $1\text{ T}$). Phonon thermal conductivity is negligible in the temperature window studied ($>90\%$ electronic below $T_c$, Movshovich *et al.*, PRL 2001).

### 2. Condensed heavy $d_{x^2-y^2}$ sector: spin-resolved Pauli-limited BPT

We adopt the corrugated cylindrical Fermi surface of Vorontsov & Vekhter (PRB **75**, 224501/224502, 2007; PRB **81**, 094527, 2010), parameterized by $(\phi, \alpha_z) \in [0,\pi)\times[0,\pi]$ (using $\pi$-periodicity in $\phi$ and evenness in $\alpha_z$), with in-plane squared velocity $v_r^2(\alpha_z) = 1 + r^2\cos\alpha_z$, $d_{x^2-y^2}$ gap basis $\mathcal{Y}(\phi) = \sqrt{2}\cos(2\phi)$ (consistent with Izawa *et al.*, PRL 2001), and velocity component perpendicular to an in-plane field at angle $\phi_0$:
$$|\tilde{v}_f^\perp(\phi,\alpha_z;\phi_0)| = \sqrt{s\,v_r^2(\alpha_z)\sin^2(\phi-\phi_0) + s\sin^2\alpha_z}, \qquad r = s = 0.5.$$
All energies are scaled by $2\pi k_B T_c$ ($T_c = 2.30\text{ K}$), reduced temperature $t = T/T_c$, reduced field $b = H/B_0$ ($B_0 = \Phi_0/(2\pi\xi_0^2) = 28.5\text{ T}$), reduced gap $d = \Delta/(2\pi k_B T_c)$, and Zeeman parameter $Z_{ab} = \mu_{ab} B_0 / (2\pi k_B T_c) = 0.415$ (yielding $\mu_{ab} = 0.313\,\mu_B$, $g_{ab} = 0.627$, comparable to $g_{ab} = 0.64$ and $H_{c2}^{\text{orb}} = 40.3\text{ T}$ cited in Kim *et al.* PRL 2017 Ref. [2] and $Z_{ab} \approx 0.4\text{--}0.5, B_0 \approx 30\text{ T}$ in Vorontsov & Vekhter 2010).

#### Self-consistent Pauli-limited and purely orbital gap equations
In the BPT spatial average over the vortex lattice, the spin-resolved Matsubara gap equation is $\ln t + \ln(T_c/T_{c0}) = F(d; t, b, Z_{ab}, \phi_0)$, with
$$F(d; t, b, Z) = t \sum_{n=0}^{\infty} \left\{ \operatorname{Re}\left\langle \frac{\mathcal{Y}^2(\phi)}{\sqrt{1 + P_n(\hat{\mathbf{p}})}} \, \sqrt{\pi}\, f(\hat{\mathbf{p}})\, W\!\left(z_n(\hat{\mathbf{p}})\right) \right\rangle_{\!\mathrm{FS}} - \frac{1}{\omega_n} \right\},$$
where $\omega_n = t(n + 1/2)$, $f(\hat{\mathbf{p}}) = 2 / (\sqrt{b}\,|\tilde{v}_f^\perp|)$, $z_n = (i\tilde{\omega}_n - Z_{ab} b) f(\hat{\mathbf{p}})$, $W(z) = e^{-z^2}\operatorname{erfc}(-iz)$ is the Faddeeva function, $W'(z) = 2i/\sqrt{\pi} - 2z W(z)$, and
$$P_n(\hat{\mathbf{p}}) = -i\sqrt{\pi}\,f^2(\hat{\mathbf{p}})\, W'(z_n)\, d^2\mathcal{Y}^2(\phi).$$
Self-consistent impurity renormalization $\tilde{\omega}_n = \omega_n + \Gamma_B g_t + \Gamma_u / g_t$ (with Matsubara average $g_t = \langle (1 + P_n)^{-1/2} \rangle_{\mathrm{FS}}$, reducing to $\langle \tilde{\omega}_n / \sqrt{\tilde{\omega}_n^2 + d^2\mathcal{Y}^2} \rangle_{\mathrm{FS}}$ at $b = 0$) uses the same $(\Gamma_B, \Gamma_u)$ in both the gap table and the real-frequency transport kernel (eliminating the impurity mismatch of the prior submission). For $Z_{ab} > 0$, Pauli limiting drives a first-order superconducting-to-normal transition below $T^* \approx 1.0\text{ K}$, so the equilibrium order parameter $d(T,H,\phi_0)$ is found by integrating the condensation free-energy derivative $\partial\Omega/\partial d \propto d\,[\ln t + \ln(T_c/T_{c0}) - F(d)]$ over $d \in [0, 0.25]$ and selecting the global minimum (jumping discontinuously to $d = 0$ once $\Omega(d_{\min}) \ge 0$). For the purely orbital ablations ($Z_{ab} = 0$), the transition is continuous (second-order) and $H_{c2}^{\text{orb}}(T,\phi_0)$ and $d(T,H,\phi_0)$ are solved directly by root-finding from the same Matsubara gap equation.

#### Real-frequency Keldysh/BPT thermal conductivity tensor and scattering rates
For dimensionless real energy $\varepsilon = \varepsilon_{\text{phys}}/(2\pi k_B T_c) = (t/\pi) x$ (where $x = \varepsilon_{\text{phys}}/(2 k_B T)$), spin-averaging $\frac{1}{2}\sum_{\sigma=\pm 1}\int_{-\infty}^\infty dx\,F_\sigma(x) = \int_{-\infty}^\infty dx\,F_{+1}(x)$ holds by particle-hole symmetry $x \to -x$. Elastic impurity scattering combines Born weak-potential defects ($\Gamma_B$) and trace unitary scatterers ($\Gamma_u$, total $\Gamma_N = \Gamma_B + \Gamma_u$):
$$\Sigma_{\text{imp}}^R(\varepsilon) = \Gamma_B \left\langle \frac{g^R}{\pi} \right\rangle_{\!\mathrm{FS}} - \frac{\Gamma_u}{\langle g^R/\pi \rangle_{\mathrm{FS}}}, \qquad \frac{g^R(\hat{\mathbf{p}},\varepsilon)}{\pi} = \frac{-i}{\sqrt{1 + P^R(\hat{\mathbf{p}},\varepsilon)}},$$
where $P^R$ uses $z = (\varepsilon - \Sigma_{\text{imp}}^R + i\Gamma_{\text{in}}^{\text{sc}} - Z_{ab} b) f(\hat{\mathbf{p}})$. Because the anomalous Keldysh vertex $D^a = 0$ identically in both the Born and unitary limits (Vorontsov & Vekhter PRB **75**, 224502, 2007), the mixed Matthiessen sum $\Sigma_B + \Sigma_u$ preserves $D^a = 0$. The BPT transport scattering rate is
$$\frac{1}{2\tau_H(\hat{\mathbf{p}},\varepsilon)} = -\operatorname{Im}\Sigma_{\text{imp}}^R(\varepsilon) + \Gamma_{\text{in}}^{\text{sc}}(T,H) + \sqrt{\pi}\,f(\hat{\mathbf{p}})\,\frac{\operatorname{Im}[(g^R/\pi)\,W(z)]}{\operatorname{Im}(g^R/\pi)}\,d^2\mathcal{Y}^2(\phi),$$
recovering the zero-field BCS limit smoothly as $b \to 0^+$. Evaluating the normalized Kubo tensor
$$\frac{\kappa_{ij}^{\text{node}}}{\kappa_{0N,\text{sc}}} = \frac{6}{\pi^2}\int_{-\infty}^{\infty} \frac{x^2\,dx}{\cosh^2 x} \left\langle \frac{v_i v_j}{\langle v_x^2\rangle} \left(-\operatorname{Im}\frac{g^R}{\pi}\right) \frac{\Gamma_N}{(2\tau_H)^{-1}} \right\rangle_{\!\mathrm{FS}},$$
we apply the open-circuit transverse boundary condition $\kappa_L = \kappa_{LL} - \kappa_{LT}^2/\kappa_{TT}$ along $\phi_J = 0$ ($[100]$) and $\phi_J = \pi/4$ ($[110]$).

#### Gap-suppressed QCP inelastic scattering on the heavy sheets
In the normal state ($d = 0$), $\kappa_{\text{node}}/\kappa_{0N,\text{sc}} = [1 + \Gamma_{\text{in},N}^{\text{sc}}/\Gamma_N]^{-1}$, so the normal-state heavy-band inelastic ratio $r_{\text{in},N}^{\text{sc}}(T,H) \equiv \Gamma_{\text{in},N}^{\text{sc}}/\Gamma_N$ is fixed by the Paglione *et al.* (2016) normal-state curves ($13, 15, 17\text{ T}$ and $T > T_c(H)$):
$$r_{\text{in},N}^{\text{sc}}(T,H) = \frac{B_{\text{heavy}}(H)\,T^2}{\left[1 + (T / T_{\text{FL},h}(H))^2\right]^{\alpha_N / 2}}, \qquad B_{\text{heavy}}(H) = \frac{c_N}{(|H^* - H| + h_N)^{\beta_N}}, \quad T_{\text{FL},h}(H) = a_{tN}(|H^* - H| + h_N)^{\nu_N}.$$
In the superconducting state ($d > 0$), antiferromagnetic spin fluctuations are suppressed by the opening of the spin-resonance gap $\Omega_s(T,H) = c_{\text{res}}\Delta_{\max}(T,H)\max(0, 1 - H/H_{\text{soft}})$ ($\Delta_{\max} = 2\pi k_B T_c \sqrt{2}\,d$, $H_{\text{soft}} = 11.8\text{ T}$), while the vortex-induced zero-energy DOS $N_0(T,H) = \langle -\operatorname{Im} g^R(0)/\pi \rangle_{\mathrm{FS}}$ opens an ungapped particle-hole decay channel:
$$\Gamma_{\text{in}}^{\text{sc}}(T,H) = \Gamma_{\text{in},N}^{\text{sc}}(T,H)\,\mathcal{S}_{\text{sf}}(T,H), \qquad \mathcal{S}_{\text{sf}}(T,H) = N_0^{p_{\text{sf}}} + \left(1 - N_0^{p_{\text{sf}}}\right)\exp\!\left(-\frac{\Omega_s(T,H)}{T}\right).$$
This satisfies both limiting behaviors continuously: $\mathcal{S}_{\text{sf}} \to 1$ as $d \to 0$ ($N_0 \to 1, \Omega_s \to 0$), and $\mathcal{S}_{\text{sf}} \to 0$ exponentially at $H = 0, T \ll T_c$.

### 3. Uncondensed light 3D sector: QCP thermal resistivity and tetragonal Kohler MR

For the uncondensed light carriers ($w_{0u} = w_{0N}/\eta$), the zero-MR thermal resistivity is $w_u^{(0)}(T,H) = w_{0u} + w_{\text{in},u}(T,H)$ with
$$w_{\text{in},u}(T,H) = \frac{B_u(H)\,T^2}{\left[1 + (T / T_{\text{FL},u}(H))^2\right]^{\alpha_u / 2}}, \qquad B_u(H) = \frac{c_u}{(|H^* - H| + h_{0u})^{\beta_u}}, \quad T_{\text{FL},u}(H) = a_{tu}(|H^* - H| + h_{0tu})^{\nu_u},$$
directly parameterized from Paglione *et al.* (2016) Fig. 4. Because the light 3D band ($m^* \sim 4.3\text{--}12\,m_e$, Tanatar *et al.* 2005) reaches $\omega_c\tau_u \sim O(1)$ at $H \sim 3\text{--}5\text{ T}$, transverse fields ($\theta \neq 0$) induce saturating Kohler orbital magnetoresistance obeying tetragonal $D_{4h}$ symmetry:
$$\frac{\kappa_{\text{unp}}(T,H,\phi_0,\theta)}{T} = \frac{L_0}{w_u^{(0)}(T,H)\left[1 + \dfrac{\xi_\perp^2}{1 + s_{\text{MR}}\xi_\perp^2}\right]}, \qquad \xi_\perp = \mu_u\left[1 + \delta_4\cos(4\phi_0)\right]\,H\sin\theta\,\frac{w_{0u}}{w_u^{(0)}(T,H)}.$$
The positive $D_{4h}$ anisotropy $\delta_4 = 0.746$ (stronger effective orbital mobility for $\mathbf{H}\parallel[100]$ than $\mathbf{H}\parallel[110]$, reflecting the crystallographic cyclotron-orbit contrast of the uncondensed Fermi sheet highlighted by Lee *et al.* 2024/2025) simultaneously explains why $\kappa(45^\circ)$ sits high and flat for $\mathbf{J}\parallel[100]$ (where $\theta=45^\circ$ has $\mathbf{H}\parallel[110]$) and why $\kappa(0^\circ) > \kappa(80\text{--}83^\circ) > \kappa(45^\circ)$ for $\mathbf{J}\parallel[110]$ (where $\theta=45^\circ$ has $\mathbf{H}\parallel[100]$).

### 4. Separation of fixed independent inputs, calibrated intrinsic parameters, and fitted $G_{\text{Kim}}$

| Group | Parameter | Value | Provenance |
|---|---|---|---|
| **Fixed from independent expts / BPT** | $T_c$, $H^*$, $w_{0N}$ | $2.30\text{ K}$, $12.0\text{ T}$, $0.21\ \mu\Omega\,\text{cm}$ | Movshovich 2001; Paglione 2006, 2016 |
| **Fixed from independent expts / BPT** | $B_0$, $Z_{ab}$, $r$, $s$, $H_{\text{soft}}$ | $28.5\text{ T}$, $0.415$, $0.5$, $0.5$, $11.8\text{ T}$ | Vorontsov–Vekhter 2010; $H_{c2}^{ab}(T)$ |
| **Fixed from Paglione Fig. 4 ($B_u, T_{\text{FL},u}$)** | $c_u, h_{0u}, \beta_u, a_{tu}, h_{0tu}, \nu_u$ | $123.16, 2.836, 2.204, 0.013, 3.489, 2.00$ | Direct fit to Paglione Fig. 4a–b |
| **Fixed from Paglione Normal State** | $c_N, h_N, \beta_N, a_{tN}, \nu_N, \alpha_N, \alpha_u$ | $349.98, 4.154, 0.674, 1.00, 2.00, 0.536, 0.847$ | Direct fit to Paglione Fig. 1 normal state |
| **Calibrated jointly across 505 non-$Q$ pts (8 intrinsic)** | $\eta$, $\Gamma_B$, $\Gamma_u$, $c_{\text{res}}$, $p_{\text{sf}}$, $\mu_u$, $\delta_4$, $s_{\text{MR}}$ | $0.1268$, $6.75\times 10^{-4}$, $5.5\times 10^{-5}$, $1.148$, $2.527$, $0.2190\text{ T}^{-1}$, $0.746$, $1.307$ | Nested global optimization minimizing $J_{\text{all}}$ on 505 verified non-$Q$ pts |
| **Fitted inter-sample normalization (LANL $[110]$ crystal)** | $G_{\text{Kim}}$ | $0.725$ | Fitted factor; matches finite-field longitudinal Kim/Paglione ratio ($0.691\text{--}0.712$ at $1\text{--}6\text{ T}$), NOT zero-field ratio ($0.548\text{--}0.591$) |

**Why $G_{\text{Kim}} = 0.725$ is a fitted inter-sample factor rather than a zero-field ratio:**
Direct comparison of the verified datasets yields three distinct empirical Kim/Paglione ratios: (i) **$0.548\text{--}0.591$** (mean $0.574$) at $H = 0$ ($105\text{--}330\text{ mK}$), (ii) **$0.691\text{--}0.712$** at finite longitudinal fields ($1\text{--}6\text{ T}$, $\theta = 0^\circ$, $110\text{ mK}$), and (iii) **$0.543\text{--}0.561$** in the normal state ($11\text{ T}, \theta=45^\circ$ vs. $11.5\text{ T}, \theta=0^\circ$, $0.62\text{--}0.80\text{ K}$, which already includes $\theta = 45^\circ$ transverse orbital MR suppressing the light sheet; removing orbital MR in `Refit: No orbital MR` drops the optimal $G_{\text{Kim}}$ to $0.582$). Forcing $G_{\text{Kim}} = 0.574$ (the zero-field mean) degrades `KimH` from $6.2\%$ to $19.7\%$ and `KimA` from $5.5\%$ to $20.8\%$. Thus $G_{\text{Kim}} = 0.725$ is honestly reported as a fitted inter-sample scale factor that aligns the finite-field LANL and Sherbrooke crystals, while the smaller zero-field ratio reflects both weak-coupling BCS underprediction of Paglione's $0\text{ T}$ peak and likely crystal-to-crystal differences in residual elastic disorder.

### 5. Mechanistic ablation analysis: fixed-parameter vs. fully refitted

To test which mechanisms are genuinely required by the data rather than merely sensitive to fixed-parameter perturbations, we evaluate both **fixed-parameter ablations** (turning off one mechanism at the `FULL` parameters) and **fully refitted ablations** (re-optimizing all remaining free parameters, including `G_Kim`, from scratch on the 505 non-$Q$-phase points; for `Refit: No uncondensed`, the four normal-state heavy-band parameters $c_N, h_N, \beta_N, \alpha_N$ are also freed; for `Refit: No Pauli`, we test three variants: fixed physical $B_0 = 28.5\text{ T}$ optimizing $J_{\text{all}}$, fixed $B_0 = 28.5\text{ T}$ optimizing $J_{\text{sc}}$ alone, and free orbital $B_0$ optimizing $J_{\text{all}}$):

| Model variant | $J_{\text{all}}$ | $J_{\text{sc}}$ | PagSC | PagN | Lee | KimH | Kim11T | KimA | `fl110` ($4\text{--}9\text{ T}$) | `fl100` ($4\text{--}9\text{ T}$) | `met8` | `met11.5` | `met110` | $\frac{\kappa(0^\circ)}{\kappa(90^\circ)}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **FULL (all 5 active)** | **8.82%** | **8.41%** | **9.9%** | **10.6%** | **9.5%** | **6.2%** | **9.9%** | **5.5%** | **5.1%** | **9.9%** | **1.30** | **1.21** | **1.28** | **1.50** |
| Fixed: No uncondensed ($\eta=0$) | 75.56% | 79.30% | 81.2% | 53.0% | 83.2% | 72.9% | 78.5% | 80.3% | 62.3% | 63.6% | 1.88 | 1.34 | 1.54 | 0.99 |
| Fixed: No QCP inelastic ($\Gamma_{\text{in}}=0$) | 360.90% | 310.00% | 653.3% | 548.6% | 9.6% | 27.6% | 229.9% | 6.5% | 10.5% | 13.9% | 0.84 | 0.79 | 0.76 | 1.49 |
| Fixed: No Pauli ($Z_{ab}=0, B_0=28.5\text{ T}$) | 21.96% | 11.19% | 10.9% | 47.6% | 11.6% | 7.7% | 15.0% | 9.3% | 5.3% | 3.8% | 1.26 | 1.20 | 1.27 | 1.55 |
| Fixed: No vortex scattering | 148.33% | 162.42% | 93.6% | 10.6% | 216.3% | 184.6% | 14.4% | 205.1% | 29.4% | 24.8% | 3.24 | 1.33 | 1.50 | 1.12 |
| Fixed: No orbital MR ($\mu_u=0$) | 31.25% | 33.90% | 9.9% | 10.6% | 32.7% | 44.4% | 46.2% | 21.9% | 9.6% | 9.9% | 1.30 | 1.21 | 1.29 | 1.00 |
| **Refit: No uncondensed** ($\eta=0$) | **29.13%** | **29.53%** | 40.2% | 27.0% | 31.6% | 18.9% | 27.3% | 25.3% | **31.5%** | **31.1%** | 1.72 | 1.49 | 1.73 | **0.97** |
| **Refit: No QCP inelastic** ($\Gamma_{\text{in}}=0$) | **338.43%** | **277.93%** | 616.2% | 548.6% | 45.7% | 35.1% | 42.9% | 37.0% | **31.8%** | 1.8% | **0.84** | **0.77** | **0.74** | 1.69 |
| **Refit: No Pauli ($B_0=28.5\text{ T}$, $J_{\text{all}}$)** | **19.99%** | 10.05% | 11.7% | **43.5%** | 12.2% | 5.5% | 11.8% | 7.1% | 1.3% | 2.0% | 1.28 | 1.22 | 1.31 | 1.57 |
| **Refit: No Pauli ($B_0=28.5\text{ T}$, $J_{\text{sc}}$)** | **20.45%** | 9.11% | 10.6% | **45.8%** | 10.4% | 6.2% | 10.6% | 6.5% | 1.2% | 2.6% | 1.26 | 1.21 | 1.29 | 1.52 |
| **Refit: No Pauli (free $B_0 = 8.70\text{ T}$)** | 9.31% | 8.67% | 11.7% | 12.0% | 9.5% | 6.2% | 7.7% | 7.0% | 6.6% | 10.5% | 1.35 | 1.18 | 1.25 | 1.62 |
| **Refit: No vortex scattering** | **16.79%** | **17.86%** | **24.4%** | 9.9% | 15.4% | **18.2%** | **18.5%** | 9.7% | **29.9%** | **44.8%** | 1.61 | 1.35 | 1.45 | 1.68 |
| **Refit: No orbital MR** ($\mu_u=0$) | **16.57%** | **17.59%** | 13.6% | 10.0% | **25.8%** | 10.0% | 12.6% | **21.0%** | 7.1% | 7.2% | 1.21 | 1.18 | 1.26 | **1.00** |

The refitted ablations establish a clear, honest hierarchy:
- **Required directly by the non-$Q$-phase $\kappa/T$ data even after full refitting (4 mechanisms):** Removing uncondensed carriers destroys every dataset ($J_{\text{sc}} = 29.53\%$), both plateaus ($31.5\%, 31.1\%$), and angular anisotropy ($0.97$); removing QCP inelastic scattering blows up the temperature dependence ($J_{\text{sc}} = 277.93\%$) and inverts every metallic cooling rise into an insulating drop (`met8 = 0.84`, `met11.5 = 0.77`, `met110 = 0.74`); removing vortex Andreev scattering more than doubles $J_{\text{sc}}$ to $17.86\%$ (`PagSC = 24.4%`, `KimH = 18.2%`) and destroys both plateaus ($29.9\%, 44.8\%$); removing transverse orbital MR more than doubles $J_{\text{sc}}$ to $17.59\%$ (`Lee = 25.8%`, `KimA = 21.0%`) and eliminates the $7\text{ T}$ angular anisotropy (`1.00`).
- **Role of Pauli limiting ($Z_{ab} = 0$):** At the physical orbital scale $B_0 = 28.5\text{ T}$ ($H_{c2}^{\text{orb},[100]} = 42.48\text{ T}$), removing Pauli limiting leaves the system superconducting across $13\text{--}17\text{ T}$, producing a severe normal-state failure (`PagN = 43.5%` on $J_{\text{all}}$ refit; `45.8%` on $J_{\text{sc}}$ refit), while the superconducting-state RMS increases only modestly ($J_{\text{sc}} = 10.05\%$ or $9.11\%$ vs. $8.41\%$). If $B_0$ is additionally allowed to float freely in the purely orbital model, an unphysically small $B_0 = 8.70\text{ T}$ achieves $J_{\text{all}} = 9.31\%$ ($J_{\text{sc}} = 8.67\%$) — only $+0.49\%$ above the full model — because the uncondensed light sheet carries $68\text{--}88\%$ of $\kappa/T$ for $4 \le H \le 9\text{ T}$ at $0.10\text{ K}$ (and $90\text{--}94\%$ at $1\text{ T}$). However, `Orb(8.70 T)` violates three independent phase-diagram and thermodynamic observations: (i) $H_{c2}^{[100]}(2.00\text{ K}) = 2.21\text{ T}$ and $H_{c2}^{[100]}(1.50\text{ K}) = 5.88\text{ T}$, off by $>2\times$ near $T_c$ relative to the measured initial slope and Pauli values ($4.58\text{ T}$ and $8.80\text{ T}$); (ii) a continuous second-order transition ($\Delta(0.99\,H_{c2})/\Delta(0) = 0.065$) instead of the observed first-order jump ($0.556$); and (iii) a $+16.2\%$ in-plane $H_{c2}$ anisotropy ($12.96\text{ T}$ vs. $11.15\text{ T}$ at $0.10\text{ K}$) versus the measured $\sim 1\text{--}2\%$ anisotropy ($11.74\text{ T}$ vs. $11.84\text{ T}$).

## Verification

The self-contained script `verify.py` (Python 3 using only standard library, `numpy`, and `scipy`; single-threaded BLAS; `<= 16` worker processes; zero network calls) runs from scratch in **14.76 s** and exits with code `0`. It executes five verification stages:

1. **Check 1 (Microscopic BCS / BPT benchmarks):** Reproduces the clean $d_{x^2-y^2}$ gap ($d_0 = 0.24093$, $\Delta_{\max}(0)/T_c = 2.1408$), purely orbital $H_{c2}(t=0.05)/B_0$ along $c$, $[100]$, and $[110]$ ($0.5685, 1.4916, 1.2825$), the zero-field unitary universal thermal conductivity limit (numeric/analytic ratio $1.0100$), and $b \to 0^+$ continuity ($0.012\%$ relative difference).
2. **Check 2 (Self-consistent Pauli vs. orbital GapTables):** Builds 4 self-consistent GapTables from scratch (`FULL` clean Pauli, `FULL_ORB` clean orbital, plus dirty-limit Pauli tables for `Refit: No uncondensed` and `Refit: No vortex`), verifying the first-order Pauli jump ($\Delta(0.99\,H_{c2})/\Delta(0) = 0.556$ at $0.10\text{ K}$), the second-order orbital transition, and the $H_{c2}(T)$ slope and in-plane anisotropy failures of `Orb(8.70 T)`.
3. **Check 3 (Data hygiene, 505-point non-$Q$-phase fit, $G_{\text{Kim}}$ ratio audit, and 30-point $Q$-phase diagnostics):** Programmatically asserts zero legend markers, strict $H \le 9\text{ T}$ ($T < 0.30\text{ K}$) scope boundaries, verified point counts ($294 + 76 + 15 + 86 + 23 + 11 = 505$ in-scope; $27 + 3 = 30$ out-of-scope), Paglione per-field RMS breakdown, empirical Kim/Paglione ratios vs. fitted $G_{\text{Kim}} = 0.725$, Kim 2017 $[110]$ angular ordering at $5$ and $7\text{ T}$, and separate out-of-scope $Q$-phase diagnostics.
4. **Check 4 (Fixed-parameter and fully refitted ablations):** Evaluates `FULL`, 5 fixed-parameter ablations, and 7 fully refitted ablations (including fixed-$B_0$ and free-$B_0$ purely orbital refits) across all 6 datasets and all strictly non-$Q$-phase anomaly metrics.
5. **Check 5 (Strictly non-$Q$-phase decomposition table):** Computes $\kappa_{\text{tot}}$, $\kappa_{\text{node}}$, $\kappa_{\text{unp}}$, $f_{\text{node}}$, and $f_{\text{unp}}$ across all 6 field/current configurations at $T = 0.10\text{ K}$ ($H \le 9\text{ T}$ only) and $T = 0.33, 0.50\text{ K}$ ($H \le 11\text{ T}$), asserting $\kappa_{\text{tot}} = \kappa_{\text{node}} + \kappa_{\text{unp}}$ to $< 10^{-12}$ and positivity.

### Verbatim output of `python3 verify.py`

```text
==============================================================================================
CHECK 1: MICROSCOPIC BCS / BPT THEORETICAL BENCHMARKS
==============================================================================================
  Clean d-wave gap: d0 = 0.24093, Delta_max/Tc = 2.1408 (VV2010: 0.241, 2.14)
  Orbital Hc2(t=0.05, Z=0)/B0: c=0.5685 (0.57), [100]=1.4916 (1.53), [110]=1.2825 (1.29)
  Unitary universal limit: numeric=0.01321, analytic=0.01308, ratio=1.0100 (finite-G: 1.010)
  Continuity b->0+ (t=0.05): b=0 -> 0.015921, b=1e-5 -> 0.015922 (rel diff=0.012%)

==============================================================================================
CHECK 2: SELF-CONSISTENT PAULI-LIMITED vs PURELY ORBITAL GAP TABLES (BUILT FROM SCRATCH)
==============================================================================================
  Built 4 self-consistent GapTables in 7.85 s (16 workers)
  T(K)  | Pauli (B0=28.5, Z=0.415) [100]/[110]  d(Hc2-)/d0 | Orb(28.5) [100]/[110] | Orb(8.70) [100]/[110]
  0.10  |   11.74 T / 11.84 T            0.556      |   42.48 T / 36.55 T   |   12.96 T / 11.15 T
  0.33  |   11.63 T / 11.76 T            0.503      |   40.89 T / 35.54 T   |   12.47 T / 10.84 T
  0.60  |   11.43 T / 11.57 T            0.358      |   37.39 T / 33.13 T   |   11.41 T / 10.11 T
  1.00  |   10.78 T / 10.83 T            0.205      |   30.21 T / 27.62 T   |    9.22 T /  8.43 T
  1.50  |    8.80 T /  8.77 T            0.163      |   19.29 T / 18.29 T   |    5.88 T /  5.58 T
  2.00  |    4.58 T /  4.55 T            0.191      |    7.25 T /  7.09 T   |    2.21 T /  2.16 T
  Orbital transition check (0.10 K): d(0.99 Hc2)/d0 = 0.065 (second-order), [100]/[110] anisotropy = +16.2%

==============================================================================================
CHECK 3: NON-Q-PHASE FIT (505 PTS), PER-CURVE AUDIT, G_Kim RATIOS, & Q-PHASE DIAGNOSTICS
==============================================================================================
  Verified in-scope non-Q-phase points: 505 (PagSC=294, PagN=76, Lee=15, KimH=86, Kim11T=23, KimA=11)
  Separated out-of-scope Q-phase / H>9T (T<0.30K) diagnostics (NEVER FITTED): 30 (PagQ=27, LeeQ_11T=3)

  FULL unified model: J_all = 8.82%, J_sc = 8.41% | PagSC=9.9%, PagN=10.6%, Lee=9.5%, KimH=6.2%, Kim11T=9.9%, KimA=5.5%
  Non-Q-phase anomalies: flat110(4-9T)=5.1% (obs 2.8%), flat100(4-9T)=9.9% (obs 4-8T: 12.3%), met100_8T=1.30 (obs 1.35), met100_11.5T=1.21 (obs 1.28), met110=1.28 (obs 1.15), k0/k90(7T)=1.50 (obs 2.05)

  Paglione 2016 non-Q per-field RMS breakdown:
    0T    (53 pts, 49 SC): RMS = 15.33%
    1T    (59 pts, 57 SC): RMS =  7.62%
    2T    (51 pts, 48 SC): RMS =  4.66%
    4T    (37 pts, 34 SC): RMS =  8.32%
    6T    (42 pts, 39 SC): RMS = 10.72%
    8T    (30 pts, 26 SC): RMS =  9.64%
    10T   (16 pts,  8 SC): RMS =  9.10%
    11.5T ( 6 pts,  3 SC): RMS =  4.44%
    Strictly-SC subset (264 pts with Delta>0): RMS = 10.07%

  Calibrated FULL parameters (8 intrinsic SC + 1 fitted inter-sample G_Kim):
    eta=0.1268, g_B=0.000675, g_u=0.000055, c_res=1.148, p_sf=2.527, mu_u=0.2190 T^-1, delta4=0.746, s_MR=1.307, G_Kim=0.725

  Empirical Kim/Paglione ratios vs fitted G_Kim = 0.725:
    Zero-field (H=0, 105-330 mK):            0.548 to 0.591 (mean 0.574)
    Finite-field longitudinal (1 T, 110 mK): 0.691 (4 T interp: 0.710, 6 T interp: 0.712)
    Normal state (11 T 45deg / 11.5 T 0deg): 0.543 to 0.561 (includes transverse MR)
    Forcing G_Kim = 0.574 (zero-field mean) degrades KimH 6.2%->19.7%, KimA 5.5%->20.8%
  Kim 2017 [110] ordering (110 mK): 5T: 1.346(0) > 1.105(80.2) > 0.868(45) [obs 1.355>1.127>0.916]; 7T: 1.442(0) > 1.125(83.1) > 0.880(45) [obs 1.428>1.011>0.906]

  Out-of-scope Q-phase / H > 9 T (T < 0.30 K) diagnostics (30 pts, NOT FITTED):
    PagQ_excl 10T   (T<0.30K, 13 pts): RMS =  9.51%, mean err = -9.48%
    PagQ_excl 11.5T (T<0.30K, 14 pts): RMS =  4.97%, mean err = -4.75%
    LeeQ_11T (90 mK, th= 0.0 deg): obs=2.237, pred=1.926 (-13.9%)
    LeeQ_11T (90 mK, th=45.0 deg): obs=1.868, pred=1.878 ( +0.5%)
    LeeQ_11T (90 mK, th=90.0 deg): obs=0.875, pred=1.326 (+51.6%)
    LeeQ_11T (3 pts, inside Q phase): RMS = 30.83%

==============================================================================================
CHECK 4: FIXED-PARAMETER (5) AND FULLY REFITTED (7) MECHANISTIC ABLATION TABLE
==============================================================================================
  Variant                      |  J_all   J_sc  | PagSC  PagN   Lee  KimH Kim11T  KimA | fl110 fl100  m8  m11.5 m110 k0/90
  ------------------------------------------------------------------------------------------------------------------------
  FULL (all 5 active)          |  8.82%  8.41% |   9.9  10.6   9.5   6.2    9.9   5.5 |   5.1   9.9 1.30  1.21 1.28 1.50
  Fixed: No uncondensed        | 75.56% 79.30% |  81.2  53.0  83.2  72.9   78.5  80.3 |  62.3  63.6 1.88  1.34 1.54 0.99
  Fixed: No QCP inelastic      | 360.90% 310.00% | 653.3 548.6   9.6  27.6  229.9   6.5 |  10.5  13.9 0.84  0.79 0.76 1.49
  Fixed: No Pauli (B0=28.5)    | 21.96% 11.19% |  10.9  47.6  11.6   7.7   15.0   9.3 |   5.3   3.8 1.26  1.20 1.27 1.55
  Fixed: No vortex scattering  | 148.33% 162.42% |  93.6  10.6 216.3 184.6   14.4 205.1 |  29.4  24.8 3.24  1.33 1.50 1.12
  Fixed: No orbital MR         | 31.25% 33.90% |   9.9  10.6  32.7  44.4   46.2  21.9 |   9.6   9.9 1.30  1.21 1.29 1.00
  ------------------------------------------------------------------------------------------------------------------------
  Refit: No uncondensed        | 29.13% 29.53% |  40.2  27.0  31.6  18.9   27.3  25.3 |  31.5  31.1 1.72  1.49 1.73 0.97 | eta=0.000 G=0.620 B0=28.50
  Refit: No QCP inelastic      | 338.43% 277.93% | 616.2 548.6  45.7  35.1   42.9  37.0 |  31.8   1.8 0.84  0.77 0.74 1.69 | eta=0.077 G=0.788 B0=28.50
  Refit: No Pauli (B0=28.5)    | 19.99% 10.05% |  11.7  43.5  12.2   5.5   11.8   7.1 |   1.3   2.0 1.28  1.22 1.31 1.57 | eta=0.152 G=0.727 B0=28.50
  Refit: No Pauli (28.5, SC)   | 20.45%  9.11% |  10.6  45.8  10.4   6.2   10.6   6.5 |   1.2   2.6 1.26  1.21 1.29 1.52 | eta=0.139 G=0.751 B0=28.50
  Refit: No Pauli (free B0)    |  9.31%  8.67% |  11.7  12.0   9.5   6.2    7.7   7.0 |   6.6  10.5 1.35  1.18 1.25 1.62 | eta=0.135 G=0.740 B0=8.70
  Refit: No vortex scattering  | 16.79% 17.86% |  24.4   9.9  15.4  18.2   18.5   9.7 |  29.9  44.8 1.61  1.35 1.45 1.68 | eta=0.118 G=0.677 B0=28.50
  Refit: No orbital MR         | 16.57% 17.59% |  13.6  10.0  25.8  10.0   12.6  21.0 |   7.1   7.2 1.21  1.18 1.26 1.00 | eta=0.120 G=0.582 B0=28.50

==============================================================================================
CHECK 5: NODAL QUASIPARTICLE vs UNPAIRED ELECTRON DECOMPOSITION (STRICTLY NON-Q-PHASE)
  (Intrinsic clean-crystal scale, w0_N = 0.21 uOhm cm; H <= 9 T at 0.10 K; kappa/T in W/K^2 m)
==============================================================================================

  --- J||[100], H||[100] (theta=0) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.567   0.096   1.471      6.1%      93.9%
  0.10    4.0   1.674   0.205   1.469     12.3%      87.7%
  0.10    6.0   1.745   0.279   1.466     16.0%      84.0%
  0.10    8.0   1.814   0.355   1.459     19.6%      80.4%
  0.10    9.0   1.848   0.395   1.453     21.4%      78.6%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   1.879   0.439   1.439     23.4%      76.6%
  0.33    4.0   1.648   0.232   1.416     14.1%      85.9%
  0.33    6.0   1.616   0.230   1.386     14.3%      85.7%
  0.33    8.0   1.560   0.229   1.331     14.7%      85.3%
  0.33    9.0   1.514   0.227   1.287     15.0%      85.0%
  0.33   11.0   1.370   0.218   1.152     15.9%      84.1%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   2.161   0.765   1.397     35.4%      64.6%
  0.50    4.0   1.603   0.255   1.348     15.9%      84.1%
  0.50    6.0   1.503   0.212   1.291     14.1%      85.9%
  0.50    8.0   1.386   0.185   1.201     13.4%      86.6%
  0.50    9.0   1.311   0.172   1.139     13.1%      86.9%
  0.50   11.0   1.137   0.155   0.982     13.6%      86.4%

  --- J||[100], H||[110] (theta=45) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.601   0.132   1.469      8.3%      91.7%
  0.10    4.0   1.699   0.264   1.435     15.6%      84.4%
  0.10    6.0   1.757   0.363   1.394     20.6%      79.4%
  0.10    8.0   1.801   0.457   1.343     25.4%      74.6%
  0.10    9.0   1.819   0.504   1.315     27.7%      72.3%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   1.896   0.458   1.437     24.2%      75.8%
  0.33    4.0   1.662   0.278   1.385     16.7%      83.3%
  0.33    6.0   1.588   0.263   1.324     16.6%      83.4%
  0.33    8.0   1.486   0.246   1.240     16.5%      83.5%
  0.33    9.0   1.419   0.233   1.187     16.4%      83.6%
  0.33   11.0   1.255   0.207   1.048     16.5%      83.5%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   2.154   0.759   1.395     35.2%      64.8%
  0.50    4.0   1.590   0.268   1.321     16.9%      83.1%
  0.50    6.0   1.455   0.214   1.241     14.7%      85.3%
  0.50    8.0   1.307   0.175   1.132     13.4%      86.6%
  0.50    9.0   1.224   0.158   1.066     12.9%      87.1%
  0.50   11.0   1.059   0.146   0.914     13.7%      86.3%

  --- J||[100], H||[010] (theta=90) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.408   0.097   1.311      6.9%      93.1%
  0.10    4.0   1.140   0.207   0.932     18.2%      81.8%
  0.10    6.0   1.162   0.282   0.879     24.3%      75.7%
  0.10    8.0   1.214   0.359   0.855     29.6%      70.4%
  0.10    9.0   1.246   0.400   0.846     32.1%      67.9%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   1.712   0.425   1.288     24.8%      75.2%
  0.33    4.0   1.133   0.228   0.905     20.2%      79.8%
  0.33    6.0   1.063   0.227   0.836     21.3%      78.7%
  0.33    8.0   1.007   0.222   0.785     22.1%      77.9%
  0.33    9.0   0.971   0.216   0.755     22.3%      77.7%
  0.33   11.0   0.864   0.192   0.672     22.2%      77.8%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   1.985   0.729   1.256     36.7%      63.3%
  0.50    4.0   1.106   0.236   0.870     21.4%      78.6%
  0.50    6.0   0.980   0.195   0.786     19.9%      80.1%
  0.50    8.0   0.881   0.167   0.714     18.9%      81.1%
  0.50    9.0   0.827   0.153   0.674     18.5%      81.5%
  0.50   11.0   0.719   0.140   0.579     19.5%      80.5%

  --- J||[110], H||[110] (theta=0) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.638   0.166   1.471     10.2%      89.8%
  0.10    4.0   1.783   0.314   1.469     17.6%      82.4%
  0.10    6.0   1.927   0.461   1.466     23.9%      76.1%
  0.10    8.0   2.066   0.607   1.459     29.4%      70.6%
  0.10    9.0   2.126   0.673   1.453     31.7%      68.3%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   2.299   0.860   1.439     37.4%      62.6%
  0.33    4.0   1.788   0.372   1.416     20.8%      79.2%
  0.33    6.0   1.711   0.325   1.386     19.0%      81.0%
  0.33    8.0   1.622   0.291   1.331     17.9%      82.1%
  0.33    9.0   1.556   0.268   1.287     17.2%      82.8%
  0.33   11.0   1.376   0.223   1.152     16.2%      83.8%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   2.513   1.116   1.397     44.4%      55.6%
  0.50    4.0   1.702   0.354   1.348     20.8%      79.2%
  0.50    6.0   1.549   0.258   1.291     16.6%      83.4%
  0.50    8.0   1.398   0.197   1.201     14.1%      85.9%
  0.50    9.0   1.310   0.171   1.139     13.1%      86.9%
  0.50   11.0   1.131   0.149   0.982     13.2%      86.8%

  --- J||[110], H||[100] (theta=45) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.476   0.096   1.380      6.5%      93.5%
  0.10    4.0   1.212   0.206   1.005     17.0%      83.0%
  0.10    6.0   1.202   0.281   0.921     23.4%      76.6%
  0.10    8.0   1.238   0.357   0.881     28.8%      71.2%
  0.10    9.0   1.265   0.398   0.867     31.5%      68.5%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   1.785   0.432   1.353     24.2%      75.8%
  0.33    4.0   1.208   0.230   0.978     19.1%      80.9%
  0.33    6.0   1.108   0.228   0.879     20.6%      79.4%
  0.33    8.0   1.039   0.226   0.813     21.7%      78.3%
  0.33    9.0   1.000   0.221   0.778     22.1%      77.9%
  0.33   11.0   0.894   0.204   0.690     22.8%      77.2%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   2.063   0.746   1.317     36.2%      63.8%
  0.50    4.0   1.188   0.245   0.943     20.6%      79.4%
  0.50    6.0   1.033   0.203   0.830     19.6%      80.4%
  0.50    8.0   0.920   0.176   0.744     19.1%      80.9%
  0.50    9.0   0.861   0.162   0.699     18.8%      81.2%
  0.50   11.0   0.746   0.147   0.599     19.7%      80.3%

  --- J||[110], H||[-110] (theta=90) ---
  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)
  0.10    0.0   2.648   1.176   1.472     44.4%      55.6%
  0.10    1.0   1.576   0.110   1.467      7.0%      93.0%
  0.10    4.0   1.632   0.228   1.404     14.0%      86.0%
  0.10    6.0   1.636   0.299   1.337     18.3%      81.7%
  0.10    8.0   1.630   0.367   1.263     22.5%      77.5%
  0.10    9.0   1.630   0.403   1.226     24.7%      75.3%
  0.33    0.0   4.714   3.270   1.444     69.4%      30.6%
  0.33    1.0   1.748   0.313   1.435     17.9%      82.1%
  0.33    4.0   1.578   0.221   1.357     14.0%      86.0%
  0.33    6.0   1.495   0.221   1.274     14.8%      85.2%
  0.33    8.0   1.387   0.213   1.174     15.3%      84.7%
  0.33    9.0   1.322   0.205   1.117     15.5%      84.5%
  0.33   11.0   1.173   0.193   0.980     16.5%      83.5%
  0.50    0.0   5.190   3.783   1.407     72.9%      27.1%
  0.50    1.0   1.968   0.575   1.393     29.2%      70.8%
  0.50    4.0   1.513   0.216   1.297     14.3%      85.7%
  0.50    6.0   1.382   0.183   1.199     13.2%      86.8%
  0.50    8.0   1.237   0.157   1.080     12.7%      87.3%
  0.50    9.0   1.158   0.146   1.012     12.6%      87.4%
  0.50   11.0   1.007   0.142   0.864     14.1%      85.9%

==============================================================================================
ALL VERIFICATION CHECKS PASSED in 14.76 s!
==============================================================================================
```

## Sources

Every source listed below was directly downloaded to a local working archive and opened during this work:

1. D. Y. Kim, S.-Z. Lin, F. Weickert, M. Kenzelmann, E. D. Bauer, F. Ronning, J. D. Thompson, and R. Movshovich, *Intertwined Orders in Heavy-Fermion Superconductor $\mathrm{CeCoIn_5}$*, Phys. Rev. X **6**, 041059 (2016) — <https://doi.org/10.1103/physrevx.6.041059>, <https://arxiv.org/abs/1606.05015> (PDF + TeX/EPS sources `Fig2.eps`, `Fig3.eps`).
2. D. Y. Kim, S.-Z. Lin, F. Weickert, E. D. Bauer, F. Ronning, J. D. Thompson, and R. Movshovich, *Resonances in the Field-Angle-Resolved Thermal Conductivity of $\mathrm{CeCoIn_5}$*, Phys. Rev. Lett. **118**, 197001 (2017) — <https://www.osti.gov/servlets/purl/1374324>, <https://doi.org/10.1103/PhysRevLett.118.197001>.
3. A. B. Vorontsov and I. Vekhter, *Vortex state in $d$-wave superconductors with strong paramagnetism: Transport and specific heat anisotropy*, Phys. Rev. B **81**, 094527 (2010) — <https://arxiv.org/abs/1002.0330>, <https://doi.org/10.1103/PhysRevB.81.094527>.
4. A. B. Vorontsov and I. Vekhter, *Unconventional superconductors under a rotating magnetic field. I. Density of states and specific heat*, Phys. Rev. B **75**, 224501 (2007) — <https://arxiv.org/abs/cond-mat/0702225>, <https://doi.org/10.1103/PhysRevB.75.224501>.
5. A. B. Vorontsov and I. Vekhter, *Unconventional superconductors under a rotating magnetic field. II. Thermal transport*, Phys. Rev. B **75**, 224502 (2007) — <https://arxiv.org/abs/cond-mat/0702226>, <https://doi.org/10.1103/PhysRevB.75.224502>.
6. J. Paglione, M. A. Tanatar, J.-Ph. Reid, H. Shakeripour, C. Petrovic, and L. Taillefer, *Quantum critical quasiparticle scattering within the superconducting state of $\mathrm{CeCoIn_5}$*, Phys. Rev. Lett. **117**, 016601 (2016) — <https://arxiv.org/abs/1406.0031>, <https://doi.org/10.1103/PhysRevLett.117.016601> (PDF + TeX + vector PDF figures `Fig1_30May2014.pdf`–`Fig4_27May2014_v2.pdf`).
7. S. Lee, P. F. S. Rosa, F. Ronning, J. D. Thompson, R. Movshovich, and D. Y. Kim, *Normal Fermi Surface in the Nodal Superconductor $\mathrm{CeCoIn_5}$ Revealed via Thermal Conductivity*, Phys. Rev. Lett. **132**, 236002 (2024) — <https://arxiv.org/abs/2403.19422>, <https://doi.org/10.1103/PhysRevLett.132.236002> (PDF including Supplemental Material Fig. S1).
8. S. Lee, P. F. S. Rosa, J. D. Thompson, R. Movshovich, and D. Y. Kim, *Quantum oscillation and topology change of the uncondensed Landau Fermi surface in superconducting $\mathrm{CeCoIn_5}$* (2025) — <https://arxiv.org/abs/2507.16173>.
9. M. A. Tanatar, J. Paglione, S. Nakatsuji, D. G. Hawthorn, E. Boaknin, R. W. Hill, F. Ronning, M. Sutherland, L. Taillefer, C. Petrovic, P. C. Canfield, and Z. Fisk, *Unpaired Electrons in the Heavy-Fermion Superconductor $\mathrm{CeCoIn_5}$*, Phys. Rev. Lett. **95**, 067002 (2005) — <https://arxiv.org/abs/cond-mat/0503342>, <https://doi.org/10.1103/PhysRevLett.95.067002>.
10. T. Das, A. B. Vorontsov, I. Vekhter, and M. J. Graf, *Multiband $d$-wave superconductivity and angular thermal conductivity in $\mathrm{CeCoIn_5}$*, Phys. Rev. B **87**, 174514 (2013) — <https://arxiv.org/abs/1303.6258>, <https://doi.org/10.1103/PhysRevB.87.174514>.
11. R. Movshovich, M. Jaime, J. D. Thompson, C. Petrovic, Z. Fisk, P. G. Pagliuso, and J. L. Sarrao, *Unconventional Superconductivity in $\mathrm{CeIrIn_5}$ and $\mathrm{CeCoIn_5}$: Specific Heat and Thermal Conductivity Studies*, Phys. Rev. Lett. **86**, 5152 (2001) — <https://arxiv.org/abs/cond-mat/0011365>, <https://doi.org/10.1103/PhysRevLett.86.5152>.
12. K. Izawa, H. Yamaguchi, Y. Matsuda, H. Shishido, R. Settai, and Y. Onuki, *Angular Position of Nodes in the Superconducting Gap of Quasi-2D Heavy-Fermion Superconductor $\mathrm{CeCoIn_5}$*, Phys. Rev. Lett. **87**, 057002 (2001) — <https://arxiv.org/abs/cond-mat/0104225>, <https://doi.org/10.1103/PhysRevLett.87.057002>.
13. J. Paglione, M. A. Tanatar, D. G. Hawthorn, F. Ronning, R. W. Hill, M. Sutherland, L. Taillefer, and C. Petrovic, *Nonvanishing Energy Scales at the Quantum Critical Point of $\mathrm{CeCoIn_5}$*, Phys. Rev. Lett. **97**, 106606 (2006) — <https://arxiv.org/abs/cond-mat/0605124>, <https://doi.org/10.1103/PhysRevLett.97.106606>.
14. L. Howald, G. Knebel, D. Aoki, G. Lapertot, and J.-P. Brison, *Upper critical field of $\mathrm{CeCoIn_5}$*, New J. Phys. **13**, 113039 (2011) — <https://arxiv.org/abs/1103.0564>, <https://doi.org/10.1088/1367-2630/13/11/113039>.

## Comparison with known results

- **Earlier Physics Commons submission (Issue `#14943`):** A GitHub API search of `OpenRSI-Foundation/physics-commons` for `[PC-3891]` returned Issue `#14943` (the prior submission that this revision supersedes). Removing the 4 Paglione Fig. 1(a) legend markers, correcting the Kim 2017 Fig. 4 and Lee 2024 Fig. S1 datasets, strictly enforcing the non-$Q$-phase cutoff ($H \le 9\text{ T}$ for $T < 0.30\text{ K}$), ensuring identical $(\Gamma_B, \Gamma_u)$ between `GapTable` and the BPT transport kernel, and re-optimizing on the verified 505-point dataset substantially improves agreement across every superconducting dataset (`PagSC`: $14.0\% \to 9.9\%$, `Lee`: $11.2\% \to 9.5\%$, `KimH`: $7.7\% \to 6.2\%$, `Kim11T`: $10.0\% \to 9.9\%$, `KimA`: $8.3\% \to 5.5\%$, and `flat110`: $9.5\% \to 5.1\%$). At the same time, this revision narrows two overclaims from Issue `#14943` by stating transparently that $G_{\text{Kim}} = 0.725$ is a fitted inter-sample normalization factor and by showing via fully refitted ablations that Pauli limiting is required by $H_{c2}^{ab}(T)$, the normal-state boundary at physical $B_0$, and the first-order transition jump rather than by the $H \le 9\text{ T}$ superconducting $\kappa/T$ RMS alone.
- **Vorontsov & Vekhter (PRB 2007, 2010) and Das *et al.* (PRB 2013):** Our BPT heavy-sector kernel reproduces their clean $d_{x^2-y^2}$ gap ($0.2409$ vs. $0.241$), orbital $H_{c2}/B_0$ anisotropy, and Pauli-limited first-order $H_{c2}^{ab}(T)$ transition. Single-band or purely condensed two-band BPT without inelastic scattering or uncondensed carriers predicts a monotonically convex rise of $\kappa(H)/T$ at $0.10\text{ K}$, an insulating drop on cooling near $H_{c2}$, and $\kappa(0^\circ) < \kappa(90^\circ)$ (shown in Kim *et al.* PRL 2017 Fig. S1 and confirmed in our refitted `No uncondensed` and `No QCP inelastic` ablations); coupling BPT with the uncondensed light sheet, QCP inelastic scattering, and $D_{4h}$ orbital MR resolves all three failures simultaneously.
- **Paglione *et al.* (PRL 2016) and Tanatar *et al.* (PRL 2005):** Paglione *et al.* argued qualitatively that unpaired electrons dominate $\kappa/T$ for $H > 4\text{ T}$ along $\mathbf{J}\parallel\mathbf{H}\parallel[100]$ (with $\eta \approx 1/6$ from $w_{0N}/w_{0u}$, cf. $\eta \approx 0.16$ in Tanatar *et al.* 2005). Our two-sector calculation refines this quantitatively within the non-$Q$-phase regime: the uncondensed weight is $\eta = 0.1268$ (giving $93.9\%$ unpaired share at $1\text{ T}, 0.10\text{ K}$ after vortex scattering suppresses the zero-field nodal peak), while between $4\text{ T}$ and $9\text{ T}$ at $0.10\text{ K}$ the Pauli + Doppler nodal quasiparticle share grows from **$12.3\%$ to $21.4\%$** ($\mathbf{J}\parallel\mathbf{H}\parallel[100]$) and from **$17.0\%$ to $31.5\%$** ($\mathbf{J}\parallel[110], \mathbf{H}\parallel[100]$), accounting quantitatively for the upward slope of $\kappa(\theta=0^\circ)$ observed in Paglione (2016), Kim (2017), and Lee (2024) together with the flat $4\text{--}9\text{ T}$ plateau at $\theta=45^\circ$ in Kim (2016).
- **Kim *et al.* (PRX 2016; PRL 2017) and Lee *et al.* (PRL 2024; 2025):** Those works established the $4\text{--}9\text{ T}$ plateau, the metallic rise near $H_{c2}$, the angular ordering $\kappa(0^\circ) > \kappa(80\text{--}83^\circ) > \kappa(45^\circ)$ for $[110]$, and uncondensed Landau quasiparticles via sharp crystallographic resonances. Our work supplies a unified quantitative $(T,H)$ transport calculation outside the $Q$ phase for both $[100]$ and $[110]$ with one intrinsic parameter set ($5.5\text{--}10.6\%$ RMS across all 505 verified non-$Q$-phase points) and provides the corresponding nodal-vs-unpaired heat balance, while also demonstrating that the non-$Q$-phase model overpredicts Lee *et al.* (2025) at $11\text{ T}, 90\text{ mK}, \theta=90^\circ$ by $+51.6\%$ inside the unmodeled $Q$ phase.
