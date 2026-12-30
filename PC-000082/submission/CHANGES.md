# Revision Round 2 Summary for PC-000082 (GitHub Issue #11482)

This document details every mathematical, numerical, and editorial change made in **Revision Round 2** in response to the three reviewer requests on OpenRSI Physics Commons issue `#11482`, followed by exact drop-in replacement text to synchronize the GitHub issue body and the top-level repository `PC-000082/README.md`.

---

## Response to Reviewer Request 1: Withdrawal of $\mathcal{R} = \mathcal{K}(q) + q h$ and First-Principles 2D/3D Finite-Thickness Derivation

**Reviewer request:** Correct or withdraw the finite-thickness relation $\mathcal{R} = \mathcal{K}(q) + q h$: $B_{R,s}$ was defined at $z = +H$ yet used as the sheet current in the midplane Biot–Savart law (where $\mathcal{K}(q)$ is the $z = 0^+$ ratio); in Okuzumi et al. (2014, Eqs. 6, 12, 16) Biot–Savart acts on $K_\phi = \frac{c}{2\pi}B_{rs} - \frac{c}{4\pi}\frac{\partial}{\partial r}\int_{-H}^H B_z\,dz$, so the radial-derivative term cancels (equivalently $B_R^{\rm vac}(H) = [\mathcal{K}(q) - q h]B_z$), leaving $\mathcal{R} = \mathcal{K}(q)$ plus $O(h)$ terms that depend on vertical structure.

**Changes made:**
1. **Explicit withdrawal:** We completely withdraw the erroneous relation $\mathcal{R} = \mathcal{K}(q) + q h$, the artificial $+h \mathbf{L}_{\rm rd}$ term in the thin-sheet BVP matrix, and the spurious thin-disk Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5 - 2s)/6$ everywhere in `SOLUTION.md`, `verify.py`, `README.md`, and the GitHub issue sync blocks below.
2. **First-principles verification of thin-sheet cancellation (`SOLUTION.md` Sec. 1.1; `verify.py` Block 1):**
   - Starting from Okuzumi, Takeuchi & Muto (2014, ApJ 785, 127, `arXiv:1310.7446`, Eqs. 4–6, 12, 16), we derive explicitly that both the vertically integrated induction equation and the thin-sheet Biot–Savart law act on the **total sheet current** $K_\phi(R) = \frac{c}{2\pi}B_R(R, H) - \frac{c}{4\pi}\partial_R\!\int_{-H}^H B_z\,dz$, while the exterior vacuum potential field obeys $B_R^{\rm vac}(R, H)/B_z(R, 0) = \mathcal{K}(q) - q h + O(h^2)$ (directly verified against the Legendre/hypergeometric exterior solution in `verify.py` Block 1). The $-H\partial_R B_z = +q h B_z$ radial-derivative term therefore **cancels identically**, leaving $\mathcal{R} = \mathcal{K}(q)$ in the zero-thickness thin-sheet limit (all $O(h)$ vertical-structure terms omitted; no Prandtl-number floor).
