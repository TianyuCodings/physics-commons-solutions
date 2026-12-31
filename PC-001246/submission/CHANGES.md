# Revision Round 2 Summary for PC-1246 (Issue #11654)

This revision addresses all three numbered reviewer requests from Comment 4 (`pc-intake:revision-2`) across `verify.py`, `SOLUTION.md`, `README.md`, and the GitHub issue #11654 body text, and incorporates an independent numerical, physical, and bibliographic referee audit of the full 2D solver and citations.

---

## Request 1: Include Momentum-Dependent Even-in-Frequency Electronic Normal Self-Energy $\chi(k, i\omega_n)$ in the 2D Solver

- **Implementation (`verify.py` & `SOLUTION.md` Sec. 3)**:
  - Upgraded `solve_2D_eliashberg` to solve the **full three-component self-consistent 2D $(k, i\omega_n)$ Migdal–Eliashberg equations** retaining $(\Phi, Z, \chi)$ with chemical-potential shift $\delta\mu = \mathrm{Re}\,\Sigma_{11}(k_F, i\omega_0)$ preserving $k_F$ and monitoring Luttinger density conservation $n_e/n_0 = 2\int \frac{p^2 dp}{2\pi^2}\,n(p) / [k_F^3/(3\pi^2)]$ — now genuinely matching `arXiv:2607.15996` **Eqs. (12)–(16)**, **Eq. (17)** (exact tail subtraction for $n(p)$), **Eqs. (27)–(31)**, and **Sec. III**.
  - Added exact momentum-cell phase-space weights $(k_b^3 - k_a^3)/[6\pi^2(\xi_b - \xi_a)]$ (exact $n_e/n_0 = 1$ for free electrons), exact piecewise-linear cell integrals for both $\int d\xi/[(\xi+\chi)^2 + (\omega Z)^2]$ and $\int (\xi+\chi)\,d\xi/[(\xi+\chi)^2 + (\omega Z)^2]$, **exact $C^1$ piecewise-quadratic antiderivative** frequency-bin averaging via precomputed sparse CSR operators (`build_freq_bin_ops`, eliminating piecewise-constant $G'(\Omega)$ sawtooth bias in $K_Z$), and **exact analytical $\arctan$ bin-averaging** of the phonon kernel $\lambda_{\rm ph}(i\Omega)$ (eliminating phonon-Lorentzian interpolation bias on the frequency table).
  - Upgraded the default 2D $(k, i\omega_n)$ grid to $40 \times 45$ (`nk_in=14, nk_out=12, n_disc=15, n_cont=30`), and retained explicit `include_chi=False` ($\chi = 0$), `include_chi_ph=False` ($\chi_{\rm ph} = 0$), `enforce_ne=True` (exact particle-number conservation $n_e(\delta\mu)/n_0 = 1.000000$), and static-KO ablations side by side so each contribution is transparently isolated.
- **Verification of $\chi$, Luttinger density, convergence, and ablations**:
  - Added `exact_G0W0_T0` (converged 128-pt Gauss–Legendre quadrature, verified independently by numerical finite differences) matching textbook $T = 0$ one-shot $G_0W_0$ benchmarks (Hedin 1965 Table IV; Giuliani & Vignale 2005 Table 8.2: at $r_s = 1, 2, 4$, RPA $Z_{\rm QP} = 0.8601, 0.7642, 0.6367$ and $m^*/m = 0.9723, 0.9942, 1.0403$).
  - On the `arXiv:2607.15996` TF-RPA jellium benchmark ($r_s = 6, 8$), full $(Z_{\rm ph}, \chi)$ gives $T_c = 0.101, 0.126\text{ K}$ (vs $0.921, 0.995\text{ K}$ without $\Sigma_{11}$) with $n_e/n_0 = 1.00022$.
  - On `Borinaga16_SSCHA` and `Dangic24_Full`:
    - Grid convergence between standard $40 \times 45$ and fine $56 \times 62$ is **$-0.57\text{ K}$** on both (`191.92 -> 191.35 K` and `266.90 -> 266.33 K`; $\chi = 0$ shifts by $-0.37\text{ K}$).
    - Enforcing exact particle-number conservation $n_e(\delta\mu)/n_0 = 1.000000$ (solving Eq. (13) of `arXiv:2607.15996` by root-finding in $\delta\mu$) shifts $T_c$ by only **$-0.53\text{ K}$** (`Borinaga16_SSCHA`: `191.39 K`) and **$-0.41\text{ K}$** (`Dangic24_Full`: `266.49 K`) relative to fixed-$k_F$ ($n_e/n_0 = 0.99700$).
    - Ablating the phonon even-in-frequency self-energy $\chi_{\rm ph}$ confirms its contribution is tiny (**$+0.07\text{ K}$** on `Borinaga16_SSCHA`, **$+0.17\text{ K}$** on `Dangic24_Full`).
    - Momentum form-factor sensitivity (`phys` $191.92$, `taper` $191.99$, `flat` $191.93\text{ K}$) is $< 0.1\text{ K}$.

---

## Request 2: Quantify $\partial\Sigma_{\rm even}/\partial\xi$, $m^*/m$ Cancellation, Updated $T_c$, $\mu^*_{\rm eq}$, Dynamical Breakdown, and Remaining Approximations (Including Vertex Corrections)

- **Normal-state $\partial\Sigma_{\rm even}/\partial\xi$ and $m^*/m$ cancellation at $r_s = 1.2264$**:
  - Exact $T = 0$ one-shot:
    - **RPA**: $Z_{\rm el} = 1.1969$ ($Z_{\rm el}-1 = 0.1969$), $\partial\Sigma_{\rm even}/\partial\xi|_{k_F} = +0.2257$ ($+0.0509$ static SEX $+ 0.1748$ dyn), $m^*/m = \mathbf{0.9765}$.
    - **KO\_full**: $Z_{\rm el} = 1.2007$ ($Z_{\rm el}-1 = 0.2007$), $\partial\Sigma_{\rm even}/\partial\xi|_{k_F} = +0.2371$ ($+0.0656$ static SEX $+ 0.1715$ dyn), $m^*/m = \mathbf{0.9706}$.
  - Self-consistent 2D $(k, i\omega_n)$ ($40 \times 45$, $T = 10\text{ K}$, $n_e/n_0 = 0.99700$):
    - **RPA**: $Z_{\rm el} = 1.1728$, $\partial\chi/\partial\xi|_{k_F} = +0.2419$, $m^*/m = 0.9444$, $f_{\rm QP}^{\rm RPA} = (1+\partial\chi/\partial\xi)Z_{\rm el} = 1.4565$.
    - **KO\_full**: $Z_{\rm el} = 1.1752$, $\partial\chi/\partial\xi|_{k_F} = +0.2529$, $m^*/m = 0.9380$, $f_{\rm QP}^{\rm KO} = (1+\partial\chi/\partial\xi)Z_{\rm el} = \mathbf{1.4724}$ (matching 2D one-shot $1.4783$ to $0.4\%$; the individual shift from one-shot $Z_{\rm el}=1.2018, \partial\chi/\partial\xi=+0.2301$ to self-consistent $1.1752, +0.2529$ is verified to be genuine $GW_0$ dressing of $G$, cf. Holm & von Barth 1998).
  - Derived explicitly why $Z_{\rm el}$ and $1+\partial\chi/\partial\xi$ cancel in $m^*/m = Z_{\rm el}/(1+\partial\chi/\partial\xi)$ yet **multiply** in the bare-vertex Eliashberg pairing propagator as $1/f_{\rm QP} = (m^*/m)z_{\rm QP}^2 \approx 0.679$.

- **Old ($\chi=0$, rev. 1) vs. New (full $\Phi, Z, \chi$, rev. 2) $T_c$ and $\mu^*_{\rm eq}$ across all five $I4_1/amd$ ($500\text{ GPa}$) spectra**:

| Spectrum | Rev. 1 $\text{KO}_d(\chi=0)$ | Rev. 2 $\text{KO}_s(\chi=0)$ | Rev. 2 $\text{KO}_d(\chi=0)$ | **Rev. 2 Full $(\Phi,Z,\chi)$ $\text{KO}_d$** | Shift from $\chi$ | Rev. 1 $\mu^*_{\rm eq}$ | **Rev. 2 $\mu^*_{\rm eq}(\text{KO}_d,\chi)$** | **Rescaled $\tilde{\mu}^*_{\rm eq}(\lambda/f_{\rm QP}^{\rm KO})$** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Borinaga16 Harm | $258.3\text{ K}$ | $275.5\text{ K}$ | $262.0\text{ K}$ | **$208.9\text{ K}$** | $-53.1\text{ K}$ | $0.2073$ | **$0.3731$** | **$0.0792$** |
| Borinaga16 SSCHA | $240.1\text{ K}$ | $256.8\text{ K}$ | $244.0\text{ K}$ | **$191.9\text{ K}$** | $-52.1\text{ K}$ | $0.2058$ | **$0.3669$** | **$0.0791$** |
| Dangić24 Harm | $325.7\text{ K}$ | $343.8\text{ K}$ | $329.3\text{ K}$ | **$278.0\text{ K}$** | $-51.3\text{ K}$ | $0.2145$ | **$0.3937$** | **$0.0799$** |
| Dangić24 Hess | $327.5\text{ K}$ | $344.9\text{ K}$ | $330.4\text{ K}$ | **$278.5\text{ K}$** | $-51.9\text{ K}$ | $0.2118$ | **$0.3942$** | **$0.0797$** |
| Dangić24 Full | $315.5\text{ K}$ | $332.3\text{ K}$ | $318.1\text{ K}$ | **$266.9\text{ K}$** | $-51.2\text{ K}$ | $0.2106$ | **$0.3916$** | **$0.0796$** |

- **Other updated numbers with full $(\Phi, Z, \chi)$**:
  - Structureless jellium (`KO_full_dyn`): $r_s = 1.2264$: $0.263\text{ K} \to \mathbf{0.041\text{ K}}$ (`0.326 K` at $\chi=0$ on upgraded grid); $r_s = 3.0\text{–}5.0$: $13.7\text{–}36.5\text{ K} \to \mathbf{4.2\text{–}22.4\text{ K}}$ (`15.4–38.7 K` at $\chi=0$).
  - $R\bar{3}m$ $3.0\text{ TPa}$ (AKCK, $\lambda=2.395$): $361.3\text{ K} \to \mathbf{306.6\text{ K}}$ (`365.2 K` at $\chi=0$).
  - Dual-certified moment bounds: Borinaga16 SSCHA $[188.0, 225.3/238.5]\text{ K}$ ($\mu^*_{\rm eq}=0.367$; rescaled $\lambda/f_{\rm QP}^{\rm KO}$: $[186.7, 224.3/233.4]\text{ K}$) vs $[245.3, 299.6/309.6]\text{ K}$ (static KO); McMahon11 $[230.4, 259.2/264.6]\text{ K}$ (rescaled: $[230.6, 255.7/259.7]\text{ K}$) vs $[296.9, 328.4/334.0]\text{ K}$ (static KO); Dangić24 Full $[246.5, 315.1/327.3]\text{ K}$ (rescaled: $[246.1, 313.4/322.3]\text{ K}$) vs $[302.3, 384.0/394.2]\text{ K}$ (static KO).
- **Revised breakdown of dynamical effects & explicit statement of remaining approximations**:
  - Explicitly withdrew the round-1 claim of near-cancellation of dynamical effects in pure RPA (which held only when $\chi$ was omitted); with full $(\Phi, Z, \chi)$, dynamical screening + normal self-energies net-suppress $T_c$ even in RPA by $-40.4$ to $-42.7\text{ K}$ relative to $\text{RPA}_s(\chi_{\rm SEX})$ ($-53.1$ to $-55.0\text{ K}$ relative to $\text{RPA}_s(\chi=0)$), and in KO by $-49.4$ to $-51.2\text{ K}$ relative to $\text{KO}_s(\chi_{\rm SEX})$ ($-64.9$ to $-66.6\text{ K}$ relative to $\text{KO}_s(\chi=0)$), deepening $\Delta T_c^{\rm dyn}$ to $-10.4\%$ to $-15.6\%$.
  - Explicitly qualified $\mu^*_{\rm eq} = 0.367\text{–}0.394$ as absorbing the bare-vertex $1/f_{\rm QP}^{\rm KO} = (m^*/m)z_{\rm QP}^2$ suppression of $\lambda_{\rm ph}$ (showing universal collapse to $\tilde{\mu}^*_{\rm eq} = 0.0791\text{–}0.0799$ once $\lambda$ is divided by $f_{\rm QP}^{\rm KO}$) and framed static KO ($256.8\text{–}344.9\text{ K}$) vs bare-vertex $(\Phi, Z, \chi)$ dynamical KO ($191.9\text{–}278.5\text{ K}$) as a transparent bracket on omitted electronic vertex corrections (since $\omega_{pe} \approx 1.04 E_F$ has no Migdal small parameter, citing Rietschel & Sham 1983, Takada 1993, Richardson & Ashcroft 1997, Davydov et al. `arXiv:2007.12886`, Pellegrini et al. `arXiv:2304.14682`).
  - Enumerated all remaining approximations explicitly in `## Claim` and `## Comparison with known results` (electronic/electron–phonon and non-Migdal phonon vertex corrections, HEG parabolic band vs periodic Bloch $W_{\mathbf{G}\mathbf{G}'}(\mathbf{q})$ and KS-$v_{xc}$ subtraction, static $G_\pm(r_s, q)$, isotropic $\alpha^2 F(\omega)$ and PBE-vs-BLYP spread, fixed-$k_F$ vs exact-$n_e$ chemical potential, and open experiment).

---

## Request 3: Fix All Remaining Stale Text and Bibliographic Locators in Issue #11654, `SOLUTION.md`, and `README.md`

- **Audit of live issue #11654 & pinned `README.md`**: Confirmed that `PC-001246/README.md` at commit `8dde17012caa795e9907b72f9722a1b3fca47a7e` was still the unrevised Round-0 write-up (`Eq. 623`, `Eq. 494`, `Eq. (459)`, `"resolve"`, `"refuting"`, `"for the first time"`, `"empirical"`, `2508.17487`, `PRB 114, 094102`), and that Issue #11654's `Which open part does this address?`, `Earlier submissions this builds on`, and `Sources used` sections still contained stale Round-0 text (`Eq. 623`, `"for the first time"`, `"all prior ... relied on empirical constant \mu*"`, wrong title of `arXiv:2508.18429`, broken DOIs `ac4e44`/`acfd4a`, wrong authors for `2302.02621`, `X. Luo`, and uncited `2508.17487`) plus mid-sentence truncations.
- **Primary-source locator audit fixes**:
  - Corrected `Davydov et al. arXiv:2007.12886` equation reference from `Eq. (122)` (a TeX source line number) to **Eqs. (4), (7), and (15)**.
  - Corrected `Pellegrini, Kukkonen, & Sanna arXiv:2304.14682` PRB section/table locators (`Sec. II.A`, `Sec. III.C`, `Table I`).
  - Corrected the attribution of Dangić et al.'s (`arXiv:2303.07962`, *Methods*) $7\%$ benchmark against anisotropic *ab initio* RPA Eliashberg without $\mu^*$ to state accurately that the cited benchmark is on **$\text{LaH}_{10}$** (justifying $\mu^* = 0.16$ in hydrogen-dominated systems), not on $I4_1/amd$ hydrogen directly.
- **Updated `README.md`**: Completely rewritten in `README.md` to match revised `SOLUTION.md` with zero stale phrases.
- **Reminder when updating GitHub Issue #11654**: Replace the four issue body sections below verbatim and update `### Materials` to point to the new pinned commit containing the revised `PC-001246/` directory.

---

## Drop-in Replacement Text for GitHub Issue #11654

### Replacement for `### Which open part does this address?`

```markdown
Physics Commons problem **PC-1246** involves two distinct open elements:
1. **Experimental determination of $T_c$ (remains open)**: Compressing solid hydrogen to the atomic metallic regime (estimated around or beyond $500\text{ GPa}$), independently confirming its monatomic crystal structure (recent synchrotron XRD by Ji et al., *Nature* **641**, 904 (2025), tracks a molecular post-hcp $P\bar{6}2c$ transition above $212\text{ GPa}$), and measuring $T_c$ by electrical transport or magnetometry.
2. **Quantitative reconciliation of theoretical $T_c$ estimates across jellium, lattice, and beyond-RPA Coulomb/self-energy treatments (partially addressed here)**: PC-1246 highlights the contrast between *ab initio* crystal Eliashberg predictions ($> 200\text{ K}$ up to or beyond room temperature) and recent jellium-model calculations giving much lower $T_c$:
   - van der Marel & Berthod (*Newton* **1**, 100002, 2025; `arXiv:2406.05554`) solved the on-energy-shell BCS equation for Thomas–Fermi jellium ($T_c < 30\text{ K}$, $\sim 17\text{ K}$ at $r_s = 1.44$), while explicitly noting in their *Discussion* and *Limitations of the study* that electron–lattice coupling is absent from their jellium model and may drive strong coupling in real solid hydrogen;
   - Sadovskii (`arXiv:2606.29306`, JETP **170**, 236, 2026) solved the KMK dielectric integral equation for TF-RPA jellium ($T_c^{\max} \approx 51\text{ mK}$) and a static Hubbard extension (`Eqs. (45), (48)–(52)`, $T_c^{\max} < 1\text{ K}$);
   - Berthod, Rademaker, & van der Marel (`arXiv:2607.15996`, July 2026) solved full 2D $(k, i\omega_n)$ Migdal–Eliashberg equations retaining $(\Phi, Z, \chi)$ for TF-RPA jellium ($T_c^{\max} \approx 150\text{ mK}$ with $\Sigma_{11}$, $\approx 1\text{ K}$ without) and asked how strongly full momentum- and frequency-dependent Coulomb repulsion and normal electronic self-energy modify $T_c$ in real materials;
   - Sadovskii (`arXiv:2612.21730v2`, Dec 2026, Sec. III) introduced a Bravais lattice-jellium Einstein model (`fcc`, `bcc`, `sc`), already reporting $T_c = 87\text{–}262\text{ K}$ at $r_s = 0.5\text{–}1.3$ from Umklapp scattering while noting that trace-averaged frequencies cannot detect phonon instabilities;
   - Independently, *ab initio* Coulomb treatments without an empirical $\mu^*$ were already developed and applied by Cudazzo et al. (PRL **100**, 257001, 2008; PRB **81**, 134505/134506, 2010; SCDFT for molecular metallic H), Richardson & Ashcroft (PRL **78**, 118, 1997; *ab initio* $\mu^* = 0.089$ adopted by McMahon & Ceperley `arXiv:1106.5526`), Davydov et al. (`arXiv:2007.12886`, PRB **102**, 214508, 2020; plasmonic RPA Eliashberg & SCDFT), Pellegrini, Kukkonen, & Sanna (`arXiv:2304.14682`, PRB **108**, 064511, 2023; static KO with local-field factors in *ab initio* Eliashberg/SCDFT across 12 superconductors), and Dangić et al. (`arXiv:2303.07962`, *Methods*; justifying $\mu^* = 0.16$ by citing a $7\%$ benchmark on $\text{LaH}_{10}$ against anisotropic *ab initio* RPA Eliashberg without $\mu^*$).

Here we apply a full self-consistent 2D $(k, i\omega_n)$ $(\Phi, Z, \chi)$ dynamical electron-gas KO Coulomb kernel to five published *ab initio* $I4_1/amd$ ($500\text{ GPa}$) spectra — quantifying both the impact of $\chi(k, i\omega_n)$ and the remaining bracket from omitted electronic vertex corrections — alongside local-field jellium, 3D linear-response crystal stability, and dual-certified spectral-moment bound audits.
```

### Replacement for `### Earlier submissions this builds on`

```markdown
None (0 earlier Physics Commons submissions for PC-1246 prior to issue #11654).

**Comparison with known literature:**
- **Pellegrini, Kukkonen, & Sanna (`arXiv:2304.14682`, PRB 108, 064511, 2023) & Davydov et al. (`arXiv:2007.12886`, PRB 102, 214508, 2020)**: Pellegrini et al. already incorporated the static Kukkonen–Overhauser interaction with local-field factors (`Eqs. (3)–(5)` and periodic ALDA `Eqs. (12)–(16)`) into *ab initio* Eliashberg/SCDFT calculations across 12 superconductors, finding systematic $T_c$ suppression relative to RPA ($-4.5\%$ to $-43.0\%$, $-9.2\%$ in $\text{SH}_3$ at $r_s = 1.34$, Table I). Davydov et al. already implemented dynamical RPA plasmonic Eliashberg ($Z^c, \phi^c$) and documented its overestimation without Coulomb vertex corrections. Rather than claiming a first use of KO local-field factors or dynamical Coulomb Eliashberg theory, we apply a full self-consistent 2D $(k, i\omega_n)$ $(\Phi, Z, \chi)$ dynamical electron-gas KO solver specifically to published $I4_1/amd$ ($500\text{ GPa}$) atomic metallic hydrogen spectra (not in their material sets), reproducing Pellegrini et al.'s Fig. 1 static HEG benchmark (`0.923, 0.863, 0.779` at $r_s = 1.2264, 2, 3$) while staying within the homogeneous electron-gas approximation (omitting periodic $W_{\mathbf{G}\mathbf{G}'}(\mathbf{q})$) and bare vertices ($\Gamma_{\rm ep} = 1$).
- **van der Marel & Berthod (`arXiv:2406.05554`, 2025) & Berthod, Rademaker, & van der Marel (`arXiv:2607.15996`, July 2026)**: Our full $(\Phi, Z, \chi)$ 2D solver matches `arXiv:2607.15996` Eqs. (12)–(16) and (27)–(31) and reproduces their TF-RPA jellium dome ($0.92\text{–}1.00\text{ K}$ without $\Sigma_{11}$; $0.101\text{–}0.126\text{ K}$ with full $Z_{\rm ph}+\chi$, $n_e/n_0 = 1.00022$). Consistent with `arXiv:2406.05554`'s caveats that electron–lattice coupling is omitted from jellium, crystalline $I4_1/amd$ ($500\text{ GPa}$) gives $191.9\text{–}278.5\text{ K}$ in bare-vertex $(\Phi, Z, \chi)$ dynamical KO ($256.8\text{–}344.9\text{ K}$ in static KO), three orders of magnitude above structureless jellium ($0.041\text{ K}$ at $r_s = 1.2264$).
- **Sadovskii (`arXiv:2606.29306`, June 2026 & `arXiv:2612.21730v2`, Dec 2026)**: Sadovskii's $< 1\text{ K}$ jellium bound (reproduced at peak $311.8\text{ mK}$ at $r_s = 9.0$) applies to the Hubbard factor (`arXiv:2606.29306` Eq. (45)) inserted into the single KMK dielectric function (`arXiv:2606.29306` Eq. (48), `Eqs. (49)–(52)`; `arXiv:2612.21730v2` Eqs. (25), (27)–(31)), where $\lambda = \mu$ persists; in our separate full $(\Phi, Z, \chi)$ 2D KO Eliashberg model with QMC $G_\pm$ and separate $\varepsilon_{\rm test}$ vs $\varepsilon_{\rm eff}$, jellium stays at $0.041\text{ K}$ at $r_s = 1.2264$ and reaches $4.2\text{–}22.4\text{ K}$ only at much lower densities ($r_s = 3\text{–}5$) near the compressibility divergence. In the lattice sector, `arXiv:2612.21730v2` (Sec. III, Tables 1–2) already finds $T_c = 87\text{–}262\text{ K}$ for Bravais lattices via Umklapp scattering while noting trace averages cannot detect instabilities; our 3D BZ diagonalization quantifies onset thresholds ($r_s^{\rm crit} = 0.6041$ `bcc` RPA, $1.1619$ `fcc` RPA, all `sc` unstable), $99.0\%$ AKCK stabilization of $I4_1/amd$ ($500\text{ GPa}$), and full stabilization of $R\bar{3}m$ ($3.0\text{ TPa}$, $\lambda = 2.395$, $87.9\%$ Umklapp, full $(\Phi, Z, \chi)$ KO $T_c = 306.6\text{ K}$).
- ***Ab initio* metallic-hydrogen studies (Cudazzo et al. 2008, 2010; McMahon & Ceperley 2011; Borinaga et al. 2016; Dogan et al. 2022, 2024; Dangić et al. 2024)**: Prior metallic-hydrogen predictions did **not** all rely on an empirical $\mu^*$: Cudazzo et al. (2008, 2010) used parameter-free SCDFT for molecular metallic H; McMahon & Ceperley (`arXiv:1106.5526`, Sec. II) attributed their $I4_1/amd$ $\mu^* = 0.089$ to an *ab initio* calculation by Richardson & Ashcroft (PRL **78**, 118, 1997); and Dangić et al. (`arXiv:2303.07962`, *Methods*) justified their $\mu^* = 0.16$ by citing a $7\%$ benchmark on $\text{LaH}_{10}$ against anisotropic *ab initio* RPA Eliashberg without $\mu^*$ (while Borinaga et al. 2016 used $\mu^* = 0.10$). Across the five published $500\text{ GPa}$ $I4_1/amd$ spectra, our static-KO ($\chi=0$) reference gives $256.8\text{–}344.9\text{ K}$ ($\mu^*_{\rm eq} = 0.168\text{–}0.171$) and our full bare-vertex $(\Phi, Z, \chi)$ dynamical KO model gives $191.9\text{–}278.5\text{ K}$ ($\mu^*_{\rm eq} = 0.367\text{–}0.394$, equivalently $\tilde{\lambda} = \lambda/1.4724$ with $\tilde{\mu}^*_{\rm eq} = 0.079\text{–}0.080$), bracketing the uncertainty from omitted electronic vertex corrections.
```

### Replacement for `### Result`

Copy the complete `## Result` section of `submission/PC-001246/SOLUTION.md` verbatim.

### Replacement for `### Sources used`

Copy the complete `## Sources` section (entries 1–28, with the verified exact title *Why Compressed Metal Hydrides are Near-room-temperature Superconductors* for `arXiv:2508.18429`, corrected DOIs `10.1088/1361-648X/ac4c62` and `10.1088/1361-648X/acfd79`, verified authors/title for `arXiv:2302.02621`, `J. Luo` for Ji et al. 2025, and removal of uncited `arXiv:2508.17487` and `PRB 114, 094102`) of `submission/PC-001246/SOLUTION.md` verbatim.

---

## Verification Check

- Executed `python3 -I -W error verify.py` from `/tmp`: **exit code 0**, runtime **156.7 s** ($< 300\text{ s}$ limit), Python 3 stdlib + `numpy` + `scipy` only, zero warnings, zero network/file I/O, all assertions passed.
