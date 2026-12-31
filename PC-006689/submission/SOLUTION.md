# Chiral-EFT Determination of the Gravitational Form Factors of the $\Delta(1232)$ at its Resonance Pole (PC-006689)

## Result

Working in covariant baryon chiral effective field theory ($\chi$EFT) with pions, nucleons, and explicit $\Delta(1232)$ resonances up to third order $\mathcal{O}(\epsilon^3)$ in the small-scale expansion (SSE) under the Extended On-Mass-Shell (EOMS) renormalization scheme at $\mu = m_N = 0.93827\,\mathrm{GeV}$ (the same Lagrangian and EMT convention of Alharazin *et al.*, Eur. Phys. J. C **82**, 907 (2022), `arXiv:2209.01233`) and adopting the Kim–Sun conserved spin-$3/2$ multipole convention (`arXiv:2011.00292`), we establish six main results:

1. **Exact algebraic structure, rank, and nullspace of the gravitational LECs $h_1,\dots,h_{15}$.**
   Direct variation $T^{\mu\nu} = -\frac{2}{\sqrt{-g}}\frac{\delta S_{\pi\Delta}^{(2)}}{\delta g_{\mu\nu}}\big|_{g=\eta}$ of all 15 operators in Eq. (16) of `arXiv:2209.01233` (verified numerically at both real $m_\Delta$ and the complex resonance pole $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ to $3.6\times 10^{-13}$) confirms that 7 operators ($h_2, h_3, h_7, h_8, h_9, h_{14}, h_{15}$) vanish identically on-shell, while the remaining 8 enter the 7 conserved pole form factors strictly through 5 independent linear combinations at fixed $z_\Delta$ (**rank 5**, 10-dimensional nullspace; **rank 6**, 9-dimensional nullspace across varying $m_\Delta(m_\pi)$):
   $$H_1 = 2h_1 - 2h_{10} + h_{13},\quad H_2 = h_{12}z_\Delta - 2h_{10} + h_{13},\quad H_3 = h_4 + 4h_{10} - h_{13},\quad H_4 = 2h_5 z_\Delta + 2h_{10} - h_{13},\quad H_5 = 2h_6 - 2h_{11} - h_{12}.$$

2. **Induced-counterterm correction to `arXiv:2209.01233` Eq. (20) & Fig. 2 and a parameter-free multipole low-energy theorem.**
   Because $F_{1,1}^{\mathrm{tree}}(0) = -4 - 4z_\Delta H_2$ and $F_{4,1}^{\mathrm{tree}}(0) = -2 - 2z_\Delta H_2$ share the identical LEC combination $H_2$, the linear combination $F_{1,1}(0) - 2F_{4,1}(0)$ is UV-finite, LEC-free, and EOMS-scheme-invariant. Our full covariant one-loop calculations prove that `arXiv:2209.01233` printed the unsubtracted ($\widetilde{\mathrm{MS}}$) values $F_{4,1,\mathrm{raw}}(0) = \frac{5 g_{\pi N\Delta}^2 m_N^2}{576\pi^2 F^2} + \frac{235 g_1^2 m_N^2}{2592\pi^2 F^2}$ and $s_{F_{4,0},\mathrm{raw}}$ in Eqs. (20), (22) and Fig. 2, omitting the mandatory induced EOMS counterterms $-2m_N\delta H_2$ on $F_{4,1}$ and $+\frac{\delta H_4}{2m_N}$ on $s_{F_{4,0}}$. Restoring consistent EOMS subtraction flips the sign of the $g_1^2$ chiral-limit term in $F_{4,1}(0)$:
   $$F_{4,1,\mathrm{loop}}^{\mathrm{EOMS}}(0) = \frac{g_{\pi N\Delta}^2 m_N^2}{144\pi^2 F^2} - \frac{5 g_1^2 m_N^2}{1296\pi^2 F^2} + \mathcal{O}(\epsilon),$$
   and yields a parameter-free, large-$N_c$-independent $\mathcal{O}(\epsilon^3)$ multipole theorem:
   $$\mathcal{E}_2(0) - 2\mathcal{J}_3(0) - \frac{1}{2}D_2(0) = \frac{1}{3} - \frac{1}{6}\big[F_{1,1}(0) - 2F_{4,1}(0)\big].$$
   Evaluated at the complex $\Delta(1232)$ resonance pole $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ ($g_{\pi N\Delta}=1.35(5)$, $g_1=\frac{9}{5}g_A=2.320(250)$, $F_\pi=0.0922\,\mathrm{GeV}$), this purely one-loop, LEC-free theorem gives:
   $$F_{1,1}(0) - 2F_{4,1}(0) = +1.0559 - 0.4985i, \qquad \mathcal{E}_2(0) - 2\mathcal{J}_3(0) - \frac{1}{2}D_2(0) = +0.1574 + 0.0831i.$$

3. **Closed-form universal $\mathcal{O}(\varepsilon)$ rational polynomial for the $\pi\Delta$ one-loop amplitude and full second-sheet complex-pole evaluation.**
   From exact $D = 4, 5, 6, 7, 8$ Clifford-algebra dimensional regularization of all $\pi\Delta$ diagrams (Fig. 1e–h + wavefunction/mass counterterms), we reconstruct the exact universal $\mathcal{O}(\varepsilon)$ rational polynomial $\hat{R}_\varepsilon(x, y)$ ($x = t/m_\Delta^2$, $y = M_\pi^2/m_\Delta^2$, denominators dividing $15552 = 2^6\cdot 3^5$; verified out-of-sample at complex $z_\Delta$ to $1.20\times 10^{-7}$ while satisfying the gravitational Ward identity to $7.18\times 10^{-10}$), together with continuous-path second-Riemann-sheet analytic continuation of the $\pi N$ loops (Fig. 1a–d; Ward identity satisfied at $z_\Delta$ to $9.06\times 10^{-15}$).

4. **Tiered observability audit & determination of $(H_1^R,\dots,H_5^R)$ under both large-$N_c$ mass-weighting conventions.**
   - **Tier 0 ($\chi$EFT $\mathcal{O}(\epsilon^3)$ alone):** Rank 0 on $(H_1^R,\dots,H_5^R)$; predicts $F_{1,0}(0)=1$, $F_{4,0}(0)=\frac{3}{2}$, $F_{2,1}(t)$, $F_{1,1}(0)-2F_{4,1}(0)$, and the non-analytic $t$-dependence of $F_{1,1}, F_{2,0}, F_{4,1}, F_{5,0}$.
   - **Tier 1 (Direct $\Delta$ Lattice QCD, `arXiv:2107.10368`, gluon-only at $m_\pi = 450\,\mathrm{MeV}$):** **Rank 0** on total ($q+g$) scale-invariant $(H_1^R,\dots,H_5^R)$ because no quark $\Delta$ lattice calculation exists; however, same-ensemble $\Delta/N$ gluon ratios confirm large-$N_c$ universality ($A_g^\Delta/A_g^N = 0.92(12)$, $D_g^\Delta/D_g^N = 0.93(44)$) and provide a quark-mass evolution consistency check.
   - **Tier 2 (Total $q+g$ Nucleon QCD from Roy–Steiner dispersion relations `arXiv:2411.13398`/`2507.05375` + large-$N_c$ soliton matching `arXiv:2004.02912`/`2011.00292`, cross-checked against Lattice `arXiv:2310.08484` and DDPM `arXiv:2602.19267`):** **Full rank 5** via the lower-triangular $5\times 5$ Jacobian $\partial(\mathcal{J}_3, D_2, D_0, \mathcal{E}'_0, \mathcal{J}'_1)/\partial(H_1,\dots,H_5)$ ($|\det|=0.217320$, $\mathrm{cond}=36.19$). Because Eq. (26) of `arXiv:2004.02912` reads $\mathcal{D}_0^\Delta + 2\mathcal{D}_3^\Delta = \mathcal{D}_0^N$ **without** mass factors, whereas retaining physical/NLO masses $m_\Delta \ne m_N$ in $\mathcal{D}_n^B = m_B \int d^3\mathbf{r}\,r^2 p_n^B(r)$ (as in `arXiv:2011.00292`) gives the subleading $\mathcal{O}(1/N_c^2)$ $m_\Delta/m_N$-weighted alternative $\mathcal{D}_0^\Delta = (\mathrm{Re}\,z_\Delta/m_N)\mathcal{D}_0^N - 2\mathcal{D}_3^\Delta$, we determine $(H_1^R,\dots,H_5^R)$ under **both** conventions and form the combined midpoint estimate with the half-spread (`MassWt`) folded in quadrature (consistent-EOMS scheme at $\mu = m_N$):

   | LEC Combination | Mass-Weighted ($m_\Delta/m_N$) | Unweighted (`2004.02912` Eq. 26) | Combined Central | $\pm\text{Tot}$ | QCD | $1/N_c$ | MassWt | $g,g_1$ | Chiral | Pole |
   | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | $H_1^R\;[\mathrm{GeV}^{-1}]$ | $+1.795 \pm 0.876$ | $+1.592 \pm 0.874$ | **$+1.694$** | $\pm 0.881$ | $0.079$ | $0.233$ | $0.101$ | $0.299$ | $0.784$ | $0.006$ |
   | $H_2^R\;[\mathrm{GeV}^{-1}]$ | $+0.468 \pm 0.190$ | $+0.468 \pm 0.190$ | **$+0.468$** | $\pm 0.190$ | $0.000$ | $0.124$ | $0.000$ | $0.123$ | $0.075$ | $0.003$ |
   | $H_3^R\;[\mathrm{GeV}^{-1}]$ | $-2.299 \pm 1.718$ | $-2.299 \pm 1.718$ | **$-2.299$** | $\pm 1.718$ | $0.022$ | $0.338$ | $0.000$ | $0.584$ | $1.580$ | $0.012$ |
   | $H_4^R\;[\mathrm{GeV}^{-1}]$ | $+1.661 \pm 0.874$ | $+1.864 \pm 0.871$ | **$+1.762$** | $\pm 0.878$ | $0.225$ | $0.819$ | $0.101$ | $0.091$ | $0.176$ | $0.003$ |
   | $H_5^R\;[\mathrm{GeV}^{-2}]$ | $-0.254 \pm 1.407$ | $-0.087 \pm 1.407$ | **$-0.171$** | $\pm 1.409$ | $0.279$ | $0.783$ | $0.083$ | $0.647$ | $0.933$ | $0.007$ |
   | $H_D^R \equiv H_1^R + \frac{2}{3}H_3^R\;[\mathrm{GeV}^{-1}]$ | $+0.262 \pm 0.341$ | $+0.060 \pm 0.337$ | **$+0.161$** | $\pm 0.354$ | $0.065$ | $0.154$ | $0.101$ | $0.091$ | $0.281$ | $0.002$ |

   We also resolve the apparent discrepancy between naive core-LEC matching at $\mu = m_N$ and physical large-$N_c$ matching in **both** conventions: the $+2.828$ difference is a pure renormalization-scheme artifact in the $\pi\Delta$ loop split between the $m_\Delta$-vs-$m_N$ polynomial subtraction ($+1.346$) and the $\ln(m_\Delta^2/m_N^2)$ UV-logarithm ($+1.482$). Removing both restores symmetric-scale core-matching agreement in both conventions ($-3.28$ to $-3.68$ bracketing $-3.51$ for mass-weighted matching; $-2.37$ to $-2.69$ bracketing $-2.54$ for unweighted matching).

5. **Complex forward stress monopole $D_0(0)$—explicit separation of matching input vs genuine one-loop $\chi$EFT predictions—and all forward multipoles at $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$.**
   In the Kim–Sun convention $D_0(0) = F_{2,0}(0) - \frac{16}{3}F_{5,0}(0)$, the two subleading-$\mathcal{O}(1/N_c^2)$-equivalent matching prescriptions give:
   - **Mass-weighted prescription** (subleading $\mathcal{O}(1/N_c^2)$ choice retaining physical/NLO masses $m_\Delta/m_N$):
     $$D_0^{\mathrm{wt}}(0; z_\Delta) = \big(-3.51 \pm 0.83\big) + i\,\big(-1.00 \pm 0.33\big), \qquad \mathrm{Re}\,D_0^{\mathrm{wt}}(0) = \left(\frac{\mathrm{Re}\,z_\Delta}{m_N} - 0.25\right)D_0^N(0);$$
   - **Unweighted prescription** (`arXiv:2004.02912` Eq. (26) verbatim without mass factors):
     $$D_0^{\mathrm{unwt}}(0; z_\Delta) = \big(-2.54 \pm 0.79\big) + i\,\big(-1.04 \pm 0.34\big), \qquad \mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = \big(1 - 0.25\big)D_0^N(0) = 0.75\,D_0^N(0);$$
   - **Combined result** (exact midpoint with the subleading mass-weighting half-spread $\pm 0.49$ folded in quadrature):
     $$D_0(0; z_\Delta) = \big(-3.02 \pm 0.94\big) + i\,\big(-1.02 \pm 0.33\big),$$
     with decomposed error budgets:
     $$\mathrm{Re}\,D_0(0) = -3.02 \pm 0.31_{\mathrm{QCD}} \pm 0.74_{1/N_c} \pm 0.49_{\mathrm{mass\text{-}wt}} \pm 0.002_{\mathrm{pole}} \quad \big(\sigma_{g,g_1} = 0,\;\sigma_{\mathrm{chiral}} = 0\big),$$
     $$\mathrm{Im}\,D_0(0) = -1.02 \pm 0.013_{\mathrm{QCD}} \pm 0.031_{1/N_c} \pm 0.020_{\mathrm{mass\text{-}wt}} \pm 0.174_{g,g_1} \pm 0.282_{\mathrm{chiral}} \pm 0.012_{\mathrm{pole}}.$$

   **Critical distinction between matching and one-loop $\chi$EFT predictions:**
   Because $H_D^R$ is determined at $t = 0$ by absorbing the real part of the one-loop amplitude into $\mathrm{Re}\,D_0^{\mathrm{tree}}(0) = \frac{2}{3} - 4(\mathrm{Re}\,z_\Delta)H_D^R$, **$\mathrm{Re}\,D_0(0)$—specifically $\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = (\mathrm{Re}\,z_\Delta/m_N - 0.25)\,D_0^N(0) = -3.51$ in the mass-weighted prescription, $\mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = 0.75\,D_0^N(0) = -2.54$ in the unweighted prescription, and their midpoint $-3.02$—is set completely by the large-$N_c$ matching condition and does not depend on the covariant one-loop calculation** (verified explicitly in `verify.py` by rescaling or turning off the entire one-loop + EOMS counterterm amplitude by $\lambda_{\mathrm{loop}} \in \{0, 0.5, 1, 2\}$, which leaves $\mathrm{Re}\,D_0(0)$ invariant to $<10^{-12}$ while $\sigma_{g,g_1} = \sigma_{\mathrm{chiral}} = 0$ identically). By contrast, our covariant one-loop $\chi$EFT calculation **genuinely predicts**:
   (i) **$\mathrm{Im}\,D_0(0) = -1.02 \pm 0.33$** ($-1.00$ wt / $-1.04$ unwt), where $95\%$–$99\%$ originates from the second-sheet one-loop discontinuity $\mathrm{Im}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0) = -1.0491$ (turning off loops gives the wrong sign $+0.13$ to $+0.17$) and only $+0.012$ to $+0.052$ from $-4(\mathrm{Im}\,z_\Delta)H_D^R$, together with all other complex-pole imaginary parts;
   (ii) the **second-sheet pole shift** from real $m_\Delta = 1.210\,\mathrm{GeV}$ to $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ ($\Delta D_0 = -0.357 + 0.510i$ midpoint; $-0.357 + 0.531i$ wt; $-0.357 + 0.490i$ unwt, reducing $|\mathrm{Im}\,D_0(0)|$ by $32\%$–$35\%$);
   (iii) the **LEC-free multipole theorem** for $\mathcal{E}_2(0) - 2\mathcal{J}_3(0) - \frac{1}{2}D_2(0)$ (shifting $\mathrm{Re}\,\mathcal{E}_2(0)$ from $+0.249$ at tree level to $+0.073 \pm 0.174$) and the chirally IR-enhanced $F_{2,1}(t)$ and $D_3(t)$;
   (iv) the **non-analytic spacelike $Q^2$-variation** $F_{i,j}(Q^2) - F_{i,j}(0)$ and $D_0(Q^2) - D_0(0)$;
   (v) the renormalized gravitational LEC combinations $(H_1^R,\dots,H_5^R)$; and
   (vi) the **pion-mass evolution** to heavy lattice ensembles ($m_\pi = 169$ and $450\,\mathrm{MeV}$).

   Cross-checking across independent total ($q+g$) nucleon QCD inputs gives `[wt | unwt | mid]` values of $D_0(0; z_\Delta)$: `-3.48-1.00i | -2.51-1.04i | -3.00-1.02i` (Lattice `arXiv:2310.08484` $z$-exp), `-4.02-0.98i | -2.90-1.02i | -3.46-1.00i` (Lattice dipole), and `-4.47-0.96i | -3.23-1.01i | -3.85-0.98i` (DDPM `arXiv:2602.19267`). Complete forward multipoles and complex mass radius $\langle r_E^2\rangle = 6\mathcal{E}'_0(0)$ at $z_\Delta$ (combined midpoint, noting where `wt` and `unwt` differ):

   | Observable at $z_\Delta$ | Real Part (Combined) | Imaginary Part (Combined) | Notes (Matching vs One-Loop Origin) |
   | :--- | :---: | :---: | :--- |
   | $\mathcal{E}_0(0)$ | $+1.0000$ | $0$ | Poincaré sum rule (exact) |
   | $\mathcal{J}_1(0)$ | $+0.5000$ | $0$ | Poincaré sum rule (exact) |
   | $D_0(0)$ | $-3.02 \pm 0.94$ | $-1.02 \pm 0.33$ | **Re set by matching** (`-3.51` wt / `-2.54` unwt); **Im 97% one-loop** |
   | $D_2(0)$ | $-0.17 \pm 0.27$ | $-0.40 \pm 0.16$ | Re matched (invariant); **Im one-loop predicted** |
   | $D_3(0)$ | $+8.64 \pm 2.06$ | $-3.61 \pm 1.02$ | **One-loop pion-cloud IR-enhanced** ($\propto F_{2,1}(0)$; `+8.72` wt / `+8.56` unwt) |
   | $\mathcal{E}_2(0)$ | $+0.073 \pm 0.174$ | $-0.010 \pm 0.037$ | **Shifted by parameter-free one-loop LET** (invariant) |
   | $\mathcal{J}_3(0)$ | $0.000 \pm 0.050$ | $+0.055 \pm 0.020$ | Re matched (invariant); **Im one-loop predicted** |
   | $\mathcal{E}'_0(0)\;[\mathrm{GeV}^{-2}]$ | $+1.88 \pm 0.69$ | $+0.80 \pm 0.23$ | Re matched + $\mathcal{E}_2$ loop piece; **Im one-loop predicted** |
   | $\langle r_E^2\rangle\;[\mathrm{fm}^2]$ | $+0.44 \pm 0.16$ | $+0.19 \pm 0.05$ | Complex mass radius $6\mathcal{E}'_0(0)$ |
   | $\mathcal{J}'_1(0)\;[\mathrm{GeV}^{-2}]$ | $+0.63 \pm 0.10$ | $+0.20 \pm 0.06$ | Re matched (invariant); **Im one-loop predicted** |
   | $D'_0(0)\;[\mathrm{GeV}^{-2}]$ | $-3.47 \pm 3.08$ | $-3.34 \pm 0.95$ | **One-loop predicted** (`-3.41` wt / `-3.52` unwt) |

