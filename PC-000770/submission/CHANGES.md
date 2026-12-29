# Summary of Revisions for PC-000770 (Response to Issue #11593 Review)

This document details how each of the three numbered reviewer requests on Physics Commons Issue #11593 (`revision-1`) has been addressed across `SOLUTION.md` and `verify.py`. All reported numbers are reproduced by running `verify.py` from `/tmp` with `python3 -W error` (exit code `0`, runtime `~30 s`).

---

## Reviewer Request 1: Correct Theorem 4 Loss Timescale ($\tau = 4\Delta t / K$), $\mathrm{Da}_{\text{path}}$ vs. $\mathrm{Da}_K$, and VLF Criterion Characterization

**Reviewer critique:**
> *Please correct the loss timescale that follows from Theorem 4: with uniform loss your definitions give $\Phi = 2\sqrt{K\Delta t/\tau}$ at $\Xi = K$, so $\Phi = \Xi$ (equivalently $\mathrm{Da}_{\text{path}} = 1/2$ or $\mathrm{Da}_K = 1/2$) at $\tau = 4\Delta t/K$ (about $0.87\text{ d}$ for $\Delta t = 2\text{ d}$), not $2\Delta t/K$ ($0.43\text{ d}$), where $\Phi/(2\Xi)$ is about $0.71$; also note that $\mathrm{Da}_{\text{path}}$ equals $\sqrt{\mathrm{Da}_K/2}$ at $\Xi = K$ rather than $\mathrm{Da}_K$, update the VLF bound wherever it appears, and do not call it strict, since it comes from a leading-order comparison.*

**Exact changes made:**
1. **Corrected algebra in Derivation §4 (Theorem 4) and Result §1–§3:**
   - **Old (erroneous):** Equated $\mathrm{Da}_{\text{path}}$ with $\mathrm{Da}_K = 2\Delta t/(K\tau)$ for uniform loss and stated that $\Phi = \Xi$ ($\mathrm{Da}_{\text{path}} = 1/2$) occurs at $\tau_{\text{crit}} \simeq 2\Delta t/K \approx 0.43\text{ d}$ (for $\Delta t = 2\text{ d}, K = \ln 10^4 \approx 9.210$), calling the resulting VLF timescale bound `"strict"`.
   - **New (corrected):** Explicitly derived for uniform loss $\tau$ and constant $D_0$:
     $$\Phi(L) = 2\sqrt{\Xi(L, \Delta t)\,\frac{\Delta t}{\tau}} \implies \Phi\Big|_{\Xi = K} = 2\sqrt{K\,\frac{\Delta t}{\tau}}, \qquad \mathrm{Da}_{\text{path}}\Big|_{\Xi = K} = \frac{\Phi}{2\Xi}\Big|_{\Xi = K} = \sqrt{\frac{\Delta t}{K\tau}} = \sqrt{\frac{\mathrm{Da}_K}{2}} \quad\Bigl(\mathrm{Da}_K \equiv \frac{2\Delta t}{K\tau}\Bigr).$$
   - Setting $\Phi = \Xi = K$ (equivalently $\mathrm{Da}_{\text{path}} = 1/2$ or $\mathrm{Da}_K = 1/2$) yields the corrected leading-order crossover loss timescale:
     $$\tau_{\text{crit}} \simeq \frac{4\Delta t}{K} \approx 0.87\text{ d} \quad (0.869\text{ d for } \Delta t = 2\text{ d},\; K = \ln 10^4).$$
   - Explicitly noted that at the old value $\tau = 2\Delta t/K = 0.434\text{ d}$, $\mathrm{Da}_K = 1.00$, $\mathrm{Da}_{\text{path}}|_{\Xi=K} = 1/\sqrt{2} \approx 0.707$ ($\Phi/\Xi = \sqrt{2} \approx 1.414$), while half-saturation ($\sqrt{\Xi} = \sqrt{\Delta t/\tau}$, $\mathrm{Da}_{\text{path}} = 1$, $\mathrm{Da}_K = 2$) occurs at $\tau = \Delta t/K = 0.217\text{ d}$.
   - Updated the multi-month Damköhler estimate ($\Delta t = 180\text{--}638\text{ d}, \tau = 15\text{--}22\text{ d}$) to state both exact ranges: $\mathrm{Da}_K \approx 1.8\text{--}9.2 > 1/2$ and $\mathrm{Da}_{\text{path}}|_{\Xi=K} = \sqrt{\mathrm{Da}_K/2} \approx 0.94\text{--}2.15 > 1/2$.
