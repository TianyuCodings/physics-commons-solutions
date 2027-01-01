# Revision Summary for PC-008584 (Issue #15176)

This revision directly addresses all three reviewer requests on issue #15176 and incorporates critical primary-source code, physics, and citation corrections identified during a line-by-line second-round audit of every embedded equation and reference.

---

## Request 1: Matched-likelihood $3 \le z < 4$ vs. $z \ge 4$ comparison (or withdrawal of the $+1.6$ to $+1.7$ dex jump)

> *"1. Please redo the 3<=z<4 versus z>=4 comparison with the same likelihood ingredients on both sides, or withdraw the +1.6 to +1.7 dex jump: in verify.py (run_joint) the z<4 runs F18/F19 omit both the SHELLQs counts and the BHMF, although Result section 2 describes this as identical conditional selection modeling."*

### How addressed
- **Withdrawn** the $+1.60$ to $+1.70$ dex jump across $z \approx 4$ from `SOLUTION.md` and removed the unmatched `F1`/`F2` vs. `F18`/`F19` comparison from `verify.py`.
- **Added Suite 3B (`M1`–`M4L`) in `verify.py`** comparing $z \ge 4$ and $3 \le z < 4$ with **identical JWST-only conditional likelihood ingredients** on both sides (`use_shellqs=False`, `use_taylor_bhmf=False`), identical survey thresholds ($L_{\min}=43.8$ for JADES, $44.0$ for CEERS+RUBIES), consistent DPL SMF parameterization at $3.5<z<4.5$, and a widened prior box $\alpha_{10} \in [3.0, 9.0]$, $\beta\in[0.4, 2.6]$, $\sigma_y\in[0.10, 1.50]$.
- **Diagnosed why the previous jump appeared and transparently noted prior-box limits**: Without blind number-count and BHMF anchors, the JWST-only conditional likelihood $p(m_{\mathrm{o}}\mid s_{\mathrm{o}},\mathrm{det})$ exhibits an unbounded downward $(\alpha_{10}, \sigma_y)$ degeneracy ridge; even on $\alpha_{10}\in[3.0,9.0]$, the unanchored posteriors still abut the prior-box edges (`edge_lo=0.039` at $\alpha_{10}=3.0$ on `M2`, `edge_hi=0.044` at $\sigma_y=1.50$ on `M1`). Anchoring $z\ge 4$ with SHELLQs+BHMF while leaving $3\le z<4$ unanchored artificially pulled the $3\le z<4$ normalization down. We also report all four fixed-scatter ($\beta=1.0, \sigma_y=0.65$) diagnostic slices transparently.

### Old vs. New Numbers

| Comparison | Old Submission (Unmatched: `F1`/`F2` with SHELLQs+BHMF vs. `F19`/`F18` JWST-only) | Revised Submission (Matched JWST-only conditional likelihood on both sides, $\alpha_{10}\in[3.0,9.0]$, $\beta\in[0.4,2.6]$, $\sigma_y\in[0.10,1.50]$) |
|---|---|---|
| **All (JADES+CR)** | $\Delta\alpha_{10} = +1.70 \pm 0.80$ dex, $P(>0) = 0.975$ (with Li+25a at $z<4$) | **`M1` vs. `M2` ($N=55$ vs. $29$):** $\Delta\alpha_{10} = +1.80^{+1.50}_{-1.70}$ dex ($90\%$ CI $[-1.10, +4.00]$), $P(>0) = 0.842$<br>**`M1` vs. `M2L` (+Li25a, $N=45$):** $\Delta\alpha_{10} = +1.40^{+1.60}_{-1.70}$ dex ($[-1.40, +3.80]$), $P(>0) = 0.791$ |
| **Non-LRD (JADES+CR)** | $\Delta\alpha_{10} = +1.60^{+0.77}_{-0.70}$ dex, $P(>0) = 0.991$ (with Li+25a at $z<4$) | **`M3` vs. `M4` ($N=29$ vs. $25$):** $\Delta\alpha_{10} = +0.50^{+1.80}_{-1.80}$ dex ($[-2.40, +3.30]$), $P(>0) = 0.600$<br>**`M3` vs. `M4L` (+Li25a, $N=41$):** $\Delta\alpha_{10} = +0.10^{+1.70}_{-1.80}$ dex ($[-2.60, +2.90]$), $P(>0) = 0.519$ |
| **Fixed $(\beta=1.0,\sigma_y=0.65)$ diagnostic (all 4 pairs)** | Not tested | All J+CR: $+1.90$ ($P=1.000$); All +Li25a: $+1.40$ ($P=1.000$); Non-LRD J+CR: $+1.70$ ($P=0.993$); Non-LRD +Li25a: $+0.80$ ($P=0.928$) |

