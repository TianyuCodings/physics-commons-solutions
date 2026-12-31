# Revision Summary for PC-4625 (Addressing Reviewers' Requests on Issue #14963)

This document lists each numbered reviewer request from Issue `#14963` and records the exact code changes in `verify.py`, analytical/text revisions in `SOLUTION.md`, and old-vs-new numbers.

---

## Request 1: Cold Channel for Heavy Stars (Result items 2–3, Derivation Sec. 3)

**Reviewer's request:**
> "Please address the cold channel for heavy stars (Result items 2-3, Derivation Sec. 3): at B_eff=54, a4=1 your cold rate gives sigma_crit(2.0 Msun, 13.8 Gyr) of about 54, 38, 52 and 46 MeV/fm^2 for SFHo, SFHx, DD2 and GM1, below the lower window edges 62.1, 63.9, 67.3 and 58.3, so a cold star accreting to 2 Msun would not convert. Either justify that the relevant 2 Msun stars are formed directly as hot proto-neutron stars, or restate the windows and the headline answer with this limitation."

**How it was addressed:**
1. **Recomputed both channels explicitly in `verify.py` (Sections 2, 3, and 4):**
   - Added explicit `C20(13.8 Gyr)` alongside `C20(1 yr)` and compared `C20(13.8 Gyr)` directly against the $1.4\,M_\odot$ hot-PNS survival floor $\sigma_{\rm lo}(1.4\,M_\odot)$ across all four nucleonic EOSs (`SFHo`, `SFHx`, `DD2`, `GM1`), all $a_4 \in [0.70, 1.00]$, and $B_{\rm eff} \in \{B_{\min}, B_{\rm mid}, B_{\max}\}$.
   - Confirmed the reviewer's exact numbers at $B_{\rm eff}=54, a_4=1$: $\sigma_{\rm crit}^{\rm cold}(2.00\,M_\odot, 13.8\,\mathrm{Gyr}) = 54.1, 38.0, 52.3, 46.1\,\mathrm{MeV\,fm^{-2}}$ vs $\sigma_{\rm lo}(1.4\,M_\odot) = 62.1, 63.9, 67.3, 58.3\,\mathrm{MeV\,fm^{-2}}$ (deficits of $-8.0, -26.0, -15.1, -12.2\,\mathrm{MeV\,fm^{-2}}$ frozen; even larger under `saddle_min`).
   - Audited the entire nucleonic $(a_4, B_{\rm eff}, \text{EOS})$ scan: **`open_count = 0`**—**not a single tested nucleonic parameter point permits cold accretion from $1.4\,M_\odot$ to $2.00\,M_\odot$ to nucleate $ud$QM within $13.8\,\mathrm{Gyr}$** while allowing $1.4\,M_\odot$ stars to survive hot PNS birth.
   - Computed the mass dependence $\sigma_{\rm crit}^{\rm PNS}(M)$ and $\sigma_{\rm crit}^{\rm cold}(M, 13.8\,\mathrm{Gyr})$ for $M \in [1.40, 2.04]\,M_\odot$ on `SFHo` ($a_4=1.0, 0.85$) and `DD2` ($a_4=1.0$). On `SFHo` ($B=54, a_4=1$), hot-PNS conversion occurs at birth above $M_{\rm birth}^{\rm crit}(\sigma_s)$ (`62.1` at $1.4$, `79.2` at $1.7$, `93.7` at $1.8$, `125.5` at $1.9$, `172.3` at $1.95$, `301.1` at $2.00\,M_\odot$); cold tunneling only overtakes the $1.4\,M_\odot$ PNS floor if a cold star at $a_4=1$ is accreted right up to the hadronic maximum mass ($2.04\,M_\odot$ vs $M_{\max}=2.054\,M_\odot$, giving `89.6 > 62.1`), whereas at $a_4=0.85$ cold $\sigma_{\rm crit}$ stays flat at `23.3` all the way to $2.04\,M_\odot$.
