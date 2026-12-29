# Revision Summary (`CHANGES.md`) — Response to Reviewers on Issue `#11803` (PC-005353)

Every point raised by the reviewers on issue `#11803` has been addressed directly, with all dependent calculations regenerated from scratch and verified by `verify.py` (`python3 -W error`, exit `0` in `216.8 s`).

---

## Reviewer Request 1: Converge N$^3$LO Fits, Prove Multi-Start Stability, Report Fitted LECs, and Regenerate Dependent Numbers

**Critique**: The previous 8-parameter $^3S_1$–$^3D_1$ fits stopped at `max_nfev = 160` (`status = 0`), `verify.py` failed its own $^3$H cutoff-spread assertion (`0.179 MeV` vs `0.16` limit) on rerun, and raising the evaluation limit shifted $^3$H binding energies by up to `~1.3 MeV`.

**Exact root cause & fix**:
1. **Reproduced the exact `#11803` failure** (`verify.py` Suite 4 diagnostic & Table 5.1b): In the old redundant 8-parameter $^3S_1$–$^3D_1$ basis (`max_nfev = 160`), all six N$^3$LO fits terminated unconverged (`statuses = [0, 0, 0]` for both `dless` and `dfull`). Raising `max_nfev` to `2000` let the unitarily redundant off-shell contacts drift along nearly flat directions, shifting 2NF-only $B(^3\text{H})$ by up to **$-1.27\text{ MeV}$** (`dless(500)`: $7.8342 \to 6.5644\text{ MeV}$, $\Delta_\Lambda: 0.8770 \to 2.1254\text{ MeV}$; `dfull(550)`: $8.7607 \to 8.1834\text{ MeV}$, $\Delta_\Lambda: 0.0587 \to 0.4481\text{ MeV}$).
2. **Adopted the non-redundant RKE18 minimal 21-contact N$^3$LO basis** (`arXiv:1711.08821` Sec. 2 Eqs. (2.11)–(2.12)): Removed the 3 unitarily redundant off-shell $Q^4$ contact operators ($\hat D_{^1S_0} = \hat D_{^3S_1} = \hat D_{^3SD_1} = 0$), removed the artificial ridge penalty, removed the 160-evaluation cap (`max_nfev = 2000`, `xtol = ftol = gtol = 1e-11`), enforced the zero-bound-state virtual-state branch in $^1S_0$, and asserted `res.status > 0`, `nb_1S0 == 0`, and `nb_3SD1 == 1` on **every single channel of all 48 fitted RKE18 models**.
3. **5-start stability audit on all 6 N$^3$LO models** (`verify.py` Table 4.0): Across 5 distinct starting points per channel in $^1S_0$, $^3S_1$–$^3D_1$, and $^3P_2$–$^3F_2$, `4/5` to `5/5` starts converge in `15–35` evaluations (`^3S_1-^3D_1`) to the **exact same global physical minimum** with maximum relative LEC spread $1.09\times 10^{-8}$ to $2.04\times 10^{-4}$ (every non-matching start lands in a high-cost local basin $\ge 9.5\times$ worse; zero competing low-cost minima).
4. **All fitted LECs reported**: `verify.py` Table 4.1 prints every fitted contact constant for all 24 LO–N$^3$LO models, and `SOLUTION.md` tabulates all 21 N$^3$LO contact LECs for all 6 N$^3$LO models.
5. **Cross-checked alternative RKE18 minimal basis** (`1711.08821` Sec. 7, using $(p'^2+p^2)^2$ in $S$ and $p^2(p'^2+p^2)$ in $SD$) to quantify the off-shell 2NF-only $^3$H ambiguity ($0.11\text{–}0.35\text{ MeV}$).

### Old (`#11803`) vs New (`PC-005353`) N$^3$LO 2NF-Only $^3$H Binding Energies & Dependent Numbers

