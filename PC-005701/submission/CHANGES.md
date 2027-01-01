# Revision Summary for PC-005701 (Issue #12934)

This revision addresses all three reviewer requests on issue `#12934`, replaces the unscripted embedded dataset with a fresh, fully equilibrated, higher-statistics dataset generated directly by the newly included reproducible production script `run_fast.py` (with direct separated measurements of the bridge-tree probabilities $p_0, p_1, p_2, p_3$), updates `verify.py` to test every alternative model and cumulant identity in ~4.2–4.5 s (stdlib + `numpy` + `scipy` only, zero warnings under `-W error`), and narrows `## Claim` from `improvement of the published record` to `partial result`.

---

## Point-by-Point Response to Reviewer Requests

### Request 1: Test alternative non-logarithmic models ($S_2 = c + a r^{-y}$, $Q_R = 1 + A r^{-y}$, free-limit power vs. log fits) and state logarithmic form as theoretical input with conditional $R_{\mathrm{BB}}$

- **What was previously overstated:**
  - The previous submission claimed that $S_2(r)$ rejected non-logarithmic scaling by $39.7\sigma$ ($\Delta\chi^2 = 1578.1$, comparing only against a zero-constant pure power law $A r^{-y}$), claimed that $Q_R$ data broke the logarithmic vs. small-power degeneracy, and quoted $R_{\mathrm{BB}} = 1.188(6)$ as an unconditional improvement of the published record.
- **How it is addressed in this revision:**
  - **Added all requested non-logarithmic alternatives to `verify.py` (`[1F]`, `[3A]`, `[3C]`, `[3D]`) and `SOLUTION.md`:**
    - For $S_2(r)$ (across $r/L = 1/16, 1/8, 1/4, 1/2$ and $r_{\min} = 4, 8, 16$) and global $B_2/D_2$ ($L_{\min} = 32, 64, 128$), we now test the 3-parameter constant-plus-power model $S_2(r) = c + a r^{-y}$ alongside $A(\ln r + d_0)^{-1/4}$, free-exponent $A(\ln r + d_0)^{-\alpha}$, and zero-constant $A r^{-y}$.
      - *New equilibrated numbers ($r/L = 1/8$):* While zero-constant $A r^{-y}$ is rejected ($\chi^2/\mathrm{DF} = 1143.76/7$ for $r \ge 4$), $c + a r^{-y}$ fits $r \ge 8$ with $\chi^2/\mathrm{DF} = 0.57/5$ ($p = 0.989$, $c = 0.6420(89), y = 0.1675(83)$) vs. $1.97/6$ ($p = 0.923$) for $A(\ln r + d_0)^{-1/4}$, and fits $r \ge 16$ with $0.20/4$ vs. $0.79/5$ (and global $B_2/D_2$ for $L \ge 64$ with $1.97/5$ vs. $3.90/6$).
      - We also quantify why finite-window data do not separate them (`verify.py [1F]`): $\max_{r \in [8,1024]} |1.3314(\ln r + 3.5343)^{-1/4} - (c + a r^{-y})| = 3.09 \times 10^{-4}$. (We additionally report $\mathbb{E}[d_T|\mathrm{FK}] = 0.11813(55)\ln r + 0.01455(154)$, $\chi^2/\mathrm{DF} = 5.33/6$, which rejects a bounded irrelevant-bridge curve $c - a r^{-0.168}$ by $\chi^2/\mathrm{DF} = 401.13/6$, while noting this alone does not mathematically force $S_2 \to 0$.)
    - For bulk $Q_R(r)$ ($r/L = 1/8$ across $r_{\min} = 8, 16, 32, 64$ and $r/L = 1/16$ across $r_{\min} = 16, 32$), we now systematically tabulate $1 + A r^{-y}$, $Q_0 + A r^{-y}$, $1 + A r^{-y} + B/r$, $1 + A/(\ln r + c)$, $Q_0 + A/(\ln r + c)$, and $1 + A/(\ln r + c) + B/r$.
      - *New equilibrated numbers ($r/L = 1/8$):* Limit-1 power law $1 + A r^{-y}$ fits well across all windows ($r \ge 8$: $4.68/6, p = 0.586$; $r \ge 16$: $1.29/5, p = 0.936$; $r \ge 32$: $0.94/4, p = 0.919$; $r \ge 64$: $0.64/3, p = 0.888$), alongside $1 + A/(\ln r + c) + B/r$ ($r \ge 8$: $1.67/5$; $r \ge 16$: $1.66/4$) and $1 + A/(\ln r + c)$ ($r \ge 32$: $3.10/4$; $r \ge 64$: $2.43/3$). Structured RG $Q_R - 1$ differs from $A r^{-y}$ by at most $7.80 \times 10^{-4}$ over $r \in [16, 1024]$.
  - **Explicitly stated the logarithmic form as a theoretical input and quoted conditional vs. unconditional $R_{\mathrm{BB}}$:**
    - *Old:* $R_{\mathrm{BB}} = 1.188(6)$ (stated unconditionally).
    - *New:* Explicitly stated that finite-size data through $L = 8192$ ($r \le 1024$) do **not** independently establish the logarithmic form over power-law alternatives; quoted $R_{\mathrm{BB}}|_{\text{log input}} = 1.187(6)$ strictly as **conditional on the logarithmic theoretical input** (combining locked-$d_0$ structured RG $1.1829(53)$ and diagonal log fits $1.1855(33)\text{–}1.1951(94)$), right alongside the unconstrained free-limit bulk log fits ($1.157(19)$ for $r \ge 16$, $1.154(39)$ for $r \ge 32$ on $r/L = 1/8$; $1.172(11), 1.183(14)$ on $r/L = 1/16$) and free-limit power fits ($1.179(11)\text{–}1.195(9)$ on $r/L = 1/8$, $1.203(5)\text{–}1.207(7)$ on $r/L = 1/16$, and $1.215(3)\text{–}1.219(1)$ on the diagonal slices), noting unconditional consistency with `arXiv:2511.10393`'s $1.19(2)$.

