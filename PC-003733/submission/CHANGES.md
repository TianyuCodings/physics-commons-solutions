# Changes Made in Revision of PC-003733 (Issue #8846)

This document details how each numbered reviewer request from Issue #8846—plus additional defects identified during independent forensic audit of the previous submission—has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Response to Reviewer Requests (Issue #8846)

### Request 1 — Quote full signed ranges and explicitly state subset restrictions for $\Delta f_{\ell=2}$ and $\Delta f_F$
- **Previous issue**: `## Result` and `## Comparison with known results` cited $+54\text{–}361\,\text{Hz}$ for $\Delta f_{\ell=2}$ and $-198\text{–}-772\,\text{Hz}$ for $\Delta f_F$ at $2.0\text{–}2.15\,M_\odot$ without stating that those intervals spanned only the $\Gamma_{\text{th}} = 1.75$ Protocol A rows for the neutrino-free $s = 2, s = 3$, and shock-heated regimes, omitting rows outside those bounds or of opposite sign.
- **Changes made**:
  - Updated `## Result`, Table 3 and its commentary in `## Derivation`, `## Verification`, and `## Comparison with known results` to quote the **full signed ranges** across all 5 thermal regimes and all $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$ (Protocol A) at $M = 2.00\text{–}2.15\,M_\odot$:
    - **All 5 regimes, Protocol A, $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$**: $\Delta M_{\max}^{\text{mic-hyb}} \in [-0.4009, -0.0132]\,M_\odot$, $\Delta f_{\ell=2} \in [-72, +530]\,\text{Hz}$, $\Delta f_F \in [-946, -30]\,\text{Hz}$.
    - **All 4 neutrino-free regimes ($s = 1, 2, 3$, shock-heated), Protocol A, $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$**: $\Delta M_{\max}^{\text{mic-hyb}} \in [-0.4009, -0.0132]\,M_\odot$, $\Delta f_{\ell=2} \in [-61, +530]\,\text{Hz}$, $\Delta f_F \in [-946, -43]\,\text{Hz}$.
    - **Trapped $s = 2.0, Y_L = 0.30$ (rebuilt cold $Y_L = 0.30$ baseline), Protocol A, $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$**: $\Delta M_{\max}^{\text{mic-hyb}} \in [-0.1064, -0.0207]\,M_\odot$, $\Delta f_{\ell=2} \in [-72, +100]\,\text{Hz}$, $\Delta f_F \in [-229, -30]\,\text{Hz}$.
    - **Protocol B ($s = 2.0$, $\beta$-eq), $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$**: $\Delta M_{\max}^{\text{mic-hyb}} \in [-0.2140, -0.0616]\,M_\odot$, $\Delta f_{\ell=2} \in [-44, +218]\,\text{Hz}$, $\Delta f_F \in [-405, -80]\,\text{Hz}$.
    - **Standard $\Gamma_{\text{th}} = 1.75$ Protocol A benchmark**: explicitly labeled as $\Delta f_{\ell=2} \in [+6, +361]\,\text{Hz}$, $\Delta f_F \in [-772, -69]\,\text{Hz}$ across all 5 regimes, and as $\Delta f_{\ell=2} \in [+54, +361]\,\text{Hz}$, $\Delta f_F \in [-772, -198]\,\text{Hz}$ **when restricted specifically to the three hot neutrino-free regimes ($s = 2.0$, $s = 3.0$, and shock-heated $T_{\max} = 75.9\,\text{MeV}$)**.
  - Expanded Table 3 to display **all three** $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$ rows for every thermal regime ($s = 1.0$, $s = 2.0$ Protocol A & B, $s = 3.0$, trapped $s = 2.0, Y_L = 0.30$, and shock-heated), and added the previously omitted $f_F(2.15)$ and $R_{2.0}$ printouts/columns for Protocol B (`Prot B Gth = 1.75`: $R_{2.0} = 13.53\,\text{km}$, $f_F(2.15) = 2.102\,\text{kHz}$ [$-365\,\text{Hz}$]).
  - Added programmatic signed-range summary printouts and sign assertions to `verify.py` (`[4C]`).

### Request 2 — Shock-heated profile peak temperature ($75.9\,\text{MeV}$ vs. stated $\approx 65\,\text{MeV}$)
- **Previous issue**: `verify.py` summed a $65\,\text{MeV}$ Gaussian centered at $2.5\,n_0$ and a $42\,\text{MeV}$ logistic floor centered at $3.5\,n_0$, peaking at $T_{\max} = 75.91\,\text{MeV}$ near $2.85\,n_0$ (printing `T_max = 75.9 MeV`), while `SOLUTION.md` and `verify.py` labels called it $T_{\text{peak}} \approx 65\,\text{MeV}$.
- **Changes made**:
  - Kept the physically realistic shock-heated profile (whose $75.9\,\text{MeV}$ peak lies squarely in the $50\text{–}100\,\text{MeV}$ merger range), wrote its explicit closed-form equation $T_{\text{shock}}(n_B)$ in `## Derivation` (Sec. 4), computed its continuous peak numerically via `scipy.optimize.minimize_scalar` inside `verify.py` ($T_{\max} = 75.91\,\text{MeV}$ at $n_B = 2.85\,n_0$; discrete `n_core` peak $75.87\,\text{MeV}$ at $2.79\,n_0$), and relabeled the scenario consistently everywhere in `SOLUTION.md` and `verify.py` as **Shock-heated ($T_{\max} = 75.9\,\text{MeV}$ at $2.85\,n_0$)**. All shock-heated stellar observables remain unchanged ($M_{\max} = 2.1700\,M_\odot$, etc.) and now match their temperature label exactly.

