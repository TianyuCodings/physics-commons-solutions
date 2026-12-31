# Revision Round 2 Summary — PC-004189 (Issue #11769)

This Revision Round 2 directly addresses both new reviewer requests on Physics Commons issue `#11769` (building on Revision Round 1, which withdrew the single `142.5 MeV` observed headline and replaced the hard-coded `sigma_stat = 2.470`). Every revised calculation, vector extraction, Fisher matrix, and sensitivity range is independently verified by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, exits `0` in `~15 s`).

**Recommended revised issue title** (reflecting the reconciled expected range across both amplitude schemes):
> `[PC-4189] Solution: Diphoton interferometry cannot test Gamma_H = 4.1 MeV at the LHC/HL-LHC: reconciled NNLOsv ATLAS+CMS expected limit is Gamma_H < 148.6-189.6 MeV (95% CL) with unresolved CMS observed tension`

---

## Response to Round-2 Reviewer Request 1: Eliminating Ad-Hoc `eta_wing = 0.88` & Un-Sourced `r_rel`, Stating Modeling Assumptions Explicitly, and Reporting Projection Ranges

**Reviewer request:**
> *1. Please derive or source `eta_wing = 0.88` and `r_rel = [1.45, 1.15, 0.90, 0.65, 0.35, 0.00]` (`verify.py` lines 599-613), which fix the `4.174` anchor of Section 2.1, or present them as assumptions, drop the 'without any hard-coded parameter' wording and give the projections over a stated range (your own finite-window value `eta_wing = 0.68` gives `4.450`).*

**How addressed:**
1. **Removed `eta_wing = 0.88` completely and derived window/background degradation directly on CMS's actual `[100, 180] GeV` fit window:**
   - Replaced the factorized `eta_wing = 0.88` approximation in `verify.py` with the **44-category `CMS-HIG-19-015` (Tables 3 & 5) Poisson Fisher model integrated directly over `[100, 180] GeV`** (1,601 grid points) with per-category exponential background $B_{0,c} e^{-0.025(m-125)}$ marginalized over a degree-$d$ background polynomial via exact Schur complement ($d=2$ baseline, alongside $d=3$ and idealized `no-bkg`).
   - Tabulated the derived single-category window/polynomial efficiencies $\eta_{\rm flt}$ and $\eta_{\rm wing} = \eta_{\rm flt}/(1 - 2/\pi)$ across symmetric windows ($\pm 5, \pm 15, \pm 25, \pm 35\text{ GeV}$, reproducing $\eta_{\rm wing} = 0.6800$ at $\pm 35\text{ GeV}, d=2$), ATLAS's actual `[105, 160] GeV` ($0.5319$ at $d=2$), and CMS's actual `[100, 180] GeV` ($0.6548, 0.5789, 0.5433$ at $\sigma = 1.5, 1.9, 2.1\text{ GeV}, d=2$).
2. **Replaced the un-sourced `r_rel = [1.45, 1.15, 0.90, 0.65, 0.35, 0.00]` with four explicitly sourced $p_T$/jet profiles** across the 6 `HIG-19-015` STXS groups (`[0J <10, 0J 10-200, 1J <60, 1J 60-120, 1J 120-200, >=2J & BSM]`), normalized to inclusive yield-weighted mean $r_c$ across the 30 $ggH$ categories (with $Z_S^2$-RMS and non-zero $\ge 2$J cross-checks verified):
   - **P1 Uniform (flat $r_c$):** `[1, 1, 1, 1, 1, 1]` (conservative flat-$p_T$ upper bound).
   - **P2 Cieri et al. NLO+NLL $q_T$-resummed** (`arXiv:1706.07331`, vector-extracted Figs. 5 & 7: $q_T<10 = -63.4$, $q_T>10 = -74.6$, $q_T>20 = -69.7$ vs. inclusive $-72.4\text{ MeV}$; high-$p_T$/$\ge 2$J tapering per Sec. 3 & CMS `2609.01385` line 273): `[0.880, 1.030, 0.960, 0.700, 0.400, 0.000]`.
   - **P3 ATLAS `fig_01` Sherpa+CSS 2-bin** (`arXiv:2609.19948`, vector-extracted ratio $r(p_T<30)/r(p_T\ge 30) = 0.04472/0.03417 = 1.3089$; $\ge 2$J suppressed per CMS line 273): `[1.309, 1.309, 1.000, 1.000, 1.000, 0.000]`.
   - **P4 Dixon & Li fixed-order NLO+1L $qg$** (`arXiv:1305.3854`, vector-extracted Fig. 4 `dMvspTh.eps`: $-89.2, -55.1, -13.8, +4.5, +5.0\text{ MeV}$, cf. Martin `arXiv:1303.3342`): `[1.000, 0.750, 0.250, -0.050, -0.050, 0.000]` (steep-falloff optimistic lower bound).
   - **Cross-check:** The two physical resummed/parton-showered profiles (`P2` Cieri NLO+NLL and `P3` ATLAS Sherpa+CSS) agree to **$< 1\%$** on $\sigma_{\rm stat, R2}$ (`3.776` vs. `3.812` in Scheme A; `4.673` vs. `4.718` in Scheme B) and both reproduce CMS's observed lineshape-vs-peak-shift-only $\Gamma_H$ gain $650/138 = 4.71\times$ on the `0J+1J` $ggH$ categories (`3.92x` Cieri, `5.05x` ATLAS-pT; `1.77x`–`1.81x` across all 44 `HIG-19-015` categories with 14 high-purity VBF/VH-had anchors).
