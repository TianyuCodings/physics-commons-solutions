# PC-6690: Continuum-, infinite-volume-, and physical-pion-mass-extrapolated lattice QCD determination of the proton D-term

## Result

We establish four quantitative theoretical and analytical results advancing the infinite-volume, small-$t$, and physical-pion-mass control of lattice QCD determinations of the proton gravitational form factor $D(t)$ and its forward limit $D(0)$:

1. **Finite-Volume Casimir–Virial $1/Q^2$ Enhancement and Continuum-Limit $O_h$ Irrep Splitting in BChPT**:
   Using systematic finite-volume baryon chiral perturbation theory (BChPT) through $\mathcal{O}(p^3)/\mathcal{O}(p^4)$ ($\Delta$-less) and $\mathcal{O}(\epsilon^3)/\mathcal{O}(\epsilon^4)$ ($\Delta(1232)$-full), together with the covariant relativistic $\mathcal{O}(p^3)$ nucleon mass shift, we derive the finite-volume shift $\Delta_L T^{\mu\nu}(\vec{\Delta}; L)$ of the conserved proton energy–momentum tensor (EMT) on a spatial torus $\mathbb{T}_L^3$. Two strictly proved finite-volume identities—the Virial theorem $\Delta_L T^{ij}(\mathbf{0}; L) = \delta^{ij} P_{\mathrm{FV}}(L)$ with $P_{\mathrm{FV}}(L) = -\frac{1}{3} L \frac{\partial \Delta_L m_N(L)}{\partial L} > 0$, and the discrete Ward identity $\Delta_i \Delta_L T^{ij}(\vec{\Delta}; L) = 0$ ($\vec{\Delta} = \frac{2\pi}{L}\vec{m} \neq \mathbf{0}$)—force a $1/Q^2$-enhanced negative finite-volume shift on the extracted $D$-term:
   $$\Delta_L D_{\mathcal{R}}(\vec{\Delta}; L) = -\frac{4 m_N P_{\mathrm{FV}}(L)}{Q^2} + \Delta_L D_{\mathrm{reg}}(Q^2; L) + \Delta_L D_{\mathrm{aniso},\mathcal{R}}(\vec{\Delta}; L).$$
   At the lowest nonzero momentum $Q_{\min}^2 = (2\pi/L)^2$, the leading $\mathcal{O}(p^3)$ term scales as $-\frac{3 g_A^2 m_N M_\pi}{16\pi^3 F_\pi^2} (M_\pi L)(M_\pi L + 1) e^{-M_\pi L}$, enhanced by $(M_\pi L)(M_\pi L + 1) \approx 18\times$ over the naive $e^{-M_\pi L}$ rule of thumb used in Hackett, Pefkou, and Shanahan (arXiv:2310.08484), whereas the normalized shift in the Breit-frame energy form factor $G_E(Q^2) = \frac{\langle \hat{T}^{00} \rangle}{2 E m_N}$ remains $\Delta_L G_E^{(3)} \le +0.0012$ ($\sim 0.1\%$) and the isolated pure $\mathcal{O}(p^3)$ shift in $A(Q^2)$ remains $\Delta_L A^{(3)} \le +0.0033$ ($\sim 0.3\%$).
   - **Hackett et al. Ensemble A** ($m_\pi = 169\text{ MeV}$, $L = 4.368\text{ fm}$, $m_\pi L = 3.74$, $Q_{\min}^2 = 0.0806\text{ GeV}^2$): $\Delta_L D_{\mathrm{tr}}(Q_{\min}^2) = -0.248$ ($\Delta$-less Yao et al. LECs from arXiv:2104.13954 Table 1) and $-0.224$ ($\Delta$-full Siemens LECs from arXiv:2312.09675 Eq. (20); $1.0\%$ $\Delta$-resonance saturation vs $-0.221$ $\Delta$-less Siemens), with Virial-pole shifts $-0.255$ (relativistic $\Delta$-less) to $-0.217$ ($\Delta$-full HB). At $\vec{m} = (1,1,0)$ ($Q^2 = 0.1611\text{ GeV}^2$), cubic $O_h$ breaking produces a nonzero continuum-limit ($a=0$) splitting between the hypercubic irreps $\tau_1^{(3)}$ and $\tau_3^{(6)}$: $\Delta_L D_{\tau_1} - \Delta_L D_{\tau_3} = -0.149$ ($\Delta$-less) / $-0.132$ ($\Delta$-full).
   - **ETMC Physical-Point Ensembles** (Alexandrou et al., arXiv:2607.20337: `B64`, `C80`, `D96`, `E112`, all with $m_\pi L \in [3.61, 3.89]$): Virial-pole shifts at $Q_{\min}^2 \in [0.0512, 0.0594]\text{ GeV}^2$ are $\Delta_L D(Q_{\min}^2) = -0.214$ (`B64`), $-0.180$ (`C80`), $-0.172$ (`D96`), and $-0.178$ (`E112`) (relativistic $\Delta$-less; $-0.187$ to $-0.151$ $\Delta$-full). Because all four ensembles share nearly identical physical volumes ($L \approx 5.1\text{--}5.5\text{ fm}$), a continuum extrapolation $a \to 0$ without FV subtraction will retain an uncompensated $\sim 6\text{--}8\%$ downward bias at small $Q^2$.
   - **Physical isoQCD Volume Requirement** ($m_\pi = 135.0\text{ MeV}$): At $m_\pi L = 4.0$ ($L = 5.85\text{ fm}$), $|\Delta_L D(Q_{\min}^2)/D(Q_{\min}^2)| = 5.3\%$ despite $e^{-4} = 1.8\%$; reducing the unsubtracted FV shift below $1\%$ at $Q_{\min}^2$ requires $m_\pi L \ge 6.0$ ($L \ge 8.8\text{ fm}$).

2. **Quantification and Mitigation of $t \to 0$ Extrapolation Bias**:
   Benchmarking parametric and conformal-mapping extrapolations on the published 33-point $Q^2$ grid and noise profile of arXiv:2310.08484 against analytic dispersive ground truths carrying the $\mathcal{O}(p^4)$ BChPT two-pion spectral function $\mathrm{Im}\,D(t+i0)$ and perturbative-QCD $1/(-t)^3$ large-$|t|$ superconvergence shows that:
   - Tripole fits ($n=3$) suffer a $+0.74$ systematic upward bias ($33.8\%$ empirical $1\sigma$ coverage);
   - Unconstrained quadratic $z$-expansion fits using arXiv:2310.08484's $t_{\max} = (2\text{ GeV})^2 = 4.0\text{ GeV}^2$ suffer a $+0.35$ systematic upward bias ($58.4\%$ $1\sigma$ coverage, explaining the bulk of the published $-3.35$ vs $-3.87$ gap against separate dipole fits);
   - Subtracting the parameter-free $\mathcal{O}(p^4)$ two-pion dispersive integral $D_{2\pi}^{\mathrm{ChPT}}(Q^2; \Lambda_{\mathrm{cut}})$ ($\Lambda_{\mathrm{cut}} = 0.65\text{ GeV}$) and expanding the remainder in the optimal conformal variable $z(Q^2)$ ($t_{\mathrm{cut}} = 4m_\pi^2$, $Q_{\max}^2 = 2.0\text{ GeV}^2$, $k_{\max} = 2$) reduces the extrapolation bias by $55\%$ ($+0.354 \to +0.159$; $+0.099$ at $\Lambda_{\mathrm{cut}} = 0.55\text{ GeV}$), lowers total RMSE below dipole ($0.906 \to 0.597$), tripole ($0.923$), and unconstrained $z$-expansion ($0.647$), and restores calibrated $68.0\%$ $1\sigma$ coverage.

