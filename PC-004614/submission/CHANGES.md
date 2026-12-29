# Revision Summary for PC-004614 (Issue #11785)

This revision addresses all three reviewer requests from issue #11785 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py`, and aligns every headline, theorem statement, numerical diagnostic, and literature comparison strictly with what is proved and verified.

---

## Request 1: Withdraw/restate the claim that positive $\mathcal{T}_{\mathrm{nl}}$ requires fore–aft symmetry breaking through leeward separation, and account for $u_{\omega,y}^2$ and $u_{\omega,x}u_{\omega,y}$

### What changed in `SOLUTION.md`
- **Withdrew the erroneous claim everywhere:** Removed the claims in `## Result` (Theorem 4 summary), `## Which open part` (item 3), `## Derivation` (Theorem 4(4) and its proof), `## Verification`, and `## Comparison with known results` asserting that $\mathcal{T}_{\mathrm{nl}} > 0$ requires fore–aft symmetry breaking via leeward separation or that the single-term $-\partial_x u_{\phi,x} u_{\omega,x}^2$ heuristic settles the sign of $\mathbb{E}[\mathcal{T}_{\mathrm{nl}}]$ in the inviscid limit.
- **Restated Theorem 4(4) rigorously with all tensor components retained:**
  - Wrote out the complete 3D deviatoric contraction (eq. (4.8)) and the complete 2D three-term decomposition $\mathcal{T}_{\mathrm{nl}} = \mathcal{T}_{xx} + \mathcal{T}_{yy} + \mathcal{T}_{xy}$ (eq. (4.9)):
    $$\mathcal{T}_{xx} = -\int_\Omega (\partial_x u_{\phi,x}) u_{\omega,x}^2\,dV, \qquad \mathcal{T}_{yy} = +\int_\Omega (\partial_x u_{\phi,x}) u_{\omega,y}^2\,dV, \qquad \mathcal{T}_{xy} = -2\int_\Omega (\partial_y u_{\phi,x}) u_{\omega,x} u_{\omega,y}\,dV.$$
  - Retained only what is strictly proved: (i) isotropic stress cancellation ($\operatorname{tr}(\nabla\mathbf{u}_\phi) = 0$), and (ii) the fore–aft symmetry obstruction on reflection-symmetric walls ($h_\pm(-x,z)=h_\pm(x,z)$) when **all** components of $\mathbb{E}[\mathbf{u}_\omega\otimes\mathbf{u}_\omega]$ are fore–aft symmetric ($\mathbb{E}[\mathcal{T}_{\mathrm{nl}}] \equiv 0$, with each component cancelling individually).
  - Explicitly stated in Theorem 4(4d) that:
    1. Positive $\mathcal{T}_{\mathrm{nl}} > 0$ does **not** require wall-shear reversal / separation at finite $\mathrm{Re}$ (it occurs in attached laminar flow on both asymmetric ratchets and reflection-symmetric sinusoidal walls, and even in linear Stokes flow on asymmetric ratchets).
    2. In the inviscid limit $\nu \to 0$ under (A1)–(A3) and (4.5), non-negativity $\mathbb{E}[\mathcal{T}_{\mathrm{nl}}] = \bar{\varepsilon}_* \ge 0$ follows from the global energy balance (4.6) rather than any single-component sign argument, and whether $\bar{\varepsilon}_* > 0$ persists remains open.

