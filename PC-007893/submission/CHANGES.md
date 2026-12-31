# Revision Summary for PC-7893 (Issue #15154)

This revision addresses all three reviewer requests from Issue `#15154` (`revision-1`), plus several primary-source corrections discovered during the audit. All revised numbers are reproduced verbatim by `python3 -W error verify.py`.

---

## Reviewer Request 1 — Non-monotonic proton breakpoint (`Result 1`, `Sec. 1.2`, `Check 1`)

> *Please withdraw or repair the explanation of the non-monotonic proton breakpoint (Result 1 and Section 1.2): your evaluated values 1.355, 0.849, 0.834 decrease monotonically while Table 3 of arXiv:2407.10933 gives 1.34, 0.72, 0.86, and the model in verify.py Check 1 has its minimum at b_g = 1.37. A repair needs a predicted rise between b_g = 0.50 and 0.75 from independently justified temperature and index dependences.*

- **Action taken: WITHDRAWN** the claim of explaining the reported non-monotonic proton rise from `0.72` to `0.86` between $b_g = 0.50$ and $0.75$ in `arXiv:2407.10933` Table 3, and removed the ad-hoc toy model (`T_kM = 0.12 + 0.27/(1+2b_g^2)`, minimum at $b_g = 1.37$) from `SOLUTION.md` and `verify.py` Check 1.
- **Analytical root diagnostic & independently justified tests added:**
  1. Using `2407.10933` Tables 2–3's own moments ($T_{\kappa M} = \frac{2}{3} E_{\kappa M}/n_{\kappa M}$, cross-checked via $\kappa_T = \frac{3}{2}/(1 - T_{\kappa M}/T_\kappa) = 2.91, 4.42, 7.08$ vs. $\delta' - \frac{1}{2} = 2.9, 4.4, 7.2$, and reproducing all six nonthermal number/energy fractions to $\le 0.0048$ / $\le 0.0103$), the kappa–Maxwellian breakpoint identity $W_{\rm bp} = T_{\kappa M}\, x_{\rm bp}(\kappa)$ yields **monotonically rising** electron breakpoints (`0.268 -> 0.356 -> 0.436`) and **monotonically decreasing** proton breakpoints (`1.355 -> 0.849 -> 0.834`, a `-1.7%` drop from $b_g = 0.50$ to $0.75$).
  2. At the proton $b_g = 0.50$ value printed in `2407.10933` Table 3 (`0.72`), the kappa fit defined by Table 2–3's own parameters gives $F_{\kappa,{\rm nt}}(0.72)/F_{\kappa M}(0.72) = 0.600 \ne 1$ (a `-15.2%` internal discrepancy vs. root `0.849`; similarly `Electron b_g = 0.75` gives ratio `1.545` at `0.50` vs. root `0.436`). Thus even the tabulated fit itself does not rise from $b_g = 0.50$ to $0.75$.
  3. Three independently published guide-field proton heating scalings—Zhang, Drake & Swisdak (2019, `1904.12922`, Appendix and Sec. IV.D) $\Delta T_p = \frac{1}{3}(\sqrt{1+b_g^2}-b_g)^2$ (`1.018, 0.771, 0.642`, min at $b_g = 1.51$) and energy partition $\frac{2}{3}(1-u)^2/(1+u)$ (`1.419, 0.825, 0.569`, min at $b_g = 1.41$), and Drake & Swisdak (2014, `1404.7795`, Eq. 1) $\Delta T_p = \frac{1}{3}/(1+b_g^2)$ (`1.441, 1.337, 1.215`, min at $b_g = 2.53$)—paired with Arnold et al.'s (2021, `2011.01147`, Eq. 3) index law $\delta'(b_g) = 1 + 2.2(1+2b_g^2)$ all strictly decrease over $b_g \in [0.25, 0.75]$ (and including the cold Maxwellian core $F_M$ in Check 1 leaves the Table 2–3 proton crossings unchanged at `1.355, 0.849, 0.835`).
- **Old vs. new claims:**
  - *Old:* Claimed $W_{\rm bp} = T_{\kappa M} x_{\rm bp}(\kappa)$ "explains why proton $E_{\rm bp}(b_g)$ is non-monotonic ($1.34 \to 0.72 \to 0.86$)" and checked an ad-hoc toy curve with minimum at $b_g = 1.37$.
  - *New:* Explicitly withdraws the non-monotonic rise explanation; retains only the closed-form kappa–Maxwellian identities, the electron-vs-proton contrast (monotonic rise vs. steep decline and near-plateau), and the quantitative audit exposing the `-15.2%` internal discrepancy at proton $b_g = 0.50$ in `2407.10933` Table 3.

