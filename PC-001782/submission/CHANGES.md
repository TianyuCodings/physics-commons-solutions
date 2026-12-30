# Revision Summary for PC-001782 (Revision Round 2 — Addressing Issue #11671 Comment 4)

This revision addresses every technical request raised by the reviewer in Comment 4 of Issue #11671 (`pc-intake:revision-2`), builds cleanly on Revision Round 1 (Comment 2: removal of 8-valent `BCC` and 4-valent `DIAMOND` via exact 3D Voronoi polyhedron audit, addition of pyrochlore `PYRO`, and removal of completeness/uniqueness claims), updates every dependent theorem, table, formula, and numerical verification across `SOLUTION.md`, `verify.py`, and `README.md`, and verifies all results cleanly from scratch (`python3 -W error verify.py`, exit code `0`, wall-clock runtime `184.55 s`).

---

## Request 1: Lattice-Fixed Lorentzian Normalization ($C_L / C_E^2 = \mathcal{R}_\Gamma$) on `PYRO` and Withdrawal of `PYRO-tri3`, `PYRO-hex6`, `PYRO-all`

### What the reviewer pointed out
- On `PYRO`, the previous submission normalized each loop set with a separate $C_L$ rather than a single Lorentzian normalization fixed by the lattice geometry.
- Under the full-graph engine, $C_L/C_E^2 = 32/3$ identically for all `FCC` loop sets, whereas on `PYRO` the ratio was $2, 2/9, 18/49, 1/2$ for `tri3`, `hex6`, `all`, and `invlen` respectively.
- Only `PYRO-invlen` agreed at small angle with the $(c,p)$-reduced bracket $\{V, H_E\}$, so `tri3`, `hex6`, and `all` produced $4$, $4/9$, and $36/49$ times the classical Lorentzian Hamiltonian $H_L$.
- Requested enforcing one lattice-fixed Lorentzian normalization and correcting or withdrawing the inconsistent models and every number depending on them (including the upper bounce density `2.3232` from `PYRO-tri3`).

### How we addressed Request 1
1. **Derived the universal lattice-fixed Lorentzian normalization ratio $\mathcal{R}_\Gamma$ (Derivation Sec. 1):**
   Because $H_E^{\mathrm{phys}} \propto H_E^{\mathrm{raw}}/C_E$ fixes the continuum Euclidean limit and $H_L^{\mathrm{phys}}$ is quadratic in $K^{\mathrm{phys}} \propto \{V, H_E^{\mathrm{phys}}\}$, the classical ratio $\mathcal{R}_\Gamma := C_{L,\mathrm{cl}}/C_E^2$ is strictly fixed by lattice geometry alone:
   $$\mathcal{R}_\Gamma = \frac{z\,\ell_e^6\,(1+\chi_\perp^\Gamma)}{864\,\kappa_v\,V_{\mathrm{cell}}\,A_f^2} = \begin{cases} 1/3 & (\mathrm{SC}), \\ 32/3 & (\mathrm{FCC}), \\ 1/2 & (\mathrm{PYRO}), \\ 5/192 & (\mathrm{PERM}). \end{cases}$$
   Verified in `verify.py` across `SC` (`1/3`), all four `FCC` loop sets including newly added `FCC-invlen` (`32/3`), `PYRO-invlen` (`1/2`), and `PERM-invlen` (`5/192`).
