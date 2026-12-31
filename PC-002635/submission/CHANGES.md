# Revision Summary for PC-002635 (Issue #14877)

This document summarizes all revisions made to `SOLUTION.md` and `verify.py` in direct response to the three reviewer requests on `OpenRSI-Foundation/physics-commons#14877`.

---

## Request 1: Explicit Constant-$\eta$ Assumption, Dropping `"parameter-free"`, Full $\eta(D)\,F_D(D) = m$ Solutions & Saturation Audit, and Low-Disorder Audit

> *Reviewer request 1:* "Please state in Theorem 1 (Sec. 1.1-1.2) that solving F_D(D) = m/eta assumes a disorder-independent pinning gain eta = eta_sat, drop 'parameter-free', and show that pinning is saturated at each quoted D_lim or solve eta(D) F_D(D) = m with Eisterer's fitted eta(D). This matters most for the low-disorder cases, such as eta = 1.25 at m = 1.0 (D = 0.56 K), on which the claim that warm-up shortens lifetime rests."

### Changes Made
1. **Dropped `"parameter-free"` everywhere:** Removed all occurrences of `"parameter-free"` from `SOLUTION.md` and `verify.py`. Theorem 1 is now labeled **$\Delta n$-free two-sided disorder-to-margin bounds**, explicitly enumerating all empirical inputs ($\alpha_p = 3.0$, $K_\rho = -16.5$, $\nu_0 = 2.5\times 10^7\text{ s}^{-1}$, pristine $(T_{c,p}, n_p)$, and Eisterer's pinning-efficiency curve $\eta(D)$).
2. **Explicit constant-$\eta$ assumption & generalized Theorem 1(c) (Sec. 1.1–1.2):** Explicitly stated that reducing $\eta(D)\,F_D(D) = m$ to $F_D(D) = m/\eta_{\text{sat}}$ assumes a disorder-independent saturated pinning gain $\eta(D) = \eta_{\text{sat}}$. Generalized Theorem 1(c) to any bounded pinning curve $\eta(D) \in [1, \eta_{\text{sat}}]$, proving both preservation of the two-sided defect-envelope ordering $D_{\text{lim}}^{\text{full,dirty,large}} \le D_{\text{lim}}^{\text{full,large}} \le D_{\text{lim}}^{\text{full}} \le D_{\text{lim}}^{\text{full,small}}$ and the saturation upper-bound inequality $D_{\text{lim}}^{\text{full},k}(m) \le D_{\text{lim}}^{\text{sat},k}(m)$ without requiring concavity or unimodality (while numerically asserting unimodality of $g_k(D)$ across all evaluated cuprate tapes, modes, and annealing models).
3. **Direct extraction of Eisterer (2025) $\eta(D) = \eta_{\text{sat}}\tanh((D + D_0)/D_n)$ & digitization correction:** Extracted $(\eta_{\text{sat}}, D_n, D_0)$ directly from Eisterer (2025)'s vector Fig. 1 (`full_jc.pdf`, arXiv:2409.01376) and published Fig. 4 (`10.1088/1361-6668/ae1553`), reproducing all five Fig. 1 break-even values $D_{\text{lim}}^{\text{lin}}(m = 1.0)$ to $\le 0.01\text{ K}$. This uncovered visual misreadings of $\eta_{\text{sat}}$ in the prior submission — most notably `SP SCS13 S` (corrected from $2.75$ to **$2.31$**, $D_n = 3.16\text{ K}$, correcting $D_{\text{lim}}^{\text{lin}}(1.0)$ from $9.05\text{ K}$ to Fig. 1's actual $7.72\text{ K}$), as well as `SP SCS09 P` ($1.85 \to 1.88$, $D_n = 1.84\text{ K}$), `SP SCS09 U` ($1.95 \to 1.97$, $D_n = 4.66\text{ K}$), `SP SCS09 S` ($2.85 \to 2.73$, $D_n = 4.10\text{ K}$), and `SuN HCN S` ($3.25 \to 3.05$, $D_n = 4.13\text{ K}$).
4. **Full $\eta(D)\,F_D(D) = m$ solutions & saturation fractions at every quoted $D_{\text{lim}}$ (Table 1):** All subsequent tables solve the full $\eta(D)\,F_D(D) = m$ equation rather than assuming $\eta = \eta_{\text{sat}}$. Table 1 reports both full and saturated $D_{\text{lim}}$ alongside $\eta(D_{\text{lim}}^{\text{full}})/\eta_{\text{sat}}$ for every row:
   - At $m \le 0.70$: all fast-neutron tapes (`SP SCS13 S`, `SP SCS09 S`, `SuN HCN S`) and `SP SCS09 P` are $98.5\text{–}100.0\%$ saturated (full vs. saturated shifts $\le 1.1\%$); `SP SCS09 U` is $95.6\text{–}99.9\%$ saturated ($-4.5\%$ on large-defect at $m = 0.70$).
   - At $m = 1.00$: `SP SCS09 U` large-defect is only **$84.3\%$ saturated**, reducing $D_{\text{lim}}^{\text{large}}$ by $25.9\%$ from $4.22\text{ K}$ (saturated) to $3.13\text{ K}$ (full).
