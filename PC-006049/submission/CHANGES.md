# Changes in Revision Round 2 of PC-006049 (Issue #11823)

This revision addresses both numbered reviewer requests from revision round 2 (`<!-- pc-intake:revision-2 -->` on GitHub issue `#11823`) in full, resolves GitHub issue truncation across `Result`, `Which open part`, and `Earlier submissions this builds on`, and optimizes `verify.py` runtime from `223.6s` down to **`113.9s`** (Python `3.12.16`, NumPy `2.2.6`, SciPy `1.15.3`, offline `/tmp` run via `env -i PATH="$PATH" python3 -W error`, exit `0`, zero warnings).

---

## Request 1: Update `PC-006049/README.md` to Match Revised `SOLUTION.md`

> **Reviewer request 1:** *Please update PC-006049/README.md, the first page shown at your Materials link, to match the revised SOLUTION.md (or replace its write-up with a pointer to that file), because it still states the stale round-0 barrier range, overstates distance optimization as a proof, and rests the lensing conclusion on the single-multipole comparison.*

### What was changed
- **Completely replaced `PC-006049/README.md`** with a clean, concise overview that points directly to [`SOLUTION.md`](SOLUTION.md), [`verify.py`](verify.py), and [`CHANGES.md`](CHANGES.md) and matches revised `SOLUTION.md` 100%.
- **Removed every stale round-0 claim from `README.md`:**
  - Replaced the stale over-narrowed barrier statement with the complete dataset- and prior-dependent numerical WEC–CPL gap ranges across verbatim `cmb_desi` Eq. (A.1), true Lemos–Lewis (`2302.12911`) $\omega_{bc} = 0.141436$, `cmb_bh`, high-$\tau$ CMB priors, and all official CMB lensing bandpower combinations (including all lower Pantheon+ and distance-only values).
  - Explicitly distinguished what is **proved analytically** (Theorems 1–2: convex-cone structure, finite-dimensional staircase reduction, and Pontryagin/KKT necessary conditions) from **numerical optimization results** (all $\chi^2_{\min}$ values and $\Delta\chi^2$ gaps over the discretized cones, since global convexity of the nonlinear $\chi^2$ functional is not proved analytically).
  - Replaced the obsolete single-multipole lensing summary with the full **ACT DR6 v1.2 + Planck PR4 CMB-marginalized bandpower likelihood** results (`19-bin actplanck_baseline`, `9-bin Planck PR4`, `10-bin ACT DR6`, `22-bin extended`, and separate DESI DR1 / SDSS DR16 RSD cross-checks).
  - Ready-to-paste verbatim replacement contents for `PC-006049/README.md` are also provided at the end of this file (identical to `submission/PC-006049/README.md`).

---

## Request 2: Update "Earlier submissions this builds on" (and All Issue-Facing Sections) to Describe WEC/NEC Distance Bounds as Numerical Optimization

> **Reviewer request 2:** *Please also edit the 'Earlier submissions this builds on' section of the issue, which still overclaims a proof of no further distance gain over the whole WEC and NEC cones, so that it describes this as a numerical optimisation result, as your revised write-up does.*

### What was changed
- **Rewrote `## Comparison with known results` in `SOLUTION.md` and the exact replacement block for `Earlier submissions this builds on` below** so it explicitly states: *"As a **numerical optimization result** (not an analytical proof of global optimality), optimizing over the discretized WEC and NEC cones across all 10 datasets and 10 randomized multi-starts per dataset (incl. $u(0)<0$, corroborated via KKT checks and mesh refinement) finds no further distance gain ($\Delta\chi^2_{\rm NEC-WEC}=0.00$)..."*, while clearly restricting the word *"proving"* to the analytically proved structural results (finite-dimensional staircase reduction and Pontryagin/KKT necessary conditions).
- **Prevented GitHub issue auto-truncation across every synced section:** Direct inspection of issue `#11823` showed that in earlier syncs `Which open part` truncated mid-word at `1,500` chars, `Earlier submissions this builds on` truncated mid-word at `2,506` chars, and `Result` truncated at `3,495` chars right before listing any numerical gaps. In this revision:
  - `## Result` is condensed cleanly to **`3,185` chars** (`< 3,200` / `< 3,500`), self-contained and complete with every headline dataset/prior range and caveat, while moving/preserving 100% of all full proofs, equations, DR1$\to$DR2 tables, and sensitivity tables in the Derivation section.
  - `## Which open part` is **`1,398` chars** (`< 1,500` / `< 2,200`).
  - `## Comparison with known results` is **`2,324` chars** (`< 2,400` / `< 2,500`).
