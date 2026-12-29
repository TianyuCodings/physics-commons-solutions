# Revision Summary — PC-006478 (Issue #11963)

Every numbered request from the reviewer comment on issue `#11963` (2026-12-29), together with the automatic arXiv metadata warning on `#11963`, has been addressed completely in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Population-mock conclusion, title, and verbatim `verify.py` output

**Reviewer request:**
> Please correct the population-mock conclusion, including the title: your own verify_output.txt has 14 scenarios, of which 9 have p12 above 0.05, including pure-cusp 1c and 1d (1d: p6 = 0.292, p12 = 0.122, Q=1 outliers 8.1 against 5 observed), uniform mixed 3b (p12 = 0.404) and universal DC14 2c (p12 = 0.212), so the data do not show that only mixed cusp and core halos with quality-stratified systematics fit; please also restore lines 1d, 2d, 3a and 3c to the output quoted as verbatim in SOLUTION.md.

**Changes made:**
- **Title revised:** Removed `"mixed cusp-core needed"` from the submission title (previously `[PC-6478] Solution: SPARC dwarf census: 16 of 90 are high-eta_bar low-eta_rot outliers; inclination correlates with eta_bar (r=0.29), mixed cusp-core needed`). New title in `SOLUTION.md` (and recommended GitHub issue title): `SPARC Dwarf Rotation-Curve Audit, UGCA 320 Resolution, Supernova Core-Formation Energetics, and 12-Cell Population Mocks`.
- **Population-mock conclusion corrected throughout (`Result`, `Which open part`, `Derivation` Sec. 4, `Comparison with known results`):**
  - **Old claim:** *"Only mixed cusp+core halos (~40–50% cored, r_c = 1.5 R_e) combined with Q-stratified kinematic/baryonic systematics simultaneously reproduce the full plane and Q-split."*
  - **New result (exact across all 14 scenarios, adding bootstrap $p_Q$ alongside $p_6$ and $p_{12}$):**
    - **9 of 14 scenarios pass the omnibus 12-cell test ($p_{12} > 0.05$):** `1c` ($p_{12}=0.136$), `1d` ($p_6=0.292, p_Q=0.068, p_{12}=0.122$, $Q=1$ outliers `8.1` vs `5`), `2c` ($p_6=0.998, p_{12}=0.212$), `2d` ($p_{12}=0.164$), `3b` ($p_6=0.916, p_Q=0.056, p_{12}=0.404$), `3c` ($p_{12}=0.172$), `4a` ($p_{12}=0.774$), `4b` ($p_{12}=0.850$), and `4c` ($p_{12}=0.280$).
    - **5 of 14 scenarios are rejected at $p_{12} \le 0.05$:** `1a` ($0.000$), `1b` ($0.000$), `2a` ($0.030$), `2b` ($0.028$), and `3a` ($0.026$).
    - **4 of 14 scenarios pass all three tests simultaneously ($p_6, p_Q, p_{12} > 0.05$):** `1d` (pure-cusp + uniform 15% inner disequilibrium), `3b` (uniform mixed `coreNFW`), `4a`, and `4b` ($Q$-stratified mixed `coreNFW`).
    - Universal `DC14` (`2c`, `2d`, `3c`, `4c`) passes omnibus $p_{12}$ (`0.164`–`0.280`) but fails the targeted 2-cell $Q$-split diagnostic ($p_Q = 0.000$–$0.024$) by overpredicting $Q=1$ outliers (`10.3`–`11.8` vs `5`).
    - Explicitly state that the 90-dwarf SPARC data **favor** `4b`/`4a` ($G^2_{12}=4.90$–$5.79$, $\Delta G^2_{12}\approx 4.6$–$9.2$ lower than `3b`, `2c`, `1d`) but **do not uniquely require** mixed cusp+core halos with $Q$-stratified systematics at $p < 0.05$.
- **Complete verbatim output restored:** `SOLUTION.md` (`## Verification`) now embeds **100% of `verify.py`'s 160-line stdout verbatim** — including all 14 scenario lines `1a`–`4c` (`1d`, `2d`, `3a`, `3c` restored) as well as all rows of Modules 1–4 — and `verify.py` explicitly prints and asserts `pass_p12 == 9`, `rej_p12 == 5`, and `pass_all3 == 4`.

---

## Request 2: Withdraw/redo "5 of 16 energetically unreachable", separate unphysical/unsolved cases, and propagate observational uncertainties

