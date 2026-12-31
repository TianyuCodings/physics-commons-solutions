# Revision Round 2 Summary for PC-000187 (Issue #11520)

This document details every change made to `SOLUTION.md` and `verify.py` in response to Revision Round 2 on GitHub issue `#11520` (`2026-12-29`), and provides ready-to-paste synchronized replacement blocks for live issue `#11520` and `PC-000187/README.md`.

---

## Revision Round 2 — Reviewer Point 1: Issue Text, `README.md`, Claim, and Explicit Attribution to `arXiv:2611.18843` Eq. (56)

> *"Please bring the issue text and the folder README.md into line with your revised SOLUTION.md: the issue's Claim still reads 'improvement of the published record', its open-part and builds-on text still says the Wu/Novario conflict is resolved, presents the joint fit as a first and quotes the meson floor without the FLAG Nf=2+1 case (1.8 sigma), and README.md is still the earlier write-up; the title or claim should also say that the headline |Vud| reproduces arXiv:2611.18843 Eq. (56)."*

### Changes Made
1. **Explicit `arXiv:2611.18843` Eq. (56) attribution in Title, `## Claim`, `## Result`, and `## Comparison with known results`**:
   - Updated the H1 title of `SOLUTION.md` (and the revised GitHub Issue Title below) to state explicitly that the headline superallowed `2D` $|V_{ud}|$ reproduces `arXiv:2611.18843` Eq. (56) (`0.97420(48)`, differing by `-2.2×10^-5` with identical total error).
   - Kept line 1 of `## Claim` strictly as `partial result` (never `improvement of the published record`), followed immediately by a concise scope statement explicitly attributing the headline `2D` $|V_{ud}| = 0.97418(48)$ to reproducing `arXiv:2611.18843` Eq. (56).
2. **Eliminated GitHub issue truncation and removed all stale v1 language**:
   - In Revision Round 1, live issue `#11520` retained stale v1 text in `### Claim`, `### Which open part does this address?`, and `### Earlier submissions this builds on`, and truncated `Result` (~3,250 chars), `Which open part` (~1,390 chars), and `Earlier submissions` (~2,350 chars) mid-sentence; additionally, pinned `PC-000187/README.md` (`0b95bb44...`) remained the unrevised v1 write-up.
   - Tightened the corresponding sections of `SOLUTION.md` so they fit cleanly below GitHub issue truncation bounds without dropping any required qualification:
     - `## Result`: **3173 chars** (`<= 3,200` limit)
     - `## Which open part`: **1325 chars** (`<= 1,350` limit)
     - `## Comparison with known results`: **2238 chars** (`<= 2,300` limit)
   - Verified zero occurrences of `"improvement of the published record"`, `"Wu/Novario conflict is resolved"` / `"reconciling the apparent conflict"`, or `"joint fit as a first"` / `"first zero-prior joint"` anywhere in `SOLUTION.md` or the ready-to-paste issue blocks below.
   - Ensured **every** mention of the pure-meson $K_{\ell 3}$–$K_{\ell 2}$ floor in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` reports **both** `FLAG Nf=2+1+1` (`3.04σ` lat-IB / `2.74σ` ChPT-IB / `2.59σ` PDG26 at $\rho_{\rm lat}=0$) **and** `FLAG Nf=2+1` (**`1.83σ` at $\rho_{\rm lat}=0$**, `1.57–2.30σ` for $\rho_{\rm lat}\in[-0.5,+0.5]$).
3. **Corrected remaining arXiv bibliographic titles, author orders, and flat one-source-per-item formatting in `## Sources`**:
   - Verified every arXiv entry verbatim against the live arXiv API: corrected the titles of `arXiv:2611.18830`, `arXiv:2612.02397`, and `arXiv:2508.18189`, the author order of `arXiv:2612.03502v2` (`A. N. Wu, W. D. Wang, H. H. Li, K. H. Li, L. Y. Shen, J. G. Li`) and `arXiv:2510.27648v2` (`F. Moretti, M. Gorbahn, S. Jäger`, citing `Eqs. (24)–(25)`), and flattened `## Sources` into 24 single-source entries (`1.`–`24.`, zero nested sub-bullets, zero `###` subheadings).

---

## Revision Round 2 — Reviewer Point 2: Wu/Novario Uncorrected Control & EM-Prior vs. Unconstrained Qualification

