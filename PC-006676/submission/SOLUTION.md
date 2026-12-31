# Atomic Displacement Eigenvectors of the Soft Polar Transverse-Optic Phonons in Pristine and Electron-Doped $\mathrm{SrTiO}_3$ (PC-006676)

## Result

We establish rigorous group-theoretic, electrodynamic (undoped), and neutron-scattering constraints on the mass-normalized atomic displacement eigenvectors $\mathbf{e}_\alpha^j$ ($\sum_j |\mathbf{e}_\alpha^j|^2 = 1$ per 5-atom formula unit, with $m_{\mathrm{Sr}} = 87.62\,\mathrm{u}$, $m_{\mathrm{Ti}} = 47.867\,\mathrm{u}$, $m_{\mathrm{O}} = 15.9994\,\mathrm{u}$) of the low-temperature tetragonal ($I4/mcm$) $A_{2u}$ and $E_u$ soft polar transverse-optic (TO) phonons in $\mathrm{SrTiO}_3$, together with their modal masses and linear Rashba spin–phonon couplings. We explicitly separate **proved exact theorems and undoped experimental/ab-initio references** (§1–§3 and §4a) from **symmetry-scaled model estimates at $\phi_{\mathrm{exp}} = 2.1^\circ$** (§3) and **unverified surrogate-material doping estimates** (§4b).

### 1. Proved $O_h \downarrow D_{4h}$ $E_u$ Basis Rotation Theorem & Correction to `arXiv:2210.05753`
In the $I4/mcm$ symmetry-adapted basis $\{\bar{S}_1,\bar{S}_2,\bar{S}_3,\bar{S}_4,\bar{S}_5\}$ of Gastiasoro *et al.* (`arXiv:2210.05753`, Eqs. 15–19) for $E_u$ polarized along $\hat{\mathbf{n}}_p = [1\bar{1}0]$ (with perpendicular axis $\hat{\mathbf{n}}_\perp = [110]$), the reduced masses per 5-atom formula unit are
$$\mu_1 = 23.966\,\mathrm{u}, \quad \mu_2 = 45.779\,\mathrm{u}, \quad \mu_3 = 10.666\,\mathrm{u}, \quad \mu_4 = 11.967\,\mathrm{u}, \quad \mu_5 = 8.000\,\mathrm{u},$$
and the orthonormal mass-weighted expansion coefficients are $c_i = \varphi_i\sqrt{\mu_i/m_u}$ ($\sum_{i=1}^5 c_i^2 = 1$). Because the apical oxygen $\mathrm{O}_z$ lies perpendicular to $\hat{\mathbf{n}}_p = [1\bar{1}0]$, the parent cubic $T_{1u}$ Axe coordinate $\bar{S}_3^{\mathrm{cubic},[1\bar{1}0]}$ does **not** equal $\bar{S}_3^{E_u}$; instead, the two oxygen-distortion coordinates $(\bar{S}_3^{E_u}, \bar{S}_5^{E_u})$ are related to cubic $(T_{1u}\text{-Axe}, T_{2u}\text{-silent})$ along $[1\bar{1}0]$ by the exact involutory $O(2)$ transformation
$$\bar{S}_3^{\mathrm{cubic},[1\bar{1}0]} = -\frac{1}{2}\bar{S}_3^{E_u} + \bar{S}_5^{E_u}, \qquad \begin{pmatrix}\hat{\mathbf{e}}_{T_{1u},\mathrm{Axe}}^{[1\bar{1}0]} \\ \hat{\mathbf{e}}_{T_{2u}}^{[1\bar{1}0]}\end{pmatrix} = \begin{pmatrix}-\tfrac{1}{2} & +\tfrac{\sqrt{3}}{2} \\ +\tfrac{\sqrt{3}}{2} & +\tfrac{1}{2}\end{pmatrix}\begin{pmatrix}\hat{\mathbf{e}}_{\bar{S}_3}^{E_u} \\ \hat{\mathbf{e}}_{\bar{S}_5}^{E_u}\end{pmatrix}.$$
Thus $\bar{S}_3^{E_u}$ is **75% cubic silent $T_{2u}$ ($\sim 33\,\mathrm{meV}$) and 25% sign-inverted cubic $T_{1u}$-Axe**. Substituting cubic $(\varphi_1,\varphi_2,\varphi_3)_{\mathcal{R}} = (0.198,-0.0154,-0.08)$ directly into $\bar{S}_3^{E_u}$ with $\varphi_5=0$ (`arXiv:2210.05753`, Table II & Eq. 29) inadvertently excited a $75\%$ $T_{2u}$-contaminated distortion. Extracting all 39 undoped DFT couplings $\tau^{(\bar{S}_i)}_{n,l}$ from `arXiv:2210.05753` Fig. 4a (reproducing all 27 integer entries of Table II) and verifying exact cubic $t_{2g}$ symmetry identities (5-observable residual $26.2\,\mathrm{meV/\AA}$ vs $586.0\,\mathrm{meV/\AA}$, establishing the DFT phase $\bar{S}_5^{\mathrm{DFT}} = -\bar{S}_5^{\mathrm{Eq.(19)}}$) yields the true cubic $T_{1u}$-Axe couplings in $E_u$:
$$\tau^{(T_{1u}\text{-Axe})}_{n,A} = (+272.5,\; -215.0,\; +105.0)\,\mathrm{meV/\AA}, \qquad \tau^{(T_{1u}\text{-Axe})}_{n,B} = (-5.0,\; -162.5,\; +162.5)\,\mathrm{meV/\AA},$$
consistent in sign and scale with $A_{2u}$ $\tau^{(\bar{S}_3)}_{n,C} = (+15,\; +205,\; -205)\,\mathrm{meV/\AA}$, whereas the $-985\,\mathrm{meV/\AA}$ coupling of $\bar{S}_3^{E_u}$ arises predominantly from $T_{2u}$ ($\tau^{(T_{2u})}_{1,A} = -980.1\,\mathrm{meV/\AA}$). Properly $O_h\downarrow D_{4h}$-rotating the same hyper-Raman vector $(\varphi_1,\varphi_2,\varphi_3)_{\mathcal{R}} = (0.198,-0.0154,-0.08)$ changes $g^{\mathrm{TO}}_{1,A}$ (at $k_F a = 0.3, \hbar\omega_{E_u}=1\,\mathrm{meV}$) from $+51.42\,\mathrm{meV}$ ($\lambda_{\mathrm{BCS},A}/\lambda_{\mathrm{BCS},A}^{(\bar{S}_1)} = 7.355$) to $+7.79\,\mathrm{meV}$ ($\lambda_{\mathrm{BCS},A}/\lambda_{\mathrm{BCS},A}^{(\bar{S}_1)} = 0.169$, a $43.5\times$ reduction).

### 2. Proved Scale-Free IR/LST Cauchy–Schwarz Bounds on the Undoped Insulating Eigenvector Manifold
Across four independent DFPT studies of undoped $\mathrm{SrTiO}_3$ (`cond-mat/9703240`, `arXiv:1506.01781`, `arXiv:2501.17230`), the normalized mass-weighted Born effective charge unit vector in the orthonormal $(\bar{S}_1, \bar{S}_2, \bar{S}_3)$ basis is universal to $\pm 0.0043$:
$$\hat{\mathbf{z}} = (-0.9005,\; -0.1936,\; -0.3894).$$
Using the factorized insulating dielectric function (completely independent of $\epsilon_\infty$, unit-cell volume $\Omega_0$, and overall $Z^*$ magnitude), the experimental **undoped** TO/LO frequencies fix $r_\alpha \equiv |\mathbf{c}_{\mathrm{TO}\alpha}\cdot\hat{\mathbf{z}}| = (0.8946, 0.2196, 0.3891)$ at $300\,\mathrm{K}$ and $r_\alpha = (0.9233,\; \approx 0,\; 0.3840\text{–}0.3842)$ at $T = 10\,\mathrm{K}$. By Cauchy–Schwarz on $S^2$, any unit vector $\mathbf{c}$ in the undoped 3D polar subspace satisfying $|\mathbf{c}\cdot\hat{\mathbf{z}}| = r_1$ obeys
$$c_3 \ge r_1 |\hat{z}_3| - \sqrt{(1-r_1^2)(1-\hat{z}_3^2)} = \begin{cases}-0.0002\; (\varphi_3 \ge -0.0001) & \text{at } T \le 10\,\mathrm{K}\;(r_1 = 0.921), \\ -0.0394\; (\varphi_3 \ge -0.0121) & \text{at } T \le 10\,\mathrm{K}\text{ conservative}\;(r_1 = 0.905), \\ -0.0632\; (\varphi_3 \ge -0.0194) & \text{at } T = 300\,\mathrm{K}\;(r_1 = 0.8946).\end{cases}$$
In undoped $\mathrm{SrTiO}_3$, this rigorously rules out $\varphi_3 = -0.08$ ($c_3 = -0.2589$, `arXiv:2210.05753` Eq. 27, which predicts $f_1 = 0.5536$ vs experiment $0.8524\text{–}0.8525$ at $10\,\mathrm{K}$) and $\varphi_3 = -0.06$ ($c_3 = -0.1963$, static relaxed DFT ground state Eq. 28, $f_1 = 0.6736$) as small-amplitude dynamical soft-mode eigenvectors. Moreover, the low-$T$ merger $\omega_{\mathrm{LO1}} \to \omega_{\mathrm{TO2}} \approx 21.2\,\mathrm{meV}$ drives $\mathbf{c}_{\mathrm{TO2}}\cdot\hat{\mathbf{z}} \to 0$, fixing the Slater–Last mixing angle at $c_2/c_1 \approx \hat{z}_2/\hat{z}_1 = +0.215$ ($c = (+0.977,+0.210,0)$ if $c_3 = 0$). Over the undoped low-$T$ Slater-dominated 3D polar IR arc ($r_1 = 0.921$, $c_1 \ge 0.85$, $|c_3| \le 0.10$, $c_4 = c_{T_{2u}} = 0$), the modal mass is bounded by $M_{\mathrm{ZV}} \equiv (\sum_j |\mathbf{e}^j|^2/m_j)^{-1} \in [19.91, 24.98]\,\mathrm{u}$ and—using undoped DFT $\tau^{(\bar{S}_i)}_{1,A}$—the Somun-convention Rashba coupling $\tau_R \equiv \sqrt{\mu_1/m_u}\,\tau^{(\mathrm{TO})}_{1,A}$ is bounded by $\tau_R \in [231.2, 286.2]\,\mathrm{meV/\AA}$ ($\le 460.6\,\mathrm{meV/\AA}$ over the entire 3D undoped IR circle). **Scope restriction:** Because this IR-circle bound uses undoped TO/LO frequencies, undoped insulating Born effective charges $\hat{\mathbf{z}}$, undoped DFT $\tau^{(\bar{S}_i)}_{n,l}$, and the 3D polar subspace ($c_{T_{2u}} = 0$, whereas the unconstrained 5D $E_u$ norm is $\|\tau_R\|_{5\mathrm{D}} = 1551.8\,\mathrm{meV/\AA}$ due to $\tau^{(T_{2u})}_{1,A} = -980.1\,\mathrm{meV/\AA}$), it applies **strictly to undoped insulating $\mathrm{SrTiO}_3$** and does **not** constrain doped metallic crystals.

### 3. Published Undoped $I4/mcm$ DFT-LDA Reference Eigenvectors (`cond-mat/0004372` Tables V & VI) and Symmetry-Scaled $\phi_{\mathrm{exp}} = 2.1^\circ$ Model Estimates
The published classical $T=0$ DFT-LDA $I4/mcm$ reference eigenvectors ($\phi_{\mathrm{LDA}} = 4.93^\circ$, $c/a = 1.004$, $V_{\mathrm{exp}}$ at $a_{\mathrm{exp}} = 7.365\,\mathrm{a.u.}$) are **Sai and Vanderbilt (`cond-mat/0004372`) Table V ($A_{2u}$)** and **Table VI ($E_u$)**—they are published ab-initio inputs from `cond-mat/0004372`, from which we extract exact symmetry coordinates, relative physical displacements, modal masses, undoped IR projections, INS structure factors, and spin–phonon couplings:

- **Published $A_{2u}$ reference — Sai & Vanderbilt (`cond-mat/0004372`) Table V ($\phi_{\mathrm{LDA}} = 4.93^\circ$, $\hat{\mathbf{n}}_p \parallel [001]$):**
  Raw $c = (+0.9703, +0.2393, +0.0345)$ (nearest-$O(3)$ orthonormalized $(+0.9703, +0.2393, +0.0343)$, soft-mode rounding shift $2.16\times 10^{-4}$), $\varphi = (+0.1982, +0.0354, +0.0105)$, mass-normalized $(e_{\mathrm{Sr}}, e_{\mathrm{Ti}}, e_{\mathrm{O}_{x,y}}, e_{\mathrm{O}_z}) = (-0.173, -0.570, +0.449, +0.491)$, relative displacements $(u_{\mathrm{Sr}}, u_{\mathrm{Ti}}, u_{\mathrm{O}_{x,y}}, u_{\mathrm{O}_z}) = (-0.093, -0.415, +0.567, +0.620)$ (normalized to $\bar{u}_{\mathrm{O}} - u_{\mathrm{Ti}} = 1$), $M_{\mathrm{ZV}} = 21.07\,\mathrm{u}$, $M_{\mathrm{Ti-O}} = 25.45\,\mathrm{u}$, $|\mathbf{c}\cdot\hat{\mathbf{z}}| = 0.9335$ ($f_1 = 0.8714$).
