# Revision Round 2 Summary (`CHANGES.md`) for PC-000450 (Issue #11867)

This is **Revision Round 2** on Physics Commons issue `#11867` (building on Round 1, which withdrew the "irreconcilable double bind" and cooperative-THF uniqueness claims and added the self-consistent THF BdG solver and Gao STO test). Every calculation, extended-zone cross-check, mesh/Matsubara convergence test, and benchmark below is independently reproduced from scratch by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network access, clean under `python3 -W error`, runtime **79.73 s** from `/tmp` with `PYTHONPATH=""`, exit code `0`).

---

## Synced GitHub Issue Metadata for Issue #11867

Issue `#11867` still carries stale, truncated pre-Round-1 metadata in its title (`"...plasmon theory conflicts with unflattened"`), `Which open part` (truncated mid-sentence), and `Earlier submissions` (still containing the withdrawn `"irreconcilable double bind"` / `"destroyed >800x"` text). Please update the GitHub issue title and preamble fields on `#11867` to the following exact text (matching the revised `SOLUTION.md`):

**Revised Issue Title:**
`[PC-450] Solution: Microscopic Pairing Interaction in Magic-Angle Twisted Bilayer Graphene`

**Revised `### Which open part does this address?`:**
> Physics Commons problem **PC-000450** asks whether Cooper pairing in MATBG arises primarily from purely electronic interactions (plasmons, spin-valley, or Kohn–Luttinger fluctuations), from electron–phonon coupling, or from a cooperative electronic–lattice interplay amidst Coulomb-broadened bands, and requires quantitatively reconciling contrasting proximity-screening experiments from sub-nm to $\sim 40\text{ nm}$ with spectroscopic constraints on gap anisotropy, superfluid stiffness, and electron–phonon coupling.
>
> Four specific quantitative interfaces remained open across the published literature:
> 1. **Wagner et al. (PRB 109, 104504 (2024), `2308.10938`)** evaluated $K$-phonon pairing on HF-unflattened bands only at $d = 25\text{ nm}$ within the Thomas–Fermi approximation, explicitly leaving full multiband RPA screening (with Umklapp/overscreening), Basko RG enhancement ($\kappa_K = 3.2$), and continuous gate-distance $d \to 0.35\text{ nm}$ / STO screening open.
> 2. **Peng et al. (PRB 109, 045404 (2024), `2309.14767`)** and **Barrier et al. (PRX 16, 031040 (2026), `2412.01577`)** evaluated Grabowski–Sham dynamic plasmon Eliashberg theory—using the extended-zone disk-pair momentum average of Barrier SM eq. (27) / Peng eq. (2)—strictly on unrenormalized bare BM bands, omitting Coulomb Hartree/Fock band unflattening, $K$-phonons, and superfluid stiffness $D_s(l)$.
> 3. **Portolés et al. (Nat. Commun. 16, 4273 (2025), `2405.06793`)**, **Tanaka et al. (Nature 638, 99 (2025), `2406.13740`)**, and **Datta et al. (`2611.41612`)** established acoustic-phonon bounds ($\lambda_{\text{ac}} \sim 10^{-3}$), $T^{2\text{--}3}$ stiffness scaling, and Hartree-driven intraband THF stiffness at a single fixed $\xi = 10\text{ nm}$, leaving continuous $D_s(d)$ and its BKT consequences across screening platforms uncomputed.
> 4. **Wang et al. (`2402.00869`, `2407.11116`)** derived Kondo–Ward molecular $K$-phonon pairing at fixed $U_1 = 58\text{ meV}$ with an interpolated intermediate regime ($T_K \sim J_A$), without testing microscopic $U_1(d)$ and actual THF BdG gap/$T_c$ across sub-nm Barrier screening and Gao et al.'s (`2412.01578`) in-situ $\varepsilon_{\text{STO}}$ sweep.
>
> We resolve these four quantitative interfaces—establishing exclusion bounds on weak-coupling $K$-phonon + matrix-RPA BCS and Portolés-constrained static RPA Kohn–Luttinger pairing, mapping the Fock-screening survival vs. failure thresholds of dynamic plasmon Eliashberg theory under the actual extended-zone Barrier SM eq. (27) disk-pair average ($\eta_F \le 0.20$ survival vs. $\eta_F \ge 0.25$ Barrier inversion and $\eta_F \ge 0.30\text{--}0.35$ distant-gate collapse for $g = 8$; tightened to $\eta_F \ge 0.10\text{--}0.20$ Barrier inversion, $\eta_F \ge 0.10\text{--}0.25$ distant-gate collapse, and no simultaneous $\ge 0.1\text{ K}$ window across distant and close/STO platforms for $g = 4$), computing continuous THF stiffness $D_s(d, T)$ and actual THF BdG gap/$T_c$/$T_{\text{BKT}}$ across all five platforms, and uncovering a universal homogeneous-electrostatic obstruction on Gao et al.'s $\varepsilon_{\text{STO}} = 8{,}000 \to 19{,}000$ suppression together with sign and sensitivity limitations of the cooperative THF framework. Because **no single tested framework** yet quantitatively reconciles all five screening experiments (notably Gao et al.'s $\varepsilon_{\text{STO}}$ sweep) and all spectroscopic/stiffness constraints simultaneously, and because a non-perturbative treatment of the intermediate Kondo crossover ($T_K \sim J_A$) and inhomogeneous/nonlocal STO screening remains open, this work is classified as a `partial result`.