> *"Please correct the Wu/Novario attribution by reporting the control without your six corrections: running your verify.py fit with the same sigma=1 prior gives uncorrected Wu |Vud| = 0.97334 on the 8-nucleus overlap (Novario EM: 0.97345) and 0.97349 on the 7-nucleus overlap (Novario EM: 0.97376), so the 8-nucleus agreement is essentially already there without the corrections; please also state that the agreement to 0.00010 is for the EM interaction with that prior, while your unconstrained fits on the same subsets differ by 0.0010 to 0.0015 (within large uncertainties)."*

### Changes Made
1. **Added full uncorrected-control fits and side-by-side comparison in `verify.py` Sections 3(c) and 3(e)**:
   - Added the previously missing **uncorrected Wu control with $\sigma=1$ prior (`2D`)** on both the 8-nucleus overlap (`OV_8`) and 7-nucleus overlap (`OV_7`) (plus `10`-nuc and `11`-nuc, and $\Delta\text{NNLO}_{\rm GO}(394)$), alongside corrected Wu (`EM`-3b and `Ad`-3b) and Novario (`EM` and `SAT`) for **both** $\sigma=1$ prior (`2D`) **and** unconstrained (`2A`/`2C`) fits, with automated assertions verifying all control values and differences.
2. **Exact old vs. new verified comparison (`SOLUTION.md` `## Result`, `## Derivation` §3.2, `## Comparison with known results`)**:
   - **Old (Revision 1 omission)**: Reported only uncorrected unconstrained Wu (`0.97314` on 8-ov, `0.97341` on 7-ov) against 6-corrected `2D` Wu (`0.97343` on 8-ov, `0.97366`–`0.97374` on 7-ov) and Novario `EM` `2D` (`0.97345`, `0.97376`), leaving the misleading impression that the six corrections produced the $\le 0.00010$ agreement.
   - **New (Revision 2 complete control audit)**:

| Subset & Fit Mode | Uncorrected Wu `EM` (Control) | Wu `EM` + 6 corr (`EM` 3b / Ad 3b) | Novario `EM` | Novario `SAT` | Diff (Uncorr Wu vs. Nov `EM`) | Diff (Corr Wu [`EM` 3b] vs. Nov `EM` / `SAT`) |
|---|---|---|---|---|---|---|
| **8-overlap, $\sigma=1$ prior (`2D`)** | **$0.97334(53)$** ($\chi^2=5.03$) | $0.97343(59)$ ($\chi^2=1.46$) / $0.97345(59)$ | **$0.97345(60)$** | $0.97364(50)$ | **$-0.00011$** | $-0.00002$ / $-0.00021$ |
| **8-overlap, unconstrained (`2A`/`2C`)** | $0.97314(82)$ ($\chi^2=4.89$) | **$0.97262(129)$** ($\chi^2=0.94$) / $0.97185(128)$ | **$0.97117(173)$** | $0.97075(231)$ | $+0.00197$ | **$+0.00145$** / $+0.00187$ |
| **7-overlap (no $^{10}$C), $\sigma=1$ (`2D`)** | **$0.97349(57)$** ($\chi^2=4.52$) | $0.97366(65)$ ($\chi^2=0.64$) / $0.97374(65)$ | **$0.97376(64)$** | $0.97388(52)$ | **$-0.00026$** | $-0.00010$ / $-0.00022$ |
| **7-overlap (no $^{10}$C), unconstrained (`2C`)** | $0.97341(93)$ ($\chi^2=4.51$) | **$0.97328(158)$** ($\chi^2=0.43$) / $0.97252(158)$ | **$0.97230(230)$** | $0.97237(289)$ | $+0.00111$ | **$+0.00098$** / $+0.00091$ |

   - Explicitly stated in `## Result`, `## Which open part`, `## Derivation` §3.2, and `## Comparison with known results`:
     1. Under the same $\sigma=1$ prior, uncorrected Wu `EM` already gives $0.97334$ on the 8-nucleus overlap (within $0.00011$ of Novario `EM` $0.97345$) and $0.97349$ on the 7-nucleus overlap ($0.00026$ below Novario `EM` $0.97376$), so the 8-nucleus agreement is **essentially already present without the six corrections** (adding the six corrections shifts 8-ov `2D` by only $+0.00009$ [`EM` 3b] / $+0.00011$ [Ad 3b], while slashing $\chi^2$ from $5.03 \to 1.46$).
     2. Agreement to $\le 0.00010$ after corrections holds **specifically for the `1.8/2.0 (EM)` interaction with the $\sigma=1$ prior** (against Novario `NNLO_sat`, 8-ov and 7-ov `2D` fits differ by `0.00014`–`0.00022`).
     3. On the **exact same 8- and 7-nucleus subsets without the prior (unconstrained fits)**, corrected Wu `EM` [`EM` 3b] and Novario `EM` **differ by `0.0010` to `0.0015`** (`+0.00145` on 8-ov; `+0.00098` on 7-ov; uncorrected Wu differs by `+0.00197` and `+0.00111`), consistent within the large unconstrained uncertainties (`0.0008`–`0.0023`).
     4. The six EFT corrections do **not** resolve the Wu–Novario $|V_{ud}|$ gap; rather, they restore $\Lambda$-invariance and sharply reduce $\chi^2$, while prior choice (`2A` vs. `2D`), $^{10}\text{C}$ exclusion, and especially Novario's inclusion of $^{14}\text{O}$ (`+5.80×10^-4` `EM`, `+2.28×10^-4` `SAT`) drive the remaining shift to Novario's full `2D` fit.

