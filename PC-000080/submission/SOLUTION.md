# PC-000080: Azimuthal-Mode Radiative Transfer, Finite-Extent & Compton-Recoil Beaming Analysis, and Accretor-Type Bounds in Ultraluminous X-Ray Source Funnels

## Result

We establish rigorous axisymmetric radiative-transfer results and population constraints for super-Eddington accretion funnels in ultraluminous X-ray sources (ULXs), verified by deterministic antiderivative-subtracted Fredholm solvers and independent 3D Monte Carlo simulations (`verify.py`, 201.33 s):

1. **Azimuthal-Mode Operator Structure, Cone-to-Cylinder Reduction, Linear Cylinder Scaling, and Finite-Extent Truncated-Bicone Beaming (Theorem 1).**
   - For a cylindrical Lambertian funnel of radius $R$ ($s = |z - z'|/R$), the azimuthal Fourier wall-to-wall kernels ($m = 0, 1$) have closed-form algebraic expressions and elementary antiderivatives:
     $$K_0^{\rm cyl}(s) = \frac{1}{2}\!\left[1 - \frac{|s|(s^2+6)}{(s^2+4)^{3/2}}\right] = \frac{6s^2+32}{(s^2+4)^{3/2}\!\left[(s^2+4)^{3/2}+|s|(s^2+6)\right]} > 0,$$
     $$K_1^{\rm cyl}(s) = \frac{|s|}{2(s^2+4)^{3/2}}\!\left[|s|(s^2+4)^{3/2} - (s^4+6s^2+6)\right] = -\frac{|s|(4s^2+18)}{(s^2+4)^{3/2}\!\left[|s|(s^2+4)^{3/2}+s^4+6s^2+6\right]} < 0 \quad (\forall\, s \neq 0).$$
     The infinite-cylinder eigenvalues are $\lambda_m^{\rm cyl} = \int_{-\infty}^{\infty} K_m^{\rm cyl}(s)\,ds = -\frac{1}{4m^2-1}$ ($\lambda_0 = 1$, $\lambda_1 = -\frac{1}{3}$, $\lambda_2 = -\frac{1}{15}$, $\lambda_3 = -\frac{1}{35}$, $\lambda_4 = -\frac{1}{63}$), and the second moment is $\int_{-\infty}^{\infty} s^2 K_0^{\rm cyl}(s)\,ds = \frac{8}{3}$ (diffusion coefficient $D = \frac{4}{3}$).
   - For a symmetric cylindrical funnel $z \in [-hR, hR]$ ($h = H/R_{\rm in} \gg 1$), the reflected beaming peaks not at $i = 0$ but on a hollow cone at $h\tan i_{\rm pk} \to \alpha_* = 1.216618$, scaling **linearly** rather than quadratically in $h$:
     $$a_{\rm pk}^{\rm cyl}(h) \sim c_0\, h, \qquad c_0 = 0.414491$$
     (confirmed by deterministic Fredholm solutions: $a_{\rm pk}^{\rm cyl}(10) = 6.70$, $a_{\rm pk}^{\rm cyl}(30) = 14.88$, $a_{\rm pk}^{\rm cyl}(50) = 22.89$, $a_{\rm pk}^{\rm cyl}(100) = 43.71$, $a_{\rm pk}^{\rm cyl}(240) = 100.61$; slope $h = 50 \to 100$ is $0.41633$). This contrasts sharply with King (2009)'s cylindrical solid-angle scaling $b \sim R_0^2/(2H_0^2) \implies a \sim 2h^2$ ($20{,}000$ at $h=100$), which neglects diffuse wall scattering.
   - For any conical funnel of half-opening angle $\theta_f \in (0, \pi/2)$ in logarithmic slant radius $\xi = \ln(r/r_{\rm in})$ ($s = \xi - \xi'$), the Lambertian wall-to-wall kernels reduce identically to the cylindrical kernels:
     $$K_m^{\rm cone}(s; \theta_f) = e^s \frac{\cos^2\theta_f}{\sin\theta_f}\, K_m^{\rm cyl}\!\left(\frac{2|\sinh(s/2)|}{\sin\theta_f}\right) \qquad (\forall\, m \ge 0).$$
     This implies: (i) exact wall re-interception probability $\lambda_0^{\rm cone}(\theta_f) = 1 - \sin^3\theta_f$ and escape probability $p_{\rm esc}^{\rm cone}(\theta_f) = \sin^3\theta_f$ (mean bounce count $\langle N_{\rm scatt}\rangle = \sin^{-3}\theta_f = (a_\infty/2)^{3/2}$ where $a_\infty = 2/\sin^2\theta_f$); (ii) strict cross-wall dipole sign-inversion $K_1^{\rm cone}(s;\theta_f) < 0$ for all $s \neq 0$, with $\lambda_1^{\rm cone}(\theta_f) \in [-0.340190, 0)$ (minimum $-0.340190$ at $\theta_f = 16.322^\circ$, crossing $-1/3$ at $\theta_f = 25.060^\circ$, $a_\infty = 11.15$); and (iii) an exponential **radial-drift bottleneck**: $\mu_\xi(\theta_f) = \int_{-\infty}^{\infty} s K_0^{\rm cone}(s;\theta_f)\,ds \simeq \frac{8}{3}\sin^2\theta_f$, so attaining $a_\infty = 2/\sin^2\theta_f$ requires $\langle\ln(r_{\rm esc}/r_{\rm in})\rangle = \mu_\xi/\sin^3\theta_f \simeq \frac{4\sqrt{2}}{3}\sqrt{a_\infty} \approx 1.886\sqrt{a_\infty}$ ($r_{\rm esc}/r_{\rm in} \sim 8.04\times 10^5$ for $\theta_f = 10^\circ$, $3.78\times 10^{12}$ for $\theta_f = 5^\circ$).
   - **Finite-extent beaming curve $a_{\rm pk}(\theta_f, H/R_{\rm in})$ for truncated bicones $R(z) = R_{\rm in} + |z|\tan\theta_f$, $z \in [-H, H]$:** Deterministic antiderivative-subtracted Fredholm solutions (energy conservation $|E - 1| < 5\times 10^{-4}$, zero angular-binning bias, verified by bin-converged 200k-photon 3D Monte Carlo) show that at fixed $H/R_{\rm in}$ and unit albedo $\omega = 1$, $a_{\rm pk}(\theta_f, H/R_{\rm in})$ decreases **monotonically** with $\theta_f$ from its global maximum at the cylinder limit ($\theta_f = 0^\circ$):
     - At $H/R_{\rm in} = 100$ ($\omega = 1$): **$a_{\rm pk} = 43.67$** ($\theta_f = 0^\circ$, cylinder limit, $\langle N\rangle = 3963.2$), $39.15$ ($0.25^\circ$), $35.76$ ($0.5^\circ$), **$31.37$** ($1^\circ$, $\langle N\rangle = 765.8$; MC gives $14.67$ at 200 bins, $29.41\pm 0.54$ at 2000 bins, $30.32\pm 0.87$ at 5000 bins), $25.69$ ($2^\circ$), $22.27$ ($3^\circ$), **$18.11$** ($5^\circ$, $\langle N\rangle = 98.1$), $12.59$ ($10^\circ$), $9.71$ ($15^\circ$), $7.84$ ($20^\circ$), $5.47$ ($30^\circ$).
     - At $H/R_{\rm in} = 30$ ($\omega = 1$): $a_{\rm pk} = 14.88$ ($0^\circ$), $13.57$ ($1^\circ$), $10.27$ ($5^\circ$), $8.32$ ($10^\circ$), $6.10$ ($20^\circ$), $4.66$ ($30^\circ$). At $H/R_{\rm in} = 10$ ($\omega = 1$): $a_{\rm pk} = 6.70$ ($0^\circ$) to $3.76$ ($30^\circ$).
     - **Finite-extent and finite-albedo conclusion:** At unit albedo $\omega = 1$, $H/R_{\rm in} \le 100$ bounds *all* truncated bicones by the cylinder limit **$a_{\rm pk} \le 43.7$** (preventing $a \sim 100$, which requires $H/R_{\rm in} \gtrsim 240$ even in a cylinder), and bounds flared cones with $\theta_f \ge 5^\circ$ to $a_{\rm pk} \le 18.1$ (and RHD/GRRMHD-like funnels $\theta_f \ge 10^\circ$ to $a_{\rm pk} \le 12.6$). Unit-albedo finite extent $H/R_{\rm in} \le 100$ does *not* exclude $a \sim 20\text{--}43.7$ in narrow nearly-cylindrical cavities ($\theta_f \lesssim 3.8^\circ$, $R_{\rm out}/R_{\rm in} \lesssim 7.6$). However, because those cavities rely on $\langle N\rangle \approx 203\text{--}3963$ wall bounces, even $1\text{--}2\%$ wall absorption destroys them: at $H/R_{\rm in} = 100$, $\omega = 0.99$ ($\omega = 0.98$) collapses $\theta_f = 0^\circ$ from $43.61 \to 2.07$ ($1.53$) and $\theta_f = 1^\circ$ from $31.35 \to 4.72$ ($2.86$), shifting the optimum outward to $\theta_f \approx 5^\circ\text{--}10^\circ$ with global peak $a_{\rm pk} \le 10.78$ ($\omega = 0.99$) and $\le 8.62$ ($\omega = 0.98$).

2. **Albedo-Independent Pulsed-Fraction–Beaming Exclusion, Harmonic Annihilation, Spin-Misalignment Wall-Venting, and Light-Travel-Time Bounds (Theorem 2).**
   - In an infinite Lambertian conical funnel of half-angle $\theta_f$ and arbitrary wall albedo $\omega \in (0, 1]$, all reflected azimuthal harmonics $m \ge 2$ vanish identically for every inclination $i \in [0, \theta_f]$ and every central emission pattern. The reflected light curve of a spin-aligned rotator ($\chi = 0$) is strictly sinusoidal, with apparent amplification $a_{\rm refl}(0;\theta_f,\omega) = \frac{2\omega\sin\theta_f}{1 - \omega + \omega\sin^3\theta_f}$ and an **albedo-independent** upper bound:
     $$\mathrm{PF}_{\rm refl}(i; \omega) \le \frac{2\sqrt{2}\,\omega}{\left(1 - \omega\lambda_1^{\rm cone}(\theta_f)\right) a_{\rm refl}(0;\omega)^{3/2}}\frac{\tan i}{\tan\theta_f} \le \frac{2\sqrt{2}\,S_1(a_{\rm refl})}{a_{\rm refl}^{3/2}},$$
     where $S_1(a) = \frac{3}{4}$ for $a \ge 11.15$, yielding $\mathrm{PF}_{\rm refl} \le 6.72\%$ ($a=10$), $2.37\%$ ($a=20$), $0.60\%$ ($a=50$), and $0.21\%$ ($a=100$) for all $\omega \in (0, 1]$.
   - Adding direct unscattered flux from any central emitter with pointwise peaking cap $a_{\rm src}^{\rm peak} = \max_\Omega f(\Omega)$ ($a_{\rm src}^{\rm peak} = 2$ for antipodal Lambertian polar caps $2|\cos\psi|$ or maximal dipole $1+\sin\theta\cos\varphi$; $a_{\rm src}^{\rm peak} = 4$ for narrower symmetric two-pole beams such as $4|\cos\psi|^3$, or an aligned single-hemisphere Lambertian spot) yields aligned sinusoidal bounds $\mathrm{PF}_{\rm sin}^{\rm tot} \le 7.43\%$ ($a_{\rm src}^{\rm peak}=2$) and $12.50\%$ ($a_{\rm src}^{\rm peak}=4$) at $a=20$, and $1.21\%$ / $2.21\%$ at $a=100$ (unconditional peak-to-peak bounds: $7.89\%$ / $14.06\%$ at $a=20$; $1.23\%$ / $2.26\%$ at $a=100$).
   - **Arbitrary spin–funnel misalignment ($\chi \in [0, \pi/2]$):** For any **north–south symmetric** two-pole emitter ($f(\hat{n}) = f(-\hat{n}) \le a_{\rm src}^{\rm peak}$), the $m=0$ wall-venting modulation is bounded by $\mathrm{PF}_{\rm vent} \le \frac{(1-\cos\theta_f)a_{\rm src}^{\rm peak}}{2 - (1-\cos\theta_f)a_{\rm src}^{\rm peak}}$ ($\le 5.41\%$ at $a=20$, $\le 1.02\%$ at $a=100$ for $a_{\rm src}^{\rm peak}=2$). Combining direct flux, $m=1$ reflected flux, and $m=0$ wall-venting simultaneously yields $\mathrm{PF}_{\rm pp}^{\rm mis,tot} \le 12.38\%$ ($a_{\rm src}^{\rm peak}=2$) and $22.40\%$ ($a_{\rm src}^{\rm peak}=4$) at $a_{r0}=20$, and $2.22\%$ ($a_{\rm src}^{\rm peak}=2$) and $4.22\%$ ($a_{\rm src}^{\rm peak}=4$) at $a_{r0}=100$. For emitters breaking north–south symmetry (e.g., an occulted single-pole emitter), finite residence-time dispersion ($\sigma(t)/H = 0.84\text{--}15.87$ in truncated cones $\theta_f = 30^\circ \to 1^\circ$) attenuates reflected $m=0$ pulsations by $|\mathcal{H}_0(\Omega_{\rm spin} H/c)|$ (down to $0.043\text{--}0.304$ at $\theta_f = 1^\circ\text{--}5^\circ, H/R_{\rm in} = 100$ for $\Omega_{\rm spin} H/c = 1$).

3. **Finite-Albedo Ceiling, Static-Wall Chandrasekhar–Thomson Compton-Recoil Asymptotics, and Extended Moving-Outflow & Klein-Nishina 3D Monte Carlo (Theorem 3).**
   - For constant wall albedo $\omega \in (0, 1)$, maximizing over all cone angles $\theta_f \in (0, \pi/2)$ yields the exact ceiling
     $$a_{\rm refl}^{\max}(\omega) = \frac{2^{5/3}}{3}\!\left(\frac{\omega}{1-\omega}\right)^{2/3} \approx 1.058267\!\left(\frac{\omega}{1-\omega}\right)^{2/3}, \qquad \sin\theta_{f,\rm opt} = \left(\frac{1-\omega}{2\omega}\right)^{1/3}$$
     (e.g., $a_{\rm refl}^{\max}(0.99) = 22.65$, $a_{\rm refl}^{\max}(0.98) = 14.17$, $a_{\rm refl}^{\max}(0.95) = 7.54$, $a_{\rm refl}^{\max}(0.90) = 4.58$).
   - Under warm-wall Kompaneets Compton recoil ($E_0 > E > 4kT_e$, scatter budget $N_C = \frac{m_e c^2}{4kT_e}\ln\frac{1-4kT_e/E_0}{1-4kT_e/E}$) for a **static wall ($\beta_w = 0$)**:
     - At the minimum single-scatter recoil limit ($n_{\rm sub}=1$), $a_{\rm refl}^{(\le N_C)} = \frac{2}{\sin^2\theta_f}[1 - (1-\sin^3\theta_f)^{N_C}]$ obeys $\max_{\theta_f} a_{\rm refl}^{(\le N_C)} \simeq C_{\rm 1sc} N_C^{2/3}$ with $C_{\rm 1sc} = 1.278416$ ($u_* = 0.762689$), giving $11.09\text{--}18.36$ above $10\ \mathrm{keV}$ ($E_0 = 20\ \mathrm{keV}$ to $\infty$, $kT_e \le 0.3\ \mathrm{keV}$).
     - For an optically thick **static** semi-infinite Thomson-scattering wall (Chandrasekhar $H$-function albedo $1-\bar{A}(\varpi) \simeq \frac{4}{\sqrt{3}}\sqrt{1-\varpi}$, $\alpha_1 = 2/\sqrt{3}$ verified to $2\times 10^{-15}$), small-$s$ Laplace inversion yields the asymptotic $\mathrm{erfcx}$ scaling
       $$a_{\rm refl,Th}^{(\le N_C)}(0;\theta_f) \simeq \frac{2}{\sin^2\theta_f}\!\left[1 - \mathrm{erfcx}\!\left(\frac{\sqrt{3}}{4}\sin^3\theta_f\sqrt{N_C}\right)\right] \le C_{\rm Th} N_C^{1/3}, \qquad C_{\rm Th} = 0.698337,$$
       collapsing the static-wall scaling from $N_C^{2/3}$ to **$N_C^{1/3}$**, which evaluates to **$a_{\rm Th}^{\max} = 2.06\text{--}2.65$** for $E > 10\ \mathrm{keV}$ ($E_0 = 20\ \mathrm{keV}$ to $\infty$, $kT_e \le 0.3\ \mathrm{keV}$; at $kT_e = 0$: $2.06$ for $E_0 = 20\ \mathrm{keV}$, $2.41$ for $50\ \mathrm{keV}$, $2.55$ for $200\ \mathrm{keV}$, $2.59$ for $\infty$), and rises at lower energy cuts ($2.97\text{--}3.26$ for $E > 5\ \mathrm{keV}$; $4.28\text{--}4.43$ for $E > 2\ \mathrm{keV}$ at $kT_e = 0$).
   - **Extended static vs. moving-outflow & Klein-Nishina 3D Monte Carlo ($150\text{k}$ photons, $r_{\rm ratio} = 100$, $\theta_f = 15^\circ\text{--}45^\circ$, $E_0 = 20, 50, 200\ \mathrm{keV}$ and realistic ULX/HLX continua):**
     - **Static walls ($\beta_w = 0$, Thomson wall):** 3D MC photon-number reflected amplification $a_{\rm refl,num}(E > 10\ \mathrm{keV})$ stays strictly below the matching static-wall asymptotic formula at every simulated energy and angle: peak $1.83 \pm 0.02 < 2.06$ at $E_0 = 20\ \mathrm{keV}$ ($40^\circ\text{--}45^\circ$; isotropic $1.72 \pm 0.03$), $2.19 \pm 0.03 < 2.41$ at $E_0 = 50\ \mathrm{keV}$ ($35^\circ$; isotropic $2.06 \pm 0.04$), and $2.35 \pm 0.03 < 2.55$ at $E_0 = 200\ \mathrm{keV}$ ($35^\circ$; isotropic $2.27 \pm 0.03$).
     - **Moving radial outflows ($\beta_w = 0.2, 0.3$, Thomson wall, photon-number metric $a_{\rm refl,num}$):** Relativistic aberration and forward Doppler boosting lift reflected $>10\ \mathrm{keV}$ amplification above the static-wall formula, increasing systematically with both $E_0$ and $\beta_w$:
       - $E_0 = 20\ \mathrm{keV}$: peaks at **$2.28 \pm 0.04$** ($\beta_w = 0.2, 25^\circ$; iso $2.19 \pm 0.05$) and **$2.75 \pm 0.04$** ($\beta_w = 0.3, 25^\circ$; $2.74 \pm 0.06$ at $20^\circ$; iso $2.54 \pm 0.04$).
       - $E_0 = 50\ \mathrm{keV}$: peaks at **$2.92 \pm 0.04$** ($\beta_w = 0.2, 30^\circ$; $2.90 \pm 0.05$ at $25^\circ$; iso $2.92 \pm 0.06$) and **$3.59 \pm 0.06$** ($\beta_w = 0.3, 20^\circ$; **$3.56 \pm 0.05$** at $25^\circ$, $3.43 \pm 0.04$ at $30^\circ$; iso $3.53 \pm 0.06$ at $20^\circ$, $3.41 \pm 0.05$ at $25^\circ$).
       - $E_0 = 200\ \mathrm{keV}$: peaks at **$3.24 \pm 0.05$** ($\beta_w = 0.2, 25^\circ$; $3.13 \pm 0.04$ at $30^\circ$; iso $3.12 \pm 0.04$) and **$3.93 \pm 0.05$** ($\beta_w = 0.3, 25^\circ$; $3.83 \pm 0.07$ at $20^\circ$, $3.73 \pm 0.04$ at $30^\circ$; iso **$3.98 \pm 0.06$** at $20^\circ$, $3.78 \pm 0.05$ at $25^\circ$).
       - Thus across the simulated Thomson-wall outflow grid ($E_0 = 20\text{--}200\ \mathrm{keV}$, $\beta_w = 0.2\text{--}0.3$), reflected $>10\ \mathrm{keV}$ photon-number amplification spans **$a_{\rm refl,num} = 2.28\text{--}3.93$** (horizontal; $2.19\text{--}3.98$ isotropic), giving total factors **$1 + a_{\rm refl,num} = 3.28\text{--}4.93$** (horizontal; up to $4.98$ isotropic)—still well below $a \sim 20\text{--}100$, though substantially higher than static-wall $2.06\text{--}2.65$ and extending beyond the Round 1 $E_0 = 20\ \mathrm{keV}$ ($0.2\text{--}0.3c$) / $E_0 = 50\ \mathrm{keV}$ ($0.2c$) subset.
     - **Klein-Nishina scattering, energy-weighted luminosity amplification $a_{\rm lum}$, realistic ULX continua, and finite absorption:**
       - Replacing the Thomson approximation with the full **Klein-Nishina** differential cross-section and $\sigma_{\rm KN}(E')/\sigma_T$ depth scaling ($\sigma_{\rm KN}/\sigma_T = 0.9290, 0.8441, 0.6110$ at $20, 50, 200\ \mathrm{keV}$, verified to $2.22\times 10^{-12}$) agrees within $1\text{--}3\%$ at $20\text{--}50\ \mathrm{keV}$ ($3.47 \pm 0.05$ at $50\ \mathrm{keV}, 0.3c, 25^\circ$), but **reduces** $E_0 = 200\ \mathrm{keV}$ reflection by $13\%$—to **$2.83 \pm 0.04$** ($0.2c$) and **$3.43 \pm 0.05$** ($0.3c$, total $1 + a_{\rm KN} = 4.43$)—due to forward-peaked scattering and deeper penetration before cooling.
       - Weighting escaping photons by energy $E_{\rm esc}/E_0$ gives the true reflected $>10\ \mathrm{keV}$ **luminosity** amplification $a_{\rm lum}$, which is strictly below $a_{\rm num}$ because Compton recoil transfers energy to wall electrons: at $\beta_w = 0.3$, $a_{\rm lum}$ peaks at **$2.33$** ($E_0 = 20\ \mathrm{keV}$) and *falls* at higher $E_0$ ($2.07$ at $50\ \mathrm{keV}$, **$1.09$** at $200\ \mathrm{keV}$; $0.97$ in KN), so $1 + a_{\rm lum} \le 3.33$ across all $E_0 = 20\text{--}200\ \mathrm{keV}$. For realistic hard continua injected at $\theta_f = 25^\circ, \beta_w = 0.3$, a Walton et al. (2018) pulsar cutoff power-law ($\Gamma = 0.7, E_{\rm cut} = 7\ \mathrm{keV}, E \ge 10\ \mathrm{keV}$) gives $a_{\rm num} = 2.07\text{--}2.10$ and $a_{\rm lum} = 2.03\text{--}2.05$ ($1 + a_{\rm lum} = 3.03\text{--}3.05$), and a $\Gamma = 2.0$ power-law ($10\text{--}200\ \mathrm{keV}$) gives $a_{\rm num} = 2.56\text{--}2.58$ and $a_{\rm lum} = 1.82\text{--}1.83$. Even $5\%$ single-scatter wall absorption ($\varpi = 0.95$) drops $25^\circ, 0.3c$ reflection to $a_{\rm num} = 1.81\text{--}2.04$ ($a_{\rm lum} = 0.82\text{--}1.62$).

4. **Quantitative Accretor-Type & Viewing-Angle Consequences for PC-000080.**
   - **Confirmed extragalactic PULXs — explicit source-by-source exclusion status:** Comparing Theorem 2's upper bounds against both the King & Lasota (2020) / Mushtukov et al. (2021) strong-beaming benchmark $a_{\rm KL}$ (`100, 20, 20, 20, 15, 15`) and the published $1/b$ values in King & Lasota (2020, Table 1) and King, Lasota & Middleton (2023, Table 3) separates the six confirmed extragalactic PULXs into three clear classes:
     - *Excluded across all tiers—including worst-case combined misalignment with a beamed north–south symmetric emitter ($a_{\rm src}^{\rm peak} = 4$, `mis_comb4`):* **NGC 5907 ULX-1** ($a_{\max}^{\rm mc4} = 22.28\text{--}43.32 \ll a_{\rm KL} = 100$ [KL20: $111.1$, KLM23: $100.0$] for PF $= 10\text{--}20\%$, implying $L_{\rm int} \ge 2.31\text{--}4.49\times 10^{39}\ \mathrm{erg\,s^{-1}}$ and $B \ge 1.24\text{--}3.00\times 10^{13}\ \mathrm{G}$ via Mushtukov et al. 2015's strong-field column scaling valid for $L_{\rm int} \ge 2\times 10^{39}\ \mathrm{erg\,s^{-1}}$), **NGC 300 ULX-1** ($a_{\max}^{\rm mc4} = 5.83\text{--}9.28 < a_{\rm KL} = 20$ [KL20] for PF $= 50\text{--}80\%$; against KLM23's revised $a_{\rm KL} = 7.7$, excluded by `mc4` at its NuSTAR 3–20 keV PF $= 72\%$ [$6.49 < 7.7$] and by `sin2`/`sin4`/`mc2` across all 50–80%), and **NGC 7793 P13** in its high-PF/hard-band state (PF $= 25\text{--}30\%$: $a_{\max}^{\rm mc4} = 15.13\text{--}18.01 < a_{\rm KL} = 20$ [KL20], though not against KLM23's revised $a_{\rm KL} = 8.3$).
     - *Excluded under aligned direct+reflected (`sin2`, `sin4`) and misaligned antipodal Lambertian polar caps ($a_{\rm src}^{\rm peak} = 2$, `mis_comb2`), but **NOT** excluded under worst-case `mis_comb4` ($a_{\rm src}^{\rm peak} = 4$) against $a_{\rm KL} = 20$:* **M82 X-2 (PF $= 20\%$ reference)** (`sin2` $= 8.83$, `sin4` $= 13.17$, `mis_comb2` $= 12.92 < 20$, **but `mis_comb4` $= 22.28 > 20$**; note at its peak 10–30 keV PF $= 23\%$, `mis_comb4` $= 19.50 < 20$, and against KLM23 Table 3's $a_{\rm KL} = 33.3$, `mis_comb4` at $20\%$ excludes it while broadband 3–30 keV PF $= 13\%$ gives $33.66$) and **NGC 7793 P13 (PF $= 20\%$ broadband)** (`sin4` $= 13.17$, `mis_comb2` $= 12.92 < 20$, **but `mis_comb4` $= 22.28 > 20$**). Independently for M82 X-2, binary angular-momentum evolution applied to Bachetti et al.'s (2022) $\dot{P}_{\rm orb}/P_{\rm orb} = -8.205\times 10^{-6}\ \mathrm{yr}^{-1}$ yields $\dot{m}_0 = 222.6\text{--}324.8$ ($M_2 = 5.2\text{--}10\,M_\odot$), where $b = 73/\dot{m}_0^2$ would give $L_{\rm app} = 0.78\text{--}1.77\times 10^{42}\ \mathrm{erg\,s^{-1}}$ and $\mathrm{PF}_{\rm refl} \le 0.012\%$ if $\dot{P}_{\rm orb}$ is secular (subject to King & Lasota 2021's period-noise caveat).
     - ***NOT** excluded under `mis_comb4` (and only weakly or not excluded under tighter tiers):* **M51 ULX-7** (PF $= 12\text{--}20\%$, $a_{\rm KL} = 15$ benchmark / $11.1$ in KL20 & KLM23: **`mis_comb4` $= 22.28\text{--}36.35 > 15$**; at 12%, `sin4` $= 20.75$ and `mis_comb2` $= 20.58$ also exceed $15$, leaving only `refl` and `sin2` below $15$) and **NGC 1313 X-2** (PF $= 5\%$, $a_{\rm KL} = 15$ / $33.3$ in KLM23: **not excluded by any direct+reflected or misalignment bound**, with `sin2` $= 28.14$, `sin4` $= 46.37$, `mis_comb2` $= 46.32$, **`mis_comb4` $= 84.74 \gg 15$**, and only pure `refl` $= 12.16 < 15$).
   - **Hidden NS ULXs via viewing angle:** Deterministic zero-noise $m=0, 1$ Fredholm solutions for truncated bicones and cylinders show that face-on sightlines maximize $a(i)$ while suppressing $\mathrm{PF}(i) \propto \tan i \to 0$. Even mild-to-moderate funnels ($a_{\rm pk} \approx 4.4\text{--}12.6$, $H/R_{\rm in} = 10\text{--}100$, $\theta_f = 10^\circ\text{--}20^\circ$) hide 100%-modulated dipole pulsations below $\mathrm{PF} < 5\%$ over $73.8\text{--}100\%$ (and $<10\%$ over $100\%$) of ULX-beamed ($a \ge 2$) sightlines, quantitatively reconciling high intrinsic NS fractions in population synthesis (Misra et al. 2024; Kovlakas et al. 2025) with the small fraction of detected PULXs.
   - **Model-dependent sBH vs. IMBH HLX luminosity estimates (revised with full $E_0 = 20\text{--}200\ \mathrm{keV}$ outflow factors):** Combining Shakura–Sunyaev $L_{\rm int} = L_{\rm Edd}(M)(1 + \ln\dot{m}_0)$ ($L_{\rm Edd} = 1.48\times 10^{38}(M/M_\odot)\ \mathrm{erg\,s^{-1}}$) with the revised $>10\ \mathrm{keV}$ total factors ($1 + a_{\rm refl} = 3.12\text{--}3.65$ static wall; Thomson-wall $0.2\text{--}0.3c$ outflow photon-number factors **$3.28\text{--}3.75$** at $E_0 = 20\ \mathrm{keV}$, **$3.92\text{--}4.59$** at $E_0 = 50\ \mathrm{keV}$, and **$4.24\text{--}4.93$** at $E_0 = 200\ \mathrm{keV}$ [isotropic $4.98$, KN $4.43$]; while true energy-weighted $1 + a_{\rm lum} \le 3.33$ across $20\text{--}200\ \mathrm{keV}$ and $3.03$ for ULX CPL in KN) directly bounds the **hard-band ($>10\ \mathrm{keV}$) luminosity** $L_{\rm hard} = f_{\rm hard} L_{\rm int}(1 + a_{\rm hard})$:
     - For a $10\text{--}20\,M_\odot$ sBH at $\dot{m}_0 = 100$ and conservative $f_{\rm hard} = 1$ (realistic $f_{\rm hard} = 0.3$), $L_{\rm hard} \le 3.03\text{--}6.05\times 10^{40}\ \mathrm{erg\,s^{-1}}$ ($0.91\text{--}1.82\times 10^{40}$) for static walls, **$3.11\text{--}6.22\times 10^{40}$** at $E_0 = 20\ \mathrm{keV}, 0.3c$, **$3.81\text{--}7.62\times 10^{40}$** ($1.14\text{--}2.29\times 10^{40}$) at $E_0 = 50\ \mathrm{keV}, 0.3c$, and **$4.09\text{--}8.17\times 10^{40}\ \mathrm{erg\,s^{-1}}$** ($1.23\text{--}2.45\times 10^{40}$) even at the extreme $E_0 = 200\ \mathrm{keV}, 0.3c$ Thomson photon-number envelope ($1 + a = 4.93$), rising logarithmically at $\dot{m}_0 = 1000$ to $5.77\times 10^{40}\text{--}1.15\times 10^{41}\ \mathrm{erg\,s^{-1}}$ ($1.73\text{--}3.46\times 10^{40}$ at $f_{\rm hard} = 0.3$; or $1.73\times 10^{41}$ for $30\,M_\odot, \dot{m}_0 = 1000, f_{\rm hard} = 1$).
     - Under the explicit **model-dependent** assumptions of a passive funnel wall (single-scatter ceiling $1 + a_{\rm 1sc} = 12.81\text{--}19.36$ at $\dot{m}_0 = 100$, applied as an upper proxy to bolometric luminosity), $10\text{--}20\,M_\odot$ sBHs reach $\lesssim 1.61\text{--}3.21\times 10^{41}\ \mathrm{erg\,s^{-1}}$ ($4.82\times 10^{41}$ for $30\,M_\odot$), suggesting that sustained *hard-spectrum* HLXs above $\sim 3\text{--}5\times 10^{41}\ \mathrm{erg\,s^{-1}}$ are difficult to explain via passive funnel reflection onto sBHs and favor IMBHs ($M \gtrsim 10^2\text{--}10^4\,M_\odot$) or relativistic jets. We emphasize explicitly that this threshold is **model-dependent** (sensitive to $\dot{m}_0$, $M_{\rm BH}$, outflow speed $\beta_w$, injection energy $E_0$, and especially spectral hardness: soft-spectrum HLXs such as ESO 243-49 HLX-1, whose $1.1\text{--}2\times 10^{42}\ \mathrm{erg\,s^{-1}}$ emission peaks in $0.2\text{--}10\ \mathrm{keV}$ with $T_{\rm in} = 0.09\text{--}0.18\ \mathrm{keV}$, Farrell et al. 2009; Amato et al. 2025, are governed by soft-band wall albedo/thermalization rather than $10\ \mathrm{keV}$ Compton recoil).

## Claim

partial result

## Which open part

PC-000080 asks (1) how anisotropic beaming and viewing angle govern accretor-type inference in ULXs from luminosity, spectra, and pulsations, and (2) which non-pulsing ULXs can be super-Eddington neutron stars or stellar-mass black holes (sBHs) versus intermediate-mass black holes (IMBHs).

This submission resolves analytical radiative-transfer bottlenecks of (1) and provides transparently scoped, model-dependent estimates for (2):
- Exact azimuthal-mode proofs for cylindrical/conical funnels, an antiderivative-subtracted Fredholm solver for truncated bicones (0°–30°, unit/finite albedo), albedo-independent pulsed-fraction bounds for aligned/misaligned rotators, light-travel-time smearing, and static vs. 0.2–0.3c outflowing Thomson and Klein-Nishina Compton-recoil Monte Carlo across E0 = 20–200 keV and ULX continua.
- Viewing-angle pulsation-hiding fractions, a 3-tier exclusion audit of all six extragalactic PULXs, and model-dependent >10 keV HLX luminosity estimates separating sBHs from IMBH/jet candidates (distinguishing soft HLXs like ESO 243-49 HLX-1).

Individual unpulsed-ULX classification (10^39–10^41 erg/s) and 3D GRRMHD soft-band albedo modeling remain open.

## Derivation

### 1. Exact Azimuthal-Mode Operator Structure in Cylindrical and Conical Funnels (Theorem 1)

#### 1.1 Cylindrical Funnel Kernels, Antiderivatives, Eigenvalues, and Pointwise Sign Inversion

Consider a hollow circular cylinder of radius $R$ with dimensionless axial coordinate $u = z/R$ and azimuth $\varphi \in [-\pi, \pi)$. Two surface elements at $\mathbf{r} = (R, 0, uR)$ and $\mathbf{r}' = (R\cos\Delta\varphi, R\sin\Delta\varphi, u'R)$ have inward unit normals $\hat{n} = (-1, 0, 0)$ and $\hat{n}' = (-\cos\Delta\varphi, -\sin\Delta\varphi, 0)$. Setting $s = |u - u'|$ and $t = \sin^2(\Delta\varphi/2)$, we have:
$$\hat{n}\cdot(\mathbf{r}'-\mathbf{r}) = \hat{n}'\cdot(\mathbf{r}-\mathbf{r}') = 2R t, \qquad |\mathbf{r}'-\mathbf{r}|^2 = R^2(s^2 + 4t).$$
For a Lambertian (diffusely reflecting) wall, the dimensionless view-factor kernel per unit $du'\,d\Delta\varphi$ is
$$K_{\rm cyl}(s, \Delta\varphi) = \frac{1}{\pi}\frac{[\hat{n}\cdot(\mathbf{r}'-\mathbf{r})][\hat{n}'\cdot(\mathbf{r}-\mathbf{r}')]}{|\mathbf{r}'-\mathbf{r}|^4} R^2 = \frac{4}{\pi}\frac{t^2}{(s^2 + 4t)^2}.$$
Because the cylinder is axisymmetric, wall-to-wall transport is a convolution in $\Delta\varphi$ and decouples exactly into azimuthal Fourier modes $K_m^{\rm cyl}(s) = \int_{-\pi}^{\pi} K_{\rm cyl}(s, \Delta\varphi)\cos(m\Delta\varphi)\,d\Delta\varphi$.

**Infinite-cylinder eigenvalues.** Integrating $K_{\rm cyl}(s, \Delta\varphi)$ over $s \in (-\infty, \infty)$ using $\int_{-\infty}^{\infty}(s^2+a^2)^{-2}\,ds = \frac{\pi}{2a^3}$ with $a = 2|\sin(\Delta\varphi/2)|$ yields the exact marginal azimuthal transition density per bounce:
$$p_{\rm cyl}(\Delta\varphi) = \int_{-\infty}^{\infty} K_{\rm cyl}(s, \Delta\varphi)\,ds = \frac{1}{4}\left|\sin\!\left(\frac{\Delta\varphi}{2}\right)\right|.$$
Setting $x = \Delta\varphi/2 \in [0, \pi/2]$ gives the exact eigenvalues for all $m \ge 0$:
$$\lambda_m^{\rm cyl} = \int_{-\pi}^{\pi} p_{\rm cyl}(\Delta\varphi)\cos(m\Delta\varphi)\,d\Delta\varphi = \int_0^{\pi/2} \sin x \cos(2mx)\,dx = \frac{1}{2}\!\left(\frac{1}{2m+1} - \frac{1}{2m-1}\right) = -\frac{1}{4m^2 - 1}.$$
Thus $\lambda_0^{\rm cyl} = +1$ (photon conservation), while every non-axisymmetric harmonic $m \ge 1$ is strictly negative and strongly contracting: $\lambda_1^{\rm cyl} = -1/3$, $\lambda_2^{\rm cyl} = -1/15$, $\lambda_3^{\rm cyl} = -1/35$.

**Closed-form $K_0^{\rm cyl}(s)$, $K_1^{\rm cyl}(s)$, and strict negativity of $K_1^{\rm cyl}$.** Let $w = \sqrt{s^2+4}$ and denote the azimuthal averages $A_n(s) = \frac{1}{2\pi}\int_{-\pi}^{\pi} \frac{(4t)^n}{(s^2+4t)^2}\,d\Delta\varphi$. Starting from the Poisson integral $\frac{1}{2\pi}\int_{-\pi}^{\pi} (s^2+4t)^{-1}\,d\Delta\varphi = (s w)^{-1}$ and differentiating with respect to $s^2$ gives $\frac{1}{2\pi}\int_{-\pi}^{\pi} (s^2+4t)^{-2}\,d\Delta\varphi = \frac{s^2+2}{s^3 w^3}$. Writing $4t = (s^2+4t) - s^2$ yields:
$$A_2(s) = 1 - \frac{s(s^2+6)}{w^3}, \qquad A_3(s) = (2 - 2s^2) + \frac{s^3(2s^2+10)}{w^3}.$$
Since $K_0^{\rm cyl}(s) = \frac{1}{2} A_2(s)$ and $\cos\Delta\varphi = 1 - \frac{1}{2}(4t) \implies K_1^{\rm cyl}(s) = \frac{1}{2}A_2(s) - \frac{1}{4}A_3(s)$, we obtain:
$$K_0^{\rm cyl}(s) = \frac{1}{2}\!\left[1 - \frac{s(s^2+6)}{w^3}\right], \qquad K_1^{\rm cyl}(s) = \frac{s}{2w^3}\!\left[s w^3 - (s^4+6s^2+6)\right].$$
Multiplying numerators and denominators by their conjugates eliminates floating-point cancellation and proves pointwise sign definiteness in one step:
- $(s^2+4)^3 - s^2(s^2+6)^2 = 12s^2 + 64 > 0 \implies K_0^{\rm cyl}(s) = \frac{6s^2+32}{w^3[w^3 + s(s^2+6)]} > 0$,
- $s^2(s^2+4)^3 - (s^4+6s^2+6)^2 = -(8s^2 + 36) < 0 \implies K_1^{\rm cyl}(s) = -\frac{s(4s^2+18)}{w^3[s w^3 + s^4+6s^2+6]} < 0$ strictly for all $s > 0$.

Differentiation verifies the exact elementary antiderivatives (odd-extended to $s < 0$):
$$F_0^{\rm cyl}(s) = \int_0^s K_0^{\rm cyl}(t)\,dt = \frac{1}{2}\!\left[s - \frac{s^2+2}{\sqrt{s^2+4}} + 1\right], \qquad F_1^{\rm cyl}(s) = \int_0^s K_1^{\rm cyl}(t)\,dt = \frac{1}{6}\!\left[s^3 - \frac{s^4+2s^2-2}{\sqrt{s^2+4}} - 1\right].$$
Since $K_0^{\rm cyl}(s) \sim 3s^{-4}$ as $s \to \infty$, the second moment converges; substituting $s = 2\sinh y$ gives $\int_{-\infty}^{\infty} s^2 K_0^{\rm cyl}(s)\,ds = \frac{8}{3}$ (verified to $10^{-12}$), hence axial diffusion coefficient $D = \frac{1}{2}\cdot\frac{8}{3} = \frac{4}{3}$.

#### 1.2 Cylinder Diffusion Asymptotics vs. King (2009)'s Quadratic Scaling

For a symmetric cylinder $u \in [-h, h]$ with central isotropic point source $S_0(u) = [4\pi(1+u^2)^{3/2}]^{-1}$ ($\int_{-h}^h S_0\,du \to (2\pi)^{-1}$), the $m=0$ wall radiosity in the $h \gg 1$ diffusion limit satisfies $-D J_0''(u) = S_0(u)$ with $-D J_0'(u) = (4\pi)^{-1}$ ($u > 0$), giving $J_0(u) \simeq \frac{1}{4\pi D}(h - |u|) = \frac{3}{16\pi}(h - |u|)$ up to the $O(1)$ Milne extrapolation length.

A ray emitted from wall height $u$ and azimuth $\varphi'$ at inclination $i$ (toward $\varphi_{\rm obs}=0$) escapes out the top $u = h$ iff $\cos\varphi' \le -\mu_{\rm cut} \equiv -\frac{1}{2}(h-u)\tan i$, yielding azimuthal escape weight $E_0(u, i) = \frac{2}{\pi}\sin i\sqrt{1 - \mu_{\rm cut}^2}$ for $\mu_{\rm cut} < 1$. Changing variable to $x = (h-u)/h$ and setting $\alpha \equiv h\tan i$ (with $\sin i \simeq \alpha/h$ for $h \gg 1$) gives:
$$a_{\rm refl}^{\rm cyl}(i) = 4\pi \int_{-h}^{h} E_0(u, i) J_0(u)\,du \simeq h\,\Phi(\alpha), \qquad \Phi(\alpha) \equiv \frac{3\alpha}{2\pi}\int_0^{\min(2, 2/\alpha)} \sqrt{1 - \frac{\alpha^2 x^2}{4}}\, (1 - |1-x|)\,dx.$$
For $\alpha \ge 2$, $\Phi(\alpha) = \frac{2}{\pi\alpha}$, so $a_{\rm refl}(i) \simeq \frac{2}{\pi\tan i}$ independent of $h$. The global maximum occurs at $\alpha_* = 1.21661761$ with $c_0 = \Phi(\alpha_*) = 0.41449051$, proving **linear** scaling $a_{\rm pk}^{\rm cyl}(h) \sim 0.41449\,h$ on a hollow ring at $i_{\rm pk} \simeq 1.217/h$.

This directly corrects the geometric motivation in King (2009, Eq. 6), which modeled a cylindrical funnel of radius $R_0$ and height $H_0 \gg R_0$ as collimating all photons into half-angle $\theta \simeq R_0/H_0$, giving quadratic scaling $b \sim R_0^2/(2H_0^2) \implies a \sim 2h^2$. Because diffuse multiple scattering along the cylinder wall produces a broad $a_{\rm refl}(i) \simeq 2/(\pi\tan i)$ halo carrying $O(1)$ of the flux at inclinations $i \gg 1/h$, only $O(1/h)$ of the luminosity emerges within the $O(1/h^2)$ polar ring, reducing the peak beaming factor from $2h^2$ to $0.4145\,h$ (e.g., $43.7$ rather than $20{,}000$ at $h = 100$).

#### 1.3 Exact Cone-to-Cylinder Reduction, Radial-Drift Bottleneck, and Deterministic Truncated-Bicone Solver

Consider a circular cone of half-opening angle $\theta_f \in (0, \pi/2)$ parametrized by slant radius $r$ and azimuth $\varphi$: $\mathbf{r} = (r\sin\theta_f\cos\varphi, r\sin\theta_f\sin\varphi, r\cos\theta_f)$, inward unit normal $\hat{n} = (-\cos\theta_f\cos\varphi, -\cos\theta_f\sin\varphi, \sin\theta_f)$, area element $dA = r\sin\theta_f\,dr\,d\varphi$. Between $(r', 0)$ and $(r, \Delta\varphi)$,
$$\hat{n}'\cdot(\mathbf{r}-\mathbf{r}') = 2r\sin\theta_f\cos\theta_f\,t, \qquad \hat{n}\cdot(\mathbf{r}'-\mathbf{r}) = 2r'\sin\theta_f\cos\theta_f\,t, \qquad |\mathbf{r}-\mathbf{r}'|^2 = (r-r')^2 + 4rr'\sin^2\theta_f\,t.$$
In log-radius $\xi = \ln(r/r_{\rm in})$ and power-per-log-radius density $W(\xi,\varphi) = r^2\sin\theta_f\,J(r,\varphi)$ ($s = \xi - \xi'$), the transport equation $W = W_{\rm src} + \omega \mathcal{K}_{\rm cone} W$ has exact convolution kernel:
$$K_{\rm cone}(s, \Delta\varphi; \theta_f) = \frac{1}{4\pi}\,e^s\,\frac{\sin^3\theta_f\cos^2\theta_f\,t^2}{\left[\sinh^2(s/2) + \sin^2\theta_f\,t\right]^2} = e^s\,\frac{\cos^2\theta_f}{\sin\theta_f}\cdot\frac{4}{\pi}\frac{t^2}{\left(u_{\rm eff}^2 + 4t\right)^2}, \qquad u_{\rm eff} \equiv \frac{2|\sinh(s/2)|}{\sin\theta_f}.$$
Comparing directly with $K_{\rm cyl}(u_{\rm eff}, \Delta\varphi)$ yields the **exact cone-to-cylinder reduction identity** for every azimuthal harmonic $m \ge 0$:
$$K_m^{\rm cone}(s; \theta_f) = e^s\,\frac{\cos^2\theta_f}{\sin\theta_f}\,K_m^{\rm cyl}\!\left(\frac{2|\sinh(s/2)|}{\sin\theta_f}\right).$$

Three immediate corollaries follow:
1. **Exact escape probability.** By Nusselt's projection law for the exit cone of half-angle $\theta_f$ around $+\hat{z}$ ($\hat{n}\cdot\hat{z} = \sin\theta_f$), $p_{\rm esc}^{\rm cone}(\theta_f) = \frac{1}{\pi}(\hat{n}\cdot\hat{z})(\pi\sin^2\theta_f) = \sin^3\theta_f$, hence $\lambda_0^{\rm cone}(\theta_f) = \int_{-\infty}^{\infty} K_0^{\rm cone}(s;\theta_f)\,ds = 1 - \sin^3\theta_f$ (verified to $4.4\times 10^{-16}$).
2. **Universal dipole sign-inversion.** Because $K_1^{\rm cyl}(u) < 0$ for all $u > 0$, $K_1^{\rm cone}(s;\theta_f) < 0$ strictly for all $s \neq 0$ and all $\theta_f \in (0,\pi/2)$, with $\lambda_1^{\rm cone}(\theta_f) \in [-0.340190, 0)$ attaining its minimum $-0.34018974$ at $\theta_f = 16.3223^\circ$ and crossing $-1/3$ at $\theta_f = 25.0595^\circ$ ($a_\infty = 11.1482$).
3. **Exponential radial-drift bottleneck.** Expanding $s = u\sin\theta_f + O(\sin^3\theta_f)$ gives outward log-radius drift per bounce $\mu_\xi(\theta_f) \simeq \frac{8}{3}\sin^2\theta_f$, so over $\langle N_{\rm scatt}\rangle = \sin^{-3}\theta_f$ bounces,
   $$\left\langle \ln\frac{r_{\rm esc}}{r_{\rm in}} \right\rangle = \frac{\mu_\xi(\theta_f)}{\sin^3\theta_f} \simeq \frac{8}{3\sin\theta_f} = \frac{4\sqrt{2}}{3}\sqrt{a_\infty} \approx 1.886\sqrt{a_\infty}.$$

**Finite-extent truncated bicone Fredholm formulation.** For a symmetric truncated bicone $R(z) = 1 + |z|\tan\theta_f$ ($z \in [-H, H]$, in units of $R_{\rm in} = 1$) with albedo $\omega \in (0, 1]$ and central source $f(\theta,\varphi) = 1 + \sin\theta\cos\varphi$, up–down symmetry reduces the domain to $z \in [0, H]$ with panel wall powers $(P_0, P_1)$ obeying $(I - \omega M_m) P_m = \omega P_m^{\rm src}$ ($m = 0, 1$). Each matrix splits into $M_m = M_m^{\rm same} + M_m^{\rm opp}$:
- On the same half-cone ($z, z' > 0$), setting $\xi(z) = \ln(1 + z\tan\theta_f)$ and $u(s) = 2\sinh(s/2)/\sin\theta_f$ allows exact antiderivative subtraction of the sharp $C^0$ peak:
  $$\int_{s_a}^{s_b} K_m^{\rm cone}(s;\theta_f)\,ds = \cos^2\theta_f\left[F_m^{\rm cyl}(u(s_b)) - F_m^{\rm cyl}(u(s_a))\right] + \cos^2\theta_f\int_{s_a}^{s_b} \frac{e^s - \cosh(s/2)}{\sin\theta_f}\,K_m^{\rm cyl}(u(s))\,ds,$$
  removing the $O(\sin^{-1}\theta_f)$ cusp completely so 8-point Gauss–Legendre quadrature achieves $|E - 1| < 5\times 10^{-4}$ down to $\theta_f = 0.25^\circ$.
- Across the midplane ($z' > 0 \to -z < 0$, folded by symmetry), rays must clear the waist aperture $\rho_0^2(\lambda) \le 1$ at $\lambda = z'/(z+z')$ as well as satisfy $\hat{n}'\cdot\mathbf{d} > 0$ and $\hat{n}\cdot(-\mathbf{d}) > 0$; $4 \times 24$-point Gauss–Legendre quadrature evaluates $M_m^{\rm opp}$ accurately.
- Escaping continuum intensity $a_{\rm tot}(i)$ and $m=1$ amplitude are integrated analytically over visible azimuths $\cos\varphi \le c_{\max}(z, i)$ on a pole-clustered 1200-point inclination grid, eliminating both the $\Delta\mu$ angular-bin smearing that biased narrow-cone 200-bin MC low (e.g., $14.67$ vs. Fredholm $31.37$ at $\theta_f = 1^\circ, H = 100$) and the $1/\sqrt{N_{\rm bin}}$ Rayleigh noise floor on MC pulsed fractions.

---

### 2. Albedo-Independent Pulsed-Fraction Bounds, Spin Misalignment, and Light-Travel Time (Theorem 2)

#### 2.1 Infinite-Cone Exact Reflected Light Curve and Harmonic Annihilation

Consider a symmetric double-sided infinite cone ($r_{\rm out}/r_{\rm in} \to \infty$) with constant wall albedo $\omega \in (0, 1]$. For an observer at inclination $i \in [0, \theta_f]$ and azimuth $\varphi_{\rm obs} = 0$, every point on the upper cone is unobstructed, with foreshortening cosine $\hat{k}\cdot\hat{n}(\varphi') = \sin\theta_f\cos i - \cos\theta_f\sin i\cos\varphi'$. Because $\hat{k}\cdot\hat{n}(\varphi')$ contains **only** $m = 0$ and $m = 1$ Fourier modes, integrating the escaping intensity over $\varphi' \in [-\pi, \pi)$ annihilates all reflected harmonics $m \ge 2$ identically.

Let $W_0 = \int_{-\infty}^{\infty} d\xi \int_{-\pi}^{\pi} W_{\rm src}(\xi,\varphi)\,d\varphi \le \frac{1}{2}$ (for a north–south symmetric emitter of unit total power) and $C_1 = \int_{-\infty}^{\infty} d\xi \int_{-\pi}^{\pi} W_{\rm src}(\xi,\varphi)\cos\varphi\,d\varphi$ (with $|C_1| \le W_0$). Integrating $W = W_{\rm src} + \omega \mathcal{K}_{\rm cone} W$ over $\xi$ yields exact total wall powers $\mathcal{P}_0 = \frac{\omega W_0}{1 - \omega(1 - \sin^3\theta_f)}$ and $\mathcal{P}_1 = \frac{\omega C_1}{1 - \omega\lambda_1^{\rm cone}(\theta_f)}$, giving strictly sinusoidal apparent reflected luminosity:
$$a_{\rm refl}(i, \phi; \theta_f, \omega) = 4\left[\sin\theta_f\cos i\,\mathcal{P}_0 - \cos\theta_f\sin i\,\mathcal{P}_1\cos\phi\right].$$
For pure reflected emission ($W_0 = \frac{1}{2}$), $a_{\rm refl}(i; \theta_f, \omega) = \frac{2\omega\sin\theta_f\cos i}{1 - \omega + \omega\sin^3\theta_f}$ ($0 \le i \le \theta_f$), and
$$\mathrm{PF}_{\rm refl}(i; \theta_f, \omega) = \frac{\tan i}{\tan\theta_f}\cdot\frac{1 - \omega + \omega\sin^3\theta_f}{1 - \omega\lambda_1^{\rm cone}(\theta_f)}\cdot\frac{|C_1|}{W_0}.$$
Multiplying $a_{\rm refl}(0;\theta_f,\omega)$ by $\mathrm{PF}_{\rm refl}(i;\theta_f,\omega)$ cancels $(1 - \omega + \omega\sin^3\theta_f)$ identically for every $\omega \in (0, 1]$:
$$a_{\rm refl}(0;\theta_f,\omega)\,\mathrm{PF}_{\rm refl}(i;\theta_f,\omega) \le \frac{2\omega\sin\theta_f}{1 - \omega\lambda_1^{\rm cone}(\theta_f)}\,\frac{\tan i}{\tan\theta_f}.$$
Since $a_{\rm refl}(0;\theta_f,\omega) \le 2/\sin^2\theta_f \implies \sin\theta_f \le \sqrt{2/a_{\rm refl}}$ and $\lambda_1^{\rm cone} < 0$ makes $\frac{\omega}{1 - \omega\lambda_1}$ increasing in $\omega \in (0, 1]$ and bounded by $S_1(a_{\rm refl}) \equiv \max_{0 < \theta \le \arcsin\sqrt{2/a_{\rm refl}}} [1 - \lambda_1^{\rm cone}(\theta)]^{-1}$ ($= \frac{3}{4}$ for $a_{\rm refl} \ge 11.1482$), we obtain the exact **albedo-independent** bound:
$$\mathrm{PF}_{\rm refl}(i; \omega) \le \frac{2\sqrt{2}\,S_1(a_{\rm refl})}{a_{\rm refl}(0;\omega)^{3/2}}\frac{\tan i}{\tan\theta_f} \le \frac{2\sqrt{2}\,S_1(a_{\rm refl})}{a_{\rm refl}^{3/2}}.$$

#### 2.2 Combining Direct Unscattered Rays and Arbitrary Spin–Funnel Misalignment

Let the central emitter have pointwise peaking cap $a_{\rm src}^{\rm peak} = \max_{\Omega} f(\Omega)$ (normalized to $\frac{1}{4\pi}\int f\,d\Omega = 1$): e.g., $a_{\rm src}^{\rm peak} = 2$ for antipodal Lambertian polar caps $f = 2|\cos\psi|$ or maximal dipole $1+\sin\theta\cos\varphi$, and $a_{\rm src}^{\rm peak} = 4$ for narrower north–south symmetric two-pole beams (such as $f = 4|\cos\psi|^3$, which satisfies $f(\hat{n}) = f(-\hat{n})$ and $\frac{1}{4\pi}\int f\,d\Omega = 1$) or an aligned single-hemisphere Lambertian spot.

1. **Aligned rotator ($\chi = 0$), direct + reflected:** For total phase-averaged amplification $a = a_{\rm dir} + a_{\rm refl}$:
   - *Sinusoidal direct beam* ($0 \le a_{\rm dir}(\phi) \le a_{\rm src}^{\rm peak}$, phase average $\frac{1}{2}a_{\rm src}^{\rm peak}$): $\mathrm{PF}_{\rm sin}^{\rm tot} \le \frac{\frac{1}{2}a_{\rm src}^{\rm peak} + a_{\rm refl}\mathrm{PF}_{\rm refl}^{\max}(a_{\rm refl})}{a}$ with $a_{\rm refl} = a - \frac{1}{2}a_{\rm src}^{\rm peak}$.
   - *Arbitrary-waveform unconditional peak-to-peak bound:* $\mathrm{PF}_{\rm pp}^{\rm tot} \le \frac{\frac{1}{2}a_{\rm src}^{\rm peak} + (a - a_{\rm src}^{\rm peak})\mathrm{PF}_{\rm refl}^{\max}(a - a_{\rm src}^{\rm peak})}{a - \frac{1}{2}a_{\rm src}^{\rm peak}}$ for $a > a_{\rm src}^{\rm peak} + 2$.
2. **Arbitrary spin–funnel misalignment ($\chi \in [0, \pi/2]$) wall-venting bound:** For any **north–south symmetric** emitter ($f(\hat{n}) = f(-\hat{n}) \le a_{\rm src}^{\rm peak}$), the total power emitted into the upper hemisphere is identically $\frac{1}{2}$ at every spin phase $\phi$. Thus the wall-impacting power is $W_0^{\rm upper}(\phi) = \frac{1}{2} - f_{\rm dir}^{\rm upper}(\phi)$, with $0 \le f_{\rm dir}^{\rm upper}(\phi) \le \frac{1}{2}(1 - \cos\theta_f)\,a_{\rm src}^{\rm peak}$, giving
   $$\mathrm{PF}_{\rm vent} \le \frac{(1-\cos\theta_f)\,a_{\rm src}^{\rm peak}}{2 - (1-\cos\theta_f)\,a_{\rm src}^{\rm peak}}, \qquad 1 - \cos\theta_f \le \frac{2/a_{r0}}{1 + \sqrt{1 - 2/a_{r0}}}.$$
   Combining direct flux, $m=1$ reflected flux, and $m=0$ wall-venting gives $F_{\max} \le a_{\rm src}^{\rm peak} + a_{r0}(1 + \mathrm{PF}_{\rm refl}^{\max}(a_{r0}))$ and $F_{\min} \ge a_{r0}[1 - (1-\cos\theta_f)a_{\rm src}^{\rm peak}](1 - \mathrm{PF}_{\rm refl}^{\max}(a_{r0}))$, yielding $\mathrm{PF}_{\rm pp}^{\rm mis,tot} \le \frac{F_{\max}-F_{\min}}{F_{\max}+F_{\min}}$ (note that because $a_{r0}(1-\cos\theta_f) \approx 1$, the midpoint $\frac{1}{2}(F_{\max} + F_{\min})$ equals $a_{r0}$ to within $0.3\%$ for $a_{r0} \ge 10$).
3. **Asymmetric single-pole emitters & finite light-travel time:** If a pulsar breaks north–south symmetry ($f(\hat{n}) \neq f(-\hat{n})$, e.g., a single unobscured hemisphere spot with $\chi > 0$), $W_0^{\rm upper}(\phi)$ can modulate beyond the symmetric venting bound, but reflected $m=0$ pulsations are damped by the residence-time transfer function $|\mathcal{H}_0(\xi_H)| = |\langle \exp(i \xi_H L_{\rm path}/H)\rangle|$, where $\xi_H = \Omega_{\rm spin} H / c = \frac{2\pi H}{c P}$. In wind funnels with $H \sim 5\times 10^8\text{--}10^9\ \mathrm{cm}$ and fast PULX periods ($P = 0.42\text{--}1.37\ \mathrm{s} \implies \xi_H \sim 0.2\text{--}1$), our 3D Monte Carlo yields $\sigma(t)/H = 1.71\text{--}15.87$ at $H/R_{\rm in} = 100$ ($\theta_f = 10^\circ \to 1^\circ$), giving $|\mathcal{H}_0(1)| = 0.585 \to 0.043$.

---

### 3. Finite-Albedo, Static-Wall Compton-Recoil Asymptotics, and Moving-Outflow / Klein-Nishina Transfer (Theorem 3)

#### 3.1 Constant-Albedo Ceiling

Maximizing $a_{\rm refl}(0;\theta_f,\omega) = \frac{2\omega x}{1 - \omega + \omega x^3}$ over $x = \sin\theta_f \in (0, 1]$ gives $x_{\rm opt} = \left(\frac{1-\omega}{2\omega}\right)^{1/3}$ and exact global maximum
$$a_{\rm refl}^{\max}(\omega) = \frac{2^{5/3}}{3}\!\left(\frac{\omega}{1-\omega}\right)^{2/3} \approx 1.058267\!\left(\frac{\omega}{1-\omega}\right)^{2/3}.$$

#### 3.2 Warm-Wall Kompaneets Single-Scatter Compton Ceiling (Static Wall, $n_{\rm sub} = 1$)

For hard X-ray photons ($E > 4 kT_e$) scattering on static thermal electrons of temperature $T_e$, $\frac{dE}{dN} = \frac{E}{m_e c^2}(4kT_e - E)$ integrates to the scatter budget
$$N_C(E_0 \to E; T_e) = \frac{m_e c^2}{4 kT_e}\ln\!\left(\frac{1 - 4kT_e/E_0}{1 - 4kT_e/E}\right) \xrightarrow{T_e \to 0} m_e c^2\!\left(\frac{1}{E} - \frac{1}{E_0}\right).$$
Expanding $a_{\rm refl}(0;\theta_f,z) = 2\sin\theta_f\sum_{n=1}^{\infty} z^n(1-\sin^3\theta_f)^{n-1}$ gives $a_{\rm refl}^{(\le N_C)}(0;\theta_f) = \frac{2}{\sin^2\theta_f}[1 - (1 - \sin^3\theta_f)^{N_C}]$. Setting $u = N_C\sin^3\theta_f$ ($N_C \gg 1$) gives $\max_{\theta_f} a_{\rm refl}^{(\le N_C)} \simeq C_{\rm 1sc}\,N_C^{2/3}$, with $u_* = 0.76268856$ ($e^{u_*} = 1 + \frac{3}{2}u_*$) and $C_{\rm 1sc} = \frac{2(1 - e^{-u_*})}{u_*^{2/3}} = 1.27841610$.

#### 3.3 Static Semi-Infinite Thomson Wall (Chandrasekhar $H$-Function) vs. Moving Outflows and Klein-Nishina Transport

To collimate X-rays, an ionized wind wall must be optically thick ($\tau_{\rm wall} \gg 1$), so each reflection executes a subsurface electron-scattering random walk. For a **static** plane-parallel semi-infinite scattering wall with single-scatter survival probability $\varpi = e^{-s}$, Chandrasekhar's (1960) hemispherical albedo $\bar{A}(\varpi) = 1 - 2\sqrt{1-\varpi}\int_0^1 \mu H(\mu;\varpi)\,d\mu$ (with exact conservative moment $\alpha_1 = \int_0^1 \mu H(\mu;1)\,d\mu = \frac{2}{\sqrt{3}}$) obeys the small-$s$ Laplace expansion $\bar{A}(e^{-s}) \simeq 1 - \frac{4}{\sqrt{3}}\sqrt{s}$. Substituting $\omega = \bar{A}(e^{-s})$ into the conical generating function gives
$$\hat{a}_{\rm refl,Th}(0; s) \simeq \frac{2}{\sin^2\theta_f}\cdot\frac{\lambda}{\sqrt{s} + \lambda}, \qquad \lambda \equiv \frac{\sqrt{3}}{4}\sin^3\theta_f.$$
Laplace inversion of $\frac{\lambda}{s(\sqrt{s}+\lambda)}$ yields the static-wall asymptotic cumulative amplification for $N_{\rm tot} \le N_C$:
$$a_{\rm refl,Th}^{(\le N_C)}(0;\theta_f) \simeq \frac{2}{\sin^2\theta_f}\!\left[1 - \mathrm{erfcx}\!\left(\frac{\sqrt{3}}{4}\sin^3\theta_f\sqrt{N_C}\right)\right] \le C_{\rm Th}\,N_C^{1/3}, \qquad C_{\rm Th} = 0.69833717$$
(attained at $y_* = 0.50073293$). For $E > 10\ \mathrm{keV}$ and $kT_e \le 0.3\ \mathrm{keV}$, this static-wall asymptotic formula gives $2.06\text{--}2.65$ ($E_0 = 20\ \mathrm{keV}$ to $\infty$; at $kT_e = 0$: $2.06, 2.41, 2.55, 2.59$ for $E_0 = 20, 50, 200, \infty\ \mathrm{keV}$).

**Scope, moving-outflow enhancement, Klein-Nishina penetration-trapping, and energy-flux vs. photon-number amplification.**
1. **Relativistic wall outflows ($\beta_w > 0$):** Because the analytic formula assumes a static wall ($\beta_w = 0$), small-$s$ isotropic diffusion, and mean Kompaneets recoil, it is **not** a universal bound when the funnel wall flows outward at relativistic speeds $\beta_w = v_w/c \sim 0.2\text{--}0.3$ (Pinto et al. 2016; Kitaki et al. 2021). In the comoving wall frame, outward-moving incident photons are redshifted ($E' = \gamma_w(1 - \beta_w v_{\rm tr})E < E$, reducing recoil per scatter), while exiting photons directed toward the mouth are Lorentz-aberrated toward the funnel axis and Doppler-boosted back up ($E_{\rm out} = \gamma_w(1 + \beta_w k'_{\rm tr})E'$). Our converged 150k-photon 3D Thomson-wall Monte Carlo across $(E_0, \beta_w, \theta_f) \in \{20, 50, 200\}\,\mathrm{keV} \times \{0, 0.2, 0.3\} \times [15^\circ, 45^\circ]$ (Section 4B) confirms that static-wall MC ($\beta_w = 0$) stays strictly below the static asymptotic formula at every energy ($1.83 < 2.06$, $2.19 < 2.41$, $2.35 < 2.55$), whereas moving outflows shift the peak inward to $\theta_f \approx 20^\circ\text{--}25^\circ$ and raise Thomson-wall $>10\ \mathrm{keV}$ photon-number reflection monotonically with both $E_0$ and $\beta_w$: $2.28\text{--}3.24$ ($0.2c$) and $2.75\text{--}3.93$ ($0.3c$; isotropic $2.54\text{--}3.98$).
2. **Exact Klein-Nishina cross-section & penetration-trapping:** At $E_0 = 200\ \mathrm{keV}$ ($x_0 = E_0/m_e c^2 = 0.3914$), the total Klein-Nishina cross-section falls to $\sigma_{\rm KN}/\sigma_T = 0.6110$ and the differential cross-section $d\sigma_{\rm KN}/d\mu \propto r^2(r + r^{-1} - 1 + \mu^2)$ ($r = [1 + x(1-\mu)]^{-1}$) becomes forward-peaked. In a semi-infinite wall of Thomson depth coordinate $\tau_T$, a $200\ \mathrm{keV}$ photon penetrates $\sim 1/0.611 = 1.64\times$ deeper on its initial inward steps, scatters predominantly forward into deeper layers, and then faces rising opacity $\sigma_{\rm KN}(E') \to \sigma_T$ as it cools—requiring more subsurface scatters to re-emerge. Consequently, exact KN reduces $E_0 = 200\ \mathrm{keV}$ reflection by $13\%$ relative to the Thomson-wall approximation ($3.24 \to 2.83$ at $0.2c$; $3.93 \to 3.43$ at $0.3c$).
3. **Energy-flux ($a_{\rm lum}$) vs. photon-number ($a_{\rm num}$) amplification:** Each Compton scatter deposits energy $\Delta E \sim E^2/m_e c^2$ into wall electrons. While a $200\ \mathrm{keV}$ photon cooling to $30\ \mathrm{keV}$ still counts as $1$ photon in $a_{\rm num}(E > 10\ \mathrm{keV})$, it carries only $15\%$ of its injected energy. Thus the energy-weighted luminosity amplification $a_{\rm lum}(>10\ \mathrm{keV}) = \frac{\sum_{\rm face, E\ge 10} E_{\rm esc}}{(\sum E_{\rm init})\Delta\mu}$ peaks near $E_0 = 20\ \mathrm{keV}$ ($2.33$ at $0.3c$) and drops to $1.09$ ($0.97$ in KN) at $E_0 = 200\ \mathrm{keV}$; realistic ULX/HLX continua injected above $10\ \mathrm{keV}$ (Walton et al. 2018 cutoff power-law; $\Gamma = 2$ hard power-law) yield $a_{\rm lum} = 1.82\text{--}2.05$ ($1 + a_{\rm lum} \le 3.05$) at $0.3c$. Using the full Thomson photon-number envelope $1 + a_{\rm num} = 3.28\text{--}4.93$ in Section 5D is therefore a deliberately conservative upper envelope on $>10\ \mathrm{keV}$ energy luminosity.
4. **Energy-band dependence:** At lower energy cuts ($E > 5, 3, 2\ \mathrm{keV}$), $N_C$ grows as $E^{-1}$, raising static $a_{\rm Th}$ to $2.97\text{--}4.43$ (and $\beta_w = 0.2$ MC above $5\ \mathrm{keV}$ to $3.63$). Hence applying any $>10\ \mathrm{keV}$ factor to broadband/bolometric HLX luminosities is strictly a model-dependent estimate.

---

### 4. Binary Orbital Decay Formula for M82 X-2

From orbital angular momentum $J = M_1 M_2\left[\frac{G^2 P_{\rm orb}}{2\pi(M_1+M_2)}\right]^{1/3}$, let the donor lose mass at $\dot{M}_{\rm tr} = -\dot{M}_2 > 0$, with fraction $\beta \in [0, 1]$ accreted by the NS ($\dot{M}_1 = \beta\dot{M}_{\rm tr}$) and $1 - \beta$ ejected isotropically from the NS carrying specific orbital angular momentum $j_1 = \left(\frac{M_2}{M_1+M_2}\right)^2 a^2\Omega_{\rm orb}$, so $\frac{\dot{J}}{J} = -(1-\beta)\frac{\dot{M}_{\rm tr}}{M_2}\frac{q^2}{1+q}$ ($q \equiv M_2/M_1$). Substituting into $\frac{\dot{J}}{J} = \frac{\dot{M}_1}{M_1} + \frac{\dot{M}_2}{M_2} - \frac{1}{3}\frac{\dot{M}_1+\dot{M}_2}{M_1+M_2} + \frac{1}{3}\frac{\dot{P}_{\rm orb}}{P_{\rm orb}}$ yields
$$\frac{\dot{P}_{\rm orb}}{P_{\rm orb}} = 3\frac{\dot{M}_{\rm tr}}{M_2}\!\left[1 - \frac{q\left(\beta + q + \frac{1-\beta}{3}\right)}{1+q}\right].$$
For M82 X-2 ($P_{\rm orb} = 2.532948\ \mathrm{d}$, $\dot{P}_{\rm orb} = -5.69\times 10^{-8}\ \mathrm{s\,s^{-1}} \implies \dot{P}_{\rm orb}/P_{\rm orb} = -8.205\times 10^{-6}\ \mathrm{yr}^{-1}$ from Bachetti et al. 2022, $M_1 = 1.4\,M_\odot$, $M_2 = 5.2\text{--}10\,M_\odot$, $\dot{M}_{\rm Edd} = 2.0\times 10^{-8}\,M_\odot\,\mathrm{yr}^{-1}$), this gives $\dot{m}_0 = 222.6\text{--}262.0$ ($\beta = 1$) and $246.0\text{--}324.8$ ($\beta = 0$). Under King's $b = 73/\dot{m}_0^2$, such $\dot{m}_0$ would imply $a = 678.9\text{--}1445.5$, $L_{\rm app} = 0.78\text{--}1.77\times 10^{42}\ \mathrm{erg\,s^{-1}}$, and $\mathrm{PF}_{\rm refl} \le 0.012\%$, contradicting M82 X-2's observed $L_X \sim 10^{40}\ \mathrm{erg\,s^{-1}}$ and $\mathrm{PF} \approx 8\text{--}23\%$ if $\dot{P}_{\rm orb}$ is secular (note that King & Lasota 2021, `arXiv:2112.03779`, caution that 7 yr orbital timing in interacting binaries can contain short-term period noise rather than secular mass transfer).

## Verification

`verify.py` (Python 3 with `numpy` 2.2.6 and `scipy` 1.15.3 only, fixed RNG seeds, no network, runtime `201.33 s`) verifies every analytical identity, eigenvalue, cylinder diffusion constant, antiderivative-subtracted deterministic Fredholm truncated-bicone curve (unit and finite albedo, $0^\circ \to 30^\circ$, with grid-convergence check $N = 200 \to 400$), Chandrasekhar $H$-function moment, static-wall Compton asymptotics, Klein-Nishina cross-section quadrature, converged 150k-photon 3D Thomson & Klein-Nishina subsurface MC across the full $(E_0 = 20, 50, 200\ \mathrm{keV}) \times (\beta_w = 0, 0.2, 0.3) \times (\theta_f = 15^\circ\text{--}45^\circ)$ grid (horizontal & isotropic injection, photon-number & energy-flux metrics, realistic ULX/HLX continua, and finite single-scatter absorption), bin-resolution convergence of 200k-photon finite-bicone 3D MC ($200, 2000, 5000$ bins vs. deterministic Fredholm), complete PULX catalog exclusion audit across all assumption tiers and published $a_{\rm KL}$ benchmarks, M82 X-2 orbital decay consistency, and revised model-dependent HLX luminosity sensitivity tables.

Verbatim output of `python3 verify.py`:

```text
================================================================================
SECTION 1: EXACT AZIMUTHAL KERNELS, CONE-TO-CYLINDER REDUCTION & EIGENVALUES
================================================================================
Closed-form K0_cyl(s)>0, K1_cyl(s)<0 verified vs quadrature: max_err = 2.22e-16
Exact elementary antiderivatives F0_cyl, F1_cyl verified:    max_err = 9.10e-15
  Cylinder eigenvalue m=0: numerical=+1.000000000000, exact -1/(4m^2-1)=+1.000000000000
  Cylinder eigenvalue m=1: numerical=-0.333333333334, exact -1/(4m^2-1)=-0.333333333333
  Cylinder eigenvalue m=2: numerical=-0.066666666667, exact -1/(4m^2-1)=-0.066666666667
  Cylinder eigenvalue m=3: numerical=-0.028571428572, exact -1/(4m^2-1)=-0.028571428571
  Cylinder eigenvalue m=4: numerical=-0.015873015873, exact -1/(4m^2-1)=-0.015873015873
  Cylinder second moment int s^2 K0_cyl(s) ds = 2.666666666667 (exact 8/3 = 2.666666666667, D = 4/3)
Cone-to-cylinder reduction identity verified:                max_err = 2.11e-14
Cone lam1 minimum = -0.3401897436 at th = 16.322320 deg
Cone lam1 crosses -1/3 at th = 25.0595 deg (a_inf = 11.1482)

Cone exact re-interception lam0 = 1 - sin^3(th), lam1, and radial log-drift:
  th= 5.0 deg: a_inf=263.29, lam0=0.9993379542 (err=4.4e-16), lam1=-0.33492380, mu_xi=0.019174, <N>=1510.47, <ln(r_esc/r_in)>= 28.96 (r_esc/r_in~3.78e+12)
  th=10.0 deg: a_inf= 66.33, lam0=0.9947638667 (err=4.4e-16), lam1=-0.33797585, mu_xi=0.071197, <N>= 190.98, <ln(r_esc/r_in)>= 13.60 (r_esc/r_in~8.04e+05)
  th=15.0 deg: a_inf= 29.86, lam0=0.9826624115 (err=1.1e-16), lam1=-0.34007014, mu_xi=0.146123, <N>=  57.68, <ln(r_esc/r_in)>=  8.43 (r_esc/r_in~4.57e+03)
  th=20.0 deg: a_inf= 17.10, lam0=0.9599912435 (err=4.4e-16), lam1=-0.33910892, mu_xi=0.232654, <N>=  24.99, <ln(r_esc/r_in)>=  5.82 (r_esc/r_in~3.35e+02)
  th=30.0 deg: a_inf=  8.00, lam0=0.8750000000 (err=0.0e+00), lam1=-0.32191870, mu_xi=0.395494, <N>=   8.00, <ln(r_esc/r_in)>=  3.16 (r_esc/r_in~2.37e+01)
  th=45.0 deg: a_inf=  4.00, lam0=0.6464466094 (err=4.4e-16), lam1=-0.24992032, mu_xi=0.488036, <N>=   2.83, <ln(r_esc/r_in)>=  1.38 (r_esc/r_in~3.98e+00)
  th=60.0 deg: a_inf=  2.67, lam0=0.3504809472 (err=0.0e+00), lam1=-0.14000959, mu_xi=0.346782, <N>=   1.54, <ln(r_esc/r_in)>=  0.53 (r_esc/r_in~1.71e+00)

================================================================================
SECTION 2: CYLINDER DIFFUSION & EXACT FREDHOLM TRUNCATED BICONES (0 TO 30 DEG)
================================================================================
Exact analytical cylinder peak: alpha* = h*tan(i_pk) = 1.21661761, c0 = a_pk/h -> 0.41449051

2A. Cylinder limit (theta_f = 0 deg) scaling vs King (2009) quadratic 2*h^2:
  h=  2.0: E=0.99992, a_pk=  3.05 (King 2h^2=       8), a_rpk/h=1.02712, alpha*=1.0423, maxPF_dip=0.1328, Hid(<5%,<10%)=(29.7%,66.2%)
  h=  5.0: E=1.00008, a_pk=  4.55 (King 2h^2=      50), a_rpk/h=0.72844, alpha*=1.1886, maxPF_dip=0.0374, Hid(<5%,<10%)=(100.0%,100.0%)
  h= 10.0: E=1.00003, a_pk=  6.70 (King 2h^2=     200), a_rpk/h=0.59107, alpha*=1.2127, maxPF_dip=0.0121, Hid(<5%,<10%)=(100.0%,100.0%)
  h= 20.0: E=0.99999, a_pk= 10.79 (King 2h^2=     800), a_rpk/h=0.51175, alpha*=1.2206, maxPF_dip=0.0035, Hid(<5%,<10%)=(100.0%,100.0%)
  h= 30.0: E=0.99999, a_pk= 14.88 (King 2h^2=    1800), a_rpk/h=0.48278, alpha*=1.2186, maxPF_dip=0.0017, Hid(<5%,<10%)=(100.0%,100.0%)
  h= 50.0: E=1.00000, a_pk= 22.89 (King 2h^2=    5000), a_rpk/h=0.45789, alpha*=1.2289, maxPF_dip=0.0006, Hid(<5%,<10%)=(100.0%,100.0%)
  h=100.0: E=1.00003, a_pk= 43.71 (King 2h^2=   20000), a_rpk/h=0.43711, alpha*=1.2211, maxPF_dip=0.0002, Hid(<5%,<10%)=(100.0%,100.0%)
  h=240.0: E=1.00002, a_pk=100.61 (King 2h^2=  115200), a_rpk/h=0.41921, alpha*=1.2429, maxPF_dip=0.0000, Hid(<5%,<10%)=(100.0%,100.0%)
  Verified cylinder linear slope (h=50->100): 0.41633 vs exact c0 = 0.41449

2B. Unit-albedo truncated bicones R(z) = 1 + |z|tan(th) (exact continuum Fredholm, N=300):
  --- H/R_in = 10 ---
    th= 0.00d (Rout/Rin= 1.00): E=1.00002, <N>=  54.7, a_pk= 6.70 (@i= 5.70d), a(0)= 1.00, maxPF=0.0121, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 1.00d (Rout/Rin= 1.17): E=1.00003, <N>=  42.4, a_pk= 6.54 (@i= 6.69d), a(0)= 2.48, maxPF=0.0144, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 5.00d (Rout/Rin= 1.87): E=0.99995, <N>=  20.4, a_pk= 5.90 (@i=10.58d), a(0)= 4.55, maxPF=0.0246, Hid(<5%,<10%)=(100.0%,100.0%)
    th=10.00d (Rout/Rin= 2.76): E=1.00009, <N>=  11.1, a_pk= 5.23 (@i=15.44d), a(0)= 4.87, maxPF=0.0399, Hid(<5%,<10%)=(100.0%,100.0%)
    th=20.00d (Rout/Rin= 4.64): E=0.99977, <N>=   5.0, a_pk= 4.40 (@i= 0.00d), a(0)= 4.40, maxPF=0.0800, Hid(<5%,<10%)=(73.8%,100.0%)
    th=30.00d (Rout/Rin= 6.77): E=0.99967, <N>=   2.8, a_pk= 3.76 (@i= 0.00d), a(0)= 3.76, maxPF=0.1357, Hid(<5%,<10%)=(29.9%,85.4%)
  --- H/R_in = 30 ---
    th= 0.00d (Rout/Rin= 1.00): E=1.00001, <N>= 396.3, a_pk=14.88 (@i= 1.91d), a(0)= 1.01, maxPF=0.0017, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 1.00d (Rout/Rin= 1.52): E=1.00001, <N>= 200.7, a_pk=13.57 (@i= 2.91d), a(0)= 8.01, maxPF=0.0027, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 5.00d (Rout/Rin= 3.62): E=1.00000, <N>=  50.7, a_pk=10.27 (@i= 6.87d), a(0)= 9.83, maxPF=0.0081, Hid(<5%,<10%)=(100.0%,100.0%)
    th=10.00d (Rout/Rin= 6.29): E=1.00009, <N>=  21.1, a_pk= 8.32 (@i= 0.00d), a(0)= 8.32, maxPF=0.0179, Hid(<5%,<10%)=(100.0%,100.0%)
    th=20.00d (Rout/Rin=11.92): E=0.99995, <N>=   7.5, a_pk= 6.10 (@i= 0.00d), a(0)= 6.10, maxPF=0.0478, Hid(<5%,<10%)=(100.0%,100.0%)
    th=30.00d (Rout/Rin=18.32): E=1.00022, <N>=   3.7, a_pk= 4.66 (@i= 0.00d), a(0)= 4.66, maxPF=0.0942, Hid(<5%,<10%)=(55.5%,100.0%)
  --- H/R_in = 100 ---
    th= 0.00d (Rout/Rin= 1.00): E=1.00001, <N>=3963.2, a_pk=43.67 (@i= 0.70d), a(0)= 1.12, maxPF=0.0002, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 0.25d (Rout/Rin= 1.44): E=1.00002, <N>=2185.2, a_pk=39.15 (@i= 0.94d), a(0)=20.07, maxPF=0.0003, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 0.50d (Rout/Rin= 1.87): E=1.00000, <N>=1420.6, a_pk=35.76 (@i= 1.06d), a(0)=25.79, maxPF=0.0003, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 1.00d (Rout/Rin= 2.75): E=1.00002, <N>= 765.8, a_pk=31.37 (@i= 1.57d), a(0)=27.73, maxPF=0.0006, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 2.00d (Rout/Rin= 4.49): E=0.99999, <N>= 346.1, a_pk=25.69 (@i= 2.55d), a(0)=25.16, maxPF=0.0011, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 3.00d (Rout/Rin= 6.24): E=1.00000, <N>= 203.2, a_pk=22.27 (@i= 0.00d), a(0)=22.27, maxPF=0.0019, Hid(<5%,<10%)=(100.0%,100.0%)
    th= 5.00d (Rout/Rin= 9.75): E=0.99999, <N>=  98.1, a_pk=18.11 (@i= 0.00d), a(0)=18.11, maxPF=0.0037, Hid(<5%,<10%)=(100.0%,100.0%)
    th=10.00d (Rout/Rin=18.63): E=0.99999, <N>=  33.4, a_pk=12.59 (@i= 0.00d), a(0)=12.59, maxPF=0.0105, Hid(<5%,<10%)=(100.0%,100.0%)
    th=15.00d (Rout/Rin=27.79): E=0.99996, <N>=  16.8, a_pk= 9.71 (@i= 0.00d), a(0)= 9.71, maxPF=0.0205, Hid(<5%,<10%)=(100.0%,100.0%)
    th=20.00d (Rout/Rin=37.40): E=0.99985, <N>=  10.0, a_pk= 7.84 (@i= 0.00d), a(0)= 7.84, maxPF=0.0341, Hid(<5%,<10%)=(100.0%,100.0%)
    th=30.00d (Rout/Rin=58.74): E=1.00019, <N>=   4.5, a_pk= 5.47 (@i= 0.00d), a(0)= 5.47, maxPF=0.0745, Hid(<5%,<10%)=(83.3%,100.0%)
  Grid convergence (th=1 deg, H=100): N=200 a_pk=31.30 vs N=400 a_pk=31.40

2C. Finite-albedo collapse of narrow near-cylinders at H/R_in = 100 (Fredholm, N=250):
  th= 0.0d: w=1.00:43.61 | w=0.99: 2.07 | w=0.98: 1.53 | w=0.95: 1.21 | w=0.90: 1.10
  th= 0.5d: w=1.00:35.71 | w=0.99: 3.36 | w=0.98: 2.17 | w=0.95: 1.45 | w=0.90: 1.21
  th= 1.0d: w=1.00:31.35 | w=0.99: 4.72 | w=0.98: 2.86 | w=0.95: 1.71 | w=0.90: 1.33
  th= 2.0d: w=1.00:25.68 | w=0.99: 7.19 | w=0.98: 4.32 | w=0.95: 2.32 | w=0.90: 1.63
  th= 5.0d: w=1.00:18.10 | w=0.99:10.78 | w=0.98: 7.59 | w=0.95: 4.11 | w=0.90: 2.54
  th=10.0d: w=1.00:12.59 | w=0.99:10.26 | w=0.98: 8.62 | w=0.95: 5.76 | w=0.90: 3.73
  th=15.0d: w=1.00: 9.71 | w=0.99: 8.69 | w=0.98: 7.85 | w=0.95: 6.03 | w=0.90: 4.32
  th=20.0d: w=1.00: 7.84 | w=0.99: 7.31 | w=0.98: 6.84 | w=0.95: 5.71 | w=0.90: 4.43
  th=30.0d: w=1.00: 5.47 | w=0.99: 5.28 | w=0.98: 5.10 | w=0.95: 4.62 | w=0.90: 3.97

================================================================================
SECTION 3: CHANDRASEKHAR H-FUNCTION & STATIC-WALL COMPTON-RECOIL ASYMPTOTICS
================================================================================
Chandrasekhar H(mu;1): alpha_0 = 2.00000000000000, alpha_1 = 1.15470053837925 (exact 2/sqrt(3), err=2.00e-15)
Hemispherical albedo slope at 1-varpi=1e-8: 2.30911693 (exact 4/sqrt(3) = 2.30940108)
  Constant albedo omega=0.99: exact max a_refl = 22.6474 at th_opt =  9.88 deg
  Constant albedo omega=0.98: exact max a_refl = 14.1707 at th_opt = 12.53 deg
  Constant albedo omega=0.95: exact max a_refl =  7.5353 at th_opt = 17.30 deg
  Constant albedo omega=0.90: exact max a_refl =  4.5789 at th_opt = 22.43 deg
Single-scatter ceiling constant (static wall):       u* = 0.76268856, C_1sc = 1.27841610
Semi-infinite Thomson asymptotic constant (static):  y* = 0.50073293, C_Th  = 0.69833717

Static-wall Kompaneets Compton asymptotics (E > 10 keV):
  E0=inf -> E>10 keV: kTe=0.0:(N=51.1, a_Th=2.59, a_1sc=17.60) | kTe=0.3:(N=54.4, a_Th=2.65, a_1sc=18.36) | kTe=1.0:(N=65.3, a_Th=2.81, a_1sc=20.72)
  E0=200 -> E>10 keV: kTe=0.0:(N=48.5, a_Th=2.55, a_1sc=17.01) | kTe=0.3:(N=51.9, a_Th=2.60, a_1sc=17.78) | kTe=1.0:(N=62.7, a_Th=2.77, a_1sc=20.17)
  E0= 50 -> E>10 keV: kTe=0.0:(N=40.9, a_Th=2.41, a_1sc=15.17) | kTe=0.3:(N=44.1, a_Th=2.47, a_1sc=15.96) | kTe=1.0:(N=54.6, a_Th=2.65, a_1sc=18.40)
  E0= 30 -> E>10 keV: kTe=0.0:(N=34.1, a_Th=2.26, a_1sc=13.43) | kTe=0.3:(N=37.1, a_Th=2.33, a_1sc=14.21) | kTe=1.0:(N=47.0, a_Th=2.52, a_1sc=16.64)
  E0= 20 -> E>10 keV: kTe=0.0:(N=25.5, a_Th=2.06, a_1sc=11.09) | kTe=0.3:(N=28.1, a_Th=2.12, a_1sc=11.81) | kTe=1.0:(N=36.8, a_Th=2.32, a_1sc=14.13)

Energy-band dependence of static-wall Thomson asymptotics (kTe=0.0):
  E>10.0 keV: E0=20 (N= 25.5, a_Th=2.06) | E0=inf (N= 51.1, a_Th=2.59)
  E> 5.0 keV: E0=20 (N= 76.6, a_Th=2.97) | E0=inf (N=102.2, a_Th=3.26)
  E> 3.0 keV: E0=20 (N=144.8, a_Th=3.67) | E0=inf (N=170.3, a_Th=3.87)
  E> 2.0 keV: E0=20 (N=229.9, a_Th=4.28) | E0=inf (N=255.5, a_Th=4.43)

Exact Klein-Nishina sigma_KN(E)/sigma_T verified vs quadrature: max_err = 2.22e-12
  sigma_KN/sigma_T at E = (20, 50, 200) keV: (0.9290, 0.8441, 0.6110)

================================================================================
SECTION 4: INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (FIXED SEEDS)
================================================================================
4A. Infinite Lambertian cone MC (150k photons) vs exact analytical Theorem 1 & 2:
  th=30.0 deg: <N> MC=  8.01 (Ana=  8.00) | a(0) MC= 7.92 (Ana= 8.00) | PF_rim MC=-0.1046 (Ana=-0.0916)
  th=20.0 deg: <N> MC= 25.02 (Ana= 24.99) | a(0) MC=17.31 (Ana=17.10) | PF_rim MC=-0.0174 (Ana=-0.0291)
  th=15.0 deg: <N> MC= 57.75 (Ana= 57.68) | a(0) MC=29.81 (Ana=29.86) | PF_rim MC=-0.0073 (Ana=-0.0126)

4B. Extended 3D Semi-Infinite Thomson/Rayleigh + Klein-Nishina + Cold Compton Recoil MC:
    150k photons, r_ratio=100, E_floor=4 keV; reporting BOTH photon-number (a_num) & energy-flux (a_lum) >10 keV:

  4B(i) Monoenergetic E0 =  20 -> E > 10 keV (Thomson wall, horizontal; static-wall Ana_max = 2.06):
    th=15.0d: Ana_stat=1.24 | b=0.0:1.07+/-0.05(L=0.79) | b=0.2:1.80+/-0.06(L=1.46) [E>5:3.07] | b=0.3:2.36+/-0.07(L=2.03)
    th=20.0d: Ana_stat=1.57 | b=0.0:1.36+/-0.04(L=1.01) | b=0.2:2.11+/-0.05(L=1.68) [E>5:3.55] | b=0.3:2.74+/-0.06(L=2.33)
    th=25.0d: Ana_stat=1.82 | b=0.0:1.60+/-0.03(L=1.19) | b=0.2:2.28+/-0.04(L=1.81) [E>5:3.63] | b=0.3:2.75+/-0.04(L=2.30)
    th=30.0d: Ana_stat=1.97 | b=0.0:1.72+/-0.03(L=1.29) | b=0.2:2.20+/-0.03(L=1.73) [E>5:3.48] | b=0.3:2.70+/-0.04(L=2.23)
    th=35.0d: Ana_stat=2.05 | b=0.0:1.81+/-0.03(L=1.37) | b=0.2:2.23+/-0.03(L=1.74) [E>5:3.34] | b=0.3:2.50+/-0.03(L=2.03)
    th=40.0d: Ana_stat=2.05 | b=0.0:1.83+/-0.02(L=1.40) | b=0.2:2.10+/-0.02(L=1.63) [E>5:3.06] | b=0.3:2.33+/-0.03(L=1.86)
    th=45.0d: Ana_stat=2.01 | b=0.0:1.83+/-0.02(L=1.42) | b=0.2:1.99+/-0.02(L=1.54) [E>5:2.83] | b=0.3:2.14+/-0.02(L=1.68)
    Peak a_num (E0= 20): b=0.0:1.83+/-0.02 (@45d < 2.06), b=0.2:2.28+/-0.04 (@25d), b=0.3:2.75+/-0.04 (@25d)
    Peak a_lum (E0= 20): b=0.0:1.42 (@45d), b=0.2:1.81 (@25d), b=0.3:2.33 (@20d)

  4B(i) Monoenergetic E0 =  50 -> E > 10 keV (Thomson wall, horizontal; static-wall Ana_max = 2.41):
    th=15.0d: Ana_stat=1.55 | b=0.0:1.26+/-0.05(L=0.60) | b=0.2:2.54+/-0.07(L=1.35) | b=0.3:3.24+/-0.08(L=1.88)
    th=20.0d: Ana_stat=1.94 | b=0.0:1.80+/-0.04(L=0.87) | b=0.2:2.77+/-0.06(L=1.49) | b=0.3:3.59+/-0.06(L=2.07)
    th=25.0d: Ana_stat=2.22 | b=0.0:1.99+/-0.04(L=0.99) | b=0.2:2.90+/-0.05(L=1.57) | b=0.3:3.56+/-0.05(L=2.05)
    th=30.0d: Ana_stat=2.37 | b=0.0:2.12+/-0.03(L=1.06) | b=0.2:2.92+/-0.04(L=1.58) | b=0.3:3.43+/-0.04(L=1.99)
    th=35.0d: Ana_stat=2.41 | b=0.0:2.19+/-0.03(L=1.15) | b=0.2:2.81+/-0.03(L=1.55) | b=0.3:3.26+/-0.03(L=1.88)
    th=40.0d: Ana_stat=2.36 | b=0.0:2.17+/-0.02(L=1.18) | b=0.2:2.62+/-0.03(L=1.46) | b=0.3:2.92+/-0.03(L=1.67)
    th=45.0d: Ana_stat=2.27 | b=0.0:2.06+/-0.02(L=1.16) | b=0.2:2.51+/-0.02(L=1.41) | b=0.3:2.69+/-0.02(L=1.54)
    Peak a_num (E0= 50): b=0.0:2.19+/-0.03 (@35d < 2.41), b=0.2:2.92+/-0.04 (@30d), b=0.3:3.59+/-0.06 (@20d)
    Peak a_lum (E0= 50): b=0.0:1.18 (@40d), b=0.2:1.58 (@30d), b=0.3:2.07 (@20d)

  4B(i) Monoenergetic E0 = 200 -> E > 10 keV (Thomson wall, horizontal; static-wall Ana_max = 2.55):
    th=15.0d: Ana_stat=1.68 | b=0.0:1.48+/-0.05(L=0.33) | b=0.2:2.67+/-0.07(L=0.64) | b=0.3:3.62+/-0.08(L=0.99)
    th=20.0d: Ana_stat=2.10 | b=0.0:1.88+/-0.05(L=0.44) | b=0.2:3.01+/-0.06(L=0.78) | b=0.3:3.83+/-0.07(L=1.04)
    th=25.0d: Ana_stat=2.38 | b=0.0:2.19+/-0.04(L=0.50) | b=0.2:3.24+/-0.05(L=0.84) | b=0.3:3.93+/-0.05(L=1.09)
    th=30.0d: Ana_stat=2.52 | b=0.0:2.30+/-0.03(L=0.55) | b=0.2:3.13+/-0.04(L=0.86) | b=0.3:3.73+/-0.04(L=1.08)
    th=35.0d: Ana_stat=2.54 | b=0.0:2.35+/-0.03(L=0.60) | b=0.2:3.03+/-0.03(L=0.87) | b=0.3:3.45+/-0.04(L=1.02)
    th=40.0d: Ana_stat=2.48 | b=0.0:2.27+/-0.03(L=0.60) | b=0.2:2.82+/-0.03(L=0.83) | b=0.3:3.13+/-0.03(L=0.95)
    th=45.0d: Ana_stat=2.36 | b=0.0:2.21+/-0.02(L=0.63) | b=0.2:2.65+/-0.02(L=0.80) | b=0.3:2.91+/-0.03(L=0.92)
    Peak a_num (E0=200): b=0.0:2.35+/-0.03 (@35d < 2.55), b=0.2:3.24+/-0.05 (@25d), b=0.3:3.93+/-0.05 (@25d)
    Peak a_lum (E0=200): b=0.0:0.63 (@45d), b=0.2:0.87 (@35d), b=0.3:1.09 (@25d)

  4B(ii) Isotropic central-source injection (Thomson wall, 150k photons, E0 = 20, 50, 200 keV):
    E0= 20, th=20.0d: iso(b=0)=1.47+/-0.04(L=1.13), iso(b=0.2)=2.19+/-0.05(L=1.71), iso(b=0.3)=2.54+/-0.05(L=2.02)
    E0= 20, th=25.0d: iso(b=0)=1.67+/-0.03(L=1.29), iso(b=0.2)=2.16+/-0.04(L=1.67), iso(b=0.3)=2.54+/-0.04(L=2.01)
    E0= 20, th=30.0d: iso(b=0)=1.72+/-0.03(L=1.33), iso(b=0.2)=2.03+/-0.03(L=1.58), iso(b=0.3)=2.39+/-0.03(L=1.86)
    E0= 50, th=20.0d: iso(b=0)=1.89+/-0.04(L=0.99), iso(b=0.2)=2.92+/-0.06(L=1.57), iso(b=0.3)=3.53+/-0.06(L=1.98)
    E0= 50, th=25.0d: iso(b=0)=2.06+/-0.04(L=1.10), iso(b=0.2)=2.89+/-0.04(L=1.58), iso(b=0.3)=3.41+/-0.05(L=1.90)
    E0= 50, th=30.0d: iso(b=0)=2.04+/-0.03(L=1.10), iso(b=0.2)=2.69+/-0.03(L=1.47), iso(b=0.3)=3.12+/-0.04(L=1.75)
    E0=200, th=20.0d: iso(b=0)=2.03+/-0.05(L=0.54), iso(b=0.2)=3.11+/-0.06(L=0.87), iso(b=0.3)=3.98+/-0.06(L=1.12)
    E0=200, th=25.0d: iso(b=0)=2.16+/-0.04(L=0.61), iso(b=0.2)=3.12+/-0.04(L=0.91), iso(b=0.3)=3.78+/-0.05(L=1.10)
    E0=200, th=30.0d: iso(b=0)=2.27+/-0.03(L=0.67), iso(b=0.2)=2.99+/-0.04(L=0.90), iso(b=0.3)=3.43+/-0.04(L=1.06)

  4B(iii) Exact Klein-Nishina wall vs Thomson wall (horizontal, 150k photons, th = 20, 25, 30 deg):
    E0= 20, th=20.0d: KN(b=0)=1.35+/-0.04(L=1.00), KN(b=0.2)=2.11+/-0.05(L=1.68), KN(b=0.3)=2.81+/-0.06(L=2.40)
    E0= 20, th=25.0d: KN(b=0)=1.56+/-0.03(L=1.16), KN(b=0.2)=2.22+/-0.04(L=1.76), KN(b=0.3)=2.79+/-0.04(L=2.35)
    E0= 20, th=30.0d: KN(b=0)=1.71+/-0.03(L=1.29), KN(b=0.2)=2.26+/-0.03(L=1.78), KN(b=0.3)=2.64+/-0.04(L=2.18)
    E0= 50, th=20.0d: KN(b=0)=1.65+/-0.04(L=0.81), KN(b=0.2)=2.75+/-0.06(L=1.46), KN(b=0.3)=3.43+/-0.06(L=1.98)
    E0= 50, th=25.0d: KN(b=0)=1.96+/-0.04(L=0.99), KN(b=0.2)=2.83+/-0.04(L=1.55), KN(b=0.3)=3.47+/-0.05(L=2.00)
    E0= 50, th=30.0d: KN(b=0)=2.10+/-0.03(L=1.09), KN(b=0.2)=2.85+/-0.04(L=1.57), KN(b=0.3)=3.33+/-0.04(L=1.91)
    E0=200, th=20.0d: KN(b=0)=1.67+/-0.04(L=0.38), KN(b=0.2)=2.66+/-0.05(L=0.68), KN(b=0.3)=3.31+/-0.06(L=0.91)
    E0=200, th=25.0d: KN(b=0)=1.93+/-0.04(L=0.47), KN(b=0.2)=2.70+/-0.04(L=0.73), KN(b=0.3)=3.43+/-0.05(L=0.97)
    E0=200, th=30.0d: KN(b=0)=1.97+/-0.03(L=0.50), KN(b=0.2)=2.83+/-0.04(L=0.79), KN(b=0.3)=3.26+/-0.04(L=0.96)

  4B(iv) Realistic ULX/HLX continua (th=25 deg, 150k photons) & finite wall absorption (varpi=0.95):
    ULX CPL (Gamma=0.7, Ecut=7 keV, E>=10) [thomson]: b=0.0:N=1.03+/-0.03(L=0.91) | b=0.2:N=1.62+/-0.03(L=1.52) | b=0.3:N=2.10+/-0.04(L=2.05)
    ULX CPL (Gamma=0.7, Ecut=7 keV, E>=10) [kn     ]: b=0.0:N=1.04+/-0.03(L=0.92) | b=0.2:N=1.65+/-0.03(L=1.54) | b=0.3:N=2.07+/-0.04(L=2.03)
    Hard PL (Gamma=2.0, 10-200 keV)        [thomson]: b=0.0:N=1.35+/-0.03(L=0.85) | b=0.2:N=2.06+/-0.04(L=1.41) | b=0.3:N=2.58+/-0.04(L=1.83)
    Hard PL (Gamma=2.0, 10-200 keV)        [kn     ]: b=0.0:N=1.35+/-0.03(L=0.84) | b=0.2:N=2.03+/-0.04(L=1.36) | b=0.3:N=2.56+/-0.04(L=1.82)
    Finite wall single-scatter absorption (varpi=0.95, th=25d, b=0.3, E0= 20): a_num=1.81+/-0.04, a_lum=1.62
    Finite wall single-scatter absorption (varpi=0.95, th=25d, b=0.3, E0= 50): a_num=1.95+/-0.04, a_lum=1.36
    Finite wall single-scatter absorption (varpi=0.95, th=25d, b=0.3, E0=200): a_num=2.04+/-0.04, a_lum=0.82
  4B(v) Single-scatter minimum-recoil (n_sub=1, E0=20->10 keV, 60k photons) cross-check:
    th=45.0d: 1sc_MC= 4.05+/-0.05 (Ana_1sc= 4.00)
    th=30.0d: 1sc_MC= 7.12+/-0.09 (Ana_1sc= 7.74)
    th=20.0d: 1sc_MC= 8.57+/-0.15 (Ana_1sc=11.07)
    th=15.0d: 1sc_MC= 7.98+/-0.20 (Ana_1sc=10.76)

4C. Finite truncated bicone 3D MC bin-resolution convergence & light-travel-time smearing (200k photons):
  th= 1.0d, H=100: Fredholm[a_pk=31.37, <N>=765.8] | MC[<N>=766.7; 200b=14.67, 2000b=29.41+/-0.54, 5000b=30.32+/-0.87] | sig(t)/H=15.87, |H0(1,2)|=(0.043,0.024)
  th= 2.0d, H=100: Fredholm[a_pk=25.69, <N>=346.1] | MC[<N>=346.5; 200b=16.59, 2000b=24.61+/-0.50, 5000b=26.45+/-0.81] | sig(t)/H= 8.58, |H0(1,2)|=(0.081,0.042)
  th= 5.0d, H=100: Fredholm[a_pk=18.11, <N>= 98.1] | MC[<N>= 98.2; 200b=18.03, 2000b=18.84+/-0.43, 5000b=19.25+/-0.69] | sig(t)/H= 3.49, |H0(1,2)|=(0.304,0.171)
  th=10.0d, H=100: Fredholm[a_pk=12.59, <N>= 33.4] | MC[<N>= 33.4; 200b=12.76, 2000b=13.64+/-0.37, 5000b=13.90+/-0.59] | sig(t)/H= 1.71, |H0(1,2)|=(0.585,0.404)
  th= 5.0d, H= 30: Fredholm[a_pk=10.27, <N>= 50.7] | MC[<N>= 50.6; 200b= 9.98, 2000b=10.42+/-0.32, 5000b=10.80+/-0.52] | sig(t)/H= 3.89, |H0(1,2)|=(0.245,0.123)
  th=10.0d, H= 30: Fredholm[a_pk= 8.32, <N>= 21.1] | MC[<N>= 21.1; 200b= 8.37, 2000b= 9.10+/-0.30, 5000b= 9.57+/-0.49] | sig(t)/H= 2.06, |H0(1,2)|=(0.479,0.298)
  th=20.0d, H= 30: Fredholm[a_pk= 6.10, <N>=  7.5] | MC[<N>=  7.4; 200b= 6.13, 2000b= 6.50+/-0.25, 5000b= 7.12+/-0.42] | sig(t)/H= 1.02, |H0(1,2)|=(0.754,0.576)
  th=20.0d, H= 10: Fredholm[a_pk= 4.40, <N>=  5.0] | MC[<N>=  5.0; 200b= 4.41, 2000b= 4.96+/-0.22, 5000b= 5.15+/-0.36] | sig(t)/H= 1.28, |H0(1,2)|=(0.665,0.470)
  th=30.0d, H= 10: Fredholm[a_pk= 3.76, <N>=  2.8] | MC[<N>=  2.8; 200b= 3.83, 2000b= 4.24+/-0.21, 5000b= 4.58+/-0.34] | sig(t)/H= 0.84, |H0(1,2)|=(0.809,0.645)

================================================================================
SECTION 5: PULX EXCLUSION AUDIT, M82 X-2 ORBITAL DECAY & MODEL-DEPENDENT HLXs
================================================================================
5A. Universal PF upper bounds at beaming a = 10, 20, 50, 100:
  a= 10.0: PF_refl<=6.72% | PF_sin(pk=2)<=17.10%, (pk=4)<=27.56% | PF_pp(pk=2)<=19.52%, (pk=4)<=36.08% | PF_vent(pk=2)<=11.80% | PF_mis_comb(pk=2)<=26.53%, (pk=4)<=46.28%
  a= 20.0: PF_refl<=2.37% | PF_sin(pk=2)<=7.43%, (pk=4)<=12.50% | PF_pp(pk=2)<=7.89%, (pk=4)<=14.06% | PF_vent(pk=2)<=5.41% | PF_mis_comb(pk=2)<=12.38%, (pk=4)<=22.40%
  a= 50.0: PF_refl<=0.60% | PF_sin(pk=2)<=2.61%, (pk=4)<=4.61% | PF_pp(pk=2)<=2.67%, (pk=4)<=4.82% | PF_vent(pk=2)<=2.06% | PF_mis_comb(pk=2)<=4.61%, (pk=4)<=8.62%
  a=100.0: PF_refl<=0.21% | PF_sin(pk=2)<=1.21%, (pk=4)<=2.21% | PF_pp(pk=2)<=1.23%, (pk=4)<=2.26% | PF_vent(pk=2)<=1.02% | PF_mis_comb(pk=2)<=2.22%, (pk=4)<=4.22%

5B. Complete exclusion audit for all 6 confirmed extragalactic PULXs:
    Benchmarks: a_KL (KL20/M+21 ref), KL20 (exact 1/b Table 1), KLM23 (exact 1/b Table 3).
    Flags [sin2/sin4/mc2/mc4] indicate whether a_max < a_KL (Y=excluded, N=NOT excluded):
  NGC 5907 ULX-1 (lo 10%)    (PF=10%, aKL=100, KL20=111.1, KLM23=100.0): a_max[refl= 7.71, sin2=15.56, sin4=24.47, mc2=24.34, mc4=43.32] | Excl[Y/Y/Y/Y] | L_int(mc4)>=2.31e+39, B_min(M15)=1.24e+13 G
  NGC 5907 ULX-1 (<2.5k 12%) (PF=12%, aKL=100, KL20=111.1, KLM23=100.0): a_max[refl= 6.86, sin2=13.36, sin4=20.75, mc2=20.58, mc4=36.35] | Excl[Y/Y/Y/Y] | L_int(mc4)>=2.75e+39, B_min(M15)=1.56e+13 G
  NGC 5907 ULX-1 (>7k 20%)   (PF=20%, aKL=100, KL20=111.1, KLM23=100.0): a_max[refl= 4.95, sin2= 8.83, sin4=13.17, mc2=12.92, mc4=22.28] | Excl[Y/Y/Y/Y] | L_int(mc4)>=4.49e+39, B_min(M15)=3.00e+13 G
  NGC 300 ULX-1 (lo 50%)     (PF=50%, aKL= 20, KL20= 20.0, KLM23=  7.7): a_max[refl= 2.87, sin2= 4.48, sin4= 6.19, mc2= 5.62, mc4= 9.28] | Excl[Y/Y/Y/Y] | L_int(mc4)>=5.06e+38 (L_int<2e39)
  NGC 300 ULX-1 (3-20k 72%)  (PF=72%, aKL= 20, KL20= 20.0, KLM23=  7.7): a_max[refl= 2.35, sin2= 3.57, sin4= 4.80, mc2= 3.97, mc4= 6.49] | Excl[Y/Y/Y/Y] | L_int(mc4)>=7.24e+38 (L_int<2e39)
  NGC 300 ULX-1 (hi 80%)     (PF=80%, aKL= 20, KL20= 20.0, KLM23=  7.7): a_max[refl= 2.23, sin2= 3.36, sin4= 4.50, mc2= 3.56, mc4= 5.83] | Excl[Y/Y/Y/Y] | L_int(mc4)>=8.06e+38 (L_int<2e39)
  NGC 7793 P13 (lo 20%)      (PF=20%, aKL= 20, KL20= 20.0, KLM23=  8.3): a_max[refl= 4.95, sin2= 8.83, sin4=13.17, mc2=12.92, mc4=22.28] | Excl[Y/Y/Y/N] | L_int(mc4)>=4.49e+38 (L_int<2e39)
  NGC 7793 P13 (hi 25%)      (PF=25%, aKL= 20, KL20= 20.0, KLM23=  8.3): a_max[refl= 4.31, sin2= 7.41, sin4=10.86, mc2=10.55, mc4=18.01] | Excl[Y/Y/Y/Y] | L_int(mc4)>=5.55e+38 (L_int<2e39)
  NGC 7793 P13 (10-20k 30%)  (PF=30%, aKL= 20, KL20= 20.0, KLM23=  8.3): a_max[refl= 3.86, sin2= 6.45, sin4= 9.31, mc2= 8.95, mc4=15.13] | Excl[Y/Y/Y/Y] | L_int(mc4)>=6.61e+38 (L_int<2e39)
  M82 X-2 (3-30k 13%)        (PF=13%, aKL= 20, KL20= 16.7, KLM23= 33.3): a_max[refl= 6.51, sin2=12.50, sin4=19.31, mc2=19.13, mc4=33.66] | Excl[Y/Y/Y/N] | L_int(mc4)>=2.97e+38 (L_int<2e39)
  M82 X-2 (ref 20%)          (PF=20%, aKL= 20, KL20= 16.7, KLM23= 33.3): a_max[refl= 4.95, sin2= 8.83, sin4=13.17, mc2=12.92, mc4=22.28] | Excl[Y/Y/Y/N] | L_int(mc4)>=4.49e+38 (L_int<2e39)
  M82 X-2 (10-30k max 23%)   (PF=23%, aKL= 20, KL20= 16.7, KLM23= 33.3): a_max[refl= 4.54, sin2= 7.91, sin4=11.67, mc2=11.38, mc4=19.50] | Excl[Y/Y/Y/Y] | L_int(mc4)>=5.13e+38 (L_int<2e39)
  M51 ULX-7 (lo 12%)         (PF=12%, aKL= 15, KL20= 11.1, KLM23= 11.1): a_max[refl= 6.86, sin2=13.36, sin4=20.75, mc2=20.58, mc4=36.35] | Excl[Y/N/N/N] | L_int(mc4)>=1.93e+38 (L_int<2e39)
  M51 ULX-7 (hi 20%)         (PF=20%, aKL= 15, KL20= 11.1, KLM23= 11.1): a_max[refl= 4.95, sin2= 8.83, sin4=13.17, mc2=12.92, mc4=22.28] | Excl[Y/Y/Y/N] | L_int(mc4)>=3.14e+38 (L_int<2e39)
  NGC 1313 X-2 (0.3-10k 5%)  (PF= 5%, aKL= 15, KL20=  ---, KLM23= 33.3): a_max[refl=12.16, sin2=28.14, sin4=46.37, mc2=46.32, mc4=84.74] | Excl[N/N/N/N] | L_int(mc4)>=7.08e+37 (L_int<2e39)

5C. M82 X-2 orbital decay (Bachetti+2022, arXiv:2112.00339; caveat King & Lasota 2021, arXiv:2112.03779):
  M2= 5.2 Msun, cons (b=1)    : Mdot=5.24e-06 Msun/yr (262.0 Mdot_Edd) => King a= 940.2, L_app_KL=1.11e+42 erg/s, PF_refl<=0.0074%
  M2= 5.2 Msun, iso-reem (b=0): Mdot=6.50e-06 Msun/yr (324.8 Mdot_Edd) => King a=1445.5, L_app_KL=1.77e+42 erg/s, PF_refl<=0.0039%
  M2= 8.0 Msun, cons (b=1)    : Mdot=4.64e-06 Msun/yr (232.1 Mdot_Edd) => King a= 737.7, L_app_KL=8.56e+41 erg/s, PF_refl<=0.0106%
  M2= 8.0 Msun, iso-reem (b=0): Mdot=5.28e-06 Msun/yr (263.8 Mdot_Edd) => King a= 953.4, L_app_KL=1.13e+42 erg/s, PF_refl<=0.0072%
  M2=10.0 Msun, cons (b=1)    : Mdot=4.45e-06 Msun/yr (222.6 Mdot_Edd) => King a= 678.9, L_app_KL=7.83e+41 erg/s, PF_refl<=0.0120%
  M2=10.0 Msun, iso-reem (b=0): Mdot=4.92e-06 Msun/yr (246.0 Mdot_Edd) => King a= 829.2, L_app_KL=9.71e+41 erg/s, PF_refl<=0.0089%

5D. Model-dependent hard-band (>10 keV) & bolometric HLX luminosity estimates (UPDATED OUTFLOW GRID):
    Assumptions stated explicitly: Shakura-Sunyaev L_int = L_Edd(M)*(1+ln mdot_0),
    hard-band factor (1 + a_refl) applied to f_hard*L_int (f_hard=1 upper bound vs f_hard=0.3 typical ULX).
  Total >10 keV factors (1+a_refl):
    Static-wall asymptotics (kTe=0.3): E0=20:3.12, E0=inf:3.65
    Thomson-wall 3D MC photon-number (1+a_num, horizontal):
      E0= 20 keV: 0.2c=3.28, 0.3c=3.75
      E0= 50 keV: 0.2c=3.92, 0.3c=4.59
      E0=200 keV: 0.2c=4.24, 0.3c=4.93 (iso 0.3c=4.98; exact KN 0.3c=4.43)
    Energy-flux (1+a_lum) peak over E0=20..200 keV (0.3c): 3.33 (ULX CPL KN 0.3c=3.03)
    Single-scatter minimum-recoil (n_sub=1, kTe=0.3): E0=20:12.81, E0=inf:19.36

  (i) Mass sweep at fixed mdot_0 = 100 (f_hard = 1.0 conservative upper envelope on >10 keV):
    M=   1.4 Msun: L_int=1.16e+39 | stat(inf)=4.24e+39 | out(20,0.3c)=4.36e+39, out(50,0.3c)=5.34e+39, out(200,0.3c)=5.72e+39 | 1sc(inf)=2.25e+40
    M=  10.0 Msun: L_int=8.30e+39 | stat(inf)=3.03e+40 | out(20,0.3c)=3.11e+40, out(50,0.3c)=3.81e+40, out(200,0.3c)=4.09e+40 | 1sc(inf)=1.61e+41
    M=  20.0 Msun: L_int=1.66e+40 | stat(inf)=6.05e+40 | out(20,0.3c)=6.22e+40, out(50,0.3c)=7.62e+40, out(200,0.3c)=8.17e+40 | 1sc(inf)=3.21e+41
    M=  30.0 Msun: L_int=2.49e+40 | stat(inf)=9.08e+40 | out(20,0.3c)=9.33e+40, out(50,0.3c)=1.14e+41, out(200,0.3c)=1.23e+41 | 1sc(inf)=4.82e+41
    M=  50.0 Msun: L_int=4.15e+40 | stat(inf)=1.51e+41 | out(20,0.3c)=1.56e+41, out(50,0.3c)=1.91e+41, out(200,0.3c)=2.04e+41 | 1sc(inf)=8.03e+41
    M= 100.0 Msun: L_int=8.30e+40 | stat(inf)=3.03e+41 | out(20,0.3c)=3.11e+41, out(50,0.3c)=3.81e+41, out(200,0.3c)=4.09e+41 | 1sc(inf)=1.61e+42
    M= 400.0 Msun: L_int=3.32e+41 | stat(inf)=1.21e+42 | out(20,0.3c)=1.24e+42, out(50,0.3c)=1.52e+42, out(200,0.3c)=1.63e+42 | 1sc(inf)=6.42e+42
    M=1000.0 Msun: L_int=8.30e+41 | stat(inf)=3.03e+42 | out(20,0.3c)=3.11e+42, out(50,0.3c)=3.81e+42, out(200,0.3c)=4.09e+42 | 1sc(inf)=1.61e+43

  (ii) Sensitivity to mdot_0 = 30..1000 and f_hard = 0.3 vs 1.0 for sBHs (M = 10, 20, 30 Msun):
       Showing (stat_inf, out_50_0.3c, out_200_0.3c_Th) columns:
    M=  10, mdot=  30: L_int=6.51e+39 | f=1.0:(2.38e+40,2.99e+40,3.21e+40) | f=0.3:(7.13e+39,8.98e+39,9.63e+39)
    M=  10, mdot= 100: L_int=8.30e+39 | f=1.0:(3.03e+40,3.81e+40,4.09e+40) | f=0.3:(9.08e+39,1.14e+40,1.23e+40)
    M=  10, mdot= 300: L_int=9.92e+39 | f=1.0:(3.62e+40,4.56e+40,4.89e+40) | f=0.3:(1.09e+40,1.37e+40,1.47e+40)
    M=  10, mdot=1000: L_int=1.17e+40 | f=1.0:(4.27e+40,5.38e+40,5.77e+40) | f=0.3:(1.28e+40,1.61e+40,1.73e+40)
    M=  20, mdot=  30: L_int=1.30e+40 | f=1.0:(4.75e+40,5.99e+40,6.42e+40) | f=0.3:(1.43e+40,1.80e+40,1.93e+40)
    M=  20, mdot= 100: L_int=1.66e+40 | f=1.0:(6.05e+40,7.62e+40,8.17e+40) | f=0.3:(1.82e+40,2.29e+40,2.45e+40)
    M=  20, mdot= 300: L_int=1.98e+40 | f=1.0:(7.24e+40,9.12e+40,9.78e+40) | f=0.3:(2.17e+40,2.74e+40,2.93e+40)
    M=  20, mdot=1000: L_int=2.34e+40 | f=1.0:(8.54e+40,1.08e+41,1.15e+41) | f=0.3:(2.56e+40,3.23e+40,3.46e+40)
    M=  30, mdot=  30: L_int=1.95e+40 | f=1.0:(7.13e+40,8.98e+40,9.63e+40) | f=0.3:(2.14e+40,2.69e+40,2.89e+40)
    M=  30, mdot= 100: L_int=2.49e+40 | f=1.0:(9.08e+40,1.14e+41,1.23e+41) | f=0.3:(2.72e+40,3.43e+40,3.68e+40)
    M=  30, mdot= 300: L_int=2.98e+40 | f=1.0:(1.09e+41,1.37e+41,1.47e+41) | f=0.3:(3.26e+40,4.10e+40,4.40e+40)
    M=  30, mdot=1000: L_int=3.51e+40 | f=1.0:(1.28e+41,1.61e+41,1.73e+41) | f=0.3:(3.84e+40,4.84e+40,5.19e+40)

================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 201.33 s.
================================================================================
```

## Sources

Every source below was directly opened in this investigation; all 35 arXiv entries were verified against `http://export.arxiv.org/api/query` (35/35 exact title and author matches) and DOIs cross-checked against arXiv/Crossref records:

1. **Chandrasekhar, S. (1960)**, *Radiative Transfer*, Dover Publications, New York (ADS: https://ui.adsabs.harvard.edu/abs/1960ratr.book.....C).
2. **Shakura, N. I., & Sunyaev, R. A. (1973)**, *Black holes in binary systems. Observational appearance*, A&A 24, 337–355 (ADS: https://ui.adsabs.harvard.edu/abs/1973A%26A....24..337S).
3. **Colbert, E. J. M., & Mushotzky, R. F. (1999)**, *The Nature of Accreting Black Holes in Nearby Galaxy Nuclei*, ApJ 519, 89–107 (DOI: `10.1086/307356`, `arXiv:astro-ph/9901023`, https://arxiv.org/abs/astro-ph/9901023).
4. **King, A. R. (2009)**, *Masses, Beaming and Eddington Ratios in Ultraluminous X-ray Sources*, MNRAS 393, L41–L44 (DOI: `10.1111/j.1745-3933.2008.00594.x`, `arXiv:0811.1473`, https://arxiv.org/abs/0811.1473).
5. **Farrell, S. A., Webb, N. A., Barret, D., Godet, O., & Rodrigues, J. M. (2009)**, *An Intermediate-mass Black Hole of Over 500 Solar Masses in the Galaxy ESO 243-49*, Nature 460, 73–75 (DOI: `10.1038/nature08083`, `arXiv:1001.0567`, https://arxiv.org/abs/1001.0567).
6. **Bachetti, M., et al. (2014)**, *An Ultraluminous X-ray Source Powered by An Accreting Neutron Star*, Nature 514, 202–204 (DOI: `10.1038/nature13791`, `arXiv:1410.3590`, https://arxiv.org/abs/1410.3590).
7. **Pasham, D. R., Strohmayer, T. E., & Mushotzky, R. F. (2014)**, *A 400 solar mass black hole in the Ultraluminous X-ray source M82 X-1 accreting close to its Eddington limit*, Nature 513, 74–76 (DOI: `10.1038/nature13710`, `arXiv:1501.03180`, https://arxiv.org/abs/1501.03180).
8. **Mushtukov, A. A., Suleimanov, V. F., Tsygankov, S. S., & Poutanen, J. (2015)**, *On the maximum accretion luminosity of magnetized neutron stars: connecting X-ray pulsars and ultraluminous X-ray sources*, MNRAS 454, 2539–2548 (DOI: `10.1093/mnras/stv2087`, `arXiv:1506.03600`, https://arxiv.org/abs/1506.03600).
9. **Pinto, C., Middleton, M. J., & Fabian, A. C. (2016)**, *Resolved atomic lines reveal outflows in two ultraluminous X-ray sources*, Nature 533, 64–67 (DOI: `10.1038/nature17417`, `arXiv:1604.08593`, https://arxiv.org/abs/1604.08593).
10. **Fürst, F., et al. (2016)**, *Discovery of coherent pulsations from the Ultraluminous X-ray Source NGC 7793 P13*, ApJL 831, L14 (DOI: `10.3847/2041-8205/831/2/L14`, `arXiv:1609.07129`, https://arxiv.org/abs/1609.07129).
11. **Israel, G. L., et al. (2017)**, *An accreting pulsar with extreme properties drives an ultraluminous x-ray source in NGC 5907*, Science 355, 817–819 (DOI: `10.1126/science.aai8635`, `arXiv:1609.07375`, https://arxiv.org/abs/1609.07375).
12. **Mushtukov, A. A., Suleimanov, V. F., Tsygankov, S. S., & Ingram, A. (2017)**, *Optically thick envelopes around ULXs powered by accreating neutron stars*, MNRAS 467, 1202–1208 (DOI: `10.1093/mnras/stx141`, `arXiv:1612.00964`, https://arxiv.org/abs/1612.00964).
13. **King, A., Lasota, J.-P., & Kluźniak, W. (2017)**, *Pulsing ULXs: tip of the iceberg?*, MNRAS 468, L59–L63 (DOI: `10.1093/mnrasl/slx020`, `arXiv:1702.00808`, https://arxiv.org/abs/1702.00808).
14. **Kaaret, P., Feng, H., & Roberts, T. P. (2017)**, *Ultraluminous X-Ray Sources*, ARAA 55, 303–341 (DOI: `10.1146/annurev-astro-091916-055259`, `arXiv:1703.10728`, https://arxiv.org/abs/1703.10728).
15. **Carpano, S., Haberl, F., Maitra, C., & Vasilopoulos, G. (2018)**, *Discovery of pulsations from NGC 300 ULX1 and its fast period evolution*, MNRAS 476, L45–L49 (DOI: `10.1093/mnrasl/sly030`, `arXiv:1802.10341`, https://arxiv.org/abs/1802.10341).
16. **Walton, D. J., et al. (2018)**, *Evidence for Pulsar-like Emission Components in the Broadband ULX Sample*, ApJ 856, 128 (DOI: `10.3847/1538-4357/aab610`, `arXiv:1803.04424`, https://arxiv.org/abs/1803.04424).
17. **Chashkina, A., Lipunova, G., Abolmasov, P., & Poutanen, J. (2019)**, *Super-Eddington accretion discs with advection and outflows around magnetized neutron stars*, A&A 626, A18 (DOI: `10.1051/0004-6361/201834414`, `arXiv:1902.04609`, https://arxiv.org/abs/1902.04609).
18. **King, A., & Lasota, J.-P. (2019)**, *No magnetars in ULXs*, MNRAS 485, 3588–3594 (DOI: `10.1093/mnras/stz720`, `arXiv:1903.03624`, https://arxiv.org/abs/1903.03624).
19. **Sathyaprakash, R., et al. (2019)**, *The discovery of weak coherent pulsations in the ultraluminous X-ray source NGC 1313 X-2*, MNRAS 488, L35–L40 (DOI: `10.1093/mnrasl/slz086`, `arXiv:1906.00640`, https://arxiv.org/abs/1906.00640).
20. **Rodríguez Castillo, G. A., et al. (2020)**, *Discovery of a 2.8 s pulsar in a 2 d orbit High-Mass X-ray Binary powering the Ultraluminous X-ray source ULX-7 in M51*, ApJ 895, 60 (DOI: `10.3847/1538-4357/ab8a44`, `arXiv:1906.04791`, https://arxiv.org/abs/1906.04791).
21. **King, A., & Lasota, J.-P. (2020)**, *Pulsing and Non-Pulsing ULXs: the Iceberg Emerges*, MNRAS 494, 3611–3617 (DOI: `10.1093/mnras/staa930`, `arXiv:2003.14019`, https://arxiv.org/abs/2003.14019).
22. **Erkut, M. H., Türkoğlu, M. M., Ekşi, K. Y., & Alpar, M. A. (2020)**, *On the Magnetic Fields, Beaming Fractions, and Fastness Parameters of Pulsating Ultra-Luminous X-Ray Sources*, ApJ 899, 97 (DOI: `10.3847/1538-4357/aba61b`, `arXiv:2007.08102`, https://arxiv.org/abs/2007.08102).
23. **Mushtukov, A. A., Portegies Zwart, S., Tsygankov, S. S., Nagirner, D. I., & Poutanen, J. (2021)**, *Pulsating ULXs: large pulsed fraction excludes strong beaming*, MNRAS 501, 2424–2429 (DOI: `10.1093/mnras/staa3809`, `arXiv:2011.09710`, https://arxiv.org/abs/2011.09710).
24. **Kitaki, T., Mineshige, S., Ohsuga, K., & Kawashima, T. (2021)**, *Outflow from super-Eddington flow: where it originates from and how much impact it gives?*, PASJ 73, 450–472 (`arXiv:2101.11028`, https://arxiv.org/abs/2101.11028).
25. **Bachetti, M., et al. (2022)**, *Orbital decay in M82 X-2*, ApJ 937, 125 (DOI: `10.3847/1538-4357/ac8d67`, `arXiv:2112.00339`, https://arxiv.org/abs/2112.00339).
26. **King, A., & Lasota, J.-P. (2021)**, *One for the Future: measuring the mass transfer rate in the ULX M82 X-2 by using orbital period changes will take millenia*, `arXiv:2112.03779` (https://arxiv.org/abs/2112.03779).
27. **Mushtukov, A. A., & Portegies Zwart, S. (2023)**, *Bright X-ray Pulsars: how outflows influence beaming, pulsations and pulse phase lags*, MNRAS 518, 5457–5464 (DOI: `10.1093/mnras/stac3431`, `arXiv:2211.08952`, https://arxiv.org/abs/2211.08952).
28. **King, A., Lasota, J.-P., & Middleton, M. (2023)**, *Ultraluminous X-ray sources*, New Astronomy Reviews 96, 101672 (DOI: `10.1016/j.newar.2022.101672`, `arXiv:2302.10605`, https://arxiv.org/abs/2302.10605).
29. **Tranin, H., Webb, N., Godet, O., & Quintin, E. (2024)**, *Statistical study of a large and cleaned sample of ultraluminous and hyperluminous X-ray sources*, A&A 681, A16 (DOI: `10.1051/0004-6361/202244952`, `arXiv:2304.11216`, https://arxiv.org/abs/2304.11216).
30. **Lasota, J.-P., & King, A. (2023)**, *Ultraluminous X-ray sources are beamed*, MNRAS 526, 2506–2514 (DOI: `10.1093/mnras/stad2926`, `arXiv:2309.00034`, https://arxiv.org/abs/2309.00034).
31. **Misra, D., Kovlakas, K., Fragos, T., et al. (2024)**, *Exploring the nature of ultra-luminous X-ray sources across stellar population ages using detailed binary evolution calculations*, A&A 682, A69 (DOI: `10.1051/0004-6361/202347880`, `arXiv:2309.15904`, https://arxiv.org/abs/2309.15904).
32. **Liu, J. (2024)**, *The long-term spin-down trend of ultra-luminous X-ray pulsar M82 X-2*, ApJ 961, 196 (`arXiv:2312.16770`, https://arxiv.org/abs/2312.16770).
33. **Conforti, S., Zampieri, L., Taverna, R., Turolla, R., Brice, N., & Israel, G. L. (2025)**, *Pulsating ultraluminous X-ray sources: modeling the thermal emission and polarization properties*, A&A 693, A83 (DOI: `10.1051/0004-6361/202449834`, `arXiv:2411.13659`, https://arxiv.org/abs/2411.13659).
34. **Kovlakas, K., Misra, D., Amato, R., & Israel, G. L. (2025)**, *Populations of Neutron Star Ultraluminous X-ray Sources: Mind your b's and B's*, A&A Letters 694, L9 (DOI: `10.1051/0004-6361/202453274`, `arXiv:2501.09526`, https://arxiv.org/abs/2501.09526).
35. **Amato, R., et al. (2025)**, *The population of hyper-luminous X-ray sources as seen by XMM-Newton*, A&A 701, A7 (DOI: `10.1051/0004-6361/202555122`, `arXiv:2507.14875`, https://arxiv.org/abs/2507.14875; INSPIRE PDF: https://inspirehep.net/files/719337111c6a1529d86b51b613f12c28).
36. **Karmakar, S., Mushtukov, A. A., & Middleton, M. (2025)**, *Angle-dependent hardening of the reprocessed spectra in ULXs powered by accretion onto neutron stars*, MNRAS 543, 1447–1455 (`arXiv:2509.11682`, https://arxiv.org/abs/2509.11682).
37. **Mao, Y.-H., & Li, X.-D. (2026)**, *How Beaming Shapes the Demographics of Ultraluminous X-ray Sources?*, ApJ 998, 271 (`arXiv:2601.09425`, https://arxiv.org/abs/2601.09425).
38. **Wikipedia**, *Ultraluminous X-ray source* (https://en.wikipedia.org/wiki/Ultraluminous_X-ray_source).

## Comparison with known results

### Prior Physics Commons Submissions

GitHub API searches of `OpenRSI-Foundation/physics-commons` for `[PC-80]` and `PC-000080` found only issue `#11480` (the previous version of this submission being revised here) and no other submissions for `PC-000080`.

### Advances Beyond Published Literature (1999–2026)

1. **Beyond Mushtukov et al. (2021), Mushtukov & Portegies Zwart (2023), and Karmakar et al. (2025):** Those studies used finite Monte Carlo sweeps in cylindrical or thermally reprocessed biconical cavities ($0.1\ \mathrm{rad} < \phi < 1\ \mathrm{rad}$) to infer empirically that strongly beamed ULX pulsars rarely exceed $\mathrm{PF} > 10\%$ and to fit $a_{\max}(\phi, H/R_m)$. We prove the exact analytical operator structure—cross-wall dipole sign-inversion ($K_1^{\rm cyl}(s) < 0$, $\lambda_m^{\rm cyl} = -(4m^2-1)^{-1}$, exact cone-to-cylinder reduction $K_m^{\rm cone}$, $\lambda_0^{\rm cone} = 1 - \sin^3\theta_f$, $\lambda_1^{\rm cone} \in [-0.34019, 0)$)—derive closed-form, **albedo-independent** bounds $\mathrm{PF}_{\rm refl} \le 2\sqrt{2} S_1(a)/a^{3/2}$, prove linear cylinder diffusion scaling $a_{\rm pk}^{\rm cyl}(h) \sim 0.41449\,h$ (directly refuting King 2009's quadratic $a \sim 2h^2$ cylindrical-funnel scaling), and provide an antiderivative-subtracted deterministic $m=0, 1$ Fredholm solver spanning $\theta_f \in [0^\circ, 30^\circ]$ and $\omega \in (0, 1]$ with zero binning bias.
2. **Beyond King (2009), King & Lasota (2019, 2020), King, Lasota & Middleton (2023), and Lasota & King (2023):** We quantify precisely where strong beaming ($b = 73/\dot{m}_0^2$) breaks down and where loopholes remain: (a) for north–south symmetric emitters with arbitrary spin–funnel misalignment ($\chi \in [0, \pi/2]$), the combined bound `mis_comb4` ($a_{\rm src}^{\rm peak} = 4$) rigorously excludes King–Lasota beaming for NGC 5907 ULX-1 ($22.3\text{--}43.3 \ll 100$), NGC 300 ULX-1 ($5.8\text{--}9.3 < 20$), and NGC 7793 P13 at $\mathrm{PF} = 25\text{--}30\%$ ($15.1\text{--}18.0 < 20$), while antipodal Lambertian caps (`mis_comb2`) also exclude M82 X-2 ($12.9 < 20$) and NGC 7793 P13 at $20\%$—whereas M51 ULX-7 and NGC 1313 X-2 are *not* excluded under `mis_comb4` (nor are M82 X-2 and NGC 7793 P13 at $20\%$ if $a_{\rm src}^{\rm peak} = 4$); and (b) finite extent $H/R_{\rm in} \le 100$ caps all unit-albedo truncated bicones at the cylinder ceiling $a_{\rm pk} \le 43.7$ (excluding $a \sim 100$ without $H/R_{\rm in} \gtrsim 240$) and flared cones ($\theta_f \ge 5^\circ$) at $a_{\rm pk} \le 18.1$, while even $1\text{--}2\%$ wall absorption ($\omega = 0.99\text{--}0.98$) collapses narrow near-cylinders ($\theta_f \le 2^\circ$) to $a_{\rm pk} \le 7.2$ and caps all $H/R_{\rm in} = 100$ cones at $a_{\rm pk} \le 8.6\text{--}10.8$. These conclusions align with Liu (2024)'s mild beaming ($a \approx 4$) for M82 X-2 and Kovlakas et al. (2025)'s finding that strong-$B$ NS ULXs operate with milder beaming.
3. **Beyond Kovlakas et al. (2025), Misra et al. (2024), Mao & Li (2026), Tranin et al. (2024), and Amato et al. (2025):** Existing population synthesis codes apply energy-independent beaming prescriptions $b(\dot{m}_0)$. Our Chandrasekhar–Thomson static-wall asymptotics ($a_{\rm refl,Th}^{(\le N_C)} \le 0.6983\,N_C^{1/3} = 2.06\text{--}2.65$ above $10\ \mathrm{keV}$) combined with our extended $150\text{k}$-photon moving-outflow ($\beta_w = 0.2\text{--}0.3$) Thomson and Klein-Nishina 3D MC grid across $E_0 = 20\text{--}200\ \mathrm{keV}$ ($a_{\rm refl,num} = 2.28\text{--}3.93$ Thomson, $2.26\text{--}3.47$ Klein-Nishina, energy-weighted $a_{\rm lum} \le 2.33$, realistic ULX/HLX continua $a_{\rm lum} = 1.82\text{--}2.05$) supplies an explicit radiative-transfer mechanism for the steep rise of ULX pulsed fractions above $5\text{--}10\ \mathrm{keV}$ (Fürst et al. 2016; Israel et al. 2017; Carpano et al. 2018), naturally explains the $2\text{--}8\times 10^{40}\ \mathrm{erg\,s^{-1}}$ hard-X-ray luminosity scale of $10\text{--}20\,M_\odot$ sBHs, and gives transparent model-dependent estimates showing why sustained hard-spectrum HLXs above $\sim 3\text{--}5\times 10^{41}\ \mathrm{erg\,s^{-1}}$ favor IMBHs or relativistic jets while distinguishing soft-spectrum HLXs (such as ESO 243-49 HLX-1, Farrell et al. 2009; Amato et al. 2025) governed by soft-band thermal/albedo physics rather than $10\ \mathrm{keV}$ Compton recoil.