### New computations added in `verify.py` (and reported in `## Verification`)
- **Full $(\mathcal{T}_{xx}, \mathcal{T}_{yy}, \mathcal{T}_{xy})$ decomposition and minimum tangential wall shear $\min\tau_{w,s}$ on both walls:**
  - **Asymmetric ratchet** ($h_-(x) = -1 + 0.18\cos x + 0.09\sin(2x)$, $h_+(x) = +1$):
    - *Stokes ($\mathrm{Re} = 0$, $\nu = 1$):* Forward ratchet $\mathcal{T}_{\mathrm{nl}} = +7.239071\times 10^{-4}$ ($\mathcal{T}_{xx} = -1.424895\times 10^{-3}$, $\mathcal{T}_{yy} = -3.037895\times 10^{-3}$, $\mathcal{T}_{xy} = +5.186696\times 10^{-3}$); mirrored ratchet $h_-(-x)$ yields $\mathcal{T}_{\mathrm{nl}} = -7.239071\times 10^{-4}$ ($|\text{sum}| = 1.67\times 10^{-14}$).
    - *Unseparated NS ($\mathrm{Re} = 1, 20, 100$):* $\min\tau_{w,b} = +3.42027, +0.12095, +0.00355 > 0$ and $\min\tau_{w,t} = +5.22372, +0.26632, +0.05306 > 0$ (no separation), yet $\mathcal{T}_{\mathrm{nl}}/\mathcal{W} = +0.000035, +0.006607, +0.042696$, with $(\mathcal{T}_{xx}, \mathcal{T}_{yy}, \mathcal{T}_{xy})/\mathcal{W} = (+0.000001, -0.000039, +0.000073)$ at $\mathrm{Re}=1$, $(+0.004658, -0.000869, +0.002818)$ at $\mathrm{Re}=20$, and $(+0.031226, -0.005714, +0.017183)$ at $\mathrm{Re}=100$.
    - *Separated NS ($\mathrm{Re} = 250$):* $\min\tau_{w,b} = -0.00328 < 0$, $\min u_x = -0.01361$, $\mathcal{T}_{\mathrm{nl}}/\mathcal{W} = +0.094725$, where $\mathcal{T}_{xx}/\mathcal{W} = +0.063571$ ($+67.1\%$), $\mathcal{T}_{yy}/\mathcal{W} = -0.017028$ ($-18.0\%$, opposing sign), and $\mathcal{T}_{xy}/\mathcal{W} = +0.048182$ ($+50.9\%$).
  - **Fore–aft symmetric sinusoidal channel** ($h_\pm(x) = \pm(1 + 0.18\cos x)$):
    - *Stokes ($\mathrm{Re} = 0$):* $\mathcal{T}_{\mathrm{nl}} = -6.15\times 10^{-15}$ ($\mathcal{T}_{xx}, \mathcal{T}_{yy}, \mathcal{T}_{xy}$ each $\sim 10^{-15}$), verifying reversible fore–aft cancellation.
    - *Attached NS ($\mathrm{Re} = 1, 20, 100, 250$):* Strictly positive wall shear everywhere ($\min\tau_w = +3.93488, +0.17269, +0.01628, +0.00111 > 0$, zero separation), yet inertial advection produces $\mathcal{T}_{\mathrm{nl}}/\mathcal{W} = +0.000027, +0.009090, +0.065523, +0.140131$.
  - **Replaced the synthetic "separation sign law" check** in Verification 3 with an explicit opposing-sign normal-stress check on the same leeward flank ($x = \pi + 0.8$): $\mathcal{T}_{xx}(u_x\text{ only}) = +0.013382$ vs $\mathcal{T}_{yy}(u_y\text{ only}) = -0.013382$ ($|\text{sum}| = 3.99\times 10^{-15}$).

---

## Request 2: Cite Ramos, Rosa & Temam (`arXiv:math-ph/0612043`), clarify what the improved constants add, and compare with optimised background-method bounds / drop `'competitive'`

### What changed in `SOLUTION.md` and `verify.py`
- **Prominent citation of F. Ramos, R. Rosa, and R. Temam (`arXiv:math-ph/0612043`, *Physica D* **237**, 1368–1387, 2008):**
  *(Note: direct inspection of `arXiv:math-ph/0612043` confirms the first author is F. Ramos, Fábio Ramos.)* Cited in `## Result`, `## Derivation` (Theorem 2(B)(5) and its Remark), `## Verification`, `## Sources` (item 3), and `## Comparison with known results` (item 2).
- **Exact normalization and constant match:** Explicitly showed that in the same friction-factor normalization ($h = 2H$, $\mathrm{Re} = Uh/\nu = 2HU_b/\nu$, $C_f = Ph/(L_x U^2) = 2\tau_w/U_b^2 = f_D/4$, laminar Poiseuille $C_f = 12/\mathrm{Re}$, with prescribed uniform pressure gradient in RRT vs fixed bulk flux here), RRT's Theorem 6.3 (eqs. (6.16)–(6.17)) already has the exact constants $2^{5/4}\pi/3^{3/2} = 1.43798874$ (in the mean-velocity lower bound) and $27\sqrt{2}/(8\pi^2) = 0.483603$ ($\approx 0.484$, in the high-$\mathrm{Re}$ skin-friction upper bound), which coincide to machine precision ($< 10^{-14}$ in `verify.py`) with our elementary 3D Wirtinger–Poincaré case.
- **Clarified what Theorem 2(B) and its improved constants add:**
  1. *Fixed-flux wall-strip localization:* RRT bound global mean velocity and dissipation over all of $\Omega$ at prescribed pressure gradient; Theorem 2(B) works at fixed bulk flux and localizes the dissipation integral strictly to vanishing boundary strips $\Omega_{M\delta_*}$ ($M\delta_* = M y^+_*\nu/u_\tau \to 0$) and boundary Radon mass $\bar{\mu}(\partial\Omega)/(A_w U_b^3) \ge C_{\mathrm{wall}}^\infty[p](C_f^*)^{3/2}$.
  2. *Quantitative improvement over RRT's analytical constants:* Improving $\mu_{\mathrm{3D}} I_2$ from $\sqrt{2}/\pi^2 = 0.14328979$ (Wirtinger–Poincaré) to $0.02206660$ (smooth positive dual-peak Laguerre profile $p_{\mathrm{opt}}$) increases $C_{\mathrm{wall}}$ by **$2.5482\times$** ($1.43798874 \to 3.66433703$) and lowers the secondary friction ceiling $C_f^*$ by **$6.4935\times$** ($0.483603 \to 0.074475$, i.e. $f_D^* \le 0.297899$).
