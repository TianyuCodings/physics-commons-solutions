# Quantum-Mechanical Fock-Space and Conditional Bounds on Lepton–Nuclear Non-Factorization, $(p,n)$ Self-Consistency, and Universal Dirac Energy Scaling in the Gallium Anomaly

## Result

We evaluate the 2026 published dispute between Cadeddu *et al.* (*Phys. Rev. Lett.* **137**, 131805, 2026; arXiv:2512.20560), Castillo, Frycz, and Menéndez (arXiv:2611.09788), and Elliott and Robertson (arXiv:2610.22219) over whether abandoning lepton–nuclear wave-function factorization in $^{71}\mathrm{Ga}(\nu_e,e^-)^{71}\mathrm{Ge}$ can account for the $\sim 20\%$ gallium anomaly without new physics. Using a self-consistent Dirac–Hartree–Fock–Slater (DHFS) atomic solver for $^{71}\mathrm{Ge}$ ($Z=32$, 2pF charge radius $R_{\mathrm{ch}}=4.0318\text{ fm}$) that reproduces all published benchmarks of arXiv:2507.13103, 2512.20560, 2608.00120, and 2611.09788, we establish what is constrained **unconditionally** in the full $A=71$ many-body Fock space versus what is ruled out only under **explicit conditional** nuclear-structure or charge-exchange assumptions:

1. **Unconditional All-Nucleon Fock-Space Bounds (Falsifying `DG`/`mDG`/`mTG`, Limiting—but NOT Model-Independently Ruling Out—Non-Factorization):**
   - **Dirac cancellation:** Because the continuum ($\kappa=\pm 1$) and bound ($1s$) electron radial wave functions obey the same radial Dirac equation inside the nuclear Coulomb well $V_{\mathrm{DHFS}}(0) = -13.9941\text{ MeV}$, the leading $1.753\%$ nuclear-volume falloff cancels by **$90.2\%$** in the normalized kernel difference at $R_{\mathrm{box}}=5.205\text{ fm}$, leaving $\Delta K_1(5.205\text{ fm}) = -1.7161\times 10^{-3}$ and $\Delta K_2(5.205\text{ fm}) = -1.6088\times 10^{-3}$ (robust to $1.2\times 10^{-4}$ across $C_{\mathrm{ex}}\in[1.0,1.5]$ and $6.7\times 10^{-5}$ under grid refinement).
   - **Sharp Fock-space pointwise bound:** For *any* normalized $A=71$ many-body states $|\Psi_{^{71}\mathrm{Ga}},\tfrac{3}{2}^-\rangle$ and $|\Psi_{^{71}\mathrm{Ge}},\tfrac{1}{2}^-\rangle$ (arbitrary correlations, deformation, radial bases, or core excitations), the one-body Gamow–Teller radial transition density $C(r)=4\pi r^2\rho_{\mathrm{TD}}(r)$ obeys the exact sharp inequality
     $$|C(r)| \le B_{\mathrm{QM}}(r) \equiv \frac{4}{\sqrt{3}}\sqrt{\bar{\rho}_p^{(^{71}\mathrm{Ge})}(r)\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)},$$
     where $\frac{4}{\sqrt{3}} = \|W\|_{\mathrm{op}}\sqrt{(2J_f+1)(2J_i+1)} = |\langle p_{1/2}\|\boldsymbol{\sigma}\|p_{3/2}\rangle|$ is saturated by a single $p_{3/2}\to p_{1/2}$ nucleon.
   - **Direct falsification of all three arXiv:2512.20560 solutions:** Relative to $B_{\mathrm{QM}}(r)$ ($\int B_{\mathrm{QM}}\,dr = 82.32$ for 2pF densities with $R_p=3.957\text{ fm}, R_n=4.157\text{ fm}$), `mTG` ($\int|C|\,dr = 1088.715$) violates $B_{\mathrm{QM}}(r)$ by **$44.585\times$** inside the nucleus ($r=1.50\text{ fm}$), `mDG` ($\int|C|\,dr = 86.780$) violates it by **$2.740\times$** ($r=1.87\text{ fm}$), and `DG` ($\int|C|\,dr = 35.558$) violates it by **$321.60\times$** at $r=10.00\text{ fm}$.
   - **Certified all-nucleon global lower bounds without $(p,n)$ or structure restrictions** (at fixed $t_{1/2}(^{71}\mathrm{Ge})=11.465\text{ d}$ [world average including arXiv:2401.15286], relative to the 2pF detailed-balance benchmark $\sigma_{\mathrm{gs}}^{\mathrm{db}}(^{51}\mathrm{Cr}) = 5.2813\times 10^{-45}\text{ cm}^2$, $\sigma_{\mathrm{gs}}^{\mathrm{db}}(^{37}\mathrm{Ar}) = 6.3200\times 10^{-45}\text{ cm}^2$, certified by strong convex duality with primal–dual gap $8.81\times 10^{-5}$):
     - *Tier 1a (All-nucleon, neutron-distribution-FREE, 2pF $^{71}\mathrm{Ge}$ proton density):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 4.5093\times 10^{-45}\text{ cm}^2$ (**drop $\le 14.62\%$**), $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{37}\mathrm{Ar}) \ge 5.2518$ (drop $\le 16.90\%$).
     - *Tier 1b (All-nucleon, assumed 2pF densities $R_p=3.957\text{ fm}, R_n=4.157\text{ fm}$):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 4.6473\times 10^{-45}\text{ cm}^2$ (**drop $\le 12.01\%$**; $\le 12.64\%$ for a $0.50\text{ fm}$ neutron skin; $\le 12.81\%$ including the $\pm 0.86\%$ EC atomic/overlap nuisance shift), $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{37}\mathrm{Ar}) \ge 5.4420$ (drop $\le 13.89\%$).
   - **Residual gallium anomaly at the unconditional bounds (critical scope limitation):** Propagating the Tier 1b bound into the 6-experiment arXiv:2507.13103 covariance matrix leaves only **$0.09\sigma$** (ground-state-only, $\bar{R}=1.003$, i.e. no deficit), **$1.69\sigma$** ($(p,n)$ excited-state budget, $\bar{R}=0.943$), and **$1.99\sigma$** ($(^3\mathrm{He},t)$ excited-state budget, $\bar{R}=0.914$) of residual anomaly; at Tier 1a, only **$0.86\sigma$** ($(p,n)$, $\bar{R}=0.970$) and **$1.38\sigma$** ($(^3\mathrm{He},t)$, $\bar{R}=0.939$) remain (with ground-state-only at $\bar{R}=1.034$, $0.95\sigma$ above unity). **Thus, without $(p,n)$ or nuclear-structure restrictions, non-factorization is bounded and the specific arXiv:2512.20560 solutions are excluded, but non-factorization is NOT ruled out model-independently.**
   - **Universal $L^1$ support-radius theorem (arbitrary 1-body + 2-body local currents):** Any local transition density $C_{\mathrm{eff}}(r)$ supported within $r \le R_{\mathrm{cut}}$ achieving the central experimental $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \le 4.44\times 10^{-45}\text{ cm}^2$ at fixed $t_{1/2}$ requires $\int_0^{R_{\mathrm{cut}}} |C_{\mathrm{eff}}(r)|\,dr \ge 57.60$ ($99.1\times H_0$) for $R_{\mathrm{cut}}=5.2\text{ fm}$, $\ge 46.47$ ($79.9\times H_0$) for $6.0\text{ fm}$, $\ge 29.72$ for $8.0\text{ fm}$, and $\ge 21.93$ for $10.0\text{ fm}$, excluding perturbative short-range chiral two-body currents ($\int |C_{\mathrm{2BC}}|\,dr \lesssim 1$) by nearly two orders of magnitude.

2. **Conditional Nuclear-Structure and Charge-Exchange Bounds (Where a $\sim 4\text{–}5\sigma$ $(p,n)$ / $\sim 3.7\text{–}4.1\sigma$ $(^3\mathrm{He},t)$ Anomaly Remains):**
   A persistent $\sim 4\text{–}5\sigma$ residual gallium anomaly (under the $(p,n)$ excited-state budget; $\sim 3.7\text{–}4.1\sigma$ under $(^3\mathrm{He},t)$ and $\sim 2.4\text{–}3.0\sigma$ ground-state-only) follows **strictly under the conditional tiers** below, each carrying explicit stated assumptions:
   - *Tier 2a (Conditional on $J=3/2$ $^{71}\mathrm{Ga}$ being a single Slater determinant with definite $T_z$, a convex mixture of Slater determinants, or a $pn$-separable state—**not** general deformed angular-momentum-projected, configuration-mixed, or general HFB states):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 5.0587$ (drop $\le 4.22\%$), $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{37}\mathrm{Ar}) \ge 6.0104$ (drop $\le 4.90\%$). Residual GA: **$4.14\sigma$ ($(p,n)$) / $3.71\sigma$ ($(^3\mathrm{He},t)$) / $2.45\sigma$ (GS)**. (Under *Tier 2b*, additionally assuming complete $\mathrm{GT}^+$ Pauli blocking $S^+(f)=0$: drop $\le 2.00\%$ for $^{51}\mathrm{Cr}$, $\le 2.33\%$ for $^{37}\mathrm{Ar}$.)
   - *Tier 3 (Conditional on active $fpg$ valence space, $Z_{\mathrm{val}}=4, N_{\mathrm{val}}=12$, evaluated explicitly across radial-density models):*
     - *Tier 3a (fixed proportional 2pF valence ansatz, $4/32$ and $12/40$ of total 2pF densities—does **not** cover arbitrary radial functions):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 5.1558$ (drop $\le 2.38\%$), $^{37}\mathrm{Ar} \ge 6.1454$ (drop $\le 2.76\%$); residual GA **$4.71\sigma$ ($(p,n)$) / $4.10\sigma$ ($(^3\mathrm{He},t)$) / $3.04\sigma$ (GS)**.
     - *Tier 3b / 3b' (harmonic-oscillator $fpg$ orbitals at $b=2.00\text{–}2.10\text{ fm}$ with four protons in $1p$):* for closed-$pf$ neutrons ($p=1p^4, n=1p^6 0f^6$), $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 5.1322\text{–}5.1200$ (**drop $\le 2.82\%\text{–}3.05\%$**), $^{37}\mathrm{Ar}$ drop $\le 3.28\%\text{–}3.55\%$, leaving **$4.50\text{–}4.57\sigma$ ($(p,n)$) / $3.96\text{–}4.01\sigma$ ($(^3\mathrm{He},t)$) / $2.82\text{–}2.90\sigma$ (GS)**; maximized over all Pauli-allowed $fpg$ occupancies ($p=1p^4, n=1p^6 0g^6$), **drop $\le 2.88\%\text{–}3.12\%$** ($^{51}\mathrm{Cr}\ge 5.1291\text{–}5.1168$, $^{37}\mathrm{Ar}\le 3.35\%\text{–}3.62\%$), leaving **$4.48\sigma$ ($(p,n)$) / $3.95\sigma$ ($(^3\mathrm{He},t)$)** at $b=2.10\text{ fm}$.
     - *Tier 3c (realistic Woods–Saxon $fpg$ orbitals, $p=1p_{3/2}^4, n=1p_{3/2}^4 0f_{5/2}^6 1p_{1/2}^2$):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 5.1146$ (**drop $\le 3.16\%$**), $^{37}\mathrm{Ar} \ge 6.0881$ (drop $\le 3.67\%$); residual GA **$4.47\sigma$ ($(p,n)$) / $3.94\sigma$ ($(^3\mathrm{He},t)$) / $2.79\sigma$ (GS)**.
     - *Tier 3d–3f (relaxing valence radial shapes):* worst-case bimodal subdensity inside total 2pF gives drop $\le 3.68\%$ (residual GA $4.31\sigma$ / $3.83\sigma$); HO $p=1p^4$ with arbitrary valence neutron shape gives drop $\le 3.81\%\text{–}4.12\%$ ($4.17\sigma$ / $3.73\sigma$ at $b=2.10\text{ fm}$); completely arbitrary radial shapes bounded only by $\int B_{\mathrm{val}}\le 16$ on $[0,R_{\mathrm{cut}}]$ give drop $\le 4.46\%$ ($5.2\text{ fm}$), $\le 5.64\%$ ($6.0\text{ fm}$), and $\le 7.13\%$ ($7.0\text{ fm}$).
   - *Tier 4 (Conditional on all-nucleon 2pF envelope + forward $(p,n)$ charge-exchange reaction model $|\int w_{\mathrm{eff}}(r)C(r)\,dr|\le 0.66$ at $2\sigma$—conditional on IAS-normalized impulse/eikonal reaction theory, negligible destructive tensor cancellation, and the assumed absorption profile):*
     - *PWIA (0% attenuation, unweighted $|\int C\,dr|\le 0.66$):* $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr}) \ge 5.1195$ (drop $\le 3.06\%$; $\le 1.76\%$ at $1\sigma$ $|M|\le 0.62$; $\le 3.60\%$ neutron-distribution-free), $^{37}\mathrm{Ar} \ge 6.0943$ (drop $\le 3.57\%$); residual GA **$4.50\sigma$ ($(p,n)$) / $3.96\sigma$ ($(^3\mathrm{He},t)$) / $2.82\sigma$ (GS)**.
     - *Absorption-weighted DWIA ($|\int w_{\mathrm{eff}}(r)C(r)\,dr|\le 0.66$ with our Section 5 IAS-normalized optical absorption weights, certified by LP strong duality with gap $\le 9.1\times 10^{-6}$):* drop $\le \mathbf{3.29\%}$ (10% interior attenuation, $^{51}\mathrm{Cr}\ge 5.1074$, $^{37}\mathrm{Ar}\le 3.82\%$), $\le \mathbf{3.56\%}$ (30%, $^{51}\mathrm{Cr}\ge 5.0934$, $^{37}\mathrm{Ar}\le 4.13\%$), and $\le \mathbf{4.25\%}$ (70%, $^{51}\mathrm{Cr}\ge 5.0568$, $^{37}\mathrm{Ar}\le 4.93\%$); alternative 2pF-normalized weights give $3.23\%\text{–}4.18\%$ across 10%–70%. Residual GA across 10%–70% DWIA attenuation remains **$4.13\text{–}4.43\sigma$ ($(p,n)$) / $3.71\text{–}3.91\sigma$ ($(^3\mathrm{He},t)$) / $2.44\text{–}2.75\sigma$ (GS)** (even at extreme 90% attenuation, drop $\le 5.26\%$, residual GA $3.82\sigma / 3.49\sigma$; neutron-free + 70% DWIA gives drop $\le 5.52\%$, residual GA $3.74\sigma / 3.43\sigma$).

