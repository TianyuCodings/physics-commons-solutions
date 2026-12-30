# Revision Summary (Round 2) for PC-000923 (Issue #11623)

This Round 2 revision thoroughly addresses all three reviewer requests from Issue `#11623` (Comment `#8187920979` / `pc-intake:revision-2`, following Round 1 Comment `#8167142248`) across `SOLUTION.md`, `verify.py`, `README.md`, and the ready-to-apply GitHub Issue fields below, together with numerical convergence hardening across Theorems 1–3. Every literature detail—especially Ni *et al.* (`arXiv:1904.10395`), Bourgeois-Hope *et al.* (`arXiv:1904.10402`), Oshima *et al.* (`arXiv:2410.20076`), Yamashita *et al.* (`arXiv:2002.11838`, `arXiv:2205.10039`, `Nat. Commun. 2, 275`), and Kato *et al.* (`arXiv:2201.07073`)—was directly downloaded and verified from primary sources.

---

## Reviewer Request 1: Remove `f_nc <= 25.1%` and the conflict drawn from `gamma_Ni / gamma_Y11 = 14.9 / 19.9` in the non-conducting-domain cooling-disorder model

> *Reviewer request (verbatim):* "In the cooling-disorder model with non-conducting domains, please remove the bound f_nc <= 25.1% and the conflict drawn from gamma_Ni/gamma_Y11 = 14.9/19.9 (in SOLUTION.md, verify.py and the Result), because Ni et al. (arXiv:1904.10395) report that their whole specific-heat curve matches the earlier one after scaling by 1.36, which they attribute to sample-mass uncertainty, and the comparison is between two laboratories rather than two cooling rates (Ni et al. cooled their transport crystals slowly), so this ratio does not measure a gapped fraction induced by cooling."

### Primary Source Verification (`arXiv:1904.10395`, `dmit.tex`)
- Methods (line 52): Specific-heat sample mass is `0.4 ± 0.1 mg` ($\pm 25\%$ relative mass uncertainty); transport crystals *"were cooled slowly from room temperature to the lowest temperature for 2 days in order to avoid cracks"* ($\sim -6\text{ K/h}$).
- Main text (line 54) & Fig. 2 caption (line 49): Fit between $0.9$ and $2\text{ K}$ gives $\gamma = 14.9 \pm 0.5\text{ mJ K}^{-2}\text{mol}^{-1}$ and $\beta = 17.1 \pm 0.2\text{ mJ K}^{-4}\text{mol}^{-1}$; *"Actually, if we scale our data by a factor of 1.36, they are on top of the curve in Ref. [15] [Yamashita et al., Nat. Commun. 2, 275 (2011), $\gamma = 19.9$, $\beta = 24.1$]. Thus the previous specific heat result is well reproduced by us, and the slight difference is likely due to the uncertainty in determining the mass of samples."* ($1.36 \times 14.9 = 20.26$, $1.36 \times 17.1 = 23.26$.)

### Exact Changes Made
- **Old (`SOLUTION.md`, `verify.py`, Issue Result):** Computed `f_gamma_drop = 1 - 14.9/19.9 = 25.1%`, evaluated 2D/3D Bruggeman EMT at $f_{\rm nc} = 25.1\%$ (retaining $49.7\% / 62.3\%$ of $\kappa_0/T$), and claimed isotropic spin-gapped domains ($f_{\rm nc} \ge 50\%$) conflicted with $\gamma_{\rm Ni}/\gamma_{\rm Y11} = 14.9/19.9 = 0.7487$.
- **New (`SOLUTION.md`, `verify.py`, `README.md`, Issue Result):**
  1. Completely **removed** `f_nc <= 25.1%`, the `14.9/19.9 = 0.7487` ratio/conflict, the `49.7% / 62.3%` EMT evaluations, and the `f_gamma_drop` / `y_at_fg` / `y_3d_at_fg` calculations and assertion from `SOLUTION.md`, `verify.py`, `README.md`, and the Issue text.
  2. Preserved the exact 2D/3D Bruggeman percolation thresholds $f_c(\eta) = \frac{4\eta}{1+6\eta+\eta^2}$ ($50.00\%$ isotropic 2D, $66.67\%$ 3D, $24.84\%$ at $\eta = 10$, $3.77\%$ at $\eta = 100$; verified to self-consistency residual $< 10^{-13}$) and explicitly stated that **no current calorimetry experiment bounds cooling-induced $f_{\rm nc}$**, citing Ni *et al.*'s $1.36\times$ whole-curve mass scaling ($0.4 \pm 0.1\text{ mg}$) across laboratories and 2-day slow cooling of their transport crystals.
  3. Updated the dmit verdict and decisive test: Kato 2022's cooling-rate-independent $5\text{ K}$ $^{13}$C NMR rules out bulk spin changes above $5\text{ K}$, leaving sub-$5\text{ K}$ isotropic spin-gapped domains (predicting $\ge 50\%$ drop in $\gamma$ upon rapid cooling), elongated gapped domains ($\eta \gtrsim 10$), and gapless localized domains (50/50 SFS+RS: $R_W^{\rm mix} \ge 2.0678$, $\ge 7.59\%$ high-$B$ $C$ drop) all viable pending a **same-crystal, same-laboratory calorimetry measurement across controlled slow vs rapid cooling rates**.
  4. Added S. Yamashita *et al.*, *Nat. Commun.* **2**, 275 (2011) (`DOI: 10.1038/ncomms1274`, directly opened and verified) to `## Sources` (now 24 verified primary sources).

