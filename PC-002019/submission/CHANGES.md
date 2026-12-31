# Revision Changes for PC-002019 (Issue #14913)

This revision addresses both reviewer requests on Physics Commons issue `#14913` in full, corrects table/equation/reference/wording discrepancies uncovered during a pre-`/recheck` audit of the opened arXiv sources, and optimizes `verify.py` (single-threaded BLAS per worker + `ProcessPoolExecutor` with independent noP/BCS chain scheduling, $H_p/H_m$ block reuse, deferred $df/dg$ evaluation, and vectorized `build_Sk`) so bare `python3 -W error verify.py` (tested from `/tmp`) exits `0` with zero warnings in **`~30–33 s`** (reproducing every number identically).

---

## Response to Reviewer Request 1

> *1. Please correct the selection rule in Result item 2 and SOLUTION Section 2c: Z=82 = 70 + 0h11/2 and N=126 = 112 + 0i13/2 are intruder closures, and your table gives D_s = -24,217 against D_s^mes = -45,903 for 208Pb, so D_s is not close to D_s^mes. State which mechanism accounts for the N=126 extremum (for example relative to N=114) and revise the 'HO-dominated' exponent set that includes 208Pb and 68Ni.*

### What was wrong (Old)
- **Result item 2 & Section 2c** previously classified $N=126$ alongside $N=8, 20, 40, 70$ as an "HO-dominated closure" where the $U(3)$ sum rule "strongly cancel[s] $D_s^{\rm nuc}$, leaving $D_s \approx D_s^{\rm mes}$" for $^{68}\mathrm{Ni}$ and $^{208}\mathrm{Pb}$.
- **Result item 3 & Section 4a** defined a 4-nucleus "HO-dominated" exponent set `HO4` = $\{^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{68}\mathrm{Ni}, {}^{208}\mathrm{Pb}\}$ giving $\beta_{\rm HO4} \in [2.139, 2.165]$, despite $^{68}\mathrm{Ni}$ ($Z=28 = 20+0f_{7/2}$, $N=40$) being mixed HO+SO and $^{208}\mathrm{Pb}$ ($Z=82 = 70+0h_{11/2}$, $N=126 = 112+0i_{13/2}$) being a doubly spin-orbit intruder closure.

### How it was fixed (New)
1. **Corrected Shell-Class Taxonomy (Result item 2 & Section 2c)**:
   - Separated magic/sub-magic nuclei strictly by true nuclear shell content:
     - **Pure doubly-HO closures** ($Z,N \in \{2, 8, 20, 40, 70, 112\}$, zero intruders, verified across all 6 EDFs): $^{16}\mathrm{O}\,(8,8)$, $^{40}\mathrm{Ca}\,(20,20)$, $^{60}\mathrm{Ca}\,(20,40)$, and spherical benchmarks $^{80}\mathrm{Zr}\,(40,40)$ and $^{110}\mathrm{Zr}\,(40,70)$. Only here does $D_s$ stay close to $D_s^{\rm mes}$ up to finite-well residuals (DD-ME2 Coulomb OFF: $^{40}\mathrm{Ca}$: $-931.1$ vs. $-1{,}062.1$ [$+12.3\%$]; $^{80}\mathrm{Zr}$: $-5{,}428.9$ vs. $-5{,}066.2$ [$-7.2\%$]; $^{110}\mathrm{Zr}$: $-9{,}685.6$ vs. $-9{,}309.2$ [$-4.0\%$]).
     - **Mixed HO + spin-orbit intruder closures**: $^{48}\mathrm{Ca}\,(20\text{ HO}, 28\text{ SO})$, **$^{68}\mathrm{Ni}\,(28\text{ SO}, 40\text{ HO})$** ($D_s = -1{,}948.5$ vs. $D_s^{\rm mes} = -3{,}539.9$, $D_s^{\rm nuc}/|D_s^{\rm mes}| = +45.0\%$ driven by $p\,0f_{7/2} = +1{,}407$), and $^{90}\mathrm{Zr}\,(40\text{ HO}, 50\text{ SO})$.
     - **Doubly spin-orbit intruder closures**: $^{56}\mathrm{Ni}$, $^{78}\mathrm{Ni}$, $^{100}\mathrm{Sn}$, $^{132}\mathrm{Sn}$, and **$^{208}\mathrm{Pb}\,(Z=82 = 70+0h_{11/2},\, N=126 = 112+0i_{13/2})$**, where $D_s = -24{,}217.3$ vs. $D_s^{\rm mes} = -45{,}903.3$ ($D_s^p = +6{,}373.8$ from $N_{\rm osc}\le 4$ core $-8{,}466.9$ plus $p\,0h_{11/2} = +14{,}840.6$; $D_s^n = +15{,}312.2$ from $N_{\rm osc}\le 5$ core $-8{,}932.9$ plus $n\,0i_{13/2} = +24{,}245.1$; total $D_s^{\rm nuc} = +21{,}685.9$, cancelling **$47.2\%$** of $|D_s^{\rm mes}|$ — explicitly NOT close to $D_s^{\rm mes}$).
