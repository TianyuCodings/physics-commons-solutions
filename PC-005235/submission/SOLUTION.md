## Result

Building on and explicitly extending the prior Physics Commons analysis of $\alpha$-RuCl$_3$ in Issue `#11561` (`[PC-455]`), we establish four analytical and computational results that separate intrinsic phonon Hall viscosity, bulk-phonon transport loopholes, and chiral edge modes in the thermal Hall debate on $\alpha$-RuCl$_3$ — carefully distinguishing out-of-plane / tilted-field ($B_z \neq 0$) acoustic-Faraday constraints from purely planar-field ($\mathbf{B} \parallel a$, $B_z = 0$) constraints:

1. **Correction of Qin–Zhou–Shi Eq. (49), Complete 2D $(C_{14}, c_{13})$ Trigonal Phase Map for Out-of-Plane/Tilted-Field $\eta_{xzyz}$, and All-Orders 15D $S_6/D_{3d}/C_{2h}$ Group Theory:**
   - *Isotropic 3D Kubo benchmark (previously derived in `#11561` with inverted velocity ratio $v_T/v_L = 1/r$) and new correction of Qin–Zhou–Shi Eq. (49):* For any isotropic 3D elastic solid ($r \equiv c_L/c_T \ge 1$) with symmetric-strain Hall viscosity $\mathcal{L}_{\mathrm{visc}} = -\frac{1}{2}\eta_{ijkl}\varepsilon_{ij}\dot{\varepsilon}_{kl}$, the energy-magnetization-subtracted quantum Kubo formula (Qin–Zhou–Shi 2012, Eqs. 8, 11, 20–21) yields
     $$\kappa_{xy}^{\mathrm{ph,3D}}(T) = +\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(r)\,\frac{\eta_{xzyz} + 2\eta_{E_1 E_1}}{\rho}\,C_{\mathrm{ph}}(T), \qquad \mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(r) = \frac{1}{15}\frac{r^4 + r^3 + 8r^2 + 2r + 2}{(r+1)(2r^3+1)},$$
     matching `#11561`'s $\mathcal{R}_{\mathrm{iso}}(1/r)$ identically (to $2.8\times 10^{-17}$), decomposing into interband L–T Berry curvature $+\frac{2}{15}\frac{r^4+r^3+4r^2+r+1}{(r+1)(2r^3+1)}$ and negative intraband $T_\pm$ helicity-monopole splitting $-\frac{1}{15}\frac{r^3}{2r^3+1}$ (with $\eta_{A_1A_2}$ giving strictly $0$), and lying in $(\frac{1}{30}, \frac{7}{45}]$ ($\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(2.41) = +0.06811$, $14.68\times$ smaller than Shragai *et al.*'s single-mode Poynting estimate $\kappa_{xy} = (\eta_{xzyz}/\rho)C_{\mathrm{ph}}$ because the single-mode flux is a pure circulating energy-magnetization current $\nabla\times\mathbf{M}_E$, as also established in `#11561`). **Newly established here:** we identify and correct an algebra error in Qin–Zhou–Shi (*PRB* **86**, 104305, 2012, Eq. 49), where integrating their own exact Eqs. (47)–(48) yields $(r^4+r^3+4r^2+r+1)/[r^3(r+1)]$ rather than their printed $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ (verified against brute-force 3D quadrature to $5.12\times 10^{-10}$; the printed formula gives the wrong sign and magnitude, $+0.0821$ vs. exact $-1.0263$ at $\gamma_1=1, \gamma_2=0.7, r=2.41$).
   - *Full 3D trigonal ($C_{14} \neq 0$) $(C_{14}, c_{13})$ sign-phase diagram — restricting the negative sign reversal to the hexagonal ($C_{14}=0$) / small-$|C_{14}|$ limit:* Extending `#11561`'s single-$C_{13}$ trigonal scan to a full 2D $(C_{14}, c_{13})$ phase map across the Voigt stability window for **both** published $\alpha$-RuCl$_3$ acoustic velocity sets — Lebert *et al.* IXS (`2201.09959`: $v_{11}=4500, v_{66}=2500, v_{33}=2300, v_{44}=1200\text{ m/s}$) and Hauspurg *et al.* $0.3\text{ K}$ ultrasound (`2303.09288`: $v_{11}=3150, v_{66}=2450, v_{33}=2900, v_{44}=1350\text{ m/s}$), explicitly noting that **neither paper measures $c_{13}$ or $C_{14}$** (so $c_{13} = 0.25\,c_{33}$ is our own benchmark assumption) — proves that the negative sign of $\mathcal{F}_{xzyz}$ ($\kappa_{xy}^{\mathrm{ph,3D}}/[(\eta_{xzyz}/\rho)C_{\mathrm{ph}}]$) occurs **only in the hexagonal $C_{14}=0$ limit and for $|C_{14}| < C_{14}^{(0)}(c_{13})$**, and **reverses back to positive** once $|C_{14}| > C_{14}^{(0)}(c_{13})$ (consistent with `#11561`'s $C_{14}$-driven sign change). At our assumed $c_{13} = 0.25\,c_{33}$ and $T = 2\text{ K}$ with Shragai *et al.*'s $\mathbf{B}\parallel c$ ($12\text{ T}, 2\text{ K}$) value $\eta_{xzyz} = +3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$:
     - **Lebert IXS** ($c_{13} = 5.00\text{ GPa}$): $\mathcal{F}_{xzyz} = \mathbf{-3.94}$ at $C_{14}=0$, crossing zero at $C_{14}^{(0)} = 4.28\text{ GPa}$, and becoming **positive** $\mathcal{F}_{xzyz} = \mathbf{+1.19}$ at $C_{14}=5\text{ GPa}$ ($+1.59$ at $7\text{ GPa}$). Across $c_{13}/c_{33} \in [0, 0.65]$ ($0\text{--}12.99\text{ GPa}$), $C_{14}^{(0)}(c_{13})$ decreases monotonically from $5.57$ to $1.80\text{ GPa}$.
     - **Hauspurg US** ($c_{13} = 7.94\text{ GPa}$): $\mathcal{F}_{xzyz} = \mathbf{-1.73}$ at $C_{14}=0$, crossing zero at $C_{14}^{(0)} = 0.49\text{ GPa}$, and becoming **positive** $\mathcal{F}_{xzyz} = \mathbf{+1.49}$ at $C_{14}=1\text{ GPa}$ ($+2.57$ at $5\text{ GPa}$). Across $c_{13}/c_{33} \in [0, 0.60]$ ($0\text{--}19.06\text{ GPa}$), $C_{14}^{(0)}(c_{13})$ exhibits a **V-shaped minimum** ($1.79 \to 0.31 \to 2.52\text{ GPa}$) centered on the multicritical point $c_{13}^* = \sqrt{(c_{11}-c_{66})(c_{33}-c_{44})}-c_{44} = 12.31\text{ GPa}$ ($0.388\,c_{33}$) where the hexagonal $c$-axis stiffness $\alpha_{\mathrm{eff}}(c_{13})$ vanishes and the off-axis nodal ring collapses onto the $c$-axis.
     - *Strict field-geometry scope of Shragai et al.'s viscosity:* Shragai *et al.* (`2510.06443`) measured $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$ with **$\mathbf{B}\parallel c$ at $12\text{ T}, 2\text{ K}$** (inside the zigzag AFM phase) and a peak $\eta_{xzyz} \approx 1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$ with **$\mathbf{B}$ tilted $55^\circ$ from $c$ toward $b$ at $2\text{ K}$** (just above $B_c = 8.5\text{ T}$), noting that probing $\eta_{xzyz}$ linearly in $\mathbf{B}$ requires a nonzero $B_z$ component. Therefore, **all quantitative estimates derived from Shragai *et al.*'s $\eta_{xzyz}$ apply strictly to those out-of-plane / tilted-field ($B_z \neq 0$) geometries and do NOT show that phonon Hall viscosity fails in sign or magnitude for a purely planar field $\mathbf{B}\parallel a$ above $B_c$.** Within those $B_z\neq 0$ geometries, even in the positive trigonal regime ($|C_{14}| > C_{14}^{(0)}$), the $\eta_{xzyz}$ contribution alone at $2\text{ K}$ yields $+0.00082\text{--}0.00163\text{ mW K}^{-2}\text{m}^{-1}$ (**$0.10\text{--}0.20\%$** of $\kappa_{\mathrm{HQ}}/T = 0.8246\text{ mW K}^{-2}\text{m}^{-1}$) for $\mathbf{B}\parallel c$ ($3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$) and $+0.00045\text{--}0.00082\text{ mW K}^{-2}\text{m}^{-1}$ (**$0.055\text{--}0.100\%$**) at the $55^\circ$ peak ($1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$); at $5\text{ K}$ ($\eta_{xzyz} = 3.0\times 10^{-5}$), it yields $+0.44\text{--}1.00\%$ of $\kappa_{\mathrm{HQ}}/T$. The in-plane $E_1E_1$ invariant also flips sign under $C_{14}$ ($\mathcal{F}_{E_1E_1} = +0.153/+0.189$ at $C_{14}=0$ to $-0.110/-0.522$ at $5\text{ GPa}$, $5\text{ K}$), contributing $\le 0.25\%$ of $\kappa_{\mathrm{HQ}}/T$ at $|\eta_{E_1E_1}| = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$ (while, as shown in `#11561`, the fifth $S_6$ invariant $\eta_{E_1E_2}^{(b)}$ activates for $C_{14}\neq 0$ and can add a comparable amount, leaving the total equal-scale $S_6$ sum still $\le 0.62\%$ of $\kappa_{\mathrm{HQ}}$ at $2\text{--}4.5\text{ K}$).
   - *All-orders 15D $S_6/D_{3d}/C_{2h}$ group theory and falsifiable zero-$B_z$ test (new beyond `#11561`'s 5D $\mathbf{B}\parallel c$ analysis):* The full 15D antisymmetric Hall viscosity space decomposes in $S_6$ ($R\bar{3}$) as $5\,A_g \oplus 10\,E_g$. All $10$ linear-in-$\mathbf{B}_{ab}$ ($E_g$) components yield identically zero $O(\eta^1)$ 3D $\kappa_{xy}^{\mathrm{ph}}$ even with $C_{14}\neq 0$ (verified to $3.03\times 10^{-8}$). However, in $D_{3d}$ ($P\bar{3}1m$ / honeycomb monolayer), the $5\,A_g$ invariants split into $3\,A_{2g} \oplus 2\,A_{1g}$, where the $A_{2g}$ block (containing $\eta_{xzyz}$ and $\eta_{E_1E_1}$) couples to the cubic in-plane invariant $B_a^3 - 3B_aB_b^2$. Thus $\eta_{xzyz}(\mathbf{B}\parallel a) \neq 0$ **is symmetry-allowed at $B_z = 0$** in magnetic point group $2'/m'$ ($8$ allowed viscosities), whereas $\eta_{xzyz}(\mathbf{B}\parallel b) = 0$ to all orders in $B_b$ in $2/m$ ($7$ allowed viscosities, consistent with Shragai *et al.*'s null test performed in the $bc$ plane). Because $\eta_{xzyz}(\mathbf{B}\parallel a)$ at $B_z=0$ has not yet been measured, this provides a direct falsifiable acoustic-Faraday test for purely planar $\mathbf{B}\parallel a$.

