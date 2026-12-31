# Revision 1 Changes — PC-006551 (GitHub Issue #11838)

This document summarizes every change made in Revision 1 of **PC-006551** in direct response to the three reviewer requests on `OpenRSI-Foundation/physics-commons#11838` (comment `8170874661`), plus citation/formatting fixes to ensure clean GitHub issue synchronization and automated arXiv metadata checks.

---

## Point-by-Point Response to Reviewer Requests

### Reviewer Request 1: Reframe $T \to 0$ collapse times as harmonic single-mode model estimates (NOT strict/universal real-crystal upper bounds)

> *"1. Please present the T to 0 collapse times (such as 4.7 to 5.5 fs) as model estimates rather than strict or universal upper bounds, or prove that they bound the lifetime in the real crystal, since Eqs. (12) and (13) hold for a single exact inverted parabola with a harmonic imaginary frequency and neglect anharmonicity and mode coupling."*

**How addressed (`SOLUTION.md`, `verify.py`, `README.md`):**
- Removed all claims describing Eqs. (12)–(13) as a `"strict upper bound"`, `"universal upper bound"`, `"universal T=0 t_Heis"`, or `"T -> 0 quantum spinodal collapse lifetime bound"` for the real crystal. Renamed $t_{\mathrm{Heis}}$ to $t_{\mathrm{opt}}(\gamma)$ (the optimal stationary-width spreading time *within* the idealized 1D exact inverted-parabola model).
- Explicitly stated in `## Result`, `## Which open part`, `## Derivation` (Section 4.1–4.2), `## Verification`, `## Comparison with known results`, and `README.md` that $4.68\text{–}5.51\text{ fs}$ (and $4.15\text{–}5.11\text{ fs}$ at $\sigma_0 = 0.20\text{ \AA}$) are **single-mode harmonic inverted-parabola model estimates**, NOT strict or universal upper bounds for the real anharmonic crystal.
- Added Section 4.2 in `SOLUTION.md` and Section 4B in `verify.py` analyzing four physical mechanisms that invalidate Eq. (13) as a real-crystal upper bound (quartic/higher-order anharmonicity, multi-mode phonon coupling/dissipation, finite-amplitude departure over $\Delta q = 0.50\text{ \AA}$, and non-stationary decompression $\langle qp+pq\rangle_0 \neq 0$), citing the first-principles precedent of Monacelli et al. (`arXiv:2202.05740` p. 22, where $P6_2/c$ hydrogen has four degenerate harmonic imaginary modes $>2000i\text{ cm}^{-1}$ stabilized by quantum anharmonicity) and Geng (`arXiv:2211.14474`).
- Added an **illustrative 1D Landau-quartic toy TDSE counterexample** (explicitly labeled as not a DFT potential of metallic H) in `verify.py` (Section 4B) showing that while $\alpha = 0$ reproduces Eq. (12) to $< 0.005\text{ fs}$ (with linear crossing interpolation, norm conservation $< 10^{-11}$, periodic boundary probability $< 10^{-8}$, and $L=8\text{–}12\text{ \AA}$ / $\Delta t = 0.05\text{–}0.01\text{ fs}$ grid convergence to $< 10^{-4}\text{ fs}$), adding a positive quartic term $V(q) = -\frac{1}{2}\mu\gamma^2 q^2 + \frac{1}{4}\alpha q^4$ ($\alpha = 18.57\text{ eV/\AA}^4$, calibrated to $q_{\min} = 0.60\text{ \AA} > \Delta q$ and well depth $V_{\min} = -0.60\text{ eV/pair} = -0.30\text{ eV/H}$ at $1900\text{ cm}^{-1}$) **already exceeds** Eq. (13)'s $t_{\mathrm{opt}}$ at $1900\text{ cm}^{-1}$ ($5.49 > 4.68\text{ fs}$) and $1500\text{ cm}^{-1}$ ($8.97 > 5.51\text{ fs}$, and still $6.74 > 5.51\text{ fs}$ when $\alpha = 11.58\text{ eV/\AA}^4$ keeps $q_{\min} = 0.60\text{ \AA}$ strictly downhill over $[0, \Delta q]$), and **completely arrests/bounds** the wavepacket ($\max\sqrt{\langle q^2(t)\rangle} = 0.20\text{–}0.30\text{ \AA} < 0.50\text{ \AA}$) for $|\tilde{\nu}_{\mathrm{imag}}| \le 1000\text{ cm}^{-1}$.
- Added displacement-threshold sensitivity ($\Delta q \in \{0.40, 0.50, 0.60\}\text{ \AA}$) in both `SOLUTION.md` and `verify.py`.

---