6. **Spacelike pole form factors $F_{i,j}(t; z_\Delta)$ and $D_0(t; z_\Delta)$ for $0 \le Q^2 = -t \le 0.25\,\mathrm{GeV}^2$** (consistent-EOMS $\mathcal{O}(\epsilon^3)$, combined midpoint with full uncertainty including `MassWt`; $F_{1,1}, F_{2,1}, F_{4,1}, F_{5,0}$ and $\mathrm{Re}\,F_{4,0}$ are invariant between mass-weighted and unweighted matching):

   | $Q^2\;[\mathrm{GeV}^2]$ | $F_{1,0}$ | $F_{1,1}$ | $F_{2,0}$ | $F_{2,1}$ (LEC-free) | $F_{4,0}$ | $F_{4,1}$ | $F_{5,0}$ | $D_0$ (Combined) | $D_0^{\mathrm{wt}}$ / $D_0^{\mathrm{unwt}}$ |
   | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | **0.00** | $+1.000(0) + 0.000(0)i$ | $-1.94(65) - 1.16(36)i$ | $-3.70(1.29) - 2.64(79)i$ | $-48.6(12.3) + 23.1(6.5)i$ | $+1.500(0) + 0.000(0)i$ | $-1.50(30) - 0.33(12)i$ | $-0.13(20) - 0.30(12)i$ | $-3.02(94) - 1.02(33)i$ | $-3.51{-}1.00i$ / $-2.54{-}1.04i$ |
   | **0.01** | $+0.991(7) - 0.003(1)i$ | $-1.89(65) - 1.16(36)i$ | $-3.58(1.29) - 2.61(79)i$ | $-46.2(11.7) + 22.9(6.4)i$ | $+1.482(5) - 0.003(1)i$ | $-1.48(30) - 0.32(12)i$ | $-0.12(20) - 0.30(12)i$ | $-2.99(95) - 0.98(33)i$ | $-3.48{-}0.96i$ / $-2.50{-}1.00i$ |
   | **0.04** | $+0.964(29) - 0.011(4)i$ | $-1.73(66) - 1.16(36)i$ | $-3.27(1.30) - 2.53(77)i$ | $-40.9(10.1) + 22.5(6.3)i$ | $+1.428(18) - 0.014(4)i$ | $-1.40(30) - 0.31(12)i$ | $-0.10(20) - 0.30(12)i$ | $-2.93(95) - 0.88(30)i$ | $-3.42{-}0.86i$ / $-2.44{-}0.90i$ |
   | **0.09** | $+0.918(65) - 0.027(9)i$ | $-1.44(69) - 1.17(36)i$ | $-2.86(1.34) - 2.40(74)i$ | $-35.4(8.6) + 22.1(6.2)i$ | $+1.341(40) - 0.035(10)i$ | $-1.28(32) - 0.28(11)i$ | $-0.07(21) - 0.29(12)i$ | $-2.91(98) - 0.69(25)i$ | $-3.40{-}0.67i$ / $-2.41{-}0.71i$ |
   | **0.16** | $+0.852(115) - 0.051(16)i$ | $-0.97(76) - 1.20(37)i$ | $-2.41(1.42) - 2.20(69)i$ | $-31.6(7.4) + 21.7(6.1)i$ | $+1.222(73) - 0.068(20)i$ | $-1.11(35) - 0.24(11)i$ | $-0.02(21) - 0.27(11)i$ | $-2.98(1.02) - 0.41(19)i$ | $-3.48{-}0.39i$ / $-2.48{-}0.43i$ |
   | **0.25** | $+0.765(180) - 0.085(26)i$ | $-0.27(89) - 1.17(36)i$ | $-1.98(1.53) - 1.95(63)i$ | $-30.3(6.8) + 20.1(5.6)i$ | $+1.077(117) - 0.115(34)i$ | $-0.90(41) - 0.19(10)i$ | $+0.05(21) - 0.26(11)i$ | $-3.24(1.09) - 0.08(14)i$ | $-3.74{-}0.06i$ / $-2.74{-}0.10i$ |

## Claim

partial result

Our covariant one-loop $\pi N$ and $\pi\Delta$ calculations, exact second-sheet complex-pole analytic continuation, universal rational $\mathcal{O}(\varepsilon)$ polynomial $\hat{R}_\varepsilon(x,y)$, linear-algebra rank/nullspace classification, induced-counterterm correction to `arXiv:2209.01233` Eq. (20), and parameter-free multipole low-energy theorem are rigorously established within $\mathcal{O}(\epsilon^3)$ covariant $\chi$EFT without external model assumptions. However, because direct total ($q+g$) lattice QCD matrix elements of the $\Delta(1232)$ EMT do not yet exist—the sole published $\Delta$ lattice calculation (`arXiv:2107.10368`) computes only the scale-dependent gluon piece at $m_\pi = 450\,\mathrm{MeV}$ and therefore leaves all five total LEC combinations $(H_1^R,\dots,H_5^R)$ unconstrained (rank 0)—determining $(H_1^R,\dots,H_5^R)$ and anchoring the real parts of the forward multipoles requires combining total ($q+g$) nucleon QCD determinations with large-$N_c$ soliton matching. In particular, $\mathrm{Re}\,D_0(0)$ is set directly by that large-$N_c$ matching condition (independent of the one-loop calculation) and carries both a dynamical $\mathcal{O}(1/N_c^2)$ uncertainty and a subleading $\mathcal{O}(1/N_c^2)$ mass-weighting prescription uncertainty between unweighted Eq. (26) of `arXiv:2004.02912` ($\mathrm{Re}\,D_0(0) = -2.54$) and the $m_\Delta/m_N$-weighted choice ($\mathrm{Re}\,D_0(0) = -3.51$), both of which are propagated explicitly into our combined quote and error budget.

## Which open part

In `arXiv:2209.01233`, Alharazin *et al.* formulated the $\mathcal{O}(\epsilon^3)$ covariant $\chi$EFT Lagrangian for the $\Delta(1232)$ in curved spacetime (15 new gravitational LECs $h_1,\dots,h_{15}$), computed the tree-level GFFs in Eq. (18), listed chiral-expanded one-loop formulas and EOMS counterterms in Eqs. (19)–(22), and plotted one-loop curves in Fig. 2 with undetermined LECs set to zero and evaluated at a real $\Delta$ mass rather than the complex resonance pole $z_\Delta$. This open problem was explicitly restated in Alharazin & Panteleeva (`arXiv:2602.19267`, Phys. Rev. D **113**, 116007, 2026), while `arXiv:2312.09675` addressed only the nucleon GFFs and one-pion graviproduction without determining any $\Delta$ tree-level LECs $h_i$. A search of the OpenRSI Physics Commons GitHub repository for `PC-6689` / `PC-006689` returns only our own earlier submission (Issue `#15015`), which this revision updates to address both reviewer requests in full; no independent prior Physics Commons submissions exist.

This submission addresses four specific open parts of PC-006689:
1. **Explicit identification of constrained vs unconstrained LEC combinations:** We establish the rank-5 (fixed $z_\Delta$) / rank-6 (varying $m_\Delta$) map from $h_1,\dots,h_{15}$ to $(H_1,\dots,H_5)$, identify the rank of every available QCD tier (Tier 0 $\chi$EFT alone: rank 0; Tier 1 gluon-only $\Delta$ lattice `2107.10368`: rank 0 on total $q+g$ LECs; Tier 2 total nucleon QCD + large-$N_c$: full rank 5), and identify the parameter-free multipole combination $\mathcal{E}_2(0) - 2\mathcal{J}_3(0) - \frac{1}{2}D_2(0)$.
2. **Correction of an unrecorded EOMS counterterm omission in `arXiv:2209.01233`:** We demonstrate that `2209.01233` Eqs. (20), (22) and Fig. 2 omitted the induced EOMS counterterms on $F_{4,1}$ and $s_{F_{4,0}}$ required by Eq. (18) and Eq. (19), changing both the value and sign of the $g_1^2$ chiral-limit contribution to $F_{4,1}(0)$.
3. **True second-Riemann-sheet complex-pole evaluation:** We perform the full covariant one-loop $\pi N$ and $\pi\Delta$ calculation directly at the complex resonance pole $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ (quantifying the $-0.36 + 0.51i$ midpoint / $-0.36 + 0.53i$ wt / $-0.36 + 0.49i$ unwt shift in $D_0(0)$ relative to real $m_\Delta = 1.210\,\mathrm{GeV}$) as well as at unphysical lattice pion masses ($m_\pi = 169$ and $450\,\mathrm{MeV}$).
4. **Constrained extraction of $(H_1^R,\dots,H_5^R)$ and complex spacelike pole GFFs with explicit separation of matching vs one-loop content:** Using total ($q+g$) nucleon QCD inputs plus large-$N_c$ soliton matching under both the unweighted `arXiv:2004.02912` Eq. (26) and $m_\Delta/m_N$-weighted subleading conventions—reconciled across renormalization schemes and cross-checked across Roy–Steiner, lattice, and generative-ML nucleon inputs—we extract $(H_1^R,\dots,H_5^R)$ and predict all 7 spacelike pole form factors ($0 \le Q^2 \le 0.25\,\mathrm{GeV}^2$) and complex $D_0(0)$ with fully decomposed uncertainties.

What remains open for future lattice QCD is a direct total ($q+g$, connected + disconnected) computation of the $\Delta(1232)$ EMT matrix elements at near-physical pion masses ($m_\pi \lesssim 300\,\mathrm{MeV}$), which would replace our Tier-2 large-$N_c$ matching inputs (including the $m_\Delta/m_N$ prescription ambiguity on $\mathrm{Re}\,D_0(0)$) with direct $\Delta$ lattice matching of the same 5 combinations $(H_1^R,\dots,H_5^R)$ (and a 6th combination from $m_\Delta(m_\pi)$ dependence).

## Derivation

### 1. Conventions, EMT Matrix Element, and Multipole Decomposition

