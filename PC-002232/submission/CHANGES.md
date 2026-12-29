# Changes Made in Response to Reviewers' Requests on Issue #11694 (PC-002232)

All three reviewer requests from issue #11694 have been addressed in full in `SOLUTION.md` and `verify.py`. Below is a point-by-point summary of the changes, old vs. new values, and exact code/section references.

---

## Request 1: Conditional Kohler Variational Bound, Inter-Band Lifetime Sensitivity, and $T$-Independent $\tau_i$

**Reviewer request:** State the no-go result as conditional on the impurity lifetimes tested (or constrain them independently), noting that rerunning `eval_kohler` (Model A, 40 K, $N=36$, $\max(\mathcal{R}_{\max}, \mathcal{R}_0)$) with band lifetime ratios $1:x:x$ gives violations in 21, 18, 11, 1, and 0 of 35 crystals (8, 8, 7, 0, and 0 of 8 single-band crystals) for $x = 1, 3, 10, 30, 100$; revise the title and unqualified statements that no momentum-conserving mechanism can give the data and that momentum transfer to the lattice is mathematically required; and state that the comparison assumes $T$-independent impurity lifetimes.

**What changed:**
- **Withdrawn unqualified claims & recommended revised title:**
  - Removed all unqualified statements that *"no momentum-conserving $e$–$e$ mechanism can produce the observed $\rho(T)/\rho_0$"* or that *"Direct momentum transfer to the lattice is therefore mathematically required"* (`SOLUTION.md` `## Result` item 1, `## Which open part`, `## Derivation` Sec. 1.1–1.2, `## Comparison with known results`).
  - Recommended revised issue title (removing the unconditional claim): `[PC-2232] Partial result: Conditional Kohler variational bounds, full-quantum 2TO/1-TO phonon audits, and extended-Drude lattice-reactance bias in dilute SrTiO3`.
- **Explicit conditions stated throughout:**
  - Explicitly stated in `## Result` item 1, `## Which open part`, and `## Derivation` Sec. 1.1 that the comparison of $\mathcal{R}_{\max}(n,T)$ and $\mathcal{R}_0(n,T)$ with $\rho_{\mathrm{exp}}(T)/\rho_{2\mathrm{K}}$ assumes **(i) temperature-independent impurity lifetimes** $\tau_{i,\alpha}(\mathbf{k},T) = \tau_{i,\alpha}(\mathbf{k})$, and **(ii) the tested impurity-lifetime structures** (constant $\tau_i$, unscreened Brooks–Herring $\tau_i \propto \varepsilon^{3/2}$, or bounded inter-band lifetime contrast $x = \tau_{2,3}/\tau_1 < x_{\mathrm{crit}}$ without large intra-band $\mathbf{k}$-anisotropy).
