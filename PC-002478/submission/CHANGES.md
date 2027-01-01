# Changes Addressing Issue #12766 Review Request 1 (PC-2478)

## Reviewer's Request 1
> Please revisit the single-sector population in Sec. 3.4: with lambda_SS = 3 lambda_S, each S_k with k != 0 obeys v'' + (kappa^2 + 3 cn^2) v = 0 around the oscillating S_0 after inflation, which is parametrically unstable for 3/2 < kappa^2 < sqrt(3) (Greene, Kofman, Linde and Starobinsky, hep-ph/9705347, Eq. 39), and our small lattice runs (M_S neglected) show the k != 0 fields taking an order-one share of the energy long before M_S or the S_0 decay matter, contradicting Omega_(k!=0)/Omega_DM <= 1.8e-9; please give a production mechanism shown to keep the other copies empty, including fluctuation growth and backreaction (changing lambda_SS/lambda_S alone does not appear to remove the instability), and recompute the dependent benchmarks and bounds, or withdraw the claim of a viable microscopic realization and limit the submission to the results that do not depend on it.

## Summary of Changes

### 1. Explicit Reproduction and Confirmation of the Reviewer's Refutation of Previous Sec. 3.4
- **GKLS Lamé Floquet analysis (`verify.py` Check 5a):** Directly solved $v'' + (\kappa^2 + q\,\mathrm{cn}^2(x, 1/\sqrt{2}))v = 0$ and reproduced GKLS (`hep-ph/9705347`) Eqs. (39)–(41) for $q = 3$ ($\frac{3}{2} < \kappa^2 < \sqrt{3}$, $\mu_{\max} = 0.035979$ at $\kappa^2 = 1.615$) to $9.4\times 10^{-10}$. Scanning $q = \lambda_{SS}/\lambda_S \in [1, 10]$ confirms $\mu_{\max}(q) \ge 0.03598$ everywhere ($q = 3$ is a local minimum; $q = 2$ gives $0.2359$, $q = 4$ gives $0.0694$), confirming that changing $\lambda_{SS}/\lambda_S$ alone cannot remove the quartic instability.
- **Expanding-FRW Bogoliubov & 3D nonlinear lattice refutation (`verify.py` Checks 5c & 5e; `lattice_3d_production.py` Runs 1, 2a, 2b):**
  - Linear FRW Bogoliubov ($M_S/H_I = 10^{-4}, c_H = 4, r = 3, \lambda_S = 10^{-6}$): reaches $\max n_k = 7.6\times 10^6$ and $44\rho_{S_k}/\rho_{S_0} = 4.0$ by $a = 110$ ($x \approx 241$), long before $a_{\rm NR} \sim 10^4\text{--}5\times 10^{14}$.
  - Production $64^3\times 4$ 3D nonlinear lattice (`M_S = 0, lam_S = 1e-6`): $r = 3$ reaches $E_{k\neq 0}/E_{\rm tot} = 0.215$ (`spec = 0.241`) at $x = 310$ and $0.339$ (`spec = 0.416`) at $x = 487$; $r = 2$ hits $0.568$ (`0.687`) by $x = 111$; $r = 4$ hits $0.679$ (`0.771`) by $x = 177$. Self-contained $24^3\times 4$ runs inside `verify.py` confirm $0.203$ ($r=3$) and $0.736$ ($r=4$).
- **Added explicit $\mathbb{Z}_N$-breaking reheaton obstruction (Sec. 2, Check 3):** Proved that populating $\chi_0$ via an explicitly $\mathbb{Z}_N$-breaking reheaton $y_\sigma \sigma\bar\chi_0\chi_0$ generates an unsuppressed 2-loop sunset shift $\Delta m_\phi^2/H_0^2 \sim 3.4\times 10^{-13}(M/\text{eV})^3(T_{\rm rh}/5\,\text{MeV})$, ruling out $M \gtrsim 15\,\text{keV}$ (reaching $3.4\times 10^{20}$ at $100\,\text{GeV}$).

### 2. Stabilized Single-Sector Production Mechanism (Revised Sec. 3.4)
- **Physical change:** Retained the identical strictly $\mathbb{Z}_N$-symmetric Lagrangian $\mathcal{L}_S$ (no new fields, no explicit $\mathbb{Z}_N$ breaking), replacing the quartic-dominated regime ($M_S \ll H_I, c_H = 4, \lambda_{SS} = 3\lambda_S$) with the **mass-dominated quadratic regime**:
  - Conservative sudden-transition baseline: $\xi_S = 1$ ($c_H = 12$), $M_S = 3 H_I$ ($\delta = c_H H_I^2/M_S^2 - 1 = 1/3$), $r = \lambda_{SS}/\lambda_S = 4 > 3$, $\lambda_S = 10^{-6}$.
  - Un-tuned dynamical slow-roll inflation exit ($\alpha$-attractor $\alpha = 0.2$, $\xi_S = 2.0$, $r = 4$): Kibble–Zurek tracking smoothly puts $S_0$ into the quadratic regime across $M_S^2/(12\xi_S H_0^2) \in [0.25, 0.70]$ with zero fine-tuning of $M_S$ against $H_I$.
