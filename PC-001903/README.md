# PC-1903: Anisotropic dynamical screened Coulomb interaction in Wannier-interpolated first-principles Eliashberg theory

# PC-001903: Wannier-Downfolded Anisotropic Dynamical Eliashberg (W-DAME) Framework

## Result

We formulate and mathematically analyze the **Wannier-Downfolded Anisotropic Dynamical Eliashberg (W-DAME)** framework, a unified, converged, and computationally tractable construction for treating the full band-, momentum-, and Matsubara-frequency-dependent dynamically screened Coulomb interaction $W^{\mathrm{C}}_{n\mathbf{k},n'\mathbf{k}'}(i\omega_m)$ on an equal footing with Wannier-interpolated electron–phonon (e–ph) coupling in anisotropic Migdal–Eliashberg (AME) theory. W-DAME overcomes all three coupled bottlenecks posed in Boeri *et al.* (2022, Sec. 17.2) and restated as open in Mori *et al.* (2024) and Lihm *et al.* (2026) through four coupled mathematical theorems:

1. **Theorem 1A (Dynamical De-Screening Needle Obstruction & Active/Rest Factorization)**: We prove that direct coarse-grid Wannier interpolation of the full metallic $W(\mathbf{q}, i\omega_m)$ at any nonzero Matsubara frequency $\omega_m > 0$ fails with $O(1)$ error—even after subtracting the analytical $\mathbf{q}\to\mathbf{0}$ asymptotic monopole $W^{\mathrm{M}}(\mathbf{q}, i\omega_m)$—because intraband de-screening inside the temperature-shrinking needle $|\mathbf{q}| \lesssim q_*(\omega_m) = \omega_m / v_F$ ($\Delta q(8^3)/q_*(\omega_1) = 4062.2\times$ in Al at $T=1.18\text{ K}$) leaves an exact remainder spike of height $\frac{9}{5} W(0,0)$ ($+80\%$) in 3D, a catastrophic $-2\eta^2 W_{00} \propto -T^{-2}$ ($-2.57\times 10^6\,W_{00}$ at $5.7\text{ K}$) spike under bare $1/q$ subtraction in 2D, and a $\frac{3}{2} W_{00}$ ($+50\%$) plasmon-subtracted ridge at $x_{\mathrm{peak}} = (12/(5\eta))^{1/3}$ in 2D. Factorizing the Dyson equation in the truncated Wannier-pair basis ($N_{\mathrm{pair}}$) into a **gapped, frequency-dependent rest interaction** $\mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m)$ plus the fine-grid active-space polarizability $\mathbf{X}^{\mathrm{A}}(\mathbf{q}, i\omega_m)$ evaluated via $\mathcal{O}(N_{\mathrm{pair}}^2 N_{\mathbf{k}}^{\mathrm{f}}\log N_{\mathbf{k}}^{\mathrm{f}} N_{\mathrm{IR}})$ FFTs—$\mathbf{W} = [\mathbf{1} - \mathbf{W}^{\mathrm{R}}\mathbf{X}^{\mathrm{A}}]^{-1}\mathbf{W}^{\mathrm{R}}$—eliminates the needle completely (cutting coarse-grid error from $0.8113\,W(0,0)$ to $8.12\times 10^{-12}$ at $N_c = 8$ and $2.13\times 10^{-16}$ at $N_c = 16$) while guaranteeing unconditional positive-definiteness $\mathbf{0} \prec \mathbf{W} \preceq \mathbf{W}^{\mathrm{R}}$ on the entire imaginary axis.

2. **Theorem 1B (Gauge-Covariant Anisotropic Dynamical Multipole & Spatial-Dispersion Range Separation of $\mathbf{W}^{\mathrm{R}}$)**: For the gapped rest interaction $W^{\mathrm{R}}_{II'}(\mathbf{q}, i\omega_m)$, we derive the centered Wannier-pair multipole decomposition ($q_{0,I}$, exact Berry-connection dipole $\tilde{\mathbf{d}}_I$, quadrupole $\tilde{\mathbf{Q}}_I$) coupled with the super-smooth order-2 Ewald filter $f^{(2)}(u) = (1+u)e^{-u}$. Crucially, we uncover an $O(q^0)$ directional non-analyticity specific to $1/q^2$ Coulomb interactions in anisotropic 3D crystals arising from $O(q^2)$ **dielectric spatial dispersion** $q_\alpha q_\beta q_\gamma q_\delta C^{\mathrm{M,R}}_{\alpha\beta\gamma\delta}(i\omega_m)$: omitting $C^{\mathrm{M,R}}$ stalls even $p=2$ quadrupole interpolation in $L^\infty$ at $4.58\times 10^{-2}\text{ eV}$ ($N_q^{-0.03}$) on 3D layered 2H-NbS$_2$, whereas retaining $C^{\mathrm{M,R}}$ eliminates the $0.04342\text{ eV}$ $\mathbf{q}\to\mathbf{0}$ directional jump to $3.73\times 10^{-9}\text{ eV}$, achieves uniform $L^\infty$ convergence ($1.36\times 10^{-4}\text{ eV}$ at $N_q=12$, $337\times$ reduction; off-diagonal channels reduced $370\times\text{--}19{,}000\times$), accelerates real-space decay from $R^{-2.26}$ to $R^{-5.10}$ ($76.5\times$ smaller at $6a_1$), and preserves Wannier-center lattice-shift gauge covariance to $3.05\times 10^{-16}$. In 2D monolayers, the dynamical anisotropic Rytova–Keldysh $p=2$ kernel with $f^{(2)}$ achieves $7.85\times 10^{-3}\text{ eV}$ at $N_q = 32$ ($N_q^{-1.75}$)—$2.7\times$ more accurate than a plain Gaussian filter ($2.11\times 10^{-2}\text{ eV}$) and $16{,}400\times$ better than bare $1/q$ subtraction ($1.29\times 10^2\text{ eV}$).

3. **Theorem 2 (Exact Schur-Complement High-Energy Continuum Downfolding)**: Partitioning the Bloch space at $E_{\mathrm{W}} \sim 0.3\text{--}2.0\text{ eV}$ into a compact Wannierized low-energy subspace $\mathcal{P}$ ($N_{\mathrm{W}} \sim 4\text{--}22$) and a coarse-DFT high-energy continuum $\mathcal{Q}$ ($E_{\mathrm{W}} < |\varepsilon| \le E_{\max} \sim 50\text{--}100\text{ eV}$), exact block elimination of $\mathcal{Q}$ yields the effective dynamical Coulomb operator $\mathcal{W}^{\mathrm{C,eff}}_{\mathcal{P}\mathcal{P}} = W^{\mathrm{C}}_{\mathcal{P}\mathcal{P}} - W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}} \Pi^{(0)}_{\mathcal{Q}}(I + W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}} \Pi^{(0)}_{\mathcal{Q}})^{-1} W^{\mathrm{C}}_{\mathcal{Q}\mathcal{P}}$. We prove: (i) $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}$ is strictly free of $\mathbf{q}\to\mathbf{0}$ Coulomb singularities via Bloch orthogonality and dispersion separation; (ii) invertibility is guaranteed whenever the gapped $\mathcal{Q}$-only plasmonic eigenvalue satisfies $\lambda^{\mathrm{pl}}_{\mathcal{Q}} < 1$, with $\lambda_{\min}(I + S_{\mathcal{Q}}) \ge 1 - \lambda^{\mathrm{pl}}_{\mathcal{Q}} > 0$; (iii) at $T_c$, the linearized eigenvalue matches full $\mathcal{P}\oplus\mathcal{Q}$ to machine precision ($4.00\times 10^{-15}$); (iv) below $T_c$, the nonlinear gap defect scales as $O((\Delta_{\max}/E_{\mathrm{W}})^2)$ (measured $2.07\times 10^{-8}$ to $5.41\times 10^{-8}$ across $E_{\mathrm{W}} \in [0.3, 2.0]\text{ eV}$ at $T=0.5\text{ K}$, with $\mathcal{Q}$-propagator defect scaling strictly as $E_{\mathrm{W}}^{-2.000}$); and (v) $\mathcal{Q}$ converges exponentially on coarse grids ($\|M_{\mathrm{eff}} - M_{\mathrm{ref}}\|/\|M_{\mathrm{ref}}\|$ drops from $2.37\times 10^{-2}$ at $n_{\mathcal{Q}}=4$ to $5.67\times 10^{-9}$ at $n_{\mathcal{Q}}=24$), eliminating high-energy Wannierization entirely.

4. **Theorem 3 (Parity-Exact Orthogonal IR, Bandwidth Matching, Minimum-Lehmann-Norm Tikhonov Spectral Filter, and Causal NNLS-DLR Real-Axis Projection)** & **Theorem 4 (Complexity Scaling)**: Exact particle-hole parity splitting of the Lehmann kernel yields purely real, half-sized Matsubara grids ($r_e = 69$ at $\Lambda = 10^7$, $T = 0.232\text{ K}$, $\omega_{\max} = 200\text{ eV}$; $23{,}066\times$ compression, equilibrated condition numbers $1.6\text{--}6.9$). Enforcing convolution bandwidth matching ($\omega_{\max}^{\mathrm{IR}} \ge \omega_G + \omega_W$, reducing error $2.9\times 10^5\times$ from $1.59\times 10^{-3}$ to $5.39\times 10^{-9}$) together with the minimum-Lehmann-norm Tikhonov spectral filter $F_\gamma = \operatorname{diag}(s_l^2/(s_l^2+\gamma^2))$ ($\gamma = 100\,\epsilon_{\mathrm{IR}} s_0$, rigorous bound $\|(I-F_\gamma)c\|_2 \le \frac{\gamma}{2}\|\rho\|_2$) completely annihilates the erratic spurious high-$l$ IR collocation eigenvalues ($625.4, 20.3, 18.3 \to 0.32160$) reported in Mori *et al.* (2024) and Akashi & Shinaoka (2026). Finally, causal nonnegative-spectrum DLR (NNLS-DLR) real-axis continuation reduces $10^{-5}$-noise errors in the s-qpGW projection $\Re\phi^{\mathrm{C}}(E^{\mathrm{QP}})$ by $171.4\times$ relative to 30-point Padé ($6.14\times 10^{-3}$ vs. $1.05$, and $1.03\times 10^{-5}$ at $E_F$). Combined, W-DAME reduces coarse-$W$ storage from $1.9\text{--}7.7\times 10^9\text{ GB}$ to $0.14\text{--}0.59\text{ GB}$ and fine-grid per-iteration FLOPs by $6.75\times 10^6\text{--}4.33\times 10^8\times$.

