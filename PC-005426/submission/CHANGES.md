# Revision Changes Addressing Reviewer Requests on Issue #11804 (PC-005426)

This document details how each reviewer request from Issue #11804 (`pc-intake:revision-2`, 2026-12-29) was addressed across `SOLUTION.md` and `verify.py`, followed by a concise preserved summary of the accepted Round 1 (`pc-intake:revision-1`, 2026-12-29) revisions.

---

## Round 2 Reviewer Requests (`pc-intake:revision-2`, 2026-12-29)

### Round 2 Request 1: Correct the `SNR_T / SNR_F <= 0.140 v/c` claim (separately optimized ceilings vs. per-particle ratio)

> *"Please correct the claim that SNR_T/SNR_F is universally at most 0.140 v/c (Result 3, Sec. 3.3, 'Which open part', Comparison): dividing the two separately optimised ceilings does not bound the ratio for one particle, and your own SiC 0.1 um, 300 K row gives about 0.45 v/c. State it as a ratio of ceilings or replace it with a per-particle statement such as sqrt(3)|kappa_T| v/c times the square root of the absorptive drag fraction."*

#### How it was addressed
1. **Corrected the mathematical distinction across `SOLUTION.md` (`Result` item 3, `Which open part`, `Derivation` Sec. 3.3, `Verification` Modules 3–4, and `Comparison with known results`) and `verify.py` (Modules 3C & 4A):**
   - Replaced all claims that $\mathrm{SNR}_T/\mathrm{SNR}_F \le 0.140\,v/c$ holds universally for a single electric dipole with the exact **per-particle** nonrelativistic identity (valid for any passive isotropic scatterer of arbitrary multipole content):
     $$\frac{\mathrm{SNR}_T}{\mathrm{SNR}_F} = \sqrt{3}\,|\kappa_T|\,\sqrt{f_{\rm abs}}\,\frac{v}{c}, \qquad f_{\rm abs} \equiv \frac{\Gamma_{\rm EH}^{\rm abs}}{\Gamma_{\rm EH}} \in [0, 1].$$
   - Separated the two per-particle branches explicitly:
     - On the **cooling branch** ($\kappa_T < 0$), $-\frac{1}{6} \le \kappa_T < 0$ and $f_{\rm abs} \le 1$ give a strict universal per-particle upper bound $\mathrm{SNR}_T/\mathrm{SNR}_F \le \frac{1}{2\sqrt{3}}\,\frac{v}{c} = 0.2887\,\frac{v}{c}$.
     - On the **heating branch** ($\kappa_T > 0$), $\sqrt{3}\kappa_T\sqrt{f_{\rm abs}}$ is **not** bounded by $0.140$: it exceeds $0.140$ for ordinary absorption-dominated particles and grows arbitrarily large ($\approx x_0/\sqrt{3}$) for narrow Wien-tail lines $x_0 \gg 1$ (within $x_0\beta_v \ll 1$), at the cost of exponentially suppressing both $\mathrm{SNR}_T$ and $\mathrm{SNR}_F$ as $e^{-x_0}$.
   - Relabeled $0.139692\,v/c$ everywhere strictly as the **ratio of separately optimized electric-dipole ceilings**,
     $$\frac{\mathrm{SNR}_{T,\rm ED}^{\max}}{\mathrm{SNR}_{F,\rm ED}^{\max}} = \sqrt{\frac{C_T^*}{\pi/3}}\,\frac{v}{c} = 0.139692\,\frac{v}{c},$$
     explicitly noting that the numerator ceiling is achieved by the high-pass ED absorber $x \ge x_{\rm cut}^* = 2.1188$ ($\operatorname{Re}a_1 = 1/2$, $f_{\rm abs} = 1/2$, whose own $\mathrm{SNR}_F = 0.2513\,\mathrm{SNR}_{F,\rm ED}^{\max}$ and per-particle ratio is $\sqrt{3}\bar{\kappa}^*\sqrt{1/2}\,v/c = 0.5559\,v/c$, $3.98\times$ the ratio of ceilings), whereas the denominator ceiling is achieved by a **different** response—a broadband lossless elastic ED scatterer ($\operatorname{Re}a_1 = 1$, $f_{\rm abs} = 0$, $\mathrm{SNR}_T = 0$).
   - Clarified that the standalone ED thermometry ceiling $\mathrm{SNR}_{T,\rm ED} \le \mathrm{SNR}_{T,\rm ED}^{\max}$ (unconditionally requiring $v \ge 3.167\times 10^5\text{ m/s} = 1.057\times 10^{-3}c$ to reach $\mathrm{SNR}_T = 1$ in $1\text{ s}$ at $300\text{ K}$) remains unaffected.