**Revised `### Earlier submissions this builds on`:**
> None.

---

## Verbatim Reviewer Request (Revision Round 2)

> 1. Please compute the momentum average in Result 3 as defined in Barrier et al. (arXiv:2412.01577) SM eq. (27), a pair average over k and p in disks of radius 2k_F (so |k−p| also reaches beyond the first mini-Brillouin zone), since verify.py (eval_plasmon_engine) instead averages uniformly over the mini-Brillouin-zone q mesh with q=0 removed; then restate the T_c values and η_F thresholds, or explain why your average is the right one and drop the statement that it matches theirs.

---

## 1. Exact Barrier et al. (`2412.01577`) SM Eq. (27) Formula & Implementation

We directly verified Barrier et al. (`arXiv:2412.01577v2`, Phys. Rev. X **16**, 031040 (2026), SM Sec. 7 & 10, pp. 19–20, 25–26, 45–46), Peng et al. (`arXiv:2309.14767`, PRB **109**, 045404 (2024), eqs. (1)–(3), (7), App. D eqs. (D3)–(D8)), and Sharma et al. (`arXiv:1909.02574`, PRR **2**, 022040(R) (2020), eq. (9)).

1. **Dropped incorrect statement**: Removed the Round-1 statement that a uniform 1st-mBZ $\mathbf{q} \ne 0$ mesh average matches Peng/Barrier's momentum average (and fixed the equation citations: Peng's momentum average is **eq. (2)**, with isotropic ansatz App. D **eq. (D4)**, gap equation **eq. (3)** / **eq. (D5)**, and analytical $Z_n$ benchmark App. D **eq. (D8)**; Barrier's momentum average is **SM eq. (27)**).
2. **Verbatim SM eq. (27) definition**:
   $$\langle\langle V(i\omega_n)\rangle\rangle = \frac{\sum_{\mathbf{k},\mathbf{p}} \Theta(k_c - |\mathbf{k}|)\,\Theta(k_c - |\mathbf{p}|)\, V(\mathbf{k}-\mathbf{p}, i\omega_n)}{\sum_{\mathbf{k},\mathbf{p}} \Theta(k_c - |\mathbf{k}|)\,\Theta(k_c - |\mathbf{p}|)}, \qquad k_c = 2 k_F,$$
   where $\mathbf{k}, \mathbf{p}$ lie in disks of radius $R = 2k_F$, so $\mathbf{Q} = \mathbf{k} - \mathbf{p}$ reaches $|\mathbf{Q}| \le 2R = 4 k_F$, extending **beyond the first mini-Brillouin zone** ($k_\theta = 0.03120\text{ \AA}^{-1} = 0.577\,G_M$, $G_M = 0.05405\text{ \AA}^{-1}$ at $\theta = 1.05^\circ$).
