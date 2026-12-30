# Summary of Revisions for PC-000099 (Issue #11490 — Revision Round 2)

This Revision Round 2 directly addresses all three reviewer points from the `pc-intake:revision-2` comment on GitHub issue `#11490`, completes the full withdrawal of all stale Round-0/Round-1 claims across the repository and issue text, qualifies and removes the Fundamental-Plane exclusion by reporting exact survivor counts across $E_{\rm peak,min} \in [1.0, 1.6]\,\mathrm{GeV}$ alongside direct covariance-weighted spectral $\chi^2$ fits to published Fermi-LAT GCE data, and strictly scopes Theorem 3 to our common-spectrum quadratic estimator rather than List et al.'s neural-network SBI.

---

## Request 1: Finish Withdrawing the Cramér–Rao Floor Claim Across the Issue Title, Body Sections, and `PC-000099/README.md`

> **Reviewer request:** *"Please finish withdrawing the Cramér-Rao floor claim: the issue title, the 'Earlier submissions this builds on' section (which still says the floor explains N ~ 35,000) and PC-000099/README.md at the pinned commit (the earlier version, including the 3-4 photons attribution and the 14/828 survivors) still state what SOLUTION.md and CHANGES.md retract."*

### Root Cause Audited on GitHub Issue `#11490` & Pinned Commit `0b95bb44`
Direct inspection of `OpenRSI-Foundation/physics-commons` issue `#11490` and `TianyuCodings/physics-commons-solutions/PC-000099/README.md` (at pinned commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` and `main`) confirmed that while Round-1 `submission/SOLUTION.md` and `submission/CHANGES.md` retracted the Cramér–Rao floor, the 3–4 photons attribution, and the 14/828 survivors, the following public locations were never synced:
1. **Issue `#11490` Title:** Still read `[PC-99] Solution: Cramer-Rao floor N~21,000-32,500 on point-source count in the Galactic Center excess from multi-energy photon statistics`.
2. **Issue `#11490` `### Which open part does this address?`:** Still contained the truncated Round-0 text referencing Manconi et al.'s apparent conflict, `arXiv:2609.34155`, and the retracted two-regime FP island.
3. **Issue `#11490` `### Earlier submissions this builds on`:** Still contained the truncated Round-0 text claiming *"SCD peak 3–4 ph/src"* for PRL 2026, *"we derive the analytical Cramér–Rao floor explaining the $N \sim 35{,}000$ saturation"*, and *"spectral diversity cannot weaken their $N > 35{,}000$ lower bound"*.
4. **Issue `#11490` `### Result`:** Truncated mid-sentence inside item 1.
5. **Issue `#11490` `### Sources used`:** Still contained the uninspected Round-0 list (including misidentified `arXiv:1710.10266` and `arXiv:2609.34155`).
6. **Top-level `PC-000099/README.md`:** Still contained the Round-0 write-up claiming *"Cramér–Rao floor explains the PRL 2026 limit"*, *"3–4 photons/source"* for PRL 2026, *"0/828 model-independent impossibility"*, and *"14/828 surviving models"*.

### Changes Made
- Created a clean, completely up-to-date `submission/README.md` matching the revised `submission/SOLUTION.md` with **zero** Cramér–Rao floor claims, **zero** 3–4 photon misattributions to List et al. (PRL 2026), **zero** 14/828 survivors, **zero** "ruled out" Fundamental-Plane claims, and **zero** overclaims about List et al.'s CNN-SBI.
- Cleaned up internal naming in `submission/verify.py` (renamed `cr_results` $\to$ `sens_results`) and audited `SOLUTION.md`, `README.md`, and `verify.py` to confirm zero lingering Cramér–Rao floor claims.
- Provided exact, untruncated drop-in replacement text for **all** issue `#11490` sections and explicit repository sync instructions in **`## Required GitHub Issue & Repository Sync`** below.

---

## Request 2: Withdraw or Qualify the Fundamental-Plane Exclusion & Report Sensitivity to $E_{\rm peak,min}$ and Spectral-Fit Uncertainty

> **Reviewer request:** *"Please withdraw or qualify the Fundamental-Plane exclusion, which depends on your requirement 1.5 <= E_peak <= 2.8 GeV: rerunning your scan with the lower edge at 1.4 GeV gives 17 instead of 4 fiducial survivors and 9, 7 and 3 survivors for Gamma=1.2, Gamma=1.0 and PDL scaling (all reported as 0), and at 1.0 GeV (Calore et al., arXiv:1409.0042, find a 1-3 GeV peak) every disk-anchored case has 28 to 111, so either justify the edge with a fit to the measured spectrum and its uncertainty or report the counts as a function of it and drop 'ruled out'."*

### Changes Made
1. **Dropped "ruled out" completely** for the disk-anchored Fundamental Plane across `SOLUTION.md`, `README.md`, `verify.py`, and the drop-in issue `#11490` text.
2. **Reproduced and asserted every exact reviewer sensitivity number in `verify.py` (Section 5D)** across $E_{\rm peak,min} \in \{1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6\}\,\mathrm{GeV}$ (out of $1{,}775$ grid models, with $N \ge 35{,}000$, $N_{\rm 3PC} \le 7.8$, $\eta_{256}F_{\rm eff}(2\text{--}20) \le F_{1\gamma}$, $E_{\rm peak} \le 2.8\,\mathrm{GeV}$):
   - **Old (Round 1, fixed $E_{\rm peak,min}=1.5\,\mathrm{GeV}$):** Claimed disk-anchored FP "ruled out ($0/1{,}775$)" for $L_{\rm trans}\ge 2\times 10^{33}$, $E_{\rm disk}=1.8\,\mathrm{GeV}$, PDL $7/11$, $\Gamma=1.20$, and $\Gamma=1.00$ ($E_{\rm disk}=2.0$), with only $4/1{,}775$ fiducial survivors.
   - **New (Round 2, explicit scan over $E_{\rm peak,min}$):**
     - Fiducial ($\Gamma=1.45, L_{\rm trans}=10^{33}, E_{\rm disk}=2.0\,\mathrm{GeV}$): $4$ ($\ge 1.5\,\mathrm{GeV}$) $\to$ **`17`** ($\ge 1.4\,\mathrm{GeV}$) $\to$ $29$ ($\ge 1.3$) $\to$ $47$ ($\ge 1.2$) $\to$ $65$ ($\ge 1.1$) $\to$ **`87`** ($\ge 1.0\,\mathrm{GeV}$).
     - At $E_{\rm peak,min} = 1.4\,\mathrm{GeV}$: $\Gamma=1.20$ rises from $0 \to \mathbf{9}$, $\Gamma=1.00$ from $0 \to \mathbf{7}$, and PDL $7/11$ from $0 \to \mathbf{3}$ (matching all four reviewer counts exactly).
     - At $E_{\rm peak,min} = 1.0\,\mathrm{GeV}$: all 10 disk-anchored cases have **`28` to `111`** survivors (`28, 36, 43, 48, 61, 70, 76, 87, 92, 111`), matching the reviewer's exact range.
     - Also checked raw $F_{\rm eff}(2\text{--}20) \le F_{1\gamma}$ (differs by only $0\text{--}2$ models from $\eta_{256}F_{\rm eff}\le F_{1\gamma}$) and updated the conditional $>10\,\mathrm{GeV}$ disk-anchored FP count: $0/1{,}775$ at $E_{\rm peak,min}=1.5\,\mathrm{GeV}$ ($\max 9.53\times 10^{-13}$), $0\text{--}1$ at $1.4\,\mathrm{GeV}$, and $0\text{--}8/1{,}775$ at $1.0\,\mathrm{GeV}$ ($5$ fiducial, $\max 1.27\times 10^{-12}$).
3. **Added direct covariance-weighted spectral $\chi^2$ fits ($A \ge 0$) to published Fermi-LAT GCE data (`verify.py` Section 5C–5D):**
   - Embedded the published 14-bin GCE spectrum ($0.275\text{--}51.9\,\mathrm{GeV}$) and top-3 principal components of the systematic covariance matrix from Cholis, Zhong, McDermott & Surdutovich (PRD 105, 103023 (2022), `arXiv:2112.09706`, Table V & Eq. 17–18; official Zenodo `10.5281/zenodo.6423495`), cross-checking both their Table VI fixed stacked MSP full-ROI $\chi^2 = 76.30/13$ (bin-averaged: $75.39/13$; published $76.6/13$) and their Table VI Southern-sky free PLEC fit under Sec. VII's $0.45^2\,\Sigma^{\rm trunc}$ scaling ($\chi^2 = 23.07/11, \alpha=1.33, E_{\rm cut}=3.36\,\mathrm{GeV}$; published $23.1/11, \alpha=1.3\pm 0.2, E_{\rm cut}=3.5^{+0.6}_{-1.0}\,\mathrm{GeV}$), alongside Calore, Cholis & Weniger (2015, `arXiv:1409.0042`, Table 3 & 60-GDE $1\text{--}3\,\mathrm{GeV}$ peak band).
   - Quantitatively demonstrated why a sharp $E_{\rm peak} \ge 1.5\,\mathrm{GeV}$ edge is overly restrictive and why the spectral boundary depends on covariance prescription: on the cleaner Southern sky, the **$0.35\,\mathrm{dex}$ FP scatter broadens the summed SED and pulls the preferred peak downward by $0.28\text{--}0.35\,\mathrm{GeV}$** relative to a single PLEC:
     - Under **Cholis et al.'s published $0.45^2\,\Sigma^{\rm trunc}$ scaling**, single PLECs fail $p \ge 0.05$ ($\chi^2_{\min} = 23.38\text{--}24.70, p_{12}=0.016\text{--}0.025$), whereas $0.35\,\mathrm{dex}$ FP broadening improves the fit by $\Delta\chi^2 = 4.1\text{--}7.9$ ($\Gamma=1.45$: $2.15 \to 1.84\,\mathrm{GeV}$, $\chi^2=19.31/12, p=0.081$, $p_{13}\ge 0.05$ on $[1.60, 2.14]\,\mathrm{GeV}$), putting the fiducial grid on the $p=0.05$ edge ($\min\chi^2 = 22.51/13, p=0.048$; $0$ strictly $\le 22.36$) and admitting **$14/1{,}775$** survivors at $E_{\rm disk}=2.2\,\mathrm{GeV}, \Gamma=1.45$ ($\min\chi^2=19.80, p=0.100, \sigma_L\le 0.80$).
     - Under **conservative unscaled full-sky systematics ($1.0\,\Sigma^{\rm trunc}$)**, broadened FP ($\Gamma=1.45$) shifts the best fit from $1.98 \to 1.70\,\mathrm{GeV}$ ($\chi^2=17.30/12, p=0.139$, 95% CL $[1.37, 2.11]\,\mathrm{GeV}$, $p_{13}\ge 0.05$ down to $1.32\,\mathrm{GeV}$), admitting **$31/1{,}775$** fiducial survivors ($\min\chi^2 = 17.96, p=0.159$, $E_{\rm peak}\in[1.28,1.55]\,\mathrm{GeV}$) and **$3\text{--}52$ survivors in $8/10$ disk-anchored cases** (only $L_{\rm trans}=2\times 10^{33}, E_{\rm disk}=1.8$ and $3\times 10^{33}, 2.0$ fall marginally below $p=0.05$ at $p=0.027$ and $0.049$).
     - On the full $40^\circ\times 40^\circ$ ROI (enforcing physical $A \ge 0$), the $>10\,\mathrm{GeV}$ tail yields poor fits ($\chi^2_{\min} = 65.12\text{--}84.35/13, p<10^{-8}$; fiducial $68.93/13$) for all pure curvature-radiation FP models regardless of $E_{\rm peak}$.
4. **Isolated the genuinely peak-cut-robust physical conclusion:** Across every $E_{\rm peak,min}\ge 1.0\,\mathrm{GeV}$ and the Southern-sky spectral fit, sub-1-photon disk-anchored FP bulge MSPs still suffer **severe LF-width compression** ($\sigma_L \le 0.90\text{--}1.30$ at $1.0\,\mathrm{GeV}$; $\le 0.60\text{--}1.10$ under Southern-sky $p\ge 0.05$; vs. disk $\sigma_{L,\rm disk}=2.33$) and **peak softening** ($E_{\rm peak} \le 1.217\text{--}1.701\,\mathrm{GeV}$, $1.547\,\mathrm{GeV}$ fiducial).

---

## Request 3: Strictly Scope Theorem 3 to the Common-Spectrum Quadratic Estimator (Remove Claims About List et al.'s Neural-Network SBI)

> **Reviewer request:** *"Please remove the statement that spectral diversity cannot weaken List et al.'s N > 35,000 or conceal a bright population beneath their constraint, or demonstrate it with their method: Theorem 3 gives the bias of your own common-spectrum quadratic estimator, not of the neural-network simulation-based inference that produced their limit."*

### Changes Made
- **Removed every claim** across `SOLUTION.md`, `README.md`, `verify.py`, and the drop-in issue `#11490` text stating that pulsar-to-pulsar spectral diversity *"cannot weaken List et al.'s $N > 35{,}000$ lower bound"* or *"cannot hide/conceal a bright bulge MSP population beneath List et al.'s sub-1-photon Model O constraint"*.
- **Explicitly scoped Theorem 3** in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results` strictly to our **common-spectrum quadratic (second-cumulant Charlier-score LMP) estimator** $\widehat{F}_{\rm eff}^{\rm common}$ (plus our illustrative 3-bin common-spectrum CPG MLE verification in Section 4).
- **Documented the methodological gap explicitly:** Noted that List et al. (`arXiv:2507.17804`) obtain $N > 35{,}000$ via a DeepSphere graph CNN on HEALPix `nside=256` trained by quantile regression with Earth-mover's pinball loss on 790,000 simulated common-spectrum maps, and that determining the sign and magnitude of spectral-diversity bias for their neural-network SBI requires testing or retraining their CNN-SBI pipeline on spectrally diverse mock skies.
- **Reported the complete $\eta_{256}$ range across $E_{\rm peak,min}$ for our quadratic estimator:** $\eta_{256} \in [1.0088, 1.1255]$ for $E_{\rm peak}\in[1.5,2.8]\,\mathrm{GeV}$ and $[1.0059, 1.1255]$ for $[1.4,2.8]\,\mathrm{GeV}$ (strictly $>1$), dipping slightly to $0.9863$ at $E_{\rm peak}\in[1.0,1.4)\,\mathrm{GeV}$ for $\Gamma=1.00\text{--}1.20$, and reaching $0.8285$ at dim/soft $(\log_{10} L_0=31.0, \sigma_L=1.5)$.

---

## Required GitHub Issue & Repository Sync

To complete Request 1 and eliminate all stale text on GitHub issue `#11490` and the linked repository `TianyuCodings/physics-commons-solutions`:

1. **Repository sync:**
   - Replace top-level `PC-000099/README.md` with `submission/README.md` (included in this revision).
   - Regenerate `PC-000099/verify_output.txt` from `python3 -I submission/verify.py`.
   - Update the commit hash in `### Materials` of issue `#11490` to point to the new commit containing these updated files.

2. **Exact drop-in replacement for GitHub Issue `#11490` Title:**
```text
[PC-99] Partial result: Multi-energy photon-count Fisher sensitivity, diffuse-bias law, quadratic spectral-diversity bias, and Fundamental-Plane bulge-MSP peak-energy dependence
```

3. **Exact drop-in replacement for `### Which open part does this address?` (1,166 chars, `<1,200`):**
```markdown
PC-99 asks what produces the Fermi-LAT Galactic Center GeV gamma-ray excess (dark matter annihilation vs. unresolved millisecond pulsars vs. other sources), testing spatial distributions and photon statistics while propagating diffuse foreground uncertainty.

This work addresses the **multi-energy photon-statistics, foreground-bias, and bulge-MSP Fundamental-Plane** side of PC-99: (i) low-count multi-energy Fisher information, `nside=256` pixelization loss, and the $E_{\min}<2\,\mathrm{GeV}$ extension (arXiv:2507.17804); (ii) the all-orders sign of diffuse-mismodeling bias in Charlier-score estimation; (iii) spectral-diversity bias of common-spectrum quadratic estimators; and (iv) Fundamental-Plane bulge-MSP consistency with 3PC limits (arXiv:2403.00978), sub-1-photon bounds (arXiv:2507.17804), and GCE spectra (arXiv:1409.0042, arXiv:2112.09706).

**Not proved:** We do not resolve DM vs. MSPs or re-analyze Fermi-LAT FITS maps. Our Fisher benchmark does not bound sky source counts, Theorem 3 does not constrain List et al.'s CNN-SBI, and disk-anchored FP MSPs remain viable for $E_{\rm peak,min}<1.5\,\mathrm{GeV}$ or covariance-weighted spectral fits.
```

4. **Exact drop-in replacement for `### Earlier submissions this builds on` (2,179 chars, `<2,300`):**
```markdown
None. Searching `OpenRSI-Foundation/physics-commons` for `PC-99`, `PC-000099`, and `Galactic Center` returns zero prior accepted submissions; issue `#11490` is the sole prior PC-99 submission (revised here).

- **Collin et al. (2022, arXiv:2104.04529) & 1-band NPTF/1pPDF (arXiv:1506.05124, 1904.08430, 2002.12370):** We extend single-band CPG to $M$ energy bins with energy-dependent PSF and joint flux–spectrum distributions, proving the discrete Charlier-score Fisher identity (arbitrary $\mu_{p,e}\ll 1$) and the all-orders multi-energy Leane–Slatyer plus signed mean-refitting bias law.
- **List et al. (2021, arXiv:2107.09070; PRL 2026, arXiv:2507.17804):** List et al. (2021) found a 1-band SCD peaking at 3–4 ph/src; their 10-bin $2\text{--}20\,\mathrm{GeV}$ `nside=256` DeepSphere CNN-SBI (PRL 2026, Model O) pushes the SCD below 1 ph/src ($N_{\rm med}\sim 2\times 10^5$, $N>35{,}000$ at 90% C.L.) and notes $E_{\min}<2\,\mathrm{GeV}$ as an open extension. New here: (i) background-shape-invariant $39.1\text{--}41.4\%$ `nside=256` Fisher loss (treating our idealized sensitivity strictly as a benchmark, not a sky bound); (ii) the $E_{\min}=2\,\mathrm{GeV}$ break blind spot (extending to $0.5\,\mathrm{GeV}$ boosts multi-energy Fisher info $2.38\text{--}4.04\times$ and $\pi^0$-profiled info $13.8\text{--}480\times$); (iii) an analytical Charlier-score mechanism for downward ("too dim") diffuse refitting bias; and (iv) Theorem 3's spectral-diversity bias strictly for common-spectrum quadratic estimators (leaving CNN-SBI bias to simulation tests).
- **Holst & Hooper (2025, arXiv:2403.00978), Cholis et al. (2022, arXiv:2112.09706), Calore et al. (2015, arXiv:1409.0042), Kalapotharakos et al. (1904.01765, 2512.15065), Manconi et al. (2402.04733):** Combining 3PC, sub-1-photon limits, and the Fundamental Plane uncovers $L_{1\gamma}\approx L_{\rm trans}\approx 10^{33}\,\mathrm{erg\,s^{-1}}$, maps survivor counts across $E_{\rm peak,min}\in[1.0,1.6]\,\mathrm{GeV}$ and direct Cholis+22 spectral fits (showing disk-anchored FP MSPs remain viable while compressing $\sigma_L\le 0.90\text{--}1.30$ vs. disk $2.33$), and maps conditional $>10\,\mathrm{GeV}$ fluxes.
```

5. **Exact drop-in replacement for `### Result` (3,212 chars, `<3,300`):**
```markdown
Four analytical theorems and offline evaluations on published Fermi-LAT, 3PC, and GCE data (`submission/SOLUTION.md`, verified by `submission/verify.py`):

1. **Multi-Energy Fisher Info, Pixelization Loss, & $E_{\min}=2$ GeV Blind Spot (Theorem 1):**
   At arbitrary $\mu_{p,e}\ll 1$, the discrete Charlier-score Fisher info for $F_{\rm eff}=\mathbb{E}[F^2]/\mathbb{E}[F]$ at the DM boundary is $\mathcal{I}(0)=\frac{1}{2}\mathrm{Tr}[(D^{-1}\partial_{F_{\rm eff}} C)^2]$ ($-2.15\%$ vs. 2D pixel sum). On List et al.'s 812-wk `PSF3` setup ($2$–$20$ GeV, $F_{1\gamma}=8.8\times10^{-12}$ ph/cm$^2$/s):
   - *Idealized sensitivity (not a sky bound):* Unprofiled schematic background gives $F_{90}^{\rm ideal}(256)=(5.38$–$8.32)\times10^{-12}$ ($N_{90}^{\rm ideal}=20,993$–$32,452$ mono; $27,413$–$41,601$ cont). It does not bound sky counts or explain $N>35,000$ (diffuse shapes: $25,308$–$34,948$; $\pi^0$+IC profiling: $16,607$ BPL / $17,514$ PLEC).
   - *Pixelization:* `nside=256` loses $41.4\%$ (BPL) / $39.1\%$ (PLEC) of continuous-`PSF3` Fisher info (invariant $\le0.01\%$ across 4 diffuse shapes).
   - *$E_{\min}=2$ GeV blind spot:* 10 bins in $2$–$20$ GeV gain $1.026$–$1.097\times$ over 1 bin; extending to $0.5$ GeV cuts 1-bin info ($0.878\times$ BPL, $0.930\times$ DM) while boosting multi-energy info $2.38$–$4.04\times$ and $\pi^0$-profiled info $13.8$–$480\times$.

2. **All-Orders Leane–Slatyer & Signed Refitting Law (Theorem 2):**
   For diffuse residual $\delta\mu_\alpha$ and GCE bias $\delta_A$, $\mathbb{E}[\widehat{F}_{\rm eff}^{\rm LMP}]=F_{\rm eff}^{\rm true}/(1+\delta_A)+B_{\rm LS}$ ($B_{\rm LS}\ge0$): DM skies bias upward; PS skies bias downward when $B_{\rm LS}<F_{\rm eff}^{\rm true}$ and $\delta_A>B_{\rm LS}/(F_{\rm eff}^{\rm true}-B_{\rm LS})$.

3. **Quadratic-Estimator Spectral-Diversity Bias (Theorem 3):**
   $\Phi=F_{\rm eff}QQ^T+Q\Delta^T+\Delta Q^T+\Sigma^{(2)}$. Strictly for the common-spectrum quadratic Charlier-score estimator (not List et al.'s CNN-SBI), uncorrelated scatter gives $\eta_{\rm het}\ge1$; FP scaling gives $\eta_{256}\in[1.0088,1.1255]$ ($E_{\rm pk}\ge1.5$), $[1.0059,1.1255]$ ($\ge1.4$), $[0.9863,1.1255]$ ($\ge1.0$), and $0.8285$ at $(\log_{10}L_0=31,\sigma_L=1.5)$.

4. **Fundamental-Plane Bulge-MSP Peak Dependence & Spectral Fits (Theorem 4):**
   $F_{1\gamma}$ maps to $L_{1\gamma}=(0.973$–$1.093)\times10^{33}$ erg/s $\lesssim L_{\rm tr}$. On 1,775 models ($N\ge35,000$, $N_{\rm 3PC}\le7.8$, $\le F_{1\gamma}$, no Manconi cut), disk-anchored FP counts depend strongly on $E_{\rm pk,min}$: $4$ fiducial ($\ge1.5$ GeV), $17$ fiducial plus $9,7,3$ for $\Gamma=1.2,1.0$, PDL ($\ge1.4$), and $28$–$111$ across all 10 cases ($\ge1.0$, Calore+15 $1$–$3$ GeV band). Cholis+22 fits ($A\ge0$; Table VI MSP `76.30/13`, South PLEC `23.07/11`) fail on full ROI ($\chi^2_{\min}=65.1$–$84.4/13$); on South, $0.35$ dex FP scatter lowers peaks $0.28$–$0.35$ GeV ($14$ at $E_d=2.2$, fiducial $p=0.048$ under $0.45^2\Sigma$; $31$ fiducial, $3$–$52$ in $8/10$ cases under $1.0\Sigma$). Sub-1-photon disk FP MSPs compress $\sigma_L\le0.90$–$1.30$ (disk $2.33$) and $E_{\rm pk}\le1.22$–$1.70$ GeV; conditional $>10$ GeV fluxes are mapped over $(\Gamma,E_{\rm cut},b)$.
```

6. **Exact drop-in replacement for `### Sources used` (2,001 chars, `<2,900`):**
```markdown
All 27 sources below were directly downloaded and inspected (full citations in `submission/SOLUTION.md`):
- Goodenough & Hooper (2011) https://arxiv.org/abs/0910.2998
- Calore, Cholis & Weniger (2015) https://arxiv.org/abs/1409.0042
- Calore, Cholis, McCabe & Weniger (2015) https://arxiv.org/abs/1411.4647
- McCann (2015) https://arxiv.org/abs/1412.2422
- Bartels, Krishnamurthy & Weniger (2016) https://arxiv.org/abs/1506.05104
- Lee, Lisanti, Safdi, Slatyer & Xue (2016) https://arxiv.org/abs/1506.05124
- Gaggero (2015) https://arxiv.org/abs/1509.09050
- Bartels, Storm, Weniger & Calore (2018) https://arxiv.org/abs/1711.04778
- Kalapotharakos, Harding, Kazanas & Wadiasingh (2019) https://arxiv.org/abs/1904.01765
- Leane & Slatyer (2019) https://arxiv.org/abs/1904.08430
- Leane & Slatyer (2020) https://arxiv.org/abs/2002.12370
- Buschmann et al. (2020) https://arxiv.org/abs/2002.12373
- Ploeg, Gordon, Crocker & Macias (2020/2021) https://arxiv.org/abs/2008.10821
- Di Mauro (2021) https://arxiv.org/abs/2101.04694
- Collin, Rodd, Erjavec & Perez (2022) https://arxiv.org/abs/2104.04529
- Gautam et al. (2022) https://arxiv.org/abs/2106.00222
- List, Rodd & Lewis (2021) https://arxiv.org/abs/2107.09070
- Dinsmore & Slatyer (2022) https://arxiv.org/abs/2112.09699
- Cholis, Zhong, McDermott & Surdutovich (2022) https://arxiv.org/abs/2112.09706 & https://zenodo.org/record/6423495
- Smith et al. / Fermi-LAT 3PC (2023) https://arxiv.org/abs/2307.11132
- Manconi, Calore & Donato (2024) https://arxiv.org/abs/2402.04733
- Holst & Hooper (2025) https://arxiv.org/abs/2403.00978
- List, Park, Rodd, Schoen & Wolf (PRL 2026) https://arxiv.org/abs/2507.17804
- Manconi, Eckner, Calore & Donato (2025/2026) https://arxiv.org/abs/2511.03350
- Kalapotharakos, Wadiasingh, Harding, Kazanas & Skiathas (2026) https://arxiv.org/abs/2512.15065
- Hu, Cholis & Zhong (2026) https://arxiv.org/abs/2602.20252
- Wikipedia, Galactic Center GeV excess, https://en.wikipedia.org/wiki/Galactic_Center_GeV_excess
```
(Removes uninspected Round-0 citations `1202.4039`, `1701.02726`, `1704.03910`, misidentified `1710.10266`, `2307.12546`, `2508.06314`, and `2609.34155`.)