2. **Microscopic RMF Mechanism of the $N=126$ Extremum (Result item 2, Section 2c, Section 4b, `verify.py` Secs. 2–4)**:
   - Replaced the flawed global HO-vs-intruder dichotomy with the local valence-slope rule ($\Delta|D_s|/\Delta N$ governed by the sign of the valence orbital shear $\mathcal{S}_a$) and derived the distinct **intruder-before-completion level-inversion mechanism** for $N=114 \to 126 \to 132$:
     - Inside the $N=82\text{–}126$ major shell, strong spin-orbit splitting pushes the $N_{\rm osc}=6$ intruder $0i_{13/2}$ (HO weight $+315$) *below* the final three low-$l$/spin-down orbitals of $N_{\rm osc}=5$ ($1f_{5/2}\;[-78]$, $2p_{3/2}\;[-67]$, $2p_{1/2}\;[-41]$, combined $-186$).
     - At **$N=114$ ($^{196}\mathrm{Pb}$)**, filling $0i_{13/2}$ before closing $N_{\rm osc}=5$ creates a **double positive excess**: unclosed $N_{\rm osc}=5$ ($+12{,}151.7$) *plus* $0i_{13/2}$ ($+22{,}723.1$), yielding $D_s^n = +28{,}774.1$ ($76.9\%$ cancellation of $D_s^{\rm mes} = -44{,}428.9$, minimum $D_s = -10{,}243.5$).
     - From **$N=114 \to 126$**, filling $1f_{5/2}$ ($-6{,}624$), $2p_{3/2}$ ($-5{,}205$), and $2p_{1/2}$ ($-3{,}068$) contributes $-14{,}896.8$ and **closes the $N_{\rm osc}=5$ shell** (its sum drops from $+12{,}151.7$ to $-2{,}075.0$), slashing $D_s^n$ to $+15{,}312.2$ and driving $|D_s|$ steeply upward ($\approx +1{,}164$/neutron) from $10{,}243.5$ to $24{,}217.3$ (recovering from $76.9\%$ cancellation back to the $47.2\%$ double-intruder baseline).
     - Above **$N=126$**, crossing the magic gap switches filling to high-$l$ $N_{\rm osc}=6$ orbitals ($1g_{9/2}$ or $0i_{11/2}$), producing a **universal sharp downward slope kink** across all EDFs and Coulomb settings: a shallow local maximum when diffuse weakly bound $1g_{9/2}$ fills first (DD-ME2 OFF: $+1{,}164 \to -13$/n, $^{208}\mathrm{Pb} = -24{,}217.3 \to {}^{214}\mathrm{Pb} = -24{,}143.7$; NL3 OFF: $+1{,}140 \to -19$/n), and a $\sim 3\times$ downward slope kink when compact $0i_{11/2}$ fills first or mixes under BCS pairing (FSUGold OFF: $+1{,}161 \to +370$/n; DD-ME2 ON: $+1{,}186 \to +426$/n).
3. **Revised Pure-HO Exponent Set**:
   - **Removed** `HO4` ($\{^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{68}\mathrm{Ni}, {}^{208}\mathrm{Pb}\}$, old $\beta_{\rm HO4} \in [2.139, 2.165]$) completely from `SOLUTION.md` and `verify.py`.
   - **Replaced** with the genuine **pure doubly-HO spherical benchmark set** $\{^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{60}\mathrm{Ca}, {}^{80}\mathrm{Zr}, {}^{110}\mathrm{Zr}\}$, giving **$\beta_{\rm pure\text{-}HO} \in [2.415, 2.441]$** (Coulomb OFF; DD-ME2 $2.432$) and **$[2.434, 2.460]$** (Coulomb ON; DD-ME2 $2.446$).

---

## Response to Reviewer Request 2