---

## Claim

**`partial result`**

This submission delivers the complete mathematical formulation, rigorous analytic error/stability/complexity theorems (Theorems 1A, 1B, 2, 3, and 4), and self-contained pure-Python (`numpy`/`scipy`) numerical verification of the W-DAME framework addressing all three coupled bottlenecks simultaneously, validated on published material parameters of elemental Al, Pb, Nb and layered multi-sheet 2H-NbS$_2$. It is classified honestly as a **partial result** because implementing the plane-wave DFPT/cRPA/$GW$ interfaces and running full *ab initio* Bloch-state Wannierization inside production DFT/EPW codes remains software-engineering work beyond this standalone theoretical and algorithmic construction.

---

## Which open part

PC-001903 was posed in Boeri *et al.* (2022, Sec. 17.2, p. 36) and restated as open in Mori *et al.* (2024, Sec. I). Our literature audit through November 2026 confirms that all three coupled bottlenecks remained jointly unresolved even in the latest 2026 papers:

- **Bottleneck (i) [Long-range frequency-dependent screening & Wannier interpolation]**: Lihm *et al.* (Oct 2026, `arXiv:2610.41091`, Sec. III.E) explicitly state that *"A Wannier interpolation scheme for the e-e interaction including the treatment of the anisotropic Coulomb singularity does not yet exist and is beyond the scope of this work,"* restricting themselves to 1D cubic splines along $\mathbf{q}$-paths and static rest screening. Spataru, Renskers, & Margine (Aug 2026, `arXiv:2605.21700`, Sec. III) likewise omit Wannier interpolation of *ab initio* $W(\mathbf{q}, i\omega_m)$, relying instead on analytical Lindhard/Dirac dielectric models. **Theorems 1A and 1B** resolve this bottleneck in both 3D and 2D, identifying and eliminating both the metallic dynamical de-screening needle ($9/5$ in 3D; $-2\eta^2$ and $3/2$ in 2D) and the $O(q^0)$ anisotropic dielectric spatial-dispersion jump.
- **Bottleneck (ii) [High-energy Wannier manifold spanning tens of eV]**: Mori *et al.* (2024, `arXiv:2404.11528`) introduced a dual-window scheme restricted to a scalar static $\mu_{\mathrm{C}}$, yet still required 59,000 CPU core-hours for Al on a $96^3$ outer $\mathbf{k}_{\mathrm{C}}$-grid at $0.2\text{ K}$; Lihm *et al.* (2026) note their static rest susceptibility breaks down above $\sim 1\text{ eV}$. **Theorem 2** resolves this bottleneck for fully anisotropic, frequency-dependent $W^{\mathrm{C}}$ via exact Schur-complement elimination of the high-energy continuum $\mathcal{Q}$ directly on a coarse DFT grid without Wannierizing high-energy bands.
- **Bottleneck (iii) [Matsubara summations up to tens–hundreds of eV at sub-Kelvin $T$, coupled to (i)–(ii)]**: Mori *et al.* (2024, Appendix A) and Akashi & Shinaoka (Jan 2026, `arXiv:2508.13779`) encountered high-$l$ IR instabilities requiring ad-hoc coefficient clipping ($\epsilon_{\mathrm{cut}} = 10^{-5}$ or trimming $l > \frac{2}{3} l_{\max}$), while Spataru *et al.* (2026) relied on uniform Matsubara cutoffs with plasmon-pole tails and noise-sensitive Padé analytic continuation for s-qpGW. **Theorem 3** resolves all three issues simultaneously via parity-exact orthogonal IR, convolution bandwidth matching, the minimum-Lehmann-norm Tikhonov spectral filter, and causal NNLS-DLR real-axis projection.

---

## Derivation

### 1. Theorem 1A: Dynamical De-Screening Needle Obstruction & Active/Rest Factorization

#### 1.1 Proof of the 3D and 2D Needle Obstruction

Let $W(\mathbf{q}, i\omega_m) = v(\mathbf{q}) / [\epsilon^{\mathrm{inter}}(\mathbf{q}, i\omega_m) - v(\mathbf{q})\chi_0^{\mathrm{intra}}(\mathbf{q}, i\omega_m)]$ be the metallic RPA screened interaction at bosonic Matsubara frequency $\omega_m = 2\pi m k_B T > 0$.

- **3D isotropic/anisotropic metal**: In the long-wavelength regime $q \ll 2k_F$ with dimensionless variable $u = \omega_m / (v_F q)$, the exact imaginary-axis 3D Lindhard polarizability is $-v(q)\chi_0^{\mathrm{intra}}(q, i\omega_m) = \frac{q_{\mathrm{TF}}^2}{q^2}[1 - u\arctan(1/u)]$. Expanding for $q \ll q_*(\omega_m) := \omega_m / v_F$ ($u \gg 1$):
  $$1 - u\arctan(1/u) = \frac{1}{3u^2} - \frac{1}{5u^4} + O(u^{-6}) \implies -v(q)\chi_0^{\mathrm{intra}}(q, i\omega_m) = \frac{\Omega_p^2}{\omega_m^2}\left(1 - \frac{3}{5}\frac{v_F^2 q^2}{\omega_m^2} + O(u^{-4})\right),$$
  where $\Omega_p^2 = \frac{1}{3} q_{\mathrm{TF}}^2 v_F^2$ is the Drude plasma frequency squared. Thus the exact $q \to 0$ asymptotic $1/q^2$ monopole is $W^{\mathrm{M}}(q, i\omega_m) = \frac{4\pi e^2}{q^2[\epsilon^{\mathrm{inter}}(0, i\omega_m) + \Omega_p^2/\omega_m^2]}$. Subtracting $W^{\mathrm{M}}$ from $W$ yields, as $q \to 0$ with fixed $\omega_m > 0$:
  $$\lim_{q \to 0} \big[W(q, i\omega_m) - W^{\mathrm{M}}(q, i\omega_m)\big] = \frac{4\pi e^2}{\left[\epsilon^{\mathrm{inter}}(0, i\omega_m) + \Omega_p^2/\omega_m^2\right]^2}\,\frac{3\Omega_p^2 v_F^2}{5\omega_m^4} = \frac{9}{5}\,\frac{W(0,0)}{\left[1 + \epsilon^{\mathrm{inter}}(0, i\omega_m)\,\omega_m^2/\Omega_p^2\right]^2},$$
  since $W(0,0) = 4\pi e^2 / q_{\mathrm{TF}}^2$ and $\frac{3 v_F^2}{5\Omega_p^2} = \frac{9}{5 q_{\mathrm{TF}}^2}$. Because $\omega_1 / \Omega_p \sim 10^{-4}$, the remainder $W - W^{\mathrm{M}}$ exhibits a narrow needle spike of height $\frac{9}{5} W(0,0)$ ($+80\%$ above the $q \gg q_*$ plateau $W(0,0)$) concentrated in $|\mathbf{q}| \lesssim q_*(\omega_1) = 2\pi k_B T / v_F$. On any temperature-independent coarse mesh with $\Delta q_{\mathrm{c}} \gg q_*(\omega_1)$, Fourier interpolation of $W - W^{\mathrm{M}}$ incurs an irreducible $O(1)$ error unless $N_q^{\mathrm{c}} \propto T^{-1}$.

- **2D metallic monolayer**: For $q \ll 2k_F$, the exact 2D imaginary-axis Lindhard response is $-v_{\mathrm{2D}}(q)\chi_0^{\mathrm{2D}}(q, i\omega_m) = \frac{q_{\mathrm{TF}}^{\mathrm{2D}}}{q}\left[1 - \frac{u}{\sqrt{1+u^2}}\right]$, with $W_{\mathrm{2D}}(0,0) = 2\pi e^2 / q_{\mathrm{TF}}^{\mathrm{2D}}$ and dimensionless parameter $\eta(\omega_m) := \frac{q_{\mathrm{TF}}^{\mathrm{2D}} v_F}{2\epsilon_{\mathrm{env}}\omega_m} \gg 1$. Expanding for $u \gg 1$ gives $1 - u/\sqrt{1+u^2} = \frac{1}{2u^2} - \frac{3}{8u^4} + O(u^{-6})$. Consequently:
  1. Subtracting the exact $q \to 0$ unscreened bare limit $2\pi e^2 / (\epsilon_{\mathrm{env}} q)$ leaves a catastrophic temperature-divergent needle of depth $\lim_{q\to 0}[W_{\mathrm{2D}} - 2\pi e^2/(\epsilon_{\mathrm{env}}q)] = -2\eta(\omega_m)^2 W_{\mathrm{2D}}(0,0) \propto -T^{-2}$.
  2. Even after subtracting the 2D plasmon-screened Rytova–Keldysh kernel $W_{\mathrm{2D}}^{\mathrm{pl}}(q, i\omega_m) = \frac{2\pi e^2}{\epsilon_{\mathrm{env}} q + q_{\mathrm{TF}}^{\mathrm{2D}} v_F^2 q^2 / (2\omega_m^2)}$, setting $x = q / q_*(\omega_m)$ gives
     $$\frac{W_{\mathrm{2D}} - W_{\mathrm{2D}}^{\mathrm{pl}}}{W_{\mathrm{2D}}(0,0)} = \frac{1}{\frac{x}{2\eta} + 1 - (1+x^2)^{-1/2}} - \frac{1}{\frac{x}{2\eta} + \frac{1}{2}x^2},$$
     which peaks at $x_{\mathrm{peak}} = \left(\frac{12}{5\eta}\right)^{1/3}$ with asymptotic ridge height $\frac{3/8}{(1/2)^2} - O(\eta^{-2/3}) = \frac{3}{2} - O(\eta^{-2/3})$ ($+50\%$ above $W_{\mathrm{2D}}(0,0)$).

#### 1.2 Exact Active/Rest Dyson Factorization & Positive-Definiteness