2. **Removed the word `"strict"` and benchmarked leading-order $\tau_{\text{crit}} = 4\Delta t/K$ against the full PDE (`verify.py` Module 2b & Module 4d):**
   - Characterized $\tau_{\text{VLF}} \lesssim 4\Delta t/K \approx 0.87\text{ d}$ everywhere (Result, Derivation §4, Verification, Comparison) as a **leading-order asymptotic crossover estimate/criterion** rather than a strict bound.
   - Added **Module 2b** in `verify.py` verifying $\mathrm{Da}_{\text{path}}|_{\Xi=K} = \sqrt{\mathrm{Da}_K/2}$ to $<10^{-15}$ and running a uniform-loss PDE crossover sweep for Ozeke (2014) at $Kp = 6, \Delta t = 2\text{ d}$ (lossless $L_{\text{diff}} = 2.474$, where $\Xi(L_{\text{diff}}) = 8.305 < K = 9.210$ due to $\sqrt{w_{\text{out}}/w}$ and $\mathrm{erfc}$ prefactors):
     - At $\tau = 4\Delta t/K = 0.869\text{ d}$: $L_{\text{pde}} = 2.583$ ($+0.109\,R_E$), $L_{\text{CJ}} = 2.576$, $L_{\text{ss}} = 2.373$.
     - Exact steady-state crossover $L_{\text{ss}}(\tau_{\text{eq}}) = L_{\text{diff}}(2\text{ d}) = 2.474$ occurs at **$\tau_{\text{eq}} = 0.677\text{ d}$** ($\mathrm{Da}_K = 0.64$, $\mathrm{Da}_{\text{path}}|_{\Xi=K} = 0.566$, $L_{\text{pde}} = 2.618$)—$\sim 22\%$ shorter than the leading-order estimate $0.869\text{ d}$.
     - At $\tau = 2\Delta t/K = 0.434\text{ d}$: $L_{\text{pde}} = 2.712$ ($+0.238\,R_E$), $L_{\text{ss}} = 2.661 > L_{\text{diff}}$.
     - At $\tau = \Delta t/K = 0.217\text{ d}$: $L_{\text{pde}} = 2.967$, matching $L_{\text{ss}} = 2.965$.
   - Updated **Module 4d** VLF loss-wall tests inside $L = 2.8$ to test $\tau_{\text{VLF}} = 4\Delta t/K = 0.869\text{ d}$ alongside $0.50\text{ d}$:
     - March 2015: $+0.023\,R_E$ ($2.847 \to 2.871$) at $0.869\text{ d}$, $+0.034\,R_E$ ($2.881$) at $0.50\text{ d}$.
     - Uncapped May 2024: $+0.708\,R_E$ ($1.750 \to 2.459$) at $0.869\text{ d}$, $+0.797\,R_E$ ($2.547$) at $0.50\text{ d}$.

---

## Reviewer Request 2: Reconcile the Min-of-Max Edge Law with the 2D Runs (or Restrict Its Stated Scope)

**Reviewer critique:**
> *Please reconcile the min-of-max edge law with your own 2D runs, or restrict its stated scope: at $3.4$ MeV in March 2015 the chorus index is below $1$, yet adding chorus and seed injection moves the edge from $2.73$ (radial only) to $2.23$, and in May 2024 with $Kp$ capped at $6$ the full 2D edge is $1.97$ although the law, taking the radial-only edge $2.36$ as its radial and loss term, gives $\min(2.36, 2.42) = 2.36$, with several full 2D and chorus-only edges lying inside the stated cutoff $L_{\text{res}} = 2.42$.*

**Exact changes made (both scope restriction AND quantitative 2D reconciliation):**
1. **Explicitly restricted the scope of the uncoupled min-of-max law (Result §1, Derivation §5, Module 7):**
   - Withdrew the claim that $L_{\text{edge}}^{\text{uncoupled}} = \min\{\max(L_{\text{diff}}, L_{\text{loss}}),\, L_{\text{chorus}}\}$ predicts the coupled 2D PDE edges.
   - Restricted its stated scope cleanly to **uncoupled single-channel pathways** (1D radial diffusion + loss from $L_{\text{out}} = 6$ vs. sharp-cutoff bulk local chorus with $D_{LL} = 0$ and $\mathcal{C}_{\text{ch}} \ge 1$), where it serves as a **3-regime classifier and outer bound** on coupled 2D penetration.
