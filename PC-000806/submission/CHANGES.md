# Revision Round 2 Log for PC-000806 (Issue #11888)

This document summarizes every change made in response to the two **Revision Round 2** reviewer requests on GitHub Issue `#11888` (comment of 2026-12-29T21:46:06Z), listing before-vs.-after claims, updated numbers, and every modified section in [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py). All Revision Round 1 fixes (Kreysing et al. 2026 14-tomogram cryo-ET $g(r)$ source-data bounds and $2.14\times$ HEALPix angular-bin balancing correction, withdrawal of the isolated-zigzag density match, and conditional Markov/SAXS presentation) remain intact.

---

## Revision Round 2 — Reviewer Request 1: Withdrawal of MINFLUX Density Claim Against Canonical 30-nm Fibers & Labelling-Plus-Detection Efficiency Audit

> *"1. Please withdraw or support the statement that MINFLUX densities rule out, or lie 2.7-4.6x below, canonical 30-nm fibres (Result item 1, 'Which open part' (d), section 1.4): the conversion takes the 80% probe coverage that Xie et al. give as a maximum and assumes every bound probe is localised, so the true DNA density can be higher. An independent calibration of labelling-plus-detection efficiency for these samples would settle it; otherwise the density should not be used as evidence against such fibres."*

### Literature & Physics Audit
- Directly inspected Xie et al. (2026, `PMC12875114`, NCBI PMC fullTextXML), its reference `[28]` (Loontiens et al., 1990, *Biochemistry* 29:9029–9039, `PMID 1702995`), and `Xiehong-usst/DNA-code`:
  - Xie et al. explicitly state that $34\text{ Mbp}/\mu\text{m}^3$ ($8.87\text{–}69.87\text{ Mbp}/\mu\text{m}^3$) is computed *"considering each probe molecule binds to 12 bp of AT-rich DNA and they cover 80% of the region of DNA at most [28]"*—an *in vitro* upper bound on Hoechst 33258 binding ($f_{\text{lab}} \le 0.80$; in Loontiens et al. 1990, tight nanomolar sites $K_d \approx 1\text{–}3\text{ nM}$ occur at ~1 site per 100 bp on calf thymus DNA while weaker sites extend into the micromolar range, whereas Xie et al. stain cells at $15\text{ nM}$).
  - Xie et al.'s Discussion explicitly confirms subsampling ($p_{\text{det}} < 1$): *"the 3D MINFLUX imaging did not cover the positions of all probes in our study, resulting in a subsampling of the chromatin structure"* and *"its blinking issue could underestimate nucleosome counts in chromatin structures."*
  - Neither Xie et al. (2026) nor any cited source provides an independent calibration of combined labelling-plus-detection efficiency $\eta = f_{\text{lab}} \cdot p_{\text{det}}$ in these U2OS cellular MINFLUX samples. Moreover, Xie et al.'s in vitro coverslip control `S16C` (`cl 3`: $\rho_{\text{loc}} = 19.97\text{ locs}/10^3\text{ nm}^3$, giving $239.6\text{ Mbp}/\mu\text{m}^3$ even at $\eta = 1.0$, $2.59\times$ `PDB 8XJV`) cannot transfer to cellular nuclei.
- Because $\rho_{\text{DNA}}^{\text{true}} = \frac{12\text{ bp}}{\eta}\,\rho_{\text{loc}}$ and $\eta = f_{\text{lab}} \cdot p_{\text{det}} \le 0.80$ (absent uncalibrated multi-blinking), assuming $\eta = 0.80$ ($15\text{ bp/loc}$) yields **only a conditional nominal lower bound** on true DNA density, never an upper bound.

### Exact Changes Made
1. **Withdrew all statements that MINFLUX densities rule out, or lie $2.7\text{–}4.6\times$ below, canonical 30-nm fibers** across:
   - `## Result` (item 1, final bullet)
   - `## Claim` (added uncalibrated cellular $\eta$ as explicit limitation `(iii)`)
   - `## Which open part` (item `(d)` and `What remains experimentally open`)
   - `## Derivation` (Sections 1.2 and 1.4, retitled *"1.4 Labelling-plus-detection efficiency audit: why MINFLUX densities cannot rule out canonical 30-nm fibers or establish an isolated-zigzag match"*)
   - `## Verification` (rows **1C** and **1E**)
   - `## Sources` (added directly opened **Loontiens et al., 1990**, `PMID 1702995`; added `PMC12423499` to Maeshima 2025)
   - `## Comparison with known results` (item 1)
