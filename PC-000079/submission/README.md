# PC-000079: Dissipation and Radiation in the Prompt Phase of Gamma-Ray Bursts

**Claim:** `partial result` (self-consistent radiative-closure sector for optically thin prompt GRB synchrotron models)  
**GitHub Issue:** `OpenRSI-Foundation/physics-commons#11479`  
**Full Write-Up:** [`submission/SOLUTION.md`](submission/SOLUTION.md)  
**Verification Script:** [`submission/verify.py`](submission/verify.py) (Python 3 stdlib + NumPy 2.2.6 + SciPy 1.15.3 only; zero network calls; zero solver fallbacks)  
**Revision History & Sync Notes:** [`submission/CHANGES.md`](submission/CHANGES.md)

---

## Overview of Main Results

We prove four quantitative analytical and numerical radiative-closure theorems constraining optically thin synchrotron prompt emission in gamma-ray bursts (GRBs) under exact first-order QED Klein-Nishina (KN) synchrotron self-Compton (SSC) cooling, pitch-angle-averaged synchrotron radiation, rapidly decaying magnetic fields, Breit-Wheeler $\gamma\gamma \to e^+e^-$ pair opacity, and baryon/lepton mass scaling ($m_e$ vs. $m_p$). Every analytical identity, convergence test, and zero-fallback closure root ($|Z_{\rm out}/Z - 1| < 10^{-7}$ everywhere) is reproduced by `submission/verify.py` (exits `0` in ~77 s under `python3 -I -W error` with zero warnings).

### 1. Exact QED KN Mellin Transforms & Cooling-Independent Invariant (Theorem 1)
- For the isotropic Blumenthal & Gould (1970) / Jones (1965) QED KN cooling kernel $f_{\rm KN}(b)$ ($b = 4\gamma\varepsilon'$, Taylor series $f_{\rm KN}(b) = 1 - \frac{63}{40}b + \frac{441}{200}b^2 - \frac{101}{35}b^3 + \dots$, verified against direct quadrature to $1.60\times 10^{-9}$), we prove the closed-form Mellin transform for $0 < s < 2$, yielding:
  - $M_{\rm KN}(\frac{4}{3}) = \frac{133\pi}{50\sqrt{3}} = 4.824706308863$ (universal $\nu^{1/3}$ tail),
  - $M_{\rm KN}(1) = \frac{9}{4} = 2.25$,
  - $M_{\rm KN}(\frac{1}{2}) = \frac{933\pi}{1400} = 2.093647104142$ (verified to $\le 1.43\times 10^{-11}$),
  - plus the incomplete Mellin integral $G_{4/3}(B) \equiv \int_0^B b^{1/3} f_{\rm KN}(b)\,db$ (verified to $1.02\times 10^{-10}$) for exact analytical low-frequency tail completion below $\varepsilon_{\min}$.
- Independently of any cooling, field-decay, or re-acceleration model, any causal optically thin synchrotron source ($R = 2\zeta\Gamma^2 c\delta t$, $\zeta \le 1$, particle mass $m \in \{m_e, m_p\}$) obeys the exact invariant (verified to $< 10^{-14}$):
  $$\frac{w}{b_m^4} = \frac{\mathcal{J}_{\rm obs}}{\zeta^2}, \qquad \mathcal{J}_{\rm obs} \equiv \frac{\xi_p^2 \alpha_{\rm fs} \hbar^3 m_e^4 c^4 L_{\rm syn}}{512\,\delta t^2 m^2 E_p^6}.$$
- **Universal Radiative-Efficiency Ceiling:** In the Thomson limit ($b_m \ll 1$), $\eta_{\rm jet} \equiv L_{\rm syn}/(L_B + L_{e,\rm inj})$ satisfies $\eta_{\rm jet} \le \eta_{\rm Th} = \frac{\eta_{e,0}}{1 + 2\sqrt{\eta_{e,0}}} \le \frac{1}{3}$ ($0.2942$ at $E_p/E_b = 10, p = 2.7$; $0.1552$ under $Y_{\rm bol} \le 0.2$). Exceeding $\eta_{\rm jet} = \frac{1}{3}$ mathematically requires KN suppression ($b_m \gtrsim 1$): along $w = \mathcal{J}_{\rm eff} b_m^4$ with intact peak ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$), $\eta_{\max}(Y_{\rm bol} \le 0.2)$ decreases monotonically from $0.7724$ ($\mathcal{J}_{\rm eff} = 10^{-9}$) to $0.4702$ ($10^{-1}$), $0.2823$ ($10^3$), and $0.2339$ ($10^5$).