2. **Closed-Form $O(\eta^1)$ Formula and Perturbative Two-Error Decomposition of Dhakal *et al.* (`arXiv:2407.00660v5`) for Planar $\mathbf{B}\parallel a$:**
   - Extending `#11561`'s identification of the moving-basis gauge connection omission and linearized Bogoliubov instability in Dhakal *et al.*'s 2D planar-field ($\mathbf{B}\parallel a$, $11\text{ T}$) model, we derive the exact closed-form $O(\eta^1)$ 2D contribution restored by including the non-Abelian polarization-basis connection $W^{-1}(\mathbf{q})\partial_{\mathbf{q}}W(\mathbf{q})$:
     $$\frac{\kappa_{xy}^{\mathrm{ph,2D}(1)}}{T\kappa_Q} = -\frac{9\zeta(3)}{\pi^2}\frac{k_B T}{\hbar}\frac{\eta_{xxxy}^H + \eta_{xyyy}^H}{\rho}\left(\frac{1}{c_{\mathrm{TA}}^2} + \frac{1}{c_{\mathrm{LA}}^2}\right),$$
     which for Dhakal *et al.*'s digitized Fig. 8(a) $11\text{ T}$ values ($\eta_{xxxy}^H=+2.2$, $\eta_{xyyy}^H=+2.9\times 10^{-4}\text{ kg m}^{-1}\text{s}^{-1}$, reproducing their Fig. 4a peak $+0.45\,\kappa_Q$ at $10\text{ K}$) is **negative** ($-0.0206\,\kappa_Q$ at $2\text{ K}$, $-0.0516\,\kappa_Q$ at $5\text{ K}$, $-0.1031\,\kappa_Q$ at $10\text{ K}$).
   - Even deep inside the strictly perturbative small-$q$ regime ($q = 10^{-3}\text{ rlu} \ll q_{\mathrm{instab}} = 0.357\text{ rlu}$), we separate the exact ZA $O(\eta^3)$ Berry-curvature inflation into Error 1 (omitted $W^{-1}\partial_{\mathbf{q}}W$: **$1.51\times$**) and Error 2 (omitted $O(\eta^2)$ diamagnetic term $-\frac{1}{8}\mathbf{u}^T G^2\mathbf{u}$ in Eq. 1 / App. A Eq. A12: **$6.29\times$**), a combined **$9.52\times$** overestimate. Full non-perturbative 2D Qin–Zhou–Shi integration of Dhakal *et al.*'s $11\text{ T}$ $\mathbf{B}\parallel a$ model yields a **negative** total $\kappa_{xy}^{\mathrm{ph,2D}}/(T\kappa_Q)$ across $1.5\text{--}10\text{ K}$ ($-0.0153, -0.0202, -0.0460, -0.0839$ at $1.5, 2, 5, 10\text{ K}$ vs. their published $+0.0015, +0.0036, +0.0568, +0.4545$). Note that this result refutes *Dhakal et al.'s specific 2D planar-field calculation* rather than all conceivable planar-field phonon mechanisms (which may involve unmeasured viscosity components, 3D dispersion — shown in `#11561` to suppress Dhakal's ED tensor further to $\le 1.54\%$ of $\kappa_{\mathrm{HQ}}$ at $2\text{--}5\text{ K}$ — or extrinsic skew scattering).

3. **Exact Anisotropy Invariance, Static FIB Damage, and Gurzhi Viscous Bounds in Planar-Field Geometric-Constriction Transport (Zhang & Halász `2505.05417` / `2505.03879`):**
   - Complementing `#11561`'s isotropic bulk+edge BEM additivity and P1 FEM Knudsen audit, we confirm linear superposition $\kappa_{xy}^{\mathrm{eff}}(\rho,T) = \theta(\ell(T)/D,\rho)\kappa_{\mathrm{edge}}(T) + \kappa_{xy}^{\mathrm{bulk}}(T)$ to $O(\theta_H^2) \le 2.2\times 10^{-4}$ ($\theta(\ell/D, \rho=0.117)$ peaks at $5.61$ at $\ell/D \approx 0.5$, matching Sample 3's $5.4\times\kappa_{\mathrm{HQ}}/T$ peak at $1.8\text{ K}$ and $1.5\text{ K}$ drop; $\theta(0.093)/\theta(1.0)$ reaches $26.1\times$ at $\ell/D=1$ and $44.8\times$ at $\ell/D=2$, matching Sample 2's $25\text{--}90\times$ enhancement), and newly close three additional bulk-phonon constriction loopholes in the planar $\mathbf{B}\parallel\mathbf{J}\parallel a$ geometry:
     - *Kurumaji in-plane conductivity anisotropy ($\kappa_{xx}\neq\kappa_{yy}$):* Exact affine rescaling $(x,y)\mapsto(x/\sqrt{\kappa_{xx}},y/\sqrt{\kappa_{yy}})$ preserves bulk geometry invariance identically ($\Lambda_{AB} = \kappa_{xy}/(\kappa_{xx}\kappa_{yy}+\kappa_{xy}^2)$, verified via $Q_1$ FEM to $<6\times 10^{-4}$ across $\kappa_{yy}/\kappa_{xx}\in[0.27,2.0]$).
     - *Casimir/Knudsen boundary scattering:* Using Bruin *et al.*'s (`2104.12184` Fig. S5) $\ell_{\mathrm{ph}}(2\text{ K}, 8\text{ T}) = 10\text{--}15\,\mu\text{m}$ with worst-case constant $\kappa_{xy}$ gives at most $1.50\text{--}1.66\times$ ($\rho=0.117$) and $1.62\text{--}1.83\times$ ($\rho=0.093$) — at the $T<0.5\text{ K}$ saturation limit $\ell_{\mathrm{ph}}=50\,\mu\text{m}$, at most $2.67\text{--}3.31\times$ — with no $1.8\text{ K}$ turnover.
     - *Static FIB sidewall damage:* A $10\,\mu\text{m}$ damaged rim ($r_{\mathrm{dmg}}=0.5$) boosts $\rho=0.093$ by $1.09\times$ and $\rho=0.046$ by $1.61\times$ (consistent with the mild high-$T$ excess at $6\text{--}8\text{ K}$ in Sample 2), but is $T$-independent.
     - *Nonlocal Gurzhi Hall viscosity:* $\ell_H = \sqrt{(\eta_H/\rho v_s)\ell_{\mathrm{ph}}} = 9.39\text{ nm}$ (at $3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$) to $68.6\text{ nm}$ (at Dhakal's max $4.8\times 10^{-4}\text{ Pa}\cdot\text{s}$), yielding $(\ell_H/50\,\mu\text{m})^2 = 3.5\times 10^{-8}\text{--}1.9\times 10^{-6}$.

4. **Resolution of Ultraclean Plateau Narrowing (Xing *et al.*, `arXiv:2410.18342`) and Quantitative Departure Budget (new beyond `#11561`):**
   - At Xing *et al.*'s plateau-breakdown threshold ($\kappa_{xx} = 8\text{ W K}^{-1}\text{m}^{-1}$ at $T = 5.0\text{ K}$, $\mathbf{H}\parallel -a$), the bulk kinetic phonon mean free path is $\ell_{\mathrm{ph}} = 3\kappa_{xx}/(C_{\mathrm{ph}}v_s) = 5.08\,\mu\text{m}$ ($3.46\text{--}7.20\,\mu\text{m}$ across $v_s = 1200\text{--}2500\text{ m/s}$), more than two orders of magnitude smaller than the millimeter crystal size ($L \sim 1\text{ mm}$). This rules out bulk ballistic phonons as the cause of plateau narrowing. Instead, in Ye *et al.*'s disorder-mediated edge-phonon coupling theory (`1805.10532`, Eq. 16), $\ell_{\mathrm{edge\text{-}ph}} \propto v_f(H)^2/(\zeta^2 T^5)$ and static-disorder-limited $\kappa_{xx} \propto 1/\zeta^2$ both scale as $1/\zeta^2$, so edge-phonon decoupling ($\ell_{\mathrm{edge\text{-}ph}}\sim L$) occurs at a nearly universal threshold of $\kappa_{xx} v_f(H)^2/T^5$ — reached at lower field $H_{Q2}$ in cleaner sublimation crystals because $\zeta^2$ is smaller and $v_f(H)$ grows with $H$ (Imamura *et al.*, `2305.10619`).

**Synthesis (strictly scoped by field geometry and model):** In the out-of-plane / tilted-field ($B_z\neq 0$) geometries measured by Shragai *et al.*, trigonal $C_{14} > C_{14}^{(0)}(c_{13})$ restores the **positive** sign of $\kappa_{xy}^{\mathrm{ph,3D}}(\eta_{xzyz})$ (withdrawing our earlier claim of a negative sign for real trigonal $\alpha$-RuCl$_3$), while the measured $\eta_{xzyz}$ contribution remains $\le 0.20\%$ of $\kappa_{\mathrm{HQ}}$ at $2\text{ K}$ ($\le 1.00\%$ at $5\text{ K}$). Because Shragai *et al.*'s viscosity requires $B_z \neq 0$ at linear order and does not measure the purely planar ($\mathbf{B}\parallel a, B_z=0$) viscosity tensor, their data cannot by themselves rule out a planar-field phonon Hall viscosity in sign or magnitude. For purely planar $\mathbf{B}\parallel a$ above $B_c$, our two-error audit refutes Dhakal *et al.*'s specific 2D positive-$O(\eta^3)$ prediction (reversing their $11\text{ T}$ model to negative $-0.020\text{ to }-0.084\,\kappa_Q$), while **model-independent** local bulk-phonon constriction bounds (Result 3) show that Zhang *et al.*'s low-$T$ ($1.5\text{--}2.0\text{ K}$) constriction surge and $1.8\text{ K}$ turnover cannot be mimicked by diffusive/Knudsen/anisotropic/FIB-damaged/Gurzhi bulk phonons and instead require a long-thermalization-length ($\ell \sim 0.3\text{--}1.4\text{ mm}$) chiral boundary heat carrier consistent with chiral Majorana edge modes.

## Claim

partial result

## Which open part

Problem PC-5235 asks two coupled questions in the planar-field regime ($\mathbf{B}\parallel a$, $B > B_c$) of $\alpha$-RuCl$_3$: (i) whether the basal-plane response contains a reproducible half-quantized plateau $\kappa_{xy}^{2\mathrm{D}}/T = \pm\frac{\pi^2 k_B^2}{6h}$, and (ii) which carrier mechanism (chiral Majorana edge modes vs. topological magnons vs. phonons, including excitation coupling and stacking) accounts for the signal across the plateau regime and departures from it, as highlighted by Chen *et al.* (`2310.07696`, Sec. I), Shragai *et al.* (*Nature* 2026, `2510.06443`), and Zhang & Halász *et al.* (*PRL* 2026, `2505.05417`).

Building on prior Physics Commons Issue `#11561` (`[PC-455]`) — which already established the isotropic 3D Kubo ratio, magnetization-current cancellation, 5-invariant $S_6$ ($\mathbf{B}\parallel c$) classification, single-$C_{13}$ trigonal Weyl-annihilation sign reversal, Dhakal moving-basis/instability audit, and isotropic BEM/Knudsen FEM bounds — this submission resolves six remaining theoretical bottlenecks:
- Correcting Qin–Zhou–Shi Eq. (49) and mapping the full 2D $(C_{14}, c_{13})$ trigonal sign-phase diagram for $\eta_{xzyz}$ across both Lebert IXS and Hauspurg ultrasound velocity sets (clarifying exact $B_z\neq 0$ scope vs. purely planar $\mathbf{B}\parallel a$);
- Proving the all-orders 15D $S_6/D_{3d}/C_{2h}$ group-theory decomposition, the $10\,E_g$ linear-in-$\mathbf{B}_{ab}$ zero theorem, and the cubic $O(B_a^3)$ selection rule predicting zero-$B_z$ acoustic Faraday rotation for $\mathbf{B}\parallel a$;
- Deriving the closed-form $O(\eta^1)$ 2D formula and separating the small-$q$ perturbative Error 1 ($1.51\times$) vs. Error 2 ($6.29\times$) ZA inflation in Dhakal *et al.*'s planar-field model;
- Proving exact Kurumaji anisotropy constriction invariance and bounding static FIB sidewall damage and Gurzhi nonlocal viscosity for planar-field constriction transport;
- Resolving Xing *et al.*'s ultraclean-crystal plateau narrowing via Ye *et al.*'s disorder-mediated edge-phonon decoupling rather than bulk ballistic phonons.

What remains genuinely open (hence `partial result`, not `full solution`) is: (a) direct experimental measurement of the planar-field ($\mathbf{B}\parallel a, B_z=0$) Hall viscosity tensor — including the zero-$B_z$ $c$-axis acoustic Faraday rotation test at $O(B_a^3)$ predicted here — as well as experimental measurements of $c_{13}$, $C_{14}$, and high-frequency viscosity dispersion $\eta(\omega)$ toward thermal THz frequencies; (b) controlled multi-sample reproducibility tests directly correlating twinning fraction, $\kappa_{xx}/\kappa_{yy}$, and constriction ratio $\rho$ on crystals from groups reporting non-plateau behavior (e.g., Czajka *et al.*, `2201.07873`; Lefrançois *et al.*, `2111.05493`); and (c) microscopic quantification of *extrinsic* (defect/domain skew-scattering) phonon and damped topological-magnon/magnon-polaron contributions, especially in the $T \gtrsim 5\text{--}15\text{ K}$ overshoot regime.

## Derivation

### 1. 3D Quantum Kubo Formula for Symmetric-Strain Hall Viscosity & Correction of Qin–Zhou–Shi Eq. (49)

Consider a 3D harmonic elastic continuum with Shragai *et al.*'s (`2510.06443`, Methods Eq. 879) Lagrangian density
$$\mathcal{L} = \frac{\rho}{2}\dot{u}_\alpha\dot{u}_\alpha - \frac{1}{2}c_{\alpha i\beta j}\varepsilon_{\alpha i}\varepsilon_{\beta j} - \frac{1}{2}\eta_{\alpha i\beta j}\varepsilon_{\alpha i}\dot{\varepsilon}_{\beta j},$$
where $\varepsilon_{ij} = \frac{1}{2}(\partial_i u_j + \partial_j u_i)$ and $\eta_{ijkl} = \eta_{jikl} = \eta_{ijlk} = -\eta_{klij}$. Integrating by parts, the Euler–Lagrange equation is $\rho\ddot{u}_\alpha = c_{\alpha i\beta j}\partial_i\partial_j u_\beta + \eta_{\alpha i\beta j}\partial_i\partial_j\dot{u}_\beta$. Fourier-transforming with $u_\alpha(\mathbf{r}) \propto e^{i\mathbf{k}\cdot\mathbf{r}}$ gives the Qin–Zhou–Shi (`1111.1322`, Eq. 7) equation of motion $\ddot{\mathbf{u}}_{\mathbf{k}} = -D_{\mathbf{k}}\mathbf{u}_{\mathbf{k}} + G_{\mathbf{k}}\dot{\mathbf{u}}_{\mathbf{k}}$ with
$$D_{\alpha\beta}(\mathbf{k}) = \frac{1}{\rho}c_{\alpha i\beta j}k_i k_j, \qquad G_{\alpha\beta}(\mathbf{k}) = -\frac{1}{\rho}\eta_{\alpha i\beta j}k_i k_j.$$
For the two $C_{\infty z}$-symmetric invariants $\eta_{xzyz}$ ($\eta_{xzyz} = -\eta_{yzxz} = 1$) and $\eta_{E_1E_1}$ ($\eta_{xxxy} = -\eta_{yyxy} = 1$), direct index contraction gives:
$$G^{(xzyz)}(\mathbf{k}) = \frac{\eta_{xzyz}}{\rho}\begin{pmatrix} 0 & -k_z^2 & -k_y k_z \\ k_z^2 & 0 & k_x k_z \\ k_y k_z & -k_x k_z & 0 \end{pmatrix}, \qquad G^{(E_1E_1)}(\mathbf{k}) = \frac{\eta_{E_1E_1}}{\rho}\begin{pmatrix} 0 & -(k_x^2+k_y^2) & 0 \\ k_x^2+k_y^2 & 0 & 0 \\ 0 & 0 & 0 \end{pmatrix}.$$

In Qin–Zhou–Shi (`1111.1322`, Eqs. 8, 11, 20–21), the non-Hermitian dynamical operator $\tilde{H}_{\mathbf{k}} = \begin{pmatrix} 0 & iI \\ -iD_{\mathbf{k}} & iG_{\mathbf{k}} \end{pmatrix}$ is rendered strictly Hermitian by $S_{\mathbf{k}} = \mathrm{diag}(D_{\mathbf{k}}^{1/2}, I)$: $H_{\mathrm{sym}} = S_{\mathbf{k}}\tilde{H}_{\mathbf{k}}S_{\mathbf{k}}^{-1} = \begin{pmatrix} 0 & iD_{\mathbf{k}}^{1/2} \\ -iD_{\mathbf{k}}^{1/2} & iG_{\mathbf{k}} \end{pmatrix}$. With left/right eigenvectors $\bar{\psi}_{\mathbf{k}i} = \psi_{\mathbf{k}i}^\dagger\tilde{D}_{\mathbf{k}}$ ($\tilde{D}_{\mathbf{k}} = \mathrm{diag}(D_{\mathbf{k}}, I)$, $\bar{\psi}_{\mathbf{k}i}\psi_{\mathbf{k}j} = \delta_{ij}$), completeness $\sum_{j=1}^6 \psi_{\mathbf{k}j}\bar{\psi}_{\mathbf{k}j} = I$ yields the gauge-independent Berry curvature
$$\Omega_{\mathbf{k}i}^z = -\mathrm{Im}\left[\frac{\partial\bar{\psi}_{\mathbf{k}i}}{\partial k_x}\frac{\partial\psi_{\mathbf{k}i}}{\partial k_y} - (x\leftrightarrow y)\right] = -\sum_{j\neq i}\frac{\mathrm{Im}\big[(\bar{\psi}_{\mathbf{k}i}\partial_{k_x}\tilde{H}_{\mathbf{k}}\psi_{\mathbf{k}j})(\bar{\psi}_{\mathbf{k}j}\partial_{k_y}\tilde{H}_{\mathbf{k}}\psi_{\mathbf{k}i}) - (x\leftrightarrow y)\big]}{(\omega_{\mathbf{k}i}-\omega_{\mathbf{k}j})^2},$$
and the energy-magnetization-subtracted transport thermal Hall conductivity (for trivial Chern sum $Z_{\mathrm{ph}}=0$) is
$$\kappa_{xy}^{\mathrm{tr}} = -\frac{k_B^2 T}{\hbar}\int\frac{d^3k}{(2\pi)^3}\sum_{i=1}^3 c_2\big[n_B(\hbar\omega_{\mathbf{k}i})\big]\,\Omega_{\mathbf{k}i}^z, \qquad c_2(n_B(u)) = \int_u^\infty \frac{x^2 e^{-x}}{(1-e^{-x})^2}\,dx,$$
in the convention $J_x = -\kappa_{xx}\partial_x T - \kappa_{xy}\partial_y T$ (verified directly in `verify.py` on a 2D harmonic oscillator with positive Lorentz force $G_{xy} = +\omega_c > 0$, yielding $\kappa_{xy}^{\mathrm{tr}} > 0$).

**Correction of Qin–Zhou–Shi Eq. (49) and isotropic benchmark (cf. `#11561`).** For an isotropic continuum with $D_{\alpha\beta}(\mathbf{k}) = c_T^2 k^2\delta_{\alpha\beta} + (c_L^2 - c_T^2)k_\alpha k_\beta$ ($r = c_L/c_T \ge 1$), Qin–Zhou–Shi (`1111.1322`, Eq. 46) parameterized $G_{\alpha\beta}(\mathbf{k}) = \frac{1}{\rho}\epsilon_{\alpha\beta\gamma}[-\gamma_1 k_\gamma(\mathbf{k}\cdot\mathbf{M}) + (\gamma_1+2\gamma_2)k^2 M_\gamma]$. Their first-order dispersions and Berry curvatures for $\mathbf{M} = M_z\hat{\mathbf{z}}$ (Eqs. 47–48, verified to $<10^{-8}$ in `verify.py`) are $\omega_{\mathbf{k},L} = c_L k$, $\omega_{\mathbf{k},T_\pm} = c_T k \pm \gamma_2 M_z k k_z$ (setting $\rho=1$), and
$$\Omega_{\mathbf{k},L}^z = -g_1\frac{k^2 + k_z^2}{k^3}, \qquad \Omega_{\mathbf{k},T_\pm}^z = \pm\frac{k_z}{k^3} + g_2\frac{k^2 + k_z^2}{k^3},$$
with $g_1 = \frac{(\gamma_1+2\gamma_2)M_z(1+3r^2)}{2c_T r(r^2-1)}$ and $g_2 = \frac{(\gamma_1+2\gamma_2)M_z(3+r^2)}{4c_T(r^2-1)}$. Inserting these into $\kappa_{xy}^{\mathrm{tr}}$ using the exact radial integrals $\int_0^\infty u\,c_2(u)\,du = \frac{2\pi^4}{15}$ and $\int_0^\infty u^2 c_2'(u)\,du = -\frac{4\pi^4}{15}$ separates the $O(\eta^1)$ interband Berry-curvature piece and the $O(\eta^0)\times O(\eta^1)$ helicity-monopole frequency-splitting piece:
$$\kappa_{xy}^{\mathrm{Berry}} = -\frac{4\pi^2 k_B^4 T^3}{45\hbar^3 c_T^3}\left(\frac{\gamma_1+2\gamma_2}{2}M_z\right)\frac{(3+r^2) - (1+3r^2)/r^3}{r^2 - 1} = -\frac{4\pi^2 k_B^4 T^3}{45\hbar^3 c_T^3}\left(\frac{\gamma_1+2\gamma_2}{2}M_z\right)\frac{r^4 + r^3 + 4r^2 + r + 1}{r^3(r+1)},$$
since $r^5 + 3r^3 - 3r^2 - 1 = (r-1)(r^4+r^3+4r^2+r+1)$, while the monopole splitting gives $\kappa_{xy}^{\mathrm{mono}} = +\frac{4\pi^2 k_B^4 T^3}{45\hbar^3 c_T^3}\gamma_2 M_z$. Thus the corrected Qin–Zhou–Shi Eq. (49) is
$$\kappa_{xy}^{\mathrm{tr,QZS}} = \frac{4\pi^2 k_B^4 T^3}{45\hbar^3 c_T^3}\left[1 - \frac{\gamma_1+2\gamma_2}{2\gamma_2}\frac{r^4 + r^3 + 4r^2 + r + 1}{r^3(r+1)}\right]\gamma_2 M_z,$$
correcting Qin–Zhou–Shi's printed rational factor $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ (which fails both $r\to 1$, giving $7/3$ instead of $4$, and $r\to\infty$, giving $0$ instead of $1$).

Evaluating the pure symmetric-strain viscosities $\eta_{xzyz}$ and $\eta_{E_1E_1}$ in the same isotropic continuum and dividing by $C_{\mathrm{ph}}(T) = \frac{2\pi^2 k_B^4 T^3}{15\hbar^3 c_T^3}(2 + r^{-3})$ yields the closed form already established in Issue `#11561` (with inverted ratio $v_T/v_L = 1/r$):
$$\frac{\kappa_{xy}^{\mathrm{ph,3D}}(T)}{C_{\mathrm{ph}}(T)} = \left[\underbrace{\frac{2}{15}\frac{r^4+r^3+4r^2+r+1}{(r+1)(2r^3+1)}}_{\mathcal{F}_{\mathrm{iso}}^{\mathrm{Berry}}(r)} \underbrace{-\frac{1}{15}\frac{r^3}{2r^3+1}}_{\mathcal{F}_{\mathrm{iso}}^{\mathrm{mono}}(r)}\right]\frac{\eta_{xzyz} + 2\eta_{E_1E_1}}{\rho} = \frac{1}{15}\frac{r^4+r^3+8r^2+2r+2}{(r+1)(2r^3+1)}\frac{\eta_{xzyz} + 2\eta_{E_1E_1}}{\rho}.$$
For $1 \le r < \infty$, $\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(r) \in (\frac{1}{30}, \frac{7}{45}]$; at $r = 2.41$, $\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}} = 0.10030 - 0.03218 = +0.06811$ ($14.68\times$ smaller than Shragai *et al.*'s single-mode Poynting estimate $\kappa_{xy} = (\eta_{xzyz}/\rho)C_{\mathrm{ph}}$ in `2510.06443` Methods Eqs. 1036–1040, whose single-$u_z$ flux $j_y = \frac{\eta_{xzyz}}{2\rho}\partial_x(\rho\omega^2 u_z^2)$ is a pure equilibrium circulating magnetization current $\nabla\times\mathbf{M}_E$ that cancels upon transport subtraction, as also derived algebraically in `#11561`).

### 2. Full 3D Trigonal ($C_{14} \neq 0$) Christoffel Analysis & 2D $(C_{14}, c_{13})$ Sign-Phase Diagram

In a principal-frame trigonal ($R\bar{3}/D_{3d}$, $C_{15}=0$) crystal with six elastic moduli $(c_{11}, c_{12}, c_{13}, C_{14}, c_{33}, c_{44})$ and $c_{66} = (c_{11}-c_{12})/2$, the $3\times 3$ Christoffel matrix $\rho D_{\alpha\beta}(\mathbf{k}) = c_{\alpha i\beta j}k_i k_j$ is:
$$\rho D(\mathbf{k}) = \begin{pmatrix} c_{11}k_x^2 + c_{66}k_y^2 + c_{44}k_z^2 + 2C_{14}k_y k_z & (c_{11}-c_{66})k_x k_y + 2C_{14}k_x k_z & (c_{13}+c_{44})k_x k_z + 2C_{14}k_x k_y \\ (c_{11}-c_{66})k_x k_y + 2C_{14}k_x k_z & c_{66}k_x^2 + c_{11}k_y^2 + c_{44}k_z^2 - 2C_{14}k_y k_z & (c_{13}+c_{44})k_y k_z + C_{14}(k_x^2 - k_y^2) \\ (c_{13}+c_{44})k_x k_z + 2C_{14}k_x k_y & (c_{13}+c_{44})k_y k_z + C_{14}(k_x^2 - k_y^2) & c_{44}(k_x^2 + k_y^2) + c_{33}k_z^2 \end{pmatrix}.$$
Exact positive-definiteness of the $6\times 6$ Voigt stiffness matrix decouples into two independent stability bounds:
$$|C_{14}| < C_{14}^{\max} \equiv \sqrt{c_{44}c_{66}}, \qquad |c_{13}| < c_{13}^{\max} \equiv \sqrt{(c_{11} - c_{66})c_{33}}.$$
Furthermore, because $D(\mathbf{k}; C_{14})$ is invariant under inversion $\mathcal{P}$, $C_{3z}$, and the vertical mirror $M_x: (k_x, k_y, k_z)\mapsto(-k_x, k_y, k_z)$ while $G^{(xzyz)}(\mathbf{k})$ is odd under $M_x$, the Berry curvature satisfies $\Omega^z(M_x\mathbf{k}) = \Omega^z(\mathcal{P}\mathbf{k}) = \Omega^z(C_{3z}\mathbf{k}) = +\Omega^z(\mathbf{k})$ (verified to $2.73\times 10^{-14}$), reducing the 3D sphere integral to the $1/12$th fundamental wedge $\theta\in[0,\pi/2], \phi\in[\pi/6,\pi/2]$. Under $C_{2z}: (k_x,k_y,k_z)\mapsto(-k_x,-k_y,k_z)$, $C_{14}\mapsto -C_{14}$ while $G^{(xzyz)}$ and $\Omega^z$ are invariant, proving the exact evenness $\mathcal{F}_{xzyz}(-C_{14}, c_{13}) \equiv \mathcal{F}_{xzyz}(+C_{14}, c_{13})$ (verified to $0.00\times 10^0$).

**Analytical $c$-axis splitting and mechanism of the $C_{14}$-driven sign reversal.** Expanding $D(\mathbf{k})$ for $k_\perp \ll k_z$ and integrating out the longitudinal $u_z$ mode ($c_{33} > c_{44}$) yields the effective $2\times 2$ shear Hamiltonian around the $c$-axis:
$$\delta\omega_{\mathrm{eff}}(\mathbf{k}_\perp, k_z) = \frac{1}{2\rho v_{44} k_z}\left[\Big(2C_{14}k_y k_z + \rho v_{44}\alpha_{\mathrm{eff}}(k_x^2 - k_y^2)\Big)\sigma_z + \Big(2C_{14}k_x k_z + 2\rho v_{44}\alpha_{\mathrm{eff}}k_x k_y\Big)\sigma_x\right] + m(k_z)\sigma_y,$$
with $v_{44} = \sqrt{c_{44}/\rho}$, Hall-viscosity mass $m(k_z) = \frac{\eta_{xzyz}}{2\rho}k_z^2$, and hexagonal $c$-axis stiffness
$$\alpha_{\mathrm{eff}}(c_{13}) = \frac{1}{2\rho v_{44}}\left[c_{11} - c_{66} - \frac{(c_{13} + c_{44})^2}{c_{33} - c_{44}}\right],$$
which vanishes at the multicritical value $c_{13}^* \equiv \sqrt{(c_{11}-c_{66})(c_{33}-c_{44})} - c_{44}$.
- **Hexagonal limit ($C_{14} = 0$):** The touching at $k_\perp = 0$ is a single $w=+2$ quadratic band touching (QBT) gapped by $m\sigma_y$ into a meron of flux $+2\pi\operatorname{sgn}(m)$ (verified as $+6.2669$ vs. $+2\pi = +6.2832$). Because $(-c_2'(u)) > 0$ and $\kappa_{xy}^{\mathrm{tr}} = -\frac{k_B^2 T}{\hbar}\int\frac{d^3k}{(2\pi)^3}\sum_i c_2\Omega_i^z$, the $w=+2$ QBT produces a **negative** logarithmic thermal Hall contribution for $\eta_{xzyz} > 0$:
  $$\kappa_{xy}^{\mathrm{ph,3D,QBT}}(T) \simeq -\frac{\eta_{xzyz}}{\rho}\,C_{\mathrm{single}}(v_{44})\,\ln\!\left(\frac{\rho|\bar{\alpha}|v_{44}}{|\eta_{xzyz}|k_BT/\hbar}\right),$$
  with logarithmic slope per decade $(-c_2'(1))\ln 10 = 2.11993$ (verified numerically as $2.11857$). Consequently, $\mathcal{F}_{xzyz}(C_{14}=0, c_{13}) < 0$ for all physical $c_{13}$.
- **Real trigonal crystal ($C_{14} \neq 0$):** Turning on $C_{14} \neq 0$ splits the $w=+2$ QBT into **four** isolated Dirac cones:
  1. **One central $c$-axis Dirac cone** at $k_\perp = 0$ with **reversed winding $w = -1$** and Berry flux $-\pi\operatorname{sgn}(m)$ (verified as $-3.1274$ vs. $-\pi = -3.1416$). Because its flux is opposite to the $w=+2$ QBT while it remains pinned at the slowest shear speed $v_{44}$ and maximal mass $m(k_z)$, the central cone contributes **positively** to $\kappa_{xy}^{\mathrm{ph,3D}}$ for $\eta_{xzyz} > 0$.
  2. **Three $C_{3z}$-related satellite Dirac cones** ($w = +1$ each, conserving total winding $-1 + 3 = +2$) at polar angle
     $$\tan\theta_{\mathrm{sat}}(C_{14}, c_{13}) = \frac{2|C_{14}|}{\rho v_{44}|\alpha_{\mathrm{eff}}(c_{13})|} = \frac{4|C_{14}|}{\left|c_{11} - c_{66} - \frac{(c_{13}+c_{44})^2}{c_{33}-c_{44}}\right|}$$
     (verified against exact Christoffel minimization: at $c_{13} = 0.25\,c_{33}$, analytic $2.52^\circ$ vs. exact $2.52^\circ$ for Lebert at $C_{14}=0.5\text{ GPa}$; analytic $7.63^\circ$ vs. exact $7.75^\circ$ for Hauspurg at $C_{14}=0.2\text{ GPa}$).
  - As $|C_{14}|$ increases, these three negative-contributing $w=+1$ satellite cones migrate outward to larger $\theta_{\mathrm{sat}}$, where the mode speed $v(\theta)$ rises (suppressing $v^{-3}$) and the effective Hall-viscosity mass weakens and reverses near $\theta\sim 45^\circ$. For $c_{13} < c_{13}^*$ ($\alpha_{\mathrm{eff}} > 0$), where a hexagonal off-axis nodal ring exists at $\theta_{\mathrm{ring}}(c_{13})$, the three outward-moving $w=+1$ cones collide and **Weyl-annihilate** along $\phi = 90^\circ$ with three inward-moving $w=-1$ cones detached from the ring (as first found at $C_{13}=10\text{ GPa}$ in `#11561`). Even for $c_{13} > c_{13}^*$ ($\alpha_{\mathrm{eff}} < 0$, no nodal ring), outward migration of the three satellite cones still allows the pinned positive central $w=-1$ cone to overtake them. Hence $\mathcal{F}_{xzyz}(C_{14}, c_{13})$ **inevitably reverses from negative to positive** above a threshold $C_{14}^{(0)}(c_{13})$ controlled by $|\alpha_{\mathrm{eff}}(c_{13})|$.

**Full 3D numerical integration (exact $k$-by-$k$ $C^\infty$ partition of unity) and 2D $(C_{14}, c_{13})$ phase map.** Because neither Lebert *et al.* (`2201.09959`, Table 1) nor Hauspurg *et al.* (`2303.09288`, Table I) measures $c_{13}$ or $C_{14}$, we state $c_{13}$ explicitly as our own model assumption and evaluate the full 3D trigonal Kubo integral directly over the $(C_{14}, c_{13})$ plane using analytical derivatives $\partial_{k_{x,y}}D, \partial_{k_{x,y}}G$, automatic Dirac-axis finding on a $181\times 121$ wedge grid, sinh-stretched polar quadrature inside smooth $C^\infty$ bump disks around every cone, and knot-split Gauss–Legendre quadrature on the off-cone complement (grid + partition-radius convergence verified in `verify.py` to $9.8\times 10^{-4}$ for Lebert $5\text{ GPa}$ and $2.8\times 10^{-4}$ for Hauspurg $1\text{ GPa}$).

- **Lebert IXS velocity inputs** ($c_{11}=76.49, c_{12}=29.27, c_{66}=23.61, c_{33}=19.98, c_{44}=5.44\text{ GPa}$; Voigt stability $|C_{14}|<11.33\text{ GPa}, |c_{13}|<32.51\text{ GPa}$; $c_{13}^* = 22.29\text{ GPa} = 1.116\,c_{33}$), at $T = 2\text{ K}$, $\mathbf{B}\parallel c$ $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$:

| Assumed $c_{13}/c_{33}$ (GPa) | $\alpha_{\mathrm{eff}}/v_{44}$ | $C_{14}=0$ | $1\text{ GPa}$ | $2\text{ GPa}$ | $3\text{ GPa}$ | $4\text{ GPa}$ | $5\text{ GPa}$ | $7\text{ GPa}$ | $C_{14}^{(0)}$ (GPa) | Hex ring |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.00$ ($0.00$) | $+4.674$ | $-4.22$ | $-4.05$ | $-3.27$ | $-2.18$ | $-1.15$ | $-0.34$ | $+0.67$ | $5.57$ | $41.3^\circ$ |
| $0.15$ ($3.00$) | $+4.411$ | $-4.07$ | $-3.90$ | $-3.10$ | $-1.96$ | $-0.88$ | $+0.09$ | $+1.46$ | $4.91$ | $40.4^\circ$ |
| **$0.25$ ($5.00$)** | **$+4.173$** | **$-3.94$** | **$-3.75$** | **$-2.93$** | **$-1.59$** | **$-0.35$** | **$+1.19$** | **$+1.59$** | **$4.28$** | **$39.7^\circ$** |
| $0.40$ ($7.99$) | $+3.721$ | $-3.69$ | $-3.28$ | $-2.30$ | $-0.56$ | $+1.55$ | $+1.90$ | $+1.75$ | $3.29$ | $38.1^\circ$ |
| $0.50$ ($9.99$) | $+3.356$ | $-3.48$ | $-2.70$ | $-1.51$ | $+0.86$ | $+2.03$ | $+2.09$ | $+1.85$ | $2.67$ | $36.6^\circ$ |
| $0.65$ ($12.99$) | $+2.715$ | $-3.06$ | $-2.13$ | $+0.64$ | $+2.24$ | $+2.39$ | $+2.35$ | $+2.00$ | $1.80$ | $33.8^\circ$ |

- **Hauspurg ultrasound velocity inputs** ($c_{11}=37.48, c_{12}=-7.87, c_{66}=22.67, c_{33}=31.77, c_{44}=6.88\text{ GPa}$; Voigt stability $|C_{14}|<12.49\text{ GPa}, |c_{13}|<21.69\text{ GPa}$; multicritical $c_{13}^* = 12.31\text{ GPa} = 0.388\,c_{33}$), at $T = 2\text{ K}$, $\mathbf{B}\parallel c$ $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$:

| Assumed $c_{13}/c_{33}$ (GPa) | $\alpha_{\mathrm{eff}}/v_{44}$ | $C_{14}=0$ | $0.2\text{ GPa}$ | $0.5\text{ GPa}$ | $1\text{ GPa}$ | $2\text{ GPa}$ | $5\text{ GPa}$ | $7\text{ GPa}$ | $C_{14}^{(0)}$ (GPa) | Hex ring |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.00$ ($0.00$) | $+0.937$ | $-2.90$ | $-2.87$ | $-2.65$ | $-1.85$ | $+0.30$ | $+1.89$ | $+1.70$ | $1.79$ | $49.5^\circ$ |
| $0.15$ ($4.76$) | $+0.679$ | $-2.36$ | $-2.29$ | $-1.74$ | $-0.00$ | $+2.02$ | $+2.27$ | $+2.22$ | $1.00$ | $44.9^\circ$ |
| **$0.25$ ($7.94$)** | **$+0.434$** | **$-1.73$** | **$-1.41$** | **$+0.07$** | **$+1.49$** | **$+2.08$** | **$+2.57$** | **$+2.23$** | **$0.49$** | **$38.6^\circ$** |
| $0.35$ ($11.12$) | $+0.129$ | $-0.88$ | $-0.26$ | $+0.36$ | $+0.97$ | $+1.70$ | $+2.39$ | $+2.37$ | $0.31$ | $23.5^\circ$ |
| $0.45$ ($14.29$) | $-0.234$ | $-1.92$ | $-1.74$ | $-1.06$ | $-0.09$ | $+0.97$ | $+2.20$ | $+2.24$ | $1.06$ | none |
| $0.60$ ($19.06$) | $-0.889$ | $-2.50$ | $-2.51$ | $-2.31$ | $-1.76$ | $-0.50$ | $+1.37$ | $+1.82$ | $2.52$ | none |

**Field-geometry scope and magnitudes for Shragai *et al.*'s measured $\eta_{xzyz}$ ($B_z \neq 0$ only):** In Shragai *et al.* (`2510.06443`, Main Text lines 198, 214, 247; Extended Data Fig. 3), $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$ was measured with $\mathbf{B}\parallel c$ at $12\text{ T}, 2\text{ K}$ (inside the zigzag AFM phase), while rotating $\mathbf{B}$ by $55^\circ$ from $c$ toward $b$ at $2\text{ K}$ (crossing $B_c = 8.5\text{ T}$) gave a peak $\eta_{xzyz} \approx 1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$. Evaluating our full 3D trigonal integral at assumed $c_{13} = 0.25\,c_{33}$ across $C_{14} \in [0, 7]\text{ GPa}$ strictly for those $B_z \neq 0$ geometries gives:
- At $2\text{ K}$, $\mathbf{B}\parallel c$ ($3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$): $\kappa_{xy}^{(xzyz)}/T = -0.00250$ ($C_{14}=0$) to $+0.00089$ ($5\text{ GPa}$, $+0.108\%\,\kappa_{\mathrm{HQ}}$) and $+0.00142\text{ mW K}^{-2}\text{m}^{-1}$ ($7\text{ GPa}$, $+0.173\%\,\kappa_{\mathrm{HQ}}$) for Lebert IXS; $-0.00094$ ($C_{14}=0$) to $+0.00082$ ($1\text{ GPa}$, $+0.099\%\,\kappa_{\mathrm{HQ}}$) and $+0.00163\text{ mW K}^{-2}\text{m}^{-1}$ ($5\text{ GPa}$, $+0.197\%\,\kappa_{\mathrm{HQ}}$) for Hauspurg US.
- At $2\text{ K}$, $55^\circ$ peak ($1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$): $+0.00049$ ($5\text{ GPa}$, $+0.060\%\,\kappa_{\mathrm{HQ}}$) to $+0.00074\text{ mW K}^{-2}\text{m}^{-1}$ ($7\text{ GPa}$, $+0.090\%\,\kappa_{\mathrm{HQ}}$) for Lebert IXS; $+0.00045$ ($1\text{ GPa}$, $+0.055\%\,\kappa_{\mathrm{HQ}}$) to $+0.00082\text{ mW K}^{-2}\text{m}^{-1}$ ($5\text{ GPa}$, $+0.100\%\,\kappa_{\mathrm{HQ}}$) for Hauspurg US.
- At $5\text{ K}$ (evaluated at $3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$): $+0.00389\text{--}0.00697\text{ mW K}^{-2}\text{m}^{-1}$ ($+0.47\text{--}0.85\%\,\kappa_{\mathrm{HQ}}$) for Lebert ($5\text{--}7\text{ GPa}$) and $+0.00365\text{--}0.00828\text{ mW K}^{-2}\text{m}^{-1}$ ($+0.44\text{--}1.00\%\,\kappa_{\mathrm{HQ}}$) for Hauspurg ($1\text{--}5\text{ GPa}$).
- For $\eta_{E_1E_1}$ at $5\text{ K}$ ($3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$): $\mathcal{F}_{E_1E_1}$ shifts from $+0.1530$ ($C_{14}=0$) to $-0.1096$ ($5\text{ GPa}$) in Lebert and from $+0.1891$ ($C_{14}=0$) to $-0.5218$ ($5\text{ GPa}$) in Hauspurg, remaining $\le 0.25\%$ of $\kappa_{\mathrm{HQ}}/T$ at equal viscosity scale. (As demonstrated in `#11561`, the third active $S_6$ invariant $\eta_{E_1E_2}^{(b)}$ turns on for $C_{14}\neq 0$ and can double or triple the high-$T$ multi-component intrinsic sum, while still leaving the low-$T$ equal-scale sum $\le 0.62\%$ of $\kappa_{\mathrm{HQ}}$ at $2\text{--}4.5\text{ K}$; furthermore, Shragai *et al.* Extended Data Fig. 5 notes super-linear frequency growth over $1\text{--}1.7\text{ GHz}$ and Matar, Xu & Kee `2610.17010` note static-birefringence renormalization of inferred $\eta_0$.)
- Crucially, **none of these $B_z\neq 0$ estimates constrain the purely planar ($\mathbf{B}\parallel a, B_z=0$) Hall viscosity tensor**, which has not yet been measured experimentally.

### 3. Exact 15D $S_6$, $D_{3d}$, and $C_{2h}$ Group Theory to All Orders in $\mathbf{B}$

Constructing the Frobenius-orthonormal $15$-dimensional basis of antisymmetric rank-4 Hall viscosity tensors ($\eta_{ijkl} = \eta_{jikl} = \eta_{ijlk} = -\eta_{klij}$) and applying the orthogonal projectors $P_{A_g} = \frac{1}{3}(I + M_{C_{3z}} + M_{C_{3z}}^2)$, $P_{E_g} = I - P_{A_g}$, and $P_{A_{2g}/A_{1g}} = P_{A_g}(I \mp M_{C_{2y}})/2$ (with $x\parallel a$, $y\parallel b$, $z\parallel c$):
- In $S_6$ ($R\bar{3}$): $15 = 5\,A_g \oplus 10\,E_g$. The $5$ $A_g$ invariants are $\eta_{A_1A_2}$, $\eta_{E_1E_1}$, $\eta_{E_2E_2}$ ($\eta_{xzyz}$), and **two** distinct $E_1\otimes E_2$ contractions ($\eta_{E_1E_2}^{(A_{2g})}$ and $\eta_{E_1E_2}^{(A_{1g})}$, matching `#11561`'s 5-invariant $\mathbf{B}\parallel c$ count and refining Shragai *et al.*'s 4-term Methods Eq. 980).
- **Exact $10\,E_g$ linear-in-$\mathbf{B}_{ab}$ zero theorem (new beyond `#11561`):** Because the $C_{3z}$-symmetric elastic tensor obeys $D(R_{C_{3z}}\mathbf{k}) = R_{C_{3z}}D(\mathbf{k})R_{C_{3z}}^T$, summing any $O(\eta^1)$ response over a $C_{3z}$ orbit projects $\eta$ onto $P_{A_g}\eta$, proving that **all 10 linear-in-$\mathbf{B}_{ab}$ ($E_g$) Hall viscosities give strictly zero $O(\eta^1)$ 3D $\kappa_{xy}^{\mathrm{ph}}$** even for trigonal $C_{14}\neq 0$ (verified to $3.03\times 10^{-8}$ in `verify.py`).
- **Cubic planar-field selection rule in $D_{3d}$ / $2'/m'$ vs. $2/m$ (new beyond `#11561`):** Under $D_{3d}$ ($P\bar{3}1m$ / honeycomb layer), $C_{2y}$ ($b$-axis) flips $(B_x,B_y,B_z)\mapsto(-B_x,B_y,-B_z)$, so $B_z$ and the cubic in-plane polynomial $B_a^3 - 3B_aB_b^2$ both transform as $A_{2g}$, coupling to the $3\,A_{2g}$ viscosities $\{\eta_{xzyz}, \eta_{E_1E_1}, \eta_{E_1E_2}^{(A_{2g})}\}$. For pure in-plane $\mathbf{B}\parallel a$ (magnetic point group $2'/m'$, $8$ allowed viscosities), $\eta_{xzyz} \propto B_a^3 \neq 0$ is **symmetry-allowed at $B_z = 0$**, whereas for $\mathbf{B}\parallel b$ (MPG $2/m$, $7$ allowed viscosities), $C_{2y}$ strictly forbids $\eta_{xzyz}$ to all orders in $B_b$ (consistent with Shragai *et al.*'s Extended Data Fig. 3c–d null measurement in the $bc$ plane). Measuring $c$-axis acoustic Faraday rotation with $\mathbf{B}\parallel a$ ($B_z=0$) directly tests this $O(B_a^3)$ channel.

### 4. Closed-Form $O(\eta^1)$ Restoration & Perturbative Two-Error Decomposition of Dhakal *et al.* (`arXiv:2407.00660v5`)

Dhakal *et al.* start from the continuum Lagrangian (`2407.00660v5`, App. B Eq. B1) $\mathcal{L}/V = \frac{\rho}{2}\dot{u}^2 - \frac{1}{2}C_{\alpha\beta\delta\gamma}\epsilon_{\alpha\beta}\epsilon_{\delta\gamma} + \eta_{\alpha\beta\delta\gamma}^H\epsilon_{\alpha\beta}\dot{\epsilon}_{\delta\gamma}$, corresponding to $\eta^{\mathrm{Shragai}} = -2\eta^{H,\mathrm{Dhakal}}$ and $G_{\alpha\delta}(\mathbf{q}) = +\frac{2}{\rho}\eta_{\alpha\beta\delta\gamma}^H q_\beta q_\gamma$ (matching their App. B Eqs. B21–B23). Passing to canonical momentum $\mathbf{p} = \rho\dot{\mathbf{u}} - \frac{\rho}{2}G\mathbf{u}$ gives the exact canonical Hamiltonian
$$\mathcal{H} = \frac{1}{2}\left|\mathbf{p} + \frac{1}{2}G\mathbf{u}\right|^2 + \frac{1}{2}\mathbf{u}^T D\mathbf{u} = \frac{1}{2}\mathbf{p}^2 + \frac{1}{2}\mathbf{u}^T D\mathbf{u} + \frac{1}{4}(\mathbf{p}^T G\mathbf{u} - \mathbf{u}^T G\mathbf{p}) \underbrace{- \frac{1}{8}\mathbf{u}^T G^2\mathbf{u}}_{\text{diamagnetic }\mathbf{A}^2/(2m) = O(\eta^2)}.$$
In addition to the rotating-basis gauge connection omission and linearized Bogoliubov instability ($q_{\mathrm{instab}} = 0.357\text{ rlu}$) noted in `#11561`, we establish two exact analytical and perturbative results for Dhakal *et al.*'s 2D model:
1. **Closed-form $O(\eta^1)$ 2D formula from restoring $W^{-1}(\mathbf{q})\partial_{\mathbf{q}}W(\mathbf{q})$:** Evaluating Eq. (21) in the fixed Cartesian basis (equivalently replacing $\partial_{\mathbf{q}} \to \partial_{\mathbf{q}} + W^{-1}\partial_{\mathbf{q}}W$ for $\hat{e}_{\mathrm{TA}}(\theta) = i(-\sin\theta,\cos\theta,0)$, $\hat{e}_{\mathrm{LA}}(\theta) = i(\cos\theta,\sin\theta,0)$) restores the leading $O(\eta^1)$, $1/|\mathbf{q}|$ Berry curvature generated by $G_{xy}(\mathbf{q}) = \frac{2}{\rho}(\eta_{xxxy}^H q_x^2 + \eta_{xyyy}^H q_y^2)$ with angular averages ($g_{\mathrm{avg}} \equiv (\eta_{xxxy}^H + \eta_{xyyy}^H)/\rho$):
   $$\int_0^{2\pi} \Omega_{\mathbf{q},\mathrm{TA}}^{(1)}\,d\theta = +\frac{2\pi g_{\mathrm{avg}}}{|\mathbf{q}|}\frac{c_{\mathrm{LA}}^2 + 3c_{\mathrm{TA}}^2}{2c_{\mathrm{TA}}(c_{\mathrm{LA}}^2 - c_{\mathrm{TA}}^2)}, \qquad \int_0^{2\pi} \Omega_{\mathbf{q},\mathrm{LA}}^{(1)}\,d\theta = -\frac{2\pi g_{\mathrm{avg}}}{|\mathbf{q}|}\frac{3c_{\mathrm{LA}}^2 + c_{\mathrm{TA}}^2}{2c_{\mathrm{LA}}(c_{\mathrm{LA}}^2 - c_{\mathrm{TA}}^2)}.$$
   Since $\frac{c_{\mathrm{LA}}^2+3c_{\mathrm{TA}}^2}{c_{\mathrm{TA}}^2} - \frac{3c_{\mathrm{LA}}^2+c_{\mathrm{TA}}^2}{c_{\mathrm{LA}}^2} = (c_{\mathrm{LA}}^2 - c_{\mathrm{TA}}^2)(c_{\mathrm{TA}}^{-2}+c_{\mathrm{LA}}^{-2})$, integrating against $\int_0^\infty c_2(u)\,du = 6\zeta(3)$ gives the exact closed-form $O(\eta^1)$ 2D thermal Hall conductivity
   $$\frac{\kappa_{xy}^{\mathrm{ph,2D}(1)}}{T\kappa_Q} = -\frac{9\zeta(3)}{\pi^2}\frac{k_B T}{\hbar}\frac{\eta_{xxxy}^H + \eta_{xyyy}^H}{\rho}\left(\frac{1}{c_{\mathrm{TA}}^2} + \frac{1}{c_{\mathrm{LA}}^2}\right).$$
   For Dhakal *et al.*'s Fig. 8(a) $11\text{ T}$ $\mathbf{B}\parallel a$ values ($\eta_{xzxy}^H = -4.0$, $\eta_{xxxy}^H=+2.2$, $\eta_{xyyy}^H=+2.9$, $\eta_{xxyz}^H=+2.8$, $\eta_{yzyy}^H=+4.8\times 10^{-4}\text{ kg m}^{-1}\text{s}^{-1}$, reading the inverted vertical axis of Fig. 8a), $g_{\mathrm{avg}} > 0$ makes this omitted $O(\eta^1)$ contribution **negative**: $-0.02062\,\kappa_Q$ ($2\text{ K}$), $-0.05155\,\kappa_Q$ ($5\text{ K}$), and $-0.10311\,\kappa_Q$ ($10\text{ K}$).
2. **Strictly perturbative small-$q$ decomposition of Error 1 vs. Error 2:** In App. A Eq. (A12), Dhakal *et al.* explicitly truncated $\mathcal{H}_{\mathrm{eff}}$ to linear order in $\eta$, dropping $-\frac{1}{8}\mathbf{u}^T G^2\mathbf{u}$, yet evaluated an $O(\eta^3)$ Berry curvature (Eq. 23). Evaluating canonical fixed-Cartesian diagonalization without vs. with $-\frac{1}{8}\mathbf{u}^T G^2\mathbf{u}$ at $q = 10^{-3}\text{ rlu} \ll q_{\mathrm{instab}}$ (well inside the stable perturbative regime) proves that Error 1 inflates $\int\Omega_{\mathrm{ZA}}\,d\theta$ by $1.51\times$ ($-8.692\times 10^{-22}$ vs. $-5.744\times 10^{-22}$) and Error 2 inflates it by a further $6.29\times$ (to $-9.128\times 10^{-23}$, matching exact QZS to $<10^{-7}$), a combined **$9.52\times$** overestimate. Full non-perturbative 2D integration over $q\in(0, 0.5\text{ rlu})$ confirms that the exact 2D $\kappa_{xy}^{\mathrm{ph}}/(T\kappa_Q)$ of Dhakal *et al.*'s $11\text{ T}$ model is negative across $1.5\text{--}10\text{ K}$ ($-0.01527, -0.02017, -0.02947, -0.04601, -0.06876, -0.08388$, vs. their broken Eq. 27 $+0.00153, +0.00364, +0.01227, +0.05681, +0.23271, +0.45451$).

### 5. Exact 2D Constriction Transport Bounds (BEM & Inhomogeneous $Q_1$ FEM)

- **Hybrid bulk + chiral-edge superposition (cf. `#11561` Sec. 6.1):** Adding a homogeneous bulk Hall conductivity $\mathbf{j}_{\mathrm{bulk}} = -\kappa_{xx}\nabla T_{\mathrm{bulk}} - \kappa_{xy}^{\mathrm{bulk}}\hat{\mathbf{z}}\times\nabla T_{\mathrm{bulk}}$ preserves $\nabla^2 T_{\mathrm{bulk}} = 0$ and modifies Halász's boundary-element equation (`2505.03879`) to $\kappa_{xx}(\partial\mathbf{T}_{\mathrm{bulk}})_j + \kappa_{xy}^{\mathrm{bulk}}(\mathbf{D}\cdot\mathbf{T}_{\mathrm{bulk}})_j + \kappa_{\mathrm{edge}}(\mathbf{D}\cdot\mathbf{T}_{\mathrm{edge}})_j = p_j$. Linearizing in small Hall angles $\theta_H \sim 10^{-3}$ gives $\Lambda_{AB}(\rho, T) = [\theta(\ell/D, \rho)\kappa_{\mathrm{edge}} + \kappa_{xy}^{\mathrm{bulk}}]/\kappa_{xx}^2 + O(\theta_H^2)$ (verified to $\le 2.2\times 10^{-4}$ in `verify.py`).
- **Exact Kurumaji anisotropy invariance theorem (new beyond `#11561`):** For any homogeneous anisotropic 2D conductivity tensor $\hat{\kappa} = \begin{pmatrix} \kappa_{xx} & \kappa_{xy} \\ -\kappa_{xy} & \kappa_{yy} \end{pmatrix}$ (Kurumaji `2304.00785`), the affine coordinate rescaling $(\tilde{x},\tilde{y}) = (x/\sqrt{\kappa_{xx}}, y/\sqrt{\kappa_{yy}})$ transforms $\nabla\cdot(-\hat{\kappa}\nabla T) = 0$ and the zero-normal-flux boundary condition $\mathbf{n}\cdot\hat{\kappa}\nabla T = 0$ into an isotropic Laplace problem with $\bar{\kappa} = \sqrt{\kappa_{xx}\kappa_{yy}}$ and **unchanged** $\kappa_{xy}$ (because $\kappa_{xy}(\partial_x T\,n_y - \partial_y T\,n_x)\,ds = \kappa_{xy}\,dT$ is a 1-form invariant under all orientation-preserving diffeomorphisms). Hence Halász's bulk geometry invariance holds identically for arbitrary $\kappa_{xx}\neq\kappa_{yy}$, yielding $\Lambda_{AB} = \kappa_{xy}/(\kappa_{xx}\kappa_{yy}+\kappa_{xy}^2)$ independent of $\rho$ (verified via $Q_1$ FEM to $<6\times 10^{-4}$ across $\kappa_{yy}/\kappa_{xx}\in[0.27,2.0]$).
- **Inhomogeneous bulk-phonon loophole bounds ($Q_1$ FEM):** Discretizing $\int_\Omega (\nabla\phi)^T\hat{\kappa}(\mathbf{r})(\nabla T)\,dA = \int_{\partial\Omega_{\mathrm{heat}}} \phi\,q_n\,ds$ on a $120\times 120$ mesh of the four-lobe clover geometry ($\rho=1, 0.117, 0.093, 0.046$) bounds:
  - *Casimir/Knudsen scattering* ($\kappa_{xx}(\mathbf{r}) = \kappa_{xx}^{\mathrm{bulk}}/[1 + \ell_{\mathrm{ph}}/(2w_{\mathrm{wall}}(\mathbf{r}))]$, worst-case constant $\kappa_{xy}$, Bruin *et al.* `2104.12184` $\ell_{\mathrm{ph}}(2\text{ K}, 8\text{ T}) = 10\text{--}15\,\mu\text{m}$): $\le 1.50\text{--}1.66\times$ ($\rho=0.117$) and $\le 1.62\text{--}1.83\times$ ($\rho=0.093$), rising monotonically as $T\to 0$ with no $1.8\text{ K}$ turnover.
  - *Static FIB sidewall damage (new beyond `#11561`):* $w_{\mathrm{FIB}}=10\,\mu\text{m}, r_{\mathrm{dmg}}=0.5$ gives $1.09\times$ ($\rho=0.093$) and $1.61\times$ ($\rho=0.046$), strictly $T$-independent.
  - *Nonlocal Gurzhi viscous corrections (new beyond `#11561`):* $(\ell_H/d)^2 = \frac{\eta_H\ell_{\mathrm{ph}}}{\rho v_s d^2} \le 3.53\times 10^{-8}$ (at $3.0\times 10^{-5}\text{ Pa}\cdot\text{s}, \ell_{\mathrm{ph}}=15\,\mu\text{m}$) to $1.88\times 10^{-6}$ (at Dhakal's max $4.8\times 10^{-4}\text{ Pa}\cdot\text{s}, \ell_{\mathrm{ph}}=50\,\mu\text{m}$).

### 6. Ultraclean Plateau Narrowing (Xing *et al.*) and Departure Mechanisms

For Xing *et al.*'s ultraclean sublimation crystal (`2410.18342`, $T_N = 7.8\text{ K}$, $\mathbf{H}\parallel -a$, $\mathbf{q}\parallel b$, $T=5.0\text{ K}$, plateau breakdown at $\kappa_{xx}\approx 8\text{ W K}^{-1}\text{m}^{-1}$), Bruin *et al.*'s specific heat $C_{\mathrm{ph}}/T^3 = 1.22\text{ mJ mol}^{-1}\text{K}^{-4} = 22.22\text{ J m}^{-3}\text{K}^{-4}$ (`2104.12184` SM p. 20) gives $C_{\mathrm{ph}}(5\text{ K}) = 2777\text{ J m}^{-3}\text{K}^{-1}$ and bulk phonon mean free path $\ell_{\mathrm{ph}} = 3\kappa_{xx}/(C_{\mathrm{ph}}v_s) = 5.08\,\mu\text{m}$ at $v_s=1700\text{ m/s}$ ($3.46\text{--}7.20\,\mu\text{m}$ across $v_s=1200\text{--}2500\text{ m/s}$), ruling out bulk ballistic phonons ($\ell_{\mathrm{ph}}/L \sim 5\times 10^{-3}$). In Ye *et al.* (`1805.10532`, Eq. 16), disorder-mediated edge-phonon thermalization satisfies $\ell_{\mathrm{edge\text{-}ph}} = \kappa_{\mathrm{HQ}}/\lambda \propto v_f(H)^2/(\zeta^2 T^5)$. Because static-disorder-limited $\kappa_{xx} \propto 1/\zeta^2$ in the spin-gapped high-field phase, $\ell_{\mathrm{edge\text{-}ph}} \propto \kappa_{xx} v_f(H)^2/T^5$: cleaner crystals (smaller $\zeta^2$, higher $\kappa_{xx}$) reach $\ell_{\mathrm{edge\text{-}ph}}\sim L$ at lower $H_{Q2}$ (amplified by $v_f(H)$ growing with $H$, as inferred from Imamura *et al.*'s `2305.10619` decreasing Dirac specific-heat coefficient $\alpha(H)\propto v_f(H)^{-2}$). Scaling $\ell(1.8\text{ K}) \approx 0.55\text{ mm}$ from Zhang *et al.* Sample 3's turnover peak ($\ell/D\approx 0.55$) via $\ell\propto T^{-5}$ yields $\ell = 1.37\text{ mm}$ ($1.5\text{ K}$), $0.325\text{ mm}$ ($2.0\text{ K}$), $0.043\text{ mm}$ ($3.0\text{ K}$), and $0.0033\text{ mm}$ ($5.0\text{ K}$).

## Verification

All analytical identities, group-theory decompositions, exact $k$-by-$k$ 3D trigonal $(C_{14}, c_{13})$ Kubo integrals, non-perturbative 2D Dhakal integrals, BEM/FEM constriction PDE solutions, and Xing *et al.* bounds are verified by the self-contained Python 3 script `verify.py` (stdlib + `numpy` + `scipy` only, zero network calls, zero warnings under `python3 -W error -u`, wall time `61.0 s`, exit code `0`).

### Summary Table

| Check / Observable | Target / Benchmark | Numerical (`verify.py`) | Error / Status |
|---|---|---|---|
| Positive Lorentz-force sign ($G_{xy}=+\omega_c$) | $\kappa_{xy}^{\mathrm{tr}} > 0$ | $-\sum c_2\Omega_z = +4.344\times 10^{-3}$ | PASS |
| QZS Eqs. (47)–(48) at generic $\mathbf{k}$ | Exact $g_1, g_2$ | Rel. err $7.12\times 10^{-9}$ (L), $6.69\times 10^{-9}$ ($T_\pm$) | PASS |
| 3D isotropic $\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(2.41)$ (matches `#11561` $\mathcal{R}_{\mathrm{iso}}(1/r)$) | $+0.06811179$ | $+0.06811179$ (brute-force 3D) | $2.13\times 10^{-10}$ |
| Corrected QZS Eq. (49) ($\gamma_1=1, \gamma_2=0.7, r=2.41$) | $-1.0262687297$ | $-1.0262687302$ (printed: $+0.0821$) | $5.12\times 10^{-10}$ |
| Dhakal 11 T ($\mathbf{B}\parallel a$) audit ($q=10^{-3}\text{ rlu}$) | Err 1 $\times$ Err 2 | $1.51\times \times 6.29\times = 9.52\times$ | PASS |
| Dhakal 11 T exact non-pert. 2D $\kappa_{xy}^{\mathrm{ph}}/(T\kappa_Q)$ | $2, 5, 10\text{ K}$ | $-0.02017, -0.04601, -0.08388$ (pub. $+0.00364, +0.05681, +0.45451$) | PASS |
| 15D $S_6/D_{3d}$ viscosity split & $10\,E_g$ zero theorem | $5A_g(3A_{2g}+2A_{1g})+10E_g$ | $C_3$-orbit residual $3.03\times 10^{-8}$ ($C_{14}\neq 0$) | PASS |
| Trigonal 1/12th wedge ($M_x,\mathcal{P},C_{3z}$) & $C_{14}\to -C_{14}$ | Exact $=0$ | $2.73\times 10^{-14}$ / $0.00\times 10^0$ | PASS |
| Analytical satellite cone angle $\theta_{\mathrm{sat}}$ | Lebert ($0.5\text{ GPa}$) / Hauspurg ($0.2\text{ GPa}$) | $2.52^\circ$ vs. $2.52^\circ$ / $7.63^\circ$ vs. $7.75^\circ$ | PASS |
| 3D trigonal benchmark Lebert ($c_{13}=0.25c_{33}$ assumed, $2\text{ K}$) | $C_{14}=0 \to 5\text{ GPa}$ | $\mathcal{F}_{xzyz} = -3.94 \to +1.19$ (fine $+1.1915$, diff $9.8\times 10^{-4}$) | PASS |
| 3D trigonal benchmark Hauspurg ($c_{13}=0.25c_{33}$ assumed, $2\text{ K}$) | $C_{14}=0 \to 1\text{ GPa}$ | $\mathcal{F}_{xzyz} = -1.73 \to +1.49$ (fine $+1.4923$, diff $2.8\times 10^{-4}$) | PASS |
| 2D $(C_{14}, c_{13})$ zero-crossing $C_{14}^{(0)}(c_{13})$ | Lebert ($0\text{--}0.65c_{33}$) / Hauspurg ($0\text{--}0.60c_{33}$) | $5.57\to 1.80\text{ GPa}$ / V-shape $1.79\to 0.31\to 2.52\text{ GPa}$ | PASS |
| $B_z\neq 0$ $\eta_{xzyz}$ magnitude ($2\text{ K}$, trigonal positive) | $\mathbf{B}\parallel c$ ($3.0\times 10^{-5}$) / $55^\circ$ ($1.3\times 10^{-5}$) | $+0.10\text{--}0.20\%\,\kappa_{\mathrm{HQ}}$ / $+0.055\text{--}0.100\%\,\kappa_{\mathrm{HQ}}$ | PASS |
| Kurumaji anisotropy + constriction invariance ($Q_1$ FEM) | $\Lambda_{AB}/\lambda_{yx}^{\mathrm{exact}} = 1$ | $0.9998\text{--}1.0006$ across $\kappa_{yy}/\kappa_{xx}\in[0.27,2.0]$ | PASS |
| Casimir / FIB / Gurzhi bulk-loophole bounds | $\rho=0.117, 0.093, 0.046$ | $\le 1.50\text{--}1.83\times$ / $1.09\text{--}1.61\times$ / $\le 1.88\times 10^{-6}$ | PASS |
| Xing *et al.* bulk phonon $\ell_{\mathrm{ph}}$ ($5\text{ K}, \kappa_{xx}=8$) | $\ell_{\mathrm{ph}} \ll L\sim 1\text{ mm}$ | $5.08\,\mu\text{m}$ ($3.46\text{--}7.20\,\mu\text{m}$) | PASS |

### Verbatim Output of `verify.py`

```text
=======================================================================
VERIFICATION SUITE FOR PC-005235 (alpha-RuCl3 PLANAR THERMAL HALL)
=======================================================================
Fundamental scales:
  rho                 = 3777.23 kg/m^3
  kappa_HQ_2D / T     = 4.732156e-13 W/K^2
  kappa_HQ_3D / T     = 0.8246 mW/(K^2 m) [d=5.7389 A], 0.8273 [d=5.72 A]
  C_ph / T^3          = 22.22 J/(m^3 K^4)  (Bruin SM: 1.22 mJ mol^-1 K^-4)
  Dhakal speeds       = (837.2, 1484.2, 3577.2) m/s, c_LA/c_TA = 2.4103
  Shragai eta_xzyz    = 3.0e-05 Pa s (B||c, 12 T, 2 K); 1.3e-05 Pa s (55 deg from c, 2 K peak)

-----------------------------------------------------------------------
SECTION 1: 3D ISOTROPIC QUANTUM KUBO THEOREM & QZS EQ. (49) CORRECTION
-----------------------------------------------------------------------
  [PASS] Positive Lorentz-force sign check: Om_T=-8.3396e-02, Om_L=+8.3402e-02, -sum(c2*Om)=+4.3443e-03 > 0
  [PASS] QZS Eqs. (47)-(48) verified at generic k: rel_err(L)=7.12e-09, rel_err(T++T-)=6.69e-09
  [PASS] Exact 3D isotropic theorem at r=2.41 (matches #11561 R_iso(1/r) to 2.8e-17):
         F_iso^Berry(2.41) = +0.10029550,  F_iso^mono(2.41) = -0.03218371
         F_iso^tot(2.41)   = +0.06811179  (1/F = 14.68x below Shragai classical)
         Brute-force xzyz  = +0.06811179  (rel_err = 2.13e-10)
         Brute-force E1E1  = +0.13622357  (= 2*F_iso^tot, rel_err = 3.28e-11)
         Brute-force A1A2  = +2.31e-13  (exact 0)
         Bounds (1<=r<inf) : 1/30 = 0.033333 < F_iso^tot(r) <= 7/45 = 0.155556
  [PASS] Qin-Zhou-Shi Eq. (49) correction (g1=1.0, g2=0.7, r=2.41):
         Brute-force QZS   = -1.0262687302
         Corrected Eq.(49) = -1.0262687297  (rel_err = 5.12e-10)
         Printed Eq.(49)   = +0.0820763787  (WRONG SIGN & MAGNITUDE)

-----------------------------------------------------------------------
SECTION 2: TWO-ERROR AUDIT OF DHAKAL ET AL. (2407.00660v5) 11 T MODEL
-----------------------------------------------------------------------
  [PASS] Two-error audit at q = 1e-3 rlu (canonical+diamag == QZS to <1e-7):
         Dhakal published (no W^-1 dW, no A^2): int Om dth = [-8.6919e-22, +8.9282e-22, -4.2007e-23]
         Fix Error 1 only (+W^-1 dW,   no A^2): int Om dth = [-5.7442e-22, +4.3711e-17, -3.7936e-17]
         Exact physical   (+W^-1 dW,   +A^2):   int Om dth = [-9.1281e-23, +4.3710e-17, -3.7936e-17]
         Analytic O(eta^1) TA, LA prediction:              = [      0    , +4.3710e-17, -3.7936e-17]
         ZA O(eta^3) inflation: Error 1 = 1.51x, Error 2 = 6.29x, Combined = 9.52x

  Exact NON-PERTURBATIVE 2D kappa_xy^ph / (T kappa_Q) for Dhakal 11 T (B || a):
    T(K) |   ZA band  |   TA band  |   LA band  | EXACT TOTAL | Analytic O(eta^1) | Dhakal broken O(eta^3)
    1.5  |   +0.00019 |   -0.02417 |   +0.00870 |    -0.01527 |          -0.01547 |     +0.00153
    2.0  |   +0.00045 |   -0.03223 |   +0.01160 |    -0.02017 |          -0.02062 |     +0.00364
    3.0  |   +0.00147 |   -0.04835 |   +0.01740 |    -0.02947 |          -0.03093 |     +0.01227
    5.0  |   +0.00564 |   -0.08065 |   +0.02900 |    -0.04601 |          -0.05155 |     +0.05681
    8.0  |   +0.01404 |   -0.12918 |   +0.04639 |    -0.06876 |          -0.08249 |     +0.23271
   10.0  |   +0.01907 |   -0.16093 |   +0.05798 |    -0.08388 |          -0.10311 |     +0.45451

-----------------------------------------------------------------------
SECTION 3: S_6/D_3d GROUP THEORY & FULL 3D TRIGONAL (C14, c13) KUBO
-----------------------------------------------------------------------
  [PASS] Exact 15D Hall viscosity decomposition: S_6 = 5 A_g + 10 E_g;
         D_3d split of S_6 A_g = 3 A_2g (B_z & B_a^3-3B_aB_b^2) + 2 A_1g (3B_a^2B_b-B_b^3);
         MPG 2'/m' (B||a) allows 8 (incl. eta_xzyz at O(B_a^3)), MPG 2/m (B||b) allows 7 (forbids eta_xzyz).
  [PASS] Trigonal Christoffel & 1/12th wedge symmetries (M_x, P, C_3z): err=2.73e-14; C14->-C14 evenness err=0.00e+00
  [PASS] All 10 linear-in-B_ab (E_g) tensors give ZERO O(eta^1) 3D k_xy (C14!=0): max C3-orbit residual = 3.03e-08
  [PASS] c-axis QBT log slope/decade: numeric = 2.11857 vs exact (-c_2'(1) ln 10) = 2.11993
  [PASS] c-axis Berry flux: hex (C14=0) = +6.26690 (+2pi=+6.28319); trigonal central Dirac (C14!=0) = -3.12743 (-pi=-3.14159)
  [PASS] Satellite cone angle (Lebert_IXS, C14=0.5 GPa, c13=0.25 c33): analytic=2.52 deg vs exact=2.52 deg
  [PASS] Satellite cone angle (Hauspurg_US, C14=0.2 GPa, c13=0.25 c33): analytic=7.63 deg vs exact=7.75 deg

  [PASS] Trigonal benchmark & convergence checks (assumed c13 = 0.25 c33, T = 2 K, B||c eta = 3.0e-5 Pa s):
         Lebert   C14=0 -> -3.9376, C14=5 GPa -> +1.1927 (fine/rcap=0.10: +1.1915, rel_diff=9.77e-04)
         Hauspurg C14=0 -> -1.7316, C14=1 GPa -> +1.4927 (fine/rcap=0.10: +1.4923, rel_diff=2.75e-04)

  2D (C14, c13) trigonal sign map — Lebert_IXS (T=2 K, B||c eta_xzyz=3.0e-5 Pa s):
    c11=76.49, c12=29.27, c66=23.61, c33=19.98, c44=5.44 GPa
    Voigt stability: |C14| < 11.33 GPa, |c13| < 32.51 GPa; multicritical c13* (alpha_eff=0) = 22.29 GPa (1.116 c33)
    c13/c33 (GPa) | alpha_eff/v44 | C14=0.0 | C14=1.0 | C14=2.0 | C14=3.0 | C14=4.0 | C14=5.0 | C14=7.0 | C14^(0) (GPa) | hex ring
    0.00 ( 0.00) |       +4.6741 |   -4.22 |   -4.05 |   -3.27 |   -2.18 |   -1.15 |   -0.34 |   +0.67 |          5.57 |  41.3 deg
    0.15 ( 3.00) |       +4.4112 |   -4.07 |   -3.90 |   -3.10 |   -1.96 |   -0.88 |   +0.09 |   +1.46 |          4.91 |  40.4 deg
    0.25 ( 5.00) |       +4.1729 |   -3.94 |   -3.75 |   -2.93 |   -1.59 |   -0.35 |   +1.19 |   +1.59 |          4.28 |  39.7 deg
    0.40 ( 7.99) |       +3.7207 |   -3.69 |   -3.28 |   -2.30 |   -0.56 |   +1.55 |   +1.90 |   +1.75 |          3.29 |  38.1 deg
    0.50 ( 9.99) |       +3.3561 |   -3.48 |   -2.70 |   -1.51 |   +0.86 |   +2.03 |   +2.09 |   +1.85 |          2.67 |  36.6 deg
    0.65 (12.99) |       +2.7147 |   -3.06 |   -2.13 |   +0.64 |   +2.24 |   +2.39 |   +2.35 |   +2.00 |          1.80 |  33.8 deg

  2D (C14, c13) trigonal sign map — Hauspurg_US (T=2 K, B||c eta_xzyz=3.0e-5 Pa s):
    c11=37.48, c12=-7.87, c66=22.67, c33=31.77, c44=6.88 GPa
    Voigt stability: |C14| < 12.49 GPa, |c13| < 21.69 GPa; multicritical c13* (alpha_eff=0) = 12.31 GPa (0.388 c33)
    c13/c33 (GPa) | alpha_eff/v44 | C14=0.0 | C14=0.2 | C14=0.5 | C14=1.0 | C14=2.0 | C14=5.0 | C14=7.0 | C14^(0) (GPa) | hex ring
    0.00 ( 0.00) |       +0.9371 |   -2.90 |   -2.87 |   -2.65 |   -1.85 |   +0.30 |   +1.89 |   +1.70 |          1.79 |  49.5 deg
    0.15 ( 4.76) |       +0.6793 |   -2.36 |   -2.29 |   -1.74 |   -0.00 |   +2.02 |   +2.27 |   +2.22 |          1.00 |  44.9 deg
    0.25 ( 7.94) |       +0.4339 |   -1.73 |   -1.41 |   +0.07 |   +1.49 |   +2.08 |   +2.57 |   +2.23 |          0.49 |  38.6 deg
    0.35 (11.12) |       +0.1294 |   -0.88 |   -0.26 |   +0.36 |   +0.97 |   +1.70 |   +2.39 |   +2.37 |          0.31 |  23.5 deg
    0.45 (14.29) |       -0.2339 |   -1.92 |   -1.74 |   -1.06 |   -0.09 |   +0.97 |   +2.20 |   +2.24 |          1.06 | none
    0.60 (19.06) |       -0.8893 |   -2.50 |   -2.51 |   -2.31 |   -1.76 |   -0.50 |   +1.37 |   +1.82 |          2.52 | none

  Out-of-plane / tilted-field (B_z != 0) 3D trigonal Kubo estimates (assumed c13 = 0.25 c33):
    Dataset: Lebert_IXS (c13 = 5.00 GPa assumed)
      T= 2.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-3.9376, kxy/T=-0.00250 mW/(K^2 m) (-0.304% k_HQ), C_ph/T^3=20.01
        C14=1.0 GPa: F_xzyz=-3.7542, kxy/T=-0.00240 mW/(K^2 m) (-0.291% k_HQ), C_ph/T^3=20.13
        C14=3.0 GPa: F_xzyz=-1.5855, kxy/T=-0.00106 mW/(K^2 m) (-0.129% k_HQ), C_ph/T^3=21.10
        C14=5.0 GPa: F_xzyz=+1.1927, kxy/T=+0.00089 mW/(K^2 m) (+0.108% k_HQ), C_ph/T^3=23.40
        C14=7.0 GPa: F_xzyz=+1.5934, kxy/T=+0.00142 mW/(K^2 m) (+0.173% k_HQ), C_ph/T^3=28.13
      T= 2.0 K, 55 deg pk (1.3e-5):
        C14=0.0 GPa: F_xzyz=-4.8945, kxy/T=-0.00135 mW/(K^2 m) (-0.164% k_HQ), C_ph/T^3=20.01
        C14=1.0 GPa: F_xzyz=-4.6216, kxy/T=-0.00128 mW/(K^2 m) (-0.155% k_HQ), C_ph/T^3=20.13
        C14=3.0 GPa: F_xzyz=-1.7086, kxy/T=-0.00050 mW/(K^2 m) (-0.060% k_HQ), C_ph/T^3=21.10
        C14=5.0 GPa: F_xzyz=+1.5234, kxy/T=+0.00049 mW/(K^2 m) (+0.060% k_HQ), C_ph/T^3=23.40
        C14=7.0 GPa: F_xzyz=+1.9094, kxy/T=+0.00074 mW/(K^2 m) (+0.090% k_HQ), C_ph/T^3=28.13
      T= 5.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-2.9276, kxy/T=-0.01163 mW/(K^2 m) (-1.411% k_HQ), C_ph/T^3=20.01
        C14=1.0 GPa: F_xzyz=-2.8165, kxy/T=-0.01126 mW/(K^2 m) (-1.365% k_HQ), C_ph/T^3=20.13
        C14=3.0 GPa: F_xzyz=-1.3664, kxy/T=-0.00573 mW/(K^2 m) (-0.694% k_HQ), C_ph/T^3=21.10
        C14=5.0 GPa: F_xzyz=+0.8365, kxy/T=+0.00389 mW/(K^2 m) (+0.471% k_HQ), C_ph/T^3=23.40
        C14=7.0 GPa: F_xzyz=+1.2479, kxy/T=+0.00697 mW/(K^2 m) (+0.845% k_HQ), C_ph/T^3=28.13
      T=10.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-2.2135, kxy/T=-0.03519 mW/(K^2 m) (-4.267% k_HQ), C_ph/T^3=20.01
        C14=1.0 GPa: F_xzyz=-2.1422, kxy/T=-0.03425 mW/(K^2 m) (-4.153% k_HQ), C_ph/T^3=20.13
        C14=3.0 GPa: F_xzyz=-1.1604, kxy/T=-0.01945 mW/(K^2 m) (-2.359% k_HQ), C_ph/T^3=21.10
        C14=5.0 GPa: F_xzyz=+0.5773, kxy/T=+0.01073 mW/(K^2 m) (+1.301% k_HQ), C_ph/T^3=23.40
        C14=7.0 GPa: F_xzyz=+0.9886, kxy/T=+0.02208 mW/(K^2 m) (+2.678% k_HQ), C_ph/T^3=28.13
      E1E1 T= 5.0 K, C14=0.0 GPa (eta=3.0e-5): F_E1E1=+0.1530, kxy/T=+0.00061 mW/(K^2 m) (+0.0737% k_HQ)
      E1E1 T= 5.0 K, C14=5.0 GPa (eta=3.0e-5): F_E1E1=-0.1096, kxy/T=-0.00051 mW/(K^2 m) (-0.0618% k_HQ)
    Dataset: Hauspurg_US (c13 = 7.94 GPa assumed)
      T= 2.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-1.7316, kxy/T=-0.00094 mW/(K^2 m) (-0.114% k_HQ), C_ph/T^3=17.14
        C14=0.5 GPa: F_xzyz=+0.0654, kxy/T=+0.00004 mW/(K^2 m) (+0.004% k_HQ), C_ph/T^3=17.16
        C14=1.0 GPa: F_xzyz=+1.4927, kxy/T=+0.00082 mW/(K^2 m) (+0.099% k_HQ), C_ph/T^3=17.24
        C14=3.0 GPa: F_xzyz=+2.2936, kxy/T=+0.00132 mW/(K^2 m) (+0.160% k_HQ), C_ph/T^3=18.05
        C14=5.0 GPa: F_xzyz=+2.5653, kxy/T=+0.00163 mW/(K^2 m) (+0.197% k_HQ), C_ph/T^3=19.95
      T= 2.0 K, 55 deg pk (1.3e-5):
        C14=0.0 GPa: F_xzyz=-2.4638, kxy/T=-0.00058 mW/(K^2 m) (-0.071% k_HQ), C_ph/T^3=17.14
        C14=0.5 GPa: F_xzyz=+0.1080, kxy/T=+0.00003 mW/(K^2 m) (+0.003% k_HQ), C_ph/T^3=17.16
        C14=1.0 GPa: F_xzyz=+1.8956, kxy/T=+0.00045 mW/(K^2 m) (+0.055% k_HQ), C_ph/T^3=17.24
        C14=3.0 GPa: F_xzyz=+2.7119, kxy/T=+0.00067 mW/(K^2 m) (+0.082% k_HQ), C_ph/T^3=18.05
        C14=5.0 GPa: F_xzyz=+3.0008, kxy/T=+0.00082 mW/(K^2 m) (+0.100% k_HQ), C_ph/T^3=19.95
      T= 5.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-1.0173, kxy/T=-0.00346 mW/(K^2 m) (-0.420% k_HQ), C_ph/T^3=17.14
        C14=0.5 GPa: F_xzyz=+0.0528, kxy/T=+0.00018 mW/(K^2 m) (+0.022% k_HQ), C_ph/T^3=17.16
        C14=1.0 GPa: F_xzyz=+1.0673, kxy/T=+0.00365 mW/(K^2 m) (+0.443% k_HQ), C_ph/T^3=17.24
        C14=3.0 GPa: F_xzyz=+1.8371, kxy/T=+0.00659 mW/(K^2 m) (+0.799% k_HQ), C_ph/T^3=18.05
        C14=5.0 GPa: F_xzyz=+2.0909, kxy/T=+0.00828 mW/(K^2 m) (+1.004% k_HQ), C_ph/T^3=19.95
      T=10.0 K, B||c 12 T (3.0e-5):
        C14=0.0 GPa: F_xzyz=-0.5768, kxy/T=-0.00785 mW/(K^2 m) (-0.952% k_HQ), C_ph/T^3=17.14
        C14=0.5 GPa: F_xzyz=+0.0670, kxy/T=+0.00091 mW/(K^2 m) (+0.111% k_HQ), C_ph/T^3=17.16
        C14=1.0 GPa: F_xzyz=+0.7777, kxy/T=+0.01065 mW/(K^2 m) (+1.291% k_HQ), C_ph/T^3=17.24
        C14=3.0 GPa: F_xzyz=+1.4961, kxy/T=+0.02145 mW/(K^2 m) (+2.602% k_HQ), C_ph/T^3=18.05
        C14=5.0 GPa: F_xzyz=+1.7375, kxy/T=+0.02753 mW/(K^2 m) (+3.338% k_HQ), C_ph/T^3=19.95
      E1E1 T= 5.0 K, C14=0.0 GPa (eta=3.0e-5): F_E1E1=+0.1891, kxy/T=+0.00064 mW/(K^2 m) (+0.0780% k_HQ)
      E1E1 T= 5.0 K, C14=5.0 GPa (eta=3.0e-5): F_E1E1=-0.5218, kxy/T=-0.00207 mW/(K^2 m) (-0.2506% k_HQ)

-----------------------------------------------------------------------
SECTION 4: 2D CONSTRICTION TRANSPORT — BEM & BULK-LOOPHOLE FEM BOUNDS
-----------------------------------------------------------------------
  4a. Halasz 2D BEM chiral-edge enhancement theta(ell/D, rho):
      ell/D=0.05: rho=1.000 ->  0.839, rho=0.117 ->  2.033, rho=0.093 ->  2.398 (  2.9x), rho=0.046 ->  4.629
      ell/D=0.20: rho=1.000 ->  0.752, rho=0.117 ->  4.045, rho=0.093 ->  4.830 (  6.4x), rho=0.046 ->  8.879
      ell/D=0.50: rho=1.000 ->  0.506, rho=0.117 ->  5.608, rho=0.093 ->  6.683 ( 13.2x), rho=0.046 -> 11.841
      ell/D=1.00: rho=1.000 ->  0.236, rho=0.117 ->  5.121, rho=0.093 ->  6.145 ( 26.1x), rho=0.046 -> 10.901
      ell/D=2.00: rho=1.000 ->  0.075, rho=0.117 ->  2.774, rho=0.093 ->  3.366 ( 44.8x), rho=0.046 ->  6.080
  [PASS] Hybrid superposition (rho=1.000, ell/D=0.20): rel_err = 2.16e-04 (O(theta_H^2))
  [PASS] Hybrid superposition (rho=0.093, ell/D=0.20): rel_err = 1.51e-05 (O(theta_H^2))
  [PASS] Hybrid superposition (rho=0.093, ell/D=1.00): rel_err = 1.80e-04 (O(theta_H^2))

  4b. Exact Kurumaji Anisotropy + Constriction Invariance Theorem (point contacts, 3:1 bar):
      [PASS] (kxx=1.0, kyy=1.0): rho=1.0 -> 0.999881, rho=0.25 -> 1.000151
      [PASS] (kxx=1.0, kyy=0.5): rho=1.0 -> 0.999839, rho=0.25 -> 1.000317
      [PASS] (kxx=1.0, kyy=2.0): rho=1.0 -> 0.999931, rho=0.25 -> 1.000060
      [PASS] (kxx=1.5, kyy=0.4): rho=1.0 -> 0.999826, rho=0.25 -> 1.000551

  4c. Casimir / Knudsen Boundary-Scattering Upper Bound (worst-case k_xy = const, D = 1.0 mm):
      ell_ph=10.0 um: Enh(rho=0.117)=1.504x, Enh(rho=0.093)=1.621x, Enh(rho=0.046)=2.240x
      ell_ph=15.0 um: Enh(rho=0.117)=1.657x, Enh(rho=0.093)=1.834x, Enh(rho=0.046)=2.810x
      ell_ph=50.0 um: Enh(rho=0.117)=2.667x, Enh(rho=0.093)=3.306x, Enh(rho=0.046)=7.409x

  4d. Static FIB sidewall damage layer (T-independent boost):
      w_FIB=10.0 um, r_dmg=0.5: Enh(rho=0.093)=1.091x, Enh(rho=0.046)=1.608x
      w_FIB=10.0 um, r_dmg=0.2: Enh(rho=0.093)=1.138x, Enh(rho=0.046)=2.616x
      w_FIB=20.0 um, r_dmg=0.5: Enh(rho=0.093)=1.666x, Enh(rho=0.046)=4.100x

  4e. Gurzhi Hall viscous length bound:
      Shragai scale (3.0e-5 Pa s, l_ph=15 um): ell_H = 9.39 nm, (ell_H/50 um)^2 = 3.53e-08
      Dhakal max    (4.8e-4 Pa s, l_ph=50 um): ell_H = 68.60 nm, (ell_H/50 um)^2 = 1.88e-06

-----------------------------------------------------------------------
SECTION 5: XING ET AL. (2410.18342) AUDIT & PLATEAU DEPARTURES
-----------------------------------------------------------------------
  [PASS] Xing et al. (T=5.0 K, kxx=8 W/(K m)):
         ell_ph = 5.08 um (v=1700 m/s), 3.46 um (v=2500), 7.20 um (v=1200) << L ~ 1000 um
         Refutes bulk ballistic-phonon breakdown; matches Ye et al. ell_edge-ph ~ kappa_xx * v_f(H)^2 / T^5.
  Ye-Halasz ell(T) = ell(1.8 K)*(1.8/T)^5 from Sample 3 (rho=0.117, D=1 mm, peak at 1.8 K):
         T=1.5 K => ell = 1.3686 mm
         T=1.8 K => ell = 0.5500 mm
         T=2.0 K => ell = 0.3248 mm
         T=3.0 K => ell = 0.0428 mm
         T=5.0 K => ell = 0.0033 mm

  Summary (out-of-plane / tilted B_z != 0 only): Classical Shragai vs Exact 3D Isotropic Kubo (Bruin C_ph/T^3 = 22.22):
    B||c 12 T (3.0e-5 Pa s):
      T= 2.0 K: classical = 0.00071 mW/(K^2 m) (0.086% k_HQ), exact iso = 0.00005 mW/(K^2 m) (0.0058% k_HQ)
      T= 5.0 K: classical = 0.00441 mW/(K^2 m) (0.535% k_HQ), exact iso = 0.00030 mW/(K^2 m) (0.0364% k_HQ)
      T=10.0 K: classical = 0.01764 mW/(K^2 m) (2.140% k_HQ), exact iso = 0.00120 mW/(K^2 m) (0.1457% k_HQ)
    55 deg peak (1.3e-5 Pa s):
      T= 2.0 K: classical = 0.00031 mW/(K^2 m) (0.037% k_HQ), exact iso = 0.00002 mW/(K^2 m) (0.0025% k_HQ)
      T= 5.0 K: classical = 0.00191 mW/(K^2 m) (0.232% k_HQ), exact iso = 0.00013 mW/(K^2 m) (0.0158% k_HQ)
      T=10.0 K: classical = 0.00765 mW/(K^2 m) (0.927% k_HQ), exact iso = 0.00052 mW/(K^2 m) (0.0632% k_HQ)

=======================================================================
ALL VERIFICATION ASSERTIONS PASSED in 61.0 s (exit code 0).
=======================================================================
```

## Sources

All sources listed below were directly downloaded and inspected in full (LaTeX e-print source, PDF, or GitHub issue & pinned materials):
1. A. Shragai, E. Horsley, S. Kim, Y.-J. Kim, and B. J. Ramshaw, *Phonon Hall viscosity and the intrinsic thermal Hall effect of $\alpha$-RuCl$_3$*, *Nature* **652**, 1166–1172 (2026), DOI `10.1038/s41586-026-10420-y`, https://arxiv.org/abs/2510.06443 (and *Nature* Author Correction, Dec 16, 2026, DOI `10.1038/s41586-026-11526-z`).
2. H. Zhang, G. B. Halász, S. Ghosh, S. Jesse, T. Z. Ward, D. A. Tennant, M. McGuire, and J. Yan, *Evidence of chiral fermion edge modes through geometric engineering of thermal Hall in $\alpha$-RuCl$_3$*, *Phys. Rev. Lett.* **136**, 226301 (2026), https://arxiv.org/abs/2505.05417.
3. G. B. Halász, *Geometry dependence of the thermal Hall effect in chiral spin liquids* (2025), https://arxiv.org/abs/2505.03879.
4. R. Dhakal, D. A. S. Kaib, K. Choi, S. Biswas, R. Valentí, and S. M. Winter, *Theory of intrinsic phonon thermal Hall effect in $\alpha$-RuCl$_3$* (v5, Dec 18, 2026), https://arxiv.org/abs/2407.00660.
5. L. Chen *et al.*, *Planar thermal Hall effect from phonons in cuprates*, *Phys. Rev. X* **14**, 041011 (2024), https://arxiv.org/abs/2310.07696.
6. T. Qin, J. Zhou, and J. Shi, *Berry curvature and phonon Hall effect*, *Phys. Rev. B* **86**, 104305 (2012), https://arxiv.org/abs/1111.1322.
7. A. Matar, H. Xu, and H.-Y. Kee, *Microscopic connection between phonon Hall viscosity and acoustic Faraday effect in spin-orbit-coupled magnets* (2026), https://arxiv.org/abs/2610.17010.
8. M. Ye, G. B. Halász, L. Savary, and L. Balents, *Quantization of the thermal Hall conductivity at small Hall angles*, *Phys. Rev. Lett.* **121**, 147201 (2018), https://arxiv.org/abs/1805.10532.
9. Y. Vinkler-Aviv and A. Rosch, *Approximately quantized thermal Hall effect of chiral liquids coupled to phonons*, *Phys. Rev. X* **8**, 031032 (2018), https://arxiv.org/abs/1805.11587.
10. B. W. Lebert *et al.*, *Acoustic phonon dispersion of $\alpha$-RuCl$_3$*, *Phys. Rev. B* **106**, L041102 (2022), https://arxiv.org/abs/2201.09959.
11. A. Hauspurg *et al.*, *Fractionalized excitations probed by ultrasound*, *Phys. Rev. B* **109**, 144415 (2024), https://arxiv.org/abs/2303.09288.
12. Y. Kasahara *et al.*, *Majorana quantization and half-integer thermal quantum Hall effect in a Kitaev spin liquid*, *Nature* **559**, 227–231 (2018), https://arxiv.org/abs/1805.05022.
13. T. Yokoi *et al.*, *Half-integer quantized anomalous thermal Hall effect in the Kitaev material candidate $\alpha$-RuCl$_3$*, *Science* **373**, 568–572 (2021), https://arxiv.org/abs/2001.01899.
14. J. A. N. Bruin *et al.*, *Robustness of the thermal Hall effect close to half-quantization in a field-induced spin liquid state*, *Nature Physics* **18**, 401–405 (2022), https://arxiv.org/abs/2104.12184.
15. É. Lefrançois *et al.*, *Evidence of a phonon Hall effect in the Kitaev spin liquid candidate $\alpha$-RuCl$_3$*, *Phys. Rev. X* **12**, 021025 (2022), https://arxiv.org/abs/2111.05493.
16. P. Czajka *et al.*, *The planar thermal Hall conductivity in the Kitaev magnet $\alpha$-RuCl$_3$*, *Nature Materials* **22**, 36–41 (2023), https://arxiv.org/abs/2201.07873.
17. K. Imamura *et al.*, *Majorana-fermion origin of the planar thermal Hall effect in the Kitaev magnet $\alpha$-RuCl$_3$*, *Science Advances* **10**, eadk3539 (2024), https://arxiv.org/abs/2305.10619.
18. Y. Xing *et al.*, *Half-integer quantized thermal Hall conductivity in ultraclean $\alpha$-RuCl$_3$*, *npj Quantum Materials* **10**, 33 (2025), https://arxiv.org/abs/2410.18342.
19. T. Kurumaji, *Symmetry-based requirement for the measurement of electrical and thermal Hall conductivity under an in-plane magnetic field*, *Phys. Rev. Research* **5**, 023138 (2023), https://arxiv.org/abs/2304.00785.
20. OpenRSI Physics Commons Issue `#11561` (`[PC-455]`, submitted 2026-12-28, revised 2026-12-29), https://github.com/OpenRSI-Foundation/physics-commons/issues/11561 (pinned materials: `TianyuCodings/physics-commons-solutions@b59bdc949818dd6220e33925561f7d1ec94caeb3/PC-000455`).
21. OpenRSI Physics Commons Issue `#11948` (`[PC-5235]`, prior version of this submission), https://github.com/OpenRSI-Foundation/physics-commons/issues/11948.

## Comparison with known results

1. **Versus earlier Physics Commons Issue `#11561` (`[PC-455]`):**
   - Our earlier submission on the closely related problem PC-455 (Issue `#11561`) **already established**: (i) the exact closed-form 3D isotropic Kubo ratio $\mathcal{R}_{\mathrm{iso}}(v_T/v_L)$ (identical to $\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(c_L/c_T)$ here with inverted velocity ratio $v_T/v_L = 1/r$, including the $1:2$ $\eta_{xzyz}:\eta_{E_1E_1}$ ratio and the spin-1 helicity-monopole splitting); (ii) the algebraic energy-magnetization-current ($\nabla\times\mathbf{M}_E$) cancellation argument for Shragai *et al.*'s single-$u_z$ Poynting derivation; (iii) the 5-invariant $S_6$ ($\mathbf{B}\parallel c$) classification and the $C_{14}$-driven sign reversal of $\kappa_{xy}^{(E_2E_2)}$ via acoustic Weyl-pair annihilation (for a single hybrid elastic set at $C_{13}=10\text{ GPa}$, together with Kubo–Bastin damping and direct 3D BZ multi-component estimates at $2\text{--}30\text{ K}$); (iv) the identification of the rotating-basis gauge connection omission and diamagnetic-term omission (via dynamical instability at $q_{\mathrm{instab}}=0.357\text{ rlu}$) in Dhakal *et al.* (`2407.00660v5`) with corrected 2D/3D numerical integrals; and (v) coexisting bulk + chiral-edge BEM linear additivity and isotropic 2D P1 FEM Knudsen boundary-scattering bounds. We retract our previous statement in `#11948` claiming all theorems and bounds here were new.
   - **What THIS submission (PC-5235 / `#11948`) specifically adds beyond `#11561`:**
     1. **Correction of Qin–Zhou–Shi (*PRB* **86**, 104305, 2012, Eq. 49):** Identifying and proving the exact algebraic fix $(r^4+r^3+4r^2+r+1)/[r^3(r+1)]$ replacing their printed $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ (verified to $5.12\times 10^{-10}$).
     2. **Full 2D $(C_{14}, c_{13})$ trigonal phase/sign-reversal map across BOTH Lebert IXS and Hauspurg ultrasound velocity sets:** Deriving the analytical satellite-cone angle $\tan\theta_{\mathrm{sat}} = 4|C_{14}|/|c_{11}-c_{66}-(c_{13}+c_{44})^2/(c_{33}-c_{44})|$, identifying the multicritical nodal-ring collapse $c_{13}^* = \sqrt{(c_{11}-c_{66})(c_{33}-c_{44})}-c_{44}$ ($12.31\text{ GPa}$ in Hauspurg), and mapping the monotonic (Lebert: $5.57\to 1.80\text{ GPa}$) vs. V-shaped (Hauspurg: $1.79\to 0.31\to 2.52\text{ GPa}$) sign-reversal curve $C_{14}^{(0)}(c_{13})$ (including sign reversal even when no nodal ring exists for $c_{13}>c_{13}^*$).
     3. **Complete 15D all-orders $\mathbf{B}$-field group theory ($S_6: 15 = 5A_g \oplus 10E_g$):** Proving the $10\,E_g$ linear-in-$\mathbf{B}_{ab}$ zero theorem at $O(\eta^1)$ even for $C_{14}\neq 0$, and deriving the $D_{3d}$ cubic planar-field $O(B_a^3)$ selection rule showing $\eta_{xzyz}(\mathbf{B}\parallel a)\neq 0$ is symmetry-allowed at $B_z=0$ in MPG $2'/m'$ (unlike $\mathbf{B}\parallel b$ in $2/m$), yielding a direct zero-$B_z$ acoustic Faraday experimental test.
     4. **Closed-form analytical $O(\eta^1)$ 2D formula and strictly perturbative ($q = 10^{-3}\text{ rlu} \ll q_{\mathrm{instab}}$) Error 1 ($1.51\times$) vs. Error 2 ($6.29\times$, combined $9.52\times$) ZA decomposition for Dhakal *et al.*'s model:** Calibrated directly to Dhakal *et al.*'s digitized Fig. 8(a) $11\text{ T}$ values (reproducing their Fig. 4a $+0.44\text{--}0.45\,\kappa_Q$ peak).
     5. **Exact Kurumaji in-plane conductivity anisotropy ($\kappa_{xx}\neq\kappa_{yy}$) constriction-invariance theorem**, plus **static FIB sidewall-damage FEM bounds** ($1.09\text{--}1.61\times$) and **Gurzhi nonlocal Hall-viscous length bounds** ($(\ell_H/d)^2 \le 1.88\times 10^{-6}$).
     6. **Quantitative resolution of Xing *et al.*'s (`2410.18342`) ultraclean-crystal plateau narrowing:** Demonstrating $\ell_{\mathrm{ph}} = 5.08\,\mu\text{m} \ll L\sim 1\text{ mm}$ at $5\text{ K}, \kappa_{xx}=8\text{ W K}^{-1}\text{m}^{-1}$, refuting bulk ballistic-phonon breakdown in favor of Ye *et al.*'s disorder-mediated edge-phonon decoupling $\ell_{\mathrm{edge\text{-}ph}} \propto \kappa_{xx} v_f(H)^2/T^5$.
2. **Versus Shragai *et al.* (*Nature* 2026, `2510.06443`; Dec 16, 2026 Author Correction `10.1038/s41586-026-11526-z`):**
   - Shragai *et al.* measured $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$ ($\mathbf{B}\parallel c, 12\text{ T}, 2\text{ K}$) and $\approx 1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$ ($55^\circ$ from $c$ toward $b$, $2\text{ K}$ peak above $B_c=8.5\text{ T}$), estimated $\kappa_{xy} = +(\eta_{xzyz}/\rho)C$ via a classical single-mode Poynting derivation (softening *"is sufficient"* to *"could be sufficient"* in their Dec 16, 2026 Author Correction), listed $4$ $B_z$-allowed viscosities in $S_6$ (Eq. 980), and noted that probing $\eta_{xzyz}$ linearly requires $B_z\neq 0$.
   - In the out-of-plane / tilted-field ($B_z \neq 0$) geometries they probed, our full 3D trigonal calculation confirms that realistic trigonal $|C_{14}| > C_{14}^{(0)}(c_{13})$ restores the **positive** sign of $\kappa_{xy}^{\mathrm{ph,3D}}(\eta_{xzyz})$ (with $\mathcal{F}_{xzyz} \sim +1.19\text{--}2.57$ at $2\text{ K}$ for $c_{13}=0.25\,c_{33}$), whereas the $\eta_{xzyz}$ contribution at their measured scale stays $\le 0.20\%$ of $\kappa_{\mathrm{HQ}}/T$ at $2\text{ K}$ ($\le 0.10\%$ at the $55^\circ$ peak; $\le 1.00\%$ at $5\text{ K}$). We also show $S_6$ allows $5$ (not $4$) $A_g$ viscosities (as in `#11561`) and that cubic $B_a^3 - 3B_aB_b^2 \in A_{2g}$ allows $\eta_{xzyz}(\mathbf{B}\parallel a)\neq 0$ at $B_z=0$ — while explicitly acknowledging that Shragai *et al.*'s $B_z\neq 0$ measurement does not constrain the purely planar $\mathbf{B}\parallel a$ viscosity tensor.
3. **Versus Qin, Zhou, & Shi (*PRB* 2012, `1111.1322`):**
   - We verify Eqs. (47)–(48) to $<10^{-8}$ and correct their printed Eq. (49) rational factor from $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ to $(r^4+r^3+4r^2+r+1)/[r^3(r+1)]$ (verified to $5.12\times 10^{-10}$).
4. **Versus Dhakal *et al.* (`2407.00660v5`):**
   - Extending `#11561`'s audit, we supply the closed-form $O(\eta^1)$ 2D formula and the strictly perturbative ($q=10^{-3}\text{ rlu}$) $1.51\times \times 6.29\times = 9.52\times$ Error 1 / Error 2 separation showing that fixing both errors reverses Dhakal *et al.*'s 2D $11\text{ T}$ $\mathbf{B}\parallel a$ response from $+0.0036\text{--}+0.4545\,\kappa_Q$ to $-0.0202\text{--}-0.0839\,\kappa_Q$ over $2\text{--}10\text{ K}$.
5. **Versus Zhang & Halász (*PRL* 2026, `2505.05417`; `2505.03879`) and Xing *et al.* (`2410.18342`):**
   - Beyond `#11561`'s isotropic BEM/Knudsen audit, we prove exact Kurumaji $\kappa_{xx}\neq\kappa_{yy}$ bulk geometry invariance, bound static FIB sidewall damage ($\le 1.09\text{--}1.61\times$, $T$-independent) and Gurzhi viscous corrections ($\le 1.88\times 10^{-6}$), and replace Xing *et al.*'s bulk ballistic-phonon hypothesis ($\ell_{\mathrm{ph}} = 5.08\,\mu\text{m} \ll L$) with Ye *et al.*'s disorder-mediated edge-phonon decoupling scaling $\ell_{\mathrm{edge\text{-}ph}} \propto \kappa_{xx} v_f(H)^2/T^5$.