### Request 3 — Rebuild the trapped $Y_L = 0.30$ hybrid baseline from a cold ($T = 0, Y_L = 0.30$) table
- **Previous issue**: `verify.py` evaluated `build_hybrid_A(eos_cold, eos_s2_nu, Gth)` against the *neutrino-free* cold $\beta$-equilibrium table, treating cold nuclear symmetry energy, elevated electron Fermi energy, and cold degenerate $\nu_e$ energy ($41.1\%, 33.9\%, 32.5\%$ of $\varepsilon_{\text{micro}} - \varepsilon_{\text{cold},\beta}$ at $n_B = 2.02, 3.05, 4.09\,n_0$) as thermal energy. This inflated hybrid radii ($R_{2.0} = 15.40\,\text{km}$) and produced spurious shifts ($\Delta M_{\max} = -0.1209\,M_\odot$, $\Delta f_F(2.0) = +234\,\text{Hz}$ at $\Gamma_{\text{th}} = 1.75$).
- **Changes made**:
  - Extended `build_barotropic_eos` in `verify.py` so `mode="cold"` with `YL=0.30` solves cold ($T = 0$) trapped equilibrium (`solve_trapped_eq(nb, 0.0, 0.30)`), generating `eos_cold_nu`. Verified its thermodynamic consistency ($\max |s| = 0.00$, max Euler error $1.09 \times 10^{-9}$, $G_{\text{in}} = 1.2293$, $c_{s,\text{pk}}^2 = 0.693$ at $4.09\,n_0$, $|\omega_0^2(n_{c,\max})| = 5.53 \times 10^{-7}\,\text{km}^{-2}$): $M_{\max}(T=0, Y_L=0.30) = 2.2770\,M_\odot$, $M_{B,\max} = 2.6895\,M_\odot$, $R_{2.0} = 12.45\,\text{km}$, $f_F(2.0) = 2.643\,\text{kHz}$, $f_{\ell=2}(2.0) = 2.400\,\text{kHz}$.
  - Rebuilt all three trapped hybrid baselines ($\Gamma_{\text{th}} = 1.50, 1.75, 2.00$) against `eos_cold_nu`, replacing the contaminated old numbers with the clean values below (eliminating the spurious $-0.1209\,M_\odot$ and $+234\,\text{Hz}$ figures and showing that $\Delta f_F < 0$ holds universally across all regimes):

| Trapped $s=2.0, Y_L=0.30$ Hybrid | Old (contaminated $\beta$-eq base) | New (rebuilt cold $Y_L=0.30$ base) |
|---|---|---|
| $\Gamma_{\text{th}} = 1.50$ | $M_{\max}=2.2974$ ($\Delta M=-0.0434$), $R_{2.0}=13.96$, $\Delta f_F=-36/-138\,\text{Hz}$, $\Delta f_{\ell=2}=+55/+63\,\text{Hz}$ | $M_{\max}=2.2747$ ($\Delta M=-0.0207$), $R_{2.0}=12.79$, $\Delta f_F=-229/-218\,\text{Hz}$, $\Delta f_{\ell=2}=-72/-53\,\text{Hz}$ |
| $\Gamma_{\text{th}} = 1.75$ | $M_{\max}=2.3749$ ($\Delta M=-0.1209$), $R_{2.0}=15.40$, $\Delta f_F=+234/+0\,\text{Hz}$, $\Delta f_{\ell=2}=+234/+228\,\text{Hz}$ | $M_{\max}=2.3173$ ($\Delta M=-0.0634$), $R_{2.0}=13.20$, $\Delta f_F=-134/-221\,\text{Hz}$, $\Delta f_{\ell=2}=+6/+24\,\text{Hz}$ |
| $\Gamma_{\text{th}} = 2.00$ | $M_{\max}=2.4545$ ($\Delta M=-0.2005$), $R_{2.0}=17.20$, $\Delta f_F=+522/+224\,\text{Hz}$, $\Delta f_{\ell=2}=+438/+416\,\text{Hz}$ | $M_{\max}=2.3604$ ($\Delta M=-0.1064$), $R_{2.0}=13.62$, $\Delta f_F=-30/-182\,\text{Hz}$, $\Delta f_{\ell=2}=+83/+100\,\text{Hz}$ |

  - Also refined the qualitative description of constant-$\Gamma_{\text{th}}$ $M_{\max}$ behavior: noted that while every $\Gamma_{\text{th}} \in [1.50, 2.00]$ raises $M_{\max}$ in neutrino-free matter, in the stiff cold trapped $Y_L = 0.30$ core ($c_{s,\text{pk}}^2 = 0.693 > \Gamma_{\text{th}} - 1 = 0.50$) the $\Gamma_{\text{th}} = 1.50$ baseline dips slightly by $-0.0023\,M_\odot$ ($2.2770 \to 2.2747\,M_\odot$) while microscopic QHC-T still drops $10\times$ further ($-0.0230\,M_\odot$, to $2.2540\,M_\odot$).