2. **Restated the headline answer, windows, and Derivation Sec. 3 with this limitation:**
   - **Old headline:** *"conditionally yes, with a substantially reshaped parameter window governed by hot PNS thermal activation rather than cold tunneling"*, combining `max(c20, t20, d20)` into a single window without distinguishing formation channels.
   - **New headline & windows:** Explicitly distinguishes **Channel A (Direct hot-PNS formation window: OPEN)**—requiring heavy stars to be born directly as hot PNSs above $M_{\rm birth}^{\rm crit}(\sigma_s)$ (after which the converted $ud$QS may accrete further)—from **Channel B (Cold binary accretion from $1.4\,M_\odot$ to $2.00\,M_\odot$: CLOSED across all tested nucleonic models)**.
   - Added balanced astrophysical discussion citing opened papers: while binary modeling suggests *some* massive pulsars were born massive (PSR J1614$-$2230 at $1.7 \pm 0.15\,M_\odot$, Tauris et al. `1103.4996`; bimodal MSP distribution peaking near $1.4$ and $1.8\,M_\odot$, Antoniadis et al. `1605.01665`; PSR J0348+0432, Antoniadis et al. `1304.6875`), other ultra-massive recycled pulsars accreted significant cold mass (PSR J0740+6620, Fonseca et al. `2104.00880`; black-widow PSR J0952$-$0607, Romani et al. `2207.05124`). Also transparently flagged where $M_B(2.00\,M_\odot)$ slightly exceeds $M_{B,\max}^{\rm PNS}$ (`SFHo` at $t_{T_{\max}}$: $2.349$ vs $2.328$) and verified strictly equilibrium sub-$M_{B,\max}^{\rm PNS}$ masses ($1.95\,M_\odot$).

---

## Request 2: Restrict $\sigma_s$ Exclusion Claims & Correct Comparison with `arXiv:2006.09604` (`HM2`)

**Reviewer's request:**
> "Please restrict the statements that sigma_s <~ 35-60 MeV/fm^2 is incompatible with 1.4 Msun survival and that sigma_s0 ~ 20 is ruled out to the tested EOSs and a4 values (the Section 4 output quoted under Verification has a window [30.5, 67.2] for SFHo at a4=0.75). Please also correct the comparison with arXiv:2006.09604, whose Sec. IV uses a second benchmark, HM2, for which a large lepton fraction allows 1.4 Msun stars to survive even at sigma_s ~ 20."

**How it was addressed:**
1. **Restricted all $\sigma_s$ lower bounds explicitly to tested RMF EOSs, $(a_4, B_{\rm eff})$ values, bare thin-wall treatment, and isentropic PNS profiles:**
   - **Old statements:** *"rules out low $\sigma_s$ ($\lesssim 35\text{--}85\,\mathrm{MeV\,fm^{-2}}$)... ruling out the quark-vacuum estimate $\sigma_{s0} \approx 20\,\mathrm{MeV\,fm^{-2}}$ of Holdom, Ren & Zhang (`1707.06610`) for two-family coexistence"* and *"any model predicting $\sigma_s \lesssim 35\text{--}60\,\mathrm{MeV\,fm^{-2}}$ is incompatible with nucleonic $1.4\,M_\odot$ survival through PNS birth."*
   - **New statements + new computations in `verify.py` (Sections 4 and 7):**
     - Scanned $B_{\rm eff} \in [B_{\min}, B_{\max}]$ across all four nucleonic RMF EOSs and $a_4 \in [0.70, 1.00]$:
       - At $a_4 = 1.00$: bare frozen-flavor $1.4\,M_\odot$ PNS floor spans $54.0\text{--}74.3\,\mathrm{MeV\,fm^{-2}}$ ($74.2\text{--}82.8$ `saddle_min` at $B=54$), excluding $\sigma_s \approx 20\,\mathrm{MeV\,fm^{-2}}$ **for these tested RMF EOSs at $a_4 = 1.00$** (and at $a_4 = 0.85$, where frozen $\sigma_{\rm lo} \in [33.4, 61.1]\,\mathrm{MeV\,fm^{-2}}$).
       - At $a_4 = 0.75$ on `SFHo`: the open hot-PNS window reaches down to **$30.5\,\mathrm{MeV\,fm^{-2}}$** at $B_{\rm mid}=39.13$ (`[30.5, 67.2]`) and **$23.2\,\mathrm{MeV\,fm^{-2}}$** at $B_{\max}=42.33$ (`[23.2, 59.8]`). Adding finite-$T$ MRE curvature tension ($\gamma_{\rm MRE} = 14.03\,\mathrm{MeV\,fm^{-1}}$) at $(a_4=0.75, B_{\rm eff}=42.33)$ lowers the bare surface-tension floor further to **$19.20\,\mathrm{MeV\,fm^{-2}}$** (below $\sigma_{s0} \approx 20\,\mathrm{MeV\,fm^{-2}}$!).
       - Removed all unqualified claims that $\sigma_s \lesssim 35\text{--}60$ or $\sigma_{s0} \approx 20\,\mathrm{MeV\,fm^{-2}}$ are universally ruled out.
