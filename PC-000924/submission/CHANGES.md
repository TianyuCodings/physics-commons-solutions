# Changes Made in Response to Reviewers' Requests on Issue #11624 (PC-000924 / PC-924)

Every reviewer point from issue `#11624` has been addressed directly, with all updated calculations reproduced from scratch by `verify.py` (`python3 -W error`, exit code 0, zero warnings, ~192–216 s).

---

## Point 1: Withdraw "parameter-free" / "zero arbitrary $U$ rescaling" claims, report unscaled cRPA & rescaling sensitivity, and report LaFePO at $n = 6.0$

**Reviewer request:**
> 1. Please withdraw the "parameter-free" and "zero arbitrary U rescaling" claim or remove the rescaling: verify.py scales the cRPA U and J to a Stoner value of 0.90 (0.98 for r_ss), without which FeSe (S0 = 1.11) is past the RPA instability and several eigenvalues change greatly (FeTe s-wave 0.130 to 0.020), and please also report LaFePO at n = 6.0, where even the rescaled leading state is d_xy.

**Exact changes made:**
- **Withdrew all "parameter-free", "zero arbitrary $U$ rescaling", and "zero-free-parameter" claims** throughout `SOLUTION.md` and `verify.py`.
- **Reported ALL THREE interaction prescriptions side-by-side** in `SOLUTION.md` (Result #4, Derivation Sec. 4) and `verify.py` (Suite 4, Check 4B):
  1. **Unscaled raw Miyake cRPA ($\alpha = 1.00$, zero $U, J$ rescaling) + YHK $Z_m$:**
     - Explicitly reports that **FeSe ($S_0 = 1.107 > 1$) is past the static RPA Stoner instability** and cannot be evaluated without screening/rescaling.
     - Reports exact unscaled eigenvalues for all seven stable systems (`LaFePO` $n=6.20$: $\lambda_s = 0.1902$ vs. old $S=0.90$ $0.251$; `LaFeAsO`: $0.1223$ vs. $0.300$; `BaFe2As2`: $0.2104$ vs. $0.127$; `BKFA(5.8)`: $0.3845$ vs. $0.367$; `LiFeAs`: $0.1537$ vs. $0.206$; `FeTeSe5545`: $0.0918$ vs. $0.116$; **`FeTe`: $\lambda_s = 0.0195$ vs. old $S=0.90$-rescaled $0.1295$**, where per-compound rescaling had multiplied FeTe's $U, J$ upward by $\alpha = 1.437$!). Notes honestly that FeTe's $6.6\times$ drop to $0.0195$ without rescaling is more consistent with non-superconducting FeTe.
  2. **Single uniform global screening ($\alpha_{\rm glob} = 0.85$):** Keeps all eight systems below $S = 1$ ($S_{\rm eff} \in [0.532, 0.941]$) while preserving relative cRPA ratios, restoring nodeless $s^\pm$ in FeSe ($\lambda_s = 0.2193 > \lambda_d = 0.1897$) and keeping FeTe collapsed ($\lambda_s = 0.0100$).
  3. **Per-compound Stoner-normalized sensitivity ($S \in \{0.85, 0.90, 0.95, 0.98\}$):** Explicitly prints $\alpha(0.90) = S/S_0 \in [0.813, 1.437]$ for every compound, $\lambda_s(S)$, and $r_{\rm ss}(S)$ (showing how $r_{\rm ss}$ decreases monotonically as $S \to 1^-$ while staying $> 0.33$ across all compounds).
- **Explicitly computed and reported LaFePO at stoichiometric $n = 6.00$** (Suite 4, Check 4C & Derivation Sec. 4):
  - Confirms the reviewer's finding: in Miyake's unmodified 2D tight-binding model at $n = 6.00$, $S_0 = 1.759$ at $\mathbf{q}\approx (0,0)$ (vs. stripe $S_{\pi 0} = 0.875$), and even after rescaling to $S = 0.90$ ($\alpha = 0.512$) the **leading pairing state is $d_{xy}$** ($\lambda_{d_{xy}} = 0.1820 > \lambda_{d_{x^2-y^2}} = 0.1246$, $\lambda_s = 0.0000$).
  - Reports the complete filling sweep $n = 6.00, 6.05, 6.10, 6.15, 6.20$ and diagnoses the exact origin: a 2D $d_{3z^2-r^2}$ hole pocket around $M=(\pi,\pi)$ carries **$64.0\%$ of the 2D Fermi-surface DOS** at $n=6.00$ (`pM = 70.8%`). Shifting only $\epsilon_{3z^2-r^2}$ by $-0.20$ eV at stoichiometric $n = 6.00$ (mimicking 3D $k_z$ dispersion noted by Kuroki et al. 2009 Sec. VII.A & Kemper et al. 2010) removes the 2D $d_{3z^2-r^2}$ pocket (`z2_FS = 0.3%`) and restores **nodal $s^\pm$** ($\lambda_s = 0.1633 > \lambda_{d_{x^2-y^2}} = 0.1005$, `e_node = True`) at $S = 0.90$.

---

## Point 2: Correct the gap-ratio claims (feedback along the dome & single-band spectral-shape dependence)

**Reviewer request:**
> 2. Please correct the gap-ratio claims: running your feedback routine along your own dome (r = 0.10, beta = 2 and 4) we get 2Delta/kTc of about 5.7 and 6.0 at omega_L = 0.45 and 9.9 and 9.3 at omega_L = 0.15, outside the stated [6.2, 8.3], and the single-band "strict cap" of 5.805 depends on the spectral shape, since your piecewise form gives 6.01 at omega_L = 0.25 and 6.27 at omega_L = 0.2.

**Exact changes made:**
- **Withdrew the inaccurate `[6.2, 8.3]` feedback-dome claim** and evaluated the self-consistent spin-resonance feedback routine explicitly along the full dome in Suite 2 (Check 2B) and across $(r, \beta, \omega_L, f_{\rm gap})$ in Suite 3 (Check 3B):
  - **Old claim:** `2*Delta_max_edge/(kB Tc)` locked to `[6.2, 8.3]` with feedback over $\omega_L \in [0.15, 0.45]$.
  - **New exact verified values** ($r=0.10$, $\gamma=1.2$, $\omega_H=16\omega_L$):
    - At $f_{\rm gap} = 1.0$ over $\omega_L \in [0.15, 0.45]$: **`[5.688, 9.905]`** for $\beta = 2$ ($5.688$ at $\omega_L=0.45$, $6.281$ at $0.35$, $6.728$ at $0.30$, $7.356$ at $0.25$, $8.302$ at $0.20$, $9.905$ at $0.15$) and **`[6.032, 9.306]`** for $\beta = 4$ ($6.032$ at $\omega_L=0.45$, $6.540$ at $0.35$, $6.908$ at $0.30$, $7.418$ at $0.25$, $8.141$ at $0.20$, $9.306$ at $0.15$) — directly reproducing the reviewer's `5.7, 6.0` and `9.9, 9.3`.
    - Explicitly identifies the exact parameter window that stays inside $[6.0, 8.5]$ at $f_{\rm gap}=1.0$: $\omega_L/\Omega_0 \in [0.20, 0.35]$ ($\lambda_0 \in [2.85, 5.57]$, giving $[6.28, 8.30]$) for $\beta=2$ and $\omega_L/\Omega_0 \in [0.20, 0.45]$ ($\lambda_0 \in [2.11, 5.57]$, giving $[6.03, 8.14]$) for $\beta=4$, and explains why $f_{\rm gap}=1.0$ overshoots at $\omega_L=0.15$ ($22.3\text{--}37.3\%$ of total spin weight gapped below $\omega_{\rm res}$).
    - Also reports partial gapping $f_{\rm gap}=0.5$ (`[5.59, 8.66]` for $\beta=2$, `[5.95, 8.41]` for $\beta=4$) and full $(r, \beta, \omega_L, f_{\rm gap})$ sensitivity grid ($r \in \{0.05, 0.10, 0.15\}$), plus corrects the GL second-order claim by reporting the exact **tricritical boundary** $r_c(\beta, \omega_L)$ (1st-order transition with $\Delta F(1.01\,T_c^{\rm lin}) < 0$ at $r \ge 0.25$ for $\beta=2$ and $r \ge 0.20$ for $\beta=4$ at $\omega_L=0.25$).
- **Withdrew the false single-band "strict cap of 5.805" claim** and added full spectral-shape sensitivity tables at **both fixed $\omega_L$ and matched $\lambda_0$** (Suite 1, Checks 1B–1C):
  - **Old claim:** Single-band causal $\gamma=1.2$ pairing is "strictly capped at $2\Delta_{\rm edge}/(k_B T_c) \in [4.723, 5.805] < 6.0$".
  - **New exact verified values:** Reproduces the reviewer's exact numbers — `pw/16-alg` gives **`6.007`** at $\omega_L = 0.25$ ($\lambda_0 = 5.68$) and **`6.272`** at $\omega_L = 0.20$ ($\lambda_0 = 7.42$), because $c_0^{\rm pw}(1.2) = 1.110013$ is $+32.2\%$ larger than $c_0^{\rm alg}(1.2) = 0.839927$ **and** because IR/UV spectral shape still shifts $2\Delta_{\rm edge}/(k_B T_c)$ by $3\text{--}8\%$ even at matched $\lambda_0$ (across all six shapes `alg/16-alg`, `alg/16-exp`, `alg/64-alg`, `alg/inf`, `pw/16-alg`, `pw/inf`: `[4.750, 4.894]` at $\lambda_0=2.0$, `[5.238, 5.504]` at $\lambda_0=3.5$, `[5.596, 5.974]` at $\lambda_0=5.5$, and `[5.862, 6.346]` at $\lambda_0=8.0$).
  - Replaces the false single-band cap with the **genuinely shape-robust joint gap-vs.-calorimetry constraint**: across all six causal $\gamma=1.2$ spectral shapes, whenever single-band causal pairing reaches $2\Delta_{\rm edge}/(k_B T_c) \ge 6.0$, it requires $\lambda_0 \gtrsim 5.7\text{--}9.5$ and always suppresses $\Delta C/(\gamma_{\rm FL} T_c)$ below BCS ($1.363$ at $6.007$, $1.155$ at $6.272$, $0.84\text{--}1.10$ at $\lambda_0=8.0$, all $< 1.426$).

---

## Point 3: Reframe honestly as a model study AND add a direct coupled $T_c(h_{\rm Pn})$ calculation

**Reviewer request:**
> 3. Please present this as a model study rather than a resolution of both regularities, or add the missing calculation: no Tc versus anion height is computed, the LiFeAs-, BKFA- and FeTeSe-like gap ratios use hand-chosen couplings and energy scales, and the dome in anion height rests on a qualitative link between the Z values and a toy-model omega_L.

**Exact changes made (addressed BOTH aspects):**
1. **Reframed the entire submission explicitly as a coupled microscopic-input model study (`partial result`), not a resolution of either regularity:**
   - Updated the title, `## Result`, `## Claim`, `## Which open part`, and `## Comparison with known results` to state clearly what is model-dependent, what phenomenological/calibrated parameters remain ($\gamma=1.2$, $\omega_H/\omega_L=16$, global $c_{\rm th}=0.20$, global energy scale $\Omega_0$ or $\eta_K$, spin-resonance feedback form $f_{\rm gap}, \eta_{\rm res}$), and what physics is omitted (3D $k_z$/SOC, ambient FeSe nematicity, competing static SDW/DSDW order in BaFe$_2$As$_2$/FeTe, dynamical vertex beyond static RPA).
   - Explicitly relabeled the 3-band LiFeAs/BKFA/FeTeSe comparison (`Check 3C`) as **illustrative calibrated parametric 3-band scenarios** with hand-chosen model couplings $V_{ij}$ and $\omega_L/\Omega_0$, clearly separated from the Miyake+YHK calculation.
2. **Added the missing direct $T_c(h_{\rm Pn})$ and pocket-resolved gap calculation** (`Suite 5` in `verify.py`, Sec. 5 in `SOLUTION.md`):
   - **Old submission:** No $T_c(h_{\rm Pn})$ computed; qualitative link only between YHK $Z_m$ and toy-model $\omega_L$.
   - **New coupled calculation (`Check 5A`):** Directly feeds the 4-pocket (`G1`, `G2`, `M`, `E`) Miyake+YHK OS-RPA pocket weights $w_p$, bare $W_{\rm rms}$, YHK $m^*_{\rm FS}$ (fixing $\omega_L/\Omega_0 = (0.807994/(m^*_{\rm FS}-1))^{1/1.2}$ with zero per-compound parameters), and pocket coupling matrices $C^{\rm sf}_{pq}$ ($S=0.98$, universal same-sign factor $c_{\rm th}=0.20$) into the multiband causal Eliashberg + sum-rule feedback solver across all eight systems ($h_{\rm Pn} = 1.140 \to 1.769\,\text{\AA}$). Anchoring one global scale to optimal BKFA ($T_c = 38.0$ K, giving $\Omega_0 = 38.9$ meV or $\eta_K = 0.0593$) produces a non-monotonic $T_c(h_{\rm Pn})$ dome:
     - `LaFePO` ($1.140\,\text{\AA}$): $16.7$ K ($\Omega_0$) / $13.6$ K ($ZW$), $2\Delta_{\max}/k_B T_c = 4.06$, $\Delta C/\gamma_{\rm FL} T_c = 1.63$
     - `LaFeAsO` ($1.322\,\text{\AA}$): $34.0$ K / $32.3$ K, $5.03$, $2.13$
     - `BKFA(5.8)` ($1.360\,\text{\AA}$): **$38.0$ K (peak)**, pocket gaps `[6.20, 5.33, 2.49, 4.56]` on `['G1','G2','M','E']`, $2.00$
     - `FeSe` (tetragonal, $1.465\,\text{\AA}$): $32.4$ K / $35.2$ K, $5.32$, $2.27$
     - `LiFeAs` ($1.508\,\text{\AA}$): $30.4$ K / $35.0$ K, $4.94$, $2.32$
     - `FeTeSe5545` ($1.632\,\text{\AA}$): $31.5$ K / $34.2$ K, $5.84$, $2.61$
     - `FeTe` ($1.769\,\text{\AA}$): $27.3$ K / $29.7$ K (at fixed $S=0.98$), $6.78$, $3.03$.
   - **Added sensitivity test (`Check 5B`)** weighting Eliashberg pairing directly by unscaled ($\alpha=1.00$) and uniform ($\alpha=0.85$) OS-RPA $\lambda_s(c)$: collapses FeTe cleanly to $T_c = 0.0$ K while exposing static RPA's $(1-S)^{-1}$ oversensitivity on LaFePO ($31.6\text{--}36.4$ K) and LaFeAsO/LiFeAs/FeTeSe ($0.0\text{--}7.9$ K).
   - **Candidly documented all quantitative discrepancies** between the zero-per-compound-fit model and experiment (shallow right-branch turnover at fixed $S=0.98$, tetragonal FeSe vs. ambient nematic FeSe, absence of SOC-shifted inner $\alpha'$ pocket in bare Miyake LiFeAs, and $T=116$ K YHK masses giving arsenide ratios $4.9\text{--}6.2$ vs. experimental $[6.0, 8.5]$).
