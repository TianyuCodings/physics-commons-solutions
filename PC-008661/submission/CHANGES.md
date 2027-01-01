# Revision Changes for PC-008661 (PC-8661, GitHub Issue #13084)

## Recommended Revised GitHub Issue Title
`[PC-8661] Partial result: Zero-life-fit blocked-BCS spillover hypothesis for small-crack growth-law onset in hot-section Ni superalloys, audited against traceable literature and independent da/dN tests`

*(Replaces previous title: `[PC-8661] Solution: Slip-band (BCS) spillover model for crack length at which small-crack growth law applies in Ni superalloys, no life fit; GMFE 1.53 on 11 cases`.)*

---

## Verbatim Reviewer Requests (Issue #13084, `Schuture`, 2026-12-29)

> Thank you for your submission. Please address the following points, then comment with `/recheck`:
>
> 1. Please correct the Group A values described as 11 directly measured benchmarks: for FGH96, Metals 15, 933 gives a single transition of about 150 µm (text and Fig. 9), not four specimen ranges spanning 120 to 200 µm; for Waspaloy, Brogdon and Rosenberger report replica crack lengths and long-crack Paris fits but no transition length of 100 to 220 µm; the GH4169 values are Zhu et al.'s approximate 10-grain-diameter rule; and the FGH4099 ranges are not tabulated, with the A-2 and B-4 growth-rate minima in Fig. 8 of Metals 15, 384 appearing near 0.38 and 0.32 mm, above your ranges. Please use only values traceable to the sources, say how each was obtained, and then recompute the error statistics and revise the title and summary.
> 2. Please test the onset criterion against measured da/dN independently of your predicted 2c_law: your section [6] output shows the stated law agreeing with the GH4169-HT1 point at 30 µm (ratio 1.01, well below the predicted 133 µm onset) but differing by 2.4 times at 480 µm, above the HT2 onset, and Zhu et al. report intergranular early growth in these specimens, outside your stated transgranular regime. If the data cannot show where the law starts to hold, please present the spillover length as an untested hypothesis.
> 3. Please correct the Chan (2003) comparison, which calls your own predicted a_law values measured continuum onset depths (verify.py section 2 divides the predicted a_law by the Chan size); either compare with measured lengths or describe these ratios as comparisons between two models.

---

## Point-by-Point Summary of Changes

### Response to Point 1: Purged Untraceable Benchmarks, Documented Primary-Source Provenance, Recomputed Statistics, and Revised Title & Summary

1. **FGH96 at $500\,^\circ\mathrm{C}$ (Zhao, Hu & Guo, *Metals* 15(9), 933, 2025b)**:
   - **Removed** the four fabricated per-specimen transition ranges (`120–170`, `150–180`, `130–180`, `150–200 µm`).
   - **Replaced** with the **single pooled transition length $\approx 150\ \mu\mathrm{m}$** stated in Section 3.3 (p. 9) and drawn as a single vertical dashed line in Fig. 9(a,b) across all specimens and stresses. Tabulated Table 3 first-observed replica lengths (`42–76 µm`) are cited separately.
   - All five individual slip/facet predictions (`G-2: 195`, `G-3: 268`, `B-1: 248`, `B-3: 339`, `B-5: 496 µm`, geometric mean `294 µm`) are reported honestly against the single `~150 µm` boundary (`1.96×` pooled; individual ratios `1.30×–3.31×`), highlighting the unresolved stress-scaling discrepancy.

2. **Waspaloy at $538\,^\circ\mathrm{C}$ (Brogdon & Rosenberger, *Superalloys 2008*, pp. 583–588)**:
   - **Removed completely** from the transition benchmark table because Brogdon & Rosenberger report **no** small-to-long transition length of `100–220 µm` (the previous range had improperly doubled fractographic initiation facet depths of `50–110 µm`).
   - Retained ONLY their directly tabulated data: Table 1 grain sizes/moduli, Table 2 sparse surface-replica lengths (`2c = 78 -> 706 µm` on Fine+ALA `06-131`; `192 -> 2063 µm` on Conv `06-014`), Table 3 long-crack C(T) Paris fits, and Table 4 life integrations (now tested independently in `verify.py` Section `[5d]`).