**Reviewer request:**
> Please withdraw or redo the statement that 5 of 16 outliers are energetically unreachable: CamB and UGC02455 are set to infinity only because eta_bar exceeds 1, UGC06818 and UGC07577 have no halo-mass solution so no energy is computed, and the one finite case, UGC08837, falls from 115% to about 5% at -2 sigma concentration when the Vmax target alone is lowered by 5% (within its quoted error), so unphysical or unsolved cases should be reported separately and the count should carry observational uncertainties.

**Changes made:**
- **Withdrawn old claim everywhere (`Result`, `Which open part`, `Derivation` Sec. 3, `Comparison`):** Removed the statements that `5/16` (at $-2\sigma\,c_{200}$) or `7/16` (at median $c_{200}$) outliers are energetically unreachable by SN core formation.
- **Disjoint 4-category physical classification implemented in `verify.py` (Module 4) and `SOLUTION.md`:**
  - **Old count:** Pooled `2` unphysical + `2` unsolved + `1` finite into `"5/16 violate eps_SN <= 10% at -2 sigma"` (and `"7/16 at median"`).
  - **New nominal breakdown (16 resolved outliers):**
    1. **Unphysical baryonic oversubtraction ($\eta_{\rm bar} \ge 1$, no non-negative DM profile, no energy computed):** **2/16** (`CamB` $\eta_{\rm bar}=2.168, Q=2$; `UGC02455` $\eta_{\rm bar}=3.407, Q=3$).
    2. **Super-solid-body inner-to-outer rise / no finite monotonically non-increasing spherical halo solution ($V_{\rm sb,max} < V_{\max}$, no energy computed):** **2/16** (`UGC06818`: $V_{\rm sb,max}=56.29$ vs $V_{\max}=74.40\pm 6.00\,\mathrm{km\,s^{-1}}$, ratio $0.757$; `UGC07577`: $17.64$ vs $17.80\pm 3.17\,\mathrm{km\,s^{-1}}$, ratio $0.991$).
    3. **Finite `coreNFW(n=1)` solutions with $\epsilon_{\rm SN}(<R_e) > 10\%$:** **3/12** finite cases at median $c_{200}$ (`UGC08837` $2204.58\%$, `IC2574` $89.51\%$, `D631-7` $45.55\%$), dropping to **1/12** at $-2\sigma\,c_{200}$ (`UGC08837` $115.14\%$; `IC2574` $9.21\%$; `D631-7` $7.48\%$; $Q=1$: `0/5`).
    4. **Finite `coreNFW(n=1)` solutions with $\epsilon_{\rm SN}(<R_e) \le 10\%$:** **9/12** at median $c_{200}$ and **11/12** at $-2\sigma\,c_{200}$ (`5/5` in $Q=1$).
- **Explicit `UGC08837` sensitivity test added to `verify.py` and `SOLUTION.md`:** Nominal `UGC08837` sits $3.0\%$ below the solid-body ceiling ($V_{\rm sb,max}=49.42$ vs $V_{\max}=48.00\pm 3.00\,\mathrm{km\,s^{-1}}$). Lowering $V_{\max}$ by $5\%$ ($48.00\to 45.60\,\mathrm{km\,s^{-1}}$, within its $6.25\%$ error) drops $\epsilon_{\rm SN}(-2\sigma)$ from **$115.14\%$ to $5.01\%$** (fixed $r_{\rm fid}$; $5.56\%$ with self-consistent $r_{\rm fid}$; $3.04\%/3.45\%$ at $-1\sigma = -6.25\%$).
- **Correlated observational Monte Carlo propagation added (`N_MC = 500` over $D\pm e_D$, $i\pm e_i$, $V_{\max}\pm e_{V,\max}$, $V_{\rm fid}\pm e_{V,\rm fid}$, $\Upsilon_d\sim 0.5\times 10^{\mathcal{N}(0,0.11)}$):**
  - Population counts across the 16 outliers (median [16–84%], mean $\pm$ SD):
    - Unphysical: **`3 [2–4]`** (`3.36 ± 1.15`; `CamB` $P=0.94$, `UGC02455` $P=0.92$).
    - Super-solid-body / no spherical halo solution: **`2 [1–3]`** (`1.87 ± 1.17` med / `1.84 ± 1.17` $-2\sigma$; `UGC06818` $P_{\rm sb}=0.45$, `UGC08837` $P_{\rm sb}=0.45$).
    - Finite $\epsilon_{\rm SN} > 10\%$: **`3 [2–5]`** (`3.14 ± 1.40`) at median $c_{200}$; **`1 [0–2]`** (`1.46 ± 1.04`; $Q=1$: `0 [0–1]`) at $-2\sigma\,c_{200}$.
    - Finite $\epsilon_{\rm SN} \le 10\%$: **`8 [6–9]`** (`7.63 ± 1.65`) at median $c_{200}$; **`9 [8–11]`** (`9.35 ± 1.55`; $Q=1$: `4 [3–4]`) at $-2\sigma\,c_{200}$.
  - No individual outlier exceeds $P(\text{finite }\epsilon_{\rm SN}(-2\sigma) > 10\%) = 0.33$ (max `D631-7` $0.33$, `IC2574` $0.30$, `UGC08837` $0.13$ with conditional median $1.5\%$ among finite draws).