---

## Request 2: Qualify slope and local-offset conclusions given `F7`/`F8`/`F11`/`F12` and Suite 5's $+0.38$ dex bias

> *"2. Please qualify the slope and local-offset conclusions: your F7, F8, F11 and F12 runs give P(beta<1.61) of only 0.52 to 0.88, and your Suite 5 mock with a Greene-like truth is biased by +0.38 dex in alpha10, comparable to the +0.54 dex offset. State them as conditional on those choices or show why these cases can be discounted."*

### How addressed
1. **Diagnosed the Suite 5 prior-truncation bias mathematically and numerically (`verify.py` Suite 5 & Suite 3A `F1w`/`F2w`)**:
   - The fiducial log-uniform prior on $(p_{\mathrm{QSO}}, f_{\mathrm{BL}}) \in [0.002, 0.05] \times [0.01, 0.50]$ has prior medians $(0.010, 0.071)$ — $3\text{--}3.5\times$ below the Greene-like mock truth $(0.030, 0.25)$ — and hard-truncates the high-$(p_{\mathrm{QSO}}, f_{\mathrm{BL}})$ / low-$\alpha_{10}$ half of the likelihood ridge.
   - Widening the log-uniform upper bounds to $[0.002, 0.20] \times [0.01, 1.00]$ or using a linear-uniform prior on $[0.002, 0.05] \times [0.01, 0.50]$ cuts the Suite 5 real-$N$ `G20-like` $\alpha_{10}$ bias from **$+0.33$ dex down to $+0.06$ / $+0.03$ dex** (raising $\alpha_{10}$ 68%-CI coverage from $5/8$ to $7/8\text{--}8/8$), and in a corrected true $5\times$ large-$N$ check (fixing a `scale_v` bug in the original Suite 5 large-$N$ mock) cuts `log_wide` $\alpha_{10}$ bias to **$-0.01$ dex**.
2. **Applied the same prior tests to the real data (`F1w`, `F2w`, `F7`, `F7nl`, `F8nl`, `F12nl`, `F13s`) on widened $(\beta, \sigma_y)$ grids and qualified the local-offset conclusion**:
   - We explicitly state that **no unconditional positive normalization offset above Greene et al. (2020) at $M_* = 10^{10}\,M_\odot$ is established for the full sample**: while `F1` gives $\alpha_{10}=7.40^{+0.40}_{-0.50}$ ($P(\alpha_{10}>6.66)=0.948$), the bias-reduced priors lower $\alpha_{10}$ toward Greene et al. (2020) — `F1w` gives $7.10^{+0.60}_{-0.70}$ ($P(>6.66)=0.713$) and `F7` gives $6.90^{+0.40}_{-0.30}$ ($P(>6.66)=0.836$) — and removing the BHMF (`F8`) gives $6.40^{+1.00}_{-0.70}$ ($P(>6.66)=0.403$).
   - By contrast, the **upper bound** excluding universal $10\text{--}100\times$ overmassiveness (`Pacucci+23` $\alpha_{10}=8.17$, `Jones+25` $\alpha_{10}=8.50$) remains robust across all full-$z\ge 4$ standard-ERDF variants including `F1w`, `F2w`, `F7`, and `F8`: $\alpha_{10}\le 7.90$ at $95\%$ CI ($P(\alpha_{10}<8.17)\ge 0.999$).