---

## Reviewer Request 2 — Fitted anisotropy factor $\chi$ (`Result 3`, `Sec. 3.2`, `Check 4`, `Check 2`, `Check 6`)

> *In Sections 3.2 and Result 3, please either derive or independently measure the anisotropy factor chi, or state that it is fitted and drop the claim that the law reproduces the 3D PIC/hybrid exponents (chi = 1/3 gives 0.63 against 0.75 to 0.80). The same applies to the flare energies computed with chi = 0.40.*

- **Action taken:** Explicitly classified $\chi_{\rm fit} = 0.40$ as a **fitted/calibrated** effective anisotropy parameter (NOT derived from microphysics alone and NOT independently measured for protons), **dropped** the claim that the merger law reproduces the 3D PIC/hybrid exponents, and reported **both** the unfitted isotropic limit ($\chi = 1/3$, no fitted anisotropy) and the fitted value ($\chi_{\rm fit} = 0.40$) everywhere—in 3D PIC/hybrid comparisons, the PSP HCS benchmark, cascade collisionality $\mathcal{C}_{p,{\rm casc}}$, and all solar-flare merger/acceleration energies.
- **Old vs. new numbers & claims:**
  - **3D PIC & hybrid exponents (also correcting `2210.04113` actual $b_g = 0.1$, previously entered as $0.2$):**
    - *Old:* Claimed the merger law "reproduces the 3D PIC/hybrid time-growth exponent $\gamma = 2\chi\eta_p(0.2) \in [0.63, 0.79]$ ($\chi \in [1/3, 0.42]$; `2105.04521` $0.80$, `2210.04113` $0.75$)."
    - *New:* Unfitted isotropic scattering limit ($\chi = 1/3$) gives $\gamma_{\rm iso} = 0.630$ at $b_g = 0.2$ (`-21.2%` below `2105.04521`'s `0.80`) and $\gamma_{\rm iso} = 0.657$ at $b_g = 0.1$ (`-12.4%` below `2210.04113`'s `0.75`). Matching those exponents requires **fitting** $\chi_{\rm fit} = 0.380\text{--}0.423$ (midpoint $\chi_{\rm fit} = 0.40$, $P_\parallel/P_\perp = 1.33$; contextualized—not claimed as a proton measurement—against Li et al. 2019 `1909.01911` Fig. 9 mid-time high-energy-tail 3D electron anisotropy $1.15\text{--}1.45$ relaxing toward $1.0$).
  - **PSP HCS benchmark (`2410.16539`, updated to Sec. 3's measured $m_p C_{Ah}^2 = 0.56\,\text{keV}$ from $0.50\,\text{keV}$):**
    - *Old:* `140/432 keV` ($\chi = 1/3$ vs. $0.40$).
    - *New:* `157 keV` (unfitted isotropic $\chi = 1/3$) vs. `483 keV` (fitted $\chi_{\rm fit} = 0.40$), compared to `1.23e+07 keV` (2D `ae3ca1`) and observed `~400–527 keV`.
  - **Solar-flare Stage-1 merger ceilings $E_{\rm mrg}$ (`Check 6B`):**
    - *Old:* Quoted only $\chi = 0.40$ values (`9.3–1544.4 MeV`, headline `10–1500 MeV`).
    - *New:* Reports **both** unfitted isotropic $\chi = 1/3$ (`2.6, 7.4, 37.5, 271.7, 542.9, 3.5 MeV`, range `2.6–543 MeV`) and fitted $\chi_{\rm fit} = 0.40$ (`10.4, 28.5, 144.9, 858.4, 1544.4, 9.3 MeV`, range `9.3–1544 MeV`).
  - **Cascade collisionality $\mathcal{C}_{p,{\rm casc}}$ (`Check 2` & `Check 6A`):** Now reports both $\chi = 1/3$ and $\chi_{\rm fit} = 0.40$, showing that in `Dense M` ($50\,\text{G}, 3\times 10^{10}\,\text{cm}^{-3}$), $\mathcal{C}_{p,{\rm casc}}$ shifts from `0.42` (fitted $\chi = 0.40$) to `3.15` (isotropic $\chi = 1/3$).

---

## Reviewer Request 3 — One consistent upper-cutoff prediction (`Result 3`, `Sec. 4.2`, `Check 6`)

> *Please state one consistent upper-cutoff prediction: Section 4.2 defines E_max as a minimum that includes the diffusive cutoff, yet Result 3 quotes merger energies of 10 to 1500 MeV that exceed it in some rows of Check 6 (for example 858 versus 210 MeV for SOL2017-09-10 Xpt).*

- **Action taken:** Unified Result 3, Section 3.2, Section 4.2, Verification, and Check 6 around **one single binding upper-cutoff law**:
  $$E_{\max}(t_{\rm imp};\, q, \eta_T, \chi) = \min\!\Big(E_{\rm acc}(t_{\rm imp}; \chi),\; E_{\rm diff}(q, \eta_T),\; E_{\rm Hillas}^{\rm rec}\Big)$$
  and added explicit `assert` invariants in `verify.py` Check 6 enforcing `E_max == min(...)` and `E_max <= E_diff` on every single flare row.
- **Old vs. new flare upper-cutoff predictions (`Check 6`):**
  - *Old:* Result 3 quoted Stage-1 merger energies `10–1500 MeV` (e.g., `858 MeV` for `SOL2017-09-10 Xpt`), contradicting Section 4.2's minimum definition and Check 6's `E_diff_K = 210.4 MeV`. Check 6 did not print a binding `E_max` or limiting-mechanism column. Also, `Dense compact M` ($t_{\rm imp} = 30\,\text{s} < t_{\rm merger} = 57.5\,\text{s}$) erroneously set $E_{\rm 2stg} = E_{\rm mrg} = 10.4\,\text{MeV}$ despite the cascade not having completed.
  - *New:*
    - **Primary baseline prediction (Kolmogorov $q = 5/3$ reconnection turbulence, sustained $t_{\rm imp}$):** $E_{\rm diff}^{(K)}$ binds below both $E_{\rm acc}(t_{\rm imp}; \chi)$ and $E_{\rm Hillas}^{\rm rec}$ in **all six flare rows** for both $\chi = 1/3$ and $\chi_{\rm fit} = 0.40$, yielding a unique, $\chi$-independent binding cutoff **$E_{\max}^{(K)} = 1.1\text{--}1472\,\text{MeV}$**:
      - `Dense compact M`: **`1.1 MeV`** (`diff_K`; fixed $E_{\rm acc}(30\,\text{s}) = 1.8 / 6.6\,\text{MeV}$ for $\chi = 1/3 / 0.40$)
      - `Standard M/X`: **`3.3 MeV`** (`diff_K`)
      - `Moderate X`: **`16.4 MeV`** (`diff_K`)
      - `SOL2017-09-10 Xpt`: **`210.4 MeV`** (`diff_K`, NOT `858.4 MeV`!)
      - `SOL2017-09-10 HiB`: **`1471.8 MeV`** (`diff_K`, NOT `1544.4 MeV`!)
      - `High-bg M-flare`: **`7.1 MeV`** (`diff_K`)
    - **Single-cascade burst ($t_{\rm imp} = t_{\rm merger}$) under Kolmogorov turbulence:** `1.1–542.9 MeV` ($\chi = 1/3$, merger-limited in `SOL2017-09-10 HiB` at `542.9 MeV` and `High-bg M-flare` at `3.5 MeV`) or `1.1–1471.8 MeV` ($\chi_{\rm fit} = 0.40$).
    - **Strong-scattering Bohm ($q = 1$) ceiling:** Explicitly separated into Table 6(B), where $E_{\rm Bohm} = 2.5\text{--}1886\,\text{GeV}$ no longer binds and $E_{\max}^{(B)} = \min(E_{\rm acc}(t_{\rm imp}; \chi), E_{\rm Hillas}^{\rm rec})$ spans `1.8 MeV – 563 GeV` ($\chi = 1/3$) or `6.6 MeV – 883 GeV` ($\chi_{\rm fit} = 0.40$, `Hillas`-limited in `SOL2017-09-10 HiB`).

---

## Additional Primary-Source Corrections Caught During Audit

1. **Zhang et al. (2024a, `2210.04113`) guide field:** Corrected from $b_g = 0.2$ to the paper's actual multi-species run value $b_g = 0.1$ (`Sec. 1.1`, `Sec. 3.2`, `Check 1`, `Check 4`), updating the `2210.04113` injection shoulders from `1.58 / 0.79` to `1.61 / 0.81 m_p v_Ar^2/nuc` (ratio `0.50`) and $\eta_p(0.1) = 0.9858$.
2. **Emslie et al. (2012, `1209.2654`) Table 1 completeness & heavy-ion factor:** Replaced the 15-event subset (14 complete + 1 lower limit) with **both** all 14 complete detections (`49.4–541.0 keV`, median `215.7 keV`, `13/14 > 50 keV`) and all 18 detected/lower-limit events (`40.8–541.0 keV`, median `189.7 keV`, `16/18 > 50 keV`), and added the proton-only sub-budget ($U_p = U_{\rm ion}/3$, medians `124.6` and `109.5 keV`).
3. **CGS curvature-drift factor $c$ & isotropic synchrotron prefactor:** Restored the missing CGS factor $c$ in $\mathbf{v}_{\rm curv} = \frac{c\, p_\parallel v_\parallel}{q B}\hat{b}\times\boldsymbol{\kappa}$ (`Sec. 4.1`) and corrected the pitch-angle-averaged proton synchrotron rate from $\frac{2}{3}$ to $\frac{4}{9}$ (`nu_syn = 1.30e-13 s^-1` vs. `1.94e-13 s^-1`).
4. **Sources & prior-submission hygiene:** Added Li et al. (2019, `1909.01911`), updated `2410.16539` to full-PDF verification, removed uncited `astro-ph/0306292`, noted Issue `#15154` in `Comparison with known results`, and removed raw local paths.
5. **Diffusive ordering regime, cascade collisionality scope, & UR slope precision:** Replaced the overbroad claim that $\lambda_\parallel/w_f \ll 1$ holds up to $>100\,\text{GeV}$ (`Sec. 4.2`) with the verified Kolmogorov flare cutoff-band ordering ($\lambda_\parallel/w_f = 0.041\text{--}0.070$, $\lambda_\parallel/L \le 0.011$, $\tau_\perp/\tau_\parallel = 1.3\times 10^4\text{--}2.0\times 10^5$ at $E_{\rm diff}^{(K)}$, asserted in `Check 6`); tightened the $B_r \ge 80\,\text{G}$ $\mathcal{C}_{p,{\rm casc}}$ statement in `Sec. 2.1` to include `High-bg M-flare` (`0.24` at $\chi = 1/3$); and evaluated Check 5's ultrarelativistic slope at $10^8\,\text{MeV}$ (`UR=5.40` matching `Sec. 4.1`).
6. **Line-by-line primary-source citations, asymptotics, & prose precision:** Fixed shifted section/figure references in `2404.08807` (`Sec. 2.4` $\to$ `Sec. 3.5`, `Sec. 2 Eq. 3` $\to$ `Sec. 3.2 Eq. 3`, `Sec. 3 Fig. 9` $\to$ `Sec. 4.2 Fig. 9`), `2407.10933` (`Fig. 9` $\to$ `Fig. 7`), `2210.04113` (removed non-existent `Sec. 2`, updated to published PRL title and author order `..., Li, H., Le, A., Phan, T., & Desai, M.`), `2105.04521` (published PRL author order `..., Li, H., & Li, X.`), `2506.19938` (`Space Sci. Rev. 221, 103`), `2508.00119` (`ApJ 995, 159`), and `2101.10010` (`Table 2`). Corrected the large-$\kappa$ asymptotic expansion of $x_{\rm bp}(\kappa)$ to $\sqrt{2\kappa\ln 2} + 1 + \frac{2}{3}\ln 2 + O(\kappa^{-1/2})$ (`Sec. 1.2`), exact finite-$x_e$ local slope in `Warm X/M` (`8.42` vs. rounded `8.48`, `Sec. 2.1`), SOL2017-09-10 $E_{\rm inj}$ range (`250–690 keV`, `Sec. 2.2`), $\delta_p = 3.0\text{--}3.2$ closure floor (`0.1–37.2 keV`, `Result 2`), and $\alpha_p$ range (`6.3e-3–6.7e-2 s^-1`, `Sec. 4.2`). Replaced loose `parameter-free` wording for multi-input evaluations with `fixed 2D / unfitted isotropic limits` ($\chi = 1, 1/3$, no fitted anisotropy).
