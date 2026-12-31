# Changes Addressing Reviewer Request on Issue #11962 (PC-006475, Revision Round 2)

This revision addresses the Revision Round 2 reviewer request on GitHub Issue `#11962` (`needs-changes`), audits every live field of Issue `#11962` alongside `SOLUTION.md` and `verify.py`, fixes every stale or truncated issue field inherited from Round 0/1, and re-verifies all numerical results end-to-end with `verify.py`.

---

## Revision Round 2 Reviewer Request (Point 1)

> **Reviewer request:** *"Please change the issue title, which still says that compact 1e5-1e7 solar-mass subhalos are not required at 95% credibility, while the mass-by-mass table in your revised Result (Model II, M1) gives 95% lower limits on c_-2 of 137-185 one-sided (93-105 two-sided) at 10^5 solar masses, above your evolved-CDM value of 73.2, and 69-99 one-sided at 10^6, above 62.5. A title limiting the 95% consistency to the mass-independent Model I and noting the remaining Model II excess would settle it."*

### Changes Made
1. **Replaced the stale blanket title** with an accurate, concise title that explicitly limits 95% consistency with Evolved CDM to the **mass-independent Model I** and explicitly notes the **residual Model II excess at `1e5-1e6 Msun`**:
   - **Old Issue `#11962` Title:** `[PC-6475] Solution: GD-1 velocity dispersion with evolved CDM subhalos does not require compact 1e5-1e7 Msun subhalos at 95% credibility`
   - **New Title (added as Line 1 of `SOLUTION.md` and ready to apply to Issue `#11962`):**
     `[PC-6475] Solution: Evolved CDM is 95% consistent with GD-1 velocity dispersion in mass-independent Model I, with residual Model II excess at 1e5-1e6 Msun`
2. **Confirmed 100% consistency across every section of `SOLUTION.md`, `verify.py`, and all GitHub issue fields:**
   - **Mass-independent Model I (`M1` Evolved CDM, 3.5–8 Gyr track-projected adjoint):** Marginalized 95% upper bound $r_{50}/r_{50,\rm EvoCDM} < 1.44$ (`D1`), $< 1.08$ (`D3`), $< 1.13$ (`D3b`), $< 1.12$ (`D4`) ($\mathrm{BF}_1 = 1.53\text{--}3.54$) — **95% consistent with Evolved CDM**.
   - **Monotonic broken power-law Model II (`M1` Evolved CDM, 3.5–8 Gyr track-projected adjoint):** Retains a **residual 95% excess above Evolved CDM** at $10^5\,M_\odot$ (`137–185` 1-sided $q_{5\%}$ and `93–105` 2-sided $q_{2.5\%}$ vs. EvoCDM `73.2`, prior-only `85`/`64`) and at $10^6\,M_\odot$ (`69–99` 1-sided $q_{5\%}$ vs. EvoCDM `62.5`, prior-only `39`; 2-sided $q_{2.5\%}$ `50–64` straddles `62.5`), while becoming consistent at $10^7\,M_\odot$ (`36–54` 1-sided and `26–35` 2-sided vs. EvoCDM `53.4`).
   - **Unconstrained Model II-Free & 10–12 Gyr 6D NL context retained:** Zero low-mass compactness preference in `M2-Free` ($\mathrm{BF} = [0.89\text{--}0.99,\; 0.93\text{--}0.99]$ at $10^5\text{--}10^7\,M_\odot$) and no significant compactness preference in 10–12 Gyr direct 6D NL orbits ($\mathrm{BF}(0.30/1.00) = 0.94\text{--}1.99$).
3. **Added explicit two-sided $q_{2.5\%}$ residual-excess assertion in `verify.py` (Module 6):** Alongside the existing one-sided $q_{5\%}$ assertions at $10^5$ and $10^6\,M_\odot$ and Model I 95% consistency assertion, `verify.py` now also explicitly asserts `res_m1[dn]['c2_2s_95'][0] > c2_ch26[0]` and `> pr_ch26_2s[2][0]` (`93–105 > 73.2, 64`) across `D1, D3, D3b, D4` with zero change to RNG state or computed values.

---

## Full Audit of Live GitHub Issue #11962 vs. `SOLUTION.md`

Auditing the live JSON/Markdown of Issue `#11962` revealed that Revision Round 1 updated `### Result` and `### Materials` only, leaving several other fields stale from Round 0 or truncated mid-sentence/mid-table by field length limits:

| Live Issue `#11962` Field | Issue Found During Round 2 Audit | Fix Applied |
| :--- | :--- | :--- |
| **Title** | Still carried Round 0 blanket claim (*"does not require compact 1e5-1e7 Msun subhalos at 95% credibility"*), contradicting Model II `M1` table (`137–185` / `93–105` at $10^5$; `69–99` at $10^6$). | Added revised title on Line 1 of `SOLUTION.md` and provided exact replacement below limiting 95% consistency to mass-independent Model I and noting residual Model II excess at `1e5-1e6 Msun`. |
| **`### Which open part does this address?`** | Truncated mid-sentence at 1,499 chars (`...from homogeneous DESI DR2. Here`) and still carried Round 0 wording (`(if any)`, missing 95% `[115, 57, 27]`, Moliné+17 `[50, 43, 37]`, and `#11962` revision context). | Tightened `## Which open part` in `SOLUTION.md` to **1,333 chars** (under 1,500) and provided complete replacement below. |
| **`### Earlier submissions this builds on`** | Still carried **pre-Round-1 text** that contradicted Round 1 Point 2 (*"We reproduce their static VLII preference ... Model II 68% LL [589, 288, 123]"*), quoted stale `1.30–2.34×` instead of `1.30–3.89×`, cited Chandra+26 `Sec. 3.2` instead of `Sec. IV.2`, and truncated mid-sentence at 2,524 chars (`...Table 7 catalog (23599156), we`). | Provided clean, accurate, untruncated replacement below (**2,135 chars**, under 2,500) aligned with Round 1 & 2 (`M0` strictly approximate static baseline; `1.30–3.89×`; `Sec. IV.2`; explicit Model II residual at $10^5\text{--}10^6\,M_\odot$). |
| **`### Result`** | Truncated at **exactly 3,500 chars** right after the header separator of the mass-by-mass table (`\| :--- \| :---: \| :---: \| :---: \| :---: \| :-`), hiding all three data rows (`10^5`, `10^6`, `10^7`) on the GitHub issue page! | Tightened opening bullets and table headers in `SOLUTION.md` (`## Result`) with zero numbers dropped so the **complete 3-row mass-by-mass table finishes at 3,450 chars (< 3,500)**, AND provided an exact untruncated `### Result` replacement below (**3,450 chars**). |
| **`### Claim`** | `improvement of the published record` — accurate and consistent. | Confirmed consistent; refined `SOLUTION.md` `## Claim` to reference `prior Physics Commons submission #10566 (plus earlier revision rounds of #11962)`. |
| **`### Sources used`** | Truncated mid-word at `12. **Earlier Physics Co`, mistitled Phillips et al. (`2603.06790`) as *The Binary Properties...* instead of *The Binary Populations...*, and diverged from `SOLUTION.md`'s 9 verified citations. | Fixed Phillips et al. (`2603.06790`) title to exact arXiv title (*The Binary Populations of Stellar Streams are Set by Cluster Dynamics*), added verified ApJ volume/DOIs (`2510.02247`, `2603.06790`, `0705.0682`, `1603.04057`), kept total length **2,508 chars** (< 3,000), and clarified Nibauer+26 Model I citation in `SOLUTION.md` (`0.3^{+0.3}_{-0.1}` at $f_{\rm sub}\approx 7.5\%$ in Sec. IV.2; `0.3^{+0.3}_{-0.2}`, $<1$ at $f_{\rm sub}=10\%$ in Sec. VI). |

---

## Proposed GitHub Issue Field Updates (for Issue #11962)

Below are the exact, verified, untruncated replacement strings ready to apply to GitHub Issue `#11962`.

### Proposed Issue Title (154 chars)
```text
[PC-6475] Solution: Evolved CDM is 95% consistent with GD-1 velocity dispersion in mass-independent Model I, with residual Model II excess at 1e5-1e6 Msun
```

