# Revision Summary for PC-006032 (Issue #11821, `revision-1`)

This document details how each of the three reviewer requests on Physics Commons issue `#11821` has been addressed in the revised `SOLUTION.md` and `verify.py`.

**Recommended revised issue title (removing the seifertite melting maximum per Point 2):**
> `[PC-6032] Solution: Post-seifertite SiO2 phase boundaries to 5 TPa: re-analysis of MLP melting data, curved anharmonic seifertite–pyrite boundary, and conditional post-pyrite topology`

---

## Point 1: Withdraw the `-0.12 MPa/K` / "factor of 50" Simon–Glatzel contradiction claim

- **Reviewer request:** Withdraw or correct the statement that Park et al.'s Simon curves imply `-0.12 MPa/K` and contradict their `-6.1 MPa/K` by a factor of 50, noting that `-0.12 MPa/K` comes from our quadratic refit of $\Delta V_m(P)$ ($0.0014\,\text{\AA}^3/\text{atom}$ below Table I at $200\text{ GPa}$, less than our assumed $0.002$ uncertainty), whereas the same Simon curves give $\sim -2.1\text{ MPa/K}$ with linear Table I interpolation, $\sim -3.6\text{ MPa/K}$ with a cubic volume fit, and $\sim -1.9\text{ MPa/K}$ from Table I's own entropies at $200\text{ GPa}$.
- **Changes made in `SOLUTION.md` and `verify.py`:**
  - **Withdrew** the "internal thermodynamic self-contradiction" / "factor of 50" claim everywhere (`Result`, `Derivation` Sec. 1.1, `Verification`, `Comparison with known results`, and `verify.py` Sec. 1.1).
  - **Added explicit volume-interpolation audit (`verify.py` Sec. 1.1 & `SOLUTION.md` Sec. 1.1 table)** showing side-by-side results for Park et al.'s published SCAN (and PBEsol) Simon curves:
    - **Old claim (SCAN):** Published Simon implies `-0.12 MPa/K` ($\Delta S_{S\to P} = +0.033\text{ J mol}^{-1}\text{ K}^{-1}$), contradicting `-6.1 MPa/K` by $>50\times$.
    - **New audited values (SCAN, $P_{\text{tp,sim}} = 199.57\text{ GPa}$):**
      - Table I own entropies at $200\text{ GPa}$ ($37.4 - 36.9 = +0.5\text{ J mol}^{-1}\text{ K}^{-1}$): **$-1.90\text{ MPa/K}$** (linearly interpolated Table I entropies to $199.57\text{ GPa}$: **$-2.33\text{ MPa/K}$**).
      - Published Simon + linear interpolation of Table I $\Delta V_m$: **$-2.12\text{ MPa/K}$** (CubicSpline: $-2.06$, PCHIP: $-2.05\text{ MPa/K}$).
      - Published Simon + cubic polynomial fit to Table I $\Delta V_m$: **$-3.61\text{ MPa/K}$**.
      - Published Simon + quadratic polynomial fit to Table I $\Delta V_m$: **$-0.12\text{ MPa/K}$** — explicitly diagnosed as an artifact of the quadratic fit sitting **$-0.00145\,\text{\AA}^3/\text{atom}$** below Table I (`0.1080`) at $200\text{ GPa}$ (smaller than the assumed $\sigma_{\Delta V} = 0.002\,\text{\AA}^3/\text{atom}$ uncertainty, which alone introduces a **$\pm 2.83\text{ MPa/K}$** noise floor on the Simon-implied slope!).
    - **New audited values (PBEsol, $P_{\text{tp,sim}} = 164.30\text{ GPa}$):**
      - Old value (quadratic $\Delta V_m$): $-7.23\text{ MPa/K}$.
      - New audited range: **$-10.14\text{ MPa/K}$** (Table I entropies lin-interp), **$-10.45\text{ MPa/K}$** (cubic $\Delta V_m$), **$-10.76$/$-10.85\text{ MPa/K}$** (CubicSpline/PCHIP), **$-11.31\text{ MPa/K}$** (linear Table I $\Delta V_m$), noise floor $\pm 2.66\text{ MPa/K}$.
  - **Reframed the genuine discrepancy accurately:** Park et al.'s published Simon fits still exhibit statistical lack of fit on seifertite ($\chi^2 = 21.15$, $p = 0.0003$ SCAN; $\chi^2 = 19.42$, $p = 0.0006$ PBEsol), and with Table I volumes/entropies their SCAN Simon curves imply **$-1.9\text{ to }-3.6\text{ MPa/K}$**—a modest **$\sim 1.7\text{–}3.2\times$** offset from their quoted $-6.1\text{ MPa/K}$ (within $\sim 1\text{–}1.5\sigma$ of the $\pm 2.83\text{ MPa/K}$ volume-noise floor), whereas their PBEsol Simon curves imply $-10.1\text{ to }-11.3\text{ MPa/K}$ ($\sim 2\times$ steeper than $-5.5\text{ MPa/K}$).