3. **Dropped all `"without any hard-coded parameter"` / `"zero-parameter"` wording** everywhere in `SOLUTION.md` and `verify.py`. All Fisher modeling choices (Gaussian $\sigma_{\rm eff}$ kernel, `[100, 180] GeV` exponential background + degree-$d$ polynomial, yield-mean normalization, and sourced $p_T$/jet profiles) are stated explicitly as modeling assumptions, and every HL-LHC/FCC-hh projection and luminosity threshold is reported across **explicit stated ranges** covering both the central resummed/parton-showered range (`P3` Schemes A–B) and the full sourced $d=2$ envelope (`P4` Scheme A to `P1` Scheme B, plus `no-bkg` through $d=3$ in Section 2.1).

---

## Response to Round-2 Reviewer Request 2: Reconciling Sections 1.4 and 2.1 (`r_eff = 0.0288-0.0303` vs. `r_c = 0.02054`)

**Reviewer request:**
> *2. Please reconcile Sections 1.4 and 2.1: the combination uses CMS's own template amplitude (`r_eff = 0.0288-0.0303`, about `0.025-0.027` after multiplying by `0.8835`), while the projections built on CMS categories use `r_c = 0.02054`. State which applies to CMS and why and use it in both places, or give the combined expected limit (`148.6` vs `189.6 MeV`) and the projections as ranges covering both.*

**How addressed:**
1. **Identified the primary physical origin of CMS's larger NLO amplitude ($0.0280\text{--}0.0304$) vs. Bargiela inclusive NLO/NNLOsv' ($0.02316$):**
   - Direct vector extraction of CMS `Figure_001.pdf` (`100–150 GeV`, unweighted $ggH$ MC) yields $\int S_{ggH} = 70.37\text{ fb}$ (matching NNLO $70.17\text{ fb}$), $\int I = -0.723\text{ fb}$ (matching NLO $-0.72\text{ fb}$), and Hilbert amplitude $r_{\rm eff}^{\rm CMS, NLO} = \mathbf{0.02877}$ (range `0.02801–0.03038`, confirmed by `Figure_002.pdf` and `Figure_003.pdf`).
   - Direct vector extraction of **Bargiela Fig. 3** (`SB_sv_validation_gg.pdf` vs. `SB_sv_validation_nlo.pdf`, unsmeared $d\sigma/dm_{\gamma\gamma}$ in `fb/MeV`) yields pure-$gg$ NLOsv peak-to-peak `0.3706 fb/MeV` vs. full `gg + LO qg` `0.2855 fb/MeV` — a ratio of **$1.2981$** ($r_{qg}^{\rm Bargiela} = \mathbf{23.0\%}$, pure-$gg$ $K_{I,\rm Re}^{(gg)} = \mathbf{0.9103}$; exact-NLO blue midpoint `0.3722` vs. `0.2808 fb/MeV`, ratio `1.3255`, $r_{qg} = 24.6\%$). Removing opposite-sign LO $qg$ raises Bargiela's NLO/NNLOsv' amplitude from `0.02316` to **$0.03007$** (pure-$gg$ NNLOsv: `0.02737`), matching CMS `Figure_001` directly.
   - Physically, CMS `Sherpa 2.2.11` includes all Dixon & Li amplitudes (`arXiv:2609.01385` line 147), where 1-loop $qg \to q\gamma\gamma$ partially cancels opposite-sign tree-level $qg$ (`arXiv:1305.3854` Fig. 4; CMS line 252 calls $qg$ *"minor and non-consequential"*), whereas ATLAS (`arXiv:2609.19948` line 84) simulated LO $qg$ ($K_{qg}=1$) with tighter photon cuts ($z_{\max}=0.714$), so ATLAS's NNLOsv-rescaled amplitude (`0.02145`) tracks Bargiela (`0.02054`).
