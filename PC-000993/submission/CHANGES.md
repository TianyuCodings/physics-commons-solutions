# Changes Made in Response to Reviewers' Request on Issue #11626 (PC-000993, Revision Round 2)

Every part of the Round-2 reviewer request on Issue #11626 (`<!-- pc-intake:revision-2 -->`) has been fully addressed across `SOLUTION.md`, `verify.py`, `README.md`, and the verbatim GitHub issue replacement blocks below. All Round-1 fixes (reframing $W_{w,\text{req}}$ as the momentum-budget closure residual reconciled against WKB/damped wave work, framing Suite 4 as a what-if sensitivity study respecting Dakeyo+2026b App. A.1 with the SIR-covariance requirement claim withdrawn, and full uncertainty propagation) remain intact. Running `python3 -W error verify.py` executes all verification suites in `~1.8 s` with exit code `0`, verifying exact closed-budget identities to machine precision and reproducing every number below.

---

## Round-2 Request 1: Eliminate Double-Counting of Heating in Energy-Budget Shares

- **Reviewer request:** *"The headline shares $H/(\Delta E_{\text{mech}} + H)$ count the heating twice, because your own first law and momentum balance give $\Delta E_{\text{mech}} = H + (\text{release of initial particle enthalpy}) + W_{w,\text{req}}$ (for Family A, about $117 + 273 + 6 = 396\,\text{eV}$), so please replace them, including in the title, the uncertainty envelopes, the external-heating shares and the tracked-stream values, with shares from one closed budget with stated sources and sinks, or report $H/\Delta E_{\text{mech}}$ (about $22$ to $30\%$ nominal for Families A to E) only as a ratio and drop the statement that acceleration takes the remaining $73$ to $87\%$."*

### 1. Exact Closed Energy-Budget Reformulation
- **Root cause of the retired double-counting:** By Theorem 2, summing the exact 3-species gyrotropic-CGL first law ($\Delta h_{\text{tot}} = H_{\text{tot}} - W_{P,\text{tot}}$) and radial momentum balance ($\Delta E_{\text{mech}} = W_{P,\text{tot}} + W_{w,\text{req}}$) gives $W_{P,\text{tot}} = (-\Delta h_{\text{tot}}) + H_{\text{tot}}$ and therefore
  $$\Delta E_{\text{mech}} = (-\Delta h_{\text{tot}}) + H_{\text{tot}} + W_{w,\text{req}}.$$
  Hence the retired denominator $\Delta E_{\text{mech}} + H_{\text{tot}} = (-\Delta h_{\text{tot}}) + 2H_{\text{tot}} + W_{w,\text{req}}$ literally counted $H_{\text{tot}}$ **twice** (once inside $\Delta E_{\text{mech}}$ via pressure-gradient work $W_{P,\text{tot}}$, and a second time explicitly), and the retired ratio $f_H^{\text{old}} = s_H / (1 + s_H)$ systematically underestimated heating's share while falsely treating $H$ as a sink parallel to $\Delta E_{\text{mech}}$.