### Proposed `### Which open part does this address?` (1,333 chars)
```markdown
Physics Commons problem **PC-6475** (`PC-006475`) asks two coupled open questions from Nibauer et al. (2025/2026, `arXiv:2510.02247`, Sec. VI):
1. *Does fitting GD-1's spatially varying thin-stream velocity dispersion still require unusually compact low-mass perturbers ($c_{-2} > 422, 190, 90$ at 68% and $115, 57, 27$ at 95% for $M_{200} = 10^5, 10^6, 10^7\,M_\odot$, vs. Moliné et al. 2017 CDM $50, 43, 37$) once cosmological CDM assembly/tidal evolution, stream-history uncertainty, and rare strong encounters are included?*
2. *What is the quantified residual discrepancy against the evolved CDM population at each mass probed?*

Prior works left clear gaps: Carlberg et al. (`2606.15863`) modeled GD-1's global 13 Gyr width/power spectrum without fitting the 3-bin thin-stream dispersion or $c_{-2}(M_{200})$; Chandra et al. (`2610.00456`, Sec. IV.2) derived stripped CDM compactness ($r_{50} = 0.4(M/10^7)^{0.4}\,\mathrm{kpc}$) qualitatively without a dynamical/Bayesian refit; `#10566` failed its static control and mixed Model I with Model II limits; and earlier drafts of `#11962` left a stale blanket title, uncalibrated static Model II control, and unvalidated Module 6 adjoint projection. This submission closes all of these gaps and quantifies the exact mass-by-mass Model II residual alongside Model I 95% consistency.
```

### Proposed `### Earlier submissions this builds on` (2,135 chars)
```markdown
Earlier issues: #10566.

- **Versus `#10566` (`[PC-6475]`):** We diagnose and fix `#10566`'s failed static baseline ($\mathrm{BF}_1 = 1.22$, Model II stuck at prior $[384, 121, 40]$ under off-track progenitor $\phi_1=+20^\circ$ + smooth split-normal tail), compare Model I vs. Model II strictly like-for-like (rather than rescaling Model I onto Model II), replace broken 10–12 Gyr linear superposition with direct 6D nonlinear orbits, and replace over-subtracted multi-survey $\sigma_{\rm bin}=2.6\,\mathrm{km\,s^{-1}}$ on DESI DR2 with calibrated single-survey $\sigma_{\rm bin}\in[0.5, 1.0]\,\mathrm{km\,s^{-1}}$.
- **Versus Nibauer et al. (2025/2026, `2510.02247`):** Our approximate static VLII baseline `M0` (not claimed as a validated exact Model II reproduction; restricted to within-framework relative shifts) recovers their Model I preference ($0.23^{+0.33}_{-0.11}$, marginalized 95% UB $<0.95$, $\mathrm{BF}_1=4.45$) and Fig. 12 shape-parameter marginals, while exposing (i) `StreamSculptor` Cartesian chord-jumping ($1.30\text{--}3.89\times$) and shrinking-cylinder $1/A_r$ bias, (ii) $<3\%$ analytic ($<9.3\%$ 6D NL) sensitivity below $10^7\,M_\odot$ (`M2-Free BF` $\le 1.04$), and (iii) Model I 95% consistency (`<1.08–1.44`) and 10–12 Gyr 6D NL $\mathrm{BF}=0.94\text{--}1.99$ under Evolved CDM alongside the remaining Model II monotonic-extrapolation excess at $10^5\text{--}10^6\,M_\odot$.
- **Versus Chandra et al. (`2610.00456`, Sec. IV.2) & Carlberg et al. (`2606.15863`):** We derive the exact closed-form TNFW($\tau=0.6$) impulse correction ($0.809\times$ equal-$r_{50}$ Hernquist; $1.620\times$ VLII), execute full 3-bin Bayesian and 10–12 Gyr direct 6D NL refits, and show strictly thin-core ($|\delta\phi_2|<0.75^\circ$) dispersion saturates at $q_{95}=2.10\,\mathrm{km\,s^{-1}}$.
- **Versus Jarvis et al. (`2604.20958`, Zenodo `23599156`) & Phillips et al. (`2603.06790`):** We perform 100% velocity-blind 3D Gaia astrometric separation proving $18.9\%$ projected cocoon contamination inside Bin 1's thin sky cut and bracket single-survey binary jitter at $\sigma_{\rm bin}\in[0.5, 1.0]\,\mathrm{km\,s^{-1}}$.
```

### Proposed `### Result` (3,450 chars — complete mass-by-mass table guaranteed untruncated under 3,500 chars)
```markdown
**The answer depends explicitly on the mass-concentration parameterization and dynamical timescale.** Including cosmological CDM subhalo assembly/tidal evolution, stream-history uncertainty (3.5–12 Gyr, static and growing Milky Way), rare strong encounters, and velocity-blind thin-stream/cocoon separation—using **track-projected symplectic adjoint linear superposition** (`Module 6`, validated against 6D nonlinear orbits on identical encounters in `Module 3D`) for 3.5–8 Gyr posteriors and **direct 6D nonlinear orbits** (`Modules 4–5`, zero linearization) for mass-decade ablations, 8–12 Gyr growing hosts, and rare encounters—splits cleanly by model and mass:

- **Where 95% consistency with Evolved CDM holds:**
  1. **Mass-independent Model I (3.5–8 Gyr, track-projected adjoint, `M1`):** Across all clean datasets—Nibauer et al. (2026) Fig. 10 (`D1`) and velocity-blind Gaia-cleaned DESI DR2 (`D3`, `D3b`, `D4`)—the marginalized 95% upper bound is $r_{50}/r_{50,\rm EvoCDM} < 1.44$ (`D1`), $< 1.08$ (`D3`), $< 1.13$ (`D3b`), $< 1.12$ (`D4`) ($\mathrm{BF}_1 = 1.53\text{--}3.54$), consistent with Evolved CDM ($A_{r,\rm evo}=1$) at 95% credibility.
  2. **Unconstrained Model II-Free below $10^7\,M_\odot$ (3.5–8 Gyr, track-projected adjoint):** Independent per-decade scales show zero compactness preference below $10^7\,M_\odot$: $\mathrm{BF} = [0.96, 0.96]$ (`D1`), $[0.89, 0.98]$ (`D3`), $[0.90, 0.99]$ (`D3b`), $[0.99, 0.93]$ (`D4`) in $[10^5\text{--}10^6, 10^6\text{--}10^7]\,M_\odot$, matching 2D impulse ($[0.29\%, 2.56\%]$) and direct 6D NL variance fractions ($[2.20\%, 7.15\%]$ CDM; $[0.54\%, 4.00\%]$ at $A_r=0.1$).
  3. **Old-stream 10–12 Gyr Growing-MW Evolved CDM (direct 6D NL, `Module 5`):** $\mathrm{BF}(0.30/1.00) = 1.15$ (`D1`), $1.24$ (`D3`), $0.94$ (`D3b`), $1.99$ (`D4`) ($\mathrm{BF}(0.15/1.00) = 0.83\text{--}1.97$).

- **Where a residual discrepancy persists — monotonic broken power-law Model II (`M1` Evolved CDM, 3.5–8 Gyr track-projected adjoint):**
  Against Chandra et al. (2026) Evolved-CDM concentrations $c_{-2,\rm EvoCDM} = [73.2, 62.5, 53.4]$ ($\pm 1\sigma$: $[49.1\text{--}109.2,\; 41.9\text{--}93.3,\; 35.8\text{--}79.7]$), Nibauer et al.'s monotonic **Model II** ($\alpha_1 \ge \alpha_2 \in [0,1]$) **retains a 95% excess above Evolved CDM at $10^5\,M_\odot$ and $10^6\,M_\odot$**, while becoming consistent at $10^7\,M_\odot$:

| $M_{200}$ | EvoCDM $c_{-2}$ ($\pm 1\sigma$) | Prior 95% (1s/2s) | `M1` 1s 95% LL ($q_{5\%}$, `D1,D3,D3b,D4`) [Ratio] | `M1` 2s 95% LL ($q_{2.5\%}$, `D1,D3,D3b,D4`) [Ratio] | Sensitivity (`M2-Free BF` / 6D NL) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **$10^5\,M_\odot$** | **$73.2$** ($49.1\text{--}109.2$) | $85$ / $64$ | **$137\text{--}185$** ($137,185,164,167$) [**$1.88\text{--}2.53\times$**] | **$93\text{--}105$** ($93,105,98,100$) [**$1.27\text{--}1.44\times$**] | None ($0.89\text{--}0.99$; $0.54\text{--}2.20\%$) |
| **$10^6\,M_\odot$** | **$62.5$** ($41.9\text{--}93.3$) | $39$ / $31$ | **$69\text{--}99$** ($69,99,86,77$) [**$1.10\text{--}1.59\times$**] | **$50\text{--}64$** ($50,64,61,58$) [**$0.80\text{--}1.02\times$**] | None ($0.93\text{--}0.99$; $4.00\text{--}7.15\%$) |
| **$10^7\,M_\odot$** | **$53.4$** ($35.8\text{--}79.7$) | $26$ / $26$ | **$36\text{--}54$** ($36,54,49,47$) [**$0.68\text{--}1.00\times$**, ok] | **$26\text{--}35$** ($26,35,31,28$) [**$0.49\text{--}0.65\times$**, ok] | Mod. ($1.44\text{--}1.68$; $25.0\text{--}29.4\%$) |
```
*(Full `## Result` including the origin of the Model II low-mass residual, TNFW($\tau=0.6$) profile-shape theorem, 900-run Module 3D same-encounter validation, and `M0` approximate static baseline audit is in `submission/SOLUTION.md`.)*

