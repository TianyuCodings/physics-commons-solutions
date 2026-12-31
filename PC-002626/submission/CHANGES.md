# PC-002626 Revision Summary (`CHANGES.md`, Issue #14875)

This revision thoroughly addresses all three numbered reviewer requests on Physics Commons issue `#14875` (comment `8217680472`) and corrects bibliographic metadata discrepancies identified when re-verifying all opened primary sources. Every updated number is independently reproduced and asserted by `verify.py`.

---

## Response to Reviewer Request 1: Conditional Model Estimates vs. "Rigorous Two-Sided Bounds"

- **Modified claims & framing:** Replaced all descriptions of bulk $C_{\text{He}}^{\text{crit}}$ values as *"rigorous two-sided bounds"*, *"lower bounds"*, or unconditional *"ceilings"* (across the title, `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`) with **conditional model estimates** (and conditional scenario brackets). Explicitly separated:
  - **Proved analytical theorems** within the stated model equations: Theorem 1 (exact Carnahan–Starling real-gas $m_{c,\text{CS}}^*(\sigma, T) < m_{c,\text{id}}^*(\sigma, T)$ and finite-coverage $(1-\omega)$ $N_{b,\text{GB}}$-independent universal GB **areal** ceiling $N_{\text{He,GB}}^{\text{univ}}(\sigma, T)$ for fixed $\gamma_s, \gamma_{\text{GB}}$) and Theorem 2 (exact 1D steady-state BDZ collection-length bracket $k_m^{-1} \le L_{\text{coll}}(w_{\text{BDZ}}, k_0, k_m) \le k_0^{-1}$ for fixed $k_0^2, k_m^2$).
  - **Conditional bulk $C_{\text{He}}^{\text{crit}}$ estimates**, which require unmeasured or state-dependent inputs ($N_{b,\text{GB}}, L_{\text{coll}}, \gamma_s, K_\sigma$) that are not universal physical limits across all heats, temperatures, and doses. Also clarified that the creep-recovered $L_{\text{rec}} = 90.6\text{ nm}$ is an illustrative scenario motivated by Klueh (2004/2005), not a hard lower limit on $k_0^2$.
- **Added explicit $N_{b,\text{GB}} = 10^{12}\text{ m}^{-2}$ lower sensitivity:** Added a dedicated `Low (10^12, K=1.5/1)` column to the main onset table in `SOLUTION.md` and `verify.py`. At $500\,^\circ\text{C}, 150\text{ MPa}$ ($\gamma_s = 1.80\text{ J/m}^2, L_{\text{rec}} = 90.6\text{ nm}$):
  - **Old** ($N_b = 10^{13}\text{ m}^{-2}$ only): `15` appm ($K_\sigma = 1.5$) and `35` appm ($K_\sigma = 1$).
  - **New** (both $10^{13}$ and $10^{12}\text{ m}^{-2}$ reported): `15` / `35` appm at $10^{13}\text{ m}^{-2}$ dropping roughly tenfold ($9.9\times$) to **`1.5` / `3.6` appm** ($1.52$ / $3.58\text{ appm}$) at $N_b = 10^{12}\text{ m}^{-2}$ (and the unfloored nominal $56.4\text{ nm}$ edge drops to `9.0` appm at $1.04\times 10^{12}\text{ m}^{-2}$).
- **Added explicit no-BDZ Theorem 2 limit $L_{\text{coll}} = k_m^{-1} = 11.54\text{ nm}$:** Reported BOTH $w_{\text{BDZ}} = 20\text{ nm}$ ($L_{\text{coll}} = 17.46\text{ nm}$) and the no-BDZ Theorem 2 limit $w_{\text{BDZ}} = 0$ ($L_{\text{coll}} = 11.54\text{ nm}$) for the same $511\,^\circ\text{C}$ STIP-III matrix sink strength ($k_m^2 = 7.511\times 10^{15}\text{ m}^{-2}$) across every row of the main onset table, and noted that even $11.54\text{ nm}$ reflects one $511\,^\circ\text{C}$ state rather than a universal minimum $L_{\text{coll}}$. At $500\,^\circ\text{C}, 150\text{ MPa}$ ($\gamma_s = 2.318\text{ J/m}^2$):
  - **Old** ($w_{\text{BDZ}} = 20\text{ nm}$, $L_{\text{coll}} = 17.5\text{ nm}$ only): `13,215` appm ($\omega \le 0.25$) and `26,113` appm ($\omega < 1$).
  - **New** ($w_{\text{BDZ}} = 20 / 0\text{ nm}$, $L_{\text{coll}} = 17.5 / 11.5\text{ nm}$, factor $1.513\times$): **`13,215 / 19,999` appm** ($\omega \le 0.25$) and **`26,113 / 39,518` appm** ($\omega < 1$).