2. **Corrected comparison with `arXiv:2006.09604` Sec. IV (`HM1` and `HM2` + large lepton fraction):**
   - **Old statement:** Described `2006.09604` as *"requiring custom stiff EOSs (`HM1`) with $\sigma_s \sim 45\text{--}60\,\mathrm{MeV\,fm^{-2}}$"*, omitting `HM2` and its lepton-fraction result.
   - **New computation in `verify.py` (Section 2) & revised `SOLUTION.md` (Result, Derivation Sec. 2, Comparison):**
     - Reconstructed both `HM1` ($R_{1.4}=13.31\,\mathrm{km}$) and `HM2` ($R_{1.4}=12.51\,\mathrm{km}$, GW170817-compatible) from Fig. 6 of `2006.09604` (with analytic piecewise-linear integration of $\int dP/n(P)$), evaluated both at $f_e=0$ and with a large `Sk15`-like lepton fraction reaching $f_e \to 20\%$ at $P=50\,\mathrm{MeV\,fm^{-3}}$:
       - `HM1(Fig6, fe=0)`: hydro-only WKB `115.6 -> 56.1` ($B=52\text{--}57$); wall+hydro compressible `42.5 -> 35.6`.
       - `HM2(Fig6, fe=0)`: hydro-only WKB `72.5 -> 37.5`; wall+hydro compressible `34.8 -> 27.3`.
       - `HM2(Fig6, fe->0.20)`: hydro-only WKB `59.3 -> 18.7` (confirming `2006.09604` Fig. 7(b) cold survival at $\sigma_s \approx 20\,\mathrm{MeV\,fm^{-2}}$ near $B_{\rm eff} \gtrsim 55.5\text{--}57$); wall+hydro compressible `23.7 -> 14.7 MeV/fm^2` (dropping below $20\,\mathrm{MeV\,fm^{-2}}$ for $B_{\rm eff} \gtrsim 54.1$).
     - Explicitly credited `2006.09604` Sec. IV.B for `HM2` + large lepton fraction and noted that `HM2` is a $T=0$ parameterization without a finite-$T$ microphysical Hamiltonian (so its hot-PNS threshold is uncomputed, while our RMF $t_0(Y_L=0.35)$ vs $t_{\rm delep}(Y_\nu=0)$ comparison confirms qualitatively that large lepton fractions strongly suppress thermal nucleation too).
   - Also corrected a minor factual inaccuracy spotted while re-reading `2308.16783` (Cao & Chen, PRD 2026): their Bayesian analysis compared all-NS, all-$ud$QS, and two-family NS–**SQS** (not NS–$ud$QS), finding Bayes factor $6.1$ for NS–SQS over all-$ud$QS.

---

## Request 3: Redo Hyperonic Test (Result item 4) with $2\,M_\odot$-Supporting Hyperonic EOSs

**Reviewer's request:**
> "Please redo the hyperonic test (Result item 4) with a model that supports 2 Msun, such as SFHoY of arXiv:1711.09427, or withdraw the conclusion that hyperons close the window: SFHoY* has Mmax = 1.75 Msun and the heavy star in verify.py is then 1.73 Msun."

**How it was addressed:**
1. **Replaced `SFHoY*` ($M_{\max}=1.752\,M_\odot$) with four genuine $2\,M_\odot$-supporting hyperonic EOSs in `verify.py` (Sections 1 and 5):**
   - **`SFHoY`** (`1711.09427` Table 1; broken-SU(6) repulsive couplings $R_{\sigma\Lambda}=0.85, R_{\omega\Lambda}=1, R_{\phi\Lambda}=-0.71$; $R_{\sigma\Sigma}=0.58, R_{\omega\Sigma}=1, R_{\phi\Sigma}=-0.71$; $R_{\sigma\Xi}=0.51, R_{\omega\Xi}=0.62, R_{\phi\Xi}=-1.77$): reproduces `1711.09427` Table 3 ($M_{\max}=1.990\,M_\odot$, $n_c=1.18\,\mathrm{fm}^{-3}$, $R_{1.4}=11.92\,\mathrm{km}$), evaluated at $M_{\rm hi}=1.98\,M_\odot$ (and strictly sub-$M_{B,\max}^{\rm PNS}$ $1.90\,M_\odot$).
   - **`SFHo-c`** (`1711.09427` Sec. 3.2; $R_{\omega i}=1$ for all hyperons, calibrated $R_{\sigma\Lambda}=0.870$, $U_\Sigma=+30, U_\Xi=-14\,\mathrm{MeV}$): $M_{\max}=2.034\,M_\odot$ (strictly $> 2.00\,M_\odot$), evaluated at $M_{\rm hi}=2.00\,M_\odot$ (and strictly sub-$M_{B,\max}^{\rm PNS}$ $1.95\,M_\odot$).
   - **`DD2Y`** (`1711.09427` Table 1): $M_{\max}=2.033\,M_\odot$, evaluated at $M_{\rm hi}=2.00\,M_\odot$.
   - **`BHB\Lambda\phi`** (Banik, Hempel & Bandyopadhyay `1404.6173`, `1711.09427` Table 3): $M_{\max}=2.100\,M_\odot$, strictly below $M_{B,\max}^{\rm PNS}$ at both $t_{T_{\max}}$ and $t_{\rm delep}$ for $M_{\rm hi}=2.00\,M_\odot$.
   - Retained `SFHoY*` only as a single diagnostic line in Section 1 of `verify.py` (never used in Section 5).
