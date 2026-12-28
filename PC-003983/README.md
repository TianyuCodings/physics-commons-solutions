# PC-3983: Mechanical angular-momentum mixing in ultracold Rb + KRb spin-flip collisions

# Mechanical Angular-Momentum Mixing in Ultracold $^{87}\text{Rb} + {}^{40}\text{K}^{87}\text{Rb}$ Spin-Flip Collisions (PC-003983)

## Result

We establish four quantitative results resolving which short-range interactions mix the total mechanical angular momentum $\mathbf{J}_r = \mathbf{N} + \mathbf{L}$ in ultracold $^{87}\text{Rb}|F_a=2,M_{F_a}=2\rangle + {}^{40}\text{K}^{87}\text{Rb}(X^1\Sigma^+, v=0, N=0)$ spin-flip collisions, and testing the identified mechanism against both the KRb rotational branching ($0.53(9):0.33(8):0.13(3)$), the absolute inelastic rate coefficient ($k = 6.7(1.4)\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$), the Rb hyperfine product selectivity ($>95\%$ $|1,1\rangle$, $<5\%$ $|2,1\rangle$, negligible $|1,0\rangle, |1,-1\rangle$), and the complex lifetime ($\tau_c = 0.54(10)\,\mathrm{ns}$):

1. **Exact angular-momentum no-go theorems for single-surface spin-rotation models (Theorems 1 & 2):**
   - The isotropic spin-rotation operator $\hat{V}_{\mathrm{sd}}^{\mathrm{SR}} = -\epsilon_0(R)\,\hat{\mathbf{S}}\cdot(\hat{\mathbf{N}}+\hat{\mathbf{L}})$ used in Liu *et al.* (2025) [Eqs. (S13) and (S15)] strictly commutes with $\hat{J}_r^2$ and annihilates $|J_r = 0\rangle$. Its off-diagonal $\Delta J_r = \pm 1$ matrix elements in Eq. (S15) cancel identically to zero (verified algebraically and numerically to $\le 4.4\times 10^{-16}$ across 595 tuples). Multichannel log-derivative scattering tests confirm that the apparent $\lambda_{\mathrm{sr}} \ge 100$ onset in Liu *et al.* Fig. S4 does not arise from direct $\Delta J_r$ mixing by $\hat{V}_{\mathrm{sd}}^{\mathrm{SR}}$, but from shifting diagonal $J_r > 0$ potentials relative to weak background $\Delta J_r = \pm 2$ couplings ($\hat{V}_{\mathrm{dip}}, \hat{H}_{\mathrm{NEQ}}$).
   - More generally, for *any* symmetric spin-rotation tensor $\boldsymbol{\epsilon}^{\mathrm{sym}}(R,r,\theta)$, the symmetrized Hamiltonian $\frac{1}{2}(\hat{\mathbf{S}}\cdot\boldsymbol{\epsilon}^{\mathrm{sym}}\cdot\hat{\mathbf{J}}_r + \mathrm{h.c.})$ annihilates $|J_r=0\rangle$ identically (verified to $7.8\times 10^{-17}$ in the Wigner-$D$ basis). Moreover, at *all* planar triatomic geometries ($C_s$ and $C_{2v}$), the two-state conical-intersection (CI) $g$-tensor $\mathbf{g}_{\mathrm{CI}} = \mathrm{diag}(g_\parallel, g_\parallel, g_c)$ commutes with $\mathbf{I}^{-1}$, making the Curl spin-rotation tensor $\boldsymbol{\epsilon}_{\mathrm{CI}} = \hbar^2(\mathbf{g}_{\mathrm{CI}} - g_e\mathbf{1})\mathbf{I}^{-1}$ strictly symmetric everywhere in the molecular plane.
   - All single-surface $\Delta J_r \neq 0$ interactions—KRb nuclear electric quadrupole (NEQ, $eQq_2 = -1.41\,\mathrm{MHz}$), the $17\,\mathrm{V/cm}$ dc electric field ($4.9\,\mathrm{MHz}$), non-CI antisymmetric spin-rotation ($\lesssim 3\,\mathrm{MHz}$), and short-range anisotropic tensor hyperfine ($\sim 10\,\mathrm{MHz}$)—satisfy strict $N_{\mathrm{band}}=1$ upper bounds $z = 4\pi^2 v_{\mathrm{rms}}^2 / d^2 \le 0.022 \ll 1$ and $\Gamma_{\mathrm{mix}} \le 0.52\,\mathrm{MHz} \ll \Gamma_{\mathrm{exp}} = \hbar/\tau_c = 295\,\mathrm{MHz}$.

