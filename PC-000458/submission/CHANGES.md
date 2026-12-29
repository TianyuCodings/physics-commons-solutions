# Changes Made in Response to Review of Issue #11869 (PC-000458)

This revision addresses all three numbered reviewer requests on GitHub issue `#11869` (`<!-- pc-intake:revision-1 -->`) and corrects additional citation and figure-reading discrepancies uncovered during direct verification against primary manuscripts.

---

## Response to Reviewer Request 1: Credit Known Results and Reconcile Blatter–Ivlev Constants

1. **Credit for $P(k, k) > 1/2$ in Theorem 1C (Chen & Rubin, 1986):**
   - Explicitly credited **J. Chen & H. Rubin**, *"Bounds for the difference between median and mean of gamma and Poisson distributions,"* *Statistics & Probability Letters* **4**, 281–283 (1986), DOI `10.1016/0167-7152(86)90044-1` in `## Result`, `## Derivation` (Sec. 1.3), `## Sources` (Ref. 7), and `## Comparison with known results`, identifying $P(k,k) > 1/2$ as the classical theorem that the median of a Gamma distribution lies strictly below its mean.
   - Retained the short $\sinh u - u > 0$ integral verification as a self-contained check while clearly separating Chen & Rubin's classical inequality from our new percolation application (the honeycomb threshold $\bar{\gamma}_c^{\rm hex} = 1.120412980399$, log-normal threshold $1.0801276132$, Markov bounds, and 2D Kirchhoff solves).

