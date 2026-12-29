# Revision Summary for PC-000461 (Issue #11562)

This revision addresses both numbered reviewer requests on GitHub Issue #11562 (`OpenRSI-Foundation/physics-commons`), narrows claims where independent data do not establish the model's assumptions, fixes the algebraic error in the 2TNATA stiffness argument, improves the 2D ES–Burin grid so $y = 10^{-3}$ sits exactly on the quadrature grid, and updates `verify.py` so every figure in `SOLUTION.md` and this changelog is reproduced automatically.

---

## Response to Reviewer Request 1 (Preparation Dependence, Independent Determination of $\Xi$, and 2TNATA Algebra)

**Reviewer critique:**
> Either determine $\Xi$ for amber, 2TNATA, $a$-Si, and $a$-Si:H (and their reference glasses) from data independent of the loss being explained, or withdraw the claim that the model explains or reproduces their preparation dependence and present these cases as illustrations with assumed values. Specifically, previous `verify.py` Section 7 assigned endpoints by hand (`5 -> 3`, `2 -> 1`, `2 -> 0.002`), and the stated 2TNATA basis ("15 to 40% fewer excitations plus stiffening") does not give `2 -> 1` under the model formula because $F_{\max} = \sqrt{10}\,E_{\rm el}$ makes stiffness cancel from $\Xi$ at fixed $e_{\rm bare}$; moving $\Xi$ from `2` to `1.7` or `1.2` gives only a $\sim 4\text{–}12\%$ drop.

**Audit of independent experimental data:**
We downloaded and audited the primary experimental papers for all four systems (recorded in `work/PC-000461/literature.md`):
- **110-Myr amber** (Pérez-Castañeda et al., *PRL* **112**, 165901, 2014, `arXiv:1405.5438`): measured low-$T$ specific heat $C_p(T)$ down to $0.07\text{ K}$ (not acoustic $Q^{-1}$), mass density ($+1.9\%$), Brillouin sound velocities ($v_L +1.9\%$, $v_T +2.4\%$, $\eta$ from $0.2625$ to $0.2652$), and boson peak height ($(C_p/T^3)_{\rm BP}$ $-21.8\%$; excess above Debye $-27.8\%$). Neither total bare double-well density $n_0$ nor $e_{\rm bare}$ is measured independently.
- **Ultrastable 2TNATA** (Metcalf et al., *PRM* **9**, 125601, 2025): the reported $15\%\text{–}40\%$ excitation reduction comes from barrier-height analysis of the internal friction data itself (average $25\%$ drop to $C \approx 6.8\times 10^{-4}$), not an independent measurement of total bare $n_0$ or $e_{\rm bare}$.
- **Evaporated $a$-Si & HWCVD $a$-Si:H** (Queen et al., *PRL* 2013; *JNCS* **426**, 19, 2015, `arXiv:1506.04284`; Liu et al., *PRL* 1997, 2014): independent structural probes ($n_{\rm Si}$ deficit shrinking $\sim 3\times$, ESR dangling bonds $-23\%$, excess $T^3$ specific heat $c_{\rm ex}$ dropping $5\text{–}10\times$) do not determine total bare $n_0$, $e_{\rm bare}$, or $\Xi$ independently of $Q_0^{-1}$ ($94\times$ drop in Table 2 from $45^\circ\text{C}$ to $400^\circ\text{C}$; $>200\times$ in HWCVD $a$-Si:H).

**Changes made:**
1. **Withdrew the preparation-dependence reproduction claim:** Removed from `## Result`, `## Which open part`, `## Verification`, and `## Comparison with known results` every claim that the model explains, predicts, or reproduces the experimental preparation dependence of amber, 2TNATA, $a$-Si, or $a$-Si:H. Removed the hand-picked endpoint assertions (`5 -> 3`, `2 -> 1`, `2 -> 0.002`) as model tests from `verify.py` Section 7.
2. **Corrected the 2TNATA stiffness algebra and verified exact stiffness cancellation:** Added an explicit algebraic proof in `## Derivation` Section 3 and a numerical assertion in `verify.py` Section 7 (`rel diff = 0.00e+00` when scaling $G = \rho v_t^2$ by $1.15\times$ or $2.00\times$) showing that under $F_{\max} = \sqrt{10}\,E_{\rm el}$, macroscopic shear stiffness cancels identically from $\Xi = \frac{\sqrt{10}\,c_L(\eta,\alpha_{\rm iso})}{3 e_{\rm bare}}\phi_{\rm def}$ at fixed $e_{\rm bare}$, $\eta$, and $\phi_{\rm def}$. Corrected the assumed-$\Xi$ 2TNATA illustration:
   - **Old (withdrawn):** hand-picked $\Xi: 2 \to 1$ (`-50%`), drop **`17.8%`** (`17.87%` on the converged grid), claimed "consistent with the average 25% drop".
   - **New (corrected illustration):** starting from assumed $\Xi_{\rm ref} = 2.0$, a $15\%\text{–}40\%$ drop in $\phi_{\rm def}$ yields $\Xi \in [1.2, 1.7]$, reducing $Q_0^{-1}$ by only **`3.46%` to `12.45%`** at fixed $y = 10^{-3}$, or **`2.70%–2.72%` to `10.23%–10.34%`** at physical energy scaling $y_{\rm phys}(\Xi) = E_{\rm th}/(2\Xi e_{\rm bare} F_{\max})$ for $e_{\rm bare}\in[0.02, 0.05]$.
