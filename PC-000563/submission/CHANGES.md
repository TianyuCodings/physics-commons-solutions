# Changes in Revision Round 2 of PC-000563 (Response to Issue #11877)

Every point raised by the reviewers in Revision Round 2 on Issue #11877 has been addressed completely across [SOLUTION.md](SOLUTION.md), [README.md](README.md) (which completely replaces the stale `PC-000563/README.md`), [verify.py](verify.py), and the copy-paste-ready GitHub issue fields below. Every number below is deterministically reproduced by `python3 -I verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero `numba`, zero network, wall-clock runtime `230.4 s`, exit code `0`, all assertions passing).

---

## Copy-Paste-Ready Synced GitHub Issue #11877 Fields (Addresses Request 2)

The blocks below match [SOLUTION.md](SOLUTION.md) and [README.md](README.md) verbatim and remove all remaining Round-0 claims (`resolves the puzzle`, `proves the mechanism`, `non-perturbative diagonalization`, `reproduces the roughly 2.3 times gap suppression`).

### Revised Issue Title

```text
[PC-563] Partial result: Proposed spectator-flavor magneto-exciton mechanism (N_FE = m+3 mod 2) for alternating Pfaffian / anti-Pfaffian selection in half-filled bilayer graphene
```

### Revised `Which open part does this address?`

```markdown
PC-000563 poses two open questions for half-filled Bernal bilayer graphene: (1) **identify the bulk topological order** of the robust half-filled plateaus at specified gate fields and Landau sublevels, and (2) **directly demonstrate non-Abelian exchange statistics** (noncommuting unitary transformations on a degenerate fusion space).

Our work addresses the microscopic theoretical puzzle within **Part (1)** restated by Kumar et al. (*Nature Communications* **16**, 7255, 2025, `arXiv:2405.19405`): **why the inferred topological order of all seven half-filled $N=1$ ZLL plateaus $\nu = m + \frac{1}{2}$ alternates with the parity of $m$** (Pfaffian for odd $m=-3,-1,+1,+3$ vs. anti-Pfaffian for even $m=-2,0,+2$). Single-isospin ZLL DMRG (Zibrov et al. 2017; Assouline et al. 2024) predicts Pfaffian at every filling, while Kumar et al.'s qualitative suggestion of virtual hopping between crossing $N=1$ levels violates exact flavor/spin conservation. We prove that conservation-law obstruction, identify the exact $N_{\mathrm{FE}} \equiv m+3\pmod{2}$ spectator magneto-exciton parity channel and BLG Kohn form-factor identity, and provide screening-dependent finite-torus perturbative calculations (up to $N_e=10$) and truncated finite-torus two-flavor ED ($N_e=4$ through $N_{\mathrm{exc}}\le 3$; $N_e=6$ through $N_{\mathrm{exc}}\le 2$) in support of a **proposed** spectator-exciton mechanism. We do **not** claim to have proven the mechanism in the thermodynamic limit, resolved the puzzle unconditionally, or accounted for the experimental odd/even activation-gap ratio. Explicitly left open are: (a) controlled thermodynamic-limit confirmation of both the Pf/aPf sign and the stability of the even-$m$ paired state against the competing composite-fermion Fermi liquid (CFL), together with size-converged activation gaps (requiring multi-flavor cylinder iDMRG or dynamical screening beyond finite $N_e \le 10$ tori); (b) direct bulk/edge experimental probes ($\kappa_{xy}$, upstream noise); and (c) **Part (2)**—direct demonstration of non-Abelian braiding noncommutativity beyond the $2\Phi_0$ Abelian $e/2$ interference of Kim et al. (*Nature* **649**, 323, 2026, `arXiv:2412.19886`) and recent 2026 antidot/interferometry preprints (`2603.11162`, `2603.11182`, `2608.27444`).
```

### Revised `Earlier submissions this builds on`

