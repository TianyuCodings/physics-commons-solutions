# Changes Addressing Reviewer Requests on Issue #14846 (PC-001435)

This revision directly addresses all three reviewer points raised on [Issue #14846](https://github.com/OpenRSI-Foundation/physics-commons/issues/14846), removes every circular (data-peeking) peak selection and ad-hoc shift from `verify.py` and `SOLUTION.md`, reconciles the steep-slope contradiction for branch `(j)`, commits to one unambiguous `(h)` assignment (`2S_{3/2} -> 2S_e`) while retiring `1S3/2_2Se`, and honestly narrows the overall claim from `improvement of the published record` to **`partial result`**.

---

## Summary of Claim & Scope Revision

| Aspect | Previous Submission (`#14846`) | Revised Submission |
|---|---|---|
| `## Claim` classification | `improvement of the published record` | **`partial result`** |
| Branch `(h)` assignment | Split between weak `1S3/2_2Se` centroid (`30.0 meV` RMS) and an above-`(g)` multiplet (`+106.8 meV` bias, hand-shifted `-35 meV` to `+71.8 meV`) | **Single assignment: `2S_{3/2} -> 2S_e`** (`1S3/2_2Se` explicitly ruled out: `0/6` resolved in LK+CI even at narrow broadening; `56–127 meV` *below* `(g)` in atomistic TB). Data-independent prolate-broadened TB `-A''` peak resolves in `5/5` dots (`D=40..28 A`, `71–81% 2Se`) vs `2/5` uniform, hitting `RMS = 21.7 meV` (0-shift rank `1/7`, obs-slope rank `1/6`) vs Wang & Zunger fine-structure-corrected `(h)` and `RMS = 69.0 meV` (`bias +68.2 meV`, obs-slope rank `1/6`) vs raw NB96 `(h)`; spherical 6-band LK+CI misses raw `(h)` by `+124.1 to +258.7 meV` (`+160.2 meV` with exact $V_h = 3.5\text{ eV}$ inside CI). |
| Branch `(j)` peak extraction | Circular nearest `-A''` peak within $\pm 160\text{ meV}$ of experimental `(j)` trend line (`RMS = 42.5 meV`, `bias = +1.5 meV`, `slope = 1.93`) | **Retired and audited** (fits a fake `+150 meV` line at `36.7 meV` better than real `(j)` at `47.9 meV`). Replaced by **7 strictly data-independent rules** tested against shifted ($\pm 50, \pm 100, \pm 150\text{ meV}$) and re-sloped ($s \in [0.0, 4.5]$) control lines. |
| Branch `(j)` status & steep-slope states | Contradictorily rejected NB96's `(j)` candidates (`slope 3.5–5.0`) while including `4P3/2_2Pe`, `4P5/2_2Pe`, `2P1/2_2Pe` in the proposed `(j)` composite | **Reconciled & narrowed to a rigorous negative slope obstruction**: `4P3/2_2Pe` (`4.26`), `4P5/2_2Pe` (`4.25`), `2P1/2_2Pe` (`4.09`), and omitted `2F9/2_1Fe`/`1G9/2_1Ge`/`1D7/2_2De` (`4.09–4.69`) are **withdrawn** as co-equal `(j)` carriers. Exact Hellmann–Feynman virial lower bound proves non-SO states satisfy `slope >= 4.61` and even pure SO states satisfy `slope >= 2.36` at $R=36\text{ \AA}$. Best data-independent feature (`max-|1D_so,1De>` `-A''` peak) beats all shifted controls (`RMS = 61.3 meV`, `bias = +3.9 meV`, `0-shift rank 1/7`) but fails re-sloped controls (`slope = 2.63`, `obs-slope rank 6/10`; diabatic centroid `slope = 2.22`, `2.07` at $V_h=3.5\text{ eV}$). Branch `(j)`'s `1.49` slope is explicitly reported as **open**. |
| Finite valence barrier check | Ad-hoc `-35 meV` hand subtraction applied to `V_h = inf` peak curve (`previous/verify.py` line 1408) | **Retired**. Replaced by exact `FiniteVhLK6Kane` ($V_h = 3.5\text{ eV}$) solved **inside full Coulomb CI** (Part 3D), showing that because finite $V_h$ lowers $E_1(R)$ as well, the fixed-$E_1$ `(h)` residual worsens to `+160.2 meV` (`RMS = 166.0 meV`) and the diabatic `|1D_so,1De>` `(j)` slope remains `2.07 > 2.0`. |
| Unopened references | Cited Bohórquez-Quincos et al. (2024, `arXiv:2409.19809`) | **Removed** (only the 4 sources directly downloaded and read in full are cited in `## Sources`). |

---

## Point-by-Point Response to Reviewer Comments

### Point 1
> *"1. Please replace the comparison in verify.py Part 4B (and SOLUTION.md result 3), which picks at each size the -A'' peak nearest the experimental (j) trend line, with a rule fixed without reference to the data (for example a named state set or a continuously tracked, intensity-weighted feature), and show that it fits the data better than it fits shifted or re-sloped control lines."*

**What was wrong previously**:
- `previous/verify.py` lines 1393–1397 computed `j_ref = 0.752 + 1.489 * (E1 - 1.839)` and selected `min(jc, key=lambda x: abs(x - j_ref))` within $\pm 160\text{ meV}$ at each radius. Because high-energy $-A''(E)$ spectra contain dense peaks spaced by $\sim 120\text{--}180\text{ meV}$, this rule staircase-hopped across multiple steep branches to manufacture an artificial `42.5 meV` RMS (`slope = 1.93`).

**Changes made in `verify.py` (Part 4B) and `SOLUTION.md` (Result 3 & Derivation §4)**:
1. **Explicit failure audit of the retired circular rule**: Running the same nearest-peak picker against fake shifted target lines $\Delta E \in \{-150, -100, -50, 0, +50, +100, +150\}\text{ meV}$ on the converged `E_cut_pair = 1.70 eV` grid yields RMS values of `59.4, 49.9, 44.2, 47.9, 45.3, 48.8, 36.7 meV` — fitting a fake `+150 meV` shifted line (`36.7 meV`) *better* than the real `(j)` branch (`47.9 meV`). This circular rule is permanently retired (kept only as a negative control assertion `assert circ_rms[0.15] < circ_rms[0.0]`).
2. **Replacement with 7 strictly data-independent rules + shifted/re-sloped control-line test (`eval_control_lines`)**: Every rule is fixed purely from wavefunctions or spectral continuity without referencing experimental `(j)` energies or slopes, and is tested against the 9 digitized `(j)` points, 6 shifted controls ($\pm 50, \pm 100, \pm 150\text{ meV}$), and 10 re-sloped controls ($s \in [0.00, 4.50]$ pivoted at $(\bar E_1, \overline{\Delta E})$):

| Strictly Data-Independent `(j)` Rule | RMS vs `(j)` (meV) | MAE (meV) | Bias (meV) | Pred. Slope (obs `1.49`) | 0-Shift Rank (best shift) | Obs-Slope Rank (best $s$) |
|---|---:|---:|---:|---:|---|---|
| Fixed set: NB96 7 `(j)` candidates | 113.5 | 96.0 | +28.8 | 3.94 | `2/7` (`+50 meV`: 111.8) | `8/10` (`s=4.00`: 30.3) |
| Fixed set: Previous proposed `(j)` composite | 116.1 | 97.2 | +30.7 | 4.01 | `2/7` (`+50 meV`: 113.6) | `8/10` (`s=4.00`: 31.0) |
| Fixed set: `4P3/2 + 4P5/2 + 2P1/2 -> 2Pe` | 130.3 | 109.9 | +52.4 | 4.18 | `3/7` (`+50 meV`: 119.3) | `8/10` (`s=4.00`: 53.3) |
| Fixed set: Adiabatic `1D_so -> 1De` labels | 94.6 | 76.4 | +29.6 | 3.51 | `2/7` (`+50 meV`: 92.1) | `8/10` (`s=3.50`: 30.2) |
| Continuously tracked `-A''` Branch X (seeded by wavefunction `max-|1D_so,1De>` at $R=44\text{ \AA}$) | 104.0 | 85.8 | +37.0 | 3.68 | `2/7` (`+50 meV`: 98.0) | `8/10` (`s=3.50`: 38.6) |
| Diabatic `|1D_so, 1De>` $f$-weighted centroid | 51.6 | 37.5 | -34.7 | 2.22 | `2/7` (`-50 meV`: 41.2) | `4/10` (`s=2.00`: 37.4) |
| Data-independent `max-|1D_so, 1De>` `-A''` peak | **61.3** | **52.6** | **+3.9** | **2.63** | **`1/7`** (`+0 meV`: 61.3 vs `76.6–165.6`) | `6/10` (`s=2.50`: 29.5 vs `s=1.49`: 57.9) |

3. **Honest outcome**: The data-independent `max-|1D_so, 1De>` `-A''` peak beats all 6 shifted control lines (`0-shift rank 1/7`, bias `+3.9 meV`), confirming that the diabatic split-off $1D_h^{\text{so}} \to 1D_e$ manifold is the closest allowed energy-scale match in the `(j)` window — **but it fails re-sloped control lines** (`pred_slope = 2.63` vs `1.49`, `obs-slope rank 6/10`), and atomistic wurtzite TB ($D = 44 \to 40\text{ \AA}$) similarly gives a steep `2Pe` uniform-peak slope of `2.27` (`2Pe` centroid slope `2.81`) with no resolved prolate `2Pe` peak at $D=44\text{ \AA}$. Accordingly, we do **not** claim to have solved branch `(j)`'s `1.49` slope; we report the negative control-line outcome transparently and leave `(j)`'s slope open.

---

### Point 2
> *"2. Please reconcile SOLUTION.md result 3: Norris and Bawendi's (j) candidates are rejected for having slopes of 3.5 to 5, but the proposed (j) composite includes 4P3/2, 4P5/2 and 2P1/2 to 2P_e states from that list with similarly steep slopes."*

**What was wrong previously**:
- Previous `SOLUTION.md` Result 3 rejected Norris & Bawendi's 7 Fig. 10 `(j)` candidates on the ground that their slopes are `3.5–5.0`, yet immediately listed three of those exact states (`4P5/2_2Pe`, `4P3/2_2Pe`, `2P1/2_2Pe`) alongside equally steep omitted states (`1G9/2_1Ge`, `2F9/2_1Fe`, `1D7/2_2De`) as components of the proposed `(j)` composite without computing their individual or fixed-composite slopes.

**Changes made in `verify.py` (Part 4A) and `SOLUTION.md` (Result 3 & Derivation §3)**:
1. **Exact individual unmixed (diagonal Coulomb) slopes across $E_1 \in [1.95, 2.07]\text{ eV}$** are now computed and verified in `verify.py` Part 4A:
   - All 7 NB96 `(j)` candidates: `2P3/2_2Pe` (`3.67`), `2P5/2_2Pe` (`3.74`), `2P1/2_2Pe` (`4.09`, energy-ordered $F=1/2, P=-1$ corresponding to NB96's $2P_{1/2}^l$), `4P5/2_2Pe` (`4.25`), `4P3/2_2Pe` (`4.26`), `3S3/2_2De` (`5.01`), `3S3/2_3Se` (`5.24`).
   - Omitted high-$F_h$ states: `2F9/2_1Fe` (`4.09`), `1G9/2_1Ge` (`4.22`), `1D7/2_2De` (`4.69`).
   - Fixed adiabatic split-off labels: `5D5/2_1De` (`3.68`), `7D5/2_1De` (`3.88`), `9S3/2_1De` (`3.92`), `5S1/2_2Se` (`4.02`).
2. **Removal of the contradictory states**: `4P3/2_2Pe`, `4P5/2_2Pe`, `2P1/2_2Pe` (fixed-set slope `4.18`, RMS `130.3 meV`) and `2F9/2_1Fe`, `1G9/2_1Ge`, `1D7/2_2De` are **explicitly removed** as co-equal carriers of a slope-`1.49` `(j)` branch. They are steep transient crossing states that intersect the `(j)` window at isolated radii; including them makes the fixed-set slope of the previous composite `4.01` (`RMS = 116.1 meV`), even steeper than NB96's 7 candidates (`3.94`).
3. **Exact Hellmann–Feynman virial lower bound & exhaustive bright CI eigenstate slope census**: To explain *physically* why neither NB96's candidates nor any fixed single-exciton manifold in 6-band CI can reach slope `1.49`, Part 4A derives and evaluates the virial identity at $R = 36\text{ \AA}$ ($E_1 = 1.9988\text{ eV}$, $-R\,dE_1/dR = 0.3234\text{ eV}$, Kane scaling exponents $\eta_{1D_e} = 1.523, \eta_{2P_e} = 1.459$):
   - Any non-SO state ($P_{\text{SO}} = 0, \eta \ge 1.55$) at $\Delta E = 0.99\text{ eV}$ satisfies **$\text{slope} \ge 4.61$**.
   - Even a 100% pure split-off state ($P_{\text{SO}} = 1, \Delta_{\text{SO}} = 0.42\text{ eV}, \eta \ge 1.45$) satisfies **$\text{slope} \ge 2.36$** (vs experimental `1.489 ± 0.117`, bulk intercept `+0.752 eV`).
   - An exhaustive overlap-tracked census of **every** bright CI eigenstate ($f_{\text{CI}}/f_1 \ge 0.08$, $\Delta E \in [0.82, 1.20]\text{ eV}$) confirms median slopes of `5.35` ($R=42\text{ \AA}, N=34$), `4.78` ($R=38\text{ \AA}, N=28$), `4.07` ($R=34\text{ \AA}, N=29$), and `3.32` ($R=31\text{ \AA}, N=22$), with the only sub-`2.5` local slopes occurring at isolated avoided-crossing points.
   - Only the **diabatic avoided-crossing handoff** of $|1D_h^{\text{so}}, 1D_e\rangle$ lowers the continuous slope from `3.5–4.3` down to `2.22` (centroid; `2.07` at exact $V_h = 3.5\text{ eV}$) / `2.63` (`-A''` peak), which still cannot breach the virial floor to reach `1.49`.

---

### Point 3
> *"3. Please state one (h) assignment and show that it appears as a feature in the computed spectrum at the measured energies under a data-independent rule, or narrow the claim; at present the 30 meV figure refers to a weak 1S3/2 2S_e centroid while the spectral peaks miss by about 70 to 120 meV."*

**What was wrong previously**:
- Previous `SOLUTION.md` Result 2 quoted `RMS = 30.0 meV` for the `1S3/2_2Se` state centroid in Model A while simultaneously quoting an above-`(g)` CI multiplet at `+106.8 meV` (hand-shifted by `-35 meV` to `+71.8 meV`) and a `72–77% 2Se` atomistic TB shoulder at `+70 to +111 meV` above raw `(h)`.

**Changes made in `verify.py` (Parts 3D, 4C, 5C) and `SOLUTION.md` (Result 2, Claim, Derivation §5)**:
1. **`1S3/2_2Se` explicitly withdrawn and ruled out**:
   - Across all four 6-band LK + Kane + CI parameter sets (Models A–D, Part 4C), `1S3/2_2Se` sits within `+10.5 to +29.0 meV` of the strong `(g)` peak and resolves as a distinct second `-A''` peak in **`0/6` dots** even at artificially narrow broadening ($\sigma_0 = 15 + 10\Delta E\text{ meV}$). Its centroid misses `(h)` by `+91.4 meV` in Model B and `-79.7 meV` in Model D.
   - In atomistic wurtzite TB ($D = 44\text{--}28\text{ \AA}$, Part 5C), `1S3/2 -> 2Se` (top 4 valence doublets, `F/F1 = 0.06–0.11`) sits **`56–127 meV` strictly BELOW peak `(g)`** (`0.542 vs 0.598` at $D=44\text{ \AA}$ down to `0.876 vs 1.003 eV` at $D=28\text{ \AA}$).
2. **One unambiguous `(h)` assignment stated**: **`2S_{3/2} \to 2S_e`** (radial-node-matched shallow-hole `<Eh> = 0.23–0.31 eV` transition into the zero-prolate-splitting $L_e = 0$ `2S_e` conduction shell).
3. **Strictly data-independent spectral feature extraction & control-line tests in both frameworks**:
   - **Spherical 6-band LK + Kane + CI (Models A–D & exact $V_h = 3.5\text{ eV}$ CI)**: Because spherical Kane underestimates $E(2S_e) - E(1D_e)$ (`+25–45 meV` vs atomistic `+113–150 meV`), the data-independent first `-A''` peak above `(g)` fails to match raw `(h)` in every model: Model A `RMS = 127.1 meV` (`bias = +124.1 meV`, 0-shift rank `4/7`), Model B `RMS = 262.3 meV` (`+258.7 meV`), Model C `RMS = 162.4 meV` (`+160.0 meV`), Model D `RMS = 133.9 meV` (`+129.7 meV`), and exact $V_h = 3.5\text{ eV}$ inside CI `RMS = 166.0 meV` (`+160.2 meV`, retiring the invalid `-35 meV` hand shift).
   - **Atomistic wurtzite TB ($D = 44, 40, 38, 35, 32, 28\text{ \AA}$, Part 5C)**: Under the strictly data-independent rule *"unique `-A''` peak strictly above the `1De`-dominated ($\ge 50\%$) `(g)` peak with $\ge 50\%$ `2Se` curvature weight"*:
     - Resolves in **`5/5` dots** across $D = 40, 38, 35, 32, 28\text{ \AA}$ (`71–81% 2Se`, `F/F1 = 0.44–0.68`, `<Eh> = 0.23–0.31 eV`) under prolate ensemble broadening ($c/a = 1.15$) vs only **`2/5` dots** under uniform $\sigma = 32\text{ meV}$, directly verifying Wang & Zunger's (1998) shape-averaging visibility mechanism. Absent at $D=44\text{ \AA}$ ($E_1 = 2.073\text{ eV}$, below onset) and enters NB96's $\sim 3.5\text{ eV}$ Xe-lamp artifact at $D = 28\text{ \AA}$ ($E_{\text{abs}} = 3.545\text{ eV}$).
     - **vs raw NB96 `(h)`** [$N = 10/11$]: `RMS = 69.0 meV`, `MAE = 68.2 meV`, `bias = +68.2 meV`, `pred_slope = 1.50` (obs `1.48`) — beats all re-sloped controls (`obs-slope rank 1/6`) with a systematic `+68.2 meV` upward offset (`0-shift rank 3/7`).
     - **vs Wang & Zunger (1998, footnote 22) fine-structure-corrected `(h)`** ($E_{\text{gap}} = E_1 - 0.04(E_1 - 1.75)$, [$N = 9/11$]): **`RMS = 21.7 meV`, `MAE = 18.8 meV`, `bias = +18.8 meV`, `pred_slope = 1.64` (obs `1.65`)** — **`0-shift rank 1/7`** (`21.7` vs `33.0–169.1 meV`) AND **`obs-slope rank 1/6`** (`21.0` vs `26.2–64.2 meV`).
     - **Differential `(h) - (g)` splitting** [$N = 10/11$]: `RMS = 38.9 meV`, `bias = +36.6 meV`, `obs-slope rank 1/5`, `0-shift rank 2/7`.
4. **Claim honestly narrowed**: Because spherical 6-band LK+CI misses `(h)` by `+124 to +259 meV`, atomistic TB still shows a `+68.2 meV` offset vs raw NB96 `(h)` (`+36.6 meV` in `(h)-(g)`) prior to Wang & Zunger's fine-structure $E_{\text{gap}}$ adjustment (and lacks full atomistic BSE/CI), and branch `(j)`'s `1.49` slope remains open, `## Claim` is explicitly narrowed to **`partial result`**.
