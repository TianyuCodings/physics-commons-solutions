# Analytical Theory for the Spectral Line Shapes, Widths, Asymmetries, and Window Effects of Post-Merger Binary Neutron-Star Gravitational-Wave Peaks (PC-5332)

## Result

We derive an analytical spectral line-shape theory for the dominant quadrupolar peak $f_2$ and secondary modulation sidebands $f_1, f_3$ of post-merger gravitational waves from binary neutron-star (BNS) remnants, separating intrinsic excitation, damping, frequency evolution, and nonlinear mode coupling from the effect of the chosen observation time interval $[0, T]$ and taper window $w(t)$ without fitting peak shapes to the target Fourier power spectrum. Using the Fourier convention $\tilde{g}(f) = \int_{-\infty}^{\infty} g(t) e^{-i 2\pi f t}\,\mathrm{d}t$ on the complex quadrupolar strain $h_{22}(t) = A(t) e^{+i\Phi(t)}$ ($\dot{\Phi} = 2\pi f_{\mathrm{inst}} > 0$) and real polarizations $h_{+,\times}(t)$, our main results are five theorems verified against machine-precision numerical quadrature and benchmarked zero-fit (against a constant-frequency baseline) on 13 public 3D general-relativistic hydrodynamics (GRHD) WhiskyTHC BNS simulations spanning three nuclear equations of state (DD2, LS220, SFHo), equal and unequal masses, and two resolutions (Bernuzzi et al., `arXiv:1512.06397`, Zenodo DOI `10.5281/zenodo.57844`):

1. **Theorem 1 — Overflow-Free Exact Faddeeva–Tukey Line Shape, Multiplicative Window Transfer Function, and Rise-Time Narrowing:** For any single- or $N$-segment piecewise damped linear chirp ($A(t) = A_k e^{-\gamma_k t}$, $f_{\mathrm{inst}}(t) = f_{0,k} + \dot{f}_k t$ on $[t_{a,k}, t_{b,k}] \subseteq [0, \min(T, t_{\mathrm{coll}})]$) multiplied by a rectangular ($\alpha=0$), Tukey ($0<\alpha<1$), or Hann ($\alpha=1$) window on $[0, T]$, the exact complex Fourier spectrum is a finite linear combination of Faddeeva functions $w(z) = e^{-z^2}\operatorname{erfc}(-iz)$ evaluated strictly in the upper half-plane $\operatorname{Im}(z) \ge 0$ (eliminating the $\operatorname{erfi}$ numerical overflow present in `NRPMw`, `arXiv:2205.09112`; verified to relative error $1.46\times 10^{-14}$–$1.86\times 10^{-14}$ for continuous tapers and $1.71\times 10^{-9}$ for 2-segment piecewise chirps). For zero-chirp modes ($\dot{f}=0$), the finite window and taper factor out **exactly** as a multiplicative transfer function acting on the infinite-window Lorentzian $1/s$ ($s = \gamma + i2\pi(f-f_0)$):
   $$\mathcal{T}_{\mathrm{Tukey}}(s; T, \alpha) = \frac{\Omega_w^2}{2(s^2 + \Omega_w^2)}\left(1 + e^{-s T_1} - e^{-s(T - T_1)} - e^{-s T}\right), \qquad T_1 = \frac{\alpha T}{2}, \quad \Omega_w = \frac{2\pi}{\alpha T}$$
   (verified to $1.57\times 10^{-16}$–$4.25\times 10^{-15}$), smoothly unifying rectangular ($\alpha\to 0$: $1-e^{-sT}$), Hann ($\alpha\to 1$: $\frac{\Omega_w^2}{2(s^2+\Omega_w^2)}(1-e^{-sT})$), and one-sided turn-on tapers. Evaluating $|\mathcal{T}_{\mathrm{Tukey}}(\gamma_2+\gamma_0)/\mathcal{T}_{\mathrm{Tukey}}(\gamma_2)|^2$ proves **window-induced selective suppression** of short-lived secondary modes ($f_1, f_3$, damping rate $\gamma_{1,3} = \gamma_2+\gamma_0 \gg \gamma_2$) relative to $f_2$ (e.g., increasing $\alpha$ from $0.05$ to $0.25$ at $T=20\,\mathrm{ms}, \gamma_2=0.12\,\mathrm{ms}^{-1}, \gamma_0=0.40\,\mathrm{ms}^{-1}$ suppresses $P_1/P_2$ by an exact factor $0.512146$, verified to $3.33\times 10^{-16}$). Furthermore, finite excitation rise time $A_{\mathrm{exc}}(t) \propto e^{-\gamma_2 t} - e^{-\gamma_{\mathrm{rise}} t}$ ($r = \gamma_2/\gamma_{\mathrm{rise}} \in (0,1)$) yields a two-pole spectrum with $O(\Delta f^{-4})$ wings that **narrows** the peak relative to a pure Lorentzian by the exact factor
   $$\frac{\mathrm{FWHM}_{\mathrm{exc}}(r)}{\mathrm{FWHM}_{\mathrm{Lor}}} = \sqrt{\frac{\sqrt{(1+r^2)^2 + 4r^2} - (1+r^2)}{2r^2}} \in \left[\sqrt{\sqrt{2}-1},\, 1\right] = [0.643594,\, 1].$$

2. **Theorem 2 — Dimensionless Chirp Fresnel Master Curves, Rectangular Power-Tail Moment Divergence, Smooth-Taper Skewness Competition, and Component/Weighting Corrections:** In dimensionless detuning $x = 2\pi(f-f_0)/\gamma$ and chirp Fresnel number $\chi = \pi\dot{f}/\gamma^2$, the infinite-window sharp-turn-on damped-chirp power spectrum $|F(x;\chi)|^2$ obeys exact small-$|\chi|$ scaling laws:
   $$x_{\mathrm{pk}} = 4\chi + O(\chi^3) \;\; \Bigl(f_{\mathrm{pk}} - f_0 = \frac{2\dot{f}}{\gamma} = 4(\bar{f}-f_0)\Bigr), \quad \mathcal{D}(\chi) = 1 - 4\chi^2 + O(\chi^4), \quad \frac{\mathrm{FWHM}}{W_0} = 1 + 5\chi^2 + O(\chi^4), \quad \frac{W_R}{W_L} = 1 - 4\chi + O(\chi^2),$$
   where $W_0 = \gamma/\pi$. It exhibits three analytical regimes: (I) damping-dominated ($|\chi|\lesssim 0.25$); (II) the **Fresnel-diffraction plateau** ($0.25 \lesssim |\chi| \lesssim 25$), where $\mathrm{FWHM} \approx (0.87\text{–}0.89)\sqrt{|\dot{f}|}$ ($\chi \in [5,20]$) and the sharp turn-on Cornu-spiral lobe locks the half-maximum ratio below unity at $W_R/W_L \in [0.646, 0.733]$ for $\chi \in [0.5, 20]$ (minimum $0.64610$ at $\chi=0.82$), and by conjugation symmetry $F(-x;-\chi)=F^*(x;\chi)$ above unity for $-25 \lesssim \chi < 0$; and (III) the stationary-phase Cornu-spiral regime ($|\chi| \gtrsim 50$), where $x_{\mathrm{pk}}/\sqrt{\chi} \to \sqrt{2\pi}\,u_{\mathrm{Fr}} = 3.0511$ ($u_{\mathrm{Fr}}=1.2172$), $\chi\mathcal{D}(\chi) \to 4.3054$ ($37.0\%$ overshoot above stationary phase), and the outer right exponential tail lifts above half-maximum so outer $W_R/W_L \propto \sqrt{\chi} > 1$.
   - **Rectangular-window power tail & undefined higher moments:** Because the abrupt turn-on at $t=0$ gives $|F(x;\chi)|^2 = x^{-2} - x^{-4} + 8\chi x^{-5} + O(x^{-6})$ as $|x|\to\infty$ (verified to $1.27\times 10^{-9}$ at $x=\pm 500$), **the variance diverges linearly** with symmetric frequency cutoff $X$ ($\sigma_x^2(X) = \frac{2X}{\pi} + O(1)$) and **the third central moment $\mu_3$ does not exist**. Under a symmetric cutoff $[x_c - X, x_c + X]$, the truncated third central moment diverges linearly as $\mu_{3,x}(X; x_c) = \frac{2(x_c - 3\chi)}{\pi} X + O(1)$, which is **negative** for an upward chirp ($\chi > 0$) for both standard centers ($-\frac{6\chi}{\pi}X$ around $f_0$, $-\frac{4\chi}{\pi}X$ around $\bar{f}$; verified to $<0.3\%$ at $X=5000$ and for finite $T=20\,\mathrm{ms}$).
   - **Smooth-taper third-moment sign competition:** Under any continuous taper ($\alpha > 0$, $R(0)=R(T)=0$), $\mu_3$ is finite but splits into competing terms $\mu_{3,\mathrm{frq}} \propto +\dot{f}^3$ and the early-turn-on envelope-gradient cross term $\mu_{3,\mathrm{env}} \propto -\dot{f}$ (plus curvature $-\frac{1}{(2\pi)^2}\langle\ddot{f}_{\mathrm{inst}}\rangle$). As $\alpha\to 0^+$, $\mu_3(\alpha) \sim \frac{3 A_0^2}{32 E T_1}[(f_0-\bar{f})+e^{-2\gamma T}(f_T-\bar{f})] \propto -\dot{f}/(\alpha T) \to -\infty$ (verified to $1.5\%$ at $\alpha=0.005$); even under Hann tapering, a pure linear upward chirp has $\mu_3 < 0$ at moderate drift and turns positive only at strong chirp. On the 13 real NR runs under Hann tapering, $\mu_{3,F} < 0$ in **11/13** runs (including **5/7** positive-$\chi_1$ runs); and under rectangular windows, **11/13** NR runs have $W_R/W_L < 1$ (**7/7** positive-$\chi_1$ and **4/6** negative-$\chi_1$, whereas the 1-segment linear chirp gives $W_R/W_L > 1$ for all 6/6 negative-$\chi_1$ runs), showing via phase-vs-amplitude ablation that nonlinear/non-monotonic NR phase evolution and FM modulation override the single-chirp Fresnel sign prediction.
   - Real-polarization $h_+$ mirror leakage from $-f_2$ is suppressed by Tukey tapering to $O(\gamma\Omega_w^2/(4\pi f_2)^3)$ ($|\Delta W| \le 0.15\,\mathrm{Hz}$ across tested NR runs), while $f^p$-weighted spectra ($f^p |\tilde{h}|^2$) shift peak frequency by $+\frac{p\Delta_0^2}{2f_2}$ and asymmetry by $+\frac{p\Delta_0}{f_2}$.

