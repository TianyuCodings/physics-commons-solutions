# Revision Summary for PC-002012 (Issue #12749)

This revision addresses every reviewer request from Issue `#12749` (`pc-intake:revision-1`) on `OpenRSI-Foundation/physics-commons`. All revised analytical identities and numerical tables are independently reproduced by `verify.py` (exiting 0 with zero warnings under `python3 -W error` in 28.00 s).

---

## Reviewer Request 1
> *Please withdraw or restrict the general CK-parity sign law and the statement that the C-even a3 Polyakov partner is stabilizing: C parity alone does not fix the sign of the gradient shift, and in your own verify.py a3 mixing by itself lowers the stiffness (by about 0.0002 at T0=270 MeV, G_V=0) while its sign flips with the assumed Z_a_bare; please also state that the unmixed pion result holds only in a field basis without the isovector axial-vector channel.*

### What Changed
1. **Withdrawn:** The general "$\mathcal{CK}$-parity sign law" claiming $\mathrm{sgn}(\Delta Z_\eta^\perp) = +c_\eta$ and the statement that the $\mathcal{C}$-even $a_3$ Polyakov partner is generically stabilizing.
2. **Replaced with the Schur-complement gradient-shift criterion (`SOLUTION.md` Result 1 & Derivation Sec. 1; `verify.py` Sections B2 & C1):**
   - Explicitly separates what $\mathcal{C}$-parity fixes ($\mathbf{q} = 0$ curvature shift $\Gamma_{\mathrm{eff}}^{(2)}(0) = \Gamma_{\sigma\sigma}(0) - c_\eta g_{\sigma\eta}(0)^2/\Gamma_{\eta\eta}(0)$) from the $\mathcal{O}(\mathbf{q}^2)$ gradient shift
     $$\Delta Z_\eta^\perp = -c_\eta \frac{g_{\sigma\eta}(0)^2}{\Gamma_{\eta\eta}(0)}\left[2\frac{g'_{\sigma\eta}(0)}{g_{\sigma\eta}(0)} - \frac{\Gamma'_{\eta\eta}(0)}{\Gamma_{\eta\eta}(0)}\right],$$
     which depends on the competition between the mixing slope $2 g'_{\sigma\eta}/g_{\sigma\eta}$ and the partner stiffness $\Gamma'_{\eta\eta}/\Gamma_{\eta\eta}$.
   - Restricts the definite-sign corollary strictly to momentum-independent mixing ($g'_{\sigma\eta}(0) = 0$) with positive partner stiffness ($\Gamma'_{\eta\eta}(0) > 0$), exemplified by local $\sigma_l$–$\sigma_s$ mixing in $2+1$f PQM ($\Delta Z_{\sigma_s}^\perp = +0.0413 > 0$).
   - Adds a full channel-by-channel $a_3$ audit verifying the sign flip with $Z_{a,\mathrm{bare}}$ in both $\mathrm{PNJL}_V$ and $\mathrm{PQM}_V$, and clarifies that the global linear stabilization of the $G_V = 0$ physical-mass PNJL CEP comes from the $\mathbf{q} = 0$ background shift $H_{MM}(0) > 0 \implies Z_{\sigma,0}^\perp > 0$, not from $\Delta Z_{a_3}^\perp$.
   - Explicitly documents for contact $\omega_0$ ($T_0 = 210\text{ MeV}, G_V/G_S = 0.05$) that $\Gamma'_{\omega\omega}(0) = \chi'_q(0) < 0$ produces a tiny positive $G'$-term ($+0.000071$), overwhelmed $35.0\times$ by the negative $g'$-term ($-0.002467$).