3. **Proved and verified the sublinearity bound and inverse constraints:** Added the proof and numerical table in `## Derivation` Section 4 and `verify.py` Section 7 showing $0 < d\ln\Phi/d\ln\Xi < 1$ everywhere (`0.0526` at $\Xi=5$, `0.1978` at $\Xi=2$, `0.3749` at $\Xi=1$, `0.8329` at $\Xi=0.1$). Consequently, a $15\%$ drop in $\Xi$ can *never* give a $25\%$ drop in $Q_0^{-1}$ at any $\Xi$, and a $40\%$ drop in $\Xi$ gives a $25\%$ drop in $Q_0^{-1}$ only if **$\Xi_{\rm ref} = 0.614$** (fixed $y = 10^{-3}$) or **`0.527–0.548`** (physical $y_{\rm phys}$)—inside the crossover regime $\Xi < 1$.
4. **Reframed amber, $a$-Si, and $a$-Si:H explicitly as assumed-$\Xi$ illustrations / inverse constraints:**
   - **Amber illustration (assumed $\Xi_{\rm ref} = 5.0$):** noted explicitly that Pérez-Castañeda et al. (2014) measured specific heat rather than $Q^{-1}$; a $-28\%$ shift matching the excess boson peak drop (`5.0 -> 3.6`) gives `2.27%` (fixed $y$) / `0.90%` (physical $y_{\rm phys}$), and a $-40\%$ shift (`5.0 -> 3.0`) gives `4.09%` (fixed $y$) / `1.95%` (physical $y_{\rm phys}$).
   - **$a$-Si / $a$-Si:H inverse constraints:** instead of claiming `2 -> 0.002` (`214x`) tests the theory, tabulated the inverse $\Xi_{\rm fin}$ required for $94\times$ (Queen et al. 2015 Table 2) and $200\times$ (Liu et al. 1997): from assumed $\Xi_{\rm ref} = 2.0$, $\Xi_{\rm fin} = 0.0046$ (`435x` drop) and `0.0021` (`932x` drop); from assumed $\Xi_{\rm ref} = 0.5$, $\Xi_{\rm fin} = 0.0027$ (`184x` drop) and `0.0013` (`393x` drop).
5. **Isolated and strengthened the genuinely $\Xi$-independent comparison ($n_0^{\rm SH}/\bar{P}^{\rm IF}$):** Retained and explicitly distinguished the one comparison with experiment that does *not* require knowing $\Xi$: across a $50{,}000\times$ sweep in $\Xi$ ($Q_0^{-1}$ dropping `245.1x`), $n_0^{\rm SH}/\bar{P}^{\rm IF}$ in $a$-SiO$_2$ ($t_{\rm meas}=10\text{ s}$) varies by only `0.093%` (`[10.5177, 10.5274]`, fixed $y$) and `0.092%` (`[10.5179, 10.5276]`, physical $y_{\rm phys}$). Added a direct check at Queen et al. (2015)'s actual $a$-Si measurement timescales ($\tau_{\rm SH} = 1\text{ ms}$, $f_{\rm DPO} = 5500\text{ Hz}$), giving `7.408–7.587` (`1 K`, spread `2.39%`) to `8.898–9.221` (`2 K`, spread `3.56%`) for Section 5 $a$-Si($50^\circ$C) and `7.596–7.789` (`1 K`, spread `2.51%`) to `9.107–9.450` (`2 K`, spread `3.69%`) for Queen et al. Tables 1–2 $45^\circ$C film parameters, matching their empirical factor $\approx 8$.

