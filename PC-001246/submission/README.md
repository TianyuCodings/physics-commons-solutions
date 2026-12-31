# PC-1246: Superconducting transition temperature of solid atomic metallic hydrogen

> **Claim:** `partial result` — The experimental measurement of $T_c$ on structurally identified monatomic metallic hydrogen (required for a full solution of PC-1246) remains open.
>
> **Full write-up & derivation:** [SOLUTION.md](SOLUTION.md) · **Revision notes & issue replacement blocks:** [CHANGES.md](CHANGES.md) · **Verification script:** [verify.py](verify.py)

## Summary of Results

We present a model-based theoretical estimate of $T_c$ for solid atomic metallic hydrogen ($I4_1/amd$ near $500\text{ GPa}$, $r_s = 1.2264$) applying a **full self-consistent 2D $(k, i\omega_n)$ $(\Phi, Z, \chi)$** dynamical uniform-electron-gas Kukkonen–Overhauser (KO) Coulomb kernel — retaining the momentum-dependent even-in-frequency normal self-energy $\chi(k, i\omega_n)$ alongside $Z(k, i\omega_n)$ and $\Phi(k, i\omega_n)$ with chemical-potential shift $\delta\mu = \mathrm{Re}\,\Sigma_{11}(k_F, i\omega_0)$ (matching `arXiv:2607.15996` Eqs. (12)–(16), (27)–(31), and Sec. III, and verified to within $0.53\text{ K}$ against exact particle-number conservation $n_e(\delta\mu) = n_0$) — to five published *ab initio* $\alpha^2 F(\omega)$ spectra, together with $\chi = 0$, $\chi_{\rm ph} = 0$, and static-KO ablations, a local-field jellium audit, a 3D linear-response crystal stability audit, and dual-certified spectral-moment bounds.

### Key Findings (Reproduced & Asserted by `verify.py`)

1. **Normal-state $\chi(k, i\omega_n)$ and $m^*/m$ cancellation at $r_s = 1.2264$ ($500\text{ GPa}$)**:
   - Exact $T = 0$ one-shot $G_0W_0$ / KO: $Z_{\rm el} = 1.1969$ (RPA) / $1.2007$ (KO\_full), $\partial\Sigma_{\rm even}/\partial\xi|_{k_F} = +0.2257$ (RPA: $+0.0509$ static SEX $+ 0.1748$ dyn) / $+0.2371$ (KO\_full: $+0.0656$ static SEX $+ 0.1715$ dyn), giving $m^*/m = Z_{\rm el}/(1+\partial\Sigma_{\rm even}/\partial\xi) = 0.9765$ (RPA) / $0.9706$ (KO\_full).
   - Self-consistent 2D $(k, i\omega_n)$ solver (`40x45` grid, $T = 10\text{ K}$, Luttinger $n_e/n_0 = 0.99700$): $Z_{\rm el} = 1.1752$, $\partial\chi/\partial\xi|_{k_F} = +0.2529$, $m^*/m = 0.9380$, and bare-vertex quasiparticle suppression factor $f_{\rm QP}^{\rm KO} = (1+\partial\chi/\partial\xi)Z_{\rm el} = 1.4724$ (so $1/f_{\rm QP}^{\rm KO} = (m^*/m)z_{\rm QP}^2 = 0.679$).
   - Convergence and sensitivity audits on `Borinaga16_SSCHA` and `Dangic24_Full`: grid refinement (`40x45` $\to$ `56x62`) shifts $T_c$ by $-0.57\text{ K}$ on both spectra; enforcing exact particle-number conservation $n_e(\delta\mu)/n_0 = 1.000000$ shifts $T_c$ by $-0.53\text{ K}$ (`191.39 K`) and $-0.41\text{ K}$ (`266.49 K`); the even-in-frequency phonon self-energy $\chi_{\rm ph}$ shifts $T_c$ by $+0.07\text{ K}$ and $+0.17\text{ K}$.

