# Summary of Revisions Addressing Issue #11948 Reviewer Requests (Revision Round 2)

This Revision Round 2 update addresses all three numbered reviewer requests from Comment 4 (`<!-- pc-intake:revision-2 -->`) on GitHub Issue `#11948` for **PC-005235** (*Half-quantization and heat-carrier origin of the planar thermal Hall effect in $\alpha$-RuCl$_3$*), fully synchronizes `SOLUTION.md`, `README.md`, `verify.py`, and all public GitHub Issue `#11948` fields, and preserves all Revision Round 1 scientific corrections.

---

## Round 2 Request 1: Synchronize public text (GitHub Issue `#11948` fields & pinned `README.md`) with revised `SOLUTION.md`

> *"1. Please bring the public text into line with your revised SOLUTION.md: the issue still says the work closes the viscosity versus constriction contradiction and refutes the phonon-viscosity explanation of the planar plateau, still reports a negative sign for real α-RuCl3 (F = -3.94 to -0.58), and still lists no earlier submission although it builds on #11561, and README.md at the pinned commit also keeps these claims and says all theorems and bounds are new."*

### Exact changes made
- **Audited every stale claim in live Issue `#11948` and pinned `README.md` (`11956da37a9a6b0f9cfa0b70982e48b7430ee38e/PC-005235/README.md`):**
  - Identified that live Issue `#11948` still retained Round-0 text under **Which open part does this address?** (*"closes the 2026 intrinsic-phonon-viscosity vs. geometric-constriction contradiction"*, *"refuting the intrinsic-phonon-viscosity explanation of the planar plateau"*, truncated mid-word at `What remains genuin`), **Earlier submissions this builds on** (`None.`, plus Round-0 comparison claiming *"reverses the sign of $\kappa_{xy}^{\mathrm{ph,3D}}(\eta_{xzyz}>0)$ to negative ($\mathcal{F}_{xzyz} = -3.94$ to $-0.58$)"*, truncated at `in both is`), **Result** (truncated at `only in the hexagonal C_14=0 limi`), and **Sources used** (truncated at entry 17, missing `#11561`, wrong title for Xing *et al.* `2410.18342`).
  - Identified that pinned `README.md` at commit `11956da37a9a6b0f9cfa0b70982e48b7430ee38e` had not been updated in Round 1 and still kept all those Round-0 claims plus line 184 (*"zero prior solution submissions. All analytical theorems, numerical audits, and transport bounds above are new"*).
- **Replaced `/workspace/submission/PC-005235/README.md` completely:**
  - Added an explicit top superseding notice stating it supersedes the earlier `PC-005235/README.md` (including pinned commit `11956da37a9a6b0f9cfa0b70982e48b7430ee38e`) and listing the withdrawn Round-0 claims.
  - Aligned `README.md` 100% with the revised `SOLUTION.md` and `verify.py` (restated title, isotropic-vs.-trigonal contrast, explicit `#11561` attribution distinguishing what `#11561` proved vs. what `#11948` adds, zero claim that all theorems/bounds are new, zero negative-sign claim for real trigonal $\alpha$-RuCl$_3$, zero contradiction-closing / planar-plateau-refutation overclaims).
- **Provided complete, non-truncated copy-ready replacement text for ALL public GitHub Issue `#11948` fields** in the `## Updated GitHub Issue Fields` section at the bottom of this file (**Title**, **Which open part does this address?**, **Earlier submissions this builds on**, **Result**, **Claim**, and **Sources used**).

---

## Round 2 Request 2: Restate Title and Headline so the $14.7\times$ reduction is strictly an isotropic benchmark at $r = 2.41$ with $\eta_{E_1E_1} = 0$

> *"2. Please restate the title and headline so that the 14.7x reduction is given only as an isotropic benchmark at r = 2.41 with η_E1E1 = 0, not as a result for α-RuCl3, because your own trigonal runs (B along c, 2 K, c13 = 0.25 c33) give F_xzyz from -3.94 to +2.57, of either sign and, away from the sign change, larger in size than the single-mode value F = 1."*