2. **Replaced the withdrawn density argument with an explicit break-even efficiency diagnostic (computed and asserted in [verify.py](verify.py) Parts 1C & 1E):**
   - Reported raw localization densities first on Xie et al.'s 35 saved Fig. 2A cylinders ($\rho_{\text{loc}} = 1.706\text{ locs}/10^3\text{ nm}^3$ via $D_{\text{raw95}}$; $1.469\text{ locs}/10^3\text{ nm}^3$ via $R_{\text{grad}}$; Xie's nominal $34\text{ Mbp}/\mu\text{m}^3$ implies $2.267\text{ locs}/10^3\text{ nm}^3$) and explicitly labeled the $15\text{ bp/loc}$ values ($22.0, 25.6, 34.0\text{ Mbp}/\mu\text{m}^3$) as **nominal lower-bound DNA densities at $\eta = 0.80$**.
   - Computed exact break-even combined efficiencies $\eta_{\text{req}} = 12\,\rho_{\text{loc}} / \rho_{\text{DNA}}^{\text{30nm}}$ required to match canonical 30-nm fibers (`PDB 8XJV` $= 92.4\text{ Mbp}/\mu\text{m}^3$; `Scheffer 2011` $= 155.8\text{ Mbp}/\mu\text{m}^3$):
     - Xie reported median ($\rho_{\text{loc}} = 2.267\text{ locs}/10^3\text{ nm}^3$): **$\eta_{\text{req}} = 29.5\%$ (`PDB 8XJV`), $17.5\%$ (`Scheffer 2011`)**.
     - Saved Fig. 2A $D_{\text{raw95}}$ median ($\rho_{\text{loc}} = 1.706\text{ locs}/10^3\text{ nm}^3$): **$\eta_{\text{req}} = 22.2\%$ (`PDB 8XJV`), $13.1\%$ (`Scheffer 2011`)**.
     - Saved Fig. 2A $R_{\text{grad}}$ median ($\rho_{\text{loc}} = 1.469\text{ locs}/10^3\text{ nm}^3$): **$\eta_{\text{req}} = 19.1\%$ (`PDB 8XJV`), $11.3\%$ (`Scheffer 2011`)**.
   - Noted explicitly that the remaining MINFLUX critique rests purely on **$\eta$-independent geometric and Fourier-order results** (14/14 isotropic-sphere pipeline bias, low Fig. 2A aspect ratios, $0/19$ fixed-cell helical layer-line detections where $N_{\min} = 79\text{–}138$ depends strictly on observed count $N$ already surpassed by 11 clusters with $N = 195\text{–}681$, and live-cell shot-noise/Debye–Waller motion-blur limits).
   - Also computed $\eta_{\text{req}}$ against the isolated single-chain relaxed zigzag ($18.3\text{–}21.1\text{ Mbp}/\mu\text{m}^3$ for $p_{\text{stack}} = 0.20\text{–}0.45$): **$\eta_{\text{req}} = 128.9\%\text{–}148.3\%$** (vs. Xie $34$) and **$97.0\%\text{–}111.6\%$** (vs. Fig. 2A $D_{\text{raw95}}$), demonstrating that subsampling ($\eta < 0.80$) widens rather than closes the isolated-zigzag shortfall.

