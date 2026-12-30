# PC-6673: First-principles calibration of the effective Coulomb pseudopotential in two-dimensional superconductors

## Result

Using microscopic Slonczewski–Weiss–McClure (SWMcC) $\mathbf{k}\cdot\mathbf{p}$ tight-binding Hamiltonians for superconducting few-layer graphene—primarily rhombohedral trilayer graphene (RTG, $N=3$, in both full-metal $g_f=4$ and half-metal $g_f=2$ phases), benchmarked against Bernal bilayer graphene (BBG, $N=2$) and rhombohedral tetralayer graphene (ABCA-4G, $N=4$)—combined with a microscopically computed momentum- and frequency-dependent RPA screened dual-gate Coulomb interaction $W^C(\mathbf{q}, i\Omega_m)$ (including intraband and $v\leftrightarrow c$ interband polarization and Bloch form factors) and acoustic/optical electron-phonon kernels, we solve the full-bandwidth linearized Matsubara Eliashberg eigenvalue problem across static RPA (`s-GW`$\!_{\mathrm{static}}$), quasiparticle-projected dynamical GW (`s-qpGW` and `s-qpGW+$Z^C$`), and full dynamical GW (`s-GW+$Z^C$`). Downfolding exactly onto a low-energy Matsubara cutoff $|\omega_n| \le \omega_c$ (baseline $\omega_c = 15\,\mathrm{meV}$, swept over $5\text{–}40\,\mathrm{meV}$) in the intervalley $A_1$ ($s$-wave spin-singlet / $f$-wave spin-triplet) pairing channel—and checking 2D multi-sheet Fermi-surface anisotropy in both $A_1$ and unconventional $E$ ($p$-wave) channels—yields five main quantitative results:

1. **Exact algebraic reduction framework and representability bound:**
   - Exact Löwdin / Schur-complement block elimination of $|\omega_n| > \omega_c$ reduces the full-bandwidth Eliashberg problem identically (verified to $\le 6.7\times 10^{-16}$) to a low-energy effective Coulomb operator $K^{C,\mathrm{eff}}_{LL}(\omega_c)$.
   - Because a static scalar pseudopotential $\mu^*(\omega_c)$ enters the reduced low-energy Eliashberg matrix as a rank-1 perturbation $M_{\mathrm{ph},LL} - \mu^*\mathbf{u}_L\mathbf{u}_L^T$, the calibrated $\mu^*_{\mathrm{eff}}(\omega_c)$ reproducing a dynamical eigenvalue $\lambda_{\mathrm{dyn}}$ is given in closed form by the Cauchy secular equation $\mu^*_{\mathrm{eff}} = [\mathbf{u}_L^T (M_{\mathrm{ph},LL} - \lambda_{\mathrm{dyn}} I)^{-1}\mathbf{u}_L]^{-1}$ (verified to $7.8\times 10^{-16}$). By Cauchy interlacing, a positive repulsive static $\mu^* \in (0,\infty)$ can represent $\lambda_{\mathrm{dyn}}$ **only** inside $(d_2^\perp, d_1)$, where $d_1 > d_2$ are the top two phonon-only eigenvalues on $|\omega_n| \le \omega_c$; whenever dynamical screening enhances pairing above the phonon-only ceiling ($\lambda_{\mathrm{dyn}} > d_1$), any scalar $\mu^*_{\mathrm{eff}}$ is forced negative ($\mu^*_{\mathrm{eff}} < 0$), signaling qualitative failure of repulsive pseudopotential reduction.
   - In the linearized $T\to T_c$ limit for Fermi-surface states, the `s-qpGW` construction of Spataru et al. (`arXiv:2605.21700`, Eq. 18) reduces without Padé continuation to replacing $W^C(i\omega_n - i\omega_m) \to W^C(i\omega_m)$. Because this kernel is independent of the external frequency $\omega_n$, the pure-electronic ($g_{\mathrm{ph}} = 0$) `s-qpGW` operator has rank at most $N_\xi$ and strictly nonpositive spectrum (maximum nonzero eigenvalue $-0.00925$ at RTG SC1 in hBN), proving that `s-qpGW` suppresses pure-plasmonic $A_1$ pairing even where full `s-GW+$Z^C$` exhibits a pure-electronic instability ($\lambda_{\mathrm{el}} = +1.076 > 1$ at $T=0.10\,\mathrm{K}$).

2. **Three-regime screening phase diagram at RTG SC1 ($D=30\,\mathrm{meV}$, $n_e=-1.80\times 10^{12}\,\mathrm{cm}^{-2}$, $g_f=4$, $E_F^* = 4.09\,\mathrm{meV}$, $\omega_c = 15\,\mathrm{meV}$):**
   Real-axis loss spectra $-\Im\epsilon^{-1}(q, \omega+i\eta)$ link the validity of static $\mu^*$ reduction directly to whether the dual-gate acoustic plasmon is undamped ($\mathrm{PL}$) or Landau-damped ($\mathrm{LD}$), controlled by the two dimensionless observables $\delta_W(\omega_c) \equiv [W^C_{\mathrm{FS}}(i\omega_c) - W^C_{\mathrm{FS}}(0)] / W^C_{\mathrm{FS}}(0)$ and the lowest-Matsubara Coulomb mass enhancement $Z^C(0)$:
   - **Regime I — Controlled static $\mu^*$ reduction ($\delta_W(\omega_c) \lesssim 1.0$, $Z^C(0) \lesssim 0.12$; realized in high-$\kappa$ close-gate environments, e.g., $\epsilon_r = 16$, $d \le 2\,\mathrm{nm}$):** The acoustic plasmon dissolves completely into intraband Landau damping ($\mathrm{LD}$, peak loss $L \le 1.4$ at all $q$). At $(\epsilon_r, d) = (16, 2\,\mathrm{nm})$ and $T=0.10\,\mathrm{K}$, static RPA ($\mu^* = 0.138$), `s-qpGW` ($0.128$), `s-qpGW+$Z^C$` ($0.140$), and `s-GW+$Z^C$` ($0.117$) converge closely; at $T = T_c$ ($g_{\mathrm{ph}} = 2.2 g_0$), all three schemes yield nearly identical transition temperatures $T_c \in [178.8, 190.2]\,\mathrm{mK}$ ($\pm 3\%$), identical $\mu^*(T_c) \in [0.1404, 0.1445]$ ($\pm 1.5\%$), small operator defect ($\varepsilon_{\mathrm{op}} \le 0.24$), and small $T$-slope transferability error ($\varepsilon_{\mathrm{slope}} = 2.5\text{–}8.1\%$). At $(16, 1\,\mathrm{nm})$, $\mu^*_{\mathrm{stat}} = 0.109$ and $\mu^*_{\mathrm{qpGW}} = \mu^*_{\mathrm{sGW}+Z_C} = 0.107$.
   - **Regime II — Intermediate dynamical renormalization ($1.0 < \delta_W(\omega_c) \lesssim 3.0$ or $0.12 < Z^C(0) \lesssim 0.35$; e.g., high-$\kappa$ $\epsilon_r = 16, d = 20\,\mathrm{nm}$ or hBN close gate $\epsilon_r = 4, d = 2\,\mathrm{nm}$):** A sharp undamped acoustic plasmon survives at $q \le 0.10\,\mathrm{nm}^{-1}$ ($\omega_{\mathrm{pl}} = 8\text{–}28\,\mathrm{meV}$, $L = 7.0\text{–}12.4$). Calibrated $\mu^*$ remains positive, but dynamical screening reduces it substantially relative to static RPA—at $(16, 20\,\mathrm{nm})$: $\mu^*_{\mathrm{stat}} = 0.164 \to \mu^*_{\mathrm{qpGW}} = 0.131 \to \mu^*_{\mathrm{sGW}+Z_C} = +0.070$—while non-fitted Schur operator defects ($\varepsilon_{\mathrm{op}} = 0.32\text{–}0.63$), eigenvector distortion ($\varepsilon_\phi = 0.65$), and $T$-slope error in `s-GW+$Z^C$` ($\varepsilon_{\mathrm{slope}} = 31.2\%$, $T_c$ boosted $2.6\times$ from $112.9$ to $295.1\,\mathrm{mK}$) already exceed controlled accuracy.
   - **Regime III — Breakdown of static $\mu^*$ reduction ($\delta_W(\omega_c) > 3.0$ or $Z^C(0) > 0.35$; standard hBN encapsulation $\epsilon_r = 4, d \ge 10\,\mathrm{nm}$, low-$\epsilon_r$ substrates, van Hove / low-density fillings, and half-metal $g_f = 2$):** A strong undamped acoustic plasmon ($\omega_{\mathrm{pl}} = 15\text{–}46.5\,\mathrm{meV}$, $L = 9.6\text{–}16.6$) drives severe frequency dependence across the entire phonon and cutoff window. At standard hBN $(\epsilon_r = 4, d = 20\,\mathrm{nm})$, $\mu^*_{\mathrm{stat}} = 0.180$, $\mu^*_{\mathrm{qpGW}} = 0.120$ (with Schur $\varepsilon_{\mathrm{op}} = 0.421$, non-fitted $\varepsilon_\lambda = 31.2\%$, phonon-spectrum non-universality span $0.0766$), and full `s-GW+$Z^C$` reverses sign to $\mu^*_{\mathrm{sGW}+Z_C} = -0.037$ (anomalous-only $\mu^*_{\mathrm{anom}} = -0.159$, $\varepsilon_{\mathrm{op}} = 0.559$, $\varepsilon_\phi = 0.665$, $T$-slope error $\varepsilon_{\mathrm{slope}} = 47.6\%$). Across the SC1 sweep, sign reversal $\mu^*_{\mathrm{sGW}+Z_C} < 0$ occurs sharply at $Z^C(0)/\mu_0 \gtrsim 2.0$ ($\epsilon_r \le 5.9$ at $d=20\,\mathrm{nm}$, or $d \ge 10\,\mathrm{nm}$ at $\epsilon_r=4$). Retaining $v\leftrightarrow c$ interband screening across the $2D \approx 53.9\,\mathrm{meV}$ gap is essential: omitting it spuriously deepens $\mu^*_{\mathrm{sGW}+Z_C}$ at hBN from $-0.037$ to $-0.136$ and inflates $Z^C(0)$ from $0.515$ to $0.718$.