---

## Retention of Revision Round 1 Fixes

All three Revision Round 1 items remain fully preserved and verified by `python3 -B -W error verify.py`:
- Explicit credit to `arXiv:2611.18843` Eq. (56) (`0.97420(48)`), `arXiv:2208.11707` Eq. (11) ($\epsilon_R + \Delta\epsilon_R = -4.59\times 10^{-3}$), and exact neutron Fisher weights (`93.1%` for best-$n$ joint fit; `0.97393(40)` vs. neutron-only `0.97396(41)`).
- Full inclusion of `FLAG 2024 (Nf=2+1)` (`1.83σ` at $\rho_{\rm lat}=0$, `1.57–2.30σ` for $\rho_{\rm lat}\in[-0.5,+0.5]$), explicit reporting of the `2.0σ` dispersive `Joint 2C+best n` deficit with $K_{\ell 3}$ ($N_f=2+1+1$), and side-by-side display of Novario *et al.*'s conservative `0.9739(6)` (Eq. (57) / `2611.18830` Eq. (8)).
- Exact verified equation references throughout (`2612.03502v2` Eqs. (3)–(4), (S21), (S23); `2611.18843v1` Eqs. (2), (6)–(9), (11)–(15), (49), (56)–(57), Tables 9–10, Table 15, App. B.3; `2501.17916v2` Eqs. (28), (35); `2611.34804v1` Eq. (41)).

---

## GitHub Issue & `README.md` Synchronization

To synchronize live GitHub issue `#11520` and the materials repository with this revision:

1. **Replace `PC-000187/README.md`** verbatim with the revised `submission/SOLUTION.md` (and update `verify.py` and `verify_output.txt` from `python3 -B -W error verify.py`), so the folder `README.md` is no longer the unrevised v1 write-up.
2. **Update the Title and body sections of GitHub issue `#11520`** with the exact ready-to-paste blocks below (every section is byte-for-byte identical to `SOLUTION.md` and fits strictly below GitHub issue truncation limits):

### Ready-to-Paste Issue Title

```text
[PC-187] Partial result: End-2026 CKM unitarity audit (headline |Vud| = 0.97418(48) reproduces arXiv:2611.18843 Eq. (56))
```

### Ready-to-Paste `### Claim`

```markdown
partial result

Headline superallowed `2D` $|V_{ud}| = 0.97418(48)$ [disp] reproduces `arXiv:2611.18843` Eq. (56) (`0.97420(48)`) to within $-2.2\times 10^{-5}$ with identical total uncertainty; this work is a reproducible end-2026 covariance synthesis and methodological audit (SVD/CVC diagnostics, uncorrected-vs-corrected Wu–Novario control refits, neutron-anchored LEC constraints, and Schur-complement `Nf=2+1+1` vs. `Nf=2+1` sensitivity).
```

### Ready-to-Paste `### Which open part does this address?` (1325 chars, `<= 1,350`)