Split the irreducible polarizability into the active low-energy Wannier manifold $\mathcal{A}$ (spanning $[-E_{\mathrm{W}}, +E_{\mathrm{W}}]$ with $N_{\mathrm{W}}$ orbitals) and the gapped rest transitions $\mathcal{R}$: $\chi_0(\mathbf{q}, i\omega_m) = \chi_0^{\mathrm{A}}(\mathbf{q}, i\omega_m) + \chi_0^{\mathrm{R}}(\mathbf{q}, i\omega_m)$. The Dyson equation factorizes identically as
$$W^{\mathrm{R}} = \big(1 - v\,\chi_0^{\mathrm{R}}\big)^{-1} v, \qquad W = \big(1 - W^{\mathrm{R}}\,\chi_0^{\mathrm{A}}\big)^{-1} W^{\mathrm{R}}.$$
Projecting onto the truncated Wannier-pair basis $P_{I,\mathbf{R}_0}(\mathbf{r}) = w^*_{i,\mathbf{R}_0}(\mathbf{r})\,w_{j,\mathbf{R}_0+\mathbf{R}}(\mathbf{r})$ ($I = (i,j,\mathbf{R})$, $|\mathbf{R} + \bar{\mathbf{r}}_j - \bar{\mathbf{r}}_i| \le d_{\mathrm{cut}}$, dimension $N_{\mathrm{pair}}$):
$$\mathbf{W}(\mathbf{q}, i\omega_m) = \Big[\mathbf{1} - \mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m)\,\mathbf{X}^{\mathrm{A}}(\mathbf{q}, i\omega_m)\Big]^{-1} \mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m).$$
Because every particle-hole transition in $\chi_0^{\mathrm{R}}$ is gapped by $\Delta_{\mathrm{R}} \ge E_{\mathrm{W}}$, $W^{\mathrm{R}}_{II'}(\mathbf{q}, i\omega_m)$ has **no** dynamical needle (its analyticity scale is $\Delta_{\mathrm{R}}/v_{\max} \sim 1\,\text{\AA}^{-1} \gg \Delta q_{\mathrm{c}}$), while retaining full high-frequency valence-plasmon dynamics up to $\omega_{\max} \sim 100\text{--}200\text{ eV}$ (overcoming the static-rest breakdown of Lihm *et al.* 2026).

On the fine mesh $N_{\mathbf{k}}^{\mathrm{f}}$, $\mathbf{X}^{\mathrm{A}}(\mathbf{q}, \tau)$ is computed without $O((N_{\mathbf{k}}^{\mathrm{f}})^2)$ loops via real-space FFTs:
$$X^{\mathrm{A}}_{(i_1 j_1 \mathbf{R}_1),(i_2 j_2 \mathbf{R}_2)}(\mathbf{R}_D, \tau) = 2\,G^{\mathrm{A}}_{i_1 i_2}(\mathbf{R}_D, \tau)\,G^{\mathrm{A}}_{j_2 j_1}(\mathbf{R}_2 - \mathbf{R}_1 - \mathbf{R}_D, -\tau), \qquad X^{\mathrm{A}}_{II'}(\mathbf{q}, \tau) = \sum_{\mathbf{R}_D} e^{-i\mathbf{q}\cdot\mathbf{R}_D} X^{\mathrm{A}}_{II'}(\mathbf{R}_D, \tau),$$
scaling as $\mathcal{O}(N_{\mathrm{pair}}^2 N_{\mathbf{k}}^{\mathrm{f}} \log N_{\mathbf{k}}^{\mathrm{f}} N_{\mathrm{IR}})$. Moreover, on the imaginary axis $\mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m) \succ 0$ and $-\mathbf{X}^{\mathrm{A}}(\mathbf{q}, i\omega_m) \succeq 0$ are Hermitian, so the congruent operator $\mathbf{1} + (\mathbf{W}^{\mathrm{R}})^{1/2}(-\mathbf{X}^{\mathrm{A}})(\mathbf{W}^{\mathrm{R}})^{1/2} \succeq \mathbf{1}$ has all eigenvalues $\ge 1$, proving unconditional invertibility, exact preservation of positive-definiteness $\mathbf{0} \prec \mathbf{W} \preceq \mathbf{W}^{\mathrm{R}}$, and spectral norm contraction $\|\mathbf{W}\|_2 \le \|\mathbf{W}^{\mathrm{R}}\|_2$.

---

### 2. Theorem 1B: Gauge-Covariant Anisotropic Dynamical Multipole & Dielectric Spatial-Dispersion Range Separation of $\mathbf{W}^{\mathrm{R}}$

To interpolate the gapped rest matrix $W^{\mathrm{R}}_{II'}(\mathbf{q}, i\omega_m)$ from a coarse mesh $N_{\mathbf{q}}^{\mathrm{c}}$ to $N_{\mathbf{k}}^{\mathrm{f}}$, we perform the exact Adler–Wiser Schur block decomposition of $(\epsilon^{\mathrm{R}})^{-1}_{\mathbf{G}\mathbf{G}'}(\mathbf{q}, i\omega_m)$ into its rank-1 macroscopic head ($\mathbf{G} = \mathbf{G}' = \mathbf{0}$) plus analytic local-field body:
$$W^{\mathrm{R}}_{II'}(\mathbf{q}, i\omega_m) = \sum_{\mathbf{G}} \frac{M^*_I(\mathbf{q}+\mathbf{G})\,M_{I'}(\mathbf{q}+\mathbf{G})}{\mathcal{D}^{\mathrm{M,R}}(\mathbf{q}+\mathbf{G}, i\omega_m)} + W^{\mathrm{LFE,R}}_{II'}(\mathbf{q}, i\omega_m),$$
where $M_I(\mathbf{K}) = \int d\mathbf{r}\,e^{-i\mathbf{K}\cdot\mathbf{r}} w^*_{i\mathbf{0}}(\mathbf{r}) w_{j\mathbf{R}}(\mathbf{r})$ is the Wannier-pair form factor. Factoring out the pair midpoint $\bar{\mathbf{r}}_I = \frac{1}{2}(\bar{\mathbf{r}}_i + \bar{\mathbf{r}}_j + \mathbf{R})$ gives the **centered multipole expansion**:
$$M_I(\mathbf{K}) = e^{-i\mathbf{K}\cdot\bar{\mathbf{r}}_I}\left[q_{0,I} - i\mathbf{K}\cdot\tilde{\mathbf{d}}_I - \frac{1}{2} K_\alpha K_\beta \tilde{Q}_{I,\alpha\beta} + O(K^3)\right],$$
with $q_{0,I} = \delta_{ij}\delta_{\mathbf{R}\mathbf{0}}$, exact Berry-connection dipole $\tilde{\mathbf{d}}_I = \mathbf{A}^{\mathrm{W}}_{ji}(\mathbf{R}) - \bar{\mathbf{r}}_I q_{0,I}$, and centered quadrupole $\tilde{Q}_{I,\alpha\beta} = \langle w_{i\mathbf{0}}|(r_\alpha - \bar{r}_{I,\alpha})(r_\beta - \bar{r}_{I,\beta})|w_{j\mathbf{R}}\rangle$. Under any Wannier-center lattice shift $\mathbf{r}_i \to \mathbf{r}_i + \mathbf{S}_i$, $M_{ij\mathbf{R}}(\mathbf{K})$ transforms covariantly as $e^{-i\mathbf{K}\cdot\mathbf{S}_i} M_{i,j,\mathbf{R}+\mathbf{S}_j-\mathbf{S}_i}(\mathbf{K})$, which is preserved identically by retaining the exact phase $e^{i\mathbf{K}\cdot(\bar{\mathbf{r}}_I - \bar{\mathbf{r}}_{I'})}$ inside the long-range model $W^{\mathrm{R,LR},(p)}_{II'}$.

#### 2.1 The $O(q^0)$ Dielectric Spatial-Dispersion Obstruction in 3D & Order-2 Super-Smooth Filter

In 3D, expanding the macroscopic dielectric denominator $\mathcal{D}^{\mathrm{M,R}}_{\mathrm{3D}}(\mathbf{K}, i\omega_m) = \frac{\Omega}{4\pi e^2}\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}(\mathbf{K}, i\omega_m)\cdot\mathbf{K}$ around $\mathbf{K}=\mathbf{0}$ yields
$$\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}(\mathbf{K}, i\omega_m)\cdot\mathbf{K} = K_\alpha \epsilon^{\mathrm{M,R}}_{\alpha\beta}(i\omega_m) K_\beta + K_\alpha K_\beta K_\gamma K_\delta C^{\mathrm{M,R}}_{\alpha\beta\gamma\delta}(i\omega_m) + O(K^6).$$
Because $W^{\mathrm{R}}$ has a $1/K^2$ leading singularity (unlike e–ph $g \sim 1/K$), the $O(K^4)$ spatial-dispersion tensor $C^{\mathrm{M,R}}_{\alpha\beta\gamma\delta}$ enters $W^{\mathrm{M,R}}(\mathbf{K})$ at **$O(K^0)$**:
$$\frac{1}{\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}(\mathbf{K})\cdot\mathbf{K}} = \frac{1}{\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}_0\cdot\mathbf{K}} - \frac{K_\alpha K_\beta K_\gamma K_\delta C^{\mathrm{M,R}}_{\alpha\beta\gamma\delta}}{(\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}_0\cdot\mathbf{K})^2} + O(K^2).$$
In any anisotropic (or cubic-anisotropic) crystal, the second term is a **directionally discontinuous $O(q^0)$ jump at $\mathbf{q}=\mathbf{0}$** of the exact same order as the monopole–quadrupole term! Therefore, for uniform $L^\infty$ convergence of coarse-grid Wannier interpolation, $W^{\mathrm{R,LR},(2)}_{\mathrm{3D}}$ MUST include both: (a) the degree-$p=2$ Hermitian multipole product $[q_{0,I} + i\mathbf{K}\cdot\tilde{\mathbf{d}}_I - \frac{1}{2}\mathbf{K}\cdot\tilde{\mathbf{Q}}_I\cdot\mathbf{K}][q_{0,I'} - i\mathbf{K}\cdot\tilde{\mathbf{d}}_{I'} - \frac{1}{2}\mathbf{K}\cdot\tilde{\mathbf{Q}}_{I'}\cdot\mathbf{K}]_{\le 2}$, and (b) the Padé-regularized positive-definite spatial-dispersion denominator matching $\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}(\mathbf{K}, i\omega_m)\cdot\mathbf{K}$ through $O(K^4)$ (e.g., $\mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}(\mathbf{K})\cdot\mathbf{K} = K^2 + [\mathbf{K}\cdot(\boldsymbol{\epsilon}^{\mathrm{M,R}}_0 - I)\cdot\mathbf{K}]/(1 + K^2/q_R^2)$).

Furthermore, multiplying $W^{\mathrm{R,LR},(2)}$ by the **order-2 super-smooth Ewald filter**
$$f^{(2)}(u) = (1 + u)\,e^{-u} = 1 - \frac{1}{2} u^2 + O(u^3)$$
(with $u = \mathbf{K}\cdot\boldsymbol{\epsilon}^{\mathrm{M,R}}_0\cdot\mathbf{K}/(4\alpha_E)$ in 3D and $u = K^2/(4\alpha_E)$ in 2D) achieves two simultaneous gains: (i) in 3D, $(1 - f^{(2)}(u))/(\mathbf{K}\cdot\boldsymbol{\epsilon}\cdot\mathbf{K}) = O(K^2) \to 0$ analytically at $\mathbf{K}=\mathbf{0}$, eliminating the nonzero $\mathbf{G}=\mathbf{0}$ self-limit offset $\frac{4\pi e^2}{\Omega}\frac{q_{0,I}q_{0,I'}}{4\alpha_E}$ of plain Gaussian filtering; and (ii) in 2D dynamical Rytova–Keldysh screening $\mathcal{D}^{\mathrm{M,R}}_{\mathrm{2D}}(\mathbf{K}, i\omega_m) = \frac{A}{2\pi e^2}[\epsilon_{\mathrm{env}}|\mathbf{K}| + 2\pi \mathbf{K}\cdot\boldsymbol{\alpha}^{\mathrm{R}}_\parallel(i\omega_m)\cdot\mathbf{K}]$, $1 - f^{(2)}(u) = O(K^4)$ avoids the spurious $-|K|/(4\alpha_E)$ cusp left by a plain Gaussian $e^{-u}$ (which otherwise degrades real-space decay to $|\mathbf{R}|^{-3}$).

By standard Fourier regularity of homogeneous singularities of degree $\alpha_{\mathrm{rem}}$ in dimension $d$, the short-range remainder $W^{\mathrm{R,SR}}_{II'}(\mathbf{q}, i\omega_m) = W^{\mathrm{R}}_{II'} - W^{\mathrm{R,LR},(p)}_{II'}$ decays in real space as $|W^{\mathrm{R,SR}}_{II'}(\mathbf{R}_D)| = O(|\mathbf{R}_D|^{-(d+\alpha_{\mathrm{rem}})})$, and its coarse-grid aliasing error satisfies $\|W^{\mathrm{R,interp}} - W^{\mathrm{R}}\|_{L^\infty} = O(N_q^{-\alpha_{\mathrm{rem}}})$. Thus $p=2$ (with $C^{\mathrm{M,R}}$ in 3D and Rytova–Keldysh + $f^{(2)}$ in 2D) is the minimal order guaranteeing $\alpha_{\mathrm{rem}} \ge 1$ ($O(N_q^{-1})$ generic, $O(N_q^{-2})$ to $O(N_q^{-4})$ in symmetric monopole/bond channels) and uniform $L^\infty$ convergence across all Wannier-pair channels.

---

### 3. Theorem 2: Exact Schur-Complement High-Energy Continuum Downfolding

Partition the full Bloch space $\mathcal{H} = \mathcal{P} \oplus \mathcal{Q}$ at energy cutoff $E_{\mathrm{W}}$ ($\omega_{\mathrm{ph}}, \Delta_{\max}, k_B T \ll E_{\mathrm{W}} \sim 0.5\text{--}1.5\text{ eV}$), where $\mathcal{P} = \{(n,\mathbf{k}) : |\varepsilon_{n\mathbf{k}}| \le E_{\mathrm{W}}\}$ lies strictly inside the frozen window of the compact Wannier manifold ($N_{\mathrm{W}} \sim 4\text{--}22$) and $\mathcal{Q} = \{(n,\mathbf{k}) : E_{\mathrm{W}} < |\varepsilon_{n\mathbf{k}}| \le E_{\max}\}$ stays in the coarse DFT Bloch basis ($N_{\mathbf{k}}^{\mathrm{c}}$).

Writing the anomalous Eliashberg equation in block form over $\mathcal{P} \oplus \mathcal{Q}$ with $\Phi = \Phi^{\mathrm{ph}} + \Phi^{\mathrm{C}}$ and diagonal propagator $\Pi_a(i\omega_n) = [\beta \Theta_a(i\omega_n)]^{-1}$ ($\Theta_a = (\omega_n Z_a)^2 + (\varepsilon_a + \chi_a)^2 + |\phi_a|^2$), eliminating $\Phi^{\mathrm{C}}_{\mathcal{Q}}$ from $(I + W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}}\Pi_{\mathcal{Q}})\Phi^{\mathrm{C}}_{\mathcal{Q}} = -W^{\mathrm{C}}_{\mathcal{Q}\mathcal{P}}\Pi_{\mathcal{P}}\Phi_{\mathcal{P}} - W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}}\Pi_{\mathcal{Q}}\Phi^{\mathrm{ph}}_{\mathcal{Q}}$ yields the **exact Schur-complement operator identity**:
$$\Phi^{\mathrm{C}}_{\mathcal{P}} = -\underbrace{\Big[W^{\mathrm{C}}_{\mathcal{P}\mathcal{P}} - W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}\,\Pi_{\mathcal{Q}}\big(I + W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}}\Pi_{\mathcal{Q}}\big)^{-1} W^{\mathrm{C}}_{\mathcal{Q}\mathcal{P}}\Big]}_{\displaystyle \mathcal{W}^{\mathrm{C,eff}}_{\mathcal{P}\mathcal{P}}[\Pi_{\mathcal{Q}}]}\,\Pi_{\mathcal{P}}\Phi_{\mathcal{P}} \;-\; W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}\,\Pi_{\mathcal{Q}}\big(I + W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}}\Pi_{\mathcal{Q}}\big)^{-1}\Phi^{\mathrm{ph}}_{\mathcal{Q}}.$$