2. **Credit for the Blatter–Ivlev Quantum-Melting Line and Exact Constant Reconciliation in Pillar 3:**
   - Explicitly credited **G. Blatter, B. Ivlev, Y. Kagan, M. Theunissen, Y. Volokitin & P. Kes**, *Phys. Rev. B* **50**, 13013–13016 (1994) (DOI `10.1103/PhysRevB.50.13013`) and **I. Guillamón *et al.***, *Nat. Phys.* **10**, 851 (2014), `arXiv:1410.7782` Supplement Sec. VIII for the exponentially narrow near-$H_{c2}$ quantum-melting line.
   - Reconciled all resistance units and numerical prefactors algebraically and numerically in `## Derivation` (Sec. 3.1) and `verify.py`:
     - **Resistance unit:** From the $T = 0$ fluctuation-dissipation theorem for an overdamped 2D vortex lattice with Bardeen–Stephen drag $\eta_{\rm 2D} = \frac{\Phi_0^2}{2\pi\xi^2 R_s} = \frac{\pi\hbar^2}{2e^2\xi^2 R_s}$, the native unit in $\frac{\langle u^2\rangle}{\xi^2} = \frac{4}{\pi^2}\frac{R_s}{R_{\rm unit}} f_0(b)$ is Blatter *et al.*'s **$R_q = \hbar/e^2 = 4108.24\,\Omega$** (as used in `arXiv:1410.7782` Sec. VIII), whereas the previous submission substituted the Cooper-pair quantum **$R_Q = h/(4e^2) = \frac{\pi}{2} R_q = 6453.20\,\Omega$**, inflating the exponent by $\pi/2 = 1.5708$.
     - **Numerical prefactor ($\frac{\pi^3}{4}$ vs. $\frac{\pi^3}{2}$):** In Qiu *et al.* Eq. (3), both shear and compression terms in $f_0(b)$ contribute $\ln\frac{1}{1-b}$ as $b \to 1^-$, yielding $f_0(b) = 2\ln\frac{1}{1-b} + C_0 + \mathcal{O}(1-b)$ ($C_0 = 0.39215062$, $A_0 = e^{C_0/2} = 1.216619$) and exponent $\frac{\pi^3 c_L^2}{4}\frac{R_q}{R_N} = \frac{31.845\,\mathrm{k}\Omega}{R_N} c_L^2$. By contrast, the shear-dominated Blatter–Ivlev line in `arXiv:1410.7782` Sec. VIII, $B_m^q = B_{c2}[1 - \frac{2}{\pi}\exp(\frac{2\pi}{3}\alpha_{\rm BI} - \frac{\alpha_{\rm BI}^2}{2} - \frac{\pi^3 c_L^2}{2}\frac{R_q}{R_n^*})]$, has exponent $\frac{\pi^3 c_L^2}{2}\frac{R_q}{R_n^*} = \frac{63.691\,\mathrm{k}\Omega}{R_n^*} c_L^2$—exactly **$2\times$ larger** than Qiu Eq. (3) with $R_q = \hbar/e^2$, and **$4/\pi = 1.2732\times$ larger** than our previous submission's $\frac{\pi^3 c_L^2}{4}\frac{R_Q}{R_N} = \frac{\pi^4 c_L^2}{8}\frac{R_q}{R_N} = \frac{50.022\,\mathrm{k}\Omega}{R_N} c_L^2$.
     - **Old vs. new numbers (switching primary benchmark from $R_Q$ to Blatter's $R_q = \hbar/e^2$, with all three conventions and $c_L \in \{0.10, 0.15, 0.20\}$ tabulated side by side):**
       - $(\text{SnS})_{1.17}\text{NbS}_2$ ($N=22$ UC, $2\,\Omega$): $c(b_{\rm AM})$ updated from $0.00745$ ($R_Q$) to $0.00934$ ($R_q$); $1 - b_{\rm QM}(c_L=0.20)$ updated from $10^{-434.4}$ ($R_Q$) to $10^{-276.5}$ ($R_q$) vs. $10^{-552.7}$ (`1410.7782` BI); at $c_L=0.10$: $10^{-69.1}$ ($R_q$) / $10^{-108.5}$ ($R_Q$) / $10^{-137.8}$ (BI).
       - $(\text{SnS})_{1.17}\text{NbS}_2$ ($N=3$ UC, $20\,\Omega$): $c(b_{\rm AM})$ updated from $0.02489$ to $0.03120$ ($R_q$); $1 - b_{\rm QM}(c_L=0.20)$ updated from $10^{-43.36}$ to $10^{-27.58}$ ($R_q$) vs. $10^{-54.77}$ (BI); at $c_L=0.10$: $10^{-6.83}$ ($R_q$).
       - 2H-NbSe$_2$ (2L, $30\,\Omega$): $c(b_{\rm AM})$ updated from $0.00827$ to $0.01037$ ($R_q$); $1 - b_{\rm QM}(c_L=0.20)$ updated from $10^{-28.88}$ to $10^{-18.36}$ ($R_q$) vs. $10^{-36.33}$ (BI); at $c_L=0.10$: $10^{-4.53}$ ($R_q$).
       - a-MoGe ($400\,\Omega$): $c(b_{\rm AM})$ updated from $0.03594$ to $0.04504$ ($R_q$); $1 - b_{\rm QM}(c_L=0.10) = 10^{-0.41}$ ($b_{\rm QM}=0.61$, no longer exponentially narrow), vs. $10^{-1.36}$ at $c_L=0.20$.
       - a-InO$_x$ ($2200\,\Omega$): $c(b_{\rm AM})$ updated from $0.08428$ to $0.10563$ ($R_q$, already exceeding $c_L=0.10$).

---

## Response to Reviewer Request 2: Narrow Headline and Section Claims

All sweeping claims (`"Exact Refutation"`, `"refutes the two leading models"`, `"resolves"`, `"heating-excluded"`) were removed and replaced with scope-accurate statements throughout `SOLUTION.md` and `verify.py`:

1. **Li *et al.* (Pillar 1):** Narrowed explicitly to hold *within the model of independent resistively shunted-junction links governed by Eq. (SE2) with the Einstein-corrected exponents and exact boundary sine-Gordon $T = 0$ resistances*, explicitly noting that spatially correlated link disorder or collective 2D dissipative-XY dynamics beyond independent links are not excluded by Theorem 1C.
2. **Qiu *et al.* (Pillar 3):** Narrowed explicitly to state that the exclusion of low-$R_N$ crystalline films ($R_N \le 30\,\Omega$) rests on *one homogeneous Gaussian Blatter–Ivlev Lindemann estimate with an assumed $c_L$* (explicitly tabulating $c_L \in \{0.10, 0.15, 0.20\}$ and showing that higher-$R_N$ disordered films like a-MoGe and a-InO$_x$ depend sensitively on $c_L$ and that emergent granularity/inhomogeneity lies outside this homogeneous estimate).
3. **Hall analysis (Pillar 2):** Narrowed explicitly to state that the blind-zone bound shows *several published Hall datasets cannot decide* whether $\sigma_{xy}$ is suppressed (Du *et al.* below $H_{M2}$, Li *et al.* S3, Yang *et al.* Fig. 2C below $40\,\mathrm{K}$, and Breznay & Kapitulnik InO$_x$ below $H_{M2} \approx 4.8\,\mathrm{T}$), while Yang *et al.* Fig. S4(C–F) at $50\,\mathrm{K}$ remains well above its blind zone; Du *et al.*'s Bardeen–Stephen/Nozières–Vinen argument is narrowed to excluding only *free* ($\gamma_p = 0$) flux flow.
4. **$300\,\mathrm{K}$ Pendry bound (Pillar 4):** Narrowed explicitly to exclude *only equilibrium $300\,\mathrm{K}$ thermal (Johnson–Nyquist / blackbody) radiation propagating through the electrical leads* under uniform film cooling, explicitly stating that it does *not* exclude non-thermal active external RF interference, localized hot-spot heating, or external noise in general; `verify.py` verdicts renamed from `HEATING-EXCLUDED` / `VULNERABLE` to `300K-LEAD-RAD-EXCLUDED` / `300K-LEAD-RAD-POSSIBLE`. Also narrowed the $dT_{\rm sat}/dB < 0$, Tamir (2019), and Léonard (2026) comparisons to "quantitatively compatible within a simple mixed-state + lumped $50\,\Omega$ model" (noting that actual GHz matching in Léonard *et al.* involves reactive shunting).

---

## Response to Reviewer Request 3: Replace Bogus Locators for `cond-mat/9503172`

The erroneous locators `Eq. 2038, 2070, 2082, 2095` in the previous submission were line numbers of the harvmac source file `9503172.tex`, not equation numbers. By inspecting both `9503172.tex` and the compiled PDF `cond-mat/9503172v2`, every locator was replaced with the actual section-numbered equation in `cond-mat/9503172v2`:

| Old (Bogus TeX Line) | Actual Locator in `cond-mat/9503172v2` | Role in Theorem 1B |
|---|---|---|
| "Eq. 2038" | **Unnumbered display equation immediately following Eq. (6.13)** (p. 29, between Eq. (6.13) and Eq. (6.14)), together with $\lambda \equiv \frac{1}{\nu}-1$ below **Eq. (4.1)** (p. 16) | Defines $T_B'/T_B = \frac{2\sqrt{\pi}(\lambda+1)\Gamma(\frac{1}{2}+\frac{1}{2\lambda})}{\Gamma(\frac{1}{2\lambda})} = \frac{2\sqrt{\pi}}{\nu}\frac{\Gamma(\frac{1}{2(1-\nu)})}{\Gamma(\frac{\nu}{2(1-\nu)})}$; at dual $\nu = \gamma \in (0,1)$, gives $\frac{\Gamma(\gamma/[2(1-\gamma)])}{\Gamma(1/[2(1-\gamma)])} = \frac{2\sqrt{\pi}}{\gamma}\frac{T_B}{T_B'}$ (verified to reproduce $T_B' = 4 T_B$ at $\nu = 1/2$, p. 31). |
| "Eq. 2070" | **Eq. (6.16)** (p. 29) | Exact $T = 0$ strong-barrier low-voltage expansion for $0 < \nu < 1$; under direct map $\nu = 1/\gamma$, gives $R_{\rm exact}(T = 0) = 0$ for $\gamma > 1$ ($\nu < 1$), and gives $I(T_B', V, \gamma)/V \to 0$ in Eq. (6.18) for $0 < \gamma < 1$. |
| "Eq. 2082" | **Eq. (6.17)** (p. 30) and **Eq. (6.14)** (p. 29) | Exact $T = 0$ weak-barrier expansion and bare conductance $G_0 = e^2\nu/h$; evaluated at $\nu = 1/\gamma > 1$ ($0 < \gamma < 1$), all correction exponents $2n(\frac{1}{\gamma} - 1) > 0$ vanish as $V \to 0$, restoring $R_{\rm exact}(T = 0) = R_Q/\gamma = R_L > R_Q$. |
| "Eq. 2095" | **Eq. (6.18)** (p. 30) | Exact $T = 0$ duality $I(T_B', V, \tilde{\nu}) = \frac{e^2\tilde{\nu} V}{h} - \tilde{\nu}^2 I(T_B', V, 1/\tilde{\nu})$; solving for $I(T_B', V, 1/\gamma)$ at $\tilde{\nu} = \gamma \in (0,1)$ and applying Eq. (6.16) to $I(T_B', V, \gamma)$ directly yields $R_{\rm exact}(T = 0) = R_Q/\gamma = R_L > R_Q$. |

Also corrected the direct-vs.-dual parameter dictionary in Sec. 1.2 ($\nu = 1/\gamma$ directly matches the scaling dimension $1/\gamma$ of $\cos\theta$ in Eq. (SE2) to $\nu$ in FLS **Eq. (3.6)**, whereas $\tilde{\nu} = \gamma \in (0,1)$ is the dual phase-slip parameter), and added direct numerical checks of Eqs. (6.16)–(6.18) and $T_B'/T_B$ to machine precision in `verify.py`.

---

## Additional Verification Corrections Found During Primary-Source Audit

1. **Breznay & Kapitulnik (2017) InO$_x$ Hall data (KKS *RMP* Fig. 12, `HallBreznay.pdf`):** Corrected a factor-of-$7\text{--}8$ misreading of $\rho_{xx}$ from Panel C (whose vertical axis is in units of $100\,\Omega$): $\rho_{xx}(5.8\,\mathrm{T}) \approx 130\,\Omega$ (not $1000\,\Omega$), $\rho_{xx}(4.8\,\mathrm{T}) \approx 65\,\Omega$ (not $500\,\Omega$), and $\rho_{xx}(4.0\,\mathrm{T}) \le 35\,\Omega$ (not $30\,\Omega$). This aligns $\delta\sigma_{xy} = \delta\rho_{xy}/\rho_{xx}^2$ ($5.92\times 10^{-7}\,\mathrm{S}$ at $5.8\,\mathrm{T}$; $2.37\times 10^{-6}\,\mathrm{S}$ at $4.8\,\mathrm{T}$) directly with Panel D's published error bars, showing that the data resolve the downturn from the $1/H$ flux-flow peak above $5.0\,\mathrm{T}$ but enter the blind zone against $\sigma_{xy}^M \approx 0.80\times 10^{-6}\,\mathrm{S}$ right around $H_{M2} \approx 4.8\,\mathrm{T}$ ($R_{xx}^{\rm blind} = 111.8\,\Omega$).
2. **Li *et al.* (2024) sample S5 $R_N$:** Corrected $R_N$ for S5 in `verify.py` from $1500\,\Omega$ to $400\,\Omega$ per Fig. 4(c) and Fig. S11(l) of `arXiv:2111.15488v3` ($R_Q/R_N = 16.13$ instead of $4.30$; overall range $[1.74, 35.85]$ unchanged).
3. **Bibliographic cleanup (`## Sources`):** Corrected misstated author lists/titles for `arXiv:2502.09868` (Y. Du *et al.*), `arXiv:2502.14635` (D. Qiu *et al.*), and `arXiv:2111.15488v3` (Y. Li *et al.*), added DOIs for all sources, and restricted `## Sources` strictly to primary sources opened and verified directly.
