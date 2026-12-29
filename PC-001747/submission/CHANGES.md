# Revision Summary Addressing Reviewer Requests on Issue #11668 (PC-001747)

Every numerical value below is reproduced directly by `verify.py` (`python3 -W error verify.py`, stdlib + `numpy` + `scipy` only, exit code `0`, runtime `80.2 s`).

---

## Request #1 — Withdraw/restrict claim of oblique-PCW dominance across all backgrounds and confirmation of Zhang et al. (2026)'s regime

### What changed in `SOLUTION.md` and `verify.py`
- **Withdrawn claim:** Removed all statements claiming that the results "confirm oblique-PCW dominance across all backgrounds" or "confirm Zhang et al. (2026)'s low-$\beta_{p0} = 1/16$ oblique-PCW-dominated regime."
- **Explicit O VI-only vs. Mg X vs. total $\chi^2$ breakdown:** Every model table in `SOLUTION.md` (`## Verification`, Secs. 2–3) and `verify.py` (Checks 6 & 6B) now reports **O VI $V_{1/e}$**, **O VI $\mathcal{R}$**, **combined O VI ($V_{1/e}+\mathcal{R}$)**, **Mg X**, and **Total** separately, with explicit `assert` checks confirming the reviewer's observation:
  - **28 Table 1 O VI observables ($V_{1/e} + \mathcal{R}$):** Parallel PCWs ($\eta_P = 1.5, f_P = 1.0$) achieve **lower** O VI $\chi^2$ than oblique PCWs in every damped and constant-fraction pair:
    - `C07-C` ($L_{\perp b} = 2.0\text{ Mm}, \mathcal{E}_{\rm turb}$): **$102.2$** (parallel) vs. **$111.1$** (oblique $\eta_O = 3.2$)
    - `C07-C` ($L_{\perp b} = 2.5\text{ Mm}, \mathcal{E}_{\rm turb}$, newly added partner): **$101.7$** (parallel) vs. **$105.3$** (oblique $\eta_O = 3.2$)
    - `C07-R` ($L_{\perp b} = 5.0\text{ Mm}$, no $\mathcal{E}_{\rm turb}$): **$103.9$** (parallel) vs. **$110.1$** (oblique $\eta_O = 4.0$) and **$107.1$** (oblique $\eta_O = 3.2$)
    - `LawC` ($\Omega_p v_{\rm rms}^2$): **$123.6$** (parallel) vs. **$136.4$** (oblique $\eta_O = 3.2$)
    - Undamped WKB pairs are nearly tied on O VI: $115.6$ vs. $112.5\text{--}112.7$ (Model C) and $157.5$ vs. $157.1\text{--}157.3$ (Model R).
  - **Role of Mg X and residual low-corona Mg X misfit:** Explicitly states that the oblique advantage in total $\chi^2_{36}$ ($\Delta\chi^2_{36} = 5.8\text{--}14.9$) comes from Mg X (primarily $2.00\,R_\odot$, where parallel overshoots to $288\text{--}345\text{ km s}^{-1}$ vs. observed $191.8 \pm 23.1$ and $225 \pm 45\text{ km s}^{-1}$), **yet even the oblique fits still miss Mg X at $1.35\,R_\odot$** (`C07-R50-O4`: $70\text{ km s}^{-1}$ vs. observed $90.0 \pm 12.5$ and $100.5 \pm 6.9\text{ km s}^{-1}$; Model C: $43\text{--}59\text{ km s}^{-1}$; asserted `< 75.0` in `verify.py`).
  - **Fuller datasets flip total $\chi^2$ in favor of parallel or to a tie:** On the fuller $r \ge 2.0\,R_\odot$ 68-observable set, parallel waves give lower raw total $\chi^2_{68}$ than oblique in every damped and `LawC` pair (`C07-R50`: $311.0$ vs. $318.3\text{--}326.1$; `C07-C20`: $347.6$ vs. $355.4$; `C07-C25`: $368.7$ vs. $370.3$; `LawC`: $467.4$ vs. $482.6$). On the full 110-observable compilation re-optimized under the data-derived replicate floor $f_{\rm rep}$, `C07-C20-P-110` ($\chi^2_{\rm rep} = 207.1$, $\chi^2_{\rm sys} = 109.0$) and `C07-C20-O-110` ($\chi^2_{\rm rep} = 210.1$, $\chi^2_{\rm sys} = 108.7$) are statistically tied ($\Delta\chi^2_{\rm sys} = -0.32$), with parallel winning O VI ($74.7$ vs. $81.8$) and oblique winning Mg X ($26.9$ vs. $34.3$).
  - **$\mathrm{He}^{2+}$ volumetric power budget:** Explicitly states and asserts (`stot < 100.0`) that multi-ion + $\mathrm{He}^{2+}$ power totals at $2.50\,R_\odot$ stay **below $100\%$ of $\epsilon_{\rm turb}$ for both spectra** — oblique: $\mathrm{He}^{2+} = 41.0\%\text{--}53.2\%$, total $= 44.2\%\text{--}57.2\%$ of $\epsilon_{\rm turb}(30\text{ Mm})$ [$7.4\%\text{--}9.5\%$ at $5\text{ Mm}$]; parallel: $\mathrm{He}^{2+} = 63.4\%\text{--}82.3\%$, total $= 67.2\%\text{--}87.0\%$ of $\epsilon_{\rm turb}(30\text{ Mm})$ [$11.2\%\text{--}14.5\%$ at $5\text{ Mm}$] — so energetics exclude neither spectrum.