3. **First-order 2D/3D finite-thickness flux-bowing dispersion theorem (`SOLUTION.md` Sec. 1.2; `verify.py` Block 1):**
   - Rather than stopping at the $O(h)$-omitted thin-sheet limit, we derive the **genuine** vertical-structure-dependent $O(h)$ terms from two independent first-principles formulations:
     - **Formulation A (2D Axisymmetric Self-Similar Wedge Induction PDE):** Solving $(1-x^2)g'' + [(2-q)(1-q) + (2-q)\mathrm{Rm}_r(x)]g = 0$ (for flared-disk spherical radial streamlines $v_\theta = 0 \iff v_z = (z/R)v_R$, matched smoothly across the disk–vacuum boundary to the exterior vacuum potential solution $g_{\rm ext}(x) = (1-x^2)\,{_2F_1}(q, 3-q; 2; \frac{1-x}{2})$) proves that radial diffusion $(2-q)(1-q)h$ **cancels identically** across the boundary, leaving the exact first-order dispersion relation
       $$\mathcal{R}(q, h; p) = \mathcal{K}(q) + c_{\rm struct}[p]\,(2-q)\,\mathcal{K}(q)^2\,h + O(h^2), \qquad c_{\rm struct}[p] \equiv \int_0^\infty [1 - P_1(u)^2]\,du = c_{\rm mid}[p] + c_{\rm bow}[p],$$
       with closed-form shape factors $c_{\rm struct} = 0$ (razor-thin sheet), $\frac{18}{35} = 0.51429$ (parabolic; ODE check `0.51433`), $\frac{2}{3} = 0.66667$ (uniform slab; ODE check `0.66675`), $\frac{2\sqrt{2}}{\pi} = 0.90032$ (equivalent-width Gaussian $e^{-\pi u^2/4}$; ODE check `0.90037`), $1$ (surface sheet; ODE check `0.99996`), and $\frac{2}{\sqrt{\pi}} = 1.12838$ (unit-variance Gaussian; ODE check `1.12846`). (Strictly horizontal cylindrical flow $v_z = 0$ crossing $z = \pm h R$ omits the opposing $v_z\partial_z\psi$ term and shifts $(2-q)$ to $(\frac{3}{2}-q)$, verified to `0.16691` vs `1/6 = 0.16667` at $q=5/4$.)
     - **Formulation B (3D Finite-Thickness Slab Biot–Savart Integral, Cao 2011; Ma et al. 2026):** Spreading the toroidal current across $|z'| \le h R'$ gives $c_{\rm mid} = \frac{1}{2}$ (midplane-evaluated 3D Biot–Savart; numerical check `0.50100`) and $c_{\rm avg} = \frac{2}{3}$ ($z$-averaged 3D Biot–Savart with singularity-splitting quadrature; numerical check `0.66798`), matching Formulation A identically (via Leibniz's rule $\frac{d}{dR}[\psi(R, u h R)] = \partial_R\psi + \frac{z}{R}\partial_z\psi$).
   - **Explicit dynamical $O(h)$ caveat:** We explicitly contrast this positive kinematic geometric finite-thickness shift with the **opposite-sign (antidiffusive)** dynamical $\beta \sim 1$ Lorentz-backreaction term $v_{DB} > 0$ of Guilet & Ogilvie (2012, Appendix B; 2014, Eqs. 15, 51; $\mathcal{R}_{\rm GO} \simeq \mathcal{K}(q) - \frac{1}{3}\zeta_B q h$), clearly stating that our kinematic 2D/3D BVP calculations omit dynamical $v_{DB}$ backreaction.
4. **All-orders universal spherical $\mathrm{Rm}_r$ floor (`SOLUTION.md` Sec. 1.3; `verify.py` Block 1):**
   - Applying the Sturm–Liouville Rayleigh-quotient / Picone bound (ground state $g_0(x) = 1 - x^2 = \sin^2\theta$, $\lambda_0 = 2$) to the 2D spherical induction ODE proves that **any** steady axisymmetric self-similar ($q \in (0,2)$ constant, zero internal EMF) purely radial ($v_\theta = 0$) flow of arbitrary thickness $0 < h < \infty$ must obey $\sup_\theta \mathrm{Rm}_r(\theta) \ge \sup_\theta(-v_r r/\eta) \ge \frac{q(3-q)}{2-q}$, yielding the true geometric spherical Prandtl floor $\mathcal{P}_m f_{\rm vert} > \frac{2}{3}\frac{q_c(3-q_c)}{2-q_c} = \frac{35}{18} \simeq 1.9444$ ($s=0$), $\frac{209}{135} \simeq 1.5481$ ($s=0.3$), and $\frac{4}{3} \simeq 1.3333$ ($s=0.5$) — verified as $h \to \infty$ for both uniform-cone and equivalent-width peak-normalized Gaussian profiles, replacing the withdrawn spurious $(5-2s)/6$ floor.

---

## Response to Reviewer Request 2: Full Recomputation of All Downstream Quantities & Non-Circular 3D BVP Verification

**Reviewer request:** Redo everything resting on $+q h$ ($h_{\rm crit}$, Prandtl-number floor, $\Delta$, benchmark verdicts), including structure-dependent $O(h)$ terms or stating their omission; confirm that removing $+q h$ lowers M87\*'s tangled-field threshold from $236\,\mu\text{G}$ to $\sim 13\,\mu\text{G}$ (below $100\,\mu\text{G}$); and fix the circularity of the `q_BVP` check (which solved the same zero-thickness Green's function equation).

**Changes made:**
Every downstream calculation in `SOLUTION.md` and `verify.py` has been completely redone across **three operators in parallel**: (i) zero-thickness thin-sheet ($O(h)$ omitted, no $+h\mathbf{L}_{\rm rd}$), (ii) 3D finite-thickness midplane slab (`3D_mid`, Cao 2011 / Ma et al. 2026 kernel, $c_{\rm mid} = \frac{1}{2}$), and (iii) 3D finite-thickness $z$-averaged slab (`3D_avg`, $c_{\rm struct} = \frac{2}{3}$), plus 2D wedge-ODE comparisons (`2D_slab`, equivalent-width `2D_gauss`).