- **Audited `SOLUTION.md`, `README.md`, `verify.py`, and all replacement blocks:** Removed the residual historical single-multipole comparison sentence from `SOLUTION.md` Section 5 and the stray multipole tag in `verify.py`'s PPF print line; verified all 25 arXiv IDs and journal DOIs via arXiv and INSPIRE-HEP APIs.

---

## Verification & Performance Improvement in `verify.py`

- **Exact algorithmic speedup (`223.6s` $\to$ `113.9s`, ~2$\times$ faster, well under the 150 s target and 300 s judge limit):**
  1. Replaced the scalar 120-step Python RK4 loop in linear-growth integration (`solve_D1_md`, `solve_D1_md_batch`, `solve_growth_rsd_batch`) with an equivalent 7-step Hillis–Steele 2$\times$2 matrix prefix-scan RK4 product (agreeing to `2.87e-15`, machine precision).
  2. Replaced the sequential $M$-pass forward finite-difference loop in Section 7b (`fg_W` and `fg_W_ref`) with the slice-local chain-rule + Envelope-theorem Jacobian `gl_bp_val_and_grad_u`, self-checked inside `verify.py` against central finite differences to relative error `< 1e-5` across all three modes (`none`, `desi`, `sdss`), plus safe warm-started Halofit Newton polish with bisection fallback.
- **Exact numerical match & two small gradient-precision refinements:** All Sections 1–7a and all 45 main + true Lemos–Lewis + `Pantheon+_lock` joint lensing/RSD runs match previous `verify.py` verbatim to every printed digit. Because the chain-rule+envelope gradient is ~250$\times$ more accurate than the previous `ep = 1e-5` forward finite difference, L-BFGS-B sharpened two WEC minima slightly:
  - `DES-Dovekie (+free dmB + AP19)`: WEC `-0.14 -> -0.15` (CPL `-4.98`, Gap `+4.84 -> +4.83`).
  - `Grid refinement M=22 -> M=65 (AP19, sig_tau=0.006)`: `+None` `diff = +0.00000` (`+10.0626`), `+Pantheon+` `diff = +0.00000` (`+3.1599`), and `+DES-Dovekie` `M=22 +4.7209 -> M=65 +4.6836` (`diff = -0.03725`, resolving the finer knot at $z = 0.0375$ between $z = 0.03$ and $0.04$).
  Both updated values are reflected consistently across `SOLUTION.md`, `README.md`, and the issue replacement blocks below.

---

## Updated GitHub Issue & Repository Fields

Ready-to-paste replacement text for GitHub issue `#11823` and `PC-006049/README.md`:

### 1. Issue Title

```text
[PC-6049] Solution: Numerical variational bounds on w>=-1 dark energy, SN low-z calibration, CMB omega_m(tau), and ACT DR6 + Planck PR4 lensing
```

### 2. `Which open part does this address?`

```markdown
PC-006049 poses two coupled open questions (DESI DR1 `2404.03002` Sec. 5.2, DESI DR2 `2503.14738` Dark Energy section / Fig. 11, *CosmoVerse White Paper* `2504.01669` Sec. 2.3.4, and Gialamas `2611.40843` Sec. 5):
1. *Does the joint preference for dynamical / phantom-crossing dark energy persist after testing SN calibration and sample selection, BAO and CMB likelihood choices, and flexible expansion histories?*
2. *If it persists, do distance and growth data require a physical $w = -1$ crossing, or can they be explained by evolving dark energy with $w \ge -1$?*

Prior 2024–2026 studies tested restricted parametric non-phantom families—Algebraic Thawing ($p \le 30$, `2503.14743`), truncated CPL $\mathrm{tCPL}(-1)$ and Higgs-like scalars on DES-SN5YR (`2506.21542`, `2611.40843`), or fixed-$(\theta_*,\omega_b,\omega_c)$ geometric inequalities (`2412.13894`)—leaving open whether arbitrary $w(z)\ge -1$ or AdS-collapsing potentials match CPL across all four modern SN sets (including recalibrated **DES-Dovekie** `2511.07517`), and whether full ACT DR6 + Planck PR4 CMB lensing bandpowers and RSD break any distance degeneracy. We address this feasibility question numerically across discretized $\mathcal{C}_{\rm quint^+}$, $\mathcal{C}_{\rm WEC}$, and $\mathcal{C}_{\rm NEC}$ cones and unify SN calibration, BAO bin-removal, CMB $\omega_m(\tau)$, and full lensing+RSD diagnostics offline.
```

