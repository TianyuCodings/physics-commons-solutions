# PC-000531: Defining and Predicting Random Close Packing of Hard Spheres

## Result

We establish four verified results—three mathematical results (with algebraic, quadrature, and linear-programming certificates) and one deterministic single-core multi-protocol 3D monodisperse frictionless hard-sphere numerical study ($N=128, 256$; 44/45 = 97.8% certified collectively jammed via harmonic dynamical-matrix spectra)—that constrain quantitative disorder criteria, geometric density bounds, and protocol-dependent jammed densities in three dimensions:

1. **Theorem 1 (7-Orientation Algebraic Null-$Q_1\text{--}Q_6$ FCC Polycrystal and Its Non-Vanishing Global Invariants).**
   Let $(t_1, t_2, t_3) \approx (0.75038355, 0.17852201, 0.07109444)$ be the three real positive roots of the cubic
   $$t^3 - t^2 + \frac{1}{5}t - \frac{1}{105} = 0,$$
   let $\hat{\mathbf{u}} = (\sqrt{t_1}, \sqrt{t_2}, \sqrt{t_3}) \approx (0.86624682, 0.42251865, 0.26663540) \in S^2$, and let $R_0 \in SO(3)$ satisfy $R_0\hat{\mathbf{u}} = \hat{\mathbf{e}}_z$. Then an equal-volume polycrystalline assembly of $M = 7$ macroscopic FCC grains of linear size $L_g \gg \sigma$ with orientations $R_k = R_z(2\pi k / 7) R_0$ ($k = 0,\dots,6$) satisfies in the bulk limit ($L_g/\sigma \to \infty$):
   $$Q_1 = Q_2 = Q_3 = Q_4 = Q_5 = Q_6 = 0 \quad (\text{verified } < 10^{-14}),$$
   while attaining volume fraction $\phi(L_g) = \phi_{\text{fcc}} - O(\sigma/L_g) \to \frac{\pi}{3\sqrt{2}} \approx 0.74048049$. However, higher-degree global Steinhardt invariants and global radial translational order remain strictly positive:
   $$Q_8 = 0.23482691, \qquad Q_{10} = 0.00450044, \qquad Q_{12} = 0.19645177, \qquad T = 1 - O(\sigma/L_g) \to 1,$$
   where $T$ is the radial translational order metric of Torquato, Truskett & Debenedetti (2000). Thus vanishing of global $Q_1, \dots, Q_6$ does **not** prove that local metrics are mathematically necessary (since global $Q_8, Q_{12}$ and global radial $T$ detect the 7-grain polycrystal); rather, it proves strictly that global Steinhardt invariants up to $\ell = 6$ alone cannot bound jammed density below $\phi_{\text{fcc}}$ and that global $Q_6$ is not equivalent to radial $T$ across all jammed configurations.

