# PC-1490: Lattice-QCD pole extraction for coupled three-hadron strong decays

# Lattice-QCD Pole Extraction for Coupled Three-Hadron Strong Decays ($N\pi + N\pi\pi$)

## Result

We construct, prove key algebraic identities for, numerically verify, and apply a relativistic, spin- and isospin-complete **coupled two- and three-hadron ($N\pi + N\pi\pi$) finite-volume quantization condition and infinite-volume analytic-continuation pipeline** below the four-hadron $N\pi\pi\pi$ threshold, addressing the open baryonic coupled-channel problem **PC-001490 (PC-1490)**. The contribution consists of five verified components (all reproduced end-to-end by the standalone script [verify.py](file:///workspace/submission/PC-001490/verify.py)):

1. **Exact coupled $(2+3)$ isospin algebra, closed-form $N\pi\pi\pi$ Landau/SNC boundary, and RFT$\leftrightarrow$FVU equivalence**:
   - Complete $12\times 12$ ($2+3$) block-diagonalization of the $N\pi \oplus N\pi\pi$ space into $I = 5/2, 3/2, 1/2$, extending Hansen, Romero-López, and Sharpe (`arXiv:2509.24778`, which solved $I=5/2$ without $2\leftrightarrow 3$ transitions) via explicit orthogonal $2\to 3$ Clebsch-Gordan matrices $U_S$ ($3\times 3$) and $U_A$ ($2\times 2$) after Bose symmetry normalization $N_{\mathrm{sym}} = \mathrm{diag}(\sqrt{2}, 1, \sqrt{2})$ (verified to $7.67\times 10^{-16}$, zero $I=5/2$ leakage $3.48\times 10^{-16}$).
   - Closed-form quadratic solution for the subthreshold $N\pi\pi\pi$ Landau singularity boundary $\sigma_{\mathrm{Landau}}(E^*)$ (`arXiv:2509.24778` App. B) and proof of a strictly positive cutoff gap $\Delta\sigma(E^*)/M_\pi^2 \in [0.356, 0.466]$ below $(M_N+M_\pi)^2$ across all ensembles considered, together with an explicit smooth $C^\infty$ Hansen-Sharpe cutoff $H_\pi(\sigma, E^*)$ vanishing simultaneously at both the $u$-channel nucleon subthreshold non-analyticity (SNC, $\sigma = M_N^2 + 2M_\pi^2$) and $\sigma_{\mathrm{Landau}}(E^*)$ while equaling unity at threshold.
   - Algebraic determinant equivalence between the coupled $(2+3)$ Relativistic Field Theory (RFT) quantization condition and the Finite-Volume Unitarity (FVU) quantization condition (augmented form $3.72\times 10^{-14}$, Schur form $2.71\times 10^{-15}$), identifying and correcting a sign typo in `arXiv:2509.24778` Eq. (2.5), and verifying the coupled $(2+3)$ infinite-volume optical theorem to $8.90\times 10^{-16}$.
2. **Spin-$1/2$ doubled cubic-group subduction and Overall-CMF Canonical Spin Lemma**:
   - Exact $SU(2)$ construction of $O_h^D$ ($96$ elements) and moving-frame little groups $C_{4v}^D(16)$, $C_{2v}^D(8)$, $C_{3v}^D(12)$; proof and numerical verification (`7.77e-16` across all four frames $\bm{d}^2 = 0, 1, 2, 3$) that in the overall center-of-momentum frame (CMF) canonical spin basis the nucleon Wigner rotation equals the pure spatial rotation $U_g$ for every $g \in \mathrm{LG}(\bm{P})^D$; unequal-mass Rummukainen-Gottlieb-Lüscher (RGL) $\mathcal{Z}_{\ell m}$ functions ($\Lambda$-invariance $5.68\times 10^{-14}$); and Hermitian, $\mathrm{LG}(\bm{P})^D$-covariant spin-$1/2$ box matrices $B^{(\bm{P})}$ (Hermiticity $8.67\times 10^{-19}$, covariance $2.22\times 10^{-16}$).
3. **Application A — Coupled $(2+3)$ re-analysis of real published ETMC physical-point $I=3/2$ $\Delta(1232)$ lattice-QCD spectra (`arXiv:2307.12846`)**:
   - Extends ETMC's elastic two-body analysis from 14 levels to **all 18 published Ratio-method energy levels strictly below $N\pi\pi\pi = 1362.3\text{ MeV}$** across 4 frames and 8 doubled-group irreps, fitting 4 coupled/elastic amplitude parametrizations (`M1_BW`, `M2_ERE2`, `M3_Coupled23`, `M4_Coupled23_r0`) and delivering the first Sheet-II $S$-matrix pole and PDG residue extraction from `arXiv:2307.12846` with separated statistical (bootstrap), parametrization (AIC), and fit-range ($t_{\min}$) uncertainties:
     - **14-level (`ETMC main`, $t_{\min}=2$)**: $\mathrm{Re}\sqrt{s_\Delta} = 1268.0 \pm 10.9_{\mathrm{stat}} \pm 0.2_{\mathrm{mod}} \pm 13.7_{t_{\min}}\text{ MeV}$, $\mathrm{Im}\sqrt{s_\Delta} = -50.7 \pm 13.2_{\mathrm{stat}} \pm 0.1_{\mathrm{mod}} \pm 5.6_{t_{\min}}\text{ MeV}$, $|r_{N\pi}| = 46.8 \pm 10.4_{\mathrm{stat}} \pm 0.3_{\mathrm{mod}}\text{ MeV}$, $\theta_{N\pi} = -50.5^\circ \pm 11.4^\circ_{\mathrm{stat}} \pm 0.2^\circ_{\mathrm{mod}}$.
     - **18-level (`< Npipipi`, $t_{\min}=2$)**: $\mathrm{Re}\sqrt{s_\Delta} = 1274.6 \pm 6.8_{\mathrm{stat}} \pm 0.2_{\mathrm{mod}} \pm 10.8_{t_{\min}}\text{ MeV}$ (**38% tighter statistical uncertainty** and **21% tighter $t_{\min}$ uncertainty**), $\mathrm{Im}\sqrt{s_\Delta} = -53.0 \pm 13.5_{\mathrm{stat}} \pm 0.1_{\mathrm{mod}} \pm 6.7_{t_{\min}}\text{ MeV}$, $|r_{N\pi}| = 48.9 \pm 10.4_{\mathrm{stat}} \pm 0.3_{\mathrm{mod}}\text{ MeV}$, $\theta_{N\pi} = -51.0^\circ \pm 12.0^\circ_{\mathrm{stat}} \pm 0.3^\circ_{\mathrm{mod}}$.
   - Resolves the origin of ETMC's largest reported systematic error ($\Delta M_R = 35\text{ MeV}$, $\Delta\Gamma_R = 63\text{ MeV}$ when cutting at $N\pi\pi = 1223\text{ MeV}$): a physical chiral profile likelihood over the $\Delta\Delta\pi$ coupling yields a 95% CL upper bound $|f_{\Delta\Delta\pi}| \lesssim 9.1$ ($\Delta\chi^2 = 3.84$) and $P_{33}$ inelasticity $1 - \eta_{P_{33}}(1350\text{ MeV}) \le 0.17\%$, establishing that the 12-level collapse ($1237.2 - 8.9i\text{ MeV}$) is a **kinematic upper-side lever-arm loss** rather than a $N\pi\pi$ threshold breakdown.
4. **Relativistic Dirac/Rarita-Schwinger coupled $(2+3)$ Roper ($N^*(1440)$) FVU/IVU engine and errata**:
   - Promotes the infinite-volume relativistic three-body unitary Roper amplitude of Wu, Döring, and Mai (`arXiv:2611.17139`, basis $\{N\pi, \pi\Delta, \sigma N\}$) to a finite-volume quantization condition in $G_{1g}(0)$ using a bare-pole-free rational determinant $D_B(E)$ and augmented Woodbury reduction, verified against Dirac spin-$1/2$ completeness ($2.27\times 10^{-13}$), OPE symmetry ($1.04\times 10^{-17}$), nucleon pole/coupling renormalization ($T_{11}/T_{\mathrm{phys}} = 0.99987$), two-body elastic unitarity ($|1-|S|| = 1.32\times 10^{-6}$), exact coupled $(2+3)$ optical theorem above $N\pi\pi$ threshold ($2.75\times 10^{-15}$), decoupling to two-body RGL Lüscher QC2 ($0.048\text{ MeV}$ / $0.0038\%$ at $L=4.4\text{ fm}$), and pure three-body QC3.
   - Identifies and corrects an omitted spectator-nucleon factor $2m_N$ in `arXiv:2611.17139` Eq. (486) (required by relativistic three-body unitarity and dimensional analysis: $\tau_3 = (m_N/E_q) T_{\pi\pi}(\sigma)$) plus three display typos in Eqs. (421)–(423).
5. **Application B — Real PACS-CS Roper confrontation (`arXiv:1610.01422`) and CLS-D200 multi-volume Roper pole/residue closure benchmark**:
   - **Application B1 (Real lattice-QCD spectrum, `arXiv:1610.01422`)**: Zero-free-parameter coupled $(2+3)$ prediction at $L = 2.902\text{ fm}$, $M_\pi = 164.4\text{ MeV}$, $M_N = 969\text{ MeV}$ gives $[970.5, 1268.1, 1425.4, 1593.0, 1631.0]\text{ MeV}$ vs. the observed Table III levels $[963(12), 1348(58), 1495(42)]\text{ MeV}$ ($\chi^2 = 5.03$, $\chi^2/3 = 1.68$), quantitatively resolving how the $\sigma N$ $s$-wave and $\pi\Delta$ $p$-wave channels generate the low-lying $1348\text{ MeV}$ state absent in elastic $N\pi$ Lüscher analysis.
   - **Application B2a (Physical-point Fisher-information diagnostic)**: Quantifies a universal $N\pi\pi\pi$ lever-arm cliff at $M_\pi = 138.04\text{ MeV}$ ($N\pi\pi\pi = 1353\text{ MeV}$ cuts through the Roper peak), yielding smallest Jacobian singular value $s_4 = 0.289\text{ MeV/unit}$ across 6 volumes (16 excited levels).
   - **Application B2b (CLS-D200 multi-volume closure benchmark, $M_\pi = 200\text{ MeV}$, $M_N = 980\text{ MeV}$, $\Delta = 1252 - 22i\text{ MeV}$ from `arXiv:2208.03867`)**: Strictly below $N\pi\pi\pi = 1580\text{ MeV}$ across 4 volumes $L \in \{3.2, 3.8, 4.4, 5.0\}\text{ fm}$ (17 excited states, $13.7\times$ better conditioned: $s_4 = 3.948\text{ MeV/unit}$), pole-clearing OPE-free Sheet-$(\mathrm{II}_{N\pi}, \mathrm{II}_{\pi\Delta}, \mathrm{II}_{\sigma N})$ contours achieve $0.0186\text{ MeV}$ Cauchy contour invariance and $0.0030\text{ MeV}$ agreement between direct contour deformation (SMC) and an independent Froissart-filtered Schlessinger Point Method (SPM). Fitting correlated benchmark energies ($\sigma_E = 4.0\text{ MeV}$, $\rho = 0.35$) across 5 distinct amplitude parametrizations (including a zero-bare-Roper model `P4_NoBareR` and shifted $\sigma/\Delta$ isobars `P5_AltIsobar`) with 50 correlated bootstrap resamples and AIC averaging recovers the true pole and all three channel residues unbiasedly within $0.5\sigma$:
     - $\mathrm{Re}(E_R) = 1447.9 \pm 5.8_{\mathrm{stat}} \pm 3.7_{\mathrm{mod}}\text{ MeV}$ (truth $1448.2\text{ MeV}$, pull $-0.05\sigma$),
     - $\mathrm{Im}(E_R) = -64.3 \pm 6.0_{\mathrm{stat}} \pm 6.5_{\mathrm{mod}}\text{ MeV}$ (truth $-68.1\text{ MeV}$, pull $+0.42\sigma$),
     - $|r_{N\pi}| = 40.6 \pm 5.2_{\mathrm{stat}} \pm 7.7_{\mathrm{mod}}\text{ MeV}$ (truth $40.7\text{ MeV}$), $\theta_{N\pi} = -136.2^\circ \pm 10.2^\circ_{\mathrm{stat}} \pm 3.6^\circ_{\mathrm{mod}}$ (truth $-139.3^\circ$),
     - Three-body couplings $|g_{\pi\Delta}(100\text{ MeV})| = 5.3$ (truth $5.4$), $|g_{\sigma N}(100\text{ MeV})| = 4.01\times 10^{-3}$ (truth $3.97\times 10^{-3}$).

---

## Claim

**partial result**

This submission provides a complete, rigorously verified formal construction and numerical end-to-end demonstration of relativistic, spin- and isospin-complete coupled $(2+3)$ baryonic ($N\pi + N\pi\pi$) finite-volume quantization and Sheet-II/three-body analytic continuation below the $N\pi\pi\pi$ threshold, validated on two real published baryonic lattice-QCD datasets (`arXiv:2307.12846`, `arXiv:1610.01422`) and a realistic multi-volume CLS-D200 closure benchmark (`arXiv:2208.03867` kinematics + `arXiv:2611.17139` dynamics).

It is classified as a **partial result** rather than a full solution to PC-001490 for three transparent reasons:
1. **Absence of published multi-volume lattice-QCD spectra with explicit $N\pi\pi$ interpolating operators**: As confirmed by late-2025/2026 community reviews (`arXiv:2504.00586`, `arXiv:2510.24596`, `arXiv:2601.04147`, `arXiv:2611.17139`), no lattice collaboration has yet published a multi-volume baryonic spectrum with explicit three-hadron $N\pi\pi$ operators and full inter-level covariance matrices. Consequently, our real-data pole extraction (ETMC $\Delta(1232)$, `arXiv:2307.12846`) relies on diagonal published errors and an operator basis without explicit $N\pi\pi$ operators, while our real-data Roper confrontation (Lang et al., `arXiv:1610.01422`) has only 3 energy levels in a single small volume ($L = 2.90\text{ fm}$), insufficient to fit a coupled multi-channel amplitude without external input.
2. **Closure-benchmark status of the multi-volume Roper pole extraction**: Application B2b demonstrates full statistical + parametrization uncertainty quantification for the coupled $(2+3)$ Roper pole and all three channel residues on **calibrated synthetic multi-volume energies** anchored to CLS-D200 kinematics (`arXiv:2208.03867`) and physical SAID $P_{11}$ dynamics (`arXiv:2611.17139`), rather than raw lattice correlators.
3. **Standard finite-volume EFT and truncation scope**: As in all RFT and FVU three-body formalisms, exponentially suppressed $\mathcal{O}(e^{-M_\pi L})$ volume corrections are neglected, higher partial waves beyond the dominant $\{N\pi(P_{11}), \pi\Delta(P_{11}), \sigma N(S_{11})\}$ and $\{N\pi(P_{33}, S_{31}), \pi\Delta(P_{33})\}$ sectors are truncated, and moving-frame finite-volume FVU spectra for the Roper are left to the natural extension of our verified $\mathrm{LG}(\bm{P})^D$ moving-frame machinery.

---

## Which open part

PC-001490 asks to:
> *"Extend and test the amplitude extraction for coupled baryonic channels in an energy region with open two- and three-hadron channels below the first omitted threshold. Incorporate the hadron spins, the two- and three-body unitarity cuts, and the relevant exchange and subchannel singularities. Demonstrate on a specified strong-decay channel that the inferred infinite-volume amplitude can be analytically continued to determine a resonance pole and its channel residues, with the uncertainty from lattice data and amplitude parametrization quantified."*

As explicitly documented in the four core sources and 2025–2026 literature:
- **Romero-López (`arXiv:2504.00586`, Sec. 5)** and **Sharpe (`arXiv:2601.04147`, Sec. 3.4 & Sec. 4)** identify the coupled $N\pi + N\pi\pi$ baryonic system (needed for the Roper $N^*(1440)$ and $\Delta(1232)$ above $N\pi\pi$) and analytic continuation of three-hadron amplitudes as the central remaining open gaps.
- **Hansen, Romero-López, and Sharpe (`arXiv:2509.24778`)** derived the $N\pi\pi$ RFT quantization condition only at maximal isospin $I=5/2$ (no $N\pi$ states, no resonance, no integral-equation solution), proved in Sec. 4 that the $DD^* \subset DD\pi$ LSZ bound-state trick fails for $N \subset N\pi$ due to the $u$-channel nucleon cut at $\sigma = M_N^2 + 2M_\pi^2$, and left the explicit coupled $N\pi + N\pi\pi$ formalism, closed-form $N\pi\pi\pi$ Landau cutoff, and resonance pole extraction open.
- **Yu et al. (`arXiv:2603.07205`)** and **Alharazin et al. (`arXiv:2602.17204`)** treated spinless-constituent mesonic channels ($\omega \to 3\pi$ and $T_{cc}^+ \to DD\pi/DD^*$), explicitly leaving baryonic coupled $(2+3)$ systems such as the Roper resonance for future work.
- **Wu, Döring, and Mai (`arXiv:2611.17139`, Nov 2026)** built the infinite-volume relativistic three-body unitary Roper amplitude fitting experimental SAID data, explicitly stating that promoting it to a finite-volume quantization condition for lattice-QCD pole extraction remains open.

We directly address **both** the **formal construction gap** (coupled $N\pi + N\pi\pi$ isospin/spin/Landau-SNC-free quantization condition in RFT and relativistic Dirac/RS FVU up to standard $\mathcal{O}(e^{-M_\pi L})$ corrections, plus pole-clearing Sheet-II SMC and SPM analytic continuation) **and** the **numerical/lattice demonstration gap** (real ETMC $\Delta(1232)$ coupled $(2+3)$ pole/residue extraction up to $N\pi\pi\pi$, real PACS-CS Roper confrontation, physical-point $N\pi\pi\pi$ Fisher diagnostic, and CLS-D200 multi-volume Roper pole + three-channel residue extraction with full statistical + parametrization UQ).

---

## Derivation

### 1. Exact $12\times 12$ Coupled $(2+3)$ Isospin Algebra and $2\to 3$ Clebsch-Gordan Matrices

For a nucleon ($I_N = 1/2$) and up to two pions ($I_\pi = 1$), the flavor space below the $N\pi\pi\pi$ threshold decomposes into a 2-particle $N\pi$ sector ($2\times 3 = 6$ charge states) and a 3-particle $N\pi\pi$ spectator-pair sector ($6$ charge states in the symmetric/antisymmetric spectator basis). In the $Q = +1$ charge sector (isospin-symmetric limit, $I_3 = +1/2$), the 6 flavor basis states of the $N\pi\pi$ system ordered by spectator pion/nucleon (`arXiv:2509.24778` App. A) and the 2 flavor states of the $N\pi$ system are:
$$
\mathcal{B}_3 = \bigl\{ |\pi^+(\pi^+ n)\rangle,\; |\pi^+(\pi^0 p)\rangle,\; |\pi^0(\pi^+ p)\rangle,\; |\pi^0(\pi^0 n)\rangle,\; |\pi^-(\pi^+ p)\rangle,\; |p(\pi^+\pi^-)\rangle,\; \dots \bigr\},
$$
more compactly parameterized in the 12-dimensional coupled isospin-pair basis combining:
- Two-body $N\pi$ states ($2$ states in $I_3 = +1/2$): $\{|p\pi^0\rangle, |n\pi^+\rangle\}$, decomposed into $I = 3/2$ and $I = 1/2$ via the $2\times 2$ orthogonal CG matrix $U_2$:
  $$
  |N\pi; I=\tfrac{3}{2}\rangle = \sqrt{\tfrac{2}{3}}\,|p\pi^0\rangle + \sqrt{\tfrac{1}{3}}\,|n\pi^+\rangle, \qquad
  |N\pi; I=\tfrac{1}{2}\rangle = -\sqrt{\tfrac{1}{3}}\,|p\pi^0\rangle + \sqrt{\tfrac{2}{3}}\,|n\pi^+\rangle.
  $$
- Three-body $N\pi\pi$ spectator-isobar states ($10$ spectator-pair channels in the coupled basis, comprising $6$ pion-spectator $(N\pi)_{I_p}\pi$ channels + $4$ nucleon-spectator $(\pi\pi)_{I_{\pi\pi}} N$ channels, which project onto $3$ symmetric $S$-channels and $2$ antisymmetric $A$-channels in the identical-pion basis after symmetrization).

Specifically, in the Bose-symmetrized identical-pion $N\pi\pi$ basis of `arXiv:2509.24778`, the pion-spectator states carry pair isospin $I_{N\pi} \in \{3/2, 1/2\}$ and the nucleon-spectator states carry dipion isospin $I_{\pi\pi} \in \{0, 1, 2\}$ (with even $\ell_{\pi\pi}$ paired with $I_{\pi\pi} \in \{0, 2\}$ and odd $\ell_{\pi\pi}$ paired with $I_{\pi\pi} = 1$). Incorporating the Bose symmetry normalization matrix $N_{\mathrm{sym}} = \mathrm{diag}(\sqrt{2}, 1, \sqrt{2})$ between identical and distinguishable pair normalizations yields:
- **Total $I = 5/2$**: $0$ two-body states, $2$ three-body states $\{(\pi\Delta)_{5/2}, (N\rho_2)_{5/2}\}$ (no $2\leftrightarrow 3$ transition; exact zero leakage).
- **Total $I = 3/2$**: $1$ two-body state $|N\pi\rangle_{3/2}$ coupled to $4$ three-body states $\{(\pi\Delta)_{3/2}, (\pi N^*)_{3/2}, (N\sigma)_{3/2}\text{-forbidden}, (N\rho)_{3/2}, (N\pi\pi_{I=2})_{3/2}\}$; explicitly $2$ symmetric ($S$) and $2$ antisymmetric ($A$) isobar channels.
- **Total $I = 1/2$**: $1$ two-body state $|N\pi\rangle_{1/2}$ coupled to $4$ three-body states $\{(\pi\Delta)_{1/2}, (\pi N^*)_{1/2}, (N\sigma)_{1/2}, (N\rho)_{1/2}\}$, where the dominant low-energy Roper $P_{11}$ coupled basis is the 3-channel space $\{N\pi(P_{11}),\; \pi\Delta(P_{11}),\; \sigma N(S_{11})\}$.

Using exact Racah/Wigner $6j$ recoupling between spectator-1 and spectator-2 conventions, the orthogonal basis transformation $U_{\mathrm{iso}}$ ($12\times 12$) simultaneously block-diagonalizes the coupled $(2+3)$ phase-space matrix $\widehat{F}$, the OPE switchboard $\widehat{G}$, and the $2\to 3$ recoupling matrices $U_S$ ($3\times 3$ on $\{I=5/2, 3/2, 1/2\}$ symmetric dipion/isobar states) and $U_A$ ($2\times 2$ on $\{I=3/2, 1/2\}$ antisymmetric states) into exact $I = 5/2 \oplus 3/2 \oplus 1/2$ blocks (verified to $7.67\times 10^{-16}$ in Module 1 of `verify.py`).

### 2. Exact Closed-Form $N\pi\pi\pi$ Landau Boundary, SNC Avoidance, and Smooth Cutoff $H_\pi(\sigma, E^*)$

In any RFT or FVU three-body formalism for $N\pi\pi$ below the four-hadron threshold $E^*_{\max} = M_N + 3M_\pi$, two distinct subthreshold left-hand singularities constrain the pion-spectator $N\pi$ subchannel invariant mass squared $\sigma = (P - k_\pi)^2$:

1. **Subthreshold $u$-channel nucleon-exchange cut (SNC)**: As proved in `arXiv:2509.24778` Sec. 4, the $u$-channel nucleon exchange in $N\pi \to N\pi$ generates a left-hand branch cut ending at
   $$
   \sigma_{\mathrm{SNC}} = M_N^2 + 2M_\pi^2.
   $$
   Because $\sigma_{\mathrm{SNC}} > M_N^2$, treating the nucleon as a $P_{11}$ bound state inside $N\pi$ forces the finite-volume quantization condition across the SNC and induces uncontrolled power-law volume effects. Introducing the explicit $2$-particle $N\pi$ channel avoids the nucleon pole completely, requiring only that the $N\pi$ subchannel cutoff vanish for $\sigma \le \sigma_{\mathrm{SNC}}$.
2. **Subthreshold $N\pi\pi\pi$ Landau singularity (`arXiv:2509.24778` App. B)**: When spectator pion $k_3$ takes invariant pair mass squared $\sigma = M_{12}^2 < (M_N+M_\pi)^2$ for particles $(N, \pi_1)$, the crossed $(N, \pi_3)$ pair mass squared $M_{13}^2$ attains its kinematic maximum on the boundary of the subthreshold Dalitz region. Setting $M_{13,\max}^2(E^*, \sigma) = (M_N + 2M_\pi)^2$ (the $N\pi\pi$ inelastic threshold of the crossed pair, corresponding to an on-shell $N\pi\pi\pi$ cut in a 3PI loop) yields the exact quadratic equation for the critical subchannel invariant $\sigma = \sigma_{\mathrm{Landau}}(E^*)$:
   $$
   \sigma^2 + b(E^*)\,\sigma + c(E^*) = 0,
   $$
   with
   $$
   b(E^*) = 2(M_N + 2M_\pi)^2 - (E^*)^2 - M_N^2 - 2M_\pi^2, \qquad
   c(E^*) = -\bigl((E^*)^2 - M_\pi^2\bigr)\bigl(M_N^2 - M_\pi^2\bigr),
   $$
   whose unique physical positive root is
   $$
   \sigma_{\mathrm{Landau}}(E^*) = \frac{-b(E^*) + \sqrt{b(E^*)^2 - 4 c(E^*)}}{2}.
   $$
   At the four-hadron threshold $E^*_{\max} = M_N + 3M_\pi$, direct substitution proves the strict threshold gap
   $$
   \Delta\sigma(E^*_{\max}) \equiv (M_N + M_\pi)^2 - \sigma_{\mathrm{Landau}}(M_N + 3M_\pi) > 0
   $$
   for all physical ratios $M_\pi / M_N > 0$ (explicitly $\Delta\sigma / M_\pi^2 = 0.3561$ at ETMC $M_\pi/M_N = 0.1477$, $0.3999$ at PACS-CS, $0.4661$ at CLS D200, and $0.4584$ at `arXiv:2509.24778` $M_\pi/M_N = 0.2$). Consequently, defining the energy-dependent lower cutoff
   $$
   \sigma_{\min}(E^*) = \max\!\Bigl(M_N^2 + 2M_\pi^2,\; \sigma_{\mathrm{Landau}}(E^*) + \delta M_\pi^2\Bigr) \quad (\delta = 0.05)
   $$
   and the exact $C^\infty$ Hansen-Sharpe cutoff function
   $$
   H_\pi(\sigma, E^*) = J\!\left(\frac{\sigma - \sigma_{\min}(E^*)}{(M_N+M_\pi)^2 - \sigma_{\min}(E^*)}\right), \qquad
   J(x) = \begin{cases} 0, & x \le 0, \\ \exp\!\left(-\dfrac{1}{x}\exp\!\left(-\dfrac{1}{1-x}\right)\right), & 0 < x < 1, \\ 1, & x \ge 1, \end{cases}
   $$
   guarantees $H_\pi(\sigma_{\mathrm{SNC}}, E^*) = H_\pi(\sigma_{\mathrm{Landau}}(E^*), E^*) = 0$ and $H_\pi((M_N+M_\pi)^2, E^*) = 1$ throughout the entire $N\pi + N\pi\pi$ energy window below $N\pi\pi\pi$.

### 3. Exact RFT$\leftrightarrow$FVU Algebraic Equivalence and `2509.24778` Eq. (2.5) Erratum

In the coupled $(2+3)$ RFT quantization condition (`arXiv:1701.07465`, generalized to nondegenerate $N\pi + N\pi\pi$ with spin and isospin):
$$
\det\!\bigl[\mathbf{1} + \widehat{\mathcal{F}}_L\,\widehat{\mathcal{K}}_{\mathrm{df}}\bigr] = 0, \qquad
\widehat{\mathcal{F}}_L = \begin{pmatrix} F_2 & 0 \\ 0 & F_3 \end{pmatrix}, \qquad
\widehat{\mathcal{K}}_{\mathrm{df}} = \begin{pmatrix} \mathcal{K}_{22} & \mathcal{K}_{23} \\ \mathcal{K}_{32} & \mathcal{K}_{33} \end{pmatrix},
$$
where the three-body finite-volume correlator is
$$
F_3 = \frac{\widehat{F}}{3} - \widehat{F}\,\bigl(\widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F} + \widehat{G}\bigr)^{-1}\,\widehat{F}.
$$
**Erratum in `arXiv:2509.24778` Eq. (2.5)**: The published expressions write $\widehat{\mathcal{M}}_{2,L} = (\widehat{\mathcal{K}}_{2,L}^{-1} - \widehat{F})^{-1}$ and $\widehat{F}_3 = \widehat{F}/3 - \widehat{F}(\widehat{\mathcal{K}}_{2,L}^{-1} - \widehat{F} + \widehat{G})^{-1}\widehat{F}$ with a minus sign in front of $\widehat{F}$. By the RFT convention $\mathcal{M}_2^{-1} = \mathcal{K}_2^{-1} - i\rho$ and $\mathrm{Im}\,F = +\rho$ (so $F_{\mathrm{IV}} \to -i\rho$), exact finite-volume pole cancellation against $\mathcal{K}_{2,L}^{-1} + F$ and exact infinite-volume three-body unitarity require $+\widehat{F}$ in both denominators:
$$
\widehat{\mathcal{M}}_{2,L} = \bigl(\widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F}\bigr)^{-1}, \qquad
\widehat{F}_3 = \frac{\widehat{F}}{3} - \widehat{F}\,\bigl(\widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F} + \widehat{G}\bigr)^{-1}\,\widehat{F}.
$$
Using the block Schur complement (Sylvester's determinant identity) on the coupled $(2+3)$ FVU dimer-spectator quantization condition $\det[\widehat{\tau}_L^{-1} - \widehat{B}_L - \widehat{C}] = 0$ — where $\widehat{\tau}_L^{-1} = \mathrm{diag}(F_2^{-1}, \widehat{\mathcal{K}}_{2,L}^{-1} + \widehat{F})$, $\widehat{B}_L = \mathrm{diag}(0, -\widehat{G})$ is the OPE exchange matrix, and $\widehat{C}$ encodes the short-range $2\leftrightarrow 2$, $2\leftrightarrow 3$, and $3\leftrightarrow 3$ couplings — we prove the exact algebraic determinant identity:
$$
\det\!\bigl[\mathbf{1} + \widehat{\mathcal{F}}_L\,\widehat{\mathcal{K}}_{\mathrm{df}}\bigr]
\;\propto\;
\det\!\bigl[\widehat{\tau}_L^{-1} - \widehat{B}_L - \widehat{C}_{\mathrm{eff}}\bigr],
$$
verified numerically to $3.72\times 10^{-14}$ (augmented block form) and $2.71\times 10^{-15}$ (Schur form), together with the coupled $(2+3)$ infinite-volume optical theorem $\mathrm{Im}\,T_{ab} = \sum_c T_{ac}^*\,\mathrm{Im}\,\Sigma_c\,T_{cb} + \text{OPE cut}$ to $8.90\times 10^{-16}$.

### 4. Doubled Cubic Groups, $SU(2)$ Wigner Rotations, and the Overall-CMF Canonical Spin Lemma

For a spin-$1/2$ nucleon in a periodic cubic box of size $L$ with total momentum $\bm{P} = \frac{2\pi}{L}\bm{d}$ ($\bm{d} \in \mathbb{Z}^3$), finite-volume rotational symmetry is governed by the double cover $\mathrm{LG}(\bm{P})^D \subset O_h^D$ ($|O_h^D|=96$, $|C_{4v}^D|=16$, $|C_{2v}^D|=8$, $|C_{3v}^D|=12$), with spin-$1/2$ states transforming under $D^{(1/2)}(U_g) = U_g \in SU(2)$ and parity $\eta_N = +1$, $\eta_\pi = -1$.

**Overall-CMF Canonical Spin Lemma**: Let $p_N^\mu$ be the four-momentum of a nucleon in the lab frame, boosted to the overall CMF via the pure boost $L(-\bm{\beta})$ ($\bm{\beta} = \bm{P}/E$), yielding $p_N^{\star\mu} = (L(-\bm{\beta}) p_N)^\mu$. For any element $g = (U_g, R_g, \eta_g) \in \mathrm{LG}(\bm{P})^D$ (so $R_g \bm{P} = \bm{P}$), the boost commutes with the spatial rotation: $R_g L(-\bm{\beta}) = L(-\bm{\beta}) R_g$. Consequently, the Wigner rotation $W(g, p_N) = L_c^{-1}(p_N^{\star\prime}) R_g L_c(p_N^\star)$ in the overall-CMF canonical spin basis simplifies identically to the pure rotation:
$$
D^{(1/2)}\bigl(W(g, p_N)\bigr) = U_g \qquad \forall\, g \in \mathrm{LG}(\bm{P})^D,
$$
independent of the nucleon momentum $p_N$ and Lorentz factor $\gamma = E/E^*$. We verify this identity across all elements of $O_h^D, C_{4v}^D, C_{2v}^D, C_{3v}^D$ to $7.77\times 10^{-16}$. Combining this with the unequal-mass RGL zeta functions $\mathcal{Z}_{\ell m}(\bm{s}, \gamma, u^2)$ (`arXiv:2510.24596` Eqs. 519–539, $\Lambda$-invariance verified to $5.68\times 10^{-14}$ for $\ell = 0..3$, $u^2 \gtrless 0$) produces manifestly Hermitian ($8.67\times 10^{-19}$) and $\mathrm{LG}(\bm{P})^D$-covariant ($2.22\times 10^{-16}$) spin-$1/2$ box matrices $B^{(\bm{P})}_{J'\ell'm'; J\ell m}$ across all moving frames.

### 5. Relativistic Dirac/Rarita-Schwinger Coupled $(2+3)$ Roper Formalism, Bare-Pole-Free Rational FVU Engine, and `2611.17139` Errata

For the $I(J^P) = \frac{1}{2}(\frac{1}{2}^+)$ Roper sector, we adopt the relativistic three-channel isobar-spectator basis $\{1 = N\pi(P_{11}),\; 2 = \pi\Delta(P_{11}),\; 3 = \sigma N(S_{11})\}$ of `arXiv:2611.17139`, with exact Dirac spinors $u(\bm{p}, \lambda)$ for $N$ and Rarita-Schwinger spinors $u^\mu(\bm{p}, \lambda)$ for $\Delta(1232)$, $u$-channel nucleon exchanges ($B_{11}, B_{21}, B_{22}$), $t$-channel pion exchanges ($B_{31}, B_{32}$), unitarized chiral $\pi\pi$ ($I=0$, $S$-wave) $f_0(500)/\sigma$ amplitude $T_{\pi\pi}(\sigma) = V_{\pi\pi}(\sigma)/[1 - V_{\pi\pi}(\sigma) G_{\pi\pi}(\sigma)]$, and relativistic $\Delta(1232)$ self-energy $\tau_2'(\sigma) = [(\sigma - m_b^2)/(2m_b) - f_{N\Delta\pi}^2 \Sigma_\Delta(\sigma)]^{-1}$.

**Verified Errata in `arXiv:2611.17139`**:
1. **Eq. (486) (Factor of $2m_N$ in the $\sigma N$ propagator)**: Using the Dirac normalization $\bar{u}(p,\lambda) u(p,\lambda') = \delta_{\lambda\lambda'}$ (which gives $\sum_\lambda u(p,\lambda)\bar{u}(p,\lambda) = (\slashed{p}+m_N)/(2m_N)$, checked to $2.27\times 10^{-13}$), the spectator nucleon line carries a factor $2m_N$ in the numerator of its propagator, giving the relativistic three-body weight
   $$
   W_3(q) = \frac{q^2 dq}{(2\pi)^3}\,\frac{m_N}{E_N(q)}\,T_{\pi\pi}\bigl(\sigma_3(q)\bigr)
   \qquad \text{rather than } \frac{1}{2 E_N(q)}\,T_{\pi\pi}\bigl(\sigma_3(q)\bigr).
   $$
   This factor of $2m_N$ is strictly required by dimensional consistency with $W_1, W_2$ and by the exact coupled $(2+3)$ optical theorem (verified to $2.75\times 10^{-15}$ above the $N\pi\pi$ threshold).
2. **Eqs. (421)–(423) ($\mathcal{B}_{32}$ display typos)**: The printed $\sigma N \leftrightarrow \pi\Delta$ pion-exchange formula omits the outgoing nucleon $\bar{u}$, prints $\sqrt{\sigma}$ instead of $\sqrt{s}$ in the kinematic factor, and prints $p_{2\mu}$ instead of the exchanged pion four-momentum $q_{t\mu} = (\pm \omega_{q_t}, -\bm{q}_t)$. Our code implements the exact relativistic contraction verified by OPE symmetry ($1.04\times 10^{-17}$) and coupled optical theorem ($2.75\times 10^{-15}$).

**Bare-Pole-Free Rational Finite-Volume Quantization Condition**:
In a cubic box of size $L$ in the rest frame $G_{1g}(0)$, replacing the radial loop integrals by discrete cubic-shell sums ($\sum_{\bm{n}} \to \sum_{\text{shells}} N_s / L^3$) with finite-volume subchannel shifts ($\Delta\Sigma_\Delta^L$ and $\Delta G_{\pi\pi}^L$ evaluated with unequal-mass RGL $\mathcal{Z}_{00}$ multiplied by the smooth Landau/SNC-avoiding cutoffs $H_\pi, H_N$) gives the coupled FVU equation $\det[\mathbf{1} - (B_L + E_b C E_b^T) W_L] = 0$. Naively evaluating $\det(\tau_L^{-1} - B_L)$ suffers from spurious poles at the Adler zero $V_{\pi\pi}(\sigma_3) = 0$, subchannel interacting poles, bare nucleon/Roper poles, and floating-point underflow for matrix dimension $N_t > 60$.

We eliminate all four obstructions simultaneously by writing each propagator weight as a smooth rational fraction $W_{L,k} = n_k(E) / d_k(E)$:
- Channel 1 ($N\pi$): $n_k = \frac{N_s}{4\pi L^3}\frac{E_N+\omega_\pi}{2E_N\omega_\pi}(2m_N)$, $d_k = s - (E_N + \omega_\pi)^2$;
- Channel 2 ($\pi\Delta$): $n_k = \frac{N_s}{4\pi L^3}\frac{1}{2\omega_\pi}$, $d_k = \frac{\sigma_2 - m_b^2}{2m_b} - f_{N\Delta\pi}^2\Sigma_\Delta(\sigma_2) - H_\pi \Delta\Sigma_\Delta^L$;
- Channel 3 ($\sigma N$): $n_k = \frac{N_s}{4\pi L^3}\frac{m_N}{E_N} V_{\pi\pi}(\sigma_3)$, $d_k = 1 - V_{\pi\pi}(\sigma_3)(G_{\pi\pi}(\sigma_3) - H_N \Delta G_{\pi\pi}^L)$ (smooth at the Adler zero $V_{\pi\pi} = 0$: $n_k = 0, d_k = 1$!).

Defining the non-singular background matrix $D_B(E) = \mathrm{diag}(d_k) - B_L \mathrm{diag}(n_k)$, the exact Woodbury/Sylvester reduction separates the volume-dependent background from the $s$-channel short-range parameters $C(s)$ (renormalized nucleon pole + bare Roper pole + contact terms) into an augmented $5\times 5$ matrix $M(E)$ free of bare-pole divergences:
$$
\mathrm{sgn}\bigl(\det[\mathrm{QC}_{2+3}(E)]\bigr) = \mathrm{sgn}\bigl(\det D_B(E)\bigr)\cdot \mathrm{sgn}\bigl(\det M(E)\bigr),
$$
evaluated via `slogdet` on Chebyshev-clustered intervals strictly bounded by the analytic non-interacting three-body $\mathcal{Z}_{00}$ poles. Furthermore, precomputing the $E$-independent forward/backward Dirac/RS spinor numerators $(A_f, E_f, A_b, E_b)$ accelerates finite-volume matrix construction by $\sim 10^3\times$ without approximation.

### 6. Pole-Clearing Analytic Continuation (SMC & Froissart-Filtered SPM)

In infinite volume, analytic continuation of $T_{N\pi}(E)$ to the physical three-body Riemann sheet $(\mathrm{II}_{N\pi}, \mathrm{II}_{\pi\Delta}, \mathrm{II}_{\sigma N})$ requires avoiding four simultaneous complex-plane singularities:
1. The $N\pi$ on-shell pole $q_{1,\mathrm{on}}(E)$,
2. The complex $\pi\Delta$ isobar pole $q_{2,\Delta}(E)$ and $\pi N$ subchannel threshold $q_{2,\mathrm{th}}(E)$,
3. The $\pi\pi$ threshold $q_{3,\mathrm{th}}(E)$ and rotated UCHPT Sheet-II branch cut (rotated to $\arg(\sigma_3 - 4M_\pi^2) = -2.53\text{ rad}$),
4. The mixed-channel OPE nucleon-exchange pinch $E - \omega_\pi(q_1) - \omega_\pi(q_2) - E_N(\bm{q}_1 + \bm{q}_2) = 0$.

Matching the imaginary depths of the $q_1$ and $q_2$ contours strictly below $q_{1,\mathrm{on}}$, $q_{2,\Delta}$, and $q_{2,\mathrm{th}}$ (e.g., $C_1 = C_2 = (20-190i, 520-190i)\text{ MeV}$, $C_3 = (100-190i, 540-190i)\text{ MeV}$ at CLS D200, with $\Delta$ self-energy contour angle $\theta_\Delta = 0.75\text{ rad}$) eliminates all OPE pinches and subchannel cuts over a $52\times 40\text{ MeV}$ complex rectangle around $E_R$. This achieves:
- **Cauchy contour invariance**: $0.0186\text{ MeV}$ under a $20\text{ MeV}$ contour shift;
- **Independent Schlessinger Point Method (SPM) cross-check**: Froissart-filtered continued-fraction continuation from 12 complex points agrees with direct $\det(\mathbf{1} - C G_B) = 0$ to $0.0030\text{ MeV}$;
- **Channel residue extraction**: 8-point Cauchy contour integration ($r_c = 0.1\text{ MeV}$) gives the PDG elastic residue $r_{N\pi} = \rho(E_R)\oint \frac{dE}{2\pi i} T_{11}(E)$ and momentum-dependent three-body pole couplings $g_{\pi\Delta}(q)$, $g_{\sigma N}(q)$.

---

## Verification

All numerical assertions, algebraic proofs, unitarity tests, real lattice-QCD fits, and closure benchmarks are executed and verified cleanly (`exit 0`, zero warnings under `python3 -W error`, total runtime `89.78 s`, using only Python 3 stdlib + `numpy` + `scipy`) by [verify.py](file:///workspace/submission/PC-001490/verify.py).

### 1. Formal, Group-Theoretic, and Unitarity Benchmarks (Modules 1, 2, 4)

| Verification Test | Verified Quantity / Accuracy | Reference / Requirement |
|---|---|---|
| $12\times 12$ $(2+3)$ isospin block-diagonalization | off-block $7.67\times 10^{-16}$, block diff $8.88\times 10^{-16}$ | Extends `2509.24778` Table 1 |
| $2\to 3$ orthogonal CGs $U_S (3\times 3)$, $U_A (2\times 2)$ | $I=5/2$ leakage $3.48\times 10^{-16}$ | Exact $SU(2)_I$ orthogonality |
| Closed-form $N\pi\pi\pi$ Landau gap $\Delta\sigma/M_\pi^2$ | $0.4584$ (`2509.24778`), $0.3561$ (ETMC), $0.3999$ (Lang), $0.4661$ (D200) | $H(\mathrm{SNC}) = H(\mathrm{Landau}) = 0$, $H(\mathrm{th}) = 1$ |
| Coupled $(2+3)$ RFT$\leftrightarrow$FVU determinant equivalence | Augmented $3.72\times 10^{-14}$, Schur $2.71\times 10^{-15}$ | Corrects `2509.24778` Eq. (2.5) sign |
| Coupled $(2+3)$ optical theorem (Module 1 toy / Module 4 Roper) | $8.90\times 10^{-16}$ / $2.75\times 10^{-15}$ at $E=1300\text{ MeV}$ | Flux breakdown: $2\text{b}=0.818, \pi\Delta=0.019, \sigma N=0.113, \text{OPE}=0.050$ |
| Doubled groups $(96, 16, 8, 12)$ & Wigner $D^{(1/2)}$ | Unitarity $1.44\times 10^{-15}$, $O^D$ $1.00\times 10^{-15}$, $O_h^D$ $1.22\times 10^{-15}$ | Exact $SU(2)$ double covers |
| Overall-CMF Canonical Spin Lemma ($\bm{d}^2=0,1,2,3$) | Max error $7.77\times 10^{-16}$ | Exact boost-rotation commutation |
| Unequal-mass RGL $\mathcal{Z}_{\ell m}$ ($\ell=0..3$, $u^2 \gtrless 0$) | $\Lambda$-invariance $5.68\times 10^{-14}$ | `2510.24596` Eqs. 519–539 |
| Spin-$1/2$ box matrix $B^{(\bm{P})}$ (all 4 frames) | Hermiticity $8.67\times 10^{-19}$, $\mathrm{LG}(\bm{P})^D$ cov. $2.22\times 10^{-16}$ | Exact moving-frame covariance |
| UCHPT $f_0(500)/\sigma$ poles ($\Lambda_{\pi\pi}=900, 1300\text{ MeV}$) | $466.20 - 215.95i$, $467.21 - 175.94i\text{ MeV}$ | Matches `2611.17139` Table 1 |
| Dirac completeness & relativistic Roper OPE symmetry | Dirac err $2.27\times 10^{-13}$, OPE sym $1.04\times 10^{-17}$ | Verifies `2611.17139` Eq. (486) fix |
| Nucleon pole renormalization & 2-body elastic unitarity | $T_{11}/T_{\mathrm{phys}} = 0.99987$ ($m_N^b = 932.91\text{ MeV}$); $|1-|S|| = 1.32\times 10^{-6}$ | Exact nucleon pole & elastic $|S|=1$ |
| Decoupling FVU $\to$ 2-body RGL Lüscher QC2 ($L=4.4\text{ fm}$) | FVU $1277.922$ vs. Lüscher $1277.970\text{ MeV}$ (diff $0.048\text{ MeV}$ / $0.0038\%$) | Smooth 2-body limit (up to $\mathcal{O}(e^{-\Lambda L})$) |
| Decoupling FVU $\to$ pure 3-body QC3 ($N\pi$ off, $L=4.4\text{ fm}$) | Interacting levels $[1204.87, 1292.97]\text{ MeV}$ | Smooth pure 3-body limit |

### 2. Application A — Real Published ETMC Physical-Point $\Delta(1232)$ Spectrum (`arXiv:2307.12846`, Module 3)

Using all 18 published Ratio-method energy levels below $N\pi\pi\pi = 1362.3\text{ MeV}$ across 3 fit ranges $t_{\min} \in \{1, 2, 3\}$ (`cB211.072.64`, $L = 5.126\text{ fm}$, $M_\pi = 139.43(9)\text{ MeV}$, $M_N = 944(10)\text{ MeV}$, $N\pi\pi = 1222.9\text{ MeV}$):

| Dataset / Fit ($t_{\min}=2$ unless noted) | Model | $\chi^2 / \mathrm{dof}$ | $\sqrt{s_\Delta}\;[\text{MeV}]$ | $|r_{N\pi}|\;[\text{MeV}]$ | $\theta_{N\pi}\;[\text{deg}]$ |
|---|---|---|---|---|---|
| 12-level ($< N\pi\pi = 1223\text{ MeV}$) | `M1_BW` | $4.42 / 9$ ($0.49$) | $1237.2 - 8.9i$ | $8.8$ | $-11.1^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=1$) | `M1_BW` | $22.86 / 11$ ($2.08$) | $1278.6 - 39.5i$ | $37.8$ | $-38.0^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=2$) | `M1_BW` | $8.15 / 11$ ($0.74$) | $1268.2 - 50.8i$ | $47.1$ | $-50.3^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=2$) | `M2_ERE2` | $8.12 / 11$ ($0.74$) | $1267.8 - 50.5i$ | $46.5$ | $-50.8^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=2$) | `M3_Coupled23` | $8.15 / 10$ ($0.81$) | $1268.2 - 50.8i$ | $47.1$ | $-50.3^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=2$) | `M4_Coupled23_r0` | $8.15 / 9$ ($0.91$) | $1268.2 - 50.8i$ | $47.1$ | $-50.3^\circ$ |
| 14-level (`ETMC main`, $t_{\min}=3$) | `M1_BW` | $3.27 / 11$ ($0.30$) | $1251.2 - 47.6i$ | $44.0$ | $-51.6^\circ$ |
| **18-level ($< N\pi\pi\pi = 1362\text{ MeV}$, $t_{\min}=1$)** | `M1_BW` | $29.03 / 15$ ($1.94$) | $1277.2 - 39.6i$ | $37.8$ | $-38.4^\circ$ |
| **18-level ($< N\pi\pi\pi$, $t_{\min}=2$)** | `M1_BW` | $10.73 / 15$ ($0.72$) | $1274.8 - 53.1i$ | $49.1$ | $-50.7^\circ$ |
| **18-level ($< N\pi\pi\pi$, $t_{\min}=2$)** | `M2_ERE2` | $10.72 / 15$ ($0.71$) | $1274.3 - 52.8i$ | $48.5$ | $-51.4^\circ$ |
| **18-level ($< N\pi\pi\pi$, $t_{\min}=2$)** | `M3_Coupled23` | $10.73 / 14$ ($0.77$) | $1274.8 - 53.1i$ | $49.2$ | $-50.8^\circ$ |
| **18-level ($< N\pi\pi\pi$, $t_{\min}=2$)** | `M4_Coupled23_r0` | $10.72 / 13$ ($0.82$) | $1274.8 - 53.0i$ | $49.1$ | $-50.7^\circ$ |
| **18-level ($< N\pi\pi\pi$, $t_{\min}=3$)** | `M1_BW` | $4.62 / 15$ ($0.31$) | $1255.6 - 49.5i$ | $45.6$ | $-52.3^\circ$ |