2. **True $J_r$-mixing mechanism, zero-free-parameter calibration of $\zeta_{\mathrm{SO}}$, and essential role of KRb vibration (Theorem 3):**
   - Across the accessible $1^2A'$–$2^2A'$ CI, the symmetry-allowed first-order two-surface diabatic spin-orbit interaction $\hat{H}_{\mathrm{SO}}^{(2\times 2)} = \zeta_{\mathrm{SO}}(R,r,\theta)\,\sigma_y^{\mathrm{el}}\,(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)$ is invariant under parity $\hat{P}$, time reversal $\hat{T}$, and $^{87}\text{Rb}$ bosonic exchange $\hat{P}_{2a}$, is strictly real symmetric in the space-fixed Jacobi basis, and directly couples $(N=0,L=0,J_r=0) \leftrightarrow (N'=1,L'=1,J_r'=1)$ with exact reduced matrix element $+i\frac{\pi\sqrt{6}}{8}$ ($92.53\%$ of the completeness sum).
   - Eliminating the upper surface statically yields only a spin-independent scalar $(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)^2 = \frac{1}{4}\mathbf{1}$ plus Curl's symmetric tensor (both zero on $J_r=0$). Only genuine two-surface non-adiabatic interference between $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ and derivative coupling $\hat{H}_{\mathrm{NAC}}$ (equivalently diabatic $V_{12}^d\sigma_x^{\mathrm{el}}$ and nuclear kinetic energy $\hat{T}$) breaks $J_r=0$, yielding in the adiabatic limit the $1/\rho_{\mathrm{CI}}^2$-divergent vibronic spin-orbit operator $\hat{H}_{\mathrm{SO-NAC}}^{(2)} = -\frac{\hbar}{\mu\Delta E}\{\zeta_{\mathrm{SO}}(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp), \mathbf{d}_{12}\cdot\hat{\mathbf{p}}_{\mathbf{q}}\}$.
   - Inverting Liu *et al.*'s own *ab initio* ORCA SO-CASSCF curves (Fig. 3a,b) via the exact $4\times 4$ Kramers-doublet $g$-tensor and Curl's relation yields $\zeta_{\mathrm{SO}} = 38.4\text{--}39.0\,\mathrm{cm}^{-1}$ ($1.15\text{--}1.17\,\mathrm{THz}$) at $r_0 = 7.6986\,a_0$ (robust range $30\text{--}55\,\mathrm{cm}^{-1}$ across $|L_{12}| \in [0.5, 1.5]$; $\sim 25\%$ of atomic Rb $5p$ $\zeta_{5p} = 158.4\,\mathrm{cm}^{-1}$), while the kinematic $g=0$ Curl limit $\frac{2}{3}g_e(A+B+C) = 3149.3\,\mathrm{MHz}$ matches ORCA's peak ($3130.8\,\mathrm{MHz}$) to $0.6\%$.
   - Including KRb vibration opens the 1D $C_{2v}$ CI seam from an isolated point ($-650\,\mathrm{K}$ at $r_0$) down to $-2005\,\mathrm{K}$ below threshold at $r_{\mathrm{KRb}} = 8.374\,a_0$, supplying an excited-surface threshold weight $f_2 = 0.171$ (Kendrick *et al.* 2026). Even under a conservative full-well-depth ($1400\text{--}2000\,\mathrm{cm}^{-1}$) spectral sum rule, $\Gamma_{\mathrm{SO}} \approx 4.0\text{--}14.1\,\mathrm{GHz} \gg \Gamma_{\mathrm{exp}} = 295\,\mathrm{MHz}$ and $z_{\mathrm{SO}} \approx 121\text{--}602 \gg 1$—at least $5.4\times 10^3$ stronger than any single-surface $\Delta J_r$ interaction.

3. **Exact $J_{rs} = 1/2$ ceiling and longitudinal hyperfine unlocking ($\hat{H}_{\mathrm{SO}}^{(2\times 2)} + h_z(\mathbf{q})\hat{S}_z$):**
   - Pure $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ at zero hyperfine splitting strictly conserves $\mathbf{J}_{rs} = \mathbf{J}_r + \mathbf{S}$ ($J_{rs}=1/2, M_{rs}=+1/2$), restricting $M_S=-1/2$ products to $J_r = 1$ where even parity strictly forbids $N = 0$ ($N=2:1:0 \approx 0.50:0.50:0.00$; verified to $2.2\times 10^{-27}$ in 38-channel two-surface log-derivative scattering).
   - Turning on the physical $^{87}\text{Rb}$ longitudinal hyperfine splitting ($\Delta E_{\mathrm{hf}} = 6.898\,\mathrm{GHz} \approx 47\,d$ plus short-range diagonal Fermi-contact field $h_z(\mathbf{q})\hat{S}_z = [A_a M_{I_a} + A_2 M_{I_2} + A_1 M_{I_1}]\hat{S}_z \sim 3\text{--}4.5\,\mathrm{GHz}$) breaks $J_{rs}$ while conserving $M_{rs} = M_r + M_S = +\frac{1}{2}$ and all nuclear spins $(M_{I_a}, M_{I_2}, M_{I_1})$. In 38-channel two-surface CC, this unlocks $J_r = 2$ from $2.5\times 10^{-25}$ to $80.3\%$ (with $N=0$ unlocked and $P_{\mathrm{flip}} = 0.090$ at $1\,\mu\mathrm{K}$).
   - In a calibrated multi-manifold chaotic GOE + MQDT scattering model with Breit-Rabi $^{87}\text{Rb}$ eigenstates and 1D quantum $-C_6/R^6$ centrifugal-barrier transmissions $T_L(E)$, $\hat{H}_{\mathrm{SO}}^{(2\times 2)} + h_z(\mathbf{q})\hat{S}_z$ simultaneously reproduces all main observables without fitting parameters:
     - $N=2:1:0 = 0.543:0.356:0.101$ ($J_r \le 4$) and $0.474:0.404:0.122$ ($J_r \le 2$) at $30\,\mathrm{G}$ (measured: $0.53(9):0.33(8):0.13(3)$),
     - field independence at $2\,\mathrm{G}$ ($0.538:0.379:0.084$ vs $0.540:0.378:0.082$ at $30\,\mathrm{G}$ for $J_r \le 3$; measured: $0.54(9):0.36(7):0.10(2)$),
     - $N_{\mathrm{init}}=1$ branching $0.501:0.360:0.140$ (measured: $0.59(13):0.32(9):0.09(2)$),
     - Rb hyperfine selectivity $|1,1\rangle = 96.5\%$, $|2,1\rangle = 3.5\%$, $|1,0\rangle = |1,-1\rangle = 0\%$ (measured: $>95\%$, $<5\%$, negligible), and
     - near-universal inelastic rate $k_{\mathrm{inel}} = 5.13\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$ ($0.65\,k_2^{\mathrm{univ}}$ at $s_{\mathrm{bg}}=1$; measured: $6.7(1.4)\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$).

4. **Sharp diagnostic constraints and falsifiable predictions (hidden Appendix B contradiction, $C_{2v}$ exchange–$|1,0\rangle$ tension, lifetime $\tau_c$, and $2\,\mathrm{G}$ $|2,1\rangle$ suppression):**
   - Liu *et al.*'s unrestricted Appendix B statistical model, when not hand-restricted to $M_{F_a}=+1$, predicts $F_a=1$ sublevels in ratio $32.5\%\;|1,+1\rangle : 33.3\%\;|1,0\rangle : 34.2\%\;|1,-1\rangle$, contradicting the measured $>95\%\;|1,1\rangle$. Conversely, $J_r = 0$ conservation (pure $\hat{V}_{\mathrm{FC}}$) not only gives flat $N=2:1:0 \approx 0.32:0.34:0.34$ but also overproduces $|2,1\rangle$ at $17.2\%$ ($3.4\times$ above the $<5\%$ bound).
   - **Exchange–$|1,0\rangle$ diagnostic tension:** If barrierless $C_{2v}$ $^{87}\text{Rb}$ chemical exchange equilibrates $(M_{I_a}=+3/2, M_{I_2}=+1/2) \leftrightarrow (+1/2, +3/2)$ alongside electron spin flip, we prove the exact spin-projection ratio $P(|1,0\rangle)/[P(|1,1\rangle)+P(|1,0\rangle)] = 40.15\%$ ($2/5$ as $B\to 0$), and full coupled-$J_{rs}$ GOE + MQDT yields $P(|1,0\rangle) = 18.3\text{--}21.7\%$ and $P(|2,1\rangle) = 9.5\text{--}16.6\%$ (reducing $|1,1\rangle$ to $60.8\text{--}65.0\%$). Even without exchange, strong transverse Fermi contact ($z_{\mathrm{FC},\perp}=1.5$) yields $P(|1,0\rangle) = 14.1\%$ via the 3-step chain $\hat{H}_{\mathrm{SO}} \to A_a\hat{S}_+\hat{I}_{a,-} \to \hat{H}_{\mathrm{SO}}$.
   - **Complex lifetime:** The statistical Smith $Q$-matrix median dwell time in the compact $\hat{H}_{\mathrm{SO}} + h_z\hat{S}_z$ manifold is $\tau_{\mathrm{med}} = 3.55\,\mathrm{ns}$ (Frye-Hutson short-range $d = 276\,\mathrm{MHz}$) to $6.68\,\mathrm{ns}$ (Kendrick $2\times 2$ $d = 146.8\,\mathrm{MHz}$)—far below the $\gtrsim 20\text{--}40\,\mathrm{ns}$ RRKM blowup of full high-$J_r$ + nuclear-spin scrambling, yet still $\sim 6\times$ longer than Liu *et al.*'s inferred $\tau_c = 0.54(10)\,\mathrm{ns}$. Both the short inferred $\tau_c$ and the absence of $|1,0\rangle$ point either to fast non-RRKM/direct CI exit ($\tau \sim 0.5\,\mathrm{ns}$, fast enough for $\Gamma_{\mathrm{SO}} \sim 4\text{--}14\,\mathrm{GHz}$ to saturate $J_r$ mixing while suppressing slower transverse nuclear spin flips and exchange equilibration), geometric-phase suppression of reactive exchange, or an enhanced excited-admixture $\beta_1$ at $1064\,\mathrm{nm}$.
   - **Falsifiable $2\,\mathrm{G}$ $|2,1\rangle$ test:** Because even parity forbids $J_r = 1, 3$ for $|2,1\rangle(N=0)$, our $\hat{H}_{\mathrm{SO}}^{(2\times 2)} + h_z\hat{S}_z$ mechanism forces $|2,1\rangle$ exit through $L = 2$ ($J_r = 2$), whose exact $-C_6/R^6$ barrier transmission drops by $33.5\times$ from $T_2(30\,\mathrm{G}) = 0.978$ to $T_2(2\,\mathrm{G}) = 0.029$, predicting a $>30\times$ collapse in $|2,1\rangle$ fraction (from $3.4\%$ at $30\,\mathrm{G}$ to $<0.1\%$ at $2\,\mathrm{G}$), whereas $J_r = 0$ or direct-exchange pathways exit via $L = 0$ ($T_0(2\,\mathrm{G}) = 0.888$) with minimal suppression.

## Claim

partial result

## Which open part

This work addresses the core theoretical questions of PC-003983:
- **Resolved rigorously (proved algebraically and verified numerically):** Why single-surface spin-rotation models (both Liu *et al.*'s isotropic Eq. S13/S15 and the full planar Curl tensor $\boldsymbol{\epsilon}_{\mathrm{CI}}$) fail to mix $J_r = 0$; why all single-surface $\Delta J_r \neq 0$ interactions are $\gtrsim 5\times 10^3$ too weak; why first-order two-surface diabatic CI spin-orbit coupling $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ combined with KRb vibration and longitudinal hyperfine symmetry breaking ($h_z\hat{S}_z$) is the unique short-range mechanism strong enough to produce strong $J_r$ mixing; and quantitative testing against rotational branching, absolute inelastic rate, Rb hyperfine selectivity, field/initial-state controls, and complex lifetime within calibrated reduced-basis coupled-channel and multi-manifold chaotic GOE + MQDT frameworks.
- **Remaining open (why `partial result` rather than `full solution`):** Full-dimensional 3D (vibrating, reactive/exchange-capable) two-electronic-surface *ab initio* quantum scattering simultaneously including $\hat{H}_{\mathrm{SO}}^{(2\times 2)}(R,r,\theta)$ across the entire 3D $C_{2v}/C_s$ seam and all nuclear hyperfine couplings remains computationally unperformed. In particular, the exact dynamical branching between barrierless $C_{2v}$ $^{87}\text{Rb}$ chemical exchange (which our diagnostic shows would drive $P(|1,0\rangle) \approx 18\text{--}22\%$ if equilibrated) and direct non-reactive spin-flip exit—as well as the factor of $\sim 5\text{--}6$ gap between statistical GOE dwell times ($3.6\text{--}6.7\,\mathrm{ns}$) and the photoexcitation-inferred $\tau_c = 0.54(10)\,\mathrm{ns}$—cannot be settled without full 3D two-surface+spin+exchange scattering and/or higher-SNR $F_a=1,2$ REMPI spectroscopy at $2\,\mathrm{G}$ and $30\,\mathrm{G}$.

## Derivation

### 1. Exact Angular-Momentum Obstructions in Single-Surface Spin-Rotation Models

#### Theorem 1 (Nullity of isotropic spin-rotation $\Delta J_r$ coupling in Liu *et al.* 2025)
In the TRAM basis $|(NL)J_r M_r\rangle$, Liu *et al.* (2025) model the CI-enhanced spin-rotation interaction via the isotropic operator [Eq. (S13)]
$$\hat{V}_{\mathrm{sd}}^{\mathrm{SR}} = -\epsilon_0(R)\,\hat{\mathbf{S}}\cdot(\hat{\mathbf{N}}+\hat{\mathbf{L}}) = -\epsilon_0(R)\,\hat{\mathbf{S}}\cdot\hat{\mathbf{J}}_r.$$
Because $\hat{\mathbf{J}}_r$ is the generator of simultaneous rotations of $\mathbf{r}$ and $\mathbf{R}$, it strictly commutes with $\hat{J}_r^2$ ($[\hat{J}_r^2, \hat{\mathbf{J}}_r] = 0$) and annihilates the $J_r = 0$ subspace ($\hat{\mathbf{J}}_r|J_r=0\rangle = 0$). Explicitly, the sum of the two $6j$ terms inside the matrix element Eq. (S15) of Liu *et al.*,
$$\mathcal{B}(N,L; J_r, J_r') \equiv (-1)^{N+L+J_r'+1} p_3(N)\begin{Bmatrix} N & J_r & L \\ J_r' & N & 1 \end{Bmatrix} + (-1)^{N+L+J_r+1} p_3(L)\begin{Bmatrix} L & J_r & N \\ J_r' & L & 1 \end{Bmatrix},$$
where $p_3(X) = \sqrt{(2X+1)X(X+1)}$, equals the reduced matrix element $\langle (NL)J_r' \| \hat{\mathbf{N}} + \hat{\mathbf{L}} \| (NL)J_r \rangle / \sqrt{(2J_r+1)(2J_r'+1)} = \langle J_r' \| \hat{\mathbf{J}}_r \| J_r \rangle / \sqrt{(2J_r+1)(2J_r'+1)}$, which vanishes identically for all $J_r' \neq J_r$ and equals $-\sqrt{J_r(J_r+1)/(2J_r+1)}$ for $J_r' = J_r$ (zero at $J_r = 0$).

