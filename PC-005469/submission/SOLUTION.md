## Result

Using the published high-pressure bulk Wannier tight-binding Hamiltonians of bilayer $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$—Luo et al. (GGA-PBE, $29.5\ \mathrm{GPa}$, [arXiv:2305.15564](https://arxiv.org/abs/2305.15564)), Jiang et al. (GGA-PBE pressure series $14.1\text{--}90.0\ \mathrm{GPa}$, [arXiv:2409.17861](https://arxiv.org/abs/2409.17861)), and Wang–Zhang–Jiang (hybrid HSE06, [arXiv:2412.20465](https://arxiv.org/abs/2412.20465))—within a self-consistent 4-orbital Kanamori fluctuation-exchange (FLEX) + Matsubara linearized Eliashberg + $\mathbf{k}$-resolved quasiparticle Boltzmann/Randeria–Trivedi NMR framework at stoichiometry $n = 3.000$ electrons per Ni$_2$ bilayer ($U=3.0\ \mathrm{eV}$, $J=0.3\ \mathrm{eV}$, with Matsubara-cutoff-converged runs at $N_\omega = 2048$ on $24\times 24$ and $32\times 32$ at $T = 0.007\ \mathrm{eV} \approx 81.2\ \mathrm{K}$, audited to $N_\omega = 4096$, and $N_\omega = 1024$ at $T = 0.010\ \mathrm{eV} \approx 116.0\ \mathrm{K}$ and $T = 0.015\ \mathrm{eV} \approx 174.1\ \mathrm{K}$), we obtain four coupled theoretical results addressing both open questions of **PC-005469**:

1. **Double-Counting-Free Dynamical Interlayer Self-Energy and Lifshitz Shift:** Under purely intra-layer on-site Kanamori interactions and $C_4$ symmetry, the static Hartree–Fock self-energy is identically layer-diagonal ($\Sigma^{\mathrm{HF}}_{1z,2z} \equiv 0$). Consequently, the large negative interlayer dynamical self-energy generated in bulk FLEX at $M=(\pi,\pi)$—at $T = 81.2\ \mathrm{K}$ ($32\times 32, N_\omega = 2048$): $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}(M, i\pi T) = -331.7\ \mathrm{meV}$ (`sub_Re`) and $-393.3\ \mathrm{meV}$ (`full_dyn`) on Luo GGA, and $-635.6\ \mathrm{meV}$ (`sub_Re`) and $-762.2\ \mathrm{meV}$ (`full_dyn`) on Wang HSE06; at $T = 116.0\ \mathrm{K}$ ($24\times 24, N_\omega = 1024$): $-323.6$ to $-841.2\ \mathrm{meV}$ across all four double-counting schemes on Luo GGA and $-352.1$ to $-337.1\ \mathrm{meV}$ across Jiang et al.'s $14.1\text{--}90.0\ \mathrm{GPa}$ series (`full_dyn`)—is strictly free of static DFT+$U$/HF double counting. Its net effect on the $\gamma$-band Lifshitz transition depends strongly on how intra-layer double counting is treated (`116.0 K, 24×24, Nw=1024`): freezing the GGA Fermi surface (`sub_Re`) leaves $E_\gamma^{\mathrm{qp}}(M)=+29.0\ \mathrm{meV}$ ($p_\gamma=0.265$; $+25.1\ \mathrm{meV}$ at $81.2\ \mathrm{K}, 32\times 32, 2048$), `full_dyn` (zero static HF) modestly shrinks the pocket ($E_\gamma^{\mathrm{qp}}=+60.3\ \mathrm{meV}, p_\gamma = 0.236$; $+57.0\ \mathrm{meV}$ at $81.2\ \mathrm{K}, 32\times 32, 2048$), while keeping the double-counting-free interlayer shift alone (`interlayer`) or full HF+dynamical self-energy (`HF_dyn`) drives a complete bulk Lifshitz transition to $E_\gamma^{\mathrm{qp}}(M) = -289.4\ \mathrm{meV}$ and $-59.2\ \mathrm{meV}$ ($p_\gamma=0$), respectively.

2. **Matsubara-Converged Quasiparticle-Edge Control of $s_\pm$ Pairing at $T \approx 80\ \mathrm{K}$ and Critical Submersion Depth ($s_\pm$ Remains Leading Over $d_{x^2-y^2}$ Throughout):** Metallization of the $\gamma$ pocket ($E_\gamma^{\mathrm{qp}}(M) > 0$) is **not necessary** for $\lambda_{s_\pm} \ge 1$ at $T = 81.2\ \mathrm{K}$ within `sub_Re` FLEX, whereas **shallow quasiparticle proximity** ($|E_\gamma^{\mathrm{qp}}(M)| \lesssim 102\text{--}113\ \mathrm{meV}$) **is** necessary to sustain $\lambda_{s_\pm}(81.2\ \mathrm{K}) \ge 1$ (though NOT to make $s_\pm$ beat $d_{x^2-y^2}$):
   - **Quasiparticle-squeezing enhancement:** Whereas static Fermi-surface RPA collapses once $E_\gamma^{(0)}(M)<0$ and switches to $d_{xy}$ on Wang HSE06 ($\lambda_{s_\pm}=0.01 < \lambda_{d_{xy}}=0.03$), Matsubara-converged `sub_Re` FLEX (avoiding double-counting the HSE06 interlayer exchange) compresses Wang HSE06's bare stoichiometric band edge $E_\gamma^{(0)}(M)-\mu = -260.7\ \mathrm{meV}$ at $81.2\ \mathrm{K}$ ($-268.9\ \mathrm{meV}$ at $T\to 0$) via strong $d_{z^2}$ renormalization ($Z_\gamma = 0.215$ on $24\times 24$; $0.213$ on $32\times 32$ at $N_\omega = 2048$) into the optimal shallow-incipient window **$E_\gamma^{\mathrm{qp}}(M) = -57.2\ \mathrm{meV}$** ($-57.9\ \mathrm{meV}$ on $32\times 32$). This raises $\lambda_{s_\pm}(81.2\ \mathrm{K})$ to **$1.1245$** ($24\times 24, N_\omega=2048$; **$1.1203$** at $N_\omega=4096$, Richardson extrapolation $1.1189$, confirming $0.50\%$ cutoff convergence) and **$1.1104$** ($32\times 32, N_\omega=2048$)—**$1.50\text{--}1.51\times$** larger than metallic Luo GGA `sub_Re` ($0.7429$ on $24\times 24$, $0.7408$ on $32\times 32$) and **$1.71\text{--}1.76\times$** larger than Luo GGA `full_dyn` ($0.6372$ / $0.6504$). At $T = 116.0\ \mathrm{K}$ ($24\times 24, N_\omega=1024$), `Wang_HSE sub_Re` reaches $\lambda_{s_\pm} = 1.0706$ ($1.64\times$ Luo GGA `sub_Re`'s $0.6543$), with log-$T$ FLEX scale $T_c^{\mathrm{FLEX}}(s_\pm) = 168.5\ \mathrm{K}$ versus $25.6\ \mathrm{K}$ (`Luo_sub`) and $4.6\ \mathrm{K}$ (`Luo_ful`).
   - **Matsubara-converged critical submersion depth at $T = 81.2\ \mathrm{K}$:** Deepening the $\gamma$ submersion on Wang HSE06 (`sub_Re` FLEX, $t_\perp^z = -0.999 \to -2.200\ \mathrm{eV}$) triggers positive **self-deconfinement feedback** ($Z_\gamma: 0.215 \to 0.758$), driving $\lambda_{s_\pm}(81.2\ \mathrm{K})$ monotonically below unity at:
     - **$24\times 24, N_\omega = 2048$:** **$E_\gamma^{\mathrm{qp,crit}}(81.2\ \mathrm{K}) = -112.8\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -428.4\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.1218\ \mathrm{eV}$; converging from $-145.4\ \mathrm{meV}$ at $N_\omega=512$ and $-118.6\ \mathrm{meV}$ at $N_\omega=1024$).
     - **$32\times 32, N_\omega = 2048$:** **$E_\gamma^{\mathrm{qp,crit}}(81.2\ \mathrm{K}) = -101.9\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -408.0\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.0980\ \mathrm{eV}$).
     - (For reference at $T = 116.0\ \mathrm{K}$, $24\times 24, N_\omega = 1024$, the converged crossing is $E_\gamma^{\mathrm{qp,crit}}(116\ \mathrm{K}) = -99.6\ \mathrm{meV}$, $E_\gamma^{\mathrm{bare,crit}} = -374.5\ \mathrm{meV}$.)
   - **No $d_{x^2-y^2}$ takeover at Matsubara convergence:** In contrast to underconverged $N_\omega = 256$ runs at $81.2\ \mathrm{K}$—where finite-$\Delta\tau$ quadrature error ($\Delta\tau = \beta/N_\omega = 0.558\ \mathrm{eV}^{-1}$) artificially inflated the high-energy $\gamma\leftrightarrow\delta$ susceptibility bubble and produced a spurious `full_dyn` $d_{x^2-y^2}$ takeover ($\lambda_{d_1}=0.7743 > \lambda_{s_\pm}=0.6301$)—converged $N_\omega = 2048$ runs show **$s_\pm$ remaining strictly leading over $d_{x^2-y^2}$ in both schemes and at every tested depth**: in `sub_Re` at $t_\perp^z = -2.20\ \mathrm{eV}$ ($E_\gamma^{\mathrm{qp}}=-1311.9\ \mathrm{meV}$), $\lambda_{s_\pm}=0.3388$ still exceeds $\lambda_{d_1}=0.1191$ by $2.84\times$; and in deeply submerged `Wang_HSE full_dyn` ($E_\gamma^{\mathrm{qp}} = -476.5\ \mathrm{meV}$ on $32\times 32, N_\omega=2048$), $\lambda_{s_\pm} = 0.5610$ still exceeds $\lambda_{d_1} = 0.1764$ by $3.18\times$ (though both channels drop far below unity, $T_c^{\mathrm{FLEX}} < 1\ \mathrm{K}$).