---

## Additional Bugs & Audit Issues Fixed

1. **Saturated BCS $T_c$ bisection bracket at $n_B = 2.0\,n_0$ (`verify.py` `[3B]`, `SOLUTION.md` Result & Verification)**:
   - The previous script hardcoded `(60.0, 75.0)` as the $T_c$ bisection bracket at $2.0\,n_0$, which saturated at its upper bound where $\Delta(75.0\,\text{MeV}) = 17.11\,\text{MeV} > 0$, causing `cvQ_p` to be evaluated *inside* the paired phase and reporting a spurious $T_c = 75.00\,\text{MeV}$ ($T_c/\Delta(0) = 0.538$) and $+15.6\%$ specific-heat jump.
   - Widened the bracket to `(60.0, 85.0)` and added mandatory assertions `Delta(tlo) > 1.0`, `Delta(thi) == 0.0`, `Delta(Tc - 0.1) > 0`, and `Delta(Tc + 0.2) == 0`. Corrected values at $n_B = 2.0\,n_0, Y_e = 0.10$: **$T_c = 75.38\,\text{MeV}$**, **$T_c/\Delta(0) = 0.5409$** (overall span $0.507\text{–}0.541$), and quark specific-heat jump **$+102.2\%$** ($c_{v,Q}(T_c^-) = 16.550$, $c_{v,Q}(T_c^+) = 8.186$).
2. **Global 3D pion-condensation bound (`verify.py` `[2]`, `SOLUTION.md` Derivation & Verification)**:
   - Previously `0.638` was computed only on 6 points at $2\text{–}4\,n_0, Y_e = 0.10$ yet described as holding across the full domain. Now `verify.py` tracks $\max |\mu_{\pi^-}^*|/m_\pi^*$ over all 384 points of the 3D domain ($n_B \in [0.5, 8.0]\,n_0, T \in [0, 100]\,\text{MeV}, Y_e \in [0.05, 0.45]$), yielding **$0.8287 < 1$** (at $8.0\,n_0, 75\,\text{MeV}, Y_e = 0.05$), and `SOLUTION.md` distinguishes the global 3D bound ($0.8287$) from the $2\text{–}4\,n_0, Y_e = 0.10$ slice value ($0.638$).
3. **Strengthened verification assertions**:
   - Added charge-neutral ($Y_e = 0.00$) Bodmer–Witten check ($\min f_Q = 993.94\,\text{MeV} > 930.4\,\text{MeV}$) alongside $Y_e = 0.05$ ($989.96\,\text{MeV}$).
   - Added 40-point global-minimum audit verifying that the `solve_njl_2sc` paired fast-path never returns a metastable branch ($0$ metastable returns).
   - Expanded the trapped $(n_B, T, Y_L)$ Maxwell audit to all three Maxwell relations across 3 diverse points ($\max M_1 = 7.36 \times 10^{-6}$, $\max M_2 = 1.74 \times 10^{-6}$, $\max M_3 = 3.00 \times 10^{-8}$).
   - Replaced the unverified "checked in development" grid-convergence numbers with a live $N_{\text{core}} = 39$ vs. $69$ convergence check inside `verify.py` ($\Delta M_{\max} = 6.46 \times 10^{-6}\,M_\odot$, $\Delta R_{1.4} = 2.13 \times 10^{-4}\,\text{km}$, $\Delta\Lambda_{1.4} = 0.017$, $\Delta f_F(2.0) = 0.34\,\text{Hz}$, $\Delta f_{\ell=2}(2.0) = 0.06\,\text{Hz}$).
   - Added monotonicity and causality assertions across all microscopic and hybrid barotropic tables.
4. **Overclaim scrubbing, formatting, and literature comparison**:
   - Removed `"first principles"`, `"airtight"`, and unproved uses of `"exact"` throughout `SOLUTION.md`; explicitly qualified that linear pulsations use the equilibrium-barotropic sound speed $c_s^2 = dP/d\varepsilon$ rather than frozen-composition $\Gamma_1$ on non-barotropic and $\beta$-equilibrated backgrounds.
   - Removed all local `/workspace/` paths from `SOLUTION.md`.
   - Updated `## Sources` and `## Comparison with known results` with fully verified citations (including titles, journal references, DOIs, and arXiv URLs for `1707.04966`, `2203.04528`, `1903.08963`, `2111.11919`, `1006.3315`, `1504.03982`, `1507.07874`, `2104.07226`, `2304.01971`), verified literature benchmarks only, and transparent access notes.