- **Why parametric resonance, fluctuation growth, and backreaction are eliminated:**
  1. Because $\dot S_0(t)$ is an exact periodic solution of the $p = 0, r = 3$ fluctuation equation, $r = 4 > 3$ eliminates the 1st Hill/Mathieu instability band identically for all $p \ge 0$ (`B1 = 0.00000` verified in Check 5b) and kinematically forbids $2 S_0 \to 2 S_k$ annihilation for all $a \ge 1$.
  2. $M_S$ breaks conformal invariance so $\delta(a) \propto a^{-3}$ and momentum redshifting shut off the narrow $\mathcal{O}(\delta^2)$ 2nd band within a single oscillation ($q_{\rm eff}^4 M_S/H \propto a^{-10} \ll 1$).
  3. Verified by expanding-FRW Bogoliubov integration (Check 5c), dynamical $\alpha$-attractor exit (Check 5d), 5 pure-NumPy $24^3\times 4$ 3D nonlinear lattice runs inside `verify.py` (Check 5e), and 9 production 3D nonlinear lattice runs in `lattice_3d_production.py` (including $64^3\times 4$ sudden/smooth/IR-box/Gaussian-IC/$10^4\times$-boosted stress test AND a **full $N=45$-field $32^3\times 45$ nonlinear lattice** evolving all 45 copies simultaneously with full backreaction, freezing flat at $\sum_{k=1}^{44} n_{S_k}/n_{S_0} = 1.24\times 10^{-6}$ through $a = 21$).

### 3. New 2-Loop Heavy-$S_k$ Decoupling Proof (Sec. 3.3, Check 4)
- Because $M_S = 3 H_I \gg M$, we proved analytically from Martin (`hep-ph/0111209` Eqs. 4.18, 2.25) and verified to 70-digit precision (`verify.py` Check 4) that the $M_S^2 m_k^2\ln m_k^2$ term cancels identically in $V^{(2)}_{FFS+FF\bar S}$, yielding $(16\pi^2)\Delta\Lambda_N^{(2L)}/(y_S^2\Lambda_N^{(1L)}) \to -5.000000$ at $\mu = M_S$ for $M_S/M = 10^6$ (zero $M_S^2/M^2$ enhancement).

### 4. Before / After Comparison of Recomputed Benchmarks & Bounds (Benchmark 1, $\lambda_S = 10^{-6}$)