2. **Theorem 2 (Corrected Contact-Singularity Asymptotics of Torquato–Zhang–Stillinger's $\tau$ Order Metric Including Nonzero Contact Part $b$).**
   For any statistically stationary, isotropic 3D jammed monodisperse hard-sphere packing with mean contact number $z_{\text{eff}} = (1 - f_r) z_b > 0$ and non-contact total correlation function $h_{\text{nc}}(x) = g_{2,\text{nc}}(x\sigma) - 1$ ($x = r/\sigma > 1$) satisfying $x h_{\text{nc}} \in L^1(1,\infty) \cap L^2(1,\infty)$ and the near-contact decomposition
   $$h_{\text{nc}}(x) = c_\alpha (x - 1)^{-\alpha} + r(x) \quad \text{on } (1, 1+\delta), \qquad 0 < \alpha < \frac{1}{2}, \qquad b := \lim_{x \to 1^+} r(x) \in \mathbb{R}:$$
   - The unregularized order metric $\tau = \sigma^{-3}\int_{\mathbb{R}^3}[g_2(\mathbf{r}) - 1]^2 d\mathbf{r}$ diverges identically ($+\infty$) because of the contact Dirac delta $\frac{z_{\text{eff}}}{24\phi}\delta(x - 1)$, whereas the contact-subtracted metric $\tau_{\text{nc}} = \frac{4\pi}{3} + 4\pi\int_1^\infty x^2 h_{\text{nc}}(x)^2 dx$ is finite strictly because $\alpha < 1/2$ (in 3D jamming, $\alpha = 0.41269$; Charbonneau et al. 2014).
   - Under a reciprocal-space cutoff $Q = K\sigma$ ($\tau_{\text{trunc}}(K) = \frac{1}{72\phi^2}\int_0^Q q^2 [S(q) - 1]^2 dq$), assuming the Dini condition $\int_1^{1+\delta} \frac{|r(x)-b|}{x-1} dx < \infty$, the contact–non-contact cross term leaves a finite constant $+\frac{\pi z_{\text{eff}} b}{6\phi}$ that combines with the hard-core constant $-\frac{\pi z_{\text{eff}}}{6\phi}$ into $+\frac{\pi z_{\text{eff}}(b - 1)}{6\phi}$. If additionally $r(x) - b = O((x-1)^\eta)$ near $1^+$ with $\eta > 1 - 2\alpha$ and $x h_{\text{nc}}$ has bounded variation on $[1+\delta, \infty)$, then as $Q \to \infty$:
     $$\tau_{\text{trunc}}(K) = \frac{z_{\text{eff}}^2}{144\,\phi^2}\!\left(Q - \frac{\sin 2Q}{2}\right) + \frac{z_{\text{eff}}\,c_\alpha\,\Gamma(1-\alpha)\sin(\pi\alpha/2)}{3\,\phi\,\alpha}\,Q^\alpha + \tau_{\text{nc}} + \frac{\pi z_{\text{eff}}(b - 1)}{6\phi} - \frac{4c_\alpha^2\Gamma(1-\alpha)^2}{1-2\alpha}\,Q^{-(1-2\alpha)} + o\!\left(Q^{-(1-2\alpha)}\right).$$
     Verified against numerical quadrature up to $K\sigma = 6400$ for $b = 0$, $b = +1$ (adding $\exp(-4(x-1))$ at $z=6, \phi=0.64$, where $+\frac{\pi z_{\text{eff}} b}{6\phi} = +4.90873852$, cutting the $K\sigma = 6400$ residual from $+4.8106$ to $-0.0981$ with $Q^{-(1-\alpha)}$ decay ratio $2.250$ vs asymptotic $4^{1-\alpha} = 2.257$), $b = -0.5$ ($-2.45436926$), and $b = +2.0$ ($+9.81747704$).
   - Under real-space Gaussian smoothing of width $\epsilon\sigma$, the leading contact peak scales as $\frac{\sqrt{\pi}}{288\epsilon}\frac{z_{\text{eff}}^2}{\phi^2}$, followed by a singular cross term $\propto \epsilon^{-\alpha}$ and the same midpoint jump constant $+\frac{\pi z_{\text{eff}}(b - 1)}{6\phi}$ (verified numerically at $b = 0$ and $b = 1$).
   - **Analytic J-line inversion:** At fixed $z_{\text{eff}} = 6$, both leading divergent terms strictly decrease with $\phi$ ($\propto \phi^{-2}$ and $\phi^{-1}$), giving $\tau_{\text{trunc}}(K; 0.64) > \tau_{\text{trunc}}(K; 0.66)$ for all $K\sigma \ge 10$ (verified for both $b=0$ and $b=1$). On real finite-$N$ packings ($N=256$), single-packing $\tau_{\text{Gauss}}(0.0005)$ tracks $\tau_{\text{asym}} = \frac{\sqrt{\pi}}{288\epsilon}(z_{\text{eff}}/\phi)^2$ tightly ($\tau_{\text{Gauss}}/\tau_{\text{asym}} = 1.0643 \pm 0.0044$, $\text{sd} = 0.0160$, Pearson $r = 0.7652$), while the $\sim 1.5\text{--}2\%$ protocol shift between `ohern` and `veto0` sits inside substantial finite-$N$ rattler/quasi-contact spread ($\text{sd} \approx 11\text{--}14$).

3. **Theorem 3A (Bernoulli–Markov Voronoi Lune Packing Inequality and Conditional Uncorrelated-Bulk Threshold) & Section 3B (Supplementary Audit of Zaccone 2022 and Crystal Rigidity).**
   - **Bernoulli Lune Lemma & unconditional packing inequality:** For any stationary $d$-dimensional ($d \ge 2$) hard-sphere packing of diameter $\sigma = 2R$, the open Voronoi-exclusion lune $\Omega_d(u) = B_d(uR\hat{\mathbf{s}}, uR) \setminus B_d(\mathbf{0}, 2R)$ has Euclidean diameter $2\sigma\sqrt{1 - u^{-2}} \le \sigma$ on $[1, 2/\sqrt{3}]$, forcing $N(\Omega_d(u)) \in \{0,1\}$ almost surely and $P_>(u) = 1 - \mathbb{E}[N(\Omega_d(u))]$ with equality on $[1, 2/\sqrt{3}]$. Combining this with Markov's inequality for $u > 2/\sqrt{3}$ gives the zero-free-parameter unconditional inequality
     $$\frac{1}{\phi} \ge 1 + d\int_1^\infty u^{d-1}\max\!\left(0,\; 1 - z_{\text{eff}} f_{\text{cap},d}(u^{-1}) - d 2^d \phi\int_1^u x^{d-1} f_{\text{cap},d}(x/u)\,g_{2,\text{nc}}(x\sigma)\,dx\right) du.$$
     For contacts-only packings ($g_{2,\text{nc}} = 0$ on $(1, u_*]$), this yields $\phi \le \frac{\pi}{z\tan(\pi/z)}$ in $d=2$ (recovering $\frac{\pi}{2\sqrt{3}} = 0.906900$ at $z=6$) and $\phi \le \frac{(z-2)^2}{z(z-1)}$ in $d=3$ ($\frac{25}{33} = 0.757576$ at $z=12$, within $2.31\%$ of $\phi_{\text{fcc}}$). On all 7 audited real $N=256$ jammed packings ($\phi_J \in [0.62710, 0.67349]$), the packing-specific bound $\Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ holds with slack $+0.02365$ to $+0.03555$ (Bernoulli Lemma error $\le 0.0024$, ray-casting error $\le 0.0007$).
   - **Conditional uncorrelated-bulk threshold $\Phi_{\text{BM}}(d)$ (NOT a bound on RCP):** Under the explicit **extra hypothesis** $g_{2,\text{nc}}(x\sigma) \le 1$ on $(1, u_*]$ at $z_{\text{eff}} = 2d$, the inequality reduces to $\phi \le \Phi_{\text{BM}}(d)$, with $\Phi_{\text{BM}}(2) = 0.84758064$, $\Phi_{\text{BM}}(3) = 0.63946286$ ($u_* = 1.296118$), $\Phi_{\text{BM}}(4) = 0.45295170$, $\Phi_{\text{BM}}(5) = 0.30853626$, $\Phi_{\text{BM}}(6) = 0.20507491$. Because real jammed packings exhibit the near-contact power-law divergence $g_{2,\text{nc}}(x\sigma) \sim c_\alpha(x-1)^{-\alpha} \to +\infty$ of Theorem 2, they **violate** $g_{2,\text{nc}} \le 1$ near contact; therefore **$0.63946286$ does not bound random close packing**. Its valid content is the contrapositive: any 3D isostatic ($z_{\text{eff}}=6$) packing with $\phi > 0.63946286$ must have $g_{2,\text{nc}}(r) > 1$ on a set of positive measure inside $(\sigma, 1.296118\sigma]$.
   - **Supplementary quantitative checks on Zaccone (2022) and crystal subpackings (NOT a resolution of the Zaccone vs. Song–Wang–Makse dispute):** Extending the equation-of-state critique already established by Chen & Ni (`arXiv:2201.06129`) to 10-term virial Padé approximants of Clisby & McCoy (2006) shifts Zaccone's FCC-calibrated root upward from $0.658963$ (PY virial) to $0.675344$ (Padé $[4/4]$), $0.677377$ (Carnahan–Starling), $0.680860$ (PY compressibility), $0.687440$ (Padé $[5/3]$), and $0.693446$ (Padé $[3/5]$). Along strictly jammed isolated-vacancy FCC branches anchored at Zaccone's own $z=12$ FCC reference state, $d\phi/dz|_{12} = \phi_{\text{fcc}}/12 = 0.061707$ is $6.98\times$ steeper than Zaccone-PY ($0.008845$) and $8.97\times$ steeper than Zaccone-CS ($0.006878$). We emphasize that diluted crystals are **not** random packings (so they do not refute an amorphous-only theory), and that Song, Wang & Makse (2008; `arXiv:0808.2196` Sec. 4.1) explicitly restrict their geometrical coordination number to $z \le 6$ (so $z > 6$ crystals lie outside their domain).

4. **Deterministic Single-Core Multi-Protocol 3D Hard-Sphere Ensemble ($N = 128, 256$; 45 Packings, 44/45 Certified Collectively Jammed).**
   Across four protocols—O'Hern rapid athermal quench (`ohern`), Biased Random Organization (`bro015`), crystallinity-vetoed thermal annealing (`veto0`), and seeded partial-crystal annealing (`pcryst`)—run deterministically in a single process with explicit reporting of sample standard deviation (`sd`) and standard error of the mean (`SEM`):
   - **Intensive amorphous protocol separation ($f_{\text{cr7}} \le 0.01$ and certified collectively jammed):**
     - $N = 128$: `ohern` $= 0.63108 \pm 0.00084$ ($\text{sd} = 0.00253$, $n=9$) vs `veto0` $= 0.63646 \pm 0.00069$ ($\text{sd} = 0.00207$, $n=9$), giving $\Delta\phi = +0.00538 \pm 0.00109$ ($4.9\sigma$). (`bro015_128` $= 0.62901 \pm 0.00134$, $\text{sd} = 0.00328$, $n=6$.)
     - $N = 256$: `ohern` $= 0.63184 \pm 0.00150$ ($\text{sd} = 0.00397$, $n=7$) vs `veto0` $= 0.63921 \pm 0.00037$ ($\text{sd} = 0.00090$, $n=6$), giving $\Delta\phi = +0.00737 \pm 0.00154$ ($4.8\sigma$).
     - Cross-platform $10^{-14}$ coordinate-perturbation stress testing confirms that individual chaotic L-BFGS-B trajectories switch inherent-structure basins (explaining why tiny $n=4$ ensembles fluctuate across CPUs/BLAS builds), while the positive `veto0 - ohern` separation remains stable ($+0.00573 \pm 0.00124$ at $N=128$, $+0.00527 \pm 0.00163$ at $N=256$) and total collective jamming remains $44/45$ ($97.8\%$).
   - **Seeded defective partial crystals (`pcryst_256`):** Three certified collectively jammed packings at $f_{\text{cr7}} = 0.7383, 0.8750, 0.9453$ reach $\phi_J = 0.65789, 0.66442, 0.67349$, all obeying the ideal two-phase mixing upper bound $\phi_{\text{mix}}(f_{\text{cr7}})$ while remaining isostatic ($z_b = 6.008$).

## Claim

partial result

Specifically, we establish: (i) an algebraic 7-orientation FCC polycrystal that annihilates global $Q_1\text{--}Q_6$ while leaving global $Q_8 \approx 0.235$, $Q_{12} \approx 0.196$, and radial $T \to 1$ positive; (ii) the corrected contact-singularity asymptotic expansion of regularized $\tau$ including the contact-limit constant $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$ under explicit regularity assumptions on $h_{\text{nc}}$; (iii) a parameter-free $d$-dimensional Bernoulli–Markov Voronoi lune packing inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ (together with its conditional uncorrelated-bulk threshold $\Phi_{\text{BM}}(3) = 0.63946286$ under $g_{2,\text{nc}} \le 1$, which real jammed packings violate near contact); and (iv) certified finite-size ($N=128, 256$) multi-protocol density statistics with explicit spread and cross-platform stability checks under an intensive local crystallinity threshold. A thermodynamic-limit ($N \to \infty$) derivation of the amorphous jammed density supremum and a complete basin classification across all preparation protocols remain open.

## Which open part

Physics Commons problem PC-531 asks whether $\phi \approx 0.64$ for 3D frictionless hard spheres can be derived from a reproducible quantitative criterion for disorder and jamming, what partial crystalline order must be specified, and for which preparation protocols the same density emerges (connecting Torquato, Truskett & Debenedetti 2000; Jin & Yoshino 2021; Zaccone 2022; Song, Wang & Makse 2008; and Wilken et al. 2023). Our revised results address four narrower, concrete pieces of that problem:

1. **Precision on order-metric failure modes (Theorems 1 and 2):** Theorem 1 shows precisely what global Steinhardt invariants up to $\ell = 6$ miss (macroscopic 7-grain FCC polycrystals at $\phi \to \phi_{\text{fcc}}$) while distinguishing what higher-degree global invariants ($Q_8, Q_{12}$) and global radial order ($T$) still detect. Theorem 2 establishes the precise divergence and contact-jump asymptotics of Fourier-truncated and Gaussian-smoothed $\tau$ on jammed packings, showing why contact subtraction ($\tau_{\text{nc}}$) is needed for a finite pair-correlation metric and why fixed-$z$ regularized $\tau$ inverts density ordering along the isostatic J-line.
2. **Rigorous Voronoi-lune inequality linking contacts, short-range $g_{2,\text{nc}}$, and $\phi$ (Theorem 3A):** Replaces uncontrolled mean-field factorization in Voronoi-volume approaches with a rigorous $d$-dimensional packing inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ (exact on $[1, 2/\sqrt{3}]$ via the Bernoulli Lune Lemma), while clarifying that the uncorrelated-bulk reference value $0.63946286$ is conditional on $g_{2,\text{nc}} \le 1$ and does not bound real RCP packings because of the quasi-contact singularity.
3. **Quantitative context for EOS dependence in Zaccone's FCC-anchored relation (Section 3B):** Supplements the published critiques of Chen & Ni (`arXiv:2201.06129`), Charbonneau & Morse (`arXiv:2201.07629`), Blumenfeld (`arXiv:2201.10550`), and Kranz (`arXiv:2204.13901`) with 10-term virial Padé evaluations and exact isolated-vacancy FCC slopes at $z = 12$, while explicitly respecting the $z \le 6$ domain restriction of Song, Wang & Makse (2008) and the distinction between diluted crystals and random packings.
4. **Finite-size protocol separation and spread under intensive local disorder constraints (Part 4):** Shows that thermodynamic-limit amorphous criteria must be intensive ($f_{\text{cr7}} \le \delta$ rather than $N_{\text{cryst}} = 0$), quantifies finite-$N$ ensemble means and spreads across rapid-quench, BRO, crystallinity-vetoed annealing, and seeded partial-crystal protocols, and characterizes the cross-platform numerical sensitivity of chaotic soft-sphere minimization.

## Derivation

### 1. Proof of Theorem 1 (7-Orientation Null-$Q_1\text{--}Q_6$ FCC Polycrystal, Global $Q_8, Q_{12}$, and Radial $T$)

For unit bond vectors $\hat{\mathbf{r}}_b \in S^2$ and angular momentum $\ell \ge 1$, define global bond-averaged spherical harmonics $\bar{q}_{\ell m} = \frac{1}{N_b}\sum_{b=1}^{N_b} Y_{\ell m}(\hat{\mathbf{r}}_b)$ and rotationally invariant Steinhardt order parameters
$$Q_\ell = \sqrt{\frac{4\pi}{2\ell + 1}\sum_{m=-\ell}^{\ell} |\bar{q}_{\ell m}|^2}.$$
The 12 nearest-neighbor unit bond vectors of FCC, $\mathcal{B}_{\text{fcc}} = \frac{1}{\sqrt{2}}\{(\pm 1,\pm 1,0), (\pm 1,0,\pm 1), (0,\pm 1,\pm 1)\}$, carry full octahedral symmetry $O_h$. Inversion symmetry forces $Q_\ell^{\text{fcc}} = 0$ for all odd $\ell$, and cubic symmetry forces $Q_2^{\text{fcc}} = 0$. For $\ell = 4$ and $\ell = 6$, the $O_h$-invariant harmonic subspace is one-dimensional ($Q_4^{\text{fcc}} = 0.19094065$, $Q_6^{\text{fcc}} = 0.57452426$).

Let $R_0 \in SO(3)$ map a crystal-frame unit vector $\hat{\mathbf{u}} = (u_1, u_2, u_3) \in S^2$ to $\hat{\mathbf{e}}_z$, and form an equal-volume polycrystal of $M = 7$ macroscopic FCC grains of linear size $L_g \gg \sigma$ with orientations $R_k = R_z(2\pi k/7) R_0$ ($k = 0,\dots,6$). Averaging $\bar{q}_{\ell m}(R_k)$ over $k = 0,\dots,6$ multiplies the $m$-th component by $\frac{1}{7}\sum_{k=0}^6 e^{-2\pi i m k/7}$, which equals $1$ when $7 \mid m$ and $0$ otherwise. For every $\ell \le 6$, $|m| \le 6 < 7$, so all $m \neq 0$ components cancel identically, leaving only the zonal ($m=0$) coefficient:
$$\bar{q}_{\ell 0}(R_0) \propto \frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_\ell(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}).$$
Writing $t_i = u_i^2$, $e_1 = \sum t_i = 1$, $e_2 = t_1 t_2 + t_2 t_3 + t_3 t_1$, and $e_3 = t_1 t_2 t_3$:
- $\ell = 4$: $\frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_4(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}) = \frac{35}{48}(e_2 - \frac{1}{5}) = 0 \iff e_2 = \frac{1}{5}$ ($\sum u_i^4 = \frac{3}{5}$).
- $\ell = 6$: $\frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_6(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}) = -\frac{3003}{128}(e_3 - \frac{1}{11}e_2 + \frac{2}{231}) = 0 \implies e_3 = \frac{1}{55} - \frac{2}{231} = \frac{1}{105}$.

