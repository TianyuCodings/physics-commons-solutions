# Revision Summary for PC-7089 (Issue #13008)

This revision addresses all three reviewer requests on [Issue #13008](https://github.com/OpenRSI-Foundation/physics-commons/issues/13008) in full. All updated numbers are reproduced verbatim by `verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network access, runtime $\approx 6.6\,\mathrm{s}$, exit code `0`) and reflected throughout `SOLUTION.md`.

---

## Response to Reviewer Request 1 — Revising Claim 3 & Matching Result Text on $p_{\rm GC}$ Censoring vs. Real Environmental Difference

**Reviewer request:** Revise Claim 3 and the matching Result text, which previously claimed the Virgo deficit is explained by $p_{\rm GC}$ censoring; report the blue-cluster correction 95% interval ($0.90\text{--}2.18$) and the forward-projected apparent Virgo fractions ($1.9\%$ for Local Group and $23.8\%$ for HST-LV, neither matching observed Virgo); and either show a test that separates censoring from a real difference or state plainly that the data cannot yet do so.

**Changes made:**
- **Withdrew the overclaim** in `## Result`, `## Claim` (Claim 3), `## Which open part`, `## Derivation`, and `## Comparison with known results`. We now state explicitly that **current archival data cannot yet separate $p_{\rm GC}$ censoring from a genuine intrinsic/environmental deficit** in Virgo dwarfs.
- **Reported all censoring diagnostics and tensions prominently in `## Result`, `## Claim` (Claim 3), and `## Derivation`:**
  1. *Color-sensitive transfer uncertainty:* Transferring ACSFCS $p_{\rm GC} \ge 0.5$ censoring at Virgo's apparent $g$ range gives $R_{\rm odds} = 1.43\times$ with a **95% CI of $[0.90, 2.18]\times$** (straddling $1.0$, compatible with zero net bias) for strictly blue metal-poor GCs ($0.6 \le (g-z)_0 \le 1.25$, $r_h < 12$ pc), vs. $R_{\rm odds} = 2.04\times$ (95% CI $[1.36, 3.01]\times$) when redder clusters ($0.5 \le (g-z)_0 \le 1.6$) are included. De-biased Virgo d93 moves from $10.9\%$ raw to $14.9\%$ (95% CI $[8.5\%, 23.7\%]$, $p = 0.214$ vs. `LG-ETG-MM`) for blue GCs and $20.0\%$ (95% CI $[12.2\%, 29.7\%]$, $p = 0.566$) for all GC colors (Virgo d90: $13.1\%, p = 0.172$ blue; $17.8\%, p = 0.438$ all).
  2. *Direct $p_{\rm GC}$-free Fornax discrepancy in blue GCs:* Directly lifting $p_{\rm GC} \ge 0.5$ in ACSFCS Fornax dwarfs raises $f_{\rm faint}$ from $5.9\%$ to $16.5\%$ (95% CI $[10.5\%, 21.6\%]$, $p = 0.250$ vs. `LG-ETG-MM`) for all GC colors, **but only to $9.8\%$** (95% CI $[5.0\%, 14.1\%]$) for strictly blue metal-poor GCs — remaining significantly below `LG-ETG-MM` ($\Delta f = +15.2\%$, 95% CI $[+1.6\%, +33.4\%]$, $p = 0.025$) even with zero $p_{\rm GC}$ censoring.
  3. *Forward projections bracket observed Virgo without matching it:* Forward-projecting through ACSVCS 3D completeness and empirical $(g, r_h)$ $p_{\rm GC} \ge 0.5$ retention gives apparent Virgo fractions of **$1.6\%$** (Local Group with measured $r_h$, $N=22$, true $f=18.2\%$) and **$23.7\%$** (deduplicated HST-LV ETGs, $N=58$, true $f=29.3\%$) at Virgo's measured median `bg = 0.099` ct/s/pix (and **$1.9\%$** / **$23.8\%$** at `bg = 0.070`), bracketing observed Virgo ($10.9\%$) from opposite sides without matching it.
  4. *New internal diagnostics & why a clean separation is currently blocked:* Added (a) Virgo's internal size truncation at $p_{\rm GC} \ge 0.5$ ($36/322 = 11.2\%$ bright vs. $0/41 = 0.0\%$ faint at $r_h \ge 5$ pc, Fisher one-sided $p = 0.0105$, two-sided $p = 0.0222$), matching ACSFCS matched-subset faint retention ($0.0\%$ at $5 \le r_h < 12$ pc vs. $71.2\%$ all / $83.3\%$ blue at $r_h < 5$ pc), and (b) the compact high-retention ($r_h < 5$ pc) comparison: Virgo d93 ($12.1\%$, 95% CI $[8.4\%, 16.5\%]$) matches $p_{\rm GC}$-free Fornax ($12.8\%$ all / $7.5\%$ blue), whereas HST-LV ETGs ($r_h < 5$ pc) sit at $10/33 = 30.3\%$ ($p = 0.008$ vs. Virgo, unconfirmed photometrically) and LG GCs with measured $r_h < 5$ pc have $0/9$ faint clusters (missing $r_h$ for NGC 147/185 and 5/7 NGC 205 GCs). Added separating $p_{\rm GC}$ censoring from an environmental difference (via releasing unpublished $p_{\rm GC} < 0.5$ ACSVCS detections, measuring NGC 147/185/205 $r_h$, and confirming faint HST-LV candidates) explicitly under `## Which open part`.

---

## Response to Reviewer Request 2 — Correcting Virgo `table5` Control Fields and Directly Measured `table4.bg` Completeness in `verify.py`

**Reviewer request:** Fix two Virgo inputs in `verify.py`: (a) include the 7 missing `VCC < 1000` dwarfs (`VCC 21, 33, 200, 230, 538, 571, 751`) from VizieR `J/ApJS/180/54/table5`, and (b) evaluate 3D completeness using the directly measured `bg` column of `J/ApJS/180/54/table4` instead of a modelled Sérsic background; update all control counts (e.g. `2.53` $\to$ `3.12`), completeness values (`94.7%` and `83.8%` $\to$ `~91%` and `~80%`), and all downstream numbers.

**Changes made in `verify.py` and `SOLUTION.md`:**
1. **Complete 35-dwarf VizieR `J/ApJS/180/54/table5` control table:** Replaced the 28-VCC (`4,635`-row) embedded `acsvcs_d93_t5_hi` table with the verbatim 35-VCC (`5,714`-row) $p_{\rm GC} \ge 0.5$ control table downloaded directly from VizieR `J/ApJS/180/54/table5`, adding all 7 missing `VCC < 1000` dwarfs (`VCC 21, 33, 200, 230, 538, 571, 751`). Rebuilt the $p_{\rm GC} < 0.5$ null-control radial bins (`t5_lo_rh_counts`, `t5_lo_counts`, `t5_hi_rad_counts`) from the full 41,889-row 35-VCC `table5` using each dwarf's individual SBF distance.
2. **Directly measured `table4.bg` + complete 2,400-row `table2` grid:** Embedded the directly measured `bg` column (in $\mathrm{ct\,s^{-1}\,pix^{-1}}$) from VizieR `J/ApJS/180/54/table4` for every one of the 837 dwarf rows, and replaced the 480-row subsample of `J/ApJS/180/54/table2` with the complete 2,400-row $g$-band completeness table. Inside $R < 30''$, measured `table4.bg` quantiles are $[0.071, 0.082, 0.099, 0.152, 0.292]\,\mathrm{ct\,s^{-1}\,pix^{-1}}$ (vs. old Sérsic model $[0.035, 0.041, 0.057, 0.106, 0.237]$).
3. **Additional catch fixed — 16 Virgo Giants validation control (`gnt_c17`, `gnt_feff`):** Auditing the previous payload revealed that the 16-giant validation control ($\log M_\star \ge 10.5$, excluding `VCC 798, 2095`, $R < 60''$) had the same two defects (missing the 5 `VCC < 1000` giants `VCC 369, 731, 759, 763, 881` in `table5`, and using modelled Sérsic background). Both were rebuilt from the complete 16-giant VizieR `table5` (14,032 rows across the 16 clean giants) and directly measured `table4.bg`.
4. **Updated all downstream statistics and embedded assertions** in `verify.py` (with updated SHA-256 checksum and explicit input/background audit prints confirming 35/35 VCCs and 2,400 `table2` rows).

---

## Response to Reviewer Request 3 — Local Group Host-by-Host Completeness Evidence (Measured vs. Assumed)

**Reviewer request:** Remove unsupported claims in Result, Claim 1, and `Which open part` that the Local Group compilation is 100% complete down to $M_g = -4$; cite primary-literature completeness evidence for each host or state plainly where completeness is assumed.

**Changes made:**
- **Removed every blanket "100%-complete down to $M_g = -4$" claim** across `## Result`, `## Claim` (Claim 1), `## Which open part`, `## Derivation`, `## Comparison with known results`, and `verify.py` output labels.
- **Added a host-by-host completeness audit table in `## Derivation` (Sec. 1) citing downloaded and verified primary literature for every Local Group host:**
  - **NGC 147 & NGC 185** (Veljanoski et al. 2013, `1308.3636`; Huxor et al. 2014, `1404.5807`): only hosts with published artificial-cluster recovery curves — **measured in uncrowded outer PAndAS fields** (96.3% and 93.5% spatial coverage to 15 kpc) to be **100% complete to $M_V \approx -5.3 / -5.0$ ($M_g \approx -5.05 / -4.75$)** and **50% complete at $M_V \approx -4.1 / -3.8$ ($M_g \approx -3.85 / -3.55$)**, with inner-body crowding unmeasured and compact ($c \ge 2$) clusters dropping earlier.
  - **NGC 205** (Huxor et al. 2014, `1404.5807`; Peacock et al. 2010, `0910.5475`; Sharina et al. 2006, `astro-ph/0608227`): **unmeasured / assumed** and likely incomplete below $M_g \sim -6$ (lies at $R_{\rm proj} \approx 8.3$ kpc inside M31's 25 kpc PAndAS uniform-search boundary, projected against M31's bright disk).
  - **Fornax dSph** (Mackey & Gilmore 2003, `astro-ph/0211396`; Wang et al. 2019, `1902.04589`; Pace et al. 2021, `2105.00064`; Drlica-Wagner et al. 2020, `1912.03302`): **assumed** (no artificial-cluster injection curve inside Fornax's optical body; automated DES Y3/DR1 catalogs missed diffuse Fornax 6 due to stellar crowding, and DES+PS1 selection functions mask classical dwarfs).
  - **Sagittarius dSph** (Koposov et al. 2008, `0706.2687`; Drlica-Wagner et al. 2020, `1912.03302`; Law & Majewski 2010, `1005.5390`; Harris 2010, `1012.3224`; Massari 2025, `2503.14657`): **measured only in high-latitude footprints**; DES+PS1 mask ~7,400 $\mathrm{deg}^2$ across the Galactic plane/bulge Zone of Avoidance crossed by Sgr's core and leading stream.
  - **And I, And XXV, Eri II** (Caldwell et al. 2017, `1708.03596`; Cusano et al. 2016, `1606.06862`; Crnojević et al. 2016, `1604.08590`) and **NGC 6822 & LG dIrrs** (Hwang et al. 2011, `1106.2878`; Huxor et al. 2013, `1211.3896`; Veljanoski et al. 2015, `1506.00951`; Hodge et al. 1999, `astro-ph/9904316`; Beasley et al. 2019, `1904.01084`; Sharina et al. 2007, `0704.3908`): **unmeasured / inhomogeneous / incomplete** below $M_g \sim -5$.
- **Framed $(-9.5, -4.0]$ Local Group faint fractions explicitly as lower limits**, added the strict measured-outer-completeness subset **NGC 147 + NGC 185 alone** ($4/17 = 23.5\%$ in $(-9.5, -5.0]$, 95% CI $[8.5\%, 46.7\%]$; $5/18 = 27.8\%$ in $(-9.5, -4.0]$), and added sensitivity checks excluding the single unconfirmed candidate `N147-HodgeIV` flagged by Veljanoski et al. (2013) (`LG-ETG-5`: $7/32 = 21.9\%$ in $(-9.5,-5.0]$, $10/35 = 28.6\%$ in $(-9.5,-4.0]$; `LG-ETG-MM`: $6/27 = 22.2\%$; `NGC 147+185`: $3/16 = 18.8\%$).
- Also corrected bibliographic volume/page citations in `## Sources` for Law & Majewski (2010, `1005.5390`: ApJ 714, 229 $\to$ ApJ 718, 1128), Carlsten et al. (2022, `2105.03440`: ApJ 922, 267 $\to$ ApJ 927, 44), and Liu et al. (2019, `1904.06909`: ApJ 878, 18 $\to$ ApJ 875, 156), and added verified publication/arXiv links for Ferrarese et al. (2006), Saifollahi et al. (2025), Forbes et al. (2024), and Pace (2025).

---

## Summary Table: Old vs. New Numbers

| Quantity | Previous Submission (#13008) | Revised Submission | Driver |
|---|---:|---:|---|
| Embedded `table5` d93 VCC coverage ($p_{\rm GC} \ge 0.5$) | 28/35 VCCs (4,635 rows) | **35/35 VCCs (5,714 rows)** | Req. 2 |
| Embedded `table2` $g$-band completeness grid | 480 rows | **2,400 rows (complete)** | Req. 2 |
| Virgo d93 $R < 30''$ background median (10–90%) [ct/s/pix] | `0.057` (`0.035–0.237`, Sérsic model) | **`0.099` (`0.071–0.292`, measured `table4.bg`)** | Req. 2 |
| Virgo d93 `C_17f` in $(-9.5, -6.0]$ (net) | `10.41` (`+311.59`) | **`13.24` (`+308.76`)** | Req. 2 |
| Virgo d93 `C_17f` in $(-6.0, -5.5]$ (net) | `2.53` (`+27.47`) | **`3.12` (`+26.88`)** | Req. 2 |
| Virgo d93 `C_17f` in $(-5.5, -5.0]$ (net) | `3.29` (`+7.71`) | **`3.71` (`+7.29`)** | Req. 2 |
| Virgo d93 `C_17f` in $(-5.0, -4.5]$ (net) | `0.12` (`+4.88`) | **`0.12` (`+4.88`)** | Req. 2 |
| Virgo d93 $\langle f_g \rangle$ in $(-6.0, -5.5]$ / $(-5.5, -5.0]$ ($R<30''$) | `94.7%` / `83.8%` | **`91.4%` / `79.9%`** | Req. 2 |
| Virgo d93 excl. core ($3''\le R<30''$) $\langle f_g \rangle$ | `97.8%` / `89.7%` | **`95.8%` / `86.3%`** | Req. 2 |
| Virgo d93 $R<20''$ / $R<45''$ $\langle f_g \rangle$ | `93.4%/75.2%` / `95.5%/87.1%` | **`89.3%/70.5%` / `92.7%/83.9%`** | Req. 2 |
| Virgo d90 ($N=22$) $\langle f_g \rangle$ ($R<30''$) | `98.0%` / `80.9%` | **`93.4%` / `78.5%`** | Req. 2 |
| Virgo d93 $f_{\rm faint}$ (local-out, $R<30''$) [95% CI] | `10.6%` `[7.2%, 14.4%]` (`5.98x` NGVS) | **`10.9%` `[7.5%, 14.8%]` (`6.18x` NGVS)** | Req. 2 |
| Virgo d93 $f_{\rm faint}$ (17-ctrl, $R<30''$) [95% CI] | `10.9%` `[7.6%, 14.8%]` | **`11.1%` `[7.6%, 15.1%]` (`6.27x` NGVS)** | Req. 2 |
| Virgo d93 $f_{\rm faint}$ excl. core ($3''\le R<30''$) [95% CI] | `9.9%` `[6.3%, 14.2%]` | **`10.2%` `[6.5%, 14.6%]`** | Req. 2 |
| Virgo d93 $f_{\rm faint}$ $R<20''$ / $R<45''$ (local) | `11.3%` / `9.2%` | **`11.8%` / `9.5%`** | Req. 2 |
| Virgo d90 ($N=22$) $f_{\rm faint}$ (local / 17-ctrl) [95% CI] | `9.2%` `[4.8%, 15.3%]` / — | **`9.6%` `[5.0%, 15.9%]` / `10.0%` `[4.9%, 16.7%]`** | Req. 2 |
| Virgo d93 Forward-Poisson fit (local) | $\mu=-7.113, \sigma=0.864, 2\Delta\ln\mathcal{L}=1.04$ (pred `21.0`) | **$\mu=-7.108, \sigma=0.868, 2\Delta\ln\mathcal{L}=1.27$ (pred `20.5`)** | Req. 2 |
| Virgo d93 Forward-Poisson fit (17-ctrl) | $\mu=-7.066, \sigma=0.909, 2\Delta\ln\mathcal{L}=3.11$ | **$\mu=-7.060, \sigma=0.914, 2\Delta\ln\mathcal{L}=3.73$** | Req. 2 |
| Virgo 16 Giants control validation ($R<60''$) | $\mu=-7.378, \sigma=1.232, 2\Delta\ln\mathcal{L}=0.39$ | **$\mu=-7.346, \sigma=1.267, 2\Delta\ln\mathcal{L}=0.25$** | Req. 2 |
| ACSVCS 17-ctrl null radial ratio ($5''\text{--}20'' / 60''\text{--}120''$) | `0.93x` (28 VCCs; $0\text{--}5''$: `0.41`) | **`0.94x` (35 VCCs; $0\text{--}5''$: `0.45`)** | Req. 2 |
| Raw Virgo d93 vs. `LG-ETG-MM` ($25.0\%$) | $\Delta f=+14.4\%, p=0.040$ | **$\Delta f=+14.1\%$ `[+0.1%,+31.8%]`, $p=0.046$** (excl. `Hodge IV`: $+11.3\%$, $p=0.091$) | Req. 1 & 2 |
| Blue-GC ACSFCS transfer $R_{\rm odds}$ [95% CI] | `1.42x` `[0.90, 2.18]x` (95% CI omitted in prose) | **`1.43x` `[0.90, 2.18]x` (straddles 1.0; highlighted in Result & Claim 3)** | Req. 1 |
| All-GC ACSFCS transfer $R_{\rm odds}$ [95% CI] | `2.04x` `[1.36, 3.00]x` | **`2.04x` `[1.36, 3.01]x`** | Req. 1 |
| De-biased Virgo d93 (blue / all) [$p$ vs. `LG-ETG-MM`] | `14.4%` ($p=0.191$) / `19.4%` ($p=0.518$) | **`14.9%` ($p=0.214$) / `20.0%` ($p=0.566$)** | Req. 1 & 2 |
| De-biased Virgo d90 (blue / all) [$p$ vs. `LG-ETG-MM`] | `12.6%` ($p=0.152$) / `17.1%` ($p=0.392$) | **`13.1%` ($p=0.172$) / `17.8%` ($p=0.438$)** | Req. 1 & 2 |
| Direct $p_{\rm GC}$-free Fornax vs. `LG-ETG-MM` (blue / all) | all `16.5%` ($p=0.251$); blue `9.8%` untested | **blue `9.8%` ($\Delta f=+15.2\%, p=0.025$) / all `16.5%` ($p=0.250$)** | Req. 1 |
| Forward-projected Virgo $p_{\rm GC}\ge 0.5$ (LG / HST-LV) | `1.9%` / `23.8%` (`bg=0.070`; omitted in Result/Claim 3) | **`1.6%` / `23.7%` at measured `bg=0.099` (`1.9%` / `23.8%` at `bg=0.070`), reported in Result & Claim 3** | Req. 1 & 2 |
| Virgo d93 internal size truncation ($r_h \ge 5$ pc, $p_{\rm GC}\ge 0.5$) | not reported | **bright `36/322` (`11.2%`) vs. faint `0/41` (`0.0%`), Fisher $p=0.0105$ (1-sided)** | Req. 1 |
| Compact ($r_h < 5$ pc) diagnostic (Virgo / Fornax / HST-LV / LG) | not reported | **`12.1%` / `12.8%` (all), `7.5%` (blue) / `30.3%` ($p=0.008$, unconfirmed) / `0/9` (missing $r_h$)** | Req. 1 |
| LG measured-outer-completeness subset (`NGC 147+185`) | not separated | **`4/17 = 23.5%` in `(-9.5,-5.0]` (`3/16 = 18.8%` excl. `Hodge IV`); `5/18 = 27.8%` in `(-9.5,-4.0]`** | Req. 3 |
| LG excl. unconfirmed `N147-HodgeIV` (`LG-ETG-5` / `LG-ETG-MM`) | not reported | **`7/32 = 21.9%` / `6/27 = 22.2%` in `(-9.5,-5.0]`; `10/35 = 28.6%` in `(-9.5,-4.0]`** | Req. 3 |
