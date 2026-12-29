# Revision Summary (`CHANGES.md`) — PC-000792 (Issue #11884)

This revision addresses all three numbered reviewer requests on issue #11884. All updated calculations, multi-start fits, sensitivity sweeps, and assertions are reproduced offline by [verify.py](verify.py) (runtime ~71 s, exit code 0).

---

## Point 1: Narrowing the AND-gate vs. commitment-size claim, reporting unfiltered `Str1`–`Str7` multi-start fits, and testing/dropping the overlapping-vs.-non-overlapping explanation of Nieto et al.'s Fig. 4d size boundary

### What was requested
1. Support or narrow the statement that the AND-gate replaces the commitment-size model, because `AND4` trailed `Com(4)` on all four filtered smaller-cell datasets (`Str4`–`Str7`) and reported a reversal only on unfiltered `Str7`; report unfiltered results for `Str4`–`Str6` too with multiple starting points, together with a plain statement that the ranking depends on filtering.
2. Test or drop the overlapping-versus-non-overlapping explanation of the Nieto et al. Fig. 4d size boundary ($\langle S_b\rangle < 2.3\,\mu\text{m}$), since the `Str1`–`Str7` fits use only $(S_b, S_d)$ and fitted marginal $p_H$ for `Str4` and `Str5` ($0.77, 0.83$) is no lower than for `Str2` ($0.77$).

### Changes made
- **Full filtered AND unfiltered multi-start benchmark across all seven datasets (`Str1`–`Str7`):** Updated Block 2 of [verify.py](verify.py) and [SOLUTION.md](SOLUTION.md) to run multi-start `L-BFGS-B` optimization (3–4 diverse starting points per model, with exact analytical profile MLE over $\kappa$ for `Pow` and `Com`, using 20-point Gauss–Legendre quadrature in `verify.py` verified identical to $<10^{-3}$ log-likelihood against 64-point quadrature) on **both** Nieto-filtered and completely unfiltered (`RAW`) `Str1`–`Str7`, reporting log-likelihoods, $\Delta\mathrm{AIC}_{\text{AND4}-\text{Com}}$, AIC winners, and BIC winners:
  - **Filtered (`Str1_filt`–`Str7_filt`, removing 9.9–13.8% of cells and steepening $\alpha$ by 0.04–0.11):** Multi-start polishing slightly raised `Com(4)` on `Str1_filt` ($656.87\to 657.31$), `Str4_filt` ($719.73\to 719.96$), and `Str5_filt` ($966.73\to 966.95$). `AND4` beats `Com(4)` on `Str1`–`Str3` ($\Delta\mathrm{AIC}=-8.57, -5.94, -3.65$) but trails `Com(4)` on all four filtered smaller-cell sets: `Str4_filt` ($+1.99$), `Str5_filt` ($+1.68$), `Str6_filt` ($+0.79$; though 5-parameter `ANDc5` beats `Com` by $-11.59$), and `Str7_filt` ($+24.73$).
  - **Unfiltered (`Str1_RAW`–`Str7_RAW`, 0% removed):** 4-parameter `AND4` beats 4-parameter `Com(4)` (and every 3-parameter model) on **all 7/7** datasets: `Str1_RAW` ($\Delta\mathrm{AIC}=-77.38$), `Str2_RAW` ($-144.97$), `Str3_RAW` ($-140.60$), `Str4_RAW` ($-21.52$), `Str5_RAW` ($-10.41$), `Str6_RAW` ($-127.48$), and `Str7_RAW` ($-9.55$), with `AND4`/`ANDc5` winning both AIC and BIC on 7/7.
  - **Gentle $3.5\sigma$ outlier-trim sensitivity check (`Str4`–`Str7`, 0.0–1.0% removed):** `Com(4)` still edges `AND4` on `Str4_3.5s` ($+6.06$) and `Str5_3.5s` ($+2.23$), while `AND4` strongly beats `Com(4)` on slow-growth `Str6_3.5s` ($-56.85$) and `Str7_3.5s` ($-9.55$).
  - **Narrowed claim:** Removed the statement that the marginal AND-gate "mechanistically replaces" Nieto et al.'s commitment-size model. [SOLUTION.md](SOLUTION.md) now states plainly that marginal $(S_b, S_d)$ model ranking depends on outlier filtering (with `AND4`'s advantage on raw `Str1`–`Str5` partly driven by tail cells) and that the decisive mechanistic discrimination in favor of the replication-gated AND-gate comes from Block 3's joint conditional likelihood $P(S_d\mid S_b, s_i^{\text{causal}}, \mu)$ using measured replication initiation.