3. **Band-filling, van Hove singularity (VHS), flavor-degeneracy ($g_f=2$), and layer-number ($N=2,3,4$) dependence + universal scaling collapse:**
   - Because the valence band edge lies only $E_F^* = 0.41\text{–}4.09\,\mathrm{meV}$ above $\mu$ across the Lifshitz/VHS and SC1 fillings ($n_e \in [-0.25, -1.80]\times 10^{12}\,\mathrm{cm}^{-2}$), static finite-band repulsion surges dramatically toward the VHS: at $n_e = -0.45\times 10^{12}\,\mathrm{cm}^{-2}$ ($E_F^* = 0.60\,\mathrm{meV}$, hBN), $\mu^*_{\mathrm{stat}} = 0.590$ ($4.7\times$ larger than the constant-DOS Morel–Anderson estimate $0.125$ of `arXiv:2610.18286`, while static Thomas–Fermi underestimates the bare static RPA coupling $\mu_0 = 0.634$ by $3.69\times$ due to the sharp $q$-decay of the VHS Lindhard bubble).
   - Right at the VHS under stronger dielectric screening ($n_e = -0.45\times 10^{12}$, $\epsilon_r = 16, d = 20\,\mathrm{nm}$), we find a **VHS intra-window unscreening reversal** in `s-qpGW`: $\mu^*_{\mathrm{qpGW}} = 0.537 > \mu^*_{\mathrm{stat}} = 0.522$. Because $E_F^* = 0.60\,\mathrm{meV} \ll \omega_c$, dynamical unscreening inside $|\omega_m| \lesssim \omega_{\mathrm{ph}}$ increases the numerator of the anomalous Coulomb self-energy faster than the collapsed high-energy DOS increases its Tolmachev–Morel–Anderson denominator.
   - Reducing flavor degeneracy from full metal ($g_f=4$) to half metal ($g_f=2$, SC2 regime at $D=20\,\mathrm{meV}$) weakens RPA screening by $\sim 2\times$, pushing static $\mu^*$ up to $0.825$ ($n_e = -0.25\times 10^{12}$) and $0.382$ ($n_e = -0.50\times 10^{12}$, hBN) while doubling $Z^C(0)$ to $0.836\text{–}1.280$.
   - Comparing BBG ($N=2$, VHS $n_e = -0.55\times 10^{12}$), RTG ($N=3$, SC1), and ABCA-4G ($N=4$, SC1 $n_e = -2.20\times 10^{12}$) shows that steeper flat-band screening in thicker layers moderately lowers $\delta_W(\omega_c)$ (from $14.5$ in BBG-VHS to $4.54$ in RTG-SC1 and $3.74$ in 4G-SC1 in hBN), yet **all three multilayers remain firmly in Regime III under standard hBN encapsulation and enter Regime I only under high-$\kappa$ close-gate screening** $(\epsilon_r = 16, d = 2\,\mathrm{nm})$.
   - Across all 44 verified parameter combinations spanning $\epsilon_r \in [2,40]$, $d \in [1,100]\,\mathrm{nm}$, $n_e \in [-0.25, -3.50]\times 10^{12}\,\mathrm{cm}^{-2}$, $g_f \in \{2,4\}$, and $N \in \{2,3,4\}$, the `s-qpGW` Schur operator defect collapses onto a single monotonic function of $\ln[1+\delta_W(\omega_c)]$ with Pearson correlation $r = 0.9860$.

4. **Cutoff RG-flow failure and phonon-spectrum non-universality:**
   - Sweeping $\omega_c \in [5, 40]\,\mathrm{meV}$ at RTG SC1 shows that even static RPA deviates strongly from standard logarithmic Tolmachev–Morel–Anderson flow ($\Delta(1/\mu^*) = 1.120$ vs naive $\ln(40/5) = 2.079$) owing to the $4.09\,\mathrm{meV}$ valence band edge, while dynamical `s-qpGW` flattens the flow further to $0.643$ and full `s-GW+$Z^C$` violates repulsive RG flow completely at hBN ($\mu^* < 0$ across the entire range).
   - Varying the phonon strength ($g_{\mathrm{ph}}/g_0 \in \{1.0, 1.4, 2.0\}$) and adding a $50\%$ optical phonon branch ($\omega_{\mathrm{opt}} = 175\,\mathrm{meV}$) shifts the calibrated $\mu^*$ by $0.0766$ (`s-qpGW`) and $0.0810$ (`s-GW+$Z^C$`) at hBN $(4,20\,\mathrm{nm})$, compared with $0.0399$ and $0.0582$ at close-gate $(16,2\,\mathrm{nm})$.

5. **2D multi-sheet annular Fermi-surface anisotropy and pairing-channel dependence ($A_1$ vs $E$):**
   - Exact $C_{3v}$-projected 2D Fermi-surface Eliashberg calculations on the inner and outer rings of the RTG annular Fermi surface reproduce the static Kohn–Luttinger hierarchy of Ghazaryan et al. (`arXiv:2109.00011`, leading $E$ $p$-wave $0.0262$ vs $A_1$ extended-$s$ $0.0141$ at SC1 hBN).
   - In the phonon-assisted $A_1$ channel, multi-sheet anisotropy induces a large inner/outer ring gap ratio ($+2.24$ static RPA at SC1 hBN) while shifting the scalar $\mu^*_{\mathrm{stat}}$ modestly ($0.1672$ anisotropic vs $0.1843$ isotropic, $-9.3\%$).
   - By contrast, in the unconventional $E$ ($p$-wave) and purely electronic $A_1$ (extended-$s$, inner/outer sign-changing) channels, a momentum-independent static $\mu^*$ vanishes identically ($E$) or misses the opposite-sign ring structure ($A_1$ ext-$s$), while dynamical RPA screening enhances the pure-electronic pairing eigenvalues by an order of magnitude at SC1 hBN ($\lambda_E: 0.189 \to 1.368$; $\lambda_{A_1,\mathrm{ext}\text{-}s}: 0.102 \to 2.166$) and collapses back down only in Regime I ($\lambda_E: 0.037 \to 0.092$ at $\epsilon_r = 16, d = 2\,\mathrm{nm}$).

---

## Claim

`partial result`

This work provides a self-contained microscopic calibration of $\mu^*(\omega_c)$, exact algebraic downfolding identities, multi-criterion reduction-error maps, and sharp dimensionless breakdown boundaries across carrier density, flavor degeneracy, layer number, dielectric/gate environment, and pairing channel for superconducting few-layer graphene using published SWMcC tight-binding Hamiltonians and dynamical RPA (`s-GW` / `s-qpGW` / `s-GW`$\!_{\mathrm{static}}$). It is classified as a `partial result` rather than a full first-principles resolution because (i) electronic bands and electron-phonon vertices are modeled by published continuum SWMcC + deformation-potential/optical kernels rather than plane-wave DFT/DFPT+GW+Wannier calculations, and (ii) vertex corrections beyond one-loop GW/RPA and mutual plasmon-phonon hybridization—which become quantitatively decisive precisely inside our identified Regime III where `s-GW+$Z^C$` and `s-qpGW` diverge—remain open for beyond-GW many-body methods.

---

## Which open part

This result directly addresses the core open problem stated in Physics Commons **PC-6673** (posed in `arXiv:2605.21700` and explicitly restated as open in `arXiv:2610.18286`, Discussion):

