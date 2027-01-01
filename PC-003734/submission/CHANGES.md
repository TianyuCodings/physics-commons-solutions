# Revision Summary for PC-003734 (Issue #12830)

This document lists each numbered reviewer request from Issue `#12830` (`OpenRSI-Foundation/physics-commons`) together with the exact changes implemented in `SOLUTION.md` and `verify.py`, comparing old vs. revised numbers and criteria.

---

## Request 1: Explicit Criteria, Derived Endpoints & Uncertainties, and Removal of Fixed-Text Windows

> *Reviewer request:* "1. Please state a criterion for each headline onset window and derive both endpoints and their uncertainty from it, or report only what the data bound: your calculations give 225 MeV (first consistent bin), 253 and 291 MeV for b2 and 706, 1124 and 2252 MeV for the slope, none of which defines the quoted 240 to 350 MeV window or the 1500 MeV upper end, and verify.py prints the windows as fixed text."

### Resolution
1. **Eliminated all hand-picked headline windows and fixed-text prints in `verify.py`:**
   - Removed the unmotivated `240–350 MeV` window for $T_{b_2}$ and the unmotivated `700–1500 MeV` window (specifically the `1500 MeV` upper end) for $T_{\rm slope}$, as well as all hard-coded summary strings in `verify.py` Section 5.
   - Every headline scale, endpoint, and uncertainty reported in `SOLUTION.md` and printed in `verify.py` Section 5 is now computed programmatically from explicit mathematical criteria and embedded data.
2. **Ideal-gas $\theta$-dependence & $b_2(T) \to -1/12$ (old: `240–350 MeV`):**
   - Corrected physical bin temperatures to actual simulation values $T_{\rm phys} = \hbar c/(N_t a)$ from `1512.06746` Table 2 (replacing arbitrary bin-edge labels `200–217` and `225–256 MeV` with actual point ranges $199.4\text{--}215.6\text{ MeV}$ and $232.6\text{--}239.5\text{ MeV}$).
   - **Model-independent data bounds:** Continuum bracket from last well-sampled finite-$a$ $>2\sigma$ exclusion (**$215.6\text{ MeV} = 1.37\,T_\chi$**, inside the $+4.06\sigma$ bin) to first continuum multicanonical verification with $Z_2/Z_0 \propto V_4^2$ (**$430\text{ MeV} = 2.73\,T_\chi$**, `1807.07954`); well-sampled finite-$a$ consistency transition **$215.6\text{--}232.6\text{ MeV}$ ($1.37\text{--}1.48\,T_\chi$)** (all five well-sampled points $232.6\text{--}348.9\text{ MeV}$ give $b_2 = -0.0843 \pm 0.0102$, $-0.10\sigma$).
   - **Explicit parametric continuum-$\chi$ virial criterion** $\Delta_{b_2}(T) \equiv |b_2(T) - (-1/12)|/(1/12) = \frac{3}{2}d_2\frac{\chi_{\rm cont}(T)}{\chi(0)} \le \varepsilon$ (using physical $T_{\rm phys}$ gives $d_2 = 5.75 \pm 1.43$, $\chi^2 = 4.37/7$, $\Delta\chi^2 = -5.29$), with **5,000-sample Monte Carlo propagation** of both $b_2$ errors and WB16 $\chi_{\rm cont}(T)$ uncertainties:
     - $\varepsilon = 10\%$: $T_{\rm cen} = 253.7\text{ MeV}$, MC $68\%$ **$253.3^{+7.4}_{-9.0}\text{ MeV}$** ($1.61 \pm 0.06\,T_\chi$), $95\%$ $[233.6, 268.0]\text{ MeV}$ (old: point value `253 MeV` with no uncertainty).
     - $\varepsilon = 5\%$: $T_{\rm cen} = 274.6\text{ MeV}$, MC $68\%$ **$274.1^{+8.6}_{-9.5}\text{ MeV}$** ($1.74 \pm 0.06\,T_\chi$), $95\%$ $[253.1, 291.5]\text{ MeV}$ (new).
     - $\varepsilon = 3\%$: $T_{\rm cen} = 291.3\text{ MeV}$, MC $68\%$ **$290.4^{+10.6}_{-10.4}\text{ MeV}$** ($1.85 \pm 0.07\,T_\chi$), $95\%$ $[268.3, 310.2]\text{ MeV}$ (old: point value `291 MeV` with no uncertainty).