By Vieta's formulas, $t_1, t_2, t_3$ are the roots of $t^3 - t^2 + \frac{1}{5}t - \frac{1}{105} = 0$, whose discriminant $\Delta = \frac{32}{18375} > 0$ and alternating coefficients guarantee three real positive roots $(0.75038355, 0.17852201, 0.07109444)$. Hence $Q_1 = \dots = Q_6 = 0$ identically in the bulk limit $L_g/\sigma \to \infty$, while $\phi(L_g) = \phi_{\text{fcc}} - O(\sigma/L_g) \to \frac{\pi}{3\sqrt{2}} \approx 0.74048049$.

**Non-vanishing global invariants ($Q_8, Q_{12}$, and $T$):**
- For $\ell \ge 7$, both $m = 0$ and $m = \pm 7$ survive the 7-fold cyclic average, and $\hat{\mathbf{u}}$ does not annihilate the $\ell = 8, 10, 12$ cubic harmonics. Direct evaluation gives $Q_8 = 0.23482691$ (single FCC: $0.40391456$), $Q_{10} = 0.00450044$ (single FCC: $0.01285704$), and $Q_{12} = 0.19645177$ (single FCC: $0.60008302$), while odd $\ell = 7, 9, 11$ remain $0$ by inversion symmetry.
- Torquato, Truskett & Debenedetti (2000, Eq. 2) also defined the global radial translational order parameter
  $$T = \left|\frac{\sum_{i=1}^{N_C} (n_i - n_i^{\text{ideal}})}{\sum_{i=1}^{N_C} (n_i^{\text{FCC}} - n_i^{\text{ideal}})}\right|,$$
  with $N_C = 7$ spherical shells of width $\delta = 0.196\sigma$ around the first 7 FCC shell radii $r_i/\sigma \in \{1, \sqrt{2}, \sqrt{3}, 2, \sqrt{5}, \sqrt{6}, \sqrt{7}\}$ (denominator $\sum_{i=1}^7 (n_i^{\text{FCC}} - n_i^{\text{ideal}}) = 36.3918$ at $\phi = \phi_{\text{fcc}}$). Because radial pair distances are strictly rotation-invariant, every sphere in the interior of any rotated FCC grain at distance $> \sqrt{7}\sigma$ from a grain boundary has $n_i = n_i^{\text{FCC}}$ for all $i = 1,\dots,7$, whence $T = 1 - O(\sigma/L_g) \to 1$ for the 7-grain polycrystal (and indeed for any macroscopic FCC polycrystal, even an isotropic random-orientation polycrystal with $Q_\ell = 0$ for all $\ell \ge 1$). Therefore $Q_1=\dots=Q_6=0$ does not show that local metrics are necessary; it demonstrates that global $Q_1\text{--}Q_6$ alone are insufficient and are not equivalent to $T$. $\square$

---

### 2. Proof of Corrected Theorem 2 (Dirichlet-Kernel Derivation Including Finite Contact Limit $b$)

In $d = 3$ dimensions, the pair-correlation order metric of Torquato, Zhang & Stillinger (2015, *Phys. Rev. X* **5**, 021020, Sec. VII.C, Eqs. 80–81) is
$$\tau \equiv \frac{1}{\sigma^3}\int_{\mathbb{R}^3} [g_2(\mathbf{r}) - 1]^2\, d\mathbf{r} = \frac{1}{(2\pi)^3 \rho^2 \sigma^3}\int_{\mathbb{R}^3} [S(\mathbf{k}) - 1]^2\, d\mathbf{k}, \qquad \rho\sigma^3 = \frac{6\phi}{\pi}.$$
For an isotropic jammed monodisperse hard-sphere packing, decompose $h(x) = g_2(x\sigma) - 1$ ($x = r/\sigma$) into hard core, contact shell, and non-contact pairs:
$$h(x) = -\mathbf{1}_{[0,1)}(x) + \frac{z_{\text{eff}}}{24\phi}\delta(x - 1) + h_{\text{nc}}(x)\mathbf{1}_{(1,\infty)}(x).$$
Correspondingly, $S(q) - 1 = \Delta S_{\text{core}}(q) + \Delta S_{\text{con}}(q) + \Delta S_{\text{nc}}(q)$ ($q = k\sigma$), with
$$\Delta S_{\text{core}}(q) = -24\phi\frac{\sin q - q\cos q}{q^3}, \qquad \Delta S_{\text{con}}(q) = z_{\text{eff}}\frac{\sin q}{q}, \qquad \Delta S_{\text{nc}}(q) = \frac{24\phi}{q}\int_1^\infty x h_{\text{nc}}(x)\sin(qx)\,dx.$$

**Regularity assumptions on $h_{\text{nc}}$:**
1. *(Global integrability)* $x h_{\text{nc}}(x) \in L^1(1,\infty) \cap L^2(1,\infty)$, ensuring $\Delta S_{\text{nc}}(q)$ exists as a classical integral and $\tau_{\text{nc}} = \frac{4\pi}{3} + 4\pi\int_1^\infty x^2 h_{\text{nc}}(x)^2 dx < \infty$.
2. *(Near-contact singular + regular decomposition)* On $(1, 1+\delta)$ for some $\delta > 0$,
   $$h_{\text{nc}}(x) = c_\alpha (x - 1)^{-\alpha} + r(x), \qquad 0 < \alpha < \frac{1}{2}, \qquad b := \lim_{x \to 1^+} r(x) \in \mathbb{R}.$$
3. *(Contact regularity)*
   - **(R1 — Dini condition for $O(1)$ convergence):** $\int_1^{1+\delta} \frac{|r(x) - b|}{x - 1}\,dx < \infty$.
   - **(R2 — Hölder/BV regularity for resolving the $Q^{-(1-2\alpha)}$ tail):** $r(x) - b = O((x - 1)^\eta)$ as $x \to 1^+$ for some $\eta > 1 - 2\alpha$ (e.g., any $C^1$ regular term with $\eta = 1$, or a damped power-law factor $A(x-1)^{-\alpha}(e^{-\beta(x-1)} - 1)$ with $\eta = 1 - \alpha > 1 - 2\alpha$) and $x h_{\text{nc}}$ has bounded variation on $[1+\delta, \infty)$.

Now expand $\tau_{\text{trunc}}(K) = \frac{1}{72\phi^2}\int_0^Q q^2 [\Delta S_{\text{core}} + \Delta S_{\text{con}} + \Delta S_{\text{nc}}]^2 dq$ ($Q = K\sigma$) into four parts:

1. **Contact–contact ($\tau_{cc}$):** Exact for all $Q > 0$,
   $$\tau_{cc}(Q) = \frac{z_{\text{eff}}^2}{72\phi^2}\int_0^Q \sin^2 q\,dq = \frac{z_{\text{eff}}^2}{144\phi^2}\!\left(Q - \frac{\sin 2Q}{2}\right).$$

2. **Contact–core ($\tau_{c,\text{core}}$):** Using $\int_0^Q \sin q \sin(qx)\,dq = \frac{1}{2}\!\left[\frac{\sin(Q(1-x))}{1-x} - \frac{\sin(Q(1+x))}{1+x}\right]$,
   $$\tau_{c,\text{core}}(Q) = -\frac{z_{\text{eff}}}{3\phi}\int_0^1 x\left[\frac{\sin(Q(1-x))}{1-x} - \frac{\sin(Q(1+x))}{1+x}\right]dx = -\frac{\pi z_{\text{eff}}}{6\phi} + O(Q^{-1}),$$
   since $\int_0^1 \frac{\sin(Qu)}{u}\,du = \operatorname{Si}(Q) = \frac{\pi}{2} + O(Q^{-1})$ while the remaining integrals are $O(Q^{-1})$.