1. **Microscopic dynamical-screening calibration of $\mu^*(\omega_c)$ in superconducting few-layer graphene:** Moving beyond bulk phenomenological $\mu^* \in [0.1, 0.2]$ (`arXiv:2311.02494`), static Thomas–Fermi ladder screening (`arXiv:2204.09811`), static-Lindhard constant-DOS Morel–Anderson estimates (`arXiv:2610.18286` SM Sec. VII), and single-point artificial monolayer graphene benchmarks (`arXiv:2605.21700` Sec. III), we calibrate $\mu^*(\omega_c)$ directly from linearized Matsubara Eliashberg solutions using the actual dynamical RPA interaction $W^C(\mathbf{q}, i\Omega_m)$ of RTG, BBG, and ABCA-4G.
2. **Rigorous determination of when a static $\mu^*$ reduction succeeds with controlled error vs. fails:** Through exact Schur-complement downfolding, closed-form Cauchy secular inversion, and five independent non-circular error diagnostics (operator rank-1 defect $\varepsilon_{\mathrm{op}}$, non-fitted Schur eigenvalue error $\varepsilon_\lambda$, low-energy eigenvector distortion $\varepsilon_\phi$, $T$-slope / phonon-spectrum transferability, and cutoff $\omega_c$ RG-flow consistency), we establish quantitatively how both $\mu^*$ and the reduction error vary with band filling (3-pocket, VHS, annular FS, single-pocket, $g_f=4$ vs $g_f=2$), layer number ($N=2,3,4$), pairing symmetry ($A_1$ vs $E$), and dual-gate screening environment $(\epsilon_r, d)$.
3. **Identification of the exact physical regimes where frequency dependence must be retained:** We pinpoint the Landau-damping boundary of the 2D dual-gate acoustic plasmon and the dimensionless thresholds $\delta_W(\omega_c)$, $Z^C(0)$, and $Z^C(0)/\mu_0$ separating controlled static reduction (Regime I, high-$\kappa$ close-gate) from moderate dynamical renormalization (Regime II) and complete static-$\mu^*$ breakdown (Regime III, standard hBN encapsulation, VHS, and half-metal phases), while simultaneously quantifying the large methodological gap between full `s-GW+$Z^C$` and vertex-mitigated `s-qpGW` in Regime III.

---

## Derivation

### 1. Microscopic Hamiltonians, Dynamical RPA Screening, and Phonon Kernels

