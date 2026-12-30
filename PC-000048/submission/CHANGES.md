# Revision Changes for PC-000048 (Issue `#11462`, Revision 2)

This revision directly addresses both reviewer requests from Comment 4 on GitHub issue `#11462` (`pc-intake:revision-2`), synchronizes every location that previously retained v0 claims (issue title, issue sections, comparison table, and `PC-000048/README.md`), recalibrates the entire write-up as an honest incremental partial result building on **Desmond & Ferreira (2026, `arXiv:2610.24618`, Sec. VII & VIII)** with **no tightened data-level upper limit**, and corrects exact section/equation citations checked directly against the primary arXiv LaTeX/PDF sources.

---

## Suggested Revised GitHub Issue Title

Replace the stale title:
> ~~`[PC-48] Solution: Tightened dark-sector equivalence-principle bound from conformal drag, 2.41 times above a published slow-roll estimate`~~

with:
> **`[PC-48] Partial result: First-integral conformal drag, sign-resolved coupled-quintessence warp analysis, static CMB+DESI+warp joint likelihood, and perturbation/Euler corrections`**

---

## Response to Reviewer Request 1

> **Reviewer request 1:** *"Please carry the revision through to every place that still shows the old claims: the issue title ('Tightened ... bound'), the comparison table under 'Earlier submissions this builds on' (13-107 sigma and 7.8-48 sigma exclusions, 'Tightens bounds to <5.10e-4 / <1.10e-3', 'joint 95% bounds <6.9e-4 / <1.93e-3'), and PC-000048/README.md in the materials, which is the page your Materials link opens and is still the previous write-up with all of these statements."*