### Exact changes made
- **Restated the Title** across `SOLUTION.md`, `README.md`, `verify.py` docstring, and `## Updated GitHub Issue Fields`:
  - *Before (Issue `#11948`):* `[PC-5235] Solution: Phonon Hall viscosity in 3D Kubo formula gives kappa_xy reduced 14.7x (r=2.41) relative to Shragai et al. estimate in alpha-RuCl3`
  - *After (Round 2):* `[PC-5235] Solution: 3D trigonal phonon-Hall-viscosity map (F_xzyz = -3.94 to +2.45 vs. 14.7x isotropic benchmark at r=2.41, eta_E1E1=0), Dhakal audit, and constriction bounds in α-RuCl₃`
- **Restated the `## Result` headline and `verify.py` Section 1 / Section 3 / Section 5 outputs:**
  - Explicitly states up front in `SOLUTION.md`, `README.md`, and `verify.py` that the $14.68\times$ ($\approx 14.7\times$) suppression ($\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(2.41) = +0.06811$, previously derived in `#11561` with inverted ratio $v_T/v_L = 1/r$) applies **strictly as an isotropic 3D continuum benchmark at $r = c_L/c_T = 2.41$ with $\eta_{E_1E_1} = 0$**, **not** as a result for real trigonal $\alpha$-RuCl$_3$.
  - Explicitly contrasts this in the headline and added an explicit assertion & printout in `verify.py` (Section 3) confirming that across our 3D trigonal runs ($\mathbf{B}\parallel c$, $2\text{ K}$, assumed $c_{13} = 0.25\,c_{33}$, both Lebert IXS and Hauspurg US), $\mathcal{F}_{xzyz}$ spans **`-3.94` to `+2.45`** (refined from `+2.57` after the independent 3D quadrature audit described below, while keeping Lebert `-3.94 -> +1.19` and Hauspurg `-1.73 -> +1.49` unchanged to two decimal places) — taking **either sign** depending on $(C_{14}, c_{13})$, and **away from the zero crossing $C_{14}^{(0)}(c_{13})$, larger in magnitude than the single-mode estimate $\mathcal{F} = 1$** (e.g., $|\mathcal{F}_{xzyz}| = 1.19\text{--}2.45$ in the positive trigonal regime and $1.73\text{--}3.94$ in the hexagonal limit).
  - Relabeled the Section 5 summary table in `verify.py` unambiguously as `Single-mode estimate (F=1) vs. 3D Isotropic Benchmark (r=2.41, eta_E1E1=0; NOT real trigonal alpha-RuCl3)`.

---

## Round 2 Request 3: Narrow the Xing *et al.* plateau-narrowing conclusion and the constriction-bound conclusion

> *"3. Please narrow two conclusions: Xing et al. already attribute the upper end of the plateau to decoupling of Majorana edge currents from phonons, with disorder changing the mean free path, so your estimate can question their ballistic-regime reading but does not replace their mechanism or newly resolve the narrowing; and your constriction bounds depend on chosen mean free paths, damage widths and transport models, so they can disfavour those bulk-phonon mechanisms but are not model-independent and do not by themselves require a chiral edge carrier."*

### Exact changes made
- **3(a) Narrowed the Xing *et al.* (`arXiv:2410.18342`, *npj Quantum Materials* **10**, 33, 2025) conclusion everywhere (`SOLUTION.md`, `README.md`, `verify.py`, and Issue Fields):**
  - Directly verified the LaTeX source of Xing *et al.* (`RuCl3_sublimation_kappa_arXiv_published.tex`, Abstract and Discussion), confirming they **already attribute the upper boundary $H_{Q2}$ of the plateau to decoupling of chiral Majorana edge currents from phonons** (citing Vinkler-Aviv & Rosch `1805.11587` and Ye *et al.* `1805.10532`), with disorder changing the phonon mean free path.
  - *Before:* claimed `"Resolution of Ultraclean Plateau Narrowing"`, `"rules out bulk ballistic phonons as the cause of plateau narrowing"`, `"replace Xing et al.'s bulk ballistic-phonon hypothesis"`, and `verify.py` printed `"Refutes bulk ballistic-phonon breakdown"`.
  - *After:* explicitly credits Xing *et al.* for the Majorana-edge/phonon decoupling mechanism and disorder-dependent mean free path, and narrows our kinetic estimate ($\ell_{\mathrm{ph}} = 5.08\,\mu\mathrm{m}$ [$3.46\text{--}7.20\,\mu\mathrm{m}$] $\ll L \sim 1\text{ mm}$ at $5.0\text{ K}, \kappa_{xx} = 8\text{ W K}^{-1}\text{m}^{-1}$) strictly to **questioning their ballistic-regime reading** ($\ell_{\mathrm{ph}} \sim L$), while noting compatibility with Ye *et al.*'s disorder-mediated $\ell_{\mathrm{edge\text{-}ph}} \propto v_f(H)^2/(\zeta^2 T^5)$ scaling in the diffusive phonon regime. Explicitly states everywhere (including in `verify.py` Section 5 output) that this estimate **does not replace Xing *et al.*'s edge-phonon decoupling mechanism and does not newly resolve the plateau narrowing**.
