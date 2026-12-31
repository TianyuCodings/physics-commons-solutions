# Revision Summary for PC-004624 (Issue #14962)

This document lists each reviewer request from issue `#14962`, the exact changes implemented in `verify.py` and `SOLUTION.md`, and a direct comparison of old vs. new quantitative results.

---

## Request 1: Deep sub-barrier survivors in HRZ ($A_{\min}=300$) (e.g. $^{83}\text{Cu}+^{250}\text{Cm}$ at $E_{\rm cm} = B_0 - 150\,\text{MeV}$)

> **Reviewer comment:** *"Please correct result 1 and Section 3 of SOLUTION.md: with your own functions, 83Cu+250Cm (HRZ A_min=300, E_cm = B0 - 150 MeV) ends near A=320 with E/A below the 56Fe value, so not all 649 pocketed pairs fail at that depth. Either state the energy range where none survives, supported by a run of all pairs in verify.py, or report the deep sub-barrier survivors with their transmission factors."*

### Root cause in previous submission (`#14962`)
The previous `verify.py` evaluated $E_{\rm cm} = B_0 - 150\,\text{MeV}$ only for the lowest-$Z_1 Z_2$ / deepest-pocket pair ($^{66}\text{V}+^{250}\text{Cm}$, $A_0=316, B_{\rm cap}=3.66\,\text{MeV}$), where de-excitation still failed ($A_{\rm fin}=307.20, E/A=930.4723\,\text{MeV}$), and over-generalized that result in Result 1 to all 649 pocketed Tier-3 RIB pairs.

### Exact fixes implemented (both exact no-survivor range AND complete deep sub-barrier survivor table)
1. **Vectorized exact de-excitation engine (`simulate_deexcitation_batch`) in `verify.py`**, cross-verified against the original scalar `simulate_deexcitation` to $< 10^{-5}$ nucleons ($< 10^{-7}$ relative) on both `HRZModel` and `XiaUDSModel`.
2. **All 649 pocketed HRZ($A_{\min}=300$) pairs** (and all 30,687 pocketed Tier-3 pairs with $A_0 \ge 280$, verifying zero initially-outside pairs ever enter the window) are now run directly in `verify.py` across a systematic sub-barrier grid $\Delta E = B_0 - E_{\rm cm} \in \{0, 20, 40, 60, 80, 100, 120, 130, 140, 150, 180, 200, 250\}\,\text{MeV}$ and down to $E_{\rm cm} = 0$, with exact scalar `brentq` threshold depths $\Delta E_{\rm thr}$ for the top survivors.
3. **Exact reproduction of the reviewer's observation** directly verified and asserted in `verify.py` (Module 3): $^{83}\text{Cu}+^{250}\text{Cm}$ at $E_{\rm cm} = B_0 - 150\,\text{MeV}$ ($E_{\rm cm}=124.01\,\text{MeV}, E^*_0=705.4\,\text{MeV}$) ends at $A_{\rm fin}=319.92, Z_{\rm fin}=123.26, E/A=930.1729\,\text{MeV} < 930.1752\,\text{MeV}$ (`SURV`). We also identify the even easier pair $^{82}\text{Ni}+^{254}\text{Es}$ ($\Delta E_{\rm thr} = 122.10\,\text{MeV}$).
4. **Exact barrier transmission factors and cross sections** computed for every one of the 59 deep sub-barrier survivors (down to $E_{\rm cm}=0$) via three methods: standard parabolic Hill-Wheeler $T_{\rm HW}^{\rm std}$ (and Wong $\sigma_{\rm cap}^{\rm Wong,std}$), ECC3 effective-curvature $T_{\rm HW}^{\rm ECC3}$ (`2610.24444` Eq. 10), and conservative outer-leg 1D WKB $T_{\rm WKB}^{\rm outer}$ over $[R_{\rm pock}, R_{\rm out}]$ in the full BW91$^*$ + Coulomb potential (plus ECC3 $P_0 W_{\rm deep}$).
5. **Updated Result 1, Sec. 2 table, Sec. 3.1, Verification, and Comparison** in `SOLUTION.md` with both the exact no-survivor energy range and the full deep sub-barrier survivor table.