---

## Response to Reviewer Request 2 (Justification of $\Xi \gg 1$ and Required Bare Density $\phi_{\rm def} = n_0 a_{\rm eff}^3$)

**Reviewer critique:**
> Justify that ordinary melt-quenched glasses are really in the $\Xi \gg 1$ regime assumed for the plateau table: by the model's own formula, with the $a$-SiO$_2$ inputs and $e_{\rm bare} = 0.02\text{–}0.05$, $\Xi = 3\text{–}5$ already requires $\sim 0.13\text{–}0.56$ double-well centers per atom ($n_0 a_{\rm eff}^3$). Either support such a density with independent evidence or state it clearly as an unverified assumption and narrow the universality claim accordingly.

**Audit of the model's implied density and independent atomistic literature:**
We verified the reviewer's calculation directly across all seven benchmark glasses in `verify.py` Section 5b and audited primary atomistic double-well / quasilocalized-excitation (QLE) and disordered-crystal studies:
- **Model requirement:** For $a$-SiO$_2$, $a_{\rm eff}^3 = 15.16\,\text{\AA}^3$ vs $V_{\rm atom} = 15.12\,\text{\AA}^3$ (ratio `1.003`; across all 7 glasses, $a_{\rm eff}^3/V_{\rm atom} \in [0.97, 1.02]$ and `1.86` per heavy atom for IMC). With $F_{\max} = \sqrt{10}\,E_{\rm el}$ and $e_{\rm bare}\in[0.02, 0.05]$, $\phi_c = (n_0 a_{\rm eff}^3)_{\Xi=1} \in [0.0447, 0.1118]$ per atom in $a$-SiO$_2$ (`[0.037, 0.112]` across all 7 glasses), so **$\Xi = 3\text{–}5$ requires $\phi_{\rm def} \in [0.134, 0.559]$ per atom in $a$-SiO$_2$** (`[0.111, 0.559]` across all 7 glasses)—matching the reviewer's `0.13–0.56` per atom.
- **Independent atomistic structural-glass evidence does NOT support $\phi_{\rm def} \in [0.13, 0.56]$ per atom:**
  - Reinisch & Heuer (*PRL* 2005; *JPCB* 2006, `cond-mat/0609693`): BKS $a$-SiO$_2$ has $1.4\times 10^{-3}$ defect-free DWPs per SiO$_4$ ($\approx 4.7\times 10^{-4}$/atom for $V \lesssim 1000\text{ K}, \Delta < 1500\text{ K}$) with participation ratio $R^S = 24\text{–}31$ atoms (consistent with Damart & Rodney, *PRB* **97**, 014201, 2018); BMLJ has $8.8\times 10^{-3}$/atom ($R^S = 9\text{–}16$).
  - Mocanu et al. (*JCP* 2023, `2209.09579`): ternary LJ metallic glass at $T_f \approx T_g$ gives an undeduplicated upper bound $\le 0.031\text{–}0.067$ reversible IS pairs per atom ($PR \approx 8$).
  - Lévesque et al. (*PRM* 2022, `2209.02342`): ARTn in $a$-Si ($0.2\le V\le 0.7\text{ eV}$) finds $1.95\times 10^{-3}$ TLS/atom ($5\text{–}30$ active atoms).
  - Khomenko et al. (*PRL* 2020; *PRM* 2021), Rainone et al. (*PNAS* 2020), Lerner & Bouchbinder (*JCP* 2021), Ciarella et al. (*Nat. Commun.* 2023), and Cang & Wang (`2612.13895`, 2026): sparse soft spots / QLEs ($5.7\times 10^{-4}$ QLEs/particle and $7.6\times 10^{-4}$ deduplicated window DWs/particle at $T_f\approx T_g$, median pre-stress $0.039$).
- **Only system with independently verified $\phi_{\rm def} \gtrsim \phi_c$:** Orientational disordered crystals $\text{KBr}_{1-x}(\text{KCN})_x$ (De Yoreo et al. 1986; Watson & Pohl 1995; Schechter & Stamp 2013), where stoichiometric $\text{CN}^-$ dipoles yield the glassy plateau for $0.2 < x < 0.7$ ($\phi_{\rm def} = x/2 \in [0.10, 0.35]$ per ion, single-ion core $N_c \sim 1$) and revert to linear $C \propto x$ at $x \ll 0.2$ in strained $\text{KBr}_{0.5}\text{KCl}_{0.5}$.

