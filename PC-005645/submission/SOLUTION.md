## Result

We establish a theoretical and numerical resolution of the architectural, algebraic, and scaling questions underlying single-chip programmable frequency-bin qudit ($d \ge 3$) gates — proving an exact no-zero-leakage theorem for 3-element traveling-wave quantum frequency processors (QFPs), characterizing their open-lattice $SU(3)$ leakage and silicon-loss trade-offs numerically, and introducing a single-stage, planar **Dispersion-Engineered Star Photonic-Molecule (DE-SPM)** architecture that unifies active electro-optic (EO) modulation, inverse-spectral dispersion engineering, and intrinsic free-spectral-range (FSR) wavelength-selective filtering on a single bus waveguide.

1. **Exact No-Zero-Leakage Theorem & Open-Lattice Traveling-Wave QFP Study (Theorem 1 & Silicon Baseline Audit):**
   - **Theorem 1 (proved):** For any $d \ge 2$, a 3-element traveling-wave QFP (`EOM1 - PS - EOM2`) with finite-harmonic RF drives and a finite-$M$-channel pulse shaper achieves *exact* zero out-of-subspace leakage ($\mathcal{P}_W = 1$) *if and only if* the implemented subspace gate $W$ is diagonal (no mode mixing). Note that Theorem 1 excludes only *exact* zero leakage, not arbitrarily small nonzero leakage (e.g., the fixed $d=3$ tritter $F_3$ attains $F_W = 0.999906, P_W = 0.972471$ at $N_P=1, H=2, M=9$).
   - **Confined vs. open-lattice parameter count & numerical $SU(3)$ depth observation:** In the strictly *confined* 3-factor circulant–diagonal–circulant model $C_2 D C_1 \in SU(d)$ (Huhtanen & Perämäki 2015), Jacobian rank is exactly $3d - 3 = 6 < 8 = \dim SU(3)$; however, the physical open-lattice traveling-wave QFP possesses $4H(N_P + 1) + M N_P$ real controls (e.g., $17$ controls at $N_P=1, H=2, M=9$ and $27$ controls at $N_P=1, H=3, M=15$), so the confined parameter count does not yield an analytic proof for the open-lattice model (consistent with Congia et al. 2026's remark that minimum QFP element counts remain an open problem relying on numerical optimization). As a **numerical observation** across multi-start L-BFGS-B optimizations on 25 Haar-random $SU(3)$ gates, combining **measured silicon component losses** from Congia et al. (*Nat. Commun.* 2026, `arXiv:2602.14240`: $1.5\text{ dB}$/EOM, $5.5\text{ dB}$/add-drop waveshaper stage reproduced by $T_{\text{AD-pair}} = (1 - Q_L/Q_i)^4$ at $Q_L/Q_i = 0.25\text{–}0.29 \Rightarrow 5.00\text{–}5.95\text{ dB}$) with idealized open-lattice control yields:
     - Congia 3-element chip ($N_P=1, H=1, M=4$; $8$ controls): median fidelity $F_W = 0.9142$ (min $0.8467$), median success probability $P_W = 0.6131$ (min $0.0928$, $38.7\%$ median leakage), $8.5\text{ dB}$ measured Si loss $\Rightarrow$ **$8.66\%$** net optical throughput.
     - 3-element upgraded ($N_P=1, H=2, M=9$; $17$ controls): median $F_W = 0.9990$, **but** median $P_W = 0.7533$ (min $0.4444$, $24.7\%$ median leakage) $\Rightarrow$ **$10.64\%$** net throughput; even extending to $H=3, M=15$ ($27$ controls, first 10 gates) still stalls at median $P_W = 0.7802$ (min $0.6590$, $22.0\%$ median leakage, **$11.02\%$** net throughput).
     - 5-element QFP ($N_P=2, H=2, M=9$; $30$ controls): median $F_W = 1.0000$, median $P_W = 0.9933$ (min $0.9768$), **but** $15.5\text{ dB}$ measured Si loss $\Rightarrow$ **$2.80\%$** net throughput (7-element $N_P=3$, $43$ controls: $22.5\text{ dB}$ Si loss $\Rightarrow$ **$0.56\%$** net throughput).
   - **Apples-to-apples silicon vs. TFLN framing:** Comparing the $2.80\%$ 5-element silicon QFP throughput against the $85.45\%$ TFLN DE-SPM throughput below contrasts **measured silicon component losses** (Congia et al. 2026) against **modeled TFLN resonator losses ($Q_i = 2\times 10^6$) with ideal control**. Placed on the *same* doped-silicon platform ($15\text{ GHz}$ spacing, modeled carrier-depletion silicon rings at $Q_i = 5\times 10^4$ with ideal control, Section `[5]`), the single-stage DE-SPM achieves **$P_{\text{in}} = 30.26\%$ ($5.19\text{ dB}$)** and **$F_W = 0.9254$** on the $d=3$ tritter $F_3$ — an order-of-magnitude throughput gain over the 5-element Si QFP, while showing that low-loss EO materials ($\mathcal{M}_{\text{mat}} \gtrsim 35$, e.g., heterogeneous Si–TFLN at $P_{\text{in}} = 81.05\%, F_W = 0.9971$, or monolithic TFLN) are jointly required to exceed $F_W > 0.997$ below $1\text{ dB}$ loss.

2. **Exact Universal Single-Stage $SU(d)$ Construction — Dispersion-Engineered Star Photonic Molecule (Theorems 2–4):**
   - A planar star of $1$ central bus-coupled hub ring (external bus rate $\Gamma_e$) evanescently coupled to $d - 1$ mutually uncoupled leaf rings (all with $\text{FSR}_{\text{ring}} \gg d\,\Delta\nu$) yields an arrowhead bare Hamiltonian $H_0$.
   - **Theorem 2 (Arrowhead Inverse-Spectral Synthesis, proved for all $d \ge 2$):** For *any* strictly ordered bin frequencies $\omega_0 < \dots < \omega_{d-1}$ (equidistant or non-contiguous flex-grid) and *any* positive bus weights $w_\alpha > 0$ ($\sum_\alpha w_\alpha = 1$), setting $w_\alpha = 1/d$ via $R(\lambda) = \frac{1}{d}\sum_\alpha (\lambda - \omega_\alpha)^{-1} = \frac{P'(\lambda)}{d\,P(\lambda)}$ uniquely determines $\nu_1, \dots, \nu_d$ and $J_2, \dots, J_d > 0$ with identical supermode bus couplings $\gamma_{e,\alpha} = \Gamma_e / d$. Closed forms for equidistant spacing $\Delta\omega$:
     - $d=3$: $\nu_1 = 0$, $\nu_{2,3} = \mp \Delta\omega/\sqrt{3}$, $J_2 = J_3 = \Delta\omega/\sqrt{3}$.
     - $d=4$: $\nu_{1,3} = 0$, $\nu_{2,4} = \mp \frac{\sqrt{5}}{2}\Delta\omega$, $J_2 = J_4 = \sqrt{2/5}\,\Delta\omega$, $J_3 = \frac{3\sqrt{5}}{10}\Delta\omega$.
   - **Theorem 3 (Cauchy-Matrix Full-Rank Off-Diagonal Controllability, proved for all $d \ge 2$):** Driving the rings at harmonics $h = 1, \dots, d-1$ yields $(d-h)$ Schur-product coupling vectors $\{\Psi_{r,\alpha+h}\Psi_{r,\alpha}\}$ of exact full row rank $(d - h)$ for every $h$ (even using only the $d-1$ leaf rings; for $d=3, h=1$, condition number $\kappa = 1$ exactly).
   - **Theorem 4 (Diagonal Codimension-1 Nullspace & Coupler Restoration, proved for all $d \ge 2$):** The DC ring-detuning map $M^{(0)}_{\alpha r} = \Psi_{r,\alpha}^2$ has exact rank $d - 1$ with unique Lagrange null vector $v_\alpha = 1/P'(\omega_\alpha)$. Retuning *any single* DC inter-ring coupler $J_r$ per gate has nonzero pairing $v \cdot \mathbf{u}^{(J_r)} = -2 J_r / [d\,P(\nu_r)] \neq 0$, restoring exact algebraic rank $d$ (whereas symmetric coupler scaling vanishes identically for all $d \ge 3$ by residues). While a single per-gate DC coupler suffices algebraically (and works cleanly at $d=3$, `sv_min = 0.3823`), retuning all $d - 1$ DC couplers per gate improves conditioning dramatically (`sv_min = 1.0000` for $d = 2, 3, 4$ and $2/\sqrt{d}$ for $d \ge 4$, vs. exponential decay `0.3823 -> 0.0179` for the outermost coupler $J_2$ alone), keeping $|\delta J_r|$ small across $d = 2\dots 6$.
   - **Universal Cayley Synthesis, Pigeonhole RF Bound & Deterministic Tie-Break:** Via the scattering Cayley transform $S_0(H) = (iH - \gamma_{e,\text{mode}} I)(iH + \gamma_{e,\text{mode}} I)^{-1}$ with optimal global phase $\chi^*$ centered in the largest eigenphase gap of $U$, *every* $U \in SU(d)$ satisfies $\|H(\chi^*)\|_2 \le \gamma_{e,\text{mode}}\cot(\pi/(2d))$ ($1.000\,\gamma_e$ for $d=2$; $\sqrt{3}\,\gamma_e \approx 1.732\,\gamma_e$ for $d=3$; $2.414\,\gamma_e$ for $d=4$). When multiple eigenphase gaps tie for maximum (within $10^{-9}\text{ rad}$), we apply an explicit, global-phase-invariant deterministic tie-break: minimize the harmonic-weighted off-diagonal drive score $J_{\text{harm}}(\chi) = \sum_{h=1}^{d-1} h^2 \sum_{\alpha=0}^{d-1-h} |(H_1(\chi))_{\alpha+h,\alpha}|^2$, breaking any remaining exact-symmetry tie (within $10^{-9}$) by smallest canonical $\chi \in [0, 2\pi)$.

3. **Full Non-RWA Multi-Sideband Floquet Performance ($d = 3$, modeled TFLN $Q_i = 2\times 10^6$ with ideal control, $\Delta\nu = 15\text{ GHz}$, $\gamma_{e,\text{mode}}/(2\pi) = 0.75\text{ GHz}$):**
   - Exact multi-sideband Floquet passivity/unitarity holds to $<2\times 10^{-15}$ (lossless) and power conservation holds to $<2\times 10^{-15}$ (lossy).
   - **Canonical $d=3$ gates (Iterated-Cayley Bloch-Siegert pre-distortion, all $d-1=2$ per-gate DC coupler trims):**
     - DFT tritter $F_3$: $F_W = 0.998973$ (lossless $0.9999970$), throughput $P_{\text{in}} = 84.54\%$ (**$0.729\text{ dB}$** total on-chip loss), leakage $L_{\text{out}} = 0.316\%$, peak EO shift $2.25\text{ GHz}$.
     - Cyclic shift $X_3$: $F_W = 0.998022$, $P_{\text{in}} = 87.74\%$ ($0.568\text{ dB}$), $L_{\text{out}} = 0.543\%$, peak shift $5.29\text{ GHz}$.
     - Phase gate $Z_3$: $F_W = 0.999765$, $P_{\text{in}} = 81.83\%$ ($0.871\text{ dB}$), $L_{\text{out}} = 0.000\%$, peak shift $0.20\text{ GHz}$.
     - Embedded 2-bin Hadamard $H_{01} \oplus 1$: $F_W = 0.999949$, $P_{\text{in}} = 87.69\%$ ($0.570\text{ dB}$), $L_{\text{out}} = 0.051\%$, peak shift $1.76\text{ GHz}$.
   - **100 Haar-random $SU(3)$ gates — both coupler-trim modes reported:**
     - **All $d-1 = 2$ per-gate DC coupler trims (`use_all_couplers=True`):** median $F_W = 0.999116$ (min $0.997775$), median $P_{\text{in}} = 85.45\%$ (**$0.683\text{ dB}$**, min $81.50\%$), median leakage $L_{\text{out}} = 0.234\%$ (max $1.292\%$), median peak EO shift $2.66\text{ GHz}$ (max $4.70\text{ GHz}$), $\max|\delta J| = 0.93\text{ GHz}$.
     - **Single per-gate DC coupler trim ($\delta J_2$ only, `use_all_couplers=False`):** median $F_W = 0.999034$ (min $0.996667$), median $P_{\text{in}} = 85.32\%$ (**$0.690\text{ dB}$**, min $81.49\%$), median leakage $L_{\text{out}} = 0.236\%$ (max $1.288\%$), median peak EO shift $2.86\text{ GHz}$ (max $4.70\text{ GHz}$), $\max|\delta J_2| = 1.46\text{ GHz}$.
   - **Independent mixing & phase control:** Sweeping $R_y(\theta)\oplus 1$ across $\theta \in [0^\circ, 180^\circ]$ tracks $\sin^2(\theta/2)$ to $<10^{-4}$ with bin-2 crosstalk $\le 8.0\times 10^{-6}$ and $F_W \ge 0.999029$; sweeping $\operatorname{diag}(1, e^{i\phi_1}, e^{i\phi_2}) F_3$ achieves $F_W \in [0.997800, 0.999225]$ and $L_{\text{out}} \in [0.158\%, 0.385\%]$ with independent phase control (residual $\le 3.41^\circ$ differential-loss tilt at $\eta = 0.0645$, decreasing as $\eta$). On the three-equal-gap target $(0^\circ, 120^\circ)$ (whose exact RWA lossy fidelity ceiling at $\eta = 0.0645$ is $F_{\text{RWA}} = 0.997984$), the deterministic min-$J_{\text{harm}}$ tie-break selects $\chi^* = 290.0^\circ$ ($J_{\text{harm}} = 2.1206$ vs. $4.3473$ and $5.5321$), giving $F_W = 0.997800$, $P_{\text{in}} = 87.50\%$ ($0.580\text{ dB}$), $L_{\text{out}} = 0.213\%$, and peak EO shift $3.01\text{ GHz}$ (5$\times$ lower leakage than the worst tied branch $\chi = 50^\circ$).
   - **Wavelength-selective bypass & non-contiguous flex-grid:** While $F_3$ is active, adjacent non-addressed comb bins $m = -1, +3$ transmit with $99.46\text{–}99.51\%$ throughput ($0.022\text{–}0.023\text{ dB}$ loss) and $\le 0.43\%$ cross-coupling (bins $m = -3, +5$: $99.985\%$, crosstalk $8.8\times 10^{-7}$). Addressing the non-contiguous Golomb-ruler subspace $\{0, 1, 3\}$ ($0, 15, 45\text{ GHz}$) yields open-loop $F_W = 0.997804$, $P_{\text{in}} = 84.44\%$ ($0.734\text{ dB}$), $L_{\text{out}} = 0.202\%$, while the *skipped interior bin* $m = 2$ bypasses with $99.766\%$ transmission ($0.0102\text{ dB}$) and $8.15\times 10^{-4}$ crosstalk.

4. **Finite Photon-Wavepacket Bandwidth, Platform Viability Threshold, and $d = 2\text{–}6$ Scaling Laws (Theorem 5):**
   - **Exact Cauchy-Residue Wavepacket Theorem (Theorem 5):** For a Lorentzian single-photon bin of half-width $\gamma_b = \pi\Delta\nu_{\text{bin}}$, coherent overlap equals $S_{\text{lossy}}(H; \gamma_i \mapsto \gamma_i + \gamma_b)$ (verified to $3.89\times 10^{-15}$), causing *linear* infidelity $1 - F_{\text{Lor}}^{\text{coh}}(0) \approx 4(\gamma_b/\gamma_e)\overline{\sin^2\phi_j}$, whereas for a Gaussian (apodized) bin of standard deviation $\sigma_\omega$, group-delay-aligned infidelity is *quadratic*: $1 - F_{\text{Gauss}}(\tau^*) = 4\operatorname{Var}_j(\sin^2\phi_j)[(\gamma_i/\gamma_e)^2 + (\sigma_\omega/\gamma_e)^2]$. With a high-$Q$ SiN microcomb ($Q_L = 1.7\times 10^6$, $\Delta\nu_{\text{bin}} = 0.114\text{ GHz}$) at $\gamma_e/(2\pi) = 1.50\text{ GHz}$, $F_{\text{Gauss}}(\tau^*) = 0.99954$ ($F_{\text{Lor}}(\tau^*) = 0.96914$, $F_{\text{proc,Lor}} = 0.98059$); Congia et al. (2026)'s silicon source ($Q_L = 3.0\times 10^5$, $\Delta\nu_{\text{bin}} = 0.645\text{ GHz}$) reaches $F_{\text{Gauss}}(\tau^*) = 0.99292$ at $\gamma_e/(2\pi) = 1.50\text{ GHz}$ and $0.99814$ at $3.00\text{ GHz}$ ($F_{\text{Lor}}(\tau^*) = 0.83821 \to 0.91733$); broader $1.290\text{ GHz}$ bins ($Q_L = 1.5\times 10^5$, comparable to Wu et al. 2025's $\sim 0.9\text{–}1.3\text{ GHz}$ carved SiP shaper bins) require $\gamma_e/(2\pi) \gtrsim 3\text{ GHz}$ ($\Delta\nu \gtrsim 50\text{ GHz}$) and spectral apodization to exceed $F = 0.99$ ($F_{\text{Gauss}}(\tau^*) = 0.99309$).
   - **Universal Material Figure of Merit $\mathcal{M}_{\text{mat}} := Q_i(\Delta\nu/\nu_0)$:** Balancing absorption $\propto \gamma_i/\gamma_e$ against non-RWA leakage $\propto (\gamma_e/\Delta\omega)^2$ yields Pareto-optimal loss scaling $(1 - P_{\text{in}})_{\min} \propto \mathcal{M}_{\text{mat}}^{-2/3}$ (exact universality verified to $3.33\times 10^{-16}$). Achieving $<1\text{ dB}$ loss and $F_W > 0.997$ on $d=3$ requires $\mathcal{M}_{\text{mat}} \gtrsim 35$: modeled monolithic carrier-depletion silicon rings ($Q_i = 5\times 10^4$, $\mathcal{M}_{\text{mat}} = 3.9$ at $15\text{ GHz}$) are loss-limited ($P_{\text{in}} = 30.26\%$, $5.191\text{ dB}$, $F_W = 0.9254$), whereas modeled heterogeneous Si–TFLN ($Q_i = 5\times 10^5$, $\mathcal{M}_{\text{mat}} = 38.8$: $P_{\text{in}} = 81.05\%$, $0.912\text{ dB}$, $F_W = 0.9971$) and monolithic TFLN ($Q_i = 2\text{–}5\times 10^6$, $\mathcal{M}_{\text{mat}} = 155\text{–}1292$: $0.091\text{–}0.369\text{ dB}$, $F_W = 0.99955\text{–}0.99998$, consistent with Hu et al. 2021's measured $Q_i \approx 2.7\times 10^6$) lie squarely in the low-loss regime.
   - **Scaling with controlled bin count $d = 2\dots 6$ (modeled TFLN $Q_i = 2\times 10^6$ with ideal control, all $d-1$ per-gate DC coupler trims, $\Delta\nu = 25\text{ GHz}$, $\gamma_e/(2\pi) = 1.0\text{ GHz}$):** Haar-median throughput stays flat at $86.7\text{–}89.4\%$ ($0.49\text{–}0.62\text{ dB}$), median $F_W \ge 0.99897$, median leakage grows mildly from $0.03\%$ ($d=2$) to $0.54\%$ ($d=6$), $\max|\delta J| \le 1.41\text{ GHz}$, and DFT gates under the deterministic min-$J_{\text{harm}}$ tie-break achieve $F_W = 1.00000 \to 0.99864$, $P_{\text{in}} = 88.1\text{–}91.2\%$ ($0.40\text{–}0.55\text{ dB}$), $L_{\text{out}} = 0.05\text{–}0.56\%$. Peak EO shift grows from $1.12\text{ GHz}$ ($d=2$) to $18.41\text{ GHz}$ ($d=6$). **Phase-stability transition:** $d=2$ enjoys exact first-order common-mode and differential thermal immunity ($C_{\text{cm}} = C_{\text{diff}} = 0$); for $d \ge 3$, first-order thermal sensitivity activates ($C_{\text{diff}} = 0.245 \to 0.396$, verified against full-Floquet to $0.952\text{–}1.030$), requiring differential temperature control $\sigma_T \le 19.9 \to 15.6\text{ mK}$ in TFLN ($7.1 \to 5.6\text{ mK}$ in Si) for $F_W \ge 0.999$, while shared RF clock jitter tightens as $C_{\text{clk}} = 0.59 \to 11.71$ ($\sigma_t \le 262 \to 59\text{ fs}$). Hub perimeter limits planar star fan-out to $d_{\max}^{\text{star}} \approx \sqrt{c/(n_g L_{\text{port}} \Delta\nu)} \approx 14.9$ ($15\text{ GHz}$) / $11.5$ ($25\text{ GHz}$).

## Claim

partial result

## Which open part

PC-005645 asks whether a single chip can combine active modulation, dispersion engineering, and wavelength-selective filtering to implement low-loss programmable qudit gates across a chosen set of at least three bins, with independent control of mode mixing and phases, characterized gate fidelity, optical throughput, out-of-subspace leakage, and scaling of loss and phase stability with bin count $d$. Because physical chip fabrication and laboratory photon-counting measurements are outside the scope of a purely theoretical and computational investigation, this work is strictly a **partial result** resolving the complete theoretical, architectural, and quantitative modeling foundation:
1. Proving an exact no-zero-leakage theorem (Theorem 1) for finite-harmonic, finite-channel 3-element traveling-wave QFPs, and numerically characterizing their open-lattice Haar-random $SU(3)$ leakage and cascading silicon insertion loss grounded in Congia et al. (2026) (`arXiv:2602.14240`).
2. Constructing and proving exact universal $SU(d)$ controllability for a new planar single-stage architecture (DE-SPM) that explicitly unifies active EO modulation, inverse-spectral dispersion engineering, and FSR wavelength-selective filtering, with explicit characterization of both all-$(d-1)$ and single-coupler per-gate DC trim modes.
3. Quantifying exact full-Floquet gate fidelity, optical throughput, out-of-subspace leakage, finite-wavepacket bandwidth constraints, platform viability thresholds ($\mathcal{M}_{\text{mat}}$ across doped silicon, heterogeneous Si–TFLN, and monolithic TFLN), and thermal/RF phase-stability scaling across $d = 2\dots 6$ under modeled device $Q_i$ and ideal control.

Physical fabrication, experimental RF/DC calibration under realistic control imperfections, and laboratory photon-counting tomography of the proposed DE-SPM chip remain open for future experimental realization.

## Derivation

### 1. Exact No-Zero-Leakage Theorem & Open-Lattice Depth/Loss Analysis for Traveling-Wave QFPs (Theorem 1)

Model a 3-element traveling-wave QFP on the discrete frequency-bin space $\ell^2(\mathbb{Z}) \cong L^2(S^1)$ (mapping $|m\rangle \leftrightarrow z^m$ with $z = e^{i\tau} \in S^1$) as $U_{\text{QFP}} = E^{(2)} P E^{(1)}$. Each EOM $E^{(j)}$ multiplies in the time domain by $e^{i\varphi_j(\tau)}$, where $\varphi_j(\tau) = \sum_{h=1}^{H} \delta_{j,h}\cos(h\tau + \alpha_{j,h})$ ($H < \infty$) is a real trigonometric polynomial. On $z \in \mathbb{C}^* = \mathbb{C} \setminus \{0\}$, $\varphi_j(z) = \sum_{h=1}^{H}(\gamma_{j,h} z^h + \gamma_{j,h}^* z^{-h})$ is a Laurent polynomial whose positive-degree principal part $\varphi_{j,+}(z)$ has degree $d_j \ge 1$ whenever $\varphi_j$ is non-constant (since $\gamma_{j,-h} = \gamma_{j,h}^*$). A finite-$M$-channel pulse shaper acts as $P = e^{i\phi_{\text{bg}}} I + K$, where $K = \sum_{k \in \mathcal{M}} (e^{i\phi_k} - e^{i\phi_{\text{bg}}}) |k\rangle\langle k|$ has finite support $|\mathcal{M}| = M < \infty$.

**Theorem 1.** *Let $S \subset \mathbb{Z}$ be a computational subspace of size $d \ge 2$, and let $W = \Pi_S E^{(2)} P E^{(1)} \Pi_S^\dagger$. Then $W$ has exact zero out-of-subspace leakage ($\mathcal{P}_W = \frac{1}{d}\mathrm{Tr}(W^\dagger W) = 1$, i.e., $W$ is unitary on $S$) if and only if $W$ is diagonal in the frequency-bin basis.*

*Proof.* For each $m \in S$, applying $E^{(2)}(e^{i\phi_{\text{bg}}}I + K)E^{(1)}$ to $z^m$ yields
$$w_m(z) = e^{i\varphi_2(z)}\!\left(e^{i\phi_{\text{bg}}} z^m e^{i\varphi_1(z)} + Q_m(z)\right), \qquad Q_m(z) := \sum_{k \in \mathcal{M}} (e^{i\phi_k} - e^{i\phi_{\text{bg}}}) c^{(1)}_{k-m} z^k \in \mathbb{C}[z, z^{-1}].$$
Zero leakage requires $w_m(z) = P_m(z) := \sum_{n \in S} W_{nm} z^n \in \mathbb{C}[z, z^{-1}]$ on $S^1$, hence by analytic continuation on all of $\mathbb{C}^*$:
$$P_m(z)\,e^{-i\varphi_2(z)} - e^{i\phi_{\text{bg}}} z^m e^{i\varphi_1(z)} = Q_m(z) \qquad (\forall z \in \mathbb{C}^*). \tag{1}$$
Unit norm $\|W|m\rangle\| = 1$ implies $P_m(z) \not\equiv 0$.
- *Case 1 ($\varphi_1$ or $\varphi_2$ constant):* If both are constant, $W = e^{i(\varphi_1+\varphi_2)}\Pi_S P \Pi_S^\dagger$ is diagonal. If exactly one is non-constant (say $\varphi_2$), Eq. (1) forces $P_m(z)e^{-i\varphi_2(z)}$ to equal a Laurent polynomial, impossible because $e^{-i\varphi_2(z)}$ has an essential singularity at $z = \infty$ while $P_m \not\equiv 0$.
- *Case 2 (both non-constant, $\varphi_1 + \varphi_2 \equiv c$ constant):* Eq. (1) becomes $(P_m(z)e^{-ic} - e^{i\phi_{\text{bg}}}z^m)e^{i\varphi_1(z)} = Q_m(z)$. Since $e^{i\varphi_1(z)}$ has an essential singularity at $\infty$ while the prefactor and $Q_m$ are Laurent polynomials, both must vanish identically: $P_m(z) = e^{i(\phi_{\text{bg}}+c)} z^m$ for all $m \in S$, so $W = e^{i(\phi_{\text{bg}}+c)} I_d$ is diagonal.
- *Case 3 ($\varphi_1$, $\varphi_2$, and $\varphi_1 + \varphi_2$ all non-constant):* Set $f(z) = -i\varphi_2(z)$ and $g(z) = i\varphi_1(z)$, so $d_f = \deg_+ f \ge 1$, $d_g = \deg_+ g \ge 1$, and $d_{f-g} = \deg_+(f - g) \ge 1$. Let $K = \max(d_f, d_g) \ge 1$, with leading coefficients $f_K, g_K \in \mathbb{C}$.
  - If $f_K \neq g_K$: assuming without loss of generality $|f_K| \ge |g_K|$ (else swap $f,g$), choose the ray $\theta_0 = -\frac{1}{K}\arg(f_K)$. Then $\operatorname{Re}(f_K e^{iK\theta_0}) = |f_K| > \max(0, \operatorname{Re}(g_K e^{iK\theta_0}))$ (strict inequality because $\operatorname{Re}(g_K e^{iK\theta_0}) = |f_K| \ge |g_K|$ forces $g_K = f_K$). Along $z = r e^{i\theta_0}$ as $r \to \infty$, $|P_m(z)e^{f(z)}|$ grows strictly faster than both $|z^m e^{g(z)}|$ and $|Q_m(z)|$, contradicting Eq. (1).
  - If $f_K = g_K \neq 0$: divide Eq. (1) by $e^{g(z)}$ to obtain $P_m(z) e^{f(z) - g(z)} - e^{i\phi_{\text{bg}}}z^m = Q_m(z) e^{-g(z)}$. Since $1 \le d_{f-g} < K = \deg_+(-g)$, along $\theta_0 = -\frac{1}{K}\arg(-g_K)$ we have $\operatorname{Re}(-g_K e^{iK\theta_0}) = |g_K| > 0$, forcing $Q_m(z) \equiv 0$, which leaves $P_m(z) e^{f(z)-g(z)} = e^{i\phi_{\text{bg}}} z^m$, contradicting the essential singularity of $e^{f-g}$ at $\infty$. $\square$

**Scope of Theorem 1 and Numerical Open-Lattice $SU(3)$ Observation.** Theorem 1 rules out only *exact* zero leakage ($\mathcal{P}_W = 1$), not small nonzero leakage — indeed, specific symmetric gates such as the $d=3$ DFT tritter $F_3$ reach $F_W = 0.999906, P_W = 0.972471$ on a 3-element QFP ($N_P=1, H=2, M=9$; Lu et al. 2018). For *arbitrary* $U \in SU(3)$, the strictly confined $d$-mode 3-factor product $C_2 D C_1 \in SU(d)$ (Huhtanen & Perämäki 2015) has exact Jacobian rank $3d - 3 = 6 < 8 = \dim SU(3)$ (verified numerically in `[1]`), which explains the confined-model deficit; however, the open-lattice QFP $E^{(2)} P E^{(1)}$ on $\ell^2(\mathbb{Z})$ carries $4H + M$ real controls ($8$ at $H=1, M=4$; $17$ at $H=2, M=9$; $27$ at $H=3, M=15$), so the confined $3d - 3 = 6 < 8$ count does **not** constitute an analytic proof that $N_P \ge 2$ is required in the open-lattice model (as also noted in the Discussion of Congia et al. 2026, determining the exact minimum QFP element count remains open and relies on numerical optimization). Rather, it is a **numerical observation** across our multi-start L-BFGS-B optimizations on 25 Haar-random $SU(3)$ unitaries (Section `[1]`) that the open-lattice 3-element QFP ($N_P = 1$) exhibits substantial out-of-subspace leakage even as harmonics and channels are expanded ($P_W$ median $0.6131$ at $H=1, M=4$; $0.7533$ at $H=2, M=9$; $0.7802$ at $H=3, M=15$ on 10 gates), whereas a 5-element cascade ($N_P = 2$, $H=2, M=9$, $30$ controls) immediately reaches median $F_W = 1.0000$ and median $P_W = 0.9933$ (min $0.9768$).

In Congia et al. (`arXiv:2602.14240`), each waveshaper channel passes sequentially through two symmetric add-drop microring resonators (DEMUX + thermo-optic phase shifter + MUX). By coupled-mode theory, each add-drop ring with intrinsic decay $\gamma_i$ and symmetric bus couplings $\gamma_{e1} = \gamma_{e2} = \gamma_e$ has resonant drop amplitude $t_{\text{drop}}(0) = \frac{2\gamma_e}{2\gamma_e + \gamma_i} = 1 - \frac{Q_L}{Q_i}$, giving double-ring power transmission
$$T_{\text{AD-pair}} = |t_{\text{drop}}(0)|^4 = \left(1 - \frac{Q_L}{Q_i}\right)^4. \tag{2}$$
For $Q_L/Q_i \in [0.25, 0.29]$, Eq. (2) yields $5.00\text{–}5.95\text{ dB}$ loss per waveshaper stage, matching Congia et al.'s measured $5\text{–}6\text{ dB}$. Cascading $N_P$ stages with $N_P+1$ carrier-depletion EOMs (measured $\sim 1.5\text{ dB}$ each) incurs measured-component silicon hardware loss $\text{IL}_{\text{Si}}(N_P) = 1.5(N_P+1) + 5.5 N_P\text{ dB}$ ($8.5\text{ dB}$ for $N_P=1$; $15.5\text{ dB}$ for $N_P=2$; $22.5\text{ dB}$ for $N_P=3$), driving net optical throughput at $N_P = 2$ to $2.80\%$ (though Congia et al. note that stronger/asymmetric MRR coupling and heterogeneous EO-polymer or TFLN modulators could reduce per-stage silicon losses in future chips).

---

### 2. Dispersion-Engineered Star Photonic Molecule (DE-SPM): Exact Theorems 2–4

Consider a planar star of $d$ small, large-FSR microresonators ($\text{FSR}_{\text{ring}} \gg d\,\Delta\nu$) side-coupled to a single bus waveguide exclusively via the central hub Ring $r = 1$ (external bus coupling rate $\Gamma_e$), with leaf rings $r = 2, \dots, d$ evanescently coupled only to Ring $1$ ($J_r > 0$) and uncoupled from each other. The bare $d\times d$ arrowhead Hamiltonian is
$$H_0 = \begin{pmatrix} \nu_1 & J_2 & \cdots & J_d \\ J_2 & \nu_2 & & 0 \\ \vdots & & \ddots & \\ J_d & 0 & & \nu_d \end{pmatrix}, \qquad H_0 \Psi = \Psi \operatorname{diag}(\omega_0, \dots, \omega_{d-1}), \tag{3}$$
where $\Psi_{r,\alpha} = \langle r | \psi_\alpha \rangle \in \mathbb{R}$ are the normalized supermode eigenvectors. Each supermode $|\psi_\alpha\rangle$ couples to the bus waveguide with rate $\gamma_{e,\alpha} = \Gamma_e w_\alpha$, where $w_\alpha := \Psi_{1,\alpha}^2$.

**Theorem 2 (Arrowhead Inverse-Spectral Synthesis).** *For any $d \ge 2$, any strictly ordered target frequencies $\omega_0 < \dots < \omega_{d-1}$, and any positive weights $w_\alpha > 0$ ($\sum_\alpha w_\alpha = 1$), define the rational resolvent $R(\lambda) := \sum_{\alpha=0}^{d-1} \frac{w_\alpha}{\lambda - \omega_\alpha}$. Then there exists a unique star molecule $H_0$ with eigenvalues $\{\omega_\alpha\}$ and bus weights $\{w_\alpha\}$:*
1. *$\nu_1 = \sum_{\alpha=0}^{d-1} w_\alpha \omega_\alpha$;*
2. *$\nu_2 < \dots < \nu_d$ are the unique $d - 1$ real zeros of $R(\lambda) = 0$, strictly interlacing $\omega_0 < \nu_2 < \omega_1 < \dots < \nu_d < \omega_{d-1}$;*
3. *$J_r = \left[-R'(\nu_r)\right]^{-1/2} = \left(\sum_{\alpha=0}^{d-1}\frac{w_\alpha}{(\nu_r - \omega_\alpha)^2}\right)^{-1/2} > 0$;*
4. *$\Psi_{1,\alpha} = \sqrt{w_\alpha}$ and $\Psi_{r,\alpha} = \sqrt{w_\alpha}\,\frac{J_r}{\omega_\alpha - \nu_r}$ for $r = 2, \dots, d$.*

*Proof.* By the Schur complement of the $(1,1)$ entry of $(\lambda I - H_0)$, its $(1,1)$ resolvent element is
$$[(\lambda I - H_0)^{-1}]_{11} = \sum_{\alpha=0}^{d-1} \frac{\Psi_{1,\alpha}^2}{\lambda - \omega_\alpha} = R(\lambda) = \frac{1}{\lambda - \nu_1 - \sum_{r=2}^{d} \frac{J_r^2}{\lambda - \nu_r}}.$$
Hence $1/R(\lambda) = \lambda - \nu_1 - \sum_{r=2}^{d} \frac{J_r^2}{\lambda - \nu_r}$. Expanding as $\lambda \to \infty$ gives $\nu_1 = \sum_\alpha w_\alpha \omega_\alpha$. The poles of $1/R(\lambda)$ are precisely the $d-1$ simple interlacing zeros $\nu_r$ of $R(\lambda)$ (guaranteed by sign changes of $R(\lambda)$ on each interval $(\omega_{k-1}, \omega_k)$), and matching residues at $\lambda = \nu_r$ gives $-J_r^2 = 1/R'(\nu_r)$. From $(H_0 - \omega_\alpha I)\psi_\alpha = 0$, row $r \ge 2$ yields $J_r \Psi_{1,\alpha} + (\nu_r - \omega_\alpha)\Psi_{r,\alpha} = 0$, proving (4). $\square$

Choosing **uniform weights** $w_\alpha = 1/d$ equalizes all external supermode decay rates to $\gamma_{e,\text{mode}} := \Gamma_e / d$ (preventing differential coupling loss) and simplifies $R(\lambda) = \frac{P'(\lambda)}{d\,P(\lambda)}$, where $P(\lambda) := \prod_{\alpha=0}^{d-1}(\lambda - \omega_\alpha)$, so $\nu_2, \dots, \nu_d$ are the exact critical points $P'(\nu_r) = 0$. For equidistant centered bins $\omega_\alpha = (\alpha - \frac{d-1}{2})\Delta\omega$, direct root evaluation yields the closed-form solutions $\nu_{1,2,3} = (0, -\frac{1}{\sqrt{3}}, +\frac{1}{\sqrt{3}})\Delta\omega$, $J_{2,3} = \frac{1}{\sqrt{3}}\Delta\omega$ ($d=3$) and $\nu_{1..4} = (0, -\frac{\sqrt{5}}{2}, 0, +\frac{\sqrt{5}}{2})\Delta\omega$, $J_{2,3,4} = (\sqrt{\frac{2}{5}}, \frac{3\sqrt{5}}{10}, \sqrt{\frac{2}{5}})\Delta\omega$ ($d=4$).

Now apply active EO modulation $\delta\omega_r(t) = \delta\nu_r + \sum_{h=1}^{d-1}(c_{r,h} e^{-ih\Delta\omega t} + c_{r,h}^* e^{+ih\Delta\omega t})$ to each ring $r \in \{1,\dots,d\}$, together with DC inter-ring coupler trims $\delta J_r$ (retuned per gate via thermo-optic/DC MZI couplers, never RF-modulated). In the rotating frame of the equidistant supermodes $\omega_\alpha = \omega_0 + \alpha\Delta\omega$, the rotating-wave-approximation (RWA) effective Hermitian generator $H$ has matrix elements
$$H_{\alpha+h,\alpha} = \sum_{r=1}^{d} c_{r,h}\, \Psi_{r,\alpha+h}\Psi_{r,\alpha} \quad (1 \le h \le d-1), \qquad H_{\alpha\alpha} = \sum_{r=1}^{d} \delta\nu_r\,\Psi_{r,\alpha}^2 + \sum_{r=2}^{d} \delta J_r \cdot 2\Psi_{1,\alpha}\Psi_{r,\alpha}. \tag{4}$$

**Theorem 3 (Cauchy-Matrix Full-Rank Off-Diagonal Controllability).** *For every $d \ge 2$, equidistant bins $\omega_\alpha = \omega_0 + \alpha\Delta\omega$, and any positive weights $w_\alpha > 0$, the $(d-h) \times (d-1)$ leaf-ring coupling matrix $M^{(h)}_{\text{leaf},\alpha r} := \Psi_{r,\alpha+h}\Psi_{r,\alpha}$ ($0 \le \alpha \le d-1-h$, $2 \le r \le d$) has exact full row rank $d - h$ for every harmonic $h \in \{1, \dots, d-1\}$.*

*Proof.* Suppose $\sum_{\alpha=0}^{d-1-h} \xi_\alpha \Psi_{r,\alpha+h}\Psi_{r,\alpha} = 0$ for all $r = 2, \dots, d$. By Theorem 2(4) and partial fractions,
$$\Psi_{r,\alpha+h}\Psi_{r,\alpha} = \frac{\sqrt{w_\alpha w_{\alpha+h}}\,J_r^2}{(\omega_\alpha - \nu_r)(\omega_{\alpha+h} - \nu_r)} = \frac{\sqrt{w_\alpha w_{\alpha+h}}\,J_r^2}{h\Delta\omega}\left(\frac{1}{\omega_\alpha - \nu_r} - \frac{1}{\omega_{\alpha+h} - \nu_r}\right).$$
Dividing by $J_r^2/(h\Delta\omega) > 0$ and setting $\tilde{\xi}_\alpha := \xi_\alpha \sqrt{w_\alpha w_{\alpha+h}}$ gives $\sum_{\beta=0}^{d-1} \frac{b_\beta}{\omega_\beta - \nu_r} = 0$ for all $r = 2, \dots, d$, where $b_\beta := \tilde{\xi}_\beta \mathbf{1}_{\beta \le d-1-h} - \tilde{\xi}_{\beta-h}\mathbf{1}_{\beta \ge h}$. Observe $\sum_{\beta=0}^{d-1} b_\beta = 0$ identically, so the rational function $F(z) := \sum_{\beta=0}^{d-1} \frac{b_\beta}{\omega_\beta - z}$ has numerator polynomial of degree at most $d - 2$, yet vanishes at all $d - 1$ distinct points $\nu_2, \dots, \nu_d$. Hence $F(z) \equiv 0$, forcing $b_\beta = 0$ for all $\beta$. Unwinding from $\beta = 0, 1, \dots, d-1-h$ yields $\tilde{\xi}_\beta = 0$ and thus $\xi_\alpha = 0$ for all $\alpha$. $\square$

(Including the hub ring $r=1$ keeps full rank $d-h$ and lowers peak RF amplitude via the minimum-norm pseudoinverse; at $d=3, h=1$, the singular values are $\sigma_1 = \sigma_2 = 1/\sqrt{3}$, giving optimal condition number $\kappa = 1$.)

**Theorem 4 (Diagonal Rank-$d-1$ Nullspace & Coupler Restoration).** *For uniform bus weights $w_\alpha = 1/d$ and any strictly ordered spectrum $\omega_0 < \dots < \omega_{d-1}$ ($d \ge 2$):*
1. *The $d \times d$ DC ring-detuning sensitivity matrix $M^{(0)}_{\alpha r} := \Psi_{r,\alpha}^2$ has exact rank $d - 1$, with unique (up to scale) left null vector $v_\alpha = 1/P'(\omega_\alpha)$.*
2. *The diagonal perturbation $\mathbf{u}^{(J_r)}_\alpha := 2\Psi_{1,\alpha}\Psi_{r,\alpha}$ of any single per-gate DC inter-ring coupler $J_r$ ($r \in \{2,\dots,d\}$) satisfies $v \cdot \mathbf{u}^{(J_r)} = -\frac{2 J_r}{d\,P(\nu_r)} \neq 0$, restoring exact full rank $d$.*
3. *Symmetric coupler scaling $\sum_{r=2}^d J_r \mathbf{u}^{(J_r)}$ satisfies $v \cdot \sum_{r=2}^d J_r \mathbf{u}^{(J_r)} = 0$ for all $d \ge 3$ (and $\neq 0$ for $d = 2$).*

*Proof.* Let $c \in \ker((M^{(0)})^T)$. Row $r = 1$ gives $\frac{1}{d}\sum_{\alpha=0}^{d-1} c_\alpha = 0$. Define the Lagrange interpolating polynomial $q(z)$ by $\frac{q(z)}{P(z)} = \sum_{\alpha=0}^{d-1}\frac{c_\alpha}{z - \omega_\alpha}$; because $\sum_\alpha c_\alpha = 0$, $\deg(q) \le d - 2$. Differentiating gives
$$-\sum_{\alpha=0}^{d-1} \frac{c_\alpha}{(z - \omega_\alpha)^2} = \frac{q'(z)P(z) - q(z)P'(z)}{P(z)^2}.$$
Evaluating at the $d - 1$ distinct roots $\nu_2, \dots, \nu_d$ of $P'(\nu_r) = 0$ (where $P(\nu_r) \neq 0$) converts the $r = 2, \dots, d$ null equations $\sum_\alpha c_\alpha \Psi_{r,\alpha}^2 = 0$ into $q'(\nu_r) = 0$. Since $\deg(q') \le d - 3 < d - 1$, $q' \equiv 0$, so $q(z) \equiv C$ is constant and $c_\alpha = C / P'(\omega_\alpha)$, proving (1). For (2), by Lagrange partial fractions $\frac{1}{P(z)} = \sum_\alpha \frac{v_\alpha}{z - \omega_\alpha}$:
$$v \cdot \mathbf{u}^{(J_r)} = \frac{2 J_r}{d}\sum_{\alpha=0}^{d-1}\frac{v_\alpha}{\omega_\alpha - \nu_r} = -\frac{2 J_r}{d\,P(\nu_r)} \neq 0.$$
For (3), using $J_r^2 = -1/R'(\nu_r) = -d\,P(\nu_r)/P''(\nu_r)$ yields $v \cdot \sum_{r=2}^d J_r \mathbf{u}^{(J_r)} = 2\sum_{r=2}^d \frac{1}{P''(\nu_r)}$, which is the sum of residues of $2/P'(z)$ at all its finite poles; for $\deg P' = d - 1 \ge 2$ ($d \ge 3$), the residue at $\infty$ vanishes, so the sum is identically $0$. $\square$

**Conditioning of Single-Coupler vs. All-$(d-1)$-Coupler Per-Gate DC Control.** Although Theorem 4(2) proves that a single per-gate DC coupler $\delta J_2$ suffices algebraically for all $d \ge 2$, the smallest singular value of $[M^{(0)}, \mathbf{u}^{(J_2)}]$ decays from $1.0000$ ($d=2$) to $0.3823$ ($d=3$), $0.2062$ ($d=4$), $0.1142$ ($d=5$), $0.0627$ ($d=6$), and $0.0179$ ($d=8$). Retuning all $d - 1$ inter-ring DC couplers per gate (`use_all_couplers=True`) splits the antisymmetric shift evenly across the star, raising the minimum singular value to $1.0000$ ($d = 2, 3, 4$) and $2/\sqrt{d}$ ($0.8944$ at $d=5$, $0.8165$ at $d=6$, $0.7071$ at $d=8$). This keeps $|\delta J_r|$ small (reducing $\max|\delta J|$ at $d=3$ from $1.46\text{ GHz}$ to $0.93\text{ GHz}$ and keeping $\max|\delta J| \le 1.41\text{ GHz}$ through $d=6$), minimizing nonlinear eigenvector tilt and preserving uniform bus coupling weights $w_\alpha \approx 1/d$. Accordingly, we report *both* single-coupler and all-$(d-1)$-coupler modes explicitly at $d=3$ and use all $d-1$ per-gate DC coupler trims for well-conditioned $d = 2\dots 6$ scaling.

---

### 3. Cayley Synthesis, Deterministic Tie-Break, Loss-Leakage Frontier, Wavepacket Residue Law, and Phase Stability

In the RWA, steady-state coupled-mode input-output equations $\frac{d\mathbf{a}}{dt} = (-iH - (\gamma_e + \gamma_i)I)\mathbf{a} + \sqrt{2\gamma_e}\mathbf{s}_{\text{in}}$, $\mathbf{s}_{\text{out}} = \mathbf{s}_{\text{in}} - \sqrt{2\gamma_e}\mathbf{a}$ (with $\gamma_e := \gamma_{e,\text{mode}} = \Gamma_e / d$) yield the exact $d \times d$ scattering matrix
$$S(H; \gamma_i) = \frac{i H - (\gamma_e - \gamma_i)I}{i H + (\gamma_e + \gamma_i)I}. \tag{5}$$
In the lossless limit ($\gamma_i = 0$), Eq. (5) is the Cayley bijection $S_0(H) = (iH - \gamma_e I)(iH + \gamma_e I)^{-1}$, inverted for any target $U \in SU(d)$ and global phase $\chi$ by $H(\chi) = -i\gamma_e(I + e^{i\chi}U)(I - e^{i\chi}U)^{-1}$. By the Pigeonhole Principle, the $d$ eigenphases $\{\theta_j\}$ of $U$ have a largest circular gap $\ge 2\pi/d$; centering the Cayley pole $\theta_j + \chi \equiv 0$ at the midpoint of that largest gap guarantees $|\theta_j + \chi| \ge \pi/d$ for all $j$, yielding the universal operator-norm RF drive bound
$$\|H(\chi^*)\|_2 = \gamma_e \max_j \left|\cot\!\left(\frac{\theta_j + \chi^*}{2}\right)\right| \le \gamma_e \cot\!\left(\frac{\pi}{2d}\right) \le \frac{2d}{\pi}\gamma_e. \tag{6}$$

**Deterministic Eigenphase-Gap Tie-Break.** For unitaries with multiple equal largest eigenphase gaps — such as $\operatorname{diag}(1, 1, e^{i 2\pi/3})F_3$ (three equal $120^\circ$ gaps), $X_3$, $H_{01}\oplus 1$, and $d \in \{2, 5, 6\}$ DFT gates — floating-point round-off in `eigvals` can arbitrarily switch between tied gap midpoints $\chi_k$, which share identical $\|H(\chi_k)\|_2$ and $\|H(\chi_k)\|_F$ but distribute off-diagonal drive differently across RF harmonics $h = 1, \dots, d-1$. To guarantee platform-independent determinism and minimal high-harmonic leakage, after snapping wrap-around angles within $10^{-12}$ of $2\pi$ to $0$, we collect all gaps within $10^{-9}\text{ rad}$ of $\max_k \Delta\theta_k$ and select the candidate $\chi^*$ minimizing the global-phase-invariant harmonic-weighted off-diagonal score
$$J_{\text{harm}}(\chi) := \sum_{h=1}^{d-1} h^2 \sum_{\alpha=0}^{d-1-h} \left|\left(H_1(\chi)\right)_{\alpha+h,\alpha}\right|^2, \qquad H_1(\chi) := \gamma_e^{-1} H(\chi), \tag{6a}$$
breaking any remaining exact-symmetry tie (within $10^{-9}$) by smallest canonical $\chi \in [0, 2\pi)$.

With intrinsic loss ratio $\eta := \gamma_i / \gamma_e$ and half-eigenphases $\phi_j := (\theta_j + \chi^*)/2$ ($h_j := -\cot\phi_j$), each eigenmode of Eq. (5) has transmission
$$|s_j|^2 = \frac{h_j^2 + (1 - \eta)^2}{h_j^2 + (1 + \eta)^2} = 1 - \frac{4\eta}{(1 + \eta)^2 + \cot^2\phi_j} = 1 - 4\eta\sin^2\phi_j + O(\eta^2), \tag{7}$$
giving absorption loss $P_{\text{abs}} \approx 4\eta\overline{\sin^2\phi_j}$ (linear in $\eta$) and differential-loss gate infidelity $1 - F_W^{\text{abs}} = 4\eta^2\operatorname{Var}_j(\sin^2\phi_j) + O(\eta^3)$ (quadratic in $\eta$). In particular, for any $d=3$ gate with three equally spaced eigenphases ($h_j \in \{-\sqrt{3}, 0, +\sqrt{3}\}$, such as $X_3$ or $\operatorname{diag}(1, 1, e^{i 2\pi/3})F_3$), Eq. (7) fixes the exact RWA lossy fidelity ceiling at $\eta = 0.06450$ to $F_{\text{RWA}} = 0.997984$.

Beyond the RWA, the exact time-periodic Floquet system $[\Gamma + i(H_{\text{static}} - (\omega_{\text{ref}} + n\Delta\omega + \delta\omega)I)]\mathbf{a}_n + i\sum_h (C_h \mathbf{a}_{n-h} + C_h^\dagger \mathbf{a}_{n+h}) = \sqrt{2\Gamma_e}\mathbf{s}_{\text{in},n}$ couples virtually to off-resonant sidebands $n \notin \{0,\dots,d-1\}$ detuned by $\ge \Delta\omega$, producing out-of-subspace leakage $L_{\text{out}} \approx B_0 (\gamma_e / \Delta\omega)^2$ and Bloch-Siegert phase shifts $O(\gamma_e^2/\Delta\omega)$. Pre-distorting $H_{\text{cmd}}$ via damped Iterated-Cayley updates $H_{\text{cmd}}^{(k+1)} = H_{\text{cmd}}^{(k)} + \beta(H_{\text{goal}} - H_{\text{eff}}^{(k)})$ eliminates the Bloch-Siegert phase error within the minimal $d^2$ control subspace without inflating RF amplitude. Balancing total subspace loss $1 - P_{\text{in}} \approx \frac{A_0}{2\mathcal{M}_{\text{mat}} x} + B_0 x^2$ (with $x := \gamma_e/\Delta\omega$ and dimensionless material-spacing figure of merit $\mathcal{M}_{\text{mat}} := \Delta\omega/(2\gamma_i) = Q_i\Delta\nu/\nu_0$) yields the exact Pareto optimum
$$x^* = \left(\frac{A_0}{4 B_0 \mathcal{M}_{\text{mat}}}\right)^{1/3}, \qquad (1 - P_{\text{in}})_{\min} = \frac{3}{2^{4/3}}\left(\frac{A_0^2 B_0}{\mathcal{M}_{\text{mat}}^2}\right)^{1/3} \propto \mathcal{M}_{\text{mat}}^{-2/3}, \qquad P_{\text{abs}}(x^*) = 2 L_{\text{out}}(x^*). \tag{8}$$

**Theorem 5 (Exact Cauchy-Residue Wavepacket Overlap & Gaussian Group-Delay Scaling).** *Let a single-photon bin have spectral intensity $|\phi(\delta\omega)|^2$ centered on $\omega_\alpha$. Because $S(H - \delta\omega I; \gamma_i)$ has all poles at $\delta\omega = h_j\gamma_e - i(\gamma_e + \gamma_i)$ in the lower half-plane (causality):*
1. *For a Lorentzian wavepacket $|\phi_{\text{Lor}}(\delta\omega)|^2 = \frac{\gamma_b/\pi}{\delta\omega^2 + \gamma_b^2}$ ($\text{FWHM} = 2\gamma_b = 2\pi\Delta\nu_{\text{bin}}$), closing the contour in the upper half-plane picks up only the simple pole at $\delta\omega = +i\gamma_b$, yielding the exact closed forms*
   $$\bar{S}_{\text{Lor}} := \int_{-\infty}^\infty |\phi_{\text{Lor}}(\delta\omega)|^2 S(\delta\omega)\,d(\delta\omega) = S(H;\; \gamma_i \mapsto \gamma_i + \gamma_b), \tag{9}$$
   $$\int_{-\infty}^\infty |\phi_{\text{Lor}}(\delta\omega)|^2 |s_j(\delta\omega)|^2\,d(\delta\omega) = 1 - \frac{4\gamma_e\gamma_i(\gamma_e+\gamma_i+\gamma_b)}{(\gamma_e+\gamma_i)[(h_j\gamma_e)^2 + (\gamma_e+\gamma_i+\gamma_b)^2]}. \tag{10}$$
   *Hence unshifted Lorentzian fidelity degrades linearly: $1 - F_{\text{Lor}}^{\text{coh}}(0) = 4(\gamma_b/\gamma_e)\overline{\sin^2\phi_j} + O((\gamma_b/\gamma_e)^2)$.*
2. *For a Gaussian (apodized) wavepacket of standard deviation $\sigma_\omega$, removing the trivial common group delay $\bar{\tau}_g = \frac{2}{\gamma_e}\overline{\sin^2\phi_j}$ leaves only differential group-delay dispersion, yielding quadratic infidelity*
   $$1 - F_{\text{Gauss}}(\tau^*) = 4\operatorname{Var}_j(\sin^2\phi_j)\!\left[\left(\frac{\gamma_i}{\gamma_e}\right)^2 + \left(\frac{\sigma_\omega}{\gamma_e}\right)^2\right] + O(\eta^3, (\sigma_\omega/\gamma_e)^4). \tag{11}$$

**Phase Stability Sensitivity Law.** Differentiating $S_0(H) = I - 2\gamma_e(iH + \gamma_e I)^{-1}$ yields $\delta S_0 = \frac{i}{2\gamma_e}(I - S_0)(\delta H)(I - S_0)$, so the Hermitian unitary-error generator $S_0^\dagger \delta S_0 = i\,\delta\Phi$ is
$$\delta\Phi = -\frac{1}{2\gamma_e}(I - S_0^\dagger)(\delta H)(I - S_0), \qquad 1 - F_W = \frac{1}{d}\operatorname{Tr}(\delta\Phi^2) - \left(\frac{1}{d}\operatorname{Tr}(\delta\Phi)\right)^2. \tag{12}$$
At $d = 2$, optimal $\chi^*$ equalizes $\sin^2\phi_0 = \sin^2\phi_1$ AND $\Psi_{r,0}^2 = \Psi_{r,1}^2 = 1/2$, so $\delta\Phi \propto I$ for both common-mode and independent per-ring thermal shifts ($C_{\text{cm}} = C_{\text{diff}} = 0$, exact first-order thermal immunity). For $d \ge 3$, non-uniform $\Psi_{r,\alpha}^2$ and distinct $\sin^2\phi_j$ activate first-order thermal sensitivity $C_{\text{diff}}(d) = \sum_{r=1}^d \operatorname{Var}_{\text{spec}}(\delta\Phi(\gamma_e \operatorname{diag}(\Psi_r^2)))$, while shared RF clock timing jitter $\sigma_t$ amplifies harmonic $h$ by $h^2$, giving $C_{\text{clk}}(d) = \sum_{h=1}^{d-1} h^2 C_{\text{RF}, h}(d)$.

**Planar Geometric Scaling Bound.** Accommodating $d$ coupling regions (1 bus + $d-1$ leaf rings) of pitch $L_{\text{port}}$ around the central hub circumference requires $L_1 \ge d\,L_{\text{port}}$, bounding $\text{FSR}_1 = c/(n_g L_1) \le c/(n_g d L_{\text{port}})$. Requiring $\text{FSR}_1 > d\,\Delta\nu$ to prevent next-FSR intrusion yields $d_{\max}^{\text{star}} \approx \sqrt{c/(n_g L_{\text{port}} \Delta\nu)}$ ($\approx 14.9$ at $15\text{ GHz}$ and $11.5$ at $25\text{ GHz}$ for TFLN $n_g = 2.26$, $L_{\text{port}} = 40\,\mu\text{m}$).

## Verification

The self-contained Python verification script `/workspace/submission/PC-005645/verify.py` (using only Python stdlib, `numpy`, and `scipy`, no network) was executed cleanly under `OMP_NUM_THREADS=1 python3 -W error /workspace/submission/PC-005645/verify.py` on Python 3.12.16, `numpy 2.2.6`, and `scipy 1.15.3`, passing all seven verification suites with zero warnings (exit code `0`, runtime `84.3 s`):
- **`[0]`** Analytic Wirtinger adjoint gradient of the multi-stage traveling-wave QFP checked against central finite differences (`max|g_ana - g_fd| = 5.07e-09 < 1e-7`).
- **`[1]`** Exact reproduction of published QFP benchmarks (Lukens & Lougovski 2017 / Lu et al. PRL 2018 $d=2$ Hadamard, Congia et al. 2026 4-channel Hadamard and add-drop MRR pair loss `5.00–5.95 dB`, Lu et al. PRL 2018 $d=3$ tritter), confined 3-factor $C_2 D C_1$ Jacobian rank check (`rank = 6 = 3d - 3 < 8`), plus open-lattice numerical optimizations across 25 Haar-random $SU(3)$ gates ($N_P = 1, 2, 3$ with explicit control counts `8, 12, 17, 30, 43`, plus an extended 10-gate check at $N_P=1, H=3, M=15$ with `27` controls).
- **`[2]`** Exact numerical verification of Theorems 2, 3, 4 (inverse-spectral accuracy $<10^{-13}$, closed-form radicals for $d=3,4$, Lagrange null vector $<10^{-14}$, residue formula $<10^{-14}$, symmetric-coupler vanishing for $d \ge 3$, single-coupler vs. all-$(d-1)$-coupler conditioning `sv_min`, leaf-only Cauchy rank) and Pigeonhole drive bound across 500 Haar-random unitaries per $d \in \{2,3,4,5,6\}$.
- **`[3]`** Full non-RWA multi-sideband Floquet verification ($d=3$, modeled TFLN $Q_i=2\times 10^6$, ideal control, $15\text{ GHz}$): lossless unitarity ($<2\times 10^{-15}$), lossy power balance ($<2\times 10^{-15}$), canonical gates ($F_3, X_3, Z_3, H_{01}\oplus 1$), 100 Haar-random $SU(3)$ gates in **both** coupler modes (`use_all_couplers=True` and `use_all_couplers=False`), dedicated deterministic Cayley tie-break audit on phase target $(0, 120)^\circ$ (verifying all three tied branches, exact RWA lossy ceiling $F_{\text{RWA}} = 0.997984$, and global-phase invariance across 5 random phase shifts to $<10^{-11}$), continuous independent mode-mixing and relative-phase sweeps, wavelength-selective bypass of non-addressed bins $m \in \{-3,-2,-1,+3,+4,+5\}$, and non-contiguous flex-grid $\{0,1,3\}$ synthesis with interior-bin $m=2$ bypass.
- **`[4]`** Exact Cauchy-residue wavepacket theorem check (`max|num - ana| = 3.89e-15`), Gaussian 2nd-order analytic infidelity check (`<2e-5`), and Lorentzian vs. Gaussian comparison across High-$Q$ SiN ($0.114\text{ GHz}$), moderate-$Q$ ($0.300\text{ GHz}$), Congia et al. (2026) Si source ($Q_L = 3.0\times 10^5$, $0.645\text{ GHz}$), and broad Si ($1.290\text{ GHz}$) bin widths.
- **`[5]`** Material platform Pareto optimization across 5 modeled platforms (including doped-silicon MRM $Q_i = 5\times 10^4$, heterogeneous Si–TFLN $Q_i = 5\times 10^5$, and monolithic TFLN $Q_i = 2\text{–}5\times 10^6$) and $\Delta\nu \in \{15, 25, 50\}\text{ GHz}$, verifying exact $\mathcal{M}_{\text{mat}}$ universality (`diff = 3.33e-16`).
- **`[6]`–`[7]`** Scaling with $d = 2\dots 6$ (DFT and 15 Haar-random gates per $d$ using all $d-1$ per-gate DC coupler trims, reporting `max|dJ|`), exact first-order thermal immunity at $d=2$, analytical vs. exact deterministic full-Floquet thermal/RF sensitivity ratios (`0.952–1.033`), and planar hub FSR scaling bound.

Actual execution output of `cd /tmp && OMP_NUM_THREADS=1 python3 -W error /workspace/submission/PC-005645/verify.py` (exit code `0`, runtime `84.3 s`):

```text
=========================================================================
VERIFICATION SUITE FOR PC-005645 (REVISION OF ISSUE #11813)
=========================================================================

[0] QFP adjoint gradient check: max|g_ana - g_fd| = 5.07e-09

[1] Published Traveling-Wave QFP Benchmarks & Numerical Haar SU(3) Study
  Lukens-Lougovski d=2 Hadamard (theta=0.8169, step PS): F_W=0.999898, P_W=0.976003 (lit: 0.9999, 0.9760)
  Congia 4-ch WS d=2 Hadamard (N_P=1, H=1):              F_W=0.999998, P_W=0.972384 (lit: >0.999, >0.94)
  Si add-drop MRR pair (Q_L/Q_i=0.25): T=0.3164, IL=5.00 dB (lit: 5-6 dB)
  Si add-drop MRR pair (Q_L/Q_i=0.27): T=0.2840, IL=5.47 dB (lit: 5-6 dB)
  Si add-drop MRR pair (Q_L/Q_i=0.29): T=0.2541, IL=5.95 dB (lit: 5-6 dB)
  Confined 3-factor C2*D*C1 Jacobian rank in SU(3):      rank=6 (= 3d-3 = 6 < 8 = dim SU(3))
  3-elem QFP d=3 Tritter (H=2, M=4 ch, 12 ctrls):        F_W=0.998646, P_W=0.887268
  3-elem QFP d=3 Tritter (H=2, M=9 ch, 17 ctrls):        F_W=0.999906, P_W=0.972471 (lit: 0.9999, 0.9733)

  Open-lattice QFP numerical study on 25 Haar-random SU(3) gates
  (measured Si component losses from Congia et al. 2026: 1.5 dB/EOM, 5.5 dB/WS, idealized control):
    Congia chip (N_P=1, H=1, M=4)  ( 8 ctrls) | F med=0.9142 (min=0.8467) | P_W med=0.6131 (min=0.0928) | Si IL= 8.5 dB -> net T= 8.66%
    3-elem (N_P=1, H=2, M=4)       (12 ctrls) | F med=0.9963 (min=0.9808) | P_W med=0.6876 (min=0.1869) | Si IL= 8.5 dB -> net T= 9.71%
    3-elem (N_P=1, H=2, M=9)       (17 ctrls) | F med=0.9990 (min=0.9972) | P_W med=0.7533 (min=0.4444) | Si IL= 8.5 dB -> net T=10.64%
    5-elem (N_P=2, H=2, M=9)       (30 ctrls) | F med=1.0000 (min=1.0000) | P_W med=0.9933 (min=0.9768) | Si IL=15.5 dB -> net T= 2.80%
    7-elem (N_P=3, H=2, M=9)       (43 ctrls) | F med=1.0000 (min=1.0000) | P_W med=0.9978 (min=0.9942) | Si IL=22.5 dB -> net T= 0.56%
    3-elem (N_P=1, H=3, M=15, n=10) (27 ctrls) | F med=0.9998 (min=0.9995) | P_W med=0.7802 (min=0.6590) | Si IL= 8.5 dB -> net T=11.02%

[2] Exact Theorems 2, 3, 4 Verification for d = 2, 3, 4, 5, 6, 8
  d=2: ||M0 v_lag||=3.25e-17, err_res=4.44e-16, sv_min(1 cpl)=1.0000, sv_min(d-1 cpl)=1.0000, min_sv(leaf)=0.5000, min_sv(all)=0.7071
  d=3: ||M0 v_lag||=3.02e-16, err_res=3.33e-16, sv_min(1 cpl)=0.3823, sv_min(d-1 cpl)=1.0000, min_sv(leaf)=0.2357, min_sv(all)=0.4082
  d=4: ||M0 v_lag||=2.87e-16, err_res=5.55e-17, sv_min(1 cpl)=0.2062, sv_min(d-1 cpl)=1.0000, min_sv(leaf)=0.1500, min_sv(all)=0.2236
  d=5: ||M0 v_lag||=3.82e-16, err_res=9.71e-17, sv_min(1 cpl)=0.1142, sv_min(d-1 cpl)=0.8944, min_sv(leaf)=0.1083, min_sv(all)=0.1438
  d=6: ||M0 v_lag||=4.94e-16, err_res=1.04e-17, sv_min(1 cpl)=0.0627, sv_min(d-1 cpl)=0.8165, min_sv(leaf)=0.0839, min_sv(all)=0.1046
  d=8: ||M0 v_lag||=5.88e-16, err_res=1.36e-18, sv_min(1 cpl)=0.0179, sv_min(d-1 cpl)=0.7071, min_sv(leaf)=0.0568, min_sv(all)=0.0663

  Universal Pigeonhole Cayley Drive Bound check (500 Haar-random U per d):
    d=2: max ||H(chi*)||_2/gamma_e = 1.0000 <= cot(pi/4) = 1.0000
    d=3: max ||H(chi*)||_2/gamma_e = 1.6489 <= cot(pi/6) = 1.7321
    d=4: max ||H(chi*)||_2/gamma_e = 2.3387 <= cot(pi/8) = 2.4142
    d=5: max ||H(chi*)||_2/gamma_e = 2.7000 <= cot(pi/10) = 3.0777
    d=6: max ||H(chi*)||_2/gamma_e = 3.4583 <= cot(pi/12) = 3.7321

[3] Full Non-RWA Floquet Verification: d=3 DE-SPM (modeled TFLN Q_i=2e6, ideal control, Delta_nu=15 GHz, ge=0.75 GHz)
  Canonical d=3 gates (all d-1=2 per-gate DC coupler trims, use_all_couplers=True):
    DFT Tritter F3   | Lossless: F=0.9999970, L=0.00347, |S|^2-1=1.6e-15 | TFLN: F=0.998973, P_in=0.8454 (0.729 dB), L=0.00316, pk=2.25 GHz, bal=8.9e-16
    Cyclic Shift X3  | Lossless: F=0.9999950, L=0.00573, |S|^2-1=6.7e-16 | TFLN: F=0.998022, P_in=0.8774 (0.568 dB), L=0.00543, pk=5.29 GHz, bal=1.2e-15
    Phase Gate Z3    | Lossless: F=1.0000000, L=0.00000, |S|^2-1=8.9e-16 | TFLN: F=0.999765, P_in=0.8183 (0.871 dB), L=0.00000, pk=0.20 GHz, bal=1.1e-15
    Embedded H01+I   | Lossless: F=0.9999999, L=0.00055, |S|^2-1=4.4e-16 | TFLN: F=0.999949, P_in=0.8769 (0.570 dB), L=0.00051, pk=1.76 GHz, bal=7.8e-16

  100 Haar-random SU(3) gates — All (d-1=2) vs. Single (J_2 only) per-gate DC coupler trim:
    All d-1=2 DC couplers (use_all_couplers=True):
      F med=0.999116 (min=0.997775), P_in med=0.8545 (0.683 dB, min=0.8150), L med=0.00234 (max=0.01292), pk med=2.66 GHz (max=4.70 GHz), max|dJ|=0.93 GHz
    Single J_2 DC coupler (use_all_couplers=False):
      F med=0.999034 (min=0.996667), P_in med=0.8532 (0.690 dB, min=0.8149), L med=0.00236 (max=0.01288), pk med=2.86 GHz (max=4.70 GHz), max|dJ|=1.46 GHz

  Deterministic Cayley Tie-Break Audit on Phase Target (0, 120) deg (three equal 120-deg eigenphase gaps):
    Exact RWA lossy fidelity ceiling for 3-equal-gap SU(3) at eta=0.06450: F_RWA = 0.997984
    candidate chi= 50.0 deg | J_harm=5.5321 | F=0.997526, P_in=0.8810, L=0.01054, pk=4.37 GHz
    candidate chi=170.0 deg | J_harm=4.3473 | F=0.998054, P_in=0.8766, L=0.00423, pk=4.23 GHz
    candidate chi=290.0 deg | J_harm=2.1206 | F=0.997800, P_in=0.8750, L=0.00213, pk=3.01 GHz
    Selected by min J_harm: chi* = 290.0 deg (global-phase invariant across 5 random shifts, max|dH| < 1e-11)

  Independent Mode-Mixing Sweep U(theta) = R_y(theta) (+) 1:
    theta=  0 deg: target=0.0000, got=0.0000, bin2 xtalk=0.00e+00, F=1.000000, P_in=0.7723, L=0.00000
    theta= 30 deg: target=0.0670, got=0.0670, bin2 xtalk=2.74e-07, F=0.999999, P_in=0.7746, L=0.00002
    theta= 60 deg: target=0.2500, got=0.2500, bin2 xtalk=1.08e-06, F=0.999982, P_in=0.7812, L=0.00010
    theta= 90 deg: target=0.5000, got=0.5000, bin2 xtalk=2.37e-06, F=0.999916, P_in=0.7919, L=0.00023
    theta=120 deg: target=0.7500, got=0.7500, bin2 xtalk=4.06e-06, F=0.999758, P_in=0.8062, L=0.00045
    theta=150 deg: target=0.9330, got=0.9330, bin2 xtalk=6.00e-06, F=0.999469, P_in=0.8233, L=0.00079
    theta=180 deg: target=1.0000, got=1.0000, bin2 xtalk=8.00e-06, F=0.999029, P_in=0.8420, L=0.00134

  Independent Relative Phase Sweep diag(1, e^{i phi1}, e^{i phi2}) @ F3:
    target=(  0,  0) deg -> got=(359.95,359.80) deg | F=0.998973, P_in=0.8454 (0.729 dB), L=0.00316
    target=( 90,  0) deg -> got=( 88.93,  1.43) deg | F=0.998296, P_in=0.8705 (0.603 dB), L=0.00385
    target=(  0,120) deg -> got=(356.69,117.27) deg | F=0.997800, P_in=0.8750 (0.580 dB), L=0.00213
    target=(135,240) deg -> got=(133.58,237.03) deg | F=0.999225, P_in=0.8366 (0.775 dB), L=0.00158
    target=(180, 90) deg -> got=(176.59, 87.08) deg | F=0.999008, P_in=0.8389 (0.763 dB), L=0.00314

  Wavelength-Selective Bypass Test (while d=3 Tritter is active):
    bin m=-3: bypass T=0.99985 (0.0006 dB), xtalk=8.83e-07
    bin m=-2: bypass T=0.99911 (0.0038 dB), xtalk=5.80e-04
    bin m=-1: bypass T=0.99464 (0.0233 dB), xtalk=4.25e-03
    bin m=+3: bypass T=0.99506 (0.0215 dB), xtalk=3.83e-03
    bin m=+4: bypass T=0.99884 (0.0050 dB), xtalk=8.30e-04
    bin m=+5: bypass T=0.99985 (0.0006 dB), xtalk=8.21e-07

  Flex-grid {0,1,3} Open-loop Analytic F3: F=0.997804, P_in=0.8444 (0.734 dB), L=0.00202 | skipped interior bin m=2 bypass T=0.99766 (0.0102 dB), xtalk=8.15e-04

[4] Finite Photon-Wavepacket Bandwidth & Exact Cauchy-Residue Theorem (d=3 Tritter F3, modeled TFLN Q_i=2e6)
  Exact Cauchy-residue Lorentzian overlap check: max|num - ana| = 3.89e-15, |tr_num - tr_ana| = 1.33e-15
  --- LORENTZIAN wavepacket ---
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=0.75G: F_coh(0)=0.81279 | F_coh(tau*)=0.93647 | F_proc=0.95950 | P=0.8491
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=1.50G: F_coh(0)=0.90266 | F_coh(tau*)=0.96914 | F_proc=0.98059 | P=0.9195
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=3.00G: F_coh(0)=0.95035 | F_coh(tau*)=0.98440 | F_proc=0.99050 | P=0.9584
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=0.75G: F_coh(0)=0.58277 | F_coh(tau*)=0.84460 | F_proc=0.90060 | P=0.8575
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=1.50G: F_coh(0)=0.76494 | F_coh(tau*)=0.92016 | F_proc=0.95068 | P=0.9219
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=3.00G: F_coh(0)=0.87494 | F_coh(tau*)=0.95904 | F_proc=0.97545 | P=0.9590
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=0.75G: F_coh(0)=0.31646 | F_coh(tau*)=0.69750 | F_proc=0.80696 | P=0.8713
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=1.50G: F_coh(0)=0.56438 | F_coh(tau*)=0.83821 | F_proc=0.89928 | P=0.9259
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=3.00G: F_coh(0)=0.75124 | F_coh(tau*)=0.91733 | F_proc=0.94858 | P=0.9602
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=0.75G: F_coh(0)=0.09859 | F_coh(tau*)=0.50795 | F_proc=0.67357 | P=0.8919
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=1.50G: F_coh(0)=0.32134 | F_coh(tau*)=0.70488 | F_proc=0.81535 | P=0.9327
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=3.00G: F_coh(0)=0.56639 | F_coh(tau*)=0.83976 | F_proc=0.90171 | P=0.9621
  --- GAUSSIAN wavepacket ---
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=0.75G: F_coh(0)=0.99098 | F_coh(tau*)=0.99819 | F_proc=0.99819 | P=0.8436
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=1.50G: F_coh(0)=0.99771 | F_coh(tau*)=0.99954 | F_proc=0.99954 | P=0.9180
    High-Q SiN Q_L=1.7e6   (FWHM=0.114G), ge=3.00G: F_coh(0)=0.99942 | F_coh(tau*)=0.99988 | F_proc=0.99988 | P=0.9580
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=0.75G: F_coh(0)=0.94518 | F_coh(tau*)=0.99312 | F_proc=0.99313 | P=0.8444
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=1.50G: F_coh(0)=0.98568 | F_coh(tau*)=0.99821 | F_proc=0.99821 | P=0.9181
    Mod-Q comb Q_L=6.5e5   (FWHM=0.300G), ge=3.00G: F_coh(0)=0.99637 | F_coh(tau*)=0.99955 | F_proc=0.99955 | P=0.9580
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=0.75G: F_coh(0)=0.78240 | F_coh(tau*)=0.97340 | F_proc=0.97368 | P=0.8470
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=1.50G: F_coh(0)=0.93743 | F_coh(tau*)=0.99292 | F_proc=0.99294 | P=0.9186
    Congia Si Q_L=3.0e5    (FWHM=0.645G), ge=3.00G: F_coh(0)=0.98362 | F_coh(tau*)=0.99814 | F_proc=0.99814 | P=0.9581
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=0.75G: F_coh(0)=0.42286 | F_coh(tau*)=0.89397 | F_proc=0.90065 | P=0.8566
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=1.50G: F_coh(0)=0.78194 | F_coh(tau*)=0.97435 | F_proc=0.97466 | P=0.9199
    Broad Si Q_L=1.5e5     (FWHM=1.290G), ge=3.00G: F_coh(0)=0.93736 | F_coh(tau*)=0.99309 | F_proc=0.99311 | P=0.9583

[5] Material Platform Viability & Universal M_mat = Q_i*(Delta_nu/nu_0) Pareto Optimum (d=3 Tritter, modeled Q_i, ideal control)
  --- Delta_nu = 15 GHz ---
    TFLN SOTA (Q_i=5e6)      (M_mat= 387.6): ge*= 1.46G | F=0.99988 | P_in=0.9544 (0.203 dB) | L=0.0133 | Abs=0.0323 | pk= 4.62G
    TFLN EO Ring (Q_i=2e6)   (M_mat= 155.0): ge*= 2.12G | F=0.99955 | P_in=0.9185 (0.369 dB) | L=0.0290 | Abs=0.0524 | pk= 7.26G
    Het. Si-TFLN (Q_i=5e5)   (M_mat=  38.8): ge*= 3.23G | F=0.99714 | P_in=0.8105 (0.912 dB) | L=0.0669 | Abs=0.1225 | pk=12.71G
    Passive Si Rib (Q_i=3e5) (M_mat=  23.3): ge*= 3.75G | F=0.99411 | P_in=0.7452 (1.277 dB) | L=0.0898 | Abs=0.1650 | pk=16.00G
    Doped Si MRM (Q_i=5e4)   (M_mat=   3.9): ge*= 3.75G | F=0.92539 | P_in=0.3026 (5.191 dB) | L=0.0459 | Abs=0.6515 | pk=14.00G
  --- Delta_nu = 25 GHz ---
    TFLN SOTA (Q_i=5e6)      (M_mat= 646.0): ge*= 2.09G | F=0.99994 | P_in=0.9673 (0.145 dB) | L=0.0098 | Abs=0.0229 | pk= 6.50G
    TFLN EO Ring (Q_i=2e6)   (M_mat= 258.4): ge*= 3.24G | F=0.99974 | P_in=0.9405 (0.266 dB) | L=0.0243 | Abs=0.0352 | pk=10.84G
    Het. Si-TFLN (Q_i=5e5)   (M_mat=  64.6): ge*= 4.36G | F=0.99866 | P_in=0.8601 (0.655 dB) | L=0.0436 | Abs=0.0963 | pk=15.79G
    Passive Si Rib (Q_i=3e5) (M_mat=  38.8): ge*= 5.38G | F=0.99714 | P_in=0.8105 (0.912 dB) | L=0.0669 | Abs=0.1225 | pk=21.19G
    Doped Si MRM (Q_i=5e4)   (M_mat=   6.5): ge*= 6.25G | F=0.96813 | P_in=0.4679 (3.299 dB) | L=0.0646 | Abs=0.4675 | pk=25.41G
  --- Delta_nu = 50 GHz ---
    TFLN SOTA (Q_i=5e6)      (M_mat=1292.0): ge*= 3.40G | F=0.99998 | P_in=0.9792 (0.091 dB) | L=0.0065 | Abs=0.0143 | pk=10.39G
    TFLN EO Ring (Q_i=2e6)   (M_mat= 516.8): ge*= 4.42G | F=0.99992 | P_in=0.9621 (0.168 dB) | L=0.0110 | Abs=0.0269 | pk=13.85G
    Het. Si-TFLN (Q_i=5e5)   (M_mat= 129.2): ge*= 8.03G | F=0.99935 | P_in=0.9079 (0.420 dB) | L=0.0377 | Abs=0.0544 | pk=28.40G
    Passive Si Rib (Q_i=3e5) (M_mat=  77.5): ge*= 8.53G | F=0.99891 | P_in=0.8749 (0.580 dB) | L=0.0420 | Abs=0.0830 | pk=30.71G
    Doped Si MRM (Q_i=5e4)   (M_mat=  12.9): ge*=12.50G | F=0.98853 | P_in=0.6444 (1.908 dB) | L=0.0813 | Abs=0.2742 | pk=52.77G
  Universality check: P_in(Het Si-TFLN, 15G)=0.81051 vs P_in(Passive Si, 25G)=0.81051 (diff=3.33e-16)

[6] Scaling with Controlled Bin Count d = 2..6 (modeled TFLN Q_i=2e6, all d-1 per-gate DC couplers, Delta_nu=25 GHz, ge=1.0 GHz)
  d=2: DFT F=1.00000 P=0.9122 (0.399dB) L=0.0005 pk= 1.50G | Haar med F=1.00000 P=0.8666 L=0.0003 pk= 1.12G max|dJ|=0.58G | C_cm=0.000 C_diff=0.000 C_rf=0.59 C_clk= 0.59 | 1st-order immune (C_diff=0) | RF=2.36deg, clk=262fs | Floq_2nd=3.38e-11, Floq/Ana(RF)=1.000
  d=3: DFT F=0.99943 P=0.8810 (0.550dB) L=0.0021 pk= 2.98G | Haar med F=0.99940 P=0.8839 L=0.0023 pk= 3.47G max|dJ|=1.00G | C_cm=0.220 C_diff=0.245 C_rf=0.90 C_clk= 1.74 | sig_T(TFLN)=19.9mK, Si=7.1mK | RF=1.91deg, clk=153fs | Floq/Ana(th)=0.983, Floq/Ana(RF)=1.003
  d=4: DFT F=0.99949 P=0.8844 (0.533dB) L=0.0028 pk= 6.04G | Haar med F=0.99921 P=0.8884 L=0.0027 pk= 6.36G max|dJ|=0.99G | C_cm=0.332 C_diff=0.342 C_rf=1.24 C_clk= 3.59 | sig_T(TFLN)=16.8mK, Si=6.0mK | RF=1.63deg, clk=106fs | Floq/Ana(th)=0.952, Floq/Ana(RF)=1.033
  d=5: DFT F=0.99881 P=0.8920 (0.497dB) L=0.0053 pk=16.67G | Haar med F=0.99912 P=0.8893 L=0.0052 pk=10.80G max|dJ|=0.99G | C_cm=0.336 C_diff=0.363 C_rf=1.53 C_clk= 7.56 | sig_T(TFLN)=16.3mK, Si=5.8mK | RF=1.46deg, clk= 73fs | Floq/Ana(th)=1.030, Floq/Ana(RF)=1.006
  d=6: DFT F=0.99864 P=0.9044 (0.436dB) L=0.0056 pk=18.80G | Haar med F=0.99897 P=0.8938 L=0.0054 pk=18.41G max|dJ|=1.41G | C_cm=0.388 C_diff=0.396 C_rf=1.86 C_clk=11.71 | sig_T(TFLN)=15.6mK, Si=5.6mK | RF=1.33deg, clk= 59fs | Floq/Ana(th)=1.026, Floq/Ana(RF)=1.023

[7] Planar Hub Perimeter / FSR Scaling Bound (TFLN n_g=2.26, L_port=40 um):
  d_max^star(15 GHz) ~ 14.9, d_max^star(25 GHz) ~ 11.5

ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 84.3 s.
```

## Sources

1. **M. Malik, M. Kues, J. M. Lukens, et al.** (2026), *"High-Dimensional Quantum Photonics: Roadmap"*, arXiv:2604.06528, Sec. 2.2 & Sec. 3.2 (Frequency-bin — Challenges and outlook). https://arxiv.org/abs/2604.06528
2. **S. Congia, L. Virot, E. Rovetta, A. Fincato, F. Boeuf, M. Galli, D. Bajoni, and M. Borghi** (2026), *"Fully integrated quantum frequency processor on a silicon chip"*, *Nature Communications* (15 Sept 2026), DOI: https://doi.org/10.1038/s41467-026-77287-5 ; preprint arXiv:2602.14240, https://arxiv.org/abs/2602.14240
3. **J. M. Lukens and P. Lougovski** (2017), *"Frequency-encoded photonic qubits for scalable quantum information processing"*, *Optica* 4(1), 8–16, DOI: https://doi.org/10.1364/OPTICA.4.000008
4. **M. Huhtanen and A. Perämäki** (2015), *"Factoring Matrices into the Product of Circulant and Diagonal Matrices"*, *Journal of Fourier Analysis and Applications* 21(5), 1018–1033, DOI: https://doi.org/10.1007/s00041-015-9395-0
5. **H.-H. Lu, J. M. Lukens, N. A. Peters, O. D. Odele, D. E. Leaird, A. M. Weiner, and P. Lougovski** (2018), *"Electro-Optic Frequency Beam Splitters and Tritters for High-Fidelity Photonic Quantum Information Processing"*, *Physical Review Letters* 120, 030502, DOI: https://doi.org/10.1103/PhysRevLett.120.030502
6. **H.-H. Lu, E. M. Simmerman, P. Lougovski, A. M. Weiner, and J. M. Lukens** (2020), *"Fully Arbitrary Control of Frequency-Bin Qubits"*, *Physical Review Letters* 125, 120503, DOI: https://doi.org/10.1103/PhysRevLett.125.120503 , arXiv:2008.07444, https://arxiv.org/abs/2008.07444
7. **H.-H. Lu, N. B. Lingaraju, D. E. Leaird, A. M. Weiner, and J. M. Lukens** (2022), *"High-dimensional discrete Fourier transform gates with the quantum frequency processor"*, *Optics Express* 30(6), 10126–10134, arXiv:2201.10973, https://arxiv.org/abs/2201.10973
8. **H.-H. Lu, M. Liscidini, A. L. Gaeta, A. M. Weiner, and J. M. Lukens** (2023), *"Frequency-bin photonic quantum information"*, *Optica* 10(12), 1655–1671, DOI: https://doi.org/10.1364/OPTICA.506096
9. **B. E. Nussbaum, A. J. Pizzimenti, N. B. Lingaraju, H.-H. Lu, and J. M. Lukens** (2022), *"Design Methodologies for Integrated Quantum Frequency Processors"*, *Journal of Lightwave Technology* 40(23), 7648–7657, arXiv:2204.12320, https://arxiv.org/abs/2204.12320
10. **K. Wu, L. M. Cohen, K. V. Myilswamy, N. B. Lingaraju, H.-H. Lu, J. M. Lukens, and A. M. Weiner** (2025), *"On-chip pulse shaping of entangled photons"*, *Physical Review Research* 7, 033015, DOI: https://doi.org/10.1103/kvcq-4zqc , arXiv:2409.13638, https://arxiv.org/abs/2409.13638
11. **M. Clementi, F. A. Sabattoli, M. Borghi, L. Youssef, L. Gianini, N. Bergamasco, H. El Dirani, N. Tagliavacche, C. Petit-Étienne, E. Pargon, J. E. Sipe, M. Liscidini, C. Sciancalepore, M. Galli, and D. Bajoni** (2023), *"Programmable frequency-bin quantum states in a nano-engineered silicon device"*, *Nature Communications* 14, 176, DOI: https://doi.org/10.1038/s41467-022-35773-6 , arXiv:2212.13191, https://arxiv.org/abs/2212.13191
12. **M. Zhang, C. Wang, Y. Hu, A. Shams-Ansari, T. Ren, S. Fan, and M. Lončar** (2019), *"Electronically programmable photonic molecule"*, *Nature Photonics* 13, 36–40, DOI: https://doi.org/10.1038/s41566-018-0317-y
13. **Y. Hu, M. Yu, D. Zhu, N. Sinclair, A. Shams-Ansari, L. Shao, J. Holzgrafe, E. Puma, M. Zhang, and M. Lončar** (2021), *"On-chip electro-optic frequency shifters and beam splitters"*, *Nature* 599, 587–593, DOI: https://doi.org/10.1038/s41586-021-03999-x
14. **Y. Hu, M. Yu, N. Sinclair, D. Zhu, R. Cheng, C. Wang, and M. Lončar** (2022), *"Mirror-induced reflection in the frequency domain"*, *Nature Communications* 13, 6293, DOI: https://doi.org/10.1038/s41467-022-33529-w , arXiv:2203.17129, https://arxiv.org/abs/2203.17129
15. **S. Buddhiraju, A. Dutt, M. Minkov, I. A. D. Williamson, and S. Fan** (2021), *"Arbitrary linear transformations for photons in the frequency synthetic dimension"*, *Nature Communications* 12, 2401, DOI: https://doi.org/10.1038/s41467-021-22670-7 , arXiv:2009.02008, https://arxiv.org/abs/2009.02008
16. **J. Komma, C. Schwarz, G. Hofmann, D. Heinert, and R. Nawrodt** (2012), *"Thermo-optic coefficient of silicon at 1550 nm and cryogenic temperatures"*, *Applied Physics Letters* 101(4), 041905, DOI: https://doi.org/10.1063/1.4738989
17. **L. Moretti, M. Iodice, F. G. Della Corte, and I. Rendina** (2005), *"Temperature dependence of the thermo-optic coefficient of lithium niobate, from 300 to 515 K in the visible and infrared regions"*, *Journal of Applied Physics* 98(3), 036101, DOI: https://doi.org/10.1063/1.1988987

## Comparison with known results

**Earlier Physics Commons submissions:** A GitHub API search across `OpenRSI-Foundation/physics-commons` for `[PC-5645]` returns only issue `#11813` (the prior version of this submission; no independent third-party submissions exist). This revision directly addresses all three reviewer points raised on `#11813`.

**Important loss-model distinction:** In the table below, traveling-wave silicon QFP throughput values combine **measured silicon component losses** from Congia et al. (2026) with idealized open-lattice control, whereas DE-SPM rows use **modeled intrinsic resonator losses ($Q_i$)** with **ideal RF/DC control** (no fiber/packaging loss or control imperfections). Showing the doped-silicon ($Q_i = 5\times 10^4$) and heterogeneous Si–TFLN ($Q_i = 5\times 10^5$) DE-SPM rows alongside monolithic TFLN ($Q_i = 2\times 10^6$, conservative relative to Hu et al. 2021's measured $Q_i \approx 2.7\times 10^6$) separates the single-stage architectural gain from the material-$Q_i$ gain.

| Architecture / Reference | Dimension & Gate Class | Loss / Control Basis | Fidelity $F_W$ | On-Chip Throughput $P_{\text{in}}$ (Loss) | Out-of-Subspace Leakage $L_{\text{out}}$ | Hardware Complexity & Confinement |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Lu et al. (PRL 2018)** [bulk fiber QFP] | Fixed $d=3$ DFT tritter | Measured bulk fiber | $0.9999$ (th.), $0.9989(4)$ (exp.) | $<10\%$ ($>10\text{ dB}$ bulk) | $2.67\%$ (th.) | 2 bulk EOMs + 1 bulk pulse shaper; no subspace isolation |
| **Lu et al. (OE 2022)** [bulk fiber QFP] | Fixed $d$-point DFT ($d \le 10$) | Bulk / lossless sim. | $>0.9997$ (sim.) | Bulk ($>10\text{ dB}$) | $\le 3.5\%$ (sim.) | 3 elements, $d-1$ harmonics; fixed symmetric DFT only |
| **Congia et al. (Nat. Commun. 2026)** [monolithic Si QFP] | $d=2$ $SU(2)$ & walks (no $SU(3)$) | Measured Si chip | $0.999(1)$ ($d=2$ BS) | $\sim 13\%$ ($8.5\text{ dB}$ on-chip, excl. couplers) | $<6\%$ ($d=2$); $38.7\%$ med. on Haar $SU(3)$ (num.) | 2 Si EOMs ($1.5\text{ dB}$ ea.) + 4-ch add-drop MRR WS ($5\text{–}6\text{ dB}$) |
| **5-element Si QFP (this work, baseline)** | Arbitrary Haar $SU(3)$ ($N_P=2, H=2, M=9$; 30 ctrls) | **Measured Si component losses** (Congia 2026) + ideal control | $1.0000$ (med.) | **$2.80\%$** ($15.5\text{ dB}$) | $0.67\%$ (med.) | 3 Si EOMs + 2 cascaded 9-ch add-drop WS (36 rings) |
| **Hu et al. (Nature 2021)** [TFLN 2-ring molecule] | $d=2$ shifter / BS only | Measured TFLN ($Q_i \approx 2.7\times 10^6$) | — ($d=2$ only) | $\sim 90\%$ ($\sim 0.45\text{ dB}$) | Intrinsic FSR confinement | 2 coupled TFLN rings; not generalized to $SU(d \ge 3)$ |
| **Buddhiraju et al. (Nat. Commun. 2021)** [cascaded synthetic-dim rings] | Arbitrary $d\times d$ via inverse design | Lossless sim. | $>0.99999$ (lossless sim.) | Loss & wavepacket/phase scaling not characterized | $0.02\%$ with extra auxiliary boundary rings | $N_r \sim O(d)$ cascaded modulated rings + auxiliary boundary rings |
| **DE-SPM — Doped Si MRM (this work, $15\text{ GHz}$, Pareto opt.)** | $d=3$ DFT tritter $F_3$ | **Modeled doped-Si** $Q_i = 5\times 10^4$ + ideal control | **$0.9254$** ($\approx 0.93$) | **$30.26\%$** ($5.191\text{ dB}$) | $4.59\%$ | Single-stage planar 3-ring star on 1 bus; 2 per-gate DC coupler trims ($\mathcal{M}_{\text{mat}} = 3.9$, absorption-limited) |
| **DE-SPM — Het. Si–TFLN (this work, $15\text{ GHz}$, Pareto opt.)** | $d=3$ DFT tritter $F_3$ | **Modeled Het. Si–TFLN** $Q_i = 5\times 10^5$ + ideal control | **$0.99714$** | **$81.05\%$** ($0.912\text{ dB}$) | $6.69\%$ | Single-stage planar 3-ring star on 1 bus; 2 per-gate DC coupler trims ($\mathcal{M}_{\text{mat}} = 38.8$, crosses $<1\text{ dB}$ threshold) |
| **DE-SPM — TFLN, all $d-1=2$ couplers (this work, $15\text{ GHz}$)** | **Arbitrary Haar $SU(3)$** (Cayley + Bloch-Siegert, `use_all_couplers=True`) | **Modeled TFLN** $Q_i = 2\times 10^6$ + ideal control | **$0.99912$ med.** ($0.99778$ min; $0.99955$ at Pareto opt.) | **$85.45\%$ med. ($0.683\text{ dB}$)**; **$91.85\%$ ($0.369\text{ dB}$)** at Pareto opt. | **$0.234\%$ med.** ($0.316\%$ tritter; $0.02\text{ dB}$ bypass) | **Single-stage planar 3-ring star** on 1 bus; **2 per-gate DC coupler trims** ($\max|\delta J|=0.93\text{ GHz}$); no boundary rings; works on flex-grid $\{0,1,3\}$ |
| **DE-SPM — TFLN, 1 coupler (this work, $15\text{ GHz}$)** | **Arbitrary Haar $SU(3)$** (`use_all_couplers=False`, $\delta J_2$ only) | **Modeled TFLN** $Q_i = 2\times 10^6$ + ideal control | **$0.99903$ med.** ($0.99667$ min) | **$85.32\%$ med. ($0.690\text{ dB}$)** | **$0.236\%$ med.** | **Single-stage planar 3-ring star** on 1 bus; **1 per-gate DC coupler trim** ($\max|\delta J_2|=1.46\text{ GHz}$); minimal coupler-tuning footprint at $d=3$ |
| **DE-SPM — TFLN, $d=2\dots 6$ (this work, $25\text{ GHz}$)** | **Arbitrary Haar $SU(d)$** (`use_all_couplers=True`) | **Modeled TFLN** $Q_i = 2\times 10^6$ + ideal control | **$0.99897\text{–}1.00000$ med.** | **$86.7\text{–}89.4\%$ med.** ($0.49\text{–}0.62\text{ dB}$) | **$0.03\text{–}0.54\%$ med.** | **Single-stage planar $d$-ring star**; **$d-1$ per-gate DC coupler trims** ($\max|\delta J|\le 1.41\text{ GHz}$); $d \le d_{\max}^{\text{star}} \approx 11.5\text{–}14.9$; proved full-rank universal for all $d \ge 2$ |

**What is genuinely new:**
1. **Exact No-Zero-Leakage Theorem (Theorem 1)** for finite-channel, finite-harmonic 3-element traveling-wave QFPs, together with an explicit open-lattice vs. confined-model distinction and numerical Haar-random $SU(3)$ depth/throughput audit grounded in Congia et al. (2026)'s measured silicon chip parameters.
2. **The Dispersion-Engineered Star Photonic Molecule (DE-SPM) and its exact algebraic controllability proofs (Theorems 2–4):** Prior resonator work either stopped at $d=2$ (Hu et al. 2021) or required $O(d)$ cascaded rings plus auxiliary boundary rings and black-box numerical optimization (Buddhiraju et al. 2021). We prove via arrowhead inverse-spectral theory, a 5-line Cauchy partial-fraction rank theorem, and a Lagrange residue coupler-restoration theorem that a *single* planar $d$-ring star on one bus achieves equal external couplings, exact full-rank universal $SU(d)$ synthesis for all $d \ge 2$ (including non-contiguous flex-grid subspaces), automatic FSR subspace confinement without boundary rings, bounded analytic Cayley synthesis ($\|H(\chi^*)\|_2 \le \gamma_e\cot(\pi/(2d))$) with a deterministic global-phase-invariant harmonic tie-break, and explicit quantification of both single-coupler ($d=3$) and well-conditioned all-$(d-1)$-coupler per-gate DC trim regimes.
3. **Exact wavepacket, material-viability, and $d$-scaling laws (Theorem 5 & Eq. 8–12):** Closed-form Cauchy-residue Lorentzian overlap law, quadratic Gaussian differential-group-delay law, universal $\mathcal{M}_{\text{mat}}^{-2/3}$ Pareto loss law quantifying both the architectural gain in doped silicon ($2.80\% \to 30.26\%$ at $15\text{ GHz}$, still fidelity-limited to $F_W = 0.9254$ at $\mathcal{M}_{\text{mat}} = 3.9$) and the material threshold ($\mathcal{M}_{\text{mat}} \gtrsim 35$) achieved by heterogeneous Si–TFLN ($\mathcal{M}_{\text{mat}} = 38.8$) and monolithic TFLN ($\mathcal{M}_{\text{mat}} \ge 155$), and the exact first-order thermal-immunity transition between qubits ($d=2$, $C_{\text{diff}}=0$) and qudits ($d \ge 3$, $C_{\text{diff}} = 0.245 \to 0.396$) alongside quadratic-to-cubic RF clock jitter scaling.