### 3. `Earlier submissions this builds on`

```markdown
- **Earlier Physics Commons submissions:** Searching `OpenRSI-Foundation/physics-commons` for `[PC-6049]` and `PC-006049` finds only our earlier submission **#11823**, updated by this revision (`CHANGES.md`).
- **DESI DR2 Extended DE (`2503.14743`) & Gialamas et al. (`2506.21542`, `2611.40843`):** Prior studies tested 2–3 parameter non-phantom ansätze (`AlgThaw(p<=30)`, `tCPL(-1)`, Higgs-like scalars). On DESI DR2 + `cmb_desi` distances, our numerical variational `quint+` optima beat `AlgThaw` by $1.1$–$3.3$ and `tCPL(-1)` by $0.8$–$2.6$ across all four SN sets (DES-SN5YR: `+2.33`/`+2.26` for `quint+`/WEC vs. `tCPL(-1)` `+3.11` [Gialamas `+3.7`]; **DES-Dovekie**: `+2.18`/`+2.17`; Pantheon+: `+0.72`/`+0.27`). As a **numerical optimization result** (not an analytical proof of global optimality), optimizing over the discretized WEC and NEC cones across all 10 datasets and 10 randomized multi-starts per dataset (incl. $u(0)<0$, corroborated via KKT checks and mesh refinement) finds no further distance gain ($\Delta\chi^2_{\rm NEC-WEC}=0.00$), shows NEC-violating $z\ge 1.5$ histories prefer $u_{\rm hi}=+0.19$ due to Ly$\alpha$ BAO, and shows SN narrowing relies on a low-$z$ step that worsens $\chi^2_{\rm CMB}$.
- **Lewis & Chamberlain (`2412.13894`):** Extending fixed-$(\theta_*,\omega_b,\omega_c)$ geometric inequalities, we jointly optimize $(\omega_b,\omega_{bc})$ and discretized $\omega_{\rm DE}(z)$ against correlated covariances, proving staircase reduction and KKT/Pontryagin necessary conditions analytically and computing numerical $\Delta\chi^2$ gaps.
- **Efstathiou (`2408.07175`, `2611.37391`), Popovic et al. (`2511.07517`), Ormondroyd et al. (`2509.13220`), Lemos & Lewis (`2302.12911`), & lensing/RSD (`2304.05202`, `2304.05203`, `2206.07773`, `2411.12021`):** Schur-complement projection shows a `+0.0359±0.0121` mag (`3.0σ`) non-DES step persists in DES-Dovekie (collapsing WEC/CPL to `-0.44/-2.81`; `-0.15/-4.98` with 19-bin lensing); we map CMB $\omega_m(\tau)$ sign reversal, quantify DESI Eq. (A.1)'s $\omega_{\nu,0}$ offset vs. Lemos–Lewis, and jointly optimize against official ACT DR6 v1.2 + Planck PR4 CMB-marginalized bandpowers, lifting verbatim `cmb_desi` gaps to `+3.16`–`+6.29` (`+10.06` No SN) at $\sigma_\tau=0.006$ and `+2.35`–`+5.48` (`+9.30` No SN) at $\sigma_\tau=0.010$.
```

### 4. `Claim`

```text
partial result
```

### 5. `Result`