We use the published continuum $2N \times 2N$ SWMcC $\mathbf{k}\cdot\mathbf{p}$ Hamiltonians around valley $K$ (with $K'$ related by time reversal $\mathbf{k} \to -\mathbf{k}$) from `arXiv:2109.00011`, `arXiv:2204.09811` (Appendix A), and `arXiv:2610.18286` (SM Sec. I):

- **RTG ($N=3$) and ABCA-4G ($N=4$):** Lattice constant $a = 0.246\,\mathrm{nm}$, hoppings $(\gamma_0, \gamma_1, \gamma_2, \gamma_3, \gamma_4) = (3.1, 0.38, -0.015, -0.29, -0.141)\,\mathrm{eV}$, $v_i = (\sqrt{3}/2)a\gamma_i$, dimer/sublattice offsets $\delta = -0.0105\,\mathrm{eV}$, $\Delta_2 = -0.0023\,\mathrm{eV}$ (Ghazaryan/Chou parameterization, with the alternative Sourounis–Oppeneer `arXiv:2610.18286` parameterization $\delta = +0.0105\,\mathrm{eV}, \Delta_2 = 0$ explicitly cross-checked), and interlayer displacement potential $\pm D$ on outer layers (interpolated linearly across interior layers for $N=4$).
- **BBG ($N=2$):** Published parameters from `arXiv:2204.09811` Eq. (A1) (citing Jung & MacDonald 2014): $(v_0, v_3, v_4)/a = (2.261, 0.245, 0.120)\,\mathrm{eV}$, $t_1 = 0.361\,\mathrm{eV}$, $\Delta' = 0.015\,\mathrm{eV}$.

The dual-gate bare Coulomb potential in dielectric constant $\epsilon_r$ with symmetric top/bottom metallic gates at distance $d$ is
$$V_0(q) = \frac{2\pi e^2}{\epsilon_r q}\tanh(qd), \qquad \lim_{q\to 0} V_0(q) = \frac{2\pi e^2 d}{\epsilon_r}.$$
The dynamical irreducible RPA polarization on the imaginary bosonic Matsubara axis $i\Omega_m$ (symmetrized over time-reversed valleys $K, K'$ with flavor degeneracy $g_f \in \{4, 2\}$) is
$$\Pi(\mathbf{q}, i\Omega_m) = g_f \sum_{\alpha,\beta} \int \frac{d^2 k}{(2\pi)^2}\, |\langle u_{\mathbf{k}\alpha} | u_{\mathbf{k}+\mathbf{q},\beta}\rangle|^2\, \frac{[f(\varepsilon_{\mathbf{k}\alpha}) - f(\varepsilon_{\mathbf{k}+\mathbf{q},\beta})]\,(\varepsilon_{\mathbf{k}+\mathbf{q},\beta} - \varepsilon_{\mathbf{k}\alpha})}{(\varepsilon_{\mathbf{k}+\mathbf{q},\beta} - \varepsilon_{\mathbf{k}\alpha})^2 + \Omega_m^2},$$
evaluated microscopically including both intraband ($v\to v$, on a dense momentum mesh) and interband ($v\leftrightarrow c$ across the $2D$ gap) transitions, giving the dynamical screened interaction
$$W^C(\mathbf{q}, i\Omega_m) = \frac{V_0(q)}{1 + V_0(q)\,\Pi(\mathbf{q}, i\Omega_m)}.$$
On the real frequency axis ($\omega + i\eta$, $\eta = 0.5\,\mathrm{meV}$), replacing $\Omega_m^2 \to -(\omega + i\eta)^2$ yields the retarded dielectric function $\epsilon^R(\mathbf{q}, \omega) = 1 + V_0(q)\Pi^R(\mathbf{q}, \omega)$ and energy-loss function $L(\mathbf{q}, \omega) = -\Im[\epsilon^R(\mathbf{q}, \omega)^{-1}]$.

For intervalley pairing in the conventional $A_1$ channel ($s$-wave spin-singlet or valley-antisymmetric $f$-wave spin-triplet, degenerate for intravalley interactions), the longitudinal acoustic (LA) phonon interaction follows `arXiv:2106.13231` and `arXiv:2204.09811`:
$$W^{\mathrm{ph}}_{\mathbf{k}\mathbf{k}'}(i\Omega_m) = -g_{\mathrm{ph}}\, F^{\mathrm{ph}}_{\mathbf{k}\mathbf{k}'}\,\frac{\omega_{\mathrm{ac}}^2(\mathbf{q})}{\omega_{\mathrm{ac}}^2(\mathbf{q}) + \Omega_m^2}, \qquad \omega_{\mathrm{ac}}(\mathbf{q}) = \hbar v_s |\mathbf{k}-\mathbf{k}'|,$$
with published graphene constants $\hbar v_s = 13.1642\,\mathrm{meV}\cdot\mathrm{nm}$ ($v_s = 2\times 10^6\,\mathrm{cm/s}$), $g_0 = D_{\mathrm{ac}}^2/(\rho_m v_s^2) = 474\,\mathrm{meV}\cdot\mathrm{nm}^2$, and layer-sublattice form factor $F^{\mathrm{ph}}_{\mathbf{k}\mathbf{k}'} = \sum_{\ell\sigma} |u_{\mathbf{k},\ell\sigma}|^2 |u_{\mathbf{k}',\ell\sigma}|^2$, whereas the Coulomb vertex carries the Bloch overlap $|\Lambda_{\mathbf{k}\mathbf{k}'}|^2 = |\langle u_{\mathbf{k}}|u_{\mathbf{k}'}\rangle|^2$. We set baseline $g_{\mathrm{ph}} = 1.4 g_0$ at $T = 0.10\,\mathrm{K}$ (and $2.2 g_0$ for finite-$T_c$ sweeps where all three schemes have well-resolved $T_c \in [60, 1900]\,\mathrm{mK}$), and test phonon-spectrum universality across $g_{\mathrm{ph}}/g_0 \in \{1.0, 1.4, 2.0\}$ and with a $50\%$ high-frequency optical branch ($\omega_{\mathrm{opt}} = 175\,\mathrm{meV}$, modeling the LO/TO modes of `arXiv:2610.18286`).

### 2. Full-Bandwidth Nonlocal Matsubara Eliashberg Equations and Four Coulomb Schemes

Following `arXiv:2605.21700` Eqs. (11)–(18), the linearized Matsubara Eliashberg equations near $T_c$ for the normal mass renormalization $Z(\mathbf{k}, i\omega_n)$ and anomalous self-energy $\phi(\mathbf{k}, i\omega_n)$ (even in $\omega_n = (2n+1)\pi T > 0$) read
$$Z(\mathbf{k}, i\omega_n) = 1 - \frac{2T}{\omega_n} \sum_{\mathbf{k}', m \ge 0} \frac{\omega_m Z(\mathbf{k}', i\omega_m)}{\omega_m^2 Z^2(\mathbf{k}', i\omega_m) + \xi_{\mathbf{k}'}^2}\, K^-_{\mathbf{k}\mathbf{k}'}(i\omega_n, i\omega_m),$$
$$\lambda\,\phi(\mathbf{k}, i\omega_n) = -2T \sum_{\mathbf{k}', m \ge 0} \frac{\phi(\mathbf{k}', i\omega_m)}{\omega_m^2 Z^2(\mathbf{k}', i\omega_m) + \xi_{\mathbf{k}'}^2}\, K^+_{\mathbf{k}\mathbf{k}'}(i\omega_n, i\omega_m),$$
where $K^\pm(i\omega_n, i\omega_m) = \frac{1}{2}[W(i\omega_n - i\omega_m) \pm W(i\omega_n + i\omega_m)]$ and $W = W^{\mathrm{ph}} + W^C$.

To retain the exact finite-bandwidth valence-band dispersion (crucial since $E_F^* = 0.4\text{–}4.1\,\mathrm{meV} \ll \omega_c$) AND the nonlocal momentum decay $W^C(\mathbf{k}-\mathbf{k}', i\Omega)$ without artificial constant-DOS approximations, we partition the entire valence band (up to $k = 2.5\,\mathrm{nm}^{-1}$) into $N_\xi$ energy shells $a$ (logarithmically refined around $\xi = 0$ and extending to the valence edge $+E_F^*$ and deep band bottom $\sim -2\,\mathrm{eV}$), integrating the exact radial propagator $I_a(E) = \int_{\mathbf{k}\in a} \frac{d^2k}{(2\pi)^2} (E^2 + \xi_{\mathbf{k}}^2)^{-1}$ inside each shell.

**Critical continuum self-patch treatment:** On any discrete $k$-mesh, the self-scattering diagonal pair $\mathbf{k}_i = \mathbf{k}_j$ sits at $q = 0$. By charge conservation, $\Pi(q=0, i\Omega > 0) = 0$, causing $W^C(0, i\Omega>0)$ to jump discontinuously from $W^C(0,0)$ to the huge unscreened dual-gate limit $V_0(0) = 2\pi e^2 d/\epsilon_r$ ($45.2\,\mathrm{eV\cdot nm}^2$ at hBN), which introduces a spurious $\mathcal{O}(1/n_{\mathrm{rep}})$ discretization error in dynamical $W^C$ and $Z^C$. We eliminate this completely by tabulating $\Pi(q, \theta, i\Omega)$ on a log-spaced grid down to $q = 10^{-4}\,\mathrm{nm}^{-1}$ and integrating every self-patch $(i=j)$ using 14-point Gauss–Legendre quadrature with quadratic clustering $q = q_{\mathrm{self}} t^2$ (resolving the narrow dual-gate plasmon Lorentzian at $q_*(\Omega) = \Omega/v_{\mathrm{pl}}$) alongside exact analytic 1D/2D self-patch integrals for acoustic phonons. Using composite Matsubara frequency blocks (exact lowest $n_{\mathrm{ex}}$ integers plus log-spaced high-frequency blocks with Gauss–Legendre kernel averaging up to $\omega_{\mathrm{UV}} = 1.0\,\mathrm{eV}$), the resulting discretized propagator weights $P_{a,n}$ turn the symmetric linearized Eliashberg problem into the Hermitian eigenproblem
$$M\,\mathbf{v} = \lambda\,\mathbf{v}, \qquad M_{an,bm} = -\sqrt{P_{an}}\, K^+_{an,bm}\,\sqrt{P_{bm}}, \qquad v_{an} = \sqrt{P_{an}}\,\phi_{an}.$$

We compare four microscopic Coulomb treatments on identical band and phonon inputs:
1. **`s-GW`$\!_{\mathrm{static}}$ (`statRPA`):** $W^C(i\Omega) \to W^C(0)$, $Z^C = 0$ (retaining full nonlocal $\mathbf{q}$-dependence and finite bandwidth).
2. **`s-qpGW` (flavor i, `arXiv:2605.21700` Eq. 18):** $\tilde{\phi}^C_{n\mathbf{k}} \approx \Re \phi^C_{n\mathbf{k}}(E^{\mathrm{QP}}_{n\mathbf{k}})$ with $Z^C = 0$. For Fermi-surface states in the linearized $T\to T_c$ limit ($E^{\mathrm{QP}} \to 0$), analytic continuation is exact without Padé approximation because $\phi^C(0) = \phi^C(i\omega = 0)$ and $W^C(-i\omega_m) = W^C(i\omega_m)$ is real and even:
   $$K^{C,\mathrm{qpGW}}_{an,bm} = W^C_{ab}(i\omega_m) \quad (\text{independent of external } \omega_n).$$
   We independently verified via a 10-pole analytic continuation to $z = |\xi_a| - i\omega_m$ that retaining finite $|\xi_a|$ on off-FS shells shifts $\lambda_{\mathrm{qpGW}}$ by only $0.07\%$ at $(16,20\,\mathrm{nm})$ and $3.5\%$ at $(4,20\,\mathrm{nm})$.
3. **`s-qpGW+$Z^C$`:** Retains the `s-qpGW` anomalous kernel $W^C_{ab}(i\omega_m)$ while restoring the full normal-state Coulomb renormalization $Z^C(i\omega_n)$ in $P_{a,n}$ (closely analogous to `arXiv:2605.21700` Appendix B flavor ii).
4. **Full `s-GW+$Z^C$`:** Keeps both the full frequency-dependent anomalous kernel $K^{C,+}(i\omega_n, i\omega_m)$ and full normal-state $Z^C(i\omega_n)$ from $K^{C,-}(i\omega_n, i\omega_m)$.

**Pure-electronic `s-qpGW` rank theorem:** Setting $W^{\mathrm{ph}} = 0$ gives $(A_{\mathrm{qp}}\phi)_{an} = -\sum_{b,m} W^C_{ab}(i\omega_m) P_{bm}\phi_{bm}$, whose right-hand side is independent of $n$. Any eigenvector with $\lambda \ne 0$ must therefore be frequency-independent, $\phi_{an} = \bar{\phi}_a$, obeying the $N_\xi \times N_\xi$ static eigenproblem $\lambda\bar{\phi}_a = -\sum_b [\sum_m W^C_{ab}(i\omega_m) P_{bm}]\bar{\phi}_b$. Since $W^C_{ab}(i\omega_m) > 0$ is repulsive across all shells in the $A_1$ channel, all $N_\xi$ nonzero eigenvalues are strictly negative (verified directly in `verify.py`: $\max\lambda_{\mathrm{nz}} = -0.00925 < 0$ at SC1 hBN), whereas full `s-GW+$Z^C$` allows frequency-sign-changing plasmonic pairing with $\lambda_{\mathrm{el}} = +1.076 > 1$.

### 3. Exact Schur-Complement Downfolding and Closed-Form Cauchy Secular Inversion

Partition the full basis into the low-energy sector $L = \{(a, n): \omega_n \le \omega_c\}$ and high-energy sector $H = \{(a, n): \omega_n > \omega_c\}$. Writing $M = M_{\mathrm{ph}} + M_C$ in $2\times 2$ block form and eliminating $\mathbf{v}_H = (\lambda I_H - M_{HH})^{-1} M_{HL} \mathbf{v}_L$ yields the **exact** low-energy nonlinear eigenvalue identity
$$\Big[M_{LL} + M_{LH}(\lambda I_H - M_{HH})^{-1} M_{HL}\Big]\mathbf{v}_L = \lambda\,\mathbf{v}_L.$$
In the standard regime where phonon exchange is negligible in $H$ (or isolating the Coulomb sector alone at $T\to T_c$, $\lambda = 1$), the exact downfolded low-energy effective Coulomb operator is the Schur complement
$$K^{C,\mathrm{eff}}_{LL}(\omega_c) = -\Big[M_{C,LL} + M_{C,LH}(I_H - M_{C,HH})^{-1} M_{C,HL}\Big].$$
In the constant-DOS, frequency-independent rank-1 static limit $M_C = -\mu_0 \mathbf{u}\mathbf{u}^T$ with $u_{an} = \sqrt{P_{an}/N_1(E_F)}$, Sherman–Morrison inversion yields
$$K^{C,\mathrm{eff}}_{LL}(\omega_c) = \frac{\mu_0}{1 + \mu_0\,\mathbf{u}_H^T\mathbf{u}_H}\,\mathbf{u}_L\mathbf{u}_L^T \equiv \mu^*_{\mathrm{TMA}}(\omega_c)\,\mathbf{u}_L\mathbf{u}_L^T,$$
which recovers the exact Tolmachev–Morel–Anderson pseudopotential since $\mathbf{u}_H^T\mathbf{u}_H \to \ln(E_{\mathrm{cut}}/\omega_c)$ for a flat infinite band (and reduces to Simonato's nonlocal static formula `arXiv:2209.00600` when $z_b = W^C_{\mathrm{FS},b}(0)/W^C_{\mathrm{FS},\mathrm{FS}}(0)$ weights $\mathbf{u}_H^T\mathbf{u}_H$).

For a **general dynamical** $W^C(\mathbf{q}, i\Omega_m)$, $K^{C,\mathrm{eff}}_{LL}(\omega_c)$ is no longer rank-1. Projecting onto the static-$\mu^*$ rank-1 subspace $\mathbf{u}_L\mathbf{u}_L^T$ gives the non-fitted Schur estimate
$$\mu^*_{\mathrm{Schur}}(\omega_c) = \frac{\mathbf{u}_L^T K^{C,\mathrm{eff}}_{LL}(\omega_c)\,\mathbf{u}_L}{(\mathbf{u}_L^T \mathbf{u}_L)^2}$$
and the exact operator rank-1 defect
$$\varepsilon_{\mathrm{op}} = \frac{\|K^{C,\mathrm{eff}}_{LL}(\omega_c) - \mu^*_{\mathrm{Schur}}\mathbf{u}_L\mathbf{u}_L^T\|_F}{\|K^{C,\mathrm{eff}}_{LL}(\omega_c)\|_F}.$$

Conversely, the **calibrated** static pseudopotential $\mu^*_{\mathrm{eff}}(\omega_c)$ is defined by matching the leading eigenvalue of the static reduced low-energy Eliashberg operator to $\lambda_{\mathrm{dyn}}$:
$$\lambda_{\max}\!\big(M_{\mathrm{ph},LL} - \mu^*_{\mathrm{eff}}\,\mathbf{u}_L\mathbf{u}_L^T\big) = \lambda_{\mathrm{dyn}}.$$
Diagonalizing the Hermitian phonon-only matrix $M_{\mathrm{ph},LL} = Q\operatorname{diag}(d_1 \ge d_2 \ge \dots) Q^T$ and letting $c_k = (Q^T\mathbf{u}_L)_k^2 \ge 0$, the matrix determinant lemma gives the **closed-form Cauchy secular inversion**
$$1 + \mu^*_{\mathrm{eff}} \sum_{k} \frac{c_k}{d_k - \lambda_{\mathrm{dyn}}} = 0 \quad \Longrightarrow \quad \mu^*_{\mathrm{eff}}(\omega_c) = \left[\sum_{k} \frac{c_k}{d_k - \lambda_{\mathrm{dyn}}}\right]^{-1}.$$
Because $f(\lambda) = \sum_k c_k/(d_k - \lambda)$ is strictly increasing on $(d_2, d_1)$ from $-\infty$ to $+\infty$ and strictly negative on $(d_1, \infty)$, **Cauchy interlacing** establishes an exact representability theorem:
- A positive repulsive $\mu^*_{\mathrm{eff}} \in (0, \infty)$ exists if and only if $\lambda_{\mathrm{dyn}} \in (d_2^\perp, d_1)$, where $d_2^\perp$ is the top eigenvalue orthogonal to $\mathbf{u}_L$.
- Whenever dynamical screening pushes $\lambda_{\mathrm{dyn}} > d_1$ (net plasmonic enhancement above the phonon-only eigenvalue), $\mu^*_{\mathrm{eff}} < 0$ is uniquely forced negative.

To avoid the circularity of fitting a single scalar $\mu^*$ to a single eigenvalue $\lambda_{\mathrm{dyn}}$, we test five independent reduction-error criteria:
1. **Schur operator defect $\varepsilon_{\mathrm{op}}$** and **non-fitted eigenvalue error** $\varepsilon_\lambda = |\lambda_{\mathrm{red}}(\mu^*_{\mathrm{Schur}}) - \lambda_{\mathrm{dyn}}|/|\lambda_{\mathrm{dyn}}|$.
2. **Low-energy gap eigenvector distortion** $\varepsilon_\phi = \|\hat{\phi}_{\mathrm{FS},L}^{\mathrm{red}}(\mu^*_{\mathrm{anom}}) - \hat{\phi}_{\mathrm{FS},L}^{\mathrm{dyn}}\|_2$ (measuring frequency-structure mismatch even after exact eigenvalue fitting).
3. **Temperature-slope transferability** at $T_c$: $\varepsilon_{\mathrm{slope}} = |(d\lambda_{\mathrm{red}}(\mu^*_{\mathrm{fixed}})/d\ln T - d\lambda_{\mathrm{dyn}}/d\ln T)/(d\lambda_{\mathrm{dyn}}/d\ln T)|$, plus frozen-$\mu^*$ $T_c$ extrapolation error.
4. **Phonon-spectrum universality:** variation of $\mu^*_{\mathrm{eff}}(\omega_c)$ across $g_{\mathrm{ph}}/g_0 \in \{1.0, 1.4, 2.0\}$ and a $50\%$ optical phonon branch ($\omega_{\mathrm{opt}} = 175\,\mathrm{meV}$).
5. **Cutoff RG-flow consistency:** comparing $\Delta(1/\mu^*) = 1/\mu^*(5\,\mathrm{meV}) - 1/\mu^*(40\,\mathrm{meV})$ against static finite-band flow and naive $\ln(40/5) = 2.079$.

### 4. Quantitative Results Across Screening, Filling, Layers, Temperature, and Pairing Channels

#### A. Screening Environment Phase Diagram & Plasmon Landau-Damping Transition (RTG SC1)

At experimental RTG SC1 ($D = 30\,\mathrm{meV}$, $n_e = -1.80\times 10^{12}\,\mathrm{cm}^{-2}$, $g_f = 4$), the valence band edge lies only $E_F^* = 4.089\,\mathrm{meV}$ above $\mu$, the $v\leftrightarrow c$ gap is $53.93\,\mathrm{meV}$, and the single-flavor Fermi-level DOS is $N_1(E_F) = 0.6467\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$. Real-axis RPA loss peaks $-\Im\epsilon^{-1}(q, \omega+i\eta)$ show sharp undamped acoustic plasmons ($\mathrm{PL}$, with $\Re\epsilon = 0$ crossing) at hBN $(4,20\,\mathrm{nm})$ ($\omega_{\mathrm{pl}} = 15.0\text{–}46.5\,\mathrm{meV}$, $L = 9.6\text{–}16.6$ across $q = 0.02\text{–}0.15\,\mathrm{nm}^{-1}$), High-$\kappa$ $(16,20\,\mathrm{nm})$ ($8.0\text{–}28.0\,\mathrm{meV}$, $L = 7.0\text{–}12.4$), and hBN close gate $(4,2\,\mathrm{nm})$ ($5.5\text{–}27.0\,\mathrm{meV}$, $L = 4.4\text{–}9.3$), whereas at High-$\kappa$ close gate $(16,2\,\mathrm{nm})$ the plasmon velocity drops below the intraband particle-hole continuum and dissolves completely into Landau damping ($\mathrm{LD}$, $L \le 1.4$ at all $q$).

Table 1 summarizes the calibrated $\mu^*(\omega_c = 15\,\mathrm{meV})$ and reduction errors across $(\epsilon_r, d)$ at $T = 0.10\,\mathrm{K}$, $g_{\mathrm{ph}} = 1.4 g_0$ (all numbers reproduced by `verify.py` Test 3):

| $\epsilon_r$ | $d$ (nm) | $\mu_0$ | $\delta_W(15)$ | $Z^C(0)$ | $Z^C/\mu_0$ | $\mu^*_{\mathrm{MA}}$ | $\mu^*_{\mathrm{Sim}}$ | $\mu^*_{\mathrm{stat}}$ | $\mu^*_{\mathrm{qpGW}}$ | $\mu^*_{\mathrm{qpGW}+Z_C}$ | $\mu^*_{\mathrm{sGW}+Z_C}$ | $\mu^*_{\mathrm{anom}}$ | $\varepsilon_{\mathrm{op}}^{\mathrm{qp}}$ | $\varepsilon_\lambda^{\mathrm{qp}}$ | $\varepsilon_{\mathrm{op}}^{\mathrm{GW}}$ | $\varepsilon_\phi^{\mathrm{GW}}$ | Regime |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 2.0 | 40 | 0.239 | 7.82 | 0.710 | 2.97 | 0.094 | 0.201 | 0.175 | 0.110 | 0.184 | **$-0.145$** | $-0.382$ | 0.560 | 0.299 | 0.319 | 0.672 | III |
| 4.0 | 100 | 0.228 | 8.53 | 0.608 | 2.67 | 0.092 | 0.201 | 0.180 | 0.118 | 0.182 | **$-0.077$** | $-0.241$ | 0.559 | 0.315 | 0.475 | 0.872 | III |
| 4.0 | 40 | 0.228 | 5.90 | 0.559 | 2.45 | 0.092 | 0.201 | 0.180 | 0.119 | 0.178 | **$-0.058$** | $-0.200$ | 0.472 | 0.312 | 0.493 | 0.735 | III |
| 4.0 | 20 | 0.228 | 4.54 | 0.515 | 2.26 | 0.092 | 0.201 | 0.180 | 0.120 | 0.176 | **$-0.037$** | $-0.159$ | 0.421 | 0.312 | 0.559 | 0.665 | III |
| 4.0 | 10 | 0.227 | 3.55 | 0.461 | 2.03 | 0.092 | 0.200 | 0.180 | 0.123 | 0.174 | **$-0.009$** | $-0.107$ | 0.380 | 0.314 | 0.733 | 0.630 | III |
| 6.0 | 20 | 0.218 | 3.92 | 0.436 | 2.00 | 0.091 | 0.196 | 0.180 | 0.125 | 0.173 | $+0.001$ | $-0.088$ | 0.388 | 0.306 | 0.844 | 0.689 | III |
| 8.0 | 20 | 0.209 | 3.53 | 0.383 | 1.83 | 0.089 | 0.191 | 0.177 | 0.128 | 0.170 | $+0.025$ | $-0.046$ | 0.367 | 0.294 | 0.999 | 0.695 | III |
| 16.0 | 20 | 0.183 | 2.71 | 0.264 | 1.45 | 0.084 | 0.171 | 0.164 | 0.131 | 0.160 | $+0.070$ | $+0.029$ | 0.322 | 0.240 | 0.634 | 0.653 | II |
| 4.0 | 2 | 0.213 | 1.99 | 0.278 | 1.31 | 0.090 | 0.189 | 0.172 | 0.134 | 0.165 | $+0.072$ | $+0.030$ | 0.288 | 0.288 | 0.606 | 0.588 | II |
| 16.0 | 5 | 0.176 | 1.61 | 0.177 | 1.01 | 0.083 | 0.165 | 0.159 | 0.135 | 0.156 | $+0.101$ | $+0.076$ | 0.251 | 0.202 | 0.376 | 0.504 | II |
| 40.0 | 20 | 0.139 | 1.79 | 0.140 | 1.00 | 0.073 | 0.133 | 0.132 | 0.120 | 0.137 | $+0.102$ | $+0.082$ | 0.265 | 0.125 | 0.353 | 0.470 | II |
| 16.0 | 2 | 0.149 | 1.00 | 0.098 | 0.65 | 0.076 | 0.141 | 0.138 | 0.128 | 0.140 | $+0.117$ | $+0.104$ | 0.190 | 0.118 | 0.239 | 0.332 | **I** |
| 16.0 | 1 | 0.114 | 0.63 | 0.048 | 0.42 | 0.066 | 0.109 | 0.109 | 0.107 | 0.113 | $+0.107$ | $+0.101$ | 0.146 | 0.042 | 0.168 | 0.173 | **I** |

Two physical features stand out sharply:
- **Near-cancellation in `s-qpGW+$Z^C$`:** Retaining $Z^C$ alongside the `s-qpGW` anomalous kernel causes normal-state mass-enhancement suppression ($1/(1+Z^C)$) to nearly cancel high-$\omega$ dynamical unscreening, keeping $\mu^*_{\mathrm{qpGW}+Z_C} \approx \mu^*_{\mathrm{stat}}$ within $\le 5\%$ across the entire table, whereas `s-qpGW` (flavor i, $Z^C=0$) lowers $\mu^*$ by $\sim 33\%$ at hBN and full `s-GW+$Z^C$` reverses its sign altogether.
- **Role of $v\leftrightarrow c$ interband screening:** Turning off $v\leftrightarrow c$ polarization at SC1 hBN increases $\mu_0$ from $0.228$ to $0.295$, inflates $Z^C(0)$ from $0.515$ to $0.718$, and drives $\mu^*_{\mathrm{sGW}+Z_C}$ from $-0.037$ to $-0.136$, demonstrating that single-band intraband-only RPA severely overestimates plasmonic attraction in gapped few-layer graphene.

#### B. Filling, van Hove Singularity, Half-Metal ($g_f=2$), and Layer-Number Dependence

Table 2 reports the evolution across RTG band filling (from 3-pocket $n_e=-0.25$ through the VHS $n_e=-0.45$, annular SC1 $n_e=-1.80$, to single-pocket $n_e=-3.50$), half-metal SC2 ($D=20\,\mathrm{meV}, g_f=2$), Sourounis–Oppeneer Hamiltonian check, and layer number $N=2,3,4$ (`verify.py` Tests 4 & 5):

| System / Phase | $n_e$ ($10^{12}\,\mathrm{cm}^{-2}$) | $E_F^*$ (meV) | $N_1$ ($\mathrm{eV}^{-1}\mathrm{nm}^{-2}$) | $(\epsilon_r, d)$ | $\delta_W(15)$ | $Z^C(0)$ | $\mu^*_{\mathrm{MA}}$ | $\mu^*_{\mathrm{stat}}$ | $\mu^*_{\mathrm{qpGW}}$ | $\mu^*_{\mathrm{sGW}+Z_C}$ | $\varepsilon_{\mathrm{op}}^{\mathrm{qp}}$ |
|:---|---:|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|
| RTG $g_f=4$ (3-pkt) | $-0.25$ | 0.41 | 2.37 | (4, 20) | 9.78 | 1.094 | 0.131 | 0.730 | 0.613 | $+0.271$ | 0.589 |
| RTG $g_f=4$ (VHS) | $-0.45$ | 0.60 | 2.43 | (4, 20) | 11.53 | 0.980 | 0.125 | 0.590 | 0.539 | $+0.258$ | 0.620 |
| RTG $g_f=4$ (VHS) | $-0.45$ | 0.60 | 2.43 | (16, 20) | 5.89 | 0.572 | 0.121 | 0.522 | **0.537** | $+0.478$ | 0.467 |
| RTG $g_f=4$ (ann.) | $-0.80$ | 1.11 | 1.30 | (4, 20) | 7.06 | 0.692 | 0.111 | 0.339 | 0.263 | $+0.040$ | 0.544 |
| RTG $g_f=4$ (SC1) | $-1.80$ | 4.09 | 0.65 | (4, 20) | 4.54 | 0.515 | 0.092 | 0.180 | 0.120 | $-0.037$ | 0.421 |
| RTG $g_f=4$ (1-pkt) | $-2.80$ | 9.52 | 0.24 | (4, 20) | 2.53 | 0.326 | 0.062 | 0.047 | 0.031 | $-0.031$ | 0.330 |
| RTG $g_f=4$ (1-pkt) | $-3.50$ | 17.67 | 0.20 | (16, 20) | 1.11 | 0.096 | 0.043 | 0.028 | 0.022 | $+0.004$ | 0.214 |
| RTG $g_f=2$ (SC2) | $-0.25$ | 1.27 | 2.06 | (4, 20) | 7.99 | 1.280 | 0.136 | 0.825 | 0.613 | $+0.197$ | 0.550 |
| RTG $g_f=2$ (SC2) | $-0.50$ | 2.29 | 0.89 | (4, 20) | 4.86 | 0.836 | 0.120 | 0.382 | 0.227 | $-0.044$ | 0.482 |
| RTG SC1 (Sourounis $H$) | $-1.80$ | 3.99 | — | (4, 20) | — | — | — | 0.186 | 0.124 | $-0.049$ | — |
| BBG $N=2$ (VHS) | $-0.55$ | 3.56 | 0.84 | (4, 20) | 14.50 | 0.783 | — | 0.247 | 0.170 | $-0.132$ | 0.674 |
| BBG $N=2$ (VHS) | $-0.55$ | 3.56 | 0.84 | (16, 2) | 1.91 | 0.148 | — | 0.223 | 0.218 | $+0.208$ | 0.257 |
| ABCA-4G $N=4$ (SC1) | $-2.20$ | 4.46 | 0.91 | (4, 20) | 3.74 | 0.466 | — | 0.202 | 0.146 | $+0.001$ | 0.349 |
| ABCA-4G $N=4$ (SC1) | $-2.20$ | 4.46 | 0.91 | (16, 2) | 0.93 | 0.098 | — | 0.148 | 0.140 | $+0.132$ | 0.169 |

The Sourounis–Oppeneer (`arXiv:2610.18286`) $6\times 6$ Hamiltonian reproduces our Ghazaryan/Chou SC1 hBN values to within $0.006$ on $\mu^*_{\mathrm{stat}}$ and $0.004$ on $\mu^*_{\mathrm{qpGW}}$. Across all 44 parameter points in `verify.py`, $\varepsilon_{\mathrm{op}}^{\mathrm{qp}}$ collapses tightly onto $\ln[1+\delta_W(\omega_c)]$ ($r = 0.9860$), showing that the dynamical unscreening amplitude $\delta_W(\omega_c)$ is the universal microscopic control parameter governing the breakdown of static pseudopotential downfolding across density, flavor symmetry, dielectric environment, and layer count.

#### C. Exact Transition-Temperature ($T_c$) Calibration, $T$-Slope Transferability, Phonon Universality, and RG Flow

Solving $\lambda_{\mathrm{dyn}}(T_c) = 1$ at RTG SC1 ($g_{\mathrm{ph}} = 2.2 g_0$, `verify.py` Test 6) directly tests static-$\mu^*$ transferability near the superconducting transition:
- **hBN $(4, 20\,\mathrm{nm})$ (Regime III):** $T_c^{\mathrm{stat}} = 61.5\,\mathrm{mK}$ ($\mu^* = 0.2039$, $\varepsilon_{\mathrm{slope}} = 8.14\%$), $T_c^{\mathrm{qpGW}} = 162.2\,\mathrm{mK}$ ($\mu^* = 0.1509$, $\varepsilon_{\mathrm{slope}} = 15.33\%$), and $T_c^{\mathrm{sGW}+Z_C} = 1867.1\,\mathrm{mK}$ ($\mu^* = -0.0748$, **$\varepsilon_{\mathrm{slope}} = 47.55\%$**).
- **High-$\kappa$ $(16, 20\,\mathrm{nm})$ (Regime II):** $T_c^{\mathrm{stat}} = 112.9\,\mathrm{mK}$ ($\varepsilon_{\mathrm{slope}} = 3.51\%$), $T_c^{\mathrm{qpGW}} = 155.6\,\mathrm{mK}$ ($\varepsilon_{\mathrm{slope}} = 7.78\%$), $T_c^{\mathrm{sGW}+Z_C} = 295.1\,\mathrm{mK}$ ($\mu^* = +0.1090$, $\varepsilon_{\mathrm{slope}} = 31.21\%$).
- **Close-gate High-$\kappa$ $(16, 2\,\mathrm{nm})$ (Regime I):** $T_c^{\mathrm{stat}} = 183.5\,\mathrm{mK}$ ($\mu^* = 0.1428$, $\varepsilon_{\mathrm{slope}} = 2.45\%$), $T_c^{\mathrm{qpGW}} = 190.2\,\mathrm{mK}$ ($\mu^* = 0.1404$, $\varepsilon_{\mathrm{slope}} = 2.70\%$), $T_c^{\mathrm{sGW}+Z_C} = 178.8\,\mathrm{mK}$ ($\mu^* = 0.1445$, $\varepsilon_{\mathrm{slope}} = 8.13\%$). All three frameworks agree to within $\pm 3\%$ on $T_c$ and $\pm 1.5\%$ on $\mu^*$.

#### D. 2D Multi-Sheet Annular Fermi-Surface Anisotropy and Unconventional Channels ($A_1$ vs $E$)

Solving the exact $C_{3v}$-projected 2D contour Matsubara Eliashberg equations on both rings of the annular RTG Fermi surface (36 inner + 36 outer rays, exact $A_1$ and $E_x$ orbit projectors, `verify.py` Test 7) shows:
- **Static Kohn–Luttinger benchmark (`arXiv:2109.00011`):** At SC1 hBN, $E$ ($p$-wave) leads ($\lambda_{\mathrm{KL}}^{E} = 0.0262 > \lambda_{\mathrm{KL}}^{A_1,\mathrm{ext}\text{-}s} = 0.0141$), switching to $A_1$ extended-$s$ at High-$\kappa$ $(16,20\,\mathrm{nm})$ ($0.0080 > 0.0055$), while half-metal SC2 ($D=20, n_e=-0.50, g_f=2$) strongly favors $E$ ($0.0792 \gg 0.0063$).
- **Conventional $A_1$ channel (+ phonons):** Full 2D FS anisotropy lowers $\mu^*_{\mathrm{stat}}$ modestly from $0.1843$ (isotropic) to $0.1672$ (anisotropic) at SC1 hBN ($-9.3\%$) and from $0.1348$ to $0.1280$ at $(16,2\,\mathrm{nm})$ ($-5.0\%$), while creating a pronounced inner/outer ring gap ratio ($+2.24$ at SC1 hBN, $+2.04$ at SC2 hBN, and $+1.56$ at SC1 close-gate).
- **Unconventional $E$ ($p$-wave) and pure-electronic $A_1$ (ext-$s$) channels:** Any momentum-independent scalar $\mu^*$ projects identically to zero in $E$ ($p$-wave) and misses the inner/outer sign flip in extended-$s$, while dynamical RPA screening drives dramatic enhancement at SC1 hBN ($\lambda_E: 0.189 \to 1.368$; $\lambda_{A_1,\mathrm{ext}\text{-}s}: 0.102 \to 2.166$) and SC2 hBN ($\lambda_E: 0.554 \to 1.902$; $\lambda_{A_1,\mathrm{ext}\text{-}s}: 0.044 \to 2.608$), collapsing in Regime I $(16,2\,\mathrm{nm})$ to $\lambda_E: 0.037 \to 0.092$ and $\lambda_{A_1,\mathrm{ext}\text{-}s}: 0.044 \to 0.208$.

---

## Verification

All algebraic identities, numerical convergence tests, and quantitative tables above are reproduced by the self-contained script `/workspace/submission/PC-006673/verify.py`, which uses **only Python 3 standard library, `numpy`, and `scipy`** (no `numba`, no network access) and exits with code 0 in `144.5 s`. Specifically, `verify.py` enforces automated `assert` checks on:
1. RTG SC1 band structure ($E_F^* = 4.089\,\mathrm{meV}$, $2D$ gap $53.93\,\mathrm{meV}$, $N_1 = 0.6467\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$).
2. Composite blocked Matsubara quadrature accuracy against an exact 1845-frequency integer sum at $T=0.50\,\mathrm{K}$ (relative error $1.99\times 10^{-4}$) and grid refinement `(12,20,2)` vs `(16,28,3)` on $\mu^*_{\mathrm{qpGW}}$ ($0.148\%$). (In addition, continuum shell/mesh convergence over $n_{\mathrm{rep}} \in \{48,72,96\}$, $n_{k,\mathrm{fine}} \in \{201,281\}$, and UV cutoff $\omega_{\mathrm{UV}} \in \{0.5, 1.0, 2.0\}\,\mathrm{eV}$ was verified to $< 0.4\%$ in $k$-space and $0.75\text{–}1.2\%$ in UV.)
3. Exact Löwdin / Schur-complement block-elimination identity (`statRPA`: $5.55\times 10^{-17}$; `s-GW+ZC`: $6.66\times 10^{-16}$) and exact Cauchy secular inversion against direct `eigh` ($7.77\times 10^{-16}$).
4. Pure-electronic ($g_{\mathrm{ph}} = 0$) proof at SC1 hBN (`s-qpGW` max nonzero eigenvalue $-0.00925 < 0$ vs `s-GW+ZC` $\lambda_{\mathrm{el}} = +1.0763 > 1$).
5. Real-axis acoustic plasmon dispersion (`PL` at `(4,20)`, `(16,20)`, `(4,2)` vs complete `LD` Landau damping at `(16,2)`).
6. Screening phase diagram, sign-reversal boundary $Z^C(0)/\mu_0 \approx 2.0$, $v\leftrightarrow c$ interband ablation, VHS static-TF failure ($3.69\times$) and VHS `s-qpGW` reversal, Sourounis Hamiltonian consistency, layer-number comparison ($N=2,3,4$), and universal scaling collapse ($r = 0.9860$ across 44 points).
7. Exact $T_c$ and $T$-slope transferability errors across Regimes I–III, phonon-spectrum universality, cutoff $\omega_c$ RG flow, and 2D $C_{3v}$ multi-sheet annular FS ($A_1$ and $E$ channels).

Compact verbatim stdout excerpt from `python3 /workspace/submission/PC-006673/verify.py`:

```text
[TEST 1] RTG SC1 Bands, Algebraic Identities, Matsubara Quadrature & Pure-El Proof
  SC1 bands: Ef*=4.089 meV, 2D gap=53.93 meV, N1=0.6467 eV^-1 nm^-2
  Matsubara quadrature err (T=0.5K, 1845->32 blocks): 1.99e-04
  Schur identity err: statRPA=5.55e-17, s-GW+ZC=6.66e-16
  Cauchy secular inversion err: 7.77e-16
  Pure-electronic (g_ph=0) at SC1 hBN: s-qpGW max_nz=-0.00925 (<0) vs s-GW+ZC lam_el=+1.0763 (>1)

[TEST 2] Real-Axis Dynamical RPA Plasmon Dispersion & Landau-Damping Boundary (SC1)
  q=0.05: | ( 4,20):28.0meV(PL,L=16.6) | (16,20):17.0meV(PL,L=12.4) | ( 4, 2):13.5meV(PL,L= 9.3) | (16, 2): 9.5meV(LD,L= 1.3)

[TEST 3] Dataset 1: Screening Environment (eps_r, d) Phase Diagram at RTG SC1 (wc=15 meV)
   eps     d |   mu0  dW15   ZC0 ZC/mu |  m*MA m*Sim  m*st  m*qp m*qpZ  m*GWz  anGWz | qp_op qp_el  G_op G_phi
   4.0  20.0 | 0.228  4.54 0.515  2.26 | 0.092 0.201 0.180 0.120 0.176 -0.037 -0.159 | 0.421 0.312 0.559 0.665
  16.0  20.0 | 0.183  2.71 0.264  1.45 | 0.084 0.171 0.164 0.131 0.160 +0.070 +0.029 | 0.322 0.240 0.634 0.653
  16.0   2.0 | 0.149  1.00 0.098  0.65 | 0.076 0.141 0.138 0.128 0.140 +0.117 +0.104 | 0.190 0.118 0.239 0.332
  Interband v<->c ablation (SC1 hBN): ON m*GWz=-0.0373 (ZC=0.515) vs OFF m*GWz=-0.1358 (ZC=0.718)

[TEST 4-5] VHS, Half-Metal, Layers & Universal Scaling
  VHS static-TF vs static-RPA check (n=-0.45, hBN): mu0_TF=0.1718 vs mu0_RPA=0.6340 (ratio=3.69x)
  gf=4 n=-0.45 (Ef*= 0.60,N1=2.43) e=16,d=20 | dW= 5.89 ZC=0.572 | m*MA=0.121 m*st=0.522 m*qp=0.537 m*GWz=+0.478
  gf=2 n=-0.25 (Ef*= 1.27,N1=2.06) e= 4,d=20 | dW= 7.99 ZC=1.280 | m*MA=0.136 m*st=0.825 m*qp=0.613 m*GWz=+0.197
  Universal scaling collapse across 44 points: corr(eps_op_qp, ln(1+delta_W)) = 0.9860

[TEST 6] Dataset 4: Exact T_c & T-Slope Transferability, Phonon Universality & RG Flow
  hBN (4,20)        | statRPA: Tc=  61.5 mK | mu*(Tc)=+0.2039 | eps_slope= 8.14%
  hBN (4,20)        | s-qpGW : Tc= 162.2 mK | mu*(Tc)=+0.1509 | eps_slope=15.33%
  hBN (4,20)        | s-GW+ZC: Tc=1867.1 mK | mu*(Tc)=-0.0748 | eps_slope=47.55%
  Close-gate (16,2) | statRPA: Tc= 183.5 mK | mu*(Tc)=+0.1428 | eps_slope= 2.45%
  Close-gate (16,2) | s-qpGW : Tc= 190.2 mK | mu*(Tc)=+0.1404 | eps_slope= 2.70%
  Close-gate (16,2) | s-GW+ZC: Tc= 178.8 mK | mu*(Tc)=+0.1445 | eps_slope= 8.13%

[TEST 7] Dataset 5: Exact 2D Multi-Sheet Annular FS (C3v A1 & E Channels)
  SC1 hBN (4,20)    : KL(A1=0.0141, Ex=0.0262) | A1 mu*_st aniso=0.1672 vs iso=0.1843 (ring=+2.24) | E(p) el-only st=0.189->dyn=1.368 | A1(ext-s) st=0.102->dyn=2.166
  SC1 Close (16,2)  : KL(A1=0.0061, Ex=0.0051) | A1 mu*_st aniso=0.1280 vs iso=0.1348 (ring=+1.56) | E(p) el-only st=0.037->dyn=0.092 | A1(ext-s) st=0.044->dyn=0.208

ALL ASSERTIONS PASSED in 144.5s!
```

---

## Sources

Only sources directly downloaded and opened during this work are listed below (historical/standard formalism references such as Morel–Anderson 1962, Tolmachev 1962, Jung–MacDonald 2014, Zhou et al. 2021, and Zhang et al. 2025 are cited exclusively via these opened papers):

1. C. D. Spataru, C. Renskers, and E. R. Margine, *Quasiparticle GW for superconductors: Toward a unified treatment of electron-phonon and electron-plasmon couplings*, Phys. Rev. B **114**, 094501 (2026). <https://arxiv.org/abs/2605.21700>
2. K. Sourounis and P. M. Oppeneer, *Phonon-Mediated Superconductivity near Phase Boundaries in Rhombohedral Multilayer Graphene*, arXiv preprint (2026). <https://arxiv.org/abs/2610.18286>
3. J.-M. Lihm, M. Rösner, C. E. Dreyer, M. Stengel, and S. Poncé, *Unifying dynamical electron-electron and electron-phonon interactions from first principles*, arXiv preprint (2026). <https://arxiv.org/abs/2610.41091>
4. A. Ghazaryan, T. Holder, M. Serbyn, and E. Berg, *Unconventional superconductivity in systems with annular Fermi surfaces: Application to rhombohedral trilayer graphene*, Phys. Rev. Lett. **127**, 247001 (2021). <https://arxiv.org/abs/2109.00011>
5. Y.-Z. Chou, F. Wu, J. D. Sau, and S. Das Sarma, *Acoustic-phonon-mediated superconductivity in rhombohedral trilayer graphene*, Phys. Rev. Lett. **127**, 187001 (2021). <https://arxiv.org/abs/2106.13231>
6. Y.-Z. Chou, F. Wu, J. D. Sau, and S. Das Sarma, *Acoustic-phonon-mediated superconductivity in moiréless graphene multilayers*, Phys. Rev. B **106**, 024507 (2022). <https://arxiv.org/abs/2204.09811>
7. M. Simonato, M. I. Katsnelson, and M. Rösner, *Revised Tolmachev-Morel-Anderson pseudopotential for layered conventional superconductors with nonlocal Coulomb interaction*, Phys. Rev. B **108**, 064513 (2023). <https://arxiv.org/abs/2209.00600>
8. Y. in 't Veld, M. I. Katsnelson, A. J. Millis, and M. Rösner, *Screening induced crossover between phonon- and plasmon-mediated pairing in layered superconductors*, 2D Mater. **10**, 045031 (2023). <https://arxiv.org/abs/2303.06220>
9. E. Viñas Boström, A. Fischer, J. B. Profe, J. Zhang, D. M. Kennes, and A. Rubio, *Phonon-mediated unconventional $s$- and $f$-wave pairing superconductivity in rhombohedral stacked multilayer graphene*, npj Comput. Mater. **10**, 163 (2024). <https://arxiv.org/abs/2311.02494>
10. Y. in 't Veld, M. I. Katsnelson, A. J. Millis, and M. Rösner, *Enhancing plasmonic superconductivity in layered materials via dynamical Coulomb engineering*, npj 2D Mater. Appl. **10**, 30 (2026). <https://arxiv.org/abs/2508.06195>
11. S. Das Sarma, J. D. Sau, Y.-T. Tu, and S. Wang, *Conventional and practical metallic superconductivity arising from repulsive Coulomb coupling*, arXiv preprint (2025). <https://arxiv.org/abs/2511.00625>
12. X. Cai, T. Wang, S. Zhang, T. Zhang, A. Millis, and B. V. Svistunov, *Superconductivity in Electron Liquids: Precision Many-Body Treatment of Coulomb Interaction*, arXiv preprint (2025). <https://arxiv.org/abs/2512.19382>
13. OpenRSI Physics Commons GitHub repository, Issue #8273 (closed upheld challenge clarifying `settled[0]` for `arXiv:2610.41091`). <https://github.com/OpenRSI-Foundation/physics-commons/issues/8273>

---

## Comparison with known results

- **Prior Physics Commons submissions check:** A direct GitHub API search of `OpenRSI-Foundation/physics-commons` for both `PC-6673` and `PC-006673` (executed 2026-12-28) confirmed **zero prior solution submissions**; the only matching issue is closed challenge `#8273`, which corrected the `settled[0]` description of `arXiv:2610.41091`.
- **Versus Sourounis & Oppeneer (`arXiv:2610.18286`, *restated as open*):** Their SM Sec. VII computes static RPA $\mu_0$ and plugs it into the constant-DOS Morel–Anderson formula with $E_{\mathrm{cut}} = 3\gamma_0 = 9.3\,\mathrm{eV}$, yielding $\mu^*_{\mathrm{MA}} = 0.092$ at RTG SC1 hBN and $0.125$ at the VHS ($n_e = -0.45\times 10^{12}$). Our full-bandwidth nonlocal Eliashberg calculation shows that this underestimates even the **static** RPA pseudopotential by $2.0\times$ at SC1 ($\mu^*_{\mathrm{stat}} = 0.180$) and $4.7\times$ at the VHS ($0.590$) because it ignores the tiny $0.6\text{–}4.1\,\mathrm{meV}$ valence band edge and nonlocal $1/q$ decay—while missing the opposing dynamical screening suppression that brings `s-qpGW` to $0.120$ and drives full `s-GW+$Z^C$` negative ($-0.037$) in hBN.
- **Versus Spataru, Renskers & Margine (`arXiv:2605.21700`, *posed*):** They introduced `s-qpGW` and calibrated $\mu^* = 0.31$ at a single artificial doped-monolayer-graphene point ($\times 20$ rescaled DOS, $E_F \approx 1\,\mathrm{eV}$). We extend their `s-GW` vs `s-qpGW` vs `s-GW`$\!_{\mathrm{static}}$ comparison to actual superconducting few-layer graphene ($N=2,3,4$) across density, flavor degeneracy, and dual-gate environments, derive the exact Padé-free linearized Fermi-surface `s-qpGW` kernel and pure-electronic non-positivity proof, explore the `s-qpGW+$Z^C$` variant (revealing near-cancellation back to $\mu^*_{\mathrm{stat}}$), and map the exact $(\epsilon_r, d)$ boundary where `s-GW+$Z^C$`, `s-qpGW`, and `s-GW`$\!_{\mathrm{static}}$ diverge (Regime III, hBN) vs converge within $3\%$ (Regime I, high-$\kappa$ close gate).
- **Versus Lihm et al. (`arXiv:2610.41091`, *already settled*):** Their DFPT+A framework computes dynamical interactions for monolayer hBN and TaS$_2$ without solving Eliashberg gap equations or calibrating a 2D $\mu^*$. Our work solves the linearized dynamical Eliashberg problem and Schur downfolding in few-layer graphene; combining DFPT+A dynamical phonon-plasmon vertices with our Schur/Cauchy calibration framework is a natural next step for Regime III.
- **Versus Chou et al. (`arXiv:2106.13231`, `arXiv:2204.09811`), Simonato et al. (`arXiv:2209.00600`), and Viñas Boström et al. (`arXiv:2311.02494`):** We show that static Thomas–Fermi (`arXiv:2204.09811`) underestimates bare static RPA repulsion by $3.69\times$ at the VHS, that Simonato's nonlocal static formula (`arXiv:2209.00600`) tracks static finite-band RPA remarkably well ($\mu^*_{\mathrm{Sim}} = 0.201$ vs $\mu^*_{\mathrm{stat}} = 0.180$ at SC1 hBN; $0.141$ vs $0.138$ at $(16,2\,\mathrm{nm})$) but misses all dynamical plasmon/unscreening physics, and that fixed bulk $\mu^* = 0.2$ (`arXiv:2311.02494`) cannot capture the $>20\times$ variation of $\mu^*$ across filling ($0.028\text{–}0.825$) and screening environment.
- **Versus Ghazaryan et al. (`arXiv:2109.00011`), in 't Veld et al. (`arXiv:2303.06220`, `arXiv:2508.06195`), Das Sarma et al. (`arXiv:2511.00625`), and Cai et al. (`arXiv:2512.19382`):** We generalize the single-band 2D phonon-to-plasmon crossover of `arXiv:2303.06220`/`2508.06195` to realistic multiband few-layer graphene (including $v\leftrightarrow c$ interband screening, Lifshitz/VHS singularities, and dual-gate Landau-damping thresholds), extend Ghazaryan's static Kohn–Luttinger annular-FS $E$ ($p$-wave) and $A_1$ (ext-$s$) analysis to dynamical RPA Matsubara Eliashberg, and corroborate the vertex-correction warnings of `arXiv:2511.00625`/`2512.19382` by demonstrating quantitatively where one-loop `s-GW+$Z^C$` exhibits a pure-electronic plasmonic instability ($\lambda_{\mathrm{el}} = 1.076$) while `s-qpGW` remains strictly repulsive.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-138 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