2. **Identified the exact mathematical root cause (Unified Minkowski Linear-Gradient Obstruction, Theorem 3C):**
   Working on the exact 4D invariant phase space $\mathcal{P}_4 \cong T^*S^2$ (see Request 2), flat Minkowski space $(\alpha, \beta) = (0,0)$ exhibits a spurious linear gradient in the transverse connection coordinate $\beta$:
   $$\left.\frac{\partial H_{E,0}^{\mathrm{raw}}}{\partial\beta}\right|_0 = \frac{9\sqrt{2}}{4}\,(w_3 - 2w_6)\quad (\mathrm{PYRO}), \qquad \left.\frac{\partial H_{E,0}^{\mathrm{raw}}}{\partial\beta}\right|_0 = \frac{8}{3}\,(2w_4 - 3w_6)\quad (\mathrm{PERM}).$$
   - On `PYRO`, vertex inversion symmetry eliminates $x_b$ from $Q_v^{\mathrm{PYRO}}$, protecting $H_L(0) = 0$ identically; however, at small $\alpha > 0$, $\partial V_0/\partial p_\beta = O(\alpha)$ couples to $\partial H_{E,0}/\partial \beta = O(1)$ inside the full bracket $\{V, H_E\}_{4\mathrm{D}}$, contaminating $K_{\mathrm{tot}}$ at **leading classical order**:
     - `PYRO-tri3` ($w_3=1, w_6=0$): $K_{\mathrm{full}}/K_{\mathrm{red}} = 2$, $C_L/C_E^2 = 2 = 4 \times \frac{1}{2}$;
     - `PYRO-hex6` ($w_3=0, w_6=1$): $K_{\mathrm{full}}/K_{\mathrm{red}} = 2/3$, $C_L/C_E^2 = 2/9 = \frac{4}{9} \times \frac{1}{2}$;
     - `PYRO-all` ($w_3=1, w_6=1$): $K_{\mathrm{full}}/K_{\mathrm{red}} = 6/7$, $C_L/C_E^2 = 18/49 = \frac{36}{49} \times \frac{1}{2}$;
     - **`PYRO-invlen` ($w_3=1/3, w_6=1/6$): $\partial_\beta H_E|_0 = 0$, $K_{\mathrm{full}}/K_{\mathrm{red}} = 1$, $C_L/C_E^2 = 1/2 = 1 \times \mathcal{R}_{\mathrm{PYRO}}$ (unique).**
   - On `PERM`, lack of inversion symmetry activates $\partial^2 V_0/\partial p_\beta^2|_0 \neq 0$, turning the same $\partial_\beta H_E|_0 \neq 0$ obstruction into the $O(\ell_e^{-2})$ flat-space anomaly $H_{L,0}(0) = -\frac{8}{243}(3w_6 - 2w_4)^2$, likewise canceled uniquely by inverse-perimeter weighting $w_\alpha = 1/n_\alpha$ ($C_L/C_E^2 = 5/192 = \mathcal{R}_{\mathrm{PERM}}$).
3. **Withdrew `PYRO-tri3`, `PYRO-hex6`, and `PYRO-all` and every dependent number:**
   Removed all cosmological models and predictions derived from `PYRO-tri3`, `PYRO-hex6`, and `PYRO-all` — including the upper bounce density `2.3232` (`2.323152`), $\Lambda_{\mathrm{eff}}/\Lambda_{\mathrm{eff}}^{\mathrm{I}} = 4.898322$, $c_\rho = -1.78032$, and all `PYRO-tri3/hex6/all` entries in Theorems 3–4. Retained them strictly as diagnostic counterexamples inside Theorem 3C demonstrating the exact failure factors $4, 4/9, 36/49$.

---

## Request 2: Non-Invariance of the 2D $(c,p)$ Ansatz on `PYRO` and `PERM`, Exact 2D Invariance Proof on `SC`/`FCC`, and Exact 4D $T^*S^2$ Dynamics

### What the reviewer pointed out
- On `PYRO` and `PERM` (including `invlen`), the 2-variable $(c,p)$ ansatz is **not** preserved by full-graph dynamics: at edge angle $\theta = 1$, already the Euclidean gradient $\partial H_E/\partial \vec{p}_e$ has a nonzero transverse component ($\approx 0.048$ vs $0.43$ parallel on `PYRO-tri3`, and $\approx 0.0045$ vs $0.031$ parallel on `PERM-invlen`, whereas it vanishes on `FCC`).
- Requested either deriving the dynamics on the larger invariant phase space or withdrawing the Theorem 4 bounce, cosmological-constant, and anti-gravity predictions (and the related Theorem 3 profiles as cosmological Hamiltonians) for `PYRO` and `PERM`.