### Reviewer Request 2: Correct the erroneous `"<= 11 fs everywhere below the spinodal"` claim and evaluate Eq. (13) to $|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$

> *"2. Please correct the statement that collapse takes at most 11 fs whenever the local pressure is below the spinodal, because your own Eq. (13) gives about 15.8 fs at 200 cm^-1 and tends to about 19.8 fs as the imaginary frequency goes to zero, which is also where the quadratic model is least reliable."*

**How addressed (`SOLUTION.md`, `verify.py`, `README.md`):**
- Removed the erroneous `"Immediate <= 11 fs spinodal collapse if P_local drops below 200-250 GPa"` entry from the Section 5 diagnostic table and removed the misleading `"<= 10.8 fs even at 500 cm^-1 near the spinodal"` summary claim.
- Derived the exact analytical $\gamma \to 0^+$ limit of Eq. (13) in new Eq. (14):
  $$\lim_{\gamma \to 0^+} t_{\mathrm{opt}}(\gamma) = \frac{\mu\,\Delta q^2}{\hbar} = \frac{m_p\,\Delta q^2}{2\hbar} = 19.83\text{ fs} \quad (\Delta q = 0.50\text{ \AA},\; \sigma_0^* = \Delta q/\sqrt{2} = 0.354\text{ \AA}),$$
  identifying it physically as the free-particle quantum ballistic wavepacket spreading time on a flat potential $V \equiv 0$ (with fixed-$\sigma_0 = 0.20\text{ \AA}$ limit $t_{\mathrm{ZPM}}(0^+) = \frac{2\mu\sigma_0}{\hbar}\sqrt{\Delta q^2 - \sigma_0^2} = 14.54\text{ fs}$).
- Extended the Section 4.1 table and `verify.py` Section 4A down to $200$, $100$, $10$, and $1\text{ cm}^{-1}$ (`t_opt = 15.81 fs` at $200\text{ cm}^{-1}$, `18.33 fs` at $100\text{ cm}^{-1}$, `19.81 fs` at $10\text{ cm}^{-1}$, converging to `19.826 fs` at $1\text{ cm}^{-1}$, asserted directly in `verify.py`).
- Explicitly flagged in `## Result`, Section 4.1, Section 4.2, and Section 5 that the near-spinodal regime ($|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$) is precisely where the quadratic inverted-parabola model is **least reliable and breaks down**, because vanishing quadratic curvature leaves cubic/quartic anharmonicity in control (explicitly demonstrated by the bounded TDSE states at $500, 200, 0\text{ cm}^{-1}$).

---

### Reviewer Request 3: State diamond-capsule bounds (Theorems 4A, 4B) and outer-wall Raman red shift as explicitly conditional on their assumptions

> *"3. Please state the diamond-capsule bounds and diagnostics as conditional on their assumptions: Theorems 4A and 4B depend on an assumed strength criterion (Tresca with a pure-shear ideal strength and a tensile limit), so they are not constitutive-independent, and the outer-wall Raman red shift uses assigned hoop tensions (92.4 GPa at the strength limit, or 45 GPa), whereas a thick shell has a mean hoop tension P r1^2/(r2^2 - r1^2) that tends to zero."*

**How addressed (`SOLUTION.md`, `verify.py`, `README.md`):**
- **Part 3a (Conditional strength criteria in Theorems 4A & 4B and Section 3):**
  - Removed all occurrences of `"constitutive-independent"` applied to Theorems 4A and 4B (and removed `"universal elastic ceilings"` in Section 3.1).
  - Replaced with `"strength-criterion-conditional Cauchy-equilibrium autofrettage bounds"`, explicitly distinguishing **path-independence** (independence of elastic/plastic deformation history) from **failure-criterion dependence** (explicit dependence on spherical equilibrium, Tresca $c_y = 2$ vs. von Mises $c_y = \sqrt{3}$, calibration of $\tau_{\mathrm{ideal}}(p)$ to DFT-PBE pure-shear $(111)[11\bar{2}]$ ideal strength from `arXiv:1810.11775` plus its continuation above $160\text{ GPa}$, and the assumed tensile limit $\sigma_T$).
  - Added full **criterion-sensitivity quantification** in Section 3.4 and `verify.py` Section 3E comparing Tresca vs. pure-shear-calibrated von Mises and $\sigma_T \in \{30.0, 92.4, 126.0\}\text{ GPa}$ (e.g., at $500\text{ GPa}$, Tresca `concave+tan`/`const PBE` gives $r_2/r_1 \ge 3.15\text{–}4.20$, $V_s/V_c \ge 30.3\text{–}73.1\times$, while von Mises tightens this to $3.48\text{–}4.99$, $41.1\text{–}123.5\times$; $\sigma_T = 126.0\text{ GPa}$ gives $24.7\times$, whereas defective $\sigma_T = 30.0\text{ GPa}$ gives $104.5\times$).