- **Published $E_u$ reference — Sai & Vanderbilt (`cond-mat/0004372`) Table VI ($\phi_{\mathrm{LDA}} = 4.93^\circ$, $\hat{\mathbf{n}}_p \parallel [1\bar{1}0]$, $\hat{\mathbf{n}}_\perp \parallel [110]$):**
  Table VI gives $(Sx, Tx, TyR, Ex, Oy, 3x) = (-0.217, -0.524, -0.086, +0.668, +0.034, +0.472)$ (overall sign chosen so $e_{\mathrm{Ti}} < 0$; raw norm $0.9996$, acoustic overlap $+0.0007$). Exact acoustic-orthogonalized projection yields Gastiasoro 5D $c_{1\dots 5} = (+0.9491, +0.3010, -0.0003, -0.0860, +0.0340)$ (cubic-adapted $(c_1, c_2, c_{\mathrm{Axe}}, c_4, c_{T_{2u}}) = (+0.9491, +0.3010, +0.0296, -0.0860, +0.0168)$; 3D polar-block unit vector $(+0.9528, +0.3022, +0.0297)$), $\varphi_{1\dots 5} = (+0.1939, +0.0445, -0.0001, -0.0249, +0.0120)$, mass-normalized parallel $(e_{\mathrm{Sr}}, e_{\mathrm{Ti},\parallel}, e_{\mathrm{O}_{x,y},\parallel}, e_{\mathrm{O}_z,\parallel}) = (-0.218, -0.525, +0.472, +0.472)$ and perpendicular $(e_{\mathrm{Ti},\perp} = \pm 0.086\;\text{[staggered]},\; e_{\mathrm{O}_x,\perp} = -e_{\mathrm{O}_y,\perp} = +0.024)$, relative displacements $u_\parallel = (-0.120, -0.391, +0.609, +0.609)$ and $u_\perp = (u_{\mathrm{Ti},\perp} = \pm 0.064,\; u_{\mathrm{O}_x,\perp} = +0.031)$, $M_{\mathrm{ZV}} = 20.69\,\mathrm{u}$, $M_{\mathrm{Ti-O}} = 26.61\,\mathrm{u}$, $|\mathbf{c}_{3\mathrm{D}}\cdot\hat{\mathbf{z}}| = 0.9280$ ($0.9245$ in 5D, $f_1 = 0.8546$, matching $10\,\mathrm{K}$ experiment $0.8525$), $\tau_R = +214.8\,\mathrm{meV/\AA}$, $g^{\mathrm{TO}}_{1,A}(k_F a = 0.3, \hbar\omega_{E_u} = 1\,\mathrm{meV}) = +19.03\,\mathrm{meV}$.

