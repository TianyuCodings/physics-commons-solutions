# [PC-196] Solution: Harmonic-resolved $\mathcal{W}_2, \mathcal{W}_3$ flow bounds, $1.8\text{--}3.2\sigma$ ($v_2\{4\}$) to $3.2\text{--}4.5\sigma$ ($v_2\{2\}$) non-conformal O+O excess, and audited identified-hadron model tests

## Result

Four quantitative results separate initial-state correlations, partonic transport, and QGP fluid dynamics across small-to-large collisions:

1. **Conformal $W_3$ Bounds & First RHIC-vs-LHC O+O Extraction:** Extending $W$ (`2411.19709`) to $n=3$ and $\Delta W_{32}\equiv W_3-W_2$ (`2411.19708`, `2611.05239`), we prove super-linearity $W_3^{\max}=1.2110$ ($>1$ for $\hat\gamma<1.962$), acoustic scaling $c_3/c_2=2.2940$ ($+1.96\%$ of $9/4$), and two-scale hydrodynamization ($\hat\gamma_{\rm hyd}^{(2)}=2.79$ vs $\hat\gamma_{\rm hyd}^{(3)}=15.63$ at $5\%$). Comparing STAR 200 GeV (`2510.19645`) with LHC 5.36 TeV O+O data (ALICE, CMS, ATLAS) over 0–30% using the full $4\times 4$ covariance (shared $8.5\%$ $E_T$-ratio + correlated systematics) yields a moderate excess over $W_2\le 1$: **1.8–3.2$\sigma$** for $v_2\{4\}$ ($1.844\pm 0.266\text{--}0.466$ Model A; 2.0–3.2$\sigma$ BLUE; $-0.39$ midrapidity-vs-FT0C caveat) and **3.2–4.5$\sigma$** for combined $v_2\{2\}$ ($1.74\pm 0.17\text{--}0.23$), with $\Delta W_{32}=+0.37\pm 0.17\text{--}0.34$.
2. **Finite-$T_c$ Freeze-Out $S_n(\Lambda_{\rm fo})$ & Reconciliation with `2411.19709`:** A 2+1D Boltzmann RTA solver with exact HotQCD Eq. (16) $e(T_c)=0.3486\text{ GeV/fm}^3$ (`1407.6387`) yields $S_2^{\rm part}(\Lambda_{\rm fo})\simeq\Lambda_{\rm fo}/(6+\Lambda_{\rm fo})$ ($|\Delta S_2|_{\max}=0.0012$) in $\Lambda_{\rm fo}\equiv(dE_\perp^0/d\eta)/(\pi e(T_c)R^3)$. A TVD 2+1D HotQCD hydro solver reconciles `2411.19709` Sec. III: continuous evolution to $\tau=3R$ (no $T_c$ freeze-out) matches Fig. 10a (L/R $=1.066$ vs $1.068$ in central O+O, $W_2^{\rm EoS,cont}=+0.236$ $\varepsilon_p$/$+0.198$ CF; negative peripherally), whereas $T_c$ freeze-out adds cross-term $+0.272$ ($W_2^{\rm EoS+fo}=+0.471$). Without freeze-out ($\eta_{\rm rat}=1$), 0–5% O+O gives $W_2^{\rm th}=+0.43$; decoupling ($\eta_{\rm rat}=5\times$–$\infty$) gives $+1.39$ to $+1.81$ (overshooting $\Delta W_{32}^E$ by $+1.9$–$+4.3\sigma$ in 1-component Gaussian RTA).
3. **Audited Identified-Hadron Tests (`2610.36237` & `ins2848254`):** On ALICE O+O $K_S^0,\Lambda,\phi$ (`2610.36237` Fig. 2 vector PDF; 22 marker-obscured stat bars swept over $0\le\sigma_{\rm stat}\le 0.00146$), the **fitted 8p Cooper–Frye blast-wave + fragmentation form (`Hydro-Frag`)** is rejected at **10.31–11.71$\sigma$ (u) / 10.95–12.37$\sigma$ (c)** vs equal-dof `Coal+Frag` ($p=0.60$–$0.83$, $\Delta\chi^2=+178$–$+228$). Measured $2.2$–$4.5$ GeV/$c$ ratios give $\langle v_2(\phi)/v_2(K_S^0)\rangle=0.973\pm 0.039$ / $1.073\pm 0.034$ and $\langle v_2(\phi)/v_2(\Lambda)\rangle=0.759\pm 0.031$ ($-7.8\sigma$) / $0.793\pm 0.026$ ($-7.9\sigma$). Exact HEPData `ins2848254` (`2411.09323`) favors `Coal+Frag` in $p$–Pb HM ($\Delta\chi^2=+270.9$; $+150.3$ no $\pi^\pm$) while exposing a $pp$ HM identifiability gap without $\phi$.
4. **$(\hat\gamma,\Lambda_{\rm fo})$ Phase Map:** 15 systems separate into Regimes I ($pp$ MB), II (HM $pp$/$p$–Pb/$d$/$^3$He+Au/RHIC O+O), III (LHC O+O/Ne+Ne/RHIC Au+Au), and IV (LHC Pb+Pb).

---

## Claim

improvement of the published record

## Which open part

PC-196 asks two intertwined questions (CMS `arXiv:1009.4122` §7; NSAC 2023 LRP §3.3 p. 27; ALICE `arXiv:2411.09323`):

1. **Partonic coalescence vs thermal/fragmentation models:** `2411.09323` saw $\sim 5\sigma$ baryon–meson splitting in HM $pp$/$p$–Pb without $\phi$, and `2610.36237` measured O+O $\phi,K_S^0,\Lambda$ $v_2(p_T)$ qualitatively. We provide an audited equal-dof test rejecting the fitted Cooper–Frye blast-wave + fragmentation form (`Hydro-Frag`) on O+O ($>10.3\sigma$), report model-independent $\phi/K_S^0$ and $\phi/\Lambda$ ratios, and audit `2411.09323` on official HEPData `ins2848254` Tables 1–10.
2. **Real O+O $\mathcal{W}_n$ test and finite-$T_c$ freeze-out:** Ambruş–Schlichting–Werthmann (`2411.19708`, `2411.19709`) proposed $\mathcal{W}$ for RHIC-vs-LHC O+O, validated it in conformal kinetic theory and continuous QCD-EoS hydro (Sec. III, Figs. 9–11, evolving to $\tau=3R$ without $T_c$ freeze-out), and applied it to Pb+Pb data (Fig. 8). We perform the first RHIC-vs-LHC O+O extraction of $(\mathcal{W}_2,\mathcal{W}_3,\Delta\mathcal{W}_{32})$, reconcile our HotQCD EoS shift with `2411.19709` Sec. III, and model the omitted $T_c$ decoupling scale $\Lambda_{\rm fo}$ in 2+1D kinetic theory.

---

## Derivation

### 1. Harmonic-Resolved Conformal Kinetic Theory: Super-Linear $\mathcal{W}_3$, Acoustic Damping, and Two-Scale Hydrodynamization

In 2+1D boost-invariant conformal kinetic theory (`arXiv:1905.05139`, `arXiv:2104.08179`, `arXiv:2211.14379`, `arXiv:2411.19708`), the transverse evolution of a massless plasma with specific shear viscosity $\eta/s$, effective degrees of freedom $\nu_{\rm eff} = 42.25$ ($a = \nu_{\rm eff}\pi^2/30 = 13.900$), initial transverse energy per rapidity $dE_\perp^0/d\eta$, and RMS radius $R^2 = \langle \mathbf{x}_\perp^2 \rangle$ depends solely on the dimensionless opacity
$$\hat{\gamma} = \frac{1}{5\,\eta/s}\left(\frac{R}{\pi a}\frac{dE_\perp^0}{d\eta}\right)^{1/4}.$$
Longitudinal work reduces the final transverse energy via $dE_\perp^{\rm fin}/d\eta = f_{\rm work}(\hat{\gamma})\,dE_\perp^0/d\eta$, while energy-weighted harmonics scale linearly as $v_n^E = \kappa_{n,n}(\hat{\gamma})\,\varepsilon_n$. Comparing identical nuclear species at two beam energies ($A, B$) cancels initial geometry in the logarithmic derivative (`arXiv:2411.19709` Eq. (17) & App. A), which we generalize to arbitrary harmonic $n$ and the normalization-free differential $\Delta\mathcal{W}_{32}$:
$$\mathcal{W}_n \equiv \frac{2}{k}\frac{\Delta\ln c_n\{2k\}}{\Delta\ln\langle dE_\perp/d\eta\rangle} \simeq \frac{d\ln\kappa_{n,n}(\hat{\gamma})/d\ln\hat{\gamma}}{1 + \frac{1}{4}\,d\ln f_{\rm work}(\hat{\gamma})/d\ln\hat{\gamma}}, \qquad \Delta\mathcal{W}_{32} \equiv \mathcal{W}_3 - \mathcal{W}_2 = \frac{4\,\Delta\ln(v_3/v_2)}{\Delta\ln\langle dE_\perp/d\eta\rangle}.$$

Using the event-by-event conformal RTA kinetic-theory and Müller–Israel–Stewart (MIS) hydrodynamic Padé representations of `arXiv:2611.05239` (and `arXiv:2411.19709`):
$$\kappa_{n,n}^{\rm KT}(\hat{\gamma}) = \frac{a_n\hat{\gamma} + b_n\hat{\gamma}^2}{1 + c_{n,1}\hat{\gamma} + c_{n,2}\hat{\gamma}^2}, \qquad (a_2,b_2,c_{2,1},c_{2,2}) = (0.201, 0.129, 0.892, 0.235), \quad (a_3,b_3,c_{3,1},c_{3,2}) = (0.0441, 0.0964, 0.833, 0.149),$$
we obtain three exact structural properties (`verify.py` Section 1):