---

### Request 2: Withdraw the claim that the small-power extrapolation is directly falsified at $r = 1024$

- **What was previously overstated:**
  - The previous submission claimed that pure small-power fits to $R_{\mathrm{BB}}(\sqrt{L/2})$ ($R_0 = 1.2209(11)$ at $L_{\min}=32$, $1.2203(15)$ at $L_{\min}=64$) were "directly falsified" by the bulk $r = 1024$ measurement ($2^{1/4}Q_R(1024) = 1.2200(16)$, direct $R_{\mathrm{BB}}(1024) = 1.2155(66)$).
- **How it is addressed in this revision:**
  - **Completely withdrawn** from `## Result`, `## Verification`, and `## Comparison with known results`.
  - Added an explicit, automated power-fit tension audit in `verify.py` (`[3D]`) and a full table in `SOLUTION.md` across $L_{\min} = 32, 64, 128, 256$ on the new equilibrated dataset (where bulk $r = 1024$ gives $2^{1/4}Q_R(1024) = 1.21856(163)$ and direct $R_{\mathrm{BB}}(1024) = 1.22370(697)$):
    - Against power limits $R_0 = 1.2193(12), 1.2178(16), 1.2179(23), 1.2187(31)$: $|z(2^{1/4}Q_R)| \le 0.39\sigma$ and $|z(R_{\mathrm{BB}})| \le 0.82\sigma$ (all within $1\sigma$).
    - Against extrapolated predictions at $L_{\mathrm{eff}} = 2 \cdot 1024^2$ ($1.2237(7), 1.2229(9), 1.2229(12), 1.2233(16)$): $z(2^{1/4}Q_R) = -2.90, -2.33, -2.16, -2.07\sigma$ and $z(R_{\mathrm{BB}}) = -0.01, +0.11, +0.11, +0.05\sigma$.
  - Explicitly stated that small-power extrapolations are **not** directly falsified at $r = 1024$.