3. **Resolution of the Open $(p,n)$ Normalization Caveat in arXiv:2512.20560:**
   Because $\Delta K(r)$ is nearly collinear with $1-\tilde{K}_{\mathrm{EC}}(r)$, the fitted densities of arXiv:2512.20560 inflate the bare $q=0$ Gamow–Teller strength $B_{\mathrm{GT}}^{\mathrm{bare}}(\mathrm{gs}) = |M_{\mathrm{GT}}|^2/4$ to **$0.2454$ (`DG`), $0.2836$ (`mDG`), and $0.5892$ (`mTG`)** ($2.84\times, 3.28\times, 6.82\times$ the detailed-balance value $0.0864$):
   - *Horn 1 (IAS-normalized $(p,n)$, the actual normalization of Krofcheck et al. per arXiv:2501.03528):* Direct contradiction with $B_{\mathrm{GT}}^{(p,n)}(\mathrm{gs}) = 0.085 \pm 0.007$ in PWIA—and under DWIA hadronic interior attenuation ($10\%\text{–}70\%$ relative to IAS), broken lobe cancellation inflates the apparent $B_{\mathrm{GT}}^{(p,n)}(\mathrm{gs})$ to **$1.57\text{–}87.8$ (`DG`), $2.82\text{–}118.4$ (`mDG`), and $6.83\text{–}2475$ (`mTG`)**.
   - *Horn 2 (Ground-state-normalized $(p,n)$, the renormalization flagged in arXiv:2512.20560):* Scaling excited states upward by $2.84\times\text{–}6.82\times$ restores the total $^{51}\mathrm{Cr}$ cross section to **$5.23$ (`DG`), $5.44$ (`mDG`), and $6.35$ (`mTG`) $\times 10^{-45}\text{ cm}^2$** (erasing the resolution of the gallium anomaly) and inflates the solar gallium capture rate to **$72.56\text{–}96.66\text{ SNU}$** (via $^8\mathrm{B}$ excited states).

4. **Universal Dirac Energy-Scaling Law, Solar-Neutrino Reassessment (Correcting arXiv:2610.22219), BEST-2 Prediction, and `mTG` EC Ratios:**
   - Any compact non-factorization mechanism obeys
     $$\frac{\sigma_{\mathrm{gs}}^{\mathrm{BF}}(E_\nu)}{\sigma_{\mathrm{gs}}^{\mathrm{db}}(E_\nu)} \approx \left[1 - \Delta_{\mathrm{Cr}}\,\frac{\Phi(E_\nu)}{\Phi(E_{\mathrm{Cr}})}\right]^2, \qquad \Phi(E_\nu) = (E_e - E_{1s})(E_e + E_{1s} - 2V_{\mathrm{eff}}) + (E_\nu^2 - E_{\nu,1s}^2),$$
     matching full DHFS calculations for `mDG` to $\le 6\times 10^{-4}$ across $E_\nu\in[0.255,0.863]\text{ MeV}$ ($V_{\mathrm{eff}}=V_{\mathrm{DHFS}}(3\text{ fm})=-12.070\text{ MeV}$).
   - **Correction to Elliott & Robertson (arXiv:2610.22219):** Because $\Phi(E_\nu)$ vanishes linearly toward threshold, solar $pp$ neutrinos ($\langle E_\nu\rangle = 328.6\text{ keV}$, $59.3\%$ of the $67.47\text{ SNU}$ solar Ga rate) experience only a **$3.13\%\text{–}3.76\%$** suppression ($r_{pp} = 0.9624\text{–}0.9687$), yielding **$61.36\text{ SNU}$ (`DG`), $61.90\text{ SNU}$ (`mDG`), and $61.24\text{ SNU}$ (`mTG`)**—only **$+1.23\sigma\text{ to }+1.43\sigma$** from SAGE+GALLEX/GNO ($66.1\pm 3.1\text{ SNU}$, arXiv:0901.2200), versus $+3.22\sigma$ for a flat $18.3\%$ shift. Solar neutrinos alone do **not** rule out non-factorization.
   - **BEST-2 ($^{58}\mathrm{Co}$, $1497\text{ keV}$, arXiv:2501.08127):** Non-factorization predicts a **$37.7\%\text{–}42.3\%$** ground-state suppression ($R_{\mathrm{gs}} = 0.5772\text{ [DG]},\, 0.6228\text{ [mDG]},\, 0.6119\text{ [mTG]}$; total $R_{\mathrm{tot}} = 0.6744\text{–}0.7096$ for $f_{\mathrm{gs}}=0.77$), cleanly distinguishable from energy-independent sterile oscillations ($R\approx 0.80$).
   - **Extension of arXiv:2608.00120 to `mTG`:** We confirm `DG` ($L/K=0.12076, M/K=0.02133$) and `mDG` ($L/K=0.12078, M/K=0.02134$) and extend to `mTG` ($L/K=0.12068, M/K=0.02132$), verifying EC shell-ratio insensitivity.

## Claim

partial result

## Which open part

PC-160 asks what explains the $\sim 20\%$ deficit in $^{51}\mathrm{Cr}$ and $^{37}\mathrm{Ar}$ neutrino captures on $^{71}\mathrm{Ga}$ across GALLEX, SAGE, and BEST, where 2026 analyses disagree: arXiv:2512.20560 (*Phys. Rev. Lett.* **137**, 131805, 2026) proposes solving the anomaly via beyond-factorization overlap integrals of DHFS electron wave functions with compact nodal Gamow–Teller transition densities; arXiv:2611.09788 challenges this within the truncated harmonic-oscillator nuclear shell model (leaving *ab initio* many-body states, non-HO radial bases, and two-body currents open); and arXiv:2610.22219 argues against it from solar neutrinos without evaluating the energy-dependent non-factorized cross section.

This submission makes four concrete contributions to this open sub-problem: (i) it **falsifies all three published arXiv:2512.20560 fits (`DG`, `mDG`, `mTG`)** using an exact all-nucleon Fock-space bound and quantifies the **certified unconditional limits** ($\le 14.62\%$ drop in Tier 1a, $\le 12.01\%$ in Tier 1b, leaving only $0.09\sigma$ GS / $1.69\sigma$ $(p,n)$ / $1.99\sigma$ $(^3\mathrm{He},t)$ at Tier 1b—showing that non-factorization is limited, **not** ruled out model-independently without additional structure or $(p,n)$ input); (ii) it derives **certified conditional bounds** under explicit, properly scoped nuclear-structure (Slater-determinant/$pn$-separable Tier 2a; HO, Woods–Saxon, and relaxed $fpg$ valence Tier 3) and charge-exchange reaction-model (PWIA and DWIA absorption-weighted Tier 4) hypotheses, showing that under any of these conditions the $^{51}\mathrm{Cr}$ suppression is capped at $\lesssim 2.8\%\text{–}4.3\%$ and a **$\sim 4.1\text{–}4.7\sigma$ ($(p,n)$) / $\sim 3.7\text{–}4.1\sigma$ ($(^3\mathrm{He},t)$)** gallium anomaly persists, while ruling out perturbative short-range chiral two-body currents via an $L^1$ support-radius theorem; (iii) it resolves the open $(p,n)$ normalization caveat of arXiv:2512.20560; and (iv) it corrects the solar-neutrino exclusion argument of arXiv:2610.22219 and gives a sharp BEST-2 ($^{58}\mathrm{Co}$) discriminant. It does **not** identify the ultimate physical origin of the remaining gallium anomaly.

## Derivation

### 1. Non-Factorized Formalism and Self-Consistent DHFS Atomic Wave Functions

