# Summary of Revisions for PC-000064 (GitHub Issue #11474)

All three reviewer requests and the automatic arXiv title-check note on issue #11474 have been addressed thoroughly across `SOLUTION.md` and `verify.py`. Below is an itemized record of every change with exact before/after numbers verified by `verify.py`.

---

## Reviewer Request 1: Conditional Two-Star Lower Bounds, Unified Part A/B $f_{M_{\mathrm{Ch}}}$ Range, and Hypervelocity He-Star Completeness

### 1a. Conditional presentation of two-star double-degenerate lower bounds & removal of "prior-free" and "single largest channel"
- **Before:** Presented the 6-channel LP lower bounds on $f_{\mathrm{DD,sub,2star}}$ (`52.2%`, `34.0%`, `24.0%`) as "prior-free" and claimed two-star double-detonations were the "single largest channel," relying implicitly on assumed ceilings $f_{M_{\mathrm{Ch}}}^{\max} \in \{0.35, 0.40, 0.50\}$.
- **After:**
  - **Completely removed** "prior-free" and "single largest channel" everywhere in `SOLUTION.md`.
  - Presented all LP lower bounds on $f_{\mathrm{DD,sub,2star}}$ strictly via the exact conditional identity $f_{\mathrm{DD,sub,2star}}^{\min}(f_{M_{\mathrm{Ch}}}^{\max}, C_{\mathrm{det}}, R_{\mathrm{Ia,MW}}) = \max\!\left(1.57\%,\; 1 - f_{M_{\mathrm{Ch}}}^{\max} - f_{\mathrm{SD,He,sub}}^{\max}(C_{\mathrm{det}}, R_{\mathrm{Ia,MW}}) - f_{\mathrm{DD,sub,surv}}^{\max}(R_{\mathrm{Ia,MW}})\right)$, tabulated across the full 2D grid $f_{M_{\mathrm{Ch}}}^{\max} \in \{0.35, 0.40, 0.50, 0.60, 0.70, 0.80\}$ and $C_{\mathrm{det}} \in \{1.00, 0.30, 0.10, 0.05, 0.02, 0.01\}$ at both $R_{\mathrm{Ia,MW}} = 5.0\times 10^{-3}$ and $2.8\times 10^{-3}\,\mathrm{yr}^{-1}$ (`verify.py` `[B.3a]`).
  - Explicitly confirmed and reported the reviewer's check: raising $f_{M_{\mathrm{Ch}}}^{\max}$ to **`0.60`** alone lowers the nominal ($C_{\mathrm{det}}=1.0, R_{\mathrm{Ia}}=5\times 10^{-3}$) floor from `52.2%` to **`27.2%`** (and `17.4%` at $R_{\mathrm{Ia}}=2.8\times 10^{-3}$, `13.3%` at $C_{\mathrm{det}}=0.10$, collapsing to the `1.57%` Munday et al. 2025 raw floor by $f_{M_{\mathrm{Ch}}}^{\max} \ge 0.75$ or $C_{\mathrm{det}} \le 0.02$).
  - Clearly separated what *is* ceiling- and completeness-independent (`[B.3b]`): Tucker et al. (2020) $k=0/103$ ($f_{\mathrm{SD,H}} < 2.87\%$ 95% CL / $< 5.58\%$ $3\sigma$, corroborated by Gilfanov & Bogdán 2010 `2.25%`) forces non-H-rich-SD channels ($f_{\mathrm{SD,He,Ch}} + f_{\mathrm{DD/CD,Ch}}$) to supply **$\ge 80.9\%$ (95% CL) / $\ge 62.8\%$ ($3\sigma$)** of near-$M_{\mathrm{Ch}}$ SNe Ia for $f_{M_{\mathrm{Ch}}} \ge 0.15$, rising monotonically to **$\ge 95.2\%$ / $\ge 90.7\%$** at $f_{M_{\mathrm{Ch}}}=0.60$ and **$\ge 96.4\%$ / $\ge 93.0\%$** at $0.80$ (Bayesian medians `97.3%–99.4%` across all 5 verbatim models `B1`–`B5`).