3. **GH4169 at $650\,^\circ\mathrm{C}$ (Zhu et al., *JMST* 35(8), 1607–1617, 2019)**:
   - **Relabeled explicitly** as Zhu et al.'s **empirical $\approx 10 d_a$ small-to-long transition rule** (`120, 480, 830 µm`, with Sec. 3.4 text also mentioning `~100` and `~500 µm` for HT1 and HT2), NOT independent per-specimen growth-law onset measurements.
   - **Explicitly flagged** that Zhu et al. (Secs. 3.3 & 3.5, Figs. 4, 11–14) report **intergranular early small-crack growth** in all three heat treatments and second-phase particle initiation in HT1—outside the transgranular slip-band regime of our model.

4. **FGH4099 at $500/700\,^\circ\mathrm{C}$ (Zhao, Hu & Guo, *Metals* 15(4), 384, 2025a)**:
   - **Removed** the untraceable ranges (`230–280`, `350–450`, `200–280 µm`).
   - **Replaced** with: (a) Table 2 directly tabulated first-observed surface crack lengths (`A-1: 40`, `A-2: 82`, `B-2: 90`, `B-4: 89 µm`), and (b) **pixel-digitized Fig. 8 growth-rate minima** calibrated on the plotted axes (first digitized points match Table 2 to $0.1\ \mu\mathrm{m}$): **`A-2: 375.3 µm` (`0.375 mm`), `B-2: 350.1 µm` (`0.350 mm`), `B-4: 336.7 µm` (`0.337 mm`)**—confirming the reviewer's observation near `0.38` and `0.32–0.34 mm`.
   - **Explicitly flagged** that both grain size $d$ and elastic $K_t$ are unreported in *Metals* 15, 384 (reporting the full 2D sensitivity bracket $d \in [20, 32]\ \mu\mathrm{m} \times K_t \in [2.50, 3.30]$ from Fig. 9 elastoplastic FEA peak stresses) and that Zhao et al. attribute these minima to **multi-crack shielding and coalescence**.

5. **Also audited and purged Group B**:
   - **Removed** all three unverified Lerch (1982) rows (`Wasp-CG lo/hi`, `Wasp-FG wavy`) because NASA CR-165497 could not be opened to verify primary numbers.
   - **Excluded** IN100 at $538\,^\circ\mathrm{C}$ (Li, Ashbaugh & Rosenberger 2004) from defect-free slip-band benchmarks because all 9 specimens initiated at pores/inclusions with $\{001\}$ microtextured facets.
   - Retained ONLY directly verified Stage I / first-barrier cross-checks: René 88DT $593\,^\circ\mathrm{C}$ subsurface CNA `25–50 µm` (Caton et al. 2004 Fig. 15; $d_{\mathrm{avg}} = 26\ \mu\mathrm{m}$ from Miao, Pollock & Jones 2008), Waspaloy RT first barrier `42.4–51.4 µm` (Boabaid 1994), and Tanaka & Akiniwa (2024) RT ferritic steel `a_1 = 22 µm` (Table 2, $\Delta\sigma_{w0} = 506\ \mathrm{MPa}$).

6. **Recomputed statistics, ablations, and revised title/summary**:
   - On the strictly traceable **7-entry proxy set** (`3` GH4169 `10d`, `1` pooled FGH96 `~150 µm`, `3` digitized FGH4099 Fig. 8 minima):
     - $\lambda_{\mathrm{3D}} = 1.366$ (FGH4099 nominal $d=25\ \mu\mathrm{m}, K_t=2.50$): **GMFE $= 1.36\times$**, max $1.96\times$ (FGH96 individual $1.30\times\text{–}3.31\times$).
     - Using GH4169 text `~100, ~500, 830 µm`: **GMFE $= 1.40\times$**.
     - Using FGH4099 FEA-implied $K_t = 2.90$ / $3.30$: **GMFE $= 1.55\times$** (max $1.96\times$) / **$1.73\times$** (max $2.34\times$).
     - Plane-stress limit $\lambda_c = 1.000$: **GMFE $= 2.07\times$** (max $2.81\times$).
   - Ablations, leave-one-alloy-out (LOAO) cross-validation, and 10,000-resample paired bootstrap 95% CIs on this 7-entry set (`Full`: `1.36×` [95% CI `1.20×–1.57×`, LOAO `1.37× / 1.28× / 1.47×`]; `S_eff=1`: `1.33×`, paired $\Delta = -0.026\times$ `[-0.242×, +0.203×]`; `Z_D,pl=0`: `1.31×`, paired $\Delta = -0.046\times$ `[-0.132×, +0.036×]`; `k_y=0`: `1.42×`, paired $\Delta = +0.067\times$ `[-0.010×, +0.120×]`) prove statistically that these 7 mixed proxy lengths cannot discriminate between mechanism variants.
   - Revised `# Title`, `## Result`, `## Claim`, and recommended GitHub issue title to remove all claims of "11 directly measured benchmarks" and "GMFE 1.53 validation", framing the contribution accurately as an analytical hypothesis plus primary-source audit.