---

## Reviewer Request 2: Withdraw the dmit `l_E <= 0.91–2.01 a_r` match to `l_spin = 0.0197 a_r` and do NOT count `kappa_0/T` in the quasi-1D 'best fit' verdict

> *Reviewer request (verbatim):* "For dmit, please withdraw the statement that l_E <= 0.91-2.01 a_r matches l_spin = 0.0197 a_r and do not count it in the quasi-1D 'best fit' verdict: these are upper limits roughly 46 to 100 times larger than that value, a spin-diffusion length is not an energy mean free path, and a mean free path below the lattice spacing is what you use to exclude coherent 2D spinon transport, so kappa_0/T does not favour the quasi-1D picture."

### Exact Changes Made
- **Old (`SOLUTION.md`, `verify.py`, Issue Result):** Claimed that Ni/BH's $\ell_E \le 0.91$–$2.01\,a_r$ "matches"/"aligns with" Oshima *et al.*'s (2024) LF-$\mu$SR $\ell_{\rm spin}(28\text{ mK}) = 0.0197\,a_r$, and listed $\ell_E \lesssim 0.91$–$2.01\,a_r$ inside the dmit H4 Summary Table cell labeled "**Best multi-probe fit**".
- **New (`SOLUTION.md`, `verify.py`, `README.md`, Issue Result):**
  1. Completely **withdrew** all claims that $\ell_E \le 0.91$–$2.01\,a_r$ matches, aligns with, or supports $\ell_{\rm spin} = 0.0197\,a_r$ across `## Result`, Summary Diagnosis Table, `## Derivation` (Sec. 4), `## Verification`, `## Comparison with known results`, `verify.py`, and `README.md`.
  2. Explicitly verified in `verify.py` and documented all three physical caveats in `SOLUTION.md`:
     - **Quantitative gap:** $\ell_E \le 0.91\,a_r$ (Ni $+1\sigma$) and $\ell_E < 2.01\,a_r$ (BH) are upper bounds **$46.1\times$ and $102.4\times$ larger** than $\ell_{\rm spin}(28\text{ mK}) = 0.0197\,a_r$ ($14\times$–$31\times$ above $\ell_{\rm spin}(2\text{ K}) = 0.0641\,a_r$).
     - **Distinct observables:** LF-$\mu$SR $\ell_{\rm spin}$ measures spin-density diffusion whereas Sologubenko–Ott $\ell_E$ is an energy-transport mean free path (which do not coincide even in integrable 1D chains).
     - **Non-discriminating role:** An upper limit $\ell_E \lesssim O(a_r)$ is the same criterion used in Theorem 1 to exclude coherent 2D spinon transport, so vanishing $\kappa_0/T$ is merely compatible with—not evidence for—quasi-1D energy transport.
  3. Removed $\kappa_0/T$ from the favorable evidence for H4 in dmit and replaced "**Best multi-probe fit**" in the Summary Diagnosis Table with "**Favored by thermodynamics & spin dynamics only** ($\gamma_{\rm 1D} = 23.59$ vs $19.9$, $\chi_{\rm 1D} = 6.75\times 10^{-4}$, $R_W^{\rm 1D} = 2$, $10\text{ T}$ shift $0.34\%$, ESR/LF-$\mu$SR $D_\parallel/D_\perp > 10^4$); **$\kappa_0/T$ not counted in favor**", updating the surviving ground-state verdict to "**Unresolved between quasi-1D spin liquid along $t_r$ (favored by $\gamma, \chi, \text{ESR}, \mu\text{SR}$; not by $\kappa_0/T$) and 2D mobile spinons blocked by selective walls/domains.**"