---

### Request 3: Present the nonzero $1/\ln L$ amplitude as heuristic/conditional, fix the $\mathcal{F}_{\mathrm{branch}}$ expansion ($-\tilde{p}_3$ term), and include reproducible `run_fast.py` with run settings and seeds

- **Heuristic & conditional framing:**
  - The nonzero $O(1/\ln L)$ amplitude ($A_1 = \frac{3}{8}\Lambda_\infty > 0$, $a_{\log} = 2^{5/4}A_1 > 0$) is now presented explicitly throughout `## Result`, `## Which open part`, and `## Derivation` as a **heuristic, conditional scaling result**, enumerating its three unproved assumptions: (H1) one-coupling marginal RG flow for $\mu(\ln r)$ near $d_{\mathrm{red}}(1) = 0$; (H2) asymptotic UV–IR factorization and multi-branch suppression ($\tilde{p}_2 = O(q^2), \tilde{p}_3 = O(q^3)$); and (H3) a strictly positive $O(1)$ geometric scale shift $\Lambda_\infty > 0$ between $S_{2|3}$ and $S_2$.
- **Corrected $\mathcal{F}_{\mathrm{branch}}$ algebra + new exact cumulant identity + direct $(p_0, p_1, p_2, p_3)$ measurements:**
  - Withdrew the "Single-Bridge Tree-Cut Cancellation Theorem" label and corrected the missing $+\frac{1}{2}\tilde{p}_3$ term in the small-$q$ expansion:
    $$\mathcal{F}_{\mathrm{branch}} = 1 + \frac{1}{2}(\tilde{p}_2 + \tilde{p}_3) - \frac{1}{6}\tilde{p}_1^2 + O(s^3) = 1 + \frac{3}{2}\operatorname{Cov}(\tilde{I}_1, \tilde{I}_2) - \tilde{p}_3 + O\!\left(q^3, q(\tilde{p}_2+\tilde{p}_3), (\tilde{p}_2+\tilde{p}_3)^2\right),$$
    explicitly noting that dropping $-\tilde{p}_3$ requires $\tilde{p}_3 = o(q^2)$ (e.g., $O(q^3)$) and verifying in `verify.py [1E]` that dropping $-\tilde{p}_3$ fails by $>40\%$ when $\tilde{p}_3 = O(q^2)$.
  - Derived the **exact finite-lattice cumulant identity** (requiring no UV–IR factorization or small-$q$ limit),
    $$\mathcal{F}_{\mathrm{branch}} = \frac{1 + 3c_2/u^2 - c_3/u^3}{(1 + c_2/u^2)^{3/2}} = 1 + \frac{3}{2}\frac{c_2}{u^2} - \frac{c_3}{u^3} + O\!\left(\frac{c_2^2}{u^4}, \frac{c_2 c_3}{u^5}\right),$$
    and directly measured $(p_0, p_1, p_2, p_3)$ separately across $r = 4 \dots 1024$ using exact Heavy-Light Decomposition (HLD) bridge-tree distances in `run_fast.py`. On $r/L = 1/8$, $+\frac{3c_2}{2u^2} - \frac{c_3}{u^3}$ matches $\mathcal{F}_{\mathrm{branch}} - 1$ to $\le 3 \times 10^{-5}$ at every $r$, while $-c_3/u^3$ is only $2.1\text{–}8.1\%$ of $+\frac{3c_2}{2u^2}$ (falling to $-0.000024(32)$ vs. $+0.001177(208)$ at $r = 1024$) and decays faster ($(\ln r + d_0)^{-p}$ with $p = 2.69(24)$ vs. $1.85(6)$ for $r \ge 16$).
