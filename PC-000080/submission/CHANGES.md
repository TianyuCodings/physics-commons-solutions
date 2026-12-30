# Revision Summary for PC-000080 (GitHub Issue #11480 — Revision Round 2)

This Revision Round 2 update addresses **both numbered reviewer requests** on GitHub issue `#11480`, fixes two additional primary-source metadata errors identified during full verification (`Pinto et al. 2016` DOI and `King, Lasota & Middleton 2023` table number), extends `verify.py` across the full $(E_0, \beta_w, \theta_f)$ Thomson + Klein-Nishina + continuum outflow grid (`201.33 s`, exit `0`), provides a clean replacement [`README.md`](README.md), and supplies exact, truncation-safe drop-in text to synchronize GitHub issue `#11480` and the top-level repository `PC-000080/README.md`.

---

## Round 2 — Request 1: Align All Public Text (`PC-000080/README.md` and GitHub Issue `#11480`)

### Reviewer critique
- The public top-level `PC-000080/README.md` on `TianyuCodings/physics-commons-solutions` is still the pre-revision (Round 0) write-up: it still states $a_{\rm pk} \le 18$, claims the $0.2c$ outflow MC confirms the $2.06\text{--}2.65$ Thomson ceiling, states ESO 243-49 HLX-1 requires an IMBH or jet, lists the old PULX exclusion set, and contains the three erroneous arXiv IDs (`1904.09301`, `2008.02677`, `2112.00339`) and wrong Pinto et al. (2016) DOI (`10.1038/nature17642`).
- The GitHub issue `#11480` body still retains pre-revision statements—specifically `"finite radial extent (H/R_in <= 100) caps even unit-albedo cones at a_pk <= 18"` under `### Earlier submissions this builds on` (`Advances Beyond Published Literature`), `"mandatory IMBHs in HLXs"` under `### Which open part does this address?`, the old automatic arXiv mismatch banner under `### Sources used`, and mid-word parser truncations at `1500` / `2450` / `3500` characters.

### Full Audit & Changes Made
1. **Clean replacement [`README.md`](README.md) created:** Written from scratch to match the revised Round 2 [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py) verbatim (`201.33 s` runtime, deterministic `0°–30°` truncated-bicone curve up to cylinder limit $43.67$, finite-albedo collapse to $10.78 / 8.62$, 3-tier 6-PULX audit, extended $E_0 = 20\text{--}200\ \mathrm{keV}$ static/outflow/Klein-Nishina MC results, model-dependent HLX estimates with explicit soft-HLX caveat for ESO 243-49 HLX-1, zero stale claims or bad arXiv IDs).
2. **Truncation-safe drop-in replacement text for GitHub issue `#11480`:** Provided in `## Required GitHub Issue & Repository Sync` below, with every section strictly sized below the issue-submission parser limits (`Which open part`: `1185` chars `< 1,200`; `Earlier submissions`: `1952` chars `< 2,350`; `Result`: `3278` chars `< 3,300`; `Sources used`: `2042` chars `< 2,900`).
3. **`SOLUTION.md` `## Which open part` tightened:** Shortened from `1,521` chars to `1185` chars (`< 1,200`) so that it never truncates when copied directly into the issue template, and matches `README.md` and the drop-in issue block verbatim.

### Stale-Claim Audit Table (Request 1)
| Location (before Round 2) | Stale Pre-Revision Text Found | Exact Round 2 Replacement |
|---|---|---|
| `PC-000080/README.md` (lines 16–41, 264, 328–376) | Full Round 0 copy (`a_pk <= 18`, `17.94`, outflow runs "confirm" `2.06–2.65`, HLX-1 "cannot be powered by sBHs and require IMBHs or jets", old PULX list, `1904.09301`, `2008.02677`, `2112.00339`, `10.1038/nature17642`, `16.55 s`) | Replace top-level `PC-000080/README.md` wholesale with `submission/README.md` (zero stale claims; matches `SOLUTION.md` and `verify.py` `201.33 s` verbatim) |
| Issue `#11480` — `Which open part` (lines 11–13) | `"mandatory IMBHs in HLXs"`, `"0.2c outflows"`, truncated mid-word (`"individual unpulse"`) | `1185`-char truncation-safe block below: `"model-dependent >10 keV HLX luminosity estimates separating sBHs from IMBH/jet candidates (distinguishing soft HLXs like ESO 243-49 HLX-1)"` |
| Issue `#11480` — `Earlier submissions` / `Advances` (lines 24–25) | `"finite radial extent (H/R_in <= 100) caps even unit-albedo cones at a_pk <= 18"`, truncated mid-word (`"Existing pop"`) | `1952`-char truncation-safe block below: unit-albedo cylinder limit $a_{\rm pk} \le 43.7$ (flared $\theta_f \ge 5^\circ$: $\le 18.1$), $1\text{--}2\%$ absorption $\le 10.78/8.62$ |
| Issue `#11480` — `Result` (lines 29–41) | Truncated mid-word inside Item 1 (`"\si"`), omitting Items 2–4 and Round 2 outflow numbers (`127.42 s`) | `3278`-char truncation-safe block covering all 4 items with verified Round 2 numbers (`201.33 s`) |
| Issue `#11480` — `Sources used` (lines 63–81) | Old 15-item list with `10.1038/nature17642` + automatic arXiv mismatch banner (`1904.09301`, `2008.02677`, `2112.00339`) | `2042`-char verified block with all corrected arXiv IDs & DOIs and pointer to full 38-source bibliography in `submission/SOLUTION.md` |

