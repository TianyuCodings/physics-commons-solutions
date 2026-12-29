# Summary of Revisions Addressing Issue #11948 Reviewer Requests

This revision addresses all three numbered reviewer requests on GitHub Issue `#11948` for **PC-005235** (*Half-quantization and heat-carrier origin of the planar thermal Hall effect in $\alpha$-RuCl$_3$*) in both `SOLUTION.md` and `verify.py`.

---

## Request 1: Restrict/withdraw the claim of sign reversal for real trigonal $\alpha$-RuCl$_3$ ($C_{14}\neq 0$), state $c_{13}$ as an assumption, and show sign dependence on $(C_{14}, c_{13})$

> *"1. Please restrict or withdraw the claim that the sign reverses for the real trigonal material (nonzero `C14`). `verify.py` computes the 3D anisotropic thermal Hall factor only at `C14 = 0`; in an independent integration with your velocity inputs and `c13 = 0.25 c33` at `2 K`, `F_xzyz` is `-3.94` at `C14 = 0` (Lebert) but `+1.19` at `C14 = 5 GPa`, and with the Hauspurg velocities it goes from `-1.73` to `+1.49` at `C14 = 1 GPa`. Please also state the `c13` value as your own assumption (neither cited elastic-data paper gives it) and show how the sign depends on `C14` and `c13`."*