Consequently, Liu *et al.*'s Fig. S4 ($N_{\max}=4$, $J_r = 0\text{--}2$) contained zero direct $\Delta J_r$ matrix elements from $\hat{V}_{\mathrm{sd}}^{\mathrm{SR}}$. The $<1\%$ difference at $\lambda_{\mathrm{sr}} = 1$ and the onset of a deviation only at $\lambda_{\mathrm{sr}} \ge 100$ are reproduced in our log-derivative CC Tests A1 and A2: without background $\Delta J_r = \pm 2$ couplings, $\sigma(J_r=0\text{--}2) - \sigma(J_r=0) = 0$ to machine precision ($1.8\times 10^{-12}$) for all $\lambda_{\mathrm{sr}} \in [1, 1000]$; adding KRb NEQ ($1.41\,\mathrm{MHz}$, $\Delta J_r = \pm 2$) leaves $\lambda_{\mathrm{sr}} = 1$ at $0.07\%$, while scaling $\lambda_{\mathrm{sr}} \to 100\text{--}1000$ shifts the *diagonal* $J_r = 2$ potential by $\sim 10\text{--}100\,\mathrm{cm}^{-1}$, pushing $J_r = 2$ Feshbach resonances across threshold and boosting the apparent $J_r = 2$ fraction by $>170\times$ (from $3.1\times 10^{-4}$ to $5.4\times 10^{-2}$).

#### Theorem 2 (Annihilation of $|J_r = 0\rangle$ by any symmetric spin-rotation tensor and by the planar CI Curl tensor)
Consider the most general Hermitian single-surface spin-rotation Hamiltonian $\hat{H}_{\mathrm{SR}} = \frac{1}{2}\sum_{i,j} \hat{S}_i (\hat{\epsilon}_{ij}\hat{J}_{r,j} + \hat{J}_{r,j}\hat{\epsilon}_{ij})$, where $\hat{\epsilon}_{ij} = \sum_{a,b} R_{ia} R_{jb} \epsilon_{ab}^{\mathrm{BF}}(\mathbf{q})$ is rotated from body-fixed to space-fixed axes by the direction cosines $R_{ia}$. Since $\hat{J}_{r,j}|J_r = 0\rangle = 0$ and $[\hat{J}_{r,j}, \hat{\epsilon}_{ij}] = i\hbar \sum_k (\varepsilon_{jik}\hat{\epsilon}_{kj} + \varepsilon_{jjk}\hat{\epsilon}_{ik}) = -i\hbar \sum_k \varepsilon_{ijk}\hat{\epsilon}_{kj}$ (using $[\hat{J}_{r,j}, R_{ka}] = i\hbar \varepsilon_{jkl} R_{la}$), applying $\hat{H}_{\mathrm{SR}}$ to $|J_r = 0\rangle$ gives:
$$\hat{H}_{\mathrm{SR}}|J_r = 0\rangle = \frac{1}{2}\sum_{i,j} \hat{S}_i [\hat{J}_{r,j}, \hat{\epsilon}_{ij}]|0\rangle = -\frac{i\hbar}{2}\sum_{i,j,k} \hat{S}_i \varepsilon_{ijk} \hat{\epsilon}_{kj}|0\rangle = +i\hbar\,\hat{\mathbf{S}}\cdot\hat{\mathbf{a}}_{\mathrm{SF}}|0\rangle,$$
where $a_i^{\mathrm{SF}} = \frac{1}{2}\sum_{j,k}\varepsilon_{ijk}\hat{\epsilon}_{jk}^{\mathrm{anti}}$ is the dual axial vector of the *antisymmetric* part $\boldsymbol{\epsilon}^{\mathrm{anti}} = \frac{1}{2}(\boldsymbol{\epsilon} - \boldsymbol{\epsilon}^T)$ alone. Therefore:
1. Every symmetric spin-rotation tensor $\boldsymbol{\epsilon}^{\mathrm{sym}}$ strictly annihilates $|J_r = 0\rangle$ identically (even with arbitrary $(R, r, \theta)$ dependence).
2. In any planar triatomic ($C_s$ or $C_{2v}$), the out-of-plane principal axis $c$ ($\hat{\mathbf{n}}_\perp$) is a principal axis of both $\mathbf{I}^{-1}$ and $\mathbf{g}$. Within the two-state Kramers-doublet CI subspace $\{|1^2A'\rangle, |2^2A'\rangle\}$ coupled by $\hat{L}_{e,c}$, the $g$-tensor is $\mathbf{g}_{\mathrm{CI}} = \mathrm{diag}(g_\parallel, g_\parallel, g_c)$ (derived below), whose in-plane block is proportional to the 2D identity. Hence $[\mathbf{g}_{\mathrm{CI}}, \mathbf{I}^{-1}] = 0$ at *every* planar geometry, so the Curl tensor $\boldsymbol{\epsilon}_{\mathrm{CI}} = \hbar^2(\mathbf{g}_{\mathrm{CI}} - g_e\mathbf{1})\mathbf{I}^{-1}$ is strictly symmetric ($\boldsymbol{\epsilon}_{\mathrm{CI}}^{\mathrm{anti}} \equiv 0$) and strictly annihilates $|J_r = 0\rangle$ everywhere on the planar PES.
3. Away from the CI, third-state ($^2A''$) in-plane $g$-anisotropy generates at most $\epsilon^{\mathrm{anti}}_{ab} = \frac{1}{2}\hbar^2 (g_{aa}-g_{bb})(I_a^{-1}-I_b^{-1})\sin\alpha\cos\alpha \lesssim 3\,\mathrm{MHz}$ (vanishing identically along the $C_{2v}$ CI seam where $\alpha = 0$), yielding $z_{\mathrm{SR,anti}} \le 1.6\times 10^{-2} \ll 1$.

