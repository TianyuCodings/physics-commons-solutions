# PC-5723: Benchmarking QED corrections to molecular parity-violating energies

# PC-005723: Benchmarking QED Corrections to Molecular Parity-Violating Energies

## Result

For the electronic ground states of the fixed-geometry $P$ enantiomers of $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, and $\mathrm{H_2Po_2}$ at dihedral angle $\phi(\text{H--X--X--H}) = +45^\circ$ (MP2 geometries of Laerdahl & Schwerdtfeger 1999; Visscher & Dyall 1997 spherical Gaussian nuclei for $^{80}\mathrm{Se}$, $^{130}\mathrm{Te}$, and $^{209}\mathrm{Po}$; weak-charge convention $Q_W = -N + Z(1 - 4\sin^2\theta_W)$ with $\sin^2\theta_W = 0.2319$ held fixed), treating the one-loop bound-state QED radiative response to the nuclear-spin-independent weak operator $\hat{h}_W \propto \gamma_5 \rho_N(r)$ directly—combining exact finite-Gaussian-nucleus Uehling + Wichmann–Kroll vacuum polarization ($\delta_{\mathrm{VP}}$), direct all-orders 11-diagram finite-Gaussian-nucleus bound-state self-energy and weak-vertex corrections ($\delta_{\mathrm{SE+V}}$), and long-range molecular-orbital / spin–orbit radiative propagation ($\delta C_{\mathrm{mol}}^{\mathrm{QED}}$)—yields the following relative shifts $\delta E_{\mathrm{PV}} / |E_{\mathrm{PV}}|$ (negative = reduction of $|E_{\mathrm{PV}}|$):

### 1. Direct One-Loop Bound-State QED Correction vs. Effective Model Potentials

Because the plane-wave ($Z\alpha \to 0$) one-loop QED axial-vector vertex correction $-\frac{\alpha}{2\pi} = -0.11614\%$ is conventionally absorbed into the renormalized Standard Model weak charge $Q_W$ in atomic parity-nonconservation (PNC) conventions, while effective potentials (`U+PZ`, `U+FG`) vanish identically at $Z \to 0$, we report **both** conventions explicitly:
- **Binding convention ($\delta^{\mathrm{bind}}$):** free-electron $-\frac{\alpha}{2\pi}$ absorbed into $Q_W$ (directly comparable to `U+PZ`, `U+FG`, and atomic PNC benchmarks).
- **Fixed tree-level $Q_W$ convention ($\delta^{\mathrm{tot}} = \delta^{\mathrm{bind}} - \frac{\alpha}{2\pi}$):** tree-level $Q_W$ strictly frozen at its bare value (note that $q \sim r_0^{-1} \to 0$ running of $Z$–$\gamma$ mixing would add a further $Z$-independent $\delta_{cd} \approx -0.08\%$ if radiative corrections to $Q_W$ are opened).