3. **Exact 2D continuum disk-overlap kernel & direct $(\mathbf{k}, \mathbf{p})$ cross-check**:
   Changing variables to $\mathbf{Q} = \mathbf{k} - \mathbf{p}$ gives the exact geometric identity (valid even for anisotropic $V(\mathbf{Q}, i\omega_n)$):
   $$\langle\langle V(i\omega_n)\rangle\rangle = \frac{1}{\pi R^2}\int_{|\mathbf{Q}|\le 2R} d^2\mathbf{Q}\; w_{\text{ov}}(|\mathbf{Q}|; R)\, V(\mathbf{Q}, i\omega_n), \qquad w_{\text{ov}}(Q; R) = \frac{2}{\pi}\!\left[\arccos\!\left(\frac{Q}{2R}\right) - \frac{Q}{2R}\sqrt{1 - \left(\frac{Q}{2R}\right)^2}\right].$$
   In `verify.py` (Module 3), we explicitly cross-checked this continuum kernel against a **brute-force discrete 2D $(\mathbf{k}, \mathbf{p})$ disk-pair sum** over all $N_{\text{disk}} = 805$ reciprocal-lattice points inside $|\mathbf{k}| \le 2k_F$ ($g = 4$, `20f_q20`), both excluding $\mathbf{k} = \mathbf{p}$ ($\mathbf{Q} \ne 0$) and including central Voronoi-disk $\mathbf{Q} = 0$ quadrature (`VOR-Q0`, matching Table 3B-2):
   - Dual-gate $25\text{ nm}$ ($\kappa = 6$): `k!=p`: $1.02867$ vs. $1.03397\text{ K}$ (`0.51%`) | `VOR-Q0`: $1.01589$ vs. $1.02107\text{ K}$ (`0.51%`)
   - Barrier $n = 0.0$ ($\kappa = 10$): `k!=p`: $0.74205$ vs. $0.74639\text{ K}$ (`0.58%`) | `VOR-Q0`: $0.73776$ vs. $0.74202\text{ K}$ (`0.57%`)
   - Barrier $n = 2.5$ ($\kappa = 10$): `k!=p`: $0.03938$ vs. $0.04016\text{ K}$ (`1.96%`) | `VOR-Q0`: $0.04244$ vs. $0.04313\text{ K}$ (`1.60%`)
   - Peng unscreened ($\kappa = 3.03$): `k!=p`: $1.57254$ vs. $1.58180\text{ K}$ (`0.59%`) | `VOR-Q0`: $1.52944$ vs. $1.53782\text{ K}$ (`0.55%`)
4. **Extended-zone Umklapp RPA polarizability (Barrier SM eq. (10))**:
   Evaluated $\Pi(\mathbf{Q}, i\omega) = \Pi(\mathbf{q}_0 + \mathbf{G}, i\omega)$ across all 19 moiré reciprocal vectors $|\mathbf{G}| \le 2 G_M$ (covering $|\mathbf{Q}|$ up to $2.068\,G_M > 4k_F$) with exact Bloch Umklapp overlaps $|M^{\text{HF}}_{ab}(\mathbf{k};\mathbf{q}_0,\mathbf{G})|^2$ (mirror symmetry verified to `0.0e+00`). The non-periodic Umklapp form factor causes $-\Pi(\mathbf{Q}, 0)/D(E_F)$ to decay rapidly outside the 1st mBZ:
   - $[0.001, 0.010]\text{ \AA}^{-1}$: `0.960`
   - $[0.010, 0.020]\text{ \AA}^{-1}$: `0.815`
   - $[0.020, 0.030]\text{ \AA}^{-1}$: `0.619`
   - $[0.030, 0.040]\text{ \AA}^{-1}$: `0.443`
   - $[0.040, 0.060]\text{ \AA}^{-1}$: `0.258`
   - $[0.060, 0.080]\text{ \AA}^{-1}$: `0.110`
5. **Central Voronoi-disk $\mathbf{Q} = 0$ radial quadrature (`VOR-Q0`)**:
   Instead of either keeping the singular discrete $\mathbf{Q}=0$ point (the Round-1 STO spike bug) or dropping the central cell (which introduces an $O(1/n_q)$ bias at the peak $w_{\text{ov}}(0; R) = 1$), `verify.py` integrates $|\mathbf{Q}| \le R_{\text{cell}}$ by 32-point cubic-clustered Gauss–Legendre radial quadrature using the small-$q$ Lindhard/$f$-sum-rule form $\Pi(r, i\omega > 0) = -D_0 r^2 / [r^2 + c_1(\omega) r_{\text{ring}}^2]$ matched smoothly to the first nonzero momentum ring $r_{\text{ring}}$.
