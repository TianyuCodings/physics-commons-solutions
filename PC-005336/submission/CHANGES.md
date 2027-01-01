# Revision Summary for PC-5336 (Issue #12924)

This document itemizes every change made in [SOLUTION.md](file:///workspace/submission/PC-005336/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-005336/verify.py) in direct response to the three reviewer requests on `OpenRSI-Foundation/physics-commons` issue `#12924`, together with additional primary-source corrections identified during our full audit.

---

## Response to Reviewer Request 1: Full All-Fissioning-Nuclei Comparison & Mass-/Distance-Independent Observables

**Reviewer request:** *Compare the HFB and control models with all of their fissioning nuclei included (previous draft counted only $Z \ge 104$ in HFB, omitting HFB actinide fission including $^{254}\mathrm{Cf}$, while the control was $^{254}\mathrm{Cf}$ alone calibrated to Wang et al.), or narrow the claim and drop the statement that it separates $Z \ge 104$ from actinide fission by mass- and distance-independent observables (a raw flux excess depends on both).*

**Changes made:**
- **Replaced the asymmetric comparison with a full all-fissioning-nuclei comparison** ([SOLUTION.md](file:///workspace/submission/PC-005336/SOLUTION.md) `Result §2`, `Derivation §§2–3`, Tables 1–2; [verify.py](file:///workspace/submission/PC-005336/verify.py) Modules 2 & 4):
  - Extracted all six exact vector heating curves from Holmbeck et al. (2023b, Fig. 2, `heavy_element_heating2.pdf`): `Z = all`, `Z < 104`, and `Z < 90` for both HFB-27/HFB-14 and FRDM2012/FRLDM.
  - Verified zero-free-parameter agreement of Holmbeck et al. (2023b) Fig. 2 FRDM actinides with Wang et al. (2020) Fig. 4 (`lc_FRDM_10r_3.pdf`) to **$0.41\%\text{–}3.34\%$ across $5\text{–}300\,\mathrm{d}$** (and verified Zhu et al. 2021 Eqs. 5–10 thermalization against Holmbeck et al. 2023b's 1-day Case B masses to $1.1\%\text{–}5.7\%$).
  - Included **all** fissioning nuclei in HFB (`Z = all`, bracketing HFB's $90 \le Z \le 103$ actinide SF fraction $f_{\mathrm{fis}}^{\mathrm{HFB,act}} \in [0.50, 1.00]$, fiducial $0.75$, from Zhu et al. 2021 Fig. 14a & Table 3) and compared **Full HFB (`Z = all`)** directly against **HFB actinides-only (`Z < 104`)** and **Full FRDM (`Z = all`)**.
  - Reported honestly that HFB's own actinides overtake $Z \ge 104$ near $t \approx 15\,\mathrm{d}$ and supply **$87.1\%\text{–}97.9\%$** of HFB $Z \ge 90$ heating at $30\text{–}300\,\mathrm{d}$ (exceeding FRDM $^{254}\mathrm{Cf}$ by $1.91\text{–}14.0\times$).
  - Reversed the previous `#12924` claim that HFB $\mathcal{R}_{\gamma/\mathrm{bol}}$ falls at $30\,\mathrm{d}$: with HFB actinides included, $\mathcal{R}_{\gamma/\mathrm{bol}}$ rises monotonically from $6.71\text{–}7.11 \times 10^{-4}$ ($1\,\mathrm{d}$) to $4.70\text{–}4.94 \times 10^{-3}$ ($10\,\mathrm{d}$) and $8.22\text{–}9.06 \times 10^{-3}$ ($30\,\mathrm{d}$) in Case A, converging with both HFB `Z < 104` ($9.17 \times 10^{-3}$) and Full FRDM ($9.01 \times 10^{-3}$) at $10\text{–}100\,\mathrm{d}$.
- **Dropped the false claim that raw flux excesses are mass- and distance-independent**, and separated observables into three strict categories:
  1. *Mass- and distance-independent:* Optically thin dimensionless flux ratio $F_{>3.5}(5\,\mathrm{d})/F_{>3.5}(30\,\mathrm{d})$ and slope $\alpha_\gamma[5\to 30\,\mathrm{d}]$ (Full HFB $8.81\text{–}14.29$, fiducial $10.77$, $\alpha_\gamma = -1.21\text{ to }-1.48$; vs. HFB `Z < 104` $1.90$, $\alpha_\gamma = -0.36$; vs. Full FRDM $1.33$, $\alpha_\gamma = -0.16$ — separating Full HFB by $6.64\text{–}10.77\times$ from Full FRDM and $4.64\text{–}7.52\times$ from HFB `Z < 104` across a $100\times$ mass span $0.00051\text{–}0.05\,M_\odot$ and wind obscuration, while explicitly noting the nuclear-physics caveat of hypothetical unmeasured $1\text{–}10\,\mathrm{d}$ $Z \le 103$ SF confounders).
  2. *Distance-independent only:* $\mathcal{R}_{\gamma/\mathrm{bol}}(t)$ (Case B $1\,\mathrm{d}$ contrast $17.7\text{–}18.8\times$ vs. Full FRDM, but only $1.44\times$ above HFB `Z < 104` and convergent across models at $t \ge 10\,\mathrm{d}$ for fixed mass).
  3. *Strictly conditional (mass- and distance-dependent):* Raw fluxes $F_{>3.5}(t) \propto M_{\mathrm{ej}} P_{\mathrm{esc}}/D^2$ (labeled conditional in Table 1 and text: Case A $89.1\text{–}94.9\times$ at $1\,\mathrm{d}$, $5.22\text{–}5.66\times$ at $10\,\mathrm{d}$; Case B $18.9\text{–}20.1\times$ at $1\,\mathrm{d}$).

---

## Response to Reviewer Request 2: Giuliani et al. (2018) `2.31 MeV` Barrier RMS & FRDM-vs.-HFB Spread

**Reviewer request:** *Correct the BCPM–FRLDM barrier RMS deviation to the `2.31 MeV` given by Giuliani et al. (`arXiv:1704.00554`), not `2.03 MeV`, update the `16.40`-decade and `2.53 × 10^16` figures ($\approx 18.7$ decades), and do not present this pairwise model difference as explaining the FRDM-versus-HFB abundance spread without a calculation showing it.*

**Changes made** ([SOLUTION.md](file:///workspace/submission/PC-005336/SOLUTION.md) `Result §1`, `Derivation §5`, `Verification`; [verify.py](file:///workspace/submission/PC-005336/verify.py) Module 6):

| Quantity | Issue `#12924` (Old) | Revised (New) | Source / Basis |
|---|---|---|---|
| BCPM–FRLDM $\mathrm{RMS}(B_f)$ | `2.03 MeV` | **`2.31 MeV`** | Giuliani+18 (`1704.00554`, Sec. III.B, 3,640 nuclei) |
| $\Delta\log_{10} t_{1/2,\mathrm{sf}}$ ($a = 8.08$) | `16.40 decades` | **`18.66 decades`** ($\approx 18.7$) | $8.08 \times 2.31 = 18.6648$ |
| SF half-life factor $10^{\Delta\log_{10} t}$ | `2.53 × 10^16` | **`4.62 × 10^18`** | $10^{18.6648} = 4.6217 \times 10^{18}$ |
| BCPM–HFB-14 $\mathrm{RMS}(B_f)$ | *(not reported)* | **`1.03 MeV`** (`8.32 decades`, `2.10 × 10^8`) | Giuliani+18 (`1704.00554`, Sec. III.B) |
| HFB-14–FRLDM $L^2$ triangle bracket | *(not reported)* | **`[1.28, 3.34] MeV`** (`10.34–26.99 decades`) | Exact triangle inequality $|2.31 \pm 1.03|$ |
| Claim explaining FRDM vs. HFB spread | Presented BCPM–FRLDM as explaining spread | **Dropped.** Explicitly states BCPM–FRLDM illustrates general microscopic-vs.-macroscopic barrier sensitivity; Holmbeck+23b's FRDM2012/FRLDM vs. HFB-27/HFB-14 spread couples barriers, masses, and $\beta$-decay rates/branchings | Holmbeck+23b Sec. 2–3.1; Lund+23 (`2208.06373`) |

---

## Response to Reviewer Request 3: Rf Mass Numbers (`A = 267–275`, Not `A_fis ≥ 278`) & Exact `10 Mpc` BNS Rate

**Reviewer request:** *Fix two further statements: $Z \ge 104$ does not require $A_{\mathrm{fis}} \ge 278$, since the Holmbeck et al. tables include fissioning Rf isotopes at $A = 269\text{–}275$ (the threshold comes only from your assumed $Z/A$ band), and $10\text{–}1700\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ within $10\,\mathrm{Mpc}$ gives about $0.004\text{–}0.7$ events per century, not $0.04\text{–}7$.*

**Changes made** ([SOLUTION.md](file:///workspace/submission/PC-005336/SOLUTION.md) `Result §§1, 3`, `Derivation §§4–5`, `Verification`; [verify.py](file:///workspace/submission/PC-005336/verify.py) Modules 3, 5, 6):

| Item | Issue `#12924` (Old) | Revised (New) |
|---|---|---|
| $Z \ge 104$ fissioning mass threshold | Claimed "$Z \ge 104$ requires $A_{\mathrm{fis}} \ge 278$" | **Dropped.** Directly verified in Holmbeck+23b Tables A1–A4: fissioning Rf ($Z=104$) isotopes appear at **$A = 269\text{–}275$** (up to $278$) in HFB ($Z/A = 0.378\text{–}0.387$) and **$A = 267$** in FRDM ($Z/A = 0.390$). Clarified that $A_{\mathrm{fis}} \ge 278$ only arises if fission is artificially restricted to an assumed $Z/A \le 0.375$ $r$-process-path band. |
| Roederer+23 light-fragment mass range | `A_L ≈ 104–112` | **`A = 99–110`** (Ru–Ag, $44 \le Z \le 47$; Gd–Pt $64 \le Z \le 78, A > 150$, directly verified from `2312.06844`). |
| GWTC-3 BNS rate within $10\,\mathrm{Mpc}$ ($V = 4.1888 \times 10^{-6}\,\mathrm{Gpc}^3$) | `0.04–7 events per century` (off by $10\times$; `verify.py` comment `~1 event/decade`) | **`4.19 × 10^-5 – 7.12 × 10^-3 yr^-1` = `0.00419–0.712` ($\approx 0.004\text{–}0.7$) events per century** (and $40\,\mathrm{Mpc}$: `0.268–45.6` events per century). |

---

## Additional Primary-Source Corrections Caught During Full Audit

1. **Holmbeck et al. (2023b) HFB mass model name:** Corrected `HFB-24` $\to$ **`HFB-27`** masses (+ `HFB-14` barriers), verified verbatim in `2304.02125/src/main_edit1_clean.tex`.
2. **Holmbeck et al. (2023b) Appendix A vs. Fig. 2 normalization reconciliation:** Forensic audit of Tables A1–A4 (`verify.py` Module 3) showed $t_{\mathrm{th},f} = 207.0\,\mathrm{d}$ ($206.4\,\mathrm{d}$ at $0.010\,M_\odot$), $t_{\mathrm{th},\alpha} = 103.7\,\mathrm{d}$ ($103.2\,\mathrm{d}$ at $0.010\,M_\odot$), and $^{281}\mathrm{Sg}$ $b_f Q_f = 254.2\,\mathrm{MeV}$ at $0.010\,M_\odot$ (vs. unphysical $508.9\,\mathrm{MeV}$ at $0.005\,M_\odot$), proving Appendix A's heating entries were computed at $M_{\mathrm{ej}} = 0.010\,M_\odot$ rather than the $0.005\,M_\odot$ stated in text. Anchoring fluxes to the mass-independent Fig. 2 curves (matching Wang+20 Fig. 4 to $0.4\text{–}3.3\%$) removes the previous $2\times$ flux overestimate, updating Full HFB (`Z=all`, $0.01\,M_\odot, 0.3c$, $[1,10]\,\mathrm{d}$, GEF) $3\sigma$ ToO horizons from COSI/AMEGO/AMEGO-X `134 / 316 / 329 kpc` to **`97.8–104.0 / 224.8–239.2 / 235.3–250.3 kpc`** (fiducial $f_{\mathrm{act}}=0.75$: **`100.9 / 232.1 / 242.9 kpc`**, or `296.2 kpc` on AMEGO-X including the $+49\%$ fission-fragment $\beta$-decay $>3.5\,\mathrm{MeV}$ component) and updating the required flux-sensitivity gain beyond AMEGO-X to reach $10\,\mathrm{Mpc}$ from `928×` to **`1,596–1,695×`** ($40\,\mathrm{Mpc}$: **`25,540–27,117×`**).
3. **Caputo et al. (2022, `arXiv:2208.04990`) AMEGO-X sensitivity figure number:** Corrected `Fig. 10` $\to$ **`Fig. 13`** (`AM004.png`, verified directly in `2208.04990/src/main.tex`).
4. **Prior issue citation & verified bibliography:** Updated `Comparison with known results` to reference issue `#12924` explicitly, and expanded `Sources` exclusively with primary papers directly downloaded and verified (adding Giuliani+18 `1704.00554`, Zhu+21 `2010.03668`, Lund+23 `2208.06373`, Zhu+18 `1806.09724`, Korobkin+20 `1905.05089`).