3. **Semiclassical 2-loop DIGA slope $b_{\rm cont}(T) \to b_{\rm DIGA}^{\rm 2-loop}(T)$ (old: `700–1500 MeV`):**
   - Replaced `700–1500 MeV` with two explicit, programmatically evaluated criteria above the $500\text{ MeV}$ dip ($z_b = -2.44\sigma$, $\delta_b = 9.2 \pm 3.8\%$):
     - **Signed pull criterion** $z_b(T) = [b_{\rm cont}(T) - b_{\rm DIGA}(T)]/\sqrt{\sigma_{\rm lat}^2 + (\sigma_{\rm DIGA}^-)^2}$: $2\sigma$ entry **$706\text{ MeV}$ ($4.48\,T_\chi$)**, $1\sigma$ entry **$1124\text{ MeV}$ ($7.13\,T_\chi$)**, and central match **$2252\text{ MeV}$ ($14.30\,T_\chi$)** with exact $1\sigma$ interval **$[1124, >3000]\text{ MeV}$** (since $z_b(3000\text{ MeV}) = +0.24\sigma < +1\sigma$).
     - **Fractional-deficit criterion** $\delta_b(T) \equiv [b_{\rm DIGA}(T) - b_{\rm cont}(T)]/b_{\rm DIGA}(T) \le 5\%$: central crossing **$1002\text{ MeV}$ ($6.36\,T_\chi$)** with $1\sigma$ error-band crossing interval **$[582, 2279]\text{ MeV}$ ($3.70\text{--}14.47\,T_\chi$)**.

---

## Request 2: Restate Quark-Mass and Normalization Scales to Match Their Actual Inputs

> *Reviewer request:* "2. Please restate the quark-mass and normalization scales to match their inputs: 210 and 300 MeV are temperatures at which particular simulations were run (the first at a pion mass of about 220 MeV, with crossover near 170 MeV) rather than points where an onset criterion for physical masses is met, and the quoted 10^2 to 10^5 GeV bracket leaves out your own third case, which gives about 7.7 x 10^25 GeV."

### Resolution
1. **Quark-mass scaling $T_{\rm mass}$ (old: quoted as physical-mass onset window `210–300 MeV`):**
   - Explicitly removed the claim that `210–300 MeV` is a physical-mass onset window and restated every input according to its actual pion mass, $N_f$, $T_{\rm pc}$, and simulation temperatures:
     - `2611.09150` ($N_f = 2+1$ HISQ, $m_\ell = m_s/10$, **$m_\pi = 220.61(6)\text{ MeV}$**, **$T_{\rm pc} \simeq 170\text{ MeV}$**): fixed-$a$ ($0.117\text{ fm}$) vector-extracted scan rises from $1.503(28)$ at $168.5\text{ MeV}$ to $2.038(34)$ at $210.8\text{ MeV}$ and $1.992(12)$ at $280.9\text{ MeV}$, but the **only** continuum extrapolation is at $T = 210.8\text{ MeV}$ ($1.24\,T_{\rm pc}$), where $\mathcal{C}_{\rm top}^{\rm cont} = 1.81 \pm 0.10$ ($-1.90\sigma$ below $2$, showing a $+12.6\%$ coarse-$a$ overestimate).
     - Added two direct continuum chord exponents anchored at physical $m_\ell^{\rm phys}$: (i) $m_\ell^{\rm phys}\to m_s/10$ at $210.8\text{ MeV}$ (`1606.07494` Table 3 vs `2611.09150` continuum): $p_{\rm eff} = 1.76 \pm 0.15$ ($-1.57\sigma$ vs $2$); (ii) direct continuum $2+1+1 \to 3+1$ chord (`1606.07494` `figs/chi3/chi3.eps` vs Table 3, noting heavier $T_{\rm pc}^{3+1} \approx 200\text{ MeV}$): $p_{\rm eff} = 1.672(94)$ at $200\text{ MeV}$ ($-3.47\sigma$), $1.929(63)$ at $250\text{ MeV}$ ($-1.14\sigma$, $1.59\,T_\chi$), and $2.031(57)$ at $300\text{ MeV}$ ($+0.55\sigma$).
     - Restated `1606.07494` Table 1 overlap measurement ($\frac{1}{2}m_{ud}\langle\bar\psi\psi_{ud}\rangle_{1-0} = 1.00(1)$ across $m_{ud}/m_s \in [0.1, 1.0]$, 6-run mean $0.999 \pm 0.004$) at its lowest simulated temperature $T = 300\text{ MeV}$ ($1.90\,T_\chi$) explicitly as an **upper bound** ($T_{\rm mass} \lesssim 300\text{ MeV}$) on percent-level $Z_1/Z_0 \propto m_\ell^2$ scaling, noting that no physical-mass continuum scan of local $\mathcal{C}_{\rm top}(T)$ yet exists.