3. **Parameter-Resolved Semiclassical Boltzmann and FLEX Quasiparticle Hall-Sign Analysis (No Universal Sign Theorem):** Mapping the low-field Hall coefficient $R_H$ across all three Lifshitz trajectories (crystal-field $\Delta\epsilon_z$, interlayer hopping $|t_\perp^z|$, and GGA$\to$HSE06), scattering ratios $\Gamma_z/\Gamma_x \in [0.5, 4.0]$, quasiparticle weight ratios $Z_z/Z_x \in \{0.5, 0.6, 1.0\}$, and dopings $n \in [2.7, 3.2]$ shows that **removing the $\gamma$ pocket does NOT universally force $R_H < 0$ across all Boltzmann parameters**:
   - Because $\sigma_{xy}(\alpha) < 0$ and $\sigma_{xy}(\beta) > 0$ nearly cancel when $p_\gamma = 0$ while $\beta$ carries much larger $d_{z^2}$ weight than $\alpha$ (e.g., $w_z(\beta)=0.469$ vs. $w_z(\alpha)=0.031$ on Luo GGA with $\Delta\epsilon_z = -0.80\ \mathrm{eV}$), choosing $\Gamma_z/\Gamma_x < 1$ selectively lengthens $\tau_\beta/\tau_\alpha$ and produces **$R_H > 0$ with $p_\gamma = 0$**: specifically at $n = 3.0, \Gamma_z/\Gamma_x = 0.5, Z_z/Z_x = 1.0$, Luo GGA with $\Delta\epsilon_z = -0.80\ \mathrm{eV}$ ($E_\gamma = -250.6\ \mathrm{meV}$) gives **$R_H = +0.0103\ \mathrm{mm}^3/\mathrm{C}$** and $\Delta\epsilon_z = -1.00\ \mathrm{eV}$ ($-372.5\ \mathrm{meV}$) gives **$R_H = +0.0155\ \mathrm{mm}^3/\mathrm{C}$**. Positive $R_H$ without $\gamma$ also appears under electron doping ($n = 3.1\text{--}3.2$ on Wang HSE06 at $\Gamma_z/\Gamma_x=0.5, Z_z/Z_x=1$: $+0.005$ to $+0.025\ \mathrm{mm}^3/\mathrm{C}$; $n=3.2$ on `Luo_dez-0.80` even at uniform scattering: $+0.013\ \mathrm{mm}^3/\mathrm{C}$).
   - Conversely, within the **correlated stoichiometric regime** $n = 3.000$ with $\Gamma_z/\Gamma_x \ge 1$ and $Z_z/Z_x \le 1$, every tested $\gamma$-free point on all three Boltzmann trajectories gives **$R_H < 0$** (strongly negative, $-0.09$ to $-0.64\ \mathrm{mm}^3/\mathrm{C}$, once $\Gamma_z/\Gamma_x \ge 2$), and **every $\gamma$-free self-consistent FLEX point tested** dynamically generates $\langle-\mathrm{Im}\,\Sigma_z\rangle/\langle-\mathrm{Im}\,\Sigma_x\rangle > 1$ (e.g., $3.57$ on `Luo_dez-0.80 sub_Re`, turning its Boltzmann $+0.0103$ into $R_H^{\mathrm{FLEX}} = -0.1672\ \mathrm{mm}^3/\mathrm{C}$) and yields $R_H^{\mathrm{FLEX}} = -0.12$ to $-0.41\ \mathrm{mm}^3/\mathrm{C}$. Thus, rather than refuting $\gamma$-free scenarios such as Ryee et al. ([arXiv:2310.17465](https://arxiv.org/abs/2310.17465)), our transport map identifies a quantitative constraint: reconciling a $\gamma$-free pressurized bulk state with persistently positive experimental $R_H(P) > 0$ requires physics outside stoichiometric relaxation-time Boltzmann/FLEX transport with $\Gamma_z \ge \Gamma_x$ (e.g., vertex-corrected/non-Fermi-liquid Hall transport, correlation-driven $\beta$-sheet reshaping beyond rigid TB models, electron doping/vacancies, or $\Gamma_z < \Gamma_x$).

4. **Four-Probe High-Pressure Bulk Discriminant Matrix at $T = 81.2\ \mathrm{K}$ (Without ARPES):** Computing Hall $R_H$, orbital-resolved NMR spin-lattice relaxation ratio $R_{\mathrm{NMR}} \equiv [1/(T_1 T)]_{zz}/[1/(T_1 T)]_{xx}$ (via the Randeria–Trivedi mid-$\tau$ identity $\chi_s(\tau=\beta/2)/(\pi T^2)$), optical Drude plasma frequency $\omega_p$, and Luttinger quantum-oscillation frequencies $(F_\alpha, F_\beta, F_\gamma)$ from the same Matsubara-converged interacting FLEX Green's function ($32\times 32, N_\omega=2048, T=81.2\ \mathrm{K}$) separates all three bulk regimes:
   - **Metallic $\gamma$** (`Luo_GGA sub_Re`, $E_\gamma^{\mathrm{qp}}=+25.1\ \mathrm{meV}$): $R_H = -0.0305\ \mathrm{mm}^3/\mathrm{C}$ (slightly positive $+0.0113$ at $14.1\ \mathrm{GPa}, 116\ \mathrm{K}$), **$R_{\mathrm{NMR}} = 3.54$**, large $[1/(T_1 T)]_{zz} = 75.22$ with strong AF interlayer correlator $-41.84$, $\omega_p = 1.704\ \mathrm{eV}$, $F = (2.72, 8.13, 2.02)\ \mathrm{kT}$.
   - **Shallow-incipient optimal $\gamma$** (`Wang_HSE sub_Re`, $E_\gamma^{\mathrm{qp}}=-57.9\ \mathrm{meV}$, $\lambda_{s_\pm}=1.1104$): $R_H = -0.2155\ \mathrm{mm}^3/\mathrm{C}$, **$R_{\mathrm{NMR}} = 0.83$** ($1.28$ at $116\ \mathrm{K}, N_\omega=1024$; residual apical spin fluctuations survive despite $p_\gamma=0$, with $[1/(T_1 T)]_{zz} = 2.37$, interlayer $-1.25$—**$13.8\times$** larger than deeply submerged and $4.3\times$ below metallic), $\omega_p = 2.200\ \mathrm{eV}$, $F = (2.05, 9.46, 0.00)\ \mathrm{kT}$.
   - **Deeply submerged $\gamma$** (`Wang_HSE full_dyn`, $E_\gamma^{\mathrm{qp}}=-476.5\ \mathrm{meV}$, $\lambda_{s_\pm}=0.5610$): $R_H = -0.2626\ \mathrm{mm}^3/\mathrm{C}$, **$R_{\mathrm{NMR}} = 0.06$** ($[1/(T_1 T)]_{zz} = 0.38$, interlayer $-0.24$; **$13.8\times$** collapse vs. shallow-incipient and **$59\times$** collapse vs. metallic), $\omega_p = 2.477\ \mathrm{eV}$, $F = (2.81, 10.20, 0.00)\ \mathrm{kT}$.

## Claim

partial result

This work does not claim an experimental or non-perturbative resolution of whether pressurized bulk $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ hosts a metallic $\gamma$ Fermi pocket (which awaits direct high-pressure bulk spectroscopy or non-perturbative ab-initio quantum many-body calculations free of double-counting ambiguity). Rather, on the published high-pressure bulk GGA and HSE06 Wannier models within self-consistent multi-orbital Kanamori FLEX and semiclassical Boltzmann transport, it establishes: (i) the algebraic static-HF double-counting identity ($\Sigma^{\mathrm{HF}}_{1z,2z}\equiv 0$) and Matsubara-cutoff-converged ($N_\omega = 1024\text{--}4096$) mapping of the bulk $\gamma$ Lifshitz shift and $T = 81.2\ \mathrm{K}$ critical submersion depth $E_\gamma^{\mathrm{qp,crit}} = -112.8\ \mathrm{meV}$ ($24\times 24, N_\omega=2048$) / $-101.9\ \mathrm{meV}$ ($32\times 32, N_\omega=2048$), showing that $\gamma$ metallization is unnecessary for $\lambda_{s_\pm}(81.2\ \mathrm{K}) \ge 1$ while shallow quasiparticle proximity is required to keep $\lambda_{s_\pm} \ge 1$ (with $s_\pm$ remaining leading over $d_{x^2-y^2}$ at all depths in both schemes); (ii) a parameter-resolved semiclassical Boltzmann and FLEX Hall-sign map identifying both the correlated stoichiometric regime ($\Gamma_z/\Gamma_x \ge 1, Z_z/Z_x \le 1$, plus all $\gamma$-free FLEX points) where $R_H < 0$ and the explicit $\gamma$-free parameter windows ($\Gamma_z/\Gamma_x < 1$ on crystal-field-shifted Luo GGA or electron doping $n \ge 3.1\text{--}3.2$) where $R_H > 0$; and (iii) a quantitative four-probe high-pressure experimental discriminant matrix ($R_H$, $R_{\mathrm{NMR}}$, $\omega_p$, quantum-oscillation frequencies) separating metallic, shallow-incipient, and deeply submerged $\gamma$ states without requiring high-pressure ARPES.

## Which open part

The problem **PC-005469** (`PC-5469`, open) poses two coupled unresolved questions for pressurized bulk $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ ($P\sim 14\text{--}90\ \mathrm{GPa}$, $Fmmm$/$I4/mmm$, $T_c\approx 80\ \mathrm{K}$), highlighted across Wang et al. (*Natl. Sci. Rev.* 12, nwaf373, 2025, [arXiv:2509.08386](https://arxiv.org/abs/2509.08386), Sec. III.2 & Fig. 6(b)), Wang, Yuan, and Yang (2026, [arXiv:2606.04821](https://arxiv.org/abs/2606.04821), Introduction), and Zhang, Lin, Maier, and Dagotto (*Rep. Prog. Phys.* 89, 096501, 2026, [arXiv:2604.18385](https://arxiv.org/abs/2604.18385), Sec. VII):

1. **Question 1 (Existence of the bulk $\gamma$ pocket under pressure):** Does the bonding Ni-$3d_{3z^2-r^2}$ ($\gamma$) band cross $E_F$ near $M=(\pi,\pi)$ under high pressure (as in GGA and single-site DMFT), or lie completely below $E_F$ (as in HSE06 hybrid DFT and interlayer CDMFT), and how can bulk diamond-anvil-cell experiments distinguish these regimes without ARPES?
2. **Question 2 (Superconducting role of the $\gamma$ pocket):** Is metallization of the $\gamma$ pocket necessary for $\sim 80\ \mathrm{K}$ bulk $s_\pm$ superconductivity, or can a submerged (incipient) $\gamma$ band sustain high-$T_c$ pairing once normal-state self-energy renormalization, inelastic damping, and Stoner regulation are treated self-consistently—and down to what Matsubara-converged critical submersion depth?

Prior bulk weak-to-intermediate-coupling studies either omitted the normal-state self-energy $\Sigma(\mathbf{k}, i\omega_n)$ altogether (static FS-RPA in [arXiv:2307.15276](https://arxiv.org/abs/2307.15276), [arXiv:2311.07316](https://arxiv.org/abs/2311.07316); bare Matsubara RPA on bulk HSE06 at $\mu=0$ in [arXiv:2502.19840](https://arxiv.org/abs/2502.19840) and on thin films in [arXiv:2506.21480](https://arxiv.org/abs/2506.21480)), or subtracted $\mathrm{Re}\,\Sigma(\mathbf{k}, i\pi T)$ to freeze the input Fermi surface (bulk GGA FLEX in [arXiv:2306.06039](https://arxiv.org/abs/2306.06039); thin-film FLEX in [arXiv:2506.20497](https://arxiv.org/abs/2506.20497)) without comparing bulk GGA versus stoichiometric bulk HSE06, decomposing the interlayer double-counting shift, determining the Matsubara-converged $T \approx 80\ \mathrm{K}$ critical submersion depth $E_\gamma^{\mathrm{qp,crit}}$, or computing coupled bulk Hall/NMR/optical/quantum-oscillation discriminants. Meanwhile, Ryee, Witt, and Wehling ([arXiv:2310.17465](https://arxiv.org/abs/2310.17465)) qualitatively linked the pressure drop in positive experimental $R_H(P)$ near $\sim 10\ \mathrm{GPa}$ to $\gamma$-pocket disappearance without evaluating the multiband Hall conductivity under the Luttinger constraint. Our work addresses both gaps quantitatively on the published bulk Wannier models.

## Derivation

### 1. Published Bulk Bilayer Hamiltonians and Stoichiometry Provenance

In the layer-orbital basis $\psi_{\mathbf{k}\sigma}^\dagger = (c_{\mathbf{k}1x\sigma}^\dagger, c_{\mathbf{k}2x\sigma}^\dagger, c_{\mathbf{k}1z\sigma}^\dagger, c_{\mathbf{k}2z\sigma}^\dagger)$, the 4-band high-pressure bulk tight-binding Hamiltonian of Luo et al. ([arXiv:2305.15564](https://arxiv.org/abs/2305.15564)), Jiang et al. ([arXiv:2409.17861](https://arxiv.org/abs/2409.17861)), and Wang–Zhang–Jiang ([arXiv:2412.20465](https://arxiv.org/abs/2412.20465)) is block-diagonalized by mirror symmetry $S = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$ into mirror-symmetric ($H_S$: bonding $\gamma$, $\alpha$) and mirror-antisymmetric ($H_A$: antibonding $\beta$, $\delta$) $2\times 2$ blocks:
$$H_{S/A}(\mathbf{k}) = \begin{pmatrix} T_{\mathbf{k}}^x \pm t_\perp^x & V_{\mathbf{k}} \pm V_{\mathbf{k}}' \\ V_{\mathbf{k}} \pm V_{\mathbf{k}}' & T_{\mathbf{k}}^z \pm t_\perp^z \end{pmatrix},$$
where $T_{\mathbf{k}}^{x/z} = 2t_1^{x/z}(\cos k_x + \cos k_y) + 4t_2^{x/z}\cos k_x\cos k_y + \epsilon^{x/z}$, $V_{\mathbf{k}} = 2t_3^{xz}(\cos k_x - \cos k_y)$, and $V_{\mathbf{k}}' = 2t_4^{xz}(\cos k_x - \cos k_y)$. At $M=(\pi,\pi)$, $V_M = V_M' = 0$ identically by $C_4$ symmetry, so the bare $\gamma$ band top is purely bonding $d_{3z^2-r^2}$:
$$E_\gamma^{(0)}(M) = \epsilon^z + t_\perp^z - 4 t_1^z + 4 t_2^z.$$
All parameters in `verify.py` are verbatim from the published tables:
- **Luo et al. ([arXiv:2305.15564](https://arxiv.org/abs/2305.15564), Table 1, GGA-PBE, $29.5\ \mathrm{GPa}$):** $t_1^x=-0.483$, $t_1^z=-0.110$, $t_2^x=0.069$, $t_2^z=-0.017$, $t_3^{xz}=0.239$, $t_4^{xz}=-0.034$, $t_\perp^x=0.005$, $t_\perp^z=-0.635$, $\epsilon^x=0.776$, $\epsilon^z=0.409\ \mathrm{eV}$. At $\mu=0$, $n(\mu=0) = 2.9950$ and $E_\gamma^{(0)}(M)=+146.0\ \mathrm{meV}$; enforcing stoichiometry $n=3.000$ ($T=0.001\ \mathrm{eV}$, $128\times 128$) gives $\mu=+0.0023\ \mathrm{eV}$ and $E_\gamma^{(0)}(M)-\mu = +143.7\ \mathrm{meV}$ ($+137.4\ \mathrm{meV}$ at $T=0.01\ \mathrm{eV}$, $24\times 24$).
- **Wang–Zhang–Jiang ([arXiv:2412.20465](https://arxiv.org/abs/2412.20465), Table 1, hybrid HSE06, HP bulk):** $t_1^x=-0.6003$, $t_1^z=-0.149$, $t_2^x=0.0391$, $t_2^z=-0.0007$, $t_3^{xz}=0.2679$, $t_4^{xz}=-0.072$, $t_\perp^x=0.038$, $t_\perp^z=-0.999$, $\epsilon^x=1.2193$, $\epsilon^z=0.0048\ \mathrm{eV}$. Setting $\mu = 0$ directly on Table 1 (as done in Yi Gao, [arXiv:2502.19840](https://arxiv.org/abs/2502.19840)) yields an electron-doped filling $n(\mu=0) = 3.1826$ with $E_\gamma^{(0)}(M) = -401.0\ \mathrm{meV}$ (while [arXiv:2412.20465](https://arxiv.org/abs/2412.20465) quotes $-452\ \mathrm{meV}$ from the raw HSE06 band dispersion). Enforcing exact stoichiometry $n = 3.000$ shifts the chemical potential to $\mu = -0.1321\ \mathrm{eV}$, raising the bare HSE06 $\gamma$ band top to $E_\gamma^{(0)}(M)-\mu = -268.9\ \mathrm{meV}$ ($-260.7\ \mathrm{meV}$ at $T=0.007\ \mathrm{eV}$ and $-261.6\ \mathrm{meV}$ at $T=0.010\ \mathrm{eV}$ on $24\times 24$). All bulk comparison sweeps enforce $n=3.000$, while our benchmark of [arXiv:2502.19840](https://arxiv.org/abs/2502.19840) reproduces $\mu=0$.
- **Jiang et al. ([arXiv:2409.17861](https://arxiv.org/abs/2409.17861), Tables 1–2, GGA-PBE, $14.1\text{--}90.0\ \mathrm{GPa}$):** Endpoints $P=14.1\ \mathrm{GPa}$ ($a=3.756\ \text{\AA}, c=20.020\ \text{\AA}, t_1^x=-0.470, t_\perp^z=-0.623$) and $P=90.0\ \mathrm{GPa}$ ($a=3.450\ \text{\AA}, c=18.402\ \text{\AA}, t_1^x=-0.593, t_\perp^z=-0.753$).

### 2. Multi-Orbital Kanamori FLEX Identities, Double-Counting Decomposition, and Symmetry-Exact Solver

For intra-layer rotationally invariant Kanamori interactions ($U' = U - 2J$, $J' = J$) on each Ni layer $\ell \in \{1,2\}$, we organize intra-layer orbital pairs into the 8-index block-diagonal space $\mathcal{P}_8 = \{(1x,1x),(1x,1z),(1z,1x),(1z,1z),(2x,2x),(2x,2z),(2z,2x),(2z,2z)\}$ with spin/charge interaction matrices $(U_s)_{(ab),(cd)}$ and $(U_c)_{(ab),(cd)}$:
$$(U_s)_{(aa),(aa)} = U,\quad (U_s)_{(aa),(cc)} = J,\quad (U_s)_{(ac),(ac)} = U',\quad (U_s)_{(ac),(ca)} = J';$$
$$(U_c)_{(aa),(aa)} = U,\quad (U_c)_{(aa),(cc)} = 2U'-J,\quad (U_c)_{(ac),(ac)} = -U'+2J,\quad (U_c)_{(ac),(ca)} = J'.$$
With the irreducible bubble $\chi^0_{(ab),(cd)}(q) = -\frac{T}{N_k^2}\sum_k G_{bd}(k+q) G_{ca}(k)$ and RPA susceptibilities $\chi^s = (1 - \chi^0 U_s)^{-1}\chi^0$, $\chi^c = (1 + \chi^0 U_c)^{-1}\chi^0$, direct Wick contraction of the exact second-order self-energy diagrams (direct bubble + exchange ladder) for arbitrary $2\times 2$ Green's function matrices $G(\pm\tau)$ gives
$$\Sigma^{(2)}_{ij} = \sum_{a\dots f}\big(-2 W_{ibcd} W_{aefj} G^+_{ca} G^+_{de} G^-_{fb} + W_{ibcd} W_{aefj} G^+_{ce} G^+_{da} G^-_{fb}\big) = \sum_{ca} \left[\frac{1}{2} U_s \chi^0 U_s + \frac{1}{2} U_c \chi^0 U_c\right]_{(ic),(aj)} G^+_{ca}.$$
This proves that the exact second-order double-counting subtraction is $\frac{1}{2}U_s\chi^0 U_s + \frac{1}{2}U_c\chi^0 U_c$ (verified numerically to $1.78\times 10^{-15}$, whereas the naive single-orbital heuristic $\frac{3}{4}U_s\chi^0 U_s + \frac{1}{4}U_c\chi^0 U_c$ fails by $1.27$ at $U=3, J=0.5$). Subtracting the double-counted second-order piece from $\frac{3}{2}U_s\chi^s U_s + \frac{1}{2}U_c\chi^c U_c$ yields the FLEX normal-state fluctuation interaction
$$V^{(n)}(q) = \frac{3}{2} U_s \chi^s(q) U_s + \frac{1}{2} U_c \chi^c(q) U_c - U_s \chi^0(q) U_s,$$
and the singlet pairing kernel in the linearized Matsubara Eliashberg equation $\lambda \Phi(k) = -\frac{T}{N_k^2}\sum_{k'} V^{(s)}(k-k') G(k')\Phi(k') G^T(-k')$ is
$$V^{(s)}(q) = \frac{3}{2} U_s \chi^s(q) U_s - \frac{1}{2} U_c \chi^c(q) U_c + \frac{1}{2}(U_s + U_c),$$
where the first-order bare singlet vertex $\frac{1}{2}(U_s + U_c)$ reproduces exact intra-orbital $U, J'$ and inter-orbital $U'+J$ pairing repulsion to $0.00\times 10^0$.

**Static-HF Double-Counting-Free Interlayer Self-Energy Identity:** Because the Kanamori Hamiltonian is strictly intra-layer and on-site, the static Hartree–Fock self-energy $\Sigma^{\mathrm{HF}}_{ab} = \delta_{\ell_a\ell_b}\delta_{ab}\big[U n_a + (2U'-J)n_{\bar{a}}\big]$ (by $C_4$ symmetry, $\langle c^\dagger_{\ell x} c_{\ell z}\rangle = 0$) has **identically zero interlayer matrix element** $\Sigma^{\mathrm{HF}}_{1z,2z} \equiv 0$. Hence, while the intra-layer crystal-field shift $\Delta_{\mathrm{CF}}^{\mathrm{HF}} = (-U+5J)(n_z - n_x)$ is subject to DFT+$U$/HF double counting, the interlayer self-energy $\Sigma_{1z,2z}(\mathbf{k}, i\omega_n)$ is 100% dynamical (generated at $\mathcal{O}(U^2)$ and higher via interlayer particle-hole propagators $G_{1z,2z}(\mathbf{r},\tau)$) and strictly free of static Hartree–Fock double counting. We bracket all double-counting prescriptions via four schemes:
1. `sub_Re`: subtracts $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}(\mathbf{k}, i\pi T)$ (as in Sakakibara et al., [arXiv:2306.06039](https://arxiv.org/abs/2306.06039), and Ushio et al., [arXiv:2506.20497](https://arxiv.org/abs/2506.20497)), preserving the input DFT/HSE06 Fermi surface while retaining full frequency-dependent $Z_{\mathbf{k}}$ and $-\mathrm{Im}\,\Sigma$.
2. `full_dyn`: retains full $\Sigma^{\mathrm{dyn}}(\mathbf{k}, i\omega_n)$ with $\Sigma^{\mathrm{HF}} = 0$.
3. `interlayer`: subtracts only the intra-layer part of $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}(\mathbf{k}, i\pi T)$, retaining the strictly double-counting-free interlayer shift $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}$.
4. `HF_dyn`: retains full $\Sigma^{\mathrm{HF}} + \Sigma^{\mathrm{dyn}}(\mathbf{k}, i\omega_n)$.

**Symmetry-Exact IBZ + Bilayer-Mirror Acceleration:** Because $H(\mathbf{k}) = H(-\mathbf{k}) = H(\mathbf{k})^T$ is real symmetric and obeys $D_{4h}$ + bilayer mirror symmetry ($1 \leftrightarrow 2$), all matrix inversions ($G(\mathbf{k}, i\omega_n)$), RPA linear solves ($\chi^s, \chi^c$), DIIS updates, and 1D Matsubara FFTs can be executed strictly on the irreducible Brillouin-zone wedge ($0 \le k_y \le k_x \le \pi$, reducing $k$-points by $6.3\times$ at $N_k=24$ and $6.7\times$ at $N_k=32$) and on the 8 unique layer-0 matrix elements ($a\in\{1x,1z\}, b\in\{1x,2x,1z,2z\}$) combined with real 2D `rfft2`/`irfft2` transforms. In `verify.py` Section 1, this solver is verified directly against the full-BZ 16-component reference to $6.11\times 10^{-16}$. In the Eliashberg solver, we preserve the exact on-site local static pairing contribution for both $A_{1g}$ (intra-orbital $xx, zz$) and $B_{1g}$ (inter-orbital $xz$, since $d_{x^2-y^2}\otimes d_{3z^2-r^2}$ transforms as $B_{1g}$ on a single site).

### 3. Origin of the $\mathcal{O}(1/N_\omega^2)$ Matsubara-Cutoff Sensitivity, Quasiparticle-Edge Scaling, and Absence of a $d$-Wave Takeover

A central methodological finding of this revision is why $N_\omega = 256$ fails severely at $T = 0.007\ \mathrm{eV}$ ($81.2\ \mathrm{K}$)—especially at large $|t_\perp^z|$ or in `full_dyn`. In imaginary time, the polarization bubble $\chi^0(\mathbf{r}, \tau) = -G(\mathbf{r},\tau)G(-\mathbf{r},-\tau)$ contains high-energy interband $\gamma \leftrightarrow \delta$ excitations decaying near $\tau = 0^+$ and $\tau = \beta^-$ as $e^{-\Delta E\,\tau}$ with $\Delta E = E_\delta - E_\gamma \approx 2|t_\perp^z| \sim 2.5\text{--}4.5\ \mathrm{eV}$. Evaluating $\chi^0(\mathbf{q}, i\nu_m)$ on a uniform $N_\omega$-point $\tau$-grid of spacing $\Delta\tau = \beta/N_\omega$ via the trapezoidal/FFT sum overestimates the integral $\int_0^\beta e^{-\Delta E\,\tau}\,d\tau$ by the Euler–Maclaurin factor
$$\frac{\chi^0_{\mathrm{trap}}(i\nu_0)}{\chi^0_{\mathrm{exact}}(i\nu_0)} \sim \frac{x}{\tanh x} = 1 + \frac{1}{3} x^2 + \mathcal{O}(x^4), \qquad x = \frac{\Delta E\,\Delta\tau}{2} = \frac{\Delta E}{2 T N_\omega}.$$
At $T = 0.007\ \mathrm{eV}$ and $N_\omega = 256$, $\Delta\tau = 0.558\ \mathrm{eV}^{-1}$, so for $t_\perp^z = -1.60\ \mathrm{eV}$ ($\Delta E \approx 3.5\ \mathrm{eV}$), $x \approx 0.98$ and $x/\tanh x \approx 1.30$: a $\sim 30\%$ artificial inflation of $\chi^0$ that gets strongly amplified through $(1 - \chi^0 U_s)^{-1}$, inflating $\alpha_s$ from $0.8408$ to $0.9463$, $\lambda_{s_\pm}$ from $0.6277$ to $1.1023$, and $|\mathrm{Re}\,\Sigma_{1z,2z}|$ on `Wang_HSE full_dyn` from $761.4$ to $1592.9\ \mathrm{meV}$ (producing the spurious $d_{x^2-y^2}$ takeover $\lambda_{d_1}=0.7743 > \lambda_{s_\pm}=0.6301$). Increasing $N_\omega$ to $2048$ ($\Delta\tau = 0.070\ \mathrm{eV}^{-1}$, $\omega_{\max} = 45.0\ \mathrm{eV}$, matching the $N_\omega = 2048$ standard of Sakakibara et al. [arXiv:2306.06039](https://arxiv.org/abs/2306.06039) and Ushio et al. [arXiv:2506.20497](https://arxiv.org/abs/2506.20497)) reduces $x^2/3$ by $64\times$ to $< 0.5\%$, verified explicitly against $N_\omega = 4096$ ($\lambda_{s_\pm} = 1.1245 \to 1.1203$, Richardson extrapolation $1.1189$, $0.50\%$ residual error).

With Matsubara convergence established, near $M=(\pi,\pi)$ the renormalized bonding $\gamma$ quasiparticle pole is
$$E_\gamma^{\mathrm{qp}}(M) = Z_\gamma(M)\,\big[E_\gamma^{(0)}(M) + \mathrm{Re}\,\Sigma_\gamma(M, i\pi T) - \mu\big], \qquad Z_\gamma(M) = \left[1 - \frac{\mathrm{Im}\,\Sigma_\gamma(M, i3\pi T) - \mathrm{Im}\,\Sigma_\gamma(M, i\pi T)}{2\pi T}\right]^{-1}.$$
When $E_\gamma^{\mathrm{qp}}(M) > 0$ (metallic Luo GGA `sub_Re`), strong $\mathbf{q}\approx 0$ ferromagnetic fluctuations push $\alpha_s = 0.9775$ ($32\times 32, 2048, 81.2\ \mathrm{K}$) and heavy inelastic damping ($Z_\gamma = 0.173$) caps $\lambda_{s_\pm} = 0.7408$. On stoichiometric Wang HSE06 (`sub_Re`), strong $d_{z^2}$ mass renormalization ($Z_\gamma = 0.213\text{--}0.215$) squeezes the bare edge $-260.7\ \mathrm{meV}$ up to **$E_\gamma^{\mathrm{qp}}(M) = -57.2$ to $-57.9\ \mathrm{meV}$**, quenching static $\mathbf{q}\approx 0$ FM pair-breaking ($\alpha_s$ drops to $0.9241\text{--}0.9278$) while retaining strong finite-frequency interlayer spin fluctuations ($\omega_{\mathrm{sf}} \sim 0.3\text{--}0.5\ \mathrm{eV} \gg |E_\gamma^{\mathrm{qp}}|$), raising $\lambda_{s_\pm}(81.2\ \mathrm{K})$ to $1.1104\text{--}1.1245$. Deepening $|t_\perp^z|$ weakens $d_{z^2}$ spin fluctuations and increases $Z_\gamma$ ($0.215 \to 0.256 \to 0.280 \to 0.529 \to 0.758$), accelerating the drop of $E_\gamma^{\mathrm{qp}} = Z_\gamma E_\gamma^{\mathrm{pole}}$ via positive **self-deconfinement feedback** and pushing $\lambda_{s_\pm}(81.2\ \mathrm{K})$ below $1.00$ at $E_\gamma^{\mathrm{qp,crit}} = -112.8\ \mathrm{meV}$ ($24\times 24$) / $-101.9\ \mathrm{meV}$ ($32\times 32$). Because the intralayer $d_{x^2-y^2}$ spin fluctuations on $(\alpha,\beta)$ remain far from a Stoner instability ($\lambda_{d_1} \approx 0.12\text{--}0.19$ at convergence), **$s_\pm$ remains the leading channel over $d_{x^2-y^2}$ even when deeply submerged** (in both `sub_Re` and `full_dyn`), though $\lambda_{s_\pm}$ itself falls well below unity ($0.34\text{--}0.56$).

### 4. Semiclassical Boltzmann / FLEX Transport and Randeria–Trivedi NMR Formalism

In the mirror-symmetric/antisymmetric eigenbasis ($b\in\{\gamma,\alpha,\beta,\delta\}$), the quasiparticle Hamiltonian from Fourier-interpolated ($N_k^{\mathrm{fine}}=160$) FLEX self-energies is $H_{\mathrm{qp}}(\mathbf{k}) = Z^{1/2}(\mathbf{k})\big[H(\mathbf{k}) + \mathrm{Re}\,\Sigma(\mathbf{k},i\pi T) - \mu\big] Z^{1/2}(\mathbf{k})$ with scattering rate matrix $\Gamma(\mathbf{k}) = -Z^{1/2}(\mathbf{k})\,\mathrm{Im}\,\Sigma(\mathbf{k},i\pi T)\,Z^{1/2}(\mathbf{k})$ and mean-free-path vector $\mathbf{l}_b(\mathbf{k}) = \tau_b(\mathbf{k})\mathbf{v}_b(\mathbf{k})$, $\tau_b = 1/(2\gamma_b)$. The multiband semiclassical longitudinal and Hall conductivities are:
$$\sigma_{xx} = \frac{2e^2}{\hbar c/2}\sum_b \int_{\mathrm{BZ}}\frac{d^2k}{(2\pi)^2}\left(-\frac{\partial f}{\partial\varepsilon_b}\right) v_{b,x} l_{b,x},$$
$$\sigma_{xy} = \frac{e^3 B}{\hbar^2 c/2}\sum_b \int_{\mathrm{BZ}}\frac{d^2k}{(2\pi)^2}\left(-\frac{\partial f}{\partial\varepsilon_b}\right)\tau_b\big[v_{b,x}(v_{b,x}\partial_{k_y}l_{b,y} - v_{b,y}\partial_{k_x}l_{b,y}) + v_{b,y}(v_{b,y}\partial_{k_x}l_{b,x} - v_{b,x}\partial_{k_y}l_{b,x})\big],$$
giving $R_H = \sigma_{xy}/(B\sigma_{xx}^2)$ (verified on a 1-band square lattice: $R_H(n=0.1) = -4.317$, $R_H(n=1.0) = -6.0\times 10^{-17}$, $R_H(n=1.9) = +4.317\ \mathrm{mm}^3/\mathrm{C}$).

Under the Luttinger sum rule $n = n_\alpha + n_\beta + n_\gamma = 3$ (with $\delta$ empty), submerging $\gamma$ ($p_\gamma: 0.275 \to 0$) transfers $p_\gamma$ holes into $\beta$ ($p_\beta = 1 + n_\alpha - p_\gamma$, expanding $F_\beta$ from $8.12$ to $9.46\text{--}10.05\ \mathrm{kT}$), raising $d_{z^2}$ weight on $\beta$ while purifying the convex electron-like $\alpha$ pocket ($w_z(\alpha) \to 0.02\text{--}0.03$). Crucially, however, the bare magnitudes $|\sigma_{xy}(\alpha)|$ and $|\sigma_{xy}(\beta)|$ remain close, so the sign of $R_H \propto \sigma_{xy}(\alpha) + \sigma_{xy}(\beta)$ is **controlled by the orbital scattering ratio $\Gamma_z/\Gamma_x$ and filling $n$**:
- When $\Gamma_z/\Gamma_x \ge 1$ and $Z_z/Z_x \le 1$ (including all self-consistent FLEX solutions, which dynamically yield $\Gamma_z/\Gamma_x \sim 2.5\text{--}3.6$), the $d_{z^2}$-heavy $\beta$ sheet is more strongly damped than the clean $d_{x^2-y^2}$-pure $\alpha$ sheet ($\tau_\alpha > \tau_\beta$), so $\sigma_{xy}(\alpha)$ dominates quadratically ($\sigma_{xy} \propto \tau^2$) and drives $R_H < 0$ across all tested stoichiometric $\gamma$-free points.
- Conversely, when $\Gamma_z/\Gamma_x < 1$ on a crystal-field-shifted band structure where $w_z(\beta) \gg w_z(\alpha)$ (e.g., Luo GGA with $\Delta\epsilon_z = -0.80\ \mathrm{eV}$, $w_z(\beta)=0.469, w_z(\alpha)=0.031$, $\Gamma_z/\Gamma_x=0.5, Z_z/Z_x=1.0$), $\tau_\beta$ is selectively enhanced over $\tau_\alpha$, flipping $\sigma_{xy}(\alpha)+\sigma_{xy}(\beta) = -0.1044 + 0.1088 = +0.0044 > 0$ ($R_H = +0.0103\ \mathrm{mm}^3/\mathrm{C}$ with $p_\gamma = 0$). Electron doping ($n \ge 3.1\text{--}3.2$) likewise shrinks $\beta$ away from the $(\pi,0)$ saddle and can tip $R_H > 0$ even without $\gamma$.

For NMR spin-lattice relaxation, we apply the Matsubara mid-$\tau$ identity (Randeria–Trivedi) directly to the converged FLEX spin susceptibility $\chi^s(\mathbf{q}, i\nu_m)$ without ill-posed Padé continuation:
$$\frac{1}{(T_1 T)_{\alpha\beta}} \propto \frac{1}{\pi T^2}\,\chi^s_{\alpha\beta}(\mathbf{r}=0, \tau = \beta/2) = \frac{1}{\pi T}\sum_{m} (-1)^m \left\langle \chi^s_{\alpha\beta}(\mathbf{q}, i\nu_m) \right\rangle_{\mathbf{q}},$$
yielding the dimensionless apical-to-planar relaxation ratio $R_{\mathrm{NMR}} \equiv [1/(T_1 T)]_{zz}/[1/(T_1 T)]_{xx}$ and interlayer spin correlator $[1/(T_1 T)]_{1z,2z}$.

## Verification

All analytical identities, symmetry equivalences, published benchmarks, parameter-resolved Boltzmann Hall tables, Matsubara-cutoff convergence ladders ($N_\omega = 256 \to 4096$), $32\times 32, N_\omega = 2048$ high-resolution audits, and converged $116\text{--}174\ \mathrm{K}$ sweeps are verified end-to-end by the self-contained script `verify.py` (Python 3 standard library + `numpy` + `scipy` only, no network access, no external files, run cleanly from `/tmp` with `python3 -W error -u verify.py`, exit code `0`, total wall time `168.1 s` on 10 workers).

### 1. Summary Tables of Key Converged Numbers

#### Table A: Matsubara-Cutoff Convergence at $T = 81.2\ \mathrm{K}$ ($0.007\ \mathrm{eV}$, $24\times 24$, $U=3.0, J=0.3\ \mathrm{eV}$, $n=3.000$)

| System & Scheme | $N_\omega$ | $\alpha_s$ | $E_\gamma^{\mathrm{qp}}(M)$ (meV) | $Z_\gamma(M)$ | $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}(M)$ (meV) | $\lambda_{s_\pm}$ | $\lambda_{d_{x^2-y^2}}$ | $R_H$ ($\mathrm{mm}^3/\mathrm{C}$) | $R_{\mathrm{NMR}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Wang_HSE sub_Re` | 256 | 0.9697 | $-37.5$ | 0.135 | $-813.2$ | 1.3139 | 0.1883 | $-0.1836$ | 3.41 |
| `Wang_HSE sub_Re` | 512 | 0.9415 | $-50.8$ | 0.191 | $-674.2$ | 1.1783 | 0.1589 | $-0.1665$ | 1.17 |
| `Wang_HSE sub_Re` | 1024 | 0.9310 | $-55.6$ | 0.210 | $-639.5$ | 1.1365 | 0.1511 | $-0.1589$ | 0.89 |
| `Wang_HSE sub_Re` | 2048 | 0.9278 | $-57.2$ | 0.215 | $-630.3$ | **1.1245** | 0.1494 | $-0.1552$ | 0.82 |
| `Wang_HSE sub_Re` | 4096 | 0.9268 | $-57.8$ | 0.217 | $-627.8$ | **1.1203** | 0.1494 | $-0.1531$ | 0.80 |
| `Wang_HSE` ($t_\perp^z=-1.60$) `sub_Re` | 256 | 0.9463 | $-281.2$ | 0.284 | $-1530.2$ | 1.1023 | 0.2031 | $-0.1449$ | 0.34 |
| `Wang_HSE` ($t_\perp^z=-1.60$) `sub_Re` | 512 | 0.8748 | $-465.1$ | 0.467 | $-949.4$ | 0.7477 | 0.1323 | $-0.1926$ | 0.10 |
| `Wang_HSE` ($t_\perp^z=-1.60$) `sub_Re` | 1024 | 0.8485 | $-516.8$ | 0.516 | $-801.7$ | 0.6535 | 0.1230 | $-0.1920$ | 0.08 |
| `Wang_HSE` ($t_\perp^z=-1.60$) `sub_Re` | 2048 | 0.8408 | $-531.9$ | 0.529 | $-763.1$ | **0.6277** | 0.1227 | $-0.1847$ | 0.07 |
| `Wang_HSE full_dyn` | 256 | 0.9562 | $-1130.8$ | 0.771 | $-1592.9$ | 0.6301 | *0.7743* | $-0.2535$ | 0.09 |
| `Wang_HSE full_dyn` | 512 | 0.8872 | $-540.1$ | 0.630 | $-897.3$ | 0.5788 | 0.2730 | $-0.3174$ | 0.06 |
| `Wang_HSE full_dyn` | 1024 | 0.8697 | $-487.7$ | 0.616 | $-787.8$ | 0.5651 | 0.2048 | $-0.2591$ | 0.06 |
| `Wang_HSE full_dyn` | 2048 | 0.8629 | $-476.7$ | 0.614 | $-761.4$ | **0.5608** | **0.1873** | $-0.2465$ | 0.06 |
| `Luo_GGA sub_Re` | 2048 | 0.9757 | $+25.1$ | 0.174 | $-332.6$ | **0.7429** | 0.2975 | $-0.0295$ | 3.57 |
| `Luo_GGA full_dyn` | 2048 | 0.9269 | $+56.9$ | 0.279 | $-389.1$ | **0.6372** | 0.3214 | $-0.0938$ | 2.34 |

#### Table B: Converged $T = 81.2\ \mathrm{K}$ Critical Submersion Depth (`Wang_HSE sub_Re`, $N_\omega = 2048$, $24\times 24$)

| $t_\perp^z$ (eV) | $E_\gamma^{(0)}(M)-\mu$ (meV) | $E_\gamma^{\mathrm{qp}}(M)$ (meV) | $Z_\gamma(M)$ | $\lambda_{s_\pm}$ | $\lambda_{d_{x^2-y^2}}$ | $R_H$ ($\mathrm{mm}^3/\mathrm{C}$) | $[1/(T_1 T)]_{zz}$ | $R_{\mathrm{NMR}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-0.999$ (HSE06) | $-260.7$ | $-57.2$ | 0.215 | **1.1245** | 0.1494 | $-0.1552$ | 3.48 | 0.82 |
| $-1.100$ | $-397.6$ | $-100.9$ | 0.256 | **1.0208** | 0.1464 | $-0.1241$ | 2.07 | 0.43 |
| $-1.150$ | $-468.4$ | $-128.3$ | 0.280 | **0.9730** | 0.1421 | $-0.1266$ | 1.62 | 0.35 |
| $-1.250$ | $-605.1$ | $-195.7$ | 0.333 | 0.8799 | 0.1333 | $-0.1317$ | 0.97 | 0.23 |
| $-1.600$ | $-998.6$ | $-531.9$ | 0.529 | 0.6277 | 0.1227 | $-0.1847$ | 0.41 | 0.07 |
| $-2.200$ | $-1736.0$ | $-1311.9$ | 0.758 | 0.3388 | 0.1191 | $-0.2165$ | 0.26 | 0.02 |

Linear interpolation across $\lambda_{s_\pm}(81.2\ \mathrm{K}) = 1.00$ yields **$E_\gamma^{\mathrm{qp,crit}} = -112.8\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -428.4\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.1218\ \mathrm{eV}$) on $24\times 24, N_\omega=2048$ (evolving from $-145.4\ \mathrm{meV}$ at $N_\omega=512$ and $-118.6\ \mathrm{meV}$ at $N_\omega=1024$), and **$E_\gamma^{\mathrm{qp,crit}} = -101.9\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -408.0\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.0980\ \mathrm{eV}$) on $32\times 32, N_\omega=2048$ (Table C). Note that $s_\pm$ stays $\ge 2.84\times$ above $d_{x^2-y^2}$ all the way to $-1311.9\ \mathrm{meV}$.

#### Table C: High-Resolution Audit ($32\times 32, N_\omega = 2048, T = 81.2\ \mathrm{K}$) and Four-Probe Discriminant Matrix

| Model & Scheme ($32\times 32, 2048, 81.2\ \mathrm{K}$) | $\alpha_s$ | $E_\gamma^{\mathrm{qp}}$ (meV) | $\mathrm{Re}\,\Sigma_{1z,2z}$ (meV) | $Z_\gamma$ | $\lambda_{s_\pm}$ | $\lambda_{d_1}$ | $R_H$ ($\mathrm{mm}^3/\mathrm{C}$) | $\omega_p$ (eV) | $[1/(T_1 T)]_{zz}$ (inter) | $R_{\mathrm{NMR}}$ | $(F_\alpha, F_\beta, F_\gamma)$ (kT) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Luo_GGA sub_Re` | 0.9775 | $+25.1$ | $-331.7$ | 0.173 | 0.7408 | 0.2984 | $-0.0305$ | 1.704 | $75.22\ (-41.84)$ | **3.54** | $(2.72, 8.13, 2.02)$ |
| `Luo_GGA full_dyn` | 0.9314 | $+57.0$ | $-393.3$ | 0.283 | 0.6504 | 0.3368 | $-0.0938$ | 2.171 | $16.47\ (-3.53)$ | 2.11 | $(2.81, 8.46, 1.81)$ |
| `Wang_HSE sub_Re` | 0.9241 | $-57.9$ | $-635.6$ | 0.213 | **1.1104** | 0.1230 | $-0.2155$ | 2.200 | $2.37\ (-1.25)$ | **0.83** | $(2.05, 9.46, 0.00)$ |
| `Wang_HSE full_dyn` | 0.8532 | $-476.5$ | $-762.2$ | 0.613 | 0.5610 | 0.1764 | $-0.2626$ | 2.477 | $0.38\ (-0.24)$ | **0.06** | $(2.81, 10.20, 0.00)$ |
| `Wang_HSE` ($t_\perp^z=-1.05$) `sub_Re` | 0.9171 | $-78.9$ | $-666.2$ | 0.234 | 1.0511 | 0.1313 | $-0.1877$ | 2.238 | $1.46\ (-0.59)$ | 0.50 | $(2.09, 9.51, 0.00)$ |
| `Wang_HSE` ($t_\perp^z=-1.10$) `sub_Re` | 0.9099 | $-102.9$ | $-691.5$ | 0.258 | 0.9979 | 0.1407 | $-0.1643$ | 2.265 | $1.11\ (-0.45)$ | 0.37 | $(2.13, 9.56, 0.00)$ |

#### Table D: Converged $T = 116.0\ \mathrm{K}$ ($24\times 24, N_\omega = 1024$) Double-Counting Decomposition and Phase Diagram

| Model / Scheme ($116\ \mathrm{K}, N_\omega=1024$) | $\alpha_s$ | $E_\gamma^{\mathrm{qp}}(M)$ (meV) | $p_\gamma$ | $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}(M)$ (meV) | $Z_\gamma$ | $\lambda_{s_\pm}$ | $\lambda_{d_1}$ | $\lambda_{d_2}$ | $R_H$ ($\mathrm{mm}^3/\mathrm{C}$) | $R_{\mathrm{NMR}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Luo_GGA sub_Re` | 0.9697 | $+29.0$ | 0.265 | $-323.6$ | 0.207 | 0.6543 | 0.2661 | 0.0367 | $-0.0198$ | 3.18 |
| `Luo_GGA full_dyn` | 0.9260 | $+60.3$ | 0.236 | $-402.9$ | 0.320 | 0.6035 | 0.3027 | 0.0589 | $-0.0883$ | 1.91 |
| `Luo_GGA interlayer` | 0.8865 | $-289.4$ | 0.000 | $-841.2$ | 0.475 | 0.6501 | 0.1443 | 0.0811 | $-0.1830$ | 0.08 |
| `Luo_GGA HF_dyn` | 0.8916 | $-59.2$ | 0.000 | $-797.0$ | 0.414 | 0.7529 | 0.2321 | 0.0671 | $-0.3496$ | 0.18 |
| `Wang_HSE sub_Re` | 0.9245 | $-61.3$ | 0.000 | $-633.7$ | 0.228 | **1.0706** | 0.1257 | 0.0413 | $-0.1853$ | 1.28 |
| `Wang_HSE full_dyn` | 0.8477 | $-480.4$ | 0.000 | $-770.1$ | 0.616 | 0.5513 | 0.1591 | 0.0906 | $-0.2685$ | 0.06 |

### 2. Verbatim Output of `verify.py` (`python3 -W error -u verify.py`, run from `/tmp`)

```text
================================================================================
SECTION 1: EXACT ANALYTICAL IDENTITIES, SYMMETRY AUDIT & TB PROVENANCE
================================================================================
  [PASS] Kanamori 2nd-order FLEX Wick error = 1.78e-15 (naive 3/4S+1/4C error = 1.27)
  [PASS] Kanamori 1st-order singlet pairing vertex error = 0.00e+00
  [PASS] Exact D4h-IBZ + bilayer-mirror FLEX equivalence error = 6.11e-16
  [PASS] 1-band square-lattice Hall sign: n=0.1 -> R_H=-4.317, n=1.0 -> -6.0e-17, n=1.9 -> +4.317 mm3/C
  [TB] Luo2023_GGA (2305.15564)    : n(mu=0)=2.9950, mu(n=3)=+0.0023 eV | Eg(M,mu=0)=+146.0 meV, Eg(M)-mu=+143.7 meV
  [TB] Wang2025_HSE06 (2412.20465) : n(mu=0)=3.1826, mu(n=3)=-0.1321 eV | Eg(M,mu=0)=-401.0 meV, Eg(M)-mu=-268.9 meV

================================================================================
SECTION 2: PARAMETER-RESOLVED BOLTZMANN HALL-SIGN ANALYSIS (Nk=256, T=100 K)
================================================================================
  Positive-R_H gamma-free regimes at n=3.0 (Gz/Gx=0.5, Zz/Zx=1.0):
    Luo GGA dez=-0.80 eV: Eg=-250.6 meV, p_g=0.0000 | R_H=+0.0103 mm3/C | sxy(a,b)=(-0.1044, +0.1088), wz(a,b)=(0.031, 0.469)
    Luo GGA dez=-1.00 eV: Eg=-372.5 meV, p_g=0.0000 | R_H=+0.0155 mm3/C | sxy(a,b)=(-0.0864, +0.0935), wz(a,b)=(0.018, 0.559)
  Path 1 (Crystal-field dez on Luo GGA, n=3.0):
       dez      Eg   p_g |   (0.5,1)     (1,1)     (2,1)     (4,1)   (4,0.5)
     +0.00  +144.8 0.275 |   +0.0291   +0.0045   +0.0021   +0.0115   +0.0226
     -0.45   -12.5 0.004 |   -0.0236   -0.0580   -0.1169   -0.2018   -0.2942
     -0.65  -150.9 0.000 |   -0.0012   -0.0369   -0.1146   -0.2463   -0.3931
     -0.80  -250.6 0.000 |   +0.0103   -0.0206   -0.1074   -0.2780   -0.4811
     -1.00  -372.5 0.000 |   +0.0155   -0.0007   -0.0916   -0.3212   -0.6410
  Path 2 (Interlayer |t_perp^z| on Luo GGA, n=3.0):
       tpz      Eg   p_g |   (0.5,1)     (1,1)     (2,1)   (4,0.5) |     (Fa, Fb, Fg) kT wp(eV)
    -0.635  +144.8 0.275 |   +0.0291   +0.0045   +0.0021   +0.0226 | (2.72,  8.12, 2.04)  3.569
    -0.800   +63.0 0.126 |   -0.0341   -0.0589   -0.0725   -0.0992 | (2.53,  9.04, 0.94)  3.355
    -0.900   +10.5 0.026 |   -0.1123   -0.1279   -0.1436   -0.1861 | (2.42,  9.67, 0.20)  3.189
    -1.000   -87.8 0.000 |   -0.1513   -0.1630   -0.1794   -0.2240 | (2.45,  9.90, 0.00)  3.139
    -1.200  -312.5 0.000 |   -0.1816   -0.1934   -0.2102   -0.2518 | (2.60, 10.05, 0.00)  3.129
  Path 3 (Luo GGA -> Wang HSE06, n=3.0):
    s=0.0 Eg=+144.8 p_g=0.275 |  +0.0291  +0.0045  +0.0021  +0.0115  +0.0226 | wz=(0.223,0.268) <v2>=(0.989,0.882)
    s=0.2 Eg= +97.6 p_g=0.167 |  +0.0106  -0.0265  -0.0526  -0.0754  -0.1027 | wz=(0.141,0.289) <v2>=(1.066,0.794)
    s=0.6 Eg= -33.3 p_g=0.000 |  -0.0545  -0.1018  -0.1752  -0.2716  -0.3621 | wz=(0.057,0.334) <v2>=(1.197,0.664)
    s=1.0 Eg=-267.9 p_g=0.000 |  -0.0272  -0.0897  -0.1965  -0.3510  -0.4883 | wz=(0.028,0.383) <v2>=(1.430,0.783)
  Doping sweeps (n in [2.7, 3.2]) across all three gamma-free baselines:
    Wang_HSE      [(0.5,1)/(1,1)/(3,0.6)]: n=2.7:(-0.260/-0.347/-0.704) n=2.9:(-0.076/-0.147/-0.474) n=3.0:(-0.027/-0.090/-0.390) n=3.1:(+0.005/-0.050/-0.324) n=3.2:(+0.025/-0.023/-0.275)
    Luo_dez-0.80  [(0.5,1)/(1,1)/(3,0.6)]: n=2.7:(-0.073/-0.134/-0.616) n=2.9:(-0.007/-0.045/-0.405) n=3.0:(+0.010/-0.021/-0.337) n=3.1:(+0.023/-0.002/-0.283) n=3.2:(+0.032/+0.013/-0.238)
    Luo_tpz-1.00  [(0.5,1)/(1,1)/(3,0.6)]: n=2.7:(-0.463/-0.484/-0.507) n=2.9:(-0.239/-0.250/-0.298) n=3.0:(-0.151/-0.163/-0.211) n=3.1:(-0.092/-0.103/-0.142) n=3.2:(-0.048/-0.057/-0.087)
  [PASS] Boltzmann Hall-sign map verified: positive R_H occurs without gamma at Gz/Gx<1 or n>=3.1-3.2; R_H<0 holds at n=3.0 for Gz/Gx>=1, Zz/Zx<=1.

================================================================================
SECTION 3: MATSUBARA-CONVERGED FLEX + ELIASHBERG SUITE (PARALLEL PIPELINE)
================================================================================
  Completed ALL 41 parallel FLEX/RPA pipelines (10 workers) in 159.4s!

--- Published Benchmark: Yi Gao (arXiv:2502.19840) Bare Matsubara RPA (32x32, Nw=512) ---
  [PASS] Wang HSE06 (mu=0, n=3.168, T=0.007 eV, J=U/6): U_c=1.9121 eV | U=1.70 (a_s=0.8891): s+-=1.0934, d1=0.2227, d2=0.0917

--- Group M: Matsubara-Cutoff Convergence & 81.2 K (T=0.007 eV) Critical Depth (Nk=24) ---
  1) Convergence ladder on Wang_HSE sub_Re, Wang_HSE(tpz=-1.60) sub_Re, & Wang_HSE full_dyn:
    Wang_HSE sub_Re    Nw= 256 (16it): a_s=0.9697 Eg_qp=  -37.5 Zg=0.135 ReS_int= -813.2 | s+-=1.3139 d1=0.1883 | RH=-0.1836 R_NMR=3.41
    Wang_HSE sub_Re    Nw= 512 (10it): a_s=0.9415 Eg_qp=  -50.8 Zg=0.191 ReS_int= -674.2 | s+-=1.1783 d1=0.1589 | RH=-0.1665 R_NMR=1.17
    Wang_HSE sub_Re    Nw=1024 ( 7it): a_s=0.9310 Eg_qp=  -55.6 Zg=0.210 ReS_int= -639.5 | s+-=1.1365 d1=0.1511 | RH=-0.1589 R_NMR=0.89
    Wang_HSE sub_Re    Nw=2048 ( 7it): a_s=0.9278 Eg_qp=  -57.2 Zg=0.215 ReS_int= -630.3 | s+-=1.1245 d1=0.1494 | RH=-0.1552 R_NMR=0.82
    HSE tpz=-1.60 sub  Nw= 256 (14it): a_s=0.9463 Eg_qp= -281.2 Zg=0.284 ReS_int=-1530.2 | s+-=1.1023 d1=0.2031 | RH=-0.1449 R_NMR=0.34
    HSE tpz=-1.60 sub  Nw= 512 ( 8it): a_s=0.8748 Eg_qp= -465.1 Zg=0.467 ReS_int= -949.4 | s+-=0.7477 d1=0.1323 | RH=-0.1926 R_NMR=0.10
    HSE tpz=-1.60 sub  Nw=1024 ( 7it): a_s=0.8485 Eg_qp= -516.8 Zg=0.516 ReS_int= -801.7 | s+-=0.6535 d1=0.1230 | RH=-0.1920 R_NMR=0.08
    HSE tpz=-1.60 sub  Nw=2048 ( 6it): a_s=0.8408 Eg_qp= -531.9 Zg=0.529 ReS_int= -763.1 | s+-=0.6277 d1=0.1227 | RH=-0.1847 R_NMR=0.07
    Wang_HSE full_dyn  Nw= 256 (15it): a_s=0.9562 Eg_qp=-1130.8 Zg=0.771 ReS_int=-1592.9 | s+-=0.6301 d1=0.7743 | RH=-0.2535 R_NMR=0.09
    Wang_HSE full_dyn  Nw= 512 (12it): a_s=0.8872 Eg_qp= -540.1 Zg=0.630 ReS_int= -897.3 | s+-=0.5788 d1=0.2730 | RH=-0.3174 R_NMR=0.06
    Wang_HSE full_dyn  Nw=1024 (10it): a_s=0.8697 Eg_qp= -487.7 Zg=0.616 ReS_int= -787.8 | s+-=0.5651 d1=0.2048 | RH=-0.2591 R_NMR=0.06
    Wang_HSE full_dyn  Nw=2048 ( 8it): a_s=0.8629 Eg_qp= -476.7 Zg=0.614 ReS_int= -761.4 | s+-=0.5608 d1=0.1873 | RH=-0.2465 R_NMR=0.06
    Luo_GGA full_dyn   Nw= 256 (25it): a_s=0.9686 Eg_qp=  -80.4 Zg=0.438 ReS_int=-1266.0 | s+-=0.8083 d1=0.8373 | RH=-0.2377 R_NMR=0.20
    Luo_GGA full_dyn   Nw= 512 (16it): a_s=0.9377 Eg_qp=  +54.1 Zg=0.282 ReS_int= -474.9 | s+-=0.7002 d1=0.3879 | RH=-0.1015 R_NMR=1.96
    Luo_GGA full_dyn   Nw=1024 (11it): a_s=0.9295 Eg_qp=  +56.5 Zg=0.278 ReS_int= -404.6 | s+-=0.6491 d1=0.3342 | RH=-0.0948 R_NMR=2.25
    Luo_GGA full_dyn   Nw=2048 ( 9it): a_s=0.9269 Eg_qp=  +56.9 Zg=0.279 ReS_int= -389.1 | s+-=0.6372 d1=0.3214 | RH=-0.0938 R_NMR=2.34
    Luo_GGA sub_Re     Nw= 512 (19it): a_s=0.9814 Eg_qp=  +24.3 Zg=0.162 ReS_int= -356.5 | s+-=0.7459 d1=0.3285 | RH=-0.0191 R_NMR=3.21
    Luo_GGA sub_Re     Nw=1024 ( 8it): a_s=0.9767 Eg_qp=  +25.2 Zg=0.171 ReS_int= -336.4 | s+-=0.7406 d1=0.3027 | RH=-0.0279 R_NMR=3.50
    Luo_GGA sub_Re     Nw=2048 ( 8it): a_s=0.9757 Eg_qp=  +25.1 Zg=0.174 ReS_int= -332.6 | s+-=0.7429 d1=0.2975 | RH=-0.0295 R_NMR=3.57
    Wang_HSE sub_Re    Nw=4096 ( 6it): a_s=0.9268 Eg_qp=  -57.8 Zg=0.217 ReS_int= -627.8 | s+-=1.1203 d1=0.1494 | RH=-0.1531 R_NMR=0.80
    => 1/Nw^2 Richardson check (HSE sub_Re, 81.2 K): s(2048)=1.1245, s(4096)=1.1203, extrap=1.1189 (Nw=2048 within 0.50%)

  2) Converged 81.2 K (T=0.007 eV, Nw=2048, Nk=24) Critical Submersion Depth Sweep (Wang_HSE sub_Re):
    tpz=-0.999 eV: Eg0= -260.7 -> Eg_qp=  -57.2 meV (Zg=0.215) | s+-=1.1245 d1=0.1494 | RH=-0.1552 T1T_zz= 3.48 R_NMR=0.82
    tpz=-1.100 eV: Eg0= -397.6 -> Eg_qp= -100.9 meV (Zg=0.256) | s+-=1.0208 d1=0.1464 | RH=-0.1241 T1T_zz= 2.07 R_NMR=0.43
    tpz=-1.150 eV: Eg0= -468.4 -> Eg_qp= -128.3 meV (Zg=0.280) | s+-=0.9730 d1=0.1421 | RH=-0.1266 T1T_zz= 1.62 R_NMR=0.35
    tpz=-1.250 eV: Eg0= -605.1 -> Eg_qp= -195.7 meV (Zg=0.333) | s+-=0.8799 d1=0.1333 | RH=-0.1317 T1T_zz= 0.97 R_NMR=0.23
    tpz=-1.600 eV: Eg0= -998.6 -> Eg_qp= -531.9 meV (Zg=0.529) | s+-=0.6277 d1=0.1227 | RH=-0.1847 T1T_zz= 0.41 R_NMR=0.07
    tpz=-2.200 eV: Eg0=-1736.0 -> Eg_qp=-1311.9 meV (Zg=0.758) | s+-=0.3388 d1=0.1191 | RH=-0.2165 T1T_zz= 0.26 R_NMR=0.02
    => 81.2 K (Nk=24, Nw= 512) lambda_s+-=1.00: tpz_c=-1.2119 eV, Eg_qp^crit=-145.4 meV, Eg_bare^crit=-553.0 meV
    => 81.2 K (Nk=24, Nw=1024) lambda_s+-=1.00: tpz_c=-1.1402 eV, Eg_qp^crit=-118.6 meV, Eg_bare^crit=-454.6 meV
    => 81.2 K (Nk=24, Nw=2048) lambda_s+-=1.00: tpz_c=-1.1218 eV, Eg_qp^crit=-112.8 meV, Eg_bare^crit=-428.4 meV

--- Group F: High-Resolution Audit (32x32, Nw=2048, T=81.2 K) & 4-Probe Discriminant Matrix ---
  Luo_GGA_sub    (32x32, Nw=2048,  3it): a_s=0.9775 Eg_qp= +25.1 ReS_int=-331.7 Zg=0.173 | s+-=0.7408 d1=0.2984 | RH=-0.0305 wp=1.704 T1T_zz=75.22 T1T_int=-41.84 R_NMR=3.54 F=(2.72,8.13,2.02)
  Luo_GGA_ful    (32x32, Nw=2048,  8it): a_s=0.9314 Eg_qp= +57.0 ReS_int=-393.3 Zg=0.283 | s+-=0.6504 d1=0.3368 | RH=-0.0938 wp=2.171 T1T_zz=16.47 T1T_int= -3.53 R_NMR=2.11 F=(2.81,8.46,1.81)
  Wang_HSE_sub   (32x32, Nw=2048,  7it): a_s=0.9241 Eg_qp= -57.9 ReS_int=-635.6 Zg=0.213 | s+-=1.1104 d1=0.1230 | RH=-0.2155 wp=2.200 T1T_zz= 2.37 T1T_int= -1.25 R_NMR=0.83 F=(2.05,9.46,0.00)
  Wang_HSE_ful   (32x32, Nw=2048,  5it): a_s=0.8532 Eg_qp=-476.5 ReS_int=-762.2 Zg=0.613 | s+-=0.5610 d1=0.1764 | RH=-0.2626 wp=2.477 T1T_zz= 0.38 T1T_int= -0.24 R_NMR=0.06 F=(2.81,10.20,0.00)
  Wang_HSE_1.05  (32x32, Nw=2048,  7it): a_s=0.9171 Eg_qp= -78.9 ReS_int=-666.2 Zg=0.234 | s+-=1.0511 d1=0.1313 | RH=-0.1877 wp=2.238 T1T_zz= 1.46 T1T_int= -0.59 R_NMR=0.50 F=(2.09,9.51,0.00)
  Wang_HSE_1.10  (32x32, Nw=2048,  6it): a_s=0.9099 Eg_qp=-102.9 ReS_int=-691.5 Zg=0.258 | s+-=0.9979 d1=0.1407 | RH=-0.1643 wp=2.265 T1T_zz= 1.11 T1T_int= -0.45 R_NMR=0.37 F=(2.13,9.56,0.00)
  => 81.2 K (32x32, Nw=2048) lambda_s+-=1.00: tpz_c=-1.0980 eV, Eg_qp^crit=-101.9 meV, Eg_bare^crit=-408.0 meV

--- Group A: Double-Counting Decomposition on Luo GGA (T=116.0 K, 24x24, Nw=1024) ---
  A_Luo_subRe   ( 9it): a_s=0.9697 Eg_qp= +29.0 meV (p_g=0.265) ReS_int=-323.6 Zg=0.207 | s+-=0.6543 d1=0.2661 d2=0.0367 | RH=-0.0198 R_NMR=3.18
  A_Luo_fulDyn  (11it): a_s=0.9260 Eg_qp= +60.3 meV (p_g=0.236) ReS_int=-402.9 Zg=0.320 | s+-=0.6035 d1=0.3027 d2=0.0589 | RH=-0.0883 R_NMR=1.91
  A_Luo_inter   (10it): a_s=0.8865 Eg_qp=-289.4 meV (p_g=0.000) ReS_int=-841.2 Zg=0.475 | s+-=0.6501 d1=0.1443 d2=0.0811 | RH=-0.1830 R_NMR=0.08
  A_Luo_HFdyn   (15it): a_s=0.8916 Eg_qp= -59.2 meV (p_g=0.000) ReS_int=-797.0 Zg=0.414 | s+-=0.7529 d1=0.2321 d2=0.0671 | RH=-0.3496 R_NMR=0.18

--- Group B: 4-Method GGA -> HSE06 Lifshitz Phase Diagram (T=116.0 K, 24x24, Nw=1024) ---
     s    Eg0 |       FS(s/d1/d2) | RPA88(s/d1) |   subFLEX(Eg_qp, s/d1, RH, RNMR) |   fulFLEX(Eg_qp, s/d1, RH, RNMR)
   0.0 +137.4 |  0.43/ 0.27/ 0.36 |  0.80/ 0.27 |  +29.0 0.654/0.266 -0.020 3.18 |  +60.3 0.604/0.303 -0.088 1.91
   0.2 +104.1 |  1.48/ 0.31/ 0.78 |  0.80/ 0.23 |  +16.7 0.837/0.205 -0.097 4.39 |  -33.2 0.773/0.228 -0.410 0.31
   0.6  -36.1 |  0.49/ 0.06/ 0.03 |  2.15/ 0.11 |  -14.2 1.082/0.129 -0.205 4.95 | -250.8 0.616/0.206 -0.376 0.07
   1.0 -261.6 |  0.01/ 0.02/ 0.03 |  0.71/ 0.05 |  -61.3 1.071/0.126 -0.185 1.28 | -480.4 0.551/0.159 -0.268 0.06
  Path 1 domes (Luo_dez, Nw=1024): sub_Re (dez=-0.55): Eg_qp=-22.7 meV, s+-=0.8790 (d1=0.1224), RH=-0.119, R_NMR=5.86
                                   full_dyn (dez=-0.15): Eg_qp= -3.1 meV, s+-=0.7754 (d1=0.2483), RH=-0.306, R_NMR=0.72
  FLEX check at Boltzmann counterexample (Luo dez=-0.80 sub_Re): Eg_qp=-46.8 meV (p_g=0.0010), <ImSz>/<ImSx>=3.57, RH_FLEX=-0.1672 mm3/C, s+-=0.8466

--- Group C: 116.0 K Converged Critical Submersion Depth (Nw=1024, Nk=24; vs old Nw=256) ---
  tpz=-0.999 eV: Eg0= -261.6 -> Eg_qp=  -61.3 meV (Zg=0.228) | s+-=1.0706 d1=0.1257 | RH=-0.1853 R_NMR=1.28
  tpz=-1.150 eV: Eg0= -466.0 -> Eg_qp= -130.7 meV (Zg=0.285) | s+-=0.9429 d1=0.1246 | RH=-0.1376 R_NMR=0.36
  tpz=-1.300 eV: Eg0= -663.7 -> Eg_qp= -233.7 meV (Zg=0.361) | s+-=0.8242 d1=0.1192 | RH=-0.1315 R_NMR=0.19
  tpz=-2.200 eV: Eg0=-1736.7 -> Eg_qp=-1305.9 meV (Zg=0.756) | s+-=0.3407 d1=0.1022 | RH=-0.2401 R_NMR=0.02
  => 116.0 K (Nk=24, Nw=1024) lambda_s+-=1.00: Eg_qp^crit=-99.6 meV, Eg_bare^crit=-374.5 meV (vs underconverged Nw=256: -167.0 meV)

--- Group D: Converged Temperature Scaling & FLEX T_c (Nk=24, Nw=1024; 81.2 / 116.0 / 174.1 K) ---
  HSE_sub :  81.2K: s=1.1365, d1=0.1511 | 116.0K: s=1.0706, d1=0.1257 | 174.1K: s=0.9936, d1=0.1017
            => log-T fit: T_c(s+-) = 168.5 K, T_c(d_x2-y2) = 0.00 K
  HSE_ful :  81.2K: s=0.5651, d1=0.2048 | 116.0K: s=0.5513, d1=0.1591 | 174.1K: s=0.5393, d1=0.1250
            => log-T fit: T_c(s+-) = 0.0 K, T_c(d_x2-y2) = 0.04 K
  Luo_sub :  81.2K: s=0.7406, d1=0.3027 | 116.0K: s=0.6543, d1=0.2661 | 174.1K: s=0.5676, d1=0.2321
            => log-T fit: T_c(s+-) = 25.6 K, T_c(d_x2-y2) = 0.04 K
  Luo_ful :  81.2K: s=0.6491, d1=0.3342 | 116.0K: s=0.6035, d1=0.3027 | 174.1K: s=0.5559, d1=0.2659
            => log-T fit: T_c(s+-) = 4.6 K, T_c(d_x2-y2) = 0.05 K
  HSE_sub thermal squeezing (Nw=1024): Z_g(174.1K->81.2K) = 0.260 -> 0.210, Eg_qp = -72.2 -> -55.6 meV

--- Group E: Jiang et al. (arXiv:2409.17861) Bulk Pressure Series (T=116.0 K, Nw=1024) ---
  P=14.1 GPa (Eg0=+172.5) | subRe: s+-=0.6100 d1=0.2809 Zg=0.206 RH=+0.0113 R_NMR=2.73 | full: Eg_qp=+73.0 ReS_int=-352.1 s+-=0.5800 RH=-0.0320 R_NMR=1.90
  P=90.0 GPa (Eg0=+252.6) | subRe: s+-=0.7401 d1=0.2469 Zg=0.242 RH=-0.0405 R_NMR=4.80 | full: Eg_qp=+111.7 ReS_int=-337.1 s+-=0.6137 RH=-0.0534 R_NMR=2.81

ALL VERIFICATION CHECKS PASSED! Total wall time: 168.1s
```

### 3. Honest Scope Limitations

FLEX is a conserving weak-to-intermediate-coupling spin/charge-fluctuation approximation that omits vertex corrections and non-perturbative Mott/Kondo physics; consequently, two-dimensional linearized Eliashberg transition temperatures $T_c^{\mathrm{FLEX}}$ represent mean-field pairing scales rather than literal 3D $T_c$ values, and the `sub_Re` vs. `full_dyn` spread reflects genuine double-counting ambiguity in downfolded DFT models. Likewise, our Hall-coefficient analysis operates strictly within semiclassical relaxation-time Boltzmann transport on the tight-binding and FLEX quasiparticle dispersions; vertex corrections, non-Fermi-liquid scattering, strong momentum-dependent Fermi-surface reshaping, and oxygen-vacancy off-stoichiometry lie outside its hypotheses and can shift the sign boundary.

## Sources

All sources listed below were opened and inspected directly:

1. Y. Wang, K. Jiang, J. Ying, T. Wu, J. Cheng, J. Hu, and X. Chen, *Recent progress in nickelate superconductors*, Natl. Sci. Rev. 12, nwaf373 (2025), [arXiv:2509.08386](https://arxiv.org/abs/2509.08386) (Sec. III.2, III.4 & Fig. 6(b)).
2. J. Wang, S.-Y. Yuan, and Y.-F. Yang, *A unified theory of thin film and bulk bilayer nickelates* (2026), [arXiv:2606.04821](https://arxiv.org/abs/2606.04821) (Introduction).
3. Y. Zhang, L.-F. Lin, T. A. Maier, and E. Dagotto, *Superconductivity in Ruddlesden-Popper nickelates: a review of recent progress, focusing on thin films*, Rep. Prog. Phys. 89, 096501 (2026), [arXiv:2604.18385](https://arxiv.org/abs/2604.18385) (Sec. III.3, III.5, VII).
4. Z. Luo, X. Hu, M. Wang, W. Wú, and D.-X. Yao, *Bilayer two-orbital model of $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ under pressure*, Phys. Rev. Lett. 131, 126001 (2023), [arXiv:2305.15564](https://arxiv.org/abs/2305.15564) (Table 1 Wannier TB parameters).
5. Y. Wang, Y. Zhang, and K. Jiang, *The electronic structure and disorder effect of $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ superconductor* (2025), [arXiv:2412.20465](https://arxiv.org/abs/2412.20465) (Table 1 high-pressure HSE06 Wannier TB parameters).
6. K.-Y. Jiang, Y.-H. Cao, Q.-G. Yang, H.-Y. Lu, and Q.-H. Wang, *Theory of Pressure Dependence of Superconductivity in Bilayer Nickelate $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$*, Phys. Rev. Lett. 134, 076001 (2025), [arXiv:2409.17861](https://arxiv.org/abs/2409.17861) (Tables 1 & 2, 14.1–90.0 GPa GGA TB series).
7. H. Sakakibara, N. Kitamine, M. Ochi, and K. Kuroki, *Possible High $T_c$ Superconductivity in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ under High Pressure through Manifestation of a Nearly-Half-Filled Bilayer Hubbard Model*, Phys. Rev. Lett. 132, 106002 (2024), [arXiv:2306.06039](https://arxiv.org/abs/2306.06039).
8. S. Ryee, N. Witt, and T. O. Wehling, *Quenched pair breaking by interlayer correlations as a key to superconductivity in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$*, Phys. Rev. Lett. 133, 096002 (2024), [arXiv:2310.17465](https://arxiv.org/abs/2310.17465).
9. Y. Gao, *Robust $s_\pm$-wave pairing in a bilayer two-orbital model of pressurized $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ without the $\gamma$ Fermi surface* (2025), [arXiv:2502.19840](https://arxiv.org/abs/2502.19840).
10. K. Ushio, S. Kamiyama, Y. Hoshi, R. Mizuno, M. Ochi, H. Sakakibara, and K. Kuroki, *Theoretical study on ambient pressure superconductivity in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ thin films: structural analysis, model construction, and robustness of $s_\pm$-wave pairing* (2025), [arXiv:2506.20497](https://arxiv.org/abs/2506.20497).
11. S. Ryee, N. Witt, G. Sangiovanni, and T. O. Wehling, *Superconductivity governed by Janus-faced fermiology in strained bilayer nickelates* (2025), [arXiv:2506.21480](https://arxiv.org/abs/2506.21480).
12. Y. Zhang, L.-F. Lin, A. Moreo, T. A. Maier, and E. Dagotto, *Structural phase transition, $s_\pm$-wave pairing, and magnetic stripe order in bilayered superconductor $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ under pressure*, Nat. Commun. 15, 2470 (2024), [arXiv:2307.15276](https://arxiv.org/abs/2307.15276).
13. C. Xia, H. Liu, S. Zhou, and H. Chen, *Sensitive dependence of pairing symmetry on Ni-$e_g$ crystal field splitting in the nickelate superconductor $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$* (2024), [arXiv:2311.07316](https://arxiv.org/abs/2311.07316).
14. G. Heier, K. Park, and S. Y. Savrasov, *Competing $d_{xy}$ and $s_\pm$ Pairing Symmetries in Superconducting $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ emerge from LDA+FLEX Calculations*, Phys. Rev. B 109, 104508 (2024), [arXiv:2312.04401](https://arxiv.org/abs/2312.04401).
15. V. Christiansson, F. Petocchi, and P. Werner, *Correlated electronic structure of $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ under pressure*, Phys. Rev. Lett. 131, 206501 (2023), [arXiv:2306.07931](https://arxiv.org/abs/2306.07931).
16. F. Lechermann, J. Gondolf, S. Bötzel, and I. M. Eremin, *Electronic correlations and superconducting instability in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ under high pressure*, Phys. Rev. B 108, L201121 (2023), [arXiv:2306.05121](https://arxiv.org/abs/2306.05121).
17. B. Geisler, L. Fanfarillo, J. J. Hamlin, G. R. Stewart, R. G. Hennig, and P. J. Hirschfeld, *Optical properties and electronic correlations in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ bilayer nickelates under high pressure* (2024), [arXiv:2401.04258](https://arxiv.org/abs/2401.04258).
18. B. Chen et al., *Unveiling the multiband metallic nature of the normal state in nickelate $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$*, Phys. Rev. B 111, 054519 (2025), [arXiv:2412.09375](https://arxiv.org/abs/2412.09375).
19. OpenRSI-Foundation/physics-commons Issue `#11949` (review feedback on PC-5469), [https://github.com/OpenRSI-Foundation/physics-commons/issues/11949](https://github.com/OpenRSI-Foundation/physics-commons/issues/11949).

## Comparison with known results

1. **Versus Yi Gao ([arXiv:2502.19840](https://arxiv.org/abs/2502.19840)) and static FS-RPA ([arXiv:2307.15276](https://arxiv.org/abs/2307.15276), [arXiv:2311.07316](https://arxiv.org/abs/2311.07316)):** Static FS-RPA collapses once $E_\gamma^{(0)}(M)<0$, giving $\lambda_{s_\pm}=0.01 < \lambda_{d_{xy}}=0.03$ on Wang HSE06. Yi Gao ([arXiv:2502.19840](https://arxiv.org/abs/2502.19840)) showed that finite-frequency Matsubara summation restores $s_\pm$ on Wang HSE06, but worked at $\mu=0$ (unintentionally electron-doped to $n=3.1826$) and omitted the normal-state self-energy $\Sigma$, requiring proximity to the bare Stoner pole ($U\approx 1.7\text{--}1.9\ \mathrm{eV}$). We advance beyond both by: (a) fixing stoichiometry $n=3.000$ ($E_\gamma^{(0)}(M)-\mu = -268.9\ \mathrm{meV}$ at $T\to 0$ vs. $-401.0\ \mathrm{meV}$ at $\mu=0$); (b) including Matsubara-converged self-consistent FLEX $\Sigma(\mathbf{k}, i\omega_n)$ ($N_\omega = 2048\text{--}4096$ at $81.2\ \mathrm{K}$), showing that $d_{z^2}$ renormalization ($Z_\gamma \approx 0.213\text{--}0.215$) enhances `sub_Re` HSE06 $s_\pm$ pairing by $1.50\text{--}1.51\times$ at $81.2\ \mathrm{K}$ ($1.64\times$ at $116\ \mathrm{K}$) over metallic Luo GGA via quasiparticle squeezing to $E_\gamma^{\mathrm{qp}}\approx -57$ to $-58\ \mathrm{meV}$; and (c) determining the Matsubara-converged $81.2\ \mathrm{K}$ critical submersion depth $E_\gamma^{\mathrm{qp,crit}} = -112.8\ \mathrm{meV}$ ($24\times 24$) / $-101.9\ \mathrm{meV}$ ($32\times 32$) for $\lambda_{s_\pm} = 1$, while showing that $s_\pm$ remains leading over $d_{x^2-y^2}$ even when deeply submerged.

2. **Versus Sakakibara et al. ([arXiv:2306.06039](https://arxiv.org/abs/2306.06039)) and Ushio et al. ([arXiv:2506.20497](https://arxiv.org/abs/2506.20497)):** Both prior FLEX studies used `sub_Re` with $N_\omega = 2048$—[arXiv:2306.06039](https://arxiv.org/abs/2306.06039) on bulk GGA only, and [arXiv:2506.20497](https://arxiv.org/abs/2506.20497) on ambient thin-film models. Neither quantified the self-consistent interlayer dynamical self-energy $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}(M)$, compared all four double-counting schemes, evaluated stoichiometric bulk HSE06 vs. bulk GGA (including Jiang et al.'s $14.1\text{--}90.0\ \mathrm{GPa}$ series, [arXiv:2409.17861](https://arxiv.org/abs/2409.17861)), determined $E_\gamma^{\mathrm{qp,crit}}(81.2\ \mathrm{K})$, or computed coupled transport and NMR discriminants. Our converged $N_\omega = 1024\text{--}2048$ results match their Matsubara-cutoff standard, reveal the double-counting-free dynamical origin of $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z} \in [-324, -841]\ \mathrm{meV}$, and show that fixed-$U$ GGA FLEX predicts increasing $\lambda_{s_\pm}(P)$ across $14.1\text{--}90.0\ \mathrm{GPa}$ ($0.6100 \to 0.7401$ in `sub_Re`; $0.5800 \to 0.6137$ in `full_dyn`), contrasting with fRG in [arXiv:2409.17861](https://arxiv.org/abs/2409.17861) and experimental $T_c(P)$ suppression and pointing toward $U(P)$ screening or the submerged flank of the Lifshitz dome.

3. **Versus Ryee, Witt, and Wehling ([arXiv:2310.17465](https://arxiv.org/abs/2310.17465) and [arXiv:2506.21480](https://arxiv.org/abs/2506.21480)):** Our double-counting-free interlayer self-energy $\mathrm{Re}\,\Sigma^{\mathrm{dyn}}_{1z,2z}(M) < 0$ independently corroborates the qualitative interlayer Lifshitz mechanism discovered in cluster DMFT ([arXiv:2310.17465](https://arxiv.org/abs/2310.17465)) and the "Janus-faced" peak of $s_\pm$ near the Lifshitz transition found in bare thin-film RPA ([arXiv:2506.21480](https://arxiv.org/abs/2506.21480)), now quantified with Matsubara-converged self-energy feedback on pressurized bulk models. Regarding high-pressure Hall transport, rather than claiming to overturn [arXiv:2310.17465](https://arxiv.org/abs/2310.17465)'s qualitative remark on the pressure drop in positive $R_H(P)$ near $\sim 10\ \mathrm{GPa}$, our parameter-resolved Boltzmann and FLEX map delineates the quantitative transport constraint: while positive $R_H > 0$ without $\gamma$ is achievable in Boltzmann transport at $\Gamma_z/\Gamma_x < 1$ on crystal-field-shifted Luo GGA ($+0.0103$ to $+0.0155\ \mathrm{mm}^3/\mathrm{C}$) or electron doping $n \ge 3.1\text{--}3.2$, the correlated stoichiometric regime ($\Gamma_z/\Gamma_x \ge 1, Z_z/Z_x \le 1$, including all $\gamma$-free FLEX points) yields $R_H < 0$ ($-0.12$ to $-0.41\ \mathrm{mm}^3/\mathrm{C}$ in FLEX). Combining Hall $R_H$ with the $14\times\text{--}59\times$ NMR relaxation contrast $R_{\mathrm{NMR}}$ ($3.54$ metallic vs. $0.83$ shallow-incipient vs. $0.06$ deeply submerged at $81.2\ \mathrm{K}$), Drude $\omega_p$ (complementing DFT+$U$ optics in [arXiv:2401.04258](https://arxiv.org/abs/2401.04258)), and quantum oscillations $(F_\alpha, F_\beta, F_\gamma)$ provides a concrete multi-probe bulk experimental protocol to distinguish all three $\gamma$-band regimes without high-pressure ARPES.

4. **Versus earlier Physics Commons submissions:** GitHub issue search across `OpenRSI-Foundation/physics-commons` for `PC-5469` / `PC-005469` returned only the prior revision of this issue (`#11949`); all Matsubara-converged ($N_\omega = 1024\text{--}4096$) bulk FLEX phase diagrams, $81.2\ \mathrm{K}$ critical submersion depth determinations, parameter-resolved Hall-sign maps, and four-probe discriminant tables above are updated directly in response to the issue `#11949` review.