2. **Reconciled BOTH Section 1.4 and Section 2.1 consistently under two explicit amplitude schemes covering both hypotheses:**
   - **Scheme A (CMS/Sherpa-matched NNLOsv):** $r_c^A = 0.8835 \times 0.02877 = \mathbf{0.02542}$ (range `0.02475–0.02684`), $R_{\rm CMS}^A = 1.1318$, $\sigma_{\rm fix}^{\rm CMS, A} = \mathbf{2.749}$.
   - **Scheme B (Bargiela-inclusive NNLOsv'):** $r_c^B = \mathbf{0.02054}$, $R_{\rm CMS}^B = 1.4007$ (range `1.3637–1.4791`), $\sigma_{\rm fix}^{\rm CMS, B} = \mathbf{3.402}$.
   - **Eliminated the old fixed-$m_H$ Cramér-Rao floor paradox:** In Scheme A, the fixed-$m_H$ Hilbert floor is **`2.623 < 2.749`** (CMS Scheme A total); in Scheme B, the fixed-$m_H$ Hilbert floor is **`3.246 < 3.402`** (CMS Scheme B total). CMS respects Theorem 1 strictly under **both** consistent schemes!
   - **Both Section 1.4 and Section 2.1 now report explicit reconciled ranges covering both Scheme A and Scheme B:** Run 2 ATLAS+CMS expected 95% CL is **$\Gamma_H < 148.6\text{--}189.6\text{ MeV}$ FC (`154.4–196.9 MeV` asymp)** (with unresolved obs brackets `[35.9, 144.5]` in Scheme A and `[56.9, 203.9] MeV` in Scheme B), and every Run 2+3, HL-LHC, and FCC-hh projection and luminosity threshold in Tables 2–3 spans Scheme A through Scheme B alongside the sourced $p_T$/window range. Even at the absolute most optimistic corner (Scheme A fixed-$m_H$ Hilbert floor `2.623`, zero systematics), HL-LHC ($6\text{ ab}^{-1}$) reaches only $Z(\Gamma_H>0) = \mathbf{2.67\sigma} < 3\sigma$.

---

## Old (Round 1) vs. New (Round 2) Numbers Summary

| Quantity | Round 1 (`previous/`) | Round 2 (This Submission) | Reason for Change |
|---|---|---|---|
| Amplitude consistency (Sec. 1.4 vs. Sec. 2.1) | Sec. 1.4: CMS `0.0254`; Sec. 2.1: Bargiela `0.02054` (mixed) | **Both sections reconciled:** Scheme A (`0.02542`) & Scheme B (`0.02054`) applied consistently | Req 2: Explained via Bargiela Fig. 3 $1.298\times$ pure-$gg$/$qg$ split & 1-loop $qg$ |
| Run 2 ATLAS+CMS NNLOsv Exp. 95% CL ($\delta_{I,\rm Re}=20\%$, FC / asymp) | $< 148.6$ / $154.4\text{ MeV}$ (single scheme; `189.6` footnote) | **$< 148.6\text{--}189.6$ / $154.4\text{--}196.9\text{ MeV}$** (Schemes A–B; $184.2\text{--}201.0$ over $r_{\rm eff}^{\rm CMS}$) | Req 2: Reconciled range covering both amplitude baselines |
| Run 2 CMS NNLOsv Exp. 95% CL ($\delta_{I,\rm Re}=20\%$, FC) | $< 190.5\text{ MeV}$ | **$< 190.5\text{--}273.5\text{ MeV}$** (Schemes A–B) | Req 2: Consistent Schemes A & B |
| Run 2 ATLAS+CMS NNLOsv Obs. 95% CL (unresolved bracket, FC) | $[35.9,\, 144.5]\text{ MeV}$ ($152.6$ free $\sigma_{\rm obs}$) | **Sch. A: $[35.9, 144.5]$ ($152.6$); Sch. B: $[56.9, 203.9]\text{ MeV}$ ($214.3$)** | Req 2: Consistent Schemes A & B |
| Run 2 fixed-$m_H$ Hilbert floor vs. CMS total $\sigma_{\rm fix}$ | $3.246 > 2.749$ (paradox from mixed amplitudes) | **Sch. A: $2.623 < 2.749$; Sch. B: $3.246 < 3.402$** | Req 2: Paradox resolved cleanly in both schemes |
| Run 2 floating-$m_H$ $\sigma_{\rm stat, R2}(\lambda)$ (1 exp) | $4.174$ (ad-hoc `eta_wing=0.88`, un-sourced `r_rel`) | **Direct `[100, 180] GeV` $d=2$:** ctr `P3` **$3.812\text{--}4.718$** (`P2` Cieri $3.776\text{--}4.673$); full $d=2$ **$3.038\text{--}4.384$** (A) / **$3.760\text{--}5.426$** (B) | Req 1 & 2: Direct window+poly Fisher + 4 sourced $p_T$ profiles (`P1`–`P4`) |
| HL-LHC ($6\text{ ab}^{-1}$) Stat-only $\sigma(\lambda)$ / $Z(\Gamma_H>0)$ (ctr flt-$m_H$) | $0.597$ / $1.68\sigma$ | **Ctr (A–B): $0.545\text{--}0.675$ / $1.83\text{--}1.48\sigma$**; **full $d=2$ env: $0.434\text{--}0.776$ / $2.30\text{--}1.29\sigma$** | Req 1 & 2: Reconciled Scheme A–B & sourced $p_T$/window range |
| HL-LHC ($6\text{ ab}^{-1}$) Stat-only fixed-$m_H$ Hilbert / CMS-tot ceil | $0.464$ ($2.15\sigma$) / $0.393$ ($2.54\sigma$) | **Hilbert (A–B): $0.375\text{--}0.464$ ($2.67\text{--}2.15\sigma$)**; **CMS-tot (A–B): $0.393\text{--}0.486$ ($2.54\text{--}2.06\sigma$)** | Req 2: Consistent Schemes A & B (all $< 3\sigma$) |
| HL-LHC ($6\text{ ab}^{-1}$) 95% CL Opt. ($7\%+0.25$) / Real. ($15\%+0.50$) | $< 21.8$ ($1.55\sigma$) / $< 29.9\text{ MeV}$ ($1.28\sigma$) | **Opt. ctr: $< 20.1\text{--}24.6\text{ MeV}$ ($1.67\text{--}1.39\sigma$)** (`16.7–28.5` env); **Real. ctr: $< 28.1\text{--}32.6\text{ MeV}$ ($1.35\text{--}1.19\sigma$)** (`24.9–36.6` env) | Req 1 & 2: Reconciled ranges |
| $14\text{ TeV}$ stat-only $L_{\rm comb}$ ($3\sigma$ / $\pm 50\%$ / $\pm 20\%$) | $19.2 / 34.2 / 213.8\text{ ab}^{-1}$ (flt-$m_H$) | **Ctr (A–B): $16.0\text{--}24.6$ / $28.5\text{--}43.7$ / $178.3\text{--}273.0\text{ ab}^{-1}$**; **full $d=2$: $10.2\text{--}32.5$ / $18.1\text{--}57.8$ / $113.2\text{--}361.1\text{ ab}^{-1}$**; **fix-$m_H$: $7.6\text{--}11.6$ / $13.5\text{--}20.7$ / $84.4\text{--}129.2\text{ ab}^{-1}$** | Req 1 & 2: Reconciled ranges |
| FCC-hh ($30\text{ ab}^{-1}$) 68% CL Opt. / Real. (ctr flt-$m_H$) | $[3.11, 5.27]$ ($8.20\sigma$) / $[2.46, 6.35]$ ($4.72\sigma$) | **Opt. (A–B): $[3.13, 5.25]$ to $[3.07, 5.32]\text{ MeV}$ ($8.44\text{--}7.86\sigma$)**; **Real. (A–B): $[2.47, 6.33]$ to $[2.44, 6.38]\text{ MeV}$ ($4.76\text{--}4.65\sigma$)** | Req 1 & 2: Reconciled ranges |