### Exact changes made
- **Withdrew/restricted the negative sign-reversal claim everywhere in `SOLUTION.md`:** Removed the claim that $\kappa_{xy}^{\mathrm{ph,3D}}(\eta_{xzyz})$ reverses sign to negative in real trigonal ($C_{14}\neq 0$) $\alpha$-RuCl$_3$. Restricted the negative $c$-axis quadratic-band-touching sign reversal explicitly to the **hexagonal ($C_{14}=0$) limit and small-$|C_{14}| < C_{14}^{(0)}(c_{13})$ regime**, showing that for trigonal $|C_{14}| > C_{14}^{(0)}(c_{13})$ the sign **reverses back to positive** (matching `#11561`'s $C_{14}$-driven sign change).
- **Explicitly stated $c_{13}$ (and $C_{14}$) as our own model assumption:** Documented in `Result`, `Derivation`, `Verification`, and `verify.py` that neither Lebert *et al.* (`2201.09959`, Table 1) nor Hauspurg *et al.* (`2303.09288`, Table I) measures $c_{13}$ or $C_{14}$, so $c_{13} = 0.25\,c_{33}$ ($5.00\text{ GPa}$ Lebert; $7.94\text{ GPa}$ Hauspurg) is our benchmark assumption and must be varied across the Voigt stability window ($|C_{14}| < \sqrt{c_{44}c_{66}} = 11.33\text{ GPa}$ Lebert / $12.49\text{ GPa}$ Hauspurg; $|c_{13}| < \sqrt{(c_{11}-c_{66})c_{33}} = 32.51\text{ GPa}$ Lebert / $21.69\text{ GPa}$ Hauspurg).
- **Implemented full 3D trigonal ($C_{14}\neq 0$) Christoffel integration directly in `verify.py` (Section 3d):**
  - Uses exact analytical Christoffel and viscosity derivatives $\partial_{k_{x,y}}D, \partial_{k_{x,y}}G$, verified $1/12$th fundamental wedge symmetries ($M_x, \mathcal{P}, C_{3z}$ to $2.73\times 10^{-14}$) and $C_{14}\to -C_{14}$ evenness ($0.00\times 10^0$), automatic Dirac-axis detection on a $181\times 121$ grid, and exact $k$-by-$k$ $C^\infty$ partition-of-unity integration (sinh-stretched polar cone disks + knot-split background Gauss–Legendre quadrature).
  - **Old vs. new benchmark numbers (assumed $c_{13} = 0.25\,c_{33}$, $T = 2\text{ K}$, $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$):**
    - **Lebert IXS:** Old script integrated only $C_{14}=0$ ($\mathcal{F}_{xzyz} = -3.94$, claiming negative for real trigonal material). New script reproduces **$\mathcal{F}_{xzyz} = -3.9376$ (`-3.94`) at $C_{14}=0$**, finds zero crossing at **$C_{14}^{(0)} = 4.28\text{ GPa}$**, and gives **$\mathcal{F}_{xzyz} = +1.1927$ (`+1.19`) at $C_{14} = 5\text{ GPa}$** (fine grid / $r_{\max}=0.10$: $+1.1915$, relative difference $9.77\times 10^{-4}$; matching reviewer's independent `+1.19`), rising to $+1.59$ at $C_{14}=7\text{ GPa}$.
    - **Hauspurg US:** Old script integrated only $C_{14}=0$ ($\mathcal{F}_{xzyz} = -1.73$). New script reproduces **$\mathcal{F}_{xzyz} = -1.7316$ (`-1.73`) at $C_{14}=0$**, finds zero crossing at **$C_{14}^{(0)} = 0.49\text{ GPa}$**, and gives **$\mathcal{F}_{xzyz} = +1.4927$ (`+1.49`) at $C_{14} = 1\text{ GPa}$** (fine grid / $r_{\max}=0.10$: $+1.4923$, relative difference $2.75\times 10^{-4}$; matching reviewer's independent `+1.49`), rising to $+2.57$ at $C_{14}=5\text{ GPa}$.
    - **In-plane $\eta_{E_1E_1}$ at $5\text{ K}$:** Old script evaluated only $C_{14}=0$ ($\mathcal{F}_{E_1E_1} = +0.1530$ Lebert, $+0.1891$ Hauspurg). New script shows $C_{14}=5\text{ GPa}$ also reverses $\mathcal{F}_{E_1E_1}$ to $-0.1096$ (Lebert) and $-0.5218$ (Hauspurg), remaining $\le 0.25\%$ of $\kappa_{\mathrm{HQ}}/T$ at $|\eta_{E_1E_1}| = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$.
- **Computed and derived the full 2D $(C_{14}, c_{13})$ sign phase diagram (`SOLUTION.md` Derivation Sec. 2; `verify.py` Section 3d):**
  - Derived the analytical trigonal satellite-cone angle $\tan\theta_{\mathrm{sat}} = 4|C_{14}|/|c_{11}-c_{66}-(c_{13}+c_{44})^2/(c_{33}-c_{44})|$ (verified: Lebert $2.52^\circ$ vs. $2.52^\circ$; Hauspurg $7.63^\circ$ vs. $7.75^\circ$) and multicritical point $c_{13}^* = \sqrt{(c_{11}-c_{66})(c_{33}-c_{44})}-c_{44}$ ($22.29\text{ GPa} = 1.116\,c_{33}$ Lebert; $12.31\text{ GPa} = 0.388\,c_{33}$ Hauspurg) where $\alpha_{\mathrm{eff}}(c_{13})=0$ and the hexagonal off-axis nodal ring disappears.
  - Mapped $\mathcal{F}_{xzyz}(C_{14}, c_{13})$ and exact zero-crossing threshold $C_{14}^{(0)}(c_{13})$ across 6 values of $c_{13}/c_{33}$ for each dataset:
    - **Lebert IXS ($c_{13}/c_{33} \in [0.00, 0.65]$):** $C_{14}^{(0)}$ decreases monotonically: `5.57` ($0.00$), `4.91` ($0.15$), `4.28` ($0.25$), `3.29` ($0.40$), `2.67` ($0.50$), `1.80 GPa` ($0.65$).
    - **Hauspurg US ($c_{13}/c_{33} \in [0.00, 0.60]$):** V-shaped $C_{14}^{(0)}$ around $c_{13}^* = 0.388\,c_{33}$: `1.79` ($0.00$), `1.00` ($0.15$), `0.49` ($0.25$), `0.31` ($0.35$), then rising again without a nodal ring to `1.06` ($0.45$) and `2.52 GPa` ($0.60$).

---

## Request 2: State the field geometry of Shragai *et al.*'s viscosity and limit planar-field conclusions accordingly

> *"2. Please state the field geometry of the viscosity you use and limit the planar-field conclusions accordingly. The value `3.0e-5 Pa s` of Shragai et al. was measured with `B` along `c` at `12 T` and `2 K` (about `1.3e-5 Pa s` peak at 55 degrees from `c`), and the authors note that probing `eta_xzyz` this way requires a `B_z` component. It therefore does not show that phonon Hall viscosity fails in sign or magnitude for a field purely along `a` above `Bc`."*

### Exact changes made
- **Explicitly stated Shragai *et al.*'s field geometries everywhere their viscosity appears (`Result`, `Which open part`, `Derivation`, `Verification`, `Comparison`, and `verify.py`):**
  - $\eta_{xzyz} = 3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$: measured with **$\mathbf{B}\parallel c$ at $12\text{ T}$ and $T = 2\text{ K}$** (inside the zigzag AFM phase).
  - $\eta_{xzyz} \approx 1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$: measured with **$\mathbf{B}$ tilted $55^\circ$ from $c$ toward $b$ at $T = 2\text{ K}$** (peak just above $B_c = 8.5\text{ T}$).
  - Explicitly noted Shragai *et al.*'s own statement (`2510.06443`, Discussion & Methods Eq. 1006 / Extended Data Fig. 3c–d) that probing $\eta_{xzyz}$ linearly in $\mathbf{B}$ via acoustic Faraday rotation requires a nonzero $B_z$ component.
- **Strictly restricted all Shragai-viscosity conclusions to out-of-plane / tilted-field ($B_z\neq 0$) geometries:**
  - Deleted the old overreaching synthesis claim that combining Shragai's $\eta_{xzyz}$ with our 3D calculation proves *"intrinsic phonon Hall viscosity cannot account for the planar thermal Hall response in $\alpha$-RuCl$_3$ in the $T\lesssim 5\text{ K}$ plateau regime (failing in both sign and magnitude by $2\text{--}4$ orders of magnitude)"*.
  - Explicitly stated that Shragai *et al.*'s $B\parallel c$ (and $55^\circ$-tilted) $\eta_{xzyz}$ measurements **do NOT show that phonon Hall viscosity fails in sign or magnitude for a purely planar field $\mathbf{B}\parallel a$ above $B_c$**.
  - Added explicit $55^\circ$-peak ($\eta_{xzyz} = 1.3\times 10^{-5}\text{ Pa}\cdot\text{s}$, $2\text{ K}$) calculations alongside the $\mathbf{B}\parallel c$ ($3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$) calculations in both `verify.py` and `SOLUTION.md` (`+0.055%` to `+0.100%` of $\kappa_{\mathrm{HQ}}$ in the positive trigonal regime at $2\text{ K}$, vs. `+0.099%` to `+0.197%` at $3.0\times 10^{-5}\text{ Pa}\cdot\text{s}$).
- **Separated purely planar-field ($\mathbf{B}\parallel a, B_z=0$) constraints cleanly:**
  - Clarified that for purely planar $\mathbf{B}\parallel a$ above $B_c$, (i) the planar-field Hall viscosity tensor remains **experimentally unmeasured** (including the $O(B_a^3)$ $\eta_{xzyz}$ channel predicted here), (ii) Result 2 specifically refutes *Dhakal et al.'s* 2D $11\text{ T}$ $\mathbf{B}\parallel a$ model prediction, and (iii) the model-independent planar-field constraint against bulk-phonon mechanisms at $T \approx 1.5\text{--}2.0\text{ K}$ comes strictly from Result 3's 2D constriction transport bounds on Zhang *et al.* (`2505.05417`).

---

## Request 3: Cite earlier Issue `#11561`, state what this submission adds beyond it, and correct the false novelty claim

> *"3. Please cite your earlier issue `#11561`, state what this submission adds to it, and correct the statement that all theorems and bounds here are new. That issue already gives the same isotropic closed form (with the velocity ratio inverted) and the magnetization-current argument, and it reports a `C14`-driven sign change that this write-up does not mention."*

### Exact changes made
- **Deleted the false novelty / prior-search claim:** Removed the statement in old `Sources` #23 and `Comparison with known results` #5 asserting *"zero prior solution submissions. All analytical theorems, numerical audits, and transport bounds above are new."*
- **Explicitly cited Issue `#11561` (`[PC-455]`) across all key sections (`Result`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`, and `verify.py`):**
  - Credited `#11561` explicitly for already establishing:
    1. The exact closed-form 3D isotropic Kubo ratio $\mathcal{R}_{\mathrm{iso}}(v_T/v_L) \equiv \mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(c_L/c_T)$ (with inverted velocity ratio $v_T/v_L = 1/r$, verified identical to $2.8\times 10^{-17}$ in `verify.py`), including the $1:2$ $\eta_{xzyz}:\eta_{E_1E_1}$ ratio and the spin-1 helicity-monopole splitting;
    2. The algebraic energy-magnetization-current ($\nabla\times\mathbf{M}_E$) cancellation argument for Shragai *et al.*'s single-$u_z$ Poynting derivation;
    3. The 5-invariant $S_6$ ($\mathbf{B}\parallel c$) classification and the $C_{14}$-driven sign change of $\kappa_{xy}^{(E_2E_2)}$ via acoustic Weyl-pair annihilation (for a single hybrid elastic set at $C_{13}=10\text{ GPa}$, alongside Kubo–Bastin damping and all-5-component 3D BZ estimates);
    4. Identification of the rotating-basis gauge connection omission and diamagnetic-term omission (via dynamical instability) in Dhakal *et al.* (`2407.00660v5`);
    5. Coexisting bulk + chiral-edge BEM linear additivity and 2D P1 FEM Knudsen boundary-scattering bounds.
- **Explicitly stated the six distinct additions this submission contributes beyond `#11561`:**
  1. Identification and correction of the algebra error in Qin–Zhou–Shi (*PRB* **86**, 104305, 2012, Eq. 49) (`-1.0263` vs. printed `+0.0821`, verified to $5.12\times 10^{-10}$);
  2. Complete 2D $(C_{14}, c_{13})$ trigonal phase map, analytical satellite-cone angle $\tan\theta_{\mathrm{sat}}$, and multicritical nodal-ring collapse $c_{13}^*$ across both Lebert IXS and Hauspurg ultrasound velocity sets (uncovering the monotonic vs. V-shaped $C_{14}^{(0)}(c_{13})$ curves and sign reversal even when no nodal ring exists);
  3. Complete 15D all-orders $\mathbf{B}$-field group-theory decomposition ($S_6: 15 = 5A_g \oplus 10E_g$), proof of the $10\,E_g$ linear-in-$\mathbf{B}_{ab}$ zero theorem at $O(\eta^1)$ for $C_{14}\neq 0$, and the $D_{3d}$ cubic $O(B_a^3)$ selection rule predicting a falsifiable zero-$B_z$ acoustic Faraday rotation test for $\mathbf{B}\parallel a$;
  4. Closed-form analytical $O(\eta^1)$ 2D formula and strictly perturbative ($q=10^{-3}\text{ rlu} \ll q_{\mathrm{instab}}$) Error 1 ($1.51\times$) vs. Error 2 ($6.29\times$, combined $9.52\times$) ZA Berry-curvature decomposition for Dhakal *et al.*'s digitized Fig. 8(a) $11\text{ T}$ model;
  5. Exact Kurumaji in-plane conductivity anisotropy ($\kappa_{xx}\neq\kappa_{yy}$) constriction-invariance theorem, plus static FIB sidewall-damage FEM bounds and Gurzhi nonlocal Hall-viscous length bounds;
  6. Quantitative audit and resolution of Xing *et al.*'s (`2410.18342`) ultraclean-crystal plateau narrowing ($\ell_{\mathrm{ph}} = 5.08\,\mu\text{m} \ll L$ at $5\text{ K}, \kappa_{xx}=8\text{ W K}^{-1}\text{m}^{-1}$, consistent with Ye *et al.*'s disorder-mediated edge-phonon decoupling scaling $\ell_{\mathrm{edge\text{-}ph}} \propto \kappa_{xx} v_f(H)^2/T^5$).