1. **Low-Opacity Super-Linearity of $\mathcal{W}_3$:** Expanding $\ln\kappa_{n,n}(\hat{\gamma})$ at small $\hat{\gamma}$ gives $d\ln\kappa_{n,n}/d\ln\hat{\gamma} = 1 + (b_n/a_n - c_{n,1})\hat{\gamma} + \mathcal{O}(\hat{\gamma}^2)$. For $n=2$, $b_2/a_2 - c_{2,1} = -0.250 < 0$, ensuring $\mathcal{W}_2(\hat{\gamma}) \le 1$ monotonically. For $n=3$, single-hit transport suffers a $78\%$ radial phase-inversion cancellation ($a_3/a_2 = 0.2194$) because particles crossing the origin from triangular lobes invert their odd-harmonic phase $\cos(3(\phi+\pi)) = -\cos(3\phi)$. Two-scattering ($\mathcal{O}(\hat{\gamma}^2)$) isotropization lifts this cancellation, yielding $b_3/a_3 - c_{3,1} = +1.353 > 0$: **$\mathcal{W}_3(\hat{\gamma})$ exceeds $1.0$ throughout $0 < \hat{\gamma} < 1.962$**, peaking at $\mathcal{W}_3^{\max} = 1.2110$ ($\hat{\gamma} = 0.489$).
2. **Large-Opacity Acoustic Scaling:** As $\hat{\gamma}\to\infty$, $\kappa_{n,n}^{\rm KT}(\hat{\gamma}) \simeq \kappa_{n,n}^{\rm id}(1 - c_n/\hat{\gamma})$ with $\kappa_{2,2}^{\rm id}=0.5489, c_2=2.238$ and $\kappa_{3,3}^{\rm id}=0.6470, c_3=5.133$. The viscous damping ratio $c_3/c_2 = 2.2940$ matches conformal acoustic attenuation $(k_3/k_2)^2 = (3/2)^2 = 9/4$ to $+1.96\%$, fixing $\lim_{\hat{\gamma}\to\infty}(\mathcal{W}_3/\mathcal{W}_2) = 2.2940$ and $\Delta\mathcal{W}_{32} > 0$ at every finite opacity.
3. **Two-Scale Hydrodynamization Hierarchy:** Comparing $\kappa_{n,n}^{\rm KT}$ with MIS hydrodynamics (`arXiv:2611.05239`), elliptic flow reaches $10\%$ ($5\%$) fluid accuracy at $\hat{\gamma}_{\rm hyd}^{(2)} = 1.70$ ($2.79$, $\mathcal{W}_2=0.520$), whereas triangular flow requires $\hat{\gamma}_{\rm hyd}^{(3)} = 10.73$ ($15.63$).

### 2. Independent 2+1D Boltzmann RTA Solver & Non-Conformal Freeze-Out Factorization $S_n(\Lambda_{\rm fo})$

While `arXiv:2411.19708`–`2411.19709` explicitly left out hadronization and finite-$T_c$ decoupling (*"we did not even attempt to model hadronization in any of our simulation setups"*, `2411.19708` §II.D.2), we solve the momentum-integrated 2+1D boost-invariant relativistic Boltzmann equation directly for $F(\tau, \mathbf{x}_\perp, \phi_p, v_z) \equiv \int_0^\infty \frac{p^3\,dp}{(2\pi)^3} f$:
$$\left[\partial_\tau + \mathbf{v}_\perp\cdot\nabla_\perp - \frac{1}{\tau}\partial_{v_z}\!\big(v_z(1-v_z^2)\,\cdot\,\big) + \frac{1+v_z^2}{\tau}\right] F = -\frac{u^\tau - \mathbf{u}_\perp\cdot\mathbf{v}_\perp}{\tau_R(\tau, \mathbf{x}_\perp)}\big(F - F_{\rm eq}\big), \qquad F_{\rm eq} = \frac{\epsilon}{4\pi(u^\tau - \mathbf{u}_\perp\cdot\mathbf{v}_\perp)^4},$$
linearized around a smooth Gaussian (or Woods–Saxon) background with exact $\alpha \to 2\pi-\alpha$ symmetry, radial-origin reflection parity $\delta F_n(-r,\alpha)=(-1)^n\delta F_n(r,\alpha+\pi)$, and algebraic Landau matching. On `(Nr=32, Rmax=9.0, Na=32, Nz=12, tmax=4.8)`, spurious free-streaming anisotropy is $\kappa_2(0)=0.0028, \kappa_3(0)=0.0021$ ($f_{\rm work}(0)=1.0171$). Benchmarking against the published event-by-event `TRENTo`+PGCM ASW/AGW Padé fits across $\hat{\gamma} \in \{0.5, 1.0, 2.0, 4.0, 8.0\}$ gives exact relative differences of $+0.5\%, -0.2\%, -0.7\%, -0.2\%, +1.4\%$ for $f_{\rm work}$; $+3.5\%, +1.6\%, +0.1\%, -1.7\%, -4.2\%$ for $\kappa_{2,2}$; and $+13.6\%, +3.7\%, -1.3\%, -4.4\%, -8.4\%$ for $\kappa_{3,3}$ (where the $+13.6\%$ at $\hat{\gamma}=0.5$ converges to $+10.4\%$ on a `(48,9.0,48,16,5.0)` grid and reflects smooth-Gaussian vs lumpy `TRENTo` odd-harmonic profile geometry).

Introducing the QCD deconfinement scale $e(T_c=155\text{ MeV}) = 0.3486\text{ GeV/fm}^3$ (exact HotQCD Eq. (16), Section 3) defines a **second independent dimensionless control parameter**,
$$\Lambda_{\rm fo} \equiv \frac{dE_\perp^0 / d\eta}{\pi\,e(T_c)\,R^3}, \qquad \tilde{e}_{\rm fo} = \frac{1}{\Lambda_{\rm fo}},$$
which scales linearly with $dE_\perp^0/d\eta$. Modeling the hadronic crossover via a smooth switch $\mathcal{S}(\tilde{e}) = \eta_{\rm rat}^{-1} + (1 - \eta_{\rm rat}^{-1})\frac{1}{2}[1+\tanh((\tilde{e}-\tilde{e}_{\rm fo})/(0.30\,\tilde{e}_{\rm fo}))]$ parameterized by the hadronic-to-QGP viscosity jump $\eta_{\rm rat} \equiv (\eta/s)_{\rm had}/(\eta/s)_{\rm QGP}$ reveals an **approximate universal factorization** for pure partonic freeze-out ($\eta_{\rm rat}=\infty$):
$$\kappa_{2,2}(\hat{\gamma}, \Lambda_{\rm fo}) \simeq \kappa_{2,2}^{\rm conf}(\hat{\gamma})\,S_2(\Lambda_{\rm fo}), \qquad S_2^{\rm part}(\Lambda_{\rm fo}) \simeq \frac{\Lambda_{\rm fo}}{6.0 + \Lambda_{\rm fo}},$$
holding to $|S_2(2.0,\Lambda) - S_2(3.5,\Lambda)|_{\max} = 0.0012$ across $\Lambda_{\rm fo} \in [3, 20]$. Evaluated at the self-consistent 0–5% O+O Phase-Map endpoints ($\hat{\gamma}=2.49\to 3.37, \Lambda_{\rm fo}=8.59\to 24.01$, common denominator $\Delta\ln E_T^{\rm fin} = 1.0815$), the freeze-out shift scans monotonically with $\eta_{\rm rat} \in \{2\times, 3\times, 5\times, 10\times, \infty\}$: $\mathcal{W}_2^{\rm fo} = +0.325, +0.503, +0.692, +0.875, +1.111$ and $\mathcal{W}_3^{\rm fo} = +0.644, +1.023, +1.453, +1.906, +2.561$ (Woods–Saxon at $5\times$: $+0.668, +1.376$, within $3.5\%$ / $5.3\%$).

### 3. TVD 2+1D HotQCD Hydrodynamics & Quantitative Reconciliation with `arXiv:2411.19709` Sec. III (Figs. 9–11)

To isolate QCD equation-of-state softening $c_s^2(T) < 1/3$ AND resolve why Ambruş–Schlichting–Werthmann (`arXiv:2411.19709` Sec. III, Fig. 11) found non-conformal $\mathcal{W}$ *slightly lower* than conformal in 20–30% O+O while our isothermal-$T_c$-freeze-out HotQCD term gave $+0.36$ to $+0.57$, we implement a TVD-limited (minmod) conservative 2+1D linearized relativistic Euler solver using **Eq. (16) of HotQCD (`arXiv:1407.6387`) strictly as published** (no extra HRG term; reproducing Table I at $155\text{ MeV}$: $p/T^4=0.7306$ vs $0.726$, $e/T^4=4.6402$ vs $4.61$, $e(T_c)=0.3486\text{ GeV/fm}^3$, $c_s^2=0.1473$ vs $0.148$, softest minimum $0.1443$ at $147.4\text{ MeV}$; at $300\text{ MeV}$: $c_s^2=0.2823$ vs $0.282$). We run **both** boundary conditions side-by-side (`verify.py` Section 3):

1. **Continuous ideal hydro to fixed $\tau = 3 R$ (no $T_c$ freeze-out — directly matching `arXiv:2411.19708` §II.D.2 and `arXiv:2411.19709` Sec. III):**
   Computing the exact ASW stress-tensor anisotropy $\varepsilon_p = \int(T^{xx}-T^{yy})/\int(T^{xx}+T^{yy})$ (and Cooper–Frye $v_n^E$):
   - **0–5% O+O ($\Lambda_{\rm fo}=8.59\to 24.01$):** $\kappa_{\rm QCD}/\kappa_{\rm conf} = 0.7673 \to 0.8178$, giving ratio **$\text{LHC}/\text{RHIC} = 1.0659$**—agreeing to **$0.15\%$** with the ideal non-conformal O+O 0–10% ratio **`1.0675`** in `arXiv:2411.19709` Fig. 10a! This corresponds to a pure continuous EoS shift $\mathcal{W}_2^{\rm EoS,cont} = +0.236$ ($\varepsilon_p$) / $+0.198$ (CF) and $\mathcal{W}_3^{\rm EoS,cont} = +0.086$ (CF).
   - **30–40% O+O ($\Lambda_{\rm fo}=5.73\to 13.40$):** $\kappa_{\rm QCD}/\kappa_{\rm conf} = 0.7600 \to 0.7835$ ($\text{LHC}/\text{RHIC} = 1.0310$, $\mathcal{W}_2^{\rm EoS,cont} = +0.120$ $\varepsilon_p$ / $+0.066$ CF), tracking `2411.19709` Fig. 10a's drop toward $1.012$ (20–30%) and $1.007$ (30–40%).
   - **Peripheral O+O ($\Lambda_{\rm fo}=2.0\to 5.73$):** Because QCD $c_s^2(T)$ is *non-monotonic* around its softest point ($147.4\text{ MeV}$), $\kappa_{\rm QCD}/\kappa_{\rm conf}$ hits a minimum `0.7586` near $\Lambda_{\rm fo}=4$ and turns *up* at lower energy density (`0.7656` at $\Lambda=2$), causing $\text{LHC}/\text{RHIC} = 0.9926 < 1$ ($\mathcal{W}_2^{\rm EoS,cont} = -0.030$ $\varepsilon_p$ / $-0.156$ CF)—reproducing the exact sign flip below $1.0$ observed in `2411.19709` Fig. 10a for 40–80% O+O (`0.991` down to `0.951`)!
