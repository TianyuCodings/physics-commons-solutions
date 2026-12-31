# Revision Log — PC-000513 (Addressing Issue #12602 Reviewer Requests)

This document lists each numbered reviewer request on Physics Commons Issue #12602 and records exactly how it was addressed in the revised `SOLUTION.md` and `verify.py`, with side-by-side old vs. new numbers.

---

## Request 1: Derive kinetic temperatures ($T_{t\to m} = 900\text{ K}$ RTA / $860\text{ K}$ PLD, $T_{t\to f} = 800\text{ K}$ PLD) from stated inputs and geometry, or label them as assumptions and restate results (including the $1281\text{ K}$ pure-$W_{\rm dil}$ rerun)

### What was wrong in Issue #12602
- `previous/verify.py` hardcoded $T_{t\to m} = 900\text{ K}$ (RTA), $T_{t\to m} = 860\text{ K}$ (PLD), and $T_{t\to f} = 800\text{ K}$ (PLD) without deriving them from the Stage I / Stage IIa free-energy equations, and `previous/SOLUTION.md` attributed $860\text{--}900\text{ K}$ to "Eshelby clamping" alone—whereas $W_{\rm dil} = 18.75\text{ meV/f.u.}$ lowers bulk HZO $T_{t\to m}^{\rm bulk} = 1750\text{ K}$ only to $1281.2\text{ K}$ ($\Delta T_{\rm dil} = -468.8\text{ K}$).
- Furthermore, the capped pure $\text{ZrO}_2$ row in `previous/verify.py` hardcoded $T_{t\to m} = 1073\text{ K}$ instead of the derived $T_{t\to m}^{\rm dil} = 1265.2 - 489.2 = 776.0\text{ K}$.

### How it was addressed in the revised `SOLUTION.md` and `verify.py`
1. **Explicit pure-$W_{\rm dil}$ ($1281.2\text{ K}$) audit and exact reruns (`verify.py` Check 5; `SOLUTION.md` Result, Derivation §4.2, Verification Table 2):**
   - Explicitly states that $W_{\rm dil} = 18.75\text{ meV/f.u.}$ alone lowers $1750.0\text{ K}$ only to **$1281.2\text{ K}$** (making $T_{\rm hi}^M = \min(T_{\rm ann}, 1281.2\text{ K}) = T_{\rm ann}$: $1073\text{ K}$ RTA, $1023\text{ K}$ PLD), and that reaching $900\text{ K}$ ($860\text{ K}$) requires $34.00\text{ meV/f.u.}$ ($35.60\text{ meV/f.u.}$), i.e., $+15.25\text{ meV/f.u.}$ ($+16.85\text{ meV/f.u.}$) beyond $W_{\rm dil}$.
   - Reproduces and reports the exact $1281.2\text{ K}$ reruns at $N_{\rm eff} = 52\text{ f.u.}$ (unchanged $T_{t\to f} = 573\text{ K}$ RTA / $800\text{ K}$ PLD, cross-checked by `SDIRK2` and `Radau` to $< 5\times 10^{-7}$):
     - **PLD PBE:** $f_O$ drops from `0.775` $\to$ **`0.000`** ($f_M = 1.000$)
     - **PLD SCAN:** $f_O$ drops from `0.948` $\to$ **`0.731`** ($f_M = 0.269$)
     - **RTA PBE:** $f_O$ drops from `0.942` $\to$ **`0.608`** ($f_M = 0.368$, $f_T = 0.024$)
     - **RTA SCAN:** $f_O$ changes from `0.917` $\to$ **`0.913`** ($f_M = 0.005$, $f_T = 0.082$)
     - **4-way common $N_{\rm eff}$ interval:** shrinks from `[48.0, 57.4]` f.u. $\to$ **`[57.33, 57.41]` f.u.** (where at $N_{\rm eff}=57.37$, PLD PBE reaches only $f_O = 0.381$, RTA SCAN $0.640$, RTA PBE $0.767$, PLD SCAN $0.994$).
