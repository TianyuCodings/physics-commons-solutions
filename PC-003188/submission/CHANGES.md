# Revision Summary for PC-003188 (Issue #14925)

This revision addresses all three reviewer requests from GitHub Issue #14925 (`Schuture`, 2026-12-30) and corrects three minor factual/typographical issues discovered while auditing the previous submission against the primary sources. Every updated number, cross-match, and statistical test is verified end-to-end by `verify.py` (stdlib, `numpy`, and `scipy` only; runtime `21.9 s` under `python3 -W error`, exit code `0`).

---

## Reviewer Request 1
> *"1. Please withdraw or restate the claim in Result 2 and the comparison table that Paper I's <1.5% is refuted: a 95% upper limit larger than 1.5% shows only that the data do not establish that value, not that the fraction is higher."*

### Resolution
- **Withdrawn everywhere:** Removed every occurrence of *"refutes"*, *"refutation"*, *"falsifies"*, or *"corrects"* applied to Paper I's $<1.5\%$ claim across `Result` item 2, `Claim`, `Which open part`, `Derivation` Sec. 3, `Verification`, `Comparison with known results`, and `verify.py`.
- **Statistically accurate restatement:** Explicitly separated (a) **model-dependent smooth extrapolations** of the 330-SN catalog, which are *compatible* with $<1.5\%$ (Gaussian: $0.26\%$ under Model A, $1.37\%$ under Model B2e; Split-Gaussian: $1.09\%$ under Model A, $4.72\%$ under Model B2e), from (b) **model-independent inhomogeneous-Poisson 95% CL upper bounds** in $[-14.5, -14.0)$, which are $<8.69\%$ (Model A), $<13.86\%$ (Model B2e), and $<15.05\%$ (Model B1) under strict $k=0$ ($5.8\times\text{--}10.0\times$ looser than $1.5\%$), and $<13.37\%$ (Model A), $<20.97\%$ (Model B2e), and $<22.69\%$ (Model B1) of $R_{{\rm IIP},331}$ under the $k=1$ (`+SN 2023usp`) sensitivity case (whose two-sided 95% Poisson CI $[0.07\%, 15.70\%]$ [Model A] / $[0.11\%, 24.63\%]$ [Model B2e] still includes fractions $<1.5\%$).
- **Restated conclusion:** The ZTF CLU survey lacks the effective volume to **establish** a model-independent $<1.5\%$ upper bound fainter than $-14.5\ \mathrm{mag}$; it does **not** establish that the true fraction exceeds $1.5\%$.

| Item | Previous submission | Revised submission |
|---|---|---|
| Result 2 heading & text | *"Refutation of Paper I's '$<1.5\%$' Claim"* / *"exceeds Paper I's claimed $1.5\%$ by $5.8\times$ to $9.2\times$"* | *"Statistical Status of Paper I's '$<1.5\%$' Figure"* — data do **not refute** $<1.5\%$ (Gaussian extrapolations give $0.26\%\text{--}1.37\%$); ZTF CLU lacks effective volume to **establish** $<1.5\%$ model-independently ($5.8\times\text{--}10.0\times$ looser in $[-14.5, -14.0)$ alone for $k=0$, and $k=1$ 95% CI $[0.07\%, 15.70\%]$ [A] / $[0.11\%, 24.63\%]$ [B2e] still includes $<1.5\%$). |
| Claim & Comparison table | *"refuting Paper I's $<1.5\%$ GP-smoothed claim"* / *"Refutes Paper I's $<1.5\%$ claim by $5.8\times$–$9.2\times$"* | *"shows that ZTF CLU cannot establish a model-independent $<1.5\%$ upper bound fainter than $-14.5\ \mathrm{mag}$, while remaining statistically compatible with a true fraction $<1.5\%$"*. |

---

## Reviewer Request 2
> *"2. Please reconcile the k=0 count in [-14.5, -14.0) with SN 2023usp (peak M_r = -14.26, Das et al. Paper III Table 8), which appears to fall in the Paper I window but is not in the 330-SN catalog; cross-match Paper III's sample against the catalog and either update the affected limits and fits or justify each exclusion."*