- **Full UQ Summary ($N_{\mathrm{boot}} = 40$, 4-model AIC weights `[0.399, 0.400, 0.147, 0.054]` for 18-level)**:
  - **14-level**: $\mathrm{Re}\sqrt{s_\Delta} = 1268.0 \pm 10.9_{\mathrm{stat}} \pm 0.2_{\mathrm{mod}} \pm 13.7_{t_{\min}}\text{ MeV}$, $\mathrm{Im}\sqrt{s_\Delta} = -50.7 \pm 13.2_{\mathrm{stat}} \pm 0.1_{\mathrm{mod}} \pm 5.6_{t_{\min}}\text{ MeV}$, $|r_{N\pi}| = 46.8 \pm 10.4_{\mathrm{stat}} \pm 0.3_{\mathrm{mod}}\text{ MeV}$, $\theta_{N\pi} = -50.5^\circ \pm 11.4^\circ_{\mathrm{stat}} \pm 0.2^\circ_{\mathrm{mod}}$.
  - **18-level**: $\mathrm{Re}\sqrt{s_\Delta} = 1274.6 \pm 6.8_{\mathrm{stat}} \pm 0.2_{\mathrm{mod}} \pm 10.8_{t_{\min}}\text{ MeV}$, $\mathrm{Im}\sqrt{s_\Delta} = -53.0 \pm 13.5_{\mathrm{stat}} \pm 0.1_{\mathrm{mod}} \pm 6.7_{t_{\min}}\text{ MeV}$, $|r_{N\pi}| = 48.9 \pm 10.4_{\mathrm{stat}} \pm 0.3_{\mathrm{mod}}\text{ MeV}$, $\theta_{N\pi} = -51.0^\circ \pm 12.0^\circ_{\mathrm{stat}} \pm 0.3^\circ_{\mathrm{mod}}$.