- **Reproduced and expanded $1:x:x$ sensitivity sweep in `verify.py` (`run_pillar1`, Section 1d) and `SOLUTION.md` (`## Result` item 1, `## Derivation` Sec. 1.2, `## Verification`):**
  - Reproduced the reviewer's exact violation counts on Model A at $T = 40\text{ K}$ for $x = 1, 3, 10, 30, 100$ on both the coarser $N=36$ mesh and the converged $N=48$ mesh: **21, 18, 11, 1, and 0 of 35** crystals (**8, 8, 7, 0, and 0 of 8** $T=0$ single-band crystals; peak violation ratios $10.58\times, 6.79\times, 2.97\times, 1.14\times, 0.36\times$), with exact vanishing thresholds $x_{\mathrm{crit}} = 34.43$ (all 35; NbSTO $1.60\times 10^{18}\text{ cm}^{-3}$) and $x_{\mathrm{crit}} = 16.03$ (8 $T=0$ single-band crystals).
  - Extended the same sweep to Model B ($N=48$): **21, 19, 13, 1, and 0 of 35** (**8, 8, 8, 0, and 0 of 8**; peak $11.04\times, 7.77\times, 3.77\times, 1.52\times, 0.49\times$), vanishing above $x_{\mathrm{crit}} = 47.52$ (all 35) and $x_{\mathrm{crit}} = 23.10$ (8 single-band).
  - Added $x < 1$ points ($x = 0.30, 0.10, 0.03$, giving 23, 21, 19 of 35 in Model A and 24, 22, 21 of 35 in Model B, all with 8/8 single-band violations).
  - Diagnosed the physical mechanism by which $x \gg 1$ relaxes even the $T=0$ single-band bounds at $40\text{ K}$: thermal occupation of band 2 ($\Delta E_2 = 2.021\text{ meV} = 23.5\text{ K}$ in Model A; $4.502\text{ meV} = 52.2\text{ K}$ in Model B), giving $n_2/n = 17.4\%$ (Model A) and $10.9\%$ (Model B) at $n = 4.10\times 10^{17}\text{ cm}^{-3}, T = 40\text{ K}$.
  - Added a concise discussion of physical expectations for $x$ (point-defect $s$-wave scattering gives $x \approx 1$; Brooks–Herring ionized-impurity scattering gives $x < 1$ because band 2 has lower kinetic energy at fixed $\varepsilon$; quantum-oscillation masses in `1508.07812` Table S2 and linear Hall data do not suggest $30\times$–$100\times$ contrast), while keeping the variational theorem strictly conditional because $\tau_2/\tau_1$ at $40\text{ K}$ is not directly measured.

---

## Request 2: Correct Optics Summary to Match `verify.py` Output and Revise the $p < 1$ Anomaly Claim

**Reviewer request:** Correct the optics summary to match `verify_output.txt` (`61%–198%`, not `61%–100%`, with overshoots; $p_{\mathrm{el}}$ not restored to $\ge 1$ in all listed cases, e.g. `0.920` for `NdSTO25`, `0.997` and `0.857` for `bLaSTO73`, and `0.45–0.56` for `LaSTO72`) and revise the claim that the $p < 1$ anomaly is resolved.

**What changed:**
- **Withdrawn overclaim:** Replaced *"Exact algebraic resolution of the $p = 0.39\text{–}0.72 < 1$ optical Gurzhi anomaly"* and *"removing the apparent contradiction with $p_{\mathrm{el}} \ge 1$"* with an accurate statement that unsubtracted paraelectric lattice reactance introduces an $\mathcal{O}(1)$ positive $\omega^2$ bias, **does not uniformly resolve the $p < 1$ anomaly across samples and parameter sets**, and requires direct subtraction of sample-specific $\sigma_{\mathrm{lat}}(\omega,T)$ from raw TDTS spectra (`SOLUTION.md` `## Result` item 4, `## Which open part`, `## Derivation` Sec. 4.2, `## Comparison with known results`).
- **Corrected every number in `SOLUTION.md` to match `verify.py` (`run_pillar4`) verbatim:**
  - **Old:** `$61\%\text{–}100\%$ of $b_{\mathrm{exp}}$` in `bLaSTO18`, `NdSTO25`, `LaSTO27`; *"lifting intrinsic $p_{\mathrm{el}}$ back above the Maslov–Chubukov lower bound $p_{\mathrm{el}} \ge 1$ in `NdSTO25`, `LaSTO27`, `bLaSTO73`, and (at $\omega_{\mathrm{buf}}=10.5\text{ meV}$) `bLaSTO18`."*
  - **New:** **`60.7%–197.9%` (`61%–198%`)** of $b_{\mathrm{exp}}$ in `bLaSTO18`, `NdSTO25`, `LaSTO27`, explicitly reporting all **4/9 overshoots** (`LaSTO27`: 161.6%, 106.5%, 197.9% — noting that its $9.0\text{ meV}$ upper fit window approaches $\omega_{\mathrm{TO1}} = 11.2\text{–}13.2\text{ meV}$ while its $\omega\to 0$ limit $b_{\mathrm{lat},0}/b_{\mathrm{exp}} = 53\%\text{–}72\%$ — and `NdSTO25` in set 3: 108.4%), **`24.9%–58.4%` (`25%–58%`)** in `LaSTO72` and `bLaSTO73`, and the complete 15-case breakdown: **8 cases stay at $p_{\mathrm{el}} < 1$** (`bLaSTO18`: `0.870`, `0.734`; `NdSTO25`: `0.920`; `bLaSTO73`: `0.997`, `0.857`; `LaSTO72`: `0.450`, `0.528`, `0.563`), only **3 cases yield finite $p_{\mathrm{el}} \ge 1$** (`NdSTO25`: `1.724`; `bLaSTO18`: `1.212`; `bLaSTO73`: `1.116`), and **4 cases overshoot $b_{\mathrm{exp}}$**.