3. **Restricted unmixed pion statement and derived one-loop static $\pi$–$a_{1,L}$ mixing (`SOLUTION.md` Result 1, Derivation Prop. 4; `verify.py` Sections A2 & D):**
   - Explicitly states that $\boldsymbol{\pi}$ decoupling holds **only in a field basis without the isovector axial-vector ($a_1^\mu$) channel**.
   - Adds 4D Euclidean Dirac-trace / static Ward-identity checks ($\le 3.7\times 10^{-16}$) and derives the one-loop closed-form $2\times 2$ Schur complement when $-G_A(\bar\psi\gamma^\mu\gamma_5\vec\tau\psi)^2$ is included:
     $$\Gamma_{\pi\pi,\mathrm{eff}}^{(2)}(0,\mathbf{q}) = \frac{m}{2 G_S M} + \frac{1}{2}\mathbf{q}^2\frac{L_2(q)}{1 + 4 G_A M^2 L_2(q)},$$
     showing that $\pi$–$a_{1,L}$ mixing preserves the moat onset ($L_2(0) = 0$) and *deepens* the pion instability inside the moat ($L_2(q) < 0$), lowering $G_V^{\mathrm{inv}}/G_S$ slightly when $G_A = G_V$ at fixed $(G_S, \Lambda, m)$ (noting vacuum $f_\pi$ refitting via $g_A$ as an open caveat).

### Before / After Numbers (Request 1)
| Quantity | Before (Issue `#12749`) | After (Revised) |
| :--- | :--- | :--- |
| Claim on $\Delta Z_\eta^\perp$ | General $\mathcal{CK}$-parity sign law; $a_3$ claimed stabilizing | Withdrawn; restricted to $g'_{\sigma\eta}(0)=0, \Gamma'_{\eta\eta}(0)>0$ |
| $\mathrm{PNJL}_V$ ($T_0=270, G_V=0$) $a_3$-only $\Delta Z_{a_3}^\perp$ | Not audited separately (only $\Delta Z_{\mathrm{Pol}} = -0.00020$ printed in table) | Audited: $-0.000732$ ($Z_a=0$), **$-0.000204$** ($Z_a=0.2$), $+0.001908$ ($Z_a=1.0$); flips sign at $Z_{a,\mathrm{crit}} = 0.27734$ |
| $\mathrm{PNJL}_V$ ($T_0=210, G_V=0$) $a_3$-only $\Delta Z_{a_3}^\perp$ | Not audited separately | $-0.001055$ ($Z_a=0$), $+0.000103$ ($Z_a=0.2$), $+0.004736$ ($Z_a=1.0$); $Z_{a,\mathrm{crit}} = 0.18214$ |
| $\mathrm{PNJL}_V$ ($G_V/G_S=0.05$) $Z_{a,\mathrm{crit}}$ | Not computed | $0.29428$ ($T_0=210$), $0.46925$ ($T_0=270$) |
| $\mathrm{PQM}_V$ (`2308.16244`) $Z_{a,\mathrm{crit}}$ | Not computed | $0.3124$ ($h_\omega=0$), $0.5766$ ($h_\omega=1.0$), $2.3420$ ($h_\omega=1.5$, where $\Delta Z_{\mathrm{Pol}}(Z_a=1) = -0.0006 < 0$) |
| Contact $\omega_0$ slope split ($T_0=210, G_V/G_S=0.05$) | Asserted $\Gamma'_{\omega\omega}(0) > 0$ only for dynamical $\omega_0$ | Explicitly split: $g'$-term $= -0.002467$, $G'$-term $= +0.000071$ (ratio $35.0$) |
| Pion–$a_{1,L}$ effect on $G_V^{\mathrm{inv}}/G_S$ | Unmixed pion stated without basis restriction | Restricted to no-$a_1^\mu$ basis; with $G_A = G_V$, $G_V^{\mathrm{inv}}/G_S$ shifts $0.25873 \to 0.24970$ ($T=0$) and $0.25465 \to 0.24683$ ($T=10, 25\text{ MeV}$) |

---

