# Changes in Revision Round 2 of PC-000110 (Issue #11492)

This revision addresses both Revision Round 2 reviewer requests on Physics Commons issue `#11492` (Comment 4, 2026-12-29) in full, updates `SOLUTION.md`, `verify.py`, and `README.md` consistently, and supplies exact drop-in replacement text for every stale field on the `#11492` GitHub issue page and the top-level repository `PC-000110/README.md`.

---

## Response to Revision Round 2 Request 1: Withdraw "500–600x" / "Apples-to-Apples" IDE Claims, Redo $Q_1/Q_2/Q_3$ as a Stratified Analysis, and Report the Data's Negative-$\alpha$ Preference in $Q_1$

**Reviewer request:** *"Please withdraw or redo the Q1 bound and the '500-600x tighter' / 'apples-to-apples' claims (and the matching Q2/Q3 factors), because they compare your 95% fits with added CMB data (and, for Q1, an alpha >= 0 prior; for Q2/Q3, fixed w = -1) against Singh & Gahlaut's 68% free-w fits without CMB; in a rerun of your verify.py likelihood with only the rho_de >= 0 cuts removed, the best fit is alpha of about -0.0010 with a 95% interval of about [-0.0018, -0.0001] at w = -1 (about [-0.0026, -0.0002] with free w), so alpha < 0.00034 comes from the prior boundary while the data themselves prefer negative alpha, which should be reported."*

### 1. Direct Reproduction of the Reviewer's Diagnostic
Re-running `verify.py`'s DESI DR2 + compressed CMB $Q_1$ likelihood with the $\rho_{\rm de} \ge 0$ cuts removed (and using exact signed $\rho_{\rm de}(a)$ in both $H(z)$ and the early-time sound-horizon integral $H_{\rm early}(a)$; keeping `max(0, wde_z)` in $H_{\rm early}$ shifts endpoints by $<0.0001$) reproduces the reviewer's diagnostic exactly:
- **Unconstrained $Q_1$ ($w = -1$, `i`$\Lambda$`CDM`):** best fit $\hat\alpha = -0.000954$ ($\Delta\chi^2 = -4.65$ vs $\Lambda$CDM, **$2.16\sigma$ preference for $\alpha < 0$**), 68% CI $[-0.001389, -0.000515]$ (half-width $0.000437$), **95% CI $[-0.001803, -0.000088]$** (half-width $0.000857$). (With early clipping retained: $\hat\alpha = -0.000925$, 95% CI $[-0.001745, -0.000086]$.) At the best fit, $\rho_{\rm de}(z)$ crosses zero at $z_* = 13.41$ and turns negative at higher redshift.
- **Unconstrained $Q_1$ (free $w$, `i`$w$`CDM`):** best fit $\hat\alpha = -0.001362$, $\hat w = -0.9503$ ($\Delta\chi^2 = -5.65$ vs $\Lambda$CDM; $\chi^2(0) - \chi^2_{\rm bf} = +5.24$, **$2.29\sigma$ preference for $\alpha < 0$**), 68% CI $[-0.001978, -0.000760]$ (half-width $0.000609$), **95% CI $[-0.002586, -0.000192]$** (half-width $0.001197$). (Coupling total matter $\rho_m$ as in Singh & Gahlaut Eq. 9 gives $\hat\alpha = -0.001147$, 68% hw $0.000514$, 95% CI $[-0.002182, -0.000162]$, same $2.29\sigma$ preference.) At the best fit, $\rho_{\rm de}(z)$ crosses zero at $z_* = 13.22$.
- **Independent literature cross-check:** This $>2.1\sigma$ preference for $\alpha < 0$ (DM $\to$ DE) matches full-CMB (`IDECAMB` + Planck+ACT+SPT+lensing) + DESI DR2 analyses in both sign and scale: Li et al. (2026, `arXiv:2610.30784` Table II I$w$CDM2, $\alpha = -\beta_{\rm Li}/3$) find $\alpha = -0.00060^{+0.00053}_{-0.00047}$ on CMB+DESI DR2 and $-0.00100 \pm 0.00047$ ($2.1\sigma < 0$) on CMB+DESI+DES-Dovekie, and Yang et al. (2026, `arXiv:2608.21938` Table 1, $\alpha = +\delta_0/3$) find $-0.00060 \pm 0.00043$ ($1.43\sigma$) on Planck+DESI DR2 and $-0.00087 \pm 0.00040$ ($2.25\sigma < 0$) with DES-Dovekie (extending Li et al. 2024, `arXiv:2407.14934`, which obtained $\alpha = -0.00010 \pm 0.00037$ at $w=-1$ on DESI DR1+CMB+DESY5).