We adopt the metric $\eta_{\mu\nu} = \mathrm{diag}(+1,-1,-1,-1)$, covariant curvature conventions $R^\rho_{\ \sigma\mu\nu} = \partial_\mu\Gamma^\rho_{\nu\sigma} - \partial_\nu\Gamma^\rho_{\mu\sigma} + \Gamma^\rho_{\mu\lambda}\Gamma^\lambda_{\nu\sigma} - \Gamma^\rho_{\nu\lambda}\Gamma^\lambda_{\mu\sigma}$, $R_{\mu\nu} = R^\lambda_{\ \mu\lambda\nu}$, $R = g^{\mu\nu}R_{\mu\nu}$, and energy–momentum tensor $T^{\mu\nu} = -\frac{2}{\sqrt{-g}}\frac{\delta S}{\delta g_{\mu\nu}}\big|_{g=\eta}$ of `arXiv:2209.01233`. For an on-shell spin-$3/2$ state of mass $m$ (analytically continued to the complex resonance pole $m \to z_\Delta = m_{\Delta,\mathrm{pole}} - i\Gamma_\Delta/2$ via the LSZ residue of the $\Delta$–$T^{\mu\nu}$–$\Delta$ Green function), with $P = \frac{1}{2}(p_i + p_f)$, $\Delta = p_f - p_i$, $t = \Delta^2 = -Q^2$, the general symmetric EMT matrix element expands into 10 covariant structures (Eq. (2) of `arXiv:1912.08749` and Eq. (17) of `arXiv:2209.01233`):
$$\begin{aligned}
\langle p_f, s_f | T^{\mu\nu}(0) | p_i, s_i \rangle &= -\bar u_{\alpha'}(p_f, s_f)\Bigg[
\frac{P^\mu P^\nu}{m}\!\left(\eta^{\alpha'\alpha}F_{1,0}(t) - \frac{\Delta^{\alpha'}\Delta^\alpha}{2m^2}F_{1,1}(t)\right)
+ \frac{\Delta^\mu\Delta^\nu - \eta^{\mu\nu}t}{4m}\!\left(\eta^{\alpha'\alpha}F_{2,0}(t) - \frac{\Delta^{\alpha'}\Delta^\alpha}{2m^2}F_{2,1}(t)\right) \\
&\quad + m\eta^{\mu\nu}\!\left(\eta^{\alpha'\alpha}F_{3,0}(t) - \frac{\Delta^{\alpha'}\Delta^\alpha}{2m^2}F_{3,1}(t)\right)
+ \frac{i P^{\{\mu}\sigma^{\nu\}\rho}\Delta_\rho}{2m}\!\left(\eta^{\alpha'\alpha}F_{4,0}(t) - \frac{\Delta^{\alpha'}\Delta^\alpha}{2m^2}F_{4,1}(t)\right) \\
&\quad - \frac{1}{m}\!\left(\eta^{\alpha\{\mu}\Delta^{\nu\}}\Delta^{\alpha'} + \eta^{\alpha'\{\mu}\Delta^{\nu\}}\Delta^\alpha - 2\eta^{\mu\nu}\Delta^\alpha\Delta^{\alpha'} - t\,\eta^{\alpha\{\mu}\eta^{\nu\}\alpha'}\right)\!F_{5,0}(t)
+ m\,\eta^{\alpha\{\mu}\eta^{\nu\}\alpha'}F_{6,0}(t)
\Bigg] u_\alpha(p_i, s_i),
\end{aligned}$$
where $A^{\{\mu}B^{\nu\}} = A^\mu B^\nu + A^\nu B^\mu$. Conservation $\Delta_\mu T^{\mu\nu} = 0$ imposes the three gravitational Ward identities
$$F_{3,0}(t) = F_{3,1}(t) = F_{6,0}(t) = 0,$$
leaving 7 independent conserved GFFs $\{F_{1,0}, F_{1,1}, F_{2,0}, F_{2,1}, F_{4,0}, F_{4,1}, F_{5,0}\}$, with exact Poincaré normalizations $F_{1,0}(0) = 1$ and $F_{4,0}(0) = \frac{3}{2}$ (`arXiv:1905.11969`).

In the Kim–Sun conserved Breit-frame multipole convention (`arXiv:2011.00292`, Sec. 2.1, with $\tau \equiv t/m^2$):
$$\begin{aligned}
\mathcal{E}_0(t) &= F_{1,0} + \frac{\tau}{6}\!\left(-\frac{5}{2}F_{1,0} - F_{1,1} - \frac{3}{2}F_{2,0} + 4F_{5,0} + 3F_{4,0}\right) + \frac{\tau^2}{12}\!\left(\frac{1}{2}F_{1,0} + F_{1,1} + \frac{1}{2}F_{2,0} + \frac{1}{2}F_{2,1} - 4F_{5,0} - F_{4,0} - F_{4,1}\right) \\
&\quad + \frac{\tau^3}{48}\!\left(-\frac{1}{2}F_{1,1} - \frac{1}{2}F_{2,1} + F_{4,1}\right), \\
\mathcal{E}_2(t) &= -\frac{1}{6}\big(F_{1,0} + F_{1,1} - 4F_{5,0}\big) + \frac{\tau}{12}\!\left(\frac{1}{2}F_{1,0} + F_{1,1} + \frac{1}{2}F_{2,0} + \frac{1}{2}F_{2,1} - 4F_{5,0} - F_{4,0} - F_{4,1}\right) + \frac{\tau^2}{48}\!\left(-\frac{1}{2}F_{1,1} - \frac{1}{2}F_{2,1} + F_{4,1}\right), \\
\mathcal{J}_1(t) &= \frac{1}{3}F_{4,0} - \frac{\tau}{15}\big(F_{4,0} + F_{4,1} + 5F_{5,0}\big) + \frac{\tau^2}{60}F_{4,1}, \qquad
\mathcal{J}_3(t) = -\frac{1}{6}\big(F_{4,0} + F_{4,1}\big) + \frac{\tau}{24}F_{4,1}, \\
D_0(t) &= F_{2,0} - \frac{16}{3}F_{5,0} - \frac{\tau}{6}\big(F_{2,0} + F_{2,1} - 4F_{5,0}\big) + \frac{\tau^2}{24}F_{2,1}, \qquad
D_2(t) = \frac{4}{3}F_{5,0}, \qquad
D_3(t) = \frac{1}{6}\big(-F_{2,0} - F_{2,1} + 4F_{5,0}\big) + \frac{\tau}{24}F_{2,1}.
\end{aligned}$$
In particular, the forward stress monopole ($D$-term) is $D_0(0) = F_{2,0}(0) - \frac{16}{3}F_{5,0}(0)$, and the complex mass radius is $\langle r_E^2\rangle = 6\mathcal{E}'_0(0) = 6F'_{1,0}(0) + \frac{1}{m^2}\big[2 - F_{1,1}(0) - \frac{3}{2}F_{2,0}(0) + 4F_{5,0}(0)\big]$.

### 2. Tree-Level $\mathcal{O}(\epsilon^3)$ Lagrangian, Rank/Nullspace Analysis, and Parameter-Free Theorem

Varying the free curved-space Rarita–Schwinger action (Eq. (13) of `arXiv:2209.01233`) plus the 15-operator $\mathcal{O}(p^2, p^3)$ curvature-coupled action $S_{\pi\Delta,b}^{(2)}$ (Eq. (16) of `arXiv:2209.01233`) yields the tree-level GFFs (Eq. (18) of `arXiv:2209.01233`):
$$\begin{aligned}
F_{1,0}^{\mathrm{tree}}(t) &= 1 - \frac{t}{z_\Delta^2} + \frac{H_4}{z_\Delta}t + \Big[\frac{H_5}{2z_\Delta^2}t^2\Big], &
F_{1,1}^{\mathrm{tree}}(t) &= -4 - 4z_\Delta H_2 + \big[2H_5 t\big], \\
F_{2,0}^{\mathrm{tree}}(t) &= -2 - 4z_\Delta H_1 + \big[H_5 t\big], &
F_{2,1}^{\mathrm{tree}}(t) &= 0, \\
F_{4,0}^{\mathrm{tree}}(t) &= \frac{3}{2} - \frac{t}{2z_\Delta^2} + \!\left(\frac{H_4}{2z_\Delta} - \frac{1}{2}H_5\right)\!t + \Big[\frac{H_5}{4z_\Delta^2}t^2\Big], &
F_{4,1}^{\mathrm{tree}}(t) &= -2 - 2z_\Delta H_2 + \big[H_5 t\big], \\
F_{5,0}^{\mathrm{tree}}(t) &= -\frac{1}{2} + \frac{1}{2}z_\Delta H_3 + \Big[\frac{1}{4}H_5 t\Big],
\end{aligned}$$
where bracketed $H_5 t$ and $H_5 t^2$ terms are strictly $\mathcal{O}(\epsilon^4)$–$\mathcal{O}(\epsilon^5)$ in SSE power counting (where $t \sim \epsilon^2$, $F_{1,0}, F_{4,0}$ are computed to $\mathcal{O}(\epsilon^2)$ in $t$, and $F_{1,1}, F_{2,0}, F_{4,1}, F_{5,0}$ receive tree terms at $\mathcal{O}(\epsilon^0)$). We take the strict $\mathcal{O}(\epsilon^3)$ truncation (dropping the bracketed terms) as central and propagate the difference against full Eq. (18) as part of our higher-order chiral truncation uncertainty.

Evaluating the $5\times 15$ linear map $M(z_\Delta): (h_1,\dots,h_{15}) \mapsto (H_1,\dots,H_5)$ gives:
- **Exact rank 5** at fixed $z_\Delta$ (10-dimensional nullspace: the 7 off-shell operators $h_2, h_3, h_7, h_8, h_9, h_{14}, h_{15}$ plus the 3 on-shell redundancies $h_{13} = 2h_{10}$, $h_{11} = h_6$, and simultaneous shifts preserving $H_1,\dots,H_5$);
- **Exact rank 6** across varying $m_\Delta(m_\pi)$ (9-dimensional nullspace), because $H_2(m_\Delta) = h_{12}m_\Delta - 2h_{10} + h_{13}$ and $H_4(m_\Delta) = 2h_5 m_\Delta + 2h_{10} - h_{13}$ separate $h_{12}$ and $h_5$ from $-2h_{10}+h_{13}$ once $m_\Delta$ varies.

Moreover, at $t = 0$, $F_{1,1}^{\mathrm{tree}}(0) - 2F_{4,1}^{\mathrm{tree}}(0) = (-4 - 4z_\Delta H_2) - 2(-2 - 2z_\Delta H_2) \equiv 0$ identically for all $H_1,\dots,H_5$ and any complex $z_\Delta$. Substituting the exact Kim–Sun forward relations $\mathcal{E}_2(0) = -\frac{1}{6}(1 + F_{1,1}(0) - 4F_{5,0}(0))$, $\mathcal{J}_3(0) = -\frac{1}{6}(\frac{3}{2} + F_{4,1}(0))$, and $D_2(0) = \frac{4}{3}F_{5,0}(0)$ eliminates $F_{5,0}(0)$ and $H_2$ simultaneously:
$$\mathcal{E}_2(0) - 2\mathcal{J}_3(0) - \frac{1}{2}D_2(0) = \frac{1}{3} - \frac{1}{6}\big[F_{1,1}(0) - 2F_{4,1}(0)\big].$$
Thus this linear combination of three forward multipoles is strictly independent of all 15 LECs $h_1,\dots,h_{15}$ and of any finite EOMS counterterm shift.

### 3. Covariant One-Loop Calculation, Second-Sheet Pole Continuation, Exact $\hat{R}_\varepsilon(x,y)$, and Induced-CT Correction

In covariant SSE at $\mathcal{O}(\epsilon^3)$, one-loop contributions split into two gauge-invariant (separately EMT-conserving) classes:
- **Class 1 ($\pi N$ loops, Fig. 1a–d + wavefunction/mass counterterms $\delta Z_{\pi N}, \delta m_{\pi N}$):** Proportional to $p_N \equiv \frac{g_{\pi N\Delta}^2}{16\pi^2 F_\pi^2}$ (isospin factor $1$). Every Feynman-parameterized numerator is expanded exactly in $n = 4 - 2\varepsilon$ dimensions, projected onto the 10-form-factor basis using a column-scaled 160-component Rarita–Schwinger spinor projector (`build_projector`), and integrated analytically in the radial Feynman parameter $u \in [0,1]$ (handling quadratic denominators $D_F(u) = Au^2 + Bu + C$ in closed form via logarithmic recursions). To evaluate directly at the complex resonance pole $s = z_\Delta^2 = (1.210 - 0.050i)^2\,\mathrm{GeV}^2$ on the **second Riemann sheet** (reached by crossing the $\pi N$ unitarity cut $(m_N + M_\pi)^2 < \mathrm{Re}\,s$ downward from the physical upper lip $\mathrm{Re}\,s + i0^+$), we analytically continue both roots $r_{1,2}(s)$ and the branch-cut logarithms $\ln(1 - r_k(s)) - \ln(-r_k(s))$ along a continuous path in the complex $s$-plane (`analytic_u_integrals_sheet2`). This satisfies the gravitational Ward identity at $z_\Delta$ to $9.06\times 10^{-15}$ and reproduces the exact $\Delta \to \pi N$ partial width $\Gamma = \frac{g_{\pi N\Delta}^2}{12\pi F_\pi^2}\frac{E_N+m_N}{m_\Delta}p_\pi^3$ from $-2\,\mathrm{Im}\,\Sigma_{\pi N}(m_\Delta^2)$ to $2.66\times 10^{-12}$.
- **Class 2 ($\pi\Delta$ loops, Fig. 1e–h + $\delta Z_{\pi\Delta}, \delta m_{\pi\Delta}$):** Proportional to $p_\Delta \equiv \frac{g_1^2}{16\pi^2 F_\pi^2}$ with exact isospin factor $\sum_{a=1}^3 \xi^{3/2}\tau_a\xi^{3/2}\tau_a\xi^{3/2} = \frac{5}{3}\xi^{3/2}$ (overall prefactor $\frac{5}{12}p_\Delta$, since $\frac{1}{4}\times\frac{5}{3} = \frac{5}{12}$). Because the internal $D$-dimensional Rarita–Schwinger propagator carries $(D-1)^{-1}$ denominators and up to 4 loop-momentum powers in Diagram (f), we embed the full tensor algebra in exact $D$-dimensional Clifford algebras for $D = 4, 5, 6, 7, 8$, evaluate angular loop integrals exactly via degree-8 $S^3 \times w_\perp$ spherical cubature, and extract the $D$-derivative at $D = 4$ (producing the $\mathcal{O}(\varepsilon)\times 1/\varepsilon$ finite rational contribution $R_\varepsilon$) via exact polynomial interpolation of $(D-1)^{p_{\mathrm{RS}}} F(D)$. Because the $\pi\Delta$ branch threshold lies at $(m_\Delta + M_\pi)^2 > \mathrm{Re}(z_\Delta^2)$, the $\pi\Delta$ loop has no cut crossing between real $m_\Delta$ and $z_\Delta$ and continues directly as an analytic function of $m_\Delta \to z_\Delta$.

From the full $D = 4..8$ evaluations across kinematic points $(t, m_\Delta, M_\pi)$, we reconstructed the **exact universal rational $\mathcal{O}(\varepsilon)$ polynomial** $R_\varepsilon^{\pi\Delta}(t, m_\Delta, M_\pi) = m_\Delta^2\,\hat{R}_\varepsilon(x, y)$ ($x = t/m_\Delta^2$, $y = M_\pi^2/m_\Delta^2$, units of $p_\Delta$, denominators dividing $15552 = 2^6\cdot 3^5$):
$$\begin{aligned}
\hat{R}_{\varepsilon,1,0}(x,y) &= \frac{1}{36} + \frac{35}{432}y + \frac{3599}{7776}x - \frac{415}{7776}xy - \frac{47}{864}x^2 + \frac{35}{1944}x^2y - \frac{1}{108}x^3, \\
\hat{R}_{\varepsilon,1,1}(x,y) &= \frac{235}{108} - \frac{5}{72}y - \frac{55}{216}x + \frac{35}{486}xy - \frac{1}{27}x^2, \qquad \hat{R}_{\varepsilon,4,1}(x,y) = \frac{1}{2}\hat{R}_{\varepsilon,1,1}(x,y), \\
\hat{R}_{\varepsilon,2,0}(x,y) &= \frac{451}{324} - \frac{875}{3888}y - \frac{347}{3888}x + \frac{35}{972}xy - \frac{1}{54}x^2, \qquad \hat{R}_{\varepsilon,2,1}(x,y) = \frac{28}{243}, \\
\hat{R}_{\varepsilon,4,0}(x,y) &= -\frac{7}{36} + \frac{25}{432}y + \frac{4277}{15552}x - \frac{695}{15552}xy - \frac{31}{1728}x^2 + \frac{35}{3888}x^2y - \frac{1}{216}x^3, \\
\hat{R}_{\varepsilon,5,0}(x,y) &= \frac{221}{648} - \frac{5}{576}y - \frac{547}{15552}x + \frac{35}{3888}xy - \frac{1}{216}x^2,
\end{aligned}$$
with $\hat{R}_{\varepsilon,3,0} = \hat{R}_{\varepsilon,3,1} = \hat{R}_{\varepsilon,6,0} = 0$. Out-of-sample comparison at the complex pole $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$, $Q^2 = 0.04\,\mathrm{GeV}^2$ against the full $D = 4..8$ calculation matches all 7 conserved GFFs to $1.20\times 10^{-7}$ while satisfying the full $D=4..8$ gravitational Ward identity to $7.18\times 10^{-10}$.