### 2. Thomson Fold, QED KN Cusp Catastrophe & Peak-Preserving Viability Windows (Theorem 2)
- Under marginally fast-cooling observable closure ($B' = B'_0\kappa_B^{-2/3}Z^{-2/3}$, $w = w_0\kappa_B^{4/3}Z^{4/3}$, $b_c = b_{c,0}\kappa_B^{1/3}Z^{1/3}$), the Thomson limit exhibits an exact saddle-node bifurcation at $Z_* = 4$, $w_0^{\rm Th} = 3/4^{4/3} = 0.4724703937$ (reproduced numerically to $2.33\times 10^{-4}$ at $b_{c,0} = 10^{-10}$).
- Full QED KN cooling unfolds this fold into a codimension-2 **cusp catastrophe** in $(b_{c,0}, w_0)$: at $r_\gamma = \sqrt{10}$ (finite-time injection), $(b_{c,0}^{\rm cusp}, w_0^{\rm cusp}, Z^{\rm cusp}) = (0.00184, 0.9037, 20.7)$ for $p = 2.7$ (grid-converged to $0.16\%$; steady-state $(0.00234, 0.9352, 23.0)$) and $(0.05057, 1.8364, 121.1)$ for $p = 3.5$ (cutoff-converged to $0.33\%$).
- On the deep-KN branch ($p < 10/3$), KN hardening shifts the $\nu F_\nu$ peak above $E_p$ unless $Y_m < \frac{3(p-2)}{10-3p}$ ($= 1.1053$ at $p = 2.7$). Because $Y_{\rm bol}(u_{\max})$ decreases monotonically with upper electron cutoff $u_{\max}$ until $u_{\max} \gg u_{\rm eq}$, our cutoff-converged ($u_{\max}/r_\gamma = 10^{10}$, $Y(u_{\max}) < 10^{-5}$) roots yield strict cutoff-independent lower bounds on $Y_{\rm bol}$. Including conical adiabatic cooling ($a_{\rm ad} = 2/3$) boosts $w_0$ by $4.256\times$, making no-adiabatic bounds conservative.

#### Six Published GRB Benchmarks ($p = 2.7$, $\zeta = 1$, Zero-Fallback Converged Roots)

| Benchmark ($L_{\rm syn}, E_p, E_b, \delta t$) | Peak-Preserving Window ($Y_{\rm bol} \le 1, \frac{\varepsilon_{\rm pk}}{\varepsilon_{\rm pk,0}} \le 1.5, \eta_{\rm jet} \ge 0.10$) | Strict Window ($Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$) | Exact Mini-Jet $\gamma_{\rm rel}$ (vs. $\Gamma_{\rm bulk}$) | Converged $Y_{\rm bol}$ ($\Gamma = 300$ / $600$) |
|---|---:|---:|---:|---:|
| Ravasio+19 / Toffano+21 canonical ($10^{52}, 500, 50, 0.1\text{ s}$) | $[1129.3, 3677.3]$ | $[1255.6, 3145.0]$ | $\ge 2.01\text{--}2.21$ ($\Gamma_{\rm bulk}=300$) | $63.1$ / $2.96$ |
| Oganesyan+17 XRT+GBM mean ($10^{52}, 150, 4.3, 0.1\text{ s}$) | $[1269.9, 2563.6]$ | $[1526.8, 2212.0]$ | $\ge 2.23\text{--}2.64$ ($\Gamma_{\rm bulk}=300$) | $855$ / $24.5$ |
| Ravasio+18 GRB 160625B-like ($10^{53}, 1000, 100, 0.1\text{ s}$) | $[1675.1, 6173.0]$ | $[1846.4, 5276.9]$ | $\ge 2.88\text{--}3.16$ ($\Gamma_{\rm bulk}=300$) | $407$ / $12.2$ |
| Fast-pulse bright GRB ($10^{52}, 500, 50, 0.01\text{ s}$) | $[1962.5, 4912.7]$ | $[2236.5, 4208.7]$ | $\ge 3.35\text{--}3.79$ ($\Gamma_{\rm bulk}=300$) | $3.29\times 10^3$ / $65.5$ |
| Poolakkil+21 Short GRB ($10^{51}, 420, 62, 0.01\text{ s}, v_m=1$) | $[1255.7, 3501.3]$ | $[1380.6, 2983.6]$ | $\ge 2.21\text{--}2.41$ ($\Gamma_{\rm bulk}=300$) | $246$ / $6.37$ |
| GRB 221009A sub-pulse MVT ($10^{54}, 1000, 100, 0.1\text{ s}$) | $[3004.4, 9511.0]$ | $[3347.9, 8135.1]$ | $\ge 2.60\text{--}2.88$ ($\Gamma_{\rm bulk}=600$) | $1.69\times 10^4$ / $310$ |