Replacing $\Pi_{\mathcal{Q}}$ by the normal-state propagator $\Pi^{(0)}_{\mathcal{Q}}(i\omega_n) = \big[\beta\big((\omega_n Z^{(0)}_q)^2 + \varepsilon_q^2\big)\big]^{-1}$ (computed once at $\phi = 0$ on the coarse DFT grid) yields the following five rigorous properties:

1. **Exactness at $T_c$ and Quadratic Nonlinear Error Bound**: At $T = T_c$, $\phi \to 0 \implies \Pi_{\mathcal{Q}} \equiv \Pi^{(0)}_{\mathcal{Q}}$, so the linearized Eliashberg eigenvalue of the $\mathcal{P}$-only Schur operator equals that of full $\mathcal{P}\oplus\mathcal{Q}$ identically (when $K^{\mathrm{ph}}$ is supported on $\mathcal{P}$, as in Wannier-interpolated EPW). Below $T_c$, $0 \le (\Pi^{(0)}_q - \Pi_q)/\Pi^{(0)}_q = |\phi_q|^2/\Theta_q \le |\phi_q|^2 / E_{\mathrm{W}}^2$, and integrating $\frac{1}{\beta}\sum_n \frac{1}{(\omega_n^2 + \varepsilon^2)^2} = \frac{1}{4|\varepsilon|^3}$ over $|\varepsilon| \in [E_{\mathrm{W}}, E_{\max}]$ gives
   $$\int_{\mathcal{Q}} d\varepsilon\,N(\varepsilon)\,\delta\Pi_{\mathcal{Q}}(\varepsilon) = \frac{N_F \langle|\phi_{\mathcal{Q}}|^2\rangle}{4 E_{\mathrm{W}}^2}\Big[1 - (E_{\mathrm{W}}/E_{\max})^2\Big] = O\!\left(\frac{\mu^{*2}\Delta_{\max}^2}{E_{\mathrm{W}}^2}\right),$$
   guaranteeing $\|\Delta^{\mathrm{down}} - \Delta^{\mathrm{full}}\|_\infty / \|\Delta^{\mathrm{full}}\|_\infty \le C(\Delta_{\max}/E_{\mathrm{W}})^2$ (typically $10^{-8}\text{--}10^{-7}$ for $E_{\mathrm{W}} \ge 0.3\text{ eV}$). If $K^{\mathrm{ph}}$ extends unattenuated into $\mathcal{Q}$, the dropped source term is bounded by $O(\lambda \omega_{\mathrm{ph}}/(\pi E_{\mathrm{W}}))$ (or retained directly at coarse-grid cost).
2. **Exact Recovery of Static Limits & Non-Commutativity**: For constant DOS on $[-W, W]$ and static isotropic $W^{\mathrm{C}} = \mu / N_F$, $\mathcal{W}^{\mathrm{C,eff}}_{\mathcal{P}\mathcal{P}}$ reduces identically to Morel–Anderson $\mu^*(E_{\mathrm{W}}) = \mu / [1 + \mu\ln(W/E_{\mathrm{W}})]$. For anisotropic multi-sheet $W_{ss'}$, matrix Schur downfolding $\mathbf{W}_{\mathrm{eff}} = (\mathbf{I} + L\,\mathbf{W}\mathbf{D}_w)^{-1}\mathbf{W}$ does **not** commute with Fermi-surface averaging, preserving sheet-resolved repulsion anisotropy (generalizing Simonato, Katsnelson, & Rösner 2023 to multi-band dynamical screening).
3. **Dynamical Invertibility / Spectral Stability Bound**: Splitting the dynamical Coulomb convolution operator on $\mathcal{Q}$ into its repulsive instantaneous bare part and attractive retarded plasmonic part, $M_{\mathcal{Q}\mathcal{Q}} = M^{\mathrm{bare}}_{\mathcal{Q}\mathcal{Q}} - M^{\mathrm{pl}}_{\mathcal{Q}\mathcal{Q}}$ with $M^{\mathrm{bare}}_{\mathcal{Q}\mathcal{Q}} \succeq 0$ and $M^{\mathrm{pl}}_{\mathcal{Q}\mathcal{Q}} \succeq 0$, the symmetrized operator $I + S_{\mathcal{Q}} = I + (\Pi^{(0)}_{\mathcal{Q}})^{1/2} M_{\mathcal{Q}\mathcal{Q}} (\Pi^{(0)}_{\mathcal{Q}})^{1/2}$ satisfies
   $$\lambda_{\min}(I + S_{\mathcal{Q}}) \ge 1 - \lambda_{\max}\!\left((\Pi^{(0)}_{\mathcal{Q}})^{1/2} M^{\mathrm{pl}}_{\mathcal{Q}\mathcal{Q}} (\Pi^{(0)}_{\mathcal{Q}})^{1/2}\right) = 1 - \lambda^{\mathrm{pl}}_{\mathcal{Q}} > 0$$
   whenever the gapped continuum $\mathcal{Q}$ alone does not support an autonomous high-energy plasmonic instability ($\lambda^{\mathrm{pl}}_{\mathcal{Q}} < 1$).
4. **Singularity-Freeness of Inter-Window $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}$**: For any $p = (n,\mathbf{k}) \in \mathcal{P}$ and $q = (m,\mathbf{k}+\mathbf{q}) \in \mathcal{Q}$: (i) if $m \neq n$, Bloch orthogonality forces $|\langle u_{n\mathbf{k}}|u_{m,\mathbf{k}+\mathbf{q}}\rangle|^2 = O(q^2)$, canceling the $1/q^2$ Coulomb pole to a finite quantum-metric limit; (ii) if $m = n$, band continuity imposes $|\mathbf{q}| \ge (E_{\mathrm{W}} - |\varepsilon_p|)/v_{\max} > 0$. Hence $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}$ has zero $\mathbf{q}\to\mathbf{0}$ singularity and converges exponentially on coarse $\mathbf{k}_{\mathrm{c}}$ grids.