- **Tested and dropped the overlapping-vs.-non-overlapping explanation of Nieto's Fig. 4d boundary:**
  - Dropped the claim in `Comparison with known results` that Nieto et al.'s $\langle S_b\rangle < 2.3\,\mu\text{m}$ boundary corresponds to the $k\ge 1 \to k=0$ replication-cycle overlap transition.
  - Added an explicit quantitative test in Block 2 and Block 3 of [verify.py](verify.py) and [SOLUTION.md](SOLUTION.md): (i) marginal `AND4` $p_H$ on `Str4` ($0.774$ filtered / $0.851$ raw) and `Str5` ($0.829$ / $0.880$) is no lower than on `Str2` ($0.767$ / $0.796$), and (ii) direct replication-tracking data for `Si19_Str4` show $\langle S_b\rangle = 1.891\,\mu\text{m} < 2.3\,\mu\text{m}$ yet **overlapping** replication cycles ($k=1$, $\langle T_d\rangle = 43.0\text{ min}$), minimal causal replication gating ($\Delta\mathrm{LL}_{\text{cau}}=+6.6$, $r(s_i,S_d\mid S_b,w,\mu)=+0.031$), and $p_H = 0.95$, directly refuting that mapping.

---

## Point 2: Revising the Theorem 4 conclusion regarding $n_H > 2.38$ and `ftsZ` buffering

### What was requested
Revise the conclusion that cooperativity $n_H > 2.38$ or `ftsZ` buffering is strictly required: no Hill-type model was analyzed (2.38 was the computed log-slope of the AND-gate elasticity, 2.376), the value varies with assumed noise widths (~1.4 to ~3.1 for widths 0.1 to 0.4), and other explanations are not excluded.

### Changes made
- **Removed the overclaim everywhere:** Deleted all claims that cooperativity $n_H > 2.38$ or native `ftsZ` homeostatic buffering is "strictly required" across `Result`, `Which open part`, `Derivation` (Theorem 4), `Verification` (Block 4), and `Comparison with known results` in [SOLUTION.md](SOLUTION.md), as well as the print statement in [verify.py](verify.py).
- **Restricted Theorem 4 strictly to what is proved:**
  - Proved the exact combined-noise invariance inside the two-lognormal surrogate: $\mathbb{E}[L_c(c)]$, $\mathcal{E}_{\text{AND}}(c)$, and the log-slope $\Lambda_{\text{AND}}(\sigma) = |d\ln|\mathcal{E}_{\text{AND}}|/d\ln c|_{c=1}$ depend solely on $\sigma = \sqrt{\sigma_Z^2+\sigma_R^2}$.
  - Added a complete noise-width sensitivity sweep over $(\sigma_Z, \sigma_R)\in[0.10, 0.40]^2$ in Block 4 of [verify.py](verify.py) and [SOLUTION.md](SOLUTION.md): $\Lambda_{\text{AND}}(\sigma)$ spans **$1.3796$** (at $\sigma_Z=\sigma_R=0.40$) to **$3.1242$** (at $\sigma_Z=\sigma_R=0.10$), with $2.3761$ at baseline $(0.20, 0.16)$ and $[2.3076, 2.5423]$ over width pairs matching WT $\mathbb{E}[L_c]=2.8623\pm 0.02\,\mu\text{m}$ and $p_H\in[0.60,0.72]$, remaining strictly $>1$ for all $\sigma < \sigma_{\text{crit}} = 0.8840$.
  - Framed the result precisely: *within the independent two-lognormal $L_{c,Z}(c)\propto c^{-1}$ surrogate* (for any realistic combined noise $\sigma < 0.884$), linear turnover, arbitrary non-cooperative ($n_H=1$) Michaelis–Menten ClpXP saturation ($u\,d\ln E_c/du < 1$), and simple critical-concentration shifts $c_{\text{crit}}$ cannot flatten the $1.0\text{--}1.1\times$ shoulder.
  - Added an explicit analytical/numerical check in [verify.py](verify.py) for genuine Hill-cooperative saturable proteolysis $s_{\text{nom}}\propto c_{\text{eff}}+v c_{\text{eff}}^{n_H}/(K^{n_H}+c_{\text{eff}}^{n_H})$ (globally monotonic, with exact supremum $\sup u\,d\ln E_c/du = n_H$): at $n_H = 1.5 < 2.38$ it reaches $1.4831$ (approaching $1.5000$), already exceeding $\Lambda_{\text{AND}}(0.5657) = 1.3796$ at $\sigma_Z=\sigma_R=0.40$, making clear why baseline $\Lambda_{\text{AND}} = 2.3761$ cannot be interpreted as a universal lower bound $n_H > 2.38$. Also fixed the critical-concentration log-slope formula in `SOLUTION.md` to $d\ln E_c/d\ln c = -c_{\text{crit}}/(c-c_{\text{crit}}) < 0$.
  - Explicitly stated that mechanisms outside the two-lognormal $c^{-1}$ surrogate (cooperative FtsZ bundling / FtsA conformational switching, native `ftsZ` autoregulation, non-independent/non-lognormal noise, or reporter-vs.-unlabeled-FtsZ calibration offsets) remain open and are not excluded by Theorem 4.

