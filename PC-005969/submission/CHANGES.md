# Revision Summary for PC-005969 (PC-5969, Issue #11819)

This document details every change made in `SOLUTION.md` and `verify.py` in response to the three reviewer requests on Issue `#11819`, together with two code-level bug fixes discovered during the re-derivation and full old-vs-new numerical comparisons.

---

## Response to Reviewer Request 1: Unknown Optical Splitting $\Delta_{\mathrm{opt}}$

> **Reviewer Request 1:** *Justify the optical splitting $\Delta_{\mathrm{opt}} = 1.45\text{ GHz}$, or present the results explicitly as a function of this unknown, including in the headline claims: under the equal ground- and excited-state zero-field splitting assumption of your rate-matrix source (`arXiv:2408.10348`) it is zero, and your own code then gives at most about $0.23$ (Barrett–Kok) and $0.10$ (single-click) Bell fidelity for DefJ19 ($Q = 3\times 10^5$, no phonon dephasing, $100\text{ MHz}$ spectral diffusion, $F_P$ from $1$ to $60$), so the reported entanglement windows disappear.*

### Actions Taken
1. **Direct audit of `arXiv:2408.10348` (Gilardoni *et al.* [6]):** Confirmed in the main text and SI Sec. VIII (`Fig4_SM_ESComparison.pdf`) that no excited-state ODMR is observed, so Gilardoni *et al.* assume $D_{\mathrm{ES}} = D_{\mathrm{GS}}, E_{\mathrm{ES}} = E_{\mathrm{GS}}$ in their main analysis ($\implies \Delta_{\mathrm{opt}} = 0$), while also comparing $D_{\mathrm{ES}} = 0.5\,D_{\mathrm{GS}}$ ($\Delta_{\mathrm{opt}} \approx 0.955\text{ GHz}$) and $D_{\mathrm{ES}} = 0$ ($\Delta_{\mathrm{opt}} \approx 1.91\text{ GHz}$) in SI Sec. VIII. Added explicit discussion in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 5.2) noting that $\Delta_{\mathrm{opt}}$ is **unmeasured** for this defect family, that static $B$/$E$ fields cannot induce an optical splitting if $H_{\mathrm{ES}} = H_{\mathrm{GS}}$ identically for spin-conserving orbital-singlet transitions, and that $1.45\text{ GHz}$ is solely an illustrative benchmark analogous to diamond $\mathrm{NV}^-$ / $4\text{ K}$ $V_B^-$.
2. **Headline and full-sweep presentation as an explicit function of $\Delta_{\mathrm{opt}}\in[0,3.0]\text{ GHz}$:**
   - Moved the $\Delta_{\mathrm{opt}} = 0$ collapse and the parametric $\Delta_{\mathrm{opt}}$ scaling directly into `## Result` (Result 5, first bullet), `## Derivation` Sec. 5.2 (Table 1) and Sec. 5.4 (Table 3), and `## Comparison with known results`.
   - Added `verify.py` **Module 5B** sweeping $\Delta_{\mathrm{opt}} \in \{0.000, 0.150, 0.250, 0.500, 0.750, 0.955, 1.450, 1.910, 3.000\}\text{ GHz}$ for **both** narrowband $Q=3\times 10^5$ and measured record $Q=5{,}000$, and computing all 8 exact critical minimum optical splitting thresholds $\Delta_{\mathrm{opt}}^{\min}$ via `brentq`.
   - Added $\Delta_{\mathrm{opt}}\in\{0, 0.955, 1.45, 1.91\}\text{ GHz}$ across all six Gilardoni defects in `verify.py` **Module 5D** and `SOLUTION.md` Table 3.
3. **Exact reproduction of the reviewer's $\Delta_{\mathrm{opt}} = 0$ check:** Verified both the prior script's `legacy_factor=0.5` code (yielding $F_{\mathrm{BK}}^{\max} = 0.2339$ and $F_{\mathrm{SC}}^{\max} = 0.0978$) and the bug-fixed exact `0.25` formula (yielding $F_{\mathrm{BK}}^{\max} = 0.2313$ and $F_{\mathrm{SC}}^{\max} = 0.1167$ at $\alpha=0.10$, and $\le 0.2414$ at $F_P=10$ across all $\alpha\in[0.05,0.50]$), confirming complete closure of all entanglement windows at $\Delta_{\mathrm{opt}} = 0$ across all six defects ($F_{\mathrm{BK}}\in[0.192, 0.230]$, $F_{\mathrm{SC}}\in[0.098, 0.162]$).