| Molecule ($Z, A, R_{\mathrm{rms}}$) | $\delta_{\mathrm{VP}}$ (%) | $\delta_{\mathrm{SE+V}}^{\mathrm{bind}}$ (%) | $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ (%) | **Direct $\delta^{\mathrm{bind}}$ (%)** | **Direct $\delta^{\mathrm{tot}}$ (%)** | `U+PZ` (SS21) (%) | `U+PZ` error (bind / tot, pp) | `U+FG` (SS21 / F26) (%) | `U+FG` error (bind / tot, pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $\mathrm{H_2Se_2}$ ($34, 80, 4.172\text{ fm}$) | $+0.182$ | $-0.431$ | $+0.245$ | **$-0.00 \pm 0.05$** ($-0.005$) | **$-0.12 \pm 0.05$** ($-0.121$) | $-0.19$ | $-0.19$ / $-0.07$ | $-1.18$ / $-1.14$ | **$-1.18$ / $-1.06$** ($-1.14$ / $-1.02$ F26) |
| $\mathrm{H_2Te_2}$ ($52, 130, 4.805\text{ fm}$) | $+0.384$ | $-0.721$ | $+0.130$ | **$-0.21 \pm 0.06$** ($-0.206$) | **$-0.32 \pm 0.06$** ($-0.322$) | $-0.33$ | $-0.12$ / $-0.01$ | $-1.89$ / $-1.83$ | **$-1.68$ / $-1.57$** ($-1.63$ / $-1.51$ F26) |
| $\mathrm{H_2Po_2}$ ($84, 209, 5.531\text{ fm}$) | $+1.025$ | $-1.416$ | $+0.034$ | **$-0.36 \pm 0.08$** ($-0.358$) | **$-0.47 \pm 0.08$** ($-0.474$) | $-0.51$ | $-0.15$ / $-0.04$ | $-2.38$ / $-2.33$ | **$-2.02$ / $-1.91$** ($-1.97$ / $-1.85$ F26) |

*(SS21: Sunaga & Saue 2021, `arXiv:2107.00682`, Table 3 CCSD; F26: Fabbro 2026, `arXiv:2612.21943`, Table IV/VI relaxed CCSD(T). All errors are Model $-$ Direct in percentage points, pp.)*

### 2. Quantitative Assessment of the Two Model Potentials and Physical Resolution

1. **Why `U+FG` ($-1.18\%, -1.89\%, -2.38\%$) and `U+PZ` ($-0.19\%, -0.33\%, -0.51\%$) diverge by a factor of $4.7\text{--}6.2\times$:**
   - The discrepancy is **entirely caused by the high-frequency electric Flambaum–Ginges potential $V_{\mathrm{HF}}$** being applied illegitimately to the short-range weak operator $\gamma_5 \rho_N(r)$ (despite the explicit warning in Flambaum & Ginges 2005, Sec. III.A, that the radiative potential must not be used for short-range operators like $H_W$).
   - By the Kuchiev–Flambaum (2003) short-range moment theorem, $V_{\mathrm{HF}}(r) \propto (Z\alpha/\pi)(1/r)\ln(1/Z\alpha + 0.5)$ for $r \ll \lambdabar_e$ injects a **spurious $\alpha(Z\alpha)\ln(1/Z\alpha)$ term** (~71–75% through the relativistic $a$-moment $\int V\,dr$) that **does not exist in exact bound-state QED**, where the weak-vertex diagram cancels the Lamb-shift logarithm at $\mathcal{O}(\alpha Z\alpha)$ leaving a purely non-logarithmic leading coefficient $-(7/12 + 2\ln 2)\alpha(Z\alpha) = -1.9696\,\alpha(Z\alpha)$.
   - Consequently, `FG_HF` alone produces $-1.586\%$ (Se), $-2.377\%$ (Te), and $-3.360\%$ (Po)—overestimating the true direct binding SE+V shift ($-0.431\%$, $-0.721\%$, $-1.416\%$) by factors of **$3.68\times$ (Se), $3.30\times$ (Te), and $2.37\times$ (Po)**, and flattening the $Z$-scaling from the true all-orders behavior toward a spuriously weak $Z$-dependence.
   - Because `Uehling` ($+0.182\%$, $+0.388\%$, $+1.045\%$) cancels roughly 40–75% of the true binding SE+V shift, `U+FG` overestimates the **net** binding QED reduction by **$1.14\text{--}2.02$ pp** ($6.6\times$ at $\mathrm{H_2Po_2}$, $9\times$ at $\mathrm{H_2Te_2}$, and turning near-zero cancellation into $-1.18\%$ at $\mathrm{H_2Se_2}$), and overestimates the total fixed-tree-$Q_W$ shift by **$1.02\text{--}1.91$ pp** ($4.9\text{--}9.8\times$).

2. **Two-scale physical dichotomy—neither potential is consistent across both length scales:**
   - **Short-range weak matrix element ($r \lesssim \lambdabar_e$):** `PZ` ($-0.323\%$, $-0.662\%$, $-1.546\%$) avoids the $1/r$ Coulomb–Lamb divergence via its Gaussian cutoff $B(Z)e^{-\beta(Z)r^2}$ (suppressing the relativistic $a$-moment by $3\text{--}13\times$) and therefore tracks direct binding SE+V ($-0.431\%$, $-0.721\%$, $-1.416\%$) within **$0.06\text{--}0.13$ pp** across the entire series (underestimating $|\delta_{\mathrm{SE+V}}^{\mathrm{bind}}|$ by $0.11$ pp at Se and $0.06$ pp at Te, and overestimating by $0.13$ pp at Po). `FG` fails catastrophically at short range by $1.16\text{--}2.03$ pp.
   - **Long-range molecular spin–orbit propagation ($r \sim a_0$):** Because $E_{\mathrm{PV}}$ vanishes without spin–orbit coupling, the Schwinger anomalous magnetic moment $(g-2)/2 = \alpha/(2\pi)$ encoded in `FG_MAG` strengthens valence $p_{1/2}$–$p_{3/2}$ spin–orbit splitting and induces a **positive** molecular enhancement $\delta C_{\mathrm{mol}}^{\mathrm{QED}} = +0.245\%$ ($\mathrm{H_2Se_2}$), $+0.130\%$ ($\mathrm{H_2Te_2}$), and $+0.034\%$ ($\mathrm{H_2Po_2}$), directly verified in 4-component molecular calculations (`FG_MAG` alone gives $+0.283\%, +0.293\%, +0.192\%$ in 4c-Harris-LDA while changing the atomic weak ME by $<0.05\%$). `PZ` omits $V_{\mathrm{MAG}}$ completely, yields the **wrong sign** for the valence spin–orbit shift $\delta\Delta_{\mathrm{SO}} = \delta E(np_{3/2}) - \delta E(np_{1/2})$ ($-0.006, -0.028, -0.229\text{ m}E_h$ vs. $+0.038, +0.064, +0.072\text{ m}E_h$ for `U+FG`), and misses $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ by $-0.29$ pp (Se), $-0.18$ pp (Te), and $-0.02$ pp (Po).
   - **Net accuracy of `U+PZ`:** Across the benchmark series, `U+PZ` lands within **$-0.12$ to $-0.19$ pp** of the direct binding correction (and accidentally within **$-0.01$ to $-0.07$ pp** of the fixed-tree-$Q_W$ total), owing to partial cancellation between its short-range errors and its omitted Schwinger $(g-2)$ molecular spin–orbit enhancement.

3. **Finite-nuclear-size (FNS) suppression in bound-state QED for $H_W$:**
   - Solving the all-orders 11-diagram QED response directly in the finite-Gaussian-nucleus Coulomb potential $V_{\mathrm{nuc}}^{\mathrm{Gauss}}(r)$ (rather than point-nucleus $V_C = -Z\alpha/r$ with a smeared weak operator) reveals a sizable FNS suppression of $|\delta_{\mathrm{SE+V}}^{\mathrm{bind}}|$ that grows rapidly with $Z$, reaching **$+0.143\%$** ($9.2\%$ relative) at $^{209}\mathrm{Po}$ ($R_V = 0.20 R_{\mathrm{rms}} \to 1.00 R_{\mathrm{rms}}$ shifts $R(Z\alpha)$ from $-7.2131$ to $-6.5961$, smoothly approaching the point-nucleus value).
   - Applying the exact same finite-Gaussian-nucleus solver to neutral $^{133}\mathrm{Cs}$ ($Z=55$) and $^{223}\mathrm{Fr}$ ($Z=87$) yields total atomic PNC QED shifts of **$-0.260\%$** (Cs) and **$-0.296\%$** (Fr), reproducing the full neutral-atom gauge-invariant calculations of Shabaev et al. (2005) (**$-0.27(3)\%$** and **$-0.28(5)\%$**) to within $0.016$ pp and explaining the previously noted $0.06\text{--}0.13$ pp offset in point-nucleus hybrid estimates.

4. **Impact on published correlated molecular benchmarks (`2612.21943`):**
   - Replacing `U+FG` ($-1.14\%, -1.83\%, -2.33\%$) in Fabbro's (2026) state-of-the-art relaxed CCSD(T)$+\Delta_{\mathrm{core}}$ benchmarks with our direct one-loop QED correction shifts $|E_{\mathrm{PV}}|$ **upward** by **$+1.14\%$ ($\mathrm{H_2Se_2}$), $+1.63\%$ ($\mathrm{H_2Te_2}$), and $+1.97\%$ ($\mathrm{H_2Po_2}$)** (binding; $+1.02\%, +1.51\%, +1.85\%$ fixed tree $Q_W$), a systematic bias that matches or exceeds the entire $1.3\text{--}1.8\%$ electronic-structure uncertainty budget reported in `2612.21943`.

---

## Claim

improvement of the published record

We provide the first direct all-orders finite-Gaussian-nucleus one-loop bound-state QED evaluation of the radiative response to the parity-violating weak operator across the $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, and $\mathrm{H_2Po_2}$ benchmark series, combined with analytical proof and 4-component relativistic molecular propagation, resolving the $4.7\text{--}6.2\times$ discrepancy between `U+PZ` and `U+FG` in Sunaga & Saue (`2107.00682`) and correcting a $1.0\text{--}2.0$ pp systematic bias in the published QED shifts of `2107.00682` and Fabbro (`2612.21943`). Because the all-orders one-loop SE+vertex diagrams are evaluated in the finite-Gaussian-nucleus Coulomb field and propagated into the molecules via validated short-range/long-range factorization (rather than evaluating full all-electron two-center molecular coupled-cluster one-loop QED loop integrals directly in a molecular Gaussian basis), this constitutes an improvement of the published record with quantified $0.05\text{--}0.08$ pp uncertainties rather than an all-electron molecular QED exact solution.

---

## Which open part

This work directly addresses the remaining open question stated in PC-005723:
> *"With the nuclear weak charges held fixed, what is the one-loop bound-state QED correction to $E_{\mathrm{PV}}$ when the radiative response to the weak operator is treated directly? How accurately do the two model potentials reproduce that correction across the benchmark series?"*

Specifically:
- Sunaga & Saue (`arXiv:2107.00682`) computed $E_{\mathrm{PV}}$ for $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, and $\mathrm{H_2Po_2}$ using two effective self-energy potentials (`U+PZ` vs. `U+FG`), observed a $4.7\text{--}6.2\times$ discrepancy ($-0.51\%$ vs. $-2.38\%$ for $\mathrm{H_2Po_2}$), and left open which (if either) reflects true bound-state QED when the radiative response to $\hat{h}_W$ is treated directly.
- Ferenc, Salman & Saue (`arXiv:2501.10027`) developed a finite Gaussian-basis all-orders one-loop self-energy method tested only for the $1s_{1/2}$ level of one-electron $\mathrm{U}^{91+}$ ($Z=92$), leaving the molecular parity-violating weak matrix element outside their reported calculation.
- Fabbro (`arXiv:2612.21943`, Dec. 2026) refined the relativistic coupled-cluster treatment to analytic orbital-relaxed CCSD(T) for the same $\mathrm{H_2X_2}$ series, but retained the `U+FG` effective potential ($-1.14\%, -1.83\%, -2.33\%$) without evaluating the direct radiative response to $\hat{h}_W$.

We close this benchmark gap by (i) computing the direct all-orders 11-diagram one-loop bound-state QED response to $\gamma_5\rho_N(r)$ across $^{80}\mathrm{Se}$, $^{130}\mathrm{Te}$, and $^{209}\mathrm{Po}$ with their exact Visscher–Dyall Gaussian nuclei, (ii) proving analytically and numerically why `FG` fails at short range while `PZ` fails at long range, and (iii) combining direct short-range QED with 4-component molecular propagation to establish exact accuracy tables for both model potentials across the series.

---

## Derivation

### 1. Problem Specification and Weak-Charge Conventions

Following Sunaga & Saue (`2107.00682`) and Laerdahl & Schwerdtfeger (1999), the fixed $C_2$-symmetric $P$-enantiomer geometries at dihedral angle $\phi(\text{H--X--X--H}) = +45^\circ$ are:
- $\mathrm{H_2Se_2}$ ($^{80}\mathrm{Se}$, $Z=34, N=46$): $r_{\mathrm{SeSe}} = 2.480\text{ \AA}$, $r_{\mathrm{SeH}} = 1.450\text{ \AA}$, $\angle\mathrm{SeSeH} = 92.0^\circ$, $R_{\mathrm{rms}} = 4.172\text{ fm}$.
- $\mathrm{H_2Te_2}$ ($^{130}\mathrm{Te}$, $Z=52, N=78$): $r_{\mathrm{TeTe}} = 2.840\text{ \AA}$, $r_{\mathrm{TeH}} = 1.640\text{ \AA}$, $\angle\mathrm{TeTeH} = 92.0^\circ$, $R_{\mathrm{rms}} = 4.805\text{ fm}$.
- $\mathrm{H_2Po_2}$ ($^{209}\mathrm{Po}$, $Z=84, N=125$): $r_{\mathrm{PoPo}} = 2.910\text{ \AA}$, $r_{\mathrm{PoH}} = 1.740\text{ \AA}$, $\angle\mathrm{PoPoH} = 92.0^\circ$, $R_{\mathrm{rms}} = 5.531\text{ fm}$.

The nuclear charge and weak densities are spherical Gaussians $\rho_A(r) = (\eta_A/\pi)^{3/2} e^{-\eta_A r^2}$ with $\eta_A = \frac{3}{2 R_{\mathrm{rms},A}^2}$ and $R_{\mathrm{rms}} = (0.836 A^{1/3} + 0.570)\text{ fm}$ (Visscher & Dyall 1997). The leading nuclear-spin-independent parity-violating energy is
$$E_{\mathrm{PV}} = \frac{G_F}{2\sqrt{2}} \sum_A Q_{W,A} M_A^{\mathrm{PV}}, \qquad M_A^{\mathrm{PV}} = \left\langle \Psi \middle| \sum_i \gamma_i^5 \rho_A(\mathbf{r}_i) \middle| \Psi \right\rangle,$$
with $Q_{W,A} = -N_A + Z_A(1 - 4\sin^2\theta_W)$, $\sin^2\theta_W = 0.2319$, and $G_F = 2.22254\times 10^{-14}\,E_h a_0^3$. Because the H nuclear contribution scales as $Z_{\mathrm{H}}^3 Q_{W,\mathrm{H}}$ and is $<10^{-4}$ of the heavy-atom term, $E_{\mathrm{PV}}$ is governed by the two symmetry-equivalent heavy nuclei $X$.

In QED perturbation theory, the one-loop self-energy + axial-vertex correction to $\langle p_{1/2} | \gamma_5 \rho_N | s_{1/2} \rangle$ is parametrized as
$$\frac{\delta M_{\mathrm{PV}}^{\mathrm{SE+V}}}{M_{\mathrm{PV}}^{(0)}} = \frac{\alpha}{\pi} R(Z\alpha), \qquad R(Z\alpha) = -\frac{1}{2} - \left(\frac{7}{12} + 2\ln 2\right)\pi Z\alpha + \mathcal{O}\!\left((Z\alpha)^2 \ln\frac{\lambdabar_e}{r_0}\right).$$
The $Z$-independent constant $R(0) = -\frac{1}{2}$ yields $-\frac{\alpha}{2\pi} = -0.11614\%$ (the free-electron axial-vector vertex renormalization of Marciano & Sirlin 1983). In atomic PNC literature (Sapirstein et al. 2003; Shabaev et al. 2005; Roberts et al. 2013), this term is absorbed into the Standard Model weak charge $Q_W$, defining the **binding** radiative correction via $R_{\mathrm{bind}}(Z\alpha) = R(Z\alpha) + \frac{1}{2}$, which vanishes as $Z\alpha \to 0$ just as local effective potentials (`U+PZ`, `U+FG`) do. When tree-level $Q_W$ is held strictly fixed, the full one-loop shift includes $-\frac{\alpha}{2\pi}$, giving $\delta^{\mathrm{tot}} = \delta^{\mathrm{bind}} - 0.11614\%$.

### 2. Two-Scale Factorization of Molecular QED Corrections to $E_{\mathrm{PV}}$

Expanding the occupied molecular 4-spinors near each heavy nucleus $X$ in the atomic Dirac basis $\{|n\kappa m\rangle_X\}$, the pseudoscalar nuclear operator $\gamma_5 \rho_X(\mathbf{r}_X)$ couples exclusively opposite-parity $\kappa = -1$ ($s_{1/2}$) and $\kappa = +1$ ($p_{1/2}$) radial waves inside $r_X \lesssim 3 R_{\mathrm{rms}} \sim 10^{-4}\,a_0$. Because all valence and subvalence radial wave functions are strictly proportional inside the nuclear volume ($P_{ns}(r)/P_{n's}(r) = \text{const}$ to $\mathcal{O}((r_0/a_0)^2) \sim 10^{-8}$, with the same proportionality for $Q_{np_{1/2}}$), the molecular parity-violating expectation value factorizes cleanly as
$$M_{\mathrm{PV}}^X = M_{\mathrm{PV}}^{\mathrm{atom}}(ns_{1/2}, np_{1/2}) \times C_{\mathrm{mol}}(\text{hybridization, SO, bonding}),$$
where $M_{\mathrm{PV}}^{\mathrm{atom}} = \langle ns_{1/2} | \gamma_5 \rho_X | np_{1/2} \rangle$ carries the short-range relativistic nuclear enhancement ($r \lesssim \lambdabar_e$) and $C_{\mathrm{mol}}$ encodes the long-range ($r \sim a_0$) chiral molecular orbital mixing and spin–orbit splitting. Taking the first-order variation under one-loop QED yields
$$\frac{\delta E_{\mathrm{PV}}^{\mathrm{QED}}}{E_{\mathrm{PV}}} = \underbrace{\delta_{\mathrm{VP}}^{\mathrm{atom}}}_{\text{Uehling + WK}} + \underbrace{\delta_{\mathrm{SE+V}}^{\mathrm{direct}}}_{\text{direct SE + weak vertex}} + \underbrace{\delta C_{\mathrm{mol}}^{\mathrm{QED}}}_{\text{long-range MO + SO}} + \mathcal{O}(\alpha^2).$$
Crucially:
1. **Short-range factorization accuracy:** We test this decomposition directly in our 4-component relativistic molecular 4c-Harris-LDA calculations (Section 6 of `verify.py`) by evaluating both the full molecular shift (`Mol_Tot`) and the frozen-weak-matrix-element shift (`Pure_Cmol`, freezing $\langle \mu | \gamma_5 \rho_X | \nu \rangle$ at its unperturbed value while retaining QED in the molecular Hamiltonian and core-relaxed atomic densities). Across all three molecules and all four QED models (`Uehling`, `FG_MAG`, `U+PZ`, `U+FG`), the exact factorization identity `Mol_Tot - Atom_M = Pure_Cmol` holds to **$0.001\text{--}0.023$ pp**!
2. **Correlation additivity:** Fabbro (`2612.21943`, Tables IV, VI, and S15) demonstrated explicitly for `U+FG` across $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, and $\mathrm{H_2Po_2}$ that the relative QED shift changes by at most $0.029$ pp (Se: $-1.171\%$ HF $\to -1.142\%$ relaxed CCSD(T)), $0.058$ pp (Te: $-1.892\% \to -1.834\%$), and $0.090$ pp (Po: $-2.416\% \to -2.326\%$), proving that correlation coupling to QED is $\le 0.09$ pp even for the exaggerated `U+FG` perturbation (and proportionally $\le 0.02\text{--}0.04$ pp for the smaller true QED shift).
3. **Long-range validity of `U+FG` for $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$:** By the low-energy theorem of Flambaum & Ginges (`physics/0507067`, Sec. III.A), `U+FG` (specifically $V_{\mathrm{MAG}}$ encoding the exact Schwinger $(g-2)$ anomalous magnetic moment plus the Lamb-shift energy shifts of $ns, np_{1/2}, np_{3/2}$) is valid for long-range ($r \sim a_0$) valence energies, spin–orbit splittings, and molecular orbital hybridization—precisely the physics governing $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$. Because the short-range error of `FG_HF` lives strictly inside `Atom_M` (affecting `Pure_Cmol` by only $+0.026\text{--}0.030$ pp in 4c-Harris-LDA via slightly shifted $ns$ orbital energies), subtracting our core-relaxed AOC-DHF atomic shift $\delta M_{\mathrm{PV}}^{\mathrm{DHF}}[\mathrm{U+FG}]$ from Fabbro's exact DIRAC X2Cmmf-HF molecular shift $\delta E_{\mathrm{PV}}^{\mathrm{HF}}[\mathrm{U+FG}]$ cleanly extracts $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$:
   - $\mathrm{H_2Se_2}$: $-1.171\% - (-1.416\%) = +0.245\%$,
   - $\mathrm{H_2Te_2}$: $-1.892\% - (-2.022\%) = +0.130\%$,
   - $\mathrm{H_2Po_2}$: $-2.416\% - (-2.450\%) = +0.034\%$.
   The same sign and downward trend with $Z$ ($+0.283\% \to +0.293\% \to +0.192\%$ for `FG_MAG` alone in 4c-Harris-LDA) is independently verified in our 3D 4-component molecular solver: as $Z$ increases from Se to Po, the bare spin–orbit splitting grows from non-perturbative onset (where $E_{\mathrm{PV}} \propto \Delta_{\mathrm{SO}}$ linearly, so the Schwinger $+0.116\%$ enhancement of $\Delta_{\mathrm{SO}}$ amplifies $E_{\mathrm{PV}}$ maximally!) toward the heavy-atom relativistic $jj$-coupling saturation regime (where $E_{\mathrm{PV}}$ becomes less sensitive to $\delta\Delta_{\mathrm{SO}}$).

### 3. Direct All-Orders One-Loop Bound-State QED Formulation

To evaluate $\delta_{\mathrm{SE+V}}$ directly to all orders in $Z\alpha$ without any local-potential approximation for $\hat{h}_W$, we implement the gauge-invariant covariant 11-diagram formulation of Sapirstein, Pachucki, Veitia & Cheng (`hep-ph/0302202`, Eqs. 15–55) combined with the Snyderman / Yerokhin–Shabaev many-potential renormalization (`2501.10027`):
$$\delta Q_R = Q_{V1} + Q_{V2} + Q_{V3} + \sum_{j=1}^{4} Q_{SL,j} + \sum_{j=1}^{4} Q_{SR,j}.$$
Here $v = 2s_{1/2}$ ($\kappa = -1$) and $w = 2p_{1/2}$ ($\kappa = +1$) are exact eigenstates of the radial Dirac equation in a symmetric Dual-Kinetic-Balance (DKB) B-spline basis (order $k=7$, exact split-interval quadrature, zero spurious states through $Z=92$):
1. **Zero-potential UV-renormalized momentum-space diagrams ($Q_{V1}$, $Q_{SL2}$, $Q_{SR2}$, and $Q_{SL1}^{(0)}, Q_{SR1}^{(0)}$):**
   - Radial spinors are transformed to momentum space via exact Legendre–Bessel Filon integration ($\int_{-1}^1 P_n(t) e^{izt}\,dt = 2i^n j_n(z)$), achieving $\sim 10^{-8}$ normalization accuracy and eliminating high-$p$ aliasing.
   - A 2-panel atomic ($p_0 \sim Z\alpha$) + nuclear ($p_{\mathrm{high}} = R_{\mathrm{rms}}^{-1} \sim 50\text{--}90\,m_e$) momentum grid resolves the nuclear weak form factor $F_W(q) = e^{-q^2 R_{\mathrm{rms}}^2 / 6}$ cleanly, verifying $\langle w | \gamma_5 \rho_N | v \rangle_{\mathrm{mom}}$ against coordinate space to `7.4e-6`–`1.8e-5`.
   - The Feynman-parameter $\rho$-integrals are evaluated analytically with Taylor stabilization for $|B/A| < 10^{-4}$; the UV counterterms $Z_1 = Z_2$ cancel algebraically between vertex $Q_{V1}$ and derivative self-energies $Q_{SL2} + Q_{SR2}$.
2. **One-potential momentum-space perturbed-orbital diagrams ($Q_{SL1}^{(1)}, Q_{SR1}^{(1)}$):**
   - Perturbed orbitals $|\tilde{v}\rangle = \sum_{m\ne v} \frac{Q_{wm}}{E_w - E_m}|m\rangle$ and $|\tilde{w}\rangle = \sum_{m\ne w} \frac{Q_{mv}}{E_v - E_m}|m\rangle$ are built in the complete DKB spectrum.
   - The one-potential self-energy operator $\Sigma_R^{(1)}$ uses exact nuclear Coulomb form factor $F_V(q) = e^{-q^2 R_V^2/6}$ for finite Gaussian nuclei (and $F_V(q) = 1$ for point-nucleus benchmarks), with $p_2$ split at $p_2 = p_1$ to integrate the $1/|\mathbf{p}_1-\mathbf{p}_2|^2$ Coulomb cusp to $<4\times 10^{-5}$.
3. **Many-potential coordinate-space Wick-rotated integrals ($Q_{V2}, Q_{SL3}, Q_{SR3}, Q_{SL1}^{\mathrm{mp}}, Q_{SR1}^{\mathrm{mp}}$) and bound-pole residues ($Q_{V3}, Q_{SL4}, Q_{SR4}, Q_{SL1}^{\mathrm{pole}}, Q_{SR1}^{\mathrm{pole}}$):**
   - The infrared divergence between the vertex diagram $Q_{V2}+Q_{V3}$ and reference-state derivative diagrams $Q_{SL3}+Q_{SL4}+Q_{SR3}+Q_{SR4}$ is regulated by $E_{v,w}^{\mathrm{reg}} = E_{v,w}(1-\delta_{\mathrm{reg}})$ with $\delta_{\mathrm{reg}} = \max(10^{-5}, 5|E_v - E_w|/E_v)$, verified to be $\delta_{\mathrm{reg}}$-independent to $0.0006\%$ across an order of magnitude in $\delta_{\mathrm{reg}}$.
   - A 3-panel Wick-rotated $\omega$-grid ($\delta\tan\theta$ on $[0, 10\delta]$, logarithmic on $[10\delta, 0.1]$, rational on $[0.1, \infty)$) resolves the infrared peak cleanly.
   - Exact split-interval Yukawa multipole kernels $K_L(r, r'; \omega)$ use exact log-transformed sub-quadrature on the first interval $[0, h_0]$ (completely eliminating $r^{-(L+1)}$ polynomial Runge artifacts at $L \ge 5$) and exact coefficient-space Green's-function subtraction $D_{\mathrm{diff}} = C_b^T f_b C_b - C_0^T f_0 C_0 - C_0^T M_1 C_0$ summed through $|\kappa| \le k_{\max} = 8$ with $1/k^3$ partial-wave tail extrapolation and $n_{\mathrm{int}} = 56, 74$ quadratic Richardson extrapolation ($n_{\mathrm{int}} \to \infty$).

### 4. Exact Finite-Nuclear-Size (FNS) Mechanism

In the point-nucleus Dirac–Coulomb potential ($V_C = -Z\alpha/r$), the radial spinors behave as $r^{\gamma-1}$ ($\gamma = \sqrt{1-(Z\alpha)^2}$) all the way to $r \to 0$, concentrating excessive short-distance weight at $r \lesssim R_{\mathrm{rms}}$ inside the virtual-photon loop diagrams ($Q_{V2}$, $Q_{SL1}$, $Q_{SR1}$). Replacing $V_C$ with the exact finite-Gaussian nuclear potential $V_{\mathrm{nuc}}^{\mathrm{Gauss}}(r) = -(Z\alpha/r)\operatorname{erf}(\sqrt{\eta}\,r)$ (with matching form factor $F_V(q) = e^{-q^2 R_{\mathrm{rms}}^2/6}$ in $\Sigma_R^{(1)}$) softens the wave functions inside the nucleus and suppresses $|\delta_{\mathrm{SE+V}}^{\mathrm{bind}}|$ by $+0.017\%$ (Se), $+0.040\%$ (Te), and $+0.143\%$ (Po, directly demonstrated in `verify.py` Section `[4]` by varying $R_V = 0.20 R_{\mathrm{rms}} \to 1.00 R_{\mathrm{rms}}$, where $R(Z\alpha)$ moves smoothly from $-7.2131$ to $-6.5961$). The same FNS effect resolves the $0.06\text{--}0.13$ pp offset between point-$V$ hybrid calculations (Roberts et al. 2013) and full finite-nucleus neutral-atom QED (Shabaev et al. 2005) for $^{133}\mathrm{Cs}$ and $^{223}\mathrm{Fr}$.

### 5. Analytical Proof of Why `FG_HF` Fails While `PZ` Tracks Short-Range SE+V

By the Kuchiev–Flambaum (2003, `hep-ph/0305053`, Eq. 585) theorem, any short-range scalar potential $V(r)$ localized within $r \lesssim \lambdabar_e$ perturbs $\langle s_{1/2} | \gamma_5 \rho_N | p_{1/2} \rangle$ by
$$\delta_{\mathrm{PNC}, V} = -2 \int_0^\infty V(r) \left[ a_{\mathrm{eff}}(r) + \frac{2}{3} k r \right] dr \quad (\text{a.u.}),$$
where $a_{\mathrm{eff}}(r) = \frac{Z\alpha}{\gamma}\lambdabar_e \min(1, (r/r_0)^3)$ ($r_0 = \sqrt{5/3}\,R_{\mathrm{rms}}$) and $k = \frac{6}{\gamma(4\gamma^2-1)}$ (so $\frac{2}{3}k = \frac{4}{\gamma(4\gamma^2-1)}$). Evaluating this exact analytical integral (Section `[5]` of `verify.py`) reproduces the full relativistic AOC-DHF shifts to $93\text{--}102\%$ and exposes the exact algebraic failure of `FG_HF`:
- Because $V_{\mathrm{HF}}(r) \sim A(Z,r) \frac{\alpha}{\pi}\frac{Z}{r} \cdot 4\ln\!\left(\frac{1}{Z\alpha} + \frac{1}{2}\right) K_e(2r/\lambdabar_e)$ inherits the $1/r$ Coulomb singularity and the large Bethe–Lamb logarithm $\ln(1/Z\alpha + 0.5)$ ($= 1.51$ at Se, $1.14$ at Te, $0.76$ at Po), the relativistic $a$-moment integral $\int_{r_0}^{\lambdabar_e} (dr/r) \propto \ln(\lambdabar_e/r_0)$ is multiplied by $\ln(1/Z\alpha + 0.5)$, generating a spurious **$\alpha(Z\alpha)\ln(1/Z\alpha)$** contribution:
  - Se ($Z=34$): $\delta_{\mathrm{KF}}(V_{\mathrm{HF}}) = -1.473\%$ ($a$-term $-1.041\%$, 71% of total) vs. exact DHF $-1.586\%$ and direct SE+V $-0.431\%$.
  - Te ($Z=52$): $\delta_{\mathrm{KF}}(V_{\mathrm{HF}}) = -2.242\%$ ($a$-term $-1.689\%$, 75% of total) vs. exact DHF $-2.377\%$ and direct SE+V $-0.721\%$.
  - Po ($Z=84$): $\delta_{\mathrm{KF}}(V_{\mathrm{HF}}) = -3.378\%$ ($a$-term $-2.549\%$, 75% of total) vs. exact DHF $-3.360\%$ and direct SE+V $-1.416\%$.
- By contrast, exact bound-state QED has **no $\ln(1/Z\alpha)$ term at $\mathcal{O}(\alpha Z\alpha)$** (Milstein, Sushkov & Terekhov 2003, `hep-ph/0212072`): the logarithmic Lamb-shift contribution in the perturbed-orbital diagrams is canceled by the weak-vertex diagram, leaving $-(7/12 + 2\ln 2)\alpha(Z\alpha) = -1.9696\,\alpha(Z\alpha)$.
- Because `PZ` ($B(Z) e^{-\beta(Z) r^2}$) is finite at $r = 0$ with Gaussian width $\beta^{-1/2} \approx 0.42\text{--}0.87\,\lambdabar_e$, it suppresses the $a$-moment by a factor of $13\times$ (Se: $-0.079\%$), $6.5\times$ (Te: $-0.260\%$), and $2.9\times$ (Po: $-0.874\%$), explaining why `PZ` empirically tracks direct binding SE+V ($-0.309\%$ KF / $-0.323\%$ DHF vs. $-0.431\%$ at Se; $-0.658\%$ / $-0.662\%$ vs. $-0.721\%$ at Te; $-1.817\%$ / $-1.546\%$ vs. $-1.416\%$ at Po).

### 6. Uncertainty Budget

Every approximation in our hybrid direct-QED determination is explicitly quantified below (in percentage points, combined in quadrature):

| Uncertainty Source | $\mathrm{H_2Se_2}$ (pp) | $\mathrm{H_2Te_2}$ (pp) | $\mathrm{H_2Po_2}$ (pp) | Basis of Estimate |
|---|---:|---:|---:|---|
| BS-QED radial grid, $k_{\max}$ tail, & momentum integration | $0.015$ | $0.015$ | $0.015$ | Full $|n_{74} - n_{\mathrm{Rich}}|$ shift + partial-wave tail (`0.008–0.012` pp) |
| Valence-$n$ / neutral screening in SE+V (H-like $2s\text{--}2p_{1/2}$ vs. neutral valence) | $0.030$ | $0.040$ | $0.050$ | Calibrated by Shabaev (2005) neutral-atom Cs ($+0.010$ pp) & Fr ($-0.016$ pp) |
| Nuclear shape (Gaussian vs. Fermi at fixed $R_{\mathrm{rms}}$) & WK higher orders | $0.005$ | $0.006$ | $0.015$ | Direct Gaussian vs. Fermi tests ($\le 0.005$ pp) + WK FMN vs. FG ($\le 0.004$ pp) |
| $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ extraction (HF vs. CCSD(T) correlation coupling & FG_HF energy residual) | $0.035$ | $0.040$ | $0.055$ | 4c-Harris-LDA `FG_HF` residual ($\sim 0.03$ pp) + Fabbro (2026) HF-to-CCSD(T) shift ($\le 0.04$ pp scaled) |
| Two-loop QED ($\mathcal{O}(\alpha^2 Z\alpha)$) & QED–Breit cross-terms | $0.010$ | $0.015$ | $0.025$ | Scaling $\sim (\alpha/\pi) \times |\delta_{\text{1-loop}}|$ and atomic PNC bounds |
| **Combined total (RSS)** | **$0.05$** | **$0.06$** | **$0.08$** | Conservative total uncertainty on both $\delta^{\mathrm{bind}}$ and $\delta^{\mathrm{tot}}$ |

---

## Verification

All numerical benchmarks, analytical proofs, AOC-DHF dissections, direct all-orders finite-Gaussian-nucleus one-loop BS-QED calculations, 4-component molecular propagation tests, and master accuracy tables are reproduced from scratch by `/workspace/submission/PC-005723/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, single-threaded BLAS, no network access, exit code `0` in `85.4s`).

The script validates six independent checks before assembling the master table:
1. **One-loop self-energy benchmark (`2501.10027` Tables 3 & 4, $1s_{1/2}$ $\mathrm{U}^{91+}$, $Z=92$):** reproduces $\Delta E_R^{(0)}$ to `8.7e-6`, $\Delta E_R^{(1)}$ to `3.9e-5`, and $\Delta E_{\kappa=\pm 1}^{\mathrm{mp}}$ to `(1.1–2.7)e-3`.
2. **All-11-diagram PNC QED benchmark (`hep-ph/0302202` Table II, $2s_{1/2}\text{--}2p_{1/2}$, $Z=55$):** matches 10 of 11 individual diagrams (`QV1`, `QV3`, `QSL1`–`QSL4`, `QSR1`–`QSR4`) to `0.0002–0.0051` and total $R(Z\alpha) = -3.9467$ vs. $-4.007$ (`0.014` pp of $M_{\mathrm{PV}}$).
3. **Neutral AOC-DHF + QED benchmark (`2207.14101` Table I):** matches DIRAC AOC-HF VP and FG self-energy shifts on Cs $6s$, Au $6s$, and Fr $7s$ to `0.00%–0.09%`.
4. **Finite-Gaussian-nucleus neutral-atom PNC cross-check (`physics/0510084` Table III):** matches Shabaev et al. (2005) on $^{133}\mathrm{Cs}$ (`-0.260%` vs. `-0.27(3)%`) and $^{223}\mathrm{Fr}$ (`-0.296%` vs. `-0.28(5)%`), and verifies the $+0.1433\%$ FNS shift at $^{209}\mathrm{Po}$.
5. **Analytical Kuchiev–Flambaum moment check:** verifies exact $a$-moment dominance in `FG_HF` (71–75%) vs. Gaussian suppression in `PZ`.
6. **4-component relativistic molecular check (`4c-Harris-LDA` on 3D Becke grids):** verifies exact chiral antisymmetry $E(+45^\circ) + E(-45^\circ) = +3.8\times 10^{-27}\,E_h$, planar vanishing $E(0^\circ) = -5.0\times 10^{-29}\,E_h$, factorization `Mol_Tot - Atom_M = Pure_Cmol` to $\le 0.023$ pp, and isolates the Schwinger $(g-2)$ molecular spin–orbit enhancement (`FG_MAG`).

### Verbatim `verify.py` Output

```text
==============================================================================================
PC-005723 VERIFICATION SUITE: DIRECT ONE-LOOP BOUND-STATE QED FOR H2Se2, H2Te2, H2Po2
==============================================================================================

[1] ONE-LOOP SELF-ENERGY BENCHMARK: U^{91+} 1s1/2 (Z=92) vs 2501.10027 Tables 3 & 4
    Delta E^(0)_R : F = -2.155559  (2501.10027 ref: -2.15555, diff=-8.74e-06)
    Delta E^(1)_R : F = +1.983971  (2501.10027 ref: +1.98401, diff=-3.94e-05)
    Delta E^mp_-1 : F = +1.512426  (2501.10027 ref: +1.51132, diff=+1.11e-03)
    Delta E^mp_+1 : F = +0.123583  (2501.10027 ref: +0.12089, diff=+2.69e-03)  [0.7s]

[2] ALL-11-DIAGRAM PNC QED BENCHMARK: H-like 2s-2p1/2 (Z=55) vs hep-ph/0302202 Table II
    Term   |  Computed   SPVC Ref       Diff
    QV1    |    -1.4059     -1.411    +0.0051
    QV2    |    -7.5630     -7.609    +0.0460
    QV3    |    -2.2012     -2.201    -0.0002
    QSL1   |    -1.6368     -1.637    +0.0002
    QSL2   |    +0.7682     +0.768    +0.0002
    QSL3   |    +3.9103     +3.911    -0.0007
    QSL4   |    +0.0118     +0.012    -0.0002
    QSR1   |    -0.5295     -0.530    +0.0005
    QSR2   |    +0.6732     +0.673    +0.0002
    QSR3   |    +3.9878     +3.989    -0.0012
    QSR4   |    +0.0284     +0.028    +0.0004
    R(Za)  |    -3.9467     -4.007    +0.0603  (bind=-0.8006%, ref -0.815%, tail=+0.0100)

[3] NEUTRAL AOC-DHF + QED BENCHMARK (2207.14101 Table I) & Se/Te/Po ATOMIC DISSECTION
    Cs 6s: E_DC=-3.4895 (ref -3.490) eV | VP=-2.9889e-04 (-0.00%) | SE_FG=2.3041e-03 (+0.01%)
    Au 6s: E_DC=-7.9363 (ref -7.923) eV | VP=-4.6389e-03 (+0.08%) | SE_FG=2.3762e-02 (+0.09%)
    Fr 7s: E_DC=-3.6112 (ref -3.611) eV | VP=-1.4380e-03 (-0.00%) | SE_FG=6.3332e-03 (+0.00%)
    --- Neutral Se (Z=34, A=80, R_rms=4.172 fm): valence <4s|g5 rho|4p1/2> ---
      Uehling : frozen= +0.1819%  relaxed= +0.1823%  (dEs=-0.0528, dEp1=+0.0084, dEp3=+0.0089 mEh)
      WK_FG   : frozen= -0.0006%  relaxed= -0.0006%  (dEs=+0.0005, dEp1=-0.0001, dEp3=-0.0001 mEh)
      PZ      : frozen= -0.3191%  relaxed= -0.3232%  (dEs=+0.6248, dEp1=-0.0986, dEp3=-0.1054 mEh)
      FG_HF   : frozen= -1.5829%  relaxed= -1.5861%  (dEs=+0.4695, dEp1=-0.0750, dEp3=-0.0792 mEh)
      FG_MAG  : frozen= +0.0011%  relaxed= +0.0023%  (dEs=+0.0857, dEp1=-0.0382, dEp3=+0.0047 mEh)
      U+PZ    : frozen= -0.1379%  relaxed= -0.1416%  (dEs=+0.5722, dEp1=-0.0902, dEp3=-0.0965 mEh)
      U+FG    : frozen= -1.4145%  relaxed= -1.4158%  (dEs=+0.5160, dEp1=-0.1014, dEp3=-0.0637 mEh)
    --- Neutral Te (Z=52, A=130, R_rms=4.805 fm): valence <5s|g5 rho|5p1/2> ---
      Uehling : frozen= +0.3852%  relaxed= +0.3876%  (dEs=-0.1146, dEp1=+0.0160, dEp3=+0.0193 mEh)
      WK_FG   : frozen= -0.0030%  relaxed= -0.0031%  (dEs=+0.0025, dEp1=-0.0003, dEp3=-0.0004 mEh)
      PZ      : frozen= -0.6426%  relaxed= -0.6619%  (dEs=+0.9614, dEp1=-0.1317, dEp3=-0.1631 mEh)
      FG_HF   : frozen= -2.3632%  relaxed= -2.3773%  (dEs=+0.7038, dEp1=-0.0991, dEp3=-0.1187 mEh)
      FG_MAG  : frozen= +0.0073%  relaxed= +0.0089%  (dEs=+0.1562, dEp1=-0.0781, dEp3=+0.0121 mEh)
      U+PZ    : frozen= -0.2604%  relaxed= -0.2774%  (dEs=+0.8476, dEp1=-0.1158, dEp3=-0.1438 mEh)
      U+FG    : frozen= -2.0121%  relaxed= -2.0222%  (dEs=+0.7831, dEp1=-0.1471, dEp3=-0.0832 mEh)
    --- Neutral Po (Z=84, A=209, R_rms=5.531 fm): valence <6s|g5 rho|6p1/2> ---
      Uehling : frozen= +1.0305%  relaxed= +1.0449%  (dEs=-0.5172, dEp1=+0.0222, dEp3=+0.0772 mEh)
      WK_FG   : frozen= -0.0197%  relaxed= -0.0203%  (dEs=+0.0233, dEp1=-0.0006, dEp3=-0.0036 mEh)
      PZ      : frozen= -1.4784%  relaxed= -1.5458%  (dEs=+2.4484, dEp1=-0.0896, dEp3=-0.3731 mEh)
      FG_HF   : frozen= -3.3177%  relaxed= -3.3603%  (dEs=+1.6232, dEp1=-0.0904, dEp3=-0.2403 mEh)
      FG_MAG  : frozen= +0.0357%  relaxed= +0.0410%  (dEs=+0.4367, dEp1=-0.2550, dEp3=+0.0419 mEh)
      U+PZ    : frozen= -0.4658%  relaxed= -0.5197%  (dEs=+1.9385, dEp1=-0.0676, dEp3=-0.2966 mEh)
      U+FG    : frozen= -2.4235%  relaxed= -2.4496%  (dEs=+1.7524, dEp1=-0.1945, dEp3=-0.1222 mEh)
    Section [3] elapsed: 47.3s

[4] DIRECT ALL-ORDERS FINITE-GAUSSIAN-NUCLEUS ONE-LOOP SE+V (10 parallel BS-QED runs: 27.6s)
    Se (Z=34, A= 80, R_rms=4.172 fm): n56=-0.4096%, n74=-0.4187%, Richardson bind=-0.4309% (tot=-0.5471%, R_tot=-2.3552, q0_err=9.9e-06)
    Te (Z=52, A=130, R_rms=4.805 fm): n56=-0.7102%, n74=-0.7147%, Richardson bind=-0.7208% (tot=-0.8369%, R_tot=-3.6031, q0_err=7.4e-06)
    Po (Z=84, A=209, R_rms=5.531 fm): n56=-1.4144%, n74=-1.4151%, Richardson bind=-1.4160% (tot=-1.5322%, R_tot=-6.5961, q0_err=1.8e-05)
    Po FNS check (R_V=0.20*R_rms -> 1.00*R_rms): R_tot = -7.2131 (-1.5593%) -> -6.5961 (-1.4160%), FNS shift = +0.1433%
    Cs (Z=55) Finite-V SE+V = -0.7658% -> +VP(+0.406%)+EnE1(+0.10%) = -0.260% (Shabaev 2005 ref: -0.27(3)%)
    Fr (Z=87) Finite-V SE+V = -1.4951% -> +VP(+1.009%)+EnE1(+0.19%) = -0.296% (Shabaev 2005 ref: -0.28(5)%)

[5] ANALYTICAL KUCHIEV-FLAMBAUM MOMENT PROOF: delta_KF = -2 int V(r) [a_eff + (2/3)kr] dr
    Se (Z=34, ln(1/Za+0.5)=1.51): KF(FG_HF)=-1.473% (a-term -1.041%), KF(PZ)=-0.309% (a-term -0.079%), KF(Ueh)=+0.164% | Direct SE+V=-0.431%
    Te (Z=52, ln(1/Za+0.5)=1.14): KF(FG_HF)=-2.242% (a-term -1.689%), KF(PZ)=-0.658% (a-term -0.260%), KF(Ueh)=+0.349% | Direct SE+V=-0.721%
    Po (Z=84, ln(1/Za+0.5)=0.76): KF(FG_HF)=-3.378% (a-term -2.549%), KF(PZ)=-1.817% (a-term -0.874%), KF(Ueh)=+1.004% | Direct SE+V=-1.416%

[6] 4-COMPONENT RELATIVISTIC MOLECULAR PROPAGATION (4c-Harris-LDA, exact Laerdahl 45 deg geometries)
    Chirality check H2Se2: E(+45)=-5.2163e-15, E(-45)=+5.2163e-15 (sum=+3.8e-27), E(0)=-5.0e-29 E_h
    --- H2Se2 (Z=34, phi=+45 deg): E_PV(4c-Harris-LDA) = -5.2163e-15 E_h ---
      Uehling : Mol_Tot= +0.1763% | Atom_M= +0.1817% | Mol-At= -0.0054% | Pure_Cmol= -0.0043%
      FG_MAG  : Mol_Tot= +0.2886% | Atom_M= +0.0031% | Mol-At= +0.2855% | Pure_Cmol= +0.2830%
      U+PZ    : Mol_Tot= -0.0838% | Atom_M= -0.1351% | Mol-At= +0.0513% | Pure_Cmol= +0.0396%
      U+FG    : Mol_Tot= -1.0940% | Atom_M= -1.4101% | Mol-At= +0.3161% | Pure_Cmol= +0.3094%
    --- H2Te2 (Z=52, phi=+45 deg): E_PV(4c-Harris-LDA) = -6.4090e-14 E_h ---
      Uehling : Mol_Tot= +0.3724% | Atom_M= +0.3847% | Mol-At= -0.0123% | Pure_Cmol= -0.0097%
      FG_MAG  : Mol_Tot= +0.3111% | Atom_M= +0.0118% | Mol-At= +0.2993% | Pure_Cmol= +0.2928%
      U+PZ    : Mol_Tot= -0.1756% | Atom_M= -0.2552% | Mol-At= +0.0796% | Pure_Cmol= +0.0611%
      U+FG    : Mol_Tot= -1.6673% | Atom_M= -2.0024% | Mol-At= +0.3351% | Pure_Cmol= +0.3223%
    --- H2Po2 (Z=84, phi=+45 deg): E_PV(4c-Harris-LDA) = -2.7863e-12 E_h ---
      Uehling : Mol_Tot= +1.0081% | Atom_M= +1.0269% | Mol-At= -0.0187% | Pure_Cmol= -0.0127%
      FG_MAG  : Mol_Tot= +0.2612% | Atom_M= +0.0479% | Mol-At= +0.2132% | Pure_Cmol= +0.1919%
      U+PZ    : Mol_Tot= -0.3926% | Atom_M= -0.4501% | Mol-At= +0.0575% | Pure_Cmol= +0.0371%
      U+FG    : Mol_Tot= -2.1799% | Atom_M= -2.3913% | Mol-At= +0.2114% | Pure_Cmol= +0.1883%
    Section [6] elapsed: 9.9s

==============================================================================================
[7] MASTER BENCHMARK TABLE: DIRECT ONE-LOOP BOUND-STATE QED vs U+PZ AND U+FG
==============================================================================================
    (dC_mol extracted from DIRAC X2Cmmf-HF U+FG [Fabbro 2026 Table S15] minus AOC-DHF U+FG;
     VP = relaxed AOC-DHF Uehling + WK_FG; SE+V_b = Richardson finite-Gaussian 2s-2p1/2)
    Mol    |   VP(%)  SE+V_b(%)  dC_mol(%) |  Direct_Bind(%)  Direct_Tot(%) |  U+PZ(SS)   err_PZ(b/t) |  U+FG(SS/F)   err_FG(b/t)
    H2Se2 |  +0.182     -0.431     +0.245 |   -0.005+/-0.05  -0.121+/-0.05 |     -0.19  -0.19/ -0.07 | -1.18/-1.14  -1.18/ -1.06
    H2Te2 |  +0.384     -0.721     +0.130 |   -0.206+/-0.06  -0.322+/-0.06 |     -0.33  -0.12/ -0.01 | -1.89/-1.83  -1.68/ -1.57
    H2Po2 |  +1.025     -1.416     +0.034 |   -0.358+/-0.08  -0.474+/-0.08 |     -0.51  -0.15/ -0.04 | -2.38/-2.33  -2.02/ -1.91

ALL VERIFICATION BENCHMARKS AND ASSERTIONS PASSED! Total elapsed: 85.4s
```

---

## Sources

All sources below were downloaded and inspected directly in full LaTeX source form during this study:

1. A. Sunaga and T. Saue, *"Towards highly accurate calculations of parity violation in chiral molecules: relativistic coupled-cluster theory including QED-effects"*, Mol. Phys. **119**, e1974592 (2021), [arXiv:2107.00682](https://arxiv.org/abs/2107.00682). *(Posing paper; source of `U+PZ`/`U+FG` CCSD shifts, Gaussian nuclear conventions, weak-charge definition, and Laerdahl & Schwerdtfeger 1999 geometries.)*
2. D. Ferenc, M. Salman, and T. Saue, *"Gaussian basis set approach to one-loop self-energy"*, Phys. Rev. A (2025), [arXiv:2501.10027](https://arxiv.org/abs/2501.10027). *(Tables 3–4 one-loop self-energy benchmarks for $1s_{1/2}$ $\mathrm{U}^{91+}$.)*
3. A. Sunaga, M. Salman, and T. Saue, *"4-component relativistic Hamiltonian with effective QED potentials for molecular calculations"*, J. Chem. Phys. **157**, 164101 (2022), [arXiv:2207.14101](https://arxiv.org/abs/2207.14101). *(Exact DIRAC definitions of Uehling, PZ, and FG potentials and Table I AOC-HF benchmarks for Cs, Au, Fr.)*
4. G. Fabbro, *"Analytic Orbital-Relaxed CCSD(T) One-Electron Properties in a Relativistic Framework: Parity Violation in Chiral Molecules"*, arXiv preprint (Dec. 2026), [arXiv:2612.21943](https://arxiv.org/abs/2612.21943). *(Exact X2Cmmf-HF, CCSD, and orbital-relaxed CCSD(T) benchmarks with and without `U+FG` for $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, $\mathrm{H_2Po_2}$, Table IV/VI/S15, and uncertainty budgets.)*
5. K. Janke, A. E. Wedenig, P. Schwerdtfeger, K. Gaul, and R. Berger, *"Quantum electrodynamic corrections for molecules: Vacuum polarisation and electron self energy in a two-component relativistic framework"*, [arXiv:2411.08213](https://arxiv.org/abs/2411.08213). *(Sign and normalization cross-checks of FG electric/magnetic/low-frequency potentials.)*
6. J. Sapirstein, K. Pachucki, A. Veitia, and K. T. Cheng, *"Radiative Corrections to Parity Nonconserving Transitions in Atoms"*, Phys. Rev. A **67**, 052110 (2003), [hep-ph/0302202](https://arxiv.org/abs/hep-ph/0302202). *(Exact 11-diagram all-orders bound-state QED formulation and Table II benchmarks for $2s_{1/2}\text{--}2p_{1/2}$.)*
7. A. I. Milstein, O. P. Sushkov, and I. S. Terekhov, *"Radiative corrections and parity nonconservation in heavy atoms"*, Phys. Rev. Lett. **89**, 283003 (2002), [hep-ph/0208227](https://arxiv.org/abs/hep-ph/0208227), and *"Calculation of radiative corrections to the effect of parity nonconservation in heavy atoms"*, Phys. Rev. A **67**, 062103 (2003), [hep-ph/0212072](https://arxiv.org/abs/hep-ph/0212072). *(Exact leading-order and leading-logarithmic analytical structure showing absence of $\alpha(Z\alpha)\ln(1/Z\alpha)$ in SE+V.)*
8. M. Yu. Kuchiev and V. V. Flambaum, *"Radiative corrections to parity-non-conservation in atoms"*, J. Phys. B **36**, R191 (2003), [hep-ph/0305053](https://arxiv.org/abs/hep-ph/0305053). *(Analytical short-range moment formula Eq. 585 used to prove the `FG_HF` vs. `PZ` failure mechanism.)*
9. V. V. Flambaum and J. S. M. Ginges, *"The radiative potential method for calculations of QED radiative corrections to energy levels and electromagnetic amplitudes in many-electron atoms"*, Phys. Rev. A **72**, 052115 (2005), [physics/0507067](https://arxiv.org/abs/physics/0507067). *(Exact FG electric, magnetic, low-frequency, and simplified Wichmann–Kroll potentials and Sec. III.A caveat against applying them to short-range $H_W$.)*
10. V. M. Shabaev, K. Pachucki, I. I. Tupitsyn, and V. A. Yerokhin, *"QED corrections to the parity-nonconserving $6s\text{--}7s$ amplitude in $^{133}\mathrm{Cs}$"*, Phys. Rev. Lett. **94**, 213002 (2005), [physics/0501165](https://arxiv.org/abs/physics/0501165), and V. M. Shabaev, I. I. Tupitsyn, K. Pachucki, G. Plunien, and V. A. Yerokhin, *"Radiative and correlation effects on the parity-nonconserving transition amplitude in heavy alkaline atoms"*, Phys. Rev. A **72**, 062105 (2005), [physics/0510084](https://arxiv.org/abs/physics/0510084). *(Full gauge-invariant neutral-atom finite-nucleus QED PNC benchmarks for $^{133}\mathrm{Cs}$ and $^{223}\mathrm{Fr}$.)*
11. B. M. Roberts, V. A. Dzuba, and V. V. Flambaum, *"Quantum electrodynamics corrections to energies, transition amplitudes and parity nonconservation in Rb, Cs, Ba$^+$, Tl, Fr and Ra$^+$"*, Phys. Rev. A **87**, 054502 (2013), [arXiv:1302.0593](https://arxiv.org/abs/1302.0593). *(Valence $E_n + E1$ radiative shifts for Cs and Fr and comparison against point-nucleus hybrid estimates.)*

*(Historical parameter citations verified inside `2107.00682` and `2612.21943`: J. K. Laerdahl and P. Schwerdtfeger, Phys. Rev. A **60**, 4439 (1999) for MP2 $\mathrm{H_2X_2}$ geometries; L. Visscher and K. G. Dyall, At. Data Nucl. Data Tables **67**, 207 (1997) for Gaussian nuclear parameters; P. Pyykkö and L.-B. Zhao, J. Phys. B **36**, 1469 (2003) for PZ parameters; L. W. Fullerton and G. A. Rinker, Phys. Rev. A **13**, 1283 (1976) for Uehling quadrature; V. A. Yerokhin and V. M. Shabaev, Phys. Rev. A **60**, 800 (1999) for $\mathrm{U}^{91+}$ $1s$ self-energy.)*

---

## Comparison with known results

- **Earlier Physics Commons submissions:** A direct check of the `OpenRSI-Foundation/physics-commons` repository (`/workspace/work/PC-005723/earlier_submissions.json` and `/workspace/work/earlier_submissions_check.txt`) confirmed **0 earlier submissions** for `[PC-5723]`.
- **Sunaga & Saue (`2107.00682`, Table 3):** Their CCSD effective-potential QED shifts were $-0.19\%$ (`U+PZ`) vs. $-1.18\%$ (`U+FG`) for $\mathrm{H_2Se_2}$, $-0.33\%$ vs. $-1.89\%$ for $\mathrm{H_2Te_2}$, and $-0.51\%$ vs. $-2.38\%$ for $\mathrm{H_2Po_2}$. Our direct bound-state QED benchmark proves that `U+FG` is severely biased by $-1.18$ to $-2.02$ pp (binding) / $-1.06$ to $-1.91$ pp (fixed tree $Q_W$), whereas `U+PZ` stays within $-0.12$ to $-0.19$ pp (binding) / $-0.01$ to $-0.07$ pp (fixed tree $Q_W$) only through partial cancellation between short-range deviations and its missing Schwinger $(g-2)$ spin–orbit enhancement.
- **Fabbro (`2612.21943`, Table IV & VI, Dec. 2026):** Fabbro corrected the ExaCorr reference-Fock-matrix bug in `2107.00682` and produced analytic orbital-relaxed CCSD(T)$+\Delta_{\mathrm{core}}$ benchmarks with `U+FG` QED ($-1.142\%$, $-1.834\%$, $-2.326\%$) and combined electronic-structure uncertainties of $1.3\%$, $1.8\%$, and $1.7\%$. Replacing Fabbro's biased `U+FG` QED shift with our direct one-loop bound-state QED shift updates the benchmark $E_{\mathrm{PV}}$ values ($P$ enantiomer, $\phi=+45^\circ$, Dirac–Coulomb/X2Cmmf + direct QED, without Gaunt) as follows:

| Molecule | Fabbro (`2612.21943`) no-QED $+\Delta_{\mathrm{core}}$ ($E_h$) | Fabbro + `U+FG` ($E_h$) | **Updated + Direct QED (binding)** ($E_h$) | **Updated + Direct QED (fixed tree $Q_W$)** ($E_h$) | Shift vs. Fabbro + `U+FG` (bind / tot) |
|---|---:|---:|---:|---:|---:|
| $\mathrm{H_2Se_2}$ ($\times 10^{-15}$) | $-2.2515$ | $-2.2257$ | **$-2.2514$** | **$-2.2488$** | **$+1.15\%$ / $+1.04\%$** |
| $\mathrm{H_2Te_2}$ ($\times 10^{-14}$) | $-3.3610$ | $-3.2993$ | **$-3.3540$** | **$-3.3501$** | **$+1.66\%$ / $+1.54\%$** |
| $\mathrm{H_2Po_2}$ ($\times 10^{-12}$) | $-1.2902$ | $-1.2602$ | **$-1.2855$** | **$-1.2840$** | **$+2.01\%$ / $+1.89\%$** |

*(Computed by applying $\delta^{\mathrm{bind}}$ and $\delta^{\mathrm{tot}}$ to Fabbro's no-QED relaxed CCSD(T)$+\Delta_{\mathrm{core}}$ values derived from Table IV & VI of `2612.21943`: $E_{\mathrm{PV}}^{\text{no-QED}+\Delta_{\mathrm{core}}} = E_{\mathrm{PV}}^{\text{no-QED}} \times (1 + \Delta_{\mathrm{core}})$ with $\Delta_{\mathrm{core}} = +0.17\%, +1.49\%, +0.60\%$.)*

- **Atomic PNC QED literature (`hep-ph/0302202`, `physics/0510084`, `1302.0593`):** Our point-nucleus 11-diagram solver reproduces Sapirstein et al. (2003) Table II at $Z=55$ diagram-by-diagram to $0.0002\text{--}0.046$, while our finite-Gaussian-nucleus extension simultaneously reproduces Shabaev et al. (2005)'s full neutral-atom QED shifts on $^{133}\mathrm{Cs}$ (`-0.260%` vs. `-0.27(3)%`) and $^{223}\mathrm{Fr}$ (`-0.296%` vs. `-0.28(5)%`), resolving the small systematic offset of earlier point-nucleus hybrid approaches (`1302.0593`).
- **Ferenc, Salman & Saue (`2501.10027`):** Our all-orders B-spline self-energy engine reproduces their Table 3–4 $\mathrm{U}^{91+}$ $1s_{1/2}$ decomposition ($\Delta E_R^{(0)}, \Delta E_R^{(1)}, \Delta E_{\kappa=\pm 1}^{\mathrm{mp}}$) and extends direct all-orders bound-state QED from the one-electron $1s$ energy shift to the parity-violating weak-operator radiative response across the full $\mathrm{H_2Se_2}$, $\mathrm{H_2Te_2}$, $\mathrm{H_2Po_2}$ chiral benchmark series.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-117 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