5. **Low-disorder saturation audit ($\eta_{\text{sat}} = 1.25, m = 1.00$) & qualified warm-up-shortens-lifetime claim (Sec. 2.2–2.3):**
   - Confirmed the reviewer's concern: at the prior submission's $D_{\text{ann}}^{\text{sat}} = 0.56\text{ K}$, Eisterer's $\eta(D)$ is **not saturated** ($\eta(0.56)/\eta_{\text{sat}} = 84.4\text{–}88.6\%$; only $22.0\text{–}42.8\%$ of the $+0.25$ radiation pinning gain has developed for $D_n \in [1.84, 4.10]\text{ K}$).
   - Identified a $D \to 0$ physical defect in uniform multiplicative annealing (**Model A**, $\eta_{\text{ann}}(D) = 0.85\,\eta(D)$, which gives $\eta_{\text{ann}}(0) = 0.85 < 1$, artificially penalizing pristine pinning) and introduced physically consistent **Model B** (pristine-preserving radiation-only annealing $\eta_{\text{ann}}(D) = 1 + \kappa_{\text{rad}}[\eta(D) - 1]$ with $\kappa_{\text{rad}} = 0.7768$ calibrated to Unterrainer 2022 Fig. 4 on `SuN HCN S`).
   - Derived the analytical initial-slope criterion at $m = 1.00$: on the numerically verified unimodal cuprate regime, cold operation has $D_{\text{cold}} > 0 \iff \eta'(0) > |F_D'(0)|$ and Model B post-anneal has $D_{\text{ann}} > 0 \iff \kappa_{\text{rad}}\,\eta'(0) > |F_D'(0)|$, with $\eta'(0) = (\eta_{\text{sat}}^2 - 1)/(\eta_{\text{sat}}D_n)$.
   - **Modified claim:** Warm-up lifetime shortening is **not** a uniform consequence of $\eta_{\text{sat}} = 1.25$ across margins: under pristine-preserving Model B at $m \le 0.80$, $R_{\text{crit}}$ drops to $8.5\text{–}12.2\% \ll R_{\text{RT}}$ so warm-up *extends* lifetime ($G_{\max} = 1.41\text{–}1.62\times$ at $m = 0.80$ RT). However, warm-up shortening **persists under full $\eta(D)$ and Model B specifically near break-even ($m = 1.00$)** when $\eta'(0)$ sits close to $|F_D'(0)|$: at $\eta_{\text{sat}} = 1.25, D_n = 3.16\text{ K}$ ($D_{\text{cold}}^{\text{lg}} = 0$ already; small-defect $R_{\text{crit}} = 63.3\%$, lin-est $99.0\%$, both exceeding $R_{\text{RT}}$ and $R_{150^\circ\text{C}}$), on the large-defect bound at $D_n = 1.84\text{ K}$ ($R_{\text{crit}} = 56.5\% > R_{\text{RT}}$, while small-defect $30.1\%$ benefits), and on the large-defect bound of measured slow-saturating `SP SCS09 U` ($R_{\text{crit}} = 39.0\%$ straddling $R_{\text{RT,F}} = 37.5\%$).

### Key Old vs. New Numbers (Request 1 — Table 1 & Low-Disorder Audit, $15\text{ T}$)