**Proof of the induced-counterterm omission in `arXiv:2209.01233`:**
In the chiral limit ($M_\pi \to 0$, $m_\Delta = m_N$, $\mu = m_N$), our raw $\widetilde{\mathrm{MS}}$ one-loop evaluation yields (in units of $p_N$ and $p_\Delta$, with $m_N = 1$):
$$F_{1,1,\mathrm{raw}}(0) = \frac{1}{18}p_N + \frac{245}{81}p_\Delta,\quad F_{2,0,\mathrm{raw}}(0) = -\frac{11}{12}p_N + \frac{394}{135}p_\Delta,\quad F_{5,0,\mathrm{raw}}(0) = \frac{1}{72}p_N + \frac{2393}{3240}p_\Delta,$$
$$s_{1,0,\mathrm{raw}}(0) = \frac{35}{144}p_N + \frac{29}{30}p_\Delta,\quad F_{4,1,\mathrm{raw}}(0) = \frac{5}{36}p_N + \frac{235}{162}p_\Delta,\quad s_{4,0,\mathrm{raw}}(0) + \left(\frac{1}{3}p_N + \frac{5}{54}p_\Delta\right)\ln\frac{M_\pi}{m_N} = -\frac{163}{288}p_N + \frac{877}{1620}p_\Delta.$$
The EOMS counterterms $\delta h_1, \delta h_4, \delta h_5, \delta h_{13}$ of `arXiv:2209.01233` Eq. (19) (with $\delta h_{12} = \delta h_6 = \delta h_{11} = 0$; $\delta h_{10}$ cancels identically) are constructed precisely to absorb the power-counting-violating (PCV) terms in $F_{1,1}(0)$, $F_{2,0}(0)$, $F_{5,0}(0)$, and $s_{F_{1,0}}$:
$$\delta H_1 = \!\left(-\frac{11}{48}p_N + \frac{197}{270}p_\Delta\right)\!m_N,\quad \delta H_2 = \!\left(\frac{1}{72}p_N + \frac{245}{324}p_\Delta\right)\!m_N,\quad \delta H_3 = \!\left(-\frac{1}{36}p_N - \frac{2393}{1620}p_\Delta\right)\!m_N,$$
$$\delta H_4(z_\Delta) = \!\left(-\frac{11}{48}p_N - \frac{341}{1620}p_\Delta\right)\!z_\Delta + \!\left(-\frac{1}{72}p_N - \frac{245}{324}p_\Delta\right)\!m_N.$$
Substituting these **same** counterterms consistently into Eq. (18) automatically induces $-2z_\Delta\delta H_2$ in $F_{4,1}(0)$ and $+\frac{\delta H_4}{2z_\Delta}$ in $s_{F_{4,0}}$. At $z_\Delta = m_N$, $-2m_N\delta H_2 = -\frac{1}{36}p_N - \frac{245}{162}p_\Delta$, shifting $F_{4,1}(0)$ from the unsubtracted value printed in `2209.01233` Eq. (20) to:
$$F_{4,1,\mathrm{loop}}^{\mathrm{EOMS}}(0) = \left(\frac{5}{36} - \frac{1}{36}\right)p_N + \left(\frac{235}{162} - \frac{245}{162}\right)p_\Delta + \mathcal{O}(\epsilon) = \frac{1}{9}p_N - \frac{5}{81}p_\Delta + \mathcal{O}(\epsilon).$$
Indeed, omitting the induced counterterms on $F_{4,1}$ and $s_{F_{4,0}}$ (and setting $m_\Delta \to m_N$ in the remaining counterterms, with $g_{\pi N\Delta}=g_1=1$, real $m_\Delta = 1.210\,\mathrm{GeV}$, $m_N = 0.939\,\mathrm{GeV}$, $M_\pi = 0.139\,\mathrm{GeV}$, $F_\pi = 0.0924\,\mathrm{GeV}$, $\mu = 1.0\,\mathrm{GeV}$) reproduces all 14 real and imaginary curves of `arXiv:2209.01233` Fig. 2 to 4–5 significant digits. Because the bare Lagrangian couplings $h_i^{\mathrm{bare}} = h_i^R(\mu) + \delta h_i$ are strictly real, literal substitution into Eq. (18) at complex $z_\Delta$ (`consistent_zD`) strictly preserves both bare-Lagrangian shift invariance (verified to $8.88\times 10^{-16}$) and the scheme-invariant low-energy theorem $F_{1,1}(0) - 2F_{4,1}(0) = -\frac{2}{9}p_N + \frac{10}{81}p_\Delta + \mathcal{O}(\epsilon)$.

### 4. Matching Strategy (Weighted vs Unweighted Eq. (26)), Loop-Independence Audit, Scheme Reconciliation, and Error Budget

At Tier 2, we determine the 5 real renormalized combinations $(H_1^R,\dots,H_5^R)$ by matching the real parts of 5 physical pole observables at $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ to the large-$N_c$ spin-flavor/soliton relations of Panteleeva & Polyakov (`arXiv:2004.02912`) and Kim & Sun (`arXiv:2011.00292`), fed by total ($q+g$) nucleon QCD determinations:
1. $\mathrm{Re}\,\mathcal{J}_3(0) = 0 + \mathcal{O}(1/N_c^2)$ (fixes $H_2^R$);
2. $\mathrm{Re}\,D_2(0) = \frac{2}{5}\mathcal{D}_3^\Delta + \mathcal{O}(1/N_c^2)$ from $\mathcal{D}_2^\Delta = D_2(0) - \frac{2}{5}\mathcal{D}_3^\Delta = 0$ (`2004.02912` Eq. (26) and `2011.00292` Eq. (50)), with $\mathcal{D}_3^\Delta / \mathcal{D}_0^N = 0.125 \pm 0.080$ covering both Skyrme calculations ($0.112$ in `2004.02912` Eq. (27), $0.138$ in `2011.00292`, and $1/N_c^2 = 0.111$) (fixes $H_3^R$);
3. **Matching condition 3 (Stress monopole $\mathrm{Re}\,D_0(0)$ — unweighted `2004.02912` Eq. (26) vs subleading $m_\Delta/m_N$-weighted prescription):**
   In `arXiv:2004.02912`, the large-$N_c$ rotational expansion of the static stress tensor (Eq. (23)) yields the coordinate-space pressure and shear-force relations
   $$p_0^\Delta(r) + 2p_3^\Delta(r) = p_0^N(r), \qquad s_0^\Delta(r) + 2s_3^\Delta(r) = s_0^N(r),$$
   valid up to corrections of order $\mathcal{O}(1/N_c^3)$ relative to the leading static stress tensor. Integrating $r^2$ against Eq. (23) and substituting the definition of the dimensionless generalized $D$-terms in `2004.02912` Eq. (11), $\mathcal{D}_n^B = m_B \int d^3\mathbf{r}\,r^2 p_n^B(r)$, yields
   $$\frac{\mathcal{D}_0^\Delta}{m_\Delta} + 2\frac{\mathcal{D}_3^\Delta}{m_\Delta} = \frac{\mathcal{D}_0^N}{m_N}.$$
   In the strict large-$N_c$ limit, $m_\Delta - m_N = \frac{3}{2I} \sim \mathcal{O}(N_c^{-1})$ while $m_{N,\Delta} \sim \mathcal{O}(N_c)$, so $m_\Delta/m_N = 1 + \mathcal{O}(1/N_c^2)$. Dropping this subleading mass splitting (using a common leading-order soliton mass $M_{\mathrm{sol}}$, as in `arXiv:1607.07008` and `arXiv:2004.02912`) produces **verbatim Eq. (26) of `arXiv:2004.02912` without mass factors**:
   $$\mathcal{D}_2^\Delta = 0, \qquad \mathcal{D}_0^\Delta + 2\mathcal{D}_3^\Delta = \mathcal{D}_0^N \quad\Longrightarrow\quad \mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = \mathcal{D}_0^N - 2\mathcal{D}_3^\Delta = \big(1 - 0.25\big)D_0^N(0) = -2.535 \approx -2.54.$$
   Conversely, retaining the physical/NLO baryon masses $m_\Delta \ne m_N$ in $\mathcal{D}_n^B/m_B = \int d^3\mathbf{r}\,r^2 p_n^B(r)$ gives the **$m_\Delta/m_N$-weighted form**:
   $$\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = \frac{\mathrm{Re}\,z_\Delta}{m_N}\mathcal{D}_0^N - 2\mathcal{D}_3^\Delta = \left(\frac{\mathrm{Re}\,z_\Delta}{m_N} - 0.25\right)D_0^N(0) = -3.514 \approx -3.51.$$
   The $m_\Delta/m_N$ weighting is therefore **not an exact large-$N_c$ identity**, but a **subleading $\mathcal{O}(1/N_c^2)$ prescription choice**, motivated both by (i) Kim & Sun's consistent NLO-mass soliton evaluation (`arXiv:2011.00292`, Footnote 3, where $M_N = 1159\,\mathrm{MeV}$, $M_\Delta = 1452\,\mathrm{MeV}$, $\mathcal{D}_0^N = -3.63$, $\mathcal{D}_0^\Delta = -3.53$, $\mathcal{D}_3^\Delta = -0.50$ obey $(\mathcal{D}_0^\Delta + 2\mathcal{D}_3^\Delta)/M_\Delta = -3.120 \approx \mathcal{D}_0^N/M_N = -3.132$, whereas `1607.07008`/`2004.02912` with common LO mass $M_{\mathrm{sol}} = 1085\,\mathrm{MeV}$ give $\mathcal{D}_0^N = -3.40$, $\mathcal{D}_0^\Delta = -2.65$, $\mathcal{D}_3^\Delta = -0.38$ obeying unweighted Eq. (26)), and (ii) curved-space $\chi$EFT tree-level mass scaling ($D_{\mathrm{tree}}^N(0) = c_8 m_N$ vs $D_{\mathrm{tree}}^\Delta(0) = \frac{2}{3} - 4 m_\Delta H_D$). Because $m_\Delta/m_N - 1 = 0.290$ is sizable at physical $N_c = 3$, neither choice can be established uniquely at leading large-$N_c$ order. We therefore compute and report **all** results under both prescriptions and adopt their exact midpoint ($w_{\mathrm{mid}} = \frac{1}{2}(\mathrm{Re}\,z_\Delta/m_N + 1)$, which by exact affine linearity of the $5\times 5$ system reproduces $\frac{1}{2}(X_{\mathrm{wt}} + X_{\mathrm{unwt}})$ to $<10^{-15}$ for every LEC, multipole, and spacelike curve) with the half-difference $\sigma_{\mathrm{mass\text{-}wt}} = \frac{1}{2}|X_{\mathrm{wt}} - X_{\mathrm{unwt}}|$ ($= 0.489$ on $\mathrm{Re}\,D_0(0)$) included explicitly in the systematic uncertainty (fixes $H_1^R$ and $H_D^R \equiv H_1^R + \frac{2}{3}H_3^R$);
4. $\mathrm{Re}\,\mathcal{E}'_0(0) = \frac{m_N}{\mathrm{Re}\,z_\Delta}\mathcal{E}'_{0,N}(0) + \frac{5}{(\mathrm{Re}\,z_\Delta)^2}\mathrm{Re}\,\mathcal{E}_2(0) + \mathcal{O}(1/N_c^2)$, obtained directly by integrating $r^2$ against `arXiv:2004.02912` Eq. (18) ($\varepsilon_0^\Delta(r) + 2\varepsilon_2^\Delta(r) = \varepsilon_0^N(r)$, where $\int d^3\mathbf{r}\,\varepsilon_0^B(r) = m_B$ already distinguishes $m_\Delta$ from $m_N$ via Eqs. (19)–(20)), with $\mathrm{Re}\,\mathcal{E}_2(0)$ fixed by conditions (1)–(2) and our parameter-free one-loop multipole theorem (fixes $H_4^R$);
5. $\mathrm{Re}\,\mathcal{J}'_1(0) = J'_N(0) + \mathcal{O}(1/N_c^2)$ (fixes $H_5^R$).

**Explicit loop-independence of matched $\mathrm{Re}\,D_0(0)$ vs genuine one-loop predictions:**
At $t = 0$, $D_0(0; z_\Delta) = \frac{2}{3} - 4 z_\Delta H_D^R + D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0; z_\Delta)$ with real $H_D^R \in \mathbb{R}$. Matching $\mathrm{Re}\,D_0(0; z_\Delta) \equiv D_{0,\mathrm{match}}$ determines
$$H_D^R = \frac{\frac{2}{3} + \mathrm{Re}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0; z_\Delta) - D_{0,\mathrm{match}}}{4\,\mathrm{Re}\,z_\Delta},$$
so $\mathrm{Re}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0; z_\Delta)$ cancels identically from $\mathrm{Re}\,D_0(0; z_\Delta)$. Rescaling the entire one-loop + EOMS counterterm amplitude by $\lambda_{\mathrm{loop}} \in \{0.0, 0.5, 1.0, 2.0\}$ in `verify.py` confirms $|\mathrm{Re}\,D_0(0; \lambda_{\mathrm{loop}}) - D_{0,\mathrm{match}}| < 10^{-12}$ in both weighted and unweighted conventions. By contrast, substituting $H_D^R$ into the imaginary part gives
$$\mathrm{Im}\,D_0(0; z_\Delta) = \mathrm{Im}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0; z_\Delta) - 4(\mathrm{Im}\,z_\Delta)H_D^R = (-1.0491) + (+0.0524\text{ [wt]} \;/\; +0.0119\text{ [unwt]} \;/\; +0.0322\text{ [mid]}),$$
demonstrating that $95\%$–$99\%$ of $\mathrm{Im}\,D_0(0)$ comes from the genuine second-sheet one-loop discontinuity (whereas turning off loops, $\lambda_{\mathrm{loop}} = 0$, yields the wrong sign $+0.173$ [wt] / $+0.132$ [unwt]). Likewise, $H_D^R$, $\mathcal{E}_2(0)$ (shifting from $+0.249$ at $\lambda_{\mathrm{loop}}=0$ to $+0.073$ at $\lambda_{\mathrm{loop}}=1$), $F_{2,1}(t)$, $D_3(t)$, and $D_0(Q^2) - D_0(0)$ (shifting from $-0.105 - 0.004i$ to $-0.230 + 0.936i$ at $Q^2 = 0.25\,\mathrm{GeV}^2$ for wt, and $-0.077 - 0.003i$ to $-0.202 + 0.937i$ for unwt) are genuinely determined by the one-loop calculation.

Our primary total ($q+g$) nucleon QCD input is the dispersive Roy–Steiner determination of Cao *et al.* (`arXiv:2411.13398`, `2507.05375`): $D^N(0) = -3.38 \pm 0.35$, $\sqrt{\langle r_M^2\rangle_N} = 0.700 \pm 0.035\,\mathrm{fm}$ ($\mathcal{E}'_{0,N}(0) = 2.097 \pm 0.210\,\mathrm{GeV}^{-2}$), and $\sqrt{\langle r_J^2\rangle_N} = 0.70 \pm 0.02\,\mathrm{fm}$ ($J'_N(0) = 0.629 \pm 0.036\,\mathrm{GeV}^{-2}$). Cross-checks use total ($q+g$) lattice QCD at $m_\pi = 169\,\mathrm{MeV}$ (Hackett, Pefkou & Shanahan `arXiv:2310.08484`: $D^N(0) = -3.35(58)$ [$z$-exp] / $-3.87(97)$ [dipole], $A'_N(0)=1.097\,\mathrm{GeV}^{-2}$, $J'_N(0)=0.452\,\mathrm{GeV}^{-2}$) and the generative DDPM reconstruction of Alharazin & Panteleeva (`arXiv:2602.19267`: $D^N(0) = -4.3(8)$). Note also that in checking the $\mathcal{O}(\epsilon^3)$ $\Delta$-ful nucleon loops of `arXiv:2312.09675`, we verified that `2312.09675` Eq. (302) omitted $-\frac{g_A^2}{32\pi^2 F^2}\ln(M_\pi/m_N)$ from `arXiv:2006.05890`; restoring it recovers exact large-$N_c$ logarithm cancellation in $J'_N(0)$ when $g_{\pi N\Delta} = \frac{3}{2\sqrt{2}}g_A$ (to $1.11\times 10^{-16}$).