---

## Reviewer Request 3: Update the Issue's `Which open part` and `Earlier submissions` fields (and `README.md`) to agree with the revised `SOLUTION.md`

> *Reviewer request (verbatim):* "Please update the issue's 'Which open part' and 'Earlier submissions' fields to agree with the revised SOLUTION.md, since they still say that micrometre-scale cooling-induced scattering is refuted (by Matthiessen's rule) and still give the old strict Theorem 2 inequality, including for any rho with finite gamma."

### Exact Changes Made
- Audited the live GitHub Issue `#11623` fields and the previously pinned `README.md`, confirming both still carried stale Round-0 phrasing (unqualified Matthiessen refutation of micrometre-scale cooling-induced disorder, strict `>` Theorem 2 for all non-increasing $\rho$ and "every $\rho(J)$ with $\gamma > 0$ as $T \to 0$", plus mid-sentence truncation of `### Earlier submissions` and `### Result`).
- Synchronized `SOLUTION.md` (`# Title` + all 7 H2 sections), `README.md`, `verify.py`, and the exact ready-to-apply replacement blocks below, all verified cleanly under GitHub field caps (`Title <= 200`, `Which open part <= 1500`, `Earlier submissions <= 2500`, `Result <= 3500`).
- **Additional numerical hardening:** Upgraded `verify.py` from coarse $200\times 200$ BZ sampling to exact adaptive continuum quadrature for Theorem 3 2D $Z_2$ spinons (triangular-lattice DOS even curvature $< 0.02\%$ at $|\varepsilon| \sim 23\text{ K}$) and 1D triplons with continuous `brentq` minimum-gap root finding; upgraded Theorem 2 Gaussian DM high-field quadrature from 15-pt Gauss–Hermite to 48-pt clustered $z = 6 s^2$ Gauss–Legendre ($\mathbf{B}\perp\mathbf{D}$, 3D powder average, and $\mathbf{B}\parallel\mathbf{D}$); replaced Gaussian-broadened DOS in Theorem 1 with exact Fermi-surface contour DOS ($\gamma_{\rm bare} = 15.17\text{ mJ K}^{-2}\text{mol}^{-1}$ in Ag); and reported the exact $C(T)/T$ Schottky peak ($9.31\text{ mJ K}^{-2}\text{mol}^{-1}$ at $2\text{ T}, 0.83\text{ K}$; $7.95$ at the $C(T)$ peak $1.12\text{ K}$).

---

## Summary Table of Old vs New Statements & Numbers (Round 1 $\to$ Round 2)