**Changes made:**
1. **Stated $\Xi \gg 1$ for bulk structural glasses explicitly as an unverified assumption:** Added a dedicated "Scope of claims" summary in `## Result`, updated `## Which open part` to list whether ordinary structural glasses satisfy $\Xi \gg 1$ as an explicit open question, and added a full quantitative comparison with the atomistic DWP/QLE and $\text{KBr}_{1-x}(\text{KCN})_x$ literature in `## Verification` Section 5 (noting both the uncounted high-barrier dipole loophole up to $35 k_B T_g$ and the core-packing tension $1/N_c \sim 0.03\text{–}0.12$/atom).
2. **Narrowed the universality claim to a conditional saturation upper bound:** Re-labeled the 7-glass plateau table explicitly as the **conditional high-$\Xi$ dipolar-saturation upper bound** $Q_{0,\rm sat}^{-1} = \lim_{\Xi\to\infty} Q_0^{-1}(\Xi)$ throughout `SOLUTION.md` and `verify.py`, and framed $\phi_c \approx 0.04\text{–}0.11$ per atom as a sharp viability threshold for all dipolar-regulation theories.
3. **Added explicit finite-$\Xi$ sensitivity tables across all 7 glasses (`verify.py` Section 5b):** Tabulated $a_{\rm eff}^3/V_{\rm atom}$, $\phi_c$, $\phi(\Xi=3\text{–}5)$, and $Q_0^{-1}(\Xi)$ at $\Xi \in \{\infty, 3, 1, 0.3, 0.1\}$:
   - At $\zeta = 0.5$ (fixed $y=10^{-3}$), the 7-glass range shifts from $[1.36, 5.23]\times 10^{-4}$ ($\Xi=\infty$) to $[1.26, 4.91]\times 10^{-4}$ ($\Xi=3$), $[0.96, 3.91]\times 10^{-4}$ ($\Xi=1$, $-28.1\%$ in $a$-SiO$_2$), $[0.50, 2.20]\times 10^{-4}$ ($\Xi=0.3$, $-61.9\%$), and $[0.21, 1.01]\times 10^{-4}$ ($\Xi=0.1$, $-83.4\%$).
   - At $\zeta = 0.0$ (pure WKB), the 7-glass range shifts from $[2.40, 5.99]\times 10^{-4}$ ($\Xi=\infty$) to $[1.75, 4.54]\times 10^{-4}$ ($\Xi=1$), $[0.94, 2.62]\times 10^{-4}$ ($\Xi=0.3$), and $[0.42, 1.23]\times 10^{-4}$ ($\Xi=0.1$).

---

## Minor Numerical Refinement (2D ES–Burin Quadrature Grid)

In the previous `verify.py`, `build_es_grid(1e-5, 100.0, Ny=100, Nx=36)` placed the nearest grid point to $10^{-3}$ at $y = 9.545\times 10^{-4}$, yielding $I_{\rm sat} = 1.939658$. In the revised `verify.py`, `build_es_grid(1e-6, 100.0, Ny=121, Nx=40)` places $y = 1.000000\times 10^{-3}$ **exactly** on the grid and converges to 6 significant digits:

| Quantity | Previous (`Ny=100`, $y=9.545\times 10^{-4}$) | Revised (`Ny=121`, exact $y=1.000\times 10^{-3}$) |
|---|---:|---:|
| $I_{\rm sat}(y=10^{-3}, m=2)$ | `1.939658` | `1.931469` |
| $R_{\rm ES}(x=1.00)$ / $R_{\rm ES}(x=0.25)$ | `0.1438` / `0.6157` | `0.1449` / `0.6170` |
| $Q_{0,\rm sat}^{-1}$ range ($\zeta=0$, 7 glasses) | `[2.40, 5.97]e-4` | `[2.40, 5.99]e-4` |
| $Q_{0,\rm sat}^{-1}$ range ($\zeta=0.5$, 7 glasses) | `[1.36, 5.21]e-4` | `[1.36, 5.23]e-4` |
| $Q_{0,\rm sat}^{-1}$ ($a$-SiO$_2$, $\zeta=0.5$) | `2.675e-4` | `2.681e-4` |
| $C_{\rm res}$ saddle-point rel. diff ($a$-SiO$_2$) | `8.03e-05` | `1.1260e-04` |
| $Q_0^{-1}$ sweep drop ($\Xi: 100 \to 0.002$) | `243x` | `245.1x` |
| `verify.py` runtime / exit status | `9.21 s`, exit `0` | `~11–18 s`, exit `0` |