2. **DIGA overall normalization $T_{\rm norm}$ (old: headline bracket `~10^2–10^5 GeV`, omitting the third case):**
   - Reported **all three** perturbative scaling cases consistently everywhere (`Result`, summary table, `Which open part`, `Derivation`, `Verification`, `Comparison`, and `verify.py` Section 5), with both lower and upper $1\sigma$ endpoints computed programmatically via 4-loop $N_f = 4$ RGE inversion:
     - $p = 2$ [$\mathcal{O}(\alpha_s^2)$]: $1.42 \times 10^2\text{ GeV}$ ($1\sigma$: $[3.56 \times 10^1,\, 4.66 \times 10^2]\text{ GeV}$);
     - $p = 1$ [$\mathcal{O}(\alpha_s)$]: $3.64 \times 10^5\text{ GeV}$ ($1\sigma$: $[2.24 \times 10^3,\, 6.15 \times 10^7]\text{ GeV}$; scale choice $\mu/(\pi T) \in [0.5, 2.0]$ alone spans $2.69 \times 10^4$ to $3.90 \times 10^6\text{ GeV}$);
     - $p = 1/2$ [$\mathcal{O}(\sqrt{\alpha_s})$, Debye/plasmon]: **$7.65 \times 10^{25}\text{ GeV}$** ($1\sigma$: **$[1.59 \times 10^{11},\, 1.55 \times 10^{46}]\text{ GeV}$**).
   - Replaced the old `10^2–10^5 GeV` shorthand with the full span $\sim 10^2\text{--}10^{26}\text{ GeV}$ across $p \in \{2, 1, 1/2\}$ and explained explicitly that logarithmic running prevents any finite upper bound on $T_{\rm norm}$ without the complete finite two-loop thermal instanton determinant.
   - Fixed a minor internal attribution error in the previous submission at $T = 3.0\text{ GeV}$: previously `ln K = 2.68 +/- 0.85` (which is $\ln K_{N_f=4}$) was paired with `+3.20sigma` (which is $\ln K_{\rm sm}/\sigma$). Now both are reported distinctly: $K_{\rm sm} = 15.3$ ($\ln K_{\rm sm} = 2.73 \pm 0.85$, $+3.20\sigma$) and $K_{N_f=4} = 14.6$ ($\ln K_{N_f=4} = 2.68 \pm 0.85$, $+3.15\sigma$), plus an independent pure-4-flavor check integrating `baT.eps` directly from $500\text{ MeV}$ ($K_{\rm sm}^{\rm pure\text{-}4} = 13.4$, $+3.04\sigma$).

---

## Request 3: Limit Below-$T_\chi$ Conclusion on $\theta$-Dependence to What Is Shown

> *Reviewer request:* "3. Please limit the below-T_chi conclusion on the theta dependence to what is shown, or add evidence up to T_chi: your chiral perturbation theory calculation stops at 140 MeV while T_chi is 157.5 MeV, and the lattice b2 values below the crossover that you use are too uncertain to exclude -1/12."

