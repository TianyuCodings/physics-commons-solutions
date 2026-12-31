# Revision Round 2 Summary for PC-005918 (GitHub Issue #11956)

This revision directly addresses both reviewer requests from Revision Round 2 on Issue #11956 (2026-12-29T18:40:09Z).

---

## Request 1: Bring GitHub Issue #11956 fully in line with the revision (title, open part addressed, earlier work, result, and sources)

### What was stale in live Issue #11956
During Revision Round 1, only `### Result` (which was truncated at 3500 chars) and `### Materials` were updated on GitHub Issue #11956, leaving multiple outdated fields from the initial submission:
- **Title** still read `[PC-5918] Solution: Anisotropic Joule-cone analysis and DNS of low-Pm fluctuation dynamo: eps_K/eps_M scales as Pm^0.30 in one regime`.
- **`### Which open part does this address?`** still quoted `moderate-Rm 3D DNS`, treated the closure scaling as a prediction, and was truncated mid-sentence at 1500 chars.
- **`### Earlier submissions this builds on`** still quoted `eps_K/eps_M \propto Pm^{0.30}`, quoted the `Pm^{0.63}` exponent from the removed Module 4B (`36^3` runs), claimed our saturation ratio sits in the DNS range, and was truncated mid-sentence at ~2500 chars.
- **`### Result`** was truncated mid-sentence at 3500 chars (`(0.984--1.109)\,\m`).
- **`### Sources used`** still listed 2 citations not kept in the revised `SOLUTION.md` and contained the old `043101` article-number typo for McKay, Berera & Ho (2019) (corrected to `Phys. Rev. E 99, 013101`, `arXiv:1806.10202`).

### What changed
1. **Updated Title (`SOLUTION.md` Line 1 and Proposed Issue Title below):**
   - Old: `[PC-5918] Solution: Anisotropic Joule-cone analysis and DNS of low-Pm fluctuation dynamo: eps_K/eps_M scales as Pm^0.30 in one regime`
   - New: **`[PC-5918] Solution: Anisotropic Joule-Cone Analysis and Two-Regime Spectral Closure of the Low-Pm Fluctuation Dynamo`** (116 chars; removes both `"DNS"` and `"eps_K/eps_M scales as Pm^0.30"`).
2. **Removed all remaining claims of performing DNS or citing removed Module 4B across `SOLUTION.md`, `verify.py`, and Issue #11956 fields:**
   - Renamed Module 4 (`48^3` reduced quasi-static MHD runs) consistently from `"QSMHD DNS"` to **`"3D QSMHD pseudospectral simulation"`** across `SOLUTION.md` and `verify.py`, so `"DNS"` refers exclusively to published 3D MHD DNS in the literature.
   - Removed all remaining references to `Pm^0.30` as a claimed result, `moderate-Rm 3D DNS`, and `Pm^0.63` from removed Module 4B.
3. **Provided complete, untruncated replacement text for every GitHub Issue #11956 field** in the section `## Proposed GitHub Issue Field Updates (for Issue #11956)` below, verified to fit strictly under each field's character limit (`Title`: 116/200, `Which open part`: 1493/1500, `Earlier submissions`: 2462/2500, `Result`: 3495/3500).

---

## Request 2: State absolute comparison with Brandenburg (2014) next to normalized one, explain the ~3x / ~1.8x gaps, and withdraw DNS calibration/agreement claims

### Exact Old vs. New Comparison Against Brandenburg (2014, ApJ 791, 12; `arXiv:1404.6964`) Table 1 Runs Y5–Y7
Previously, `SOLUTION.md` and `verify.py` Module 3(e) printed only the normalized ratios relative to $\mathrm{Pm} = 1$ (`0.659` vs. `0.684` at $\mathrm{Pm}=0.5$; `0.392` vs. `0.351` at $\mathrm{Pm}=0.2$), presented $(c_\theta=0.35, c_\perp=2.0)$ as a *"calibrated closure choice"*, and claimed in `## Comparison with known results` that our closure saturation ratio ($\chi \approx 0.21\text{--}0.26$) *"sits in the range of 3D DNS ($0.12\text{--}0.44$)"*.

