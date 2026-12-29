# Revision Summary for PC-002749 (Issue #11720)

This revision addresses all three reviewer requests from Issue `#11720` (`2026-12-29`), removes every unverified reference to missing external files or offline runs, and ensures every quantitative claim in `SOLUTION.md` is directly reproduced by the self-contained script `verify.py` (exit code `0`, bit-for-bit deterministic from both `/workspace` and `/workspace/submission/PC-002749/`, runtime `215–223 s` on 8 workers).

---

## Request 1 — Conditional Framing on Scattering Length $a_s$ & Fit Characterization

**Reviewer request:**
> Please state the headline result, including the title, as conditional on the scattering length: with $a_{\mathrm{dd}} = 130.78\,a_0$, your own output gives a #9 minus #23 difference of about $0.05$ at the quoted central $a_s = 85\,a_0$ (both points strongly modulated), $0.24$ at $88$, $0.37$ at $89.58$, $0.20$ at $90.5$ and $0.005$ at $91.5$, so the $90\text{--}110\%$ share does not hold across $85(5)\,a_0$, and $a_s = 89.6 \pm 0.5\,a_0$ should be called a fit to the contrast data being explained, not an independent determination or confirmation.

**Changes made:**
1. **Recommended revised GitHub issue title (explicitly conditional on fitted $a_s$):**
   - *Old title:* `[PC-2749] Solution: Dipolar supersolid contrast at higher temperature: equilibrium thermal effects give ~90-110% of the Dy-164 Birth/Death contrast gap`
   - *New title:* `[PC-2749] Solution: Conditional on fitted a_s ≈ 89.6 a_0, equilibrium finite-temperature effects account for ~90–110% of Sohmen et al.'s Dy-164 contrast gap`