3. **Contact–non-contact ($\tau_{c,\text{nc}}$) — exact Dirichlet-kernel treatment of $b$:** Since $x h_{\text{nc}} \in L^1(1,\infty)$, Fubini's theorem holds for every finite $Q > 0$:
   $$\tau_{c,\text{nc}}(Q) = \frac{2}{72\phi^2}\int_0^Q q^2\left(z_{\text{eff}}\frac{\sin q}{q}\right)\left(\frac{24\phi}{q}\int_1^\infty x h_{\text{nc}}(x)\sin(qx)\,dx\right)dq = \frac{z_{\text{eff}}}{3\phi}\int_1^\infty x h_{\text{nc}}(x)\left[\frac{\sin(Q(x-1))}{x-1} - \frac{\sin(Q(x+1))}{x+1}\right]dx.$$
   The $(x+1)$ term satisfies $\frac{x|h_{\text{nc}}(x)|}{x+1} \le |h_{\text{nc}}(x)| \in L^1(1,\infty)$ and vanishes as $o(1)$ by the Riemann–Lebesgue lemma (and as $O(Q^{-(1-\alpha)})$ under R2). Splitting the $(x-1)$ integral at $1+\delta$:
   - On $[1+\delta, \infty)$, $\frac{x h_{\text{nc}}(x)}{x-1} \in L^1(1+\delta,\infty)$, so $\int_{1+\delta}^\infty \frac{x h_{\text{nc}}(x)}{x-1}\sin(Q(x-1))\,dx = o(1)$ by Riemann–Lebesgue (and $O(Q^{-1})$ under R2).
   - On $(1, 1+\delta)$, set $u = x - 1 \in (0,\delta)$ and decompose
     $$x h_{\text{nc}}(x) = (1+u)\left[c_\alpha u^{-\alpha} + r(1+u)\right] = c_\alpha u^{-\alpha} + b + w(u), \qquad w(u) := c_\alpha u^{1-\alpha} + u r(1+u) + [r(1+u) - b].$$
     Integrating each of the three pieces against $\frac{\sin(Qu)}{u}$ on $(0,\delta)$:
     - *Singular part:* $\int_0^\delta c_\alpha u^{-1-\alpha}\sin(Qu)\,du = c_\alpha Q^\alpha \left[\int_0^\infty t^{-1-\alpha}\sin t\,dt - \int_{Q\delta}^\infty t^{-1-\alpha}\sin t\,dt\right] = c_\alpha\frac{\Gamma(1-\alpha)\sin(\pi\alpha/2)}{\alpha}\,Q^\alpha + O(Q^{-1})$ (integration by parts shows the tail is $O((Q\delta)^{-1-\alpha})$, so multiplying by $Q^\alpha$ leaves **no** $O(1)$ constant!).
     - *Finite contact limit $b$:* $\int_0^\delta b\frac{\sin(Qu)}{u}\,du = b\,\operatorname{Si}(Q\delta) = \frac{\pi}{2}b + O(Q^{-1})$, which multiplied by $\frac{z_{\text{eff}}}{3\phi}$ gives the exact constant
       $$+\frac{\pi z_{\text{eff}} b}{6\phi} + O(Q^{-1}).$$
     - *Remainder $w(u)/u$:* Because $\alpha < 1$, $r$ is bounded near $1^+$, and R1 gives $\frac{r(1+u)-b}{u} \in L^1(0,\delta)$, we have $w(u)/u \in L^1(0,\delta)$, so $\int_0^\delta \frac{w(u)}{u}\sin(Qu)\,du = o(1)$ by Riemann–Lebesgue. Under R2, $w(u)/u = c_\alpha u^{-\alpha} + O(u^{\min(\eta-1, 0)})$, so the integral decays as $O(Q^{-\min(\eta, 1-\alpha)}) = o(Q^{-(1-2\alpha)})$.

   Combining $\tau_{c,\text{core}}$ and $\tau_{c,\text{nc}}$ yields the unified contact-jump constant $+\frac{\pi z_{\text{eff}}(b - 1)}{6\phi}$ (proportional to the midpoint average $\frac{h_{\text{reg}}(1^-) + h_{\text{reg}}(1^+)}{2} = \frac{-1 + b}{2}$ across the jump at $x=1$).

4. **Core + non-contact squared ($\tau_{\text{reg}}$):** Because $0 < \alpha < 1/2$, $h_{\text{core}} + h_{\text{nc}} \in L^2(\mathbb{R}^3)$, so by Parseval's theorem $\tau_{\text{reg}}(\infty) = \tau_{\text{nc}} < \infty$. Under R2, $\Delta S_{\text{core}}(q) + \Delta S_{\text{nc}}(q) = 24\phi c_\alpha \Gamma(1-\alpha) q^{-(2-\alpha)}\cos(q - \frac{\pi\alpha}{2}) + O(q^{-\min(2, 1+\eta)})$. Squaring and integrating $\frac{1}{72\phi^2}\int_Q^\infty q^2[\cdots]^2 dq$ gives the leading Parseval tail $-\frac{4 c_\alpha^2 \Gamma(1-\alpha)^2}{1-2\alpha} Q^{-(1-2\alpha)}$, while the singular–jump cross term is $O(Q^{-(1-\alpha)}) = o(Q^{-(1-2\alpha)})$ because $1 - \alpha > 1 - 2\alpha > 0$.

Adding terms (1)–(4) proves the corrected expansion of Theorem 2.

**Real-space Gaussian broadening ($\tau_{\text{Gauss}}(\epsilon)$):** Convolving $x^2 g_2(x)$ with $G_\epsilon(x) = \frac{1}{\sqrt{2\pi}\epsilon} e^{-x^2/(2\epsilon^2)}$ gives the contact-peak term $\frac{\sqrt{\pi}}{288\epsilon}\frac{z_{\text{eff}}^2}{\phi^2}$, a singular contact–non-contact cross term $C_G \epsilon^{-\alpha}$ with $C_G = \frac{\pi z_{\text{eff}} c_\alpha}{3\phi}\frac{2^{-\alpha}}{2\sqrt{\pi}}\Gamma(\frac{1-\alpha}{2})$, and—because $\int_{-\infty}^\infty G_1(t)\frac{1}{2}\operatorname{erfc}(\mp t/\sqrt{2})\,dt = \frac{1}{2}$—the exact same midpoint jump constant $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$! $\square$

---

### 3. Proof of Theorem 3A (Bernoulli–Markov Voronoi Lune Inequality) and Section 3B Notes

For any stationary (or finite periodic) $d$-dimensional hard-sphere packing ($d \ge 2$, diameter $\sigma = 2R$, volume fraction $\phi$), let $\ell(\hat{\mathbf{s}})$ be the distance along a uniformly random ray $\hat{\mathbf{s}} \in S^{d-1}$ from a typical sphere center $\mathbf{0}$ to the boundary of its Voronoi cell $V(\mathbf{0})$. Since $\ell(\hat{\mathbf{s}}) \ge R$ everywhere and $\mathbb{E}[\operatorname{Vol}(V(\mathbf{0}))] = v_d R^d/\phi$,
$$\frac{1}{\phi} = \mathbb{E}\!\left[\left(\frac{\ell(\hat{\mathbf{s}})}{R}\right)^d\right] = 1 + d\int_1^\infty u^{d-1} P_>(u)\,du, \qquad P_>(u) := \mathbb{P}(\ell(\hat{\mathbf{s}}) > uR) = \mathbb{P}(N(\Omega_d(u)) = 0),$$
where $\Omega_d(u) := B_d(uR\hat{\mathbf{s}}, uR) \setminus B_d(\mathbf{0}, 2R)$ is the open Voronoi-exclusion lune.

**Bernoulli Lune Lemma:** Writing $\hat{\mathbf{s}} = \hat{\mathbf{e}}_1$, the boundary spheres $|\mathbf{x}| = 2R$ and $|\mathbf{x} - uR\hat{\mathbf{e}}_1| = uR$ intersect on the $(d-2)$-sphere $\{x_1 = 2R/u,\; |\mathbf{y}| = 2R\sqrt{1 - u^{-2}}\}$ of diameter $2\sigma\sqrt{1 - u^{-2}}$. For $1 \le u \le \sqrt{2}$, $uR \le 2R/u$, so $\Omega_d(u)$ lies inside the cap $\{x_1 \ge 2R/u\}$ of $B_d(uR\hat{\mathbf{e}}_1, uR)$ and has Euclidean diameter $2\sigma\sqrt{1 - u^{-2}}$. On $u \in [1, 2/\sqrt{3}]$, $\operatorname{diam}(\Omega_d(u)) \le \sigma$, so non-overlap guarantees $N(\Omega_d(u)) \in \{0, 1\}$ almost surely, making $P_>(u) = 1 - \mathbb{E}[N(\Omega_d(u))]$ an exact identity on $[1, 2/\sqrt{3}]$. For all $u \ge 1$, Markov's inequality gives $P_>(u) \ge \max(0, 1 - \mathbb{E}[N(\Omega_d(u))])$, with Campbell–Slivnyak expectation
$$\mathbb{E}[N(\Omega_d(u))] = z_{\text{eff}} f_{\text{cap},d}(u^{-1}) + d 2^d \phi\int_1^u x^{d-1} f_{\text{cap},d}(x/u)\,g_{2,\text{nc}}(x\sigma)\,dx, \qquad f_{\text{cap},d}(c) = \frac{1}{2} I_{1-c^2}\!\left(\frac{d-1}{2}, \frac{1}{2}\right).$$
Substituting into $\frac{1}{\phi} = 1 + d\int_1^\infty u^{d-1} P_>(u)\,du$ proves the unconditional inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$.