2. **Added explicit per-particle $(\mathrm{SNR}_T/\mathrm{SNR}_F)/(v/c)$ column to the Module 4A atlas table and assertions in `verify.py`:**
   - Verified and asserted $\frac{\mathrm{SNR}_T/\mathrm{SNR}_F}{v/c} = \sqrt{3}|\kappa_T|\sqrt{f_{\rm abs}}$ to $< 10^{-10}$ across all absorbing rows, including electric-dipole-dominated SiC $0.1\;\mu\text{m}$ at $300\text{ K}$ ($f_{\rm ED} = 0.9976$, $f_{\rm abs} = 0.9959$, $\kappa_T = +0.2621 \implies \mathbf{0.4531\,v/c}$, $3.24\times$ the ratio of ceilings, while its standalone $\mathrm{SNR}_T = 8.15\times 10^{-14}$ remains $122\times$ below $\mathrm{SNR}_{T,\rm ED}^{\max} = 9.97\times 10^{-12}$ at $1\text{ m/s}, 1\text{ s}$), Au $0.1\;\mu\text{m}$ at $300\text{ K}$ ($\mathbf{0.5930\,v/c}$), SiC $0.5\;\mu\text{m}$ at $300\text{ K}$ ($\mathbf{0.3531\,v/c}$), and a blackbody sphere ($\frac{1}{\sqrt{3}}\,v/c = \mathbf{0.5774\,v/c}$).

#### Old vs. New Wording & Numbers (Request 1)

| Location / Quantity | Previous Submission (Rev 1) | Revised Submission (Rev 2) |
|---|---|---|
| `Result` 3 & `Sec. 3.3` | Claimed $\mathrm{SNR}_{T,\rm ED}/\mathrm{SNR}_{F,\rm ED} \le 0.139692\,\beta_v$ | States per-particle identity $\mathrm{SNR}_T/\mathrm{SNR}_F = \sqrt{3}\lvert\kappa_T\rvert\sqrt{f_{\rm abs}}\,(v/c)$; labels $0.139692\,v/c$ strictly as ratio of separately optimized ED ceilings $\mathrm{SNR}_{T,\rm ED}^{\max}/\mathrm{SNR}_{F,\rm ED}^{\max}$ |
| `Which open part` & `Comparison` | Claimed "universally $\le 0.140\,v/c$ for any passive electric dipole" / "universal ED ceiling $\mathrm{SNR}_{T,\rm ED} \le 0.1397\,\beta_v\,\mathrm{SNR}_{F,\rm ED}$" | Removed universal per-particle claim; states per-particle identity, cooling-branch bound $\le 0.289\,v/c$, and separately optimized ED ceiling ratio $0.1397\,v/c$ alongside standalone ceiling $\mathrm{SNR}_{T,\rm ED}^{\max}$ |
| Optimal thermometric ED absorber ($x \ge 2.1188$, $f_{\rm abs}=1/2$) | Not contrasted against ceiling ratio | Own $\mathrm{SNR}_F = 0.2513\,\mathrm{SNR}_{F,\rm ED}^{\max}$; per-particle $\mathrm{SNR}_T/\mathrm{SNR}_F = \mathbf{0.5559\,v/c}$ ($3.98\times$ ceiling ratio) |
| SiC $0.1\;\mu\text{m}$, $300\text{ K}$ ($f_{\rm ED}=0.998$, $f_{\rm abs}=0.996$) | Ratio not tabulated | Explicitly tabulated & asserted: $\mathrm{SNR}_T/\mathrm{SNR}_F = \mathbf{0.4531\,v/c}$ ($3.24\times$ ceiling ratio) |
| Au $0.1\;\mu\text{m}$, $300\text{ K}$ / BB sphere | Ratio not tabulated | Explicitly tabulated & asserted: $\mathbf{0.5930\,v/c}$ (Au $0.1\;\mu\text{m}, 300\text{ K}$) and $\mathbf{0.5774\,v/c}$ (BB sphere) |
| `verify.py` Module 3C output | Printed `Max ratio SNR_T_ED / SNR_F_ED = 0.139692 * (v/c)` | Prints `Ratio of separately optimized ED ceilings sup(SNR_T_ED)/sup(SNR_F_ED) = 0.139692 * (v/c)` and asserts optimal-absorber, cooling-branch, Wien-tail, and atlas per-particle ratios |