```markdown
We decompose the apparent phantom-crossing ($w(z)<-1$ at $z\gtrsim0.5$) signal in DESI DR2 BAO, early-CMB priors, SNe Ia, and CMB lensing into four results (proofs/tables in the Derivation section):

1. **Proved Structure & Numerical Distance Bounds:** For minimally coupled late-time DE on $[0,z_*]$ with standard $(r_*,r_d)$, we **prove analytically** (Theorems 1–2) that positive-potential quintessence (`quint+`, $-1\le w\le1$), WEC ($u\ge0,u'\ge0$), and NEC ($u'\ge0$, allowing $u(0)<0$ AdS) are convex cones in $u\equiv\omega_{\rm DE}(z)$, $\inf\chi^2$ over WEC/NEC reduces to finite staircases ($\le1$ jump/data-free interval), and stationary controls obey KKT/Pontryagin conditions (bang-bang $w\in\{-1,+1\}$ for `quint+`). Global convexity of $\chi^2$ is **not** proved analytically; all $\chi^2_{\min}$ and $\mathrm{Gap}=\chi^2_{\min}(\mathrm{WEC})-\chi^2_{\min}(\mathrm{CPL})$ are **numerical optimization results** corroborated by gradients, KKT checks, $M=65$–$235$ ($z_{\rm cut}=1089$) refinement, and multi-starts ($|\Delta\chi^2_{\rm NEC-WEC}|\le4.6\times10^{-13}$). Distance-only gaps: verbatim `cmb_desi` Eq. (A.1) gives `+7.34` (No SN) and `+0.27`–`+3.36` (`+0.27` Pantheon+ [`+1.45` locked $z\le0.0101$], `+2.17` Dovekie, `+2.26` DESY5, `+3.36` Union3; SN fits worsen $\chi^2_{\rm CMB}$ by `+0.82`–`+1.87`); true Lemos–Lewis (`2302.12911`, $\omega_{bc}=0.141436$) gives `+5.73` and `-0.82`–`+1.97` (`+0.36` locked Pantheon+); Plik+ACT (`cmb_bh`) gives `+9.29` and `+1.63`–`+5.06`.

2. **SN Calibration Collapse:** One low-$z$/high-$z$ step $\Delta m_B$ yields `+0.0359±0.0121` mag (`3.0σ`, DES-Dovekie), `+0.0438±0.0117` (`3.7σ`, DES-SN5YR), `+0.0408±0.0156` (`2.6σ`, Union3), and `+0.0169±0.0105` (Pantheon+), collapsing Dovekie WEC/CPL to `-0.44/-2.81` (`1.2σ`; `-0.15/-4.98` [`1.8σ`] with 19-bin lensing).

3. **BAO Localization & CMB $\omega_m(\tau)$:** Dropping LRG2 ($z=0.706$) cuts BAO+CMB `+7.34 -> +3.77` (`+Dovekie` `+2.17 -> +0.59`). Shifting $\omega_m(\tau)$ (`2611.37391`) moves distance gaps from `+11.77`/`+3.99`–`+7.50` (SPA, $\tau=0.051$) and `+4.78`/`-1.47`–`+1.13` (SPA-no-$\tau$, $\tau=0.076$) to `+1.06`/`-3.79`–`-2.21` (High-$\tau$ P-ACT, $\tau=0.11$, sign reversal on all SNe).

4. **ACT DR6 + Planck PR4 CMB Lensing & RSD:** Joint fits to official CMB-marginalized bandpowers (profiling $\Delta\tau$, CAMB-FFP10-anchored Limber+EH99+Halofit) lift verbatim `cmb_desi` 19-bin `actplanck_baseline` gaps to `+10.06` (No SN) and `+3.16`–`+6.29` (`+3.16` Pantheon+ [`+5.00` locked], `+4.72` Dovekie, `+4.90` DESY5, `+6.29` Union3) at $\sigma_\tau=0.006$, and `+9.30`/`+2.35`–`+5.48` at $\sigma_\tau=0.010$ (Lemos–Lewis: `+8.84`/`+2.21`–`+5.20`, `+7.98`/`+1.37`–`+4.31`; PR4 9-bin `+8.86`/`+2.03`–`+5.10`; ACT 10-bin `+10.39`/`+3.20`–`+6.47`; 22-bin `+10.76`/`+3.71`–`+6.92`; +DESI/SDSS RSD `+9.16`–`+10.48`/`+3.70`–`+7.41`).

**Synthesis:** The signal splits into (a) a low-$z$ SN feature removed by a `+0.036`–`0.044` mag step and (b) a $z\sim0.7$ BAO + CMB $\omega_m$ + lensing mismatch not bridged by our numerically optimal $w\ge-1$ or NEC-AdS histories under low-$\tau$ priors, yet vanishing if $\tau\gtrsim0.08$–$0.11$ lowers CMB $\omega_m$.
```

### 6. `PC-006049/README.md`

Replace the repository's `PC-006049/README.md` verbatim with `submission/PC-006049/README.md` (included in full in this submission directory):