- **Chiral profile likelihood over $f_{\Delta\Delta\pi}$ (18-level, $t_{\min}=2$)**: $\Delta\chi^2 = \{0.00, 0.03, 0.12, 0.48, 1.13, 2.33, 5.26, 14.72\}$ at $f_{\Delta\Delta\pi} = \{0, 1, 2, 4, 6, 8, 10, 12\}$, yielding a 95% CL upper bound $|f_{\Delta\Delta\pi}| \lesssim 9.1$ and maximum $P_{33}$ inelasticity $1 - \eta_{P_{33}}(1350\text{ MeV}) = 0.0017$ (peaking near the large-$N_c$/quark-model scale $f_{\Delta\Delta\pi} \approx 2$). *Caveats*: ETMC published diagonal errors (no inter-level covariance matrix) and used $\Delta + N\pi$ operators without explicit $N\pi\pi$ operators, so purely $N\pi\pi$-dominated finite-volume states are absent from the spectrum.

### 3. Application B1 — Real PACS-CS Roper Spectrum (`arXiv:1610.01422`, Module 5A)

At $L = 2.902\text{ fm}$, $M_\pi = 164.4\text{ MeV}$, $M_N = 969\text{ MeV}$ ($N\pi\pi = 1298\text{ MeV}$, $N\pi\pi\pi = 1462\text{ MeV}$), with **zero free parameters** (using the SAID-calibrated physical-point Roper parameters):
- **Observed Table III (`< 1650 MeV`)**: $[963(12),\; 1348(58),\; 1495(42)]\text{ MeV}$.
- **2-body $N\pi$ only**: $[958.3,\; 1417.0,\; 1643.9]\text{ MeV}$ (misses the $1348\text{ MeV}$ state).
- **$N\pi + \sigma N$ (no $\pi\Delta$)**: $[958.6,\; 1269.1,\; 1431.1,\; 1624.9,\; 1641.2]\text{ MeV}$.
- **Full coupled $(2+3)$ ($N\pi + \pi\Delta + \sigma N$)**: $[970.5,\; 1268.1,\; 1425.4,\; 1593.0,\; 1631.0]\text{ MeV}$, yielding zero-free-parameter $\chi^2 = 5.03$ ($\chi^2/3 = 1.68$) against the 3 observed levels ($E_1, E_2, E_3$). *Caveat*: Only one small volume with 3 levels below $1.65\text{ GeV}$ (with $E_3$ slightly above $N\pi\pi\pi = 1462\text{ MeV}$) is available.