---

## Response to Reviewer Request 2: Reconciling Nominal Fusion-Rate $N_{b,\text{GB}}$ with Rate Scaling

- **Resolved internal contradiction:** In the previous submission, cyclotron-to-fusion di-atomic nucleation scaling gave a factor of `0.0104–0.0711` applied to assumed cyclotron $N_b \in [1\times 10^{14}, 3\times 10^{14}]\text{ m}^{-2}$, which yields **`1.04e12–2.13e13 m^-2`**, yet the nominal fusion-rate band was inconsistently set to `3e13–1e14 m^-2`.
- **Updated nominal band definition:** `verify.py` now computes `NB_SCALED_LO = 1.04e12 m^-2` and `NB_SCALED_HI = 2.134e13 m^-2` directly from the rate ratios (`2,778x` STEP, `9,259x` DEMO) and propagates them consistently everywhere:
  - **Reconciled carbide-floored nominal fusion-rate band:** $N_{b,\text{GB}} \in [1.0\times 10^{13},\; 2.13\times 10^{13}]\text{ m}^{-2}$ (lower end anchored to EUROFER97's PAGB $\text{M}_{23}\text{C}_6$ precipitate density $1.13\times 10^{13}\text{ m}^{-2}$; upper end equal to `NB_SCALED_HI = 2.134e13 m^-2`), with $L_{\text{coll}} \in [19.44, 56.41]\text{ nm}$ at $\gamma_s = 2.003\text{ J/m}^2$.
  - **Unfloored rate-scaled sensitivity:** Reported explicitly down to $N_{b,\text{GB}} = 1.0\times 10^{12}\text{ m}^{-2}$ (and $1.04\times 10^{12}\text{ m}^{-2}$ at $56.4\text{ nm}$).
- **Exact Old vs. New Reconciled Numbers (Headline, Onset Table, Exposure Table, Eq. 12):**

| Quantity | Old (`#14875`) | New (Revised) |
|---|---|---|
| Nominal fusion-rate $N_{b,\text{GB}}$ | $3\times 10^{13}\text{--}1\times 10^{14}\text{ m}^{-2}$ | **$1.0\times 10^{13}\text{--}2.13\times 10^{13}\text{ m}^{-2}$** (unfloored down to $1.0\times 10^{12}\text{ m}^{-2}$) |
| $500\,^\circ\text{C}, 150\text{ MPa}$ nominal onset (E97) | `244–2,097 appm` (`24.4–209.7 dpa`) | **`85–512 appm`** (**`8.5–51.2 dpa`**) |
| $550\,^\circ\text{C}, 140\text{ MPa}$ nominal onset (Alam Fig. 10) | `265–2,247 appm` (`26.5–224.7 dpa`) | **`92–557 appm`** (**`9.2–55.7 dpa`**) |
| $550\,^\circ\text{C}, 150\text{ MPa}$ nominal onset (E97) | `231–1,986 appm` (`23.1–198.6 dpa`) | **`80–485 appm`** (**`8.0–48.5 dpa`**) |
| $550\,^\circ\text{C}, 100\text{ MPa}$ nominal onset (E97) | `505–3,959 appm` (`50.5–395.9 dpa`) | **`182–1,077 appm`** (**`18.2–107.7 dpa`**) |
| $600\,^\circ\text{C}, 100\text{ MPa}$ nominal onset (E97) | `479–3,757 appm` (`47.9–375.7 dpa`) | **`172–1,021 appm`** (**`17.2–102.1 dpa`**) |
| $450\text{--}550\,^\circ\text{C}, 100\text{--}200\text{ MPa}$ HTHE-exposed nominal window | `14–225 dpa` | **`4.6–121 dpa`** |
| CNA3 nominal onset ($600\,^\circ\text{C}, 150 / 100\text{ MPa}$) | `392 / 857 appm` (single-$N_b$ point `39.2 / 85.7 dpa`) | **`136–501 appm` (`13.6–50.1 dpa`) / `308–1,111 appm` (`30.8–111.1 dpa`)** |
| Dyson–Rice $\varepsilon_{\text{constr}}$ & $\text{dpa}_{\text{irr}}$ (E97 nominal) | `0.038%–0.121%` (`5.1–16.1 dpa` pre-sw; `0.16–0.52` sw) | **`0.083%–0.121%`** (**`11.0–16.1 dpa`** pre-sw; **`0.36–0.52`** sw) |
| Ausformed E97-2 $\varepsilon_{\text{constr}}$ & $\text{dpa}_{\text{irr}}$ (nominal) | `0.007%–0.023%` (`1.0–3.0 dpa` pre-sw) | **`0.016%–0.023%`** (**`2.1–3.0 dpa`** pre-sw) |
| Eq. (12) permanent sink requirement ($600\,^\circ\text{C}, 150\text{ MPa}, 1{,}500\text{ appm}$) | $k_{m,\text{req}}^2 \ge 1.47\times 10^{16}\text{ m}^{-2}$ ($L_{\text{coll}} \le 8.25\text{ nm}$; met by 14YWT at $0.95\times$) | **$k_{m,\text{req}}^2 \ge 2.81\times 10^{16}\text{--}1.23\times 10^{17}\text{ m}^{-2}$** (**$L_{\text{coll}} \le 2.86\text{--}5.96\text{ nm}$**; **$1.81\text{--}7.90\times$ above pre-bubble 14YWT**, whose pre-bubble onset is `534–1,114 appm`) |

---

## Response to Reviewer Request 3: Corrected Experimental Comparisons

1. **In-beam creep (Schroeder & Ullmaier 1991, DIN 1.4914 / MANET at $600\,^\circ\text{C}$, $\sim 3{,}000\text{ appm}$):**
   - **Old:** Reported only the middle two combinations (`2,658–3,757 appm`) and did not distinguish assumed vs. measured $N_{b,\text{GB}}$ and $\sigma = 100\text{ MPa}$.
   - **New:** Reports **all four combinations** of $N_{b,\text{GB}} \in \{10^{14}, 3\times 10^{14}\}\text{ m}^{-2}$ and $L_{\text{coll}} \in \{56.4, 19.4\}\text{ nm}$ at $600\,^\circ\text{C}, 100\text{ MPa}$: **`1,295`**, **`2,658`**, **`3,757`**, and **`7,714` appm** (full conditional bracket **`1,295–7,714 appm`**), plus stress sensitivity across `80–150 MPa` (`650–9,429 appm`). Explicitly documents provenance strictly from opened PDFs: $\sim 3{,}000\text{ appm}$ at $600\,^\circ\text{C}$ in martensitic-steel in-beam creep is reported via Bhattacharya et al. (2022, Sec. 3.3, citing Schroeder & Ullmaier 1991; Taller & Pauly 2026 ref. [15] cites Stamm & Schroeder 1988 on DIN 1.4914), the $\sim 100\text{ appm/h}$ Jülich cyclotron rate and $50\text{--}140\text{ MPa}$ stress window (shown for AISI 316SS) are sourced from Li, Li & Han (2019, Figs. 20–21), and **neither $N_{b,\text{GB}} \in [1, 3]\times 10^{14}\text{ m}^{-2}$ nor a unique $100\text{ MPa}$ DIN 1.4914 test stress is directly reported in the opened secondary sources**—both are explicitly marked as model assumptions.

2. **Solution-annealed 316SS benchmark (Lovell 1972 via Taller & Pauly 2026, $760\,^\circ\text{C}, 69\text{ MPa}$, observed $3\text{ appm}$):**
   - **Old:** Inconsistently paired $\rho_d = 10^{11}\text{--}10^{12}\text{ m}^{-2}$ with $L_{\text{coll}} = 3.16\text{--}8.0\,\mu\text{m}$, giving `2.1–5.4 appm`.
   - **New:** Uses the mathematically consistent dislocation-sink collection length $L_{\text{coll}} \le 1/\sqrt{\rho_d} \in \mathbf{[1.00,\; 3.16]\;\mu\text{m}}$, giving **`5.4–17.1 appm`** at $N_{b,\text{GB}} = 10^{13}\text{ m}^{-2}, \gamma_{s,\text{nom}} = 2.003\text{ J/m}^2$ (`3.7–11.6 appm` at $\gamma_{s,\text{lo}} = 1.80\text{ J/m}^2$). Notes transparently that at $N_b = 10^{13}\text{ m}^{-2}$ this sits $1.8\text{--}5.7\times$ above $3\text{ appm}$, whereas evaluating over lower reactor-rate $N_{b,\text{GB}} \in [10^{12}, 10^{13}]\text{ m}^{-2}$ (appropriate for carbide-poor solution-annealed 316SS) spans `0.58–17.1 appm` (`1.7–5.4 appm` at $3\times 10^{12}\text{ m}^{-2}$), while preserving the `18–163x` RAFM-vs-316SS $L_{\text{coll}}$ contrast.

3. **FFTF/MOTA pressurized tubes ($550\,^\circ\text{C}$, $\sim 20\text{--}30\text{ appm}$ at $100\text{ dpa}$):**
   - **Old:** Checked only at $100\text{ MPa}$ (`C_lo(K=1) = 76 appm > 30 appm`).
   - **New:** Evaluated across representative pressurized-tube/blanket hoop stresses of **`100, 150, and 200 MPa`** at $550\,^\circ\text{C}$ (attributing fast-reactor He/dpa $\sim 0.1\text{--}0.5\text{ appm/dpa}$ to Bhattacharya et al. 2022 Sec. 3 & Fig. 15 / Griffiths et al. 2022 Table 3, and FFTF/MOTA pressurized-tube data to Alam et al. 2025 Sec. 4 & Bhattacharya et al. 2022 Fig. 20):
     - Reconciled nominal band (`182–1,077`, `80–485`, `44–269 appm`) stays strictly above $30\text{ appm}$ at all three stresses.
     - Carbide-floored low scenario (`N_b = 10^13, L_rec = 90.6 nm, gamma_s = 1.80`) gives `33 / 76 appm` at $100\text{ MPa}$, **`14 / 33 appm` at $150\text{ MPa}$**, and **`8 / 18 appm` at $200\text{ MPa}$** ($K_\sigma = 1.5 / 1$)—explicitly acknowledging overlap and undercutting of `20–30 appm` at $150\text{--}200\text{ MPa}$ (and undercutting at all three stresses for $N_b = 10^{12}\text{ m}^{-2}$: `0.8–7.9 appm`).
     - Interprets the FFTF/MOTA null result honestly as an **empirical constraint** arguing against the simultaneous realization of those most pessimistic low-$N_b$/high-$L_{\text{coll}}$/$K_\sigma=1.5$ corners (alongside rapid thermal/softened creep rupture at $550\,^\circ\text{C}, 200\text{ MPa}$, where F82H IAE $\text{dpa}_{\text{soft}} \approx 7.3\text{ dpa} \ll 100\text{ dpa}$).

---

## Additional Bibliographic & Verification Corrections

- Corrected authors/titles of opened sources in `## Sources` to match the verified primary documents:
  - **Yan, X., Gong, A., & Tong, Z. (2026)** (corrected from `Yan, C., Gong, B., & Tong, Z.`).
  - **Quadling, A., Bowden, D., Hardie, C., & Vasanthakumaran, A. (2024)**, *Developing Power Plant Materials Using the Life Cycle Lens* (corrected title/authors).
  - **Tan, L., Graening, T., Hu, X., Zhong, W., Yang, Y., Zinkle, S. J., & Katoh, Y. (2020)**, *Effects of carbonitrides and carbides on microstructure and properties of castable nanostructured alloys* (corrected title/authors).
  - **Aduloju, S. C., Fritz, J., Huang, C., Joseph, R., Messner, M., & Truster, T. J. (2025)**, *Modeling of Stress and Temperature Effects on Creep of Reduced Activation Ferritic-Martensitic Steel Alloy F82H (Tertiary Creep Modeling of RAFM Steel)* (corrected title/initials/page citations).
  - **Griffiths, M., Xu, S., & Ramos Nervi, J. E. (2022)**, *Swelling and He-Embrittlement of Austenitic Stainless Steels and Ni-Alloys in Nuclear Reactors* (corrected title and author initial `S.`).
  - **Taller, S., & Pauly, V. (2026)**, *Report on the Integration of Experimental and Modeling Data for Initial Predictions of Helium Effects and Damage Rate Effects in Irradiated LPBF SS 316* (corrected title and author initial `V.`).
  - **Hoffmann, J., Rieth, M., Commin, L., Fernández, P., & Roldán, M. (2016)**, *Improvement of reduced activation 9%Cr steels by ausforming* (corrected title/authors and added OA repository PDF URL).
  - **Tschopp, M. A., Gao, F., & Solanki, K. N. (2014)**, *Binding of $\text{He}_n\text{V}$ Clusters to $\alpha$-Fe Grain Boundaries*, `arXiv:1401.5784` (corrected title/authors, resolving the automated arXiv metadata mismatch on `#14875`, and cited directly in Sec. 3).
  - Removed unused reference `Lin et al. (1989)` from `## Sources`.
- Updated `## Comparison with known results` to reference issue `#14875` accurately (`total_count: 1`, revision of `#14875`).
- **Additional analytical & numerical precision fixes verified in `verify.py`:**
  - Corrected algebraic typo in `SOLUTION.md` Eq. (10): $I_{\text{geom}} = \frac{1}{12}\ln 2 + \frac{1}{36} - \frac{1}{16} + \frac{1}{80} - \frac{1}{1792} = 0.03498$ (previously printed $\frac{1}{24}\ln 2$, which evaluates to $0.00610$) and added an explicit closed-form assertion in `verify.py`.
  - Updated Theorem 1 summary ranges in `SOLUTION.md` to cover all $25$ $(T, \sigma)$ points across $450\text{--}650\,^\circ\text{C}, 50\text{--}300\text{ MPa}$ (adding `(650 C, 50/300 MPa)` endpoints): $m_{c,\text{CS}}^*$ reduction $3.5\%\text{--}19.7\%$, $\omega^* \in [0.671, 0.758]$, $N_{\text{He,GB}}^{\text{univ}} = (4.24\text{--}9.92)\times 10^{19}\text{ m}^{-2}$ ($3.04\text{--}7.03\times$ tightening over $N_{\text{He,GB}}^{\text{abs,id}} = (2.60\text{--}3.31)\times 10^{20}\text{ m}^{-2}$), and $N_{\text{He,GB}}^{\max}(0.25) = (2.23\text{--}4.56)\times 10^{19}\text{ m}^{-2}$.
  - Added a mechanics remark and live `verify.py` cross-check comparing Eq. (1)'s Speight–Beere/Riedel $(1-\omega)$ ligament factor against exact Gibbs/Needleman–Rice cut-plane equilibrium (showing $+2.0\%\text{--}9.4\%$ on nominal $m_c^*$ and $+9.7\%$ on $N_{\text{He,GB}}^{\max}(0.25)$ at $500\,^\circ\text{C}, 150\text{ MPa}$).
  - Corrected prose precision on pure ferromagnetic $\alpha$-Fe vs. F82H GB diffusivity ratio ($6.5\times 10^2\text{--}1.2\times 10^4\times$ across $350\text{--}600\,^\circ\text{C}$, asserted in `verify.py`), TG-preempted IAE $\text{dpa}_{\text{soft}}$ ($0.7\text{--}8.1\text{ dpa}$), $450\text{--}550\,^\circ\text{C}$ HTHE-exposed $10^{13}\text{ m}^{-2}, K_\sigma=1$ range ($1.9\text{--}8.6\text{ dpa}$), Yan et al. (2026) TEM grip (`C05`: $20.4\text{ dpa}/1{,}740\text{ appm}$) vs. tensile gauge (`Fig. 5b`: $20.2\text{ dpa}/1{,}735\text{ appm}$) and $\omega$ geometry sensitivity, Tan et al. (2020) $d = 15\,\mu\text{m}$ packet-size label, and Alam et al. (2025) section/equation refs and softening extrapolation caveat.