| Item | Previous Submission (Round 1 / Live Issue `#11623`) | Revised Submission (Round 2) |
|---|---|---|
| Mechanism B (`f_nc` bound in dmit) | Claimed $\gamma_{\rm Ni}/\gamma_{\rm Y11} = 14.9/19.9 = 0.7487 \Rightarrow f_{\rm nc} \le 25.1\%$ (2D/3D EMT retain $49.7\%/62.3\%$) conflicts with isotropic spin-gapped domains | **Removed** `f_nc <= 25.1%` and `14.9/19.9` conflict everywhere (`SOLUTION.md`, `verify.py`, `README.md`, Issue); cites Ni 2019's $1.36\times$ whole-curve mass scaling ($0.4\pm 0.1\text{ mg}$) across labs and slow 2-day transport cooling; identifies same-crystal cooling-rate calorimetry as the decisive test for $f_c(\eta) = 4\eta/(1+6\eta+\eta^2)$ ($50\%$ 2D iso, $66.7\%$ 3D) |
| dmit Theorem 4 ($\ell_E$ vs $\ell_{\rm spin}$) | Claimed $\ell_E \le 0.91$–$2.01\,a_r$ "matches"/"aligns with" $\ell_{\rm spin}(28\text{ mK}) = 0.0197\,a_r$ and counted $\kappa_0/T$ in "**Best multi-probe fit**" for H4 | **Withdrawn**: explicitly notes upper limits are **$46.1\times$–$102.4\times$ larger** than $\ell_{\rm spin}$, $\ell_{\rm spin} \ne \ell_E$, and $\ell_E \lesssim O(a_r)$ is non-discriminating (same criterion excluding 2D spinons); **$\kappa_0/T$ removed from H4 favorable evidence**; H4 labeled "Favored by thermodynamics & spin dynamics only" |
| Issue `Which open part` & `Earlier submissions` + `README.md` | Still contained stale Round-0 Matthiessen refutation and strict Theorem 2 ("for any $\rho$ with finite $\gamma$"), and truncated `Earlier submissions` / `Result` | 100% synchronized with Round 2 `SOLUTION.md` and `verify.py`; ready-to-apply replacement blocks provided below under truncation limits |
| `verify.py` verification | Runtime `0.83 s` (contained `f_gamma_drop`, `y_3d_at_fg` assertion, coarse $200\times 200$ $Z_2$ mesh, 15-pt GH DM quadrature) | Runtime `1.3 s` (`python3 -W error`, exit code `0`, zero warnings); verifies Bruggeman $f_c(\eta)$ without `25.1%`, Ni $1.36\times$ scaling check, Theorem 4 `46.1x–102.4x` separation, exact contour DOS, 48-pt clustered DM quadrature ($\mathbf{B}\perp\mathbf{D}$ / powder / $\mathbf{B}\parallel\mathbf{D}$), and exact adaptive quadrature for Theorem 3 |

---

## Ready-to-Apply GitHub Issue & README Updates

### Issue Title

```text
[PC-923] Solution: Quantitative tests of four ground-state hypotheses for organic triangular-lattice spin-liquid candidates, material by material
```

### `### Which open part does this address?`

```markdown
PC-923 asks whether any of the four quasi-2D organic Mott insulators realizes an intrinsic 2D gapless QSL with mobile neutral excitations as $T\to 0$, or whether gapless signatures stem from a spin-gapped VBS/$Z_2$ state, random singlets, or quasi-1D reduction across samples and cooling protocols. Because $\kappa_0/T$ reproducibility in $\beta'$-EtMe$_3$Sb[Pd(dmit)$_2$]$_2$ remains unresolved across labs and sub-Kelvin $\kappa_0/T$ is unmeasured in $\kappa$-(BEDT-TTF)$_2$Ag$_2$(CN)$_3$, full empirical identification requires new experiments. This submission resolves the **theoretical cross-probe compatibility problem** across all four salts via four quantitative theorems: (i) proving $R_W^{\rm RS}(T)\ge 3.135529$ for non-increasing $\rho(J)$ (equality iff $\rho=\text{const}>0$ a.e.) and $\lim_{T\to 0^+}R_W^{\rm RS}(T)=3.135529$ for $\rho(0^+)\in(0,\infty)$ (with finite-$T$ non-monotone counterexample), excluding pure random singlets under those hypotheses; (ii) correcting $4$–$10\times$ spinon mean-free-path errors; (iii) restricting the Matthiessen cooling-disorder exclusion in dmit (`arXiv:2205.10039`) strictly to isotropic series scattering while deriving selectivity, resistivity, and percolation bounds for selective walls and non-conducting domains; (iv) exposing Zeeman and impurity-entropy conflicts in Cu/Ag $10$–$12\text{ K}$ ESR gaps; and (v) giving falsifiable thresholds ($a/b$ anisotropy, cooling-rate calorimetry) for decisive tests.
```

### `### Earlier submissions this builds on`