---

### Round 2 Request 2: Withdraw or restrict the claim that indirect thermometry does not relax the UHV requirement

> *"Please withdraw or restrict the statement that indirect thermometry does not relax the UHV requirement (Result 3, Sec. 3.4): your formula gives p_NG > p_drag for absorption-dominated particles with |kappa_T| above about 0.12, and your table has p_NG/p_drag of about 2 to 3 (SiC and Au 0.1 um at 300 K, blackbody sphere). The conductance cancellation itself can be kept."*

#### How it was addressed
1. **Kept the exact radiative-conductance cancellation derivation (`G_rad + G_gas` cancels identically)** in `Result` 3 and `Sec. 3.4`, while expressing the exact crossover-pressure ratio cleanly as
   $$\frac{p_{\rm NG}}{p_{\rm drag}} = \frac{6\!\left(1 + \frac{\pi}{8}\alpha_M\right)}{\alpha_E}\,|\kappa_T|\,f_{\rm abs},$$
   which is independent of gas molecular mass $m_g$ (and equals $8.3562\,|\kappa_T|\,f_{\rm abs}$ for $\alpha_M = \alpha_E = 1$).
2. **Withdrew the overbroad "does not relax the UHV requirement" claim** across `Result` item 3, `Which open part`, `Derivation` Sec. 3.4, `Verification` Modules 3–4, and `Comparison with known results`, replacing it with the exact two-regime statement:
   - Conductance cancellation proves that radiative cooling dominance ($G_{\rm rad} \gg G_{\rm gas}$) does **not** grant an order-of-magnitude escape from UHV.
   - However, indirect thermometry **does moderately relax** the gas-crossover pressure ($p_{\rm NG} > p_{\rm drag}$) whenever $|\kappa_T|\,f_{\rm abs} > \frac{\alpha_E}{6(1 + \frac{\pi}{8}\alpha_M)}$ — i.e., **$|\kappa_T|\,f_{\rm abs} > 0.11967 \approx 0.120$** at diffuse accommodation $\alpha_M = \alpha_E = 1$ ($0.167$ for specular momentum reflection $\alpha_M \to 0, \alpha_E = 1$, and lowered proportionally to $\alpha_E$ for incomplete thermal accommodation $\alpha_E < 1$).
   - Explicitly reported and asserted in `verify.py` (Modules 3E & 4A) and the Module 4A table (`p_NG / p_drag` column) that at $\alpha_M = \alpha_E = 1$:
     - **Moderate relaxation ($p_{\rm NG} > p_{\rm drag}$, factor $\sim 1.4\text{--}2.8\times$ within the same UHV decade):** Au $0.1\;\mu\text{m}$ at $300\text{ K}$ ($p_{\rm NG}/p_{\rm drag} = \mathbf{2.825}$), macroscopic blackbody sphere at all $T$ ($2(1+\pi/8) = \mathbf{2.785}$), SiC $0.1\;\mu\text{m}$ at $300\text{ K}$ ($\mathbf{2.181}$), and SiC $0.5\;\mu\text{m}$ at $300\text{ K}$ ($\mathbf{1.366}$).
     - **Tightening ($p_{\rm NG} < p_{\rm drag}$) when $|\kappa_T|\,f_{\rm abs} < 0.120$ or elastic scattering dominates absorption ($f_{\rm abs} \ll 1$):** Au $0.1\;\mu\text{m}$ at $1000\text{ K}$ ($0.748$), SiC $1.0\;\mu\text{m}$ at $300\text{ K}$ ($0.327$), SiC $2.0\;\mu\text{m}$ at $300\text{ K}$ ($0.127$), SiC $5.0\;\mu\text{m}$ at $1000\text{ K}$ ($0.0070$, $142\times$ tighter), and SiC $1.0\;\mu\text{m}$ at $1000\text{ K}$ ($0.0047$, $214\times$ tighter).

#### Old vs. New Wording & Numbers (Request 2)