### Resolution
1. **Separated the below-$T_\chi$ answer cleanly into what IS shown vs. what remains empirically open:**
   - **Semiclassical DIGA susceptibility ($\chi_{\rm top}(T)$ slope & normalization):** Confirmed ruled out everywhere up to and across $T_\chi = 157.5 \pm 1.5\text{ MeV}$, backed directly across the $140\text{--}170\text{ MeV}$ gap by WB16 continuum local slope $b_{\rm eff}[140, 170\text{ MeV}] = 5.10 \pm 1.22$ (vs $b_{\rm DIGA} \approx 8.2$) and WB16 continuum $2+1+1 \to 3+1$ chord $p_{\rm eff}(150\text{ MeV}) = 1.187(69)$ and $p_{\rm eff}(160\text{ MeV}) = 1.183(109)$ (vs $2$), in addition to Landau-pole breakdown of perturbative DIGA below $T_\chi$.
   - **Ideal-gas $\theta$-dependence ($f(\theta) \propto 1-\cos\theta$, $b_2 = -1/12$):**
     - **Explicitly restricted the ChPT exclusion to $0 \le T \le 140\text{ MeV}$ ($T \le 0.89\,T_\chi$)** (old: claimed *"anywhere below $T_\chi$"*), adding full finite-$T$ Monte Carlo LEC error propagation at every temperature $T = 0, 80, 100, 120, 140\text{ MeV}$ ($b_2^{\rm full}(140\text{ MeV}) = -0.0263 \pm 0.0013$, $+45.2\sigma$ from $-1/12$) and quantifying the thermal expansion parameter $\delta_{\rm th}(140\text{ MeV}) = 0.124 \to \delta_{\rm th}(157.5\text{ MeV}) = 0.172$ along with heavy-resonance breakdown (`1511.02867`, `1907.11734`, `2604.28035`).
     - **Explicitly audited and quantified all existing physical-mass lattice $b_2$ measurements below $T_\chi$:** Only two points exist in `1512.06746` Table 2 ($T = 116.3\text{ MeV}$: $-0.110 \pm 0.120$, $-0.22\sigma$; $T = 149.7\text{ MeV}$: $-0.230 \pm 0.330$, $-0.44\sigma$; combined $-0.1240 \pm 0.1128$, $-0.36\sigma$ vs $-1/12$ and $-0.88\sigma$ vs ChPT), while `2502.15407` reports zero $b_2$ values below $173\text{ MeV}$, and even $171.1\text{--}174.4\text{ MeV}$ gives $-0.0798 \pm 0.0392$ ($+0.09\sigma$).
     - Explicitly concluded that while continuity between $T \le 140\text{ MeV}$ (ChPT) and $199.4\text{--}215.6\text{ MeV}$ (finite-$a$ lattice $+4.06\sigma$) makes an isolated ideal-gas window in $(140, 157.5]\text{ MeV}$ physically unlikely, **direct non-perturbative exclusion of $b_2 = -1/12$ across $140\text{ MeV} < T \le T_\chi$ remains an open empirical gap**.

---

## Additional Verification Improvements Found During Literature Audit

- **Updated `2208.08921v2` Table 2 entries in `verify.py`:** Opening the published JHEP v2 source (`arXiv:2208.08921v2`, JHEP **10** (2022) 197, Table 2) revealed that `previous/verify.py` used earlier/v1 numbers (`40(8), 26(5)` for SP and `45(11), 27(7), 17(6), 11(5)` for gluonic) instead of the published Table 2 values (`41(8), 26.5(5.5)` for SP and `38(8), 32(10), 20(7), 14(5)` for gluonic). Both `verify.py` and `SOLUTION.md` are now updated to the exact JHEP v2 Table 2 values (updating Pisa 300–570 MeV slopes from `11.85(1.68)`/`9.15(1.94)` to `11.97(1.67)`/`10.33(2.12)`).
- **Cleaned citation list and terminology:** Removed three unopened background citations (`2105.09842`, `2411.10217`, `2503.22243`), added the opened finite-$T$ $U(3)$ ChPT/HRG reference (`1907.11734`), corrected author lists from the downloaded LaTeX sources (`2603.04116` and `2611.09150`), and removed overstated qualifiers ("exact" for approximate perturbative/EFT formulas, "first-principles", "definitive").
