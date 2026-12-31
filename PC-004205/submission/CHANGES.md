# PC-004205 Revision 2 — Summary of Changes Addressing Issue `#11774` Round-2 Reviewer Requests

This revision addresses both Round-2 reviewer points raised on Physics Commons issue `#11774` (2026-12-29T22:20:20Z) across `SOLUTION.md` and `verify.py`, while preserving all Round-1 corrections (withdrawal of universal $p_{p,\rm UR} = p_{e,\rm UR}$ with nonzero $E_x, E_y$ Boris counterexamples; exact $\delta_u \ge 3$ monotonicity / finite-span Proposition 1.2 scoping / Theorem 1 admissibility flags; and explicit reporting of Class II-b `M3` winning 8 of 9 published PIC runs).

---

## Reviewer Request 1: Correct or Withdraw the F1+F2 Hardening Result

**Reviewer critique:** The naive nonrelativistic value $p_{\rm NR} = 1 + \varepsilon/(2a)$ requires an advection-dominated window $3 d_0/a \ll u \ll 1$, which is empty for $\sigma_i \ge 0.1$ ($3 d_0/a = 0.9\text{--}2.6$); solving the Fokker–Planck equation directly gives a local census slope that rises with energy above injection (at $\sigma_i = 0.1$: $p = 1.25, 1.73, 2.33, 2.53$ at $x = 0.1, 1, 10, 1000$), and likewise at $\sigma_i = 0.3, 1, 3$, so these cases steepen rather than harden.