| Quantity | Old (Issue #14877, constant $\eta = \eta_{\text{sat}}$) | New (Full $\eta(D)\,F_D(D) = m$, vector-digitized Eisterer Fig. 1/4) |
|---|---|---|
| `SP SCS13 S` pinning params | $\eta_{\text{sat}} = 2.75$ (constant) | $\eta_{\text{sat}} = 2.31$, $D_n = 3.16\text{ K}$, $D_0 = 1.46\text{ K}$ |
| `SP SCS13 S`, $m = 1.00$: $D_{\text{lim}}$ [K] | $[7.11, 14.45]$ (lin $9.05$) | $[5.68, 11.61]$ (lin $7.72$, Fig. 1 ref $7.72$; sat $97.8\text{–}99.9\%$) |
| `SP SCS13 S`, $m = 0.70$: $D_{\text{lim}}$ [K] | $[9.71, 20.21]$ (lin $11.15$) | $[8.41, 17.42]$ (lin $10.21$; sat $99.6\text{–}100.0\%$) |
| `SuN HCN S`, $m = 0.70$: $D_{\text{lim}}$ [K] | $[9.17, 21.49]$ (lin $12.08$; $\eta=3.25$) | $[8.69, 20.58]$ (lin $11.74$; $\eta_{\text{sat}}=3.05, D_n=4.13$; sat $98.5\text{–}100.0\%$) |
| `SP SCS09 U`, $m = 1.00$: $D_{\text{lim}}$ [K] | *not in Table 1* | $[3.13, 8.69]$ (sat $[4.22, 8.93]$; lg only $84.3\%$ saturated) |
| Low-gain APC ($1.25$), $m = 1.00$ | $2.11 \to 0.56\text{ K}$ ($R_{\text{crit}} = 73.6\%$; RT $G_{\max} = 0.42\text{–}0.48\times$) | Model B, $D_n=3.16$: lg $D_{\text{cold}}=0$, sm $1.58\!\to\!0.58\text{ K}$ ($R_{\text{crit}}=63.3\%$, RT $0.59\text{–}0.67\times$); $D_n=1.84$: $R_{\text{crit}}=[56.5, 30.1]\%$ (RT $0.70\text{–}1.28\times$); Model A: $D_{\text{ann}}=0$ ($R_{\text{crit}}=100\%$) |
| Low-gain APC ($1.25$), $m = 0.80$ | $4.29 \to 2.70\text{ K}$ ($R_{\text{crit}} = 36.9\%$; RT $1.01\text{–}1.16\times$) | Model B ($D_n=3.16$): $R_{\text{crit}}=[11.5, 12.2]\%$ (RT $1.41\text{–}1.62\times$); Model A: $R_{\text{crit}}=[57.5, 47.3]\%$ (RT $0.68\text{–}0.97\times$, artifact of $\eta_{\text{ann}}(0)=0.85$) |

---

## Request 2: Physical Defect-Envelope Bounds vs. Linear-$n(D)$ Estimates for All Rows (Result Item 2 & Table 2)

> *Reviewer request 2:* "Please revise the SP SCS13, m = 0.70 values R_crit = 7.8% and gains 1.48-1.69x, 1.97-2.25x and 3.69-4.23x (Result item 2 and Table 2), which are linear-n(D) values: your large- and small-defect functions give R_crit of about 12-13% and gains of about 1.39-1.61x, 1.86-2.15x and 3.49-4.02x. Either report the envelope values or label the others clearly as linear-fit estimates rather than bounds, for all rows."

### Changes Made
1. **Primary bounds across ALL rows of Tables 2A–2B, Result item 2, and finite-spacing cycling:** Replaced all linear-$n(D)$ headline numbers with the **physical `[large, small]` defect-envelope values** for $D_{\text{cold}} \to D_{\text{ann}}$, $R_{\text{crit}}$, and $G_{\max}$ (RT, $150^\circ\text{C}$, $400^\circ\text{C}$) across **every row** of Tables 2A (Model A) and 2B (Model B).
2. **Explicit labeling of linear-$n(D)$ estimates:** Moved linear-$n(D)$ values to a clearly separated column labeled `"Linear-n(D) est. (not bound)"` in every row, and explained physically why $n_{\text{lin}}(D) = n_p - \Delta n\,D$ systematically underestimates $R_{\text{crit}}$ (and overestimates $G_{\max}$) at high $D$ by steepening spuriously toward $D_{\text{pole}} = n_p/\Delta n$.
3. **Backward diagnostic confirming the reviewer's numerical check:** In `verify.py` (and noted in Sec. 2.4), we explicitly reproduced the reviewer's numbers at the prior submission's $\eta_{\text{sat}} = 2.75$ for `SP SCS13` ($m = 0.70$): physical defect-envelope $R_{\text{crit}} \in [12.2\%, 12.9\%]$ and $G_{\max} = 1.39\text{–}1.61\times$ (RT), $1.86\text{–}2.15\times$ ($150^\circ\text{C}$), $3.48\text{–}4.02\times$ ($400^\circ\text{C}$), confirming that the prior $7.8\%$ and $1.48\text{–}1.69\times / 1.97\text{–}2.25\times / 3.69\text{–}4.23\times$ were indeed linear-fit estimates.

### Key Old vs. New Numbers (Request 2 — `SP SCS13 S` at $m = 0.70$, plus Representative Table 2 Rows)

| Row ($15\text{ T}$) | Old Issue #14877 (linear-fit values reported as headline) | Backward diagnostic (prior $\eta=2.75$, physical envelope) | New Revised — Model A ($\eta_{\text{sat}}=2.31, D_n=3.16$, full $\eta(D)$, phys. env.) | New Revised — Model B ($\kappa_{\text{rad}}=0.777$, full $\eta(D)$, phys. env.) |
|---|---|---|---|---|
| **`SP SCS13 S`, $m=0.70$ — $R_{\text{crit}}$** | $7.8\%$ *(lin-fit)* | $[12.2\%, 12.9\%]$ | **$[14.5\%, 15.2\%]$** *(lin-est $10.1\%$)* | **$[12.0\%, 12.6\%]$** *(lin-est $8.3\%$)* |
| **`SP SCS13 S`, $m=0.70$ — $G_{\max}$ RT** | $1.48\text{–}1.69\times$ | $1.39\text{–}1.61\times$ | **$1.36\text{–}1.57\times$** *(lin-est $1.44\text{–}1.65\times$)* | **$1.40\text{–}1.61\times$** *(lin-est $1.47\text{–}1.68\times$)* |
| **`SP SCS13 S`, $m=0.70$ — $G_{\max}$ $150^\circ\text{C}$** | $1.97\text{–}2.25\times$ | $1.86\text{–}2.15\times$ | **$1.81\text{–}2.09\times$** | **$1.86\text{–}2.15\times$** |
| **`SP SCS13 S`, $m=0.70$ — $G_{\max}$ $400^\circ\text{C}$** | $3.69\text{–}4.23\times$ | $3.48\text{–}4.02\times$ | **$3.39\text{–}3.92\times$** | **$3.49\text{–}4.03\times$** |
| `SuN HCN S`, $m=0.70$ — $R_{\text{crit}}$; RT $G_{\max}$ | $7.1\%$; $1.49\text{–}1.70\times$ | — | $[11.9\%, 11.5\%]$; $1.41\text{–}1.62\times$ *(lin-est $7.8\%$)* | $[11.8\%, 11.5\%]$; $1.41\text{–}1.62\times$ *(lin-est $7.7\%$)* |
| `SP SCS13 S`, $m=0.50$ — $R_{\text{crit}}$; RT $G_{\max}$ | $5.0\%$; $1.52\text{–}1.74\times$ | — | $[10.9\%, 11.1\%]$; $1.42\text{–}1.63\times$ *(lin-est $6.3\%$)* | $[9.0\%, 9.3\%]$; $1.45\text{–}1.67\times$ *(lin-est $5.1\%$)* |
| `SP SCS13 S`, $m=0.70$, $\Delta\Phi/\Phi_{\text{cold}}=0.25$ | $1.39\text{–}1.49\times$ / $1.72\text{–}1.96\times$ / $2.98\text{–}3.46\times$ *(lin-fit)* | — | **$1.22\text{–}1.42\times$ / $1.65\text{–}1.74\times$ / $2.72\text{–}3.20\times$** *(lin-est $1.37\text{–}1.47\times$)* | — |

---

## Request 3: Propagating Rounding Precision of TRIGA `0.02 dpa` (Torsello 2022/2023 Table III)

> *Reviewer request 3:* "Please propagate the precision of the TRIGA value 0.02 dpa (Torsello 2022, Table III) into the 6.50x factor in Sec. 3.1 and Tables 3A-3B, or supply an unrounded value. Rounding alone allows roughly 5.2-8.7x, so the quoted fluence brackets and the 10.40-11.92x collapse are narrower than the inputs support."

### Changes Made
1. **Verified no unrounded value exists in published literature:** Re-opened Torsello et al. (2022/2023) full PDF (and confirmed no IOP supplementary information exists), Unterrainer (2024), and Ledda (2024). Table III reports TRIGA PHITS damage at $4.0\times 10^{22}\text{ n}_f\text{ m}^{-2}$ to one significant figure as `0.02 dpa` (with $<5\%$ MC statistical error noted in Sec. II.A).
2. **Propagated half-ULP rounding $[0.015,\, 0.025]\text{ dpa}$ across ALL PHITS-calibrated quantities in Sec. 3.1, Tables 3A–3B, Ledda 3D cross-check, and $\text{ZrH}_2$ thermalization sensitivity:**
   - $d_{\text{TRIGA}}^{\text{PHITS}} \in [3.75,\, 6.25]\text{ mdpa}_{\text{PHITS}}/10^{22}\text{ n}_f\text{ m}^{-2}$ (nominal $5.00$).
   - $\mathcal{S}_{\text{ARC/TRIGA}} \in \mathbf{[5.20,\, 8.67]\times}$ (nominal $6.50\times$; noting half-ULP rounding on ARC $0.52 \in [0.515, 0.525]\text{ dpa}$ adds $<1\%$, to $[5.15, 8.75]\times$).
   - Combined cold + spectral collapse $\mathcal{S}_{\text{ARC/TRIGA}}\,\gamma_{\text{cold}} \in \mathbf{[8.32,\, 15.89]\times}$ (strictly full-text-only: $\mathbf{[9.53,\, 15.89]\times}$; nominal `0.02 dpa` point-estimate $10.40\text{–}11.92\times$).
   - Same-code PHITS RT calibration $c_{\text{RT}}^{\text{PHITS}} \in \mathbf{[0.432,\, 0.800]\text{ K/mdpa}_{\text{PHITS}}}$ (nominal $0.570$), propagated consistently into all Ledda (2024) shielded and 3D unshielded FPY calculations.

### Key Old vs. New Numbers (Request 3 — Sec. 3.1, Tables 3A–3B, `SP SCS13 S` at $m = 0.70$)

| Quantity (`SP SCS13 S`, $m = 0.70$ unless noted) | Old (Issue #14877: fixed `0.02 dpa`, $\eta=2.75$) | New (Propagated `[0.015, 0.025] dpa` + full $\eta(D)$, $\eta_{\text{sat}}=2.31$) |
|---|---|---|
| Spectral hardening $\mathcal{S}_{\text{ARC/TRIGA}}$ | $6.50\times$ (unrounded nominal) | **$[5.20,\, 8.67]\times$** (nom $6.50\times$; w/ $0.52\pm 0.005$: $[5.15, 8.75]\times$) |
| Combined collapse $\mathcal{S}_{\text{ARC/TRIGA}}\,\gamma_{\text{cold}}$ | $10.40\text{–}11.92\times$ (`FT` $11.92\times$) | **$[8.32,\, 15.89]\times$** (`FT`: $[9.53,\, 15.89]\times$; nom $10.40\text{–}11.92\times$) |
| Same-code PHITS calibration $c_{\text{RT}}^{\text{PHITS}}$ | $[0.540,\, 0.600]\text{ K/mdpa}_{\text{PHITS}}$ | **$[0.432,\, 0.800]\text{ K/mdpa}_{\text{PHITS}}$** (nom $0.570$) |
| TRIGA RT baseline [$10^{22}\text{ n}_f\text{ m}^{-2}$] | $[3.24,\, 7.49]$ (nom $3.91$) | **$[2.80,\, 6.45]$** (lin-est nom $3.58$) |
| 14 MeV cold [$10^{22}\text{ n m}^{-2}$] | $[0.39,\, 2.58]$ (`FT` $2.25$) | **$[0.34,\, 2.22]$** (`FT` $1.94$) |
| Unshielded ARC cold [$10^{22}\text{ n}_f\text{ m}^{-2}$] | $[0.27,\, 0.72]$ (`FT` $0.63$) | **$[0.18,\, 0.78]$** (`FT` $0.68$; nom $0.34/0.30$) |
| Unshielded ARC cold [FPY] | $0.17\text{–}0.45$ (`FT` $0.39$) | **$0.11\text{–}0.48$** (`FT` $0.42$) |
| Ledda 3D unshielded ARC cold [FPY / FPD] | $0.093\text{–}0.246\text{ FPY}$ ($34\text{–}90\text{ FPD}$) | **$0.060\text{–}0.265\text{ FPY}$** (`FT` $0.232$; **$22\text{–}97\text{ FPD}$**) |
| Table 3B: Frequent RT warm-up [$10^{22}$ / FPY] | $[0.44, 1.00]$ / $0.27\text{–}0.62\text{ FPY}$ | Model A: **$[0.28, 1.05]$ / $0.17\text{–}0.65\text{ FPY}$**; Model B: $[0.28, 1.08]$ / $0.18\text{–}0.67\text{ FPY}$ |
| Table 3B: Frequent $150^\circ\text{C}$ [$10^{22}$ / FPY] | $[0.58, 1.34]$ / $0.36\text{–}0.83\text{ FPY}$ | Model A: **$[0.37, 1.40]$ / $0.23\text{–}0.87\text{ FPY}$**; Model B: $[0.38, 1.45]$ / $0.24\text{–}0.90\text{ FPY}$ |
| Table 3B: Frequent $400^\circ\text{C}$ [$10^{22}$ / FPY] | $[1.09, 2.51]$ / $0.68\text{–}1.56\text{ FPY}$ | Model A: **$[0.69, 2.63]$ / $0.43\text{–}1.63\text{ FPY}$**; Model B: $[0.71, 2.71]$ / $0.44\text{–}1.68\text{ FPY}$ |
| Shielded ARC + $50\text{ cm}$ $\text{ZrH}_2$ ($\chi_{\text{pd}}=1$) [FPY] | $28.4\text{–}75.2$ (`FT` $65.7$) | **$18.4\text{–}81.0$** (`FT` $70.7$; nom $36.0/31.4$) |
| Shielded ARC + $50\text{ cm}$ $\text{ZrH}_2$ thermalized ($\chi_{\text{pd}}\in[3,12]$) [FPY] | $1.58\text{–}17.72$ (nom $5.26$) | **$1.14\text{–}22.36$** (`FT` $19.52$; nom $5.24$) |

---

## Additional Cleanups & Verification

- **Section 4E update:** Updated the Adams (2026) saturating-transient sensitivity on `SP SCS13 S` ($m = 0.70$, $15\text{ T}$) to the revised full-$\eta(D)$ parameters ($\eta_{\text{sat}} = 2.31, D_n = 3.16\text{ K}$): $\delta_{\max} = 2\%$ shifts $D_{\text{lim}}^{\text{large}}$ by $-1.79\%$ ($8.41 \to 8.26\text{ K}$; lin-est $-1.17\%$), and $\delta_{\max} = 5\%$ shifts it by $-4.55\%$ ($8.03\text{ K}$; lin-est $-3.03\%$). Sections 4A–4D are unchanged.
- **Sources hygiene:** Removed the Ford/Kronos (2026) Zenodo reference (HTTP 403 automated-traffic block) and the uncited Soman (2024) entry so that 100% of cited references in `## Sources` (13 sources) are actively cited and locally verified (with Fischer 2025 explicitly flagged `[ABSTRACT-ONLY]`).
- **Automated verification:** Running `python3 -B -W error submission/PC-002635/verify.py` from any working directory (Python 3 stdlib + `numpy` + `scipy` only, no network) completes in $< 2\text{ s}$ with exit code `0`, passing every algebraic, monotonicity, unimodality, saturation, Eisterer Fig. 1 reproduction, 1,000-trial sawtooth Monte Carlo, defect-envelope, TRIGA-rounding, and Adams (2026) audit assertion.