- **Part 3b (Thick-shell mean hoop tension $\to 0$ and conditional outer-wall Raman red shift):**
  - Derived and verified numerically (by radial quadrature to $< 10^{-4}\text{ GPa}$ in `verify.py` Section 3E) the two **genuinely constitutive-independent** global equilibrium averages in Eq. (10a):
    $$\langle\sigma_{\theta\theta}\rangle_A = P_{\mathrm{local}}\frac{r_1^2}{r_2^2 - r_1^2} \xrightarrow{r_2/r_1 \to \infty} 0, \qquad \langle\sigma_m\rangle_V = P_{\mathrm{local}}\frac{r_1^3}{r_2^3 - r_1^3} = P_{\mathrm{local}}\frac{V_{\mathrm{cav}}}{V_{\mathrm{shell}}} \xrightarrow{r_2/r_1 \to \infty} 0.$$
  - Explicitly clarified in Section 5 (and `verify.py` Section 5B–5D) that the previously quoted outer-wall red shifts ($\omega = 1085.2\text{ cm}^{-1}$ at $\sigma_{\theta\theta} = 92.4\text{ GPa}$, $p = -61.6\text{ GPa}$, and $\omega = 1232.0\text{ cm}^{-1}$ at $\sigma_{\theta\theta} = 45.0\text{ GPa}$, $p = -30.0\text{ GPa}$) rely on **assigned high outer-wall hoop tensions** (realized only at a minimal-thickness strength-saturated outer wall), evaluate only the **hydrostatic-equivalent triplet centroid** (neglecting non-hydrostatic deviatoric $F_{2g}$ singlet–doublet splitting), and for $p = -61.6\text{ GPa}$ ($V/V_0 = 1.2225$) extrapolate beyond Kunc et al.'s $+10\%$ expansion range (`cond-mat/0304692`).
  - Added a complete thick-shell scaling table in Section 5 (and `verify.py` Section 5C) over $r_2/r_1 \in [2.15, 20.0]$ showing $\langle\sigma_{\theta\theta}\rangle_A \to 0$, $\langle\sigma_m\rangle_V \to 0$, and outer-wall/whole-shell Raman red shifts vanishing to $-0.1\text{ to }-0.2\text{ cm}^{-1}$ at $r_2/r_1 = 20$ — explicitly stating that **an absent outer-surface red shift does not rule out high internal confinement pressure in a thick shell**.
  - Contrasted this with **thick-shell-robust** observables: direct diffraction of atomic H volume $V_{\mathrm{H}}$ (`arXiv:1010.3392`) and confocal **inner-wall** ($r \to r_1^+$) diamond $F_{2g}$ Raman blue shifts (where $\sigma_{rr}(r_1) = -P_{\mathrm{local}}$ is independent of $r_2/r_1$, and conditional on Tresca/von Mises shear criteria, $p(r_1)$ remains large for arbitrarily thick shells: $+201\text{ to }+315\text{ cm}^{-1}$ at $250\text{ GPa}$; $+528\text{ to }+664\text{ cm}^{-1}$ at $500\text{ GPa}$).

---

### Additional Citation, Formatting, and Sync Fixes

- **Official arXiv title match (`arXiv:2511.17868`):** Corrected `"nanotubes/nanospheres"` to the official arXiv API title `"Appraising the absolute limits of nanotubes and nanospheres to preserve high-pressure materials"` so automated arXiv checks pass cleanly.
- **Exact citation precision (`arXiv:2405.06416`):** Corrected `"~5-7 GPa with H functionalization"` to `"~7 GPa in few-layer graphene under water functionalization and substrate-induced biaxial strain"` matching `2405.06416.pdf` pp. 1–2, 9.
- **Equation numbering preservation:** Numbered the new global equilibrium averages as Eq. (10a) so that Eqs. (12)–(13) retain their exact original numbering from Revision 0.
- **GitHub issue character-limit compliance:** In Revision 0, `Result`, `Which open part`, and `Earlier submissions` exceeded GitHub intake truncation limits (`3,500`, `1,500`, and `2,500` chars). In Revision 1, `## Result` is **3,160 chars** (`< 3,200`), `## Which open part` is **1,309 chars** (`< 1,450`), `## Comparison with known results` is **2,073 chars** (`< 2,350`), and line 1 of `## Claim` is cleanly `partial result`.
- **Additional physics, precision, and citation audit fixes:**
  - Fixed a Born–Oppenheimer stiffness bug in the Deuterium classical $10\text{ K}$ comparison (`verify.py` Sec. 4A, `SOLUTION.md` Sec. 4.1): using isotope-independent $k_{\mathrm{ref}} = \mu_{\mathrm{H}}(2\pi c\cdot 1500\text{ cm}^{-1})^2 = 66.74\text{ N/m}$ gives $\sigma_{\mathrm{cl}}(10\text{ K}) = 0.0144\text{ \AA}$ (also fixing the `0.03 A` prose typo in Sec. 4.2) and exact $\sqrt{2}$ classical scaling $t_{\mathrm{cl}}(\mathrm{D}) = 21.23\text{ fs}$ (was `22.96 fs`).
  - Aligned nanotube overestimate range in Sec. 1.2 (`6.8–8.1×`, matching `1004.1849` Fig. 4B and `## Result`), added elastic-peak $c_1 = 2.36\text{–}2.51\text{ \AA}$ and nearest-neighbor pair $C_{33}$ precision in Sec. 2.2, noted conservative clamping of $\tau_{\mathrm{ideal}}(p)$ for $p < 0$ in Sec. 3.4, fixed the Roundy & Cohen (2001) citation note in `## Sources` (not in `1810.11775` Table 2), and ensured all 24/24 arXiv IDs in `## Sources` (`0705.2418`, `1604.00086`, `1607.00572`, `2111.07985`) are explicitly cited in-text.