## Reviewer Request 2
> *Please remove or recompute the fluctuation verdict: lambda_eff and M_moat are chosen by hand rather than taken from the fRG papers, the T=105 MeV point of arXiv:2512.20510 is a pion instability at mu_B=570 MeV and not the endpoint, and at your PNJL_V point kappa*q0^4 (about 75 MeV^2) is far below r_B (about 7700 MeV^2), so the shell-approximation threshold 2.03 and the factor of 212 do not apply.*

### What Changed
1. **Removed completely:**
   - The entire hand-picked fRG-QCD fluctuation table ($\lambda_{\mathrm{eff}} \in [10, 120]$, $M_{\mathrm{moat}} \in [400, 800]\text{ MeV}$, Section E5 of old `verify.py`, Result 5 second bullet of old `SOLUTION.md`) and all claims of fluctuation-melting bounds for fRG-QCD.
   - The inapplicable thin-shell threshold $|r_{\mathrm{bare}}|/r_B = 0.00956 \ll 2.0308$ and the "$212\times$ stronger" melting verdict at the $\mathrm{PNJL}_V$ CEP (Section E4 of old `verify.py`, Result 5 first bullet of old `SOLUTION.md`).
2. **Corrected factual attribution of `arXiv:2512.20510` and `arXiv:2412.15949`:**
   - Explicitly states that $(T = 105\text{ MeV}, \mu_B = 570\text{ MeV}, |\mathbf{p}_{M_\pi}| \approx 200\text{ MeV})$ in `arXiv:2512.20510` is an intermediate-scale ($k_{\mathrm{on}} \approx 100\text{ MeV}$) **pion instability along the crossover line** occurring *before* the putative CEP ($\mu_B \approx 630\text{–}635\text{ MeV}$), and is **not** the CEP itself. Also corrected the paper's title in `## Sources` (*Inhomogeneous instabilities in high-density QCD*).
   - Explicitly notes that neither `2412.15949` nor `2512.20510` publishes $\lambda_{\mathrm{eff}}$ or $Z_1^\perp$.
3. **Replaced with a quantitative breakdown audit and strictly conditional effective-theory bounds (`SOLUTION.md` Result 5 & Derivation Sec. 4; `verify.py` Section F):**
   - Retains the closed-form 3D moat integrals $I_3(r), F_3(r)$, single-shell crystal combinatorics, and universal $(\alpha, g)$ thin-shell Brazovskii–Hartree thresholds **strictly as a conditional effective-theory result valid only when $r_B \ll \kappa q_0^4$ and $\lambda_{\mathrm{eff}} > 0$**, explicitly NOT applied to $\mathrm{PNJL}_V$ or fRG-QCD.
   - Adds Section F4 of `verify.py` proving quantitatively why the thin-shell Brazovskii–Hartree framework breaks down in microscopic $\mathrm{PNJL}_V$: at the CEP ($T_0 = 210\text{ MeV}, G_V/G_S = 0.08, T = 44.53\text{ MeV}$), $\kappa q_0^4 = 75.33\text{ MeV}^2 \ll r_B = 7698.1\text{ MeV}^2$ ($\kappa q_0^4/r_B = 0.00978 \ll 1$), so $95.7\%$ of $I_3(r_0)$ comes from the UV tail $q > 2 q_0 = 297.3\text{ MeV}$ ($q_{\mathrm{typ}} = 559.1\text{ MeV}$); and at low $T$ ($T = 25\text{ MeV}, \mu_{\mathrm{eff}} = 330\text{ MeV}, G_V/G_S = 0.15$), $\lambda_{\mathrm{eff}}(0) = -0.1333 < 0$, rendering a local $\phi^4$ Hartree truncation unbounded below.