| Quantity | Old `#11803` (unconverged 8-param, `eta_sat=1`) | New `PC-005353` (converged RKE18, `eta_sat=0`) | Change / Impact |
|---|---|---|---|
| `dless_N3LO` $B(^3\text{H})$ (450, 500, 550) | `7.684, 7.834, 8.576` ($\Delta_\Lambda = 0.891$) | **`8.5656, 8.3418, 7.9922`** ($\Delta_\Lambda = \mathbf{0.5735}$) | Old fits had `status=0`; monotonic $\Lambda$-dependence restored |
| `dfull_N3LO*` $B(^3\text{H})$ (450, 500, 550) | `8.887, 8.872, 8.756` ($\Delta_\Lambda = 0.131$, failed `<0.16` on rerun) | **`8.8306, 8.5884, 8.2796`** ($\Delta_\Lambda = \mathbf{0.5510}$) | **Old $6.8\times$ smaller spread claim WITHDRAWN**: spreads are nearly identical ($0.551$ vs $0.574\text{ MeV}$) |
| RKE18 alt. basis (`1711.08821` Sec. 7) | Not computed | `dless`: `8.7037, 8.5172, 8.3410` ($\Delta_\Lambda = 0.3627$); `dfull*`: `8.6366, 8.4766, 8.2816` ($\Delta_\Lambda = 0.3550$) | Confirms equal spreads ($0.355$ vs $0.363\text{ MeV}$) and $0.11\text{–}0.35\text{ MeV}$ off-shell shift |
| `dless_N3LO(500)` $S+P / D$ RMS, $P_D$ | `0.398 / 0.460 deg`, `P_D=5.09%` | **`0.400 / 0.460 deg`, `P_D=3.45%`** | Converged canonical minimal basis |
| `dfull_N3LO*(500)` $S+P / D$ RMS, $P_D$ | `0.394 / 0.415 deg`, `P_D=2.54%` | **`0.379 / 0.436 deg`, `P_D=3.74%`** | Pure published terms (`eta_sat=0`), converged minimal basis |
| BUQEYE $\Lambda_b$ All-18 NNLO `(2,3)` | `550` vs `714 MeV` | **`550 [524,577]` vs `713 [675,755] MeV`** | Complete NNLO advantage unchanged |
| BUQEYE $\Lambda_b$ All-18 N$^3$LO$^*$ `(2,3,4)` | `499` vs `521 MeV` | **`499 [482,517]` vs `520 [503,537] MeV`** | Labeled explicitly conditional/incomplete for $\Delta$-full |

---

## Reviewer Request 2: Complete Fourth-Order Forces OR Withdraw Overall Convergence Verdict & Present Partial Result (and Fix N$^3$LO 2PE 3NF in $^3$H)

**Critique**: $\Delta$-full 2NF lacks finite-$\Delta$ two-loop and $1/M_N\Delta$ terms (`eta_sat` varies only $\Delta$-less two-loop integrals so cannot bound them); 3NF lacks $2\pi$-$1\pi$ and short-range parts with no refit; $^3$H N$^3$LO 2PE used the NNLO operator form with fixed constants instead of exact N$^3$LO momentum-dependent functions $\mathcal{A}(q_2), \mathcal{B}(q_2)$.

**How addressed**:
1. **Withdrew the overall convergence verdict on PC-5353**: Changed the title, `## Result`, `## Claim` (`partial result`), `## Which open part`, and `## Comparison with known results` to state explicitly that complete fourth-order $\Delta$-full 2NF and 3NF diagrams remain unpublished (verified across `2402.14032`, `1803.09613` Sec. VII, `nucl-th/9802071`, `1504.05131`, and `2602.12879`), so a complete fourth-order verdict cannot yet be rendered.
2. **Removed the invalid `eta_sat` "bound" completely**: Our N$^3$LO $\Delta$-full benchmark (`dfull_N3LO*`) now uses strictly published terms (`eta_sat = 0.0`, exact $\Delta$-full Roy–Steiner LECs in the nucleonic N$^3$LO 2PE). The comparison of $d_i^{\rm df}$ vs $d_i^{\rm dl}$ in the nucleonic two-loop piece is retained solely as a one-line sensitivity diagnostic (`S+P` $0.3786$ vs $0.3899^\circ$, $P_D$ $3.74\%$ vs $3.83\%$) with an explicit statement that it **cannot bound** unpublished finite-$\Delta$ two-loop or $1/M_N\Delta$ terms.
3. **Implemented the EXACT coordinate-space momentum-dependent N$^3$LO 2PE 3NF in $^3$H**: Replaced the fixed-LEC NNLO-form approximation with the exact Fourier transforms of $\mathcal{A}^{(4)}_{\rm dl}(q_2), \mathcal{B}^{(4)}_{\rm dl}(q_2)$ (`1203.0067` Eq. (3.7)) and $\mathcal{A}^{(4)}_\Delta(q_2), \mathcal{B}^{(4)}_\Delta(q_2)$ (`1803.09613` Eq. (5.4)), validated in Suite 3d against all 8 KGE18 Figs. 4–5 profile functions in the exact 20-operator `1411.3612` Table I basis (`rel_resid <= 2.04e-15`). In $^3$H (`dfull_N3LO*(500)`, `10x10x5`), the exact momentum-dependent N$^3$LO 2PE differs markedly in $R_0$-scaling from the old fixed-LEC approximation:
   - $\Delta$-less N$^3$LO 2PE (`exp4`, $R_0 = 0.9, 1.0, 1.1, 1.2\text{ fm}$): **EXACT** `[-1.3901, -1.0969, -0.8261, -0.6104] MeV` (spread `0.7798`, exact $Q^4$ loop `[+1.0472, +0.6821, +0.4455, +0.3066]`) vs old fixed-LEC `[-1.5495, -1.1303, -0.8073, -0.5819] MeV` (spread `0.9676`).
   - $\Delta$-full N$^3$LO 2PE (`exp4`, $R_0 = 0.9, 1.0, 1.1, 1.2\text{ fm}$): **EXACT** `[-1.3037, -1.1119, -0.8769, -0.6602] MeV` (spread `0.6436`, exact $\epsilon^4$ loop `[-0.0305, -0.1014, -0.1133, -0.0952]`) vs old fixed-LEC `[-1.5127, -1.1037, -0.7885, -0.5684] MeV` (spread `0.9443`, overstating $R_0$-spread by `47%` and differing by `0.209 MeV` at $R_0=0.9\text{ fm}$).