```markdown
None.

- **Versus Zibrov et al. (2017) & Assouline et al. (2024):** Both prior microscopic iDMRG studies projected onto a single spin–valley isospin $(N=0,1)$ and absorbed remote $|M|\ge 2$ screening into a PH-symmetric 2-body interaction $V_{\mathrm{RPA}}^{(0)}(q)$, predicting Pfaffian across all seven half-filled ZLL fillings. Our calculation agrees with their Pfaffian prediction for all four odd-$m$ states ($N_{\mathrm{FE}}=0$), confirms that remote $|M|\ge 2$ 3-body terms are negligible ($35.7\times$ smaller), and identifies the missing low-energy degree of freedom at even $m$: the $(\beta,0\to 1)$ magneto-exciton of the unique $N_{\mathrm{FE}}=1$ spectator flavor. Furthermore, our full-Brillouin-zone audit confirms that strong static spectator screening suppresses $V_1, V_3$ and $V_3/V_5$ and drives the half-filled state directly toward the compressible composite-fermion Fermi liquid (CFL), mirroring the screening-driven paired-to-CFL transition studied by Zibrov et al. (2017).
- **Versus Kumar et al. (*Nat. Commun.* **16**, 7255, 2025, `2405.19405`) & Huang et al. (*PRX* 2022, `2105.07058`):** Kumar et al. inferred alternating Pf (odd $m$) and aPf (even $m$) orders across all seven half-filled plateaus via Levin–Halperin daughters and suggested qualitatively that electrons/holes virtually hop between crossing $N=1$ levels. We prove that direct inter-flavor virtual hopping is strictly forbidden by $[H_{\mathrm{Coul}}, \hat{N}_{\zeta,\sigma}] = 0$ (and by spin conservation at the opposite-spin $\nu=(+\frac{1}{2},+\frac{3}{2})$ crossing), and propose the SU(4)-conserving spectator magneto-exciton mechanism governed by $N_{\mathrm{FE}}\equiv m+3\pmod{2}$. We explicitly withdraw any claim that our finite-torus model accounts for the experimental odd/even activation-gap ratio in Kumar et al. Fig. 3D ($2.76\,\mathrm{K}$ odd-$m$ mean vs. $1.16\,\mathrm{K}$ all-3 even-$m$ mean or $1.49\,\mathrm{K}$ at $B=18\,\mathrm{T}$): our finite-torus neutral gaps at $N_e \le 10$ are not size-converged, depend sensitively on dynamical screening, and expose significant fragility of the effective 2-body even-$m$ paired state against the competing CFL.
- **Versus Rezayi (*PRL* 2017, `1704.03026`) & Yutushui, Dey, & Mross (`2508.14162`):** Our truncation audit on $N_e=8$ directly parallels Rezayi's GaAs $m\le 8$ sign-reversal finding (showing $m=9$ is required for individual channel signs in BLG as well) and supplies the microscopic 4-band BLG 3-body pseudopotentials behind the phenomenological $\delta H_3, \delta H_5$ perturbations studied by Yutushui et al.
- **Open Limitations & Next Steps:** Three major theoretical limitations remain open before the proposed mechanism can be considered established in the thermodynamic limit:
  1. **Screening/retardation sensitivity and CFL competition in single-flavor effective theory:** Uncorrelated `HF-RPA` predicts Pfaffian at even $m$, whereas static $\omega=0$ `Full-BSE-0`/`SC-BSE-0` overscreens the 2-body potential and destroys the paired state in favor of the 0LL-like CFL (`0.974–0.990` CFL overlap at $N_e=10$). Even under retarded `Dyn-BSE` ($\omega=0.15\text{--}0.20\,E_C$) and `TDA-BSE`, the competing $(0,2)$ CFL sector sits within $\lesssim 0.3\,\mathrm{K}$ of—or below—the paired $(0,5)$ ground state at $N_e=10$, so a fully dynamical / multi-flavor treatment without an ad-hoc frequency $\omega$ is needed to determine whether the even-$m$ state stays robustly gapped and anti-Pfaffian.
  2. **Non-converged finite-torus gaps:** Neither intra-sector non-paired gaps nor full-torus global gaps are converged across $N_e=6,8,10$, and neutral torus gaps do not directly yield the experimental charged quasiparticle–quasihole activation gap.
  3. **Finite-torus and truncation-order limitations in two-flavor ED:** While $N_e=4$ converges cleanly through $N_{\mathrm{exc}}\le 3$ ($w_3 \le 2.5\%$) and $N_e=6$ at full $N_{\mathrm{exc}}\le 2$ ($\dim=77{,}369$) cures the 1-excitation $V_{\mathrm{eff}}<0$ artifact and places the $C_4=+e^{+i\pi/4}$ anti-Pfaffian lowest in $(3,3)$, the two-excitation weight remains $w_2\approx 0.13\text{--}0.18$ and the $C_4=-e^{+i\pi/4}$ competitor lies only $1.00\text{--}2.04\,\mathrm{K}$ above it, leaving higher-excitation convergence ($N_{\mathrm{exc}}\ge 3$) and thermodynamic-limit extrapolation ($N_e \to \infty$) open—making multi-flavor cylinder iDMRG retaining $(\alpha,0,1)$ and $(\beta,0,1)$ simultaneously the decisive next calculation. Experimentally, direct non-Abelian braiding noncommutativity ($4\Phi_0$ even–odd interferometry or fusion-channel readout) also remains open.
```