6. **Two standard $k_F$ conventions at half-filling ($\nu = 2$) reported side by side**:
   - **$g = 8$ (two-Dirac-cone convention, Sharma et al. `1909.02574`; matching Peng Sec. IV.B $q_F \approx 0.15\text{ nm}^{-1}$ and Barrier SM Sec. 11.7 $g/2 = k_\theta/2 = 0.156\text{ nm}^{-1}$)**: $k_F = \sqrt{\pi n/2} = 0.01419\text{ \AA}^{-1}$, $R = 2k_F = 0.02838\text{ \AA}^{-1} = 0.525\,G_M$, $\max|\mathbf{k}-\mathbf{p}| = 4k_F = 0.05675\text{ \AA}^{-1} = 1.050\,G_M$.
   - **$g = 4$ (single-band Luttinger area $\pi k_F^2 = \frac{1}{2}A_{\text{mBZ}}$ per spin-valley)**: $k_F = \sqrt{\pi n} = 0.02007\text{ \AA}^{-1}$, $R = 2k_F = 0.04013\text{ \AA}^{-1} = 0.743\,G_M$, $\max|\mathbf{k}-\mathbf{p}| = 4k_F = 0.08026\text{ \AA}^{-1} = 1.485\,G_M$.

---

## 2. Before vs. After Tables: $\eta_F$ Thresholds and $T_c$ Values

### A. Summary of Restated $\eta_F$ Thresholds and Diagnostic Ratios (`20f_q20`)

| Diagnostic / Threshold | Before (Round 1: 1st-mBZ uniform, $\mathbf{q}\ne 0$) | After (Round 2: SM eq. (27), $g = 8$, $4k_F = 1.050\,G_M$) | After (Round 2: SM eq. (27), $g = 4$, $4k_F = 1.485\,G_M$) |
|---|---|---|---|
| **Weak-Fock survival window** | $\eta_F \in [0.00, 0.20]$ (all platforms $\ge 0.73\text{ K}$ except $d=3\text{ nm}$ at $0.16\text{--}0.32\text{ K}$) | $\eta_F \in [0.00, 0.20]$ (distant $0.85\text{--}2.20\text{ K}$; STO $0.35\text{--}0.68\text{ K}$; BLG $0.25\text{--}1.47\text{ K}$; $d=3\text{ nm}$ $0.042\text{--}0.116\text{ K}$) | **No single $\eta_F$ gives $\ge 0.1\text{ K}$ across both distant and close/STO platforms** (at $\eta_F=0$: distant $0.21\text{--}0.28\text{ K}$, close/BLG/STO $0.3\text{--}32\text{ mK}$; at $\eta_F=0.20$: BLG/STO $0.39/0.15\text{ K}$, distant $5\text{--}42\text{ mK}$) |
| **Barrier non-monotonicity onset** ($T_c(\text{Bar }0.25) > T_c(\text{Bar }0)$) | **$\eta_F \ge 0.25$** ($1.14 \to 1.29\text{ K}$ at $0.25$) | **$\eta_F \ge 0.25$** ($0.429 \to 0.741\text{ K}$ at $0.25$) | **$\eta_F \ge 0.10\text{--}0.20$** (marginal $0.0652 \to 0.0665\text{ K}$ at $0.10$; decisive $0.0491 \to 0.0968\text{ K}$ at $0.20$, $0.0053 \to 0.1174\text{ K}$ at $0.25$) |
| **Distant-gate collapse** ($d=40, 25\text{ nm}$, Bar $0$) | **$\eta_F \ge 0.40\text{--}0.50$** ($40\text{ nm} \le 10\text{ mK}$ at $0.40$; $25\text{ nm}$ $51\text{ mK}$ at $0.50$, $0$ at $\ge 0.75$) | **Tightened to $\eta_F \ge 0.30\text{--}0.35$** ($40\text{ nm}$ $2.5\text{ mK}$ at $0.35$, $0$ at $\ge 0.40$; $25\text{ nm}$ $41\text{ mK}$ at $0.35$, $11\text{ mK}$ at $0.40$, $0$ at $\ge 0.60$) | **Tightened to $\eta_F \ge 0.10\text{--}0.25$** ($40\text{ nm}$ $30\text{ mK}$ at $0.10$, $0$ at $\ge 0.25$; $25\text{ nm}$ $38\text{ mK}$ at $0.10$, $2.0\text{ mK}$ at $0.25$, $0$ at $\ge 0.30$) |
| **Barrier $n = 0 \to 2.5$ drop (Bare BM)** | $3.7\times$ ($1.466 \to 0.393\text{ K}$) | $5.2\times$ ($1.175 \to 0.227\text{ K}$) | **$17.2\times$** ($0.742 \to 0.043\text{ K}$) |
| **Barrier $n = 0 \to 2.5$ drop ($\eta_F = 0.00$)** | $4.9\times$ ($2.123 \to 0.435\text{ K}$) | **$7.1\times$** ($1.313 \to 0.184\text{ K}$) | **$29.1\times$** ($0.242 \to 0.0083\text{ K}$) |
| **Gao STO D1 ($\kappa=6, \eta_F=0$, $\varepsilon=8\text{k}\to 19\text{k}$)** | $0.6997 \to 0.6976\text{ K}$ ($-0.30\%$) | $0.2487 \to 0.2476\text{ K}$ ($-0.44\%$) | $0.0065 \to 0.0064\text{ K}$ (saturated) |
| **Dynamic LST soft-TO STO ($\eta_F=0$, $8\text{k}\to 19\text{k}$)** | $3.6145 \to 3.6163\text{ K}$ (rel. $4.91\times 10^{-4}$) | $2.1615 \to 2.1639\text{ K}$ (rel. $1.11\times 10^{-3}$) | $0.2300 \to 0.2303\text{ K}$ (rel. $1.50\times 10^{-3}$) |
| **Uniform $\kappa = 6 \to 9 \to 12 \to 18$ ($30\text{ nm}, \eta_F=0$)** | $3.541 \to 2.329 \to 1.813 \to 1.230\text{ K}$ | $2.039 \to 1.414 \to 1.159 \to 0.817\text{ K}$ | $0.237 \to 0.235 \to 0.250 \to 0.209\text{ K}$ |
| **Full-HF ($\eta_F=1$) + $3.2 g_K$ ($0.35 / 3 / 25 / 40\text{ nm}$)** | $1.589 / 1.717 / 0.000 / 0.000\text{ K}$ | $1.412 / 1.064 / 0.000 / 0.000\text{ K}$ | $1.109 / 0.375 / 0.000 / 0.000\text{ K}$ |