2. **Published $I4_1/amd$ ($500\text{ GPa}$) $T_c$ estimates, dynamical breakdown & vertex-correction bracket**:
   - Including self-consistent $\chi(k, i\omega_n)$ lowers bare-vertex $\text{KO}_{\rm full,dyn}$ $T_c$ by **$-51.2$ to $-53.1\text{ K}$** relative to $\chi = 0$ (and eliminates the $\chi=0$ near-cancellation in dynamical RPA, where dynamical screening + normal self-energies now net-suppress $T_c$ by $-53.1$ to $-55.0\text{ K}$ relative to $\text{RPA}_s(\chi=0)$ and $-40.4$ to $-42.7\text{ K}$ relative to $\text{RPA}_s(\chi_{\rm SEX})$, and in KO by $-64.9$ to $-66.6\text{ K}$ relative to $\text{KO}_s(\chi=0)$ and $-49.4$ to $-51.2\text{ K}$ relative to $\text{KO}_s(\chi_{\rm SEX})$):

| Spectrum ($I4_1/amd$, $500\text{ GPa}$) | $\lambda$ | Published $\mu^*$ $T_c$ | Static $\text{KO}_s(0)$ | Dyn. $\text{KO}_d(\chi=0)$ | **Full $(\Phi,Z,\chi)$ $\text{KO}_d$** | Full $(\Phi,Z,\chi)$ $\text{RPA}_d$ | $\Delta T_c^{\rm dyn}(\chi)$ | $\mu^*_{\rm eq}(\text{KO}_d,\chi)$ | $\tilde{\mu}^*_{\rm eq}(\lambda/f_{\rm QP}^{\rm KO})$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Borinaga16 Harm (PBE) | $1.687$ | $314.5\text{ K}$ ($\mu^*=0.10$) | $275.5\text{ K}$ | $262.0\text{ K}$ | **$208.9\text{ K}$** | $241.6\text{ K}$ | $-14.5\%$ | $0.3731$ | $0.0792$ |
| Borinaga16 SSCHA (PBE) | $1.618$ | $296.0\text{ K}$ ($\mu^*=0.10$) | $256.8\text{ K}$ | $244.0\text{ K}$ | **$191.9\text{ K}$** | $224.4\text{ K}$ | $-15.6\%$ | $0.3669$ | $0.0791$ |
| Dangić24 Harm (BLYP) | $3.485$ | $348.9\text{ K}$ ($\mu^*=0.16$) | $343.8\text{ K}$ | $329.3\text{ K}$ | **$278.0\text{ K}$** | $308.6\text{ K}$ | $-10.4\%$ | $0.3937$ | $0.0799$ |
| Dangić24 Hess (BLYP) | $2.796$ | $349.6\text{ K}$ ($\mu^*=0.16$) | $344.9\text{ K}$ | $330.4\text{ K}$ | **$278.5\text{ K}$** | $309.2\text{ K}$ | $-10.5\%$ | $0.3942$ | $0.0797$ |
| Dangić24 Full (BLYP) | $2.646$ | $336.5\text{ K}$ ($\mu^*=0.16$) | $332.3\text{ K}$ | $318.1\text{ K}$ | **$266.9\text{ K}$** | $297.4\text{ K}$ | $-10.8\%$ | $0.3916$ | $0.0796$ |

   - Because electronic self-energies have no Migdal small parameter ($\omega_{pe} \approx 1.04 E_F$), bare-vertex $(\Phi, Z, \chi)$ leaves $z_{\rm QP}^2 = 1/Z_{\rm el}^2$ uncompensated by Ward-identity electronic vertex corrections $\Gamma_{\rm ep}$. The bare-vertex $(\Phi, Z, \chi)$ estimates (**$191.9\text{–}278.5\text{ K}$**, all $< 300\text{ K}$) and the static-KO ($\chi=0$, Pellegrini et al. `arXiv:2304.14682` static convention) estimates (**$256.8\text{–}344.9\text{ K}$**, $\mu^*_{\rm eq} = 0.168\text{–}0.171$) bracket this vertex-correction uncertainty. Rescaling $\lambda \to \lambda/f_{\rm QP}^{\rm KO}$ collapses the residual pseudopotential onto $\tilde{\mu}^*_{\rm eq}(30{,}000\text{ cm}^{-1}) = 0.079\text{–}0.080$.