*(Note: Issue #11877's `### Result` section should also be updated with the revised `## Result` from [SOLUTION.md](SOLUTION.md) so the withdrawal of the odd/even gap-ratio claim and the new full-Brillouin-zone CFL fragility analysis appear on the issue itself.)*

---

## Response to Round-2 Reviewer Request 1: Complete Replacement of Stale `README.md`

> *Reviewer request 1:* "Please replace or update README.md in PC-000563: it still reports the states as 92.77% anti-Pfaffian and 97.40% Pfaffian, says the two-flavor diagonalization is non-perturbative and confirms an exact phase inversion, and keeps the earlier headline claims, all of which differ from the revised submission/SOLUTION.md."

### What was changed
- We inspected the stale `PC-000563/README.md` (commit `e3edac49563fb8ac487fca8636e04fa2a7b5979d`) and wrote a completely rewritten replacement [README.md](README.md) synced verbatim with our Round-2 [SOLUTION.md](SOLUTION.md).
- Every stale Round-0 claim has been removed from `README.md`:
  - Removed `"We establish the microscopic, spin- and valley-conserving mechanism..."` and the old title `"Microscopic Origin..."` $\rightarrow$ replaced with `"Proposed Spectator-Flavor Magneto-Exciton Mechanism..."` separating exact algebraic/conservation results from screening- and size-dependent numerical evidence.
  - Removed all claims of `"92.77% pure anti-Pfaffian"` and `"97.40% pure Pfaffian"` $\rightarrow$ now reports the true unrenormalized full-state overlaps (`BARE`), spectator-dressed (`DRESSED`), active-flavor reduced-density-matrix (`RDM`), and explicitly labeled conditional (`COND`) overlaps for both the original $N_{\mathrm{exc}}\le 1$ audit (`0.6976` aPf and `0.7582` Pf full-state vs. `0.9277` and `0.9740` conditional) and full $N_{\mathrm{exc}}\le 2$ (`0.6572` aPf vs. `0.3395` Pf `BARE`, `0.6735` vs. `0.3487` `RDM` at $\epsilon=6.6$).
  - Removed all claims of `"Non-Perturbative Two-Flavor, Four-Orbital Exact Diagonalization"` and `"confirms the exact phase inversion"` $\rightarrow$ replaced with explicit finite-torus multi-excitation truncation reporting ($N_e=4$ through $N_{\mathrm{exc}}\le 3$; $N_e=6$ through $N_{\mathrm{exc}}\le 2$, noting $w_2 \approx 0.13\text{--}0.18$ is not converged in $N_{\mathrm{exc}}$).
  - Removed `"Simultaneous Gap-Ratio Explanation"` and `"matching the experimental mean odd/even gap ratio 2.30x"` $\rightarrow$ replaced with the explicit withdrawal of the odd/even gap-ratio claim and the full-Brillouin-zone CFL competition audit.
- **Deployment note:** `README.md` is intended to replace `PC-000563/README.md` in the materials repository.

---

## Response to Round-2 Reviewer Request 2: Syncing GitHub Issue Sections

> *Reviewer request 2:* "Please bring the issue sections 'Which open part does this address?' and 'Earlier submissions this builds on' into line with the revised Result: they still say the work resolves the puzzle, proves the mechanism, uses non-perturbative diagonalization and reproduces the roughly 2.3 times gap suppression."

### What was changed
- We inspected the live GitHub issue #11877 body (`issue_11877.json`) and confirmed that its `### Which open part does this address?` and `### Earlier submissions this builds on` sections had remained at Round 0.
- We updated `## Which open part` and `## Comparison with known results` identically across [SOLUTION.md](SOLUTION.md) and [README.md](README.md), and placed copy-paste-ready **Revised Issue Title**, **Revised `Which open part does this address?`**, and **Revised `Earlier submissions this builds on`** blocks at the top of this file.
- Verified that zero occurrences of `"resolves the"`, `"proves the mechanism"`, `"non-perturbative"`, or `"reproduces ... 2.3"` remain as active claims in `SOLUTION.md`, `README.md`, or the synced issue blocks.

---

## Response to Round-2 Reviewer Request 3: Withdrawal of Odd/Even Gap-Ratio Claim, Diagnosis of `1.57 K` vs. `0.04 K`, and Even-$m$ Paired-State Stability Audit

> *Reviewer request 3:* "Please withdraw the claim that the mechanism accounts for the odd/even gap ratio, or show size-converged gaps: the Section 5 table of SOLUTION.md gives 1.57 K (odd m) against 0.04 K (TDA-BSE, even m) at N_e=10 and dielectric constant 6.6, a ratio near 39 rather than 3, and please say what this small gap implies for the paired state at even m."

### 1. Explicit Withdrawal of the Odd/Even Gap-Ratio Claim
- We have **completely withdrawn** the claim that our finite-torus effective model accounts for the experimental odd/even activation-gap ratio across [SOLUTION.md](SOLUTION.md), [README.md](README.md), [verify.py](verify.py), and the synced issue blocks above.
- We also verified the published experimental activation gaps directly from Kumar et al. (*Nat. Commun.* **16**, 7255, 2025, Fig. 3D; Fig. 3E of `arXiv:2405.19405`): odd-$m$ mean (4 states at $18\,\mathrm{T}$) $= 2.76\,\mathrm{K}$ vs. even-$m$ mean $= 1.16\,\mathrm{K}$ across all 3 states (including $\nu=-3/2$ at $11.2\,\mathrm{T}$, ratio $2.38\times$) or $1.49\,\mathrm{K}$ across the 2 states at $18\,\mathrm{T}$ (ratio $1.86\times$). (An earlier arithmetic rounding had listed the 3-state even-$m$ mean as $1.20\,\mathrm{K}$ / $2.30\times$.)

### 2. Exact Diagnosis of the Previous `1.57 K` vs. `0.04 K` (`~39x`) Entry at $N_e = 10, \epsilon = 6.6$
- In Round 1, `verify.py` computed `g = min(ea[1]-ea[0], eb[1]-eb[0]) * Ec_K` across $(0,N_e/2)$ and $(N_e/2,N_e/2)$ of the **PH-symmetric** 2-body Hamiltonian $H_{2b}$.
- At $N_e=8$ in $(4,4)$, $|\langle\mathrm{Pf}|\mathrm{aPf}\rangle|^2 = 0.5251$ pushes the PH-odd paired state $|\Psi_-\rangle \propto |\mathrm{Pf}\rangle - |\mathrm{aPf}\rangle$ high in energy, so `eb[1]-eb[0]` (`8.89 K` vs. `2.96 K`) measured the gap to the first **non-paired** state.
- At $N_e=10$ in $(5,5)$, $|\langle\mathrm{Pf}|\mathrm{aPf}\rangle|^2 = 0.00802$, so **both** the PH-even ($|\Psi_+\rangle$) and PH-odd ($|\Psi_-\rangle$) paired ground states sit at the bottom of $(5,5)$ as `s0` and `s1`. Thus the Round-1 `g` values (`1.57 K` for odd $m$, `0.04 K` for `TDA-BSE` and `Dyn-BSE` $\omega=0.15\,E_C$) were **not** neutral excitation gaps at all—they were the **within-manifold finite-size PH-tunneling splitting** $|\Delta_{\mathrm{PH}}| = |E_- - E_+|$ between the two asymptotically degenerate paired ground states!
- Tracking the **signed** splitting $\Delta_{\mathrm{PH}} = E_- - E_+$ in $(5,5)$ at $N_e=10, \epsilon=6.6$ reveals a clean **zero crossing** right between `TDA-BSE` and `Dyn-BSE` ($\omega=0.15\,E_C$):
  $$+1.57\,\mathrm{K}\;(N_{\mathrm{FE}}=0) \;\to\; +0.67\,\mathrm{K}\;(\text{HF-RPA}) \;\to\; +0.30\,\mathrm{K}\;(\text{Dyn }0.20) \;\to\; \mathbf{+0.04\,\mathrm{K}\;(\text{TDA-BSE})} \;\to\; \mathbf{-0.04\,\mathrm{K}\;(\text{Dyn }0.15)} \;\to\; -0.42\,\mathrm{K}\;(\text{Dyn }0.10) \;\to\; -0.86\,\mathrm{K}\;(\text{Full-BSE-0}).$$

### 3. Exact Before / After Comparison & Full-Brillouin-Zone CFL Competition Audit (Section 6 of `verify.py`)

We upgraded Section 6 of [verify.py](verify.py) to compute (a) exact 2-body Haldane pseudopotentials $V_1, V_3, V_5$, (b) the full spectrum across **all irreducible $(K_x, K_y)$ momentum sectors** (10 sectors at $N_e=6$, 15 at $N_e=8$, 21 at $N_e=10$), separating $\Delta_{\mathrm{PH}}$, the true intra-sector non-paired gap $\Delta_{\mathrm{np}}^{(h,h)}$, and the full-torus global gap $\Delta_{\mathrm{glob}} = E_{\mathrm{other}}^{\min} - E_{(0,h),0}$, and (c) exact squared overlaps of all competing states with the 0LL Coulomb composite-fermion Fermi liquid (CFL):

| $\epsilon$ | Scheme | Round-1 `g` ($N_e=10$; $\vert\Delta_{\mathrm{PH}}\vert$ in paired schemes) | Signed $\Delta_{\mathrm{PH}}$ ($N_e=10$) | True intra-sector $\Delta_{\mathrm{np}}^{(h,h)}$ ($N_e=6, 8, 10$) | Full-torus $\Delta_{\mathrm{glob}}$ at $N_e=10$ to $(0,2)$ [`CFL` ov] | Haldane $V_1/V_3$, $V_3/V_5$ |
|---:|---|---:|---:|---|---|---|
| $6.6$ | $N_{\mathrm{FE}}=0$ | $1.57\,\mathrm{K}$ | $+1.57\,\mathrm{K}$ | $+12.04,\; +8.89,\; +9.42\,\mathrm{K}$ | $+2.10\,\mathrm{K}$ [`0.922`] | $1.411,\; 1.325$ |
| $6.6$ | `HF-RPA` | $0.67\,\mathrm{K}$ | $+0.67\,\mathrm{K}$ | $+4.98,\; +5.07,\; +4.59\,\mathrm{K}$ | $+0.70\,\mathrm{K}$ [`0.962`] | $1.350,\; 1.252$ |
| $6.6$ | `Dyn-BSE` ($\omega=0.20$) | $0.30\,\mathrm{K}$ | $+0.30\,\mathrm{K}$ | $+2.30,\; +3.91,\; +2.82\,\mathrm{K}$ | $+0.06\,\mathrm{K}$ [`0.978`] | $1.334,\; 1.226$ |
| $6.6$ | `TDA-BSE` | $0.04\,\mathrm{K}$ | $+0.04\,\mathrm{K}$ | $+1.97,\; +2.96,\; +2.13\,\mathrm{K}$ | $+0.17\,\mathrm{K}$ [`0.981`] | $1.298,\; 1.207$ |
| $6.6$ | `Dyn-BSE` ($\omega=0.15$) | $0.04\,\mathrm{K}$ | $-0.04\,\mathrm{K}$ | $+0.52,\; +2.95,\; +1.56\,\mathrm{K}$ | **$-0.32\,\mathrm{K}$** [`0.988`] | $1.313,\; 1.202$ |
| $6.6$ | `Full-BSE-0` | $0.29\,\mathrm{K}$ | $-0.86\,\mathrm{K}$ | **$-2.94,\; -2.38,\; -0.29\,\mathrm{K}$** | **$-1.08\,\mathrm{K}$** [`0.990`] | $1.257,\; 1.146$ |
| $4.5$ | $N_{\mathrm{FE}}=0$ | $1.77\,\mathrm{K}$ | $+1.77\,\mathrm{K}$ | $+13.72,\; +10.55,\; +11.47\,\mathrm{K}$ | $+2.55\,\mathrm{K}$ [`0.928`] | $1.381,\; 1.296$ |
| $4.5$ | `Dyn-BSE` ($\omega=0.20$) | $0.59\,\mathrm{K}$ | $+0.59\,\mathrm{K}$ | $+3.83,\; +5.81,\; +4.64\,\mathrm{K}$ | $+0.30\,\mathrm{K}$ [`0.973`] | $1.333,\; 1.228$ |
| $4.5$ | `Dyn-BSE` ($\omega=0.15$) | $0.09\,\mathrm{K}$ | $+0.09\,\mathrm{K}$ | $+1.01,\; +4.34,\; +2.56\,\mathrm{K}$ | **$-0.36\,\mathrm{K}$** [`0.985`] | $1.313,\; 1.203$ |
| $4.5$ | `TDA-BSE` | $0.39\,\mathrm{K}$ | $-0.39\,\mathrm{K}$ | **$-0.10$**, $+2.75,\; +1.39\,\mathrm{K}$ | **$-0.34\,\mathrm{K}$** [`0.991`] | $1.264,\; 1.174$ |
| $4.5$ | `Full-BSE-0` | $0.67\,\mathrm{K}$ | $-1.69\,\mathrm{K}$ | **$-4.84,\; -5.56,\; -1.29\,\mathrm{K}$** | **$-1.94\,\mathrm{K}$** [`0.971`] | $1.228,\; 1.113$ |

### 4. What This Implies for the Paired State at Even $m$
1. **Non-convergence:** True intra-sector non-paired gaps $\Delta_{\mathrm{np}}^{(h,h)}$ swing strongly across $N_e=6, 8, 10$ (odd/even ratios for `Dyn-BSE` $\omega=0.15\,E_C$: $23.2\times, 3.0\times, 6.1\times$ at $\epsilon=6.6$; $13.6\times, 2.4\times, 4.5\times$ at $\epsilon=4.5$) and depend sensitively on $\omega$.
2. **Fragility against the composite-fermion Fermi liquid (CFL):** Because the spectator magneto-exciton screening notch suppresses $V_1, V_3$ and $V_3/V_5$ ($1.325 \to 1.207 \to 1.146$ at $\epsilon=6.6$), the competing 0LL-like CFL state (both inside $(5,5)$, `CFL` overlap $0.949\text{--}0.988$, and globally in the exact 10-particle open-shell CFL sector $(0,2)$, `CFL` overlap $0.922\text{--}0.993$) drops sharply toward—and in several even-$m$ schemes below—the paired ground state ($\Delta_{\mathrm{glob}} = -0.34\,\mathrm{K}$ for `TDA-BSE` at $\epsilon=4.5$, $-0.32/-0.36\,\mathrm{K}$ for `Dyn-BSE` $\omega=0.15\,E_C$, and $-1.08$ to $-2.46\,\mathrm{K}$ for static `Full-BSE-0`/`SC-BSE-0`). Globally at $N_e=10$, even-$m$ pairing survives only in a narrow window of sufficiently retarded screening (`Dyn-BSE` $\omega=0.20\,E_C$: $+0.06/+0.30\,\mathrm{K}$; `TDA-BSE` at $\epsilon=6.6$ only: $+0.17\,\mathrm{K}$). Thus, there is a direct quantitative tension in effective 2-body models between strengthening the anti-Pfaffian 3-body channel and preserving bulk pairing stability against the CFL—confirming that multi-flavor cylinder iDMRG is required to establish both the thermodynamic-limit stability and activation gap of the even-$m$ state.

---

## Summary of Prior Revision Round 1 Changes (Retained and Verified)
- **Unrenormalized two-flavor ED overlaps (`BARE`, `DRESSED`, `RDM`, `COND`):** Replaced conditional $Q_0$-renormalized overlaps (`0.9277`, `0.9740`) with full-state metrics (`0.6976`, `0.7582` in the original $N_{\mathrm{exc}}\le 1$ model; `0.6572` aPf vs. `0.3395` Pf `BARE`, `0.6735` vs. `0.3487` `RDM` in full $N_{\mathrm{exc}}\le 2$ at $\epsilon=6.6$).
- **Lower-lying zero-overlap states & full $N_{\mathrm{exc}}\le 2$ ($\dim=77{,}369$):** Classified the lower $N_{\mathrm{exc}}\le 1$ states ($C_4=-e^{+i\pi/4}$ in $(3,3)$ and the $C_2$-degenerate $(K_x=2,4)$ doublet), restored $\langle Q_{1,\beta}|H_{\alpha\beta}|Q_{1,\alpha}\rangle$, diagnosed the 1-excitation $V_{\mathrm{eff}}^{\mathrm{1exc}} = V_0(1-x)/(1+x) < 0$ artifact, showed full $N_{\mathrm{exc}}\le 2$ lifts both states above $(3,3)$ aPf across all 4 regimes, and proved $N_{\mathrm{exc}}\le 3$ convergence on $N_e=4$ ($w_3 \le 2.5\%$) while candidly noting $w_2 \approx 0.13\text{--}0.18$ at $N_e=6$.
- **Screening audit & $N_e=10$ 3-body scaling:** Restated headline claims as a proposed mechanism, added `SC-BSE-0` and `Dyn-BSE`, extended untruncated 3-body splittings to $N_e=10(5,5)$ ($|\langle\mathrm{Pf}|\mathrm{aPf}\rangle|^2=0.0080$), and corrected the Hunt et al. (`1607.06461`) journal citation to *Nature Communications* **8**, 948 (2017).
- **Citation hygiene (Round 2 audit):** Verified every arXiv ID and exact arXiv title via the arXiv API across `SOLUTION.md` and `README.md`, added explicit `https://arxiv.org/abs/<id>` URLs to all 16 sources, listed both published journal and exact arXiv titles for Zibrov et al. (`1611.07113`), Jung & MacDonald (`1309.5429`), and Rezayi (`1704.03026`), and downloaded/inspected the three 2026 preprints (`2603.11162`, `2603.11182`, `2608.27444`) to list full exact authors, titles, and URLs.