3. **Explicitly qualified the slope-flattening conclusion, removed $\beta=2.0$ grid clipping, and added an empirical ERDF diagnostic**:
   - Widened the slope grid from $\beta\in[0.4, 2.0]$ to $[0.4, 2.6]$ so high-slope tails in `F8`, `F11`, and `F12` are not artificially truncated. All `F1w`, `F7`, `F8`, `F11`, `F12`, and `F13s` posteriors and $P(\beta<1.61)$ values are now presented directly in the main Result table and text.
   - Added an observational ERDF check in Suite 3A showing that `F12` ($\mu_\lambda=-0.5$) overpredicts observed JADES $z\ge 4$ Eddington ratios (predicted mean $-0.53$ vs. observed $-1.00 \pm 0.07$, $+0.46$ dex excess; `F11` $+0.33$ dex; `F1` $+0.14$ dex), while transparently noting that SHELLQs quasars have observed mean $-0.41 \pm 0.15$ and that removing the BHMF (`F8`, $P(\beta<1.61)=0.524$) eliminates evidence for slope flattening on the full sample.
   - Stated explicitly that slope flattening ($\beta < 1.61$) for the full sample is **conditional** on including the Taylor et al. (2025) BHMF and adopting the Wu et al. (2022) ERDF, while noting stronger stability ($P(\beta<1.61)=0.899\text{--}0.999$) in the Non-LRD subsample (conditional on excluding LRDs).

### Old vs. New Numbers

| Metric / Variant | Old Submission | Revised Submission (with fixed DPL SMF, parent SHELLQs volume, and widened $\beta\in[0.4,2.6]$ grid) |
|---|---|---|
| **Suite 5 `G20-like` real-$N$ $\alpha_{10}$ bias** | `+0.38` dex (`log [0.05,0.50]`, 58% cov) | `+0.33` (`log [0.05,0.50]`, 58%) $\to$ **`+0.06` dex** (`log [0.20,1.00]`, 67%, $7/8$ on $\alpha_{10}$) & **`+0.03` dex** (`lin [0.05,0.50]`, 67%, $8/8$ on $\alpha_{10}$) |
| **Suite 5 `G20-like` large-$N$ $\alpha_{10}$ bias** | `+0.19` dex (2 seeds, `sh_cnt/scale_v` bug) | **`-0.01` dex** (`log [0.20,1.00]`, true $5\times$ volume/BHMF precision, 4 seeds) |
| **Real All $z\ge 4$ $\alpha_{10}$ & $P(\alpha_{10}>6.66)$** | Reported `F1`: $7.20^{+0.50}_{-0.60}$ (`+0.54` dex offset) | Reported `F1` ($7.40$, $P=0.948$), **`F1w` ($7.10^{+0.60}_{-0.70}$, $P=0.713$)**, **`F7` ($6.90^{+0.40}_{-0.30}$, $P=0.836$)**, **`F8` ($6.40^{+1.00}_{-0.70}$, $P=0.403$)** |
| **Real All $z\ge 4$ $P(\beta<1.61)$** | Highlighted `F1` ($0.951$) & `F2` ($0.993$) | Explicitly qualified with `F1` ($0.992$), `F1w` ($0.961$), `F7` ($0.992$), `F13s` ($0.966$), `F11` ($0.906$), `F12` ($0.772$), `F8` ($0.524$) |
| **Systematic Envelope (90% union $\alpha_{10}$)** | $[5.70, 8.20]$ (14 variants, excluded `F7`) | **$[5.20, 8.20]$** (21 variants including `F1w`, `F2w`, `F7`, `F7nl`, `F8nl`, `F12nl`, `F13s`) |

---

## Request 3: Withdraw or demonstrate that Ziparo et al.'s $\sigma_\beta = 0.06$ is driven by their priors

> *"3. Please withdraw or demonstrate the statement in 'Comparison with known results' that Ziparo et al.'s slope error of 0.06 is driven by their priors: your own reimplementation with their priors (Audit 1c) gives 0.17."*

