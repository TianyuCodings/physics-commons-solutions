# Revision Summary for PC-000314 (Issue #11541)

All three reviewer requests on Issue `#11541` have been addressed in full in `SOLUTION.md` and `verify.py`. Every updated number is reproduced deterministically by `python3 -W error verify.py` (executed offline from `/tmp`, exit code 0, runtime ~77.6 s, zero warnings).

---

## Reviewer Request 1: Extra Vibrational Mode ($606\text{ cm}^{-1}$ at $1{,}000\text{ cm}^{-1}$) in the Kalra (2023) Comparison

**Reviewer request:**
> Please disclose, justify and test the extra vibrational mode ($606\text{ cm}^{-1}$ reorganization energy at $1{,}000\text{ cm}^{-1}$) that `verify.py` adds only in the Kalra comparison: without it, $J = 20\text{ cm}^{-1}$ gives about $7.4$ to $12.2\text{ nm}$ instead of $4.48$ to $7.24\text{ nm}$ and no longer brackets $6.6\text{ nm}$ (and the $980\text{ cm}^{-1}$ row totals about $4{,}760$, not $5{,}200\text{ cm}^{-1}$), so either support this choice from data and show the results with and without it, or revise the reconciliation claim.

**What changed:**
- **Full disclosure and physical grounding (`SOLUTION.md`: Result #3, Derivation Sec. 3, Verification, Comparison with known results; `verify.py`: Sec. 2 & Sec. 3.7):**
  - Explicitly disclosed the previously hidden `extra_vib_lam = 606.0` mode ($\omega_{\text{extra}} = 1{,}000\text{ cm}^{-1}, S = 0.606, \gamma_v = 25\text{ cm}^{-1}$). Explained that it was a heuristic lumped proxy for residual Franck–Condon active indole modes beyond the dominant $1{,}588\text{ cm}^{-1}$ mode ($S = 0.50, \lambda_{\text{intra},1} = 794\text{ cm}^{-1}$, Jaiswal et al. 2022) to raise $\lambda_{\text{intra}}$ to $1{,}400\text{ cm}^{-1}$ toward native tubulin/microtubule's measured total absorption–emission Stokes shift ($5{,}133.2\text{ cm}^{-1}$ for $280 \to 327\text{ nm}$ in Babcock et al. 2024; $5{,}411.3\text{–}5{,}863.5\text{ cm}^{-1}$ for $280 \to 330\text{–}335\text{ nm}$).
  - Replaced the single-table Kalra section in `verify.py` (Sec. 3.7) with a transparent **three-model comparison** reporting the exact per-row $2\lambda_{\text{tot}}$ on every line, plus Kalra et al.'s point-dipole reference coupling ($J = 2.51\text{ cm}^{-1}$ for $\mu_{\text{Trp}} = 2.07\text{ D}, n = 1.4, \kappa = \sqrt{2/3}$), the effective coupling $J_{\text{req}}$ needed to hit $L_D = 6.6\text{ nm}$, and frequency sensitivity for $\omega_{\text{extra}} \in \{750, 1{,}000, 1{,}350\}\text{ cm}^{-1}$.
  - Added a consistency check in `verify.py` (Sec. 2) verifying that including additional intramolecular modes (Model B or Model C) strictly *shortens* $\tau_{\text{FID}}$ and first-crossing $\tau_{\text{echo}}$ (e.g., at $\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}$: $\tau_{\text{FID}} = 4.24 \to 4.05 \to 3.57\text{ fs}$, $\tau_{\text{echo}} = 8.38 \to 8.31 \to 7.92\text{ fs}$), confirming that using Model A ($1{,}588\text{ cm}^{-1}$ only) in Sections 2 and 4 is strictly conservative for coherence upper bounds.
  - Revised the reconciliation claim honestly: we no longer claim a parameter-free point-dipole reconciliation of $6.6\text{ nm}$ at $J = 20\text{ cm}^{-1}$. Instead, we show that (i) at Kalra et al.'s point-dipole $J = 2.51\text{ cm}^{-1}$, all three models give $L_D = 0.56\text{–}1.53\text{ nm}$ (agreeing with Kalra et al.'s $1.54\text{ nm}$ FRET simulation); (ii) reaching $6.6\text{ nm}$ incoherently requires an enhanced effective coupling $J_{\text{req}} \in [10.8, 29.5]\text{ cm}^{-1}$ depending on $\lambda_{\text{intra}}$; and (iii) in **all** three models, any such $J_{\text{req}}$ lies deep inside the overdamped incoherent regime ($\lambda_{\text{env}}/\lambda_{\text{crit}} \gg 1$, $\tau_{\text{sup}} \approx 8\text{ fs}$, $k_{\text{HEOM}}/k_F \le 0.985$), while $J = 62.82\text{ cm}^{-1}$ ($6.0\text{ D}$) overpredicts $L_D$ ($14.07\text{–}28.49\text{ nm}$).