- **Contacts-only closed forms ($g_{2,\text{nc}} = 0$ on $(1, u_*]$):** In $d=2$, $f_{\text{cap},2}(c) = \frac{\arccos c}{\pi}$ gives $\phi \le \frac{\pi}{z\tan(\pi/z)}$ (attaining $\frac{\pi}{2\sqrt{3}} = 0.906900$ at $z=6$ with zero slack, since $u_* = 2/\sqrt{3}$ hits the Lemma boundary). In $d=3$, $f_{\text{cap},3}(c) = \frac{1-c}{2}$ gives $u_* = \frac{z}{z-2}$ and $\phi \le \frac{(z-2)^2}{z(z-1)}$ ($\frac{25}{33} = 0.757576$ at $z=12$, within $2.31\%$ of $\phi_{\text{fcc}}$).
- **Conditional uncorrelated-bulk threshold $\Phi_{\text{BM}}(d)$:** If—and only if—one additionally assumes $g_{2,\text{nc}}(x\sigma) \le 1$ on $(1, u_*]$, the bulk term is bounded above by $\phi v_{\text{lune},d}(u)$ (in $d=3$, $v_{\text{lune},3}(u) = u^3 - 4 + 3/u$), yielding the unique self-consistent root $\Phi_{\text{BM}}(3) = 0.63946286$ ($u_* = 1.296118$) at $z = 6$. Because Theorem 2's near-contact singularity gives $g_{2,\text{nc}}(x\sigma) \sim c_\alpha(x-1)^{-\alpha} \to +\infty$ as $x \to 1^+$, real jammed packings have $\mathbb{E}[N_{\text{nc}}(\Omega_3(u))] > \phi v_{\text{lune},3}(u)$ near contact, raising the true valid bound $\Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ to $\approx 0.663\text{--}0.670$ on real amorphous $N=256$ packings. Thus $0.63946286$ is a **conditional reference threshold**, not a bound on random close packing.
- **Comparison with Song, Wang & Makse (`arXiv:0808.2186`, Eqs. 38–41):** SWM factorize $P_>(c) = P_B(c) P_C(c)$ with phenomenological contact exclusion $P_C(c) = \exp(-\frac{\sqrt{3}}{2} z (1 - 1/c))$. At $c \to 1^+$, SWM's slope $-\frac{\sqrt{3}}{2} z$ ($-5.1962$ at $z=6$) is actually $\sqrt{3} \approx 1.7321\times$ **steeper** than the exact Bernoulli Lune Lemma slope $-\frac{1}{2} z$ ($-3.0000$ at $z=6$) because of SWM's approximate surface-density factor $\frac{\sqrt{3}}{2}$ in Eq. (38)–(39) of `arXiv:0808.2186`. Moreover, SWM (`arXiv:0808.2196` Sec. 4.1, Eqs. 12–13) explicitly restrict their geometrical coordination number to $Z(\mu) \le z \le 6$ (and themselves noted the $z=12$ FCC discrepancy in `arXiv:0808.2186`, p. 17).