- **Improved `verify.py` (`run_pillar4`):** Replaced the misleading `" >=2.0"` printout when `b_fit >= b_exp` with `" oversh"`, added an explicit summary printout and automated assertions checking the `60.7%–197.9%` range and the `8 / 3 / 4` breakdown.

---

## Request 3: Fix Equation Citations to Covey & Maslov (`arXiv:2604.19037`) and Recheck All Three Alleged Errors Against the Actual Equations

**Reviewer request:** Fix the nonexistent equation numbers `(1339)`, `(1474)`, `(1560)`, `(1576)` (equation numbering in `arXiv:2604.19037` ends at `(200)`, and $4\beta/\pi^4$ is in Eq. `(13)`), point to the actual equations, and recheck each of the three alleged errors from first principles before asserting the published result is wrong.

**What changed:**
- **Downloaded and inspected both `2604.19037.pdf` (pp. 1–43) and LaTeX sources (`main.tex`, `supplementary.tex`):** Confirmed Main Text equations run **(1)–(19)** (with $4\beta/\pi^4$ in **MT Eq. (13)**) and Supplemental Material equations run **(1)–(200)** (with $4\beta/\pi^4$ in **SM Eq. (151)**). Replaced all bogus `.tex` line-number citations (`139, 1110, 1339, 1474, 1475, 1560, 1576`) everywhere in `SOLUTION.md` and `verify.py` with the actual printed equation numbers (`SM Eqs. 3, 4, 105–107, 124–126, 129–132, 137–142, 147, 150–151` and `MT Eqs. 5–14`).
- **First-principles recheck of all three alleged errors revealed a crucial correction to alleged error (a) while confirming the exact net factor of 6 (`SOLUTION.md` `## Result` item 2, `## Derivation` Sec. 2.3; `verify.py` `run_pillar2`):**
  1. **Recheck of alleged error (a) (spin double-counting):** Spin double-counting in **SM Eq. (130)** $\to$ **SM Eqs. (131)–(132)** [= **MT Eq. (5)**] $\to$ **SM Eq. (139)** ($\times 2$, via SM Eq. 3) IS present, **but is exactly cancelled** by a dropped factor of 2 going from **SM Eq. (139)** to **SM Eq. (140)** [= **MT Eq. (7)**] via **SM Eq. (4)** [= **MT Eq. (6)**] ($\frac{2}{\pi^2}\cdot\frac{4}{(2\pi)^5} = \frac{1}{4\pi^7}$ written as $\frac{1}{8\pi^7}$, $\times\frac{1}{2}$), leaving **SM Eq. (140)** / **MT Eq. (7)** with the exact overall prefactor $\frac{E_F m^2}{8\pi^7 n}$. The **actual surviving $\times 2$ error** occurs between **SM Eq. (140)** and **SM Eq. (142)**, where Covey & Maslov substitute $n = E_F m k_F/(3\pi^2)$ (missing the factor of $2$ in $n = k_F^3/(3\pi^2) = 2 E_F m k_F/(3\pi^2)$), doubling the prefactor from $\frac{3}{2\pi^4}$ to $\frac{3}{\pi^4}$. As an independent verification added to `verify.py`, the identical $n = E_F m k_F/(3\pi^2)$ error after **SM Eq. (17)** doubles their single-phonon DA rate in **SM Eqs. (19), (21), (24)** and **MT Eq. (14)** ($\frac{3}{4\pi^3}$) relative to **SM Eq. (16)** and Allen (1987) ($\frac{3}{8\pi^3}$).
  2. **Recheck of alleged error (b) (confirmed):** Replacing $1+(\hat{\mathbf{q}}_1\cdot\hat{\mathbf{q}}_2)^2$ (**SM Eq. 129** / **MT Eq. 10**) with $1 + t_{\mathbf{x},\mathbf{y}}^2$ in **SM Eq. (142)** replaces $\int_{-1}^1 2\,dt = 4$ by $\int_{-1}^1(1+t^2)\,dt = \frac{8}{3}$ in **SM Eq. (150)** ($\times\frac{2}{3}$).
  3. **Recheck of alleged error (c) (confirmed):** Going from **SM Eq. (142)** to **SM Eq. (150)** drops the factor $2^3 = 8$ in $(y + |\mathbf{x}-\mathbf{y}|)^3 \to (2y)^3 = 8 y^3$, reducing $\frac{32\beta}{\pi^4 z^2}$ to $\frac{4\beta}{\pi^4 z^2}$ ($\times\frac{1}{8}$).
  4. **Net factor verified:** $2 \times \frac{1}{2} \times 2 \times \frac{2}{3} \times \frac{1}{8} = \frac{1}{6}$ exact (so the exact equipartition rate $\frac{24\beta}{\pi^4} = \frac{6}{\pi^2}-\frac{3}{8} \approx 0.232927$ is $6\times$ larger than **MT Eq. (13)** / **SM Eq. (151)**'s $\frac{4\beta}{\pi^4} \approx 0.038821$).
  5. **Bonus BG-limit verification:** Also identified a sign error in the $\Omega_-$ Bose derivative from **SM Eq. (138)** to **SM Eq. (139)** (propagating to **SM Eqs. 140, 142, 173** and **MT Eq. 7**). Integrating **SM Eq. (142)** as written in the BG limit reproduces Covey & Maslov's $\alpha = J_+ - J_- = 79.06 \approx 79.1$ ($3\alpha/\pi^4 = 2.435$) in **MT Eq. (12)** / **SM Eq. (147)**, whereas the corrected integral gives $2.957\text{–}2.959$, matching Zyuzin (`arXiv:2611.11225`, $19.5/(2\pi^2/3) = 2.964$).

---

## Additional Citation and Metadata Fixes Caught During Full-Source Audit

While opening and verifying all 21 cited arXiv sources locally:
- Removed an unverified journal reference for `arXiv:2604.19037` (arXiv metadata lists no journal publication; cited as preprint).
- Corrected author initials for `arXiv:2605.21774` (`L. Kiliptari` $\to$ `T. Kiliptari`, adding verified `Phys. Rev. B 114, L291103 (2026)`) and `arXiv:2611.11225` (`V. A. Zyuzin` $\to$ `A. A. Zyuzin`).
- Corrected the journal article number for `arXiv:2210.05753` (`013177` $\to$ `023177`, `Phys. Rev. Research 5, 023177 (2023)`).
- Replaced a nonexistent `1903.08394 Table I` citation for $\alpha_{\mathrm{LO}}$ with `1903.08394` Appendix (and added a direct Toyozawa–Fröhlich benchmark in `verify.py`).
- Replaced all remaining `.tex` line-number citations (`2106.11295` line 337, `2402.18767` lines 70/86/93, `2501.15771` SM line 137) with actual paper equations, figures, and sections.
