# Revision Summary for PC-007225 (GitHub Issue #13054)

## Reviewer Request #1 Addressed

> 1. Please revise the statement in Section 4 that the zero-winding channels converge smoothly from N=16 to N=20 and agree quantitatively with NLCE: verify_output.txt shows D*D Delta_1 and Delta_3 flipping sign and perp*perp Delta_3 growing about eightfold, and the NLCE (D'_perp)^2 Delta_1 is negative at T/J=0.15 and 0.30 while the ED values shown (T to 0) are positive. Either show the convergence and like-for-like NLCE/ED values at matching temperatures (including total Delta_1), or state in the Result that the low-temperature signs and sizes of Delta_1 and Delta_3 are not established.

We have carried out **both** new exact analytical/numerical finite-temperature computations at matching temperatures **and** a complete revision of `## Result`, `## Which open part`, Section 4, Section 6, `## Verification`, and `## Comparison with known results` to state explicitly that the low-temperature ($T \to T_c^+ \simeq 0.03 J$ and $T \to 0$) thermodynamic-limit signs and magnitudes of $\Delta_1$ and $\Delta_3$ are **not established**.

---

## 1. Specific Revisions to Claims (Old vs. New)

| Section | Previous submission (`#13054`) | Revised submission |
|---|---|---|
| **Section 4 (Gauge decomposition)** | Claimed that *"all zero-winding channels (`perp*perp`, `D*D`, `Del*Del`, `D*Del`) converge smoothly from $N=16 \to N=20$ and agree quantitatively with open-cluster NLCE at $T/J = 0.15\text{--}0.50$"*. | **Removed.** Replaced with an explicit diagnosis showing that zero torus winding is *not* sufficient for $N=16 \to 20$ or low-$T$ NLCE convergence of $\Delta_1$ and $\Delta_3$, identifying three quantitative mechanisms: (i) Theorem 5C exact girth-4 wraparound bias on $N=16$; (ii) real intermediate-$T$ negative dip of $(D'_\perp)^2 \Delta_1(T)$ on girth-6 $N=20$ plus loss of 6-dimer NLCE convergence below $T/J \approx 0.40$; and (iii) low-$T$ chiral-torus $\langle P_e\rangle(T) \to +0.4584$ on mirror-breaking $N=20$. |
| **`## Result`** | Reported $T \to 0$ finite-size ranges for $\Delta_1$ and $\Delta_3$ (`DM-1`: $\Delta_1 = -0.70 \to -2.52 \times 10^{-3}$, $\Delta_3 = +0.49 \to +1.88 \times 10^{-3}$) as established low-$T$ signs, without like-for-like finite-$T$ tables or total NLCE $\Delta_1$. | **Explicitly states at the top of `## Result`** (and in item 3 and `## Which open part`) that **the low-temperature ($T \to T_c^+ \simeq 0.03 J$ and $T \to 0$) thermodynamic-limit signs and magnitudes of $\Delta_1$ and $\Delta_3$ are not established** by $N \le 20$ ED or 6-dimer NLCE. Separates rigorously established results (Theorems 1–6 including Theorem 5C; $(D'_\perp)^2 \Delta_2 > 0$ across all 5 methods and all $T$; $\Delta_3 \neq 0$ in $N \to \infty$; like-for-like $T/J = 0.50\text{--}1.00$ convergence including total material budgets) from unestablished low-$T$ $\Delta_1, \Delta_3$. |
| **`## Derivation` Sec. 3 & 6** | Only $T \to 0$ ED ($N=16, 20$) and order-6 NLCE ($T/J = 0.15, 0.30, 0.50$, without dipolar terms, no total NLCE $\Delta_1$). | Added **Theorem 5C** (exact $N=16$ girth-4 vs. girth-6 $N=20/N=\infty$ $O(\beta^2)$ graph sum), **exact full-spectrum finite-$T$ $N=16$ ED** ($T/J \in [0.05, 1.00]$), **girth-6 $N=20$ fixed-projector correlated double-Krylov FTLM** ($T/J \in [0.10, 1.00]$ with correlated jackknife SEs), and **order-by-order 6-dimer NLCE (orders 4, 5, 6) with pairwise 2D dipolar terms**, giving complete like-for-like tables for individual channels and total DM-1, DM-2, DM-3, DM-5 budgets. |
| **`## Comparison with known results`** | Stated zero prior Physics Commons issues existed. | Updated to cite GitHub Issue `#13054` and detail how every point of Reviewer Request #1 is resolved. |

---

## 2. Quantitative Resolution of the Three Reviewer Observations

### (a) Why NLCE $(D'_\perp)^2 \Delta_1$ was negative at $T/J = 0.15, 0.30$ while $T \to 0$ ED was positive
Two separate effects combined when comparing non-matching temperatures:
1. **Exact $N=16$ girth-4 wraparound bias (new Theorem 5C):** The $N=16$ torus `(4,0),(0,4)` has **24 four-cycles** (8 spurious wraparound cycles beyond the 16 true plaquettes), inflating $(D'_\perp)^2 \Delta_1$ by an exact $+1/8\,\beta^2$ at $O(\beta^2)$ (`+5/36` on $N=16$ vs `+1/72` on girth-6 $N=20$ and $N=\infty$, a $10\times$ inflation) while leaving $\Delta_2$ (`+1/4`) and $\Delta_3$ (`0`) strictly unbiased. (`Del*Del` $\Delta_1$ has exact $+1/4\,\beta^2$ bias; `Sig*Sig` $\Delta_1$ has $-1/12\,\beta^2$.)
2. **Real intermediate-$T$ negative dip on girth-6 $N=20$ AND loss of NLCE convergence below $T/J \approx 0.40$:**
   Comparing at **matching temperatures** ($J'/J = 0.79$):

| `perp*perp` $\Delta_1$ | Old (`#13054`) | ED $N=16$ (exact) | FTLM $N=20$ (girth 6) | NLCE4 | NLCE5 | NLCE6 |
|---|---:|---:|---:|---:|---:|---:|
| $T/J = 1.00$ | not shown | $+0.139$ | $+0.076 \pm 0.008$ | $+0.030$ | $+0.032$ | $+0.041$ |
| $T/J = 0.50$ | NLCE6 $+0.088$ only | $+0.390$ | $+0.249 \pm 0.043$ | $+0.057$ | $+0.079$ | $+0.088$ |
| $T/J = 0.30$ | NLCE6 $-0.626$ only | $+0.355$ | **$-0.086 \pm 0.080$** | $+0.459$ | $+0.538$ | $-0.626$ |
| $T/J = 0.20$ | not shown | $+0.766$ | **$-0.552 \pm 0.165$** | $+2.671$ | $+2.888$ | $-1.374$ |
| $T/J = 0.15$ | NLCE6 $-0.227$ only | $+2.123$ | $+0.206 \pm 0.228$ | $+6.727$ | $+6.951$ | $-0.227$ |
| $T/J = 0.10$ | not shown | $+3.638$ | $+1.717 \pm 0.242$ | $+19.490$ | $+17.601$ | $+7.815$ |
| $T \to 0$ | ED $+4.083 \to +2.182$ | $+4.083$ | $+2.182$ (exact) | — | — | — |

On girth-6 $N=20$ (free of $N=16$'s girth-4 offset), $(D'_\perp)^2 \Delta_1(T)$ genuinely dips negative at $T/J = 0.20\text{--}0.30$ (`-0.552 ± 0.165` at $T/J = 0.20$, $>3\sigma$ negative) before crossing back to positive below $T/J \approx 0.15$, while 6-dimer NLCE simultaneously stops converging order-by-order (`NLCE4/5 > 0` vs `NLCE6 < 0` at $T/J = 0.15\text{--}0.30$).

### (b) Why `perp*perp` $\Delta_3$ jumped eightfold (`-0.309 -> -2.445`) and `D*D` $\Delta_1, \Delta_3$ flipped sign between $N=16$ and $N=20$ at $T \to 0$
The tilted $N=20$ torus preserves $\hat S_4$ but breaks diagonal mirrors $\hat\sigma_{xy}, \hat\sigma_{x\bar y}$, generating a chiral-torus empty-plaquette expectation $\langle P_e\rangle(T)$ that is statistically zero for $T/J \ge 0.40$ (`+0.0053 ± 0.0081` at $1.00$, `+0.0152 ± 0.0200` at $0.50$, `+0.0543 ± 0.0264` at $0.30$) and rises sharply below $T/J \approx 0.25$ (`+0.1796 ± 0.0169` at $0.20$, `+0.3213 ± 0.0056` at $0.15$, `+0.4354 ± 0.0002` at $0.10$, `+0.4584` at $T \to 0$):
- **`perp*perp` $\Delta_3$:** At $T/J = 0.50\text{--}1.00$ (where $\langle P_e\rangle \approx 0$), $N=16$, $N=20$, and NLCE6 agree (`-0.362 | -0.468 ± 0.059 | -0.402` at $0.50$; `-0.177 | -0.163 ± 0.019 | -0.172` at $0.75$). Below $T/J \approx 0.25$, $\delta_{P_e}$ on $N=20$ grows fourfold (`-0.75 -> -3.15` at $T \to 0$, vs $\delta_{P_f}: -0.44 \to -0.71$), causing the eightfold jump in $\Delta_3$ (`-0.309 -> -2.445`) while $\Delta_2$ remains stable to $2\%$ (`+11.117 -> +11.345`).
- **`D*D` $\Delta_1$ and $\Delta_3$:** At $T/J = 0.15\text{--}0.25$, BOTH $\Delta_1$ (`-0.197` $N=16$, `-1.022 ± 0.098` $N=20$, `-0.426` NLCE6 at $0.15$) and $\Delta_3$ (`-0.316` $N=16$, `-0.235 ± 0.161` $N=20$ at $0.15$; `-0.341 | -0.150 ± 0.105 | -0.239` at $0.20$) are negative on both tori. Only below $T/J \approx 0.10$ as $\langle P_e\rangle \to +0.4584$ does $\delta_{P_e}$ flip from `-0.19` ($N=16$) to `+0.25` ($N=20$), flipping `D*D` $\Delta_3$ (`-0.234 -> +0.157`), while `D*D` $\Delta_1$ on $N=16$ crosses zero right near $J'/J = 0.79$ (`-0.109` at $0.75$, `-0.041` at $0.77$, `+0.004` at $0.79$, `+0.045` at $0.82$, vs `-0.204` on $N=20$).

### (c) Like-for-like total material $\Delta_1, \Delta_2, \Delta_3$ (newly computed at finite $T$ across $N=8, 16, 20$, and NLCE4–6)
Selected like-for-like total budgets ($\times 10^{-3}$, $J = 4.74\text{ meV}$, $J'/J = 0.79$, KSEA + 2D dipolar; previously absent at finite $T$):

| Observable ($\times 10^{-3}$) | $T/J = 1.00$ ($N16 \mid N20 \mid \text{NLCE6}$) | $T/J = 0.75$ ($N16 \mid N20 \mid \text{NLCE6}$) | $T/J = 0.50$ ($N16 \mid N20 \mid \text{NLCE6}$) | $T/J = 0.30$ ($N16 \mid N20 \mid \text{NLCE6}^*$) | $T/J = 0.15$ ($N16 \mid N20 \mid \text{NLCE6}^*$) |
|---|---|---|---|---|---|
| **DM-1 total $\Delta_1$** | $-0.169 \mid -0.199\pm0.005 \mid -0.178$ | $-0.313 \mid -0.362\pm0.011 \mid -0.295$ | $-0.748 \mid -0.886\pm0.028 \mid -0.591$ | $-2.088 \mid -2.820\pm0.064 \mid -1.712$ | $-1.933 \mid -4.950\pm0.184 \mid -3.282$ |
| **DM-1 total $\Delta_2$** | $-0.201 \mid -0.209\pm0.006 \mid -0.197$ | $-0.281 \mid -0.304\pm0.012 \mid -0.266$ | $-0.316 \mid -0.385\pm0.028 \mid -0.259$ | $+0.095 \mid -0.117\pm0.067 \mid +0.134$ | $+1.794 \mid +1.019\pm0.126 \mid +1.122$ |
| **DM-1 total $\Delta_3$** | $+0.034 \mid +0.043\pm0.007 \mid +0.044$ | $+0.020 \mid +0.027\pm0.017 \mid +0.040$ | $-0.044 \mid -0.046\pm0.052 \mid +0.008$ | $-0.236 \mid -0.274\pm0.149 \mid -0.644$ | $+0.162 \mid +0.403\pm0.289 \mid -0.291$ |
| **DM-2 total $\Delta_1$** | $-0.027 \mid -0.123\pm0.011 \mid -0.137$ | $-0.077 \mid -0.216\pm0.027 \mid -0.214$ | $-0.350 \mid -0.639\pm0.069 \mid -0.501$ | $-1.725 \mid -2.917\pm0.151 \mid -2.350$ | $+0.234 \mid -4.751\pm0.466 \mid -3.514$ |
| **DM-2 total $\Delta_2$** | $+0.898 \mid +0.880\pm0.019 \mid +0.854$ | $+1.370 \mid +1.327\pm0.039 \mid +1.258$ | $+2.658 \mid +2.565\pm0.091 \mid +2.230$ | $+6.476 \mid +6.394\pm0.214 \mid +4.215$ | $+15.541 \mid +15.926\pm0.532 \mid +6.254$ |
| **DM-2 total $\Delta_3$** | $-0.068 \mid -0.038\pm0.014 \mid -0.049$ | $-0.161 \mid -0.142\pm0.035 \mid -0.136$ | $-0.413 \mid -0.524\pm0.110 \mid -0.402$ | $-0.973 \mid -1.749\pm0.325 \mid -1.418$ | $-0.449 \mid -2.369\pm0.798 \mid -2.471$ |

*(Notice how at $T/J = 0.75$ for DM-2, girth-6 $N=20$ total $\Delta_1 = -0.216 \pm 0.027$ matches converged NLCE6 $-0.214$ [NLCE4 $-0.218$, NLCE5 $-0.212$] within $0.1\sigma$, whereas $N=16$ gives $-0.077$ because of the exact Theorem 5C $+1/8\,\beta^2$ girth-4 offset!)*

---

## 3. Files in `/workspace/submission/PC-007225/`

- `SOLUTION.md`: Revised complete solution preserving all required section headings.
- `CHANGES.md`: This detailed revision log addressing Reviewer Request #1.
- `verify.py`: Updated standalone verification script (Python 3 stdlib, `numpy`, `scipy` only; no network; runs standalone from `/tmp` in `~200–220 s` [< 5 minutes] and exits `0`), adding live Theorem 5C girth-4 verification, live individual shift and $J'/J$ diagnostics, live order-by-order 6-dimer NLCE with pairwise 2D dipolar across 8 temperatures, live $C_2$-blocked exact full-spectrum $N=16$ finite-$T$ ED cross-check (`H0` and `Q_dim` across all 65,536 states and 8 temperatures, max abs diff `1.71e-12` against `finiteT_ed16_data.json`, plus all-11-channel $T=0.05$ vs. $T\to 0$ check), live $N=20$ $\hat S_4$/continuity checks against `finiteT_ftlm20_data.json`, and complete like-for-like finite-$T$ tables (including `T -> 0` exact ED rows).
- `compute_finiteT_ed16.py` & `finiteT_ed16_data.json`: Deterministic generator script and reproducible exact full-spectrum finite-$T$ $N=16$ dataset ($T/J \in [0.05, 1.00]$, all 11 spin–orbit channels + $H_{J'}$).
- `compute_finiteT_ftlm20.py` & `finiteT_ftlm20_data.json`: Deterministic generator script (with `--self-test` verifying double-Krylov exactness on $N=8$ to `1.03e-14`) and reproducible girth-6 $N=20$ correlated FTLM dataset ($R=16$, seed `202607225`, $T/J \in [0.10, 1.00]$, all 11 channels + correlated jackknife SEs).