### 1b. One consistent $f_{M_{\mathrm{Ch}}}$ range reconciled across Part A and Part B
- **Before:** Part A.3 reported Lodders09 near-$M_{\mathrm{Ch}}$ iron shares $w_{M_{\mathrm{Ch}}} \ge 0.92$ (up to `0.937`) and Section 2.2 reported $f_{M_{\mathrm{Ch}}}$ up to `0.81`, while the Part B LP restricted $f_{M_{\mathrm{Ch}}}^{\max}$ to `0.35–0.50` without reconciling the discrepancy.
- **After:**
  - Established **one unified strictly verbatim nucleosynthetic envelope $f_{M_{\mathrm{Ch}}} \in [0.10, 0.81]$** across both parts (`Perseus ICM`: `[0.10, 0.57]`; `Solar Asplund09`: `[0.12, 0.60]`; `Solar Lodders09`: `[0.28, 0.81]`) and expanded both the Part B LP map (`f_MCh^max` up to `0.80`) and full-systematic verbatim Bayesian posteriors (`B2`–`B4`, plus low/high brackets `B1`/`B5`) to span this entire range.
  - Quantitatively reconciled Part A.3's $w_{M_{\mathrm{Ch}}} \ge 0.912\text{--}0.937$ rows (`verify.py` `[A.3]` & `[A.3c]`):
    1. Converted iron-mass share $w_{M_{\mathrm{Ch}}}$ explicitly to event-number share $f_{M_{\mathrm{Ch}}}$ via Eq. (A2) (e.g., $w_{M_{\mathrm{Ch}}}=0.912 \leftrightarrow f_{M_{\mathrm{Ch}}}=0.887$, $w_{M_{\mathrm{Ch}}}=0.574 \leftrightarrow f_{M_{\mathrm{Ch}}}=0.503$).
    2. Demonstrated that Part A.3 omitted elemental Solar $\mathrm{Ni/Fe}$: every verbatim Lodders09 row with $w_{M_{\mathrm{Ch}}} \ge 0.91$ overproduces Solar $\mathrm{Ni/Fe}$ by $+21\text{--}34\%$ ($P_{\mathrm{Ni}} = 1.213\text{--}1.338$). Adding Solar $\mathrm{Ni/Fe} \in [0.80, 1.20]$ to Part A.3 renders **0/12 Lodders09 rows feasible**, while **10/12 Asplund09 rows remain feasible** at **`f_MCh in [0.039, 0.523]`**, aligning directly with Part B.1–B.2 (and matching the worse Lodders09 Solar $\chi^2 = 3.00\text{--}4.51$ vs. Asplund09 $\chi^2 = 1.31\text{--}2.10$).