In natural units ($\hbar = c = 1$), the ground-state $^{71}\mathrm{Ga}(\nu_e,e^-)^{71}\mathrm{Ge}$ inverse-$\beta$-decay (IBD) cross section and $^{71}\mathrm{Ge}$ electron-capture (EC) rate without lepton–nuclear factorization are (arXiv:2512.20560 Eqs. (1), (7)–(11); arXiv:2611.09788 Eqs. (2)–(8)):
$$\sigma_{\mathrm{gs}}^{\mathrm{BF}} = \frac{G_F^2 |V_{ud}|^2 g_A^2}{\pi(2J_{\mathrm{Ga}}+1)} \sum_j \mathcal{B}_j\, p_e^j E_e^j\, \mathcal{W}_j \left(|I_{1,j}|^2 + |I_{2,j}|^2\right), \qquad \frac{\ln 2}{t_{1/2}} = \frac{G_F^2 |V_{ud}|^2 g_A^2}{\pi(2J_{\mathrm{Ge}}+1)} E_{\nu,1s}^2\, |\mathcal{H}_{1s}^{\mathrm{EC}}|^2 (1+\epsilon_o^{1s})\!\left(1+\frac{P_L+P_M}{P_K}\right)(1+\epsilon_q^{\mathrm{EC}}),$$
where $J_{\mathrm{Ga}}=3/2$, $J_{\mathrm{Ge}}=1/2$, $G_F = 1.1663788\times 10^{-11}\text{ MeV}^{-2}$, $|V_{ud}|=0.9743$, $g_A=1.2764$, and $\mathcal{W}_j = (1+\epsilon_q^j)([1+g_{v,b}]_{(\nu,e)}/[1+g_{v,b}]_{\mathrm{EC}})$ incorporates the weak-magnetism and radiative corrections of arXiv:2303.13623 Table I. Defining $C(r) = 4\pi r^2 \rho_{\mathrm{TD}}(r)$ with bare $q=0$ matrix element $M_{\mathrm{GT}} = \int_0^\infty C(r)\,dr$ and $B_{\mathrm{GT}}^{\mathrm{bare}}(\mathrm{gs}) = |M_{\mathrm{GT}}|^2/(2J_{\mathrm{Ga}}+1)$, the overlap integrals are
$$I_{1,j} = \int_0^\infty C(r)\,K_{1,j}(r)\,dr, \qquad I_{2,j} = \int_0^\infty C(r)\,K_{2,j}(r)\,dr, \qquad \mathcal{H}_{1s}^{\mathrm{EC}} = \int_0^\infty C(r)\,K_{\mathrm{EC}}(r)\,dr,$$
with leptonic kernels
$$K_{1,j}(r) = g_{-1}^j(r)j_0(q_j r) + \frac{1}{3}f_{-1}^j(r)j_1(q_j r), \quad K_{2,j}(r) = f_{1}^j(r)j_0(q_j r) - \frac{1}{3}g_{1}^j(r)j_1(q_j r), \quad K_{\mathrm{EC}}(r) = g_{1s}(r)j_0(q_{\mathrm{EC}} r) + \frac{1}{3}f_{1s}(r)j_1(q_{\mathrm{EC}} r),$$
where continuum radial components $g_\kappa, f_\kappa$ satisfy $\mathcal{F}(E_e,Z,r) = g_{-1}(r)^2 + f_1(r)^2$ (arXiv:2507.13103, arXiv:2611.09788) and bound $1s$ components satisfy $\int_0^\infty 4\pi r^2(g_{1s}^2 + f_{1s}^2)\,dr = 1$.

Solving the coupled radial Dirac equations for $P_\kappa = r g_\kappa$ and $Q_\kappa = r f_\kappa$ in the self-consistent DHFS central potential $V_{\mathrm{DHFS}}(r) = V_{\mathrm{nuc}}(r) + V_{\mathrm{el}}(r) + V_{\mathrm{ex}}(r)$ (2pF $^{71}\mathrm{Ge}$ charge distribution $c=4.559\text{ fm}$, $t=2.3\text{ fm}$, $R_{\mathrm{ch}}=4.0318\text{ fm}$, $C_{\mathrm{ex}}=1.25$, Latter tail for $r>100\text{ fm}$) gives near $r=0$ for both $\kappa=-1$ ($s_{1/2}$) and $\kappa=+1$ ($p_{1/2}$):
$$\frac{g_{-1}(r)}{g_{-1}(0)} = 1 - \frac{(E_e - V(0))^2 - m_e^2}{6}\,r^2 + O(r^4), \qquad \frac{f_{1}(r)}{f_{1}(0)} = 1 - \frac{(E_e - V(0))^2 - m_e^2}{6}\,r^2 + O(r^4),$$
and identically for bound $1s$ with $E_e\to E_{1s} = m_e - B_{1s} = 0.50000\text{ MeV}$. In the normalized kernel difference $\Delta K_{\kappa}(r; E_e, E_\nu) \equiv K_\kappa(r)/K_\kappa(0) - K_{\mathrm{EC}}(r)/K_{\mathrm{EC}}(0)$, the common nuclear Coulomb term $V(0)^2 \approx (-13.994\text{ MeV})^2$ cancels identically:
$$\Delta K_\kappa(r; E_e, E_\nu) = -\frac{1}{6}\Big[(E_e - E_{1s})\big(E_e + E_{1s} - 2V(0)\big) + (E_\nu^2 - E_{\nu,1s}^2)\Big] r^2 + O(r^4).$$
For the main $^{51}\mathrm{Cr}$ line ($E_\nu = 0.7465\text{ MeV}, E_e = 1.025\text{ MeV}$), $1 - K_{\mathrm{EC}}(5.205\text{ fm})/K_{\mathrm{EC}}(0) = 1.7527\times 10^{-2}$, while the full DHFS differences are $\Delta K_1(5.205\text{ fm}) = -1.7161\times 10^{-3}$ and $\Delta K_2(5.205\text{ fm}) = -1.6088\times 10^{-3}$—a **$90.2\%$ cancellation**.

---

### 2. Exact Sharp Fock-Space Pointwise Bound on $|C(r)|$

For arbitrary normalized antisymmetric $A=71$ states $|\Psi_i; J_i M_i\rangle$ ($J_i=3/2$, $Z_{\mathrm{Ga}}=31$, $N_{\mathrm{Ga}}=40$) and $|\Psi_f; J_f M_f\rangle$ ($J_f=1/2$, $Z_{\mathrm{Ge}}=32$, $N_{\mathrm{Ge}}=39$), the local radial one-body Gamow–Teller tensor operator is
$$\hat{T}_{1\mu}(r) = \sum_{k=1}^A \delta(r-r_k)\,\sigma_{k,\mu}\tau_k^- = r^2 \int d\Omega \sum_{s_p, s_n \in \{\uparrow,\downarrow\}} (\sigma_\mu)_{s_p s_n}\,\psi_{p,s_p}^\dagger(\mathbf{r})\,\psi_{n,s_n}(\mathbf{r}).$$
In the Edmonds Wigner–Eckart convention, inverting the reduced matrix element gives
$$C(r) = \sum_{M_f, s_p} \sum_{M_i, s_n} W_{(M_f,s_p),(M_i,s_n)}\, r^2 \int d\Omega\, \langle \psi_{p,s_p}(\mathbf{r})\Psi_{J_f M_f} | \psi_{n,s_n}(\mathbf{r})\Psi_{J_i M_i} \rangle, \qquad W_{(M_f,s_p),(M_i,s_n)} \equiv \sum_{\mu=-1}^{+1} \frac{\langle J_i M_i; 1\mu | J_f M_f\rangle}{\sqrt{2J_f+1}}\,(\sigma_\mu)_{s_p s_n}.$$
Singular-value decomposition of the $4\times 8$ matrix $W$ gives three degenerate singular values $\sqrt{2/3}$ ($J_{\mathrm{core}}=1$ channel) and one zero singular value, so $\|W\|_{\mathrm{op}} = \sqrt{2/3}$. Applying Cauchy–Schwarz in Fock space at each $\mathbf{r}$ and using rotational invariance ($\sum_{M_f,s_p} r^2\int d\Omega\,\|\psi_{p,s_p}\Psi_{J_f M_f}\|^2 = 2\bar{\rho}_p^{(^{71}\mathrm{Ge})}(r)$, $\sum_{M_i,s_n} r^2\int d\Omega\,\|\psi_{n,s_n}\Psi_{J_i M_i}\|^2 = 4\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)$) yields, for *every* $A=71$ wave function,
$$|C(r)| \le \|W\|_{\mathrm{op}}\sqrt{(2J_f+1)(2J_i+1)}\sqrt{\bar{\rho}_p^{(^{71}\mathrm{Ge})}(r)\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)} = \frac{4}{\sqrt{3}}\sqrt{\bar{\rho}_p^{(^{71}\mathrm{Ge})}(r)\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)} \equiv B_{\mathrm{QM}}(r).$$
For $J_i=J_f=\frac{1}{2}$ the identical construction gives $\sqrt{6}$ (saturated by a free neutron); for $\frac{3}{2}\to\frac{1}{2}$, $|\langle p_{1/2}\|\boldsymbol{\sigma}\|p_{3/2}\rangle| = 4/\sqrt{3}$ saturates our constant with exact equality.

---

### 3. Exact Weighted Ikeda Sum Rule and Scope of Tier 2a

For any real radial weight function $f(r)$, let $\hat{G}_\mu^-(f) = \sum_{k=1}^A f(r_k)\sigma_{k,\mu}\tau_k^-$ and $\hat{G}_\mu^+(f) = (\hat{G}_\mu^-(f))^\dagger$. The operator commutator identity $\sum_{\mu} [\hat{G}_\mu^+(f), \hat{G}_\mu^-(f)] = 3\sum_{k=1}^A f(r_k)^2(P_{n,k}-P_{p,k})$ is exact for *every* many-body state, giving the **exact weighted Ikeda sum rule**:
$$S^-(f) - S^+(f) = 3 \int_0^\infty f(r)^2 \left[\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r) - \bar{\rho}_p^{(^{71}\mathrm{Ga})}(r)\right] dr, \qquad \frac{1}{2J_{\mathrm{Ga}}+1}\left|\int_0^\infty f(r)\,C(r)\,dr\right|^2 \le S^-(f).$$
Expanding $\sum_\mu \hat{G}_\mu^+(f)\hat{G}_\mu^-(f)$ in second quantization yields a one-body term plus a two-body proton–neutron term:
$$S^-(f) = 3\int_0^\infty f(r)^2\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)\,dr - \frac{1}{2J_{\mathrm{Ga}}+1}\sum_{M_i,\mu} \sum_{\alpha\beta\gamma\delta} (g_{\gamma\delta}^{(\mu)})^* g_{\alpha\beta}^{(\mu)}\,\langle \Psi_i; J_i M_i | c_{n,\delta}^\dagger c_{p,\alpha}^\dagger c_{p,\gamma} c_{n,\beta} | \Psi_i; J_i M_i \rangle.$$
**Scope of Tier 2a:**
- If the $J_i=3/2$ $^{71}\mathrm{Ga}$ ground state (or its spin-averaged density matrix $\hat{\rho}_{\mathrm{Ga}}$) is a **single Slater determinant** with definite $T_z$ ($\rho_{pn}=0$), a **convex mixture** of such Slater determinants, or more generally any **$pn$-separable state** $\hat{\rho}_{\mathrm{Ga}} = \sum_a p_a\,\hat{\rho}_p^{(a)}\otimes\hat{\rho}_n^{(a)}$ ($p_a\ge 0$), then the two-body expectation value factorizes as $\sum_a p_a\,\mathrm{Tr}[(g^{(\mu)})^\dagger \rho_p^{(a)} g^{(\mu)} \rho_n^{(a)}] = \sum_a p_a\,\|(\rho_p^{(a)})^{1/2} g^{(\mu)} (\rho_n^{(a)})^{1/2}\|_F^2 \ge 0$, guaranteeing
  $$S^-(f) \le 3\int_0^\infty f(r)^2\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)\,dr \implies \left|\int_0^\infty f(r)\,C(r)\,dr\right| \le \sqrt{12 \int_0^\infty f(r)^2\,\bar{\rho}_n^{(^{71}\mathrm{Ga})}(r)\,dr} \qquad (\text{Tier 2a}).$$
  Equivalently, via the exact Ikeda identity above, Tier 2a holds if and only if $S^+(f) \le 3\int_0^\infty f(r)^2 \bar{\rho}_p^{(^{71}\mathrm{Ga})}(r)\,dr$.