We have **completely withdrawn** all claims of calibration to DNS, quantitative agreement with Brandenburg (2014), and that our saturation ratio sits in the DNS range. Both `SOLUTION.md` (`## Result`, `## Derivation` Sec. 2, `## Verification`, `## Comparison with known results`) and `verify.py` Module 3(e) now report the **absolute** and **normalized** comparisons side by side at $\eta = 6.5\times 10^{-4}$ ($\mathrm{Rm} = 1281\text{--}1297$, $c_\theta=0.35, c_\perp=2.0, c_{\text{dyn}}=0.35$):

| Brandenburg (2014) Table 1 Run ($\mathrm{Pm}$) | Abs. $\varepsilon_K/\varepsilon_M$ (`GS-ANISO`) | Abs. $\varepsilon_K/\varepsilon_M$ (`ISO`) | Abs. $\varepsilon_K/\varepsilon_M$ (B14 DNS) | Ratio `GS / B14` | Abs. $f_K$ (`GS` vs. B14) | Abs. $E_M/E_K$ (`GS-ANISO`) | Abs. $E_M/E_K$ (B14 DNS) | Ratio `GS / B14` | Norm. $\frac{\varepsilon_K/\varepsilon_M}{(\varepsilon_K/\varepsilon_M)_1}$ (`GS` / `ISO` / B14) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Y5 ($\mathrm{Pm}=1.0$, resolved, $\mathrm{Rm}=1293$) | **`1.172`** | `1.027` | **`0.389`** (`0.28/0.72`) | **$3.01\times$** | `0.540` vs. `0.28` | **`0.223`** | **`0.409`** (`(0.062/0.097)^2`) | **$0.55\times$** | `1.000` / `1.000` / `1.000` |
| Y6 ($\mathrm{Pm}=0.5$, resolved, $\mathrm{Rm}=1267$) | **`0.772`** | `0.523` | **`0.266`** (`0.21/0.79`) | **$2.91\times$** | `0.436` vs. `0.21` | **`0.224`** | **`0.440`** (`(0.063/0.095)^2`) | **$0.51\times$** | `0.659` / `0.510` / `0.684` |
| Y7 ($\mathrm{Pm}=0.2$, $k_\nu=356>256$, $\mathrm{Rm}=1280$) | **`0.460`** | `0.213` | **`0.136`** (`0.12/0.88`) | **$3.37\times$** | `0.315` vs. `0.12` | **`0.224`** | **`0.378`** (`(0.059/0.096)^2`) | **$0.59\times$** | `0.392` / `0.207` / `0.351` |

