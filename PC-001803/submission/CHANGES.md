# Changes Addressing Issue #11678 Review Requests (PC-001803 / PC-1803)

## Revision Round 2 (`pc-intake:revision-2`, Comment 4)

### Request #1: Reconcile Sec. 4.2 Fixed-Branching-Ratio Table with Chu & Pradler (2024) Table 1 (`arXiv:2310.06611`) and Correct the `10^2:1` / `5.15 MeV` Statement

**Reviewer points:**
1. Under the same *Planck* window ($2.66 \le N_{\rm eff} \le 3.33$), our previous Sec. 4.2 table gave `6.09` and `4.75 MeV` at $\mathrm{Br}_{\rm EM}:\mathrm{Br}_\nu = 1:10^4$ (Dirac, complex scalar) vs. Chu & Pradler's published `4.1–4.3` and `3.8–3.9 MeV`, and `1.36` and `1.13 MeV` at `10^4:1` vs. published `2.5–3.0` and `2.0–2.9 MeV`. We were asked to either reproduce the published column before quoting ACT DR6 values, or remove/clearly relabel the table and every statement resting on it (including the *Planck* overlap ranges).
2. Correct the factual error stating that only ratios $\gtrsim 10^3:1$ stay below `5.15 MeV`, since our own table gave `5.01 MeV` for the complex scalar at `10^2:1` (`P-ACT-LB+He`).

**Root cause diagnosed:**
Our previous Sec. 4.2 table integrated **Escudero's (2019, `arXiv:1812.05605` Eqs. 4.4–4.8) 2-sector non-instantaneous ODE** (locking $T_\chi$ to the dominant SM bath, setting $\mu_\nu = \mu_\chi = 0$, using Maxwell–Boltzmann weak rates and constant non-relativistic $\langle\sigma v\rangle_{\rm eff} = 4\times 10^{-26}\,\mathrm{cm^3/s}$, and omitting $s$-/$p$-wave velocity dependence, chemical freeze-out $\mu_\chi$, and separate $\nu_e$/$\nu_{\mu,\tau}$ evolution). At Escudero's $\langle\sigma v\rangle_{\rm eff} = 3\times 10^{-26}\,\mathrm{cm^3/s}$, this ODE reproduces Escudero Tables 2, 6 (charged/complex scalar: `5.32` vs. `5.3 MeV` at `1:10^4`, `1.00` vs. `1.0 MeV` at `10^4:1`), and 8 (Dirac: `6.86` vs. `6.9 MeV` at `1:10^4`) to $\le 0.052\text{ MeV}$; shifting $\langle\sigma v\rangle_{\rm eff}$ to $4\times 10^{-26}\,\mathrm{cm^3/s}$ gives `6.09/4.75 MeV` (`1:10^4`) and `1.36/1.13 MeV` (`10^4:1`). Labeling that 2-sector Escudero table an *"ACT DR6 update of Chu & Pradler (2024) Table 1"* was an exact mislabeling.

**What we revised (`SOLUTION.md` Result, Sec. 4.2, Verification, Comparison; `verify.py` `[A6b]`, `[A6c]`; `README.md`):**

1. **Separated Sec. 4.2 into two explicitly labeled tables (`Table 4.2a` and `Table 4.2b`):**
   - **Table 4.2a — Direct ACT DR6 re-evaluation of Chu & Pradler (2024) Table 1 from their official published Figs. 2 & 3 vector curves (`arXiv:2310.06611`, `Fig/{DS,DP,SS,SP}_Nefflog.pdf`):**
     - Embedded the exact integer-MeV $N_{\rm eff}(m)$ coordinates from the official `arXiv:2310.06611` figure PDFs (calibrated to $10^{-4}$ against the plotted `2.984 / 3.044 / 3.104` reference lines) in `verify.py` (`[A6b-CP]`).
     - **Reproduced all 20 published *Planck* Table 1 entries (`2.66 <= N_eff <= 3.33`) to $\le 0.182\text{ MeV}$** via log-$m$ linear interpolation (agreeing with monotonic PCHIP interpolation to $\le 0.071\text{ MeV}$ across all *Planck* and ACT DR6 thresholds) BEFORE quoting the ACT DR6 bounds. Side-by-side reconciliation of the four ratios flagged by the reviewer:

