# Revision Summary (`CHANGES.md`) — PC-000776 (Issue #11599 Revision Round 2)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in direct response to the two expert reviewer requests on [Issue #11599](https://github.com/OpenRSI-Foundation/physics-commons/issues/11599) (`pc-intake:revision-2`), and provides verbatim, untruncated drop-in replacements for syncing the live GitHub issue title, body, and linked materials.

---

## GitHub Issue & Materials Sync Instructions (for publisher)

The live GitHub Issue #11599 title and several body fields (`Which open part does this address?`, `Earlier submissions this builds on`, `Sources used`, plus truncation of `Result` at 3,500 chars) were NOT synced during Revision 1. **Before commenting `/recheck`, please update EVERY field below:**

### 1. Updated Issue Title (replaces stale `"sharpening Yeates and Hornig (2026) by 10x to 974x"`)
```text
[PC-776] Solution: 3D Woltjer–Taylor free-energy dual, spectral bounds beyond MacTaggart (2025), Cartesian-box Arnol'd bound, and multi-height coronal diagnostics
```

### 2. Verbatim Drop-In Replacement for `### Which open part does this address?` (1,474 chars — fits `< 1,500`-char cap with zero truncation; identical to `SOLUTION.md` `## Which open part`)
```markdown
PC-000776 (Caspi+23, `arXiv:2305.17146`, Sec. 2.1.1) asks how coronal free energy is stored in 3D, what constrains its release, and how it partitions across heating, CMEs, and particles. We address four open gaps:

1. **Bounds beyond MacTaggart (2025) & box Arnol'd problem:** Inverting MacTaggart (2025, `doi:10.1007/s11038-025-09578-8`, Eqs. 18–19) yields $W_{\rm MT25}$ from minimal $\mathbf{a}_p$. We add strictly sharper dual bounds ($W_{\rm sym}, W_{\rm spec}^{(2)}$), a 3D SPD Woltjer–Taylor solver, and the first box Arnol'd bound $C_{\rm box}$ with two-solver $\lambda_1(V)$ (Yeates & Hornig 2026, Sec. VI).
2. **Conditional release bounds:** We prove $\Delta E_{\rm WT}/E_f\ge\mathcal{L}_H f_H$ unconditionally, while $\Delta E_{\rm WT}/E_f\le\mathcal{L}_H(2f_H-f_H^2)$ requires $\alpha\Phi_p'(\alpha)\ge 0$ ($H_R H_J^*\ge 0$; e.g., $H_R\kappa_p\ge 0$ or even $\Phi_p$), with a unit-cube counterexample.
3. **Finite-box stress & multi-height magnetometry:** Finite-box Minkowski bound retaining $F_z^{\rm ext}$ (rigorous DeRosa+15 percentages withdrawn) and toroidal/Fisher bounds explaining Jarolim+24.
4. **Flare/CME closure limits & catalogs:** Side-by-side audit of a calibrated two-channel closure vs. Thalmann+25, Moraitis+25, and Emslie+12 ($+4.9$–$9.9$ pp eruptive overprediction) plus Emslie/Aschwanden offsets.

*Still open:* Routine 3D coronal magnetometry, acceleration microphysics, $F_z^{\rm ext}$ on NLFFF cubes, and ab initio MHD release fractions.
```