4. **Explicitly stated all omitted 3NF pieces**: Noted everywhere that $2\pi$-$1\pi$, relativistic $1/m_N$, and short-range ($c_D, c_E$, N$^3$LO) 3NFs are omitted without any 3N refit.

---

## Reviewer Request 3: Revise the $^3$H Ring Conclusion (Equal-Order Comparison, First-Order / $R_0$ Sensitivity, Truncation-Error Multiple)

**Critique**: The quoted `-1.03 MeV` compared $\Delta$-full N$^3$LO with $\Delta$-less N$^4$LO (equal-order was `~-0.49 MeV`), it is a first-order perturbative estimate ranging from `-1.93` to `-0.37 MeV` with $R_0$, and the statement "6 to 15 times the truncation error" lacked derivation.

**How addressed**:
1. **Led with the equal-order N$^3$LO vs N$^3$LO comparison** (and separated cross-order N$^3$LO vs N$^4$LO): Recomputed all six ring topologies on the refined `10x10x5` spatial grid (with `8x8x4` quadrature check) on **both** converged wave functions (`dfull_N3LO*(500)` and `dless_N3LO(500)`) and **both** `exp4` and LENPIC `SCS6` regulators:

| Ring Comparison ($h_A = 1.40$, 1st-order pert.) | Old `#11803` (`8x8x4`, unconverged wf) | New `dfull_N3LO*(500)` (`10x10x5`) | New `dless_N3LO(500)` (`10x10x5`) |
|---|---|---|---|
| **Equal-order `df(N3LO) - dl(N3LO)`** (`exp4`, $R_0=1.0\text{ fm}$) | `-0.4909 MeV` (buried in table) | **`-0.6798 MeV`** (headline; $h_A=1.34$: `-0.4958`) | **`-0.3439 MeV`** ($h_A=1.34$: `-0.2512`) |
| **Equal-order `exp4` range** ($R_0 \in [0.9, 1.2]\text{ fm}$) | `~[-0.95, -0.18] MeV` | **`[-1.1983, -0.2222] MeV`** | **`[-0.5082, -0.1423] MeV`** |
| **Equal-order LENPIC `SCS6`** ($R_0 \in [0.8, 1.0]\text{ fm}$) | Not computed | **`[-0.0983, -0.0147] MeV`** | **`[-0.0794, -0.0149] MeV`** |
| Cross-order `df(N3LO) - dl(N4LO)` (`exp4`, $R_0=1.0\text{ fm}$) | `-1.0319 MeV` (old headline) | `-1.3470 MeV` (`[-2.2890, -0.4669]`) | `-0.7116 MeV` (`[-1.0210, -0.3110]`) |

2. **Explicitly emphasized first-order perturbative & regulator/wave-function sensitivity**: Documented that the equal-order ring expectation varies by a factor of `~5.4` across $R_0 \in [0.9, 1.2]\text{ fm}$ (`exp4`), by a factor of `~2.0` between `dfull_N3LO*(500)` and `dless_N3LO(500)` under `exp4` (collapsing to `1.3%` agreement under the softer `SCS6` regulator at $R_0=1.0\text{ fm}$), and omits short-range 3NF absorption and non-perturbative refitting.
3. **Removed the unsubstantiated "6 to 15 times the truncation error" claim**: Replaced it with an explicit EKM order-by-order derivation for the 2NF-only $^3$H binding sequence (`verify.py` Table 5.1c: $\Delta B^{\rm EKM}(\text{N}^3\text{LO}) = 0.042\text{–}0.095\text{ MeV}$ across $Q \in [0.230, 0.400]$), while explicitly noting that unrefitted first-order perturbative 3NF expectations cannot be divided by 2NF-only truncation estimates to claim a model-independent breakdown multiple.