### 1c. Justification and explicit parameterization of hypervelocity He-star completeness $C_{\mathrm{det}}$ (`arXiv:2112.07469`)
- **Before:** Assumed $C_{\mathrm{det}}=1.0$ (complete) in the nominal case and $C_{\mathrm{det}}=0.10$ in the conservative case without citing Neunteufel et al.'s (2022) completeness caveats.
- **After:**
  - Read `arXiv:2112.07469` in full and documented the three exact caveats behind §8's statement that the comparison *"cannot be called conclusive in the general sense"*: (i) only $\sim 10\%$ of $\sim 40{,}000$ Gaia hot-subdwarf candidates have spectroscopic classification (§4.1 — showing $C_{\mathrm{det}}=0.10$ is spectroscopic follow-up completeness alone, and $C_{\mathrm{det}}=1.0$ is an idealized upper-limit reference only); (ii) predicted runaways peak at $m_{\mathrm{bol}} \approx 20.5\text{--}21.5$ (§6.3, Fig. 15), fainter than US 708; (iii) the 3 candidates (US 708, J2050, LP 398-9 = D6-2, double-counted with Shen 2025's $D^6$ He-WD sample) are extreme RV/PM outliers (§8).
  - Parameterized $f_{\mathrm{SD,He,sub}}^{\max}(C_{\mathrm{det}}, R_{\mathrm{Ia,MW}})$ explicitly across $C_{\mathrm{det}} \in [0.01, 1.00]$ (`< 0.39%/0.46%` at `1.0`, `< 3.88%/4.62%` at `0.10`, `< 7.75%/9.23%` at `0.05`, `< 19.38%/23.08%` at `0.02`, `< 38.77%/46.15%` at `0.01`), cross-checked with Table A.1 BPS formation rates (`5.2%–20.7%`), and **marginalized log-uniformly over $\log_{10} C_{\mathrm{det}} \sim \mathcal{U}[-2, 0]$** in flagship verbatim Bayesian models `B3` ($f_{\mathrm{SD,He,sub}} = 8.7\%\;[0.6, 32.1]\%$, $f_{\mathrm{DD,sub,2star}} = 34.1\%\;[3.5, 75.9]\%$) and `B4` ($f_{\mathrm{SD,He,sub}} = 5.2\%\;[0.2, 29.9]\%$, $f_{\mathrm{DD,sub,2star}} = 43.8\%\;[2.9, 88.8]\%$).

---

## Reviewer Request 2: Extension of the $^{54}\mathrm{Cr}$–$^{55}\mathrm{Mn}$ Test to All Lower-Mass & Solar-$Z$ Sub-$M_{\mathrm{Ch}}$ Models

- **Before:** Tested only 4 sub-$M_{\mathrm{Ch}}$ models (`Sh18_M1.0_Z0.01`, `Gr21_M10_03_1`, `LN20_110_050_S_Z1`, `Pk22_TwoExpl`), omitting lower-mass ($M \le 0.9\,M_\odot$) and solar-$Z$ Shen models already present in `verify.py`.
- **After (`verify.py` `[A.2a]`–`[A.2c]`):**
  - Extended the $w_{\mathrm{mod}}=0$ test across **all 13 strictly verbatim $Z \ge 0.5\,Z_\odot$ sub-$M_{\mathrm{Ch}}$ models** (6 low-mass $M \le 0.9\,M_\odot$ + 7 normal-luminosity $M \ge 1.0\,M_\odot$).
  - **Reproduced the reviewer's exact counts** (`LN18_DDT_5e9_Z1`, Lodders09, $\delta=0.15$, 3 solar-$Z$ verbatim CCSN $\times$ $f_{\mathrm{Fe,Ia}}\in\{0.5, 0.6, 0.7\}$ = 9 cases):
    - **`Sh18_M0.9_Z0.02`**: passes **9/9** on 2 isotopes ($^{54}\mathrm{Cr}, ^{55}\mathrm{Mn}$).
    - **`Gr21_M09_05_1`**: passes **5/9** on 2 isotopes.
    - Also `Sh18_M0.85_Z0.02` (9/9), `Gr21_M08_05_1` (9/9), `Sh18_M0.85_Z0.01` (8/9), `Sh18_M0.9_Z0.01` (3/9), reducing overall 2-isotope infeasibility across all 13 models to **74/117 (63.2%)** on Lodders09 and **57/117 (48.7%)** on Asplund09 (while all 7 normal-luminosity $M \ge 1.0\,M_\odot$ models still fail **63/63 = 100.0%** on Lodders09 and **57/63 = 90.5%** on Asplund09).
  - **Restricted 2-isotope-only claims strictly to normal-luminosity ($M \ge 1.0\,M_\odot$) sub-$M_{\mathrm{Ch}}$ models**, AND analyzed the full 4-species Fe-peak closure (`+Cr/Fe <= 1+d`, `+Ni/Fe >= 1-d`): because incomplete Si-burning in $M \le 0.9\,M_\odot$ WDs drives $\mathrm{pf}_{\mathrm{Cr}}(\mathrm{Lod}) = 2.384\text{--}3.213$ and $\mathrm{pf}_{\mathrm{Ni}}(\mathrm{Lod}) = 0.083\text{--}0.577$, **54/54 (100.0%)** of low-mass models fail the 4-species test on both Lodders09 and Asplund09 at both $\delta=0.15$ and $\delta=0.25$ (total all-13-model 4-species infeasibility for `LN18_5e9`: **117/117 = 100.0%** Lod / **112/117 = 95.7%** Asp at $\delta=0.15$).
  - Added the **14-variable multi-mass convex-hull LP** (`[A.2c]`): even allowing an arbitrary mixture of *all 13* sub-$M_{\mathrm{Ch}}$ models simultaneously ($w_{\mathrm{mod}}=0$), `LN18_DDT_5e9_Z1` passes **9/9** on 2 isotopes, but **0/9** on Lodders09 and **3/9** on Asplund09 at $\delta=0.15$ once Solar $\mathrm{Cr/Fe}$ is enforced.