- **`verify.py` runtime optimization:** Replaced finite-difference KC derivative and inner `brentq` in Section 3C with exact analytical KC derivative and analytical Newton solver (preserving full numerical parity to $\le 10^{-8}$), cutting total runtime from `20.6 s` to **`7.2 s`** even after adding the TDSE convergence, boundary-leakage, and criterion-sensitivity suites.

---

## Summary Table of Old vs. New Numbers and Framing

| Topic | Revision 0 (Old) | Revision 1 (New) |
|---|---|---|
| $T\to 0$ collapse at $0\text{ GPa}$ ($1500\text{–}1900\text{ cm}^{-1}$) | `"strict / universal upper bound"` $t_{\mathrm{Heis}} \le 4.68\text{–}5.51\text{ fs}$ | **Single-mode harmonic model estimate** $t_{\mathrm{opt}} = 4.68\text{–}5.51\text{ fs}$ ($4.15\text{–}5.11\text{ fs}$ at $\sigma_0=0.20\text{ \AA}$); illustrative Landau-quartic TDSE gives $5.49\text{–}8.97\text{ fs}$ ($6.74\text{ fs}$ at fixed $q_{\min}=0.60\text{ \AA}$; all $> t_{\mathrm{opt}}$) |
| Near-spinodal collapse ($P < P_{\mathrm{spinodal}}$) | `"Immediate <= 11 fs spinodal collapse if P_local drops below 200-250 GPa"` (`<= 10.8 fs` at $500\text{ cm}^{-1}$) | **Removed `<= 11 fs` claim.** Eq. (13) gives $10.77\text{ fs}$ ($500\text{ cm}^{-1}$), **$15.81\text{ fs}$** ($200\text{ cm}^{-1}$), **$18.33\text{ fs}$** ($100\text{ cm}^{-1}$), and exact limit $\mu\Delta q^2/\hbar = \mathbf{19.83\text{ fs}}$ ($\gamma\to 0^+$), where quadratic model breaks down (TDSE w/ quartic is **bounded** for $\le 1000\text{ cm}^{-1}$) |
| Diamond autofrettage bounds (Theorems 4A, 4B) | `"Constitutive-independent Cauchy-equilibrium autofrettage bounds"` (Tresca only) | **Strength-criterion-conditional** (path-independent, conditional on assumed shear/tensile criterion): at $500\text{ GPa}$, Tresca $r_2/r_1 \ge 3.15\text{–}4.20$ ($V_s/V_c \ge 30.3\text{–}73.1\times$) vs. **von Mises** $3.48\text{–}4.99$ ($41.1\text{–}123.5\times$); $\sigma_T = 126\text{ GPa} \to 24.7\times$, $\sigma_T = 30\text{ GPa} \to 104.5\times$ |
| Outer-wall diamond $F_{2g}$ Raman red shift | Unqualified `"Outer wall red-shifted to ~1085-1232 cm^-1"` | **Conditional on assigned outer tension** ($92.4\text{ GPa} \to 1085.2\text{ cm}^{-1}$, $V/V_0=1.223$ past Kunc $+10\%$ range; $45\text{ GPa} \to 1232.0\text{ cm}^{-1}$). Exact thick-shell averages $\langle\sigma_{\theta\theta}\rangle_A = P r_1^2/(r_2^2-r_1^2) \to 0$ and $\langle\sigma_m\rangle_V = P r_1^3/(r_2^3-r_1^3) \to 0$ (e.g., at $500\text{ GPa}, r_2/r_1=20$: $1.25\text{ GPa}, 0.06\text{ GPa}, \Delta\omega_V = -0.2\text{ cm}^{-1}$). Inner-wall blue shift ($+201\text{ to }+664\text{ cm}^{-1}$, shear-criterion conditional) & H diffraction remain thick-shell-robust |
| `arXiv:2511.17868` title | `"...nanotubes/nanospheres..."` | `"...nanotubes and nanospheres..."` (exact arXiv API title) |
| `arXiv:2405.06416` onset | `"~5-7 GPa with H functionalization"` | `"~7 GPa in few-layer graphene under water functionalization and substrate-induced biaxial strain"` |
| `verify.py` runtime | `20.55 s` | **`7.2 s`** (offline from `/tmp`, `env -i`, `python3 -I -W error`, exit `0`) |