### B. Side-by-Side $T_c$ Comparison (K) on Representative Devices (`20f_q20`, Voronoi-regularized Fock)

Format in each cell: `1st-mBZ uniform` $\to$ **`SM27 g=8`** / **`SM27 g=4`**.

| $\eta_F$ | $d = 3\text{ nm}$ | $d = 25\text{ nm}$ | $d = 40\text{ nm}$ | Liu BLG | Bar $0$ | Bar $0.25$ | Bar $2.5$ | STO ($\kappa = 10$) |
|---:|---|---|---|---|---|---|---|---|
| Bare BM | 1.107 $\to$ **0.946** / **0.687** | 1.953 $\to$ **1.559** / **1.021** | 2.018 $\to$ **1.605** / **1.047** | 1.374 $\to$ **1.154** / **0.802** | 1.466 $\to$ **1.175** / **0.742** | 0.789 $\to$ **0.574** / **0.233** | 0.393 $\to$ **0.227** / **0.043** | 1.037 $\to$ **0.842** / **0.543** |
| 0.00 | 0.155 $\to$ **0.042** / **0.0003** | 3.405 $\to$ **1.911** / **0.210** | 3.706 $\to$ **2.202** / **0.276** | 0.734 $\to$ **0.252** / **0.0064** | 2.123 $\to$ **1.313** / **0.242** | 1.017 $\to$ **0.554** / **0.059** | 0.435 $\to$ **0.184** / **0.0083** | 0.758 $\to$ **0.354** / **0.032** |
| 0.10 | 0.181 $\to$ **0.053** / **0.0006** | 2.759 $\to$ **1.267** / **0.038** | 2.814 $\to$ **1.322** / **0.030** | 0.767 $\to$ **0.267** / **0.0075** | 1.799 $\to$ **0.948** / **0.065** | 1.041 $\to$ **0.575** / **0.067** | 0.448 $\to$ **0.194** / **0.010** | 0.757 $\to$ **0.350** / **0.030** |
| 0.15 | 0.205 $\to$ **0.064** / **0.0011** | 2.952 $\to$ **1.320** / **0.036** | 2.615 $\to$ **1.117** / **0.013** | 0.862 $\to$ **0.318** / **0.012** | 2.024 $\to$ **1.063** / **0.076** | 1.072 $\to$ **0.599** / **0.073** | 0.460 $\to$ **0.203** / **0.011** | 0.816 $\to$ **0.384** / **0.038** |
| 0.20 | 0.317 $\to$ **0.116** / **0.0054** | 3.156 $\to$ **1.356** / **0.042** | 2.296 $\to$ **0.847** / **0.0052** | 2.540 $\to$ **1.471** / **0.386** | 1.784 $\to$ **0.862** / **0.049** | 1.174 $\to$ **0.673** / **0.097** | 0.488 $\to$ **0.221** / **0.014** | 1.213 $\to$ **0.682** / **0.153** |
| 0.25 | 1.024 $\to$ **0.577** / **0.154** | 1.869 $\to$ **0.581** / **0.0020** | 1.159 $\to$ **0.286** / **0.0000** | 2.120 $\to$ **1.150** / **0.259** | 1.139 $\to$ **0.429** / **0.0053** | 1.295 $\to$ **0.741** / **0.117** | 0.606 $\to$ **0.294** / **0.029** | 0.984 $\to$ **0.518** / **0.097** |
| 0.30 | 0.891 $\to$ **0.489** / **0.124** | 0.911 $\to$ **0.181** / **0.0000** | 0.684 $\to$ **0.114** / **0.0000** | 1.876 $\to$ **0.971** / **0.197** | 0.493 $\to$ **0.117** / **0.0000** | 0.940 $\to$ **0.470** / **0.046** | 0.414 $\to$ **0.166** / **0.0083** | 0.956 $\to$ **0.498** / **0.094** |
| 0.35 | 0.894 $\to$ **0.496** / **0.133** | 0.386 $\to$ **0.041** / **0.0000** | 0.076 $\to$ **0.0025** / **0.0000** | 1.826 $\to$ **0.937** / **0.184** | 0.194 $\to$ **0.025** / **0.0000** | 0.860 $\to$ **0.416** / **0.037** | 0.255 $\to$ **0.084** / **0.0020** | 0.920 $\to$ **0.476** / **0.086** |
| 0.40 | 0.871 $\to$ **0.481** / **0.128** | 0.191 $\to$ **0.011** / **0.0000** | 0.010 $\to$ **0.0000** / **0.0000** | 1.650 $\to$ **0.808** / **0.140** | 0.084 $\to$ **0.0054** / **0.0000** | 0.855 $\to$ **0.413** / **0.038** | 0.215 $\to$ **0.067** / **0.0013** | 0.842 $\to$ **0.420** / **0.068** |
| 0.50 | 0.813 $\to$ **0.435** / **0.107** | 0.051 $\to$ **0.0007** / **0.0000** | 0.0011 $\to$ **0.0000** / **0.0000** | 1.324 $\to$ **0.586** / **0.075** | 0.016 $\to$ **0.0002** / **0.0000** | 0.988 $\to$ **0.500** / **0.058** | 0.215 $\to$ **0.068** / **0.0017** | 0.733 $\to$ **0.338** / **0.042** |
| 1.00 | 0.441 $\to$ **0.193** / **0.026** | 0.0000 $\to$ **0.0000** / **0.0000** | 0.0000 $\to$ **0.0000** / **0.0000** | 0.458 $\to$ **0.113** / **0.0016** | 0.0000 $\to$ **0.0000** / **0.0000** | 0.840 $\to$ **0.361** / **0.020** | 0.249 $\to$ **0.075** / **0.0012** | 0.142 $\to$ **0.029** / **0.0000** |