### Old vs. New Numbers (Request 1)

| Quantity (DefJ19, $\Gamma^*=0$, $\sigma'_{\mathrm{SD}}=100\text{ MHz}$, $F_P\in[1,60]$) | Issue #11819 (Old) | Revised Submission (New) |
|---|---|---|
| Treatment of $\Delta_{\mathrm{opt}}$ | Fixed benchmark $1.45\text{ GHz}$ (and $3.0\text{ GHz}$); $\Delta_{\mathrm{opt}}=0$ not evaluated | Explicit function of $\Delta_{\mathrm{opt}}\in[0,3.0]\text{ GHz}$ in `## Result`, Tables 1 & 3, and Module 5B/5D |
| $\Delta_{\mathrm{opt}}=0$ ($Q=3\times 10^5$, BK / SC at $\alpha=0.10$) | Not reported (code gave `0.2339` / `0.0978` with legacy `0.5` bug) | **`0.2313` / `0.1167`** (CLOSED; legacy `0.5` regression asserted: `0.2339` / `0.0978`; all 6 defects CLOSED) |
| $\Delta_{\mathrm{opt}}^{\min}$ for $F_{\mathrm{BK}}>0.5$ / $F_{\mathrm{SC}}>0.5$ / $S_{\mathrm{BK}}>2$ ($Q=3\times 10^5$) | Not computed | **`0.160 GHz`** / **`0.234 GHz`** / **`0.407 GHz`** ($S_{\mathrm{SC}}>2$: `1.505 GHz`) |
| $\Delta_{\mathrm{opt}}^{\min}$ for $F_{\mathrm{BK}}>0.5$ / $S_{\mathrm{BK}}>2$ (measured $Q=5{,}000$) | Not computed | **`0.163 GHz`** / **`0.457 GHz`** |
| $\Delta_{\mathrm{opt}}^{\min}$ for $F_{\mathrm{BK}}>0.5$ at White $1\text{ K}$ (`256 MHz`, $Q=3\times 10^5$) | Not computed | **`1.287 GHz`** |
| DefJ19 BK $F_{\max}$ vs. $\Delta_{\mathrm{opt}} \in \{0, 0.50, 0.955, 1.45, 1.91, 3.00\}\text{ GHz}$ ($Q=3\times 10^5$) | Only $1.45\text{ GHz}$ (`0.8118`) and $3.00\text{ GHz}$ (`0.8909`) | **`0.2313, 0.6995, 0.7820, 0.8330, 0.8620, 0.8995`** (and `0.2313, 0.6852, 0.7499, 0.7871, 0.8103, 0.8441` at $Q=5{,}000$) |

---

## Response to Reviewer Request 2: White *et al.* Phonon Law & Feasibility Qualifications

> **Reviewer Request 2:** *Correct the phonon linewidth law and qualify the feasibility claims: White et al. (`arXiv:2105.11687`) give $(36 + 220\,T)\text{ MHz}$ rather than $220\,T$, which closes your $1\text{ K}$ narrowband window (about $0.50$ Barrett–Kok and $0.48$ single-click); all your CHSH-violating cases assume zero phonon dephasing, which is not shown for DefJ19, Def12 or Def15; and the headline narrowband design needs a cavity $Q$ about $60$ times the measured $5{,}000$, while deterministic delivery needs spin coherence of at least about $160\,\mu\text{s}$ against the $1.08\,\mu\text{s}$ (room temperature) you cite.*

### Actions Taken
1. **Corrected White *et al.* [16] (`arXiv:2105.11687`) phonon law:** Verified directly on pp. 3–5 and Fig. 2c of `arXiv:2105.11687` that the measured homogeneous PLE FWHM below $20\text{ K}$ is $\Gamma(T) = (36 + (220\pm 29)\,T)\text{ MHz}$ (where $36\text{ MHz}$ is the lifetime limit of their $\tau_0 = 4.4\pm 0.1\text{ ns}$ emitter). Updated `verify.py` **Module 5C** and `SOLUTION.md` (`## Result`, `## Derivation` Sec. 5.3 Table 2) to evaluate the full $(36 + (220\pm 29)\,T)\text{ MHz}$ law at $5\text{ K}$ (`1136 MHz`), $1\text{ K}$ (`256 MHz` central and `+1\sigma = 285 MHz`), $0.3\text{ K}$ (`102 MHz`), and $T\to 0$ (`36 MHz` floor), while also reporting the lifetime-subtracted `220 MHz` slope for completeness.
2. **Reproduced the reviewer's $1\text{ K}$ closure and explained the exact `0.25` vs. legacy `0.5` difference:**
   - Asserted in Module 5C that under the prior code's `legacy_factor=0.5` bug in $F_P^{(y,\mathrm{eff})}$, White $1\text{ K}$ (`256 MHz`, $Q=3\times 10^5$, $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$) reproduces the reviewer's exact closure: $F_{\mathrm{BK}}^{\max} = 0.4960$ (CLOSED) and $F_{\mathrm{SC}}^{\max} = 0.4834$ (CLOSED).
   - Under the corrected exact `0.25` bad-emitter formula (see Bug Fixes below), demonstrated $Q=5{,}000$ remains **strictly closed** at $1\text{ K}$ ($0.4887$ BK / $0.4665$ SC), narrowband $Q=3\times 10^5$ remains **strictly closed** for all $\Delta_{\mathrm{opt}}\le 1.287\text{ GHz}$ (e.g., $0.4847 / 0.4558$ at $\Delta_{\mathrm{opt}}=0.955\text{ GHz}$), sits marginally near $0.5$ without CHSH violation at $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$ ($0.5141$ BK with $S_{\max}=1.950<2$; $0.5099$ SC), and closes SC ($0.4962<0.5$) at $+1\sigma = 285\text{ MHz}$.
3. **Computed exact maximum tolerable pure phonon dephasing $\Delta\nu_{\mathrm{PD}}^{\max}$:** Module 5C determines all 8 exact cutoffs via `brentq`, proving in particular that **CHSH violation ($S_{\mathrm{BK}}>2$) requires $\Delta\nu_{\mathrm{PD}} < 66.7\text{ MHz}$** ($<50.5\text{ MHz}$ with Stern's $228\text{ ns}$ Hahn echo; $<31.4\text{ MHz}$ at $\Delta_{\mathrm{opt}}=0.955\text{ GHz}$) at $Q=3\times 10^5$, and **$<34.3\text{ MHz}$ at measured $Q=5{,}000$**—below White *et al.*'s $36\text{ MHz}$ zero-$T$ intercept (meaning CHSH stays closed even as $T\to 0$ at $Q=5{,}000$ under literal $36+220\,T$).
4. **Explicitly qualified every CHSH and deterministic-delivery feasibility claim** in `## Result`, `## Which open part`, `## Derivation` (Tables 1–3), `## Verification`, and `## Comparison with known results` with all four hardware/material gaps:
   - *(i)* Unmeasured $\Delta_{\mathrm{opt}}\gtrsim 0.41\text{--}1.45\text{ GHz}$.
   - *(ii)* Unshown suppressed phonon pure dephasing ($\Gamma^*=0$, or at least $\Delta\nu_{\mathrm{PD}}<34\text{--}67\text{ MHz}$) — explicitly tagged `*(unshown)*` in Tables 2–3 and Result 5.
   - *(iii)* Cavity quality factor $Q=3\times 10^5$ is **$60.0\times$ higher than the highest measured monolithic hBN cavity $Q=5{,}000$** ($120\times$ above coupled $Q=2{,}500$ [19]); added complete measured-$Q=5{,}000$ columns/rows across Tables 1, 2, and 3.
   - *(iv)* Deterministic delivery ($\eta_{\mathrm{ext}}=0.40$, $\Gamma^*=0$, $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$) requires cryogenic $T_{2,\mathrm{req}}\ge 120.3\,\mu\text{s}$ (Def12 SC at $\alpha=0.20$; $141.7\,\mu\text{s}$ Def12 BK, $235.5\,\mu\text{s}$ Def15 BK, $420.9\,\mu\text{s}$ DefJ19 BK at $Q=3\times 10^5$; rising to $249.4\text{--}726.9\,\mu\text{s}$ at measured $Q=5{,}000$), which is **$111\text{--}390\times$ ($231\text{--}673\times$ at $Q=5{,}000$) longer than Stern *et al.*'s [5] cited room-temperature $T_{\mathrm{DD}}=1.08(4)\,\mu\text{s}$** (cryogenic $T_2$ remains unmeasured).

### Old vs. New Numbers (Request 2)

| Quantity (DefJ19 unless noted, $\sigma'_{\mathrm{SD}}=100\text{ MHz}$, $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$) | Issue #11819 (Old, `0.5` bug, $220\,T$) | Revised Submission (New, exact `0.25`, $36+220\,T$) |
|---|---|---|
| White *et al.* phonon law ($T<20\text{ K}$) | $220\,T\text{ MHz}$ (`1100 MHz` @ 5 K, `220 MHz` @ 1 K, `66 MHz` @ 0.3 K) | **`(36 + (220 ± 29) T) MHz`** (`1136 MHz` @ 5 K, `256 ± 29 MHz` @ 1 K, `102 MHz` @ 0.3 K, `36 MHz` @ $T\to 0$) |
| $5\text{ K}$ BB ($Q=2.5\text{k}$ old / $5\text{k}$ new) & NB ($Q=3\times 10^5$) BK $F_{\max}$ | `0.3440` / `0.3934` (CLOSED / CLOSED) | **`0.3817` ($Q=5\text{k}$) / `0.4301` ($Q=3\times 10^5$)** (CLOSED / CLOSED) |
| $1\text{ K}$ NB ($Q=3\times 10^5$) BK / SC $F_{\max}$ | `0.5100` / `0.5018` (using `220 MHz`, `0.5` bug); `0.4960` / `0.4834` (CLOSED, at `256 MHz` w/ legacy `0.5`) | **`0.5141` ($S=1.95<2$) / `0.5099`** at `256 MHz`, **CLOSED (`0.4962`)** for SC at $+1\sigma=285\text{ MHz}$, **CLOSED (`0.4847`/`0.4558`)** at $\Delta_{\mathrm{opt}}=0.955\text{ GHz}$; legacy `0.5` regression `0.4960`/`0.4834` verified |
| $1\text{ K}$ measured $Q=5{,}000$ (`256 MHz`) BK / SC $F_{\max}$ | `0.4830` / `0.4573` (at $Q=2{,}500$, `220 MHz`) | **`0.4887` / `0.4665`** (**STRICTLY CLOSED**) |
| $T\to 0$ White floor (`36 MHz`) BK $F_{\max}$ ($S_{\max}$) at $Q=5{,}000$ / $Q=3\times 10^5$ | Not computed | **`0.6741` ($1.99<2$, CHSH CLOSED)** / **`0.7254` ($2.10$)** |
| Max phonon dephasing $\Delta\nu_{\mathrm{PD}}^{\max}$ for CHSH $S_{\mathrm{BK}}>2$ ($Q=3\times 10^5$ / $Q=5{,}000$) | Not computed | **`66.7 MHz`** (`50.5 MHz` w/ Hahn echo; `31.4 MHz` @ $0.955\text{ GHz}$) / **`34.3 MHz`** ($<36\text{ MHz}$ floor) |
| Cavity $Q$ ratio $Q_{\mathrm{NB}} / Q_{\mathrm{meas,max}}$ | Not explicitly stated as gap ratio | **`60.0x`** ($3\times 10^5 / 5{,}000$; `120x` vs. coupled $2{,}500$) |
| $T_{2,\mathrm{req}}$ at $\Gamma^*=0, \eta_{\mathrm{ext}}=0.40$ (ratio vs. RT $1.08\,\mu\text{s}$): Def12 SC ($\alpha=0.20$) / Def12 BK / Def15 BK / DefJ19 BK | `159.7` / `179.5` / `265.6` / `527.0 us` ($Q=3\times 10^5$, ratios vs. $1.08\,\mu\text{s}$ omitted) | **$Q=3\times 10^5$: `120.3` (`111x`) / `141.7` (`131x`) / `235.5` (`218x`) / `420.9 us` (`390x`)**; **meas. $Q=5{,}000$ BK: `249.4` (`231x`) / `321.7` (`298x`) / `726.9 us` (`673x`)** |

---

## Response to Reviewer Request 3: Narrowed $V_B^-$ Bottleneck Claim

> **Reviewer Request 3:** *Narrow the $V_B^-$ obstruction claim: a cavity emission fraction of at least $0.5$ is not shown to be necessary for heralded entanglement, so your numbers support a severe limit on rate and deterministic delivery under the stated cavity and coherence assumptions, not that this defect cannot support heralded entanglement.*

### Actions Taken
1. **Explicit withdrawal of the $\beta_{\mathrm{cav}}\ge 0.5$ necessity / heralded-entanglement impossibility framing:** Renamed Proposition 2 throughout `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 2, `## Verification`, `## Comparison with known results`) and `verify.py` Module 2 from a "dielectric-cavity obstruction for remote entanglement" to a **"Quantitative Rate and Deterministic-Delivery Bottleneck for Single-$V_B^-$ Centers in Dielectric Cavities at $4\text{ K}$."**
2. **Explicit proof that $\beta_{\mathrm{cav}}\ge 0.5$ is not necessary for probabilistic heralding:** Added explicit analysis and assertions in `verify.py` Module 2 showing that for ideal indistinguishable ZPL photons ($V_{\mathrm{HOM}}=1$, $p_d=10^{-6}$, $\eta_{\mathrm{ext}}=0.40$, $\alpha=0.10$), dark-count-limited probabilistic fidelities exceed $0.5$ even at Fröch *et al.*'s measured $F_P=15$ ($\beta_{\mathrm{cav}}=6.81\times 10^{-5}$): $F_{\mathrm{SC,dc}}\le 0.658$ and $F_{\mathrm{BK,dc}}\le 0.934$.
3. **Complete rate and deterministic-delivery table across cavity and coherence assumptions:** Expanded Proposition 2 and Module 2 to evaluate five cavity points ($F_P=15$ measured coupled, $F_P=190$ ideal $Q=2{,}500$, $F_P=200$ benchmark, $F_P=380$ ideal $Q=5{,}000$, and $F_P=3.80\times 10^4$ lossless FDTD $Q=5\times 10^5$) for both single-click and Barrett–Kok, under both Rizzato *et al.*'s [15] room-temperature CPMG-1000 $T_2=4.204\,\mu\text{s}$ and Clua-Provost *et al.*'s [12] $4\text{ K}$ spin-lattice ceiling $T_1=4.7\text{ ms}$, plus the exact cavity $Q_{\mathrm{be}}$ required for deterministic delivery ($\eta_{\mathrm{link}}\ge 0.8260$).
4. **Added primary $V_B^-$ ZPL citations:** Downloaded and cited Ivády *et al.* [25] (`arXiv:1910.07767`) and Libbi *et al.* [26] (`arXiv:2111.03518`) grounding the symmetry-forbidden phonon-assisted luminescence and weak ZPL ($\mathrm{DW}\lesssim 0.01$).

### Old vs. New Numbers & Framing (Request 3)

| $V_B^-$ Quantity ($4\text{ K}$, $\mathrm{DW}=0.01$, $f_{\mathrm{rep}}=1\text{ MHz}$, $\eta_{\mathrm{ext}}=0.40$, $\alpha=0.10$) | Issue #11819 (Old) | Revised Submission (New) |
|---|---|---|
| Scope of Proposition 2 | Framed as dielectric-cavity obstruction for single-$V_B^-$ remote entanglement via $\beta_{\mathrm{cav}}\ge 0.5$ | **Narrowed explicitly** to a severe **rate and deterministic-delivery bottleneck**; explicitly states $\beta_{\mathrm{cav}}\ge 0.5$ is **not** required for probabilistic heralding |
| Ideal dark-count-limited probabilistic fidelity at measured $F_P=15$ | Not computed | **`F_SC,dc <= 0.658`**, **`F_BK,dc <= 0.934`** ($>0.5$, confirming probabilistic heralding is not ruled out by $\beta_{\mathrm{cav}}\ll 1$) |
| Measured coupled $F_P=15$ ($\beta_{\mathrm{cav}}=6.81\times 10^{-5}$): $r_{\mathrm{SC}}$, $r_{\mathrm{BK}}$, $\eta_{\mathrm{link}}^{\mathrm{SC}}$ (RT $4.204\,\mu\text{s}$ / $4\text{ K}$ $T_1=4.7\text{ ms}$) | Not reported | **`5.45 Hz`**, **`3.71e-4 Hz`**, **`1.15e-5`** (RT) / **`0.0128`** ($4\text{ K}$ $T_1 \ll 0.8260$) |
| Ideal lossless $Q=2{,}500$ ($F_P=190$) & $Q=5{,}000$ ($F_P=380$): $r_{\mathrm{SC}}$, $\eta_{\mathrm{link}}^{\mathrm{SC}}$ (RT / $4\text{ K}$ $T_1$) | Only $F_P=200$: `72.7 Hz`, `1.53e-4` (RT) | **`69.0–138 Hz`**, **`1.45–2.90e-4`** (RT) / **`0.162–0.324 < 0.8260`** ($4\text{ K}$ $T_1$) |
| Cavity $Q_{\mathrm{be}}$ for deterministic delivery ($\eta_{\mathrm{link}}\ge 0.8260$) | Not computed (only $\beta_{\mathrm{cav}}=0.5$: $Q_{\mathrm{be}}=3.92\times 10^6$) | RT $4.204\,\mu\text{s}$, $1\text{ MHz}$: **impossible even at $\beta=1$** (`3.74e6` at $10\text{ MHz}$); $4\text{ K}$ $T_1=4.7\text{ ms}$, $1\text{ MHz}$: **`1.28e4`** (SC, `2.6x` lossless $Q=5{,}000$) / **`2.10e5`** (BK, `41.9x` measured $Q=5{,}000$) |

---

## Additional Code & Modeling Corrections Found During Verification

1. **Fixed factor-of-2 numerator bug in detuned bad-emitter Purcell formula $F_P^{(y,\mathrm{eff})}$:**
   - The previous `verify.py` (line 534) wrote `Fp * (kappa * 0.5 * gamma_sum_y) / (delta_opt**2 + (0.5 * gamma_sum_y)**2)`, which erroneously yielded $F_P^{(y,\mathrm{eff})}(\delta=0) = 2\,F_P^{(z,\mathrm{eff})}$ at zero detuning (a factor-of-2 overestimate of off-resonant Purcell enhancement).
   - The exact bad-emitter formula has numerator `0.25 * kappa * gamma_sum_y`, reducing identically to $F_P / [1 + (\Gamma_{0,y} + 2\Gamma^*)/\kappa]$ at $\delta_{\mathrm{opt}}=0$.
   - Verified directly in `verify.py` **Module 5A** against exact 3-state emitter–cavity Jaynes–Cummings Lindblad master-equation branching across $\delta \in \{0, 2, 5, 9.1\}\text{ ns}^{-1}$ to `2.52e-5`–`8.37e-5` relative error.
   - Because halving $F_P^{(y,\mathrm{eff})}$ slightly reduces off-resonant dark-state scattering at finite $\Delta_{\mathrm{opt}}>0$, all exact $\Delta_{\mathrm{opt}}>0$ fidelities rose modestly (e.g., DefJ19 $\Gamma^*=0$, $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$, $Q=3\times 10^5$: BK `0.8118 -> 0.8330`, SC `0.7393 -> 0.7612`; Def12 $T_{2,\mathrm{req}}^{\mathrm{BK}}$ `179.5 -> 141.7 us`, $T_{2,\mathrm{req}}^{\mathrm{SC}}(\alpha=0.20)$ `159.7 -> 120.3 us`). Both the exact `0.25` numbers and `legacy_factor=0.5` regression checks for Reviewer Requests 1 and 2 are explicitly reported and asserted.
2. **Fixed hardcoded `Fp_x_eff = 0.05` in Module 5A $f_C$ initialization benchmark:**
   - The prior script evaluated $f_C$ microwave-assisted reset at $F_P=20$ using a hardcoded asymptotic `Fp_x_eff = Fp_y_eff = 0.05` (giving `4.51x` speedup on DefJ19), whereas at $Q=3\times 10^5$ ($\Delta\nu_{\mathrm{cav}}=1.67\text{ GHz}$) and $\Delta_{\mathrm{opt}}=1.45\text{ GHz}$ the self-consistent detuned Purcell factor is $F_P^{(x,\mathrm{eff})} = F_P^{(y,\mathrm{eff})} \approx 5.05$.
   - Module 5A and `SOLUTION.md` (Result 5 and Sec. 5.1) now report the self-consistent $f_C$ reset speedup (`1.95x` on DefJ19: `3.50 -> 1.80 us`; `1.67–2.36x` across all 6 defects), while noting that `4.51x` (`2.41–4.72x`) is only the asymptotic $F_P^{(x,\mathrm{eff})}\to 0$ limit.