---

## Updated GitHub Issue & Repository Fields

The blocks below are ready to paste directly into GitHub issue `#11838` and `PC-006551/README.md` (character counts verified below all GitHub intake truncation limits).

### Updated Title

```text
[PC-6551] Solution: Corrected nanoconfinement bounds (4.9-8.1x lower, 32-186 layers), conditional diamond-capsule limits, and harmonic collapse estimates for metallic hydrogen
```

### Updated `Which open part` (1,309 chars; limit 1,500)

```markdown
Physics Commons problem **PC-6551** poses (a) an experimental recovery problem — producing and verifying solid atomic metallic hydrogen at ambient external pressure — and (b) a quantitative bounding and diagnostic problem: *"Measure or bound the lifetime and the pressure in the hydrogen. This would distinguish a metastable atomic phase at low local pressure from an atomic phase that remains compressed by confinement."*

This submission **does not** resolve experimental recovery and **does not** rule out undiscovered ambient-pressure atomic polymorphs outside existing DFT/AIRSS searches. It addresses the **theoretical bounding and diagnostic part** by: (1) correcting $4.9\text{–}8.1\times$ mathematical and kinematic errors in the `[progress]` bound of Xu et al. (`arXiv:2511.17868`), (2) establishing un-prestressed elastic/rebound ceilings and **strength-criterion-conditional** Cauchy-equilibrium autofrettage bounds for graphitic and diamond capsules, (3) providing single-mode $T \to 0$ harmonic inverted-parabola collapse estimates (with explicit anharmonic and near-spinodal breakdown analysis) reconciling `1611.02593`, `1705.04900`, and `1709.05300`, and (4) specifying thick-shell-aware experimental diagnostics distinguishing low-pressure metastability from confinement-compressed atomic H.
```

### Updated `Earlier submissions` (2,073 chars; limit 2,500)

```markdown
- **Earlier Physics Commons submissions:** None prior to issue `#11838`.
- **Xu et al. (`arXiv:2511.17868`, ACS AMI 2025, `[progress]`):** Xu et al. claimed monolayer graphene limits of $315/r$ GPa (sphere) and $258/r$ GPa (tube), concluding 4–9 layers confine an $r_1=4$ nm sample at 250–500 GPa. Our exact virtual-work audit lowers monolayer bounds by **4.9–6.1×** (spheres) and **6.8–8.1×** (tubes), raising Eq. (19) counts to **32–186 layers** (234–296 at 577 GPa), while anisotropic and nonlinear Kolmogorov–Crespi un-prestressed onions saturate below **62–91 GPa** (and diamondize above $\sim 15$ GPa).
- **Zeng et al. (*Nature* 2022) and 3D diamond capsules:** Zeng et al. retained Ar at 22.0 GPa in diamond capsules. Our isotropic, 3D cubic-anisotropic, TOEC hyperelastic, and EOS elastic-rebound models show why un-prestressed ideal diamond capsules face both strength ceilings (105–129 GPa, conditional on DFT shear criteria) and unloading-rebound ceilings (113–118 GPa from 500–577 GPa) strictly below $P_{\mathrm{spinodal}} \approx 200\text{–}250$ GPa. Above this ceiling, we derive strength-criterion-conditional autofrettage bounds (Tresca and von Mises with $\tau_{\mathrm{ideal}}(p)$) and exact thick-shell equilibrium averages showing why outer-wall Raman red shifts vanish as $r_2/r_1 \to \infty$ while inner-wall blue shifts remain diagnostic.
- **Unconfined atomic H studies (`1010.3392`, `1611.02593`, `1705.04900`, `1709.05300`, `2202.05740`, `2209.05571`):** Tenney et al. and Ackland established the 200–250 GPa spinodal and classical 10 K AIMD collapse ($\sim 15\text{–}38$ fs); Ferreira et al. lost their cryogenic sample at extrapolated 113–84 GPa. Our single-mode harmonic model estimates $T \to 0$ pairing scales of 4.7–5.5 fs at 0 GPa (15.8 fs at 200 $\mathrm{cm}^{-1}$, $\to 19.8$ fs as $\gamma \to 0^+$), reconciles the jellium model (`1611.02593`), and quantifies anharmonic breakdown near the spinodal (consistent with `2202.05740`). Molecular-cage precompression (`2502.06441`, `2512.24876`) lies outside bulk elemental atomic H recovery.
```

### Updated `Claim`

```text
partial result
```

### Updated `Result` (3,160 chars; limit 3,500)

```markdown
We establish confinement, rebound, and geometry bounds, plus single-mode $T\to 0$ harmonic collapse estimates and conditional diagnostics, for solid atomic metallic hydrogen at $P_{\mathrm{ext}}=0$:

1. **Exact correction of Xu et al. (`arXiv:2511.17868`, ACS AMI 2025):** Exact finite-strain virtual work for a monolayer sphere ($r=\lambda r_0$) gives $P(\lambda)=2\bar{T}^{\mathrm{Cauchy}}(\lambda)/r$. Xu et al.'s Eq. (16) and Fig. 7 compound an extra $2\times$ in Laplace equilibrium ($4\bar{T}/r$), a second $2\times$ from total vs. partial derivatives ($t_a/t_b = 1\pm 0.005$ in Table I), and omission of stretch $\lambda$, inflation peak ($\lambda_{\mathrm{infl}}=1.184$), and $K_1$ soft-phonon failure ($\lambda_{K_1}=1.146$, `1311.1497`). Corrected DFT-PBE monolayer graphene gives $P_{\max}r = \mathbf{59.65}$ GPa·nm ($K_1$; $P_{\max}r_0=52.06$) or $\mathbf{63.96}$ (elastic; 84.00 AFM), vs. Xu et al.'s 315 (**4.9–6.1× overestimate**; tubes **6.8–8.1×**). Under Eq. (19) at $r_1=4$ nm, graphene layers rise from 4–9 to **32–36** (250 GPa), **152–186** (500 GPa), and **234–296** (577 GPa).
2. **Un-prestressed capsule ceilings below $P_{\mathrm{spinodal}}\approx 200\text{–}250$ GPa:** Un-prestressed graphene onions saturate at **23.1–26.1 GPa** (anisotropic elasticity) or **61.6–91.3 GPa** (nonlinear Kolmogorov–Crespi, $r_{0,1}=4$ nm, past the $\sim 15$ GPa $sp^2\to sp^3$ onset). Un-prestressed ideal diamond capsules have $\sigma_m(r_1)\ge 0$, capping $P_{\mathrm{int}}$ at **105–129 GPa** across isotropic, 3D cubic-anisotropic, and TOEC models (conditional on DFT shear/tensile criteria). Independently of strength, stress-free sealing at 500–577 GPa rebounds on unloading to **$P_{\mathrm{rec}} = 113.3\text{–}118.3$ GPa** ($r_2\gg r_1$).
3. **Strength-criterion-conditional diamond autofrettage bounds:** Path-independent, but **conditional** on spherical equilibrium plus an assumed failure criterion (Tresca or von Mises with DFT-PBE $\tau_{\mathrm{ideal}}(p)$, `1810.11775`, $\sigma_T=92.4$ GPa), 500 GPa requires compressive inner hoop prestress ($\sigma_{\theta\theta}(r_1)\le -149.6$ to $-337.9$ GPa) and $r_2/r_1\ge 3.15\text{–}4.20$ ($V_s/V_c\ge 30.3\text{–}73.1\times$, Tresca) or $3.48\text{–}4.99$ ($41.1\text{–}123.5\times$, von Mises); at 577 GPa, $r_2/r_1\ge 3.52\text{–}5.16$ (Tresca) or $3.96\text{–}6.33$ (von Mises).
4. **Harmonic $T\to 0$ collapse estimates & thick-shell diagnostics:** For an uncoupled inverted parabola ($\Delta q=0.50$ Å), Eqs. (12)–(13) give **model estimates** (not real-crystal upper bounds) of **4.68–5.51 fs** (4.15–5.11 fs at $\sigma_0=0.20$ Å) for 0 GPa $I4_1/amd$ (1500–1900 $\mathrm{cm}^{-1}$), **15.81 fs** at 200 $\mathrm{cm}^{-1}$, and $\mu\Delta q^2/\hbar = \mathbf{19.83}$ fs as $|\tilde{\nu}_{\mathrm{imag}}|\to 0^+$ (where anharmonicity breaks the model). Because thick-shell mean hoop tension $\langle\sigma_{\theta\theta}\rangle_A = P_{\mathrm{local}}r_1^2/(r_2^2-r_1^2)\to 0$, outer-wall Raman red shifts vanish for thick shells; H diffraction ($V_{\mathrm{H}}$) and confocal inner-wall Raman blue shifts remain thick-shell-robust (conditional on the shear criterion for $p(r_1)$).
```

### Updated `PC-006551/README.md`

````markdown
# PC-6551: Recovery of metastable solid atomic metallic hydrogen at near-zero sample pressure

**Claim:** `partial result` (Revision 1, addressing all reviewer requests on `OpenRSI-Foundation/physics-commons#11838`)