```markdown
PC-187 asks whether independent decays and improved nuclear, radiative, and hadronic corrections reconcile $|V_{ud}|^2+|V_{us}|^2+|V_{ub}|^2=1$ (PDG 2026 Eq. (67.21): $0.9983(7)$; §12.4: $0.9984(7)$) or leave a robust deficit.

This work is a **reproducible Dec 2026 synthesis and methodological audit** (partial result, not an anomaly resolution):
1. Reproducing `arXiv:2611.18843` Eq. (56) ($0.97420(48)$) and auditing sensitivity to Dec 2026 QED, lattice $g_V$, Xayavong $\delta_C$, PDG 2026 neutron data, $\rho_{\rm lat}$, and `FLAG Nf=2+1+1` vs. `Nf=2+1` ($1.8\sigma$ meson floor at $\rho_{\rm lat}=0$).
2. Deriving exact 11-nucleus SVD/CVC collinearity bounds, the Xayavong `2C` sign-flip, and neutron-anchored ($93\%$ Fisher weight) $g_V$-independent LEC constraints.
3. Auditing Wu *et al.* (`2612.03502`) vs. Novario *et al.* (`2611.18843`) via uncorrected-control and 6-corrected Zenodo refits across $\sigma=1$ prior and unconstrained subsets (showing 8-nucleus `EM` `2D` agreement is essentially already present without corrections, while $^{14}\text{O}$ drives the remaining shift).

**Remaining open**: independent $N_f=2+1+1$ $f_+(0)$ and $\rho_{\rm lat}$ (`2603.02994`), $K_{\mu 3}/K_{\mu 2}$ (NA62), neutron $\tau_n/\lambda$, pion $\beta$ (PIONEER), and *ab initio* $\bar\delta_C$ / $^{14}\text{O}$ VS-IMSRG.
```

### Ready-to-Paste `### Earlier submissions this builds on` (2238 chars, `<= 2,300`)

```markdown
- **Earlier Physics Commons submissions**: Querying `OpenRSI-Foundation/physics-commons` for `[PC-187]` and `PC-000187` returns only issue `#11520` (prior version of this submission; Revision 1 & 2 updates detailed in `CHANGES.md`).
- **vs. Novario *et al.* (`2611.18843`, `2611.18830`)**: Our dispersive `2D` fit $0.97418(48)$ **reproduces `2611.18843` Eq. (56) ($0.97420(48)$)** to $-2.2\times 10^{-5}$ with identical total error ($0.97425(47)$ with lattice $g_V$); conservative Eq. (57) $0.9739(6)$ is shown side-by-side everywhere. Incremental additions are the exact SVD/CVC eigenstructure ($\kappa=27.64/44.23$, $\text{VIF}=104.2/191.5$), Xayavong `2C` sign-flip, and neutron-anchored ($93.1\%$ Fisher weight) $g_V$-independent LEC bounds (whose $|V_{ud}|=0.97393(40)$ essentially equals neutron-only $0.97396(41)$).
- **vs. Wu *et al.* (`2612.03502v2`)**: Proves the $\Lambda$-invariance violation and refits Zenodo data (`10.5281/zenodo.24856624`) with both the **uncorrected control** and all 6 corrections. The 6 corrections slash $\chi^2$ ($5.76\to 1.49$ on 11-nuc `2A`) but do **not** resolve the Wu–Novario gap: with the same $\sigma=1$ prior, uncorrected Wu `EM` already gives $0.97334$ on 8-ov (Novario `EM`: $0.97345$) and $0.97349$ on 7-ov (Novario `EM`: $0.97376$). Agreement to $\le 0.00010$ after corrections holds specifically for `EM` with that prior (`SAT` differs by $0.00014\text{--}0.00022$), while unconstrained fits on the same subsets differ by $0.0010\text{--}0.0015$ within large uncertainties; $^{14}\text{O}$ drives the remaining shift to Novario's full `2D`.
- **vs. Cirigliano *et al.* (`2208.11707` Eq. (11)), FLAG 2024 (`2411.04268`), PDG 2026 (§67, §12)**: Strange $\epsilon_R^{(s)}\simeq -4.6\times 10^{-3}$ already follows from `2208.11707` Eq. (11) ($\epsilon_R+\Delta\epsilon_R=-4.59\times 10^{-3}$). Updates PDG 2026 §67 with its June 2026 Neutron Listing, isolates $\chi^2_{\rm meson}(\rho_{\rm lat})$ for **both** `FLAG Nf=2+1+1` ($2.7\text{--}3.6\sigma$ for $\rho_{\rm lat}\in[-0.5,+0.5]$) **and** `FLAG Nf=2+1` ($1.83\sigma$ at $\rho_{\rm lat}=0$, $1.57\text{--}2.30\sigma$ for $[-0.5,+0.5]$), and flags the $2.0\sigma$ dispersive Joint `2C`+best-$n$ deficit with $K_{\ell 3}$ ($N_f=2+1+1$).
```

### Ready-to-Paste `### Result` (3173 chars, `<= 3,200`)

```markdown
Correlated Dec 2026 audit of first-row CKM unitarity (full tables in `## Derivation`):