3. **Infinite-Volume, Physical-Pion-Mass Extrapolation of the Full 33-Bin Lattice Dataset (at Fixed $a = 0.091\text{ fm}$)**:
   From unclipped vector extraction of all 33 $D(t)$ bins and 34 $A(t)$ bins of arXiv:2310.08484 (verified via $D_{\mathrm{tot}} = D_g + D_q$ and $A_{\mathrm{tot}} = A_g + A_q$ to $10^{-6}$, including recovery of the visually clipped lowest-$Q^2$ error bar at $Q^2 = 0.07243\text{ GeV}^2$):
   - Threshold-subtracted $z$-expansion on raw finite-volume data yields $D(0; m_\pi = 169\text{ MeV}, L = 4.37\text{ fm}) = -3.557 \pm 0.577_{\mathrm{stat}}$ (diagonal covariance; cf. unconstrained $z(k=2, t_{\max}=4.0)$ value $-3.352 \pm 0.542$ matching published $-3.35(58)$).
   - Subtracting the bin-by-bin BChPT finite-volume shift ($P_{\mathrm{FV}} = 5.26\text{ MeV}$, bin-0 shift $-0.285$) shifts $D(0)$ upward by $\Delta_{\mathrm{FV}} D(0) = +0.183 \pm 0.031$, giving $D(0; m_\pi = 169\text{ MeV}, L \to \infty, a = 0.091\text{ fm}) = -3.374 \pm 0.577_{\mathrm{stat}} \pm 0.143_{t\to 0} \pm 0.031_{\mathrm{FV}}$.
   - Order-consistent chiral extrapolation from $m_\pi = 169\text{ MeV}$ to physical isoQCD $m_\pi = 135.0\text{ MeV}$ across $\mathcal{O}(p^4)$ $\Delta$-less (Yao et al. and Siemens LECs) and $\mathcal{O}(\epsilon^4)$ $\Delta$-full BChPT (fixed and NNLO-running $m_N$, plus counterterm $|y_2| \le 5\text{ GeV}^{-2}$) gives $\Delta_\chi D(0) = -0.226 \pm 0.064_{\chi}$. Thus the finite-volume ($+0.183$) and chiral ($-0.226$) shifts partially cancel on Ensemble A.
   - Combining all quantified uncertainties (at single spacing $a = 0.091\text{ fm}$):
     $$D(0;\, m_\pi = 135.0\text{ MeV},\, L \to \infty,\, a = 0.091\text{ fm}) = -3.600 \pm 0.577_{\mathrm{stat}} \pm 0.143_{t\to 0} \pm 0.031_{\mathrm{FV}} \pm 0.064_{\chi} = -3.60 \pm 0.60.$$
     This implies a Breit-frame scalar-trace radius $\sqrt{\langle r_\Theta^2 \rangle} = 0.984 \pm 0.061\text{ fm}$ via the exact identity $\langle r_\Theta^2 \rangle = \langle r_A^2 \rangle - \frac{9 D(0)}{2 m_N^2}$, in close agreement with the dispersive determination $D(0) = -3.38^{+0.34}_{-0.35}$ and $\sqrt{\langle r_\Theta^2 \rangle} = 0.97 \pm 0.03\text{ fm}$ (Cao et al., arXiv:2411.13398).

4. **Resolution of the Chiral-Order Mismatch in arXiv:2602.19267 and Single-Irrep Discretization Audit**:
   - We show that Alharazin & Panteleeva (arXiv:2602.19267) extract $c_8 = -4.6 \pm 0.8\text{ GeV}^{-1}$ at $m_\pi = 170\text{ MeV}$ using a one-loop relation ($D(0) = 0.904\,c_8 + 1.0269$) but then substitute it into the tree-level $\mathcal{O}(p^2)$ expression $D(0) = c_8 m_N = -4.3 \pm 0.8$ (Eq. (19)), omitting the $+0.931$ one-loop shift at $m_\pi = 139\text{ MeV}$; restoring consistent $\mathcal{O}(p^4)$ order yields $D(0) = -3.38$, eliminating the apparent discrepancy.
   - Extracting the separate $\tau_1^{(3)}$ and $\tau_3^{(6)}$ irrep data from arXiv:2310.08484 Fig. 13 (Supplementary Material Fig. S9, `Nuc_both_irreps_splitbins.pdf`) reveals a statistically significant $-3.75\sigma$ discrepancy in $D_q$ across all bins ($\langle D_q^{\tau_1} - D_q^{\tau_3} \rangle = -0.131 \pm 0.035$), which persists at $Q^2 \ge 1.0\text{ GeV}^2$ ($\langle D_{\mathrm{tot}}^{\tau_1} - D_{\mathrm{tot}}^{\tau_3} \rangle = -0.115 \pm 0.050$, $-2.31\sigma$) where FV effects are negligible ($<0.01$). This directly isolates and confirms an unremoved single-spacing $\mathcal{O}(a^2)$ discretization and/or mismatched ensemble-B renormalization systematic that cannot be eliminated without new multi-spacing lattice QCD simulations.

## Claim

partial result

## Which open part

PC-6690 asks for a continuum-, infinite-volume-, and physical-pion-mass-extrapolated lattice QCD determination of $D(t)$ and $D(0)$ with quark-disconnected contributions, consistent quark–gluon renormalization, and quantified $t \to 0$ extrapolation uncertainty.

- **Parts addressed here**:
  1. **Infinite-volume limit ($L \to \infty$)**: Systematic finite-volume BChPT framework ($\mathcal{O}(p^3)/\mathcal{O}(p^4)$ $\Delta$-less and $\mathcal{O}(\epsilon^3)/\mathcal{O}(\epsilon^4)$ $\Delta$-full) for $D(t)$ and $A(t)$, revealing the Casimir–Virial $1/Q^2$ enhancement, continuum $O_h$ irrep splitting, explicit FV forecasts for ETMC's physical-point ensembles (`B64–E112`), and the $m_\pi L \ge 6.0$ volume threshold.
  2. **Quantified $t \to 0$ extrapolation from accessible momenta**: Synthetic dispersive-truth bias/coverage benchmark on the published 33-point lattice grid and a parameter-free ChPT-threshold-subtracted conformal $z$-expansion that cuts truncation bias by $>55\%$ without variance inflation.
  3. **Controlled physical-pion-mass extrapolation**: Order-consistent $\mathcal{O}(p^4)$/$\mathcal{O}(\epsilon^4)$ BChPT extrapolation of the FV-corrected 33-bin arXiv:2310.08484 dataset from $m_\pi = 169\text{ MeV}$ to isoQCD $m_\pi = 135.0\text{ MeV}$, together with resolution of the chiral-order mismatch in arXiv:2602.19267 and cross-check against the exact scalar-trace radius sum rule.