````markdown
# PC-006049: Physical vs. Systematic Origin of the Apparent Phantom-Crossing Dark Energy Signal in DESI BAO, CMB, and Type Ia Supernovae

**Claim:** `partial result`

This directory contains the revised submission for **PC-006049** (GitHub issue `#11823`). The complete mathematical derivations, proofs of Theorems 1–2, full quantitative tables, validation checks, and verified references are in **[`SOLUTION.md`](SOLUTION.md)**; the standalone offline verification script is **[`verify.py`](verify.py)**; and the revision summary plus updated issue fields are in **[`CHANGES.md`](CHANGES.md)**.

## Overview of Revised Results

1. **Analytical Variational Structure (Proved) & Discretized Distance Bounds (Numerical Optimization Results):**
   - **Proved analytically (Theorems 1–2 in `SOLUTION.md`):** Minimally coupled late-time dark energy on $[0, z_*]$ (with standard pre-recombination sound horizons $r_*, r_d$) forms convex cones in $u(z) \equiv \omega_{\rm DE}(z)$ for positive-potential canonical quintessence ($\mathcal{C}_{\rm quint^+}$: $-1 \le w \le +1$), Weak Energy Condition histories ($\mathcal{C}_{\rm WEC}$: $u \ge 0, u' \ge 0$), and Null Energy Condition histories ($\mathcal{C}_{\rm NEC}$: $u' \ge 0$, allowing $u(0) < 0$ AdS); $\inf \chi^2$ over $\mathcal{C}_{\rm WEC}/\mathcal{C}_{\rm NEC}$ reduces to finite staircases with at most one jump per data-free redshift interval; and stationary controls satisfy Pontryagin/KKT necessary conditions (bang-bang $w \in \{-1, +1\}$ for $\mathcal{C}_{\rm quint^+}$).
   - **Numerical optimization results (global convexity of the nonlinear $\chi^2$ functional is not proved analytically):** Corroborated via analytical gradients, KKT complementarity checks ($\ge 97.5\%$ bang-bang, $|\Psi_{\rm act}| \le 1.87\times 10^{-4}$), grid refinement ($M = 65$–$235$, $z_{\rm cut} = 1089$), and randomized multi-starts (10 NEC starts including $u_0 < 0$, 6 `quint+`, 6 CPL per dataset; $\max|\chi^2_{\rm NEC} - \chi^2_{\rm WEC}| = 4.55\times 10^{-13}$), the distance-only numerical gap $\mathrm{Gap}(\mathrm{WEC}\text{ vs. }\mathrm{CPL}) \equiv \chi^2_{\min}(\mathcal{C}_{\rm WEC}) - \chi^2_{\min}(\mathrm{CPL})$ is:
     - **Verbatim DESI DR2 Eq. (A.1) (`cmb_desi`):** **$+7.34$** (No SN) and **$+0.27$ to $+3.36$** with SNe (`+0.27` Pantheon+ [`+1.45` locking $z \le 0.0101$], `+2.17` DES-Dovekie, `+2.26` DES-SN5YR, `+3.36` Union3); every SN fit narrows the total distance gap via a low-$z$ step that worsens $\chi^2_{\rm CMB}$ ($+0.82$ to $+1.87$).
     - **True Lemos–Lewis (`2302.12911`) $\omega_{bc} = 0.141436$ ($\omega_m = 0.14208$):** **$+5.73$** (No SN) and **$-0.82$ to $+1.97$** with SNe (`-0.82` Pantheon+ [`+0.36` locked], `+1.03` DES-Dovekie, `+1.06` DES-SN5YR, `+1.97` Union3).
     - **Plik + ACT DR6 lensing compressed prior (`cmb_bh`):** **$+9.29$** (No SN) and **$+1.63$ to $+5.06$** with SNe.

2. **Supernova Low-$z$ Calibration Collapse:**
   Analytically marginalizing a single low-$z$/high-$z$ magnitude step $\Delta m_B$ yields $+0.0359 \pm 0.0121\;\mathrm{mag}$ ($3.0\sigma$) on DES-Dovekie, $+0.0438 \pm 0.0117\;\mathrm{mag}$ ($3.7\sigma$) on DES-SN5YR, $+0.0408 \pm 0.0156\;\mathrm{mag}$ ($2.6\sigma$) on Union3, and $+0.0169 \pm 0.0105\;\mathrm{mag}$ ($1.6\sigma$) on Pantheon+, collapsing DES-Dovekie numerical WEC to $-0.44$ and CPL to $-2.81$ ($1.2\sigma$; $-0.15 / -4.98$ [$1.8\sigma$] with 19-bin lensing), matching $z > 0.1$ excision.