### How we addressed Request 2 (Both Withdrawal of 2D Claims + Exact 4D Invariant Derivation)
1. **Reproduced the reviewer's exact transverse components and proved 2D non-invariance on `PYRO`/`PERM` (Theorem 3A):**
   Direct full-graph evaluation at $\theta = 1$ in `verify.py` confirms:
   - `PYRO-tri3*` (diagnostic): $|\partial H_E/\partial \vec{p}_s|_\perp = 0.048353$ vs $+0.427894$ parallel (ratio $0.1130$); $|\dot{\vec{p}}_{s,E}|_\perp = 0.865334$ vs $+0.235599$ parallel;
   - `PYRO-invlen`: $|\partial H_E/\partial \vec{p}_s|_\perp = 0.043921$ vs $+0.388677$ parallel (ratio $0.1130$); $|\dot{\vec{p}}_{s,E}|_\perp = 0.172071$ vs $+0.106457$ parallel; total $|\partial H_{\mathrm{eff}}/\partial p_\beta|/|\partial H_{\mathrm{eff}}/\partial p_\alpha| = 0.124$;
   - `PERM-invlen`: $|\partial H_E/\partial \vec{p}_s|_\perp = 0.004486$ vs $+0.030935$ parallel (ratio $0.1450$); $|\dot{\vec{p}}_{s,E}|_\perp = 0.241441$ vs $+0.226014$ parallel; total $|\partial H_{\mathrm{eff}}/\partial p_\beta|/|\partial H_{\mathrm{eff}}/\partial p_\alpha| = 16.692$.
2. **Withdrew ALL 2D $(c,p)$ cosmological predictions for `PYRO` and `PERM`:**
   - Withdrew all 2D Theorem 4 bounce densities (`PYRO-tri3` `2.3232`, `PYRO-invlen` `1.3999`, `PERM(1/n)` `1.5870`), emergent cosmological constants (`4.8983`, `5.9383`), low-density $c_\rho$ values (`-1.7803`, `-2.5777`), and the 2D universal anti-gravity claim ($G_\alpha^{\mathrm{PERM}}/G = -0.278474 < 0$ for all $\beta > 0$).
   - Explicitly reclassified the 1D profiles $f_E(\theta), f_L(\theta)$ of `PYRO-invlen` and `PERM-invlen` in Theorem 3D strictly as **instantaneous FLRW-slice evaluations** (NOT closed 2D cosmological Hamiltonians).