---

### 4. Theorem 3: Parity-Exact Orthogonal IR, Bandwidth Matching, Minimum-Lehmann-Norm Tikhonov Spectral Filter, and Causal NNLS-DLR

#### 4.1 Exact Parity Decomposition & Bare-Offset Splitting

Exploiting the exact kernel symmetry $K_F(1-x, -y) = K_F(x, y)$ on $x = \tau/\beta \in [0, 1], y = \omega/\omega_{\max} \in [-1, 1]$, we decompose the Lehmann SVD onto the half-domain $x \in [0, \frac{1}{2}], y \in [0, 1]$ into two decoupled **purely real** sectors:
- **Even-$i\omega_n$ / Odd-$\tau$ sector** (for $\phi, \chi, F = \phi/\Theta$): $K_{\mathrm{odd}}(x, y) = -\frac{1}{2}\frac{e^{-\Lambda x y} - e^{-\Lambda(1-x)y}}{1 + e^{-\Lambda y}}$ with real Matsubara transform $\hat{U}_l^{\mathrm{e}}(\omega_n) = -\frac{2}{s_l}\int_0^1 dy\,\frac{\omega_{\max} y}{\omega_n^2 + (\omega_{\max} y)^2} V_l^{\mathrm{e}}(y)$ on positive frequencies $\omega_n > 0$ ($r_e = O(\log\Lambda \log(1/\epsilon))$).
- **Odd-$i\omega_n$ / Even-$\tau$ sector** (for $\omega_n Z, \omega_n Z/\Theta$): $K_{\mathrm{even}}(x, y) = -\frac{1}{2}\frac{e^{-\Lambda x y} + e^{-\Lambda(1-x)y}}{1 + e^{-\Lambda y}}$ with real odd-frequency transform $\tilde{U}_l^{\mathrm{o}}(\omega_n) = \frac{2}{s_l}\int_0^1 dy\,\frac{\omega_n}{\omega_n^2 + (\omega_{\max} y)^2} V_l^{\mathrm{o}}(y)$.

Row-normalized pivoted QR selects sampling nodes with equilibrated condition numbers $O(1\text{--}7)$ up to $\Lambda = 10^7$, halving all matrix sizes and eliminating complex arithmetic. Instantaneous bare Coulomb interactions $W^{\mathrm{C}}(i\omega_m) = V^{\mathrm{bare}} + W^{\mathrm{C,ret}}(i\omega_m)$ are evaluated without cutoff error via the exact boundary functional $U_l^{\mathrm{e}}(0^+) = -\frac{1}{s_l}\int_0^1 dy\,\tanh(\Lambda y/2)\,V_l^{\mathrm{e}}(y)$ (and similarly non-decaying bare $\omega_n$ and $\phi^{\mathrm{C}}_\infty$ are separated before cross-grid spectral transfers $\omega_n^{\mathrm{o}} \leftrightarrow \omega_n^{\mathrm{e}}$).

#### 4.2 Bandwidth Matching & Minimum-Lehmann-Norm Tikhonov Spectral Filter

In imaginary-time convolution $(K * F)(\tau) = K(\tau) F(\tau)$, the spectral bandwidth of the product is additive: $\mathrm{supp}(\rho_{K*F}) \subseteq [-(\omega_K + \omega_F), +(\omega_K + \omega_F)]$, requiring the **bandwidth-matching condition** $\omega_{\max}^{\mathrm{IR}} \ge \omega_{\max}^G + \omega_{\max}^W$.

Even when bandwidth-matched, we demonstrate that standard unfiltered IR collocation $C = U_{\mathrm{matsu}} U_\tau^{-1} \operatorname{diag}(K_\tau) U_\tau U_{\mathrm{matsu}}^{-1}$ coupled to a metallic propagator $\Pi(\omega_n) \sim \pi / |\omega_n|$ (spanning $>9$ decades from $\pi k_B T$ to $\omega_{\max}$) spawns **spurious high-$l$ eigenvalues** (e.g., $+625.4, +20.3, +18.3$ against the true physical eigenvalue $+0.32160$), because collocation eigenvectors with $|c_{r_e-1}| = O(1)$ violate the Lehmann bound $|c_l| \le s_l \|\rho\|_2$ by $\sim 10^9\times$ and are amplified at the $\tau \to 0^+$ peak of $K(\tau)$. Replacing raw $K_{\mathrm{IR}}$ by the **minimum-Lehmann-norm Tikhonov filtered operator** $F_\gamma K_{\mathrm{IR}} F_\gamma$ with
$$F_\gamma = \operatorname{diag}\!\left(\frac{s_l^2}{s_l^2 + \gamma^2}\right), \qquad \gamma = 100\,\epsilon_{\mathrm{IR}}\,s_0,$$
follows directly from $\arg\min_\rho \|K\rho - f\|_2^2 + \gamma^2 \|\rho\|_2^2$ and obeys the **exact spectral error bound**
$$\|(I - F_\gamma) c\|_2 = \left(\sum_l \frac{\gamma^4 s_l^2}{(s_l^2 + \gamma^2)^2} |\langle V_l, \rho\rangle|^2\right)^{1/2} \le \frac{\gamma}{2}\,\|\rho\|_2 = 50\,\epsilon_{\mathrm{IR}}\,s_0 \|\rho\|_2$$
(using $\max_{s \ge 0} \frac{\gamma^2 s}{s^2 + \gamma^2} = \frac{\gamma}{2}$), while suppressing spurious $s_l \sim \epsilon_{\mathrm{IR}} s_0$ collocation modes by $10^{-8}$ ($F_\gamma^2$) and eliminating high-$l$ blowup without ad-hoc coefficient clipping.

#### 4.3 Causal Nonnegative-Spectrum DLR (NNLS-DLR) & Exact Real-Axis s-qpGW Projection

To implement Spataru *et al.*'s (2026) superconducting quasiparticle $GW$ projection $\tilde{\phi}^{\mathrm{C}}_{n\mathbf{k}} = \Re\phi^{\mathrm{C}}_{n\mathbf{k}}(E^{\mathrm{QP}}_{n\mathbf{k}})$ without ill-conditioned Padé continuation, we provide two complementary causal mechanisms: (i) **Causal NNLS-DLR continuation** of Matsubara data $\phi^{\mathrm{C,ret}}(i\omega_n) = \sum_p c_p \frac{\Omega_p^2}{\omega_n^2 + \Omega_p^2}$ with $c_p \ge 0$ (enforcing fluctuation-dissipation spectral positivity via Tikhonov-regularized NNLS, eliminating spurious gap poles); and (ii) **Direct Real-Axis IR-Spectral Projection** from the causal bosonic pole representation of $W^{\mathrm{C,ret}}$, evaluating the exact Matsubara residue sum
$$\Re\left[\frac{1}{\beta}\sum_m \frac{\omega_p^2}{\omega_p^2 - (E + i\eta - i\omega_m)^2}\,\frac{1}{\omega_m^2 + \omega_y^2}\right] = \frac{\omega_p}{4\omega_y}\tanh\!\left(\frac{\beta\omega_y}{2}\right)\left[\frac{\omega_y + \omega_p - E}{(\omega_y + \omega_p - E)^2 + \eta^2} + \frac{\omega_y + \omega_p + E}{(\omega_y + \omega_p + E)^2 + \eta^2}\right]$$
directly against $V_l^{\mathrm{e}}(y)$ without ill-posed analytic continuation.

---

### 5. Theorem 4: Combined Complexity and Memory Scaling

For a fine Brillouin-zone mesh $N_{\mathbf{k}}^{\mathrm{f}}$, coarse mesh $N_{\mathbf{q}}^{\mathrm{c}}$, active Wannier dimension $N_{\mathrm{W}}$ (truncated pairs $N_{\mathrm{pair}}$) vs. full-bandwidth Wannier dimension $N_{\mathrm{W}}^{\mathrm{full}}$, and frequency count $N_{\mathrm{IR}} = O(\log(\beta\omega_{\max})\log(1/\epsilon))$ vs. uniform $N_{\mathrm{unif}} = \lceil\beta\omega_{\max}/(2\pi)\rceil$:
- **Coarse-$W$ storage**: reduced from $\mathcal{O}(N_{\mathbf{q}}^{\mathrm{c}} N_{\mathrm{unif}} (N_{\mathrm{W}}^{\mathrm{full}})^4)$ to $\mathcal{O}(N_{\mathbf{q}}^{\mathrm{c}} N_{\mathrm{IR}} N_{\mathrm{pair}}^2)$.
- **One-time $\mathcal{Q}$-continuum Schur downfolding**: $\mathcal{O}((N_{\mathcal{Q}}^{\mathrm{c}} N_{\mathrm{IR}})^3)$ (or $\mathcal{O}(N_{\mathcal{Q}}^{\mathrm{c}} N_{\mathrm{pair}}^2 N_{\mathrm{IR}}^3)$ in low-rank pair form), completely independent of $N_{\mathbf{k}}^{\mathrm{f}}$ and $T \ll E_{\mathrm{W}}$.
- **Per-iteration fine-grid cost**: reduced from $\mathcal{O}(N_{\mathbf{k}}^{\mathrm{f}}\log N_{\mathbf{k}}^{\mathrm{f}}\, N_{\mathrm{unif}}\log N_{\mathrm{unif}}\, (N_{\mathrm{W}}^{\mathrm{full}})^2)$ to $\mathcal{O}(N_{\mathbf{k}}^{\mathrm{f}}\log N_{\mathbf{k}}^{\mathrm{f}}\, N_{\mathrm{IR}} N_{\mathrm{W}}^2 + N_{\mathbf{k}}^{\mathrm{f}} N_{\mathrm{IR}} N_{\mathrm{pair}}^2)$.