### Before / After Numbers (Request 2)
| Quantity | Before (Issue `#12749`) | After (Revised) |
| :--- | :--- | :--- |
| $\mathrm{PNJL}_V$ CEP fluctuation verdict | Claimed $\lvert r_{\mathrm{bare}}\rvert/r_B = 0.00956 \ll 2.0308$ ("$212\times$ stronger", melted to $r_0 = 15081.2\text{ MeV}^2$) | **Withdrawn**; breakdown demonstrated: $\kappa q_0^4 = 75.33\text{ MeV}^2 \ll r_B = 7698.1\text{ MeV}^2$ (ratio $0.00978$), UV tail ($q > 297.3\text{ MeV}$) $= 95.7\%$, $q_{\mathrm{typ}} = 559.1\text{ MeV}$; low-$T$ $\lambda_{\mathrm{eff}}(0) = -0.1333 < 0$ |
| fRG-QCD fluctuation table (`Section E5`) | Hand-picked $\lambda_{\mathrm{eff}} \in [10, 120], M_{\mathrm{moat}} \in [400, 800]\text{ MeV}$ giving $\sqrt{\lvert r_{c,\mathrm{1D}}\rvert} \in [221, 780]\text{ MeV}$ | **Removed completely** (neither `2412.15949` nor `2512.20510` publishes $\lambda_{\mathrm{eff}}$ or $Z_1^\perp$) |
| Attribution of `2512.20510` $T = 105\text{ MeV}$ point | Treated as "near the putative CEP" | Accurately identified as an intermediate-scale ($k_{\mathrm{on}} \approx 100\text{ MeV}$) pion instability at $\mu_B = 570\text{ MeV}$ on the crossover line before the putative CEP ($\mu_B \approx 630\text{–}635\text{ MeV}$) |

---

## Reviewer Request 3
> *Please cite and compare with Carignano, Nickel and Buballa (arXiv:1007.1397), which already found in the NJL and PNJL models that repulsive vector coupling removes the critical point while the inhomogeneous region survives (chiral limit, one-dimensional modulations), and claim as new only what goes beyond it.*

