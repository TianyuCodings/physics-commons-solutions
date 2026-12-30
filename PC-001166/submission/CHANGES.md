# Revision Round 2 Changes (PC-001166 / Physics Commons Issue #11644)

This revision directly addresses all three reviewer requests from Revision Round 2 on Issue `#11644`. Every numerical value below is reproduced verbatim by `python3 -W error verify.py` (Python 3 stdlib + `numpy` + `scipy` only, deterministic seed `2026`, offline, runtime `84.61 s`, exit code `0`).

---

## Summary of Responses to Reviewers' Round-2 Requests

### Request 1 — Synchronizing Every Public Text (Issue #11644 Title/Fields & `PC-001166/README.md`) with `submission/SOLUTION.md`

**Audit of stale public texts found live before Revision Round 2:**
1. **Issue `#11644` Title** — still read:
   `[PC-1166] Solution: Partition of CCW/CW torque-speed divergence of E. coli flagellar motor (ratio 2.08-2.43) across hook, stator and rotor-stator cycle`
   (stale `2.08-2.43` from withdrawn Round-0 `170/300 Hz` parameterization instead of consistent Yuan et al. 2010 `R_obs = 3.180` at `f_K = 190 Hz`).
2. **Issue `#11644` `### Which open part does this address?`** — still carried Round-0 text (and truncated mid-sentence at `1,500` chars on `\text{D}`), asserting the withdrawn bounds: `exclude pure hook transmission`, `capping total hook contributions at <= 10% and torsional compliance at < 1%`, `>= 70–90% in steady-state locked assays; >= 90% in frozen-N rapid switching and fixed-filament assays`.
3. **Issue `#11644` `### Earlier submissions this builds on`** — still carried Round-0 text (and truncated mid-sentence at `2,505` chars on `+0.18\,\text{SD}`), asserting withdrawn numbers and claims: `P_CCW(u_K) = 0.510–0.538`, `<= 0.775`, miscalibrated Langevin `-0.70% to -0.72%`, `hook <= 10%`, `torsional < 1%`, `<= 15–30%`, wrong `+0.18 SD` (derived from treating Hosu et al. 2025's SD as SEM), and blanket exclusion of Das et al. (2026).
4. **Issue `#11644` `### Result`** — contained Round-1 text truncated mid-sentence at `3,499` chars (and lacked Round-2's two-channel Das & Ge test, measured-vs.-unmeasured stiffness provenance, explicit remainder caveats, and unified independent-switching Shapley attribution).
5. **Issue `#11644` `### Sources used`** — still carried the erroneous `PMCID: PMC9151528` on Nord et al. (2022) (true PMCID is `PMC9133114`), lacked Block, Blair, & Berg (1991), and was truncated mid-DOI at item 11 (`3,000` chars).
6. **`PC-001166/README.md` at the pinned commit** (`TianyuCodings/physics-commons-solutions/main/PC-001166/README.md`, 292 lines) — remained **100% Round-0 text** (`170/300 Hz`, `2.08–2.43`, `hook <= 10%`, `torsional < 1%`, `catch bond 15–30%`, `intrinsic >= 70–90%`, blanket no-go exclusion of Das et al. 2026, `-0.70% / -0.72%`, `SD 3.4 / +0.18 SD`, `PMC9151528`).

**Fixes implemented:**
- Audited every line of `submission/PC-001166/SOLUTION.md` and `submission/PC-001166/verify.py`: zero withdrawn Round-0 numbers/bounds (`2.08–2.43`, `170/300 Hz`, `hook <= 10%`, `torsional < 1%`, `intrinsic >= 70–90%`, `PMC9151528`, `SD 3.4 / +0.18 SD`, blanket no-go claims) remain anywhere.
- Sized `## Which open part` in `SOLUTION.md` strictly under the `1,500`-char issue cap (**`1,488` chars**) and `## Comparison with known results` strictly under the `2,500`-char issue cap (**`2,389` chars**, `2,395` even with `"None. "` prepended), so both sync verbatim to Issue `#11644` without truncation.
- **Repository README sync directive:** Before updating the pinned commit for Issue `#11644`, **overwrite `PC-001166/README.md` verbatim from the revised `submission/PC-001166/SOLUTION.md`** (optionally keeping only the one-line `# PC-1166: Origin of the two torque–speed curves of the E. coli flagellar motor` top banner), ensuring `PC-001166/README.md` and `submission/PC-001166/SOLUTION.md` cannot diverge.
- **Verbatim drop-in replacement blocks** for the Issue `#11644` title, `### Result`, `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Sources used` (all sized below GitHub's truncation limits) are provided in the final section of this file.

---

### Request 2 — Explicit Conditional Remainder Accounting AND Independent-Switching Unified Model Attribution

**What changed (doing BOTH so the attribution is airtight):**
1. **Explicit remainder labeling everywhere the multiplicative factorization appears (`SOLUTION.md` Result §2A, Derivation §3.1, Comparison; `verify.py` Section 3A):**
   - Renamed $R_{\text{int}} \to R_{\text{rem}}$ and $w_{\text{int}}^{(\ln)} \to w_{\text{rem}}^{(\ln)}$ throughout `SOLUTION.md` and `verify.py` so the notation itself reflects the mathematics.
   - Explicitly stated wherever Eq. (5) ($R_{\text{obs}} = R_{\text{rem}} \cdot R_{\text{cb}} \cdot R_{\text{geom}} = 3.1800$) is cited that **$52.6\text{–}64.2\%$** (steady-state Fig. 1 at $R_{\text{geom}} = 1.00$; **$48.7\text{–}59.5\%$** at $R_{\text{geom}} = 1.10$) and **$80.2\text{–}100\%$** (frozen-$N$ Fig. 2A switching, conservative constant-torque bound; **$88.7\text{–}100\%$** with linear-CW torque recovery) are **conditional remainders under an assumed multiplicative factorization and the Wadhwa et al. (2021) catch-bond recruitment law**, because dynamic hook compliance ($R_{\text{comp}}$) is not factored out of $R_{\text{rem}} \cdot R_{\text{cb}} \cdot R_{\text{geom}}$ and therefore remains inside $w_{\text{rem}}^{(\ln)} = w_{\text{cycle}}^{(\ln)} + w_{\text{comp}}^{(\ln)}$.
   - Listed standalone hook-compliance log-ratios relative to $\ln R_{\text{obs}} = 1.1569$ right alongside Eq. (5) for transparency: `+3.1%` (1-ch Motor A scaled torsion `400 -> 898.2` est.), `+16.6%` (1-ch bending `3036 -> 6818`, degrading CCW), `+10.9%` (2-ch Das & Ge orbit-kept Brownian $\psi = 60^\circ$, degrading CCW to `0.785`), and `-9.8%` (2-ch Das & Ge bent-to-straight $85^\circ \to 0.7^\circ$, wrong sign).
2. **New independent-switching unified model reproducing both curves simultaneously with ZERO remainder (`SOLUTION.md` Result §2B, Derivation §3.2; `verify.py` Section 3B):**
   - Built a thermodynamically reciprocal (exact zero-torque FDT equipartition $K_1\langle x_1^2\rangle = K_2\langle x_2^2\rangle = k_B T$, $\langle x_1 x_2\rangle = 0$, $D_Q = 2k_B T/\zeta_{\text{tot}}$ verified to $10^{-12}$) and power-conserving ($\max F_r \le \tau_0$, $P_{\text{out}} \le \tau_0\omega$, $P_{\text{out}} \le P_{\text{proton}}$) $N_s$-stator tug-of-war + contact-gating + two-channel flexible-hook + Wadhwa et al. (2021) catch-bond Brownian Langevin model (holding waiting stators in a symmetric tug-of-war elastic well $F_{\text{wait},j} = \text{clip}(-k_s(\theta_r - \theta_{\text{well},j}), -\tau_1, +\tau_1)$ with $k_s = 4500\text{ pN}\cdot\text{nm/rad}$).
   - Because asynchronous waiting stators linearize CW even at soft hook stiffness, this single unified model reproduces **both** Yuan et al. (2010) Fig. 1 curves simultaneously with strict monotonicity (`mon=True`) on every factorial corner and verified $dt/2$ timestep convergence. In Regime U2, simulating $N_s \in \{5, 6, 10\}$ strictly brackets the self-consistent catch-bond occupancies ($N_{\text{ss}} = 5.77$ CW, $9.56$ CCW; zero extrapolation) so 3-factor, 4-factor, and causal 2-factor Shapley share identical self-consistent endpoints ($R_{\text{tot}} = 3.189$ vs. observed $3.180$).
   - Toggling intrinsic rotor–stator cycle ($C$), two-channel hook compliance ($H_{\text{comp}}$), catch-bond stator occupancy ($N_{\text{cb}}$), and bead-orbit drag ($H_{\text{geom}}$) independently yields exact additive Shapley shares summing to `100.0%` with zero remainder:

| Unified Model Regime & Two-Channel Hook Pair | Endpoints $(y_{\text{CW}}, y_{\text{CCW}})$ at $190\text{ Hz}$ | $R_{\text{tot}}$ | Cycle $C$ | Hook comp. $H_{\text{comp}}$ | Catch-bond $N_{\text{cb}}$ | Orbit drag $H_{\text{geom}}$ |
|---|---|---:|---:|---:|---:|---:|
| **U1 (Frozen-$N$, $N_s = 10$)** Pair 1: Orbit-kept ($\psi=60^\circ$, `3036/400 -> 6818/898 est.`), $R_{\text{geom}} = 1.00$ | `(0.2751 ± 0.0042, 0.8792 ± 0.0049)` | `3.196` | **`+99.1%`** | **`+0.9%`** | `0%` | `0%` |
| **U1 (Frozen-$N$)** Pair 1 + max $0.356\,\mu\text{m}$ bead orbit drag ($R_{\text{geom}} = 1.10$) | — | `3.516` | **`+91.6%`** | **`+0.9%`** | `0%` | **`+7.6%`** |
| **U1 (Frozen-$N$)** Pair 2: Bent$\to$straight ($85^\circ \to 0.7^\circ$, `3036/400 -> 6818/898 est.`), $R_{\text{geom}} = 1.00$ | `(0.2852 ± 0.0050, 0.8828 ± 0.0049)` | `3.095` | **`+100.0%`** | **`+0.0%`** | `0%` | `0%` |
| **U1 (Frozen-$N$)** Pair 3: Das & Ge $662\times$ 2-ch hook (`411/8.2k -> 13.6k/272k`), $R_{\text{geom}} = 1.00$ | `(0.2093 ± 0.0032, 0.8793 ± 0.0049)` | `4.202` | **`+88.5%`** | **`+11.5%`** | `0%` | `0%` |
| **U2 (Steady-state catch-bond, $N_0=1.5, N_{\text{st}}=10.0$)** Pair 1, $2^3$ cube ($N_s \in \{5, 6, 10\}$), $R_{\text{geom}} = 1.00$ | `(0.2700, 0.8611)` (`N_ss: 5.77, 9.56`) | `3.189` | **`+60.1%`** | **`+2.2%`** | **`+37.7%`** | `0%` |
| **U2 (Steady-state catch-bond)** Pair 1, $2^4$ cube ($R_{\text{geom}} = 1.10$) | — | `3.507` | **`+55.5%`** | **`+2.1%`** | **`+34.8%`** | **`+7.6%`** |
| **U2 Causal 2-factor** (exact same self-consistent $N_{\text{ss}}(y_1)$ endpoints, $R_{\text{geom}} = 1.00$) | `(0.2700, 0.8611)` | `3.189` | **`+96.8%`** (incl. CB) | **`+3.2%`** (incl. CB) | *(endogenous)* | `0%` |

---

### Request 3 — Stiffness Provenance Correction & Direct Quantitative Test of the Published Das & Ge Two-Channel Model

**What changed (doing BOTH: correcting stiffness provenance AND testing Das & Ge's published two-channel model):**
1. **Corrected stiffness provenance (`SOLUTION.md` Result §1, Derivation §1.1 Table; `verify.py` Section 1):**
   - Explicitly stopped calling `898.2 pN·nm/rad` a directly measured CW torsional stiffness. Everywhere it appears, it is now labeled as an **unmeasured, bending-ratio-scaled estimate** (`400.0 * 2.2455` from Block, Blair, & Berg 1989 low-twist torsion scaled by Zhang et al. 2023's CW/CCW bending ratio).
   - Added a dedicated provenance table separating:
     - **Directly measured:** Block, Blair, & Berg (1989, 1991) low-twist torsion `k_phi = 400.0 pN·nm/rad` (linear for $\lesssim 180^\circ$ in either direction; *cited*—not re-measured—by Nord et al., 2022); Zhang et al. (2023) bending `kappa_h,CCW = 3036.4 ± 709.1` and `kappa_h,CW = 6818.2 ± 1363.6 pN·nm/rad`; Nord et al. (2022, true PMCID `PMC9133114`) CCW dynamic bending stiffening up to `18,181.8 pN·nm/rad`.
     - **Unmeasured:** Active CW torsional stiffness `k_phi,CW` (`kappa_sp,CW`).
     - **Computational only:** Flynn & Ma (2004) `EI/GJ = 0.0512` ($\lambda = 0.05$, $148\times$ smaller than experimental `EI_CCW/GJ = 7.59`).
   - Explicitly noted that the full text of Das, Xing, Sharma, & Ge (2026, *Biophys. J.* 125:5243–5253) is embargoed in `PMC13862865` until `2027-09-15`, so our direct test implements its published abstract (`PMID: 41721507`) together with the exact published two-channel equations (`Eqs. 1–8`) of its open precursor Das & Ge (2021, `arXiv:2109.01813`).
2. **Direct test of Das & Ge's published two-channel model (`SOLUTION.md` Derivation §2; `verify.py` Sections 2A–2C):**
   - Replaced the Round-1 single-spring motor with Das & Ge's literal **two-channel** equations (separate revolution channel $\theta_{\text{rev}}, \zeta_{\text{rev}}^B, \kappa_h\sin\psi$ and spinning channel $\theta_{\text{sp}}, \zeta_{\text{sp}}^B, \kappa_{\text{sp}}$).
   - Derived the exact weighted center-of-drag conservation law and two-channel effective stiffness $1/\kappa_{\text{eff}}^{\text{2ch}} = w_{\text{rev}}^2/(\kappa_h\sin\psi) + w_{\text{sp}}^2/(\kappa_{\text{sp}}\cos\psi)$, $\Lambda_{\text{eff}}^{\text{2ch}} = \kappa_{\text{eff}}^{\text{2ch}}\Delta\theta/\tau_0$ (with per-channel step saturation explaining Nord 2022 CCW's collapse to `0.4968`), solved via an exact deterministic-wait periodic solver (21 scenarios) and an unconditionally stable batched 3-coordinate Brownian Langevin solver (decaying matrix exponentials + exact $2\times 2$ continuous Lyapunov covariance, 10 headline scenarios, paired-$t$ stationarity, FDT/reciprocity diagnostic documenting Eqs. 1–5's non-reciprocal $T_{\text{eff,sp}} = T\cos\psi$, $dt/2$ convergence, exact delta-method SEs, and interpolated `@190 Hz` channel splits).
   - **Key verified quantitative findings (narrowed honestly where $\kappa_{\text{sp,CW}}$ is unmeasured):**
     - *Validation at Das & Ge's published parameters:* Reproduces both their CCW plateau (`0.8966` det / `0.869 ± 0.008` Br; `91.5%` revolution) and linear CW curve (`0.3460` det / `0.347 ± 0.010` Br; `97.1%` spinning; ratio `2.591x` det / `2.500x` Br), driven by a `232–559x` jump in $\kappa_{\text{eff}}^{\text{2ch}}$.
     - *Sign reversal with directly measured bending + low-twist torsion:* Because Block's measured torsion (`400`) is `7.59x` softer than Zhang's measured CCW bending (`3036.4`), switching $\psi: 85^\circ \to 0.7^\circ$ transfers load from stiffer bending into softer torsion and **reverses the asymmetry sign**: CCW `0.8438` det (`0.767 ± 0.010` Br) `<` CW `0.9103` det (`0.881 ± 0.008` Br) at `400` and `0.9028` det (`0.859 ± 0.007` Br) at the scaled estimate `898.2`.
     - *Narrowed claim & threshold for unmeasured CW torsion:* Linearizing CW (`y(190 Hz) <= 0.38–0.39`) in Das & Ge's two-channel model requires **both** unmeasured active CW torsional stiffening $\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$ ($\gtrsim 125\times$ Block) **and** a bent-to-straight switch ($\psi: 85^\circ \to 0.7^\circ$).
     - *Four direct experimental obstructions independent of $\kappa_{\text{sp,CW}}$:* (i) Zhang's directly measured $\kappa_{h,\text{CCW}} = 3036.4 > \kappa_h^{(sc)} = 960$ degrades CCW to `0.767 ± 0.010` Br (`0.696 ± 0.010` Br with FM `20x`; `0.3749` det under Das & Ge's Hill equation $\psi(\kappa_h) \in [1.9^\circ, 9.8^\circ]$ across $\gamma \in [1.83, 3.34]$); (ii) Nord et al. (2022)'s measured CCW dynamic stiffening (`18,182`) collapses CCW to `0.486 ± 0.016` Br (`0.4968` det); (iii) Yuan et al. (2010) Fig. 2A's bead orbits ($r_{\text{CW}}/r_{\text{CCW}} = 1.14 \pm 0.13 \implies \psi \approx 60^\circ, w_{\text{rev}} = 0.70$, keeping CW concave at `0.692 ± 0.011` Br for `898.2` est. and `0.5343` det even at `136,364`) and fixed-alignment full filaments ($w_{\text{rev}} = 0.003$, `0.9072 -> 0.9022`); and (iv) single-stator scaling $\Lambda_{\text{eff}}^{\text{2ch}} \propto 1/N_s$, collapsing $N_s = 1$ CCW to `0.4240` det (`0.3875` 1-ch stochastic wait) at Zhang's `3036.4`, contradicting Lo et al. (2013).

---

## Verbatim Drop-In Replacement Blocks for Issue `#11644` & `PC-001166/README.md` Sync

### 1. Repository File Sync (`PC-001166/README.md`)
Overwrite `PC-001166/README.md` at the repository root of the submission directly from `submission/PC-001166/SOLUTION.md` (with optional single top line `# PC-1166: Origin of the two torque–speed curves of the E. coli flagellar motor`) before pinning the revision commit.

### 2. Issue `#11644` Title (replaces stale `ratio 2.08-2.43`)
```text
[PC-1166] Solution: Quantitative attribution (R_obs = 3.180) and two-channel hook/ion-gating tests for E. coli flagellar motor torque–speed asymmetry
```

### 3. Issue `#11644` `### Which open part does this address?` (`1,488` chars `< 1,500`; verbatim match to `SOLUTION.md`)
```markdown
PC-001166 asks what physical mechanism generates the divergent CCW (plateau-and-knee) and CW (nearly linear) torque–speed curves of *E. coli* at comparable stall torque and PMF, and how the asymmetry partitions across the rotor–stator ion-powered cycle and flexible-hook transmission. Two 2026 studies propose competing explanations—Das, Xing, Sharma, & Ge (*Biophys. J.*, 2026; precursor `arXiv:2109.01813`) invoke a two-channel hook-stiffness switch, whereas Zhu, Hu, Tu, & Cao (`arXiv:2604.00470`) invoke contact-dependent allosteric ion gating—without testing one another or decomposing catch-bond stator remodeling.

This work addresses the **quantitative model testing, attribution, and kinetic-constraint** part of PC-001166 on Yuan et al. (2010) Fig. 1 & Fig. 2A ($R_{\text{obs}} = 3.180$ at $f_K = 190\text{ Hz}$). It tests Das & Ge's published two-channel model (`arXiv:2109.01813` Eqs. 1–8) with explicit separation of measured vs. unmeasured hook stiffnesses; partitions $R_{\text{obs}}$ via both conditional remainder factorization and independent factorial/Shapley switching in one unified model reproducing both curves; audits `arXiv:2604.00470` under C34 symmetry and diffusive Fokker–Planck kinetics; and derives a $\text{D}_2\text{O}$ discriminator. Direct measurement of active CW hook torsional stiffness, direct inspection of the embargoed 2026 full text of Das et al., microscopic verification of CW proton release, and fixed-$N$ single-stator CW curves remain open.
```

### 4. Issue `#11644` `### Earlier submissions this builds on` (`2,389` chars `< 2,500`; verbatim match to `SOLUTION.md` `## Comparison with known results`)
```markdown
- **Prior OpenRSI submission (Issue #11644, Rev. 1):** Standardized on Yuan et al. (2010) Fig. 1 ($R_{\text{obs}} = 3.180$) and withdrew Round-0 bounds/no-go claims, but left issue fields and `PC-001166/README.md` unsynchronized, omitted explicit remainder caveats on Eq. (5) ($52.6\text{–}64.2\%$, $80.2\text{–}100\%$), and tested a single-spring motor treating the scaled estimate $898.2\text{ pN}\cdot\text{nm/rad}$ as measured. Rev. 2 tests Das & Ge's two-channel model with measured-vs.-unmeasured stiffness provenance, adds explicit remainder accounting plus a unified Shapley model, and supplies full issue/README sync text in `CHANGES.md`.
- **Das, Xing, Sharma, & Ge (2026) (*Biophys. J.* 125:5243–5253, abstract; full precursor `arXiv:2109.01813`):** Propose a two-channel (revolution + spinning) hook-stiffness switch. *New here:* We derive $1/\kappa_{\text{eff}}^{\text{2ch}} = w_{\text{rev}}^2/(\kappa_h\sin\psi) + w_{\text{sp}}^2/(\kappa_{\text{sp}}\cos\psi)$, validate deterministic and 3-coordinate Lyapunov-Brownian solvers against their CCW/CW curves ($91.5\%/97.1\%$ splits), show directly measured Zhang (2023) bending and Block (1989) low-twist torsion *reverse the sign* under $\psi: 85^\circ \to 0.7^\circ$, identify the $\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$ ($\gtrsim 125\times$ Block) threshold for unmeasured CW torsion, and document four direct empirical obstructions independent of $\kappa_{\text{sp,CW}}$ (Zhang $\kappa_{h,\text{CCW}} = 3036.4 > 960$, Nord 2022 stiffening, Yuan 2010 bead orbits/filaments, Lo 2013 $N_s = 1$ plateaus).
- **Zhu, Hu, Tu, & Cao (2026) (`arXiv:2604.00470`):** Model rigid-transmission contact-dependent ion gating ($\alpha = 5/26$). *New here:* (1) Unified FDT-exact $N_s$-stator + two-channel hook + catch-bond model with zero-remainder Shapley shares (U1 frozen-$N$: Cycle $+99.1\%$, Hook $+0.9\%$; U2 steady-state: Cycle $+60.1\%$, Hook $+2.2\%$, Catch-bond $+37.7\%$; causal Cycle $+96.8\%$); (2) C34 audit ($\alpha = 5/34$) vs. Hosu et al. (2025, `6.22 ± 0.54` SD) and Johnson et al. (2024); (3) closed-form Fokker–Planck PDE ceiling ($y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$ at physiological $\text{Pe}_f$, $0.7751$ det); and (4) mid-speed $\text{D}_2\text{O}$ discriminator ($1.86\%$ CCW vs. $53.0\text{–}61.7\%$ CW torque drop; $1.230\times$ vs. $1.363\times$ knee-bead slowdown).
```

### 5. Issue `#11644` `### Result` (truncation-safe summary, `3,459` chars `< 3,500`; full tables/derivations in `submission/SOLUTION.md`)
```markdown
Anchored to **Yuan et al. (2010)** (*PNAS* 107:12846–12849, Fig. 1, RP437: $f_K = 190\text{ Hz}$, $\tau_K/\tau_0 = 0.90$, $f_{0,\text{CCW}} = 285\text{ Hz}$, $f_{0,\text{CW}} = 265\text{ Hz}$, $u_K = 2/3$, $r_0 = 0.929825$), the knee torque ratio is $R_{\text{obs}}(190\text{ Hz}) = \mathbf{3.180}$ ($2.88\text{–}3.41$ sensitivity; $R_{\text{eq}} = 2.700$; frozen-$N$ speed ratio $S_{\text{obs}} = 1.617$):

1. **Hook elasticity provenance & Das & Ge two-channel test (`arXiv:2109.01813` Eqs. 1–8; Das et al. 2026 abstract, full text embargoed until 2027-09-15):** Directly measured values are low-twist torsion $k_\phi = 400.0\text{ pN}\cdot\text{nm/rad}$ (Block et al., 1989; *cited* by Nord et al., 2022), bending $\kappa_{h,\text{CCW}} = 3036.4 \pm 709.1$ and $\kappa_{h,\text{CW}} = 6818.2 \pm 1363.6\text{ pN}\cdot\text{nm/rad}$ (Zhang et al., 2023), and CCW stiffening to $18{,}182\text{ pN}\cdot\text{nm/rad}$ (Nord et al., 2022). **Active CW torsion is unmeasured** ($898.2 = 400 \times 2.2455\text{ pN}\cdot\text{nm/rad}$ is a scaled estimate only). Exact deterministic and 3-coordinate Lyapunov-Brownian solvers ($1/\kappa_{\text{eff}}^{\text{2ch}} = w_{\text{rev}}^2/(\kappa_h\sin\psi) + w_{\text{sp}}^2/(\kappa_{\text{sp}}\cos\psi)$) reproduce Das & Ge's curves ($0.8966/0.869$ CCW vs. $0.3460/0.347$ CW; $2.591\times$ det / $2.500\times$ Br), but measured Zhang bending + Block torsion **reverse the sign** under $\psi: 85^\circ \to 0.7^\circ$ (CCW $0.767 <$ CW $0.881$ at $400$, $0.859$ at $898.2$ Br). Linearizing CW requires unmeasured $\kappa_{\text{sp,CW}} \gtrsim 5 \times 10^4\text{ pN}\cdot\text{nm/rad}$ ($\gtrsim 125\times$ Block) plus straightening, and faces four direct obstructions (Zhang $\kappa_{h,\text{CCW}} = 3036.4 > 960$, Nord 2022 stiffening to $0.486$ Br, Yuan 2010 orbits/filaments, Lo 2013 $N_s = 1$ plateaus).
2. **Dual attribution at $190\text{ Hz}$:** (A) Under $R_{\text{obs}} = R_{\text{rem}}\cdot R_{\text{cb}}\cdot R_{\text{geom}}$ and Wadhwa et al. (2021)'s catch-bond law, $w_{\text{rem}}^{(\ln)}$ (**$52.6\text{–}64.2\%$** steady-state at $R_{\text{geom}} = 1.00$, $w_{\text{cb}}^{(\ln)} = 35.8\text{–}47.4\%$; $48.7\text{–}59.5\%$ rem / $32.2\text{–}43.1\%$ cb / $8.2\%$ geom at $R_{\text{geom}} = 1.10$; **$80.2\text{–}100\%$** frozen-$N$) is a **conditional remainder** still containing dynamic hook compliance. (B) Switching cycle, 2-ch hook compliance, catch-bond occupancy, and orbit drag independently in one FDT-exact unified $N_s$-stator + 2-ch hook + catch-bond model reproducing both curves yields zero-remainder Shapley shares: U1 frozen-$N$ ($R_{\text{tot}} = 3.196$) **Cycle $+99.1\%$**, **Hook comp. $+0.9\%$** ($+91.6\%/+0.9\%/+7.6\%$ at $R_{\text{geom}} = 1.10$; $+0.0\%$ bent-to-straight); U2 steady-state ($R_{\text{tot}} = 3.189$) **Cycle $+60.1\%$**, **Hook comp. $+2.2\%$**, **Catch-bond $+37.7\%$** ($+55.5\%/+2.1\%/+34.8\%/+7.6\%$ at $R_{\text{geom}} = 1.10$; causal **Cycle $+96.8\%$**, **Hook $+3.2\%$**).
3. **C34/Fokker–Planck (`arXiv:2604.00470`) & $\text{D}_2\text{O}$ test:** C34 $\alpha = 5/34$ puts zero slip $+1.07\,\text{SD}$ above Hosu et al. (2025, `6.22 ± 0.54`); $m=1$ gating caps $y_{\text{CCW}}(2/3) \le 0.7354\text{–}0.7485$ ($0.7751$ det); $\text{D}_2\text{O}$ at $0.50\,\omega_0$ lowers CCW torque $0.87\text{–}2.27\%$ ($1.86\%$ at $\phi_m=0.15$) vs. $53.0\text{–}61.7\%$ CW ($1.230\times$ vs. $1.363\times$ knee slowdown). Full derivation: `submission/SOLUTION.md`.
```

### 6. Issue `#11644` `### Sources used` (complete 22-source compact block, `2,303` chars `< 3,000`; full bibliography in `SOLUTION.md` `## Sources`, correcting Nord et al. 2022 PMCID to `PMC9133114` and adding Block et al. 1991)
```markdown
1. Yuan, Fahrner, Turner, & Berg (2010), *PNAS* 107:12846–12849, `10.1073/pnas.1007333107`, `PMC2919929`.
2. Das, Xing, Sharma, & Ge (2026), *Biophys. J.* 125:5243–5253, `10.1016/j.bpj.2026.02.018`, PMID `41721507` (abstract; full text embargoed until 2027-09-15).
3. Das & Ge (2021), *A mechanistic model for the asymmetric torque-speed relationships of a bacterial flagellar motor*, `arXiv:2109.01813`.
4. Zhu, Hu, Tu, & Cao (2026), *Contact-Dependent Allosteric Ion Gating Shapes Directional Asymmetry in the Bacterial Flagellar Motor* (v1: *...Explains...*), `arXiv:2604.00470`.
5. Zhang, Zhang, Zhang, & Yuan (2023), *PRL* 130:138401, `10.1103/PhysRevLett.130.138401`.
6. Nord et al. (2022), *Nat. Commun.* 13:2925, `10.1038/s41467-022-30295-7`, `PMC9133114` (corrects earlier `PMC9151528`).
7. Block, Blair, & Berg (1989), *Nature* 338:514–518, `10.1038/338514a0`.
8. Block, Blair, & Berg (1991), *Cytometry* 12:492–496, `10.1002/cyto.990120605`.
9. Flynn & Ma (2004), *Biophys. J.* 86:3204–3210, `10.1016/S0006-3495(04)74368-4`, `PMC1304185`.
10. Riley, Das, & Lauga (2018), *Sci. Rep.* 8:10728, `10.1038/s41598-018-28319-8`, `PMC6048115`.
11. Ryu, Berry, & Berg (2000), *Nature* 403:444–447, `10.1038/35000233`.
12. Xing, Bai, Berry, & Oster (2006), *PNAS* 103:1260–1265, `10.1073/pnas.0507959103`, `PMC1360542`.
13. Bai, Lo, Berry, & Xing (2009), *Biophys. J.* 96:3154–3167, `10.1016/j.bpj.2009.01.023`, `PMC2718300`.
14. Meacci, Lan, & Tu (2011), *Biophys. J.* 100:1986–1995, `10.1016/j.bpj.2011.02.045`, `PMC3077703`.
15. Yuan & Berg (2010), *Biophys. J.* 98:2121–2126, `10.1016/j.bpj.2010.01.061`, `PMC2872210`.
16. Lo, Sowa, Pilizota, & Berry (2013), *PNAS* 110:E2544–E2551, `10.1073/pnas.1301664110`, `PMC3710797`.
17. Nord et al. (2017), *PNAS* 114:12952–12957, `10.1073/pnas.1716002114`, `PMC5724282`.
18. Wadhwa, Phillips, & Berg (2019), *PNAS* 116:11764–11769, `10.1073/pnas.1904577116`, `PMC6576217`.
19. Wadhwa, Tu, & Berg (2021), *PNAS* 118:e2024608118, `10.1073/pnas.2024608118`, `PMC8054018`.
20. Wang, Yue, Zhang, & Yuan (2022), *mBio* 13:e00782-22, `10.1128/mbio.00782-22`, `PMC9426426`.
21. Johnson et al. (2024), *Nat. Microbiol.* 9:1282–1292, `10.1038/s41564-024-01630-z`.
22. Hosu, Vrabioiu, & Samuel (2025), *PNAS* 122:e2515291122, `10.1073/pnas.2515291122`, `PMC12704724`.
```