---

## Request 3: Fix the variational theorem's range ($S_{\rm crit}$ vs $S_{\rm glob}$)

**Reviewer request:**
> Please fix the variational theorem's range: for S_DM between about 0.97281 and your S_glob = 0.972885 some n < 1 needs slightly less energy than n = 1 (the grid in verify.py stops at n = 0.99 and misses this), so the statement should stop at S_crit = 0.972809 or lower.

**Changes made:**
- **Old statement:** Claimed $n=1$ is the unique global minimizer of $E_{\rm core,DM}$ whenever $S_{\rm DM} \le S_{\rm glob} = 0.972885$ (computed on a coarse grid ending at $n=0.99$, which missed interior minima $n^*\in(0.99, 1)$).
- **New theorem statement and proof (`Result`, `Derivation` Sec. 3, `verify.py` Module 4):**
  - Replaced $S_{\rm glob} = 0.972885$ with the **sharp iff threshold $S_{\rm crit} = 0.972809$** ($0.9728089317$, i.e. $>2.72\%$ inner suppression) for $E_{\rm core,DM}$, and **$S_{\rm crit,b} = 0.965180$** ($>3.48\%$ suppression) for $E_{\rm core,bDM}$ ($p=2$) and hence for the combined total small-$r_c/r_s$ core energy $E_{\rm core} = E_{\rm core,DM} + E_{\rm core,bDM}$.
  - Added an elementary analytical proof that $h(x) = -x\ln x / [(1-x^2)\operatorname{arctanh}(x)]$ satisfies $h'(x) < 0$ strictly on $(0,1)$, proving strict monotonicity of $\partial\ln\Phi_{\rm DM}/\partial n$ in $S_{\rm DM}$ and therefore proving both that $n=1$ fails for **every** $S_{\rm DM} > S_{\rm crit}$ and that $n=1$ is globally optimal for **every** $S_{\rm DM} \le S_{\rm crit}$ (given $\partial\ln\Phi_{\rm DM}/\partial n(n; S_{\rm crit}) < 0$ on $(0,1)$).
  - Upgraded `verify.py` Module 4 to multi-panel 64-point Gauss-Legendre quadrature (verifying $I_{\rm DM}(1)=\pi^2/12$, $I_{\rm bDM}(1,2)=\frac{3}{8}\zeta(3)$, and $I'_{\rm DM}(0^+)=\pi^4/96$ to $<7\times 10^{-15}$), checking $\partial\ln\Phi/\partial n < 0$ over a dense grid up to $n = 1 - 10^{-7}$ (explicitly covering $n\in(0.99, 1)$), explicitly verifying that $n^* = 0.999265$ at $S_{\rm DM}=0.972820$ and $n^* = 0.994957$ at $S_{\rm DM}=0.972885$ beat $n=1$, and confirming finite-$r_c/r_s$ optimality of $n=1$ across all 12 solvable SPARC outliers.

---

## Additional Verification Cleanup: arXiv Metadata & Citation Audit

- Checked every cited arXiv record directly against `https://arxiv.org/abs/<id>` and corrected the title/author mismatches flagged by the automatic check on `#11963` (plus additional minor author-initial/title errors in the previous `SOLUTION.md`), including `arXiv:2603.25386` (Zabel et al., *Tracing neutral hydrogen in UGCA 320: A MHONGOOSE perspective on an edge-on dwarf galaxy in a group environment*), `arXiv:2404.16247` (Sands et al.), `arXiv:2512.11033` (Dado et al.), `arXiv:2511.23106` (Chase, H., Dado, D., et al.), `arXiv:2510.11800` (Cruz, Brooks, Lisanti, et al.), `arXiv:2609.25220` (Sarrato-Alós, J.), `arXiv:2611.15528` (Yuan, Q., Shi, Y., Li, X., et al.), `arXiv:2505.22727`, `arXiv:2203.16652`, `arXiv:2610.15071`, and added verified entries for Read+16, Dutton & Macciò (2014), Moster+13, and Di Cintio+14.