- **Where Tier 2a does NOT apply:** For **general deformed angular-momentum-projected states** $\hat{P}_{MK}^J|\Phi_{\mathrm{def}}\rangle$ (coherent superpositions of jointly rotated proton–neutron Slater determinants), **general HFB states** (e.g., $pn$-HFB with $\kappa_{pn}\neq 0$ or symmetry-projected HFB; note an unprojected deformed like-particle HFB state is not a $J=3/2$ eigenstate), or **general $pn$-correlated/configuration-mixed states**, the two-body $pn$ exchange/pairing term need not be negative. As an explicit exact Fock-space counterexample (verified in `verify.py`), consider 1 proton and 1 neutron in two orthonormal spatial orbitals $1,2$ with $f=1$ ($3N=3$): the Slater determinant $|p_{1\uparrow},n_{2\uparrow}\rangle$ satisfies $S^-(1) = S^+(1) = 3 \le 3N$, whereas the coherent superposition $|\Psi_{S=1,T=1}\rangle = \frac{1}{\sqrt{2}}(p_{1\uparrow}^\dagger n_{2\uparrow}^\dagger - p_{2\uparrow}^\dagger n_{1\uparrow}^\dagger)|0\rangle$ (an antisymmetric spatial / angular-momentum-coupled $pn$ pair) yields **$S^-(1) = S^+(1) = 4 > 3N = 3$** while preserving the exact Ikeda identity $S^-(1)-S^+(1)=0$. Tier 2a is therefore strictly a **conditional** bound restricted to Slater-determinant / convex-mixture / $pn$-separable $^{71}\mathrm{Ga}$ states (or states satisfying $S^+(f)\le 3\int f^2\bar\rho_p\,dr$), while Tier 2b additionally requires complete $\mathrm{GT}^+$ Pauli blocking $S^+(f)=0$.

---

### 4. Certified Multi-Line Convex Duality Bounds: Unconditional vs. Conditional Tiers

Writing $\sigma_{\mathrm{gs}}^{\mathrm{BF}}[C] = \sum_j c_j (\langle K_{1,j}, C\rangle^2 + \langle K_{2,j}, C\rangle^2)$ subject to $\langle K_{\mathrm{EC}}, C\rangle = H_{\mathrm{EC}}^{\mathrm{exp}}$, choosing the unit-normalized dual direction $u_{a,j} = I_{a,j}^{\mathrm{2pF}}/\sqrt{\sigma_{\mathrm{ref}}}$ with $K_u(r) = \sum_j c_j(u_{1,j}K_{1,j}(r) + u_{2,j}K_{2,j}(r))$ gives, for any radial constraint kernel $w(r)$ and any $\mu,\nu\in\mathbb{R}$,
$$\sqrt{\sigma_{\mathrm{gs}}^{\mathrm{BF}}[C]} \ge \langle K_u, C\rangle = \mu H_{\mathrm{EC}}^{\mathrm{exp}} + \nu \!\int_0^\infty w(r)\,C(r)\,dr + \int_0^\infty \big(K_u(r) - \mu K_{\mathrm{EC}}(r) - \nu w(r)\big) C(r)\,dr.$$

1. **Unconditional all-nucleon bounds (Tiers 1a, 1b):**
   - *Tier 1b (box envelope $|C(r)|\le B_{\mathrm{QM}}(r)$ with 2pF $R_p=3.957\text{ fm}, R_n=4.157\text{ fm}$, $\nu=0$):* $\sqrt{\sigma_{\mathrm{gs}}^{\mathrm{BF}}} \ge \sup_\mu [\mu H_{\mathrm{EC}}^{\mathrm{exp}} - \int |K_u - \mu K_{\mathrm{EC}}|B_{\mathrm{QM}}\,dr]$, giving $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr})\ge 4.6473\times 10^{-45}\text{ cm}^2$ (drop $\le 12.01\%$) and $^{37}\mathrm{Ar}\ge 5.4420$ (drop $\le 13.89\%$). The single-node bang-bang primal extremizer $C^*(r)=B_{\mathrm{QM}}(r)\,\mathrm{sgn}(r-r_{\mathrm{sw}})$ ($r_{\mathrm{sw}}=3.8700\text{ fm}$) attains $4.647728$ vs. dual $4.647318$ (relative gap $8.81\times 10^{-5}$).
   - *Tier 1a (neutron-distribution-FREE):* Bounding $\int |f|\sqrt{\bar\rho_p\bar\rho_n}\,dr \le \sqrt{N_{\mathrm{Ga}}\int f^2\bar\rho_p\,dr}$ eliminates all neutron-shape assumptions, yielding $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr})\ge 4.5093$ (drop $\le 14.62\%$) and $^{37}\mathrm{Ar}\ge 5.2518$ (drop $\le 16.90\%$).
   - Crucially, as verified in Section 7 below, Tier 1b leaves only $0.09\sigma$ (GS) / $1.69\sigma$ ($(p,n)$) / $1.99\sigma$ ($(^3\mathrm{He},t)$) of residual anomaly, and Tier 1a leaves $0.86\sigma$ ($(p,n)$) / $1.38\sigma$ ($(^3\mathrm{He},t)$), so these unconditional bounds constrain non-factorization without ruling it out on their own.

2. **Conditional active $fpg$ valence-space bounds across radial models (Tier 3):**
   Restricting transitions to the $Z_{\mathrm{val}}=4$ valence protons ($^{71}\mathrm{Ge}$) and $N_{\mathrm{val}}=12$ valence neutrons ($^{71}\mathrm{Ga}$) above the $^{56}\mathrm{Ni}$ core replaces $B_{\mathrm{QM}}$ by $B_{\mathrm{val}}(r) = \frac{4}{\sqrt{3}}\sqrt{\bar\rho_p^{\mathrm{val}}(r)\bar\rho_n^{\mathrm{val}}(r)}$. Crucially, $B_{\mathrm{val}}$ depends on the radial shape of the valence densities:
   - *Tier 3a (proportional 2pF ansatz $\bar\rho_p^{\mathrm{val}}=\frac{4}{32}\bar\rho_p^{\mathrm{2pF}}, \bar\rho_n^{\mathrm{val}}=\frac{12}{40}\bar\rho_n^{\mathrm{2pF}}$):* gives drop $\le 2.38\%$ ($^{51}\mathrm{Cr}\ge 5.1558$, $^{37}\mathrm{Ar}\le 2.76\%$), which applies **only** to proportional densities, not arbitrary radial wave functions.
   - *Tier 3b / 3b' (harmonic-oscillator $fpg$ orbitals at $b=2.00, 2.05, 2.10\text{ fm}$, corresponding to $\hbar\omega\approx 9.4\text{–}10.4\text{ MeV}$ for $A=71$):* Because the $1p$ orbital has a radial node ($r=\sqrt{5/2}\,b$), it places significant probability both in the nuclear interior and in the extended tail, creating a larger radial variance $\mathrm{Var}(r^2)$ than core-averaged 2pF or nodeless $0f$/$0g$ orbitals and thereby relaxing the dual bound. With four protons in $1p$ and closed-$pf$ neutrons ($1p^6 0f^6$), the dual bound yields drop $\le \mathbf{2.82\%}$ ($b=2.00\text{ fm}$), $\mathbf{2.94\%}$ ($2.05\text{ fm}$), and $\mathbf{3.05\%}$ ($2.10\text{ fm}$) for $^{51}\mathrm{Cr}$ ($3.28\%\text{–}3.55\%$ for $^{37}\mathrm{Ar}$). Scanning all Pauli-allowed $(1p, 0f, 0g)$ occupancies ($n_p\le 4; n_n^{1p}\le 6, n_n^{0f}\le 6, n_n^{0g}\le 10$) shows the worst case occurs at $p=1p^4, n=1p^6 0g^6$, giving **drop $\le 2.88\%$ ($2.00\text{ fm}$), $3.00\%$ ($2.05\text{ fm}$), and $3.12\%$ ($2.10\text{ fm}$)** ($^{37}\mathrm{Ar}\le 3.35\%\text{–}3.62\%$).
   - *Tier 3c (Woods–Saxon $fpg$ radial orbitals):* Solving a standard Bohr–Mottelson Woods–Saxon + spin–orbit + Coulomb potential for $A=71$ ($V_0 = 51\pm 33(N-Z)/A\text{ MeV}, r_0=1.27\text{ fm}, a=0.67\text{ fm}$) yields realistic exponential tails ($\mathrm{rms}_{1p_{3/2}}=4.342\text{ fm}$ [$p$] / $4.445\text{ fm}$ [$n$]) and gives drop $\le \mathbf{3.16\%}$ ($^{51}\mathrm{Cr}\ge 5.1146$, $^{37}\mathrm{Ar}\le 3.67\%$) for $p=1p_{3/2}^4, n=1p_{3/2}^4 0f_{5/2}^6 1p_{1/2}^2$.
   - *Tier 3d–3f (further relaxing valence radial shapes):* Even allowing completely arbitrary valence subdensities bounded only by $0\le\bar\rho_p^{\mathrm{val}}\le\bar\rho_p^{\mathrm{2pF}}$ ($\int=4$) and $0\le\bar\rho_n^{\mathrm{val}}\le\bar\rho_n^{\mathrm{2pF}}$ ($\int=12$), a worst-case bimodal split ($f_{\mathrm{in}}^{(p)}=0.50, f_{\mathrm{in}}^{(n)}=0.20$) gives drop $\le 3.68\%$ ($^{37}\mathrm{Ar}\le 4.28\%$); fixing only proton $1p^4$ HO ($b=2.00\text{–}2.10\text{ fm}$) with *arbitrary* valence neutron radial shape ($N_{\mathrm{val}}=12$) gives drop $\le 3.81\%\text{–}4.12\%$ ($^{37}\mathrm{Ar}\le 4.43\%\text{–}4.79\%$); dropping even the 2pF envelope and imposing only $\int B_{\mathrm{val}}\le \frac{4}{\sqrt{3}}\sqrt{4\cdot 12}=16$ on $[0,R_{\mathrm{cut}}]$ gives drop $\le 4.46\%$ ($5.2\text{ fm}$), $\le 5.64\%$ ($6.0\text{ fm}$), and $\le 7.13\%$ ($7.0\text{ fm}$).

3. **Conditional forward $(p,n)$ charge-exchange bounds: PWIA vs. DWIA absorption-weighted (Tier 4):**
   Imposing $|\int_0^\infty w_{\mathrm{eff}}(r)\,C(r)\,dr| \le M_{\max}$ alongside $|C(r)|\le B_{\mathrm{QM}}(r)$ gives the exact convex dual bound
   $$\sqrt{\sigma_{\mathrm{gs}}^{\mathrm{BF}}[C]} \ge \sup_{\mu,\nu\in\mathbb{R}} \left[\mu H_{\mathrm{EC}}^{\mathrm{exp}} - |\nu|M_{\max} - \int_0^\infty \big|K_u(r) - \mu K_{\mathrm{EC}}(r) - \nu w_{\mathrm{eff}}(r)\big|\,B_{\mathrm{QM}}(r)\,dr\right].$$
   In **PWIA** ($w_{\mathrm{eff}}(r)\equiv 1$), $|\int C\,dr|\le 0.66$ ($2\sigma$) gives $\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr})\ge 5.1195$ (drop $\le 3.06\%$; $\le 1.76\%$ at $1\sigma$ $|M|\le 0.62$; $\le 3.60\%$ neutron-free). However, as analyzed in Section 5, hadronic interior absorption in $(p,n)$ scattering reweights the radial probe via $w_{\mathrm{eff}}(r) = w_{\mathrm{raw}}(r)/w_{\mathrm{IAS}}$, where $w_{\mathrm{raw}}(r)=\exp(-\alpha_{\mathrm{abs}}\rho_A(r)/\rho_A(0))$ and $w_{\mathrm{IAS}}$ normalizes against the IAS excess-neutron density $\bar\rho_n^{(^{71}\mathrm{Ga})}-\bar\rho_p^{(^{71}\mathrm{Ga})}$. Because $w_{\mathrm{eff}}(r)$ is surface-peaked rather than collinear with $1-\tilde{K}_{\mathrm{EC}}(r)\propto r^2$, a multi-node extremizer can push its bare matrix element $\int C\,dr$ up to $0.694\text{–}0.727$ while keeping $|\int w_{\mathrm{eff}} C\,dr|=0.66$. Solving the scaled LP and certifying strong primal–dual agreement (relative gap $5.4\times 10^{-6}\text{ to }1.4\times 10^{-5}$, EC constraint residual $<10^{-12}$) yields:
   - *Mild DWIA (10% interior attenuation, $\alpha_{\mathrm{abs}}=0.105$):* $^{51}\mathrm{Cr}\ge 5.1074$ (**drop $\le 3.29\%$**; $3.12\%$ at $1\sigma$; $3.23\%$ with 2pF-normalized weight; $4.37\%$ neutron-free), $^{37}\mathrm{Ar}\ge 6.0784$ (drop $\le 3.82\%$).
   - *Moderate DWIA (30% interior attenuation, $\alpha_{\mathrm{abs}}=0.357$):* $^{51}\mathrm{Cr}\ge 5.0934$ (**drop $\le 3.56\%$**; $3.50\%$ at $1\sigma$; $3.49\%$ with 2pF-normalized weight; $4.77\%$ neutron-free), $^{37}\mathrm{Ar}\ge 6.0591$ (drop $\le 4.13\%$).
   - *Realistic DWIA (70% interior attenuation, $\alpha_{\mathrm{abs}}=1.204$):* $^{51}\mathrm{Cr}\ge 5.0568$ (**drop $\le 4.25\%$**; $4.23\%$ at $1\sigma$; $4.18\%$ with 2pF-normalized weight; $5.52\%$ neutron-free), $^{37}\mathrm{Ar}\ge 6.0083$ (drop $\le 4.93\%$).
   - *Extreme DWIA (90% interior attenuation, $\alpha_{\mathrm{abs}}=2.303$):* $^{51}\mathrm{Cr}\ge 5.0035$ (**drop $\le 5.26\%$**; $5.19\%$ with 2pF-normalized weight; $6.59\%$ neutron-free), $^{37}\mathrm{Ar}\ge 5.9346$ (drop $\le 6.10\%$).
   Tier 4 is therefore explicitly **conditional** on the forward $(p,n)$ charge-exchange reaction model (IAS-normalized impulse/eikonal mapping, absence of large destructive tensor interference, and the radial absorption profile $w_{\mathrm{eff}}(r)$).

