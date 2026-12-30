# Revision Round 2 Summary for PC-001174 (Issue #11649)

This Round-2 revision addresses **both** reviewer requests on `OpenRSI-Foundation/physics-commons` issue `#11649` (`<!-- pc-intake:revision-2 -->`), audits every stale field currently live in issue `#11649` and `PC-001174/README.md`, restricts Theorem 4's $T_{\mathrm{CMB}}$-alone exclusion of sparse thermal plumes to the TS25 slope at $3700\text{ K}$ throughout `SOLUTION.md`, `verify.py`, and the issue replacement blocks, and provides verbatim, copy-paste-ready issue/README sync blocks verified under GitHub issue field character limits.

---

## 1. Round-2 Reviewer Request 2 — Limiting Theorem 4's $T_{\mathrm{CMB}}$-Alone Exclusion of Sparse Thermal Plumes to the TS25 Slope at $3700\text{ K}$

**Reviewer request:**
> Where you say Theorem 4 excludes sparse thermal plumes from $T_{\mathrm{CMB}}$ alone (the "Collectively" paragraph of `SOLUTION.md` and the issue's "Which open part"), please limit it to the TS25 slope at $3700\text{ K}$: at $|A_{\mathrm{cap}}| = 1.0\%$ your own floors are $0.084$ (Vilella slope, $3700\text{ K}$) and $0.087$ (TS25, $4200\text{ K}$), which lie inside the conduit range $0.046\text{–}0.103$.

### Exact Quantitative Audit (Verified by `verify.py` Section 4C)

At $2400\text{ km}$ depth ($T_{\mathrm{amb}} = 2449\text{ K}$, $d = 10^{-3}\text{ m}$, $\Omega_L = 0.25$), Davaille & Romanowicz (2020)'s $N = 9$ conduits/LLVP ($r_p = 200\text{–}300\text{ km}$) fill $f_{\mathrm{plume}} = 0.046\text{–}0.103$ ($\mathcal{M}_{\min}(0.103, 0.25) = 6.64\times$). Comparing the extremal $T_{\mathrm{CMB}}$-ceiling floors and critical cap amplitude $|A_{\mathrm{cap}}|_{\mathrm{crit}} = |\delta V_S/V_S|_{\max}/\mathcal{M}_{\min}(0.103, 0.25)$ against $0.046\text{–}0.103$:

| $T_{\mathrm{CMB}}$ (K) | Anharmonic slope + EBM | $\max|\delta V_S/V_S|$ | Extremal (unif.) $f$ at $|A_{\mathrm{cap}}| = 1.0\%$ | Extremal (unif.) $f$ at $|A_{\mathrm{cap}}| = 1.5\%$ | $|A_{\mathrm{cap}}|_{\mathrm{crit}}$ ($f > 0.103$) | Excludes $f = 0.046\text{–}0.103$ from $T_{\mathrm{CMB}}$ alone at $|A_{\mathrm{cap}}| = 1.0\%$? |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **$3700$** | **TS25 ($-2.450\times 10^{-5}\text{ K}^{-1}$)** | **$5.10\%$** | **$0.136$** ($0.196$) | **$0.209$** ($0.294$) | **$0.77\%$** | **Yes** ($0.136 > 0.103$) |
| $3700$ | Vilella ($-5.0\times 10^{-5}\text{ K}^{-1}$) | $8.08\%$ | **$0.084$** ($0.124$) | $0.128$ ($0.186$) | $1.22\%$ | **No** ($0.084 \in [0.046, 0.103]$; needs $|A_{\mathrm{cap}}| > 1.22\%$) |
| $4200$ | TS25 ($-2.450\times 10^{-5}\text{ K}^{-1}$) | $7.78\%$ | **$0.087$** ($0.129$) | $0.133$ ($0.193$) | $1.17\%$ | **No** ($0.087 \in [0.046, 0.103]$; needs $|A_{\mathrm{cap}}| > 1.17\%$) |
| $4200$ | Vilella ($-5.0\times 10^{-5}\text{ K}^{-1}$) | $11.81\%$ | $0.057$ ($0.085$) | $0.086$ ($0.127$) | $1.78\%$ | **No** (inside $[0.046, 0.103]$ even at $1.5\%$) |

### Changes Made Across All Files (Old vs. New)

| Location | Round-1 text | Round-2 revised text |
| :--- | :--- | :--- |
| `SOLUTION.md` `## Result` (Theorem 4 bullet) | Stated $f \ge 0.136\text{–}0.209$ at $3700\text{ K}$ under TS25 without contrasting the non-excluding Vilella/$4200\text{ K}$ regimes in the headline. | Explicitly limits full sparse-conduit exclusion across $|A_{\mathrm{cap}}| = 1.0\%\text{–}1.5\%$ to **the TS25 slope at $T_{\mathrm{CMB}} = 3700\text{ K}$** ($|A_{\mathrm{cap}}|_{\mathrm{crit}} = 0.77\%$), and states up front that at $|A_{\mathrm{cap}}| = 1.0\%$, Vilella at $3700\text{ K}$ ($0.084$, $|A_{\mathrm{cap}}|_{\mathrm{crit}} = 1.22\%$), TS25 at $4200\text{ K}$ ($0.087$, $|A_{\mathrm{cap}}|_{\mathrm{crit}} = 1.17\%$), and Vilella at $4200\text{ K}$ ($0.057\text{–}0.086$) lie **inside** $0.046\text{–}0.103$ and are not excluded by $T_{\mathrm{CMB}}$ alone. |
| `SOLUTION.md` `## Result` ("Collectively" paragraph) | Said *"exclude purely thermal plume clusters (at all $f$ under thermally controlled grain growth over $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$, and at sparse $f$ from $T_{\mathrm{CMB}}$ alone)"*. | Restricted explicitly to *"and for sparse $N = 9$ conduits $f = 0.046\text{–}0.103$ from $T_{\mathrm{CMB}}$ alone **only under the TS25 anharmonic slope at $T_{\mathrm{CMB}} = 3700\text{ K}$** in Theorem 4, since at $|A_{\mathrm{cap}}| = 1.0\%$ the Vilella slope at $3700\text{ K}$ [$0.084$] and TS25 slope at $4200\text{ K}$ [$0.087$] lie inside $0.046\text{–}0.103$"*. |
| `SOLUTION.md` `## Which open part` (& issue replacement block) | Stated *"and below $f \approx 0.14\text{–}0.21$ by the $T_{\mathrm{CMB}} = 3700\text{ K}$ velocity ceiling alone under TS25 calibration"* (and issue `#11649` still had Round-0 text omitting TS25 and $3700\text{ K}$ completely!). | Explicitly limits $T_{\mathrm{CMB}}$-alone exclusion across $|A_{\mathrm{cap}}| = 1.0\text{–}1.5\%$ to **only the TS25 slope at $3700\text{ K}$** ($f \ge 0.136\text{–}0.209$), explicitly citing Vilella at $3700\text{ K}$ ($0.084$) and TS25 at $4200\text{ K}$ ($0.087$) lying inside $0.046\text{–}0.103$ at $|A_{\mathrm{cap}}| = 1.0\%$. Compacted to `1,479` chars (`< 1,500`) so it will not truncate in GitHub issue `#11649`. |
| `SOLUTION.md` `## Derivation` (Part 4B), `## Verification`, `## Comparison` | Prose summary in Part 4B; `verify.py` asserted only the TS25-$3700\text{ K}$ inequality. | Added **Table 4** in Part 4B with all 4 `(T_CMB, slope)` rows and $|A_{\mathrm{cap}}|_{\mathrm{crit}}$; updated `## Verification` and `## Comparison` (`2,323` chars, safely under the 2,500-char issue limit) to mirror the exact scope boundary. |
| `verify.py` Section 4C | Asserted only `f_ext_10_ts > f_2400_hi` and `f_ext_15_ts > 0.20` at $3700\text{ K}$. | Added explicit `|A_cap|_crit` calculation, explicit scope-verdict printouts, and programmatic assertions confirming `f_ext_10_vi` ($0.084$, $3700\text{ K}$), `f_ext_10_ts` ($0.087$, $4200\text{ K}$), and `f_ext_10_vi`/`f_ext_15_vi` ($0.057, 0.086$, $4200\text{ K}$) all satisfy `f_2400_lo < f < f_2400_hi` (inside `[0.046, 0.103]`), while `f_ext_10_ts` at $3700\text{ K}$ ($0.136 > 0.103$) excludes the full conduit range. |

---

## 2. Round-2 Reviewer Request 1 — Complete Audit & Sync of Issue `#11649` Fields and `PC-001174/README.md`

**Reviewer request:**
> Please bring the issue's "Which open part", "Earlier submissions this builds on" and "Sources used" fields, and `PC-001174/README.md`, into line with your revised `SOLUTION.md`: they still carry the earlier "strict" floors ($f_b$ about $0.35\text{–}0.70$, $f_{\mathrm{coarse}}$ about $0.34\text{–}0.56$), Theorem 1 without its grain-growth condition and, in the README, the "mineralogical ceiling", "model-independent" and "3x-8x too little area" wording. Please also correct, in "Sources used" and the README source list, the title and co-authors of Heron et al. 2025 (`doi:10.1016/j.gr.2024.10.007`) to those already given in `SOLUTION.md`.

### Complete Inventory of Every Stale Item Currently Live

Direct inspection of `GET /repos/OpenRSI-Foundation/physics-commons/issues/11649` and `TianyuCodings/physics-commons-solutions/main/PC-001174/README.md` confirmed that Round 1 updated only `### Result` (truncated at 3,500 chars) and `### Materials` in issue `#11649`, leaving the other issue fields and the entire `PC-001174/README.md` at Round-0 text:

1. **Issue `#11649` — `### Which open part does this address?` (stale Round-0 text, truncated at 1,500 chars):**
   - Carries `"strict lower bounds"` with withdrawn floors `$f_b \gtrsim 0.35\text{–}0.70$` (Theorem 3) and `$f_{\mathrm{coarse}} \gtrsim 0.34\text{–}0.56$` (Theorem 2) and unconditional exclusion of conduits (`0.05–0.13`).
   - States Theorem 1 without its thermally controlled grain-growth condition ($t_{\mathrm{plume}} \le t_{\mathrm{amb}}$).
   - States Theorem 4's `$T_{\mathrm{CMB}}$ velocity ceiling alone` without restricting to the TS25 slope at $3700\text{ K}$.
   - Cites erroneous Round-0 page references (`Heron et al., 2025, p. 169 / preprint p. 4`; `Richards et al., 2023, p. 19 lines 429–432`).
   - Truncates mid-equation (`...R_\rho(1000–2000 km) = 0`), dropping the entire `"What remains open"` bullet.
2. **Issue `#11649` — `### Earlier submissions this builds on` (stale Round-0 text, truncated at 2,506 chars):**
   - States Theorem 1 without its $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$ grain-growth condition (`"ruling out purely thermal isochemical grain growth"`).
   - Carries withdrawn Theorem 2 floor `$f_{\mathrm{coarse}} > 0.34\text{–}0.39$` (`$0.48\text{–}0.56$` at $q_c/q_A = 0.30$) claiming conduits cannot carry the deficit (omitting the $2400\text{ km}$ damped $w_4 = 0.5$ overlap `0.080–0.149`).
   - Carries only the $2.8\%$ Theorem 3 floor (`$0.36\text{–}0.71$` / `$0.50\text{–}1.07$`) without the conditional $2\text{–}4\%$ range (`$0.23\text{–}0.46$` at $4\%$ no-penalty) and cites wrong `Richards et al. (2023, p. 19)`.
   - Truncates mid-word (`...with hydr`), dropping the Heron/Koppers comparison and remaining An–Richards reconciliation.
3. **Issue `#11649` — `### Result` (Round-1 text, truncated mid-word at 3,500 chars):**
   - Cuts off inside Theorem 1 (`...$d_p = 10^{-2}\text{ m}$ ($10\times$ ambient) still yield`), hiding Theorems 2–4 and the `"Collectively"` paragraph, and predates the Round-2 Theorem 4 scope restriction.
4. **Issue `#11649` — `### Sources used` (stale Round-0 text, truncated at 3,000 chars):**
   - Entry 2 carries the wrong Round-0 Heron et al. (2025) co-authors (`Heron, P. J., Davies, D. R., Goes, S., & Dannberg, J.`), wrong title (`The role of deep mantle structure in hotspot distribution`), and wrong preprint URL (`https://doi.org/10.31223/osf.io/vdmys`, `preprint p. 4`). Verified published metadata (CrossRef `10.1016/j.gr.2024.10.007` + full Gondwana Research PDF): **Heron, P. J., Dannberg, J., Gassmöller, R., Shephard, G. E., van Hunen, J., & Pysklywec, R. N. (2025)**, *The impact of Pangean subducted oceans on mantle dynamics: Passive piles and the positioning of deep mantle plumes*, Gondwana Research 138, 168–185.
   - Still contains 20 Round-0 sources (including 7 removed entries: Talavera-Soza 2021 PhD thesis, Koelemeijer 2018, Koelemeijer 2016, Sun 2024, Rudge 2025, Zhang 2026, Wolf 2026), omits Lau et al. (2017), truncates Koppers et al. (2021) to `et al.`, cites `Richards et al. (2023) p. 19`, and cuts off mid-entry at item 12. (Note: after removing Rudge 2025 and Zhang 2026, the cleaned 14-source list cites **3** arXiv identifiers: `arXiv:2606.09296v1`, `arXiv:2004.10932v2`, `arXiv:2310.03229v1`, rather than 5.)
5. **`PC-001174/README.md` (completely stale Round-0 text):**
   - Still carries ALL withdrawn Round-0 phrasing: `"mineralogical ceiling"` (lines 16, 109), `"model-independent"` (lines 13, 35, 87), `"3×–8× too little area"` (lines 13, 94), `"strict lower bound(s)"` and `$f_b \gtrsim 0.35\text{–}0.70$` / `$f_{\mathrm{coarse}} \gtrsim 0.34\text{–}0.56$` / `$0.35\text{–}0.55$` (lines 16, 24, 34, 35), Theorem 1 without its $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$ grain-growth condition and without $d_p = 0.1/0.3\text{ m}$ or $T_p > 3700\text{ K}$ flags (lines 7–9, 56–73, 141), false Extended Data Fig. 6b statement `"where s=4 power is comparable to s=2"` (line 85), unrestricted Theorem 4 $T_{\mathrm{CMB}}$-alone claim (lines 22, 24, 34, 132, 144), and the wrong Round-0 20-entry `## Sources` list with wrong Heron et al. (2025) title/co-authors and wrong Panton et al. (2025) title (`"Unique compositional evolution..."`).

### Instruction for Regenerating `PC-001174/README.md`

**Regenerate `PC-001174/README.md` verbatim from `submission/PC-001174/SOLUTION.md`** (prepending only `# PC-1174: Piles versus clustered upwellings in Earth’s two deep low-velocity provinces` and appending `## Reproduce` and an updated `## Provenance` noting Round-1 and Round-2 revisions). Because `submission/PC-001174/SOLUTION.md` has been grep-audited to contain zero occurrences of `"mineralogical ceiling"`, `"model-independent"`, `"3x-8x"` / `"too little area"`, `"0.35-0.70"`, `"0.34-0.56"`, wrong Heron/Panton/Richards citations, or unrestricted Theorem 1 / Theorem 4 claims, regenerating `README.md` directly from `SOLUTION.md` guarantees 100% alignment.

---

## 3. Verbatim, Copy-Paste-Ready Replacement Blocks for Issue `#11649`

### Issue Title (optional refinement; existing title is also valid)
```text
[PC-1174] Solution: Four conditional bounds on filling fraction and buoyancy number for piles versus clustered upwellings in the two deep mantle LLVPs
```

### `### Which open part does this address?` (verbatim from `SOLUTION.md`, `1,479` chars — strictly `< 1,500` chars, zero truncation)
```markdown
Addresses **PC-1174** (Koppers et al., 2021, PDF p. 5; Heron et al., 2025, p. 169), left open by Richards et al. (2023, preprint p. 12), Talavera-Soza et al. (2025, ms. p. 9), and An et al. (2026, p. 27):

- **Conditionally constrained:**
  1. Purely thermal plume clusters are excluded for all $f \in (0,1]$ by EBM–kinetic coupling **under thermally controlled grain growth over $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$** (Theorem 1; ad hoc decimeter grains give negative $s=2,4$ only at high $f$, while sparse clusters flip positive). From $T_{\mathrm{CMB}}$ alone (Theorem 4), sparse conduits ($f = 0.046\text{–}0.103$) are excluded across $|A_{\mathrm{cap}}| = 1.0\text{–}1.5\%$ **only for the TS25 slope at $3700\text{ K}$** ($f \ge 0.136\text{–}0.209$); at $|A_{\mathrm{cap}}| = 1.0\%$, Vilella at $3700\text{ K}$ ($0.084$) and TS25 at $4200\text{ K}$ ($0.087$) lie inside $0.046\text{–}0.103$.
  2. Attenuation and gravity multipoles give conditional floors on $f_{\mathrm{coarse}}$ (Theorem 2: by depth, 3-region geometry, damping, $w_4$; damped $2400\text{ km}$ $w_4=0.5$ overlaps conduits) and basal $f_b$ (Theorem 3: $0.23\text{–}0.72$ for $\Delta\rho_c/\rho \in [2.8,4.0]\%$, $h_b=100\text{–}200\text{ km}$), reconciling An (2026) with Richards (2023).
- **Still open (`partial result`):** Continuous vs. perforated basal piles ($f_b \in [0.23,1]$), $>100\text{ GPa}$ EBM data, $2400\text{ km}$ $w_4$ sensitivity, BEAMS vs. plume halos, and Africa–Pacific asymmetry.
```

### `### Earlier submissions this builds on` (verbatim `"None. "` + `SOLUTION.md`'s `## Comparison with known results`, `2,329` chars — strictly `<= 2,450` chars, zero truncation)
```markdown
None. - **Prior Physics Commons submissions:** GitHub Issues API query of `OpenRSI-Foundation/physics-commons` returns **0 earlier submissions** before `#11649`. Revision Round 2 incorporates all Round-1 and Round-2 review points: Theorem 1's grain-growth premise ($t_{\mathrm{plume}} \le t_{\mathrm{amb}}$) with $d_p = 0.1/0.3\text{ m}$ and $T_p > T_{\mathrm{CMB}}$ flags; Theorem 2 conditional by depth, geometry, damping, and $w_4$ (with $w_4=0.5$ conduit overlap at $2400\text{ km}$); Theorem 3 conditional across the $2\text{–}4\%$ geodynamic/numerical-model contrast range; and Theorem 4's $T_{\mathrm{CMB}}$-alone exclusion of sparse conduits ($0.046\text{–}0.103$) limited to the TS25 slope at $3700\text{ K}$ (since at $|A_{\mathrm{cap}}|=1.0\%$, Vilella at $3700\text{ K}$ [$0.084$] and TS25 at $4200\text{ K}$ [$0.087$] lie inside $0.046\text{–}0.103$).
- **Vs. Talavera-Soza et al. (2025) & Fei et al. (2023):** Beyond single homogeneous EBM grid points, we prove $H_g/H_{\mathrm{EBM}} > n/m_a = 3.969$ ($t_{\mathrm{plume}} \le t_{\mathrm{amb}}$), quantify Jensen amplification and exact $d_p = 0.1\text{–}0.3\text{ m}$ / $T_p > 3700\text{ K}$ thresholds, and derive $f_S^{(2,4)}(\pm 1) = \tfrac{7}{8}\Omega_S(1-\Omega_S^2)(1-9\Omega_S^2)$ plus conditional $f_{\mathrm{coarse}}$ floors.
- **Vs. Richards et al. (2023), Davaille & Romanowicz (2020), & An et al. (2026):** Richards et al. (2023, preprint p. 12) left basal lateral continuity open and An et al. (2026) inverted only the bottom-$300\text{ km}$ density ($+5.5\pm 0.6\text{‰}$). We derive conditional $f_b$ across $\Delta\rho_c/\rho = 2\text{–}4\%$ ($0.23\text{–}0.46$ at $4\%$, $0.36\text{–}0.71$ at $2.8\%$ no-penalty; $0.34\text{–}0.72$, $0.50\text{–}1.07$ stratified for $h_b = 100\text{–}200\text{ km}$), show $f_b \le 0.30$ forces $B_b \ge 4.07\text{–}8.37$ above $B_{\mathrm{plume}} \approx 0.3\text{–}0.7$, and reconcile An–Richards ($+3.63\text{‰}$ under $R_\rho(1000\text{–}2000)=0$, restored to $+4.89\text{‰}\text{–}+5.52\text{‰}$ for flat/depressed CMB).
- **Vs. Heron et al. (2025) & Koppers et al. (2021):** Whereas Heron et al. (2025, Sec. 3.3) showed hotspot proximity alone cannot separate thermal clusters from piles ($51\%$ vs. $59\%$ within $1500\text{ km}$), Theorems 1–4 separate end-members quantitatively under explicit conditions.
```

### `### Sources used` — Option A: Full Verbatim Block from `SOLUTION.md` (`4,924` chars, preferred if issue updater does not truncate at 3,000 chars)
```markdown
All 14 sources below were opened and read directly prior to derivation:

1. **Koppers, A. A. P., Becker, T. W., Jackson, M. G., Konrad, K., Müller, R. D., Romanowicz, B., Steinberger, B., & Whittaker, J. M. (2021)**, *Mantle plumes and their role in Earth processes*, Nature Reviews Earth & Environment 2, 382–401 (`10.1038/s43017-021-00168-6`; NSF PAR `https://par.nsf.gov/servlets/purl/10319063`, PDF pp. 5, 7–8). `[posed]`
2. **Heron, P. J., Dannberg, J., Gassmöller, R., Shephard, G. E., van Hunen, J., & Pysklywec, R. N. (2025)**, *The impact of Pangean subducted oceans on mantle dynamics: Passive piles and the positioning of deep mantle plumes*, Gondwana Research 138, 168–185 (`10.1016/j.gr.2024.10.007`; ANU Open Research Repository `https://openresearch-repository.anu.edu.au/server/api/core/bitstreams/ba329ec2-33e8-4a24-9624-b1f3052edff0/content`, pp. 169–170, 173, 175–178). `[restated as open]`
3. **Talavera-Soza, S., Cobden, L., Faul, U. H., & Deuss, A. (2025)**, *Global 3D model of mantle attenuation using seismic normal modes*, Nature 637, 1131–1135 (`10.1038/s41586-024-08322-y`; Utrecht University Repository / Research Square preprint `https://doi.org/10.21203/rs.3.rs-1580818/v1`, Eqs. 1–6, Figs. 3–4, Extended Data Figs. 6–8, Extended Data Table 2).
4. **Jackson, I. (2019)**, *Viscoelastic behaviour from complementary forced-oscillation and microcreep tests*, Minerals 9(12), 721 (`10.3390/min9120721`; `https://www.mdpi.com/2075-163X/9/12/721/pdf`, Eqs. 4–5, 7–8).
5. **Fei, H., Ballmer, M. D., Faul, U., Walte, N., Cao, W., & Katsura, T. (2023)**, *Variation in bridgmanite grain size accounts for the mid-mantle viscosity jump*, Nature 620, 794–799 (`10.1038/s41586-023-06215-0`; EuropePMC `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10447242/fullTextXML`, Eq. 1).
6. **An, Y., Ding, H., Richards, F. D., Jiang, W., Li, J., & Shen, W. (2026)**, *Satellite gravity constraints on inner core viscosity and LLVPs density anomalies*, `arXiv:2606.09296v1` (`https://arxiv.org/abs/2606.09296v1`, Eqs. 1–15, Table 1, Secs. 4–5, Supp. Eqs. S1–S20, Figs. S1–S4).
7. **Richards, F. D., Hoggard, M. J., Ghelichkhan, S., Koelemeijer, P., & Lau, H. C. P. (2023)**, *Geodynamic, geodetic, and seismic constraints favour deflated and dense-cored LLVPs*, Earth and Planetary Science Letters 602, 117964 (`10.1016/j.epsl.2022.117964`; EarthArXiv preprint `https://doi.org/10.31223/X55601`, pp. 4, 8–12, Fig. 6).
8. **Vilella, K., Bodin, T., Boukaré, C.-E., Deschamps, F., Badro, J., Ballmer, M. D., & Li, Y. (2021)**, *Constraints on the composition and temperature of LLSVPs from seismic properties of lower mantle minerals*, Earth and Planetary Science Letters 554, 116685 (`10.1016/j.epsl.2020.116685`; `arXiv:2004.10932v2`, pp. 4, 10–13, 15–16, 18).
9. **Davaille, A., & Romanowicz, B. (2020)**, *Deflating the LLSVPs: Bundles of mantle thermochemical plumes rather than thick stagnant "piles"*, Tectonics 39, e2020TC006265 (`10.1029/2020TC006265`; NSF PAR `https://par.nsf.gov/servlets/purl/10237515`, Secs. 2, 3.3, 3.7, Fig. 12).
10. **Koelemeijer, P., Deuss, A., & Ritsema, J. (2017)**, *Density structure of Earth's lowermost mantle from Stoneley mode splitting observations*, Nature Communications 8, 15241 (`10.1038/ncomms15241`; EuropePMC `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5440685/fullTextXML`).
11. **Lau, H. C. P., Mitrovica, J. X., Davis, J. L., Tromp, J., Yang, H.-Y., & Al-Attar, D. (2017)**, *Tidal tomography constrains Earth's deep-mantle buoyancy*, Nature 551, 321–326 (`10.1038/nature24452`; Apollo Cambridge accepted manuscript `https://doi.org/10.17863/CAM.22248`).
12. **Deng, X., Xu, Y., Hao, S., Ruan, Y., Zhao, Y., Wang, W., Ni, S., & Wu, Z. (2023)**, *Compositional and thermal state of the lower mantle from joint 3D inversion with seismic tomography and mineral elasticity*, PNAS 120(26), e2220178120 (`10.1073/pnas.2220178120`; EuropePMC `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10293858/fullTextXML`).
13. **Dannberg, J., Gassmöller, R., Thallner, D., LaCombe, F., & Sprain, C. (2023)**, *Changes in core-mantle boundary heat flux patterns throughout the supercontinent cycle*, `arXiv:2310.03229v1` (`https://arxiv.org/abs/2310.03229v1`, Table 1, Secs. 2.3, 3.1–3.2).
14. **Panton, J., Davies, J. H., Koelemeijer, P., Myhill, R., & Ritsema, J. (2025)**, *Unique composition and evolutionary histories of large low velocity provinces*, Scientific Reports 15, 4466 (`10.1038/s41598-025-88931-3`; EuropePMC `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11802776/fullTextXML`).

*(Note: Standard PREM isotropic radial density polynomials [Dziewonski & Anderson, 1981] are cross-checked directly via An et al., 2026's Clairaut benchmarks; Li, Deschamps & Tackley, 2014, Geophys. J. Int. 199:914–930 is cited secondary-source through Vilella et al., 2021 Sec. 3.3 and Richards et al., 2023 Sec. 1 and is not independently listed above.)*
```

### `### Sources used` — Option B: Compact Truncation-Safe Fallback (`2,756` chars — strictly `< 3,000` chars; all 14 exact titles, full Heron et al. 2025 & Koppers et al. 2021 co-authors, all DOIs & 3 arXiv IDs)
```markdown
All 14 opened primary sources (full URLs in `submission/SOLUTION.md`):

1. **Koppers, A. A. P., Becker, T. W., Jackson, M. G., Konrad, K., Müller, R. D., Romanowicz, B., Steinberger, B., & Whittaker, J. M. (2021)**, *Mantle plumes and their role in Earth processes*, Nat. Rev. Earth Environ. 2, 382–401 (`10.1038/s43017-021-00168-6`). `[posed]`
2. **Heron, P. J., Dannberg, J., Gassmöller, R., Shephard, G. E., van Hunen, J., & Pysklywec, R. N. (2025)**, *The impact of Pangean subducted oceans on mantle dynamics: Passive piles and the positioning of deep mantle plumes*, Gondwana Research 138, 168–185 (`10.1016/j.gr.2024.10.007`). `[restated as open]`
3. **Talavera-Soza, S., Cobden, L., Faul, U. H., & Deuss, A. (2025)**, *Global 3D model of mantle attenuation using seismic normal modes*, Nature 637, 1131–1135 (`10.1038/s41586-024-08322-y`).
4. **Jackson, I. (2019)**, *Viscoelastic behaviour from complementary forced-oscillation and microcreep tests*, Minerals 9(12), 721 (`10.3390/min9120721`).
5. **Fei, H. et al. (2023)**, *Variation in bridgmanite grain size accounts for the mid-mantle viscosity jump*, Nature 620, 794–799 (`10.1038/s41586-023-06215-0`).
6. **An, Y. et al. (2026)**, *Satellite gravity constraints on inner core viscosity and LLVPs density anomalies*, `arXiv:2606.09296v1`.
7. **Richards, F. D. et al. (2023)**, *Geodynamic, geodetic, and seismic constraints favour deflated and dense-cored LLVPs*, EPSL 602, 117964 (`10.1016/j.epsl.2022.117964`).
8. **Vilella, K. et al. (2021)**, *Constraints on the composition and temperature of LLSVPs from seismic properties of lower mantle minerals*, EPSL 554, 116685 (`10.1016/j.epsl.2020.116685`, `arXiv:2004.10932v2`).
9. **Davaille, A., & Romanowicz, B. (2020)**, *Deflating the LLSVPs: Bundles of mantle thermochemical plumes rather than thick stagnant "piles"*, Tectonics 39, e2020TC006265 (`10.1029/2020TC006265`).
10. **Koelemeijer, P., Deuss, A., & Ritsema, J. (2017)**, *Density structure of Earth's lowermost mantle from Stoneley mode splitting observations*, Nat. Commun. 8, 15241 (`10.1038/ncomms15241`).
11. **Lau, H. C. P. et al. (2017)**, *Tidal tomography constrains Earth's deep-mantle buoyancy*, Nature 551, 321–326 (`10.1038/nature24452`).
12. **Deng, X. et al. (2023)**, *Compositional and thermal state of the lower mantle from joint 3D inversion with seismic tomography and mineral elasticity*, PNAS 120(26), e2220178120 (`10.1073/pnas.2220178120`).
13. **Dannberg, J. et al. (2023)**, *Changes in core-mantle boundary heat flux patterns throughout the supercontinent cycle*, `arXiv:2310.03229v1`.
14. **Panton, J. et al. (2025)**, *Unique composition and evolutionary histories of large low velocity provinces*, Sci. Rep. 15, 4466 (`10.1038/s41598-025-88931-3`).
```

### `### Result` — Optional Truncation-Safe Issue Summary (`3,451` chars — strictly `< 3,500` chars so all 4 Theorems & the revised "Collectively" paragraph display without truncation)
```markdown
Combining lower-mantle attenuation/EBM (Talavera-Soza et al., 2025 [TS25]; Jackson, 2019), grain-growth kinetics (Fei et al., 2023), degree-2, order-2 gravity multipoles (An et al., 2026), joint inversions (Richards et al., 2023; Koelemeijer et al., 2017; Lau et al., 2017), elasticity (Vilella et al., 2021), and plume-bundle data (Davaille & Romanowicz, 2020), we derive four **conditional** bounds on filling fraction $f(z)$ and buoyancy number $B_b$:

1. **Theorem 1 — Thermal-cluster exclusion under thermally controlled grain growth ($1500\text{–}2500\text{ km}$):** Under thermally controlled growth over $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$ at fixed composition, $\partial Q_\mu^{-1}/\partial T < 0$ needs $H_g/H_{\mathrm{EBM}} > n/m_a = 3.969$ ($1992.7\text{ kJ mol}^{-1}$, pyrolite) or $>2.214$ (bridgmanite), requiring $X_{\mathrm{fpc}}<6\%$. At $2400\text{ km}$ ($d_p=10^{-3}\text{ m}$, TS25), Jensen amplification keeps $s=2,4$ positive ($+100.6\%$ to $+147.0\%$; $f\le 0.25$ exceeds $T_{\mathrm{CMB}}=3700\text{ K}$). Ad hoc decimeter grains give negative $s=2,4$ at $f=1$ ($-9.1\%$ at $0.1\text{ m}$, $-24.5\%$ at $0.3\text{ m}$), but sparse clusters ($f\le 0.50$ TS25; $f\le 0.25$ Vilella) flip positive.
2. **Theorem 2 — $s=2,4$ slab-belt identity & conditional $f_{\mathrm{coarse}}$ floor:** Pure slabs obey $f_S^{(2,4)}(\pm 1)=\tfrac{7}{8}\Omega_S(1-\Omega_S^2)(1-9\Omega_S^2)$ ($|\min|/\max \le 0.820$ vs. $1.043/1.282$). Conditional on 3-region geometry and $w_4$, $f_{\mathrm{coarse}}$ ($q_c\to 0^+$ / $0.30$) is: $2400\text{ km}$ damped $0.199\text{–}0.231$ / $0.285\text{–}0.330$ at $w_4=1.0$ ($0.170\text{–}0.191$ Earth-like), dropping to **$0.096\text{–}0.149$** ($0.080\text{–}0.117$ Earth-like) at $w_4=0.5$ (**overlapping** $N=9$ conduits $0.046\text{–}0.103$); $2400\text{ km}$ recovery-corrected $0.340\text{–}0.410$ ($0.486\text{–}0.586$); $1500\text{ km}$ damped $0.253\text{–}0.367$ ($0.361\text{–}0.524$).
3. **Theorem 3 — Conditional basal ($0\text{–}300\text{ km}$) $f_b$, $B_b$, & An–Richards audit:** Across geodynamic/numerical contrasts $\Delta\rho_c/\rho = 2\text{–}4\%$ ($h_b=100\text{–}200\text{ km}$, $\Delta T_b=500\text{ K}$), $+5.5\pm 0.6\text{‰}$ gives $f_b \ge 0.23\text{–}0.46$ ($4\%$) and $0.36\text{–}0.71$ ($2.8\%$) no-penalty ($0.34\text{–}0.72$, $0.50\text{–}1.07$ stratified); $f_b\le 0.30$ forces $B_b\ge 4.07\text{–}8.37$ vs. $B_{\mathrm{plume}}\approx 0.3\text{–}0.7$. Imposing $R_\rho(1000\text{–}2000)=0$ shifts $+5.50\text{‰}\to +3.63\text{‰}$, restored to $+4.89\text{–}+5.52\text{‰}$ for flat/depressed CMB.
4. **Theorem 4 — Extremal $l=2$ aliasing & $T_{\mathrm{CMB}}$ ceiling:** $A_p/A_{\mathrm{cap}} \ge f^{-1}(1-\Omega_L)(2-\Omega_L)/[(1-f\Omega_L)(2-f\Omega_L)]$ ($6.64\times\text{–}14.62\times$ for $0.046\text{–}0.103$). From $T_{\mathrm{CMB}}$ alone across $|A_{\mathrm{cap}}|=1.0\text{–}1.5\%$, sparse conduits are excluded **only for TS25 at $3700\text{ K}$** ($f\ge 0.136\text{–}0.209$); at $1.0\%$, Vilella at $3700\text{ K}$ ($0.084$) and TS25 at $4200\text{ K}$ ($0.087$) lie inside $0.046\text{–}0.103$.

Collectively, Theorems 1–4 exclude purely thermal clusters (all $f$ under $t_{\mathrm{plume}}\le t_{\mathrm{amb}}$ in Thm 1; sparse conduits from $T_{\mathrm{CMB}}$ alone only for TS25 at $3700\text{ K}$ in Thm 4) and tall uniform dense piles, disfavor sparse basal roots, and favor a vertically stratified hybrid LLVP (full tables in `submission/SOLUTION.md`).
```

---

## 4. Summary of Round-1 Changes Preserved Intact

All Round-1 corrections remain fully intact in `SOLUTION.md` and `verify.py`:
- **Theorem 1:** Headline states thermally controlled grain growth over $t_{\mathrm{plume}} \le t_{\mathrm{amb}}$; Table 1 and `verify.py` cover $d_p \in \{10^{-3}, 10^{-2}, 10^{-1}, 0.3\}\text{ m}$ (with $-9.1\%$ at $d_p=0.1\text{ m}, f=1$ and $-24.5\%$ at $d_p=0.3\text{ m}, f=1$, matching $-23\%$ at $d_p=0.2634\text{ m}$) and flag all rows exceeding $T_{\mathrm{CMB}} = 3700\text{ K}$.
- **Theorem 2:** Framed conditionally by depth, 3-region geometry, damping, and $w_4$ (Table 2); removes `"strict"`, `"model-independent"`, and `"3×–8× too little area"`; programmatically asserts overlap of damped $2400\text{ km}$ $w_4=0.5$ floors ($0.096\text{–}0.149$ axisym, $0.080\text{–}0.117$ Earth-like) with $f_{\mathrm{plume}} = 0.046\text{–}0.103$.
- **Theorem 3:** Removes `"mineralogical ceiling"` and `"strict"`; cites Vilella et al. (2021) / Li et al. (2014) $2\text{–}2.8\%$ geodynamic filter and Richards et al. (2023) $\sim 2\text{–}4\%$ numerical-model contrast range; reports conditional $f_b$ across $2.0\%\text{–}4.0\%$ ($0.23\text{–}0.46$ at $4\%$ no-penalty, $0.36\text{–}0.71$ at $2.8\%$ no-penalty, $0.34\text{–}0.72$ and $0.50\text{–}1.07$ stratified for $h_b=100\text{–}200\text{ km}$).
- **Verification:** `python3 -W error verify.py` from `/tmp` (stdlib + `numpy` + `scipy` only, zero network/file I/O) passes cleanly with exit code `0` in `~5 s`.
