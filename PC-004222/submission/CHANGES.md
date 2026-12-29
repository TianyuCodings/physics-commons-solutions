# Changes in Revision of PC-004222 (Issue #11922)

This revision directly and completely addresses all three reviewer requests posted on GitHub issue `#11922` for **PC-4222 (PC-004222)**. Every withdrawn claim has been removed across `SOLUTION.md` and `verify.py`, every replacement computation is derived directly from primary sources and archival NASA CDAWeb data, and all numerical outputs in `SOLUTION.md` and `CHANGES.md` are reproduced offline by `verify.py`.

---

## Reviewer Request 1: Withdraw or Redo the "PSF-Matched" Sinjan et al. Calibration and Claimed Center-to-Limb Resolution

> *Reviewer request:* "Please withdraw or redo the 'PSF-matched' Sinjan et al. calibration and the claimed resolution of the centre-to-limb contradiction: Sinjan et al. (arXiv:2407.08368) state that they do not consider instrumental spatial PSFs, and their 761.5 km case is the SO/PHI-FDT pixel size, not a match to HMI's optics."

### What Was Withdrawn and Corrected
1. **Explicit withdrawal:** We completely withdrew the claim that Sinjan et al. (2024, `arXiv:2407.08368`) Fig. 5's `761.5 km` curve represents an optical PSF-matched model of SDO/HMI, and withdrew the claim that it resolves the center-to-limb slope contradiction with Petrie et al. (2025).
2. **Primary-source correction (`SOLUTION.md` Sec. 2.3, `## Result` item 2, `## Which open part`, `## Comparison with known results`; `verify.py` Module 5):**
   - Quoted Sinjan et al. (2024, Sec. 4) verbatim confirming that they explicitly do *not* consider instrumental spatial PSFs, limited spectral sampling, or filter profiles, and that `761.5 km` is purely $8\times 8$ local-mean pixel binning for SO/PHI-FDT at $0.28\,\mathrm{au}$.
   - Added exact pixel digitization of **Sinjan et al. (2024) Fig. 8 (MDI-like Fourier-phase algorithm**, closer to HMI LOS) in addition to Fig. 5 (MILOS, used by SO/PHI), strictly at HMI's `362.5 km` pixel scale (`50/100 G` mean, plus `30 G` and `200 G` bounds). Both algorithms give **limb-peaked** PFSS transfer ratios ($\mathrm{Max/Min} < 1$).
   - Included a diagnostic check on SO/PHI-FDT `761.5 km` (`50 G`): under the MDI-like algorithm (Fig. 8), even `761.5 km` pixel binning remains limb-peaked ($\mathcal{A}_{\mathrm{ax}}=1.485$, $\mathcal{A}_{\mathrm{eq}}=1.443$, $\mathcal{A}_{\mathrm{eq}}/\mathcal{A}_{\mathrm{ax}}=0.972 < 1$).
   - Replaced the invalid unification with a primary-source separation of physical effects: pixel-binned radiative transfer without PSFs (Sinjan et al. 2024), optical Airy aperture PSF at disk center (Milić et al. 2024, `arXiv:2402.02486`: $1.31\times$ on $30\,\mathrm{G}$ MURaM at $0.2\,\mathrm{m}$ aperture; $1.18\times$ on SST/CRISP plage), stray-light-deconvolved HMI vs. SO/PHI-HRT (Sinjan et al. 2023 `arXiv:2303.16771`, 2026 `arXiv:2603.18744`: $\sim 1.2\times$ boost), and end-to-end aperture PSF + HMI 6-point spectral filter transmission (Petrie et al. 2025, `doi:10.3847/1538-4365/adcf9f`), while explicitly documenting Petrie et al. Sec. 7's **$23\text{–}25\%$ disk-center overshoot relative to Hinode/SOT/SP** ($-7.61$ vs. $-6.17\,\mathrm{G}$ net; $22.9$ vs. $18.4\,\mathrm{G}$ unsigned; SP itself is $1.79\text{–}1.87\times$ raw HMI).
   - Stated plainly that the HMI center-to-limb slope sign **remains unresolved in the published literature**, and showed via Table 3 (Module 5) that this unresolved slope sign causes a $\sim 1.6\times$ divergence in solar-maximum PFSS open-flux predictions ($1.19\text{–}1.31\times$ vs. $1.97\text{–}2.11\times$).
   - Also strengthened Theorem 2.1 (`SOLUTION.md` Sec. 2.1, `verify.py` Module 4) with an exact **same-sign median corollary**: $\mathrm{median}(B_r/M_r \mid B_r M_r > 0) \le 1$ identically ($0.9986 \to 0.9210$ for Liu et al.'s $\mathrm{FWHM}=85^\circ$ tilt), directly refuting Liu et al. (2026) Sec. 3.2.1–3.2.2's estimator.

### Old vs. New Numbers (Request 1)
| Quantity | Previous Submission | Revised Submission | Location |
|---|---|---|---|
| Sinjan et al. (2024) HMI `362.5 km` MDI-like (no PSF, 50/100 G) | *Not computed* | $\mathcal{A}_{\mathrm{ax}}=1.318$, $\mathcal{A}_{\mathrm{eq}}=1.210$, PFSS SolMin `1.401` (`30–200 G`: `1.370–1.439`), SolMax `1.186` (`1.134–1.194`), **Max/Min = `0.847`** | `SOLUTION.md` Sec. 2.3 Table 3; `verify.py` Module 5 |
| Sinjan et al. (2024) HMI `362.5 km` MILOS (no PSF, 50/100 G) | `1.612` / `1.310` (`Max/Min = 0.813`) | `1.616` / `1.315` (`Max/Min = 0.813`, re-digitized directly from PNG pixels) | `SOLUTION.md` Sec. 2.3 Table 3; `verify.py` Module 5 |
| Sinjan et al. (2024) `761.5 km` claimed as "HMI PSF-matched" | SolMin `1.642`, SolMax `1.860`, **Max/Min = `1.133`** (*claimed resolution*) | **Withdrawn** as HMI calibration; retained only as diagnostic SO/PHI-FDT `50 G` check showing MDI-like Fig. 8 gives $\mathcal{A}_{\mathrm{eq}}/\mathcal{A}_{\mathrm{ax}} = 0.972 < 1$ (still limb-peaked) | `SOLUTION.md` Sec. 2.3; `verify.py` Module 5 |
| Optical PSF / stray-light / Hinode SP primary benchmarks | *Omitted* | Milić+2024 (`0.2 m`, $\mu=1$): `1.31x`; Sinjan+2026 (`_dcon`): `~1.2x`; Hinode/SP vs. raw HMI: `1.79–1.87x`; Petrie+2025 vs. Hinode/SP: `+23–25%` overshoot | `SOLUTION.md` Sec. 2.3; `verify.py` Module 6 |

---

## Reviewer Request 2: Correct the "Radially Flat Within 5%" Claim, Quantify Day-Selection Sensitivity, and State Additions Beyond Bale et al. (`arXiv:2610.15741`)

> *Reviewer request:* "Please correct the claim that the signed flux is radially flat within 5%, because your own table gives 1.522 nT au^2 at 0.30-0.60 au (about 20% below the inner bin) and your all-day values also differ by more than 5%; state how much depends on day selection, and say what you add beyond Bale et al. (arXiv:2610.15741, first posted October 2026), who already report conserved sector-signed radial flux inside about 0.26 au."

### What Was Withdrawn and Corrected
1. **Correction of the false "radially flat within 5%" claim (`SOLUTION.md` `## Result` item 1, Sec. 1.2 Table 1; `verify.py` Module 2):**
   - Explicitly withdrew the statement that 1-min E1–E5 $\Phi_{\mathrm{Gauss}}$ is radially flat within $5\%$.
   - Expanded Table 1 to show **both** all-day 24-hr means (`All_G`), pooled HCS-free interior means (`PoolG`), equal-day interior means (`DayG ± SEM`), and explicit day-selection shifts (`(PoolG / All_G - 1) * 100%`).
   - Explicitly reported and explained the `1.522 nT au^2` value at `0.30–0.60 au` (`-20.0%` below the inner `1.902` bin): only $N=9$ interior days from Cruise 3–4 (equal-day mean `1.631 ± 0.187`), where 7 September 2019 days average `1.825` while 2 January 2020 days near the HCS average `0.953` with `1,436–1,440` min/day cadence (nearly 2$\times$ minute weight vs. 684–931 min/day in Sep 2019), AND explicitly reported that all-day 1-min values span `1.446` to `1.823 nT au^2` (`-20.7%` at `0.60–0.95 au`).
2. **Full 2018–2026 radial-bin & day-selection sensitivity audit (`SOLUTION.md` Sec. 1.3 Table 2; `verify.py` Module 3; new companion data file `radial_selection_audit.json`):**
   - Built `radial_selection_audit.json` deterministically from the exact same 6 SHA-256-matched 1-hr NASA CDAWeb CSVs already audited in `reduced_spacecraft_summary.json` (2,025 PSP days, 1,800 Solar Orbiter days, 2,608 OMNI days).
   - Quantified day-selection shifts explicitly across every radial bin and epoch: unbiased 3-day neighbor-polarity selection shifts $\Phi_{\mathrm{Gauss}}$ by `+4.3%` to `+25.0%` in 1-min E1–E5 bins (`+5.0%` to `+20.4%` in 1-hr E1–E5; `+6.2%` to `+14.7%` across 8-yr PSP `0.13–0.95 au` and `+10.6%` inside `0.13 au`; `+13.0–13.2%` at $1\,\mathrm{au}$ OMNI), whereas self-conditioned polarity-purity cuts (`Pure80`, $\ge 80\%$ same-sign hours) over-bias outer bins by `+25%` to `+39%` (pushing OMNI above even 1-hr unsigned $|B_R|R^2$: `3.053 > 2.824`).
   - Showed that on the exact 122 dates when PSP occupied `0.30–0.60 au` during Badman E1–E5, $1\,\mathrm{au}$ OMNI itself dropped by `20.9%` (`1.854 -> 1.466`), giving date-matched ratios `1.107 ± 0.074` (all-days) and `1.0028` (interior vs. same-date OMNI interior), proving the 2019–2020 dip is temporal solar-flux variation rather than radial non-conservation.
   - Showed that across 6–8 years of large-$N$ date-matched data from `0.046` to `1.05 au`, $\Phi_{\mathrm{Gauss}}(R)/\Phi_{\mathrm{Gauss}}^{\mathrm{OMNI}}(1\,\mathrm{au})$ lies in **`0.954–0.983`** (PSP, 4 bins) and **`0.963–1.015`** (Solar Orbiter, 3 bins), and added the HCS-free interior check on Solar Orbiter's 2025–2026 out-of-ecliptic pass (`|lat| >= 10 deg`, $N=204$ interior days: `3.322` vs. OMNI `3.319`, ratio `1.0008`).
3. **Full primary-source engagement with Bale, Horbury, & Matteini (2026, `arXiv:2610.15741`, posted October 2026) (`SOLUTION.md` `## Result` item 1, `## Which open part`, Sec. 1.1, `## Sources` #21, `## Comparison with known results`):**
   - Read `arXiv:2610.15741` in full, cited it prominently, and clearly separated what we **reproduce** from Bale et al. (conservation of sector-signed $\langle B_R\rangle R^2$ inside $10.6\text{–}56.8\,R_\odot = 0.049\text{–}0.264\,\mathrm{au}$ [$g = 2.00 \pm 0.02$] and upward bias of magnitude/mode proxies due to spherically polarized Alfvén-wave growth) from our **four explicit additions beyond Bale et al.**: (i) exact 3-factor decomposition of Badman et al.'s polar PSM including compressive lognormal skew $m_u/\bar{u}$ out to $1.00\,\mathrm{au}$, reconciling Badman et al. (2021) with Liu et al. (2026); (ii) date-matched radial conservation audit extending from `0.26 au` to `1.05 au` across PSP + Solar Orbiter + OMNI (explicitly left open in Bale et al. Sec. 5); (iii) quantitative day-selection / HCS-cancellation bias curves across radius; and (iv) out-of-ecliptic latitudinal invariance at Solar Orbiter ($|\lambda|\ge 10^\circ$, up to $16.83^\circ$) during Cycle 25 maximum.

### Old vs. New Numbers (Request 2)
| Quantity | Previous Submission | Revised Submission | Location |
|---|---|---|---|
| 1-min E1–E5 radial flatness claim | Claimed "radially flat ... all within $\pm 5\%$" (omitting `1.522` from the sentence) | **Withdrawn**; explicitly reports `-20.0%` at `0.30–0.60 au` (`1.522`, day-mean `1.631 ± 0.187`) and `-20.7%` across all-day means (`1.446–1.823`) | `SOLUTION.md` `## Result` #1, Sec. 1.2 Table 1; `verify.py` Module 2 |
| 1-min day-selection shifts (Pooled Int. vs. All-Day) | *Not reported* | E1–E3 `+1.1%`, E1–E5 `+4.3%`, `0.30–0.60 au` `-3.6%`, `0.60–0.95 au` `+25.0%`, OMNI 5CR `+18.5%` | `SOLUTION.md` Sec. 1.2 Table 1; `verify.py` Module 2 |
| 1-hr date-matched radial ratios (2018–2025) & day-selection audit | *Not computed* | E1–E5 `0.30–0.60 au`: OMNI `1.466` (`Int/OMNI_int = 1.0028`); 8-yr PSP (`0.04–0.95 au`): `0.954–0.983`; 6-yr SolO (`0.25–1.05 au`): `0.963–1.015`; unbiased selection `+6.2%` to `+14.7%` (PSP) / `+13.0%` (OMNI); `Pure80` `+25%` to `+39%` | `SOLUTION.md` Sec. 1.3 Table 2; `verify.py` Module 3; `radial_selection_audit.json` |
| Solar Orbiter out-of-ecliptic (`\|lat\| >= 10 deg`) | All-day only (`3.090` vs `3.297`, lat ratio `+1.71%`) | All-day `+1.71%` **plus** HCS-free interior ($N=204$): `3.322` vs. OMNI `3.319` (`ratio = 1.0008`, shift `+7.5%`) | `SOLUTION.md` Sec. 1.3; `verify.py` Module 3 |
| Bale et al. (`arXiv:2610.15741`) comparison | *Not cited* | Cited and compared directly across `## Result`, `## Which open part`, Sec. 1.1, `## Sources` #21, and `## Comparison with known results` | `SOLUTION.md` |

---

## Reviewer Request 3: Withdraw the Circular "Within 15% With No Fitted Parameters" Closure, Reconcile Calibration Tables, and Eliminate the `0.55` Cancellation

> *Reviewer request:* "Please withdraw the 'within 15% with no fitted parameters' closure, or support it with an independent calculation: verify.py uses hand-entered calibration ranges (which differ from your Sec. 2.3 table and draw on the Sinjan curve above) and hand-entered model fluxes, and in the 22-year test the 0.55 cancels, leaving only a comparison of your chosen calibration factor with 1.40/0.76."

### What Was Withdrawn and Corrected
1. **Explicit withdrawal (`SOLUTION.md` `## Result` item 4, `## Which open part`, Sec. 3.2; `verify.py` Module 6):**
   - Completely withdrew the claim of a "parameter-free closure within $\pm 15\%$ across five epochs" and removed the corresponding `assert 0.85 <= resid <= 1.15` check from `verify.py`.
2. **Elimination of hand-entered calibration ranges and eyeballed model fluxes:**
   - Removed all three hand-entered calibration intervals from `verify.py` (`[1.55, 1.73]`, `[1.82, 2.05]`, `[1.68, 1.92]`) that disagreed with Sec. 2.3's PFSS transfer table and depended on the withdrawn Sinjan `762 km` curve. Every $K_{\mathrm{mag}}$ in Table 4 (`SOLUTION.md` Sec. 3.2) and Module 6 (`verify.py`) is now pulled **programmatically** from Table 3 / Module 5 (100% consistent across code and text).
   - Removed the eyeballed raw HMI plot fluxes (`0.900 nT` for PSP E1–E5 and `1.550 nT` for Oct 2014) and fixed Linker et al. (2017) Table 1's exact raw HMI LOS PFSS($2.5$) value (`0.650 nT`, replacing `0.655 nT`). Replaced all benchmarks with exact published primary-source values:
     - **CR 2098 (Linker et al. 2017 Table 1):** raw HMI PFSS($2.5$) $= 0.650\,\mathrm{nT}$ vs. cleaned ACE strahl $1.6055\,\mathrm{nT}$ ($R_{\mathrm{req}} = 2.470\times$).
     - **CR 2101 (Linker et al. 2021 Tables 4–5):** raw HMI EUV CH $= 0.548\text{–}0.676\,\mathrm{nT}$ vs. cleaned $1.628\,\mathrm{nT}$ ($R_{\mathrm{req}} = 2.41\text{–}2.97\times$; exact Table 5 MHD MIDM obscuration $387/284 = 1.363\times$, replacing rounded `1.357x`).
     - **PSP E1–E5 (Badman et al. 2021 exact published ADAPT PFSS `1.2–1.8`):** cleaned Gauss flux `1.605–1.807` gives ratio `0.89–1.51x`.
     - **Oct 2014 (Heinemann et al. 2024 exact text):** cleaned OMF $10.0\times 10^{14}\,\mathrm{Wb} = 3.556\,\mathrm{nT}\,\mathrm{au}^2$ vs. 6-$R_{ss}$-averaged unscaled PFSS $5.0\times 10^{14}\,\mathrm{Wb} = 1.778\,\mathrm{nT}\,\mathrm{au}^2$ ($R_{\mathrm{req}} = 2.00\times$, range `1.32–2.78x`).
     - **CR 2163 (Petrie et al. 2025 Sec. 6 exact):** raw HMI PFSS($2.5$) $= 1.173\,\mathrm{nT}$, Petrie-calibrated $= 2.133\,\mathrm{nT}$ ($K_{\mathrm{mag}} = 1.818$), vs. cleaned OMNI $2.760\,\mathrm{nT}\,\mathrm{au}^2$ (uncleaned $3.033$; $R_{\mathrm{req}} = 2.352\times$).
3. **Elimination of the `0.55` algebraic cancellation in the 22-year Rice & Yeates (2026) test:**
   - Removed the tautological `2.447 vs 2.545 (+4.0%)` "closure test" where `0.55` cancelled between `K_out = 0.76/0.55` and `R_req = 1.40/0.55`.
   - Stated explicitly in `SOLUTION.md` Sec. 3.2 and `verify.py` Module 6 that after eclipse-constrained Outflow optimization ($\mathrm{Outflow}/\mathrm{OSF} = 0.76$, scale-invariant boost $K_{\mathrm{out}} = 0.76/0.55 = 1.3818$), the remaining shortfall directly specifies a **residual target** of $1/0.76 = 1.316\times$ above MDI/$1.40\times$HMI (equivalently $1.40/0.76 = 1.842\times$ above raw HMI), which is *not* an independent closure test.
4. **Transparent, non-circular sensitivity matrix (`SOLUTION.md` Sec. 3.2 Table 4; `verify.py` Module 6):**
   - Evaluates every authentic published calibration law from Table 3 alone and combined with $K_{\mathrm{out}} = 1.3818$, demonstrating cleanly: (i) every single mechanism alone fails across phases ($-41\%$ to $-44\%$ for outflow alone; $-34\%$ to $-43\%$ on CR 2098 and $-10\%$ to $-56\%$ on CR 2163 for any HMI calibration alone); (ii) combined $K_{\mathrm{mag}} K_{\mathrm{out}}$ STILL leaves a **`-22.8%` to `-38.5%` shortfall on CR 2163** under all limb-peaked curves (Liu et al. 2026; Sinjan et al. 2024 HMI `362.5 km` MDI-like & MILOS); and (iii) Petrie et al. (2025) yields `-8%` to `-10%` on CR 2098 and `+6.8%` (exact CR 2163 map `2.948` vs `2.760`) to `+15.8%`–`+24.1%` (synthetic quiet-Sun proxy), with the explicit caveat of Petrie et al.'s `23–25%` disk-center overshoot relative to Hinode/SOT/SP.

### Old vs. New Numbers (Request 3)
| Quantity | Previous Submission | Revised Submission | Location |
|---|---|---|---|
| Closure claim & `verify.py` assertion | "Closes all five benchmark epochs within $\pm 15\%$ with zero fitted parameters" (`assert 0.85 <= resid <= 1.15`) | **Withdrawn**; replaced with non-circular sensitivity matrix showing `-22.8%` to `-38.5%` CR 2163 shortfall for limb-peaked curves vs. `+6.8%` (exact map) / `+15.8%`–`+24.1%` (proxy) for Petrie+2025 | `SOLUTION.md` `## Result` #4, Sec. 3.2 Table 4; `verify.py` Module 6 |
| Calibration ranges in Module 6 | Hand-entered `[1.55, 1.73]`, `[1.82, 2.05]`, `[1.68, 1.92]` (mismatched with Sec. 2.3) | **Removed**; 100% programmatically inherited from Module 5 (`verify.py` line 590) | `SOLUTION.md` Table 4; `verify.py` Module 6 |
| Benchmark raw HMI fluxes | CR 2098 `0.655`, PSP E1–E5 `0.900` (eyeballed), Oct 2014 `1.550` (eyeballed) | Exact primary-source only: CR 2098 `0.650` ($R_{\mathrm{req}}=2.470$), CR 2163 `1.173` ($R_{\mathrm{req}}=2.352$), CR 2101 CH `0.548–0.676` (MIDM obscuration `1.363x`), PSP E1–E5 ADAPT `1.2–1.8` (`0.89–1.51x`), Oct 2014 6-$R_{ss}$ `1.778` (`2.00x`) | `SOLUTION.md` Sec. 3.2; `verify.py` Module 6 |
| 2000–2022 Rice & Yeates (2026) test | `2.447` vs `2.545` (`+4.0%`, cancelling `0.55`) | Explicit residual target `1/0.76 = 1.316x` over MDI/$1.4\times$HMI (`1.40/0.76 = 1.842x` over raw HMI); Sinjan/Liu cycle-avg `1.290–1.465` (`-20%` to `-30%`), Petrie `1.791–1.878` (`-2.8%` to `+1.9%`); explicitly flagged as NOT an independent closure test | `SOLUTION.md` Sec. 3.2 Table 4; `verify.py` Module 6 |

---

## Verification of Revised Package

- Ran `python3 /workspace/submission/PC-004222/verify.py` from both `/workspace` and `/workspace/submission/PC-004222`: exits `0` in `~0.4 s`, offline, Python 3 stdlib + `numpy` + `scipy` only, loading `reduced_spacecraft_summary.json` and `radial_selection_audit.json` via `Path(__file__).resolve().parent` with SHA-256 verification.
- Verified `SOLUTION.md` contains exclusively the 7 required `##` sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`), cites only directly opened primary sources, and contains zero stale numbers or withdrawn claims.