| Quantity / Statement | Previous Submission (Round 1) | Revised Submission (Round 2) |
| :--- | :--- | :--- |
| Canonical 30-nm fiber vs. MINFLUX density | Claimed MINFLUX densities "rule out" and lie "$2.7\text{–}4.6\times$ below" canonical 30-nm fibers | **Withdrawn:** MINFLUX density is not used as evidence against canonical 30-nm fibers without independent cellular calibration of $\eta = f_{\text{lab}}\cdot p_{\text{det}}$ |
| Interpretation of $15\text{ bp/loc}$ ($22.0\text{–}34.0\text{ Mbp}/\mu\text{m}^3$) | Treated as measured DNA packing density | Explicitly labeled **conditional nominal lower bound at $\eta = 0.80$** (absent multi-blinking); raw $\rho_{\text{loc}} = 1.469, 1.706, 2.267\text{ locs}/10^3\text{ nm}^3$ reported |
| Break-even efficiency $\eta_{\text{req}}$ for canonical 30-nm fibers (`8XJV` / `Scheffer`) | Not computed | **$17.5\%\text{–}29.5\%$** (Xie reported), **$13.1\%\text{–}22.2\%$** (Fig. 2A $D_{\text{raw95}}$), **$11.3\%\text{–}19.1\%$** (Fig. 2A $R_{\text{grad}}$) — verified in [verify.py](verify.py) Part 1E |
| Break-even efficiency $\eta_{\text{req}}$ for isolated relaxed zigzag ($p_{\text{stack}} = 0.20\text{–}0.45$) | Not computed | **$128.9\%\text{–}148.3\%$** (Xie 34) / **$97.0\%\text{–}111.6\%$** (Fig. 2A $D_{\text{raw95}}$) — confirms subsampling widens the isolated-zigzag shortfall |

---

## Revision Round 2 — Reviewer Request 2: Deletion of Uncomputed `<1% genome-wide` Claim

> *"2. Please derive or delete '<1% genome-wide' in the last row of the Result table: neither SOLUTION.md nor verify.py computes a genome-wide fraction or states what share of the genome the phased loci represent."*

### Literature Audit & Exact Changes Made
- Inspected Valouev et al. (2011, `PMC3212987`) and related genome-wide MNase-seq literature: while population-averaged MNase-seq maps bulk translational dyad positioning stringency (~20% of the genome at low 23% stringency in Valouev et al. 2011), neither MNase-seq nor current single-molecule cryo-ET directly quantifies the fraction of the human genome simultaneously satisfying single-molecule $10n$-bp consecutive linker quantization ($\Delta L = 10.46 k + \epsilon$, $\sigma_\epsilon = 1.5\text{–}2.0\text{ bp}$) and H1-saturated heterochromatic compaction.
- **Deleted `< 1% genome-wide`** cleanly from the last row of the `## Result` summary table in [SOLUTION.md](SOLUTION.md):
  - Retained only the derived and `verify.py`-asserted **within-locus** elastic fractions (**$0.99\%\text{–}5.84\%$** twist-only; **$0.038\%\text{–}0.25\%$** twist + radial) and explicitly stated in the last column that these loci are *"Not separately isolated in bulk cryo-ET/SAXS; within-locus twist + radial fraction ($0.038\%\text{–}0.25\%$) lies below bulk heterochromatin cryo-ET $g(r)$ 95% UB ($\le 1.4\%\text{–}5.1\%$); genome-wide share not computed (single-molecule share of $10n$-bp quantized H1-saturated loci unmeasured)."*
  - Added the matching explanatory sentence in `## Derivation` Section 2.1 (and brief mention in `## Claim` and `## Which open part`) and tightened explicit numerical assertions on both $\sigma_\epsilon = 1.5\text{ bp}$ and $2.0\text{ bp}$ phased-locus outputs in [verify.py](verify.py) Part 2B.

| Entry | Previous Submission (Round 1) | Revised Submission (Round 2) |
| :--- | :--- | :--- |
| Last row of `## Result` table, final column | `Compatible with data-derived cryo-ET g(r) 95% UB (<=1.4%–5.2%) and < 1% genome-wide` | **`<1% genome-wide` deleted:** `Not separately isolated in bulk cryo-ET/SAXS; within-locus twist + radial fraction (0.038%–0.25%) lies below bulk heterochromatin cryo-ET g(r) 95% UB (<=1.4%–5.1%); genome-wide share not computed (single-molecule share of 10n-bp quantized H1-saturated loci unmeasured)` |

---

## Verification & Hygiene Checks
- Updated `DATA_DIR` in [verify.py](verify.py) to use `Path(__file__).resolve().parent / "data"`.
- Verified [verify.py](verify.py) executes offline (stdlib + `numpy` + `scipy` only) with exit code `0` from both the repository root and the submission directory.
- Verified zero lingering occurrences of `2.7–4.6`, `rule out ... 30-nm`, or `<1% genome-wide` anywhere in [SOLUTION.md](SOLUTION.md) or [verify.py](verify.py).