### How addressed
- **Withdrawn** the incorrect statement that Ziparo et al.'s stated priors ($\alpha_0 \sim \mathcal{N}(-4.0, 2.0^2)$, $\beta \sim \mathcal{N}(1.1, 0.3^2)$) produce their published slope error of $\sigma_\beta = 0.06$.
- **Demonstrated rigorously in `verify.py` (`Audit 1c`) and `SOLUTION.md` (Derivation §1.2 & Comparison)** two separate quantitative facts:
  1. What Ziparo et al.'s **stated text priors** ($\sigma_{\alpha_0}=2.0, \sigma_\beta=0.3$) actually do in Eq. (8): they contract $\sigma_\beta$ by $\sim 2\times$ from flat-prior $0.33\text{--}0.35$ down to **$0.17$** and shift $\beta$ from $1.52\text{--}1.62$ down to **$1.14\text{--}1.16$** (with $\alpha_0 = -4.00\text{--}-4.20 \pm 1.68\text{--}1.71$).
  2. Why their published $\sigma_\beta = 0.06$ and $\sigma_{\alpha_0} = 0.50$ **cannot** arise from Eq. (8) with their stated $\sigma_{\alpha_0} = 2.0$ prior: for $N=40$ untruncated Gaussian data with $(\sigma_{\alpha_0}=2.0, \sigma_\beta=0.3, \sigma_{\sigma_\perp}=0.7)$, the 3D orthogonal Hessian of Eq. (8) requires $\sigma(\alpha_0) \ge 1.21$ and $\sigma(\beta) \ge 0.131$ (2D vertical Fisher bound: $\ge 1.24$ and $\ge 0.135$), and replicating their Appendix A mock recovery tests ($N=50$ KH13/RV15) with $\sigma_{\alpha_0}=2.0$ gives $\sigma(\alpha_0) = 1.28\text{--}1.56$ and $\sigma(\beta) = 0.120\text{--}0.141$. By contrast, substituting $\sigma_{\alpha_0}=0.50$ reproduces both $\sigma(\alpha_0) = 0.48\text{--}0.50$ and $\sigma(\beta) = 0.046\text{--}0.060$ across JADES ($N=27, 31$) and both Appendix A mocks — matching Ziparo et al.'s Figs. 5, A.1, and A.2 ($\alpha_0=-4.04\text{ to }-4.06$ with $1\sigma$ half-widths $0.47\text{--}0.51$, $\sigma_\beta=0.05\text{--}0.06$). Without access to their unpublished code, this is stated neutrally as an unresolved discrepancy between their stated text priors and published posteriors.

### Old vs. New Statements & Numbers

| Aspect of Ziparo+26 Audit | Old Submission | Revised Submission |
|---|---|---|
| **Claim about $\sigma_\beta = 0.06$** | Claimed $\sigma_\beta=0.06$ is driven by Ziparo+26's stated priors | **Withdrawn**; showed stated priors give $\sigma_\beta = 0.17$ ($\sigma_{\alpha_0}=1.68\text{--}1.71$) and untruncated $N=40$ bounds require $\sigma_{\alpha_0} \ge 1.21$, $\sigma_\beta \ge 0.131$ (3D orthogonal Hessian) / $\ge 1.24, \ge 0.135$ (2D Fisher) |
| **Appendix A mocks ($N=50$)** | Not tested | KH13 & RV15 mocks: stated $\sigma_{\alpha_0}=2.0 \implies \sigma_\beta = 0.120\text{--}0.141$; $\sigma_{\alpha_0}=0.50 \implies \sigma_{\alpha_0}=0.48\text{--}0.49, \sigma_\beta = 0.046$ (matching published Figs. A.1–A.2) |
| **Equation & figure citations** | Cited as "Eq. (6)" | Corrected to **Eq. (8)** and **Figs. 5, A.1, and A.2** of `arXiv:2603.04358` |

---

## Additional Code, Physics & Primary-Source Fixes from Second-Round Audit