*(Window grid/cutoff convergence on canonical: $\Delta\Gamma_{\min} = 0.005\%$, $\Delta\Gamma_{\max} = 0.018\%$; $E_{\rm ssa} \le 4.8\times 10^{-4}\text{ eV} \ll E_b$. Exact on-axis mini-jet boost inversion: $\gamma_{\rm rel,\min} = \frac{1}{2}(\Lambda + \Lambda^{-1})$ with $\Lambda = \Gamma_{\min}/\Gamma_{\rm bulk}$.)*

#### Dedicated GRB 221009A (BOAT) Variability-Timescale & Cutoff-Convergence Study
At $\Gamma = 600, \delta t = 0.1\text{ s}$, increasing $u_{\max}/r_\gamma$ from $3\times 10^3 \to 3\times 10^8$ converges smoothly ($0.21\%$ diff between $3\times 10^7$ and $3\times 10^8$) to the asymptotic lower bound $Y_{\rm bol} = 310$. Across published variability timescales and radii:

| GRB 221009A Case | $R$ [cm] ($\delta t_{\rm eff}$) | Converged $Y_{\rm bol}$ | Peak Shift $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0}$ | $\Gamma_{\min}$ ($Y \le 1, \text{pk} \le 1.5$) | Exact $\gamma_{\rm rel}$ |
|---|---:|---:|---:|---:|---:|
| Lesage+23 BTI sub-pulse MVT ($\delta t = 0.1\text{ s}, \Gamma = 600$) | $2.16\times 10^{15}$ ($0.10\text{ s}$) | $310$ | $2.11\times 10^8$ | $3004.4$ | $\ge 2.60$ |
| Pe'er & Zhang (2024) Sec. 4.1 fit ($\Gamma = 620, \Delta t^{\rm ob.} = 3\text{ s}$) | $3.50\times 10^{16}$ ($1.52\text{ s}$) | $4.80$ | $615$ | $1459.8$ | $\ge 1.39$ |
| Konus-WIND peak ($3.4\times 10^{54}, 2.6\text{ MeV}$) @ P&Z Sec. 4.1 | $3.50\times 10^{16}$ ($1.52\text{ s}$) | $3.74$ | $300$ | $1438.8$ | $\ge 1.38$ |
| Pe'er & Zhang (2024) Eq. (2) radius ($\Gamma = 600, \Delta t^{\rm ob.} = 10\text{ s}$) | $1.08\times 10^{17}$ ($5.00\text{ s}$) | $1.49$ | $16.5$ | $1042.2$ | $\ge 1.16$ |
| $\Delta t^{\rm ob.}/(1+z) = 8.69\text{ s}$ in $R = 2\Gamma^2 c\delta t$ ($\Gamma = 600$) | $1.88\times 10^{17}$ ($8.69\text{ s}$) | $0.875$ ($<1$) | $4.16$ | $888.8$ | $\ge 1.08$ |
| Direct $\delta t = 10.0\text{ s}$ in $R = 2\Gamma^2 c\delta t$ ($\Gamma = 600$) | $2.16\times 10^{17}$ ($10.0\text{ s}$) | $0.767$ ($<1$) | $3.35$ | $853.1$ | $\ge 1.06$ |

At Pe'er & Zhang's macroscopic timescales ($\Delta t^{\rm ob.} = 10\text{ s}$), $Y_{\rm bol} < 1$ does not exclude $\Gamma = 600$ on SSC energetics alone, leaving only moderate peak-shift tension ($3.35\times\text{--}4.16\times$ for $p = 2.7$; $2.23\times\text{--}2.98\times$ with $Y_{\rm bol} = 1.34\text{--}3.53$ for $p = 3.0\text{--}3.5$, requiring $\Gamma_{\min} = 853\text{--}889$). Simultaneously accommodating $r_{\rm dis} \sim 3.5\times 10^{16}\text{--}1.08\times 10^{17}\text{ cm} \gg r_{\rm ph}$ and Lesage et al.'s $0.1\text{ s}$ sub-pulse variability points toward localized magnetic-reconnection mini-jets ($\gamma_{\rm rel} \gtrsim 1.4\text{--}2.6$).