2. **Headline framing in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`):**
   - Opened `## Result` immediately with the conditional headline statement and a full $a_s$-conditionality table at physical $^{164}\mathrm{Dy}$ $a_{\mathrm{dd}} = 130.78\,a_0$ across $a_s \in [85.0, 91.5]\,a_0$, directly reproduced in `verify.py` Module 1 (expanded from 5 to 8 $a_s$ points: $85.0, 87.0, 88.0, 89.0, 89.58, 90.0, 90.5, 91.5\,a_0$) and Module 2 (new full 3D HFB $a_s$-conditionality check at $85.0$ vs. $89.58\,a_0$).
   - Explicitly stated that the $\sim 90\text{--}110\%$ equilibrium share **does not hold uniformly across Sohmen et al.'s $85(5)\,a_0$**:
     - At quoted central $a_s = 85.00\,a_0$ ($\epsilon_{\mathrm{dd}} = 1.5383$): TeGPE gives $\Delta M_{\mathrm{raw}} = +0.0499$ ($\Delta M_{\mathrm{PSF30}} = +0.0491$, **$13.8\%$** of $\Delta M_{\mathrm{exp}} = +0.3563$; both #9 and #23 deeply modulated), and full 3D HFB gives $\Delta M_c = +0.0395$, $\Delta M_{\mathrm{sub}} = -0.0418$.
     - At $a_s = 87.00\,a_0$: TeGPE $+0.1018$ ($+0.0956$ PSF30, $26.8\%$).
     - At $a_s = 88.00\,a_0$: TeGPE $+0.2396$ ($+0.2000$ PSF30, $56.1\%$; #23 still modulated at $0.3910$).
     - At $a_s = 89.00\,a_0$: TeGPE $+0.5034$ ($+0.4221$ PSF30, $118.5\%$; #23 melted to $0.0168$).
     - At **fitted $a_s = 89.58\,a_0$** ($\epsilon_{\mathrm{dd}} = 1.4597$): TeGPE gives $+0.3692$ (`sb_box`, $+0.3128$ PSF30, $87.8\%$), $+0.4082$ (`kck_extrap`, $+0.3454$ PSF30, $96.9\%$), and $+0.4581$ (`aybar_exact`, $+0.3817$ PSF30, $107.1\%$); full 3D HFB gives $\Delta M_c = +0.4820$, $\Delta M_{\mathrm{sub}} = +0.3609$ ($101.3\%$).
     - At $a_s = 90.00\,a_0$: TeGPE $+0.3081$ ($+0.2602$ PSF30, $73.0\%$).
     - At $a_s = 90.50\,a_0$: TeGPE $+0.1952$ ($+0.1642$ PSF30, $46.1\%$).
     - At $a_s = 91.50\,a_0$: TeGPE $+0.0046$ ($+0.0040$ PSF30, $1.1\%$; both unmodulated).
   - Replaced all previous "sharp $s$-wave scattering-length pinning" language with explicit statements that **$a_s = 89.6 \pm 0.5\,a_0$ ($\epsilon_{\mathrm{dd}} = 1.460 \pm 0.008$) is a fit to the contrast data being explained**, not an independent determination or confirmation, and added independent sub-$a_0$ determination of $a_s(17.92\,\mathrm{G})$ as an explicit open caveat in `## Which open part`.

---

## Request 2 — Withdrawal of Periodic-Aliasing Attribution for Sánchez-Baena et al. & Explicit Box/Parameter Controls

**Reviewer request:**
> Please withdraw the claim that removing periodic dipolar aliasing resolves the discrepancies of Sánchez-Baena et al., or support it with a control that matches their numerics: `verify.py` has no periodic-box comparison for #21 or #22, and in our quick test of your solver's periodic option ($18\,\mu\mathrm{m}$ along $x$) #21 gave $M = 0.76$ with $7\,\mu\mathrm{m}$ transverse sides and $0.30$ with $12\,\mu\mathrm{m}$ (isolated: $0.285$), so the result depends strongly on the box and does not by itself explain the published value.

**Changes made:**
1. **Claim withdrawn completely:** Removed all claims in `## Result`, `## Derivation`, and `## Comparison with known results` attributing Sánchez-Baena et al. (2023)'s Decay #21 ($M = 0.3519$, peak $0.3738\,\mu\mathrm{m}^{-1}$, digitized directly from `arXiv:2209.00335/fig3.pdf`) or Decay #22 (modulated in Fig. 1b) values to periodic dipolar aliasing. Noted transparently that `arXiv:2209.00335` (v1 and v2) does not publish box dimensions or dipolar FFT kernel truncation details.
2. **Added explicit periodic-box vs. isolated-kernel and parameter-sensitivity controls for Decay #21 and #22 directly in `verify.py` Module 1:**
   - Periodic $18\times 7\times 7\,\mu\mathrm{m}$ ($\epsilon_{\mathrm{dd}} = 1.460$): `#21 M = 0.7605 (pk=1.042)`, `#22 M = 0.7694`.
   - Periodic $18\times 10\times 10\,\mu\mathrm{m}$ ($\epsilon_{\mathrm{dd}} = 1.460$): `#21 M = 0.3425 (pk=0.378)`, `#22 M = 0.2650`.
   - Periodic $18\times 12\times 12\,\mu\mathrm{m}$ ($\epsilon_{\mathrm{dd}} = 1.460$): `#21 M = 0.3024 (pk=0.338)`, `#22 M = 0.0208`.
   - Isolated $18\times 7\times 7\,\mu\mathrm{m}$ ($\epsilon_{\mathrm{dd}} = 1.460$): `#21 M = 0.2846 (pk=0.327)`, `#22 M = 0.0171`.
   - Isolated $18\times 7\times 7\,\mu\mathrm{m}$ with physical $a_{\mathrm{dd}} = 130.78\,a_0$ and `arXiv:2209.00335v1`'s $a_s = 89.0\,a_0$ ($\epsilon_{\mathrm{dd}} = 1.4692$): `#21 M = 0.3484 (pk=0.379)`, `#22 M = 0.2785`.
   - Isolated $18\times 7\times 7\,\mu\mathrm{m}$ ($\epsilon_{\mathrm{dd}} = 1.460$) with quadratic LHY $Q_5 \approx 1 + \frac{3}{2}\epsilon_{\mathrm{dd}}^2 = 4.197$ (vs. exact $\mathrm{Re}[Q_5] = 4.432$): `#21 M = 0.4967`, `#22 M = 0.3466`.
3. **Reframed accurately:** Presented the $2\times$ zero-padded isolated dipolar kernel purely as a **numerical-accuracy necessity for our own compact $18\times 7\times 7\,\mu\mathrm{m}$ grid**, while noting that #21 and #22 sit on the steep transition cliff where sub-percent isolated parameter/LHY differences already span Sánchez-Baena et al.'s published values.

---

## Request 3 — Reproducible Time-Dependent Fast-Ramp 3D HO-SPGPE Code & Elimination of Missing External Files

**Reviewer request:**
> Please add the code and output behind the fast-ramp result ($\delta M$ of about $+0.01$ to $+0.05$, attributed to `pillar4b_results.json`, which is not in the materials) or remove it from the contrast budget and conclusions, since the SPGPE runs in `verify.py` keep temperature and chemical potential constant.

**Changes made:**
1. **Implemented genuine time-dependent fast-ramp 3D HO-SPGPE directly inside `verify.py` (Module 4):**
   - Added `InterpHthT` ($T^{3/2}$-interpolated $H_{\mathrm{th}}(n; T)$ across 13 knots from $112$ to $148\,\mathrm{nK}$, verified in Module 0 at off-knot midpoint $T = 128.5\,\mathrm{nK}$ to relative error $8.02 \times 10^{-4}$) and `_worker_p4_spgpe_ramp`.
   - Simulated **3 independent deterministic trajectories** initialized in the uncondensed Rayleigh–Jeans thermal state at $(T_0 = 148.0\,\mathrm{nK}, \mu_0 = -1.0\,E_0)$, thermalized $40\,\mathrm{ms}$, linearly ramped in **both $T(t): 148.0 \to 112.0\,\mathrm{nK}$ and $\mu(t): -1.0 \to +6.8\,E_0$** over $120\,\mathrm{ms}$ with time-varying $H_{\mathrm{th}}(n; T(t))$, and held $140\,\mathrm{ms}$ at $(112.0\,\mathrm{nK}, +6.8\,E_0)$.
   - Calibrated the constant-$(T = 112.0\,\mathrm{nK}, \mu)$ equilibrium HO-SPGPE directly at $\mu = 6.2\,E_0$ ($N_C = 12\,489, N_{\mathrm{low}} = 6878, M_{\mathrm{eq}} = 0.0980 \pm 0.0326$) and $\mu = 6.8\,E_0$ ($N_C = 15\,639, N_{\mathrm{low}} = 9089, M_{\mathrm{eq}} = 0.1336 \pm 0.0388$) and evaluated matched-$N_C$ $\delta M_{\mathrm{form,dyn}} = M_{\mathrm{ramp}} - M_{\mathrm{eq}}(N_C)$:
     - **Active evaporative growth** ($N_C \in [11.5, 14.5]\mathrm{k}$, mean $N_C = 13\,186, N_{\mathrm{low}} = 6751$): $M_{\mathrm{ramp}} = 0.1349 \pm 0.0164$ vs. $M_{\mathrm{eq}} = 0.1059 \implies$ **$\delta M_{\mathrm{form,dyn}} = +0.0291 \pm 0.0164$** (with $N_{\mathrm{low}}/N_C = 0.512$ below equilibrium $0.551\text{--}0.581$, confirming genuine dynamical excitation rather than excess condensate fraction).
     - **Post-ramp hold** ($180\text{--}260\,\mathrm{ms}$, mean $N_C = 15\,062, N_{\mathrm{low}} = 8542$): $M_{\mathrm{ramp}} = 0.1435 \pm 0.0105$ vs. $M_{\mathrm{eq}} = 0.1270 \implies$ **$\delta M_{\mathrm{form,dyn}} = +0.0164 \pm 0.0105$**.
2. **Removed all references to missing external files and unverified runs:**
   - Removed all mentions of `pillar4b_results.json`, `pillar4a_results.json`, `pillar2_hfb_thermal_cloud.py`, "work runs", and offline higher-grid runs (`96×36×36`, `96×48×48`, `128×64×64`) that were not executed by `verify.py`.
   - Added a direct damped real-time three-body-loss simulation ($\gamma = 7.5 \times 10^{-3}$, $100\,\mathrm{ms}$, Sohmen-fitted $L_3$, giving $\delta M = -0.0001$) inside `verify.py` Module 4 to replace the removed `pillar4a_results.json` reference.
   - Added Ronen et al. (2006), Lima & Pelster (2011), and Ketterle et al. (1999) to `## Sources` after downloading and opening every single cited paper from arXiv.

---

## Summary of Old vs. New Key Numbers

| Quantity | Previous submission | Revised submission (all directly in `verify.py`) |
|---|---|---|
| Headline equilibrium share ($\#9 - \#23$) | Unconditional $\sim 90\text{--}110\%$ across paper | **Conditional on fitted $a_s = 89.6 \pm 0.5\,a_0$** ($\epsilon_{\mathrm{dd}} = 1.460$): $13.8\%$ at $85\,a_0$, $56.1\%$ at $88\,a_0$, $87.8\text{--}107.1\%$ (TeGPE PSF30) / $101.3\%$ (HFB $M_{\mathrm{sub}}$) at $89.58\,a_0$, $46.1\%$ at $90.5\,a_0$, $1.1\%$ at $91.5\,a_0$ |
| Full 3D HFB $\Delta M_{\mathrm{sub}}$ at central $a_s = 85\,a_0$ | Not computed | **$-0.0418$** (vs. $+0.3609$ at fitted $89.58\,a_0$) |
| Decay #21 / #22 periodic-box control ($\epsilon_{\mathrm{dd}} = 1.460$) | Missing in `verify.py`; periodic aliasing claimed to resolve SB23 | **Periodic aliasing claim withdrawn**; explicit controls: `18×7×7` ($0.7605/0.7694$), `18×10×10` ($0.3425/0.2650$), `18×12×12` ($0.3024/0.0208$) vs. isolated ($0.2846/0.0171$); isolated $a_s=89.0, a_{\mathrm{dd}}=130.78$ ($0.3484/0.2785$) |
| Damped real-time loss decay ($\gamma = 7.5\times 10^{-3}$) | Cited missing `pillar4a_results.json` | Directly verified in Module 4 ($100\,\mathrm{ms}$): **$\delta M = -0.0001$** |
| Fast-ramp 3D HO-SPGPE $\delta M_{\mathrm{form,dyn}}$ | $+0.01\text{--}0.05$ attributed to missing `pillar4b_results.json` | Directly verified in Module 4 (3 seeds, $T: 148\to 112\,\mathrm{nK}, \mu: -1.0\to 6.8$): **$+0.0291 \pm 0.0164$** (growth) / **$+0.0164 \pm 0.0105$** (hold) |
| `verify.py` runtime & exit code | `150.11 s` (baseline re-run on this host: `225.66 s`), exit `0` | **`215.11–222.70 s`** on 8 workers, exit `0`, bit-for-bit deterministic |