**Symmetry-scaled $E_u$ model estimates at $\phi_{\mathrm{exp}} = 2.1^\circ$ (explicitly relabeled as models, resolving the $c_2 \approx 0.24$ vs $0.30$ discrepancy):**
Notice that Table VI $E_u$ has $c_2 = +0.3010$ ($+0.3022$ in the 3D polar block) whereas Table V $A_{2u}$ has $c_2 = +0.2393$—a $\Delta c_2 = +0.0629$ tetragonal $E_g$ anisotropy at $\phi_{\mathrm{LDA}} = 4.93^\circ$. (Our earlier Issue #15014 submission had silently built the $E_u$ $(S_1, S_2, \mathrm{Axe})$ block from Table V's $A_{2u}$ matrix, forcing $c_2(E_u) \approx 0.237$; we deprecate that unstated assumption here.) Scaling the AFD-forbidden $E_u$ couplings by exact $I4/mcm$ selection rules ($c_4 \propto \phi$, $c_{T_{2u}} \propto \phi^2$) from $\phi_{\mathrm{LDA}} = 4.93^\circ$ to $\phi_{\mathrm{exp}} = 2.1^\circ$ leaves the $O(\phi^2)$ evolution of the 3D polar block $(c_1, c_2, c_{\mathrm{Axe}})$ model-dependent unless a direct quantum-anharmonic $I4/mcm$ calculation at $\phi = 2.1^\circ$ is performed. We therefore report two explicit symmetry-scaled $\phi_{\mathrm{exp}} = 2.1^\circ$ model estimates side-by-side:

| Undoped $E_u$ Reference / Model | Polar-block assumption | $(c_1, c_2, c_{\mathrm{Axe}}, c_4, c_{T_{2u}})$ | Gastiasoro $(c_3^{E_u}, c_5^{E_u})$ | $(e_{\mathrm{Sr}}, e_{\mathrm{Ti},\parallel}, e_{\mathrm{Ti},\perp}, e_{\mathrm{O}_{x,y},\parallel}, e_{\mathrm{O}_x,\perp}, e_{\mathrm{O}_z,\parallel})$ | $M_{\mathrm{ZV}}\,[\mathrm{u}]$ | $\tau_R\,[\mathrm{meV/\AA}]$ |
|---|---|---|---:|---|---:|---:|
| **SV Table VI** (published LDA, $\phi = 4.93^\circ$) | Direct DFT-LDA Table VI | $(+0.9491, +0.3010, +0.0296, -0.0860, +0.0168)$ | $(-0.0003, +0.0340)$ | $(-0.218, -0.525, -0.086, +0.472, +0.024, +0.472)$ | $20.69$ | $+214.8$ |
| **Model E1** (symmetry-scaled, $\phi = 2.1^\circ$) | Table VI polar block fixed | $(+0.9529, +0.2996, +0.0298, -0.0368, +0.0027)$ | $(-0.0125, +0.0272)$ | $(-0.217, -0.528, -0.037, +0.478, +0.019, +0.463)$ | $20.64$ | $+243.5^{\dagger}$ |
| **Model E2** (symmetry-scaled, $\phi = 2.1^\circ$) | $E_g$ $O(\phi^2)$ interp. Tab V/VI | $(+0.9580, +0.2826, +0.0311, -0.0370, +0.0028)$ | $(-0.0132, +0.0283)$ | $(-0.204, -0.540, -0.037, +0.476, +0.020, +0.460)$ | $20.75$ | $+242.9$ |
| *Model E0* (*deprecated* Issue #15014, $\phi = 2.1^\circ$) | *Table V $A_{2u}$ polar block* | $(+0.9701, +0.2372, +0.0344, -0.0374, +0.0028)$ | $(-0.0148, +0.0312)$ | $(-0.171, -0.571, -0.037, +0.469, +0.022, +0.451)$ | $21.10$ | $+241.2$ |

$^{\dagger}$For Model E1, $g^{\mathrm{TO}}_{1,A} = +21.57\,\mathrm{meV}$ ($\lambda_{\mathrm{BCS},A}/\lambda_{\mathrm{BCS},A}^{(\bar{S}_1)} = 1.294$), $u_\parallel = (-0.119, -0.392, +0.615, +0.595)$, $u_\perp = (-0.027, +0.025)$; flipping the relative sign convention between $\bar{S}_4$ and $\phi_z$ shifts $\tau_R$ by $\pm 5.5\,\mathrm{meV/\AA}$ to $+254.4\,\mathrm{meV/\AA}$. Across the entire undoped low-$T$ uncertainty span $c_2 \in [0.21, 0.30]$ (from low-$T$ IR-silent-TO2 $0.210$ and Table V $A_{2u}$ $0.239$ to Model E2 $0.283$ and Table VI/Model E1 $0.300\text{–}0.301$), $M_{\mathrm{ZV}} \in [20.6, 21.3]\,\mathrm{u}$ and $\tau_R(E_u, \phi = 2.1^\circ) \in [241, 244]\,\mathrm{meV/\AA}$ remain robust to within $\sim 3\%$, while Sr vs Ti displacements vary by $\Delta e_{\mathrm{Sr}} \approx 0.06$.

### 4. Electrodynamic Screening Decomposition (Exact for $\mathrm{SrTiO}_3$) & Unverified Surrogate-Material Model Estimate of Doping Evolution (Withdrawn $\tau_R$ Exclusion Claim)

**(a) Exact / $\mathrm{SrTiO}_3$-native screening results:** For zone-center transverse optical modes in doped $\mathrm{SrTiO}_3$, the macroscopic ($\mathbf{G}=0$) non-analytic Coulomb field vanishes identically at all carrier densities (`arXiv:2202.02835`). For the microscopic ($\mathbf{G}\neq 0$) local-field dipole-dipole sum (evaluated with $\mathrm{SrTiO}_3$'s Tadano DFPT $Z^*$, $\epsilon_\infty = 5.18$, $a = 3.905\,\mathrm{\AA}$, $m^* = 1.5\,m_e$), exact 3D Ewald–Yukawa summation proves that naive static Thomas–Fermi screening ($q_{\mathrm{TF}} = 0.244\,\mathrm{\AA}^{-1}$ at $n = 1.7\times 10^{19}\,\mathrm{cm}^{-3}$) yields $\Delta D_{11}^{\mathrm{TF}} = +215.0\,\mathrm{meV}^2$, grossly overpredicting experiment ($\sim +3\text{–}5\,\mathrm{meV}^2$) because $G_{\min} = 2\pi/a \gg 2k_F$. Replacing static $q_{\mathrm{TF}}^2$ by the exact Lindhard–RPA response $q_{\mathrm{RPA}}^2(\mathbf{G})$ yields a linear-in-$x$ local-field stiffening slope $dD^{\mathrm{RPA}}_{11}/dx = +452.6\,\mathrm{meV}^2/(\mathrm{e/f.u.})$—only **$12.3\%$** of Park & Chung's (`arXiv:2503.10372`) actual cubic jellium LDA $\mathrm{SrTiO}_3$ DFPT hardening slope ($\gamma_n = 2.20\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3 \equiv 3694.5\,\mathrm{meV}^2/(\mathrm{e/f.u.})$ at $a = 3.905\,\mathrm{\AA}$; $3825.3$ at their $a_0 = 3.860\,\mathrm{\AA}$) and **$15.0\%$** of the experimental $4\,\mathrm{K}$ $\mathrm{SrTiO}_3$ slope ($\gamma_n^{\mathrm{exp}} = 1.80\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3 \equiv 3022.8\,\mathrm{meV}^2/(\mathrm{e/f.u.})$). Thus $\sim 85\text{–}88\%$ of $\mathrm{SrTiO}_3$'s soft-mode hardening arises natively from short-range electronic (Ti $3d$ $t_{2g}$) suppression of the second-order Jahn–Teller instability.

**(b) UNVERIFIED SURROGATE-MATERIAL MODEL ESTIMATE of carrier-density trajectories ($n = 0\text{–}1.6\times 10^{21}\,\mathrm{cm}^{-3}$):** No published first-principles study reports the full phonon eigenvectors or force-constant matrix of electron-doped tetragonal $\mathrm{SrTiO}_3$ (`arXiv:2503.10372` is cubic and omits eigenvectors; `arXiv:2509.10881` omits SOC and eigenvectors and has imaginary TO modes for $n \lesssim 10^{20}\,\mathrm{cm}^{-3}$). As an **unverified surrogate-material model estimate only**, we apply the cubic jellium force-constant derivatives $dC/dx$ of $\mathrm{BaTiO}_3$ and $\mathrm{CaTiO}_3$ from Benedek & Birol (`arXiv:1511.06187`) to the re-anchored Sai & Vanderbilt Table V ($A_{2u}$) and Model E1 Table-VI-anchored ($E_u$, $\phi = 2.1^\circ$) dynamical matrices. Crucially, the BTO–CTO midpoint slope ($\gamma_n = 3.03\times 10^{-19}$ for $A_{2u}$, $2.91\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3$ for $E_u$) **overestimates** Park & Chung's cubic $\mathrm{SrTiO}_3$ DFPT slope by $1.32\text{–}1.38\times$ and experimental $\mathrm{SrTiO}_3$ by $1.62\text{–}1.69\times$; we therefore also tabulate a sensitivity check rescaling $dD/dx$ by $0.6179$ to match $\gamma_n^{\mathrm{exp}}$:

| $n\,[\mathrm{cm}^{-3}]$ | $x\,[\%]$ | $\hbar\omega_{A_{2u}}\,[\mathrm{meV}]$ (BTO–CTO) | $\hbar\omega_{E_u}\,[\mathrm{meV}]$ (mid / rescaled) | Unverified Surrogate $E_u$ (Model E1, BTO–CTO) $(c_1, c_2, c_3^{E_u}, c_4, c_5^{E_u})$ | Rescaled-$\gamma_n^{\mathrm{exp}}$ $E_u$ $c_2$ | $M_{\mathrm{ZV}}^{E_u}\,[\mathrm{u}]$ (mid / rescaled) | $\tau_R^*\,[\mathrm{meV/\AA}]$ (undoped $\tau_A$) |
|---:|---:|---:|---:|---|---:|---:|---:|
| $0$ | $0.000$ | $2.00$ | $1.00$ / $1.00$ | $(+0.9529, +0.2996, -0.0125, -0.0368, +0.0272)$ | $+0.2996$ | $20.64$ / $20.64$ | $+243.5$ |
| $2.0\times 10^{18}$ | $0.012$ | $2.14\text{–}2.17$ | $1.26$ / $1.16$ | $(+0.9528, +0.3000, -0.0125, -0.0368, +0.0271)$ | $+0.2998$ | $20.64$ / $20.64$ | $+243.5$ |
| $7.2\times 10^{18}$ | $0.043$ | $2.46\text{–}2.56$ | $1.76$ / $1.51$ | $(+0.9524, +0.3011, -0.0124, -0.0368, +0.0269)$ | $+0.3005$ | $20.63$ / $20.63$ | $+243.4$ |
| $1.7\times 10^{19}$ | $0.101$ | $2.98\text{–}3.16$ | $2.44$ / $2.01$ | $(+0.9518, +0.3032, -0.0122, -0.0368, +0.0266)$ | $+0.3018$ | $20.62$ / $20.63$ | $+243.4$ |
| $3.4\times 10^{19}$ | $0.202$ | $3.71\text{–}4.00$ | $3.30$ / $2.67$ | $(+0.9506, +0.3069, -0.0118, -0.0367, +0.0260)$ | $+0.3040$ | $20.59$ / $20.61$ | $+243.3$ |
| $1.5\times 10^{20}$ | $0.893$ | $6.83\text{–}7.52$ | $6.64$ / $5.27$ | $(+0.9415, +0.3340, -0.0094, -0.0366, +0.0218)$ | $+0.3202$ | $20.44$ / $20.51$ | $+242.7$ |
| $3.4\times 10^{20}$ | $2.025$ | $9.97\text{–}10.99$ | $9.83$ / $7.81$ | $(+0.9213, +0.3868, -0.0051, -0.0361, +0.0146)$ | $+0.3495$ | $20.19$ / $20.35$ | $+241.4$ |
| $8.4\times 10^{20}$ | $5.002$ | $15.00\text{–}16.34$ | $14.71$ / $11.96$ | $(+0.8137, +0.5803, +0.0074, -0.0324, -0.0072)$ | $+0.4471$ | $20.04$ / $20.01$ | $+232.6$ |
| $1.6\times 10^{21}$ | $9.528$ | $18.42\text{–}19.07$ | $17.79$ / $15.64$ | $(+0.5054, +0.8617, +0.0219, -0.0200, -0.0342)$ | $+0.6478$ | $23.53$ / $20.32$ | $+191.9$ |

Qualitatively, both surrogate variants predict a high-doping Slater$\to$Last avoided crossing as $\hbar\omega_{\mathrm{TO1}}(n)$ approaches $\hbar\omega_{\mathrm{TO2}} = 21.2\,\mathrm{meV}$ (though the magnitude of rotation at $1.6\times 10^{21}\,\mathrm{cm}^{-3}$ is strongly slope-dependent: $c_2 = +0.862$ unscaled vs $+0.648$ rescaled).

**(c) Explicit withdrawal of the prior $\tau_R$ exclusion conclusion:** Although the unverified BTO–CTO surrogate model predicts minimal rotation across the dilute carrier-density range of Somun *et al.* (`arXiv:2606.03908`, $n \le 3.4\times 10^{19}\,\mathrm{cm}^{-3}$: $|\Delta c_i| \le 0.0073$, $|\Delta\tau_R^*/\tau_R^*| = 0.069\%$), **we withdraw the earlier conclusion (Issue #15014) that phonon eigenvector rotation is ruled out as a cause of the $\tau_R(n)$ rise reported in `arXiv:2606.03908`**. Neither the cubic BTO–CTO surrogate model nor the undoped 3D IR-circle bound constrains doped tetragonal $\mathrm{SrTiO}_3$ (nor metallic dynamical Born effective charges, nor possible carrier-density-induced changes in $c_{T_{2u}}$ or in the microscopic couplings $\tau^{(\bar{S}_i)}_{n,l}(n)$ themselves). Settling the doping evolution of the eigenvectors and its impact on $\tau_R(n)$ requires an explicit doped tetragonal $I4/mcm$ $\mathrm{SrTiO}_3$ lattice-dynamics + EPC calculation or direct multi-zone cold-INS / polarized spectroscopy in doped single crystals.

## Claim

partial result

## Which open part

The full problem PC-006676 asks to determine the mass-normalized relative displacements of Sr, Ti, and O for both low-temperature tetragonal soft modes ($E_u$ and $A_{2u}$) in undoped and electron-doped $\mathrm{SrTiO}_3$ as a function of carrier concentration for a stated doping method, so that modal masses and linear spin–phonon couplings can be inferred.

- **What this submission rigorously resolves:**
  1. **Exact $I4/mcm$ $E_u$ symmetry decomposition and correction of `arXiv:2210.05753`:** We prove the exact $O_h\downarrow D_{4h}$ rotation $R_2$ linking cubic $(T_{1u}\text{-Axe}, T_{2u}\text{-silent})$ to $E_u$ $(\bar{S}_3, \bar{S}_5)$, demonstrate that `arXiv:2210.05753` Table II & Eq. (29) mixed $75\%$ silent-$T_{2u}$ character into the soft mode, and re-evaluate $g^{\mathrm{TO}}_{n,l}$, $\tau_R$, and $\lambda_{\mathrm{BCS},A}$ across all published undoped eigenvectors (including Sai & Vanderbilt Tables V and VI).
  2. **Exact scale-free IR/LST bounds in undoped insulating $\mathrm{SrTiO}_3$:** We prove via Cauchy–Schwarz on the universal DFPT Born-effective-charge direction $\hat{\mathbf{z}}$ and undoped experimental TO/LO frequencies that large negative $\varphi_3$ ($\varphi_3 = -0.08$ in `arXiv:2210.05753` Eq. 27 and $-0.06$ in Eq. 28) violates the undoped IR oscillator-strength sum rule, explain the $300\,\mathrm{K} \to 10\,\mathrm{K}$ Slater–Last shift from $\omega_{\mathrm{LO1}} \to \omega_{\mathrm{TO2}}$, and derive exact kinematic multi-Bragg-zone INS structure-factor protocols (valid for both pristine and doped crystals, including mixed-in-plane-parity zones for $\bar{S}_5$ and $R$-point superlattice reflections for $\bar{S}_4$).
  3. **Exact $\mathrm{SrTiO}_3$-native screening decomposition & complete characterization of published LDA $I4/mcm$ references (`cond-mat/0004372` Tables V & VI):** We prove that $q\to 0$ macroscopic transverse screening vanishes identically, show that naive Thomas–Fermi Yukawa screening fails while exact Lindhard–RPA $\mathbf{G}\neq 0$ dipole-dipole screening accounts for only $12.3\text{–}15.0\%$ of $\mathrm{SrTiO}_3$'s soft-mode hardening, fully characterize both Table V ($A_{2u}$) and Table VI ($E_u$) with symmetry-scaled $\phi_{\mathrm{exp}} = 2.1^\circ$ model estimates (Models E1 and E2), and provide an explicitly labeled unverified surrogate-material doping estimate based on cubic BTO/CTO $dC/dx$.

- **What explicitly remains open (why this is honestly labeled `partial result`):**
  1. **Direct doped tetragonal $I4/mcm$ $\mathrm{SrTiO}_3$ anharmonic lattice-dynamics + EPC calculation:** Determining the true carrier-density evolution of the $A_{2u}$ and $E_u$ eigenvectors—and settling whether eigenvector rotation contributes to the $\tau_R(n)$ rise in `arXiv:2606.03908`—requires a direct doped tetragonal $I4/mcm$ $\mathrm{SrTiO}_3$ DFPT + quantum-anharmonic (SSCHA/SCPH) calculation (extending `arXiv:2503.10372` and `arXiv:2509.10881` to report full $I4/mcm$ eigenvectors, metallic dynamical BECs, and doped spin–phonon vertices).
  2. **Quantum-anharmonic determination of undoped $c_2(E_u)$ vs $c_2(A_{2u})$ at $\phi_{\mathrm{exp}} = 2.1^\circ$:** Between classical LDA ($\phi_{\mathrm{LDA}} = 4.93^\circ$, where Table V gives $c_2(A_{2u}) = 0.239$ and Table VI gives $c_2(E_u) = 0.301$) and low-$T$ quantum paraelectric $\mathrm{SrTiO}_3$ ($\phi_{\mathrm{exp}} = 2.1^\circ$, where undoped IR-silent-TO2 gives $c_2 \approx 0.210$), $O(\phi^2)$ isotropic ($A_{1g}$) vs anisotropic ($E_g$) shifts and quantum zero-point mass renormalization leave $c_2 \in [0.21, 0.30]$ unpinned to better than $\sim 0.09$ without an explicit quantum-anharmonic $I4/mcm$ calculation or multi-zone cold-INS measurement.
  3. **Dopant-specific local disorder (oxygen vacancies, Nb, La) and direct multi-zone cold-INS measurements:** Local oxygen-vacancy polar nanoregions (`arXiv:2511.10623`) lie beyond homogeneous jellium/VCA models; direct multi-Bragg-zone cold-INS measurements on pristine and doped single crystals (at the parity classes in Section 4 of `verify.py`) remain needed to measure $(c_1\dots c_5)$ directly.

## Derivation

### 1. Exact $I4/mcm$ Symmetry Basis, Mass-Weighted Orthogonality, and $O_h \downarrow D_{4h}$ Rotation
Let atomic displacements per 5-atom formula unit be ordered as $(\mathrm{Sr}, \mathrm{Ti}, \mathrm{O}_x, \mathrm{O}_y, \mathrm{O}_z)$, where $\mathrm{O}_x, \mathrm{O}_y$ lie on equatorial $[100], [010]$ bonds and $\mathrm{O}_z$ is the apical $[001]$ oxygen. With masses $m_{\mathrm{Sr}} = 87.62\,\mathrm{u}$, $m_{\mathrm{Ti}} = 47.867\,\mathrm{u}$, $m_{\mathrm{O}} = 15.9994\,\mathrm{u}$, define $\kappa_1 = 3m_{\mathrm{O}}/m_{\mathrm{Ti}} = 1.002741$ and $\kappa_2 = (3m_{\mathrm{O}}+m_{\mathrm{Ti}})/m_{\mathrm{Sr}} = 1.094102$. The five symmetry coordinates of `arXiv:2210.05753` Eqs. (15)–(19) are
$$\bar{S}_1 = \frac{(0, -\kappa_1, 1, 1, 1)}{1+\kappa_1}, \quad \bar{S}_2 = \frac{(-\kappa_2, 1, 1, 1, 1)}{1+\kappa_2}, \quad \bar{S}_3 = \frac{2}{3}\!\left(0, 0, -\frac{1}{2}, -\frac{1}{2}, 1\right), \quad \bar{S}_4 = \frac{1}{2}(0, 1, 0, 0, 0), \quad \bar{S}_5 = \frac{1}{2}(0, 0, 1, -1, 0).$$
For $A_{2u}$ ($\hat{\mathbf{n}}_p = [001]$), $\{\bar{S}_1,\bar{S}_2,\bar{S}_3\}$ with $\hat{\mathbf{n}}_i = [001]$ is complete. For $E_u$ ($\hat{\mathbf{n}}_p = [1\bar{1}0]$), $\{\bar{S}_1,\bar{S}_2,\bar{S}_3\}$ displace along $\hat{\mathbf{n}}_p = \frac{1}{\sqrt{2}}(1,-1,0)$ while $\{\bar{S}_4,\bar{S}_5\}$ displace along $\hat{\mathbf{n}}_\perp = \frac{1}{\sqrt{2}}(1,1,0)$; in the 10-atom $I4/mcm$ primitive cell, $\bar{S}_4$ displaces the two Ti sublattices oppositely along $\pm\hat{\mathbf{n}}_\perp$ (an $R$-folded mode, $TyR$ in `cond-mat/0004372`), preserving zero center-of-mass momentum identically.

The kinetic energy per 5-atom formula unit for $\bar{\mathbf{U}} = \sum_i \hat{\mathbf{n}}_i u_i \bar{S}_i$ is $T = \frac{1}{2}\sum_i \mu_i \dot{u}_i^2$ with strictly diagonal reduced masses
$$\mu_1 = \left(\frac{1}{m_{\mathrm{Ti}}} + \frac{1}{3m_{\mathrm{O}}}\right)^{-1} = 23.96626\,\mathrm{u}, \qquad \mu_2 = \left(\frac{1}{m_{\mathrm{Sr}}} + \frac{1}{m_{\mathrm{Ti}}+3m_{\mathrm{O}}}\right)^{-1} = 45.77867\,\mathrm{u},$$
$$\mu_3 = \frac{2}{3}m_{\mathrm{O}} = 10.66627\,\mathrm{u}, \qquad \mu_4 = \frac{1}{4}m_{\mathrm{Ti}} = 11.96675\,\mathrm{u}, \qquad \mu_5 = \frac{1}{2}m_{\mathrm{O}} = 7.99970\,\mathrm{u}.$$
Note that `arXiv:2606.03908` (p. 7) contains a typographical slip writing $1/\mu_S = 1/m_{\mathrm{Ti}} + 3/m_{\mathrm{O}}$; the actual reduced mass of the rigid-octahedron Slater mode $\bar{S}_1$ used in `arXiv:2210.05753` (Eq. 25) and Fig. 3g of `arXiv:2606.03908` is $\mu_1^{-1} = m_{\mathrm{Ti}}^{-1} + (3m_{\mathrm{O}})^{-1}$. Defining mass-weighted basis vectors $\mathbf{e}_i^j = \sqrt{m_j/\mu_i}\,S_i^j\hat{\mathbf{n}}_i$ (plus acoustic $\mathbf{e}_0^j \propto \sqrt{m_j}$), any normalized eigenmode satisfies $\mathbf{e}_\alpha^j = \sum_i c_{\alpha i}\mathbf{e}_i^j$ with $c_{\alpha i} = \varphi_{\alpha i}\sqrt{\mu_i/m_u}$ and $\sum_i c_{\alpha i}^2 = 1$.

Now consider the parent cubic $T_{1u}$ Axe triplet polarized along the three cubic axes $\hat{\mathbf{x}}, \hat{\mathbf{y}}, \hat{\mathbf{z}}$: along $\hat{\mathbf{x}}$, $\mathrm{O}_x$ moves $+\frac{2}{3}\hat{\mathbf{x}}$ and $\mathrm{O}_y, \mathrm{O}_z$ move $-\frac{1}{3}\hat{\mathbf{x}}$; along $\hat{\mathbf{y}}$, $\mathrm{O}_y$ moves $+\frac{2}{3}\hat{\mathbf{y}}$ and $\mathrm{O}_x, \mathrm{O}_z$ move $-\frac{1}{3}\hat{\mathbf{y}}$. Forming the cubic $T_{1u}$-Axe partner polarized along $\hat{\mathbf{n}}_p = \frac{1}{\sqrt{2}}(\hat{\mathbf{x}}-\hat{\mathbf{y}})$ yields
$$\mathbf{r}^{\mathrm{O}_x} = \frac{1}{\sqrt{2}}\!\left(\frac{2}{3}\hat{\mathbf{x}} + \frac{1}{3}\hat{\mathbf{y}}\right) = \frac{1}{6}\hat{\mathbf{n}}_p + \frac{1}{2}\hat{\mathbf{n}}_\perp, \qquad \mathbf{r}^{\mathrm{O}_y} = \frac{1}{\sqrt{2}}\!\left(-\frac{1}{3}\hat{\mathbf{x}} - \frac{2}{3}\hat{\mathbf{y}}\right) = \frac{1}{6}\hat{\mathbf{n}}_p - \frac{1}{2}\hat{\mathbf{n}}_\perp, \qquad \mathbf{r}^{\mathrm{O}_z} = -\frac{1}{3}\hat{\mathbf{n}}_p.$$
Comparing atom-by-atom with $\bar{S}_3^{E_u}\hat{\mathbf{n}}_p$ and $\bar{S}_5^{E_u}\hat{\mathbf{n}}_\perp$ gives the exact identity
$$\bar{S}_3^{\mathrm{cubic},[1\bar{1}0]} = -\frac{1}{2}\bar{S}_3^{E_u} + 1\cdot\bar{S}_5^{E_u}.$$
Since $\sqrt{\mu_5/\mu_3} = \sqrt{(m_{\mathrm{O}}/2)/(2m_{\mathrm{O}}/3)} = \sqrt{3}/2$, in orthonormal mass-weighted coordinates this is the involutory orthogonal transformation $R_2 = \begin{pmatrix}-1/2 & \sqrt{3}/2 \\ \sqrt{3}/2 & 1/2\end{pmatrix}$ ($R_2^2 = I_2$), whose second row is the cubic silent $T_{2u}$ mode $\hat{\mathbf{e}}_{T_{2u}}^{[1\bar{1}0]} = \frac{\sqrt{3}}{2}\hat{\mathbf{e}}_{\bar{S}_3}^{E_u} + \frac{1}{2}\hat{\mathbf{e}}_{\bar{S}_5}^{E_u}$. Consequently:
- A cubic $T_{1u}$ eigenvector $(\varphi_1, \varphi_2, \varphi_3)_{\mathrm{cubic}}$ rotated to $[1\bar{1}0]$ has $E_u$ coordinates $(\varphi_1, \varphi_2, -\frac{1}{2}\varphi_3, 0, +\varphi_3)$; $\bar{S}_5^{E_u}$ is nonzero even at $\phi = 0$ whenever $\varphi_3 \neq 0$.
- Conversely, pure $\bar{S}_3^{E_u}$ ($\varphi_5 = 0$) decomposes as $-\frac{1}{2}\hat{\mathbf{e}}_{T_{1u},\mathrm{Axe}} + \frac{\sqrt{3}}{2}\hat{\mathbf{e}}_{T_{2u}}$, i.e., **75% $T_{2u}$ silent mode** ($\sim 33\,\mathrm{meV}$) and **25% sign-inverted $T_{1u}$ Axe**.
- Applying $R_2$ to Sai & Vanderbilt (`cond-mat/0004372`, Table VI, where their tetragonal axes $x=[110], y=[\bar{1}10]$ and $u_{O\alpha\Gamma} = (u_2-u_1)/\sqrt{2}$ satisfy the identical $R_2$ sign convention under a $90^\circ$ $C_4$ rotation) transforms their $240\,\mathrm{cm}^{-1}$ mode from $(c_3^{E_u}, c_5^{E_u}) = (+0.8665, +0.4975)$ to $(c_{T_{1u},\mathrm{Axe}}, c_{T_{2u}}) = (-0.0024, +0.9991)$ ($99.83\%$ pure $T_{2u}$), and transforms their soft $96i\,\mathrm{cm}^{-1}$ $E_u$ mode from $(-0.0003, +0.0340)$ to $(c_{T_{1u},\mathrm{Axe}}, c_{T_{2u}}) = (+0.0296, +0.0168)$, close to Table V's $A_{2u}$ value $c_{T_{1u},\mathrm{Axe}} = +0.0343$.

### 2. Symmetry Origin of the $A_{2u}$ vs $E_u$ $c_2$ Splitting & Scaling to $\phi_{\mathrm{exp}} = 2.1^\circ$
In Sai & Vanderbilt (`cond-mat/0004372`, Tables V and VI, $\phi_{\mathrm{LDA}} = 4.93^\circ$, $c/a = 1.004$), $E_u$ has significantly larger Sr Last participation than $A_{2u}$: $c_2(E_u) = +0.3010$ ($+0.3022$ in the 3D polar block) vs $c_2(A_{2u}) = +0.2393$ ($\Delta c_2 = +0.0629$). Space-group selection rules in $I4/mcm$ clarify both the off-diagonal couplings and the 3D polar-block splitting:
- **AFD-forbidden $E_u$ couplings ($c_4, c_{T_{2u}}$):** $\bar{S}_4$ ($TyR$) sits at $\mathbf{q}_R$ with odd parity, so $R_4^+ \otimes \Gamma(T_{1u}) \otimes R(TyR)$ is symmetry-allowed at linear order in $\phi$, giving $D_{14} \propto \phi$ and $c_4 \propto \phi$. $T_{2u}$ sits at $\Gamma$ with odd parity; $T_{1u} \otimes T_{2u} \ni E_g$ ($\Gamma$, even), which couples at quadratic order in $\phi$ (and linearly to shear strain $v \propto \phi^2$), giving $D_{1,T_{2u}} \propto \phi^2$ and $c_{T_{2u}} \propto \phi^2$. Scaling Sai & Vanderbilt's off-diagonal couplings ($D_{14} = +244.3\,\mathrm{meV}^2$, $D_{1,T_{2u}} = -17.3\,\mathrm{meV}^2$) from $\phi_{\mathrm{LDA}} = 4.93^\circ$ to $\phi_{\mathrm{exp}} = 2.1^\circ$ yields $D_{14} = +104.1\,\mathrm{meV}^2$, $D_{1,T_{2u}} = -3.14\,\mathrm{meV}^2$, reducing $|c_4|$ from $0.0860$ to $0.0368\text{–}0.0370$ and $c_{T_{2u}}$ from $+0.0168$ to $+0.0027\text{–}0.0028$.
- **Polar-block $O(\phi^2)$ isotropic ($A_{1g}$) vs anisotropic ($E_g$) shift:** Turning on $\phi_z$ and its coupled tetragonal shear strain $v \propto \phi_z^2$ perturbs the 3D $(S_1, S_2, \mathrm{Axe})$ dynamical matrix as $D^{(3)}_{A_{2u}}(\phi) = D^{(3)}_{\mathrm{cub}} + \phi^2 \Delta_{A_{1g}} + 2\phi^2 \Delta_{E_g}$ and $D^{(3)}_{E_u}(\phi) = D^{(3)}_{\mathrm{cub}} + \phi^2 \Delta_{A_{1g}} - \phi^2 \Delta_{E_g}$. Crucially, Sai & Vanderbilt's Rayleigh–Ritz expectation values of their own cubic eigenmode $\xi_c$ inside the tetragonal dynamical matrices (`cond-mat/0004372` §III.E, lines 980–987: $85.4i\,\mathrm{cm}^{-1}$ for $A_{2u}$ vs $90i$, and $86.9i\,\mathrm{cm}^{-1}$ for $E_u$ vs $96i$) yield variational penalties $+807\,\mathrm{cm}^{-2}$ ($A_{2u}$) and $+1664\,\mathrm{cm}^{-2}$ ($E_u$, of which $+1368\,\mathrm{cm}^{-2}$ comes from $c_4$ and $+19\,\mathrm{cm}^{-2}$ from $c_{T_{2u}}$, leaving only $+278\,\mathrm{cm}^{-2}$ in the $E_u$ polar block). Both polar penalties are matched simultaneously by $c_2^{\mathrm{cub}} \approx 0.37\text{–}0.39$ at $a_{\mathrm{exp}} = 7.365\,\mathrm{a.u.}$, $\phi = 0$ (consistent with room-temperature cubic INS $c_2 = 0.396$ and with Aschauer & Spaldin `arXiv:1310.6213` §3.4 showing AFD rotation optimizes Sr–O coordination and lowers Sr participation along $c$). Because isotropic $A_{1g}$ AFD stiffening lowers $c_2$ as $\phi$ grows while low-$T$ quantum zero-point fluctuations simultaneously shrink $\phi$ to $2.1^\circ$ and accentuate lighter O motion (`mtrl-th/9509005`), extrapolating $c_2$ from $4.93^\circ$ to $2.1^\circ$ is inherently model-dependent. We therefore construct **Model E1** (retaining Table VI's 3D polar direction $c_2 = +0.3022$, giving $c_2 = +0.2996$ after 5D diagonalization) and **Model E2** (interpolating the $E_g$ splitting around $c_{\mathrm{iso}} = \frac{1}{3}A_{2u} + \frac{2}{3}E_u$ by $(2.1/4.93)^2 = 0.1815$, giving $c_2(E_u) = +0.2826$ and $c_2(A_{2u}) = +0.2738$), and report both transparently as symmetry-scaled model estimates.

### 3. Cubic-Symmetry Forensic Decomposition of `arXiv:2210.05753` DFT Rashba Couplings
In cubic $O_h$ symmetry, a zone-center oxygen displacement $(\mathbf{r}^{\mathrm{O}_x}, \mathbf{r}^{\mathrm{O}_y}, \mathbf{r}^{\mathrm{O}_z})$ induces spin-conserving linear-in-$k$ inter-orbital $t_{2g}$ hopping $t_{xy0}(\mathbf{k})$ parameterized by three symmetry-allowed amplitudes ($A_b$, $A_p$, $A_t$):
$$g_A(\bar{S}_3^{E_u}) = \tfrac{1}{3}(-A_b - A_p + 2A_t), \qquad g_B(\bar{S}_3^{E_u}) = \tfrac{1}{3}(2A_b - A_p - A_t), \qquad g_C(\bar{S}_3^{A_{2u}}) = \tfrac{1}{3}(-A_b + 2A_p - A_t),$$
$$g_A(\bar{S}_5^{E_u}) = \tfrac{1}{2}(-A_b + A_p), \qquad g_B(\bar{S}_5^{E_u}) = \tfrac{1}{2}(A_p - A_t).$$
These obey four zero-parameter cubic-symmetry identities, including $g_A(\bar{S}_3^{E_u}) + g_B(\bar{S}_3^{E_u}) + g_C(\bar{S}_3^{A_{2u}}) = 0$ and $-\frac{1}{2}g_{A,B}(\bar{S}_3^{E_u}) + g_{A,B}(\bar{S}_5^{E_u}) = g_C(\bar{S}_3^{A_{2u}})$. Projecting onto the SOC+AFD bands of `arXiv:2210.05753` Eqs. (10)–(12) ($\xi = 28/3\,\mathrm{meV}$, $\Delta = 17.7\,\mathrm{meV}$, $\theta = -18.53^\circ$) gives exact projection factors $c_A = 2.0000$ ($n=1$) and $c_{BC} = 1.3481$ ($n=2,3$). Extracting all 39 DFT values $\tau^{(\bar{S}_i)}_{n,l}$ from `arXiv:2210.05753` Fig. 4a (reproducing all 27 integer entries of Table II) gives $g_A(\bar{S}_3) + g_B(\bar{S}_3) + g_C(\bar{S}_3) = +41.6\,\mathrm{meV/\AA}$ (vanishing to $\sim 4\%$ of the $\sim 500\,\mathrm{meV/\AA}$ scale), and testing $s_5 = \pm 1$ against all 5 observables yields a least-squares residual of $586.0\,\mathrm{meV/\AA}$ ($s_5 = +1$) vs $26.2\,\mathrm{meV/\AA}$ ($s_5 = -1$), uniquely establishing $\bar{S}_5^{\mathrm{DFT}} = -\bar{S}_5^{\mathrm{Eq.(19)}}$ and traceless amplitudes $(A_b, A_p, A_t) = (+365.8, +136.6, -502.4)\,\mathrm{meV/\AA}$. Inverting via $R_2$ shows that the true $T_{1u}$-Axe coupling $\tau^{(T_{1u}\text{-Axe})}_{1,A} = +272.5\,\mathrm{meV/\AA}$ has the same sign and scale as Slater $\tau^{(\bar{S}_1)}_{1,A} = +214.0\,\mathrm{meV/\AA}$, whereas the giant $-980.1\,\mathrm{meV/\AA}$ coupling belongs to the octopolar silent $T_{2u}$ mode (whose dynamic linear Dresselhaus-like EPC in cubic $\mathrm{KTaO}_3$ was computed explicitly in `arXiv:2510.25655`). Re-evaluating $g^{\mathrm{TO}}_{n,l}$ with properly $O_h\downarrow D_{4h}$-rotated cubic vectors eliminates the spurious $7.36\times$ pairing boost of `arXiv:2210.05753` Eq. (29).

### 4. Scale-Free IR/LST Oscillator-Strength Sum Rule & Cauchy–Schwarz Theorem (Undoped Insulating $\mathrm{SrTiO}_3$ Only)
In undoped centrosymmetric insulating $\mathrm{SrTiO}_3$, the dielectric tensor along a principal polar axis obeys the factorized Lyddane–Sachs–Teller (LST) relation
$$\varepsilon(\omega) = \epsilon_\infty \prod_{\beta=1}^3 \frac{\omega_{\mathrm{LO},\beta}^2 - \omega^2}{\omega_{\mathrm{TO},\beta}^2 - \omega^2} = \epsilon_\infty + \sum_{\alpha=1}^3 \frac{S_\alpha \omega_{\mathrm{TO},\alpha}^2}{\omega_{\mathrm{TO},\alpha}^2 - \omega^2},$$
with $S_\alpha \omega_{\mathrm{TO},\alpha}^2 = \frac{4\pi e^2}{\Omega_0 m_u}|\mathbf{c}_{\mathrm{TO}\alpha}\cdot\mathbf{z}|^2$ and $z_i = \sum_\kappa (Z^*_\kappa / \sqrt{m_\kappa/m_u})\,e_{i,\kappa}$. The dimensionless oscillator-strength fraction
$$f_\alpha \equiv \frac{S_\alpha \omega_{\mathrm{TO},\alpha}^2}{\sum_{\beta=1}^3 S_\beta \omega_{\mathrm{TO},\beta}^2} = \frac{\displaystyle\frac{\prod_\beta(\omega_{\mathrm{LO},\beta}^2 - \omega_{\mathrm{TO},\alpha}^2)}{\prod_{\beta\neq\alpha}(\omega_{\mathrm{TO},\beta}^2 - \omega_{\mathrm{TO},\alpha}^2)}}{\displaystyle\sum_\gamma(\omega_{\mathrm{LO},\gamma}^2 - \omega_{\mathrm{TO},\gamma}^2)} = |\mathbf{c}_{\mathrm{TO}\alpha}\cdot\hat{\mathbf{z}}|^2$$
cancels $\epsilon_\infty$, $\Omega_0$, and $\|\mathbf{z}\|^2$ identically. Since four independent DFPT studies (`cond-mat/9703240`, `arXiv:1506.01781`, `arXiv:2501.17230`) give $\hat{\mathbf{z}} = (-0.9005, -0.1936, -0.3894)$ to $\pm 0.0043$, undoped experimental TO/LO frequencies restrict $\mathbf{c}_{\mathrm{TO1}}$ to a circle on $S^2$ of angular radius $\arccos(r_1)$ around $-\hat{\mathbf{z}}$, yielding the exact Cauchy–Schwarz bounds $r_1|\hat{z}_3| - \sqrt{(1-r_1^2)(1-\hat{z}_3^2)} \le c_3 \le r_1|\hat{z}_3| + \sqrt{(1-r_1^2)(1-\hat{z}_3^2)}$ quoted in `## Result` §2. At $T \le 10\,\mathrm{K}$, $\omega_{\mathrm{LO1}} \to \omega_{\mathrm{TO2}} \approx 21.2\,\mathrm{meV}$ forces $r_2 \to 0$, giving $c_2/c_1 \approx \hat{z}_2/\hat{z}_1 = +0.215$ when $c_3 = 0$. Note why this sum rule is **not** applied to doped $\mathrm{SrTiO}_3$: (i) Devreese *et al.* (`arXiv:1003.1003`, Table I & lines 629–633) explicitly held $\omega_{\mathrm{LO},1..3} = (21.2, 58.4, 98.7)\,\mathrm{meV}$ fixed from undoped/Gervais literature because van Mechelen *et al.* (`arXiv:0712.1607`) did not measure LO frequencies; and (ii) in metals, free-carrier plasma screening couples to LO branches and renormalizes dynamical Born effective charges (`arXiv:2202.02835`, `arXiv:2303.00741`), invalidating the insulating LST sum rule.

### 5. Exact Multi-Bragg-Zone INS Structure Factors (Kinematic Protocol for Pristine & Doped Crystals)
At $T\to 0$ (neglecting Debye–Waller factors), the one-phonon coherent INS structure factor at $\mathbf{Q} = \frac{2\pi}{a}(h,k,l)$ is $F_\alpha(\mathbf{Q}) = \sum_\kappa \frac{b_\kappa}{\sqrt{m_\kappa}}(\hat{\mathbf{Q}}\cdot\mathbf{e}_\alpha^\kappa)e^{i\mathbf{Q}\cdot\boldsymbol{\tau}_\kappa}$, with NIST coherent scattering lengths $b_{\mathrm{Sr}} = 7.02\,\mathrm{fm}$, $b_{\mathrm{Ti}} = -3.438\,\mathrm{fm}$, $b_{\mathrm{O}} = 5.803\,\mathrm{fm}$. Because this relation is purely kinematic, it holds identically in pristine and doped crystals and provides a direct experimental discriminator:
- For $A_{2u}$, all-even (`EE_E`, e.g. $(0,0,2)$) and all-odd (`OO_O`, e.g. $(1,1,1)$) zones satisfy $f_3 \equiv 0$, so $I(1,1,1)/I(0,0,2)$ isolates $c_2/c_1$ cleanly ($0.448$ pure $\bar{S}_1$, $0.546$ Table V $A_{2u}$, $0.574$ Table VI $E_u$ polar block, $0.619$ Harada), while comparing `EE_O` $(0,0,1)$ against `EO_E` $(0,1,2)$ flips the sign of $c_3$'s interference.
- For $E_u$ ($\hat{\mathbf{n}}_p \parallel [1\bar{1}0]$), $I(1,-1,1)/I(2,-2,0)$ cleanly distinguishes $c_2$ ($0.3828$ for Table VI, $0.3821$ for Model E1, $0.3770$ for Model E2, vs $0.3636$ for deprecated Model E0); mixed in-plane parity zones ($(2,-1,0)$, $(1,0,0)$) isolate $\bar{S}_5$ ($f_5 = -1.451\,\mathrm{fm}/\sqrt{\mathrm{u}}$ at $(1,0,0)$); and half-integer $R$-point reflections ($(\frac{3}{2},\frac{1}{2},\frac{1}{2})$) strictly extinguish all $\Gamma$-derived coordinates (up to $O(\phi)$ AFD oxygen shifts) while isolating $\bar{S}_4$ ($f_4 = -0.424\,\mathrm{fm}/\sqrt{\mathrm{u}}$).

### 6. Reconstructed Table V FCM, $\mathrm{SrTiO}_3$-Native RPA Screening, and Unverified Surrogate Doping Model
Nearest-$O(3)$ polar orthonormalization of Sai & Vanderbilt Table V (`cond-mat/0004372`, `90i, 157, 515 cm^-1`) uniquely reconstructs the full $5\times 5$ $I4/mcm$ $A_{2u}$ force-constant matrix $C^{A_{2u}}_{ij} = \sqrt{m_i m_j} D^{A_{2u}}_{ij}$ (acoustic sum rule $<10^{-12}\,\mathrm{eV/\AA}^2$), whose entries $(C_{\mathrm{Sr,Sr}}, C_{\mathrm{Ti,Ti}}, C_{\mathrm{O}_\parallel,\mathrm{O}_\parallel}, C_{\mathrm{O}_\parallel,\mathrm{O}_\perp}) = (3.94, 1.48, 10.13, -5.28)\,\mathrm{eV/\AA}^2$ lie between Benedek & Birol's undoped $\mathrm{BaTiO}_3$ and $\mathrm{CaTiO}_3$.

For electron doping ($x = n/n_{\mathrm{f.u.}}$, $n_{\mathrm{f.u.}} = a^{-3} = 1.6793\times 10^{22}\,\mathrm{cm}^{-3}$):
1. **$\mathbf{G}=0$ macroscopic field:** Strictly zero for transverse modes at all $n$ (`arXiv:2202.02835`).
2. **$\mathbf{G}\neq 0$ Lindhard–RPA dipole-dipole screening ($\mathrm{SrTiO}_3$-native):** Our 3D Ewald–Yukawa sum (verified $\eta$-invariant to $1.47\times 10^{-6}$ and reproducing the exact Lorentz sum $-4\pi/(3a^3) = -0.070344\,\mathrm{\AA}^{-3}$) demonstrates that static Yukawa–TF screening breaks down ($+215.0\,\mathrm{meV}^2$ at $0.1\%$) because $G_{\min} \gg 2k_F$. Evaluating the absolutely convergent Lindhard–RPA sum $q_{\mathrm{RPA}}^2(\mathbf{G}) = q_{\mathrm{TF}}^2 F_{\mathrm{Lind}}(G/2k_F)$ gives $dD^{\mathrm{RPA}}/dx = (+452.6, -94.6, +973.2)\,\mathrm{meV}^2/(\mathrm{e/f.u.})$ for $(1,1)$, $(2,2)$, $(1,3)$—only $12.3\%$ of Park & Chung's (`arXiv:2503.10372`) cubic $\mathrm{SrTiO}_3$ DFPT slope ($3694.5$) and $15.0\%$ of experimental $4\,\mathrm{K}$ $\mathrm{SrTiO}_3$ ($3022.8$).
3. **Unverified surrogate-material doping model (`arXiv:1511.06187` BTO/CTO):** Projecting Benedek & Birol's cubic jellium-doped $\mathrm{BaTiO}_3$ ($x=0\to 0.20$) and $\mathrm{CaTiO}_3$ ($x=0\to 0.15, 0.30$) FCMs onto the $\mathrm{SrTiO}_3$ basis gives midpoint $dD/dx$: $(1,1) = +5247.8$, $(2,2) = -141.4$, $(3,3) = +1928.3$, $(1,3) = +2342.9\,\mathrm{meV}^2/(\mathrm{e/f.u.})$. Because this surrogate is derived from cubic $\mathrm{BaTiO}_3$/$\mathrm{CaTiO}_3$ rather than tetragonal $\mathrm{SrTiO}_3$ and overestimates $\mathrm{SrTiO}_3$'s soft-mode slope by $1.32\text{–}1.69\times$, the trajectories obtained by diagonalizing $D_0 + x\,(dD/dx)$ (and the $\gamma_n^{\mathrm{exp}}$-rescaled sensitivity variant with factor $0.6179$, plus VCA mass/AFD-tilt checks at $2\%$ Nb/La and QPE anchoring sensitivity) are presented strictly as unverified model estimates.

## Verification

All calculations, identities, bounds, reconstructions, and assertions are verified by the self-contained script `/workspace/submission/PC-006676/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network or external file I/O). Executed standalone from `/tmp` (`cd /tmp && OMP_NUM_THREADS=48 OPENBLAS_NUM_THREADS=48 python3 /workspace/submission/PC-006676/verify.py`), it exits with code `0` in `0.46 s` with the following verbatim output:

```text
====================================================================================
PC-006676 VERIFICATION SUITE (Revision 1)
====================================================================================

--- SECTION 1: Exact I4/mcm Symmetry Basis, O_h->D_4h Rotation & SV Tables V/VI ---
Lattice constant a = 3.905 A, n_f.u. = 1.6793e+22 cm^-3
kappa_1 = 1.002741, kappa_2 = 1.094102
Reduced masses mu_i [u] and pure-mode coefficients phi_i = 1/sqrt(mu_i):
  S1: mu_1 = 23.96626 u,  sqrt(mu_1) = 4.89553,  1/sqrt(mu_1) = 0.204268
  S2: mu_2 = 45.77867 u,  sqrt(mu_2) = 6.76599,  1/sqrt(mu_2) = 0.147798
  S3: mu_3 = 10.66627 u,  sqrt(mu_3) = 3.26593,  1/sqrt(mu_3) = 0.306192
  S4: mu_4 = 11.96675 u,  sqrt(mu_4) = 3.45930,  1/sqrt(mu_4) = 0.289076
  S5: mu_5 =  7.99970 u,  sqrt(mu_5) = 2.82837,  1/sqrt(mu_5) = 0.353560
Orthonormality max error |(e0,e1,e2,e3)^T(e0,e1,e2,e3) - I| = 2.22e-16
Exact O_h->D_4h identity max|S3_cubic^[1-10] - (-1/2 S3^Eu + S5^Eu)| = 2.78e-17

Published Sai & Vanderbilt (cond-mat/0004372) I4/mcm LDA Tables V & VI (phi=4.93 deg, c/a=1.004):
  Table V  A2u (90i cm^-1) raw    c_(S1,S2,Axe)       = [0.9703 0.2393 0.0345]
  Table V  A2u (90i cm^-1) O(3)   c_(S1,S2,Axe)       = [0.9703 0.2393 0.0343] (soft shift 2.16e-04, 3x3 max 7.49e-04)
  Table VI Eu  (96i cm^-1) raw    norm=0.9996, acoustic overlap=+0.0007
  Table VI Eu  (96i cm^-1) Gast   c_(S1,S2,S3E,S4,S5E)= [ 0.9491  0.301  -0.0003 -0.086   0.034 ]
  Table VI Eu  (96i cm^-1) Cubic  c_(S1,S2,Axe,S4,T2u)= [ 0.9491  0.301   0.0296 -0.086   0.0168]
  Table VI Eu  polar-3D unit vec  c_(S1,S2,Axe)       = [0.9528 0.3022 0.0297] [c2(Eu)-c2(A2u) = +0.0629]
  Table VI Eu  (240 cm^-1) raw    (c3_Eu, c5_Eu)      = (+0.8665, +0.4975)
  Table VI Eu  (240 cm^-1) Cubic  (c_Axe, c_T2u)      = (-0.0024, +0.9991) [T2u weight = 99.83%]
  Table VI Eu  (419 cm^-1)        c4 (TyR)            = +0.9951 [TyR weight = 99.02%]

Rayleigh-Ritz diagnostic of SV Sec. III.E (<xi_c|Phi_T|xi_c>: A2u=85.4i, Eu=86.9i cm^-1):
  A2u polar penalty = +807 cm^-2; Eu total = +1664 cm^-2 (c4: +1368, T2u: +19, polar block: +278 cm^-2)
  If c3_cub=+0.01: implied c2_cub from A2u = 0.373, from Eu polar = 0.369
  If c3_cub=+0.02: implied c2_cub from A2u = 0.383, from Eu polar = 0.383
  If c3_cub=+0.03: implied c2_cub from A2u = 0.388, from Eu polar = 0.387

Comparison of Published SV Table VI Eu (4.93 deg) & Symmetry-Scaled phi=2.1 deg Models:
  Eg-only O(phi^2) isotropic midpoint c_iso = [0.9591 0.2814 0.0313] -> at 2.1 deg: A2u c2=0.2738, Eu c2=0.2852
  Model                          |     c1     c2  c_Axe     c4  c_T2u |   e_Sr e_Ti_p e_Ti_n e_Ox_p e_Ox_n e_Oz_p |  M_ZV M_TiO
  SV Table VI Eu (LDA 4.93 deg)  | +0.9491 +0.3010 +0.0296 -0.0860 +0.0168 | -0.218 -0.525 -0.086 +0.472 +0.024 +0.472 | 20.69 26.61
  Model E1 (Tab VI pol, 2.1 deg) | +0.9529 +0.2996 +0.0298 -0.0368 +0.0027 | -0.217 -0.528 -0.037 +0.478 +0.019 +0.463 | 20.64 26.39
  Model E2 (Eg interp, 2.1 deg)  | +0.9580 +0.2826 +0.0311 -0.0370 +0.0028 | -0.204 -0.540 -0.037 +0.476 +0.020 +0.460 | 20.75 26.11
  Model E0 (prev A2u-pol, 2.1d)  | +0.9701 +0.2372 +0.0344 -0.0374 +0.0028 | -0.171 -0.571 -0.037 +0.469 +0.022 +0.451 | 21.10 25.46
  SV Table VI Eu (4.93 deg) : Gast c=[ 0.9491  0.301  -0.0003 -0.086   0.034 ], phi=[ 0.1939  0.0445 -0.0001 -0.0249  0.012 ]
    u_rel par (Sr,Ti,Ox,Oz)=(-0.120,-0.391,+0.609,+0.609), perp (Ti,Ox)=(-0.064,+0.031)
  Model E1 (2.1 deg)        : Gast c=[ 0.9529  0.2996 -0.0125 -0.0368  0.0272], phi=[ 0.1946  0.0443 -0.0038 -0.0106  0.0096]
    u_rel par (Sr,Ti,Ox,Oz)=(-0.119,-0.392,+0.615,+0.595), perp (Ti,Ox)=(-0.027,+0.025)

--- SECTION 2: Forensic Audit of 2210.05753 DFT Rashba Couplings (Undoped) ---
Table II of 2210.05753 (all 27 integer entries): EXACTLY REPRODUCED.
t2g projection factors: theta = -18.53 deg, c_A = 2.0000, c_BC = 1.3481
Zero-parameter O_h traceless identity g_A(S3)+g_B(S3)+g_C(S3) = +41.6 meV/A (vs scale ~500)
O_h 5-observable consistency residual: s5=+1 gives 586.0, s5=-1 gives 26.2 meV/A
  Traceless (A_b, A_p, A_t) for s5=-1 = (+365.8, +136.6, -502.4) meV/A

Decomposed Eu Rashba couplings tau [meV/A] (T1u-Axe vs T2u-silent vs A2u S3):
  n=1: l=A: Axe=+272.5, T2u=-980.1 | l=B: Axe=  -5.0, T2u= +66.4 | l=C(A2u):  +15.0
  n=2: l=A: Axe=-215.0, T2u=+765.0 | l=B: Axe=-162.5, T2u=-688.5 | l=C(A2u): +205.0
  n=3: l=A: Axe=+105.0, T2u=-343.5 | l=B: Axe=+162.5, T2u=+688.5 | l=C(A2u): -205.0

Re-evaluated Eu Rashba couplings (undoped DFT tau, k_F a = 0.3, hbar*omega_Eu = 1.0 meV):
  Model                      |    g1A    g2A    g3A |    g1B    g2B    g3B | tau_R[meV/A] | lam/lam_S1
  Pure Slater S1             | +18.96 -21.26 +11.52 | +10.81 -12.58 +14.71 |       +214.0 |      1.000
  Harada N (unrot)           | +21.29 -22.28 +11.98 |  +9.78 -15.79 +17.76 |       +240.4 |      1.261
  Harada N (O_h rot)         | +22.06 -22.87 +12.26 |  +9.74 -15.58 +17.54 |       +249.0 |      1.354
  Vogt R (2210.05753 ERR)    | +51.42 -46.53 +22.91 |  +8.46  +6.68  -4.62 |       +580.4 |      7.355
  Vogt R (O_h rot)           |  +7.79 -12.35  +7.12 | +10.72  -5.55  +7.62 |        +87.9 |      0.169
  Vogt +0.08 (O_h rot)       | +26.70 -27.27 +14.41 | +10.37 -16.83 +18.89 |       +301.3 |      1.983
  Gast DFT (unrot)           | +45.13 -41.48 +20.69 |  +8.91  +0.24  +1.84 |       +509.5 |      5.667
  Gast DFT (O_h rot)         | +12.41 -15.85  +8.85 | +10.60  -8.94 +11.01 |       +140.1 |      0.429
  SV Table VI Eu (4.93 deg)  | +19.03 -20.78 +11.33 | +10.14 -16.88 +18.89 |       +214.8 |      1.008
  Model E1 (TabVI pol,2.1d)  | +21.57 -22.77 +12.24 | +10.09 -15.71 +17.73 |       +243.5 |      1.294
  Model E1 (opp c4 phase)    | +22.54 -23.51 +12.59 | +10.13 -15.82 +17.84 |       +254.4 |      1.413
  Model E2 (Eg interp,2.1d)  | +21.52 -22.78 +12.25 | +10.15 -15.64 +17.67 |       +242.9 |      1.289
  Model E0 (prev A2u-pol)    | +21.37 -22.77 +12.26 | +10.31 -15.42 +17.49 |       +241.2 |      1.270

--- SECTION 3: Scale-Free IR/LST Sum Rule & Cauchy-Schwarz (UNDOPED SrTiO3 ONLY) ---
  Zhong1994 (LDA)   : z_hat = (-0.8987, -0.1969, -0.3919), ||z||^2 = 3.6350 e^2/u
  LaSota1997 (LAPW) : z_hat = (-0.9024, -0.1897, -0.3869), ||z||^2 = 4.0205 e^2/u
  Tadano2015 (PBEs) : z_hat = (-0.8989, -0.1923, -0.3938), ||z||^2 = 3.8401 e^2/u
  Coveney2025 (LDA) : z_hat = (-0.9019, -0.1954, -0.3851), ||z||^2 = 3.7218 e^2/u
  Mean DFPT z_hat   : (-0.9005, -0.1936, -0.3894), max spread = 0.0043

Scale-free UNDOPED experimental projections r_a = |c_TOa . z_hat|:
  300 K (Servoin/Vogt cm^-1)  : r = (0.8946, 0.2196, 0.3891)  [f1 = 0.8003, f3 = 0.1514]
  300 K (Coveney2025 meV)     : r = (0.8941, 0.2227, 0.3885)  [f1 = 0.7995, f3 = 0.1509]
  10 K Eu (LO1=171.5,TO2=171) : r = (0.9233, 0.0000, 0.3840)  [f1 = 0.8525, f3 = 0.1475]
  10 K A2u(LO1=171.5,TO2=171) : r = (0.9233, 0.0000, 0.3842)  [f1 = 0.8524, f3 = 0.1476]

Exact Cauchy-Schwarz bounds on c3 and phi3 = c3/sqrt(mu3) (UNDOPED SrTiO3):
  10 K (r1=0.921)             : c3 in [-0.0002, +0.7175]  ==>  phi3 in [-0.0001, +0.2197]
  10 K conservative (r1=0.905): c3 in [-0.0394, +0.7442]  ==>  phi3 in [-0.0121, +0.2279]
  300 K (r1=0.8946)           : c3 in [-0.0632, +0.7600]  ==>  phi3 in [-0.0194, +0.2327]

Undoped polar eigenvector comparison (mass-normalized e_j, relative u_j, modal masses, undoped IR test):
  Model                    |   e_Sr   e_Ti  e_O_p  e_O_z |   u_Sr   u_Ti   u_Op   u_Oz |  M_ZV M_TiO |  |c.z|     f1
  Pure Slater S1           | +0.000 -0.708 +0.408 +0.408 | +0.000 -0.501 +0.499 +0.499 | 24.00 23.97 | 0.9005 0.8109
  Harada1970 INS (N)       | -0.286 -0.456 +0.485 +0.490 | -0.163 -0.352 +0.646 +0.653 | 20.14 28.43 | 0.9053 0.8195
  Vogt1988 HR (-0.08)      | +0.075 -0.730 +0.468 +0.151 | +0.041 -0.538 +0.597 +0.193 | 24.97 25.98 | 0.7440 0.5536
  Gast2023 DFT (-0.06)     | -0.069 -0.644 +0.505 +0.265 | -0.037 -0.467 +0.633 +0.332 | 22.23 25.16 | 0.8208 0.6736
  IR-silent-TO2 (10K)      | -0.152 -0.589 +0.458 +0.458 | -0.081 -0.426 +0.574 +0.574 | 21.33 25.07 | 0.9211 0.8484
  SV Table V A2u (4.93d)   | -0.173 -0.570 +0.449 +0.491 | -0.093 -0.415 +0.567 +0.620 | 21.07 25.45 | 0.9335 0.8714
  SV Table VI Eu polar3D   | -0.218 -0.527 +0.462 +0.498 | -0.120 -0.391 +0.593 +0.640 | 20.61 26.40 | 0.9280 0.8613
  5D Eu IR projections: SV Table VI r1(5D)=0.9245 (f1=0.8546); Model E1 r1(5D)=0.9277, r1(3D)=0.9283

UNDOPED 3D IR-circle (r1=0.921, c4=c_T2u=0, undoped DFT tau) bounds on tau_R:
  [Scope: undoped insulating SrTiO3 ONLY; does NOT constrain doped metallic crystals.]
  Entire 3D IR circle (unrestricted):   tau_R in [231.2, 460.6] meV/A
  Slater-dominated (c1>=0.85,|c3|<=0.10): c2 in [-0.063, +0.465], c3 in [-0.000, +0.100]
    M_ZV in [19.91, 24.98] u, tau_R in [231.2, 286.2] meV/A
  Unconstrained 5D Eu norm (with T2u):  ||tau_R||_5D = 1551.8 meV/A [cub5 weights = [  214.    123.    408.5   148.6 -1469.1]]

--- SECTION 4: Multi-Bragg-Zone INS Structure Factors (NIST b_coh; Pristine & Doped Protocol) ---
A2u basis sensitivities F_INS(Q) = f1*c1 + f2*c2 + f3*c3 [fm/sqrt(u)] (Q_hat || [001] factor omitted):
  EE_E (0,0,2)  : (f1, f2, f3) = (+2.1272, +0.4440, +0.0000)
  OO_O (1,1,1)  : (f1, f2, f3) = (-1.4240, -0.9293, -0.0000)
  EE_O (0,0,1)  : (f1, f2, f3) = (+0.9435, +0.7090, -2.3691)
  OO_E (1,1,2)  : (f1, f2, f3) = (-0.2403, -1.1943, +2.3691)
  EO_E (0,1,2)  : (f1, f2, f3) = (+0.9435, +0.7090, +1.1846)
  EO_O (0,1,1)  : (f1, f2, f3) = (-0.2403, -1.1943, -1.1846)
Predicted A2u / cubic INS intensity ratios |F(Q)|^2 / |F(0,0,2)|^2:
  Pure Slater S1          : 1.0000  0.4481  0.1967  0.0128  0.1967  0.0128
  Harada1970 INS (N)      : 1.0000  0.6194  0.2849  0.1029  0.2930  0.1078
  Vogt1988 HR (-0.08)     : 1.0000  0.4054  0.5244  0.1302  0.0694  0.0099
  Gast2023 DFT (-0.06)    : 1.0000  0.4868  0.4706  0.1473  0.1272  0.0030
  IR-silent-TO2 (10K)     : 1.0000  0.5337  0.2431  0.0500  0.2431  0.0500
  SV Table V A2u (4.93d)  : 1.0000  0.5463  0.2140  0.0407  0.2691  0.0665
  SV Table VI Eu polar3D  : 1.0000  0.5743  0.2329  0.0578  0.2824  0.0837

Eu INS structure factor sensitivities & |F|^2 [fm^2/u] (SV Table VI vs Model E1 vs Model E2 vs E0):
  Zone                 | f_Eu (S1..S5)                        |   TabVI  Mod E1  Mod E2  Mod E0
  (2,-2,0) par-only    | [+2.127 +0.444 +0.000 +0.000 -0.000] | 4.63384 4.66574 4.68023 4.70455
  (1,-1,1) par-only    | [-1.163 -0.759 -0.000 +0.000 -0.000] | 1.77405 1.78279 1.76442 1.71064
  (2,-1,0) mix S5      | [+0.895 +0.673 +1.124 +0.000 +0.649] | 1.15296 1.11926 1.10494 1.06395
  (1, 0,0) mix S5      | [+0.667 +0.501 +0.838 +0.000 -1.451] | 0.53955 0.54164 0.53113 0.50205
  (1.5,0.5,0.5) R-S4   | [+0.000 +0.000 +0.000 -0.424 +0.000] | 0.00133 0.00024 0.00025 0.00025
  Diagnostic ratio I(1,-1,1)/I(2,-2,0) separating c2: TabVI=0.3828, E1=0.3821, E2=0.3770, E0=0.3636

--- SECTION 5: Reconstructed Table V A2u FCM & SrTiO3-Native Lindhard-RPA Screening ---
Reconstructed Sai & Vanderbilt Table V I4/mcm A2u FCM [eV/A^2] (Sr, Ti, O_par, O_perp, O_perp):
[[ 3.94 -2.96 -1.28  0.15  0.15]
 [-2.96  1.48  1.71 -0.11 -0.11]
 [-1.28  1.71 10.13 -5.28 -5.28]
 [ 0.15 -0.11 -5.28  2.62  2.62]
 [ 0.15 -0.11 -5.28  2.62  2.62]]

Ewald-Yukawa eta-invariance err = 1.47e-06, Lorentz T_00 = -0.070344 (exact -0.070344)
At n=1.7e19 cm^-3 (0.1%): Naive Yukawa-TF dD(1,1) = +215.0 meV^2 (grossly overestimates exp ~+3-5 meV^2)
At n=1.7e19 cm^-3 (0.1%): Exact Lindhard-RPA dD(1,1) = +0.46, dD(1,3) = +0.98 meV^2
SrTiO3-native Lindhard-RPA slope dD_RPA/dx [meV^2/(e/f.u.)] (m*=1.5 m_e):
  (1,1) = +452.6  [12.3% of Park-Chung STO DFT 3694.5; 15.0% of exp STO 3022.8]
  (1,3) = +973.2,  (2,2) =  -94.6

--- SECTION 6: UNVERIFIED SURROGATE-MATERIAL MODEL ESTIMATE (BTO/CTO dC/dx) ---
WARNING: Uses cubic BaTiO3/CaTiO3 jellium dC/dx (Benedek & Birol 1511.06187), NOT doped
         tetragonal SrTiO3 DFPT. Presented as an unverified model estimate only; does NOT
         rule out eigenvector rotation as a contributor to tau_R(n) in 2606.03908.

Surrogate BTO/CTO DFT doping derivative dD_sym/dx [meV^2 / (e/f.u.)]:
  BaTiO3 (0->0.20): (1,1)=+4953.4, (2,2)=-146.1, (3,3)=+1998.7, (1,3)=+2326.9
  CaTiO3 (0->0.15): (1,1)=+6142.4, (2,2)=-128.9, (3,3)=+2035.0, (1,3)=+2483.8
  CaTiO3 (0->0.30): (1,1)=+5542.1, (2,2)=-136.7, (3,3)=+1857.9, (1,3)=+2358.9
  BTO-CTO midpoint: (1,1)=+5247.8, (2,2)=-141.4, (3,3)=+1928.3, (1,3)=+2342.9
  Slope comparison vs actual SrTiO3:
    BTO-CTO surrogate dw1^2/dx: A2u=5096.2 (gamma_n=3.03e-19), Eu(TabVI)=4891.7 (gamma_n=2.91e-19 meV^2 cm^3)
    Park & Chung (2503.10372) cubic STO LDA: gamma_n=2.20e-19 (3694.5 at a=3.905 A; 3825.3 at a0=3.860 A)
    Experimental 4 K STO:                    gamma_n=1.80e-19 (3022.8 meV^2/(e/f.u.))
    Surrogate overestimate ratio: 1.38x (A2u) / 1.32x (Eu) vs STO DFT; 1.69x / 1.62x vs exp STO!

6A. [UNVERIFIED SURROGATE MODEL] A2u trajectory (SV Table V + BTO-CTO dD/dx):
   n [cm^-3]   x[%] |     w1[BTO,MID,CTO] |      c1      c2      c3 |   e_Sr   e_Ti   e_Op   e_Oz |  M_ZV
    0.00e+00  0.000 | [ 2.00,  2.00,  2.00] | +0.9703 +0.2393 +0.0343 | -0.173 -0.570 +0.449 +0.491 | 21.07
    2.00e+18  0.012 | [ 2.14,  2.15,  2.17] | +0.9702 +0.2397 +0.0342 | -0.173 -0.569 +0.450 +0.491 | 21.06
    7.20e+18  0.043 | [ 2.46,  2.49,  2.56] | +0.9700 +0.2406 +0.0340 | -0.174 -0.569 +0.450 +0.491 | 21.06
    1.70e+19  0.101 | [ 2.98,  3.03,  3.16] | +0.9696 +0.2424 +0.0337 | -0.175 -0.568 +0.450 +0.491 | 21.04
    3.40e+19  0.202 | [ 3.71,  3.78,  4.00] | +0.9688 +0.2455 +0.0330 | -0.177 -0.566 +0.451 +0.492 | 21.02
    1.50e+20  0.893 | [ 6.83,  7.00,  7.52] | +0.9628 +0.2688 +0.0284 | -0.194 -0.550 +0.457 +0.492 | 20.84
    3.40e+20  2.025 | [ 9.97, 10.22, 10.99] | +0.9487 +0.3155 +0.0204 | -0.228 -0.517 +0.468 +0.493 | 20.53
    8.40e+20  5.002 | [15.00, 15.35, 16.34] | +0.8599 +0.5105 -0.0049 | -0.369 -0.359 +0.497 +0.491 | 19.93
    1.60e+21  9.528 | [18.42, 18.61, 19.07] | +0.5034 +0.8631 -0.0402 | -0.624 +0.065 +0.465 +0.416 | 23.56

6B. [UNVERIFIED SURROGATE MODEL] Eu trajectory (Model E1 Table-VI polar block, phi=2.1 deg, unscaled BTO-CTO):
   n [cm^-3]  w_Eu |      c1      c2   c3_Eu      c4   c5_Eu |   e_Sr e_Ti_p e_Ti_n e_Ox_p e_Ox_n e_Oz_p |  M_ZV tau_R*
    0.00e+00  1.00 | +0.9529 +0.2996 -0.0125 -0.0368 +0.0272 | -0.217 -0.528 -0.037 +0.478 +0.019 +0.463 | 20.64 +243.5
    2.00e+18  1.26 | +0.9528 +0.3000 -0.0125 -0.0368 +0.0271 | -0.217 -0.528 -0.037 +0.478 +0.019 +0.463 | 20.64 +243.5
    7.20e+18  1.76 | +0.9524 +0.3011 -0.0124 -0.0368 +0.0269 | -0.218 -0.527 -0.037 +0.479 +0.019 +0.463 | 20.63 +243.4
    1.70e+19  2.44 | +0.9518 +0.3032 -0.0122 -0.0368 +0.0266 | -0.219 -0.525 -0.037 +0.479 +0.019 +0.464 | 20.62 +243.4
    3.40e+19  3.30 | +0.9506 +0.3069 -0.0118 -0.0367 +0.0260 | -0.222 -0.523 -0.037 +0.479 +0.018 +0.465 | 20.59 +243.3
    1.50e+20  6.64 | +0.9415 +0.3340 -0.0094 -0.0366 +0.0218 | -0.241 -0.503 -0.037 +0.482 +0.015 +0.471 | 20.44 +242.7
    3.40e+20  9.83 | +0.9213 +0.3868 -0.0051 -0.0361 +0.0146 | -0.280 -0.463 -0.036 +0.487 +0.010 +0.481 | 20.19 +241.4
    8.40e+20 14.71 | +0.8137 +0.5803 +0.0074 -0.0324 -0.0072 | -0.419 -0.292 -0.032 +0.493 -0.005 +0.502 | 20.04 +232.6
    1.60e+21 17.79 | +0.5054 +0.8617 +0.0219 -0.0200 -0.0342 | -0.623 +0.063 -0.020 +0.441 -0.024 +0.467 | 23.53 +191.9
  (*tau_R evaluated with UNDOPED DFT tau_A; carrier-dependent doped EPC not included.)

6C. [SENSITIVITY CHECK] Model E1 Eu with BTO-CTO dD/dx rescaled by 0.6179 to match exp STO gamma_n:
  n=3.40e+19: w_Eu= 2.67 meV, c_g=(+0.9515,+0.3040,-0.0121,-0.0368,+0.0265), M_ZV=20.61 u, tau_R*=+243.4
  n=1.50e+20: w_Eu= 5.27 meV, c_g=(+0.9463,+0.3202,-0.0106,-0.0367,+0.0239), M_ZV=20.51 u, tau_R*=+243.0
  n=3.40e+20: w_Eu= 7.81 meV, c_g=(+0.9360,+0.3495,-0.0081,-0.0365,+0.0196), M_ZV=20.35 u, tau_R*=+242.3
  n=8.40e+20: w_Eu=11.96 meV, c_g=(+0.8937,+0.4471,-0.0008,-0.0353,+0.0072), M_ZV=20.01 u, tau_R*=+239.5
  n=1.60e+21: w_Eu=15.64 meV, c_g=(+0.7610,+0.6478,+0.0111,-0.0304,-0.0138), M_ZV=20.32 u, tau_R*=+226.9

Dilute-regime surrogate-model shift (n <= 3.4e19 cm^-3; UNVERIFIED, does NOT settle 2606.03908):
  Unscaled BTO-CTO surrogate (Model E1): max |Delta c_i| = 0.0073, |Delta tau_R*/tau_R*| = 0.069%

6D. Substitutional VCA mass & AFD-tilt sensitivity at x = 2.0% (n = 3.36e20 cm^-3, Model E1):
  Nb-doped VCA: m_B = 48.768 u (+1.88%), mu1 = 24.190 u (+0.93%), phi_AFD = 2.31 deg
    Eu c_(S1..S5) with AFD tilt shift = [ 0.9221  0.3847 -0.0047 -0.0397  0.0151] (c4 vs fixed-phi 2% jellium: +9.9%)
  La-doped VCA: m_A = 88.646 u (+1.17%), mu2 = 46.057 u (+0.61%)

6E. Undoped QPE anchoring sensitivity (pure-Slater shift dS1=139.4 meV^2 on raw SV Table V LDA):
  Undoped A2u c = [0.9471 0.3195 0.0307]  -->  surrogate n=1.6e21 cm^-3 c = [ 0.419   0.9069 -0.0435]

====================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 0.46 s.
====================================================================================
```

## Sources

Every reference below was downloaded and opened directly during this investigation:

1. M. N. Gastiasoro, M. E. Temperini, P. Barone, and J. Lorenzana, *Generalized Rashba electron-phonon coupling and superconductivity in strontium titanate*, Phys. Rev. Research **5**, 023177 (2023), https://arxiv.org/abs/2210.05753 (LaTeX source & `figure-tau.pdf`).
2. N. Somun, L. Rogić, I. Khayr, E. Tafra, M. Basletić, A. Kundu, J. Dzian, F. Le Mardelé, M. Orlita, M. Greven, B. Büchner, A. Alfonsov, M. N. Gastiasoro, A. Klein, and D. Pelc, *Spin-chiral electron-phonon coupling in metallic strontium titanate* (2026), https://arxiv.org/abs/2606.03908 (PDF, 20 pages).
3. N. Sai and D. Vanderbilt, *First-principles study of ferroelectric and antiferrodistortive instabilities in tetragonal $\mathrm{SrTiO}_3$*, Phys. Rev. B **62**, 13942 (2000), https://arxiv.org/abs/cond-mat/0004372 (LaTeX source, Tables I–VII & §III.E).
4. C. LaSota, C.-Z. Wang, R. Yu, and H. Krakauer, *Ab initio linear response study of $\mathrm{SrTiO}_3$*, Ferroelectrics **194**, 109 (1997), https://arxiv.org/abs/cond-mat/9703240 (LaTeX source, Table II citing Zhong, King-Smith & Vanderbilt 1994).
5. W. Zhong and D. Vanderbilt, *Effect of quantum fluctuations on structural phase transitions in $\mathrm{SrTiO}_3$ and $\mathrm{BaTiO}_3$*, Phys. Rev. B **53**, 5047 (1996), https://arxiv.org/abs/mtrl-th/9509005 (LaTeX source).
6. D. Vanderbilt and W. Zhong, *First-principles theory of structural phase transitions for perovskites: Competing instabilities*, Ferroelectrics **206–207**, 181 (1998), https://arxiv.org/abs/cond-mat/9702198 (LaTeX source, Table I).
7. A. Antons, J. B. Neaton, K. M. Rabe, and D. Vanderbilt, *Tunability of the dielectric response of epitaxially strained $\mathrm{SrTiO}_3$ from first principles*, Phys. Rev. B **71**, 024102 (2005), https://arxiv.org/abs/cond-mat/0407077 (LaTeX source, Table I).
8. T. Tadano and S. Tsuneyuki, *Self-consistent phonon calculations of lattice dynamical properties in cubic $\mathrm{SrTiO}_3$ with first-principles anharmonic force constants*, Phys. Rev. B **92**, 054301 (2015), https://arxiv.org/abs/1506.01781 (LaTeX source).
9. N. A. Benedek and T. Birol, *'Ferroelectric' metals reexamined: fundamental mechanisms and design considerations for new materials*, J. Mater. Chem. C **4**, 4000 (2016), https://arxiv.org/abs/1511.06187 (LaTeX source, $\mathrm{BaTiO}_3$ & $\mathrm{CaTiO}_3$ cubic jellium FCMs).
10. H. Park and S. B. Chung, *Effects of homogeneous doping on the electron-phonon coupling in $\mathrm{SrTiO}_3$* (2025), https://arxiv.org/abs/2503.10372 (LaTeX source, cubic jellium LDA $\mathrm{SrTiO}_3$ DFPT).
11. K. Ikaida, S. Onari, H. Kontani, and Y. Ōno, *Carrier Density Dependence of Superconducting Transition Temperature in Electron-doped $\mathrm{SrTiO}_3$ Based on the First-principles Calculations* (2025), https://arxiv.org/abs/2509.10881 (LaTeX source, tetragonal PBE $\mathrm{SrTiO}_3$ DFPT).
12. U. Aschauer and N. A. Spaldin, *Competition and cooperation between antiferrodistortive and ferroelectric instabilities in $\mathrm{SrTiO}_3$*, J. Phys.: Condens. Matter **26**, 122203 (2014), https://arxiv.org/abs/1310.6213 (LaTeX source & `figure6.pdf`).
13. T. Esswein and N. A. Spaldin, *Ferroelectric, quantum paraelectric or paraelectric? Calculating the evolution from $\mathrm{BaTiO}_3$ to $\mathrm{SrTiO}_3$ to $\mathrm{KTaO}_3$ using a single-particle quantum-mechanical description of the ions*, Phys. Rev. Research **4**, 033020 (2022), https://arxiv.org/abs/2112.11284 (LaTeX source, Table II).
14. C. Verdi, L. Ranalli, C. Franchini, and G. Kresse, *Quantum paraelectricity and structural phase transitions in strontium titanate beyond density-functional theory*, Phys. Rev. Materials **7**, L030801 (2023), https://arxiv.org/abs/2211.09616 (LaTeX source).
15. Y. Wang, X. Liu, J. D. Burton, S. S. Jaswal, and E. Y. Tsymbal, *Ferroelectric instability under screened Coulomb interactions*, Phys. Rev. Lett. **109**, 247601 (2012), https://arxiv.org/abs/1208.5830 (PDF).
16. F. Macheda, P. Barone, and F. Mauri, *Electron-phonon interaction and longitudinal-transverse phonon splitting in doped semiconductors*, Phys. Rev. Lett. **129**, 185902 (2022), https://arxiv.org/abs/2202.02835 (LaTeX source).
17. G. Marchese, F. Macheda, L. Binci, M. Calandra, P. Barone, and F. Mauri, *Born effective charges and vibrational spectra in super and bad conducting metals*, Nature Physics **20**, 88 (2024), https://arxiv.org/abs/2303.00741 (LaTeX source).
18. J. L. M. van Mechelen, D. van der Marel, C. Grimaldi, A. B. Kuzmenko, N. P. Armitage, N. Reyren, H. Hagemann, and I. I. Mazin, *Electron-phonon interaction and charge carrier mass enhancement in $\mathrm{SrTiO}_3$*, Phys. Rev. Lett. **100**, 226403 (2008), https://arxiv.org/abs/0712.1607 (LaTeX source).
19. J. T. Devreese, S. N. Klimin, J. L. M. van Mechelen, and D. van der Marel, *Many-body large polaron optical conductivity in $\mathrm{SrTi}_{1-x}\mathrm{Nb}_x\mathrm{O}_3$*, Phys. Rev. B **81**, 125119 (2010), https://arxiv.org/abs/1003.1003 (LaTeX source, Table I & lines 629–633).
20. B. Fauqué, S. Jiang, T. Fennell, B. Roessli, A. Ivanov, C. Roux-Byl, B. Baptiste, P. Bourges, K. Behnia, and Y. Tomioka, *The polarisation fluctuation length scale shaping the superconducting dome of $\mathrm{SrTiO}_3$* (2024), https://arxiv.org/abs/2404.04154 (LaTeX source).
21. I. Khayr, N. Somun, S. Hameed, Z. Van Fossan, X. He, R. Spieker, S. Sharma, I. Bilonić, S. Chi, E. M. Clements, D. M. Pajerowski, A. Minelli, M. Minola, B. Keimer, T. Birol, D. Pelc, and M. Greven, *Uniaxial strain tuning of polar lattice vibrations in $\mathrm{KTaO}_3$ and $\mathrm{SrTiO}_3$* (2025), https://arxiv.org/abs/2511.10623 (PDF).
22. G. Venditti, M. E. Temperini, P. Barone, J. Lorenzana, and M. N. Gastiasoro, *Anisotropic Rashba coupling to polar modes in $\mathrm{KTaO}_3$*, Phys. Rev. Research **5**, 033058 (2023), https://arxiv.org/abs/2211.05056 (LaTeX source).
23. G. Venditti, F. Macheda, P. Barone, J. Lorenzana, and M. N. Gastiasoro, *Spin-dependent anisotropic electron-phonon coupling in $\mathrm{KTaO}_3$*, Phys. Rev. Research **8**, 013087 (2026), https://arxiv.org/abs/2510.25655 (LaTeX source).
24. C. J. N. Coveney, N. M. Tubman, C.-E. Hsu, A. Montoya-Castillo, M. R. Filip, J. B. Neaton, Z. Li, and V. Vlček, *Phonon-mediated electron attraction in $\mathrm{SrTiO}_3$ via the generalized Fröhlich and deformation potential mechanisms* (2025), https://arxiv.org/abs/2501.17230 (LaTeX source).

## Comparison with known results

This submission is **Revision 1** addressing the two reviewer requests on OpenRSI Physics Commons Issue **#15014** (`OpenRSI-Foundation/physics-commons#15014`, the only prior Physics Commons issue for PC-006676 / PC-6676). See `CHANGES.md` for an itemized diff against the initial submission.

1. **Gastiasoro *et al.* (`arXiv:2210.05753`):** Our `verify.py` reproduces all 27 integer entries of their Table II when their unrotated Eq. (26)–(27) coefficients are inserted into $\bar{S}_3^{E_u}$ with $\varphi_5 = 0$. Our exact $O_h\downarrow D_{4h}$ rotation theorem proves that inserting cubic $\varphi_3$ directly into $\bar{S}_3^{E_u}$ excites a 75% $T_{2u}$-silent distortion rather than cubic $T_{1u}$-Axe. Correcting this rotation overturns their Eq. (29) conclusion: $(\varphi_1,\varphi_2,\varphi_3)_{\mathcal{R}} = (0.198, -0.0154, -0.08)$ **reduces** $|g^{\mathrm{TO}}_{1,A}|$ from $18.96\,\mathrm{meV}$ (pure $\bar{S}_1$) to $7.79\,\mathrm{meV}$ (a $43.5\times$ drop in $\lambda_{\mathrm{BCS},A}$ relative to their reported $51.42\,\mathrm{meV}$), while Sai & Vanderbilt Table VI ($\phi = 4.93^\circ$) gives $g^{\mathrm{TO}}_{1,A} = +19.03\,\mathrm{meV}$ ($\tau_R = +214.8\,\mathrm{meV/\AA}$) and symmetry-scaled $\phi = 2.1^\circ$ Models E1/E2 give $g^{\mathrm{TO}}_{1,A} = +21.52\text{–}21.57\,\mathrm{meV}$ ($\tau_R = +242.9\text{–}243.5\,\mathrm{meV/\AA}$, $\lambda_{\mathrm{BCS},A}/\lambda_{\mathrm{BCS},A}^{(\bar{S}_1)} = 1.29$).
2. **Harada–Axe–Shirane (1970) INS vs Vogt (1988) hyper-Raman vs Sai & Vanderbilt (`cond-mat/0004372`):** At $300\,\mathrm{K}$, Harada's INS eigenvector ($c_2 = +0.3961, c_3 = +0.0045$) satisfies the $300\,\mathrm{K}$ undoped IR sum rule ($|\mathbf{c}\cdot\hat{\mathbf{z}}| = 0.9053$ vs exp $0.8946$) while Vogt's $\varphi_3 = -0.08$ violates it ($0.7440$). At $T \le 10\,\mathrm{K}$, the undoped $\omega_{\mathrm{LO1}} \to \omega_{\mathrm{TO2}}$ merger shifts the IR-silent-TO2 estimate to $c_2 \approx +0.210$, while Sai & Vanderbilt's published LDA eigenvectors sit at $c_2 = +0.2393$ (Table V $A_{2u}$, $|\mathbf{c}\cdot\hat{\mathbf{z}}| = 0.9335$) and $c_2 = +0.3010$ (Table VI $E_u$, $|\mathbf{c}_{3\mathrm{D}}\cdot\hat{\mathbf{z}}| = 0.9280$, $|\mathbf{c}_{5\mathrm{D}}\cdot\hat{\mathbf{z}}| = 0.9245$ vs exp $0.9233$). Reconciling the remaining $c_2 \in [0.21, 0.30]$ spread at $\phi_{\mathrm{exp}} = 2.1^\circ$ awaits an explicit quantum-anharmonic $I4/mcm$ calculation or multi-zone cold INS.
3. **Doped $\mathrm{SrTiO}_3$ DFPT (`arXiv:2503.10372`, `arXiv:2509.10881`) and spectroscopy (`arXiv:0712.1607`, `arXiv:1003.1003`, `arXiv:2404.04154`):** Park & Chung (`arXiv:2503.10372`) computed cubic jellium LDA $\mathrm{SrTiO}_3$ DFPT soft-mode hardening ($\gamma_n = 2.20\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3$, vs experimental $4\,\mathrm{K}$ $\gamma_n^{\mathrm{exp}} = 1.80\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3$), and Ikaida *et al.* (`arXiv:2509.10881`) computed tetragonal PBE dispersions for $n \ge 2.6\times 10^{20}\,\mathrm{cm}^{-3}$ without SOC; neither paper reports phonon eigenvectors. Comparing our unverified Benedek–Birol BTO–CTO surrogate slope ($\gamma_n = 2.91\text{–}3.03\times 10^{-19}\,\mathrm{meV}^2\cdot\mathrm{cm}^3$) directly against Park & Chung ($1.32\text{–}1.38\times$ smaller) and van Mechelen/Fauqué experiment ($1.62\text{–}1.69\times$ smaller) quantitatively confirms that cubic BTO/CTO force-constant derivatives are too stiff for $\mathrm{SrTiO}_3$ and underscores why the surrogate trajectories cannot substitute for a doped tetragonal $\mathrm{SrTiO}_3$ DFPT calculation. Meanwhile, Devreese *et al.* (`arXiv:1003.1003`) held $\omega_{\mathrm{LO}}$ fixed from undoped literature, so optical spectra do not constrain doped eigenvectors via the insulating LST relation.
4. **Somun *et al.* (`arXiv:2606.03908`):** Using undoped DFT Rashba couplings, our Table VI / Model E1–E2 $E_u$ eigenvectors give $\tau_R = +214.8\,\mathrm{meV/\AA}$ ($\phi = 4.93^\circ$) to $+242.9\text{–}243.5\,\mathrm{meV/\AA}$ ($\phi = 2.1^\circ$, up to $+254.4\,\mathrm{meV/\AA}$ for opposite relative $\bar{S}_4$–$\phi_z$ phase), within a factor of $1.6\text{–}1.9$ of their low-density measurement $400 \pm 80\,\mathrm{meV/\AA}$ at $n = 2\times 10^{18}\,\mathrm{cm}^{-3}$. We explicitly **withdraw** our earlier Issue #15014 conclusion that phonon eigenvector rotation is ruled out as an explanation of the $3.5\times$ rise to $\tau_R \approx 1430\,\mathrm{meV/\AA}$ at $0.2\%$ Nb: settling whether eigenvector rotation (including any $T_{2u}$ admixture or carrier-density-dependent $\tau^{(\bar{S}_i)}_{n,l}$) contributes requires an explicit doped tetragonal $\mathrm{SrTiO}_3$ lattice-dynamics + EPC calculation or direct multi-zone INS / polarized spectroscopy in doped crystals.