4. **Universal $L^1$ support-radius lower bound (arbitrary 1BC + 2BC local currents):**
   For any $C_{\mathrm{eff}}(r)$ supported on $[0, R_{\mathrm{cut}}]$ satisfying $\langle K_{\mathrm{EC}}, C_{\mathrm{eff}}\rangle = H_{\mathrm{EC}}^{\mathrm{exp}}$ and $\langle K_u, C_{\mathrm{eff}}\rangle \le \sqrt{\sigma_{\mathrm{target}}}$, LP duality ($L^1\leftrightarrow L^\infty$) gives
   $$\int_0^{R_{\mathrm{cut}}} |C_{\mathrm{eff}}(r)|\,dr \ge \sup_{t\in\mathbb{R}} \frac{t H_{\mathrm{EC}}^{\mathrm{exp}} - \sqrt{\sigma_{\mathrm{target}}}}{\max_{r\in[0,R_{\mathrm{cut}}]} |t K_{\mathrm{EC}}(r) - K_u(r)|}.$$
   For $\sigma_{\mathrm{target}} = 4.44\times 10^{-45}\text{ cm}^2$, this requires $\int_0^{5.2}|C_{\mathrm{eff}}|\,dr \ge 57.60$ ($99.1\times H_0$) and $\int_0^{6.0}|C_{\mathrm{eff}}|\,dr \ge 46.47$ ($79.9\times H_0$), ruling out perturbative short-range chiral two-body currents ($\int |C_{\mathrm{2BC}}|\,dr \lesssim 1$).

---

### 5. Kernel-Collinearity Decomposition and $(p,n)$ Self-Consistency

Writing $\Delta K(r) = \lambda_0(1-\tilde{K}_{\mathrm{EC}}(r)) + \delta_{\mathrm{rem}}(r)$ with $\lambda_0 \approx \Delta K_1(5.2\text{ fm})/(1-\tilde{K}_{\mathrm{EC}}(5.2\text{ fm})) \approx -0.098$ and $|\delta_{\mathrm{rem}}(r)| \lesssim 2\times 10^{-4}$ for $r\le 6\text{ fm}$ gives
$$\frac{I - I_{\mathrm{db}}}{I_{\mathrm{db}}} = \lambda_0\!\left(\frac{M_{\mathrm{GT}}}{H_0} - 1\right) + \frac{1}{H_0}\int_0^\infty \delta_{\mathrm{rem}}(r)\,C(r)\,dr.$$
Thus an $\sim 8\%$ amplitude drop forces $|M_{\mathrm{GT}}|/H_0 \approx 1.7\text{–}2.6$, inflating $B_{\mathrm{GT}}^{\mathrm{bare}}(\mathrm{gs}) = |M_{\mathrm{GT}}|^2/4$ to $0.2454$ (`DG`), $0.2836$ (`mDG`), and $0.5892$ (`mTG`).

In forward-angle $(p,n)$ scattering (Krofcheck *et al.*, reanalyzed by Haxton & Rule, arXiv:2501.03528), the normalization is fixed independently of EC via the Isobaric Analog State ($B_F=N-Z=9$), yielding $B_{\mathrm{GT}}^{(p,n)}(\mathrm{gs}) = 0.085\pm 0.007$ (updated $g_A$) and $0.079\pm 0.006$ (shell-model tensor-corrected), with an assigned $12\%$ systematic normalization uncertainty, i.e., $|M_{\mathrm{GT}}| \le 0.66$ at $2\sigma$. Under DWIA interior attenuation ($10\%\text{–}70\%$) with $w_{\mathrm{eff}}(r) = \exp(-\alpha_{\mathrm{abs}}\rho_A(r)/\rho_A(0))/w_{\mathrm{IAS}}$, broken lobe cancellation drives the apparent $B_{\mathrm{GT}}^{(p,n)}(\mathrm{gs}) = \frac{1}{4}|\int w_{\mathrm{eff}} C\,dr|^2$ of `DG`, `mDG`, and `mTG` to $1.57\text{–}87.8$, $2.82\text{–}118.4$, and $6.83\text{–}2475$. Conversely, if $(p,n)$ excited states were rescaled upward by $B_{\mathrm{GT}}^{\mathrm{bare}}(\mathrm{gs})/0.0864 = 2.84\times\text{–}6.82\times$ (the open caveat of arXiv:2512.20560), the $^{51}\mathrm{Cr}$ excited-state contribution jumps from $0.29$ to $0.82\text{–}1.98\times 10^{-45}\text{ cm}^2$, restoring total $\sigma(^{51}\mathrm{Cr})$ to $5.23, 5.44, 6.35\times 10^{-45}\text{ cm}^2$ and pushing the solar Ga rate to $72.56, 75.79, 96.66\text{ SNU}$.

---

### 6. Universal Dirac Energy-Scaling Law, Solar Neutrinos, and BEST-2 ($^{58}\mathrm{Co}$)

Substituting our leading Dirac kernel difference into the non-factorized amplitude ratio gives
$$\frac{\sigma_{\mathrm{gs}}^{\mathrm{BF}}(E_\nu)}{\sigma_{\mathrm{gs}}^{\mathrm{db}}(E_\nu)} \approx \left[1 - \Delta_{\mathrm{Cr}}\,\frac{\Phi(E_\nu)}{\Phi(E_{\mathrm{Cr}})}\right]^2, \qquad \Phi(E_\nu) = (E_e - E_{1s})\big(E_e + E_{1s} - 2V_{\mathrm{eff}}\big) + (E_\nu^2 - E_{\nu,1s}^2),$$
with $E_e = E_\nu - Q_{\mathrm{EC}}^{\mathrm{eff}} + m_e$, $Q_{\mathrm{EC}}^{\mathrm{eff}} = 232.533\text{ keV}$, $E_{1s} = 0.50000\text{ MeV}$, and $V_{\mathrm{eff}} = V_{\mathrm{DHFS}}(3\text{ fm}) = -12.070\text{ MeV}$. This reproduces full DHFS calculations for `mDG` to $\le 6\times 10^{-4}$ across $0.255\text{–}0.863\text{ MeV}$.

Integrating the full DHFS ratio $R_{\mathrm{gs}}(E_\nu)$ over solar spectra using the fluxes, survival probabilities, and excited-state shares of arXiv:2501.03528 and arXiv:2610.22219 Table II ($40.00\text{ [}pp\text{]} + 18.75\text{ [}^7\mathrm{Be}\text{]} + 1.55\text{ [}pep\text{]} + 3.00\text{ [CNO]} + 4.17\text{ [}^8\mathrm{B}\text{]} = 67.47^{+1.42}_{-1.11}\text{ SNU}$):
- $pp$ neutrinos ($\langle E_\nu\rangle = 328.6\text{ keV}$) have $\Phi(0.329)/\Phi(0.747) \approx 0.20$, giving $r_{pp} = 0.9666$ (`DG`), $0.9687$ (`mDG`), $0.9624$ (`mTG`)—only a **$3.1\%\text{–}3.8\%$** reduction.
- Total solar capture rates (IAS-normalized excited states) are $61.36\text{ SNU}$ (`DG`), $61.90\text{ SNU}$ (`mDG`), and $61.24\text{ SNU}$ (`mTG`)—only $+1.23\sigma\text{ to }+1.43\sigma$ below SAGE+GALLEX/GNO ($66.1\pm 3.1\text{ SNU}$), versus $+3.22\sigma$ for an energy-independent $18.3\%$ shift ($55.12\text{ SNU}$).
- At BEST-2 ($^{58}\mathrm{Co}$, $E_\nu = 1497\text{ keV}$, $98.8\%$, arXiv:2501.08127), $\Phi(1.497)/\Phi(0.7465) \approx 2.57$ yields a **$37.7\%\text{–}42.3\%$** ground-state suppression ($R_{\mathrm{gs}} = 0.5772, 0.6228, 0.6119$; total $R_{\mathrm{tot}} = 0.6744, 0.7096, 0.7012$ for $f_{\mathrm{gs}}=0.77$).

---

### 7. Residual Global Gallium Anomaly Significance (Unconditional vs. Conditional Tiers)

Propagating every tier's lower-bounded $^{51}\mathrm{Cr}$ and $^{37}\mathrm{Ar}$ cross sections into the full 6-experiment correlated covariance $\chi^2$ of arXiv:2507.13103 Table IV (baseline: $\bar{R}_{\mathrm{gs}}=0.881\,[3.80\sigma]$, $\bar{R}_{(p,n)}=0.834\,[5.44\sigma]$, $\bar{R}_{(^3\mathrm{He},t)}=0.812\,[4.59\sigma]$) yields the sharp contrast summarized below:
- **Unconditional all-nucleon bounds (no $(p,n)$ or structure restrictions):**
  - *Tier 1a (neutron-free, drop $\le 14.62\%$):* GS $\bar{R}=1.034$ ($0.95\sigma$ excess, no deficit) | $(p,n)$ $\bar{R}=0.970$ (**$0.86\sigma$**) | $(^3\mathrm{He},t)$ $\bar{R}=0.939$ (**$1.38\sigma$**).
  - *Tier 1b (2pF densities, drop $\le 12.01\%$):* GS $\bar{R}=1.003$ (**$0.09\sigma$**, no deficit) | $(p,n)$ $\bar{R}=0.943$ (**$1.69\sigma$**) | $(^3\mathrm{He},t)$ $\bar{R}=0.914$ (**$1.99\sigma$**).