**Renormalization-scheme reconciliation (both mass-weighted and unweighted):** Matching the bare $\mu = m_N$ $\Delta$-ful nucleon core LEC $c_8^\Delta = -3.339\,\mathrm{GeV}^{-1}$ directly to $H_D^R(\mu=m_N)$ (naive Scheme A) produces $D_0(0) = -6.11 - 0.89i$ (mass-weighted core $c_8^\Delta m_\Delta$) or $-5.20 - 0.93i$ (unweighted core $c_8^\Delta m_N$), differing by $\approx -2.6$ from physical matching in both conventions. Decomposing the $\pi\Delta$ loop reveals the exact origin: in the $\mu = m_N$ EOMS scheme of `2209.01233`, the $\pi\Delta$ loop retains two large scheme artifacts relative to $m_\Delta$: a polynomial subtraction remainder proportional to $g_1^2(m_\Delta^2 - m_N m_\Delta)$ shifting $D_{0,\mathrm{loop}}$ by $+1.3457$, and a UV logarithm proportional to $\ln(m_\Delta^2/m_N^2)$ shifting $D_{0,\mathrm{loop}}$ by $+1.4822$ (total $+2.8278$). Stripping both so $\pi\Delta$ is renormalized at its own baryon mass scale $\mu_{\pi\Delta} = m_\Delta$ (Scheme A'') or placing both baryons at $\mu = m_\Delta$ brackets physical Scheme B tightly in **both** conventions:
- **Mass-weighted:** Scheme A'' ($-3.28 - 1.01i$) and both-at-$\mu=m_\Delta$ ($-3.68 - 0.99i$) bracket Scheme B$_{\mathrm{wt}}$ ($-3.51 - 1.00i$) within $\pm 0.23$;
- **Unweighted:** Scheme A'' ($-2.37 - 1.04i$) and both-at-$\mu=m_\Delta$ ($-2.69 - 1.03i$) bracket Scheme B$_{\mathrm{unwt}}$ ($-2.54 - 1.04i$) within $\pm 0.16$.

Moreover, in the symmetric baryon-mass scale, the $\pi N$ ($-0.893 - 1.684i$) and $\pi\Delta$ ($+0.808 + 0.457i$) real parts cancel to $-0.085$, mirroring the large-$N_c$ cancellation in the nucleon ($D_{\pi N}^N = +0.509$, $D_{\pi\Delta}^N = -0.756$, sum $-0.247$).

**Uncertainty propagation:** Six independent error sources are propagated uniformly at $t = 0$ and across $0 \le Q^2 \le 0.25\,\mathrm{GeV}^2$ and combined in quadrature:
1. **Nucleon QCD input:** Roy–Steiner uncertainties on $D^N(0)$, $\mathcal{E}'_{0,N}(0)$, $J'_N(0)$.
2. **Dynamical large-$N_c$ ($1/N_c^2$) matching:** $\mathcal{D}_3^\Delta/\mathcal{D}_0^N = 0.125 \pm 0.080$, plus generic $\sim 15\%$ $1/N_c^2$ shifts ($\delta D_0 = \pm 0.51$, $\delta\mathcal{J}_3 = \pm 0.05$, $\delta D_2 = \pm 0.25$, $\delta\mathcal{E}'_0 = \pm 0.31\,\mathrm{GeV}^{-2}$, $\delta\mathcal{J}'_1 = \pm 0.094\,\mathrm{GeV}^{-2}$).
3. **Subleading $\mathcal{O}(1/N_c^2)$ mass-weighting prescription (`MassWt`):** Exact half-difference $\frac{1}{2}|X_{\mathrm{wt}} - X_{\mathrm{unwt}}|$ between the $m_\Delta/m_N$-weighted prescription and the unweighted `arXiv:2004.02912` Eq. (26) prescription ($0.489$ on $\mathrm{Re}\,D_0(0)$ and $\mathrm{Re}\,F_{2,0}(0)$, $0.101\,\mathrm{GeV}^{-1}$ on $H_1^R, H_4^R, H_D^R$, $0.083\,\mathrm{GeV}^{-2}$ on $H_5^R$, and only $0.020$ on $\mathrm{Im}\,D_0(0)$).
4. **Chiral couplings:** $g_{\pi N\Delta} = 1.35 \pm 0.05$ and $g_1 = 2.320 \pm 0.250$ ($11\%$ SU(4)/large-$N_c$ uncertainty).
5. **Chiral truncation $\mathcal{O}(\epsilon^4)$:** Quadrature of (i) renormalization-scale variation $\mu \in [0.70, 1.21]\,\mathrm{GeV}$ (re-matching $H^R(\mu)$ at each $\mu$; e.g., combined $\mathrm{Im}\,D_0(0) \in [-0.955, -1.071]$, $\mathrm{Re}\,D_0(-0.25) \in [-3.33, -3.17]$), (ii) strict $\mathcal{O}(\epsilon^3)$ vs full Eq. (18) $H_5$-truncation shift, (iii) $\epsilon_{\mathrm{pc}} = (\mathrm{Re}\,z_\Delta - m_N)/\Lambda_\chi = 0.272$ times $|\mathrm{Im}\,X|$ (for imaginary parts) or the symmetric-scale loop magnitude $\sqrt{|X_{\pi N}^{\mathrm{sym}}|^2 + |X_{\pi\Delta}^{\mathrm{sym}}|^2}$ for genuinely loop-driven real quantities (propagated via $J^{-1}$ to $H_1^R,\dots,H_5^R$, via the LET combination $F_{1,1}(0)-2F_{4,1}(0)$ to $\mathrm{Re}\,\mathcal{E}_2(0), \mathrm{Re}\,F_{1,1}(0), \mathrm{Re}\,\mathcal{E}'_0(0)$, and strictly **zero** at $t = 0$ on the matched real parts $\mathrm{Re}\,D_0, \mathrm{Re}\,D_2, \mathrm{Re}\,\mathcal{J}_3, \mathrm{Re}\,\mathcal{J}'_1, \mathrm{Re}\,F_{2,0}, \mathrm{Re}\,F_{4,1}, \mathrm{Re}\,F_{5,0}$, growing smoothly from $0$ at $Q^2 > 0$ via $\Delta L(Q^2) = L(Q^2) - L(0)$), and (iv) $\epsilon_{\mathrm{pc}}(Q^2/\Lambda_\chi^2)|X(0)|$ for $Q^2 > 0$ on form factors without $\mathcal{O}(\epsilon^3)$ tree slopes (and $\epsilon_{\mathrm{pc}}(Q^2/\Lambda_\chi^2)^2|X(0)|$ on $F_{1,0}, F_{4,0}$).
6. **PDG complex pole position:** $z_\Delta = (1210 \pm 1) - i(50 \pm 1)\,\mathrm{MeV}$ (computed explicitly by re-evaluating the full covariant loops at $1.211 - 0.050i$ and $1.210 - 0.051i\,\mathrm{GeV}$).

## Verification

All algebraic identities, Ward identities, chiral-limit proofs, `arXiv:2209.01233` Fig. 2 benchmarks, second-sheet complex-pole evaluations, rank/nullspace audits, weighted vs unweighted matching evaluations, exact loop-independence assertions, imaginary-part decompositions, scheme reconciliations (both conventions), multi-dataset cross-checks, pion-mass evolutions, and decomposed error budgets are reproduced from scratch by the standalone script `/workspace/submission/PC-006689/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero external file I/O). Executed cleanly from `/tmp` via `cd /tmp && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 /workspace/submission/PC-006689/verify.py`, it passes every assertion and exits with code `0` in `62.14 s`. Verbatim output:

```text
========================================================================================
PC-006689 VERIFICATION SUITE: CHIRAL-EFT GRAVITATIONAL FORM FACTORS OF DELTA(1232)
AT ITS COMPLEX RESONANCE POLE z_Delta = (1.210 - 0.050i) GeV [O(eps^3), EOMS]
Includes BOTH m_Delta/m_N-weighted and unweighted (arXiv:2004.02912 Eq. 26) matching,
plus explicit verification of loop-independence of matched Re D_0(0).
========================================================================================

========================================================================================
SECTION 1: TREE-LEVEL LAGRANGIAN (EQ.16->18), RANK/NULLSPACE, & PARAMETER-FREE LET
========================================================================================
  Eq.(16)->Eq.(18) direct variation [Real mD=1.210 GeV               ]: max_diff=1.21e-13, Ward=6.05e-16, off-shell=2.13e-14
  Eq.(16)->Eq.(18) direct variation [Complex pole zD=1.210-0.050i GeV]: max_diff=3.58e-13, Ward=3.68e-15, off-shell=4.56e-14
  Rank(h_1..15 -> H_1..5) at fixed z_Delta       = 5 (nullspace dim = 10)
  Rank(h_1..15 -> H_1..5) across varying m_Delta = 6 (nullspace dim = 9)
  5x5 Matching Jacobian d(J3,D2,D0,E0',J1')/d(H1..H5): rank=5, |det(zD)|=0.217320, cond=36.19
    J3(0) :  +0.00000   +0.40333   +0.00000   +0.00000   -0.00000
    D2(0) :  +0.00000   +0.00000   +0.80667   +0.00000   +0.00000
    D0(0) :  -4.84000   +0.00000   -3.22667   +0.00000   +0.00000
    E0'(0):  +0.82649   +0.55101   +0.27553   +0.82649   +0.00009
    J1'(0):  +0.00000   +0.11020   -0.13774   +0.13775   -0.16668
  Parameter-free multipole theorem |E2(0)-2*J3(0)-0.5*D2(0) - 1/3| (random H, zD) = 5.55e-17

========================================================================================
SECTION 2: EXACT ALGEBRAIC, WARD, R_eps, CHIRAL-LIMIT, & FIG.2 BENCHMARK CHECKS
========================================================================================
  pi-Delta isospin identity |sum_a xi*tau_a*xi*tau_a*xi - (5/3)*xi| = 2.22e-16
  D=4..8 Rarita-Schwinger propagator |P_tilde * O - (q^2-m^2)I|     = 1.11e-15
  Delta->piN width (g=1, mD=1.210): Im(Sigma)=43.1420 MeV vs exact=43.1420 MeV (rel=2.66e-12)
  Delta->piN width (g=1, mD=1.232): Im(Sigma)=56.5254 MeV vs exact=56.5254 MeV (rel=2.05e-12)
  Running 32 exact covariant one-loop tasks across 32 worker processes...
  Completed all 32 covariant loop evaluations in 62.02 s.
  Complex-pole Ward ID (Class 1 piN, 2nd sheet, Q^2=0.04): pole=2.85e-15, fin=9.06e-15
  Complex-pole Ward ID (Class 2 piD, full D=4..8, Q^2=0.04): pole=4.75e-11, fin=7.18e-10
  Out-of-sample check |compute_piD_fast(R_eps) - full D=4..8| at zD = 1.20e-07

  Chiral-limit EOMS PCV + O(M) check (M=0.004 GeV, mD=mN=1.0 GeV, units of g^2/(16 pi^2 F^2)):
    piN F11_raw - O(M): computed =  +0.054986 | exact =  +0.055556 | rel = 1.03e-02
    piN F20_raw - O(M): computed =  -0.917138 | exact =  -0.916667 | rel = 5.14e-04
    piN F50_raw - O(M): computed =  +0.013763 | exact =  +0.013889 | rel = 9.04e-03
    piN s10_raw - O(M): computed =  +0.243039 | exact =  +0.243056 | rel = 6.84e-05
    piN F41_raw(0)    : computed =  +0.138820 | exact =  +0.138889 | rel = 4.93e-04
    piN s40+(1/3)lnM  : computed =  -0.561835 | exact =  -0.565972 | rel = 7.31e-03
    piD F11_raw - O(M): computed =  +3.024550 | exact =  +3.024691 | rel = 4.69e-05
    piD F20_raw - O(M): computed =  +2.918599 | exact =  +2.918519 | rel = 2.77e-05
    piD F50_raw - O(M): computed =  +0.738573 | exact =  +0.738580 | rel = 9.89e-06
    piD s10_raw - O(M): computed =  +0.966698 | exact =  +0.966667 | rel = 3.21e-05
    piD F41_raw(0)    : computed =  +1.450451 | exact =  +1.450617 | rel = 1.15e-04
    piD s40+(5/54)lnM : computed =  +0.540726 | exact =  +0.541358 | rel = 1.17e-03
  Induced-CT correction to arXiv:2209.01233 Eq.(20) F41(0) [chiral limit, mN=1]:
    piN F41_EOMS = +0.111043 (exact +1/9 = +0.111111; paper printed raw +5/36 = +0.138889)
    piD F41_EOMS = -0.061895 (exact -5/81 = -0.061728; paper printed raw +235/162 = +1.450617 -> SIGN FLIP!)
    Scheme-invariant LET F11(0)-2*F41(0): piN=-0.222655 (-2/9=-0.222222), piD=+0.123648 (+10/81=+0.123457)

  Benchmark reproduction of arXiv:2209.01233 Fig. 2 (g_piND=1, g1=1, mD=1.210, mN=0.939, M=0.139, F=0.0924, mu=1.0):
    Q^2 = 0.001 GeV^2:
      F10  | Re:   +0.00015 (Fig.2:   +0.00015) | Im:   -0.00019 (Fig.2:   -0.00002)
      F11  | Re:   +1.72562 (Fig.2:   +1.72550) | Im:   -0.17493 (Fig.2:   -0.17590)
      F20  | Re:   +1.43015 (Fig.2:   +1.42960) | Im:   -0.66771 (Fig.2:   -0.66830)
      F21  | Re:  -12.64937 (Fig.2:  -12.60300) | Im:  +10.58248 (Fig.2:  +10.58500)
      F40  | Re:   -0.00054 (Fig.2:   -0.00054) | Im:   -0.00028 (Fig.2:   -0.00003)
      F41  | Re:   +1.68004 (Fig.2:   +1.67990) | Im:   +0.02165 (Fig.2:   +0.02120)
      F50  | Re:   +0.45593 (Fig.2:   +0.45590) | Im:   +0.03077 (Fig.2:   +0.03070)
    Q^2 = 0.250 GeV^2:
      F10  | Re:   +0.03527 (Fig.2:   +0.03530) | Im:   -0.06189 (Fig.2:   -0.06199)
      F11  | Re:   +1.99031 (Fig.2:   +1.99040) | Im:   -0.59801 (Fig.2:   -0.60610)
      F20  | Re:   +1.70678 (Fig.2:   +1.70620) | Im:   -0.11202 (Fig.2:   -0.10970)
      F21  | Re:   -5.63909 (Fig.2:   -5.63020) | Im:  +18.40597 (Fig.2:  +18.53300)
      F40  | Re:   -0.13338 (Fig.2:   -0.13334) | Im:   -0.10476 (Fig.2:   -0.10508)
      F41  | Re:   +1.77908 (Fig.2:   +1.77900) | Im:   +0.14193 (Fig.2:   +0.14210)
      F50  | Re:   +0.49240 (Fig.2:   +0.49240) | Im:   +0.05794 (Fig.2:   +0.05800)