---

## Verification

All theorems, error bounds, scaling exponents, and published-parameter benchmarks are verified by the self-contained script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero external imports, zero network calls), executed cleanly from `/tmp` with exit code `0` in **`~25 s`**.

*Scope disclaimer*: Sections `[1]`–`[4]` verify the proved mathematical identities and convergence/stability bounds directly. Sections `[5A]` and `[5B]` evaluate our W-DAME solver on multi-scale single-band and 3-sheet models **parameterized from published DFT/$GW$/EPW/TDDFT values** (Davydov *et al.* 2020; Pellegrini *et al.* 2023; Spataru *et al.* 2026; Heil *et al.* 2017; Cudazzo *et al.* 2016) rather than live plane-wave DFT/DFPT calculations.

### 1. Theorem 1A Verification (3D Al & 2D Monolayer Needle Singularity + Active/Rest FFT)

- **3D Al** ($r_s = 2.07$, $a = 4.04\,\text{\AA}$, $T = 1.18\text{ K}$): $k_F = 1.752\,\text{\AA}^{-1}$, $v_F = 13.35\text{ eV}\cdot\text{\AA}$, $q_{\mathrm{TF}} = 2.053\,\text{\AA}^{-1}$, $\Omega_p = 15.83\text{ eV}$; lowest bosonic Matsubara frequency $\omega_1 = 0.6389\text{ meV}$, needle width $q_*(\omega_1) = 4.786\times 10^{-5}\,\text{\AA}^{-1}$, coarse-grid ratio $\Delta q(8^3)/q_* = \mathbf{4062.2\times}$.
  - Measured needle spike $\lim_{q\to 0}[W - W^{\mathrm{M}}]/W(0,0) = \mathbf{1.80000107}$ (analytic $9/5 = 1.79999999$).
  - Coarse-grid interpolation error: naive $W - W^{\mathrm{M}}$ fails at **`0.8113`** $W(0,0)$ across $N_c \in \{8, 16, 32\}$ (even supplying the exact $q=0$ limit gives `0.6552`–`0.6550`), whereas Active/Rest factorization achieves max relative error **`8.12e-12`** ($N_c = 8$) and **`2.13e-16`** ($N_c = 16, 32$).
- **2D metallic monolayer** ($v_F = 3.5\text{ eV}\cdot\text{\AA}$, $q_{\mathrm{TF}}^{\mathrm{2D}} = 2.0\,\text{\AA}^{-1}$):
  - At $T = 5.7\text{ K}$ ($\eta = 1134.1$): bare $1/q$ subtraction leaves **`-2.570e+06`** $W_{00}$ (analytic $-2\eta^2 = -2.572\times 10^6$).
  - Plasmon-subtracted ridge $[W - W^{\mathrm{pl}}]/W_{00}$ at $x_{\mathrm{peak}}$: **`1.477466`** ($5.7\text{ K}$) $\to$ **`1.497572`** ($0.2\text{ K}$, analytic $3/2 = 1.500000$).
- **FFT active-space polarizability $\mathbf{X}^{\mathrm{A}}$** (2-orbital 2D hexagonal lattice, $12\times 12$, 6 Wannier pairs): max error vs. direct $\mathbf{k}$-sum **`1.04e-17`**, Hermiticity **`2.60e-18`**, $\min\mathrm{eig}(-\mathbf{X}^{\mathrm{A}}) = \mathbf{+8.75\times 10^{-4}} > 0$.

### 2. Theorem 1B Verification (3D Layered 2H-NbS$_2$ & 2D Monolayer Range Separation)

- **3D layered hexagonal 2H-NbS$_2$** ($a = 3.28\,\text{\AA}$, $c = 11.38\,\text{\AA}$, $\Omega = 106.04\,\text{\AA}^3$, $\boldsymbol{\epsilon}^{\mathrm{R}} = \mathrm{diag}(14, 14, 5.5)$):
  - Periodicity error: `7.85e-17` (exact), `3.15e-15` (LR).
  - $\mathbf{q}\to\mathbf{0}$ directional jump ($x$ vs. $z$) in Diag Nb–S (1–3): **`0.04342 eV`** WITHOUT $C_{\mathrm{disp}}$ (analytic `0.04342 eV`) vs. **`3.73e-09 eV`** WITH $C_{\mathrm{disp}}$.
  - Gauge covariance under $\mathbf{S} = 2\mathbf{a}_1 + \mathbf{a}_2$: **`3.05e-16`** WITH center phase vs. **`2.19e-01`** WITHOUT.
  - Real-space decay $|W^{\mathrm{R,SR}}(n\mathbf{a}_1)|$ ($n = 1, 2, 4, 6$): monopole-only $p=0$ decays as $R^{-2.26}$ (`1.58e-04` at $n=6$), while $p=2 + C_{\mathrm{disp}} + f^{(2)}$ decays as **$R^{-5.10}$** (`2.06e-06` at $n=6$, **$76.5\times$ smaller**).

| System & Channel | Method | $L_\infty$ ($N_q=4$ or $8$) | $L_\infty$ ($N_q=8$ or $16$) | $L_\infty$ ($N_q=12$ or $32$) | Asymptotic Rate |
|---|---|---:|---:|---:|---:|
| 3D 2H-NbS$_2$ Diag Nb–S (1–3) | Unsplit ($p=-1$) | `9.15e+03` | `9.15e+03` | `9.15e+03` | $N_q^{-0.00}$ |
| 3D 2H-NbS$_2$ Diag Nb–S (1–3) | Monopole ($p=0,1$) | `5.28e-02` | `3.74e-02` | `3.69e-02` | $N_q^{-0.03}$ |
| 3D 2H-NbS$_2$ Diag Nb–S (1–3) | $p=2$ (no $C_{\mathrm{disp}}$) | `5.17e-02` | `4.63e-02` | `4.58e-02` | $N_q^{-0.03}$ |
| **3D 2H-NbS$_2$ Diag Nb–S (1–3)** | **$p=2 + C_{\mathrm{disp}} + f^{(2)}$** | **`4.80e-02`** | **`6.55e-04`** | **`1.36e-04`** | **$N_q^{-3.87}$** |
| 3D 2H-NbS$_2$ Off-diag (1–2) | Monopole ($p=0$) | `1.40e+01` | `1.40e+01` | `1.40e+01` | $N_q^{-0.00}$ |
| **3D 2H-NbS$_2$ Off-diag (1–2)** | **$p=2 + C_{\mathrm{disp}} + f^{(2)}$** | **`1.04e-02`** | **`1.41e-03`** | **`7.37e-04`** | **$N_q^{-1.60}$** |
| 3D 2H-NbS$_2$ Off-diag (2–2) | $p \le 1$ | `5.27e-02` | `5.26e-02` | `5.24e-02` | $N_q^{-0.01}$ |
| **3D 2H-NbS$_2$ Off-diag (2–2)** | **$p=2 + C_{\mathrm{disp}} + f^{(2)}$** | **`8.28e-03`** | **`8.03e-04`** | **`1.41e-04`** | **$N_q^{-4.30}$** |
| 2D Monolayer RK (1–1) | Bare $1/q$ only (Lihm 2026) | `1.29e+02` | `1.29e+02` | `1.29e+02` | $N_q^{-0.00}$ |
| 2D Monolayer RK (1–1) | RK $p=2$ (plain Gaussian) | `9.38e-02` | `4.98e-02` | `2.11e-02` | $N_q^{-1.24}$ |
| **2D Monolayer RK (1–1)** | **RK $p=2$ (super-smooth $f^{(2)}$)** | **`5.90e-02`** | **`2.64e-02`** | **`7.85e-03`** | **$N_q^{-1.75}$** |

### 3. Theorem 2 Verification (Schur-Complement High-Energy Continuum Downfolding)

- **Exact static Morel–Anderson limit** (Al, $\mu = 0.25, W/E_{\mathrm{W}} = 10$): Schur $\mu^* = \mathbf{0.158665053346}$, exact MA $= 0.158665053346$, error **`0.00e+00`**.
- **2H-NbS$_2$ matrix Schur vs. scalar MA non-commutativity**: matrix Schur yields $\mu^*_s = [0.2668, 0.2454, 0.1369]$ ($\Gamma_1/K = 1.95\times$ anisotropy), $\langle\mu^*\rangle_{\mathrm{mat}} = \mathbf{0.19003}$ vs. naive FS-averaged scalar MA $\mathbf{0.19994}$.
- **Full nonlinear dynamical $\mathcal{P}\oplus\mathcal{Q}$ vs. Schur $\mathcal{P}$-only** ($[-50, +50]\text{ eV}$, $T = 0.5\text{ K}$, 1.09 eV + 18 eV plasmons, 6.5 meV + 35 meV phonons):
  - $E_{\mathrm{W}} = 0.3\text{ eV}$: rel err **`5.41e-08`** ($\ll (\Delta_{\max}/E_{\mathrm{W}})^2 = 2.80\times 10^{-4}$), $\lambda_{\min}(I+S_{\mathcal{Q}}) = 0.8486 \ge 1 - \lambda_{\mathcal{Q}}^{\mathrm{pl}} = 0.3343$.
  - $E_{\mathrm{W}} = 0.5\text{ eV}$: rel err **`4.90e-08`** ($\ll 9.82\times 10^{-5}$), $\lambda_{\min} = 0.8706 \ge 0.4512$.
  - $E_{\mathrm{W}} = 1.0\text{ eV}$: rel err **`3.51e-08`** ($\ll 2.39\times 10^{-5}$), $\lambda_{\min} = 0.8988 \ge 0.5982$.
  - $E_{\mathrm{W}} = 2.0\text{ eV}$: rel err **`2.07e-08`** ($\ll 5.86\times 10^{-6}$), $\lambda_{\min} = 0.9250 \ge 0.7301$.
  - Direct nonlinear $\mathcal{Q}$-propagator defect ($|\phi_{\mathcal{Q}}| = 0.424\text{ meV}$): `[7.19e-07, 1.80e-07, 4.49e-08, 1.12e-08]` across $E_{\mathrm{W}} \in \{0.25, 0.5, 1.0, 2.0\}\text{ eV}$, scaling as **$E_{\mathrm{W}}^{-2.000}$**.