| Candidate & $\mathrm{Br}_{\rm EM}:\mathrm{Br}_\nu$ | Old Mislabelled *Planck* (`4e-26` Escudero) | Published Chu & Pradler Tab. 1 (*Planck*) | **New Table 4.2a Fig. *Planck* ($2.66/3.33$)** | **New Table 4.2a `P-ACT-LB+He` 2s** | **New Table 4.2a `P-ACT-LB` 2s** | **New Table 4.2a `P-ACT-LB+D+He` 2s** | **New Table 4.2a 1-tail ($<3.08$)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Dirac ($s / p$) `1:10^4` | `>6.09` | `>4.1 / >4.3` | **`>4.14 / >4.26`** | **`>8.07 / >7.80`** | **`>9.43 / >8.76`** | **`>10.25 / >9.34`** | **`>13.88 / >11.89`** |
| cScalar ($s / p$) `1:10^4` | `>4.75` | `>3.8 / >3.9` | **`>3.62 / >3.80`** | **`>7.04 / >7.05`** | **`>8.16 / >7.92`** | **`>8.89 / >8.47`** | **`>12.29 / >10.81`** |
| Dirac ($s / p$) `10^4:1` | `>1.36` | `>2.5 / >3.0` | **`>2.36 / >2.96`** | `>3.35 / >4.71` | `>3.56 / >5.02` | `>3.66 / >5.25` | `>3.98 / >5.98` |
| cScalar ($s / p$) `10^4:1` | `>1.13` | `>2.0 / >2.9` | **`>2.06 / >2.81`** | `>3.09 / >4.47` | `>3.34 / >4.80` | `>3.48 / >4.97` | `>3.88 / >5.76` |
| Dirac ($s / p$) `1:1` | `>4.93` | `>5.0 / >5.7` | **`>5.13 / >5.78`** | **`>8.61 / >9.45`** | **`>9.45 / >10.24`** | **`>9.92 / >10.68`** | **`>11.88 / >12.43`** |
| cScalar ($s / p$) `1:1` | `>4.54` | `>4.8 / >5.2` | **`>4.65 / >5.36`** | **`>7.33 / >9.23`** | **`>7.81 / >10.08`** | **`>8.07 / >10.51`** | **`>9.31 / >12.41`** |
| Dirac ($s / p$) `0:1` | `>11.03` | `>11.2 / >11.2` | **`>11.28 / >11.33`** | **`>15.92 / >15.80`** | **`>16.85 / >16.64`** | **`>17.50 / >17.13`** | **`>20.80 / >20.41`** |
| cScalar ($s / p$) `0:1` | `>8.39` | `>8.7 / >8.7` | **`>8.70 / >8.70`** | **`>13.35 / >13.35`** | **`>14.22 / >14.23`** | **`>14.68 / >14.69`** | **`>16.38 / >16.40`** |
| Dirac ($s / p$) `1:0` | `>9.2` (Esc.) | `>9.5 / >9.5` | **`>9.68 / >9.68`** | **`>8.86 / >8.85`** | **`>9.05 / >9.05`** | **`>9.85 / >9.85`** | — |
| cScalar ($s / p$) `1:0` | `>6.5` (Esc.) | `>6.9 / >6.9` | **`>6.90 / >6.90`** | **`>6.06 / >6.06`** | **`>6.27 / >6.26`** | **`>7.07 / >7.07`** | — |

     - Every `1:0`, `1:1`, `1:10^4`, and `0:1` entry in Table 4.2a shifts strictly above $5.15\text{ MeV}$ under ACT DR6 ($\ge 7.80\text{ MeV}$ Dirac, $\ge 6.06\text{ MeV}$ complex scalar); only `10^4:1` stays below $5.15\text{ MeV}$ across all datasets for $s$-wave (`3.35–3.98 / 3.09–3.88 MeV`) and under `+He` (`4.71 / 4.47`), `P-ACT-LB` (`5.02 / 4.80`), and cScalar `+D+He` (`4.97 MeV`) for $p$-wave (while Dirac $p$-wave `+D+He` reaches `5.25 MeV` and both reach `5.98 / 5.76 MeV` under 1-tail).
   - **Table 4.2b — Relabeled independent 2-sector Escudero (2019) ODE benchmark (`<sv>_eff = 4e-26 cm^3/s`):**
     - Expanded validation in `verify.py` (`[A6b]`) to check **21 pure/mixed entries across Escudero Tables 2, 6, & 8** (`<sv>_eff = 3e-26 cm^3/s`) to `max diff 0.052 MeV` (explicitly noting Escudero Table 8's typographical `0.6 MeV` at Dirac `10^4:1 <3.33`, where `<3.57 -> 1.02` vs. `1.0` and `<3.095 -> 1.59` vs. `1.6`).
     - Clearly relabeled Table 4.2b and every statement referencing it as an independent 2-sector Escudero ODE benchmark (with its own *Planck* overlap ranges), explaining the exact physical/methodological causes of its offset vs. Table 4.2a.
   - **Cross-checked Sec. 4.3 global minimal-mDM closure against Table 4.2a:** Added an explicit assertion in `verify.py` (`[A6c]`) verifying that our parameter-free global neutrino-dominated lower floor (`glob_bounds`: Dirac `>7.77, 8.72, 9.29, 11.76 MeV`; cScalar `>6.95, 7.84, 8.38, 10.68 MeV`) **strictly conservatively bounds from below** every Chu & Pradler neutrino-dominated (`1:10^4` and `0:1`, $s$- and $p$-wave) curve in Table 4.2a across *Planck* and all ACT DR6 datasets (in addition to conservatively bracketing Chu & Pradler Table 3 from below).

2. **Corrected the `10^2:1` / `5.15 MeV` statement (`SOLUTION.md` Sec. 4.2 & `verify.py` `[A6b]`):**
   - **Removed** the erroneous claim *"Only highly EM-dominated mixed ratios ($\mathrm{Br}_{\rm EM}:\mathrm{Br}_\nu \gtrsim 10^3:1$) stay below $5.15\text{ MeV}$."*
   - **Replaced** with the exact verified statement for Table 4.2b: Dirac stays below $5.15\text{ MeV}$ only at `10^3:1` and `10^4:1` (`3.58–4.23 / 1.68–1.83 MeV`, since Dirac `10^2:1` is `5.55–7.20 MeV`), whereas **complex-scalar `10^2:1` already dips slightly below the $z=17.2$ ceiling $5.15\text{ MeV}$ under `P-ACT-LB+He` (`5.01 MeV`, still above the $z=16.0$ ceiling $4.45\text{ MeV}$**, and exceeding $5.15\text{ MeV}$ under `P-ACT-LB` `5.42`, `+D+He` `5.65`, and 1-tail `6.54 MeV`), with `10^3:1` and `10^4:1` below $5.15\text{ MeV}$ across all datasets (`3.16–3.77 / 1.42–1.55 MeV`). Added explicit assertions in `verify.py` checking `4.45 < esc2_bounds[("cScalar", "10^2:1")]["he"] < 5.15`.

3. **Prevented GitHub Issue Truncation (`SOLUTION.md`):**
   - Tightened the four sections quoted into the public GitHub issue body strictly below truncation limits while preserving full technical derivations in `## Derivation` and `## Verification`: `## Result` = **3,362 chars** ($\le 3400$), `## Which open part` = **1,326 chars** ($\le 1400$), `## Sources` = **2,405 chars** ($\le 2700$), and `## Comparison with known results` = **1,937 chars** ($\le 2400$).
   - Verified `python3 -W error verify.py` completes in **101.26 s** with exit code `0` and zero warnings.

---

## Summary of Preserved Revision Round 1 Changes (`pc-intake:revision-1`, Comment 2)

All Revision Round 1 resolutions remain intact and verified:
- **Round 1 Request #1:** Non-instantaneous coupled $(T_\gamma, T_\nu)$ neutrino-decoupling ODE (`[A6b]`, `[A6c]`), explicit permitted $\mathrm{Br}_{\rm EM}$ bounds for minimal fractional mDM ($f_\chi \le 0.4\%$), global neutrino-dominated floors (`Dirac > 7.77–11.76 MeV`, `cScalar > 6.95–10.68 MeV`), Chu & Pradler Table 3 extension down to $2\text{--}5\text{ MeV}$, and explicit non-minimal / free-$Y_p$ scope caveats.
- **Round 1 Request #2:** Withdrawal of the overbroad SARAS 3 sky-isotropic sinusoid exclusion; explicit reporting of EDGES FG ($\mathbb{E}[\zeta]=0.702, 1.35\sigma$), the two $84\text{ mK}$ `figure1`-fitted pure sinusoids ($1.062\text{--}1.064, 2.19\sigma$), their $60\text{ mK}$ joint-fit scaling ($0.757\text{--}0.761, 1.48\text{--}1.49\sigma$), and their near-equivalence to Singh et al.'s (2022) published 98% ($2.05\sigma$) empirical-residual non-detection.

---

## Updated Public Issue Metadata

- **Issue:** `OpenRSI-Foundation/physics-commons#11678`
- **Issue Title:** `[PC-1803] Solution: Model-independent CMB-21cm heating identity and ACT DR6 bounds on millicharged dark matter for the EDGES 78 MHz trough`
- **Synced `README.md`:** Created/updated `/workspace/submission/PC-001803/README.md` so all headline numbers, Chu & Pradler Table 1 / Escudero reconciliation, `10^2:1` complex-scalar `5.01 MeV` nuance, scope caveats, and verification runtime (`101.26 s`) match `SOLUTION.md` and `verify.py` 100%.
- **Public Issue Truncation Check:** `## Result` (3,362 chars $\le 3400$), `## Which open part` (1,326 chars $\le 1400$), `## Sources` (2,405 chars $\le 2700$), and `## Comparison with known results` (1,937 chars $\le 2400$) — zero mid-sentence truncations when rendered into the GitHub issue body.