| Location / Quantity | Previous Submission (Rev 1) | Revised Submission (Rev 2) |
|---|---|---|
| `Result` 3, `Which open part`, `Comparison` | Claimed "indirect NESS thermometry does not relax the ultra-high-vacuum (UHV) pressure constraint" / "UHV requirements are not relaxed" | Withdrawn; replaced with exact statement that conductance cancellation prevents an order-of-magnitude escape from UHV, while yielding a modest **$2\text{--}3\times$ relaxation** ($p_{\rm NG} > p_{\rm drag}$) for absorption-dominated particles with $\lvert\kappa_T\rvert\,f_{\rm abs} > 0.120$ ($\alpha_M=\alpha_E=1$; plus $1/\alpha_E$ if $\alpha_E < 1$) and tightening when $\lvert\kappa_T\rvert\,f_{\rm abs} < 0.120$ or $f_{\rm abs} \ll 1$ |
| `Sec. 3.4` threshold statement | Stated "Whenever $\lvert\kappa_T\rvert \lesssim 0.3$ or scattering dominates absorption, $p_{\rm NG}$ is comparable to or strictly more stringent than $p_{\rm drag}$" | Replaced with exact threshold $\lvert\kappa_T\rvert\,f_{\rm abs} > \alpha_E / [6(1+\frac{\pi}{8}\alpha_M)] = \mathbf{0.1197}$ ($\alpha_M=\alpha_E=1$) for $p_{\rm NG} > p_{\rm drag}$, explicitly enumerating both the $1.4\text{--}2.8\times$ relaxation rows and the $3\text{--}214\times$ tightening rows |
| Module 4A table & `verify.py` | Only printed $p_{\rm drag}$ and $p_{\rm NG}$ separately | Added explicit $p_{\rm NG}/p_{\rm drag}$ column and exact assertions: Au $0.1\;\mu\text{m}, 300\text{ K}$ ($\mathbf{2.825}$), BB sphere ($\mathbf{2.785}$), SiC $0.1\;\mu\text{m}, 300\text{ K}$ ($\mathbf{2.181}$), SiC $0.5\;\mu\text{m}, 300\text{ K}$ ($\mathbf{1.366}$), SiC $2.0\;\mu\text{m}, 300\text{ K}$ ($\mathbf{0.127}$), SiC $1.0\;\mu\text{m}, 1000\text{ K}$ ($\mathbf{0.0047}$) |

---

## Preserved Summary of Accepted Round 1 Revisions (`pc-intake:revision-1`, 2026-12-29)

All Round 1 revisions remain fully intact in `SOLUTION.md` and `verify.py`:
1. **Explicit Maxwell-consistent diamagnetic trap audit (Sec. 4.2–4.3, `verify.py` Modules 4B–4C):** Proved the exact axisymmetric Maxwell sum rule $\omega_z^2 + 2\omega_r^2 = \frac{3}{2}\kappa_m(B'_0)^2$ ($\omega_z < 17.01\text{ rad/s}$ at $B_0=10\text{ T}$, forcing multi-week $\tau_5 = 221\text{--}519\text{ hr}$ in a $1\text{ cm}$ cavity and withdrawing the previous naive $10\text{ T}$ single-solenoid $5.01\text{ hr}$ claim), and constructed an explicit Maxwell-consistent horizontal Ioffe–Pritchard superconducting magnetic bottle ($G = 400\text{ T/m}$ quadrupole + $7.0\text{ T}$ opposing Biot–Savart end mirrors; $\max|\nabla\cdot\mathbf{B}| = 2.52\times 10^{-8}\text{ T/m}$, $\max|\nabla\times\mathbf{B}| = 7.78\times 10^{-9}\text{ T/m}$; $(\omega_y,\omega_x,\omega_z) = (2.49, 27.18, 29.27)\text{ rad/s}$; $v_{\rm esc} = 0.4934\text{ m/s}$) achieving $\tau(\mathrm{SNR}=5) = 10.26\text{ hr}$ ($65\%\,v_{\rm esc}$) and $6.86\text{ hr}$ ($80\%\,v_{\rm esc}$) with $> 8.6\text{ mm}$ wall clearance over perturbed 3D `DOP853` orbits.
2. **Attribution of Guo et al. (`arXiv:2204.10886`) Eq. (35) (Result 3, Sec. 3.1, Comparison, `verify.py` Module 3A):** Explicitly credited Guo et al. Eq. (35) [arXiv Eq. (2.35)] for $\tilde{r} \sim \ln(y_+)/(\gamma\beta_v) = \operatorname{artanh}(\beta_v)/(\gamma\beta_v)$ in the isotropic resonance limit, and restricted our novelty claim strictly to (a) the convexity/Jensen extension to all passive absorption spectra $\sigma_{\rm abs}(\omega) \ge 0$ and (b) the new closed-form sharp lower bounds for anisotropic dipole polarizations $X$ and $Y,Z$.