**Section 3B (Zaccone 2022 EOS sensitivity and crystal rigidity checks):**
In Zaccone (2022), $\frac{\phi g(\phi)}{\phi_{\text{fcc}} g(\phi_{\text{fcc}})} = \frac{z}{12}$ gives slope $\frac{d\phi}{dz}\big|_{12} = \frac{1}{12[\phi_{\text{fcc}}^{-1} + (\ln g)'(\phi_{\text{fcc}})]}$, which equals $0.008845$ for PY-virial ($(1-\phi)^{-2}$) and $0.006878$ for Carnahan–Starling ($(1-\phi)^{-3}$). Using Clisby & McCoy's (2006) $B_2\dots B_{10}$ virial Padé approximants raises the predicted $z=6$ root monotonically ($0.675344\text{--}0.693446$). Along isolated-vacancy FCC crystals ($\phi(z) = \frac{12}{24-z}\phi_{\text{fcc}}$, certified strictly jammed in first-order LP rigidity for $k=1,3,5,7$ vacancies in FCC($32$)), $\frac{d\phi}{dz}\big|_{12} = \frac{\phi_{\text{fcc}}}{12} = 0.061707$ ($6.98\times$ PY, $8.97\times$ CS). Following Donev et al. (2004) and Torquato & Stillinger (2007), we also verify on crystal subpackings that: (i) unreinforced tunneled FCC ($6\times 6\times 3$, $N=72$, $z=7$, $\phi = \frac{2}{3}\phi_{\text{fcc}} = 0.493654$) fails first-order collective jamming (rank $211/213$), while reinforcing one honeycomb layer with a triangular layer (`3x3x6` $N=39$, `3x3x9` $N=57$) restores strict jamming (confirming Torquato & Stillinger 2007, Sec. III.D); and (ii) $L1_2$ (3/4-FCC, $N=24$, $z=8$, $\phi = \pi/2^{5/2} = 0.555360$) admits a strictly compressive isotropic self-stress while having first-order rank $63/69$, consistent with second-order / prestress-stable jamming (Torquato & Stillinger 2007, Sec. II).

---

### 4. Real 3D Monodisperse Hard-Sphere Multi-Protocol Methodology

All 45 configurations ($N = 128, 256$ in periodic unit cubes $L=1$) are generated sequentially in a single process with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, fixed per-seed `np.random.default_rng(seed)`, and lexicographically sorted neighbor pair lists (`np.lexsort`) to guarantee bit-for-bit same-machine reproducibility. Four protocols are run:
1. **`ohern`:** O'Hern et al. (2003) $T=\infty \to T=0$ harmonic soft-sphere quench via FIRE + L-BFGS-B and secant bracketing with avalanche recovery to target energy $U/N \in [10^{-12}, 2\times 10^{-10}]$ and force balance $\|\nabla U\|_\infty < 10^{-9}$.
2. **`bro015`:** Biased Random Organization (Wilken et al. 2023) with kick scale $\epsilon = 0.015$, bisecting to the absorbing threshold followed by secant quench to jamming.
3. **`veto0`:** Overdamped Langevin thermal compression ($T_{\text{eff}} = 6\times 10^{-4}$, $6500$ steps from $\phi = 0.56 \to 0.69$) with a periodic local crystallinity veto rewinding whenever $f_{\text{cr7}} > 0$, followed by secant quench.
4. **`pcryst`:** Seeded partial-crystal annealing embedding compact FCC seeds ($n_{\text{seed}} \in \{95, 110, 115\}$) in a disordered matrix at $\phi_0 = 0.54$, briefly annealing, and quenching to jamming.

Each packing is certified for collective jamming by iteratively removing rattlers via Farkas-Lemma LP hemisphere tests and checking the lowest eigenvalues of the $3N_b \times 3N_b$ harmonic Hessian ($|\lambda_{1..3}| < 10^{-6}$ and $\lambda_4 > 10^{-6}$). Local order is measured by global $Q_6$, Lechner–Dellago (2008) $\langle\bar{q}_6\rangle$, Voronoi-area-weighted $q_6^{\text{Vor}}$ (Mickel et al. 2013; Kapfer et al. 2012), and the coherent crystalline fraction $f_{\text{cr7}}$ (fraction of spheres with $\ge 7$ of 12 nearest neighbors satisfying $\operatorname{Re}(\hat{\mathbf{q}}_6(i)\cdot\hat{\mathbf{q}}_6^*(j)) > 0.7$). Because any finite local fluctuation probability $p_0 > 0$ drives the extensive event $N_{\text{cryst}} = 0$ to probability $(1 - p_0)^N \to 0$ as $N \to \infty$, we enforce the intensive threshold $f_{\text{cr7}} \le 0.01$.

## Verification

The self-contained verification script `verify.py` uses **only** the Python 3 standard library, `numpy`, and `scipy` (no network access, deterministic single-process execution). Running it **twice** on a single CPU core via
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 taskset -c 0 python3 -W error /workspace/submission/PC-000531/verify.py`
exited with **code 0**, zero warnings, in **192.4s** (Run 1) and **200.5s** (Run 2) — well under the 5-minute single-core limit — with **bit-for-bit identical output** (zero diff outside the two wall-clock timing lines). An auxiliary $10^{-14}$ coordinate-perturbation stress test simulating cross-platform BLAS/CPU floating-point drift also exited with code 0 (44/45 jammed, $N=128$ `veto0 - ohern` $= +0.00573 \pm 0.00124$ [$4.6\sigma$], $N=256$ `veto0 - ohern` $= +0.00527 \pm 0.00163$ [$3.2\sigma$], single-packing $\tau_{\text{Gauss}}/\tau_{\text{asym}} = 1.0669 \pm 0.0047$, $r = 0.8066$).

Complete verbatim output of `verify.py` (Run 1):

```text
==============================================================================
PART 1: THEOREM 1 — 7-ORIENTATION NULL-Q1..Q6 FCC POLYCRYSTAL & HIGHER ORDER
==============================================================================
Single FCC crystal: phi_fcc = 0.74048049, Q4 = 0.19094065, Q6 = 0.57452426
45-deg z-rotation pair overlap <q6(0), q6(Rz(pi/4))>/||q6||^2 = -0.7500000000 (exact -3/4)
5-cube icosahedral compound: Q4 = 1.949e-16, Q6 = 0.33684471
Cubic roots (t1, t2, t3) = (0.75038355, 0.17852201, 0.07109444)
Unit axis u = (0.86624682, 0.42251865, 0.26663540)
Vieta checks: sum(u_i^2)=1.000000000000, sum(u_i^4)=0.600000000000 (3/5), prod(u_i^2)=0.009523809524 (1/105)
7-orientation FCC polycrystal global Steinhardt invariants Q_1 .. Q_12:
  l= 1: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 2: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 3: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 4: Q_l(7-grain) =   0.00000000  (single FCC: 0.19094065)
  l= 5: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 6: Q_l(7-grain) =   0.00000000  (single FCC: 0.57452426)
  l= 7: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 8: Q_l(7-grain) =   0.23482691  (single FCC: 0.40391456)
  l= 9: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l=10: Q_l(7-grain) =   0.00450044  (single FCC: 0.01285704)
  l=11: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l=12: Q_l(7-grain) =   0.19645177  (single FCC: 0.60008302)
Torquato et al. (2000) radial order T on 7-grain FCC (N_C=7, delta=0.196):
  Shell denominator sum(n_FCC - n_ideal) = 36.3918; interior T = 1.0000 (T = 1 - O(sigma/L_g) -> 1)
  Conclusion: Q_1..Q_6 vanish while global Q_8=0.2348, Q_12=0.1965, T -> 1 remain > 0.

==============================================================================
PART 2: THEOREM 2 — CORRECTED ASYMPTOTICS OF TAU(K) WITH NONZERO CONTACT PART b
==============================================================================

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+0.00)*exp(-4.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 10.12802388 | +pi*z*b/(6*phi) = +0.00000000 | combined pi*z*(b-1)/(6*phi) = -4.90873852
  K= 100.0: total=   79.2259 vs corr=   79.8841 (err=-0.6581, uncorr_err=-0.6581) | cn_const_est=-0.2553 (exact +0.0000)
  K= 400.0: total=  275.3334 vs corr=  275.6262 (err=-0.2928, uncorr_err=-0.2928) | cn_const_est=-0.1222 (exact +0.0000)
  K=1600.0: total= 1030.6296 vs corr= 1030.7614 (err=-0.1319, uncorr_err=-0.1319) | cn_const_est=-0.0560 (exact +0.0000)
  K=6400.0: total= 4000.2022 vs corr= 4000.2633 (err=-0.0611, uncorr_err=-0.0611) | cn_const_est=-0.0273 (exact +0.0000)
  Decay ratio |err(1600)/err(6400)| = 2.159 (asymptotic 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+1.00)*exp(-4.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 16.71637153 | +pi*z*b/(6*phi) = +4.90873852 | combined pi*z*(b-1)/(6*phi) = +0.00000000
  K= 100.0: total=   90.1128 vs corr=   91.3811 (err=-1.2683, uncorr_err=+3.6404) | cn_const_est=+4.5525 (exact +4.9087)
  K= 400.0: total=  286.6078 vs corr=  287.1233 (err=-0.5155, uncorr_err=+4.3932) | cn_const_est=+4.7648 (exact +4.9087)
  K=1600.0: total= 1042.0378 vs corr= 1042.2585 (err=-0.2208, uncorr_err=+4.6880) | cn_const_est=+4.8472 (exact +4.9087)
  K=6400.0: total= 4011.6623 vs corr= 4011.7604 (err=-0.0981, uncorr_err=+4.8106) | cn_const_est=+4.8798 (exact +4.9087)
  Decay ratio |err(1600)/err(6400)| = 2.250 (asymptotic 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (-0.50)*exp(-3.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 8.32652107 | +pi*z*b/(6*phi) = -2.45436926 | combined pi*z*(b-1)/(6*phi) = -7.36310778
  K= 100.0: total=   75.2289 vs corr=   75.6282 (err=-0.3992, uncorr_err=-2.8536) | cn_const_est=-2.6748 (exact -2.4544)
  K= 400.0: total=  271.1775 vs corr=  271.3704 (err=-0.1929, uncorr_err=-2.6473) | cn_const_est=-2.5696 (exact -2.4544)
  K=1600.0: total= 1026.4153 vs corr= 1026.5056 (err=-0.0903, uncorr_err=-2.5447) | cn_const_est=-2.5086 (exact -2.4544)
  K=6400.0: total= 3995.9641 vs corr= 3996.0074 (err=-0.0433, uncorr_err=-2.4977) | cn_const_est=-2.4812 (exact -2.4544)
  Decay ratio |err(1600)/err(6400)| = 2.086 (asymptotic 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+2.00)*exp(-5.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 24.65784418 | +pi*z*b/(6*phi) = +9.81747704 | combined pi*z*(b-1)/(6*phi) = +4.90873852
  K= 100.0: total=  102.2083 vs corr=  104.2314 (err=-2.0230, uncorr_err=+7.7945) | cn_const_est=+9.2983 (exact +9.8175)
  K= 400.0: total=  299.1994 vs corr=  299.9735 (err=-0.7741, uncorr_err=+9.0433) | cn_const_est=+9.6362 (exact +9.8175)
  K=1600.0: total= 1054.7902 vs corr= 1055.1087 (err=-0.3186, uncorr_err=+9.4989) | cn_const_est=+9.7464 (exact +9.8175)
  K=6400.0: total= 4024.4733 vs corr= 4024.6106 (err=-0.1373, uncorr_err=+9.6801) | cn_const_est=+9.7860 (exact +9.8175)
  Decay ratio |err(1600)/err(6400)| = 2.319 (asymptotic 4^(1-alpha) = 2.257)

Gaussian real-space cross-term verification (singular coeff C_G = 2.227871):
  b=+0.0, eps=0.0100: num=  +9.7040, pred=  +9.9941 (err=-0.2901)
  b=+0.0, eps=0.0020: num= +23.9032, pred= +24.0466 (err=-0.1434)
  b=+0.0, eps=0.0005: num= +46.3048, pred= +46.4001 (err=-0.0953)
  b=+1.0, eps=0.0100: num= +14.4509, pred= +14.9029 (err=-0.4520)
  b=+1.0, eps=0.0020: num= +28.7788, pred= +28.9553 (err=-0.1765)
  b=+1.0, eps=0.0005: num= +51.2052, pred= +51.3088 (err=-0.1036)

Analytic fixed-z isostatic J-line inversion check (z=6, phi=0.64 vs phi=0.66, both b=0 and b=1):
  [b=0] K= 10.0: tau(0.64)=  10.3708 > tau(0.66)=  10.0086 (ratio=1.0362, lim=1.0635)
  [b=0] K= 20.0: tau(0.64)=  20.1595 > tau(0.66)=  19.3534 (ratio=1.0417, lim=1.0635)
  [b=0] K= 50.0: tau(0.64)=  43.7885 > tau(0.66)=  41.7481 (ratio=1.0489, lim=1.0635)
  [b=0] K=100.0: tau(0.64)=  79.2260 > tau(0.66)=  75.2300 (ratio=1.0531, lim=1.0635)
  [b=1] K= 10.0: tau(0.64)=  18.1978 > tau(0.66)=  17.7178 (ratio=1.0271, lim=1.0635)
  [b=1] K= 20.0: tau(0.64)=  29.6586 > tau(0.66)=  28.7166 (ratio=1.0328, lim=1.0635)
  [b=1] K= 50.0: tau(0.64)=  54.2435 > tau(0.66)=  52.0608 (ratio=1.0419, lim=1.0635)
  [b=1] K=100.0: tau(0.64)=  90.1129 > tau(0.66)=  85.9712 (ratio=1.0482, lim=1.0635)

==============================================================================
PART 3A: THEOREM 3A — d-DIMENSIONAL BERNOULLI-MARKOV VORONOI LUNE BOUNDS
==============================================================================
Exact d=3 contacts-only rational bound phi <= (z-2)^2 / (z*(z-1)):
  z= 4: u*=2.0000, phi <=    1/3 = 0.333333
  z= 6: u*=1.5000, phi <=   8/15 = 0.533333
  z= 7: u*=1.4000, phi <=  25/42 = 0.595238
  z= 8: u*=1.3333, phi <=   9/14 = 0.642857
  z=10: u*=1.2500, phi <=  32/45 = 0.711111
  z=12: u*=1.2000, phi <=  25/33 = 0.757576

Contacts-only bound on optimal close-packed lattices (2nd shell at sqrt(2) > u*):
  d= 2 A2 (hex)  (z=  6): u*=1.154701 < sqrt(2) | phi_exact=0.906900 <= Phi_0=0.906900 (ratio=1.0000)
  d= 3 FCC/HCP   (z= 12): u*=1.200000 < sqrt(2) | phi_exact=0.740480 <= Phi_0=0.757576 (ratio=1.0231)
  d= 4 D4        (z= 24): u*=1.207622 < sqrt(2) | phi_exact=0.616850 <= Phi_0=0.632749 (ratio=1.0258)
  d= 8 E8        (z=240): u*=1.236745 < sqrt(2) | phi_exact=0.253670 <= Phi_0=0.265002 (ratio=1.0447)

Conditional isostatic (z=2d) uncorrelated-bulk threshold Phi_BM(d) [holds ONLY if g2_nc <= 1 on (1, u*]]:
    d  z=2d      Phi_BM(d)   2^d*Phi_BM        u_*
    2     4     0.84758064      3.39032   1.225039
    3     6     0.63946286      5.11570   1.296118
    4     8     0.45295170      7.24723   1.343422
    5    10     0.30853626      9.87316   1.378426
    6    12     0.20507491     13.12479   1.405343
    8    16     0.08728247     22.34431   1.442778
   10    20     0.03671657     37.59777   1.465209
   12    24     0.01569869     64.30182   1.477400
   16    32     0.00315754    206.93230   1.482933
   20    40     0.00071520    749.94530   1.477036
  NOTE: Because Theorem 2's quasi-contact singularity gives g2_nc(x) -> +inf as x -> 1+,
  real jammed packings violate g2_nc <= 1 near contact; 0.63946286 is NOT a bound on RCP.
  SWM (2008, arXiv:0808.2186 Eq. 41) contact slope at u->1+: (sqrt(3)/2)*z = 5.1962
  vs exact Bernoulli Lune Lemma slope (1/2)*z = 3.0000 (SWM is sqrt(3)=1.7321x steeper).

==============================================================================
PART 3B: SUPPLEMENTARY QUANTITATIVE AUDIT OF ZACCONE (2022) & CRYSTAL RIGIDITY
==============================================================================
Zaccone (2022) eq. phi*g(phi)/(phi_fcc*g(phi_fcc)) = 6/12 across 3D fluid EOS hierarchy:
  PY virial (Zaccone 2022)  : g(0.494)=4.8704 | phi_RCP = 0.658963
  Pade [4/4] (B2..B10)      : g(0.494)=5.8192 | phi_RCP = 0.675344
  Carnahan-Starling         : g(0.494)=5.8122 | phi_RCP = 0.677377
  PY compressibility        : g(0.494)=6.2832 | phi_RCP = 0.680860
  Pade [5/3] (B2..B10)      : g(0.494)=5.8285 | phi_RCP = 0.687440
  Pade [3/5] (B2..B10)      : g(0.494)=5.8296 | phi_RCP = 0.693446

Slope d(phi)/dz at Zaccone's FCC anchor z=12: isolated-vacancy FCC = 0.061707 vs Zaccone-PY = 0.008845 (ratio 6.98x), Zaccone-CS = 0.006878 (ratio 8.97x)
Note: Chen & Ni (arXiv:2201.06129) already noted EOS dependence & SC z=6 crystal (phi_SC=0.523599);
diluted crystals are NOT random packings, and Song-Wang-Makse (2008, arXiv:0808.2196 Sec. 4.1)
explicitly restrict their geometrical coordination number to z <= 6 (excluding z > 6 crystals).

Farkas-Lemma LP + SVD first-order rigidity checks on crystal subpackings (cf. Torquato & Stillinger 2007):
  FCC (N=32)                 : phi=0.740480, z=12.0000, strict_1st=True
  FCC(32)-1 isolated vac     : phi=0.717340, z=11.6129, strict_1st=True (Zaccone-PY=0.7370, diff=+0.0196)
  FCC(32)-3 isolated vac     : phi=0.671060, z=10.7586, strict_1st=True (Zaccone-PY=0.7287, diff=+0.0576)
  FCC(32)-5 isolated vac     : phi=0.624780, z=9.7778, strict_1st=True (Zaccone-PY=0.7180, diff=+0.0933)
  FCC(32)-7 isolated vac     : phi=0.578500, z=8.6400, strict_1st=True (Zaccone-PY=0.7038, diff=+0.1253)
  Unreinf tunneled 6x6x3 (N=72): phi=0.493654, z=7.0000, coll_1st=False (211/213), strict_1st=False
  Reinf tunneled 3x3x6   (N=39): phi=0.534791, z=8.0000, coll_1st=True (114/114), strict_1st=True
  Reinf tunneled 3x3x9   (N=57): phi=0.521079, z=7.6842, coll_1st=True (168/168), strict_1st=True
  Simple Cubic (N=8)         : phi=0.523599, z=6.0000, coll_1st=False (rank 12/21)
  L1_2 3/4-FCC (N=24)        : phi=0.555360, z=8.0000, rank_coll=63/69, strict_stress=True (2nd-order/prestress-stable per T&S 2007)

==============================================================================
PART 4: DETERMINISTIC 3D HARD-SPHERE MULTI-PROTOCOL ENSEMBLE (SINGLE-CORE)
==============================================================================
Generating & certifying 45 3D monodisperse hard-sphere packings (1 process, deterministic)...
Finished 45 packings in 190.2s!

Tag            N   nJam    phi_J      sd     sem    z_b    f_r     Q6  q6_bar  q6_Vor   f_cr7  f<=1%
----------------------------------------------------------------------------------------------------
ohern_128    128  9/10   0.63108 0.00253 0.00084  5.977 0.0200 0.0891  0.1750  0.4098  0.0000  9/9  
bro015_128   128  6/6    0.62901 0.00328 0.00134  5.984 0.0104 0.0908  0.1730  0.4080  0.0000  6/6  
veto0_128    128 10/10   0.63704 0.00267 0.00085  5.975 0.0172 0.1108  0.1857  0.4119  0.0063  9/10 
ohern_256    256  8/8    0.63292 0.00477 0.00169  5.996 0.0166 0.0721  0.1799  0.4045  0.0083  7/8  
veto0_256    256  8/8    0.63948 0.00094 0.00033  6.008 0.0142 0.0758  0.1890  0.4131  0.0044  6/8  
pcryst_256   256  3/3    0.66527 0.00783 0.00452  6.008 0.0352 0.4422  0.4537  0.5024  0.8529  0/3  

Total certified collectively jammed: 44/45 (97.8%)

Intensive amorphous criterion (jammed=True AND f_cryst_7 <= 0.01) protocol separation (mean +- SEM, [sd]):
  N=128: ohern=0.63108+-0.00084 [sd=0.00253, n=9] vs veto0=0.63646+-0.00069 [sd=0.00207, n=9] | dphi=+0.00538+-0.00109 (4.9 sigma)
  N=256: ohern=0.63184+-0.00150 [sd=0.00397, n=7] vs veto0=0.63921+-0.00037 [sd=0.00090, n=6] | dphi=+0.00737+-0.00154 (4.8 sigma)

N=256 certified collectively jammed density envelope vs local crystallinity (n=19):
  f_cr7 <= 0.00 (n=11): phi_J in [0.62926 (ohern_256), 0.64026 (veto0_256, f_cr7=0.0000, q6_bar=0.1848, q6_Vor=0.4158)]
  f_cr7 <= 0.01 (n=13): phi_J in [0.62710 (ohern_256), 0.64026 (veto0_256, f_cr7=0.0000, q6_bar=0.1848, q6_Vor=0.4158)]
  f_cr7 <= 0.05 (n=15): phi_J in [0.62710 (ohern_256), 0.64071 (veto0_256, f_cr7=0.0117, q6_bar=0.1923, q6_Vor=0.4122)]
  f_cr7 <= 0.30 (n=16): phi_J in [0.62710 (ohern_256), 0.64071 (veto0_256, f_cr7=0.0117, q6_bar=0.1923, q6_Vor=0.4122)]
  f_cr7 <= 0.95 (n=19): phi_J in [0.62710 (ohern_256), 0.67349 (pcryst_256, f_cr7=0.9453, q6_bar=0.4929, q6_Vor=0.5197)]
  f_cr7 <= 1.00 (n=19): phi_J in [0.62710 (ohern_256), 0.67349 (pcryst_256, f_cr7=0.9453, q6_bar=0.4929, q6_Vor=0.5197)]

Seeded partially crystalline N=256 packings vs two-phase mixing bound (phi_am=0.63921, phi_fcc=0.74048):
  seed=56003: phi_J=0.65789 <= phi_mix=0.71100 | z_b=6.008 f_r=0.0273 | Q6=0.4012 q6_bar=0.4167 q6_Vor=0.4884 f_cr7=0.7383
  seed=56004: phi_J=0.66442 <= phi_mix=0.72610 | z_b=6.008 f_r=0.0469 | Q6=0.4389 q6_bar=0.4514 q6_Vor=0.4990 f_cr7=0.8750
  seed=61003: phi_J=0.67349 <= phi_mix=0.73412 | z_b=6.008 f_r=0.0312 | Q6=0.4865 q6_bar=0.4929 q6_Vor=0.5197 f_cr7=0.9453

Real-packing Theorem 2 check (N=256, amorphous f_cr7 <= 0.01: ohern n=7, veto0 n=6):
  Single-packing contact-peak scaling at eps=0.0005 across all n=13 amorphous packings:
    Pearson corr(tau_Gauss, sqrt(pi)/(288*eps)*(z_eff/phi)^2) = 0.7652
    Mean ratio tau_Gauss / tau_asym = 1.0643 +- 0.0044 [sd=0.0160]
    Mean subleading excess (tau_Gauss - tau_asym) = +68.20 +- 4.35 [sd=15.70]
  Ensemble-averaged per-packing tau_Gauss(eps) comparison (ohern vs veto0, mean +- SEM [sd]):
    eps=0.0500: oh=   17.47+- 0.13 [sd= 0.35] | vt=   18.09+- 0.13 [sd= 0.32] | diff=  -0.62+- 0.18 (-3.36 sigma)
    eps=0.0100: oh=   72.05+- 0.26 [sd= 0.68] | vt=   71.70+- 0.25 [sd= 0.61] | diff=  +0.35+- 0.36 (+0.98 sigma)
    eps=0.0020: oh=  307.01+- 0.91 [sd= 2.40] | vt=  299.53+- 1.29 [sd= 3.15] | diff=  +7.47+- 1.57 (+4.75 sigma)
    eps=0.0005: oh= 1145.05+- 5.26 [sd=13.92] | vt= 1119.69+- 4.47 [sd=10.95] | diff= +25.36+- 6.91 (+3.67 sigma)

Real-packing Theorem 3A check: Bernoulli-Markov Voronoi lune bound on N=256 packings:
  ohern_256   (seed=72100): phi_J=0.62710 <= Phi_BM=0.66265 (slack=+0.03555) | bernErr=0.0018, rayErr=0.0007, f_cr7=0.0078, tau_nc=11.534
  ohern_256   (seed=72101): phi_J=0.62932 <= Phi_BM=0.66445 (slack=+0.03513) | bernErr=0.0024, rayErr=0.0004, f_cr7=0.0000, tau_nc=12.250
  veto0_256   (seed=72200): phi_J=0.63994 <= Phi_BM=0.66929 (slack=+0.02935) | bernErr=0.0018, rayErr=0.0006, f_cr7=0.0039, tau_nc=12.655
  veto0_256   (seed=72201): phi_J=0.64071 <= Phi_BM=0.66965 (slack=+0.02893) | bernErr=0.0010, rayErr=0.0006, f_cr7=0.0117, tau_nc=13.120
  pcryst_256  (seed=56003): phi_J=0.65789 <= Phi_BM=0.68808 (slack=+0.03019) | bernErr=0.0016, rayErr=0.0001, f_cr7=0.7383, tau_nc=38.967
  pcryst_256  (seed=56004): phi_J=0.66442 <= Phi_BM=0.69118 (slack=+0.02676) | bernErr=0.0014, rayErr=0.0000, f_cr7=0.8750, tau_nc=42.886
  pcryst_256  (seed=61003): phi_J=0.67349 <= Phi_BM=0.69714 (slack=+0.02365) | bernErr=0.0016, rayErr=0.0003, f_cr7=0.9453, tau_nc=56.128

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 192.4s!
==============================================================================
```

## Sources

Every source below was downloaded as a full PDF and opened directly during this revision:

1. S. Torquato, T. M. Truskett, and P. G. Debenedetti, *"Is Random Close Packing of Spheres Well Defined?"*, *Phys. Rev. Lett.* **84**, 2064–2067 (2000). arXiv: [cond-mat/0003416](https://arxiv.org/pdf/cond-mat/0003416).
2. Y. Jin and H. Yoshino, *"A jamming plane of sphere packings"*, *Proc. Natl. Acad. Sci. USA* **118**, e2021794118 (2021). arXiv: [2003.10814](https://arxiv.org/pdf/2003.10814).
3. A. Zaccone, *"Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$"*, *Phys. Rev. Lett.* **128**, 028002 (2022). arXiv: [2201.04541](https://arxiv.org/pdf/2201.04541). (Subsequent Erratum *Phys. Rev. Lett.* **129**, 039901(E) (2022) discussed in Chen & Ni, `arXiv:2201.06129v4` Addendum.)
4. D. Chen and R. Ni, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022, v4 with Addendum). arXiv: [2201.06129](https://arxiv.org/pdf/2201.06129).
5. P. Charbonneau and P. K. Morse, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022). arXiv: [2201.07629](https://arxiv.org/pdf/2201.07629).
6. R. Blumenfeld, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022). arXiv: [2201.10550](https://arxiv.org/pdf/2201.10550).
7. W. T. Kranz, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022). arXiv: [2204.13901](https://arxiv.org/pdf/2204.13901).
8. C. Song, P. Wang, Y. Jin, and H. A. Makse, *"Jamming I: A volume function for jammed matter"*, *Physica A* **389**, 4497–4509 (2010) (extended Part I of Song, Wang & Makse, *Nature* **453**, 629 (2008)). arXiv: [0808.2186](https://arxiv.org/pdf/0808.2186).
9. P. Wang, C. Song, Y. Jin, and H. A. Makse, *"Jamming II: Edwards' statistical mechanics of random packings of hard spheres"* (extended Part II of Song, Wang & Makse, *Nature* **453**, 629 (2008)). arXiv: [0808.2196](https://arxiv.org/pdf/0808.2196).
10. C. S. O'Hern, L. E. Silbert, A. J. Liu, and S. R. Nagel, *"Jamming at zero temperature and zero applied stress: The epitome of disorder"*, *Phys. Rev. E* **68**, 011306 (2003). arXiv: [cond-mat/0304421](https://arxiv.org/pdf/cond-mat/0304421).
11. A. Donev, S. Torquato, F. H. Stillinger, and R. Connelly, *"A linear programming algorithm to test for jamming in hard-sphere packings"*, *J. Comput. Phys.* **197**, 139–166 (2004). arXiv: [cond-mat/0208502](https://arxiv.org/pdf/cond-mat/0208502).
12. S. Torquato and F. H. Stillinger, *"Local density fluctuations, hyperuniformity, and order metrics"*, *Phys. Rev. E* **68**, 041113 (2003). arXiv: [cond-mat/0311532](https://arxiv.org/pdf/cond-mat/0311532).
13. S. Torquato and F. H. Stillinger, *"Toward the jamming threshold of sphere packings: Tunneled crystals"*, *J. Appl. Phys.* **102**, 093511 (2007). arXiv: [0707.4263](https://arxiv.org/pdf/0707.4263).
14. S. Torquato, G. Zhang, and F. H. Stillinger, *"Ensemble Theory for Stealthy Hyperuniform Disordered Ground States"*, *Phys. Rev. X* **5**, 021020 (2015) (defines $\tau$ in Sec. VII.C, Eqs. 80–81). arXiv: [1503.06436](https://arxiv.org/pdf/1503.06436).
15. M. A. Klatt and S. Torquato, *"Characterization of maximally random jammed sphere packings. II & III"*, *Phys. Rev. E* **94**, 022152 (2016), arXiv: [1608.01984](https://arxiv.org/pdf/1608.01984); and *Phys. Rev. E* **97**, 012118 (2018), arXiv: [1710.04268](https://arxiv.org/pdf/1710.04268).
16. P. Charbonneau, J. Kurchan, G. Parisi, P. Urbani, and F. Zamponi, *"Fractal free energy landscapes in structural glasses"*, *Nat. Commun.* **5**, 3725 (2014). arXiv: [1404.6809](https://arxiv.org/pdf/1404.6809).
17. N. Clisby and B. M. McCoy, *"Ninth and Tenth Order Virial Coefficients for Hard Spheres in $D$ Dimensions"*, *J. Stat. Phys.* **122**, 15–57 (2006). arXiv: [cond-mat/0503525](https://arxiv.org/pdf/cond-mat/0503525).
18. W. Lechner and C. Dellago, *"Accurate determination of crystal structures based on averaged local bond order parameters"*, *J. Chem. Phys.* **129**, 114707 (2008). arXiv: [0806.3345](https://arxiv.org/pdf/0806.3345).
19. S. C. Kapfer, W. Mickel, K. Mecke, and G. E. Schröder-Turk, *"Jammed spheres: Minkowski tensors reveal onset of local crystallinity"*, *Phys. Rev. E* **85**, 030301(R) (2012). arXiv: [1201.6570](https://arxiv.org/pdf/1201.6570).
20. W. Mickel, S. C. Kapfer, G. E. Schröder-Turk, and K. Mecke, *"Shortcomings of the bond orientational order parameters for the analysis of disordered particulate matter"*, *J. Chem. Phys.* **138**, 044501 (2013). arXiv: [1209.6180](https://arxiv.org/pdf/1209.6180).
21. S. Wilken, A. Z. Guo, D. Levine, and P. M. Chaikin, *"Dynamical Approach to the Jamming Problem"*, *Phys. Rev. Lett.* **131**, 238202 (2023). arXiv: [2212.09913](https://arxiv.org/pdf/2212.09913).

## Comparison with known results

This is a direct revision of Physics Commons issue `#11576` addressing all three reviewer requests (detailed in `CHANGES.md`). Relative to the published literature:

| Topic | Published Record | Contribution & Scope Here (Verified in `verify.py`) |
|---|---|---|
| **Global $Q_\ell$ and radial $T$ in MRJ** | Torquato, Truskett & Debenedetti (*PRL* **84**, 2064 (2000)) defined both global $Q = Q_6/Q_6^{\text{FCC}}$ and radial translational order $T$ (Eq. 2), treating them as positively correlated and essentially equivalent on jammed states ($\phi_{\text{MRJ}} \approx 0.64$). | **Theorem 1** gives an algebraic 7-orientation FCC polycrystal ($t^3 - t^2 + \frac{1}{5}t - \frac{1}{105} = 0$) with $Q_1 = \dots = Q_6 = 0$ at $\phi \to \phi_{\text{fcc}} = 0.74048049$, while confirming global $Q_8 = 0.2348$, $Q_{12} = 0.1965$, and radial $T \to 1$ remain positive. This disproves equivalence of $Q_6$ and $T$ and rules out $Q_1\text{--}Q_6$ alone, without claiming local metrics are mathematically required. |
| **Pair-correlation metric $\tau$** | Torquato, Zhang & Stillinger (*PRX* **5**, 021020 (2015), Eqs. 80–81) introduced $\tau = \sigma^{-3}\int h^2(\mathbf{r}) d\mathbf{r}$; Charbonneau et al. (*Nat. Commun.* **5**, 3725 (2014)) derived the jamming gap exponent $\alpha = 0.41269 < 1/2$. | **Theorem 2** establishes the corrected contact-singularity asymptotics of $\tau_{\text{trunc}}(K)$ and $\tau_{\text{Gauss}}(\epsilon)$, including the finite contact-limit constant $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$ under explicit Dini/Hölder regularity on $h_{\text{nc}}$, verified for $b \in \{0, 1, -0.5, 2\}$ (including $+4.9087$ for added $\exp(-4(x-1))$). Shows $\tau_{\text{nc}} < \infty$ strictly because $\alpha < 1/2$, proves analytic fixed-$z$ J-line inversion, and verifies single-packing $\tau_{\text{Gauss}}(0.0005)/\tau_{\text{asym}} = 1.0643 \pm 0.0044$ ($r = 0.7652$) while honestly reporting the large finite-$N$ rattler spread ($\text{sd} \approx 11\text{--}14$) in `ohern` vs `veto0` differences. |
| **Voronoi-volume bounds & Song–Wang–Makse (2008)** | Song, Wang & Makse (*Nature* **453**, 629 (2008); `0808.2186`, `0808.2196`) restrict geometrical coordination to $z \le 6$ and use factorized $P_>(c) = P_B(c)\exp(-\frac{\sqrt{3}}{2}z(1-1/c))$, giving $\phi(6) = 0.6340$. | **Theorem 3A** proves the unconditional $d$-dimensional Bernoulli–Markov Voronoi lune inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ (exact on $[1, 2/\sqrt{3}]$; recovers Thue–Tóth in $d=2$ and $\frac{(z-2)^2}{z(z-1)}$ in $d=3$; holds on real $N=256$ packings with slack $+0.024\text{--}0.036$). Clarifies that SWM's contact slope is $\sqrt{3}\times$ steeper at $u \to 1^+$ than exact $\frac{1}{2}z$, and that $\Phi_{\text{BM}}(3) = 0.63946286$ holds only under $g_{2,\text{nc}} \le 1$ (violated by real jammed packings due to Theorem 2's singularity), so $0.63946$ does **not** bound RCP. |
| **Zaccone (2022) & crystal subpackings** | Zaccone (*PRL* **128**, 028002 (2022); Erratum *PRL* **129**, 039901(E)) obtained $0.65896$ (PY) and $0.67738$ (CS); Chen & Ni (`2201.06129`) already identified EOS dependence, fluid-EOS invalidity on crystals/jammed states, and the $z=6$ SC crystal ($\phi_{\text{SC}} = \pi/6 \approx 0.5236$). Torquato & Stillinger (*JAP* **102**, 093511 (2007)) showed reinforced tunneled FCC and $L1_2$ (3/4-FCC) are strictly jammed. | **Section 3B** (narrowed to a supplementary quantitative check, not a resolution of Zaccone vs SWM) adds Clisby–McCoy $B_2\dots B_{10}$ Padé evaluations ($0.6753\text{--}0.6934$), quantifies the $6.98\times$/$8.97\times$ steeper isolated-vacancy FCC slope at $z=12$, and confirms via LP+SVD both the unreinforced tunneled-FCC $6\times 6\times 3$ instability vs reinforced strict jamming and $L1_2$'s prestress-stable rank structure. |
| **Protocol dependence & local crystallinity** | O'Hern et al. (*PRE* **68**, 011306 (2003)) report $\phi_J(\infty) \approx 0.639$; Kapfer et al. (*PRE* **85**, 030301(R) (2012)) locate local crystallinity onset at $\phi_c \approx 0.649$ ($\in [0.6492, 0.6499]$); Jin & Yoshino (*PNAS* **118**, e2021794118 (2021)) trace a jamming J-line; Wilken et al. (*PRL* **131**, 238202 (2023)) study BRO near $0.64$. | **Part 4** runs 45 deterministic single-core 3D monodisperse packings (44/45 certified collectively jammed), showing statistically stable `veto0 - ohern` separation at $f_{\text{cr7}} \le 0.01$ ($+0.00538 \pm 0.00109$ at $N=128$, $+0.00737 \pm 0.00154$ at $N=256$, verified under $10^{-14}$ perturbations) and confirming defective partial crystals (`pcryst_256`, $f_{\text{cr7}} = 0.74\text{--}0.95$, $\phi_J = 0.658\text{--}0.673$) remain isostatic ($z_b = 6.008$) below $\phi_{\text{mix}}$. |