---

## Point 2: Demote seifertite melting maximum, report full fit-form slope spread, and drop "unconditional" on FD bound

- **Reviewer request:** (a) Remove the seifertite melting maximum from the title and headline claims, or label it a model-dependent extrapolation (lying beyond the last $220\text{ GPa}$ SCAN datum in the metastable region, and absent in `CC-lin-dS`); (b) give the triple-point slope with its spread across fit forms (`Kechin` and degree 2–4 polynomials give $\sim -14$ to $-22\text{ MPa/K}$ with quadratic $\Delta V_m$), not only `-11.95 +/- 2.77`; and (c) drop the word "unconditional" for the finite-difference bound, which holds only for that one $\pm 20\text{ GPa}$ estimator.
- **Changes made in `SOLUTION.md` and `verify.py`:**
  - **(a) Seifertite melting maximum removed from title and headline claims & explicitly proven model-dependent (`verify.py` Sec. 1.2; `SOLUTION.md` Result, Sec. 1.2, Sec. 3.1, Comparison):**
    - Removed from recommended title, headline Result bullets, Comparison table, and Section 3.1 metastable melting ceiling argument (Section 3.1 now relies solely on the EOS-integrated isothermal ceiling $T_{m,\text{seif}} \le 7535\text{ K}$ without invoking any melting maximum).
    - Explicitly showed mathematically (`verify.py` Sec. 1.2) that **`CC-lin-dS` (with quadratic $\Delta V_m$) has NO melting maximum at any pressure** (negative discriminant; positive minimum $+0.0555\,\text{\AA}^3/\text{atom}$ at $269.4\text{ GPa}$ SCAN and $+0.0375\,\text{\AA}^3/\text{atom}$ at $240.6\text{ GPa}$ PBEsol), that exponential $\Delta V_m$ ($\text{RMSE} = 0.00254\,\text{\AA}^3/\text{atom}$) has no zero crossing, and that degree-4 polynomial (SCAN) and degree-3 polynomial (PBEsol) have no maximum above the last datum—whereas Kechin ($258.7\text{ GPa}, 7368\text{ K}$), poly-2 ($257.7\text{ GPa}$), poly-3 ($256.3\text{ GPa}$), cubic $\Delta V_m$ ($268.7\text{ GPa}$), and linear-tail $\Delta V_m$ ($271.0\text{ GPa}$) extrapolate a metastable rollover beyond $220\text{ GPa}$.
  - **(b) Full fit-form and volume-model spread reported prominently (`verify.py` Sec. 1.3, 1.5, 1.6; `SOLUTION.md` Result, Sec. 1.2, Sec. 1.3, Verification, Comparison):**
    - **Old headline:** SCAN `-11.95 +/- 2.77 MPa/K` (plus Kechin `-14.63`); PBEsol `-13.59 +/- 2.38 MPa/K` (plus Kechin `-12.90`).
    - **New full spread across well-fitting models (`CC-lin-dS`, `Kechin`, `Poly deg-2/3/4`) and volume interpolants:**
      - **SCAN (quad $\Delta V_m$):** **$-11.9\text{ to }-22.3\text{ MPa/K}$** (`CC-lin-dS`: $-11.92$, MC $-11.95\pm 2.77$, Seif RMSE $4.93\text{ K}$; `Poly deg-3`: $-14.22$, MC $-14.32\pm 3.66$, RMSE $3.75\text{ K}$; `Kechin`: $-14.63$, RMSE $3.71\text{ K}$; `Poly deg-2`: $-17.47$, MC $-17.56\pm 3.26$, RMSE $3.75\text{ K}$; `Poly deg-4`: $-22.32$, MC $-22.52\pm 5.35$, RMSE $3.21\text{ K}$).
      - **SCAN (linear / cubic Table I $\Delta V_m$):** **$-14.1\text{ to }-26.7\text{ MPa/K}$** (`CC-lin-dS` with cubic $\Delta V_m$: $-13.92\text{ MPa/K}$).
      - **PBEsol (quad $\Delta V_m$):** **$-8.8\text{ to }-13.5\text{ MPa/K}$** (`Poly deg-2`: $-8.75$, `Poly deg-4`: $-9.18$, `Kechin`: $-12.90$, `Poly deg-3`: $-13.30$, `CC-lin-dS`: $-13.54$, MC $-13.59\pm 2.38$).
      - **PBEsol (linear / cubic Table I $\Delta V_m$):** **$-12.4\text{ to }-18.1\text{ MPa/K}$** (`CC-lin-dS` with cubic $\Delta V_m$: $-15.42\text{ MPa/K}$).
    - Also propagated the curved Gibbs EOS (`Sec. 1.3`) across the entire fit-form spread, showing $\mathcal{R} = 2.07\text{–}3.87$, $\delta\varepsilon_{\text{req}} = 8.1\text{–}22.6\times$ RMSE, $n_{\text{eff}} = 1.85\text{–}5.39$, and low-$T$ $P_{\text{eq}}(1500\text{–}2000\text{ K}) = 238.51\text{–}238.75$ / $236.79\text{–}237.33\text{ GPa}$ in SCAN.
  - **(c) Dropped "unconditional" on the finite-difference bound (`verify.py` Sec. 1.4; `SOLUTION.md` Result, Sec. 1.2, Verification):**
    - Removed every occurrence of "unconditional".
    - Explicitly labeled `-12.56 MPa/K` as the worst-case $\pm 5\text{ K}$ temperature-box bound specifically for the **centered $\pm 20\text{ GPa}$ (`[180, 220] GPa`) finite-difference estimator at fixed Table I $\Delta V_m$**, and added both the combined $\pm 5\text{ K}$ + $1\sigma_{\Delta V}$ ($0.002\,\text{\AA}^3/\text{atom}$) worst-case bound (`<= -8.42 MPa/K`) and one-sided $20\text{ GPa}$ FD values (`-19.08` backward, `-29.08 MPa/K` forward).

