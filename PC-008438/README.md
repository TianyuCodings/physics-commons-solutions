# PC-8438: Robustness of edge-state harmonic signatures in two-dimensional insulators

## Result

We establish quantitative visibility criteria, termination-dependent spectral shifts, polarization/spin-current selection rules, and mild-disorder robustness laws for sub-gap edge-state high-harmonic generation (HHG) in an experimentally realized two-dimensional quantum spin Hall (QSH) insulator with independently characterized edge states—monolayer bismuthene on SiC(0001) ($a = 5.35\ \text{\AA}$, bulk gap $E_g^{\rm bulk} = 0.6780\text{ eV}$, valence Rashba splitting $0.3840\text{ eV}$; Reis et al. 2017; Li et al. 2018; Domínguez et al. 2018; Stühler et al. 2022)—benchmarked directly against finite hexagonal Haldane flakes (Jürß & Bauer 2022).

1. **Reversed $2.75\times$ edge-termination velocity anisotropy and orbital origin**: In bismuthene/SiC(0001), breaking the vertical Bi–Bi $\sigma$-bond on a zigzag (ZZ) boundary traps the helical edge state in an edge-normal $p_\perp$ ($p_y$) orbital ($97.8\%$ $p_\perp$, $2.2\%$ $p_\parallel$, lateral depth $\langle y\rangle = 0.53\ \text{\AA}$), slowing the edge velocity to $\hbar v_g^{\rm ZZ} = 1.4687\text{ eV}\cdot\text{\AA}$. On an armchair (AC) boundary, intact vertical Bi–Bi dimers hybridize strongly into edge-parallel $p_\parallel$ orbitals ($39.3\%$ $p_\parallel$, $60.7\%$ $p_\perp$, lateral depth $\langle x\rangle = 4.86\ \text{\AA}$, matching the $4 \pm 1\ \text{\AA}$ STS decay length of Reis et al. 2017), raising the velocity to $\hbar v_g^{\rm AC} = 4.0400\text{ eV}\cdot\text{\AA}$. The ratio $v_g^{\rm AC}/v_g^{\rm ZZ} = 2.751$ is **opposite in sign** to the single-orbital spinless Haldane model ($v_g^{\rm AC}/v_g^{\rm ZZ} = 0.753$).
2. **Visibility above 2D bulk and ordinary boundary states (termination- and field-gated)**: Under mid-infrared driving ($\hbar\omega_0 = 0.10\text{ eV}$, $\lambda = 12.4\ \mu\text{m}$, $E_g^{\rm bulk} = 6.78\,\hbar\omega_0$), an isolated edge emits efficiently once the laser momentum excursion $\Delta k = eE_0/(\hbar\omega_0)$ approaches the edge–bulk merging momentum $k_{\rm merge}^{\rm term} \approx E_g^{\rm bulk}/(2\hbar v_g^{\rm term})$ ($0.084\ \text{\AA}^{-1}$ for AC vs $0.231\ \text{\AA}^{-1}$ for ZZ), governed by the dimensionless traversal parameter $\chi_{\rm term} = 2eE_0 v_g^{\rm term}/(\omega_0 E_g^{\rm bulk})$.
   - **Armchair termination**: At moderate fields ($E_0 = 1.2\text{–}1.8\text{ MV/cm}$), AC edge emission per unit length exceeds ZZ by $72\text{–}201\times$ at the third harmonic (HO3). Because area-normalized edge intensity scales as $W^{-2}$, the equal-signal crossover width $W_c^{\rm AC}(\text{HO3})$ where edge equals 2D bulk converges across $W = 3.21\text{–}6.42\text{ nm}$ (as inter-edge hybridization drops from $\Delta_{\rm hyb} = 93.9\text{ meV}$ to $10.7\text{ meV}$) to $W_c^{\rm AC}(\text{HO3}) \approx 57\text{–}70\text{ nm}$ at $E_0 = 1.2\text{ MV/cm}$ ($47.9\text{ nm}$ at $1.8\text{ MV/cm}$), exceeding the $\sim 25\text{ nm}$ experimental domain size of epitaxial Bi/SiC(0001) (Reis et al. 2017) by more than a factor of two, and remains $W_c^{\rm AC} = 17.3\text{ nm}$ (HO3) and $17.7\text{ nm}$ (HO5) even under strong sub-cycle dephasing ($T_2 = 15\text{ fs} \approx 0.36\,T_{\rm cyc}$). AC topological emission also stands $> 10^3\times$ above clean gap-matched trivial AC ribbons and $377\times$ (HO3) / $17.7\times$ (HO5) above ordinary boundary-potential perturbations ($U_{\rm edge} = 1.40\text{ eV}$).
   - **Zigzag termination and ordinary boundary-state confounder**: On ZZ ribbons, $W_c^{\rm ZZ}(\text{HO3}) = 3.3\text{–}4.4\text{ nm}$ across $E_0 = 1.2\text{–}2.5\text{ MV/cm}$—leaving topological ZZ edge peaks buried more than an order of magnitude below bulk in $25\text{ nm}$ domains. Furthermore, an ordinary in-gap dangling-bond/Tamm boundary band on a gap-matched trivial ZZ ribbon ($M_s = 0.76209\text{ eV}$, $U_{\rm edge} = 1.25\text{ eV}$, direct sub-gap transition $0.30\text{–}0.37\text{ eV}$) **outshines** the linear helical ZZ edge by $3.7\text{–}11\times$ on clean periodic ribbons (`ZZ/TrivMet = 0.09–0.27`) and by $2.6\text{–}5.0\times$ on clean and disordered ZZ supercells (`TI/TrivMet = 0.20` at $W=0$, `0.38` at $W=0.40\text{ eV}$), proving that sub-gap harmonic intensity alone cannot certify topology on ZZ boundaries.