*Mesh & Matsubara convergence (Module 3A–3B)*: Verified across three momentum meshes (`20f_q10`, `20f_q20`, `24f_q24`, all with `VOR-Q0`) and three Matsubara/frequency resolutions `(45,65,nw48)` vs. `(90,120,nw48)` vs. `(90,120,nw96)` (agreeing to $\le 0.5\%$ in Matsubara truncation for $g = 8$ and $\le 1.6\%$ for $g = 4$).

---

## 3. Complete Record of File, Text, Citation, and Issue-Metadata Updates

1. **`verify.py`**:
   - Replaced the 1st-mBZ-only plasmon engine (`eval_plasmon_engine`) with the extended-zone engine (`build_ext_plasmon_engine`, `make_qsub_view`, `compute_ext_Pi`, `disk_overlap_weight`, `sm27_voronoi_q0_contrib`, `eval_plasmon_averages`, plus the inline direct 2D $(\mathbf{k}, \mathbf{p})$ disk-pair cross-check in `run_module3`) implementing Barrier SM eqs. (10) & (27) across 19 $\mathbf{G}$-vectors ($|\mathbf{G}| \le 2 G_M$), while also computing the 1st-mBZ uniform ($\mathbf{q} \ne 0$) average in the same pass for exact side-by-side comparison.
   - Added automated assertions checking extended-zone $\Pi(\mathbf{Q}, 0)$ decay, `0.0e+00` inversion symmetry, `< 1%` agreement between direct 2D $(\mathbf{k},\mathbf{p})$ disk summation and $w_{\text{ov}}$ (for $T_c > 0.1\text{ K}$), 3-mesh (`20q10` / `20q20` / `24q24`) and Matsubara convergence, and all restated SM eq. (27) $g=8$ and $g=4$ physics bounds.
   - Vectorized HF/RPA/Eliashberg/THF inner loops (exact analytical $2\times 2$ `eigh`, precomputed ground-state remote-remote polarization $\Pi_{rr}^{(0)}$, direct $2\times 2$ form-factor arithmetic, `brentq` root-finding, `sp_eigvalsh` top-1 eigenvalue, `20f_q10` view-slicing, exact `chiral` spectral degeneracies, and 4-worker Linux copy-on-write `fork` across independent devices with automatic sequential fallback) — keeping all results matching digit-for-digit while cutting total runtime to **79.73 s** (`< 1.5 min`).