3. **Proved and numerically verified strict 2D full-graph invariance of BOTH $H_E$ and $H_L$ on `SC` and `FCC` (Theorems 1C & 2):**
   - Under the orientation-preserving crystallographic space group $G_\Gamma^+$, `SC` ($|\mathrm{Stab}_{G^+}(e_0)| = 4$, $C_4$) and `FCC` ($|\mathrm{Stab}_{G^+}(e_0)| = 2$, $C_2$) satisfy $\mathrm{Fix}(G_\Gamma^+) = \mathcal{P}_{\mathrm{cosmo}} = \{(c,p)\}$ (2D). By Kamiński–Liegener (`arXiv:2009.06311`, Theorem 1), BOTH $H_E$ and $H_L$ full-graph flows are strictly tangent to 2D $(c,p)$.
   - Independently verified numerically in `verify.py` at $\theta = 1$ for BOTH $H_E$ and $H_L$ (via Euler's homogeneous adjoint identity for $H_L$) across `SC`, `FCC-tri3`, `FCC-sq4`, `FCC-all`, and `FCC-invlen`: all transverse components vanish to numerical FD precision (`dH_E/dp` & `p_dot_E` $\le 1.2\times 10^{-9}$; `dH_L/dp` & `p_dot_L` relative error $\le 6\times 10^{-10}$).
4. **Derived and solved the exact 4D invariant phase space $\mathcal{P}_4 = \mathrm{Fix}(G_\Gamma^+) \cong T^*S^2$ on `PYRO` and `PERM` (Theorems 1C, 3B, & 4B):**
   - Because `PYRO` and `PERM` have trivial proper oriented-edge stabilizer $|\mathrm{Stab}_{G^+}(e_0)| = 1$ plus a single edge-reversing proper $C_2$ rotation $R_{\mathrm{rev}}$, their minimal $G_\Gamma^+$-invariant symplectic submanifold is **4-dimensional**: $\mathcal{P}_4 = \mathrm{Fix}(G_\Gamma^+) \cong T^*S^2$.
   - Constructed exact global Darboux coordinates $(\alpha, \beta, p_\alpha, p_\beta)$ ($\Omega = |E|(dp_\alpha\wedge d\alpha + dp_\beta\wedge d\beta)$), proved **exact Gauss closure $G_v \equiv \mathbf{0}$ everywhere on $T^*S^2$** (so $(\beta, p_\beta)$ is a genuine gauge-invariant physical degree of freedom), derived exact closed factorizations for $Q_v^{\mathrm{PYRO}}$ and $Q_v^{\mathrm{PERM}}$, and obtained the one-line exact full-graph Lorentzian formula $H_{L,0} = \frac{1}{12z\kappa_v}\nabla_{\vec{x}} V_0\cdot\nabla_{\vec{x}} Q_v(\vec{k}_{s0})$, verified against `FullLQGDualEngine` to $1.4\times 10^{-17}$ (`PYRO`) and $8.7\times 10^{-19}$ (`PERM`) and generic 4D $H_E$ tangency to $\le 1.5\times 10^{-10}$.
   - Solved the exact 4D fixed-$\mu_0$ massless-scalar cosmology (with exact 3rd-order 4-variable Taylor jets `Jet3` and exact 16$\times$16 2D FFT of $\vec{E}(\alpha,\beta)$):
     - **`PYRO-invlen`:** Massless transverse mode ($\partial_\beta^2\hat{H}_g|_0 = 0$) with secular logarithmic drift $r(\alpha) \simeq \frac{\sqrt{2}}{6}\gamma_{\mathrm{BI}}^2\alpha\ln(\alpha/\alpha_0)$ ($c_1 = \frac{\sqrt{2}}{3}\gamma_{\mathrm{DL}}^2 = 0.02659754$); undergoes a **clean non-singular 4D bounce** at $(\alpha_b,\beta_b,r_b) = (0.640743, +0.049678, +0.048345)$ ($\hat{Q}_b = 0.982277$, $+3.57\%$ density shift vs the inconsistent 2D slice, err $1.1\times 10^{-12}$) and converges exponentially to a **strictly hyperbolic non-FLRW vacuum attractor** $(\alpha_*,\beta_*,r_*) = (1.076622, +0.367289, +0.484951)$, $\hat{Q}_* = 1.188132$, eigenvalues $(-0.286008, -0.167903, -0.049798)$, shifting $(aH)^2$ by $-0.81\%$; robust even at $r(0.01) = 0.01$ ($\alpha_0 \sim 10^{-35}$).
     - **`PERM-invlen`:** Planck-mass transverse mode ($f_E(0,\beta) \sim +\frac{1}{6}\beta^2$, $f_L(0,\beta) \sim -\frac{40}{81}\beta^2$, $\partial_\beta^2\hat{H}_g|_0 = \frac{80}{81}+\frac{107}{81}\gamma_{\mathrm{BI}}^2 = 1.062187$ at $\gamma_{\mathrm{DL}}$). At $\gamma_{\mathrm{DL}}$ (and $\beta_{\mathrm{BI}} = 0.10$), hits a temporary volume minimum $(0.57445, -0.00165, +0.04728)$ ($+4.08\%$ shift) then collapses within finite proper time ($\Delta\tau = 6.1858$ at $\gamma_{\mathrm{DL}}$; $7.8928$ at $\beta_{\mathrm{BI}} = 0.10$) to a **degenerate-tetrahedron zero-volume singularity $Q_v \to 0$** ($(1-x_a)^2-2x_b^2 \to 0^+$ at $(0.9628,+0.4050,+0.8644)$), **refuting the earlier inconsistent 2D emergent de Sitter and universal anti-gravity claims**. (At larger $\beta_{\mathrm{BI}} = 0.50$, the Euclidean term stabilizes non-singular deformed expansion reaching $(0.8316,+0.1750,+0.1614)$, $\hat{Q} = 0.9167$.)

---

## Request 3: Complete Synchronization of Issue Text, Metadata, and `README.md`

### What the reviewer pointed out
- The public issue text (title still citing valence 8, open-part and builds-on fields still describing five lattices including `BCC` and `DIAMOND`) and the materials `README.md` (still carrying the original five-lattice theorems) had not been updated to match the revised `SOLUTION.md`.

### How we addressed Request 3
1. **Rewrote `/workspace/submission/PC-001782/README.md` synced 100% with the revised `SOLUTION.md`:**
   `README.md` now matches `SOLUTION.md` verbatim across all 7 sections plus the `# PC-1782` header and updated `## Reproduce` instructions (`python3 -W error verify.py`, `184.55 s`, exit `0`). Zero active five-lattice, `BCC`, `DIAMOND`, valence-8, `PYRO-tri3`, or 2D `PERM` anti-gravity claims remain.
2. **Synced every issue-mapped section in `SOLUTION.md` and verified zero GitHub truncation:**
   - `## Result`: `3360 / 3400` chars `[PASS]`
   - `## Which open part`: `1340 / 1400` chars `[PASS]` (zero mention of `BCC`, `DIAMOND`, or valence 8)
   - `## Comparison with known results`: `2258 / 2400` chars `[PASS]`
   - `## Sources`: `2010 / 2700` chars `[PASS]`
3. **Provided updated public issue metadata below** (including revised title removing valence 8) for direct sync onto GitHub Issue #11671.

---

## Summary Table: Old vs Revised Numbers & Status

| Quantity / Claim | Previous Revision (Round 1 / Old Issue) | Revised Submission (Round 2) |
|---|---|---|
| Public issue title & `README.md` | Valence `4, 6, 8, 12`, 5 lattices (`BCC`, `DIAMOND` in old issue/README) | **Valence `4, 6, 12`**, 4-lattice 1-face-per-edge Voronoi suite `{SC, FCC, PYRO, PERM}`; `README.md` 100% synced with `SOLUTION.md` |
| Minimal $G_\Gamma^+$-invariant phase space | Implicitly assumed 2D $(c,p)$ on all lattices | **Proved & verified:** 2D $(c,p)$ on `SC` ($C_4$) & `FCC` ($C_2$); **4D $T^*S^2$** on `PYRO` & `PERM` ($|\mathrm{Stab}_{G^+}(e_0)| = 1$) |
| Full-graph $H_E$ & $H_L$ invariance check | Not tested on full graph | Directly verified at $\theta=1$: **zero** transverse flow on `SC` & all 4 `FCC` loop sets; **nonzero** on `PYRO` (`0.0439/0.3887`) & `PERM` (`0.00449/0.03094`) |
| Lattice-fixed Lorentzian ratio $C_L/C_E^2$ | Separate $C_L$ per `PYRO` loop set (`2, 2/9, 18/49, 1/2`) | Single lattice-fixed $\mathcal{R}_\Gamma$: `SC` `1/3`, all `FCC` (`tri3, sq4, all, invlen`) `32/3`, `PYRO-invlen` `1/2`, `PERM-invlen` `5/192` |
| `PYRO-tri3`, `PYRO-hex6`, `PYRO-all` models | Included as active cosmological models (`rho_b = 2.3232`, `Lam = 4.8983`, `c_rho = -1.7803`) | **WITHDRAWN** (violate classical $H_L$ by factors $4, 4/9, 36/49$ due to $\partial_\beta H_E|_0 \propto w_3-2w_6 \neq 0$) |
| `FCC` loop sets (strictly 2D-invariant) | `FCC-tri3`, `FCC-sq4`, `FCC-all` | Added **`FCC-invlen`** ($\theta_b=0.9028$, $\rho_b/\rho_c^{\mathrm{I}}=0.492232$, $\Lambda/\Lambda^{\mathrm{I}}=0.395851$, $G_\alpha/G=+0.574592$, $c_\rho=-8.63377$) |
| Strictly 2D-invariant cosmological ranges ($\bar\mu, \gamma_{\mathrm{DL}}$) | $\rho_b/\rho_c^{\mathrm{I}} \in [0.4684, 2.3232]$, $\Lambda/\Lambda^{\mathrm{I}} \in [0.3234, 5.9383]$, $c_\rho \in [-9.1392, -1.7803]$ | **`SC` & `FCC` only:** $\rho_b/\rho_c^{\mathrm{I}} \in [0.468399, 1.000000]$, $\Lambda/\Lambda^{\mathrm{I}} \in [0.323355, 1.000000]$, $G_\alpha/G \in [+0.527710, +0.752986]$, $c_\rho \in [-9.13916, -4.16927]$ |
| `PYRO-invlen` cosmological dynamics | Inconsistent 2D $(c,p)$ slice ($\rho_b/\rho_c^{\mathrm{I}} = 1.3999$) | **Withdrawn 2D; solved exact 4D $T^*S^2$ (fixed $\mu_0$):** massless transverse mode, clean 4D bounce ($+3.57\%$ density shift) to hyperbolic non-FLRW attractor $(1.076622,+0.367289,+0.484951)$, $\hat{Q}_* = 1.188132$ |
| `PERM-invlen` cosmological dynamics & anti-gravity | Inconsistent 2D $(c,p)$ slice ($\rho_b/\rho_c^{\mathrm{I}} = 1.5870$, $\Lambda/\Lambda^{\mathrm{I}} = 5.9383$, universal $G_\alpha/G = -0.2785 < 0$) | **Withdrawn 2D & refuted anti-gravity; solved exact 4D $T^*S^2$ (fixed $\mu_0$):** Planck-mass mode ($\partial_\beta^2\hat{H}_g|_0 = 1.062187$), temporary bounce ($+4.08\%$ shift) then **finite-time $Q_v \to 0$ collapse** ($\Delta\tau = 6.1858$ at $\gamma_{\mathrm{DL}}$; $7.8928$ at $\beta_{\mathrm{BI}}=0.10$); Euclidean-stabilized deformed expansion at $\beta_{\mathrm{BI}}=0.50$ |
| Theorem 5 $O(t)$ volume fluctuations | Unchanged on `{SC, FCC, PYRO, PERM}` | Confirmed unchanged: $7.0000\times$ (`PYRO`) and $3.5000\times$ (`PERM`) $P=12$ enhancement over `SC` |
| `verify.py` verification runtime | Previous script (no full-graph invariance or 4D ODEs) | `python3 -W error verify.py` exits `0` in `184.55 s` (`T1: 7.5s, T2: 39.0s, T3: 100.2s, T4: 27.3s, T5: 10.5s`) |

---

## Updated Public Issue Metadata

- **Previous Issue Title (Issue #11671):**
  `[PC-1782] Solution: Effective loop quantum cosmology Hamiltonians derived from the full LQG Thiemann constraint on spin-network lattices of valence 4, 6, 8, 12`
- **Revised Issue Title (for Issue #11671 update — removes valence 8 and matches Revision Round 2 scope):**
  `[PC-1782] Solution: Full-LQG effective cosmological dynamics on 1-face-per-edge Voronoi-dual lattices of valence 4, 6, 12 (2D FLRW invariance on SC/FCC and 4D T*S^2 reduction on PYRO/PERM)`
- **Claim:** `partial result`
- **Synced Issue Body Sections (verified under GitHub field truncation limits):**
  - `## Result`: `3360 / 3400` chars
  - `## Which open part`: `1340 / 1400` chars
  - `## Comparison with known results` (builds-on field): `2258 / 2400` chars
  - `## Sources`: `2010 / 2700` chars
- **Synced Materials `README.md`:** `/workspace/submission/PC-001782/README.md` has been completely regenerated directly from the revised `SOLUTION.md` (plus `# PC-1782` title header and `## Reproduce` instructions), eliminating all stale five-lattice, `BCC`, `DIAMOND`, valence-8, `PYRO-tri3/hex6/all`, and 2D `PERM` anti-gravity statements.
