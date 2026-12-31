## Result

We establish four quantitative theoretical and analytical results advancing the infinite-volume, small-$t$, and physical-pion-mass control of lattice QCD determinations of the proton gravitational form factor $D(t)$ and its forward limit $D(0)$, while explicitly revising and withdrawing three overstated claims from the earlier submission (Issue #11971):

1. **4D Covariant Boosted-Frame, Actual-Operator, Joint-$(A,J,D)$ Finite-Volume BChPT**:
   Extending finite-volume baryon chiral perturbation theory (BChPT) from the heavy-baryon Breit-frame spatial trace to a full 4D covariant $\mathcal{O}(p^3) + \mathcal{O}(p^4)$ ($c_1, c_2, c_3$) evaluation of all ten spacetime components $\Delta_L T^{\mu\nu}(p, p'; L)$ for arbitrary boosted on-shell momenta $(p, p')$ and all spin channels $(s, s')$, we compute the finite-volume shift directly for the **actual hypercubic irrep operators** of Hackett, Pefkou, and Shanahan (arXiv:2310.08484 Eqs. (27)–(28): $\tau_1^{(3)}$ including $T_{44}$ and $\tau_3^{(6)}$ including $T_{14}, T_{24}, T_{34}$), **actual boosted kinematics**, and **actual joint $(A, J, D)$ overdetermined linear system** (verified 10/10 against the printed kinematic coefficients $(t, K^A, K^B, K^D)$ on `testbumps_irrep1.pdf` and `testbumps_irrep2.pdf`, and satisfying the 4D boosted off-forward Ward–Takahashi identities to $1.7\times 10^{-10}$ at $\mathcal{O}(p^3)$ and $\le 1.0\times 10^{-16}$ for $c_1, c_2, c_3$ individually).
   - **Casimir–Virial $1/Q^2$ Enhancement vs. Boosted Suppression**: In the rest frame ($\vec{p} = \mathbf{0}$), the finite-volume Virial theorem $\Delta_L T^{ij}(\mathbf{0}; L)/(2 m_N) = \delta^{ij} P_{\mathrm{FV}}(L)$ ($P_{\mathrm{FV}} = -\frac{1}{3} L \partial_L \Delta_L m_N > 0$) and Ward identity force a $1/Q^2$-enhanced negative shift $-\frac{4 m_N P_{\mathrm{FV}}}{Q^2} \propto -(M_\pi L)(M_\pi L + 1) e^{-M_\pi L}$. At boosted momenta, however, the oscillatory Poisson phase $e^{i\alpha_3 L \vec{n}\cdot\vec{p}}$ suppresses both the energy shift and the stresses anisotropically (at $\vec{p} = \frac{2\pi}{L}(1,0,-1)$ on Ensemble A, $\mathcal{O}(p^3)$ $\Delta_L E(\vec{p}) = +1.3180\text{ MeV}$ is $22.3\%$ smaller than rest-frame $\Delta_L m_N = +1.6960\text{ MeV}$, $\Delta_L T^{11,33}/(2E) = +1.9470\text{ MeV}$ is $34.3\%$ smaller than $+2.9643\text{ MeV}$, $\Delta_L T^{22}/(2E) = +2.5499\text{ MeV}$ is $14.0\%$ smaller, matching $-L_i \partial_{L_i} \Delta_L E(\vec{p}; \vec{L})$ to $10^{-6}\text{ MeV}$, while $\Delta_L T^{0i}_{\mathrm{fwd}} = 0$).
   - **Hackett et al. Ensemble A (`arXiv:2310.08484`, $m_\pi = 169\text{ MeV}$, $L = 4.368\text{ fm}$, $m_\pi L = 3.74$, measured $a m_N = 0.4169 \implies m_{N,L} = 0.9040\text{ GeV}$)**: Enforcing the actual two-point momentum cut $|\vec{p}|^2, |\vec{p}'|^2 \le 10(2\pi/L)^2$ (arXiv:2310.08484 Supp. Mat.) and $|\vec{\Delta}|^2 \le 25(2\pi/L)^2$ matches the published $Q^2$ bin centers to $\sim 0.0002\text{--}0.003\text{ GeV}^2$ across the dataset. Evaluating all 301 unique $O_h$ boosted orbits covering **all 33 connected bins** ($Q^2 \le 2.00\text{ GeV}^2$, 175 orbits) and **gluon/disconnected Bins 0–10** ($Q^2 \le 0.48\text{ GeV}^2$, 198 orbits) shows that the actual boosted joint-$(A,J,D)$ shift is $20\text{--}35\%$ smaller and far more operator-dependent than the Breit-frame spatial trace ($-0.285$ in the earlier submission; Virial pole $-0.2743$ at $m_{N,L}$):
     - Connected kinematics ($\vec{p}' \in \frac{2\pi}{L}\{(1,0,-1), (-2,-1,0), (-1,-1,-1)\}$, $|\vec{p}|^2 \le 10$, $s=s'=1/2$, Yao LECs): Bin 0 ($Q^2 = 0.0724\text{ GeV}^2$) gives $\Delta_L D_{\tau_1} = -0.2415$, $\Delta_L D_{\tau_3} = -0.0350$ ($6.9\times$ smaller because spatial off-diagonal $\tau_3^{(6)}$ has $K^D = 0$ at $|\vec{\Delta}|^2 = 1$, leaving only boosted $T_{j4}$ where $\Delta_L T^{0j}_{\mathrm{fwd}} = 0$), combined OLS $= -0.2089$ ($c$-bin uniform $-0.2220$; Siemens LECs $-0.1879$; $\mathcal{O}(p^3)$ only $-0.0950$).
     - Gluon/disconnected kinematics (all $|\vec{p}|^2, |\vec{p}'|^2 \le 10$, all 4 spin channels, Yao LECs): Bin 0 gives $\Delta_L D_{\tau_1} = -0.2310$, $\Delta_L D_{\tau_3} = -0.0167$ ($13.8\times$ smaller), combined OLS $= -0.1893$ ($c$-bin uniform $-0.2198$; Siemens LECs $-0.1706$; $\mathcal{O}(p^3)$ only $-0.0807$), closely tracking connected kinematics across all Bins 0–10 ($0.60\text{--}0.82\times$ the Breit-frame Virial pole).
     - Propagating onto $D(0)$ of arXiv:2310.08484 yields a tight combined-irrep ($\tau_1+\tau_3$) shift of $\Delta_{\mathrm{FV}} D(0) \in [+0.109, +0.141]$ for $z(k=2, t_{\max}=4.0)$ (and $[+0.114, +0.147]$ for $z(k=2, t_{\max}=2.0)$), spanning $[+0.084, +0.200]$ across all single-irrep ($\tau_1$-only, $\tau_3$-only), $c$-bin weighting, kinematic, LEC, and high-$Q^2$ ($Q^2 > 0.5\text{ GeV}^2$) chiral-tail-damping variants. Because arXiv:2310.08484 does not publish its per-$c$-bin covariance matrix $\mathrm{Cov}(\mathbf{ME}_t)$ (which determines the relative weighting of $\tau_1^{(3)}$, $\tau_3^{(6)}$, quark, and gluon $c$-bins), a unique point-by-point FV correction cannot be determined from published data; we therefore **withdraw** the earlier Breit-frame-corrected $D(0) = -3.60 \pm 0.60$ (and its $+0.183 \pm 0.031_{\mathrm{FV}}$ shift) and adopt the actual-operator boosted FV envelope $\Delta_{\mathrm{FV}} D(0) = +0.125 \pm 0.075_{\mathrm{FV}}$ on $z(k=2, t_{\max}=4.0)$ (alongside the FV-uncorrected benchmark).
   - **ETMC Physical-Point Rest-Sink Ensembles (`arXiv:2607.20337`: `B64`, `C80`, `D96`, `E112`, $m_\pi L \in [3.61, 3.89]$ from Table I $(a, L/a, m_\pi)$; Table I prints $3.62\text{--}3.90$)**: Because ETMC evaluates connected three-point functions in the **rest-sink frame** $\vec{p}' = \mathbf{0}$ (avoiding boosted sink-phase suppression), the exact 4D covariant actual-operator joint-$(A, J, D)$ shift at $\vec{\Delta} = (1,0,0)$ remains at full Casimir–Virial strength: $\Delta_L D = -0.2239$ (`B64`), $-0.1860$ (`C80`), $-0.1771$ (`D96`), and $-0.1840$ (`E112`) for Yao LECs ($-0.2023$ to $-0.1608$ Siemens; $\Delta_L A \in [+0.0026, +0.0038]$, $\Delta_L J \in [+0.0007, +0.0010]$), with strong $(1,1,0)$ irrep splitting (`B64`: $\tau_1 = -0.2101$, $\tau_3 = -0.0661$, combined $-0.1050$). For rest-sink or Breit-frame extractions at physical isoQCD ($m_\pi = 135.0\text{ MeV}$), reducing the unsubtracted FV shift below $1\%$ at $Q_{\min}^2$ requires $m_\pi L \ge 6.0$ ($L \ge 8.8\text{ fm}$; at $m_\pi L = 4.0$, $|\Delta_L D/D| = 5.2\%$ despite $e^{-4} = 1.8\%$).

2. **Unbiased Audit of $t \to 0$ Extrapolation and Withdrawal of the Threshold-Subtraction Bias-Reduction Claim**:
   We **withdraw** the earlier claim that ChPT-threshold-subtracted $z$-expansion cuts $t \to 0$ extrapolation bias by $>55\%$ and withdraw the $\pm 0.143_{t\to 0}$ uncertainty derived from it:
   - By linearity of generalized least squares ($\hat{D}(0) = \mathbf{w}_0^T \mathbf{y}$), subtracting $D_{2\pi}^{\mathrm{ChPT}}(Q^2; \Lambda_{\mathrm{cut}})$ shifts $\hat{D}(0)$ by a **data-independent constant** $\Delta_{\mathrm{sub}} = d(0) - \mathbf{w}_0^T \mathbf{d}$, equal to $-0.0891$ ($\Lambda_{\mathrm{cut}} = 0.65\text{ GeV}, t_{\max} = 2.0\text{ GeV}^2$), $-0.1492$ ($\Lambda_{\mathrm{cut}} = 0.55$), $+0.0348$ ($\Lambda_{\mathrm{cut}} = 0.75$), and $-0.1393$ ($\Lambda_{\mathrm{cut}} = 0.65, t_{\max} = 4.0$).
   - On the ChPT-dispersive truth `Disp-ChPT Soft (-3.40)`, changing $t_{\max}$ from $4.0$ to $2.0\text{ GeV}^2$ alone accounts for **$54.3\%$** ($+0.338 \to +0.232$) of the quoted gain, while the fixed $-0.089$ subtraction shifts $+0.232 \to +0.143$.
   - Across 14 diverse ground truths (including dispersive curves *without* the subtracted ChPT spectral function, meson-dominance curves, dipole, four tripoles, quadpole, and exact $z(k=2)$), threshold subtraction **worsens** the bias on 9 of 14 curves. In particular, for a tripole truth with $\Lambda = 1.00\text{ GeV}$ and $D(0) = -2.70$ (matching the lattice tripole fit $D(0) = -2.692$, $\Lambda = 1.005\text{ GeV}$), noiseless bias worsens from $-0.396$ (`z(2,4.0)`) and $-0.489$ (`z(2,2.0)`) to $-0.579$ (`ChPT(0.65)+z(2,2.0)`), and 500-trial noisy Monte Carlo RMSE degrades from $0.662$ and $0.745$ to $0.805$ ($1\sigma$ coverage dropping from $56.4\%$ to $47.8\%$).
   - Accordingly, we drop threshold subtraction from the primary estimator, adopt plain unconstrained $z(k=2, t_{\max}=4.0)$ (matching arXiv:2310.08484 Table I and offering balanced minimax bias across dispersive and tripole truths), and revise the $t \to 0$ systematic uncertainty upward by $3\times$ to $\pm 0.432_{t\to 0}$ (covering the full 5-ansatz fit half-spread on the 33-bin data, $0.432$, and the benchmark bias magnitude across dispersive and tripole $\Lambda=1.0\text{ GeV}$ truths).

3. **Physical-Pion-Mass, Infinite-Volume Extrapolation of the 33-Bin Dataset (Fixed $a = 0.091\text{ fm}$) with Explicit Uncorrelated vs. Correlated-Bin Uncertainties**:
   From unclipped vector extraction of all 33 $D(t)$ bins and 34 $A(t)$ bins of arXiv:2310.08484 (consistent via $D_{\mathrm{tot}} = D_g + D_q$ and $A_{\mathrm{tot}} = A_g + A_q$ to $1.0\times 10^{-6}$):
   - Plain $z(k=2, t_{\max}=4.0)$ on raw finite-volume data yields $D(0; m_\pi = 169\text{ MeV}, L = 4.37\text{ fm}) = -3.352 \pm 0.542_{\mathrm{stat,uncorr}}$ assuming **uncorrelated $t$-bins** (cf. Hackett et al.'s published full-covariance value $-3.35 \pm 0.58$ in Table I, and correlated-bin covariance stress tests $\rho_{ij} = \rho_0 e^{-|Q_i^2-Q_j^2|/0.3\text{ GeV}^2}$ giving $\pm 0.763$ to $\pm 0.830$ at $\rho_0 = 0.3\text{--}0.5$; for $z(k=2, t_{\max}=2.0)$ the corresponding raw value is $-3.468 \pm 0.577_{\mathrm{stat,uncorr}}$, inflating to $\pm 0.811\text{--}0.884$ at $\rho_0 = 0.3\text{--}0.5$).
   - Applying the actual-operator boosted FV envelope $\Delta_{\mathrm{FV}} D(0) = +0.125 \pm 0.075_{\mathrm{FV}}$ yields $D(0; 169\text{ MeV}, L \to \infty) = -3.227$, and order-consistent $\mathcal{O}(p^4)/\mathcal{O}(\epsilon^4)$ BChPT chiral extrapolation to isoQCD $m_\pi = 135.0\text{ MeV}$ adds $\Delta_\chi D(0) = -0.225 \pm 0.064_\chi$, giving our revised fixed-$a = 0.091\text{ fm}$ estimate:
     $$D(0;\, m_\pi = 135.0\text{ MeV},\, L \to \infty,\, a = 0.091\text{ fm}) = -3.451 \pm 0.542_{\mathrm{stat,uncorr}}\,[\text{pub.\ full-cov: } 0.580;\text{ corr.\ }\rho_0\!=\!0.3\text{--}0.5\text{: } 0.763\text{--}0.830] \pm 0.432_{t\to 0} \pm 0.075_{\mathrm{FV}} \pm 0.064_\chi$$
     $$= -3.45 \pm 0.70\;(\text{uncorrelated bins}) \quad\big|\quad -3.45 \pm 0.73\;(\text{published full-cov stat}) \quad\big|\quad -3.45 \pm (0.88\text{--}0.94)\;(\text{correlated-bin stress test}).$$
     Without applying any FV subtraction to arXiv:2310.08484 (chiral extrapolation only), the corresponding benchmark is $D(0) = -3.58 \pm 0.70\;(\text{uncorr}) \mid \pm 0.73\;(\text{pub.\ full-cov}) \mid \pm (0.88\text{--}0.94)\;(\text{corr})$; using $z(k=2, t_{\max}=2.0)$ gives $-3.56 \pm 0.76\;(\text{uncorr, stat } 0.58) \mid \pm (0.95\text{--}1.02)\;(\text{corr, stat } 0.81\text{--}0.88)$. Via the exact identity $\langle r_\Theta^2 \rangle = \langle r_A^2 \rangle - \frac{9 D(0)}{2 m_N^2}$ (with $\sqrt{\langle r_A^2 \rangle} = 0.5034 \pm 0.0097\text{ fm}$), our baseline implies $\sqrt{\langle r_\Theta^2 \rangle} = 0.969 \pm 0.072\text{ fm}$ (uncorr) $\mid \pm 0.075\text{ fm}$ (pub. full-cov) $\mid \pm 0.097\text{ fm}$ ($\rho_0 = 0.5$), agreeing with the dispersive determination of Cao et al. (arXiv:2411.13398: $D(0) = -3.38^{+0.34}_{-0.35}$, $\sqrt{\langle r_\Theta^2 \rangle} = 0.97 \pm 0.03\text{ fm}$).

4. **Resolution of the Chiral-Order Mismatch in arXiv:2602.19267 and Correlated Audit of the Single-Irrep $\tau_1^{(3)} - \tau_3^{(6)}$ Offset**:
   - Alharazin & Panteleeva (arXiv:2602.19267) extract $c_8 = -4.6 \pm 0.8\text{ GeV}^{-1}$ at $m_\pi = 170\text{ MeV}$ via a one-loop relation ($D(0) = 0.904\,c_8 + 1.0269$) but evaluate Eq. (19) at $m_\pi = 139\text{ MeV}$ using tree-level $c_8 m_N = -4.31$, omitting the $+0.931$ one-loop shift; consistent $\mathcal{O}(p^4)$ order restores $D(0) = -3.38$.
   - We **withdraw** the earlier statement that the nominal $-3.75\sigma$ ($D_q$, all 33 bins) / $-2.31\sigma$ ($D_{\mathrm{tot}}$, $Q^2 \ge 1.0\text{ GeV}^2$) $\tau_1^{(3)} - \tau_3^{(6)}$ offset in arXiv:2310.08484 Fig. 13 (S9) "isolates and confirms" a discretization or renormalization effect. Incorporating only the known $100\%$-bin-correlated renormalization-matrix uncertainties from arXiv:2310.08484 Eq. (42) already lowers the all-bin $D_q$ significance from $-3.75\sigma$ to $-3.36\sigma$ (GLS; $D_{\mathrm{tot}}$: $-3.49\sigma \to -2.86\sigma$), and moderate bin-to-bin correlations ($\rho_{\mathrm{bin}} \in [0.2, 0.5]$, $\ell \in [0.3, 0.5]\text{ GeV}^2$, $\rho_{\mathrm{irrep}} = 0$) reduce it to $-2.16\sigma$ to $-2.51\sigma$ (GLS) and $-1.62\sigma$ to $-2.56\sigma$ (diagonal-weighted mean), falling to $-1.46\sigma$ at $\ell = 10\text{ GeV}^2$ and to $-1.65\sigma$ to $-1.82\sigma$ (GLS) / $-1.15\sigma$ to $-1.66\sigma$ (diag-wt) in the FV-free $Q^2 \ge 1.0\text{ GeV}^2$ region. Because unknown positive cross-irrep correlation $\rho_{\mathrm{irrep}} > 0$ from shared gauge configurations pulls in the opposite direction ($-2.89\sigma$ to $-3.46\sigma$ at $\rho_{\mathrm{bin}}=0.3, \rho_{\mathrm{irrep}}=0.3\text{--}0.5$), the offset is suggestive rather than statistically confirmed without the unpublished joint bin-and-irrep covariance matrix.

## Claim

partial result

## Which open part

PC-6690 asks for a continuum-, infinite-volume-, and physical-pion-mass-extrapolated lattice QCD determination of $D(t)$ and $D(0)$ with quark-disconnected contributions, consistent quark–gluon renormalization, and quantified $t \to 0$ extrapolation uncertainty.

- **Parts addressed here**:
  1. **Infinite-volume limit ($L \to \infty$) for actual measured lattice operators and kinematics**: 4D covariant $\mathcal{O}(p^3)+\mathcal{O}(p^4)$ finite-volume BChPT for all ten EMT components $\Delta_L T^{\mu\nu}(p, p'; L)$, exact 10/10 reproduction of arXiv:2310.08484's Eqs. (27)–(28) operator projections and kinematics, boosted anisotropic Virial theorem, actual boosted connected and gluon/disconnected FV envelopes for arXiv:2310.08484, actual rest-sink ($\vec{p}' = \mathbf{0}$) forecasts for ETMC's physical-point ensembles (`B64–E112`, arXiv:2607.20337), and the $m_\pi L \ge 6.0$ rest-sink/Breit volume criterion.
  2. **Quantified $t \to 0$ extrapolation uncertainty**: Exact algebraic characterization of threshold-subtracted $z$-expansion (fixed data-independent shift $-0.089$), separation of $t_{\max}$ from subtraction, balanced 14-truth + 3-truth noisy Monte Carlo benchmark showing why subtraction fails on tripole/hard truths, and an honest $\pm 0.432_{t\to 0}$ systematic uncertainty on plain $z(k=2, t_{\max}=4.0)$.
  3. **Controlled physical-pion-mass extrapolation & statistical/irrep correlation audit**: Order-consistent $\mathcal{O}(p^4)/\mathcal{O}(\epsilon^4)$ BChPT chiral extrapolation ($169 \to 135.0\text{ MeV}$), explicit calibration of diagonal vs. correlated-bin statistical errors against arXiv:2310.08484 Table I/III, correlated single-irrep $\tau_1^{(3)} - \tau_3^{(6)}$ sensitivity audit, resolution of the chiral-order mismatch in arXiv:2602.19267, and cross-check with the scalar-trace radius identity.
- **Parts remaining open**:
  1. **Continuum limit ($a \to 0$) and matched quark–gluon renormalization**: Only a single lattice spacing ($a = 0.091\text{ fm}$, arXiv:2310.08484) currently has published full quark (connected + disconnected) + gluon $D(t)$ with quark–gluon mixing, and its RI-MOM renormalization factors were computed on a coarser, heavier ensemble ($a = 0.1167\text{ fm}$, $m_\pi = 450\text{ MeV}$). Controlling $a \to 0$ and matched renormalization requires new multi-spacing lattice simulations (e.g., releasing $C_{20}(Q^2) = D(Q^2)/4$ on ETMC's four physical-point ensembles in arXiv:2607.20337).
  2. **Unpublished covariance matrices of arXiv:2310.08484**: Neither the $33\times 33$ bin-to-bin bootstrap covariance matrix of $D(t)$, nor the per-$c$-bin covariance $\mathrm{Cov}(\mathbf{ME}_t)$ entering the simultaneous $\mathbb{RK}_t$ inversion, nor the joint $\tau_1^{(3)}/\tau_3^{(6)}$ covariance matrix is publicly released. Consequently, (a) the actual-operator boosted FV correction on arXiv:2310.08484 is bounded by an envelope ($+0.125 \pm 0.075$) rather than fixed to a unique point shift, (b) our primary statistical error quotes uncorrelated, published full-covariance, and correlated-bin stress-test values together, and (c) the single-irrep $\tau_1 - \tau_3$ offset remains suggestive rather than confirmed.

## Derivation

### 1. 4D Covariant Boosted-Frame Finite-Volume BChPT for Actual Lattice Operators and Joint $(A, J, D)$ Extraction

#### 1.1 Exact Reproduction of arXiv:2310.08484 Operators, Kinematics, and Spin Projectors
In arXiv:2310.08484 Eq. (1) (metric $g_{\mu\nu} = \mathrm{diag}(+1,-1,-1,-1)$, $P = \frac{1}{2}(p+p')$, $\Delta = p'-p$, $t = \Delta^2 = -Q^2 \le 0$), the conserved proton EMT matrix element is
$$\langle N(p', s') | \hat{T}^{\mu\nu}(0) | N(p, s) \rangle = \bar{u}(p', s') \left[ A(t) \frac{P^\mu P^\nu}{m_N} + J(t) \frac{i (P^\mu \sigma^{\nu\rho} + P^\nu \sigma^{\mu\rho}) \Delta_\rho}{2 m_N} + D(t) \frac{\Delta^\mu \Delta^\nu - g^{\mu\nu}\Delta^2}{4 m_N} \right] u(p, s),$$
where $J(t) = \frac{1}{2}[A(t)+B(t)]$ via the Gordon identity $\gamma^{\{\mu} P^{\nu\}} = \frac{P^\mu P^\nu}{m_N} + \frac{i P^{\{\mu}\sigma^{\nu\}\rho}\Delta_\rho}{2 m_N}$ (so $(A, J, D)$ and $(A, B, D)$ are linearly equivalent and yield identical $D(t)$). Using Euclidean-to-Minkowski continuation $T_{44}^E = T_M^{00}$, $T_{4j}^E = -i T_{M,0j} = +i T_M^{0j}$, $T_{jk}^E = -T_M^{jk}$, the nine measured traceless symmetric operators of arXiv:2310.08484 Eqs. (27)–(28) (and arXiv:2307.11707 Sec. III) map (up to overall signs modded out by $c$-binning) to
$$\tau_1^{(3)}: \quad \tfrac{1}{2}(T^{11}+T^{22}-T^{33}+T^{00}), \quad \tfrac{1}{\sqrt{2}}(T^{11}-T^{22}), \quad \tfrac{1}{\sqrt{2}}(T^{33}+T^{00}),$$
$$\tau_3^{(6)}: \quad \sqrt{2}\,T^{12}, \quad \sqrt{2}\,T^{13}, \quad i\sqrt{2}\,T^{01}, \quad \sqrt{2}\,T^{23}, \quad i\sqrt{2}\,T^{02}, \quad i\sqrt{2}\,T^{03}.$$
Note that $\tau_1^{(3)}$ explicitly mixes $T^{00}$ ($T_{44}^E$) with diagonal spatial components, while $\tau_3^{(6)}$ includes the three temporal-spatial momentum-density components $T^{0j}$ ($T_{j4}^E$). In the lattice three-point-to-two-point ratio (arXiv:2310.08484 Eq. (32); arXiv:2107.10368 Eq. (A10)), with spin projectors $\Gamma_{00} = P_+(1+i\gamma^1\gamma^2)$, $\Gamma_{11} = P_+(1-i\gamma^1\gamma^2)$, $\Gamma_{01} = P_+\gamma^3(\gamma^1+i\gamma^2)$, $\Gamma_{10} = P_+\gamma^3(\gamma^1-i\gamma^2)$ ($P_+ = \frac{1+\gamma^0}{2}$),
$$R_{\mathcal{R}\ell s' s}(p', p) = \frac{\mathrm{Tr}\!\left[\Gamma_{s' s}\,(\not{p}'+m_N)\,\mathcal{O}_{\mathcal{R}\ell}\,(\not{p}+m_N)\right]}{4\sqrt{E_{\vec{p}'} E_{\vec{p}} (E_{\vec{p}'}+m_N)(E_{\vec{p}}+m_N)}} = K^A A(t) + K^J J(t) + K^D D(t).$$
Evaluating $K^A, K^B, K^D$ with the measured Ensemble A nucleon mass $a m_N = 0.4169$ ($m_{N,L} = 0.9040\text{ GeV}$ at $a = 0.091\text{ fm}$) over the three connected sink momenta $\vec{p}' \in \frac{2\pi}{L}\{(1,0,-1), (-2,-1,0), (-1,-1,-1)\}$, $|\vec{p}|^2 \le 10(2\pi/L)^2$, and single spin channel $s=s'=1/2$ reproduces **10/10** printed column headers $(t, K^A, K^B, K^D)$ of arXiv:2310.08484's `testbumps_irrep1.pdf` ($\tau_1^{(3)}$) and `testbumps_irrep2.pdf` ($\tau_3^{(6)}$) to the last printed digit. Note also that boosted kinematics produce $Q^2 = \vec{\Delta}^2 - (E_{\vec{p}'}-E_{\vec{p}})^2 < (2\pi/L)^2 = 0.0806\text{ GeV}^2$ (down to $0.067\text{ GeV}^2$ and Bin 0 at $0.07243\text{ GeV}^2$).

#### 1.2 Covariant 4D $\mathcal{O}(p^3)$ and $\mathcal{O}(p^4)$ Finite-Volume Matrix Elements and Exact Identities
On a spatial cubic torus $\mathbb{T}_L^3$ (continuous Euclidean $k_4$, quantized spatial loop momentum $\vec{k} = \frac{2\pi}{L}\vec{n}_k$, $T = 2L$ with $e^{-m_\pi T} = 5.6\times 10^{-4}$), Poisson summation maps any covariant 4D loop integral to a sum over nonzero winding vectors $\vec{r} = L\vec{n}$ ($\vec{n} \in \mathbb{Z}^3 \setminus \{\mathbf{0}\}$):
$$\Delta_L \int \frac{d^4 \ell}{(2\pi)^4} \frac{\ell^{\alpha_1}\cdots\ell^{\alpha_d}\, e^{i\vec{r}\cdot(\vec{\ell}+\vec{s})}}{(\ell^2 - M^2 + i0)^N}$$
which evaluates analytically via modified Bessel functions $K_{|N-2-k|}(M|\vec{r}|)$ and spatial derivatives with respect to $\vec{r}$ (requiring no UV cutoff because $\vec{r} \neq \mathbf{0}$ regulates all short-distance behavior).

1. **Covariant $\mathcal{O}(p^3)$ ($\pi N$ loops)**: From the curved-spacetime chiral Lagrangian of Alharazin et al. (arXiv:2006.05890 Eq. (11)), the finite-volume 1PI EMT vertex $\Delta_L \Gamma_{(3)}^{\mu\nu}(p, p'; L)$ comprises four diagrams: (a) two-pion triangle (EMT on the pion line, $V_\pi^{\mu\nu}(k_1, k_2) = k_1^\mu k_2^\nu + k_2^\mu k_1^\nu - g^{\mu\nu}(k_1\cdot k_2 - M_\pi^2)$), (b,c) left/right $\pi N$-EMT contact diagrams, and (d) nucleon-line triangle (EMT on the internal nucleon line). Together with the finite-volume nucleon self-energy $\Delta_L \Sigma_{(3)}(p; L)$, the on-shell energy shift $\Delta_L E(\vec{p}) = \bar{u}(p)\Delta_L\Sigma(p)u(p)/(2 E_{\vec{p}})$, and the exact first-order finite-volume LSZ pole-residue shift $\Delta_L \Pi(\vec{p}) = 2 E_L(\vec{p})\mathrm{Res}_{q_0 = E_L(\vec{p})} [\not{q} - m_N - \Delta_L\Sigma(q)]^{-1} - (\not{p}+m_N)$ (accounting for Lorentz-symmetry breaking in the Dirac propagator residue on $\mathbb{T}_L^3$), the complete on-shell matrix-element shift is
   $$\Delta_L M_{s's}^{\mu\nu}(p, p'; L) = \mathrm{Tr}\!\left[\Gamma_{s's}\left(\Delta_L\Pi(\vec{p}') V_N^{\mu\nu}\Pi_0(\vec{p}) + \Pi_0(\vec{p}')\bigl(\Delta_L V_{N,\mathrm{kin}}^{\mu\nu} + \Delta_L\Gamma^{\mu\nu}\bigr)\Pi_0(\vec{p}) + \Pi_0(\vec{p}') V_N^{\mu\nu}\Delta_L\Pi(\vec{p})\right)\right],$$
   where $\Delta_L V_{N,\mathrm{kin}}^{\mu\nu}$ shifts $p_0 \to E_{\vec{p}}+\Delta_L E(\vec{p})$ and $p'_0 \to E_{\vec{p}'}+\Delta_L E(\vec{p}')$ inside the tree vertex. For arbitrary boosted lattice momenta $\vec{p}, \vec{p}'$, this satisfies the **exact 4D off-forward Ward–Takahashi identity**
   $$\Delta_\mu \Delta_L M^{\mu\nu}(p, p'; L) + (\Delta_L E_{\vec{p}'} - \Delta_L E_{\vec{p}}) M_0^{0\nu}(p, p') = 0$$
   verified to $1.7\times 10^{-10}$ across all four spin channels.
2. **Boosted Anisotropic Virial Theorem**: At forward boosted momentum $\vec{p} = \frac{2\pi}{L}(1, 0, -1)$, the 4D covariant $\mathcal{O}(p^3)$ forward matrix element obeys $\Delta_L T^{00}(\vec{p})/(2 E_{\vec{p}}) = \Delta_L E(\vec{p}) = +1.3180\text{ MeV}$ ($22.3\%$ smaller than rest-frame $\Delta_L m_N = +1.6960\text{ MeV}$), $\Delta_L T^{0i}(\vec{p})/(2 E_{\vec{p}}) = 0$ (to $1.5\times 10^{-11}\text{ MeV}$), and anisotropic diagonal stresses $\Delta_L T^{ii}(\vec{p})/(2 E_{\vec{p}}) = -L_i \frac{\partial \Delta_L E(\vec{p}; \vec{L})}{\partial L_i}\big|_{\vec{n}_p\,\mathrm{fixed}}$: $+1.9470\text{ MeV}$ along boosted axes $x, z$ ($-34.3\%$ vs. rest-frame $+2.9643\text{ MeV}$) and $+2.5499\text{ MeV}$ along the transverse axis $y$ ($-14.0\%$), matching the anisotropic $L_i$-derivatives to $< 10^{-6}\text{ MeV}$, plus a nonzero forward off-diagonal shear stress $\Delta_L T^{13}/(2 E) = +0.2422\text{ MeV}$. This oscillatory phase damping $e^{i\alpha_3 L \vec{n}\cdot\vec{p}}$ is the primary microscopic mechanism suppressing boosted FV shifts relative to the Breit frame.
3. **Covariant $\mathcal{O}(p^4)$ ($c_1, c_2, c_3$)**: From the $\mathcal{O}(p^2)$ curved-spacetime $\pi N$ EMT obtained by vielbein variation in Alharazin et al. (arXiv:2006.05890 Eq. (11)), the 4D finite-volume shift consists of the two-pion bubble and one-pion tadpoles for $c_1, c_2, c_3$, including the momentum-dependent $c_2$ scalar self-energy $\Delta_L\Sigma_{c_2}(p) = -\frac{3 i c_2}{m_N^2 F_\pi^2} p_\alpha p_\beta \Delta_L I_1^{\alpha\beta}$ and all four $c_2$ tadpoles of Eq. (11), notably the **spin-dependent $c_2$ total-derivative tadpole** arising from the spin-connection variation $\frac{i c_2}{16 m_N^2}\partial^\rho\bigl[\langle u^\alpha u^\beta\rangle (\partial_\alpha\bar\Psi\eta_{\beta\nu}\sigma_{\rho\mu}\Psi - \bar\Psi\eta_{\beta\nu}\sigma_{\rho\mu}\partial_\alpha\Psi) + (\alpha\leftrightarrow\beta) + (\mu\leftrightarrow\nu)\bigr]$, which yields $\Delta_L\Gamma^{\mu\nu}_{c_2,\mathrm{spin}} = \frac{3 c_2}{2 m_N^2 F_\pi^2} (P_\alpha \Delta_L I_1^{\alpha\nu} \Delta_\rho \sigma^{\rho\mu} + (\mu \leftrightarrow \nu))$. Because $\Delta_L\Sigma_{c_2}(p') \neq \Delta_L\Sigma_{c_2}(p)$ whenever $|\vec{p}'| \neq |\vec{p}|$, this spin-dependent tadpole is strictly required to close the off-forward 4D 1PI Ward–Takahashi identity $\Delta_\mu \Delta_L \Gamma_c^{\mu\nu} = -p^\nu \Delta_L\Sigma_c(p') + p'^\nu \Delta_L\Sigma_c(p) - \frac{i}{4}(\Delta_L\Sigma_c(p') \sigma^{\nu\rho}\Delta_\rho - \sigma^{\nu\rho}\Delta_\rho \Delta_L\Sigma_c(p))$, which we verify individually to $1.0\times 10^{-16}$ ($c_1$), $1.5\times 10^{-18}$ ($c_2$), and $3.1\times 10^{-18}$ ($c_3$). In the Breit frame, our heavy-baryon $\mathcal{O}(\epsilon^3)$ $\Delta(1232)$ check confirms $1.0\%$ $\Delta$-resonance saturation at $(1,0,0)$ ($\Delta$-full Siemens $-0.2235$ vs. $\Delta$-less Siemens $-0.2212$, cf. $\Delta$-less Yao $-0.2482$), justifying the use of covariant $\Delta$-less Yao and Siemens LEC sets to bracket the chiral EFT uncertainty.
4. **Lattice Ratio Shift and Mass-Shift Cancellation**: Because arXiv:2310.08484 computes $\mathbf{K}$ using the measured finite-volume rest mass $m_{N,L} = m_N + \Delta_L m_N(\mathbf{0})$, the finite-volume distortion of the lattice ratio is
   $$\Delta_L^{\mathrm{lat}} R = \frac{\Delta_L M - (\Delta_L \ln \mathcal{D})\, M_0}{\mathcal{D}_0} - \frac{\partial R_{\mathrm{tree}}(m_N)}{\partial m_N}\,\Delta_L m_N(\mathbf{0}),$$
   where $\Delta_L \ln \mathcal{D}$ propagates the exact finite-volume two-point energy and residue shifts. A pure Lorentz-invariant scalar mass shift cancels identically in $\Delta_L^{\mathrm{lat}} R$ (verified to $7.6\times 10^{-11}$).

#### 1.3 Actual Boosted-Frame (`2310.08484`) and Rest-Sink (`2607.20337`) Joint-$(A, J, D)$ Results
Exploiting exact $O_h$ spinor-Lorentz covariance $\Delta_L M^{\mu\nu}(R\vec{p}, R\vec{p}') = \Lambda^\mu_{\;\alpha}\Lambda^\nu_{\;\beta} S(R)\Delta_L M^{\alpha\beta}(\vec{p}, \vec{p}') S(R)^{-1}$ (verified across all 48 group elements to $1.6\times 10^{-11}$), and enforcing the actual two-point momentum cut $|\vec{p}|^2, |\vec{p}'|^2 \le 10(2\pi/L)^2$ alongside $|\vec{\Delta}|^2 \le 25(2\pi/L)^2$ (so every bin's mean $Q^2$ matches arXiv:2310.08484's published $Q^2$ bin centers to $\sim 0.0002\text{--}0.003\text{ GeV}^2$), we evaluate all 301 unique $O_h$ orbits covering **all 33 connected bins** ($Q^2 \le 2.00\text{ GeV}^2$, 175 orbits) and **gluon/disconnected Bins 0–10** ($Q^2 \le 0.48\text{ GeV}^2$, 198 orbits, 6,490 momentum pairs) and solve the overdetermined joint-$(A, J, D)$ system in each $t$-bin:
- **Breit frame cross-check** (4D covariant Eqs. (27)–(28), $m_{N,L} = 0.9040\text{ GeV}$, Yao): At $(1,0,0)$, $\tau_1$ (projecting out the collinear $(A,J)$ direction) and combined $\tau_1+\tau_3$ give $-0.2487$ (matching HB trace $-0.2482$); at $(1,1,0)$, $\tau_1$ gives $-0.2357$, $\tau_3$ gives $-0.0710$, and combined gives $-0.1122$ (matching HB trace $-0.1130$).
- **Actual `2310.08484` boosted kinematics**: At Bin 0 ($Q^2 = 0.0724\text{ GeV}^2$), connected kinematics yield $\tau_1 = -0.2415$, $\tau_3 = -0.0350$, combined OLS $= -0.2089$ ($c$-bin uniform $-0.2220$; Siemens $-0.1879$), while gluon/disconnected kinematics yield $\tau_1 = -0.2310$, $\tau_3 = -0.0167$, combined OLS $= -0.1893$ ($c$-bin uniform $-0.2198$; Siemens $-0.1706$). Across Bins 0–10 (and through Bin 32 at $Q^2 = 2.00\text{ GeV}^2$ for connected), connected and gluon/disconnected combined shifts track closely at $0.60\text{--}0.82\times$ the Breit-frame Virial pole (e.g. Bin 15: $-0.0211$; Bin 20: $-0.0148$; Bin 25: $-0.0109$; Bin 32: $-0.0068$). The large suppression of $\tau_3^{(6)}$ at Bin 0 ($6.9\times$ connected, $13.8\times$ gluon) arises because all spatial off-diagonal operators ($T_{12}, T_{13}, T_{23}$) have $K^D = 0$ at $|\vec{\Delta}|^2 = 1$, forcing $\tau_3^{(6)}$ to extract $D$ entirely from boosted $T_{j4}$ where the forward Casimir stress vanishes ($\Delta_L T^{0j}_{\mathrm{fwd}} = 0$).
- **Propagated FV envelope on $D(0)$**: Propagating all 12 $\mathcal{O}(p^3)+\mathcal{O}(p^4)$ boosted models onto $D(0)$ via the linear $z$-expansion weights — using the **exact 33-bin connected calculation** with zero tail approximation (and Bins 0–10 exact + Bins 7–10 scaled tail for gluon, cross-checked to $<0.002$ against direct high-$Q^2$ gluon bins) — gives for $z(k=2, t_{\max}=4.0)$:
  - Combined $\tau_1+\tau_3$ models: $+0.1296$ (Conn Yao OLS, exact 33b), $+0.1360$ (Conn Yao $c$-bin uniform, 33b), $+0.1145$ (Conn Sie OLS, 33b), $+0.1238$ (Gluon Yao OLS), $+0.1406$ (Gluon Yao $c$-bin uniform), $+0.1093$ (Gluon Sie OLS) — tight combined band $[+0.1093, +0.1406]$, midpoint $+0.1250$.
  - Single-irrep and chiral-validity-tail extreme bounds: $+0.0843$ (Gluon $\tau_3$-only) and $+0.0865$ (Conn $\tau_3$-only) up to $+0.1939$ (Conn $\tau_1$-only), plus $+0.2001$ (Conn) / $+0.1925$ (Gluon) if the pointlike BChPT contact/tadpole shift above $Q^2 = 0.5\text{ GeV}^2$ is damped to zero in full QCD (since negative high-$Q^2$ weights of $z(k=2)$ pull $\Delta_{\mathrm{FV}} D(0)$ downward by $-0.070$ when the $1/Q^2$ contact tail is kept to $Q^2 = 2\text{ GeV}^2$).
  - Adopting the combined midpoint and conservative symmetric half-envelope covering every single-irrep, weighting, kinematic, LEC, and high-$Q^2$ tail-damping variant yields $\Delta_{\mathrm{FV}} D(0) = +0.1250 \pm 0.0751$ for $z(k=2, t_{\max}=4.0)$ (and $+0.1304 \pm 0.0821$ for $z(k=2, t_{\max}=2.0)$).
- **ETMC rest-sink ($\vec{p}' = \mathbf{0}$) contrast**: On ETMC's four physical-point ensembles (`B64`–`E112`, arXiv:2607.20337), connected three-point functions use $\vec{p}' = \mathbf{0}$. Evaluating the exact 4D covariant actual-operator joint-$(A,J,D)$ shift gives $\Delta_L D(1,0,0) = -0.2239$ (`B64`), $-0.1860$ (`C80`), $-0.1771$ (`D96`), and $-0.1840$ (`E112`) for Yao LECs ($-0.2023$ to $-0.1608$ Siemens) — slightly *larger* in magnitude than the Breit-frame Virial pole ($-0.2140$ to $-0.1723$) because $Q^2_{\mathrm{rest\text{-}sink}} = \vec{\Delta}^2 - (E_{\vec{\Delta}}-m_N)^2 < \vec{\Delta}^2$ without any sink boost phase suppression! Meanwhile $\Delta_L A \in [+0.0026, +0.0038]$ and $\Delta_L J \in [+0.0007, +0.0010]$ remain $\le 0.4\%$, and at $(1,1,0)$ $\tau_1$ vs. $\tau_3$ splits by $>3\times$ (`B64`: $-0.2101$ vs. $-0.0661$). Because all four ETMC ensembles share $L \approx 5.1\text{--}5.5\text{ fm}$, a continuum extrapolation $a \to 0$ of $C_{20}(Q^2) = D(Q^2)/4$ without FV subtraction will retain a $\sim 6\text{--}8\%$ downward bias at $Q_{\min}^2$.

### 2. Unbiased Audit of Threshold-Subtracted vs. Plain Conformal $z$-Expansion ($t \to 0$ Extrapolation)

For any linear GLS $z$-expansion estimator $\hat{D}(0) = \mathbf{w}_0^T \mathbf{y}$ with $z(Q^2) = \frac{\sqrt{t_{\mathrm{cut}}+Q^2} - \sqrt{t_{\mathrm{cut}}-t_0}}{\sqrt{t_{\mathrm{cut}}+Q^2} + \sqrt{t_{\mathrm{cut}}-t_0}}$ ($t_{\mathrm{cut}} = 4 M_\pi^2$, $t_0 = t_{\mathrm{cut}}(1-\sqrt{1+t_{\max}/t_{\mathrm{cut}}})$), subtracting a fixed dispersive curve $d_i = D_{2\pi}^{\mathrm{ChPT}}(Q_i^2; \Lambda_{\mathrm{cut}})$ yields
$$\hat{D}_{\mathrm{sub}}(0) = d(0) + \mathbf{w}_0^T (\mathbf{y} - \mathbf{d}) = \hat{D}_{\mathrm{plain}}(0) + \underbrace{\bigl[d(0) - \mathbf{w}_0^T \mathbf{d}\bigr]}_{\Delta_{\mathrm{sub}}\,=\,\mathrm{const}}.$$
Crucially, $\Delta_{\mathrm{sub}}$ is **strictly independent of the data $\mathbf{y}$**: on the 33-point diagonal-weight grid of arXiv:2310.08484, $\Delta_{\mathrm{sub}} = -0.089075$ for $(\Lambda_{\mathrm{cut}}, t_{\max}) = (0.65\text{ GeV}, 2.0\text{ GeV}^2)$, $-0.149228$ for $(0.55, 2.0)$, $+0.034788$ for $(0.75, 2.0)$, and $-0.139281$ for $(0.65, 4.0)$.

Testing 14 diverse ground truths — 3 ChPT-threshold dispersive curves, 2 non-ChPT pure-resonance dispersive curves (with $2\pi$ phase-space thresholds and pQCD $1/Q^6$ superconvergence, *without* the subtracted $\mathcal{O}(p^4)$ ChPT spectral function), 2 superconvergent 3-pole meson-dominance curves, dipole ($\Lambda = 0.68\text{ GeV}$), 4 tripoles ($\Lambda = 0.85, 1.00, 1.15\text{ GeV}$), quadpole, and exact $z(k=2)$ — demonstrates two critical facts:
1. **Conflation with $t_{\max}$**: On `Disp-ChPT Soft (-3.40)`, switching $t_{\max}$ from $4.0$ to $2.0\text{ GeV}^2$ alone reduces the noiseless bias from $+0.338$ to $+0.232$ ($-0.106$, or $54.3\%$ of the total $-0.195$ shift), whereas $\mathrm{ChPT}(0.65)$ subtraction contributes only the fixed $-0.089$ ($+0.232 \to +0.143$).
2. **Failure on tripole and hard truths**: Because subtraction always shifts $\hat{D}(0)$ by $-0.089$, it improves bias only when the true form factor has strong low-$Q^2$ curvature matching the subtracted $2\pi$ spectral function (`Disp-ChPT` and light-$\sigma$ `Non-ChPT ResDisp`). On **9 of 14 truths** — including **`Tripole L=1.00 (-2.70)`** (close to the lattice tripole fit $D(0) = -2.692, \Lambda = 1.005\text{ GeV}$, $\chi^2/\mathrm{dof} = 0.48$) — the subtraction **worsens** the bias (`z2(4.0)` $-0.396 \to$ `z2(2.0)` $-0.489 \to$ `Ch65(2.0)` $-0.579$) and worsens 500-trial noisy MC RMSE (`0.662 -> 0.745 -> 0.805`) and $1\sigma$ coverage (`56.4% -> 52.4% -> 47.8%`).

Across the actual 33-bin data, all five ansätze fit equally well ($\chi^2/\mathrm{dof} = 0.46\text{--}0.48$) yet span $[-3.557, -2.692]$ (`Tripole` $-2.692$, `z2(4.0)` $-3.352$, `Dipole` $-3.445$, `z2(2.0)` $-3.468$, `ChPT(0.65)+z2(2.0)` $-3.557$; half-spread $0.432$, or $0.388$ across the 4 unsubtracted models). We therefore abandon threshold subtraction, adopt plain `z(k=2, tmax=4.0)` (which achieves the most balanced minimax bias between dispersive $+0.338$ and tripole $\Lambda=1.0\text{ GeV}$ $-0.396$ and directly matches arXiv:2310.08484 Table I), and assign $\sigma_{t\to 0} = \max(0.432, |+0.338|, |-0.396|) = 0.432$ (and $0.489$ for the `z(k=2, tmax=2.0)` variant).

### 3. Correlated-Bin Statistical Uncertainties, Single-Irrep Audit, and Order-Consistent Chiral Extrapolation

1. **Correlated-bin calibration against arXiv:2310.08484 Table I/III**: Because the $33\times 33$ bin-to-bin covariance matrix is not released, diagonal-weight fits assume uncorrelated bins and give slightly smaller uncertainties and $\chi^2/\mathrm{dof}$ than arXiv:2310.08484's published full-covariance $z(k=2, t_{\max}=4.0)$ fits: diagonal yields $D_{\mathrm{tot}}(0) = -3.352(542)$ ($\chi^2/\mathrm{dof} = 0.48$), $D_g(0) = -2.187(275)$ ($0.88$), $D_q(0) = -1.224(428)$ ($0.44$), compared to published $-3.35(58)$, $-2.15(32)$ ($1.1$), and $-1.20(48)$ ($0.6$). Under an exponential correlation model $\rho_{ij} = \rho_0 e^{-|Q_i^2 - Q_j^2|/\ell}$ ($i \neq j$), weak short-range correlation $(\rho_0, \ell) = (0.10, 0.15\text{ GeV}^2)$ closely reproduces all three published full-covariance errors ($0.615, 0.313, 0.485$), whereas stronger correlation $\rho_0 = 0.3\text{--}0.5$ ($\ell = 0.30\text{ GeV}^2$, matching the published $\chi^2/\mathrm{dof} \approx 1.0\text{--}1.15$ for $D_g$ and $0.52\text{--}0.64$ for $D_q$) inflates the statistical error to $0.763\text{--}0.830$ for $z(k=2, 4.0)$ and $0.811\text{--}0.884$ for $z(k=2, 2.0)$ while shifting the central value by $\le 0.11$. We report all three statistical error scales (uncorrelated diagonal, published full-covariance, and $\rho_0 = 0.3\text{--}0.5$ correlated stress test) directly in the headline result.
2. **Single-irrep $\tau_1^{(3)} - \tau_3^{(6)}$ difference under bin, renormalization, and cross-irrep correlations**: Parsing Fig. 13 / S9 (`Nuc_both_irreps_splitbins.pdf`) gives an uncorrelated inverse-variance weighted mean $\langle D_q^{\tau_1} - D_q^{\tau_3} \rangle = -0.1312 \pm 0.0350$ ($-3.75\sigma$) across all 33 bins ($\langle D_{\mathrm{tot}}^{\tau_1} - D_{\mathrm{tot}}^{\tau_3} \rangle = -0.1524 \pm 0.0437$, $-3.49\sigma$) and $-0.0888 \pm 0.0401$ ($-2.21\sigma$, $D_q$) / $-0.1147 \pm 0.0497$ ($-2.31\sigma$, $D_{\mathrm{tot}}$) for $Q^2 \ge 1.0\text{ GeV}^2$ (13 bins). However, the 33 bins are correlated both statistically (shared gauge configurations) and through the 100%-bin-correlated RI-MOM renormalization matrices $R_{\tau_1}, R_{\tau_3}$ in arXiv:2310.08484 Eq. (42) ($R_{qq}^{\tau_1} = 1.056(27), R_{qg}^{\tau_1} = 0.067(71), R_{gq}^{\tau_1} = -0.169(22), R_{gg}^{\tau_1} = 1.68(18)$; $R_{qq}^{\tau_3} = 1.039(28), R_{qg}^{\tau_3} = 0.081(19), R_{gq}^{\tau_3} = -0.180(23), R_{gg}^{\tau_3} = 1.625(48)$). Decomposing the variance cleanly into $\Sigma = (\sigma_{\mathrm{stat}}\sigma_{\mathrm{stat}}^T \odot R_{\mathrm{bin}}) + C_R$ ($\sigma_{\mathrm{stat},i}^2 = \sigma_i^2 - C_{R,ii} > 0$ on all bins, guaranteed positive definite) with $\delta G_{\mathrm{ren}} = -R^{-1}(\delta R) G_{\mathrm{ren}}$ shows that Eq. (42) renormalization correlation alone reduces the GLS significance of all-bin $D_q$ from $-3.75\sigma$ to $-3.36\sigma$ ($D_{\mathrm{tot}}$: $-3.49\sigma \to -2.86\sigma$). Adding moderate bin-to-bin correlations ($\rho_{\mathrm{bin}} \in [0.2, 0.5]$, $\ell \in [0.3, 0.5]\text{ GeV}^2$, $\rho_{\mathrm{irrep}} = 0$) lowers all-bin $D_q$ to $-2.16\sigma$ to $-2.51\sigma$ (GLS; $-2.30\sigma$ with $\rho_{\mathrm{bin}}=0.3, \ell=0.3$ plus Eq. (42) $R$-corr) and $-1.62\sigma$ to $-2.56\sigma$ (diagonal-weighted mean), falling to $-1.46\sigma$ for long-range $\ell = 10\text{ GeV}^2$, while $Q^2 \ge 1.0\text{ GeV}^2$ drops to $-1.65\sigma$ to $-1.82\sigma$ ($D_q$ GLS; $-1.15\sigma$ to $-1.66\sigma$ diag-wt) and $-1.93\sigma$ to $-2.06\sigma$ ($D_{\mathrm{tot}}$ GLS; $-1.20\sigma$ to $-1.73\sigma$ diag-wt). Conversely, positive cross-irrep correlation $\rho_{\mathrm{irrep}} \in \{0.3, 0.5\}$ narrows the per-bin difference variance $\sigma_1^2 + \sigma_3^2 - 2\rho_{\mathrm{irrep}}\sigma_1\sigma_3$ and pulls all-bin $D_q$ back toward $-2.89\sigma$ to $-3.46\sigma$. Without the unpublished joint covariance matrix, the offset cannot be claimed as a confirmed discretization or renormalization effect.
3. **Order-consistent chiral extrapolation and arXiv:2602.19267 audit**: Matching $c_8$ (or $c_8^\Delta$) to $D(0; 169\text{ MeV}, L\to\infty) = -3.2267$ in $\mathcal{O}(p^4)$ $\Delta$-less BChPT (arXiv:2006.05890 Eq. (16), Yao & Siemens LECs) and clean $\mathcal{O}(\epsilon^4)$ $\Delta$-full BChPT (arXiv:2312.09675 Eq. (14), omitting the unresummed $\mathcal{O}(\epsilon^4)$ $\pi\Delta$ EOMS terms where $\partial D/\partial(c_8^\Delta m_N) = -0.7244$ flips sign at $\mu = m_N$) with both fixed $m_N = 0.9389\text{ GeV}$ and NNLO-running $m_N(169\text{ MeV}) = 0.9593\text{ GeV}$ yields shifts from $-0.2614$ to $-0.1876$ (midpoint $-0.2245$, EFT half-spread $0.0369$). Combining with a naturalness $\mathcal{O}(p^4)$ counterterm uncertainty $|y_2| \le 5\text{ GeV}^{-2}$ ($\pm 0.0517$) gives $\Delta_\chi D(0) = -0.2245 \pm 0.0635$. Applying this same $\mathcal{O}(p^4)$ relation to Alharazin & Panteleeva's $c_8 = -4.6 \pm 0.8\text{ GeV}^{-1}$ (extracted at $m_\pi = 170\text{ MeV}$ via one-loop $0.904\,c_8 + 1.0269$ in their public notebook `analysis.ipynb`) at $m_\pi = 139\text{ MeV}$ restores $D(0) = -3.3838$ vs. their tree-level Eq. (19) value $c_8 m_N = -4.3148$ (omitted loop $+0.9310$).
4. **Scalar-trace radius cross-check**: From $\langle r_\Theta^2 \rangle = \langle r_A^2 \rangle - \frac{9 D(0)}{2 m_N^2}$ with $\sqrt{\langle r_A^2 \rangle} = 0.5034 \pm 0.0097\text{ fm}$ (arXiv:2310.08484 Table III dipoles), $D(0) = -3.451$ implies $\sqrt{\langle r_\Theta^2 \rangle} = 0.969 \pm 0.072\text{ fm}$ (uncorr) $\mid \pm 0.075\text{ fm}$ (pub. full-cov) $\mid \pm 0.097\text{ fm}$ ($\rho_0 = 0.5$), consistent with Cao et al. (arXiv:2411.13398: $0.97 \pm 0.03\text{ fm}$) and $\chi$QCD (arXiv:2401.05496: $\sqrt{\langle r_g^2\rangle_{\mathrm{ta}}} = 0.89(10)(07)\text{ fm}$).

## Verification

All infinite-volume cross-checks, exact 10/10 kinematic-coefficient reproductions of arXiv:2310.08484 `testbumps`, 4D covariant boosted Ward–Takahashi identities, anisotropic Virial theorem and mass-shift cancellation checks, $O_h$ spinor-Lorentz orbit reductions across all 301 unique boosted orbits (Connected ALL 33 bins and Gluon Bins 0–10 with $|\vec{p}|^2, |\vec{p}'|^2 \le 10$), ETMC rest-sink forecasts, Pauli–Villars 3D discrete momentum sums, 14-truth and 3-truth noisy Monte Carlo $t \to 0$ benchmarks, bin-correlation and single-irrep correlation audits (with arXiv:2310.08484 Eq. (42) renormalization matrices), chiral extrapolations, and trace-anomaly sum-rule cross-checks are executed standalone by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero external file reads, zero network calls, CWD-independent). Running `python3 -W error verify.py` from `/tmp` exited with status `0` (zero warnings) in `62.21 s` and produced the following verbatim output:

```text
==================================================================================
VERIFICATION SUITE FOR PC-006690 (REVISED PROTON D-TERM LATTICE QCD ANALYSIS)
==================================================================================

[1] INFINITE-VOLUME BChPT & 2310.08484 EQ.(27)-(28) KINEMATICS CHECK
  O(p^3) D^(3)(0), s_D^(3), m_N^(3), dT00/dq2 ratios : 1.000000000000, 0.999999999968, 1.000000000000, 1.000000000000
  O(p^4) Im D_c ratios (2104.13954 Eq.13, t=0.25)    : c1=1.000000000000, c2=1.000000000000, c3=1.000000000000
  O(eps^3) Delta s_D & dD/dM^2 ratios (2312.09675)   : 1.000000000000, 0.9999999999
  Relativistic dmN(mN=1e6) / HB dmN                  : 1.0000001354
  2310.08484 testbumps K=(K^A,K^B,K^D) matches       : 10/10 (tau1=[1, 2, 2, 2, 2], tau3=[9, 2, 2, 2, 1])

[2] EXACT FINITE-VOLUME IDENTITIES (4D BOOSTED WTI, VIRIAL THEOREM, O_h & 3D SUM)
  HB/Delta Virial rel err: O(p^3)=6.07e-14, O(p^4)=7.89e-10, Delta=7.33e-10
  HB/Delta Ward |q.T|    : O(p^3)=8.97e-19, O(p^4)=1.67e-19, Delta=1.00e-19
  4D O(p^3) Rest-frame   : dmN=+1.6960, T00/2m=+1.6960, Tii/2m=+2.9643 MeV
  4D O(p^3) Boosted(10-1): dE =+1.3180 (-22.3%), T00/2E=+1.3180, max|T0i|=1.5e-11
    Anisotropic stresses : T11/2E=+1.9470 (vir +1.9470, -34.3%), T22/2E=+2.5499 (vir +2.5499, -14.0%), T13/2E=+0.2422 MeV
  4D Boosted WTI residual: O(p^3)=1.69e-10, c1=1.02e-16, c2=1.50e-18, c3=3.14e-18
  O_h 48-element orbit rotation err / mass-shift cancel: 1.63e-11 / 7.58e-11
  PV 3D-sum vs Poisson m=(0, 0, 0)                  : rel_err=4.04e-05
  PV 3D-sum vs Poisson m=(1, 0, 0)                  : rel_err=6.60e-05
  PV 3D-sum vs Poisson m=(1, 1, 0)                  : rel_err=7.02e-05

[3] ACTUAL-OPERATOR, BOOSTED & REST-SINK JOINT-(A,J,D) FINITE-VOLUME SHIFTS
  Breit (1, 0, 0): HB tr DL(Yao)=-0.2482, DL(Sie)=-0.2212, DF(Sie)=-0.2235 | 4D Eq.(27)-(28) t1=-0.2487, t3=+nan, cmb=-0.2487
  Breit (1, 1, 0): HB tr DL(Yao)=-0.1130, DL(Sie)=-0.0996, DF(Sie)=-0.1018 | 4D Eq.(27)-(28) t1=-0.2357, t3=-0.0710, cmb=-0.1122
  Evaluated 301 unique O_h boosted orbits (Conn ALL 33 bins + Gluon Bins 0-10, |p|^2,|p'|^2<=10) in 47.9 s

  Actual 2310.08484 Connected Boosted Kinematics (p' in {(1,0,-1),(-2,-1,0),(-1,-1,-1)}, |p|^2<=10, s=s'=1/2):
  Bin  Q2_pub   Q2_mn  Npr |   Yao t1   Yao t3  Yao cmb  Yao cbU |  Sie cmb  Op3 cmb |      Vir cmb/Vir
    0  0.0724  0.0732   18 |  -0.2415  -0.0350  -0.2089  -0.2220 |  -0.1879  -0.0950 |  -0.2743   0.762
    1  0.1346  0.1314   12 |  -0.2297  -0.0731  -0.1105  -0.1165 |  -0.0985  -0.0548 |  -0.1476   0.749
    2  0.1592  0.1589   23 |  -0.2078  -0.0691  -0.0945  -0.1098 |  -0.0836  -0.0379 |  -0.1248   0.757
    3  0.2295  0.2292   21 |  -0.0248  -0.0642  -0.0588  -0.0485 |  -0.0515  -0.0218 |  -0.0866   0.680
    4  0.3220  0.3273   23 |  -0.0489  -0.0259  -0.0391  -0.0422 |  -0.0341  -0.0147 |  -0.0617   0.634
    5  0.3698  0.3703    3 |  -0.0480  -0.0254  -0.0339  -0.0315 |  -0.0296  -0.0112 |  -0.0537   0.630
    6  0.3905  0.3901   17 |  -0.0467  -0.0289  -0.0364  -0.0398 |  -0.0319  -0.0122 |  -0.0509   0.716
    7  0.4011  0.4015   21 |  -0.0461  -0.0314  -0.0370  -0.0378 |  -0.0321  -0.0126 |  -0.0495   0.746
    8  0.4357  0.4369   10 |  -0.0372  -0.0346  -0.0349  -0.0355 |  -0.0305  -0.0129 |  -0.0456   0.766
    9  0.4627  0.4611    8 |  -0.0365  -0.0351  -0.0350  -0.0349 |  -0.0307  -0.0129 |  -0.0429   0.815
   10  0.4800  0.4797   21 |  -0.0359  -0.0350  -0.0339  -0.0345 |  -0.0296  -0.0113 |  -0.0414   0.818
   15  0.7180  0.7173   31 |  -0.0217  -0.0212  -0.0211  -0.0202 |  -0.0183  -0.0065 |  -0.0277   0.762
   20  1.0365  1.0365   19 |  -0.0197  -0.0129  -0.0148  -0.0155 |  -0.0128  -0.0041 |  -0.0192   0.774
   25  1.3602  1.3605   18 |  -0.0106  -0.0112  -0.0109  -0.0107 |  -0.0093  -0.0023 |  -0.0146   0.744
   32  1.9973  1.9915    3 |  -0.0078  -0.0058  -0.0068  -0.0067 |  -0.0058  -0.0006 |  -0.0099   0.686

  Actual 2310.08484 Gluon/Disconnected Kinematics (all |p|^2,|p'|^2 <= 10, all 4 spin channels, Bins 0-10):
  G 0  0.0724  0.0728  660 |  -0.2310  -0.0167  -0.1893  -0.2198 |  -0.1706  -0.0807 |  -0.2743   0.690
  G 1  0.1346  0.1350  504 |  -0.2226  -0.0670  -0.0990  -0.1361 |  -0.0882  -0.0449 |  -0.1476   0.671
  G 2  0.1592  0.1592  744 |  -0.1891  -0.0688  -0.0900  -0.1131 |  -0.0799  -0.0323 |  -0.1248   0.721
  G 3  0.2295  0.2296  748 |  -0.0208  -0.0629  -0.0565  -0.0392 |  -0.0497  -0.0194 |  -0.0866   0.653
  G 4  0.3220  0.3201  762 |  -0.0463  -0.0232  -0.0371  -0.0409 |  -0.0324  -0.0136 |  -0.0617   0.601
  G 5  0.3698  0.3696  336 |  -0.0493  -0.0299  -0.0381  -0.0409 |  -0.0336  -0.0152 |  -0.0537   0.710
  G 6  0.3905  0.3907  480 |  -0.0458  -0.0294  -0.0362  -0.0408 |  -0.0317  -0.0120 |  -0.0509   0.711
  G 7  0.4011  0.4011  816 |  -0.0432  -0.0322  -0.0354  -0.0387 |  -0.0311  -0.0120 |  -0.0495   0.715
  G 8  0.4357  0.4348  240 |  -0.0387  -0.0360  -0.0367  -0.0375 |  -0.0321  -0.0147 |  -0.0456   0.805
  G 9  0.4627  0.4630  480 |  -0.0356  -0.0343  -0.0337  -0.0342 |  -0.0296  -0.0114 |  -0.0429   0.785
  G10  0.4800  0.4802  720 |  -0.0356  -0.0342  -0.0329  -0.0336 |  -0.0288  -0.0098 |  -0.0414   0.794

  Actual Rest-Sink (p'=0) Actual-Operator Joint-(A,J,D) Forecasts for ETMC (2607.20337):
  Ensemble    MpiL Q2(100) |  Yao cmb  Sie cmb  dA(Yao)  dJ(Yao) | Q2(110)   Yao t1   Yao t3  Yao cmb |  Vir_rlc
  ETMC B64    3.61  0.0584 |  -0.2239  -0.2023 +0.00384 +0.00097 |  0.1151  -0.2101  -0.0661  -0.1050 |  -0.2140
  ETMC C80    3.78  0.0509 |  -0.1860  -0.1688 +0.00281 +0.00079 |  0.1005  -0.1739  -0.0535  -0.0861 |  -0.1801
  ETMC D96    3.89  0.0509 |  -0.1771  -0.1608 +0.00264 +0.00071 |  0.1004  -0.1656  -0.0500  -0.0813 |  -0.1723
  ETMC E112   3.79  0.0505 |  -0.1840  -0.1670 +0.00275 +0.00078 |  0.0996  -0.1721  -0.0528  -0.0851 |  -0.1783

  Physical isoQCD (m_pi = 135.0 MeV) Volume Scan (Rest-Sink/Breit Virial Benchmark):
   Mpi*L  L(fm)   Qmin2    e^-ML | PFV(rl+c) Vir(rl+c)  Vir(DF)  |dD/D|%
    3.50   5.12  0.0587  0.03020 |     3.462   -0.2214  -0.1949    8.15%
    3.80   5.55  0.0498  0.02237 |     2.301   -0.1734  -0.1526    6.17%
    4.00   5.85  0.0450  0.01832 |     1.768   -0.1477  -0.1298    5.15%
    4.50   6.58  0.0355  0.01111 |     0.938   -0.0991  -0.0869    3.33%
    5.00   7.31  0.0288  0.00674 |     0.511   -0.0667  -0.0583    2.18%
    5.50   8.04  0.0238  0.00409 |     0.285   -0.0450  -0.0391    1.44%
    6.00   8.77  0.0200  0.00248 |     0.161   -0.0303  -0.0262    0.95%
    6.50   9.50  0.0170  0.00150 |     0.092   -0.0203  -0.0176    0.63%
    7.00  10.23  0.0147  0.00091 |     0.053   -0.0136  -0.0117    0.42%

[4] UNBIASED t -> 0 EXTRAPOLATION AUDIT (FIXED SHIFT, t_max SEPARATION, 14 TRUTHS & MC)
  Exact data-independent shift Delta_sub = d(0) - w0.d (identical for ANY dataset!):
    Lam=0.65, tmax=2.0: -0.089075 | Lam=0.55, tmax=2.0: -0.149228 | Lam=0.75, tmax=2.0: +0.034788 | Lam=0.65, tmax=4.0: -0.139281

  Noiseless Bias (Fitted D(0) - True D(0)) Across 14 Diverse Ground Truths:
  Ground Truth                |  Dipole Tripole z2(4.0) z2(2.0) Ch65(4) Ch65(2) Ch55(2) | Ch65 vs z2
  Disp-ChPT Soft (-3.40)      |  -0.024  +0.773  +0.338  +0.232  +0.199  +0.143  +0.083 |     better
  Disp-ChPT Deep (-4.10)      |  -0.097  +0.931  +0.501  +0.372  +0.362  +0.283  +0.223 |     better
  Disp-ChPT Mod  (-2.80)      |  +0.051  +0.635  +0.174  +0.089  +0.035  -0.000  -0.060 |     better
  Non-ChPT ResDisp (-3.40)    |  -0.014  +0.835  +0.495  +0.389  +0.355  +0.300  +0.240 |     better
  Non-ChPT ResHard (-3.00)    |  +0.062  +0.631  +0.048  -0.041  -0.092  -0.130  -0.190 |      WORSE
  MesonDom 0.6/1/1.5 (-3.0)   |  -0.506  +0.343  +0.048  -0.054  -0.091  -0.144  -0.204 |      WORSE
  MesonDom 0.7/1.1/1.6(-2.8)  |  -0.407  +0.230  -0.275  -0.365  -0.414  -0.455  -0.515 |      WORSE
  Dipole L=0.68 (-3.45)       |  +0.000  +0.766  +0.163  +0.050  +0.024  -0.039  -0.099 |     better
  Tripole L=1.00 (-2.70)      |  -0.719  +0.000  -0.396  -0.489  -0.536  -0.579  -0.639 |      WORSE
  Tripole L=1.00 (-3.40)      |  -0.905  -0.000  -0.499  -0.616  -0.638  -0.705  -0.766 |      WORSE
  Tripole L=0.85 (-3.40)      |  -1.300  -0.000  +0.034  -0.095  -0.105  -0.184  -0.244 |      WORSE
  Tripole L=1.15 (-2.50)      |  -0.470  -0.000  -0.556  -0.623  -0.695  -0.712  -0.773 |      WORSE
  Quadpole L=1.20 (-2.60)     |  -1.116  -0.295  -0.524  -0.618  -0.663  -0.707  -0.767 |      WORSE
  z(k=2) exact (-3.35)        |  -0.102  +0.665  +0.000  -0.116  -0.139  -0.205  -0.265 |      WORSE
  Summary: ChPT(0.65) subtraction WORSENS bias on 9/14 truths (incl. Tripole L=1.00: -0.489 -> -0.579);
           On Disp-ChPT Soft, t_max 4->2 alone accounts for 54.3% (+0.106 of +0.195) of the total shift.

  500-Trial Noisy Monte Carlo on 3 Contrasting Truths (2310.08484 grid & diagonal noise):
  Truth: Disp-ChPT Soft (-3.40)
    Method                     Mean    Bias    Std   RMSE  Cov68%
    Dipole (n=2)             -3.520  -0.120  0.898  0.906   69.8%
    Tripole (n=3)            -2.660  +0.740  0.551  0.923   33.8%
    z(k=2, tmax=4.0)         -3.046  +0.354  0.541  0.647   58.4%
    z(k=2, tmax=2.0)         -3.152  +0.248  0.576  0.627   63.8%
    ChPT(0.65)+z(k=2,4.0)    -3.185  +0.215  0.541  0.583   65.8%
    ChPT(0.65)+z(k=2,2.0)    -3.241  +0.159  0.576  0.597   68.0%
  Truth: Tripole L=1.00 (-2.70)
    Method                     Mean    Bias    Std   RMSE  Cov68%
    Dipole (n=2)             -3.486  -0.786  0.773  1.103   52.8%
    Tripole (n=3)            -2.723  -0.023  0.497  0.498   68.0%
    z(k=2, tmax=4.0)         -3.080  -0.380  0.541  0.662   56.4%
    z(k=2, tmax=2.0)         -3.173  -0.473  0.576  0.745   52.4%
    ChPT(0.65)+z(k=2,4.0)    -3.220  -0.520  0.541  0.750   48.4%
    ChPT(0.65)+z(k=2,2.0)    -3.262  -0.562  0.576  0.805   47.8%
  Truth: Non-ChPT ResDisp (-3.40)
    Method                     Mean    Bias    Std   RMSE  Cov68%
    Dipole (n=2)             -3.546  -0.146  1.028  1.038   71.0%
    Tripole (n=3)            -2.611  +0.789  0.608  0.996   35.0%
    z(k=2, tmax=4.0)         -2.889  +0.511  0.541  0.744   50.0%
    z(k=2, tmax=2.0)         -2.995  +0.405  0.576  0.704   56.4%
    ChPT(0.65)+z(k=2,4.0)    -3.028  +0.372  0.541  0.657   57.8%
    ChPT(0.65)+z(k=2,2.0)    -3.084  +0.316  0.576  0.657   61.4%

[5] 33-BIN 2310.08484 REANALYSIS, CORRELATIONS, FV ENVELOPE & FINAL HEADLINE
  Data consistency max|D_tot-(D_g+D_q)| = 1.00e-06, max|A_tot-(A_g+A_q)| = 1.00e-06

  Raw 2310.08484 Fits (m_pi=169 MeV, L=4.37 fm, diagonal/uncorrelated weights):
    Tripole (n=3)          : -2.692 +/- 0.483 (Lam=1.005, chi2/dof=0.48)
    z(k=2, tmax=4.0) [2310]: -3.352 +/- 0.542 (chi2/dof=0.48) [pub full-cov: -3.35 +/- 0.58]
    Dipole (n=2)           : -3.445 +/- 0.792 (Lam=0.676, chi2/dof=0.46)
    z(k=2, tmax=2.0) [opt] : -3.468 +/- 0.577 (chi2/dof=0.48)
    ChPT(0.65)+z(k=2, 2.0) : -3.557 +/- 0.577 (chi2/dof=0.48)
    Model half-spread: 0.388 (4 unsubtracted) / 0.432 (all 5 ansatze)

  Bin-Correlation Calibration rho_ij = rho0 * exp(-|Q_i^2 - Q_j^2|/ell) vs 2310.08484 Table I/III:
   rho0   ell |    z2(4.0) D_tot chi2/d |    z2(2.0) D_tot |     z2(4.0) D_g  chi2 |     z2(4.0) D_q  chi2
   0.00  0.30 | -3.352 +/- 0.542   0.48 | -3.468 +/- 0.577 | -2.187 +/- 0.275  0.88 | -1.224 +/- 0.428  0.44
   0.10  0.15 | -3.315 +/- 0.615   0.49 | -3.429 +/- 0.655 | -2.148 +/- 0.313  0.88 | -1.230 +/- 0.485  0.45
   0.20  0.30 | -3.268 +/- 0.709   0.54 | -3.382 +/- 0.753 | -2.074 +/- 0.363  0.94 | -1.257 +/- 0.557  0.49
   0.30  0.30 | -3.246 +/- 0.763   0.59 | -3.360 +/- 0.811 | -2.034 +/- 0.391  0.99 | -1.282 +/- 0.600  0.52
   0.50  0.30 | -3.247 +/- 0.830   0.73 | -3.362 +/- 0.884 | -1.983 +/- 0.425  1.15 | -1.360 +/- 0.651  0.64

  Single-Irrep <tau1^(3) - tau3^(6)> Correlation & Eq.(42) R-Matrix Audit (Request 3):
  D_q   ALL Q^2 (33 bins):
    Correlation Model                    |  GLS mean     err   z_GLS chi2/d | Diag-wt z
    Uncorrelated (rho_b=0, no R-corr)    |   -0.1312  0.0350   -3.75   0.67 |     -3.75
    rho_b=0 + Eq.(42) R-matrix corr only |   -0.1238  0.0368   -3.36   0.66 |     -3.55
    rho_b=0.2, ell=0.3 (rho_ir=0)        |   -0.1187  0.0474   -2.51   0.59 |     -2.56
    rho_b=0.3, ell=0.3 (rho_ir=0)        |   -0.1198  0.0504   -2.38   0.61 |     -2.27
    rho_b=0.5, ell=0.3 (rho_ir=0)        |   -0.1269  0.0526   -2.41   0.70 |     -1.91
    rho_b=0.3, ell=0.5 (rho_ir=0)        |   -0.1163  0.0539   -2.16   0.64 |     -1.98
    rho_b=0.5, ell=0.5 (rho_ir=0)        |   -0.1247  0.0549   -2.27   0.76 |     -1.62
    rho_b=0.3, ell=10  (long-range)      |   -0.0749  0.0514   -1.46   0.79 |     -1.42
    rho_b=0.3, ell=0.3 + Eq.(42) R-corr  |   -0.1177  0.0513   -2.30   0.62 |     -2.23
    rho_b=0.3, ell=0.3, rho_ir=+0.3      |   -0.1220  0.0423   -2.89   0.85 |     -2.71
    rho_b=0.3, ell=0.3, rho_ir=+0.5      |   -0.1241  0.0358   -3.46   1.15 |     -3.19
  D_tot ALL Q^2 (33 bins):
    Correlation Model                    |  GLS mean     err   z_GLS chi2/d | Diag-wt z
    Uncorrelated (rho_b=0, no R-corr)    |   -0.1524  0.0437   -3.49   0.57 |     -3.49
    rho_b=0 + Eq.(42) R-matrix corr only |   -0.1347  0.0472   -2.86   0.54 |     -3.19
    rho_b=0.2, ell=0.3 (rho_ir=0)        |   -0.1459  0.0593   -2.46   0.52 |     -2.38
    rho_b=0.3, ell=0.3 (rho_ir=0)        |   -0.1496  0.0633   -2.37   0.54 |     -2.12
    rho_b=0.5, ell=0.3 (rho_ir=0)        |   -0.1608  0.0665   -2.42   0.61 |     -1.78
    rho_b=0.3, ell=0.5 (rho_ir=0)        |   -0.1505  0.0678   -2.22   0.57 |     -1.84
    rho_b=0.5, ell=0.5 (rho_ir=0)        |   -0.1645  0.0696   -2.36   0.67 |     -1.51
    rho_b=0.3, ell=10  (long-range)      |   -0.1155  0.0645   -1.79   0.72 |     -1.32
    rho_b=0.3, ell=0.3 + Eq.(42) R-corr  |   -0.1397  0.0649   -2.15   0.53 |     -2.06
    rho_b=0.3, ell=0.3, rho_ir=+0.3      |   -0.1514  0.0530   -2.86   0.75 |     -2.53
    rho_b=0.3, ell=0.3, rho_ir=+0.5      |   -0.1532  0.0449   -3.42   1.02 |     -2.99
  D_q   Q^2 >= 1.0 (13 bins):
    Correlation Model                    |  GLS mean     err   z_GLS chi2/d | Diag-wt z
    Uncorrelated (rho_b=0, no R-corr)    |   -0.0888  0.0401   -2.21   0.51 |     -2.21
    rho_b=0 + Eq.(42) R-matrix corr only |   -0.0876  0.0409   -2.14   0.52 |     -2.17
    rho_b=0.2, ell=0.3 (rho_ir=0)        |   -0.0930  0.0512   -1.82   0.52 |     -1.66
    rho_b=0.3, ell=0.3 (rho_ir=0)        |   -0.0953  0.0544   -1.75   0.54 |     -1.51
    rho_b=0.5, ell=0.3 (rho_ir=0)        |   -0.1005  0.0574   -1.75   0.61 |     -1.29
    rho_b=0.3, ell=0.5 (rho_ir=0)        |   -0.0951  0.0576   -1.65   0.57 |     -1.37
    rho_b=0.5, ell=0.5 (rho_ir=0)        |   -0.0999  0.0598   -1.67   0.67 |     -1.15
    rho_b=0.3, ell=10  (long-range)      |   -0.0881  0.0628   -1.40   0.71 |     -1.12
    rho_b=0.3, ell=0.3 + Eq.(42) R-corr  |   -0.0943  0.0548   -1.72   0.54 |     -1.50
    rho_b=0.3, ell=0.3, rho_ir=+0.3      |   -0.0967  0.0456   -2.12   0.75 |     -1.81
    rho_b=0.3, ell=0.3, rho_ir=+0.5      |   -0.0983  0.0386   -2.54   1.03 |     -2.16
  D_tot Q^2 >= 1.0 (13 bins):
    Correlation Model                    |  GLS mean     err   z_GLS chi2/d | Diag-wt z
    Uncorrelated (rho_b=0, no R-corr)    |   -0.1147  0.0497   -2.31   0.67 |     -2.31
    rho_b=0 + Eq.(42) R-matrix corr only |   -0.1101  0.0512   -2.15   0.66 |     -2.24
    rho_b=0.2, ell=0.3 (rho_ir=0)        |   -0.1275  0.0636   -2.00   0.67 |     -1.73
    rho_b=0.3, ell=0.3 (rho_ir=0)        |   -0.1341  0.0677   -1.98   0.68 |     -1.57
    rho_b=0.5, ell=0.3 (rho_ir=0)        |   -0.1475  0.0717   -2.06   0.75 |     -1.35
    rho_b=0.3, ell=0.5 (rho_ir=0)        |   -0.1384  0.0719   -1.93   0.72 |     -1.43
    rho_b=0.5, ell=0.5 (rho_ir=0)        |   -0.1536  0.0749   -2.05   0.83 |     -1.20
    rho_b=0.3, ell=10  (long-range)      |   -0.1387  0.0788   -1.76   0.92 |     -1.17
    rho_b=0.3, ell=0.3 + Eq.(42) R-corr  |   -0.1296  0.0686   -1.89   0.67 |     -1.55
    rho_b=0.3, ell=0.3, rho_ir=+0.3      |   -0.1340  0.0567   -2.36   0.96 |     -1.88
    rho_b=0.3, ell=0.3, rho_ir=+0.5      |   -0.1339  0.0480   -2.79   1.31 |     -2.23

  Propagated Actual Boosted FV Shift Delta_FV D(0) = D(0)_corr - D(0)_raw (Request 1):
  Boosted FV Model           |  z2(4.0)  z2(2.0)   Dipole  Tripole |      Group
  Conn Yao comb (OLS, 33b)   |  +0.1296  +0.1353  +0.1124  +0.0840 |   combined
  Conn Yao comb (cbU, 33b)   |  +0.1360  +0.1421  +0.1239  +0.0909 |   combined
  Conn Sie comb (OLS, 33b)   |  +0.1145  +0.1195  +0.1026  +0.0760 |   combined
  Gluon Yao comb (OLS)       |  +0.1238  +0.1289  +0.0964  +0.0746 |   combined
  Gluon Yao comb (c-bin U)   |  +0.1406  +0.1469  +0.1206  +0.0889 |   combined
  Gluon Sie comb (OLS)       |  +0.1093  +0.1139  +0.0860  +0.0662 |   combined
  Conn Yao tau1-only (33b)   |  +0.1939  +0.2039  +0.2082  +0.1428 |     env/p3
  Conn Yao tau3-only (33b)   |  +0.0865  +0.0889  +0.0473  +0.0459 |     env/p3
  Gluon Yao tau1-only        |  +0.1825  +0.1921  +0.1828  +0.1252 |     env/p3
  Gluon Yao tau3-only        |  +0.0843  +0.0863  +0.0321  +0.0375 |     env/p3
  Conn Yao comb (Q2<=0.5)    |  +0.2001  +0.2125  +0.2851  +0.1865 |     env/p3
  Gluon Yao comb (Q2<=0.5)   |  +0.1925  +0.2042  +0.2739  +0.1799 |     env/p3
  Conn O(p^3) comb (33b)     |  +0.0530  +0.0555  +0.0723  +0.0498 |     env/p3
  Adopted z2(4.0) FV envelope: +0.1250 +/- 0.0751 (comb [+0.1093, +0.1406], full [+0.0843, +0.2001])
  Adopted z2(2.0) FV envelope: +0.1304 +/- 0.0821 (comb [+0.1139, +0.1469], full [+0.0863, +0.2125])

  Order-Consistent Chiral Extrapolation from D(0; 169 MeV, L->inf) = -3.2267:
    DL-Yao (fixed mN): c8=-4.665, sh=-0.2492 | DL-Sie: c8=-4.527, sh=-0.2167 | DF-clean: c8D=-3.287, sh=-0.2614
    Running mN(169)=0.9593 GeV: DL-Yao sh=-0.1876, DF-clean sh=-0.2207 | 2312.09675 EOMS dD/d(c8D*mN)=-0.7244
    Adopted chiral shift: -0.2245 +/- 0.0635 (EFT spread 0.0369, |y2|<=5: 0.0517)
  Audit of 2602.19267: 170 MeV O(p^4)=-3.0583 (nb -3.1315); 139 MeV tree=-4.3148 vs O(p^4)=-3.3838 (omitted +0.9310)

==================================================================================
FINAL REVISED ITEMIZED RESULT (m_pi = 135.0 MeV, L -> inf, fixed a = 0.091 fm)
==================================================================================
  Primary baseline [plain z(k=2, tmax=4.0), boosted actual-op FV + chiral]:
    D(0) = -3.451 +/- 0.542 (stat, uncorr bins) [pub full-cov: 0.580; corr rho0=0.3-0.5: 0.763-0.830]
                 +/- 0.432 (t->0) +/- 0.075 (FV) +/- 0.064 (chiral)
         = -3.45 +/- 0.70 (uncorr bins) | +/- 0.73 (pub full-cov stat) | +/- 0.88 to 0.94 (corr bins)
  Chiral-only benchmark (NO FV subtraction on 2310.08484): D(0) = -3.577 (+/- 0.70 uncorr; +/- 0.73 pub; +/- 0.88-0.94 corr)
  Variant [plain z(k=2, tmax=2.0), boosted actual-op FV + chiral]:
    D(0) = -3.563 +/- 0.577 (uncorr) [0.811-0.884 corr] +/- 0.489 (t->0) +/- 0.082 (FV) +/- 0.064 (chiral)
         = -3.56 +/- 0.76 (uncorr) | +/- 0.95 to 1.02 (corr)
  Implied scalar-trace radius r_Theta (with r_A = 0.5034 +/- 0.0097 fm):
    r_Theta = 0.969 +/- 0.072 fm (uncorr) | +/- 0.075 fm (pub full-cov) | +/- 0.097 fm (corr rho0=0.5)
    (Cao et al. 2411.13398: 0.97 +/- 0.03 fm; chiQCD 2401.05496: 0.89 +/- 0.12 fm)

ALL ASSERTIONS PASSED in 62.21 s.
```

## Sources

Only sources directly downloaded and inspected in full are listed below:

1. D. C. Hackett, D. A. Pefkou, and P. E. Shanahan, *Gravitational form factors of the proton from lattice QCD*, Phys. Rev. Lett. **132**, 251904 (2024), arXiv:2310.08484, <https://arxiv.org/abs/2310.08484> (LaTeX source, supplementary material Eqs. (27)–(28), (32), and (42), `allnucGFFs.pdf`, `Nuc_both_irreps_splitbins.pdf`, `testbumps_irrep1.pdf`, and `testbumps_irrep2.pdf`).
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
12. D. C. Hackett, P. R. Oare, D. A. Pefkou, and P. E. Shanahan, *Gravitational form factors of the pion from lattice QCD*, Phys. Rev. D **108**, 114504 (2023), arXiv:2307.11707, <https://arxiv.org/abs/2307.11707>.
13. W. Broniowski and E. Ruiz Arriola, *Gravitational form factors and mechanical properties of the nucleon in a meson dominance approach* (2025), arXiv:2503.09297, <https://arxiv.org/abs/2503.09297>.
14. R. Stegeman and R. Zwicky, *Gravitational $D$-Form Factor: The $\sigma$-Meson as a Dilaton confronted with Lattice QCD Data I* (2025), arXiv:2508.18537, <https://arxiv.org/abs/2508.18537>.
15. C. Alexandrou et al. (ETMC), *The nucleon unpolarized generalized form factors and Mellin moments up to fourth order* (2026), arXiv:2607.03458, <https://arxiv.org/abs/2607.03458>.
16. L. Greil, T. R. Hemmert, and A. Schäfer, *Finite volume corrections to the electromagnetic current of the nucleon* (2011), arXiv:1112.2539, <https://arxiv.org/abs/1112.2539>.
17. F. Hermsen, T. Isken, M. F. M. Lutz, and R. G. E. Timmermans, *Finite-box effects in the axial-vector form factor: a case study for the nucleon* (2025), arXiv:2504.11902, <https://arxiv.org/abs/2504.11902>.

## Comparison with known results

- **Earlier Physics Commons submissions**: A query of `OpenRSI-Foundation/physics-commons` for `"[PC-6690]"` identifies Issue `#11971` (status `open`, `needs-changes`) as the only prior submission for this problem. The present work revises Issue `#11971` to address all three reviewer requests (replacing the Breit-frame spatial-trace correction with a full 4D covariant actual-operator boosted calculation, withdrawing the threshold-subtraction bias-reduction claim and widening $\sigma_{t\to 0}$, explicitly reporting uncorrelated vs. correlated-bin statistical errors in the headline, and withdrawing the confirmed discretization claim for the single-irrep offset after correlated-bin and $R$-matrix analysis).
- **Comparison with published lattice QCD and re-analyses**:

| Determination | Input & Limits Controlled | Reported $D(0)$ | Comparison & What Is New Here |
| :--- | :--- | :--- | :--- |
| **Hackett et al. (arXiv:2310.08484)** | Single lattice ensemble ($a=0.091\text{ fm}$, $m_\pi=169\text{ MeV}$, $L=4.37\text{ fm}$, $m_\pi L=3.74$); no FV or chiral extrapolation | $-3.87(97)$ (sep. dipoles)<br>$-3.35(58)$ ($z$-exp $k_{\max}=2$) | Computes actual boosted Eqs. (27)–(28) joint-$(A,J,D)$ FV shifts with $|\vec{p}|^2, |\vec{p}'|^2 \le 10$ (20–35% smaller than Breit-frame trace, yielding $\Delta_{\mathrm{FV}} D(0) = +0.125 \pm 0.075$), honest $t\to 0$ systematic ($\pm 0.432$), chiral extrapolation to $135\text{ MeV}$, and correlated-bin / single-irrep audits. |
| **Alexandrou et al. / ETMC (arXiv:2607.20337)** | 4 physical-point ensembles (`B64`–`E112`), continuum $a\to 0$, $m_\pi L \in [3.61, 3.89]$ (Table I: $3.62\text{--}3.90$), rest-sink $\vec{p}'=\mathbf{0}$ connected | $A_{20}, B_{20}, J$ only ($C_{20}/D$ not reported) | Primary path to $a\to 0$; our 4D covariant actual-operator rest-sink calculation forecasts full-strength FV shifts $-0.177$ to $-0.224$ (Yao; $-0.161$ to $-0.202$ Sie) at $\vec{\Delta}=(1,0,0)$ across all 4 ensembles unless explicitly subtracted. |
| **Broniowski & Ruiz Arriola (arXiv:2503.09297)** | Meson-dominance fit to 33 bins of arXiv:2310.08484; no FV or chiral extrapolation | $-3.0(4)$ | Fixed-$m_\pi$, finite-$L$ pole model; our 14-truth benchmark includes superconvergent 3-pole meson-dominance truths. |
| **Stegeman & Zwicky (arXiv:2508.18537)** | $\sigma$-dilaton pole + polynomial fit to 33 bins of arXiv:2310.08484; no FV or chiral extrapolation | $-3.0(5)(3)$ | Fixed-$m_\pi$, finite-$L$ pole model without FV or chiral extrapolation. |
| **Alharazin & Panteleeva (arXiv:2602.19267)** | Diffusion model conditioned on 5 points of arXiv:2310.08484; no FV correction | $-4.3 \pm 0.8$ (Eq. (19)) | Substitutes one-loop-extracted $c_8 = -4.6(8)\text{ GeV}^{-1}$ into tree-level $c_8 m_N$; restoring consistent $\mathcal{O}(p^4)$ order (+0.931 loop at $139\text{ MeV}$) gives $-3.38$. |
| **Cao et al. (arXiv:2411.13398, 2507.05375)** | Data-driven dispersion relations ($\pi\pi/K\bar{K}$ Roy–Steiner + Omnès, physical $m_\pi$, $L=\infty$) | $-3.38^{+0.34}_{-0.35}$ | Independent non-lattice benchmark; agrees closely with our revised $-3.45 \pm 0.70$ (uncorr) / $\pm 0.73$ (pub. full-cov) / $\pm(0.88\text{--}0.94)$ (corr) and $\sqrt{\langle r_\Theta^2\rangle} = 0.969(72\text{--}97)\text{ fm}$ vs. $0.97(3)\text{ fm}$. |
| **This work (revised)** | Full 33-bin unclipped arXiv:2310.08484 + 4D covariant actual-op boosted FV BChPT + plain $z(k=2, 4.0)$ + order-consistent chiral extrapolation (**fixed $a=0.091\text{ fm}$**) | **$-3.45 \pm 0.70$** (uncorr)<br>**$-3.45 \pm 0.73$** (pub. full-cov)<br>**$-3.45 \pm (0.88\text{--}0.94)$** (corr) | 4D covariant boosted actual-operator FV BChPT (boosted anisotropic Virial theorem, `2310.08484` exact 33-bin connected & 11-bin gluon envelopes with $|\vec{p}|^2, |\vec{p}'|^2 \le 10$, ETMC rest-sink forecast), unbiased 14-truth $t\to 0$ benchmark ($\pm 0.432$), correlated statistical & single-irrep Eq. (42) audits, and chiral extrapolation. |