---

## Reviewer Request 3: Provenance Audit, Flagging All Assumed Inputs, and Verbatim-Only Counts & Ranges

- **Before:** Claimed that only verbatim published yield tables were used; silently mixed assumed/composite inputs (`Emp_NLTE_halo`, `B22_R6m7`, `B22_Z12`, `Pk22_TwoExpl`) into primary Part A and Part B counts/ranges; also truncated published yields to 8 decimals and omitted decayed Cr in `Pk22_TwoExpl`.
- **After:**
  - **Withdrew** the "only verbatim published yield tables" claim and audited every single entry in `verify.py` directly against the published TeX/data tables, restoring full published precision for all **47 Tier-1 verbatim models** (e.g., `K06_HN_Z0.02` $\mathrm{pf}_{54\mathrm{Cr}}$ `0.598/0.535` $\to$ `0.606/0.542`).
  - **Explicitly flagged all 4 Tier-2 assumed/composite models** in both `SOLUTION.md` (Provenance Table) and `verify.py` (`PROVENANCE AUDIT SUMMARY` printed at startup):
    - `Emp_NLTE_halo`: flagged assumed `Fe=0.07`, `54Cr=0.30`, `50Ti=0.30`, `58Fe=0.50`, `Cr=1.00`, and scale-invariance of `55Mn`/`Ni`.
    - `B22_R6m7` & `B22_Z12`: noted that `2209.04020` Table 1 yield columns are commented out in TeX; flagged `55Mn` stitched from `2401.08839` Table 1, `54Cr=25` taken from `Z14` (not `Z12`), `50Ti` lower bound `9.0`/`25.0`, assumed `58Fe=2.0/3.0`, `Cr=2.0`, `Ni=1.5`, and scale-invariance of `54Cr`.
    - `Pk22_TwoExpl`: flagged missing `54Cr`, `50Ti`, `58Fe` (assumed `0`), `Ni` approximated by `58Ni`, and fixed prior `Cr=0.0` bug to decayed `Cr = 9.0e-3 Msun` (`[Cr/Fe] = +0.16` Asp / `+0.11` Lod).
  - **Exact before/after shifts when all Tier-2 assumed inputs are excluded (`[A.2d]`, `[A.3b]`, `[B.2]`, `[B.4]`):**