**Changes made:**
- **Withdrew the F1+F2 hardening claim everywhere** in `SOLUTION.md` (`## Result` items 3 & 4, `## Claim`, `## Derivation` Section 4.2, `## Verification`, and `## Comparison with known results`) and `verify.py` (Section 3.5). Removed all references to "opposite signs of $\Delta p$", "steepen-to-harden crossover $\sigma_{i,\rm cross} = 0.04314$", and "hardening across $\sigma_i = 0.10\text{--}3.00$".
- **Replaced Derivation Section 4.2 with converged Fokker–Planck solutions AND a Global No-Hardening Theorem (Proposition 4.2):**
  1. Showed that attaining $p_{\rm NR}^{\rm naive} = 1 + \varepsilon/(2a)$ requires not only $3 d_0/a \ll u \ll 1$ but flux dominance $u_{\rm adv} \equiv (2 p_{\rm NR}^{\rm naive} + 1) d_0/a \ll u \ll 1$; in the equal-coefficient benchmark ($c_{\rm F1} = c_{\rm F2} = 0.25, \eta_{\rm adv} = 1.0$), $3 d_0/a \in [0.905, 2.598]$ and $u_{\rm adv} \in [2.001, 3.536]$ across $\sigma_i \in [0.10, 3.00]$, so the advection window is empty.
  2. Proved **in complete generality for all $(a, d_0, \varepsilon) > 0$** that:
     - The naive inequality $p_{\rm UR} < p_{\rm NR}^{\rm naive} \iff d_0/a > (p_{\rm NR}^{\rm naive}+2)^{-1}$ automatically forces $u_{\rm adv} > (2 p_{\rm NR}^{\rm naive}+1)/(p_{\rm NR}^{\rm naive}+2) > 1$, making naive hardening and an advection-dominated nonrelativistic window mathematically mutually exclusive.
     - Transforming the homogeneous Fokker–Planck equation above injection via $\psi(u) = -u F'(u)/F(u) = \delta_u(u) + 2$ yields the exact autonomous-in-$\beta_p$ Riccati ODE $u\psi'(u) = G(\psi, \beta_p) = \psi^2 + (\frac{a}{d_0}\beta_p - 2 - \beta_p^2)\psi - \frac{3a+\varepsilon}{d_0}\beta_p$. An exact ODE barrier proof establishes $2 < \psi_{\rm eq}(\beta_p(u)) < \psi(u) < p_{\rm UR} + 2$ and $d\delta_u/du > 0$ for all $u > 0$, forcing $p_{\rm UR} - p(x) > x/[(x+1)(x+2)] > 0$ everywhere—so **coupled F1+F2 never hardens** for any positive parameters (while carefully noting that local kinetic-energy monotonicity $dp/dx > 0$ holds across all equal-coefficient benchmark runs and whenever $d_0/a \ll 1, \varepsilon/a \ge 2$, whereas in the weak-diffusion corner $d_0/a \ll 1, 0 < \varepsilon/a < 2$—e.g. admissible $d_0/a = 10^{-4}, \varepsilon/a = 1.10, p_{\rm UR} = 2.100$—$p(x)$ inherits Theorem 2's small local kinematic Jacobian dip of `-0.024` across $x \in [0.008, 0.313]$ before rising to $p_{\rm UR}$).
     - Instead, strong diffusion ($3 d_0/a \gtrsim O(1)$) destroys any nonrelativistic power-law plateau (leaving a continuously curving subrelativistic spectrum rising from $p \to 1/2$ as $x \to 0^+$ to $p_{\rm UR}$ as $x \to \infty$), while lowering $p_{\rm UR}$ relative to pure F1 (still rendering $\sigma_i = 1.0, 3.0$ energetically inadmissible under Theorem 1 since $p_{\rm UR} < 2$, exact limit $\sigma_i < 1/3$). Only when $c_{\rm F2}/c_{\rm F1} \ll 1$ (e.g., $10^{-3}$ at $\sigma_i = 0.10$, where $3 d_0/a = 0.0009, u_{\rm adv} = 0.0020$) does an advection-dominated NR plateau near $p_{\rm NR}^{\rm naive} = 2.818$ open up ($p(0.01) = 2.790, p(0.1) = 2.850$), which still steepens monotonically to $p_{\rm UR} = 4.629$.
- **Rebuilt `verify.py` Section 3.5** with both a high-accuracy backward `Radau` Riccati ODE solver (analytic Jacobian, `rtol = atol = 1e-13`) and an $O(h^2)$ grid-convergence check of the 2nd-order conservative FV PDE solver (`N = 1200: 2.82e-03`, `N = 2400: 7.05e-04 [4.00x]`, `N = 4800: 1.76e-04 [4.00x]`), plus the small-$d_0/a$ window table and 8 extreme stress pairs (including the admissible weak-diffusion corner $d_0/a = 10^{-4}, \varepsilon/a = 1.10$):

| $\sigma_i$ ($c_{\rm F1}=c_{\rm F2}=0.25, \eta_{\rm adv}=1.0$) | Rev. 1 (mistaken naive $p_{\rm NR}^{\rm naive} \to p_{\rm UR}$) | Rev. 2 converged $p(x)$ at $x = 0.1, 1, 10, 1000 \to p_{\rm UR}$ ($3 d_0/a$, $u_{\rm adv}$) | Rev. 2 Behavior & Thm 1 Status |
|---|---|---|---|
| `0.01` | `2.980 -> 3.551` ($\Delta p = +0.571$, `STEEPEN`) | `1.775, 2.416, 3.258, 3.548 -> 3.551` (`0.299`, `0.693`) | `STEEPEN(mono)` (`+1.777` from $x=0.1$) \| `ADMISSIBLE` |
| `0.03` | `2.942 -> 3.080` ($\Delta p = +0.138$, `STEEPEN`) | `1.515, 2.092, 2.826, 3.077 -> 3.080` (`0.512`, `1.175`) | `STEEPEN(mono)` (`+1.565` from $x=0.1$) \| `ADMISSIBLE` |
| `0.10` | `2.818 -> 2.536` ($\Delta p = -0.282$, **`HARDEN`**) | **`1.253, 1.728, 2.327, 2.533 -> 2.536`** (`0.905`, `2.001`) | **`STEEPEN(mono)`** (`+1.283` from $x=0.1$) \| `ADMISSIBLE` |
| `0.30` | `2.538 -> 2.045` ($\Delta p = -0.493$, **`HARDEN`**) | **`1.043, 1.408, 1.877, 2.043 -> 2.045`** (`1.441`, `2.919`) | **`STEEPEN(mono)`** (`+1.002` from $x=0.1$) \| `ADMISSIBLE` |
| `1.00` | `2.000 -> 1.568` ($\Delta p = -0.432$, **`HARDEN`**) | **`0.857, 1.102, 1.440, 1.566 -> 1.568`** (`2.121`, `3.536`) | **`STEEPEN(mono)`** (`+0.711` from $x=0.1$) \| `INADMISSIBLE (p_UR < 2)` |
| `3.00` | `1.500 -> 1.261` ($\Delta p = -0.239$, **`HARDEN`**) | **`0.744, 0.908, 1.160, 1.260 -> 1.261`** (`2.598`, `3.464`) | **`STEEPEN(mono)`** (`+0.517` from $x=0.1$) \| `INADMISSIBLE (p_UR < 2)` |

---

## Reviewer Request 2: Withdraw or Support the Interpretation of Werner et al.'s `p = 1` Shelf at `sigma_i = 3`

**Reviewer critique:** Proposition 1.2 proves only an upper bound $x_0 \le C\sigma_i$ ($6.9\text{--}21.7$ at $\sigma_i = 3$ for our own parameter choices), which allows a break near $x = 1$; thus neither $x_0 \propto \sigma_i$ nor the statement in Result item 1 (and the comparison table) that Werner et al.'s $p = 1$ shelf at $\sigma_i = 3$ ends at the injection scale and is not a rest-mass break follows from Proposition 1.2.

**Changes made:**
- **Withdrew both "forcing $x_0 \propto \sigma_i$" and the unsupported reinterpretation of Werner et al.'s $\sigma_i = 3$ shelf break** everywhere in `SOLUTION.md` (`## Result` item 1, `## Claim`, `## Derivation` Proposition 1.2, `## Verification` Section 1, and `## Comparison with known results` Werner et al. 2018 row) and updated `verify.py` Section 1.1.
- **Restated Proposition 1.2 item 1 honestly as an upper bound only:**

| Parameter set $(\eta_p, \phi_<, \kappa_1)$ | Upper bound $C = R_{\max}\kappa_1$ ($x_0 \le C\sigma_i$) | Small-$\sigma_i$ range forcing $x_0 < 1$ ($\sigma_i < 1/C$) | Upper bound at $\sigma_i = 3$ ($x_0 \le 3C$) | Old (Rev. 1) vs. Revised (Rev. 2) Conclusion |
|---|---|---|---|---|
| `(0.35, 0.50, 0.10)` | `2.29` ($R_{\max} = 22.93$) | $\sigma_i < 0.436$ | **$x_0 \le 6.88$** | **Old:** claimed $x_0 \propto \sigma_i$ and that Werner et al.'s $\sigma_i = 3$ break is injection-scale, not rest-mass. **New:** upper bound only (no lower bound); at $\sigma_i = 3$, $x_0 \le 6.88\text{--}21.71 \gg 1$ allows a break near $x \approx 1$ and leaves whether it is an injection break or rest-mass break open. |
| `(0.40, 0.50, 0.05)` | `3.43` ($R_{\max} = 68.67$) | $\sigma_i < 0.291$ | **$x_0 \le 10.30$** | Same |
| `(0.50, 0.30, 0.10)` | `7.24` ($R_{\max} = 72.36$) | $\sigma_i < 0.138$ | **$x_0 \le 21.71$** | Same |

---

## Verification Summary (Revision 2)

- Re-ran standalone `verify.py` (`PYTHONPATH="" python3 -I verify.py`, Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O): **`ALL VERIFICATION CHECKS PASSED (exit 0) in 14.37 s.`**
- Audited `SOLUTION.md`, `CHANGES.md`, and `verify.py` to confirm zero stale F1+F2 hardening claims, zero stale $x_0 \propto \sigma_i$ claims, zero unsupported Werner $\sigma_i = 3$ shelf reinterpretations, corrected primary-source figure/section labels (`1612.04493` Fig. 22 / files `fig21c–21i`; `1906.03297` Fig. 10 / 11; `2507.12509` Sec. 3.4), explicit local-$dp/dx$ scope for Proposition 4.2, and clean relative paths throughout.