3. **Dual-certified spectral-moment bounds ($[150, 4500]\text{ K}$, $\omega_c = 30{,}000\text{ cm}^{-1}$)**:
   - Borinaga16 SSCHA: $[188.0,\; 225.3 / 238.5]\text{ K}$ (full $\Phi, Z, \chi$ KO, $\mu^*_{\rm eq}=0.367$; rescaled $\lambda/f_{\rm QP}^{\rm KO}$: $[186.7,\; 224.3 / 233.4]\text{ K}$) vs $[245.3,\; 299.6 / 309.6]\text{ K}$ (static KO, $\mu^*_{\rm eq}=0.168$).
   - McMahon & Ceperley (2011) $500\text{ GPa}$ moments: $[230.4,\; 259.2 / 264.6]\text{ K}$ (full $\Phi, Z, \chi$ KO, $\mu^*_{\rm eq}=0.375$; rescaled $\lambda/f_{\rm QP}^{\rm KO}$: $[230.6,\; 255.7 / 259.7]\text{ K}$) vs $[296.9,\; 328.4 / 334.0]\text{ K}$ (static KO, $\mu^*_{\rm eq}=0.168$) and $[343.5,\; 374.1 / 380.4]\text{ K}$ (MC11 *ab initio*-attributed $\mu^*=0.089$).
   - Dangić24 Full: $[246.5,\; 315.1 / 327.3]\text{ K}$ (full $\Phi, Z, \chi$ KO, $\mu^*_{\rm eq}=0.392$; rescaled $\lambda/f_{\rm QP}^{\rm KO}$: $[246.1,\; 313.4 / 322.3]\text{ K}$) vs $[302.3,\; 384.0 / 394.2]\text{ K}$ (static KO, $\mu^*_{\rm eq}=0.170$).

4. **Structureless jellium & 3D linear-response crystal stability audit**:
   - Reproduces Sadovskii (`arXiv:2606.29306` Eqs. (45), (48)–(52)) Hubbard KMK peak $311.8\text{ mK} < 1\text{ K}$ and Berthod et al. (`arXiv:2607.15996` Fig. 5(b)/Fig. 7 circles) TF-RPA dome ($0.92\text{–}1.00\text{ K}$ without $\Sigma_{11}$; $0.101\text{–}0.126\text{ K}$ with full $Z_{\rm ph}+\chi$, $n_e/n_0 = 1.00022$).
   - In our full $(\Phi, Z, \chi)$ 2D KO jellium model with Kaplan & Kukkonen QMC $G_\pm$, $T_c = 0.041\text{ K}$ at $r_s = 1.2264$ ($500\text{ GPa}$ density) and $4.2\text{–}22.4\text{ K}$ only at much lower densities ($r_s = 3\text{–}5$) near the compressibility divergence.
   - 3D Ewald + linear-response diagonalization quantifies Bravais stability boundaries (`sc` unstable on $[0.15, 1.50]$; `bcc` $r_s^{\rm crit} = 0.6041$ RPA / $0.5229$ AKCK; `fcc` $1.1619$ RPA / $0.9268$ AKCK), $99.0\%$ local-field stabilization of $I4_1/amd$ ($500\text{ GPa}$), and full stabilization of $R\bar{3}m$ ($3.0\text{ TPa}$, $\lambda = 2.395$, $87.9\%$ Umklapp, full $(\Phi, Z, \chi)$ KO $T_c = 306.6\text{ K}$).

5. **Remaining approximations**: Omitted electronic/electron–phonon vertex corrections beyond KO's $G_\pm$ in $W$, uniform-electron-gas parabolic-band Coulomb kernel (omitting periodic crystal $W_{\mathbf{G}\mathbf{G}'}(\mathbf{q})$ and KS-$v_{xc}$ subtraction), static $G_\pm(r_s, q)$, isotropic $\alpha^2 F(\omega)$ and DFT functional spread (PBE vs BLYP), fixed-$k_F$ chemical-potential shift (quantified at $\le 0.53\text{ K}$ vs exact $n_e = n_0$), and experimental synthesis/measurement.

## Reproduce

```bash
python3 -I -W error verify.py
```

Uses Python 3 standard library, `numpy`, and `scipy` only (zero network calls, zero external files). Verified exit code `0` in **156.7 s** ($< 300\text{ s}$).