- **Dropped `'competitive'` completely** (removed the sole occurrence in the previous Remark after Theorem 2(B)) and added a transparent comparison with directly opened background-method literature:
  - Fantuzzi, Arslan & Wynn (2022, `arXiv:2107.11206`, Table 1), noting that full numerical optimization has been performed for plane Couette flow (Plasting & Kerswell 2003, $\varepsilon \le 0.008553$, 3D-verified at moderate $\mathrm{Re}$ by Rajkotia-Zaheer & Goluskin 2025, `arXiv:2503.04005`), stress-driven shear flow (Fantuzzi & Wynn 2016, `arXiv:1512.05615`), and circular pipe flow (Plasting & Kerswell 2005, cited in Kumar 2020 `arXiv:2009.01322`, Darcy $\lambda \le 0.27$, i.e. Fanning $0.0675$, vs Kumar's analytical straight-pipe bound $27/8 = 3.375$), while Table 1 of `arXiv:2107.11206` records no full numerical optimization yet for pressure-driven plane channel flow. Explicitly stated that our secondary ceiling $C_f^* \le 0.074475$ is not claimed to be optimal or to match full background-method optimizations allowing non-monotonic/overshooting background fields and interior shear.
  - Replaced an uncited offhand mention of Tilgner (2021) in `## Comparison with known results` with the directly opened rough-wall background-method obstruction of Kumar (2020, `arXiv:2009.01322`, Sec. 4 / Fig. 6f).

---

## Request 3: Align headline wording with the theorems — replace `'resolved'` and `'sharp'` where they overstate what is proved

### What changed in `SOLUTION.md`
- **Removed all 3 `'Resolved ...'` labels in `## Which open part`:**
  - Item 1: `*Resolved conditionally...*` $\to$ `*Conditional progress (Theorem 3 + Corollary 2a, under hypotheses (H1)–(H2)):*`
  - Item 2: `*Resolved unconditionally for smooth walls...*` $\to$ `*Unconditional conditional lower bound on smooth walls (Theorem 2(B)) and conditional decomposition on rough walls (Theorem 2(A), Theorem 4 under (A1)–(A3) and (4.5)):*` — explicitly stating that Theorem 2(B) bounds wall dissipation from below **if** a positive defect $C_f^* > 0$ exists, without deciding whether $C_f^* > 0$ persists.
  - Item 3: `*Resolved structurally and quantitatively...*` $\to$ `*Structural and conditional mechanism (Theorems 1, 2, 4, under (A1)–(A3) and (4.5) for the inviscid conclusions):*`
- **Removed overstated `'sharp'` from all headlines and theorem titles** (15 occurrences in the previous `SOLUTION.md` reduced strictly to the single verified statement):
  - Removed `'Sharp'` from Theorem 2's title (`## Result` item 2, `## Derivation` Section 2 & Part (B) heading), `Boundary-Measure Concentration Lower Bound`, `## Verification` Section 1 heading, `## Comparison with known results` item 2, and replaced `"sharp dichotomy"` in `## Which open part` with `"conditional dichotomy"`.
  - Restricted the tightness/attainment statement strictly to **inequality (2.9) at $\mathrm{Re}\to\infty$ for the single profile $p = \mathbf{1}_{[0,1]}$ on the finite strip $[0, 1]$**, explicitly clarifying that it demonstrates tightness of the algebraic inversion of (2.9) for that profile and strip alone—not sharpness over Navier–Stokes solutions or over all test profiles $p$.
- **Explicitly listed conditional hypotheses everywhere rough-wall inviscid conclusions appear:** `(H1)–(H2)` for Theorem 3, `(A1)–(A3)` and `(4.5)` for Theorem 4, and uniform $L^2$ kinetic energy for Corollary 2a.
- **Additional precision & hygiene fixes:**
  - Replaced `C_{\mathrm{wall}}(\Omega)` in Theorem 2(A) with `C_w(\Omega)` to avoid notational collision with `C_{\mathrm{wall}}^{[0,M]}[p]` in Theorem 2(B).
  - Made the construction of $\boldsymbol{\chi} := (L_x Q)^{-1}\mathbf{V}_{\epsilon_0/4} \in C_{c,\sigma}^\infty(\Omega)$ explicit in Lemma 2.1 and Step 3 of Theorem 3 (using $\eta(s) \equiv 0$ near $s=0$).
  - Removed unnecessary uses of `"exact"` on numerical computations and heuristic statements, keeping it only for proved mathematical identities.
  - Updated `## Comparison with known results` item 5 to reference issue #11785.
  - Updated runtime in `## Verification` to match the final `python3 -W error /workspace/submission/PC-004614/verify.py` run (**78.23 s**, exit code `0`, zero warnings).