- **Linearized eigenvalue at $T = 5.0\text{ K}$**: Full $(\mathcal{P}\oplus\mathcal{Q})$ `1.678459730443` vs. Schur $(\mathcal{P}\text{-only})$ `1.678459730443` (diff **`4.00e-15`**).
- **Exponential coarse-grid convergence in $\mathcal{Q}$**: $\|M_{\mathrm{eff}} - M_{\mathrm{ref}}\|/\|M_{\mathrm{ref}}\|$ for $n_{\mathcal{Q}} \in \{4, 6, 8, 12, 16, 24\}$ = `[2.37e-02, 5.24e-03, 8.61e-04, 4.23e-05, 2.75e-06, 5.67e-09]`.
- **Phonon-leakage bound** ($K^{\mathrm{ph}}$ extending into $\mathcal{Q}$ at $E_{\mathrm{W}} = 1.0\text{ eV}$): relative gap shift `1.81e-02` (analytic scale $\lambda\omega_{\mathrm{ph}}/(\pi E_{\mathrm{W}}) = 1.63\times 10^{-2}$).
- **Inter-window Bloch orthogonality**: $|\langle u_{0,\mathbf{k}}|u_{1,\mathbf{k}+\mathbf{q}}\rangle|^2/q^2 \to \mathbf{0.002347}$ smoothly for $q \in [10^{-5}, 10^{-2}]$.

### 4. Theorem 3 Verification (Parity-IR, Bandwidth Matching, Tikhonov Filter & Causal NNLS-DLR)

- **Logarithmic scaling & compression** ($\omega_{\max} = 200\text{ eV}, \epsilon = 10^{-10}$): for $\Lambda = 10^3, 10^4, 10^5, 10^6, 10^7$ ($T = 2321\text{ K}$ down to $0.232\text{ K}$), $r_e = \mathbf{26, 37, 48, 58, 69}$ (+10–11 per decade), equilibrated condition numbers $1.6\text{--}6.9$, achieving **`23,065.9x` compression** at $\Lambda = 10^7$.
- **Bandwidth-matching ablation** ($15\text{ eV} + 20\text{ eV} = 35\text{ eV}$ product support at $T = 0.2\text{ K}$): under-matched `22 eV` ($r_e = 60$) gives max relative error **`1.59e-03`** vs. matched `45 eV` ($r_e = 63$, $+3$ points) giving **`5.39e-09`** ($2.95\times 10^5\times$ reduction).
- **Minimum-Lehmann-norm Tikhonov spectral filter ablation** ($T = 0.5\text{ K}, E_{\max} = 50\text{ eV}, \omega_{\mathrm{pl}} = 18\text{ eV}$):
  - $(\omega_{\max}=100, \epsilon=10^{-9})$: UNFILTERED top eig **`625.398`** (spurious) $\to$ FILTERED **`0.32160`** (exact), acc `6.94e-08`.
  - $(\omega_{\max}=200, \epsilon=10^{-9})$: UNFILTERED **`20.282`** (spurious) $\to$ FILTERED **`0.32160`** (exact), acc `6.91e-08`.
  - $(\omega_{\max}=200, \epsilon=10^{-10})$: UNFILTERED **`18.324`** (spurious) $\to$ FILTERED **`0.32160`** (exact), acc `7.29e-09`.
- **Causal NNLS-DLR vs. 30-pt Padé real-axis continuation** ($\Re\phi^{\mathrm{C}}(E^{\mathrm{QP}})$ on $[0, 0.90]\text{ eV}$, 5 poles in $[1.09, 18]\text{ eV}$):
  - Noiseless: NNLS-DLR `1.12e-03` (10 causal poles), Padé `8.09e-03`.
  - Under $10^{-5}$ relative noise: NNLS-DLR **`6.14e-03`** (**`1.03e-05`** at $E_F$) vs. Padé **`1.05e+00`** (**`171.4x` more accurate**).

### 5. Published-Parameter Benchmarks & Theorem 4 Complexity Audit

#### 5A. 3D Elemental Superconductors (Al, Pb, Nb)

| Metal | Static RPA $T_c$ | s-GW ($Z^c=0$) | s-GW ($Z_0^c$) | Causal s-qpGW | KO Vertex ($\Delta T_c$) | Published Refs (Davydov 2020; Pellegrini 2023; Spataru 2026) |
|---|---:|---:|---:|---:|---:|---|
| **Al** | **1.12 K** | **7.41 K** | **2.57 K** (`0.31`) | **0.93 K** | **0.82 K** (`-26.2%`) | Exp `1.18 K`; Dav20 stat `0.9`, noZc `7.6`, sGW `2.5` (`0.31`), Hyb `0.7`; Pell23 stat `1.03`, KO `-32.7%` |
| **Pb** | **6.84 K** | **8.99 K** | **6.66 K** (`0.30`) | **6.74 K** | **6.65 K** (`-2.8%`) | Exp `7.20 K`; Dav20 stat `6.9`, noZc `9.7`, sGW `8.2` (`0.29`), Hyb `6.7`; Pell23 stat `6.85`, KO `-4.1%` |
| **Nb** | **15.02 K** | **40.71 K** | **17.82 K** (`0.48`) | **14.80 K** | **14.70 K** (`-2.1%`) | Exp `9.20 K`; Dav20 stat `13.3`, noZc `41.9`, sGW `23.2` (`0.33`); Spat26 stat `13.5`, sGW `23.5`, sqpGW `14.0` |

#### 5B. Flagship Layered Multi-Sheet Anisotropic Superconductor: 2H-NbS$_2$

Parameterized strictly from Heil *et al.* (2017) ($\lambda_s = [0.951, 1.030, 1.841]$, $\langle\lambda\rangle = 1.460$; anti-correlated $\mu_s = [0.541, 0.502, 0.249]$, $\langle\mu\rangle = 0.371$; soft $6.5\text{ meV}$ + optical $35\text{ meV}$ phonons; experimental STS gap ratio $\Delta_K/\Delta_\Gamma = 0.97/0.53 = 1.83$, Heil LDA $T_c = 18.6\text{ K}$) and Cudazzo *et al.* (2016) ($1.09\text{ eV}$ intraband plasmon + $18\text{ eV}$ bulk valence plasmon):

| Regime | Coulomb Treatment | $T_c$ (K) | $\Delta_s(0.5\text{ K})$ (meV) $[S_{\Gamma 1}, S_{\Gamma 2}, S_K]$ | $\Delta_K / \Delta_\Gamma$ (Exp: `1.83`) |
|---|---|---:|---|---:|
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | Scalar $\mu^* = 0.20$ (Heil 2017) | 20.69 | `[2.071, 2.252, 3.781]` | 1.7497 |
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | Isotropic $\langle\mu\rangle=0.37$ + Schur | 18.97 | `[2.137, 2.321, 3.868]` | 1.7355 |
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | **Anisotropic Static $W^{\mathrm{C}}(0)$ + Schur** | **21.11** | **`[2.160, 2.458, 4.347]`** | **1.8827** |
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | Anisotropic Dynamical s-GW ($Z_0^c=0.14$) | 20.58 | `[2.108, 2.379, 4.218]` | 1.8798 |
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | **Anisotropic Causal-DLR s-qpGW** | **21.02** | **`[2.150, 2.448, 4.327]`** | **1.8823** |
| Narrow Nb-$d$ ($E_c=2.0\text{ eV}$) | **Anisotropic KO Vertex (+31.7%)** | **19.87** | **`[1.988, 2.281, 4.073]`** | **1.9082** |
| Extended ($E_c=15.0\text{ eV}$) | Isotropic $\langle\mu\rangle=0.37$ + Schur | 21.74 | `[2.615, 2.813, 4.475]` | 1.6490 |
| Extended ($E_c=15.0\text{ eV}$) | **Anisotropic Static $W^{\mathrm{C}}(0)$ + Schur** | **23.36** | **`[2.644, 2.938, 4.841]`** | **1.7343** |
| Extended ($E_c=15.0\text{ eV}$) | Anisotropic Dynamical s-GW ($Z_0^c=0.22$) | 23.72 | `[2.815, 3.067, 4.884]` | 1.6607 |
| Extended ($E_c=15.0\text{ eV}$) | **Anisotropic Causal-DLR s-qpGW** | **23.22** | **`[2.623, 2.916, 4.810]`** | **1.7369** |
| Extended ($E_c=15.0\text{ eV}$) | **Anisotropic KO Vertex (+31.7%)** | **22.44** | **`[2.526, 2.815, 4.642]`** | **1.7381** |

In both bandwidth regimes, replacing the isotropic FS-averaged $\langle\mu\rangle = 0.37$ with anti-correlated anisotropic $W^{\mathrm{C}}$ systematically widens $\Delta_K/\Delta_\Gamma$ by $+5.2\%$ to $+8.5\%$ (toward and slightly past the STS ratio $1.83$) while increasing $T_c$ by $+7.5\%$ to $+11.3\%$ due to reduced repulsion on the dominant $S_K$ sheet; in the extended continuum, spurious s-GW bulk-plasmon enhancement on the $\Gamma$ hotspots narrows $\Delta_K/\Delta_\Gamma$ ($1.734 \to 1.661$), which causal s-qpGW restores ($1.737$), while KO vertex corrections suppress $T_c$ and widen $\Delta_K/\Delta_\Gamma$ further.

#### 5C. Theorem 4 Complexity & Memory Audit

- **Al** ($T = 0.2\text{ K}, \omega_{\max} = 200\text{ eV}, 96^3$ fine, $8^3$ coarse, $N_{\mathrm{W}}=4, N_{\mathrm{pair}}=16$ vs. $N_{\mathrm{W}}^{\mathrm{full}}=150$): frequency compression $1{,}846{,}917 \to 69$ (**`26,767x`**); 4-index $W$ tensor compression `1,977,539x`; coarse-$W$ RAM `7.66e+09 GB` $\to$ **`0.1447 GB`** (`5.29e+10x`); fine-grid FLOPs/iter `1.51e+19` $\to$ **`3.49e+10`** (**`4.33e+08x`** speedup).
- **2H-NbS$_2$** ($T = 0.5\text{ K}, \omega_{\max} = 120\text{ eV}, 60\times 60\times 12$ fine, $8\times 8\times 4$ coarse, $N_{\mathrm{W}}=22, N_{\mathrm{pair}}=48$ vs. $N_{\mathrm{W}}^{\mathrm{full}}=180$): frequency compression $443{,}260 \to 63$ (**`7,036x`**); 4-index $W$ compression `455,625x`; coarse-$W$ RAM `1.91e+09 GB` $\to$ **`0.5945 GB`** (`3.21e+09x`); fine-grid FLOPs/iter `1.79e+17` $\to$ **`2.66e+10`** (**`6.75e+06x`** speedup).