- **Added reproducible production simulation script `run_fast.py` and regenerated the entire production dataset:**
  - Included `run_fast.py` with documented `PRODUCTION_CONFIG` ($L = 32 \dots 8192$; $480\text{k}, 240\text{k}, 120\text{k}, 57.6\text{k}, 24\text{k}, 9.6\text{k}, 2.4\text{k}, 960, 480$ measurements—$2\text{–}3\times$ higher statistics than the previous dataset for $L \ge 512$), documented `BASE_SEED = 0x57012026ABCDEF01`, deterministic `splitmix64` per-chain seeds verified inside `verify.py`, `--selftest` mode, and a 3-channel equilibration audit (`D2`, `B2/D2`, and local bridge density $n_{\mathrm{br}}/V$, all $|z| \le 1.60$ after setting `n_therm = 100` at $L = 8192$).
  - Removed the unused citation `arXiv:2004.13570` from `## Sources` so every cited paper is directly opened and actively used.

---

## Summary Table of Old vs. New Key Numbers

| Quantity | Previous Submission | Revised Submission (Equilibrated `run_fast.py` Dataset) |
|---|---:|---:|
| Production measurements ($L = 512, 1024, 2048, 4096, 8192$) | $10\text{k}, 3.2\text{k}, 1.2\text{k}, 400, 200$ | $24\text{k}, 9.6\text{k}, 2.4\text{k}, 960, 480$ (fully reproducible) |
| Claim classification | `improvement of the published record` | `partial result` |
| $S_2(r)$ ($r/L = 1/8, r \ge 8$): log vs. $c + a r^{-y}$ | Only tested zero-const $A r^{-y}$ ($\Delta\chi^2 = 1578.1$) | Log $1.97/6$ ($p=0.923$) vs. $c+a r^{-y}$ $0.57/5$ ($p=0.989$) |
| $Q_R(r)$ ($r/L = 1/8, r \ge 16$): $1 + A r^{-y}$ | Not reported in summary | $\chi^2/\mathrm{DF} = 1.29/5$ ($p = 0.936$, $y = 0.1428(28)$) |
| Bulk $r = 1024$: $2^{1/4} Q_R(1024)$ and $R_{\mathrm{BB}}(1024)$ | $1.2200(16)$ and $1.2155(66)$ ("falsified" claim) | $1.2186(16)$ and $1.2237(70)$ (falsification withdrawn; $z_{\mathrm{pred}} = -2.1\text{ to }-2.9\sigma$) |
| Conditional $R_{\mathrm{BB}}$ (log input) | $1.188(6)$ (stated unconditionally) | $1.187(6)$ (explicitly conditional on log input) |
| Unconstrained bulk log / power $R_{\mathrm{BB}}$ ($r/L=1/8$) | $1.182(17)$ / $1.205(9)$ ($r\ge 32$) | Log $1.157(19)$ ($r\ge 16$), $1.154(39)$ ($r\ge 32$); Power $1.179(11)\text{–}1.195(9)$ |
| Structured RG locked-$d_0$ $A_1 = \frac{3}{8}\Lambda_\infty$ ($Q_0 = 1$) | $0.2499(20)$ (stated as theorem-backed) | $0.2512(21)$ (explicitly heuristic & conditional on H1–H3) |
| Separated $p_3$ & $-c_3/u^3$ at $r = 1024$ | Not measured (only $p_2 + p_3$ in small-L check) | $p_3 = 0.00260(11)$, $-c_3/u^3 = -0.000024(32)$ ($2.1\%$ of $\frac{3c_2}{2u^2}$) |
| $L = 4096, 8192$ cross-check vs. `arXiv:2511.10393` ($r=\sqrt{L}$) | $z = -0.44, -1.02$ | $z = +0.16, +0.59$ (vs. $+6.0\sigma$ for $r = \sqrt{L/2}$) |
| `verify.py` runtime (stdlib + numpy + scipy, no network) | `4.55 s` | `4.34 s` (exit code `0`) |