- **3(b) Narrowed the 2D constriction-bound conclusion everywhere (`SOLUTION.md`, `README.md`, `verify.py`, and Issue Fields):**
  - *Before:* called the bounds `"model-independent local bulk-phonon constriction bounds"`, claimed to `"close three additional bulk-phonon constriction loopholes"`, and asserted that Zhang *et al.*'s low-$T$ surge and $1.8\text{ K}$ turnover `"cannot be mimicked by ... bulk phonons and instead require a long-thermalization-length ... chiral boundary heat carrier"`.
  - *After:* removed every claim of `"model-independent"`, `"closing loopholes"`, or `"requiring a chiral edge carrier"`. Explicitly states across `Result`, `Which open part`, `Derivation`, `Verification`, `Comparison`, `README.md`, and `verify.py` Section 4 that the bounds depend on chosen mean free paths ($\ell_{\mathrm{ph}} = 10\text{--}50\,\mu\mathrm{m}$), chosen FIB sidewall-damage widths and conductivity reductions ($w_{\mathrm{FIB}}=10\text{--}20\,\mu\mathrm{m}, r_{\mathrm{dmg}}=0.2\text{--}0.5$), and 2D local-diffusive (spatially uniform $\kappa_{xy}$) or hydrodynamic transport models — so they **disfavour those specific tested bulk-phonon mechanisms**, are **not model-independent**, and **do not by themselves require a chiral edge carrier**.

---

## Additional Primary-Source Factual Corrections in Round 2

