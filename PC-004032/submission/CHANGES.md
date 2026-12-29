# Summary of Changes for PC-004032 (Issue #11764 Revision)

All three reviewer requests from issue `#11764` have been addressed in full across `SOLUTION.md`, `verify.py`, and `data/`.

---

## Request 1: Matched Selection Exponent ($\beta$) Across All Population Hypotheses in One Unified Table

- **Issue raised:** The previous Section 5 table evaluated rejected models (`H1`, `H2`, `H3`, `H3b`, `H4a`) at $\beta = 1.5$ while quoting `H4b`'s Type Ic Arnett KS $p$-values (`0.249` W18, `0.061` S19.8) at $\beta = 1.0$, omitting `H4b`'s $\beta = 1.5$ Arnett $p$-values (`0.022` W18, `0.003` S19.8) and lacking justification for $\beta$ or an explicit statement that `H4b`'s viability depends on it.
- **Changes made:**
  - Replaced the mixed-$\beta$ table in `SOLUTION.md` (Result §5 & Derivation §5) with a **single unified apples-to-apples table** reporting ALL six hypotheses (`H1`, `H2`, `H3`, `H3b`, `H4a`, `H4b`) side-by-side at **matched $\beta = 1.0$ (fiducial)** AND **matched $\beta = 1.5$** for both `W18` and `S19.8`, plus explicit sensitivity across $\beta \in \{0.0, 0.50, 0.75, 1.00, 1.25, 1.50\}$ and direct Arnett Euclidean $V_{\max}\propto L_{\rm peak}^{3/2}$ weighting in both `SOLUTION.md` and `verify.py`.
  - Confirmed that **`H1`, `H2`, `H3`, `H3b`, and `H4a` remain jointly rejected at EVERY selection exponent $\beta\in[0.0, 1.5]$** and under direct $L_{\rm peak}^{3/2}$ weighting:
    - At $\beta = 1.0$ (`W18` / `S19.8` Type Ic Arnett KS $p$): `H1` `1.64e-24 / 3.08e-25`, `H2` `9.93e-12 / 1.75e-15`, `H3` `2.94e-06 / 5.63e-07` (and Ib `1.49e-03 / 1.87e-03`), `H3b` `2.65e-05 / 1.79e-04` (Ib `5.30e-07 / 7.35e-07`), `H4a` `1.28e-06 / 1.80e-07` (Ib `3.33e-05 / 6.11e-05`).
    - At $\beta = 1.5$ (`W18` / `S19.8` Type Ic Arnett KS $p$): `H1` `1.59e-24 / 3.94e-25`, `H2` `4.78e-17 / 9.80e-21`, `H3` `1.43e-07 / 4.33e-08` (Ib `4.76e-03 / 4.84e-03`), `H3b` `2.46e-05 / 2.27e-04` (Ib `1.66e-06 / 1.96e-06`), `H4a` `1.26e-07 / 1.56e-08` (Ib `1.46e-04 / 2.11e-04`).
  - Explicitly stated that **`H4b`'s consistency with the combined Arnett Type Ic catalog depends sensitively on $\beta$**:
    - $\beta = 1.0$ (fiducial): `W18` Ic Arnett **`p = 0.249`** (Hydro `0.828`, Ib `0.337`); `S19.8` Ic Arnett **`p = 0.061`** (Hydro `0.255`, Ib `0.478`) — jointly viable.
    - $\beta = 1.5$ (naive $M_{\rm Ni}^{3/2}$): `W18` Ic Arnett **`p = 0.022`** (Hydro `0.178`, Ib `0.653`); `S19.8` Ic Arnett **`p = 0.0026`** (Hydro `0.032`, Ib `0.836`) — in tension / formally rejected at $p<0.05$ on combined Arnett Type Ic.
    - $\beta = 0.0$ (unweighted): `W18` `p = 9.73e-4`, `S19.8` `p = 1.21e-3` — rejected.
  - Added two quantitative physical justifications for fiducial $\beta = 1.0 < 1.5$ (verified in `verify.py` using newly appended verbatim `logL_W18` / `logL_S198` columns from Ertl+20 Table 5, `arXiv:1910.01641`):
    1. *Diffusion-time dimming:* True Euclidean selection scales as $V_{\max}\propto L_{\rm peak}^{3/2}$, not $M_{\rm Ni}^{3/2}$. In Ertl+20 Table 5, `He19.0` ($M_{\rm ej}=8.32\,M_\odot$) and `He5.0` ($2.21\,M_\odot$) have equal $M_{\rm Ni}=0.11\,M_\odot$ (`W18`), yet `He19.0` peaks $2.51\times$ dimmer ($\log L_{\rm peak}=42.01$ vs $42.41$, $3.98\times$ smaller $V_{\max}$). Across the exploding nominal grid, KEPLER $L_{\rm peak}\propto M_{\rm Ni}^{0.347}$ (`W18`) / $M_{\rm Ni}^{0.261}$ (`S19.8`) and analytic Arnett $L_{\rm peak}^{3/2}\propto M_{\rm Ni}^{0.835}$ (`W18`) / $M_{\rm Ni}^{0.833}$ (`S19.8`); under direct Arnett $L_{\rm peak}^{3/2}$ weighting, `H1–H4a` stay rejected while `H4b` passes (`W18` Ic `p=0.296`, Ib `0.075`; `S19.8` Ic `p=0.683`, Ib `0.141`).
    2. *Composite catalog selection:* The 61-SN Type Ic catalog combines `40` untargeted flux-limited PTF/iPTF SNe (`Barbarino+21`, median `3.59 Msun`) with `21` nearby/predominantly targeted or literature SNe (`Taddia+18 + Lyman+16 + Prentice+19`, median `1.80 Msun`, MWU `p = 0.0294`). Against untargeted `Barbarino+21` alone, `H4b` passes strongly even at $\beta = 1.5$ (`W18 p = 0.672`, `S19.8 p = 0.315`), whereas the nearby/targeted subsample prefers $\beta \approx 0.0\text{--}0.5$ (`p = 0.072/0.047` W18, `0.078/0.021` S19.8).