========================================================================================
SECTION 3: COVARIANT O(eps^3) EOMS ONE-LOOP RESULTS & PARAMETER-FREE LET PREDICTIONS
========================================================================================
  Stable-Delta reality check (m_pi=450 MeV, mN=1.224, mD=1.485): max|Im piN|=4.34e-25, max|Im piD(Q^2>=0.04)|=4.16e-10, max|Im piD(all)|=5.55e-06
  Regime                       |          D0_lp(0) |            F21(0) |      LET F11-2F41 |   LET E2-2J3-D2/2
  ----------------------------------------------------------------------------------------------------------
  Complex pole zD=1.210-0.050i |  -2.9126 -1.0491i |  -48.627 +23.074i |  +1.0559 -0.4985i |  +0.1574 +0.0831i
  Real pole    mD=1.210 GeV    |  -2.5559 -1.5274i |  -46.033 +19.289i |  +0.8680 -0.3958i |  +0.1887 +0.0660i
  Real BW      mD=1.232 GeV    |  -2.7791 -1.6861i |  -48.189 +18.065i |  +0.9149 -0.3229i |  +0.1809 +0.0538i
  Lattice m_pi=169 MeV         |  -2.9419 -1.5555i |  -40.447 +20.652i |  +0.9088 -0.4644i |  +0.1819 +0.0774i
  Lattice m_pi=450 MeV (STAB)  |  -3.9692 +0.0000i |   -6.418  +0.000i |  -0.2582 +0.0000i |  +0.3764 -0.0000i

========================================================================================
SECTION 4: WEIGHTED vs UNWEIGHTED MATCHING, LOOP-INDEPENDENCE, & SCHEME RECONCILIATION
========================================================================================
  Large-Nc log cancellation in J'_N(0) (g_piND=3gA/2sqrt2): piN=-0.618863, piD=+0.618863, sum=-1.11e-16
  Roy-Steiner nucleon input (2411.13398): D^N(0)=-3.38(0.35), E0'_N=2.0974(0.2097), J'_N=0.6292(0.0360) GeV^-2
  Nucleon O(eps^3) Delta-ful loops (mD=1.210): D_lp=-0.2469 (piN=+0.5092, piD=-0.7561)
  Extracted Delta-ful nucleon LECs: c8^D=-3.339 GeV^-1, c9^D=-1.350 GeV^-1, d_g4^D=-0.1349 GeV^-3

  Exact affine linearity check |mid - 0.5*(wt+unwt)|: H=2.22e-16, curves=9.93e-16
  Matched Re D0(0) exact check:
    Mass-weighted (subleading O(1/Nc^2) choice): (Re zD/mN - 0.25)*D0(N) = -3.5139 (solved -3.5139)
    Unweighted    (arXiv:2004.02912 Eq. 26)    : (1 - 0.25)*D0(N)        = -2.5350 (solved -2.5350)
    Midpoint      (half-spread = 0.4894)     : -3.0244 (solved -3.0244)

  Loop-independence audit (rescaling entire 1-loop + EOMS CT by lambda_loop in [0, 0.5, 1, 2]):
    [Mass-weighted]
      lam=0.0 | H_D=+0.8637 | D0(0)= -3.5139 +0.1727i | E2(0)=+0.2488-0.0034i | D0(.25)-D0(0)=-0.1046-0.0043i
      lam=0.5 | H_D=+0.5629 | D0(0)= -3.5139 -0.4120i | E2(0)=+0.1608-0.0066i | D0(.25)-D0(0)=-0.1673+0.4658i
      lam=1.0 | H_D=+0.2620 | D0(0)= -3.5139 -0.9967i | E2(0)=+0.0729-0.0098i | D0(.25)-D0(0)=-0.2300+0.9359i
      lam=2.0 | H_D=-0.3398 | D0(0)= -3.5139 -2.1662i | E2(0)=-0.1031-0.0161i | D0(.25)-D0(0)=-0.3553+1.8761i
    [Unweighted   ]
      lam=0.0 | H_D=+0.6615 | D0(0)= -2.5350 +0.1323i | E2(0)=+0.2488-0.0034i | D0(.25)-D0(0)=-0.0768-0.0032i
      lam=0.5 | H_D=+0.3606 | D0(0)= -2.5350 -0.4524i | E2(0)=+0.1608-0.0066i | D0(.25)-D0(0)=-0.1395+0.4669i
      lam=1.0 | H_D=+0.0597 | D0(0)= -2.5350 -1.0372i | E2(0)=+0.0729-0.0098i | D0(.25)-D0(0)=-0.2021+0.9370i
      lam=2.0 | H_D=-0.5421 | D0(0)= -2.5350 -2.2067i | E2(0)=-0.1031-0.0161i | D0(.25)-D0(0)=-0.3275+1.8772i

  Imaginary-part decomposition at z_Delta [total = genuine 1-loop(H=0) + tree_zD(H)]:
    Mass-weighted: Im D0(0) = -0.9967 = loop(-1.0491) + tree_zD(+0.0524) [loop share = 95.2%]
    Unweighted   : Im D0(0) = -1.0372 = loop(-1.0491) + tree_zD(+0.0119) [loop share = 98.9%]
    Midpoint     : Im D0(0) = -1.0170 = loop(-1.0491) + tree_zD(+0.0322) [loop share = 97.0%]

  Renormalization-scheme reconciliation (both mass-weighted and unweighted core matching):
    Scheme-artifact shifts in pi-Delta D0_loop: mD-sub = +1.3457, ln(mD^2/mN^2) = +1.4822, sum = +2.8278
    [Mass-weighted core (c8*m_Delta) vs Scheme B_wt]
      Naive Scheme A  (unmatched mN-sub core)    : H_D=+0.7980 => D0(0) =  -6.1081 -0.8895i
      Scheme A'       (mD-sub piD core, mu=mN)   : H_D=+0.5199 => D0(0) =  -4.7624 -0.9451i
      Scheme A''      (symmetric mu_piD=mD core) : H_D=+0.2137 => D0(0) =  -3.2802 -1.0064i
      Both-baryons    (both at mu=mD core)       : H_D=+0.2971 => D0(0) =  -3.6839 -0.9897i
      Scheme B        (physical large-Nc match)  : H_D=+0.2620 => D0(0) =  -3.5139 -0.9967i
    [Unweighted core    (c8*m_N)     vs Scheme B_unwt]
      Naive Scheme A  (unmatched mN-sub core)    : H_D=+0.6105 => D0(0) =  -5.2007 -0.9270i
      Scheme A'       (mD-sub piD core, mu=mN)   : H_D=+0.3325 => D0(0) =  -3.8550 -0.9826i
      Scheme A''      (symmetric mu_piD=mD core) : H_D=+0.0262 => D0(0) =  -2.3729 -1.0439i
      Both-baryons    (both at mu=mD core)       : H_D=+0.0909 => D0(0) =  -2.6859 -1.0309i
      Scheme B        (physical large-Nc match)  : H_D=+0.0597 => D0(0) =  -2.5350 -1.0372i
  Symmetric-scale D0 loop cancellation: piN=-0.893-1.684i, piD(mD-sub,mu=mD)=+0.808+0.457i, sum=-0.085-1.227i
  Bare-Lagrangian counterterm shift invariance |F_orig(zD)-F_shifted(zD)| = 8.88e-16

  RG scale variation mu in [0.70, 0.93827, 1.210] GeV (re-matched):
    [Combined Midpoint]
      mu=0.70000 GeV: H_D=-0.1311 | D0(0)=-3.0244-0.9551i | E2(0)=+0.0729-0.0371i | D0(-0.25)=-3.3260-0.0186i
      mu=0.93827 GeV: H_D=+0.1608 | D0(0)=-3.0244-1.0170i | E2(0)=+0.0729-0.0098i | D0(-0.25)=-3.2405-0.0805i
      mu=1.21000 GeV: H_D=+0.4143 | D0(0)=-3.0244-1.0706i | E2(0)=+0.0729+0.0139i | D0(-0.25)=-3.1663-0.1342i
    [Mass-weighted    ]
      mu=0.70000 GeV: H_D=-0.0300 | D0(0)=-3.5139-0.9349i | E2(0)=+0.0729-0.0371i | D0(-0.25)=-3.8293+0.0010i
      mu=0.93827 GeV: H_D=+0.2620 | D0(0)=-3.5139-0.9967i | E2(0)=+0.0729-0.0098i | D0(-0.25)=-3.7438-0.0609i
      mu=1.21000 GeV: H_D=+0.5154 | D0(0)=-3.5139-1.0504i | E2(0)=+0.0729+0.0139i | D0(-0.25)=-3.6696-0.1146i
    [Unweighted Eq.26 ]
      mu=0.70000 GeV: H_D=-0.2322 | D0(0)=-2.5350-0.9754i | E2(0)=+0.0729-0.0371i | D0(-0.25)=-2.8226-0.0383i
      mu=0.93827 GeV: H_D=+0.0597 | D0(0)=-2.5350-1.0372i | E2(0)=+0.0729-0.0098i | D0(-0.25)=-2.7371-0.1002i
      mu=1.21000 GeV: H_D=+0.3132 | D0(0)=-2.5350-1.0909i | E2(0)=+0.0729+0.0139i | D0(-0.25)=-2.6629-0.1539i

  Cross-check across independent total (q+g) nucleon QCD datasets [WT | UNWT | MID]:
    Roy-Steiner (2411.13398, Primary): WT= -3.51 -1.00i | UNWT= -2.54 -1.04i | MID= -3.02 -1.02i | E2=+0.0729-0.0098i
    Lattice z-exp  (2310.08484)      : WT= -3.48 -1.00i | UNWT= -2.51 -1.04i | MID= -3.00 -1.02i | E2=+0.0736-0.0098i
    Lattice dipole (2310.08484)      : WT= -4.02 -0.98i | UNWT= -2.90 -1.02i | MID= -3.46 -1.00i | E2=+0.0606-0.0093i
    DDPM + Lattice (2602.19267)      : WT= -4.47 -0.96i | UNWT= -3.23 -1.01i | MID= -3.85 -0.98i | E2=+0.0499-0.0088i