3. **Closed-perimeter peak positions, $C_n$ selection rules, and hidden spin-current helicity**: On $C_n$-symmetric closed flakes of effective perimeter $L_{\rm eff}$, perimeter-quantized edge-current peaks occur at $\omega_m = 2\pi m v_g^{\rm term}/L_{\rm eff}$ with $m \equiv \pm 1 \pmod{n}$ ($m = 1, 5, 7, \dots$ for $C_6$ hexagons, reproducing and generalizing Jürß & Bauer 2022's empirical $m=1, 5$ peaks and $m=1, 2$ triangular ratio). At matched convex-hull perimeter, AC Bi/SiC flakes exhibit a **$3.24\times$ larger** fundamental edge-state quantization spacing than ZZ flakes ($\Delta E_{\rm HL} = 0.3061\text{ eV}$ for AC $m=3$ vs $0.0945\text{ eV}$ for ZZ $N=4$; $0.1909\text{ eV}$ for AC $m=4$ vs $0.0589\text{ eV}$ for ZZ $N=6$), while in Haldane flakes AC shifts $\omega_1$ *downward* ($2.40\omega_0 \to 1.78\omega_0$). Under linear laser polarization on clean Bi/SiC QSH flakes, time-reversal symmetry cancels the counter-propagating chiral spin currents ($S_3/S_0 = \pm 0.9950$ in spin-$\uparrow/\downarrow$ channels on AC $m=3$ even at full Rashba $\lambda_R = 0.032\text{ eV}$) into strictly linearly polarized charge HHG ($I_x/I_y < 10^{-21}$, $S_3/S_0 = 0$) accompanied by a **purely transverse spin-current harmonic** ($I_{x,s}/I_{y,s} > 10^{21}$).
4. **Disorder robustness within the certified topological phase**: Certifying topological stability directly via real-space invariants on disordered tori—Haldane Bott index $B = -1$ through $W \le 0.70\text{ a.u.}$ (transitioning to $B = 0$ by $W = 1.00\text{ a.u.}$) and Bi/SiC spin-Bott index $B_s = +1$ with spin-spectrum gap $\Delta_s > 1.91$ through $W \le 4.0\text{ eV}$ ($5.9\,E_g^{\rm bulk}$)—we find sharply distinct disorder laws:
   - In Haldane $C_6$ flakes ($W \le 0.30\text{ a.u.}$, $B = -1$), the fundamental $m=1$ chiral peak smoothly redshifts ($\omega_1: 2.40 \to 2.00 \pm 0.00\omega_0$) while retaining quantized circular helicity ($\Delta\phi = -0.50\pi$) and $> 10^5\text{–}10^7\times$ ensemble visibility above trivial controls; edge vacancies similarly redshift $\omega_1 \to 2.12\omega_0$ ($\Delta\phi = -0.47\pi$) by lengthening the chiral perimeter path. In contrast, the higher $m=5$ multipole peak ($\omega_2$) relies on $C_6$ symmetry and suffers large disorder jitter ($\pm 0.56\omega_0$) and helicity collapse ($+0.50\pi \to -0.43\pi$).
   - In Bi/SiC $C_6$ flakes under mild non-magnetic Anderson disorder ($W \le 0.50\text{ eV} = 0.74\,E_g^{\rm bulk}$, $B_s = +1$), sub-gap intensity remains $> 3\times 10^4\times$ (AC) and $> 2\times 10^5\times$ (ZZ) above clean trivial flakes, but **AC edges are markedly more disorder-robust than ZZ edges**: AC peak position remains locked within $\pm 0.02\omega_0$ ($3.03 \to 3.00 \pm 0.00\omega_0$) with weak depolarization ($I_x/I_y \le 0.047$), whereas ZZ exhibits $3.1\times$ larger depolarization ($I_x/I_y = 0.147$) and strong peak scatter ($4.14 \pm 1.06\omega_0$) due to its tight outermost-row confinement and $3.24\times$ smaller level spacing. Two edge vacancies strongly depolarize both terminations ($I_x/I_y = 0.43\text{–}0.54$) while keeping sub-gap yield $> 1.3\times 10^5\times$ above clean trivial; TRS-breaking magnetic Zeeman disorder ($W_{\rm mag} = 0.20\text{ eV}$ on ZZ $N=4$) breaks linear charge polarization ($I_x/I_y: 2.7\times 10^{-23} \to 0.032$) and shrinks $\Delta E_{\rm HL}$ ($0.0945 \to 0.0773\text{ eV}$).

## Claim

**partial result** — This contribution provides quantitative, model-validated computational predictions and analytical scaling laws addressing all components of PC-008438 within a single-particle, DFT/ARPES-parameterized eight-band tight-binding TDSE/TDDM framework for monolayer bismuthene/SiC(0001) (plus benchmark comparison to spinless Haldane flakes). It does not include many-body excitonic or Luttinger-liquid edge interactions, macroscopic electromagnetic propagation, substrate nonlinear optical response from SiC, or new experimental measurements; experimental identification in a real Bi/SiC(0001) sample remains an empirical test of these quantitative predictions.

## Which open part

PC-008438 asks whether finite-lattice sub-gap HHG peaks from driven edge currents can be identified above both the bulk and ordinary boundary response in a candidate 2D topological insulator with independently characterized edge states, and how their positions and visibility depend on edge termination and mild topology-preserving disorder. Prior published studies (Jürß & Bauer 2020, 2021, 2022; Lorenzo et al. 2026; reviewed in Riaz et al. 2026) analyzed either clean spinless Haldane zigzag strips/flakes or clean periodic zigzag model strips without (i) a realistic multi-orbital candidate 2D TI material with independently measured edge states, (ii) controlled comparison against gap-matched trivial phases hosting ordinary in-gap boundary states and finite-width crossover scaling $W_c$, (iii) systematic zigzag versus armchair termination comparisons, or (iv) disorder ensembles explicitly paired with real-space topological invariants ($B$, $B_s$). This work directly addresses all four open parts computationally and analytically.

## Derivation

### 1. Real-Space Multi-Orbital Bismuthene/SiC(0001) Model and Controls

Following Li et al. (2018, Table I & App. D) and Domínguez et al. (2018), monolayer bismuthene on SiC(0001) is described on a planar honeycomb lattice ($a = 5.35\ \text{\AA}$, nearest-neighbor bond length $d_{\rm NN} = a/\sqrt{3} = 3.0888\ \text{\AA}$) in the four-orbital-per-site basis $\{p_{x\uparrow}, p_{y\uparrow}, p_{x\downarrow}, p_{y\downarrow}\}$ (two Bi sublattices $A, B \Rightarrow 8$ bands; $p_z$ orbitals are hybridized far from the Fermi level by the SiC substrate). Writing the unit bond vector from site $i$ to nearest neighbor $j$ as $\hat{\mathbf{d}} = (\mathbf{r}_j - \mathbf{r}_i)/d_{\rm NN} = (d_x, d_y)$, the rotationally covariant $4\times 4$ hopping block is
$$T(\hat{\mathbf{d}}) = \begin{pmatrix} T_{\rm SK}(\hat{\mathbf{d}}) & M_{\uparrow\downarrow}(\hat{\mathbf{d}}) \\ -M_{\uparrow\downarrow}^\dagger(\hat{\mathbf{d}}) & T_{\rm SK}(\hat{\mathbf{d}}) \end{pmatrix},$$
with Slater–Koster spin-diagonal hopping and substrate-induced Rashba spin-flip hopping
$$T_{\rm SK}(\hat{\mathbf{d}}) = \begin{pmatrix} V_{pp\sigma}^1 d_x^2 + V_{pp\pi}^1 d_y^2 & (V_{pp\sigma}^1 - V_{pp\pi}^1)d_x d_y \\ (V_{pp\sigma}^1 - V_{pp\pi}^1)d_x d_y & V_{pp\sigma}^1 d_y^2 + V_{pp\pi}^1 d_x^2 \end{pmatrix}, \qquad M_{\uparrow\downarrow}(\hat{\mathbf{d}}) = -\lambda_R \begin{pmatrix} 2 d_x & d_y - i d_x \\ d_y - i d_x & -2i d_y \end{pmatrix},$$
and on-site Hamiltonian on site $i$ (sublattice $\tau_i = \pm 1$)
$$H_{ii} = \lambda_{\rm SOC}\,\sigma_z \otimes \tau_y^{\rm orb} + (\tau_i M_s + U_i + w_i)\,I_4 + b_i\,\sigma_z \otimes I_2, \qquad \tau_y^{\rm orb} = \begin{pmatrix} 0 & -i \\ i & 0 \end{pmatrix}.$$
Using the published parameters $V_{pp\sigma}^1 = 2.0\text{ eV}$, $V_{pp\pi}^1 = -0.21\text{ eV}$, $\lambda_{\rm SOC} = 0.435\text{ eV}$, $\lambda_R = 0.032\text{ eV}$ (at $M_s = U_i = w_i = b_i = 0$), the Fourier transform reproduces Domínguez et al.'s $k$-space Hamiltonian to $4.97\times 10^{-16}\text{ eV}$, satisfies time-reversal symmetry $\mathcal{T}H(\mathbf{k})\mathcal{T}^{-1} = H(-\mathbf{k})$ ($\mathcal{T} = i\sigma_y K$) to machine precision ($0.00$), and gives VBM $= -0.2430\text{ eV}$, CBM $= +0.4350\text{ eV}$, bulk direct gap $E_g^{\rm bulk} = 0.6780\text{ eV}$ ($0.8700\text{ eV}$ at $\lambda_R=0$), and valence-band Rashba splitting $12\lambda_R = 0.3840\text{ eV}$ at $K/K'$.

To separate topological edge currents from bulk and **ordinary (trivial) boundary states** at fixed geometry and bulk gap, we construct a gap-matched trivial control on the identical lattice by setting $M_s = 0.76209\text{ eV}$ (giving the same $E_g(K) = 0.6780\text{ eV}$ with trivial spin-Bott index $B_s = 0$). Adding an on-site boundary potential $U_i = U_{\rm edge}$ exclusively on two-coordinated boundary atoms models ordinary dangling-bond/Tamm states: on trivial ZZ ribbons, $U_{\rm edge} = 1.25\text{ eV}$ pulls a sub-gap ordinary boundary band into the bulk gap (minimum direct gap $0.37\text{ eV}$ at $N_y=8$, $0.30\text{ eV}$ at $N_y=12$), whereas on trivial AC ribbons $U_{\rm edge} = 1.40\text{ eV}$ shifts boundary states only weakly below the bulk band edge. Non-magnetic Anderson disorder is drawn uniformly $w_i \in [-W/2, +W/2]$ per site; TRS-breaking magnetic disorder uses $b_i \in [-W_{\rm mag}/2, +W_{\rm mag}/2]$.

For direct benchmark continuity, we also solve the spinless Haldane model with Jürß & Bauer (2022) parameters ($a_{\rm nn} = 2.68$, $t_1 = -0.1$, $t_2 = 0.03$, $M = 0.01$, $\omega_0 = 0.0075$, $A_0 = 0.05$, 10-cycle $\sin^2$ pulse, atomic units), where the minimal bulk gap sits at the $M$ point ($E_g(M) = 0.2010\text{ a.u.} = 26.8\omega_0$, versus $E_g(K) = 0.2918\text{ a.u.}$), paired with a gap-matched trivial control ($t_2 = 0$, $M = 0.1459\text{ a.u.}$, $B = 0$).

### 2. Orbital Origin of Reversed Termination Anisotropy and Crossover Width $W_c$

On a $p_x, p_y$ honeycomb lattice with $|V_{pp\sigma}^1| \gg |V_{pp\pi}^1|$ ($|V_\sigma/V_\pi| = 9.52$), the edge group velocity is controlled by which Slater–Koster bond is severed:
- **ZZ termination (edge along $x$)**: The dangling bond on the outermost row is the vertical $y$-bond. Consequently, the mid-gap edge wavefunction is $97.8\%$ $p_\perp$ ($p_y$) and only $2.2\%$ $p_\parallel$ ($p_x$), with lateral centroid $\langle y\rangle = 0.53\ \text{\AA}$. Nearest-neighbor oblique bonds along $\pm 30^\circ$ couple $p_y$ to $p_y$ with amplitude $\frac{1}{4}V_\sigma + \frac{3}{4}V_\pi = +0.3425\text{ eV}$ ($5.8\times$ smaller than $V_\sigma$), suppressing $\hbar v_g^{\rm ZZ}$ to $1.4687\text{ eV}\cdot\text{\AA}$.
- **AC termination (edge along $y$)**: Vertical Bi–Bi dimers along $y$ remain intact at the boundary. The edge state retains $39.3\%$ $p_\parallel$ ($p_y$) character ($18\times$ larger than ZZ) and penetrates to $\langle x\rangle = 4.86\ \text{\AA}$, enabling direct $V_\sigma = 2.0\text{ eV}$ propagation along the edge and elevating $\hbar v_g^{\rm AC}$ to $4.0400\text{ eV}\cdot\text{\AA}$ ($v_g^{\rm AC}/v_g^{\rm ZZ} = 2.751$).
- **Opposite sign in the Haldane model**: Because Haldane hopping $t_1, i t_2$ is orbitally isotropic, edge velocity tracks the effective chiral NNN projection per unit length, yielding $v_g^{\rm ZZ} = 0.5325\text{ a.u.}$ (jagged-path projection $\frac{2}{\sqrt{3}}v_g^{\rm ZZ} = 0.6148\text{ a.u.}$, matching Jürß & Bauer's $N=20$ value $0.6107\text{ a.u.}$) and $v_g^{\rm AC} = 0.4009\text{ a.u.}$, so $v_g^{\rm AC}/v_g^{\rm ZZ} = 0.753 < 1$.

For an isolated helical edge driven by $E(t) = E_0 f(t)\cos(\omega_0 t)$ along the edge, Kramers orthogonality forbids elastic backscattering at $k = 0$ and the linear band $\varepsilon(k) = \pm\hbar v_g^{\rm term} k$ has zero curvature ($\partial^2\varepsilon/\partial k^2 = 0$), so intraband nonlinearity turns on only when the Peierls momentum excursion $\Delta k = eE_0/(\hbar\omega_0)$ approaches the edge–bulk merging momentum $k_{\rm merge}^{\rm term} \approx E_g^{\rm bulk}/(2\hbar v_g^{\rm term})$:
$$\chi_{\rm term}(E_0) \equiv \frac{\Delta k}{k_{\rm merge}^{\rm term}} = \frac{2 e E_0 v_g^{\rm term}}{\omega_0 E_g^{\rm bulk}}.$$
At $\hbar\omega_0 = 0.10\text{ eV}$ and $E_0 = 0.012\text{ V/\AA}$ ($1.2\text{ MV/cm}$), $\Delta k = 0.12\ \text{\AA}^{-1}$ already exceeds $k_{\rm merge}^{\rm AC} = 0.084\ \text{\AA}^{-1}$ ($\chi_{\rm AC} = 1.43$), driving strong sub-gap harmonic generation on AC edges while ZZ remains deep inside its linear regime ($k_{\rm merge}^{\rm ZZ} = 0.231\ \text{\AA}^{-1}$, $\chi_{\rm ZZ} = 0.52$). Because an isolated edge contributes a current per unit length $J_L(\omega)$ independent of ribbon width $W$, its area-normalized harmonic intensity scales as $I_{\rm edge}^{\rm area}(\omega) = |i\omega J_L(\omega)|^2 / W^2 \propto W^{-2}$ whereas bulk intensity $I_{\rm bulk}^{\rm area}(\omega)$ is width-independent. Equating the two defines the **visibility crossover width**
$$W_c(\omega; E_0) = W_{\rm ref}\sqrt{\frac{I_{\rm edge}^{\rm area}(\omega; W_{\rm ref})}{I_{\rm bulk}^{\rm area}(\omega)}},$$
above which 2D bulk emission overtakes the edge signal.

### 3. Closed-Flake $C_n$ Selection Rules and TRS Spin-Current Helicity

On a $C_n$-symmetric closed flake (hexagonal $n=6$: ZZ flakes with $N_s = 6N^2$ sites and pure benzenoid AC flakes with $N_s = 6(3m^2 - 3m + 1)$ sites), the chiral/helical boundary states wrap a perimeter $L_{\rm eff}$ with an anti-periodic $\pi$ spin/Berry phase, giving quantized angular-momentum levels $E_\ell = (\ell + \tfrac{1}{2})\Delta E_{\rm edge}$ with $\Delta E_{\rm edge} = 2\pi\hbar v_g^{\rm term}/L_{\rm eff}$ and $C_n$ eigenvalues $e^{i 2\pi (\ell + 1/2)/n}$. Under a linearly polarized field $\mathbf{E}(t) \propto \hat{\mathbf{y}} = \frac{i}{2}(\hat{\mathbf{e}}_- - \hat{\mathbf{e}}_+)$, electric-dipole emission couples to angular-momentum changes $\Delta\ell \equiv \pm 1 \pmod{n}$ via the $C_n$ dipole selection rule. Consequently, perimeter-quantized sub-gap current peaks appear at
$$\omega_m = m\,\frac{\Delta E_{\rm edge}}{\hbar} = \frac{2\pi m\,v_g^{\rm term}}{L_{\rm eff}}, \qquad m \equiv \pm 1 \pmod{n},$$
carrying opposite circular helicities $\Delta\phi = \mp\pi/2$ for $m \equiv \pm 1 \pmod{n}$. For $C_6$ hexagons this yields $m = 1, 5, 7, \dots$ (explaining Jürß & Bauer 2022's ratio $\omega_2/\omega_1 \approx 5$ and predicting the $m = 7$ counter-helicity peak verified at $14.75\omega_0$, $\Delta\phi = -0.51\pi$), and for $C_3$ triangles it yields $m = 1, 2, 4, \dots$ (explaining their empirical ratio $\approx 2$).

In a TR-invariant 2D QSH flake (bismuthene/SiC), the two Kramers sectors carry equal-magnitude, opposite-chirality dipole Fourier amplitudes $\mathbf{P}_\downarrow(\omega) = (-P_{\uparrow,x}(\omega), +P_{\uparrow,y}(\omega))$ for a $y$-polarized drive on a mirror-symmetric $C_6$ flake. Summing spin channels cancels the transverse charge dipole identically ($P_x = P_{\uparrow,x} + P_{\downarrow,x} = 0$, $S_3/S_0 = 0$), while the difference yields a **purely transverse spin-current dipole** ($P_{s,x} = 2 P_{\uparrow,x}$, $P_{s,y} = 0$). Remarkably, because the substrate Rashba coupling $\lambda_R = 0.032\text{ eV}$ preserves both $\mathcal{T}$ and the vertical reflection plane of the $C_6$ flake, this spin–charge orthogonality persists at full $\lambda_R$ with nearly ideal circular helicity ($S_3/S_0 = \pm 0.9950$) in the individual spin channels.

### 4. Real-Space Topological Certification and Time-Dependent Propagators

To prove that every disordered HHG calculation remains inside the topological phase, we compute the Loring–Hastings Bott index $B = \frac{1}{2\pi}\operatorname{Im}\operatorname{Tr}\ln(U_P V_P U_P^\dagger V_P^\dagger)$ on $14\times 14$ Haldane tori ($392$ sites) and the spin-Bott index $B_s = \frac{1}{2}(B_+ - B_-)$ from the two spectral halves of the projected spin operator $P\sigma_z P$ on $9\times 9$ Bi/SiC tori ($162$ sites, $648$ orbitals; $9$ is divisible by $3$, so the $K/K'$ valleys are sampled with zero finite-size gap bias).

Time evolution is performed with strictly norm-conserving unitary propagators:
- **2D bulk and 1D ribbons**: Peierls velocity gauge $H(\mathbf{k} + \mathbf{A}(t))$, propagated with the 4th-order unitary Padé$(2,2)$ integrator $(I + \frac{i}{2}X - \frac{1}{12}X^2)\Psi(t+\Delta t) = (I - \frac{i}{2}X - \frac{1}{12}X^2)\Psi(t)$ ($X = \Delta t\,H(t+\tfrac{\Delta t}{2})/\hbar$, norm error $< 10^{-13}$), and time-dependent density-matrix (TDDM) propagation with strided instantaneous-eigenbasis dephasing $e^{-\Delta t/T_2}$ for finite $T_2$.
- **Closed finite flakes**: Length-gauge 2nd-order unitary Strang split-operator ($V/2 - K - V/2$, norm error $\sim 10^{-10}\text{–}10^{-11}$), directly cross-checked against Peierls velocity-gauge RK4 on Haldane ZZ $N=4$ (relative $L^2$ current discrepancy $2.65\times 10^{-4}$ in $J_x$, $5.51\times 10^{-4}$ in $J_y$).

## Verification

All quantitative results are reproduced from scratch by the self-contained script [`verify.py`](file:///workspace/submission/PC-008438/verify.py) (Python stdlib, `numpy`, and `scipy` only; no network calls or external file reads; `OPENBLAS_NUM_THREADS=1` thread guards set prior to importing `numpy`, with independent realizations parallelized via stdlib `concurrent.futures.ProcessPoolExecutor`). Running `cd /tmp && python3 -W error -u /workspace/submission/PC-008438/verify.py` exits with code `0`, zero warnings, and all automated assertions passing in **50.4 s**.

### Summary Tables (matching `verify.py` output)

**Table 1 — Bi/SiC(0001) 1D Ribbon Field Sweep ($\hbar\omega_0 = 0.10\text{ eV}$, $6$ cycles, ZZ $N_y=8$ [$3.71\text{ nm}$] vs AC $N_x=12$ [$3.21\text{ nm}$], $36\times 36$ 2D bulk)**

| $E_0$ (V/\AA) | ZZ/Bulk (HO3) | $W_c^{\rm ZZ}$ (HO3) | ZZ/TrivMet ($U=1.25$) | AC/Bulk (HO3) | $W_c^{\rm AC}$ (HO3) | AC/Triv0 (HO3) | $I_L(\text{AC})/I_L(\text{ZZ})$ | $W_c^{\rm ZZ}/W_c^{\rm AC}$ (HO5) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.012 | $1.14\times$ | $4.0\text{ nm}$ | $0.11\times$ | $372.4\times$ | $61.9\text{ nm}$ | $1.0\times 10^3\times$ | $201.3\times$ | $1.0 / 73.3\text{ nm}$ |
| 0.018 | $1.39\times$ | $4.4\text{ nm}$ | $0.09\times$ | $223.0\times$ | $47.9\text{ nm}$ | $2.3\times 10^3\times$ | $72.5\times$ | $1.0 / 25.5\text{ nm}$ |
| 0.025 | $0.80\times$ | $3.3\text{ nm}$ | $0.27\times$ | $20.2\times$ | $14.4\text{ nm}$ | $1.6\times 10^3\times$ | $19.9\times$ | $2.1 / 10.0\text{ nm}$ |

**Table 2 — Isolated-Edge AC Width Convergence ($E_0 = 0.012\text{ V/\AA}$, $48\times 48$ bulk) and Dephasing $T_2$ Sweep ($E_0 = 0.015\text{ V/\AA}$, $T_{\rm cyc}=41.4\text{ fs}$)**

| Case | Parameters | $\Delta_{\rm hyb}$ / $T_2$ | $\log_{10} I_L(\text{HO3})$ or ZZ/Bulk | AC/Bulk (HO3) | $W_c^{\rm AC}(\text{HO3})$ | $W_c^{\rm AC}(\text{HO5})$ |
|---|---|---:|---:|---:|---:|---:|
| AC width scaling | $N_x=12$ ($W=3.21\text{ nm}$) | $93.9\text{ meV}$ | $-2.37$ | $310.7\times$ | $56.6\text{ nm}$ | — |
| AC width scaling | $N_x=16$ ($W=4.28\text{ nm}$) | $35.6\text{ meV}$ | $-2.36$ | $179.1\times$ | $57.3\text{ nm}$ | — |
| AC width scaling | $N_x=24$ ($W=6.42\text{ nm}$) | $10.7\text{ meV}$ | $-2.19$ | $117.7\times$ | $69.7\text{ nm}$ | — |
| Dephasing TDDM | $E_0=0.015\text{ V/\AA}$ | $T_2 = \infty$ | ZZ/B $= 2.42\times$ ($5.8\text{ nm}$) | $183.7\times$ | $43.5\text{ nm}$ | $62.7\text{ nm}$ |
| Dephasing TDDM | $E_0=0.015\text{ V/\AA}$ | $T_2 = 60\text{ fs}$ | ZZ/B $= 0.58\times$ ($2.8\text{ nm}$) | $70.6\times$ | $27.0\text{ nm}$ | $38.3\text{ nm}$ |
| Dephasing TDDM | $E_0=0.015\text{ V/\AA}$ | $T_2 = 15\text{ fs}$ | ZZ/B $= 0.42\times$ ($2.4\text{ nm}$) | $29.2\times$ | $17.3\text{ nm}$ | $17.7\text{ nm}$ |

**Table 3 — Closed Hexagonal Flakes under Mild Topology-Preserving Disorder ($N_{\rm ens}=3$, certified $B=-1$ / $B_s=+1$)**

| System | Perturbation | $\Delta E_{\rm HL}$ | Dominant Peak(s) ($\omega_0$) | Polarization / Helicity | Contrast vs Clean Trivial |
|---|---|---:|---|---|---:|
| Haldane ZZ $N=7$ | Clean ($B=-1$) | — | $2.40$ ($m=1$), $11.28$ ($m=5$), $14.75$ ($m=7$) | $\Delta\phi = -0.50\pi, +0.50\pi, -0.51\pi$ | $4.56\times 10^5\times$ ($1.12\times 10^8\times$ mid-gap) |
| Haldane AC $m=4$ | Clean ($B=-1$) | — | $1.78$ ($m=1$) | $\Delta\phi = -0.50\pi$ | $3.20\times 10^6\times$ |
| Haldane ZZ $N=7$ | $W=0.10\text{ a.u.}$ ($B=-1$) | — | $\omega_1=2.35\pm 0.00$, $\omega_2=10.96\pm 0.06$ | $\phi_1=-0.50\pi$, $\phi_2=+0.50\pi$ | $6.56\times 10^5\times$ |
| Haldane ZZ $N=7$ | $W=0.30\text{ a.u.}$ ($B=-1$) | — | $\omega_1=2.00\pm 0.00$, $\omega_2=8.74\pm 0.56$ | $\phi_1=-0.50\pi$, $\phi_2=-0.43\pi$ | $5.46\times 10^7\times$ |
| Haldane ZZ $N=7$ | $2$ edge vacancies | — | $\omega_1=2.12$ | $\phi_1=-0.47\pi$ | — |
| Bi/SiC ZZ $N=4$ | Clean ($B_s=+1$) | $0.0945\text{ eV}$ | $1.17$ (fund.), $5.08$ (sub-gap) | $I_x/I_y=2.7\times 10^{-23}$; $S_3^{\uparrow/\downarrow}=\pm 0.915$ | $3.49\times 10^5\times$ ($51.9\times$ vs $U=1.1$) |
| Bi/SiC AC $m=3$ | Clean ($B_s=+1$) | $0.3061\text{ eV}$ | $3.00$ | $I_x/I_y=1.0\times 10^{-22}$; $S_3^{\uparrow/\downarrow}=\pm 0.9950$ | $2.88\times 10^4\times$ ($41.0\times$ vs $U=1.4$) |
| Bi/SiC ZZ $N=4$ | $W=0.20 / 0.50\text{ eV}$ ($B_s=+1$) | $0.0953 / 0.0990\text{ eV}$ | $5.08\pm 0.00$ / $4.14\pm 1.06$ | $I_x/I_y = 0.0172 / 0.1466$ | $3.11\times 10^5\times$ / $2.06\times 10^5\times$ |
| Bi/SiC AC $m=3$ | $W=0.20 / 0.50\text{ eV}$ ($B_s=+1$) | $0.3055 / 0.3022\text{ eV}$ | $3.03\pm 0.02$ / $3.00\pm 0.00$ | $I_x/I_y = 0.0074 / 0.0469$ | $3.25\times 10^4\times$ / $4.34\times 10^4\times$ |
| Bi/SiC ZZ / AC | $2$ edge vacancies | $0.0777 / 0.1238\text{ eV}$ | $2.92$ / $2.12$ | $I_x/I_y = 0.43$ / $0.54$ | $1.33\times 10^5\times$ / $2.81\times 10^5\times$ |

### Verbatim `verify.py` Output Excerpt

```text
[SECTION 1] Bi/SiC(0001) Hamiltonian Validation & Termination Anisotropy
  Real-space vs Dominguez(2018) max err = 4.97e-16, TRS err = 0.00e+00
  Bulk K-point: VBM=-0.2430 eV, CBM=0.4350 eV, Eg=0.6780 eV, VB Rashba=0.3840 eV (Eg[lR=0]=0.8700 eV)
  Bi/SiC ZZ (Ny=24): hbar*vg = 1.4687 eV*A, <y> = 0.53 A, w(p_par)=2.2%, w(p_perp)=97.8%
  Bi/SiC AC (Nx=40): hbar*vg = 4.0400 eV*A, <x> = 4.86 A, w(p_par)=39.3%, w(p_perp)=60.7%
  ANISOTROPY RATIO v_g(AC)/v_g(ZZ): Bi/SiC = 2.751 vs Haldane = 0.753 (REVERSED!)
  Matched-perimeter ratio: dE(AC m=4)/dE(ZZ N=6) = 3.24x; dE(AC m=3)/dE(ZZ N=4) = 3.24x  [1.3s]

[SECTION 2] Certified Real-Space Bott & Spin-Bott Invariants under Disorder
    W=0.00 a.u. (W/Eg_M=0.00): E_gap=0.2010 a.u., B=-1.0000
    W=0.70 a.u. (W/Eg_M=3.48): E_gap=0.0013 a.u., B=-1.0000
    W=1.00 a.u. (W/Eg_M=4.98): E_gap=0.0043 a.u., B=-0.0000
    W=0.00 eV (W/Eg=0.00): E_gap=0.6780 eV, spin_gap=1.9892, B+=+1.000, B-=-1.000, B_s=+1.000
    W=4.00 eV (W/Eg=5.90): E_gap=0.2240 eV, spin_gap=1.9199, B+=+1.000, B-=-1.000, B_s=+1.000
    Gap-matched Trivial (Ms=0.76209 eV): E_gap=0.6780 eV, spin_gap=1.9394, B_s=+0.000  [0.8s]

[SECTION 3] Haldane Flakes: Juerss & Bauer (2022) Reproduction, AC & Disorder Ensemble
  Gauge Equivalence (Haldane ZZ N=4, Length-Strang vs Velocity-RK4): rel L2 err Jx=2.65e-04, Jy=5.51e-04
    m=1: w1=2.40w0 (dphi=-0.50pi), m=5: w2=11.28w0 (dphi=+0.50pi), m=7: w3=14.75w0 (dphi=-0.51pi)
    TI/Triv contrast: sub-gap [1.5,15.5]=4.56e+05x, mid-gap [5.5,14]=1.12e+08x
  Haldane AC m=4 (Ns=222) clean TI: w1=1.78w0 (dphi=-0.50pi), TI/Triv=3.20e+06x
  Haldane ZZ N=7 + 2 edge vacancies: w1=2.12w0 (redshifted from 2.40, dphi=-0.47pi)
    W=0.10: w1=2.35+-0.00w0 (phi=-0.50pi) | w2=10.96+-0.06w0 (phi=+0.50pi) | ens/Triv=6.56e+05x
    W=0.30: w1=2.00+-0.00w0 (phi=-0.50pi) | w2=8.74+-0.56w0 (phi=-0.43pi) | ens/Triv=5.46e+07x

[SECTION 4] Bi/SiC(0001) 2D Bulk vs ZZ & AC Ribbons (hw0=0.10 eV, Eg=6.78 w0)
    E0=0.012 V/A | HO3: ZZ/B=  1.14(Wc= 4.0nm), ZZ/TrivMet=0.11 | AC/B=   372.4(Wc= 61.9nm), AC/Triv0=1.0e+03 | IL(AC)/IL(ZZ)= 201.3x | HO5 Wc(ZZ/AC)=(1.0/73.3nm)
    E0=0.018 V/A | HO3: ZZ/B=  1.39(Wc= 4.4nm), ZZ/TrivMet=0.09 | AC/B=   223.0(Wc= 47.9nm), AC/Triv0=2.3e+03 | IL(AC)/IL(ZZ)=  72.5x | HO5 Wc(ZZ/AC)=(1.0/25.5nm)
    E0=0.025 V/A | HO3: ZZ/B=  0.80(Wc= 3.3nm), ZZ/TrivMet=0.27 | AC/B=    20.2(Wc= 14.4nm), AC/Triv0=1.6e+03 | IL(AC)/IL(ZZ)=  19.9x | HO5 Wc(ZZ/AC)=(2.1/10.0nm)
  AC ordinary-boundary control (E0=0.018 V/A, U_edge=1.40 eV): AC_TI/Triv(U=1.4) = 377.1x (HO3), 17.7x (HO5)
    AC Nx=12 (W=3.21nm, d_hyb=93.9meV): log10(IL_HO3)=-2.37, IA/Bulk=  310.7x, Wc(HO3)= 56.6nm
    AC Nx=16 (W=4.28nm, d_hyb=35.6meV): log10(IL_HO3)=-2.36, IA/Bulk=  179.1x, Wc(HO3)= 57.3nm
    AC Nx=24 (W=6.42nm, d_hyb=10.7meV): log10(IL_HO3)=-2.19, IA/Bulk=  117.7x, Wc(HO3)= 69.7nm
    T2=inf  : HO3 ZZ/B= 2.42(Wc= 5.8nm), AC/B= 183.7(Wc=43.5nm) | HO5 AC/B=381.5(Wc=62.7nm)
    T2=60fs : HO3 ZZ/B= 0.58(Wc= 2.8nm), AC/B=  70.6(Wc=27.0nm) | HO5 AC/B=142.4(Wc=38.3nm)
    T2=15fs : HO3 ZZ/B= 0.42(Wc= 2.4nm), AC/B=  29.2(Wc=17.3nm) | HO5 AC/B= 30.2(Wc=17.7nm)

[SECTION 5] Bi/SiC(0001) Closed Flakes (ZZ N=4 vs AC m=3) & Disordered ZZ Supercell
  Clean Bi/SiC ZZ N=4 (Ns=96, dE=0.0945eV): TI/Triv0=3.49e+05x, TI/Triv(U=1.1)=51.9x
    Charge depol Ix/Iy=2.73e-23, S3_tot=+0.0000 | Fund peak @ 1.17w0: S3(up/dn)=(+0.915/-0.915), Spin-J Isx/Isy=3.9e+22
  Clean Bi/SiC AC m=3 (Ns=114, dE=0.3061eV): TI/Triv0=2.88e+04x, TI/Triv(U=1.4)=41.0x
    Charge depol Ix/Iy=1.00e-22, S3_tot=-0.0000 | Dom peak @ 3.00w0: S3(up/dn)=(+0.9950/-0.9950), Spin-J Isx/Isy=1.6e+22
    ZZ N=4 W=0.20eV: dE=0.0953+-0.0005eV, dom_pk=5.08+-0.00w0, depol=0.0172, TI/Triv0=3.11e+05x
    ZZ N=4 W=0.50eV: dE=0.0990+-0.0026eV, dom_pk=4.14+-1.06w0, depol=0.1466, TI/Triv0=2.06e+05x
    AC m=3 W=0.20eV: dE=0.3055+-0.0001eV, dom_pk=3.03+-0.02w0, depol=0.0074, TI/Triv0=3.25e+04x
    AC m=3 W=0.50eV: dE=0.3022+-0.0003eV, dom_pk=3.00+-0.00w0, depol=0.0469, TI/Triv0=4.34e+04x
  Disorder depolarization ratio at W=0.50eV: depol(ZZ)/depol(AC) = 3.1x
  ZZ N=4 + 2 edge vacancies: dE=0.0777eV, dom_pk=2.92w0, depol=0.43, TI/Triv0=1.33e+05x
  AC m=3 + 2 edge vacancies: dE=0.1238eV, dom_pk=2.12w0, depol=0.54, TI/Triv0=2.81e+05x
  ZZ N=4 + magnetic disorder (W_mag=0.20eV): dE=0.0773eV, dom_pk=5.08w0, depol=0.0321 (vs clean 2.7e-23)
    W=0.00eV: TI logI_sub=-5.50 (TI/Triv0=2.3x) | TrivMet(U=1.25) logI_sub=-4.81 (TI/TrivMet=0.20x)
    W=0.40eV: TI(nonmag)=-5.38 | TrivMet=-4.96 (TI/TrivMet=0.38x) | TI(mag)=-5.42 (nonmag/mag=1.10x)

==============================================================================
ALL VERIFICATION CHECKS PASSED (total runtime: 50.4s)
==============================================================================
```

## Sources

All sources below were directly accessed and read during this investigation (metadata/abstract for the paywalled IOPscience review; full PDF/LaTeX sources for all arXiv/open-access papers):

1. S. Riaz, Y. Deng, W. Xiang, R. Zu, and Z. Li, *High-harmonic generation in topological materials: a comprehensive review*, J. Phys.: Condens. Matter **38**, 373002 (2026), DOI: `10.1088/1361-648X/aea1b4`, https://iopscience.iop.org/article/10.1088/1361-648X/aea1b4 (`[posed]`).
2. B. Lorenzo, C. Batista, M. Jangjan, D. Kim, J. Menotti, F. Liu, W. Gao, S. Ghimire, C. Granados, and A. Chacón, *High harmonic spectroscopy from lower-order to higher-order topological insulators*, Phys. Rev. B **114**, 084307 (2026), DOI: `10.1103/7zjc-4b4r`, `arXiv:2508.15631` (`[progress]`).
3. C. Jürß and D. Bauer, *Helicity flip of high-order harmonic photons in Haldane nanoribbons*, Phys. Rev. A **102**, 043105 (2020), DOI: `10.1103/PhysRevA.102.043105`, `arXiv:2006.16037` (`[progress]`).
4. C. Jürß and D. Bauer, *Edge-state influence on high-order harmonic generation in topological nanoribbons*, Eur. Phys. J. D **75**, 190 (2021), DOI: `10.1140/epjd/s10053-021-00201-9`, `arXiv:2103.14671` (`[progress]`).
5. C. Jürß and D. Bauer, *Topological edge-state contributions to high-order harmonic generation in finite flakes*, Phys. Rev. B **106**, 054303 (2022), DOI: `10.1103/PhysRevB.106.054303`, `arXiv:2205.12810`.
6. C. Jürß and D. Bauer, *High-order harmonic generation in hexagonal nanoribbons*, Eur. Phys. J. Spec. Top. **230**, 4081 (2021), `arXiv:2101.02961`.
7. F. Reis, G. Li, L. Dudy, M. Bauernfeind, S. Glass, W. Hanke, R. Thomale, J. Schäfer, and R. Claessen, *Bismuthene on a SiC substrate: A candidate for a high-temperature quantum spin Hall material*, Science **357**, 287 (2017), `arXiv:1608.00812`.
8. G. Li, W. Hanke, E. M. Hankiewicz, F. Reis, J. Schäfer, R. Claessen, C. Wu, and R. Thomale, *Theoretical paradigm for the quantum spin Hall effect at high temperatures*, Phys. Rev. B **98**, 165146 (2018), `arXiv:1807.09552`.
9. F. Domínguez, B. Scharf, G. Li, J. Schäfer, R. Claessen, W. Hanke, R. Thomale, and E. M. Hankiewicz, *Testing topological protection of edge states in hexagonal quantum spin Hall candidate materials*, Phys. Rev. B **98**, 161407(R) (2018), `arXiv:1803.02648`.
10. R. Stühler, A. Kowalewski, F. Reis, D. Jungblut, F. Dominguez, B. Scharf, G. Li, J. Schäfer, E. M. Hankiewicz, and R. Claessen, *Lifting topological protection in a quantum spin Hall insulator by edge coupling*, Nat. Commun. **13**, 3480 (2022), DOI: `10.1038/s41467-022-30996-z`, `arXiv:2111.04348`.
11. O. Neufeld, N. Tancogne-Dejean, H. Hübener, U. De Giovannini, and A. Rubio, *Are there universal signatures of topological phases in high-harmonic generation? Probably not*, Phys. Rev. X **13**, 031011 (2023), `arXiv:2303.17300`.
12. H. K. Avetissian, G. A. Musayelyan, and G. F. Mkrtchian, *Intense anomalous high harmonics in graphene quantum dots caused by disorder or vacancies*, `arXiv:2310.16596` (2023).
13. M. König, H. Buhmann, L. W. Molenkamp, T. Hughes, C.-X. Liu, X.-L. Qi, and S.-C. Zhang, *The quantum spin Hall effect: theory and experiment*, J. Phys. Soc. Jpn. **77**, 031007 (2008), `arXiv:0801.0901`.

## Comparison with known results

- **Earlier Physics Commons submissions**: None (0 matching issues for `PC-8438` / `PC-008438` in `OpenRSI-Foundation/physics-commons`, verified via GitHub Issues API search).
- **Relation to Jürß & Bauer (PRA 2020, EPJ D 2021, PRB 2022)**: We reproduce Jürß & Bauer (2022)'s clean Haldane zigzag $N=7$ flake benchmark ($\omega_1 = 2.40\omega_0$ with $\Delta\phi = -0.50\pi$, $\omega_2 = 11.28\omega_0$ with $\Delta\phi = +0.50\pi$), derive the general $C_n$ selection rule $m \equiv \pm 1 \pmod{n}$ (predicting the $m=7$ peak at $14.75\omega_0$, $\Delta\phi = -0.51\pi$), and extend the analysis to (i) armchair termination (showing $\omega_1$ shifts downward to $1.78\omega_0$), (ii) gap-matched trivial flakes ($> 10^5\times$ total and $\sim 10^8\times$ mid-gap contrast), and (iii) disorder ensembles and edge vacancies with certified Bott index $B = -1$, demonstrating that the chiral $m=1$ peak retains quantized helicity while the $C_6$-protected $m=5$ multipole degrades in both frequency and helicity.
- **Relation to Lorenzo et al. (PRB 2026) and Neufeld et al. (PRX 2023)**: Lorenzo et al. found $1\text{–}2$ orders of magnitude yield enhancement for clean periodic zigzag model strips (Kane–Mele with $t_R=0$ and Haldane) and highlighted bismuthene as a target material, while Neufeld et al. warned against relying on bulk-only HHG observables. Moving directly to the experimentally characterized eight-band Bi/SiC(0001) Hamiltonian with full Rashba coupling ($\lambda_R = 0.032\text{ eV}$) overturns two extrapolations from single-orbital zigzag models: (i) multi-orbital $p_x, p_y$ bonding reverses the termination anisotropy ($v_g^{\rm AC}/v_g^{\rm ZZ} = 2.751$ vs $0.753$ in Haldane), making **armchair** rather than zigzag edges the viable experimental channel ($W_c^{\rm AC} \approx 57\text{–}70\text{ nm}$ vs $W_c^{\rm ZZ} \le 4.4\text{ nm}$ relative to $25\text{ nm}$ Bi/SiC domains); and (ii) ordinary in-gap dangling-bond states on trivial ZZ edges outshine linear helical ZZ edges even under disorder, whereas AC edges remain resilient against both ordinary boundary potentials ($U_{\rm edge} = 1.40\text{ eV}$) and mild non-magnetic disorder ($W \le 0.50\text{ eV}$, certified $B_s = +1$), while exhibiting a clean TR-protected transverse spin-current harmonic signature ($S_3/S_0 = \pm 0.9950$ in opposite spin channels).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-129 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