3. **DESI BAO Localization & CMB $\omega_m(\tau)$ Phase Transition:**
   Dropping LRG2 ($z = 0.706$) cuts the BAO+CMB numerical gap from $+7.34 \to +3.77$ (`+DES-Dovekie`: $+2.17 \to +0.59$). Shifting CMB $\omega_m(\tau)$ along the optical-depth degeneracy (`2611.37391`) moves distance-only numerical gaps from $+11.77$ / $+3.99$–$+7.50$ (SPA, $\tau = 0.051$) through $+4.78$ / $-1.47$–$+1.13$ (SPA-no-$\tau$, $\tau = 0.076$) to $+1.06$ / $-3.79$–$-2.21$ (High-$\tau$ P-ACT, $\tau = 0.11$, reversing sign across all four SN compilations).

4. **Full ACT DR6 + Planck PR4 CMB Lensing Bandpowers & RSD Degeneracy Breaking:**
   Evaluating and jointly re-optimizing against the **official ACT DR6 v1.2 and Planck PR4 CMB-marginalized bandpower likelihoods** (including the ~18% ACT$\times$Planck cross-covariance, Hartlap debiasing, and coherent $\Delta\tau$ profiling via a CAMB-FFP10-anchored nonlinear Limber + EH99 + Takahashi-2012 Halofit pipeline cross-validated to $0.15\%$ on $L \le 700$ against an independent ACT CAMB fiducial spectrum) widens the verbatim `cmb_desi` numerical WEC–CPL gaps across every dataset:
   - **19-bin `actplanck_baseline` ($8 \le L \le 763$, $\sigma_\tau = 0.006$):** **$+10.06$** (No SN) and **$+3.16$ to $+6.29$** with SNe (`+3.16` Pantheon+ [`+5.00` locking $z \le 0.0101$], `+4.72` DES-Dovekie, `+4.90` DES-SN5YR, `+6.29` Union3).
   - **19-bin `actplanck_baseline` (widened $\sigma_\tau = 0.010$):** **$+9.30$** (No SN) and **$+2.35$ to $+5.48$** with SNe.
   - **True Lemos–Lewis $\omega_{bc} = 0.141436$ + 19-bin `actplanck_baseline`:** **$+8.84$** (No SN) and **$+2.21$ to $+5.20$** with SNe at $\sigma_\tau = 0.006$; **$+7.98$** (No SN) and **$+1.37$ to $+4.31$** at $\sigma_\tau = 0.010$.
   - **Standalone, extended, and separate RSD cross-checks ($\sigma_\tau = 0.006$, verbatim `cmb_desi`):** Planck PR4 alone (9 bins) $+8.86$ / $+2.03$–$+5.10$; ACT DR6 alone (10 bins) $+10.39$ / $+3.20$–$+6.47$; 22-bin extended $+10.76$ / $+3.71$–$+6.92$; `+DESI DR1` ShapeFit $f\sigma_{s8}$ $+10.48$ / $+3.70$–$+6.78$; `+SDSS DR16` $f\sigma_8$ $+9.16$ / $+5.06$–$+7.41$.

## Reproduce

```bash
env -i PATH="$PATH" python3 -W error verify.py
```

- **Dependencies:** Python 3 standard library, `numpy`, and `scipy` only (zero network access; all official covariances and bandpower likelihoods embedded offline).
- **Verified environment & runtime:** Tested from `/tmp` on Python `3.12.16`, NumPy `2.2.6`, and SciPy `1.15.3`; exits `0` with zero warnings in `113.9s`.

## Files

- [`SOLUTION.md`](SOLUTION.md) — Complete write-up (7 required sections, Theorems 1–2 proofs, full tables, modeling sensitivities, verification summary, and 26 verified references).
- [`verify.py`](verify.py) — Self-contained offline verification script reproducing every number and assertion in `SOLUTION.md`.
- [`CHANGES.md`](CHANGES.md) — Revision round-2 log and ready-to-paste replacement text for GitHub issue `#11823` and repository fields.
````