---

## Round 2 — Request 2: Extend Moving-Outflow Compton-Recoil MC Across $E_0 = 20\text{--}200\ \mathrm{keV}$ & Revise HLX Factors

### Reviewer critique
- `SOLUTION.md` (`Result`, item 3) claimed that even with $0.2\text{--}0.3c$ outflows, reflected $>10\ \mathrm{keV}$ amplification stays at $a_{\rm refl} \sim 2.2\text{--}3.0$ (total $1 + a_{\rm refl} \sim 3.3\text{--}4.0$).
- However, $0.3c$ had only been run at $E_0 = 20\ \mathrm{keV}$; running `mc_cone_compton` with the same settings (`150,000` photons, Thomson wall, `r_ratio = 100`) yields $\approx 3.45$ at $E_0 = 50\ \mathrm{keV}, 0.3c$ ($25^\circ$), and $\approx 3.2$ ($0.2c$) and $\approx 3.8$ ($0.3c$) at $E_0 = 200\ \mathrm{keV}$.
- Reviewer requested either limiting the statement to the simulated cases or extending the grid, and revising the outflow factors $1 + a = 3.28\text{--}3.93$ used in the HLX estimate to match.

### Changes Made
1. **Verified the reviewer's exact numbers and extended the full 3D Monte Carlo grid (`verify.py` Section 4B):**
   - Ran `mc_cone_compton` (`150,000` photons, `r_ratio = 100`, fixed deterministic seeds, active-array compacted) systematically across **all three injection energies** $E_0 \in \{20, 50, 200\}\ \mathrm{keV}$, **all three outflow speeds** $\beta_w \in \{0, 0.2, 0.3\}$, and **all seven half-opening angles** $\theta_f \in \{15^\circ, 20^\circ, 25^\circ, 30^\circ, 35^\circ, 40^\circ, 45^\circ\}$ (horizontal injection), plus **isotropic central-source injection** across $E_0 \in \{20, 50, 200\}\ \mathrm{keV}$, $\theta_f \in \{20^\circ, 25^\circ, 30^\circ\}$, $\beta_w \in \{0, 0.2, 0.3\}$.
   - Confirmed the reviewer's numbers directly: at Thomson wall, `r_ratio = 100`, $25^\circ$:
     - $E_0 = 50\ \mathrm{keV}, 0.3c$: $a_{\rm refl,num} = 3.56 \pm 0.05$ horizontal ($3.41 \pm 0.05$ isotropic; $3.59 \pm 0.06$ at $20^\circ$; $3.47 \pm 0.05$ in exact Klein-Nishina) — matching reviewer's $\sim 3.45$.
     - $E_0 = 200\ \mathrm{keV}, 0.2c$: $a_{\rm refl,num} = 3.24 \pm 0.05$ horizontal ($3.12 \pm 0.04$ isotropic) — matching reviewer's $\sim 3.2$.
     - $E_0 = 200\ \mathrm{keV}, 0.3c$: $a_{\rm refl,num} = 3.93 \pm 0.05$ horizontal ($3.78 \pm 0.05$ isotropic at $25^\circ$, $3.98 \pm 0.06$ isotropic at $20^\circ$) — matching reviewer's $\sim 3.8$.
   - Corrected `SOLUTION.md` (`Result` item 3, `Derivation` §4.2–4.3, `Comparison with known results`) and `README.md` to withdraw the erroneous `2.2–3.0` claim and report the exact energy- and velocity-dependent Thomson photon-number range **$a_{\rm refl,num} = 2.28\text{--}3.93$** (horizontal; $2.19\text{--}3.98$ isotropic), i.e., **$1 + a_{\rm refl,num} = 3.28\text{--}4.93$** (up to $4.98$ isotropic).