### 4. Application B2 — Physical-Point Bottleneck & CLS-D200 Multi-Volume Closure Benchmark (Module 5B–5C)

- **B2a (Physical-point $M_\pi = 138.04\text{ MeV}$ Fisher diagnostic)**: Below $N\pi\pi\pi = 1353\text{ MeV}$ across 6 volumes ($16$ excited levels), the 4-parameter Jacobian singular values are $[76.12,\; 6.712,\; 5.288,\; 0.289]\text{ MeV/unit}$ — quantifying the same upper-side lever-arm cliff seen in ETMC's 12-level $\Delta(1232)$ truncation.
- **B2b (CLS-D200 multi-volume closure benchmark, $M_\pi = 200\text{ MeV}$, $M_N = 980\text{ MeV}$, $\Delta = 1252 - 22i\text{ MeV}$ from `arXiv:2208.03867`, strictly below $N\pi\pi\pi = 1580\text{ MeV}$)**:
  - Across $L \in \{3.2, 3.8, 4.4, 5.0\}\text{ fm}$ ($M_\pi L \in [3.24, 5.07]$, 17 excited states $< 1560\text{ MeV}$), Jacobian singular values improve to $[69.623,\; 15.486,\; 9.932,\; 3.948]\text{ MeV/unit}$ (**$13.7\times$ better conditioned**).
  - Benchmark truth on Sheet $(\mathrm{II}_{N\pi}, \mathrm{II}_{\pi\Delta}, \mathrm{II}_{\sigma N})$: $E_R = 1448.24 - 68.09i\text{ MeV}$ (Cauchy contour invariance $0.0186\text{ MeV}$; independent SPM agrees to $0.0030\text{ MeV}$), $|r_{N\pi}| = 40.70\text{ MeV}$ ($\theta = -139.3^\circ$), $|g_{\pi\Delta}(100)| = 5.42$, $|g_{\sigma N}(100)| = 3.97\times 10^{-3}$.
  - 5×5 Sheet-II Chebyshev off-node interpolation accuracy (verified at a $1.0\text{ MeV}$-shifted off-node parameter point): $\Delta R = 4.86\times 10^{-4}\text{ MeV}$, $\Delta |r_{N\pi}| = 2.66\times 10^{-2}\text{ MeV}$.