### Old vs. New Numbers (Request 1)
| Quantity (HRZ $A_{\min}=300$, 649 pocketed Tier-3 RIB pairs) | Previous (`#14962`) | Revised (all 649 pairs in `verify.py`) |
|---|---|---|
| Exact no-survivor energy range (all 649 pairs) | Claimed failed down to $B_0 - 150\,\text{MeV}$ (tested only $^{66}\text{V}+^{250}\text{Cm}$) | **$E_{\rm cm} > B_0 - 122.10\,\text{MeV}$** (0 / 649 survive); **$E_{\rm cm} > B_0 - 147.04\,\text{MeV}$** for $Z_2 \le 98$ |
| Survivors at $E_{\rm cm} = B_0$ | 0 / 649 | **0 / 649** |
| Survivors at $E_{\rm cm} = B_0 - 120\,\text{MeV}$ | Not computed | **0 / 649** |
| Survivors at $E_{\rm cm} = B_0 - 150\,\text{MeV}$ | Claimed 0 / 649 | **2 / 649**: $^{82}\text{Ni}+^{254}\text{Es}$ ($A_{\rm fin}=322.43, E/A=930.1540\,\text{MeV}$) and $^{83}\text{Cu}+^{250}\text{Cm}$ ($A_{\rm fin}=319.92, E/A=930.1729\,\text{MeV}$) |
| Survivors down to $E_{\rm cm} = 0$ | Not computed | **59 / 649** (45 at $B_0-250$, 14 at $B_0-200$, 7 at $B_0-180$) |
| Easiest survivor ($^{82}\text{Ni}+^{254}\text{Es}$, $\Delta E_{\rm thr}=122.10\,\text{MeV}$) transmission | Not computed | $T_{\rm HW}^{\rm std}=10^{-124.7}$, $T_{\rm HW}^{\rm ECC3}=10^{-144.8}$, $T_{\rm WKB}^{\rm outer}=10^{-143.7}$, $\sigma_{\rm cap}^{\rm Wong,std}=10^{-111.5}\,\text{fb}$, $\sigma_{\rm cap}^{\rm WKB}=10^{-132.8}\,\text{fb}$ (plus $P_0 W_{\rm deep}=10^{-23.4}$) |
| Reviewer case ($^{83}\text{Cu}+^{250}\text{Cm}$) at $B_0-150\,\text{MeV}$ ($\Delta E_{\rm thr}=147.04\,\text{MeV}$) | Not computed | $T_{\rm HW}^{\rm std}=10^{-155.3}$, $T_{\rm HW}^{\rm ECC3}=10^{-179.9}$, $T_{\rm WKB}^{\rm outer}=10^{-212.3}$, $\sigma_{\rm cap}^{\rm Wong,std}=10^{-142.0}\,\text{fb}$, $\sigma_{\rm cap}^{\rm WKB}=10^{-201.3}\,\text{fb}$ |
| HRZ ($A_{\min}=320$) pocketed survivors down to $E_{\rm cm}=0$ | 0 at $B_0$ | **0 / 30,687** across all tiers even down to $E_{\rm cm} = 0$ |

---

## Request 2: Scan ALL pocketed pairs across EVERY $(\sigma, \varepsilon_s)$ model in `verify.py`

> **Reviewer comment:** *"In result 1 and Section 3, the statement that high symmetry energy does not rescue pocketed reactions is computed only for 64Ni+250Cm. Please either scan all pocketed pairs in verify.py for each (sigma, eps_s) model, or limit the statement to that reaction."*

### Root cause in previous submission (`#14962`)
In Module 4 of the previous `verify.py`, the 8-model $(\sigma, \varepsilon_s)$ grid calibrated to $A_{\min}=300$ was evaluated for only a single pocketed reaction ($^{64}\text{Ni}+^{250}\text{Cm}$, $A_0=314, Z_0=124$), which failed in all 8 models ($A_{\rm fin}=281.4\text{--}304.7$). That single-pair failure was over-generalized in Result 1 and Section 3 to all pocketed reactions.

### Exact fixes implemented
1. **Exhaustive all-pocketed-pair scan in `verify.py` (Module 4):** Precomputed all **30,687** pocketed pairs ($B_{\rm cap} > 1\,\text{MeV}, A_0 \ge 280$) across Tier 1 (135), Tier 2 (1,781), and Tier 3 (30,687), and ran **all 30,687 pairs** (including pairs initially outside the stability window) at both $E_{\rm cm} = B_0$ and $E_{\rm cm} = 0$ across **all 8 $(\sigma, \varepsilon_s)$ models**, calibrated to **both** $A_{\min} = 300$ and $A_{\min} = 320$.
2. **Correction of the high-symmetry-energy claim (Result 1 & Sec. 3.2):**
   - For **Tier 1 and Tier 2**, zero pocketed reactions survive at $E_{\rm cm} \ge B_0$ in any of the 8 models (at both $A_{\min}=300$ and $320$).
   - For **$A_{\min} = 320$**, zero pocketed reactions survive across **all tiers (Tiers 1–3)** and **all 8 models** even down to $E_{\rm cm} = 0$.
   - For **Tier 3 at $A_{\min} = 300$**, scanning all pairs reveals that raising $\varepsilon_s$ to the nuclear-matched value $35\,\text{MeV}$ ($f_Z(300) \approx 0.392$) at high surface tension ($\sigma = 15.0\text{--}19.35\,\text{MeV}\,\text{fm}^{-2}$) **does rescue de-excitation survival at $E_{\rm cm} = B_0$** for **247** ultra-neutron-rich RIB pairs at $(19.35, 35.0)$ and **44** at $(15.0, 35.0)$ (because neutron-dominated evaporation drifts $f_Z$ upward into the valley $f_Z \approx 0.392$).
