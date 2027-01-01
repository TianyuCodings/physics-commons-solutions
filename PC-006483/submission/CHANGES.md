# Revision Summary for PC-006483 (PC-6483, Issue #12969)

This revision addresses all three reviewer requests on issue `#12969` and incorporates an additional independent physics, code, and primary-source citation audit verified against the unpacked arXiv LaTeX sources, `WallGo v1.1.1`, `WallGoMatrix v1.1.0`, and `verify.py`.

---

## Response to Reviewer Request 1: Headline Range and $c_M$-Dependent Sign

> *"Please correct the headline range in the title, abstract and comparison section: your own output and Table 2 give +0.03% (t_EW, full HTL numerical method, lambda_hs = 0.72, c_M = 0.5), outside the stated -0.06% to -1.52%, and please say next to it that the sign of the shift at the weaker transitions depends on the chosen c_M."*

### Changes Made
1. **Corrected headline range everywhere and fixed a subleading chiral Dirac-trace swap in the 5D AMY2 kernel**:
   - Replaced the overstated range `$-0.06\%$ to $-1.52\%$` everywhere with **`$-1.52\%$ to $+0.01\%$`** (central $c_M = 0.5$ across all five `BM:xSM2` points, both particle sets `tb_EW` and `t_EW`, and both methods AGZ and 5D AMY2; explicitly identifying `+0.01%` at `t_EW` 5D AMY2, $\lambda_{hs} = 0.72$, and `-1.52%` at `t_EW` AGZ, $\lambda_{hs} = 0.78$, with per-set central ranges `-1.11%` to `-0.08%` for `tb_EW` and `-1.52%` to `+0.01%` for `t_EW`).
   - *Why `+0.03%` shifted to `+0.01%`*: During the adversarial code audit of `verify.py`, we verified the 5D covariant AMY2 HTL kernels against explicit $4\times 4$ Dirac-matrix traces and caught a swapped $\mathrm{Re}(G_E G_T^*) \leftrightarrow |G_T|^2$ factor in the subleading $\mathcal{O}(t/s)$ chiral splitting terms of `s2_htl` and `u2_htl` (which could drive the $\phi$-averaged chiral integrand slightly negative in part of phase space). Fixing that swap (and adding an explicit $4\times 4$ Dirac-trace unit test in `Check 1`, passing to $4.00\times 10^{-15}$ with strict positivity) and tightening `solve_vw` tolerances to `(xtol=1e-5, rtol_p=0.001)` shifts `t_EW` AMY2 at $\lambda_{hs} = 0.72, c_M = 0.5$ from `+0.03%` to `+0.01%` (`+0.0001`, still positive and outside the old `-0.06% to -1.52%` interval) and shifts the remaining AMY2 entries by $\le 0.0001$ ($\le 0.02\%$).
   - Updated in:
     - `SOLUTION.md` title (`# ...`) — recommended updated GitHub issue title: `[PC-6483] Solution: Leading-power soft-W HTL collision operator for bubble walls shifts wall velocity by -1.52% to +0.01% (sign depending on c_M at weaker transitions) in BM:xSM2`.
     - `SOLUTION.md` `## Result` (opening summary paragraph, Soft-$W^\pm$ table, Tables 1–2, and `Key Physical Findings` #1).
     - `SOLUTION.md` `## Verification` (#1, #2, #5) and `## Comparison with known results` (#1 and #5).
2. **Stated $c_M$-dependent sign at weaker transitions right next to the headline**: Added explicit statements immediately alongside the headline range in the title, `## Result` opening summary, `Key Physical Findings` #1, and `## Comparison with known results` #1 & #5 that at the weaker transitions ($\lambda_{hs} = 0.72$ and $0.74$), the sign of $\Delta v_w$ depends on the chosen symmetric-phase magnetic screening scale $c_M$ (switching from positive at $c_M = 0.25$ to negative at $c_M = 1.0$, and already $+0.01\%$ at $c_M = 0.5$ for `t_EW` AMY2 at $\lambda_{hs} = 0.72$), whereas at the stronger transitions ($\lambda_{hs} \in [0.76, 0.80]$), $\Delta v_w < 0$ across all $c_M \in [0.25, 1.0]$.
3. **Computed and asserted unrounded $c_M \in [0.25, 1.0]$ brackets directly in `verify.py`**: Updated the full $c_M \in [0.25, 1.0]$ bands to **`[-2.18%, +0.54%]`** (`tb_EW`) and **`[-3.63%, +1.26%]`** (`t_EW`), reconciled every four-decimal entry in Tables 1 and 2 against `verify.py` output, and added explicit assertions in `verify.py` checking the central range `[-1.52%, +0.01%]`, sign reversal across $c_M$ at $\lambda_{hs} \in \{0.72, 0.74\}$, and strictly negative shifts at $\lambda_{hs} \in \{0.76, 0.78, 0.80\}$.

---

## Response to Reviewer Request 2: Root Cause of the $\lambda_{hs} = 0.72$ Baseline Mismatch

> *"Please fix or withdraw the explanation of the lambda_hs = 0.72 mismatch (your QCD-only speed is 0.2735 against the published 0.2272 +- 0.0041): when we added WallGo's AUTO truncation rule to a copy of your solver it never triggered and the speed did not change (also at M = 30, the grid the source paper uses for that figure), so either demonstrate the cause, for example by running WallGo itself, or mark this point as not validated."*

### Changes Made
1. **Withdrew the erroneous `truncationOption=AUTO` explanation**: Explicitly retracted the previous footnote claim in `SOLUTION.md` (Tables 1–2 footnote, `## Verification` #4, and `## Comparison with known results` #4). Confirmed the reviewers' finding in two independent ways:
   - Added `check_wallgo_auto_truncation` in `verify.py` (pure-numpy Chebyshev projection replicating `WallGo v1.1.1` `boltzmann.py:386-441` and `polynomial.py:1008-1017`): at $\lambda_{hs} = 0.72$ (`t_QCD`, $M=30, N=11$, converged $v_w = 0.27315$), all three spectral-tail log-slopes are strictly negative ($\chi: -0.2340$, $p_z: -0.3415$, $p_\perp: -0.6702$), so `AUTO` never triggers.
   - Ran stock `WallGo v1.1.1` directly at $\lambda_{hs} = 0.72$ ($M=30, N=11$), confirming `truncationOption=AUTO` ($0.2290 \pm 0.0040$) and `NONE` ($0.2281 \pm 0.0041$) differ by only $+0.0009$.
2. **Demonstrated the root cause by running `WallGo v1.1.1` itself AND reproducing all five `BM:xSM2` points standalone in `verify.py`**:
   - Identified a **stale-grid warm-start bug** in `WallGo v1.1.1` `src/WallGo/equationOfMotion.py` (lines 468, 509, 578, 909, and 1466): `EOM.solveWall()` evaluates `wallPressure` at the bracket endpoint $v_{\max} = v_J$, linearly interpolates `wallParamsMin` and `wallParamsMax` for every interior `brentq` query (line 578), and `EOM.wallPressure()` calls `self._updateGrid()` **only once at entry** (line 909), freezing `Grid3Scales` throughout all fixed-point iterations while offsetting the dense grid center by `-wallThicknessGrid * log(2)/2` (line 1466).
   - **Why $\lambda_{hs} = 0.72$ drops sharply while $\lambda_{hs} = 0.74\text{--}0.80$ do not**:
     - At $\lambda_{hs} = 0.72$, shock heating at $v_J = 0.6342$ pushes $T_+ = 119.77\text{ GeV}$ and $T_- = 115.69\text{ GeV}$ above $T_c = 113.44\text{ GeV}$ ($T_- - T_c = +2.25\text{ GeV}$), blowing up $L_{h,s}(v_J) T_n \approx [79.5, 69.9]$ (`t_QCD`), $[50.4, 44.2]$ (`t_EW`), and $[56.7, 49.8]$ (`tb_EW`). This freezes `grid_wT = 38.6–41.9` ($\sim 6\text{--}8\times$ wider than the physical wall) and displaces the grid center to `grid_cT = -23.0 to -24.7` ($> 3$ physical wall widths inside the broken phase), severely under-resolving the wall at $M=30$.
     - At $\lambda_{hs} = 0.74$ and $0.76$, milder $T_-(v_J) - T_c = +1.89, +1.18\text{ GeV}$ gives `grid_wT = 37.8, 24.4` (`grid_cT = -21.4, -13.3`) and small $+0.004\text{--}0.005$ upward shifts in `t_QCD` (matching published `0.2803` and `0.3010`).
     - At $\lambda_{hs} = 0.78$ and $0.80$, $T_-(v_J) - T_c = -0.72, -5.02\text{ GeV} < 0$ keeps `grid_wT = 15.0, 8.8` (`grid_cT = -7.8, -4.3`) compact so $M=30$ matches the updated-grid continuum limit to $\le 0.0018$.
   - **Direct `WallGo v1.1.1` cross-checks** (run in an isolated environment outside `verify.py` using `arXiv:2510.27691` Eq. (2.2) asymptotic QCD propagator masses and `arXiv:2411.04970` Eqs. (6.1)–(6.3) on-shell xSM potential):
     - Stock `WallGo v1.1.1` ($M=30, N=11$): `t_QCD` $= 0.2290 \pm 0.0040$ (`AUTO`) / $0.2281 \pm 0.0041$ (`NONE`) at $\lambda_{hs}=0.72$, and $0.2809, 0.3006, 0.3711, 0.5178$ for $\lambda_{hs}=0.74\text{--}0.80$; at $\lambda_{hs}=0.72$, `t_EW` (`wgBug`) $= 0.3374 \pm 0.0090$, `tb_EW` (`wgBug`) $= 0.3077 \pm 0.0068$ (reproducing `arXiv:2510.27691` Fig. 2 left across all five points).
     - Unmodified stock `WallGo v1.1.1` at finer spatial grids at $\lambda_{hs} = 0.72$: `t_QCD` jumps to $0.2722 \pm 0.0086$ ($M=50$) and $0.2743 \pm 0.0108$ ($M=70$), proving the $M=30$ dip is a spatial under-resolution artifact of the frozen grid.
     - `WallGo v1.1.1` at $M=30$ with only the grid update fixed (`FIX_GRID`): at $\lambda_{hs}=0.72$, `t_QCD` $= 0.2731$, `t_EW` $= 0.3532$, `tb_EW` $= 0.3361$ (matching our standalone $M=30$ solver $0.27315, 0.3534, 0.3361$ to $0.00003\text{--}0.0002$); for $\lambda_{hs}=0.74\text{--}0.80$, `t_QCD` $= 0.2751, 0.2957, 0.3694, 0.5176$.
   - **Standalone zero-dependency verification added to `verify.py`** (`solve_vw_wallgo_stale_grid` across all 5 $\lambda_{hs}$ points plus spatial convergence `M=20..60` at $\lambda_{hs}=0.72$):
     - Continuum convergence of `t_QCD` at $\lambda_{hs} = 0.72$ ($N=11$, updated grid): $M = 20 \to 0.27215$, $M = 24 \to 0.27351$, $M = 30 \to 0.27315$, $M = 40 \to 0.27307$, $M = 60 \to 0.27307$.
     - Standalone reproduction of `WallGo v1.1.1`'s frozen-grid bug at $M=30$: `t_QCD` across $\lambda_{hs} = 0.72\text{--}0.80$ gives $0.2281, 0.2792, 0.3014, 0.3711, 0.5177$ (matching published $0.2272, 0.2803, 0.3010, 0.3710, 0.5169$ to $0.01\text{--}0.38\sigma$); at $\lambda_{hs}=0.72$, `t_EW` (`wgBug`) $= 0.3367$, `tb_EW` (`wgBug`) $= 0.3070$, and increasing only $M$ to $50$ on the stale grid recovers `t_QCD` $= 0.2721$.
   - Updated in: `SOLUTION.md` (Tables 1–2 footnote, `Key Physical Findings` #4, `## Verification` #4, `## Comparison with known results` #4 & #5) and `verify.py` (`Check 4`, `Check 5 & 6`).

---

## Response to Reviewer Request 3: Crediting Ghiglieri & Laine (`arXiv:1605.07720`) and Narrowing Novelty Claims

> *"Please credit the broken-phase rate to Ghiglieri and Laine, arXiv:1605.07720, Eqs. (3.17), (5.32) and (5.33), rather than Eq. (3.11) (which defines a mixing angle), present your formula as an application and extension of that result, and narrow the statement that all derivations are new."*

### Changes Made
1. **Corrected all `arXiv:1605.07720` equation citations** (verified directly against `broken19.tex` from the arXiv e-print source):
   - Removed all erroneous citations of Eq. `(3.11)` (which defines the static mixing angle $\sin(2\tilde\theta)$).
   - Credited **Eqs. `(3.17)`, `(5.32)`, and `(5.33)`** (along with Eq. `(3.23)` for $\Gamma_W(0) = \frac{g_2^2 T}{8\pi}\ln(\tilde m_W/m_W)$) for the broken-phase soft-$W^\pm$ HTL rate and spectral sum rule.
   - Corrected three additional mis-numbered `arXiv:1605.07720` references caught in our full-source audit: Eq. `(2.2)` $\to$ **Eq. `(3.4)`** (Debye masses $m_{E1}^2, m_{E2}^2$), Eq. `(B.21)` $\to$ **Eq. `(5.27)`** (full 2D HTL gauge-exchange integral, fixed in both `SOLUTION.md` and `verify.py`), and Eq. `(B.24)` $\to$ **Eq. `(5.32)`** (broken-phase spectral sum rule; Appendix B only runs through `(B.11)`, so cited **App. B Eqs. `(B.4)–(B.7)`** for the projectors and HTL self-energies/spectral functions).
2. **Framed our formula explicitly as an application and extension of Ghiglieri & Laine**:
   - Updated `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 3, and `## Comparison with known results` #3 & #5) and `verify.py` (`agz_softW_factor` docstring) to state clearly that we apply Ghiglieri & Laine's broken-phase soft-$W^\pm$ rate (`arXiv:1605.07720` Eqs. (3.17), (5.32), (5.33)) to the $(t_L, b_L)$ bubble-wall weak-isospin collision matrix (with C-symmetry cancellation of the nonlocal recoil) and extend it smoothly across the wall down to $h(z) \to 0$ via separate transverse/electric AGZ sum-rule pieces ($\mathcal{I}_T + \mathcal{I}_E$) regularized by $m_{\mathrm{mag}} = c_M g_w^2 T$.
3. **Narrowed the novelty statement in `## Comparison with known results` #5**:
   - Removed the claim that *"all derivations ... are new"* and explicitly delineated what comes from prior literature (`arXiv:1605.07720`, `hep-ph/0204146`, `hep-ph/0302165`, `arXiv:2505.05206`, `arXiv:2204.13120`, `arXiv:2411.04970`) versus the specific new contributions of this submission.

---

## Additional Primary-Source Citation, Code & Presentation Fixes

Verified directly against the unpacked arXiv LaTeX sources and release tarballs:
- `arXiv:2411.04970`: linearized collision integral citation fixed from Eq. `(3.24)` $\to$ **Eq. `(3.30)`**; added journal reference JHEP **04** (2025) 101 and xSM potential Eqs. `(6.1)–(6.3)`.
- `arXiv:2510.27691`: linearized collision integral citation fixed from Eq. `(3.5)` $\to$ **Eq. `(3.14)`**; uncertainty summary table citation fixed from `Table 2` $\to$ **`Table 3`** (`tab:uncertainties_summarised`, noting `Fig. 5 left` is evaluated on `BM:xSM1`); added Eq. `(2.2)` (QCD asymptotic masses) and Eq. `(3.12)` ($m_W^2 = \frac{11}{12} g_w^2 T^2$).
- `arXiv:2607.14867`: constant propagator regulator and external thermal-mass citations fixed from Eqs. `(2.15)` and `(2.26)` $\to$ **Eqs. `(2.16)` and `(2.28)`**.
- `arXiv:2505.05206`: broken-phase HTL $W^\pm$ propagator decomposition fixed from Eqs. `(3.12)–(3.16)` $\to$ **Eqs. `(3.9)–(3.18)`** (propagator in Eqs. `(3.14)–(3.18)`); added journal reference JHEP **08** (2025) 197.
- `hep-ph/0302165` (AMY2): soft $t$-channel HTL replacement fixed from App. B $\to$ **App. A** (`Eqs. (A.6)–(A.12)`).
- `hep-ph/0204146` (AGZ): sum-rule citation fixed to **Sec. 2, Eq. `(17)`** (`eq:fz` in `paper.tex`).
- `arXiv:2204.13120`: corrected published PRD title (*First principles determination of bubble wall velocity*) and cited where the spectral Chebyshev basis and xSM dataset are introduced.
- Pruned uncited entries (`arXiv:2009.14295`, `arXiv:1509.07773`) from `## Sources` so every listed source is both directly opened and cited in the text.
- Removed all local workspace/container paths and tightened wording (`resolves` $\to$ `addresses`, removed casual `exact` labels, corrected the electroweak-over-QCD percentage range to $+8\%$ to $+24\%$ for `tb_EW` and $+9\%$ to $+31\%$ for `t_EW`, and added the explicit $\frac{1}{2}$ factor and chiral splitting expression in `## Derivation` Sec. 4).