---

## Request 2: Wave-Driven Bound Restated as Conditional on Assumed Parameter Box & Unsupported Attribution Leap Dropped

- **Issue raised:** The previous submission presented the `100.0%` wave-driven exclusion without sufficiently flagging that it is a fraction of the assumed parameter box (not of observed SNe), and leaped from ruling out wave-driven ejection to concluding that late shells "must arise from binary mass transfer / common-envelope (CE) ejection or surviving circumbinary discs (CBDs)", overlooking that Fremling+26 (`2603.29043` Sec. VI.1) disfavor steady binary mass transfer and point to eruptive ejection.
- **Changes made:**
  - Explicitly restated Result §1, Derivation §1, and Comparison with Known Results so that all exclusion fractions (`100.0%`, `98.5%`, `54.8%`, `94.3%`) are clearly labeled as **fractions of the assumed log-uniform $(R_{\rm CSM}, v_w)$ parameter box**, strictly conditional on the assumed wave energies ($10^{47}$ / $10^{48}\,\mathrm{erg}$), O/Ne burning clocks ($\tau_{\rm wave}^{\max}=20, 1.0, 0.3\,\mathrm{yr}$), progenitor masses ($11, 18, 25\,M_\odot$), benchmark shell masses ($0.013, 0.193\,M_\odot$), shock velocity ($v_{\rm sh}=10^4\,\mathrm{km\,s^{-1}}$), and velocity range ($v_w\in[100,500]$ and $[50,1500]\,\mathrm{km\,s^{-1}}$)—not measured fractions of observed SNe.
  - Added explicit boundary/sensitivity rows in Table 1 and `verify.py` showing where the bound weakens outside the fiducial box: `11 Msun` linear ($10^{48}\,\mathrm{erg}$, $\tau\le 20\,\mathrm{yr}$) has **`0.0%`** velocity-free Pincer exclusion at $0.013\,M_\odot$ (`65.2%` at $0.193\,M_\odot$), and halving the assumed shock speed to $v_{\rm sh}=5{,}000\,\mathrm{km\,s^{-1}}$ lowers `11 Msun` NL exclusion at $0.013\,M_\odot$ from `98.5% / 54.8%` to **`83.9% / 18.8%`** (causality / pincer), while $\ge 14\,M_\odot$ remains `100.0%` excluded across the box. Also explicitly noted that wave-driven *inflation* triggering binary overflow relaxes the wave energy ceiling via orbital energy while remaining bounded by causality ($t_{\rm lb}\le\tau_{\rm wave}^{\max}$).
  - **Dropped** the unsupported conclusion that late shells "must arise from binary mass transfer / CE / CBDs." Replaced with a logically disciplined statement that ruling out direct O/Ne-burning wave ejection within this parameter box does not identify which alternative mechanism produced the shells, accurately citing **Fremling+26 (`2603.29043` Sec. VI.1)** who disfavor *steady* binary RLOF ($10^3\text{--}10^4\,\mathrm{yr} \gg \Delta t_{\rm eject}\sim 4\text{--}18\,\mathrm{yr}$) and point to **eruptive ejection** (leaving dynamically unstable late binary interaction/CE, non-wave eruptive instabilities, and long-lived circumstellar structures as open candidate mechanisms).