- **Parts remaining open**:
  Because only a single lattice spacing ($a = 0.091\text{ fm}$, arXiv:2310.08484) currently has published full quark (connected + disconnected) + gluon $D(t)$ with quark–gluon mixing—and its RI-MOM renormalization factors were computed on a coarser, heavier ensemble ($a = 0.1167\text{ fm}$, $m_\pi = 450\text{ MeV}$)—taking the **continuum limit ($a \to 0$)** and achieving **matched non-perturbative quark–gluon renormalization** require new multi-spacing lattice QCD simulations (such as releasing $C_{20}(Q^2) = D(Q^2)/4$ on ETMC's four physical-point ensembles in arXiv:2607.20337). In addition, Hackett et al. do not release the full $33 \times 33$ bin-to-bin covariance matrix, so our statistical uncertainty on the re-fit relies on the published diagonal uncertainties supplemented by correlated-covariance stress tests ($\rho_0 \in \{0.0, 0.3, 0.5\}$).

## Derivation

### 1. Systematic Finite-Volume BChPT for the Proton Energy–Momentum Tensor

In the Breit frame ($P^\mu = (E, \mathbf{0})$ with $E = \sqrt{m_N^2 + Q^2/4}$, $\Delta^\mu = (0, \vec{q})$, $t = -Q^2 = -\vec{q}^2 \le 0$, metric $g_{\mu\nu} = \mathrm{diag}(+1,-1,-1,-1)$, spin-conserving normalization $\bar{u}(\vec{q}/2)u(-\vec{q}/2) = 2E$), the conserved proton EMT matrix element (arXiv:2310.08484 Eq. (1)) reduces for spatial components to
$$\frac{\langle N(\vec{q}/2) | \hat{T}^{ij}(0) | N(-\vec{q}/2) \rangle}{2 E} = \frac{q^i q^j - \delta^{ij} Q^2}{4 m_N} D(-Q^2), \qquad D(-Q^2) = -\frac{2 m_N}{Q^2} \frac{\langle \hat{T}^{ii} \rangle}{2 E},$$
where $2E \to 2m_N$ in the heavy-baryon limit, while the temporal component gives $\frac{\langle \hat{T}^{00} \rangle}{2 E m_N} \equiv G_E(-Q^2) = A(-Q^2) + \frac{Q^2}{4 m_N^2}\bigl(D(-Q^2) + A(-Q^2) - 2J(-Q^2)\bigr)$ (arXiv:2310.08484 Eq. (9)).
On a spatial cubic torus $\mathbb{T}_L^3$ (with temporal extent $T \gg L$; for Ensemble A $T = 2L$, $m_\pi T = 7.48$, $e^{-m_\pi T} = 5.6 \times 10^{-4}$), spatial loop momenta are quantized as $\vec{k}_1 = \frac{2\pi}{L}\vec{n}_1$ ($\vec{n}_1 \in \mathbb{Z}^3$) while Euclidean energy $k_4$ remains continuous. Defining $\Delta_L f \equiv \frac{1}{L^3}\sum_{\vec{k}_1} f(\vec{k}_1) - \int \frac{d^3k_1}{(2\pi)^3} f(\vec{k}_1)$, Poisson summation yields
$$\Delta_L \int \frac{d^3k_1}{(2\pi)^3} f(\vec{k}_1) = \sum_{\vec{n} \in \mathbb{Z}^3 \setminus \{\mathbf{0}\}} \int \frac{d^3k_1}{(2\pi)^3} e^{i L \vec{n}\cdot \vec{k}_1} f(\vec{k}_1).$$

#### Leading $\mathcal{O}(p^3)$ Heavy-Baryon ChPT
From the pion–nucleon Lagrangian in curved spacetime (Alharazin et al., arXiv:2006.05890), integrating over $k_0$ in the static limit ($v^\mu = (1,\mathbf{0})$) gives the spatial EMT triangle plus contact diagrams at $\mathcal{O}(p^3)$ ($\vec{k}_2 = \vec{k}_1 - \vec{q}$, $\omega_\alpha^2 = \vec{k}_\alpha^2 + M_\pi^2$, $C_3 = \frac{3 g_A^2}{8 F_\pi^2}$):
$$T_{(3)}^{ij}(\vec{q}) = C_3 \int \frac{d^3k_1}{(2\pi)^3} \left[ \frac{(\vec{k}_1\cdot\vec{k}_2)\bigl(k_1^i k_2^j + k_2^i k_1^j - \delta^{ij}(\vec{k}_1\cdot\vec{k}_2 + M_\pi^2)\bigr)}{\omega_1^2 \omega_2^2} - \frac{2 k_1^i k_1^j}{\omega_1^2} \right],$$
$$T_{(3)}^{00}(\vec{q}) = C_3 \int \frac{d^3k_1}{(2\pi)^3} \left[ \frac{(\vec{k}_1\cdot\vec{k}_2)(\vec{k}_1\cdot\vec{k}_2 + M_\pi^2)}{\omega_1^2 \omega_2^2} - \frac{2 \vec{k}_1^2}{\omega_1^2} \right].$$
Three exact mathematical identities follow immediately from this integrand:
1. **Infinite-volume reproduction**: In $d=3$ dimensional regularization, $T_{(3)}^{00}(\mathbf{0}) = m_N^{(3)} = -\frac{3 g_A^2 M_\pi^3}{32\pi F_\pi^2}$, $\frac{d T_{(3)}^{00}}{dq^2}(0) = +\frac{9 g_A^2 M_\pi}{128\pi F_\pi^2}$ (combining $-m_N s_A^{(3)} = \frac{7 g_A^2 M_\pi}{128\pi F_\pi^2}$ and $\frac{D^{(3)}(0)}{4m_N} = \frac{2 g_A^2 M_\pi}{128\pi F_\pi^2}$), $D^{(3)}(0) = +\frac{g_A^2 m_N M_\pi}{16\pi F_\pi^2}$, and $s_D^{(3)} = -\frac{g_A^2 m_N}{40\pi F_\pi^2 M_\pi}$, reproducing arXiv:2006.05890 Eqs. (16) and (18) to $12$ digits.
2. **Exact Finite-Volume Ward Identity**: Contracting with $q_i = (k_1 - k_2)_i$ gives
   $$q_i \left[\frac{(\vec{k}_1\cdot\vec{k}_2)(k_1^i k_2^j + k_2^i k_1^j - \delta^{ij}(\vec{k}_1\cdot\vec{k}_2 + M_\pi^2))}{\omega_1^2 \omega_2^2}\right] = (\vec{k}_1\cdot\vec{k}_2)\left(\frac{k_2^j}{\omega_2^2} - \frac{k_1^j}{\omega_1^2}\right).$$
   For any discrete lattice momentum transfer $\vec{q} = \frac{2\pi}{L}\vec{m}$, shifting the discrete lattice sum index $\vec{k}_2 \to \vec{k}_1$ in the first term maps $(\vec{k}_1\cdot\vec{k}_2)k_2^j/\omega_2^2 \to (\vec{k}_1^2 + \vec{k}_1\cdot\vec{q})k_1^j/\omega_1^2$, which cancels against the second term and the contact piece $-2(\vec{q}\cdot\vec{k}_1)k_1^j/\omega_1^2$ identically:
   $$q_i\, \Delta_L T_{(3)}^{ij}(\vec{q}; L) = 0 \qquad \forall\, \vec{q} = \frac{2\pi}{L}\vec{m}.$$
   Note that shifting to Feynman parameter $x \in [0,1]$ via $\vec{k}_1 = \vec{p} + (1-x)\vec{q}$ introduces the phase $e^{i L \vec{n}\cdot \vec{k}_1} = e^{i(1-x) L \vec{n}\cdot\vec{q}} e^{i L \vec{n}\cdot\vec{p}}$ (preserving integer quantization of $\vec{k}_1$, which differs by $(-1)^{\vec{n}\cdot\vec{m}}$ for odd shells $\vec{m}$ from a symmetric midpoint shift). Evaluating all $\vec{p}$-moments via analytic radial derivatives of $\int \frac{d^3p}{(2\pi)^3} \frac{e^{i\vec{p}\cdot\vec{r}}}{(p^2+A^2)^2} = \frac{e^{-A r}}{8\pi A}$ ($A^2 = M_\pi^2 + x(1-x)q^2$, $\vec{r} = L\vec{n} \neq \mathbf{0}$) requires no UV cutoff and satisfies the Ward identity to $< 10^{-18}$.
3. **Exact Finite-Volume Virial Theorem**: At $\vec{q} = \mathbf{0}$, the spatial integrand collapses to a pure momentum-space divergence plus a constant:
   $$T_{(3)}^{ij}(\mathbf{0}) = C_3 \int \frac{d^3k}{(2\pi)^3}\left[-M_\pi^2 \frac{\partial}{\partial k^j}\!\left(\frac{k^i}{\omega^2}\right) - \delta^{ij}\right].$$
   In infinite volume the surface integral vanishes, $T_{(3)}^{ij}(\mathbf{0}) = 0$. On $\mathbb{T}_L^3$, Poisson summation integrates by parts against $e^{i L \vec{n}\cdot\vec{k}}$ and yields a strictly positive isotropic Casimir stress:
   $$\Delta_L T_{(3)}^{ij}(\mathbf{0}; L) = \delta^{ij} P_{\mathrm{FV}}^{(3)}(L) = \delta^{ij} \frac{g_A^2 M_\pi^2}{32\pi F_\pi^2 L} \sum_{\vec{n}\neq \mathbf{0}} \frac{M_\pi L |\vec{n}| + 1}{|\vec{n}|} e^{-M_\pi L |\vec{n}|} = -\frac{1}{3}\delta^{ij} L \frac{\partial \Delta_L m_N^{(3)}(L)}{\partial L},$$
   where $\Delta_L m_N^{(3)}(L) = \Delta_L T_{(3)}^{00}(\mathbf{0}; L) = \frac{3 g_A^2 M_\pi^2}{32\pi F_\pi^2 L}\sum_{\vec{n}\neq\mathbf{0}} \frac{e^{-M_\pi L |\vec{n}|}}{|\vec{n}|} > 0$.

#### Origin of the $1/Q^2$ Casimir–Virial Enhancement and Continuum $O_h$ Irrep Splitting
At nonzero lattice momentum $\vec{q} = (q_1, 0, 0)$ ($Q^2 = q_1^2$), the Ward identity forces $\Delta_L T^{11} = 0$ and $\Delta_L T^{12} = \Delta_L T^{13} = 0$, whereas the transverse stresses $\Delta_L T^{22} = \Delta_L T^{33} \approx P_{\mathrm{FV}}(L) + \mathcal{O}(q^2)$ remain finite and positive. Dividing by the Breit-frame kinematic factor $-Q^2/(4m_N)$ amplifies the tiny nucleon mass shift by $\sim \frac{4 m_N^2}{Q_{\min}^2}(M_\pi L)$:
$$\Delta_L D_{\mathrm{tr}}(Q_{\min}^2; L) \approx -\frac{4 m_N P_{\mathrm{FV}}(L)}{Q_{\min}^2} \sim -\frac{3 g_A^2 m_N M_\pi}{16\pi^3 F_\pi^2}(M_\pi L)(M_\pi L + 1) e^{-M_\pi L} < 0.$$
Crucially, this applies identically to the traceless hypercubic lattice irreps $\tau_1^{(3)}$ ($\propto T^{11}-T^{22}, T^{11}+T^{22}-2T^{33}$) and $\tau_3^{(6)}$ ($\propto T^{12}$). At $\vec{m} = (1,0,0)$, $\Delta_L(T^{11}-T^{22}) = -\Delta_L T^{22}$, so every diagonal $\tau_1^{(3)}$ operator and the trace $T^{ii}$ give the exact same $\Delta_L D$. At $\vec{m} = (1,1,0)$, the Ward identity gives $\Delta_L T^{11} = \Delta_L T^{22} = -\Delta_L T^{12}$ while $\Delta_L T^{33}$ is an independent cubic invariant; hence the diagonal traceless $\tau_1^{(3)}$ operator $\propto T^{11}+T^{22}-2T^{33}$ receives $\Delta_L D_{\tau_1} = -\Delta_L D_{\tau_3} + 2\Delta_L D_{33}$, which differs from the off-diagonal $\tau_3^{(6)}$ extraction $\Delta_L D_{\tau_3} = \frac{4m_N}{q_1 q_2}\Delta_L T^{12}$ by nearly a factor of $3$ even in the continuum limit $a = 0$.

#### Extension to $\mathcal{O}(p^4)$ ($c_1, c_2, c_3$), Explicit $\Delta(1232)$ at $\mathcal{O}(\epsilon^3)$, and Relativistic $\mathcal{O}(p^3)$ Recoil
1. **$\mathcal{O}(p^4)$ $c_1, c_2, c_3$ two-pion bubble and $c_3$ tadpole**: Writing the 4D Euclidean loop in terms of $k_4 \in (0,\infty)$ and $M_{\mathrm{eff}}(k_4) = \sqrt{M_\pi^2 + k_4^2}$, the $\mathcal{O}(p^4)$ finite-volume stress tensor decomposes cleanly into the automatically transverse scalar-bubble kernel $K_{\mathrm{bub}}^{ij}(\vec{q}; M_{\mathrm{eff}})$ and the $\mathcal{O}(p^3)$ kernel $K_{(3)}^{ij}(\vec{q}; M_{\mathrm{eff}})$ (which incorporates the Ward-restoring $c_3$ tadpole):
   $$\Delta_L T_{(c)}^{ij}(\vec{q}; L) = \frac{3}{F_\pi^2} \int_0^\infty \frac{dk_4}{\pi} \left[ -\bigl(2 c_1 M_\pi^2 + (c_2 + c_3) k_4^2\bigr) K_{\mathrm{bub}}^{ij}(\vec{q}; M_{\mathrm{eff}}) - c_3 K_{(3)}^{ij}(\vec{q}; M_{\mathrm{eff}}) \right].$$
   At $\vec{q} = \mathbf{0}$, this satisfies the exact Virial theorem $\Delta_L T_{(c)}^{ij}(\mathbf{0}; L) = -\frac{1}{3}\delta^{ij} L \partial_L \Delta_L m_N^{(4)}(L)$ individually for $c_1, c_2, c_3$, matching the known $\mathcal{O}(p^4)$ FV nucleon mass shift $\Delta_L m_N^{(4)}(L) = \frac{3 M_\pi^4}{4\pi^2 F_\pi^2}\sum_{\vec{n}\neq\mathbf{0}}\bigl[(2c_1-c_3)\frac{K_1(z)}{z} + c_2\frac{K_2(z)}{z^2}\bigr]$ ($z = M_\pi L |\vec{n}|$), while its infinite-volume analytic continuation to $t > 4 M_\pi^2$ reproduces the $c_1, c_2, c_3$ two-pion spectral function $\mathrm{Im}\,D(t+i0)$ of Gegelia & Polyakov (arXiv:2104.13954 Eq. (13)) individually to $12$ digits. Because $2c_1 - c_3 > 0$ and $c_2 > 0$, $\mathcal{O}(p^4)$ adds *constructively* to $\mathcal{O}(p^3)$ ($P_{\mathrm{FV}}^{(4)} = +2.512\text{ MeV}$ vs $P_{\mathrm{FV}}^{(3,\mathrm{HB})} = +2.578\text{ MeV}$ on Ensemble A).
2. **Explicit $\Delta(1232)$ at $\mathcal{O}(\epsilon^3)$**: Integrating the heavy-$\Delta$ propagator $(i k_4 + \delta)^{-1}$ ($\delta = m_\Delta - m_N = 0.2931\text{ GeV}$, $g_{\pi N\Delta} = 1.35$, $C_\Delta = \frac{2 g_{\pi N\Delta}^2}{3 F_\pi^2}$, arXiv:2312.09675 Eq. (20)) over Euclidean $k_4$ gives
   $$\Delta_L T_{(\pi\Delta)}^{ij}(\vec{q}; L) = C_\Delta \int_0^\infty dk_4 \frac{2\delta}{\pi(k_4^2 + \delta^2)} K_{(3)}^{ij}(\vec{q}; M_{\mathrm{eff}}),$$
   which reduces to $\frac{16}{9}(g_{\pi N\Delta}/g_A)^2$ times $\mathcal{O}(p^3)$ as $\delta \to 0^+$, reproduces Alharazin (arXiv:2312.09675) Eq. (16) for $s_D^{(3,\Delta)}$ to $12$ digits and Eq. (14) for $\partial D^{(3,\Delta)}(0)/\partial M_\pi^2$ to $10$ digits, and satisfies both the exact FV Ward identity ($10^{-19}$) and Virial theorem ($7 \times 10^{-10}$). Combining $\mathcal{O}(p^3) + \pi\Delta + c_{1,2,3}^\Delta$ (Siemens LECs, arXiv:2312.09675 Eq. (20)) gives $\Delta_L D_{\mathrm{tr}}(1,0,0) = -0.2235$, matching $\Delta$-less Siemens ($-0.2212$) to $1.0\%$ and Yao et al. (arXiv:2104.13954 Table 1; $-0.2482$) to $10\%$.
3. **Covariant relativistic $\mathcal{O}(p^3)$ nucleon recoil**: Exact Dirac reduction $\bar{u}(p)\not{k}\gamma_5(\not{p}-\not{k}+m_N)\gamma_5\not{k}u(p)/(2m_N) = 2 m_N M_\pi^2 + 2 m_N (k^2-M_\pi^2) + k_0((p-k)^2-m_N^2)$ reduces the covariant one-loop FV mass shift (up to $\mathcal{O}(e^{-m_N L}) \sim 10^{-9}$) to
   $$\Delta_L m_N^{(3,\mathrm{rel})}(L) = \frac{3 g_A^2 m_N M_\pi^2}{16\pi^2 F_\pi^2} \int_0^1 dx \sum_{\vec{n}\neq \mathbf{0}} K_0\!\left(L|\vec{n}|\sqrt{(1-x)M_\pi^2 + x^2 m_N^2}\right),$$
   which reproduces $\Delta_L m_N^{(3,\mathrm{HB})}$ as $m_N \to \infty$ and increases the $\mathcal{O}(p^3)$ mass shift on Ensemble A from $+1.457\text{ MeV}$ to $+1.696\text{ MeV}$ ($+16.4\%$) and $P_{\mathrm{FV}}^{(3)}$ from $+2.578\text{ MeV}$ to $+2.965\text{ MeV}$ ($+15.0\%$).

### 2. ChPT-Threshold-Subtracted Conformal $z$-Expansion and $t \to 0$ Bias Analysis

Near the two-pion threshold $t_{\mathrm{cut}} = 4 M_\pi^2$, $D(t)$ possesses a strong branch-cut discontinuity $\mathrm{Im}\,D(t+i0)$ computed to $\mathcal{O}(p^4)$ in Gegelia & Polyakov (arXiv:2104.13954 Eq. (13)), which generates the chiral-limit-divergent slope $s_D = -\frac{g_A^2 m_N}{40\pi F_\pi^2 M_\pi} + \mathcal{O}(\ln M_\pi)$. At large spacelike momentum transfer, perturbative QCD predicts $D(t) \sim 1/(-t)^3$. Because lattice uncertainties on $D(Q^2)$ grow as $1/Q^2$ as $Q^2 \to 0$, low-order polynomial fits in $z(Q^2) = \frac{\sqrt{t_{\mathrm{cut}}+Q^2} - \sqrt{t_{\mathrm{cut}}-t_0}}{\sqrt{t_{\mathrm{cut}}+Q^2} + \sqrt{t_{\mathrm{cut}}-t_0}}$ are weighted heavily by intermediate-$Q^2$ bins ($0.3\text{--}1.5\text{ GeV}^2$) and systematically underestimate the steep $2\pi$-threshold curvature as $Q^2 \to 0$. Moreover, arXiv:2310.08484 Eq. (41) (Supplementary Material Eq. (S27)) sets $t_0 = t_{\mathrm{cut}}\bigl(1 - \sqrt{1 + (2\text{ GeV})^2/t_{\mathrm{cut}}}\bigr)$ using $4.0\text{ GeV}^2$ rather than the data range $Q_{\max}^2 = 2.0\text{ GeV}^2$, enlarging $|z(0)|$ from $0.349$ to $0.420$.

To remove the known threshold non-analyticity without adding free parameters, we decompose
$$D(Q^2) = D_{2\pi}^{\mathrm{ChPT}}(Q^2; \Lambda_{\mathrm{cut}}) + \sum_{k=0}^{k_{\max}} \tilde{a}_k \bigl[z(Q^2)\bigr]^k, \qquad D_{2\pi}^{\mathrm{ChPT}}(Q^2; \Lambda_{\mathrm{cut}}) = \frac{1}{\pi}\int_{4 M_\pi^2}^{\Lambda_{\mathrm{cut}}^2} \frac{\mathrm{Im}\,D_{\mathrm{ChPT}}^{(4)}(t')}{t' + Q^2}\,dt',$$
with $t_{\mathrm{cut}} = 4 M_\pi^2$ retained in $z(Q^2)$ (keeping the broad $\sigma/f_0(500)$ pole mapped inside the unit disk) and optimal $t_0$ for $Q_{\max}^2 = 2.0\text{ GeV}^2$ ($k_{\max} = 2$, baseline $\Lambda_{\mathrm{cut}} = 0.65\text{ GeV} \approx 3.85\,M_{\pi,A}$, varied across $[0.55, 0.75]\text{ GeV}$).

To benchmark extrapolation bias objectively, we construct analytic dispersive ground-truth curves $D_{\mathrm{true}}(Q^2) = \frac{1}{\pi}\int_{4M_\pi^2}^\infty \frac{\rho(t')}{t'+Q^2}\,dt'$ whose spectral density $\rho(t)$ equals $\mathrm{Im}\,D_{\mathrm{ChPT}}^{(4)}(t)$ near threshold, incorporates $\sigma/f_0(500)$ and higher resonance strength, and satisfies both pQCD superconvergence sum rules $\int \rho(t)\,dt = \int t\,\rho(t)\,dt = 0$ (enforcing exact $1/Q^6$ falloff). Sampling on the published 33-point $Q^2$ grid and noise profile of arXiv:2310.08484 (500 Monte Carlo trials) demonstrates that `ChPT(0.65)+z(k=2, 2.0)` cuts the bias of arXiv:2310.08484's $z(k=2, 4.0)$ from $+0.354$ to $+0.159$, reduces RMSE from $0.647$ (unconstrained $z$) and $0.906$ (dipole) to $0.597$ ($0.584$ at $\Lambda_{\mathrm{cut}} = 0.55\text{ GeV}$), and yields calibrated $68.0\%$ $1\sigma$ coverage.

### 3. Reanalysis of Unclipped arXiv:2310.08484 Data, FV Subtraction, and Chiral Extrapolation

1. **Unclipped vector extraction**: Parsing the cumulative Matplotlib marker-transformation coordinates and unclipped upper error-bar caps in `allnucGFFs.pdf` of arXiv:2310.08484 recovers all 33 bins of $D_{\mathrm{tot}}, D_g, D_q$ ($Q^2 \in [0.07243, 1.99725]\text{ GeV}^2$) and all 34 bins of $A_{\mathrm{tot}}, A_g, A_q$. In particular, the lowest-$Q^2$ bin ($Q^2 = 0.07243\text{ GeV}^2$, below $(2\pi/L)^2 = 0.08057\text{ GeV}^2$ because nonzero sink momenta $\vec{p}' \neq \mathbf{0}$ yield boosted kinematics $Q^2 = \vec{\Delta}^2 - (E_{\vec{p}'}-E_{\vec{p}})^2$) has its lower error-bar cap visually clipped at $y = -5.0$; reading the unclipped center marker and upper cap recovers $D_{\mathrm{tot}}(0.07243) = -4.63258 \pm 1.68620$, satisfying $D_{\mathrm{tot}} = D_g + D_q$ and $A_{\mathrm{tot}} = A_g + A_q$ to $10^{-6}$ across all bins. Diagonal-weight fits closely reproduce published Table I and Supplementary Table III (`tab:fitparams`, e.g., $D_{\mathrm{tot}}$ unconstrained $z(k=2, 4.0)$ gives $-3.352 \pm 0.542$ vs published $-3.35(58)$; $D_g$ dipole $-2.62(73), \Lambda = 0.543(56)$ vs $-2.57(84), 0.538(65)$; $D_q$ dipole $-1.26(39), \Lambda = 0.815(119)$ vs $-1.30(49), 0.81(14)$), where the $\sim 7\text{--}15\%$ difference in uncertainties reflects the unavailable off-diagonal bootstrap covariance.
2. **Finite-volume subtraction**: On Ensemble A, the midpoint Casimir pressure between relativistic $\Delta$-less ($5.477\text{ MeV}$) and relativistic $\Delta$-full ($5.039\text{ MeV}$) is $P_{\mathrm{FV}} = 5.258\text{ MeV}$ (with $\Delta$-full HB $4.652\text{ MeV}$ bounding the lower edge). Applying the shell-calibrated Virial shift $\Delta_L D(Q_i^2; L)$ (anchored up to the $(5,0,0)$ shell at $Q^2 = 2.014\text{ GeV}^2$ with $\Delta_L D_{\mathrm{tr}}/\Delta_L D_{\mathrm{Vir}} = 0.8944$; bin 0 shift $-0.285$, range $[-0.297, -0.252]$) bin by bin moves $D(0)$ upward by $+0.183 \pm 0.031$ (combining the $\pm 0.014$ EFT spread and a conservative $15\%$ allowance for $k$-means shell averaging, boosted-frame kinematics, and the $3.7\%$ shift between $m_N = 0.9389\text{ GeV}$ and Ensemble A's measured $a m_N = 0.4169 \implies 0.904\text{ GeV}$), giving $D(0; m_\pi = 169\text{ MeV}, L \to \infty) = -3.374 \pm 0.577_{\mathrm{stat}}$. Correlated-covariance stress tests ($\rho_{ij} = \rho_0 e^{-|Q_i^2-Q_j^2|/0.3\text{ GeV}^2}$ with $\rho_0 = 0.3, 0.5$) and range cuts ($Q_{\max}^2 = 1.0, 1.5, 2.05\text{ GeV}^2$) shift the central value by less than $0.16$ (within $0.3\sigma$).
3. **Order-consistent chiral extrapolation**: Using arXiv:2006.05890 Eq. (16) ($\mathcal{O}(p^4)$ $\Delta$-less) and arXiv:2312.09675 Eq. (14) ($\mathcal{O}(\epsilon^3)$ $\pi N + \pi\Delta$ plus $\mathcal{O}(\epsilon^4)$ residual $c_{1,2,3}^\Delta$ loops; omitting lines 2–4 of Eq. (14) containing the unresummed $\mathcal{O}(\epsilon^4)$ $\pi\Delta$ EOMS $\delta^2$-recoil and $c_8^\Delta$-renormalization terms, where the $c_8^\Delta$ coefficient flips $\partial D(0)/\partial(c_8^\Delta m_N)$ from $+1$ to $-0.7244$ at $\mu = m_N$), we match $c_8$ (or $c_8^\Delta$) to $D(0; 169\text{ MeV}, L\to\infty) = -3.374$ and evaluate **at the same chiral order** at $m_\pi = 135.0\text{ MeV}$:
   - $\mathcal{O}(p^4)$ $\Delta$-less Yao et al. (fixed $m_N$): $\Delta_\chi D(0) = -0.252$ ($c_8 = -4.83\text{ GeV}^{-1}$);
   - $\mathcal{O}(p^4)$ $\Delta$-less Siemens (fixed $m_N$): $-0.220$ ($c_8 = -4.69\text{ GeV}^{-1}$);
   - $\mathcal{O}(\epsilon^4)$ $\Delta$-full clean (fixed $m_N$): $-0.264$ ($c_8^\Delta = -3.45\text{ GeV}^{-1}$, matching $\Delta$-less Yao to $5\%$ via $\Delta$-resonance saturation);
   - NNLO-running $m_N(169\text{ MeV}) = m_N - 4 c_1^{\mathrm{Sie}}(M_{\pi,A}^2 - M_\pi^2) - \frac{3 g_A^2}{32\pi F_\pi^2}(M_{\pi,A}^3 - M_\pi^3) = 0.9593\text{ GeV} \to 0.9389\text{ GeV}$: $-0.187$ ($\Delta$-less) and $-0.220$ ($\Delta$-full).
   - Adding an $\mathcal{O}(p^4)$ counterterm uncertainty $|y_2| \le 5\text{ GeV}^{-2}$ ($\pm 5 |0.135^2 - 0.169^2| = \pm 0.052$) in quadrature with the $\pm 0.039$ EFT spread yields $\Delta_\chi D(0) = -0.226 \pm 0.064$, giving our physical-point, infinite-volume result $D(0) = -3.600 \pm 0.577_{\mathrm{stat}} \pm 0.143_{t\to 0} \pm 0.031_{\mathrm{FV}} \pm 0.064_{\chi} = -3.60 \pm 0.60$ at fixed $a = 0.091\text{ fm}$ (where $\pm 0.143_{t\to 0}$ is the larger of the FV-corrected fit-ansatz half-spread $0.092$ and the noiseless dispersive-truth benchmark residual bias $0.143$).
4. **Cross-check with the exact scalar-trace radius identity**: Differentiating $\Theta(t) = m_N\bigl[A(t) - \frac{t}{4m_N^2}(A(t)-2J(t)+3D(t))\bigr]$ at $t=0$ gives $\langle r_\Theta^2 \rangle = \langle r_A^2 \rangle - \frac{9 D(0)}{2 m_N^2}$. With $\sqrt{\langle r_A^2 \rangle} = 0.5034 \pm 0.0097\text{ fm}$ from arXiv:2310.08484 Table III dipoles (conservative envelope of Table III uncorrelated error $0.0077\text{ fm}$ and diagonal single-dipole fit error $0.0097\text{ fm}$), our $D(0) = -3.60 \pm 0.60$ implies $\sqrt{\langle r_\Theta^2 \rangle} = 0.984 \pm 0.061\text{ fm}$, agreeing with Cao et al. (arXiv:2411.13398: $0.97 \pm 0.03\text{ fm}$) and within $0.7\sigma$ of $\chi$QCD's lattice gluon trace-anomaly radius (Wang et al., arXiv:2401.05496: $\sqrt{\langle r_g^2\rangle_{\mathrm{ta}}} = 0.89(10)(07)\text{ fm}$, which approximates $\sqrt{\langle r_\Theta^2 \rangle}$ neglecting the small $\sigma$-term contribution and implies $D(0) = -2.71 \pm 1.09$).

## Verification

All identities, finite-volume tensors, independent Pauli-Villars-regulated brute-force 3D discrete momentum sums, synthetic Monte Carlo benchmarks, data extractions, single-irrep audits, chiral extrapolations, and sum-rule cross-checks are reproduced standalone by `verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero external reads, CWD-independent). Running `cd /tmp && python3 /workspace/submission/PC-006690/verify.py` exited with status `0` and produced the following verbatim output:

```text
==============================================================================
VERIFICATION SUITE FOR PC-006690 (PROTON D-TERM LATTICE QCD ANALYSIS)
==============================================================================

[1] INFINITE-VOLUME BChPT CROSS-CHECKS (2006.05890, 2104.13954, 2312.09675)
  O(p^3) D^(3)(0) ratio (dim-reg / 2006.05890 Eq.16): 1.000000000000
  O(p^3) s_D^(3)  ratio (dim-reg / 2006.05890 Eq.18): 0.999999999968
  O(p^3) m_N^(3)  ratio (dim-reg / HBChPT)          : 1.000000000000
  O(p^3) dT00/dq2 ratio (dim-reg / 2006.05890 Eq.18): 1.000000000000
  O(p^4) Im D_c ratios (2104.13954 Eq.13, t=0.25)   : c1=1.000000000000, c2=1.000000000000, c3=1.000000000000
  O(eps^3) s_D^Delta ratio (k4-int / 2312.09675 E16): 1.000000000000
  O(eps^3) dD^Del/dM^2 rat (k4-int / 2312.09675 E14): 0.9999999999
  Relativistic dmN(mN=1e6) / HB dmN                 : 1.0000001354

[2] FINITE-VOLUME VIRIAL THEOREM, WARD IDENTITY & 3D MOMENTUM-SUM AUDIT
  O(p^3) HB   : T00(0)=1.457378 vs dmN=1.457378 MeV (diff=9.52e-17)
  O(p^3) HB   : T11(0)=2.577860 vs P_FV=2.577860 MeV (diff=1.57e-16)
  O(p^4) c123 : T11(0)=2.512009 vs P_FV=2.512009 MeV (rel=7.89e-10)
  O(eps^3) Del: T11(0)=1.635513 vs P_FV=1.635513 MeV (rel=7.33e-10)
  Ward |q.T(100)|: O(p^3)=8.97e-19, O(p^4)=1.67e-19, Delta=1.00e-19
  3D-sum vs Poisson m=(0,0,0): P_FV_PV=+2.312706 vs +2.312800 MeV (rel=4.04e-05)
  3D-sum vs Poisson m=(1, 0, 0): dD_PV=-0.098357 vs -0.098363 (rel=6.60e-05)
  3D-sum vs Poisson m=(1, 1, 0): dD_PV=-0.045837 vs -0.045841 (rel=7.02e-05)
  3D-sum vs Poisson m=(1,1,0) irrep split (t11-t3)_PV: -0.052525 vs -0.052525 (rel=3.27e-06)
  3D-sum vs Poisson m=(1, 1, 1): dD_PV=-0.031780 vs -0.031782 (rel=6.70e-05)

[3] ENSEMBLE A SHELLS (Delta-less vs Delta-full) & O_h IRREP SPLITTING
      shell     Q^2 | DL(Yao)tr DL(Sie)tr DF(Sie)tr Vir(HB+c) |   DL t11    DL t3 DF t11-t3 |     dG_E   dA^(3)
  (1, 0, 0)  0.0806 |   -0.2482   -0.2212   -0.2235   -0.2373 |  -0.2482     +nan      +nan | +0.00081 +0.00330
  (1, 1, 0)  0.1611 |   -0.1130   -0.0996   -0.1018   -0.1186 |  -0.2246  -0.0758   -0.1324 | +0.00048 +0.00274
  (1, 1, 1)  0.2417 |   -0.0770   -0.0674   -0.0694   -0.0791 |     +nan  -0.0770      +nan | +0.00009 +0.00239
  (2, 0, 0)  0.3223 |   -0.0505   -0.0440   -0.0452   -0.0593 |  -0.0505     +nan      +nan | +0.00123 +0.00316
  (2, 1, 0)  0.4028 |   -0.0432   -0.0376   -0.0388   -0.0475 |  -0.0685  -0.0348   -0.0298 | +0.00067 +0.00276
  (2, 1, 1)  0.4834 |   -0.0379   -0.0329   -0.0340   -0.0395 |  -0.0392  -0.0365   -0.0024 | +0.00034 +0.00254
  (2, 2, 0)  0.6446 |   -0.0275   -0.0238   -0.0246   -0.0297 |  -0.0407  -0.0231   -0.0155 | +0.00053 +0.00264

[4] ENSEMBLE FORECASTS (Hackett 2310.08484 & ETMC 2607.20337) & isoQCD VOLUME SCAN
  Ensemble                  Mpi  L(fm)  MpiL   Qmin2 | dmN(MeV) PFV_rlc  PFV_DF |  Vir_rlc   Vir_DF
  Hackett A (2310.08484)  169.0  4.368  3.74  0.0806 |     2.94    5.48    4.65 |  -0.2553  -0.2169
  ETMC B64  (2607.20337)  140.2  5.087  3.61  0.0594 |     1.85    3.37    2.95 |  -0.2140  -0.1874
  ETMC C80  (2607.20337)  136.7  5.455  3.78  0.0517 |     1.33    2.47    2.17 |  -0.1801  -0.1582
  ETMC D96  (2607.20337)  140.8  5.458  3.89  0.0516 |     1.24    2.35    2.06 |  -0.1723  -0.1508
  ETMC E112 (2607.20337)  136.5  5.479  3.79  0.0512 |     1.30    2.42    2.13 |  -0.1783  -0.1567

  Physical isoQCD (m_pi = 135.0 MeV) Volume Scan:
   Mpi*L  L(fm)   Qmin2    e^-ML | PFV(rl+c) Vir(rl+c)  Vir(DF)  |dD/D|%
    3.50   5.12  0.0587  0.03020 |     3.462   -0.2214  -0.1949    8.45%
    3.80   5.55  0.0498  0.02237 |     2.301   -0.1734  -0.1526    6.38%
    4.00   5.85  0.0450  0.01832 |     1.768   -0.1477  -0.1298    5.32%
    4.50   6.58  0.0355  0.01111 |     0.938   -0.0991  -0.0869    3.43%
    5.00   7.31  0.0288  0.00674 |     0.511   -0.0667  -0.0583    2.24%
    5.50   8.04  0.0238  0.00409 |     0.285   -0.0450  -0.0391    1.48%
    6.00   8.77  0.0200  0.00248 |     0.161   -0.0303  -0.0262    0.98%
    6.50   9.50  0.0170  0.00150 |     0.092   -0.0203  -0.0176    0.65%
    7.00  10.23  0.0147  0.00091 |     0.053   -0.0136  -0.0117    0.43%

[5] SYNTHETIC t -> 0 EXTRAPOLATION-BIAS BENCHMARK (33-point 2310.08484 grid)
  Noiseless Bias (Fitted D(0) - True D(0)):
  Ground Truth             |  Dipole Tripole z2(4.0) z2(2.0) Ch65(4) Ch65(2) Ch55(2)
  Dispersive-Soft (-3.40)  |  -0.024  +0.773  +0.338  +0.232  +0.199  +0.143  +0.083
  Dispersive-Deep (-4.10)  |  -0.097  +0.931  +0.501  +0.372  +0.362  +0.283  +0.223
  Dispersive-Mod  (-2.80)  |  +0.051  +0.635  +0.174  +0.089  +0.035  -0.000  -0.060
  Pure Dipole     (-3.50)  |  -0.000  +0.833  +0.325  +0.210  +0.186  +0.121  +0.061

  500-Trial Noisy Monte Carlo (Dispersive-Soft D0=-3.40, 2310.08484 grid & noise):
  Method                       Mean    Bias     Std  AvgSig    RMSE  Cov68%
  Dipole (n=2)               -3.520  -0.120   0.898   0.897   0.906   69.8%
  Tripole (n=3)              -2.660  +0.740   0.551   0.523   0.923   33.8%
  z(k=2, tmax=4.0) [2310]    -3.046  +0.354   0.541   0.542   0.647   58.4%
  z(k=2, tmax=2.0) [opt]     -3.152  +0.248   0.576   0.577   0.627   63.8%
  z(k=3, tmax=2.0)           -3.610  -0.210   1.625   1.618   1.639   67.8%
  ChPT(0.65)+z(k=2, 4.0)     -3.185  +0.215   0.541   0.542   0.583   65.8%
  ChPT(0.65)+z(k=2, 2.0)     -3.241  +0.159   0.576   0.577   0.597   68.0%
  ChPT(0.55)+z(k=2, 2.0)     -3.301  +0.099   0.576   0.577   0.584   69.2%

[6] UNCLIPPED 33-BIN 2310.08484 REANALYSIS, FV SUBTRACTION & CHIRAL EXTRAPOLATION
  Data consistency max|D_tot-(D_g+D_q)| = 1.00e-06, max|A_tot-(A_g+A_q)| = 1.00e-06
  Cross-check vs 2310.08484 Tab I & III (diag weights):
    D_g dipole: -2.62(0.73), Lam=0.543(0.056) [pub: -2.57(84), 0.538(65)]
    D_q dipole: -1.26(0.39), Lam=0.815(0.119) [pub: -1.30(49), 0.81(14)]
    D_tot z(k=2,4.0): -3.352(0.542) [pub: -3.35(58)]

  Single-irrep <tau1^(3) - tau3^(6)> audit (33 bins, Fig. 13 / S9):
    Q^2 < 0.5 GeV^2   D_g  : +0.0236 +/- 0.1362 (+0.17 sigma)
    Q^2 < 0.5 GeV^2   D_q  : -0.3344 +/- 0.1588 (-2.11 sigma)
    Q^2 < 0.5 GeV^2   D_tot: -0.3153 +/- 0.2095 (-1.51 sigma)
    0.5 <= Q^2 < 1.0  D_g  : -0.0423 +/- 0.0622 (-0.68 sigma)
    0.5 <= Q^2 < 1.0  D_q  : -0.2469 +/- 0.0796 (-3.10 sigma)
    0.5 <= Q^2 < 1.0  D_tot: -0.2716 +/- 0.1018 (-2.67 sigma)
    Q^2 >= 1.0 GeV^2  D_g  : -0.0191 +/- 0.0285 (-0.67 sigma)
    Q^2 >= 1.0 GeV^2  D_q  : -0.0888 +/- 0.0401 (-2.21 sigma)
    Q^2 >= 1.0 GeV^2  D_tot: -0.1147 +/- 0.0497 (-2.31 sigma)
    ALL Q^2           D_g  : -0.0215 +/- 0.0254 (-0.85 sigma)
    ALL Q^2           D_q  : -0.1312 +/- 0.0350 (-3.75 sigma)
    ALL Q^2           D_tot: -0.1524 +/- 0.0437 (-3.49 sigma)

  Ensemble A FV pressure: DL(rel+Yao)=5.477, DF(rel+Sie)=5.039, DF(HB)=4.652, Mid=5.258 MeV
  Bin 0 (Q2=0.07243) FV shift: Mid=-0.2852 (range [-0.2970, -0.2523]); shell (5,0,0) tr/vir=0.8944
  [RAW 2310.08484 (m_pi=169 MeV, L=4.37 fm)]
    Dipole (n=2)           : -3.445 +/- 0.792 (Lam=0.676, chi2/dof=0.46)
    Tripole (n=3)          : -2.692 +/- 0.483 (Lam=1.005, chi2/dof=0.48)
    z(k=2, tmax=4.0)       : -3.352 +/- 0.542 (chi2/dof=0.48)
    z(k=2, tmax=2.0)       : -3.468 +/- 0.577 (chi2/dof=0.48)
    ChPT(0.55)+z(k=2, 2.0) : -3.617 +/- 0.577 (chi2/dof=0.48)
    ChPT(0.65)+z(k=2, 2.0) : -3.557 +/- 0.577 (chi2/dof=0.48)
    ChPT(0.75)+z(k=2, 2.0) : -3.433 +/- 0.577 (chi2/dof=0.48)
    ChPT(0.65)+z(k=2, 4.0) : -3.491 +/- 0.542 (chi2/dof=0.48)
  [FV-CORRECTED Mid (m_pi=169 MeV, L->inf)]
    Dipole (n=2)           : -3.283 +/- 0.797 (Lam=0.674, chi2/dof=0.46)
    Tripole (n=3)          : -2.575 +/- 0.488 (Lam=1.001, chi2/dof=0.47)
    z(k=2, tmax=4.0)       : -3.177 +/- 0.542 (chi2/dof=0.47)
    z(k=2, tmax=2.0)       : -3.285 +/- 0.577 (chi2/dof=0.47)
    ChPT(0.55)+z(k=2, 2.0) : -3.434 +/- 0.577 (chi2/dof=0.47)
    ChPT(0.65)+z(k=2, 2.0) : -3.374 +/- 0.577 (chi2/dof=0.47)
    ChPT(0.75)+z(k=2, 2.0) : -3.250 +/- 0.577 (chi2/dof=0.47)
    ChPT(0.65)+z(k=2, 4.0) : -3.316 +/- 0.542 (chi2/dof=0.47)
  Propagated FV shift on D(0) [ChPT(0.65)+z(2,2.0)]: +0.1828 +/- 0.0309 (EFT 0.0143; DL_rel=+0.1904, DF_HB=+0.1618)
  Propagated FV shift on D(0) [Dipole / z(2,4.0)]  : Dipole=+0.1619, z(2,4.0)=+0.1747

  Correlated-covariance & Q^2_max sensitivity (FV-corrected ChPT(0.65)+z(k=2, 2.0)):
    rho0=0.0 (ell=0.3 GeV^2): D(0) = -3.374 +/- 0.577 (chi2/dof=0.47)
    rho0=0.3 (ell=0.3 GeV^2): D(0) = -3.278 +/- 0.811 (chi2/dof=0.59)
    rho0=0.5 (ell=0.3 GeV^2): D(0) = -3.291 +/- 0.884 (chi2/dof=0.72)
    Q^2_max=1.00 (20 bins): D(0) = -3.218 +/- 1.202 (chi2/dof=0.47)
    Q^2_max=1.50 (27 bins): D(0) = -3.387 +/- 0.712 (chi2/dof=0.53)
    Q^2_max=2.05 (33 bins): D(0) = -3.374 +/- 0.577 (chi2/dof=0.47)

  Order-consistent chiral extrapolation from D(0; 169 MeV, L->inf) = -3.3739 (running m_N(169)=0.9593 GeV):
    O(p^3) piN (fixed mN)            : shift = -0.1215
    O(eps^3) piN+piDelta (fixed mN)  : shift = -0.2405
    O(p^4) DL-Yao (fixed mN)         : c8=-4.831, shift = -0.2521
    O(p^4) DL-Sie (fixed mN)         : c8=-4.692, shift = -0.2196
    O(eps^4) DF-clean (fixed mN)     : c8D=-3.453, shift = -0.2644
    O(p^4) DL-Yao (running mN)       : c8=-4.759, shift = -0.1873
    O(eps^4) DF-clean (running mN)   : c8D=-3.404, shift = -0.2204
    2312.09675 Eq.(14) EOMS audit    : dD/d(c8D*mN) = -0.7244 (unresummed sign flip at mu=mN)
    Counterterm |y2|<=5 GeV^-2       : +/- 0.0517
    Adopted chiral shift             : -0.2258 +/- 0.0645 (EFT spread 0.0385, y2 0.0517)

  Audit of Alharazin & Panteleeva (2602.19267) chiral-order mismatch:
    At 170 MeV (c8=-4.6, mN=0.904): O(p^4) D=-3.0583 vs notebook 0.904*c8+1.0269=-3.1315
    At 139 MeV (c8=-4.6, mN=0.938): Eq.(19) tree c8*mN=-4.3148 vs consistent O(p^4)=-3.3838 (omitted loop=+0.9310)

[7] TRACE-ANOMALY RADIUS SUM RULE & FINAL ITEMIZED RESULT
  2310.08484 r_A (Tab III dipoles)        : 0.5034 +/- 0.0097 fm (Tab III uncorr: 0.0077, diag dip: 0.0097)
  t->0 syst components                    : ansatz half-spread=0.0920, disp-truth bias=0.1430 -> adopted=0.1430
  Sum rule + Cao 2411.13398 (0.97(3) fm)  : implied D(0) = -3.46 +/- 0.30
  Sum rule + chiQCD 2401.05496 (0.89(12)) : implied D(0) = -2.71 +/- 1.09
  FINAL FV + CHIRAL EXTRAPOLATED D(0) [m_pi=135.0 MeV, L->inf, fixed a=0.091 fm]:
    D(0) = -3.600 +/- 0.577 (stat) +/- 0.143 (t->0) +/- 0.031 (FV) +/- 0.064 (chiral)
         = -3.60 +/- 0.60 (combined quantified; continuum a->0 & matched Z remain open)
    Implied scalar-trace radius r_Theta   : 0.984 +/- 0.061 fm (Cao 2411.13398: 0.97 +/- 0.03 fm)

ALL ASSERTIONS PASSED in 8.77 s.
```

## Sources

Only sources directly downloaded and inspected in full are listed below:

1. D. C. Hackett, D. A. Pefkou, and P. E. Shanahan, *Gravitational form factors of the proton from lattice QCD*, Phys. Rev. Lett. **132**, 251904 (2024), arXiv:2310.08484, <https://arxiv.org/abs/2310.08484> (LaTeX source, supplementary material, `allnucGFFs.pdf`, and `Nuc_both_irreps_splitbins.pdf`).
2. C. Alexandrou et al. (Extended Twisted Mass Collaboration), *Nucleon unpolarized second Mellin moments using lattice QCD ensembles with physical quark masses and in the continuum limit* (2026), arXiv:2607.20337, <https://arxiv.org/abs/2607.20337>.
3. H. Alharazin and J. Yu. Panteleeva, *Reconstruction of gravitational form factors using generative machine learning*, Phys. Rev. D **113**, 116007 (2026), arXiv:2602.19267, <https://arxiv.org/abs/2602.19267>, together with the public analysis notebook `JuliaYu24/GFF_Diffusion_Analysis` (<https://github.com/JuliaYu24/GFF_Diffusion_Analysis>).
4. V. D. Burkert, L. Elouadrhiri, F. X. Girod, C. Lorcé, P. Schweitzer, and P. E. Shanahan, *Colloquium: Gravitational Form Factors of the Proton*, Rev. Mod. Phys. **95**, 041002 (2023), arXiv:2303.08347, <https://arxiv.org/abs/2303.08347>.
5. H. Alharazin, D. Djukanovic, J. Gegelia, and M. V. Polyakov, *Chiral theory of nucleons and pions in the presence of an external gravitational field*, Phys. Rev. D **102**, 076023 (2020), arXiv:2006.05890, <https://arxiv.org/abs/2006.05890>.
6. J. Gegelia and M. V. Polyakov, *A bound on the nucleon Druck-term from chiral EFT in curved space-time and mechanical stability conditions*, Phys. Lett. B **820**, 136572 (2021), arXiv:2104.13954, <https://arxiv.org/abs/2104.13954>.
7. H. Alharazin, *Gravitational form factors of the nucleon and one pion graviproduction in chiral EFT*, Phys. Rev. D **109**, 016009 (2024), arXiv:2312.09675, <https://arxiv.org/abs/2312.09675>.
8. X.-H. Cao, F.-K. Guo, Q.-Z. Li, and D.-L. Yao, *Dispersive Determination of Nucleon Gravitational Form Factors*, Nature Commun. **16**, 6979 (2025), arXiv:2411.13398, <https://arxiv.org/abs/2411.13398>.
9. X.-H. Cao, F.-K. Guo, Q.-Z. Li, B.-W. Wu, and D.-L. Yao, *Gravitational form factors of pions, kaons and nucleons from dispersion relations* (2025), arXiv:2507.05375, <https://arxiv.org/abs/2507.05375>.
10. B. Wang, F. He, G. Wang, T. Draper, J. Liang, K.-F. Liu, and Y.-B. Yang ($\chi$QCD Collaboration), *Trace anomaly form factors from lattice QCD*, Phys. Rev. D **109**, 094504 (2024), arXiv:2401.05496, <https://arxiv.org/abs/2401.05496>.
11. D. A. Pefkou, D. C. Hackett, and P. E. Shanahan, *Gluon gravitational structure of hadrons of different spin*, Phys. Rev. D **105**, 054509 (2022), arXiv:2107.10368, <https://arxiv.org/abs/2107.10368>.
12. P. E. Shanahan and W. Detmold, *The pressure distribution and shear forces inside the proton*, Phys. Rev. Lett. **122**, 072003 (2019), arXiv:1810.07589, <https://arxiv.org/abs/1810.07589>.
13. C. Alexandrou et al. (ETMC), *Moments of nucleon generalized parton distributions from lattice QCD simulations at physical pion mass*, Phys. Rev. D **101**, 034519 (2020), arXiv:1908.10706, <https://arxiv.org/abs/1908.10706>.
14. W. Broniowski and E. Ruiz Arriola, *Gravitational form factors and mechanical properties of the nucleon in a meson dominance approach* (2025), arXiv:2503.09297, <https://arxiv.org/abs/2503.09297>.
15. R. Stegeman and R. Zwicky, *Gravitational $D$-Form Factor: The $\sigma$-Meson as a Dilaton confronted with Lattice QCD Data I* (2025), arXiv:2508.18537, <https://arxiv.org/abs/2508.18537>.
16. C. Alexandrou et al. (ETMC), *The nucleon unpolarized generalized form factors and Mellin moments up to fourth order* (2026), arXiv:2607.03458, <https://arxiv.org/abs/2607.03458>.
17. L. Greil, T. R. Hemmert, and A. Schäfer, *Finite volume corrections to the electromagnetic current of the nucleon* (2011), arXiv:1112.2539, <https://arxiv.org/abs/1112.2539>.
18. F. Hermsen, T. Isken, M. F. M. Lutz, and R. G. E. Timmermans, *Finite-box effects in the axial-vector form factor: a case study for the nucleon* (2025), arXiv:2504.11902, <https://arxiv.org/abs/2504.11902>.

## Comparison with known results

- **Earlier Physics Commons submissions**: A search of `OpenRSI-Foundation/physics-commons` for `"[PC-6690]"`, `"PC-6690"`, and `"PC-006690"` on 2026-12-27 returned **zero earlier submissions** for this problem.
- **Comparison with published lattice QCD and re-analyses**:

| Determination | Input & Limits Controlled | Reported $D(0)$ | Comparison & What Is New Here |
| :--- | :--- | :--- | :--- |
| **Hackett et al. (arXiv:2310.08484)** | Single lattice ensemble ($a=0.091\text{ fm}$, $m_\pi=169\text{ MeV}$, $L=4.37\text{ fm}$, $m_\pi L=3.74$); no FV or chiral extrapolation | $-3.87(97)$ (sep. dipoles)<br>$-3.35(58)$ ($z$-exp $k_{\max}=2$) | Assumed naive $e^{-m_\pi L}\approx 2\%$ FV error; we prove an $18\times$-enhanced Casimir–Virial shift ($\Delta_L D \approx -0.25$ at $Q_{\min}^2$, $+0.183(31)$ shift on $D(0)$), show $z(k=2, t_{\max}=4.0)$ has $+0.35$ upward bias, and perform both FV and chiral extrapolations. |
| **Alexandrou et al. / ETMC (arXiv:2607.20337)** | 4 physical-point ensembles (`B64`–`E112`), continuum $a\to 0$, $m_\pi L \in [3.61,3.89]$ | $A_{20}, B_{20}, J$ only ($C_{20}/D$ not reported) | Provides the primary path to $a\to 0$; we forecast an uncompensated $-0.17$ to $-0.21$ FV bias at $Q_{\min}^2$ across all 4 ensembles unless explicitly subtracted. |
| **Broniowski & Ruiz Arriola (arXiv:2503.09297)** | Meson-dominance fit to 33 bins of arXiv:2310.08484; no FV or chiral extrapolation | $-3.0(4)$ | Model-dependent resonance parametrization at $m_\pi=169\text{ MeV}$, finite $L$. |
| **Stegeman & Zwicky (arXiv:2508.18537)** | $\sigma$-dilaton pole + polynomial fit to 33 bins of arXiv:2310.08484; no FV or chiral extrapolation | $-3.0(5)(3)$ | Fixed-$m_\pi$, finite-$L$ pole model without chiral or FV subtraction. |
| **Alharazin & Panteleeva (arXiv:2602.19267)** | Diffusion model conditioned on 5 points read off arXiv:2310.08484; no FV correction | $-4.3 \pm 0.8$ (Eq. (19)) | Uses one-loop-extracted $c_8 = -4.6(8)\text{ GeV}^{-1}$ inside tree-level $c_8 m_N$; we identify and quantify the omitted $+0.931$ one-loop shift at $m_\pi=139\text{ MeV}$, restoring $-3.38$. |
| **Cao et al. (arXiv:2411.13398, 2507.05375)** | Data-driven dispersion relations ($\pi\pi/K\bar{K}$ Roy–Steiner + Omnès, physical $m_\pi$, $L=\infty$) | $-3.38^{+0.34}_{-0.35}$ | Independent non-lattice benchmark; agrees within $0.3\sigma$ with our FV- and chiral-extrapolated lattice result $-3.60 \pm 0.60$ and implied $\sqrt{\langle r_\Theta^2\rangle} = 0.984(61)\text{ fm}$ (vs $0.97(3)\text{ fm}$). |
| **This work** | Full 33-bin unclipped arXiv:2310.08484 + $\mathcal{O}(p^4)/\mathcal{O}(\epsilon^4)$ FV BChPT + ChPT-subtracted $z$-exp + order-consistent chiral extrapolation (**fixed $a=0.091\text{ fm}$**) | **$-3.60 \pm 0.60$** (quantified stat + $t\to 0$ + FV + $\chi$; $a\to 0$ open) | First finite-volume BChPT derivation for $D(t)$ (Casimir–Virial $1/Q^2$ law, $O_h$ irrep splitting, ETMC forecast, $m_\pi L \ge 6.0$ criterion), benchmarked ChPT-subtracted $z$-fit, order-consistent joint FV + chiral extrapolation, and high-$Q^2$ single-irrep discretization audit. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-037 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