### Old vs. New Summary Table (Request #1)

| Metric / Claim | Earlier Submission #11668 | This Revision |
|---|---|---|
| Headline oblique vs. parallel conclusion | "Confirms Oblique-PCW Dominance Across All Backgrounds" & "confirming Zhang et al. (2026)'s low-$\beta_{p0} = 1/16$ oblique-PCW-dominated regime" | **Withdrawn:** oblique and parallel PCWs are **statistically unresolved** by these parameterized models; parallel lowers O VI $\chi^2$ in all damped & `LawC` pairs while oblique lowers Mg X $2.00\,R_\odot$ overshoots. |
| 28-pt O VI $\chi^2$ (`C07-C20`, `C07-R50`, `LawC`) | Not broken out as combined O VI totals | Parallel vs. Oblique: **`102.2 vs 111.1`** (`C07-C20`), **`103.9 vs 110.1`** (`C07-R50` $\eta_O=4$), **`123.6 vs 136.4`** (`LawC`), **`101.7 vs 105.3`** (`C07-C25`). |
| $\mathrm{He}^{2+}$ power interpretation | Cited $67.6\%\text{--}82.3\%$ as over-committing turbulent power against parallel PCWs | Both spectra stay $<100\%$ of $\epsilon_{\rm turb}(30\text{ Mm})$ ($44.2\%\text{--}57.2\%$ oblique, $67.2\%\text{--}87.0\%$ parallel; $7.4\%\text{--}14.5\%$ at $5\text{ Mm}$), so $\mathrm{He}^{2+}$ power excludes neither. |

---

## Request #2 — Correct misstatement that the 36 values are all published SOHO/UVCS polar coronal-hole observables; fit the fuller Cranmer et al. (2008) 53-point compilation

### What changed in `SOLUTION.md` and `verify.py`
- **Corrected provenance:** Removed the inaccurate statement that the 36 values represent "all published SOHO/UVCS polar coronal-hole observables." Documented the complete provenance of the Cranmer, Panasyuk & Kohl (2008, Sec. 2 & Fig. 1) 53-point O VI compilation:
  - **50 $V_{1/e}$ widths + 52 $\mathcal{R}$ ratios = 102 O VI observables** from three sources: Kohl et al. (1998) & Cranmer et al. (1999) ($28\;V_{1/e}, 30\;\mathcal{R}$, $1.50\text{--}3.50\,R_\odot$), Antonucci, Dodero & Giordano (2000) ($8\;V_{1/e}, 8\;\mathcal{R}$, $1.52\text{--}3.12\,R_\odot$), and Cranmer et al. (2008) Table 1 ($14$ simultaneous newly analyzed/reanalyzed pairs, $2.07\text{--}3.63\,R_\odot$).
  - Recovered all 50 $V_{1/e}$ and 52 $\mathcal{R}$ points directly from Cranmer et al. (2008)'s vector IDL EPS figure `cranmer_rao_f01.eps` (`arXiv:0802.0144` source), cross-checked against all 14 printed Table 1 entries to $\max|\Delta V_{1/e}| = 0.10\text{ km s}^{-1}$, $\max|\Delta\sigma_V| = 0.07\text{ km s}^{-1}$, $\max|\Delta\mathcal{R}| = 0.0000$, and $\max|\Delta\sigma_{\mathcal{R}}| = 0.0000$, and embedded all 102 O VI + 8 Mg X = **110 observables** directly into `verify.py`.