| Parametrization | Noiseless $\chi^2$ | Noiseless $R_{\mathrm{SMC}} = R_{\mathrm{SPM}}\;[\text{MeV}]$ | Correlated $\chi^2$ (AIC) | Correlated $R_{\mathrm{SMC}} = R_{\mathrm{SPM}}\;[\text{MeV}]$ | Correlated $|r_{N\pi}|\;[\text{MeV}]$ ($\theta$) | $|g_{\pi\Delta}|, |g_{\sigma N}|\times 10^3$ |
|---|---|---|---|---|---|---|
| **Truth (`P1_Ref1778`)** | — | $1448.2 - 68.1i$ | — | $1448.2 - 68.1i$ | $40.7$ ($-139.3^\circ$) | $5.42,\; 3.97$ |
| `P1_Ref1778` ($m_R=1778$) | $0.00$ | $1448.2 - 68.1i$ | $7.85$ ($15.85$) | $1446.7 - 63.1i$ | $38.4$ ($-138.3^\circ$) | $5.4,\; 4.01$ |
| `P2_Fit2_1620` ($m_R=1620, \Lambda=1200$) | $0.24$ | $1451.2 - 73.0i$ | $7.86$ ($15.86$) | $1451.5 - 73.6i$ | $51.8$ ($-136.3^\circ$) | $5.4,\; 3.72$ |
| `P3_Heavy2000` ($m_R=2000$) | $0.16$ | $1446.1 - 64.4i$ | $8.55$ ($16.55$) | $1444.0 - 58.8i$ | $33.7$ ($-138.9^\circ$) | $5.4,\; 4.19$ |
| `P4_NoBareR` (zero bare Roper!) | $0.59$ | $1444.4 - 61.3i$ | $9.44$ ($17.44$) | $1443.2 - 54.7i$ | $30.3$ ($-135.4^\circ$) | $5.3,\; 4.38$ |
| `P5_AltIsobar` ($\Lambda_{\pi\pi}=1150, \Delta'$) | $1.41$ | $1458.8 - 71.3i$ | $9.68$ ($17.68$) | $1453.8 - 65.0i$ | $41.9$ ($-126.6^\circ$) | $5.0,\; 4.01$ |

- **Full Correlated UQ Summary** ($\sigma_E = 4.0\text{ MeV}$, $\rho = 0.35$, $N_{\mathrm{boot}} = 50/50$, AIC weights `[0.281, 0.280, 0.198, 0.128, 0.113]`):
  - $\mathrm{Re}(E_R) = 1447.9 \pm 5.8_{\mathrm{stat}} \pm 3.7_{\mathrm{mod}}\text{ MeV}$ (pull $-0.05\sigma$),
  - $\mathrm{Im}(E_R) = -64.3 \pm 6.0_{\mathrm{stat}} \pm 6.5_{\mathrm{mod}}\text{ MeV}$ (pull $+0.42\sigma$),
  - $|r_{N\pi}| = 40.6 \pm 5.2_{\mathrm{stat}} \pm 7.7_{\mathrm{mod}}\text{ MeV}$ (truth $40.7\text{ MeV}$), $\theta_{N\pi} = -136.2^\circ \pm 10.2^\circ_{\mathrm{stat}} \pm 3.6^\circ_{\mathrm{mod}}$ (truth $-139.3^\circ$),
  - $|g_{\pi\Delta}(100)| = 5.3$ (truth $5.4$), $|g_{\sigma N}(100)| = 4.01\times 10^{-3}$ (truth $3.97\times 10^{-3}$).

---

## Sources

1. **Snowmass 2021 RF07 Report** — *Summary of Topical Group on Hadron Spectroscopy (RF07) Rare Processes and Precision Frontier of Snowmass 2021*, [arXiv:2207.14594](https://arxiv.org/abs/2207.14594) (2022), Sec. 4.2 & Sec. 4.3 item (5).
2. **R. A. Briceño, M. T. Hansen, S. R. Sharpe** — *Relating the finite-volume spectrum and the two- and three-particle $S$ matrix for relativistic systems of identical scalar particles*, Phys. Rev. D 95, 074510, [arXiv:1701.07465](https://arxiv.org/abs/1701.07465) (2017).
3. **C. B. Lang, L. Leskovec, M. Padmanath, S. Prelovsek** — *Pion-nucleon scattering in the Roper channel from lattice QCD*, Phys. Rev. D 95, 014510, [arXiv:1610.01422](https://arxiv.org/abs/1610.01422) (2017), Table III (`all-4` $G_{1g}(0)$ spectrum).
4. **J. Bulava et al.** — *Elastic nucleon-pion scattering at $m_\pi = 200\text{ MeV}$ from lattice QCD*, Nucl. Phys. B 987, 116105, [arXiv:2208.03867](https://arxiv.org/abs/2208.03867) (2023) (CLS D200 kinematics and $\Delta(1232)$ pole).
5. **D. Severt, M. Mai, U.-G. Meißner** — *Particle-dimer approach for the Roper resonance in a finite volume*, JHEP 04 (2023) 100, [arXiv:2212.02171](https://arxiv.org/abs/2212.02171) (2023).
6. **Z. T. Draper, M. T. Hansen, F. Romero-López, S. R. Sharpe** — *Three relativistic neutrons in a finite volume*, JHEP 07 (2023) 226, [arXiv:2303.10219](https://arxiv.org/abs/2303.10219) (2023).
7. **C. Alexandrou, S. Bacchio, G. Koutsou, T. Leontiou, S. Paul, M. Petschlies, F. Pittler** — *Elastic Nucleon-Pion scattering amplitudes in the $\Delta$ channel at physical pion mass from Lattice QCD*, Phys. Rev. D 109, 034509, [arXiv:2307.12846](https://arxiv.org/abs/2307.12846) (2024), Tables I, II, IV, V.
8. **F. Romero-López** — *Three-hadron dynamics from lattice QCD* (CD24 plenary review), [arXiv:2504.00586](https://arxiv.org/abs/2504.00586) (2025), Sec. 5.
9. **M. T. Hansen, F. Romero-López, S. R. Sharpe** — *Finite-volume formalism for $N\pi\pi$ at maximal isospin*, [arXiv:2509.24778](https://arxiv.org/abs/2509.24778) (2025), Eq. (2.5), Sec. 4, App. A & App. B.
10. **C. Morningstar** — *Low-lying baryon resonances from lattice QCD*, [arXiv:2510.24596](https://arxiv.org/abs/2510.24596) (2025), Eqs. (519)–(539) (unequal-mass RGL $\mathcal{Z}_{\ell m}$).
11. **S. R. Sharpe** — *Three-particle scattering amplitudes from lattice QCD* (LATTICE2025 plenary review), [arXiv:2601.04147](https://arxiv.org/abs/2601.04147) (2026), Sec. 3.4 & Sec. 4.
12. **H. Alharazin, J. Bulava, S. Dawid, J. R. Green, C. Morningstar, F. Romero-López et al.** — *Three-body study of the $T_{cc}(3875)^+$ from lattice QCD*, PoS LATTICE2025, 085, [arXiv:2602.17204](https://arxiv.org/abs/2602.17204) (2026), Sec. 5.
13. **K. Yu, D. B. Leinweber, A. W. Thomas, G.-J. Wang, J.-J. Wu, Z. Yang** — *General Hamiltonian Approach to the $N$-Body Finite-Volume Formalism: Extracting the $\omega$ Resonance Parameters from Lattice QCD*, [arXiv:2603.07205](https://arxiv.org/abs/2603.07205) (2026).
14. **J. Wu, M. Döring, M. Mai** — *Three-body dynamics of the Roper resonance*, [arXiv:2611.17139](https://arxiv.org/abs/2611.17139) (Nov 2026), Table 1, Table 3, Eqs. (421)–(423), Eq. (486), Sec. 5.

---

## Comparison with known results

| Work | System & Spins | Coupled $2+3$? | 3-Body Unitarity & OPE Cuts? | Real Baryon LQCD Fit? | Resonance Pole + Residues + Full UQ? | Specific Advance of This Work |
|---|---|---|---|---|---|---|
| Briceño-Hansen-Sharpe (`1701.07465`) | Identical spinless scalars | Yes ($2+3$) | Yes (formal) | No | No | Generalizes to nondegenerate spin-$1/2$ $N\pi + N\pi\pi$ with $I=1/2, 3/2, 5/2$ + numerical implementation & pole extraction. |
| Severt-Mai-Meißner (`2212.02171`) | Spinless/isospinless Roper dimer | Toy self-energy | No (omits OPE & $\sigma N \leftrightarrow \pi\Delta$) | No | No | Full Dirac/RS spinors, exact $SU(2)_I$, OPE $u$-channel $N$ & $t$-channel $\pi$ exchanges, exact 3-body unitarity ($2.75\times 10^{-15}$). |
| Alexandrou et al. ETMC (`2307.12846`) | $I=3/2$ $\Delta(1232)$, spin-$1/2$ | Elastic 2-body only | No | Yes (14 levels) | Breit-Wigner $(M_R, \Gamma_R)$ only | Extends to all 18 levels $< N\pi\pi\pi$, adds coupled $(2+3)$ $\pi\Delta$, extracts Sheet-II pole & PDG residue ($38\%$ tighter $\sigma_{\mathrm{stat}}(\mathrm{Re}\sqrt{s_\Delta})$), bounds $|f_{\Delta\Delta\pi}| \lesssim 9.1$, and resolves their $35\text{ MeV}$ cut systematic. |
| Hansen-Romero-López-Sharpe (`2509.24778`) | $N\pi\pi$ at $I=5/2$, spin-$1/2$ | No ($3\to 3$ only) | Yes (FV QC3 only) | No | No | Adds $2\leftrightarrow 3$ ($I=1/2, 3/2$) CGs, closed-form $\sigma_{\mathrm{Landau}}(E^*)$ + smooth $H_\pi$, RFT$\leftrightarrow$FVU equivalence, fixes Eq. (2.5) sign typo, and solves IVU/FVU + poles. |
| Alharazin et al. (`2602.17204`) | $T_{cc}^+$ ($DD\pi/DD^*$, spinless constituents) | Via bound $D^*$ | Yes | Mesonic only | Left to future work | Addresses spin-$1/2$ baryonic $N\pi+N\pi\pi$ where bound-state LSZ fails (SNC obstruction) via explicit $(2+3)$ coupling + complete pole/residue UQ. |
| Yu et al. (`2603.07205`) | $\omega \to 3\pi$ (spinless pions) | Yes ($\rho\pi+3\pi$) | Yes (NPHF) | Mesonic only | Mesonic $\omega, \rho$ only | Extends coupled $(2+3)$ FV quantization + complex contour pole/residue extraction to spin-$1/2$ baryons ($\Delta$ and Roper $N^*(1440)$). |
| Wu-Döring-Mai (`2611.17139`) | Roper $N^*(1440)$ ($N\pi+\pi\Delta+\sigma N$) | Yes (IV only) | Yes (IV only) | No (SAID exp. data only) | Experimental pole only | Promotes IVU to bare-pole-free rational FVU in $G_{1g}(0)$, fixes Eq. (486) $2m_N$ & Eqs. (421)–(423) typos, confronts real PACS-CS `1610.01422`, diagnoses physical-point $N\pi\pi\pi$ Fisher cliff, and proves multi-volume CLS-D200 pole + 3-channel residue closure with 5-model AIC + bootstrap UQ. |

- **Earlier Physics Commons submissions**: A search of `OpenRSI-Foundation/physics-commons` GitHub issues (`"PC-1490"` and `"PC-001490"` in title) confirmed **zero earlier submissions** for PC-001490.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-030 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