### Proposed `### Claim` (unchanged)
```text
improvement of the published record
```

### Proposed `### Sources used` (2,508 chars)
```markdown
1. **Nibauer, J., Bonaca, A., Price-Whelan, A. M., Spergel, D. N., & Greene, J. E. (2025/2026)**, *Measurement of Substructure from the Kinematics of the GD-1 Stellar Stream*, ApJ 1004, 62 — arXiv: `2510.02247`, DOI: `10.3847/1538-4357/ae6776`, URL: https://arxiv.org/abs/2510.02247
2. **Nibauer, J., Bonaca, A., Spergel, D. N., Price-Whelan, A. M., Greene, J. E., Starkman, N., & Johnston, K. V. (2024/2025)**, *`StreamSculptor`: Hamiltonian Perturbation Theory for Stellar Streams in Flexible Potentials with Differentiable Simulations*, ApJ 983, 68 — arXiv: `2410.21174`, URL: https://arxiv.org/abs/2410.21174 ; software Zenodo DOI: `10.5281/zenodo.19355442`, URL: https://doi.org/10.5281/zenodo.19355442
3. **Carlberg, R. G., Li, T. S., Jarvis, E., Mohammed, N., Najita, J., et al. (2026)**, *Joint Modeling of GD-1 and C-19 as Old Streams* — arXiv: `2606.15863`, URL: https://arxiv.org/abs/2606.15863
4. **Chandra, V., Conroy, C., Wechsler, R., Bonaca, A., Benson, A., et al. (2026)**, *Which Milky Way Streams Make the Best Dark Matter Detectors?* — arXiv: `2610.00456`, URL: https://arxiv.org/abs/2610.00456
5. **Jarvis, E., Li, T. S., Koposov, S. E., Carlberg, R. G., Valluri, M., et al. / DESI Collaboration (2026)**, *Characterizing the GD-1 Stream with DESI DR2 Data: Thin Stream and Hot Cocoon* — arXiv: `2604.20958`, URL: https://arxiv.org/abs/2604.20958 ; catalog Zenodo DOI: `10.5281/zenodo.23599156`, URL: https://doi.org/10.5281/zenodo.23599156
6. **Phillips, A., Conroy, C., Nibauer, J., Wang, L., Chandra, V., Bonaca, A., Strader, J., & MacLeod, M. (2026)**, *The Binary Populations of Stellar Streams are Set by Cluster Dynamics*, ApJ 1003, 188 — arXiv: `2603.06790`, DOI: `10.3847/1538-4357/ae680b`, URL: https://arxiv.org/abs/2603.06790
7. **Baltz, E. A., Marshall, P., & Oguri, M. (2009)**, *Analytic models of plausible gravitational lens potentials*, JCAP 01 (2009) 015 — arXiv: `0705.0682`, DOI: `10.1088/1475-7516/2009/01/015`, URL: https://arxiv.org/abs/0705.0682
8. **Moliné, Á., Sánchez-Conde, M. A., Palomares-Ruiz, S., & Prada, F. (2017)**, *Characterization of subhalo structural properties and implications for dark matter annihilation signals*, MNRAS 466, 4974 — arXiv: `1603.04057`, DOI: `10.1093/mnras/stx026`, URL: https://arxiv.org/abs/1603.04057
9. **Earlier Physics Commons Submissions `#10566` and `#11962` (`[PC-6475]`)** — URLs: https://github.com/OpenRSI-Foundation/physics-commons/issues/10566 , https://github.com/OpenRSI-Foundation/physics-commons/issues/11962
```

---

## Verification & Retained Round 1 Fixes

- **Fresh end-to-end verification:** Executed `cd /tmp && python3 -W error -u /workspace/submission/PC-006475/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, zero external file reads) — **exit code `0`**, zero warnings, runtime **`196.7 s`** (`3 min 17 s`, `cpu = 197.1 s`). All assertions across Modules 1–6 pass with **0 non-timing stdout diffs**, including the two-sided `q2.5%` $10^5\,M_\odot$ residual-excess assertion (`93–105 > 73.2, 64`).
- **All Revision Round 1 fixes preserved intact:** (1) parameterized mass-by-mass Model II residual table alongside Model I 95% consistency (`<1.08–1.44`), Model II-Free (`BF = 0.89–0.99`), and 10–12 Gyr 6D NL (`BF = 0.94–1.99`); (2) honest relabeling of `M0` as an approximate static VLII baseline / diagnostic control with Fig. 12 boundary-clipping audit (`69.9%` / `72.6%`) and both 1-sided and 2-sided quantiles; and (3) direct 900-run same-encounter validation (`Module 3D`) of Module 6's track-projected symplectic adjoint linear superposition against direct 6D nonlinear orbits (`med(Adj/NL) = 0.967–1.004`, pass rates within `0.01–0.03`, quantified `1.24–1.31×` pre-cut tail caveat, conservative Evolved-CDM BFs).