### 3. Verbatim Drop-In Replacement for `### Earlier submissions this builds on` (2,441 chars — fits `< 2,500`-char cap with zero truncation; identical to `SOLUTION.md` `## Comparison with known results`)
```markdown
0. **Prior submissions:** None beyond earlier drafts of Issue #11599. Revisions 1–2 address all review points: MacTaggart (2025) credit for $\mathbf{a}_p, W_{\rm MT25}$, Thm. 1.4's $\alpha\Phi_p'(\alpha)\ge 0$ condition + counterexample, finite-box $F_z^{\rm ext}$ (DeRosa+15 rigorous percentages withdrawn), flare/CME discrepancy audit (eruptive-reconciliation withdrawn), and issue sync.

1. **Helicity bounds (MacTaggart 2025; Yeates & Hornig 2026):** MacTaggart (2025, `doi:10.1007/s11038-025-09578-8`, Eqs. 14–19) proved minimal $\mathbf{a}_p$ and $|H_R|\le\|\mathbf{B}_J\|^2/\lambda_1+2\|\mathbf{a}_p\|\|\mathbf{B}_J\|$; its inversion $W_{\rm MT25}$ gives the $11.7$–$17.2\times$ ($r_0/r_1=0.40$) and $407.7$–$845.9\times$ ($0.05$) gains over Yeates & Hornig's $W_3$. Our new advances: exact SPD WT dual (Thm. 1.1); strictly sharper $W_{\rm sym}$ ($1.155$–$1.249\times$ over $W_{\rm MT25}$, $95.9$–$99.1\%$) and $W_{\rm spec}^{(2)}$ ($1.384\times$ over $W_{\rm MT25}$ on Low & Lou, $95.25\%$ of WT, closing $84.76\%$); and the first box Arnol'd bound $C_{\rm box}$ (Thm. 1.3, Yeates & Hornig Sec. VI) with $\lambda_1([0,1]^3)=7.51885\pm 0.00010$.

2. **Release bounds (Pariat+17; Gupta+21; Thalmann+25; Moraitis+25):** Pythagorean $H_{PJ}$ split, unconditional $\Delta E_{\rm WT}/E_f\ge\mathcal{L}_H f_H$, and $\Delta E_{\rm WT}/E_f\le\mathcal{L}_H(2f_H-f_H^2)$ **iff $\alpha\Phi_p'(\alpha)\ge 0$** ($H_R H_J^*\ge 0$; e.g., $H_R\kappa_p\ge 0$ or even $\Phi_p$; unit-cube violation $0.75116>0.75000$ at $f_H=0.5$).

3. **Boundary stress & multi-height observations (DeRosa+15; Jarolim+24):** Thm. 2.1 retains $F_z^{\rm ext}$ (rigorous DeRosa+15 percentages withdrawn: unmeasured $F_z^{\rm ext}$, $51.4$–$54.8\%$ area mismatch); Thm. 2.2 explains Jarolim+24 ($70.27\%$ toroidal share, $5.9$–$70.4\times$ Fisher gain, $3.1$–$12.6\times$ variance collapse).

4. **Flare/CME partitioning (Thalmann+25; Moraitis+25; Emslie+12; Aschwanden+16/17; Warmuth & Mann 2020):** We withdraw the claim that the two-channel closure reconciles the eruptive datasets: confined agreement ($5.45\%$) is calibrated, eruptive M5+ means ($13.3\pm 5.0\%, 12.2\pm 1.8\%$) are overpredicted by $+4.9$–$9.9$ pp ($+1.0$–$5.5\sigma$), and Emslie's CME fraction needs $f_H\approx 0.20$ ($\sim 30\%$ release). Separately, Emslie/Aschwanden diagnostics quantify normalization ($3.49\times$), cutoff ($\delta=5.04, e_c\ge 10.5$ keV), and cooling ($12.50\times$) offsets.
```

### 4. Publisher Sync Checklist (All Issue & Repository Fields)
- [ ] **Issue Title:** Replace with Section 1 above (removes `"sharpening Yeates and Hornig (2026) by 10x to 974x"`).
- [ ] **`### Which open part does this address?`:** Replace verbatim with Section 2 above (1,474 chars; untruncated).
- [ ] **`### Earlier submissions this builds on`:** Replace verbatim with Section 3 above (2,441 chars; untruncated; removes `W_opt`, `11.7x--19.9x` / `408x--974x` claimed as ours, withdrawn MacTaggart description, and unqualified $[\mathcal{L}_H f_H, \mathcal{L}_H(2f_H-f_H^2)]$).
- [ ] **`### Result`:** Replace verbatim with `SOLUTION.md`'s updated `## Result` (3,485 chars — fits `< 3,500`-char cap completely untruncated, including the full 6-row predicted-vs.-observed flare/CME discrepancy table!).
- [ ] **`### Claim`:** Confirm `improvement of the published record`.
- [ ] **`### Sources used`:** Replace with `SOLUTION.md`'s updated `## Sources` (now includes **MacTaggart 2025**, `doi:10.1007/s11038-025-09578-8`, and **Low & Lou 1990**, `doi:10.1086/168541`, fixes `Lindberg, S.`, fixes previously swapped author lists on `1907.01179` [Thalmann, Linan, Pariat, & Valori] and `1910.06563` [Thalmann, Moraitis, Linan, et al.], and lists Aschwanden 2017 Paper VI `1704.01993` as single-author).
- [ ] **`### Materials`:** Update pinned GitHub commit URL to the Round-2 commit containing revised `SOLUTION.md`, `verify.py`, `CHANGES.md`, and fresh `verify_output.txt`.
- [ ] **`PC-000776/README.md` (materials repository):** Sync title and summary to match the updated title above and remove any remaining mentions of `10x to 974x`, `W_opt`, or flare/CME eruptive reconciliation.