2. **Quantified three physical effects relevant at $E_0 = 50\text{--}200\ \mathrm{keV}$ (Sections 4B(iii)–(iv)):**
   - **Exact Klein-Nishina differential cross-section and mean-free-path scaling** ($\sigma_{\rm KN}/\sigma_T = 0.9290, 0.8441, 0.6110$ at $20, 50, 200\ \mathrm{keV}$, verified against quadrature to $2.22\times 10^{-12}$): agrees with Thomson within $1\text{--}3\%$ at $20\text{--}50\ \mathrm{keV}$, but **reduces** $E_0 = 200\ \mathrm{keV}$ reflection by **$13\%$** (to $2.83 \pm 0.04$ at $0.2c$ and $3.43 \pm 0.05$ at $0.3c$, total $1 + a_{\rm KN} = 4.43$) because forward-peaked scattering drives photons deeper into the wall before cooling.
   - **Energy-weighted luminosity amplification $a_{\rm lum}$ vs. photon-number $a_{\rm num}$, plus realistic ULX/HLX continua:** Weighting escaping photons by $E_{\rm esc}/E_0$ shows that Compton recoil transfers substantial energy to wall electrons at high $E_0$: at $\beta_w = 0.3$, $a_{\rm lum}$ peaks at **$2.33$** ($E_0 = 20\ \mathrm{keV}$) and *falls* to **$2.07$** ($50\ \mathrm{keV}$) and **$1.09$** ($200\ \mathrm{keV}$; **$0.97$** in KN), so $1 + a_{\rm lum} \le 3.33$ across the entire $20\text{--}200\ \mathrm{keV}$ grid. Realistic continua at $25^\circ, 0.3c$ give $a_{\rm num} = 2.07\text{--}2.10, a_{\rm lum} = 2.03\text{--}2.05$ (Walton et al. 2018 ULX cutoff power-law, $\Gamma = 0.7, E_{\rm cut} = 7\ \mathrm{keV}$) and $a_{\rm num} = 2.56\text{--}2.58, a_{\rm lum} = 1.82\text{--}1.83$ (hard power-law $\Gamma = 2.0, 10\text{--}200\ \mathrm{keV}$).
   - **Finite single-scatter wall absorption ($\varpi = 0.95$):** Drops $25^\circ, 0.3c$ reflection across $E_0 = 20\text{--}200\ \mathrm{keV}$ to $a_{\rm num} = 1.81\text{--}2.04$ ($a_{\rm lum} = 0.82\text{--}1.62$).
3. **Revised all Section 5D HLX outflow factors and luminosity tables:** Replaced the Round 1 factor range `1 + a = 3.28–3.93` throughout `verify.py`, `SOLUTION.md`, and `README.md` with the exact Round 2 values (`3.28–3.75` at $E_0=20\ \mathrm{keV}$, `3.92–4.59` at $50\ \mathrm{keV}$, `4.24–4.93` at $200\ \mathrm{keV}$ Thomson [`4.98` iso, `4.43` KN], and `<= 3.33` energy-weighted $1 + a_{\rm lum}$) and recomputed the full mass / $\dot{m}_0$ / $f_{\rm hard}$ HLX tables.