---

### Response to Point 2: Independent $da/dN(a)$ Onset Tests and Honest Reframing as an Untested Hypothesis

Replaced the cherry-picked 5–6 point GH4169 check (`previous/verify.py` Section `[6]`) with **fixed crack-length bin tests completely independent of $2c_{\mathrm{law}}$** across ALL digitized points from all four datasets (`verify.py` Section `[5]`):

1. **GH4169 $650\,^\circ\mathrm{C}$ (Zhu et al. 2019 — ALL 90 digitized points vs. digitized Fig. 17 CT law $dc/dN = 6.280\times 10^{-11}(\Delta K)^{2.589}\ \mathrm{m/cyc}$)**:
   - **HT1 Crack 1-1** (21 pts, Fig. 9a, particle-initiated & intergranular): agrees within $2\times$ already at `29.7 µm` (`law/exp = 0.96`, well below `133 µm`), drops `556×` at `76.4 µm`, and has `2.1×` error at `987 µm`.
   - **HT2 Crack 1** (34 pts, Fig. 16a): matches within $2\times$ on `11/13` points in `50–200 µm` (below `329 µm`), then drops **`43.1×`** at a twin boundary at `416.3 µm` (above `329 µm`; `350–500 µm` bin GMFE $= 7.13\times$, `500–900 µm` GMFE $= 2.08\times$).
   - **HT2 Crack 4** (35 pts, Fig. 16b): matches at `79.9 µm` (`1.09`), then drops **`44.4×`** post-coalescence at `1142.2 µm` (`900–2000 µm` bin GMFE $= 7.79\times$, `0/8` within $2\times$).
   - Explicitly acknowledged Zhu et al.'s **intergranular early growth** in HT1–HT3 (and removed the previous false claim that $f = 0.5\ \mathrm{Hz} > 0.1\ \mathrm{Hz}$ guaranteed transgranular propagation).

2. **FGH96 $500\,^\circ\mathrm{C}$ (*Metals* 15(9), 933 Fig. 9 — ALL 102 slip/facet points vs. independent $2c \ge 600\ \mu\mathrm{m}$ fit)**:
   - Binned GMFE converges gradually (`2.55× -> 2.45× -> 1.97× -> 1.72× -> 1.53× -> 1.26×`) with small cracks growing *faster* than the long-crack extrapolation (`med law/exp = 0.39–0.56` below `250 µm`), and `B5-C1` (500 MPa) has its last $>2\times$ deviation at `184 µm` (`2.52×`), staying within $2\times$ for all 11 points in `215–1742 µm`, directly challenging the predicted rise to `496 µm` at 500 MPa.

3. **FGH4099 $500/700\,^\circ\mathrm{C}$ (*Metals* 15(4), 384 Fig. 8 — ALL 37 points)**:
   - Small cracks below `250 µm` grow `3–20×` faster than the long-crack fit (`law/exp = 0.05–0.30`), and `A-2` exhibits a `3.75×` dip at `375.3 µm` (above predicted `316 µm`).

4. **Waspaloy $538\,^\circ\mathrm{C}$ (Brogdon & Rosenberger 2008 Tables 2–4)**:
   - Reproduced all four Table 4 integrations to `0.1–0.4%`; integrating the Table 3 long-crack Paris law across Fine+ALA `06-131` from $2c = 78\ \mu\mathrm{m}$ to $706\ \mu\mathrm{m}$ yields `23,951` vs. `25,000` observed cycles (`ratio 0.96`; `28,618` vs. `29,404` to failure), well below predicted `155 µm`.