> *2. Please revise the exponent claims in Result item 3, Section 4a and the answer to the core question: the bands use only 6 nuclei (the set tabulated in 2605.12023) or 4, while a log-log fit to your Coulomb-off DD-ME2 values gives about 1.95 for all ten, 2.11 without 78Ni, and 1.85 for the six without 16O. Report the dependence on the fit set and drop or justify 'strictly above Skyrme' and 'cleanly distinguishes' (beta_tot near 2 follows from the assumed A^2 D_N term).*

### What was wrong (Old)
- **Result item 3 & Section 4a** reported only three narrow bands based on 6 nuclei (`2605.12023` Table II: `[2.017, 2.057]` OFF, `[2.071, 2.116]` ON) or 4 mislabeled nuclei (`HO4`: `[2.139, 2.165]`), and claimed: *"All three bands lie strictly below the liquid-drop limit $7/3 = 2.333$ and linear Walecka QHD-I ($2.26$), and strictly above generalized Skyrme ($1.70\text{–}1.92$) and spectral-function ($1.0$) scaling."*
- **Answer to the core open question (Result item 5)** claimed: *"Controlled relativistic nuclear EDF theory cleanly distinguishes the collective RMF exponent ($\beta_{\rm surf} = 2.02\text{–}2.16$) and total QCD exponent ($\beta_{\rm tot} = 2.00\text{–}2.02$) from liquid-drop ($7/3$), Skyrme ($1.70\text{–}1.92$), and spectral-function ($1.0$) scaling."*

### How it was fixed (New)
1. **Complete Fit-Set Sensitivity Table (Result item 3, Section 4a, `verify.py` Secs. 3C & 4)**:
   - Reported all fit sets across all 6 EDFs (Coulomb OFF and ON) and 51-isotope Ca+Sn+Pb chains (noP and BCS), including log-rms residuals:
     - **All 10 magic/sub-magic nuclei**: DD-ME2 OFF **`1.951`** ($\mathrm{rms}_{\ln}=1.798$, 6-EDF `[1.946, 2.067]`) | ON **`2.085`** (`[2.083, 2.139]`).
     - **All 10 without $^{78}\mathrm{Ni}$ (9 nuclei)**: DD-ME2 OFF **`2.112`** ($\mathrm{rms}_{\ln}=0.754$, 6-EDF `[2.095, 2.134]`) | ON **`2.171`** (`[2.159, 2.194]`).
     - **`2605.12023` Table II (6 nuclei)**: DD-ME2 OFF **`2.020`** ($\mathrm{rms}_{\ln}=0.299$, 6-EDF `[2.017, 2.057]`) | ON **`2.071`** (`[2.071, 2.116]`).
     - **`2605.12023` Table II without $^{16}\mathrm{O}$ (5 nuclei, $A\ge 40$)**: DD-ME2 OFF **`1.850`** ($\mathrm{rms}_{\ln}=0.304$, 6-EDF `[1.845, 1.907]`) | ON **`1.935`** (`[1.935, 2.007]`).
     - **Stable doubly-magic (5 nuclei)**: `[2.175, 2.199]` (OFF) | `[2.216, 2.246]` (ON).
     - **Pure doubly-HO spherical (5 nuclei)**: `[2.415, 2.441]` (OFF) | `[2.434, 2.460]` (ON).
     - **Mixed HO+SO (3 nuclei)**: `[3.085, 3.189]` (OFF) | `[3.084, 3.186]` (ON).
     - **Doubly-SO heavy (`100Sn, 132Sn, 208Pb`, 3 nuclei)**: `[2.920, 3.165]` (OFF) | `[3.141, 3.358]` (ON).
     - **Full Ca+Sn+Pb isotopic chains (51 isotopes, 3 EDFs)**: `2.100–2.151` (noP OFF), `2.177–2.213` (BCS OFF), `2.197` (DD-ME2 noP ON), `2.277` (DD-ME2 BCS ON).
     - **Meson-field shear $D_s^{\rm mes}$ (fit-set robust!)**: `[2.269, 2.346]` across all magic and Ca+Sn+Pb chain ensembles spanning up to $A=208$ ($\mathrm{rms}_{\ln} \le 0.081$; and `[2.212, 2.231]` on the lighter $A \le 110$ pure-HO set).
   - Showed analytically why fit-set sensitivity ($\Delta\beta_{\rm set} \approx 0.3\text{–}0.6$) dominates EDF sensitivity ($\Delta\beta_{\rm EDF} \approx 0.03\text{–}0.12$): within a fixed intruder class, $\beta_{\rm eff} = \beta_{\rm mes} + (\beta_{\rm mes}-2)D_s^{\rm nuc}/|D_s| > \beta_{\rm mes}$, whereas mixing light pure-HO nuclei with heavy doubly-SO intruder nuclei tilts the log-log slope downward below $\beta_{\rm mes}$.