- **Single closed budget adopted uniformly everywhere:** We replace all retired shares with exact source-to-sink shares from **one closed net mechanical-gain budget** (verified to machine precision in Suite 1, Suite 2, Suite 3a–3b, and on all 25,000 Monte Carlo draws in Suite 3c):
  $$\underbrace{(-\Delta h_{\text{tot}})}_{\text{initial enthalpy release}} + \underbrace{H_e^{\text{cond}}}_{\text{conductive heating}} + \underbrace{H_{\text{ext}}}_{\text{external/turb. heating}} + \underbrace{W_{w,\text{req}}}_{\text{momentum residual}} \;=\; \underbrace{\Delta E_k^{(3\text{sp})}}_{\text{bulk kinetic gain}} + \underbrace{\Delta E_g}_{\text{gravitational lift}} \;=\; \Delta E_{\text{mech}},$$
  where $H_{\text{tot}} = H_p + H_\alpha + H_e^{\text{req}} = H_e^{\text{cond}} + H_{\text{ext}}$.
  - **Closed source shares (sum identically to $100.0\%$):** $s_{\Delta h} = (-\Delta h_{\text{tot}})/\Delta E_{\text{mech}}$, $s_{H,\text{cond}} = H_e^{\text{cond}}/\Delta E_{\text{mech}}$, $s_{H,\text{ext}} = H_{\text{ext}}/\Delta E_{\text{mech}}$ (with $s_{H,\text{tot}} = H_{\text{tot}}/\Delta E_{\text{mech}} = s_{H,\text{cond}} + s_{H,\text{ext}} = s_{H,p} + s_{H,\alpha} + s_{H,e}$), and signed closure residual $s_W = W_{w,\text{req}}/\Delta E_{\text{mech}}$.
  - **Closed sink shares (sum identically to $100.0\%$):** $d_k = \Delta E_k^{(3\text{sp})}/\Delta E_{\text{mech}}$ and $d_g = \Delta E_g/\Delta E_{\text{mech}}$.
  - **Equivalent gross cross-check:** Keeping residual $1\,\text{au}$ thermal enthalpy $h_{\text{tot}}(r_2)$ as an explicit outer thermal sink gives $E_{\text{gross}} \equiv \Delta E_{\text{mech}} + h_{\text{tot}}(r_2) = h_{\text{tot}}(r_1) + H_{\text{tot}} + W_{w,\text{req}}$, verified alongside Suite 3a ($h_2/E_{\text{gross}} = 6.0\text{--}8.5\%$, $H_{\text{tot}}/E_{\text{gross}} = 20.2\text{--}27.1\%$ nominal, $14.8\text{--}33.4\%$ at $1\sigma$ MC).
- **Statement dropped everywhere:** Completely removed all statements that "bulk kinetic + gravitational acceleration takes the remaining $73\text{--}87\%$ (or $75.5\text{--}82.3\%$)" across the title, `SOLUTION.md`, `verify.py`, and `README.md`.

---

### 2. Complete Old (Double-Counted) vs. New (Closed-Budget) Comparison Tables

#### A. Dakeyo et al. (2022) Wind Families A–E ($14 \to 215\,R_\odot$, Nominal)

| Family ($\Delta E_{\text{mech}}$) | **Old** $f_{H,\text{tot}}$ | **New** $s_{H,\text{tot}}$ | **Old** $f_{H,\text{ext}}$ | **New** $s_{H,\text{ext}}$ | **Old** $f_{H,p}$ | **New** $s_{H,p}$ | **New** Full Closed Sources ($s_{\Delta h} + s_{H,\text{cond}} + s_{H,\text{ext}} + s_W = 100\%$) | **New** Closed Sinks ($d_k + d_g = 100\%$) |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **A** ($395.6\,\text{eV}$) | $22.9\%$ | **$29.6\%$** | $3.2\%$ | **$3.3\%$** | $3.1\%$ | **$3.2\%$** | $68.9\% + 26.4\% + 3.3\% + 1.4\% = 100.0\%$ | $66.4\% + 33.6\%$ |
| **B** ($515.5\,\text{eV}$) | $19.7\%$ | **$24.6\%$** | $7.4\%$ | **$8.0\%$** | $3.1\%$ | **$3.2\%$** | $66.3\% + 16.6\% + 8.0\% + 9.1\% = 100.0\%$ | $74.2\% + 25.8\%$ |
| **C** ($613.7\,\text{eV}$) | $20.1\%$ | **$25.2\%$** | $14.6\%$ | **$17.1\%$** | $7.4\%$ | **$8.0\%$** | $70.4\% + 8.1\% + 17.1\% + 4.4\% = 100.0\%$ | $78.3\% + 21.7\%$ |
| **D** ($740.5\,\text{eV}$) | $20.3\%$ | **$25.4\%$** | $18.6\%$ | **$22.8\%$** | $10.4\%$ | **$11.6\%$** | $58.1\% + 2.6\% + 22.8\% + 16.5\% = 100.0\%$ | $82.0\% + 18.0\%$ |
| **E** ($1050.2\,\text{eV}$) | $17.7\%$ | **$21.5\%$** | $17.5\%$ | **$21.3\%$** | $11.0\%$ | **$12.3\%$** | $35.7\% + 0.3\% + 21.3\% + 42.8\%$ (exact $100.0\%^*$) | $87.3\% + 12.7\%$ |
| **Range (A–E)** | $17.7\text{--}22.9\%$ | **$21.5\text{--}29.6\%$** | $3.2\text{--}18.6\%$ | **$3.3\text{--}22.8\%$** | $3.1\text{--}11.0\%$ | **$3.2\text{--}12.3\%$** | *Exact $100.0\%$ unrounded closure for every family* | *Exact $100.0\%$* |