5. **Reframing**: Explicitly presented the spillover length $a_{\mathrm{law}} / 2c_{\mathrm{law}}$ throughout `SOLUTION.md` and `verify.py` as an **untested analytical hypothesis** whose sharp continuum-law onset is NOT confirmed by current replica $da/dN$ data, and specified the controlled transgranular single-crack replica + high-$R$ C(T) experimental protocol required to test it.

---

### Response to Point 3: Corrected Chan (2003) Comparison (Measured Lengths vs. Model-to-Model)

- Split `verify.py` Section `[2]` and `SOLUTION.md` Section 1 into two explicitly distinct comparisons:
  - **Section `[2a]` (Chan 2003 vs. traceable measured crack half-lengths)**: Compares $c_{\mathrm{Chan}} = 0.33\text{–}0.40\ \mathrm{nm}$ directly against 6 tabulated first-observed replica half-lengths (`28.5–96.0 µm` $\to 8.4\times 10^4\text{–}2.6\times 10^5\times$, $W_{\mathrm{fit}} = 168\text{–}530\ \mathrm{kJ/m^2}$) and 7 traceable transition/minimum half-lengths (`60.0–415.0 µm` $\to 1.7\times 10^5\text{–}1.2\times 10^6\times$, $W_{\mathrm{fit}} = 336\text{–}2324\ \mathrm{kJ/m^2}$).
  - **Section `[2b]` (Model-to-model comparison)**: Explicitly labels $a_{\mathrm{law}} / c_{\mathrm{Chan}} = 1.9\times 10^5\text{–}7.9\times 10^5$ as a **comparison between two models**, never referring to predicted $a_{\mathrm{law}}$ values as measured lengths.
- Also corrected the dimensional inconsistency in the previous Tanaka–Mura / Chan intermediate formula (which had copied Dönges et al. 2015's Eqs. 1–2 missing $d^{-4}$ factor).

---

### Additional Integrity & Bibliographic Corrections
- Corrected inaccurate author lists, titles, figure/table citations, and equation citations from the previous submission for **Zhao, Hu & Guo (2025a,b)** (FGH96 $d = 21\ \mu\mathrm{m}, \sigma_{0.2} = 1140\ \mathrm{MPa}$ in Sec. 2.1 p. 2), **Zhu et al. (2019)** (grain sizes & yield strengths in Table 3), **Brogdon & Rosenberger (2008)**, **Radners et al. (2026)** (Eqs. 1–5 and 16–19), **Caton et al. (2004, Fig. 15)** & **Miao, Pollock & Jones (2008)** (*Fatigue Crack Initiation in Nickel-based Superalloy René 88 DT at 593 °C*, $d = 26\ \mu\mathrm{m}$), **Liu et al. (2019)**, **Song et al. (2024)**, **Tanaka & Akiniwa (2024)** (Table 2 $\Delta\sigma_{w0} = 506\ \mathrm{MPa}$, 2D $Y = 1.00$ & semicircular $Y = 0.68$ cross-checks), and **Jiménez et al. (2019)**.
- Removed unverified numerical claims attributed to paywalled/inaccessible PDFs (`Li et al. 2018`, `Lerch 1982`, `Lerch et al. 1984`, `Ghonem & Zheng 1991`, `Telesman et al. 2017`, `Briffod et al. 2016`, `Sakaguchi et al. 2020`). Replaced the mean-stress derivation directly with the standard Smith–Watson–Topper (1970) factor $M_R = 1/(1-R)$ and used transparently labeled representative alloy-family $\gamma_{\mathrm{APB}}$ values (`110 mJ/m^2` for Waspaloy $\gamma'$).
- Clarified blocked-BCS mathematical precision (integrable logarithmic singularity of $B(t)$ at $|x|=a$ with vanishing $1/\sqrt{a-t}$ singularity; modulus-scaled crack-tip opening $\phi(a;c) = \frac{E'}{4}\mathrm{CTOD}$), added GH4169 uniform-$k_y$ (`1.34×`/`1.33×` GMFE) and FGH4099 fillet-radius (`r = 0.6–4.0 mm`) sensitivity checks to `verify.py`, ensured every line in `SOLUTION.md`'s stdout excerpt matches live `verify.py` output verbatim, and clearly separated `## Sources` into primary papers downloaded and inspected in full versus classic foundational frameworks verified via those opened sources.