- **Conditional tiers (explicit nuclear-structure or $(p,n)$ reaction assumptions):**
  - *Tier 2a (Slater det / convex mix / $pn$-separable $^{71}\mathrm{Ga}$, drop $\le 4.22\%$):* GS $2.45\sigma$ | $(p,n)$ **$4.14\sigma$** | $(^3\mathrm{He},t)$ **$3.71\sigma$**.
  - *Tier 3 (active $fpg$ valence space):* proportional 2pF ($2.38\%$): $3.04\sigma$ / **$4.71\sigma$** / **$4.10\sigma$**; HO $b=2.00\text{–}2.10\text{ fm}$ ($p=1p^4, n=1p^6 0f^6$, $2.82\%\text{–}3.05\%$): $2.82\text{–}2.90\sigma$ / **$4.50\text{–}4.57\sigma$** / **$3.96\text{–}4.01\sigma$**; HO $b=2.10\text{ fm}$ global $fpg$ max ($3.12\%$): $2.80\sigma$ / **$4.48\sigma$** / **$3.95\sigma$**; Woods–Saxon ($3.16\%$): $2.79\sigma$ / **$4.47\sigma$** / **$3.94\sigma$**; worst bimodal 2pF ($3.68\%$): $2.62\sigma$ / **$4.31\sigma$** / **$3.83\sigma$**; HO $p=1p^4$ with arbitrary valence neutrons ($4.12\%$ at $b=2.10\text{ fm}$): $2.48\sigma$ / **$4.17\sigma$** / **$3.73\sigma$**.
  - *Tier 4 (conditional $(p,n)$ reaction model $|\int w_{\mathrm{eff}} C\,dr|\le 0.66$):* PWIA 0% ($3.06\%$): $2.82\sigma$ / **$4.50\sigma$** / **$3.96\sigma$**; DWIA 10% ($3.29\%$): $2.75\sigma$ / **$4.43\sigma$** / **$3.91\sigma$**; DWIA 30% ($3.56\%$): $2.66\sigma$ / **$4.34\sigma$** / **$3.85\sigma$**; DWIA 70% ($4.25\%$): $2.44\sigma$ / **$4.13\sigma$** / **$3.71\sigma$**; extreme DWIA 90% ($5.26\%$): $2.11\sigma$ / $3.82\sigma$ / $3.49\sigma$; neutron-free + DWIA 70% ($5.52\%$): $2.03\sigma$ / $3.74\sigma$ / $3.43\sigma$.

## Verification