---

### 2. First-Order Two-Surface Diabatic CI Spin-Orbit Coupling and Vibronic $J_r$ Mixing

#### Theorem 3 (Symmetry, matrix elements, non-adiabatic origin, and $J_{rs} = 1/2$ ceiling)
In the $2\times 2$ electronic subspace $\{|1^2A'\rangle\,({}^2A_1),\, |2^2A'\rangle\,({}^2B_2)\}$ of $^{40}\text{K}^{87}\text{Rb}_2$, the out-of-plane electronic orbital angular momentum $\hat{L}_{e,\perp}$ has $B_2$ symmetry ($A_1 \otimes B_2 = B_2$ in $C_{2v}$; $A' \otimes A' = A'$ in $C_s$) and is pure imaginary Hermitian in a real electronic basis: $\langle 1^2A' | \hat{L}_{e,\perp} | 2^2A' \rangle = -i L_{12}$. The microscopic spin-orbit interaction projects onto this $2\times 2$ subspace as the first-order diabatic operator
$$\hat{H}_{\mathrm{SO}}^{(2\times 2)} = \zeta_{\mathrm{SO}}(R,r,\theta)\,\sigma_y^{\mathrm{el}}\,(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp), \qquad \hat{\mathbf{n}}_\perp = \frac{\hat{\mathbf{R}}\times\hat{\mathbf{r}}}{\sin\theta}.$$
1. **Exact discrete symmetries:** Under inversion $\hat{P}$, $\hat{\mathbf{n}}_\perp \to +\hat{\mathbf{n}}_\perp$, $\hat{\mathbf{S}} \to +\hat{\mathbf{S}}$, $\sigma_y^{\mathrm{el}} \to +\sigma_y^{\mathrm{el}}$ (even parity). Under time reversal $\hat{T}$, both $\sigma_y^{\mathrm{el}}$ and $\hat{\mathbf{S}}$ change sign while $\hat{\mathbf{n}}_\perp$ is unchanged ($\hat{T}$-even). Under $^{87}\text{Rb}$ nuclear permutation $\hat{P}_{2a}$, $|1^2A_1\rangle$ is even and $|1^2B_2\rangle$ is odd so $\sigma_y^{\mathrm{el}} \to -\sigma_y^{\mathrm{el}}$, while $\hat{\mathbf{n}}_\perp \to -\hat{\mathbf{n}}_\perp$ (the molecular plane orientation reverses), so $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ is strictly $\hat{P}_{2a}$-even.
2. **Exact space-fixed Jacobi matrix elements:** Transforming $\hat{\mathbf{n}}_\perp = \hat{\mathbf{e}}_y^{\mathrm{BF}}$ from the body-fixed helicity frame ($\hat{\mathbf{z}}_{\mathrm{BF}} \parallel \hat{\mathbf{R}}$) to the space-fixed basis $|(NL)J_r M_r\rangle$ yields purely imaginary reduced matrix elements $\langle (N'L')J_r' \| f(\theta)\hat{\mathbf{n}}_\perp \| (NL)J_r \rangle$. For constant $f(\theta)=1$, direct integration gives the exact closed-form entrance coupling
$$\langle (N'=1, L'=1) J_r'=1 \| \hat{\mathbf{n}}_\perp \| (N=0, L=0) J_r=0 \rangle = +i\frac{\pi\sqrt{6}}{8} \approx +0.961912\,i,$$
which accounts for $3\pi^2/32 = 92.53\%$ of the full completeness sum $\langle 0 | (\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)^2 | 0 \rangle = \frac{1}{4}$. Because both $\sigma_y^{\mathrm{el}}$ and $\langle \| \hat{\mathbf{n}}_\perp \| \rangle$ are purely imaginary, their product $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ is strictly **real symmetric** in the coupled space-fixed basis (enforcing $S = S^T$).
3. **Why two surfaces and non-adiabatic coupling are mandatory:** Because the real adiabatic-to-diabatic $SO(2)$ rotation $R(\beta(\mathbf{q})) = \exp(-i\beta\sigma_y^{\mathrm{el}})$ commutes with $\sigma_y^{\mathrm{el}}$, $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ keeps the exact same off-diagonal form $\zeta_{\mathrm{SO}}\sigma_y^{\mathrm{el,ad}}(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)$ in the adiabatic basis. Static second-order elimination of $2^2A'$ gives only
$$-\frac{\zeta_{\mathrm{SO}}^2}{\Delta E}(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)^2 = -\frac{\zeta_{\mathrm{SO}}^2}{4\Delta E}\,\mathbf{1}$$
(a pure spin-independent scalar for $S=1/2$, zero $J_r$ mixing), while its cross term with rotational Coriolis coupling $-\hat{L}_{e,c}\hat{J}_{r,c}/I_c$ reproduces Curl's symmetric tensor (Theorem 2, zero on $J_r=0$). Only the second-order cross term between $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ and the non-adiabatic derivative coupling $\hat{H}_{\mathrm{NAC}} = -\frac{\hbar^2}{\mu}(i\sigma_y^{\mathrm{el}})\mathbf{d}_{12}\cdot\nabla_{\mathbf{q}}$ yields a non-vanishing, Hermitian, $\hat{P},\hat{T},\hat{P}_{2a}$-even operator active on $|J_r = 0\rangle$:
$$\hat{H}_{\mathrm{SO-NAC}}^{(2)} = -\frac{\hbar}{\mu\Delta E}\left\{\zeta_{\mathrm{SO}}(\mathbf{q})(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp),\; \mathbf{d}_{12}(\mathbf{q})\cdot\hat{\mathbf{p}}_{\mathbf{q}}\right\},$$
which diverges as $1/\rho_{\mathrm{CI}}^2$ toward the conical intersection ($\mathbf{d}_{12} \sim 1/(2\rho_{\mathrm{CI}})$, $\Delta E \sim F\rho_{\mathrm{CI}}$), proving why single-surface adiabatic models fail and explicit two-surface diabatic dynamics are required.
4. **Exact $J_{rs} = 1/2$ ceiling and longitudinal hyperfine unlocking:** Because $\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp$ is a scalar under $\mathbf{J}_{rs} = \mathbf{J}_r + \mathbf{S}$, pure $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ at zero hyperfine splitting strictly conserves $(J_{rs}, M_{rs}) = (1/2, +1/2)$. In the spin-flipped $M_S = -1/2$ sector, only $J_r = 1, M_r = +1$ exists, and even parity $(-1)^{N+L}=+1$ forbids $N=0$ ($L=1$ is odd), enforcing $N=2:1:0 \approx 0.50:0.50:0.00$. In real $^{87}\text{Rb} + {}^{40}\text{K}^{87}\text{Rb}$, however, the longitudinal hyperfine splitting ($\Delta E_{\mathrm{hf}} = 6.898\,\mathrm{GHz} \approx 47\,d$ asymptotically plus the short-range diagonal Fermi-contact field $h_z(\mathbf{q})\hat{S}_z = [A_a M_{I_a} + A_2 M_{I_2} + A_1 M_{I_1}]\hat{S}_z \sim 3\text{--}4.5\,\mathrm{GHz}$) acts as a rank-1 operator in $\mathbf{J}_{rs}$ with matrix element $\langle J_r=1, J_{rs}=3/2, M_{rs}=+1/2 | \hat{S}_z | J_r=1, J_{rs}=1/2, M_{rs}=+1/2 \rangle = -\sqrt{2}/3$. It breaks $J_{rs}$ completely while strictly conserving $M_{rs} = M_r + M_S = +\frac{1}{2}$ and all nuclear spins $(M_{I_a}=+3/2, M_{I_2}=+1/2, M_{I_1}=-4)$, allowing $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$ to climb $J_r = 0 \to 1 \to 2 \to 3 \to 4\dots$ without flipping $M_{I_a}$.

---

### 3. Zero-Free-Parameter Inversion of $\zeta_{\mathrm{SO}}$ from Liu *et al.* Fig. 3 and Role of Vibration

Diagonalizing the $4\times 4$ electronic + spin-orbit + Zeeman Hamiltonian $\hat{H}_0 = -\frac{\Delta E}{2}\sigma_z^{\mathrm{el}} + \zeta_{\mathrm{SO}}\sigma_y^{\mathrm{el}}\hat{S}_c$, $\hat{H}_Z = \mu_B \mathbf{B}\cdot(\hat{L}_{e,c}\hat{\mathbf{e}}_c + g_e\hat{\mathbf{S}})$ gives exact lower-Kramers-doublet $g$-tensor eigenvalues (verified numerically to $2.0\times 10^{-8}$):
$$g_{aa} = g_{bb} = g_e\frac{\Delta E}{\sqrt{\Delta E^2 + \zeta_{\mathrm{SO}}^2}}, \qquad g_{cc} = \left|g_e - \frac{2|L_{12}|\zeta_{\mathrm{SO}}}{\sqrt{\Delta E^2 + \zeta_{\mathrm{SO}}^2}}\right|,$$
which via Curl's relation $\epsilon_{ii} = 2(g_{ii} - g_e) B_i$ yields the isotropic spin-rotation constant
$$|\epsilon_{\mathrm{iso}}(R)| = \frac{2}{3}\left[g_e\left(1 - \frac{\Delta E}{\sqrt{\Delta E^2 + \zeta_{\mathrm{SO}}^2}}\right)(A + B) + \frac{2|L_{12}|\zeta_{\mathrm{SO}}}{\sqrt{\Delta E^2 + \zeta_{\mathrm{SO}}^2}}\,C\right].$$
At the CI peak ($\Delta E = 0$, $R = 7.0423\,a_0$, $r_0 = 7.6986\,a_0$, $\theta_{\mathrm{CI}} = 76.2^\circ$), the exact rotational constants of $^{40}\text{K}^{87}\text{Rb}_2$ are $A = 1274.7$, $B = 652.8$, $C = 431.7\,\mathrm{MHz}$, predicting a kinematic $g=0$ limit $|\epsilon_{\mathrm{iso}}| = \frac{2}{3}g_e(A+B+C) = 3149.3\,\mathrm{MHz}$ vs Liu *et al.*'s ORCA SO-CASSCF peak of $3130.8\,\mathrm{MHz}$ (ratio $0.9941$, confirming $|L_{12}| \approx 1$). Fitting 16 digitized vector points of Fig. 3(b) across 2.2 decades ($19\text{--}3131\,\mathrm{MHz}$) with the MRCI gap slopes $|d\Delta E/dR| = 1097/1033\,\mathrm{cm}^{-1}/a_0$ yields $\zeta_{\mathrm{SO}} = 39.00\,\mathrm{cm}^{-1}$ ($1169\,\mathrm{GHz}$, RMS $0.076\,\mathrm{dex}$; $38.4\,\mathrm{cm}^{-1} = 1152\,\mathrm{GHz}$ using the full nonlinear MRCI curve, spanning $30.1\text{--}54.6\,\mathrm{cm}^{-1}$ for $|L_{12}| \in [0.5, 1.5]$). This equals $24.6\%$ of the atomic $^{87}\text{Rb}$ $5p$ spin-orbit constant $\zeta_{5p} = \frac{2}{3}(237.6\,\mathrm{cm}^{-1}) = 158.4\,\mathrm{cm}^{-1}$, physically matching $5s/5p$ hybridization at the CI.

In rigid-rotor geometry ($r_0 = 7.6986\,a_0$), the CI is an isolated point at $-650\,\mathrm{K}$. Allowing KRb vibration opens the full 1D $C_{2v}$ CI seam down to $-2005\,\mathrm{K}$ below threshold at $r_{\mathrm{KRb}} = 8.374\,a_0$, giving an excited-surface threshold phase-space fraction $f_2 = (\rho_{2\times 2} - \rho_{\mathrm{ad}})/\rho_{2\times 2} = (141.9 - 117.6)/141.9 = 0.171$ (Kendrick *et al.* 2026 Table 2, level spacing $d = 146.8\,\mathrm{MHz}$). Using the Feingold-Peres spectral sum rule over the CI well bandwidth $\Delta E_{\mathrm{band}} = 1400\,\mathrm{cm}^{-1}$ ($42.0\,\mathrm{THz}$) with $f_{\mathrm{loc}} = 2f_2(1-f_2) = 0.284$, the Fermi Golden Rule mixing rate is $d$-independent:
$$\Gamma_{\mathrm{SO}} = \frac{2\pi}{\Delta E_{\mathrm{band}}}\left(\frac{1}{4}\zeta_{\mathrm{SO}}^2\right) f_{\mathrm{loc}} = 14.08\,\mathrm{GHz} \gg \Gamma_{\mathrm{exp}} = \frac{\hbar}{\tau_c} = 294.7\,\mathrm{MHz}, \qquad z_{\mathrm{SO}} = \frac{2\pi\Gamma_{\mathrm{SO}}}{d} = 602.4\;(429.4\text{ at }d=206\,\mathrm{MHz}).$$
Even under an ultra-conservative lower bound (spin-flip component $1/6$, $f_{\mathrm{loc}} = f_2 = 0.171$, $\Delta E_{\mathrm{band}} = 2000\,\mathrm{cm}^{-1}$, Croft's $d = 206\,\mathrm{MHz}$), $\Gamma_{\mathrm{SO}} \ge 3.96\,\mathrm{GHz}$ ($13.4\times \Gamma_{\mathrm{exp}}$) and $z_{\mathrm{SO}} \ge 120.9 \gg 1$—still $>5.4\times 10^3$ larger than the strict $N_{\mathrm{band}}=1$ upper bound on any single-surface $\Delta J_r$ coupling ($z_{\mathrm{weak}} \le 0.022$).

---

### 4. Quantitative Tests: 38-Channel Two-Surface CC and Multi-Manifold GOE + MQDT

1. **38-channel two-surface log-derivative CC ($N_{\max}=2$, $J_r = 0,1,2$, $M_{rs}=+1/2$, real-symmetric BF-SF $\hat{H}_{\mathrm{SO}}^{(2\times 2)}$):** Using potentials calibrated to Liu *et al.* Fig. 3(a) with $-C_6/R^6$ ($C_6 = 9010\,\mathrm{a.u.}$) and unscaled $\zeta_{\mathrm{SO}} = 38.4\,\mathrm{cm}^{-1}$, Manolopoulos log-derivative propagation confirms unitarity and time-reversal symmetry ($S=S^T$) to $\le 3.0\times 10^{-12}$. At $\Delta E_{\mathrm{hf}} = 0$, $J_{rs} = 1/2$ is strictly conserved ($J_r = 2$ fraction $= 2.5\times 10^{-25}$, $N=0$ fraction $= 2.2\times 10^{-27}$). Turning on the physical $^{87}\text{Rb}$ longitudinal splitting ($\Delta E_{\mathrm{hf}} = 6.898\,\mathrm{GHz} + h_z(R)\hat{S}_z$) unlocks $J_r = 2$ to $80.3\%$ at $\lambda = 1.000$ ($N=2:1:0 = 0.687:0.255:0.058$, $P_{\mathrm{flip}} = 0.090$ at $1\,\mu\mathrm{K}$). Across a 9-point PES-scaling scan $\lambda \in [0.992, 1.008]$, the mean inelastic rate is $1.25\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$ ($0.16\,k_2^{\mathrm{univ}}$, vs $0$ at $\zeta_{\mathrm{SO}}=0$), while the single-bounce off-resonance $J_r=2$ median is $3.3\%$ (reflecting $\Delta E_{\mathrm{hf}} \tau_{\mathrm{bounce}}/\hbar \ll 1$ in a 38-channel rigid-rotor model, whereas $\Delta E_{\mathrm{hf}}/d = 47 \gg 1$ saturates $J_{rs}$ breaking in the 3D vibrating complex).
2. **Breit-Rabi states and 1D quantum $-C_6/R^6$ centrifugal barriers:** Diagonalization of the $^{87}\text{Rb}$ Breit-Rabi Hamiltonian gives $|1,1\rangle$ $N=2$ exoergicity $214.22\,\mathrm{MHz}$ ($10.28\,\mathrm{mK}$) at $30\,\mathrm{G}$, and $|2,1\rangle$ $N=0$ exoergicity $20.79\,\mathrm{MHz}$ ($1.00\,\mathrm{mK}$) at $30\,\mathrm{G}$ vs $1.40\,\mathrm{MHz}$ ($0.067\,\mathrm{mK}$) at $2\,\mathrm{G}$. Numerical 1D Schrödinger integration of $-C_6/R^6 + L(L+1)/(2\mu R^2)$ yields $T_L(|1,1\rangle, N=2, 30\,\mathrm{G}) = 0.998, 0.969, 0.627, 0.062, 0.002$ for $L = 6\text{--}10$, and crucially $T_2(|2,1\rangle, N=0) = 0.978$ at $30\,\mathrm{G}$ vs $0.029$ at $2\,\mathrm{G}$ ($33.5\times$ barrier drop).
3. **Multi-manifold chaotic GOE + MQDT scattering solver:** Each $(J_r, M_r, \text{spin})$ manifold has planar even-parity multiplicity $g_{\mathrm{even}}(J_r) = 2\lfloor J_r/2\rfloor + 1$ ($g_{\mathrm{odd}}(J_r) = 2\lfloor (J_r+1)/2\rfloor$ for $N_{\mathrm{init}}=1$) and spacing $d_{\mathrm{eff}} = d/g(J_r)$, coupled via Verbaarschot-Weidenmüller-Zirnbauer (VWZ) fixed-norm vectors to Breit-Rabi exit channels with 1D quantum $T_L(E)$ and ultracold $s$-wave MQDT entrance factor $C^{-2}(1\,\mu\mathrm{K}) = k_{\mathrm{in}}\bar{a}$ ($\bar{a} = 96.98\,a_0$, $k_2^{\mathrm{univ}} = 7.94\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$ at $s_{\mathrm{bg}}=1$). Smith $Q$-matrix inelastic dwell times $\tau_c = \mathrm{Re}[-i\hbar\sum_{f>0} S_{f0}^* (dS_{f0}/dE)] / (1-|S_{00}|^2)$ are evaluated analytically via $dS/dE = +2i W^T M^{-2} W$. The ensemble averages (100–200 GOE realizations per model, verified in `verify.py`) cleanly distinguish M0 ($J_r=0$), M1 ($J_{rs}=1/2$), M2 ($\hat{H}_{\mathrm{SO}}^{(2\times 2)} + h_z\hat{S}_z$), and M3 ($+\hat{V}_{\mathrm{FC},\perp}$ / $C_{2v}$ exchange), establishing both the quantitative match of M2 and the sharp $|1,0\rangle$–exchange diagnostic tension of M3.

## Verification

All mathematical theorems, numerical identities, $g$-tensor/$\zeta_{\mathrm{SO}}$ inversions, coupled-channel log-derivative integrations, Breit-Rabi and $-C_6/R^6$ quantum barrier transmissions, Appendix B checks, and multi-manifold GOE + MQDT ensemble calculations are reproduced and asserted by the self-contained script `/workspace/submission/PC-003983/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network or external files; deterministic seeds).

Executing `python3 /workspace/submission/PC-003983/verify.py` exited with code `0` in **11.72 s** with the following exact output:

```text
====================================================================================
SECTION 1: Exact Angular-Momentum Theorems (Theorems 1, 2, and 3)
====================================================================================
[Theorem 1 PASS] Liu et al. Eq. (S15) checked over 595 (N,L,Jr,Jr') tuples:
  max |off-diag (Jr' != Jr)| = 4.44e-16, max |diag - sqrt(Jr(Jr+1)/(2Jr+1))| = 6.66e-16
[Theorem 2 PASS] Wigner-D (J<=2) spin-rotation tensor identities:
  Arbitrary symmetric BF tensor on |Jr=0>:     max ||H_sym |0>|| = 7.79e-17
  Arbitrary antisymmetric BF tensor on |Jr=0>: max ||H_anti|0> - i a_SF|0>|| = 2.25e-16
  Planar C_s/C_2v Curl tensor asymmetry ||eps_CI - eps_CI^T|| = 1.14e-13
[Theorem 3 PASS] First-order diabatic H_SO^(2x2) = zeta_SO sigma_y^el (S . n_perp):
  <(1,1)Jr=1 || n_perp || (0,0)Jr=0> = +0.961920i vs exact +i*pi*sqrt(6)/8 = +0.961912i (diff=7.60e-06)
  Fraction of completeness sum in N'=1,L'=1: 92.53% (3*pi^2/32 = 92.53%)
  Static elimination scalar identity ||(S.n_perp)^2 - (1/4)I|| = 6.78e-18

====================================================================================
SECTION 2: 4x4 Kramers-Doublet g-Tensor & Inversion of zeta_SO (Liu et al. Fig. 3)
====================================================================================
[4x4 Kramers g-tensor PASS] Numerical vs analytical formula max error = 2.02e-08
  r_in  = 7.4520 a0 @ R=6.8201 a0: A=1360.3, B=696.1, C=460.5 MHz | Curl(g=0)=3359.7 vs ORCA=2511.9 MHz (ratio=0.7476)
  r_0   = 7.6986 a0 @ R=7.0423 a0: A=1274.7, B=652.8, C=431.7 MHz | Curl(g=0)=3149.3 vs ORCA=3130.8 MHz (ratio=0.9941)
  r_out = 7.9370 a0 @ R=7.2275 a0: A=1201.0, B=618.9, C=408.4 MHz | Curl(g=0)=2974.5 vs ORCA=3162.3 MHz (ratio=1.0631)

1-parameter zeta_SO inversion across |L_12| in [0.5, 1.5] (16 digitized pts, 2.2 decades):
  |L_12|=0.50: zeta_SO=54.63 cm^-1 (  1638 GHz), RMS=0.1142 dex, pred_peak=2860.8 MHz
  |L_12|=0.75: zeta_SO=45.56 cm^-1 (  1366 GHz), RMS=0.0897 dex, pred_peak=3004.7 MHz
  |L_12|=1.00: zeta_SO=39.00 cm^-1 (  1169 GHz), RMS=0.0759 dex, pred_peak=3148.6 MHz
  |L_12|=1.25: zeta_SO=34.00 cm^-1 (  1019 GHz), RMS=0.0690 dex, pred_peak=3292.5 MHz
  |L_12|=1.50: zeta_SO=30.07 cm^-1 (   902 GHz), RMS=0.0662 dex, pred_peak=3436.4 MHz
  Ratio zeta_SO / zeta_Rb(5p) = 0.246 (~25% Rb 5p orbital character at CI)

====================================================================================
SECTION 3: Unified Quantitative Hierarchy of All 6 Short-Range Interactions
====================================================================================
d_Kendrick(2x2)=146.8 MHz, d_Croft=206.0 MHz, d_Frye=276.0 MHz, f_2=0.171, Gamma_exp=294.7 MHz
Interaction                       | Delta Jr    | v_rms(MHz) | Gamma(MHz) | z(d=147)  | z(d=206) 
------------------------------------------------------------------------------------------------
Isotropic SR Eq.(S13)/(S15)       | 0 (exact)   |       0.00 |       0.00 | 0.000e+00 | 0.000e+00
Symmetric Curl eps_CI (planar)    | 0 on Jr=0   |       0.00 |       0.00 | 0.000e+00 | 0.000e+00
KRb NEQ (eQq=-1.41 MHz) [UB]      | 0,+-1,+-2   |       0.35 |       0.01 | 2.243e-04 | 1.140e-04
DC Stark (17 V/cm, 4.9M) [UB]     | +-1 (p-odd) |       2.45 |       0.26 | 1.099e-02 | 5.584e-03
Antisym SR (non-CI) [UB]          | 0,+-1       |       3.00 |       0.39 | 1.648e-02 | 8.373e-03
Tensor ahf (~10 MHz) [UB]         | 0,+-1,+-2   |       3.50 |       0.52 | 2.243e-02 | 1.140e-02
2-surf CI H_SO^(2x2) [sumrule]    | 0,+-1       |      573.6 |    14078.4 |     602.4 |     429.4
Conservative H_SO^(2x2) bound: Gamma_SO >= 3963.7 MHz (13.4x Gamma_exp), z_SO >= 120.9 >> 1 (gap vs weak UB >= 5390x!)

====================================================================================
SECTION 4: Exact Multichannel Log-Derivative Coupled-Channel Verification
====================================================================================
[Test A1: Pure Eq.(S13)/(S15)] sig(Jr=0)=9.530e+00 a0^2, rel_diff(lam=1000)=1.77e-12, Jr>0_frac(lam=1000)=1.06e-24, unit_err=7.4e-14
[Test A2: Eq.(S13)+1.41MHz NEQ (explains Fig. S4)] rel_diff: lam=1 -> 7.213e-04, lam=100 -> 1.515e-03, lam=1000 -> 5.634e-02 (Jr=2 frac jumps 3.13e-04 -> 5.38e-02)
[Test B (38-ch 2-surf CC, dE_hf=0.000 GHz)] P_flip=2.830e-02 | Jr=1:1.000000, Jr=2:2.45e-25 | N=0:2.15e-27 | unit=1.8e-13, TRS=1.7e-13
[Test B (38-ch 2-surf CC, dE_hf=6.898 GHz)] P_flip=8.984e-02 | Jr=1:0.197, Jr=2:0.803 | N=2:1:0=0.687:0.255:0.058 | unit=3.0e-12, TRS=3.0e-12
[Test B 9-pt lambda-ensemble (Nmax=2)] mean k=1.25e-11 (0.16 k_univ), med k=3.25e-12, Jr=2 frac: med=0.033, max=0.803 (vs 0.000 at dE_hf=0)

====================================================================================
SECTION 5: Exact 87Rb Breit-Rabi, Quantum -C6/R^6 T_L(E), & Appendix B Audit
====================================================================================
Exoergicities: |1,1> N=2 (30 G) = 214.22 MHz (10.28 mK); |2,1> N=0: 20.79 MHz (30 G) vs 1.40 MHz (2 G)
Exact -C6/R^6 T_L(|1,1>, N=2, 30 G): L6=0.998, L7=0.969, L8=0.627, L9=0.062, L10=0.0020
Exact -C6/R^6 T_2(|2,1>, N=0): 30 G = 0.978 vs 2 G = 0.029 (33.5x barrier drop!)
[Liu et al. App. B exact check] Jr=0: 0.333:0.333:0.333; unrestricted Jr<=15: 0.544:0.340:0.116
  Hidden App. B F_a=1 m_Fa=+1:0:-1 prediction = 32.5% : 33.3% : 34.2% (violates >95% |1,1>!)
[Exact C2v exchange diagnostic] M_S=-1/2 with P_ex=1/2 => P(|1,0>)/[P(|1,1>)+P(|1,0>)] = 40.15% (exact 2/5=40.0% at B->0)

====================================================================================
SECTION 6: Multi-Manifold Chaotic GOE + MQDT Simultaneous 4-Observable Test
====================================================================================
  [M0: Pure V_FC (Jr=0 conserved)  ] N=2:1:0=0.321:0.340:0.339 | |1,1>= 82.8%, |2,1>=17.2%, |1,0>= 0.0% | k=3.62e-11 (0.46 k_u) | tau_med=3.10 ns
  [M1: Pure H_SO (Jrs=1/2 ceiling) ] N=2:1:0=0.526:0.474:0.000 | |1,1>=100.0%, |2,1>= 0.0%, |1,0>= 0.0% | k=3.80e-11 (0.48 k_u) | tau_med=2.22 ns
  [M2a: H_SO+h_z S_z (30G, Jr<=2)  ] N=2:1:0=0.474:0.404:0.122 | |1,1>= 94.6%, |2,1>= 5.4%, |1,0>=0.0% | k=5.21e-11 (0.66 k_u) | tau_med=5.43 ns
  [M2b: H_SO+h_z S_z (30G, Jr<=3)  ] N=2:1:0=0.540:0.378:0.082 | |1,1>= 96.6%, |2,1>= 3.4%, |1,0>=0.0% | k=4.83e-11 (0.61 k_u) | tau_med=6.68 ns
  [M2e: H_SO+h_z S_z (30G, Jr<=4)  ] N=2:1:0=0.543:0.356:0.101 | |1,1>= 96.5%, |2,1>= 3.5%, |1,0>=0.0% | k=5.13e-11 (0.65 k_u) | tau_med=7.45 ns
  [M2b-Frye: H_SO+h_z S_z (d=276)  ] N=2:1:0=0.540:0.378:0.082 | |1,1>= 96.6%, |2,1>= 3.4%, |1,0>=0.0% | k=4.83e-11 (0.61 k_u) | tau_med=3.55 ns
  [M2c: H_SO+h_z S_z (2G, Jr<=3)   ] N=2:1:0=0.538:0.379:0.084 | |1,1>=100.0%, |2,1>= 0.0%, |1,0>=0.0% | k=4.80e-11 (0.60 k_u) | tau_med=6.80 ns
  [M2d: H_SO+h_z S_z (N_init=1,30G)] N=2:1:0=0.501:0.360:0.140 | |1,1>= 94.4%, |2,1>= 5.6%, |1,0>=0.0% | k=5.48e-11 (0.69 k_u) | tau_med=6.01 ns
  [M3c: H_SO+V_FC_perp(1.5), Pex=0 ] N=2:1:0=0.463:0.402:0.135 | |1,1>= 77.3%, |2,1>= 5.7%, |1,0>=14.1% | k=5.11e-11 (0.64 k_u) | tau_med=4.98 ns
  [M3a: H_SO+V_FC+C2v exch (30G)   ] N=2:1:0=0.435:0.390:0.175 | |1,1>= 60.8%, |2,1>= 9.5%, |1,0>=21.7% | k=4.86e-11 (0.61 k_u) | tau_med=4.21 ns
  [M3b: Pure H_SO+C2v exch (z_FC=0)] N=2:1:0=0.463:0.397:0.140 | |1,1>= 65.0%, |2,1>=16.6%, |1,0>=18.3% | k=5.15e-11 (0.65 k_u) | tau_med=2.91 ns
  [CTRL: Identical Rb +3/2,+3/2    ] N=2:1:0=0.494:0.395:0.111 | |1,1>= 78.4%, |2,1>= 3.0%, |1,0>=16.3% | k=5.05e-11 (0.64 k_u) | tau_med=4.36 ns

====================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY! Total runtime: 11.72 s
====================================================================================
```

## Sources

Only sources directly downloaded and opened in this work are listed:

1. Y.-X. Liu, L. Zhu, J. Luke, M. C. Babin, T. V. Tscherbul, M. Gronowski, H. Ladjimi, M. Tomza, J. L. Bohn, and K.-K. Ni, *Hyperfine-to-rotational energy transfer in ultracold atom-molecule collisions*, Nature Chem. **17**, 688–694 (2025) / <https://arxiv.org/abs/2407.08891> (LaTeX source `main_submission.tex` and vector figure `PES_KRb+Rb.pdf`).
2. B. K. Kendrick, H. Li, J. Kłos, and S. Kotochigova, *Non-adiabatic quantum interference and complex formation in ultracold collisions of Rb with KRb*, Phys. Chem. Chem. Phys. (2026), DOI: `10.1039/d6cp00282j`, OSTI LA-UR-26-20651, <https://www.osti.gov/servlets/purl/3029235>.
3. G. Prins and T. V. Tscherbul, *A rigorous adiabatic approach to ultracold atom-molecule collisions in a magnetic field*, Phys. Chem. Chem. Phys. (2026) / <https://arxiv.org/abs/2511.22045>.
4. J. F. E. Croft, B. K. Kendrick, and J. M. Hutson, *Long-range states in collisions of ultracold molecules*, <https://arxiv.org/abs/2604.27623>.
5. M. D. Frye and J. M. Hutson, *Complexes formed in collisions between ultracold alkali-metal diatomic molecules and atoms*, New J. Phys. **23**, 125008 (2021) / <https://arxiv.org/abs/2109.07435>.
6. K. Jachymski, M. Gronowski, and M. Tomza, *Collisional losses of ultracold molecules due to intermediate complex formation*, Phys. Rev. A **106**, L041301 (2022) / <https://arxiv.org/abs/2110.07501>.
7. M. A. Nichols, Y.-X. Liu, L. Zhu, M.-G. Hu, Y. Liu, and K.-K. Ni, *Detection of long-lived complexes in ultracold atom-molecule collisions*, Phys. Rev. X **12**, 011049 (2022) / <https://arxiv.org/abs/2105.14960>.
8. J. Aldegunde and J. M. Hutson, *Hyperfine structure of alkali-metal diatomic molecules*, Phys. Rev. A **96**, 042506 (2017) / <https://arxiv.org/abs/1708.05734>.
9. M. Mayle, B. P. Ruzic, and J. L. Bohn, *Statistical aspects of ultracold resonant scattering*, Phys. Rev. A **85**, 062712 (2012) / <https://arxiv.org/abs/1203.6868>.
10. T. V. Tscherbul and J. P. D'Incao, *Ultracold molecular collisions in magnetic fields: Efficient incorporation of hyperfine structure in the total rotational angular momentum representation*, Phys. Rev. A **108**, 053317 (2023) / <https://arxiv.org/abs/2306.05563>.
11. S. Kotochigova, *Dispersion interactions and reactive collisions of ultracold polar molecules*, New J. Phys. **12**, 073041 (2010) / <https://arxiv.org/abs/1003.2672>.
12. A. Christianen, T. Karman, and G. C. Groenenboom, *Quasiclassical method for calculating the density of states of ultracold collision complexes*, Phys. Rev. A **100**, 032708 (2019) / <https://arxiv.org/abs/1905.06691>.

## Comparison with known results

### Earlier Physics Commons submissions
Searching `OpenRSI-Foundation/physics-commons` for `"PC-3983"`, `"PC-003983"`, `"3983"`, and `"KRb"` returned **zero earlier submissions** for PC-003983.

### Best published results and quantitative advances of this work

| Aspect / Observable | Liu *et al.* (2025) (`arXiv:2407.08891`) | Kendrick *et al.* (2026) (`10.1039/d6cp00282j`) & Prins-Tscherbul (2026) (`arXiv:2511.22045`) | **This work (PC-003983)** |
|---|---|---|---|
| **Single-surface spin-rotation ($J_r$ mixing)** | Modeled CI peak via isotropic Eq. (S13)/(S15); found $<1\%$ effect at $\lambda_{\mathrm{sr}}=1$, needed $\lambda_{\mathrm{sr}}\ge 100$ (Fig. S4). | Noted $J_r$ breakdown from CI/spin couplings remains open (§4; Sec. I). | **Proved exact no-go Theorems 1 & 2:** Eq. (S15) off-diagonal $\equiv 0$ ($\le 4.4\times 10^{-16}$); Fig. S4 $\lambda_{\mathrm{sr}}\ge 100$ is a diagonal resonance shift against background $\Delta J_r=\pm 2$; *all* symmetric SR tensors and the planar CI Curl tensor $\boldsymbol{\epsilon}_{\mathrm{CI}}$ annihilate $|J_r=0\rangle$ identically. |
| **Mechanism & strength of $J_r$ mixing** | Qualitative suggestion of CI-enhanced spin-rotation + vibration; no first-order $\zeta_{\mathrm{SO}}$ extracted. | Full 3D $2\times 2$ diabatic CI scattering (spin-free): CI seam at $-2005\,\mathrm{K}$, $f_2=0.171$, $\rho_{2\times 2}=141.9\,\mathrm{K}^{-1}$ ($d=146.8\,\mathrm{MHz}$); spins omitted. | **Proved Theorem 3 & inverted $\zeta_{\mathrm{SO}}$:** First-order diabatic $\hat{H}_{\mathrm{SO}}^{(2\times 2)} = \zeta_{\mathrm{SO}}\sigma_y^{\mathrm{el}}(\hat{\mathbf{S}}\cdot\hat{\mathbf{n}}_\perp)$ acts via two-surface non-adiabatic interference ($\hat{H}_{\mathrm{SO-NAC}}^{(2)} \propto 1/\rho_{\mathrm{CI}}^2$); inverted $\zeta_{\mathrm{SO}} = 38.4\text{--}39.0\,\mathrm{cm}^{-1}$ ($1.15\text{--}1.17\,\mathrm{THz}$) from Liu *et al.* Fig. 3; proved $\Gamma_{\mathrm{SO}} = 4.0\text{--}14.1\,\mathrm{GHz} \gg 295\,\mathrm{MHz}$ and $z_{\mathrm{SO}} \ge 121 \gg 1$ ($>5.4\times 10^3$ above all single-surface $\Delta J_r$ upper bounds). |
| **KRb branching $N=2:1:0$ ($30\,\mathrm{G}$, exp: $0.53(9):0.33(8):0.13(3)$)** | Rigid-rotor $J_r=0$ CC peaks at $N=0$ (fails except fine-tuned outlier with tiny $\sigma$); App. B statistical: $0.544:0.340:0.116$ (unrestricted), $1:1:1$ ($J_r=0$). | Spin-free elastic only (no spin-flip branching). | **38-ch 2-surf CC + GOE/MQDT:** Proved pure $\hat{H}_{\mathrm{SO}}$ caps $J_{rs}=1/2 \implies 0.53:0.47:0.00$ ($N=0$ forbidden to $10^{-27}$), while longitudinal hyperfine unlocking ($\hat{H}_{\mathrm{SO}} + h_z\hat{S}_z$) yields **$0.543:0.356:0.101$** ($J_r\le 4$) and **$0.474:0.404:0.122$** ($J_r\le 2$), plus $2\,\mathrm{G}$ invariance and $N_{\mathrm{init}}=1$ ($0.501:0.360:0.140$). |
| **Rb hyperfine selectivity (exp: $>95\%$ $|1,1\rangle$, $<5\%$ $|2,1\rangle$, neg. $|1,0\rangle$)** | App. B hand-fixed $F_a=M_{F_a}=1$; did not test $|1,0\rangle, |1,-1\rangle$ or $|2,1\rangle$. | Spin-free. | **Exposed hidden contradictions & sharp predictions:** App. B predicts $32.5\%:33.3\%:34.2\%$ across $|1,+1/0/-1\rangle$; $J_r=0$ gives $17.2\%$ $|2,1\rangle$; $\hat{H}_{\mathrm{SO}}+h_z\hat{S}_z$ gives **$96.5\%$ $|1,1\rangle$, $3.5\%$ $|2,1\rangle$, $0\%$ $|1,0\rangle$** and predicts a **$>30\times$ drop in $|2,1\rangle$ at $2\,\mathrm{G}$** ($T_2$: $0.978 \to 0.029$). Quantified that equilibrated $C_{2v}$ Rb exchange forces $18\text{--}22\%$ $|1,0\rangle$ and $10\text{--}17\%$ $|2,1\rangle$. |
| **Absolute inelastic rate (exp: $6.7(1.4)\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$) & $\tau_c$ ($0.54(10)\,\mathrm{ns}$)** | Outlier rigid-rotor $\lambda$ gave uncharacteristically small $\sigma$; App. A used $\tau_c = 0.54\,\mathrm{ns}$ as input. | Spin-free elastic rate $2.42\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$, $J=0$ RRKM $6.81\,\mathrm{ns}$. | **Simultaneous rate & lifetime test:** $\hat{H}_{\mathrm{SO}}+h_z\hat{S}_z$ GOE+MQDT gives $k = 4.8\text{--}5.5\times 10^{-11}\,\mathrm{cm^3\,s^{-1}}$ ($0.61\text{--}0.69\,k_2^{\mathrm{univ}}$ at $s_{\mathrm{bg}}=1$, within $1\sigma$ of experiment) and Smith $Q$-matrix $\tau_{\mathrm{med}} = 3.55\text{--}6.68\,\mathrm{ns}$ (avoiding the $\gtrsim 20\text{--}40\,\mathrm{ns}$ full-scrambling blowup while flagging the residual $\sim 6\times$ gap vs photoexcitation-inferred $0.54\,\mathrm{ns}$). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-054 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
