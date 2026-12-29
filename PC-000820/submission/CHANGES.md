# Revision Changes for PC-000820 (Issue #11612)

This revision addresses every reviewer request on GitHub Issue `#11612`, updates [`SOLUTION.md`](file:///workspace/submission/PC-000820/SOLUTION.md) and [`verify.py`](file:///workspace/submission/PC-000820/verify.py) accordingly, and preserves exact offline reproducibility (all assertions in `verify.py` pass in 79.1 s, exit code 0).

---

## Request 1: Withdraw or correct the damped vs. self-sustained identifiability asymmetry

**Reviewer's point:**
> "Please withdraw or correct the damped versus self-sustained identifiability asymmetry, because it compares a damped rate of size 0.6 per year with self-sustained rates of about 0.1 per year: your own Han SS-1 case (+0.6 per year) needs only 5.3 years, and rerunning your bound with only the sign of the growth rate flipped (other parameters fixed) gives longer record lengths for the damped case (about 530 versus 390 years at 0.095, 1200 versus 1110 at 0.12, and 390 versus 340 at 0.24)."

**How addressed:**
1. **Completely withdrew** the claimed "damped vs. self-sustained identifiability asymmetry" from `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
2. **Added exact matched sign-flip Cramér–Rao verification** in `verify.py` Section 4B across all four growth-rate magnitudes $|\gamma| \in \{0.095, 0.120, 0.240, 0.600\}\text{ yr}^{-1}$, testing *both* ways of flipping only the sign of $\gamma$ with all other parameters fixed:
   - `shiftR` ($R \to 2\varepsilon - R$, holding $\varepsilon$ fixed), and
   - `swap(R, e)` ($R \leftrightarrow \varepsilon$, preserving $R + \varepsilon$ and thus the Wyrtki frequency $\omega$).
3. **Old vs. new numbers (continuous-time Cramér–Rao $T_{\min}$ for 80% power, one-sided $\alpha = 0.05$):**
   - *Old submission:* Compared unmatched magnitudes (`Han26 Opt Damped` at $-0.600\text{ yr}^{-1}$: $13.6\text{ yr}$ and `WT25 Damped` at $-0.605\text{ yr}^{-1}$: $20.7\text{ yr}$ vs. `WT25 Self-Sust.` at $+0.095\text{ yr}^{-1}$: $389.5\text{ yr}$ and `SS_opt2` at $+0.120\text{ yr}^{-1}$: $1105.7\text{ yr}$), claiming a damped-vs.-self-sustained asymmetry.
   - *New matched sign-flip comparison (`verify.py` Section 4B):* At every single matched $|\gamma|$, the **damped** twin strictly requires a **longer** record than the self-sustained twin:
     - $|\gamma| = 0.095\text{ yr}^{-1}$ (`WT25_SS` params): **$389.5\text{ yr}$** ($+\gamma$) vs. **$529.5\text{ yr}$** (`shiftR`) / **$527.3\text{ yr}$** (`swap`) ($-\gamma$); FullCubic: $607.3$ vs. $787.2 / 800.5\text{ yr}$.
     - $|\gamma| = 0.120\text{ yr}^{-1}$ (`SS_opt2` params): **$1105.7\text{ yr}$** ($+\gamma$) vs. **$1203.9\text{ yr}$** (`shiftR`) / **$1226.6\text{ yr}$** (`swap`) ($-\gamma$); FullCubic: $1438.0$ vs. $1540.5 / 1571.5\text{ yr}$.
     - $|\gamma| = 0.240\text{ yr}^{-1}$ (`SS_opt3` params): **$336.4\text{ yr}$** ($+\gamma$) vs. **$387.3\text{ yr}$** (`shiftR`) / **$394.9\text{ yr}$** (`swap`) ($-\gamma$); FullCubic: $429.6$ vs. $484.6 / 503.2\text{ yr}$.
     - $|\gamma| = 0.600\text{ yr}^{-1}$ (`Han Tbl2 SS-2`, previously labeled `Han SS-1`): **$5.3\text{ yr}$** ($+\gamma$) vs. **$23.1\text{ yr}$** (`shiftR`) / **$21.7\text{ yr}$** (`swap`) ($-\gamma$); FullCubic: $15.7$ vs. $42.2 / 49.1\text{ yr}$.
   - *Additional weakly damped small-$c_T$ reference benchmarks (`verify.py` Section 4C):* Even with Han-like weak cubic damping ($c_T = 0.001, B = 0.4$) matched to $\mathrm{std}(T) \approx 0.8$, reducing $|\gamma|$ from $0.60$ to $0.24$ and $0.12\text{ yr}^{-1}$ increases $T_{\min}^{\mathrm{NRO}}$ from $13.6\text{ yr}$ to $35.2\text{ yr}$ and $80.2\text{ yr}$ ($42.7$ and $101.3\text{ yr}$ FullCubic).
4. **Physical & mathematical correction:** Replaced the asymmetry claim with the exact mechanism: $T_{\min} \propto \sigma_{\mathrm{CR}}^2 / \gamma^2$ is dominated by distance from the Hopf bifurcation ($1/\gamma^2$) and noise/cubic-collinearity variance ($\sigma_{\mathrm{CR}}^2$). Flipping $+\gamma \to -\gamma$ at fixed other parameters lowers stationary variance $\langle T^2 \rangle$ (reducing Fisher SNR $\mathbb{E}[T^2/\sigma_T(T)^2]$) faster than it reduces $\mathrm{VIF}_3$, lengthening $T_{\min}$ for the damped case. The valid implication is a **symmetric multi-century near-Hopf identifiability barrier** for any noisy cubic RO with $|\gamma| \sim 0.1\text{–}0.24\text{ yr}^{-1}$, regardless of sign. Also clarified that the Girsanov KL timescale ($T_{\mathrm{KL}} = 10.3\text{–}23.9\text{ yr}$, now also computed for `SS_opt3`) tests only a fixed $-c_T T^3$ term against $c_T = 0$, not the sign of $\gamma$ with unconstrained $c_T$.

---

## Request 2: Revise conclusion that the 1980–2026 record discriminates the two regimes and favours damping

**Reviewer's point:**
> "Please revise the conclusion that the 1980-2026 record discriminates the two regimes and favours damping, since your own Monte Carlo test does not reject the self-sustained SS_opt3 model at the 5% level for the three observed values it reports (p = 0.13, 0.077, 0.067), while the damped Han model gives p = 0.043 and 0.0067 for two of them (on the fourth value, which the script does not test, we get p = 0.037 for SS_opt3 and 0.003 for the damped model); the block-bootstrap p-values of 0.0015 or less do not replace this model-based test."

**How addressed:**
1. **Completely withdrew** the conclusion that the 1980–2026 NOAA record discriminates the two regimes or favours damping across all sections of `SOLUTION.md`, replacing it with the honest model-based conclusion that the 46.5-year observational record **does not reliably discriminate** realistic damped from realistic seasonal, multiplicative-noise self-sustained ROs.
2. **Tested all four observed NOAA values** (`Niño3.4+WWV_eq = -0.736`, `Niño3+WWV_eq = -0.886`, `Niño3.4+WWV_west = -1.038`, and the previously omitted fourth value `Niño3+WWV_west = -1.304`) in `verify.py`:
   - *Old submission (`n = 300`, 3 of 4 pairs tested, incomplete reporting in text):* Reported only `P(<= -0.736) = 0.1933` for `Han26 Opt Damped` while omitting its $p$-values on the other three pairs, omitted the 4th pair `Niño3+WWV_west` entirely from Section 5B, and relied on block-bootstrap $p_{\mathrm{boot}} \le 0.0015$ to argue observations strongly favour damping.
   - *Exact 4-pair audit of the original `n = 300` 5-null ensemble (`verify.py` Section 5B, seed 100):* Reproduces every number noted by the reviewer:
     - `Han26 Opt Damped` ($\gamma = -0.600$): $p = [\mathbf{0.1933}, \mathbf{0.0433}, \mathbf{0.0067}, \mathbf{0.0033}]$ (rejected at 5% on 3 of 4 pairs).
     - `SS_opt3` ($\gamma = +0.240$): $p = [\mathbf{0.1300}, \mathbf{0.0767}, \mathbf{0.0667}, \mathbf{0.0367}]$ (not rejected at 5% on 3 of 4 pairs, and less extreme than `Han26 Opt Damped` on 3 of 4 pairs).
     - `SS_opt2` ($\gamma = +0.120$): $p = [0.0333, 0.0033, 0.0033, 0.0000]$.
     - `Critical SeasRO` ($0.000$): $p = [0.0067, 0.0000, 0.0000, 0.0000]$.
     - `WT25 Self-Sust.` ($+0.095$): $p = [0.0000, 0.0000, 0.0000, 0.0000]$.
   - *Expanded high-precision `n = 1000` 8-null ensemble testing both 11-parameter seasonal `SeasTrapz-IV` $\hat{\gamma}_{\mathrm{FP}}$ and 22-parameter seasonal `FullCubic` (`verify.py` Section 5C):*
     - On 11-parameter seasonal `SeasTrapz-IV` $\hat{\gamma}_{\mathrm{FP}}$ (7 $T$-equation + 4 $h$-equation parameters): `SS_opt3` gives one-sided $p = [0.0880, 0.0450, 0.0330, 0.0150]$ (two-sided $[0.1760, 0.0900, 0.0660, 0.0300]$) and `SS_opt2` gives $[0.0550, 0.0290, 0.0100, 0.0030]$, while `Han26 Opt Damped` gives $[0.1750, 0.0500, 0.0100, 0.0020]$ (still rejected on both $\mathrm{WWV}_{\mathrm{west}}$ pairs, with *smaller* $p$-values than `SS_opt3`). Stronger damping matching Han et al.'s Table 6 regression fit (`Han26 Reg Damped`, $\gamma = -1.01$) gives $[0.8590, 0.6560, 0.3770, 0.0850]$, and the sign-flipped weakly damped twin `SS_opt3 Damped-sw` ($-0.24$) gives $[0.3460, 0.2580, 0.1850, 0.0940]$.
     - On 22-parameter seasonal `FullCubic` (20 bivariate cubic monomials + 2 seasonal $T$-terms, evaluated at $\hat{\gamma}_{\mathrm{mean}}$; $\hat{\gamma}_{\mathrm{obs}} = [-0.472, -0.767, -0.318, -0.548]\text{ yr}^{-1}$): **none** of `Han26 Opt Damped` ($p = [0.6020, 0.1370, 0.8250, 0.4720]$), `SS_opt2` ($p = [0.2010, 0.0680, 0.2990, 0.1540]$), or `SS_opt3` ($p = [0.2150, 0.0860, 0.2910, 0.1800]$) is rejected at the 5% level on any of the four pairs.
3. **Explicitly explained why block-bootstrap $p_{\mathrm{boot}} \le 0.0015$ does not replace model-based testing:** Documented in `## Result` and `## Verification` that moving-block resampling estimates only local variability around the observed empirical sample ($\mathrm{SE} \approx 0.20\text{–}0.29\text{ yr}^{-1}$), ignoring both the wide, heavy-tailed, downward-biased 46.5-yr null distribution of high-noise supercritical ROs (`SS_opt3`: $\mathrm{SD} = 0.67\text{ yr}^{-1}$, median $+0.031$ vs. true $+0.240\text{ yr}^{-1}$, $47\%$ of realizations negative) and structural model sensitivity (index choice $\mathrm{WWV}_{\mathrm{eq}}$ vs. $\mathrm{WWV}_{\mathrm{west}}$, lag 2 vs. lag 3, and 11-parameter `SeasTrapz-IV` vs. 22-parameter seasonal `FullCubic` drift basis).

---

## Minor Cleanups & Verification Checks

- **Corrected Han et al. (2026) Table 2 case labels:** Relabeled the noisy $BJ = +0.05\text{ mo}^{-1}$ case from `Han SS-1` to `Han Tbl2 SS-2` (matching Han et al. Table 2, where `Self-sustained 1` is noise-free and `Self-sustained 2` adds $\sigma_T = \sigma_h = 0.20$; and `Self-sustained 3` is normalized WT25).
- **Cleaned `## Sources`:** Verified all cited sources directly, adding Wikipedia's geoscience open-problems list and verifying exact parameters directly from Weeks & Tziperman (2025, `arXiv:2504.05513`) and Han, Fedorov & Vialard (2026, `arXiv:2506.11206`).
- **Runtime & offline verification:** `cd /tmp && python3 /workspace/submission/PC-000820/verify.py` (stdlib + `numpy` + `scipy`, zero network, SHA-256 verified embedded NOAA payload) exits `0` in **79.1 s**.