---

## Sources

Only primary sources directly downloaded, opened, and inspected are listed below:

1. L. Boeri *et al.* (Sec. 17: E. R. Margine), *The 2021 room-temperature superconductivity roadmap*, J. Phys.: Condens. Matter **34**, 183002 (2022), Sec. 17.2, pp. 35–36. DOI: `10.1088/1361-648x/ac2864` (<https://doi.org/10.1088/1361-648x/ac2864>).
2. H. Mori, T. Nomoto, R. Arita, and E. R. Margine, *Efficient anisotropic Migdal–Eliashberg calculations with the Intermediate Representation basis and Wannier interpolation*, Phys. Rev. B **110**, 064505 (2024). arXiv: `2404.11528` (<https://arxiv.org/abs/2404.11528>).
3. J.-M. Lihm, M. Rösner, C. E. Dreyer, M. Stengel, and S. Poncé, *Unifying dynamical electron-electron and electron-phonon interactions from first principles* (2026). arXiv: `2610.41091` (<https://arxiv.org/abs/2610.41091>).
4. C. D. Spataru, R. Renskers, and E. R. Margine, *Quasiparticle GW for superconductors: Toward a unified treatment of electron-phonon and electron-plasmon pairing*, Phys. Rev. B **114**, 094501 (2026). arXiv: `2605.21700` (<https://arxiv.org/abs/2605.21700>).
5. C. Heil, S. Poncé, H. Lambert, M. Schlipf, E. R. Margine, and F. Giustino, *Origin of superconductivity and latent charge density wave in NbS$_2$*, Phys. Rev. Lett. **119**, 087003 (2017) (manuscript + supplemental material). arXiv: `1708.01487` (<https://arxiv.org/abs/1708.01487>).
6. P. Cudazzo, E. Müller, C. Habenicht, M. Gatti, H. Berger, M. Knupfer, A. Rubio, and S. Huotari, *Negative plasmon dispersion in 2H-NbS$_2$ beyond the charge-density-wave interpretation*, New J. Phys. **18**, 103050 (2016). DOI: `10.1088/1367-2630/18/10/103050` (<https://doi.org/10.1088/1367-2630/18/10/103050>).
7. A. Davydov, A. Sanna, C. Pellegrini, J. K. Dewhurst, S. Sharma, and E. K. U. Gross, *Ab initio theory of plasmonic superconductivity within the Eliashberg and density-functional formalisms*, Phys. Rev. B **102**, 214508 (2020). arXiv: `2007.12886` (<https://arxiv.org/abs/2007.12886>).
8. C. Pellegrini, C. Kukkonen, and A. Sanna, *Calculations of critical temperatures in conventional superconductors: beyond the random phase approximation*, Phys. Rev. B **108**, 064511 (2023). arXiv: `2304.14682` (<https://arxiv.org/abs/2304.14682>).
9. R. Akashi and H. Shinaoka, *Uniform electron benchmark for the first-principles $GW_0$-Eliashberg theory*, Phys. Rev. B **113**, 014515 (2026). arXiv: `2508.13779` (<https://arxiv.org/abs/2508.13779>).
10. T. Wang, T. Nomoto, Y. Nomura, H. Shinaoka, J. Otsuki, T. Koretsune, and R. Arita, *Efficient ab initio Migdal-Eliashberg calculation considering the retardation effect in phonon-mediated superconductors*, Phys. Rev. B **102**, 134503 (2020). arXiv: `2004.08591` (<https://arxiv.org/abs/2004.08591>).
11. J. Kaye, K. Chen, and O. Parcollet, *Discrete Lehmann representation of imaginary time Green's functions*, Phys. Rev. B **105**, 235115 (2022). arXiv: `2107.13094` (<https://arxiv.org/abs/2107.13094>).
12. S. Poncé, M. Royo, M. Gibertini, N. Marzari, and M. Stengel, *Accurate prediction of Hall mobilities in two-dimensional materials through gauge-covariant quadrupolar contributions*, Phys. Rev. Lett. **130**, 166301 (2023). arXiv: `2207.10187` (<https://arxiv.org/abs/2207.10187>).
13. M. Simonato, M. I. Katsnelson, and M. Rösner, *Revised Tolmachev-Morel-Anderson pseudopotential for layered conventional superconductors with nonlocal Coulomb interaction*, Phys. Rev. B **108**, 064513 (2023). arXiv: `2209.00600` (<https://arxiv.org/abs/2209.00600>).
14. H. Lee *et al.*, *Electron-phonon physics from first principles using the EPW code*, npj Comput. Mater. **9**, 156 (2023). arXiv: `2302.08085` (<https://arxiv.org/abs/2302.08085>).
15. R. Lucrezi, P. P. Ferreira, S. Hajinazar, H. Mori, H. Paudyal, E. R. Margine, and C. Heil, *Full-bandwidth anisotropic Migdal-Eliashberg theory and its application to superhydrides*, Commun. Phys. **7**, 33 (2024). arXiv: `2310.00056` (<https://arxiv.org/abs/2310.00056>).
16. M. Rösner, E. Şaşıoğlu, C. Friedrich, S. Blügel, and T. O. Wehling, *Wannier Function Approach to Realistic Coulomb Interactions in Layered Materials and Heterostructures*, Phys. Rev. B **92**, 085102 (2015). arXiv: `1504.05230` (<https://arxiv.org/abs/1504.05230>).
17. K. Merkel and F. Ortmann, *Linear Scaling Approach for Optical Excitations Using Maximally Localized Wannier Functions*, J. Phys.: Mater. **7**, 015001 (2024). arXiv: `2309.06834` (<https://arxiv.org/abs/2309.06834>).
18. E. Kogler *et al.*, *IsoME: Streamlining High-Precision Eliashberg Calculations* (2025). arXiv: `2503.03559` (<https://arxiv.org/abs/2503.03559>).
19. Z.-H. Cui, J. Sous, A. J. Millis, and D. R. Reichman, *Self-consistent GW theory for superconductivity in SrTiO$_3$* (2026). arXiv: `2607.18757` (<https://arxiv.org/abs/2607.18757>).
20. J. Berges, S. Poncé, A. Caserta, N. Marzari, and T. Chiarotti, *Unified treatment of local dynamical interactions in correlated metals using Eliashberg theory* (2026). arXiv: `2610.09656` (<https://arxiv.org/abs/2610.09656>).

---

## Comparison with known results

- **Earlier Physics Commons submissions**: Zero prior submissions exist for PC-001903 (verified via GitHub Issues search of `OpenRSI-Foundation/physics-commons`; the single lexical hit, issue `#10186`, concerns unrelated problem PC-15810 referencing `arXiv:1903.09439`).
- **Versus Mori *et al.* (PRB 2024, `2404.11528`)**: Mori *et al.* paired EPW Wannier e–ph interpolation with IR Matsubara compression down to $0.2\text{ K}$, but approximated Coulomb repulsion by a scalar static $\mu_{\mathrm{C}}/N_F$ (costing 59,000 core-hours for Al on a $96^3$ outer grid) and required an ad-hoc IR cutoff $\epsilon_{\mathrm{cut}} = 10^{-5}$ for high-$l$ instability. W-DAME replaces scalar static $\mu_{\mathrm{C}}$ with full anisotropic dynamical $W^{\mathrm{C}}_{n\mathbf{k},n'\mathbf{k}'}(i\omega_m)$, eliminates the dense outer-window $\mathbf{k}_{\mathrm{C}}$-grid via exact coarse-grid Schur downfolding (Theorem 2, error $\sim 10^{-8}$), and replaces ad-hoc coefficient clipping with bandwidth matching plus the proved minimum-Lehmann-norm Tikhonov spectral filter (Theorem 3).
- **Versus Lihm *et al.* (Oct 2026, `2610.41091`)**: Lihm *et al.* introduced an active/rest DFPT+A framework for low-energy ($\lesssim 1\text{ eV}$) screening using a static rest interaction $W^{\mathrm{p}}$ and 1D cubic splines along $\mathbf{q}$-paths, explicitly leaving 2D/3D anisotropic Wannier interpolation of $W$, dynamical rest screening above $\sim 1\text{ eV}$, and Eliashberg downfolding open. W-DAME keeps $\mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m)$ fully dynamical up to hundreds of eV, proves the metallic needle obstruction ($9/5$ in 3D; $-2\eta^2$ and $3/2$ in 2D) and the 3D $O(q^0)$ dielectric spatial-dispersion jump, constructs the 2D/3D gauge-covariant $p=2 + C_{\mathrm{disp}} + f^{(2)}$ Wannier interpolation scheme (improving $L^\infty$ error by $337\times\text{--}19{,}000\times$ in 3D and $16{,}400\times$ over Lihm Eq. 32 bare $1/q$ subtraction in 2D), and couples it directly to Schur-downfolded anisotropic Eliashberg theory.
- **Versus Spataru, Renskers, & Margine (PRB Aug 2026, `2605.21700`)**: Spataru *et al.* introduced s-qpGW to cure the spurious bulk-plasmon $T_c$ overshoot of s-GW, but used analytical homogeneous Lindhard/Dirac dielectric models (omitting Wannier interpolation of *ab initio* $W$), uniform Matsubara cutoffs, and noise-sensitive Padé continuation. W-DAME embeds anisotropic s-qpGW alongside full s-GW and Kukkonen–Overhauser $W^{\mathrm{KO}}$ inside a unified Wannier-interpolated Parity-IR framework, replacing Padé with causal NNLS-DLR ($171.4\times$ lower noise error) and direct real-axis spectral projection.
- **Versus Davydov *et al.* (PRB 2020, `2007.12886`), Pellegrini *et al.* (PRB 2023, `2304.14682`), and Akashi & Shinaoka (PRB 2026, `2508.13779`)**: All three are strictly isotropic (energy-averaged or homogeneous electron gas). W-DAME generalizes dynamical RPA, quasiparticle-projected dynamical screening, and KO vertex corrections to fully band- and momentum-resolved anisotropic superconductors such as 2H-NbS$_2$, while providing an analytic mathematical explanation and provably bounded cure for the high-$l$ IR instability observed in Akashi & Shinaoka (2026).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-034 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