========================================================================================
SECTION 5: FINAL COMPLEX POLE PREDICTIONS & COMPLETELY UNIFORM ERROR BUDGETS
========================================================================================

  [5A] COMBINED MIDPOINT PREDICTIONS (folding m_Delta/m_N-weighted vs unweighted MassWt spread):
  Quantity |   Central |   +-Tot |    QCD |   1/Nc | MassWt |   g,g1 | Chiral |   Pole
  -------------------------------------------------------------------------------------
  H1       |   +1.6935 |  0.8806 | 0.0792 | 0.2330 | 0.1011 | 0.2990 | 0.7844 | 0.0064
  H2       |   +0.4675 |  0.1900 | 0.0000 | 0.1240 | 0.0000 | 0.1227 | 0.0752 | 0.0030
  H3       |   -2.2990 |  1.7181 | 0.0217 | 0.3377 | 0.0000 | 0.5835 | 1.5801 | 0.0118
  H4       |   +1.7624 |  0.8782 | 0.2247 | 0.8193 | 0.1011 | 0.0908 | 0.1763 | 0.0032
  H5       |   -0.1706 |  1.4094 | 0.2793 | 0.7831 | 0.0834 | 0.6467 | 0.9327 | 0.0065
  H_D      |   +0.1608 |  0.3539 | 0.0647 | 0.1536 | 0.1011 | 0.0909 | 0.2810 | 0.0022
  Re D0    |   -3.0244 |  0.9435 | 0.3132 | 0.7433 | 0.4894 | 0.0000 | 0.0000 | 0.0018
  Im D0    |   -1.0170 |  0.3342 | 0.0129 | 0.0307 | 0.0202 | 0.1742 | 0.2823 | 0.0118
  Re D2    |   -0.1690 |  0.2730 | 0.0175 | 0.2724 | 0.0000 | 0.0000 | 0.0000 | 0.0000
  Im D2    |   -0.4046 |  0.1589 | 0.0007 | 0.0113 | 0.0000 | 0.1016 | 0.1212 | 0.0096
  Re D3    |   +8.6368 |  2.0551 | 0.0551 | 0.1190 | 0.0816 | 1.2402 | 1.6314 | 0.0118
  Im D3    |   -3.6087 |  1.0175 | 0.0023 | 0.0049 | 0.0034 | 0.2703 | 0.9809 | 0.0121
  Re E2    |   +0.0729 |  0.1739 | 0.0088 | 0.1690 | 0.0000 | 0.0135 | 0.0380 | 0.0007
  Im E2    |   -0.0098 |  0.0366 | 0.0004 | 0.0070 | 0.0000 | 0.0251 | 0.0256 | 0.0021
  Re J3    |   +0.0000 |  0.0500 | 0.0000 | 0.0500 | 0.0000 | 0.0000 | 0.0000 | 0.0000
  Im J3    |   +0.0547 |  0.0198 | 0.0000 | 0.0021 | 0.0000 | 0.0128 | 0.0149 | 0.0012
  Re E0'   |   +1.8751 |  0.6895 | 0.1654 | 0.6550 | 0.0000 | 0.0462 | 0.1297 | 0.0036
  Im E0'   |   +0.8009 |  0.2253 | 0.0068 | 0.0271 | 0.0000 | 0.0501 | 0.2178 | 0.0038
  Re J1'   |   +0.6292 |  0.1006 | 0.0360 | 0.0940 | 0.0000 | 0.0000 | 0.0000 | 0.0000
  Im J1'   |   +0.1984 |  0.0569 | 0.0012 | 0.0037 | 0.0006 | 0.0154 | 0.0546 | 0.0008
  Re D0'   |   -3.4686 |  3.0775 | 0.0376 | 0.0811 | 0.0556 | 1.7328 | 2.5409 | 0.0309
  Im D0'   |   -3.3370 |  0.9541 | 0.0016 | 0.0034 | 0.0023 | 0.2950 | 0.9068 | 0.0316
  Re rE2   |   +0.4381 |  0.1611 | 0.0386 | 0.1530 | 0.0000 | 0.0108 | 0.0303 | 0.0008
  Im rE2   |   +0.1871 |  0.0526 | 0.0016 | 0.0063 | 0.0000 | 0.0117 | 0.0509 | 0.0009
  Re F11   |   -1.9441 |  0.6469 | 0.0000 | 0.6000 | 0.0000 | 0.0812 | 0.2278 | 0.0045
  Im F11   |   -1.1552 |  0.3551 | 0.0000 | 0.0248 | 0.0000 | 0.1633 | 0.3139 | 0.0170
  Re F20   |   -3.7004 |  1.2877 | 0.3832 | 1.1277 | 0.4894 | 0.0000 | 0.0000 | 0.0018
  Im F20   |   -2.6354 |  0.7941 | 0.0158 | 0.0466 | 0.0202 | 0.3044 | 0.7309 | 0.0293
  Re F21   |  -48.6273 | 12.3395 | 0.0000 | 0.0000 | 0.0000 | 7.4412 | 9.8431 | 0.0693
  Im F21   |  +23.0739 |  6.4993 | 0.0000 | 0.0000 | 0.0000 | 1.7051 | 6.2713 | 0.0688
  Re F41   |   -1.5000 |  0.3000 | 0.0000 | 0.3000 | 0.0000 | 0.0000 | 0.0000 | 0.0000
  Im F41   |   -0.3284 |  0.1187 | 0.0000 | 0.0124 | 0.0000 | 0.0770 | 0.0892 | 0.0073
  Re F50   |   -0.1268 |  0.2047 | 0.0131 | 0.2043 | 0.0000 | 0.0000 | 0.0000 | 0.0000
  Im F50   |   -0.3035 |  0.1191 | 0.0005 | 0.0084 | 0.0000 | 0.0762 | 0.0909 | 0.0072

  [5B] SIDE-BY-SIDE PRESCRIPTION BREAKDOWN (all quantities affected by Condition 3 mass weighting):
  Quantity |    Weighted (mD/mN) |  Unweighted (Eq.26) |   Combined Midpoint | HalfSpread
  ----------------------------------------------------------------------------------------
  H1       |   +1.7946 +- 0.8758 |   +1.5924 +- 0.8739 |   +1.6935 +- 0.8806 |     0.1011
  H2       |   +0.4675 +- 0.1900 |   +0.4675 +- 0.1900 |   +0.4675 +- 0.1900 |     0.0000
  H3       |   -2.2990 +- 1.7181 |   -2.2990 +- 1.7181 |   -2.2990 +- 1.7181 |     0.0000
  H4       |   +1.6613 +- 0.8738 |   +1.8635 +- 0.8712 |   +1.7624 +- 0.8782 |     0.1011
  H5       |   -0.2540 +- 1.4074 |   -0.0872 +- 1.4065 |   -0.1706 +- 1.4094 |     0.0834
  H_D      |   +0.2620 +- 0.3413 |   +0.0597 +- 0.3373 |   +0.1608 +- 0.3539 |     0.1011
  Re D0    |   -3.5139 +- 0.8276 |   -2.5350 +- 0.7883 |   -3.0244 +- 0.9435 |     0.4894
  Im D0    |   -0.9967 +- 0.3292 |   -1.0372 +- 0.3381 |   -1.0170 +- 0.3342 |     0.0202
  Re D3    |   +8.7184 +- 2.0538 |   +8.5552 +- 2.0533 |   +8.6368 +- 2.0551 |     0.0816
  Im D3    |   -3.6121 +- 1.0184 |   -3.6054 +- 1.0166 |   -3.6087 +- 1.0175 |     0.0034
  Im E0'   |   +0.8009 +- 0.2253 |   +0.8009 +- 0.2253 |   +0.8009 +- 0.2253 |     0.0000
  Im J1'   |   +0.1978 +- 0.0567 |   +0.1990 +- 0.0570 |   +0.1984 +- 0.0569 |     0.0006
  Re D0'   |   -3.4130 +- 3.0771 |   -3.5243 +- 3.0769 |   -3.4686 +- 3.0775 |     0.0556
  Im D0'   |   -3.3347 +- 0.9535 |   -3.3393 +- 0.9547 |   -3.3370 +- 0.9541 |     0.0023
  Re F20   |   -4.1899 +- 1.2083 |   -3.2110 +- 1.1757 |   -3.7004 +- 1.2877 |     0.4894
  Im F20   |   -2.6152 +- 0.7889 |   -2.6556 +- 0.7988 |   -2.6354 +- 0.7941 |     0.0202

  Complex-pole shift (fixed matched LECs H):
    Combined Midpoint: zD=-3.0244-1.0170i | real(1.210)=-2.6677-1.5274i (shift=-0.3567+0.5104i) | BW(1.232)=-2.9050-1.6861i
    Mass-weighted    : zD=-3.5139-0.9967i | real(1.210)=-3.1572-1.5274i (shift=-0.3567+0.5306i) | BW(1.232)=-3.4034-1.6861i
    Unweighted Eq.26 : zD=-2.5350-1.0372i | real(1.210)=-2.1783-1.5274i (shift=-0.3567+0.4902i) | BW(1.232)=-2.4067-1.6861i

  Spacelike pole form factors F_ij(Q^2; zD) & D0(Q^2; zD) [Combined Midpoint, 0 <= Q^2 <= 0.25 GeV^2]:
    Q^2 = 0.00 GeV^2:
      F10 : Re =  +1.0000 +- 0.0000 | Im =  +0.0000 +- 0.0000
      F11 : Re =  -1.9441 +- 0.6469 | Im =  -1.1552 +- 0.3551
      F20 : Re =  -3.7004 +- 1.2877 | Im =  -2.6354 +- 0.7941
      F21 : Re = -48.6273 +- 12.3395 | Im = +23.0739 +- 6.4993
      F40 : Re =  +1.5000 +- 0.0000 | Im =  +0.0000 +- 0.0000
      F41 : Re =  -1.5000 +- 0.3000 | Im =  -0.3284 +- 0.1187
      F50 : Re =  -0.1268 +- 0.2047 | Im =  -0.3035 +- 0.1191
      D0  : Re =  -3.0244 +- 0.9435 | Im =  -1.0170 +- 0.3342 [wt: -3.51-1.00i, unwt: -2.54-1.04i]
    Q^2 = 0.01 GeV^2:
      F10 : Re =  +0.9910 +- 0.0072 | Im =  -0.0028 +- 0.0009
      F11 : Re =  -1.8940 +- 0.6496 | Im =  -1.1560 +- 0.3554
      F20 : Re =  -3.5780 +- 1.2887 | Im =  -2.6109 +- 0.7883
      F21 : Re = -46.2457 +- 11.6616 | Im = +22.8731 +- 6.4388
      F40 : Re =  +1.4818 +- 0.0045 | Im =  -0.0034 +- 0.0010
      F41 : Re =  -1.4750 +- 0.3002 | Im =  -0.3238 +- 0.1179
      F50 : Re =  -0.1206 +- 0.2047 | Im =  -0.3015 +- 0.1188
      D0  : Re =  -2.9927 +- 0.9450 | Im =  -0.9832 +- 0.3253 [wt: -3.48-0.96i, unwt: -2.50-1.00i]
    Q^2 = 0.04 GeV^2:
      F10 : Re =  +0.9640 +- 0.0287 | Im =  -0.0114 +- 0.0037
      F11 : Re =  -1.7344 +- 0.6615 | Im =  -1.1605 +- 0.3568
      F20 : Re =  -3.2657 +- 1.3011 | Im =  -2.5340 +- 0.7700
      F21 : Re = -40.8922 +- 10.1438 | Im = +22.4578 +- 6.3142
      F40 : Re =  +1.4281 +- 0.0179 | Im =  -0.0143 +- 0.0043
      F41 : Re =  -1.4003 +- 0.3033 | Im =  -0.3096 +- 0.1155
      F50 : Re =  -0.1015 +- 0.2049 | Im =  -0.2957 +- 0.1177
      D0  : Re =  -2.9321 +- 0.9539 | Im =  -0.8771 +- 0.2977 [wt: -3.42-0.86i, unwt: -2.44-0.90i]
    Q^2 = 0.09 GeV^2:
      F10 : Re =  +0.9183 +- 0.0646 | Im =  -0.0268 +- 0.0085
      F11 : Re =  -1.4410 +- 0.6936 | Im =  -1.1742 +- 0.3607
      F20 : Re =  -2.8564 +- 1.3401 | Im =  -2.3982 +- 0.7377
      F21 : Re = -35.4412 +- 8.5809 | Im = +22.0938 +- 6.2059
      F40 : Re =  +1.3406 +- 0.0404 | Im =  -0.0347 +- 0.0103
      F41 : Re =  -1.2770 +- 0.3165 | Im =  -0.2838 +- 0.1114
      F50 : Re =  -0.0676 +- 0.2058 | Im =  -0.2864 +- 0.1161
      D0  : Re =  -2.9070 +- 0.9771 | Im =  -0.6877 +- 0.2506 [wt: -3.40-0.67i, unwt: -2.41-0.71i]
    Q^2 = 0.16 GeV^2:
      F10 : Re =  +0.8525 +- 0.1150 | Im =  -0.0507 +- 0.0159
      F11 : Re =  -0.9721 +- 0.7640 | Im =  -1.1966 +- 0.3671
      F20 : Re =  -2.4120 +- 1.4150 | Im =  -2.1995 +- 0.6909
      F21 : Re = -31.6418 +- 7.3959 | Im = +21.7010 +- 6.0925
      F40 : Re =  +1.2221 +- 0.0728 | Im =  -0.0677 +- 0.0200
      F41 : Re =  -1.1083 +- 0.3498 | Im =  -0.2440 +- 0.1055
      F50 : Re =  -0.0177 +- 0.2082 | Im =  -0.2740 +- 0.1140
      D0  : Re =  -2.9817 +- 1.0198 | Im =  -0.4077 +- 0.1887 [wt: -3.48-0.39i, unwt: -2.48-0.43i]
    Q^2 = 0.25 GeV^2:
      F10 : Re =  +0.7650 +- 0.1802 | Im =  -0.0853 +- 0.0264
      F11 : Re =  -0.2667 +- 0.8924 | Im =  -1.1659 +- 0.3607
      F20 : Re =  -1.9754 +- 1.5298 | Im =  -1.9470 +- 0.6333
      F21 : Re = -30.2650 +- 6.7810 | Im = +20.0621 +- 5.6320
      F40 : Re =  +1.0771 +- 0.1170 | Im =  -0.1153 +- 0.0338
      F41 : Re =  -0.9014 +- 0.4117 | Im =  -0.1893 +- 0.0990
      F50 : Re =  +0.0491 +- 0.2134 | Im =  -0.2592 +- 0.1116
      D0  : Re =  -3.2405 +- 1.0905 | Im =  -0.0805 +- 0.1410 [wt: -3.74-0.06i, unwt: -2.74-0.10i]

  Spacelike D0(Q^2; zD), F20(Q^2; zD), & F10(Q^2; zD) side-by-side (Mass-weighted vs Unweighted):
      Q^2 |        D0_wt(Q^2) |      D0_unwt(Q^2) |  D0_wt(Q2)-D0_wt(0) |  D0_un(Q2)-D0_un(0)
    --------------------------------------------------------------------------------------
     0.00 |  -3.5139 -0.9967i |  -2.5350 -1.0372i |  +0.0000 +0.0000i   |  +0.0000 +0.0000i
     0.01 |  -3.4827 -0.9630i |  -2.5027 -1.0034i |  +0.0312 +0.0337i   |  +0.0323 +0.0338i
     0.04 |  -3.4237 -0.8569i |  -2.4404 -0.8972i |  +0.0901 +0.1398i   |  +0.0946 +0.1400i
     0.09 |  -3.4014 -0.6677i |  -2.4125 -0.7077i |  +0.1124 +0.3291i   |  +0.1225 +0.3295i
     0.16 |  -3.4800 -0.3879i |  -2.4833 -0.4276i |  +0.0339 +0.6088i   |  +0.0517 +0.6096i
     0.25 |  -3.7438 -0.0609i |  -2.7371 -0.1002i |  -0.2300 +0.9359i   |  -0.2021 +0.9370i
      Q^2 |       F20_wt(Q^2) |     F20_unwt(Q^2) |         F10_wt(Q^2) |       F10_unwt(Q^2)
    --------------------------------------------------------------------------------------
     0.00 |  -4.1899 -2.6152i |  -3.2110 -2.6556i |  +1.0000 +0.0000i   |  +1.0000 +0.0000i
     0.01 |  -4.0675 -2.5907i |  -3.0886 -2.6312i |  +0.9919 -0.0028i   |  +0.9902 -0.0028i
     0.04 |  -3.7551 -2.5138i |  -2.7762 -2.5543i |  +0.9674 -0.0113i   |  +0.9607 -0.0116i
     0.09 |  -3.3458 -2.3780i |  -2.3669 -2.4184i |  +0.9258 -0.0265i   |  +0.9108 -0.0271i
     0.16 |  -2.9014 -2.1793i |  -1.9226 -2.2197i |  +0.8658 -0.0502i   |  +0.8391 -0.0513i
     0.25 |  -2.4648 -1.9268i |  -1.4860 -1.9672i |  +0.7858 -0.0844i   |  +0.7441 -0.0861i

  Pion-mass evolution with quark-mass-independent LECs (fixed mN_ren=mN_ph, F_0=F_ph, mu=mN_ph):
    [Combined Midpoint LECs]
    Ensemble                 |            D0(0) |    E2(0) |    J3(0) |   E0p(0) |   J1p(0) |          F21(0) |         D3(0)
    --------------------------------------------------------------------------------------------------------------------
    Physical pole 139.6 MeV  |  -3.024 -1.017i |   +0.073 |   +0.000 |   +1.875 |   +0.629 |  -48.63+23.07i |  +8.64-3.61i
    Lattice       169   MeV  |  -3.076 -1.555i |   +0.185 |   -0.033 |   +1.724 |   +0.595 |  -40.45+20.65i |  +7.23-3.20i
    Lattice       450   MeV  |  -4.258 +0.000i |   +1.409 |   -0.212 |   +0.802 |   +0.397 |   -6.42 +0.00i |  +1.29-0.00i
    [Mass-weighted LECs    ]
    Ensemble                 |            D0(0) |    E2(0) |    J3(0) |   E0p(0) |   J1p(0) |          F21(0) |         D3(0)
    --------------------------------------------------------------------------------------------------------------------
    Physical pole 139.6 MeV  |  -3.514 -0.997i |   +0.073 |   -0.000 |   +1.875 |   +0.629 |  -48.63+23.07i |  +8.72-3.61i
    Lattice       169   MeV  |  -3.580 -1.555i |   +0.185 |   -0.033 |   +1.724 |   +0.595 |  -40.45+20.65i |  +7.31-3.20i
    Lattice       450   MeV  |  -4.859 +0.000i |   +1.409 |   -0.212 |   +0.802 |   +0.399 |   -6.42 +0.00i |  +1.39-0.00i
    [Unweighted Eq.26 LECs ]
    Ensemble                 |            D0(0) |    E2(0) |    J3(0) |   E0p(0) |   J1p(0) |          F21(0) |         D3(0)
    --------------------------------------------------------------------------------------------------------------------
    Physical pole 139.6 MeV  |  -2.535 -1.037i |   +0.073 |   +0.000 |   +1.875 |   +0.629 |  -48.63+23.07i |  +8.56-3.61i
    Lattice       169   MeV  |  -2.573 -1.555i |   +0.185 |   -0.033 |   +1.724 |   +0.595 |  -40.45+20.65i |  +7.15-3.20i
    Lattice       450   MeV  |  -3.657 +0.000i |   +1.409 |   -0.212 |   +0.802 |   +0.394 |   -6.42 +0.00i |  +1.19-0.00i

========================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 62.14 s.
HEADLINE COMBINED RESULT : D_0(0; z_Delta) = (-3.02 +- 0.94) + i (-1.02 +- 0.33)
  Mass-weighted choice   : D_0(0; z_Delta) = (-3.51 +- 0.83) + i (-1.00 +- 0.33)  [Re D0 = (Re zD/mN - 0.25)*D0(N)]
  Unweighted (Eq. 26)    : D_0(0; z_Delta) = (-2.54 +- 0.79) + i (-1.04 +- 0.34)  [Re D0 = (1 - 0.25)*D0(N)]