2. **Withdrew the erroneous claim that hyperons universally close the coexistence window, and replaced it with the true quantitative behavior (old vs new numbers, $\mathrm{MeV\,fm^{-2}}$):**

| Model ($M_{\max}$, $M_{\rm hi}$) | $(a_4, B_{\rm eff})$ | Frozen Hot-PNS Window | `saddle_min` Hot-PNS Window | Cold $M_{\rm hi}$ ($13.8\,\mathrm{Gyr}$) |
| :--- | :---: | :---: | :---: | :---: |
| *Old invalid* `SFHoY*` ($1.752$, $1.73$) | $(1.00, 54.0)$ | `[46.8, 46.8]` (closed) | `[63.9, 63.9]` (closed) | — |
| **New `SFHoY`** ($1.990$, $1.98$) | $(1.00, 54.0)$ | **`[53.1, 239.7]` (+186.6)** | **`[72.5, 225.0]` (+152.6)** | `72.5` (`+19.4` frz near $M_{\max}$) |
| **New `SFHoY`** ($1.990$, $1.98$) | $(0.85, 44.74)$ | **`[37.0, 121.8]` (+84.8)** | **`[52.1, 100.6]` (+48.5)** | `23.3` (closed) |
| **New `SFHoY`** ($1.990$, $1.98$) | $(0.75, 39.13)$ | `[29.6, 29.6]` (closed) | `[41.5, 41.5]` (closed) | `20.5` (closed) |
| **New `SFHo-c`** ($2.034$, $2.00$) | $(1.00, 54.0)$ | **`[54.4, 338.2]` (+283.8)** | **`[74.1, 325.7]` (+251.7)** | `58.8` (`+4.4` frz near $M_{\max}$) |
| **New `SFHo-c`** ($2.034$, $2.00$) | $(0.85, 44.74)$ | **`[36.9, 212.0]` (+175.1)** | **`[52.5, 195.7]` (+143.1)** | `23.3` (closed) |
| **New `SFHo-c`** ($2.034$, $2.00$) | $(0.75, 39.13)$ | **`[29.5, 98.5]` (+69.0)** | **`[41.4, 66.3]` (+24.9)** | `20.5` (closed) |
| **New `SFHo-c`** ($2.034$, $2.00$) | $(0.70, 36.33)$ | `[26.6, 26.5]` (closed) | `[36.8, 36.8]` (closed) | `19.4` (closed) |
| **`DD2Y`** ($2.033$, $2.00$) | $(1.00, 54.0)$ | **`[56.9, 132.3]` (+75.4)** | **`[70.8, 183.6]` (+112.9)** | `33.7` (closed) |
| **`DD2Y`** ($2.033$, $2.00$) | $(0.85, 44.74)$ | `[44.5, 44.6]` (+0.1, closed) | **`[55.9, 92.0]` (+36.1)** | `26.6` (closed) |
| **`DD2Y`** ($2.033$, $2.00$) | $(0.75, 39.13)$ | `[35.7, 35.7]` (closed) | `[46.4, 46.3]` (closed) | `21.7` (closed) |
| **New `BHB\Lambda\phi`** ($2.100$, $2.00$) | $(1.00, 54.0)$ | **`[61.0, 103.3]` (+42.3)** | **`[77.0, 146.3]` (+69.2)** | `33.7` (closed) |
| **New `BHB\Lambda\phi`** ($2.100$, $2.00$) | $(0.85, 44.74)$ | **`[48.1, 53.2]` (+5.1)** | **`[63.3, 96.2]` (+32.9)** | `26.6` (closed) |
| **New `BHB\Lambda\phi`** ($2.100$, $2.00$) | $(0.75, 39.13)$ | `[37.3, 37.3]` (closed) | `[52.3, 53.3]` (+1.1, closed) | `21.7` (closed) |

   - **Updated conclusion:** Hyperons in $2\,M_\odot$-compatible models do **not** close the hot-PNS coexistence window at $a_4=1.00$ (nor on `SFHoY`/`SFHo-c`/`BHB\Lambda\phi` at $a_4=0.85$). Instead, thermal hyperons lower the $1.4\,M_\odot$ survival floor by $6\text{--}10\,\mathrm{MeV\,fm^{-2}}$ via entropy-sharing cooling and strangeness penalty, narrow the window at intermediate $a_4$ (more strongly for higher symmetry energy `DD2Y`/`BHB\Lambda\phi` than for `SFHoY`/`SFHo-c`), and shift the off-center shell-locking closure threshold upward to $a_4 \approx 0.75$ on `SFHoY`, `DD2Y`, and `BHB\Lambda\phi`.