2. **Dropped `'strictly above Skyrme'` and `'cleanly distinguishes'` & Proved $\beta_{\rm tot}$ Bulk Dilution (Result items 3 & 5, Section 4a, `verify.py` Sec. 3D)**:
   - Dropped *"strictly above generalized Skyrme"* completely, explicitly highlighting that `2605.12023` Table II without $^{16}\mathrm{O}$ yields $\beta_{\rm surf} \in [1.845, 1.907]$ (Coulomb OFF), directly overlapping generalized Skyrme scaling ($1.70\text{–}1.92$).
   - Proved the exact dilution identity $\beta_{\rm tot}(A) = 2 + (\beta_{\rm surf}(A) - 2)\,f_{\rm surf}(A)$ for $D_{\rm tot} = D_{\rm surf} + A^2 D_N(0)$ and tabulated RMF vs. Liquid Drop ($-0.16 A^{7/3}$) vs. Skyrme-like ($-1.62 A^{1.80}$) across all four magic fit sets for $D_N = -1.5$ and $-4.0$ (plus $-2.0$ in `verify.py`): for $D_N = -4.0$ ($^{208}\mathrm{Pb}$ $f_{\rm surf} = 12.3\%$), all three models collapse into $[1.969, 2.051]$ (and RMF on Table II without $^{16}\mathrm{O}$ drops slightly below $2$ to $1.971\text{–}1.988$). Explicitly stated that $\beta_{\rm tot} \approx 2$ follows from the assumed $A^2 D_N$ term rather than RMF dynamics.
   - Rewrote the **Answer to the core open question** (Result item 5) to drop *"cleanly distinguishes"* via a global power-law exponent $\beta_{\rm surf}$ or $\beta_{\rm tot}$, stating instead that RMF distinguishes itself from featureless liquid-drop, Skyrme, and spectral-function trends through its **two-component microscopic signature** (fit-set-robust meson-field baseline $D_s^{\rm mes} \propto -A^{2.27\text{–}2.35}$ modulated by large $\mathcal{O}(A^2)$ shell-closure oscillations).

---

## Additional Citation & Reference Fixes (from Direct Source Inspection)

1. Corrected `arXiv:2605.12023` table numbering from `Table 1` to **`Table II`** (`\label{tab}`; Table I is the DD-ME2 parameter table `\label{DD-ME2}`) throughout `SOLUTION.md` and `verify.py`.
2. Removed the unverified journal reference (`Phys. Rev. C 114, 024343`) for `arXiv:2605.12023` (arXiv metadata lists no journal reference).
3. Replaced erroneous `.tex` line-number/label references (`hep-ph/0302007` "Eqs. (251), (489), (510), (534)" $\to$ `Sec. 2`; `hep-ph/0509158` "Eq. (21)" $\to$ `Sec. 3`; `2611.36693` "Eq. (59)" $\to$ `Sec. V`).
4. Removed two unused references from `## Sources` (`arXiv:2603.22223` and `arXiv:hep-ph/0007031`), fixed bibliographic metadata for `arXiv:2312.12984` (*Phys. Rev. D* **110**, 034002, DOI `10.1103/PhysRevD.110.034002`) and `arXiv:0709.2699` (exact title), added inline citations for every listed arXiv source (`2303.08347`, `nucl-th/9607039`, `nucl-th/0205009`, `nucl-th/0504034`, `0709.2699`, `0909.1432`, `hep-ph/0210165`, `hep-ph/0504027`, `2304.05994`, `2312.12984`), and added issue `#14913`.
5. Completed pre-`/recheck` numerical, dimensional, and wording audit: fixed 4-decimal charge weights ($M_{{\rm em}/n}=0.1267 < M_{{\rm em}/\rm mes}=0.1528 < M_{{\rm em}/p}=0.1790$), two bulk-dilution double-rounding entries (`2.011`, `2.108`), $^{208}\mathrm{Pb}$ $2p_{3/2}$ rounding (`-5,205`), $^{90}\mathrm{Zr}$ $N_{\rm sh}=12$ $D_p$/$D_s$ and $3.8\%$ $|D_p-D_s|/|D_s|$ statements, DVCS Fisher calibration ($3\%\text{–}6\%$) and EIcC $n=2$ Wald vs. profiled SNR ($1.28/1.29$, $1.60/1.63$), dimensional $(\hbar c)^2$ / $e E_r$ consistency across Sections 1–3, and restricted "exact" strictly to proved mathematical identities.