### Resolution
1. **Programmatic Object-by-Object Cross-Match (embedded and asserted in `verify.py` Section 2):**
   Cross-matched all **19 ZTF LLIIP SNe** (`ZTF_LLIIP_table.tex`) and **6 brighter ZTF SNe** (`ZTF_bright_table.tex`) from Das et al. (2026, Paper III, `2605.18960`) against all **330 ZTF IDs** in Paper I (`zenodo_metasample.csv`), Paper II's machine-readable table (Zenodo `15717884`), ZTF BTS Explorer, ALeRCE public ZTF alerts, NED, and TNS AstroNotes:
   - **Matched in Paper I (9/19 LLIIP + 3/6 Bright):**
     - LLIIP: `ZTF22aakdbia` (`SN 2022jzc`, $-14.91$, omitted from Paper III Table 8), `ZTF22abssiet` (`SN 2022zmb`, $-15.72$), `ZTF22abvaetz` (`SN 2022aang`, $-15.44$), `ZTF22abyivoq` (`SN 2022acko`, $-15.83$), `ZTF23aackjhs` (`SN 2023bvj`, $-14.88$, faintest in Paper I, mislabeled `SN 1995al` in Paper I Table 2), `ZTF23abnogui` (`SN 2023wcr`, $-15.58$), `ZTF24aaasazz` (`SN 2024ov`, $-16.03$), `ZTF24aabppgn` (`SN 2024wp`, $-15.52$), `ZTF24aaplfjd` (`SN 2024jxm`, $-16.00$). All 8 with Paper III Table 8 $M_r$ agree with Paper I `peakrhost` within $<0.02\ \mathrm{mag}$.
     - Bright: `ZTF19abqhobb` (`SN 2019nvm`, $-17.59$), `ZTF21abouuat` (`SN 2021ucg`, $-17.56$), `ZTF23absdcgi` (`SN 2023zcu`, $-16.73$).
   - **Excluded from Paper I (10/19 LLIIP + 3/6 Bright) — complete table of justifications:**