---

## Point 1 — Flare/CME Closure Discrepancy vs. Observed Eruptive-Flare Averages

### Reviewer Critique
> The flare/CME closure does not match the eruptive-flare averages it cites: your Module 5c table predicts a total free-energy release of 20.3% at f_H = 0.115 and 22.1% at f_H = 0.130, against observed means of 13.3 ± 5.0% (Thalmann et al. 2025, arXiv:2501.05116) and 12.2 ± 1.8% (Moraitis and Thalmann 2025, arXiv:2509.19864), and using the exact Low and Lou curve plus your 5.45% reconnection term still gives about 18% and 20%. Please show predicted and observed values side by side in the Result, and either withdraw the claim that the closure reconciles these datasets or restate it with this discrepancy, noting that the confined-flare agreement comes from calibration and that the match with the Emslie CME fraction uses f_H of about 0.20, where the model releases about 30%.

### How Addressed
1. **Direct Verification of Primary Observational Literature:**
   - Directly opened and verified `arXiv:2501.05116` (Thalmann et al. 2025, Sec. 3.3 & 3.4: $S_{\rm major}$ eruptive mean $|\eta_{E_{\rm F}}| = 13.3 \pm 5.0\%$ at $|\eta_{H_{\rm V}}| = 11.5 \pm 5.0\%$; confined mean $5.2 \pm 2.5\%$ at $1.4 \pm 1.9\%$; X-class eruptive subset $\approx 20\text{--}30\%$), `arXiv:2509.19864` (Moraitis & Thalmann 2025, Sec. 4 & Table 1: $S_{\rm major}$ eruptive mean $-12.2 \pm 1.8\%$ [median $-13.7\%$, IQR $16.3\%$] at $\eta_{H_{\rm r}} = -13.0 \pm 2.8\%$; confined mean $-5.7 \pm 2.1\%$ [median $-6.5\%$] at $-2.3 \pm 1.3\%$), and `arXiv:1209.2654` (Emslie et al. 2012, Tables 1 & 3 & Sec. IV: 23 complete SEEs geometric mean $E_{\rm CME}/E_{\rm free} = 19.7\%$, $E_{\rm bol}/E_{\rm free} = 6.7\%$, $(E_{\rm CME}+E_{\rm bol})/E_{\rm free} = 28.6\%$, median $37.8\%$; top $\sim 0.5\%$ largest CMEs; $f_H$ not measured).