*(Check Family A in eV: $272.7\,[-\Delta h_{\text{tot}}] + 104.3\,[H_e^{\text{cond}}] + 13.0\,[H_{\text{ext}}] + 5.7\,[W_{w,\text{req}}] = 395.6\,\text{eV} = 262.6\,[\Delta E_k] + 133.0\,[\Delta E_g]$, matching the reviewer's $117 + 273 + 6 = 396\,\text{eV}$. $^*$Unrounded Family E shares $35.67\% + 0.28\% + 21.26\% + 42.79\% = 100.00\%$ sum to $100.1\%$ when each term is rounded independently to 1 decimal place.)*

#### B. Uncertainty Envelopes & Sensitivity Checks (Suite 3c, $N = 5000$ Seeded MC Draws/Family)

| Metric | **Old** (Retired $f_{H,\text{tot}}$) | **New** (Closed $s_{H,\text{tot}} = H_{\text{tot}}/\Delta E_{\text{mech}}$) | Notes (Closed Budget) |
|---|---:|---:|---|
| Family A MC Mean $\pm 1\sigma$ $[16\text{--}84\%]$ | $23.0 \pm 4.2\%$ $[18.9, 27.2]$ | **$30.4 \pm 7.3\%$ $[23.3, 37.4]$** | $s_{\Delta h}=69.2\pm 9.1\%$, $s_{H,\text{ext}}=5.9\pm 5.8\%$, $s_W=+0.4\pm 13.7\%$ |
| Family B MC Mean $\pm 1\sigma$ $[16\text{--}84\%]$ | $20.1 \pm 4.2\%$ $[15.9, 24.3]$ | **$25.5 \pm 6.8\%$ $[19.0, 32.1]$** | $s_{\Delta h}=66.8\pm 9.5\%$, $s_{H,\text{ext}}=9.9\pm 7.2\%$, $s_W=+7.7\pm 13.6\%$ |
| Family C MC Mean $\pm 1\sigma$ $[16\text{--}84\%]$ | $20.5 \pm 4.0\%$ $[16.6, 24.5]$ | **$26.1 \pm 6.5\%$ $[19.9, 32.4]$** | $s_{\Delta h}=71.0\pm 11.2\%$, $s_{H,\text{ext}}=17.9\pm 6.8\%$, $s_W=+2.9\pm 15.3\%$ |
| Family D MC Mean $\pm 1\sigma$ $[16\text{--}84\%]$ | $20.8 \pm 4.4\%$ $[16.5, 25.1]$ | **$26.7 \pm 7.3\%$ $[19.8, 33.5]$** | $s_{\Delta h}=59.2\pm 11.4\%$, $s_{H,\text{ext}}=24.0\pm 7.1\%$, $s_W=+14.0\pm 17.0\%$ |
| Family E MC Mean $\pm 1\sigma$ $[16\text{--}84\%]$ | $19.3 \pm 6.5\%$ $[13.4, 25.2]$ | **$24.8 \pm 11.7\%$ $[15.5, 33.7]$** | $s_{\Delta h}=38.9\pm 15.6\%$, $s_{H,\text{ext}}=24.4\pm 11.6\%$, $s_W=+36.3\pm 26.6\%$ |
| **Combined $1\sigma$ ($16\text{--}84\%$) envelope** | $13.4\text{--}27.2\%$ *(+ false "73–87% accel.")* | **$15.5\text{--}37.4\%$** *(false "remaining" claim dropped)* | Gross cross-check $H_{\text{tot}}/E_{\text{gross}}$: $14.8\text{--}33.4\%$ |
| **Combined $5\text{--}95\%$ envelope** | $10.9\text{--}31.0\%$ | **$12.2\text{--}45.0\%$** | Gross cross-check $H_{\text{tot}}/E_{\text{gross}}$: $11.8\text{--}39.2\%$ |
| Single-index $\gamma_p$ or $\gamma_e \pm 0.04$ (Mode A / B) | $14.6\text{--}26.0\%$ / $15.7\text{--}26.1\%$ | **$17.1\text{--}35.1\%$ / $18.7\text{--}35.1\%$** | Simultaneous $\pm 0.04$: **$15.1\text{--}36.8\%$ / $17.5\text{--}36.8\%$** |
| Max alpha-prescription OAT shift | $\le 1.16\,\text{pp}$ | **$\le 1.74\,\text{pp}$** | Remains secondary; $E_{qe}\pm 35\%$ leaves $s_{H,\text{tot}}$ invariant |
| Cross-dataset Dakeyo+2026b $\gamma_p=\gamma_e=1.28$ | $20.4\text{--}34.0\%$ | **$25.7\text{--}50.8\%$** | Drives signed $s_W = -7.6\%$ to $-13.7\%$ in slow/interm. Families A–C |

#### C. Tracked Streams (Suite 2: Rivera et al. 2024, 2025)

| Tracked Stream ($\Delta W_{\text{mech}}$) | **Old** $f_{H,\text{tot}}$ | **New** $s_{H,\text{tot}}$ | **Old** $f_{H,\text{ext}}$ | **New** $s_{H,\text{ext}}$ | **Old** $f_{H,p}$ | **New** $s_{H,p}$ | **New** Full Closed Sources ($s_{\Delta h} + s_{H,\text{cond}} + s_{H,\text{ext}} + s_W = 100\%$) | **New** Closed Sinks ($d_k + d_g$) |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Rivera+24 Fast** ($9.92\,\text{W m}^{-2}$) | $19.9\%$ | **$24.8\%$** | $19.9\%$ | **$24.8\%$** | $12.0\%$ | **$13.6\%$** | $47.3\% + 0.0\% + 24.8\% + 27.9\% = 100.0\%$ | $81.7\% + 18.3\%$ |
| **Rivera+25 Slow** ($8.10\,\text{W m}^{-2}$) | $24.5\%$ | **$32.5\%$** | $14.5\%$ | **$17.0\%$** | $8.7\%$ | **$9.5\%$** | $37.0\% + 15.5\% + 17.0\% + 30.5\% = 100.0\%$ | $76.7\% + 23.3\%$ |
| **Rivera+25 Alfv. Slow** ($7.11\,\text{W m}^{-2}$) | $20.7\%$ | **$26.1\%$** | $20.6\%$ | **$26.0\%$** | $12.4\%$ | **$14.2\%$** | $32.6\% + 0.1\% + 26.0\% + 41.3\% = 100.0\%$ | $80.6\% + 19.4\%$ |

#### D. Non-Radial Expansion, Anisotropy, & Coronal Cases (Suite 3b)

| Case | **Old** $f_{H,\text{tot}}$ | **New** $s_{H,\text{tot}}$ | **New** Full Closed Sources ($s_{\Delta h} + s_{H,\text{tot}} + s_W = 100\%$) |
|---|---:|---:|---|
| Fast E: Parker, aniso, $f_{\text{exp}} = 0.72 \to 1.50$ | $17.8\text{--}21.6\%$ | **$21.7\text{--}27.6\%$** | $30.8\% + (21.7\text{--}27.6\%) + (47.5\text{--}41.6\%) = 100.0\%$ |
| Interm. C: Parker, aniso, $f_{\text{exp}} = 0.72 \to 1.50$ | $17.9\text{--}23.2\%$ | **$21.8\text{--}30.3\%$** | $67.8\% + (21.8\text{--}30.3\%) + (10.4\text{--}1.9\%) = 100.0\%$ |
| Coronal ($1.05\to 11.6\,R_\odot$, R26): Spherical $f=1.0$ | $35.5\%$ | **$55.1\%$** | $7.8\% + 55.1\% + 37.1\% = 100.0\%$ |
| Coronal (R26): Super-radial $f=10.0 \to 14.3$ | $41.9\text{--}42.8\%$ | **$72.1\text{--}74.8\%$** | $7.8\% + (72.1\text{--}74.8\%) + (20.1\text{--}17.4\%) = 100.0\%$ |

---

## Verbatim Replacement Text for GitHub Issue #11626 Fields

### Replacement Issue Title
```text
[PC-993] Solution: Closed 3-species solar wind energy budget: non-adiabatic heating supplies 21.5–29.6% (15.5–37.4% 1σ) of mechanical gain
```

### Replacement `### Which open part does this address?`
```markdown
Addresses the closed inner-heliospheric ($10\text{--}215\,R_\odot$) energy budget partitioning the net mechanical energy gain ($\Delta E_{\text{mech}} = \Delta E_k^{(3\text{sp})} + \Delta E_g$) across its exact thermodynamic and mechanical sources—initial particle thermal enthalpy release ($-\Delta h_{\text{tot}}$), conductive and external multi-species ($p + \alpha + e$) non-adiabatic heating ($H_e^{\text{cond}} + H_{\text{ext}}$), and the non-thermal momentum-budget closure residual ($W_{w,\text{req}}$)—across representative fast, intermediate, and slow wind streams with full observational uncertainty propagation; reconciles $W_{w,\text{req}}$ against WKB and empirically damped Alfvén-wave pressure work across all five Dakeyo et al. (2022) wind families; resolves the electron conductive–turbulent partition and tracked-stream factor-of-2 wave-flux omission; and provides a transparent what-if sensitivity diagnostic of Dakeyo et al. (2026b)'s $+56\% \pm 9\%$ statistical energy imbalance.

**Explicitly still open:**
1. **Momentum-budget non-closure between $W_{w,\text{req}}$ and WKB/damped wave-pressure work:** Our reconciliation shows substantial non-closure of opposite sign across families—a $-117$ to $-132\,\text{eV}$ WKB shortfall (deepened to $-236$ to $-257\,\text{eV}$ with empirical damping) in fast Family E, versus a $+94$ to $+101\,\text{eV}$ WKB excess ($+39\text{--}46\,\text{eV}$ damped) in intermediate Family C—which cannot be closed without simultaneous near-Sun fast-wind velocity/temperature profiles (absent in Dakeyo+2022 for Family E), direct radial measurements of wave damping and non-WKB reflection, and 3D momentum-exchange terms.
2. **Unresolved statistical imbalance in Dakeyo et al. (2026b) and individual slow/compressed streams:** Even under assumed what-if 1D plasma and statistical sensitivity profiles (respecting App. A.1), **$+23\text{--}31\%$** of the reconstructed $+56.5\%$ statistical imbalance—and **$+28\text{--}50\%$** unshifted residuals in individual slow/compressed streams (Rivera+2025 Slow/SASW, Rivera+2026 CH)—remain unresolved. Direct analysis of unbinned PSP+SolO data (testing mass-flux-weighted averages $\langle F_m E_{\text{tot}}\rangle/\langle F_m\rangle$, stream stratification, SPAN-I/SPC/PAS cross-calibration, and 3D transverse pressure work) is required to identify the true cause.
3. **Direct Solar Orbiter electron measurements ($0.3\text{--}1\,\text{au}$) and sub-Alfvénic coronal energetics ($1.05\text{--}10\,R_\odot$):** Contemporaneous SolO electron temperature/heat-flux measurements for conjunction streams are absent, and coronal super-radial expansion uncertainties ($f_{\text{Sun}} = 0.07 \pm 0.04$ in Rivera+2026) plus compressive vs. Alfvénic wave mode partitioning remain large.
```

### Replacement `### Earlier submissions this builds on`
```markdown
Earlier issues: #10339. Advances over published literature and resolution of earlier critiques (#10339 and #11626 Rounds 1 & 2) are detailed in `submission/SOLUTION.md` (`## Comparison with known results`) and `submission/CHANGES.md`. Key advances beyond Rivera et al. (2024, 2025, 2026), Badman et al. (2026), Dakeyo et al. (2022, 2026b), Halekas et al. (2023), Bourouaine et al. (2024), and Berriot et al. (2026) include: (i) placing all five Dakeyo+2022 wind families and tracked Rivera+2024/2025 streams onto one closed 3-species net mechanical-gain budget with stated sources and sinks summing identically to $100\%$ and full observational uncertainty propagation; (ii) quantifying the momentum-budget non-closure between $W_{w,\text{req}}$ and WKB/damped wave-pressure work; (iii) identifying and quantifying the factor-of-2 *in situ* wave-flux omission with non-ideal $(r_A,\sigma_c)$ sensitivity; (iv) proving the exact electron conductive–turbulent double-counting theorem (Theorem 4) and 3-species constant-$|B|$ switchback cancellation (Theorem 3); and (v) providing a transparent what-if sensitivity diagnostic on Dakeyo+2026b's $+56\% \pm 9\%$ imbalance (respecting App. A.1 and leaving the $+23\text{--}31\%$ residual explicitly unresolved).
```

### Replacement `### Result`
```markdown
We establish a unified, **closed 3-species ($p + \alpha + e$) gyrotropic-CGL + second-order MHD wave + conductive/turbulent electron energy and momentum budget** for the inner-heliospheric solar wind ($10\text{--}215\,R_\odot$), verify five exact conservation and bias theorems (including closed source-to-sink total-energy identities, a non-radial expansion corollary, and a proton core-beam heat-flux identity) to machine precision ($<10^{-12}$), and test the closure on five published tracked PSP–SolO–Wind streams (Rivera et al. 2024, 2025, 2026; Badman et al. 2026), 1 au Wind electron heat-flux benchmarks (Salem et al. 2023), five multi-mission wind families (Dakeyo et al. 2022; Halekas et al. 2023), turbulent heating/anisotropy profiles (Bourouaine et al. 2024; Bandyopadhyay et al. 2020; Berriot et al. 2026), and a transparent what-if sensitivity study on Dakeyo et al. (2026b). All numerical results are reproduced in $<2\,\text{s}$ by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network).

1. **Closed Net Mechanical-Gain Budget ($14 \to 215\,R_\odot$) with Full Uncertainty Propagation:**
   - Combining the summed 3-species first law ($\Delta h_{\text{tot}} = H_{\text{tot}} - W_{P,\text{tot}}$) and radial momentum balance ($\Delta E_{\text{mech}} = W_{P,\text{tot}} + W_{w,\text{req}}$) gives **one closed budget** with zero double-counting: $(-\Delta h_{\text{tot}}) + H_e^{\text{cond}} + H_{\text{ext}} + W_{w,\text{req}} = \Delta E_k^{(3\text{sp})} + \Delta E_g = \Delta E_{\text{mech}}$, where $H_{\text{tot}} = H_p + H_\alpha + H_e^{\text{req}} = H_e^{\text{cond}} + H_{\text{ext}}$.
   - Across Dakeyo et al. (2022) Wind Families A–E ($\Delta E_{\text{mech}} = 395.6 \to 1050.2\,\text{eV}$), **sinks** split $66.4\% \to 87.3\%$ into bulk kinetic gain $\Delta E_k$ and $33.6\% \to 12.7\%$ into gravitational lift $\Delta E_g$, while **sources** sum identically to $100.0\%$: initial enthalpy release $s_{\Delta h} = 68.9\%$ (A; peak $70.4\%$ in C) $\to 35.7\%$ (E) [$32.6\text{--}47.3\%$ in Rivera+2024/2025]; **total 3-species non-adiabatic heating** $s_{H,\text{tot}} = H_{\text{tot}}/\Delta E_{\text{mech}} = \mathbf{21.5\text{--}29.6\%}$ nominal [$24.8\text{--}32.5\%$ in Rivera+2024/2025] (proton-only $s_{H,p} = 3.2\text{--}12.3\%$ [$9.5\text{--}14.2\%$]; conductive $s_{H,\text{cond}} = 26.4\% \to 0.3\%$ [$15.5\% \to 0.0\%$]; external/turbulent $s_{H,\text{ext}} = 3.3\% \to 21.3\text{--}22.8\%$ [$17.0\text{--}26.0\%$]); and signed non-thermal momentum residual $s_W = +1.4\% \to +42.8\%$ [$+27.9\text{--}+41.3\%$].
   - Seeded $N=5000$/family Monte Carlo uncertainty propagation (preserving exact $100\%$ closure per draw) gives per-family $s_{H,\text{tot}}$ of $30.4 \pm 7.3\%$ (A), $25.5 \pm 6.8\%$ (B), $26.1 \pm 6.5\%$ (C), $26.7 \pm 7.3\%$ (D), $24.8 \pm 11.7\%$ (E), yielding a **combined $1\sigma$ ($16\text{--}84\%$) envelope of $15.5\text{--}37.4\%$** and **$5\text{--}95\%$ envelope of $12.2\text{--}45.0\%$** (single-index $\pm 0.04$ polytropic shift: $17.1\text{--}35.1\%$ Mode A / $18.7\text{--}35.1\%$ Mode B; alpha variations $\le 1.74\,\text{pp}$; cross-dataset Dakeyo+2026b $\gamma=1.28$: $25.7\text{--}50.8\%$; equivalent gross-energy cross-check $H_{\text{tot}}/(\Delta E_{\text{mech}}+h_2)$: $20.2\text{--}27.1\%$ nominal, $14.8\text{--}33.4\%$ at $1\sigma$).
2. **Momentum-Budget Closure Residual $W_{w,\text{req}}$ & WKB/Damped Wave-Work Reconciliation:** Reconciling $W_{w,\text{req}}$ against WKB and empirically damped wave work reveals opposite-sign non-closure: a $-117$ to $-132\,\text{eV}$ WKB shortfall ($-236$ to $-257\,\text{eV}$ damped) in Family E vs. a $+94$ to $+101\,\text{eV}$ WKB excess ($+39\text{--}46\,\text{eV}$ damped) in Family C. Coronal super-radial expansion ($1.05\to 11.60\,R_\odot$, Rivera+2026 $f_{\text{exp}}=10\text{--}14.3$) channels $100\%$ of extra proton expansion heating into $H_{p\perp}$ and raises $s_{H,\text{tot}}$ from $55.1\%$ to $72.1\text{--}74.8\%$ while keeping $H_{p\parallel}$ identically invariant.
3. **Electron Conductive–Turbulent Partition & Tracked-Stream $2\times$ Wave-Flux Audit:** Proves the $Q_e^{\text{ext}}=0$ double-counting theorem (Theorem 4; Dakeyo+2026b Sec. IV.3 $1.829\times$ ratio) and resolves the $2\times$ *in situ* wave-flux omission across Rivera+2024/2025/2026 and Badman+2026 with non-ideal $(r_A,\sigma_c)$ sensitivity.
4. **What-If Sensitivity Study on Dakeyo et al. (2026b) ($+56\% \pm 9\%$):** Rules out constant-$|B|$ switchbacks (Theorem 3), reverses App. B's alpha sign ($-4.1 \pm 1.4\,\text{pp}$ standalone), respects App. A.1 SPAN-I calibration by default, reduces the reconstructed fit imbalance to $+30.2\%$ ($+23.2\%$ endpoints; MC $+30.6 \pm 2.1\%$ / $+23.5 \pm 2.1\%$) under assumed sensitivity profiles, and leaves that residual explicitly unresolved without claiming SIR covariance is required.
```

### Replacement `### Sources used`
```markdown
Every source listed below was opened directly in full text (`arXiv` HTML/LaTeX/PDF or open-access IOP HTML; for Rivera et al. 2024, `arXiv:2409.00267` contains the main *Science* text without the separate Supplementary Materials PDF, so Eqs. S4a,d and Table S2 are cited via their verbatim reproductions in Badman et al. 2026 Sec. 4.1, Rivera et al. 2025 Eq. 5, and Dakeyo et al. 2026b App. D Table 1):

- Badman, S. T., et al. (2026), *"Direct Measurement of Polar Coronal Hole-like Solar Wind in its Acceleration Phase"*, *ApJL* 1011, L51, `arXiv:2609.00318`, https://arxiv.org/abs/2609.00318
- Bandyopadhyay, R., et al. (2020), *"Enhanced Energy Transfer Rate in Solar Wind Turbulence Observed near the Sun from Parker Solar Probe"*, *ApJS* 246, 48, `arXiv:1912.02959`, https://arxiv.org/abs/1912.02959
- Berriot, E., et al. (2026), *"Solar Wind Proton Heating and its Effect on Temperature Anisotropy Evolution between 0.05 and 1 au"*, *A&A*, `arXiv:2607.25824`, https://arxiv.org/abs/2607.25824
- Bourouaine, S., et al. (2024), *"On the Heating of the Slow Solar-Wind by Imbalanced Alfvén-Wave Turbulence from 0.06 au to 1 au: Parker Solar Probe and Solar Orbiter observations"*, *ApJL* 967, L19, `arXiv:2403.17352`, https://arxiv.org/abs/2403.17352
- Chen, C. H. K., et al. (2021), *"The Near-Sun Streamer Belt Solar Wind: Turbulence and Solar Wind Acceleration"*, *A&A* 650, L3, `arXiv:2101.00246`, https://arxiv.org/abs/2101.00246
- Dakeyo, J.-B., et al. (2022), *"Statistical Analysis of the Radial Evolution of the Solar Winds between 0.1 and 1 au, and their Semi-empirical Iso-poly Fluid Modeling"*, *ApJ* 940, 130, `arXiv:2207.03898`, `doi:10.3847/1538-4357/ac9b14`, https://arxiv.org/abs/2207.03898
- Dakeyo, J.-B., et al. (2026a), *"On the Radial Evolution of the Solar Wind : The Source Alignment Method Applied to Parker Solar Probe and Solar Orbiter Observations"*, *A&A*, `arXiv:2605.01511`, https://arxiv.org/abs/2605.01511
- Dakeyo, J.-B., et al. (2026b), *"Statistical Energy Budget of the Solar Wind with Parker Solar Probe and Solar Orbiter : 1 - Unbalanced Total Energy Radial Evolution"*, *ApJ* 1012, 195, `arXiv:2608.28873`, `doi:10.3847/1538-4357/aeb3ea`, https://arxiv.org/abs/2608.28873
- Halekas, J. S., et al. (2022), *"The Radial Evolution of the Solar Wind as Organized by Electron Distribution Parameters"*, *ApJ* 936, 53, `arXiv:2207.06563`, https://arxiv.org/abs/2207.06563
- Halekas, J. S., et al. (2023), *"Quantifying the Energy Budget in the Solar Wind from 13.3–100 Solar Radii"*, *ApJ* 952, 26, `arXiv:2305.13424`, https://arxiv.org/abs/2305.13424
- Liu, M., et al. (2023), *"Total Electron Temperature Derived from Quasi-Thermal Noise Spectroscopy In the Pristine Solar Wind: Parker Solar Probe Observations"*, *A&A* 676, A123, `arXiv:2303.11035`, https://arxiv.org/abs/2303.11035
- Maksimovic, M., et al. (2020), *"Anticorrelation between the Bulk Speed and the Electron Temperature in the Pristine Solar Wind: First Results from the Parker Solar Probe and Comparison with Helios"*, *ApJS* 246, 62, `doi:10.3847/1538-4365/ab61fc`, https://iopscience.iop.org/article/10.3847/1538-4365/ab61fc
- Mostafavi, P., et al. (2022), *"Alpha-proton Differential Flow of the Young Solar Wind: Parker Solar Probe Observations"*, *ApJL* 926, L38, `arXiv:2202.03551`, https://arxiv.org/abs/2202.03551
- Raouafi, N. E., et al. (2023), *"Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum"*, *Space Sci. Rev.* 219, 8, `arXiv:2301.02727`, https://arxiv.org/abs/2301.02727
- Rivera, Y. J., et al. (2024), *"In situ observations of large amplitude Alfvén waves heating and accelerating the solar wind"*, *Science* 385, 962, `arXiv:2409.00267`, https://arxiv.org/abs/2409.00267
- Rivera, Y. J., et al. (2025), *"Differentiating the acceleration mechanisms in the slow and Alfvénic slow solar wind"*, *ApJ* 980, 70, `arXiv:2501.02163`, https://arxiv.org/abs/2501.02163
- Rivera, Y. J., et al. (2026), *"Measured energy exchange in coronal hole solar wind from its solar origins to the heliosphere"*, *ApJ*, `arXiv:2610.04669`, https://arxiv.org/abs/2610.04669
- Salem, C. S., et al. (2023), *"Precision Electron Measurements in the Solar Wind at 1 au from NASA's Wind Spacecraft"*, *A&A* 675, A162, `arXiv:2107.08125`, https://arxiv.org/abs/2107.08125
- Verscharen, D., Klein, K. G., & Maruca, B. A. (2019), *"The multi-scale nature of the solar wind"*, *Living Rev. Sol. Phys.* 16:5, `arXiv:1902.03448`, https://arxiv.org/abs/1902.03448
```