2. **`SOLUTION.md`**:
   - **`## Result` (Result 3 & Result 4)**: Rewrote Result 3 around Barrier SM eq. (27) for both $g = 8$ and $g = 4$, dropped the false statement that the 1st-mBZ average matched Peng/Barrier, restated every $T_c$ value and tightened $\eta_F$ threshold, and updated the static/dynamic-LST STO plasmon numbers in Result 4.
   - **`## Which open part`**: Updated the plasmon summary to the exact SM eq. (27) $g = 8$ and $g = 4$ thresholds.
   - **`## Derivation` (Sec. 1 & Sec. 3)**: Corrected equation references (`Barrier SM eqs. (7)–(12), (26)–(29)`, `Peng eqs. (1)–(3), (7), App. D eqs. (D3)–(D8)`, `Sharma eq. (9)`), derived the exact disk-overlap continuum reduction $w_{\text{ov}}(|\mathbf{Q}|; 2k_F)$, documented the extended-zone Umklapp polarizability $\Pi(\mathbf{q}_0+\mathbf{G}, i\omega)$, the central Voronoi-disk $\mathbf{Q}=0$ radial quadrature, and both $k_F$ conventions ($g=8$ and $g=4$). Updated Module 2 Hermiticity error printout to `1.0e-17`.
   - **`## Verification`**: Updated runtime to `79.73 s`, fixed Peng benchmark label to `App. D eq. (D8)`, added extended-zone $\Pi(\mathbf{Q}, 0)$ decay and direct 2D $(\mathbf{k},\mathbf{p})$ disk-sum cross-check benchmarks, replaced Tables 3A and 3B with full SM eq. (27) convergence and 13-point tables (`g=8`, `g=4`, and 1st-mBZ baseline), and updated Module 3D numbers.
   - **`## Sources`**: Corrected author initials from `I. Perego` to `M. Perego` in Portolés et al. (`2405.06793`) and from `J. Mestre-Torà, I. Perego` to `A. Mestre-Torà, M. Perego` in Mestre-Torà et al. (`2606.14685`); swapped `S.-Y. Peng` to the correct paper (`2402.00869`, not `2407.11116`); added newly downloaded and read Sharma et al., Phys. Rev. Res. **2**, 022040(R) (2020), `arXiv:1909.02574`.
   - **`## Comparison with known results`**: Updated points 2 and 4 with the restated SM eq. (27) $g = 8$ and $g = 4$ thresholds and updated STO/LST numbers.
3. **GitHub Issue `#11867` metadata sync**:
   - Provided the exact copy-paste-ready **Revised Issue Title**, **Revised `Which open part does this address?`**, and **Revised `Earlier submissions this builds on`** (`None.`) in the top section of this `CHANGES.md` to replace the stale, truncated pre-Round-1 fields on `#11867`.