| Metric | Before (with Tier-2 assumed models) | After (strictly Tier-1 verbatim only) |
|---|---|---|
| Part A.3 Lod09 $w_{\mathrm{mod}}^{\min}$ (`LN18_5e9`, $f_{\mathrm{Fe,Ia}}=0.60$, norm-lum) | `0.289` (`0.29`, `Emp_NLTE_halo+Gr21+B22_R6m7`; `0.269` w/ `Sh18_Z0.02`) | **`0.477`** (`[0.477, 0.861]`; `[0.493, 0.861]` w/o `Sh18_Z0.02`); `S13_N100H`: `[0.007, 0.487]` |
| Part A.2 $\delta=0.15$ same-sub-$M_{\mathrm{Ch}}$ infeasibility (Lod / Asp) | `232/240 (96.7%)` / `170/240 (70.8%)` (`180/180` / `147/180` 1D/2D) | **`72/72 (100.0%)` / `53/72 (73.6%)`** (`LN18_5e9`: `36/36` / `33/36`) |
| Part A.2 $\delta=0.15$ all-13-sub-$M_{\mathrm{Ch}}$ verbatim (2-iso / 4-sp, Lod) | *(not previously tested)* | **`140/234 (59.8%)` / `233/234 (99.6%)`** (`LN18_5e9`: `74/117` / `117/117`) |
| Part B.2 Solar $f_{M_{\mathrm{Ch}}}$ medians (Asp09 / Lod09) | Included `Emp_NLTE_halo` (`0.18–0.34` Asp / `0.31–0.45` Lod) | Strictly verbatim **`[0.12, 0.60]` Asp09 / `[0.28, 0.81]` Lod09** |
| Part B.4 Bayesian posteriors | Primary models mixed `Emp_NLTE_halo` | **All 5 primary models `B1`–`B5` 100% verbatim** (`B6` supplementary `Emp_NLTE_halo` separated) |
| Part C Local Group 1D & 2D tests | Already 100% verbatim | **100% verbatim** (full published yield precision restored) |

---

## Automatic arXiv Title-Check Note & Full Bibliography Audit

Every single arXiv ID in `## Sources` (all 39 opened and downloaded sources) was checked programmatically against the live arXiv API (`http://export.arxiv.org/api/query`), fixing **all 7 flagged titles** plus additional title/author mismatches caught during our full audit:

1. **`arXiv:2401.08839`**: Fixed title to *Type Ia supernovae from chemically segregated white dwarfs* **and** fixed authors to **E. Bravo, J. Isern, & L. Piersanti (2024)** (previously misattributed to Domínguez, Badenes, Straniero).
2. **`arXiv:2112.07469`**: Fixed title to *Properties and applications of a predicted population of runaway He-sdO/B stars ejected from single degenerate He-donor SNe* (Neunteufel et al. 2022).
3. **`arXiv:2106.11324`**: Fixed title to *Evidence for sub-Chandrasekhar Type Ia supernovae from the last major merger* (Sanders, Belokurov, & Man 2021).
4. **`arXiv:2109.13840`**: Fixed title to *Stable nickel production in Type Ia supernovae: A smoking gun for the progenitor mass?* (Blondin et al. 2022a) and split out the previously conflated StaNdaRT radiative-transfer reference as **`arXiv:2209.11671`** (*StaNdaRT: A repository of standardized test models and outputs for supernova radiative transfer*, Blondin et al. 2022b).
5. **`arXiv:1408.6601`**: Fixed title to *The ejected mass distribution of type Ia supernovae: A significant rate of non-Chandrasekhar-mass progenitors* (Scalzo, Ruiter, & Sim 2014).
6. **`arXiv:2611.41605`**: Fixed title to *A physical population model for Type Ia supernovae: implications for standardisation* (Sarin, Grayling, & Kelsey 2026).
7. **`arXiv:2604.22928`**: Fixed title to *Quantitative modelling of type Ia supernovae spectral time series III: Implications for type Ia supernovae standardisation in cosmology* (Magee 2026).
8. **Additional bibliography alignments:** Aligned every remaining arXiv title and author list verbatim with the live arXiv API (including `2209.04020`, `2102.06719`, `2103.14050`, `1710.04254`, `1901.10007`, `1805.09640`, `0909.0948`, `0901.1149`, `1006.4612`, `1609.02923`, `1806.00932`, `1903.05115`, `1906.09980`, `2001.01716`, `2101.12679`, `1111.4492`, `1309.2397`) and removed all unopened/unverified citations so every cited paper was downloaded and inspected directly.