### 3. Rapidly Decaying Magnetic Fields & Exact Downstream-SSC Floor (Theorem 3)
- **Self-consistent top-hat magnetized layer** (exact in-layer QED KN closure + exact downstream IC cooling, canonical benchmark): intact-peak viability ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5, Y_{\rm tot} \le 1$) requires ultra-thin layers **$\kappa_B \le 0.0050$ ($B'_i \ge 404.2\text{ G}, Y_{\rm tot} = 0.611, \Upsilon_{\rm down} = 101.6$) at $\Gamma = 300$** and **$\kappa_B \le 0.0383$ ($B'_i \ge 87.3\text{ G}, Y_{\rm tot} = 0.597, \Upsilon_{\rm down} = 12.7$) at $\Gamma = 500$**.
- **Uncapped fixed-spectrum exponential-decay ODE** (searched up to $\log_{10} Z_{\rm mag} = 35$, zero fallbacks): enforcing an unhardened observed spectrum drives macroscopic decay ($\kappa_B \ge 0.01$ at $\Gamma = 300$; $\kappa_B \ge 0.1$ at $\Gamma = 500$) to unconfined runaway roots ($r_L/\Delta' = 2.1\times 10^2\text{--}1.4\times 10^{16} \gg 1$).
- **Exact Gauss-hypergeometric downstream-SSC floor ($\kappa_B \to 0, \Upsilon_{\rm down} \to \infty$):**
  $$f_{\rm res}(r_\gamma, p) = \frac{p - 2}{(p - 1) r_\gamma}\,{}_2F_1\!\left(1, 1; p; \frac{1}{r_\gamma}\right), \qquad Y_{\rm bol}^{\rm tot} \ge Y_{\rm bol}^{\rm floor} = \frac{f_{\rm res}}{1 - f_{\rm res}},$$
  giving for $p = 2.7$: $Y_{\rm bol}^{\rm floor} = 0.2046$ ($E_p/E_b = 10$), $0.3504$ ($r_\gamma = 2.0$), $0.6318$ ($r_\gamma = 1.5$), and $1.3052$ ($r_\gamma = 1.2$), verified to $\le 4.3\times 10^{-16}$.

### 4. Global Magnetic-Power Lower Bound for Proton Synchrotron (Theorem 4)
Minimizing $L_B^{(p)}(R, \Gamma)$ globally over $(R, \Gamma)$ subject to $\tau_{\gamma\gamma}(E_{\max}) \le 1$, neutralizing-electron Thomson transparency $\tau_{T,e} \le 1$, $\gamma_c \ge 2$, and $R \le 2\Gamma^2 c\delta t$:

| Benchmark ($E_{\max}$) | Unbroken Power-Law $L_{B,\min}^{(p)}$ ($\eta_{\max}^{(p)}$) | Sharp Exponential Cutoff $L_{B,\min}^{(p)}$ ($\eta_{\max}^{(p)}$) |
|---|---:|---:|
| Ravasio+19 canonical ($100\text{ MeV}$) | $7.90\times 10^{55}\text{ erg s}^{-1}$ ($1.27\times 10^{-4}$) | $8.29\times 10^{53}\text{ erg s}^{-1}$ ($1.19\times 10^{-2}$) |
| Oganesyan+17 XRT+GBM ($100\text{ MeV}$) | $3.91\times 10^{56}\text{ erg s}^{-1}$ ($2.56\times 10^{-5}$) | $8.87\times 10^{54}\text{ erg s}^{-1}$ ($1.13\times 10^{-3}$) |
| Ravasio+18 GRB 160625B-like ($1\text{ GeV}$) | $4.47\times 10^{57}\text{ erg s}^{-1}$ ($2.24\times 10^{-5}$) | $1.05\times 10^{57}\text{ erg s}^{-1}$ ($9.52\times 10^{-5}$) |
| Fast-pulse bright GRB ($100\text{ MeV}$) | $1.07\times 10^{56}\text{ erg s}^{-1}$ ($9.37\times 10^{-5}$) | $8.29\times 10^{53}\text{ erg s}^{-1}$ ($1.19\times 10^{-2}$) |
| Poolakkil+21 Short GRB ($100\text{ MeV}$) | $9.73\times 10^{54}\text{ erg s}^{-1}$ ($1.03\times 10^{-4}$) | $1.73\times 10^{53}\text{ erg s}^{-1}$ ($5.76\times 10^{-3}$) |
| GRB 221009A ($\delta t = 0.1\text{ s}$, $1\text{ GeV}$) | $2.80\times 10^{58}\text{ erg s}^{-1}$ ($3.57\times 10^{-5}$) | $3.61\times 10^{57}\text{ erg s}^{-1}$ ($2.77\times 10^{-4}$) |
| GRB 221009A ($\delta t_{\rm eff} = 1.52 / 5.0 / 10.0\text{ s}$, $1\text{ GeV}$) | $1.96 / 1.67 / 1.54\times 10^{58}\text{ erg s}^{-1}$ ($\le 6.50\times 10^{-5}$) | $3.61\times 10^{57}\text{ erg s}^{-1}$ ($2.77\times 10^{-4}$) |

---

## Reproducing All Numbers

```bash
python3 -I -W error submission/verify.py
```

- **Requirements:** Python 3 standard library, `numpy` (verified on `2.2.6`), `scipy` (verified on `1.15.3`). Zero network access.
- **Expected result:** Exits with status `0` and zero warnings in ~77 s, matching `verify_output.txt` and the verbatim output block in `submission/SOLUTION.md`.