2. **Exact algebraic decomposition with isothermal $T_c$ freeze-out ($e_{\rm fo} = e(T_c)$):**
   Truncating both conformal and HotQCD fluids at $e(T_c)$ obeys the exact identity
   $$\ln\frac{\kappa_{\rm QCD}^{\rm fo}}{\kappa_{\rm conf}^{\rm cont}} = \underbrace{\ln\frac{\kappa_{\rm conf}^{\rm fo}}{\kappa_{\rm conf}^{\rm cont}}}_{\mathcal{W}^{\rm fo}\text{ (conformal }T_c\text{ fo)}} + \underbrace{\ln\frac{\kappa_{\rm QCD}^{\rm cont}}{\kappa_{\rm conf}^{\rm cont}}}_{\mathcal{W}^{\rm EoS,cont}\text{ (ASW-like)}} + \underbrace{\ln\frac{\kappa_{\rm QCD}^{\rm fo}/\kappa_{\rm QCD}^{\rm cont}}{\kappa_{\rm conf}^{\rm fo}/\kappa_{\rm conf}^{\rm cont}}}_{\mathcal{W}^{\rm EoS\times fo}\text{ (cross-term)}},$$
   so $\mathcal{W}_n^{\rm EoS+fo} \equiv \mathcal{W}_n^{\rm EoS,cont} + \mathcal{W}_n^{\rm EoS\times fo}$ does **not** double-count conformal freeze-out $\mathcal{W}_n^{\rm fo}$ when hard decoupling is present. In 0–5% O+O, $\mathcal{W}_2^{\rm EoS+fo} = +0.471 = +0.198 + 0.272$ and $\mathcal{W}_3^{\rm EoS+fo} = +0.403 = +0.086 + 0.317$; in 30–40% O+O, $+0.359 = +0.066 + 0.292$; in Au+Au$\to$Pb+Pb, $+0.570 = +0.274 + 0.296$. Physically, the $+0.27\text{--}+0.30$ cross-term arises because the softer QCD EoS accelerates more slowly, so cutting off expansion at $e(T_c)$ truncates a larger fraction of flow buildup in QCD than in conformal hydro at RHIC relative to LHC.
3. **Why `arXiv:2411.19709` Fig. 11 (20–30% O+O) finds non-conformal $\mathcal{W}$ *slightly lower* than conformal:**
   Three effects separate cleanly: (i) **Centrality:** `2411.19709` deliberately restricts Fig. 11 to **20–30% O+O**, where even its own ideal-hydro EoS ratio in Fig. 10a has fallen from `1.068` (0–10%) to `1.012` ($\Delta\mathcal{W}_2 \approx +0.04$); (ii) **No $T_c$ freeze-out:** because `2411.19709` evolves vHLLE continuously to $\tau=3R$ without hadronization or $T_c$ decoupling (`2411.19708` §II.D.2), both $\mathcal{W}_2^{\rm fo}$ and the $+0.27\text{--}+0.30$ EoS$\times$freeze-out cross-term are absent by construction; and (iii) **Finite-viscosity vHLLE dynamics:** at $\eta/s = 0.12$ ($\langle\hat{\gamma}\rangle \approx 3.6$), conformal MIS hydro suffers an unphysically steep low-opacity drop (turning negative for $\hat{\gamma}<0.33$, inflating $\mathcal{W}_{\rm conf-hyd}=0.541\pm 0.082 > \mathcal{W}_{\rm KT}=0.473\pm 0.101$), whereas ASW's non-conformal vHLLE setup (Steinheimer chiral EoS switched at $\tau_{\rm switch}=0.1R$ with $\Pi=0$) exhibits a flatter opacity dependence and weaker viscous suppression in low-opacity RHIC events (`2411.19708` Fig. 10b), pulling $\langle\kappa\rangle_{\rm LHC}/\langle\kappa\rangle_{\rm RHIC}$ below conformal even after ideal-ratio rescaling (`1.120` raw / `1.106` rescaled vs `1.171` conformal in Fig. 10a–b) and yielding $\mathcal{W}_{\rm nc-hyd}=0.368\pm 0.123$ at $\eta/s=0.12$ (and $0.154\pm 0.109$ vs $0.214\pm 0.061$ at $\eta/s=0.04$) in Fig. 11.

In addition, our 25,000-event $^{16}\text{O}+{}^{16}\text{O}$ MC-Glauber simulation ($R_{\rm WS}=2.608$ fm, $a=0.513$ fm, $w=0.5$ fm, `verify.py` Section 4) shows that increasing $\sigma_{\rm NN}$ from $42$ mb (RHIC) to $68$ mb (LHC) lowers $\varepsilon_2$ ($0.3479\to 0.3207$) and $\varepsilon_3$ ($0.3551\to 0.3277$) in 0–5% O+O by $\approx 7.8\%$, contributing a negative geometric shift $\mathcal{W}_2^{\rm geom}=-0.301, \mathcal{W}_3^{\rm geom}=-0.297$ ($\Delta\mathcal{W}_{32}^{\rm geom}=+0.005$).

### 4. Multi-Experiment O+O Extraction, $4\times 4$ Correlated Covariance, and Reconciled Energy-Flow Budget

All Section 5 experimental arrays carry explicit documented provenance: ALICE O+O $v_2\{2\}, v_2\{4\}, v_3\{2\}$ separate `(stat, sys)` from **official HEPData `ins2967353`** (`arXiv:2509.06428`, Tables `v22`, `v24`, `v32`); ATLAS O+O $v_2^{\rm sub}(p_T), v_3^{\rm 2PC}(p_T)$ and centrality-dependent harmonics from **official HEPData `ins2967110`** (`arXiv:2509.05171`, Figures `5a` and `6a`); CMS O+O dijet-subtracted harmonics from **official HEPData `ins3062822`** (`arXiv:2510.02580`, `Table 1`, bin-averaged); and STAR O+O 200 GeV harmonics from **vector PDF extraction** of `arXiv:2510.19645` Fig. 2 (no HEPData posted as of Dec 2026; $v_2\{4\}$ carries $9.44\%$ bin-correlated systematics plus statistical errors).

Matching LHC $p_T$ windows to STAR's $0.2\text{--}2.0$ GeV/$c$ acceptance via a $\pi+K+p$ Tsallis spectrum calibrated to ATLAS `arXiv:2606.20257` ($\langle p_T\rangle=0.630$ GeV, $f(p_T>0.27)=0.7587$ vs measured $0.753$) folded with ATLAS `ins2967110` Figure `5a` yields $C_2^{\rm AL/CM/AT}=1.0307/1.1418/1.3896$, $C_3=1.0567/1.2007/1.5652$, $c_{{\rm e\text{-}corr},2}(0.2\text{--}3.0)=1.3081$ (vs `1905.05139`'s $1.34$), and energy-weight ratios $c_{{\rm e\text{-}corr},2}^{L/R}=1.0703$, $c_{{\rm e\text{-}corr},3}^{L/R}=1.1077$. Using $E_T/N_{\rm ch}=1.12\pm 0.05$ GeV (LHC) and $0.92\pm 0.05$ GeV (RHIC) propagates a shared $8.5\%$ $E_T$-ratio scale error across all centrality bins:

- **Full $4\times 4$ covariance for 0–30% combined $\mathcal{W}_2\{4\}$:**
  - *Model A* (correlating total experimental uncertainty at $\rho_{\rm exp}$ plus shared $8.5\%$ $E_T$ error, positive IV weights): $\mathcal{W}_2\{4\} = 1.844 \pm 0.266$ (**$3.18\sigma$** at $\rho_{\rm exp}=0$), $\pm 0.379$ (**$2.23\sigma$** at $\rho_{\rm exp}=0.50$), and $\pm 0.466$ (**$1.81\sigma$** at $\rho_{\rm exp}=1.00$).
  - *Model B* (physical stat/sys separation — uncorrelated stat + bin-correlated ALICE $2.00\%$ and STAR $9.44\%$ sys at $\rho_{\rm sys}$ + shared $E_T$ error; exact positive-weight GLS/BLUE): $\mathcal{W}_2\{4\} = 1.842\pm 0.266$ (**$3.17\sigma$** at $\rho_{\rm sys}=0$), $1.832\pm 0.341$ (**$2.44\sigma$** at $0.50$), $1.822\pm 0.372$ (**$2.21\sigma$** at $0.75$), and $1.798\pm 0.398$ (**$2.01\sigma$** at $1.00$).
  - *Centrality-definition caveat (`2509.06428`):* Switching ALICE from FT0C to midrapidity multiplicity leaves $v_2\{2\}, v_3\{2\}$ unchanged but lowers $v_2\{4\}$ by $\sim 10\%$ ($\Delta\mathcal{W}_2\{4\}\approx -0.39$).
