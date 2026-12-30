# Changes Addressing Reviewer Requests on Issue #11489 (PC-98 / `PC-000098`, Revision Round 2)

All three reviewer requests from issue `#11489` (`pc-intake:revision-2`, 2026-12-29) have been addressed through mathematical revision, new verification tests, explicit withdrawal of overstated inner-$2''$ claims, and full synchronization of `SOLUTION.md`, `README.md`, `verify.py`, and truncation-safe drop-in text for GitHub issue `#11489`. Every revised number is independently computed and asserted by `verify.py` (runtime `24.4 s`, exit status `0` with zero warnings under `python3 -I -W error`, Python 3 stdlib + `numpy 2.2.6` + `scipy 1.15.3`).

---

## Request 1: Synchronizing Issue #11489 ("Which open part", "Result", Title, and Repo `README.md`) Without Truncation

**Reviewer critique:** Issue `#11489`'s `"Which open part does this address?"` still contained Round-0 text claiming that the model *"quantitatively explain[s] the radial and K_s-band deficit"* inside $2''$ and announcing an outer boundary for *all* steady-state collisional mechanisms; both that section (truncated at 1,499 chars) and the end of `"Result"` (truncated at 3,499 chars, cutting off the $K_s$-limitation bullet) were cut off. In addition, our audit of `TianyuCodings/physics-commons-solutions` found that the top-level `PC-000098/README.md` still contained the unrevised Round-0 write-up, and the issue Title still claimed a model *"for the Galactic Center bright red-giant deficit inside 2 arcsec"*.