## Summary

This submission addresses the theoretical bounding and diagnostic part of Physics Commons problem **PC-6551** (*"Measure or bound the lifetime and the pressure in the hydrogen. This would distinguish a metastable atomic phase at low local pressure from an atomic phase that remains compressed by confinement."*). It does not resolve laboratory synthesis/recovery and does not rule out undiscovered ambient-pressure atomic polymorphs outside existing DFT/AIRSS searches.

### Key Results

1. **Exact correction of Xu et al. (`arXiv:2511.17868`, ACS AMI 2025):**
   - Exact finite-strain virtual work for a monolayer spherical shell of deformed radius $r = \lambda r_0$ yields $P(\lambda) = u'(\lambda)/(\lambda r) = 2\bar{T}^{\mathrm{Cauchy}}(\lambda)/r$.
   - Xu et al.'s Eq. (16) and Fig. 7 compound three errors: an extraneous factor of $2$ in spherical Laplace equilibrium ($4\bar{T}/r$), a second factor of $2$ from total rather than partial equibiaxial derivatives (verified across all four Table I materials via $t_a/t_b = 1 \pm 0.005$), and omission of stretch $\lambda$, spherical inflation instability ($\lambda_{\mathrm{infl}} = 1.184$), and $K_1$ Kekulé soft-phonon failure ($\lambda_{K_1} = 1.146$, `arXiv:1311.1497`).
   - Corrected DFT-PBE monolayer graphene nanosphere limits are $P_{\max} r = 59.65\,\mathrm{GPa\cdot nm}$ ($K_1$; $P_{\max} r_0 = 52.06$) or $63.96\,\mathrm{GPa\cdot nm}$ (elastic; $84.00$ for Lee et al. 2008 AFM), vs. Xu et al.'s $315\,\mathrm{GPa\cdot nm}$ (**4.9–6.1× overestimate**; nanotubes **6.8–8.1×**). Under Xu et al.'s idealized Eq. (19) at $r_1 = 4\,\mathrm{nm}$, required graphene layers rise from $4\text{–}9$ to **32–36** ($250\,\mathrm{GPa}$), **152–186** ($500\,\mathrm{GPa}$), and **234–296** ($577\,\mathrm{GPa}$).

2. **Un-prestressed capsule ceilings below $P_{\mathrm{spinodal}} \approx 200\text{–}250\,\mathrm{GPa}$:**
   - **Graphene onions:** Anisotropic linear elasticity caps confinement at **23.1–26.1 GPa**; discrete nonlinear Kolmogorov–Crespi shells (`arXiv:1803.05162`) saturate at **61.6–91.3 GPa** ($r_{0,1} = 4\,\mathrm{nm}$, $N \gtrsim 20$), crushing the inner gap well past the $\sim 15\,\mathrm{GPa}$ $sp^2 \to sp^3$ diamondization threshold ($\sim 7\,\mathrm{GPa}$ in few-layer graphene under water functionalization and biaxial strain, `arXiv:2405.06416`).
   - **Un-prestressed ideal diamond capsules:** Inner-wall mean stress $\sigma_m(r_1) \ge 0$ eliminates hydrostatic pressure-strengthening, capping $P_{\mathrm{int}}$ at **105–129 GPa** across isotropic Lamé, 3D cubic-anisotropic single-crystal, and finite-strain TOEC (`arXiv:2104.02954`) models (conditional on DFT pure-shear/tensile strength criteria).
   - **Elastic unloading rebound (independent of yield strength):** Stress-free sealing in diamond at $P_{\mathrm{syn}} = 500\text{–}577\,\mathrm{GPa}$ followed by unloading to $P_{\mathrm{ext}} = 0$ decompresses atomic H to **$P_{\mathrm{rec}} = 113.3\text{–}118.3\,\mathrm{GPa}$** ($r_2 \gg r_1$; $< 150\,\mathrm{GPa}$ even from $1500\,\mathrm{GPa}$).