- **Corroborating 0–30% $\mathcal{W}_2\{2\}$ and $\Delta\mathcal{W}_{32}$:** Combined $\mathcal{W}_2\{2\} = 1.74 \pm 0.17\text{--}0.23$ exceeds $1.0$ by **$3.2\text{--}4.5\sigma$** across $\rho_{\rm exp}\in[0,1]$ (supported by nonflow-subtracted ATLAS$_{\rm sub}$ and CMS$_{\rm sub}$ across all centralities), while $\Delta\mathcal{W}_{32} = +0.37 \pm 0.17\text{--}0.34$ stays positive.
- **Reconciled model-dependent 0–5% O+O budget (common denominator $\Delta\ln E_T^{\rm fin}=1.0815$):**
  - *No freeze-out ($\eta_{\rm rat}=1\times$, strictly using continuous EoS $\mathcal{W}^{\rm EoS,cont}$):* $\mathcal{W}_2^{\rm th} = 0.531(\text{op}) + 0.198(\text{EoS,cont}) - 0.301(\text{geo}) = \mathbf{+0.428}$ (or $+0.466$ using $\varepsilon_p$), $\mathcal{W}_3^{\rm th} = +0.693$, $\Delta\mathcal{W}_{32}=+0.265$ — far below $1.0$, consistent with `2411.19709`!
  - *With hadronic decoupling ($\eta_{\rm rat}\in\{2\times, 3\times, 5\times, 10\times, \infty\}$, showing `[cont-EoS .. EoS+fo]` bracket):* $\mathcal{W}_2^{E,\rm th}$ rises across `[+0.75..+1.03]`, `[+0.93..+1.20]`, `[+1.12..+1.39]` ($\eta/s\in[0.12,0.20]$: $[+1.24,+1.51]$), `[+1.30..+1.58]`, and reaches the exact non-double-counted hard-decoupling limit **`+1.811`** at $\eta_{\rm rat}=\infty$ (matching energy-weighted 0–5% data: $1.83\pm 0.21$ ALICE, $1.73$ ATLAS$_{\rm sub}$, $1.54$ CMS$_{\rm sub}$). For large-system context, Pb+Pb 5.02 vs 2.76 TeV (`1512.06104`, `1602.01119`, `1603.04775`) yields $\mathcal{W}_2=0.51\pm 0.14, \mathcal{W}_3=0.72\pm 0.28$, while Pb+Pb 2.76 TeV vs Au+Au 200 GeV (`1509.06727`) gives $\mathcal{W}_2=0.99\pm 0.11$.
  - *Diagnosed $\Delta\mathcal{W}_{32}$ tension:* At $\eta_{\rm rat}=5\times, 10\times, \infty$, the 1-component Gaussian RTA model predicts $\Delta\mathcal{W}_{32}^{\rm th} = +1.071$ ($+1.90\sigma$ vs energy-weighted ALICE $\Delta\mathcal{W}_{32}^E = +0.53\pm 0.29$), $+1.341$ ($+2.84\sigma$), and $+1.760$ ($+4.31\sigma$). No single $\eta_{\rm rat}$ in this idealized smooth Gaussian model matches both $\mathcal{W}_2^E$ and $\Delta\mathcal{W}_{32}^E$ simultaneously, pointing to stronger $r^3 e^{-r^2}$ outer-corona truncation relative to fluctuating subnucleonic $^{16}\text{O}$ hot spots (already moving Gaussian$\to$Woods–Saxon lowers $\Delta\mathcal{W}_{32}^{\rm fo}$ from $+0.761$ to $+0.708$), nonlinear mode coupling, bulk viscosity near $T_c$, and multi-species hadronic afterburners.

### 5. Audited Identified-Hadron Parametric Model Tests (`arXiv:2610.36237` & Official HEPData `ins2848254`)

#### 5.1 Complete Data & Uncertainty Provenance
- **ALICE O+O $K_S^0, \Lambda, \phi$ $v_2(p_T)$ (`arXiv:2610.36237`, Oct 2026; no HEPData posted as of Dec 2026):** Extracted directly from the decompressed ROOT vector PDF stream of `Figures/fig2oo_v2_sqm_preliminary_v1_centestimtor.pdf` (`dy = 974.176 pt/v2`, exact box centers/half-heights and vertical error-bar endpoints for all 54 points, including the 32 visible statistical bars). For the 22 low-$p_T$ $K_S^0$ and $\Lambda$ points where ROOT omits vertical lines shorter than the marker radius, the exact clipping threshold measured from all visible $K_S^0/\Lambda$ error-bar inner gaps is **`R_CLIP_OO = 0.00146`** (`1.422 pt`), establishing the strict mathematical bound $0 \le \sigma_{\rm stat} \le 0.00146$. Rather than assuming an arbitrary constant, we sweep all 22 obscured points across the entire allowed interval $\sigma_{\rm stat}^{\rm obsc} \in \{0.00146\text{ (max/conservative)}, 0.00073\text{ (mid)}, 0.0\text{ (min/sys-only)}\}$.
- **ALICE *Nature Communications* 2026 (`arXiv:2411.09323`, $p$–Pb HM and $pp$ HM $\pi^\pm, K^\pm, p, K_S^0, \Lambda$):** Taken verbatim from the **exact official ALICE HEPData record `ins2848254` Tables 1–10** (57 points in $p$–Pb HM, 57 points in $pp$ HM, exact published `stat` and `sys` uncertainties, zero placeholder constants).