2. **Derived and numerically verified the Coupled Two-Step Penetration Law $L_{\text{2-step}}$ (Derivation §5 & `verify.py` Module 6d-2, Module 7):**
   - When local chorus builds an $O(1)$ interior multi-MeV source down to $L_{\text{src}} = L_{\text{chorus}} = 2.42 < L_{\text{out}}$ (matching Miyoshi et al. 2026), ULF radial diffusion transports electrons inward from $L_{\text{src}}$ across the strictly shorter additive Liouville-Green diffusive distance $X(L; L_{\text{src}}) = X(L; L_{\text{out}}) - X(L_{\text{src}}; L_{\text{out}})$.
   - Applying Theorem 4 inward from $L_{\text{src}} = L_{\text{res}} = 2.42$ over the post-dropout storm action yields a **zero-free-parameter coupled two-step edge $L_{\text{2-step}} < \min(L_{\text{diff}}(L_{\text{out}}), L_{\text{chorus}})$** that naturally penetrates inside $L_{\text{res}} = 2.42$.
   - Verified across all 8 May 2024 2D runs ($3.4$ MeV) in **Module 6d-2**:
     - **May 2024 Ozeke $Kp_{\text{sat}} = 6.0$:** Radial-only $= 2.356$, uncoupled $\min(2.356, 2.420) = 2.356$, whereas coupled **$L_{\text{2-step}} = 1.981$** vs. Full 2D **$1.987$** (sharp gate `gw=0.005`, error $-0.006\,R_E$) and **$1.967$** (`gw=0.08`, error $+0.013\,R_E$)—directly reconciling the $1.97$ vs. $2.36$ gap!
     - Across all 8 models (Ozeke uncapped/$Kp_{\text{sat}} = 8.0, 7.5, 7.0, 6.0$, BA2000 $Kp_{\text{sat}} = 7.0$, Ali $Kp_{\text{sat}} = 6.0$, Liu 2016): max $|L_{\text{2-step}} - L_{\text{2D,sharp}}| = \mathbf{0.031\,R_E}$ (and max error across the 7 radially active `gw = 0.08` runs $= \mathbf{0.013\,R_E}$).
3. **Quantified why Chorus-only edges ($2.20 / 2.25 / 2.30$) lay inside $L_{\text{res}} = 2.42$ (`verify.py` Module 6d-1):**
   - Showed that the smooth resonance gate (`gate_width = 0.08`, $\Delta E_{\text{src}} = 5.6\text{ keV}$ around $70\text{ keV}$) leaves `growth_gate` $= 0.128$ at $L = 2.30$ and $0.059$ at $L = 2.25$, sufficient at the $10^{-4}$ flux level to extend Chorus-only inward by $\sim 0.17\,R_E$.
   - Sharpening `gate_width` from $0.08 \to 0.02 \to 0.005$ moves May 2024 Chorus-only $L_{10^{-4}}(2.0/3.4/5.2\text{ MeV})$ monotonically from $2.196/2.249/2.296 \to 2.370/2.387/2.390 \to \mathbf{2.427/2.434/2.433}$, matching $L_{\text{res}} = 2.420$ to $0.014\,R_E$.
4. **Quantified why March 2015 $3.4$ MeV moved from $2.73$ (Radial-only) to $2.23$ (Full 2D) despite $\mathcal{C}_{\text{ch}} = 0.16 < 1$ (`verify.py` Module 6d-3):**
   - Showed that while $\mathcal{C}_{\text{ch}} \ge 1$ marks bulk $O(1)$ energization ($E \le E_{\text{up}}$), the Gaussian-like high-energy diffusive tail $\sim \exp[-3/(2\mathcal{C}_{\text{ch}})]$ already reaches $10^{-4}$ ($e^{-K}$) once $\mathcal{C}_{\text{ch}} \gtrsim 3/(2K) = \mathbf{0.163}$. In March 2015 ($\delta_{\text{dep}} = 1$, $L_{\text{res}} = 1.40$), $\mathcal{C}_{\text{ch}}(2.5) = 0.53$ ($2.0$ MeV), $0.16$ ($3.4$ MeV), and $0.064$ ($5.2$ MeV).
   - Verified via a 4-way March 2015 ablation:
     - `Rad-only`: $2.757 / 2.733 / 2.747$
     - `Rad + Seed only (no chorus)`: $2.757 / 2.733 / 2.747$ (unchanged)
     - `Rad + Chorus (NO deep seed injection)`: $2.825 / 2.751 / 2.715$ (unchanged within $0.03\,R_E$ at $3.4$ MeV)
     - `Cho-only (chorus + deep seed)`: $2.258 / 2.340 / 2.429$
     - `Full 2D (chorus + deep seed + radial)`: $2.111 / 2.232 / 2.600$
     confirming that deep in-situ seed injection down to statistical $L_{pp} = 2.30$ activates the sub-threshold chorus tail at $2.0$–$3.4$ MeV (while leaving $5.2$ MeV, where $\mathcal{C}_{\text{ch}} = 0.064 \ll 0.163$, near $2.60$).