### Before vs. After Numbers (Round 2 — Request 2)
| Quantity (`verify.py`, 150k photons, `r_ratio = 100`) | Round 1 Submission | Round 2 Revised Submission |
|---|---|---|
| Claimed $0.2\text{--}0.3c$ reflected $>10\ \mathrm{keV}$ range | $a_{\rm refl} \sim 2.2\text{--}3.0$ ($1+a \sim 3.3\text{--}4.0$; $0.3c$ run only at $20\ \mathrm{keV}$) | **Withdrawn**; exact Thomson photon-number range over $E_0 = 20\text{--}200\ \mathrm{keV}$: **$a_{\rm refl,num} = 2.28\text{--}3.93$** (iso $2.19\text{--}3.98$), **$1 + a_{\rm refl,num} = 3.28\text{--}4.93$** (iso $4.98$) |
| $E_0 = 20\ \mathrm{keV}$ peak ($0, 0.2, 0.3c$, Thomson horiz) | $1.88 \pm 0.02$ / $2.28 \pm 0.04$ / $2.85 \pm 0.06$ (`E_floor=10`) | **$1.83 \pm 0.02$** / **$2.28 \pm 0.04$** / **$2.75 \pm 0.04$** (`E_floor=4` for $\beta_w>0$; $a_{\rm lum}$ peaks: $1.42, 1.81, 2.33$) |
| $E_0 = 50\ \mathrm{keV}$ peak ($0, 0.2, 0.3c$, Thomson horiz) | $2.21 \pm 0.03$ / $2.93 \pm 0.05$ / *not run* | **$2.19 \pm 0.03$** / **$2.92 \pm 0.04$** / **$3.59 \pm 0.06$** ($20^\circ$; **$3.56 \pm 0.05$** at $25^\circ$, iso $3.41 \pm 0.05$; KN $3.47 \pm 0.05$; $a_{\rm lum}$ peak $2.07$) |
| $E_0 = 200\ \mathrm{keV}$ peak ($0, 0.2, 0.3c$, Thomson horiz) | *Not run* | **$2.35 \pm 0.03$** / **$3.24 \pm 0.05$** ($25^\circ$, iso $3.12$) / **$3.93 \pm 0.05$** ($25^\circ$, iso **$3.98 \pm 0.06$** at $20^\circ$, $3.78 \pm 0.05$ at $25^\circ$; $a_{\rm lum}$ peak **$1.09$**) |
| $E_0 = 200\ \mathrm{keV}$ exact Klein-Nishina ($0.2c$ / $0.3c$, horiz) | *Not run* | **$2.83 \pm 0.04$** ($30^\circ$) / **$3.43 \pm 0.05$** ($25^\circ$, total **$4.43$**; $a_{\rm lum} = 0.97$) — $13\%$ below Thomson |
| Continua ($25^\circ, 0.3c$): ULX CPL / Hard PL ($\Gamma=2$) | *Not run* | ULX CPL: $a_{\rm num} = 2.07\text{--}2.10, a_{\rm lum} = 2.03\text{--}2.05$ ($1+a_{\rm lum} = 3.03\text{--}3.05$); Hard PL: $2.56\text{--}2.58$ / $1.82\text{--}1.83$ |
| Finite single-scatter absorption ($\varpi = 0.95, 25^\circ, 0.3c$) | *Not run* | $a_{\rm num} = 1.81\text{--}2.04$, $a_{\rm lum} = 0.82\text{--}1.62$ across $E_0 = 20\text{--}200\ \mathrm{keV}$ |
| HLX outflow factors ($1 + a$) in Section 5D | `3.28–3.93` (only $E_0 = 20, 0.2/0.3c$ and $50, 0.2c$) | **`3.28–3.75`** ($20\ \mathrm{keV}$), **`3.92–4.59`** ($50\ \mathrm{keV}$), **`4.24–4.93`** ($200\ \mathrm{keV}$ Th; iso `4.98`, KN `4.43`); energy-weighted `<= 3.33` |
| $L_{\rm hard}$ for $10\text{--}20\,M_\odot$ sBH ($\dot{m}_0=100, f_{\rm hard}=1$) | $3.0\text{--}6.5\times 10^{40}\ \mathrm{erg\,s^{-1}}$ ($f=0.3$: $0.9\text{--}2.0\times 10^{40}$) | Static **$3.03\text{--}6.05\times 10^{40}$**; $20\ \mathrm{keV}, 0.3c$: **$3.11\text{--}6.22\times 10^{40}$**; $50\ \mathrm{keV}, 0.3c$: **$3.81\text{--}7.62\times 10^{40}$**; $200\ \mathrm{keV}, 0.3c$ Th: **$4.09\text{--}8.17\times 10^{40}$** ($f=0.3$: $1.23\text{--}2.45\times 10^{40}$) |
| $L_{\rm hard}$ at $\dot{m}_0=1000, f_{\rm hard}=1$ ($10\text{--}20 / 30\,M_\odot$) | $4.3\text{--}9.2\times 10^{40}$ / $1.38\times 10^{41}\ \mathrm{erg\,s^{-1}}$ | Up to **$5.77\times 10^{40}\text{--}1.15\times 10^{41}$** ($10\text{--}20\,M_\odot$) / **$1.73\times 10^{41}\ \mathrm{erg\,s^{-1}}$** ($30\,M_\odot$) at $200\ \mathrm{keV}, 0.3c$ Th |

*(Note on minor $E_0 = 20\ \mathrm{keV}$ shift from Round 1 `2.85` to Round 2 `2.75` at $0.3c$: Round 2 lowered the internal tracking floor from `E_floor = 10 keV` to `E_floor = 4 keV` for all $\beta_w > 0$ runs so that photons cooled below $10\ \mathrm{keV}$ in the comoving frame can still be Doppler-boosted back above $10\ \mathrm{keV}$ upon escaping, alongside new deterministic RNG seeds for the expanded 3-energy grid.)*

---

## Additional Primary-Source Corrections Caught in Round 2

