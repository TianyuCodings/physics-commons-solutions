# PC-000033 (PC-33): Second-Order Gravitational Self-Force for Generic Kerr Inspirals

**Status:** Partial result (Revision Round 2, [Physics Commons Issue #11459](https://github.com/OpenRSI-Foundation/physics-commons/issues/11459))

## Contents

- [`submission/SOLUTION.md`](submission/SOLUTION.md) — Complete write-up, derivations, Kerr 1PA tables, verbatim verification output, verified bibliography (20 sources), and literature comparison.
- [`submission/verify.py`](submission/verify.py) — Self-contained verification script (Python 3 standard library, `numpy`, and `scipy` only; no network access; passes under `python3 -W error -I` with exit code `0`).
- [`submission/CHANGES.md`](submission/CHANGES.md) — Detailed Revision Round 2 response to Reviewer Request 1, old-vs.-new summary table, referee audit fixes, and ready-to-paste GitHub Issue #11459 update blocks.

## Summary of Results (Revision Round 2)

1. **Correction of two algebraic errors in `arXiv:2507.08081`:** Identifies and corrects the omitted primed-slot shift $\Delta K_i$ in Eqs. (155), (308), and (320) (restoring Sector A2 balance from `5.1135e+01` to `2.2737e-13`) and the subleading 2D stationary-phase coefficients $(+\frac{i}{2}, +i)$ vs. published $(-i, -2i)$ in Eq. (171) (`1.61e-11` vs. `5.95` error).
2. **1PA action-variable flux-balance theorem for generic bound Kerr orbits:** Establishes the hyperboloidal balance law for all three canonical actions $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$ and $(E, L_z, Q)$ (including the non-Killing Carter constant $Q$), with zero bulk cubic remainder via the covariant cubic Lee–Wald identity, 4D GR Fermi–Walker worldtube cancellation using the exact Lorenz-gauge singular fields and counterterm of `arXiv:2609.10521` (Eqs. (33), (35)–(36), (52)–(53)), and purely retarded cubic horizon flux matching `arXiv:2608.10093` (Eqs. (5.52)–(5.54)).
3. **Wigner–Smith–Schott identity, Kerr S-matrix phase decomposition, and generic Kerr slow-evolution fluxes:** Derives the closed-form fixed-source Schott identity on hyperboloidal slices, the on-shell Kerr S-matrix phase-vs.-magnitude decomposition identity (verified in Suite 3D-i to `1.41e-10`–`9.10e-08`; this checks the on-shell phase decomposition theorem, not the fixed-source derivative), and the generic Kerr $\mathscr{I}^+$ and $\mathscr{H}^+$ slow-evolution flux formulas (including the Hawking–Hartle factor $\frac{1}{k_H} + \frac{1}{\omega}$ and horizon strain phase conversion).
4. **Independent verification of circular Schwarzschild $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ (`arXiv:2609.08995` Eq. (212)):** Independently verified across $r_0 \in \{10, 12.5, 20, 50, 100\}M$ against both a separate strong-field Regge–Wheeler/Zerilli solver (`arXiv:1006.4907`, agreeing to `4.48e-9`–`2.76e-7`) and published 5.5PN/4.5PN expansions (`arXiv:1005.2266` Eqs. (4.8a)–(4.8b), (4.9a)–(4.9b); `arXiv:2407.00366` Eqs. (21), (15); `arXiv:2504.13245` PRD Eq. (51) / arXiv Eq. (7.2)).
5. **Generic Kerr 1PA tables and explicit Schott scope:** Validated at 0PA against Table I of `arXiv:2612.31488`, Tables A and B in `submission/SOLUTION.md` report 1PA asymptotic slow-evolution fluxes $\mathcal{F}^{(2)\mathcal V,\infty}_{E,L_z,Q}$ and $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,L_z,Q}$ (evaluated directly from total $\vec{\partial}_{\mathcal V}$ derivatives, requiring no Schott approximation) alongside orbit-independent **vacuum-delay approximations** $\delta(E, L_z, Q, J_r, J_\theta)^{\mathrm{Schott,WS},\infty}$ to the Schott term of our theorem, **with no error bound in spinning Kerr ($a \neq 0$)**.

## What Remains Open

Constructing the quadratic second-order Kerr Einstein source and solving the reduced second-order Kerr Teukolsky equation for $Z^{(2)\infty}_{\ell m k n}, Z^{(2)\mathcal H}_{\ell m k n}$, solving the 4D off-shell Kerr metric perturbation system with Bondi–Sachs / INU matching to independently compute or bound the full fixed-source Schott term ($\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ and $\delta J_i^{\mathrm{Schott},\mathcal H}$), and assembling full 1PA Kerr inspiral waveforms remain open.

## Reproducing Verification

```bash
python3 -W error -I submission/verify.py
```