| ZTF ID | IAU Name | Group | Paper III $M_r$ | P3 Plat. / P2? | Disc. / 1st ZTF | Public ZTF $r$ ($r_{\min}$) | Exclusion justification vs. Paper I criteria |
|---|---|---|---:|:---:|---|---:|---|
| **`ZTF23abpbuha`** | **`SN 2023usp`** | **LLIIP** | **$-14.26$** | **No / No** | **2023-10-03 / 2023-11-03** | **3 (18.26)** | **Fails Step 3 (solar conjunction, no rise constraint):** `AstroNote 2023-270` reports emergence from solar conjunction with no explosion constraints; 1st public ZTF alert $+31\ \mathrm{d}$ post-Gaia / $+22\ \mathrm{d}$ post-ATLAS ($r=18.31\to 18.26\to 18.84$, 0 $g$ alerts); Paper III phase $115\ \mathrm{d}$ on 2024-02-15 implies ZTF proxy $t_0 \approx \text{2023-10-23}$ ($+20\ \mathrm{d}$ post-Gaia). **Sole $M_r > -14.5$ in-window event.** |
| `ZTF24abtczty` | `SN 2024abfl` | LLIIP | $-14.13$ | Yes / Yes | 2024-11-15 / 2024-11-14 | 0 forced-phot | **Post-Paper-I window** (Nov 2024, 7.5 mo after Paper I's stated 2024-04-01 cutoff). |
| `ZTF23abgmhgw` | `SN 2023vci` | LLIIP | $-15.69$ | No / No | 2023-09-24 / 2023-09-24 | 10 (20.03) | **Fails Step 2 ($m_r < 20$):** disc 20.2, ALeRCE $r_{\min} = 20.03$; no named CLU host or fitted plateau. |
| `ZTF24aaezido` | `SN 2024cro` | LLIIP | $-14.98$ | No / No | 2024-01-16 / 2024-04-03 | 3 (20.04) | **Fails Step 2, Step 3, & Apr 1 date cut:** PS1 disc 20.5; 1st ZTF alert 2024-04-03 at $r_{\min} = 20.04$, 3 alerts. |
| `ZTF23aabksje` | `SN 2023azx` | LLIIP | $-15.56$ | No / No | 2023-01-28 / 2023-03-13 | 19 (18.05) | **Fails Step 3 (rise) & non-CLU host:** 1st ZTF alert $+44\ \mathrm{d}$ post-ATLAS, 0 pre-nondets; `AstroNote 2023-23` host-line $z=0.0116$, no named host. |
| `ZTF22abtjefa` | `SN 2022aaad` | LLIIP | $-15.06$ | Yes / Yes | 2022-11-12 / 2022-11-12 | 56 (15.21) | **Anonymous non-CLU host** ($z\approx 0.01$, accounted for in 19% RCF correction; explicitly commented out in Paper I Table B1 line 944: `%ZTF22abtjefa`). |
| `ZTF23aanxrjm` | `SN 2023kmk` | LLIIP | $-15.02$ | No / No | 2023-06-13 / 2023-06-15 | 43 (17.59) | **Anonymous non-CLU host ($z\approx 0.01$) & 138-d seasonal gap** (no fitted plateau). |
| `ZTF23aaquhaz` | `SN 2023mpz` | LLIIP | $-17.53$ | No / No | 2023-07-09 / 2023-07-09 | 48 (17.38) | **Anonymous host** (`GALEXASC J202049.64+092955.3`, no CLU spec-$z$) **& luminosity mismatch** (Paper III Table 8 lists bright $M_r = -17.53$). |
| `ZTF23absscow` | `SN 2023ywa` | LLIIP | $-15.91$ | No / No | 2023-12-03 / 2023-12-11 | 17 (18.05) | **Anonymous non-CLU host & sparse early plateau** (26-d and 86-d gaps; no fitted plateau). |
| `ZTF24aaejecr` | `SN 2024btj` | LLIIP | $-16.02$ | Yes / Yes | 2024-02-05 / 2024-02-12 | 0 ($g$-only) | **Zero public ZTF $r$-band alerts** (38 $g$-only alerts) & borderline non-LLIIP brightness ($-16.02 < -16.0$). |
| `ZTF20aaynrrh` | `SN 2020jfo` | Bright | $-17.48$ | No / No | 2020-05-06 / 2020-05-06 | 50 (14.44) | **2020 inactivity window** (excluded by Paper I). |
| `ZTF20abotkfn` | `SN 2020qmp` | Bright | $-17.10$ | No / No | 2020-10-31 / 2020-10-31 | 80 (14.17) | **2020 inactivity window** (excluded by Paper I). |
| `ZTF23abvgvab` | `SN 2023abim` | Bright | $-17.12$ | No / No | 2023-12-25 / 2023-12-27 | 18 (17.61) | **Anonymous non-CLU host ($z\approx 0.01$) & incomplete plateau** (BTS dur $>29.2\ \mathrm{d}$). |

2. **Reconciliation & Full $N=331$ ($k=1$, $+\text{SN 2023usp}$) Sensitivity Analysis:**
   Because Paper I's `skysurvey` applies Step 2–4 cuts to the real ZTF observing schedule (removing solar-conjunction events without constrained rises), strict $k=0$ ($N=330$) is self-consistent with Paper I's effective volume. However, because Caltech private forced photometry is not public and Paper III Sec. 2 claims Step 2–4 compliance, we added the complete $N=331$ ($k=1$, adding `SN 2023usp` at $M_r = -14.26$, $D_L = 30.23\ \mathrm{Mpc}$) sensitivity analysis across every affected rate, upper limit, unbinned LF fit, bootstrap, Bayes factor, and crossover:

| Affected quantity | Strict $N=330$ ($k=0$ in $[-14.5,-14.0)$) | Sensitivity $N=331$ ($k=1$, $+\text{SN 2023usp}$) |
|---|---|---|
| Model B2 selection fit $(k, m_{50}, \gamma_D)$ | $(3.073, 19.111, 0.305)$ | $(3.046, 19.090, 0.271)$ (virtually unchanged) |
| Model A rates $R_{\rm IIP}$ / $R_{\rm LL}$ [$f_{\rm LL}$] | $39{,}043$ / $7{,}466$ [$19.1\%$] | $40{,}181$ / $8{,}604$ [$21.4\%$] ($\Delta R = +1{,}138$) |
| Model B2e rates $R_{\rm IIP}$ / $R_{\rm LL}$ [$f_{\rm LL}$, shortfall] | $54{,}951$ / $17{,}731$ [$32.3\%$, $3.78\times$] | $57{,}505$ / $20{,}285$ [$35.3\%$, $3.30\times$] ($\Delta R = +2{,}554$) |
| $[-14.5,-14.0)$ 95% CL $\Phi_{95}$ (% IIP): A / B2e / B1 | $6{,}783$ ($8.69\%$) / $15{,}228$ ($13.86\%$) / $16{,}607$ ($15.05\%$) | $10{,}741$ ($13.37\%$) / $24{,}115$ ($20.97\%$) / $26{,}297$ ($22.69\%$) |
| $[-14.5,-14.0)$ point rate & two-sided 95% CI (A / B2e) | $0$ / $0$ | $2{,}264$ ($2.82\%$, CI $[0.07\%, 15.70\%]$) / $5{,}083$ ($4.42\%$, CI $[0.11\%, 24.63\%]$) |
| Bins $M_r > -14.0$ & $M_{\rm hide}$ | $-12.19$ (A), $-12.74$ (B2e), $-12.84$ (B1) | **Unchanged** ($k=0$ for $M_r > -14.0$) |
| Turnover LRT $2\Delta\ln\mathcal{L}$ ($\ln\mathrm{BF}$): A / B2e | $116.92$ ($+59.57$) / $44.25$ ($+23.45$) | $112.25$ ($+57.24$) / $41.41$ ($+22.03$) |
| Gaussian cutoff LRT ($p_{\rm boot}$, $\mathrm{BF}$): A / B2e | $1.10$ ($0.525, 0.870$) / $2.52$ ($0.295, 0.991$) | $0.07$ ($0.960, 0.648$) / $0.26$ ($0.910, 0.658$) |
| **Schechter cutoff LRT ($p_{\rm boot}$, $\mathrm{BF}$): A / B2e** | $4.99$ ($0.055, 1.480$) / **$9.19$ ($0.010, 5.261$)** | $1.00$ ($0.685, 0.713$) / **$2.48$ ($0.285, 0.906$)** (tension vanishes!) |
| Crossover $M_\times(\mathrm{LRN}=\mathrm{IIP})$ | $-14.69$ to $-13.94\ \mathrm{mag}$ | $-14.64$ to $-13.81\ \mathrm{mag}$ |
| LRN/IIP at $M_r=-13.0$ (B2e-SplitG to A-Gauss) | $22.7\times$ to $10{,}933\times$ ($\mathrm{FPR}\le 4.89\times 10^{-3}$) | $11.8\times$ to $6{,}376\times$ ($\mathrm{FPR}\le 9.45\times 10^{-3}$) |

---

## Reviewer Request 3
> *"3. In Result 4, please compare like with like for the H-alpha ROC AUCs (the gap-transient values are emission FWHM, the supernova photospheric values are not), or remove the photospheric separation claim."*

### Resolution
- **Confirmed the discrepancy in the primary source:** Opening Paper II (`2506.20068/main.tex`, Fig. 4 caption, line 401) confirmed that Paper II's photospheric H$\alpha$ velocities are *"Expansion velocities measured from the **absorption minima** of the H I $\lambda 6563$ P-Cygni line"*, whereas Karambelkar et al. (2023) Tables 1 & 4 measure Lorentzian H$\alpha$ **emission FWHM**.
- **Removed the invalid photospheric ROC claim completely:** Deleted `LLIIP_PHOT_VHA` and all photospheric-absorption vs. emission-FWHM ROC AUC numbers from `SOLUTION.md` and `verify.py`. Retained P-Cygni absorption velocities only as a clearly labeled qualitative early-time spectral descriptor ($v_{\rm abs}$) in the multi-epoch classification matrix.
- **Computed strictly like-for-like H$\alpha$ emission FWHM ROC AUCs** comparing Paper III Table 8 nebular H$\alpha$ emission FWHM (Gaussian fits, $n=18$ full and $n=16$ clean subset excluding `SN 2023mpz` [$M_r=-17.53$] and `SN 2024cro` [$99.98\ \text{\AA}$ with no error bar]) against Karambelkar+23's Lorentzian H$\alpha$ emission FWHM ($n=7$ LRN, $8$ ILRT, $3$ LBV), matching summary statistics like-for-like (per-SN median vs. Table 4 per-SN median, AND per-SN max vs. Table 4 / Table 1 per-SN max), plus a phase-matched $>100\ \mathrm{d}$ late-time ILRT cross-check (Karambelkar+23 Table 4 + Valerin+25b), and explicitly documented residual epoch and Gaussian-vs-Lorentzian profile-model caveats:

| H$\alpha$ ROC comparison | Previous submission | Revised submission (strictly like-for-like emission FWHM) |
|---|---|---|
| Photospheric LLIIP ($v_{\rm abs}$) vs. gap-transient emission FWHM | Reported $\mathrm{AUC} = 1.000$ (LRN), $1.000$ (ILRT), $0.909$ (LBV) | **Removed** (apples-to-oranges: P-Cygni absorption minimum $\neq$ emission FWHM). |
| Nebular LLIIP vs. gap-transient emission FWHM (summary matching) | Mixed per-SN median ($n=18$ LLIIP) vs. K23 Table 1 rounded max: $1.000$ (LRN), $0.972$ (ILRT), $0.352$ (LBV) | **Matched summaries:** Per-SN median vs. K23 Table 4 median: **$1.000$** ($p=4.16\times 10^{-6}$, LRN), **$0.979$** ($p=8.96\times 10^{-6}$, ILRT), **$0.352$** ($p=0.471$, LBV), ILRT vs. LRN **$0.795$** ($p=0.0638$). Per-SN max vs. K23 Table 4 max: **$1.000$** (LRN), **$0.986$** (ILRT), **$0.407$** (LBV), ILRT vs. LRN **$0.804$** (Table 1 rounded max: $1.000, 0.986, 0.407, 0.759$). Clean $n=16$ LLIIP: $1.000$ (LRN), $0.977\text{--}0.984$ (ILRT), $0.271\text{--}0.333$ (LBV). Phase-matched $>100\ \mathrm{d}$ ($n=16$ clean LLIIP vs. $n=4$ late ILRT): **$1.000$** ($p=4.13\times 10^{-4}$). |

---

## Additional Minor Factual / Typographical Fixes Caught During Audit
1. **`SN 2023usp` discovery epoch:** Previous `SOLUTION.md` Result 3 called `SN 2023usp` a *"post-Paper-I"* discovery. Corrected: `SN 2023usp` exploded in October 2023 (inside Paper I's window; excluded under Step 3 solar conjunction), whereas `SN 2024abfl` (November 2024) is post-Paper-I.
2. **Magnitude sign in Result 5 & Derivation Sec. 6:** Previous `SOLUTION.md` wrote *"ultra-faint $< -14.5$ SNe `SN 2023usp` and `SN 2024abfl`"*. Corrected to `$M_r > -14.5$` (fainter than $-14.5\ \mathrm{mag}$).
3. **`ZTF21aabfwwl` (`SN 2021iy`) provenance:** Previous `SOLUTION.md` wrote *"LLIIP in Das Paper I/II"*. Opening Paper II's LaTeX source (`2506.20068/main.tex`, line 1915) showed `ZTF21aabfwwl` is commented out of Paper II's published Table 1; corrected to *"Das Paper I"*.
4. **Shared prior for `N=330` vs. `N=331` Bayes factors:** Standardized the hard-cutoff marginal likelihood in `verify.py` Section 4 to the same prior $M_{\rm cut} \sim \mathrm{Uniform}(-15.5, -12.0)$ across both $N=330$ and $N=331$ (with likelihood $= 0$ for $M_{\rm cut} < M_{\max}$), alongside the Paper-III-constrained prior $\mathrm{Uniform}(-14.13, -12.0)$.