### Audit of All Stale Locations Found & Fixed
1. **GitHub issue `#11462` title:** Still said `"Tightened dark-sector equivalence-principle bound..."`. Replaced with the revised `Partial result:` title above (no claim of a tightened bound).
2. **GitHub issue `#11462` `### Which open part does this address?`:** Still carried truncated v0 text (cut off at `$50.0`) without crediting Desmond & Ferreira Sec. VII–VIII or stating that no data-level bound is tightened. Drop-in replacement provided below.
3. **GitHub issue `#11462` `### Earlier submissions this builds on` (comparison table):** Still carried the unrevised v0 table containing `"Tightens bounds to <5.10e-4 / <1.10e-3"`, `"sets joint 95% bounds <6.9e-4 / <1.93e-3"`, and `"all 6 best-fits excluded at 13–107 sigma linear (7.8–48 sigma at kappa_proj=0.32)"`, `"-38.1 sigma"`. Full drop-in replacement table provided below.
4. **GitHub issue `#11462` `### Result`, `### Claim`, and `### Sources used`:** `Result` was truncated mid-item 1 (`Nonlinear infinite-range `) and mis-cited DF26 `Sec. 6`; `Claim` still said `improvement of the published record`; `Sources used` was truncated at entry 15. Complete, untruncated drop-in replacements provided below.
5. **Materials landing page `PC-000048/README.md` (at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`):** Was still the entire unrevised v0 write-up containing every single stale claim (`Tightened ...`, `improvement of the published record`, `<5.10e-4` / `<1.10e-3` as tightened bounds, `<6.9e-4` / `<1.93e-3` as joint 95% bounds, `13–107 sigma` / `7.8–48 sigma`, 17-point `corner_8mpc.npz` linear tail extrapolation, `Sec. 6`, and uncited `2610.42056`).
   - **Action for repository sync:** Replace `PC-000048/README.md` in `TianyuCodings/physics-commons-solutions` with the new [`README.md`](README.md) (and replace `PC-000048/submission/SOLUTION.md`, `PC-000048/submission/verify.py`, `PC-000048/submission/CHANGES.md` with the revised files), commit, and update the Issue `#11462` `### Materials` link to the new pinned commit SHA.

---

## Response to Reviewer Request 2

> **Reviewer request 2:** *"Please state the result as an increment on Desmond & Ferreira (arXiv:2610.24618): their Sec. VII already gives the rolling-scalar drag acceleration, its ratio to the static force with the sqrt(3(1+w)Omega) scaling and a tighter coupled-quintessence estimate, and their warp limits already disfavour recent cosmological couplings at 2-3 sigma. Say what you add beyond this, and that no data-level limit is tightened (your static joint limits, 1.09e-3 and 2.78e-3, are weaker than the published warp-only 7.65e-4 and 1.65e-3), and word the claim 'improvement of the published record' to match."*

### Changes Made
1. **Explicitly framed the entire submission (`SOLUTION.md`, `README.md`, `verify.py`, and issue drop-in blocks) as an increment on Desmond & Ferreira (`arXiv:2610.24618`, Sec. VII & VIII):**
   - Explicitly credited **Sec. V & Table I(a)–(b)** for the published static SDSS warp 95% limits ($<7.65\times 10^{-4}$ fiducial unmasked, $<7.29\times 10^{-4}$ Gaia-masked, $<1.65\times 10^{-3}$ conservative envelope; rounded $7.7\times 10^{-4}$ and $1.7\times 10^{-3}$).
   - Explicitly credited **Sec. VII** (p. 10, correcting Revision 1's erroneous "Sec. 6" citations) for already deriving the rolling-scalar drag acceleration $-\beta\kappa\dot\varphi\,\vec{v}_{\rm DM}$, its linear-theory ratio $[2f/3\Omega_m(1-f_b)](\kappa\dot\varphi/H)/(2\beta)$ with $\kappa\dot\varphi/H = \sqrt{3(1+w_\varphi)\Omega_\varphi}$ ($0.10/\beta$ at $w_\varphi=-0.99$, $0.30/\beta$ at $w_\varphi=-0.90$), the tighter coupled-quintessence linear-theory estimate $|\beta|\lesssim 4\times 10^{-3}$ at $w_\varphi=-0.95$, and the $21\%$ slow-roll $w_\varphi\to -1$ estimate.
   - Explicitly credited **Sec. VIII & Table I(c)** for already disfavouring recent cosmological fifth-force and coupled-DE inferences at $2\text{--}3\sigma$ ($1.8\text{--}3.1\sigma$ conservative via indicative half-Gaussian quadrature sums).
2. **Stated explicitly and prominently that NO data-level upper limit is tightened, and updated `## Claim` to `partial result`:**
   - Changed `## Claim` from `improvement of the published record` to **`partial result`**.
   - Stated explicitly in `Result`, `Which open part`, `Derivation`, `Comparison with known results`, and `README.md` that Desmond & Ferreira's published warp-only limits (`7.65e-4` fiducial / `1.65e-3` conservative) remain the tightest observational limits, that our static-only joint CMB+DESI DR2 BAO+warp limits (`1.09e-3` fiducial / `2.78e-3` conservative-scaled) are **weaker** ($1.43\times$ / $1.69\times$ weaker) than warp-only, and that all drag-rescaled numbers are strictly model-dependent sensitivity estimates.
   - Added explicit verification benchmarks and assertions in `verify.py` (Sections 2, 3, and 4) verifying exact reproduction of Desmond & Ferreira Sec. VII's $21\%$, $0.10/\beta$, $0.30/\beta$, $|\beta|\lesssim 4\times 10^{-3}$ ($w=-0.95$), and $\beta\simeq 0.2$ ($w=-0.95, \kappa_{\rm proj}=1$) numbers, and explicitly asserting `j95 > w95` for every static joint likelihood setup.
3. **Stated precisely what is added beyond Desmond & Ferreira (`2610.24618` Sec. VII–VIII):**
   - Exact Klein–Gordon first-integral refinement of Sec. VII's $w_\varphi\to -1$ drag ratio ($+f_0 H_0 t_0 = +50.05\%$, $2.41\times$ larger than Sec. VII's $21\%$ slow-roll value), Fourier velocity–force template projection bracket $\kappa_{\rm proj}(\lambda_C)$ at $8\,\mathrm{Mpc}$ vs. $\infty$ (linear and nonlinear), and extension of drag to massive oscillating scalars ($V=\frac{1}{2}m_\phi^2\phi^2+\Lambda$) with disk dynamical response $\mathcal{R}_{\rm dyn}$.
   - Sign-resolved two-branch analysis ($\sigma = \mathrm{sgn}(\dot{m}_\chi)$) of Sec. VII's $\sqrt{3(1+w_\varphi)\Omega_\varphi}$ scaling showing that Sec. VII's $\beta\simeq 0.2$ cancellation remark holds at $w=-0.95, \kappa_{\rm proj}=1$, whereas for smaller $1+w_{\phi,0}$ or nonlinear $\kappa_{\rm proj}<1$, Branch II cancellation drops into $|\beta|\sim 0.01\text{--}0.05$ (widening conservative allowed coupling by $2.7\text{--}4.0\times$, so neglecting drag is not always conservative), plus full ODE reconstruction of all six `Gómez-Valent et al. (2026)` coupled fits showing none are globally excluded over their published 68% $\beta$ and $\alpha_{\rm PR}$ posteriors.
   - Explicit non-Gaussian 1D static joint likelihood combining validated coupled-scalar ODE fits to Planck compressed CMB + DESI DR2 BAO with Desmond & Ferreira's exact published static warp posterior (`sgpub19_fid_post.npz`, zero tail extrapolation), confirming without Table I(c)'s Gaussian tail approximation that static warps collapse the DESI DR2 BAO preference ($\Delta\chi^2_{\rm joint}=0.000$) while producing weaker static joint limits than warp-only.
   - Orthogonal cosmological advances: $10^{-12}$-verified proof of the synchronous-gauge QSA friction truncation artifact in Costa et al. (`2510.00098v2` Eqs. 2.9–2.10, A.24; retaining $\delta u_\chi$ gives Costa Eq. A.23 and Gómez-Valent et al. `2604.12032v3` Eqs. 18–19), finite-range Bardeen decay law $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$, linear Euler–Warp identity, and derivative-free integral reformulation of Grimm et al.'s (`2502.12843`) cosmological Euler test ($+0.023\pm 0.156$, $3.58\times$ more stable under DESI DR2 $w_0 w_a$CDM, DESI DR1 ShapeFit update $+0.052\pm 0.168$).
4. **Additional citation accuracy fixes discovered during primary-source audit:**
   - Desmond & Ferreira (`2610.24618v1`): corrected `"Sec. 6"` $\to$ **`Sec. VII`** (p. 10) and Student-$t$ likelihood `"Eq. (6)"` $\to$ **`Eq. (7)`** (p. 5).
   - Costa et al. (`2510.00098v2`, *JCAP* 06 (2026) 055): updated v1 equation citations `"Eqs. 2.10, 2.13, 2.15, A.22"` $\to$ exact v2 equation numbers **`Eqs. 2.8, 2.9–2.10, A.22, A.24`** (noting `Eq. A.23` still retains $\delta u_\chi^{(S)}$, matching `2604.12032v3` Eq. 18, while `Eq. A.24` drops $\delta u_\chi^{(S)}$, matching Eq. 2.9).
   - Gómez-Valent et al. (`2604.12032v3`, *PRD* 114, 043540): updated equation citations `"Eqs. 16–17"` $\to$ exact v3/PRD equation numbers **`Eqs. 18–19`**.
   - Exact Gaia-masked conservative scale factor: corrected `2.265x` ($[-1.83, +1.14]\times 10^{-3}$) $\to$ **`2.258x`** ($1.64546/0.728633$, $[-1.82, +1.14]\times 10^{-3}$).
   - Dimensional fix in Sec. 2.3 massive-scalar velocity envelope (`m_\phi^2` $\to$ `(m_\phi/H_0)^2`), exact Julian $1/H_0 = 14.5159\,\mathrm{Gyr}$, explicit total-matter tracer dilution ($1/f_\chi$) in Sec. 5 Euler mass-drift bound, verified published journal citations for DESI DR1 (`JCAP 09 (2025) 008`) and DESI DR2 (`PRD 112, 083515 (2025)`), and added `Bedroya, Obied, Vafa & Wu (2025, arXiv:2507.03090v3)` so all 17 sources in `## Sources` are verified and cited in `SOLUTION.md`.

---

## Side-by-Side Summary: Desmond & Ferreira (`2610.24618`) vs. This Work

| Topic | Already in Desmond & Ferreira (`2610.24618`) | Added by This Work (`partial result`) | Data-Level Bound Tightened? |
|---|---|---|---|
| **Static SDSS warp bounds** | $<7.65\times 10^{-4}$ fid. ($7.29\times 10^{-4}$ masked), $<1.65\times 10^{-3}$ cons. ($\lvert\beta\rvert<0.0287$) at $\lambda_C\ge 8\,\mathrm{Mpc}\to\infty$ (Sec. V, Eq. 8, Table I). | Used unchanged as the observational baseline (`sgpub19_fid_post.npz`). | **No** (DF26 static bounds remain tightest). |
| **Rolling-scalar drag & $w_\varphi\to -1$** | Sec. VII derives $-\beta\kappa\dot\varphi\,\vec{v}_{\rm DM}$, linear ratio $[2f/3\Omega_m(1-f_b)](\kappa\dot\varphi/H)/(2\beta)$, and quotes $21\%$ as $w_\varphi\to -1$. | Replaces $21\%$ slow-roll value with exact KG first integral $+f_0 H_0 t_0 = +50.05\%$ ($2.41\times$ larger); computes Fourier $\kappa_{\rm proj}(\lambda_C)$ bracket (NL $8\,\mathrm{Mpc}$ $[0.32, 1.17]$, NL $\infty$ $[0.58, 0.80]$, lin $8\,\mathrm{Mpc}$ $[1.91, 2.45]$); extends to massive oscillating scalars ($4.0\text{--}10.7\times$ envelope, disk cutoff $\mathcal{R}_{\rm dyn}$). | **No** (drag-rescaled values are model-dependent sensitivity estimates only; BORG/halo inputs are private). |
| **Coupled quintessence ($\sqrt{3(1+w)\Omega}$) & `Gómez-Valent et al.`** | Sec. VII gives $0.10/\beta$ ($w=-0.99$), $0.30/\beta$ ($w=-0.90$), $\lvert\beta\rvert\lesssim 4\times 10^{-3}$ ($w=-0.95$), claims cancellation only near $\beta\simeq 0.2$; Table I(c) tests single static $\lvert\beta\rvert\simeq 0.03$ ($2.1\sigma$). | Tracks $\sigma = \mathrm{sgn}(\dot{m}_\chi)$ and $\kappa_{\rm proj}$; proves Branch II cancellation drops into $\lvert\beta\rvert\sim 0.01\text{--}0.05$ for small $1+w_{\phi,0}$ or $\kappa_{\rm proj}<1$ (weakening allowed coupling $2.7\text{--}4.0\times$); full ODE mapping of all 6 `2604.12032` fits shows none are globally excluded over their 68% $\beta$ & $\alpha_{\rm PR}$ posteriors. | **No** (theoretical phase-space & posterior mapping). |
| **Comparison with DESI (`Clini et al.`)** | Table I(c) & Sec. VIII disfavour DESI inferences at $1.8\text{--}3.1\sigma$ via indicative Gaussian quadrature sums. | Explicit non-Gaussian 1D static joint likelihood (ODE CMB+DESI DR2 BAO + exact `sgpub19_fid_post.npz`): confirms $\Delta\chi^2_{\rm joint}=0.000$ without Gaussian tail approximation. | **No** (static joint limits $1.09\times 10^{-3}$ fid. / $2.78\times 10^{-3}$ cons. are **weaker** than DF26 warp-only $7.65\times 10^{-4}$ / $1.65\times 10^{-3}$). |
| **Perturbations & Cosmological Euler test** | Not covered in DF26 (Sec. VIII cites `Grimm et al. 2025` $<0.07$ static limit). | Proves synchronous-gauge friction artifact in `2510.00098v2` Eqs. 2.9–2.10, A.24 (and A.23) & `2604.12032v3` Eqs. 18–19; derives Bardeen decay $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$ & Euler–Warp identity; derivative-free integral Euler estimator ($+0.023\pm 0.156$, $3.58\times$ more stable under $w_0 w_a$CDM, DESI DR1 SF+BAO update $+0.052\pm 0.168$). | **No** (theoretical correction & estimator stability upgrade; integral Euler $\sigma = 0.156$ vs. differential $0.143$). |

---

## Summary Table: Old (Live Issue `#11462` / Rev 1) vs. New (Revision 2)

| Location / Item | Live Issue `#11462` / `stale_README.md` / Rev 1 | Revision 2 (This Submission) |
|---|---|---|
| **Issue Title** | `[PC-48] Solution: Tightened dark-sector equivalence-principle bound from conformal drag, 2.41 times above a published slow-roll estimate` | `[PC-48] Partial result: First-integral conformal drag, sign-resolved coupled-quintessence warp analysis, static CMB+DESI+warp joint likelihood, and perturbation/Euler corrections` |
| **`## Claim`** | `improvement of the published record` | **`partial result`** |
| **Data-level bound status** | Live issue & README still claimed tightened bounds `<5.10e-4` / `<1.10e-3` and joint 95% bounds `<6.9e-4` / `<1.93e-3`. | Explicitly states **no data-level limit is tightened**: static joint limits `1.09e-3` / `2.78e-3` are weaker than DF26 warp-only `7.65e-4` / `1.65e-3`; all drag-rescaled values are model-dependent sensitivity estimates. |
| **Attribution to DF26 Sec. VII–VIII** | Cited "Sec. 6" only for "$21\%$"; omitted Sec. VII's drag formula, $\sqrt{3(1+w)\Omega}$ scaling, $\lvert\beta\rvert\lesssim 4\times 10^{-3}$ estimate, and Table I(c) $2\text{--}3\sigma$ disfavouring. | Explicitly opens by crediting DF26 Sec. V, Sec. VII, and Sec. VIII/Table I(c), then states exact increments; `verify.py` explicitly benchmarks and asserts every DF26 Sec. VII number. |
| **Issue Comparison Table & `PC-000048/README.md`** | Still held old v0 claims (`13–107σ`, `7.8–48σ`, `-38.1σ`, `<5.10e-4`, `<1.10e-3`, `<6.9e-4`, `<1.93e-3`). | Fully replaced with synced `README.md` and drop-in issue blocks below (zero stale claims). |
| **Primary-source equation citations** | DF26 "Sec. 6" & "Eq. (6)"; Costa "Eqs. 2.10, 2.13, 2.15, A.22"; Gómez-Valent "Eqs. 16–17"; masked factor `2.265x`. | Verified against arXiv TeX/PDF: DF26 **`Sec. VII`** & **`Eq. (7)`**; Costa `2510.00098v2` **`Eqs. 2.8, 2.9–2.10, A.22, A.24`** (`A.23` retains $\delta u_\chi$); Gómez-Valent `2604.12032v3` **`Eqs. 18–19`**; masked factor **`2.258x`**. |

---

## Drop-In Replacement Blocks for GitHub Issue `#11462`

To carry Revision 2 cleanly through to the live GitHub issue `#11462` (removing every truncated/stale v0 section while staying strictly within GitHub issue field character limits), replace the corresponding sections of the issue body with the exact blocks below (and update the `### Materials` link to the new commit containing the updated `PC-000048/README.md` and `PC-000048/submission/*`):

### Drop-in for `### Which open part does this address?` ($\le 1500$ chars)

```markdown
PC-000048 tests dark-matter vs. baryon Weak Equivalence Principle violation across galactic and cosmological scales (including evolving/screened regimes).

**No data-level upper limit is tightened:** Desmond & Ferreira (`2610.24618`) static warp limits (`<7.65e-4` fid. / `<1.65e-3` cons.) remain tightest; our static CMB+DESI DR2 BAO+warp joint limits (`1.09e-3` / `2.78e-3`) are weaker. This `partial result` adds four verified increments on `2610.24618` (Sec. VII–VIII), 2025–2026 analyses, and `#7455`:

1. **Flat-potential drag & oscillating scalars:** Replaces Sec. VII's 21% slow-roll $w_\varphi\to -1$ ratio with the KG first integral $+f_0 H_0 t_0=+50.05\%$ (2.41x), brackets Fourier $\kappa_{\rm proj}$ (NL 8 Mpc `[0.32, 1.17]` sensitivity estimates), and extends drag to oscillating scalars with disk cutoff $\mathcal{R}_{\rm dyn}$.
2. **Sign-resolved coupled quintessence:** Shows Branch II ($\dot m_\chi>0$) cancellation shifts from $\beta\simeq 0.2$ into $|\beta|\sim 0.01$–$0.05$ for small $1+w_{\phi,0}$ or $\kappa_{\rm proj}<1$, and maps all 6 `2604.12032v3` posteriors.
3. **Non-Gaussian static joint likelihood:** Combines ODE CMB+DESI DR2 BAO with `sgpub19_fid_post.npz` without tail extrapolation.
4. **Perturbations & Euler test:** Proves the synchronous QSA friction artifact in `2510.00098v2` (Eqs. 2.9–2.10, A.23–A.24) & `2604.12032v3` (Eqs. 18–19), derives Bardeen decay & Euler–Warp identity, and upgrades `2502.12843` with an integral estimator + DESI DR1/DR2.
```

### Drop-in for `### Earlier submissions this builds on` ($\le 2500$ chars)

```markdown
Earlier issues: #7455.

**Empirical status:** No data-level upper limit is tightened. DF26 (`2610.24618`) static warp limits (`<7.65e-4` fid., `<7.29e-4` masked, `<1.65e-3` cons.) remain tightest; static joint limits (`<1.09e-3`/`<2.78e-3`) are weaker; drag-rescaled numbers are sensitivity estimates.

| Study | Published Record | Incremental Contribution |
|---|---|---|
| **DF26** `2610.24618` | Static warps `<7.65e-4`/`<1.65e-3`. Sec. VII: $-\beta\kappa\dot\varphi\vec{v}_{\rm DM}$, $\sqrt{3(1+w)\Omega}$ (`0.10/b`, `0.30/b`, `|b|<=4e-3` at $w=-0.95$), 21% slow-roll, $\beta\simeq 0.2$ cancel. Table I(c): DESI 1.8–3.1σ. | **No data-level tightening.** KG first integral $+50.05\%$ (2.41x); NL8 $\kappa_{\rm proj}\in[0.32,1.17]$ estimates (`(4.83-6.59)e-4`/`(1.04-1.42)e-3`); Branch II cancel enters $|\beta|\sim 0.01$–$0.05$ (2.7–4.0x wider). |
| **Clini26** `2609.17423` | DR2 BAO `0.0037±0.0015` ($\Delta\chi^2=-4.7$); FS+DR2 `0.0043±0.0014` (2.2–3.1σ vs. DF26). | Non-Gaussian static joint likelihood (ODE + `sgpub19_fid_post.npz`): $\Delta\chi^2_{\rm joint}=0.000$; static joint 95% limits (`1.09e-3`/`2.78e-3`; `1.49e-3`/`3.49e-3` FS+DR2) weaker than warp-only. |
| **GV26** `2604.12032v3` | 6 CDE fits: 68% $|\beta|\approx 0.030$–$0.036$ (0.89–1.94σ); Eqs. 18–19 damp friction by $y_k$. | Full ODE mapping: drag breaks $\beta\leftrightarrow -\beta$ symmetry, all 6 best-fits `>1.65e-3`, **none globally excluded** over 68% $\beta$ & $\alpha_{\rm PR}$ (`CDE_PR` $\beta<0$ hits Branch II blind spot). Fixes Eqs. 18–19. |
| **Bottaro25** `2407.18252` | Oscillating scalar cosmology (DF26 Fig. 1: `7e-4` at 45 Mpc, `9.8e-4` at 8 Mpc). | Oscillating drag: 4.0–10.7x envelope (15–4450 Mpc), sign flip at $m_\phi/H_0\in[1.5,4.5]$, disk cutoff $\mathcal{R}_{\rm dyn}$ (<5 Mpc). |
| **Costa26** `2510.00098v2` | Massless $\Phi_B$ cancel; Eqs. 2.9–2.10, A.24 damp friction by $y_k$ (`A.23` keeps $\delta u_\chi$). | $10^{-12}$ proof of synchronous QSA artifact; Bardeen decay $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$ & Euler–Warp identity. |
| **Grimm25** `2502.12843` | Spline Euler: $\Gamma=-0.07\pm 0.14$ (Planck $\Lambda$CDM). | Integral Euler: $w_2=-0.238$; $+0.023\pm 0.156$ (3.58x more stable under DESI DR2 $w_0w_a$); DESI DR1 SF+BAO $+0.052\pm 0.168$; $\theta(0.54)\in[-0.399,+0.344]$ DM ($[-0.473,+0.408]$ matter). |
| **`#7455`** | Fixed-bg Yukawa ODEs; no data. | Adds scalar dynamics, friction $\theta$, $f_\phi$, Bardeen decay, and real likelihoods. |
```

### Drop-in for `### Result` ($\le 3500$ chars)

```markdown
Incremental refinement (`partial result`) building on **Desmond & Ferreira (`2610.24618`, DF26)**, 2025–2026 studies (`2502.12843`, `2510.00098v2`, `2604.12032v3`, `2609.17423`), and `#7455`.

**Baseline in `2610.24618` and empirical status:**
- DF26 (Sec. V, Eq. 8, Table I) set the tightest long-range fifth-force bounds (3968 SDSS disks, $\lambda_C\ge 8$ Mpc): `<7.65e-4` fid. (`7.29e-4` masked), `<1.65e-3` cons. ($|\beta|<0.0287$). **Sec. VII** gives $-\beta\kappa\dot\varphi\vec{v}_{\rm DM}$, $\sqrt{3(1+w)\Omega}$ scaling (`0.10/b`, `0.30/b`, `|b|<=4e-3` at $w=-0.95$), and 21% slow-roll ($w\to -1$). **Sec. VIII / Table I(c)** disfavour cosmological couplings at 1.8–3.1σ.
- **No data-level upper limit is tightened.** Static joint CMB+DESI DR2 BAO+warp 95% limits (`1.09e-3` fid./`2.78e-3` cons.) are **weaker** (1.43x/1.69x) than DF26 warp-only. Drag-rescaled numbers are **sensitivity estimates** (BORG/halo inputs private; `10.5281/zenodo.23343105`).

**What this work adds beyond `2610.24618` Sec. VII–VIII:**
1. **KG first-integral drag (2.41x above Sec. VII), $\kappa_{\rm proj}$, & oscillating scalars:** Integrating $\frac{d}{dt}(a^3\dot\phi)=-\beta M_{\rm Pl}^{-1}a^3\bar\rho_\chi$ ($V=\Lambda$) yields $\mathbf{a}_{\rm drag}/\mathbf{a}_5=+f_0 H_0 t_0=+0.5005$ (0.485–0.508 for $\Omega_{m,0}\in[0.28,0.33]$), **2.41x** Sec. VII's 21% slow-roll. $\kappa_{\rm proj}=1$ holds only for lin $\infty$; lin 8 Mpc: 1.91–2.45; NL 8 Mpc `[0.32,1.17]` (estimates `(4.83-6.59)e-4`/`(1.04-1.42)e-3`); NL $\infty$ `[0.58,0.80]`. For $V=\frac{1}{2}m_\phi^2\phi^2+\Lambda$ (`2407.18252`), drag envelopes reach 4.0–10.7x (15–4450 Mpc), reverse sign at $m_\phi/H_0\in[1.5,4.5]$, and cut off as $\mathcal{R}_{\rm dyn}\propto(m_\phi\tau_{\rm dyn})^{-2}$ (<5 Mpc).
2. **Sign-resolved quintessence & `2604.12032v3`:** $\alpha_{\rm eff}^{\rm warp}=2\beta^2-\sigma\kappa_{\rm proj}|\beta|C_{\rm drag}\sqrt{1+w_{\phi,0}}$ ($C_{\rm drag}\simeq 1.902$, $\sigma=\mathrm{sgn}(\dot m_\chi)$) reproduces Sec. VII while proving Branch II ($\sigma=+1$) cancellation enters $|\beta|\sim 0.01$–$0.05$ for small $1+w_{\phi,0}$ or $\kappa_{\rm proj}<1$ (2.7–4.0x wider cons. range, up to `4.50-6.54e-3`). ODE mapping of all 6 `2604.12032v3` fits breaks $\beta\leftrightarrow -\beta$ symmetry (all 6 best-fits `>1.65e-3`), **but none are globally excluded** over 68% $\beta$ & $\alpha_{\rm PR}$ (`DES: CDE_const` stays below across NL8; `CDE_PR` $\beta<0$ hits Branch II blind spot at mean $\beta=-0.030,-0.036$).
3. **Non-Gaussian static joint likelihood:** ODE CMB+DESI DR2 BAO (`0.00424±0.00181`, $\Delta\chi^2=-4.57$) + `sgpub19_fid_post.npz` confirms without tail extrapolation that static warps collapse DESI's preference ($\Delta\chi^2_{\rm joint}=0.000$), giving weaker static joint limits (`<1.09e-3`/`<2.78e-3`; `<1.49e-3`/`<3.49e-3` Clini FS+DR2).
4. **Perturbation fix & integral Euler test:** Proves ($10^{-12}$) vs. relativistic ODEs that $y_k$ on friction in `2510.00098v2` (Eqs. 2.9–2.10, A.24; A.23 keeps $\delta u_\chi$) & `2604.12032v3` (Eqs. 18–19) is a synchronous QSA artifact (`CLASS` unaffected); derives Bardeen decay $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$ & $\Gamma_{\rm dm}^{\rm Euler}(0)=f_\chi\alpha_{\rm eff}^{\rm warp}(0)$; upgrades `2502.12843` to an integral estimator ($\Gamma=+0.023\pm 0.156$ vs. $-0.070\pm 0.143$, $w_2=-0.238$; 3.58x stabler under DESI DR2 $w_0w_a$; DESI DR1 SF+BAO $+0.052\pm 0.168$; $\theta(0.54)\in[-0.399,+0.344]$ DM / $[-0.473,+0.408]$ matter).
```

### Drop-in for `### Claim`

```markdown
partial result
```

### Drop-in for `### Sources used` ($\le 3000$ chars)

```markdown
1. Hu & Sugiyama (1996), ApJ 471, 542, `arXiv:astro-ph/9510117`
2. Eisenstein & Hu (1998), ApJ 496, 605, `arXiv:astro-ph/9709112`
3. Kesden & Kamionkowski (2006), PRL 97, 131303, `arXiv:astro-ph/0606566`
4. Creminelli et al. (2014), JCAP 06 (2014) 009, `arXiv:1312.6074`
5. Mohapi, Hees & Larena (2016), JCAP 03 (2016) 032, `arXiv:1510.06198`
6. Archidiacono et al. (2022), JCAP 10 (2022) 074, `arXiv:2204.08484`
7. Bottaro et al. (2024), PRL 132, 201002, `arXiv:2309.11496`
8. Bottaro et al. (2025), PRD 112, 023525, `arXiv:2407.18252`
9. DESI Collaboration (2024), *DESI 2024 V: Full-Shape*, JCAP 09 (2025) 008, `arXiv:2411.12021`
10. Grimm, Bonvin & Tutusaus (2025), Nat. Commun. 16, 9399, `arXiv:2502.12843`; Zenodo `doi:10.5281/zenodo.17078450`
11. DESI Collaboration (2025), *DESI DR2 BAO*, PRD 112, 083515 (2025), `arXiv:2503.14738`
12. Bedroya, Obied, Vafa & Wu (2025), *Evolving Dark Sector and the Dark Dimension Scenario*, `arXiv:2507.03090v3`
13. Costa et al. (2026), JCAP 06 (2026) 055, `arXiv:2510.00098v2`
14. Gómez-Valent, Zheng & Amendola (2026), PRD 114, 043540 (2026), `arXiv:2604.12032v3`
15. Clini et al. (2026), `arXiv:2609.17423`
16. Desmond & Ferreira (2026), `arXiv:2610.24618v1`; Zenodo `doi:10.5281/zenodo.23343105`; GitHub `harrydesmond/dark-fifth-force-warps`
17. Physics Commons issues `#7455` and `#11462`
```