2. **Thermodynamic derivation of $T_{t\to m}^{\rm eff}(h, r)$ and $T_{t\to f}^{\rm eff}(h, r)$ from stated Stage I + IIa & Theorem 2 inputs (`SOLUTION.md` §4.1–§4.2; `verify.py` Checks 2, 4 & 5):**
   - Derives $T_{t\to m}^{\rm eff}(h, r) = T_{t\to m}^{\rm bulk} - [W_{\rm clamp} + V_{\rm f.u.}(\gamma_m - \gamma_t)\xi_{\rm tot}]/\Delta S_{t-m}$ and $T_{t\to f}^{\rm eff}(h, r) = T_{t\to f}^{\rm bulk} - \{V_{\rm f.u.}[(\gamma_f^{(111)}-\gamma_t^{(111)})\xi_{\rm tb} - \Delta\gamma_{T-O}^{\rm GB}\xi_{\rm lat}] + W_{\rm dil}(T\to F)\}/\Delta S_{t-f}$, explicitly deriving via the Dupré relation ($\gamma^{\rm GB}/r = (2\gamma^{\rm surf} - W_{\rm ad})/r$) why Stage I free-surface $\xi_{\rm tot}=2/h+2/r$ (Materlik's isolated-cylinder / $\Delta W_{\rm ad}=0$ convention) vs bonded-GB $\xi_{\rm poly}=2/h+1/r$ differs from Stage IIa single-GB $\xi_{\rm lat}=1/r$.
   - Shows quantitatively where the extra $\sim 15\text{--}29\text{ meV/f.u.}$ in $T_{t\to m}^{\rm eff}$ originates without contradicting Stage I:
     - **Stage I finite-grain surface energy** (already present in $\Delta G_1$, zero residual shear): for $10\text{ nm}$ ($r=5\text{ nm}$) capped HZO, $\Delta E_{\rm surf} = 14.47\text{ meV/f.u.}$ (Wu mean, $\xi_{\rm tot}=6/h$) $\implies T_{t\to m}^{\rm eff} = \mathbf{919.3\text{ K}}$ ($9\text{ nm}$: **$879.1\text{ K}$**; bonded-GB $\xi_{\rm poly}=4/h$: **$1039.9\text{ K}$**); $\Delta E_{\rm surf} = 28.77\text{ meV/f.u.}$ (Batra mean, $6/h$) $\implies \mathbf{562.0\text{ K}}$ ($14\text{ nm}$: **$767.4\text{ K}$**, $h_{\max}=18.9\text{ nm}$: **$900.6\text{ K}$**; bonded-GB $4/h$: $\Delta E_{\rm surf} = 19.18\text{ meV/f.u.} \implies \mathbf{801.7\text{ K}}$); Wu $(111)$ $\implies \mathbf{1031.0\text{ K}}$.
     - **Residual epitaxial $\{111\}$ DME elastic penalty in uncapped PLD films (Theorem 2):** at uniform relaxation $f_{\rm rel} = 50\%$ (past the $42.0\%$ LME breakdown), $\Delta u_{\rm el}(M - T) = 36.43\text{ meV/f.u.} \implies T_{t\to m}^{\rm eff} = \mathbf{839.3\text{ K}}$ ($f_{\rm rel} = 60\%$: $23.31\text{ meV/f.u.} \implies 1167.2\text{ K}$, or $805.3\text{ K}$ with $10\text{ nm}$ Wu-mean surface energy).
     - **Residual untwinned shear (explicitly labeled as an uncalibrated assumption if invoked):** bridging $1281.2 \to 900\text{ K}$ purely via shear in the $\xi_{\rm tot}=0$ limit requires $1 - \eta_{\rm twin} = 0.298\text{--}0.399$ ($h/D = 2.0\text{--}0.25$), and cannot be applied uniformly in Stage I without breaking Table VI ($21/22 \to 16/22$).
   - Derives $T_{t\to f}^{\rm eff}$ for $10\text{ nm}$ PLD HZO with $60^\circ$ GBs: **$712.5\text{ K}$** (full-grain average, $1$ free top surface; $693.6\text{ K}$ with $W_{\rm dil}(T\to F)$) to **$866.0\text{ K}$** (interior, $0$ free surfaces) vs **$419.2\text{ K}$** at incommensurate $30^\circ$ GBs; explicitly relabels the previous `900 / 860 / 800 K` values as schematic assumptions (`Scenario S1`).
   - Adds a full **9-scenario sensitivity table (S1–S9)** (using the exact downhill upper bound $T_{\rm hi}^{OM} = \min(T_{\rm ann}, T_{t\to f}^{\rm eff}, T_{o\to m}^{\rm eff})$ for $O\to M$) showing how the 4-way $N_{\rm eff}$ overlap varies across derived and assumed temperatures: `[47.97, 57.41]` (S1), `[57.33, 57.41]` (S2 pure $W_{\rm dil}$), `[51.36, 57.38]` (S3), `[30.97, 39.65]` (S4 fully derived $10\text{ nm}$ Batra), `[35.87, 44.69]` (S5), **CLOSED** (S6 fully derived $10\text{ nm}$ Wu mean with vacuum-like $38^\circ$-GB 2-surface RTA where $T_{t\to f}^{\rm eff} = 400.5\text{ K}$), `[57.33, 57.38]` (S7), `[46.78, 57.38]` (S8 derived hybrid), and `[44.62, 57.38]` (S9 bonded-GB Batra $802\text{ K}$).
   - Fixes capped pure $\text{ZrO}_2$ $T_{t\to m}$ from `1073 K` to the derived $T_{t\to m}^{\rm dil} = \mathbf{776.0\text{ K}}$, yielding $(f_T, f_O, f_M) = (0.979, 0.020, 0.001)$ (pure tetragonal freeze-out, matching Müller 2012 rather than the previous $34\%$ monoclinic artifact).

---

## Request 2: Withdraw or qualify "parameter-free / zero fitted parameters" and "necessary and quantitatively sufficient" claims ($N_{\rm eff}$ calibration, Materlik Table VI sensitivity, and RTA not needing GB $T_{t\to f}$ elevation)

### What was wrong in Issue #12602
- `previous/SOLUTION.md` claimed a "parameter-free" / "zero fitted parameters" / "zero-parameter" framework and claimed all five factors were "both necessary and quantitatively sufficient", even though:
  1. $N_{\rm eff}$ was inferred from target outcomes;
  2. The `21/22` Materlik Table VI score depended on mixing Batra mean $\Delta\gamma_{m-t}$ with Wu $(111)$ $\Delta\gamma_{f-t}$, $38^\circ$ GB, and $18.75\text{ meV/f.u.}$ clamping;
  3. The RTA cases achieved $f_O > 0.9$ with bulk $T_{t\to f} = 573\text{ K}$ (no commensurate GB elevation of $T_{t\to f}$).

### How it was addressed in the revised `SOLUTION.md` and `verify.py`
1. **Withdrew all overclaimed labels everywhere:**
   - Removed every occurrence of `"parameter-free"`, `"zero fitted parameters"`, `"zero free parameters"`, `"zero-parameter"`, `"necessary and quantitatively sufficient"`, `"uniquely brackets"`, and `"universal overlap"` across `SOLUTION.md` and `verify.py`.
   - Explicitly stated in `Result`, `Claim`, `Derivation §4.2`, and `Comparison` that $N_{\rm eff}$ is a **calibrated phenomenological cluster-size parameter** inferred from retention and cooling-rate targets (not derived ab initio).
2. **Added complete 16-variant Materlik Table VI sensitivity matrix (`SOLUTION.md` Result, §4.1 Table 1, Verification; `verify.py` Check 4):**
   - Explicitly reports and verifies every reviewer-cited input variant (plus consistent orientation averages, Batra $(111)$, Dole/soft-$t$/unclamped limits, bonded-GB $\xi_{\rm poly}=2/h+1/r$ variants, and Materlik's own `19/22` fitted score computed directly from Table VI energies):
     - Mixed baseline (Batra mean $0.230$, Wu $(111)$ $0.270$, $38^\circ$ GB, $18.75$): **`21/22`** (unchanged `21/22` when adding $W_{\rm dil}(T\to F) = 0.69\text{ meV/f.u.}$)
     - Consistent Wu $(111)$ ($0.080$, $0.270$, $38^\circ$ GB, $18.75$): **`13/22`** (HZO $[6.3, 6.6]\text{ nm}$)
     - Wu mean $\Delta\gamma_{m-t}$ ($0.116$, Wu $(111)$ $0.270$, $38^\circ$ GB, $18.75$): **`18/22`** (HZO $[6.3, 9.5]\text{ nm}$)
     - Batra $(111)$ $\Delta\gamma_{m-t}$ ($0.130$, Wu $(111)$ $0.270$, $38^\circ$ GB, $18.75$): **`18/22`** (HZO $[6.3, 10.7]\text{ nm}$)
     - Consistent Wu mean ($0.116$, $0.456$, $38^\circ$ GB, $18.75$): **`14/22`** (window closed)
     - Consistent Batra mean ($0.230$, $0.580$, $38^\circ$ GB, $18.75$): **`16/22`** (window closed)
     - $60^\circ$ commensurate GB ($0.258$): **`16/22`**
     - $30^\circ$ poorly commensurate GB ($0.013$): **`18/22`**
     - No GB ($0.000$): **`16/22`**
     - Uniform $34.0\text{ meV/f.u.}$ clamp: **`16/22`** (HZO $h_{\max} \to \infty$)
     - Dole (1977) clamp ($20.46$): **`17/22`**; soft $t$-matrix ($13.38$): **`20/22`**; unclamped ($0$): **`16/22`**
     - Bonded-GB Stage I ($\xi_{\rm poly}=2/h+1/r$ capped): Batra mean **`20/22`** ($[6.3, 12.6]\text{ nm}$); Wu mean **`13/22`** ($[6.3, 6.3]\text{ nm}$).
   - Reframes the Stage I + IIa result honestly: the two-stage decoupling qualitatively explains why an intermediate thickness window exists without Materlik's contradicted $\gamma_f < \gamma_m$ sign and highlights why $(111)$ texture + electrode clamping matter, while quantitative cutoffs depend strongly on buried interfacial energies beyond vacuum-slab DFT.
3. **Replaced universal 5-factor necessity with a Regime-Dependent Leave-One-Out Factor Ablation Matrix (`SOLUTION.md` Result, Verification Table 3, Comparison; `verify.py` Check 6):**
   - Explicitly demonstrates that **all five factors are NOT universally necessary**:
     - **Fast-cooled ($50\text{ K/s}$) TiN-capped polycrystalline RTA HZO** achieves $f_O = \mathbf{0.931}$ (PBE) / $\mathbf{0.916}$ (SCAN) with **no commensurate $60^\circ$ GB elevation of $T_{t\to f}$** (4 factors suffice: nanoscale Stage I size + TiN dilatational clamping + Zr/dopant tuning + $V_O^{2+}$ kinetic barrier inversion; adding $60^\circ$ GB elevation adds only $+0.037$ to $0.968$ in RTA-2).
     - **Slow-cooled ($0.167\text{ K/s}$) uncapped epitaxial DME PLD HZO** (Shi et al. 2026) critically requires commensurate $60^\circ$ GBs: replacing $60^\circ$ GBs ($T_{t\to f}^{\rm eff} = 712.5\text{ K}$, $f_O = 0.841\text{--}0.986$) with incommensurate $30^\circ$ GBs ($T_{t\to f}^{\rm eff} = 419.2\text{ K}$) drops grain-averaged $f_O$ to $0.482$ (PBE) / $0.405$ (SCAN) with $f_T = 0.357\text{--}0.589$ and leaves the top $5.59\text{ nm}$ thermodynamically trapped in $T$.

---

## Additional Primary-Source Verification Fixes
- Updated Li et al. (2025) citation from the preprint Fig. 1h to the opened published Open Access article (*npj Comput. Mater.* **11**, 34 (2025), Fig. 1b inset).
- Verified Ma & Liu (2023) Table S1 ($E_T = 166.3\text{ meV/f.u.}$) alongside Zhu et al. (2024) Table 1 ($166.2\text{ meV/f.u.}$) in Check 3 (both give $3.01\%$, $3.87\%$, $5.37\%$ crossings).
- Updated Manna et al. (2026) complete author list directly from opened `authors.tex` and updated `Comparison with known results` to reference Issue #12602.