---

## Request 3: PTF11qcj Corrected from `H-rich` to `H-free_WR` and 28-Event Statistics Recomputed

- **Issue raised:** `PTF11qcj` was erroneously labeled `H-rich` in `data/interacting_sesne_census.csv`, whereas Corsi+14 (`arXiv:1307.2366`) classify it as Type Ic from a Wolf-Rayet star and Palliyaguru+19 (`arXiv:1802.09683`) find no broad H$\alpha$ during either radio peak.
- **Changes made:**
  - Audited all 28 events in `interacting_sesne_census.csv` against their downloaded primary arXiv LaTeX sources; verified the other 27 labels and confirmed `PTF11qcj` was the sole mislabeled H-rich entry.
  - Updated `PTF11qcj` in `data/interacting_sesne_census.csv` from `init_type=Ic, csm_comp=H-rich` to **`init_type=Ic-BL, csm_comp=H-free_WR`** (H-free Wolf-Rayet radio-only CSM, spectroscopically H-free per `arXiv:1802.09683` and He-vs-C/O untyped), adding `1802.09683` to `arxiv_ref` and `Sources`.
  - Recomputed all 28-event composition-stratified statistics (before $\to$ after):
    - **Group counts:** `H-rich 10 -> 9`, `He-rich 12 -> 12`, `C/O-rich 6 -> 6`, `H-free_WR 0 -> 1` (`PTF11qcj`; `19` H-free total).
    - **H-rich medians [IQR]:**
      - $t_{\rm lb}$: `74.09 [37.06, 257.18] yr` $\to$ **`95.59 [44.54, 287.82] yr`** (`503x` vs He-rich, up from `400x`)
      - $v_w$: `100 [78, 325] km/s` $\to$ **`100 [70, 100] km/s`**
      - $M_{\rm CSM}$: `0.075 [0.021, 0.237] Msun` $\to$ **`0.090 [0.040, 0.250] Msun`**
      - $f_{\rm late,H}$: `0.57% [0.21, 2.03]% (2/10)` $\to$ **`0.57% [0.38, 2.07]% (2/9)`**
      - Exclusion counts: wave NL `10/10 -> 9/9`, linear `10/10 -> 9/9`, Pincer-NL `10/10 -> 9/9`, wind $\eta>10$ `7/10 -> 6/9` (total across all 28 unchanged: `28/28` NL, `24/28` Lin, `16/28` Pincer-NL, `28/28` $\eta>1$, `25/28` $\eta>10$).
    - **H-rich vs He-rich Mann–Whitney $U$ $p$-values:**
      - $t_{\rm lb}$: `1.15e-4` $\to$ **`1.91e-4`**
      - $v_w$: `4.73e-4` $\to$ **`2.33e-4`**
      - $M_{\rm CSM}$: `0.356` $\to$ **`0.570`**
      - $f_{\rm late,layer}$: `0.0192` $\to$ **`0.0360`**
      - $\eta_{\rm wind}$: `2.53e-4` $\to$ **`4.35e-4`**
    - **Additional tests added:** H-rich (`N=9`) vs all H-free (`N=19`) MWU ($t_{\rm lb}\,p=5.49\times 10^{-5}$, $v_w\,p=3.88\times 10^{-5}$, $f_{\rm late}\,p=0.0182$); 3-group Kruskal–Wallis (`H=9, He=12, CO=6`: $t_{\rm lb}\,p=2.57\times 10^{-4}$, $v_w\,p=9.16\times 10^{-5}$, $f_{\rm late}\,p=0.0161$, vs previous `0.0083`); plus explicit sensitivity checks folding `PTF11qcj` into `C/O-rich (N=7)` (3-group KW $f_{\rm late}\,p=0.0540$) or `He-rich (N=13)` (H-vs-He $f_{\rm late}\,p=0.0825$, 3-group KW $p=0.0249$).