PARAMETER-FREE LOOP LET  : F11(0)-2*F41(0) = +1.0559 -0.4985i
========================================================================================
```

## Sources

All 19 sources listed below were directly retrieved and inspected from their arXiv source archives:

1. H. Alharazin, E. Epelbaum, J. Gegelia, U.-G. Meißner, and B.-D. Sun, *Gravitational form factors of the delta resonance in chiral EFT*, Eur. Phys. J. C **82**, 907 (2022), [arXiv:2209.01233](https://arxiv.org/abs/2209.01233), DOI: `10.1140/epjc/s10052-022-10882-0`.
2. H. Alharazin and J. Yu. Panteleeva, *Reconstruction of gravitational form factors using generative machine learning*, Phys. Rev. D **113**, 116007 (2026), [arXiv:2602.19267](https://arxiv.org/abs/2602.19267).
3. H. Alharazin, *Gravitational form factors of the nucleon and one pion graviproduction in chiral EFT*, Phys. Rev. D **109**, 016009 (2024), [arXiv:2312.09675](https://arxiv.org/abs/2312.09675), DOI: `10.1103/PhysRevD.109.016009`.
4. H. Alharazin, D. Djukanovic, J. Gegelia, and M. V. Polyakov, *Chiral theory of nucleons and pions in the presence of an external gravitational field*, Phys. Rev. D **102**, 076023 (2020), [arXiv:2006.05890](https://arxiv.org/abs/2006.05890), DOI: `10.1103/PhysRevD.102.076023`.
5. J.-Y. Kim and B.-D. Sun, *Gravitational form factors of a baryon with spin-3/2*, Eur. Phys. J. C **81**, 85 (2021), [arXiv:2011.00292](https://arxiv.org/abs/2011.00292), DOI: `10.1140/epjc/s10052-021-08852-z`.
6. J. Yu. Panteleeva and M. V. Polyakov, *Quadrupole pressure and shear forces inside baryons in the large $N_c$ limit*, Phys. Lett. B **809**, 135707 (2020), [arXiv:2004.02912](https://arxiv.org/abs/2004.02912), DOI: `10.1016/j.physletb.2020.135707`.
7. I. A. Perevalova, M. V. Polyakov, and P. Schweitzer, *On LHCb pentaquarks as a baryon-$\psi(2S)$ bound state: prediction of isospin-$3/2$ pentaquarks with hidden charm*, Phys. Rev. D **94**, 054024 (2016), [arXiv:1607.07008](https://arxiv.org/abs/1607.07008), DOI: `10.1103/PhysRevD.94.054024`.
8. S. Cotogno, C. Lorcé, P. Lowdon, and M. Morales, *Covariant multipole expansion of local currents for massive states of any spin*, Phys. Rev. D **101**, 056016 (2020), [arXiv:1912.08749](https://arxiv.org/abs/1912.08749), DOI: `10.1103/PhysRevD.101.056016`.
9. S. Cotogno, C. Lorcé, and P. Lowdon, *Poincaré constraints on the gravitational form factors for massive states with arbitrary spin*, Phys. Rev. D **100**, 045003 (2019), [arXiv:1905.11969](https://arxiv.org/abs/1905.11969), DOI: `10.1103/PhysRevD.100.045003`.
10. D. A. Pefkou, D. C. Hackett, and P. E. Shanahan, *Gluon gravitational structure of hadrons of different spin*, Phys. Rev. D **105**, 054509 (2022), [arXiv:2107.10368](https://arxiv.org/abs/2107.10368), DOI: `10.1103/PhysRevD.105.054509`.
11. D. C. Hackett, D. A. Pefkou, and P. E. Shanahan, *Gravitational form factors of the proton from lattice QCD*, Phys. Rev. Lett. **132**, 251904 (2024), [arXiv:2310.08484](https://arxiv.org/abs/2310.08484), DOI: `10.1103/PhysRevLett.132.251904`.
12. X.-H. Cao, F.-K. Guo, Q.-Z. Li, and D.-L. Yao, *Dispersive determination of nucleon gravitational form factors*, [arXiv:2411.13398](https://arxiv.org/abs/2411.13398).
13. X.-H. Cao, F.-K. Guo, Q.-Z. Li, B.-W. Wu, and D.-L. Yao, *Gravitational form factors of pions, kaons and nucleons from dispersion relations*, Eur. Phys. J. Spec. Top. (2025), [arXiv:2507.05375](https://arxiv.org/abs/2507.05375), DOI: `10.1140/epjs/s11734-025-02025-9`.
14. Z. Dehghan, K. Azizi, and U. Özdem, *Gravitational form factors of the $\Delta$ baryon via QCD sum rules*, Phys. Rev. D **108**, 094037 (2023), [arXiv:2307.14880](https://arxiv.org/abs/2307.14880).
15. D. Fu, B.-D. Sun, and Y. Dong, *Electromagnetic and gravitational form factors of $\Delta$ resonance in a covariant quark-diquark approach*, Phys. Rev. D **105**, 096002 (2022), [arXiv:2201.08059](https://arxiv.org/abs/2201.08059).
16. J. Wang, D. Fu, and Y. Dong, *Form factors of $\Delta(1232)$ and the electromagnetic $N-\Delta$ transition*, [arXiv:2602.19480](https://arxiv.org/abs/2602.19480).
17. H.-J. Lee, K.-H. Hong, J.-Y. Kim, and H.-C. Kim, *Transverse distributions of the energy-momentum tensor for a spin-$3/2$ baryon*, [arXiv:2608.09242](https://arxiv.org/abs/2608.09242).
18. H. Alharazin, B.-D. Sun, E. Epelbaum, J. Gegelia, and U.-G. Meißner, *Local spatial densities for composite spin-3/2 systems*, JHEP **02**, 163 (2023), [arXiv:2212.11505](https://arxiv.org/abs/2212.11505).
19. J. Gegelia and M. V. Polyakov, *A bound on the nucleon Druck-term from chiral EFT in curved space-time and mechanical stability conditions*, Phys. Lett. B **820**, 136572 (2021), [arXiv:2104.13954](https://arxiv.org/abs/2104.13954), DOI: `10.1016/j.physletb.2021.136572`.

## Comparison with known results

A GitHub search of `OpenRSI-Foundation/physics-commons` for `PC-6689` / `PC-006689` finds only our own earlier submission (Issue `#15015`), which this revision updates; no independent prior Physics Commons submissions exist.

| Study / Approach | $\Delta$ Treatment | $D_0(0)$ | $\mathcal{E}_2(0)$ | $\mathcal{J}_3(0)$ | $D_2(0)$ | $D_3(0)$ | $\langle r_E^2\rangle\;[\mathrm{fm}^2]$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **This work (Combined midpoint)** ($\mathcal{O}(\epsilon^3)$ $\chi$EFT, Roy–Steiner + large-$N_c$) | **Complex pole** $z_\Delta=(1.210-0.050i)\,\mathrm{GeV}$ | **$-3.02(94) - 1.02(33)i$** | $+0.073(174) - 0.010(37)i$ | $0.000(50) + 0.055(20)i$ | $-0.17(27) - 0.40(16)i$ | $+8.64(2.06) - 3.61(1.02)i$ | $0.44(16) + 0.19(5)i$ |
| **This work (Mass-weighted choice)** ($\mathrm{Re}\,D_0 = (\frac{\mathrm{Re}\,z_\Delta}{m_N}-0.25)D_0^N$) | Complex pole $z_\Delta$ | $-3.51(83) - 1.00(33)i$ | $+0.073(174) - 0.010(37)i$ | $0.000(50) + 0.055(20)i$ | $-0.17(27) - 0.40(16)i$ | $+8.72(2.05) - 3.61(1.02)i$ | $0.44(16) + 0.19(5)i$ |
| **This work (Unweighted `2004.02912` Eq. 26)** ($\mathrm{Re}\,D_0 = 0.75\,D_0^N$) | Complex pole $z_\Delta$ | $-2.54(79) - 1.04(34)i$ | $+0.073(174) - 0.010(37)i$ | $0.000(50) + 0.055(20)i$ | $-0.17(27) - 0.40(16)i$ | $+8.56(2.05) - 3.61(1.02)i$ | $0.44(16) + 0.19(5)i$ |
| **This work (same midpoint LECs, real $m_\Delta=1.210\,\mathrm{GeV}$)** | Real pole mass (above $\pi N$ cut) | $-2.67 - 1.53i$ (`-3.16` wt / `-2.18` unwt) | — | — | — | — | — |
| **This work (Lattice `2310.08484` $z$-exp input)** | Complex pole $z_\Delta$ | $-3.00 - 1.02i$ (`-3.48` wt / `-2.51` unwt) | $+0.074 - 0.010i$ | — | — | — | — |
| **This work (Lattice `2310.08484` dipole input)** | Complex pole $z_\Delta$ | $-3.46 - 1.00i$ (`-4.02` wt / `-2.90` unwt) | $+0.061 - 0.009i$ | — | — | — | — |
| **This work (DDPM `2602.19267` input)** | Complex pole $z_\Delta$ | $-3.85 - 0.98i$ (`-4.47` wt / `-3.23` unwt) | $+0.050 - 0.009i$ | — | — | — | — |
| Alharazin *et al.* `2209.01233` (Fig. 2, $Q^2=0.001\,\mathrm{GeV}^2$) | Real $m_\Delta=1.210$, $h_i=0$, $g=g_1=1$ | $-1.00 - 0.83i$ (loop only, unfixed $h_i$) | — | — | — | — | — |
| Kim & Sun `2011.00292` (Skyrme soliton, NLO masses) | Stable real soliton | $-3.53$ ($D_0^N=-3.63$) | $+0.34$ | $0$ | $-0.20$ | $+0.24$ | $0.64$ |
| Panteleeva–Polyakov `2004.02912` / Perevalova *et al.* `1607.07008` (Skyrme, LO mass) | Stable real soliton | $-2.65$ ($d_1=-3.31$; LO $D_0=-3.58$) | — | $0$ | $0$ ($\mathcal{D}_2=0$) | — ($\mathcal{D}_3=-0.38$) | $0.64$ |
| Dehghan, Azizi & Özdem `2307.14880` (QCD sum rules) | Stable real Borel pole ($1.23\,\mathrm{GeV}$) | $-2.71(34)$ | $-0.18(3)$ | $-0.17(3)$ | $-0.17(3)$ | $+0.26(4)$ | $0.67(4)$ |
| Fu, Sun & Dong `2201.08059` (point-like quark-diquark) | Stable bound state | $+0.986$ (wrong sign) | — | — | — | — | $0.53$ (`2602.19480`: $0.62$) |
| Wang, Fu & Dong `2602.19480` (pion-dressed quark-diquark) | Stable dressed state | $-4.11$ | — | — | — | — | $0.92$ |
| Pefkou, Hackett & Shanahan `2107.10368` (Lattice, **gluon-only**) | Stable $\Delta$, $m_\pi = 450\,\mathrm{MeV}$ | $-1.80(69)$ [tripole] / $+0.9(1.5)$ [$z$-exp] (gluon only) | — | — | — | — | $0.150(26)$ (gluon only) |

Four quantitative lessons emerge from this comparison:
1. **Transparency on $\mathrm{Re}\,D_0(0)$—set by matching, NOT independent soliton-model support:** As shown analytically and verified numerically in Section 4, $\mathrm{Re}\,D_0(0)$ is set directly by the large-$N_c$ matching condition—giving $\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = (\mathrm{Re}\,z_\Delta/m_N - 0.25)\,D_0^N(0) = -3.51 \pm 0.83$ in the $m_\Delta/m_N$-weighted prescription and $\mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = 0.75\,D_0^N(0) = -2.54 \pm 0.79$ in the unweighted `arXiv:2004.02912` Eq. (26) prescription, with combined estimate $-3.02 \pm 0.94$—and **does not depend on the covariant one-loop calculation** (the real loop contribution at $t=0$ is absorbed into $H_D^R$). Consequently, the proximity of $\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = -3.51$ to Kim & Sun's NLO-mass Skyrme value ($-3.53$, `2011.00292`) and of $\mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = -2.54$ to Panteleeva–Polyakov / Perevalova *et al.*'s LO-mass Skyrme value ($-2.65$, `2004.02912`/`1607.07008`) reflects the use of the **same large-$N_c$ soliton relation and mass-weighting choice** fed by $D_0^N(0) \approx -3.4$, and **must not be treated as independent dynamical support**. Independent non-soliton calculations—QCD sum rules (`2307.14880`: $-2.71 \pm 0.34$) and the pion-dressed quark-diquark model (`2602.19480`: $-4.11$, whereas omitting pion dressing in `2201.08059` gave the unphysical positive value $+0.986$)—bracket our combined band $-3.02 \pm 0.94$.
2. **Genuine one-loop predictions for $\mathrm{Im}\,D_0(0)$ and second-sheet pole continuation:** Unlike all bound-state models (Skyrme, QCD sum rules, quark-diquark) and heavy-pion lattice QCD, covariant $\chi$EFT predicts the complex pole residue directly. Over $95\%$–$99\%$ of $\mathrm{Im}\,D_0(0) = -1.02 \pm 0.33$ ($-1.00$ wt / $-1.04$ unwt) originates from the genuine second-sheet one-loop discontinuity $\mathrm{Im}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0) = -1.049$, and it is nearly insensitive to the mass-weighting ambiguity ($\pm 0.020$). Evaluating on the second Riemann sheet at $z_\Delta = (1.210 - 0.050i)\,\mathrm{GeV}$ rather than on the real axis above the $\pi N$ cut ($m_\Delta = 1.210\,\mathrm{GeV}$) shifts $D_0(0)$ by $-0.36 + 0.51i$ (midpoint; $-0.36 + 0.53i$ wt; $-0.36 + 0.49i$ unwt), cutting $|\mathrm{Im}\,D_0(0)|$ from $1.53$ to $1.02 \pm 0.33$.
3. **Genuine one-loop predictions for $\mathcal{E}_2(0)$, chiral IR enhancement of $F_{2,1}(0)$ and $D_3(0)$, and spacelike $Q^2$-variation:** Via our parameter-free multipole low-energy theorem, the one-loop amplitude shifts $\mathrm{Re}\,\mathcal{E}_2(0)$ from its tree-level matched value $+0.249$ down to $+0.073 \pm 0.174$ (lying between Skyrme $+0.34$ and QCD sum rules $-0.18(3)$, completely invariant under Condition 3 mass weighting). Likewise, our parameter-free $F_{2,1}(0) = (-48.6 \pm 12.3) + (23.1 \pm 6.5)i$ and loop-dominated $D_3(0) = (+8.64 \pm 2.06) - (3.61 \pm 1.02)i$ are far larger in magnitude than the Skyrme ($D_3(0) = +0.24$) and QCD sum-rule ($+0.26 \pm 0.04$) values due to the genuine chiral infrared divergence $F_{2,1}(0) \sim \mathcal{O}(m_N^3/(F_\pi^2 M_\pi))$ (`2209.01233` Eq. (20)), confirmed by our pion-mass evolution where raising $m_\pi$ to $450\,\mathrm{MeV}$ shrinks $|F_{2,1}(0)|$ by $7.6\times$ (to $-6.42$) and $D_3(0)$ to $+1.29$. Finally, the spacelike $Q^2$-variation $D_0(Q^2) - D_0(0)$ ($-0.23 + 0.94i$ wt vs $-0.20 + 0.94i$ unwt at $Q^2 = 0.25\,\mathrm{GeV}^2$) is a robust one-loop prediction nearly independent of the mass-weighting choice.
4. **Consistency with $m_\pi = 450\,\mathrm{MeV}$ gluon-only lattice QCD (`2107.10368`):** Evolving our quark-mass-independent LECs to the stable-$\Delta$ lattice kinematics ($m_\pi = 450\,\mathrm{MeV}$, $m_N = 1.224\,\mathrm{GeV}$, $m_\Delta = 1.485\,\mathrm{GeV}$) yields strictly real form factors (`max|Im piN| = 4.34e-25`), total $D_0(0) = -4.26$ (combined midpoint; $-4.86$ wt, $-3.66$ unwt), and $\mathcal{E}'_0(0) = 0.802\,\mathrm{GeV}^{-2}$ ($\langle r_E^2\rangle = 0.187\,\mathrm{fm}^2$). Comparing with the `2107.10368` Table VI & VII gluon-only tripole values $D_{0,g}^\Delta(0) = -1.80(69)$ (modified $z$-expansion: $+0.9(1.5)$) and $\langle r_{\Delta,g}^2\rangle = 0.150(26)\,\mathrm{fm}^2$ implies a gluon share of $\sim 42\%$ ($37\%$ wt to $49\%$ unwt) of the total $D$-term at $m_\pi = 450\,\mathrm{MeV}$, consistent with the lattice gluon momentum fraction $A_g^\Delta(0) = 0.393(36)$, while noting that $m_\pi = 450\,\mathrm{MeV}$ sits near the upper boundary of $\mathcal{O}(\epsilon^3)$ SSE applicability where $\mathcal{O}(m_\pi^2)$ higher-order quark-mass terms become significant.
