## Result

For a mobile impurity of mass $m_I$ immersed at $T \to 0$ in a homogeneous, dilute, weakly repulsive three-dimensional atomic BEC of bosons of mass $m_B$, density $n$, characteristic wavenumber $k_n = (6\pi^2 n)^{1/3}$, reduced mass $m_r = m_I m_B / (m_I + m_B)$, reduced-mass fraction $\eta_m \equiv m_r/m_B = \alpha/(1+\alpha)$ ($\alpha = m_I/m_B$), energy unit $E_n = \hbar^2 k_n^2 / (4 m_r)$, and boson–boson scattering length $a_B > 0$ ($n a_B^3 \ll 1$), our three-pillar model (self-stabilized static and real-time 3D modified Gross–Pitaevskii dynamics with Bogoliubov-squeezed BEC vacuum overlap, thermodynamic-limit contour-rotated two-channel Bogoliubov–Faddeev–STM Green's function within the 2-excitation subspace at $\eta = 0^+$ combined with two-channel Bogoliubov–Fröhlich multi-boson dressing, and a vacuum-type hyperspherical unitarity-bound three-body recombination estimate) predicts that **a sharp quasiparticle peak with appreciable spectral weight ($Z \gtrsim 0.2$) and linewidth small compared to its energy shift ($\hbar\Gamma/|E| \ll 1$) survives at strong coupling $k_n |a| > 1$ (including exact unitarity $1/a = 0$) only inside three quantitatively delimited physical regimes**—and breaks down outside them:

1. **Regime I — Sharp attractive polaron across $-1 \le 1/(k_n a) \le 0$ (including unitarity $1/a = 0$) on broad Feshbach resonances ($k_n R^* \ll 1$):**
   - **Lossless Hamiltonian spectrum (zero phenomenological damping):** In the lossless single-channel modified GPE Hamiltonian ($\eta_* = 0$), the attractive polaron is the ground state below the Bogoliubov excitation continuum, so its coherent pole has **strictly zero intrinsic Hamiltonian linewidth** ($\Gamma_{\rm int} = 0$):
     $$A_{\rm lossless}(\omega) = Z_{\rm Bog\text{-}GP}\,\delta(\omega - E_{\rm st}) + A_{\rm inc}(\omega).$$
     Incorporating the Bogoliubov squeezing of the weakly repulsive BEC vacuum (omitted in bare coherent-state GPE overlaps) increases the orthogonality-catastrophe (OC) exponent $|\ln Z|$ by the mass-dependent factor $\mathcal{I}(\eta_m)/(\sqrt{2}\pi) \in [1.273, \infty)$ ($1.461$ for $\alpha = 1$), yielding the potential-universal unitary residue scaling law (verified to $\le 4.2 \times 10^{-4}$ relative agreement in $E_{\rm st}$ and $Z_{\rm Bog\text{-}GP}$ between Pöschl–Teller and Gaussian potentials across $1/(k_n a) \in \{-1.0, -0.5, 0.0\}$ at matched Massignan range $R$):
     $$-\ln Z_{\rm Bog\text{-}GP}(1/a=0) \simeq \mathcal{I}(\eta_m)\, N_{\bar\xi}\, \delta^{2/3}\!\left(1 - \frac{5}{3\sqrt{2}}\delta^{1/3}\right)^2, \qquad \mathcal{I}(\eta_m) = 4\int_0^\infty \frac{\sqrt{u + 2/\eta_m}}{(u+2)^2}\,du,$$
     where $\bar\xi = (8\pi n a_B \eta_m)^{-1/2}$, $N_{\bar\xi} = n\bar\xi^3$, and $\delta = R/\bar\xi$.
   - **Direct computation across negative $1/(k_n a) \in [-1, 0]$ ($\alpha = 1$, $k_n R = 0.0315$, $r_0 = 0.03$):** Static Bogoliubov-squeezed GPE, real-time 3D TDGPE ($r_0 = 0.04$), and continuum 2-excitation STM (at $k_n|a_-| = 140$, $k_n a_B = 0.05$) all confirm that multi-boson dressing weakens monotonically as $1/(k_n a)$ moves from $0$ to $-1$. The multi-boson survival threshold $(k_n a_B)_c[Z_{\rm Bog\text{-}GP} = 0.1 / 0.2 / 0.5]$ rises monotonically with interaction strength:
     - $1/(k_n a) = -1.00$: $(k_n a_B)_c = 0.0064 / 0.0108 / 0.0325$;
     - $1/(k_n a) = -0.75$: $(k_n a_B)_c = 0.0114 / 0.0176 / 0.0451$;
     - $1/(k_n a) = -0.50$: $(k_n a_B)_c = 0.0181 / 0.0260 / 0.0588$;
     - $1/(k_n a) = -0.25$: $(k_n a_B)_c = 0.0254 / 0.0350 / 0.0731$;
     - $1/(k_n a) = 0.00$: $(k_n a_B)_c = 0.0328 / 0.0439 / 0.0874$.
     Thus the unitary threshold $(k_n a_B)_c(1/a = 0)$ is a strict sufficient condition guaranteeing $Z_{\rm Bog\text{-}GP} \ge Z_{\min}$ across the entire strong-coupling attractive range $-1 \le 1/(k_n a) \le 0$. Specifically:
     - At Cambridge $526\,$G parameters ($k_n a_B = 0.008$, $\alpha = 1$; Etrych et al., PRX 2025), $Z_{\rm Bog\text{-}GP}$ remains exponentially small at unitarity ($2.58\times 10^{-7}$ at $r_0 = 0.04$) and at $1/(k_n a) = -0.50$ ($0.008$ at $r_0 = 0.03$, $0.005$ at $r_0 = 0.04$), only reaching $0.139$ ($0.133$ at $r_0 = 0.04$) at $1/(k_n a) = -1.00$. At $1/a = 0$, $>99.999\%$ of spectral weight sits in the broad multi-boson shakeup continuum $A_{\rm inc}(\omega)$, whose intrinsic lossless width is insensitive to added damping (HWHM $= 0.620\,E_n$ at $\Gamma_{\rm rec} = 0.01\,E_n$ vs $0.655\,E_n$ at $\Gamma_{\rm rec} = 0.0644\,E_n$, $t_{1/e} = 2.56\,t_n$).
     - At Cambridge's maximum $k_n a_B = 0.028$ ($445\,$G), $Z_{\rm Bog\text{-}GP}$ rises from $0.061$ ($0.038$ at $r_0 = 0.04$) at $1/a = 0$ (below $0.1$) to $0.225$ at $1/(k_n a) = -0.50$ and $0.457$ at $1/(k_n a) = -1.00$.
     - Raising $k_n a_B$ into $0.05\text{--}0.12$ ($n a_B^3 = 2\times 10^{-6}\text{--}3\times 10^{-5}$, still ultra-dilute) yields $Z_{\rm Bog\text{-}GP} = 0.200\text{--}0.577$ at $1/a = 0$ ($r_0 = 0.04$; $0.253\text{--}0.625$ at $r_0 = 0.03$) and $0.602\text{--}0.807$ at $1/(k_n a) = -1.00$; in 2-excitation STM ($k_n|a_-| = 140, k_n a_B = 0.05$), $Z_{\rm GS}^{\rm (2ex)}$ likewise increases monotonically from $0.303$ at $1/a = 0$ to $0.694$ at $1/(k_n a) = -1.00$.
   - **Real-gas finite linewidth (explicitly conditional on assumed vacuum-type recombination rate $\Gamma_{\rm rec}$):** Because the single-channel modified GPE does not include deeply bound molecular channels, the finite width of the coherent attractive peak in a real atomic gas is **not** derived from the GPE Hamiltonian; instead, our real-gas $\hbar\Gamma/|E_{\rm att}|$ estimate rests on an assumed vacuum-type hyperspherical unitarity-bound three-body recombination rate $\Gamma_{\rm rec}$ (parameterized by the empirical Efimov inelasticity $\eta_*$) inserted as an exponential envelope $e^{-\Gamma_{\rm rec} t}$. Sensitivity tests in `verify.py` Section `[2A]` confirm that once $Z_{\rm Bog\text{-}GP} \gtrsim 0.2$ ($k_n a_B \ge 0.05$), the extracted HWHM directly tracks the inserted $\Gamma_{\rm rec}$ (plus a modest blue-sideband pull from $A_{\rm inc}(\omega)$ at $Z_{\rm Bog} \approx 0.2\text{--}0.4$): for example, at $k_n a_B = 0.12$ ($E_{\rm st} = -0.600\,E_n$, $Z_{\rm Bog} = 0.577$), HWHM $= 0.010, 0.075, 0.125, 0.187\,E_n$ ($\hbar\Gamma/|E| = 0.02, 0.12, 0.21, 0.32$) for inserted $\hbar\Gamma_{\rm rec}/E_n = 0.010, 0.0644, 0.100, 0.150$ respectively. Thus a sharp real-gas peak ($\hbar\Gamma/|E_{\rm att}| \approx 0.12\text{--}0.24$) in Regime I is **conditional** on three-body loss remaining near the vacuum unitarity-bound / empirically observed homogeneous-box scale ($\hbar\Gamma_{\rm rec} \approx 0.064\text{--}0.10\,E_n$; Etrych et al. `2402.14816` App. F measures $\approx 0.10\,E_n$, Morgen et al. `2604.18033` uses single-impurity $\gamma_c = 0.0257\text{--}0.0406\,E_n$ for $1/(k_n a) = -0.50\text{ to }-0.20$).
   - **Mass-ratio thresholds at $1/a = 0$ ($k_n R = 0.0315$):**
     - Heavy impurities ($^{40}$K–$^{23}$Na, $^{87}$Rb–$^{23}$Na, $^{133}$Cs–$^{23}$Na): $(k_n a_B)_c[Z = 0.2] = 0.0332, 0.0258, 0.0236$—already achieved in homogeneous $^{23}$Na BECs ($k_n a_B \approx 0.040\text{--}0.065$, giving $Z_{\rm Bog\text{-}GP} = 0.257\text{--}0.499$), with suppressed Efimov scaling ($s_0 = 0.285, 0.157, 0.109$) and vacuum-type recombination ratio $\hbar\Gamma_{\rm rec}/|E_{\rm att}| = 0.073\text{--}0.090$.
     - Intermediate mass ($^{40}$K–$^{87}$Rb, $\alpha = 0.460$): $(k_n a_B)_c[Z = 0.2] = 0.0765$; at $k_n a_B = 0.090$, $Z_{\rm Bog\text{-}GP} = 0.201$ and vacuum-type $\hbar\Gamma_{\rm rec}/|E_{\rm att}| = 0.056$.
     - Light impurities ($^{6}$Li–$^{133}$Cs, $\alpha = 0.0451$): $(k_n a_B)_c[Z = 0.2] = 0.9894$ (outside the dilute BEC regime), while dense Efimov ladders ($s_0 = 1.986$) and the polaronic instability destroy sharp unitary attractive peaks.
   - **Three-body Efimov non-resonance criterion:** In continuum 2-excitation STM at $\eta = 0^+$, the attractive ground-state residue collapses to $Z_{\rm GS} = 0.044$ near an Efimov resonance ($k_n|a_-| = 3.90$), whereas away from resonance ($k_n|a_-| \gtrsim 15$, e.g. $k_n|a_-| = 140$ in $^{39}$K) $Z_{\rm GS} = 0.255\text{--}0.303$ survives, while the excited 1-boson-dressed continuum resonance at $E_{\rm up} = -0.259\,E_n$ carries an intrinsic Hamiltonian linewidth $\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.994$.

2. **Regime II — Sharp repulsive polaron inside strong coupling ($0.80 \lesssim 1/(k_n a) < 1$) on broad Feshbach resonances ($k_n R^* \ll 1$):**
   - For $0 \le 1/(k_n a) \lesssim 0.35$, continuum 2-excitation Bogoliubov-STM at $\eta = 0^+$ (zero phenomenological damping) shows that intrinsic decay into the `(attractive-polaron / Feshbach-dimer + 1 Bogoliubov phonon)` continuum **completely dissolves** the repulsive polaron peak (reproducing Cambridge's merged broad feature below $1/(k_n a) \approx 0.45$).
   - For $0.50 \le 1/(k_n a) \le 0.60$, although 2-excitation STM resolves a repulsive peak ($E_{\rm RP} = 0.678 \to 0.622\,E_n$, $\hbar\Gamma_{\rm RP}^{\rm (2ex)}/E_{\rm RP} = 0.426 \to 0.362$), nonlinear repulsive-cavity GPE shows that multi-boson depletion dressing suppresses its coherent residue to $Z_{\rm cav}^{\rm (Bog)} \le 0.061$ even at $k_n a_B = 0.20$.
   - A coherent, sharp repulsive polaron satisfying **both** $\hbar\Gamma_{\rm RP}^{\rm (2ex)}/E_{\rm RP} \le 0.26$ and appreciable multi-boson residue $Z_{\rm cav}^{\rm (Bog)} \in [0.177, 0.442]$ (at $k_n a_B = 0.10\text{--}0.20$) emerges inside strong coupling in the window **$0.80 \lesssim 1/(k_n a) < 1$** for **$k_n a_B \gtrsim 0.10$**.

3. **Regime III — Narrow Feshbach resonance unitary doublet at exact unitarity ($1/a = 0$), with $k_n a_B$-dependent multi-boson-dressed threshold $(k_n R^*)_c(k_n a_B)$:**
   - In continuum 2-excitation Bogoliubov-STM at $\eta = 0^+$, a dressed attractive ($E_- \approx -\Omega_R$) and repulsive ($E_+ \approx +\Omega_R$, $\Omega_R/E_n = 4/\sqrt{6\pi k_n R^*}$) doublet emerges at $1/a = 0$, with the intrinsic repulsive decay ratio $\hbar\Gamma_+/E_+$ crossing $\le 0.25$ at $(k_n R^*)_{\rm width} = 2.91$ and $\le 0.20$ at $3.85$ (for $\alpha = 1$, nearly independent of $k_n a_B$).
   - However, truncated 2-excitation STM opens an artificial infrared gap $E_1 - E_{\rm GS2} > 0$ that cuts off soft Bogoliubov phonon dressing. Evaluating the **two-channel Bogoliubov–Fröhlich soft-phonon exponent** $\mathcal{N}_{\rm ph}^{(\pm)}(k_n R^*, k_n a_B, \alpha)$ via exact diagonalization of the $2\times 2$ 1-phonon block—using the true intra-branch phonon-emission vertex $V_{\pm,\mathbf{k}} = \pm g c_o c_d (u_k - v_k) \to \pm \frac{g}{2}\sqrt{W_k}$ (verified to $\le 3.25\times 10^{-3}$ against the Hellmann–Feynman derivative $\partial E_1/\partial n$, correcting a factor-of-4 overestimate in our earlier estimate)—gives the closed-form asymptotic scaling
     $$\mathcal{N}_{\rm ph}^{\rm (asymp)} = \frac{J(\gamma_{\rm hyb})}{2\pi \eta_m^2}\,\frac{k_n\xi}{k_n R^*} = \frac{C_{\rm nar}(\alpha)}{(k_n R^*)\sqrt{k_n a_B}}, \qquad C_{\rm nar}(\alpha = 1) = 0.2851,$$
     where $\gamma_{\rm hyb} = \frac{1}{2}(\alpha^{-1} + (1+\alpha)^{-1})$ and $J(\gamma) = \int_0^\infty \frac{q\,dq}{\sqrt{q^2+2}\,(\gamma q + \sqrt{q^2+2})^2}$.
   - Requiring **both** narrow intrinsic repulsive linewidth ($\hbar\Gamma_+/E_+ \le 0.25$) **and** appreciable multi-boson-dressed weight ($Z_{\rm dr}^\pm = Z_{2\rm ex}^\pm e^{-\mathcal{N}_{\rm ph}^{(\pm)}} \ge 0.20$) yields the **$k_n a_B$-dependent Regime III boundary** $(\alpha = 1)$:
     $$k_n R^* \ge (k_n R^*)_c(k_n a_B) = \max\!\Big\{(k_n R^*)_{\rm width} \approx 2.91,\; (k_n R^*)_{\rm OC}(k_n a_B)\Big\},$$
     specifically:
     - $k_n a_B = 0.005$: $k_n R^* \ge 5.23$ (multi-boson OC limited; at $5.23$: $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.213/0.201$, $\hbar\Gamma_+/E_+ = 0.160$);
     - $k_n a_B = 0.008$ (Cambridge $526\,$G): $k_n R^* \ge 4.17$ (multi-boson OC limited; at $4.17$: $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.216/0.200$, $\hbar\Gamma_+/E_+ = 0.190$);
     - $k_n a_B = 0.020$: $k_n R^* \ge 2.91$ (repulsive-width limited; at $k_n R^* = 2.0$, dressing still suppresses $Z_{\rm dr}^- = 0.174$, $Z_{\rm dr}^+ = 0.152 < 0.20$ with $\hbar\Gamma_+/E_+ = 0.342$; at $k_n R^* = 3.0$, $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.243/0.215$ and $\hbar\Gamma_+/E_+ = 0.246$; at $k_n R^* = 5.0$, $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.319/0.289$ and $\hbar\Gamma_+/E_+ = 0.165$; at $k_n R^* = 10.0$, $Z_{\rm dr}^-/Z_{\rm dr}^+ = 0.397/0.367$ and $\hbar\Gamma_+/E_+ = 0.094$);
     - $k_n a_B = 0.050\text{--}0.080$: $k_n R^* \ge 2.91$ (repulsive-width limited, $Z_{\rm dr}^\pm = 0.270\text{--}0.361$ at $k_n R^* = 2.91$).
   - Closed-channel blockade also shifts the Efimov threshold to $k_n|a_-| \approx 4934\,k_n R^* \gg 1$ (for $\alpha = 1$).

## Claim

partial result

## Which open part

We address the open question of PC-3352 posed in Etrych et al. (PRX 2025, `2402.14816`) and restated as open in Massignan et al. (RMP 2026, `2501.09618`), Alhyder et al. (PRR 2026, `2507.04143`), Robens et al. (`2606.20440`), and Etrych et al. (PRL 2026, `2508.06493`): determining quantitatively in what regimes of $(1/(k_n a), k_n a_B, m_I/m_B, k_n R^*, k_n|a_-|, \eta_*)$ a sharp attractive or repulsive Bose-polaron quasiparticle peak with appreciable $Z$ and $\hbar\Gamma/|E| \ll 1$ survives at $k_n|a| > 1$ (including $1/a = 0$) in the presence of both multi-boson dressing and decay into lower-energy states.

This is a `partial result` (not a full exact solution of the general $N$-body real-time interacting problem) for three explicit reasons:
1. Our framework treats the multi-boson dressing sector (via self-stabilized Bogoliubov-squeezed 3D GPE/TDGPE and two-channel Bogoliubov–Fröhlich dressing) and the few-body/continuum-decay/Efimov sector (via continuum 2-excitation Bogoliubov-STM at $\eta = 0^+$) in separate controlled approximations rather than inside a single unified non-perturbative real-time $N$-body solver; local GPE also loses accuracy when $a_B \gtrsim R$ (quantum blockade) or $n(0)a_B^3 \gtrsim 0.1$, and 2-excitation STM omits $N \ge 3$ bosonic excitations.
2. While the **lossless** attractive-polaron residues $Z_{\rm Bog\text{-}GP}$, energies $E_{\rm st}$, multi-boson shakeup continua $A_{\rm inc}(\omega)$, and excited-state decay widths in Regimes II and III are computed directly from the microscopic Hamiltonians without phenomenological damping, the **inelastic three-body recombination linewidth** of the Regime I attractive polaron into deeply bound molecular states is **not** derived from the single-channel GPE Hamiltonian—it rests on an assumed vacuum-type hyperspherical unitarity-bound rate $\Gamma_{\rm rec}(\alpha, \eta_*)$ (involving the empirical Efimov inelasticity $\eta_*$), leaving a microscopic calculation of dressed-polaron three-body recombination open.
3. In Regime III, combining the 2-excitation STM residue $Z_{2\rm ex}^\pm$ with the coherent multi-phonon factor $e^{-\mathcal{N}_{\rm ph}^{(\pm)}}$ provides a controlled bracket (verified against both bare-doublet $0.5\,e^{-\mathcal{N}_{\rm ph}}$ and gapped-1-phonon-subtracted estimates) rather than an exact all-orders two-channel many-body solution.

## Derivation

### 1. Hamiltonian and Universal Dimensionless Units

We work with the 3D homogeneous mobile-impurity BEC Hamiltonian (boson mass $m_B$, impurity mass $m_I$, mass ratio $\alpha = m_I/m_B$, reduced mass $m_r = m_I m_B/(m_I + m_B)$, $\eta_m = m_r/m_B = \alpha/(1+\alpha)$):
$$\hat H = \sum_{\mathbf{k}}\left(\frac{\hbar^2 k^2}{2 m_I}\hat c_{\mathbf{k}}^\dagger \hat c_{\mathbf{k}} + \frac{\hbar^2 k^2}{2 m_B}\hat b_{\mathbf{k}}^\dagger \hat b_{\mathbf{k}}\right) + \frac{1}{2\mathcal{V}}\sum_{\mathbf{k},\mathbf{k}',\mathbf{q}} V_{\rm BB}(\mathbf{q})\hat b_{\mathbf{k}+\mathbf{q}}^\dagger \hat b_{\mathbf{k}'-\mathbf{q}}^\dagger \hat b_{\mathbf{k}'}\hat b_{\mathbf{k}} + \hat H_{\rm IB}.$$
All energies and times use the density units of Etrych et al. (`2402.14816`) and Massignan et al. (`2501.09618`):
$$k_n = (6\pi^2 n)^{1/3}, \qquad E_n = \frac{\hbar^2 k_n^2}{4 m_r}, \qquad t_n = \frac{\hbar}{E_n},$$
so that $\mu = \frac{4\pi\hbar^2 n a_B}{m_B} = \frac{8}{3\pi}\eta_m(k_n a_B) E_n$, the BEC healing length is $k_n\xi = \sqrt{3\pi/(4 k_n a_B)}$, and the Lee–Low–Pines (LLP) modified healing length is $k_n\bar\xi = \sqrt{3\pi/(4\eta_m k_n a_B)}$.

### 2. Pillar 1: Self-Stabilized 3D TDGPE & Bogoliubov-Squeezed BEC Vacuum Overlap

Transforming to the impurity co-moving frame via $\hat U_{\rm LLP} = \exp(i\hat{\mathbf{R}}\cdot\hat{\mathbf{P}}_B/\hbar)$ at total momentum $\mathbf{P}_0 = 0$ and adopting a spherically symmetric coherent-state variational ansatz $\ket{\Psi_{\rm coh}(t)} = e^{-i\chi(t)}\ket{\phi(t)}$ with $\phi(r,0) = \sqrt{n}$, the Dirac–Frenkel time-dependent variational principle (TDVP) yields the self-stabilized nonlinear 3D radial modified Gross–Pitaevskii equation (extending the static GPE of Guenther et al. `2004.07166` and Schmidt & Enss `2102.13616` to real-time quench dynamics):
$$i\hbar\frac{\partial\phi}{\partial t} = \left[-\frac{\hbar^2}{2 m_r}\nabla_r^2 + V_{\rm IB}(r) + g_B\big(|\phi(r,t)|^2 - n\big)\right]\phi(r,t), \qquad g_B = \frac{4\pi\hbar^2 a_B}{m_B}.$$
Writing the total dynamical phase $\Phi_{\rm tot}(t) = \chi(t) - \sqrt{n}\,\mathrm{Im}\int d^3r\,(\phi(r,t) - \sqrt{n})$, the TDVP phase condition combines with $\hbar\,\mathrm{Im}\,\dot\phi$ so that all linear and quadratic far-field acoustic terms cancel pointwise identically:
$$\hbar\dot\Phi_{\rm tot}(t) = \int d^3r \left[\sqrt{n}\,V_{\rm IB}(r)\,\mathrm{Re}\,\phi(\mathbf{r},t) - \frac{g_B}{2}\big(|\phi(\mathbf{r},t)|^2 - n\big)\big|\phi(\mathbf{r},t) - \sqrt{n}\big|^2\right].$$
This localized identity reproduces: (i) the initial Born energy shift $\hbar\dot\Phi_{\rm tot}(0) = n\int V_{\rm IB}\,d^3r$, (ii) the zero-temperature Bosonic FDA overlap at $g_B = 0$ (`2403.13582`, verified to $7.78\times 10^{-5}$), and (iii) the static grand-canonical polaron energy $\Delta E_{\rm GP} = -\frac{g_B}{2}\int(|\phi_{\rm eq}|^4 - n^2)\,d^3r$ as $t\to\infty$ (verified against the discrete energy functional to $\le 3.7\times 10^{-11}$ across $1/(k_n a) \in \{-1.0, -0.5, 0.0\}$).

Because the unperturbed interacting BEC ground state $\ket{\text{BEC}}$ is the **Bogoliubov-squeezed vacuum** ($\hat\beta_{\mathbf{k}}\ket{\text{BEC}} = 0$, with $\hat b_{\mathbf{k}} = u_k\hat\beta_{\mathbf{k}} - v_k\hat\beta_{-\mathbf{k}}^\dagger$ and $W_k \equiv (u_k - v_k)^2 = \epsilon_{B,k}/\xi_k = k\xi/\sqrt{(k\xi)^2 + 2}$), a classical field displacement $\delta\phi(\mathbf{r},t) = \phi(\mathbf{r},t) - \sqrt{n}$ generates Bogoliubov coherent amplitudes $\beta_{\mathbf{k}}(t) = W_k^{-1/2}\,\mathrm{Re}\,\delta\phi_k(t) + i W_k^{1/2}\,\mathrm{Im}\,\delta\phi_k(t)$, giving the Bogoliubov-squeezed dynamical overlap
$$S_{\rm Bog}(t) = \exp\!\left[-i\Phi_{\rm tot}(t) - \frac{1}{2}\int \frac{d^3k}{(2\pi)^3}\left(W_k^{-1}|\mathrm{Re}\,\delta\phi_k(t)|^2 + W_k|\mathrm{Im}\,\delta\phi_k(t)|^2\right)\right].$$
Three analytical consequences follow:
1. At weak coupling ($|a| \ll \xi$, $m_I \to \infty$), $-\ln Z_{\rm Bog\text{-}GP} = 4\sqrt{2}\,n\xi a^2 = \frac{1}{\sqrt{2}\pi}\frac{a^2}{a_B\xi}$, recovering the exact perturbative residue $C(\infty) = 1/(\sqrt{2}\pi)$ (`2501.09618` Eq. (32))—whereas the bare coherent overlap gives $\sqrt{2}\pi n\xi a^2$ (off by $\pi/4$).
2. As $t \to \infty$ in the lossless TDGPE, $S_{\rm Bog}(t) \to Z_{\rm Bog\text{-}GP}\,e^{-i E_{\rm st} t/\hbar}$ where $Z_{\rm Bog\text{-}GP} = \exp\big[-\int \frac{d^3k}{(2\pi)^3} W_k^{-1}|\delta\phi_{\rm eq}(k)|^2\big]$, because the radiated far-field sound pulse carries equal Bogoliubov norm to the static core. Consequently, the **lossless** spectral function is
   $$A_{\rm lossless}(\omega) = Z_{\rm Bog\text{-}GP}\,\delta(\omega - E_{\rm st}) + A_{\rm inc}(\omega), \qquad A_{\rm inc}(\omega) = \frac{1}{\pi}\mathrm{Re}\int_0^\infty dt\,e^{i\omega t}\big[S_{\rm Bog}(t) - Z_{\rm Bog\text{-}GP}\,e^{-i E_{\rm st} t}\big],$$
   with strictly zero intrinsic linewidth ($\Gamma_{\rm int} = 0$) for the coherent pole. Any finite coherent-peak HWHM in our real-time spectral plots enters solely through an externally inserted exponential damping envelope $e^{-\Gamma_{\rm rec} t}$ representing inelastic three-body loss (Section 4).
3. At unitarity ($1/a = 0$), inserting the asymptotic Yukawa tail $\delta\tilde\phi(x) \simeq \delta^{1/3}(1 - \frac{5}{3\sqrt{2}}\delta^{1/3})\frac{e^{-\sqrt{2}x}}{x}$ ($x = r/\bar\xi$, $\delta = R/\bar\xi$) yields the closed-form scaling law
   $$-\ln Z_{\rm Bog\text{-}GP}(1/a = 0) \simeq \mathcal{I}(\eta_m)\,N_{\bar\xi}\,\delta^{2/3}\!\left(1 - \frac{5}{3\sqrt{2}}\delta^{1/3}\right)^2, \qquad \mathcal{I}(\eta_m) = 4\int_0^\infty \frac{\sqrt{u + 2/\eta_m}}{(u+2)^2}\,du,$$
   with $\mathcal{I}(1) = 4\sqrt{2}$ ($\mathcal{I}(1)/(\sqrt{2}\pi) = 4/\pi = 1.2732$) and $\mathcal{I}(1/2) = 4\big(1 + \frac{\ln(3+2\sqrt{2})}{2\sqrt{2}}\big) = 6.4929$ ($\mathcal{I}(1/2)/(\sqrt{2}\pi) = 1.4614$). Because $N_{\bar\xi}\delta^{2/3} \propto (\eta_m k_n a_B)^{-7/6}(k_n R)^{2/3}$, the threshold $Z_{\rm Bog\text{-}GP} \ge Z_{\min}$ scales as $(k_n a_B)_c^{\rm (OC)} \propto \eta_m^{-1}[\mathcal{I}(\eta_m)]^{6/7}(k_n R)^{4/7}|\ln Z_{\min}|^{-6/7}$.

For arbitrary negative scattering length $1/(k_n a) \in [-1, 0]$, we model $V_{\rm IB}(r)$ by the smooth Pöschl–Teller potential $V_{\rm IB}(r) = -\frac{\hbar^2 \lambda(\lambda+1)}{2 m_r r_0^2 \cosh^2(r/r_0)}$, whose exact zero-energy scattering length is
$$\frac{a(\lambda)}{r_0} = \psi(\lambda + 1) + \gamma_E - \frac{\pi}{2}\tan\!\left(\frac{\pi\lambda}{2}\right)$$
(verified against RK4 radial integration to $7.65\times 10^{-11}$; at $\lambda = 1$, $1/a = 0$, $R = 1.050\,r_0$, $r_e = 2 r_0$), and cross-check universality against a Gaussian potential at $1/(k_n a) = -1.0, -0.5, 0.0$ (relative difference $\le 4.2\times 10^{-4}$ in both $E_{\rm st}$ and $Z_{\rm Bog\text{-}GP}$). Static solutions use damped Newton iteration on $x(s) = x_0\sinh(\gamma s)$ with exact Filon sine quadrature; real-time TDGPE uses predictor–corrector Crank–Nicolson evolution with discrete-lattice calibration of $\lambda$ and DST-I evaluation of $S_{\rm Bog}(t)$. For the repulsive polaron ($a > 0$), we solve the static hard-sphere cavity GPE ($\phi(r) = 0$ for $r \le a$) to quantify $Z_{\rm cav}^{\rm (Bog)}$.

### 3. Pillar 2: Continuum Two-Channel Bogoliubov-STM Solver ($\eta = 0^+$) & Two-Channel Bogoliubov–Fröhlich Multi-Boson Dressing

To treat two-body Feshbach bound states, three-body Efimov correlations, intrinsic excited-state continuum decay, and broad-to-narrow Feshbach resonances ($R^* = -r_{\rm eff}/2 = \pi/(m_r^2 g^2)$) without finite-size discretization or phenomenological damping, we solve the two-channel Bogoliubov Hamiltonian (`2507.04143` Eq. (1), generalized to arbitrary $\alpha = m_I/m_B$) in the 2-excitation variational subspace
$$\ket{\Psi_2} = \left(A\hat c_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} B_{\mathbf{k}}\hat c_{-\mathbf{k}}^\dagger \hat\beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k},\mathbf{p}} C_{\mathbf{k},\mathbf{p}}\hat c_{-\mathbf{k}-\mathbf{p}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\hat\beta_{\mathbf{p}}^\dagger + D\hat d_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} E_{\mathbf{k}}\hat d_{-\mathbf{k}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\right)\ket{\text{BEC}}.$$
Eliminating $B_{\mathbf{k}}$ and $C_{\mathbf{k},\mathbf{p}}$ analytically from $(\omega - \hat H)\ket{\Psi_2} = \hat c_{\mathbf{0}}^\dagger\ket{\text{BEC}}$ and rescaling $\tilde D = g D$, $\tilde E_{\mathbf{k}} = g E_{\mathbf{k}}$ cancels the bare energy UV divergence identically at every momentum $\mathbf{k}$, reducing the thermodynamic-limit Green's function $G(\mathbf{0}, \omega) = A(\omega)$ to a complex-symmetric 1D Fredholm integral equation:
$$\omega A - \sqrt{n}\,\tilde D + \int \frac{d^3k}{(2\pi)^3} v_k \tilde E_k = 1,$$
$$-\sqrt{n}\,A + T_{2\rm ch}^{-1}(\mathbf{0}, \omega)\,\tilde D - \sqrt{n}\int \frac{d^3k}{(2\pi)^3}\frac{u_k \tilde E_k}{\omega - \epsilon_{I,k} - \xi_k} = 0,$$
$$v_k A - \frac{\sqrt{n}\,u_k}{\omega - \epsilon_{I,k} - \xi_k}\tilde D + \left[T_{2\rm ch}^{-1}(k, \omega - \xi_k) - \frac{n}{\omega - \epsilon_{I,k} - \xi_k}\right]\tilde E_k - u_k\int \frac{d^3p}{(2\pi)^3} K_{\rm STM}(k, p; \omega) u_p \tilde E_p = 0,$$
with $\epsilon_{I,k} = k^2/(2m_I)$, $\epsilon_{D,k} = k^2/[2(m_I+m_B)]$, $\xi_k = \sqrt{\epsilon_{B,k}(\epsilon_{B,k}+2\mu)}$,
$$K_{\rm STM}(k, p; \omega) = -\frac{m_I}{2 k p}\ln\!\left(\frac{\omega - \xi_k - \xi_p - (k+p)^2/(2m_I)}{\omega - \xi_k - \xi_p - (k-p)^2/(2m_I)}\right),$$
and $T_{2\rm ch}^{-1}(k, z) = \frac{m_r}{2\pi a} + \frac{m_r^2 R^*}{\pi}(z - \epsilon_{D,k}) - \Pi_{\rm ren}(k, z)$. Rotating the momentum contour to $k = s e^{-i\theta}$ ($\theta \in [0.14, 0.22]$) avoids all first-quadrant `(1-ex polaron / dimer + 1-phonon)` continuum poles while staying away from the imaginary-axis Bogoliubov branch points $k = \pm i\sqrt{2}/\xi$, yielding $A(\mathbf{0}, \omega) = -\frac{1}{\pi}\mathrm{Im}\,G(\mathbf{0}, \omega + i0^+)$ at strictly $\eta = 0^+$ with $2.47\times 10^{-5}$ $\theta$-variation.

**Multi-boson soft-phonon dressing of the narrow-resonance unitary doublet (Regime III):**
In the narrow-resonance limit ($k_n R^* \gg 1$, $1/a = 0$), the bare Rabi splitting $\Omega_R = g\sqrt{n} = \frac{4}{\sqrt{6\pi k_n R^*}} E_n$ produces the open–closed doublet $\ket{\Psi_\pm(\mathbf{0})} \approx \frac{1}{\sqrt{2}}(\ket{c_{\mathbf{0}}} \pm \ket{d_{\mathbf{0}}})$ at $E_\pm \approx \pm\Omega_R$. Crucially, the truncated 2-excitation STM cannot capture the infrared soft-phonon OC as $a_B \to 0$ because its 0-phonon ground state $E_{\rm GS2}$ sits below the 1-excitation threshold $E_1$, opening an artificial infrared gap $\Delta_{\rm gap} = E_1 - E_{\rm GS2} > 0$ that cuts off soft Goldstone phonons.

To restore gapless multi-boson dressing rigorously from the two-channel Hamiltonian, consider the 1-phonon sector at momentum $\mathbf{k}$, spanned by $\{\ket{1_o(\mathbf{k})} = \hat c_{-\mathbf{k}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\ket{\text{BEC}},\; \ket{1_d(\mathbf{k})} = \hat d_{-\mathbf{k}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\ket{\text{BEC}}\}$, with $2\times 2$ Hamiltonian block
$$H_{1\rm ph}(\mathbf{k}) = \begin{pmatrix} \epsilon_{I,k} + \xi_k & \Omega_R \\ \Omega_R & \epsilon_{D,k} + \xi_k \end{pmatrix}.$$
Acting with $\hat H_{\rm int} = g\sum_{\mathbf{q},\mathbf{k}} [\hat c_{\mathbf{q}-\mathbf{k}}^\dagger\hat d_{\mathbf{q}}(u_k\hat\beta_{\mathbf{k}}^\dagger - v_k\hat\beta_{-\mathbf{k}}) + \hat d_{\mathbf{q}}^\dagger\hat c_{\mathbf{q}-\mathbf{k}}(u_k\hat\beta_{\mathbf{k}} - v_k\hat\beta_{-\mathbf{k}}^\dagger)]$ on $\ket{\Psi_\pm(\mathbf{0})}$ gives the source vector $\mathbf{v}_\pm(\mathbf{k}) = \frac{g}{\sqrt{2}}(\pm u_k,\; -v_k)^T$. Projecting onto the intra-branch eigenstate $\ket{1_\pm(\mathbf{k})}$ of $H_{1\rm ph}(\mathbf{k})$ yields:
- As $k \to 0$ ($\epsilon_{I,k}, \epsilon_{D,k} \ll \Omega_R$), $\ket{1_\pm(\mathbf{k})} \to \frac{1}{\sqrt{2}}(\ket{1_o} \pm \ket{1_d})$ with dispersion $E_{1,\pm}(k) \to \pm\Omega_R + \frac{k^2}{2 m_{\rm hyb}} + \xi_k$, where $m_{\rm hyb}^{-1} = \frac{1}{2}(m_I^{-1} + (m_I+m_B)^{-1})$, and intra-branch vertex
  $$V_{\pm,\mathbf{k} \to 0} = \bra{1_\pm(\mathbf{k})}\hat H_{\rm int}\ket{\Psi_\pm(\mathbf{0})} = \pm \frac{g}{2}(u_k - v_k) = \pm \frac{g}{2}\sqrt{W_k}.$$
  This factor of $\frac{1}{2}$ matches the exact Hellmann–Feynman theorem: since $E_\pm(n) = \pm g\sqrt{n}$, the long-wavelength density coupling is $\frac{\partial E_\pm}{\partial n} = \pm\frac{g}{2\sqrt{n}}$ (half of $E_\pm/n = \pm g/\sqrt{n}$; verified numerically to $\le 3.25\times 10^{-3}$ across $k_n R^* \in [2, 20]$ against the exact finite-$R^*$ derivative $\partial E_1/\partial n$ vs $-\frac{g}{2\sqrt{n}}(2 c_o c_d)$). Our earlier submission omitted this factor of $1/2$ in $a_{\rm eff}$, overestimating $\mathcal{N}_{\rm ph}$ by a factor of $4$.
- For arbitrary $k \in (0, \infty)$, diagonalizing $H_{1\rm ph}(\mathbf{k})$ exactly gives the coherent multi-phonon Franck–Condon exponents
  $$\mathcal{N}_{\rm ph}^{(\pm)}(k_n R^*, k_n a_B, \alpha) = \int \frac{d^3k}{(2\pi)^3} \left|\frac{\bra{1_\pm(\mathbf{k})}\hat H_{\rm int}\ket{\Psi_\pm(\mathbf{0})}}{E_\pm - E_{1,\pm}(\mathbf{k})}\right|^2,$$
  whose $k_n R^* \gg 1$ asymptotic limit reduces analytically (scaling $k = q/\xi$) to
  $$\mathcal{N}_{\rm ph}^{\rm (asymp)} = \frac{1}{2\pi \eta_m^2}\,J(\gamma_{\rm hyb})\,\frac{k_n\xi}{k_n R^*} = \frac{C_{\rm nar}(\alpha)}{(k_n R^*)\sqrt{k_n a_B}}, \qquad J(\gamma) = \int_0^\infty \frac{q\,dq}{\sqrt{q^2+2}\,(\gamma q + \sqrt{q^2+2})^2},$$
  with $\gamma_{\rm hyb} = m_B/m_{\rm hyb} = \frac{1}{2}(\alpha^{-1} + (1+\alpha)^{-1})$ and $C_{\rm nar} = 0.4247, 0.2851, 0.2333, 0.1976, 0.1727$ for $^{40}$K–$^{87}$Rb, $^{39}$K–$^{39}$K, $^{40}$K–$^{23}$Na, $^{87}$Rb–$^{23}$Na, and static impurities respectively. (Meanwhile, the inter-branch projection onto $\ket{1_-(\mathbf{k})}$ at $E_+ = +\Omega_R$ hits an on-shell pole at $\frac{k^2}{2 m_{\rm hyb}} + \xi_k = 2\Omega_R$, which is precisely the repulsive-to-attractive phonon decay width $\Gamma_+$ computed non-perturbatively by our 2-excitation STM solver.)
- Combining the 2-excitation STM residue with multi-phonon dressing gives the conservative dressed weight $Z_{\rm dr}^\pm = Z_{2\rm ex}^\pm e^{-\mathcal{N}_{\rm ph}^{(\pm)}}$ (bracketed from above by the bare-doublet estimate $0.5\,e^{-\mathcal{N}_{\rm ph}^{(\pm)}}$ and the gapped-1-phonon-subtracted estimate $Z_{\rm ndc}^- = Z_{2\rm ex}^-(1 + \mathcal{N}_{\rm ph, gapped}^{(-)}) e^{-\mathcal{N}_{\rm ph}^{(-)}}$). The effective density perturbation around the impurity scales as $|\delta\phi|/\sqrt{n} \sim |a_{\rm eff}| k_R \sim (k_n R^*)^{-3/4} < 1$ for $k_n R^* \gtrsim 3$, keeping the linear Bogoliubov–Fröhlich dressing regime controlled.

### 4. Pillar 3: Exact $s_0(\alpha)$ and Assumed Vacuum-Type Three-Body Recombination Estimate

Mellin-transforming the scale-invariant vacuum limit ($1/a = 0, R^* = 0, n = 0$) of the STM equation gives the B–B–I Efimov transcendental equation:
$$s_0 \sin\theta\cos\theta\cosh\!\left(\frac{\pi s_0}{2}\right) - \sinh(s_0\theta) = 0, \qquad \theta = \arcsin\!\left(\frac{1}{1+\alpha}\right),$$
yielding $s_0 = 0.41370$ ($\alpha = 1$), $0.65317$ ($^{40}$K–$^{87}$Rb), $0.28464$ ($^{40}$K–$^{23}$Na), $0.15656$ ($^{87}$Rb–$^{23}$Na), $0.10937$ ($^{133}$Cs–$^{23}$Na), and $1.98572$ ($^{6}$Li–$^{133}$Cs).

To estimate the inelastic broadening of the Regime I attractive polaron in real atomic gases (which is absent from the lossless single-channel GPE Hamiltonian), we adopt the **assumed vacuum-type hyperspherical $J = 0$ unitarity-bound estimate** at the bath momentum scale $K = k_n/\sqrt{3}$ with 3-body reduced mass $m_3 = m_B\sqrt{\alpha/(2+\alpha)}$ (matching Morgen et al. `2503.13129` Eq. (13) at $\alpha = 1$ once the BEC $1/2!$ identical-boson factor and empirical short-range inelasticity $(1 - e^{-4\eta_*})$ are included). Using $\frac{dN_I}{dt} = -\frac{1}{3} L_3^{\rm BBI} n^2 N_I$ (`2503.13129` Eq. (7)) and spectral HWHM $\Gamma_{\rm rec} = \frac{1}{2}\gamma_{\rm loss} = \frac{1}{6} L_3^{\rm BBI} n^2$:
$$\frac{\hbar\Gamma_{\rm rec,BEC}^{\rm (unitary)}}{E_n} = \frac{4}{3\pi^2}\,(1 - e^{-4\eta_*})\,\frac{\sqrt{\alpha(2+\alpha)}}{1+\alpha}.$$
At $\alpha = 1$ and empirical $\eta_* = 0.2$ (`2503.13129`), this gives $\hbar\Gamma_{\rm rec}/E_n = 0.0644$ (with maximal BEC-suppressed absorption $\eta_* \to \infty$ giving $0.1170\,E_n$). This vacuum-type estimate sits close to both the measured homogeneous-box unitary loss-decoherence rate in Cambridge $^{39}$K ($\approx 0.10\,E_n$, `2402.14816` App. F) and the Aarhus ejection single-impurity damping rate ($\gamma_c/E_n = 0.0257, 0.0358, 0.0406$ at $1/(k_n a) = -0.50, -0.35, -0.20$, where $2\gamma_c/E_n = 0.0513, 0.0716, 0.0812$ is the bipolaron damping rate in `2604.18033`). Because dressed-state bunching and secondary collisions (`2503.13129` notes $\eta_3$ rising from $2$ to $3\text{--}4$ for $|1/(k_n a)| < 0.9$) could modify the real-gas loss rate, we explicitly test sensitivity across $\hbar\Gamma_{\rm rec}/E_n \in \{0.010, 0.0644, 0.100, 0.150\}$ in Section `[2A]` of `verify.py`. For light impurities ($\alpha \ll 1$, e.g. $^6$Li–$^{133}$Cs), real-gas decay is instead dominated by rapid collapse into deeply bound Efimov trimers/clusters (Christianen et al. `2306.09075`).

## Verification

All numerical calculations, analytical benchmark checks, internal consistency identities, $\Gamma_{\rm rec}$ sensitivity tests, negative-$1/(k_n a)$ GPE/TDGPE/STM runs, and corrected Regime III phase-boundary tables are reproduced by `/workspace/submission/PC-003352/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network; verified standalone from `/tmp` via `python3 -B -W error /workspace/submission/PC-003352/verify.py` in 84.6 s; exit code 0). Below is the exact verbatim execution output:

```text
====================================================================================
PC-3352 VERIFICATION SUITE (REVISED): Sharp Bose-Polaron Peaks at Strong Coupling
====================================================================================

[1] EXACT BENCHMARKS & CONSISTENCY CHECKS
  1ex ideal BEC unitary: E=-0.711545 (exact -0.711545), Z=0.666667 (exact 0.666667)
  Vacuum Efimov (alpha=1): a_-/(2 R*) = -2466.89 (Yoshida/Alhyder: -2467), s_0 = 0.41370 (HHP: 0.41370)
  Poeschl-Teller analytic vs RK4 1/a check (lam in [0.1, 1.0]): max err = 7.65e-11
  Real-time TDGPE (a_B=0) vs exact FDA |S(t)| on [0, 6 t_n]: max abs err = 7.78e-05
  Static GPE checks (1/(k_n a)=-1.0, a_B=0.05): Parseval=5.95e-06, virial=3.55e-11, PT-vs-Gauss (E=3.95e-04, Z=2.63e-04)
  Static GPE checks (1/(k_n a)=-0.5, a_B=0.05): Parseval=1.04e-05, virial=1.47e-11, PT-vs-Gauss (E=2.23e-04, Z=4.01e-04)
  Static GPE checks (1/(k_n a)=+0.0, a_B=0.05): Parseval=1.77e-05, virial=3.69e-11, PT-vs-Gauss (E=4.20e-04, Z=1.82e-04)
  Continuum STM contour-angle invariance (k_n R*=5, w=0.409): th=0.14:2.15391, th=0.22:2.15396 (rel=2.47e-05)
  Narrow-resonance Hellmann-Feynman dE_1/dn vs -(g/2/sqrt(n))*(2 c_o c_d) (R*=2..20): max diff = 3.25e-03

[2A] REGIME I AT UNITARITY (1/a=0, alpha=1, r0=0.04): Lossless Z_Bog vs Inserted gam_rec Sensitivity
  NOTE: In the lossless GPE Hamiltonian, the coherent pole has strictly Gamma_int = 0;
  finite HWHM at Z_Bog >= 0.2 directly tracks the assumed vacuum-type recombination rate gam_rec.
  a_B=0.000 | E_st=  +nan, Z_Bog=0.00e+00, t1/e=2.18 | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.721(1.29) / 0.756(1.38) / 0.780(1.44) / 0.814(1.53)
  a_B=0.008 | E_st=-1.575, Z_Bog=2.58e-07, t1/e=2.56 | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.620(0.82) / 0.655(0.89) / 0.678(0.94) / 0.713(1.02)
  a_B=0.028 | E_st=-1.009, Z_Bog=3.79e-02, t1/e=4.29 | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.017(0.02) / 0.346(0.42) / 0.377(0.47) / 0.433(0.55)
  a_B=0.050 | E_st=-0.820, Z_Bog=2.00e-01, t1/e=8.64 | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.011(0.01) / 0.179(0.22) / 0.224(0.29) / 0.294(0.40)
  a_B=0.080 | E_st=-0.693, Z_Bog=4.05e-01, t1/e= inf | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.011(0.02) / 0.102(0.15) / 0.161(0.24) / 0.219(0.33)
  a_B=0.120 | E_st=-0.600, Z_Bog=5.77e-01, t1/e= inf | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.010(0.02) / 0.075(0.12) / 0.125(0.21) / 0.187(0.32)
  a_B=0.200 | E_st=-0.500, Z_Bog=7.45e-01, t1/e= inf | HWHM(G/|E|) @ g=0.01/0.064/0.10/0.15: 0.010(0.02) / 0.067(0.14) / 0.108(0.22) / 0.165(0.34)

[2B] REGIME I ACROSS NEGATIVE 1/(k_n a) IN [-1, 0] (alpha=1)
  (i) Static Bogoliubov-squeezed GPE (r0=0.03, k_n R=0.0315): E_st, Z_Bog, dN & threshold (k_n a_B)_c
    1/(k_n a)=-1.00 | aB_c[0.1/0.2/0.5]=0.0064/0.0108/0.0325 | 0.008:(-0.373,0.139,103.8) 0.028:(-0.346,0.457, 26.1) 0.050:(-0.325,0.618, 13.3)
                                                             0.080:(-0.305,0.730,  7.6) 0.120:(-0.287,0.807,  4.7)
    1/(k_n a)=-0.75 | aB_c[0.1/0.2/0.5]=0.0114/0.0176/0.0451 | 0.008:(-0.479,0.049,129.5) 0.028:(-0.425,0.341, 30.7) 0.050:(-0.390,0.534, 15.3)
                                                             0.080:(-0.359,0.673,  8.6) 0.120:(-0.332,0.769,  5.2)
    1/(k_n a)=-0.50 | aB_c[0.1/0.2/0.5]=0.0181/0.0260/0.0588 | 0.008:(-0.651,0.008,166.1) 0.028:(-0.536,0.225, 36.3) 0.050:(-0.477,0.439, 17.5)
                                                             0.080:(-0.430,0.607,  9.6) 0.120:(-0.389,0.726,  5.7)
    1/(k_n a)=-0.25 | aB_c[0.1/0.2/0.5]=0.0254/0.0350/0.0731 | 0.008:(-0.944,0.000,215.3) 0.028:(-0.698,0.127, 42.9) 0.050:(-0.596,0.342, 20.1)
                                                             0.080:(-0.521,0.536, 10.8) 0.120:(-0.462,0.677,  6.3)
    1/(k_n a)=+0.00 | aB_c[0.1/0.2/0.5]=0.0328/0.0439/0.0874 | 0.008:(-1.448,0.000,273.3) 0.028:(-0.929,0.061, 50.0) 0.050:(-0.755,0.253, 22.8)
                                                             0.080:(-0.639,0.462, 12.0) 0.120:(-0.552,0.625,  6.9)
  (ii) Real-time 3D TDGPE at negative 1/(k_n a) (r0=0.04, t_max=16 t_n; unitary gam_rec=0.0644 is conservative upper ref)
    a_B=0.008, 1/a=-1.00 | E_st=-0.376, Z_Bog=0.133, |S(16)|=0.525, t1/e= inf | g=0.010:(-0.375,W=0.020) | g=0.064:(-0.365,W=0.140,G/|E|=0.38)
    a_B=0.008, 1/a=-0.50 | E_st=-0.666, Z_Bog=0.005, |S(16)|=0.196, t1/e=7.55 | g=0.010:(-0.545,W=0.166) | g=0.064:(-0.538,W=0.210,G/|E|=0.39)
    a_B=0.008, 1/a=-0.25 | E_st=-0.987, Z_Bog=0.000, |S(16)|=0.057, t1/e=4.03 | g=0.010:(-0.720,W=0.329) | g=0.064:(-0.697,W=0.378,G/|E|=0.54)
    a_B=0.008, 1/a=+0.00 | E_st=-1.575, Z_Bog=0.000, |S(16)|=0.006, t1/e=2.56 | g=0.010:(-0.755,W=0.620) | g=0.064:(-0.735,W=0.655,G/|E|=0.89)
    a_B=0.028, 1/a=-1.00 | E_st=-0.351, Z_Bog=0.442, |S(16)|=0.620, t1/e= inf | g=0.010:(-0.350,W=0.011) | g=0.064:(-0.348,W=0.092,G/|E|=0.26)
    a_B=0.028, 1/a=-0.50 | E_st=-0.555, Z_Bog=0.195, |S(16)|=0.377, t1/e= inf | g=0.010:(-0.555,W=0.013) | g=0.064:(-0.545,W=0.150,G/|E|=0.28)
    a_B=0.028, 1/a=-0.25 | E_st=-0.737, Z_Bog=0.096, |S(16)|=0.240, t1/e=7.81 | g=0.010:(-0.737,W=0.015) | g=0.064:(-0.703,W=0.207,G/|E|=0.29)
    a_B=0.028, 1/a=+0.00 | E_st=-1.009, Z_Bog=0.038, |S(16)|=0.127, t1/e=4.29 | g=0.010:(-1.008,W=0.017) | g=0.064:(-0.817,W=0.346,G/|E|=0.42)
    a_B=0.050, 1/a=-1.00 | E_st=-0.332, Z_Bog=0.602, |S(16)|=0.688, t1/e= inf | g=0.010:(-0.333,W=0.011) | g=0.064:(-0.330,W=0.077,G/|E|=0.23)
    a_B=0.050, 1/a=-0.50 | E_st=-0.497, Z_Bog=0.403, |S(16)|=0.505, t1/e= inf | g=0.010:(-0.498,W=0.011) | g=0.064:(-0.493,W=0.098,G/|E|=0.20)
    a_B=0.050, 1/a=-0.25 | E_st=-0.632, Z_Bog=0.295, |S(16)|=0.393, t1/e= inf | g=0.010:(-0.632,W=0.011) | g=0.064:(-0.625,W=0.132,G/|E|=0.21)
    a_B=0.050, 1/a=+0.00 | E_st=-0.820, Z_Bog=0.200, |S(16)|=0.283, t1/e=8.64 | g=0.010:(-0.820,W=0.011) | g=0.064:(-0.808,W=0.179,G/|E|=0.22)
    TDGPE long-time check (a_B=0.05, 1/a=-0.50, t_max=32): |S(32)|=0.436 (Z_st=0.403), E=-0.490, W=0.092
  (iii) Continuum 2-excitation STM across negative 1/(k_n a) in [-1, 0] (alpha=1, a_B=0.05, k_n|a_-|=140)
    1/(k_n a)=-1.00 | 1ex: E=-0.302 (Z=0.879) | 2ex: E_GS=-0.348 (Z_GS=0.694)
    1/(k_n a)=-0.75 | 1ex: E=-0.357 (Z=0.849) | 2ex: E_GS=-0.427 (Z_GS=0.622)
    1/(k_n a)=-0.50 | 1ex: E=-0.433 (Z=0.807) | 2ex: E_GS=-0.544 (Z_GS=0.530)
    1/(k_n a)=-0.25 | 1ex: E=-0.540 (Z=0.749) | 2ex: E_GS=-0.722 (Z_GS=0.421)
    1/(k_n a)=+0.00 | 1ex: E=-0.698 (Z=0.668) | 2ex: E_GS=-0.996 (Z_GS=0.303)

[3] REGIME I: Sharp-Peak Multi-Boson Threshold (k_n a_B)_c vs Mass Ratio (1/a=0, k_n R=0.0315)
  6Li-133Cs (light)    (eta_m=0.043, I/sq2pi=3.369): (k_n a_B)_c[Z=0.1]=0.7390, [Z=0.2]=0.9894, [Z=0.5]=nan
  40K-87Rb (JILA)      (eta_m=0.315, I/sq2pi=1.644): (k_n a_B)_c[Z=0.1]=0.0571, [Z=0.2]=0.0765, [Z=0.5]=0.1521
  39K-39K (equal)      (eta_m=0.500, I/sq2pi=1.461): (k_n a_B)_c[Z=0.1]=0.0328, [Z=0.2]=0.0439, [Z=0.5]=0.0874
  40K-23Na (MIT)       (eta_m=0.635, I/sq2pi=1.386): (k_n a_B)_c[Z=0.1]=0.0248, [Z=0.2]=0.0332, [Z=0.5]=0.0660
  87Rb-23Na (heavy)    (eta_m=0.791, I/sq2pi=1.327): (k_n a_B)_c[Z=0.1]=0.0192, [Z=0.2]=0.0258, [Z=0.5]=0.0512
  133Cs-23Na (heavy)   (eta_m=0.853, I/sq2pi=1.309): (k_n a_B)_c[Z=0.1]=0.0176, [Z=0.2]=0.0236, [Z=0.5]=0.0470
  Static (inf)         (eta_m=1.000, I/sq2pi=1.273): (k_n a_B)_c[Z=0.1]=0.0147, [Z=0.2]=0.0197, [Z=0.5]=0.0392

[4] REGIME II: Repulsive Polaron in 0 <= 1/(k_n a) <= 1.0 (alpha=1, Broad R*=0.02)
  1/(k_n a)=0.00 | 2ex-STM: [NO PEAK                        ] | dissolved
  1/(k_n a)=0.20 | 2ex-STM: [NO PEAK                        ] | dissolved
  1/(k_n a)=0.40 | 2ex-STM: [E=0.719, G/E=0.519, Z_2ex=0.313] | dissolved
  1/(k_n a)=0.50 | 2ex-STM: [E=0.678, G/E=0.426, Z_2ex=0.344] | Z_cav(aB=0.008/0.10/0.20)=0.000/0.005/0.012
  1/(k_n a)=0.60 | 2ex-STM: [E=0.622, G/E=0.362, Z_2ex=0.386] | Z_cav(aB=0.008/0.10/0.20)=0.000/0.033/0.061
  1/(k_n a)=0.80 | 2ex-STM: [E=0.525, G/E=0.256, Z_2ex=0.484] | Z_cav(aB=0.008/0.10/0.20)=0.009/0.177/0.250
  1/(k_n a)=1.00 | 2ex-STM: [E=0.441, G/E=0.181, Z_2ex=0.567] | Z_cav(aB=0.008/0.10/0.20)=0.051/0.354/0.442

[5A] EXACT CONTINUUM 2ex STM: Efimov Hybridization & Upper-Branch Decay (1/a=0, a_B=0.05)
  k_n|a_-|=  3.90: E_GS=-2.284 (Z_GS=0.044) | Upper(eta=0+): E_up=-0.368, G_up=0.0084, G/|E|=0.023, Z_up=0.810
  k_n|a_-|= 10.00: E_GS=-1.387 (Z_GS=0.162) | Upper(eta=0+): E_up=-0.249, G_up=0.1080, G/|E|=0.433, Z_up=0.799
  k_n|a_-|= 40.00: E_GS=-1.111 (Z_GS=0.255) | Upper(eta=0+): E_up=-0.232, G_up=0.2172, G/|E|=0.937, Z_up=0.754
  k_n|a_-|=140.00: E_GS=-0.996 (Z_GS=0.303) | Upper(eta=0+): E_up=-0.259, G_up=0.2579, G/|E|=0.994, Z_up=0.669

[5B] REGIME III: Broad-to-Narrow Feshbach Crossover at EXACT Unitarity (1/a=0, alpha=1)
  (i) Exact 2ex-STM + Exact 2-Channel Bogoliubov-Frohlich Multi-Boson Dressing at k_n a_B = 0.02
    R*= 0.01 | E-=-1.111 (Z2-=0.263, Zdr-=0.000, ndc=0.000) | RP:[NO RP                                 ] | N-/N+=195.69/206.06 (old=793.11)
    R*= 0.10 | E-=-0.906 (Z2-=0.338, Zdr-=0.000, ndc=0.000) | RP:[NO RP                                 ] | N-/N+=19.12/20.95 (old=79.31)
    R*= 0.50 | E-=-0.711 (Z2-=0.386, Zdr-=0.009, ndc=0.018) | RP:[NO RP                                 ] | N-/N+=3.72/4.26 (old=15.86)
    R*= 1.00 | E-=-0.604 (Z2-=0.407, Zdr-=0.065, ndc=0.101) | RP:[E+=0.695, G/E=0.751, Z2+=0.596, Zdr+=0.069] | N-/N+=1.83/2.15 (old=7.93)
    R*= 2.00 | E-=-0.491 (Z2-=0.427, Zdr-=0.174, ndc=0.235) | RP:[E+=0.591, G/E=0.342, Z2+=0.452, Zdr+=0.152] | N-/N+=0.90/1.09 (old=3.97)
    R*= 3.00 | E-=-0.427 (Z2-=0.439, Zdr-=0.243, ndc=0.308) | RP:[E+=0.507, G/E=0.246, Z2+=0.446, Zdr+=0.215] | N-/N+=0.59/0.73 (old=2.64)
    R*= 5.00 | E-=-0.352 (Z2-=0.453, Zdr-=0.319, ndc=0.380) | RP:[E+=0.404, G/E=0.165, Z2+=0.451, Zdr+=0.289] | N-/N+=0.35/0.44 (old=1.59)
    R*= 8.00 | E-=-0.290 (Z2-=0.465, Zdr-=0.375, ndc=0.427) | RP:[E+=0.327, G/E=0.112, Z2+=0.456, Zdr+=0.345] | N-/N+=0.21/0.28 (old=0.99)
    R*=10.00 | E-=-0.264 (Z2-=0.470, Zdr-=0.397, ndc=0.443) | RP:[E+=0.293, G/E=0.094, Z2+=0.459, Zdr+=0.367] | N-/N+=0.17/0.23 (old=0.79)
    R*=15.00 | E-=-0.220 (Z2-=0.479, Zdr-=0.428, ndc=0.464) | RP:[E+=0.240, G/E=0.069, Z2+=0.465, Zdr+=0.400] | N-/N+=0.11/0.15 (old=0.53)
  (ii) Self-Consistent Regime III Boundary (k_n R*)_c vs k_n a_B (alpha=1, requiring Z_dr^+/- >= 0.20 & G+/E+ <= 0.25)
    Intrinsic repulsive-branch width threshold (a_B=0.02): (k_n R*)_width[G+/E+<=0.25]=2.91, [<=0.20]=3.85
    k_n a_B=0.005: R*_OC[Zdr- / Zdr+ / bare>=0.2]=4.70/5.23/4.62 | R*_c=5.23 (multi-boson OC) => Zdr-=0.213, Zdr+=0.201, G+/E+=0.160
    k_n a_B=0.008: R*_OC[Zdr- / Zdr+ / bare>=0.2]=3.67/4.17/3.69 | R*_c=4.17 (multi-boson OC) => Zdr-=0.216, Zdr+=0.200, G+/E+=0.190
    k_n a_B=0.020: R*_OC[Zdr- / Zdr+ / bare>=0.2]=2.24/2.70/2.38 | R*_c=2.91 (RP width      ) => Zdr-=0.238, Zdr+=0.211, G+/E+=0.250
    k_n a_B=0.050: R*_OC[Zdr- / Zdr+ / bare>=0.2]=1.36/1.76/1.55 | R*_c=2.91 (RP width      ) => Zdr-=0.320, Zdr+=0.270, G+/E+=0.250
    k_n a_B=0.080: R*_OC[Zdr- / Zdr+ / bare>=0.2]=1.04/1.42/1.25 | R*_c=2.91 (RP width      ) => Zdr-=0.361, Zdr+=0.295, G+/E+=0.244
  (iii) Narrow-resonance asymptotic exponent coefficient C_nar(alpha) = N_ph^(asymp) * (k_n R*) * sqrt(k_n a_B):
    40K-87Rb   (alpha=  0.46): C_nar = 0.4247
    39K-39K    (alpha=  1.00): C_nar = 0.2851
    40K-23Na   (alpha=  1.74): C_nar = 0.2333
    87Rb-23Na  (alpha=  3.78): C_nar = 0.1976
    Static     (alpha=1000000.00): C_nar = 0.1727

[6] MASTER REAL-ATOMIC-MIXTURE TABLE AT EXACT UNITARITY (1/a = 0)
  NOTE: G_rec is the assumed vacuum-type hyperspherical unitarity-bound estimate (at empirical eta_*),
  not derived from the single-channel GPE Hamiltonian.
  Mixture                  alpha  knaB   s_0  E_att  Z_Bog  G_rec Gr/|E|    n0aB3  Regime
  39K-39K (Camb 526G)       1.00 0.008 0.414 -1.441  0.000  0.064  0.045 5.94e-05  BROAD (OC shakeup)
  39K-39K (Camb 445G max)   1.00 0.028 0.414 -0.925  0.063  0.064  0.070 1.08e-03  MARGINAL (Z<0.1)
  39K-39K (stiff BEC)       1.00 0.080 0.414 -0.636  0.465  0.064  0.101 1.22e-02  SHARP ATTRACTIVE*
  40K-87Rb (JILA box)       0.46 0.090 0.653 -0.800  0.201  0.044  0.056 1.32e-02  SHARP ATTRACTIVE*
  40K-23Na (MIT low-n)      1.74 0.040 0.285 -0.774  0.257  0.057  0.073 1.77e-03  SHARP ATTRACTIVE*
  40K-23Na (MIT high-n)     1.74 0.065 0.285 -0.699  0.424  0.057  0.081 3.86e-03  SHARP ATTRACTIVE*
  87Rb-23Na (heavy box)     3.78 0.055 0.157 -0.663  0.485  0.060  0.090 2.65e-03  SHARP ATTRACTIVE*
  133Cs-23Na (heavy box)    5.78 0.055 0.109 -0.668  0.499  0.060  0.090 2.14e-03  SHARP ATTRACTIVE*
  6Li-133Cs (light)         0.05 0.100 1.986 -1.454  0.000  0.022  0.015 9.33e-02  BROAD/UNSTABLE (OC+Efimov)
  (* conditional on real-gas recombination remaining near the vacuum unitarity-bound scale G_rec)

ALL VERIFICATION CHECKS PASSED in 84.6s.
```

## Sources

Only sources opened and read directly from their arXiv LaTeX sources during this investigation are listed:

1. J. Etrych, G. Martirosyan, A. Cao, C. J. Ho, Z. Hadzibabic, and C. Eigen, *Universal Quantum Dynamics of Bose Polarons*, Phys. Rev. X **15**, 021070 (2025), DOI: `10.1103/PhysRevX.15.021070`, https://arxiv.org/abs/2402.14816
2. P. Massignan, R. Schmidt, G. E. Astrakharchik, A. İmamoglu, M. Zwierlein, J. J. Arlt, and G. M. Bruun, *Polarons in atomic gases and two-dimensional semiconductors*, Rev. Mod. Phys. **98**, 035002 (2026), DOI: `10.1103/4nng-bb9z`, https://arxiv.org/abs/2501.09618
3. R. Alhyder, G. M. Bruun, T. Pohl, M. Lemeshko, and A. G. Volosniev, *Phenomenological model of decaying Bose polarons*, Phys. Rev. Res. **8**, L012034 (2026), DOI: `10.1103/16dk-5dgx`, https://arxiv.org/abs/2507.04143
4. C. Robens, A. Christianen, A. Y. Chuang, H. Q. Bui, Y. Zhang, R. Schmidt, and M. Zwierlein, *Polaronic hybridization of atoms, dimers and trimers in a Bose-Einstein condensate*, https://arxiv.org/abs/2606.20440
5. A. M. Morgen, S. S. Balling, M. T. Strøe, T. G. Skov, M. R. Skou, A. G. Volosniev, and J. J. Arlt, *Three-body Physics in the Impurity Limit of $^{39}$K Bose-Einstein Condensates*, Phys. Rev. A **111**, 063314 (2025), DOI: `10.1103/54hb-ksqx`, https://arxiv.org/abs/2503.13129
6. J. Etrych, S. J. Morris, S. M. Fischer, G. Martirosyan, C. J. Ho, M. Drescher, M. Salmhofer, Z. Hadzibabic, T. Enss, and C. Eigen, *Fate of an impurity strongly interacting with a thermal Bose gas*, Phys. Rev. Lett. **137**, 193405 (2026), DOI: `10.1103/g8gh-vsyq`, https://arxiv.org/abs/2508.06493
7. A. M. Morgen, S. S. Balling, M. T. Strøe, T. G. Skov, M. R. Skou, K. K. Nielsen, A. Camacho-Guardian, G. M. Bruun, and J. J. Arlt, *Observation of low-lying impurity states in Bose-Einstein condensates*, https://arxiv.org/abs/2604.18033
8. M. Drescher, M. Salmhofer, and T. Enss, *Bosonic Functional Determinant Approach and its Application to Polaron Spectra*, Phys. Rev. A **110**, 043308 (2024), https://arxiv.org/abs/2403.13582
9. A. Christianen, J. I. Cirac, and R. Schmidt, *Phase diagram for strong-coupling Bose polarons*, Phys. Rev. A **109**, 013313 (2024), https://arxiv.org/abs/2306.09075
10. R. Schmidt and T. Enss, *Self-stabilized Bose polarons*, SciPost Phys. **13**, 054 (2022), https://arxiv.org/abs/2102.13616
11. N.-E. Guenther, R. Schmidt, G. M. Bruun, V. Gurarie, and P. Massignan, *Mobile impurity in a Bose-Einstein condensate and the orthogonality catastrophe*, Phys. Rev. A **103**, 013317 (2021), https://arxiv.org/abs/2004.07166
12. R. Henke, J. Levinsen, M. M. Parish, J. Boronat, G. E. Astrakharchik, H. Moritz, and C. R. Cabrera, *Realization of repulsive polarons in the strongly correlated regime*, https://arxiv.org/abs/2511.03569

## Comparison with known results

- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` issues for `[PC-3352]` and `3352` returned only our own earlier submission (issue #14928), which this revision updates in full response to all three review requests (separating lossless Regime I Hamiltonian outputs from the assumed vacuum-type recombination rate $\Gamma_{\rm rec}$, computing static/real-time GPE and 2-excitation STM across negative $1/(k_n a) \in [-1, 0]$, and correcting the Regime III narrow-resonance soft-phonon exponent and $k_n a_B$-dependent threshold $(k_n R^*)_c$).
- **Cambridge homogeneous $^{39}$K BEC experiments (`2402.14816`, `2508.06493`) and Bosonic FDA (`2403.13582`):** Ideal-BEC ($a_B = 0$) FDA strictly enforces $Z = 0$ and cannot predict when intrabath repulsion restores a sharp quasiparticle peak. Our self-stabilized Bogoliubov-squeezed 3D TDGPE reproduces ideal-BEC FDA at $a_B = 0$ (max error $7.78\times 10^{-5}$), quantitatively explains why Cambridge's $526\,$G resonance ($k_n a_B = 0.008$) exhibits broad shakeup spectra not only at $1/a = 0$ ($Z_{\rm Bog} = 2.58\times 10^{-7}$, intrinsic shakeup HWHM $= 0.62\text{--}0.66\,E_n$, $t_{1/e} = 2.56\,t_n$) but also at $1/(k_n a) = -0.50$ ($Z_{\rm Bog} = 0.008$), shows that $k_n a_B = 0.028$ ($445\,$G) crosses $Z_{\rm Bog} \ge 0.2$ near $1/(k_n a) \approx -0.5$ while staying below $0.1$ at $1/a = 0$, and predicts that a coherent unitary peak ($Z_{\rm Bog} \ge 0.2\text{--}0.5$) emerges at $k_n a_B \gtrsim 0.044\text{--}0.087$ (or directly in homogeneous $^{23}$Na-bath heavy-impurity mixtures).
- **Static GPE & OC studies (`2004.07166`, `2102.13616`, `2501.09618` Sec. III.F/J):** Earlier static GPE works evaluated bare coherent-state overlaps $Z_{\rm GP} = e^{-N_{\bar\xi}\int|\tilde\phi-1|^2 d^3x}$ (missing the $\mathcal{I}(\eta_m)/(\sqrt{2}\pi) \ge 4/\pi$ Bogoliubov-squeezing enhancement of $|\ln Z|$) without real-time spectral functions. Our real-time TDGPE confirms $|S_{\rm Bog}(t\to\infty)| \to Z_{\rm Bog\text{-}GP}$ across $-1 \le 1/(k_n a) \le 0$ and separates lossless multi-boson shakeup broadening from recombination broadening.
- **Alhyder et al. (`2507.04143`) and Robens et al. (`2606.20440`):** Alhyder et al. diagonalized a discretized 2-excitation two-channel matrix at a single point ($n_0^{1/3}a_- = -1$, $n_0^{1/3}a_B = 0.02$, $\alpha = 1$) before introducing a fitted complex coupling, while Robens et al. studied atom–dimer–trimer hybridization in $^{40}$K–$^{23}$Na around $(k_n a)^{-1} \sim -1$. Our contour-rotated continuum 2-excitation Bogoliubov-STM solver evaluates the $\eta = 0^+$ thermodynamic limit without artificial broadening: it reveals that the upper 1-boson branch narrows at $k_n|a_-| = 3.90$ ($\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.023$) but broadens to $\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.994$ at $^{39}$K $k_n|a_-| = 140$; resolves broad-resonance repulsive-polaron dissolution below $1/(k_n a) \approx 0.35$; and, combined with two-channel Bogoliubov–Fröhlich soft-phonon dressing, establishes the $k_n a_B$-dependent narrow-resonance unitary doublet boundary $(k_n R^*)_c(k_n a_B) = \max\{2.91,\; (k_n R^*)_{\rm OC}(k_n a_B)\}$ ($4.17$ at $k_n a_B = 0.008$, $2.91$ for $k_n a_B \ge 0.020$).
- **Three-body loss (`2503.13129`, `2604.18033`) and polaronic instability (`2306.09075`):** Our vacuum-type hyperspherical recombination HWHM ($\hbar\Gamma_{\rm rec}/E_n = 0.0644$ at $\alpha = 1, \eta_* = 0.2$) sits close to the measured Cambridge unitary loss-decoherence rate ($\approx 0.10\,E_n$, `2402.14816` App. F) and Aarhus single-impurity damping ($\gamma_c/E_n = 0.0257\text{--}0.0406$ for $1/(k_n a) = -0.50\text{ to }-0.20$, `2604.18033`). Conditional on dressed-polaron loss remaining near this scale, $\hbar\Gamma/|E_{\rm att}| \lesssim 0.12\text{--}0.24$ stays small throughout Regime I away from light-impurity Efimov collapse (`2306.09075`), while a microscopic derivation of dressed-polaron recombination remains an open target.