2. **Side-by-Side Predicted vs. Observed Table Directly in `## Result` & Upgraded `verify.py` Module 5c:**
   - Computed and asserted every predicted, observed, and discrepancy value (both quadratic approximation at $N=64$ $\mathcal{L}_H = 0.68310$ and exact 3D Low & Lou WT curve at $N=48$ + $5.45\%$ reconnection term, verifying $N=48\to 64$ scaling shift $\le 0.039\text{ pp}$):
     - **Confined baseline ($f_H = 0.000$):** $5.45\%$ (both models) vs. observed $5.2\pm 2.5\%$ / $5.7\pm 2.1\%$ — **explicitly stated as coming from calibration** to the confined midpoint ($\zeta_{\rm rec} = 0.1720$), not an out-of-sample prediction.
     - **Thalmann et al. (2025) confined mean ($f_H = 0.014$):** $7.35\%$ (quad; $+2.15\text{ pp}, +0.86\sigma$) / $7.05\%$ (exact LL; $+1.85\text{ pp}, +0.74\sigma$) vs. observed $5.2 \pm 2.5\%$.
     - **Moraitis & Thalmann (2025) confined mean ($f_H = 0.023$):** $8.56\%$ (quad; $+2.86\text{ pp}, +1.36\sigma$) / $8.07\%$ (exact LL; $+2.37\text{ pp}, +1.13\sigma$) vs. observed $5.7 \pm 2.1\%$ (median $6.5\%$).
     - **Thalmann et al. (2025) eruptive mean ($f_H = 0.115$):** **$20.26\%$** (quad; **$+6.96\text{ pp}, +1.39\sigma$**) and **$18.24\%$** (exact LL; **$+4.94\text{ pp}, +0.99\sigma$**) vs. observed **$13.3 \pm 5.0\%$**.
     - **Moraitis & Thalmann (2025) eruptive mean ($f_H = 0.130$):** **$22.06\%$** (quad; **$+9.86\text{ pp}, +5.48\sigma$**) and **$19.85\%$** (exact LL; **$+7.65\text{ pp}, +4.25\sigma$**) vs. observed **$12.2 \pm 1.8\%$** (median $13.7\%$).
     - **Emslie et al. (2012) 23 complete major SEEs ($f_H$ unmeasured; evaluated at $f_H = 0.200$):** **$30.04\%$** total release ($E_{\rm CME} = 18.44\%$ [$16.0\text{--}20.9\%$], $E_{\rm CME}/E_{\rm bol} = 3.38$) in the quadratic model and **$27.16\%$** ($E_{\rm CME} = 16.28\%$ [$14.1\text{--}18.5\%$], $E_{\rm CME}/E_{\rm bol} = 2.99$) on the exact LL curve, vs. observed $E_{\rm CME}/E_{\rm free} = 19.7\%$, $E_{\rm bol}/E_{\rm free} = 6.7\%$, $(E_{\rm CME}+E_{\rm bol})/E_{\rm free} = 28.6\%$ (median $37.8\%$).