1. **Shuntov et al. (2025, `arXiv:2410.08290`, Eq. 4) DPL SMF normalization bug fixed**: Removed an erroneous extra `math.log(10.0)` factor from `phi_smf_dpl` in `verify.py` (Single/Double Schechter Eqs. 2–3 carry $\ln(10)$, whereas DPL Eq. 4 does not). Verified directly against Shuntov et al. Table G.1 integrated $\log_{10}\rho_*$ (now matching to $\le 0.05$ dex across $3.5<z<7.5$), Roberts et al. (2026) Table 3 (`Pacucci+23` $5.08$ vs $5.04$; `Li+25b` $4.25$ vs $4.21$), and elimination of the artificial $0.30$ dex DPL-vs-Schechter discrepancy (`F1`/`F3` and `F2`/`F4` now agree within $\le 0.10$ dex).
2. **SHELLQs survey volume `V_SHELLQS` fixed**: Replaced the narrow Cycle-1 target shell $6.18\le z\le 6.40$ ($1.207\,\mathrm{cGpc}^3$, previously misstated as $0.640\,\mathrm{cGpc}^3$ in `SOLUTION.md`) with the parent Matsuoka et al. (2018) SHELLQs QLF shell $5.7\le z\le 6.5$ over $650\,\mathrm{deg}^2$ ($V_{\mathrm{SHELLQs}} = 4.485\,\mathrm{cGpc}^3$; Wu et al. 2022 Sec. 2.1, Silverman et al. 2025 Sec. 3), matching Silverman et al. Fig. 3c QLF and improving Suite 2 validation to $\alpha_{10.48}=7.46^{+0.70}_{-0.58}$ (pub $7.38$), $\sigma_y=0.74^{+0.20}_{-0.24}$ (pub $0.80$), and $\langle p_{\mathrm{QSO}}\rangle = 0.023$ (pub $0.023$; KH13-forced $0.007$ vs $0.006$).
3. **Suite 4 Geris et al. (2025) truncated conditional $\mathrm{FWHM}^2$ fix**: Replaced the unconditional log-normal $\mathrm{FWHM}^2$ expectation with the exact conditional moment $\mathbb{E}[\mathrm{FWHM}^2\mathbf{1}_{\text{non-det}}\mid m,L]$ enforcing $\mathrm{FWHM}<1000\;\mathrm{km\,s}^{-1}$ for $L\ge 43.8$, bringing predicted stack widths into $1\sigma$ agreement with Geris et al. Table 2 ($1191/1097\;\mathrm{km\,s}^{-1}$ vs. observed $1000^{+162}_{-135}$ and $1012^{+164}_{-145}\;\mathrm{km\,s}^{-1}$).
4. **Equation, table, attribution & source-bijection fixes**:
   - Corrected primary-source equation/table/figure citations verified directly against the downloaded arXiv LaTeX sources: Pacucci et al. (2023) Eq. (5) ($\sigma_y\approx 0.70$ dex, reported as $0.69$ dex), Ziparo et al. (2026) Eq. (8) and Fig. 5 (replacing Fig. 4), Shuntov et al. (2025) Table G.1, Ding et al. (2025) Table 6, Li et al. (2025a) Tables 2 & 3, Taylor et al. (2025) Table 3, Geris et al. (2025) Tables 2 & 4 & Sec. 9, Roberts et al. (2026) Table 3, Greene et al. (2020) Supplemental Table, Arita et al. (2023) $1.9\pm 0.8\%$ vs Eilers et al. (2024) $0.4^{+1.2}_{-0.3}\%$, and SHELLQs H$\beta$ virial scaling $\bar{w}=0.5m-0.25L+10.8$ (Li et al. 2025b Eq. 1 / Silverman et al. 2025 Sec. 2.2, removing the erroneous Mg II / Vestergaard & Osmer 2009 attribution).
   - Corrected spectroscopic broad-line AGN fraction attributions ($\sim 5\%$ Harikane+23, $\gtrsim 6\%$ Juodžbalis+25, $\sim 10\%$ Maiolino+24, $\gtrsim 17\%$ Li+25a) and ensured strict 1-to-1 bijection across all 26 opened sources in `## Sources` and body text.
5. **Lossless separable 2D quadrature contraction**: Refactored Suite 3 and Suite 5 to reuse shared `(beta, sig_y)` kernels via mathematically identical separable contractions (verified to $<2\times 10^{-15}$ relative difference), cutting cold single-threaded runtime from $169\;\mathrm{s}$ down to **$122\;\mathrm{s}$** even on the $1.5\times$ larger widened $(\beta, \sigma_y)$ grids.