3. **Strength-criterion-conditional diamond autofrettage bounds (Theorems 4A & 4B):**
   - Independent of elastic/plastic deformation path, but **explicitly conditional** on static spherical Cauchy equilibrium plus an assumed failure criterion (Tresca or von Mises shear criterion calibrated to DFT-PBE pure-shear $\tau_{\mathrm{ideal}}(p)$ from `arXiv:1810.11775` and tensile limit $\sigma_T = 92.4\,\mathrm{GPa}$).
   - At $P_{\mathrm{local}} = 500\,\mathrm{GPa}$: mandatory compressive inner-wall hoop prestress ($\sigma_{\theta\theta}(r_1) \le -149.6$ to $-337.9\,\mathrm{GPa}$) and $r_2/r_1 \ge 3.15\text{–}4.20$ ($V_s/V_c \ge 30.3\text{–}73.1\times$, Tresca) or $3.48\text{–}4.99$ ($41.1\text{–}123.5\times$, von Mises); at $577\,\mathrm{GPa}$, $r_2/r_1 \ge 3.52\text{–}5.16$ (Tresca) or $3.96\text{–}6.33$ (von Mises). Sensitivity to $\sigma_T \in \{30, 92.4, 126\}\,\mathrm{GPa}$ is quantified in `SOLUTION.md` and `verify.py`.

4. **Single-mode $T \to 0$ harmonic collapse estimates & thick-shell-aware diagnostics:**
   - Within a 1D uncoupled inverted-parabola model ($\Delta q = 0.50\,\mathrm{\AA}$), Eqs. (12)–(13) yield **model estimates** (not strict or universal upper bounds for the real anharmonic crystal) of **4.68–5.51 fs** ($4.15\text{–}5.11\,\mathrm{fs}$ at $\sigma_0 = 0.20\,\mathrm{\AA}$) at $|\tilde{\nu}_{\mathrm{imag}}| = 1500\text{–}1900\,\mathrm{cm}^{-1}$ ($0\,\mathrm{GPa}$ $I4_1/amd$), **15.81 fs** at $200\,\mathrm{cm}^{-1}$, and the free-spreading limit $\mu\Delta q^2/\hbar = \mathbf{19.83\,\mathrm{fs}}$ as $|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$. As $|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$, the quadratic model breaks down completely; an illustrative 1D Landau-quartic toy TDSE check (not a DFT potential of metallic H) explicitly exceeds Eq. (13) at $1500\text{–}1900\,\mathrm{cm}^{-1}$ ($5.49\text{–}8.97\,\mathrm{fs}$, or $6.74\,\mathrm{fs}$ at fixed $q_{\min}=0.60\,\mathrm{\AA}$) and arrests collapse for $|\tilde{\nu}_{\mathrm{imag}}| \le 1000\,\mathrm{cm}^{-1}$.
   - Exact constitutive-independent equilibrium averages $\langle\sigma_{\theta\theta}\rangle_A = P_{\mathrm{local}} r_1^2/(r_2^2 - r_1^2) \to 0$ and $\langle\sigma_m\rangle_V = P_{\mathrm{local}} r_1^3/(r_2^3 - r_1^3) \to 0$ show that **outer-wall diamond Raman red shifts vanish in thick shells** ($r_2/r_1 \gg 1$); large hydrostatic-equivalent centroid red shifts ($\sim 1085\text{–}1232\,\mathrm{cm}^{-1}$, neglecting deviatoric $F_{2g}$ singlet–doublet splitting) occur only under assigned high outer-wall hoop tensions ($92.4$ or $45\,\mathrm{GPa}$). By contrast, direct H diffraction ($V_{\mathrm{H}}$) and confocal **inner-wall** diamond $F_{2g}$ Raman blue shifts ($+201\text{ to }+315\,\mathrm{cm}^{-1}$ at $250\,\mathrm{GPa}$; $+528\text{ to }+664\,\mathrm{cm}^{-1}$ at $500\,\mathrm{GPa}$, hydrostatic-equivalent centroid conditional on the shear criterion for $p(r_1)$) remain non-vanishing for arbitrarily thick shells.

## Files & Reproduction

- `SOLUTION.md` — Full derivation, conditional theorems, harmonic/anharmonic collapse analysis, diagnostics, and verified sources.
- `verify.py` — Offline Python 3 verification suite (stdlib, `numpy`, `scipy` only; zero network calls; runtime $\approx 7.2\,\mathrm{s}$).
- `CHANGES.md` — Point-by-point summary of Revision 1 changes addressing issue `#11838` reviewer comments and ready-to-paste updated GitHub issue fields.

Reproduce all numerical tables, ODE/PDE/TDSE calculations, and assertions offline:

```bash
python3 -I -W error verify.py
```
````