---

## Point 3: Correcting the doubling-time span for the common FtsZ turnover rate

### What was requested
Correct the quoted 6-fold doubling-time span ($29.4\text{--}184.1\text{ min}$) for the common FtsZ turnover rate: the nine conditions used ($\Delta\mathrm{LL}_{\text{deg}} > 2$) span $42.1\text{--}184.1\text{ min}$ (about 4.4-fold) because the $29.4\text{ min}$ condition (`Si19_Str1`, $\Delta\mathrm{LL}_{\text{deg}} = +0.7$) is excluded.

### Changes made
- **Corrected every occurrence** in [SOLUTION.md](SOLUTION.md) (`Result`, `Which open part`, `Verification`, `Comparison with known results`) and added explicit computation & assertions in Block 3 of [verify.py](verify.py):
  - **Old claim:** "6-fold span of $37\,^\circ\text{C}$ doubling times ($29.4\text{--}184.1\text{ min}$)."
  - **New claim:** **4.4-fold ($4.37\times$) span of $37\,^\circ\text{C}$ doubling times ($42.1\text{--}184.1\text{ min}$)** across the 9 conditions with $\Delta\mathrm{LL}_{\text{deg}} > 2$ ($\gamma \in [0.0019, 0.0058]\text{ min}^{-1}$, median $0.0035\text{ min}^{-1}$, $t_{1/2} = 195.4\text{ min}$), explicitly noting that `Si19_Str1` ($29.4\text{ min}$, $\Delta\mathrm{LL}_{\text{deg}}=+0.7$) and two small-sample Le Treut conditions (`LT21_glucose+U`, $+0.2$; `LT21_glycerol 6aa+U`, $+0.4$) have $\Delta\mathrm{LL}_{\text{deg}} \le 2$ and are excluded.
  - Added the all-12-conditions sensitivity check transparently in Block 3 ($29.4\text{--}184.1\text{ min}$, $6.27$-fold: $\gamma \in [0.0015, 0.0058]\text{ min}^{-1}$, median $0.0030\text{ min}^{-1}$, $t_{1/2} = 232.6\text{ min}$).

---

## Additional Hygiene & Consistency Fixes
- Replaced local absolute paths in `SOLUTION.md` (`Verification`) with clean relative paths (`verify.py`, `data/`).
- Refined the Block 3 $p_H$ summary ranges so every condition in the 12-dataset table is represented accurately ($k\ge 1$: $p_H\in[0.76, 0.99]$ across all 8 overlapping datasets; $k=0$: $p_H\in[0.55, 0.60]$ in the three large-sample slow datasets and $0.85$ in small-sample `LT21_acetate+U`).
- Added `data/PROVENANCE.md` documenting primary sources for all bundled CSV files, and verified all 12 cited sources directly in full text.