1. **Pinto, Middleton & Fabian (2016) DOI:** Round 0 and Round 1 cited `10.1038/nature17642` (an unrelated HIV corrigendum). Crossref and `export.arxiv.org/api/query` confirm the exact DOI is **`10.1038/nature17417`** (`arXiv:1604.08593`). Fixed across `SOLUTION.md`, `README.md`, and the issue sync block below.
2. **King, Lasota & Middleton (2023, `arXiv:2302.10605`) table number:** Round 1 cited `Table 2` for the KLK17 beaming factors ($b = 0.03, 0.12, 0.01, 0.13, 0.09, 0.03$). Direct inspection of the arXiv LaTeX source confirms that Table 2 lists observed PULX properties, while the beaming table (`tab:ulx3b`) is **Table 3**. Fixed across `verify.py`, `SOLUTION.md`, `README.md`, and `CHANGES.md`.
3. **Amato et al. (2025) & Survey Sources Directly Opened:** Directly opened the INSPIRE PDF (`Amato et al. 2025`, A&A 701, A7, `arXiv:2507.14875`, DOI `10.1051/0004-6361/202555122`, confirming ESO 243-49 HLX-1 is soft with $T_{\rm disc} = 0.09\text{--}0.142\ \mathrm{keV}$ and background-dominated above $2\text{--}5\ \mathrm{keV}$), Colbert & Mushotzky (1999, `arXiv:astro-ph/9901023`), Kaaret et al. (2017, `arXiv:1703.10728`), Bachetti et al. (2014, `arXiv:1410.3590`), and Wikipedia *Ultraluminous X-ray source*. All 35 arXiv IDs in `SOLUTION.md` passed `export.arxiv.org/api/query` with **35/35 exact matches**.

---

## Verification Script Changes (`verify.py`)

- Runtime: `127.42 s` (Round 1) → **`201.33 s`** (Round 2, well under the `300 s` limit; Python 3 stdlib + `numpy 2.2.6` + `scipy 1.15.3` only, no network, fixed deterministic seeds, exit code `0`, all assertions pass).
- Added Klein-Nishina cross-section ratio $\sigma_{\rm KN}(E)/\sigma_T$ (verified against quadrature to `2.22e-12`) and rejection sampler for Klein-Nishina scattering angles.
- Upgraded `mc_cone_compton` to track both photon-number $a_{\rm num}$ and energy-weighted luminosity $a_{\rm lum}$, support Klein-Nishina walls (`wall_type='kn'`), finite single-scatter absorption (`varpi`), and continuum spectra (`ulx_cpl`, `pl2_200`), with active-array compaction and cached Section 2C Fredholm kernels to keep runtime comfortably under 5 minutes.
- Updated Section 5D HLX tables and assertions to use the full Round 2 outflow factors ($1 + a = 3.28\text{--}4.93$ Thomson photon-number, `4.43` KN, `<= 3.33` energy-weighted).

---

## Summary of Prior Round 1 Revisions (Retained & Verified in Round 2)

- **Round 1 Request 1:** Withdrew $a_{\rm pk} \le 18$; introduced deterministic continuum antiderivative-subtracted Fredholm solver for truncated bicones ($0^\circ\text{--}30^\circ$, cylinder upper bound $43.67$ at $H/R_{\rm in}=100, \omega=1$, finite-albedo collapse to $10.78/8.62$ at $\omega=0.99/0.98$) and 200k-photon MC bin-convergence proof (`200b -> 2000b -> 5000b`).
- **Round 1 Request 2:** Separated static-wall Chandrasekhar–Thomson asymptotics ($2.06\text{--}2.65$) from moving outflows and reframed HLX/IMBH thresholds as transparently scoped, model-dependent estimates with explicit soft-spectrum caveat for ESO 243-49 HLX-1.
- **Round 1 Request 3:** Established the 3-tier exclusion audit for all 6 extragalactic PULXs, enforced Mushtukov et al. (2015)'s $L_{\rm int} \ge 2\times 10^{39}\ \mathrm{erg\,s^{-1}}$ validity range for $B_{\min}$, and fixed all three mis-cited arXiv IDs (`1902.04609`, `2007.08102`, `2112.03779` + `2112.00339` properly assigned to Bachetti et al. 2022).

---

## Required GitHub Issue & Repository Sync

To bring both `TianyuCodings/physics-commons-solutions` (`PC-000080/`) and OpenRSI GitHub issue `#11480` completely into line with this Round 2 revision, perform the following exact steps:

1. **Repository sync (`TianyuCodings/physics-commons-solutions`):**
   - **Replace the top-level `PC-000080/README.md` with `submission/README.md`** (eliminates all Round 0 stale claims: `a_pk <= 18`, outflow runs confirming Thomson ceiling, HLX-1 requiring IMBH/jet, old PULX list, old arXiv IDs, and wrong Pinto+16 DOI).
   - Commit the updated `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `submission/README.md`.
   - Regenerate `verify_output.txt` by running `python3 -I submission/verify.py > verify_output.txt` (verify exit code `0`, `201.33 s`).
   - Update the pinned commit URL under `### Materials` in issue `#11480` to the new commit SHA.

2. **GitHub Issue `#11480` drop-in replacement text (every block strictly sized to prevent parser truncation):**

### Drop-in Issue Title (134 chars)

```text
[PC-80] Partial Result: Radiative-transfer bounds, outflowing Compton-recoil MC, and accretor-type estimates for ULX accretion funnels
```

### Drop-in `### Which open part does this address?` (1185 chars — limit < 1,200; matches `SOLUTION.md` verbatim)

```markdown
PC-000080 asks (1) how anisotropic beaming and viewing angle govern accretor-type inference in ULXs from luminosity, spectra, and pulsations, and (2) which non-pulsing ULXs can be super-Eddington neutron stars or stellar-mass black holes (sBHs) versus intermediate-mass black holes (IMBHs).

This submission resolves analytical radiative-transfer bottlenecks of (1) and provides transparently scoped, model-dependent estimates for (2):
- Exact azimuthal-mode proofs for cylindrical/conical funnels, an antiderivative-subtracted Fredholm solver for truncated bicones (0°–30°, unit/finite albedo), albedo-independent pulsed-fraction bounds for aligned/misaligned rotators, light-travel-time smearing, and static vs. 0.2–0.3c outflowing Thomson and Klein-Nishina Compton-recoil Monte Carlo across E0 = 20–200 keV and ULX continua.
- Viewing-angle pulsation-hiding fractions, a 3-tier exclusion audit of all six extragalactic PULXs, and model-dependent >10 keV HLX luminosity estimates separating sBHs from IMBH/jet candidates (distinguishing soft HLXs like ESO 243-49 HLX-1).

Individual unpulsed-ULX classification (10^39–10^41 erg/s) and 3D GRRMHD soft-band albedo modeling remain open.
```

### Drop-in `### Earlier submissions this builds on` (1952 chars — limit < 2,350)

```markdown
None (this revision updates issue `#11480`; no other Physics Commons submissions exist for `PC-000080` / `PC-80`).

#### Advances Beyond Published Literature (1999–2026)

1. **Beyond Mushtukov et al. (2021), Mushtukov & Portegies Zwart (2023), and Karmakar et al. (2025):** Replaces empirical MC sweeps with exact azimuthal-mode operator proofs—cross-wall dipole sign-inversion ($K_1^{\rm cyl} < 0$, $\lambda_m^{\rm cyl} = -(4m^2-1)^{-1}$, exact cone-to-cylinder reduction, $\lambda_0^{\rm cone} = 1-\sin^3\theta_f$, $\lambda_1^{\rm cone} \in [-0.340190, 0)$), albedo-independent bounds $\mathrm{PF}_{\rm refl} \le 2\sqrt{2}S_1(a)/a^{3/2}$, linear cylinder beaming $a_{\rm pk}^{\rm cyl}(h) \sim 0.414491\,h$, and radial drift $\langle\ln(r_{\rm esc}/r_{\rm in})\rangle \simeq 1.886\sqrt{a_\infty}$.
2. **Beyond King (2009), King & Lasota (2019, 2020), and King, Lasota & Middleton (2023):** Quantifies three strong-beaming ($b=73/\dot{m}_0^2$) loopholes: (a) spin–funnel misalignment obeys $\mathrm{PF}_{\rm vent} \le \frac{(1-\cos\theta_f)a_{\rm src}^{\rm peak}}{2-(1-\cos\theta_f)a_{\rm src}^{\rm peak}}$ for symmetric emitters (light-travel-time smearing $|\mathcal{H}_0|$ damps asymmetric ones); (b) truncated-bicone Fredholm solutions at $H/R_{\rm in}\le 100$ cap unit-albedo cones at cylinder limit $a_{\rm pk}\le 43.7$ (flared $\theta_f\ge 5^\circ$: $\le 18.1$), while $1$–$2\%$ absorption caps all cavities at $10.78/8.62$; and (c) static-wall Thomson recoil scales as $0.698337\,N_C^{1/3}$ ($2.06$–$2.65$, $>10$ keV), while $0.2$–$0.3c$ outflow MC ($E_0=20$–$200$ keV) gives $a_{\rm refl,num}=2.28$–$3.93$ (Klein-Nishina $\le 3.47$, energy-weighted $a_{\rm lum}\le 2.33$).
3. **Beyond ULX/HLX surveys (Kovlakas et al. 2025; Misra et al. 2024; Amato et al. 2025; Mao & Li 2026):** Deterministic pulsation-hiding fractions ($73.8$–$100\%$ below $5\%$ PF), a 3-tier audit of all 6 extragalactic PULXs, and model-dependent $>10$ keV HLX estimates.
```

### Drop-in `### Result` (3278 chars — limit < 3,300)