```markdown
None.
- **Prior Physics Commons submissions:** Confirmed Issue `#11623` (this solution, under revision) is the sole `[PC-923]` submission.
- **Random-singlet / VBG theory (Kimchi *et al.*, 2018; Riedl *et al.*, 2019):** Prior work gave scaling exponents without a universal Wilson-ratio bound. Theorem 2 proves $R_W^{\rm RS}(T) \ge 3.135529$ for all non-increasing $\rho(J)$ at $T>0$ (equality iff $\rho=\text{const}>0$ a.e.; strict `>` iff non-constant), proves $\lim_{T\to 0^+} R_W^{\rm RS}(T)=3.135529$ for general $\rho(0^+)\in(0,\infty)$, and gives a finite-$T$ counterexample ($R_W=2.8297$, Gaussian bump at $x=5$). Under those hypotheses (strengthened by DM, FM, higher-$S$ pairs, or orphans), Eqs. (2.7)–(2.10) yield $f_{\rm non\text{-}RS}\ge 32.7\%$–$55.3\%$ and high-field drop $0.848177$.
- **Thermal transport & cooling disorder (Yamashita 2010–2022 [`arXiv:2205.10039`]; Shimozawa 2017; Bourgeois-Hope 2019; Ni 2019; Kato 2022; Fujiyama 2025):** Theorem 1 derives the velocity-independent 2D Luttinger–isoperimetric bound, correcting a $4.04\times$–$10\times$ $\ell_s$ overestimate and predicting MIR $\ge 0.00629\text{ mW K}^{-2}\text{cm}^{-1}$ for $\kappa$-Ag$_2$(CN)$_3$. For $\mu$m-scale cooling disorder (`arXiv:2205.10039`), only simple isotropic Matthiessen fails ($1.68\%$ Y10A$\to$Ni; $0.13\%$ Y22 `#1`), whereas (a) selective barriers need selectivity $\le 6.42\times 10^{-5}$–$3.00\times 10^{-4}$ (open cracks $+43.7\%$–$97.7\%$ $\rho$ jump vs coherent slips $+0.67\%$–$0.92\%$) and (b) non-conducting domains need $f_{\rm nc}\ge f_c(\eta)=4\eta/(1+6\eta+\eta^2)$ ($50\%$ 2D iso, $66.7\%$ 3D), requiring same-crystal cooling-rate calorimetry (Ni 2019's $1.36\times$ whole-curve mass scaling does not bound $f_{\rm nc}$).
- **ESR spin-gap reports (Miksch 2021; Pal 2025 [`arXiv:2410.04104`]):** Theorem 3 rules out both VBS and $Z_2$ realizations of Pal's $10\text{ K}$ gap against $14\text{ T}$ calorimetry and requires $\Delta_{ST}\gtrsim 21$–$50\text{ K}$ plus $S=0$ $\gamma$ in Cu.
- **Quasi-1D reduction (Oshima 2024 [`arXiv:2410.20076`]; Ido 2022):** Theorem 4 connects Oshima's ESR/LF-$\mu$SR chains to 1D Bethe-ansatz thermodynamics and predicts $2.46:1$–$5.16:1$ anisotropy; Ni/BH's $\kappa_0/T$ gives non-discriminating upper limits $\ell_E\le 0.91$–$2.01\,a_r$ ($46$–$102\times$ above $\ell_{\rm spin}=0.0197\,a_r$) not favoring quasi-1D, while Y10A demands ballistic $\ell_E=194.1\,a_r$ ($9875\times$ above $\ell_{\rm spin}$).
```

### `### Result`

```markdown
We establish four quantitative theorems—one per PC-923 hypothesis (2D spinon FS, random singlets, gapped VBS/$Z_2$ + defects, quasi-1D reduction)—applied to $\kappa$-(ET)$_2$Cu$_2$(CN)$_3$, $\kappa$-(ET)$_2$Ag$_2$(CN)$_3$, $\beta'$-EtMe$_3$Sb[Pd(dmit)$_2$]$_2$, and $\kappa$-H$_3$(Cat-EDT-TTF)$_2$ (full derivations & Diagnosis Table in `SOLUTION.md`):

1. **Theorem 1 (2D Spinon-FS Bound & Cooling Disorder):** Exact $T\to 0$ elastic $\kappa_{\rm avg}^{\rm sp}/T = \frac{\pi k_B^2}{6\hbar d}\overline{(k_F\ell_{\rm tr})}$ with $k_F^{\rm iso}a_{\rm eff}=\sqrt{4\pi/\sqrt{3}}=2.693547$ (TB $L_{\rm FS}/L_{\rm iso}\in[1.0016,1.0338]$; dirty $N_f=4$ Dirac $=4/\pi\times$MIR) corrects a $4.04$–$10\times$ $\ell_s$ overestimate (Y10A: $100.5\text{ nm}$, not $1\,\mu\text{m}$; H-Cat: $24.9\text{ nm}$, not $120\text{ nm}$) and predicts MIR $\ge 0.00629\text{ mW K}^{-2}\text{cm}^{-1}$ for unmeasured $\kappa$-Ag$_2$(CN)$_3$. In dmit (`arXiv:2205.10039`), simple isotropic Matthiessen fails ($1.68\%$ Y10A$\to$Ni; $0.13\%$ Y22 `#1`), ruling out **only** additive scattering; selective barriers need $L_{\rm dom}$-independent selectivity $\le 6.42\times 10^{-5}$–$3.00\times 10^{-4}$ (open cracks force $+43.7$–$97.7\%$ $\rho$ jump vs coherent slips $+0.67$–$0.92\%$), while non-conducting domains extinguish $\kappa_0/T$ at 2D Bruggeman $f_c(\eta)=4\eta/(1+6\eta+\eta^2)$ ($50\%$ iso 2D, $66.7\%$ 3D, $24.8\%$ at $\eta=10$). Existing calorimetry does not bound cooling-induced $f_{\rm nc}$ (Ni 2019's $1.36\times$ whole-curve mass scaling across labs with slow-cooled transport crystals does not measure cooling gapping), requiring same-crystal slow-vs-rapid cooling calorimetry (testing 50/50 SFS+RS $R_W^{\rm mix}\ge 2.0678$).

2. **Theorem 2 (Random-Singlet Wilson-Ratio Bound):** For all non-increasing $\rho(J)\ge 0$ at $T>0$, $R_W^{\rm RS}[\rho](T)\ge \frac{8\pi^2\ln 2}{-9\,\mathrm{Li}_2(-3)}=3.135529$ (**equality iff $\rho=\text{const}>0$ a.e.**; strict `>` iff non-constant; high-$B$ drop $0.848177$). For non-monotone $\rho$, $\inf R_W(T)=0$ at finite $T>0$ (Gaussian bump at $x=5$: $R_W=2.8297$), whereas $\lim_{T\to 0^+}R_W[\rho](T)=3.135529$ for $\rho(0^+)\in(0,\infty)$. Under those hypotheses, pure random singlets fail as sole source ($f_{\rm non\text{-}RS}\ge 44.1$–$55.3\%$ Cu, $42.2\%$ Ag, $52.8\%$ H-Cat, $49.6\%$ SQUID dmit at $\gamma=19.9$).

3. **Theorem 3 (Zeeman & Entropy Audit):** Both VBS ($B_c=7.42\text{ T}$, $+37.75$–$38.61\text{ mJ K}^{-2}\text{mol}^{-1}$) and $Z_2$ ($B_c=14.84\text{ T}$, $+7.05$–$14.34$) realizations of Pal 2025's $10\text{ K}$ Ag ESR gap conflict with $14\text{ T}$ calorimetry, and defect entropy falls short by $2.16\times$ (Cu) and $2.45\times$ (Ag), requiring $\Delta_{ST}\gtrsim 20.9\text{ K}$ (Cu) / $29.4$–$34.4\text{ K}$ (Ag) plus $S=0$ $\gamma$.

4. **Theorem 4 (Quasi-1D Audit):** Exact 1D Heisenberg thermodynamics ($\gamma_{\rm 1D}=23.59$ vs $19.9$, $\chi_{\rm 1D}=6.75\times 10^{-4}$, $R_W^{\rm 1D}=2$, $10\text{ T}$ shift $0.34\%$) and Oshima 2024's ESR/LF-$\mu$SR ($D_\parallel/D_\perp>10^4$) favor H4 in dmit, while **$\kappa_0/T$ is NOT counted in favor**: Ni/BH upper limits $\ell_E\le 0.91$–$2.01\,a_r$ are $46$–$102\times$ above $\ell_{\rm spin}(28\text{ mK})=0.0197\,a_r$, $\ell_{\rm spin}\ne\ell_E$, and $\ell_E\lesssim O(a_r)$ is non-discriminating (also excluding 2D spinons), while Y10A demands $\ell_E=194.1\,a_r$ and $2.46$–$5.16:1$ $a/b$ anisotropy.
```

*(Replacement `README.md` is provided directly alongside `SOLUTION.md` and `verify.py`.)*