3. **Theorem 3 — Exact Zero-Skewness Theorem and Parseval Cumulant Separation:** Any windowed real amplitude envelope $R(t) = w(t)A(t)$ oscillating at constant instantaneous frequency $f_{\mathrm{inst}} \equiv f_0$ produces a strictly even power spectrum around $f_0$ ($\mu_{2k+1} \equiv 0$, $W_R/W_L \equiv 1$; verified to pointwise even error $5.77\times 10^{-16}$): single-mode spectral asymmetry strictly requires $\dot{f}_{\mathrm{inst}}(t) \neq 0$ (or multi-mode interference / $f^p$-weighting). For any $C^1$ windowed complex signal $g(t) = R(t)e^{i\Phi(t)}$ with $R(0)=R(T)=0$, Parseval's theorem exactly separates the spectral mean, variance, and third central moment into time-domain amplitude, frequency-evolution, curvature, and window-taper contributions:
   $$\sigma_f^2 = \sigma_{\mathrm{amp}}^2 + \sigma_{\mathrm{frq}}^2 + \sigma_{\mathrm{win}}^2, \qquad \mu_3 = \underbrace{\langle (f_{\mathrm{inst}}-\bar{f})^3\rangle}_{\mu_{3,\mathrm{frq}}} + \underbrace{\frac{3}{(2\pi)^2}\left\langle(f_{\mathrm{inst}}-\bar{f})\left(\frac{R'}{R}\right)^2\right\rangle}_{\mu_{3,\mathrm{env}}} \underbrace{- \frac{1}{(2\pi)^2}\langle \ddot{f}_{\mathrm{inst}}\rangle}_{\mu_{3,\mathrm{curv}}}$$
   (verified across all 13 Hann-windowed NR runs with max relative $\sigma_f$ discrepancy $8.93\times 10^{-3}$ due solely to finite sampling/differentiation).

4. **Theorem 4 — Coherent AM–FM Sideband Interference Theorem for $f_1$ and $f_3$:** Quasi-radial remnant oscillations at frequency $f_{\mathrm{mod}} \simeq f_0$ (damping rate $\gamma_0$) simultaneously modulate $h_{22}$ amplitude ($m_{\mathrm{AM}}$) and instantaneous frequency ($\Delta f_0$, phase index $\beta_{\mathrm{FM}} = 2\pi\Delta f_0/\sqrt{(2\pi f_{\mathrm{mod}})^2+\gamma_0^2}$) with exact damped-FM phase lag $\phi_{\mathrm{lag}} = \delta\psi - \theta_0$, $\theta_0 = \arctan(\gamma_0/(2\pi f_{\mathrm{mod}}))$ (derivative identity verified to $9.08\times 10^{-9}$). The spectrum admits an exact convergent damped Bessel–Faddeeva–Tukey series (verified to relative error $2.08\times 10^{-13}$ against quadrature), yielding four closed-form properties:
   - **Sideband height asymmetry:** In exact anti-phase ($\phi_{\mathrm{lag}} = 0$, zero damping), the $n$-th sideband amplitude ratio satisfies the exact all-orders Bessel identity $|C_{f_2-nf_{\mathrm{mod}}}/C_{f_2+nf_{\mathrm{mod}}}| = |(\beta_{\mathrm{FM}}+nm_{\mathrm{AM}})/(\beta_{\mathrm{FM}}-nm_{\mathrm{AM}})|$ (verified to $<10^{-13}$); at finite damping and arbitrary phase lag $\delta\psi$, first-order pole residues satisfy
     $$\frac{|C_{f_1}|^2}{|C_{f_3}|^2} = \frac{m_{\mathrm{AM}}^2 + \beta_{\mathrm{FM}}^2 + 2m_{\mathrm{AM}}\beta_{\mathrm{FM}}\cos(\delta\psi - \theta_0)}{m_{\mathrm{AM}}^2 + \beta_{\mathrm{FM}}^2 - 2m_{\mathrm{AM}}\beta_{\mathrm{FM}}\cos(\delta\psi - \theta_0)},$$
     explaining why $P_1 > P_3$ holds across moderate-mass remnants ($12/13$ NR runs, $P_1/P_3 \in [1.68, 13.15]$) and drops toward unity near prompt collapse where $\beta_{\mathrm{FM}} \gg m_{\mathrm{AM}}$ (`SFHo_M135135`, $m_{\mathrm{AM}}=0.13, \beta_{\mathrm{FM}}=0.89$: $P_1/P_3 = 0.70$, predicted $1.29$).
   - **Additive sideband pole damping & validity limits for widths:** Every first-order sideband term carries total damping rate $\gamma_{1,3} = \gamma_2 + \gamma_0 > \gamma_2$. In the **zero-chirp, isolated-peak Lorentzian limit** ($|\chi_2|\ll 1$, negligible carrier-wing overlap), this gives $W_{1,3}^{\mathrm{Lor}} = (\gamma_2+\gamma_0)/\pi > \gamma_2/\pi$. However, this inequality does **not** hold universally in chirped, destructively interfered spectra: (i) when $|\chi_2|\gtrsim 1$, $f_2$ is strongly chirp-broadened while sidebands are not; and (ii) destructive AM–FM cancellation suppresses $f_3$ to $P_3/P_2 \sim 7\times 10^{-4}\text{–}1.2\times 10^{-2}$ in 11/13 runs, leaving $f_3$ contaminated by carrier wings and interference fringes. Empirically on the 13 NR runs, $W_1 > W_2$ holds in **11/13** NR runs (**11/13** in the AM–FM model), whereas $W_3 > W_2$ holds in only **6/13** NR runs (**7/13** in the AM–FM model).
   - **Chirp-skewness suppression:** The effective chirp Fresnel number of the sidebands is suppressed by $\chi_{1,3}/\chi_2 = [\gamma_2/(\gamma_2+\gamma_0)]^2 \ll 1$, reducing chirp broadening/skewness of $f_1, f_3$ and boosting $P_{1,3}/P_2$ by $\mathcal{D}(\chi_2)^{-1}$ in strongly chirping remnants.
   - **Early-chirp sideband centroid shift:** At small $|\chi_2|$, $\frac{1}{2}(f_{1,\mathrm{pk}} + f_{3,\mathrm{pk}}) - f_{2,\mathrm{pk}} = -\frac{2\gamma_0 \dot{f}_2}{\gamma_2(\gamma_2+\gamma_0)} + O(\chi_2^3)$ (verified to $0.25\%$ at $\chi_2=0.0079$).

5. **Theorem 5 — GW Energetics–Damping Balance, Universal Anti-Phase AM–FM Coupling, and Zero-Fit NR Benchmarks (vs Constant-Frequency Baseline):**
   - **GW energetics–damping balance:** $\gamma_2 = \frac{L_{22,0}}{2E_{22}}(1-e^{-2\gamma_2 t_{\mathrm{coll}}})$ links post-merger $(2,\pm 2)$ emission (carrying $84.4\%$–$92.7\%$ of total post-merger GW energy $E_{\mathrm{PM}} \in [0.0143, 0.0559]\,M_\odot$) to $\tau_2 = 1/\gamma_2 \in [5.14, 17.61]\,\mathrm{ms}$ ($6$–$30\times$ faster than linear non-rotating $f$-mode radiation damping).
   - **Universal anti-phase AM–FM coupling:** During a radial bounce, core expansion lowers $f_2 \propto \bar{\rho}^{1/2} \propto R^{-3/2}$ while bar elongation increases the quadrupole deformation $\delta I_2$ faster than $R^3$ (so $A \propto \delta I_2 f_2^2$ rises as $f_2$ falls), confirmed in **13/13** NR runs ($\operatorname{corr}(\delta A, \delta f) \in [-0.761, -0.470]$). *(An earlier untested toy virial contraction law for the sign of $\dot{f}_2$ has been withdrawn; see Derivation and Verification Check 5.)*
   - **Zero-fit $f_2$ validation scoped strictly against the constant-frequency ($\dot{f}=0$) baseline** (same time-domain extraction, zero Fourier fitting, all 13 NR runs):
     - Including piecewise frequency drift improves **local spectral profile overlap** across all three windows—median `0.932 / 0.938 / 0.957` (Rect / Tuk25 / Hann) for the 2-segment chirp vs `0.879 / 0.871 / 0.843` for the zero-drift baseline (`0.893 / 0.874 / 0.939` for 1-segment)—and improves **Hann FWHM error** (`13.3%` 1-segment, `15.0%` 2-segment vs `18.4%` zero-drift).
     - However, **rectangular FWHM error** is essentially unchanged (`28.5%` zero-drift vs `29.2%` 1-seg / `29.6%` 2-seg), **Tukey(0.25) FWHM error** is larger for 2-segment (`36.2%` vs `28.0%` zero-drift, `23.2%` 1-seg), and the **zero-drift baseline achieves smaller median peak-frequency error** (`11.0 / 15.0 / 21.0 Hz` vs `33.0 / 32.0 / 52.0 Hz` for 2-segment) and **smaller `Tukey(0.25)/Rect` peak-power ratio error** (`6.3%` vs `9.9%` for 2-segment, `12.0%` for 1-segment), showing that Theorem 1's zero-drift transfer function already captures the leading window peak-power attenuation while linear/2-segment chirp extrapolation biases peak location.
   - **Zero-fit 3-peak $(f_1, f_2, f_3)$ benchmark:** The coherent AM–FM model achieves Spearman rank correlations $\rho(P_1/P_2) = +0.775$, $\rho(P_1/P_3) = +0.604$, and $\rho(\mathrm{Sup}_{f_1/f_2}) = +0.797$, reproducing selective Tukey($0.05\to 0.25$) suppression of $P_1/P_2$ in **13/13** NR runs (NR: $[0.053, 0.647]$, Theory: $[0.233, 0.665]$), and broader $f_1$ ($W_1 > W_2$) in **11/13** runs, while failing to produce broader $f_3$ ($W_3 > W_2$ in only 6/13 NR, 7/13 Theory).

## Claim

**partial result**

This work establishes a closed-form analytical forward spectral line-shape theory mapping a remnant's physical time-domain excitation, damping, piecewise frequency evolution, collapse cutoff, and coherent radial–quadrupolar AM–FM coupling—together with the exact observation interval and window/taper—to the Fourier profiles, widths, cumulants, window transfer functions, and sideband amplitude ratios of $f_2$, $f_1$, and $f_3$ without fitting peak shapes to target spectra. It is strictly a **partial result** rather than a full solution to PC-5332 because:
1. Predicting the nonlinear post-merger remnant dynamical parameters $(\gamma_2, \dot{f}_2, t_{\mathrm{coll}}, f_{\mathrm{mod}}, \gamma_0, m_{\mathrm{AM}}, \beta_{\mathrm{FM}}, \delta\psi)$ purely from a cold nuclear equation of state and binary initial data $(m_1, m_2, \tilde{\Lambda})$—without solving 3D nonlinear GR(M)HD—remains open. In particular, predicting the sign and magnitude of $\dot{f}_2$ from remnant equilibrium structure is not achieved here (comparing standard- and high-resolution pairs `DD2_M135135_SR` vs `HR` and `LS220_M135135_SR` vs `HR` also shows $\sim 15\%$–$35\%$ resolution-dependent variation in $\gamma_2$ and $\dot{f}_2$, consistent with Breschi et al., `arXiv:2205.09112`, App. D).
2. On the 13 NR waveforms with zero-fit time-domain extraction, piecewise linear-chirp models improve overall local spectral overlap and Hann FWHM widths over the zero-drift constant-frequency baseline, but do **not** improve rectangular FWHM error, peak-frequency error, `Tukey(0.25)/Rect` peak-power ratio error, or reliably predict the sign of $W_R/W_L - 1$ (since nonlinear/non-monotonic NR phase trajectories and FM oscillations override single-segment linear-chirp asymmetry in 4/6 negative-chirp runs).
3. The analytical sideband theory models the $f_{2\pm 0}$ radial–quadrupolar modulation channel ($f_1 = f_{2-0}$, $f_3 = f_{2+0}$), whereas Type II/III remnants (Bauswein & Stergioulas, `arXiv:1502.03176`) also contain an independent spiral-deformation mode $f_{\mathrm{spiral}}$ that can blend with $f_{2-0}$; and for $f_3$, destructive AM–FM cancellation and carrier chirp broadening prevent the isolated-Lorentzian width inequality $W_3 > W_2$ from holding (6/13 NR runs).
4. On early-collapsing simulations (`LS220_M144139`, $t_{\mathrm{coll}} = 6.43\,\mathrm{ms}$ inside $T=18.6\,\mathrm{ms}$), an idealized step cutoff at $t_{\mathrm{coll}}$ with constant $\gamma_2$ over-weights the pre-collapse segment under a Hann window centered after collapse (`WH_2s = 598.0 Hz` vs `271.9 Hz`), indicating that a smooth collapse roll-off envelope is needed when $T \gg t_{\mathrm{coll}}$.

## Which open part

Physics Commons problem **PC-5332** (posed by Huang et al., Phys. Rev. Lett. 129, 181101 (2022), `arXiv:2203.04528`, Supplemental Material Sec. III: *"there are currently no analytical clues about the shape and width of the peaks"*) asks to:
1. Derive the Fourier spectral profiles of the resolved post-merger peaks $f_2$, $f_1$, and $f_3$—including their widths and asymmetries—from the excitation, damping, and frequency evolution of the remnant;
2. Determine these features from physical inputs without fitting peak shapes to the target spectrum; and
3. Account separately for the effect of the chosen time interval, strain component, and taper window.

Prior work left all three parts open:
- Huang et al. (`arXiv:2203.04528`, Supplemental Sec. III, Eqs. S6–S7) fit $f_1$ with a free Gaussian and $f_2$ with a free skew-Gaussian directly to each target spectrum.
- Vretinaris et al. (`arXiv:2501.11518`, `[progress]`, Sec. II.B, Eqs. 1–2) and Soultanis, Bauswein & Stergioulas (`arXiv:2111.08353`) fit 4-oscillator damped chirped sinusoids directly to target signals/spectra with free amplitudes, damping times, and drift rates; neither derives analytical Fourier line shapes, widths, cumulant decompositions, sideband interference ratios, or window separation.
- Tsang et al. (`arXiv:1907.02424`, Eqs. 9–10) fit pure Lorentzians solely to $f_2$ with free width parameters, omitting frequency drift, asymmetry, secondary peaks, and window convolution.
- Breschi et al. (`arXiv:2205.09112`, `NRPMw`, Eqs. 8–9, Table I) construct frequency-domain Gaussian wavelets using $\operatorname{erfi}$ with sharp truncation (requiring piecewise approximations in App. A to avoid overflow), empirical quasi-universal fits for $M\Re(\beta_{\mathrm{peak}})$ ($27\%$ error) and $M\Gamma_{\mathrm{fm}}$ ($98\%$ error), and free $\{\phi_{\mathrm{PM}}, t_{\mathrm{coll}}, \alpha_{\mathrm{peak}}\}$; they do not derive FWHM/asymmetry/cumulant laws, sideband interference ratios, or exact finite-window taper separation.

Our submission resolves the **analytical forward spectral theory and exact window/taper separation** (parts 1 and 3, plus a strictly time-domain zero-fit benchmark toward part 2), leaving open the purely initial-data-to-remnant-hydrodynamics closure and full nonlinear phase/collapse-envelope modeling.

## Derivation

### Conventions and Problem Setup

Let $h_{22}(t) = R\,h^{22}(t) = A(t)\,e^{+i\Phi(t)}$ denote the complex $(\ell,m)=(2,2)$ strain mode (with $A(t) \ge 0$, instantaneous frequency $f_{\mathrm{inst}}(t) = \dot{\Phi}(t)/(2\pi) > 0$, and real polarizations $h_+(t) = \operatorname{Re}[h_{22}(t)]$, $h_\times(t) = -\operatorname{Im}[h_{22}(t)]$ along the binary axis up to constant spin-weighted spherical-harmonic factors). On a stated post-merger observation interval $t \in [0, T]$ with real taper window $w(t)$ supported on $[0, T]$, the windowed Fourier transform and one-sided power spectrum are
$$\tilde{g}(f) = \int_0^T w(t)\,h_{22}(t)\,e^{-i2\pi f t}\,\mathrm{d}t, \qquad P(f) = |\tilde{g}(f)|^2.$$
We consider the standard one-parameter Tukey taper family with cosine fraction $\alpha \in [0, 1]$, transition length $T_1 = \alpha T/2$, $T_2 = T - T_1$, and taper angular frequency $\Omega_w = \pi/T_1 = 2\pi/(\alpha T)$ ($f_w = \Omega_w/(2\pi) = 1/(\alpha T)$):
$$w_{\mathrm{Tukey}}(t; T, \alpha) = \begin{cases} \frac{1}{2}\bigl(1 - \cos(\Omega_w t)\bigr), & 0 \le t < T_1, \\ 1, & T_1 \le t \le T_2, \\ \frac{1}{2}\bigl(1 + \cos[\Omega_w(t - T_2)]\bigr), & T_2 < t \le T, \end{cases}$$
which reduces continuously to the rectangular window at $\alpha \to 0$ and to the Hann window at $\alpha = 1$.

---

### Theorem 1: Overflow-Free Exact Faddeeva–Tukey Line Shape, Window Transfer Function, and Rise-Time Narrowing

#### 1.1 Exact Elementary Chirp Segment Integral via the Faddeeva Function

Consider a damped linear-chirp segment on $[t_1, t_2] \subseteq [0, T]$ with amplitude $A_0 e^{-\gamma t}$, linear frequency $f_{\mathrm{inst}}(t) = f_0 + \dot{f} t$, and phase offset $\phi_{\mathrm{off}}$:
$$I(f; t_1, t_2, \gamma, f_0, \dot{f}, \phi_{\mathrm{off}}) = e^{i\phi_{\mathrm{off}}} \int_{t_1}^{t_2} \exp\!\bigl(-s t + i\sigma t^2\bigr)\,\mathrm{d}t,$$
where $s = \gamma + i2\pi(f - f_0)$ ($\operatorname{Re} s = \gamma > 0$) and $\sigma = \pi\dot{f} \in \mathbb{R}$. For $\sigma = 0$,
$$I(f; t_1, t_2, \gamma, f_0, 0, \phi_{\mathrm{off}}) = e^{i\phi_{\mathrm{off}}} \frac{e^{-s t_1} - e^{-s t_2}}{s}.$$
For $\sigma \neq 0$, write $\eta = \operatorname{sgn}(\sigma) \in \{+1,-1\}$ and define $c = \sqrt{|\sigma|}\,e^{-i\eta\pi/4}$, so that $c^2 = -i\sigma$ and $\operatorname{Re}(c) > 0$. Completing the square gives $-s t + i\sigma t^2 = -c^2(t + is/(2\sigma))^2 + is^2/(4\sigma)$. Substituting $u = c(t + is/(2\sigma))$ with endpoints $u_j = c(t_j + is/(2\sigma))$ ($j=1,2$) yields
$$I = e^{i\phi_{\mathrm{off}}}\,\frac{\sqrt{\pi}}{2c}\,e^{is^2/(4\sigma)}\bigl[\operatorname{erfc}(u_1) - \operatorname{erfc}(u_2)\bigr].$$
To eliminate the $\operatorname{erfi}$ overflow of `NRPMw` (`arXiv:2205.09112`, Eq. 8) identically for all $(f, \gamma, \dot{f}, t_1, t_2)$, we express $\operatorname{erfc}(u)$ strictly through the Faddeeva function $w(z) = e^{-z^2}\operatorname{erfc}(-iz)$, which satisfies $|w(z)| \le 1$ everywhere in $\operatorname{Im}(z) \ge 0$:
- If $\operatorname{Re}(u) \ge 0$, then $\operatorname{Im}(iu) = \operatorname{Re}(u) \ge 0$ and $\operatorname{erfc}(u) = e^{-u^2} w(iu)$.
- If $\operatorname{Re}(u) < 0$, use $\operatorname{erfc}(u) = 2 - e^{-u^2} w(-iu)$ with $\operatorname{Im}(-iu) = -\operatorname{Re}(u) > 0$.

Since $p_j \equiv e^{is^2/(4\sigma)} e^{-u_j^2} = e^{-s t_j + i\sigma t_j^2}$ satisfies $|p_j| = e^{-\gamma t_j} \le 1$, we obtain four overflow-free branch formulas:
$$I = e^{i\phi_{\mathrm{off}}}\frac{\sqrt{\pi}}{2c}\begin{cases}
p_1 w(iu_1) - p_2 w(iu_2), & \operatorname{Re}u_1 \ge 0,\; \operatorname{Re}u_2 \ge 0, \\
-p_1 w(-iu_1) + p_2 w(-iu_2), & \operatorname{Re}u_1 < 0,\; \operatorname{Re}u_2 < 0, \\
2 e^{is^2/(4\sigma)} - p_1 w(-iu_1) - p_2 w(iu_2), & \operatorname{Re}u_1 < 0,\; \operatorname{Re}u_2 \ge 0, \\
-2 e^{is^2/(4\sigma)} + p_1 w(iu_1) + p_2 w(-iu_2), & \operatorname{Re}u_1 \ge 0,\; \operatorname{Re}u_2 < 0.
\end{cases}$$
In the crossing branches ($\operatorname{Re}u_1 \cdot \operatorname{Re}u_2 < 0$), the stationary point $t_* = (f-f_0)/\dot{f}$ lies inside $(t_1, t_2)$, where $\operatorname{Re}[is^2/(4\sigma)] = -\gamma t_* < 0$, so $|e^{is^2/(4\sigma)}| = e^{-\gamma t_*} \le 1$ is also bounded.

#### 1.2 Exact Tukey/Hann/Piecewise Decomposition

On the three Tukey sub-intervals $[0, T_1]$, $[T_1, T_2]$, $[T_2, T]$ intersected with any collapse cutoff $[0, t_{\mathrm{coll}}]$ (or continuous $N$-segment piecewise-linear chirp $[t_{a,k}, t_{b,k}]$), writing $\cos(\Omega_w t) = \frac{1}{2}(e^{i2\pi f_w t} + e^{-i2\pi f_w t})$ shifts $f_0 \mapsto f_0 \pm f_w$ on the ramps. Setting $b_1 = \min(T_1, t_{\mathrm{coll}})$ and $b_2 = \min(T_2, t_{\mathrm{coll}})$:
$$\begin{aligned}
\tilde{g}_{\mathrm{Tukey}}(f) &= \tfrac{1}{2} I(f;0,b_1,\gamma,f_0,\dot{f},\phi_{\mathrm{off}}) - \tfrac{1}{4}\sum_{\pm} I(f;0,b_1,\gamma,f_0\pm f_w,\dot{f},\phi_{\mathrm{off}}) \\
&\quad + \mathbf{1}_{b_2>T_1}\, I(f;T_1,b_2,\gamma,f_0,\dot{f},\phi_{\mathrm{off}}) \\
&\quad + \mathbf{1}_{t_{\mathrm{coll}}>T_2}\!\left[\tfrac{1}{2} I(f;T_2,t_{\mathrm{coll}},\gamma,f_0,\dot{f},\phi_{\mathrm{off}}) + \tfrac{1}{4}\sum_{\pm} I(f;T_2,t_{\mathrm{coll}},\gamma,f_0\pm f_w,\dot{f},\phi_{\mathrm{off}}\mp 2\pi f_w T_2)\right].
\end{aligned}$$
For $N$-segment piecewise continuous frequency evolution (such as Soultanis et al.'s early/late frequency evolution, `arXiv:2111.08353`), each segment $[t_{a,k}, t_{b,k}]$ is intersected with the three Tukey zones and summed with continuous phase offsets $\phi_{\mathrm{off},k+1} = \phi_{\mathrm{off},k} + 2\pi[(f_{0,k}t_{b,k} + \frac{1}{2}\dot{f}_k t_{b,k}^2) - (f_{0,k+1}t_{b,k} + \frac{1}{2}\dot{f}_{k+1}t_{b,k}^2)]$.

#### 1.3 Exact Multiplicative Tukey Window Transfer Function and Selective Mode Suppression

When $\dot{f} = 0$ and $t_{\mathrm{coll}} \ge T$, applying integration by parts twice to $\int_0^T w_{\mathrm{Tukey}}(t)\,e^{-st}\,\mathrm{d}t$ (using $w(0)=w(T)=w'(0)=w'(T)=0$ and $w''(t) = \frac{\Omega_w^2}{2}\cos(\Omega_w t)$ on $[0, T_1]$, $-\frac{\Omega_w^2}{2}\cos[\Omega_w(t-T_2)]$ on $[T_2, T]$) yields the exact factorization:
$$\tilde{g}_{\mathrm{Tukey}}(f) = \frac{A_0}{s}\,\mathcal{T}_{\mathrm{Tukey}}(s; T, \alpha), \qquad \mathcal{T}_{\mathrm{Tukey}}(s; T, \alpha) = \frac{\Omega_w^2}{2(s^2 + \Omega_w^2)}\left(1 + e^{-s T_1} - e^{-s(T - T_1)} - e^{-s T}\right),$$
reducing continuously to rectangular ($\alpha \to 0$: $1 - e^{-sT}$), Hann ($\alpha = 1$: $\frac{\Omega_w^2}{2(s^2+\Omega_w^2)}(1 - e^{-sT})$), and one-sided turn-on ($T \to \infty$ at fixed $T_1$: $\frac{\Omega_w^2}{2(s^2+\Omega_w^2)}(1 + e^{-sT_1})$). At resonance ($s = \gamma > 0$), $\mathcal{T}_{\mathrm{Tukey}}(\gamma; T, \alpha)$ is strictly decreasing in $\gamma T_1$: increasing $\alpha$ from $\alpha_A$ to $\alpha_B > \alpha_A$ suppresses short-lived secondary modes ($\gamma_{1,3} = \gamma_2 + \gamma_0 \gg \gamma_2$) relative to $f_2$ by the exact factor
$$\mathrm{Sup}_{f_1/f_2}(\alpha_A \to \alpha_B) \equiv \frac{(P_1/P_2)_{\alpha_B}}{(P_1/P_2)_{\alpha_A}} = \left|\frac{\mathcal{T}_{\mathrm{Tukey}}(\gamma_2+\gamma_0; T, \alpha_B)\,/\,\mathcal{T}_{\mathrm{Tukey}}(\gamma_2; T, \alpha_B)}{\mathcal{T}_{\mathrm{Tukey}}(\gamma_2+\gamma_0; T, \alpha_A)\,/\,\mathcal{T}_{\mathrm{Tukey}}(\gamma_2; T, \alpha_A)}\right|^2 < 1.$$

#### 1.4 Finite Rise-Time Excitation Narrowing Law

For finite excitation rise timescale $\gamma_{\mathrm{rise}}^{-1}$ ($A_{\mathrm{exc}}(t) = A_{\mathrm{eff}}(e^{-\gamma_2 t} - e^{-\gamma_{\mathrm{rise}} t})\Theta(t)$, $r \equiv \gamma_2/\gamma_{\mathrm{rise}} \in (0,1)$), the infinite-window zero-chirp Fourier transform is the two-pole product $\tilde{h}_{\mathrm{exc}}(f) = \frac{A_{\mathrm{eff}}(\gamma_{\mathrm{rise}}-\gamma_2)}{(\gamma_2+i\Delta\omega)(\gamma_{\mathrm{rise}}+i\Delta\omega)}$ with $\Delta\omega = 2\pi(f-f_0)$ and $O(\Delta\omega^{-4})$ power wings. Solving $P_{\mathrm{exc}}(\Delta\omega_{1/2}) = \frac{1}{2}P_{\mathrm{exc}}(0)$ gives $r^2 u^2 + (1+r^2)u - 1 = 0$ for $u = (\Delta\omega_{1/2}/\gamma_2)^2$, yielding exact monotonic narrowing:
$$\frac{\mathrm{FWHM}_{\mathrm{exc}}(r)}{\mathrm{FWHM}_{\mathrm{Lor}}} = \sqrt{\frac{\sqrt{(1+r^2)^2 + 4r^2} - (1+r^2)}{2r^2}} \in \left[\sqrt{\sqrt{2}-1},\, 1\right] = [0.643594,\, 1].$$

---

### Theorem 2: Dimensionless Chirp Fresnel Master Curves, Rectangular Moment Divergence, and Smooth-Taper Skewness Competition

#### 2.1 Dimensionless Formulation and Exact Small-$\chi$ Perturbation Expansion

For an infinite-window damped linear chirp ($T \to \infty$, $\alpha = 0$), rescaling $\tau = \gamma t$ reduces the spectrum to a universal one-parameter function of dimensionless detuning $x = 2\pi(f - f_0)/\gamma$ and chirp Fresnel number $\chi = \pi\dot{f}/\gamma^2$:
$$\tilde{h}(f) = \frac{A_0}{\gamma}\,F(x; \chi), \qquad F(x; \chi) = \int_0^\infty e^{-(1+ix)\tau + i\chi\tau^2}\,\mathrm{d}\tau.$$
Because $F(-x; -\chi) = F^*(x; \chi)$, reversing the sign of $\dot{f}$ mirrors $|F(x;\chi)|^2$ across $x=0$ ($W_R/W_L \mapsto (W_R/W_L)^{-1}$); we take $\chi > 0$ below without loss of generality. Expanding $e^{i\chi\tau^2}$ gives the asymptotic series (valid both as $\chi \to 0$ and as $|x|\to\infty$ at fixed $\chi$, up to $O(e^{-x/(2\chi)})$ stationary-phase contributions for $\chi x > 0$):
$$F(x; \chi) \sim \frac{1}{s} + \frac{2i\chi}{s^3} - \frac{12\chi^2}{s^5} + O(\chi^3 s^{-7}), \qquad s = 1 + ix,$$
whence
$$|F(x; \chi)|^2 = \frac{1}{1+x^2} + \frac{8\chi x}{(1+x^2)^3} + \frac{4\chi^2(-5 + 38x^2 - 5x^4)}{(1+x^2)^5} + O(\chi^3).$$
Matching powers of $\chi$ yields four exact small-$\chi$ line-shape laws:
1. **Peak frequency shift:** $x_{\mathrm{pk}} = 4\chi + O(\chi^3)$, i.e. $f_{\mathrm{pk}} - f_0 = \frac{2\dot{f}}{\gamma} = 4(\bar{f} - f_0)$.
2. **Peak-power suppression:** $\mathcal{D}(\chi) \equiv \max_x |F(x;\chi)|^2 = 1 - 4\chi^2 + O(\chi^4)$.
3. **Half-maximum points and FWHM:** $x_R = 1 + 2\chi + 5\chi^2 + O(\chi^3)$ and $x_L = -1 + 2\chi - 5\chi^2 + O(\chi^3)$, giving
   $$\frac{\mathrm{FWHM}(\chi)}{W_0} = \frac{x_R - x_L}{2} = 1 + 5\chi^2 + O(\chi^4), \qquad \frac{W_R}{W_L} = \frac{x_R - x_{\mathrm{pk}}}{x_{\mathrm{pk}} - x_L} = \frac{1 - 2\chi + O(\chi^2)}{1 + 2\chi + O(\chi^2)} = 1 - 4\chi + O(\chi^2).$$
Because $x_{\mathrm{pk}}$ advances by $4\chi$ while the midpoint $\frac{1}{2}(x_L + x_R)$ advances by only $2\chi$, the sharp turn-on pulls the peak closer to the upper half-maximum point ($W_R < W_L$) even though the instantaneous frequency sweeps upward ($\dot{f} > 0$, $\bar{f} > f_0$).

#### 2.2 Three Physical Regimes and Cornu-Spiral Asymptotics ($\chi \to \infty$)

For $\chi \gg 1$, shifting to the stationary point $\tau_* = x/(2\chi)$ gives
$$F(x;\chi) \simeq \sqrt{\frac{\pi}{2\chi}}\,e^{-\frac{x}{2\chi} + i\frac{x^2}{4\chi}}\left[\left(\frac{1}{2} + C(u)\right) + i\left(\frac{1}{2} + S(u)\right)\right], \qquad u = \frac{x}{\sqrt{2\pi\chi}},$$
where $C(u), S(u)$ are the Fresnel integrals. Since $|(\frac{1}{2}+C(u))+i(\frac{1}{2}+S(u))|^2$ attains its global Cornu-spiral maximum $2.74091$ at $u_{\mathrm{Fr}} = 1.2172$ (versus stationary-phase plateau value $2$), we obtain
$$\frac{x_{\mathrm{pk}}}{\sqrt{\chi}} \to \sqrt{2\pi}\,u_{\mathrm{Fr}} = 3.0511, \qquad \chi\,\mathcal{D}(\chi) \to \frac{\pi}{2}\left[\left(\tfrac{1}{2}+C(u_{\mathrm{Fr}})\right)^2 + \left(\tfrac{1}{2}+S(u_{\mathrm{Fr}})\right)^2\right] = 4.3054$$
($37.0\%$ Fresnel overshoot above stationary phase $\pi/\chi$). Across $\chi > 0$, this produces three regimes for the single-segment sharp-turn-on model:
- **Regime I ($|\chi| \lesssim 0.25$):** Damping-dominated, $\mathrm{FWHM} \simeq \frac{\gamma}{\pi}(1 + 5\chi^2)$ and $W_R/W_L \simeq 1 - 4\chi$.
- **Regime II (Fresnel-diffraction plateau, $0.25 \lesssim |\chi| \lesssim 25$):** The peak is dominated by the first Cornu-spiral lobe: $\mathrm{FWHM}/\sqrt{|\dot{f}|} \approx 0.87\text{–}0.89$ ($\chi \in [5, 20]$), while $W_R/W_L$ reaches a minimum $0.64610$ at $\chi = 0.82$ and remains locked in $[0.646, 0.733]$ for $\chi \in [0.5, 20]$ (and symmetrically in $[1.364, 1.548]$ for $\chi \in [-20, -0.5]$).
- **Regime III (Stationary-phase exponential chirp, $|\chi| \gtrsim 50$):** The exponential tail $e^{-x/\chi}$ rises above half-maximum past the Fresnel lobe, giving outer $\mathrm{FWHM} \to \frac{\ln 2}{2\pi}\frac{|\dot{f}|}{\gamma}$ and outer $W_R/W_L \propto \sqrt{\chi} \gg 1$ ($2.863$ at $\chi=100$, $8.067$ at $\chi=1000$).

#### 2.3 Exact Rectangular-Window Power Tail, Divergent Moments, and Smooth-Taper $\mu_3$ Competition

The sharp step turn-on $A(0^+) = A_0 \neq 0$ under a rectangular window ($\alpha = 0$) fundamentally alters all higher spectral moments:
1. **Asymptotic $1/(f-f_0)^2$ tail:** From the large-$|x|$ expansion of Section 2.1,
   $$|F(x; \chi)|^2 = \frac{1}{x^2} - \frac{1}{x^4} + \frac{8\chi}{x^5} + O(x^{-6}) \qquad (|x| \to \infty),$$
   or in physical units $|\tilde{h}(f)|^2 \sim \frac{A_0^2}{4\pi^2(f-f_0)^2}$ (plus $\frac{A_0^2 e^{-2\gamma T}}{4\pi^2(f-f_T)^2}$ from the upper endpoint $f_T = f_0 + \dot{f}T$ at finite $T$).
2. **Divergence of variance and non-existence of $\mu_3$:** Although total power $E = \int_{-\infty}^\infty |F|^2\,\mathrm{d}x = \pi$ is finite and the principal-value mean $\bar{x} = \lim_{X\to\infty}\frac{1}{\pi}\int_{-X}^{X} x|F|^2\,\mathrm{d}x = \chi$ ($\bar{f} = f_0 + \dot{f}/(2\gamma)$) exists, the second central moment diverges linearly with a symmetric cutoff $X$:
   $$\sigma_x^2(X) = \frac{1}{E(X)}\int_{-X}^{X} (x - \bar{x})^2 |F(x;\chi)|^2\,\mathrm{d}x = \frac{2X}{\pi} + O(1) \to +\infty,$$
   and **the third central moment $\mu_3$ is not defined**. Evaluating $\mu_3$ on a symmetric frequency band $[x_c - X, x_c + X]$ centered at any $x_c$ (writing $x = x_c + u$, $u \in [-X, X]$) gives $|F(x_c + u; \chi)|^2 = u^{-2} - 2 x_c u^{-3} + O(u^{-4})$ and $(x_c - \bar{x} + u)^3 = u^3 + 3(x_c - \bar{x})u^2 + O(u)$, so the leading even integrand term is $(3(x_c - \bar{x}) - 2x_c) u^0 = (x_c - 3\bar{x})$, yielding the exact linear divergence
   $$\mu_{3,x}(X; x_c) = \frac{2(x_c - 3\chi)}{\pi}\,X + O(1) \qquad (X \to \infty).$$
   For an upward chirp ($\chi > 0$), this symmetrically truncated third central moment is **negative** and grows linearly with $X$ for both standard cutoffs: $-\frac{6\chi}{\pi} X$ centered at $f_0$ ($x_c = 0$) and $-\frac{4\chi}{\pi} X$ centered at $\bar{f}$ ($x_c = \bar{x} = \chi$), and indeed for any center $x_c < 3\chi$. At finite rectangular duration $[0, T]$, adding the endpoint $t = T$ term yields around $f_c = f_0$:
   $$\mu_3(\Delta F; f_0) = \frac{2\Delta F}{4\pi^2 E}\Bigl[3(f_0 - \bar{f})(1 + e^{-2\gamma T}) - 2 e^{-2\gamma T}(f_0 - f_T)\Bigr] + O(1),$$
   which is likewise strictly negative for $\dot{f} > 0$ and linear in $\Delta F$. Consequently, it is mathematically incorrect to describe a rectangular-window upward chirp as having positive global skewness $\mu_3 > 0$.
3. **Smooth-taper ($\alpha > 0$) third-moment sign competition and $\alpha \to 0^+$ limit:** Under any $C^1$ taper vanishing at $t=0, T$ (such as Tukey $\alpha > 0$ or Hann $\alpha = 1$), $|\tilde{g}(f)|^2 = O(|f|^{-6})$ so $\sigma_f^2$ and $\mu_3$ are strictly finite and obey Theorem 3's Parseval identity. For a pure linear chirp ($\ddot{f} \equiv 0$, $f_{\mathrm{inst}} - \bar{f} = \dot{f}(t - \bar{t})$),
   $$\mu_3 = \underbrace{\dot{f}^3 \langle (t - \bar{t})^3 \rangle}_{\mu_{3,\mathrm{frq}} > 0 \text{ for } \dot{f} > 0} + \underbrace{\frac{3\dot{f}}{(2\pi)^2 E}\int_0^T (t - \bar{t})\,(R'(t))^2\,\mathrm{d}t}_{\mu_{3,\mathrm{env}} < 0 \text{ for } \dot{f} > 0}.$$
   The cubic frequency-trajectory term $\mu_{3,\mathrm{frq}} \propto +\dot{f}^3$ is positive for an exponentially decaying upward chirp, whereas the linear envelope-gradient term $\mu_{3,\mathrm{env}} \propto -\dot{f}$ is **negative** because $(R')^2$ is largest on the early turn-on ramp where $t < \bar{t}$. Using $\int_0^{T_1}(w')^2\,\mathrm{d}t = \frac{\pi^2}{8 T_1}$ on both Tukey ramps yields the exact $\alpha \to 0^+$ divergence
   $$\mu_3(\alpha) \sim \frac{3 A_0^2}{32 E\, T_1}\Bigl[(f_0 - \bar{f}) + e^{-2\gamma T}(f_T - \bar{f})\Bigr] \propto -\frac{\dot{f}}{\alpha T} \to -\infty \qquad (\alpha \to 0^+,\;\dot{f}>0),$$
   smoothly linking the smooth-taper regime to the negative rectangular cutoff divergence. Even for **Hann tapering** ($\alpha = 1$), $\mu_{3,\mathrm{env}}$ outweighs $\mu_{3,\mathrm{frq}}$ at small-to-moderate chirp rates (making $\mu_3 < 0$ for $\dot{f} > 0$); only sufficiently strong chirp (or negative curvature $-\langle \ddot{f} \rangle > 0$) yields $\mu_3 > 0$.

#### 2.4 Real-Polarization Mirror Leakage and $f^p$-Weighting Shifts

For a real polarization $h_+(t) = \frac{1}{2}[h_{22}(t) + h_{22}^*(t)]$, the negative-frequency mirror term at $-f_2$ evaluated at $f \approx +f_2$ has relative amplitude $O(\gamma/(4\pi f_2)) \sim 5\times 10^{-3}$ under a rectangular window, reduced by Tukey tapering ($\alpha > 0$) via Theorem 1's transfer function to $O(\gamma\Omega_w^2/(4\pi f_2)^3) \sim 10^{-5}$ (changing FWHM by $\le 0.15\,\mathrm{Hz}$). For weighted spectra $P_p(f) = f^p P(f)$ ($p=1$ characteristic strain, $p=2$ energy/$\Psi_4$) around a locally symmetric Lorentzian peak $P_0[1 + ((f-f_2)/\Delta_0)^2]^{-1}$ ($\Delta_0 = \mathrm{FWHM}/2$), expanding $\ln[f^p P(f)]$ gives
$$\Delta f_{\mathrm{pk}} = +\frac{p\,\Delta_0^2}{2 f_2} + O\!\left(\frac{\Delta_0^4}{f_2^3}\right), \qquad \Delta\!\left(\frac{W_R}{W_L}\right) = +\frac{p\,\Delta_0}{f_2} + O\!\left(\frac{\Delta_0^2}{f_2^2}\right).$$

---

### Theorem 3: Exact Zero-Skewness Theorem and Parseval Cumulant Separation

#### 3.1 Zero-Skewness Theorem

Let $g(t) = R(t)\,e^{i(2\pi f_0 t + \phi_0)}$ where $R(t) = w(t)A(t)$ is **any** real $L^2(\mathbb{R})$ envelope (arbitrary rise-and-decay asymmetry, multi-bounce AM, collapse cutoff, or asymmetric window) at constant instantaneous frequency $f_0$. Since $R(t) \in \mathbb{R}$, $\tilde{g}^*(f_0 + \Delta f) = e^{-i\phi_0}\int_{\mathbb{R}} R(t)e^{+i2\pi\Delta f t}\,\mathrm{d}t = e^{-2i\phi_0}\tilde{g}(f_0 - \Delta f)$, whence
$$|\tilde{g}(f_0 + \Delta f)|^2 \equiv |\tilde{g}(f_0 - \Delta f)|^2 \qquad \forall \Delta f \in \mathbb{R}.$$
Hence $W_R/W_L \equiv 1$ and every existing odd central moment vanishes ($\mu_{2k+1} \equiv 0$). Any single-mode spectral asymmetry strictly requires $\dot{f}_{\mathrm{inst}}(t) \neq 0$ (or coherent multi-mode interference / $f^p$-weighting).

#### 3.2 Exact Parseval Cumulant Separation

Let $g(t) = R(t)e^{i\Phi(t)}$ with $R \in C^1([0, T])$, piecewise smooth $R'' \in L^2([0, T])$, and $R(0)=R(T)=0$ (satisfied by any Tukey/Hann taper $\alpha \in (0, 1]$), with total energy $E = \int_0^T R^2\,\mathrm{d}t = \int_{\mathbb{R}} |\tilde{g}(f)|^2\,\mathrm{d}f$. Using $(2\pi i f)^n \tilde{g}(f) = \widetilde{g^{(n)}}(f)$ and Plancherel's identity:
1. **Mean frequency ($n=1$):** $\bar{f} = \frac{1}{E}\int_0^T R(t)^2 f_{\mathrm{inst}}(t)\,\mathrm{d}t \equiv \langle f_{\mathrm{inst}}\rangle$.
2. **Spectral variance ($n=2$):** Expanding $R' = w A' + w' A$ yields the exact three-way decomposition:
   $$\sigma_f^2 = \underbrace{\frac{1}{(2\pi)^2 E}\int_0^T w^2 (A')^2\,\mathrm{d}t}_{\sigma_{\mathrm{amp}}^2\text{ (damping + AM)}} + \underbrace{\frac{1}{E}\int_0^T w^2 A^2 (f_{\mathrm{inst}} - \bar{f})^2\,\mathrm{d}t}_{\sigma_{\mathrm{frq}}^2\text{ (chirp + FM)}} + \underbrace{\frac{1}{(2\pi)^2 E}\int_0^T \bigl[(w')^2 A^2 + 2 w w' A A'\bigr]\,\mathrm{d}t}_{\sigma_{\mathrm{win}}^2\text{ (window + cross term)}}.$$
   The window term $\sigma_{\mathrm{win}}^2$ can be slightly negative when $2ww'AA'$ outweighs $(w')^2A^2$ (e.g., `DD2_M1365125_HR`, $\sigma_{\mathrm{win}}^2 = -0.0001\,\mathrm{kHz}^2$).
3. **Third central moment ($n=3$):** Shifting to baseband $g_c(t) = R(t)e^{i\Psi(t)}$ ($\dot{\Psi} = 2\pi\delta f$, $\delta f = f_{\mathrm{inst}} - \bar{f}$), Plancherel gives $\mu_3 = \frac{1}{(2\pi i)^3 E}\int_0^T g_c^* g_c'''\,\mathrm{d}t = \frac{-i}{(2\pi)^3 E}\int_0^T (g_c')^* g_c''\,\mathrm{d}t = \frac{1}{(2\pi)^3 E}\operatorname{Im}\int_0^T (g_c')^* g_c''\,\mathrm{d}t$. Integrating $-\int \Psi' R R''\,\mathrm{d}t = \int (\Psi'' R R' + \Psi' (R')^2)\,\mathrm{d}t$ by parts yields
   $$\mu_3 = \frac{1}{E}\int_0^T \left[R^2(\delta f)^3 + \frac{3}{(2\pi)^2}\delta f\,(R')^2 + \frac{2}{(2\pi)^2}\dot{f}_{\mathrm{inst}}\,R R'\right]\,\mathrm{d}t = \mu_{3,\mathrm{frq}} + \mu_{3,\mathrm{env}} + \mu_{3,\mathrm{curv}},$$
   where integrating the third term by parts via $2 R R' = (R^2)'$ gives $\mu_{3,\mathrm{curv}} = -\frac{1}{(2\pi)^2}\langle \ddot{f}_{\mathrm{inst}} \rangle$.

---

### Theorem 4: Coherent AM–FM Sideband Interference Theorem for $f_1$ and $f_3$

#### 4.1 Exact Damped-FM Phase Integral and Convergent Bessel–Faddeeva–Tukey Expansion

Quasi-radial remnant oscillations at frequency $f_{\mathrm{mod}} \simeq f_0$ ($\Omega_m = 2\pi f_{\mathrm{mod}}$) and damping rate $\gamma_0$ simultaneously modulate the $(2,2)$ amplitude and instantaneous frequency:
$$A(t) = A_0 e^{-\gamma_2 t}\bigl[1 + m_{\mathrm{AM}} e^{-\gamma_0 t}\cos(\Omega_m t + \phi_0)\bigr], \qquad f_{\mathrm{inst}}(t) = f_{2,0} + \dot{f}_2 t - \Delta f_0 e^{-\gamma_0 t}\cos(\Omega_m t + \phi_0 + \delta\psi),$$
where $\delta\psi = 0$ corresponds to exact anti-phase AM–FM coupling. Integrating $\delta\Phi(t) = 2\pi\int \delta f(t)\,\mathrm{d}t$ exactly with $\theta_0 = \arctan(\gamma_0/\Omega_m) > 0$ gives
$$\delta\Phi(t) = -\beta_{\mathrm{FM}}\,e^{-\gamma_0 t}\sin(\Omega_m t + \phi_0 + \phi_{\mathrm{lag}}) + \mathrm{const}, \qquad \beta_{\mathrm{FM}} = \frac{2\pi\Delta f_0}{\sqrt{\Omega_m^2 + \gamma_0^2}}, \qquad \phi_{\mathrm{lag}} = \delta\psi - \theta_0.$$
Expanding $\exp[i\delta\Phi(t)] = \sum_{p,q\ge 0} \frac{(-\beta_{\mathrm{FM}}/2)^p(+\beta_{\mathrm{FM}}/2)^q}{p!\,q!} e^{-(p+q)\gamma_0 t} e^{i(p-q)(\Omega_m t + \phi_0 + \phi_{\mathrm{lag}})}$ and multiplying by $1 + \frac{m_{\mathrm{AM}}}{2}e^{-\gamma_0 t}(e^{i(\Omega_m t+\phi_0)} + e^{-i(\Omega_m t+\phi_0)})$ gives the exact Tukey-windowed damped-chirp AM–FM spectrum:
$$\tilde{g}_{\mathrm{AMFM}}(f) = A_0 \sum_{m_d \ge 0}\sum_{m_f \in \mathbb{Z}} C_{m_d, m_f}\,\tilde{g}_{\mathrm{Tukey}}\!\bigl(f;\, T, \alpha, \gamma_2 + m_d\gamma_0, f_{2,0} + m_f f_{\mathrm{mod}}, \dot{f}_2, t_{\mathrm{coll}}\bigr).$$

#### 4.2 Analytical Sideband Properties and Validity Limits

1. **Exact All-Orders Anti-Phase Bessel Ratio & Finite-Damping Asymmetry:** When $\gamma_0 = 0$ and $\delta\psi = 0$ ($\phi_{\mathrm{lag}} = 0$), applying $J_{n-1}(\beta) + J_{n+1}(\beta) = \frac{2n}{\beta}J_n(\beta)$ cancels $J_n(\beta_{\mathrm{FM}})$ identically to all orders:
   $$\left|\frac{C_{f_2 - n f_{\mathrm{mod}}}}{C_{f_2 + n f_{\mathrm{mod}}}}\right| = \left|\frac{\beta_{\mathrm{FM}} + n m_{\mathrm{AM}}}{\beta_{\mathrm{FM}} - n m_{\mathrm{AM}}}\right|.$$
   At finite damping $\gamma_0 > 0$ and arbitrary phase lag $\delta\psi$, first-order ($m_d = 1, m_f = \mp 1$) pole residues satisfy
   $$\frac{|C_{1,-1}|^2}{|C_{1,+1}|^2} = \frac{m_{\mathrm{AM}}^2 + \beta_{\mathrm{FM}}^2 + 2 m_{\mathrm{AM}}\beta_{\mathrm{FM}}\cos(\delta\psi - \theta_0)}{m_{\mathrm{AM}}^2 + \beta_{\mathrm{FM}}^2 - 2 m_{\mathrm{AM}}\beta_{\mathrm{FM}}\cos(\delta\psi - \theta_0)}.$$
   Whenever $\cos(\delta\psi - \theta_0) > 0$, constructive interference enhances $f_1 = f_2 - f_{\mathrm{mod}}$ and destructive interference suppresses $f_3 = f_2 + f_{\mathrm{mod}}$ ($P_1 > P_3$); in the FM-dominated near-collapse regime $\beta_{\mathrm{FM}} \gg m_{\mathrm{AM}}$, $P_1/P_3 \to 1$.

2. **Additive Sideband Pole Damping & Why $W_3 > W_2$ Fails:** Each first-order sideband term decays at rate $\gamma_{1,3} = \gamma_2 + \gamma_0 > \gamma_2$, yielding wider isolated Lorentzian profiles $W_{1,3}^{\mathrm{Lor}} = \frac{\gamma_2 + \gamma_0}{\pi} > \frac{\gamma_2}{\pi}$ **only** in the zero-chirp, isolated-peak limit ($|\chi_2|\ll 1$ and negligible wing overlap). Two mechanisms systematically break $W_3 > W_2$ in real post-merger spectra:
   - *Carrier chirp broadening:* When $|\chi_2| \gtrsim 1$, $f_2$ broadens via Theorem 2 to $W_2 \approx 0.88\sqrt{|\dot{f}_2|} \gg \gamma_2/\pi$, while the sidebands' suppressed Fresnel number $\chi_{1,3} = [\gamma_2/(\gamma_2+\gamma_0)]^2\chi_2 \ll \chi_2$ leaves $W_{1,3}$ much less chirp-broadened, allowing $W_2 > W_{1,3}$ (directly seen in near-collapse runs).
   - *Destructive AM–FM suppression & spectral contamination of $f_3$:* Because anti-phase interference reduces $P_3/P_2$ to $7\times 10^{-4}$–$1.2\times 10^{-2}$ in 11/13 NR runs, the weak $f_3$ feature sits on top of the decaying high-frequency wing of $f_2$ and higher-order Bessel/window sidelobes (often shifting to the edge of the $\pm 250\,\mathrm{Hz}$ band around $f_2+f_{\mathrm{mod}}$), so its measured FWHM reflects narrow interference structure rather than $(\gamma_2+\gamma_0)/\pi$. Accordingly, we do **not** claim broader $f_3$ peaks; empirically $W_1 > W_2$ holds in 11/13 runs whereas $W_3 > W_2$ holds in only 6/13 NR runs (7/13 in the AM–FM model).

3. **Chirp-Skewness Suppression & Relative Amplitude Boost:** Because $\chi_{1,3} = [\gamma_2/(\gamma_2+\gamma_0)]^2 \chi_2 \ll \chi_2$, $f_1$ remains less chirp-distorted than $f_2$, while $f_2$'s peak suppression $\mathcal{D}(\chi_2) < 1$ boosts $P_{1,3}/P_2$ by $\mathcal{D}(\chi_{1,3})/\mathcal{D}(\chi_2) \approx \mathcal{D}(\chi_2)^{-1}$.

4. **Early-Chirp Sideband Centroid Shift:** Applying $f_{\mathrm{pk}} - f_0 = 2\dot{f}_2/\gamma$ separately to $f_2$ ($\gamma_2$) and $f_{1,3}$ ($\gamma_2+\gamma_0$) at small $|\chi_2|$ yields
   $$\frac{1}{2}(f_{1,\mathrm{pk}} + f_{3,\mathrm{pk}}) - f_{2,\mathrm{pk}} = -\frac{2\gamma_0 \dot{f}_2}{\gamma_2(\gamma_2 + \gamma_0)} + O(\chi_2^3),$$
   explaining why $\frac{1}{2}(f_1 + f_3)$ tracks the early-time remnant frequency rather than the late-time $f_2$ peak (observed numerically in Soultanis et al., `arXiv:2111.08353`).

---

### Theorem 5: GW Energetics–Damping Balance and Universal Anti-Phase AM–FM Coupling

#### 5.1 GW Energetics–Damping Balance

The $(2,\pm 2)$ gravitational-wave luminosity is $L_{22}(t) = \frac{1}{8\pi}|\dot{h}_{22}(t)|^2$ (summing $m=\pm 2$ in geometric units $G=c=1$). For an exponentially decaying mode $L_{22}(t) = L_{22,0} e^{-2\gamma_2 t}$ over $[0, t_{\mathrm{coll}}]$, integrating $E_{22} = \int_0^{t_{\mathrm{coll}}} L_{22}(t)\,\mathrm{d}t$ yields the exact energetics–damping identity:
$$\gamma_2 = \frac{L_{22,0}}{2 E_{22}}\left(1 - e^{-2\gamma_2 t_{\mathrm{coll}}}\right).$$
Because post-merger remnants radiate $E_{22} \sim (0.013\text{–}0.050)\,M_\odot$ ($84.4\%$–$92.7\%$ of total post-merger $E_{\mathrm{PM}}$) at early luminosity $L_{22,0} \sim (2.2\text{–}6.4)\times 10^{-5} L_{\mathrm{P}}$ ($L_{\mathrm{P}} = c^5/G$), this balance sets $\tau_2 = 1/\gamma_2 \sim 5\text{–}18\,\mathrm{ms}$—an order of magnitude faster than linear non-rotating $f$-mode radiation damping ($\sim 100\text{–}200\,\mathrm{ms}$).

#### 5.2 Universal Anti-Phase AM–FM Coupling

During each quasi-radial bounce of the differentially rotating remnant, radial expansion ($R$ increasing) reduces the mean density $\bar{\rho} \propto R^{-3}$ and lowers the fundamental quadrupolar oscillation frequency $f_2 \propto \bar{\rho}^{1/2} \propto R^{-3/2}$, while tidal/centrifugal bar elongation amplifies the quadrupole moment $\delta I_2$ faster than $R^3$, causing the quadrupolar GW strain amplitude $A \propto \delta I_2 f_2^2$ to rise while $f_{\mathrm{inst}}$ falls. This produces anti-phase AM–FM coupling ($\delta\psi \approx 0$, $\operatorname{corr}(\delta A, \delta f) < 0$), directly generating the $P_1 > P_3$ asymmetry of Theorem 4.

#### 5.3 Remark on Frequency Drift $\dot{f}_2$ (Withdrawal of Untested Virial Contraction Claim)

In the earlier version (issue `#12921`), Section 5.2 proposed a toy compressible virial contraction scaling $\frac{\dot{f}_2/f_2}{-\dot{J}/J} = (\frac{3}{2}+\frac{1}{2}x_{\mathrm{rot}})\frac{\kappa_s\xi_\Omega^2}{2}(f_2/f_0)^2 - x_{\mathrm{rot}}$ to explain the drift sign across the 13 NR runs. We **withdraw** that claim for two independent reasons:
1. The public GW waveform dataset (`arXiv:1512.06397`, Zenodo `57844`) contains only radiated strain and $(E_{\mathrm{rad}}, J)$, not the 3D hydrodynamic matter profiles required to determine $\kappa_s = I_*/(M_R R^2)$, rotational elasticity $x_{\mathrm{rot}}$, or $\xi_\Omega = \Omega/(\pi f_2)$; hence the virial formula was never quantitatively evaluated in `verify.py`.
2. Direct inspection of the empirical ratio $(\dot{f}_2/f_2)/(-\dot{J}/J)$ across the 13 runs (Check 5) shows that the two unequal-mass DD2 runs reach $-2.05$ (`DD2_M1365125_HR`) and $-2.59$ (`DD2_M140120_HR`), strictly below $-1$, violating the hard lower bound $> -x_{\mathrm{rot}} > -1$ of any purely GW-$J$-driven virial equilibrium sequence with $x_{\mathrm{rot}} \in (0, 1)$. Thus non-GW internal dynamics (angular-momentum redistribution, shock heating, tidal fallback) contribute significantly to $\dot{f}_2$, and deriving $\dot{f}_2$ quantitatively from initial data remains open.

---

## Verification

All mathematical identities, asymptotic limits, cutoff-divergence laws, physical balances, and zero-fit NR benchmarks are reproduced by the standalone verification script `submission/PC-005332/verify.py`, which depends solely on the Python 3 standard library, `numpy`, and `scipy`, makes no network requests, and embeds 32.768 kHz CubicSpline-resampled post-merger segments ($0 \le t - t_{\mathrm{mrg}} \le \min(T_{\mathrm{pm}}, 20\,\mathrm{ms})$, max spectral relative error $3.71\times 10^{-4}$ vs native grids) of 13 authentic 3D GRHD WhiskyTHC BNS waveforms from Bernuzzi et al. (`arXiv:1512.06397`, Zenodo DOI `10.5281/zenodo.57844`).

### Clean Isolated Replay Command

```bash
cd /tmp && env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -W error -I /workspace/submission/PC-005332/verify.py
```

Executed cleanly from `/tmp` with exit code `0`, zero warnings, and wall-clock runtime **34.97 s** (`real 0m34.969s`).

### Summary of All 7 Verification Checks

- **Check 1 (Theorem 1 — Exact Faddeeva–Tukey, Window Transfer Function & Rise-Time Narrowing):**
  - Quadrature relative errors against 40,001-point numerical integration: $1.46\times 10^{-14}$ to $1.86\times 10^{-14}$ for continuous Tukey ($\alpha=0.25$) and Hann ($\alpha=1.00$) tapers across $\dot{f} \in [-0.03, +0.05]\,\mathrm{kHz/ms}$; $3.64\times 10^{-8}$ and $6.10\times 10^{-8}$ for rectangular ($\alpha=0$, $O(h^2)$ trapezoid endpoint error); $1.71\times 10^{-9}$ for 2-segment piecewise Faddeeva–Tukey with $t_{\mathrm{coll}}=16\,\mathrm{ms}$.
  - Exact multiplicative Tukey transfer function $\mathcal{T}_{\mathrm{Tukey}}(s;T,\alpha)$ matches Faddeeva–Tukey to $1.57\times 10^{-16}$ ($\alpha=0$), $4.68\times 10^{-16}$ ($\alpha=0.25$), and $4.25\times 10^{-15}$ ($\alpha=1.00$).
  - Rise-and-decay narrowing $\mathrm{FWHM}_{\mathrm{exc}}(r)/\mathrm{FWHM}_{\mathrm{Lor}}$ matches numerical widths to $<10^{-6}$: $0.999900$ ($r=0.01$), $0.945594$ ($r=0.25$), $0.837593$ ($r=0.50$), $0.643595$ ($r=0.999999$, exact limit $\sqrt{\sqrt{2}-1}=0.64359425$).
  - Selective Tukey suppression ($\alpha: 0.05 \to 0.25$, $\gamma_2=0.12\,\mathrm{ms}^{-1}$, $\gamma_0=0.40\,\mathrm{ms}^{-1}$, $T=20\,\mathrm{ms}$): $\mathrm{Sup} = 0.512146$ (transfer-function agreement $3.33\times 10^{-16}$).

- **Check 2 (Theorem 2 — Dimensionless Chirp Master Curves, Rectangular Cutoff Moment Divergence & Smooth-Taper $\mu_3$ Competition):**

| $\chi$ | $x_{\mathrm{pk}}$ | $4\chi$ | $\mathcal{D}(\chi)$ | $1-4\chi^2$ | $W/W_0$ | $1+5\chi^2$ | $\mathrm{FWHM}/\sqrt{\|\dot{f}\|}$ | $W_R/W_L$ | $1-4\chi$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.001 | 0.00400 | 0.00400 | 1.00000 | 1.00000 | 1.00000 | 1.00001 | 17.84133 | 0.99601 | 0.99600 |
| 0.010 | 0.03992 | 0.04000 | 0.99960 | 0.99960 | 1.00050 | 1.00050 | 5.64470 | 0.96094 | 0.96000 |
| 0.100 | 0.35702 | 0.40000 | 0.97337 | 0.96000 | 1.04318 | 1.05000 | 1.86116 | 0.74424 | 0.60000 |
| 0.500 | 1.27195 | 2.00000 | 0.81244 | 0.00000 | 1.42056 | 2.25000 | 1.13344 | 0.64882 | $-1.00000$ |
| 0.820 | 1.79537 | 3.28000 | 0.71906 | $-1.68960$ | 1.66641 | 4.36200 | 1.03824 | **0.64610** | $-2.28000$ |
| 2.000 | 3.20869 | 8.00000 | 0.52086 | $-15.00000$ | 2.34746 | 21.00000 | 0.93650 | 0.65614 | $-7.00000$ |
| 5.000 | 5.59030 | 20.00000 | 0.32557 | $-99.00000$ | 3.52072 | 126.00000 | 0.88833 | 0.67980 | $-19.00000$ |
| 10.000 | 8.33480 | 40.00000 | 0.20980 | $-399.00000$ | 4.89945 | 501.00000 | 0.87412 | 0.70420 | $-39.00000$ |
| 20.000 | 12.26230 | 80.00000 | 0.12728 | $-1599.00000$ | 6.91170 | 2001.00000 | 0.87196 | 0.73334 | $-79.00000$ |

  - Cornu-spiral asymptotics: $u_{\mathrm{Fr}} = 1.2172$, $x_{\mathrm{pk}}/\sqrt{\chi} \to 3.0511$, $\chi\mathcal{D}(\chi) \to 4.3054$ ($37.0\%$ Fresnel overshoot); verified at $\chi=100$ ($x_{\mathrm{pk}}/\sqrt{\chi}=2.9015$, $\chi\mathcal{D}=3.3650$, outer $W_R/W_L=2.863$) and $\chi=1000$ ($3.0013$, $3.9738$, $8.067$).
  - **Rectangular $1/x^2$ tail & symmetric-cutoff divergence:** $|F(x;\chi=2)|^2$ matches $x^{-2}-x^{-4}+8\chi x^{-5}$ to $1.27\times 10^{-9}$ at $x=\pm 500$. Symmetric-cutoff integration confirms linear variance divergence $\sigma_x^2(X)\sim 2X/\pi$ and **negative** linear third-moment divergence: at $\chi=0.82, X=5000$, $\sigma_x^2=3183.18$ (vs $3183.10$), $\mu_{3,x}(c=0)=-7826.39$ (vs $-6\chi X/\pi=-7830.42$), $\mu_{3,x}(c=\bar{x})=-5216.91$ (vs $-4\chi X/\pi=-5220.28$); at $\chi=2.0, X=5000$, $\mu_{3,x}(c=0)=-19075.50$ (vs $-19098.59$), $\mu_{3,x}(c=\bar{x})=-12710.86$ (vs $-12732.40$). At finite $T=20\,\mathrm{ms}$ ($\Delta F=200\,\mathrm{kHz}$, $\dot{f}=+0.04$), $\mu_{3,\mathrm{num}}=-1.1879$ vs analytic $-1.1916$ (ratio $0.9969$).
  - **Smooth-taper $\mu_3$ sign competition & $\alpha\to 0^+$ limit ($\gamma=0.15\,\mathrm{ms}^{-1}, T=20\,\mathrm{ms}$):** Under Hann tapering, moderate upward chirp $\dot{f}=+0.02\,\mathrm{kHz/ms}$ ($\chi=+2.79$) gives $\mu_{3,\mathrm{frq}}=+4.569\times 10^{-5}$, $\mu_{3,\mathrm{env}}=-7.599\times 10^{-5} \implies \mu_3 = -3.030\times 10^{-5} < 0$, while stronger chirp $\dot{f}=+0.05$ ($\chi=+6.98$) flips positive ($\mu_3 = +5.240\times 10^{-4}$). As Tukey $\alpha \to 0^+$ at $\dot{f}=+0.02$, $\mu_3$ diverges negatively as $\alpha^{-1}$: $-3.140\times 10^{-3}$ ($\alpha=0.05$, ratio $0.8586$ to asymptote), $-1.775\times 10^{-2}$ ($\alpha=0.01$, ratio $0.9710$), $-3.603\times 10^{-2}$ ($\alpha=0.005$, ratio $0.9854$).

- **Check 3 (Theorem 3 — Zero-Skewness & Exact Parseval Cumulants + 3-Term $\mu_3$ Decomposition on All 13 Real NR Runs):**
  - Zero-skewness check (asymmetric rise–decay + AM, constant $f_0=2.8\,\mathrm{kHz}$, Tukey $0.25$): pointwise even error $= 5.77\times 10^{-16}$, $\mu_3 = -7.61\times 10^{-13}$.
  - Across all 13 Hann-windowed real NR runs, Parseval $\sigma_T$ matches FFT $\sigma_F$ to max relative error $8.93\times 10^{-3}$. **Critically, $\mu_{3,F} < 0$ in 11/13 runs—including 5/7 of the positive-$\chi_1$ runs** (and the exact same 5/7 on post-bounce $[t_1, T]$):

| Run (Hann on $[0, T]$) | $\chi_1$ (post-bounce) | $\sigma_F$ [kHz] | $\sigma_T$ [kHz] | $\mu_{3,F}$ [$\mathrm{kHz}^3$] | $\mu_{3,T}$ [$\mathrm{kHz}^3$] | $\mu_{3,\mathrm{frq}}$ | $\mu_{3,\mathrm{env}}$ | $\mu_{3,\mathrm{curv}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `DD2_M135135_HR` | $+1.26$ | 0.1064 | 0.1061 | **$-0.00070$** | $-0.00056$ | $+0.00049$ | $+0.00075$ | $-0.00179$ |
| `DD2_M135135_SR` | $-2.70$ | 0.1151 | 0.1147 | $-0.00111$ | $-0.00074$ | $+0.00025$ | $+0.00013$ | $-0.00111$ |
| `DD2_M1365125_HR` | $-0.25$ | 0.1345 | 0.1343 | $-0.00226$ | $-0.00211$ | $-0.00089$ | $-0.00046$ | $-0.00076$ |
| `DD2_M140120_HR` | $-1.38$ | 0.1048 | 0.1045 | $-0.00015$ | $-0.00003$ | $+0.00060$ | $+0.00066$ | $-0.00128$ |
| `DD2_M144139_HR` | $-0.14$ | 0.0716 | 0.0712 | $-0.00006$ | $+0.00014$ | $+0.00030$ | $+0.00025$ | $-0.00042$ |
| `LS220_M135135_HR` | $+5.73$ | 0.0881 | 0.0876 | **$-0.00082$** | $-0.00034$ | $-0.00014$ | $-0.00003$ | $-0.00017$ |
| `LS220_M135135_SR` | $+3.37$ | 0.1026 | 0.1019 | **$-0.00034$** | $-0.00002$ | $-0.00007$ | $-0.00027$ | $+0.00032$ |
| `LS220_M1365125_HR` | $+3.26$ | 0.0888 | 0.0885 | **$-0.00056$** | $-0.00037$ | $-0.00034$ | $-0.00004$ | $+0.00001$ |
| `LS220_M140120_HR` | $-0.71$ | 0.0609 | 0.0607 | $-0.00071$ | $-0.00059$ | $-0.00011$ | $-0.00034$ | $-0.00014$ |
| `LS220_M144139_HR` | $+10.50$ | 0.3635 | 0.3628 | $+0.08434$ | $+0.08502$ | $+0.07737$ | $+0.02332$ | $-0.01568$ |
| `SFHo_M135135_HR` | $+29.65$ | 0.3380 | 0.3365 | $+0.01351$ | $+0.01461$ | $+0.01746$ | $+0.00828$ | $-0.01113$ |
| `SFHo_M1365125_HR` | $-0.11$ | 0.1110 | 0.1100 | $-0.00259$ | $-0.00162$ | $+0.00008$ | $-0.00045$ | $-0.00125$ |
| `SFHo_M140120_HR` | $+3.12$ | 0.0876 | 0.0873 | **$-0.00052$** | $-0.00035$ | $-0.00006$ | $-0.00021$ | $-0.00007$ |

  - Only the two rapidly chirping near-collapse runs (`LS220_M144139_HR`, `SFHo_M135135_HR`) have large enough $+\mu_{3,\mathrm{frq}}$ to produce $\mu_3 > 0$; in the other five positive-$\chi_1$ runs, non-monotonic curvature ($\mu_{3,\mathrm{curv}} = -0.00179$ on `DD2_M135135_HR`), the negative envelope-gradient term $\mu_{3,\mathrm{env}}$, and asymmetric $f_1$ sideband / bounce-transient power drive $\mu_{3,F} < 0$.

- **Check 4 (Theorem 4 — AM–FM Bessel–Faddeeva–Tukey Identities):**
  - All-orders anti-phase Bessel ratio verified to $<10^{-13}$ for $n=1,2,3$ and $\beta_{\mathrm{FM}} \in [0.3, 2.5]$; full damped-chirp AM–FM Bessel–Faddeeva–Tukey series ($\alpha=0.25$) matches 30,001-point quadrature to $2.08\times 10^{-13}$; damped-FM phase-integral identity ($\phi_{\mathrm{lag}} = \delta\psi - \theta_0$) verified to $9.08\times 10^{-9}$; finite-damping ratio verified (analytic $8.455259$ vs exact series $8.392832$); early-chirp centroid shift verified at $\chi_2=0.0079$ (analytic $-0.6667\,\mathrm{Hz}$ vs exact $-0.6650\,\mathrm{Hz}$).

- **Check 5 (Theorem 5 — GW Energetics–Damping Balance, Universal Anti-Phase AM–FM & Empirical Drift Diagnostics):**
  - **Verified Theorem 5 results across all 13 NR runs:** $(2,\pm 2)$ emission carries $84.4\%$–$92.7\%$ of post-merger GW energy ($E_{\mathrm{PM}} \in [0.0143, 0.0559]\,M_\odot$), setting $\tau_2 \in [5.14, 17.61]\,\mathrm{ms}$ with $\gamma_{2,\mathrm{NR}}$ closely tracking $\gamma_{2,L}$ and $\gamma_{2,LE}$; and anti-phase AM–FM coupling holds in **13/13** runs ($\operatorname{corr}(\delta A, \delta f) \in [-0.761, -0.470]$).
  - **Empirical late-time drift diagnostics (NOT a tested virial law — virial claim withdrawn):** While 5/5 DD2 runs have negative late-time drift and 2/2 near-collapse runs have strong positive drift (empirical Spearman $\rho((f_2/f_0)^2, (\dot{f}_2/f_2)/(-\dot{J}/J)) = +0.857$), the two unequal-mass DD2 runs have $(\dot{f}_2/f_2)/(-\dot{J}/J) = -2.05$ (`DD2_M1365125_HR`) and $-2.59$ (`DD2_M140120_HR`), strictly below $-1$, directly illustrating why a purely GW-$J$ virial scaling with $x_{\mathrm{rot}}\in(0,1)$ cannot account for the 13 runs.

| Run (Zenodo `57844`) | $M/M_{\mathrm{TOV}}$ | $(f_2/f_0)^2$ | $\frac{\dot{f}_2/f_2}{-\dot{J}/J}$ (emp.) | $\operatorname{corr}(A,f)$ | $E_{\mathrm{PM}}\,[M_\odot]$ | $E_{22}/E_{\mathrm{PM}}$ | $\gamma_{2,\mathrm{NR}}\,[\mathrm{ms}^{-1}]$ | $\gamma_{2,L}\,[\mathrm{ms}^{-1}]$ | $\tau_2\,[\mathrm{ms}]$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `DD2_M135135_HR` | 1.116 | 4.44 | $-0.74$ | $-0.719$ | 0.0270 | 0.927 | 0.135 | 0.133 | 7.41 |
| `DD2_M135135_SR` | 1.116 | 4.03 | $-0.72$ | $-0.672$ | 0.0239 | 0.923 | 0.186 | 0.196 | 5.37 |
| `DD2_M1365125_HR` | 1.081 | 4.61 | **$-2.05$** | $-0.761$ | 0.0175 | 0.903 | 0.130 | 0.132 | 7.69 |
| `DD2_M140120_HR` | 1.074 | 4.06 | **$-2.59$** | $-0.722$ | 0.0143 | 0.911 | 0.195 | 0.202 | 5.14 |
| `DD2_M144139_HR` | 1.169 | 4.98 | $-0.52$ | $-0.665$ | 0.0358 | 0.911 | 0.169 | 0.170 | 5.90 |
| `LS220_M135135_HR` | 1.324 | 8.98 | $-0.00$ | $-0.659$ | 0.0559 | 0.888 | 0.092 | 0.086 | 10.91 |
| `LS220_M135135_SR` | 1.324 | 8.02 | $+0.28$ | $-0.474$ | 0.0430 | 0.896 | 0.110 | 0.106 | 9.07 |
| `LS220_M1365125_HR` | 1.282 | 7.38 | $+0.02$ | $-0.756$ | 0.0469 | 0.895 | 0.076 | 0.073 | 13.24 |
| `LS220_M140120_HR` | 1.275 | 6.58 | $-0.23$ | $-0.622$ | 0.0241 | 0.896 | 0.063 | 0.063 | 15.92 |
| `LS220_M144139_HR` | 1.387 | 15.28 | $+1.43$ | $-0.760$ | 0.0462 | 0.858 | 0.168 | 0.145 | 5.95 |
| `SFHo_M135135_HR` | 1.311 | 13.41 | $+1.04$ | $-0.470$ | 0.0431 | 0.844 | 0.137 | 0.098 | 7.31 |
| `SFHo_M1365125_HR` | 1.269 | 8.93 | $-0.40$ | $-0.688$ | 0.0380 | 0.865 | 0.169 | 0.172 | 5.92 |
| `SFHo_M140120_HR` | 1.262 | 7.82 | $+0.06$ | $-0.595$ | 0.0454 | 0.861 | 0.057 | 0.056 | 17.61 |

- **Check 6 (Zero-Fit $f_2$ Benchmark vs Constant-Frequency Baseline, Full 13-Run Asymmetry Test & $h_+/f^p$ Tests):**
  - **Side-by-side summary across all 13 NR runs** (identical time-domain extraction on $[t_1, \min(T_{\mathrm{pm}}, 20\,\mathrm{ms})]$, zero Fourier fitting):

| Model (same time-domain extraction) | Med Overlap (Rect / Tuk25 / Hann) | Med $|$FWHM err$|$ (Rect / Tuk25 / Hann) | Med $|\Delta f_{\mathrm{pk}}|$ (Rect / Tuk25 / Hann) | Med Peak-Power Ratio err (`Tuk25/Rect` / `Hann/Rect`) |
|---|---:|---:|---:|---:|
| **0-drift constant-$f$ baseline (`0s`)** | 0.879 / 0.871 / 0.843 | **28.5%** / 28.0% / 18.4% | **11.0 / 15.0 / 21.0 Hz** | **6.3%** / 20.7% |
| **1-segment linear chirp (`1s`)** | 0.893 / 0.874 / 0.939 | 29.2% / **23.2%** / **13.3%** | 34.0 / 32.0 / 41.0 Hz | 12.0% / 44.7% |
| **2-segment piecewise chirp (`2s`)** | **0.932 / 0.938 / 0.957** | 29.6% / 36.2% / 15.0% | 33.0 / 32.0 / 52.0 Hz | 9.9% / **19.2%** |

  - **What this comparison demonstrates—and its limits:** Piecewise frequency drift genuinely improves local spectral profile overlap across all three windows (`0.879/0.871/0.843` $\to$ `0.932/0.938/0.957`, reaching `0.984` on `LS220_M144139_HR` and `0.979` on `SFHo_M140120_HR` under Rect, and `0.995` on `LS220_M135135_SR` under Hann) and lowers median Hann FWHM error (`18.4%` $\to$ `13.3%`/`15.0%`). Conversely, median Rect FWHM error is comparable (`28.5%` vs `29.6%`), and the constant-frequency baseline clearly outperforms both chirped models on peak-frequency prediction (`11.0/15.0/21.0 Hz` vs `33.0/32.0/52.0 Hz`) and `Tuk25/Rect` peak-power ratio (`6.3%` vs `9.9%`), because Theorem 1's zero-drift transfer function already captures the leading taper attenuation while linear/piecewise chirp extrapolation biases peak frequency via sharp-turn-on Fresnel shifts and fixed-$t_*$ slope breaks.

  - **Complete 13-run half-max asymmetry ($W_R/W_L$) table across all windows:**

| Run | $\chi_1$ | Rect $W_R/W_L$ (NR / 1s / 2s) | Tuk25 $W_R/W_L$ (NR / 1s / 2s) | Hann $W_R/W_L$ (NR / 1s / 2s) |
|---|---:|---:|---:|---:|
| `DD2_M135135_HR` | $+1.26$ | 0.928 / 0.546 / 1.147 | 1.211 / 0.706 / 1.158 | 1.112 / 0.918 / 1.177 |
| `DD2_M135135_SR` | $-2.70$ | **0.352** / 1.148 / 2.260 | 0.284 / 1.550 / 1.439 | 0.161 / 1.095 / 0.992 |
| `DD2_M1365125_HR` | $-0.25$ | 1.084 / 1.074 / 1.387 | 1.071 / 1.025 / 1.289 | 1.137 / 0.990 / 1.079 |
| `DD2_M140120_HR` | $-1.38$ | **0.899** / 1.632 / 1.474 | 0.748 / 1.349 / 1.756 | 0.897 / 1.213 / 1.166 |
| `DD2_M144139_HR` | $-0.14$ | 1.232 / 1.053 / 1.284 | 1.010 / 1.049 / 1.452 | 0.907 / 1.033 / 1.246 |
| `LS220_M135135_HR` | $+5.73$ | 0.542 / 0.738 / 0.631 | 0.672 / 0.725 / 1.060 | 1.007 / 0.906 / 0.908 |
| `LS220_M135135_SR` | $+3.37$ | 0.754 / 0.981 / 0.899 | 0.886 / 0.492 / 0.526 | 0.992 / 0.882 / 0.870 |
| `LS220_M1365125_HR` | $+3.26$ | 0.741 / 0.786 / 0.959 | 0.791 / 0.888 / 0.954 | 0.855 / 0.954 / 0.973 |
| `LS220_M140120_HR` | $-0.71$ | **0.588** / 1.021 / 0.814 | 1.782 / 1.006 / 0.866 | 1.053 / 0.996 / 0.962 |
| `LS220_M144139_HR` | $+10.50$ | 0.636 / 0.458 / 0.880 | 0.597 / 0.490 / 0.910 | 1.198 / 1.192 / 3.822 |
| `SFHo_M135135_HR` | $+29.65$ | 0.899 / 0.468 / 1.038 | 0.918 / 0.475 / 1.167 | 1.076 / 1.021 / 1.157 |
| `SFHo_M1365125_HR` | $-0.11$ | **0.877** / 1.038 / 1.371 | 0.928 / 1.055 / 1.221 | 1.050 / 1.010 / 1.065 |
| `SFHo_M140120_HR` | $+3.12$ | 0.836 / 0.916 / 0.547 | 0.886 / 0.970 / 0.682 | 0.595 / 1.007 / 1.431 |

  - **Honest asymmetry assessment:** Under the rectangular window, **11/13** NR runs exhibit $W_R/W_L < 1$: **7/7** of the $\chi_1 > 0$ runs **and 4/6** of the $\chi_1 < 0$ runs (`DD2_M135135_SR`, `DD2_M140120_HR`, `LS220_M140120_HR`, `SFHo_M1365125_HR`), whereas the 1-segment model predicts $W_R/W_L > 1$ for **6/6** negative-$\chi_1$ runs. Across all 13 runs, $\operatorname{sgn}(W_R/W_L - 1)$ matches NR in only `9/13` (1s) and `8/13` (2s) under Rect, `9/13` (1s) and `7/13` (2s) under Tuk25, and `5/13` (1s) and `8/13` (2s) under Hann. Controlled phase-vs-amplitude ablation on all four negative-$\chi_1$ runs with NR Rect $W_R/W_L < 1$ shows that keeping the exact NR amplitude with a linear chirp stays $> 1$ in 4/4 (`1.017, 2.333, 1.043, 1.054`), whereas keeping a pure exponential amplitude $A_0 e^{-\gamma_2 t}$ with the exact NR phase immediately flips all 4/4 to $< 1$ (`0.794, 0.835, 0.444, 0.792`), proving that nonlinear/non-monotonic frequency evolution and early FM modulation—not a single linear chirp—govern the local $W_R/W_L$ sign in these NR waveforms.
  - Real-polarization $h_+$ mirror leakage (Tukey $\alpha=0.10$): $|\Delta W(h_+ - h_{22})| \in [0.03, 0.15]\,\mathrm{Hz}$ across 4 representative runs; $p=2$ Lorentzian benchmark matches $\Delta f_{\mathrm{pk}} = +p\Delta_0^2/(2f_2)$ (`+0.570` vs `+0.571 Hz`) and $\Delta(W_R/W_L) = +p\Delta_0/f_2$ (`+0.02906` vs `+0.02857`), and NR $p=2$ peak shifts ($+1.00$ to $+5.01\,\mathrm{Hz}$) track the analytical estimate ($+0.52$ to $+3.90\,\mathrm{Hz}$).

- **Check 7 (Zero-Fit 3-Peak Coherent AM–FM & Selective Window Suppression across All 13 Real NR Runs):**

| Run (Tukey $\alpha=0.05$) | $W_{2,\mathrm{NR}}$ / $W_{2,\mathrm{th}}$ [Hz] | $W_{1,\mathrm{NR}}$ / $W_{1,\mathrm{th}}$ [Hz] | $W_{3,\mathrm{NR}}$ / $W_{3,\mathrm{th}}$ [Hz] | $P_1/P_3$ (NR / Th) | $P_1/P_2$ (NR / Th) | $\mathrm{Sup}_{f_1/f_2}$ (NR / Th) |
|---|---:|---:|---:|---:|---:|---:|
| `DD2_M135135_HR` | 72 / 82 | 159 / 136 | 33 / 31 | 4.47 / 19.69 | 0.0522 / 0.0426 | 0.233 / 0.434 |
| `DD2_M135135_SR` | 68 / 148 | 84 / 210 | 119 / 105 | 5.78 / 7.73 | 0.0369 / 0.0704 | 0.355 / 0.665 |
| `DD2_M1365125_HR` | 40 / 56 | 144 / 166 | 17 / 66 | 8.17 / 12.46 | 0.0643 / 0.0280 | 0.241 / 0.451 |
| `DD2_M140120_HR` | 50 / 112 | 19 / 208 | 197 / 229 | 3.88 / 4.86 | 0.0193 / 0.0232 | 0.342 / 0.605 |
| `DD2_M144139_HR` | 70 / 65 | 119 / 156 | 246 / 79 | 7.54 / 9.33 | 0.0358 / 0.0346 | 0.148 / 0.466 |
| `LS220_M135135_HR` | 89 / 133 | 122 / 221 | 93 / 201 | 5.12 / 3.41 | 0.0216 / 0.0314 | 0.107 / 0.292 |
| `LS220_M135135_SR` | 83 / 97 | 301 / 130 | 145 / 131 | 1.68 / 2.65 | 0.0156 / 0.0676 | 0.392 / 0.502 |
| `LS220_M1365125_HR` | 54 / 86 | 260 / 203 | 33 / 103 | 11.16 / 6.50 | 0.0092 / 0.0190 | 0.083 / 0.259 |
| `LS220_M140120_HR` | 71 / 52 | 51 / 195 | 42 / 17 | 12.88 / 8.34 | 0.0084 / 0.0057 | 0.053 / 0.233 |
| `LS220_M144139_HR` | 255 / 364 | 259 / 257 | 116 / 47 | 1.71 / 1.00 | 0.2258 / 0.5276 | 0.404 / 0.368 |
| `SFHo_M135135_HR` | 183 / 328 | 239 / 270 | 128 / 137 | 0.70 / 1.29 | 0.0865 / 0.1867 | 0.647 / 0.519 |
| `SFHo_M1365125_HR` | 49 / 64 | 249 / 241 | 49 / 221 | 13.15 / 13.78 | 0.0224 / 0.0386 | 0.105 / 0.284 |
| `SFHo_M140120_HR` | 47 / 54 | 101 / 189 | 153 / 46 | 2.91 / 9.79 | 0.0075 / 0.0073 | 0.120 / 0.267 |

  - Extracting $(f_{\mathrm{mod}}, \gamma_0, m_{\mathrm{AM}}, \beta_{\mathrm{FM}}, \delta\psi)$ strictly in the time domain reproduces the $30\times$ dynamic range of $P_1/P_2$ ($\mathrm{Spearman}\,\rho = +0.775$), the sideband asymmetry $P_1/P_3$ ($\rho = +0.604$), and selective Tukey($0.05\to 0.25$) suppression of $P_1/P_2$ in **13/13** NR runs (NR: $[0.053, 0.647]$, Theory: $[0.233, 0.665]$, $\rho = +0.797$).
  - **Sideband width test:** $W_1 > W_2$ holds in **11/13** NR runs (**11/13** Theory), whereas **$W_3 > W_2$ holds in only 6/13 NR runs (7/13 Theory)**, with 6/13 NR $f_3$ peaks lying within $25\,\mathrm{Hz}$ of the $\pm 250\,\mathrm{Hz}$ search-window boundary due to destructive AM–FM suppression and carrier-wing interference, and the two near-collapse runs having strongly chirp-broadened $W_2 > W_3$.

## Sources

All sources listed below were directly downloaded and read during this investigation:

1. **Huang et al. (2022) `[posed]`:** Y.-J. Huang, L. Baiotti, T. Kojo, K. Takami, H. Sotani, H. Togashi, T. Hatsuda, S. Nagataki, and Y.-Z. Fan, *Merger and post-merger of binary neutron stars with a quark-hadron crossover equation of state*, Phys. Rev. Lett. **129**, 181101 (2022), <https://arxiv.org/abs/2203.04528> (Main text & Supplemental Material Sec. III, Eqs. S6–S7, Table S1).
2. **Vretinaris et al. (2026) `[progress]`:** S. Vretinaris, G. Vretinaris, C. Mermigkas, M. Karamanis, N. Stergioulas, and A. Bauswein, *Robust and fast parameter estimation for gravitational waves from binary neutron star merger remnants*, Phys. Rev. D **113**, 024012 (2026), <https://arxiv.org/abs/2501.11518> (Sec. II.B–II.C, Eqs. 1–7).
3. **Takami, Rezzolla & Baiotti (2015):** K. Takami, L. Rezzolla, and L. Baiotti, *Spectral properties of the post-merger gravitational-wave signal from binary neutron stars*, Phys. Rev. D **91**, 064001 (2015), <https://arxiv.org/abs/1412.3240>.
4. **Bauswein & Stergioulas (2015):** A. Bauswein and N. Stergioulas, *A unified picture of the post-merger dynamics and gravitational wave emission in neutron-star mergers*, Phys. Rev. D **91**, 124056 (2015), <https://arxiv.org/abs/1502.03176>.
5. **Bernuzzi, Radice, Ott et al. (2016) & Public NR Waveform Dataset:** S. Bernuzzi, D. Radice, C. D. Ott, L. F. Roberts, P. Mösta, and F. Galeazzi, *How loud are neutron star mergers?*, Phys. Rev. D **94**, 024023 (2016), <https://arxiv.org/abs/1512.06397>; public 3D GRHD WhiskyTHC waveform archives at Zenodo DOI `10.5281/zenodo.57844`, <https://zenodo.org/records/57844> (13 post-merger waveforms embedded with SHA-256 metadata in `verify.py`).
6. **Zappa et al. (2018):** F. Zappa, S. Bernuzzi, D. Radice, A. Perego, and T. Dietrich, *Gravitational-wave luminosity of binary neutron stars mergers*, Phys. Rev. Lett. **120**, 111101 (2018), <https://arxiv.org/abs/1712.04267>.
7. **Tsang et al. (2019):** K. W. Tsang, T. Dietrich, and C. Van Den Broeck, *Modeling the postmerger gravitational wave signal and extracting binary properties from future binary neutron star detections*, Phys. Rev. D **100**, 044047 (2019), <https://arxiv.org/abs/1907.02424> (Eqs. 9–10).
8. **Breschi et al. (2019, `NRPM`):** M. Breschi, S. Bernuzzi, F. Zappa, M. Agathos, A. Perego, D. Radice, and A. Nagar, *Time-domain model for kiloHertz gravitational-waveforms from neutron star merger remnants*, Phys. Rev. D **100**, 104029 (2019), <https://arxiv.org/abs/1908.11418>.
9. **Easter et al. (2020):** P. J. Easter, S. Ghonge, P. D. Lasky, A. R. Casey, J. A. Clark, F. Hernandez Vivanco, and K. Chatziioannou, *Detection and parameter estimation of binary neutron star merger remnants*, Phys. Rev. D **102**, 043011 (2020), <https://arxiv.org/abs/2006.04396>.
10. **Soultanis, Bauswein & Stergioulas (2022):** T. Soultanis, A. Bauswein, and N. Stergioulas, *Analytic models of the spectral properties of gravitational waves from neutron star merger remnants*, Phys. Rev. D **105**, 043020 (2022), <https://arxiv.org/abs/2111.08353>.
11. **Breschi et al. (2022, `NRPMw`):** M. Breschi, S. Bernuzzi, K. Chakravarti, A. Camilletti, A. Prakash, and A. Perego, *Kilohertz gravitational waves from binary neutron star mergers: Numerical-relativity informed postmerger model*, Phys. Rev. D **106**, 023012 (2022), <https://arxiv.org/abs/2205.09112> (Eqs. 8–9, Table I, App. A & D).
12. **Gonzalez et al. (2023, CoRe Release 2):** A. Gonzalez et al., *Second release of the CoRe database of binary neutron star merger waveforms*, Class. Quantum Grav. **40**, 085011 (2023), <https://arxiv.org/abs/2210.16366> (Zenodo DOI `10.5281/zenodo.7253784`).

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` found one earlier submission for PC-5332 (issue `#12921`, of which the present document is the direct revision addressing all three reviewer points). Relative to the published literature, our verified contributions and their empirically established scope are:

| Aspect | Prior Published Work | Present Contribution & Established Scope (Theorems 1–5) |
|---|---|---|
| **Analytical $f_2$ line shape & numerical stability** | `2203.04528` (free skew-Gaussian); `1907.02424` (free Lorentzian); `2501.11518` & `2111.08353` (time-domain sums fitted numerically); `2205.09112` (`NRPMw`, $\operatorname{erfi}$ Gaussian wavelets with overflow risk & sharp truncation). | Exact overflow-free Faddeeva–Tukey ($w(z)$, $\operatorname{Im}z\ge 0$) closed-form profiles for single- and $N$-segment piecewise damped chirps with collapse cutoff ($1.5\times 10^{-14}$ accuracy); exact small-$\chi$ & Cornu-spiral master curves ($\mathrm{FWHM}/W_0 = 1+5\chi^2$, $x_{\mathrm{pk}}=4\chi$, $u_{\mathrm{Fr}}=1.2172$, $\chi\mathcal{D}\to 4.3054$). |
| **Time window & taper separation** | Not derived analytically in `2203.04528`, `1412.3240`, `1907.02424`, `2111.08353`, `2205.09112`, or `2501.11518` (windowing absorbed into empirical fits). | Exact multiplicative transfer function $\mathcal{T}_{\mathrm{Tukey}}(s;T,\alpha)$ ($10^{-16}$ exact), exact Parseval cumulant separation $\sigma_f^2 = \sigma_{\mathrm{amp}}^2+\sigma_{\mathrm{frq}}^2+\sigma_{\mathrm{win}}^2$ ($<0.9\%$ error on 13 NR runs), and exact selective suppression law for $P_1/P_2$ (13/13 NR runs). |
| **Peak asymmetry & higher moments** | `2203.04528` notes empirical $f_{2,\mathrm{mean}}-f_2 \approx 263\text{–}381\,\mathrm{Hz}$; `2111.08353` links asymmetry qualitatively to frequency drift. | Proves the **Zero-Skewness Theorem** (envelope asymmetry alone gives $\mu_{2k+1}\equiv 0$), proves rectangular-window $1/(f-f_0)^2$ tail makes $\sigma_f^2, \mu_3$ diverge ($\mu_{3,x}(X; x_c)\sim \frac{2(x_c-3\chi)}{\pi}X < 0$ for $\chi>0$), derives smooth-taper $\mu_3$ competition ($\mu_{3,\mathrm{frq}}+\mu_{3,\mathrm{env}}+\mu_{3,\mathrm{curv}}$, negative in 11/13 Hann NR runs), and shows across all 13 NR runs that nonlinear phase/FM effects override linear-chirp $W_R/W_L$ sign predictions in 4/6 negative-chirp runs. |
| **Secondary peaks $f_1, f_3$ asymmetry & widths** | `1412.3240` App. A (numerical toy model); `1502.03176` (qualitatively broader $f_{2-0}$); `2205.09112` Sec. III.B (notes empirical anti-phase AM–FM without deriving sideband ratio). | Exact damped Bessel–Faddeeva–Tukey series ($2.1\times 10^{-13}$ accuracy), exact all-orders ratio $|(\beta_{\mathrm{FM}}+nm_{\mathrm{AM}})/(\beta_{\mathrm{FM}}-nm_{\mathrm{AM}})|$, finite-damping $\cos(\delta\psi-\theta_0)$ asymmetry, chirp suppression $\chi_{1,3}/\chi_2=[\gamma_2/(\gamma_2+\gamma_0)]^2$, and early-chirp midpoint shift $-2\gamma_0\dot{f}_2/[\gamma_2(\gamma_2+\gamma_0)]$. Confirms $W_1 > W_2$ in 11/13 NR runs while establishing that $W_3 > W_2$ fails (6/13 NR, 7/13 Theory) due to carrier chirp broadening and destructive suppression of $f_3$. |
| **Zero-fit NR validation vs constant-$f$ baseline** | `2501.11518` achieves median fitting factors $0.935$–$0.980$ by fitting all 20 parameters freely; `2205.09112` achieves median $\bar{\mathcal{F}}\sim 0.13$ with free $\{\phi_{\mathrm{PM}}, t_{\mathrm{coll}}, \alpha_{\mathrm{peak}}\}$ and $0.025$ with 13 recalibration parameters. | With **zero Fourier fitting**, 2-segment Faddeeva–Tukey improves median local overlap over the zero-drift baseline (`0.932/0.938/0.957` vs `0.879/0.871/0.843`) and Hann FWHM error (`15.0%` vs `18.4%`), while the zero-drift baseline retains smaller median peak-frequency errors (`11/15/21 Hz` vs `33/32/52 Hz`) and `Tuk25/Rect` peak-power ratio error (`6.3%` vs `9.9%`); 3-peak AM–FM achieves Spearman $\rho(P_1/P_2)=+0.775$, $\rho(P_1/P_3)=+0.604$, $\rho(\mathrm{Sup})=+0.797$, alongside GW energetics–damping balance and 13/13 anti-phase AM–FM coupling. |