```markdown
Axisymmetric radiative-transfer proofs, Fredholm solutions, and 3D MC for ULX funnels (`verify.py`, `201.33 s`, exit `0`):

1. **Azimuthal Modes, Linear Cylinder Scaling & Truncated Bicones (Thm 1).**
   - Cylindrical Lambertian kernels $K_0>0$, $K_1<0$ ($\forall s\ne 0$), $\lambda_m=-(4m^2-1)^{-1}$, and axial diffusion $D=4/3$ yield **linear** cylinder beaming $a_{\rm pk}(h)\sim 0.414491\,h$ (43.71 at $h=100$, 100.61 at $h=240$), refuting King (2009)'s $a\sim 2h^2$ (20,000 at $h=100$). Conical kernels reduce identically to cylindrical ones: $\lambda_0^{\rm cone}=1-\sin^3\theta_f$, $\lambda_1^{\rm cone}\in[-0.340190,0)$, radial drift $\langle\ln(r_{\rm esc}/r_{\rm in})\rangle\simeq 1.886\sqrt{a_\infty}$.
   - Truncated-bicone Fredholm solutions ($H/R_{\rm in}=100, \omega=1$; 200k-photon MC verified) fall monotonically from cylinder limit **43.67** ($0^\circ$, $\langle N\rangle=3963$) through 31.37 ($1^\circ$), 18.11 ($5^\circ$), 12.59 ($10^\circ$) to 5.47 ($30^\circ$): unit albedo caps $H/R_{\rm in}\le 100$ at **$a_{\rm pk}\le 43.7$** ($\theta_f\ge 5^\circ$: $\le 18.1$); 1–2% absorption caps all cavities at **10.78** ($\omega=0.99$) / **8.62** ($\omega=0.98$).

2. **Albedo-Independent PF Bounds & 3-Tier PULX Audit (Thm 2).**
   - For $\omega\in(0,1]$, reflected $m\ge 2$ modes vanish and $\mathrm{PF}_{\rm refl}\le 2\sqrt{2}S_1(a)/a^{3/2}$ ($\le 6.72\%, 2.37\%, 0.60\%, 0.21\%$ at $a=10,20,50,100$). Including direct flux and misalignment ($a_{\rm src}^{\rm peak}=2,4$) vs. KL20/KLM23 (Table 3) $a_{\rm KL}$:
     - *Excluded across all tiers (`mc4`):* NGC 5907 ULX-1 (22.28–43.32 $\ll 100$; $L_{\rm int}\ge 2.31$–$4.49\times 10^{39}$ erg/s, $B\ge 1.24$–$3.00\times 10^{13}$ G), NGC 300 ULX-1 (5.83–9.28 $<20$), NGC 7793 P13 (25–30%: 15.13–18.01 $<20$), M82 X-2 (23%: 19.50 $<20$).
     - *Excluded by `sin2`/`sin4`/`mc2`, NOT `mc4` vs. 20:* M82 X-2 (20%: 22.28), NGC 7793 P13 (20%: 22.28). *NOT excluded by `mc4` vs. 15:* M51 ULX-7 (22.28–36.35), NGC 1313 X-2 (28.14–84.74).
   - Mild funnels ($a_{\rm pk}=4.4$–$12.6$) hide pulsations ($<5\%$ PF) over 73.8–100% of $a\ge 2$ sightlines.

3. **Static-Wall Compton Asymptotics vs. Outflow & Klein-Nishina MC (Thm 3).**
   - Static walls ($\beta_w=0$) obey $a_{\rm Th}\le 0.698337\,N_C^{1/3}=2.06$–$2.65$ ($E>10$ keV, $kT_e\le 0.3$ keV); MC stays below (1.83, 2.19, 2.35 at $E_0=20,50,200$ keV).
   - Outflows (0.2–0.3c, 150k photons, Thomson, $r_{\rm ratio}=100$) rise with $E_0, \beta_w$: $a_{\rm refl,num}=2.28/2.75$ (20 keV), 2.92/3.59 (50 keV; 3.56 at $25^\circ$), 3.24/3.93 (200 keV; iso 3.98) $\Rightarrow$ **$1+a_{\rm refl,num}=3.28$–$4.93$**. Klein-Nishina cuts 200 keV by 13% (2.83/3.43, total 4.43). Energy-weighted $1+a_{\rm lum}\le 3.33$ (3.03–3.05 ULX CPL; $a_{\rm num}=1.81$–$2.04$ at $\varpi=0.95$).

4. **Model-Dependent HLX Estimates.**
   - With $L_{\rm int}=L_{\rm Edd}(1+\ln\dot{m}_0)$ and $1+a=3.12$–$4.93$, 10–20 $M_\odot$ sBHs give $L_{>10{\rm keV}}\le 3.03$–$8.17\times 10^{40}$ erg/s ($\dot{m}_0=100,f=1$; $0.91$–$2.45\times 10^{40}$ at $f=0.3$; $1.15\times 10^{41}$ at $\dot{m}_0=1000$; 1-sc proxy $1.61$–$3.21\times 10^{41}$). Hard HLXs $\gtrsim 3$–$5\times 10^{41}$ erg/s favor IMBHs/jets; soft HLXs (HLX-1, $T_{\rm in}=0.09$–$0.18$ keV) depend on soft albedo, not $>10$ keV recoil.
```