3. **Quantified deconfinement suppression of the rescued Tier-3 RIB window (`verify.py` Module 4 & `SOLUTION.md` Sec. 3.2):** Computed exact $\varepsilon_{\rm kin}^{\max}$, $^{238}\text{U}$ hybrid-core stability floors ($\sigma_s > 16.10$ and $12.47\,\text{MeV}\,\text{fm}^{-2}$), and Callan-Coleman $O(4)$ + wall-inertia Lifshitz-Kagan production cross-section upper bounds for the best-margin rescued pair ($^{82}\text{Ni}+^{254}\text{Es}$) in both the hadronic compound-nucleus and direct-shock channels, showing that even on the $^{238}\text{U}$ hybrid-core floor, production remains suppressed by $> 5\text{--}22$ orders of magnitude below $1\,\text{fb}$ (and $> 33\text{--}63$ orders at nominal $\sigma_s = \sigma$).

### Old vs. New Numbers (Request 2)
| $(\sigma, \varepsilon_s)$ Model ($A_{\min}=300$) | Previous (`#14962`, $^{64}\text{Ni}+^{250}\text{Cm}$ only) | Revised All-Pocketed-Pair Scan: `in_win` (T1/T2/T3) | Revised `surv@B0` (T1/T2/T3) | Revised `surv@Ecm=0` (T1/T2/T3) | Revised Sub-Barrier Threshold or Rescued Production Bound |
|---|---|---:|---:|---:|---|
| $(19.35, 17.35)$ | $A_{\rm fin}=304.7$ (FAIL) | 0 / 0 / 967 | **0 / 0 / 0** | 0 / 0 / 152 | T3 sub-barrier only: $\Delta E_{\rm thr}=45.71\,\text{MeV}$ ($^{82}\text{Ni}+^{254}\text{Es}$, $T_{\rm WKB}^{\rm outer}=10^{-36.2}$) |
| $(19.35, 35.00)$ | $A_{\rm fin}=296.2$ (FAIL) | 14 / 342 / 7,351 | **0 / 0 / 247** | 0 / 18 / 2,010 | T2 sub-barrier: $\Delta E_{\rm thr}=184.02\,\text{MeV}$ ($T_{\rm WKB}^{\rm outer}=10^{-288.5}$). Rescued T3 ($T_{1/2}\le 1.57\,\text{s}$, $\varepsilon_{\rm kin}^{\max}\le 0.76\,\text{MeV/u}$): $\sigma_{\rm prod} \le 10^{-45.3}\,\text{fb}$ (nom) / $\le 10^{-11.1}\,\text{fb}$ [$O(4)$], $10^{-13.9}\,\text{fb}$ [LK] (on $^{238}\text{U}$ floor $16.10$) |
| $(19.35, 75.00)$ | $A_{\rm fin}=288.1$ (FAIL) | 0 / 0 / 0 | **0 / 0 / 0** | **0 / 0 / 0** | None even at $E_{\rm cm}=0$ |
| $(15.00, 35.00)$ | $A_{\rm fin}=293.9$ (FAIL) | 14 / 337 / 7,242 | **0 / 0 / 44** | 0 / 0 / 1,163 | Rescued T3 ($T_{1/2}\le 0.122\,\text{s}$, $\varepsilon_{\rm kin}^{\max}\le 0.31\,\text{MeV/u}$): $\sigma_{\rm prod} \le 10^{-33.0}\,\text{fb}$ (nom) / $\le 10^{-5.4}\,\text{fb}$ [$O(4)$], $10^{-14.7}\,\text{fb}$ [LK] (on $^{238}\text{U}$ floor $12.47$) |
| $(10.00, 35.00)$ | $A_{\rm fin}=290.9$ (FAIL) | 10 / 269 / 6,675 | **0 / 0 / 0** | 0 / 0 / 372 | T3 sub-barrier only: $\Delta E_{\rm thr}=100.51\,\text{MeV}$ ($^{83}\text{Cu}+^{250}\text{Cm}$, $T_{\rm WKB}^{\rm outer}=10^{-102.5}$) |
| $(10.00, 75.00)$ | $A_{\rm fin}=281.4$ (FAIL) | 0 / 0 / 0 | **0 / 0 / 0** | **0 / 0 / 0** | None even at $E_{\rm cm}=0$ |
| $(6.00, 17.35)$ | $A_{\rm fin}=299.5$ (FAIL) | 0 / 0 / 0 | **0 / 0 / 0** | **0 / 0 / 0** | None even at $E_{\rm cm}=0$ |
| $(6.00, 35.00)$ | No window above $A=300$ | No window | — | — | No stable window above $A=300$ ($e(310)=930.1768 > E_{\rm Fe}$) |
| **All 8 models calibrated to $A_{\min}=320$** | Not previously scanned | 0/0/0 to 0/0/589 | **0 / 0 / 0** (all 8) | **0 / 0 / 0** (all 8) | Zero pocketed survivors across all tiers even down to $E_{\rm cm}=0$ |

---

## Verification Status

- `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 python3 -W error /workspace/submission/PC-004624/verify.py` (executed from `/tmp`): **PASS** (exit code `0`, zero warnings, runtime `152.1 s` $< 5\,\text{min}$).
- All numbers in `SOLUTION.md` and `CHANGES.md` cross-audited verbatim against `verify.py` stdout.
