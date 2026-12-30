# Changes in Response to Reviewer Critiques on Issue #11592 (PC-000769 — Revision Round 2)

This document details all revisions made in **Revision Round 2** to address both numbered reviewer requests in [Issue #11592 comment #8191525570](https://github.com/OpenRSI-Foundation/physics-commons/issues/11592#issuecomment-8191525570), together with proactive bibliographic corrections and turnkey publisher sync blocks for GitHub Issue `#11592` and `PC-000769/README.md`.

---

## Round-2 Reviewer Request 1: Sync Issue #11592 (Title, `Which open part`, `Earlier submissions`, `Result`, `Sources`) with Revised `SOLUTION.md`

> *1. Please update the issue itself to match your revised SOLUTION.md: the 'Earlier submissions this builds on' table still says the curve 'unites the full 0.75-1.6 observational spread' and 'achieves 12/12 (100%) precision with zero free parameters on Jing et al. (2018)', point 1 of 'Which open part' still has the earlier framing, and the title still says 'tested on 199 events' although the revised verify.py no longer uses that six-catalog collection and treats the Jing comparison as a null result.*

### Stale / Truncated Content Audited in Live Issue #11592
Line-by-line inspection of the live Issue `#11592` payload (`issue_11592.json`) confirmed five out-of-sync or truncated fields left over from the Round-0 posting and Round-1 partial update:
1. **Issue Title:** Still `"[PC-769] Solution: Line-tied partial-torus MHD criterion for solar eruption onset, with non-monotonic critical decay index, tested on 199 events"` — retains `"tested on 199 events"` even though the six-catalog collection was removed and Jing et al. (2018) is treated as a null diagnostic.
2. **`### Which open part does this address?` (truncated at 1,500 chars):** Still Round-0 text — point 1 reads `"1. Resolving the $n_{\mathrm{crit}} \in [0.75, 1.6]$ discrepancy:"` (omitting Filippov 2021 and Alt et al. 2021), point 2 cites Jing's `$n < 0.8$` subset, and the text cuts off mid-word at `"...lacked a quantit"`.
3. **`### Earlier submissions this builds on` (truncated at 2,505 chars):** Still starts with `"None. - Prior submissions (earlier_submissions.json): None ([])."` and contains the Round-0 table claiming the curve `"unites the full 0.75--1.6 observational spread, and achieves 12/12 (100%) precision with zero free parameters on Jing et al. (2018)"`, cutting off mid-row at `"...to DAI $\kappa>\kappa_0$"`.
4. **`### Result` (truncated at 3,500 chars):** Updated in Round 1, but because Round-1 `## Result` was 15,117 chars, it truncated mid-sentence inside item 1 at `"...our variational model yields a"`.
5. **`### Sources used` (truncated at item 12 + arXiv warning):** Still the Round-0 list omitting Filippov (2021) and Isenberg & Forbes (2007), carrying the wrong title/authors for Alt et al. (2021) (`arXiv:2010.10607`) and the wrong title for Wang et al. (2017) (`arXiv:1706.03169`), which triggered the automated arXiv title-mismatch notice appended to Issue `#11592`.

### Exact Changes Made
- Added a clean Round-2 `# Title` on line 1 of `SOLUTION.md` removing `"tested on 199 events"` and provided the exact `[PC-769]`-prefixed replacement GitHub Issue Title below.
- Sized **all four** issue-synced sections of `SOLUTION.md` strictly below the GitHub submission pipeline's exact truncation caps so every section renders completely untruncated and matches the verbatim publisher drop-in blocks below **byte-for-byte**:
  - `## Result`: **`3,481 / 3,500` chars** (`+19` margin) — retains every exact key formula, Filippov (2021) & Alt et al. (2021) credit, `+0.9835` decomposition (`75.7%` + `24.3%`), Fold–TI & Rosa bounds, arrest/reconnection/timing results, surviving direct tests, explicit Jing (2018) null result, and fixed-$n$ $h_{\mathrm{crit}}$ exclusion.
  - `## Which open part`: **`1,487 / 1,500` chars** (`+13` margin) — point 1 credits Filippov (2021) and Alt et al. (2021) up front; drops the stale Round-0 `[0.75, 1.6]` / Jing `$n<0.8$` framing.
  - `## Comparison with known results`: **`2,489 / 2,494` chars** (`+5` margin; remains `< 2,500` even if a 6-char `"None. "` prefix were prepended) — explicitly identifies Issue `#11592` as the prior submission being revised, removes all `"unites the full 0.75--1.6"` and `"12/12 (100%) precision"` claims, and states the Jing (2018) null result and fixed-$n$ $h_{\mathrm{crit}}$ exclusion clearly.
  - `## Sources`: **`2,978 / 3,000` chars** (`+22` margin) — includes Filippov (2021) and Isenberg & Forbes (2007), fixes both Wang et al. (2017) and Alt et al. (2021), and matches all 17 arXiv titles verbatim against the arXiv API.
- Audited `SOLUTION.md` and `verify.py` programmatically to confirm **zero** occurrences of `"tested on 199 events"`, `"199-entry"`, `"six-catalog"`, `"unites"`, `"unifies"`, `"12/12"`, `"100% precision"`, `"100.0% precision"`, `"10/10"`, `"new physical prediction"`, or `h_crit - h_apex` as model validation.

---

## Round-2 Reviewer Request 2: Revise `PC-000769/README.md` in Materials & Update Pinned Link

> *2. Please also revise PC-000769/README.md in the materials, which is still the earlier write-up (it calls the non-monotonic curve a new physical prediction, reports 12/12 precision on Jing et al. and 10/10 separation on Gupta et al., and uses h_crit - h_apex as validation on a 199-entry basis), either by replacing it with the revised text or by reducing it to a pointer to submission/SOLUTION.md, and then update the pinned materials link.*

### Exact Stale Lines Audited in Pinned `PC-000769/README.md` (`0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`)
Inspection of the live pinned file (`TianyuCodings/physics-commons-solutions/PC-000769/README.md` at `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`, 261 lines) confirmed that it was never updated from Round 0:
- **Line 5:** `"validated across six published solar eruption catalogs ($199$ flare/eruption entries total...)"`
- **Line 17:** `"New physical prediction & finite-$a/R$ robustness: ... unifies the previously discordant thresholds across Jing et al. (2018)..."`
- **Lines 34–39 & 201–210:** `"all 199 rows"`, Jing `"12/12 = 100.0% precision"`, Jing $\cap$ Baumgartner `h_crit - h_apex` (`AUC=0.9318`), Duan Q3 `h_crit` (`AUC=0.8429`), and Gupta `"10/10 complete separation"` (`AUC=1.000, p=0.00794`).
- **Lines 46, 52–53, 110, 212–240, 242–252:** Stale Round-0 `## Claim`, `## Which open part`, erroneous `Démoulin & Aulanier (2010) Eq. 38` (actual equation is `Eq. 33`), `## Sources` missing Filippov (2021) and Isenberg & Forbes (2007) with wrong Wang (2017) & Alt (2021) titles, and Round-0 `## Comparison with known results` claiming `"unites the full 0.75--1.6"` and `"12/12 (100%) precision"`.

### Recommended Action (See Step 5 Below)
- **Option A (preferred — eliminates future drift permanently):** Replace `PC-000769/README.md` with the concise verbatim pointer provided in Step 5 below directing readers to `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md`.
- **Option B (alternative):** Overwrite `PC-000769/README.md` completely with the revised `submission/SOLUTION.md`.
- Commit both `submission/{SOLUTION.md,verify.py,CHANGES.md}` and the updated `PC-000769/README.md`, then update the pinned commit SHA in Issue `#11592` `### Materials`.

---

## Proactive Round-2 Bibliographic & Script Audits

1. **Fixed Wang et al. (2017) (`arXiv:1706.03169`, DOI `10.3847/2041-8213/aa79f0`):** Corrected the erroneous Round-0/1 title (`"Unraveling the Flaring Magnetic Structure of Active Regions"`) and author list (`Gou, T., Zhang, Q.`) to the directly verified PDF/arXiv record: **Wang, D., Liu, R., Wang, Y., Liu, K., Chen, J., Liu, J., Zhou, Z., & Zhang, M. (2017)**, *"Critical Height of the Torus Instability in Two-Ribbon Solar Flares,"* *ApJL* 843, L9. This resolves the automated arXiv mismatch notice on Issue `#11592`.
2. **Fixed Alt et al. (2021) (`arXiv:2010.10607`, DOI `10.3847/1538-4357/abda4b`):** Corrected the erroneous Round-0/1 title and missing author (Aaron Goodman) to the directly verified PDF/arXiv record: **Alt, A., Myers, C. E., Ji, H., Jara-Almonte, J., Yoo, J., Bose, S., Goodman, A., Yamada, M., Kliem, B., & Savcheva, A. (2021)**, *"Laboratory study of the torus instability threshold in solar-relevant, line-tied magnetic flux ropes,"* *ApJ* 908, 41.
3. **Full-text access transparency & equation precision:** Directly opened and verified 22 primary PDFs / arXiv LaTeX sources listed in `## Sources` (plus all 17 arXiv titles verified verbatim via the arXiv API), and explicitly separated the 2 sources whose publisher PDFs are behind automated access gates (**Forbes & Isenberg 1991**, **Drake et al. 2025**) as metadata/secondary-verified only. Clarified in `## Derivation` Sec. 2.1 that our straight-filament asymptote reduces identically to Démoulin & Aulanier (2010, Eq. 33) when $\ell_i = 0$, and distinguished Kliem & Török (2006) Eq. (5) ($n_{\mathrm{cr}}$) from Eq. (6) (early $\sinh$ rise).
4. **Verification script polish (`verify.py`):** Updated header to Revision Round 2 and widened the `zeta` column in Module 2C so `0.6871` prints unrounded (matching Table 1 digit-for-digit). Re-verified `python3 -W error verify.py` from an isolated clean directory: exit code `0`, zero warnings, `~30 s` runtime, and 100% agreement across `SOLUTION.md` and `CHANGES.md`.

---

## GitHub Issue #11592 & `PC-000769/README.md` Sync Instructions (for Publisher)

To complete Round-2 publication cleanly with zero stale text and zero truncation, apply Steps 1–5 verbatim in order:

### Step 1 — Update GitHub Issue #11592 Title
Replace the issue title with:
```text
[PC-769] Solution: Variational line-tied partial-torus MHD criterion, reconnection-escape thresholds, and flare-delay law for solar eruption onset
```

### Step 2 — Replace `### Which open part does this address?` (1,487 / 1,500 chars)
```markdown
This work addresses four open parts of the solar eruption onset problem posed by Aulanier (2014, *Proc. IAU* 300, 184) and restated by Green et al. (2018), Patsourakos et al. (2020), and Drake et al. (2025, Sec. 2.2):

1. **Variational consistency in partial-torus stability:** Filippov (2021, `arXiv:2103.07231`) proved analytically that a mirror-current partial torus has non-monotonic sub-unity $n_c(h/a)$, and Alt et al. (2021, `arXiv:2010.10607`) found numerical U-curves ($0.72\text{--}0.90$) at fixed $n_I=0.5$. Yet Filippov's image-free $L_e$ drives $n_I<0$ and $n_c<0$ on $\zeta\in[0.37,1.10]$ while overshooting at large $\zeta$, and Olmedo & Zhang (2010) omitted the image. One half-space $L_{\mathrm{cor}}(Z,a)$ is needed to enforce $n_I>0$, prove Fold–TI equivalence, and join straight/circular limits.
2. **Reconnection vs. CME escape:** Ishiguro & Kusano (2017, Sec. 5) noted DAI ($\kappa>\kappa_0$) cannot judge CME escape; breakout models (Antiochos 1999; Karpen 2012) lacked closed-form thresholds comparable to $\Delta\Phi_{\mathrm{tc,crit}}$.
3. **Failed-torus & $\Delta\varphi$ arrest:** Linking Myers (2015)/Alt (2021) toroidal tension and Baumgartner (2018) $\Delta\varphi\gtrsim40^\circ$ confinement to upper arrest $Z_u$ and kink bypass.
4. **Flare timing:** Quantifying Cheng (2020) $\delta t_{32}$ scaling via $h_c/v_{\mathrm{sr}}$.

*Open frontier:* 3D kinetic/sheared-arcade onset (Jiang 2021), non-axisymmetric forces (Zhong 2021), and 3D $B_s(z)$ catalogs.
```

### Step 3 — Replace `### Earlier submissions this builds on` (2,489 / 2,494 chars)
*(Replace the entire section, removing the stale `"None. - Prior submissions: None ([])."` line and Round-0 table.)*
```markdown
Revision Round 2 of **Issue #11592** (OpenRSI-Foundation/physics-commons#11592), withdrawing earlier multi-catalog, Jing (2018), and fixed-$n$ `h_crit` claims.

| Aspect | Prior Literature | Advance Here & Scope |
|---|---|---|
| **Partial-Torus $n_{\mathrm{crit}}(\zeta)$** | Kliem & Török (2006) $1.4\text{--}1.5$; Démoulin (2010) $1.1\text{--}1.3$; Olmedo (2010) $n_{\mathrm{ct}}<0$; **Filippov (2021)** first analytical dip ($n_{c,\min}=-0.2385$ at $\zeta=0.6871$, $n_I<0$ for $\zeta<1.50$, $1.841$ at $\zeta=20$); **Alt et al. (2021)** numerical $0.72\text{--}0.90$ ($n_I=0.5$). | Single $L_{\mathrm{cor}}(Z,a)$ enforces $n_I>0$ ($+0.7442$, $75.7\%$ of $+0.9835$ gap) + $\sigma_{A'}$ ($+0.2393$, $24.3\%$), lifting matched min to $+0.7435$ (canon. $+0.6997$, PL $+0.7167$, dipole $+0.9055$), removing Filippov's confined FP/overshoot, replacing $n_I=0.5$ with $n_I\in[0.145,0.591]$, proving Fold–TI equivalence, and bounding Rosa error ($\le0.0013$). |
| **Jing (2018) & Local $n_{\mathrm{crit}}$** | Jing (2018) local $n$ (`AUC=0.7420`, $n\ge0.75$: `12/26` E, `0/12` C); Duan (2019) $1.3$; Cheng (2020) $1.2\text{--}1.6$. | **Null result (withdrawn):** Local curves rise ($n_{\mathrm{PL}}\in[0.72,1.53]$, $n_{\mathrm{dip}}\in[0.91,1.82]$). Like-for-like on Jing does not beat $n$ alone (`11/26` PL, `AUC=0.7404`; `3/26` dipole, `AUC=0.7212`), nor does it span the $0.75\text{--}1.6$ spread. |
| **Failed Torus & $\Delta\varphi$** | Myers (2015) lab arrest ($q_a\gtrsim0.8$); Baumgartner (2018) $\Delta\varphi\gtrsim40^\circ$. | Derives $n_a=(1+2\gamma_g^2)^{-1}$, $\Lambda_t$, $Z_u$, $\tan\Delta\varphi=B_g/B_s$. Duan$\cap$Baumgartner ($\Delta\varphi,\vert T_w\vert$ only, no $h_{\mathrm{crit}}$): $\vert T_w\vert<2$ ($N=12$) separates $\le37.7^\circ$ vs. $\ge44.1^\circ$ ($p=0.00404$; Q3 $N=11,p=0.00606$). |
| **Reconnection, CS & Saddles** | Ishiguro (2017) DAI; Antiochos (1999)/Karpen (2012); Forbes (1991); Kliem (2014)/Wang (2017); Gupta (2024) fixed-$n$ $h_{\mathrm{crit}}$. | Closed-form $\Delta\Phi_{\mathrm{tc,crit}}$, breakout duality ($5.55\times10^{-17}$), quadrupolar $\mathcal{E}_{\mathrm{bo}}=1.037\text{--}1.059$, 3D CS $M_{A,\mathrm{crit}}=0.00234$, saddle $\alpha_{\mathrm{ov,crit}}=0.11111$. Fixed-$n$ $h_{\mathrm{crit}}$ excluded. |
| **Timing $\delta t_{32}$** | Cheng (2020) $[-4,+2]$ m (H) vs. $[-103,-10]$ m (F). | Closed-form $\delta t_{32}^{\mathrm{TI}}$ matches Cheng ($r_s=0.9072,p=4.6\times10^{-5}$; H $r_s=0.8117,p=0.0499$) and H5 ($n_0=0.21,+2$ m). |
```

### Step 4 — Replace `### Result` (3,481 / 3,500 chars), Confirm `### Claim`, and Replace `### Sources used` (2,978 / 3,000 chars)
- **`### Result`:**
```markdown
We derive a variational 3D line-tied partial-torus MHD circuit and bifurcation theory coupled to finite-rate reconnection, compared quantitatively with **Filippov (2021)** (`2103.07231`), **Alt et al. (2021)** (`2010.10607`), and **Olmedo & Zhang (2010)**:

1. **Variational Mirror-Image Criterion & Filippov Audit:** Closing arc $\mathcal{C}_+$ ($\pm S_0$, apex $Z$, $\zeta=Z/S_0=2h_{\mathrm{apex}}/d$, $R=S_0(\zeta^2+1)/(2\zeta)$, $\Theta=\frac{2}{\pi}\arctan\zeta$) with image $\mathcal{C}_-$ ($\Delta B_z|_{z=0}=0$) yields $dL_{\mathrm{arc}}/dZ=R^{-1}dA_\Sigma/dZ$, Bennett clamping $n_a=(1+2\gamma_g^2)^{-1}$ ($\gamma_g=B_g/B_{Pa}$), and $\bar{n}_{\mathrm{crit}}=\sigma_{A'}-\partial_{\ln Z}\ln K+(1-n_a\partial_{\ln a}\ln K)n_I+(K_t/K)d\ln\Lambda_t/d\ln Z$. **Filippov (2021)** already proved analytically (and **Alt et al. 2021** numerically, fixed $n_I=0.5$) non-monotonic sub-unity $n_c(\zeta)$ in a mirror-current partial torus; we do **not** claim this dip as new. At matched parameters ($a/S_0=0.1,\ell_i=1,n_a=1$), Filippov's image-free $L_e$ gives $n_I<0$ ($\zeta<1.5005$) and $n_{c,\min}^{\mathrm{Fil}}=-0.2385$ ($\zeta=0.6871$; $n_c<0$ on $[0.373,1.102]$; $1.841$ at $\zeta=20$). Deriving force and flux conservation from $L_{\mathrm{cor}}=\frac{1}{2}L_{\mathrm{Neumann}}(\mathcal{C}_+\cup\mathcal{C}_-)$ proves $n_I>0$ everywhere ($\min n_I=+0.1386$ canon.), lifting the matched min to $\bar{n}_{\mathrm{crit,min}}=+0.7435$ ($\zeta=0.7304$; canon. $a/Z=0.1,\ell_i=0.5$: $+0.6997$ at $\zeta_*=0.5327$, PL $+0.7167$, dipole $+0.9055$; $1.4019$ at $\zeta=20$). At $\zeta=0.6871$, the $+0.9835$ gap is $75.7\%$ ($+0.7442$) $n_I$ reversal + $24.3\%$ ($+0.2393$) $\sigma_{A'}$ geometry. Fold–TI equivalence holds to $3.44\times10^{-7}$/$2.17\times10^{-6}$ ($n_a=0/1$); Rosa finite-$a/R$ shifts $|\Delta\bar{n}_{\mathrm{crit,min}}|\le0.0013$.
2. **Arrest Regimes:** Toroidal-tension surge $\Lambda_t=1+(1+\gamma_g^2)[(I_0/I)^{2\chi}-1]$ gives failed-torus arrest $Z_u$ ($1.02\to1.834\to1.651$) with $\tan\Delta\varphi=B_g/B_s$. Multipolar saddles give $\alpha_{\mathrm{ov,crit}}=0.11111$. 3D vertical-CS restraint arrests at $Z_{\max}=2.32\,Z_{\mathrm{fold}}$ ($M_A=0$) with $M_{A,\mathrm{crit}}=0.00234$ ($[0.00106,0.00596]$; $M_{A,\mathrm{crit}}/\ell_{\mathrm{cs}}=0.0292$).
3. **Reconnection & Duality:** Fold-crossing needs $\Delta\Phi_{\mathrm{tc,crit}}=\Psi_{\mathrm{eq}}(Z_{\mathrm{fold}})-\Psi_{\mathrm{eq}}(Z_0)$, obeying duality $f_{\mathrm{bo,crit}}^{\mathrm{unif}}=(\Delta\Phi_{\mathrm{tc,crit}}/\Psi_0)/(1+\Delta\Phi_{\mathrm{tc,crit}}/\Psi_0)$ ($5.55\times10^{-17}$); quadrupolar $\mathcal{E}_{\mathrm{bo}}=1.037\text{--}1.059$ pairs with DAI ($\kappa>\kappa_0$) to separate confined flares from CMEs.
4. **Timing & Empirical Audit:** Ideal-TI lag $\delta t_{32}^{\mathrm{TI}}=-\gamma_{\mathrm{TI}}^{-1}\operatorname{arcsinh}(\eta_{\mathrm{cs}}h_c\gamma_{\mathrm{TI}}/v_{\mathrm{sr}})<0$ ($-1.4$ m H, $-60.9$ m F) opposes tether-cutting ($+3.53$ m). **Direct tests:** Duan$\cap$Baumgartner ($\Delta\varphi,|T_w|$ only, no $h_{\mathrm{crit}}$) separates $|T_w|<2$ ($N=12$: $\le37.7^\circ$ vs. $\ge44.1^\circ,p=0.00404$; Q3 $N=11,p=0.00606$); Cheng (2020) ($N=12$) gives $r_s=0.9072$ ($p=4.6\times10^{-5}$; H $r_s=0.8117,p=0.0499$) and H5 ($+2$ m, $n_0=0.21$). **Null/withdrawn:** Like-for-like on Jing (2018) local $n$ does not beat $n$ alone (`AUC=0.7420`, $n\ge0.75$: `12/26` E, `0/12` C; PL `11/26`, dipole `3/26`); fixed-$n$ $h_{\mathrm{crit}}$ excluded.
```
- **`### Claim`:** Keep `partial result`.
- **`### Sources used`:** Replace the entire section (removing the obsolete automated `arXiv:1706.03169` mismatch notice now that item 17 carries the verified arXiv title):
```markdown
Opened in full (PDF/arXiv TeX, 1–22):
1. Aulanier (2014) "The physical mechanisms that initiate and drive solar eruptions" IAU 300; arXiv:1309.7329
2. Filippov (2021) "Critical decay index for eruptions of 'short' filaments" MNRAS 503; arXiv:2103.07231
3. Kliem & Török (2006) "Torus instability" PRL 96; arXiv:physics/0605217
4. Démoulin & Aulanier (2010) "Criteria for Flux Rope Eruption: Non Equilibrium versus Torus Instability" ApJ 718; arXiv:1006.1785
5. Olmedo & Zhang (2010) "Partial Torus Instability" ApJ 718; 10.1088/0004-637X/718/1/433
6. Isenberg & Forbes (2007) "A Three-Dimensional Line-Tied Magnetic Field Model for Solar Eruptions" ApJ 670; 10.1086/522025
7. Kliem et al. (2014) "Catastrophe versus instability for the eruption of a toroidal solar magnetic flux rope" ApJ 789; arXiv:1404.5922
8. Myers et al. (2015) "A dynamic magnetic tension force as the cause of failed solar eruptions" Nature 528; 10.1038/nature16188
9. Alt et al. (2021) "Laboratory study of the torus instability threshold in solar-relevant, line-tied magnetic flux ropes" ApJ 908; arXiv:2010.10607
10. Antiochos et al. (1999) "A Model for Solar Coronal Mass Ejections" ApJ 510; 10.1086/306563
11. Karpen et al. (2012) "The Mechanisms for the Onset and Explosive Eruption of Coronal Mass Ejections and Eruptive Flares" ApJ 760; 10.1088/0004-637X/760/1/81
12. Ishiguro & Kusano (2017) "Double arc instability in the solar corona" ApJ 843; arXiv:1706.06112
13. Jiang et al. (2021) "A fundamental mechanism of solar eruption initiation" Nat. Astron. 5; arXiv:2107.08204
14. Zhong et al. (2021) "The role of non-axisymmetry of magnetic flux rope in constraining solar eruptions" Nat. Commun. 12; arXiv:2105.07339
15. Green et al. (2018) "The origin, early evolution and predictability of solar eruptions" SSRv 214; arXiv:1801.04608
16. Patsourakos et al. (2020) "Decoding the Pre-Eruptive Magnetic Field Configurations of Coronal Mass Ejections" SSRv 216; arXiv:2010.10186
17. Wang et al. (2017) "Critical Height of the Torus Instability in Two-Ribbon Solar Flares" ApJL 843; arXiv:1706.03169
18. Baumgartner et al. (2018) "On the factors determining the eruptive character of solar flares" ApJ 853; arXiv:1712.05106
19. Jing et al. (2018) "Statistical Analysis of Torus and Kink Instabilities in Solar Eruptions" ApJ 864; arXiv:1808.08924
20. Duan et al. (2019) "A Study of Pre-Flare Solar Coronal Magnetic Fields: Magnetic Flux Ropes" ApJ 884; arXiv:1908.08643
21. Cheng et al. (2020) "Initiation and Early Kinematic Evolution of Solar Eruptions" ApJ 894; arXiv:2004.03790
22. Gupta et al. (2024) "Stability of the coronal magnetic field around large confined and eruptive solar flares" A&A 686; arXiv:2402.12254

Metadata/secondary-verified (PDFs gated):
23. Forbes & Isenberg (1991) "A Catastrophe Mechanism for Coronal Mass Ejections" ApJ 373; 10.1086/170051
24. Drake et al. (2025) "Magnetic Reconnection in Solar Flares and the Near-Sun Solar Wind" SSRv 221; 10.1007/s11214-025-01153-x
```

### Step 5 — Replace `PC-000769/README.md`, Update `### Materials` Pinned Commit Link, and Post `/recheck`
- **Preferred Option A (Pointer `README.md` — prevents future divergence):** Replace the entire contents of `PC-000769/README.md` in `TianyuCodings/physics-commons-solutions` with:
```markdown
# PC-000769: What triggers the loss of equilibrium in solar eruptions?

**Canonical Submission (Revision Round 2):** All results, derivations, quantitative comparisons with Filippov (2021) and Alt et al. (2021), verification tables, and honest empirical diagnostics (including the withdrawn Jing et al. 2018 null diagnostic and removal of fixed-$n$ `h_crit` validation claims) are maintained in a single canonical write-up:

- **Full revised write-up:** [`submission/SOLUTION.md`](submission/SOLUTION.md)
- **Self-contained verification script:** [`submission/verify.py`](submission/verify.py) (Python 3 stdlib + `numpy` + `scipy` only; run `python3 -W error submission/verify.py`; exits `0` in `~30 s`)
- **Revision log (Rounds 1 & 2):** [`submission/CHANGES.md`](submission/CHANGES.md)
- **Verification output log:** [`verify_output.txt`](verify_output.txt)
- **Physics Commons issue:** <https://github.com/OpenRSI-Foundation/physics-commons/issues/11592>
```
- *(Alternative Option B: overwrite `PC-000769/README.md` with the exact full contents of `submission/SOLUTION.md`.)*
- Re-generate `verify_output.txt` from the updated `submission/verify.py`, push the new commit to `TianyuCodings/physics-commons-solutions`, update the commit SHA in Issue `#11592` `### Materials` from `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` to the new commit SHA, and comment `/recheck` on Issue `#11592`.

---

## Recap of Round-1 Physics Revisions (Retained in Round 2)

1. **Filippov (2021, `arXiv:2103.07231`) & Alt et al. (2021, `arXiv:2010.10607`) attribution & quantitative comparison:** Withdrew `"new physical prediction"` wording for non-monotonic sub-unity $n_{\mathrm{crit}}(\zeta)$; implemented Filippov's exact Eqs. (1)–(26) in `verify.py` Module 2C (`5.27e-9` derivative match); proved strict positivity $n_I(\zeta) > 0$ from $L_{\mathrm{cor}}$; decomposed the $+0.9835$ gap at $\zeta = 0.6871$ ($+0.7450$ vs. $-0.2385$) into $75.7\%$ ($+0.7442$) inductive $n_I$ sign reversal + $24.3\%$ ($+0.2393$) arc-integrated $\sigma_{A'}$ geometry (plus $+0.0283$ PL / $+0.2326$ dipole local-apex shift).
2. **Jing et al. (2018) like-for-like null diagnostic & withdrawal of observed-threshold unification:** Verified local apex $n$ vs. flat $n$ (`AUC = 0.7420`, $n\ge 0.75$: `12/26` E, `0/12` C) against like-for-like local power-law (`11/26` E, `0/12` C, `AUC = 0.7404`) and local dipole (`3/26` E, `0/12` C, `AUC = 0.7212`), confirming our curve does not separate Jing (2018) better than $n$ alone (while Filippov's negative $n_c^{\mathrm{Fil}}$ flags all 12 confined flares as false positives, `AUC = 0.5801`).
3. **Removal of fixed-$n$ `h_crit` validation claims:** Removed Baumgartner et al. (2018)'s $n=1.5$ `h_crit - h_apex`, Duan Q3 `h_crit`, Gupta et al. (2024)'s $n=0.8$ `h_crit/h_center`, and Wang et al. (2017)'s $n=1.5$ `h_crit` from validation claims and `verify.py`, retaining only the two direct tests free of fixed-$n$ or local/arc-averaged conflation: Duan $\cap$ Baumgartner $\Delta\varphi$ vs. $|T_w|$ ($N=12$ kink-stable, `AUC = 1.000, p = 0.00404`; Q3 $N=11$, `p = 0.00606`) and Cheng et al. (2020) $-\delta t_{32}$ vs. $h_c/v_{\mathrm{sr}}$ ($r_s = 0.9072, p = 4.6\times 10^{-5}$; hot channels $r_s = 0.8117, p = 0.0499$).