### 2.1 Non-Circular 3D Finite-Thickness BVP Verification (`verify.py` Block 1)
In Revision 1, `q_BVP` solved the zero-thickness Green's function matrix with $+h\mathbf{L}_{\rm rd}$ explicitly injected, so it could not test finite-thickness electrodynamics. In Revision 2:
- We remove $+h\mathbf{L}_{\rm rd}$ completely from the BVP and construct finite-domain **3D finite-thickness slab Biot–Savart matrices** $\mathbf{M}_{3\rm D, mid}$ and $\mathbf{M}_{3\rm D, avg}$ (using singularity-splitting quadrature across $r' = R_i$ and $z' = z R_i/r'$) directly from the 3D elliptic-integral kernel $G_{3\rm D}(R, R'; z - z')$ over $r_{\rm out}/r_{\rm in} = 10^4$ ($N = 180$).
- Comparing the finite-domain BVP slope $q_{\rm BVP}$ against the independent self-similar 3D dispersion root $q_{\rm ex}$ yields $|q_{\rm BVP} - q_{\rm ex}| \le 4\times 10^{-4}$ for both `3D_mid` and `3D_avg` (e.g., at $\mathcal{R} = 1.80, h = 0.40$: `3D_mid` $q_{\rm ex} = 1.2574, q_{\rm BVP} = 1.2577$; `3D_avg` $q_{\rm ex} = 1.2155, q_{\rm BVP} = 1.2158$), with monotone $O(N^{-2})$ grid convergence over $N = 80, 140, 220$ (`1.31e-3 -> 4.57e-4 -> 2.07e-4` for `3D_mid`; `1.36e-3 -> 4.68e-4 -> 2.10e-4` for `3D_avg`).

### 2.2 Old $\to$ New Table: Prandtl Floor and Critical Aspect Ratio $h_{\rm crit}$ ($\mathcal{P}_m = 3$)

| Quantity | Old (Rev 1, wrong $+qh$) | New: Thin-Sheet ($O(h)$ omitted) | New: 3D Midplane Slab (`3D_mid`) | New: 3D $z$-Avg Slab (`3D_avg`) | New: 2D Uniform-Cone ODE | New: 2D Eq-Width Gauss ODE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Prandtl floor ($\mathcal{P}_m f_{\rm vert} >$)** | $(5-2s)/6 = 0.833, 0.733, 0.667$ *(withdrawn)* | **None** ($> 0$) | — | — | $\frac{2}{3}\frac{q_c(3-q_c)}{2-q_c} = 1.9444, 1.5481, 1.3333$ *(all-orders)* | Same universal floor |
| **$h_{\rm crit}$ ($f_{\rm vert}=1, s=0.0$)** | `0.4394` | `0.3174` | `0.3943` | `0.4307` | `0.4639` | `0.4861` |
| **$h_{\rm crit}$ ($f_{\rm vert}=1, s=0.3$)** | `0.3381` | `0.2554` | `0.3004` | `0.3186` | `0.3307` | `0.3434` |
| **$h_{\rm crit}$ ($f_{\rm vert}=1, s=0.5$)** | `0.2857` | `0.2222` | `0.2540` | `0.2660` | `0.2727` | `0.2820` |
| **$h_{\rm crit}$ ($f_{\rm vert}=2, s=0.0$)** | `0.1843` | `0.1587` | `0.1745` | `0.1806` | `0.1826` | `0.1882` |
| **$h_{\rm crit}$ ($f_{\rm vert}=2, s=0.3$)** | `0.1455` | `0.1277` | `0.1373` | `0.1408` | `0.1417` | `0.1453` |
| **$h_{\rm crit}$ ($f_{\rm vert}=2, s=0.5$)** | `0.1250` | `0.1111` | `0.1181` | `0.1205` | `0.1211` | `0.1237` |

### 2.3 Old $\to$ New Table: Astrophysical Benchmarks (Baseline $f_{\rm vert} = 1$, Sensitivity $f_{\rm vert} = 2$)

| Benchmark & Observable | Old (Rev 1, wrong $+qh$) | New: Thin-Sheet | New: 3D Midplane (`3D_mid`) | New: 3D $z$-Avg (`3D_avg`) | Updated Verdict (Baseline $f_{\rm vert}=1$) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **M87\*** ($f=1$) $q, \Delta$ | `1.197, +0.197` | `1.394, +0.394` | `1.257, +0.257` | `1.216, +0.216` | 2D wedge ODE gives $q_{\rm 2D,slab}=1.189, q_{\rm 2D,gauss}=1.171$. |
| **M87\*** ($f=1$) $B_{\rm crit}^{\rm tang}$ ($\ell_\Phi=0.3\,r_B$; $B_{\rm obs}=100\,\mu\text{G}$) | `236 uG` (FAIL) | **`13.1 uG` (PASS)** | **`78.7 uG` (PASS)** | **`139 uG` (marginal)** | **Reproduces reviewer's ~13 $\mu$G in thin-sheet!** Verdict depends on vertical current profile across $100\,\mu\text{G}$ (`3D_avg` needs only $f_{\rm vert}\ge 1.040$ or $\ell_\Phi\ge 0.374\,r_B$). At $f=2$, all pass (`0.25–0.92 uG`). |
| **M87\*** ($f=1$) $\phi_{\rm BH}^{\rm dyn, max}$ (c/u) & $t_{\rm dyn}$ | `70.6 / 139.2` (`23.3 yr`) | `668.1 / 705.1` (`14.8 yr`) | `150.1 / 162.6` (`20.3 yr`) | `96.8 / 105.7` (`22.3 yr`) | **Dynamo PASSES across all operators** ($> 50$). |
| **Sgr A\*** ($f=1$) $B_{\rm crit}^{\rm tang}$ ($B_{\rm obs}=2.0\,\text{mG}$) | `1.52 mG` | `90.9 uG` | `0.517 mG` | `0.900 mG` | **External advection PASSES comfortably across all operators** ($f=2$: `1.9–6.9 uG`). |
| **Sgr A\*** ($f=1$) $\phi_{\rm BH}^{\rm dyn, max}$ (c/u) & $t_{\rm dyn}$ | `64.6 / 126.6` (`0.0143 yr`) | `570.6 / 598.3` (`0.0091 yr`) | `134.7 / 144.8` (`0.0125 yr`) | `88.2 / 95.5` (`0.0137 yr`) | **Dynamo PASSES across all operators** ($> 50$). |
| **GX 339-4 Hard** ($f=1$, $[2,50]\,r_g$) $q, \Delta$ | `1.120, +0.020` | `1.313, +0.213` | `1.187, +0.087` | `1.149, +0.049` | Supercritical $\Delta > 0$ in all models. |
| **GX 339-4 Hard** ($f=1$) $\beta_{\rm crit}^{\rm unif}$ ($f=2$) | `0.39` (`11.0`) | `3.46` (`41.2`) | `1.28` (`26.5`) | `0.94` (`20.4`) | External needs $\beta \lesssim 0.94\text{--}3.46$ at $f=1$ ($\lesssim 20\text{--}41$ at $f=2$). |
| **GX 339-4 Hard** ($f=1$) $\phi_{\rm BH}^{\rm dyn, max}$ (c/u) | `3.86 / 7.54` | `8.83 / 8.64` | `5.89 / 5.83` | `5.24 / 5.20` | **Compact $[2,50]\,r_g$ linear dynamo STILL FAILS ($\ll 50$)** across all operators! |
| **GX 339-4 Hard** ($f=2$) $\phi_{\rm BH}^{\rm dyn, max}$ (c/u) | `6.97 / 13.73` | `11.52 / 11.31` | `9.30 / 9.11` | `8.42 / 8.27` | **Still fails ($\ll 50$) even at $f=2$**; reaching 50 needs $r_{\rm tr} \ge 15042\,r_g$ (thin, $f=1$; 3D-mid/avg reach $35.7/26.0 < 50$ at $5\times 10^5\,r_g$) or $562 / 1146 / 1640\,r_g$ ($f=2$). |
| **GX 339-4 Soft** ($f=1$) $\Delta, f_{\rm vert,crit}, \phi_{\rm dyn}$ | `-1.113, 10.86, 0.73` | `-1.109, 10.58, 0.71` | `-1.109, 10.75, 0.69` | `-1.110, 10.81, 0.69` | **All three mechanisms FAIL decisively** ($f=2$: $\phi_{\rm dyn} \le 0.83$). |
| **Luminous Quasar** ($f=1$) $\Delta, f_{\rm vert,crit}, \phi_{\rm dyn}$ | `-1.113, 10.86, 0.72` | `-1.109, 10.58, 0.70` | `-1.109, 10.75, 0.68` | `-1.110, 10.81, 0.68` | **All three mechanisms FAIL decisively** ($f=2$: $\phi_{\rm dyn} \le 0.81$). |

### 2.4 Old $\to$ New Summary: Blocks 3, 4, and 5 (Without $+h\mathbf{L}_{\rm rd}$)
- **Block 3 (Unclipped thin-disk wind BVP):** Re-solved using the corrected thin-sheet operator (`no +h*L_rd`; $\text{eq}_{22}\text{ err} < 10^{-11}$, max $7.3\times 10^{-12}$): SANE remains valid ($\phi_{\rm BH} = 0.00438\text{--}0.00801$, $\beta_{z,\min} \ge 9.89$, $|v_r|/v_K \le 9.16\times 10^{-4}$ vs Rev 1's $0.00443\text{--}0.00810$); formal unclipped upper root remains unphysical and grid-non-converged ($\beta_{z,\min} = 6.95\times 10^{-6}\text{--}3.07\times 10^{-4}$, $\alpha_{\max} = 114.1\text{--}758.5$, $|v_r|/v_K = 391\text{--}1.73\times 10^4$; $\mathcal{R}_{\max}$ jumps `1625.9 -> 277.4` from $N=100$ to $N=140$ at $\beta_{\rm visc}=300$, and `3D_mid` at $N=140$ likewise gives $\mathcal{R}_{\max} = 365.2, \beta_{z,\min} = 2.70\times 10^{-4}, |v_r|/v_K = 445$). Withdrawal of the wind-locked MAD branch is strengthened.
- **Block 4 (In-situ MRI dynamo timescales, Green's function regularization, and cyclic waves):**
  - Single-radius $t_{\rm MAD}^{\rm dyn}$ ($\gamma_\alpha=0.50$, $R_0=20\,r_g$, baseline $f_{\rm vert}=1$): old `(2.19e5, 2.36e6, 4.74e7)` $\to$ new `(1.44e5 / 1.87e5 / 2.01e5)` ($h=0.3$), `(1.73e6 / 2.04e6 / 2.13e6)` ($h=0.2$), `(4.24e7 / 4.41e7 / 4.46e7)` ($h=0.1, \phi_{\rm MAD}=20$) for thin / 3D-mid / 3D-avg; sensitivity $f_{\rm vert}=2$: old `(3.60e4, 3.65e5, 9.22e6)` $\to$ new `(2.97e4 / 3.52e4 / 3.74e4)`, `(2.93e5 / 3.41e5 / 3.59e5)`, `(7.83e6 / 8.49e6 / 8.70e6)`.
  - **3D Green's function positivity:** Removing $+h\mathbf{L}_{\rm rd}$ removes the artificial factor-of-$2\times$ discrepancy between centered and upwind ceilings seen in Revision 1 (`70.6 vs 139.2` in M87\*); finite 3D slab thickness $H = h R$ naturally regularizes the Biot–Savart boundary singularity and guarantees strict positivity $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ at every cell for both `3D_mid` and `3D_avg`, bringing centered and upwind ceilings within $< 10\%$ across 5.5 radial decades ($\le 3\%$ on compact/thin domains). Thin-disk ceilings on $[2, 2000]\,r_g$ remain strictly sub-MAD across all operators ($\le 0.86$ at $h=0.03$, $\le 2.58$ at $h=0.10$ for $f=1$; $\le 1.05$ and $\le 6.56$ even at $f=2, s=0.5$).
  - Cyclic dynamo-wave AC/DC collapse ($P_{\rm dyn} = 10\,P_{\rm orb}$): old $126\times$ ($71.0\% \to 0.56\%$) at $f=1$ and $425\times$ at $f=2$ $\to$ new $161\times$ thin ($62.3\% \to 0.39\%$) / $203\times$ 3D-mid ($70.1\% \to 0.35\%$) at $f=1$, and $801\times$ thin ($91.0\% \to 0.11\%$) / $757\times$ 3D-mid ($87.2\% \to 0.12\%$) at $f=2$.
- **Block 5 (Turbulent PR battery BVP):** Removing $+h\mathbf{L}_{\rm rd}$ increases dimensionless $\tilde{\psi}(2 r_g)$ modestly from `0.387–0.391` to `0.430–0.767` (thin) / `0.416–0.620` (3D-mid), keeping $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD}$ at baseline $f=1$ ($f=2$ thin cap) $\le 4.36\times 10^{-7}$ ($4.71\times 10^{-7}$) in BHXRBs, $\le 1.65\times 10^{-10}$ ($1.79\times 10^{-10}$) in Eddington quasars ($\le 1.51 / 1.63\times 10^{-10}$ at $0.3\,\dot{M}_{\rm Edd}$), $\le 2.89\times 10^{-16}$ ($3.00\times 10^{-16}$) in Sgr A\*, and $\le 7.06\times 10^{-16}$ ($7.32\times 10^{-16}$) in M87\*. Ideal mass cutoffs ($1.124\times 10^7\,M_\odot$ Salpeter, $5.111\times 10^8\,M_\odot$ Hubble) and Vyas & Pe'er (2026) $10\,M_\odot$ cross-check ($\langle B_p\rangle = 1.84\times 10^3\,\text{G}$, $\Phi(1\,\text{s})/\Phi_{\rm MAD} = 7.50\times 10^{-6}$) are unaffected by $+q h$ and remain exact.

---

## Response to Reviewer Request 3: Full Synchronization of Issue #11482 Text and Repository `README.md`

**Reviewer request:** Update the issue text to match the revised materials: the comparison table still claims machine-precision coexistence of SANE and wind-locked MAD solutions and an invariant $C_{\rm dyn} = 0.3155$ with $4.6\%$ spread, and `Which open part` still refers to verifying the wind-locked hysteresis loop, all of which the revision withdraws.

**Audit of stale text currently live on GitHub issue `#11482` and `TianyuCodings/physics-commons-solutions`:**
1. **Issue Title:** Currently `[PC-82] Solution: Critical exponent and thickness-dependent bounds for magnetic flux transport in magnetically arrested accretion` — says `Solution:` instead of `Partial result:` (inconsistent with `### Claim: partial result`).
2. **`### Which open part does this address?`:** Still contains Revision 0 text citing withdrawn `C_dyn ~ 0.3155`, `\kappa_\phi`, and `direct time-dependent global 3D GRMHD verification of the thin-disk wind-locked hysteresis loop over viscous timescales at h <= 0.05`.
3. **`### Earlier submissions this builds on` + `### Quantitative Advance Beyond the 2025–2026 Published Literature`:** Still contains the Revision 0 table claiming $\mathcal{R} = \mathcal{K}(q) + q h$, Prandtl floor $(5-2s)/6$, M87\* `236 uG`, machine-precision (`< 2.5e-15`) coexistence of SANE and wind-locked MAD solutions over $\beta_{\rm visc} \in [200, 500]$, and invariant `C_dyn = 0.3155 (4.6% spread)` (and is also truncated mid-row in the live issue body).
4. **`### Result`:** Still contains Revision 1 text (truncated mid-item 1 in the live issue body) asserting $\mathcal{R} = \mathcal{K}(q) + q h$ and its Prandtl floor $(5-2s)/6$.
5. **`### Sources used`:** Truncated at entry 15 and still displays the stale Revision 0 automated mismatch note for `arXiv:1505.03754` (NGC 1275), even though Russell et al. (2015) was corrected to `arXiv:1504.07633` and all 27 sources have been directly opened and verified.
6. **Top-level `PC-000082/README.md` on `TianyuCodings/physics-commons-solutions`:** Still contains Revision 0 verbatim (claiming wind-locked MAD bistability, `C_dyn = 0.3155` invariance, $\mathcal{R} = \mathcal{K}(q) + q h$, and GX 339-4 hard-state dynamo success).

---

## Required GitHub Issue & Repository Sync

Apply the following exact drop-in replacements to **GitHub issue `#11482`** and the **`TianyuCodings/physics-commons-solutions`** repository before closing Revision Round 2:

> **Repository Sync Action (Mandatory):**
> 1. Replace the top-level `PC-000082/README.md` in `TianyuCodings/physics-commons-solutions` with `submission/README.md` (included in this revision).
> 2. Update `PC-000082/submission/SOLUTION.md`, `PC-000082/submission/verify.py`, `PC-000082/submission/CHANGES.md`, `PC-000082/submission/README.md`, and regenerate `PC-000082/verify_output.txt` by running `python3 submission/verify.py`.
> 3. Update the `### Materials` commit SHA link in issue `#11482` to the new pinned commit hash.

### Drop-In Replacement: Issue Title

```text
[PC-82] Partial result: 2D/3D finite-thickness magnetic flux-transport bounds, in-situ MRI dynamo closures, and radiation-battery limits in MAD accretion
```

### Drop-In Replacement: `### Which open part does this address?`

```markdown
### Which open part does this address?

PC-000082 asks where the coherent large-scale poloidal magnetic flux sustaining a MAD originates, requiring criteria for (i) when external field advection supplies MAD flux and (ii) when internal disk dynamos organize coherent poloidal flux near the black hole.

We prove analytical criteria for external advection—the first-order 2D/3D finite-thickness flux-bowing dispersion theorem, an all-orders Sturm–Liouville spherical $\mathrm{Rm}_r$ floor, the MAD critical exponent $\Delta$, and an exact solenoidal coherence bound—alongside radiation-battery flux caps, a 3-run MRI dynamo closure (arXiv:2610.37758) with 3D-regularized strictly positive Green's-function ceilings and cyclic-wave attenuation, and an unclipped breakdown analysis for constant-$\dot{M}$ thin-disk wind-locked MAD equilibria. Open for a full microscopic solution are 3D GRMHD/kinetic derivations of $(\mathcal{P}_m, f_{\rm vert}, C_{\rm dyn})$, dynamical vertical-structure $O(h)$ effects ($v_{DB}$) at finite inclination, nonlinear loop trapping in compact hot flows, and long-duration 3D GRMHD tests of thin ($h \lesssim 0.05$) MAD formation.
```

### Drop-In Replacement: `### Earlier submissions this builds on` (Truncation-Safe, `< 2200` Chars)

```markdown
### Earlier submissions this builds on

None. GitHub search of `OpenRSI-Foundation/physics-commons` for `[PC-82]` / `PC-000082` found **zero earlier accepted submissions** (only #11482 under revision).

#### Quantitative Advance Beyond Literature (Revision Round 2)

| Aspect | Published Record (through Dec 2026) | Advance Here |
| :--- | :--- | :--- |
| **External transport & 2D/3D thickness** | LPP94; Guilet & Ogilvie (2012–14), Okuzumi+ (2014) thin-sheet $B_z\propto R^{-q}$ (GO adding $v_{DB}$); Cao (2011), Li & Cao (2024), Ma+ (`2609.27326`) numerical 3D BVP. | **Withdraws $+qh$.** Proves 2D/3D law $\mathcal{R}=\mathcal{K}(q)+c_{\rm struct}[p](2-q)\mathcal{K}(q)^2 h+O(h^2)$ ($c_{\rm struct}=\frac{18}{35},\frac{2}{3},\frac{2\sqrt{2}}{\pi},1,\frac{2}{\sqrt{\pi}}$; $c_{\rm mid}=\frac{1}{2}$), all-orders floor $\sup_\theta\mathrm{Rm}_r\ge\frac{q(3-q)}{2-q}$, solenoidal bound $f_{\rm coh}\le\min(1,1.1720(\ell_\Phi/R)^{3/2})$, and M87\* $B_{\rm crit}^{\rm tang}=13.1/78.7/139\,\mu\text{G}$. |
| **Thin-disk winds** | Cao & Spruit (2013); Scepi+ (2024). | **Withdrawn wind-locked MAD.** Unclipped BVP ($\text{err}<10^{-11}$) confirms SANE ($\phi_{\rm BH}\le 0.0080$) and rules out physical ($\beta_z\ge 1,|v_r|<v_K$) wind-locked MADs. |
| **MRI dynamo** | Liska+ (2020); Jacquemin-Ide+ (`2610.37758`: MAD only at $h=0.3$, extrapolated $t_{\rm MAD}$ at $h=0.2,0.1$; `2612.27359`: $10\,P_{\rm orb}$ waves). | 3-run closure ($C_{\rm dyn}=0.2895$, $27\text{--}45\%$ spread, $2.0\text{--}2.4\times$ residuals); 3D $\mathcal{G}_\psi>0$ ceilings ($\le 1.05$ at $h=0.03$, GX 339-4 Hard $[2,50]\,r_g$: $5.2\text{--}11.5\ll 50$); $161\text{--}203\times$ ($f=1$) / $757\text{--}801\times$ ($f=2$) wave drop. |
| **Radiation batteries** | Contopoulos & Kazanas (1998); Vyas & Pe'er (`2602.01097`: ideal shear $B_\phi\sim 10^7\text{--}10^8\,\text{G}$ at $10\,M_\odot$). | Mass-independent $\dot{\Phi}_0=5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, $t_{\rm MAD}^{\rm PR,min}\propto M^{3/2}$ cutoffs ($1.12\times 10^7 / 5.11\times 10^8\,M_\odot$), turbulent caps $\le 4.36\times 10^{-7}$ ($f=1$; $4.71\times 10^{-7}$, $f=2$) to $7.32\times 10^{-16}$. |
```

### Drop-In Replacement: `### Result` (Truncation-Safe Issue Summary, `< 3300` Chars; Full Version in `submission/SOLUTION.md`)

```markdown
### Result

In axisymmetric flux transport (LPP94; Cao 2011; GO12–14; Okuzumi+ 2014; Ma+ 2026; $P_m=\nu/\eta=3$, `2510.25842`; $\phi_{\rm MAD}=50$ thick/$20$ thin; baseline **$f_{\rm vert}=|v_\psi|/|v_R|=1$**, sensitivity $f=2$), we **withdraw** the wind-locked MAD branch and $R=K(q)+qh$ (plus $(5-2s)/6$ floor), establishing five results (`submission/SOLUTION.md`):

1. **Thin-Sheet Cancellation, 2D/3D Dispersion, Spherical Floor & Solenoidal Bound:** By Okuzumi+ (2014, Eqs. 6,12,16), Biot–Savart acts on $K_\phi=(c/2\pi)B_R(H)-(c/4\pi)\partial_R\!\int_{-H}^H B_z\,dz$ while $B_R^{\rm vac}(H)=[K(q)-qh+O(h^2)]B_z(0)$, cancelling $+qh$ to leave $R=K(q)$ ($K(q)K(2-q)=1$, no floor; $h_{\rm crit}^{\rm thin}=0.3174/0.2554/0.2222$ at $s=0/0.3/0.5$). Both 2D wedge PDE ($v_\theta=0$) and 3D slab Biot–Savart cancel radial diffusion across the boundary, yielding $R(q,h;p)=K(q)+c_{\rm struct}[p](2-q)K(q)^2 h+O(h^2)$, $c_{\rm struct}=\int_0^\infty[1-P_1^2]du=0,18/35,2/3,2\sqrt{2}/\pi,1,2/\sqrt{\pi}$ ($c_{\rm mid}=1/2$), verified to $\le 4\times 10^{-4}$ by 3D BVPs (omitting GO's opposite-sign $v_{DB}$). By Rayleigh quotient, radial ($v_\theta=0$, constant-$q$) flows obey $\sup_\theta{\rm Rm}_r\ge q(3-q)/(2-q)$ for all $h>0$, giving floor $P_m f_{\rm vert}>35/18,209/135,4/3$ and $h_{\rm crit}(s=0)=0.3943/0.4307/0.4639/0.4861$ (3D-mid/3D-avg/2D-slab/2D-Gauss). Flux scales as $(r_{\rm out}/r_{\rm in})^\Delta$ ($\Delta=q-5/4+s/2$); isotropic $\nabla\cdot{\bf B}=0$ fields obey $f_{\rm coh}\le\min(1,1.1720(\ell_\Phi/R)^{3/2})$.
2. **Wind-BVP (Withdrawn):** Unclipped Eqs. (18,22) without $+hL_{\rm rd}$ ($\text{err}<10^{-11}$) confirm SANE ($\phi_{\rm BH}\le 0.0080$) and unphysical upper root ($\beta_{z,\min}\le 3.1\times 10^{-4},|v_r|/v_K\ge 391$).
3. **MRI Dynamo & Waves:** 3 runs (`2610.37758`) give $C_{\rm dyn}=0.3082,0.2440(0.1992),0.3227$ (3-run $0.2895$, $27\text{--}45\%$ spread, $2.0\text{--}2.4\times$ residuals; $\beta_p\propto h^{-4},\alpha_\nu\propto h^2$). 3D slab gives $G_\psi>0$ ($<10\%$ c/u gap), capping thin disks at $\phi_{\rm dyn}\le 0.86/2.58$ ($h=0.03/0.10,f=1$; $\le 1.05/6.56,f=2$). Waves (`2612.27359`) drop $161\text{--}203\times$ ($f=1$) / $757\text{--}801\times$ ($f=2$) from $h=0.3$ to $0.1$.
4. **Radiation Batteries:** $\dot\Phi_0=5.895\times 10^{17}\,{\rm G\,cm^2/s}$ gives $t_{\rm MAD}^{\rm PR,min}\propto M^{3/2}$ cutoffs $1.12\times 10^7$ (Salpeter) and $5.11\times 10^8\,M_\odot$ (Hubble); Vyas & Pe'er (`2602.01097`, $10\,M_\odot$) gives $\langle B_p\rangle=1.84\times 10^3\,{\rm G}$ ($\Phi/\Phi_{\rm MAD}=7.5\times 10^{-6}$); turbulent caps $\le 4.36\times 10^{-7}$ ($4.71\times 10^{-7},f=2$) to $7.32\times 10^{-16}$.
5. **Benchmarks ($f=1$, thin/3D-mid/3D-avg):** **M87\*** ($100\,\mu{\rm G},\ell_\Phi=0.3r_B$): $B_{\rm crit}^{\rm tang}=13.1/78.7/139\,\mu{\rm G}$ (thin/3D-mid pass; 3D-avg needs $f\ge 1.040$ or $\ell_\Phi\ge 0.374r_B$; $f=2$: $0.25\text{--}0.92\,\mu{\rm G}$); dynamo passes ($97\text{--}705$). **Sgr A\*** ($2\,{\rm mG}$): both pass ($0.091/0.517/0.900\,{\rm mG}$; $88\text{--}598$). **GX 339-4 Hard** ($[2,50]r_g$): dynamo fails ($5.2\text{--}8.8$; $f=2$: $8.3\text{--}11.5\ll 50$); external needs $\beta\lesssim 0.94\text{--}3.46$. **Soft/Quasar** ($h=0.03$): all fail ($\Delta=-1.11,\phi_{\rm dyn}\le 0.83$).
```

### Drop-In Replacement: `### Sources used` (Cleaning Up Stale `arXiv:1505.03754` Note & Truncation)

Replace `### Sources used` in issue `#11482` with the complete 27-entry `## Sources` list from `submission/SOLUTION.md` (which corrects Russell et al. 2015 to `arXiv:1504.07633`, removes the obsolete NGC 1275 mismatch note, adds directly opened `Cao (2011)` [`arXiv:1105.6142`] and `Li & Cao (2024)` [`arXiv:2411.18258`], and contains exclusively sources opened and verified in full).