The standalone Python script `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network or disk I/O; exits `0` under `python3 -B -W error` in ~45 s) reproduces every number in this document and `CHANGES.md`:
1. Verifies $\|W_{\mathrm{Ga}}\|_{\mathrm{op}}=\sqrt{2/3}$, $\|W_{\mathrm{Ga}}\|_{\mathrm{op}}\sqrt{8}=4/\sqrt{3}$, free-neutron ($\sqrt{6}$) and $p_{3/2}\to p_{1/2}$ sharpness, plus the exact 2-nucleon ($1p+1n$) Fock-space counterexample demonstrating Tier 2a's scope ($S^-=S^+=3$ for a Slater determinant vs. $S^-=S^+=4>3N$ for the correlated $S=1,T=1$ pair).
2. Solves the self-consistent 11-orbital DHFS equations for $^{71}\mathrm{Ge}$ ($C_{\mathrm{ex}}=1.25$) and continuum Dirac equations ($\kappa=\pm 1$) for all $^{51}\mathrm{Cr}$, $^{37}\mathrm{Ar}$, solar, and $^{58}\mathrm{Co}$ energies; benchmarks $4\pi|\psi_{1s}|^2$, $\mathcal{F}$, `SG`/`DG`/`mDG`/`mTG`, and $L/K, M/K$ ratios against arXiv:2507.13103, 2512.20560, 2608.00120, and 2611.09788.
3. Computes pointwise quantum-bound violations $|C(r)|/B_{\mathrm{QM}}(r)$ for all models.
4. Evaluates all unconditional (Tiers 1a–1b') and conditional (Tiers 2a–2b, Tier 3a–3f including HO $b=2.00\text{–}2.10\text{ fm}$ with full Pauli-allowed occupancy scan, Woods–Saxon $fpg$ orbitals, bimodal 2pF subdensities, and arbitrary $R_{\mathrm{cut}}$ valence envelopes; Tier 4 PWIA and DWIA absorption-weighted 10%–90% with scaled LP primal–dual certification confirming EC feasibility residual $<10^{-12}$ and primal–dual gap $\le 1.4\times 10^{-5}$).
5. Computes universal $L^1$ support-radius lower bounds across $R_{\mathrm{cut}}\in[5.2,20.0]\text{ fm}$.
6. Evaluates PWIA and DWIA $(p,n)$ strengths and $L/K, M/K$ EC capture ratios (including `mTG`).
7. Verifies the universal Dirac energy-scaling law, integrates direct non-factorized solar neutrino rates (Cases 1 and 2), and evaluates BEST-2 $^{58}\mathrm{Co}$ predictions.
8. Propagates every unconditional and conditional lower bound into the arXiv:2507.13103 global gallium anomaly covariance $\chi^2$.
9. Verifies robustness against $C_{\mathrm{ex}}\in[1.0,1.5]$ ($1.2\times 10^{-4}$) and radial grid refinement ($N_u=1000$ vs. $700$, $6.7\times 10^{-5}$).

Stdout of `env -i PATH="$PATH" python3 -B -W error /workspace/submission/PC-000160/verify.py`:

```text
==============================================================================
PC-000160 VERIFICATION (REV #11515): FOCK-SPACE & CONDITIONAL BOUNDS IN 71Ga
==============================================================================

[1] WIGNER-ECKART SPECTRAL NORM, SHARPNESS & TIER 2a SCOPE COUNTEREXAMPLE
  Free neutron (1/2->1/2): ||W||_op*sqrt(4) = 2.4494897428 == sqrt(6) = 2.4494897428
  71Ga->71Ge   (3/2->1/2): ||W||_op = 0.8164965809 (sqrt(2/3)), ||W||_op*sqrt(8) = 2.3094010768 == 4/sqrt(3) = 2.3094010768
  Sharpness: single-particle |<p1/2 || sigma || p3/2>| = 4/sqrt(3) = 2.3094010768 (EXACT)
  Tier 2a 1p+1n check (f=1, 3N=3.0): Slater det |p1u,n2u> S^-=3.0, S^+=3.0 <= 3.0 | Correlated (S=1,T=1) S^-=4.0, S^+=4.0 > 3.0 (Ikeda S^--S^+=0.0 exact)

[2] SELF-CONSISTENT DHFS SOLVER (71Ge, C_ex=1.25) & BENCHMARKS
  DHFS converged in 32 iters (diff=9.85e-07), R_ch=4.0318 fm, V_DHFS(0)=-13.9941 MeV
  1s density 4pi|psi_1s|^2 [(m_e c/hbar)^3]: r=0: 0.0693 (ref 0.0692), r=5.20 fm: 0.0675 (ref 0.0674), avg: 0.0681 (ref 0.0681)
  51Cr (746.5 keV): F(0)=2.7912 (ref 2.786), F(5.205 fm)=2.6865
  Dirac cancellation at R_box=5.205 fm: 1-K_ec~=0.017527, dK1=-1.716056e-03, dK2=-1.608764e-03 (90.2% cancellation!)
  2pF reference (exact t1/2=11.465 d): sigma_Cr=5.2813 (ref 5.28), sigma_Ar=6.3200 (ref 6.32)
  Reproduction of 2512.20560 Table I & 2611.09788 Table I:
    SG : Cr= 5.25, Ar= 6.28, t1/2=11.512 d | M_GT=+0.5908, B_GT^bare=0.0873, int|C|=   0.591
    DG : Cr= 4.41, Ar= 5.11, t1/2=11.459 d | M_GT=-0.9907, B_GT^bare=0.2454, int|C|=  35.558
    mDG: Cr= 4.48, Ar= 5.22, t1/2=11.464 d | M_GT=-1.0651, B_GT^bare=0.2836, int|C|=  86.780
    mTG: Cr= 4.37, Ar= 5.08, t1/2=11.486 d | M_GT=-1.5352, B_GT^bare=0.5892, int|C|=1088.715

[3] POINTWISE QUANTUM-MECHANICAL BOUND VIOLATION (|C(r)| <= B_QM(r))
  2pF: int|C|=   0.588 (B_QM=82.32, excess=   0.000) | max_(r<=6)|C|/B_QM= 0.007 (r=2.78 fm) | max_(r<=10)|C|/B_QM=   0.01 (r=2.78 fm)
  SG : int|C|=   0.591 (B_QM=82.32, excess=   0.021) | max_(r<=6)|C|/B_QM= 0.017 (r=6.00 fm) | max_(r<=10)|C|/B_QM=   2.20 (r=10.00 fm)
  DG : int|C|=  35.558 (B_QM=82.32, excess=  15.331) | max_(r<=6)|C|/B_QM= 0.320 (r=2.22 fm) | max_(r<=10)|C|/B_QM= 321.60 (r=10.00 fm)
  mDG: int|C|=  86.780 (B_QM=82.32, excess=  21.403) | max_(r<=6)|C|/B_QM= 2.740 (r=1.87 fm) | max_(r<=10)|C|/B_QM=   2.74 (r=1.87 fm)
  mTG: int|C|=1088.715 (B_QM=82.32, excess=1008.049) | max_(r<=6)|C|/B_QM=44.585 (r=1.50 fm) | max_(r<=10)|C|/B_QM=  44.58 (r=1.50 fm)

[4] CERTIFIED NONLINEAR MULTI-LINE GLOBAL LOWER BOUNDS (AT t1/2=11.465 d)
  --- UNCONDITIONAL ALL-NUCLEON BOUNDS (no (p,n) or structure restrictions) ---
  Tier 1a: All-nucleon, neutron-dist-FREE            | Cr>=4.5093 (drop<=14.62%) | Ar>=5.2518 (drop<=16.90%)
  Tier 1b: All-nucleon (2pF Rp=3.957, Rn=4.157)      | Cr>=4.6473 (drop<=12.01%) | Ar>=5.4420 (drop<=13.89%)
  Tier 1b': All-nucleon extreme skin (0.50 fm)       | Cr>=4.6138 (drop<=12.64%) | Ar>=5.3956 (drop<=14.63%)
  Strong duality (Tier 1b): r_sw=3.8700 fm, dual=4.647318, primal=4.647728, gap=8.81e-05, B_GT^bare(bang)=0.2276
  EC nuisance (+-0.86%) on Tier 1b: Cr >= [4.6047, 4.6899] (max drop <= 12.81%)
  --- CONDITIONAL TIER 2 (Slater det / mixture / pn-separable 71Ga; NOT general deformed/HFB) ---
  Tier 2a: Slater det / convex mix / pn-sep 71Ga     | Cr>=5.0587 (drop<= 4.22%) | Ar>=6.0104 (drop<= 4.90%)
  Tier 2b: Pauli-blocked Ikeda (S^+(f)=0)            | Cr>=5.1756 (drop<= 2.00%) | Ar>=6.1727 (drop<= 2.33%)
  --- CONDITIONAL TIER 3 (Active fpg valence Zv=4, Nv=12 across radial models) ---
  Tier 3a: Proportional 2pF (4/32, 12/40 ansatz)     | Cr>=5.1558 (drop<= 2.38%) | Ar>=6.1454 (drop<= 2.76%)
  Tier 3b: HO b=2.00 fm (p=1p^4, n=1p^6 0f^6)        | Cr>=5.1322 (drop<= 2.82%) | Ar>=6.1126 (drop<= 3.28%)
  Tier 3b: HO b=2.05 fm (p=1p^4, n=1p^6 0f^6)        | Cr>=5.1261 (drop<= 2.94%) | Ar>=6.1041 (drop<= 3.42%)
  Tier 3b: HO b=2.10 fm (p=1p^4, n=1p^6 0f^6)        | Cr>=5.1200 (drop<= 3.05%) | Ar>=6.0956 (drop<= 3.55%)
  Tier 3b': HO b=2.00 fm max fpg (p=1p^4,n=1p^6g^6)  | Cr>=5.1291 (drop<= 2.88%) | Ar>=6.1082 (drop<= 3.35%)
  Tier 3b': HO b=2.05 fm max fpg (p=1p^4,n=1p^6g^6)  | Cr>=5.1230 (drop<= 3.00%) | Ar>=6.0997 (drop<= 3.49%)
  Tier 3b': HO b=2.10 fm max fpg (p=1p^4,n=1p^6g^6)  | Cr>=5.1168 (drop<= 3.12%) | Ar>=6.0911 (drop<= 3.62%)
  Tier 3c: Woods-Saxon fpg (p=1p3/2^4, n=pf^12)      | Cr>=5.1146 (drop<= 3.16%) | Ar>=6.0881 (drop<= 3.67%)
  Tier 3d: Worst bimodal subdensity inside 2pF       | Cr>=5.0870 (drop<= 3.68%) | Ar>=6.0497 (drop<= 4.28%)
  Tier 3e: HO b=2.00 p=1p^4, arb. n-val (Nv=12)      | Cr>=5.0799 (drop<= 3.81%) | Ar>=6.0400 (drop<= 4.43%)
  Tier 3e: HO b=2.10 p=1p^4, arb. n-val (Nv=12)      | Cr>=5.0638 (drop<= 4.12%) | Ar>=6.0176 (drop<= 4.79%)
  Tier 3f (arb. shapes, int B<=16 on [0,R]): R=5.2 fm: Cr>=5.0458 (4.46%), R=6.0: 4.9837 (5.64%), R=7.0: 4.9046 (7.13%)
  Woods-Saxon fpg orbital energies & RMS radii:
    WS 1p3/2: p E= -6.99 MeV (rms=4.342 fm) | n E=-10.96 MeV (rms=4.445 fm)
    WS 0f5/2: p E= -5.83 MeV (rms=4.238 fm) | n E= -9.86 MeV (rms=4.315 fm)
    WS 1p1/2: p E= -4.84 MeV (rms=4.377 fm) | n E= -9.14 MeV (rms=4.490 fm)
    WS 0g9/2: p E= -2.99 MeV (rms=4.766 fm) | n E= -6.21 MeV (rms=4.854 fm)
  --- CONDITIONAL TIER 4 (All-nucleon + (p,n) reaction model: PWIA & DWIA weighted) ---
  Tier 4b (2sig |int wC|<=0.66) PWIA (0% atten)      | Cr>=5.1195 (drop<= 3.06%) | Ar>=6.0943 (drop<= 3.57%) | gap=6.62e-06, M_bare=0.660
    -> 1sig (<=0.62): Cr drop<= 1.76% | alt w_2pf norm (<=0.66): Cr drop<= 3.06% | Tier 4c (n-FREE, <=0.66): Cr drop<= 3.60% (Ar<= 4.20%)
  Tier 4b (2sig |int wC|<=0.66) Mild DWIA (10% atten) | Cr>=5.1074 (drop<= 3.29%) | Ar>=6.0784 (drop<= 3.82%) | gap=5.40e-06, M_bare=0.694
    -> 1sig (<=0.62): Cr drop<= 3.12% | alt w_2pf norm (<=0.66): Cr drop<= 3.23% | Tier 4c (n-FREE, <=0.66): Cr drop<= 4.37% (Ar<= 5.08%)
  Tier 4b (2sig |int wC|<=0.66) Mod. DWIA (30% atten) | Cr>=5.0934 (drop<= 3.56%) | Ar>=6.0591 (drop<= 4.13%) | gap=6.30e-06, M_bare=0.703
    -> 1sig (<=0.62): Cr drop<= 3.50% | alt w_2pf norm (<=0.66): Cr drop<= 3.49% | Tier 4c (n-FREE, <=0.66): Cr drop<= 4.77% (Ar<= 5.53%)
  Tier 4b (2sig |int wC|<=0.66) Real. DWIA (70% atten) | Cr>=5.0568 (drop<= 4.25%) | Ar>=6.0083 (drop<= 4.93%) | gap=9.05e-06, M_bare=0.727
    -> 1sig (<=0.62): Cr drop<= 4.23% | alt w_2pf norm (<=0.66): Cr drop<= 4.18% | Tier 4c (n-FREE, <=0.66): Cr drop<= 5.52% (Ar<= 6.40%)
  Tier 4b (2sig |int wC|<=0.66) Extr. DWIA (90% atten) | Cr>=5.0035 (drop<= 5.26%) | Ar>=5.9346 (drop<= 6.10%) | gap=1.41e-05, M_bare=0.759
    -> 1sig (<=0.62): Cr drop<= 5.25% | alt w_2pf norm (<=0.66): Cr drop<= 5.19% | Tier 4c (n-FREE, <=0.66): Cr drop<= 6.59% (Ar<= 7.64%)

[5] UNIVERSAL L1 SUPPORT-RADIUS LOWER BOUND (ARBITRARY 1BC + 2BC CURRENTS)
  R_cut= 5.2 fm: min int|C|dr >=  57.60 ( 99.1x H0, central 4.44), >=  34.47 (1sig 4.77)
  R_cut= 6.0 fm: min int|C|dr >=  46.47 ( 79.9x H0, central 4.44), >=  27.76 (1sig 4.77)
  R_cut= 7.0 fm: min int|C|dr >=  35.98 ( 61.9x H0, central 4.44), >=  21.44 (1sig 4.77)
  R_cut= 8.0 fm: min int|C|dr >=  29.72 ( 51.1x H0, central 4.44), >=  17.68 (1sig 4.77)
  R_cut=10.0 fm: min int|C|dr >=  21.93 ( 37.7x H0, central 4.44), >=  12.98 (1sig 4.77)
  R_cut=12.0 fm: min int|C|dr >=  17.04 ( 29.3x H0, central 4.44), >=  10.03 (1sig 4.77)
  R_cut=15.0 fm: min int|C|dr >=  12.50 ( 21.5x H0, central 4.44), >=   7.30 (1sig 4.77)
  R_cut=20.0 fm: min int|C|dr >=   8.48 ( 14.6x H0, central 4.44), >=   4.88 (1sig 4.77)

[6] (p,n) NORMALIZATION SELF-CONSISTENCY (PWIA & DWIA) + EC CAPTURE RATIOS
  PWIA (0% atten)       : 2pF=0.0864, SG=0.0873, DG=  0.245, mDG=  0.284, mTG=     0.59
  Mild DWIA (10% atten) : 2pF=0.0824, SG=0.0887, DG=  1.570, mDG=  2.822, mTG=     6.83
  Mod. DWIA (30% atten) : 2pF=0.0735, SG=0.0928, DG=  9.554, mDG= 17.966, mTG=   137.47
  Real. DWIA (70% atten): 2pF=0.0506, SG=0.1126, DG= 87.814, mDG=118.360, mTG=  2474.97
  EC capture ratios (2608.00120 Table III + new mTG):
    2pF: L1/K=0.12015, L2/K=0.000967, L/K=0.12111, M/K=0.02140
    DG : L1/K=0.11976, L2/K=0.000997, L/K=0.12076, M/K=0.02133
    mDG: L1/K=0.11980, L2/K=0.000977, L/K=0.12078, M/K=0.02134
    mTG: L1/K=0.11978, L2/K=0.000907, L/K=0.12068, M/K=0.02132

[7] UNIVERSAL DIRAC ENERGY-SCALING LAW, SOLAR NEUTRINOS (2610.22219) & BEST-2
  Universal law Phi(E_nu) with V_eff=V_DHFS(3 fm)=-12.070 MeV, E_1s=0.50000 MeV:
    E_nu=0.2550 MeV: mDG=0.9902 (law 0.9901, err +0.0001) | DG=0.9896 | mTG=0.9891
    E_nu=0.3500 MeV: mDG=0.9624 (law 0.9619, err +0.0005) | DG=0.9600 | mTG=0.9546
    E_nu=0.3855 MeV: mDG=0.9520 (law 0.9514, err +0.0006) | DG=0.9486 | mTG=0.9421
    E_nu=0.7465 MeV: mDG=0.8445 (law 0.8445, err +0.0000) | DG=0.8293 | mTG=0.8246
    E_nu=0.8107 MeV: mDG=0.8253 (law 0.8256, err -0.0003) | DG=0.8077 | mTG=0.8050
    E_nu=0.8631 MeV: mDG=0.8097 (law 0.8102, err -0.0005) | DG=0.7900 | mTG=0.7892
    E_nu=1.4470 MeV: mDG=0.6373 (law 0.6415, err -0.0042) | DG=0.5937 | mTG=0.6250
    E_nu=1.4970 MeV: mDG=0.6228 (law 0.6274, err -0.0045) | DG=0.5772 | mTG=0.6119
    E_nu=1.7400 MeV: mDG=0.5535 (law 0.5598, err -0.0062) | DG=0.4983 | mTG=0.5501
  Solar Ga rates [SNU] vs SAGE+GALLEX/GNO (66.1 +- 3.1 SNU; ER26 baseline 67.47+1.42/-1.11):
    2pF: Case1(IAS-pn)=67.47 SNU (r_pp=1.0000, -0.42sig) | Case2(gs-pn, 1.00x): Solar=67.47 SNU, 51Cr_tot=5.57
    SG : Case1(IAS-pn)=67.41 SNU (r_pp=0.9997, -0.40sig) | Case2(gs-pn, 1.01x): Solar=67.47 SNU, 51Cr_tot=5.54
    DG : Case1(IAS-pn)=61.36 SNU (r_pp=0.9666, +1.39sig) | Case2(gs-pn, 2.84x): Solar=72.56 SNU, 51Cr_tot=5.23
    mDG: Case1(IAS-pn)=61.90 SNU (r_pp=0.9687, +1.23sig) | Case2(gs-pn, 3.28x): Solar=75.79 SNU, 51Cr_tot=5.44
    mTG: Case1(IAS-pn)=61.24 SNU (r_pp=0.9624, +1.43sig) | Case2(gs-pn, 6.82x): Solar=96.66 SNU, 51Cr_tot=6.35
    Flat-18.3%: 55.12 SNU (+3.22sig) [vs +1.23 to +1.43sig for direct DHFS non-fact!]
  BEST-2 (58Co 1497 keV, 98.8%): R_gs = 0.5772 (DG), 0.6228 (mDG), 0.6119 (mTG)

[8] RESIDUAL GLOBAL GALLIUM ANOMALY SIGNIFICANCE (2507.13103 COVARIANCE)
  Baseline DB (2507.13103)                  : GS=0.881 (3.80sig) | (p,n)=0.834 (5.44sig) | (3He,t)=0.812 (4.59sig)
  Tier 1a: All-nucleon, neutron-FREE        : GS=1.034 (0.95sig [R>1]) | (p,n)=0.970 (0.86sig) | (3He,t)=0.939 (1.38sig)
  Tier 1b: All-nucleon, 2pF (NO (p,n))      : GS=1.003 (0.09sig [R>1]) | (p,n)=0.943 (1.69sig) | (3He,t)=0.914 (1.99sig)
  Tier 2a: Slater det / mix / pn-sep 71Ga   : GS=0.920 (2.45sig) | (p,n)=0.869 (4.14sig) | (3He,t)=0.845 (3.71sig)
  Tier 3a: Proportional 2pF valence         : GS=0.903 (3.04sig) | (p,n)=0.854 (4.71sig) | (3He,t)=0.830 (4.10sig)
  Tier 3b: HO b=2.00 (p=1p^4, n=1p^6 0f^6)  : GS=0.907 (2.90sig) | (p,n)=0.857 (4.57sig) | (3He,t)=0.833 (4.01sig)
  Tier 3b: HO b=2.10 (p=1p^4, n=1p^6 0f^6)  : GS=0.909 (2.82sig) | (p,n)=0.859 (4.50sig) | (3He,t)=0.835 (3.96sig)
  Tier 3b': HO b=2.10 max fpg (n=1p^6 0g^6) : GS=0.910 (2.80sig) | (p,n)=0.860 (4.48sig) | (3He,t)=0.836 (3.95sig)
  Tier 3c: Woods-Saxon fpg (p=1p3/2^4)      : GS=0.910 (2.79sig) | (p,n)=0.860 (4.47sig) | (3He,t)=0.836 (3.94sig)
  Tier 3d: Worst bimodal 2pF valence        : GS=0.915 (2.62sig) | (p,n)=0.865 (4.31sig) | (3He,t)=0.840 (3.83sig)
  Tier 3e: HO b=2.10 p=1p^4, arb. n-val     : GS=0.919 (2.48sig) | (p,n)=0.869 (4.17sig) | (3He,t)=0.844 (3.73sig)
  Tier 4b: (p,n) 2sig PWIA (0% atten)       : GS=0.909 (2.82sig) | (p,n)=0.860 (4.50sig) | (3He,t)=0.835 (3.96sig)
  Tier 4b: (p,n) 2sig DWIA (10% atten)      : GS=0.912 (2.75sig) | (p,n)=0.861 (4.43sig) | (3He,t)=0.837 (3.91sig)
  Tier 4b: (p,n) 2sig DWIA (30% atten)      : GS=0.914 (2.66sig) | (p,n)=0.864 (4.34sig) | (3He,t)=0.839 (3.85sig)
  Tier 4b: (p,n) 2sig DWIA (70% atten)      : GS=0.921 (2.44sig) | (p,n)=0.870 (4.13sig) | (3He,t)=0.845 (3.71sig)
  Tier 4b: (p,n) 2sig DWIA (90% atten)      : GS=0.931 (2.11sig) | (p,n)=0.879 (3.82sig) | (3He,t)=0.853 (3.49sig)
  Tier 4c: n-FREE + DWIA 70% (2sig)         : GS=0.933 (2.03sig) | (p,n)=0.881 (3.74sig) | (3He,t)=0.856 (3.43sig)

[9] ROBUSTNESS CHECKS (C_ex IN [1.0, 1.5] & GRID CONVERGENCE)
  C_ex=1.00 (N_u=700): dK1(5.205 fm) = -1.715850e-03 (rel diff vs C_ex=1.25: 1.20e-04)
  C_ex=1.50 (N_u=700): dK1(5.205 fm) = -1.716263e-03 (rel diff vs C_ex=1.25: 1.21e-04)
  Grid refinement (N_u=1000 vs 700): dK1(5.205 fm) = -1.716172e-03 (rel diff: 6.74e-05)
  BEST-2 total ratios (f_gs=0.77): DG=0.6744, mDG=0.7096, mTG=0.7012

ALL ASSERTIONS PASSED in 44.58s.
```

## Sources

1. J. N. Abdurashitov *et al.* (SAGE Collaboration), *Measurement of the solar neutrino capture rate with gallium metal. III: Results for the 2002–2007 data-taking period*, *Phys. Rev. C* **80**, 015807 (2009), arXiv:0901.2200, DOI: `10.1103/PhysRevC.80.015807`, <https://arxiv.org/abs/0901.2200>
2. S. R. Elliott, V. N. Gavrin, W. C. Haxton, T. V. Ibragimova, and E. J. Rule, *The gallium neutrino absorption cross section and its uncertainty*, *Phys. Rev. C* **108**, 035502 (2023), arXiv:2303.13623, DOI: `10.1103/PhysRevC.108.035502`, <https://arxiv.org/abs/2303.13623>
3. E. B. Norman *et al.*, *On the half life of $^{71}\mathrm{Ge}$ and the Gallium Anomaly*, *Phys. Rev. C* **109**, 055501 (2024), arXiv:2401.15286, DOI: `10.1103/PhysRevC.109.055501`, <https://arxiv.org/abs/2401.15286>
4. W. C. Haxton and E. Rule, *The gallium solar neutrino capture cross section revisited*, *Phys. Lett. B* **861**, 139259 (2025), arXiv:2501.03528, DOI: `10.1016/j.physletb.2025.139259`, <https://arxiv.org/abs/2501.03528>
5. V. N. Gavrin, V. V. Gorbachev, T. V. Ibragimova, and V. A. Matveev, *Experiment BEST-2 with $^{58}\mathrm{Co}$ neutrino source*, arXiv:2501.08127 (2025), <https://arxiv.org/abs/2501.08127>
6. M. Cadeddu, N. Cargioli, G. Carotenuto, F. Dordei, L. Ferro, and C. Giunti, *Reassessing the gallium anomaly using self-consistent electron wave functions*, *Phys. Rev. D* **113**, 033006 (2026), arXiv:2507.13103, DOI: `10.1103/pz8g-zz1b`, <https://arxiv.org/abs/2507.13103>
7. M. Cadeddu, N. Cargioli, F. Dordei, L. Ferro, C. Giunti, and M. Pitzalis, *Possible solution to the gallium anomaly moving beyond the leptonic wave function factorization*, *Phys. Rev. Lett.* **137**, 131805 (2026), arXiv:2512.20560, DOI: `10.1103/5pvf-mcr1`, <https://arxiv.org/abs/2512.20560>
8. M. Cadeddu, N. Cargioli, M. Cau, F. Dordei, and L. Ferro, *Testing Lepton Wave Function Factorization in $^{71}\mathrm{Ge}$ Electron Capture*, *Atoms* **14**(12), 95 (2026), arXiv:2608.00120, DOI: `10.3390/atoms14120095`, <https://arxiv.org/abs/2608.00120>
9. S. R. Elliott and R. G. H. Robertson, *Gallium Anomaly and Solar Neutrinos*, arXiv:2610.22219 (2026), <https://arxiv.org/abs/2610.22219>
10. D. Castillo, D. Frycz, and J. Menéndez, *Possible Solution to the Gallium Anomaly? Nuclear Transition Densities*, arXiv:2611.09788 (2026), <https://arxiv.org/abs/2611.09788>
11. OpenRSI Physics Commons Issue `#11515` (`needs-changes`, 2026-12-28 — prior version revised here), <https://github.com/OpenRSI-Foundation/physics-commons/issues/11515>

## Comparison with known results

- **Earlier Physics Commons submissions:** Queried `OpenRSI-Foundation/physics-commons` via the GitHub API for `"[PC-160]"`, `"PC-160"`, and `"PC-000160"` on 2026-12-29. Only **Issue #11515** (our prior submission, opened 2026-12-28) exists for PC-160, with 0 other submissions. This revision directly addresses all three reviewer requests on #11515 (detailed in `CHANGES.md`): narrowing the headline and reporting Tier 1a/1b residual significances beside the claim; correcting the scopes of Tiers 2a and 3 (adding HO $b=2.00\text{–}2.10\text{ fm}$, Woods–Saxon, bimodal, and arbitrary-neutron Tier 3 bounds plus an exact Fock-space counterexample delimiting Tier 2a); and presenting Tier 4 as explicitly conditional on $(p,n)$ reaction modeling, recomputed with DWIA absorption-weighted constraints ($3.29\%\text{–}4.25\%$ across $10\%\text{–}70\%$ attenuation).
- **Comparison with Cadeddu *et al.* (*Phys. Rev. Lett.* **137**, 131805, 2026; arXiv:2512.20560):** They showed that nodal phenomenological transition densities (`DG`, `mDG`, `mTG`) reduce $\sigma_{\mathrm{gs}}(^{51}\mathrm{Cr})$ to $4.42, 4.50, 4.39\times 10^{-45}\text{ cm}^2$ at $t_{1/2}\approx 11.465\text{ d}$ while leaving microscopic viability and $(p,n)$ renormalization open. **What is new:** All three solutions directly violate the exact all-nucleon Fock-space bound $|C(r)|\le \frac{4}{\sqrt{3}}\sqrt{\bar\rho_p\bar\rho_n}$ (by $321.6\times$, $2.74\times$, and $44.6\times$), and we resolve their open $(p,n)$ caveat by showing their inflated bare $B_{\mathrm{GT}}^{\mathrm{bare}}(\mathrm{gs}) = 0.245\text{–}0.589$ contradicts IAS-normalized $(p,n)$ data (exploding to $1.57\text{–}2475$ under DWIA absorption) or, if used to renormalize $(p,n)$, destroys the anomaly resolution ($\sigma_{\mathrm{tot}}(^{51}\mathrm{Cr})=5.23\text{–}6.35\times 10^{-45}\text{ cm}^2$) and pushes solar Ga rates to $72.6\text{–}96.7\text{ SNU}$.
- **Comparison with Castillo, Frycz, and Menéndez (arXiv:2611.09788, Nov 2026):** They tested arXiv:2512.20560 with 9 NSM calculations in harmonic-oscillator $pf$/$fpg$ valence spaces ($\sigma_{\mathrm{gs}}^{\mathrm{BF}}(^{51}\mathrm{Cr})=5.26\pm 0.01$ vs. $5.21\times 10^{-45}\text{ cm}^2$), leaving *ab initio* many-body methods, non-HO radial bases, and two-body currents open. **What is new:** We derive certified all-nucleon Fock-space bounds (drop $\le 14.62\%$ neutron-free, $\le 12.01\%$ 2pF—constraining non-factorization and falsifying `DG`/`mDG`/`mTG` unconditionally, though leaving $0.09\sigma$ GS / $1.69\sigma$ $(p,n)$ / $1.99\sigma$ $(^3\mathrm{He},t)$ at Tier 1b) together with a complete suite of conditional bounds: Slater-determinant/$pn$-separable $^{71}\mathrm{Ga}$ ($\le 4.22\%$), active $fpg$ valence space across HO $b=2.00\text{–}2.10\text{ fm}$ ($\le 2.82\%\text{–}3.12\%$), Woods–Saxon ($\le 3.16\%$), and bimodal 2pF ($\le 3.68\%$), and forward $(p,n)$ charge-exchange constraints in both PWIA ($\le 3.06\%$) and DWIA absorption-weighted form ($\le 3.29\%\text{–}4.25\%$ for $10\%\text{–}70\%$ attenuation). We also exclude perturbative short-range chiral two-body currents via an $L^1$ support-radius theorem ($\int_0^{6\text{ fm}}|C_{\mathrm{eff}}|\,dr \ge 46.47$) and identify the $90.2\%$ Dirac Coulomb cancellation behind the extreme fine-tuning ($|\Delta K|\approx 1.7\times 10^{-3}$).
- **Comparison with Elliott and Robertson (arXiv:2610.22219, Oct 2026):** They obtained $67.47^{+1.42}_{-1.11}\text{ SNU}$ vs. $66.1\pm 3.1\text{ SNU}$ (ratio $0.980^{+0.050}_{-0.049}$) and argued this excludes arXiv:2512.20560 without evaluating energy-dependent non-factorized solar cross sections. **What is new:** Our universal Dirac energy-scaling law and direct DHFS solar-spectrum integration show $pp$ neutrinos are suppressed by only $3.1\%\text{–}3.8\%$, yielding $61.24\text{–}61.90\text{ SNU}$ ($+1.23\sigma\text{ to }+1.43\sigma$ vs. $+3.22\sigma$ for a flat shift); solar neutrinos alone do not rule out non-factorization, whereas BEST-2 ($^{58}\mathrm{Co}$, $1497\text{ keV}$) yields a sharp $37.7\%\text{–}42.3\%$ ground-state suppression.
- **Comparison with Cadeddu *et al.* (*Atoms* **14**, 95, 2026; arXiv:2608.00120):** We reproduce their non-factorized $L/K$ and $M/K$ EC ratios for `DG` and `mDG` and extend the calculation to `mTG` ($L/K=0.12068, M/K=0.02132$).
