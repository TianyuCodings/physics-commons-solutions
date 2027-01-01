# Changes in Revision of PC-003693 (Issue #12818)

This revision addresses every point raised by the reviewers on Issue `#12818` and adds direct verification of pre-Watsonian convex bounds, single-channel ablations, multi-seed spreads against the proper Eq. (2.29) baseline, operator/matching controls, and low-spin Froissart-Gribov channel decompositions in `verify.py` (which completes in **232.9 s** with exit code 0).

---

## Response to Reviewer Request 1

> *1. Please redo the three-channel baseline with unitarity saturation kept on the partial waves that have no form factor, as in Eq. (2.29) of arXiv:2403.10772 (your solver's include_rest_pw option), and restate the S2 and D2 narrowing against it, because in our rerun at w_el=40 this removes the large positive S2 jump at 1.0 to 1.4 GeV and nearly all of the D2 difference at 1.78 GeV (the S2 sign near 1.8 GeV does still differ, so that part can be reported).*

**Resolution:**
- **Code (`verify.py`):** Changed the default of `GTBModel.watson_objective` and `GTBModel.run_watson` to `include_rest_pw=True`, and re-ran every three-channel baseline (`BASE_sat`) in Suite 4 with `include_rest_pw=True` (retaining pure unitarity saturation on `F1, S2, D2` up to $s_0$, matching Eq. 2.29 and ancillary `GTB_numerics.m` of `arXiv:2403.10772` as well as `functional3_enabled=True` in `gtb_Nc.ipynb`).
- **Restated `S2` and `D2` narrowing against `BASE_sat` (old vs new numbers):**
  - **At $w_{\text{el}}=40, \epsilon^\chi=4\times 10^{-3}$ (`zero` seed):**
    - Old (`BASE` with `include_rest_pw=False`): `S2 = [-2.7, +131.9, +129.7, +124.4]°`, `D2 = [0.1, 6.3, 56.5, +123.6]°` vs `FULL`: `S2 = [-8.3, -7.9, -3.3, -2.7]°`, `D2 = [0.2, 6.2, 24.8, +39.8]°`.
    - New (`BASE_sat` with `include_rest_pw=True`): `S2 = [-10.9, -15.8, -5.3, +17.0]°`, `D2 = [0.1, 3.9, 19.7, +41.0]°` vs `FULL`: `S2 = [-8.3, -7.9, -3.3, -2.7]°`, `D2 = [0.2, 6.2, 24.8, +39.8]°`.
    - As the reviewer noted, the large positive `S2` jump at $1.0\text{–}1.4\text{ GeV}$ and nearly all of the `D2` difference at $1.78\text{ GeV}$ (`+41.0°` vs `+39.8°`) vanish once Eq. (2.29) saturation is restored. We now state this explicitly and report only the effects that survive against `BASE_sat`:
      1. The **`S2` sign near $1.78\text{ GeV}$** still differs at both $\epsilon^\chi=2\times 10^{-3}$ (`+25.0°` in `BASE_sat` vs `-2.4°` in `FULL`, and `+3.8°` vs `-2.9°` at $1.44\text{ GeV}$) and $\epsilon^\chi=4\times 10^{-3}$ (`+17.0°` in `BASE_sat` vs `-2.7°` in `FULL`), confirmed as an Omnès collinear-matching effect by `FULL_s2env_w40_e2` (`+17.9°, +33.6°`).
      2. Across the **$\epsilon^\chi \in \{2, 4, 8\}\times 10^{-3}$ scan (`zero` seed, $w_{\text{el}}=40$)**, `S2` spreads at $(1.02, 1.44, 1.78)\text{ GeV}$ narrow against `BASE_sat` from $(13.2^\circ, 33.4^\circ, 58.9^\circ)$ to $(3.7^\circ, 2.5^\circ, 1.8^\circ)$ (previously overstated as $141.7^\circ \to 3.7^\circ$ and $129.5^\circ \to 2.4^\circ$), whereas `D2` on the `zero` seed does **not** narrow substantially across $\epsilon^\chi$ ($(8.2^\circ, 10.2^\circ)$ in `BASE_sat` vs $(11.4^\circ, 6.6^\circ)$ in `FULL`, previously overstated as $99.2^\circ \to 6.6^\circ$).
      3. Across **3 initial seeds (`zero`, `max_lam`, `min_lam`) at $w_{\text{el}}=40, \epsilon^\chi=2\times 10^{-3}$**, `BASE_sat` still exhibits wide seed-to-seed spread at $1.78\text{ GeV}$ ($50.2^\circ$ in `S2`, $26.7^\circ$ in `D2`), which `FULL` narrows to $1.1^\circ$ in `S2` ($46\times$) and $2.4^\circ$ in `D2` ($11\times$).
      4. Prior to Watsonian saturation (new Suite 3), pre-Watsonian convex feasible bounds show **$<0.02\%$ narrowing** between `BASE` and `FULL`, proving via the Schur complement that all narrowing enters strictly through Watsonian saturation.
      5. At $\epsilon^\chi \ge 4\times 10^{-3}$, `F1` still exhibits a genuine UV-driven $\rho_3(1690)$-like resonance (`+52.3°` in `BASE_sat` vs `+131.9°` in `FULL`, isolated to `+F1` in `BF1_sat_w40_e4`: `+131.7°`).

---

## Response to Reviewer Request 2

> *2. Please revise the a_2^(2) claims, since the baseline without your new inputs already gives about the same value (10^4 a_2^(2) = 1.70 against a one-loop value of 1.99 at eps_chi = 2e-3 with saturation restored) and your direct value roughly doubles from 1.71 to 3.51 at eps_chi = 4e-3, so neither the agreement with the Roy-equation value nor a stable direct estimate can currently be credited to the new UV constraints, although at eps_chi = 4e-3 they do close the direct versus one-loop gap and you can report that as such.*

**Resolution:**
- **Withdrawn claims:** Removed all claims crediting the new `F1, S2, D2` UV constraints with either (a) the agreement of $10^4 a_2^{(2)} \approx +1.71$ with the CGL Roy-equation value $+1.70\pm 0.13$, or (b) a stable direct estimate of $a_2^{(2)}$.
- **Revised claims backed by `verify.py`:**
  - At $w_{\text{el}}=40, \epsilon^\chi=2\times 10^{-3}$, `BASE_sat` (without new UV inputs) already gives $10^4 a_2^{(2)}|_{\text{direct}} = +1.707$ vs one-loop ChPT $+2.000$ (gap $-0.29$; at $w_{\text{el}}=80$: $+1.704$ vs $+1.990$), matching `FULL`'s $+1.712$ vs $+1.966$ (gap $-0.25$; at $w_{\text{el}}=80$: $+1.649$ vs $+1.926$). Low-spin Froissart-Gribov decomposition (Suite 4) explains why: `S2` ($+0.082$) and `D2` ($+0.058$) contribute $<10\%$ of $a_2^{(2)}$, which is governed by the cancellation between `S0` ($+3.538$) + `D0` ($+1.407$) and `P1` ($-3.549$) + `F1` ($-0.560$).
  - Across $\epsilon^\chi \in \{2, 4, 8\}\times 10^{-3}$ ($w_{\text{el}}=40$), direct $10^4 a_2^{(2)}$ is **not stable** in either model: `FULL` roughly doubles from $+1.712$ to $+3.515$ at $\epsilon^\chi=4\times 10^{-3}$ and rises to $+5.516$ at $\epsilon^\chi=8\times 10^{-3}$ (`BASE_sat`: $+1.707 \to +3.330 \to +6.229$). Across the 3 initial seeds at $\epsilon^\chi=2\times 10^{-3}$, `FULL` spans $[+1.314, +2.235]$, no narrower than `BASE_sat` ($[+1.304, +2.090]$).
  - **What is credited to the new UV constraints for $a_2^{(2)}$:** At $\epsilon^\chi = 4\times 10^{-3}$ (where $\lambda \simeq 0.0234$ is closest to the Weinberg value $0.0230$), the new UV inputs close the direct vs one-loop ChPT gap from $-0.68$ in `BASE_sat` ($+3.330$ vs $+4.005$) to $-0.004$ in `FULL` ($+3.515$ vs $+3.519$), isolated by single-channel ablation to the $\mathcal{O}_{S2}$ constraint (`BS2_sat_w40_e4`: $+3.293$ vs $+3.354$, gap $-0.06$).

---

## Response to Reviewer Request 3

> *3. Please make the write-up's numbers match the shipped code and output, in particular the FULL w_el=0 row (shipped a_2^(2) = -0.24 with gap -1.69, not +0.74 and -1.05, so the new inputs alone barely change the gap) and the FULL w_el=80 row (shipped 1.65, not 1.39), and correct the conclusions drawn from them.*

**Resolution:**
- Every single number in `SOLUTION.md` and `CHANGES.md` has been audited verbatim against the verbatim stdout of `/workspace/submission/PC-003693/verify.py`, and all previously unverified off-script numbers were removed in favor of runs directly executed by `verify.py`.
- **Specific row corrections (old write-up $\to$ new write-up matching shipped `verify.py`):**
  - `FULL_w0_e2`:
    - Old write-up: $\lambda=0.01854$, $a_0^{(0)}=0.1602$, $10^4 a_2^{(0)}=26.16$, $10^5 a_3^{(1)}=+249.2$, $10^4 a_2^{(2)}|_{\text{dir}}=+0.740$, ChPT $=+1.791$, gap $=-1.05$, $\Im h_3^1=7.4\times 10^{-7}$, `S2=[-6.8,-5.0,-1.5,-2.9]`, `D2=[0.0,5.5,23.5,37.5]`, `F1=[-0.0,0.3,7.9,+33.9]`.
    - New (verbatim `verify.py` output): $\lambda=0.01823$, $a_0^{(0)}=0.1556$, $10^4 a_2^{(0)}=22.03$, $10^5 a_3^{(1)}=+269.1$, $10^4 a_2^{(2)}|_{\text{dir}}=-0.238$, ChPT $=+1.452$, gap $=-1.69$, $\Im h_3^1=7.9\times 10^{-7}$, `S2=[-6.4,-4.1,-1.4,-3.4]`, `D2=[0.1,5.9,22.4,33.9]`, `F1=[-0.0,1.2,18.3,+67.2]`.
    - **Corrected conclusion:** Adding the new UV constraints alone ($w_{\text{el}}=0$) does **not** fix the wrong-sign $a_2^{(2)}$ bias and barely changes the direct–ChPT gap ($-1.86$ in `BASE_sat_w0_e2` vs $-1.69$ in `FULL_w0_e2`, with sub-threshold $F1$ injecting $-3.268$ vs $-3.147\times 10^{-4}$); $4\pi$-threshold elasticity ($w_{\text{el}}>0$) is strictly required to remove the sub-threshold bias.
  - `FULL_w40_e2`:
    - Old write-up: $\lambda=0.01855$, $a_0^{(0)}=0.1581$, $10^4 a_2^{(0)}=16.69$, $10^4 a_2^{(2)}|_{\text{dir}}=+1.704$, ChPT $=+1.958$, $\Im h_3^1=2.8\times 10^{-11}$, `F1=[0.1,-0.7,-0.8,+2.7]`.
    - New (verbatim `verify.py` output): $\lambda=0.01854$, $a_0^{(0)}=0.1580$, $10^4 a_2^{(0)}=16.71$, $10^4 a_2^{(2)}|_{\text{dir}}=+1.712$, ChPT $=+1.966$, $\Im h_3^1=2.2\times 10^{-11}$, `F1=[0.1,-0.7,-0.9,+2.6]`.
  - `FULL_w80_e2`:
    - Old write-up: $\lambda=0.01897$, $a_0^{(0)}=0.1608$, $10^4 a_2^{(0)}=15.33$, $10^5 a_3^{(1)}=+7.8$, $10^4 a_2^{(2)}|_{\text{dir}}=+1.388$, ChPT $=+1.672$, gap $=-0.28$, $\Im h_3^1=1.9\times 10^{-11}$, `S2=[-8.3,-10.0,-2.8,-1.8]`, `D2=[-0.0,1.8,14.1,32.2]`, `F1=[0.1,-0.4,0.3,+6.5]`.
    - New (verbatim `verify.py` output): $\lambda=0.01860$, $a_0^{(0)}=0.1584$, $10^4 a_2^{(0)}=16.24$, $10^5 a_3^{(1)}=+8.2$, $10^4 a_2^{(2)}|_{\text{dir}}=+1.649$, ChPT $=+1.926$, gap $=-0.28$, $\Im h_3^1=2.6\times 10^{-11}$, `S2=[-7.9,-9.3,-2.9,-2.4]`, `D2=[0.0,2.2,14.9,32.8]`, `F1=[0.1,-0.6,-0.4,+4.8]`.
    - **Corrected conclusion:** Doubling $w_{\text{el}}$ from $40$ to $80$ keeps both `FULL` ($+1.712 \to +1.649$) and `BASE_sat` ($+1.707 \to +1.704$) on a tighter plateau than previously reported.
  - `FULL_w40_e4`:
    - Old write-up: $10^4 a_2^{(0)}=23.52$, $10^5 a_3^{(1)}=+10.3$, $10^4 a_2^{(2)}|_{\text{dir}}=+3.511$, ChPT $=+3.517$, gap $=-0.01$, $\Im h_3^1=7.5\times 10^{-9}$, `S2=[-8.3,-7.9,-3.2,-2.7]`.
    - New (verbatim `verify.py` output): $10^4 a_2^{(0)}=23.51$, $10^5 a_3^{(1)}=+10.4$, $10^4 a_2^{(2)}|_{\text{dir}}=+3.515$, ChPT $=+3.519$, gap $=-0.00$ ($-0.004$), $\Im h_3^1=8.1\times 10^{-9}$, `S2=[-8.3,-7.9,-3.3,-2.7]`.

---

## Additional Audit Fixes

- **Algebraic typo in Derivation §2(a):** Corrected the $F1$ Brodsky-Lepage intermediate factor from $C_F/N_c^2$ to $C_2(N_c)/N_c^2 = C_F/N_c$ (with $C_2(N_c) = (N_c^2-1)/2 = 4$ at $N_c=3$, matching Eq. 6.26 of `arXiv:2403.10772` and the right-hand side $56\pi\alpha_s f_\pi^2/(3s)$ already used in `verify.py`), and added an explicit assertion for it in Suite 1.
- **Sources hygiene:** Removed two secondary references from the previous `## Sources` (`arXiv:2611.38124`, `arXiv:2606.19420`) that were not needed or opened, retaining only primary and secondary sources directly opened and verified against their LaTeX/metadata.
- **Additional algebraic checks in `verify.py`:** Added explicit $4\times 4$ Weyl-basis Dirac Fierz verification for `D2` (`LL, RR, LR, AA`) in Suite 1 and a Froissart-Gribov dispersion check on single- and double-spectral basis vectors in Suite 2.
