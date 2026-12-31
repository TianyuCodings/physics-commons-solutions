# Summary of Revisions Addressing Issue #11849 — Revision Round 2 (PC-000092)

This document details every change made in **Revision Round 2** in response to the two numbered reviewer requests on [OpenRSI-Foundation/physics-commons#11849](https://github.com/OpenRSI-Foundation/physics-commons/issues/11849) (`pc-intake:revision-2`, `2026-12-29`), provides exact old-versus-new numbers and diagnostics, documents primary-source citation and runtime-verification updates, and supplies ready-to-paste **Updated GitHub Issue & Repository Fields** fully synchronized with `SOLUTION.md` and `README.md`.

---

## Revision Round 2 — Request 1: Revise or withdraw the claim that the rise of $\sigma_e(a)$ does not require an external planet

> *Reviewer request*: "Please revise or withdraw the claim that the rise of sigma_e(a) does not require an external planet (Result item 2, Derivation Section 2, Section 6): Model B assumes eccentricities already fill the range up to 1 - q_min/a with no mechanism to excite them, and its cold component cuts off where the data do not: 48 of your 318 fitted OSSOS++ objects (i_free < 4 deg) have e_free above 1 - 40.23/a, against about 15 expected with your fitted hot fractions (26 against about 13 if a 0.01 margin is allowed). Settling it needs a model that reproduces the eccentricity distribution (not only its second moment) from a stated excitation process, or a claim limited to a two-parameter description of the five sigma_e values."

### Action Taken — Explicit Withdrawal & Full Unbinned 318-Object Audit
- **Claim withdrawn and strictly scoped**: Across `SOLUTION.md` (`## Result` item 2, `## Which open part`, `## Derivation` Sections 2 & 6, `## Comparison with known results`), `verify.py`, and `README.md`, we **explicitly withdraw** the claim that the outward rise of $\sigma_e(a)$ does not require an external planet, and strictly limit Model B to an **empirical two-parameter description of the five binned $\sigma_e(a)$ moments**. The physical origin of the full cold classical $(a, e_{\rm free}, i_{\rm free})$ eccentricity and inclination distributions is explicitly classified as **open**.
- **Reproduced the reviewer's exact tail diagnostic on all 318 deduplicated OSSOS++ objects ($i_{\rm free} < 4^\circ$) in `verify.py` (Pillar 1E) and `SOLUTION.md` (Derivation Sec. 2.2)**:
  - Above Model B's sharp cold cutoff $e_{\rm free} > 1 - 40.23/a$: **`48 / 318` observed vs `14.88` expected** from the hot Rayleigh tail (upper-tail Poisson **$p = 7.58 \times 10^{-12}$**, exact Poisson–binomial **$p = 5.83 \times 10^{-13}$**; bin-by-bin observed `[8, 11, 12, 12, 5]` vs expected `[3.6, 3.2, 2.9, 2.6, 2.4]`).
  - With a $+0.01$ margin ($e_{\rm free} > 1 - 40.23/a + 0.01$): **`26 / 318` observed vs `13.19` expected** (Poisson **$p = 1.17 \times 10^{-3}$**, exact Poisson–binomial **$p = 8.02 \times 10^{-4}$**).
  - Verified that the excess is neither a Laplace–Lagrange forced-element artifact (**`54 / 318`** have raw osculating $q < 40.23\text{ AU}$) nor purely hot-classical contamination (**`19 / 187`** ultra-cold objects with $i_{\rm free} < 2.0^\circ$ exceed $1 - 40.23/a$, including the spectroscopically confirmed Col-OSSOS ultra-red cold classical `o3e21` at $a = 45.69\text{ AU}, q_{\rm free} = 39.69\text{ AU}, i_{\rm free} = 1.20^\circ, (g-r)_{\rm SDSS} = 0.892 \pm 0.022$).
- **Added Probability-Integral-Transform (PIT) KS & generalized unbinned MLE diagnostics (`verify.py` Pillar 1E, exact per-object continuous-$a$ normalization)**:
  - **Model B exact unbinned NLL & PIT KS**: Exact continuous-$a$ $\text{NLL} = -655.20$; fails PIT KS globally (**$D = 0.0804, p = 0.0310$**, conservative with fitted parameters), fails at $p < 0.05$ in **4 of 5** individual 1-AU bins (`p = [0.0138, 0.0024, 0.0169, 0.0247, 0.5798]`), and fails catastrophically outside the $43.8\text{--}44.4\text{ AU}$ kernel ($N = 213$: **$D = 0.1568, p = 4.88 \times 10^{-5}$**), whereas a radially rising Rayleigh $\sigma_e(a) = 0.0520 + 0.0103(a - 44.5)$ passes cleanly (**$D = 0.0508$**, asymptotic $p = 0.622$, 500-draw Lilliefors parametric-bootstrap **$p_{\rm boot} = 0.392$**). Per-bin 1D Rayleigh KS tests give asymptotic `p = [0.181, 0.9469, 0.0001, 0.5618, 0.7523]` and Lilliefors bootstrap `p_boot = [0.050, 0.888, 0.000, 0.334, 0.590]`.
  - **Generalized unbinned MLE tests prove static truncation/softening cannot settle the physical origin without a stated excitation process**:
    - Pure hot dilution (no $q$ wall, $\sigma_0 = 0.0440, N_{\rm hot} = 9.03$): $\text{NLL} = -665.47$, **$\chi^2_e(\text{OSSOS++}) = 41.27$** (fails the $\sigma_e(a)$ rise).
    - Sharp finite-$\sigma_0$ Rayleigh + hot ($\sigma_0 = 0.0675, q_{\min} = 39.99\text{ AU}, N_{\rm hot} = 12.25$): $\text{NLL} = -700.27$, **$\chi^2_e(\text{OSSOS++}) = 21.59$** (severely degrades $\sigma_e(a)$).
    - Soft-logistic survival wall $P_{\rm surv}(q) = [1 + \exp(-(q - q_0)/\Delta q)]^{-1}$ + Rayleigh($\sigma_0$) + flat $N_{\rm hot}$ profile likelihood across $\sigma_0 \in \{0.05, 0.07, 0.10, 0.15, \infty\}$: NLL improves strictly monotonically toward **$\sigma_0 \to \infty$** (`-699.64 -> -712.70 -> -717.13 -> -718.83 -> -719.89`; $\chi^2_e(\text{OSSOS++}) = 9.00 \to 1.25$; $\chi^2_e(\text{MPC xfer}) = 23.25 \to 3.33$), and even at $\sigma_0 \to \infty$ ($q_0 = 40.44, \Delta q = 0.34, N_{\rm hot} = 5.36$) per-bin PIT KS still fails in **3 of 5** bins (`p = [0.0276, 0.0197, 0.0020, 0.1050, 0.5499]`) while still presupposing an unexplained flat-$(k, h)$ eccentricity reservoir ($\sigma_0 \to \infty$).

### Old vs. New Summary (Request 1)

| Item | Round 1 (`previous/SOLUTION.md`) | Round 2 (Revised `SOLUTION.md` & `verify.py`) |
|---|---|---|
| Physical claim for Model B | Claimed *"the outward rise of $\sigma_e(a)$ does not require an external planet"* (Result item 2, Derivation Sec. 2, Sec. 6) | **Withdrawn.** Strictly limited to an *empirical two-parameter description of the five binned $\sigma_e(a)$ moments*; physical origin of $(a, e_{\rm free}, i_{\rm free})$ excitation explicitly classified as **open**. |
| Unbinned tail check ($e_{\rm free} > 1 - 40.23/a$) | Not evaluated | **`48 / 318` obs vs `14.88` exp** (Poisson $p = 7.58\times 10^{-12}$, exact Pois-Binom $p = 5.83\times 10^{-13}$); **`26 / 318` vs `13.19`** with $+0.01$ margin (Poisson $p = 1.17\times 10^{-3}$, exact Pois-Binom $p = 8.02\times 10^{-4}$); `54/318` osculating $q < 40.23$; `19/187` ultra-cold $i_{\rm free} < 2^\circ$ incl. Col-OSSOS ultra-red `o3e21`. |
| Full-distribution PIT KS test | Not evaluated | Model B ($\text{NLL} = -655.20$) fails globally ($p = 0.0310$, conservative w/ fitted params), in 4/5 bins, and ex-kernel ($N=213, p = 4.88\times 10^{-5}$) vs rising Rayleigh (asymp $p = 0.622$, Lilliefors $p_{\rm boot} = 0.392$). |
| Generalized unbinned MLE (pure dilution, finite-$\sigma_0$, soft-logistic $P_{\rm surv}(q)$) | Not evaluated | Pure dilution $\chi^2_e = 41.27$; finite-$\sigma_0$ sharp $\chi^2_e = 21.59$; soft-logistic drives $\sigma_0 \to \infty$ monotonically (`NLL -699.64 -> -719.89`) and still fails 3/5 bins (`p = 0.0276, 0.0197, 0.0020`). |
| 5-bin moment summary numbers | MPC $\chi^2_e = 1.46$ ($q_{\min}=40.17, f_{\rm hot}=7.7\%$); OSSOS++ $\chi^2_e = 0.20$ ($q_{\min}=40.23, f_{\rm hot}=7.9\%$); transfer $1.92$ | Unchanged numerically, now explicitly labeled as an empirical 5-bin moment summary only. |

---

## Revision Round 2 — Request 2: Synchronize issue title, "Which open part", Claim, Result, and `README.md` with the revised Result

> *Reviewer request*: "Please make the issue title and its 'Which open part' text agree with the revised Result: they still say that transient external-planet truncation is excluded and falsified, while the revised SOLUTION.md and CHANGES.md withdraw that claim and state that a_p = 55 to 60 AU is not excluded under flat dN/da."

### Action Taken — Full Audit & Synchronization
Audited GitHub issue `#11849` (Title, `Which open part`, `Earlier submissions`, `Claim`, `Result`) and `TianyuCodings/physics-commons-solutions/main/PC-000092/README.md`, identifying and removing every stale Round 0 / Round 1 claim:

| Field / File | Stale Text Found in Issue #11849 / Repo `README.md` | Revised Replacement (Synchronized) |
|---|---|---|
| **Issue Title** | `[PC-92] Solution: Stellar-flyby and transient external-planet truncation excluded as origin of the Kuiper cliff; sigma_e <= 0.053 vs observed 0.083; cold-belt` (truncated at 158 chars; falsely claimed transient external-planet truncation excluded) | `[PC-92] Partial result: 5D flyby & Pocket 2 exclusion, q_p=50 AU ceiling refutation, and short-arc-free 50–100 AU bounds` (120 chars) |
| **Issue `Claim`** | `negative result` | `partial result` (exact first line of `## Claim` in `SOLUTION.md`) |
| **Issue `Which open part`** | Stale Round 0 text claiming falsification of both `2609.03575` and `2612.08196` and zero-planet $\chi^2/10 = 1.19$ (also truncated mid-sentence at 1,499 chars) | Replaced verbatim with revised `SOLUTION.md` `## Which open part` (**1,403 chars**, safely under 1,499-char truncation; explicitly states flat-$dN/da$ $a_p = 55\text{--}60\text{ AU}$ is not excluded and zero-planet $\sigma_e(a)$ claim is withdrawn). |
| **Issue `Earlier submissions`** | Stale Round 0 text quoting `0.360` and `1.19` (truncated at 2,506 chars) | Replaced verbatim with revised `SOLUTION.md` `## Comparison with known results` (**2,197 chars**, safely under 2,500-char limit). |
| **Issue `Result`** | Round 1 text claiming Model B shows $\sigma_e(a)$ needs no external planet (also truncated at 3,499 chars) | Replaced verbatim with revised `SOLUTION.md` `## Result` (**3,188 chars**, safely under 3,200 / 3,500-char limit). |
| **Repository `PC-000092/README.md`** | Entire stale Round 0 write-up (`514` classicals, `187` OSSOS ref, `0/336` flybys, `0.360` biased HSC limit, circular $\chi^2/10 = 1.19$, claiming transient external-planet truncation excluded) | Completely rewritten from scratch to match revised `SOLUTION.md` verbatim with zero stale claims or numbers. |

### Additional Primary-Source Citation & Runtime-Verification Improvements
- **Primary-source citation fixes** (verified directly from downloaded arXiv LaTeX sources):
  - `Siraj, Chyba & Tremaine (2026, arXiv:2612.08196)` (`CCKB.tex`): corrected `Eqs. 5–8` $\to$ **`Eqs. 20–23`**, `Table 2` $\to$ **`Table 3`** (for 1-Gyr $\chi^2_e, \chi^2_i$ decomposition), `Fig. 12` $\to$ **`Fig. 6`** (for outer-edge recovery), and Roman section numbers $\to$ Arabic **`Secs. 5.4, 6.3, 6.7, 6.8, 6.9, 7`**.
  - `Petit et al. (2023, arXiv:2309.01530)`: corrected volume `ApJL 947` $\to$ **`ApJL 957, L4`**.
  - `Campbell, Anderson & Kaib (2025, arXiv:2411.09908)`: corrected page range `75–81` $\to$ **`75–80`**.
  - `Bannister et al. (2018, arXiv:1805.11740)`: corrected title formatting to `OSSOS. VII.`
  - `Li & Chiang (2025, arXiv:2508.04776)`: matched arXiv title `In-Situ Formation of the Cold Classical Kuiper Belt` and cited inline in Sec. 6 alongside `Petit+2023 (arXiv:2309.01530)` in Sec. 2.1 for exact 18/18 inline citation bijection (with accurate `Campbell+2025` wide-binary migration nuance).
- **`verify.py` runtime & precision engineering**:
  - Parallelized all 9 unsoftened `DOP853` checks alongside the `2,394`-flyby sweep (adding an exact `bound.all()` fast path in `kepler_drift_sun`, producing bit-identical Pillar 3 results while cutting Pillar 3 runtime from `37.5 s` $\to$ **`12.4 s`**).
  - Vectorized the Wisdom–Holman $N$-body integrator (`(3, N)` layout + 2-step clamped Halley Kepler drift with exact $\sin/\cos$ preserving $s_E^2+c_E^2=1$ to machine precision + fused 6-substep close-encounter handler with exact survival-flag restoration + CPU-affinity-adaptive batching producing bit-identical physics across core counts) with $\Delta t = 80\text{ yr}$ for 60-Myr Pocket 1 (`|\Delta E_p/E_p| = 1.2\times 10^{-7}\text{--}4.7\times 10^{-7}`), $\Delta t = 40\text{ yr}$ for 20-Myr $\Delta t/2$ convergence (`[42,46)`: $87.7\%$ vs $88.3\%$; `[48,70)`: $7.5\%$ vs $9.4\%$; `[78,100)`: $58.1\%$ vs $60.5\%$; $|\Delta E_p/E_p| = 3.4\times 10^{-7}$ vs $8.2\times 10^{-9}$), and $\Delta t = 40\text{ yr}$ for higher-eccentricity Pocket 2 (`|\Delta E_p/E_p| = 1.9\times 10^{-7}\text{--}2.7\times 10^{-6}`), cutting total `verify.py` runtime from `242.1 s` $\to$ **`132.2 s`** (well under the 150 s / 300 s limits, zero warnings under `python3 -I -W error`). Updated Pocket 1 `[78,100)` 60-Myr cold survival (`100.0%, 81.4%, 58.1%, 9.3%` at $a_p = 55, 57.5, 60, 65\text{ AU}$; kernel loss $78\text{--}94\%$; $40\text{--}100\%$ $Q > 50\text{ AU}$ in every snapshot with $\sigma_e(46.5) > 0.0532$) and Pocket 2 Ranks #4–#6 ($\sigma_e(46.5) = 0.030\text{--}0.043$; kernel loss $82\text{--}98\%$) identically across `SOLUTION.md`, `verify.py`, and `README.md`.

---

## Updated GitHub Issue & Repository Fields

The blocks below are exact, ready-to-paste replacements for GitHub issue **#11849** (all strictly below GitHub form truncation limits and verbatim-matched to `SOLUTION.md`):

### Title (120 chars)

```text
[PC-92] Partial result: 5D flyby & Pocket 2 exclusion, q_p=50 AU ceiling refutation, and short-arc-free 50–100 AU bounds
```

### Claim

```text
partial result
```

### Which open part does this address? (1,403 chars)

```markdown
Physics Commons **PC-92** asks what produced the sharp cold classical Kuiper cliff ($47$–$50$ AU): primordial planetesimal truncation (`Li & Chiang 2026`, `2606.14704`), a stellar flyby (`Pfalzner+2026`, `2609.03575`), or a transient external planet (`Siraj+2026`, `2612.08196`).

This contribution narrows PC-92 on four fronts:
1. Excludes standalone 5D single-encounter massless-disk flybys (0/2,394 including $47.5$–$50.5$ AU) and all three top-10 belt-crossing Pocket 2 orbits of `2612.08196` ($q_p=42$ AU, $i_p=20^\circ$).
2. Algebraically refutes `2612.08196`'s hard $q_p=50$ AU ejection ceiling ($\sigma_e\le 0.0532\ll 0.083$), while auditing Model B on all 318 OSSOS++ objects to limit it to an empirical 5-bin moment summary (withdrawing the claim that $\sigma_e(a)$ needs no external planet).
3. Derives short-arc-bias-free OSSOS + uncut HSC bounds ($50$–$100$ AU) and 60-Myr runs ($a_p=55$–$65$ AU), excluding flat-$\Sigma$ rebounds at $a_p=55$–$57.5$ AU while showing flat-$dN/da$ $a_p=55$–$60$ AU is not excluded.
4. Isolates two remaining open parts: (a) multi-year arc surveys (e.g., Rubin/LSST) beyond $78$ AU to test a flat-$dN/da$ rebound from $a_p=55$–$60$ AU; and (b) a stated excitation mechanism reproducing the full cold $(a,e_{\rm free},i_{\rm free})$ distribution (both the $\sigma_e(a)$ rise and $\sigma_i\simeq 1.5^\circ$) without disrupting wide binaries or the 44 AU kernel.
```

### Earlier submissions this builds on (2,197 chars)

```markdown
- **Prior Physics Commons submissions**: Issue **#11849** is the sole PC-92 submission. Relative to Round 1, Round 2 (i) withdraws the claim that $\sigma_e(a)$ needs no external planet, restricting Model B to an empirical 5-bin moment summary after verifying its full-distribution failure on the 318 OSSOS++ objects ($48$ vs $14.88$ above $1-40.23/a$, $26$ vs $13.19$ with $+0.01$ margin, PIT KS $p=0.031$, non-kernel $p=4.9\times 10^{-5}$, soft-wall MLE driving $\sigma_0\to\infty$); and (ii) synchronizes the issue Title, Which open part, Earlier submissions, Claim (`partial result`), Result, and `README.md` with zero stale external-planet falsification claims.
- **Allen, Bernstein & Malhotra (2001, `astro-ph/0011037`)**: Bounded $55$–$65$ AU to $f_{95\%}<0.67$. Multi-year-arc OSSOS alone tightens $[55,70)$ AU by $>10\times$ to $f_{95\%}=0.061$ ($dN/da$) / $0.045$ ($\Sigma$), and bounds $[70,100)$ AU to $0.474$ / $0.276$.
- **Melita+2004** & **Siraj, Chyba & Tremaine (2026, `2612.08196`)**: Melita+2004 ruled out static Planet X; `2612.08196` proposed transient Pocket 1 ($q_p=50$ AU, $a_p=55$–$60$ AU) and Pocket 2 ($q_p=42$ AU, $i_p=20^\circ$). **New**: algebraic refutation of the hard $Q\le 50$ AU ceiling ($\sigma_e\le 0.0532\ll 0.083$; $70.6\%$ $Q>50$ AU in OSSOS++, $4/4$ Col-OSSOS ultra-red); exclusion of Pocket 2 Ranks #4–#6 under $i<4^\circ$ ($82$–$98\%$ kernel loss); and 60-Myr runs ($a_p=55$–$65$ AU) showing $r_{\rm rec}\approx 1.3\,Q_p$, excluding flat-$\Sigma$ rebounds at $a_p=55$–$57.5$ AU while leaving flat-$dN/da$ $a_p=55$–$60$ AU open.
- **Pfalzner+2026 (`2609.03575`)**: Exact `DOP853` overheats $44.5$ AU ($\sigma_e=0.136, \sigma_i=2.22^\circ$; $1.4\%$ cold at $46.5$ AU); our 5D sweep (**0/2,394** viable, incl. $47.5$–$50.5$ AU) excludes standalone single-encounter massless-disk flybys.
- **de la Fuente Marcos+2024 (`2309.03885`)**, **Fraser+2024 (`2407.21142`)**, & **Li & Chiang (2026, `2606.14704`)**: Uncut short-arc HSC + OSSOS excludes a flat-$\Sigma$ $[78,100)$ AU belt ($f_{95\%}=0.459$–$0.571$) while leaving flat-$dN/da$ ($0.886$–$1.101$) open, sharpening the remaining tests between primordial truncation and transient $a_p=55$–$60$ AU sculpting.
```

### Result (3,188 chars)

```markdown
We establish four quantitative constraints on the Kuiper cliff ($47$–$50$ AU) and **withdraw** our prior claim that $\sigma_e(a)$ needs no external planet:

1. **Hard $q_p=50$ AU Ejection Ceiling Refuted (`Siraj+2026`, `2612.08196`)**: Any distribution with $Q\le 50$ AU ($e\le 0.07527$ at $46.5$ AU) satisfies $\sigma_e\le 0.05322$ (Dirac delta; $\le 0.03763$ Rayleigh; $0.03073$ uniform), contradicting observed $\sigma_e(46.5)=0.083\pm 0.004$ (MPC) and $0.0837\pm 0.0071$ (deduplicated OSSOS++, $N=318, i_{\rm free}<4^\circ$). In OSSOS++, $39.0\%$ ($16/41$) of `[45,46)` and $70.6\%$ ($12/17$) of `[46,47)` AU cross $Q>50$ AU ($4/4$ Col-OSSOS observed are ultra-red, $g-r=0.884$–$1.078$); enforcing $Q\le 50$ AU drops $\sigma_e(46.5)$ to $0.039$. Our 60-Myr runs confirm a $q_p=50$ AU planet exceeds $0.0532$ only via $40$–$100\%$ transiently $Q>50$ AU survivors.

2. **Empirical 5-Bin $\sigma_e(a)$ Fit & Full-Distribution Audit (Zero-Planet Claim Withdrawn)**: Model B ($q_{\min}$, `Kavelaars+2021` Malmquist, disjoint $i_{\rm free}\ge 6^\circ$ hot) fits the 5 $\sigma_e$ moments ($\chi^2_e=1.46, q_{\min}=40.17$ AU, $f_{\rm hot}=7.7\%$ MPC; $\chi^2_e=0.20, q_{\min}=40.23$ AU, $f_{\rm hot}=7.9\%$ OSSOS++; transfer $1.92$). Yet it assumes a flat $(k,h)$ pool with no excitation process and fails on the 318 OSSOS++ $(a,e_{\rm free})$ data: **$48/318$** exceed $1-40.23/a$ vs **$14.88$** expected ($p=7.6\times 10^{-12}$, Pois-Binom $5.8\times 10^{-13}$; **$26$ vs $13.19$** with $+0.01$ margin), failing PIT KS overall ($p=0.031$), in 4/5 bins, and ex-kernel ($p=4.9\times 10^{-5}$ vs rising Rayleigh $p_{\rm boot}=0.392$). Finite-$\sigma_0$ Rayleigh gives $\chi^2_e=21.59$; soft-logistic $P_{\rm surv}(q)$ drives $\sigma_0\to\infty$ (3/5 bins fail). Model B is solely a 2-parameter description of the 5 $\sigma_e$ moments; the origin of $\sigma_e(a)$ remains open.

3. **Short-Arc-Bias-Free $50$–$100$ AU Bounds**: With all 4 short-arc ($\le 29$ d) HSC $[78,100)$ AU objects uncut (`Fraser+2024` App. C), `OSS_cold` caps $[55,70)$ AU at $f_{95\%}=0.061$ ($dN/da$) / $0.045$ ($\Sigma$) and $[70,100)$ AU at $0.474$ / $0.276$. At $[78,100)$ AU, flat $dN/da$ gives `HSCunc+OSSc` $0.886$ (`ConsCold` $1.101$; $+1\sigma$ $1.196$)—**not excluded**—while flat $\Sigma$ **is** excluded ($0.459$–$0.571$ nominal; $0.620$–$0.799$ at $+1\sigma$).

4. **5D Flyby & 60-Myr `2612.08196` Audits**: `Pfalzner+2026` (`2609.03575`, `DOP853`) heats $44.5$ AU to $\sigma_e=0.136, \sigma_i=2.22^\circ$ ($1.4\%$ cold at $46.5$ AU); **0/2,394** flybys across all unique $\omega_\star$ and $47.5$–$60$ AU are viable (cold-preserving survival $\ge 75.9\%$ in $52$–$60$, $100\%$ in $47.5$–$50.5$ [$i<10^\circ,q>35$], $\ge 59.3\%$ cold). In 60-Myr Pocket 1 runs ($q_p=50$ AU, $3M_\oplus, i_p=2^\circ$), $r_{\rm rec}\approx 1.3Q_p$ yields $[78,100)$ survival $100.0, 81.4, 58.1, 9.3\%$ at $a_p=55, 57.5, 60, 65$ AU ($78$–$94\%$ kernel loss): flat-$\Sigma$ rebound is excluded for $a_p=55$–$57.5$ AU, while **flat-$dN/da$ $a_p=55$–$60$ AU is not excluded**. Pocket 2 Ranks #4–#6 ($q_p=42$ AU, $i_p=20^\circ$) fail the $\sigma_e$ rise under $i<4^\circ$ ($\sigma_e(46.5)=0.030$–$0.043$; $82$–$98\%$ kernel loss).
```

---

## Continuity Note: Summary of Retained Revision Round 1 Changes

All three revisions from Revision Round 1 (`issuecomment-8171165404`) remain in force:
1. **5D stellar-flyby sweep & 60-Myr `2612.08196` integrations**: Expanded from 336 ($\omega_\star = 0$) to **2,394** flybys covering all 6 unique $\omega_\star$ values (with `DOP853` symmetry proofs) and explicit cliff-zone rings $47.5, 49.0, 50.5\text{ AU}$ (`0/2,394` viable); replaced the single 10-Myr $a_p = 55\text{ AU}$ run with full 60-Myr integrations across $a_p = 55, 57.5, 60, 65\text{ AU}$ plus all three top-10 Pocket 2 orbits (Ranks #4–#6), withdrawing the broad claim that transient Pocket 1 planets are excluded under flat $dN/da$.
2. **Short-arc-bias-free $50\text{--}100\text{ AU}$ bounds**: Removed all inclination cuts on short-arc ($\le 29\text{ d}$) Subaru HSC orbits (`Fraser+2024` App. C), corrected the OSSOS reference count from `187` to **`189`**, and reported all four bias-free modes (`OSS_cold`, `HSCunc+OSSc` $= 0.886$, `ConsCold` $= 1.101$, `BothUnc` $= 0.928$ at $[78, 100)\text{ AU}$ under flat $dN/da$).
3. **Deduplication & removal of circularity**: Deduplicated OSSOS++ `42–50 AU` classicals from `514` to **`510` unique** objects ($N = 318$ with $i_{\rm free} < 4^\circ$), dropped the circular inclination-mixture prediction of $\sigma_i(a)$, calibrated $\sigma_{e,\rm hot}(a)$ exclusively on the strictly disjoint $i_{\rm free} \ge 6^\circ$ sample ($N = 131$), and replaced the 10-bin $\chi^2_\nu = 1.48$ vs $3.02$ comparison with an apples-to-apples 5-bin $\sigma_e(a)$ audit (now further restricted in Round 2 to an empirical 5-bin moment summary).