### What Changed
1. **Added full citation and benchmark comparison to Carignano, Nickel & Buballa (`arXiv:1007.1397`, PRD 82, 054009 (2010))** in `literature.md`, `SOLUTION.md` (Result 2–3, Derivation Secs. 2–3, Sources #3, Comparison with known results), crediting them explicitly for:
   - Showing in chiral-limit ($m = 0$) 2f PV NJL (and brief $m = 5\text{ MeV}$ average-density-approximation ADA check) that repulsive $G_V > 0$ removes the homogeneous CP while the 1D inhomogeneous region survives with $T_{\mathrm{LP}}$ invariant in $(T, \tilde\mu)$ and finite $\chi_{nn} \le 1/(2 G_V)$;
   - Showing in chiral-limit PNJL at $G_V = 0$ that $\mathrm{CP} = \mathrm{LP}$ remains intact.
2. **Dropped the uncredited novelty claim** that high-$G_V$ survival of an inhomogeneous instability after CEP removal is itself new, and **isolated strictly what goes beyond `1007.1397`** (all driven by physical explicit chiral symmetry breaking $m_\pi = 135\text{ MeV} \implies M_0 > 0$, which activates linear $\mathcal{O}(\delta M)$ scalar–vector and scalar–Polyakov mixing absent in $m = 0$ and discarded by the ADA):
   - **Breakdown of $\mathrm{CP} = \mathrm{LP}$ in physical-mass PNJL at $G_V = 0$ + mixing-induced CEP instability window** (`verify.py` Section B2).
   - **Breakdown of `1007.1397`'s ADA scalar survival — global quenching of the physical-mass scalar linear instability and global scalar-to-pion inversion** (`verify.py` Section D1–D3): instead of staying constant at $T_{\mathrm{tip}}^{\sigma,\mathrm{ADA}} = 35.67\text{ MeV}$, the coupled scalar tip $T_{\mathrm{tip}}^\sigma(G_V)$ falls monotonically to zero and disappears **everywhere in $(T, \mu_B)$ (including $T = 0$)** above $G_V^{\mathrm{quench,max}}/G_S = 0.38705$, while the parity-protected (and $a_{1,L}$-enhanced) isovector pion instability overtakes it above $G_V^{\mathrm{inv}}/G_S = 0.25873$ ($0.24970$ with $G_A = G_V$) and remains the sole linear instability throughout the neutron-star window $G_V/G_S \in [0.5, 1.0]$.
   - **New direct fixed-$\mu_B$ mean-field free-energy comparison for the physical-mass constant-$\sigma$ isospin pion spiral ($G_A = 0$, `verify.py` Section E1–E3):** via the anomaly-free vector $SU(2)_V$ transformation $\psi(z) = e^{-i(qz/2)\tau_3}\tilde\psi(z)$, the spiral has identically uniform quark density $n(\mathbf{x}) \equiv \bar n$ even at $m > 0$ (zero spatial density-modulation penalty at arbitrary $G_V > 0$, with $\langle\bar\psi\gamma^z\psi\rangle = 0$ and $\langle\bar\psi\gamma^z\tau_3\psi\rangle = 0$ at $q_*$) and closed-form spectrum $E_\pm(\mathbf{p}) = \sqrt{p_\perp^2 + M_0^2 + (\sqrt{p_z^2 + \Delta_\pi^2} \pm q/2)^2}$, yielding $\Delta\Omega = \Omega_{\pi\text{-spiral}} - \Omega_{\mathrm{hom}} < 0$ throughout $G_V/G_S \in [0.5, 1.0]$ after both the CEP and scalar instability have vanished.

### Before / After Numbers (Request 3)
| Quantity | Before (Issue `#12749`) | After (Revised) |
| :--- | :--- | :--- |
| Citation of Carignano, Nickel & Buballa (`1007.1397`) | Omitted | Cited & benchmarked throughout (`Sources` #3, `Result`, `Derivation`, `Comparison`) |
| Homogeneous CEP disappearance threshold ($T = 0$) | Qualitative ("$G_V/G_S \gtrsim 0.12$") | Zero-temperature ($T = 0$) calculation: $G_V^{\mathrm{no-CEP}}/G_S = 0.11166$ ($M = 207.62\text{ MeV}$) |
| Scalar quenching across $(T, \mu_B)$ vs ADA (`1007.1397`) | Checked only at single $\mu_{\mathrm{eff}} = 330\text{ MeV}$ ($T = 10, 25\text{ MeV}$) | Global numerical scan across $(T, \mu_B)$: $T_{\mathrm{tip}}^\sigma(G_V)$ drops from $19.89 \to 6.39\text{ MeV}$ ($\mathrm{NJL}_V$) and $42.37 \to 15.87\text{ MeV}$ ($\mathrm{PNJL}_V, T_0=210$) for $G_V/G_S = 0.15 \to 0.35$, vanishing globally above $G_V^{\mathrm{quench,max}}/G_S = 0.38705$ (vs ADA constant $35.67\text{ MeV}$) |
| Global $T = 0$ inversion & pion tips | Pointwise only ($0.25465$ at $\mu_{\mathrm{eff}}=330$) | Global $T = 0$: $G_V^{\mathrm{inv}}/G_S = 0.25873$ ($G_A=0$), $0.24970$ ($G_A=G_V$); pion tips $T_{\mathrm{tip}}^\pi = 13.32\text{ MeV}$ ($\mathrm{NJL}_V$), $29.68 / 33.17\text{ MeV}$ ($\mathrm{PNJL}_V, T_0=210/270$), enhanced by $G_A > 0$ |
| Fixed-$\mu_B$ mean-field free energy of physical-mass pion spiral ($G_A = 0$) | Not computed (linear stability only) | Newly derived & verified: $\Delta\Omega = -20{,}621.28 / -20{,}618.64\text{ MeV}^4$ ($\mathrm{NJL}_V, T=10, G_V/G_S=0.5, 1.0$) and $-11{,}626.59 / -11{,}624.28\text{ MeV}^4$ (self-consistent $\mathrm{PNJL}_V, T_0=210, T=25, G_V/G_S=0.5, 1.0$) |