---

## Point 3: State $R\bar{3}$ liquidus window and cotunnite melting limits as conditional estimates; replace "prove" for pyrite–cotunnite preemption

- **Reviewer request:** State the $R\bar{3}$ liquidus window and the melting limits of the cotunnite region as conditional estimates, and replace "prove" for the pyrite–cotunnite preemption, explicitly noting that none of the melting curves was computed for $R\bar{3}$, that Park et al.'s pyrite fit (computed at $160\text{–}260\text{ GPa}$) is extrapolated up to $\sim 1.1\text{ TPa}$, and that our SCAN-shifted cases leave only $100\text{–}214\text{ K}$ below a QHA triple point near $9800\text{ K}$.
- **Changes made in `SOLUTION.md` and `verify.py`:**
  - **Replaced "prove" / "proves" / "eliminated"** everywhere for pyrite–cotunnite preemption (`Result`, `Derivation` Sec. 2.2, `Verification`, `Comparison with known results`) with conditional wording (*"indicates conditional supersolidus preemption under the combined LDA QHA boundaries and extrapolated melting curves"*).
  - **Explicitly labeled the $R\bar{3}$ liquidus window ($513\text{–}575$ to $550\text{–}717\text{ GPa}$; width $36\text{–}142\text{ GPa}$ LDA/PBE, $12\text{–}24\text{ GPa}$ SCAN-shifted) and cotunnite melting limits ($550\text{–}717\text{ GPa}$ to $1050\text{–}1177\text{ GPa}$) as conditional estimates** across `Result`, `Which open part`, `Derivation` Sec. 2.2, `Verification`, and `Comparison`.
  - **Added explicit calibration-range & extrapolation-factor audit (`verify.py` Sec. 2 & `SOLUTION.md` Sec. 2.2 table):**
    - Explicitly noted that **none** of the 7 melting curves was computed for the $R\bar{3}$ phase.
    - Explicitly flagged extrapolation factors in the table and text: Park et al. SCAN ($160\text{–}260\text{ GPa}$, pyrite only) is carried $1.98\text{–}2.18\times$ to $515\text{–}566\text{ GPa}$ and **$4.28\text{–}4.53\times$ up to $1112\text{–}1177\text{ GPa}$**; Park et al. PBEsol ($140\text{–}240\text{ GPa}$) is carried **$4.56\times$ to $1095\text{ GPa}$**; Geng & Mohn 2024 ($50\text{–}546\text{ GPa}$) is carried $2.04\text{–}2.09\times$ to $1113\text{–}1140\text{ GPa}$; and only Mazevet15/19 (LDA) and González-Cataldo16 (PBE Z-method) directly span $\sim 1.1\text{ TPa}$ (still without $R\bar{3}$).
    - **Quantified the missing-$R\bar{3}$-melting effect via Eq. (2) (`verify.py` Sec. 2):** A plausible $1\text{–}2\%$ Pyr$\to R\bar{3}$ volume drop adds a $+2.53\text{ to }+5.05\text{ K/GPa}$ upward melting-slope kink above Pyr–$R\bar{3}$–L, shifting the conditional $R\bar{3}$–Cot–L intersection downward and narrowing $\Delta P_{R\bar{3}}^{\text{melt}}$ by $18.6\text{–}33.0\text{ GPa}$ (Mazevet19), $8.1\text{–}13.3\text{ GPa}$ (Park SCAN), and $5.8\text{–}9.3\text{ GPa}$ (SCAN-lo).
    - Explicitly emphasized that TP2 ($502.4\text{ GPa}, 9825\text{ K}$) comes from LDA QHA without anharmonicity and that the **$+100\text{ to }+214\text{ K}$** SCAN-shifted margins ($\sim 1\text{–}2\%$ of $T_{\text{TP2}}$) lie well within plausible anharmonic, XC, and melting-extrapolation uncertainties.

---

## Minor Rounding & Consistency Cleanups
- Fixed minor rounding discrepancies between `verify.py` and `SOLUTION.md` in Table-I $\Delta V$-pinned Gibbs EOS sensitivity (SCAN: $A_{\text{anh}} = 1.99\text{ J mol}^{-1}\text{ K}^{-1}$, $P_{\text{eq}}(2000\text{ K}) = 236.69\text{ GPa}$; PBEsol: $n_{\text{eff}} = 3.04$).
- Clarified González-Cataldo et al.'s (2016) $480\text{ GPa}$ $\Delta S \approx k_B\ln 2$ assumption under both per-formula-unit ($R\ln 2 = 5.76\text{ J mol}^{-1}\text{ K}^{-1}$, $6.32\times$ below $\sim 36.4$) and per-atom ($3R\ln 2 = 17.29$, $2.11\times$ below) interpretations.
- Verified zero-warning clean execution (`OMP_NUM_THREADS=1 python3 -W error /workspace/submission/PC-006032/verify.py`, exit code `0`, `33.96 s`).