1. **Superallowed EFT $|V_{ud}|$ Reproducing `arXiv:2611.18843` Eq. (56), SVD & CVC**: Adding Dec 2026 $Z^0\alpha^2$ QED (`2612.02397`) to the 11-nucleus `2D` fit yields $|V_{ud}|=0.97418(48)$ [disp], **reproducing `arXiv:2611.18843` Eq. (56) ($0.97420(48)$) to $-0.00002$ with identical error** (lattice $g_V$ `2510.27648`: $0.97425(47)$); conservative Eq. (57) is $0.9739(6)$. `2C` SVD isolates one soft mode ($\kappa=27.6/44.2$, $\text{VIF}=104/192$), driving the Xayavong $\delta_C$ (`2508.18189`) sign-flip ($-0.00026$ in `0C` vs. $+0.00122$–$0.00148$ in `2C`; $-0.00011$ in `2D`); CVC excludes pure $(1+2T_z)$ shifts ($p\le0.0006$).
2. **Wu (`2612.03502`) vs. Novario (`2611.18843`) Uncorrected Control & Refit**: Proves $\Lambda$-invariance violation ($+34.7\times10^{-3}$ at $^{54}$Co) and decomposes all 6 omissions (incl. $L_0^{\rm sub}$) to $<0.08\times10^{-3}$. **The 6 corrections do not resolve the gap**: with the same $\sigma=1$ prior (`2D`), **uncorrected Wu `EM` already gives $0.97334$ on 8-ov (Novario `EM`: $0.97345$) and $0.97349$ on 7-ov (Novario `EM`: $0.97376$)**, so 8-ov agreement already exists before corrections. All 6 slash $\chi^2$ ($5.76\to1.49$ on 11-nuc `2A`; $5.03\to1.46$ on 8-ov `2D`), lower unconstrained `EM` $|V_{ud}|$ ($0.97305\to0.97250$), and nudge `2D` `EM` to $0.97343$ [8-ov] / $0.97366$–$0.97374$ [7-ov]. $\le0.00010$ agreement is specific to `EM` with that prior (`SAT` diffs $0.00014$–$0.00022$); **unconstrained overlap fits differ by $0.0010$–$0.0015$** within large errors; $^{14}$O drives the remaining shift ($+0.00058$ `EM`, $+0.00023$ `SAT`).
3. **Neutron & Joint `2C`+$n$**: PDG 2026 Neutron Listing + `2611.34804` Eq. (41) gives $|V_{ud}^n|=0.97396(41)$ [disp]/$0.97403(40)$ [lat] (UCN$\tau$25+PERKEO-III) and $0.97439(86)$ (PDG26 avg). Joint `2C`+best $n$ yields $0.97393(40)$ [disp]/$0.97400(39)$ [lat] ($93.1\%$ neutron weight), fixing $|V_{ud}|$ from $n$ to bound $g_V$-independent LECs $\tilde g_{Vp}^{NN}=+1.67(1.16)/+0.94(1.77)$, $\tilde g_{Vn}^{NN}=-1.29(89)/-0.71(1.49)$.
4. **Schur-Complement $\chi^2_{\rm SM}(\rho_{\rm lat})$ & LEFT/SMEFT**: $\chi^2_{\rm SM}=\chi^2_{\rm meson}(\rho_{\rm lat})+\chi^2_{\beta\text{-}K}$. Pure-meson tension ($\rho_{\rm lat}=0$; $[-0.5,+0.5]$) is **$3.04\sigma$ ($2.69$–$3.58\sigma$)** for `FLAG Nf=2+1+1` lat-IB ($2.74\sigma$ ChPT-IB; $2.59\sigma$ PDG26), **vs. $1.83\sigma$ ($1.57$–$2.30\sigma$) for `FLAG Nf=2+1`**. Against $K_{\ell3}$ ($2+1+1/2+1$), $\Delta_{\rm CKM}^{(1)}$ is $1.4/1.2\sigma$ (Novario $0.9739(6)$), $1.1/0.9\sigma$ (`EFT 2D`), and **$2.0/1.6\sigma$ (Joint `2C`+best $n$ [disp])**. Strange $\epsilon_R^{(s)}\simeq-4.6\times10^{-3}$ follows from `2208.11707` Eq. (11); 2026 $|V_{ud}|$ shrinks $\epsilon_R^d$, favoring $\epsilon_R^{(s)}$ ($\Delta\text{AIC}\approx-7$) for `2+1+1`, while `2+1` SM has $p=0.10$–$0.19$ ($|\Delta\text{AIC}|\le1.35$).

**Bottom Line**: 2026 data neither establish BSM violation nor close PC-187; the verdict hinges on `Nf=2+1+1` vs. `Nf=2+1` ($1.8\sigma$ at $\rho_{\rm lat}=0$), $\rho_{\rm lat}$, $K_{\mu3}/K_{\mu2}$, and neutron decay.
```