**Before / after numbers (Kalra comparison, $a = 1.53\text{ nm}, \tau_F = 2.5\text{ ns}, z = 2\text{–}3$):**

| Quantity | Before (previous submission) | After (this revision) |
| :--- | :--- | :--- |
| Model A ($1{,}588\text{ cm}^{-1}$ only, no extra mode, $\lambda_{\text{intra}} = 794\text{ cm}^{-1}$) | Not shown | $2\lambda_{\text{tot}} = 3{,}548\text{–}3{,}988\text{ cm}^{-1}$; $J=20\text{ cm}^{-1} \Rightarrow L_D = \mathbf{7.41\text{–}12.20\text{ nm}}$ (does not bracket $6.6\text{ nm}$); $J_{\text{req}}(6.6\text{ nm}) = \mathbf{10.82\text{–}17.82\text{ cm}^{-1}}$ |
| Model B ($1{,}588 + 750\text{ cm}^{-1}$ explicit CASPT2/MM modes from Jaiswal et al. 2022, $\lambda_{\text{intra}} = 966.5\text{ cm}^{-1}$) | Not shown | $2\lambda_{\text{tot}} = 3{,}893\text{–}4{,}333\text{ cm}^{-1}$; $J=20\text{ cm}^{-1} \Rightarrow L_D = \mathbf{6.25\text{–}10.22\text{ nm}}$; $J_{\text{req}}(6.6\text{ nm}) = \mathbf{12.91\text{–}21.14\text{ cm}^{-1}}$ |
| Model C ($1{,}588 + 1{,}000\text{ cm}^{-1}[606]$ lumped proxy, $\lambda_{\text{intra}} = 1{,}400\text{ cm}^{-1}$) | Undisclosed extra mode; header stated `$2\lambda = 5200\text{ cm}^{-1}$` for all rows including $\lambda_{\text{env}} = 980\text{ cm}^{-1}$ | Explicitly disclosed with per-row totals: **$2\lambda_{\text{tot}} = 4{,}760\text{ cm}^{-1}$** ($\lambda_{\text{env}} = 980$) and **$5{,}200\text{ cm}^{-1}$** ($\lambda_{\text{env}} = 1{,}200$); $J=20 \Rightarrow L_D = 4.48\text{–}5.49\text{ nm}$ ($\lambda_{\text{env}}=1{,}200$) and $5.92\text{–}7.24\text{ nm}$ ($\lambda_{\text{env}}=980$); $J_{\text{req}} = \mathbf{18.22\text{–}29.47\text{ cm}^{-1}}$ |
| Kalra dipole reference ($J = 2.51\text{ cm}^{-1}$) | Not shown | $L_D = 0.56\text{–}1.53\text{ nm}$ across Models A–C (matches Kalra's $1.54\text{ nm}$) |

---

## Reviewer Request 2: Comparison with Echternach (2026)

**Reviewer request:**
> Please restate the comparison with Echternach (2026): that paper applies the $1/\varepsilon^2$ scaling only to static contributions and says it is unknown whether dynamic fluctuations are suppressed, and we did not find the 173-fold protection or the 300 fs coherence time there, so the claimed refutation and the 'Echternach-protected' regime should be narrowed or clearly labelled as your own assumptions.

**What changed:**
- **Primary-source verification of Echternach (2026) (`echternach_2026.xml`):** Verified verbatim that Sec. 3.1.5 applies $\Gamma \propto 1/\varepsilon^2$ strictly to *static* electrostatic contributions and explicitly states *"Whether dynamic fluctuations are also suppressed remains unknown"* (Sec. 4.2.3 similarly flags superionic proton conduction $\sigma_\parallel \sim 3\text{ S/m}$ as a potential noise source). Verified from the MathML equations in Sec. 4.1.1 that Echternach actually computes $(\varepsilon_{\parallel,\text{conf}}/\varepsilon_{\parallel,\text{bulk}})^2 \approx (1{,}030/74)^2 \approx 194$ (using Wang et al.'s bulk-like $74$, not $78.4$ which produced $172.6 \approx 173$), extending Tegmark's $\tau_T \approx 10^{-13}\text{ s}$ to a conditional single-channel static-Coulomb estimate $\tau \approx 2 \times 10^{-11}\text{ s}$ ($20\text{ ps}$), with no mention of $173\times$ or $300\text{ fs}$.
- **Narrowed and accurate restatement (`SOLUTION.md`: Result #1 & #4, Which open part, Derivation Sec. 1 & 4, Verification, Comparison with known results; `verify.py`: Sec. 1 & Sec. 4):**
  - Removed all claims of "refuting Echternach (2026)", all occurrences of `173-fold protection`, and the `"Echternach-protected (300 fs)"` label.
  - Restated Section 1 precisely: our Kramers–Kronig / Onsager–Pekar calculation directly addresses the **open dynamic-fluctuation question** left unanswered in Echternach (2026, Sec. 3.1.5 & 4.2.3) within equilibrium linear-response Onsager–Debye–conductive cavity electrodynamics for neutral dipolar $^1L_a$ transitions—showing that raising $\varepsilon_0$ from $78.4$ (or Wang et al.'s $74$) to $1{,}030$ strictly *increases* $\lambda_{\text{solv}}$ ($+2.74\%$ / $+2.92\%$ Onsager; $+2.97\%$ / $+3.15\%$ with $\sigma_\parallel = 3\text{ S/m}$) and *shortens* $\tau_{\text{echo}} \propto (\tau_D/\varepsilon_0)^{1/3}$. Thus even if static-Coulomb noise were suppressed by $1/\varepsilon^2$, dynamic dipolar solvation remains a femtosecond bottleneck.
  - In Section 4 (2D-UV $5\sigma$ SNR bounds), relabeled the $\tau_{\text{coh}} = 300\text{ fs}$ ($\gamma^* = 17.7\text{ cm}^{-1}$) comparator explicitly as our own **illustrative phenomenological Haken–Strobl benchmark** (`Illustr. 300fs`), AND added a separate **`Static-only 20ps`** Haken–Strobl benchmark ($\gamma^* = 0.265\text{ cm}^{-1}$, corresponding to Echternach Sec. 4.1.1's $20\text{ ps}$ static-Coulomb timescale if dynamic dephasing were absent).

**Before / after (Echternach comparison & 2D-UV benchmarks):**

| Item | Before (previous submission) | After (this revision) |
| :--- | :--- | :--- |
| Scope of Section 1 bound | "refuting the $\Gamma \propto 1/\varepsilon^2$ extrapolation in Echternach 2026" | "addressing the open dynamic-fluctuation question posed in Echternach (2026, Sec. 3.1.5 & 4.2.3)" within equilibrium linear-response dipolar cavity electrodynamics |
| Static dielectric ratio attributed to Echternach | $(1030/78.4)^2 = 173\times$ (not in Echternach 2026) | $(1{,}030/74)^2 \approx 194$ ($\tau \approx 2 \times 10^{-11}\text{ s} = 20\text{ ps}$, conditional single-channel static-Coulomb estimate, Sec. 4.1.1) |
| 2D-UV long-lived comparators ($\tau_{\text{FWHM}} = 7\text{–}20\text{ fs}$, realistic / opt. SNR) | `"Craddock / Echternach-protected (300 fs)"`: $14\text{–}25$ / $11\text{–}20$ | Separated into three explicitly labeled Haken–Strobl benchmarks: Craddock ($\gamma^*=50\text{ cm}^{-1}$): **$21.1\text{–}25.1$ / $16.9\text{–}20.1$**; our illustrative $300\text{ fs}$ ($\gamma^*=17.7\text{ cm}^{-1}$): **$14.3\text{–}15.8$ / $11.5\text{–}12.6$**; static-only $20\text{ ps}$ ($\gamma^*=0.265\text{ cm}^{-1}$): **$11.0\text{–}11.8$ / $8.8\text{–}9.4$** |

---

## Reviewer Request 3: Echo Decay Time Range with the $1{,}588\text{ cm}^{-1}$ Mode

**Reviewer request:**
> Please correct the echo time range with the $1{,}588\text{ cm}^{-1}$ mode: `verify.py` takes the last point below the $1/e$ threshold, so $43.6\text{ fs}$ (and $47.6\text{ fs}$) come from a later revival, while the first $1/e$ crossing is about $8.4\text{ fs}$ for those baths, which changes the stated range $[8.0, 43.6]\text{ fs}$ to about $[8.0, 8.4]\text{ fs}$.

**What changed:**
- **Fixed root-finding bug in `verify.py` (Sec. 2):** Replaced `ts_scan[np.where(echo_v_exp <= 1.0)[0][-1]]` (which picked the last point below threshold after a vibrational revival on a $0.4\text{ fs}$-step grid) with a strict **first $1/e$ crossing** finder (`first_crossing_brentq` + fine `0.05 fs` scan and Brent refinement) for both `tau_FID` and `tau_echo` (and linearly interpolated first crossings for HEOM `tau_sup` and OU `tau(l1)`/`tau(SR)`).
- **Updated echo bounds and separately disclosed vibrational revivals (`SOLUTION.md`: Result #2, Derivation Sec. 2, Verification, Comparison with known results; `verify.py`: Sec. 2):**
  - Updated the physiological tubulin ($\lambda_{\text{env}} \in [850, 1{,}300]\text{ cm}^{-1}$) echo decay range with the $1{,}588\text{ cm}^{-1}$ mode from `[8.0, 43.6] fs` to **`[8.07, 8.45] fs`** (and `8.48 fs` for the extreme sheltered $\lambda_{\text{env}} = 500\text{ cm}^{-1}$ bath).
  - Separately reported the later single-site intramolecular $1{,}588\text{ cm}^{-1}$ vibrational recurrence peaks near $2t \approx 36\text{–}40\text{ fs}$, noting explicitly that the echo amplitude briefly rebounds above $1/e$ only for the slow buried ($0.430$ at $38.9\text{ fs}$, last crossing $43.6\text{ fs}$) and extreme sheltered ($0.570$ at $39.5\text{ fs}$, last crossing $47.6\text{ fs}$) baths, and stays below $1/e$ for $\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}$ ($0.218$) and $1{,}300\text{ cm}^{-1}$ ($0.022$).

**Before / after numbers ($\tau_{\text{echo}}$ with $1{,}588\text{ cm}^{-1}$ mode):**

| Bath | Before (`[0][-1]`, last crossing) | After (first $1/e$ crossing via Brent) | Separate vibrational revival peak ($2t \approx 36\text{–}40\text{ fs}$) |
| :--- | :--- | :--- | :--- |
| Exposed Trp ($\lambda_{\text{env}} = 1{,}300\text{ cm}^{-1}$) | $8.0\text{ fs}$ | **$8.07\text{ fs}$** | $0.022 < 1/e$ at $35.9\text{ fs}$ |
| Tubulin mid ($\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}$) | $8.0\text{ fs}$ | **$8.38\text{ fs}$** | $0.218 < 1/e$ at $37.8\text{ fs}$ |
| Buried conserv. ($\lambda_{\text{env}} = 850\text{ cm}^{-1}$) | $43.6\text{ fs}$ (from revival) | **$8.45\text{ fs}$** | $0.430 > 1/e$ at $38.9\text{ fs}$ (last crossing $43.6\text{ fs}$) |
| Extreme sheltered ($\lambda_{\text{env}} = 500\text{ cm}^{-1}$) | $47.6\text{ fs}$ (from revival) | **$8.48\text{ fs}$** | $0.570 > 1/e$ at $39.5\text{ fs}$ (last crossing $47.6\text{ fs}$) |
| **Stated physiological range ($\lambda_{\text{env}} \in [850, 1{,}300]$)** | **$[8.0, 43.6]\text{ fs}$** | **$[8.07, 8.45]\text{ fs}$** | Clearly separated as single-site vibrational recurrence |

---

## Additional Consistency & Audit Improvements

- Added newly opened primary citations to `## Sources` for the intramolecular indole $^1L_a$ Huang–Rhys factors (**Jaiswal et al. 2022**, *JACS* `10.1021/jacs.2c04565`, `PMC9305959`) and protein-Trp hydration dynamics (**Qin, Zhang, Wang, & Zhong 2012**, *J. Phys. Chem. B* `10.1021/jp305118n`, `PMC3499651`), plus arXiv/PMC links for opened sources (`Craddock et al. 2014` `arXiv:1405.3170`, `Kalra et al. 2023` `PMC10037452`, `Wang et al. 2025` `arXiv:2407.21538`).
- Refined first-$1/e$-crossing extraction in HEOM (`tau_sup`: `[7.35, 8.63] fs`, `18.22 fs` at $c_{12}=0.8$) and OU multi-site decay (`tau(l1) = 8.05–8.28 fs`, `tau(SR) = 7.97–8.19 fs`) via linear interpolation instead of integer-grid step rounding.
- **Fixed HEOM phase-boundary horizon truncation bug (`verify.py` Sec. 3.6, `SOLUTION.md` Result #3 & Verification):** Extending the evolution window in $\lambda_{\text{crit}}(J, \tau_c)$ bisection from fixed $600\text{ fs}$ (which truncated slow $J = 10\text{ cm}^{-1}$ oscillations with $T_{\text{hop}} = 833.9\text{ fs}$) to $t_{\max} = \max(600\text{ fs}, 8 T_{\text{hop}})$ (verified converged against $16 T_{\text{hop}}$ to $<0.01\text{ cm}^{-1}$) updated $\lambda_{\text{crit}}(10\text{ cm}^{-1})$ from `4.18 / 1.35 / 0.87` to **`8.48 / 2.14 / 0.94 cm^-1`** (and $J=20, \tau_c=30\text{ fs}$ from `16.81` to **`18.39 cm^-1`**), updating the Stokes-shift margin at $J = 10\text{ cm}^{-1}$ to $115.2\text{–}1{,}035.2\times$.
- **Disclosed explicit 2D-UV `C_SE-ESA = 0.80` contrast and damped-cosine vs. full Brownian Förster check:** Explicitly documented and printed $C_{\text{SE-ESA}}$ on every 2D-UV row (including the assumed $0.80$ resolved-line contrast for Haken–Strobl benchmarks and factorized pure-dephasing envelope for `Physiol. 6D+vib`), matched `L_bounds = (55, 4, 2, 2)` for `Conserv. c=0.8`, and added the full Brownian-oscillator KMS detailed-balance check ($2.7192$ vs. $e = 2.7183$) alongside the damped-cosine check.
- Removed overclaiming language ("refuting", "definitive", "unassailable", casual uses of "exact"), cleaned `## Claim` to start with `partial result`, stripped machine-local paths, grounded $f \in [0.10, 0.15]$ directly in opened Kalra et al. (2023) / Babcock et al. (2024) spectral parameters, and verified every cited value directly against opened source texts and `verify.py` output.