### 2. Withdrawal of Misleading Comparison Factors & Full Stratified Reanalysis
Every instance of `>600x tighter`, `>500x tighter apples-to-apples`, `~7x tighter` ($Q_2$), and `5x tighter` ($Q_3$) has been **withdrawn** from `SOLUTION.md`, `verify.py`, and `README.md`. Direct inspection of Singh & Gahlaut (2026, `arXiv:2609.04234` LaTeX Tables 2–3) confirmed that they used **low-$z$ background data only** (DESI DR1 BAO + 32 CC + 120 QSO, **no CMB**, free $r_d \in [100, 200]\,\mathrm{Mpc}$), **free $w \in [-2, 0]$**, **no $\rho_{\rm de} \ge 0$ cut**, and **68% CL ($1\sigma$)** marginalized intervals. In `SOLUTION.md` (Result 4, Sec. 5, Verification, Comparison) and `verify.py` (Module 5), we replaced the old fits with a **fully stratified decomposition** across all four axes:

| Model | Old Revision 1 Claim (Withdrawn) | Revised Round 2 Stratified Result (All Verified in `verify.py` Module 5) |
|---|---|---|
| **$Q_1$** ($Q=3\alpha H\rho_c$) | $\alpha < 0.00034$ ($w=-1$, "$>600\times$ tighter"), $\alpha < 0.00042$ (free $w$, "$>500\times$ tighter apples-to-apples"), masking $\alpha<0$ via hard $\rho_{\rm de}\ge 0$ cut | **No-CMB BAO-only (DR2, free $w$):** $\hat\alpha=-0.4978$, 68% $[-1.0246,-0.1514]$ (hw $0.4366$); fixed $w=-1$: $+0.0204$, 68% $[-0.0072,+0.0478]$ (hw $0.0275$). **DESI DR2+CMB unconstrained:** $w=-1$ $\hat\alpha=-0.000954$ ($2.16\sigma < 0$), 68% $[-0.001389,-0.000515]$ (hw $0.000437$), 95% $[-0.001803,-0.000088]$; free $w$ $\hat\alpha=-0.001362, w=-0.9503$ ($2.29\sigma < 0$), 68% $[-0.001978,-0.000760]$ (hw $0.000609$; $355\times$ narrower than SG26's non-CMB 68% hw $0.2165$ *purely from adding the CMB recombination lever arm $\omega_{c,{\rm rec}}/\omega_{c,0}=(1+z_*)^{-3\alpha}$*), 95% $[-0.002586,-0.000192]$. **Positivity boundary ($\alpha\ge 0$, sitting $+2.16\sigma/+2.29\sigma$ into right tail):** boundary-ref $\chi^2(\alpha)-\chi^2(0)=3.841$ gives $<0.000341$ ($w=-1$) / $<0.000421$ (free $w$); flat-prior profile-likelihood truncated Bayesian 95% (tail $<10^{-6}$) gives $<0.000456$ / $<0.000563$; Gaussian profile-likelihood Feldman–Cousins 95% ($\sigma=\mathrm{hw}_{68}$) gives $<0.000249$ / $<0.000338$ ($\sigma_{{\rm eff},0}$ check: $0.000254/0.000323$). On $\alpha\ge 0$ ($w=-1$), $r(-\infty)>2193.1$ (prof-trunc 95%; $>2932.6$ at $0.000341$) and $\Delta N_{\rm coin}\le 1.53727$ ($+0.144\%$; $+0.108\%$ at $0.000341$); free $w$ at $\alpha=0.000563$ ($w=-1.0542$) gives $\Delta N_{\rm coin}=1.45865$ ($-4.977\%$). |
| **$Q_2$** ($Q=3\beta H\rho_{\rm de}$) | $\beta\in[-0.1032,+0.0480]$ ($w=-1$, "$\sim 7\times$ tighter" vs SG26 free-$w$ 68%) | **Free $w$:** Verified exact flat background degeneracy ($\chi^2=14.9634$ constant to $<10^{-4}$ across $\beta\in[-0.2,+0.8]$ along $w+\beta=-1.0244$, 68% $[-1.0638,-0.9868]$, 95% $[-1.1031,-0.9521]$); SG26's free-$w$ $\beta$ width reflects prior-box projection, and breaking it requires perturbations. **Fixed $w=-1$:** DR2 BAO-only gives $\beta=+0.0855$, 68% $[+0.0081,+0.1596]$ (hw $0.0758$), 95% $[-0.0699,+0.2282]$; adding compressed CMB tightens by **$2.0\times$** to $\beta=-0.0244$, 68% $[-0.0638,+0.0132]$ (hw $0.0385$), 95% $[-0.1031,+0.0479]$, capping $\Delta N_{\rm coin}\le 1.85570$ ($+20.89\%$). |
| **$Q_3$** ($\rho_{\rm de}\propto\rho_c a^\xi$) | $\xi\in[2.842,3.470]$ ($w=-1$, "$5\times$ tighter" vs SG26 free-$w$ 68%); free-$w$ point $\xi=4.810, w=-0.532$ | **Fixed $w=-1$:** DR2 BAO-only gives $\xi=2.659$, 68% $[2.340,2.998]$ (hw $0.329$), 95% $[2.049,3.346]$; adding compressed CMB tightens by **$2.1\times$** to $\xi=3.134$, 68% $[2.980,3.299]$ (hw $0.160$), 95% $[2.842,3.470]$, capping $\Delta N_{\rm coin}\le 1.62056$ ($+5.57\%$). **Free $w$ (reparameterized via $\omega_{c,{\rm rec}}$ to avoid optimizer wall):** DR2 BAO-only hits $\xi=6$ prior ($>4.381$ 68%); DESI DR2+CMB gives $\xi=4.929, w=-0.523$ ($\Delta\chi^2=-7.64$), 68% $[4.050,6.202]$ (hw $1.076$, ***wider*** than SG26's prior-bounded $0.755$!), 95% $[3.420,8.182]$, where $\xi+3w=+3.360>0$ (DM$\to$DE) depletes CDM ($\Omega_{m,0}=0.0733, f_b(0)=0.705$) and shortens $\Delta N_{\rm coin}$ to $0.9342$ ($-39.1\%$; $\le 1.3465$ [$-12.3\%$] across the entire 95% CI). |

### 3. Additional Technical & Literature Improvements
- Upgraded `sound_horizon_std` and `sound_horizon_general` in `verify.py` to 64-point Gauss–Legendre quadrature ($a = a_{\rm end} t^2$), cross-checked against `scipy.integrate.quad` to `0.0e+00` (`< 1e-10`) for both standard $\Lambda$CDM and negative-$\alpha$ signed-$\rho_{\rm de}$ $Q_1$, and extended the $Q_1$ profile-likelihood truncated-posterior grid to $[0, 0.0025]$ (tail $<10^{-6}$), running end-to-end in `~151 s` (`python3 -I -W error verify.py`, exit code `0`, zero warnings).
- Added three verified, locally opened primary sources to `## Sources` (Entries 20–22, all explicitly cited in `SOLUTION.md`): Li et al. (2024, `arXiv:2407.14934`), Feldman & Cousins (1998, `arXiv:physics/9711021`), and Velten, vom Marttens & Zimdahl (2014, `arXiv:1410.2509`), and completed the 5-author citation for Yang et al. (`arXiv:2608.21938`, adding A. Paliathanasis & E. N. Saridakis).
- Tightened `## Which open part` in `SOLUTION.md` to `< 1200` characters (`1197` chars) and sized all GitHub drop-in sync blocks safely under their form limits (`Earlier submissions` `< 2200` chars, `Result` `< 3300` chars), plus embedded a verbatim `verify.py` summary block in `## Verification`.

---

## Response to Revision Round 2 Request 2: Sync All Stale Fields on GitHub Issue `#11492` and Top-Level `PC-000110/README.md`

**Reviewer request:** *"Please finish the earlier requests on the issue page itself: the title still says w=+1/3, and the 'Earlier submissions this builds on' field still says that 0 earlier submissions exist, calls Theorems 1-3 entirely new and quotes the old w_pump = +1/3 and +7/9 values, so please update these to match the revised write-up and its credit to #10945."*

Direct inspection of `https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11492` and `TianyuCodings/physics-commons-solutions/PC-000110/README.md` identified **five stale locations** that were missed when Revision Round 1 was uploaded:
1. Issue `#11492` **Title** still quoted `(w=+1/3)`.
2. Issue `#11492` **`### Which open part does this address?`** still lacked `#10945` credit, quoted `5x--600x`, and truncated mid-word at `1500` chars (`3. It quantifies the temporal observ`).
3. Issue `#11492` **`### Earlier submissions this builds on`** still said `` `0` earlier submissions exist ``, called `Theorems 1–3` "entirely new", quoted old `w_pump = +1/3` and `+7/9`, mislabeled `Fig. 4` as `Fig. 5`, quoted `>600x`, and truncated mid-word at `2524` chars.
4. Issue `#11492` **`### Result`** truncated mid-sentence at `3500` chars (`0.697302 at u=1`) and needs to reflect the revised stratified Result 4.
5. Top-level **`PC-000110/README.md`** on `TianyuCodings/physics-commons-solutions` still held the unrevised initial-submission write-up (`w_pump=+1/3`, `+7/9`, `Fig. 5`, `0` earlier submissions, `500-600x`).

Exact, verified, truncation-safe drop-in replacement text for every field is provided in the section below.

---

## Required GitHub Issue & Repository Sync

> **Action checklist for the repository/issue maintainer before posting `/recheck` on `#11492`:**
> 1. Replace the **Issue Title** on `#11492` with the exact title below.
> 2. Replace the four issue-body sections (`### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, and `### Sources used`) with the exact drop-in blocks below (all sized safely below the issue form's truncation limits: `Which open part` `< 1200` chars, `Earlier submissions` `< 2200` chars, `Result` `< 3300` chars).
> 3. Replace the stale top-level `PC-000110/README.md` in `TianyuCodings/physics-commons-solutions` with `submission/README.md`, replace `submission/{SOLUTION.md, verify.py, CHANGES.md, README.md}` with the Revision Round 2 files, regenerate `PC-000110/verify_output.txt` from `python3 -I -W error submission/verify.py`, and update the pinned commit URL in `### Materials`.

### Drop-In Replacement: Issue Title

```text
[PC-110] Solution: Locally pumped dark energy gives positive pressure (w_ex -> +1 to +1/3) at fixed particle number, with Yukawa, Bianchi, IDE, tracker, and observer-selection bounds
```

### Drop-In Replacement: `### Which open part does this address?`

```markdown
PC-110 asks whether $\Omega_{m,0}\sim\Omega_{{\rm DE},0}$ stems from a dynamical mechanism (trackers, dark-sector interactions, structure-triggered DE) or observer selection, plus testable observables separating them from $\Lambda$CDM.

Building on accepted `#10945` and 2025–2026 literature, we resolve three open sub-problems:
1. **Refutes LPDE (arXiv:2603.23473):** new Theorem 1 (fixed-$J_\phi$ virial EoS $w_{\rm ex}\in(\frac{1}{3},1)$ for $\phi_S^2$), new Theorem 3 (Bianchi conservation vs DESI DR2+CMB), and four extensions of `#10945` Theorem 3 (Theorem 2: all-$u$/$\gamma$ Yukawa trapping, Einasto PDE $\mathcal{G}(R_{200})=7.528$, $5347\times\text{--}8000\times$ energy deficit, outer repulsion).
2. **Stratified DESI DR2+CMB IDE & tracker bounds:** decomposes dataset, $w$, prior, and CL effects for $Q_1\text{--}Q_3$ (arXiv:2609.04234), audits arXiv:2610.30784, and bounds ZWS99 trackers ($\alpha<0.1200, M<16.37\,\mathrm{meV}$).
3. **Future-integrated observer-selection probabilities** (G/K/M dwarfs) and a multi-probe discriminator matrix.

*Still open:* UV origin of $\rho_{{\rm DE},0}\sim(2.3\,\mathrm{meV})^4$ and whether DESI DR2's $w_0 w_a$ hint is new physics or systematics.
```

### Drop-In Replacement: `### Earlier submissions this builds on`

```markdown
Earlier issues: `#10945` (Xiao Huang, accepted 2026-12-28, https://github.com/OpenRSI-Foundation/physics-commons/issues/10945).

- **Credit to `#10945`:** `#10945` established six certified theorems across ZWS99 trackers, uncoupled LPDE, LPDE Yukawa/App. B (Theorem 3), IDE positivity/SG26 audit (Theorem 4), Weinberg's bound & $z\in[0,10]$ MD14 SFR windows (Theorem 5), and primary-source errata. We credit `#10945` Theorem 3 for overlapping parts of our **Theorem 2**: (a) the closed-form top-hat Yukawa solution and large-$u$ shell equipartition ($E_{\rm tot}/E_0\to\frac{3}{2u}$); (b) the Eq. (B13) $r_s^3\to r_\chi^3$ error giving conditional $\mathcal{G}(R_{200})=2\eta=10$ inside $R_{200}$ (plus Eq. B19–B20 and Fig. 4 checks); and (c) the unit summed-volume radius $R_{V_{\rm sum}=1}/R_{200}=f_V(0)^{-1/3}$ ($10.3635$ in `#10945`, $10.33$ here; $f_{V,\chi}\approx 7.2$ at $20 R_{200}$), plus `#10945`'s scale-tuning exponent $(\alpha+4)/3$ and $z\in[0,10]$ MD14 proxy.
- **New beyond `#10945` and 2025–2026 literature:**
  1. *Theorem 1 (new):* Virial & fixed-$J_\phi$ ($J_\phi\propto a^{-3}$) EoS obstruction for Contaldi & Pieroni (PRD 114, 063546, 2026; arXiv:2603.23473): $w_{\rm ex}\in(\frac{1}{3},1)$ for $\phi_S^2$ ($+1$ weak to $+\frac{1}{3}$ quartic-dominated), $\in(\frac{7}{9},\frac{7}{3})$ for $(\nabla_{\rm phys}\phi)^2$, FRW ODEs, two-field $\gamma\ge 1$, and axion/$P(X)$/plateau checks.
  2. *Theorem 2 (four extensions of `#10945` Thm. 3):* all-$u$/$\gamma\ge 1$ trapping ($V_{\rm in}/V_{\rm tot}\to 1$ as $\lambda_\chi\gg R_{200}$), Einasto Yukawa PDE ($\mathcal{G}(R_{200})=7.528$), $5347\times\text{--}8000\times$ energy deficit & Fig. 4 diagnosis, and outer repulsion $M_{\rm bg}/(2E_{\chi,h})=0.230 f_{V,\chi}<0.23$.
  3. *Theorem 3 (new):* Bianchi conservation ($-Q=-\dot{\bar\rho}_\chi$) in LPDE vs DESI DR2+CMB ($\Delta\chi^2=-6.09\to +13.04$ at $p_\chi=0.50$).
  4. *Results 4–6 (new):* Stratified DESI DR2 BAO-only vs +CMB IDE audit (arXiv:2609.04234, arXiv:2610.30784, arXiv:2608.21938), DESI DR2+CMB ZWS99 tracker bounds, future-integrated habitable-window probabilities, and discriminator matrix.
```

### Drop-In Replacement: `### Result`

```markdown
Six quantitative results on $\Omega_{m,0}\sim\Omega_{{\rm DE},0}$, crediting `#10945` where Thm. 2 & Results 4–6 build on it (`submission/SOLUTION.md`):

1. **Theorem 1 — Virial & Fixed-$J_\phi$ EoS for LPDE (arXiv:2603.23473; new):** Under Eqs. (1), (6), (8) ($c_2\ge c_1^2\mu^2/m_\chi^2$), virial identities force $\langle p\rangle>0$ for $F=\phi^k$ ($k>1$). Subtracting conserved $m_\phi J_\phi\propto a^{-3}$ (*not* $m_\phi^2\langle\phi^2\rangle$, drifting $+46\text{--}132\%$ in FRW) gives $w_{\rm ex}(J_\phi)=\frac{d\ln\Delta\rho}{d\ln J_\phi}-1\in(\frac{k-1}{k+1},k-1)$: for $\phi_S^2$, $w_{\rm ex}\in(\frac{1}{3},1)$ ($+0.9999$ weak, $+0.4079$ at $\eta_J=3.773$, $+0.3408$ strong; 1f/2f FRW). Fixed-$J_\phi$: axion $+0.993\text{--}0.305$; $(\nabla\phi)^2$ $\frac{7}{3}w_{\rm ex}^{k=2}\in(\frac{7}{9},\frac{7}{3})$; $P(X)$ fails both signs.
2. **Theorem 2 — Yukawa Localization & App. B (extending `#10945` Thm. 3):** Crediting `#10945` for top-hat Yukawa, Eq. (B13) $r_s^3\to r_\chi^3$ ($\mathcal{G}=2\eta=10$), and unit summed-volume radius ($10.36/10.33$), we add: (i) all-$u$/$\gamma\ge 1$ trapping ($V_{\rm in}/V_{\rm tot}>\frac{1}{2}$, $\to 1$ as $\lambda_\chi\gg R_{200}$), (ii) Einasto PDE $\mathcal{G}(R_{200})=7.528$, (iii) $5347\text{--}8000\times$ Fig. 4 deficit ($\mathcal{G}_{\rm stretched}=6.68\text{--}10.00$), (iv) outer repulsion $M_{\rm bg}/(2E_{\chi,h})=0.230 f_{V,\chi}<0.23$.
3. **Theorem 3 — Bianchi Conservation in LPDE (new):** Restoring $-Q=-\dot{\bar\rho}_\chi$ shifts $p_\chi=0.50$ on DESI DR2+CMB from $\Delta\chi^2=-6.09$ ($w_0=-0.829$) to $+13.04$ ($w_0=-0.999$; $+10.03$ self-consistent HMF; $\ge +6.33$ over $M_{\min}$); $p_\chi\le 0.20$ gives $\Omega_m^{\rm true}(0)=0.375\text{--}0.419$ ($S_8^{\rm est}=0.91\text{--}0.95$).
4. **Result 4 — Stratified IDE Audit (arXiv:2609.04234, 2610.30784, 2608.21938, `#10945`):** (a) Unconstrained $Q_1$ on DESI DR2+CMB **prefers $\alpha<0$** ($>2.1\sigma$: $w=-1$ $\hat\alpha=-0.00095$, 95% $[-0.00180,-0.00009]$; free $w$ $\hat\alpha=-0.00136$, 95% $[-0.00259,-0.00019]$, $\rho_{\rm de}=0$ at $z_*\approx 13$, matching Li+26/Yang+26); $\alpha\ge 0$ boundary limits: bdy $\Delta\chi^2=3.84$ $<0.00034/0.00042$, prof-trunc Bayes $<0.00046/0.00056$, Gauss-FC $<0.00025/0.00034$ ($\Delta N_{\rm coin}\le +0.14\%$). (b) Free-$w$ $Q_2$ is exact-degenerate ($w+\beta=-1.024$); $w=-1$ gives $\beta\in[-0.103,+0.048]$ ($+20.9\%$). (c) $w=-1$ $Q_3$: $\xi\in[2.84,3.47]$ ($+5.6\%$); free-$w$: $\xi=4.93$ (68% $[4.05,6.20]$, *wider* than SG26), collapsing $\Omega_{m,0}=0.073, f_b=0.71$ and $\Delta N_{\rm coin}$ ($-39\%$). (d) Li+26 I$w$CDM1/3: CDM-frame $\Omega_{m,\rm com}\sigma_8$ $+4\text{--}6\%$ vs $\Lambda$CDM, DE-frame $f_{\rm vel}\sigma_8$ $-24\text{--}33\%$, $f_b=0.078\text{--}0.080$, $w\le -1.51$, I$w$CDM3 DE collapses ($\Delta N_{\rm coin}=2.32$).
5. **Result 5 — ZWS99 Trackers:** DESI DR2+CMB 95% $\alpha<0.1200$ ($M<16.37\,\mathrm{meV}, +4.62\%$); $\alpha=2$ ($16.5\sigma$), $M=1\,\mathrm{GeV}$ ($19.1\sigma$), exp-inverse ($16.4\sigma$) excluded; $\Gamma>1\Rightarrow w_a>0$.
6. **Result 6 — Observer Selection:** $P(0.1\le r_{\Lambda m}\le 10\mid\Lambda_{\rm obs})=91.0\%$ (MD14) / $32.4\%$ (Sorini+24) for G-dwarfs vs $1.1\%/0.4\%$ for late M-dwarfs (amplitude $0.5\%$), plus discriminator matrix.
```

### Additional Issue Sync Note: `### Sources used`
Replace `### Sources used` on `#11492` with the complete 22-item `## Sources` list from `submission/SOLUTION.md` (which adds accepted issue `#10945`, Li et al. 2024 `arXiv:2407.14934`, Feldman & Cousins 1998 `arXiv:physics/9711021`, and Velten et al. 2014 `arXiv:1410.2509`, and removes two uncited arXiv entries from the initial submission).

---

## Summary of Earlier Revision Round 1 Changes (Retained)

1. **Theorem 1 fixed-particle-number EoS revision:** Replaced the old $m_\phi^2\langle\phi^2\rangle$ amplitude split ($w_{\rm pump}=\frac{k-1}{k+1}$, $+\frac{1}{3}$ for $k=2$, $+\frac{7}{9}$ for spatial gradients) with the exact adiabatic-invariant excess EoS $w_{\rm ex}(J_\phi)=\langle p\rangle/(\langle\rho\rangle-m_\phi J_\phi)=d\ln\Delta\rho/d\ln J_\phi - 1$ ($w_{\rm ex}\in(\frac{1}{3},1)$ for $k=2$, $\in(\frac{7}{9},\frac{7}{3})$ for spatial gradients, exact elliptic curve, 1-field/2-field expanding-FRW ODEs, and rechecked axion/$P(X)$/plateau operators).
2. **Accepted `#10945` citation & attribution:** Removed the false `0` earlier submissions claim, explicitly credited `#10945` Theorem 3 for overlapping elements in Theorem 2 (and Theorems 1/4/5 where partially overlapping in Results 4–6), and delineated all new contributions beyond `#10945`.
3. **Figure label & source hygiene:** Corrected `Fig. 5` $\to$ `Fig. 4` for Contaldi & Pieroni (`arXiv:2603.23473v1`, p. 14) and removed uncited references.