#### 5.2 Strictly Narrowed Parametric Rejection of `Hydro-Frag` vs Equal-Dof `Coal+Frag` on O+O
We test two specific equal-complexity (8-parameter) parametric forms on the 54-point ALICE O+O dataset (27 points each in 0–10% and 10–40%, uncorrelated and with inter-species systematic correlation $\rho=0.70$ reflecting Table 1's $0.5\text{--}5.7\%$ common PV + nonflow uncertainties):
1. **Fitted Cooper–Frye Blast-Wave + Power-Law Fragmentation Form (`Hydro-Frag`, 8p):**
   $$v_2^{\rm th}(p_T; m) = \frac{\int_0^1 r\,dr\int_0^{2\pi} d\phi_s\,(1+2s_2\cos 2\phi_s)\cos(2\phi_s)\,I_2\!\left(\frac{p_T\sinh\rho}{T_{\rm fo}}\right)K_1\!\left(\frac{m_T\cosh\rho}{T_{\rm fo}}\right)}{\int_0^1 r\,dr\int_0^{2\pi} d\phi_s\,(1+2s_2\cos 2\phi_s)\,I_0\!\left(\frac{p_T\sinh\rho}{T_{\rm fo}}\right)K_1\!\left(\frac{m_T\cosh\rho}{T_{\rm fo}}\right)}, \quad \rho=( \rho_0 + \rho_2\cos 2\phi_s)r,$$
   blended with a universal power-law hard spectrum $A(1+p_T/1.5)^{-n_H}$ carrying $v_2^{\rm frag}(p_T) = v_{2,f}e^{-\alpha_f p_T}$ via $v_2^{\rm HF} = f_{\rm th}(p_T;m)v_2^{\rm th} + (1-f_{\rm th})v_2^{\rm frag}$, fitted within physical kinetic freeze-out and hard-spectrum bounds ($T_{\rm fo}\in[80,220]\text{ MeV}$, $\rho_0\in[0.3,1.4]$, $n_H\in[2,10]$). Across the full mathematically allowed obscured-error bracket $\sigma_{\rm stat}^{\rm obsc} \in [0, 0.00146]$, this specific fitted `Hydro-Frag (8p)` form is excluded at:
   - **Conservative maximum-error bound ($\sigma_{\rm stat}^{\rm obsc} = 0.00146$):** $\chi^2/\text{ndf} = 97.81/19$ ($6.99\sigma$) in 0–10% and $109.76/19$ ($7.67\sigma$) in 10–40% uncorrelated; combined **$207.57/38$ ($10.31\sigma$ uncorr) / $223.96/38$ ($10.95\sigma$ corr $\rho=0.70$)**.
   - **Midpoint ($0.00073$) to sys-only ($0.0$):** combined **$11.15\text{--}11.71\sigma$ (uncorr) / $11.80\text{--}12.37\sigma$ (corr)**.
   - Adding two ad-hoc species hard-fraction distortions (`Hydro-Frag 10p`, $\pm 3\times$) still leaves $2.22\text{--}3.11\sigma$ (0–10%) and $3.95\text{--}6.03\sigma$ (10–40%) tension (and even unphysically widening $T_{\rm fo}\le 300\text{ MeV}, n_H\ge 1$ on `Hydro-Frag 8p` still leaves $9.24\sigma$ combined rejection at max stat).
   - **Scope limitation:** This $>10.3\sigma$ exclusion applies **strictly to the fitted universal Cooper–Frye blast-wave + power-law fragmentation parametric form** (and its 10p species-distorted extension), not to every conceivable non-coalescence or species-dependent freeze-out/fragmentation model outside this parametric family.
2. **Equal-Complexity Partonic Quark Coalescence + Fragmentation (`Coal+Frag`, 8p):** Using universal $v_2^q(k_q)$ in $k_q = (\sqrt{p_T^2+m_h^2}-m_h)/n_q$, exact nonlinear recombination $v_2^{(2)}=2v_q/(1+2v_q^2)$ and $v_2^{(3)}=(3v_q+3v_q^3)/(1+6v_q^2)$, and $p_T/(1.5\,n_q)$ fragmentation crossover gives an excellent fit across the ENTIRE error bracket: combined $\chi^2/\text{ndf} = 29.67/38$ ($p=0.83$ uncorr) / $30.32/38$ ($p=0.81$ corr) at conservative max stat to $34.59/38$ ($p=0.63$ uncorr) / $35.23/38$ ($p=0.60$ corr) at zero obscured stat, outperforming `Hydro-Frag (8p)` by **$\Delta\chi^2 = +177.90\text{--}+209.78$ (uncorr) / $+193.64\text{--}+227.95$ (corr)** on equal degrees of freedom.

#### 5.3 Model-Independent Intermediate-$p_T$ $\phi$ Ratios
Because hadronic $\sigma_{\phi\pi}$ cross-section uncertainties and $K^+K^-\leftrightarrow\phi$ regeneration prevent a model-independent constant upper bound on $v_2^{\rm had}(\phi)/v_2^{\rm had}(K_S^0)$, we avoid imposing any ad-hoc hadronic ratio bound and instead report the exact model-independent weighted averages over $2.2 < p_T < 4.5$ GeV/$c$ (using conservative $\sigma_{\rm stat}^{\rm obsc}=0.00146$):
- **Meson grouping:** $\langle v_2(\phi)/v_2(K_S^0)\rangle = 0.9729 \pm 0.0388$ ($-0.7\sigma$ from unity) in 0–10% and $1.0732 \pm 0.0343$ ($+2.1\sigma$) in 10–40%.
- **Equal-mass baryon–meson separation:** $\langle v_2(\phi)/v_2(\Lambda)\rangle = 0.7594 \pm 0.0309$ (**$-7.8\sigma$ below unity**) in 0–10% and $0.7927 \pm 0.0261$ (**$-7.9\sigma$ below unity**) in 10–40%.
Qualitatively, OZI suppression of $\phi$ hadronic cross sections (`Shor:1984ui`) and AMPT/hybrid transport studies (`arXiv:2303.06577`, `arXiv:2401.00913`) indicate minimal late-stage hadronic modification of intermediate-$p_T$ $v_2$ in small systems, complementing the direct parametric comparison above.

#### 5.4 Exact Official HEPData `ins2848254` Audit of `arXiv:2411.09323` ($p$–Pb HM & $pp$ HM)
Running multi-start equal-dof fits directly on official HEPData `ins2848254` Tables 1–10 (57 points each, $0.30 \le p_T \le 7.4$ GeV/$c$, where true low-$p_T$ $\sigma_{\rm stat}$ is $0.00012\text{--}0.00050$) strengthens both conclusions:
- **$p$–Pb HM:** `Coal+Frag` outperforms `Hydro-Frag` by **$\Delta\chi^2 = +270.93$** across all 5 species ($100.21/49 = 2.05$ vs $371.14/49 = 7.57$) and **$\Delta\chi^2 = +150.28$** after removing chiral-Goldstone/resonance-contaminated $\pi^\pm$ ($50.61/33 = 1.53$ vs $200.89/33 = 6.09$; for $p_T > 0.45$ GeV/$c$, $\chi^2/\text{ndf} = 25.48/32 = 0.80$ vs $125.51/32 = 3.92$, $\Delta\chi^2 = +100.03$).
- **$pp$ HM (no $\phi$):** Across the full HEPData range (where the lowest $p_T = 0.297$ GeV/$c$ $\pi^\pm$ point sits high at $v_2 = 0.02892\pm 0.00065$), neither simple 8-parameter form fits all 5 species well (`Hydro-Frag` $560.64/49$ vs `Coal+Frag` $597.53/49$, $\Delta\chi^2=-36.89$; for $p_T > 0.45$ GeV/$c$, `Coal+Frag` leads by $\Delta\chi^2 = +148.62$, $216.41/46$ vs $365.03/46$), and after excluding $\pi^\pm$ `Hydro-Frag` slightly outperforms universal `Coal+Frag` ($102.63/33 = 3.11$ vs $117.23/33 = 3.55$, $\Delta\chi^2 = -14.60$), pinpointing the mass–$n_q$ identifiability gap in the absence of $\phi$ and low-$p_T$ $\Lambda$ suppression relative to $p$ near $\hat{\gamma}\approx 1.5\text{--}1.8$.

### 6. Unified Two-Parameter $(\hat{\gamma}, \Lambda_{\rm fo})$ Collision-Condition Criteria

Solving the self-consistent work-loss fixed point for $(\hat{\gamma}, \Lambda_{\rm fo})$ ($\eta/s=0.16 \in [0.12,0.20]$, exact HotQCD $e(T_c)=0.3486\text{ GeV/fm}^3$) across 15 experimental systems yields four quantitatively bounded regimes:
- **Regime I ($\hat{\gamma}<1.3$):** $pp$ MB/LM ($\hat{\gamma}=1.22, \Lambda_{\rm fo}=13.6$) — initial-state CGC/nonflow (`2504.02359`, `2609.07847`, `2603.13217`), vanishing baryon–meson splitting (`2611.08327`).
- **Regime II ($1.3\le\hat{\gamma}<2.8$ or $\Lambda_{\rm fo}<9$):** HM $pp$ ($\hat{\gamma}=1.82, \Lambda_{\rm fo}=29.0$), $p$–Pb ($\hat{\gamma}=1.96\text{--}2.36, \Lambda_{\rm fo}=12.4\text{--}19.8$), RHIC $d$/$^3$He+Au ($\Lambda_{\rm fo}=5.3\text{--}5.5$), RHIC O+O 0–5% ($\hat{\gamma}=2.49, \Lambda_{\rm fo}=8.6$), and peripheral LHC O+O 30–40% ($\hat{\gamma}=2.46, \Lambda_{\rm fo}=13.4$) — non-hydrodynamic partonic kinetic plasma with significant freeze-out truncation at RHIC.
- **Regime III ($2.8\le\hat{\gamma}<8.0$ and $\Lambda_{\rm fo}\ge 9$, or $\Lambda_{\rm fo}<30$):** Central LHC O+O ($\hat{\gamma}=3.37, \Lambda_{\rm fo}=24.0$), Ne+Ne ($\hat{\gamma}=3.68, \Lambda_{\rm fo}=23.0$), and RHIC Au+Au ($\hat{\gamma}=6.19, \Lambda_{\rm fo}=10.6$) — elliptic-fluid / triangular-kinetic crossover.
- **Regime IV ($\hat{\gamma}\ge 8.0$ and $\Lambda_{\rm fo}\ge 30$):** Central LHC Pb+Pb 2.76–5.02 TeV ($\hat{\gamma}=8.34\text{--}8.92, \Lambda_{\rm fo}=31.9\text{--}40.1$) — full multi-harmonic QGP fluid.

**Scope and remaining open frontiers:** This work advances the published record on PC-196 rather than claiming final closure; direct $\phi$-meson $v_2(p_T)$ in $pp$/$p$–Pb, matched-centrality RHIC-vs-LHC O+O $v_n(p_T)$ with reduced correlated systematics, and full 3+1D non-conformal kinetic + afterburner calculations remain active open frontiers.

---

## Verification

The self-contained Python 3 script `verify.py` (stdlib, `numpy`, `scipy` only; zero network calls; runtime ~31s) independently executes and asserts all 7 computational pillars (24 strict `assert` statements, exiting `0`):
1. **Section 1:** Conformal RTA theorems ($\mathcal{W}_3^{\max}=1.2110$, $c_3/c_2=2.2940$, $\hat{\gamma}_{\rm hyd}^{(2,3)}$) and refined 2+1D Boltzmann RTA solver benchmarked against ASW/AGW Padé fits.
2. **Section 2:** Finite-$T_c$ freeze-out factorization $|S_2(2.0,\Lambda)-S_2(3.5,\Lambda)|_{\max}=0.0012$, Woods–Saxon profile check, 0–5% O+O $\eta_{\rm rat}$ scan, and $\eta/s \in [0.12, 0.20]$ sensitivity.
3. **Section 3:** Exact HotQCD Eq. (16) (`1407.6387`) verification vs Table I, and TVD-limited 2+1D conservative hydrodynamics comparing continuous evolution to $\tau=3R$ (reproducing `2411.19709` Fig. 10a) against isothermal $T_c$ freeze-out and printing the exact $\mathcal{W}_n^{\rm EoS+fo} = \mathcal{W}_n^{\rm EoS,cont} + \mathcal{W}_n^{\rm EoS\times fo}$ decomposition.
4. **Section 4:** 25,000-event $^{16}\text{O}+{}^{16}\text{O}$ MC-Glauber geometric shift ($\sigma_{\rm NN}=42$ vs $68$ mb).
5. **Section 5:** Window-matching & energy-weight integrals (`ins2967110`), multi-experiment O+O extraction (`ins2967353`, `ins3062822`, `ins2967110`, STAR `2510.19645`), full $4\times 4$ correlated covariance for 0–30% $\mathcal{W}_2\{4\}$ and $\mathcal{W}_2\{2\}$, and reconciled model-dependent budget.
6. **Section 6:** Audited O+O fits (`2610.36237` vector PDF, full bracket over $0\le\sigma_{\rm stat}^{\rm obsc}\le 0.00146$), model-independent $\phi/K_S^0$ and $\phi/\Lambda$ ratios, and exact official HEPData `ins2848254` Tables 1–10 audit of `2411.09323`.
7. **Section 7:** 15-system $(\hat{\gamma}, \Lambda_{\rm fo})$ Phase Map + 24 self-verification assertions.

### Exact Verbatim Output of `python3 verify.py`

```text
==============================================================================================
SECTION 1: CONFORMAL KINETIC THEORY (W_2, W_3, Delta W_32) & REFINED 2+1D BOLTZMANN SOLVER
==============================================================================================
  Low-opacity slope (b_n/a_n - c_n1): n=2: -0.250 (<0 => W2<=1), n=3: +1.353 (>0 => W3>1!)
  Single-hit odd-harmonic suppression: a3/a2 = 0.2194 (78% phase-inversion cancellation)
  Super-linear W_3 peak: W3_max = 1.2110 at ghat = 0.489; W_3 > 1 for 0 < ghat < 1.962
  Large-ghat viscous damping: k2_id=0.5489 (c2=2.238), k3_id=0.6470 (c3=5.133)
  Asymptotic acoustic ratio: c3/c2 = 2.2940 (exact conformal acoustic (3/2)^2 = 2.2500, diff +1.96%)
  Two-scale hydrodynamization thresholds (KT vs MIS hydro):
    10% agreement: ghat_hyd^(2) = 1.70 (W2=0.657), ghat_hyd^(3) = 10.73 (W3=0.400)
     5% agreement: ghat_hyd^(2) = 2.79 (W2=0.520), ghat_hyd^(3) = 15.63 (W3=0.298)

  Refined 2+1D Boltzmann RTA solver (Gaussian, Nr=32, Rmax=9.0, Na=32, Nz=12, tmax=4.8)
  vs published ASW/AGW event-by-event TRENTo+PGCM Padé fits (exact % deviations):
  ghat |  fw_2D fw_AGW   diff |  k2_2D k2_AGW   diff |  k3_2D k3_AGW   diff
   0.0 | 1.0171 1.0000  +1.7% | 0.0028 0.0000    --- | 0.0021 0.0000    ---
   0.5 | 0.9129 0.9083  +0.5% | 0.0913 0.0882  +3.5% | 0.0361 0.0317 +13.6%
   1.0 | 0.8363 0.8378  -0.2% | 0.1576 0.1551  +1.6% | 0.0735 0.0709  +3.7%
   2.0 | 0.7309 0.7357  -0.7% | 0.2467 0.2465  +0.1% | 0.1434 0.1452  -1.3%
   4.0 | 0.6103 0.6117  -0.2% | 0.3384 0.3444  -1.7% | 0.2446 0.2559  -4.4%
   8.0 | 0.4931 0.4863  +1.4% | 0.4077 0.4256  -4.2% | 0.3473 0.3792  -8.4%

==============================================================================================
SECTION 2: FINITE-T_c FREEZE-OUT TRUNCATION S_n(Lambda_fo) & VISCOSITY-JUMP SCAN
==============================================================================================
  (a) Universal factorization test for pure partonic freeze-out (eta_rat = inf):
  ghat Lam_fo | k2(inf) S2(inf) Lam/(6+L) | k3(inf) S3(inf)
   2.0    3.0 |  0.0785  0.3182    0.3333 |  0.0108  0.0752
   2.0    6.0 |  0.1231  0.4991    0.5000 |  0.0276  0.1925
   2.0   12.0 |  0.1648  0.6677    0.6667 |  0.0533  0.3713
   2.0   20.0 |  0.1891  0.7662    0.7692 |  0.0738  0.5148
   3.5    3.0 |  0.1023  0.3179    0.3333 |  0.0170  0.0759
   3.5    6.0 |  0.1608  0.4994    0.5000 |  0.0431  0.1925
   3.5   12.0 |  0.2152  0.6685    0.6667 |  0.0820  0.3663
   3.5   20.0 |  0.2470  0.7674    0.7692 |  0.1132  0.5056
  Factorization test |S_2(2.0, Lam) - S_2(3.5, Lam)|_max = 0.0012 (< 0.005)

  (b) Self-consistent 0-5% O+O freeze-out scan (eta/s=0.16: ghat=2.49->3.37, Lam_fo=8.59->24.01):
  eta_rat |  S2(R)  S2(L)   W2_fo |  S3(R)  S3(L)   W3_fo |  dW32_fo
       2x | 0.8500 0.9280  +0.325 | 0.7003 0.8335  +0.644 |   +0.320
       3x | 0.7802 0.8937  +0.503 | 0.5745 0.7574  +1.023 |   +0.520
       5x | 0.7137 0.8605  +0.692 | 0.4630 0.6858  +1.453 |   +0.761
      10x | 0.6561 0.8313  +0.875 | 0.3731 0.6246  +1.906 |   +1.031
      inf | 0.5906 0.7974  +1.111 | 0.2782 0.5558  +2.561 |   +1.450
  Profile check (self-consistent O+O 0-5%, 5x): Gaussian W2_fo=+0.692, W3_fo=+1.453; Woods-Saxon W2_fo=+0.668, W3_fo=+1.376
  eta/s=0.12 sensitivity (5x): ghat=3.39->4.60, Lam=9.34->26.37 => W2_fo=+0.627, W3_fo=+1.344, dW32_fo=+0.717
  eta/s=0.20 sensitivity (5x): ghat=1.97->2.65, Lam=8.12->22.49 => W2_fo=+0.737, W3_fo=+1.522, dW32_fo=+0.784

==============================================================================================
SECTION 3: TVD 2+1D HYDRO (EXACT HotQCD Eq. 16) — CONTINUOUS (2411.19709) vs T_c FREEZE-OUT
==============================================================================================
  Exact HotQCD Eq. (16) (arXiv:1407.6387, NO extra HRG term):
    T=155 MeV: p/T^4=0.7306 (Table I: 0.726), e/T^4=4.6402 (4.61), s/T^3=5.3708 (5.34)
               e(T_c)=0.3486 GeV/fm^3, c_s^2(T_c)=0.1473 (Table I: 0.148; softest min 0.1443 at 147.4 MeV)
    T=300 MeV: p/T^4=3.0819 (Table I: 3.072), c_s^2(300)=0.2823 (Table I: 0.282)

  Ideal-hydro QCD/conformal response ratios: Continuous (tau=3R, no fo, ASW setup) vs T_c freeze-out:
  System             Lam_fo | r2_cont(ep) r2_cont(CF) r2_fo(CF) | r3_cont(CF) r3_fo(CF)
  Periph O+O (Lam=2)   2.00 |      0.7656      0.7458    0.4886 |      0.6875    0.3486
  Soft-min (Lam=4)     4.00 |      0.7586      0.7223    0.5194 |      0.6618    0.3861
  RHIC O+O 30-40%      5.73 |      0.7600      0.7173    0.5375 |      0.6527    0.4053
  RHIC O+O 0-5%        8.59 |      0.7673      0.7187    0.5591 |      0.6471    0.4237
  RHIC Au+Au 0-5%     10.57 |      0.7737      0.7225    0.5708 |      0.6464    0.4313
  LHC O+O 30-40%      13.40 |      0.7835      0.7295    0.5888 |      0.6478    0.4465
  LHC O+O 0-5%        24.01 |      0.8178      0.7582    0.6350 |      0.6622    0.4725
  LHC Pb+Pb 2.76      31.88 |      0.8385      0.7772    0.6643 |      0.6751    0.4856

  Exact algebraic decomposition W_n^(EoS+fo) = W_n^(EoS,cont) + W_n^(EoS x fo):
  Pair                   | L/R(ep) W2_cont(ep) W2_cont(CF) W2_EoS+fo  cross2 | W3_cont W3_EoS+fo  cross3
  O+O 0-5% (8.6->24.0)   |  1.0659      +0.236      +0.198    +0.471  +0.272 |  +0.086    +0.403  +0.317
  O+O 30-40% (5.7->13.4) |  1.0310      +0.120      +0.066    +0.359  +0.292 |  -0.030    +0.381  +0.410
  Periph O+O (2.0->5.7)  |  0.9926      -0.030      -0.156    +0.381  +0.537 |  -0.208    +0.603  +0.810
  Au+Au->Pb+Pb 2.76      |  1.0837      +0.302      +0.274    +0.570  +0.296 |  +0.163    +0.446  +0.283
  Comparison with arXiv:2411.19709 Sec. III (no T_c freeze-out, evolved to tau=3R):
    - Ideal 0-5% O+O continuous L/R(eps_p) = 1.0659 (matches 2411.19709 Fig. 10a 0-10% ideal O+O: 1.0675 to 0.15%!)
    - Ideal peripheral O+O (Lam 2->5.7) flips below 1: L/R(eps_p) = 0.9926 (matches 2411.19709 Fig. 10a 40-80% sign flip!)
    - Coupling HotQCD EoS to isothermal T_c freeze-out adds cross-term W2^(EoS x fo) = +0.272 (0-5%) / +0.292 (30-40%)
    - In 2411.19709 Fig. 11 (20-30% O+O, eta/s=0.12, no T_c freeze-out), ideal EoS offset is near zero (~1.012) while weaker
      non-conformal viscous damping at low-opacity RHIC pulls non-conformal W (0.368+/-0.123) below conformal hydro (0.541+/-0.082).

==============================================================================================
SECTION 4: MC-GLAUBER O+O GEOMETRIC SHIFT (RHIC 42 mb vs LHC 68 mb)
==============================================================================================
    Cent | e2(42) e2(68)  W2_geo | e3(42) e3(68)  W3_geo |  dW32_g |  R42  R68
    0-5% | 0.3479 0.3207  -0.301 | 0.3551 0.3277  -0.297 |  +0.005 | 1.95 2.04
   5-10% | 0.3920 0.3516  -0.401 | 0.3695 0.3481  -0.221 |  +0.180 | 1.90 2.01
  10-20% | 0.4201 0.3870  -0.303 | 0.3932 0.3635  -0.290 |  +0.014 | 1.81 1.94
  20-30% | 0.4747 0.4381  -0.296 | 0.4019 0.3780  -0.226 |  +0.070 | 1.71 1.84
  30-40% | 0.5022 0.4794  -0.172 | 0.3986 0.3713  -0.262 |  -0.090 | 1.59 1.72

==============================================================================================
SECTION 5: MULTI-EXPERIMENT EXTRACTION, CORRELATED COVARIANCE & RECONCILED BUDGET
==============================================================================================
  pT-window matching factors to STAR (0.2-2.0 GeV/c): v2(AL/CM/AT)=1.0307/1.1418/1.3896; v3=1.0567/1.2007/1.5652
  Energy-weight c_{e-corr,2}(0.2-3.0)=1.3081 (vs KWW 1905.05139: 1.34); L/R(0.2-2.0): c2=1.0703, c3=1.1077
  Fiducial fraction check: f_L(pT>0.27)=0.7587 (ATLAS 2606.20257 meas 0.753), f_R(0.2-2.0)=0.7936
  Data provenance: ALICE HEPData ins2967353 (stat+sys), CMS ins3062822, ATLAS ins2967110, STAR 2510.19645 Fig. 2.

    Cent | dlnET |    W2{2} AL  CMSs  ATLs |    W2{4} AL |    W3{2} AL  CMSs  ATLs |     dW32 AL   CMSs   ATLs
    0-5% | 1.081 |  1.58+-0.21  1.29  1.48 |  1.93+-0.44 |  1.98+-0.27  1.80  2.02 | +0.40+-0.29  +0.51  +0.54
   5-10% | 1.104 |  1.66+-0.22  1.42  1.64 |  1.71+-0.41 |  2.03+-0.30  1.81  2.11 | +0.36+-0.31  +0.39  +0.47
  10-20% | 1.088 |  1.81+-0.24  1.57  1.84 |  1.85+-0.49 |  2.16+-0.37  1.93  2.22 | +0.35+-0.38  +0.35  +0.37
  20-30% | 1.058 |  2.06+-0.28  1.74  2.11 |  1.95+-0.60 |  2.42+-0.47  1.95  2.43 | +0.36+-0.49  +0.21  +0.32
  30-40% | 1.018 |  2.39+-0.33  1.88  2.44 |     ---     |  2.67+-0.62  2.07  2.80 | +0.28+-0.64  +0.19  +0.36
  40-50% | 0.969 |  2.84+-0.40  1.96  2.82 |     ---     |  2.61+-0.79  1.73  2.81 | -0.23+-0.81  -0.23  -0.01

  0-30% COMBINED W2{4} COVARIANCE ANALYSIS (4 centrality bins: 0-5%, 5-10%, 10-20%, 20-30%):
    Model A — Correlate TOTAL experimental uncertainty (rho_exp) + shared 8.5% E_T-ratio error (IV-weighted):
      rho_exp = 0.00: W2{4} = 1.844 +/- 0.266 (3.18 sigma above 1.0)
      rho_exp = 0.25: W2{4} = 1.844 +/- 0.328 (2.58 sigma above 1.0)
      rho_exp = 0.50: W2{4} = 1.844 +/- 0.379 (2.23 sigma above 1.0)
      rho_exp = 0.75: W2{4} = 1.844 +/- 0.425 (1.99 sigma above 1.0)
      rho_exp = 1.00: W2{4} = 1.844 +/- 0.466 (1.81 sigma above 1.0)
    Model B — Physical stat/sys split (uncorr stat + corr ALICE sys & STAR sys at rho_sys + shared 8.5% E_T):
      rho_sys = 0.00: BLUE = 1.842 +/- 0.266 (3.17s, min_w=+0.14) | IV-wt = 1.844 +/- 0.266 (3.18s)
      rho_sys = 0.25: BLUE = 1.838 +/- 0.306 (2.74s, min_w=+0.13) | IV-wt = 1.844 +/- 0.306 (2.76s)
      rho_sys = 0.50: BLUE = 1.832 +/- 0.341 (2.44s, min_w=+0.11) | IV-wt = 1.844 +/- 0.342 (2.47s)
      rho_sys = 0.75: BLUE = 1.822 +/- 0.372 (2.21s, min_w=+0.08) | IV-wt = 1.844 +/- 0.375 (2.25s)
      rho_sys = 1.00: BLUE = 1.798 +/- 0.398 (2.01s, min_w=+0.04) | IV-wt = 1.844 +/- 0.404 (2.09s)
    ALICE centrality-definition caveat (arXiv:2509.06428: midrapidity vs FT0C lowers v2{4} by ~10% => dW2{4} ~ -0.39)
  0-30% combined W2{2} (ALICE vs STAR, IV-wt): 1.74 +/- 0.17 (rho=0: 4.5s) | +/- 0.20 (rho=0.5: 3.7s) | +/- 0.23 (rho=1.0: 3.2s)
  0-30% combined dW32  (ALICE vs STAR, IV-wt): +0.37 +/- 0.17 (rho=0) | +/- 0.27 (rho=0.5) | +/- 0.34 (rho=1.0)

  RECONCILED MODEL-DEPENDENT ENERGY-FLOW BUDGET FOR 0-5% O+O (RHIC 200 GeV -> LHC 5.36 TeV):
    Inputs: eta/s=0.16 (ghat=2.49->3.37, Lam_fo=8.59->24.01), HotQCD Eq.(16) e(T_c)=0.3486 GeV/fm^3,
            common dln(dET/deta)=1.0815, Gaussian RTA switch width 0.30*e_fo, MC-Glauber w=0.5 fm.
    Fixed terms: op=(+0.531, +0.904), geo=(-0.301, -0.297),
                 EoS_cont=(+0.198, +0.086) [no T_c fo] vs EoS+fo=(+0.471, +0.403) [with T_c fo cross-term].
    eta_rat |  W2_fo W2(cont) W2(EoS+fo) |  W3_fo W3(cont) W3(EoS+fo) | dW32(EoS+fo)     vs AL
     1x(no) | +0.000   +0.428        --- | +0.000   +0.693        --- |       +0.265    -0.92s
         2x | +0.325   +0.753     +1.025 | +0.644   +1.338     +1.655 |       +0.630    +0.35s
         3x | +0.503   +0.930     +1.203 | +1.023   +1.716     +2.033 |       +0.830    +1.05s
         5x | +0.692   +1.120     +1.392 | +1.453   +2.146     +2.463 |       +1.071    +1.90s
        10x | +0.875   +1.303     +1.575 | +1.906   +2.599     +2.916 |       +1.341    +2.84s
        inf | +1.111   +1.538     +1.811 | +2.561   +3.254     +3.571 |       +1.760    +4.31s
    EXP (E-wt 0-5%): W2^E = 1.83+/-0.21 (AL), 1.73 (AT), 1.54 (CM)
                     W3^E = 2.36+/-0.27 (AL), 2.40 (AT), 2.18 (CM)
                     dW32^E = +0.53+/-0.29 (AL), +0.67 (AT), +0.64 (CM)
    Sensitivity eta/s=0.12 (5x, EoS+fo): W2_th=+1.24, W3_th=+2.23, dW32_th=+1.00
    Sensitivity eta/s=0.20 (5x, EoS+fo): W2_th=+1.51, W3_th=+2.62, dW32_th=+1.11
  Large-system benchmark:
    Pb+Pb 5.02 vs 2.76 TeV (0-50%): W2=0.51+/-0.14, W3=0.72+/-0.28, dW32=+0.21+/-0.26
    Pb+Pb 2.76 TeV vs Au+Au 200 GeV: W2=0.99+/-0.11

==============================================================================================
SECTION 6: AUDITED IDENTIFIED-HADRON MODEL TESTS (2610.36237 VECTOR PDF & HEPData ins2848254)
==============================================================================================
  (a) ALICE O+O (arXiv:2610.36237 Fig. 2 ROOT vector PDF; 22 marker-obscured K0s/Lambda stat
      bars bounded strictly by 0 <= stat <= 0.00146). Rejection applies specifically to the
      fitted parametric Cooper-Frye blast-wave + power-law fragmentation form (Hydro-Frag):
    [Obscured stat fill: max=0.00146]
      O+O 0-10%  [uncorr    ]: HF(8p)= 97.81/19 ( 6.99s) | HF(10p)=32.48/17 (2.22s) | Coal(8p)=10.25/19 (p=0.95) | dChi2=+87.57
      O+O 0-10%  [corr(0.70)]: HF(8p)=100.82/19 ( 7.17s) | HF(10p)=32.10/17 (2.18s) | Coal(8p)=10.48/19 (p=0.94) | dChi2=+90.34
      O+O 10-40% [uncorr    ]: HF(8p)=109.76/19 ( 7.67s) | HF(10p)=50.22/17 (3.95s) | Coal(8p)=19.42/19 (p=0.43) | dChi2=+90.33
      O+O 10-40% [corr(0.70)]: HF(8p)=123.14/19 ( 8.37s) | HF(10p)=56.80/17 (4.49s) | Coal(8p)=19.83/19 (p=0.40) | dChi2=+103.30
      COMBINED (38 dof): HF(8p)=207.57 (10.31s u) / 223.96 (10.95s c) | Coal(8p)=29.67 (p=0.83 u) / 30.32 (p=0.81 c) | dChi2=+177.90 (u) / +193.64 (c)
    [Obscured stat fill: mid=0.00073]
      O+O 0-10%  [uncorr    ]: HF(8p)=104.34/19 ( 7.37s) | HF(10p)=37.69/17 (2.78s) | Coal(8p)=11.76/19 (p=0.90) | dChi2=+92.58
      O+O 0-10%  [corr(0.70)]: HF(8p)=108.12/19 ( 7.58s) | HF(10p)=37.36/17 (2.75s) | Coal(8p)=12.24/19 (p=0.87) | dChi2=+95.88
      O+O 10-40% [uncorr    ]: HF(8p)=124.96/19 ( 8.46s) | HF(10p)=62.51/17 (4.93s) | Coal(8p)=20.88/19 (p=0.34) | dChi2=+104.08
      O+O 10-40% [corr(0.70)]: HF(8p)=138.75/19 ( 9.14s) | HF(10p)=69.52/17 (5.44s) | Coal(8p)=20.99/19 (p=0.34) | dChi2=+117.76
      COMBINED (38 dof): HF(8p)=229.29 (11.15s u) / 246.87 (11.80s c) | Coal(8p)=32.63 (p=0.72 u) / 33.24 (p=0.69 c) | dChi2=+196.66 (u) / +213.63 (c)
    [Obscured stat fill: min=0.00000]
      O+O 0-10%  [uncorr    ]: HF(8p)=108.49/19 ( 7.60s) | HF(10p)=41.00/17 (3.11s) | Coal(8p)=12.87/19 (p=0.85) | dChi2=+95.62
      O+O 0-10%  [corr(0.70)]: HF(8p)=113.34/19 ( 7.86s) | HF(10p)=41.02/17 (3.11s) | Coal(8p)=13.57/19 (p=0.81) | dChi2=+99.76
      O+O 10-40% [uncorr    ]: HF(8p)=135.88/19 ( 9.00s) | HF(10p)=71.63/17 (5.59s) | Coal(8p)=21.72/19 (p=0.30) | dChi2=+114.16
      O+O 10-40% [corr(0.70)]: HF(8p)=149.84/19 ( 9.65s) | HF(10p)=78.08/17 (6.03s) | Coal(8p)=21.65/19 (p=0.30) | dChi2=+128.18
      COMBINED (38 dof): HF(8p)=244.38 (11.71s u) / 263.17 (12.37s c) | Coal(8p)=34.59 (p=0.63 u) / 35.23 (p=0.60 c) | dChi2=+209.78 (u) / +227.95 (c)

  (b) Model-independent intermediate-pT (2.2 < pT < 4.5 GeV/c) phi ratios:
    O+O 0-10%  <v2(phi)/v2(K0s   )>_(2.2-4.5) = 0.9729 +/- 0.0388 (vs unity: -0.7 sigma)
    O+O 0-10%  <v2(phi)/v2(Lambda)>_(2.2-4.5) = 0.7594 +/- 0.0309 (vs unity: -7.8 sigma)
    O+O 10-40% <v2(phi)/v2(K0s   )>_(2.2-4.5) = 1.0732 +/- 0.0343 (vs unity: +2.1 sigma)
    O+O 10-40% <v2(phi)/v2(Lambda)>_(2.2-4.5) = 0.7927 +/- 0.0261 (vs unity: -7.9 sigma)

  (c) Audit of ALICE Nat. Commun. 2026 (arXiv:2411.09323) using EXACT OFFICIAL HEPData ins2848254 Tables 1-10:
    [full pT (HEPData)]
      p-Pb HM  | ALL 5 (pi,K,K0s,p,Lam) (N=57, ndf=49): HF=371.14 ( 7.57) | Coal=100.21 ( 2.05) | dChi2=+270.93
      p-Pb HM  | NO pi (K,K0s,p,Lam)    (N=41, ndf=33): HF=200.89 ( 6.09) | Coal= 50.61 ( 1.53) | dChi2=+150.28
      pp HM    | ALL 5 (pi,K,K0s,p,Lam) (N=57, ndf=49): HF=560.64 (11.44) | Coal=597.53 (12.19) | dChi2= -36.89
      pp HM    | NO pi (K,K0s,p,Lam)    (N=41, ndf=33): HF=102.63 ( 3.11) | Coal=117.23 ( 3.55) | dChi2= -14.60
    [pT > 0.45 GeV/c]
      p-Pb HM  | ALL 5 (pi,K,K0s,p,Lam) (N=55, ndf=47): HF=249.76 ( 5.31) | Coal= 59.53 ( 1.27) | dChi2=+190.23
      p-Pb HM  | NO pi (K,K0s,p,Lam)    (N=40, ndf=32): HF=125.51 ( 3.92) | Coal= 25.48 ( 0.80) | dChi2=+100.03
      pp HM    | ALL 5 (pi,K,K0s,p,Lam) (N=54, ndf=46): HF=365.03 ( 7.94) | Coal=216.41 ( 4.70) | dChi2=+148.62
      pp HM    | NO pi (K,K0s,p,Lam)    (N=39, ndf=31): HF= 92.32 ( 2.98) | Coal=111.88 ( 3.61) | dChi2= -19.56

==============================================================================================
SECTION 7: UNIFIED TWO-PARAMETER (ghat, Lambda_fo) COLLISION-CONDITION PHASE MAP
==============================================================================================
  (Canonical eta/s=0.16; sensitivity [0.12, 0.20]; exact HotQCD Eq.(16) e(T_c)=0.3486 GeV/fm^3)
  System                 | dN/deta  dET_f R(fm) |  ghat  [0.20..0.12] | Lam_fo    S2 | Regime
  pp MB/LM 13 TeV        |     7.0    7.4  0.85 |  1.22 [0.96.. 1.65] |   13.6  0.69 | I (CGC/nonflow)
  pp IM (15<=N<25)       |    13.0   14.3  0.95 |  1.49 [1.18.. 2.02] |   19.5  0.76 | II (Partonic kinetic)
  pp HM (<Nch>~35)       |    24.0   27.6  1.05 |  1.82 [1.44.. 2.47] |   29.0  0.83 | II (Partonic kinetic)
  p-Pb HM (<Nch>~35)     |    24.0   27.6  1.40 |  1.96 [1.55.. 2.67] |   12.4  0.67 | II (Partonic kinetic)
  p-Pb 0-5% 5.02 TeV     |    45.0   51.8  1.50 |  2.36 [1.86.. 3.21] |   19.8  0.77 | II (Partonic kinetic)
  d+Au 0-5% 200 GeV      |    20.8   20.3  1.65 |  1.89 [1.49.. 2.57] |    5.5  0.48 | II (Partonic kinetic)
  3He+Au 0-5% 200 GeV    |    26.3   26.7  1.85 |  2.09 [1.65.. 2.85] |    5.3  0.47 | II (Partonic kinetic)
  O+O 30-40% 200 GeV     |    20.5   18.9  1.59 |  1.84 [1.45.. 2.49] |    5.7  0.49 | II (Partonic kinetic)
  O+O 0-5% 200 GeV       |    52.9   48.7  1.95 |  2.49 [1.97.. 3.39] |    8.6  0.59 | II (Partonic kinetic)
  O+O 30-40% 5.36 TeV    |    46.7   52.3  1.72 |  2.46 [1.94.. 3.34] |   13.4  0.69 | II (Partonic kinetic)
  O+O 0-5% 5.36 TeV      |   128.2  143.6  2.04 |  3.37 [2.65.. 4.60] |   24.0  0.80 | III (v2-fluid / v3-kin)
  Ne+Ne 0-5% 5.36 TeV    |   160.0  180.0  2.25 |  3.68 [2.89.. 5.02] |   23.0  0.79 | III (v2-fluid / v3-kin)
  Au+Au 0-5% 200 GeV     |   687.4  599.0  4.60 |  6.19 [4.85.. 8.48] |   10.6  0.64 | III (v2-fluid / v3-kin)
  Pb+Pb 0-5% 2.76 TeV    |  1601.0 1737.0  4.70 |  8.34 [6.53..11.44] |   31.9  0.84 | IV (Multi-harm QGP fluid)
  Pb+Pb 0-5% 5.02 TeV    |  1943.0 2200.0  4.75 |  8.92 [6.98..12.25] |   40.1  0.87 | IV (Multi-harm QGP fluid)

==============================================================================================
ALL 24 VERIFICATION ASSERTIONS PASSED! Total runtime: 30.03s
==============================================================================================
```

---

## Sources

Primary sources directly opened and verified (including official HEPData records):

1. A. Shor, PRL **54**, 1122 (1985), DOI `10.1103/PhysRevLett.54.1122`
2. CMS Collab., JHEP **09** (2010) 091, `arXiv:1009.4122`
3. HotQCD Collab. (A. Bazavov et al.), PRD **90**, 094503 (2014), `arXiv:1407.6387`
4. PHENIX Collab. (A. Adare et al.), PRC **93**, 024901 (2016), `arXiv:1509.06727`
5. ALICE Collab., PRL **116**, 222302 (2016), `arXiv:1512.06104`
6. ALICE Collab., PRL **116**, 132302 (2016), `arXiv:1602.01119`
7. ALICE Collab., PLB **762**, 376 (2016), `arXiv:1603.04775`
8. A. Kurkela, U. A. Wiedemann, B. Wu, EPJC **79**, 965 (2019), `arXiv:1905.05139`
9. A. Kurkela, A. Mazeliauskas, R. Törnkvist, JHEP **11** (2021) 216, `arXiv:2104.08179`
10. V. E. Ambruş, S. Schlichting, C. Werthmann, PRD **107**, 094013 (2023), `arXiv:2211.14379`
11. DOE/NSF NSAC, *2023 Long Range Plan for Nuclear Science* (§3.3 p. 27), <https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf>
12. S. Tang et al., Nucl. Sci. Tech. **35**, 32 (2024), `arXiv:2303.06577`
13. Y. Wang, W. Zhao, H. Song, PRC **113**, 024901 (2026), `arXiv:2401.00913`
14. ALICE Collab., *Nat. Commun.* **17**, 2585 (2026), DOI `10.1038/s41467-025-67795-1`, `arXiv:2411.09323`, HEPData `ins2848254` (<https://www.hepdata.net/record/ins2848254>, Tables 1–10)
15. V. E. Ambruş, S. Schlichting, C. Werthmann, PRD **111**, 054024 (2025), `arXiv:2411.19708`
16. V. E. Ambruş, S. Schlichting, C. Werthmann, PRD **111**, 054025 (2025), `arXiv:2411.19709`
17. ALICE Collab., `arXiv:2504.02359`
18. ATLAS Collab., PRC **113**, 045205 (2026), `arXiv:2509.05171`, HEPData `ins2967110` (<https://www.hepdata.net/record/ins2967110>)
19. V. Nugara, N. Borghini, V. Greco, S. Plumari, `arXiv:2509.05495`
20. ALICE Collab., PRL **137**, 082301 (2026), `arXiv:2509.06428`, HEPData `ins2967353` (<https://www.hepdata.net/record/ins2967353>)
21. CMS Collab., PRL **137** (2026), `arXiv:2510.02580`, HEPData `ins3062822` (<https://www.hepdata.net/record/ins3062822>)
22. STAR Collab., `arXiv:2510.19645`
23. S. F. Taghavi, M. Tabatabaee Mehr, `arXiv:2512.05009`
24. ALICE Collab., `arXiv:2603.13217`
25. ATLAS Collab., `arXiv:2606.20257`
26. O. Soloveva, `arXiv:2609.05703`
27. O. Garcia-Montero, `arXiv:2609.07847`
28. ALICE Collab., `arXiv:2610.36237`
29. V. E. Ambruş, G. Giacalone, C. Werthmann, `arXiv:2611.05239`
30. ALICE Collab., `arXiv:2611.08327`

---

## Comparison with known results

**Prior submissions check:** GitHub Search API (`OpenRSI-Foundation/physics-commons`, 2026-12-30) returned only our own Issue `#11526` for PC-196 (0 other submissions).

**Advances over published 2024–2026 literature:**

1. **Relative to `2411.19708`, `2411.19709`, `2611.05239`:** `2411.19709` proposed $\mathcal{W}$ for RHIC-vs-LHC O+O, simulated it in conformal kinetic theory/hydro, tested QCD-EoS vs conformal hydro without $T_c$ freeze-out (Sec. III, Figs. 9–11; slightly lower non-conformal $\mathcal{W}$ in 20–30% O+O), and applied $\mathcal{W}$ to Pb+Pb data (Fig. 8). **New here:** (i) first experimental RHIC-vs-LHC O+O extraction of $(\mathcal{W}_2,\mathcal{W}_3,\Delta\mathcal{W}_{32})$ with full $4\times 4$ covariance, giving **$1.8\text{--}3.2\sigma$** ($2.0\text{--}3.2\sigma$ BLUE) above $\mathcal{W}_2\le 1$ in $v_2\{4\}$ and **$3.2\text{--}4.5\sigma$** in combined $v_2\{2\}$; (ii) $n=3$ conformal theorems ($\mathcal{W}_3^{\max}=1.2110$, $9/4$ acoustic ratio, $\hat{\gamma}_{\rm hyd}^{(2)}=2.79$ vs $\hat{\gamma}_{\rm hyd}^{(3)}=15.63$); and (iii) 2+1D kinetic modeling of the omitted $T_c$ decoupling scale $\Lambda_{\rm fo}$ (2D $(\hat{\gamma},\Lambda_{\rm fo})$ map) plus TVD-hydro reconciliation reproducing `2411.19709` Fig. 10a (`1.066` vs `1.068`, peripheral sign flip) while isolating the $+0.27\text{--}+0.30$ EoS$\times$fo cross-term.
2. **Relative to ALICE `2411.09323` & `2610.36237`:** We turn qualitative O+O $\phi,K_S^0,\Lambda$ inspection into an audited parametric test rejecting the **fitted Cooper–Frye blast-wave + fragmentation form (`Hydro-Frag`, 8p)** at $10.31\text{--}11.71\sigma$ (u) / $10.95\text{--}12.37\sigma$ (c) vs equal-dof `Coal+Frag` ($p=0.60\text{--}0.83$), report model-independent $\phi/K_S^0$ and $\phi/\Lambda$ ratios, and audit `2411.09323` on official HEPData `ins2848254` Tables 1–10 ($\Delta\chi^2=+270.9$ in $p$–Pb HM; $pp$ identifiability gap without $\phi$).
