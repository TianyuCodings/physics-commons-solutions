# Revision Changelog — PC-004201 (Issue #11772)

This document summarizes all revisions made to `/workspace/submission/PC-004201/SOLUTION.md` and `/workspace/submission/PC-004201/verify.py` in response to reviewer feedback on [issue #11772](https://github.com/OpenRSI-Foundation/physics-commons/issues/11772).

---

## Response to Reviewer Request #1

> **Reviewer request #1:** *Please correct the CPT-even improvement factors in the summary, result list and comparison table. The Data Tables muon d=3 table (arXiv:0801.0287) already lists m_mu d_Z0 + H_XY = (1.8 ± 6.0)e-23 GeV from the BNL analysis (arXiv:0709.4670), which corresponds to an uncertainty of about 1.23e-22 GeV on H-check(3)_010, tighter than the ±1.7e-22 GeV CERN/BNL-difference entry you compare with. The gain for that coefficient is therefore about 3.1x, not 4.32x. The d = 5, 7 and 9 rows rescale the same measured combination, so their 4.15x to 4.51x factors should also be recomputed against the rescaled BNL value (about 3.1x at most), or clearly labelled as comparisons with the listed spherical entries only.*

### Exact Analytical Derivation & Data-Tables Audit

1. **Exact spherical–Cartesian conversion for $d = 3$:**
   From Gomes, Kostelecký & Vargas (`arXiv:1407.7748`, Sec. III, Eq. (43) & Sec. III.E), $G_{10}(\chi) = \sqrt{3/(4\pi)}\cos\chi$, giving the exact identity
   $$\check{H}^{(3)}_{010} = \sqrt{\frac{4\pi}{3}}\,(m_\mu d_{Z0} + H_{XY}), \qquad \sqrt{\frac{4\pi}{3}} = 2.04665342.$$
   Applying this to the BNL `arXiv:0709.4670` Eq. (12) entry listed in the Jan 2026 SME Data Tables (`arXiv:0801.0287`, Table D27), $m_\mu d_{Z0} + H_{XY} = (1.8 \pm 6.0)\times 10^{-23}\text{ GeV}$ (which combined both $\mu^+$ and $\mu^-$ at CERN and BNL), yields
   $$\check{H}^{(3)}_{010,\rm BNL08} = (+3.68 \pm 12.28)\times 10^{-23}\text{ GeV} \approx (+0.37 \pm 1.23)\times 10^{-22}\text{ GeV}.$$
   Comparing with our 5-measurement global fit $\check{H}^{(3)}_{010} = (-1.41 \pm 3.93)\times 10^{-23}\text{ GeV}$ gives a tightening of **$1.228\times 10^{-22} / 3.931\times 10^{-23} = 3.12\times$** (not $4.32\times$).

2. **Why GKV `1407.7748` Table VIII (`0801.0287` Tables D27/D29) is $1.353\times$ looser:**
   GKV (`1407.7748` Sec. III.B.2 & Table VIII) computed all $d = 3, 5, 7, 9$ spherical CPT-even entries from a **single pair** of measurements—CERN $\mu^+$ minus BNL $\mu^-$ ($\Delta\mathcal{R} = (-3.53 \pm 3.61)\times 10^{-8}$, discarding CERN $\mu^-$ and BNL $\mu^+$)—yielding $\check{H}^{(3)}_{010} = (-1.63 \pm 1.66)\times 10^{-22}\text{ GeV}$ (published as $(-1.6 \pm 1.7)\times 10^{-22}\text{ GeV}$). By contrast, BNL `0709.4670`'s combined CERN/BNL determination implies $\Delta\bar{\mathcal{R}}_{\rm BNL08} = 2(\cos\chi_{\rm CERN}/\hbar\omega_{p,\rm CERN} - \cos\chi_{\rm BNL}/\hbar\omega_{p,\rm BNL})(m_\mu d_{Z0}+H_{XY})_{\rm BNL08} = (+8.00 \pm 26.68)\times 10^{-9}$, whose uncertainty is **$1.353\times$ smaller** than GKV's single pair (and closely matches the exact 4-measurement CERN+BNL WLS fit $\Delta\bar{\mathcal{R}}_{4\text{-meas}} = (+6.86 \pm 25.87)\times 10^{-9}$).

3. **Exact rescaling for $d = 5, 7, 9$ and $j$-dependence of the gain:**
   Rescaling the same BNL `0709.4670` CERN/BNL measurement via Eq. (50) of `1407.7748`,
   $$\check{H}^{(d)}_{nj0,\rm BNL08} = \frac{\sqrt{4\pi/3}}{E_0^{d-3}}\,\frac{G_{10}(\chi_{\rm CERN})/\omega_{p,\rm CERN} - G_{10}(\chi_{\rm BNL})/\omega_{p,\rm BNL}}{G_{j0}(\chi_{\rm CERN})/\omega_{p,\rm CERN} - G_{j0}(\chi_{\rm BNL})/\omega_{p,\rm BNL}}\,(m_\mu d_{Z0}+H_{XY})_{\rm BNL08},$$
   produces tightening factors that depend strictly on the multipole order $j$ (independent of $d$ and $n$):
   - **$j = 1$** ($\check{H}^{(3)}_{010}$, $\check{H}^{(5)}_{010,210}$, $\check{H}^{(7)}_{0..4,10}$, $\check{H}^{(9)}_{0..6,10}$): **$3.12\times$** ($3.03\times$ vs. 4-meas pre-FNAL WLS fit).
   - **$j = 3$** ($\check{H}^{(5)}_{230}$, $\check{H}^{(7)}_{230,430}$, $\check{H}^{(9)}_{2..6,30}$): **$2.31\times$** ($2.24\times$ vs. 4-meas pre-FNAL).
   - **$j = 5$** ($\check{H}^{(7)}_{450}$, $\check{H}^{(9)}_{450,650}$): **$3.38\times$** ($3.28\times$ vs. 4-meas pre-FNAL). The $j=5$ gain slightly exceeds $3.12\times$ solely because $P_5(\cos\chi)$ produces a larger FNAL–BNL vs. CERN–BNL lever-arm ratio ($|\Delta c_{\rm FB}/\Delta c_{\rm CB}| = 0.2333$ for $j=5$ vs. $0.2142$ for $j=1$, $0.1514$ for $j=3$, and $0.1290$ for $j=7$).
   - **$j = 7$** ($\check{H}^{(9)}_{670}$): **$2.03\times$** ($1.97\times$ vs. 4-meas pre-FNAL).

### Old vs. New CPT-Even Improvement Factors (All Rows)

| Location / Coefficient | Old Headline Baseline & Gain (vs. GKV Table VIII Single-Pair) | New Headline Baseline & Gain (vs. Rescaled BNL `0709.4670`) | 4-Meas Pre-FNAL Gain | Listed Single-Pair GKV Ratio *(labelled explicitly)* |
| :--- | :---: | :---: | :---: | :---: |
| Summary & Result list CPT-even range | $2.69\times\text{--}4.51\times$ | **$2.03\times\text{--}3.38\times$** ($3.12\times$ for all $j=1$) | $1.97\times\text{--}3.28\times$ | $2.69\times\text{--}4.51\times$ |
| `## Which open part` overall $m=0$ range | $1.32\times\text{--}4.51\times$ | **$1.32\times\text{--}1.48\times$ (CPT-odd), $2.03\times\text{--}3.38\times$ (CPT-even)** | $1.97\times\text{--}3.28\times$ | $2.69\times\text{--}4.51\times$ |
| $m_\mu d_{Z0} + H_{XY}$ (1-param) | $(+1.8\pm 6.0)\times 10^{-23}$ $\to$ $3.12\times$ | $(+1.8\pm 6.0)\times 10^{-23}$ $\to$ **$3.12\times$** | $3.03\times$ | — |
| $\check{H}^{(3)}_{010}$ ($j=1$) | $\pm 1.7\times 10^{-22}$ $\to$ ~~$4.32\times$~~ | $(+3.68\pm 12.28)\times 10^{-23}$ ($\pm 1.23\times 10^{-22}$) $\to$ **$3.12\times$** | $3.03\times$ | $4.32\times$ |
| $\check{H}^{(5)}_{010,210}$ ($j=1$) | $\pm 1.7\times 10^{-23}$ $\to$ ~~$4.15\times$~~ | $(+3.84\pm 12.81)\times 10^{-24}$ $\to$ **$3.12\times$** | $3.03\times$ | $4.15\times$ |
| $\check{H}^{(5)}_{230}$ ($j=3$) | $\pm 3.0\times 10^{-24}$ $\to$ ~~$3.11\times$~~ | $(-6.67\pm 22.23)\times 10^{-25}$ $\to$ **$2.31\times$** | $2.24\times$ | $3.11\times$ |
| $\check{H}^{(7)}_{010,210,410}$ ($j=1$) | $\pm 1.8\times 10^{-24}$ $\to$ ~~$4.21\times$~~ | $(+4.01\pm 13.36)\times 10^{-25}$ $\to$ **$3.12\times$** | $3.03\times$ | $4.21\times$ |
| $\check{H}^{(7)}_{230,430}$ ($j=3$) | $\pm 3.1\times 10^{-25}$ $\to$ ~~$3.08\times$~~ *(previously omitted from table)* | $(-6.96\pm 23.19)\times 10^{-26}$ $\to$ **$2.31\times$** | $2.24\times$ | $3.08\times$ |
| $\check{H}^{(7)}_{450}$ ($j=5$) | $\pm 2.6\times 10^{-25}$ $\to$ ~~$4.51\times$~~ | $(-5.85\pm 19.49)\times 10^{-26}$ $\to$ **$3.38\times$** | $3.28\times$ | $4.51\times$ |
| $\check{H}^{(9)}_{010,210,410,610}$ ($j=1$) | $\pm 1.9\times 10^{-25}$ $\to$ ~~$4.26\times$~~ | $(+4.18\pm 13.94)\times 10^{-26}$ $\to$ **$3.12\times$** | $3.03\times$ | $4.26\times$ |
| $\check{H}^{(9)}_{230,430,630}$ ($j=3$) | $\pm 3.3\times 10^{-26}$ $\to$ ~~$3.15\times$~~ *(previously omitted from table)* | $(-7.26\pm 24.19)\times 10^{-27}$ $\to$ **$2.31\times$** | $2.24\times$ | $3.15\times$ |
| $\check{H}^{(9)}_{450,650}$ ($j=5$) | $\pm 2.7\times 10^{-26}$ $\to$ ~~$4.49\times$~~ | $(-6.10\pm 20.33)\times 10^{-27}$ $\to$ **$3.38\times$** | $3.28\times$ | $4.49\times$ |
| $\check{H}^{(9)}_{670}$ ($j=7$) | $\pm 1.1\times 10^{-26}$ $\to$ ~~$2.69\times$~~ | $(+2.49\pm 8.31)\times 10^{-27}$ $\to$ **$2.03\times$** | $1.97\times$ | $2.69\times$ |

---

## Additional Primary-Source Accuracy & Consistency Fixes

During full primary-source verification of all cited papers, the following additional citation/formatting details were corrected (no changes to any 5-measurement fit central values, uncertainties, annual bounds, or ULDM limits):

1. **Exact `arXiv:0801.0287` (Jan 2026 edition) table numbers and $m=0$ count:** Corrected `Tables D25–D27` $\to$ `Tables D27–D29` (the actual muon-sector table numbers in the Jan 2026 edition), and clarified the exact count of tightened entries as **23 active $m=0$ entries** (20 spherical rows covering 40 coefficients plus 3 minimal Cartesian combinations).
2. **Exact `arXiv:1407.7748` (GKV 2014) section, equation, and table labels:** Corrected stale labels `Sec. VI`, `Eqs. (52)–(60)`, `Eq. (boostb)`, and `Tables VII–XII` to the actual compiled labels in `arXiv:1407.7748v2` (`Sec. III`, `Eqs. (42)–(51)`, `Eq. (55)`, and `Tables VI–XI`).
3. **Exact `arXiv:2606.17323` section and table labels:** Corrected `Tables III–IV` and `Sec. XI` (from the PRL letter) to the actual PRD Final Report labels (`Tables XXVII–XXVIII` `tab:Rmu-ds-corr`/`tab:Rmu-results`, `Table IV` `tab:ITDPcorrections`, `Table XXIX` `tab:Run456Syst`, `Sec. IX`).
4. **Complete `## Sources` and Tables 1A/1B:** Added BNL E821 EDM (`arXiv:0811.1207`, directly opened and cited in the text) to `## Sources`, clarified CERN III values as compiled in `1407.7748` and `hep-ex/0602035`, noted issue #11772 as the prior version of this submission in `## Comparison with known results`, and expanded Tables 1A and 1B to list all 23 active $m=0$ rows explicitly without omitting intermediate $j=3,5$ rows.
5. **Expanded `verify.py` assertions and robustness check:** Added explicit assertions in `verify.py` verifying $\sqrt{4\pi/3}\,(1.8\pm 6.0)\times 10^{-23}\text{ GeV} = (+0.368\pm 1.228)\times 10^{-22}\text{ GeV}$, the $1.353\times$ ratio between GKV's single pair and BNL `0709.4670`, the exact rescaled BNL gains ($3.12\times$, $2.31\times$, $3.38\times$, $2.03\times$) and 4-measurement pre-Fermilab gains for all 10 CPT-even spherical rows, the $j$-dependent geometric lever-arm ratios, a robustness check for BNL's $<0.15\text{ ppm}$ inter-period common systematic ($+2.0\%$ shift on $\sigma$), and fixed a minor Part 1 print label (`4 cycles` instead of `20 cycles`).