| Quantity | $M = 10\,\text{keV}$ ($N=22$) | $M = 1\,\text{MeV}$ ($N=28$) | $M = 1\,\text{GeV}$ ($N=39$) | $M = 100\,\text{GeV}$ ($N=45$) |
| :--- | :---: | :---: | :---: | :---: |
| **$M_S$ [GeV]** (old $\to$ new) | $1.0\times 10^{-3} \to 6.72\times 10^{11}$ | $1.0\times 10^{-2} \to 3.12\times 10^{10}$ | $10 \to 3.12\times 10^{8}$ | $10^3 \to 1.45\times 10^{7}$ |
| **$H_I$ [GeV]** (old $\to$ new) | $3.63\times 10^{11} \to 2.24\times 10^{11}$ | $1.68\times 10^{10} \to 1.04\times 10^{10}$ | $1.68\times 10^{8} \to 1.04\times 10^{8}$ | $7.82\times 10^{6} \to 4.83\times 10^{6}$ |
| **$T_{\rm rh}$ [GeV]** (old $\to$ new) | $5.08\times 10^{14} \to 3.99\times 10^{14}$ | $1.10\times 10^{14} \to 8.61\times 10^{13}$ | $1.10\times 10^{13} \to 8.61\times 10^{12}$ | $2.36\times 10^{12} \to 1.85\times 10^{12}$ |
| **$T_{\rm dec}$ [GeV]** (old $\to$ new) | $0.53 \to 6.90\times 10^{11}$ | $16.8 \to 2.97\times 10^{10}$ | $5.32\times 10^{4} \to 2.97\times 10^{9}$ | $5.32\times 10^{5} \to 6.41\times 10^{8}$ |
| **$y_S$** (old $\to$ new) | $10^{-7} \to 5\times 10^{-3}$ | $10^{-6} \to 10^{-3}$ | $10^{-4} \to 10^{-3}$ | $10^{-4} \to 10^{-3}$ |
| **$v_{\chi_0}(z_{\rm eq})$** (old $\to$ new) | $2.5\times 10^{-8} \to 1.3\times 10^{-5}$ | $7.9\times 10^{-11} \to 1.4\times 10^{-7}$ | $2.5\times 10^{-14} \to 1.4\times 10^{-11}$ | $2.5\times 10^{-15} \to 3.0\times 10^{-14}$ |
| **$\Omega_{k\neq 0}/\Omega_{\rm DM}$** (old claimed $\to$ old actual lattice $\to$ **new sudden** / **smooth**) | $8.7\times 10^{-10} \to \mathcal{O}(1) \to \mathbf{5.1\times 10^{-7}}$ ($\sim 5\times 10^{-8}$) | $1.1\times 10^{-9} \to \mathcal{O}(1) \to \mathbf{6.5\times 10^{-7}}$ ($\sim 6\times 10^{-8}$) | $1.6\times 10^{-9} \to \mathcal{O}(1) \to \mathbf{9.2\times 10^{-7}}$ ($\sim 8\times 10^{-8}$) | $1.8\times 10^{-9} \to \mathcal{O}(1) \to \mathbf{1.1\times 10^{-6}}$ ($3\text{--}10\times 10^{-8}$) |
| **$\Omega_{k\neq 0}^{\rm (GFI)}/\Omega_{\rm DM}$** (now incl. CMOV+CMOSV $\chi_k + S_k$ with $\xi_S=1$) | $2.3\times 10^{-10}$ | $3.0\times 10^{-10}$ | $4.2\times 10^{-10}$ | $4.9\times 10^{-10}$ |
| **$\sqrt{\mathcal{P}_{\mathcal{S}}}$** (old $\to$ new) | $2.6\times 10^{-9} \to 1.6\times 10^{-9}$ | $1.2\times 10^{-10} \to 7.4\times 10^{-11}$ | $1.2\times 10^{-12} \to 7.4\times 10^{-13}$ | $5.5\times 10^{-14} \to 3.4\times 10^{-14}$ |
| **Vacuum visible couplings** ($\alpha_{\rm SM}^{\rm (1L,R)}$, $d_i^{\rm (2L,grav)}$) & **$m_{\phi,\rm CW}/H_0$** | Unchanged ($2.0\times 10^{-77}$, $9.7\times 10^{-125}$, $0.126$) | Unchanged ($5.6\times 10^{-81}$, $3.4\times 10^{-124}$, $0.207$) | Unchanged ($7.7\times 10^{-89}$, $6.7\times 10^{-126}$, $0.024$) | Unchanged ($2.1\times 10^{-92}$, $2.1\times 10^{-125}$, $0.040$) |

- **Additional self-consistency improvements:**
  - Included non-minimal $\xi_S = 1$ thermal graviton freeze-in of $S_{k\neq 0}$ (which decays to $2\chi_k$) using Clery et al. (`2112.15214`, `2203.02004`) rates alongside $\chi_{k\neq 0}$ GFI.
  - Checked Pauli-blocked fermion preheating of $\chi_0$ (`hep-ph/9807339`), 1-loop radiative stability of $\lambda_S$, unitarity cutoff $\Lambda_{\rm uni} = M_{\rm Pl}/\xi_S = M_{\rm Pl} > \Lambda_{\rm sp}$, and the full $(M + y_S S_0)^3$ temporary $\mathbb{Z}_N$-breaking $\phi$ mass during oscillations ($m_{\phi,\rm osc}/H \le 3.2\times 10^{-15}$).
  - Clarified in Sec. 4 that the optional $50\,\text{TeV}$ Higgs portal requires a low-reheating $T_{\rm rh} \lesssim M/25$ cosmology to avoid thermal $k\neq 0$ freeze-in, whereas our baseline high-$T_{\rm rh}$ prompt-reheating $S_k$ realization is purely gravitationally coupled ($\mathcal{L}_{\rm portal} = 0$, or requires $\Lambda_H/c_H \gtrsim 10^{16}\,\text{GeV}$).

## Published Files
- `SOLUTION.md` — Revised complete write-up.
- `CHANGES.md` — This changelog.
- `verify.py` — Self-contained verification script (Python 3 stdlib + `numpy` + `scipy` ONLY, no `numba`, no network; runs in $\approx 25.5\,\text{s}$, exit `0`).
- `lattice_3d_production.py` — Production 3D nonlinear lattice simulation suite (Numba, 9 runs including $64^3\times 4$ and full $N=45$-field $32^3\times 45$).
- `lattice_3d_production_output.txt` — Verbatim output of `lattice_3d_production.py`.
