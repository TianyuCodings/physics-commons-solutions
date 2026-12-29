# Changes Addressing Peer Review on Issue #11637 (PC-001106)

This document summarizes every revision made to `SOLUTION.md` and `verify.py` in response to the three numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11637`, together with side-by-side old vs. new numbers and verified literature locators.

---

## Reviewer Request 1 — Theorem 1 Resistivity Ceiling, $\omega_\psi\tau_{\rm tr}$ Condition, Compensated $B^2$ Magnetoresistance, and Tang / Wang Discrepancy Factors

> **Reviewer comment:** *The resistivity ceiling $\rho_{\psi,xx} \le h/(2\nu_{\rm eff} e^2)$ in Theorem 1 does not hold as stated, because it replaces $\sigma_{xy}$ by $\nu_{\rm eff} e^2/h$: a Drude Fermi surface has $\rho_{xx} = h/(\nu_{\rm eff} e^2 \omega\tau)$, which exceeds the ceiling for every $\omega\tau < 2$ ($20\times$ at $\omega\tau = 0.1$), so please state and justify the required condition on $\omega\tau$, then revise the ceiling, the compensated $B^2$ magnetoresistance argument and the Tang and Wang discrepancy factors (and the conclusions drawn from them) accordingly.*

### Changes Made (`SOLUTION.md` Result §1, Derivation §1.4–1.5, Table §4.2; `verify.py` §1G)
1. **Explicit $\omega_\psi\tau_{\rm tr}$ condition & revised AM–GM ceiling:**
   - Replaced the unqualified claim $\rho_{\psi,xx} \le h/(2\nu_{\rm eff} e^2)$ with the exact Drude identity $\rho_{\psi,xx}^{\rm Drude} = \frac{h}{\nu_{\rm eff} e^2 x_{\rm tr}}$ ($x_{\rm tr} \equiv \omega_\psi\tau_{\rm tr}$), explicitly stating that the naive high-Hall ceiling holds **if and only if $x_{\rm tr} \ge 2$** (exceeded by $2/x_{\rm tr} = 20\times$ at $x_{\rm tr} = 0.1$).
   - Derived the revised finite-$x_{\rm tr}$ AM–GM bound retaining $\sigma_{\psi,xy} = \frac{\nu_{\rm eff} e^2}{h}\frac{x_{\rm tr}^2}{1 + x_{\rm tr}^2}$:
     $$\rho_{\psi,xx} \le \frac{h}{2\nu_{\rm eff} e^2}\left(1 + \frac{1}{x_{\rm tr}^2}\right).$$
   - Justified the lower bound on $x_{\rm tr}$ from experimental Dingle damping ($x_q = \omega_\psi\tau_q = \pi B/D$) via the exact elastic-scattering inequality $r \equiv \tau_{\rm tr}/\tau_q \ge 1/2$ ($\tau_{\rm tr}^{-1} = \int (1-\cos\theta)W(\theta)\frac{d\theta}{2\pi} \le 2\tau_q^{-1}$ for any $W(\theta) \ge 0$, verified across 100 random kernels in `verify.py`, with $r=1$ isotropic and $r \gg 1$ small-angle/gauge scattering).
2. **$\omega_\psi\tau$-independent SCBA oscillation amplitude ceiling:**
   - Using generalized SCBA valid for arbitrary disorder correlation length $d \ll \ell_B$ and arbitrary $x_{\rm tr}$ (Dmitriev, Mirlin, Polyakov & Zudov, *Rev. Mod. Phys.* **84**, 1709 (2012), `arXiv:1111.2176`, Sec. II.C.1), proved that $x_{\rm tr}$ cancels identically from $\Delta\rho_{\psi,xx}/\rho_{\psi,0} = 2\langle\delta\tilde{\nu}\rangle$ (verified to $1.59\times 10^{-9}$ across $x_{\rm tr} \in [0.05, 50]$), yielding an **$\omega_\psi\tau$-free oscillation ceiling** across all $x_q > 0$:
     $$\Delta\rho_{\psi,xx}^{\rm p\text{-}p} = \frac{8 R_T(z_1)\,e^{-\pi/x_q}}{r\,x_q}\frac{h}{\nu_{\rm eff} e^2} \le \frac{8}{\pi e\,r}\frac{h}{\nu_{\rm eff} e^2} = \frac{0.9368}{r}\frac{h}{\nu_{\rm eff} e^2}.$$
   - Explicitly checked the reviewer's dirty benchmark ($x_{\rm tr} = 0.1$): although background $\rho_{\psi,0} = 10\,h/(\nu_{\rm eff} e^2)$, exponential Dingle damping $R_D \le e^{-5\pi} = 1.51\times 10^{-7}$ suppresses $\Delta\rho_{\psi,xx}^{\rm p\text{-}p} \le 1.21\times 10^{-5}\,h/(\nu_{\rm eff} e^2)$ ($r=1/2$) and $\le 1.82\times 10^{-12}\,h/(\nu_{\rm eff} e^2)$ ($r=1$).
   - Computed full nonlinear $T=0$ SCBA global maxima across overlapping Lorentzian and separated Ando-semicircle LLs: $0.8513$ ($r=1$), $1.1848$ ($r=1/2$), and $0.5408$ ($r=2$) in units of $h/(\nu_{\rm eff} e^2)$. Explicitly noted $O(1)$ aspect-ratio ($L/W$) and mass-anisotropy ($\sqrt{m_x/m_y}$) caveats.
3. **Revised two-branch compensated $B^2$-MR argument & nuanced Tang/Wang conclusions:**
   - Explicitly analyzed both branches of $\rho_{\psi,xx}^{\rm comp}(\tilde{\nu}) = \frac{h}{2\nu_p e^2}(x_{\rm tr}^{-1} + x_{\rm tr}/\tilde{\nu}^2)$, proving that the dirty $x_{\rm tr}^{-1}$ term carries zero leading-order DOS oscillation in SCBA (and is Dingle-capped even without cancellation), so large $\Delta\rho_{\psi,xx}^{\rm comp,p\text{-}p} = \frac{4 h}{\nu_p e^2} x_{\rm tr} R_T R_D$ strictly requires the clean $+B^2$-MR branch ($x_{\rm tr} \gg 1$) and forces the **$g_{\rm deg}$-independent** bound $\rho_{\psi,xx}^{\rm comp,bg} \ge \Delta\rho_{\rm obs}/(8 R_T R_D)$.
   - **Revised conclusion for Tang D1 (compensated):** Because SCBA gives $\rho_{\psi,xx}^{\rm comp,bg} \ge 60.2\ \mathrm{k}\Omega$ at $6\ \mathrm{T}$ rising to $107.0\ \mathrm{k}\Omega$ at $8\ \mathrm{T}$ (or $\ge 40.7\ \mathrm{k}\Omega$ at $8\ \mathrm{T}$ alone)—which is *smaller* than Tang D1's $490\text{–}730\ \mathrm{k}\Omega$ total resistance—we revised the claim to note that **$R_{xx}$ alone does not violate $\rho_\varphi \ge 0$ in a compensated Tang D1 model** if a finely tuned negative chargon MR ($\Delta\rho_\varphi \lesssim -347\ \mathrm{k}\Omega$) masks the $+B^2$ rise. The decisive falsification of a compensated neutral FS in Tang D1 instead comes from Theorem 1's Seebeck ($43.4\times\text{–}108.4\times$, tightened by $e$-$h$ cancellation) and $L_{12}$ ($30.4\times\text{–}38.0\times$) ceilings.
   - **Revised conclusion for Wang #1 (compensated):** SCBA requires $x_{\rm tr} \ge 1.54\times 10^5$ ($g=1$, $\tau_{\rm tr}/\tau_q \ge 1.81\times 10^5$) and a $g_{\rm deg}$-independent $\rho_{\psi,xx}^{\rm comp,bg} \ge 326.7\ \mathrm{M}\Omega > 120\ \mathrm{M}\Omega$ total measured resistance, **violating Ioffe–Larkin positivity $\rho_\varphi \ge 0$** even with arbitrary negative chargon MR (and even an unphysical $100\%$ modulation requires $x_{\rm tr} \ge 1.41\times 10^4$ and a $+30.0\ \mathrm{M}\Omega$ rise).

### Old vs. New Discrepancy Factors

| Quantity / Device | Previous Submission | Revised Submission |
|---|---|---|
| Uncompensated ceiling | $\rho_{\psi,xx} \le \frac{h}{2\nu_{\rm eff} e^2}$ (unqualified) | Drude holds iff $x_{\rm tr} \ge 2$; revised AM–GM $\frac{h}{2\nu_{\rm eff} e^2}(1+x_{\rm tr}^{-2})$; $\omega_\psi\tau$-free SCBA $\Delta\rho^{\rm p\text{-}p} \le \frac{0.9368}{r}\frac{h}{\nu_{\rm eff} e^2}$ ($r \ge 1/2$) |
| Tang D1 ($6\text{–}8\ \mathrm{T}$, uncomp., $r=1$) | $0.694\text{–}1.850\ \mathrm{k}\Omega$ ($54\times\text{–}144\times$) | Revised AM–GM: $0.867\text{–}2.111\ \mathrm{k}\Omega$ (**$47.4\times\text{–}115.3\times$**); $\omega_\psi\tau$-free SCBA: $1.300\text{–}3.467\ \mathrm{k}\Omega$ (**$28.8\times\text{–}76.9\times$**); NL SCBA: **$31.7\times\text{–}84.6\times$** |
| Tang D1 ($6\text{–}8\ \mathrm{T}$, uncomp., worst-case $r=1/2$) | *(not computed)* | Revised AM–GM: $1.388\text{–}2.891\ \mathrm{k}\Omega$ (**$34.6\times\text{–}72.1\times$**); $\omega_\psi\tau$-free SCBA: $2.600\text{–}6.934\ \mathrm{k}\Omega$ (**$14.4\times\text{–}38.5\times$**); NL SCBA: **$22.8\times\text{–}60.8\times$** |
| Tang D1 (compensated, $g=1/2$) | $x_{\rm tr} \ge 72.1$, $+B^2 \ge +100\ \mathrm{k}\Omega$ (claimed direct MR contradiction) | SCBA ($6\ \mathrm{T}, R_D=0.2079$): $x_{\rm tr} \ge 43.3/86.7$, $\rho_{\psi}^{\rm bg} \ge 60.2 \to 107.0\ \mathrm{k}\Omega$ ($8\ \mathrm{T}$ alone: $\ge 40.7\ \mathrm{k}\Omega$). Does **not** violate $\rho_\varphi \ge 0$ if $\Delta\rho_\varphi \lesssim -347\ \mathrm{k}\Omega$; falsified decisively by Seebeck/$L_{12}$ ceilings |
| Wang #1 ($8\ \mathrm{T}$, $x_q = 0.852 < 2$, uncomp., $r=1$) | $1.062\text{–}2.125\ \mathrm{k}\Omega$ ($2.82\times 10^4\text{–}5.65\times 10^4\times$) | Revised AM–GM: $2.526\text{–}5.052\ \mathrm{k}\Omega$ (**$1.19\times 10^4\text{–}2.38\times 10^4\times$**); measured-$R_D$ SdH ($R_D=0.02503, R_T=0.9170$): $0.458\text{–}0.916\ \mathrm{k}\Omega$ (**$6.55\times 10^4\text{–}1.31\times 10^5\times$**); $\omega_\psi\tau$-free SCBA: **$1.51\times 10^4\text{–}3.01\times 10^4\times$** |
| Wang #1 ($8\ \mathrm{T}$, uncomp., worst-case $r=1/2$) | *(not computed)* | Revised AM–GM: $6.916\text{–}13.833\ \mathrm{k}\Omega$ (**$4.34\times 10^3\text{–}8.68\times 10^3\times$**); measured-$R_D$ SdH: $0.916\text{–}1.832\ \mathrm{k}\Omega$ (**$3.28\times 10^4\text{–}6.55\times 10^4\times$**); $\omega_\psi\tau$-free SCBA: **$7.54\times 10^3\text{–}1.51\times 10^4\times$** |
| Wang #1 (compensated, $g=1$) | $x_{\rm tr} \ge 2.82\times 10^4$, $+B^2 \ge +60\ \mathrm{M}\Omega$ | SCBA: $x_{\rm tr} \ge 1.54\times 10^5$ ($\tau_{\rm tr}/\tau_q \ge 1.81\times 10^5$), $g$-independent $\rho_{\psi}^{\rm bg} \ge \mathbf{326.7\ \mathrm{M}\Omega} > 120\ \mathrm{M}\Omega$ total (**violates $\rho_\varphi \ge 0$**); even $100\%$ mod needs $x_{\rm tr} \ge 1.41\times 10^4$ and $+30.0\ \mathrm{M}\Omega$ |

---

## Reviewer Request 2 — Theorem 2 Jump-Field Formula, $D/B = \sqrt{2}$ Sign Reversal, and Sodemann *et al.* (`arXiv:1708.06354`) Equation Numbers

> **Reviewer comment:** *The Theorem 2 jump-field formula is not exact for your stated free energy, since the local minima are not exactly at $u = 1/p$ (direct minimisation at $T = 0, D = 0, \lambda = 0.05, p = 1$ gives $u_B = 0.676$ against $0.713$ from the formula), so please present it and the $D/B = \sqrt{2}$ sign reversal as approximations with a stated range of validity or derive them exactly, and replace the Sodemann et al. equation numbers (308), (346), (405), (430) and (779), which do not exist in arXiv:1708.06354, with correct locators.*

### Changes Made (`SOLUTION.md` Result §2, Derivation §2.1–2.2, Sources #11; `verify.py` §2B, §2D)
1. **Exact closed-form $T = 0, D_0 = 0$ jump-field derivation:**
   - Evaluated the SCS Eq. (26) Fourier series at $T = 0, D_0 = 0$ as the exact periodic quadratic $\mathcal{F}_p(u; u_B) = \frac{1}{2}A_p u^2 - (u_B + 12\lambda p)u + \frac{1}{2}u_B^2 + 6\lambda$ ($A_p \equiv 1 - \lambda + 12\lambda p^2$) on $u \in [(p+\frac{1}{2})^{-1}, (p-\frac{1}{2})^{-1}]$.
   - Found the exact shifted interior minima $u_p^*(u_B) = (u_B + 12\lambda p)/A_p$ (strictly inside $(1/(p+1/2), 1/p)$ for all $\lambda \in (0,1), p \ge 1$) and solved $\mathcal{F}_p(u_p^*) = \mathcal{F}_{p+1}(u_{p+1}^*)$ in closed form:
     $$u_B^{(p),\,\text{exact}}(T=0, D_0=0) = \frac{\sqrt{A_p A_{p+1}} - 12\lambda p(p+1) + (1-\lambda)}{2p + 1}.$$
   - Verified the reviewer's test case ($T=0, D_0=0, \lambda=0.05, p=1$): $u_B^{(1),\,\text{exact}} = \mathbf{0.676235}$ (with $u_1^* = 0.8234, u_2^* = 0.5601$, matching direct Fourier minimization $0.676235$) vs. old fixed-minimum approximation $\mathbf{0.712500}$ ($5.363\%$ error), plus the exact leading strong-pinning asymptotic error $-\frac{(1-\lambda)^2}{96\lambda}\frac{2p+1}{p^3(p+1)^3}$ ($< 0.05\%$ by $p=5$).
2. **Finite-$D_0$ jump-field formula and $D/B = \sqrt{2}$ sign reversal reframed as controlled approximations with stated validity ranges:**
   - Stated $u_B^{(p)} \approx \frac{u_p + u_{p+1}}{2} - \lambda\frac{\Phi(u_p)-\Phi(u_{p+1})}{u_p-u_{p+1}}$ explicitly as a **strong-pinning approximation** valid for dimensionless well curvature $\kappa_p \equiv 24\lambda p^2\frac{R_D(u_p)}{1+R_D(u_p)} \gg 1$ (relative error $O(\kappa_p^{-1})$; verified $< 0.1\%$ throughout Wang #1's pinned regime $D_0 = 0.607, p=6\text{–}8, \lambda \in [0.3, 0.8]$ where $\kappa_p \in [3.56, 17.65]$).
   - Stated $D/B \approx \sqrt{2} = 1.4142$ explicitly as the **single-harmonic ($k=1$), weak-$\lambda$, continuum, strong-pinning** estimate, and added the complete threshold hierarchy verified numerically:
     - Single-harmonic ($k=1$), $O(\lambda)$: $(D/B)_c = \sqrt{2} = \mathbf{1.4142}$
     - All-harmonic ($k \ge 1$), $O(\lambda)$: $(D/b)_c = \mathbf{1.5216}$ ($R_D = 0.2184$)
     - Finite-$\lambda$ continuum all-harmonic $\Phi$ ($\lambda = 0.1, 0.3, 0.5, 0.7$): $(D/B)_c = \mathbf{1.5368, 1.5743, 1.6268, 1.7096}$
     - Direct full minimization at $p = 20$ ($\lambda = 0.1, 0.3, 0.5, 0.7$): $(D/B)_c = \mathbf{1.5530, 1.5789, 1.6290, 1.7107}$ ($< 1.1\%$ from continuum all-harmonic $\Phi$).
     - Wang #1 ($D/B \in [3.54, 5.65]$) sits $> 2\times$ above every threshold.
   - Also qualified $\lambda_{\min}(B, T)$ as the **semiclassical ($F_{\rm high}/B \gg 1$) leading-order** concavity threshold (verified within $2.54\%\text{–}4.11\%$ of numerical $-\partial^2\mathcal{F}_{\rm osc}/\partial u^2$ at the barrier) and replaced "Exact $m^*(B)/B$ constancy" with "Near-constancy of $m^*(B)/B$ ($\mathrm{CV} = 2.48\%$)".
3. **Corrected Sodemann, Chowdhury & Senthil (`arXiv:1708.06354`, compiled PDF v1) equation locators** *(the previous submission had erroneously cited `.tex` source line numbers)*:

| Erroneous Locator (Previous) | Verified Locator in `arXiv:1708.06354` (Compiled PDF) | Content |
|---|---|---|
| Eq. `(308)` | **Eq. (22)** (Sec. III C, p. 6) | Smooth 2D free energy $f = f_0(B) + \frac{\chi_\psi}{2}b^2 + \frac{\chi_\varphi}{2}(B-b)^2$ |
| Eq. `(346)` | **Eq. (26)** (Sec. III D, p. 7) | Finite-$T$ oscillatory 2D free energy $f_{\rm osc}(b, T)$ |
| Eqs. `(377)–(380)` | **Eq. (30)** (Sec. III D, p. 7) | Low-$T$ pinned 2D oscillation period $\Delta(1/B)$ |
| Eq. `(405)` | **Eq. (33)** (Sec. III D, p. 8) | High-$T$ unpinned 2D oscillation period $\Delta(1/B) = 2\pi\alpha/S_\perp$ |
| Eq. `(430)` | **Eqs. (29) and (36)** (Sec. III D, pp. 7–8) | Low-$T$ magnetization jump $\delta M_{\rm osc} \propto B^2$ (Eq. (29)) & $T$-crossover interpolation (Eq. (36)) |
| Eq. `(779)` | **Eqs. (65)–(68)** (Sec. V, pp. 15–16) | Ioffe–Larkin $\rho = \rho_\psi + \rho_\varphi$ (Eq. (65)) & resistivity oscillation amplitude (Eq. (68)) |
| *(added)* | **Eq. (50)** (Sec. IV A, p. 11) & **Table I** (p. 16) | Dingle factor $e^{-2\pi m_\perp/(b\tau_{\rm imp})}$ & 2D/3D period/amplitude summary |

---

## Reviewer Request 3 — Theorem 1 High-$T$ Entropy-Term Bound and Arbitrary-Hall-Angle Seebeck Ceiling with Energy-Dependent $\sigma_{\psi,xy}(E)$

> **Reviewer comment:** *Please restrict or prove two further Theorem 1 statements: the entropy-term bound $\ln 2/(F/B)$ fails at high temperature (the Sommerfeld value $z_1 k_B/(6 F/B)$ exceeds it for $z_1 > 4.16$), and the extension of the Seebeck ceiling to arbitrary Hall angle omits the $\alpha_{xy}$ that comes from an energy-dependent $\sigma_{xy}(E)$, so the conditions on $\sigma_{xy}(E)$ under which it holds need to be stated and shown.*

### Changes Made (`SOLUTION.md` Result §1, Derivation §1.2–1.3, Table §4.2; `verify.py` §1E)
1. **3A — Exact all-temperature variational entropy bounds $\mathcal{H}_{\max}(z_1)$ and $\mathcal{H}_{\rm osc}(z_1)$:**
   - Replaced the low-$T$-only bound $\frac{\ln 2}{F/B}\frac{k_B}{e}$ with the exact all-temperature periodic entropy kernel $H_u(\xi) = \sum_{n\in\mathbb{Z}} h(f(\xi + nu)) = \frac{z_1}{6} + \sum_{p=1}^\infty \frac{-R_T'(pz_1)}{p}\cos(2\pi p\xi/u)$ (Poisson identity verified to $3.33\times 10^{-16}$).
   - Proved via a one-line Riemann-sum bound that for **all** $z_1 > 0$ (within $k_B T \ll E_F$),
     $$0 \le \frac{s_\psi}{|e|n_\psi} \le \frac{k_B}{e}\frac{\mathcal{H}_{\max}(z_1)}{F_\psi/b}, \qquad \max\!\left(\ln 2,\,\frac{z_1}{6}\right) < \mathcal{H}_{\max}(z_1) < \ln 2 + \frac{z_1}{6},$$
     explicitly confirming that $\ln 2/(F_\psi/b)$ applies only at $z_1 \ll 1$ and is overtaken by the non-oscillatory Sommerfeld DC baseline $z_1/(6 F_\psi/b)$ at $z_1 = 6\ln 2 = \mathbf{4.1589}$.
   - Simultaneously proved that the **oscillatory** peak-to-valley entropy excursion satisfies
     $$\Delta S_{\psi,xx}^{\rm ent,osc} \le \frac{k_B}{e}\frac{\mathcal{H}_{\rm osc}(z_1)}{F_\psi/b} < \frac{\ln 2}{F_\psi/b}\frac{k_B}{e} \qquad \text{for ALL } z_1 > 0.$$
   - Old vs. new Tang D1 ($F/B = 6.975$) entropy bounds:
     - Previous: flat $\le 8.56\ \mu\mathrm{V/K}$ (stated without $z_1$ restriction).
     - Revised total $S_{\rm ent}^{\max}$: **$8.56\ \mu\mathrm{V/K}$** ($z_1=1$), **$8.58\ \mu\mathrm{V/K}$** ($z_1=2$), **$8.82\ \mu\mathrm{V/K}$** ($z_1=3$), **$9.81\ \mu\mathrm{V/K}$** ($z_1=4.159$), **$12.66\ \mu\mathrm{V/K}$** ($z_1=6$), **$20.60\ \mu\mathrm{V/K}$** ($z_1=10$).
     - Revised oscillatory $\Delta S_{\rm ent}^{\rm osc}$: **$8.55\ \mu\mathrm{V/K}$** ($z_1=1$), **$7.53\ \mu\mathrm{V/K}$** ($z_1=2$), **$4.99\ \mu\mathrm{V/K}$** ($z_1=3$), **$2.44\ \mu\mathrm{V/K}$** ($z_1=4.159$), **$0.61\ \mu\mathrm{V/K}$** ($z_1=6$), **$0.02\ \mu\mathrm{V/K}$** ($z_1=10$).
2. **3B — Arbitrary Hall angle retaining $\alpha_{\psi,xy}$ with explicit conditions on $\sigma_{\psi,xy}(E)$ and necessity counterexample:**
   - Derived the exact isotropic $2\times 2$ identities retaining $\alpha_{\psi,xy} = -\frac{1}{eT}\int (-\partial f/\partial E)(E-\mu)\sigma_{\psi,xy}(E)\,dE$:
     $$S_{\psi,xx} = \cos^2\theta_H\,S_{xx}^{(0)} + \sin^2\theta_H\,S_{xy}^{(0)}, \qquad \|\hat{S}_\psi\|_{\rm op} = \sqrt{\cos^2\theta_H\,(S_{xx}^{(0)})^2 + \sin^2\theta_H\,(S_{xy}^{(0)})^2} \le \max\!\left(|S_{xx}^{(0)}|, |S_{xy}^{(0)}|\right)$$
     (verified across 100 random trials to $3.55\times 10^{-15}$).
   - Stated and proved/verified four explicit conditions on $\sigma_{\psi,xy}(E)$:
     - **(a) Constant $\sigma_{\psi,xy}(E)$** ($\alpha_{\psi,xy} = 0$): $\|\hat{S}_\psi\|_{\rm op} \le \frac{k_B}{e}\mathcal{M}_{\rm univ}(z_1)$.
     - **(b) Fixed-sign $\hbar\omega_\psi$-periodic $\sigma_{\psi,xy}(E)$**: $|S_{xy}^{(0)}| \le \frac{k_B}{e}\mathcal{M}_{\rm univ}(z_1) \implies \|\hat{S}_\psi\|_{\rm op} \le \frac{k_B}{e}\mathcal{M}_{\rm univ}(z_1)$ for all $\theta_H$ (verified on 100 random pairs).
     - **(c) Monotone Landau staircase $\sigma_{\psi,xy}(E) = \frac{e}{b}\int_0^E \mathcal{N}(E')\,dE'$** (Smrčka–Středa / Jonson–Girvin collisionless regime): IBP gives $\alpha_{\psi,xy} = +s_\psi/b \ge 0$ (verified to $1.35\times 10^{-12}$), yielding $\|\hat{S}_\psi\|_{\rm op} \le \frac{k_B}{e}\max\!\left(\mathcal{M}_{\rm univ}(z_1), \frac{\mathcal{H}_{\max}(z_1)}{F_\psi/b}\right)$ while sign-reversing excursions of $S_{\psi,xx}$ still strictly obey $|S_{\psi,xx}^{\rm rev}| \le \frac{k_B}{e}\mathcal{M}_{\rm univ}(z_1)$.
     - **(d) Finite-$\omega_\psi\tau_{\rm tr}$ SCBA $\sigma_{\psi,xy}(E)$** (retaining $v(E)^2 \propto E$, preserving Sondheimer cancellation as $R_D \to 0$): numerical sweep across $z_1, r, x_q, \phi_0$ confirms $\|\hat{S}_\psi\|_{\rm op} \le \frac{k_B}{e}\max(\mathcal{M}_{\rm univ}(z_1), \mathcal{H}_{\max}(z_1)/(F_\psi/b))$ (max ratio $0.8572$).
   - **Necessity counterexample:** Showed explicitly that a sign-changing $\sigma_{\psi,xy}(E) = A\operatorname{sgn}(E-\mu)$ ($\sigma_{\psi,xx} = 1$) yields $\langle\sigma_{\psi,xy}\rangle = 0$ and $\|\hat{S}_\psi\|_{\rm op} = |S_{\psi,xy}| = 2\ln(2)\,A\,(k_B/e)$ ($13.8628\,k_B/e$ at $A=10 > \mathcal{M}_{\rm univ}(1.5) = 4.4578\,k_B/e$), proving that an explicit sign/monotonicity/SCBA condition on $\sigma_{\psi,xy}(E)$ is required.

---

## Additional Citation & Precision Fixes
- Corrected `arXiv:2501.07471` first author from `L. Chen et al.` to **K.-W. Chen *et al.*** (*Phys. Rev. Lett.* **135**, 156501 (2025)).
- Added **I. A. Dmitriev, A. D. Mirlin, D. G. Polyakov, and M. A. Zudov**, *Rev. Mod. Phys.* **84**, 1709–1763 (2012), `arXiv:1111.2176` (Sec. II.C.1) to `## Sources`.
- Added verified *Nature Materials* **25** (2026) DOIs for Nguyen *et al.* (`10.1038/s41563-025-02334-3`) and Qi *et al.* (`10.1038/s41563-025-02316-5`).
- Audited all occurrences of "exact", "first-principles", and "definitive" in `SOLUTION.md`, restricting "exact" strictly to mathematically proved identities.