**Changes made:**
1. **Tightened `## Which open part` in `SOLUTION.md` to strictly `< 1,200` characters** (1,170 chars, well below GitHub's 1,499-char truncation boundary), completely removing the withdrawn claims of explaining the radial/$K_s$-band deficit inside $2''$ or bounding *all* steady-state collisional mechanisms, and explicitly stating the three open observational features.
2. **Prepared truncation-safe drop-in replacement text below** (`## Required GitHub Issue & Repository Sync`) for the issue **Title**, **`### Which open part does this address?`** (`< 1,200` chars), **`### Earlier submissions this builds on`** (`< 300` chars), and **`### Result`** (`< 3,300` chars, well below GitHub's 3,499-char cutoff so nothing truncates).
3. **Created a synchronized `submission/README.md`** matching revised `SOLUTION.md` verbatim with zero stale claims, ready to overwrite the stale top-level `PC-000098/README.md`.

---

## Request 2: Withdrawing the Claim of Resolving Rom & Quataert (2026)'s Discrepancy and Explaining the Bright-Giant Deficit Inside $2''$

**Reviewer critique:** Rom & Quataert (2026)'s problem is an excess over the $\sim 1\,\text{arcsec}^{-2}$ inferred by Schödel et al. (2020) for $K_s \le 15$, whereas fiducial Model 2 still gives $\sim 2.5\text{--}2.9\,\text{arcsec}^{-2}$ for $K_s < 15$ at $0.3''\text{--}1''$ (only $16\%$ below undepleted Model 0 at $1''$), and Habibi et al. (2019)'s central count of $3$ stars with $K_s < 15$ is also consistent with no depletion ($4.59$ expected).

**Changes made:**
1. **Withdrew the claims** that our model resolves Rom & Quataert (2026)'s observational discrepancy with Schödel et al. (2020) or quantitatively explains the bright-giant deficit inside $2''$ everywhere (`SOLUTION.md`, `README.md`, and the drop-in issue Title / `Which open part` / `Result`).
2. **Fixed a minor radius-label mismatch in `verify.py` and added a full inner-$2''$ audit (`verify.py` §3C, `SOLUTION.md` §Result, §Derivation 2, §Verification 3a–3b):**
   - Fixed the print label `Sig(1")` $\to$ `Sig(0.9")` in `summarize_projected_model` (since `R_proj_as[2] = 0.9"`), and explicitly computed $\Sigma(K_s < 15)$ across exact $R_{\rm proj} = (0.3'', 0.5'', 0.9'', 1.0'', 1.5'', 2.0'', 3.0'', 4.3'')$.
   - Confirmed exact Model 2 values vs. undepleted Model 0:
     - Model 0 (undepleted): $\Sigma(K_s<15) = 4.84$ ($0.3''$), $3.86$ ($0.5''$), $2.95$ ($0.9''$), $2.81$ ($1.0''$), $2.33$ ($1.5''$), $2.03\,\text{arcsec}^{-2}$ ($2.0''$).
     - Model 2 (fiducial $3000$ BHs): $\Sigma(K_s<15) = \mathbf{2.90}$ ($0.3''$, $-40.1\%$), $\mathbf{2.76}$ ($0.5''$, $-28.3\%$), $\mathbf{2.48}$ ($0.9''$, **$-16.1\%$**), $\mathbf{2.41}$ ($1.0''$, **$-14.2\%$**), $2.13$ ($1.5''$, $-8.5\%$), $1.92\,\text{arcsec}^{-2}$ ($2.0''$, $-5.6\%$).
     - Even at GRAVITY $3\sigma$ ($7108$ BHs, Model 2b), $\Sigma(K_s<15) = 2.36\text{--}2.79\,\text{arcsec}^{-2}$ across $0.3''\text{--}1.0''$, and in KG26's geometric limit (Model 3), $2.27\text{--}2.68\,\text{arcsec}^{-2}$.
   - Quantified what the RC+AGB normalization actually does: it eliminates a $1.82\times$ pure-RGB bias, cutting pure-RGB Model 1 ($6.06\text{--}8.58\,\text{arcsec}^{-2}$ at $0.3''\text{--}1.0''$, matching Rom & Quataert's $4\text{--}7\,\text{arcsec}^{-2}$) roughly in half to $2.41\text{--}2.90\,\text{arcsec}^{-2}$ — **still $2.4\text{--}2.9\times$ above Schödel et al. (2020) Fig. 12's $\sim 1\,\text{arcsec}^{-2}$**.
   - Computed the **line-of-sight projection floor** (`verify.py` §3C): even an artificial $100\%$ 3D cavity inside $r < 1''$ ($r < 2''$) still projects to $2.20\text{--}2.81\,\text{arcsec}^{-2}$ ($1.51\text{--}1.57\,\text{arcsec}^{-2}$) at $0.3''\text{--}1.0''$ from foreground/background stars alone; reaching $\sim 1\,\text{arcsec}^{-2}$ requires 3D evacuation out to $r \approx 5''$ ($0.20\,\text{pc}$, yielding $0.94\text{--}1.00\,\text{arcsec}^{-2}$) or a lower $K_s<15$ normalization.
   - Added exact **Poisson consistency tests** (`scipy.stats.poisson`) for Habibi et al. (2019)'s central $1\,\text{arcsec}^2$ counts:
     - $K_s < 15.0$: $3$ observed vs. $4.59$ undepleted $\implies$ one-sided $P(N\le 3) = \mathbf{0.327}$, two-sided $p = \mathbf{0.640}$ (**fully consistent with no depletion**).
     - $K_s < 13.4$ ($R>30\,R_\odot$): $0$ observed vs. $1.27$ undepleted $\implies$ $P(0) = \mathbf{0.281}$, two-sided $p = \mathbf{0.643}$ (**consistent with no depletion**).
     - $K_s < 16.0$: $11$ observed vs. $16.56$ undepleted $\implies$ $P(N\le 11) = 0.101$, two-sided $p = 0.217$; $K_s < 15.5$: $4$ observed vs. $9.84$ undepleted $\implies$ $P(N\le 4) = 0.032$, two-sided $p = 0.076$.
3. **Updated the list of genuinely open components from two to three:** (a) the inner-$2''$ bright-giant ($K_s\le 15$) excess over Schödel et al. (2020)'s $\sim 1\,\text{arcsec}^{-2}$, (b) Schödel et al. (2020) Table 4's steep 1-mag $K_s$-slope gradient (also correcting an earlier Table 3 $\to$ Table 4 citation typo), and (c) Gallego-Cano et al. (2024)'s extended flat core out to $r_{\rm br}=7.4\pm 1.2''$.

---

## Request 3: Correcting the Invalid Outer-Core Slope Upper Bounds $\alpha(2''\text{--}7.4'')$

**Reviewer critique:** Stating $\alpha(2''\text{--}7.4'') \le -0.393$ to $-0.286$ by projecting $S_{\min}(r)$ at every radius is invalid as an upper bound (for example, keeping $S_{\min}$ inside $0.217\,\text{pc}$ and no depletion outside gives $\approx -0.348$ instead of $\le -0.368$ for the $3\sigma$ baseline, and $\approx -0.250$ instead of $\le -0.286$ for the BH-Roche case). A valid bound using the depleted lower limit at inner fit radii and undepleted density at outer radii is $\approx -0.35$ to $-0.18$ across the nine cases, which is still far from a flat core.

**Changes made:**
1. **Withdrew all invalid projected-$S_{\min}$ slope inequalities** (`<= -0.393` to `<= -0.286` over $2''\text{--}7.4''$, and `<= -0.261` to `<= -0.169` over $0.5''\text{--}7.4''$) and also fixed the undepleted $2''\text{--}7.4''$ reference slope (`-0.499` over $2''\text{--}7.4''$, versus `-0.478` over $0.5''\text{--}7.4''$).
2. **Explicitly reproduced the reviewer's counterexamples** in `verify.py` (`compute_valid_slope_bounds`) and `SOLUTION.md` (§Derivation 3.4 & §Verification Table 2): keeping $S_{\min}(r)$ inside $0.217\,\text{pc}$ and $S(r)=1$ outside yields $\alpha(2''\text{--}7.4'') = \mathbf{-0.347}$ (violating old $\le -0.368$) for Case 2 ($3\sigma$ baseline) and $\mathbf{-0.249}$ (violating old $\le -0.286$) for Case 9 (BH-Roche ceiling).
3. **Proved and computed TWO mathematically valid global upper bounds** holding unconditionally for *every* measurable 3D survival profile $S_{\min}(r) \le S(r) \le 1$:
   - **Direct Pointwise-$\Sigma$ Upper Bound ($\alpha_{\rm upper}^{\rm pw}$):** Setting $\Sigma(R_k) = \Sigma_{\min}(R_k)$ at inner fit radii ($w_k < 0$, $R_k < R_{\rm geom}$) and $\Sigma_0(R_k)$ at outer radii ($w_k > 0$, $R_k > R_{\rm geom}$).
   - **Tighter Abel-Coupled Continuous 3D Certified Upper Bound ($\alpha_{\rm upper}^{\rm 3D}$):** Linearly majorizing $\alpha[S]$ via the exact tangent upper bound on concave $\ln \Sigma_k$ ($w_k > 0$) and exact secant lower bound on $[\Sigma_{\min,k}, \Sigma_{0,k}]$ ($w_k < 0$), then maximizing the resulting linear functional pointwise over $S(r) \in [S_{\min}(r), 1]$ (verified across $n_{\rm GL}=24\to 48\to 96$ to $1.03\times 10^{-6}$ and against $>18{,}500$ structured adversarial and random/step 3D profiles with zero violations).
4. **Exact old $\to$ new outer-core slope bounds across all 9 cases (`alpha(2"-7.4")`, undepleted `-0.499`):**
   - Case 1 ($3000$ BH thinning): old invalid `-0.393` $\to$ **valid 3D-CERT $\le -0.374$**, **valid PW $\le -0.352$** (step $0.217\,\text{pc}$: $-0.377$)
   - Case 2 ($7108$ BH $3\sigma$ baseline): old invalid `-0.368` $\to$ **valid 3D-CERT $\le -0.343$**, **valid PW $\le -0.313$** (step $0.217\,\text{pc}$: $-0.347$)
   - Case 3 ($7108$ BH extreme stress): old invalid `-0.312` $\to$ **valid 3D-CERT $\le -0.271$**, **valid PW $\le -0.221$** (step $0.217\,\text{pc}$: $-0.279$)
   - Case 4 ($7108$ BH $f=1.0$): old invalid `-0.400` $\to$ **valid 3D-CERT $\le -0.383$**, **valid PW $\le -0.362$** (step $0.217\,\text{pc}$: $-0.385$)
   - Case 5 ($3000$ BH profile-indep $\kappa=4.71$): old invalid `-0.348` $\to$ **valid 3D-CERT $\le -0.320$**, **valid PW $\le -0.287$** (step $0.217\,\text{pc}$: $-0.325$)
   - Case 6 ($7108$ BH profile-indep $\kappa=4.71$): old invalid `-0.309` $\to$ **valid 3D-CERT $\le -0.272$**, **valid PW $\le -0.226$** (step $0.217\,\text{pc}$: $-0.280$)
   - Case 7 ($7108$ BH profile-indep $\kappa=14.48$): old invalid `-0.301` $\to$ **valid 3D-CERT $\le -0.262$**, **valid PW $\le -0.213$** (step $0.217\,\text{pc}$: $-0.271$)
   - Case 8 ($7108$ BH geometric ceiling): old invalid `-0.317` $\to$ **valid 3D-CERT $\le -0.278$**, **valid PW $\le -0.232$** (step $0.217\,\text{pc}$: $-0.286$)
   - Case 9 ($7108$ BH geo+BH-Roche ceiling): old invalid `-0.286` $\to$ **valid 3D-CERT $\le -0.238$**, **valid PW $\le -0.178$** (step $0.217\,\text{pc}$: $-0.249$)
   - Similarly, over $0.5''\text{--}7.4''$ (undepleted $-0.478$): valid 3D-CERT spans **$-0.258$ to $-0.137$** and valid PW spans **$-0.243$ to $-0.096$**. All valid bounds remain strongly cuspy and far from Gallego-Cano et al. (2024)'s flat core ($\Gamma_{\rm in}=0.00\pm 0.08$).

---

## Required GitHub Issue & Repository Sync

> **Repository sync action required:** Replace the stale top-level `PC-000098/README.md` in `TianyuCodings/physics-commons-solutions` (which currently still holds the Round-0 text) with `submission/README.md`, update `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md`, regenerate `verify_output.txt`, and update issue `#11489`'s Title, `Which open part does this address?`, `Earlier submissions this builds on`, and `Result` with the exact truncation-safe drop-in blocks below. (Note: `### Sources used` on issue `#11489` was also previously truncated at 3,000 chars; either link directly to `submission/SOLUTION.md#sources` or keep the pasted source list under 2,900 chars.)

### Drop-in Issue Title

```text
[PC-98] Improvement: Phase-space physical collisions, GRAVITY-2024 outer-core slope bounds, sky-projected anisotropy, and transient ceilings for the Galactic Center giant deficit
```

### Drop-in `### Which open part does this address?` (< 1,200 chars)

```markdown
PC-98 asks what causes the radial and $K_s$-band dependence of the Galactic Center bright-giant deficit (`arXiv:2608.25253`). We resolve four theoretical gaps while isolating three unresolved observations:

1. **2026 collision models:** Unifying phase-space averaging with physical MS+BH stripping and an RGB+RC+AGB KLF removes a $1.82\times$ pure-RGB bias and finds a $4.57\times$ timescale error in Kim & Goodman (2026) Fig. 2.
2. **GRAVITY-2024 outer-core bounds:** For steady-state isotropic MS+BH RGB+RC collisions with KH cooling, we prove full-history survival bounds and valid slope limits $\alpha(2''\text{--}7.4'') \le -0.362$ to $-0.178$ (pointwise) and $\le -0.383$ to $-0.238$ (3D Abel-coupled).
3. **RC ordering & kinematics:** We prove RC Post-Tip Ordering and compute KG26 §4's sky-projected anisotropy ($\sigma_T/\sigma_R=1.061$ at $0.5''$).
4. **Transient ceilings:** We derive replenishment, radially restricted RC ceilings, and SFH bounds for jets and clumpy disks.
5. **Still open:** (a) inner-$2''$ $K_s\le 15$ excess over Schödel+20's $\sim 1\,\text{arcsec}^{-2}$, (b) Schödel+20's steep $K_s$-slope gradient, and (c) the flat core out to $7.4''$.
```

### Drop-in `### Earlier submissions this builds on`

```markdown
None. A search of the Physics Commons GitHub repository for `[PC-98]` and `PC-000098` confirms zero earlier accepted or closed submissions (only this open revision issue `#11489`). For the full literature comparison table (2009–2026), see `submission/SOLUTION.md`.
```

### Drop-in `### Result` (< 3,300 chars — strictly below GitHub's 3,499-char truncation cap)

```markdown
We unify and extend the 2026 GC giant-deficit models (Kim & Goodman 2026, `arXiv:2601.16191`; Rom & Quataert 2026, `arXiv:2606.14843`; Kurfürst et al. 2026, `arXiv:2608.25253`) via isotropic Keplerian velocity/eccentricity averaging, physical MS+BH stripping, a 1D Fokker-Planck PDE, an RGB+RC+AGB $K_s$ KLF on the Nuker NSC, and GRAVITY (2024, `arXiv:2409.12261`) S2-orbit limits ($N_{\rm BH}(<0.1\,\text{pc})\le 1153\text{--}7108$ at $1\sigma\text{--}3\sigma$, excluding Dale+09's $20{,}000$-BH cusp at $>2.6\times$ above $3\sigma$):

1. **Unified 2026 model, inner-$2''$ audit & limitations:** Velocity/eccentricity averaging boosts MS stripping $11.99\times$ ($24.73\times$ at $f_{\rm strip}=0.4$) at $20\,\text{mpc}$ circular and $53.1\times\text{--}112.8\times$ on eccentric orbits ($j=0.5,0.3$) over RQ26's circular-$v$ approx; RC+AGB removes a $1.82\times$ pure-RGB bias, cutting $\Sigma(K_s<15)$ from $4\text{--}7$ to **$2.41\text{--}2.90\,\text{arcsec}^{-2}$** at $0.3''\text{--}1.0''$ (Model 2, $3000$ BHs). **We withdraw claiming to resolve RQ26's discrepancy or explain the inner-$2''$ deficit:** Model 2 still exceeds Schödel+20's $\sim 1\,\text{arcsec}^{-2}$ by $2.4\text{--}2.9\times$ ($16.1\%$ below undepleted at $0.9''$, $14.2\%$ at $1.0''$); even a $100\%$ 3D cavity inside $2''$ projects to $1.51\text{--}1.57\,\text{arcsec}^{-2}$; and Habibi+19's $3$ stars ($K_s<15$) match no depletion ($4.59$ expected, Poisson $p=0.327$, 2-sided $0.640$). Model 2 fails Schödel+20 Table 4's $K_s$-slope trend ($+0.13\pm0.32$ to $-0.59\pm0.14$), giving $-0.293, -0.284, -0.343, -0.382$ over $14\text{--}18$ (contrast $+0.089$; $+0.149$ at $\gamma_s=1.75$). KG26 Fig. 2's fit is $4.57\times$ shorter than H-burning ($6.64$ vs. $30.35\,\text{Myr}$ / $\approx 27\,\text{Myr}$ MESA).
2. **Theorem 1 (KH cooling, survival & valid outer-core slope bounds):** With $t_{\rm KH}/t_{\rm col,pen}\le 1.9\times 10^{-4}$ at $a\ge 0.15\,\text{pc}$ ($7108$ BHs, $j=0.3$), shock heat radiates between hits and only unbound mass loss accumulates over $2\to 165\,R_\odot$ + RC. At $0.20\text{--}0.30\,\text{pc}$, 3D RC survival stays $\ge 0.719\text{--}0.830$ under a BH-Roche ceiling ($0.847\text{--}0.913$ at $3\sigma$ baseline). Replacing invalid projected-$S_{\min}$ slopes, valid upper bounds across all 9 cases are **$\alpha(2''\text{--}7.4'')\le -0.362$ to $-0.178$** (pointwise) and **$\le -0.383$ to $-0.238$** (3D Abel-coupled; undepleted $-0.499$) — far from Gallego-Cano+24's flat core ($\Gamma_{\rm in}=0.00\pm 0.08$ to $7.4''$).
3. **Theorem 2 (RC ordering & kinematics):** Steady-state RGB collisions enforce $S_{\rm RC}\le S_{\rm RGB}$ and give $\sigma_T/\sigma_R=1.061$ at $0.5''$ ($N\approx 2386$ stars for $3\sigma$ proper motions vs. $N\approx 37$ S-star orbits, $\langle j\rangle_{\rm FP}=0.783$).
4. **Theorem 3 (Transients):** A past AGN jet ($3.5\,\text{Myr}$ ago) gives $\Delta M\le 4.26\times 10^{-6}\,M_\odot$ ($r\ge 0.02\,\text{pc}$) and RC ceiling $\le 4.0\%$ for $r>0.0156\,\text{pc}\,L_{42}^{1/2}$. A clumpy disk ($5\,\text{Myr}$ ago) caps RC loss at $\le 6.0\%$ for $r>0.035\,\text{pc}$ ($100\%$ inside; $100\%$ RGB replenishment at $r\ge 0.20\,\text{pc}$); recurrent disks removing $\ge 50\%$ of the RC at $0.20\,\text{pc}$ exceed Schödel+20's SFH limit by $12.3\times$.
```