While auditing every cited reference against arXiv API, Crossref, and downloaded LaTeX sources:
1. **Corrected Xing *et al.* (`arXiv:2410.18342`, Source #18) title:** Fixed erroneous Round-0/Round-1 title (*"Half-integer quantized thermal Hall conductivity in ultraclean $\alpha$-RuCl$_3$"*) to the verified exact published & arXiv title: ***Magnetothermal transport in ultraclean single crystals of Kitaev magnet $\alpha$-RuCl$_3$*** (*npj Quantum Materials* **10**, 33, 2025, DOI `10.1038/s41535-025-00749-4`).
2. **Corrected Yokoi *et al.* (`arXiv:2001.01899`, Source #13) arXiv title:** Matched exact arXiv title (*Half-integer quantized anomalous thermal Hall effect in the Kitaev material $\alpha$-RuCl$_3$*).
3. **Corrected Shragai *et al.* (`2510.06443v2`) Methods equation references:** Replaced Round-1 LaTeX source line numbers (`Methods Eq. 879`, `Eq. 980`, `Eqs. 1036–1040`) with actual equation numbers in `2510.06443v2` (`Methods Eq. 16`, `Eq. 29`, `Eqs. 36–38`).
4. **Updated `#11561` reference:** Updated to its accepted Round-2 commit (`37c00a7a95f314224940b3f8baf89e486a785c34/PC-000455`, accepted & closed 2026-12-30).
5. **3D trigonal quadrature & cone-finding fix (`verify.py` Section 3):** An independent adversarial quadrature audit caught three numerical defects in `find_degeneracies_wedge` / `compute_3d_trig_kxy`: (i) scanning only $\mathrm{TA}_1\text{--}\mathrm{TA}_2$ (`g10`) missed exact $\mathrm{TA}_2\text{--}\mathrm{LA}$ (`g21`) acoustic Dirac cones at large $C_{14}$ in Hauspurg US ($C_{14}=5,7\text{ GPa}$, shifting $c_{13}=0, C_{14}=5\text{ GPa}$ from $+1.89 \to +2.16$ and $c_{13}=0.25 c_{33}, C_{14}=7\text{ GPa}$ from $+2.23 \to +2.33$); (ii) default Nelder-Mead simplex jumps missed a close-pair mirror cone at Lebert $c_{13}=0, C_{14}=7\text{ GPa}$ ($\theta=28.74^\circ, \phi=90^\circ$, shifting $+0.67 \to +0.83$); and (iii) $n_\psi = 20$ on anisotropic off-axis cones under-resolved quasi-1D near-nodal arcs (shifting Hauspurg $c_{13}=0.25 c_{33}, C_{14}=5\text{ GPa}$ from $+2.57 \to +2.45$, Lebert $c_{13}=0.50 c_{33}, C_{14}=1\text{ GPa}$ from $-2.70 \to -2.99$, and Hauspurg $5\text{ K}, 5\text{ GPa}$ $\mathcal{F}_{E_1E_1}$ from $-0.5218 \to -0.4508$). Fixed by scanning both `g10` and `g21` plus 901-point mirror-plane scans with tight simplex (`0.004`), enforcing antipodal ball disjointness on $S^2$, adding cone-center background knots, and increasing off-axis cone quadrature to `n_psi_off=96` (with BLAS `@` acceleration). All four benchmark points (Lebert $5\text{ GPa}$, Hauspurg $1, 5, 7\text{ GPa}$) now match finer $r_{\max}=0.08, n_\psi=144$ runs to **`1.57e-4`–`4.78e-4`** (`<0.05%`), while Lebert (`-3.94 -> +1.19`) and Hauspurg (`-1.73 -> +1.49`) remain unchanged to two decimal places.
6. **Re-verified `verify.py` offline from `/tmp` with `python3 -W error`:** Zero warnings, zero network calls, stdlib + `numpy` + `scipy` only, exit code `0`, wall time `132.3 s`, verbatim stdout embedded in `SOLUTION.md`.

---

## Updated GitHub Issue Fields

The following complete, concise, non-truncated replacement text brings every public field of Issue `#11948` into 100% alignment with the revised `SOLUTION.md`, `README.md`, and `verify.py` (sized strictly under GitHub's auto-sync caps: `<1500` Which open part, `<2500` Earlier submissions, `<3500` Result, `<3000` Sources).

### Title

```text
[PC-5235] Solution: 3D trigonal phonon-Hall-viscosity map (F_xzyz = -3.94 to +2.45 vs. 14.7x isotropic benchmark at r=2.41, eta_E1E1=0), Dhakal audit, and constriction bounds in α-RuCl₃
```

### Which open part does this address?

```markdown
PC-5235 asks, for in-plane $B\parallel a$ ($B>B_c$) in α-RuCl₃, whether $\kappa_{xy}^{2\mathrm{D}}/T$ has a reproducible half-quantized plateau $\pm\pi^2 k_B^2/(6h)$ and how to separate Majorana edge modes from magnetic/phonon carriers (`2310.07696`, `2510.06443`, `2505.05417`).

Building on `#11561` (`[PC-455]`, 2026-12-30), we add six targeted results without closing the viscosity-vs.-constriction debate or refuting all planar-field phonon models:
1. Algebraic fix to Qin–Zhou–Shi (*PRB* 86, 104305, 2012, Eq. 49).
2. Full 2D $(C_{14},c_{13})$ trigonal map for $B_z\neq 0$ $\eta_{xzyz}$ across Lebert IXS & Hauspurg US ($F_{xzyz}\in[-3.94,+2.45]$ at $B\parallel c$, 2 K, $c_{13}=0.25\,c_{33}$ assumed — vs. 14.7x isotropic benchmark at $r=2.41,\eta_{E_1E_1}=0$).
3. 15D $S_6/D_{3d}/C_{2h}$ split ($5A_g\oplus 10E_g$), $10E_g$ linear-in-$B_{ab}$ zero theorem at $O(\eta^1)$, and cubic $O(B_a^3)$ zero-$B_z$ Faraday test ($B\parallel a$).
4. Closed-form $O(\eta^1)$ 2D formula & perturbative Error 1 (1.51x) / Error 2 (6.29x) audit of Dhakal (`2407.00660v5`).
5. Exact Kurumaji $\kappa_{xx}\neq\kappa_{yy}$ invariance & model-dependent FIB/Gurzhi bounds (not model-independent; do not require a chiral edge carrier).
6. Kinetic $\ell_{\mathrm{ph}}=5.08\,\mu$m$\ll L$ check questioning Xing's (`2410.18342`) ballistic reading without replacing their decoupling mechanism.

Open: $B_z=0$ $\eta(B\parallel a)$, $c_{13},C_{14},\eta(\omega)$; 3D ballistic models; reproducibility; skew scattering.
```

### Earlier submissions this builds on

```markdown
Builds directly on Issue `#11561` (`[PC-455]`, accepted 2026-12-30, pinned `TianyuCodings/physics-commons-solutions@37c00a7a95f314224940b3f8baf89e486a785c34/PC-000455`). We retract all earlier statements in `#11948` and Round-0 `README.md` listing no earlier submission or claiming all theorems/bounds are new.

- **Established in `#11561`:** (i) 3D isotropic Kubo benchmark $\mathcal{R}_{\mathrm{iso}}(v_T/v_L)\equiv\mathcal{F}_{\mathrm{iso}}^{\mathrm{tot}}(c_L/c_T)$ ($v_T/v_L=1/r$) & $\nabla\times\mathbf{M}_E$ cancellation; (ii) 5-invariant $S_6$ ($\mathbf{B}\parallel c$) split, $C_{14}$ Weyl-annihilation sign reversal for one hybrid elastic set ($C_{13}=10\text{ GPa}$), Kubo–Bastin damping, & 3D BZ estimates ($2\text{--}30\text{ K}$); (iii) Dhakal's gauge-connection omission & Bogoliubov instability ($q_{\mathrm{instab}}=0.357\text{ rlu}$); (iv) bulk+edge BEM additivity & isotropic P1 FEM Knudsen bounds.
- **Added in THIS submission (`#11948` / PC-5235):**
  1. Algebraic fix to Qin–Zhou–Shi (*PRB* 86, 104305, 2012, Eq. 49): exact $(r^4+r^3+4r^2+r+1)/[r^3(r+1)]$ replacing printed $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ ($5.12\times 10^{-10}$).
  2. Full 2D $(C_{14},c_{13})$ trigonal map, satellite-cone angle $\tan\theta_{\mathrm{sat}}$, & multicritical collapse $c_{13}^*$ across both Lebert IXS & Hauspurg US ($\mathcal{F}_{xzyz}\in[-3.94,+2.45]$ at $\mathbf{B}\parallel c, 2\text{ K}$, $c_{13}=0.25\,c_{33}$ assumed; monotonic $5.57\to 1.79$ vs. V-shaped $1.89\to 0.31\to 2.52\text{ GPa}$ $C_{14}^{(0)}$; $|\mathcal{F}_{xzyz}|>1$ away from zero).
  3. 15D all-orders $\mathbf{B}$ group theory ($S_6: 5A_g\oplus 10E_g$), $10E_g$ linear-in-$\mathbf{B}_{ab}$ zero theorem at $O(\eta^1)$ ($C_{14}\neq 0$), & $D_{3d}$ cubic $O(B_a^3)$ selection rule predicting a zero-$B_z$ acoustic Faraday test ($\mathbf{B}\parallel a$ in $2'/m'$ vs. $\mathbf{B}\parallel b$ in $2/m$).
  4. Closed-form $O(\eta^1)$ 2D formula & perturbative ($q=10^{-3}\text{ rlu}$) Error 1 ($1.51\times$) vs. Error 2 ($6.29\times$, combined $9.52\times$) ZA audit of Dhakal's Fig. 8(a) $11\text{ T}$ model.
  5. Exact Kurumaji $\kappa_{xx}\neq\kappa_{yy}$ invariance in homogeneous 2D PDE + model-dependent static FIB-rim FEM & hydrodynamic Gurzhi bounds.
  6. Kinetic check ($\ell_{\mathrm{ph}}=5.08\,\mu\mathrm{m}\ll L$) questioning Xing's (`2410.18342`) ballistic reading without replacing their edge-phonon decoupling mechanism or newly resolving the narrowing.
```

### Result

```markdown
Building on `#11561` (`[PC-455]`), we report four strictly scoped results for α-RuCl₃:

**Headline (isotropic benchmark vs. trigonal α-RuCl₃):** The 14.68x (~14.7x) suppression ($F_{\mathrm{iso}}^{\mathrm{tot}}(2.41)=+0.06811$, derived in `#11561` with $v_T/v_L=1/r$) applies **strictly as an isotropic 3D benchmark at $r=c_L/c_T=2.41, \eta_{E_1E_1}=0$**, **not** for real trigonal α-RuCl₃. Our 3D trigonal ($C_{14}\neq 0$) runs ($B\parallel c$, 2 K, $c_{13}=0.25\,c_{33}$ assumed) give $F_{xzyz}\in[\mathbf{-3.94},\mathbf{+2.45}]$ — of **either sign** depending on $(C_{14},c_{13})$ and, **away from $C_{14}^{(0)}$, larger in magnitude than $F=1$**.

1. **QZS Eq. (49) Fix, 2D $(C_{14},c_{13})$ Trigonal Map ($B_z\neq 0$), & 15D Group Theory:**
   - Fixes Qin–Zhou–Shi (*PRB* 86, 104305, 2012, Eq. 49) from $(4r^3+r^2+r+1)/[r^3(r^2+r+1)]$ to $(r^4+r^3+4r^2+r+1)/[r^3(r+1)]$ (rel. err. $5.12\times 10^{-10}$; $-1.0263$ vs. $+0.0821$).
   - Across Lebert (`2201.09959`) & Hauspurg (`2303.09288`) (neither measures $c_{13},C_{14}$; $c_{13}=0.25\,c_{33}$ assumed), $F_{xzyz}$ ($B\parallel c$, 2 K, $\eta_{xzyz}=3.0\times 10^{-5}$ Pa s) flips positive above $C_{14}^{(0)}$: Lebert $-3.94\to +1.19$ (5 GPa; $C_{14}^{(0)}=4.28$, monotonic $5.57\to 1.79$ GPa); Hauspurg $-1.73\to +1.49$ (1 GPa), $+2.45$ (5), $+2.33$ (7; $C_{14}^{(0)}=0.49$, V-shaped $1.89\to 0.31\to 2.52$ GPa around $c_{13}^*=12.31$ GPa).
   - Shragai (`2510.06443`) probed $\eta_{xzyz}$ at $B_z\neq 0$ ($B\parallel c$, $3.0\times 10^{-5}$; 55° peak $1.3\times 10^{-5}$): positive trigonal values (+0.10–0.19% $\kappa_{\mathrm{HQ}}/T$ at 2 K $B\parallel c$; +0.055–0.095% at 55°; +0.44–0.97% at 5 K) apply only to $B_z\neq 0$, **not** purely planar $B\parallel a$.
   - In 15D $S_6$ ($5A_g\oplus 10E_g$), all $10E_g$ linear-in-$B_{ab}$ terms give zero $O(\eta^1)$ 3D $\kappa_{xy}$ ($C_{14}\neq 0$, res. $3.03\times 10^{-8}$); $D_{3d}$ cubic $B_a^3-3B_aB_b^2\in A_{2g}$ allows $\eta_{xzyz}(B\parallel a)\neq 0$ at $B_z=0$ ($2'/m'$, forbidden for $B\parallel b$ in $2/m$), predicting a zero-$B_z$ acoustic Faraday test.

2. **Dhakal (`2407.00660v5`, $B\parallel a$) Audit:**
   - Restoring $W^{-1}\partial_q W$ gives $\kappa_{xy}^{\mathrm{2D}(1)}/(T\kappa_Q)=-\frac{9\zeta(3)}{\pi^2}\frac{k_BT}{\hbar}\frac{\eta_{xxxy}^H+\eta_{xyyy}^H}{\rho}(c_{\mathrm{TA}}^{-2}+c_{\mathrm{LA}}^{-2})$. At $q=10^{-3}$ rlu, Error 1 (1.51x) + Error 2 ($-\frac{1}{8}u^TG^2u$: 6.29x) inflate ZA curvature 9.52x; exact integration reverses their 11 T model to $-0.0153$ to $-0.0839\,\kappa_Q$ (1.5–10 K, vs. $+0.0015$ to $+0.4545$).

3. **Model-Dependent Constriction Bounds (`2505.05417`/`2505.03879`):**
   - Exact Kurumaji $\kappa_{xx}\neq\kappa_{yy}$ invariance ($<6\times 10^{-4}$); Casimir 1.50–1.83x ($\ell_{\mathrm{ph}}=10$–15 μm); FIB rim 1.09–4.10x ($w_{\mathrm{FIB}}=10$–20 μm, $r_{\mathrm{dmg}}=0.2$–0.5); Gurzhi $(\ell_H/50\,\mu\mathrm{m})^2\le 1.88\times 10^{-6}$. Depending on chosen parameters/models, these **disfavour those tested bulk-phonon mechanisms**, are **not model-independent**, and **do not by themselves require a chiral edge carrier**.

4. **Xing (`2410.18342`, *npj Quantum Mater.* 10, 33, 2025):**
   - Xing *et al.* already attribute $H_{Q2}$ to Majorana-edge/phonon decoupling (disorder-dependent $\ell_{\mathrm{ph}}$). Our $\ell_{\mathrm{ph}}=5.08\,\mu$m (3.46–7.20 μm)$\ll L$ (5 K, $\kappa_{xx}=8$) **questions their ballistic reading** without replacing their mechanism or newly resolving the narrowing.
```

### Claim

```text
partial result
```

### Sources used

```markdown
All 21 sources below were inspected directly and verified against arXiv, Crossref, or GitHub:

1. A. Shragai et al., Nature 652, 1166 (2026), DOI 10.1038/s41586-026-10420-y (Author Corr. 10.1038/s41586-026-11526-z), https://arxiv.org/abs/2510.06443
2. H. Zhang, G. B. Halász et al., PRL 136, 226301 (2026), DOI 10.1103/rn48-7j6y, https://arxiv.org/abs/2505.05417
3. G. B. Halász, *Geometry dependence of thermal Hall in chiral spin liquids* (2025), https://arxiv.org/abs/2505.03879
4. R. Dhakal et al., *Theory of Intrinsic Phonon Thermal Hall Effect in α-RuCl3* (v5, 2026), https://arxiv.org/abs/2407.00660
5. L. Chen et al., PRX 14, 041011 (2024), https://arxiv.org/abs/2310.07696
6. T. Qin, J. Zhou, J. Shi, PRB 86, 104305 (2012), https://arxiv.org/abs/1111.1322
7. A. Matar, H. Xu, H.-Y. Kee, *Phonon Hall Viscosity and Acoustic Faraday Effect* (2026), https://arxiv.org/abs/2610.17010
8. M. Ye, G. B. Halász, L. Savary, L. Balents, PRL 121, 147201 (2018), https://arxiv.org/abs/1805.10532
9. Y. Vinkler-Aviv, A. Rosch, PRX 8, 031032 (2018), https://arxiv.org/abs/1805.11587
10. B. W. Lebert et al., PRB 106, L041102 (2022), https://arxiv.org/abs/2201.09959
11. A. Hauspurg et al., PRB 109, 144415 (2024), DOI 10.1103/PhysRevB.109.144415, https://arxiv.org/abs/2303.09288
12. Y. Kasahara et al., Nature 559, 227 (2018), https://arxiv.org/abs/1805.05022
13. T. Yokoi et al., Science 373, 568 (2021), https://arxiv.org/abs/2001.01899
14. J. A. N. Bruin et al., Nat. Phys. 18, 401 (2022), https://arxiv.org/abs/2104.12184
15. É. Lefrançois et al., PRX 12, 021025 (2022), https://arxiv.org/abs/2111.05493
16. P. Czajka et al., Nat. Mater. 22, 36 (2023), https://arxiv.org/abs/2201.07873
17. K. Imamura et al., Sci. Adv. 10, eadk3539 (2024), https://arxiv.org/abs/2305.10619
18. Y. Xing et al., *Magnetothermal transport in ultraclean single crystals of Kitaev magnet α-RuCl3*, npj Quantum Mater. 10, 33 (2025), DOI 10.1038/s41535-025-00749-4, https://arxiv.org/abs/2410.18342
19. T. Kurumaji, PRR 5, 023138 (2023), https://arxiv.org/abs/2304.00785
20. OpenRSI Physics Commons Issue #11561 ([PC-455], accepted 2026-12-30), https://github.com/OpenRSI-Foundation/physics-commons/issues/11561
21. OpenRSI Physics Commons Issue #11948 ([PC-5235]), https://github.com/OpenRSI-Foundation/physics-commons/issues/11948
```