*(Exact match to the reviewer's independent rerun values: `1.17, 0.77, 0.46` vs. `0.39, 0.27, 0.14` and `E_M/E_K ~ 0.22` vs. `~0.4`.)*

### Structural Explanation of Both Absolute Discrepancies (Verified in `verify.py` Module 3(e))
1. **Why $\varepsilon_K/\varepsilon_M$ is $\sim 3\times$ larger than Brandenburg (2014) Table 1:** At $\mathrm{Pm} = 1$ ($\nu = \eta$), our reduced 2D $(k,\mu)$ closure uses identical scalar Leith diffusivity for $E$ and $M$, equipartition relaxation $\Gamma_{\text{ex}}(E-M)$, and dynamo transfer $\Gamma_{\text{dyn}} \propto \max(1 - M/E, 0)$ shutting off at $M=E$. Consequently, it **structurally enforces $M(k) < E(k)$ at every wavenumber** ($\max_k [M(k)/E(k)] = 0.9611 < 1$ at $c_{\text{dyn}}=0.35$), forcing $(\varepsilon_K/\varepsilon_M)|_{\mathrm{Pm}=1} > 1$ (`1.172`). By contrast, 3D MHD dynamo DNS develops **negative residual energy** ($M(k) > E(k)$ in the inertial and dissipation ranges; Schekochihin 2022 Sec. 10), yielding $\int k^2 M\,dk / \int k^2 E\,dk = 0.72/0.28 = 2.571$ and $(\varepsilon_K/\varepsilon_M)|_{\mathrm{Pm}=1} = 0.389$ in Brandenburg (2014) Run Y5. Sweeping $c_{\text{dyn}} \in \{0.35, 0.70, 1.50, 3.00\}$ at $\mathrm{Pm}=1$ in `verify.py` raises $E_M/E_K$ from `0.2232` to `0.6520`, yet $\max_k[M(k)/E(k)]$ remains $\le 0.9998 < 1$ and $(\varepsilon_K/\varepsilon_M)|_{\mathrm{Pm}=1}$ stays $\ge 1.0080 > 1$, proving the $\sim 3\times$ offset is an irreducible structural limitation of omitting residual-energy dynamics.
2. **Why $E_M/E_K \approx 0.223$ is $\sim 1.8\times$ smaller than Brandenburg (2014) Table 1 (`0.378–0.440`):** In this closure, $E_M/E_K$ is directly set by the unfitted dynamo-transfer constant $c_{\text{dyn}}$ (together with the absent inertial-range magnetic excess). Thus the closure is **not** a calibrated fit to DNS and does not predict the DNS saturation ratio; it isolates only the relative sub-linear effect of angular resolution and perpendicular focusing compared to isotropic closures (`0.659, 0.392` vs. `0.510, 0.207`).

---

## Verification Run
- Executed `cd /tmp && python3 -W error -u /workspace/submission/PC-005918/verify.py`: exit code `0`, zero warnings, **71.23 s CPU** (230.25 s wall under shared host load), Python 3 + stdlib + NumPy + SciPy only, no network/file I/O. Verbatim output is embedded in `SOLUTION.md`.

---

## Proposed GitHub Issue Field Updates (for Issue #11956)

### Title
```text
[PC-5918] Solution: Anisotropic Joule-Cone Analysis and Two-Regime Spectral Closure of the Low-Pm Fluctuation Dynamo
```

### Which open part does this address?

PC-005918 asks, for a nonhelically forced incompressible fluctuation dynamo at fixed $\mathrm{Pm}\ll 1$ and $\mathrm{Rm}\gg\mathrm{Rm}_c$, which nonlinear processes set saturation, how $E_K(k)$, $E_M(k)$, $k_M$, and intermittency scale, and what governs the production-dissipation balance (Schekochihin 2022 Sec. 13.1 & 13.3; Warnecke et al. 2023; Irshad et al. 2026 & Challenge #10212; Jiang et al. 2026 Sec. 4.2):

1. **Resolved (exact proof + isolation):** Why isotropic EDQNM (Irshad et al. 2026) truncates $E_K(k)$ at $k_\eta$ and yields $\varepsilon_K/\varepsilon_M\approx\mathrm{Pm}$.
2. **Partially resolved (exact identities + two-regime closure):** How Goldreich-Sridhar focusing joins a sub-resistive Joule cone at $k_\eta$, separating Regime I ($\Lambda_J\ll 1$) from Regime II ($\Lambda_J\gg 1$), with exponents mapped across $(c_\theta,c_\perp)$.
3. **Partially resolved (exact stretching identity + tearing):** Parameter-free $\alpha_{\text{str}}^{\text{sat}}\propto\mathrm{Pm}^{1/2}\mathrm{Rm}_\varepsilon^{-1/2}$, local Ohmic balance, and $\mathrm{Rm}\gtrsim 10^4\text{--}10^5$ tearing onset.
4. **Partially resolved (increment locality + flatness reversal):** Smooth 1st-order increments ($\zeta_p^{(1),b}=p$), local 2nd-order/gradient intermittency, and $F_\omega/F_J\gg 1$.

**Remaining open:** First-principles $(c_\theta,c_\perp,\sigma_J)$, negative residual energy, and $\chi_\infty$; fully resolved 3D dynamo DNS at $\mathrm{Pm}\ll 0.01$, $\mathrm{Rm}\gg\mathrm{Rm}_c$.

### Earlier submissions this builds on

None. There are **0 earlier accepted solutions** on PC-005918 (this revises Issue #11956). Partly-upheld Challenge **Issue #10212** noted that Irshad, Subramanian & Bhat (2026, `2607.02743`) uses an isotropic EDQNM closure unable to capture intermittency and evaluates its low-$\mathrm{Pm}$ Fig. 19 spectrum at $\mathrm{Rm}=520$ rather than $\mathrm{Rm}\ge 10^6$.

1. **Beyond Irshad et al. (2026) (`2607.02743`):** Whereas Irshad et al. report an "effective $\mathrm{Pm}=1$ regime" with $E(k)$ truncating on $M(k)$ at $k_\eta$ and $\varepsilon_K/\varepsilon_M\approx\mathrm{Pm}$, Theorem 1 and Module 2 prove this locking is caused by angular isotropization ($\mu^2\to 1/3$), persisting even with separate $(\nu k^2,\eta k^2)$ damping. Restoring angular resolution and perpendicular focusing (Theorem 2 & Module 3) recovers a sub-resistive cascade ($k_\eta<k<k_\nu$), $E_K\gg E_M$, $T_u(k)\le 0$, and constant-dependent exponents spanning $0.15\text{--}0.73$ ($f_K$) and $0.21\text{--}0.78$ ($\varepsilon_K/\varepsilon_M$) over $\mathrm{Pm}\in[0.002,0.2]$ across the tested $(c_\theta,c_\perp)$ grid.
2. **Comparison with published 3D DNS (Brandenburg 2011, 2014; Sahoo et al. 2011; McKay et al. 2019; Brandenburg & Rempel 2019):** The boundary $\Lambda_J(\sigma_J)=1$ organizes why finite-$\mathrm{Rm}$ empirical slopes vary across DNS, and Theorem 2(a) explains $T_u(k)<0$ at $\mathrm{Pm}<0.1$ (Brandenburg & Rempel 2019). The 2D closure is **not a quantitative fit to DNS**: at $\mathrm{Rm}\approx 1280$, baseline parameters ($c_\theta=0.35,c_\perp=2.0,c_{\text{dyn}}=0.35$) yield absolute $\varepsilon_K/\varepsilon_M=1.17,0.77,0.46$ vs. Brandenburg (2014) Table 1 Y5-Y7's $0.39,0.27,0.14$ ($\sim 3\times$ larger) and $E_M/E_K=0.223\text{--}0.224$ vs. $0.378\text{--}0.440$ ($\sim 1.8\times$ smaller), because it enforces $M(k)<E(k)$ at $\mathrm{Pm}=1$ (no negative residual energy) and sets $E_M/E_K$ via $c_{\text{dyn}}$; only normalized ratios relative to $\mathrm{Pm}=1$ ($0.659,0.392$ vs. $0.684,0.351$) are comparable.
3. **Extending Schekochihin (2022), Warnecke et al. (2023), Seta et al. (2020), Galishnikova et al. (2022):** Warnecke et al. was kinematic; Seta et al. and Galishnikova et al. treated $\mathrm{Pm}\ge 1$. Theorem 3 evaluates $\alpha_{\text{str}}^{\text{sat}}=0.036\text{--}0.043$ on Brandenburg (2014) DNS; Theorem 4 explains smooth 1st-order magnetic increments ($\zeta_p^{(1),b}=p$, cf. Sahoo et al. 2011) and $F_\omega/F_J\gg 1$.

### Result

We present an analytical, anisotropic spectral-closure, and well-resolved $48^3$ 3D QSMHD study of the nonhelical incompressible fluctuation dynamo at fixed $\mathrm{Pm}=\nu/\eta\ll 1$, $\mathrm{Rm}\gg\mathrm{Rm}_c$, separating **parameter-free results** (Theorems 1, 2(a), 3, 4(2)) from **closure-dependent results** (Module 3):

1. **Linear-MHD branches, cone continuity, and isotropic EDQNM failure (Theorem 1 + Module 2):** Linearizing about smooth $v_A=\sqrt{2E_M}$ splits modes at $\mu_*(k)=\frac{1-\mathrm{Pm}}{2}\frac{k}{k_A}$ ($k_A=v_A/\eta$): Alfvén modes ($|\mu|>\mu_*$) have $|\bm{b}_{\bm{k}}|^2/|\bm{u}_{\bm{k}}|^2\equiv 1$, $D_\nu/D_\eta\equiv\mathrm{Pm}$; slow-Joule modes ($|\mu|<\mu_*$) have $R_{\text{slow}}=(1-\sqrt{1-r^2})/(1+\sqrt{1-r^2})<1$, $D_{\nu,\text{slow}}/D_{\eta,\text{slow}}=\mathrm{Pm}/R_{\text{slow}}\gg\mathrm{Pm}$. At $k_\eta$, $\mu_{\text{CB}}=\mu_{\text{esc}}=\frac{2}{1-\mathrm{Pm}}\mu_*=k_\eta/k_A$ and $k_{\lambda,B}=f_M^{1/2}k_{\parallel,\eta}$ (err $\le 2.6\times 10^{-15}$). Isotropic EDQNM (Module 2) locks $E\approx M$ on $k_\eta<k<k_A/(2\sqrt{3})$ and forces $\varepsilon_K/\varepsilon_M=(0.984\text{--}1.109)\,\mathrm{Pm}$ at $\mathrm{Pm}=10^{-3}$ even with separate $(\nu,\eta)$ damping, proving angular isotropization ($\mu^2\to 1/3$) is the root cause.

2. **Sub-resistive identities, closure sensitivity, Brandenburg (2014) comparison, and QSMHD (Theorem 2 + Modules 3-4):** Sub-resistive balance gives $-T_u(k)=2\eta k^2 M=2\gamma_J\langle\mu^2\rangle_k E_K=-d\Pi_K/dk>0$. Angular diffusion $D_\mu=c_\theta\langle\mu^2\rangle_k\gamma_{\text{nl}}$ gives $\langle\mu^2\rangle_k=(c_\theta/2)N^{-1}$, $\Lambda_0=c_\theta\gamma_{\text{nl}}$, separating Regime I ($\Lambda_J<1$) from Regime II ($\Lambda_J>1$, $f_K\propto\mathrm{Pm}^{3\sigma_J/(4+\sigma_J)}$ for $0<\sigma_J<2$). In the conservative 2D $(k,\mu)$ closure (Module 3): (a) matched $c_\theta=0.35$ ablation at $\mathrm{Pm}=10^{-3}$ gives $\varepsilon_K/\varepsilon_M=0.00111$ (`ISO`), $0.00474$ (`ANISO-noGS`), $0.07607$ (`GS-ANISO`, $c_\perp=2$); (b) at $\eta=10^{-5}$, $\mathrm{Pm}\in[0.002,0.2]$, exponents vary with constants: $f_K\propto\mathrm{Pm}^{0.152\text{--}0.732}$, $\varepsilon_K/\varepsilon_M\propto\mathrm{Pm}^{0.210\text{--}0.777}$ across $c_\theta\in[0.175,0.70]$, $c_\perp\in[1,4]$; (c) vs. Brandenburg (2014) Table 1 Y5-Y7 ($\mathrm{Rm}\approx 1280$, $\mathrm{Pm}=1,0.5,0.2$), baseline ($0.35,2.0,c_{\text{dyn}}=0.35$) gives absolute $\varepsilon_K/\varepsilon_M=1.17,0.77,0.46$ vs. $0.39,0.27,0.14$ ($2.9\text{--}3.4\times$ larger) and $E_M/E_K=0.223\text{--}0.224$ vs. $0.409,0.440,0.378$ ($1.7\text{--}2.0\times$ lower), while normalized ratios relative to $\mathrm{Pm}=1$ are $1.00,0.659,0.392$ vs. $1.00,0.684,0.351$ — not a DNS fit (enforces $M<E$ at $\mathrm{Pm}=1$, lacking negative residual energy; $c_{\text{dyn}}$ sets $E_M/E_K$). Resolved $48^3$ QSMHD runs ($k_{\max}/k_\nu\ge 1.83$, Module 4) show forbidding $k_z=0$ cuts $f_K$ by $3.74\times$ ($0.1857\to 0.0497$).

3. **Stretching & tearing (Theorem 3):** $\alpha_{\text{str}}^{\text{sat}}=(f_M/(\chi\sqrt{f_K}))\mathrm{Re}_\varepsilon^{-1/2}$ ($0.0430,0.0364$ on Y5-Y6); tearing needs $\mathrm{Rm}\gtrsim 10^4\text{--}10^5$.

4. **Increments & flatness (Theorem 4):** Steep $E_M\propto k^{-s}$ ($s>3$) gives smooth 1st-order increments ($\zeta_p^{(1),b}=p$); 2nd-order ($p+\zeta_p^u$) and gradient ($\zeta_p^u$) increments retain velocity intermittency (no $4\times$ suppression); $F_\omega/F_J\gg 1$.

### Claim

partial result

### Sources used

All sources below were downloaded and read directly from their arXiv source/PDF files:

1. A. A. Schekochihin (2022), *MHD Turbulence: A Biased Review*, J. Plasma Phys. 88, 155880501, Sec. 10, 13.1, 13.3, 13.4. https://arxiv.org/abs/2010.00699 (DOI: `10.1017/S0022377822000721`).
2. J. Warnecke, M. J. Korpi-Lagg, F. A. Gent & M. Rheinhardt (2023), *Numerical evidence for a small-scale dynamo approaching solar magnetic Prandtl numbers*, Nature Astronomy 7, 662–668. https://arxiv.org/abs/2306.03991 (DOI: `10.1038/s41550-023-01975-1`).
3. M. Irshad, K. Subramanian & P. Bhat (2026), *Small-scale dynamo saturation across magnetic Prandtl numbers using the EDQNM closure*, Eqs. (9)–(20), Sec. V.4, Fig. 19. https://arxiv.org/abs/2607.02743 (arXiv DOI: `10.48550/arXiv.2607.02743`).
4. W.-J. Jiang, L. Ni, C.-L. Jin, Z. Xu & M. Zhang (2026), *Research Progress on Solar Small-Scale Dynamo*, Sec. 3.3 and 4.2. https://arxiv.org/abs/2607.02009 (DOI: `10.1088/1674-4527/ae8426`).
5. A. B. Iskakov, A. A. Schekochihin, S. C. Cowley, J. C. McWilliams & M. R. E. Proctor (2007), *Numerical demonstration of fluctuation dynamo at low magnetic Prandtl numbers*, Phys. Rev. Lett. 98, 208501. https://arxiv.org/abs/astro-ph/0702291 (DOI: `10.1103/PhysRevLett.98.208501`).
6. A. A. Schekochihin, A. B. Iskakov, S. C. Cowley, J. C. McWilliams, M. R. E. Proctor & T. A. Yousef (2007), *Fluctuation dynamo and turbulent induction at low magnetic Prandtl numbers*, New J. Phys. 9, 300. https://arxiv.org/abs/0704.2002 (DOI: `10.1088/1367-2630/9/8/300`).
7. G. Sahoo, P. Perlekar & R. Pandit (2011), *Systematics of the magnetic-Prandtl-number dependence of homogeneous, isotropic magnetohydrodynamic turbulence*, New J. Phys. 13, 013036, Tables 6–7. https://arxiv.org/abs/1006.5585 (DOI: `10.1088/1367-2630/13/1/013036`).
8. A. Brandenburg (2011), *Nonlinear small-scale dynamos at low magnetic Prandtl numbers*, ApJ 741, 92, Tables 1–2. https://arxiv.org/abs/1106.5777 (DOI: `10.1088/0004-637X/741/2/92`).
9. A. Brandenburg (2014), *Magnetic Prandtl number dependence of kinetic-to-magnetic dissipation ratio*, ApJ 791, 12, Table 1 (Runs X1–X3, Y1–Y7). https://arxiv.org/abs/1404.6964 (DOI: `10.1088/0004-637X/791/1/12`).
10. J. Schober, D. R. G. Schleicher, C. Federrath, S. Bovino & R. S. Klessen (2015), *Saturation of the Turbulent Dynamo*, Phys. Rev. E 92, 023010, Table 1. https://arxiv.org/abs/1506.02182 (DOI: `10.1103/PhysRevE.92.023010`).
11. M. E. McKay, A. Berera & R. D. J. G. Ho (2019), *Fully-resolved array of simulations investigating the influence of the magnetic Prandtl number on MHD turbulence*, Phys. Rev. E 99, 013101. https://arxiv.org/abs/1806.10202 (DOI: `10.1103/PhysRevE.99.013101`).
12. F. Rincon (2019), *Dynamo theories*, J. Plasma Phys. 85, 205850401. https://arxiv.org/abs/1903.07829 (DOI: `10.1017/S0022377819000539`).
13. A. Brandenburg & M. Rempel (2019), *Reversed dynamo at small scales and large magnetic Prandtl number*, ApJ 879, 57, Tables 1–2. https://arxiv.org/abs/1903.11869 (DOI: `10.3847/1538-4357/ab24bd`).
14. A. Seta, P. J. Bushby, A. Shukurov & T. S. Wood (2020), *On the saturation mechanism of the fluctuation dynamo at $\mathrm{Pm} \ge 1$*, Phys. Rev. Fluids 5, 043702. https://arxiv.org/abs/2003.07997 (arXiv DOI: `10.48550/arXiv.2003.07997`).
15. A. K. Galishnikova, M. W. Kunz & A. A. Schekochihin (2022), *Tearing Instability and Current-Sheet Disruption in the Turbulent Dynamo*, Phys. Rev. X 12, 041027. https://arxiv.org/abs/2201.07757 (arXiv DOI: `10.48550/arXiv.2201.07757`).