- **Fitted both the fuller dataset and the Table 1 subset:** Every model in `verify.py` and `SOLUTION.md` is now evaluated on:
  1. **Full 110-observable compilation** ($50$ O VI $V_{1/e} + 52$ O VI $\mathcal{R} + 8$ Mg X across $1.35\text{--}3.63\,R_\odot$), including re-optimized damped PCW pairs (`C07-C20-O/P-110`, `C07-C25-O/P-110`), re-optimized stochastic (`M4b-opt`, `amp=2.04`), and re-optimized isotropic (`M5-C-opt`, `M5-R-opt`);
  2. **$r \ge 2.0\,R_\odot$ collisionless slice (68 observables:** $29$ O VI $V_{1/e} + 31$ O VI $\mathcal{R} + 8$ Mg X); and
  3. **36-observable Table 1 + Mg X subset** ($14$ simultaneous Table 1 O VI pairs $+ 8$ Mg X, retained for direct continuity with #11668, with explicit scope limitation).
- **New physical result from the fuller dataset:** Including the $1.50\text{--}1.92\,R_\odot$ O VI measurements strongly penalizes aggressive low-corona wave-action amplification (`C07-R50-O4` jumps from $\chi^2_{36} = 152.6$ to $\chi^2_{110} = 13{,}007.4$, $\chi^2_{\rm 110,rep} = 587.3$, $\chi^2_{\rm 110,sys} = 320.6$; `LawC-O` jumps to $\chi^2_{110} = 19{,}541.2$, $\chi^2_{\rm 110,sys} = 454.9$), because raising low-corona heating to approach Mg X ($90\text{--}118\text{ km s}^{-1}$ at $1.50\,R_\odot$) severely overheats O VI ($110\text{--}268\text{ km s}^{-1}$ vs. observed $83\text{--}198\text{ km s}^{-1}$ at $1.50\text{--}1.80\,R_\odot$). Only moderately damped cascades retaining Cranmer et al. (2007)'s reflection efficiency $\mathcal{E}_{\rm turb}$ (`C07-C20-110`, `C07-C25-110`) avoid this blow-up ($\chi^2_{\rm 110,rep} = 207.1\text{--}229.9$).

### Old vs. New Summary Table (Request #2)

| Dataset Property | Earlier Submission #11668 | This Revision |
|---|---|---|
| Dataset description | "all 36 published SOHO/UVCS polar coronal-hole observables" | **Full 110-obs compilation** (50 O VI $V_{1/e}$ + 52 O VI $\mathcal{R}$ from Cranmer+2008 Fig. 1 + 8 Mg X), **68-obs $r \ge 2.0\,R_\odot$ slice**, and **36-obs Table 1 + Mg X subset** (explicitly scoped; H I Ly$\alpha$ excluded). |
| Same-height scatter floor | $33.65$ (36-obs only) | $33.65$ (36-obs), $97.38$ (68-obs, $\Delta z \le 0.015$), **$288.95$** (110-obs strict $\Delta z \le 0.015$: $279.44$ O VI $V$ [27 dof, red $= 10.35$], $4.20$ $\mathcal{R}$, $5.32$ Mg X; $451.09$ for $\Delta z \le 0.025$). |
| Best damped Model C vs. R on fuller set | Only 36-obs tested (`C07-R50-O4` best at $152.6$) | On 110-obs, `C07-R50-O4` fails ($13{,}007$ raw / $587.3$ rep / $320.6$ sys); `C07-C20-P/O-110` (with $\mathcal{E}_{\rm turb}$) is best ($207.1 / 210.1$ rep; $109.0 / 108.7$ sys). |

---

## Request #3 — Restrict wording to the parameterized models tested, state plainly that none fits acceptably, and add a misfit-aware error model

### What changed in `SOLUTION.md` and `verify.py`
- **Restricted scope wording:** Replaced "This work resolves the quantitative height-dependent confrontation..." and "Resolution of the Isotropic vs. Anisotropic Controversy" throughout `SOLUTION.md` (`## Result`, `## Which open part`, `## Comparison with known results`) with statements explicitly restricted to the parameterized 1D-$r \times$ 2V kinetic + 3D axisymmetric LOS models tested.
- **Explicit statement of unacceptable formal fits:** Stated prominently in `## Result` (Point 1), `## Which open part`, and `## Verification` (and enforced by `assert` in `verify.py`) that **none of the tested parameterized models achieves an acceptable formal chi-square fit** under published statistical uncertainties:
  - 36-obs ($\text{dof}=35$): best formal $\chi^2_{36} = 152.6$ (`C07-R50-O4`, $\chi^2/\text{dof} = 4.36$, vs. floor $33.65$).
  - 68-obs ($\text{dof}=67$): best formal $\chi^2_{68} = 311.0$ (`C07-R50-P`, $\chi^2/\text{dof} = 4.64$, vs. floor $97.38$).
  - 110-obs ($\text{dof}=109$): best formal raw $\chi^2_{110} = 993.1$ (`C07-C25-O-110`, $\chi^2/\text{dof} = 9.11$, vs. floor $288.95$); even after applying the purely data-derived replicate floor $f_{\rm rep} = (8.1\%, 0.0\%, 6.7\%)$, the best fit is $\chi^2_{\rm 110,rep} = 207.1$ (`C07-C20-P-110`, $\chi^2/\text{dof} = 1.90$).
- **Added three quantitative misfit-aware error models (`verify.py` Check 6B & `SOLUTION.md` Verification Sec. 3):**
  1. **Data-derived replicate floor $f_{\rm rep}$** calibrated solely from same-height ($\Delta z \le 0.015\,R_\odot$) replicate scatter ($8.1\%$ O VI $V$, $0\%$ $\mathcal{R}$, $6.7\%$ Mg X on 110-obs);
  2. **Birge dispersion rescaling** ($s^2 = \chi^2_{\min}/\text{dof}$: $s = 2.09$ on 36-obs, $2.15$ on 68-obs, $1.38$ on 110-obs over $f_{\rm rep}$);
  3. **Additive fractional model-discrepancy floor $f_{\rm misfit}$** solving $\chi^2_{\rm sys}(f_{\rm misfit}) = \text{dof}$ ($f_{\rm misfit} = 15.2\%$ on 36-obs, $14.0\%$ on 68-obs, $11.3\%$ on 110-obs).
- **Quantitative outcome under misfit-aware error models:**
  - **Oblique vs. parallel PCWs are undetermined:** On 36-obs, raw $\Delta\chi^2_{36} = 5.8\text{--}11.8$ shrinks under Birge rescaling to **$\Delta\chi^2_{\rm Birge} = 1.33\text{--}2.70$** (`C07-R50`: $+2.70$; `C07-C20`: $+1.47$; `C07-C25`: $+1.76$; `LawC`: $+1.32$), while on O VI-only parallel is lower by $-0.82\text{ to }-3.41$ Birge units. On 110-obs, `C07-C20-O-110` vs. `C07-C20-P-110` differ by $\Delta\chi^2_{\rm Birge} = +1.55$ and $\Delta\chi^2_{\rm sys} = -0.32$, and `C07-C25-O-110` vs. `-P-110` by $\Delta\chi^2_{\rm Birge} = +0.26$ and $\Delta\chi^2_{\rm sys} = -2.67$.
  - **Robust exclusions that survive misfit accounting:** Isotropic heating (`M5-C`, `M5-R`, and their 110-obs optima) remains strongly disfavored across all three datasets and all error models ($\Delta\chi^2_{\rm sys} = +35.7\text{ to }+62.0$ on 36-obs, $+79.6\text{ to }+130.7$ on 68-obs, $+121.8\text{ to }+326.6$ on 110-obs, driven by $\mathcal{R}$), and stochastic heating lags damped cyclotron models both at nominal amplitude ($\chi^2_{36} = 1954.9\text{--}7462.3$) and with free amplitude boost (`M4b-fit`/`M4b-opt`: $\Delta\chi^2_{\rm sys} = +15.9\text{ to }+19.5$ on 36-obs, $+28.1\text{ to }+38.7$ on 68-obs, $+50.1\text{ to }+62.0$ on 110-obs).