3. **Explicit Withdrawal of Eruptive-Dataset Reconciliation Claim & Physical Explanation:**
   - **Withdrew** the claim (across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`) that the two-channel closure reconciles Thalmann et al. (2025), Moraitis & Thalmann (2025), and Emslie et al. (2012).
   - Identified the four physical/modeling causes of the $+4.9\text{--}9.9\text{ pp}$ overprediction (high single-geometry Low & Lou $\mathcal{L}_H = 0.683$ vs. typical eruptive ARs [matching M5+ means with fixed $5.45\%$ reconnection corresponds to effective $\mathcal{L}_H = 0.362$ / $0.278$, cf. Gupta+21 eruptive ARs in Module 3e]; assumption of complete rather than partial relaxation onto the post-CME WT floor; additive independence of $\Delta E_{\rm rec}$ from $f_H$; and 1-hr pre/post averaging on 2-hr smoothed NLFFF series + M5–M9 vs. extreme X-class sample differences).
   - Clearly separated this phenomenological closure discrepancy from the verbatim catalog-normalization & cutoff-scaling diagnostics comparing Emslie et al. (2012), Aschwanden et al. (2016, 2017), and Warmuth & Mann (2020) (Module 5d).

---

## Point 2 — Issue Title & Body Sync and Line-by-Line Audit of `SOLUTION.md`

### Reviewer Critique
> Please bring the issue title and body into line with your revision: the title still claims to sharpen Yeates and Hornig by 10x to 974x, and the sections 'Which open part' and 'Earlier submissions this builds on' still present W_opt as your own sharper bound with those factors, keep the description of MacTaggart (2025) that you have since withdrawn, and state the range from L_H f_H to L_H(2f_H - f_H^2) without the condition needed for its upper end.

### Stale Phrases Identified in Live Issue #11599 (`issue_11599.json`) & Fixed
1. **Live Title:** `"[PC-776] Solution: Helicity-constrained lower bound on coronal free energy, sharpening Yeates and Hornig (2026) by 10x to 974x"` $\to$ replaced in Sync Instructions Section 1 above.
2. **Live `### Which open part does this address?`:** Still held the original unrevised text (omitted MacTaggart 2025, truncated mid-sentence at 1,500 chars: `drop $E_{\text{free}}$ by `) $\to$ rewritten cleanly in `SOLUTION.md` (`## Which open part`, **1,474 chars**, untruncated) and provided verbatim in Sync Instructions Section 2.
3. **Live `### Earlier submissions this builds on`:** Still held the original unrevised text with:
   - stale `"while MacTaggart (2025) tightened only the H_J coefficient to \lambda_1^{-1} while retaining a coarse potential-field bound"`,
   - stale `"Our Lagrange–Fenchel dual formulation (W_opt, ...) achieves 11.7x--19.9x ... and 408x--974x"`,
   - unqualified `"\Delta E_WT(f_H) \in [\mathcal{L}_H f_H, \mathcal{L}_H(2f_H-f_H^2)]E_free"` without the $\alpha\Phi_p'(\alpha)\ge 0$ condition,
   - truncated mid-word at 2,500 chars (`Our 3D sheared-arcade + tw`),
   $\to$ rewritten cleanly in `SOLUTION.md` (`## Comparison with known results`, **2,441 chars**, untruncated) and provided verbatim in Sync Instructions Section 3.
4. **Live `### Result`:** Previously truncated mid-word at 3,500 chars (`up to sig`), hiding Pillars 2 and 3 $\to$ tightened `SOLUTION.md`'s `## Result` to **3,485 chars** so all three pillars and the complete predicted-vs.-observed table fit untruncated inside GitHub's 3,500-char field.
5. **Live `### Sources used`:** Still missing MacTaggart (2025) and Low & Lou (1990), retained `Lindberg, D.`, and had swapped author lists for `arXiv:1907.01179` and `arXiv:1910.06563` $\to$ all verified against arXiv metadata and corrected in `SOLUTION.md` `## Sources`.
6. **Full `SOLUTION.md` Line-by-Line Audit:** Verified `0` occurrences of `W_opt`, `974`, `10x`, withdrawn MacTaggart descriptions, or `Lindberg, D.`; every occurrence of $\mathcal{L}_H(2f_H-f_H^2)$ explicitly carries the exact condition $\alpha\Phi_p'(\alpha)\ge 0 \iff H_R H_J^*\ge 0$ (sufficient: $H_R\kappa_p\ge 0$ or even $\Phi_p$).

---

## Summary of Earlier Round-1 Fixes Retained

All three Round-1 fixes remain verified in `SOLUTION.md` and `verify.py`:
1. Theorem 1.4 exact logarithmic-derivative identity, condition $\alpha\Phi_p'(\alpha)\ge 0$, and unit-cube counterexample ($\Delta E_{\rm WT}/E_{\rm WT} = 0.75116 > 0.75000$ at $N=32$, Richardson $0.75112$; Module 3f).
2. Full attribution to MacTaggart (2025, `doi:10.1007/s11038-025-09578-8`, Eqs. 14–19) for $\mathbf{a}_p$ and $W_{\rm MT25}$ (and its gains over Yeates & Hornig 2026's $W_3$), cleanly distinguished from our strictly sharper $W_{\rm sym}$, $W_{\rm spec}^{(2)}$, SPD WT solver, and Cartesian-box Arnol'd bound $C_{\rm box}$ (Modules 1–3).
3. Exact finite-box vertical Maxwell-stress Minkowski bound retaining $F_z^{\rm ext} = F_z^{\rm top} + F_z^{\rm sides}$ (Theorem 2.1, Module 4c), with `"unconditional"` and all rigorous DeRosa et al. (2015) percentage claims withdrawn (Module 4d).

---

## Verification Status

- Script: `submission/verify.py` (Python 3 + `numpy` + `scipy` only, zero network calls, zero external files).
- Clean execution from `/tmp` with `python3 -W error verify.py`: **exits with status `0`**, zero warnings, every `assert` passing, runtime **~39 s** (well under 5 min).