---

## Reviewer Request 3: Revise the March 2015 Comparison Against Baker et al. (2016)

**Reviewer critique:**
> *Please revise the March 2015 comparison with observations: Baker et al. (2016) report a barrier between $L$ of about $2.6$ and above $2.8$ depending on energy, with electrons below $3$ MeV reaching about $2.6$, whereas your full 2D edges at $2.0$ and $3.4$ MeV are $2.11$ and $2.23$, so either compare the same edge definition against the data and show agreement, or state this as a discrepancy of the 2D model.*

**Exact changes made:**
1. **Withdrew the claim that the baseline March 2015 Full 2D run matches Baker et al. (2016) at $2.0$–$3.4$ MeV:**
   - **Old:** Claimed in Comparison §1 that `L_{10^-4} = 2.11 / 2.23 / 2.60` was *"consistent with Baker et al. (2016)'s finding that $<3$ MeV penetrated farther inward than $>5\text{--}7$ MeV"* without stating the $0.4\text{--}0.5\,R_E$ mismatch.
   - **New:** Directly cited Baker et al. (2016, full text read via PMC5101849): barrier spanning $L \approx 2.6$ ($E < 3$ MeV) up to $L > 2.8$ ($>7.7$ MeV), with Figure 8 showing $2.1, 2.6, 3.4, 4.2$ MeV fluxes rising to $10^5\text{--}10^6$ outside $L \sim 3.0$ while remaining at background inside $L \sim 2.7$ during 17–19 March over REPT's 4-decade dynamic range ($10^2\text{--}10^6$), and Figure 9 placing the EMFISIS/HOPE measured plasmapause at $L_{pp} \approx 3.1$ on 19 March.
2. **Performed an explicit edge-definition sweep (`verify.py` Module 6d-3) and stated the discrepancy plainly:**
   - Evaluated baseline March 2015 Full 2D across fractional thresholds $10^{-1}, 10^{-2}, 10^{-3}, 10^{-4}$:
     - $2.0$ MeV: $L(10^{-1}/10^{-2}/10^{-3}/10^{-4}) = 2.48 / 2.26 / 2.18 / 2.11$, with $J(2.5)/J_{\text{pk}} = 11\%$ and $J(2.7)/J_{\text{pk}} = 16\%$.
     - $3.4$ MeV: $L(10^{-1}/10^{-2}/10^{-3}/10^{-4}) = 3.03 / 2.60 / 2.34 / 2.23$, with $J(2.5)/J_{\text{pk}} = 0.57\%$ and $J(2.7)/J_{\text{pk}} = 1.6\%$.
   - Explicitly stated in **Result §6, Claim, Verification Module 6d-3, Comparison §1, and Limitations** that the **$0.4\text{--}0.5\,R_E$ over-penetration at $2.0$–$3.4$ MeV is a genuine discrepancy of the baseline statistical $Kp$-driven 2D model** (persisting across $10^{-3}\text{--}10^{-4}$ thresholds, not merely a threshold mismatch).
3. **Diagnosed the physical cause quantitatively (`verify.py` Module 6d-3):**
   - Showed that the over-penetration is caused by the statistical `Lpp_OBM(Kp)` formula holding $L_{pp} = 2.30$ for $42\text{ h}$ while injecting full outer-belt-level $0.22$ MeV seeds and statistical chorus right down to $L \approx 2.2\text{--}2.3$—contrary to Baker et al. (2016)'s observed $L_{pp} \approx 3.1$ on 19 March and Jaynes et al. (2018)'s observed post-main-phase chorus subsidence.
   - Demonstrated via diagnostic sensitivity runs in the exact same 2D PDE that constraining $L_{pp} \ge 2.8$ retracts March 2015 edges to $2.435 / 2.520 / 2.655$ and constraining $L_{pp} \ge 3.0$ retracts them to **$2.540 / 2.616 / 2.692$** ($6.4\text{ dec}/R_E$), closely bracketing Baker et al. (2016)'s observed $L \approx 2.6\text{--}2.8$ (while radial-only gives $2.757 / 2.733 / 2.747$).

---

## Additional Quality & Citation Fixes

- **Corrected Liu et al. (2016) DOI:** Fixed the misattributed DOI in the prior submission (`10.1002/2015JA021691`) to the verified DOI `10.1002/2015GL067398` (*Geophys. Res. Lett.*, 43, 1023–1030).
- **Cleaned `## Sources`:** Verified every listed source was directly opened (full text via EuropePMC or abstract/metadata via Crossref/PubMed), removed unopened entries, and added Issue #11593 in `## Comparison with known results`.