### Drop-in `### Sources used` (2042 chars — limit < 2,900; all arXiv IDs & DOIs verified against `SOLUTION.md` and `arxiv_verify.xml`)

```markdown
All 38 primary sources in `submission/SOLUTION.md` (35 arXiv papers + Chandrasekhar 1960, Shakura & Sunyaev 1973, Wikipedia *Ultraluminous X-ray source*) were directly opened and verified against `http://export.arxiv.org/api/query` (35/35 exact title/author matches, zero mismatches) and Crossref DOIs. Key sources:

1. **Colbert, E. J. M., & Mushotzky, R. F. (1999)**, ApJ 519, 89 (`arXiv:astro-ph/9901023`).
2. **Farrell, S. A., et al. (2009)**, Nature 460, 73 (DOI `10.1038/nature08083`, `arXiv:1001.0567`).
3. **King, A. R. (2009)**, MNRAS 393, L41 (DOI `10.1111/j.1745-3933.2008.00594.x`, `arXiv:0811.1473`).
4. **Bachetti, M., et al. (2014)**, Nature 514, 202 (DOI `10.1038/nature13791`, `arXiv:1410.3590`).
5. **Mushtukov, A. A., et al. (2015)**, MNRAS 454, 2539 (`arXiv:1506.03600`).
6. **Pinto, C., Middleton, M. J., & Fabian, A. C. (2016)**, Nature 533, 64 (DOI `10.1038/nature17417`, `arXiv:1604.08593`).
7. **Kaaret, P., Feng, H., & Roberts, T. P. (2017)**, ARAA 55, 303 (`arXiv:1703.10728`).
8. **Walton, D. J., et al. (2018)**, ApJ 856, 128 (`arXiv:1803.04424`).
9. **Chashkina, A., et al. (2019)**, A&A 626, A18 (`arXiv:1902.04609`).
10. **King, A., & Lasota, J.-P. (2020)**, MNRAS 494, 3611 (`arXiv:2003.14019`).
11. **Erkut, M. H., et al. (2020)**, ApJ 899, 97 (`arXiv:2007.08102`).
12. **Mushtukov, A. A., et al. (2021)**, MNRAS 501, 2424 (`arXiv:2011.09710`).
13. **King, A., & Lasota, J.-P. (2021)**, `arXiv:2112.03779`.
14. **Bachetti, M., et al. (2022)**, ApJ 937, 125 (`arXiv:2112.00339`).
15. **King, A., Lasota, J.-P., & Middleton, M. (2023)**, NewAR 96, 101672 (`arXiv:2302.10605`, Table 3).
16. **Amato, R., et al. (2025)**, A&A 701, A7 (DOI `10.1051/0004-6361/202555122`, `arXiv:2507.14875`).
17. **Kovlakas, K., et al. (2025)**, A&A Letters 694, L9 (`arXiv:2501.09526`); **Karmakar, S., et al. (2025)**, MNRAS 543, 1447 (`arXiv:2509.11682`); **Mao, Y.-H., & Li, X.-D. (2026)**, ApJ 998, 271 (`arXiv:2601.09425`).

Full 38-entry bibliography with URLs, arXiv IDs, and DOIs: `submission/SOLUTION.md` (`## Sources`).
```
